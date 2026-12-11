"""Dependency-free Brazilian Portuguese number-word parser for BRL and percentages."""

from __future__ import annotations

import re
import unicodedata

UNITS: dict[str, int] = {
    "um": 1,
    "uma": 1,
    "dois": 2,
    "duas": 2,
    "tres": 3,
    "quatro": 4,
    "cinco": 5,
    "seis": 6,
    "sete": 7,
    "oito": 8,
    "nove": 9,
}

SINGLE_DIGITS: dict[str, int] = {
    "zero": 0,
    **UNITS,
}

TEENS: dict[str, int] = {
    "dez": 10,
    "onze": 11,
    "doze": 12,
    "treze": 13,
    "quatorze": 14,
    "catorze": 14,
    "quinze": 15,
    "dezesseis": 16,
    "dezessete": 17,
    "dezoito": 18,
    "dezenove": 19,
}

TENS: dict[str, int] = {
    "vinte": 20,
    "trinta": 30,
    "quarenta": 40,
    "cinquenta": 50,
    "sessenta": 60,
    "setenta": 70,
    "oitenta": 80,
    "noventa": 90,
}

HUNDREDS: dict[str, int] = {
    "duzentos": 200,
    "duzentas": 200,
    "trezentos": 300,
    "trezentas": 300,
    "quatrocentos": 400,
    "quatrocentas": 400,
    "quinhentos": 500,
    "quinhentas": 500,
    "seiscentos": 600,
    "seiscentas": 600,
    "setecentos": 700,
    "setecentas": 700,
    "oitocentos": 800,
    "oitocentas": 800,
    "novecentos": 900,
    "novecentas": 900,
}

SCALES: dict[str, tuple[int, str | None]] = {
    "mil": (1_000, None),
    "milhao": (1_000_000, "singular"),
    "milhoes": (1_000_000, "plural"),
    "bilhao": (1_000_000_000, "singular"),
    "bilhoes": (1_000_000_000, "plural"),
}

_RE_RAW_TOK = re.compile(r",|[^\s,]+")


def _normalize_word(raw: str) -> str | None:
    """Validate a Latin letter token and normalize case and accents."""
    nfc = unicodedata.normalize("NFC", raw)
    if not nfc:
        return None
    out: list[str] = []
    for ch in nfc:
        if not ch.isalpha():
            return None
        base = unicodedata.normalize("NFKD", ch).encode("ascii", "ignore").decode("ascii").lower()
        if not base or not base.isalpha():
            return None
        out.append(base)
    return "".join(out)


def _tokenize(text: str) -> list[str] | None:
    stripped = text.strip()
    if not stripped:
        return None
    tokens: list[str] = []
    for raw in _RE_RAW_TOK.findall(stripped):
        if raw == ",":
            if not tokens or tokens[-1] == ",":
                return None
            tokens.append(",")
        else:
            norm = _normalize_word(raw)
            if norm is None:
                return None
            tokens.append(norm)
    if not tokens or tokens[-1] == ",":
        return None
    return tokens


def _parse_under_100(tokens: list[str], idx: int) -> tuple[int, int] | None:
    if idx >= len(tokens):
        return None
    tok = tokens[idx]
    if tok in UNITS:
        return (UNITS[tok], idx + 1)
    if tok in TEENS:
        return (TEENS[tok], idx + 1)
    if tok in TENS:
        val = TENS[tok]
        nxt = idx + 1
        if nxt + 1 < len(tokens) and tokens[nxt] == "e" and tokens[nxt + 1] in UNITS:
            return (val + UNITS[tokens[nxt + 1]], nxt + 2)
        return (val, nxt)
    return None


def _parse_under_1000(tokens: list[str], idx: int) -> tuple[int, int] | None:
    if idx >= len(tokens):
        return None
    tok = tokens[idx]
    if tok == "cem":
        return (100, idx + 1)
    if tok == "cento":
        if idx + 1 < len(tokens) and tokens[idx + 1] == "e":
            rem = _parse_under_100(tokens, idx + 2)
            if rem is not None:
                return (100 + rem[0], rem[1])
        return None
    if tok in HUNDREDS:
        val = HUNDREDS[tok]
        nxt = idx + 1
        if nxt < len(tokens) and tokens[nxt] == "e":
            rem = _parse_under_100(tokens, nxt + 1)
            if rem is not None:
                return (val + rem[0], rem[1])
        return (val, nxt)
    return _parse_under_100(tokens, idx)


def _parse_cardinal_tokens(tokens: list[str]) -> int | None:
    if not tokens:
        return None
    if tokens == ["zero"]:
        return 0
    if "zero" in tokens:
        return None

    total = 0
    idx = 0
    max_scale = 10**12

    while idx < len(tokens):
        if tokens[idx] == "mil":
            mult = 1
            scale = 1_000
            idx += 1
        else:
            grp = _parse_under_1000(tokens, idx)
            if grp is None:
                return None
            mult, idx = grp
            if idx < len(tokens) and tokens[idx] in SCALES:
                scale, req = SCALES[tokens[idx]]
                if req == "singular" and mult != 1:
                    return None
                if req == "plural" and mult < 2:
                    return None
                idx += 1
            else:
                scale = 1

        if scale >= max_scale:
            return None
        total += mult * scale
        max_scale = scale

        if idx == len(tokens):
            break
        if scale == 1:
            return None

        if tokens[idx] in (",", "e"):
            idx += 1
            if idx == len(tokens) or tokens[idx] in (",", "e"):
                return None

    return total


