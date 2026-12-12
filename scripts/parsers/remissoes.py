"""Parser passes for commencement clauses, device actions, and device-level cross-references."""

from __future__ import annotations

import re
from datetime import date
from typing import TYPE_CHECKING

from scripts.desig import (
    encode_alinea,
    encode_artigo,
    encode_inciso,
    encode_paragrafo,
)
from scripts.text_utils import normalize_ascii as _strip_accents

if TYPE_CHECKING:
    from scripts.parse_norma import ParsedAcaoDispositivo, ParsedNorma, TextSpan

_ACAO_TARGET_LAW_RE = re.compile(
    r"\b(Lei\s+Complementar(?:\s+Municipal)?|Lei\s+Municipal|Lei\s+Ordin[áa]ria|Lei)\s+"
    r"(?:n[º°o\.]*\s*)?(\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(\d{2,4})|\s*,?\s*de\s+(?:\d{1,2}\s+de\s+[a-zçáéíóúâêôãõ]+\s+de\s+)?(\d{4}))",
    re.IGNORECASE,
)

_ACAO_PASSIVE_PRE_RE = re.compile(
    r"(?:pel[oa]|conforme|nos\s+termos\s+d[oa]|previst[oa]s?\s+n[oa]|constante\s+d[oa]|"
    r"estabelecid[oa]s?\s+n[oa]|dispost[oa]\s+n[oa])\s+(?:a\s+|o\s+)?$",
    re.IGNORECASE,
)

_ACAO_VERB_RE = re.compile(
    r"(?P<revoga>\b(?:ficam?\s+revogad[oa]s?|revogam?-se|revogando-se|revoga(?:m)?)\b(?!\s+pel[oa]\b))"
    r"|(?P<altera>\b(?:ficam?\s+(?:alterad[oa]s?|modificad[oa]s?|acresc(?:id[oa]s?|entad[oa]s?)|inclu[íi]d[oa]s?)"
    r"|altera(?:m)?|modifica(?:m)?|acrescenta(?:m)?|inclui(?:em)?|d[áa]\s+nova\s+reda[çc][ãa]o\s+a(?:o|s)?)\b"
    r"(?!\s+pel[oa]\b))",
    re.IGNORECASE,
)

_ACAO_PASSA_VIGORAR_RE = re.compile(r"\bpassa(?:m)?\s+a\s+vigorar\b", re.IGNORECASE)
_ACAO_PLURAL_ART_RE = re.compile(r"\b(?:arts\.|artigos)\b", re.IGNORECASE)
_ACAO_SINGLE_ART_RE = re.compile(
    r"\bart(?:igo)?\.?\s*(\d{1,4})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?\b",
    re.IGNORECASE,
)
_ACAO_PAR_KEYWORD_RE = re.compile(r"\bpar[áa]grafos?\b|§", re.IGNORECASE)
_ACAO_PAR_PLURAL_RE = re.compile(r"\bpar[áa]grafos\b|§§", re.IGNORECASE)
_ACAO_INC_KEYWORD_RE = re.compile(r"\bincisos?\b", re.IGNORECASE)
_ACAO_INC_PLURAL_RE = re.compile(r"\bincisos\b", re.IGNORECASE)
_ACAO_AL_KEYWORD_RE = re.compile(r"\bal[íi]neas?\b", re.IGNORECASE)
_ACAO_AL_PLURAL_RE = re.compile(r"\bal[íi]neas\b", re.IGNORECASE)
_ACAO_ITEM_KEYWORD_RE = re.compile(r"\b(?:itens|item)\b", re.IGNORECASE)
_ACAO_ITEM_PLURAL_RE = re.compile(r"\bitens\b", re.IGNORECASE)
_ACAO_DIV_PLURAL_RE = re.compile(
    r"\b(?:livros|t[íi]tulos|cap[íi]tulos|se[çc][õo]es|subse[çc][õo]es)\b",
    re.IGNORECASE,
)
_ACAO_CAPUT_RE = re.compile(r"\bcaput\b", re.IGNORECASE)
_ACAO_PAR_UNICO_RE = re.compile(r"\bpar[áa]grafo\s+[úu]nico\b", re.IGNORECASE)
_ACAO_PAR_NUM_RE = re.compile(
    r"(?:§|par[áa]grafo)\s*(\d{1,3})(?:\s*[º°o])?(?:\s*-\s*([A-Z]))?\b",
    re.IGNORECASE,
)
_ACAO_INCISO_RE = re.compile(
    r"\binciso\s+([IVXLCDMl|]+)(?:\s*-\s*([A-Z]))?\b", re.IGNORECASE
)
_ACAO_ALINEA_RE = re.compile(r'\bal[íi]nea\s+["“\']?([a-z])["”\']?\)?\b', re.IGNORECASE)
_ACAO_ITEM_RE = re.compile(r"\bitem\s+(\d+)(?:\s*-\s*([A-Z]))?\b", re.IGNORECASE)

