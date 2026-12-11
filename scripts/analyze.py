"""Cross-reference resolver and formal fault detector."""

from __future__ import annotations

from collections.abc import Collection
import csv
from datetime import date
import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Literal

from scripts.desig import decode_alinea, decode_artigo, decode_inciso, decode_paragrafo
from scripts.legislaturas import compute_legislature_aggregates
from scripts.parse_norma import ParsedArtigo, ParsedNorma, TextSpan
from scripts.quorum import (
    RULE_LABELS,
    QuorumConfig,
    eligible_approved_shortfall_rounds,
    evaluate_corpus_quorum,
    write_quorum_report,
)
from scripts.sources.sapl import NormaMeta

LC95_EFFECTIVE_DATE = 19980528

Evidencia = Literal["source_extracted", "structurally_checked", "kernel_verified"]
EVIDENCIA_VALUES: tuple[Evidencia, ...] = (
    "source_extracted",
    "structurally_checked",
    "kernel_verified",
)


STRICT_MONTHS_PT = {
    "janeiro": 1,
    "fevereiro": 2,
    "marco": 3,
    "março": 3,
    "abril": 4,
    "maio": 5,
    "junho": 6,
    "julho": 7,
    "agosto": 8,
    "setembro": 9,
    "outubro": 10,
    "novembro": 11,
    "dezembro": 12,
}

_PT_LOWER_MAP = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZÇ", "abcdefghijklmnopqrstuvwxyzç")

_PT_FOLD_MAP = str.maketrans(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZáÁàÀâÂãÃéÉêÊíÍóÓôÔõÕúÚüÜçÇ",
    "abcdefghijklmnopqrstuvwxyzaaaaaaaaeeeeiioooooouuuucc",
)
_PT_ALLOWED_FOLD_CHARS = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZáÁàÀâÂãÃéÉêÊíÍóÓôÔõÕúÚüÜçÇ"
)
_RE_CREDIT_BRL_STRICT = re.compile(r"R\$[ \t]*(\d{1,3}(?:\.\d{3})*,\d{2})(?![0-9.,])")
_RE_CREDIT_LEAF_STRICT = re.compile(
    r"^[ \t\f]*([34]\.\d\.\d{2}\.(?:[1-9]\d|\d[1-9])(?:\.\d{2,4})?)(?![0-9A-Za-zÀ-ÖØ-öø-ÿ])"
)
_RE_CREDIT_LEAF_LIKE = re.compile(r"^[ \t\f]*[34]\.\d")
_RE_CREDIT_TOTAL_STRICT = re.compile(
    r"^[ \t\f]*t[ \t]*o[ \t]*t[ \t]*a[ \t]*l(?![0-9A-Za-zÀ-ÖØ-öø-ÿ])",
    re.IGNORECASE,
)


def decode_written_date_strict(quote: str) -> tuple[int, int, int] | None:
    """Decode strict written Portuguese date matching BrLaw.Texto.decodificarDataExtenso."""
    stripped = quote.strip(" \t\n\r")
    if not stripped:
        return None
    tokens = re.split(r"[ \t\n\r]+", stripped)
    if len(tokens) == 5:
        dia_tok, de1, mes_tok, de2, ano_tok = tokens
        if dia_tok.endswith(("º", "°")):
            dia_tok = dia_tok[:-1]
    elif len(tokens) == 6:
        dia_tok, ord_tok, de1, mes_tok, de2, ano_tok = tokens
        if ord_tok not in ("º", "°"):
            return None
    else:
        return None
    if de1.translate(_PT_LOWER_MAP) != "de" or de2.translate(_PT_LOWER_MAP) != "de":
        return None
    if not (1 <= len(dia_tok) <= 2 and all("0" <= c <= "9" for c in dia_tok)):
        return None
    if not (len(ano_tok) == 4 and all("0" <= c <= "9" for c in ano_tok)):
        return None
    mes = STRICT_MONTHS_PT.get(mes_tok.translate(_PT_LOWER_MAP))
    if mes is None:
        return None
    return (int(dia_tok), mes, int(ano_tok))


_ASCII_SPACES = " \t\n\r"
_HEADING_DASHES = "-–—"
_ORDINAL_MARKERS = "º°"
_RE_STRICT_SANCTION_DATE = re.compile(r'"data":"([0-9]{4})-([0-9]{2})-([0-9]{2})"')


def _is_lc95_heading_final_separator(tail: str) -> bool:
    if not tail:
        return False
    ch = tail[0]
    if ch in _ASCII_SPACES:
        return True
    if ch in ".,":
        return len(tail) == 1 or tail[1] not in _HEADING_DASHES
    if ch in _HEADING_DASHES:
        return len(tail) == 1 or tail[1] in _ASCII_SPACES
    return False


def decode_lc95_article_heading_strict(quote: str) -> tuple[int, bool, bool] | None:
    """Decode strict article heading matching BrLaw.Evidencia.decodificarCabecalhoArtigoLC95."""
    lower = quote[:7].translate(_PT_LOWER_MAP)
    if lower.startswith("artigo."):
        usa_prefixo_art = False
        pos = 7
    elif lower.startswith("artigo"):
        usa_prefixo_art = False
        pos = 6
    elif lower.startswith("art."):
        usa_prefixo_art = True
        pos = 4
    else:
        return None

    n = len(quote)
    while pos < n and quote[pos] in _ASCII_SPACES:
        pos += 1

    dig_start = pos
    while pos < n and "0" <= quote[pos] <= "9":
        pos += 1
    dig_len = pos - dig_start
    if not (1 <= dig_len <= 4):
        return None
    numero = int(quote[dig_start:pos])
    if numero <= 0:
        return None

    after_digits = pos
    ws_pos = after_digits
    while ws_pos < n and quote[ws_pos] in _ASCII_SPACES:
        ws_pos += 1
    if ws_pos < n and quote[ws_pos] in _ORDINAL_MARKERS:
        usa_ordinal = True
        tail = quote[ws_pos + 1 :]
    else:
        usa_ordinal = False
        tail = quote[after_digits:]

    if len(tail) >= 2 and tail[0] in _HEADING_DASHES and "A" <= tail[1] <= "Z":
        if not _is_lc95_heading_final_separator(tail[2:]):
            return None
    elif not _is_lc95_heading_final_separator(tail):
        return None

    return (numero, usa_prefixo_art, usa_ordinal)


def decode_sanction_date_strict(quote: str) -> int | None:
    """Decode strict canonical SAPL `/data` field matching BrLaw.Evidencia.decodificarDataSancao."""
    return decode_catalog_date_field_strict("data", quote)


def decode_catalog_date_field_strict(field_name: str, quote: str) -> int | None:
    """Decode exact canonical JSON date fragment `"field":"YYYY-MM-DD"` matching Lean."""
    prefix = f'"{field_name}":"'
    if len(quote) != len(prefix) + 11 or not quote.startswith(prefix) or not quote.endswith('"'):
        return None
    iso = quote[len(prefix) : len(prefix) + 10]
    if iso[4] != "-" or iso[7] != "-":
        return None
    y_s, m_s, d_s = iso[0:4], iso[5:7], iso[8:10]
    if not (
        all("0" <= c <= "9" for c in y_s)
        and all("0" <= c <= "9" for c in m_s)
        and all("0" <= c <= "9" for c in d_s)
    ):
        return None
    ano, mes, dia = int(y_s), int(m_s), int(d_s)
    if ano <= 0 or not _date_valid(dia, mes, ano):
        return None
    return ano * 10000 + mes * 100 + dia


def _fold_pt_word_strict(tok: str) -> str | None:
    if not tok or not all(c in _PT_ALLOWED_FOLD_CHARS for c in tok):
        return None
    return tok.translate(_PT_FOLD_MAP)


def decode_deadline_strict(quote: str) -> int | None:
    """Decode strict trigger-led deadline phrase matching BrLaw.Texto.decodificarPrazoExtenso."""
    stripped = quote.strip(" \t\n\r")
    if not stripped:
        return None
    tokens = re.split(r"[ \t\n\r]+", stripped)
    if len(tokens) < 7:
        return None
    w0 = _fold_pt_word_strict(tokens[0])
    w1 = _fold_pt_word_strict(tokens[1])
    if (w0, w1) in (
        ("no", "prazo"),
        ("prazo", "maximo"),
        ("prazo", "limite"),
        ("prazo", "final"),
        ("prestar", "contas"),
    ):
        rest = tokens[2:]
    elif w0 in (
        "entrega",
        "entregue",
        "apresentar",
        "protocolar",
        "requerer",
        "recolher",
        "enviar",
        "encaminhar",
        "vencera",
    ):
        rest = tokens[1:]
    else:
        return None
    if not rest or _fold_pt_word_strict(rest[0]) != "ate":
        return None
    after_ate = rest[1:]
    if (
        len(after_ate) >= 2
        and _fold_pt_word_strict(after_ate[0]) == "o"
        and _fold_pt_word_strict(after_ate[1]) == "dia"
    ):
        after_ate = after_ate[2:]
    decoded = decode_written_date_strict(" ".join(after_ate))
    if decoded is None:
        return None
    dia, mes, ano = decoded
    if ano <= 0 or not _date_valid(dia, mes, ano):
        return None
    return ano * 10000 + mes * 100 + dia


def is_supported_numeral_quote_strict(quote: str) -> bool:
    """Check lexical eligibility of a numeral/words quote for BrLaw.Texto.decodificarParNumeral."""
    if not quote.endswith(")") or quote.count("(") != 1 or quote.count(")") != 1:
        return False
    open_idx = quote.index("(")
    inner = quote[open_idx + 1 : -1]
    if not inner or re.search(r"\n[ \t\r]*\n", inner):
        return False
    for ch in inner:
        if ch in (" ", "\t", "\n", "\r", ","):
            continue
        if ch not in _PT_ALLOWED_FOLD_CHARS:
            return False
    left = quote[:open_idx]
    sep = left[len(left.rstrip(" \t\r\n")) :]
    if sep.count("\n") > 1 or ("\r" in sep and "\r\n" not in sep):
        return False
    return bool(left.rstrip(" \t\r\n"))


def is_supported_credit_block_strict(block_text: str, declarado: int, parcelas: list[int]) -> bool:
    """Check eligibility of a contiguous credit block for BrLaw.Texto.decodificarBlocoCredito."""
    if declarado <= 0 or len(parcelas) < 2:
        return False
    lines = [ln.rstrip("\r") for ln in block_text.split("\n")]
    if len(lines) < 4:
        return False
    head_toks = re.split(r"[ \t\n\r]+", lines[0].strip(" \t\n\r"))
    if len(head_toks) < 3:
        return False
    h0 = head_toks[0].translate(_PT_FOLD_MAP)
    h1 = head_toks[1].translate(_PT_FOLD_MAP)
    h2 = head_toks[2].translate(_PT_FOLD_MAP).rstrip(",:")
    if h0 != "credito" or h1 != "adicional" or h2 not in ("suplementar", "especial"):
        return False
    head_vals = _RE_CREDIT_BRL_STRICT.findall(lines[0])
    if len(head_vals) != 1 or lines[0].count("R$") != 1:
        return False
    head_int = int(head_vals[0].split(",")[0].replace(".", "")) * 100 + int(head_vals[0].split(",")[1])
    if head_int != declarado:
        return False
    last_line = lines[-1]
    if not _RE_CREDIT_TOTAL_STRICT.match(last_line):
        return False
    tot_vals = _RE_CREDIT_BRL_STRICT.findall(last_line)
    if len(tot_vals) != 1 or last_line.count("R$") != 1:
        return False
    tot_int = int(tot_vals[0].split(",")[0].replace(".", "")) * 100 + int(tot_vals[0].split(",")[1])
    if tot_int != declarado:
        return False
    found_parcelas: list[int] = []
    for ln in lines[1:-1]:
        if not ln.strip(" \t"):
            continue
        if _RE_CREDIT_TOTAL_STRICT.match(ln):
            return False
        if _RE_CREDIT_LEAF_STRICT.match(ln):
            vals = _RE_CREDIT_BRL_STRICT.findall(ln)
            if len(vals) != 1 or ln.count("R$") != 1:
                return False
            v = int(vals[0].split(",")[0].replace(".", "")) * 100 + int(vals[0].split(",")[1])
            found_parcelas.append(v)
        else:
            if "R$" in ln or _RE_CREDIT_LEAF_LIKE.match(ln):
                return False
    return found_parcelas == parcelas


