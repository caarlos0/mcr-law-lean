"""Cross-reference resolver and formal fault detector."""

from __future__ import annotations

from collections.abc import Collection
import csv
from datetime import date
import hashlib
import json
import re
from dataclasses import asdict, dataclass, field, fields as dataclass_fields
from pathlib import Path
from typing import Literal
import unicodedata

from scripts.desig import (
    decode_alinea,
    decode_artigo,
    decode_inciso,
    decode_paragrafo,
    encode_artigo,
    encode_paragrafo,
)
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


def decode_written_date_strict(quote: str) -> tuple[int, int, int] | None:
    """Decode strict written Portuguese date matching BrLaw.Evidencia.decodificarDataExtenso."""
    stripped = quote.strip(" \t\n\r")
    if not stripped:
        return None
    tokens = re.split(r"[ \t\n\r]+", stripped)
    if len(tokens) != 5:
        return None
    dia_tok, de1, mes_tok, de2, ano_tok = tokens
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


SUPPORTED_TIPO_SIGLA = frozenset(("LO", "LC", "LOM", "ELO", "DEC", "RES", "DL"))

_STRICT_ART_HEAD_RE = re.compile(
    r"^\s*art(?:igo)?\.?\s*(\d{1,4})(?:\s*[º°o])?(?:\s*-\s*([a-z]))?(?:[\.\s,;\-–—:]|$)",
    re.IGNORECASE,
)

_STRICT_CLOSING_MARKERS = (
    "entra em vigor",
    "entrara em vigor",
    "revogam-se as disposicoes em contrario",
    "revogadas as disposicoes em contrario",
    "data de sua publicacao",
)

_STRICT_CITACAO_RE = re.compile(
    r"^\s*"
    r"(?:(?:§\s*(?P<par1>\d{1,3})(?:\s*[º°o])?(?:\s*-\s*(?P<par1_suf>[A-Za-z]))?|"
    r"(?P<par1_u>par[áa]grafo\s+[úu]nico))\s*,?\s*d[oa]\s+)?"
    r"(?:art(?:igo)?\.?\s*(?P<art>\d{1,4})(?:\s*[º°o])?(?:\s*-\s*(?P<art_suf>[A-Za-z]))?\s*,?\s*"
    r"(?:(?:§\s*(?P<par2>\d{1,3})(?:\s*[º°o])?(?:\s*-\s*(?P<par2_suf>[A-Za-z]))?|"
    r"(?P<par2_u>par[áa]grafo\s+[úu]nico))\s*,?\s*)?"
    r"d[oa]\s+)?"
    r"(?P<tipo>lei\s+complementar|lei\s+municipal|lei\s+ordin[áa]ria|lei)\s+"
    r"(?:n[º°o\.]*\s*)?(?P<num>\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(?P<y_slash>\d{2,4})|"
    r"\s*,?\s*de\s+(?P<w_dia>\d{1,2})(?:\s*[º°])?\s+de\s+(?P<w_mes>[A-Za-zçÇáéíóúâêôãõ]+)\s+de\s+(?P<w_ano>\d{4}))"
    r"\s*$",
    re.IGNORECASE,
)

_STRICT_REVOGA_ARTIGO_RE = re.compile(
    r"^\s*(?:ficam?\s+revogad[ao]s?|revogam?-se|revogando-se|revoga)\s+"
    r"(?:(?:o|a)\s+)?art(?:igo)?\.?\s*(?P<art>\d{1,4})(?:\s*[º°o])?(?:\s*-\s*(?P<art_suf>[A-Za-z]))?\s*,?\s+"
    r"d[oa]\s+(?P<tipo>lei\s+complementar|lei\s+municipal|lei\s+ordin[áa]ria|lei)\s+"
    r"(?:n[º°o\.]*\s*)?(?P<num>\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(?P<y_slash>\d{2,4})|"
    r"\s*,?\s*de\s+(?P<w_dia>\d{1,2})(?:\s*[º°])?\s+de\s+(?P<w_mes>[A-Za-zçÇáéíóúâêôãõ]+)\s+de\s+(?P<w_ano>\d{4}))"
    r"\s*$",
    re.IGNORECASE,
)

_STRICT_REVOGA_NORMA_RE = re.compile(
    r"^\s*(?:ficam?\s+revogad[ao]s?|revogam?-se|revogando-se|revoga|"
    r"(?:revogadas?|revogando(?:-se)?)\s+as\s+disposi[çc][õo]es\s+em\s+contr[áa]rio\s*,?\s*(?:em\s+especial|especialmente))\s*"
    r"(?:,?\s*(?:na\s+[íi]ntegra|integralmente|em\s+seu\s+inteiro\s+teor|em\s+sua\s+totalidade|totalmente)\s*,?\s*)?"
    r"(?:(?:a|o)\s+)?(?P<tipo>lei\s+complementar|lei\s+municipal|lei\s+ordin[áa]ria|lei)\s+"
    r"(?:n[º°o\.]*\s*)?(?P<num>\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(?P<y_slash>\d{2,4})|"
    r"\s*,?\s*de\s+(?P<w_dia>\d{1,2})(?:\s*[º°])?\s+de\s+(?P<w_mes>[A-Za-zçÇáéíóúâêôãõ]+)\s+de\s+(?P<w_ano>\d{4}))"
    r"\s*$",
    re.IGNORECASE,
)


