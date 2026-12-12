"""Dependency-free Brazilian Portuguese number-word parser for currencies and percentages."""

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

FEMININE_CARDINALS: frozenset[str] = frozenset(
    {
        "uma",
        "duas",
        "duzentas",
        "trezentas",
        "quatrocentas",
        "quinhentas",
        "seiscentas",
        "setecentas",
        "oitocentas",
        "novecentas",
    }
)

# Canonical currency code -> (singular unit phrase, plural unit phrase)
CURRENCY_UNIT_PHRASES: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "BRL": (("real",), ("reais",)),
    "Cr$": (("cruzeiro",), ("cruzeiros",)),
    "Cz$": (("cruzado",), ("cruzados",)),
    "NCz$": (("cruzado", "novo"), ("cruzados", "novos")),
    "NCr$": (("cruzeiro", "novo"), ("cruzeiros", "novos")),
    "CR$": (("cruzeiro", "real"), ("cruzeiros", "reais")),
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
        base = (
            unicodedata.normalize("NFKD", ch)
            .encode("ascii", "ignore")
            .decode("ascii")
            .lower()
        )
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


def _unit_value(tok: str, *, allow_historic_hum: bool = False) -> int | None:
    if tok in UNITS:
        return UNITS[tok]
    if allow_historic_hum and tok == "hum":
        return 1
    return None


def _parse_under_100(
    tokens: list[str], idx: int, *, allow_historic_hum: bool = False
) -> tuple[int, int] | None:
    if idx >= len(tokens):
        return None
    tok = tokens[idx]
    uval = _unit_value(tok, allow_historic_hum=allow_historic_hum)
    if uval is not None:
        return (uval, idx + 1)
    if tok in TEENS:
        return (TEENS[tok], idx + 1)
    if tok in TENS:
        val = TENS[tok]
        nxt = idx + 1
        if nxt + 1 < len(tokens) and tokens[nxt] == "e":
            next_u = _unit_value(tokens[nxt + 1], allow_historic_hum=allow_historic_hum)
            if next_u is not None:
                return (val + next_u, nxt + 2)
        return (val, nxt)
    return None


def _parse_under_1000(
    tokens: list[str], idx: int, *, allow_historic_hum: bool = False
) -> tuple[int, int] | None:
    if idx >= len(tokens):
        return None
    tok = tokens[idx]
    if tok == "cem":
        return (100, idx + 1)
    if tok == "cento":
        if idx + 1 < len(tokens) and tokens[idx + 1] == "e":
            rem = _parse_under_100(
                tokens, idx + 2, allow_historic_hum=allow_historic_hum
            )
            if rem is not None:
                return (100 + rem[0], rem[1])
        return None
    if tok in HUNDREDS:
        val = HUNDREDS[tok]
        nxt = idx + 1
        if nxt < len(tokens) and tokens[nxt] == "e":
            rem = _parse_under_100(
                tokens, nxt + 1, allow_historic_hum=allow_historic_hum
            )
            if rem is not None:
                return (val + rem[0], rem[1])
        return (val, nxt)
    return _parse_under_100(tokens, idx, allow_historic_hum=allow_historic_hum)


def _parse_cardinal_tokens(
    tokens: list[str], *, allow_historic_hum: bool = False
) -> int | None:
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
            grp = _parse_under_1000(tokens, idx, allow_historic_hum=allow_historic_hum)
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


def _find_unit_phrase_matches(
    tokens: list[str],
    singular: tuple[str, ...],
    plural: tuple[str, ...],
) -> list[tuple[int, int, bool]]:
    matches: list[tuple[int, int, bool]] = []
    s_len = len(singular)
    p_len = len(plural)
    i = 0
    while i < len(tokens):
        if tuple(tokens[i : i + s_len]) == singular:
            matches.append((i, i + s_len, True))
            i += s_len
        elif tuple(tokens[i : i + p_len]) == plural:
            matches.append((i, i + p_len, False))
            i += p_len
        else:
            i += 1
    return matches


def _parse_centavo_tokens(tokens: list[str], *, allow_historic_hum: bool) -> int | None:
    if len(tokens) < 2 or tokens[-1] not in ("centavo", "centavos"):
        return None
    cents = _parse_cardinal_tokens(tokens[:-1], allow_historic_hum=allow_historic_hum)
    if cents is None or not (0 <= cents <= 99):
        return None
    if not _valid_unit_number(cents, tokens[-1], "centavo", "centavos"):
        return None
    return cents