_ORDINAL_DIV_MAP = {
    "primeiro": "1",
    "segundo": "2",
    "terceiro": "3",
    "quarto": "4",
    "quinto": "5",
    "sexto": "6",
    "setimo": "7",
    "oitavo": "8",
    "nono": "9",
    "decimo": "10",
}

_ACAO_DIV_PARTS = (
    (
        "livro",
        re.compile(
            r"\blivro\s+(primeiro|segundo|terceiro|quarto|quinto|sexto|s[eé]timo|oitavo|nono|d[eé]cimo|[IVXLCDMl|]+|\d+)\b",
            re.IGNORECASE,
        ),
    ),
    ("titulo", re.compile(r"\bt[íi]tulo\s+([IVXLCDMl|]+|\d+)\b", re.IGNORECASE)),
    ("capitulo", re.compile(r"\bcap[íi]tulo\s+([IVXLCDMl|]+|\d+)\b", re.IGNORECASE)),
    ("secao", re.compile(r"\bse[çc][ãa]o\s+([IVXLCDMl|]+|\d+)\b", re.IGNORECASE)),
    ("subsecao", re.compile(r"\bsubse[çc][ãa]o\s+([IVXLCDMl|]+|\d+)\b", re.IGNORECASE)),
)

_VIGENCIA_HEAD_RE = re.compile(
    r"\besta\s+lei(?:\s+(?:complementar|municipal|ordin[áa]ria))?\s+entra(?:r[áa])?\s+em\s+vigor\b",
    re.IGNORECASE,
)
_VIGENCIA_QUALIFIER_RE = re.compile(
    r"\b(?:produzindo\s+efeitos|com\s+efeitos|retroagindo|ressalvad[oa]s?|exceto|salvo|"
    r"quanto\s+a(?:o|s)?|para\s+os|exerc[íi]cio\s+seguinte)\b",
    re.IGNORECASE,
)
_VIGENCIA_DATA_EXTENSO_RE = re.compile(
    r"\b(?:a\s+partir\s+de|em)\s+(\d{1,2})\s*[º°o]?\s+de\s+([a-zçáéíóúâêôãõ]+)\s+de\s+(\d{4})\b",
    re.IGNORECASE,
)
_VIGENCIA_DATA_NUM_RE = re.compile(
    r"\b(?:a\s+partir\s+de|em)\s+(\d{1,2})/(\d{1,2})/(\d{4})\b",
    re.IGNORECASE,
)
_VIGENCIA_DIAS_RE = re.compile(
    r"\b(?:decorridos|ap[óo]s)\s+(\d{1,3})\s*(?:\([^)]*\))?\s*dias\s+(?:de\s+sua|da(?:\s+data\s+de\s+sua)?)\s+publica[çc][ãa]o\b",
    re.IGNORECASE,
)
_VIGENCIA_NA_PUB_RE = re.compile(
    r"\bna\s+data\s+de\s+sua\s+publica[çc][ãa]o\b",
    re.IGNORECASE,
)

