"""LC 95/1998 designation encoding matching BrLaw/Model.lean.

- Artigos: numero * 100 + sufixo (0 = none, 1 = -A, 2 = -B, ..., 26 = -Z).
- Paragrafos: 0 = none/caput, 1 = paragrafo unico, numero * 100 + sufixo for § nº.
- Incisos: 0 = none, numero * 100 + sufixo for canonical Roman numerals (I = 100, II-A = 201).
- Alineas: 0 = none, letra * 100 + sufixo for a..z (a = 100, b = 200, ..., z = 2600).
"""

from __future__ import annotations

import re

_ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
ROMAN_CHARS = frozenset(_ROMAN_VALUES)
_RE_CANONICAL_ROMAN = re.compile(
    r"^M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})$"
)
_INT_TO_ROMAN = (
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


def encode_paragrafo(
    numero: int | None = None, sufixo: str | None = None, unico: bool = False
) -> int:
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


def is_canonical_roman(roman: str) -> bool:
    s = roman.strip()
    return bool(s) and bool(_RE_CANONICAL_ROMAN.fullmatch(s))


def roman_to_int(roman: str, *, strict: bool = False) -> int | None:
    s = roman if strict else roman.strip().upper()
    if not s or not _RE_CANONICAL_ROMAN.fullmatch(s):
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


def int_to_roman(n: int) -> str:
    if n <= 0:
        return ""
    out: list[str] = []
    rem = n
    for val, sym in _INT_TO_ROMAN:
        while rem >= val:
            out.append(sym)
            rem -= val
    return "".join(out)


def encode_inciso(roman: str, sufixo: str | None = None) -> int | None:
    val = roman_to_int(roman)
    if val is None:
        return None
    return val * 100 + suffix_code(sufixo)


def decode_inciso(desig: int) -> str:
    if desig == 0:
        return ""
    num, suf = divmod(desig, 100)
    base = int_to_roman(num)
    if suf == 0:
        return base
    return f"{base}-{chr(ord('A') + suf - 1)}"


def encode_alinea(letter: str, sufixo: str | None = None) -> int | None:
    ch = letter.strip().lower()
    if len(ch) != 1 or not ("a" <= ch <= "z"):
        return None
    return (ord(ch) - ord("a") + 1) * 100 + suffix_code(sufixo)


def decode_alinea(desig: int) -> str:
    if desig == 0:
        return ""
    num, suf = divmod(desig, 100)
    if not (1 <= num <= 26):
        return ""
    ch = chr(ord("a") + num - 1)
    if suf == 0:
        return f"{ch})"
    return f"{ch}-{chr(ord('A') + suf - 1)})"
