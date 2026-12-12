"""Parser pass for normative annex/table presence and self-references."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from scripts.text_utils import normalize_ascii as _strip_accents

if TYPE_CHECKING:
    from scripts.parse_norma import ParsedNorma

_RE_LEIS_ORG_FOOTER = re.compile(r"^(?:Leis\.org\s*-|\d+/\d+\s*$)", re.IGNORECASE)


def _canonical_anexo_id(
    kind: str, raw_ident: str, *, allow_ocr_il: bool = False
) -> str | None:
    from scripts.parse_norma import RE_CANONICAL_ROMAN

    kw = _strip_accents(kind.strip()).upper()
    if kw not in ("ANEXO", "TABELA"):
        return None
    ident = raw_ident.strip()
    if allow_ocr_il and ident == "Il":
        ident = "II"
    ident = _strip_accents(ident).upper()
    if ident == "UNICO":
        return f"{kw} UNICO"
    if ident.isdigit():
        num = int(ident)
        if num <= 0:
            return None
        return f"{kw} {num}"
    if ident and RE_CANONICAL_ROMAN.fullmatch(ident):
        return f"{kw} {ident}"
    return None


def _is_inside_quoted_amendment(articles_text: str, pos: int, end_pos: int) -> bool:
    """Return True when ``pos`` sits inside a quoted or unquoted amendment block of another law."""
    from scripts.parse_norma import RE_ARTIGO_HEAD, RE_SEGUINTE_REDACAO

    prev_art_start = 0
    art_start = 0
    for am in RE_ARTIGO_HEAD.finditer(articles_text, 0, pos):
        hs = am.start()
        while hs < am.end() and articles_text[hs].isspace():
            hs += 1
        ls = articles_text.rfind("\n", 0, hs) + 1
        prefix = articles_text[ls:hs]
        if '"' not in prefix and "“" not in prefix:
            prev_art_start = art_start
            art_start = ls
    ctx = articles_text[art_start:pos]
    if ctx.count('"') % 2 == 1:
        return True
    if ctx.count("“") > ctx.count("”") or ctx.count("«") > ctx.count("»"):
        return True
    if "(...)" in ctx:
        return True
    tail = articles_text[end_pos : end_pos + 16]
    if any(q in tail for q in ('"', "”", "»")):
        return True
    if RE_SEGUINTE_REDACAO.search(ctx):
        return True
    if art_start > prev_art_start:
        prev_ctx = articles_text[prev_art_start:art_start]
        sr = RE_SEGUINTE_REDACAO.search(prev_ctx)
        if sr is not None:
            after_sr = prev_ctx[sr.end() :]
            if not any(q in after_sr for q in ('"', "”", "»")):
                return True
    return False


def _extract_anexos_info(
    text: str,
    body_text: str,
    articles_text: str,
    sig_match: re.Match[str] | None,
    line_starts: list[int],
    parsed: ParsedNorma,
) -> None:
    from scripts.parse_norma import (
        _RE_ANEXO_HEADING,
        _RE_ANEXO_LINE_START,
        _RE_OTHER_LAW_IN_CLAUSE,
        _RE_PAGE_TRUNC_MARKER,
        _RE_SELF_ANEXO_REF,
        _RE_SEPARATE_ANNEX_DOWNLOAD,
        _RE_SIG_AUTHORITY,
        _RE_TRAILING_ANNEX_BLOCK,
        _RE_VIGOR_ANY,
        ParsedAnexoRef,
        _make_span,
        _snippet,
    )

    parsed.has_separate_annex_download = bool(_RE_SEPARATE_ANNEX_DOWNLOAD.search(text))

    presentes: list[str] = []
    presentes_seen: set[str] = set()
    first_annex_after_sig: int | None = None
    recognized_after_sig_lines: set[int] = set()
    for hm in _RE_ANEXO_HEADING.finditer(text):
        kw_raw = hm.group(1)
        ident_raw = hm.group(2)
        rest = (hm.group(3) or "").strip()
        is_upper = kw_raw.isupper()
        after_sig = sig_match is not None and hm.start() >= sig_match.start()
        if not (is_upper or after_sig):
            continue
        is_heading_rest = (
            not rest or rest[0] in "-–—:.(" or (after_sig and rest[0].isupper())
        )
        if not is_heading_rest:
            continue
        if ident_raw:
            cid = _canonical_anexo_id(kw_raw, ident_raw, allow_ocr_il=True)
            if not cid:
                continue
            if cid not in presentes_seen:
                presentes_seen.add(cid)
                presentes.append(cid)
        else:
            if rest and rest[0] not in "-–—:.(":
                continue
            kw = _strip_accents(kw_raw).upper()
            for fallback_id in (f"{kw} UNICO", f"{kw} I"):
                if fallback_id not in presentes_seen:
                    presentes_seen.add(fallback_id)
                    presentes.append(fallback_id)
        if after_sig:
            recognized_after_sig_lines.add(hm.start())
            if first_annex_after_sig is None:
                first_annex_after_sig = hm.start()
    parsed.anexos_presentes = presentes

    if sig_match is not None:
        unidentified_end = (
            first_annex_after_sig if first_annex_after_sig is not None else len(text)
        )
        after_sig = text[sig_match.start() : unidentified_end]
        non_empty_lines = [
            ln.strip()
            for ln in after_sig.splitlines()
            if ln.strip() and not _RE_LEIS_ORG_FOOTER.match(ln.strip())
        ]
        has_unrecognized_tail_annex = any(
            m.start() not in recognized_after_sig_lines
            for m in _RE_ANEXO_LINE_START.finditer(text, sig_match.start())
        )
        if (
            has_unrecognized_tail_annex
            or len(after_sig) > 1500
            or len(non_empty_lines) > 25
            or _RE_TRAILING_ANNEX_BLOCK.search(after_sig) is not None
        ):
            parsed.has_trailing_content_after_signature = True

    if (
        sig_match is not None
        and not parsed.has_trailing_content_after_signature
        and not parsed.has_separate_annex_download
        and _RE_PAGE_TRUNC_MARKER.search(text[sig_match.start() :]) is None
    ):
        vig_matches = list(_RE_VIGOR_ANY.finditer(body_text, 0, sig_match.start()))
        if vig_matches:
            last_vig = vig_matches[-1]
            if (
                sig_match.start() - last_vig.start() <= 1500
                and not _is_inside_quoted_amendment(
                    articles_text, last_vig.start(), last_vig.end()
                )
            ):
                fecho_start = body_text.rfind("\n", 0, last_vig.start()) + 1
                fecho_end = (
                    first_annex_after_sig
                    if first_annex_after_sig is not None
                    else len(text)
                )
                while fecho_end > fecho_start and text[fecho_end - 1].isspace():
                    fecho_end -= 1
                while fecho_start < fecho_end and text[fecho_start].isspace():
                    fecho_start += 1
                fecho_txt = text[fecho_start:fecho_end]
                if (
                    fecho_txt
                    and _RE_SIG_AUTHORITY.search(fecho_txt)
                    and not _RE_PAGE_TRUNC_MARKER.search(fecho_txt)
                    and not _RE_SEPARATE_ANNEX_DOWNLOAD.search(fecho_txt)
                ):
                    parsed.fecho_completo_span = _make_span(
                        text, line_starts, fecho_start, fecho_end
                    )

    seen_refs: set[str] = set()
    art_positions: list[tuple[int, int]] = [
        (occ.span.inicio, occ.numero)
        for occ in parsed.artigo_ocorrencias
        if occ.span is not None
    ]
    for rm in _RE_SELF_ANEXO_REF.finditer(articles_text):
        cid = _canonical_anexo_id(rm.group(1), rm.group(2))
        if cid is None or cid in seen_refs:
            continue
        if _RE_OTHER_LAW_IN_CLAUSE.search(rm.group(0)):
            continue
        if _is_inside_quoted_amendment(articles_text, rm.start(), rm.end()):
            continue
        seen_refs.add(cid)
        art_desig = 0
        for pos, desig in art_positions:
            if pos <= rm.start():
                art_desig = desig
            else:
                break
        span = _make_span(text, line_starts, rm.start(), rm.end())
        parsed.anexos_referenciados.append(
            ParsedAnexoRef(
                anexo_id=cid,
                span=span,
                snippet=_snippet(articles_text, rm.start(), rm.end()),
                artigo=art_desig,
            )
        )