def parse_cardinal(text: str) -> int | None:
    """Parse a Brazilian Portuguese cardinal number into a non-negative integer."""
    tokens = _tokenize(text)
    if tokens is None:
        return None
    return _parse_cardinal_tokens(tokens)


def _valid_unit_number(val: int, unit: str, singular: str, plural: str) -> bool:
    if val == 1:
        return unit == singular
    return unit == plural


def parse_brl_words(text: str) -> int | None:
    """Parse written-out BRL currency words into exact centavos (int)."""
    tokens = _tokenize(text)
    if tokens is None:
        return None

    # Allow optional trailing "de real" on centavos-only expressions (e.g. "cinquenta centavos de real")
    if (
        len(tokens) >= 4
        and tokens[-2:] == ["de", "real"]
        and tokens[-3] in ("centavo", "centavos")
        and "real" not in tokens[:-2]
        and "reais" not in tokens[:-2]
    ):
        tokens = tokens[:-2]

    real_positions = [i for i, t in enumerate(tokens) if t in ("real", "reais")]
    if not real_positions:
        if len(tokens) < 2 or tokens[-1] not in ("centavo", "centavos"):
            return None
        cents_unit = tokens[-1]
        cents = _parse_cardinal_tokens(tokens[:-1])
        if cents is None or not (0 <= cents <= 99):
            return None
        if not _valid_unit_number(cents, cents_unit, "centavo", "centavos"):
            return None
        return cents

    if len(real_positions) != 1:
        return None

    r_idx = real_positions[0]
    r_unit = tokens[r_idx]
    reais_tokens = tokens[:r_idx]
    rest = tokens[r_idx + 1 :]

    has_de = bool(reais_tokens and reais_tokens[-1] == "de")
    if has_de:
        reais_tokens = reais_tokens[:-1]

    reais_val = _parse_cardinal_tokens(reais_tokens)
    if reais_val is None:
        return None
    if has_de and not (reais_val > 0 and reais_val % 1_000_000 == 0):
        return None
    if not _valid_unit_number(reais_val, r_unit, "real", "reais"):
        return None

    if not rest:
        return reais_val * 100

    if len(rest) < 3 or rest[0] != "e" or rest[-1] not in ("centavo", "centavos"):
        return None
    cents_unit = rest[-1]
    cents_val = _parse_cardinal_tokens(rest[1:-1])
    if cents_val is None or not (0 <= cents_val <= 99):
        return None
    if not _valid_unit_number(cents_val, cents_unit, "centavo", "centavos"):
        return None
    return reais_val * 100 + cents_val


def parse_percent_words(text: str) -> int | None:
    """Parse written-out Portuguese percentages into hundredths of a percentage point (int)."""
    tokens = _tokenize(text)
    if tokens is None or len(tokens) < 3 or tokens[-2:] != ["por", "cento"]:
        return None

    body = tokens[:-2]

    if "virgula" in body:
        if body.count("virgula") != 1:
            return None
        v_idx = body.index("virgula")
        whole = _parse_cardinal_tokens(body[:v_idx])
        frac_tokens = body[v_idx + 1 :]
        if whole is None or not frac_tokens:
            return None
        if len(frac_tokens) == 1 and frac_tokens[0] in SINGLE_DIGITS:
            return whole * 100 + SINGLE_DIGITS[frac_tokens[0]] * 10
        if len(frac_tokens) == 2 and frac_tokens[0] == "zero" and frac_tokens[1] in SINGLE_DIGITS:
            return whole * 100 + SINGLE_DIGITS[frac_tokens[1]]
        frac = _parse_cardinal_tokens(frac_tokens)
        if frac is not None and 10 <= frac <= 99:
            return whole * 100 + frac
        return None

    if body[-1] in ("decimo", "decimos", "centesimo", "centesimos"):
        frac_unit = body[-1]
        prefix = body[:-1]
        int_positions = [i for i, t in enumerate(prefix) if t in ("inteiro", "inteiros")]
        if int_positions:
            if len(int_positions) != 1:
                return None
            i_idx = int_positions[0]
            i_unit = prefix[i_idx]
            if i_idx + 2 >= len(prefix) or prefix[i_idx + 1] != "e":
                return None
            whole = _parse_cardinal_tokens(prefix[:i_idx])
            if whole is None or not _valid_unit_number(whole, i_unit, "inteiro", "inteiros"):
                return None
            frac_tokens = prefix[i_idx + 2 :]
        else:
            whole = 0
            frac_tokens = prefix

        frac = _parse_cardinal_tokens(frac_tokens)
        if frac is None:
            return None
        if frac_unit in ("decimo", "decimos"):
            if not (1 <= frac <= 9) or not _valid_unit_number(frac, frac_unit, "decimo", "decimos"):
                return None
            return whole * 100 + frac * 10
        if not (1 <= frac <= 99) or not _valid_unit_number(frac, frac_unit, "centesimo", "centesimos"):
            return None
        return whole * 100 + frac

    whole = _parse_cardinal_tokens(body)
    if whole is None:
        return None
    return whole * 100
