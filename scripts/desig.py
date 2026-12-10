"""LC 95/1998 designation encoding matching BrLaw/Model.lean.

- Artigos: numero * 100 + sufixo (0 = none, 1 = -A, 2 = -B, ..., 26 = -Z).
- Paragrafos: 0 = none/caput, 1 = paragrafo unico, numero * 100 + sufixo for § nº.
- Incisos: 0 = none, numero * 100 + sufixo for Roman numerals (I = 100, II-A = 201).
"""

from __future__ import annotations

import re

_ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def suffix_code(letter: str | None) -> int:
    if not letter:
        return 0
    ch = letter.strip().upper()
    if len(ch) == 1 and "A" <= ch <= "Z":
        return ord(ch) - ord("A") + 1
    return 0


def encode_artigo(numero: int, sufixo: str | None = None) -> int:
    return numero * 100 + suffix_code(sufixo)


def decode_artigo(desig: int) -> str:
    num, suf = divmod(desig, 100)
    if suf == 0:
        return f"Art. {num}"
    return f"Art. {num}-{chr(ord('A') + suf - 1)}"


def encode_paragrafo(numero: int | None = None, sufixo: str | None = None, unico: bool = False) -> int:
    if unico:
        return 1
    if numero is None:
        return 0
    return numero * 100 + suffix_code(sufixo)


def decode_paragrafo(desig: int) -> str:
    if desig == 0:
        return ""
    if desig == 1:
        return "parágrafo único"
    num, suf = divmod(desig, 100)
    base = f"§ {num}º" if num <= 9 else f"§ {num}"
    if suf == 0:
        return base
    return f"{base}-{chr(ord('A') + suf - 1)}"


def roman_to_int(roman: str) -> int | None:
    s = roman.strip().upper()
    if not s or not re.fullmatch(r"[IVXLCDM]+", s):
        return None
    total = 0
    prev = 0
    for ch in reversed(s):
        val = _ROMAN_VALUES[ch]
        if val < prev:
            total -= val
        else:
            total += val
        prev = val
    return total if total > 0 else None


def encode_inciso(roman: str, sufixo: str | None = None) -> int | None:
    val = roman_to_int(roman)
    if val is None:
        return None
    return val * 100 + suffix_code(sufixo)