_RE_QUOTED_BLOCK = re.compile(r'"[^"\n]{4,}"|“[^”\n]{4,}”|^\s*["“][^\n]*', re.MULTILINE)
_RE_ALINEA_QUOTE = re.compile(
    r'al[íi]nea\s+["\'“‘][a-z](?:\s*-\s*[A-Z])?["\'”’]', re.IGNORECASE
)
_RE_REM_DISP_EDITORIAL = re.compile(
    r"\(\s*(?:reda[çc][ãa]o\s+dada|acrescid[oa]|inclu[íi]d[oa]|alterad[oa]|revogad[oa]|suprimid[oa]|vetad[oa]|vide)\b",
    re.IGNORECASE,
)
_RE_REM_DISP_EXT_JURIS = re.compile(
    r"\b(?:federal|estadual|nacional|constitui[çc][ãa]o|org[âa]nica)\b", re.IGNORECASE
)
_RE_REM_DISP_POST_BAD = re.compile(
    r"^\s*(?:federal|estadual|nacional|org[âa]nica|e\s+(?:art|§|inciso|al[íi]nea|\d)|a\s+\d"
    r"|,\s*(?:§|par[áa]grafo|inciso|al[íi]nea|item|caput)\b)",
    re.IGNORECASE,
)


def _norm_roman_ocr(token: str) -> str | None:
    """Normalize a Roman numeral or Arabic number, fixing common OCR l/| -> I confusions."""
    raw = _strip_accents(token.strip()).lower()
    if raw in _ORDINAL_DIV_MAP:
        return _ORDINAL_DIV_MAP[raw]
    if raw.isdigit():
        return str(int(raw))
    fixed = token.strip().replace("l", "I").replace("|", "I").upper()
    if re.fullmatch(r"[IVXLCDM]+", fixed):
        return fixed
    return None


def _parse_dispositivo_canonico(dev_text: str) -> tuple[str, int, int] | None:
    """Parse a concrete target device at its exact structural level.

    Returns (canonical_dispositivo, artigo_desig, paragrafo_desig) or None.
    Never collapses a sub-article target (caput/parágrafo/inciso/alínea/item)
    onto the bare article key.
    """
    clean = re.sub(r"\s+", " ", dev_text).strip()
    if not clean:
        return None

    if _ACAO_PLURAL_ART_RE.search(clean):
        return None
    art_matches = list(_ACAO_SINGLE_ART_RE.finditer(clean))
    if len(art_matches) == 1:
        am = art_matches[0]
        art_num = int(am.group(1))
        art_suf = (am.group(2) or "").upper()
        art_desig = encode_artigo(art_num, art_suf)
        base = f"art.{art_num}" + (f"-{art_suf}" if art_suf else "")

        parts = [base]
        par_desig = 0

        if _ACAO_CAPUT_RE.search(clean):
            parts.append("caput")

        if _ACAO_PAR_KEYWORD_RE.search(clean):
            if _ACAO_PAR_PLURAL_RE.search(clean):
                return None
            par_unicos = list(_ACAO_PAR_UNICO_RE.finditer(clean))
            par_nums = list(_ACAO_PAR_NUM_RE.finditer(clean))
            if len(par_unicos) + len(par_nums) != 1:
                return None
            if par_unicos:
                parts.append("par.unico")
                par_desig = encode_paragrafo(unico=True)
            else:
                pm = par_nums[0]
                p_num = int(pm.group(1))
                p_suf = (pm.group(2) or "").upper()
                par_desig = encode_paragrafo(p_num, p_suf)
                parts.append(f"par.{p_num}" + (f"-{p_suf}" if p_suf else ""))

        if _ACAO_INC_KEYWORD_RE.search(clean):
            if _ACAO_INC_PLURAL_RE.search(clean):
                return None
            inc_matches = list(_ACAO_INCISO_RE.finditer(clean))
            if len(inc_matches) != 1:
                return None
            im = inc_matches[0]
            roman = _norm_roman_ocr(im.group(1))
            if roman is None:
                return None
            i_suf = (im.group(2) or "").upper()
            parts.append(f"inc.{roman}" + (f"-{i_suf}" if i_suf else ""))

        if _ACAO_AL_KEYWORD_RE.search(clean):
            if _ACAO_AL_PLURAL_RE.search(clean):
                return None
            al_matches = list(_ACAO_ALINEA_RE.finditer(clean))
            if len(al_matches) != 1:
                return None
            parts.append(f"al.{al_matches[0].group(1).lower()}")

        if _ACAO_ITEM_KEYWORD_RE.search(clean):
            if _ACAO_ITEM_PLURAL_RE.search(clean):
                return None
            it_matches = list(_ACAO_ITEM_RE.finditer(clean))
            if len(it_matches) != 1:
                return None
            itm = it_matches[0]
            it_suf = (itm.group(2) or "").upper()
            parts.append(f"item.{int(itm.group(1))}" + (f"-{it_suf}" if it_suf else ""))

        return ":".join(parts), art_desig, par_desig
    if len(art_matches) > 1:
        return None

    if _ACAO_DIV_PLURAL_RE.search(clean):
        return None
    div_parts: list[str] = []
    for label, rx in _ACAO_DIV_PARTS:
        dms = list(rx.finditer(clean))
        if len(dms) > 1:
            return None
        if len(dms) == 1:
            norm = _norm_roman_ocr(dms[0].group(1))
            if norm is None:
                return None
            div_parts.append(f"{label}.{norm}")
    if div_parts:
        return ":".join(div_parts), 0, 0

    return None


