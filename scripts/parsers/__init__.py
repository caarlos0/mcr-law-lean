"""Focused parser pass modules for scripts/parse_norma.py."""

from __future__ import annotations

from scripts.parsers.anexos import (
    _canonical_anexo_id,
    _extract_anexos_info,
    _is_inside_quoted_amendment,
)
from scripts.parsers.creditos import (
    _coverage_referenced_articles,
    _extract_clean_coverage_centavos,
    _extract_creditos_adicionais_legais,
    _find_attributed_coverage,
)
from scripts.parsers.delegacao import (
    _clause_subdivision,
    _delegation_clause_bounds,
    _extract_cross_article_refs,
    _extract_delegacoes_decreto,
    _has_linked_fine_range,
    decode_delegation_clause_strict,
)
from scripts.parsers.multas import (
    _extract_article_fine_ranges,
    _extract_fine_ranges_from_clause,
    _extract_liable_party,
    _extract_offense_ref,
    _extract_qualifiers,
    _is_wrapped_child_heading,
    _normalize_fine_unit,
    _parse_scaled_amount,
    _recover_mixed_case_incisos,
    _split_subclauses,
    _subclause_starts,
)
from scripts.parsers.remissoes import (
    _clause_bounds,
    _extract_acoes_dispositivo,
    _extract_vigencia_clause,
    _harvest_remissoes_dispositivo,
    _norm_roman_ocr,
    _parse_dispositivo_canonico,
)
from scripts.parsers.salario_minimo import (
    decode_sm_multiplier_bps_strict,
    is_sm_indexation_clause_strict,
)

__all__ = [
    "_canonical_anexo_id",
    "_clause_bounds",
    "_clause_subdivision",
    "_coverage_referenced_articles",
    "_delegation_clause_bounds",
    "_extract_acoes_dispositivo",
    "_extract_anexos_info",
    "_extract_article_fine_ranges",
    "_extract_clean_coverage_centavos",
    "_extract_creditos_adicionais_legais",
    "_extract_cross_article_refs",
    "_extract_delegacoes_decreto",
    "_extract_fine_ranges_from_clause",
    "_extract_liable_party",
    "_extract_offense_ref",
    "_extract_qualifiers",
    "_extract_vigencia_clause",
    "_find_attributed_coverage",
    "_harvest_remissoes_dispositivo",
    "_has_linked_fine_range",
    "_is_inside_quoted_amendment",
    "_is_wrapped_child_heading",
    "_norm_roman_ocr",
    "_normalize_fine_unit",
    "_parse_dispositivo_canonico",
    "_parse_scaled_amount",
    "_recover_mixed_case_incisos",
    "_split_subclauses",
    "_subclause_starts",
    "decode_delegation_clause_strict",
    "decode_sm_multiplier_bps_strict",
    "is_sm_indexation_clause_strict",
]