def _strip_ascii_lower(text: str) -> str:
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()


def _valid_iso_date_int(iso: str | None) -> int | None:
    if not iso or len(iso) != 10 or iso[4] != "-" or iso[7] != "-":
        return None
    y_s, m_s, d_s = iso[0:4], iso[5:7], iso[8:10]
    if not (y_s.isdigit() and m_s.isdigit() and d_s.isdigit()):
        return None
    y, m, d = int(y_s), int(m_s), int(d_s)
    if not _date_valid(d, m, y):
        return None
    return y * 10000 + m * 100 + d


def _parse_positive_norm_num(raw: str) -> int | None:
    cleaned = raw.strip().replace(".", "")
    if not cleaned or not cleaned.isdigit():
        return None
    val = int(cleaned)
    return val if val > 0 else None


def _decode_norm_year_and_date(
    y_slash: str | None,
    w_dia: str | None,
    w_mes: str | None,
    w_ano: str | None,
) -> tuple[int, int | None] | None:
    if y_slash is not None:
        val = int(y_slash)
        if len(y_slash) == 2:
            ano = 1900 + val if val >= 50 else 2000 + val
            return ano, None
        if len(y_slash) == 4 and 1800 <= val <= 2999:
            return val, None
        return None
    if w_dia and w_mes and w_ano:
        mes = STRICT_MONTHS_PT.get(_strip_ascii_lower(w_mes))
        if mes is None:
            return None
        dia, ano = int(w_dia), int(w_ano)
        if not (1800 <= ano <= 2999 and _date_valid(dia, mes, ano)):
            return None
        return ano, ano * 10000 + mes * 100 + dia
    return None


def decode_citation_strict(quote: str) -> dict | None:
    """Decode a cross-reference quote matching `BrLaw.Evidencia.decodificarCitacao`."""
    m = _STRICT_CITACAO_RE.match(quote)
    if not m:
        return None
    if (m.group("par1") or m.group("par1_u")) and (m.group("par2") or m.group("par2_u")):
        return None
    num = _parse_positive_norm_num(m.group("num"))
    if num is None:
        return None
    yd = _decode_norm_year_and_date(m.group("y_slash"), m.group("w_dia"), m.group("w_mes"), m.group("w_ano"))
    if yd is None:
        return None
    ano, data_escrita = yd
    tipo = "LC" if "complementar" in _strip_ascii_lower(m.group("tipo")) else "LO"
    art = 0
    if m.group("art"):
        art_n = int(m.group("art"))
        if art_n <= 0:
            return None
        art = encode_artigo(art_n, m.group("art_suf").upper() if m.group("art_suf") else None)
    par = 0
    if m.group("par1_u") or m.group("par2_u"):
        par = encode_paragrafo(unico=True)
    elif m.group("par1"):
        par_n = int(m.group("par1"))
        if par_n <= 0:
            return None
        par = encode_paragrafo(par_n, m.group("par1_suf").upper() if m.group("par1_suf") else None)
    elif m.group("par2"):
        par_n = int(m.group("par2"))
        if par_n <= 0:
            return None
        par = encode_paragrafo(par_n, m.group("par2_suf").upper() if m.group("par2_suf") else None)
    return {
        "tipo": tipo,
        "numero": num,
        "ano": ano,
        "artigo": art,
        "paragrafo": par,
        "data_escrita": data_escrita,
    }


def decode_repeal_clause_strict(quote: str) -> dict | None:
    """Decode an operative repeal clause matching `BrLaw.Evidencia.decodificarClausulaRevogacao`."""
    m = _STRICT_REVOGA_ARTIGO_RE.match(quote)
    if m:
        num = _parse_positive_norm_num(m.group("num"))
        yd = _decode_norm_year_and_date(m.group("y_slash"), m.group("w_dia"), m.group("w_mes"), m.group("w_ano"))
        art_n = int(m.group("art"))
        if num is None or yd is None or art_n <= 0:
            return None
        ano, data_escrita = yd
        tipo = "LC" if "complementar" in _strip_ascii_lower(m.group("tipo")) else "LO"
        art = encode_artigo(art_n, m.group("art_suf").upper() if m.group("art_suf") else None)
        return {"tipo": tipo, "numero": num, "ano": ano, "artigo": art, "data_escrita": data_escrita}
    m = _STRICT_REVOGA_NORMA_RE.match(quote)
    if m:
        num = _parse_positive_norm_num(m.group("num"))
        yd = _decode_norm_year_and_date(m.group("y_slash"), m.group("w_dia"), m.group("w_mes"), m.group("w_ano"))
        if num is None or yd is None:
            return None
        ano, data_escrita = yd
        tipo = "LC" if "complementar" in _strip_ascii_lower(m.group("tipo")) else "LO"
        return {"tipo": tipo, "numero": num, "ano": ano, "artigo": 0, "data_escrita": data_escrita}
    return None


