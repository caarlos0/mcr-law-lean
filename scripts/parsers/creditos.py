"""Parser pass for additional budget credits and coverage verification (CF/88 art. 167 / Lei 4.320)."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from scripts.parse_norma import ParsedCreditoLegal, TextSpan

RE_COV_ART_REF_GROUP = re.compile(
    r"\bart(?:igo)?s?\.?\s*(\d+(?:\s*(?:º|°|o)?\s*(?:,|e)\s*\d+)*)",
    re.IGNORECASE,
)


def _extract_clean_coverage_centavos(cov_block: str) -> int | None:
    """Return verified coverage total in centavos from an Art. 3º coverage block, or None if
    OCR corruption or unparsed resource modalities make the sum unreliable."""
    from scripts.parse_norma import (
        RE_BRL_VAL,
        RE_DOTACAO_CODE_ANY,
        RE_DOTACAO_LEAF,
        RE_OCR_CORRUPT_BRL,
        RE_TOTAL_LINE,
        _ptbr_to_scaled_int,
    )

    if RE_OCR_CORRUPT_BRL.search(cov_block):
        return None
    if re.search(r"R\$\s*\d[\d.]*,\s+\d|R\$\s*\d+(?:,\d{3})+,\d{2}", cov_block):
        return None
    has_dotacao_code = bool(RE_DOTACAO_CODE_ANY.search(cov_block))
    if has_dotacao_code:
        if re.search(
            r"\b(?:super[áa]vit\s+financeiro|excesso\s+de\s+arrecada[çc][ãa]o|opera[çc][õo]es?\s+de\s+cr[ée]dito)\b",
            cov_block,
            re.IGNORECASE,
        ):
            return None
        leaves = list(RE_DOTACAO_LEAF.finditer(cov_block))
        if not leaves:
            return None
        leaf_sum = 0
        for lm in leaves:
            vals = RE_BRL_VAL.findall(lm.group(0))
            if len(vals) != 1:
                return None
            leaf_sum += _ptbr_to_scaled_int(vals[0])
        tm = RE_TOTAL_LINE.search(cov_block)
        expected_brl_count = len(leaves) + (1 if tm is not None else 0)
        all_brl_vals = RE_BRL_VAL.findall(cov_block)
        if len(all_brl_vals) != expected_brl_count:
            return None
        if tm is not None:
            total_val = _ptbr_to_scaled_int(tm.group(1))
            if total_val != leaf_sum:
                return None
            return total_val
        for num_str in re.findall(r"\b(\d{1,3}(?:\.\d{3})*,\d{2})\b", cov_block):
            if _ptbr_to_scaled_int(num_str) > leaf_sum:
                return None
        for line in cov_block.splitlines():
            if RE_DOTACAO_CODE_ANY.search(line):
                if re.search(r"\b[34]\.\d\.\d{2}\.00\b", line):
                    continue
                if len(RE_BRL_VAL.findall(line)) != 1:
                    return None
        return leaf_sum if leaf_sum > 0 else None

    vals = [_ptbr_to_scaled_int(v) for v in RE_BRL_VAL.findall(cov_block)]
    if not vals:
        return None
    tm = RE_TOTAL_LINE.search(cov_block)
    if tm is not None:
        return _ptbr_to_scaled_int(tm.group(1))
    inciso_lines = [
        ln for ln in cov_block.splitlines() if re.match(r"^\s*[IVX]+\s*[-–—.)]", ln)
    ]
    if inciso_lines and len(vals) < len(inciso_lines):
        return None
    total = sum(vals)
    return total if total > 0 else None


def _coverage_referenced_articles(cov_header: str) -> set[int]:
    """Return article numbers explicitly referenced in a coverage clause header,
    ignoring external law citations such as 'art. 43, § 1º, da Lei 4.320/1964'."""
    refs: set[int] = set()
    for rm in RE_COV_ART_REF_GROUP.finditer(cov_header):
        tail = cov_header[rm.end() : rm.end() + 55]
        if re.search(r"da\s+lei\b|4\.320|constitui", tail, re.IGNORECASE):
            continue
        for num in re.findall(r"\d+", rm.group(1)):
            refs.add(int(num))
    return refs


def _find_attributed_coverage(
    body_text: str,
    auth_start: int,
    next_auth_art_start: int,
    artigo: int,
    auth_articles: set[int],
) -> tuple[int, int, str] | None:
    """Locate the coverage block attributable to the credit authorized at auth_start."""
    from scripts.parse_norma import RE_ARTIGO_HEAD, RE_COBERTURA_HEAD

    multi_credit = len(auth_articles) > 1
    art_num = artigo // 100 if artigo >= 100 else artigo
    auth_art_nums = {a // 100 if a >= 100 else a for a in auth_articles if a != 0}

    def _cov_slice(abs_start: int) -> tuple[int, int, str]:
        cov_next_art = RE_ARTIGO_HEAD.search(body_text, abs_start + 10)
        abs_end = min(
            cov_next_art.start() if cov_next_art else len(body_text),
            abs_start + 6000,
        )
        return abs_start, abs_end, body_text[abs_start:abs_end]

    for cm in RE_COBERTURA_HEAD.finditer(body_text, auth_start, next_auth_art_start):
        abs_start, abs_end, cov_block = _cov_slice(cm.start())
        header = cov_block[:240]
        ref_arts = _coverage_referenced_articles(header)
        if ref_arts:
            ref_auth = ref_arts & auth_art_nums
            if multi_credit:
                if art_num != 0 and ref_auth == {art_num}:
                    return abs_start, abs_end, cov_block
                continue
            if ref_auth and art_num != 0 and art_num not in ref_auth:
                continue
            return abs_start, abs_end, cov_block
        if multi_credit and re.search(r"\bdos\s+cr[ée]ditos\b", header, re.IGNORECASE):
            continue
        return abs_start, abs_end, cov_block

    if next_auth_art_start < len(body_text) and art_num != 0:
        for cm in RE_COBERTURA_HEAD.finditer(body_text, next_auth_art_start):
            abs_start, abs_end, cov_block = _cov_slice(cm.start())
            ref_arts = _coverage_referenced_articles(cov_block[:240])
            if (ref_arts & auth_art_nums) == {art_num} and len(ref_arts) == 1:
                return abs_start, abs_end, cov_block

    return None


def _extract_creditos_adicionais_legais(
    text: str,
    body_text: str,
    line_starts: list[int],
    artigos_ordem_spans: list[tuple[int, TextSpan]],
) -> list[ParsedCreditoLegal]:
    """Extract additional budget credit authorizations violating CF/88 art. 167, V/VII
    or Lei 4.320/1964 art. 43, § 1º (unlimited credit, missing/delegated/generic source,
    or insufficient declared coverage)."""
    from scripts.parse_norma import (
        RE_ARTIGO_HEAD,
        RE_CREDITO_ANY_SOURCE_WORD,
        RE_CREDITO_ART43_MODALIDADE,
        RE_CREDITO_CURRENCY_VAL,
        RE_CREDITO_DELEGADA_DECRETO,
        RE_CREDITO_DOTACAO_GENERICA,
        RE_CREDITO_EXTRAORDINARIO_CTX,
        RE_CREDITO_LEGAL_AUTH,
        RE_CREDITO_LOA_LIMIT_CTX,
        RE_CREDITO_OCR_TETO_VAL,
        RE_CREDITO_PROIBICAO_CTX,
        RE_CREDITO_VALUE_REF,
        RE_DOTACAO_CODE_ANY,
        RE_LOA_OR_BUDGET_LAW,
        ParsedCreditoLegal,
        _article_at_offset,
        _make_span,
        _ptbr_to_scaled_int,
        _snippet,
    )

    first_art_m = RE_ARTIGO_HEAD.search(body_text)
    preamble = body_text[: first_art_m.start()] if first_art_m else body_text[:1500]
    if RE_LOA_OR_BUDGET_LAW.search(preamble):
        return []

    auth_entries: list[tuple[re.Match[str], int, int]] = []
    for m in RE_CREDITO_LEGAL_AUTH.finditer(body_text):
        ctx_before = body_text[max(0, m.start() - 120) : m.start()]
        if RE_CREDITO_PROIBICAO_CTX.search(ctx_before):
            continue
        if re.search(r'["“][^"”]{0,80}$', ctx_before):
            continue

        next_art_m = RE_ARTIGO_HEAD.search(body_text, m.end())
        art_end = min(
            next_art_m.start() if next_art_m else len(body_text), m.end() + 1200
        )
        art_start = max(0, m.start() - 160)
        prev_art_matches = list(
            RE_ARTIGO_HEAD.finditer(body_text, art_start, m.start())
        )
        if prev_art_matches:
            art_start = prev_art_matches[-1].start()
        auth_entries.append((m, art_start, art_end))

    results: list[ParsedCreditoLegal] = []
    seen_articles: set[int] = set()
    auth_articles = {
        _article_at_offset(artigos_ordem_spans, m.start()) for m, _, _ in auth_entries
    }

    for idx, (m, art_start, art_end) in enumerate(auth_entries):
        art_clause = body_text[art_start:art_end]

        artigo = _article_at_offset(artigos_ordem_spans, m.start())
        if artigo in seen_articles and artigo != 0:
            continue

        if RE_CREDITO_EXTRAORDINARIO_CTX.search(art_clause):
            continue

        if RE_CREDITO_LOA_LIMIT_CTX.search(art_clause):
            continue

        teto_centavos: int | None = None
        has_bound_ref = False
        cur_m = RE_CREDITO_CURRENCY_VAL.search(body_text[m.start() : art_end])
        if cur_m:
            val = _ptbr_to_scaled_int(cur_m.group(1))
            if val > 0:
                teto_centavos = val
        else:
            ocr_m = RE_CREDITO_OCR_TETO_VAL.search(body_text[m.start() : art_end])
            if ocr_m:
                val = _ptbr_to_scaled_int(ocr_m.group(1))
                if val > 0:
                    teto_centavos = val
            elif RE_CREDITO_VALUE_REF.search(art_clause):
                has_bound_ref = True

        next_auth_art_start = len(body_text)
        for _, other_art_start, _ in auth_entries[idx + 1 :]:
            if other_art_start > art_start:
                next_auth_art_start = other_art_start
                break

        local_after = body_text[m.start() : next_auth_art_start]
        after_text = body_text[m.start() :]
        attributed = _find_attributed_coverage(
            body_text, m.start(), next_auth_art_start, artigo, auth_articles
        )
        source_chunks: list[tuple[int, str]] = [(m.start(), local_after)]
        if attributed is not None and attributed[0] >= next_auth_art_start:
            source_chunks.append((attributed[0], attributed[2]))
        has_source_dotacao = any(
            RE_DOTACAO_CODE_ANY.search(chunk) for _, chunk in source_chunks
        )

        def _search_source(
            pat: re.Pattern[str],
            chunks: list[tuple[int, str]] = source_chunks,
        ) -> tuple[int, re.Match[str]] | None:
            for base_off, chunk in chunks:
                hit = pat.search(chunk)
                if hit is not None:
                    return base_off, hit
            return None

        fonte: str | None = None
        cobertura_centavos: int | None = None
        fonte_span: TextSpan | None = None
        motivo = ""

        del_hit = _search_source(RE_CREDITO_DELEGADA_DECRETO)
        if del_hit is not None and not has_source_dotacao:
            del_base, del_m = del_hit
            fonte = "delegadaDecreto"
            fonte_span = _make_span(
                text, line_starts, del_base + del_m.start(), del_base + del_m.end()
            )
            motivo = (
                "Delega integralmente a Decreto a indicação da dotação orçamentária a reduzir "
                "(viola CF/88, art. 167, V e Lei Federal nº 4.320/1964, art. 43, § 1º)"
            )
        elif (
            _search_source(RE_CREDITO_ART43_MODALIDADE) is not None
            or has_source_dotacao
        ):
            fonte = "art43Especificada"
            if teto_centavos is not None:
                if attributed is not None:
                    cov_abs_start, cov_abs_end, cov_block = attributed
                    cov_val = _extract_clean_coverage_centavos(cov_block)
                    if cov_val is not None and cov_val < teto_centavos:
                        cobertura_centavos = cov_val
                        fonte_span = _make_span(
                            text,
                            line_starts,
                            cov_abs_start,
                            min(cov_abs_end, cov_abs_start + 300),
                        )
                        motivo = (
                            "Cobertura orçamentária indicada no art. 43 é inferior ao crédito "
                            "adicional autorizado (viola CF/88, art. 167, V e Lei 4.320/1964, art. 43)"
                        )
            elif not has_bound_ref:
                motivo = (
                    "Autoriza abertura de crédito adicional sem limite monetário "
                    "(crédito ilimitado, viola CF/88, art. 167, VII)"
                )
        elif (gen_hit := _search_source(RE_CREDITO_DOTACAO_GENERICA)) is not None:
            gen_base, gen_m = gen_hit
            fonte = "dotacaoGenerica"
            fonte_span = _make_span(
                text, line_starts, gen_base + gen_m.start(), gen_base + gen_m.end()
            )
            if teto_centavos is None and not has_bound_ref:
                motivo = (
                    "Autoriza crédito adicional sem teto monetário (CF/88, art. 167, VII) "
                    "e indica genericamente dotações sem modalidade do art. 43 da Lei 4.320/1964 (CF/88, art. 167, V)"
                )
            else:
                motivo = (
                    "Indica genericamente dotações sem especificar dotação anulada ou modalidade "
                    "do art. 43 da Lei 4.320/1964 (CF/88, art. 167, V)"
                )
        elif not RE_CREDITO_ANY_SOURCE_WORD.search(after_text):
            fonte = "ausente"
            if teto_centavos is None and not has_bound_ref:
                motivo = (
                    "Autoriza abertura de crédito adicional sem limite monetário (CF/88, art. 167, VII) "
                    "e sem indicação de fonte de recursos do art. 43 da Lei 4.320/1964 (CF/88, art. 167, V)"
                )
            else:
                motivo = (
                    "Autoriza abertura de crédito adicional sem indicação de fonte de recursos "
                    "do art. 43 da Lei 4.320/1964 (CF/88, art. 167, V)"
                )

        if fonte is None:
            continue
        if fonte == "art43Especificada":
            if teto_centavos is not None and cobertura_centavos is None:
                continue
            if teto_centavos is None and has_bound_ref:
                continue

        if teto_centavos is None and has_bound_ref:
            continue

        auth_end = min(art_end, m.end() + 220)
        dot_pos = body_text.find(".", m.end(), auth_end)
        if dot_pos != -1:
            auth_end = dot_pos + 1
        auth_span = _make_span(text, line_starts, art_start, auth_end)
        seen_articles.add(artigo)
        results.append(
            ParsedCreditoLegal(
                artigo=artigo,
                eh_loa=False,
                eh_extraordinario=False,
                teto_centavos=teto_centavos,
                fonte=fonte,
                cobertura_centavos=cobertura_centavos,
                motivo=motivo,
                snippet=_snippet(body_text, art_start, auth_end),
                auth_span=auth_span,
                fonte_span=fonte_span,
            )
        )

    return results
