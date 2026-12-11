"""Offline deterministic extracted-text quality index (0-100) for municipal laws.

Operates on an NFC copy without mutating source text or character offsets.
"""

from __future__ import annotations

import re
import unicodedata

from scripts.extract_text import (
    RE_BAD_ART_HEAD,
    RE_BASE_ART,
    _is_noisy_ocr_line,
    is_placeholder_text,
)

SCORE_VERSION = 1
BAND_HIGH_MIN = 90
BAND_MEDIUM_MIN = 75

QUALITY_REASON_META: dict[str, str] = {
    "sem_texto": "Texto integral não extraído para esta norma.",
    "placeholder": "O arquivo do SAPL contém apenas aviso de migração ou ementa, sem o texto da norma.",
    "short_text": "Texto extraído muito curto; pode estar incompleto ou truncado.",
    "mixed_case": "Palavras com alternância irregular de maiúsculas e minúsculas, sinal típico de erro de OCR.",
    "digit_confusable": "Mistura de letras e algarismos em datas, valores ou palavras (como I/1, O/0 ou T/7).",
    "broken_glyphs": "Caracteres corrompidos ou símbolos estranhos no meio do texto (como ?, |, ¢ ou =).",
    "noisy_lines": "Linhas com excesso de símbolos ou fragmentos curtos sem palavras reconhecíveis.",
    "malformed_article_label": "Rótulos de artigo malformados (por exemplo, letra no lugar do número do artigo).",
    "low_pt_anchors": "Baixa proporção de termos usuais do português jurídico, indicando possível texto corrompido.",
}

_RE_WORD = re.compile(r"[A-Za-zÀ-ÿ0-9]+")
_RE_ALPHA_WORD = re.compile(r"[A-Za-zÀ-ÿ]+")
_RE_SUBWORD_SPLIT = re.compile(r"[^A-Za-zÀ-ÿ]+")
_RE_SURNAME_PREFIX = re.compile(r"^(?:Mc|Mac)[A-ZÀ-Ý][a-zà-ÿ]+$")

_RE_BROKEN_GLYPHS = re.compile(
    r"\ufffd"
    r"|¢"
    r"|(?<=[A-Za-zÀ-ÿ])\?(?=[A-Za-zÀ-ÿ])"
    r"|(?<=[A-Za-zÀ-ÿ])\||\|(?=[A-Za-zÀ-ÿ])"
    r"|(?<=[A-Za-zÀ-ÿº°])\s+=\s+(?=[A-Za-zÀ-ÿ])"
    r"|(?<=[A-Za-zÀ-ÿ])=(?=[A-Za-zÀ-ÿ])"
    r"|(?<=[A-Za-zÀ-ÿ])[¤¬¦]"
    r"|[¤¬¦](?=[A-Za-zÀ-ÿ])"
)

_RE_CONFUSABLE_YEAR = re.compile(r"(?<![A-Za-zÀ-ÿ0-9\-/])([0-9IlLoOStTBgG]{4})(?![A-Za-zÀ-ÿ0-9])")
_RE_CONFUSABLE_DATE_DAY = re.compile(
    r"\b(?:[IlLoO]\d|\d[IlLoO])\s+de\s+"
    r"(?:janeiro|fevereiro|mar[çc]o|abril|maio|junho|julho|ag[ôo]sto|setembro|outubro|novembro|dezembro)\b",
    re.IGNORECASE,
)
_RE_CURRENCY_VALUE = re.compile(
    r"(?:R\$|Cr\$|Cz\$|NCz\$)\s*([0-9IlLoOStTB]+(?:[.,:;][0-9IlLoOStTB]+)*)(?![A-Za-zÀ-ÿ])"
)
_RE_CONFUSABLE_ART = re.compile(
    r"(?m)^\s*Art(?:igo)?\.?\s+"
    r"(?:[IlLoO]\s*[º°]|(?=[0-9IlLoO]{2,})[0-9]*[IlLoO][0-9IlLoO]*\s*[º°.,\-\s])"
)
_RE_INTERNAL_DIGIT_WORD = re.compile(r"\b[A-Za-zÀ-ÿ]+[013568][A-Za-zÀ-ÿ]{2,}\b")
_RE_MISSPELLED_ART = re.compile(r"(?m)^\s*(?:4rt|Ar1|Arl|Ant)[\.,]?\s*\d")
_RE_TABLE_TOKEN = re.compile(
    r"^(?:R\$|Cr\$|Cz\$|NCz\$|\d[\d.,:/%-]*|[IVXLCDM]+\.?|[-–—]+|[A-Z]{1,3}\d{1,3})$"
)