def _article_header_span(span: TextSpan | None) -> TextSpan | None:
    """Slice an article-line TextSpan down to its exact heading (`Art. 1º`, `Art. 14-A.`)."""
    if span is None:
        return None
    m = _STRICT_ART_HEAD_RE.match(span.trecho_exato)
    if not m:
        return None
    head = span.trecho_exato[: m.end()].rstrip()
    if not head:
        return None
    return TextSpan(
        inicio=span.inicio,
        fim=span.inicio + len(head),
        linha_inicio=span.linha_inicio,
        linha_fim=span.linha_inicio,
        trecho_exato=head,
    )


def decode_article_header_strict(quote: str) -> int | None:
    """Decode an article heading matching `BrLaw.Evidencia.decodificarCabecalhoArtigo`."""
    m = _STRICT_ART_HEAD_RE.fullmatch(quote.strip())
    if not m:
        return None
    n = int(m.group(1))
    if n <= 0:
        return None
    suf = m.group(2).upper() if m.group(2) else None
    return encode_artigo(n, suf)


def decode_closing_clause_strict(quote: str) -> bool:
    """Match `BrLaw.Evidencia.decodificarClausulaEncerramento`."""
    norm = _strip_ascii_lower(quote)
    return any(marker in norm for marker in _STRICT_CLOSING_MARKERS)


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
    m = _RE_STRICT_SANCTION_DATE.fullmatch(quote)
    if not m:
        return None
    ano = int(m.group(1))
    mes = int(m.group(2))
    dia = int(m.group(3))
    try:
        date(ano, mes, dia)
    except ValueError:
        return None
    return ano * 10000 + mes * 100 + dia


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


def catalog_record_evidence(
    meta: NormaMeta,
    prefix: str,
    *,
    include_pub: bool = False,
    include_materia: bool = False,
) -> list[EvidenciaFonte]:
    """Emit all required named-role catalog field evidences for `BrLaw.Evidencia.EvidenciaCatalogo`."""
    evs = [
        catalog_field_evidence(meta, "source_id", f"{prefix}_source_id"),
        catalog_field_evidence(meta, "urn", f"{prefix}_urn"),
        catalog_field_evidence(meta, "tipo_sigla", f"{prefix}_tipo_sigla"),
        catalog_field_evidence(meta, "numero", f"{prefix}_numero"),
        catalog_field_evidence(meta, "ano", f"{prefix}_ano"),
        catalog_field_evidence(meta, "data", f"{prefix}_data"),
    ]
    if include_pub and meta.data_publicacao:
        evs.append(catalog_field_evidence(meta, "data_publicacao", f"{prefix}_data_publicacao"))
    if include_materia and meta.materia_id is not None:
        evs.append(catalog_field_evidence(meta, "materia_id", f"{prefix}_materia_id"))
    return evs


_NORMA_META_FIELDS = frozenset(f.name for f in dataclass_fields(NormaMeta))