def is_supported_fine_range_strict(raw_range: str) -> bool:
    """Check eligibility of a fine range span for BrLaw.Texto.decodificarFaixaMulta."""
    if any(ch.isspace() and ch not in " \t\n\r" for ch in raw_range):
        return False
    depth = 0
    for ch in raw_range:
        if ch == "(":
            depth += 1
            if depth > 1:
                return False
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return False
    if depth != 0 or "%" in raw_range:
        return False
    folded = raw_range.translate(_PT_FOLD_MAP)
    if not re.match(r"^[ \t\r\n]*multas?(?![a-z])", folded):
        return False
    # Reject bridges containing digits, '$', ';', or parentheticals before the range body
    m_conn = re.search(r"\b(?:de|entre)[ \t\r\n]+(?:r\$[ \t\r\n]*)?[0-9]", folded)
    m_mm = re.search(r"\bminim[oa]\b", folded)
    starts = [m.start() for m in (m_conn, m_mm) if m is not None]
    if not starts:
        return False
    first_body = min(starts)
    bridge = folded[:first_body]
    if any(ch.isdigit() or ch in "$;()" for ch in bridge):
        return False
    return True
@dataclass(frozen=True)
class EvidenciaFonte:
    papel: str
    tipo_fonte: str  # "texto_extraido" | "catalogo_sapl"
    urn: str
    source_id: int
    url: str
    snapshot: str
    sha256: str
    trecho_exato: str
    inicio: int
    fim: int
    linha_inicio: int
    linha_fim: int
    ponteiro_json: str = ""


