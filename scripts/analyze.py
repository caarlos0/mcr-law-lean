"""Cross-reference resolver and formal fault detector."""

from __future__ import annotations

from collections.abc import Callable, Collection
import csv
from datetime import date, timedelta
import hashlib
import json
import re
from dataclasses import InitVar, asdict, dataclass, field, fields as dataclass_fields
from pathlib import Path
from typing import Literal
import unicodedata

from scripts.desig import (
    decode_alinea,
    decode_artigo,
    decode_inciso,
    decode_paragrafo,
    encode_alinea,
    encode_artigo,
    encode_inciso,
    encode_paragrafo,
)
from scripts.legislaturas import compute_legislature_aggregates
from scripts.parse_norma import (
    ParsedArtigo,
    ParsedNorma,
    RE_LOA_OR_BUDGET_LAW,
    TextSpan,
    decode_delegation_clause_strict,
    decode_sm_multiplier_bps_strict,
    is_sm_indexation_clause_strict,
)
from scripts.quorum import (
    RULE_LABELS,
    QuorumConfig,
    eligible_approved_shortfall_rounds,
    evaluate_corpus_quorum,
    write_quorum_report,
)
from scripts.sources.sapl import NormaMeta

LC95_EFFECTIVE_DATE = 19980528
LRF_EFFECTIVE_DATE = 20000505
LC173_EFFECTIVE_DATE = 20200528
CF88_EFFECTIVE_DATE = 19881005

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


SUPPORTED_TIPO_SIGLA = frozenset(("LO", "LC", "LOM", "ELO", "DEC", "RES", "DL"))

# Whitespace and digit classes matching `BrLaw.Evidencia` (`ehEspaco` and ASCII `Char.isDigit`).
_LEAN_WS = r"[ \t\n\r\u00a0]"


def _compile_lean_strict_re(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern.replace(r"\s", _LEAN_WS).replace(r"\d", "[0-9]"), re.IGNORECASE)


_STRICT_ART_HEAD_RE = _compile_lean_strict_re(
    r"^\s*art(?:igo)?\.?\s*(\d{1,4})(?:\s*[º°o])?(?:\s*-\s*([a-z]))?(?:[\. \t\n\r\u00a0,;\-–—:]|$)"
)

_STRICT_CITACAO_RE = _compile_lean_strict_re(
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
    r"\s*$"
)

_STRICT_REVOGA_ARTIGO_RE = _compile_lean_strict_re(
    r"^\s*(?:ficam?\s+revogad[ao]s?|revogam?-se|revogando-se|revoga)\s+"
    r"(?:(?:o|a)\s+)?art(?:igo)?\.?\s*(?P<art>\d{1,4})(?:\s*[º°o])?(?:\s*-\s*(?P<art_suf>[A-Za-z]))?\s*,?\s+"
    r"d[oa]\s+(?P<tipo>lei\s+complementar|lei\s+municipal|lei\s+ordin[áa]ria|lei)\s+"
    r"(?:n[º°o\.]*\s*)?(?P<num>\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(?P<y_slash>\d{2,4})|"
    r"\s*,?\s*de\s+(?P<w_dia>\d{1,2})(?:\s*[º°])?\s+de\s+(?P<w_mes>[A-Za-zçÇáéíóúâêôãõ]+)\s+de\s+(?P<w_ano>\d{4}))"
    r"\s*\.\s*$"
)

