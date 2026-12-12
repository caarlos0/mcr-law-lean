"""Shared text normalization, token-sequence, and Gregorian/ISO date helpers."""

from __future__ import annotations

import unicodedata
from collections.abc import Sequence
from datetime import date

_LATIN1_FOLD_LOWER = str.maketrans(
    {
        i: "".join(
            ch
            for ch in unicodedata.normalize("NFD", chr(i).lower())
            if unicodedata.category(ch) != "Mn"
        )
        for i in range(256)
    }
)


def normalize_ascii(text: str) -> str:
    """NFKD-fold text to lowercase ASCII, dropping non-ASCII characters."""
    return (
        unicodedata.normalize("NFKD", text)
        .encode("ascii", "ignore")
        .decode("ascii")
        .lower()
    )


def fold_latin1_lower(text: str) -> str:
    """One-to-one Latin-1 lowercase/accent fold matching Lean's ``minusculaSemAcento``."""
    return text.translate(_LATIN1_FOLD_LOWER)


def fold_accents_lower(text: str) -> str:
    """Lowercase text and strip combining accent marks without dropping symbols."""
    if not text or max(text) <= "\xff":
        return text.translate(_LATIN1_FOLD_LOWER)
    decomposed = unicodedata.normalize("NFD", text.lower())
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def has_token_seq(tokens: Sequence[str], pattern: Sequence[str]) -> bool:
    """Return True if ``pattern`` occurs as a contiguous slice of ``tokens``."""
    n = len(pattern)
    if n == 0 or n > len(tokens):
        return False
    pat = list(pattern)
    toks = tokens if isinstance(tokens, list) else list(tokens)
    for idx in range(len(toks) - n + 1):
        if toks[idx : idx + n] == pat:
            return True
    return False


def is_valid_ymd(year: int, month: int, day: int) -> bool:
    """Return True if ``(year, month, day)`` is a valid Gregorian calendar date."""
    if not (1 <= year <= 9999 and 1 <= month <= 12):
        return False
    try:
        date(year, month, day)
        return True
    except ValueError:
        return False


def valid_iso_date_int(iso: str | None) -> int | None:
    """Parse a strict ``YYYY-MM-DD`` Gregorian date into ``YYYYMMDD``, or None."""
    if not iso or len(iso) != 10 or iso[4] != "-" or iso[7] != "-":
        return None
    y_s, m_s, d_s = iso[0:4], iso[5:7], iso[8:10]
    if not (y_s.isdigit() and m_s.isdigit() and d_s.isdigit()):
        return None
    y, m, d = int(y_s), int(m_s), int(d_s)
    if not is_valid_ymd(y, m, d):
        return None
    return y * 10000 + m * 100 + d