def canonical_catalog_record(meta: NormaMeta) -> str:
    """Serialize a NormaMeta record deterministically as UTF-8 sorted-key JSON."""
    return json.dumps(asdict(meta), ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def catalog_field_evidence(meta: NormaMeta, field_name: str, papel: str) -> EvidenciaFonte:
    """Build exact source-evidence span for a top-level field in canonical SAPL catalog metadata."""
    data = asdict(meta)
    if field_name not in data:
        raise KeyError(f"Unknown catalog field: {field_name}")
    keys = sorted(data.keys())
    parts: list[str] = []
    pos = 1  # opening '{'
    field_start = -1
    field_end = -1
    for i, k in enumerate(keys):
        if i > 0:
            pos += 1  # ','
        entry = (
            f"{json.dumps(k, ensure_ascii=False)}:"
            f"{json.dumps(data[k], ensure_ascii=False, sort_keys=True, separators=(',', ':'))}"
        )
        if k == field_name:
            field_start = pos
            field_end = pos + len(entry)
        parts.append(entry)
        pos += len(entry)
    canonical = "{" + ",".join(parts) + "}"
    if field_start < 0:
        raise ValueError(f"Failed to locate field {field_name} in canonical catalog record")
    quote = canonical[field_start:field_end]
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return EvidenciaFonte(
        papel=papel,
        tipo_fonte="catalogo_sapl",
        urn=meta.urn,
        source_id=meta.source_id,
        url=meta.url_norma,
        snapshot=f"catalog.json?source_id={meta.source_id}",
        sha256=digest,
        trecho_exato=quote,
        inicio=field_start,
        fim=field_end,
        linha_inicio=1,
        linha_fim=1,
        ponteiro_json=f"/{field_name}",
    )


def resolve_catalog_evidence(
    catalog_path: Path,
    ev: EvidenciaFonte | dict,
) -> tuple[str, object]:
    """Resolve a `catalogo_sapl` evidence locator against a saved `catalog.json` array.

    Selects the unique record matching `catalog.json?source_id=<id>`, reconstructs
    its canonical UTF-8 sorted-key JSON string, verifies its SHA-256 and exact slice,
    and resolves the RFC 6901 `ponteiro_json` field pointer on that record.
    """
    ev_dict = asdict(ev) if isinstance(ev, EvidenciaFonte) else ev
    snapshot = str(ev_dict.get("snapshot", ""))
    prefix = "catalog.json?source_id="
    if not snapshot.startswith(prefix):
        raise ValueError(f"Unsupported catalog snapshot locator: {snapshot!r}")
    source_id_str = snapshot[len(prefix) :]
    if not source_id_str.isdigit():
        raise ValueError(f"Invalid source_id in catalog locator: {snapshot!r}")
    source_id = int(source_id_str)

    records = json.loads(catalog_path.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError(f"Expected JSON array in {catalog_path}")
    matches = [rec for rec in records if isinstance(rec, dict) and rec.get("source_id") == source_id]
    if len(matches) != 1:
        raise KeyError(f"Expected 1 record with source_id={source_id} in {catalog_path}, found {len(matches)}")
    record = matches[0]

    canonical = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if digest != ev_dict["sha256"]:
        raise ValueError(f"Catalog SHA-256 mismatch for source_id={source_id}: {digest} != {ev_dict['sha256']}")

    inicio = int(ev_dict["inicio"])
    fim = int(ev_dict["fim"])
    if canonical[inicio:fim] != ev_dict["trecho_exato"]:
        raise ValueError(
            f"Catalog slice mismatch for source_id={source_id}: "
            f"{canonical[inicio:fim]!r} != {ev_dict['trecho_exato']!r}"
        )

    pointer = str(ev_dict.get("ponteiro_json", ""))
    if not pointer.startswith("/"):
        raise ValueError(f"Invalid JSON pointer in catalog evidence: {pointer!r}")
    cur: object = record
    for raw_token in pointer[1:].split("/"):
        token = raw_token.replace("~1", "/").replace("~0", "~")
        if not isinstance(cur, dict) or token not in cur:
            raise KeyError(f"JSON pointer {pointer!r} not found on source_id={source_id}")
        cur = cur[token]
    return canonical, cur


def vote_record_evidence(
    meta: NormaMeta,
    vote_record: dict,
    *,
    papel: str = "votacao_sapl",
    votacoes_source: str = "votacoes.json",
) -> EvidenciaFonte:
    """Create exact canonical JSON evidence for a SAPL vote record in `votacoes.json`."""
    canonical = json.dumps(vote_record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    raw_id = vote_record.get("id")
    if isinstance(raw_id, int) and not isinstance(raw_id, bool) and raw_id > 0:
        locator = f"{votacoes_source}?id={raw_id}"
        source_id = raw_id
    else:
        raw_mid = vote_record["materia"] if "materia" in vote_record else vote_record.get("materia_id")
        locator = f"{votacoes_source}?materia={raw_mid}"
        source_id = meta.source_id
    return EvidenciaFonte(
        papel=papel,
        tipo_fonte="votacao_sapl",
        urn=meta.urn,
        source_id=source_id,
        url=meta.url_norma,
        snapshot=locator,
        sha256=digest,
        trecho_exato=canonical,
        inicio=0,
        fim=len(canonical),
        linha_inicio=1,
        linha_fim=1,
        ponteiro_json="",
    )


def resolve_vote_evidence(
    votacoes_path: Path,
    ev: EvidenciaFonte | dict,
) -> tuple[str, dict]:
    """Resolve a `votacao_sapl` evidence locator (`<file>?id=<vote_id>`) against `votacoes.json`."""
    ev_dict = asdict(ev) if isinstance(ev, EvidenciaFonte) else ev
    snapshot = str(ev_dict.get("snapshot", ""))
    if "?id=" not in snapshot:
        raise ValueError(f"Unsupported vote snapshot locator: {snapshot!r}")
    vote_id_str = snapshot.rsplit("?id=", 1)[1]
    if not vote_id_str.isdigit():
        raise ValueError(f"Invalid vote id in snapshot locator: {snapshot!r}")
    vote_id = int(vote_id_str)

    raw = json.loads(votacoes_path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        records = raw
    elif isinstance(raw, dict) and isinstance(raw.get("records"), list):
        records = raw["records"]
    else:
        raise ValueError(f"Expected JSON list or {{'records': [...]}} in {votacoes_path}")

    matches = [rec for rec in records if isinstance(rec, dict) and rec.get("id") == vote_id]
    if len(matches) != 1:
        raise KeyError(f"Expected 1 vote record with id={vote_id} in {votacoes_path}, found {len(matches)}")
    record = matches[0]

    canonical = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if digest != ev_dict["sha256"]:
        raise ValueError(f"Vote SHA-256 mismatch for id={vote_id}: {digest} != {ev_dict['sha256']}")

    inicio = int(ev_dict["inicio"])
    fim = int(ev_dict["fim"])
    if canonical[inicio:fim] != ev_dict["trecho_exato"]:
        raise ValueError(
            f"Vote slice mismatch for id={vote_id}: "
            f"{canonical[inicio:fim]!r} != {ev_dict['trecho_exato']!r}"
        )
    return canonical, record


def quorum_config_evidence(
    meta: NormaMeta,
    config: QuorumConfig | dict,
    *,
    papel: str = "config_quorum",
    config_source: str = "quorum_config.json",
) -> EvidenciaFonte:
    """Create canonical JSON evidence identifying the quorum rule/membership configuration."""
    raw_cfg = asdict(config) if isinstance(config, QuorumConfig) else dict(config)
    canonical = json.dumps(raw_cfg, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return EvidenciaFonte(
        papel=papel,
        tipo_fonte="config_quorum",
        urn=meta.urn,
        source_id=meta.source_id,
        url="",
        snapshot=config_source,
        sha256=digest,
        trecho_exato=canonical,
        inicio=0,
        fim=len(canonical),
        linha_inicio=1,
        linha_fim=1,
        ponteiro_json="",
    )


def text_span_evidence(
    meta: NormaMeta,
    parsed: ParsedNorma,
    span: TextSpan | None,
    papel: str,
) -> EvidenciaFonte:
    """Build exact source-evidence span from a parsed TextSpan."""
    if span is None:
        raise ValueError(f"Missing exact TextSpan for {meta.urn} ({papel})")
    if not parsed.source_sha256:
        raise ValueError(f"Missing source_sha256 for {meta.urn}")
    if not (0 <= span.inicio <= span.fim <= parsed.source_length):
        raise ValueError(f"Span out of bounds for {meta.urn}: {span}")
    return EvidenciaFonte(
        papel=papel,
        tipo_fonte="texto_extraido",
        urn=meta.urn,
        source_id=meta.source_id,
        url=meta.url_norma,
        snapshot=f"txt/{meta.source_id}.txt",
        sha256=parsed.source_sha256,
        trecho_exato=span.trecho_exato,
        inicio=span.inicio,
        fim=span.fim,
        linha_inicio=span.linha_inicio,
        linha_fim=span.linha_fim,
        ponteiro_json="",
    )


@dataclass
class Achado:
    id: str
    categoria: str
    grau: str  # "certo" | "provavel"
    urn_origem: str
    norma_origem: str
    url_origem: str
    urn_alvo: str
    norma_alvo: str
    url_alvo: str
    artigo: int
    paragrafo: int
    detalhe: str
    trecho: str
    teorema: str
    # Extra structured fields for Lean code generation
    payload: dict
    evidencia: Evidencia = "structurally_checked"
    evidencias: list[EvidenciaFonte] = field(default_factory=list)
    extracao: str = "nao_verificada"


def _is_leap(year: int) -> bool:
    return (year % 4 == 0 and year % 100 != 0) or year % 400 == 0


def _days_in_month(month: int, year: int) -> int:
    if month == 2:
        return 29 if _is_leap(year) else 28
    if month in (4, 6, 9, 11):
        return 30
    return 31


def _date_valid(day: int, month: int, year: int) -> bool:
    return 1 <= month <= 12 and 1 <= day <= _days_in_month(month, year)


def _iso_to_int(iso: str | None) -> int | None:
    if not iso or len(iso) < 10:
        return None
    digits = iso[:10].replace("-", "")
    if len(digits) == 8 and digits.isdigit():
        return int(digits)
    return None


def _norm_key(tipo_sigla: str, numero: str, ano: int) -> tuple[str, str, int]:
    clean_num = numero.replace(".", "").lstrip("0") or "0"
    return (tipo_sigla.upper(), clean_num, ano)


def _find_dups(seq: list[int]) -> list[int]:
    seen: set[int] = set()
    dups: list[int] = []
    for d in seq:
        if d in seen and d not in dups:
            dups.append(d)
        seen.add(d)
    return dups


def _find_bounded_gaps(seq: list[int], max_step: int = 10) -> list[tuple[int, int]]:
    if len(seq) < 2 or (seq[0] // 100) != 1:
        return []
    gaps: list[tuple[int, int]] = []
    for i in range(len(seq) - 1):
        a, b = seq[i], seq[i + 1]
        na, nb = a // 100, b // 100
        prev_n = (seq[i - 1] // 100) if i > 0 else 0
        next_n = (seq[i + 2] // 100) if i + 2 < len(seq) else 0
        if (prev_n and na < prev_n) or (next_n and next_n < nb):
            continue
        if na >= 1 and nb > na + 1 and (nb - na) <= max_step:
            gaps.append((a, b))
    return gaps


def _scope_label(art_desig: int, par_desig: int = 0, inc_desig: int = 0) -> str:
    parts = [decode_artigo(art_desig)]
    if par_desig:
        parts.append(decode_paragrafo(par_desig))
    if inc_desig:
        parts.append(f"inciso {decode_inciso(inc_desig)}")
    return ", ".join(parts)


def analyze_corpus(
    catalog: list[NormaMeta],
    parsed_by_urn: dict[str, ParsedNorma],
    quorum_config: QuorumConfig | dict | None = None,
    votacoes: list[dict] | dict | None = None,
    incomplete_materia_ids: list[int] | set[int] | None = None,
    quorum_config_source: str | None = None,
    votacoes_source: str | None = None,
    usable_text_source_ids: Collection[int] | None = None,
) -> tuple[list[Achado], dict]:
    """Analyze parsed norms and return (findings, summary)."""
    by_key: dict[tuple[str, str, int], NormaMeta] = {}
    urn_source_ids: dict[str, set[int]] = {}
    for meta in catalog:
        by_key[_norm_key(meta.tipo_sigla, meta.numero, meta.ano)] = meta
        urn_source_ids.setdefault(meta.urn, set()).add(meta.source_id)

    # 1. Propagate explicit repeals across the corpus
    revogada_norma: dict[str, list[str]] = {}
    revogada_norma_eventos: dict[str, list[tuple[int, NormaMeta, str, TextSpan | None]]] = {}
    revogado_artigo: dict[tuple[str, int], list[str]] = {}
    revogado_artigo_eventos: dict[tuple[str, int], list[tuple[NormaMeta, TextSpan | None]]] = {}

    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed:
            continue
        if parsed.self_revogada:
            revogada_norma.setdefault(meta.urn, []).append("cabecalho_oficial")
        meta_date = _iso_to_int(meta.data) or 0
        for rev in parsed.revogacoes:
            target = by_key.get(_norm_key(rev.target_tipo, rev.target_numero, rev.target_ano))
            if not target or target.urn == meta.urn:
                continue
            if rev.artigo == 0:
                revogada_norma.setdefault(target.urn, []).append(meta.urn)
                revogada_norma_eventos.setdefault(target.urn, []).append((meta_date, meta, rev.snippet, rev.span))
            else:
                revogado_artigo.setdefault((target.urn, rev.artigo), []).append(meta.urn)
                revogado_artigo_eventos.setdefault((target.urn, rev.artigo), []).append((meta, rev.span))

    achados: list[Achado] = []
    seq = 0

    def next_id(prefix: str) -> tuple[str, str]:
        nonlocal seq
        seq += 1
        return f"MCR-{seq:05d}", f"{prefix}_{seq:05d}"

    def _hierarquia_lean(tipo_sigla: str) -> str | None:
        t = tipo_sigla.upper()
        if t == "LO":
            return "leiOrdinaria"
        if t == "LC":
            return "leiComplementar"
        if t in ("LOM", "ELO"):
            return "leiOrganica"
        return None

    def _fmt_money(centavos: int, prefix: str = "R$") -> str:
        reais, cents = divmod(centavos, 100)
        return f"{prefix} {reais:_},{cents:02d}".replace("_", ".")

    def _fmt_brl(centavos: int) -> str:
        return _fmt_money(centavos, "R$")

    def _fmt_pct(centesimos: int) -> str:
        inteiros, frac = divmod(centesimos, 100)
        return f"{inteiros:_},{frac:02d}%".replace("_", ".")

    def _fmt_fine(scaled: int, unit: str) -> str:
        if unit == "BRL":
            return _fmt_brl(scaled)
        whole, frac = divmod(scaled, 100)
        whole_str = f"{whole:_}".replace("_", ".")
        if frac == 0:
            return f"{whole_str} {unit}"
        return f"{whole_str},{frac:02d} {unit}"

    # Track explicit article-level amendments from non-repealed norms (superseded clauses)
    alterado_artigo: set[tuple[str, int]] = set()
    for meta in catalog:
        if meta.urn in revogada_norma:
            continue
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed:
            continue
        for alt in parsed.artigos_alterados:
            target = by_key.get(_norm_key(alt.target_tipo, alt.target_numero, alt.target_ano))
            if target and target.urn != meta.urn:
                alterado_artigo.add((target.urn, alt.artigo))

    # 1b. Double repeals: a norm repealed in whole by two laws on strictly different dates
    for target_urn, events in revogada_norma_eventos.items():
        by_repealer: dict[str, tuple[int, NormaMeta, str, TextSpan | None]] = {}
        for ev_date, ev_meta, ev_snip, ev_span in events:
            if ev_date > 0 and ev_meta.urn not in by_repealer:
                by_repealer[ev_meta.urn] = (ev_date, ev_meta, ev_snip, ev_span)
        ordered = sorted(by_repealer.values(), key=lambda x: (x[0], x[1].urn))
        if len(ordered) >= 2:
            first_date, first_meta, _, first_span = ordered[0]
            target_meta = next((m for m in catalog if m.urn == target_urn), None)
            if target_meta is None:
                continue
            label_alvo = f"{target_meta.tipo_sigla} {target_meta.numero}/{target_meta.ano}"
            label_first = f"{first_meta.tipo_sigla} {first_meta.numero}/{first_meta.ano}"
            for sec_date, sec_meta, sec_snip, sec_span in ordered[1:]:
                if first_date < sec_date:
                    aid, thm = next_id("rev_dup")
                    label_sec = f"{sec_meta.tipo_sigla} {sec_meta.numero}/{sec_meta.ano}"
                    evidencias = [
                        text_span_evidence(first_meta, parsed_by_urn[first_meta.urn], first_span, "primeira_revogacao"),
                        catalog_field_evidence(first_meta, "data", "data_primeira_revogacao"),
                        text_span_evidence(sec_meta, parsed_by_urn[sec_meta.urn], sec_span, "segunda_revogacao"),
                        catalog_field_evidence(sec_meta, "data", "data_segunda_revogacao"),
                    ]
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="revogacao_duplicada",
                            grau="certo",
                            urn_origem=sec_meta.urn,
                            norma_origem=label_sec,
                            url_origem=sec_meta.url_norma,
                            urn_alvo=target_meta.urn,
                            norma_alvo=label_alvo,
                            url_alvo=target_meta.url_norma,
                            artigo=0,
                            paragrafo=0,
                            detalhe=f"{label_alvo} já revogada por {label_first} ({first_date}) e revogada novamente em {sec_date}",
                            trecho=sec_snip,
                            teorema=thm,
                            payload={"primeira": first_date, "segunda": sec_date},
                            evidencias=evidencias,
                            extracao="nao_verificada",
                        )
                    )

    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed:
            continue
        label_origem = f"{meta.tipo_sigla} {meta.numero}/{meta.ano}"
        data_sancao_int = _iso_to_int(meta.data)
        data_pub_int = _iso_to_int(meta.data_publicacao)

        # 1c. Publication date earlier than enactment/sanction date
        if data_sancao_int and data_pub_int and data_pub_int < data_sancao_int:
            aid, thm = next_id("pub_ant")
            evidencias = [
                catalog_field_evidence(meta, "data", "metadado_sancao"),
                catalog_field_evidence(meta, "data_publicacao", "metadado_publicacao"),
            ]
            pub_ant_verified = (
                decode_catalog_date_field_strict("data", evidencias[0].trecho_exato) == data_sancao_int
                and decode_catalog_date_field_strict("data_publicacao", evidencias[1].trecho_exato)
                == data_pub_int
            )
            achados.append(
                Achado(
                    id=aid,
                    categoria="publicacao_anterior_sancao",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=0,
                    paragrafo=0,
                    detalhe=f"Publicação ({data_pub_int}) anterior à sanção ({data_sancao_int})",
                    trecho=f"{evidencias[0].trecho_exato}; {evidencias[1].trecho_exato}",
                    teorema=thm,
                    payload={"data_sancao": data_sancao_int, "data_publicacao": data_pub_int},
                    evidencias=evidencias,
                    extracao="verificada_no_kernel" if pub_ant_verified else "nao_verificada",
                )
            )

        # 1d. Generic repeal clause post-LC 107/2001 (2001-04-27)
        if parsed.clausula_revogacao_generica and data_sancao_int and data_sancao_int >= 20010427:
            aid, thm = next_id("rev_gen")
            evidencias = [
                text_span_evidence(meta, parsed, parsed.clausula_revogacao_generica_span, "clausula_revogacao_generica"),
                catalog_field_evidence(meta, "data", "data_norma"),
            ]
            achados.append(
                Achado(
                    id=aid,
                    categoria="clausula_revogacao_generica",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=0,
                    paragrafo=0,
                    detalhe=f"Cláusula genérica de revogação vedada após LC 107/2001 ({data_sancao_int})",
                    trecho=parsed.clausula_revogacao_generica,
                    teorema=thm,
                    payload={"data_norma": data_sancao_int},
                    evidencias=evidencias,
                    extracao="nao_verificada",
                )
            )

        # 1e. Norm hierarchy violation: Lei Ordinária repealing or amending Lei Complementar / Lei Orgânica
        h_orig = _hierarquia_lean(meta.tipo_sigla)
        if h_orig == "leiOrdinaria":
            seen_hier: set[str] = set()
            for rev in parsed.revogacoes:
                target = by_key.get(_norm_key(rev.target_tipo, rev.target_numero, rev.target_ano))
                if not target or target.urn in seen_hier:
                    continue
                h_alvo = _hierarquia_lean(target.tipo_sigla)
                if h_alvo in ("leiComplementar", "leiOrganica"):
                    seen_hier.add(target.urn)
                    aid, thm = next_id("hier")
                    label_alvo = f"{target.tipo_sigla} {target.numero}/{target.ano}"
                    evidencias = [
                        text_span_evidence(meta, parsed, rev.span, "clausula_revogacao"),
                        catalog_field_evidence(meta, "tipo_sigla", "tipo_origem"),
                        catalog_field_evidence(target, "tipo_sigla", "tipo_alvo"),
                    ]
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="hierarquia_normativa",
                            grau="certo",
                            urn_origem=meta.urn,
                            norma_origem=label_origem,
                            url_origem=meta.url_norma,
                            urn_alvo=target.urn,
                            norma_alvo=label_alvo,
                            url_alvo=target.url_norma,
                            artigo=rev.artigo,
                            paragrafo=0,
                            detalhe=f"{label_origem} tenta revogar norma de hierarquia superior ({label_alvo})",
                            trecho=rev.snippet,
                            teorema=thm,
                            payload={"origem": h_orig, "alvo": h_alvo},
                            evidencias=evidencias,
                            extracao="nao_verificada",
                        )
                    )
            for alt in parsed.alteracoes:
                target = by_key.get(_norm_key(alt.target_tipo, alt.target_numero, alt.target_ano))
                if not target or target.urn in seen_hier:
                    continue
                h_alvo = _hierarquia_lean(target.tipo_sigla)
                if h_alvo in ("leiComplementar", "leiOrganica"):
                    seen_hier.add(target.urn)
                    aid, thm = next_id("hier")
                    label_alvo = f"{target.tipo_sigla} {target.numero}/{target.ano}"
                    evidencias = [
                        text_span_evidence(meta, parsed, alt.span, "clausula_alteracao"),
                        catalog_field_evidence(meta, "tipo_sigla", "tipo_origem"),
                        catalog_field_evidence(target, "tipo_sigla", "tipo_alvo"),
                    ]
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="hierarquia_normativa",
                            grau="certo",
                            urn_origem=meta.urn,
                            norma_origem=label_origem,
                            url_origem=meta.url_norma,
                            urn_alvo=target.urn,
                            norma_alvo=label_alvo,
                            url_alvo=target.url_norma,
                            artigo=0,
                            paragrafo=0,
                            detalhe=f"{label_origem} tenta alterar norma de hierarquia superior ({label_alvo})",
                            trecho=alt.snippet,
                            teorema=thm,
                            payload={"origem": h_orig, "alvo": h_alvo},
                            evidencias=evidencias,
                            extracao="nao_verificada",
                        )
                    )

        # 1f. LC 95/1998 art. 10, II: Parágrafo único + numbered § in the same article
        if not parsed.has_consolidated_history:
            for art in parsed.artigos:
                if art.revogado:
                    continue
                active_pars = sorted({p for p in art.paragrafos if p not in art.paragrafos_revogados})
                if 1 in active_pars and any(p >= 100 for p in active_pars):
                    aid, thm = next_id("par_conf")
                    evidencias: list[EvidenciaFonte] = []
                    if art.span is not None:
                        evidencias.append(text_span_evidence(meta, parsed, art.span, "artigo_conflitante"))
                    evidencias.append(
                        text_span_evidence(meta, parsed, art.paragrafo_spans.get(1), "paragrafo_unico")
                    )
                    for p in active_pars:
                        if p >= 100 and p in art.paragrafo_spans:
                            evidencias.append(
                                text_span_evidence(meta, parsed, art.paragrafo_spans[p], "paragrafo_numerado")
                            )
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="paragrafo_unico_com_numerado",
                            grau="certo",
                            urn_origem=meta.urn,
                            norma_origem=label_origem,
                            url_origem=meta.url_norma,
                            urn_alvo=meta.urn,
                            norma_alvo=label_origem,
                            url_alvo=meta.url_norma,
                            artigo=art.desig,
                            paragrafo=1,
                            detalhe=f"{decode_artigo(art.desig)} declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)",
                            trecho=" | ".join(ev.trecho_exato for ev in evidencias[:3]),
                            teorema=thm,
                            payload={"paragrafos": active_pars},
                            evidencias=evidencias,
                            extracao="nao_verificada",
                        )
                    )

        # 1g. Budget credit arithmetic (Lei 4.320/1964, art. 43)
        for cred in parsed.creditos_orcamentarios:
            soma = sum(cred.parcelas)
            if soma != cred.declarado:
                aid, thm = next_id("cred_soma")
                evidencias = [text_span_evidence(meta, parsed, cred.head_span, "credito_declarado")]
                for p_span in cred.parcela_spans:
                    evidencias.append(text_span_evidence(meta, parsed, p_span, "dotacao"))
                evidencias.append(text_span_evidence(meta, parsed, cred.total_span, "total_tabela"))
                cred_verified = False
                if cred.block_span is not None:
                    ev_bloco = text_span_evidence(meta, parsed, cred.block_span, "bloco_credito")
                    evidencias.append(ev_bloco)
                    cred_verified = is_supported_credit_block_strict(
                        ev_bloco.trecho_exato, cred.declarado, cred.parcelas
                    )
                achados.append(
                    Achado(
                        id=aid,
                        categoria="credito_adicional_soma_incorreta",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=0,
                        paragrafo=0,
                        detalhe=(
                            f"Soma das dotações ({_fmt_brl(soma)}) diverge do crédito "
                            f"declarado ({_fmt_brl(cred.declarado)})"
                        ),
                        trecho=cred.snippet,
                        teorema=thm,
                        payload={"declarado": cred.declarado, "parcelas": cred.parcelas},
                        evidencias=evidencias,
                        extracao="verificada_no_kernel" if cred_verified else "nao_verificada",
                    )
                )

        # 1h. Written-out numerals vs numeric amounts (BRL, historic currencies, and percentages)
        for num in parsed.numerais:
            if num.numerico != num.por_extenso:
                aid, thm = next_id("num_extenso")
                if num.unidade == "centavos":
                    prefix = "R$" if num.moeda in (None, "BRL") else num.moeda
                    fmt = lambda v, p=prefix: _fmt_money(v, p)
                elif num.unidade == "centesimos_percentuais":
                    fmt = _fmt_pct
                else:
                    raise ValueError(f"Unsupported numeral unit: {num.unidade}")
                payload: dict[str, object] = {
                    "unidade": num.unidade,
                    "numerico": num.numerico,
                    "por_extenso": num.por_extenso,
                    "par_original": num.par_original,
                }
                if num.unidade == "centavos" and num.moeda not in (None, "BRL"):
                    payload["moeda"] = num.moeda
                num_evidencias: list[EvidenciaFonte] = []
                num_verified = False
                if num.span is not None:
                    ev_num = text_span_evidence(meta, parsed, num.span, "numeral_extenso")
                    num_evidencias.append(ev_num)
                    raw_sym = num.raw_currency
                    if raw_sym is None and num.unidade == "centavos":
                        if ev_num.trecho_exato.startswith("Cr$"):
                            raw_sym = "Cr$"
                        elif ev_num.trecho_exato.startswith("CR$"):
                            raw_sym = "CR$"
                    needs_date = raw_sym in ("Cr$", "CR$")
                    if is_supported_numeral_quote_strict(ev_num.trecho_exato):
                        if needs_date:
                            if data_sancao_int is not None:
                                ev_data_norma = catalog_field_evidence(meta, "data", "data_norma")
                                if (
                                    decode_catalog_date_field_strict("data", ev_data_norma.trecho_exato)
                                    == data_sancao_int
                                ):
                                    num_evidencias.append(ev_data_norma)
                                    num_verified = True
                        else:
                            num_verified = True
                achados.append(
                    Achado(
                        id=aid,
                        categoria="numeral_extenso_divergente",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=0,
                        paragrafo=0,
                        detalhe=(
                            f"Valor numérico ({fmt(num.numerico)}) diverge do valor "
                            f"por extenso ({fmt(num.por_extenso)})"
                        ),
                        trecho=num.snippet,
                        teorema=thm,
                        payload=payload,
                        evidencias=num_evidencias,
                        extracao="verificada_no_kernel" if num_verified else "nao_verificada",
                    )
                )

        # Skip broken-reference checks if the citing norm itself was repealed
        citing_repealed = meta.urn in revogada_norma

        # 2. Duplicate article numbering (skip consolidated texts, double-scanned PDFs, and OCR misreads)
        dups: list[int] = []
        mono_ordem_spans: list[tuple[int, TextSpan]] = []
        if not parsed.has_consolidated_history and not parsed.has_duplicate_scan:
            ordem_pairs = parsed.artigos_ordem_spans
            ordem = [d for d, _ in ordem_pairs]
            filtered_pairs: list[tuple[int, TextSpan]] = []
            for idx, (desig, sp) in enumerate(ordem_pairs):
                n = desig // 100
                prev_n = (ordem[idx - 1] // 100) if idx > 0 else 0
                next_n = (ordem[idx + 1] // 100) if idx + 1 < len(ordem) else 0
                is_ocr_misread = False
                if (desig % 100) == 0:
                    if n >= 10 and (n % 10) in (0, 2, 8, 9):
                        base = n // 10
                        if (prev_n and base == prev_n + 1) or (next_n and base == next_n - 1):
                            is_ocr_misread = True
                        elif idx == 0 and base in (1, 4) and next_n and next_n <= 5:
                            is_ocr_misread = True
                    # Single-digit OCR confusion sandwiched cleanly between prev and prev+2 (e.g. 2, 8, 4 -> 3 misread as 8)
                    if prev_n > 0 and next_n == prev_n + 2 and n != prev_n + 1:
                        is_ocr_misread = True
                if not is_ocr_misread:
                    filtered_pairs.append((desig, sp))
            # Keep only locally monotonic occurrences so out-of-order OCR digit misreads
            # (e.g. "Art. 1, Art. 9, Art. 6... Art. 9" or "Art. 35, 38, 38, 35") are not flagged.
            for idx, (desig, sp) in enumerate(filtered_pairs):
                n = desig // 100
                prev_n = (filtered_pairs[idx - 1][0] // 100) if idx > 0 else 0
                next_n = (filtered_pairs[idx + 1][0] // 100) if idx + 1 < len(filtered_pairs) else 0
                if (prev_n and n < prev_n) or (next_n and n > next_n):
                    continue
                mono_ordem_spans.append((desig, sp))
            mono_ordem = [d for d, _ in mono_ordem_spans]
            all_desigs = set(parsed.artigos_ordem)
            dups = [
                desig
                for desig in _find_dups(mono_ordem)
                if (desig // 100) <= 1 or (((desig // 100) - 1) * 100) in all_desigs
            ]
            ordem_for_lean = mono_ordem
        else:
            ordem_for_lean = parsed.artigos_ordem
        if dups:
            aid, thm = next_id("dup")
            dup_set = set(dups)
            evidencias = [
                text_span_evidence(meta, parsed, sp, "artigo_duplicado")
                for d, sp in mono_ordem_spans
                if d in dup_set
            ]
            achados.append(
                Achado(
                    id=aid,
                    categoria="numeracao_duplicada",
                    grau="provavel",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=dups[0],
                    paragrafo=0,
                    detalhe=f"Artigo duplicado: {', '.join(decode_artigo(d) for d in dups)}",
                    trecho=" | ".join(ev.trecho_exato for ev in evidencias[:3]),
                    teorema=thm,
                    payload={"artigos_ordem": ordem_for_lean, "duplicados": dups},
                    evidencias=evidencias,
                    extracao="nao_verificada",
                )
            )

        # 2b. Expanded LC 95/1998 numbering & formatting checks (post-LC 95 norms with known date, confidence-gated)
        post_lc95 = data_sancao_int is not None and data_sancao_int >= LC95_EFFECTIVE_DATE
        clean_lc95_norm = (
            post_lc95
            and not parsed.has_consolidated_history
            and not parsed.has_duplicate_scan
            and not parsed.has_ocr_noise
        )
        if clean_lc95_norm:
            occs = parsed.artigo_ocorrencias

            # 2b.1 Article ordinal/cardinal formatting and Art. prefix (LC 95/1998, art. 10, I)
            seen_fmt: set[tuple[int, bool, bool]] = set()
            for occ in occs:
                if occ.suspect_ocr or occ.has_ocr_noise or occ.numero == 0:
                    continue
                valid_fmt = occ.usa_prefixo_art and (
                    (occ.numero <= 9 and occ.usa_ordinal) or (occ.numero >= 10 and not occ.usa_ordinal)
                )
                if valid_fmt:
                    continue
                fmt_key = (occ.desig, occ.usa_prefixo_art, occ.usa_ordinal)
                if fmt_key in seen_fmt:
                    continue
                seen_fmt.add(fmt_key)
                if not occ.usa_prefixo_art:
                    detalhe_fmt = (
                        f"{occ.raw_head}: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' "
                        f"em vez de '{occ.prefix}'"
                    )
                elif occ.numero <= 9:
                    detalhe_fmt = (
                        f"{occ.raw_head}: LC 95/1998, art. 10, I prevê numeração ordinal até o 9º"
                    )
                else:
                    detalhe_fmt = (
                        f"{occ.raw_head}: LC 95/1998, art. 10, I prevê numeração cardinal a partir do 10"
                    )
                aid, thm = next_id("fmt_art")
                evidencias_fmt: list[EvidenciaFonte] = []
                if occ.span is not None:
                    evidencias_fmt.append(text_span_evidence(meta, parsed, occ.span, "artigo_formatacao"))
                sancao_ev = catalog_field_evidence(meta, "data", "metadado_sancao")
                evidencias_fmt.append(sancao_ev)
                decoded_head = (
                    decode_lc95_article_heading_strict(evidencias_fmt[0].trecho_exato)
                    if occ.span is not None
                    else None
                )
                decoded_sancao = decode_sanction_date_strict(sancao_ev.trecho_exato)
                unambiguous_urn = len(urn_source_ids.get(meta.urn, ())) == 1
                extracao_fmt = (
                    "verificada_no_kernel"
                    if (
                        unambiguous_urn
                        and occ.span is not None
                        and decoded_head == (occ.numero, occ.usa_prefixo_art, occ.usa_ordinal)
                        and decoded_sancao == data_sancao_int
                        and decoded_sancao is not None
                        and decoded_sancao >= LC95_EFFECTIVE_DATE
                    )
                    else "nao_verificada"
                )
                achados.append(
                    Achado(
                        id=aid,
                        categoria="formatacao_artigo_lc95",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=occ.desig,
                        paragrafo=0,
                        detalhe=detalhe_fmt,
                        trecho=occ.snippet,
                        teorema=thm,
                        payload={
                            "numero": occ.numero,
                            "usa_prefixo_art": occ.usa_prefixo_art,
                            "usa_ordinal": occ.usa_ordinal,
                            "data_sancao": data_sancao_int,
                        },
                        evidencias=evidencias_fmt,
                        extracao=extracao_fmt,
                    )
                )

            # 2b.2 Bounded forward article gaps (adjacent increasing base pairs with trusted endpoints)
            if (
                not parsed.has_unparsed_artigo
                and not parsed.has_truncation
                and not parsed.anexos_opacos
                and len(occs) >= 2
                and occs[0].numero == 1
                and not occs[0].suspect_ocr
            ):
                art_seq = [o.desig for o in occs]
                for i in range(len(occs) - 1):
                    a_occ, b_occ = occs[i], occs[i + 1]
                    if (
                        a_occ.suspect_ocr
                        or b_occ.suspect_ocr
                        or a_occ.has_truncation
                        or a_occ.has_amendment_block
                        or a_occ.has_ocr_noise
                        or b_occ.has_ocr_noise
                    ):
                        continue
                    na, nb = a_occ.desig // 100, b_occ.desig // 100
                    prev_n = (occs[i - 1].desig // 100) if i > 0 else 0
                    next_n = (occs[i + 2].desig // 100) if i + 2 < len(occs) else 0
                    if (prev_n and na < prev_n) or (next_n and next_n < nb):
                        continue
                    if na >= 1 and nb > na + 1 and (nb - na) <= 20:
                        aid, thm = next_id("salto_art")
                        achados.append(
                            Achado(
                                id=aid,
                                categoria="salto_numeracao_artigo",
                                grau="provavel",
                                urn_origem=meta.urn,
                                norma_origem=label_origem,
                                url_origem=meta.url_norma,
                                urn_alvo=meta.urn,
                                norma_alvo=label_origem,
                                url_alvo=meta.url_norma,
                                artigo=b_occ.desig,
                                paragrafo=0,
                                detalhe=(
                                    f"Salto na numeração de artigos: {decode_artigo(a_occ.desig)} "
                                    f"seguido de {decode_artigo(b_occ.desig)}"
                                ),
                                trecho=b_occ.snippet,
                                teorema=thm,
                                payload={
                                    "sequencia": art_seq,
                                    "anterior": a_occ.desig,
                                    "posterior": b_occ.desig,
                                },
                                evidencias=[
                                    ev
                                    for ev in (
                                        text_span_evidence(meta, parsed, a_occ.span, "artigo_anterior")
                                        if a_occ.span is not None
                                        else None,
                                        text_span_evidence(meta, parsed, b_occ.span, "artigo_posterior")
                                        if b_occ.span is not None
                                        else None,
                                    )
                                    if ev is not None
                                ],
                            )
                        )

            # 2b.3 Per-occurrence child checks: lone § 1º, paragraph/inciso/alínea duplicates & gaps
            for occ in occs:
                if occ.has_ocr_noise or occ.has_amendment_block:
                    continue

                # Lone numbered paragraph (LC 95/1998, art. 10, II)
                if not occ.revogado and not occ.has_unparsed_paragrafo and not occ.has_truncation:
                    ativos = [p.desig for p in occ.paragrafos if not p.revogado]
                    revogados = [p.desig for p in occ.paragrafos if p.revogado]
                    if not revogados and (1 not in ativos) and ativos == [100]:
                        aid, thm = next_id("par_isolado")
                        achados.append(
                            Achado(
                                id=aid,
                                categoria="paragrafo_unico_numerado",
                                grau="provavel",
                                urn_origem=meta.urn,
                                norma_origem=label_origem,
                                url_origem=meta.url_norma,
                                urn_alvo=meta.urn,
                                norma_alvo=label_origem,
                                url_alvo=meta.url_norma,
                                artigo=occ.desig,
                                paragrafo=100,
                                detalhe=(
                                    f"{decode_artigo(occ.desig)} possui apenas § 1º; "
                                    f"LC 95/1998, art. 10, II prevê 'Parágrafo único'"
                                ),
                                trecho=occ.paragrafos[0].snippet,
                                teorema=thm,
                                payload={"ativos": ativos, "revogados": revogados},
                                evidencias=(
                                    [text_span_evidence(meta, parsed, occ.paragrafos[0].span, "paragrafo_isolado")]
                                    if occ.paragrafos[0].span is not None
                                    else []
                                ),
                            )
                        )

                # Sibling paragraph duplicates & gaps (numbered paragraphs only; include revoked slots)
                num_par_occs = [p for p in occ.paragrafos if p.desig >= 100]
                num_pars = [p.desig for p in num_par_occs]
                par_dups = _find_dups(num_pars)
                if par_dups:
                    aid, thm = next_id("par_dup")
                    dup_par_evs = [
                        text_span_evidence(meta, parsed, p.span, f"paragrafo_duplicado_{i + 1}")
                        for i, p in enumerate(p for p in num_par_occs if p.desig == par_dups[0] and p.span is not None)
                    ]
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="paragrafo_duplicado",
                            grau="provavel",
                            urn_origem=meta.urn,
                            norma_origem=label_origem,
                            url_origem=meta.url_norma,
                            urn_alvo=meta.urn,
                            norma_alvo=label_origem,
                            url_alvo=meta.url_norma,
                            artigo=occ.desig,
                            paragrafo=par_dups[0],
                            detalhe=(
                                f"Parágrafo duplicado em {decode_artigo(occ.desig)}: "
                                f"{', '.join(decode_paragrafo(d) for d in par_dups)}"
                            ),
                            trecho=occ.snippet,
                            teorema=thm,
                            payload={"sequencia": num_pars, "duplicados": par_dups},
                            evidencias=dup_par_evs,
                        )
                    )

                if not occ.has_unparsed_paragrafo and not occ.has_truncation and not parsed.has_truncation:
                    for a, b in _find_bounded_gaps(num_pars, max_step=10):
                        aid, thm = next_id("salto_par")
                        gap_par_evs: list[EvidenciaFonte] = []
                        for p1, p2 in zip(num_par_occs, num_par_occs[1:]):
                            if p1.desig == a and p2.desig == b:
                                if p1.span is not None:
                                    gap_par_evs.append(text_span_evidence(meta, parsed, p1.span, "paragrafo_anterior"))
                                if p2.span is not None:
                                    gap_par_evs.append(text_span_evidence(meta, parsed, p2.span, "paragrafo_posterior"))
                                break
                        achados.append(
                            Achado(
                                id=aid,
                                categoria="salto_numeracao_paragrafo",
                                grau="provavel",
                                urn_origem=meta.urn,
                                norma_origem=label_origem,
                                url_origem=meta.url_norma,
                                urn_alvo=meta.urn,
                                norma_alvo=label_origem,
                                url_alvo=meta.url_norma,
                                artigo=occ.desig,
                                paragrafo=b,
                                detalhe=(
                                    f"Salto na numeração de parágrafos em {decode_artigo(occ.desig)}: "
                                    f"{decode_paragrafo(a)} seguido de {decode_paragrafo(b)}"
                                ),
                                trecho=occ.snippet,
                                teorema=thm,
                                payload={"sequencia": num_pars, "anterior": a, "posterior": b},
                                evidencias=gap_par_evs,
                            )
                        )

                # Inciso scopes: article caput + each paragraph separately
                inciso_scopes = [
                    (0, occ.incisos, occ.has_unparsed_inciso, occ.has_truncation, occ.has_ocr_noise, occ.snippet)
                ]
                for par in occ.paragrafos:
                    inciso_scopes.append(
                        (par.desig, par.incisos, par.has_unparsed_inciso, par.has_truncation, par.has_ocr_noise, par.snippet)
                    )

                for par_desig, scope_incs, scope_unparsed, scope_trunc, scope_ocr, scope_snip in inciso_scopes:
                    if scope_ocr:
                        continue
                    inc_seq = [inc.desig for inc in scope_incs]
                    scope_str = _scope_label(occ.desig, par_desig)

                    inc_dups = _find_dups(inc_seq)
                    if inc_dups:
                        aid, thm = next_id("inc_dup")
                        dup_inc_evs = [
                            text_span_evidence(meta, parsed, inc.span, f"inciso_duplicado_{i + 1}")
                            for i, inc in enumerate(inc for inc in scope_incs if inc.desig == inc_dups[0] and inc.span is not None)
                        ]
                        achados.append(
                            Achado(
                                id=aid,
                                categoria="inciso_duplicado",
                                grau="provavel",
                                urn_origem=meta.urn,
                                norma_origem=label_origem,
                                url_origem=meta.url_norma,
                                urn_alvo=meta.urn,
                                norma_alvo=label_origem,
                                url_alvo=meta.url_norma,
                                artigo=occ.desig,
                                paragrafo=par_desig,
                                detalhe=(
                                    f"Inciso duplicado em {scope_str}: "
                                    f"{', '.join(decode_inciso(d) for d in inc_dups)}"
                                ),
                                trecho=scope_snip,
                                teorema=thm,
                                payload={"sequencia": inc_seq, "duplicados": inc_dups},
                                evidencias=dup_inc_evs,
                            )
                        )

                    if not scope_unparsed and not scope_trunc and not parsed.has_truncation:
                        for a, b in _find_bounded_gaps(inc_seq, max_step=10):
                            aid, thm = next_id("salto_inc")
                            gap_inc_evs: list[EvidenciaFonte] = []
                            for i1, i2 in zip(scope_incs, scope_incs[1:]):
                                if i1.desig == a and i2.desig == b:
                                    if i1.span is not None:
                                        gap_inc_evs.append(text_span_evidence(meta, parsed, i1.span, "inciso_anterior"))
                                    if i2.span is not None:
                                        gap_inc_evs.append(text_span_evidence(meta, parsed, i2.span, "inciso_posterior"))
                                    break
                            achados.append(
                                Achado(
                                    id=aid,
                                    categoria="salto_numeracao_inciso",
                                    grau="provavel",
                                    urn_origem=meta.urn,
                                    norma_origem=label_origem,
                                    url_origem=meta.url_norma,
                                    urn_alvo=meta.urn,
                                    norma_alvo=label_origem,
                                    url_alvo=meta.url_norma,
                                    artigo=occ.desig,
                                    paragrafo=par_desig,
                                    detalhe=(
                                        f"Salto na numeração de incisos em {scope_str}: "
                                        f"{decode_inciso(a)} seguido de {decode_inciso(b)}"
                                    ),
                                    trecho=scope_snip,
                                    teorema=thm,
                                    payload={"sequencia": inc_seq, "anterior": a, "posterior": b},
                                    evidencias=gap_inc_evs,
                                )
                            )

                    # Alínea scopes: each inciso separately
                    for inc in scope_incs:
                        if inc.has_ocr_noise:
                            continue
                        ali_seq = [al.desig for al in inc.alineas]
                        inc_scope_str = _scope_label(occ.desig, par_desig, inc.desig)

                        ali_dups = _find_dups(ali_seq)
                        if ali_dups:
                            aid, thm = next_id("ali_dup")
                            dup_ali_evs = [
                                text_span_evidence(meta, parsed, al.span, f"alinea_duplicada_{i + 1}")
                                for i, al in enumerate(al for al in inc.alineas if al.desig == ali_dups[0] and al.span is not None)
                            ]
                            achados.append(
                                Achado(
                                    id=aid,
                                    categoria="alinea_duplicada",
                                    grau="provavel",
                                    urn_origem=meta.urn,
                                    norma_origem=label_origem,
                                    url_origem=meta.url_norma,
                                    urn_alvo=meta.urn,
                                    norma_alvo=label_origem,
                                    url_alvo=meta.url_norma,
                                    artigo=occ.desig,
                                    paragrafo=par_desig,
                                    detalhe=(
                                        f"Alínea duplicada em {inc_scope_str}: "
                                        f"{', '.join(decode_alinea(d) for d in ali_dups)}"
                                    ),
                                    trecho=inc.snippet,
                                    teorema=thm,
                                    payload={"sequencia": ali_seq, "duplicados": ali_dups},
                                    evidencias=dup_ali_evs,
                                )
                            )

                        if not inc.has_unparsed_alinea and not inc.has_truncation and not parsed.has_truncation:
                            for a, b in _find_bounded_gaps(ali_seq, max_step=10):
                                aid, thm = next_id("salto_ali")
                                gap_ali_evs: list[EvidenciaFonte] = []
                                for a1, a2 in zip(inc.alineas, inc.alineas[1:]):
                                    if a1.desig == a and a2.desig == b:
                                        if a1.span is not None:
                                            gap_ali_evs.append(text_span_evidence(meta, parsed, a1.span, "alinea_anterior"))
                                        if a2.span is not None:
                                            gap_ali_evs.append(text_span_evidence(meta, parsed, a2.span, "alinea_posterior"))
                                        break
                                achados.append(
                                    Achado(
                                        id=aid,
                                        categoria="salto_numeracao_alinea",
                                        grau="provavel",
                                        urn_origem=meta.urn,
                                        norma_origem=label_origem,
                                        url_origem=meta.url_norma,
                                        urn_alvo=meta.urn,
                                        norma_alvo=label_origem,
                                        url_alvo=meta.url_norma,
                                        artigo=occ.desig,
                                        paragrafo=par_desig,
                                        detalhe=(
                                            f"Salto na numeração de alíneas em {inc_scope_str}: "
                                            f"{decode_alinea(a)} seguida de {decode_alinea(b)}"
                                        ),
                                        trecho=inc.snippet,
                                        teorema=thm,
                                        payload={"sequencia": ali_seq, "anterior": a, "posterior": b},
                                        evidencias=gap_ali_evs,
                                    )
                                )

        # 3. Impossible calendar dates & expired deadlines at publication
        pub_int = _iso_to_int(meta.data_publicacao or meta.data)
        for d in parsed.datas:
            if not _date_valid(d.dia, d.mes, d.ano):
                aid, thm = next_id("data_imp")
                ev_data = text_span_evidence(meta, parsed, d.span, "data_citada")
                decoded = decode_written_date_strict(ev_data.trecho_exato)
                extracao_mode = (
                    "verificada_no_kernel"
                    if decoded == (d.dia, d.mes, d.ano)
                    else "nao_verificada"
                )
                achados.append(
                    Achado(
                        id=aid,
                        categoria="data_impossivel",
                        grau="certo",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=0,
                        paragrafo=0,
                        detalhe=f"Data inexistente: {d.dia:02d}/{d.mes:02d}/{d.ano}",
                        trecho=d.snippet,
                        teorema=thm,
                        payload={"dia": d.dia, "mes": d.mes, "ano": d.ano},
                        evidencias=[ev_data],
                        extracao=extracao_mode,
                    )
                )
            elif d.is_prazo and pub_int is not None:
                prazo_int = d.ano * 10000 + d.mes * 100 + d.dia
                if prazo_int < pub_int:
                    aid, thm = next_id("prazo")
                    pub_field = "data_publicacao" if meta.data_publicacao else "data"
                    ev_prazo = text_span_evidence(meta, parsed, d.full_span or d.span, "prazo_citado")
                    ev_pub = catalog_field_evidence(meta, pub_field, "data_publicacao")
                    evidencias = [ev_prazo, ev_pub]
                    prazo_verified = (
                        bool(meta.data_publicacao)
                        and decode_deadline_strict(ev_prazo.trecho_exato) == prazo_int
                        and decode_catalog_date_field_strict("data_publicacao", ev_pub.trecho_exato)
                        == pub_int
                    )
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="prazo_vencido_na_publicacao",
                            grau="provavel",
                            urn_origem=meta.urn,
                            norma_origem=label_origem,
                            url_origem=meta.url_norma,
                            urn_alvo=meta.urn,
                            norma_alvo=label_origem,
                            url_alvo=meta.url_norma,
                            artigo=0,
                            paragrafo=0,
                            detalhe=f"Prazo {prazo_int} anterior à publicação {pub_int}",
                            trecho=d.snippet,
                            teorema=thm,
                            payload={"prazo": prazo_int, "publicacao": pub_int},
                            evidencias=evidencias,
                            extracao="verificada_no_kernel" if prazo_verified else "nao_verificada",
                        )
                    )

        # 4. Repeated adjacent words
        for rep in parsed.repeticoes:
            aid, thm = next_id("rep")
            evidencias = [text_span_evidence(meta, parsed, rep.span, "palavra_repetida")]
            achados.append(
                Achado(
                    id=aid,
                    categoria="palavra_repetida",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=0,
                    paragrafo=0,
                    detalhe=f'Palavra repetida: "{rep.palavra} {rep.palavra}"',
                    trecho=rep.snippet,
                    teorema=thm,
                    payload={"palavras": [rep.palavra, rep.palavra]},
                    evidencias=evidencias,
                    extracao="nao_verificada",
                )
            )

        # 5. Cross-references (only for non-repealed citing norms and non-repeal clauses)
        if citing_repealed:
            continue
        seen_rem_keys: set[tuple[str, int]] = set()
        self_repealed_targets: set[str] = set()
        for rem in parsed.remissoes:
            if rem.is_repeal_clause:
                t = by_key.get(_norm_key(rem.target_tipo, rem.target_numero, rem.target_ano))
                if t:
                    self_repealed_targets.add(t.urn)

        for rem in parsed.remissoes:
            if rem.is_repeal_clause:
                continue
            target = by_key.get(_norm_key(rem.target_tipo, rem.target_numero, rem.target_ano))
            if not target or target.urn == meta.urn:
                continue
            rem_dedup = (target.urn, rem.artigo)
            if rem_dedup in seen_rem_keys:
                continue
            seen_rem_keys.add(rem_dedup)
            label_alvo = f"{target.tipo_sigla} {target.numero}/{target.ano}"
            target_parsed = parsed_by_urn.get(target.urn)

            # Forward citation: unamended law cites a norm enacted in a later year
            target_date_int = _iso_to_int(target.data)
            snip_low = rem.snippet.lower()
            is_editorial_note = any(
                k in snip_low
                for k in ("(revogad", "(alterad", "(acrescid", "(incluíd", "(incluid", "(redação", "(redacao")
            )
            if (
                not parsed.has_consolidated_history
                and not is_editorial_note
                and target.ano > meta.ano
                and data_sancao_int
                and target_date_int
                and data_sancao_int < target_date_int
            ):
                aid, thm = next_id("rem_fut")
                evidencias = [
                    text_span_evidence(meta, parsed, rem.span, "remissao_origem"),
                    catalog_field_evidence(meta, "data", "data_origem"),
                    catalog_field_evidence(target, "data", "data_alvo"),
                ]
                achados.append(
                    Achado(
                        id=aid,
                        categoria="remissao_futura",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=target.urn,
                        norma_alvo=label_alvo,
                        url_alvo=target.url_norma,
                        artigo=rem.artigo,
                        paragrafo=rem.paragrafo,
                        detalhe=f"Norma de {data_sancao_int} cita norma posterior {label_alvo} ({target_date_int})",
                        trecho=rem.snippet,
                        teorema=thm,
                        payload={"data_origem": data_sancao_int, "data_alvo": target_date_int},
                        evidencias=evidencias,
                        extracao="nao_verificada",
                    )
                )

            if target.urn in revogada_norma:
                if meta.urn in revogada_norma[target.urn] or target.urn in self_repealed_targets:
                    continue
                if any(k in snip_low for k in ("revogad", "revoga ", "revoga-se", "revogam", "revogando")):
                    continue
                aid, thm = next_id("rem_norma_rev")
                evidencias = [text_span_evidence(meta, parsed, rem.span, "remissao_origem")]
                if target_parsed and target_parsed.self_revogada_span is not None:
                    evidencias.append(
                        text_span_evidence(target, target_parsed, target_parsed.self_revogada_span, "revogacao_alvo")
                    )
                elif revogada_norma_eventos.get(target.urn):
                    _, rev_meta, _, rev_span = revogada_norma_eventos[target.urn][0]
                    if rev_span is not None and rev_meta.urn in parsed_by_urn:
                        evidencias.append(
                            text_span_evidence(rev_meta, parsed_by_urn[rev_meta.urn], rev_span, "revogacao_alvo")
                        )
                achados.append(
                    Achado(
                        id=aid,
                        categoria="remissao_norma_revogada",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=target.urn,
                        norma_alvo=label_alvo,
                        url_alvo=target.url_norma,
                        artigo=rem.artigo,
                        paragrafo=rem.paragrafo,
                        detalhe=f"Remissão à norma revogada {label_alvo}",
                        trecho=rem.snippet,
                        teorema=thm,
                        payload={
                            "revogada": True,
                            "artigos": [],
                            "verificavel": True,
                            "anexos_opacos": False,
                            "remissao": {"artigo": rem.artigo, "paragrafo": rem.paragrafo, "inciso": 0},
                            "esperado": "normaRevogada",
                        },
                        evidencias=evidencias,
                        extracao="nao_verificada",
                    )
                )
                continue

            if rem.artigo == 0 or not target_parsed or not target_parsed.artigos:
                continue

            art_map: dict[int, ParsedArtigo] = {a.desig: a for a in target_parsed.artigos}
            target_art = art_map.get(rem.artigo)
            art_revoked = (target.urn, rem.artigo) in revogado_artigo or (
                target_art is not None and target_art.revogado
            )

            art_records = [
                {
                    "num": a.desig,
                    "revogado": a.revogado or ((target.urn, a.desig) in revogado_artigo),
                    "paragrafos": sorted(set(a.paragrafos)),
                    "paragrafos_revogados": sorted(set(a.paragrafos_revogados)),
                }
                for a in sorted(target_parsed.artigos, key=lambda x: x.desig)
            ]

            max_art = max(art_map) if art_map else 0
            max_art_num = max_art // 100
            # Require at least 3 parsed articles and high coverage, exclude interior OCR gaps,
            # and exclude OCR ordinal misreads ("Art. 9º" -> "Art. 92", "art. 1º" -> "art. 19").
            well_parsed = max_art_num >= 3 and len(art_map) >= max(3, int(max_art_num * 0.6))
            is_out_of_bounds = rem.artigo > max_art
            is_missing_suffix = (rem.artigo % 100) != 0 and ((rem.artigo // 100) * 100) in art_map
            rem_num = rem.artigo // 100
            is_ocr_ref_ordinal = (
                (rem.artigo % 100) == 0
                and rem_num >= 10
                and (rem_num % 10) in (0, 2, 8, 9)
                and ((rem_num // 10) * 100) in art_map
                and f"{rem_num}º" not in rem.snippet
                and f"{rem_num}°" not in rem.snippet
            )
            if (
                target_art is None
                and not target_parsed.anexos_opacos
                and target_parsed.has_closing_clause
                and well_parsed
                and not is_ocr_ref_ordinal
                and (is_out_of_bounds or is_missing_suffix)
            ):
                aid, thm = next_id("rem_art_inex")
                evidencias = [text_span_evidence(meta, parsed, rem.span, "remissao_origem")]
                last_art = max(target_parsed.artigos, key=lambda a: a.desig)
                if last_art.span is not None:
                    evidencias.append(
                        text_span_evidence(target, target_parsed, last_art.span, "ultimo_artigo_alvo")
                    )
                achados.append(
                    Achado(
                        id=aid,
                        categoria="remissao_artigo_inexistente",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=target.urn,
                        norma_alvo=label_alvo,
                        url_alvo=target.url_norma,
                        artigo=rem.artigo,
                        paragrafo=rem.paragrafo,
                        detalhe=f"{decode_artigo(rem.artigo)} não encontrado em {label_alvo}",
                        trecho=rem.snippet,
                        teorema=thm,
                        payload={
                            "revogada": False,
                            "artigos": art_records,
                            "verificavel": True,
                            "anexos_opacos": False,
                            "remissao": {"artigo": rem.artigo, "paragrafo": rem.paragrafo, "inciso": 0},
                            "esperado": "artigoInexistente",
                        },
                        evidencias=evidencias,
                        extracao="nao_verificada",
                    )
                )
            elif target_art is not None and art_revoked:
                aid, thm = next_id("rem_art_rev")
                evidencias = [text_span_evidence(meta, parsed, rem.span, "remissao_origem")]
                if target_art.span is not None:
                    evidencias.append(
                        text_span_evidence(target, target_parsed, target_art.span, "artigo_alvo_revogado")
                    )
                if revogado_artigo_eventos.get((target.urn, rem.artigo)):
                    rev_meta, rev_span = revogado_artigo_eventos[(target.urn, rem.artigo)][0]
                    if rev_span is not None and rev_meta.urn in parsed_by_urn:
                        evidencias.append(
                            text_span_evidence(rev_meta, parsed_by_urn[rev_meta.urn], rev_span, "revogacao_artigo_alvo")
                        )
                achados.append(
                    Achado(
                        id=aid,
                        categoria="remissao_artigo_revogado",
                        grau="provavel",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=target.urn,
                        norma_alvo=label_alvo,
                        url_alvo=target.url_norma,
                        artigo=rem.artigo,
                        paragrafo=rem.paragrafo,
                        detalhe=f"{decode_artigo(rem.artigo)} revogado em {label_alvo}",
                        trecho=rem.snippet,
                        teorema=thm,
                        payload={
                            "revogada": False,
                            "artigos": art_records,
                            "verificavel": True,
                            "anexos_opacos": False,
                            "remissao": {"artigo": rem.artigo, "paragrafo": rem.paragrafo, "inciso": 0},
                            "esperado": "artigoRevogado",
                        },
                        evidencias=evidencias,
                        extracao="nao_verificada",
                    )
                )

    by_urn = {m.urn: m for m in catalog}
    quorum_summary: dict | None = None
    if quorum_config is not None or votacoes is not None:
        quorum_report = evaluate_corpus_quorum(
            catalog,
            quorum_config=quorum_config,
            votacoes=votacoes,
            incomplete_materia_ids=incomplete_materia_ids,
        )
        quorum_summary = quorum_report["resumo"]
        raw_vote_records: list[dict] = (
            [r for r in (votacoes.get("records") or []) if isinstance(r, dict)]
            if isinstance(votacoes, dict)
            else ([r for r in votacoes if isinstance(r, dict)] if isinstance(votacoes, list) else [])
        )
        vote_by_id: dict[int, dict] = {}
        for rec in raw_vote_records:
            vid = rec.get("id")
            if isinstance(vid, int) and not isinstance(vid, bool) and vid > 0:
                vote_by_id[vid] = rec
        votacoes_label = votacoes_source or "votacoes.json"
        config_label = quorum_config_source or "quorum_config.json"

        for entry in quorum_report["registros"]:
            meta = by_urn.get(entry["urn"])
            if meta is None:
                continue
            regra_label = RULE_LABELS.get(entry["regra"], str(entry["regra"]))
            for rnd in eligible_approved_shortfall_rounds(entry):
                aid, thm = next_id("quorum")
                payload = {
                    "regra": entry["regra"],
                    "membros": entry["membros"],
                    "sim": rnd["sim"],
                    "nao": rnd["nao"],
                    "abstencoes": rnd["abstencoes"],
                    "limiar": entry["limiar"],
                    "materia_id": entry["materia_id"],
                    "votacao_id": rnd["votacao_id"],
                }
                if rnd.get("turno"):
                    payload["turno"] = rnd["turno"]
                quorum_evidencias = [catalog_field_evidence(meta, "urn", "norma_quorum")]
                vote_rec = vote_by_id.get(rnd["votacao_id"]) if rnd.get("votacao_id") is not None else None
                if vote_rec is None:
                    for rec in raw_vote_records:
                        raw_mid = rec["materia"] if "materia" in rec else rec.get("materia_id")
                        rec_sim = rec["numero_votos_sim"] if "numero_votos_sim" in rec else rec.get("sim")
                        rec_nao = rec["numero_votos_nao"] if "numero_votos_nao" in rec else rec.get("nao")
                        rec_abs = (
                            rec["numero_votos_abstencoes"]
                            if "numero_votos_abstencoes" in rec
                            else rec.get("abstencoes")
                        )
                        if (
                            raw_mid == entry["materia_id"]
                            and rec_sim == rnd["sim"]
                            and rec_nao == rnd["nao"]
                            and (rec_abs if rec_abs is not None else 0) == rnd["abstencoes"]
                        ):
                            vote_rec = rec
                            break
                if vote_rec is not None:
                    quorum_evidencias.append(
                        vote_record_evidence(meta, vote_rec, votacoes_source=votacoes_label)
                    )
                if quorum_config is not None:
                    quorum_evidencias.append(
                        quorum_config_evidence(meta, quorum_config, config_source=config_label)
                    )
                achados.append(
                    Achado(
                        id=aid,
                        categoria="quorum_insuficiente",
                        grau="certo",
                        urn_origem=meta.urn,
                        norma_origem=entry["norma"],
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=entry["norma"],
                        url_alvo=meta.url_norma,
                        artigo=0,
                        paragrafo=0,
                        detalhe=(
                            f"Votação aprovada com {rnd['sim']} votos sim, abaixo do limiar de "
                            f"{entry['limiar']} ({regra_label}, {entry['membros']} membros)"
                        ),
                        trecho=(
                            f"SAPL ({rnd['resultado_sapl']}): sim={rnd['sim']}, "
                            f"nao={rnd['nao']}, abstencoes={rnd['abstencoes']} "
                            f"(matéria {entry['materia_id']}, votação {rnd['votacao_id']})"
                        ),
                        teorema=thm,
                        payload=payload,
                        evidencias=quorum_evidencias,
                    )
                )

    # 6. Fine-range ordering and high-confidence incompatibility checks
    fine_audit_ranges: list[dict] = []
    fine_audit_pairs: list[dict] = []
    ordered_candidates: list[dict] = []
    inverted_count = 0
    ordered_count = 0

    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed or not parsed.faixas_multa:
            continue
        label_origem = f"{meta.tipo_sigla} {meta.numero}/{meta.ano}"
        norm_repealed = meta.urn in revogada_norma
        norm_verifiable = not parsed.has_duplicate_scan

        for fr in parsed.faixas_multa:
            clause_repealed = norm_repealed or fr.revogado or (meta.urn, fr.artigo) in revogado_artigo
            clause_superseded = (meta.urn, fr.artigo) in alterado_artigo
            operative = (not clause_repealed) and (not clause_superseded) and norm_verifiable
            ordered = fr.min_value <= fr.max_value

            offense_key: tuple[str, int, int, int] | None = None
            offense_key_str: str | None = None
            if fr.offense_ref is not None:
                ref = fr.offense_ref
                if ref["scope"] == "self":
                    offense_key = (meta.urn, ref["artigo"], ref["paragrafo"], ref["inciso"])
                else:
                    target = by_key.get(_norm_key(ref["target_tipo"], ref["target_numero"], ref["target_ano"]))
                    target_id = (
                        target.urn
                        if target is not None
                        else f"ext:{ref['target_tipo']}:{ref['target_numero']}/{ref['target_ano']}"
                    )
                    offense_key = (target_id, ref["artigo"], ref["paragrafo"], ref["inciso"])
                offense_key_str = (
                    f"{offense_key[0]}#art={offense_key[1]}&par={offense_key[2]}&inc={offense_key[3]}"
                )

            rec = {
                "urn": meta.urn,
                "norma": label_origem,
                "url": meta.url_norma,
                "artigo": fr.artigo,
                "paragrafo": fr.paragrafo,
                "inciso": fr.inciso,
                "min_value": fr.min_value,
                "max_value": fr.max_value,
                "unit": fr.unit,
                "raw_min": fr.raw_min,
                "raw_max": fr.raw_max,
                "raw_range": fr.raw_range,
                "clause_start": fr.clause_start,
                "clause_end": fr.clause_end,
                "range_start": fr.range_start,
                "range_end": fr.range_end,
                "start_line": fr.start_line,
                "end_line": fr.end_line,
                "offense_key": offense_key_str,
                "liable_party": fr.liable_party,
                "qualifiers": list(fr.qualifiers),
                "operative": operative,
                "ordered": ordered,
                "snippet": fr.snippet,
            }
            fine_audit_ranges.append(rec)

            if not operative:
                continue

            fr_span = TextSpan(
                inicio=fr.range_start,
                fim=fr.range_end,
                trecho_exato=fr.raw_range,
                linha_inicio=fr.start_line,
                linha_fim=fr.end_line,
            )

            if not ordered:
                inverted_count += 1
                aid, thm = next_id("multa_inv")
                ev_faixa = text_span_evidence(meta, parsed, fr_span, "faixa_multa")
                fine_verified = fr.unit in ("BRL", "UFM", "VR") and is_supported_fine_range_strict(
                    ev_faixa.trecho_exato
                )
                achados.append(
                    Achado(
                        id=aid,
                        categoria="multa_faixa_invertida",
                        grau="certo",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=fr.artigo,
                        paragrafo=fr.paragrafo,
                        detalhe=(
                            f"Faixa de multa invertida em {decode_artigo(fr.artigo)}: "
                            f"mínimo ({_fmt_fine(fr.min_value, fr.unit)}) maior que máximo "
                            f"({_fmt_fine(fr.max_value, fr.unit)})"
                        ),
                        trecho=fr.snippet,
                        teorema=thm,
                        payload={
                            "min_value": fr.min_value,
                            "max_value": fr.max_value,
                            "unit": fr.unit,
                            "raw_min": fr.raw_min,
                            "raw_max": fr.raw_max,
                            "clause_start": fr.clause_start,
                            "clause_end": fr.clause_end,
                            "range_start": fr.range_start,
                            "range_end": fr.range_end,
                            "start_line": fr.start_line,
                            "end_line": fr.end_line,
                            "inciso": fr.inciso,
                        },
                        evidencias=[ev_faixa],
                        extracao="verificada_no_kernel" if fine_verified else "nao_verificada",
                    )
                )
                continue

            ordered_count += 1
            if offense_key is not None and fr.liable_party is not None:
                ordered_candidates.append(
                    {
                        "rec": rec,
                        "meta": meta,
                        "parsed": parsed,
                        "span": fr_span,
                        "offense_key": offense_key,
                        "match_key": (
                            offense_key,
                            fr.unit,
                            fr.liable_party,
                            tuple(sorted(set(fr.qualifiers))),
                        ),
                    }
                )

    grouped_candidates: dict[tuple, list[dict]] = {}
    for cand in ordered_candidates:
        grouped_candidates.setdefault(cand["match_key"], []).append(cand)

    compatible_pairs = 0
    incompatible_pairs = 0
    for group in grouped_candidates.values():
        if len(group) < 2:
            continue
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                r1 = group[i]["rec"]
                r2 = group[j]["rec"]
                clause_id1 = (r1["urn"], r1["artigo"], r1["paragrafo"], r1["inciso"], r1["clause_start"])
                clause_id2 = (r2["urn"], r2["artigo"], r2["paragrafo"], r2["inciso"], r2["clause_start"])
                if clause_id1 == clause_id2:
                    continue
                lo1, hi1 = r1["min_value"], r1["max_value"]
                lo2, hi2 = r2["min_value"], r2["max_value"]
                compatible = max(lo1, lo2) <= min(hi1, hi2)
                pair_rec = {
                    "urn1": r1["urn"],
                    "norma1": r1["norma"],
                    "artigo1": r1["artigo"],
                    "paragrafo1": r1["paragrafo"],
                    "inciso1": r1["inciso"],
                    "lo1": lo1,
                    "hi1": hi1,
                    "range_start1": r1["range_start"],
                    "range_end1": r1["range_end"],
                    "start_line1": r1["start_line"],
                    "end_line1": r1["end_line"],
                    "urn2": r2["urn"],
                    "norma2": r2["norma"],
                    "artigo2": r2["artigo"],
                    "paragrafo2": r2["paragrafo"],
                    "inciso2": r2["inciso"],
                    "lo2": lo2,
                    "hi2": hi2,
                    "range_start2": r2["range_start"],
                    "range_end2": r2["range_end"],
                    "start_line2": r2["start_line"],
                    "end_line2": r2["end_line"],
                    "unit": r1["unit"],
                    "offense_key": r1["offense_key"],
                    "liable_party": r1["liable_party"],
                    "qualifiers": r1["qualifiers"],
                    "compatible": compatible,
                }
                fine_audit_pairs.append(pair_rec)
                if compatible:
                    compatible_pairs += 1
                else:
                    incompatible_pairs += 1
                    aid, thm = next_id("multa_inc")
                    achados.append(
                        Achado(
                            id=aid,
                            categoria="multa_faixas_incompativeis",
                            grau="provavel",
                            urn_origem=r1["urn"],
                            norma_origem=r1["norma"],
                            url_origem=r1["url"],
                            urn_alvo=r2["urn"],
                            norma_alvo=r2["norma"],
                            url_alvo=r2["url"],
                            artigo=r1["artigo"],
                            paragrafo=r1["paragrafo"],
                            detalhe=(
                                f"Faixas de multa incompatíveis ({r1['unit']}, {r1['liable_party']}): "
                                f"{r1['norma']} ({decode_artigo(r1['artigo'])}) fixa "
                                f"{_fmt_fine(lo1, r1['unit'])} a {_fmt_fine(hi1, r1['unit'])}, "
                                f"enquanto {r2['norma']} ({decode_artigo(r2['artigo'])}) fixa "
                                f"{_fmt_fine(lo2, r2['unit'])} a {_fmt_fine(hi2, r2['unit'])}"
                            ),
                            trecho=f"{r1['snippet']} || {r2['snippet']}",
                            teorema=thm,
                            payload={
                                "lo1": lo1,
                                "hi1": hi1,
                                "lo2": lo2,
                                "hi2": hi2,
                                "unit": r1["unit"],
                                "offense_key": r1["offense_key"],
                                "liable_party": r1["liable_party"],
                                "qualifiers": r1["qualifiers"],
                                "range1": {
                                    "urn": r1["urn"],
                                    "artigo": r1["artigo"],
                                    "paragrafo": r1["paragrafo"],
                                    "inciso": r1["inciso"],
                                    "clause_start": r1["clause_start"],
                                    "clause_end": r1["clause_end"],
                                    "range_start": r1["range_start"],
                                    "range_end": r1["range_end"],
                                    "start_line": r1["start_line"],
                                    "end_line": r1["end_line"],
                                },
                                "range2": {
                                    "urn": r2["urn"],
                                    "artigo": r2["artigo"],
                                    "paragrafo": r2["paragrafo"],
                                    "inciso": r2["inciso"],
                                    "clause_start": r2["clause_start"],
                                    "clause_end": r2["clause_end"],
                                    "range_start": r2["range_start"],
                                    "range_end": r2["range_end"],
                                    "start_line": r2["start_line"],
                                    "end_line": r2["end_line"],
                                },
                            },
                            evidencias=[
                                text_span_evidence(group[i]["meta"], group[i]["parsed"], group[i]["span"], "faixa_multa_1"),
                                text_span_evidence(group[j]["meta"], group[j]["parsed"], group[j]["span"], "faixa_multa_2"),
                            ],
                        )
                    )

    by_cat: dict[str, int] = {}
    by_extracao: dict[str, int] = {}
    for a in achados:
        by_cat[a.categoria] = by_cat.get(a.categoria, 0) + 1
        by_extracao[a.extracao] = by_extracao.get(a.extracao, 0) + 1

    revogadas_map: dict[str, str] = {}
    for target_urn, revokers in revogada_norma.items():
        target_meta = by_urn.get(target_urn)
        if not target_meta:
            continue
        labels: list[str] = []
        for rv in revokers:
            if rv == "cabecalho_oficial":
                labels.append("Cabeçalho oficial")
            elif rv in by_urn:
                rm = by_urn[rv]
                labels.append(f"{rm.tipo_sigla} {rm.numero}/{rm.ano}")
        revogadas_map[str(target_meta.source_id)] = ", ".join(dict.fromkeys(labels)) or "Revogada"

    fine_audit = {
        "total_ranges": len(fine_audit_ranges),
        "ordered_ranges": ordered_count,
        "inverted_ranges": inverted_count,
        "checked_pairs": len(fine_audit_pairs),
        "compatible_pairs": compatible_pairs,
        "incompatible_pairs": incompatible_pairs,
        "ranges": fine_audit_ranges,
        "pairs": fine_audit_pairs,
    }

    effective_usable_sids = (
        usable_text_source_ids
        if usable_text_source_ids is not None
        else {meta.source_id for meta in catalog if meta.urn in parsed_by_urn}
    )
    achados_por_legislatura = compute_legislature_aggregates(
        catalog,
        achados,
        usable_text_source_ids=effective_usable_sids,
    )

    summary = {
        "normas_no_catalogo": len(catalog),
        "normas_com_texto": len(parsed_by_urn),
        "normas_revogadas_detectadas": len(revogada_norma),
        "total_achados": len(achados),
        "por_categoria": by_cat,
        "por_extracao": by_extracao,
        "revogadas": revogadas_map,
        "faixas_multa": fine_audit,
        "achados_por_legislatura": achados_por_legislatura,
    }
    if quorum_summary is not None:
        summary["quorum"] = quorum_summary
    return achados, summary


def write_results(
    achados: list[Achado],
    summary: dict,
    out_dir: Path,
    quorum_report: dict | None = None,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "achados.json").write_text(
        json.dumps([asdict(a) for a in achados], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    summary_compact = dict(summary)
    fine_audit = summary.get("faixas_multa")
    if isinstance(fine_audit, dict):
        (out_dir / "faixas_multa.json").write_text(
            json.dumps(fine_audit, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        summary_compact["faixas_multa"] = {
            k: v for k, v in fine_audit.items() if k not in ("ranges", "pairs")
        }
    (out_dir / "resumo.json").write_text(
        json.dumps(summary_compact, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    if quorum_report is not None:
        write_quorum_report(quorum_report, out_dir)
    csv_fields = [
        "id",
        "categoria",
        "grau",
        "norma_origem",
        "url_origem",
        "norma_alvo",
        "url_alvo",
        "artigo",
        "paragrafo",
        "detalhe",
        "trecho",
        "teorema",
        "evidencia",
    ]
    with (out_dir / "achados.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=csv_fields)
        writer.writeheader()
        for a in achados:
            row = asdict(a)
            writer.writerow({k: row[k] for k in csv_fields})