_YEAR_TRANS = str.maketrans("IlLoOStTBgG", "11100577899")

_EXEMPT_MIXED_CASE = frozenset(
    {
        "kWh",
        "kVA",
        "MWh",
        "mWh",
        "GWh",
        "mL",
        "dB",
        "pH",
        "eSocial",
        "ProCon",
        "ProUni",
        "PreviMCR",
        "WhatsApp",
        "YouTube",
        "iPhone",
        "iPad",
        "AutoCAD",
        "MySQL",
        "PostgreSQL",
        "JavaScript",
        "TypeScript",
        "GeoJSON",
        "DataPrev",
        "GovBr",
        "InfoSec",
        "SisVan",
        "SisFies",
        "SiS",
        "Saae",
        "Ltda",
        "Cia",
    }
)

_PT_ANCHORS = frozenset(
    {
        "de",
        "da",
        "do",
        "das",
        "dos",
        "que",
        "em",
        "para",
        "com",
        "por",
        "no",
        "na",
        "nos",
        "nas",
        "ao",
        "aos",
        "se",
        "os",
        "as",
        "um",
        "uma",
        "ou",
        "nao",
        "sao",
        "como",
        "pelo",
        "pela",
        "sobre",
        "entre",
        "ate",
        "sua",
        "seu",
        "seus",
        "suas",
        "este",
        "esta",
        "art",
        "artigo",
        "paragrafo",
        "inciso",
        "lei",
        "decreto",
        "municipal",
        "municipio",
        "prefeito",
        "camara",
        "publicacao",
        "vigor",
        "data",
        "disposicoes",
        "contrario",
        "fica",
        "sera",
        "poder",
        "executivo",
        "legislativo",
        "estado",
        "parana",
        "marechal",
        "candido",
        "rondon",
        "exercicio",
        "credito",
        "valor",
        "despesas",
        "servicos",
        "publico",
        "publica",
        "conforme",
        "termos",
        "dispoe",
        "altera",
        "autoriza",
        "revoga",
        "institui",
        "aprova",
    }
)


def _strip_accents_lower(word: str) -> str:
    decomposed = unicodedata.normalize("NFKD", word.lower())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def _is_mixed_case_ocr_word(word: str) -> bool:
    if len(word) < 3:
        return False
    if word.islower() or word.isupper():
        return False
    if word[0].isupper() and word[1:].islower():
        return False
    if word[:-1].isupper() and word[-1] == "s":
        return False
    if word in _EXEMPT_MIXED_CASE or _RE_SURNAME_PREFIX.match(word):
        return False
    return True


def _count_mixed_case_words(text: str) -> int:
    count = 0
    for token in _RE_SUBWORD_SPLIT.split(text):
        if _is_mixed_case_ocr_word(token):
            count += 1
    return count


def _count_digit_confusables(text: str) -> int:
    hits = 0
    for m in _RE_CONFUSABLE_YEAR.finditer(text):
        tok = m.group(1)
        has_digit = any(c.isdigit() for c in tok)
        has_alpha = any(c.isalpha() for c in tok)
        if not (has_digit and has_alpha):
            continue
        mapped = tok.translate(_YEAR_TRANS)
        if mapped.isdigit() and 1900 <= int(mapped) <= 2099:
            hits += 1

    hits += len(_RE_CONFUSABLE_DATE_DAY.findall(text))

    for m in _RE_CURRENCY_VALUE.finditer(text):
        val = m.group(1)
        if re.search(r"\d[:;]\d", val):
            hits += 1
        elif any(c.isdigit() for c in val) and re.search(r"[IlLoOStTB]", val):
            hits += 1

    hits += len(_RE_CONFUSABLE_ART.findall(text))
    hits += len(_RE_INTERNAL_DIGIT_WORD.findall(text))
    return hits


def _is_tabular_numeric_line(line: str) -> bool:
    tokens = line.strip().split()
    if len(tokens) < 2:
        return False
    numeric_like = sum(1 for tok in tokens if _RE_TABLE_TOKEN.match(tok))
    return numeric_like / len(tokens) >= 0.75


def _count_noisy_lines(lines: list[str]) -> int:
    count = 0
    for line in lines:
        if _is_tabular_numeric_line(line):
            continue
        if _is_noisy_ocr_line(line):
            count += 1
    return count


