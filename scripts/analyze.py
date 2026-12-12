"""Cross-reference resolver and formal fault detector."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections.abc import Callable, Collection
from dataclasses import InitVar, asdict, dataclass, field
from dataclasses import fields as dataclass_fields
from datetime import date
from pathlib import Path
from typing import Literal

from scripts.desig import (
    ROMAN_CHARS,
    decode_alinea,
    decode_artigo,
    decode_inciso,
    decode_paragrafo,
    encode_alinea,
    encode_artigo,
    encode_inciso,
    encode_paragrafo,
    roman_to_int,
)
from scripts.legislaturas import compute_legislature_aggregates
from scripts.parse_norma import (
    ParsedNorma,
    TextSpan,
)
from scripts.parse_norma import (
    decode_delegation_clause_strict as decode_delegation_clause_strict,
)
from scripts.parse_norma import (
    decode_sm_multiplier_bps_strict as decode_sm_multiplier_bps_strict,
)
from scripts.parse_norma import (
    is_sm_indexation_clause_strict as is_sm_indexation_clause_strict,
)
from scripts.quorum import (
    QuorumConfig,
    write_quorum_report,
)
from scripts.sources.sapl import NormaMeta
from scripts.text_utils import (
    fold_accents_lower,
    fold_latin1_lower,
    is_valid_ymd,
    normalize_ascii,
)
from scripts.text_utils import has_token_seq as _has_token_seq
from scripts.text_utils import valid_iso_date_int as _valid_iso_date_int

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

_PT_LOWER_MAP = str.maketrans(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZÇ", "abcdefghijklmnopqrstuvwxyzç"
)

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
    return re.compile(
        pattern.replace(r"\s", _LEAN_WS).replace(r"\d", "[0-9]"), re.IGNORECASE
    )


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
        mes = STRICT_MONTHS_PT.get(normalize_ascii(w_mes))
        if mes is None:
            return None
        dia, ano = int(w_dia), int(w_ano)
        if not (1800 <= ano <= 2999 and is_valid_ymd(ano, mes, dia)):
            return None
        return ano, ano * 10000 + mes * 100 + dia
    return None


def decode_citation_strict(quote: str) -> dict | None:
    """Decode a cross-reference quote matching `BrLaw.Evidencia.decodificarCitacao`."""
    m = _STRICT_CITACAO_RE.match(quote)
    if not m:
        return None
    if (m.group("par1") or m.group("par1_u")) and (
        m.group("par2") or m.group("par2_u")
    ):
        return None
    num = _parse_positive_norm_num(m.group("num"))
    if num is None:
        return None
    yd = _decode_norm_year_and_date(
        m.group("y_slash"), m.group("w_dia"), m.group("w_mes"), m.group("w_ano")
    )
    if yd is None:
        return None
    ano, data_escrita = yd
    tipo = "LC" if "complementar" in normalize_ascii(m.group("tipo")) else "LO"
    art = 0
    if m.group("art"):
        art_n = int(m.group("art"))
        if art_n <= 0:
            return None
        art = encode_artigo(
            art_n, m.group("art_suf").upper() if m.group("art_suf") else None
        )
    par = 0
    if m.group("par1_u") or m.group("par2_u"):
        par = encode_paragrafo(unico=True)
    elif m.group("par1"):
        par_n = int(m.group("par1"))
        if par_n <= 0:
            return None
        par = encode_paragrafo(
            par_n, m.group("par1_suf").upper() if m.group("par1_suf") else None
        )
    elif m.group("par2"):
        par_n = int(m.group("par2"))
        if par_n <= 0:
            return None
        par = encode_paragrafo(
            par_n, m.group("par2_suf").upper() if m.group("par2_suf") else None
        )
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
    if alinea != 0 and (
        inciso == 0 or alinea < 100 or (alinea // 100) > 26 or (alinea % 100) > 26
    ):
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
    art = encode_artigo(
        art_n, m.group("art_suf").upper() if m.group("art_suf") else None
    )

    par = 0
    if m.group("par1_u") or m.group("par2_u"):
        par = encode_paragrafo(unico=True)
    elif m.group("par1"):
        par_n = int(m.group("par1"))
        if par_n <= 0:
            return None
        par = encode_paragrafo(
            par_n, m.group("par1_suf").upper() if m.group("par1_suf") else None
        )
    elif m.group("par2"):
        par_n = int(m.group("par2"))
        if par_n <= 0:
            return None
        par = encode_paragrafo(
            par_n, m.group("par2_suf").upper() if m.group("par2_suf") else None
        )

    inc = 0
    if inc_raw:
        inc_val = encode_inciso(
            inc_raw.upper(), m.group("inc_suf").upper() if m.group("inc_suf") else None
        )
        if inc_val is None:
            return None
        inc = inc_val

    ali = 0
    if ali_raw:
        ali_val = encode_alinea(
            ali_raw.lower(), m.group("ali_suf").upper() if m.group("ali_suf") else None
        )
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
    yd = _decode_norm_year_and_date(
        m.group("y_slash"), m.group("w_dia"), m.group("w_mes"), m.group("w_ano")
    )
    if yd is None:
        return None
    ano, data_escrita = yd
    tipo = "LC" if "complementar" in normalize_ascii(m.group("tipo")) else "LO"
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
        yd = _decode_norm_year_and_date(
            m.group("y_slash"), m.group("w_dia"), m.group("w_mes"), m.group("w_ano")
        )
        art_n = int(m.group("art"))
        if num is None or yd is None or art_n <= 0:
            return None
        ano, data_escrita = yd
        tipo = "LC" if "complementar" in normalize_ascii(m.group("tipo")) else "LO"
        art = encode_artigo(
            art_n, m.group("art_suf").upper() if m.group("art_suf") else None
        )
        return {
            "tipo": tipo,
            "numero": num,
            "ano": ano,
            "artigo": art,
            "data_escrita": data_escrita,
        }
    m = _STRICT_REVOGA_NORMA_RE.match(quote)
    if m:
        num = _parse_positive_norm_num(m.group("num"))
        yd = _decode_norm_year_and_date(
            m.group("y_slash"), m.group("w_dia"), m.group("w_mes"), m.group("w_ano")
        )
        if num is None or yd is None:
            return None
        ano, data_escrita = yd
        tipo = "LC" if "complementar" in normalize_ascii(m.group("tipo")) else "LO"
        return {
            "tipo": tipo,
            "numero": num,
            "ano": ano,
            "artigo": 0,
            "data_escrita": data_escrita,
        }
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


def _is_latin_letter(c: str) -> bool:
    n = ord(c)
    return (
        (65 <= n <= 90)
        or (97 <= n <= 122)
        or (0xC0 <= n <= 0xD6)
        or (0xD8 <= n <= 0xF6)
        or (0xF8 <= n <= 0xFF)
    )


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
    if not (
        1 <= len(w1_raw) <= MAX_REPEATED_WORD_LEN
        and 1 <= len(w2_raw) <= MAX_REPEATED_WORD_LEN
    ):
        return None
    if not (
        all(_is_latin_letter(c) for c in w1_raw)
        and all(_is_latin_letter(c) for c in w2_raw)
    ):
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


def _leading_word_no_accent(s: str, i: int) -> str:
    out: list[str] = []
    n = len(s)
    while i < n and _is_latin_letter(s[i]):
        out.append(fold_latin1_lower(s[i]))
        i += 1
    return "".join(out)


def _parse_coupled_suffix(s: str, i: int) -> tuple[int, int] | None:
    if i >= len(s) or s[i] not in ("-", "\u2013", "\u2014"):
        return (0, i)
    if i + 1 < len(s) and "A" <= s[i + 1] <= "Z":
        if i + 2 >= len(s) or not _is_alnum_latin(s[i + 2]):
            return (ord(s[i + 1]) - ord("A") + 1, i + 2)
        return None
    if i + 1 < len(s) and (
        _is_alnum_latin(s[i + 1]) or s[i + 1] in ("-", "\u2013", "\u2014")
    ):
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
    folded = fold_latin1_lower(trimmed)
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


def _decode_inciso_heading_strict(line: str) -> int | None:
    trimmed = line[_skip_hspace(line, 0) :]
    i = 0
    while i < len(trimmed) and trimmed[i] in ROMAN_CHARS:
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
    if i + 1 < len(trimmed) and not (
        _is_hspace(trimmed[i + 1]) or trimmed[i + 1] == "\r"
    ):
        return None
    if delim == ")" and len(rom) == 1 and suf == 0:
        return None
    val = roman_to_int(rom, strict=True)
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
    if i + 1 < len(trimmed) and not (
        _is_hspace(trimmed[i + 1]) or trimmed[i + 1] == "\r"
    ):
        return None
    return (ord(trimmed[0]) - ord("a") + 1) * 100 + suf


def _has_isolated_word_no_accent(line: str, target: str) -> bool:
    folded = fold_latin1_lower(line)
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
    if _has_isolated_word_no_accent(line, "omissis") or _has_isolated_word_no_accent(
        line, "ilegivel"
    ):
        return True
    return "seguinte redacao:" in fold_latin1_lower(line)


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
            if (
                j == len(rest)
                or rest[j] in (":", "-", "\u2013", "\u2014")
                or ("0" <= rest[j] <= "9")
                or (rest[j] in ROMAN_CHARS)
            ):
                return True
    i = 0
    while i < len(trimmed) and (_is_hspace(trimmed[i]) or trimmed[i] in "'\".,;:|-`"):
        i += 1
    sig = fold_latin1_lower(trimmed[i:])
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
        chars.append(fold_latin1_lower(trimmed[i]))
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
    if (
        len(trimmed) >= 4
        and "a" <= trimmed[0] <= "z"
        and trimmed[1] == "-"
        and trimmed[3] == ")"
    ):
        if len(trimmed) == 4 or _is_hspace(trimmed[4]) or trimmed[4] == "\r":
            return True
    i = 0
    while i < len(trimmed) and trimmed[i] in "IVXLCDMivxlcdm":
        i += 1
    if 1 <= i <= 15:
        rom = trimmed[:i]
        if rom not in ("Vi", "Li", "Ci", "Di", "Mi", "vi", "li", "ci", "di", "mi"):
            j = i
            if (
                j + 1 < len(trimmed)
                and trimmed[j] == "-"
                and _is_alnum_latin(trimmed[j + 1])
            ):
                j += 2
            j = _skip_hspace(trimmed, j)
            if j < len(trimmed) and trimmed[j] in ("-", "\u2013", "\u2014", ".", ")"):
                delim = trimmed[j]
                if (
                    j + 1 == len(trimmed)
                    or _is_hspace(trimmed[j + 1])
                    or trimmed[j + 1] == "\r"
                ):
                    all_upper = all(c in ROMAN_CHARS for c in rom)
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
) -> (
    tuple[
        list[
            tuple[
                tuple[list[str], int, int, bool, bool, bool],
                list[tuple[tuple[str, str | None, int, bool], bool]],
            ]
        ],
        tuple[tuple[str, str | None, int, bool], bool],
    ]
    | None
):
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
            cursor = (
                list(reversed(p)),
                char_count,
                line_count,
                prev_ref_art,
                prev_ref_sub,
                True,
            )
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
                ln = "".join(
                    cur_chars[:-1] if cur_chars and cur_chars[-1] == "\r" else cur_chars
                )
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
        cursor = (
            list(reversed(cur_chars)),
            char_count,
            line_count,
            prev_ref_art,
            prev_ref_sub,
            False,
        )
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
    for a, b in zip(seq, seq[1:], strict=False):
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
                if (
                    kind == "cabecalho"
                    and ltipo == "artigo"
                    and desig == art
                    and not rev
                ):
                    m2 = True
                else:
                    return False
        elif eh_paragrafo:
            if kind == "cabecalho" and ltipo == "artigo":
                return False
            if idx == pos1:
                if (
                    kind == "cabecalho"
                    and ltipo == "paragrafo"
                    and desig == par
                    and not rev
                ):
                    m1 = True
                else:
                    return False
            elif idx == pos2:
                if (
                    kind == "cabecalho"
                    and ltipo == "paragrafo"
                    and desig == par
                    and not rev
                ):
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


def verify_salto_recorte_strict(
    quote: str, tipo: str, anterior: int, posterior: int
) -> bool:
    """Mirror BrLaw.Evidencia.verificarSaltoExtraido."""
    lines = _scan_recorte_strict(quote)
    if lines is None:
        return False
    seq = _extract_same_parent_seq_strict(lines, tipo, tipo == "paragrafo")
    if seq is None:
        return False
    return (anterior, posterior) in _lean_saltos(seq)


def verify_coexistencia_paragrafo_unico_strict(
    quote: str, paragrafos_ativos: list[int]
) -> bool:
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

    def has_conflict(ps: list[int]) -> bool:
        return (1 in ps) and any(p >= 100 for p in ps)

    return (
        has_conflict(ativos)
        and has_conflict(paragrafos_ativos)
        and all(p in ativos for p in paragrafos_ativos)
    )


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
    return re.findall(r"[a-z0-9]+", fold_accents_lower(s))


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
    tokens = tuple(normalize_ascii(tok) for tok in quote.split())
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
    if not is_valid_ymd(ano, mes, dia):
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
    if not is_valid_ymd(ano, mes, dia):
        return False
    return is_municipal_election_year(ano) and (ano * 10000 + 705) <= d <= (
        ano * 10000 + 1231
    )


def violates_lrf_art21(
    data_sancao: int,
    data_eficacia: int,
    valor_anterior: int,
    valor_novo: int,
) -> tuple[bool, bool]:
    """Return `(viola_inciso_ii, viola_incisos_iii_iv)` matching BrLaw.Regras.violaLrfArt21."""
    if data_sancao < 10000101:
        return False, False
    s_ano, s_mes, s_dia = (
        data_sancao // 10000,
        (data_sancao // 100) % 100,
        data_sancao % 100,
    )
    if not is_valid_ymd(s_ano, s_mes, s_dia):
        return False, False
    aumento = valor_novo > valor_anterior
    viola_ii = (
        data_sancao >= LRF_EFFECTIVE_DATE
        and is_last_180_days_mandate(data_sancao)
        and aumento
    )
    viola_iii_iv = False
    if data_eficacia >= 10000101:
        e_ano, e_mes, e_dia = (
            data_eficacia // 10000,
            (data_eficacia // 100) % 100,
            data_eficacia % 100,
        )
        if is_valid_ymd(e_ano, e_mes, e_dia):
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
            if (
                dia is not None
                and mes is not None
                and len(ano_tok) == 4
                and ano_tok.isdigit()
            ):
                ano = int(ano_tok)
                if is_valid_ymd(ano, mes, dia):
                    return (ano, mes, dia)
    return None


def decode_vigencia_tributaria_strict(
    clause: str, pub_date: tuple[int, int, int]
) -> tuple[int, int, int] | None:
    """Match BrLaw.Evidencia.decodificarVigenciaTributaria."""
    if not is_valid_ymd(*pub_date) or has_anterioridade_safeguard_strict(clause):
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
    if any(
        w in toks
        for w in ("efeitos", "eteitos", "retroagindo", "retroativos", "retroativo")
    ):
        return None
    # Pass 2: explicit general commencement date.
    for i in range(len(toks)):
        if toks[i : i + 3] in (
            ["a", "partir", "de"],
            ["a", "contar", "de"],
            ["em", "vigor", "em"],
        ):
            d = _extract_date_after_trigger(toks[i + 3 :])
            if d is not None:
                return d
    if (
        _has_token_seq(toks, ["na", "data", "de", "sua", "publicacao"])
        or _has_token_seq(toks, ["a", "partir", "de", "sua", "publicacao"])
        or _has_token_seq(
            toks, ["a", "partir", "da", "data", "de", "sua", "publicacao"]
        )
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
    [
        "do",
        "imposto",
        "sobre",
        "a",
        "propriedade",
        "predial",
        "e",
        "territorial",
        "urbana",
        "iptu",
    ],
    [
        "do",
        "imposto",
        "sobre",
        "a",
        "propriedade",
        "predial",
        "e",
        "territorial",
        "urbana",
    ],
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
            [
                "imposto",
                "sobre",
                "a",
                "propriedade",
                "predial",
                "e",
                "territorial",
                "urbana",
            ],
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
            or (
                _mentions_iptu_tokens(toks)
                and _has_token_seq(toks, ["base", "de", "calculo"])
            )
        )
    if especie == "iptuAliquota":
        return _mentions_iptu_tokens(toks) and _clause_indicates_rate_burden_tokens(
            toks
        )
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
    if not onera or not is_valid_ymd(*pub_date) or not is_valid_ymd(*eff_date):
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


def _detect_anterioridade_tributaria(
    meta: NormaMeta, parsed: ParsedNorma
) -> dict | None:
    """Detect high-precision CF/88 art. 150, III (a/b/c) tax anteriority/irretroactivity violations."""
    pub_field = "data_publicacao" if meta.data_publicacao else "data"
    pub_str = meta.data_publicacao or meta.data
    pub_int = _valid_iso_date_int(pub_str)
    if pub_int is None or pub_int < 19881005:
        return None
    pub_date = (pub_int // 10000, (pub_int // 100) % 100, pub_int % 100)

    ementa_norm = fold_accents_lower(meta.ementa or "")
    if _RE_TAX_EMENTA_EXCLUDE.search(ementa_norm):
        return None

    raw_text = parsed._source_text or ""
    if not raw_text:
        return None

    cutoff_m = _RE_BODY_CUTOFF.search(raw_text)
    body_end = cutoff_m.start() if cutoff_m else len(raw_text)
    body_text = raw_text[:body_end]
    body_norm = fold_accents_lower(body_text)

    vig_matches = list(_RE_VIGENCIA_CLAUSE.finditer(body_text))
    if not vig_matches:
        return None
    vig_m = vig_matches[-1]
    vig_start, vig_end = vig_m.start(), vig_m.end()
    vig_quote = raw_text[vig_start:vig_end].strip()
    lead_ws = len(raw_text[vig_start:vig_end]) - len(
        raw_text[vig_start:vig_end].lstrip()
    )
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
        re.search(
            r"\b(planta\s+gen[eê]r?i?ca|planta\s+genenca|planta\s+de\s+valores)\b",
            combined_norm,
        )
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
        re.search(
            r"\b(issqn|iss|imposto\s+sobre\s+servicos|servicos\s+de\s+qualquer\s+natureza)\b",
            combined_norm,
        )
    )
    has_itbi = bool(
        re.search(
            r"\b(itbi|transmissao\s+de\s+bens\s+imoveis|inter\s+vivos)\b", combined_norm
        )
    )
    has_cosip = bool(
        re.search(
            r"\b(cosip|cip|iluminacao\s+publica|contribuicao\s+de\s+melhoria)\b",
            combined_norm,
        )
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
    if not (
        has_iptu_base
        or has_iptu_aliquota
        or has_issqn
        or has_itbi
        or has_cosip
        or has_taxa
    ):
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
            txt_norm = fold_accents_lower(txt)
            ctx_norm = fold_accents_lower(
                raw_text[max(0, s0 - 40) : min(body_end, e0 + 120)]
            )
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
        _has_token_seq(toks, id_seq + suf)
        for id_seq in id_variants
        for suf in _SELF_ANNEX_REF_SEQS
    )


def is_complete_closing_strict(quote: str) -> bool:
    """Mirror BrLaw.Evidencia.ehFechoNormaCompleto."""
    toks = _tokens_alfanum_ascii(quote)
    has_vigencia = (
        _has_token_seq(toks, ("entra", "em", "vigor"))
        or _has_token_seq(toks, ("entrara", "em", "vigor"))
        or _has_token_seq(toks, ("vigora", "a", "partir"))
    )
    has_assinatura = (
        _has_token_seq(toks, ("gabinete", "do", "prefeito"))
        or _has_token_seq(toks, ("paco", "municipal"))
        or _has_token_seq(toks, ("sala", "das", "sessoes"))
        or "prefeito" in toks
        or "prefeita" in toks
        or "presidente" in toks
    )
    sem_truncamento = (
        not _has_token_seq(toks, ("segue", "fls"))
        and not _has_token_seq(toks, ("segue", "fis"))
        and not _has_token_seq(toks, ("segue", "fl"))
        and not _has_token_seq(toks, ("download", "anexo"))
    )
    return has_vigencia and has_assinatura and sem_truncamento


_CMD_DIV_GUARD_WORDS = frozenset(
    {
        "arts",
        "artigos",
        "passam",
        "ficam",
        "alteram",
        "acrescentam",
        "dispositivo",
        "dispositivos",
        "capitulo",
        "secao",
        "subsecao",
        "titulo",
        "anexo",
        "quadro",
        "tabela",
        "apos",
        "antes",
        "depois",
        "seguida",
        "subsequente",
        "posterior",
        "anterior",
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
    words = re.findall(r"[a-z]+", fold_accents_lower(resto))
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
        if _RE_CMD_DIV_META_STRICT.search(fold_accents_lower(texto_transcrito)):
            return False
    return True


def decode_catalog_date_field_strict(field_name: str, quote: str) -> int | None:
    """Decode exact canonical JSON date fragment `"field":"YYYY-MM-DD"` matching Lean."""
    prefix = f'"{field_name}":"'
    if (
        len(quote) != len(prefix) + 11
        or not quote.startswith(prefix)
        or not quote.endswith('"')
    ):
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
    if not is_valid_ymd(ano, mes, dia):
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
    if not is_valid_ymd(ano, mes, dia):
        return None
    return ano * 10000 + mes * 100 + dia


_VIGENCIA_EDGE_PUNCT = ".,;:()"
_VIGENCIA_SIGNATURE_ANCHORS = frozenset(
    ("gabinete", "paco", "sala", "prefeitura", "camara", "em")
)
_VIGENCIA_EFFECT_ADJECTIVES = frozenset(
    (
        "financeiro",
        "financeiros",
        "juridico",
        "juridicos",
        "legal",
        "legais",
        "fiscal",
        "fiscais",
        "funcional",
        "funcionais",
        "orcamentario",
        "orcamentarios",
        "pecuniario",
        "pecuniarios",
        "tributario",
        "tributarios",
    )
)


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


def _consume_written_date_prefix_strict(
    tokens: list[str],
) -> tuple[int, list[str]] | None:
    if len(tokens) < 5:
        return None
    cand5 = [
        tokens[0],
        tokens[1],
        tokens[2],
        tokens[3],
        _strip_vigencia_edge_punct(tokens[4]),
    ]
    decoded = decode_written_date_strict(" ".join(cand5))
    if decoded is not None:
        dia, mes, ano = decoded
        if is_valid_ymd(ano, mes, dia):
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
    if not is_valid_ymd(ano, mes, dia):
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
        and _fold_pt_word_strict(_strip_vigencia_edge_punct(raw_toks[2]))
        in ("lei", "lel")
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
    elif (
        len(after_vigor) >= 2
        and p0 == "no"
        and _fold_pt_word_strict(after_vigor[1]) == "dia"
    ):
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
    norm_toks = [
        _fold_pt_word_strict(_strip_vigencia_edge_punct(tok)) for tok in raw_toks
    ]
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


def is_supported_credit_block_strict(
    block_text: str, declarado: int, parcelas: list[int]
) -> bool:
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
    head_int = int(head_vals[0].split(",")[0].replace(".", "")) * 100 + int(
        head_vals[0].split(",")[1]
    )
    if head_int != declarado:
        return False
    last_line = lines[-1]
    if not _RE_CREDIT_TOTAL_STRICT.match(last_line):
        return False
    tot_vals = _RE_CREDIT_BRL_STRICT.findall(last_line)
    if len(tot_vals) != 1 or last_line.count("R$") != 1:
        return False
    tot_int = int(tot_vals[0].split(",")[0].replace(".", "")) * 100 + int(
        tot_vals[0].split(",")[1]
    )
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
            v = int(vals[0].split(",")[0].replace(".", "")) * 100 + int(
                vals[0].split(",")[1]
            )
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
    return json.dumps(
        asdict(meta), ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )


def catalog_field_evidence(
    meta: NormaMeta, field_name: str, papel: str
) -> EvidenciaFonte:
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
        raise ValueError(
            f"Failed to locate field {field_name} in canonical catalog record"
        )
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
        evs.append(
            catalog_field_evidence(meta, "data_publicacao", f"{prefix}_data_publicacao")
        )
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
    matches = [
        rec
        for rec in records
        if isinstance(rec, dict) and rec.get("source_id") == source_id
    ]
    if len(matches) != 1:
        raise KeyError(
            f"Expected 1 record with source_id={source_id} in {catalog_path}, found {len(matches)}"
        )
    raw_record = matches[0]

    record = raw_record
    canonical = json.dumps(
        record, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if digest != ev_dict["sha256"] and set(raw_record.keys()).issubset(
        _NORMA_META_FIELDS
    ):
        try:
            normalized = asdict(NormaMeta(**raw_record))
        except TypeError:
            normalized = None
        if normalized is not None:
            norm_canonical = json.dumps(
                normalized, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            )
            norm_digest = hashlib.sha256(norm_canonical.encode("utf-8")).hexdigest()
            if norm_digest == ev_dict["sha256"]:
                record = normalized
                canonical = norm_canonical
                digest = norm_digest

    if digest != ev_dict["sha256"]:
        raise ValueError(
            f"Catalog SHA-256 mismatch for source_id={source_id}: {digest} != {ev_dict['sha256']}"
        )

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
            raise KeyError(
                f"JSON pointer {pointer!r} not found on source_id={source_id}"
            )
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
    canonical = json.dumps(
        vote_record, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    raw_id = vote_record.get("id")
    if isinstance(raw_id, int) and not isinstance(raw_id, bool) and raw_id > 0:
        locator = f"{votacoes_source}?id={raw_id}"
        source_id = raw_id
    else:
        raw_mid = (
            vote_record["materia"]
            if "materia" in vote_record
            else vote_record.get("materia_id")
        )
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
        raise ValueError(
            f"Expected JSON list or {{'records': [...]}} in {votacoes_path}"
        )

    matches = [
        rec for rec in records if isinstance(rec, dict) and rec.get("id") == vote_id
    ]
    if len(matches) != 1:
        raise KeyError(
            f"Expected 1 vote record with id={vote_id} in {votacoes_path}, found {len(matches)}"
        )
    record = matches[0]

    canonical = json.dumps(
        record, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if digest != ev_dict["sha256"]:
        raise ValueError(
            f"Vote SHA-256 mismatch for id={vote_id}: {digest} != {ev_dict['sha256']}"
        )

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
    canonical = json.dumps(
        raw_cfg, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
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
        canonical = json.dumps(
            cand, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )
        if hashlib.sha256(canonical.encode("utf-8")).hexdigest() == ev_dict["sha256"]:
            matched_canonical = canonical
            matched_dict = cand
            break
    if matched_canonical is None or matched_dict is None:
        raw_canonical = json.dumps(
            raw, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )
        raw_digest = hashlib.sha256(raw_canonical.encode("utf-8")).hexdigest()
        raise ValueError(
            f"Quorum config SHA-256 mismatch: {raw_digest} != {ev_dict['sha256']}"
        )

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
            self.categoria,
            self.urn_origem,
            self.urn_alvo,
            self.artigo,
            self.paragrafo,
            self.payload,
            self.extracao,
            [asdict(ev) for ev in self.evidencias],
        )
        data = json.dumps(
            identity, sort_keys=True, ensure_ascii=False, separators=(",", ":")
        )
        self.id = hashlib.sha256(data.encode()).hexdigest()[:16]
        self.teorema = f"{prefixo}_{self.id}"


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
        if not (1800 <= y <= 9999 and is_valid_ymd(y, m, d)):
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


def _analyze_despesa_pessoal_periodo_eleitoral_lrf(
    catalog: list[NormaMeta],
    parsed_by_urn: dict[str, ParsedNorma],
) -> list[Achado]:
    """Detect electoral-period / post-mandate personnel-expense increases violating LRF art. 21, II–IV."""
    from scripts.analyzers.lrf import analyze_despesa_pessoal_periodo_eleitoral_lrf

    return analyze_despesa_pessoal_periodo_eleitoral_lrf(catalog, parsed_by_urn)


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
    from scripts.analyzers.colisoes import analyze_repeals_and_collisions
    from scripts.analyzers.context import build_corpus_context
    from scripts.analyzers.estrutura import (
        analyze_norma_estrutura,
        analyze_paragrafo_unico_com_numerado,
    )
    from scripts.analyzers.lrf import analyze_despesa_pessoal_periodo_eleitoral_lrf
    from scripts.analyzers.norma_checks import (
        analyze_norma_budget_and_numerals,
        analyze_norma_dates_and_words,
        analyze_norma_substantive,
    )
    from scripts.analyzers.quorum_e_multas import analyze_fine_ranges, analyze_quorum
    from scripts.analyzers.remissoes import (
        analyze_norma_remissoes,
        analyze_remissao_dispositivo_duplicado,
    )

    ctx = build_corpus_context(catalog, parsed_by_urn, as_of_date=as_of_date)
    data_corte = ctx.data_corte
    revogada_norma = ctx.revogada_norma
    by_urn = ctx.by_urn
    achados: list[Achado] = []

    analyze_repeals_and_collisions(ctx, achados)

    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed:
            continue
        label_origem = f"{meta.tipo_sigla} {meta.numero}/{meta.ano}"
        data_sancao_int = _iso_to_int(meta.data)
        data_pub_int = _iso_to_int(meta.data_publicacao)

        analyze_norma_substantive(
            ctx, meta, parsed, label_origem, data_sancao_int, data_pub_int, achados
        )
        analyze_paragrafo_unico_com_numerado(meta, parsed, label_origem, achados)
        analyze_norma_budget_and_numerals(
            meta, parsed, label_origem, data_sancao_int, achados
        )

        citing_repealed = meta.urn in revogada_norma
        analyze_norma_estrutura(
            ctx, meta, parsed, label_origem, data_sancao_int, achados
        )
        analyze_norma_dates_and_words(meta, parsed, label_origem, achados)
        analyze_norma_remissoes(
            ctx, meta, parsed, label_origem, data_sancao_int, citing_repealed, achados
        )

    analyze_remissao_dispositivo_duplicado(ctx, achados)
    quorum_summary = analyze_quorum(
        ctx,
        quorum_config=quorum_config,
        votacoes=votacoes,
        incomplete_materia_ids=incomplete_materia_ids,
        votacoes_source=votacoes_source,
        quorum_config_source=quorum_config_source,
        achados=achados,
    )
    fine_audit = analyze_fine_ranges(ctx, achados)
    achados.extend(
        analyze_despesa_pessoal_periodo_eleitoral_lrf(catalog, parsed_by_urn)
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
        revogadas_map[str(target_meta.source_id)] = (
            ", ".join(dict.fromkeys(labels)) or "Revogada"
        )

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