def _extract_vigencia_clause(
    body_text: str,
    full_text: str,
    line_starts: list[int],
    enacting_start: int,
) -> tuple[str, str | None, int | None, TextSpan | None]:
    """Extract an unambiguous operative commencement clause from enacting text.

    Returns (modo, data_iso, dias, span). Returns ("", None, None, None) when
    commencement is absent, ambiguous, split across multiple clauses, or qualified.
    """
    from scripts.parse_norma import MONTHS_PT, RE_ARTIGO_HEAD, _make_span

    if enacting_start >= len(body_text):
        return "", None, None, None

    matches = list(_VIGENCIA_HEAD_RE.finditer(body_text, enacting_start))
    if len(matches) != 1:
        return "", None, None, None

    m = matches[0]
    art_end = min(len(body_text), m.start() + 400)
    art_window = body_text[m.start() : art_end]
    next_art = RE_ARTIGO_HEAD.search(art_window, pos=1)
    if next_art:
        art_window = art_window[: next_art.start()]
    blank_idx = art_window.find("\n\n")
    if blank_idx != -1:
        art_window = art_window[:blank_idx]

    clause = art_window
    sent_end = re.search(r"(?<!\bart)(?<!\bnº)\.(?:\s|$)", clause, re.IGNORECASE)
    if sent_end:
        clause = clause[: sent_end.start()]
    tail_end = m.start() + len(clause)

    clause_norm = re.sub(r"\s+", " ", clause).strip()
    art_norm = re.sub(r"\s+", " ", art_window).strip()
    if ";" in clause_norm:
        return "", None, None, None
    if _VIGENCIA_QUALIFIER_RE.search(clause_norm) or _VIGENCIA_QUALIFIER_RE.search(
        art_norm
    ):
        return "", None, None, None
    if (
        len(re.findall(r"\bentra(?:r[áa])?\s+em\s+vigor\b", art_norm, re.IGNORECASE))
        > 1
    ):
        return "", None, None, None

    span = _make_span(full_text, line_starts, m.start(), tail_end)

    dm = _VIGENCIA_DATA_EXTENSO_RE.search(clause_norm)
    if dm:
        day = int(dm.group(1))
        month = MONTHS_PT.get(_strip_accents(dm.group(2)).lower())
        year = int(dm.group(3))
        if month is not None:
            try:
                iso = date(year, month, day).isoformat()
                return "data_explicita", iso, None, span
            except ValueError:
                return "", None, None, None

    dn = _VIGENCIA_DATA_NUM_RE.search(clause_norm)
    if dn:
        try:
            iso = date(int(dn.group(3)), int(dn.group(2)), int(dn.group(1))).isoformat()
            return "data_explicita", iso, None, span
        except ValueError:
            return "", None, None, None

    dd = _VIGENCIA_DIAS_RE.search(clause_norm)
    if dd:
        return "dias_pos_publicacao", None, int(dd.group(1)), span

    if _VIGENCIA_NA_PUB_RE.search(clause_norm) and not re.search(
        r"\b(?:decorridos|ap[óo]s|a\s+partir\s+de)\b", clause_norm, re.IGNORECASE
    ):
        return "na_publicacao", None, None, span

    return "", None, None, None