def _count_malformed_article_labels(text: str) -> tuple[int, int]:
    malformed = len(RE_BAD_ART_HEAD.findall(text)) + len(_RE_MISSPELLED_ART.findall(text))
    valid = len(RE_BASE_ART.findall(text))
    return malformed, valid + malformed


def score_text_quality(text: str | None) -> dict:
    """Compute a deterministic 0-100 quality index on an NFC copy of extracted text."""
    if not text or not text.strip():
        return {
            "score_version": SCORE_VERSION,
            "score": None,
            "band": None,
            "status": "sem_texto",
            "reasons": ["sem_texto"],
        }

    nfc = unicodedata.normalize("NFC", text)
    stripped = nfc.strip()
    if is_placeholder_text(stripped):
        return {
            "score_version": SCORE_VERSION,
            "score": None,
            "band": None,
            "status": "sem_texto",
            "reasons": ["placeholder"],
        }

    words = _RE_WORD.findall(nfc)
    word_count = len(words)
    alpha_words = _RE_ALPHA_WORD.findall(nfc)
    alpha_count = len(alpha_words)
    lines = [line for line in nfc.splitlines() if line.strip()]
    line_count = len(lines)

    penalties: list[tuple[float, str]] = []
    total_penalty = 0.0

    mixed_case = _count_mixed_case_words(nfc)
    mixed_penalty = min(25.0, 300.0 * mixed_case / max(word_count, 40))
    total_penalty += mixed_penalty
    if mixed_case >= 2 or mixed_penalty >= 3.0:
        penalties.append((mixed_penalty, "mixed_case"))

    broken_glyphs = len(_RE_BROKEN_GLYPHS.findall(nfc))
    glyph_penalty = min(25.0, 500.0 * broken_glyphs / max(word_count, 40))
    total_penalty += glyph_penalty
    if broken_glyphs >= 2 or (broken_glyphs >= 1 and glyph_penalty >= 2.0):
        penalties.append((glyph_penalty, "broken_glyphs"))

    noisy_lines = _count_noisy_lines(lines)
    noisy_penalty = min(15.0, 80.0 * noisy_lines / max(line_count, 8))
    total_penalty += noisy_penalty
    if noisy_lines >= 2 and noisy_penalty >= 4.0:
        penalties.append((noisy_penalty, "noisy_lines"))

    malformed_arts, candidate_arts = _count_malformed_article_labels(nfc)
    art_penalty = (
        min(12.0, 12.0 * malformed_arts / max(candidate_arts, 2))
        if malformed_arts > 0
        else 0.0
    )
    total_penalty += art_penalty
    if malformed_arts >= 1:
        penalties.append((art_penalty, "malformed_article_label"))

    if alpha_count >= 80:
        anchor_hits = sum(1 for w in alpha_words if _strip_accents_lower(w) in _PT_ANCHORS)
        anchor_share = anchor_hits / alpha_count
        anchor_penalty = min(8.0, 80.0 * max(0.0, 0.15 - anchor_share))
        total_penalty += anchor_penalty
        if anchor_penalty >= 2.0:
            penalties.append((anchor_penalty, "low_pt_anchors"))

    digit_confusables = _count_digit_confusables(nfc)
    digit_penalty = 18.0 if digit_confusables >= 1 else 0.0
    total_penalty += digit_penalty
    if digit_confusables >= 1:
        penalties.append((digit_penalty, "digit_confusable"))

    score = max(0, min(100, 100 - round(total_penalty)))
    is_short = len(stripped) < 40 or word_count < 8
    if is_short:
        score = min(score, 85)
        penalties.append((1.0, "short_text"))

    penalties.sort(key=lambda item: (-item[0], item[1]))
    reasons = [code for _, code in penalties]

    if score >= BAND_HIGH_MIN:
        band = "alta"
    elif score >= BAND_MEDIUM_MIN:
        band = "media"
    else:
        band = "baixa"

    return {
        "score_version": SCORE_VERSION,
        "score": score,
        "band": band,
        "status": "ok",
        "reasons": reasons,
    }


def compact_quality(result: dict) -> dict:
    """Serialize a score_text_quality() result into the compact laws.json object."""
    return {
        "v": result["score_version"],
        "s": result["score"],
        "b": result["band"],
        "r": list(result["reasons"]),
    }