_STRICT_REVOGA_NORMA_RE = _compile_lean_strict_re(
    r"^\s*(?:ficam?\s+revogad[ao]s?|revogam?-se|revogando-se|revoga|"
    r"(?:revogadas?|revogando(?:-se)?)\s+as\s+disposi[çc][õo]es\s+em\s+contr[áa]rio\s*,?\s*(?:em\s+especial|especialmente))\s*"
    r"(?:,?\s*(?:na\s+[íi]ntegra|integralmente|em\s+seu\s+inteiro\s+teor|em\s+sua\s+totalidade|totalmente)\s*,?\s*)?"
    r"(?:(?:a|o)\s+)?(?P<tipo>lei\s+complementar|lei\s+municipal|lei\s+ordin[áa]ria|lei)\s+"
    r"(?:n[º°o\.]*\s*)?(?P<num>\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(?P<y_slash>\d{2,4})|"
    r"\s*,?\s*de\s+(?P<w_dia>\d{1,2})(?:\s*[º°])?\s+de\s+(?P<w_mes>[A-Za-zçÇáéíóúâêôãõ]+)\s+de\s+(?P<w_ano>\d{4}))"
    r"\s*\.\s*$"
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


_STRICT_CITACAO_DISPOSITIVO_RE = _compile_lean_strict_re(
    r"^\s*"
    r"(?:al[íi]nea\s+[\"'“‘]?(?P<ali>[a-zA-Z])(?:\s*-\s*(?P<ali_suf>[a-zA-Z]))?[\"'”’]?\)?\s*,?\s*d[oa]\s+)?"
    r"(?:inciso\s+(?P<inc>[IVXLCDMivxlcdm]+)(?:\s*-\s*(?P<inc_suf>[a-zA-Z]))?\s*,?\s*d[oa]\s+)?"
    r"(?:(?P<caput>caput)\s*,?\s*d[oa]\s+|(?:§\s*(?P<par1>\d{1,3})(?:\s*[º°o])?(?:\s*-\s*(?P<par1_suf>[a-zA-Z]))?|(?P<par1_u>par[áa]grafo\s+[úu]nico))\s*,?\s*d[oa]\s+)?"
    r"art(?:igo)?\.?\s*(?P<art>\d{1,4})(?:\s*[º°o])?(?:\s*-\s*(?P<art_suf>[a-zA-Z]))?\s*,?\s*"
    r"(?:(?:§\s*(?P<par2>\d{1,3})(?:\s*[º°o])?(?:\s*-\s*(?P<par2_suf>[a-zA-Z]))?|(?P<par2_u>par[áa]grafo\s+[úu]nico))\s*,?\s*)?"
    r"(?:"
    r"(?P<self_ref>(?:desta|da\s+presente)\s+lei(?:\s+(?:complementar|municipal|ordin[áa]ria))?)"
    r"|"
    r"d[oa]\s+(?P<tipo>lei\s+complementar|lei\s+municipal|lei\s+ordin[áa]ria|lei)\s+"
    r"(?:(?:n\.?\s*[º°o]?\.?|no\.?)\s*)?(?P<num>\d{1,5}(?:\.\d{3})?)"
    r"(?:\s*/\s*(?P<y_slash>\d{2}|\d{4})|\s*,?\s*de\s+(?P<w_dia>\d{1,2})\s*[º°o]?\s+de\s+(?P<w_mes>[a-zçáéíóúâêôãõ]+)\s+de\s+(?P<w_ano>\d{4}))"
    r")"
    r"\s*$"
)


def _caminho_valido(artigo: int, paragrafo: int, inciso: int, alinea: int) -> bool:
    if artigo < 100 or (artigo % 100) > 26:
        return False
    if paragrafo not in (0, 1) and (paragrafo < 100 or (paragrafo % 100) > 26):
        return False
    if inciso != 0 and (inciso < 100 or (inciso % 100) > 26):
        return False
    if alinea != 0 and (inciso == 0 or alinea < 100 or (alinea // 100) > 26 or (alinea % 100) > 26):
        return False
    return True


def format_caminho_dispositivo(
    artigo: int,
    paragrafo: int = 0,
    inciso: int = 0,
    alinea: int = 0,
) -> str:
    parts = [decode_artigo(artigo)]
    if paragrafo != 0:
        parts.append(decode_paragrafo(paragrafo))
    if inciso != 0:
        parts.append(f"inciso {decode_inciso(inciso)}")
    if alinea != 0:
        parts.append(f"alínea {decode_alinea(alinea)}")
    return ", ".join(p for p in parts if p)


def decode_device_citation_strict(quote: str) -> dict | None:
    """Decode a full-path device citation matching `BrLaw.Evidencia.decodificarCitacaoDispositivo`."""
    m = _STRICT_CITACAO_DISPOSITIVO_RE.match(quote)
    if not m:
        return None
    has_par1 = bool(m.group("par1") or m.group("par1_u"))
    has_par2 = bool(m.group("par2") or m.group("par2_u"))
    has_caput = bool(m.group("caput"))
    ali_raw = m.group("ali")
    inc_raw = m.group("inc")
    if ali_raw and not inc_raw:
        return None
    if has_par2 and (ali_raw or inc_raw or has_caput or has_par1):
        return None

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

    inc = 0
    if inc_raw:
        inc_val = encode_inciso(inc_raw.upper(), m.group("inc_suf").upper() if m.group("inc_suf") else None)
        if inc_val is None:
            return None
        inc = inc_val

    ali = 0
    if ali_raw:
        ali_val = encode_alinea(ali_raw.lower(), m.group("ali_suf").upper() if m.group("ali_suf") else None)
        if ali_val is None:
            return None
        ali = ali_val

    if not _caminho_valido(art, par, inc, ali):
        return None

    if m.group("self_ref"):
        return {
            "modo": "interna_explicita",
            "artigo": art,
            "paragrafo": par,
            "inciso": inc,
            "alinea": ali,
        }

    num = _parse_positive_norm_num(m.group("num"))
    if num is None:
        return None
    yd = _decode_norm_year_and_date(m.group("y_slash"), m.group("w_dia"), m.group("w_mes"), m.group("w_ano"))
    if yd is None:
        return None
    ano, data_escrita = yd
    tipo = "LC" if "complementar" in _strip_ascii_lower(m.group("tipo")) else "LO"
    return {
        "modo": "nomeada",
        "tipo": tipo,
        "numero": num,
        "ano": ano,
        "data_escrita": data_escrita,
        "artigo": art,
        "paragrafo": par,
        "inciso": inc,
        "alinea": ali,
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


MAX_RECORTE_CODEPOINTS = 8192
MAX_RECORTE_LINES = 256
MAX_REPEATED_WORD_LEN = 64

_TIPO_NIVEL = {
    "artigo": 0,
    "paragrafo": 1,
    "inciso": 2,
    "alinea": 3,
}

_ROMAN_VAL = {
    "I": 1,
    "V": 5,
    "X": 10,
    "L": 50,
    "C": 100,
    "D": 500,
    "M": 1000,
}

_ROMAN_TABLE = (
    (1000, "M"),
    (900, "CM"),
    (500, "D"),
    (400, "CD"),
    (100, "C"),
    (90, "XC"),
    (50, "L"),
    (40, "XL"),
    (10, "X"),
    (9, "IX"),
    (5, "V"),
    (4, "IV"),
    (1, "I"),
)

_FOLD_NO_ACCENT = str.maketrans(
    {
        **{chr(c): chr(c + 32) for c in range(ord("A"), ord("Z") + 1)},
        "Á": "a", "À": "a", "Â": "a", "Ã": "a", "Ä": "a", "Å": "a",
        "á": "a", "à": "a", "â": "a", "ã": "a", "ä": "a", "å": "a",
        "É": "e", "È": "e", "Ê": "e", "Ë": "e",
        "é": "e", "è": "e", "ê": "e", "ë": "e",
        "Í": "i", "Ì": "i", "Î": "i", "Ï": "i",
        "í": "i", "ì": "i", "î": "i", "ï": "i",
        "Ó": "o", "Ò": "o", "Ô": "o", "Õ": "o", "Ö": "o",
        "ó": "o", "ò": "o", "ô": "o", "õ": "o", "ö": "o",
        "Ú": "u", "Ù": "u", "Û": "u", "Ü": "u",
        "ú": "u", "ù": "u", "û": "u", "ü": "u",
        "Ç": "c", "ç": "c",
        "Ñ": "n", "ñ": "n",
        "Ý": "y", "ý": "y", "ÿ": "y",
        "Æ": "æ", "Ð": "ð", "Ø": "ø", "Þ": "þ",
    }
)


def _is_latin_letter(c: str) -> bool:
    n = ord(c)
    return (65 <= n <= 90) or (97 <= n <= 122) or (0xC0 <= n <= 0xD6) or (0xD8 <= n <= 0xF6) or (0xF8 <= n <= 0xFF)


def _latin_lower(c: str) -> str:
    n = ord(c)
    if (65 <= n <= 90) or (0xC0 <= n <= 0xD6) or (0xD8 <= n <= 0xDE):
        return chr(n + 32)
    return c


def decode_repeated_word_pair_strict(quote: str) -> tuple[str, str] | None:
    """Decode strict adjacent repeated word pair matching BrLaw.Texto.decodificarParPalavras."""
    parts = quote.split(" ")
    if len(parts) != 2:
        return None
    w1_raw, w2_raw = parts
    if not (1 <= len(w1_raw) <= MAX_REPEATED_WORD_LEN and 1 <= len(w2_raw) <= MAX_REPEATED_WORD_LEN):
        return None
    if not (all(_is_latin_letter(c) for c in w1_raw) and all(_is_latin_letter(c) for c in w2_raw)):
        return None
    w1 = "".join(_latin_lower(c) for c in w1_raw)
    w2 = "".join(_latin_lower(c) for c in w2_raw)
    return (w1, w2)


def _is_hspace(c: str) -> bool:
    return c in (" ", "\t", "\u00a0")


def _skip_hspace(s: str, i: int) -> int:
    n = len(s)
    while i < n and _is_hspace(s[i]):
        i += 1
    return i


def _rstrip_line(s: str) -> str:
    end = len(s)
    while end > 0 and (_is_hspace(s[end - 1]) or s[end - 1] == "\r"):
        end -= 1
    return s[:end]


def _is_alnum_latin(c: str) -> bool:
    return ("0" <= c <= "9") or _is_latin_letter(c)


def _fold_no_accent(s: str) -> str:
    return s.translate(_FOLD_NO_ACCENT)


def _leading_word_no_accent(s: str, i: int) -> str:
    out: list[str] = []
    n = len(s)
    while i < n and _is_latin_letter(s[i]):
        out.append(_fold_no_accent(s[i]))
        i += 1
    return "".join(out)


def _parse_coupled_suffix(s: str, i: int) -> tuple[int, int] | None:
    if i >= len(s) or s[i] not in ("-", "\u2013", "\u2014"):
        return (0, i)
    if i + 1 < len(s) and "A" <= s[i + 1] <= "Z":
        if i + 2 >= len(s) or not _is_alnum_latin(s[i + 2]):
            return (ord(s[i + 1]) - ord("A") + 1, i + 2)
        return None
    if i + 1 < len(s) and (_is_alnum_latin(s[i + 1]) or s[i + 1] in ("-", "\u2013", "\u2014")):
        return None
    return (0, i)


def _is_post_heading_delim(s: str, i: int) -> bool:
    if i >= len(s):
        return True
    ch = s[i]
    return ch in (".", ",", ":", ";", "\r", "-", "\u2013", "\u2014") or _is_hspace(ch)


def _is_article_citation_after_comma(s: str, i: int) -> bool:
    j = _skip_hspace(s, i)
    if j >= len(s) or s[j] != ",":
        return False
    j = _skip_hspace(s, j + 1)
    if j < len(s) and s[j] == "§":
        return True
    w = _leading_word_no_accent(s, j)
    return w in ("par", "inciso", "alinea")


def _is_article_citation_line(trimmed: str) -> bool:
    if trimmed.startswith("Artigo"):
        i = 6
    elif trimmed.startswith("Art"):
        i = 3
    else:
        return False
    if i < len(trimmed) and trimmed[i] == ".":
        i += 1
    i = _skip_hspace(trimmed, i)
    d_start = i
    while i < len(trimmed) and "0" <= trimmed[i] <= "9":
        i += 1
    if i == d_start or i - d_start > 4:
        return False
    j = _skip_hspace(trimmed, i)
    if j < len(trimmed) and trimmed[j] in ("º", "°", "o"):
        i = j + 1
    return _is_article_citation_after_comma(trimmed, i)


def _has_ocr_o_dot(s: str, i: int) -> bool:
    if i >= len(s) or not _is_hspace(s[i]):
        return False
    j = _skip_hspace(s, i + 1)
    return j + 1 < len(s) and s[j] == "O" and s[j + 1] == "."


def _decode_article_heading_strict(line: str) -> int | None:
    trimmed = line[_skip_hspace(line, 0) :]
    if trimmed.startswith("Artigo"):
        i = 6
        if i < len(trimmed) and trimmed[i] == ".":
            i += 1
        elif i >= len(trimmed) or not _is_hspace(trimmed[i]):
            return None
    elif trimmed.startswith("Art."):
        i = 4
    elif trimmed.startswith("Art"):
        i = 3
        if i >= len(trimmed) or not _is_hspace(trimmed[i]):
            return None
    else:
        return None
    i = _skip_hspace(trimmed, i)
    d_start = i
    while i < len(trimmed) and "0" <= trimmed[i] <= "9":
        i += 1
    if i == d_start or i - d_start > 4:
        return None
    num = int(trimmed[d_start:i])
    if num == 0 or _has_ocr_o_dot(trimmed, i):
        return None
    j = _skip_hspace(trimmed, i)
    if j < len(trimmed) and trimmed[j] in ("º", "°"):
        i = j + 1
    suf_res = _parse_coupled_suffix(trimmed, i)
    if suf_res is None:
        return None
    suf, i = suf_res
    if not _is_post_heading_delim(trimmed, i):
        return None
    if _is_article_citation_after_comma(trimmed, i):
        return None
    return num * 100 + suf


def _decode_paragraph_heading_strict(line: str) -> int | None:
    trimmed = line[_skip_hspace(line, 0) :]
    if trimmed.startswith("§"):
        i = _skip_hspace(trimmed, 1)
        d_start = i
        while i < len(trimmed) and "0" <= trimmed[i] <= "9":
            i += 1
        if i == d_start or i - d_start > 3:
            return None
        num = int(trimmed[d_start:i])
        if num == 0:
            return None
        j = _skip_hspace(trimmed, i)
        if j < len(trimmed) and trimmed[j] in ("º", "°"):
            i = j + 1
        suf_res = _parse_coupled_suffix(trimmed, i)
        if suf_res is None:
            return None
        suf, i = suf_res
        if not _is_post_heading_delim(trimmed, i):
            return None
        return num * 100 + suf
    folded = _fold_no_accent(trimmed)
    if folded.startswith("paragrafo"):
        i = 9
        if i >= len(trimmed) or not _is_hspace(trimmed[i]):
            return None
        i = _skip_hspace(trimmed, i)
        if not folded[i:].startswith("unico"):
            return None
        i += 5
        if not _is_post_heading_delim(trimmed, i):
            return None
        j = _skip_hspace(trimmed, i)
        w = _leading_word_no_accent(trimmed, j)
        if w in ("do", "da", "dos", "das", "deste", "desta", "destes", "destas"):
            return None
        return 1
    return None


def _nat_to_roman(n: int) -> str:
    out: list[str] = []
    for val, sym in _ROMAN_TABLE:
        while n >= val:
            out.append(sym)
            n -= val
    return "".join(out)


def _decode_roman_canonical_strict(s: str) -> int | None:
    if not (1 <= len(s) <= 15):
        return None
    vals: list[int] = []
    for c in s:
        v = _ROMAN_VAL.get(c)
        if v is None:
            return None
        vals.append(v)
    prev = 0
    total = 0
    for v in reversed(vals):
        if v < prev:
            if total < v:
                return None
            total -= v
        else:
            total += v
        prev = v
    if 1 <= total <= 3999 and _nat_to_roman(total) == s:
        return total
    return None


def _decode_inciso_heading_strict(line: str) -> int | None:
    trimmed = line[_skip_hspace(line, 0) :]
    i = 0
    while i < len(trimmed) and trimmed[i] in _ROMAN_VAL:
        i += 1
    if i == 0 or i > 15 or i >= len(trimmed):
        return None
    rom = trimmed[:i]
    if _is_alnum_latin(trimmed[i]):
        return None
    suf_res = _parse_coupled_suffix(trimmed, i)
    if suf_res is None:
        return None
    suf, i = suf_res
    i = _skip_hspace(trimmed, i)
    if i >= len(trimmed):
        return None
    delim = trimmed[i]
    if delim not in ("-", "\u2013", "\u2014", ".", ")"):
        return None
    if i + 1 < len(trimmed) and not (_is_hspace(trimmed[i + 1]) or trimmed[i + 1] == "\r"):
        return None
    if delim == ")" and len(rom) == 1 and suf == 0:
        return None
    val = _decode_roman_canonical_strict(rom)
    if val is None:
        return None
    return val * 100 + suf


def _decode_alinea_heading_strict(line: str) -> int | None:
    trimmed = line[_skip_hspace(line, 0) :]
    if not trimmed or not ("a" <= trimmed[0] <= "z"):
        return None
    suf_res = _parse_coupled_suffix(trimmed, 1)
    if suf_res is None:
        return None
    suf, i = suf_res
    if i >= len(trimmed) or trimmed[i] != ")":
        return None
    if i + 1 < len(trimmed) and not (_is_hspace(trimmed[i + 1]) or trimmed[i + 1] == "\r"):
        return None
    return (ord(trimmed[0]) - ord("a") + 1) * 100 + suf


def _has_isolated_word_no_accent(line: str, target: str) -> bool:
    folded = _fold_no_accent(line)
    tlen = len(target)
    n = len(folded)
    prev_letter = False
    for i in range(n):
        cur_letter = _is_latin_letter(line[i])
        if not prev_letter and cur_letter:
            if folded[i : i + tlen] == target:
                end = i + tlen
                if end == n or not _is_latin_letter(line[end]):
                    return True
        prev_letter = cur_letter
    return False


def _has_truncation_or_amendment_strict(line: str) -> bool:
    if "..." in line or "…" in line:
        return True
    if _has_isolated_word_no_accent(line, "omissis") or _has_isolated_word_no_accent(line, "ilegivel"):
        return True
    return "seguinte redacao:" in _fold_no_accent(line)


def _has_revoked_marker_strict(line: str) -> bool:
    rev_words = {"revogado", "revogada", "vetado", "vetada", "suprimido", "suprimida"}
    for i, ch in enumerate(line):
        if ch == "(":
            j = _skip_hspace(line, i + 1)
            if _leading_word_no_accent(line, j) in rev_words:
                return True
    return False


def _is_norm_end_line_strict(line: str) -> bool:
    trimmed = line[_skip_hspace(line, 0) :]
    if trimmed.startswith("ANEXO"):
        rest = trimmed[5:]
        if not rest or rest[0] in (":", "-", "\u2013", "\u2014", "\r"):
            return True
        if _is_hspace(rest[0]):
            j = _skip_hspace(rest, 1)
            if j == len(rest) or rest[j] in (":", "-", "\u2013", "\u2014") or ("0" <= rest[j] <= "9") or (rest[j] in _ROMAN_VAL):
                return True
    i = 0
    while i < len(trimmed) and (_is_hspace(trimmed[i]) or trimmed[i] in "'\".,;:|-`"):
        i += 1
    sig = _fold_no_accent(trimmed[i:])
    for phrase in ("gabinete do prefeito", "paco municipal", "sala das sessoes"):
        if sig.startswith(phrase):
            end = i + len(phrase)
            if end == len(trimmed) or not _is_latin_letter(trimmed[end]):
                return True
    return False


def _prev_line_indicates_wrapped_ref_strict(prev: str, is_art_or_par: bool) -> bool:
    trimmed = _rstrip_line(prev)
    if not trimmed:
        return False
    if trimmed[-1] == ",":
        return is_art_or_par
    i = len(trimmed) - 1
    chars: list[str] = []
    while i >= 0 and _is_latin_letter(trimmed[i]):
        chars.append(_fold_no_accent(trimmed[i]))
        i -= 1
    w = "".join(reversed(chars))
    if w in ("do", "da", "no", "na", "ao", "pelo", "pela"):
        return True
    if is_art_or_par:
        return w in ("o", "a", "e")
    return w in ("inciso", "alinea")


def _is_suspicious_heading_strict(line: str) -> bool:
    trimmed = line[_skip_hspace(line, 0) :]
    if _is_article_citation_line(trimmed):
        return False
    for prefix in ("Artigo", "Art"):
        if trimmed.startswith(prefix):
            rest = trimmed[len(prefix) :]
            if rest.startswith("."):
                return True
            if rest and _is_hspace(rest[0]):
                j = _skip_hspace(rest, 1)
                if j < len(rest) and "0" <= rest[j] <= "9":
                    return True
    if trimmed.startswith("§"):
        return True
    if len(trimmed) >= 2 and "a" <= trimmed[0] <= "z" and trimmed[1] == ")":
        return True
    if len(trimmed) >= 4 and "a" <= trimmed[0] <= "z" and trimmed[1] == "-" and trimmed[3] == ")":
        if len(trimmed) == 4 or _is_hspace(trimmed[4]) or trimmed[4] == "\r":
            return True
    i = 0
    while i < len(trimmed) and trimmed[i] in "IVXLCDMivxlcdm":
        i += 1
    if 1 <= i <= 15:
        rom = trimmed[:i]
        if rom not in ("Vi", "Li", "Ci", "Di", "Mi", "vi", "li", "ci", "di", "mi"):
            j = i
            if j + 1 < len(trimmed) and trimmed[j] == "-" and _is_alnum_latin(trimmed[j + 1]):
                j += 2
            j = _skip_hspace(trimmed, j)
            if j < len(trimmed) and trimmed[j] in ("-", "\u2013", "\u2014", ".", ")"):
                delim = trimmed[j]
                if j + 1 == len(trimmed) or _is_hspace(trimmed[j + 1]) or trimmed[j + 1] == "\r":
                    all_upper = all(c in _ROMAN_VAL for c in rom)
                    if all_upper or (len(rom) >= 2 and delim != ")"):
                        return True
    return False


def _classify_recorte_line_strict(
    ln: str,
    prev_ref_art: bool,
    prev_ref_sub: bool,
) -> tuple[str, str | None, int, bool] | None:
    if _has_truncation_or_amendment_strict(ln):
        return None
    if _is_norm_end_line_strict(ln):
        return ("fim_norma", None, 0, False)
    rev = _has_revoked_marker_strict(ln)
    art_d = _decode_article_heading_strict(ln)
    if art_d is not None:
        if prev_ref_art:
            return None
        return ("cabecalho", "artigo", art_d, rev)
    par_d = _decode_paragraph_heading_strict(ln)
    if par_d is not None:
        if prev_ref_art:
            return None
        return ("cabecalho", "paragrafo", par_d, rev)
    inc_d = _decode_inciso_heading_strict(ln)
    if inc_d is not None:
        if prev_ref_sub:
            return None
        return ("cabecalho", "inciso", inc_d, rev)
    ali_d = _decode_alinea_heading_strict(ln)
    if ali_d is not None:
        if prev_ref_sub:
            return None
        return ("cabecalho", "alinea", ali_d, rev)
    if _is_suspicious_heading_strict(ln):
        return None
    return ("texto", None, 0, False)


def trace_recorte_partes_strict(
    partes: list[str],
) -> tuple[
    list[
        tuple[
            tuple[list[str], int, int, bool, bool, bool],
            list[tuple[tuple[str, str | None, int, bool], bool]],
        ]
    ],
    tuple[tuple[str, str | None, int, bool], bool],
] | None:
    """Mirror BrLaw.Evidencia.escanearPartes + finalizarScan across contiguous UTF-8 chunks."""
    if not partes or any(not p for p in partes):
        return None
    cur_chars: list[str] = []
    char_count = 0
    line_count = 0
    prev_ref_art = False
    prev_ref_sub = False
    steps: list[
        tuple[
            tuple[list[str], int, int, bool, bool, bool],
            list[tuple[tuple[str, str | None, int, bool], bool]],
        ]
    ] = []
    for p in partes:
        if "\n" not in p:
            char_count += len(p)
            if char_count > MAX_RECORTE_CODEPOINTS:
                return None
            cur_chars.extend(p)
            cursor = (list(reversed(p)), char_count, line_count, prev_ref_art, prev_ref_sub, True)
            steps.append((cursor, []))
            continue
        emitidas: list[tuple[tuple[str, str | None, int, bool], bool]] = []
        for c in p:
            char_count += 1
            if char_count > MAX_RECORTE_CODEPOINTS:
                return None
            if c == "\n":
                line_count += 1
                if line_count > MAX_RECORTE_LINES:
                    return None
                ln = "".join(cur_chars[:-1] if cur_chars and cur_chars[-1] == "\r" else cur_chars)
                item = _classify_recorte_line_strict(ln, prev_ref_art, prev_ref_sub)
                if item is None:
                    return None
                if _skip_hspace(ln, 0) < len(ln):
                    prev_ref_art = _prev_line_indicates_wrapped_ref_strict(ln, True)
                    prev_ref_sub = _prev_line_indicates_wrapped_ref_strict(ln, False)
                emitidas.append((item, _has_revoked_marker_strict(ln)))
                cur_chars = []
            else:
                cur_chars.append(c)
        cursor = (list(reversed(cur_chars)), char_count, line_count, prev_ref_art, prev_ref_sub, False)
        steps.append((cursor, emitidas))
    if char_count == 0:
        return None
    line_count += 1
    if line_count > MAX_RECORTE_LINES:
        return None
    ln = "".join(cur_chars[:-1] if cur_chars and cur_chars[-1] == "\r" else cur_chars)
    ultima_item = _classify_recorte_line_strict(ln, prev_ref_art, prev_ref_sub)
    if ultima_item is None:
        return None
    return steps, (ultima_item, _has_revoked_marker_strict(ln))


def _scan_recorte_strict(quote: str) -> list[tuple[str, str | None, int, bool]] | None:
    """Mirror BrLaw.Evidencia.escanearRecorte on a contiguous source slice."""
    if not quote or len(quote) > MAX_RECORTE_CODEPOINTS:
        return None
    raw_lines = [ln[:-1] if ln.endswith("\r") else ln for ln in quote.split("\n")]
    if not raw_lines or len(raw_lines) > MAX_RECORTE_LINES:
        return None
    classified: list[tuple[tuple[str, str | None, int, bool], bool]] = []
    prev_ref_art = False
    prev_ref_sub = False
    for ln in raw_lines:
        item = _classify_recorte_line_strict(ln, prev_ref_art, prev_ref_sub)
        if item is None:
            return None
        classified.append((item, _has_revoked_marker_strict(ln)))
        if _skip_hspace(ln, 0) < len(ln):
            prev_ref_art = _prev_line_indicates_wrapped_ref_strict(ln, True)
            prev_ref_sub = _prev_line_indicates_wrapped_ref_strict(ln, False)
    out: list[tuple[str, str | None, int, bool]] = []
    n = len(classified)
    for idx, (item, _) in enumerate(classified):
        if item[0] == "cabecalho":
            body_rev = False
            j = idx + 1
            while j < n and classified[j][0][0] == "texto":
                if classified[j][1]:
                    body_rev = True
                    break
                j += 1
            out.append((item[0], item[1], item[2], item[3] or body_rev))
        else:
            out.append(item)
    return out


def _extract_same_parent_seq_strict(
    lines: list[tuple[str, str | None, int, bool]],
    tipo: str,
    numbered_paragraphs_only: bool,
) -> list[int] | None:
    target_lvl = _TIPO_NIVEL[tipo]
    seq: list[int] = []
    for idx, (kind, ltipo, desig, _rev) in enumerate(lines):
        if kind == "fim_norma":
            return None
        if kind == "texto":
            continue
        assert ltipo is not None
        lvl = _TIPO_NIVEL[ltipo]
        if lvl < target_lvl:
            if idx == 0:
                continue
            return None
        if ltipo == tipo:
            if numbered_paragraphs_only and tipo == "paragrafo" and desig < 100:
                return None
            seq.append(desig)
    return seq


def _lean_duplicados(seq: list[int]) -> list[int]:
    seen: set[int] = set()
    dups: list[int] = []
    for d in seq:
        if d in seen:
            if d not in dups:
                dups.append(d)
        else:
            seen.add(d)
    return dups


def _lean_saltos(seq: list[int]) -> list[tuple[int, int]]:
    gaps: list[tuple[int, int]] = []
    for a, b in zip(seq, seq[1:]):
        na, nb = a // 100, b // 100
        if na >= 1 and nb > na + 1:
            gaps.append((a, b))
    return gaps


def verify_duplicado_recorte_strict(quote: str, tipo: str, dups: list[int]) -> bool:
    """Mirror BrLaw.Evidencia.verificarDuplicadoExtraido."""
    if not dups:
        return False
    lines = _scan_recorte_strict(quote)
    if lines is None:
        return False
    seq = _extract_same_parent_seq_strict(lines, tipo, tipo == "paragrafo")
    if seq is None:
        return False
    found = set(_lean_duplicados(seq))
    return all(d in found for d in dups)


def verify_remissao_dispositivo_duplicado_alvo_strict(
    quote: str,
    caminho: dict[str, int],
    pos1: int,
    pos2: int,
) -> bool:
    """Mirror BrLaw.Evidencia.verificarAlvoDuplicadoLinhas over `_scan_recorte_strict`."""
    art = int(caminho.get("artigo", 0))
    par = int(caminho.get("paragrafo", 0))
    inc = int(caminho.get("inciso", 0))
    ali = int(caminho.get("alinea", 0))
    if not _caminho_valido(art, par, inc, ali) or not (0 <= pos1 < pos2):
        return False
    lines = _scan_recorte_strict(quote)
    if lines is None:
        return False

    eh_artigo = par == 0 and inc == 0 and ali == 0
    eh_paragrafo = par != 0 and inc == 0 and ali == 0
    eh_inciso = inc != 0 and ali == 0

    def par_ok(cur_par: int | None, cur_par_rev: bool) -> bool:
        if par == 0:
            return cur_par is None
        return cur_par == par and not cur_par_rev

    cur_par: int | None = None
    cur_par_rev = False
    par_seen = 0
    cur_inc: int | None = None
    cur_inc_rev = False
    inc_seen = 0
    m1 = False
    m2 = False

    for idx, (kind, ltipo, desig, rev) in enumerate(lines):
        if kind == "fim_norma":
            return False
        if idx == 0:
            if kind != "cabecalho" or ltipo != "artigo" or desig != art or rev:
                return False
            if eh_artigo:
                if pos1 != 0:
                    return False
                m1 = True
            else:
                if pos1 == 0:
                    return False
            continue

        if eh_artigo:
            if idx == pos2:
                if kind == "cabecalho" and ltipo == "artigo" and desig == art and not rev:
                    m2 = True
                else:
                    return False
        elif eh_paragrafo:
            if kind == "cabecalho" and ltipo == "artigo":
                return False
            if idx == pos1:
                if kind == "cabecalho" and ltipo == "paragrafo" and desig == par and not rev:
                    m1 = True
                else:
                    return False
            elif idx == pos2:
                if kind == "cabecalho" and ltipo == "paragrafo" and desig == par and not rev:
                    m2 = True
                else:
                    return False
        elif eh_inciso:
            if kind == "cabecalho" and ltipo == "artigo":
                return False
            if kind == "cabecalho" and ltipo == "paragrafo":
                if idx == pos1 or idx == pos2 or par == 0 or m1:
                    return False
                if desig == par:
                    par_seen += 1
                    if par_seen > 1:
                        return False
                cur_par = desig
                cur_par_rev = rev
                cur_inc = None
                cur_inc_rev = False
                inc_seen = 0
            elif kind == "cabecalho" and ltipo == "inciso":
                if idx == pos1:
                    if desig == inc and not rev and par_ok(cur_par, cur_par_rev):
                        m1 = True
                    else:
                        return False
                elif idx == pos2:
                    if desig == inc and not rev and par_ok(cur_par, cur_par_rev):
                        m2 = True
                    else:
                        return False
            else:
                if idx == pos1 or idx == pos2:
                    return False
        else:
            # Alínea
            if kind == "cabecalho" and ltipo == "artigo":
                return False
            if kind == "cabecalho" and ltipo == "paragrafo":
                if idx == pos1 or idx == pos2 or par == 0 or m1:
                    return False
                if desig == par:
                    par_seen += 1
                    if par_seen > 1:
                        return False
                cur_par = desig
                cur_par_rev = rev
                cur_inc = None
                cur_inc_rev = False
                inc_seen = 0
            elif kind == "cabecalho" and ltipo == "inciso":
                if idx == pos1 or idx == pos2 or m1:
                    return False
                if par_ok(cur_par, cur_par_rev) and desig == inc:
                    inc_seen += 1
                    if inc_seen > 1:
                        return False
                cur_inc = desig
                cur_inc_rev = rev
            elif kind == "cabecalho" and ltipo == "alinea":
                if idx == pos1:
                    if (
                        desig == ali
                        and not rev
                        and par_ok(cur_par, cur_par_rev)
                        and cur_inc == inc
                        and not cur_inc_rev
                    ):
                        m1 = True
                    else:
                        return False
                elif idx == pos2:
                    if (
                        desig == ali
                        and not rev
                        and par_ok(cur_par, cur_par_rev)
                        and cur_inc == inc
                        and not cur_inc_rev
                    ):
                        m2 = True
                    else:
                        return False
            else:
                if idx == pos1 or idx == pos2:
                    return False

    return m1 and m2


def verify_salto_recorte_strict(quote: str, tipo: str, anterior: int, posterior: int) -> bool:
    """Mirror BrLaw.Evidencia.verificarSaltoExtraido."""
    lines = _scan_recorte_strict(quote)
    if lines is None:
        return False
    seq = _extract_same_parent_seq_strict(lines, tipo, tipo == "paragrafo")
    if seq is None:
        return False
    return (anterior, posterior) in _lean_saltos(seq)


def verify_coexistencia_paragrafo_unico_strict(quote: str, paragrafos_ativos: list[int]) -> bool:
    """Mirror BrLaw.Evidencia.verificarCoexistenciaParagrafoUnico."""
    lines = _scan_recorte_strict(quote)
    if lines is None:
        return False
    ativos: list[int] = []
    for idx, (kind, ltipo, desig, rev) in enumerate(lines):
        if kind == "fim_norma":
            return False
        if kind == "texto":
            continue
        if ltipo == "artigo":
            if idx == 0:
                continue
            return False
        if ltipo == "paragrafo" and not rev:
            ativos.append(desig)
    has_conflict = lambda ps: (1 in ps) and any(p >= 100 for p in ps)
    return has_conflict(ativos) and has_conflict(paragrafos_ativos) and all(p in ativos for p in paragrafos_ativos)


def verify_paragrafo_unico_numerado_strict(quote: str, artigo: int) -> bool:
    """Mirror BrLaw.Evidencia.verificarParagrafoUnicoNumerado."""
    lines = _scan_recorte_strict(quote)
    if not lines or len(lines) < 2:
        return False
    first = lines[0]
    if first != ("cabecalho", "artigo", artigo, False):
        return False
    last = lines[-1]
    if not (last[0] == "fim_norma" or (last[0] == "cabecalho" and last[1] == "artigo")):
        return False
    ativos: list[int] = []
    revogados: list[int] = []
    for kind, ltipo, desig, rev in lines[1:-1]:
        if kind == "fim_norma" or (kind == "cabecalho" and ltipo == "artigo"):
            return False
        if kind == "cabecalho" and ltipo == "paragrafo":
            if rev:
                revogados.append(desig)
            else:
                ativos.append(desig)
    return (not revogados) and (1 not in ativos) and ativos == [100]


def _try_append_structural_slice(
    meta: NormaMeta,
    parsed: ParsedNorma,
    evidencias: list[EvidenciaFonte],
    start: int | None,
    end: int | None,
    predicate: Callable[[str], bool],
) -> str:
    """Append a verified `recorte_estrutural` span if eligible; otherwise fail closed."""
    if start is None or end is None or start >= end:
        return "nao_verificada"
    slice_sp = parsed.slice_span(start, end)
    if slice_sp is None or not predicate(slice_sp.trecho_exato):
        return "nao_verificada"
    evidencias.append(text_span_evidence(meta, parsed, slice_sp, "recorte_estrutural"))
    return "verificada_no_kernel"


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


_GENERIC_REPEAL_WS = " \t\n\r\xa0"


def is_generic_repeal_clause_strict(quote: str) -> bool:
    """Recognize exact generic repeal clause span matching BrLaw.Evidencia.ehClausulaRevogacaoGenerica."""
    if not quote or quote[0] in _GENERIC_REPEAL_WS or quote[-1] in _GENERIC_REPEAL_WS:
        return False
    tokens: list[str] = []
    cur: list[str] = []
    for ch in quote:
        if ch in _GENERIC_REPEAL_WS:
            if cur:
                tokens.append("".join(cur))
                cur = []
        else:
            cur.append(ch)
    if cur:
        tokens.append("".join(cur))
    if len(tokens) != 5:
        return False

    def _lower_ascii(s: str) -> str:
        return "".join(chr(ord(c) + 32) if "A" <= c <= "Z" else c for c in s)

    w1, w2, w3, w4, w5 = (_lower_ascii(t) for t in tokens)
    if w1 not in ("revogam-se", "revogada", "revogadas"):
        return False
    if w2 != "as" or w4 != "em":
        return False
    if (
        len(w3) != 11
        or w3[:7] != "disposi"
        or w3[7] not in "cçÇ"
        or w3[8] not in "oõÕ"
        or w3[9:] != "es"
    ):
        return False
    if len(w5) != 9 or w5[:5] != "contr" or w5[5] not in "aáÁ" or w5[6:] != "rio":
        return False
    return True


VALID_TAX_SPECIES = frozenset(
    {"iptuBaseCalculo", "iptuAliquota", "issqn", "itbi", "taxa", "contribuicao"}
)

_ASCII_FOLD_TABLE = str.maketrans(
    "ÁÀÂÃÄáàâãäÇçÉÈÊËéèêëÍÌÎÏíìîïÓÒÔÕÖóòôõöÚÙÛÜúùûü",
    "aaaaaaaaaacceeeeeeeeiiiiiiiioooooooooouuuuuuuu",
)

_MES_PT_NUM = {
    "janeiro": 1,
    "fevereiro": 2,
    "marco": 3,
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


def _tokenize_ascii_words(s: str) -> list[str]:
    folded = s.translate(_ASCII_FOLD_TABLE).lower()
    return re.findall(r"[a-z0-9]+", folded)


def _has_token_seq(toks: list[str], pat: list[str]) -> bool:
    return _contains_token_seq(pat, toks)


_SANCTION_FORMULA_TOKENS: frozenset[tuple[str, ...]] = frozenset(
    {
        ("sanciono", "a", "seguinte", "lei"),
        ("sanciono", "seguinte", "lei"),
        ("promulgo", "a", "seguinte", "lei"),
        ("promulgo", "seguinte", "lei"),
        ("sanciono", "e", "promulgo", "a", "seguinte", "lei"),
        ("sanciona", "e", "promulga", "a", "seguinte", "lei"),
    }
)


def is_sanction_formula_strict(quote: str) -> bool:
    """Recognize exact sanction/promulgation formula matching BrLaw.Evidencia.ehFormulaSancao."""
    tokens = tuple(_strip_ascii_lower(tok) for tok in quote.split())
    return tokens in _SANCTION_FORMULA_TOKENS


def _decode_grouped_int_obrigatorio2(raw_int: str) -> int | None:
    """Decode pt-BR integer part matching BrLaw.Texto.decodificarInteiroAgrupado (exigeAgrupamento4=true)."""
    if not raw_int:
        return None
    if "." in raw_int:
        parts = raw_int.split(".")
        if len(parts) < 2:
            return None
        if not (1 <= len(parts[0]) <= 3 and parts[0].isascii() and parts[0].isdigit()):
            return None
        for grp in parts[1:]:
            if not (len(grp) == 3 and grp.isascii() and grp.isdigit()):
                return None
        return int("".join(parts))
    if not (raw_int.isascii() and raw_int.isdigit()):
        return None
    if len(raw_int) > 3:
        return None
    return int(raw_int)


def decode_brl_value_strict(quote: str) -> int | None:
    """Decode exact BRL monetary quote (`R$ 26.535,60`) matching BrLaw.Evidencia.decodificarValorBrl."""
    tokens = quote.split()
    if len(tokens) == 2 and tokens[0] == "R$":
        num_tok = tokens[1]
    elif len(tokens) == 1 and tokens[0].startswith("R$"):
        num_tok = tokens[0][2:]
    else:
        return None
    parts = num_tok.split(",")
    if len(parts) != 2:
        return None
    int_val = _decode_grouped_int_obrigatorio2(parts[0])
    frac = parts[1]
    if int_val is None or len(frac) != 2 or not (frac.isascii() and frac.isdigit()):
        return None
    return int_val * 100 + int(frac)


def decode_written_date_dia_strict(quote: str) -> int | None:
    """Decode Portuguese written date to valid YYYYMMDD matching BrLaw.Evidencia.decodificarDataExtensoDia."""
    parsed_date = decode_written_date_strict(quote)
    if parsed_date is None:
        return None
    dia, mes, ano = parsed_date
    if ano <= 0 or not _date_valid(dia, mes, ano):
        return None
    return ano * 10000 + mes * 100 + dia


def is_municipal_election_year(ano: int) -> bool:
    return ano >= 2000 and ano % 4 == 0


def municipal_mandate_end(ano: int) -> int:
    ano_fim = ano + ((4 - ano % 4) % 4)
    return ano_fim * 10000 + 1231


def is_last_180_days_mandate(d: int) -> bool:
    if d < 10000101:
        return False
    ano = d // 10000
    mes = (d // 100) % 100
    dia = d % 100
    if not _date_valid(dia, mes, ano):
        return False
    return is_municipal_election_year(ano) and (ano * 10000 + 705) <= d <= (ano * 10000 + 1231)


def violates_lrf_art21(
    data_sancao: int,
    data_eficacia: int,
    valor_anterior: int,
    valor_novo: int,
) -> tuple[bool, bool]:
    """Return `(viola_inciso_ii, viola_incisos_iii_iv)` matching BrLaw.Regras.violaLrfArt21."""
    if data_sancao < 10000101:
        return False, False
    s_ano, s_mes, s_dia = data_sancao // 10000, (data_sancao // 100) % 100, data_sancao % 100
    if not _date_valid(s_dia, s_mes, s_ano):
        return False, False
    aumento = valor_novo > valor_anterior
    viola_ii = (
        data_sancao >= LRF_EFFECTIVE_DATE
        and is_last_180_days_mandate(data_sancao)
        and aumento
    )
    viola_iii_iv = False
    if data_eficacia >= 10000101:
        e_ano, e_mes, e_dia = data_eficacia // 10000, (data_eficacia // 100) % 100, data_eficacia % 100
        if _date_valid(e_dia, e_mes, e_ano):
            viola_iii_iv = (
                data_sancao >= LC173_EFFECTIVE_DATE
                and data_eficacia > municipal_mandate_end(s_ano)
                and aumento
            )
    return viola_ii, viola_iii_iv


_LEAN_ASCII_LOWER_MAP = str.maketrans(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZÁÀÂÃÄáàâãäÇçÉÈÊËéèêëÍÌÎÏíìîïÓÒÔÕÖóòôõöÚÙÛÜúùûü",
    "abcdefghijklmnopqrstuvwxyzaaaaaaaaaacceeeeeeeeiiiiiiiioooooooooouuuuuuuu",
)

_SELF_ANNEX_REF_SEQS: tuple[tuple[str, ...], ...] = (
    ("desta", "lei"),
    ("da", "presente", "lei"),
    ("deste", "decreto"),
    ("do", "presente", "decreto"),
    ("desta", "resolucao"),
    ("da", "presente", "resolucao"),
    ("deste", "ato"),
    ("parte", "integrante", "desta", "lei"),
    ("parte", "integrante", "da", "presente", "lei"),
    ("e", "parte", "integrante", "desta", "lei"),
    ("e", "e", "parte", "integrante", "desta", "lei"),
    ("que", "faz", "parte", "integrante", "desta", "lei"),
    ("que", "faz", "parte", "integrante", "da", "presente", "lei"),
    ("integrante", "desta", "lei"),
    ("integrante", "da", "presente", "lei"),
    ("que", "integra", "esta", "lei"),
    ("que", "integra", "a", "presente", "lei"),
)


def _tokens_alfanum_ascii(s: str) -> list[str]:
    """Mirror BrLaw.Evidencia.tokensAlfanumAscii."""
    tokens: list[str] = []
    cur: list[str] = []
    for ch in s.translate(_LEAN_ASCII_LOWER_MAP):
        if ("a" <= ch <= "z") or ("0" <= ch <= "9"):
            cur.append(ch)
        elif cur:
            tokens.append("".join(cur))
            cur = []
    if cur:
        tokens.append("".join(cur))
    return tokens


def _contains_token_seq(target: tuple[str, ...] | list[str], tokens: list[str]) -> bool:
    n = len(target)
    if n == 0 or n > len(tokens):
        return False
    target_list = list(target)
    for idx in range(len(tokens) - n + 1):
        if tokens[idx : idx + n] == target_list:
            return True
    return False


def _is_valid_ymd(ano: int, mes: int, dia: int) -> bool:
    if ano <= 0 or not (1 <= mes <= 12):
        return False
    try:
        date(ano, mes, dia)
        return True
    except ValueError:
        return False


def has_anterioridade_safeguard_strict(clause: str) -> bool:
    """Match BrLaw.Evidencia.contemRessalvaAnterioridade."""
    toks = _tokenize_ascii_words(clause)
    return (
        _has_token_seq(toks, ["art", "150"])
        or _has_token_seq(toks, ["artigo", "150"])
        or _has_token_seq(toks, ["noventa", "dias"])
        or _has_token_seq(toks, ["90", "dias"])
        or _has_token_seq(toks, ["noventa", "90"])
        or _has_token_seq(toks, ["90", "noventa"])
        or "anterioridade" in toks
        or "nonagesimal" in toks
        or "noventena" in toks
    )


def _decode_day_token(tok: str) -> int | None:
    if tok in ("1o", "1a"):
        return 1
    if 1 <= len(tok) <= 2 and tok.isdigit():
        return int(tok)
    return None


def _extract_date_after_trigger(toks: list[str]) -> tuple[int, int, int] | None:
    for i in range(len(toks) - 4):
        if toks[i + 1] == "de" and toks[i + 3] == "de":
            dia = _decode_day_token(toks[i])
            mes = _MES_PT_NUM.get(toks[i + 2])
            ano_tok = toks[i + 4]
            if dia is not None and mes is not None and len(ano_tok) == 4 and ano_tok.isdigit():
                ano = int(ano_tok)
                if _is_valid_ymd(ano, mes, dia):
                    return (ano, mes, dia)
    return None


def decode_vigencia_tributaria_strict(
    clause: str, pub_date: tuple[int, int, int]
) -> tuple[int, int, int] | None:
    """Match BrLaw.Evidencia.decodificarVigenciaTributaria."""
    if not _is_valid_ymd(*pub_date) or has_anterioridade_safeguard_strict(clause):
        return None
    toks = _tokenize_ascii_words(clause)
    if not (_has_token_seq(toks, ["em", "vigor"]) or "efeitos" in toks):
        return None
    # Pass 1: explicit effects / retroactivity date takes precedence over general commencement date.
    for i, t in enumerate(toks):
        if t in ("efeitos", "retroagindo", "retroativos"):
            d = _extract_date_after_trigger(toks[i + 1 :])
            if d is not None:
                return d
    if any(w in toks for w in ("efeitos", "eteitos", "retroagindo", "retroativos", "retroativo")):
        return None
    # Pass 2: explicit general commencement date.
    for i in range(len(toks)):
        if toks[i : i + 3] in (["a", "partir", "de"], ["a", "contar", "de"], ["em", "vigor", "em"]):
            d = _extract_date_after_trigger(toks[i + 3 :])
            if d is not None:
                return d
    if (
        _has_token_seq(toks, ["na", "data", "de", "sua", "publicacao"])
        or _has_token_seq(toks, ["a", "partir", "de", "sua", "publicacao"])
        or _has_token_seq(toks, ["a", "partir", "da", "data", "de", "sua", "publicacao"])
        or _has_token_seq(toks, ["na", "data", "da", "sua", "publicacao"])
    ):
        return pub_date
    return None


_TAX_BURDEN_TOKENS = frozenset(
    {
        "institui",
        "instituido",
        "instituida",
        "instituidos",
        "instituidas",
        "cria",
        "criado",
        "criada",
        "criados",
        "criadas",
        "majora",
        "majorado",
        "majorada",
        "majorados",
        "majoradas",
        "aumenta",
        "aumentado",
        "aumentada",
        "eleva",
        "elevado",
        "elevada",
        "altera",
        "alterado",
        "alterada",
        "alterados",
        "alteradas",
        "atualiza",
        "atualizado",
        "atualizada",
        "reajusta",
        "reajustado",
        "reajustada",
        "corrige",
        "corrigido",
        "corrigida",
        "fixa",
        "fixado",
        "fixada",
        "fixados",
        "fixadas",
        "estabelece",
        "estabelecido",
        "estabelecida",
        "estabelecidos",
        "estabelecidas",
        "aprova",
        "aprovado",
        "aprovada",
        "aprovados",
        "aprovadas",
        "acrescenta",
        "acrescentado",
        "acrescentada",
        "inclui",
        "incluido",
        "incluida",
        "incide",
        "incidira",
        "incidencia",
        "cobranca",
        "cobrado",
        "cobrada",
        "cobrados",
        "cobradas",
    }
)


def tax_clause_indicates_burden_strict(quote: str) -> bool:
    """Match BrLaw.Evidencia.clausulaTributariaIndicaOneracao."""
    toks = _tokenize_ascii_words(quote)
    return (
        any(w in _TAX_BURDEN_TOKENS for w in toks)
        or _has_token_seq(toks, ["passa", "a", "vigorar"])
        or _has_token_seq(toks, ["passam", "a", "vigorar"])
        or _has_token_seq(toks, ["passa", "a", "ser"])
        or _has_token_seq(toks, ["passam", "a", "ser"])
        or _has_token_seq(toks, ["nova", "redacao"])
        or _has_token_seq(toks, ["fato", "gerador"])
        or _has_token_seq(toks, ["tem", "como", "base", "de", "calculo"])
    )


_TAX_RATE_PRESERVATION_TOKENS = frozenset(
    {
        "mantida",
        "mantidas",
        "mantido",
        "mantidos",
        "mantem",
        "inalterada",
        "inalteradas",
        "permanece",
        "permanecem",
        "conservada",
        "conservadas",
        "observada",
        "observadas",
        "respeitada",
        "respeitadas",
        "conforme",
        "sem",
    }
)


_IPTU_NAME_PREFIXES_AFTER_RATE: tuple[list[str], ...] = (
    ["do", "imposto", "sobre", "a", "propriedade", "predial", "e", "territorial", "urbana", "iptu"],
    ["do", "imposto", "sobre", "a", "propriedade", "predial", "e", "territorial", "urbana"],
    ["do", "imposto", "predial", "e", "territorial", "urbano", "iptu"],
    ["do", "imposto", "predial", "e", "territorial", "urbano"],
    ["do", "imposto", "predial", "iptu"],
    ["do", "imposto", "predial"],
    ["do", "iptu"],
)


def _skip_iptu_name_after_rate(after: list[str]) -> list[str]:
    for prefix in _IPTU_NAME_PREFIXES_AFTER_RATE:
        if after[: len(prefix)] == prefix:
            return after[len(prefix) :]
    return after


def _clause_indicates_rate_burden_tokens(toks: list[str]) -> bool:
    """Match BrLaw.Evidencia.clausulaIndicaOneracaoAliquota."""
    for i, tok in enumerate(toks):
        if tok not in ("aliquota", "aliquotas"):
            continue
        pre3 = toks[max(0, i - 3) : i]
        after_rate = _skip_iptu_name_after_rate(toks[i + 1 :])
        post3 = after_rate[:3]
        if any(w in _TAX_RATE_PRESERVATION_TOKENS for w in pre3) or any(
            w in _TAX_RATE_PRESERVATION_TOKENS for w in post3
        ):
            continue
        pre4 = toks[max(0, i - 4) : i]
        if any(w in _TAX_BURDEN_TOKENS for w in pre4):
            return True
        pre10 = toks[max(0, i - 10) : i]
        coordinated_with_e = (i >= 1 and toks[i - 1] == "e") or (
            i >= 2 and toks[i - 2] == "e" and toks[i - 1] in ("a", "as", "sua", "suas")
        )
        if (
            coordinated_with_e
            and any(w in _TAX_BURDEN_TOKENS for w in pre10)
            and not any(w in _TAX_RATE_PRESERVATION_TOKENS for w in pre10)
        ):
            return True
        post7 = after_rate[:7]
        if (
            any(w in _TAX_BURDEN_TOKENS for w in post7)
            or _has_token_seq(post7, ["passa", "a", "vigorar"])
            or _has_token_seq(post7, ["passam", "a", "vigorar"])
            or _has_token_seq(post7, ["passa", "a", "ser"])
            or _has_token_seq(post7, ["passam", "a", "ser"])
            or _has_token_seq(post7, ["nova", "redacao"])
        ):
            return True
    return False


def _mentions_iptu_tokens(toks: list[str]) -> bool:
    return (
        "iptu" in toks
        or _has_token_seq(toks, ["imposto", "predial"])
        or _has_token_seq(
            toks,
            ["imposto", "sobre", "a", "propriedade", "predial", "e", "territorial", "urbana"],
        )
    )


def tax_clause_matches_species_strict(quote: str, especie: str) -> bool:
    """Match BrLaw.Evidencia.clausulaTributariaConfereEspecie."""
    toks = _tokenize_ascii_words(quote)
    if especie == "iptuBaseCalculo":
        return (
            _has_token_seq(toks, ["planta", "generica", "de", "valores"])
            or _has_token_seq(toks, ["planta", "genenca", "de", "valores"])
            or _has_token_seq(toks, ["planta", "de", "valores"])
            or _has_token_seq(toks, ["valor", "venal"])
            or (_mentions_iptu_tokens(toks) and _has_token_seq(toks, ["base", "de", "calculo"]))
        )
    if especie == "iptuAliquota":
        return _mentions_iptu_tokens(toks) and _clause_indicates_rate_burden_tokens(toks)
    if especie == "issqn":
        return (
            "issqn" in toks
            or "iss" in toks
            or _has_token_seq(toks, ["imposto", "sobre", "servicos"])
            or _has_token_seq(toks, ["servicos", "de", "qualquer", "natureza"])
        )
    if especie == "itbi":
        return (
            "itbi" in toks
            or _has_token_seq(toks, ["transmissao", "de", "bens", "imoveis"])
            or _has_token_seq(toks, ["inter", "vivos"])
        )
    if especie == "taxa":
        return "taxa" in toks or "taxas" in toks
    if especie == "contribuicao":
        return (
            "cosip" in toks
            or "cip" in toks
            or _has_token_seq(toks, ["iluminacao", "publica"])
            or _has_token_seq(toks, ["contribuicao", "de", "melhoria"])
        )
    return False


def tax_violation_kinds(
    pub_date: tuple[int, int, int],
    eff_date: tuple[int, int, int],
    especie: str,
    onera: bool,
) -> list[str]:
    """Return list of violated CF/88 art. 150, III principles matching BrLaw.Regras."""
    if not onera or not _is_valid_ymd(*pub_date) or not _is_valid_ymd(*eff_date):
        return []
    if pub_date < (1988, 10, 5):
        return []
    out: list[str] = []
    if eff_date < pub_date:
        out.append("irretroatividade")
    if eff_date[0] <= pub_date[0]:
        out.append("anterioridade_anual")
    if especie != "iptuBaseCalculo" and pub_date >= (2003, 12, 19):
        days = max(0, (date(*eff_date) - date(*pub_date)).days)
        if days < 90:
            out.append("noventena")
    return out


_RE_TAX_EMENTA_EXCLUDE = re.compile(
    r"\b("
    r"isencao|isenta\w*|anistia|remissao|refis|parcelamento|desconto|"
    r"recuperacao fiscal|reducao d[eao]s?|prorroga\w*|beneficio fiscal|"
    r"incentivo\w*|autorregularizacao|domicilio tributario eletronico|"
    r"semana municipal|conscientizacao|cargos|fiscal fazendario|"
    r"fiscal de tributos|pmat|modernizacao da administracao|protesto|"
    r"direitos,?\s+garantias\s+e\s+deveres\s+do\s+contribuinte|"
    r"dacao em pagamento|credito adicional|abertura de credito|"
    r"subvencao|convenio|doacao|desafetacao|denomina\w*|utilidade publica|"
    r"reajuste|vencimentos|subsidio|diarias?|concurso|estagio|"
    r"plano diretor|zoneamento|codigo de obras|codigo de posturas|"
    r"plano\s+plurianual|diretrizes\s+orcamentarias|orcamento\s+anual|"
    r"padronizacao\s+e\s+uso\s+das\s+calcadas|"
    r"calendario\s+oficial|torneio\s+de\s+pesca|prova\s+aberta|"
    r"nfs-e|nota\s+fiscal\s+de\s+servicos\s+eletronica|"
    r"regime\s+tributario\s+das\s+microempresas|"
    r"ampliacao\s+d[ae]\s+rede\s+de\s+iluminacao"
    r")\b"
)

_RE_TAX_NON_FISCAL_TAXA = re.compile(
    r"\btaxa\s+de\s+("
    r"juros|administracao|selic|inflacao|mortalidade|natalidade|cambio|"
    r"crescimento|desconto|retorno|rendimento|ocupacao\s+(?:maxima|minima|do\s+solo|urbana)|"
    r"permeabilidade|aproveitamento|escolaridade|alfabetizacao|evasao|inscric\w*"
    r")\b"
)

_RE_TAX_DESONERATIVE_CLAUSE = re.compile(
    r"\b("
    r"nao\s+incide|nao\s+se\s+aplica|nao\s+sera\s+aplicada|fica\w*\s+isent[oa]s?|"
    r"isencao|anistia|remissao|desconto|reducao|reduz\w*|redutor\w*|beneficio\s+fiscal|"
    r"revoga(?:-se|m-se)?|ficam?\s+revogad[oa]s?|parcelamento"
    r")\b"
)

_RE_TAX_SUBSTANTIVE_BURDEN = re.compile(
    r"\b("
    r"fato\s+gerador|base\s+de\s+calculo|aliquota\w*|planta\s+gen[eê]r?i?ca|planta\s+genenca|"
    r"planta\s+de\s+valores|valor\s+venal|tabela\s+[ivx0-9]|"
    r"incide\b|incidira\b|incidencia|lancamento\s+do\s+iptu|"
    r"valor\s+de\s+referencia|cobranca\s+da\s+taxa|cria\s+a\s+taxa|institui\s+a\s+taxa|"
    r"fica\w*\s+(?:instituid[ao]|criad[ao]|majorad[ao]|estabelecid[ao])s?|"
    r"custeio\s+do\s+servico\s+de\s+iluminacao|construcao,?\s+montagem"
    r")\b"
)

_RE_BODY_CUTOFF = re.compile(
    r"(?im)^\s*(?:gabinete\s+do\s+prefeito|paco\s+municipal|sala\s+das\s+sessoes|anexo\s+[ivx0-9]|anexo\s+unico)\b"
)

_RE_VIGENCIA_CLAUSE = re.compile(
    r"(?is)\b(?:esta\s+lei(?:\s+complementar)?|a\s+presente\s+lei(?:\s+complementar)?)\s+"
    r"entra(?:r[aá])?\s+em\s+vigor\b[^\n.;]*(?:\n[^\n.;]*){0,2}[.;]?"
)


def _norm_ascii(s: str) -> str:
    return s.translate(_ASCII_FOLD_TABLE).lower()


def _detect_anterioridade_tributaria(meta: NormaMeta, parsed: ParsedNorma) -> dict | None:
    """Detect high-precision CF/88 art. 150, III (a/b/c) tax anteriority/irretroactivity violations."""
    pub_field = "data_publicacao" if meta.data_publicacao else "data"
    pub_str = meta.data_publicacao or meta.data
    pub_int = _valid_iso_date_int(pub_str)
    if pub_int is None or pub_int < 19881005:
        return None
    pub_date = (pub_int // 10000, (pub_int // 100) % 100, pub_int % 100)
    if not _is_valid_ymd(*pub_date):
        return None

    ementa_norm = _norm_ascii(meta.ementa or "")
    if _RE_TAX_EMENTA_EXCLUDE.search(ementa_norm):
        return None

    raw_text = parsed._source_text or ""
    if not raw_text:
        return None

    cutoff_m = _RE_BODY_CUTOFF.search(raw_text)
    body_end = cutoff_m.start() if cutoff_m else len(raw_text)
    body_text = raw_text[:body_end]
    body_norm = _norm_ascii(body_text)

    vig_matches = list(_RE_VIGENCIA_CLAUSE.finditer(body_text))
    if not vig_matches:
        return None
    vig_m = vig_matches[-1]
    vig_start, vig_end = vig_m.start(), vig_m.end()
    vig_quote = raw_text[vig_start:vig_end].strip()
    lead_ws = len(raw_text[vig_start:vig_end]) - len(raw_text[vig_start:vig_end].lstrip())
    vig_start += lead_ws
    vig_end = vig_start + len(vig_quote)

    vig_window = raw_text[max(0, vig_start - 80) : min(body_end, vig_end + 240)]
    if has_anterioridade_safeguard_strict(vig_window):
        return None

    eff_date = decode_vigencia_tributaria_strict(vig_quote, pub_date)
    if eff_date is None:
        return None

    combined_norm = f"{ementa_norm}\n{body_norm}"
    has_pgv = bool(
        re.search(r"\b(planta\s+gen[eê]r?i?ca|planta\s+genenca|planta\s+de\s+valores)\b", combined_norm)
    )
    has_iptu = bool(
        re.search(
            r"\b(iptu|imposto\s+predial|imposto\s+sobre\s+a\s+propriedade\s+predial\s+e\s+territorial\s+urbana)\b",
            combined_norm,
        )
    )
    has_iptu_base = has_pgv or bool(
        re.search(r"\bvalor\s+venal\b", combined_norm)
        or (has_iptu and re.search(r"\bbase\s+de\s+calculo\b", combined_norm))
    )
    has_iptu_aliquota = has_iptu and bool(re.search(r"\baliquotas?\b", combined_norm))
    has_issqn = bool(
        re.search(r"\b(issqn|iss|imposto\s+sobre\s+servicos|servicos\s+de\s+qualquer\s+natureza)\b", combined_norm)
    )
    has_itbi = bool(
        re.search(r"\b(itbi|transmissao\s+de\s+bens\s+imoveis|inter\s+vivos)\b", combined_norm)
    )
    has_cosip = bool(
        re.search(r"\b(cosip|cip|iluminacao\s+publica|contribuicao\s+de\s+melhoria)\b", combined_norm)
    )
    has_taxa_raw = bool(re.search(r"\btaxas?\b", combined_norm))
    has_taxa = has_taxa_raw and not (
        _RE_TAX_NON_FISCAL_TAXA.search(combined_norm)
        and not re.search(
            r"\btaxa\s+de\s+(coleta|lixo|vigilancia|sanitaria|licenca|fiscalizacao|combate|"
            r"servicos|limpeza|expediente|publicidade|obras|alvara|saude|iluminacao|conservacao|policia)\b",
            combined_norm,
        )
    )
    if not (has_iptu_base or has_iptu_aliquota or has_issqn or has_itbi or has_cosip or has_taxa):
        return None

    species_candidates: list[str] = []
    if has_iptu_base:
        species_candidates.append("iptuBaseCalculo")
    if has_issqn:
        species_candidates.append("issqn")
    if has_itbi:
        species_candidates.append("itbi")
    if has_taxa:
        species_candidates.append("taxa")
    if has_cosip:
        species_candidates.append("contribuicao")
    if has_iptu_aliquota:
        species_candidates.append("iptuAliquota")

    chunk_spans: list[tuple[int, int, str]] = []
    # Prefer individual non-empty lines first, then 2-3 line wrapped clauses,
    # avoiding overlap with the vigência clause.
    for pat in (r"[^\n]{15,}", r"[^\n]{15,}(?:\n[^\n]{1,180}){1,2}"):
        for m in re.finditer(pat, body_text):
            s0, e0 = m.start(), m.end()
            txt = raw_text[s0:e0].strip()
            if not txt or len(txt) > 500:
                continue
            lws = len(raw_text[s0:e0]) - len(raw_text[s0:e0].lstrip())
            s0 += lws
            e0 = s0 + len(txt)
            if not (e0 <= vig_start or s0 >= vig_end):
                continue
            chunk_spans.append((s0, e0, txt))

    best_match: tuple[str, int, int, str] | None = None
    for especie in species_candidates:
        if not tax_violation_kinds(pub_date, eff_date, especie, onera=True):
            continue
        for s0, e0, txt in chunk_spans:
            if not tax_clause_matches_species_strict(txt, especie):
                continue
            if not tax_clause_indicates_burden_strict(txt):
                continue
            txt_norm = _norm_ascii(txt)
            ctx_norm = _norm_ascii(raw_text[max(0, s0 - 40) : min(body_end, e0 + 120)])
            if _RE_TAX_DESONERATIVE_CLAUSE.search(ctx_norm):
                continue
            if especie == "taxa" and _RE_TAX_NON_FISCAL_TAXA.search(ctx_norm):
                continue
            if not _RE_TAX_SUBSTANTIVE_BURDEN.search(txt_norm):
                continue
            best_match = (especie, s0, e0, txt)
            break
        if best_match is not None:
            break

    if best_match is None:
        return None

    especie, trib_start, trib_end, trib_quote = best_match
    violations = tax_violation_kinds(pub_date, eff_date, especie, onera=True)
    if not violations:
        return None

    trib_span = parsed.slice_span(trib_start, trib_end)
    vig_span = parsed.slice_span(vig_start, vig_end)
    if trib_span is None or vig_span is None:
        return None
    return {
        "especie": especie,
        "publicacao": pub_date,
        "efeitos": eff_date,
        "pub_field": pub_field,
        "violations": violations,
        "trib_span": trib_span,
        "vig_span": vig_span,
        "trib_quote": trib_quote,
        "vig_quote": vig_quote,
    }


def is_self_annex_reference_strict(quote: str, anexo_id: str) -> bool:
    """Mirror BrLaw.Evidencia.ehReferenciaAnexoProprio."""
    id_toks = _tokens_alfanum_ascii(anexo_id)
    if len(id_toks) != 2 or id_toks[0] not in ("anexo", "tabela") or not id_toks[1]:
        return False
    toks = _tokens_alfanum_ascii(quote)
    id_variants = (tuple(id_toks), (id_toks[0], "n", id_toks[1]))
    return any(
        _contains_token_seq(id_seq + suf, toks)
        for id_seq in id_variants
        for suf in _SELF_ANNEX_REF_SEQS
    )


def is_complete_closing_strict(quote: str) -> bool:
    """Mirror BrLaw.Evidencia.ehFechoNormaCompleto."""
    toks = _tokens_alfanum_ascii(quote)
    has_vigencia = (
        _contains_token_seq(("entra", "em", "vigor"), toks)
        or _contains_token_seq(("entrara", "em", "vigor"), toks)
        or _contains_token_seq(("vigora", "a", "partir"), toks)
    )
    has_assinatura = (
        _contains_token_seq(("gabinete", "do", "prefeito"), toks)
        or _contains_token_seq(("paco", "municipal"), toks)
        or _contains_token_seq(("sala", "das", "sessoes"), toks)
        or "prefeito" in toks
        or "prefeita" in toks
        or "presidente" in toks
    )
    sem_truncamento = (
        not _contains_token_seq(("segue", "fls"), toks)
        and not _contains_token_seq(("segue", "fis"), toks)
        and not _contains_token_seq(("segue", "fl"), toks)
        and not _contains_token_seq(("download", "anexo"), toks)
    )
    return has_vigencia and has_assinatura and sem_truncamento


_CMD_DIV_GUARD_WORDS = frozenset(
    {
        "arts", "artigos", "passam", "ficam", "alteram", "acrescentam", "dispositivo", "dispositivos",
        "capitulo", "secao", "subsecao", "titulo", "anexo", "quadro", "tabela",
        "apos", "antes", "depois", "seguida", "subsequente", "posterior", "anterior",
    }
)
_RE_CMD_DIV_HEAD_STRICT = re.compile(
    r"^[ \t\u00a0]*(?:Artigo(?:\.|[ \t\u00a0]+)|Art(?:\.|[ \t\u00a0]+))[ \t\u00a0]*(\d{1,4})(?:\.?[ \t\u00a0]*[º°])?(?:[-–—]([A-Z])(?![A-Za-zÀ-ÖØ-öø-ÿ0-9]))?(?=[.,:; \t\u00a0\r–—-]|$)"
)
_RE_CMD_DIV_END_STRICT = re.compile(
    r"\bseguinte\s+(?:reda[çc][ãa]o|altera[çc][ãa]o|teor)\s*:\s*$",
    re.IGNORECASE,
)
_RE_CMD_DIV_ART_BODY_STRICT = re.compile(
    r"(?<![A-Za-zÀ-ÖØ-öø-ÿ0-9])(?:artigo|art)(?:\.|[ \t\r\n\u00a0]+)[ \t\u00a0]*(\d{1,4})(?:\.?[ \t\u00a0]*[º°])?(?:[-–—]([A-Z])(?![A-Za-zÀ-ÖØ-öø-ÿ0-9]))?",
    re.IGNORECASE,
)
_RE_CMD_DIV_MULTI_CONT = re.compile(
    r"^[ \t\r\n\u00a0]*(?:,[ \t\r\n\u00a0]*\d|(?:e|a|at[ée])[ \t\r\n\u00a0]+\d)",
    re.IGNORECASE,
)
_RE_CMD_DIV_BAD_ATTACHED_DASH = re.compile(r"^[-–—][A-Za-zÀ-ÖØ-öø-ÿ0-9\-–—]")
_RE_CMD_DIV_TRANS_STRICT = re.compile(
    r"""^[ \t\u00a0]*(?P<q>["“«])?[ \t\u00a0]*(?:Art\.|Artigo[ \t\u00a0]+)[ \t\u00a0]*(?P<num>\d{1,4})(?:\.?[ \t\u00a0]*[º°])?(?:[-–—](?P<suf>[A-Z])(?![A-Za-zÀ-ÖØ-öø-ÿ0-9]))?(?P<after>.*)$"""
)
_RE_CMD_DIV_DELIM_STRICT = re.compile(r"^[ \t\u00a0]*(?:[.,:;–—-]|[ \t\u00a0\r]|$)")
_RE_CMD_DIV_COMMA_CIT_STRICT = re.compile(
    r"^[ \t\u00a0]*,[ \t\u00a0]*(?:§|par\b|inciso\b|al[íi]nea\b)",
    re.IGNORECASE,
)
_RE_CMD_DIV_META_STRICT = re.compile(
    r"(?:esta\s+lei|revogam-se|entra\s+em\s+vigor|fica\s+revogad)",
    re.IGNORECASE,
)


def _strip_accents_lower(s: str) -> str:
    return "".join(
        ch for ch in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(ch) != "Mn"
    )


def verify_comando_alterador_divergente_strict(
    trecho_exato: str,
    art_comando: int,
    art_transcrito: int,
    texto_comando: str,
    texto_transcrito: str,
) -> bool:
    """Strict Python mirror of BrLaw.Evidencia.verificarComandoAlteradorDivergente."""
    if not trecho_exato or not texto_comando or not texto_transcrito:
        return False
    if len(trecho_exato) > MAX_RECORTE_CODEPOINTS:
        return False
    if art_comando == art_transcrito or art_comando <= 0 or art_transcrito <= 0:
        return False
    pos_cmd = trecho_exato.find(texto_comando)
    pos_trans = trecho_exato.find(texto_transcrito)
    if pos_cmd < 0 or pos_trans < 0:
        return False
    fim_cmd = pos_cmd + len(texto_comando)
    if not (pos_cmd < pos_trans and fim_cmd <= pos_trans):
        return False
    meio = trecho_exato[fim_cmd:pos_trans]
    for ln in meio.split("\n"):
        stripped = ln.strip()
        if not stripped:
            continue
        after_leading_quote = stripped[1:] if stripped.startswith('"') else stripped
        if (
            decode_article_header_strict(ln) is not None
            or "”" in stripped
            or "»" in stripped
            or '"' in after_leading_quote
            or stripped.startswith("§")
            or stripped.endswith(":")
        ):
            return False
    hm = _RE_CMD_DIV_HEAD_STRICT.match(texto_comando)
    if not hm:
        return False
    art_lei_num = int(hm.group(1))
    if art_lei_num == 0:
        return False
    resto = texto_comando[hm.end() :]
    if not _RE_CMD_DIV_END_STRICT.search(resto):
        return False
    words = re.findall(r"[a-z]+", _strip_accents_lower(resto))
    if any(w in _CMD_DIV_GUARD_WORDS for w in words):
        return False
    refs: list[int] = []
    for rm in _RE_CMD_DIV_ART_BODY_STRICT.finditer(resto):
        rnum = int(rm.group(1))
        if rnum == 0:
            return False
        if not rm.group(2) and _RE_CMD_DIV_BAD_ATTACHED_DASH.match(resto[rm.end() :]):
            return False
        if _RE_CMD_DIV_MULTI_CONT.match(resto[rm.end() :]):
            return False
        refs.append(encode_artigo(rnum, rm.group(2)))
    if refs != [art_comando]:
        return False
    tm = _RE_CMD_DIV_TRANS_STRICT.match(texto_transcrito)
    if not tm:
        return False
    t_num = int(tm.group("num"))
    t_suf = tm.group("suf")
    after = tm.group("after")
    if (
        t_num == 0
        or (not t_suf and _RE_CMD_DIV_BAD_ATTACHED_DASH.match(after))
        or not _RE_CMD_DIV_DELIM_STRICT.match(after)
        or _RE_CMD_DIV_COMMA_CIT_STRICT.match(after)
    ):
        return False
    decoded_trans = encode_artigo(t_num, t_suf)
    if decoded_trans != art_transcrito:
        return False
    if not tm.group("q"):
        if t_num == art_lei_num + 1 and not t_suf:
            return False
        if _RE_CMD_DIV_META_STRICT.search(_strip_accents_lower(texto_transcrito)):
            return False
    return True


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


_VIGENCIA_EDGE_PUNCT = ".,;:()"
_VIGENCIA_SIGNATURE_ANCHORS = frozenset(("gabinete", "paco", "sala", "prefeitura", "camara", "em"))
_VIGENCIA_EFFECT_ADJECTIVES = frozenset((
    "financeiro", "financeiros",
    "juridico", "juridicos",
    "legal", "legais",
    "fiscal", "fiscais",
    "funcional", "funcionais",
    "orcamentario", "orcamentarios",
    "pecuniario", "pecuniarios",
    "tributario", "tributarios",
))


def _has_retroactivity_phrase_strict(norm_toks: list[str | None]) -> bool:
    for i, w in enumerate(norm_toks):
        if w is None:
            continue
        if w.startswith("retroag") or w.startswith("retroativ"):
            return True
        if w in ("efeito", "efeitos"):
            j = i + 1
            if j < len(norm_toks) and norm_toks[j] in _VIGENCIA_EFFECT_ADJECTIVES:
                j += 1
            tail = norm_toks[j : j + 3]
            if (
                tail[:3] == ["a", "contar", "de"]
                or tail[:3] == ["a", "partir", "de"]
                or tail[:2] == ["no", "dia"]
                or (tail and tail[0] in ("desde", "em"))
            ):
                return True
    return False


def _strip_vigencia_edge_punct(tok: str) -> str:
    return tok.strip(_VIGENCIA_EDGE_PUNCT)


def _consume_written_date_prefix_strict(tokens: list[str]) -> tuple[int, list[str]] | None:
    if len(tokens) < 5:
        return None
    cand5 = [tokens[0], tokens[1], tokens[2], tokens[3], _strip_vigencia_edge_punct(tokens[4])]
    decoded = decode_written_date_strict(" ".join(cand5))
    if decoded is not None:
        dia, mes, ano = decoded
        if ano > 0 and _date_valid(dia, mes, ano):
            return (ano * 10000 + mes * 100 + dia, tokens[5:])
        return None
    if len(tokens) < 6:
        return None
    cand6 = [
        tokens[0],
        tokens[1],
        tokens[2],
        tokens[3],
        tokens[4],
        _strip_vigencia_edge_punct(tokens[5]),
    ]
    decoded6 = decode_written_date_strict(" ".join(cand6))
    if decoded6 is None:
        return None
    dia, mes, ano = decoded6
    if ano <= 0 or not _date_valid(dia, mes, ano):
        return None
    return (ano * 10000 + mes * 100 + dia, tokens[6:])


def decode_fixed_vigencia_clause_strict(quote: str) -> tuple[int, bool] | None:
    """Decode fixed-date vigência clause matching BrLaw.Texto.decodificarClausulaVigenciaFixa."""
    stripped = quote.strip(" \t\n\r")
    if not stripped:
        return None
    raw_toks = re.split(r"[ \t\n\r]+", stripped)
    if len(raw_toks) < 2:
        return None
    w0 = _fold_pt_word_strict(_strip_vigencia_edge_punct(raw_toks[0]))
    w1 = _fold_pt_word_strict(_strip_vigencia_edge_punct(raw_toks[1]))
    if w0 == "esta" and w1 in ("lei", "lel"):
        rest = raw_toks[2:]
    elif (
        w0 == "a"
        and w1 == "presente"
        and len(raw_toks) >= 3
        and _fold_pt_word_strict(_strip_vigencia_edge_punct(raw_toks[2])) in ("lei", "lel")
    ):
        rest = raw_toks[3:]
    else:
        return None
    if rest and _fold_pt_word_strict(_strip_vigencia_edge_punct(rest[0])) in (
        "complementar",
        "municipal",
        "organica",
    ):
        rest = rest[1:]
    if len(rest) < 4:
        return None
    v0 = _fold_pt_word_strict(rest[0])
    v1 = _fold_pt_word_strict(rest[1])
    v2 = _fold_pt_word_strict(rest[2])
    if v0 not in ("entra", "entrara") or v1 != "em" or v2 != "vigor":
        return None
    after_vigor = rest[3:]
    if not after_vigor:
        return None
    p0 = _fold_pt_word_strict(after_vigor[0])
    if p0 == "em":
        data_and_rest = after_vigor[1:]
    elif len(after_vigor) >= 2 and p0 == "no" and _fold_pt_word_strict(after_vigor[1]) == "dia":
        data_and_rest = after_vigor[2:]
    elif (
        len(after_vigor) >= 3
        and p0 == "a"
        and _fold_pt_word_strict(after_vigor[1]) == "partir"
        and _fold_pt_word_strict(after_vigor[2]) == "de"
    ):
        data_and_rest = after_vigor[3:]
    else:
        return None
    consumed = _consume_written_date_prefix_strict(data_and_rest)
    if consumed is None:
        return None
    data_vigencia, _ = consumed
    norm_toks = [_fold_pt_word_strict(_strip_vigencia_edge_punct(tok)) for tok in raw_toks]
    declara_retro = _has_retroactivity_phrase_strict(norm_toks)
    return (data_vigencia, declara_retro)


def decode_signature_date_strict(quote: str) -> int | None:
    """Decode internal closing signature date matching BrLaw.Texto.decodificarDataAssinaturaTexto."""
    stripped = quote.strip(" \t\n\r")
    if not stripped:
        return None
    raw_toks = re.split(r"[ \t\n\r]+", stripped)
    if len(raw_toks) < 5:
        return None
    first = _fold_pt_word_strict(_strip_vigencia_edge_punct(raw_toks[0]))
    if first not in _VIGENCIA_SIGNATURE_ANCHORS:
        return None
    res5 = _consume_written_date_prefix_strict(raw_toks[-5:])
    if res5 is not None and not res5[1]:
        return res5[0]
    if len(raw_toks) >= 6:
        res6 = _consume_written_date_prefix_strict(raw_toks[-6:])
        if res6 is not None and not res6[1]:
            return res6[0]
    return None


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
    prefixo: InitVar[str]
    id: str = field(init=False)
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
    teorema: str = field(init=False)
    # Extra structured fields for Lean code generation
    payload: dict
    evidencia: Evidencia = "structurally_checked"
    evidencias: list[EvidenciaFonte] = field(default_factory=list)
    extracao: str = "nao_verificada"
    extracao_motivo: str = ""

    def __post_init__(self, prefixo: str) -> None:
        identity = (
            self.categoria, self.urn_origem, self.urn_alvo, self.artigo, self.paragrafo,
            self.payload, self.extracao, [asdict(ev) for ev in self.evidencias],
        )
        data = json.dumps(identity, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        self.id = hashlib.sha256(data.encode()).hexdigest()[:16]
        self.teorema = f"{prefixo}_{self.id}"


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


_SANCTION_FORMULA_RE = re.compile(
    r"\b(?:sanciono\s+e\s+promulgo\s+a|sanciona\s+e\s+promulga\s+a|sanciono(?:\s+a)?|promulgo(?:\s+a)?)\s+seguinte\s+lei\b",
    re.IGNORECASE,
)
_BRL_VALUE_RE = re.compile(r"R\$\s*\d{1,3}(?:\.\d{3})*,\d{2}")
_WRITTEN_DATE_RE = re.compile(
    r"\b\d{1,2}\s*[º°]?\s+de\s+(?:janeiro|fevereiro|mar[çc]o|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)\s+de\s+\d{4}\b",
    re.IGNORECASE,
)
_SIGNATURE_DATE_RE = re.compile(
    r"\bem\s+(\d{1,2})\s*[º°]?\s+de\s+([A-Za-zÀ-ÿ]+)\s+de\s+([0-9A-Za-z]{4})\b",
    re.IGNORECASE,
)
_SUBSIDY_LAW_RE = re.compile(r"\bsubs[íi]dios?\b", re.IGNORECASE)
_SUBSIDY_FIX_RE = re.compile(
    r"\b(?:fixa(?:do)?|define|estabelece|disp[õo]e\s+sobre\s+(?:a\s+fixa[çc][ãa]o\s+d)?os?\s+subs[íi]dios?)\b",
    re.IGNORECASE,
)
_EFFECT_CUE_RE = re.compile(
    r"(?:efeitos?(?:\s+financeiros)?|vigor(?:\s+a\s+partir)?|a\s+partir\s+de|a\s+contar\s+de|quadri[êe]nio|legislatura)",
    re.IGNORECASE,
)
_ROLE_PRIORITY: tuple[str, ...] = ("prefeito", "vereador", "secretario", "vice_prefeito")
_ROLE_LABELS: dict[str, str] = {
    "prefeito": "Prefeito",
    "vice_prefeito": "Vice-Prefeito",
    "secretario": "Secretários Municipais / PGM",
    "vereador": "Vereadores",
}
_ROLE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("vice_prefeito", re.compile(r"\bvice[- ]prefeito(?:\s+municipal)?\b", re.IGNORECASE)),
    ("prefeito", re.compile(r"(?<!vice-)(?<!vice )\bprefeito(?:\s+municipal)?\b", re.IGNORECASE)),
    (
        "secretario",
        re.compile(
            r"\b(?:secret[áa]rios?\s+municipa(?:l|is)|procurador[- ]geral(?:\s+do\s+munic[íi]pio)?)\b",
            re.IGNORECASE,
        ),
    ),
    ("vereador", re.compile(r"\bvereador(?:es)?\b", re.IGNORECASE)),
)
_PRESIDENTE_CAMARA_RE = re.compile(
    r"\bpresidente\s+da\s+c[âa]mara\b|\bvereador\s+presidente\b|\bexerc[íi]cio\s+da\s+presid[êe]ncia\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class _SubsidyRoleEntry:
    role: str
    valor: int
    span: TextSpan


@dataclass(frozen=True)
class _SubsidyLawFacts:
    meta: NormaMeta
    parsed: ParsedNorma
    data_sancao: int
    sanction_span: TextSpan
    data_eficacia: int
    eficacia_span: TextSpan | None
    roles: dict[str, _SubsidyRoleEntry]


def _signature_date_matches_catalog(text: str, data_sancao: int) -> bool:
    """Reject norms whose internal signature date cleanly contradicts SAPL `/data`."""
    s_ano, s_mes, s_dia = data_sancao // 10000, (data_sancao // 100) % 100, data_sancao % 100
    tail_start = max(0, len(text) - 1200)
    matches = list(_SIGNATURE_DATE_RE.finditer(text, tail_start))
    if not matches:
        return True
    m = matches[-1]
    dia = int(m.group(1))
    mes = STRICT_MONTHS_PT.get(_strip_ascii_lower(m.group(2)))
    raw_year = m.group(3)
    if mes is None:
        return True
    if raw_year.isascii() and raw_year.isdigit():
        ano = int(raw_year)
        if _date_valid(dia, mes, ano):
            return (ano * 10000 + mes * 100 + dia) == data_sancao
        return True
    # OCR-glitched 4-character year (e.g. `Q020` for `2020`): require exact day/month and >=3/4 year chars.
    target_year = f"{s_ano:04d}"
    matched_chars = sum(1 for a, b in zip(raw_year, target_year) if a == b)
    return dia == s_dia and mes == s_mes and matched_chars >= 3


def _infer_subsidy_role(context_before: str) -> str | None:
    """Identify the closest political-agent role immediately preceding a BRL value."""
    best_role: str | None = None
    best_pos = -1
    for role, pat in _ROLE_PATTERNS:
        for m in pat.finditer(context_before):
            if m.end() > best_pos:
                best_pos = m.end()
                best_role = role
    if best_role == "vereador":
        for pm in _PRESIDENTE_CAMARA_RE.finditer(context_before):
            if pm.end() >= best_pos:
                return None
    return best_role


def _extract_subsidy_law_facts(
    meta: NormaMeta,
    parsed: ParsedNorma,
) -> _SubsidyLawFacts | None:
    """Extract strictly verified subsidy facts from a sanctioned LO/LC norm."""
    if meta.tipo_sigla not in ("LO", "LC"):
        return None
    text = parsed._source_text
    if not text or not parsed.source_sha256:
        return None
    if not meta.data:
        return None
    data_ev = catalog_field_evidence(meta, "data", "data_norma")
    data_sancao = decode_sanction_date_strict(data_ev.trecho_exato)
    if data_sancao is None:
        return None

    sanction_match = _SANCTION_FORMULA_RE.search(text)
    if sanction_match is None:
        return None
    sanction_span = parsed.slice_span(sanction_match.start(), sanction_match.end())
    if sanction_span is None or not is_sanction_formula_strict(sanction_span.trecho_exato):
        return None

    if not _signature_date_matches_catalog(text, data_sancao):
        return None

    head = f"{meta.ementa}\n{text[:1500]}"
    if not (_SUBSIDY_LAW_RE.search(head) and _SUBSIDY_FIX_RE.search(head)):
        return None

    body_start = sanction_match.end()
    roles: dict[str, _SubsidyRoleEntry] = {}
    for m in _BRL_VALUE_RE.finditer(text, body_start):
        val_span = parsed.slice_span(m.start(), m.end())
        if val_span is None:
            continue
        val = decode_brl_value_strict(val_span.trecho_exato)
        if val is None or val <= 0:
            continue
        ctx_start = max(body_start, m.start() - 260)
        ctx = text[ctx_start : m.start()]
        role = _infer_subsidy_role(ctx)
        if role is None:
            # Fallback to ementa when Art. 1º fixes a single role's subsidy without repeating the noun.
            role = _infer_subsidy_role(meta.ementa or "")
        if role is not None and role not in roles:
            roles[role] = _SubsidyRoleEntry(role=role, valor=val, span=val_span)

    if not roles:
        return None

    data_eficacia = 0
    eficacia_span: TextSpan | None = None
    best_eff_priority = -1
    for dm in _WRITTEN_DATE_RE.finditer(text, body_start):
        d_span = parsed.slice_span(dm.start(), dm.end())
        if d_span is None:
            continue
        d_int = decode_written_date_dia_strict(d_span.trecho_exato)
        if d_int is None or d_int < data_sancao:
            continue
        window = text[max(body_start, dm.start() - 160) : min(len(text), dm.end() + 80)]
        if not _EFFECT_CUE_RE.search(window):
            continue
        priority = 2 if re.search(r"efeitos?|a\s+partir\s+de|a\s+contar\s+de", window, re.IGNORECASE) else 1
        if priority > best_eff_priority or (priority == best_eff_priority and d_int > data_eficacia):
            best_eff_priority = priority
            data_eficacia = d_int
            eficacia_span = d_span

    return _SubsidyLawFacts(
        meta=meta,
        parsed=parsed,
        data_sancao=data_sancao,
        sanction_span=sanction_span,
        data_eficacia=data_eficacia,
        eficacia_span=eficacia_span,
        roles=roles,
    )


def _format_brl(centavos: int) -> str:
    reais, cents = divmod(centavos, 100)
    return f"R$ {reais:,}".replace(",", ".") + f",{cents:02d}"


def _format_dia(d: int) -> str:
    return f"{d % 100:02d}/{(d // 100) % 100:02d}/{d // 10000:04d}"


def _analyze_despesa_pessoal_periodo_eleitoral_lrf(
    catalog: list[NormaMeta],
    parsed_by_urn: dict[str, ParsedNorma],
) -> list[Achado]:
    """Detect electoral-period / post-mandate personnel-expense increases violating LRF art. 21, II–IV."""
    extracted: list[_SubsidyLawFacts] = []
    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if parsed is None:
            continue
        facts = _extract_subsidy_law_facts(meta, parsed)
        if facts is not None:
            extracted.append(facts)

    extracted.sort(key=lambda f: (f.data_sancao, f.meta.ano, f.meta.numero, f.meta.source_id))
    latest_by_role: dict[str, tuple[_SubsidyLawFacts, _SubsidyRoleEntry]] = {}
    findings: list[Achado] = []

    for cur in extracted:
        matched_violations: list[tuple[str, _SubsidyRoleEntry, _SubsidyLawFacts, _SubsidyRoleEntry, bool, bool]] = []
        if cur.data_sancao >= LRF_EFFECTIVE_DATE:
            for role in _ROLE_PRIORITY:
                cur_entry = cur.roles.get(role)
                prev_pair = latest_by_role.get(role)
                if cur_entry is None or prev_pair is None:
                    continue
                prev_law, prev_entry = prev_pair
                if prev_law.meta.urn == cur.meta.urn or prev_law.data_sancao >= cur.data_sancao:
                    continue
                viola_ii, viola_iii_iv = violates_lrf_art21(
                    cur.data_sancao,
                    cur.data_eficacia,
                    prev_entry.valor,
                    cur_entry.valor,
                )
                if viola_ii or viola_iii_iv:
                    matched_violations.append((role, cur_entry, prev_law, prev_entry, viola_ii, viola_iii_iv))

        if matched_violations:
            role, cur_entry, prev_law, prev_entry, viola_ii, viola_iii_iv = matched_violations[0]
            data_ev = catalog_field_evidence(cur.meta, "data", "data_norma")
            prev_data_ev = catalog_field_evidence(prev_law.meta, "data", "data_norma_anterior")
            if data_ev is not None and prev_data_ev is not None:
                regime = "pos_lc173" if cur.data_sancao >= LC173_EFFECTIVE_DATE else "pre_lc173"
                if viola_ii and viola_iii_iv:
                    fundamento = "LRF art. 21, II, III e IV (redação LC 173/2020)"
                elif viola_iii_iv:
                    fundamento = "LRF art. 21, III e IV (redação LC 173/2020)"
                elif regime == "pos_lc173":
                    fundamento = "LRF art. 21, II (redação LC 173/2020)"
                else:
                    fundamento = "LRF art. 21, II (redação original da LC 101/2000)"

                prev_label = f"{prev_law.meta.tipo_sigla} {prev_law.meta.numero}/{prev_law.meta.ano}"
                role_label = _ROLE_LABELS.get(role, role)
                eficacia_txt = (
                    f", com efeitos a partir de {_format_dia(cur.data_eficacia)}"
                    if cur.eficacia_span is not None
                    else ""
                )
                extra_roles = [
                    f"{_ROLE_LABELS.get(r, r)} ({_format_brl(pe.valor)} -> {_format_brl(ce.valor)})"
                    for r, ce, _, pe, _, _ in matched_violations[1:]
                ]
                extra_txt = f" Também eleva {', '.join(extra_roles)}." if extra_roles else ""
                detalhe = (
                    f"{cur.meta.tipo_sigla} {cur.meta.numero}/{cur.meta.ano} "
                    f"(sancionada em {_format_dia(cur.data_sancao)}{eficacia_txt}) eleva o subsídio de "
                    f"{role_label} de {_format_brl(prev_entry.valor)} ({prev_label}, "
                    f"{_format_dia(prev_law.data_sancao)}) para {_format_brl(cur_entry.valor)}, "
                    f"em potencial afronta ao {fundamento}.{extra_txt}"
                )
                evidencias = [
                    text_span_evidence(cur.meta, cur.parsed, cur.sanction_span, "formula_sancao"),
                    data_ev,
                    text_span_evidence(cur.meta, cur.parsed, cur_entry.span, "valor_novo"),
                    text_span_evidence(prev_law.meta, prev_law.parsed, prev_entry.span, "valor_anterior"),
                    prev_data_ev,
                ]
                if cur.eficacia_span is not None:
                    evidencias.append(
                        text_span_evidence(cur.meta, cur.parsed, cur.eficacia_span, "data_eficacia")
                    )
                findings.append(
                    Achado(
                        prefixo="lrf",
                        categoria="despesa_pessoal_periodo_eleitoral_lrf",
                        grau="certo",
                        urn_origem=cur.meta.urn,
                        norma_origem=f"{cur.meta.tipo_sigla} {cur.meta.numero}/{cur.meta.ano}",
                        url_origem=cur.meta.url_norma,
                        urn_alvo=prev_law.meta.urn,
                        norma_alvo=prev_label,
                        url_alvo=prev_law.meta.url_norma,
                        artigo=1,
                        paragrafo=0,
                        detalhe=detalhe,
                        trecho=cur_entry.span.trecho_exato,
                        payload={
                            "cargo": role,
                            "data_sancao": cur.data_sancao,
                            "data_eficacia": cur.data_eficacia,
                            "valor_anterior": prev_entry.valor,
                            "valor_novo": cur_entry.valor,
                            "norma_anterior_urn": prev_law.meta.urn,
                            "norma_anterior_label": prev_label,
                            "data_norma_anterior": prev_law.data_sancao,
                            "viola_inciso_ii": viola_ii,
                            "viola_incisos_iii_iv": viola_iii_iv,
                            "regime": regime,
                        },
                        evidencias=evidencias,
                        extracao="verificada_no_kernel",
                    )
                )

        for role, entry in cur.roles.items():
            latest_by_role[role] = (cur, entry)

    return findings


_DELEG_DETALHE = {
    "fixacaoMultaSemFaixa": (
        "Delega a Decreto a fixação do valor de multa sem faixa legal (piso/teto) na norma "
        "(CF/88 art. 5º, II; CTN art. 97, V)"
    ),
    "reducaoTributaria": (
        "Autoriza o Executivo a conceder ou estabelecer redução tributária por Decreto "
        "(CF/88 art. 150, I e § 6º; CTN art. 97, VI)"
    ),
    "atualizacaoTabelaIptuSemIndice": (
        "Delega a Decreto a atualização da Tabela de Valores do IPTU sem vínculo a índice "
        "oficial de correção monetária (CTN art. 97, II; Súmula 160/STJ)"
    ),
}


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
    revogada_norma_eventos: dict[str, list[tuple[int, NormaMeta, str, TextSpan | None, bool]]] = {}
    revogado_artigo: dict[tuple[str, int], list[str]] = {}
    revogado_artigo_eventos: dict[tuple[str, int], list[tuple[int, NormaMeta, TextSpan | None, bool]]] = {}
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
                revogada_norma_eventos.setdefault(target.urn, []).append(
                    (meta_date, meta, rev.snippet, rev.span, rev.clausula_inicio_provado)
                )
            else:
                revogado_artigo.setdefault((target.urn, rev.artigo), []).append(meta.urn)
                revogado_artigo_eventos.setdefault((target.urn, rev.artigo), []).append(
                    (meta_date, meta, rev.span, rev.clausula_inicio_provado)
                )

    achados: list[Achado] = []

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
        by_repealer: dict[str, tuple[int, NormaMeta, str, TextSpan | None, bool]] = {}
        for ev_date, ev_meta, ev_snip, ev_span, ev_proven in events:
            if ev_date > 0 and ev_meta.urn not in by_repealer:
                by_repealer[ev_meta.urn] = (ev_date, ev_meta, ev_snip, ev_span, ev_proven)
        ordered = sorted(by_repealer.values(), key=lambda x: (x[0], x[1].urn))
        if len(ordered) >= 2:
            first_date, first_meta, _, first_span, first_proven = ordered[0]
            target_meta = next((m for m in catalog if m.urn == target_urn), None)
            if target_meta is None:
                continue
            label_alvo = f"{target_meta.tipo_sigla} {target_meta.numero}/{target_meta.ano}"
            label_first = f"{first_meta.tipo_sigla} {first_meta.numero}/{first_meta.ano}"
            for sec_date, sec_meta, sec_snip, sec_span, sec_proven in ordered[1:]:
                if first_date < sec_date:
                    label_sec = f"{sec_meta.tipo_sigla} {sec_meta.numero}/{sec_meta.ano}"
                    evidencias = [
                        *catalog_record_evidence(target_meta, "cat_alvo"),
                        text_span_evidence(first_meta, parsed_by_urn[first_meta.urn], first_span, "primeira_revogacao"),
                        *catalog_record_evidence(first_meta, "cat_rev1"),
                        text_span_evidence(sec_meta, parsed_by_urn[sec_meta.urn], sec_span, "segunda_revogacao"),
                        *catalog_record_evidence(sec_meta, "cat_rev2"),
                    ]
                    dec1 = (
                        decode_repeal_clause_strict(first_span.trecho_exato) if (first_span and first_proven) else None
                    )
                    dec2 = decode_repeal_clause_strict(sec_span.trecho_exato) if (sec_span and sec_proven) else None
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
                            prefixo="rev_dup",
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

    # 1b2. Simultaneous normative collision (LINDB art. 2º, § 1º; LC 95/1998 arts. 9º e 12):
    # (i) two distinct norms sanctioned on the same date acting on the same concrete target device
    #     without one expressly repealing the other; or
    # (ii) the same norm simultaneously altering and repealing the same target device at the same
    #      structural level.
    whole_repeals_by_norm: dict[str, set[str]] = {}
    for m_rev in catalog:
        p_rev = parsed_by_urn.get(m_rev.urn)
        if not p_rev:
            continue
        targets_rev: set[str] = set()
        for rev in p_rev.revogacoes:
            if rev.artigo != 0:
                continue
            t_rev = by_key.get(_norm_key(rev.target_tipo, rev.target_numero, rev.target_ano))
            if t_rev and t_rev.urn != m_rev.urn:
                targets_rev.add(t_rev.urn)
        if targets_rev:
            whole_repeals_by_norm[m_rev.urn] = targets_rev

    def _dispositivo_scope_rank(disp: str) -> tuple[int, str]:
        if not disp.startswith("art."):
            return (0, disp)
        return (1 + disp.count(":"), disp)

    _TARGET_TIPO_CODE = {"LO": 1, "LC": 2, "LOM": 3, "ELO": 4, "DL": 5}

    def _resolve_target_ref(
        target_tipo: str, target_numero: str, target_ano: int
    ) -> tuple[str, int, str, str, str]:
        t_key = _norm_key(target_tipo, target_numero, target_ano)
        t_meta = by_key.get(t_key)
        if t_meta is not None and t_meta.source_id > 0:
            return (
                t_meta.urn,
                t_meta.source_id,
                t_meta.urn,
                f"{t_meta.tipo_sigla} {t_meta.numero}/{t_meta.ano}",
                t_meta.url_norma,
            )
        num_digits = int("".join(ch for ch in target_numero if ch.isdigit()) or "0")
        tipo_code = _TARGET_TIPO_CODE.get(target_tipo, 9)
        synth_id = target_ano * 1_000_000 + num_digits * 10 + tipo_code
        canon_key = f"{target_tipo}:{target_numero}/{target_ano}"
        return (
            canon_key,
            synth_id,
            "",
            f"{target_tipo} {target_numero}/{target_ano}",
            "",
        )

    def _resolve_effective_date(
        meta_eff: NormaMeta, parsed_eff: ParsedNorma
    ) -> tuple[int, str, str] | None:
        """Resolve operative commencement date as (YYYYMMDD, iso, source_kind) or None."""
        modo = parsed_eff.vigencia_modo
        if modo == "data_explicita" and parsed_eff.vigencia_data:
            d_int = _valid_iso_date_int(parsed_eff.vigencia_data)
            if d_int > 0:
                return d_int, parsed_eff.vigencia_data, "texto"
            return None
        if modo == "na_publicacao" and meta_eff.data_publicacao:
            d_int = _valid_iso_date_int(meta_eff.data_publicacao)
            if d_int > 0:
                return d_int, meta_eff.data_publicacao, "data_publicacao"
            return None
        if (
            modo == "dias_pos_publicacao"
            and parsed_eff.vigencia_dias is not None
            and meta_eff.data_publicacao
        ):
            pub_int = _valid_iso_date_int(meta_eff.data_publicacao)
            if pub_int > 0:
                try:
                    eff_dt = date.fromisoformat(meta_eff.data_publicacao[:10]) + timedelta(
                        days=parsed_eff.vigencia_dias
                    )
                    eff_iso = eff_dt.isoformat()
                    return _valid_iso_date_int(eff_iso), eff_iso, "data_publicacao"
                except ValueError:
                    return None
        return None

    same_day_buckets: dict[
        tuple[int, str, str],
        list[tuple[NormaMeta, ParsedNorma, object, int, str, str, str, str, str]],
    ] = {}
    for m_act in catalog:
        p_act = parsed_by_urn.get(m_act.urn)
        if not p_act or p_act.has_consolidated_history or not p_act.acoes_dispositivo:
            continue
        if m_act.source_id <= 0:
            continue
        eff_res = _resolve_effective_date(m_act, p_act)
        d_vig = eff_res[0] if eff_res is not None else 0
        vig_iso = eff_res[1] if eff_res is not None else ""
        vig_src = eff_res[2] if eff_res is not None else ""
        d_fallback = d_vig if d_vig > 0 else _iso_to_int(m_act.data)
        self_key = _norm_key(m_act.tipo_sigla, m_act.numero, m_act.ano)
        intra_by_dev: dict[tuple[str, str], dict[str, tuple[object, int, str, str, str]]] = {}
        for acao in p_act.acoes_dispositivo:
            if _norm_key(acao.target_tipo, acao.target_numero, acao.target_ano) == self_key:
                continue
            target_key_str, alvo_id, alvo_urn, alvo_label, alvo_url = _resolve_target_ref(
                acao.target_tipo, acao.target_numero, acao.target_ano
            )
            if alvo_id <= 0 or alvo_urn == m_act.urn:
                continue
            if d_vig > 0:
                same_day_buckets.setdefault((d_vig, target_key_str, acao.dispositivo), []).append(
                    (m_act, p_act, acao, alvo_id, alvo_urn, alvo_label, alvo_url, vig_iso, vig_src)
                )
            intra_by_dev.setdefault((target_key_str, acao.dispositivo), {}).setdefault(
                acao.op, (acao, alvo_id, alvo_urn, alvo_label, alvo_url)
            )

        # Mode 2: intra-norm self-contradiction (same norm alters and repeals the exact same device)
        for (_, disp), ops_map in sorted(intra_by_dev.items()):
            if "altera" in ops_map and "revoga" in ops_map:
                acao_alt, alvo_id, alvo_urn, alvo_label, alvo_url = ops_map["altera"]
                acao_rev, _, _, _, _ = ops_map["revoga"]
                label_m = f"{m_act.tipo_sigla} {m_act.numero}/{m_act.ano}"
                evidencias = [
                    text_span_evidence(m_act, p_act, acao_alt.span, "acao_altera"),
                    text_span_evidence(m_act, p_act, acao_rev.span, "acao_revoga"),
                ]
                achados.append(
                    Achado(
                        prefixo="col_sim",
                        categoria="colisao_normativa_simultanea",
                        grau="certo",
                        urn_origem=m_act.urn,
                        norma_origem=label_m,
                        url_origem=m_act.url_norma,
                        urn_alvo=alvo_urn,
                        norma_alvo=alvo_label,
                        url_alvo=alvo_url,
                        artigo=acao_alt.artigo,
                        paragrafo=acao_alt.paragrafo,
                        detalhe=(
                            f"{label_m} simultaneamente altera e revoga {disp} de {alvo_label} "
                            f"no mesmo ato normativo (LC 95/1998 arts. 9º e 12)"
                        ),
                        trecho=f"Altera: {acao_alt.snippet} || Revoga: {acao_rev.snippet}",
                        payload={
                            "modo": "mesmo_ato",
                            "a": {
                                "norma_id": m_act.source_id,
                                "data_vigencia": d_fallback,
                                "alvo_id": alvo_id,
                                "dispositivo": disp,
                                "op": "altera",
                                "revoga_outra": False,
                            },
                            "b": {
                                "norma_id": m_act.source_id,
                                "data_vigencia": d_fallback,
                                "alvo_id": alvo_id,
                                "dispositivo": disp,
                                "op": "revoga",
                                "revoga_outra": False,
                            },
                        },
                        evidencias=evidencias,
                        extracao="nao_verificada",
                    )
                )

    # Mode 1: same-effective-date collision across distinct norms on the same concrete target device
    pair_collisions: dict[
        tuple[str, str, str],
        list[
            tuple[
                str,
                int,
                str,
                NormaMeta,
                ParsedNorma,
                object,
                str,
                NormaMeta,
                ParsedNorma,
                object,
                str,
                int,
                str,
                str,
                str,
            ]
        ],
    ] = {}
    for (d_vig, target_key_str, disp), entries in sorted(same_day_buckets.items()):
        # Keep one action per norm per (effective date, target, device), preferring "altera"
        by_norm: dict[str, tuple[NormaMeta, ParsedNorma, object, int, str, str, str, str, str]] = {}
        for entry in entries:
            m_e, _, a_e, _, _, _, _, _, _ = entry
            prev = by_norm.get(m_e.urn)
            if prev is None or (prev[2].op != "altera" and a_e.op == "altera"):
                by_norm[m_e.urn] = entry
        ordered_entries = sorted(by_norm.values(), key=lambda e: (e[0].source_id, e[0].urn))
        if len(ordered_entries) < 2:
            continue
        for i in range(len(ordered_entries)):
            m_a, p_a, a_a, alvo_id, alvo_urn, alvo_label, alvo_url, vig_iso_a, vig_src_a = ordered_entries[i]
            for j in range(i + 1, len(ordered_entries)):
                m_b, p_b, a_b, _, _, _, _, _, vig_src_b = ordered_entries[j]
                if m_a.source_id == m_b.source_id:
                    continue
                if a_a.op != "altera" and a_b.op != "altera":
                    continue
                if m_b.urn in whole_repeals_by_norm.get(m_a.urn, ()):
                    continue
                if m_a.urn in whole_repeals_by_norm.get(m_b.urn, ()):
                    continue
                pair_collisions.setdefault((m_a.urn, m_b.urn, target_key_str), []).append(
                    (
                        disp,
                        d_vig,
                        vig_iso_a,
                        m_a,
                        p_a,
                        a_a,
                        vig_src_a,
                        m_b,
                        p_b,
                        a_b,
                        vig_src_b,
                        alvo_id,
                        alvo_urn,
                        alvo_label,
                        alvo_url,
                    )
                )

    for _, items_pair in sorted(pair_collisions.items()):
        primary = min(items_pair, key=lambda it: _dispositivo_scope_rank(it[0]))
        (
            disp,
            d_vig,
            vig_iso,
            m_a,
            p_a,
            a_a,
            vig_src_a,
            m_b,
            p_b,
            a_b,
            vig_src_b,
            alvo_id,
            alvo_urn,
            alvo_label,
            alvo_url,
        ) = primary
        all_disps = sorted({it[0] for it in items_pair}, key=_dispositivo_scope_rank)
        disps_fmt = ", ".join(all_disps)
        label_a = f"{m_a.tipo_sigla} {m_a.numero}/{m_a.ano}"
        label_b = f"{m_b.tipo_sigla} {m_b.numero}/{m_b.ano}"
        evidencias = [
            text_span_evidence(m_a, p_a, a_a.span, "acao_norma_a"),
            text_span_evidence(m_b, p_b, a_b.span, "acao_norma_b"),
        ]
        if p_a.vigencia_span is not None:
            evidencias.append(text_span_evidence(m_a, p_a, p_a.vigencia_span, "clausula_vigencia_a"))
        if vig_src_a == "data_publicacao":
            evidencias.append(catalog_field_evidence(m_a, "data_publicacao", "data_publicacao_a"))
        if p_b.vigencia_span is not None:
            evidencias.append(text_span_evidence(m_b, p_b, p_b.vigencia_span, "clausula_vigencia_b"))
        if vig_src_b == "data_publicacao":
            evidencias.append(catalog_field_evidence(m_b, "data_publicacao", "data_publicacao_b"))
        achados.append(
            Achado(
                prefixo="col_sim",
                categoria="colisao_normativa_simultanea",
                grau="certo",
                urn_origem=m_a.urn,
                norma_origem=label_a,
                url_origem=m_a.url_norma,
                urn_alvo=alvo_urn,
                norma_alvo=alvo_label,
                url_alvo=alvo_url,
                artigo=a_a.artigo,
                paragrafo=a_a.paragrafo,
                detalhe=(
                    f"{label_a} e {label_b} entram em vigor na mesma data ({vig_iso}) e "
                    f"atuam simultaneamente sobre {disps_fmt} de {alvo_label} sem revogação expressa entre si "
                    f"(LINDB art. 2º, § 1º; LC 95/1998 arts. 9º e 12)"
                ),
                trecho=f"{label_a}: {a_a.snippet} || {label_b}: {a_b.snippet}",
                payload={
                    "modo": "mesma_data",
                    "a": {
                        "norma_id": m_a.source_id,
                        "data_vigencia": d_vig,
                        "alvo_id": alvo_id,
                        "dispositivo": disp,
                        "op": a_a.op,
                        "revoga_outra": False,
                    },
                    "b": {
                        "norma_id": m_b.source_id,
                        "data_vigencia": d_vig,
                        "alvo_id": alvo_id,
                        "dispositivo": disp,
                        "op": a_b.op,
                        "revoga_outra": False,
                    },
                },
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
                    prefixo="pub_ant",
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
                    payload={"data_sancao": data_sancao_int, "data_publicacao": data_pub_int},
                    evidencias=evidencias,
                    extracao="verificada_no_kernel" if pub_ant_verified else "nao_verificada",
                )
            )

        # 1c-bis. Fixed-date vigência clause earlier than both catalog sanction and internal signature,
        # without express retroactivity (LINDB art. 1º; LC 95/1998 art. 8º; CF/88 art. 5º, XXXVI)
        vf = parsed.vigencia_fixa
        if (
            vf is not None
            and not vf.declara_retroatividade
            and not parsed.has_duplicate_scan
            and data_sancao_int
            and vf.data_assinatura_texto is not None
            and vf.data_vigencia < data_sancao_int
            and vf.data_vigencia < vf.data_assinatura_texto
        ):
            evidencias = [
                text_span_evidence(meta, parsed, vf.clausula_span, "clausula_vigencia"),
                text_span_evidence(meta, parsed, vf.assinatura_span, "data_assinatura_texto"),
                catalog_field_evidence(meta, "data", "data_sancao_catalogo"),
            ]
            vig_ant_verified = (
                decode_fixed_vigencia_clause_strict(evidencias[0].trecho_exato)
                == (vf.data_vigencia, False)
                and decode_signature_date_strict(evidencias[1].trecho_exato)
                == vf.data_assinatura_texto
                and decode_catalog_date_field_strict("data", evidencias[2].trecho_exato)
                == data_sancao_int
            )
            achados.append(
                Achado(
                    prefixo="vig_ant",
                    categoria="vigencia_anterior_sancao",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=0,
                    paragrafo=0,
                    detalhe=(
                        f"Vigência fixa ({vf.data_vigencia}) anterior à sanção no catálogo "
                        f"({data_sancao_int}) e à assinatura no texto ({vf.data_assinatura_texto}), "
                        f"sem retroatividade expressa"
                    ),
                    trecho=f"{vf.clausula_snippet} | {vf.assinatura_snippet}",
                    payload={
                        "data_vigencia": vf.data_vigencia,
                        "data_sancao_catalogo": data_sancao_int,
                        "data_assinatura_texto": vf.data_assinatura_texto,
                        "declara_retroatividade": False,
                    },
                    evidencias=evidencias,
                    extracao="verificada_no_kernel" if vig_ant_verified else "nao_verificada",
                )
            )

        # 1d. Generic repeal clause post-LC 107/2001 (2001-04-27)
        if parsed.clausula_revogacao_generica and data_sancao_int and data_sancao_int >= 20010427:
            evidencias = [
                text_span_evidence(meta, parsed, parsed.clausula_revogacao_generica_span, "clausula_revogacao_generica"),
                catalog_field_evidence(meta, "data", "data_norma"),
            ]
            rev_gen_verified = (
                is_generic_repeal_clause_strict(evidencias[0].trecho_exato)
                and decode_sanction_date_strict(evidencias[1].trecho_exato) == data_sancao_int
            )
            achados.append(
                Achado(
                    prefixo="rev_gen",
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
                    payload={"data_norma": data_sancao_int},
                    evidencias=evidencias,
                    extracao="verificada_no_kernel" if rev_gen_verified else "nao_verificada",
                )
            )

        # 1d-bis. Tax anteriority and irretroactivity (CF/88 art. 150, III, a/b/c and § 1º; CTN art. 104)
        tax_hit = _detect_anterioridade_tributaria(meta, parsed)
        if tax_hit is not None:
            pub_y, pub_m, pub_d = tax_hit["publicacao"]
            eff_y, eff_m, eff_d = tax_hit["efeitos"]
            pub_field = tax_hit["pub_field"]
            especie = tax_hit["especie"]
            ev_trib = text_span_evidence(meta, parsed, tax_hit["trib_span"], "clausula_tributaria")
            ev_vig = text_span_evidence(meta, parsed, tax_hit["vig_span"], "clausula_vigencia")
            ev_pub = catalog_field_evidence(meta, pub_field, "data_publicacao")
            evidencias = [ev_trib, ev_vig, ev_pub]
            pub_int_decoded = decode_catalog_date_field_strict(pub_field, ev_pub.trecho_exato)
            pub_int_expected = pub_y * 10000 + pub_m * 100 + pub_d
            ant_verified = (
                pub_int_decoded == pub_int_expected
                and decode_vigencia_tributaria_strict(ev_vig.trecho_exato, (pub_y, pub_m, pub_d))
                == (eff_y, eff_m, eff_d)
                and tax_clause_matches_species_strict(ev_trib.trecho_exato, especie)
                and bool(tax_violation_kinds((pub_y, pub_m, pub_d), (eff_y, eff_m, eff_d), especie, True))
            )
            viols_label = ", ".join(tax_hit["violations"])
            achados.append(
                Achado(
                    prefixo="ant_trib",
                    categoria="anterioridade_e_irretroatividade_tributaria",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=0,
                    paragrafo=0,
                    detalhe=(
                        f"Violação tributária ({viols_label}; espécie={especie}): "
                        f"publicação {pub_y:04d}-{pub_m:02d}-{pub_d:02d}, "
                        f"efeitos {eff_y:04d}-{eff_m:02d}-{eff_d:02d} (CF/88 art. 150, III)"
                    ),
                    trecho=f"{tax_hit['trib_quote']} | {tax_hit['vig_quote']}",
                    payload={
                        "especie": especie,
                        "publicacao": [pub_y, pub_m, pub_d],
                        "efeitos": [eff_y, eff_m, eff_d],
                        "onera_contribuinte": True,
                        "violacoes": tax_hit["violations"],
                    },
                    evidencias=evidencias,
                    extracao="verificada_no_kernel" if ant_verified else "nao_verificada",
                )
            )

        # 1d-ter. Minimum-wage indexation post-CF/88 (1988-10-05; CF/88 art. 7º, IV; SV 4/STF)
        if parsed.vinculacoes_salario_minimo and data_sancao_int and data_sancao_int >= CF88_EFFECTIVE_DATE:
            for vinc in parsed.vinculacoes_salario_minimo:
                evidencias = [
                    text_span_evidence(meta, parsed, vinc.span, "clausula_vinculacao_salario_minimo"),
                    catalog_field_evidence(meta, "data", "data_norma"),
                ]
                vinc_verified = (
                    is_sm_indexation_clause_strict(evidencias[0].trecho_exato)
                    and decode_sm_multiplier_bps_strict(evidencias[0].trecho_exato) == vinc.multiplicador_bps
                    and decode_sanction_date_strict(evidencias[1].trecho_exato) == data_sancao_int
                    and vinc.multiplicador_bps > 0
                )
                pct = vinc.multiplicador_bps / 100
                pct_str = f"{pct:g}%".replace(".", ",")
                achados.append(
                    Achado(
                        prefixo="vinc_sm",
                        categoria="vinculacao_salario_minimo",
                        grau="certo",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=vinc.artigo,
                        paragrafo=vinc.paragrafo,
                        detalhe=(
                            f"Vinculação ao salário mínimo ({pct_str} do SM) vedada pela CF/88 art. 7º, IV "
                            f"e Súmula Vinculante 4/STF ({data_sancao_int})"
                        ),
                        trecho=vinc.snippet,
                        payload={
                            "data_norma": data_sancao_int,
                            "uso": "indexadorAuxilioBolsaTaxa",
                            "multiplicador_bps": vinc.multiplicador_bps,
                        },
                        evidencias=evidencias,
                        extracao="verificada_no_kernel" if vinc_verified else "nao_verificada",
                    )
                )

        # 1d2. Missing essential annex/table referenced as part of this act
        has_sapl_anexos = bool(getattr(meta, "anexos", None))
        if (
            parsed.fecho_completo_span is not None
            and parsed.anexos_referenciados
            and not parsed.has_separate_annex_download
            and not parsed.has_trailing_content_after_signature
            and not parsed.has_duplicate_scan
            and not has_sapl_anexos
        ):
            presentes_set = set(parsed.anexos_presentes)
            all_ref_ids = [ref.anexo_id for ref in parsed.anexos_referenciados]
            fecho_ev = text_span_evidence(meta, parsed, parsed.fecho_completo_span, "fecho_norma")
            for ref in parsed.anexos_referenciados:
                if ref.anexo_id in presentes_set:
                    continue
                ref_ev = text_span_evidence(meta, parsed, ref.span, "referencia_anexo")
                evidencias = [ref_ev, fecho_ev]
                anexo_verified = (
                    ref_ev.fim <= fecho_ev.fim
                    and is_self_annex_reference_strict(ref_ev.trecho_exato, ref.anexo_id)
                    and is_complete_closing_strict(fecho_ev.trecho_exato)
                )
                achados.append(
                    Achado(
                        prefixo="anexo_aus",
                        categoria="anexo_normativo_ausente",
                        grau="certo",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=ref.artigo,
                        paragrafo=0,
                        detalhe=(
                            f"{ref.anexo_id} referenciado como parte integrante do ato não consta no texto "
                            f"publicado (CF/88 art. 37, caput; LINDB art. 1º; LC 95/1998 art. 3º). "
                            f"Pode indicar omissão na publicação oficial ou arquivamento separado do anexo "
                            f"fora do PDF principal no portal SAPL."
                        ),
                        trecho=ref.snippet,
                        payload={
                            "anexo": ref.anexo_id,
                            "anexos_referenciados": all_ref_ids,
                            "anexos_presentes": list(parsed.anexos_presentes),
                        },
                        evidencias=evidencias,
                        extracao="verificada_no_kernel" if anexo_verified else "nao_verificada",
                    )
                )

        # 1d3. Delegation to Decreto in matters under strict legal reserve (CF/88 art. 5 II, art. 150 I & § 6, CTN art. 97, Súmula 160/STJ)
        for deleg in parsed.delegacoes_decreto:
            evidencias = [
                text_span_evidence(meta, parsed, deleg.span, "clausula_delegacao_decreto"),
            ]
            decoded_deleg = decode_delegation_clause_strict(evidencias[0].trecho_exato)
            deleg_verified = decoded_deleg == (deleg.materia, "decreto", False)
            achados.append(
                Achado(
                    prefixo="deleg_dec",
                    categoria="delegacao_decreto_reserva_legal",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=deleg.artigo,
                    paragrafo=deleg.paragrafo,
                    detalhe=_DELEG_DETALHE[deleg.materia],
                    trecho=deleg.snippet,
                    payload={
                        "materia": deleg.materia,
                        "instrumento": "decreto",
                        "possui_limite_inflacao_ou_faixa_legal": False,
                    },
                    evidencias=evidencias,
                    extracao="verificada_no_kernel" if deleg_verified else "nao_verificada",
                )
            )

        # 1d-ter. Divergent amending command (LC 95/1998, art. 12, III): Art. X declared, Art. Y transcribed
        for cmd in parsed.comandos_alteradores_divergentes:
            ev_cmd = text_span_evidence(meta, parsed, cmd.span, "comando_alterador_divergente")
            cmd_verified = verify_comando_alterador_divergente_strict(
                ev_cmd.trecho_exato,
                cmd.art_comando,
                cmd.art_transcrito,
                cmd.texto_comando,
                cmd.texto_transcrito,
            )
            achados.append(
                Achado(
                    prefixo="cmd_div",
                    categoria="comando_alterador_divergente",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=label_origem,
                    url_alvo=meta.url_norma,
                    artigo=cmd.art_comando,
                    paragrafo=0,
                    detalhe=(
                        f"Comando alterador declara o {decode_artigo(cmd.art_comando)}, "
                        f"mas transcreve o {decode_artigo(cmd.art_transcrito)}"
                    ),
                    trecho=cmd.snippet,
                    payload={
                        "art_comando": cmd.art_comando,
                        "art_transcrito": cmd.art_transcrito,
                        "texto_comando": cmd.texto_comando,
                        "texto_transcrito": cmd.texto_transcrito,
                    },
                    evidencias=[ev_cmd],
                    extracao="verificada_no_kernel" if cmd_verified else "nao_verificada",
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
                    label_alvo = f"{target.tipo_sigla} {target.numero}/{target.ano}"
                    evidencias = [
                        text_span_evidence(meta, parsed, rev.span, "clausula_revogacao"),
                        catalog_field_evidence(meta, "tipo_sigla", "tipo_origem"),
                        catalog_field_evidence(target, "tipo_sigla", "tipo_alvo"),
                    ]
                    achados.append(
                        Achado(
                            prefixo="hier",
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
                    label_alvo = f"{target.tipo_sigla} {target.numero}/{target.ano}"
                    evidencias = [
                        text_span_evidence(meta, parsed, alt.span, "clausula_alteracao"),
                        catalog_field_evidence(meta, "tipo_sigla", "tipo_origem"),
                        catalog_field_evidence(target, "tipo_sigla", "tipo_alvo"),
                    ]
                    achados.append(
                        Achado(
                            prefixo="hier",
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
                    trecho = " | ".join(ev.trecho_exato for ev in evidencias[:3])
                    extracao_mode = "nao_verificada"
                    for occ in parsed.artigo_ocorrencias:
                        if occ.desig != art.desig or occ.span is None:
                            continue
                        occ_end = (
                            occ.closing_boundary_span.inicio
                            if occ.closing_boundary_span is not None
                            else len(parsed._source_text)
                        )
                        while occ_end > occ.span.inicio and parsed._source_text[occ_end - 1].isspace():
                            occ_end -= 1
                        extracao_mode = _try_append_structural_slice(
                            meta,
                            parsed,
                            evidencias,
                            occ.span.inicio,
                            occ_end,
                            lambda q, ps=active_pars: verify_coexistencia_paragrafo_unico_strict(q, ps),
                        )
                        if extracao_mode == "verificada_no_kernel":
                            break
                    achados.append(
                        Achado(
                            prefixo="par_conf",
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
                            trecho=trecho,
                            payload={"paragrafos": active_pars},
                            evidencias=evidencias,
                            extracao=extracao_mode,
                        )
                    )

        # 1g. Budget credit arithmetic (Lei 4.320/1964, art. 43)
        for cred in parsed.creditos_orcamentarios:
            soma = sum(cred.parcelas)
            if soma != cred.declarado:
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
                        prefixo="cred_soma",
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
                        payload={"declarado": cred.declarado, "parcelas": cred.parcelas},
                        evidencias=evidencias,
                        extracao="verificada_no_kernel" if cred_verified else "nao_verificada",
                    )
                )

        # 1g-bis. Budget credit legality (CF/88 art. 167, V and VII; Lei 4.320/1964 art. 43, § 1º)
        if meta.tipo_sigla != "LOM" and not RE_LOA_OR_BUDGET_LAW.search(meta.ementa or ""):
            for cleg in parsed.creditos_legais:
                evidencias = []
                if cleg.auth_span is not None:
                    evidencias.append(text_span_evidence(meta, parsed, cleg.auth_span, "credito_autorizacao"))
                if cleg.fonte_span is not None:
                    evidencias.append(text_span_evidence(meta, parsed, cleg.fonte_span, "credito_fonte"))
                detalhe = cleg.motivo
                if cleg.fonte == "art43Especificada" and cleg.teto_centavos is not None and cleg.cobertura_centavos is not None:
                    detalhe = (
                        f"Cobertura declarada no art. 43 ({_fmt_brl(cleg.cobertura_centavos)}) é inferior "
                        f"ao crédito autorizado ({_fmt_brl(cleg.teto_centavos)})"
                    )
                achados.append(
                    Achado(
                        prefixo="cred_legal",
                        categoria="credito_adicional_sem_fonte_ou_ilimitado",
                        grau="certo",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=cleg.artigo,
                        paragrafo=0,
                        detalhe=detalhe,
                        trecho=cleg.snippet,
                        payload={
                            "eh_loa": cleg.eh_loa,
                            "eh_extraordinario": cleg.eh_extraordinario,
                            "teto_centavos": cleg.teto_centavos,
                            "fonte": cleg.fonte,
                            "cobertura_centavos": cleg.cobertura_centavos,
                        },
                        evidencias=evidencias,
                        extracao="nao_verificada",
                    )
                )

        # 1h. Written-out numerals vs numeric amounts (BRL, historic currencies, and percentages)
        for num in parsed.numerais:
            if num.numerico != num.por_extenso:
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
                        prefixo="num_extenso",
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
            dup_set = set(dups)
            dup_spans = [sp for d, sp in mono_ordem_spans if d in dup_set]
            evidencias = [
                text_span_evidence(meta, parsed, sp, "artigo_duplicado")
                for sp in dup_spans
            ]
            trecho = " | ".join(ev.trecho_exato for ev in evidencias[:3])
            extracao_mode = _try_append_structural_slice(
                meta,
                parsed,
                evidencias,
                min((sp.inicio for sp in dup_spans), default=None),
                max((sp.fim for sp in dup_spans), default=None),
                lambda q, ds=dups: verify_duplicado_recorte_strict(q, "artigo", ds),
            )
            achados.append(
                Achado(
                    prefixo="dup",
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
                    trecho=trecho,
                    payload={"artigos_ordem": ordem_for_lean, "duplicados": dups},
                    evidencias=evidencias,
                    extracao=extracao_mode,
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
                        prefixo="fmt_art",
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
                        gap_art_evs = [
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
                        ]
                        extracao_mode = _try_append_structural_slice(
                            meta,
                            parsed,
                            gap_art_evs,
                            a_occ.span.inicio if a_occ.span is not None else None,
                            b_occ.span.fim if b_occ.span is not None else None,
                            lambda q, a=a_occ.desig, b=b_occ.desig: verify_salto_recorte_strict(
                                q, "artigo", a, b
                            ),
                        )
                        achados.append(
                            Achado(
                                prefixo="salto_art",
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
                                payload={
                                    "sequencia": art_seq,
                                    "anterior": a_occ.desig,
                                    "posterior": b_occ.desig,
                                },
                                evidencias=gap_art_evs,
                                extracao=extracao_mode,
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
                        lone_par_evs = (
                            [text_span_evidence(meta, parsed, occ.paragrafos[0].span, "paragrafo_isolado")]
                            if occ.paragrafos[0].span is not None
                            else []
                        )
                        extracao_mode = _try_append_structural_slice(
                            meta,
                            parsed,
                            lone_par_evs,
                            occ.span.inicio if occ.span is not None else None,
                            occ.closing_boundary_span.fim
                            if occ.closing_boundary_span is not None
                            else None,
                            lambda q, art_d=occ.desig: verify_paragrafo_unico_numerado_strict(q, art_d),
                        )
                        achados.append(
                            Achado(
                                prefixo="par_isolado",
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
                                payload={"ativos": ativos, "revogados": revogados},
                                evidencias=lone_par_evs,
                                extracao=extracao_mode,
                            )
                        )

                # Sibling paragraph duplicates & gaps (numbered paragraphs only; include revoked slots)
                num_par_occs = [p for p in occ.paragrafos if p.desig >= 100]
                num_pars = [p.desig for p in num_par_occs]
                par_dups = _find_dups(num_pars)
                if par_dups:
                    dup_par_evs = [
                        text_span_evidence(meta, parsed, p.span, f"paragrafo_duplicado_{i + 1}")
                        for i, p in enumerate(p for p in num_par_occs if p.desig == par_dups[0] and p.span is not None)
                    ]
                    all_dup_par_spans = [
                        p.span for p in num_par_occs if p.desig in set(par_dups) and p.span is not None
                    ]
                    extracao_mode = _try_append_structural_slice(
                        meta,
                        parsed,
                        dup_par_evs,
                        min((sp.inicio for sp in all_dup_par_spans), default=None),
                        max((sp.fim for sp in all_dup_par_spans), default=None),
                        lambda q, ds=par_dups: verify_duplicado_recorte_strict(q, "paragrafo", ds),
                    )
                    achados.append(
                        Achado(
                            prefixo="par_dup",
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
                            payload={"sequencia": num_pars, "duplicados": par_dups},
                            evidencias=dup_par_evs,
                            extracao=extracao_mode,
                        )
                    )

                if not occ.has_unparsed_paragrafo and not occ.has_truncation and not parsed.has_truncation:
                    for a, b in _find_bounded_gaps(num_pars, max_step=10):
                        gap_par_evs: list[EvidenciaFonte] = []
                        gap_par_start: int | None = None
                        gap_par_end: int | None = None
                        for p1, p2 in zip(num_par_occs, num_par_occs[1:]):
                            if p1.desig == a and p2.desig == b:
                                if p1.span is not None:
                                    gap_par_evs.append(text_span_evidence(meta, parsed, p1.span, "paragrafo_anterior"))
                                    gap_par_start = p1.span.inicio
                                if p2.span is not None:
                                    gap_par_evs.append(text_span_evidence(meta, parsed, p2.span, "paragrafo_posterior"))
                                    gap_par_end = p2.span.fim
                                break
                        extracao_mode = _try_append_structural_slice(
                            meta,
                            parsed,
                            gap_par_evs,
                            gap_par_start,
                            gap_par_end,
                            lambda q, ant=a, post=b: verify_salto_recorte_strict(q, "paragrafo", ant, post),
                        )
                        achados.append(
                            Achado(
                                prefixo="salto_par",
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
                                payload={"sequencia": num_pars, "anterior": a, "posterior": b},
                                evidencias=gap_par_evs,
                                extracao=extracao_mode,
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
                        dup_inc_evs = [
                            text_span_evidence(meta, parsed, inc.span, f"inciso_duplicado_{i + 1}")
                            for i, inc in enumerate(inc for inc in scope_incs if inc.desig == inc_dups[0] and inc.span is not None)
                        ]
                        all_dup_inc_spans = [
                            inc.span for inc in scope_incs if inc.desig in set(inc_dups) and inc.span is not None
                        ]
                        extracao_mode = _try_append_structural_slice(
                            meta,
                            parsed,
                            dup_inc_evs,
                            min((sp.inicio for sp in all_dup_inc_spans), default=None),
                            max((sp.fim for sp in all_dup_inc_spans), default=None),
                            lambda q, ds=inc_dups: verify_duplicado_recorte_strict(q, "inciso", ds),
                        )
                        achados.append(
                            Achado(
                                prefixo="inc_dup",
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
                                payload={"sequencia": inc_seq, "duplicados": inc_dups},
                                evidencias=dup_inc_evs,
                                extracao=extracao_mode,
                            )
                        )

                    if not scope_unparsed and not scope_trunc and not parsed.has_truncation:
                        for a, b in _find_bounded_gaps(inc_seq, max_step=10):
                            gap_inc_evs: list[EvidenciaFonte] = []
                            gap_inc_start: int | None = None
                            gap_inc_end: int | None = None
                            for i1, i2 in zip(scope_incs, scope_incs[1:]):
                                if i1.desig == a and i2.desig == b:
                                    if i1.span is not None:
                                        gap_inc_evs.append(text_span_evidence(meta, parsed, i1.span, "inciso_anterior"))
                                        gap_inc_start = i1.span.inicio
                                    if i2.span is not None:
                                        gap_inc_evs.append(text_span_evidence(meta, parsed, i2.span, "inciso_posterior"))
                                        gap_inc_end = i2.span.fim
                                    break
                            extracao_mode = _try_append_structural_slice(
                                meta,
                                parsed,
                                gap_inc_evs,
                                gap_inc_start,
                                gap_inc_end,
                                lambda q, ant=a, post=b: verify_salto_recorte_strict(q, "inciso", ant, post),
                            )
                            achados.append(
                                Achado(
                                    prefixo="salto_inc",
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
                                    payload={"sequencia": inc_seq, "anterior": a, "posterior": b},
                                    evidencias=gap_inc_evs,
                                    extracao=extracao_mode,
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
                            dup_ali_evs = [
                                text_span_evidence(meta, parsed, al.span, f"alinea_duplicada_{i + 1}")
                                for i, al in enumerate(al for al in inc.alineas if al.desig == ali_dups[0] and al.span is not None)
                            ]
                            all_dup_ali_spans = [
                                al.span for al in inc.alineas if al.desig in set(ali_dups) and al.span is not None
                            ]
                            extracao_mode = _try_append_structural_slice(
                                meta,
                                parsed,
                                dup_ali_evs,
                                min((sp.inicio for sp in all_dup_ali_spans), default=None),
                                max((sp.fim for sp in all_dup_ali_spans), default=None),
                                lambda q, ds=ali_dups: verify_duplicado_recorte_strict(q, "alinea", ds),
                            )
                            achados.append(
                                Achado(
                                    prefixo="ali_dup",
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
                                    payload={"sequencia": ali_seq, "duplicados": ali_dups},
                                    evidencias=dup_ali_evs,
                                    extracao=extracao_mode,
                                )
                            )

                        if not inc.has_unparsed_alinea and not inc.has_truncation and not parsed.has_truncation:
                            for a, b in _find_bounded_gaps(ali_seq, max_step=10):
                                gap_ali_evs: list[EvidenciaFonte] = []
                                gap_ali_start: int | None = None
                                gap_ali_end: int | None = None
                                for a1, a2 in zip(inc.alineas, inc.alineas[1:]):
                                    if a1.desig == a and a2.desig == b:
                                        if a1.span is not None:
                                            gap_ali_evs.append(text_span_evidence(meta, parsed, a1.span, "alinea_anterior"))
                                            gap_ali_start = a1.span.inicio
                                        if a2.span is not None:
                                            gap_ali_evs.append(text_span_evidence(meta, parsed, a2.span, "alinea_posterior"))
                                            gap_ali_end = a2.span.fim
                                        break
                                extracao_mode = _try_append_structural_slice(
                                    meta,
                                    parsed,
                                    gap_ali_evs,
                                    gap_ali_start,
                                    gap_ali_end,
                                    lambda q, ant=a, post=b: verify_salto_recorte_strict(q, "alinea", ant, post),
                                )
                                achados.append(
                                    Achado(
                                        prefixo="salto_ali",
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
                                        payload={"sequencia": ali_seq, "anterior": a, "posterior": b},
                                        evidencias=gap_ali_evs,
                                        extracao=extracao_mode,
                                    )
                                )

        # 3. Impossible calendar dates & expired deadlines at publication
        pub_int = _iso_to_int(meta.data_publicacao or meta.data)
        for d in parsed.datas:
            if not _date_valid(d.dia, d.mes, d.ano):
                ev_data = text_span_evidence(meta, parsed, d.span, "data_citada")
                decoded = decode_written_date_strict(ev_data.trecho_exato)
                extracao_mode = (
                    "verificada_no_kernel"
                    if decoded == (d.dia, d.mes, d.ano)
                    else "nao_verificada"
                )
                achados.append(
                    Achado(
                        prefixo="data_imp",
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
                        payload={"dia": d.dia, "mes": d.mes, "ano": d.ano},
                        evidencias=[ev_data],
                        extracao=extracao_mode,
                    )
                )
            elif d.is_prazo and pub_int is not None:
                prazo_int = d.ano * 10000 + d.mes * 100 + d.dia
                if prazo_int < pub_int:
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
                            prefixo="prazo",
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
                            payload={"prazo": prazo_int, "publicacao": pub_int},
                            evidencias=evidencias,
                            extracao="verificada_no_kernel" if prazo_verified else "nao_verificada",
                        )
                    )

        # 4. Repeated adjacent words
        for rep in parsed.repeticoes:
            ev_rep = text_span_evidence(meta, parsed, rep.span, "palavra_repetida")
            decoded_pair = decode_repeated_word_pair_strict(ev_rep.trecho_exato)
            extracao_mode = (
                "verificada_no_kernel"
                if rep.span is not None
                and decoded_pair == (rep.palavra, rep.palavra)
                and rep.palavra != ""
                else "nao_verificada"
            )
            achados.append(
                Achado(
                    prefixo="rep",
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
                    payload={"palavras": [rep.palavra, rep.palavra]},
                    evidencias=[ev_rep],
                    extracao=extracao_mode,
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
                        prefixo="rem_fut",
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
                operative_evs = sorted(
                    (
                        (ev_date, ev_meta, ev_span, ev_proven)
                        for ev_date, ev_meta, _, ev_span, ev_proven in revogada_norma_eventos.get(target.urn, [])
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
                    rev_date_chosen, rev_meta, rev_span, rev_proven = operative_evs[0]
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
                    dec_rev = decode_repeal_clause_strict(rev_span.trecho_exato) if rev_proven else None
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
                        prefixo="rem_norma_rev",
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
                evidencias = [text_span_evidence(meta, parsed, rem.span, "remissao_origem")]
                last_art = max(target_parsed.artigos, key=lambda a: a.desig)
                if last_art.span is not None:
                    evidencias.append(
                        text_span_evidence(target, target_parsed, last_art.span, "ultimo_artigo_alvo")
                    )
                achados.append(
                    Achado(
                        prefixo="rem_art_inex",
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
                        extracao_motivo="ausencia_sem_cobertura_integral_no_kernel",
                    )
                )
            elif target_art is not None and art_revoked:
                operative_art_evs = sorted(
                    (
                        (ev_date, ev_meta, ev_span, ev_proven)
                        for ev_date, ev_meta, ev_span, ev_proven in revogado_artigo_eventos.get(
                            (target.urn, rem.artigo), []
                        )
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
                    rev_art_date, rev_meta, rev_span, rev_proven = operative_art_evs[0]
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
                    dec_rev = decode_repeal_clause_strict(rev_span.trecho_exato) if rev_proven else None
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
                        prefixo="rem_art_rev",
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

    # 3b. Ambiguous references to duplicated provisions (remissao_dispositivo_duplicado)
    target_dup_index: dict[int, dict[tuple[int, int, int, int], tuple[int, int, TextSpan, TextSpan]]] = {}
    for t_meta in catalog:
        t_parsed = parsed_by_urn.get(t_meta.urn)
        if (
            t_parsed is None
            or t_parsed.has_consolidated_history
            or t_parsed.has_duplicate_scan
            or t_parsed.has_ocr_noise
            or t_parsed.has_truncation
            or t_parsed.has_unparsed_artigo
            or t_parsed.self_revogada
            or t_meta.urn in revogada_norma
        ):
            continue
        scopes: dict[tuple[int, int, int, int], tuple[int, int, TextSpan, TextSpan]] = {}
        art_groups: dict[int, list] = {}
        for occ in t_parsed.artigo_ocorrencias:
            art_groups.setdefault(occ.desig, []).append(occ)
        for art_d, occs in art_groups.items():
            if (t_meta.urn, art_d) in revogado_artigo:
                continue
            if len(occs) >= 2:
                if all(
                    not o.revogado
                    and not o.suspect_ocr
                    and not o.has_ocr_noise
                    and not o.has_truncation
                    and not o.has_amendment_block
                    and o.span is not None
                    for o in occs
                ):
                    o1, o2 = occs[0], occs[1]
                    if o1.span.inicio < o2.span.inicio and o1.span.linha_inicio < o2.span.linha_inicio:
                        scopes[(art_d, 0, 0, 0)] = (o1.span.inicio, o2.span.fim, o1.span, o2.span)
                continue
            occ = occs[0]
            if (
                occ.revogado
                or occ.suspect_ocr
                or occ.has_ocr_noise
                or occ.has_truncation
                or occ.has_amendment_block
                or occ.span is None
            ):
                continue
            # Caput incisos and their alíneas (paragrafo == 0)
            if not occ.has_unparsed_inciso:
                caput_inc_groups: dict[int, list] = {}
                for inc_o in occ.incisos:
                    caput_inc_groups.setdefault(inc_o.desig, []).append(inc_o)
                for inc_d, incs in caput_inc_groups.items():
                    if len(incs) >= 2:
                        if all(
                            not i.revogado and not i.has_ocr_noise and not i.has_truncation and i.span is not None
                            for i in incs
                        ):
                            i1, i2 = incs[0], incs[1]
                            if i1.span.inicio < i2.span.inicio and i1.span.linha_inicio < i2.span.linha_inicio:
                                scopes[(art_d, 0, inc_d, 0)] = (occ.span.inicio, i2.span.fim, i1.span, i2.span)
                        continue
                    inc_o = incs[0]
                    if (
                        inc_o.revogado
                        or inc_o.has_ocr_noise
                        or inc_o.has_truncation
                        or inc_o.has_unparsed_alinea
                        or inc_o.span is None
                    ):
                        continue
                    ali_groups: dict[int, list] = {}
                    for ali_o in inc_o.alineas:
                        ali_groups.setdefault(ali_o.desig, []).append(ali_o)
                    for ali_d, alis in ali_groups.items():
                        if len(alis) >= 2 and all(not a.revogado and a.span is not None for a in alis):
                            a1, a2 = alis[0], alis[1]
                            if a1.span.inicio < a2.span.inicio and a1.span.linha_inicio < a2.span.linha_inicio:
                                scopes[(art_d, 0, inc_d, ali_d)] = (occ.span.inicio, a2.span.fim, a1.span, a2.span)
            # Paragraphs, their incisos, and their alíneas (paragrafo != 0)
            if not occ.has_unparsed_paragrafo:
                par_groups: dict[int, list] = {}
                for par_o in occ.paragrafos:
                    par_groups.setdefault(par_o.desig, []).append(par_o)
                for par_d, pars in par_groups.items():
                    if len(pars) >= 2:
                        if all(
                            not p.revogado and not p.has_ocr_noise and not p.has_truncation and p.span is not None
                            for p in pars
                        ):
                            p1, p2 = pars[0], pars[1]
                            if p1.span.inicio < p2.span.inicio and p1.span.linha_inicio < p2.span.linha_inicio:
                                scopes[(art_d, par_d, 0, 0)] = (occ.span.inicio, p2.span.fim, p1.span, p2.span)
                        continue
                    par_o = pars[0]
                    if (
                        par_o.revogado
                        or par_o.has_ocr_noise
                        or par_o.has_truncation
                        or par_o.has_unparsed_inciso
                        or par_o.span is None
                    ):
                        continue
                    inc_groups: dict[int, list] = {}
                    for inc_o in par_o.incisos:
                        inc_groups.setdefault(inc_o.desig, []).append(inc_o)
                    for inc_d, incs in inc_groups.items():
                        if len(incs) >= 2:
                            if all(
                                not i.revogado and not i.has_ocr_noise and not i.has_truncation and i.span is not None
                                for i in incs
                            ):
                                i1, i2 = incs[0], incs[1]
                                if i1.span.inicio < i2.span.inicio and i1.span.linha_inicio < i2.span.linha_inicio:
                                    scopes[(art_d, par_d, inc_d, 0)] = (occ.span.inicio, i2.span.fim, i1.span, i2.span)
                            continue
                        inc_o = incs[0]
                        if (
                            inc_o.revogado
                            or inc_o.has_ocr_noise
                            or inc_o.has_truncation
                            or inc_o.has_unparsed_alinea
                            or inc_o.span is None
                        ):
                            continue
                        ali_groups = {}
                        for ali_o in inc_o.alineas:
                            ali_groups.setdefault(ali_o.desig, []).append(ali_o)
                        for ali_d, alis in ali_groups.items():
                            if len(alis) >= 2 and all(not a.revogado and a.span is not None for a in alis):
                                a1, a2 = alis[0], alis[1]
                                if a1.span.inicio < a2.span.inicio and a1.span.linha_inicio < a2.span.linha_inicio:
                                    scopes[(art_d, par_d, inc_d, ali_d)] = (
                                        occ.span.inicio,
                                        a2.span.fim,
                                        a1.span,
                                        a2.span,
                                    )
        if scopes:
            target_dup_index[t_meta.source_id] = scopes

    seen_rem_dup: set[tuple[int, int, int, int, int, int]] = set()
    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if (
            parsed is None
            or not parsed.remissoes_dispositivo
            or parsed.has_consolidated_history
            or parsed.has_duplicate_scan
            or parsed.has_ocr_noise
            or parsed.has_truncation
            or parsed.self_revogada
            or meta.urn in revogada_norma
        ):
            continue
        label_origem = f"{meta.tipo_sigla} {meta.numero}/{meta.ano}"
        meta_date_int = _valid_iso_date_int(meta.data)
        for rem in parsed.remissoes_dispositivo:
            if rem.span is None:
                continue
            dec_cit = decode_device_citation_strict(rem.span.trecho_exato)
            if (
                dec_cit is None
                or dec_cit["modo"] != rem.modo
                or dec_cit["artigo"] != rem.artigo
                or dec_cit["paragrafo"] != rem.paragrafo
                or dec_cit["inciso"] != rem.inciso
                or dec_cit["alinea"] != rem.alinea
            ):
                continue

            if rem.modo == "interna_explicita":
                target = meta
                ctx_mode = "interna_explicita"
            else:
                key_matches = by_key_all.get(_norm_key(rem.target_tipo, rem.target_numero, rem.target_ano))
                if not key_matches or len(key_matches) != 1:
                    continue
                target = key_matches[0]
                if not (_catalog_meta_verifiable(meta) and _catalog_meta_verifiable(target)):
                    continue
                if not _decoded_key_matches_meta(dec_cit, target):
                    continue
                if target.urn == meta.urn:
                    if target.source_id != meta.source_id:
                        continue
                    ctx_mode = "interna_nomeada"
                else:
                    target_date_int = _valid_iso_date_int(target.data)
                    if meta_date_int is None or target_date_int is None or target_date_int > meta_date_int:
                        continue
                    ctx_mode = "externa"

            path_key = (rem.artigo, rem.paragrafo, rem.inciso, rem.alinea)
            dedup_key = (meta.source_id, target.source_id, *path_key)
            if dedup_key in seen_rem_dup:
                continue

            t_scopes = target_dup_index.get(target.source_id)
            if not t_scopes or path_key not in t_scopes:
                continue
            target_parsed = parsed_by_urn.get(target.urn)
            if target_parsed is None:
                continue

            slice_start, slice_end, span1, span2 = t_scopes[path_key]
            slice_sp = target_parsed.slice_span(slice_start, slice_end)
            if slice_sp is None:
                continue
            pos1 = span1.linha_inicio - slice_sp.linha_inicio
            pos2 = span2.linha_inicio - slice_sp.linha_inicio
            caminho_dict = {
                "artigo": rem.artigo,
                "paragrafo": rem.paragrafo,
                "inciso": rem.inciso,
                "alinea": rem.alinea,
            }
            if not verify_remissao_dispositivo_duplicado_alvo_strict(
                slice_sp.trecho_exato, caminho_dict, pos1, pos2
            ):
                continue

            seen_rem_dup.add(dedup_key)
            label_alvo = f"{target.tipo_sigla} {target.numero}/{target.ano}"
            caminho_fmt = format_caminho_dispositivo(rem.artigo, rem.paragrafo, rem.inciso, rem.alinea)
            linha1 = span1.linha_inicio
            linha2 = span2.linha_inicio
            evidencias = [
                text_span_evidence(meta, parsed, rem.span, "remissao_origem"),
                text_span_evidence(target, target_parsed, slice_sp, "recorte_estrutural"),
                text_span_evidence(target, target_parsed, span1, "alvo_ocorrencia_1"),
                text_span_evidence(target, target_parsed, span2, "alvo_ocorrencia_2"),
            ]
            if ctx_mode in ("interna_nomeada", "externa"):
                evidencias.extend(catalog_record_evidence(meta, "cat_origem"))
                evidencias.extend(catalog_record_evidence(target, "cat_alvo"))

            achados.append(
                Achado(
                    prefixo="rem_dup",
                    categoria="remissao_dispositivo_duplicado",
                    grau="provavel",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=target.urn,
                    norma_alvo=label_alvo,
                    url_alvo=target.url_norma,
                    artigo=rem.artigo,
                    paragrafo=rem.paragrafo,
                    detalhe=(
                        f"Remissão ambígua a {caminho_fmt} em {label_alvo}: "
                        f"duas ocorrências no mesmo escopo (linhas {linha1} e {linha2})."
                    ),
                    trecho=rem.snippet,
                    payload={
                        "modo": ctx_mode,
                        "caminho": caminho_dict,
                        "pos1": pos1,
                        "pos2": pos2,
                        "linha1": linha1,
                        "linha2": linha2,
                        "source_id_origem": meta.source_id,
                        "source_id_alvo": target.source_id,
                    },
                    evidencias=evidencias,
                    extracao="verificada_no_kernel",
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
                        prefixo="quorum",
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
                ev_faixa = text_span_evidence(meta, parsed, fr_span, "faixa_multa")
                fine_verified = fr.unit in ("BRL", "UFM", "VR") and is_supported_fine_range_strict(
                    ev_faixa.trecho_exato
                )
                achados.append(
                    Achado(
                        prefixo="multa_inv",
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
                    achados.append(
                        Achado(
                            prefixo="multa_inc",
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

    achados.extend(
        _analyze_despesa_pessoal_periodo_eleitoral_lrf(
            catalog,
            parsed_by_urn,
        )
    )

    by_cat: dict[str, int] = {}
    by_extracao: dict[str, int] = {}
    occurrences: dict[str, int] = {}
    for a in achados:
        occurrence = occurrences.get(a.id, 0) + 1
        occurrences[a.id] = occurrence
        if occurrence > 1:
            a.id = f"{a.id}_{occurrence}"
            a.teorema = f"{a.teorema}_{occurrence}"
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