def parse_currency_words(
    text: str,
    currency: str,
    *,
    allow_centavos: bool = True,
    allow_historic_hum: bool | None = None,
) -> int | None:
    """Parse written-out currency words for a specific canonical currency into exact centavos."""
    spec = CURRENCY_UNIT_PHRASES.get(currency)
    if spec is None:
        return None
    singular, plural = spec
    if allow_historic_hum is None:
        allow_historic_hum = currency != "BRL"

    tokens = _tokenize(text)
    if tokens is None:
        return None

    # Centavos-only expressions (with optional trailing "de <singular unit>")
    if allow_centavos:
        cent_tokens: list[str] | None = None
        de_suffix = ("de", *singular)
        if (
            len(tokens) >= 2 + len(de_suffix)
            and tuple(tokens[-len(de_suffix) :]) == de_suffix
            and tokens[-len(de_suffix) - 1] in ("centavo", "centavos")
        ):
            cent_tokens = tokens[: -len(de_suffix)]
        elif len(tokens) >= 2 and tokens[-1] in ("centavo", "centavos"):
            cent_tokens = tokens

        if cent_tokens is not None and not _find_unit_phrase_matches(
            cent_tokens, singular, plural
        ):
            cents = _parse_centavo_tokens(
                cent_tokens, allow_historic_hum=allow_historic_hum
            )
            if cents is not None:
                return cents

    unit_matches = _find_unit_phrase_matches(tokens, singular, plural)
    if len(unit_matches) != 1:
        return None

    u_start, u_end, is_singular = unit_matches[0]
    main_tokens = tokens[:u_start]
    rest = tokens[u_end:]

    has_de = bool(main_tokens and main_tokens[-1] == "de")
    if has_de:
        main_tokens = main_tokens[:-1]

    main_val = _parse_cardinal_tokens(
        main_tokens, allow_historic_hum=allow_historic_hum
    )
    if main_val is None:
        return None
    if has_de and not (main_val > 0 and main_val % 1_000_000 == 0):
        return None
    if (main_val == 1) != is_singular:
        return None

    if not rest:
        return main_val * 100

    if not allow_centavos or rest[0] != "e":
        return None
    cents_val = _parse_centavo_tokens(rest[1:], allow_historic_hum=allow_historic_hum)
    if cents_val is None:
        return None
    return main_val * 100 + cents_val


def parse_brl_words(text: str) -> int | None:
    """Parse written-out BRL currency words into exact centavos (int)."""
    return parse_currency_words(text, "BRL")


def parse_percent_words(text: str) -> int | None:
    """Parse written-out Portuguese percentages into hundredths of a percentage point (int)."""
    tokens = _tokenize(text)
    if tokens is None or len(tokens) < 3 or tokens[-2:] != ["por", "cento"]:
        return None

    body = tokens[:-2]

    if body == ["meio"]:
        return 50

    if len(body) >= 3 and body[-2:] == ["e", "meio"]:
        whole_tokens = body[:-2]
        if any(tok in FEMININE_CARDINALS for tok in whole_tokens):
            return None
        whole = _parse_cardinal_tokens(whole_tokens)
        if whole is None or whole < 1:
            return None
        return whole * 100 + 50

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
        if (
            len(frac_tokens) == 2
            and frac_tokens[0] == "zero"
            and frac_tokens[1] in SINGLE_DIGITS
        ):
            return whole * 100 + SINGLE_DIGITS[frac_tokens[1]]
        frac = _parse_cardinal_tokens(frac_tokens)
        if frac is not None and 10 <= frac <= 99:
            return whole * 100 + frac
        return None

    if body[-1] in ("decimo", "decimos", "centesimo", "centesimos"):
        frac_unit = body[-1]
        prefix = body[:-1]
        int_positions = [
            i for i, t in enumerate(prefix) if t in ("inteiro", "inteiros")
        ]
        if int_positions:
            if len(int_positions) != 1:
                return None
            i_idx = int_positions[0]
            i_unit = prefix[i_idx]
            if i_idx + 2 >= len(prefix) or prefix[i_idx + 1] != "e":
                return None
            whole = _parse_cardinal_tokens(prefix[:i_idx])
            if whole is None or not _valid_unit_number(
                whole, i_unit, "inteiro", "inteiros"
            ):
                return None
            frac_tokens = prefix[i_idx + 2 :]
        else:
            whole = 0
            frac_tokens = prefix

        frac = _parse_cardinal_tokens(frac_tokens)
        if frac is None:
            return None
        if frac_unit in ("decimo", "decimos"):
            if not (1 <= frac <= 9) or not _valid_unit_number(
                frac, frac_unit, "decimo", "decimos"
            ):
                return None
            return whole * 100 + frac * 10
        if not (1 <= frac <= 99) or not _valid_unit_number(
            frac, frac_unit, "centesimo", "centesimos"
        ):
            return None
        return whole * 100 + frac

    whole = _parse_cardinal_tokens(body)
    if whole is None:
        return None
    return whole * 100