def _extract_acoes_dispositivo(
    body_text: str,
    full_text: str,
    line_starts: list[int],
    enacting_start: int,
) -> list[ParsedAcaoDispositivo]:
    """Extract operative device-level amendment/repeal clauses from enacting text."""
    from scripts.parse_norma import (
        RE_ARTIGO_HEAD,
        ParsedAcaoDispositivo,
        _make_span,
        _norm_num,
        _norm_tipo,
        _norm_year,
        _snippet,
    )

    results: list[ParsedAcaoDispositivo] = []
    seen: set[tuple[str, str, str, int, str]] = set()
    if enacting_start >= len(body_text):
        return results

    for m in _ACAO_TARGET_LAW_RE.finditer(body_text, enacting_start):
        pre25 = body_text[max(enacting_start, m.start() - 25) : m.start()].lower()
        post25 = body_text[m.end() : min(len(body_text), m.end() + 25)].lower()
        if (
            "federal" in pre25
            or "estadual" in pre25
            or "federal" in post25
            or "estadual" in post25
        ):
            continue
        if _ACAO_PASSIVE_PRE_RE.search(pre25):
            continue

        ano = _norm_year(m.group(3), m.group(4))
        if ano is None:
            continue

        win_lo = max(enacting_start, m.start() - 240)
        pre_raw = body_text[win_lo : m.start()]
        art_heads = list(RE_ARTIGO_HEAD.finditer(pre_raw))
        if art_heads:
            cut = art_heads[-1].end()
            win_lo += cut
            pre_raw = pre_raw[cut:]
        for sep in (";", "\n\n"):
            idx = pre_raw.rfind(sep)
            if idx != -1:
                win_lo += idx + len(sep)
                pre_raw = pre_raw[idx + len(sep) :]
        if "(" in pre_raw and ")" not in pre_raw[pre_raw.rfind("(") :]:
            continue

        post_raw = body_text[m.end() : min(len(body_text), m.end() + 80)]
        for sep in (".", ";", "\n\n"):
            idx = post_raw.find(sep)
            if idx != -1:
                post_raw = post_raw[:idx]

        verbs = list(_ACAO_VERB_RE.finditer(pre_raw))
        op: str | None = None
        dev_text = ""
        clause_start = win_lo
        clause_end = m.end()

        if verbs:
            last_v = verbs[-1]
            op = "revoga" if last_v.group("revoga") else "altera"
            dev_text = pre_raw[last_v.end() :]
            clause_start = win_lo + last_v.start()
        elif _ACAO_PASSA_VIGORAR_RE.search(post_raw):
            op = "altera"
            dev_text = pre_raw
            pm = _ACAO_PASSA_VIGORAR_RE.search(post_raw)
            if pm:
                clause_end = m.end() + pm.end()
        else:
            continue

        parsed_dev = _parse_dispositivo_canonico(dev_text)
        if parsed_dev is None:
            continue
        dispositivo, art_desig, par_desig = parsed_dev

        target_tipo = _norm_tipo(m.group(1))
        target_numero = _norm_num(m.group(2))
        dedup_key = (op, target_tipo, target_numero, ano, dispositivo)
        if dedup_key in seen:
            continue
        seen.add(dedup_key)

        results.append(
            ParsedAcaoDispositivo(
                op=op,
                target_tipo=target_tipo,
                target_numero=target_numero,
                target_ano=ano,
                dispositivo=dispositivo,
                artigo=art_desig,
                paragrafo=par_desig,
                snippet=_snippet(body_text, clause_start, clause_end),
                span=_make_span(full_text, line_starts, clause_start, clause_end),
            )
        )

    return results