def resolve_catalog_evidence(
    catalog_path: Path,
    ev: EvidenciaFonte | dict,
) -> tuple[str, object]:
    """Resolve a `catalogo_sapl` evidence locator against a saved `catalog.json` array.

    Selects the unique record matching `catalog.json?source_id=<id>`, reconstructs
    its canonical UTF-8 sorted-key JSON string (filling default `NormaMeta` fields
    when omitted on disk), verifies its SHA-256 and exact slice, and resolves the
    RFC 6901 `ponteiro_json` field pointer on that record.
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
    raw_record = matches[0]

    record = raw_record
    canonical = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if digest != ev_dict["sha256"] and set(raw_record.keys()).issubset(_NORMA_META_FIELDS):
        try:
            normalized = asdict(NormaMeta(**raw_record))
        except TypeError:
            normalized = None
        if normalized is not None:
            norm_canonical = json.dumps(normalized, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            norm_digest = hashlib.sha256(norm_canonical.encode("utf-8")).hexdigest()
            if norm_digest == ev_dict["sha256"]:
                record = normalized
                canonical = norm_canonical
                digest = norm_digest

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
    tokens = [t.replace("~1", "/").replace("~0", "~") for t in pointer[1:].split("/")]
    cur: object = record
    for token in tokens:
        if not isinstance(cur, dict) or token not in cur:
            raise KeyError(f"JSON pointer {pointer!r} not found on source_id={source_id}")
        cur = cur[token]
    if len(tokens) == 1:
        expected_entry = (
            f"{json.dumps(tokens[0], ensure_ascii=False)}:"
            f"{json.dumps(cur, ensure_ascii=False, sort_keys=True, separators=(',', ':'))}"
        )
        if ev_dict["trecho_exato"] != expected_entry:
            raise ValueError(
                f"Catalog pointer {pointer!r} does not match slice {ev_dict['trecho_exato']!r}"
            )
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


def resolve_quorum_config_evidence(
    config_path: Path,
    ev: EvidenciaFonte | dict,
) -> tuple[str, dict]:
    """Resolve a `config_quorum` evidence locator against a saved quorum config JSON file."""
    ev_dict = asdict(ev) if isinstance(ev, EvidenciaFonte) else ev
    raw = json.loads(config_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"Expected JSON object in {config_path}")

    candidates = [raw, asdict(QuorumConfig.from_dict(raw))]
    matched_canonical: str | None = None
    matched_dict: dict | None = None
    for cand in candidates:
        canonical = json.dumps(cand, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        if hashlib.sha256(canonical.encode("utf-8")).hexdigest() == ev_dict["sha256"]:
            matched_canonical = canonical
            matched_dict = cand
            break
    if matched_canonical is None or matched_dict is None:
        raw_canonical = json.dumps(raw, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        raw_digest = hashlib.sha256(raw_canonical.encode("utf-8")).hexdigest()
        raise ValueError(f"Quorum config SHA-256 mismatch: {raw_digest} != {ev_dict['sha256']}")

    inicio = int(ev_dict["inicio"])
    fim = int(ev_dict["fim"])
    if matched_canonical[inicio:fim] != ev_dict["trecho_exato"]:
        raise ValueError(
            f"Quorum config slice mismatch: {matched_canonical[inicio:fim]!r} != {ev_dict['trecho_exato']!r}"
        )
    return matched_canonical, matched_dict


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
    extracao_motivo: str = ""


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


def _resolve_as_of_date(catalog: list[NormaMeta], as_of_date: int | str | None) -> int:
    """Resolve a deterministic fixed cutoff date (YYYYMMDD), never using the system clock."""
    if isinstance(as_of_date, int) and not isinstance(as_of_date, bool):
        y, rem = divmod(as_of_date, 10000)
        m, d = divmod(rem, 100)
        if not (1800 <= y <= 9999 and _date_valid(d, m, y)):
            raise ValueError(f"Invalid as_of_date integer: {as_of_date}")
        return as_of_date
    if isinstance(as_of_date, str):
        parsed = _valid_iso_date_int(as_of_date)
        if parsed is None:
            raise ValueError(f"Invalid as_of_date ISO string: {as_of_date!r}")
        return parsed
    dates: list[int] = []
    for meta in catalog:
        d1 = _valid_iso_date_int(meta.data)
        if d1 is not None:
            dates.append(d1)
        d2 = _valid_iso_date_int(meta.data_publicacao)
        if d2 is not None:
            dates.append(d2)
    return max(dates) if dates else 99991231


def _catalog_meta_verifiable(meta: NormaMeta) -> bool:
    return (
        meta.source_id > 0
        and bool(meta.urn)
        and meta.tipo_sigla.upper() in SUPPORTED_TIPO_SIGLA
        and _parse_positive_norm_num(meta.numero) is not None
        and 1800 <= meta.ano <= 2999
        and _valid_iso_date_int(meta.data) is not None
    )


def _decoded_key_matches_meta(decoded: dict, meta: NormaMeta) -> bool:
    num = _parse_positive_norm_num(meta.numero)
    if num is None:
        return False
    if (
        decoded["tipo"] != meta.tipo_sigla.upper()
        or decoded["numero"] != num
        or decoded["ano"] != meta.ano
    ):
        return False
    data_escrita = decoded.get("data_escrita")
    if data_escrita is not None:
        meta_date = _valid_iso_date_int(meta.data)
        if meta_date is None or data_escrita != meta_date:
            return False
    return True


def analyze_corpus(
    catalog: list[NormaMeta],
    parsed_by_urn: dict[str, ParsedNorma],
    quorum_config: QuorumConfig | dict | None = None,
    votacoes: list[dict] | dict | None = None,
    incomplete_materia_ids: list[int] | set[int] | None = None,
    quorum_config_source: str | None = None,
    votacoes_source: str | None = None,
    usable_text_source_ids: Collection[int] | None = None,
    as_of_date: int | str | None = None,
) -> tuple[list[Achado], dict]:
    """Analyze parsed norms and return (findings, summary)."""
    data_corte = _resolve_as_of_date(catalog, as_of_date)
    by_key: dict[tuple[str, str, int], NormaMeta] = {}
    by_key_all: dict[tuple[str, str, int], list[NormaMeta]] = {}
    urn_source_ids: dict[str, set[int]] = {}
    for meta in catalog:
        k = _norm_key(meta.tipo_sigla, meta.numero, meta.ano)
        by_key[k] = meta
        by_key_all.setdefault(k, []).append(meta)
        urn_source_ids.setdefault(meta.urn, set()).add(meta.source_id)

    def _is_unique_key(meta: NormaMeta) -> bool:
        return len(by_key_all.get(_norm_key(meta.tipo_sigla, meta.numero, meta.ano), ())) == 1

    # 1. Propagate explicit repeals across the corpus
    revogada_norma: dict[str, list[str]] = {}
    revogada_norma_eventos: dict[str, list[tuple[int, NormaMeta, str, TextSpan | None]]] = {}
    revogado_artigo: dict[tuple[str, int], list[str]] = {}
    revogado_artigo_eventos: dict[tuple[str, int], list[tuple[int, NormaMeta, TextSpan | None]]] = {}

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
                revogado_artigo_eventos.setdefault((target.urn, rev.artigo), []).append((meta_date, meta, rev.span))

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
                        *catalog_record_evidence(target_meta, "cat_alvo"),
                        text_span_evidence(first_meta, parsed_by_urn[first_meta.urn], first_span, "primeira_revogacao"),
                        *catalog_record_evidence(first_meta, "cat_rev1"),
                        text_span_evidence(sec_meta, parsed_by_urn[sec_meta.urn], sec_span, "segunda_revogacao"),
                        *catalog_record_evidence(sec_meta, "cat_rev2"),
                    ]
                    dec1 = decode_repeal_clause_strict(first_span.trecho_exato) if first_span else None
                    dec2 = decode_repeal_clause_strict(sec_span.trecho_exato) if sec_span else None
                    extracao_mode = "nao_verificada"
                    extracao_motivo = ""
                    if not (_is_unique_key(target_meta) and _is_unique_key(first_meta) and _is_unique_key(sec_meta)):
                        extracao_motivo = "chave_catalogo_ambigua"
                    elif not (
                        _catalog_meta_verifiable(target_meta)
                        and _catalog_meta_verifiable(first_meta)
                        and _catalog_meta_verifiable(sec_meta)
                    ):
                        extracao_motivo = "catalogo_incompleto_ou_invalido"
                    elif (
                        first_meta.urn == sec_meta.urn
                        or first_meta.urn == target_meta.urn
                        or sec_meta.urn == target_meta.urn
                    ):
                        extracao_motivo = "emissor_invalido"
                    elif (
                        dec1 is None
                        or dec2 is None
                        or dec1["artigo"] != 0
                        or dec2["artigo"] != 0
                        or not _decoded_key_matches_meta(dec1, target_meta)
                        or not _decoded_key_matches_meta(dec2, target_meta)
                    ):
                        extracao_motivo = "clausula_revogacao_nao_decodificavel"
                    elif (
                        _valid_iso_date_int(first_meta.data) != first_date
                        or _valid_iso_date_int(sec_meta.data) != sec_date
                    ):
                        extracao_motivo = "data_invalida"
                    else:
                        extracao_mode = "verificada_no_kernel"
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
                            payload={
                                "primeira": first_date,
                                "segunda": sec_date,
                                "base_data": "sancaoCatalogo",
                            },
                            evidencias=evidencias,
                            extracao=extracao_mode,
                            extracao_motivo=extracao_motivo,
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
                    extracao="nao_verificada",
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
                        extracao="nao_verificada",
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
                        evidencias=(
                            [text_span_evidence(meta, parsed, num.span, "numeral_extenso")]
                            if num.span is not None
                            else []
                        ),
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
                    evidencias = [
                        text_span_evidence(meta, parsed, d.full_span or d.span, "prazo_citado"),
                        catalog_field_evidence(meta, pub_field, "data_publicacao"),
                    ]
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
                            extracao="nao_verificada",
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
                    *catalog_record_evidence(meta, "cat_origem"),
                    *catalog_record_evidence(target, "cat_alvo"),
                ]
                dec_cit = decode_citation_strict(rem.span.trecho_exato) if rem.span else None
                extracao_mode = "nao_verificada"
                extracao_motivo = ""
                if not _is_unique_key(target):
                    extracao_motivo = "chave_catalogo_ambigua"
                elif not (_catalog_meta_verifiable(meta) and _catalog_meta_verifiable(target)):
                    extracao_motivo = "catalogo_incompleto_ou_invalido"
                elif meta.urn == target.urn:
                    extracao_motivo = "auto_remissao"
                elif (
                    dec_cit is None
                    or dec_cit["artigo"] != rem.artigo
                    or dec_cit["paragrafo"] != rem.paragrafo
                    or not _decoded_key_matches_meta(dec_cit, target)
                ):
                    extracao_motivo = "citacao_nao_decodificavel_ou_conflito_data"
                elif (
                    _valid_iso_date_int(meta.data) != data_sancao_int
                    or _valid_iso_date_int(target.data) != target_date_int
                ):
                    extracao_motivo = "data_invalida"
                else:
                    extracao_mode = "verificada_no_kernel"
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
                        payload={
                            "data_origem": data_sancao_int,
                            "data_alvo": target_date_int,
                            "artigo": rem.artigo,
                            "paragrafo": rem.paragrafo,
                        },
                        evidencias=evidencias,
                        extracao=extracao_mode,
                        extracao_motivo=extracao_motivo,
                    )
                )

            if target.urn in revogada_norma:
                if meta.urn in revogada_norma[target.urn] or target.urn in self_repealed_targets:
                    continue
                if (
                    target_parsed is not None
                    and target_parsed.self_revogada_ref is not None
                    and target_parsed.self_revogada_ref == _norm_key(meta.tipo_sigla, meta.numero, meta.ano)
                ):
                    continue
                if any(k in snip_low for k in ("revogad", "revoga ", "revoga-se", "revogam", "revogando")):
                    continue
                aid, thm = next_id("rem_norma_rev")
                operative_evs = sorted(
                    (
                        (ev_date, ev_meta, ev_span)
                        for ev_date, ev_meta, _, ev_span in revogada_norma_eventos.get(target.urn, [])
                        if ev_meta.urn != meta.urn
                        and ev_meta.urn != target.urn
                        and ev_span is not None
                        and ev_meta.urn in parsed_by_urn
                    ),
                    key=lambda x: (x[0] if x[0] > 0 else 99999999, x[1].urn),
                )
                evidencias = [text_span_evidence(meta, parsed, rem.span, "remissao_origem")]
                extracao_mode = "nao_verificada"
                extracao_motivo = ""
                resultado_temporal = "dataDesconhecida"
                rev_date_chosen = 0

                if operative_evs:
                    rev_date_chosen, rev_meta, rev_span = operative_evs[0]
                    evidencias.extend(catalog_record_evidence(meta, "cat_origem"))
                    evidencias.extend(catalog_record_evidence(target, "cat_alvo"))
                    evidencias.append(
                        text_span_evidence(rev_meta, parsed_by_urn[rev_meta.urn], rev_span, "revogacao_alvo")
                    )
                    evidencias.extend(catalog_record_evidence(rev_meta, "cat_revogadora"))
                    orig_d = _valid_iso_date_int(meta.data)
                    rev_d = _valid_iso_date_int(rev_meta.data)
                    if orig_d is not None and rev_d is not None:
                        if rev_d > data_corte:
                            resultado_temporal = "revogadaAposCorte"
                        elif rev_d <= orig_d:
                            resultado_temporal = "jaQuebradaNaOrigem"
                        else:
                            resultado_temporal = "quebrouEmVida"
                    dec_cit = decode_citation_strict(rem.span.trecho_exato) if rem.span else None
                    dec_rev = decode_repeal_clause_strict(rev_span.trecho_exato)
                    if not (_is_unique_key(target) and _is_unique_key(rev_meta)):
                        extracao_motivo = "chave_catalogo_ambigua"
                    elif not (
                        _catalog_meta_verifiable(meta)
                        and _catalog_meta_verifiable(target)
                        and _catalog_meta_verifiable(rev_meta)
                    ):
                        extracao_motivo = "catalogo_incompleto_ou_invalido"
                    elif resultado_temporal == "revogadaAposCorte":
                        extracao_motivo = "revogada_apos_corte"
                    elif resultado_temporal not in ("jaQuebradaNaOrigem", "quebrouEmVida"):
                        extracao_motivo = "data_desconhecida"
                    elif (
                        dec_cit is None
                        or dec_cit["artigo"] != rem.artigo
                        or dec_cit["paragrafo"] != rem.paragrafo
                        or not _decoded_key_matches_meta(dec_cit, target)
                    ):
                        extracao_motivo = "citacao_nao_decodificavel_ou_conflito_data"
                    elif (
                        dec_rev is None
                        or dec_rev["artigo"] != 0
                        or not _decoded_key_matches_meta(dec_rev, target)
                    ):
                        extracao_motivo = "clausula_revogacao_nao_decodificavel"
                    else:
                        extracao_mode = "verificada_no_kernel"
                else:
                    extracao_motivo = "cabecalho_consolidado_sem_clausula_operativa"
                    if target_parsed and target_parsed.self_revogada_span is not None:
                        evidencias.append(
                            text_span_evidence(
                                target, target_parsed, target_parsed.self_revogada_span, "revogacao_alvo"
                            )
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
                            "base_data": "sancaoCatalogo",
                            "data_corte": data_corte,
                            "resultado_temporal": resultado_temporal,
                            "data_revogacao": rev_date_chosen,
                        },
                        evidencias=evidencias,
                        extracao=extracao_mode,
                        extracao_motivo=extracao_motivo,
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
                ordered_arts = sorted(
                    (a for a in target_parsed.artigos if a.span is not None),
                    key=lambda a: a.span.inicio,  # type: ignore[union-attr]
                )
                ordered_header_pairs = [
                    (a, _article_header_span(a.span))
                    for a in ordered_arts
                ]
                dec_cit = decode_citation_strict(rem.span.trecho_exato) if rem.span else None
                headers_ok = (
                    len(ordered_header_pairs) >= 3
                    and len(ordered_header_pairs) <= 120
                    and all(hs is not None for _, hs in ordered_header_pairs)
                    and all(
                        ordered_header_pairs[i][1].fim <= ordered_header_pairs[i + 1][1].inicio  # type: ignore[union-attr]
                        for i in range(len(ordered_header_pairs) - 1)
                    )
                    and all(
                        decode_article_header_strict(hs.trecho_exato) == a.desig  # type: ignore[union-attr]
                        and a.desig != rem.artigo
                        for a, hs in ordered_header_pairs
                    )
                )
                extracao_mode = "nao_verificada"
                extracao_motivo = ""
                if not _is_unique_key(target):
                    extracao_motivo = "chave_catalogo_ambigua"
                elif not (_catalog_meta_verifiable(meta) and _catalog_meta_verifiable(target)):
                    extracao_motivo = "catalogo_incompleto_ou_invalido"
                elif (
                    target_parsed.has_ocr_noise
                    or target_parsed.has_unparsed_artigo
                    or target_parsed.has_truncation
                    or target_parsed.has_duplicate_scan
                ):
                    extracao_motivo = "texto_alvo_incompleto_ou_ruidoso"
                elif (
                    target_parsed.closing_clause_span is None
                    or not decode_closing_clause_strict(target_parsed.closing_clause_span.trecho_exato)
                ):
                    extracao_motivo = "clausula_encerramento_ausente"
                elif (
                    dec_cit is None
                    or dec_cit["artigo"] != rem.artigo
                    or dec_cit["paragrafo"] != rem.paragrafo
                    or not _decoded_key_matches_meta(dec_cit, target)
                ):
                    extracao_motivo = "citacao_nao_decodificavel_ou_conflito_data"
                elif not headers_ok:
                    extracao_motivo = "cabecalhos_artigos_nao_verificaveis"
                else:
                    extracao_mode = "verificada_no_kernel"

                evidencias = [text_span_evidence(meta, parsed, rem.span, "remissao_origem")]
                if extracao_mode == "verificada_no_kernel":
                    evidencias.extend(catalog_record_evidence(meta, "cat_origem"))
                    evidencias.extend(catalog_record_evidence(target, "cat_alvo"))
                    for idx_a, (_, hs) in enumerate(ordered_header_pairs, start=1):
                        evidencias.append(
                            text_span_evidence(target, target_parsed, hs, f"artigo_alvo_{idx_a:03d}")
                        )
                    evidencias.append(
                        text_span_evidence(
                            target, target_parsed, target_parsed.closing_clause_span, "encerramento_alvo"
                        )
                    )
                else:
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
                        extracao=extracao_mode,
                        extracao_motivo=extracao_motivo,
                    )
                )
            elif target_art is not None and art_revoked:
                aid, thm = next_id("rem_art_rev")
                operative_art_evs = sorted(
                    (
                        (ev_date, ev_meta, ev_span)
                        for ev_date, ev_meta, ev_span in revogado_artigo_eventos.get((target.urn, rem.artigo), [])
                        if ev_meta.urn != meta.urn
                        and ev_meta.urn != target.urn
                        and ev_span is not None
                        and ev_meta.urn in parsed_by_urn
                    ),
                    key=lambda x: (x[0] if x[0] > 0 else 99999999, x[1].urn),
                )
                target_art_head_span = _article_header_span(target_art.span)
                evidencias = [text_span_evidence(meta, parsed, rem.span, "remissao_origem")]
                if target_art_head_span is not None:
                    evidencias.append(
                        text_span_evidence(target, target_parsed, target_art_head_span, "artigo_alvo_revogado")
                    )
                elif target_art.span is not None:
                    evidencias.append(
                        text_span_evidence(target, target_parsed, target_art.span, "artigo_alvo_revogado")
                    )
                extracao_mode = "nao_verificada"
                extracao_motivo = ""
                resultado_temporal = "dataDesconhecida"
                rev_art_date = 0

                if operative_art_evs:
                    rev_art_date, rev_meta, rev_span = operative_art_evs[0]
                    evidencias.extend(catalog_record_evidence(meta, "cat_origem"))
                    evidencias.extend(catalog_record_evidence(target, "cat_alvo"))
                    evidencias.append(
                        text_span_evidence(rev_meta, parsed_by_urn[rev_meta.urn], rev_span, "revogacao_artigo_alvo")
                    )
                    evidencias.extend(catalog_record_evidence(rev_meta, "cat_revogadora"))
                    orig_d = _valid_iso_date_int(meta.data)
                    rev_d = _valid_iso_date_int(rev_meta.data)
                    if orig_d is not None and rev_d is not None:
                        if rev_d > data_corte:
                            resultado_temporal = "revogadaAposCorte"
                        elif rev_d <= orig_d:
                            resultado_temporal = "jaQuebradaNaOrigem"
                        else:
                            resultado_temporal = "quebrouEmVida"
                    dec_cit = decode_citation_strict(rem.span.trecho_exato) if rem.span else None
                    dec_rev = decode_repeal_clause_strict(rev_span.trecho_exato)
                    dec_art = (
                        decode_article_header_strict(target_art_head_span.trecho_exato)
                        if target_art_head_span is not None
                        else None
                    )
                    if not (_is_unique_key(target) and _is_unique_key(rev_meta)):
                        extracao_motivo = "chave_catalogo_ambigua"
                    elif not (
                        _catalog_meta_verifiable(meta)
                        and _catalog_meta_verifiable(target)
                        and _catalog_meta_verifiable(rev_meta)
                    ):
                        extracao_motivo = "catalogo_incompleto_ou_invalido"
                    elif resultado_temporal == "revogadaAposCorte":
                        extracao_motivo = "revogada_apos_corte"
                    elif resultado_temporal not in ("jaQuebradaNaOrigem", "quebrouEmVida"):
                        extracao_motivo = "data_desconhecida"
                    elif dec_art != rem.artigo:
                        extracao_motivo = "cabecalho_artigo_nao_decodificavel"
                    elif (
                        dec_cit is None
                        or dec_cit["artigo"] != rem.artigo
                        or dec_cit["paragrafo"] != rem.paragrafo
                        or not _decoded_key_matches_meta(dec_cit, target)
                    ):
                        extracao_motivo = "citacao_nao_decodificavel_ou_conflito_data"
                    elif (
                        dec_rev is None
                        or dec_rev["artigo"] != rem.artigo
                        or not _decoded_key_matches_meta(dec_rev, target)
                    ):
                        extracao_motivo = "clausula_revogacao_artigo_nao_decodificavel"
                    else:
                        extracao_mode = "verificada_no_kernel"
                else:
                    extracao_motivo = "marcador_inline_sem_data"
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
                            "base_data": "sancaoCatalogo",
                            "data_corte": data_corte,
                            "resultado_temporal": resultado_temporal,
                            "data_revogacao": rev_art_date,
                        },
                        evidencias=evidencias,
                        extracao=extracao_mode,
                        extracao_motivo=extracao_motivo,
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
        vote_id_counts: dict[int, int] = {}
        for rec in raw_vote_records:
            vid = rec.get("id")
            if isinstance(vid, int) and not isinstance(vid, bool) and vid > 0:
                vote_id_counts[vid] = vote_id_counts.get(vid, 0) + 1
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
                vid = rnd.get("votacao_id")
                has_unique_vote_id = (
                    isinstance(vid, int)
                    and not isinstance(vid, bool)
                    and vid > 0
                    and vote_id_counts.get(vid, 0) == 1
                )
                vote_rec = vote_by_id.get(vid) if has_unique_vote_id else None
                fallback_vote_rec = vote_rec
                if fallback_vote_rec is None:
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
                            fallback_vote_rec = rec
                            break
                extracao_mode = "nao_verificada"
                extracao_motivo = ""
                if not has_unique_vote_id or vote_rec is None:
                    extracao_motivo = "votacao_sem_id_unico"
                elif quorum_config is None:
                    extracao_motivo = "config_quorum_ausente"
                elif not _catalog_meta_verifiable(meta):
                    extracao_motivo = "catalogo_incompleto_ou_invalido"
                elif not isinstance(entry.get("materia_id"), int) or entry["materia_id"] <= 0:
                    extracao_motivo = "materia_invalida"
                else:
                    extracao_mode = "verificada_no_kernel"

                quorum_evidencias = [
                    *catalog_record_evidence(meta, "cat_norma", include_materia=True),
                ]
                if fallback_vote_rec is not None:
                    quorum_evidencias.append(
                        vote_record_evidence(meta, fallback_vote_rec, votacoes_source=votacoes_label)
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
                        extracao=extracao_mode,
                        extracao_motivo=extracao_motivo,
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
                        evidencias=[text_span_evidence(meta, parsed, fr_span, "faixa_multa")],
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
        "data_corte": data_corte,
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
