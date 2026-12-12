"""Parser pass for monetary/UFM/VR fine range extraction."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from scripts.desig import (
    encode_artigo,
    encode_inciso,
    encode_paragrafo,
    is_canonical_roman,
)
from scripts.text_utils import normalize_ascii as _strip_accents

if TYPE_CHECKING:
    from scripts.parse_norma import ParsedFineRange

_RE_WRAPPED_PAR_REF = re.compile(
    r"\b(?:do|da|no|na|ao|pelo|pela|o|a|e|,)\s*$", re.IGNORECASE
)
_RE_WRAPPED_CHILD_REF = re.compile(
    r"\b(?:do|da|no|na|ao|pelo|pela|inciso|al[íi]nea)\s*$", re.IGNORECASE
)


def _parse_scaled_amount(raw: str) -> int | None:
    """Parse a pt-BR number into a scaled integer (2 decimal places), rejecting malformed tokens."""
    from scripts.parse_norma import _VALID_SCALED_NUM, _ptbr_to_scaled_int

    cleaned = raw.strip()
    if not _VALID_SCALED_NUM.fullmatch(cleaned):
        return None
    return _ptbr_to_scaled_int(cleaned)


def _normalize_fine_unit(raw: str | None) -> str | None:
    if not raw:
        return None
    low = _strip_accents(raw.strip())
    if low == "r$":
        return "BRL"
    if low.startswith("ufm") or "unidade fiscal" in low or "unidades fiscais" in low:
        return "UFM"
    if (
        low in ("vr", "vrs", "v.r.", "v.r", "v.r.s")
        or "valor de referencia" in low
        or "valores de referencia" in low
    ):
        return "VR"
    return None


def _extract_offense_ref(clause_text: str) -> dict | None:
    """Extract a single unambiguous explicit offense provision reference from a clause."""
    from scripts.parse_norma import (
        RE_CANONICAL_ROMAN,
        RE_OFFENSE_EXT,
        RE_OFFENSE_MULTI,
        RE_OFFENSE_SELF,
        _norm_num,
        _norm_tipo,
        _norm_year,
    )

    if RE_OFFENSE_MULTI.search(clause_text):
        return None

    refs: list[dict] = []
    seen_keys: set[tuple] = set()

    for m in RE_OFFENSE_EXT.finditer(clause_text):
        pre = clause_text[max(0, m.start() - 25) : m.start()].lower()
        post = clause_text[m.end() : min(len(clause_text), m.end() + 25)].lower()
        if (
            "federal" in pre
            or "estadual" in pre
            or "federal" in post
            or "estadual" in post
        ):
            continue
        ano = _norm_year(m.group(10), m.group(11))
        if ano is None:
            continue
        art_desig = encode_artigo(int(m.group(1)), m.group(2))
        par_desig = 0
        if m.group(3):
            par_desig = encode_paragrafo(unico=True)
        elif m.group(4):
            par_desig = encode_paragrafo(int(m.group(4)), m.group(5))
        inc_desig = 0
        if m.group(6):
            if not RE_CANONICAL_ROMAN.fullmatch(m.group(6).upper()):
                continue
            inc_val = encode_inciso(m.group(6), m.group(7))
            if inc_val is None:
                continue
            inc_desig = inc_val
        ref = {
            "scope": "external",
            "target_tipo": _norm_tipo(m.group(8)),
            "target_numero": _norm_num(m.group(9)),
            "target_ano": ano,
            "artigo": art_desig,
            "paragrafo": par_desig,
            "inciso": inc_desig,
        }
        key = (
            "external",
            ref["target_tipo"],
            ref["target_numero"],
            ano,
            art_desig,
            par_desig,
            inc_desig,
        )
        if key not in seen_keys:
            seen_keys.add(key)
            refs.append(ref)

    for m in RE_OFFENSE_SELF.finditer(clause_text):
        art_desig = encode_artigo(int(m.group(1)), m.group(2))
        par_desig = 0
        if m.group(3):
            par_desig = encode_paragrafo(unico=True)
        elif m.group(4):
            par_desig = encode_paragrafo(int(m.group(4)), m.group(5))
        inc_desig = 0
        if m.group(6):
            if not RE_CANONICAL_ROMAN.fullmatch(m.group(6).upper()):
                continue
            inc_val = encode_inciso(m.group(6), m.group(7))
            if inc_val is None:
                continue
            inc_desig = inc_val
        ref = {
            "scope": "self",
            "artigo": art_desig,
            "paragrafo": par_desig,
            "inciso": inc_desig,
        }
        key = ("self", art_desig, par_desig, inc_desig)
        if key not in seen_keys:
            seen_keys.add(key)
            refs.append(ref)

    return refs[0] if len(refs) == 1 else None


def _extract_liable_party(clause_text: str) -> str | None:
    """Extract a single unambiguous explicit liable party from a clause."""
    from scripts.parse_norma import _LIABLE_PARTY_PATTERNS

    norm = _strip_accents(clause_text)
    found: list[str] = []
    for label, pat in _LIABLE_PARTY_PATTERNS:
        if (
            label in ("pessoa_fisica", "pessoa_juridica")
            and "pessoa_fisica_ou_juridica" in found
        ):
            continue
        if label == "responsavel" and "responsavel_tecnico" in found:
            continue
        if pat.search(norm):
            found.append(label)
    return found[0] if len(found) == 1 else None


def _extract_qualifiers(clause_text: str) -> list[str]:
    from scripts.parse_norma import _QUALIFIER_PATTERNS

    norm = _strip_accents(clause_text)
    return sorted({label for label, pat in _QUALIFIER_PATTERNS if pat.search(norm)})


def _extract_fine_ranges_from_clause(
    full_text: str,
    clause_start: int,
    clause_end: int,
    artigo: int,
    paragrafo: int,
    inciso: int,
    revogado: bool,
) -> list[ParsedFineRange]:
    from scripts.parse_norma import (
        RE_CLAUSE_INACTIVE,
        RE_FINE_BAD_TRAILING,
        RE_FINE_INSTALLMENT,
        RE_FINE_RANGE_CONN,
        RE_FINE_RANGE_MINMAX,
        ParsedFineRange,
        _snippet,
    )

    clause_text = full_text[clause_start:clause_end]
    if "multa" not in clause_text.lower():
        return []
    if RE_FINE_INSTALLMENT.search(clause_text):
        return []

    raw_matches: list[tuple[int, int, re.Match[str], bool]] = []
    for m in RE_FINE_RANGE_CONN.finditer(clause_text):
        raw_matches.append((m.start(), m.end(), m, True))
    for m in RE_FINE_RANGE_MINMAX.finditer(clause_text):
        raw_matches.append((m.start(), m.end(), m, False))
    raw_matches.sort(key=lambda x: (x[0], -(x[1] - x[0])))

    results: list[ParsedFineRange] = []
    used_spans: list[tuple[int, int]] = []
    offense_ref = _extract_offense_ref(clause_text)
    liable_party = _extract_liable_party(clause_text)
    qualifiers = _extract_qualifiers(clause_text)
    clause_inactive = revogado or bool(RE_CLAUSE_INACTIVE.search(clause_text))

    for start_off, end_off, m, is_conn in raw_matches:
        if any(s < end_off and start_off < e for s, e in used_spans):
            continue
        if is_conn:
            prep = _strip_accents(m.group("prep"))
            conn = _strip_accents(m.group("conn"))
            if prep == "de" and conn not in ("a", "ate"):
                continue
            if prep == "entre" and conn != "e":
                continue

        pre1 = _normalize_fine_unit(m.group("pre1"))
        post1 = _normalize_fine_unit(m.group("post1"))
        pre2 = _normalize_fine_unit(m.group("pre2"))
        post2 = _normalize_fine_unit(m.group("post2"))

        if (pre1 and post1) or (pre2 and post2):
            continue

        unit1 = pre1 or post1
        unit2 = pre2 or post2
        if unit1 and unit2:
            if unit1 != unit2:
                continue
            unit = unit1
        elif unit1 and not unit2:
            if unit1 != "BRL":
                continue
            unit = "BRL"
        elif unit2 and not unit1:
            if unit2 not in ("UFM", "VR"):
                continue
            unit = unit2
        else:
            continue

        if RE_FINE_BAD_TRAILING.match(clause_text[end_off : end_off + 35]):
            continue

        min_val = _parse_scaled_amount(m.group("num1"))
        max_val = _parse_scaled_amount(m.group("num2"))
        if min_val is None or max_val is None:
            continue

        b1_start = m.start("pre1") if m.group("pre1") else m.start("num1")
        b1_end = m.end("post1") if m.group("post1") else m.end("num1")
        b2_start = m.start("pre2") if m.group("pre2") else m.start("num2")
        b2_end = m.end("post2") if m.group("post2") else m.end("num2")

        range_start = clause_start + start_off
        range_end = clause_start + end_off
        start_line = full_text.count("\n", 0, range_start) + 1
        end_line = full_text.count("\n", 0, max(range_start, range_end - 1)) + 1

        used_spans.append((start_off, end_off))
        results.append(
            ParsedFineRange(
                artigo=artigo,
                paragrafo=paragrafo,
                inciso=inciso,
                min_value=min_val,
                max_value=max_val,
                unit=unit,
                raw_min=clause_text[b1_start:b1_end],
                raw_max=clause_text[b2_start:b2_end],
                raw_range=clause_text[start_off:end_off],
                clause_start=clause_start,
                clause_end=clause_end,
                range_start=range_start,
                range_end=range_end,
                start_line=start_line,
                end_line=end_line,
                offense_ref=offense_ref,
                liable_party=liable_party,
                qualifiers=qualifiers,
                revogado=clause_inactive,
                snippet=_snippet(full_text, range_start, range_end),
            )
        )

    return results


def _is_wrapped_child_heading(text: str, pos: int, is_paragraph: bool = False) -> bool:
    """Return True when a candidate child heading at pos is quoted or wraps a mid-sentence reference."""
    line_start = text.rfind("\n", 0, pos) + 1
    prefix = text[line_start:pos]
    if '"' in prefix or "“" in prefix:
        return True
    prev_line = text[max(0, line_start - 40) : line_start].rstrip()
    pat = _RE_WRAPPED_PAR_REF if is_paragraph else _RE_WRAPPED_CHILD_REF
    return bool(pat.search(prev_line))


def _subclause_starts(text: str, seg_lo: int, seg_hi: int) -> list[int]:
    """Return accepted lower-subclause heading offsets in text[seg_lo:seg_hi]."""
    from scripts.parse_norma import RE_SUBCLAUSE_HEAD

    return [
        m.start()
        for m in RE_SUBCLAUSE_HEAD.finditer(text, seg_lo, seg_hi)
        if not _is_wrapped_child_heading(text, m.start())
    ]


def _split_subclauses(text: str, seg_lo: int, seg_hi: int) -> list[tuple[int, int]]:
    """Split a clause segment on lower subclause boundaries (alíneas/items) without joining across them."""
    sub_starts = _subclause_starts(text, seg_lo, seg_hi)
    if not sub_starts:
        return [(seg_lo, seg_hi)]
    slices: list[tuple[int, int]] = []
    if sub_starts[0] > seg_lo:
        slices.append((seg_lo, sub_starts[0]))
    for idx, s in enumerate(sub_starts):
        e = sub_starts[idx + 1] if idx + 1 < len(sub_starts) else seg_hi
        slices.append((s, e))
    return slices


def _canonical_unsuffixed_inciso_value(cm: re.Match[str]) -> int | None:
    if cm.group(2) is not None:
        return None
    roman = cm.group(1)
    if not is_canonical_roman(roman):
        return None
    desig = encode_inciso(roman, None)
    if desig is None or (desig % 100) != 0:
        return None
    return desig // 100


def _recover_mixed_case_incisos(
    own_body: str,
    child_events: list[tuple[int, str, re.Match[str]]],
) -> list[re.Match[str]]:
    """Recover mixed/lowercase Roman inciso typos bracketed by canonical uppercase anchors."""
    from scripts.parse_norma import (
        _INCISO_AMBIGUOUS_PROSE,
        _INCISO_DASH_DELIMS,
        _INCISO_RECOVERY_DELIMS,
        RE_INCISO_HEAD_MIXED_CASE,
    )

    recovered: list[re.Match[str]] = []
    prev_inciso: re.Match[str] | None = None

    for ev_start, ev_kind, cm in child_events:
        if ev_kind in ("paragrafo", "bad_paragrafo"):
            prev_inciso = None
            continue
        if ev_kind != "inciso":
            continue

        if prev_inciso is not None:
            left_val = _canonical_unsuffixed_inciso_value(prev_inciso)
            right_val = _canonical_unsuffixed_inciso_value(cm)
            if (
                left_val is not None
                and right_val is not None
                and 2 <= right_val - left_val <= 10
            ):
                candidates: list[re.Match[str]] = []
                for rm in RE_INCISO_HEAD_MIXED_CASE.finditer(
                    own_body, prev_inciso.end(), ev_start
                ):
                    roman_raw = rm.group(1)
                    if (
                        roman_raw == roman_raw.upper()
                        or roman_raw in _INCISO_AMBIGUOUS_PROSE
                    ):
                        continue
                    delim = rm.group(0)[-1]
                    if delim not in _INCISO_RECOVERY_DELIMS:
                        continue
                    if len(roman_raw) == 1 and delim not in _INCISO_DASH_DELIMS:
                        continue
                    if _is_wrapped_child_heading(own_body, rm.start()):
                        continue
                    candidates.append(rm)
                expected = [n * 100 for n in range(left_val + 1, right_val)]
                encoded = [encode_inciso(rm.group(1), rm.group(2)) for rm in candidates]
                if encoded == expected:
                    recovered.extend(candidates)

        prev_inciso = cm

    return recovered


def _extract_article_fine_ranges(
    full_text: str,
    art_base: int,
    own_body: str,
    art_desig: int,
    art_revogado: bool,
    par_spans: list[tuple[int, int, bool]],
    recovered_incisos: list[re.Match[str]] | None = None,
) -> list[ParsedFineRange]:
    """Split an article's own body into caput/paragraphs/incisos/subclauses and extract fine ranges."""
    from scripts.parse_norma import (
        RE_CANONICAL_ROMAN,
        RE_CLAUSE_INACTIVE,
        RE_INCISO_HEAD,
    )

    ranges: list[ParsedFineRange] = []

    par_segments: list[tuple[int, int, int, bool]] = []
    if not par_spans:
        par_segments.append((0, len(own_body), 0, art_revogado))
    else:
        if par_spans[0][0] > 0:
            par_segments.append((0, par_spans[0][0], 0, art_revogado))
        for idx, (p_start, p_desig, p_rev) in enumerate(par_spans):
            p_end = par_spans[idx + 1][0] if idx + 1 < len(par_spans) else len(own_body)
            par_segments.append((p_start, p_end, p_desig, art_revogado or p_rev))

    for p_lo, p_hi, p_desig, p_rev in par_segments:
        inc_starts: list[tuple[int, int]] = []
        for im in RE_INCISO_HEAD.finditer(own_body, p_lo, p_hi):
            if _is_wrapped_child_heading(own_body, im.start()):
                continue
            roman = im.group(1).upper()
            if not RE_CANONICAL_ROMAN.fullmatch(roman):
                continue
            idesig = encode_inciso(roman, im.group(2))
            if idesig is None:
                continue
            inc_starts.append((im.start(), idesig))
        if recovered_incisos:
            for rm in recovered_incisos:
                if p_lo <= rm.start() < p_hi:
                    idesig = encode_inciso(rm.group(1).upper(), rm.group(2))
                    if idesig is not None:
                        inc_starts.append((rm.start(), idesig))
            inc_starts.sort(key=lambda item: item[0])

        inc_segments: list[tuple[int, int, int, bool]] = []
        if not inc_starts:
            inc_segments.append((p_lo, p_hi, 0, p_rev))
        else:
            if inc_starts[0][0] > p_lo:
                inc_segments.append((p_lo, inc_starts[0][0], 0, p_rev))
            for idx, (i_start, i_desig) in enumerate(inc_starts):
                i_end = inc_starts[idx + 1][0] if idx + 1 < len(inc_starts) else p_hi
                sub_starts = _subclause_starts(own_body, i_start, i_end)
                i_head_end = sub_starts[0] if sub_starts else i_end
                i_win = own_body[i_start : min(i_head_end, i_start + 160)]
                i_rev = bool(RE_CLAUSE_INACTIVE.search(i_win))
                inc_segments.append((i_start, i_end, i_desig, p_rev or i_rev))

        for i_lo, i_hi, i_desig, i_rev in inc_segments:
            for sub_lo, sub_hi in _split_subclauses(own_body, i_lo, i_hi):
                ranges.extend(
                    _extract_fine_ranges_from_clause(
                        full_text=full_text,
                        clause_start=art_base + sub_lo,
                        clause_end=art_base + sub_hi,
                        artigo=art_desig,
                        paragrafo=p_desig,
                        inciso=i_desig,
                        revogado=i_rev,
                    )
                )

    return ranges