def _clause_bounds(
    articles_text: str, seg_start: int, seg_end: int, abs_start: int, abs_end: int
) -> tuple[int, int]:
    c_start = seg_start
    for pos in range(abs_start - 1, seg_start - 1, -1):
        ch = articles_text[pos]
        if ch in ";:\n":
            c_start = pos + 1
            break
        if ch == "." and pos + 1 < abs_start and articles_text[pos + 1].isspace():
            before = articles_text[max(seg_start, pos - 6) : pos].lower()
            if not (
                before.endswith("art")
                or before.endswith("n")
                or before.endswith("no")
                or before[-1:].isdigit()
            ):
                c_start = pos + 1
                break
    c_end = seg_end
    for pos in range(abs_end, seg_end):
        ch = articles_text[pos]
        if ch in ";\n":
            c_end = pos + 1
            break
        if ch == "." and (pos + 1 == seg_end or articles_text[pos + 1].isspace()):
            before = articles_text[max(abs_end, pos - 6) : pos].lower()
            if not (
                before.endswith("art")
                or before.endswith("n")
                or before.endswith("no")
                or before[-1:].isdigit()
            ):
                c_end = pos + 1
                break
    return c_start, c_end


def _harvest_remissoes_dispositivo(
    *,
    parsed: ParsedNorma,
    text: str,
    articles_text: str,
    line_starts: list[int],
    enacting_spans: list[tuple[int, int]],
    repeal_spans: list[tuple[int, int]],
) -> None:
    from scripts.parse_norma import (
        _RE_REM_DISP_CLAUSE_EXCL,
        _RE_REM_DISP_PREFIX_SELECTOR,
        RE_REMISSAO_DISPOSITIVO,
        ParsedRemissaoDispositivo,
        _make_span,
        _norm_num,
        _norm_tipo,
        _norm_year,
        _snippet,
    )

    for seg_start, seg_end in enacting_spans:
        seg = articles_text[seg_start:seg_end]
        if not seg:
            continue
        quoted_ranges = [
            (seg_start + qm.start(), seg_start + qm.end())
            for qm in _RE_QUOTED_BLOCK.finditer(seg)
        ]
        for m in RE_REMISSAO_DISPOSITIVO.finditer(seg):
            abs_start = seg_start + m.start()
            abs_end = seg_start + m.end()

            if abs_start > 0 and (
                articles_text[abs_start - 1].isalnum()
                or articles_text[abs_start - 1] == "§"
            ):
                continue
            if abs_end < len(articles_text) and (
                articles_text[abs_end].isalnum() or articles_text[abs_end] in "/-"
            ):
                continue

            line_start = articles_text.rfind("\n", 0, abs_start) + 1
            line_before = articles_text[line_start:abs_start]
            if not line_before.strip():
                continue

            if any(
                qs <= abs_start < qe or qs < abs_end <= qe for qs, qe in quoted_ranges
            ):
                continue
            cleaned_before = _RE_ALINEA_QUOTE.sub("", line_before)
            if cleaned_before.count('"') % 2 == 1 or cleaned_before.count(
                "“"
            ) > cleaned_before.count("”"):
                continue

            pre_win_start = max(seg_start, line_start, abs_start - 80)
            pre_ctx = articles_text[pre_win_start:abs_start]
            if _RE_REM_DISP_PREFIX_SELECTOR.search(pre_ctx):
                continue
            if re.search(
                r"(?:\bal[íi]nea|\binciso|\bpar[áa]grafo|§)\s*$", pre_ctx, re.IGNORECASE
            ):
                continue
            if _RE_REM_DISP_EXT_JURIS.search(pre_ctx[-40:]):
                continue
            if _RE_REM_DISP_EDITORIAL.search(pre_ctx[-40:]):
                continue

            post_ctx = articles_text[abs_end : min(seg_end, abs_end + 40)]
            if _RE_REM_DISP_POST_BAD.search(post_ctx):
                continue

            ali_letter, ali_suf = m.group(1), m.group(2)
            inc_rom, inc_suf = m.group(3), m.group(4)
            has_caput = bool(m.group(5))
            par_pre_num, par_pre_suf, par_pre_unico = m.group(6), m.group(7), m.group(8)
            art_num, art_suf = m.group(9), m.group(10)
            par_post_num, par_post_suf, par_post_unico = (
                m.group(11),
                m.group(12),
                m.group(13),
            )
            self_ref = m.group(14)
            law_tipo, law_num, law_y1, law_y2 = (
                m.group(15),
                m.group(16),
                m.group(17),
                m.group(18),
            )

            if ali_letter and not inc_rom:
                continue
            has_par_pre = bool(par_pre_num or par_pre_unico)
            has_par_post = bool(par_post_num or par_post_unico)
            if has_par_post and (ali_letter or inc_rom or has_caput or has_par_pre):
                continue

            art_desig = encode_artigo(int(art_num), art_suf)
            if art_desig < 100:
                continue

            par_desig = 0
            if par_pre_unico or par_post_unico:
                par_desig = encode_paragrafo(unico=True)
            elif par_pre_num:
                par_desig = encode_paragrafo(int(par_pre_num), par_pre_suf)
            elif par_post_num:
                par_desig = encode_paragrafo(int(par_post_num), par_post_suf)

            inc_desig = 0
            if inc_rom:
                inc_val = encode_inciso(inc_rom, inc_suf)
                if inc_val is None:
                    continue
                inc_desig = inc_val

            ali_desig = 0
            if ali_letter:
                ali_val = encode_alinea(ali_letter, ali_suf)
                if ali_val is None:
                    continue
                ali_desig = ali_val

            c_start, c_end = _clause_bounds(
                articles_text, seg_start, seg_end, abs_start, abs_end
            )
            clause_ctx = articles_text[c_start:c_end]
            if any(s <= abs_start < e or s < abs_end <= e for s, e in repeal_spans):
                continue
            if _RE_REM_DISP_CLAUSE_EXCL.search(clause_ctx):
                continue
            if _RE_REM_DISP_EDITORIAL.search(clause_ctx):
                continue

            if self_ref:
                parsed.remissoes_dispositivo.append(
                    ParsedRemissaoDispositivo(
                        modo="interna_explicita",
                        artigo=art_desig,
                        paragrafo=par_desig,
                        inciso=inc_desig,
                        alinea=ali_desig,
                        snippet=_snippet(articles_text, abs_start, abs_end),
                        span=_make_span(text, line_starts, abs_start, abs_end),
                        clause_start=c_start,
                        clause_end=c_end,
                    )
                )
            else:
                ano = _norm_year(law_y1, law_y2)
                if ano is None:
                    continue
                parsed.remissoes_dispositivo.append(
                    ParsedRemissaoDispositivo(
                        modo="nomeada",
                        artigo=art_desig,
                        paragrafo=par_desig,
                        inciso=inc_desig,
                        alinea=ali_desig,
                        target_tipo=_norm_tipo(law_tipo),
                        target_numero=_norm_num(law_num),
                        target_ano=ano,
                        snippet=_snippet(articles_text, abs_start, abs_end),
                        span=_make_span(text, line_starts, abs_start, abs_end),
                        clause_start=c_start,
                        clause_end=c_end,
                    )
                )
