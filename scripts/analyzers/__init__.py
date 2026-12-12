"""Cohesive detector passes extracted from `scripts/analyze.py`."""

from __future__ import annotations

from scripts.analyzers.colisoes import analyze_repeals_and_collisions
from scripts.analyzers.context import (
    CorpusContext,
    _fmt_brl,
    _fmt_dia,
    _fmt_fine,
    _fmt_money,
    _fmt_pct,
    _hierarquia_lean,
    build_corpus_context,
)
from scripts.analyzers.estrutura import (
    analyze_norma_estrutura,
    analyze_paragrafo_unico_com_numerado,
)
from scripts.analyzers.lrf import analyze_despesa_pessoal_periodo_eleitoral_lrf
from scripts.analyzers.norma_checks import (
    analyze_norma_budget_and_numerals,
    analyze_norma_dates_and_words,
    analyze_norma_substantive,
)
from scripts.analyzers.quorum_e_multas import analyze_fine_ranges, analyze_quorum
from scripts.analyzers.remissoes import (
    analyze_norma_remissoes,
    analyze_remissao_dispositivo_duplicado,
)

__all__ = [
    "CorpusContext",
    "_fmt_brl",
    "_fmt_dia",
    "_fmt_fine",
    "_fmt_money",
    "_fmt_pct",
    "_hierarquia_lean",
    "analyze_despesa_pessoal_periodo_eleitoral_lrf",
    "analyze_fine_ranges",
    "analyze_norma_budget_and_numerals",
    "analyze_norma_dates_and_words",
    "analyze_norma_estrutura",
    "analyze_norma_remissoes",
    "analyze_norma_substantive",
    "analyze_paragrafo_unico_com_numerado",
    "analyze_quorum",
    "analyze_remissao_dispositivo_duplicado",
    "analyze_repeals_and_collisions",
    "build_corpus_context",
]
