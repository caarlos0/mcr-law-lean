"""Unit tests for the BrLaw Python pipeline."""

from __future__ import annotations

import csv
from dataclasses import asdict
import hashlib
from html import unescape as html_unescape
from html.parser import HTMLParser
import json
import os
import re
import select
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import unittest
import warnings
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

from scripts.analyze import (
    EVIDENCIA_VALUES,
    analyze_corpus,
    canonical_catalog_record,
    catalog_record_evidence,
    decode_brl_value_strict,
    decode_delegation_clause_strict,
    decode_device_citation_strict,
    decode_fixed_vigencia_clause_strict,
    decode_repeated_word_pair_strict,
    decode_signature_date_strict,
    decode_sm_multiplier_bps_strict,
    decode_written_date_dia_strict,
    is_generic_repeal_clause_strict,
    is_sanction_formula_strict,
    is_sm_indexation_clause_strict,
    resolve_catalog_evidence,
    resolve_quorum_config_evidence,
    resolve_vote_evidence,
    verify_coexistencia_paragrafo_unico_strict,
    verify_duplicado_recorte_strict,
    verify_paragrafo_unico_numerado_strict,
    verify_salto_recorte_strict,
    violates_lrf_art21,
    write_results,
)
from scripts.categorize import categorize_law
from scripts.desig import (
    decode_alinea,
    decode_artigo,
    decode_inciso,
    decode_paragrafo,
    encode_alinea,
    encode_artigo,
    encode_inciso,
    encode_paragrafo,
    is_canonical_roman,
    roman_to_int,
)
from scripts.extract_text import has_ocr_noise, is_placeholder_text, looks_like_bad_ocr
from scripts.gen_lean import _render_module, generate_lean
from scripts.gen_site import (
    CATEGORY_META,
    EVIDENCE_META,
    SITE_APP_JS_PATH,
    SITE_DESCRIPTION,
    SITE_NAME,
    SITE_SOCIAL_IMAGE_ALT,
    SITE_SOCIAL_IMAGE_HEIGHT,
    SITE_SOCIAL_IMAGE_URL,
    SITE_SOCIAL_IMAGE_WIDTH,
    SITE_STYLES_PATH,
    SITE_TITLE,
    SITE_URL,
    _compact_evidence,
    _evidence_snapshot_fingerprint,
    _extract_theme_bg_colors,
    _fnv1a32,
    _index_lean_theorems,
    generate_catalog_assets,
    generate_site,
)
from scripts.text_quality import SCORE_VERSION, score_text_quality
from scripts.legislaturas import (
    DATE_OVERRIDES,
    OFFICIAL_LEGISLATURAS,
    OFFICIAL_PREFEITOS,
    PREFEITURA_PREFEITOS_SOURCE_URL,
    SAPL_LEGISLATURAS_CAPTURED_AT,
    SAPL_LEGISLATURAS_SOURCE_URL,
    DateOverride,
    Legislatura,
    PrefeitoMandato,
    assign_legislatura,
    backfill_legislature_mayors,
    compute_legislature_aggregates,
    parse_strict_iso_date,
    prefeitos_for_interval,
    resolve_origin_law_ids,
    validate_legislaturas,
    validate_prefeitos,
)
from scripts.parse_norma import parse_norma_text
from scripts.run_mcr import emit_and_verify_outputs, extract_corpus_texts
from scripts.sources.sapl import NormaMeta, save_catalog, save_votacoes_cache
from scripts.urn import build_urn
from tests._fixtures import (
    EXPECTED_CATEGORIES,
    _HeadParser,
    _TIPO_INFO,
    _build_negative_control_cases,
    _extract_css_block,
    _load_generated_site,
    _make_meta,
    _normalize_html_ws,
    _parse_data_js_payload,
    _resolve_site_asset_path,
    _run_fixture,
)


class TestRemissaoDispositivoDuplicado(unittest.TestCase):
    """Parser, analyzer, generator, and Lean 4 kernel tests for remissao_dispositivo_duplicado."""

    def test_parser_harvests_explicit_and_named_device_citations(self) -> None:
        text = (
            "LEI Nº 100/2024\n"
            "Ementa: Altera o art. 2º desta Lei.\n"
            "Art. 1º Aplica-se o disposto no art. 2º desta Lei.\n"
            "Art. 2º Observa-se o § 1º do art. 3º da Lei nº 10/2010.\n"
            "Art. 3º Cumpre-se o parágrafo único do art. 4º desta Lei.\n"
            "Art. 4º Segue-se o inciso II do art. 5º da Lei Complementar nº 20/2015.\n"
            "Art. 5º Aplica-se a alínea \"a\" do inciso I do § 2º do art. 6º desta Lei.\n"
            "Art. 6º Fica alterado o art. 2º desta Lei.\n"
            "Art. 7º Revoga-se o art. 2º da Lei nº 10/2010.\n"
            "Art. 8º Aplica-se o primeiro art. 2º desta Lei.\n"
            "Art. 9º Conforme art. 2º, sem qualificador de norma.\n"
            "Art. 10. Aplica-se o § 1º deste artigo.\n"
            "Art. 11. Seguem os arts. 2º e 3º desta Lei.\n"
            "Art. 12. \"Art. 99. Citação dentro de redação citada no art. 2º desta Lei.\"\n"
        )
        parsed = parse_norma_text(text)
        cits = parsed.remissoes_dispositivo
        got = [
            (c.modo, c.artigo, c.paragrafo, c.inciso, c.alinea, c.target_tipo, c.target_numero, c.target_ano)
            for c in cits
        ]
        self.assertEqual(
            got,
            [
                ("interna_explicita", 200, 0, 0, 0, "", "", 0),
                ("nomeada", 300, 100, 0, 0, "LO", "10", 2010),
                ("interna_explicita", 400, 1, 0, 0, "", "", 0),
                ("nomeada", 500, 0, 200, 0, "LC", "20", 2015),
                ("interna_explicita", 600, 200, 100, 100, "", "", 0),
            ],
        )

    def test_analyzer_all_depths_modes_and_deduplication(self) -> None:
        alvo_meta = _make_meta(8101, "LO", "10", "2010-05-10", data_publicacao="2010-05-11")
        alvo_text = (
            "Art. 1º Regras gerais.\n"
            "Art. 2º Caput com incisos duplicados:\n"
            "I - primeiro inciso;\n"
            "II - segundo inciso A;\n"
            "II - segundo inciso B.\n"
            "Art. 3º Artigo com alínea duplicada:\n"
            "I - inciso único:\n"
            "a) primeira alínea A;\n"
            "a) segunda alínea A.\n"
        )
        origem_meta = _make_meta(8102, "LO", "20", "2024-06-15", data_publicacao="2024-06-16")
        origem_text = (
            "Art. 1º Aplica-se o inciso II do art. 2º da Lei nº 10/2010 e também a alínea \"a\" do inciso I do art. 3º da Lei nº 10/2010.\n"
            "Art. 2º Reitera-se o inciso II do art. 2º da Lei nº 10/2010.\n"
            "Art. 3º Observa-se o § 1º do art. 4º da Lei nº 20/2024 e o parágrafo único do art. 5º desta Lei.\n"
            "Art. 4º Artigo com parágrafo duplicado.\n"
            "§ 1º Primeiro parágrafo um.\n"
            "§ 1º Segundo parágrafo um.\n"
            "Art. 5º Artigo com parágrafo único duplicado.\n"
            "Parágrafo único. Primeiro parágrafo único.\n"
            "Parágrafo único. Segundo parágrafo único.\n"
        )
        achados, _ = _run_fixture([(alvo_meta, alvo_text), (origem_meta, origem_text)])
        found = [a for a in achados if a.categoria == "remissao_dispositivo_duplicado"]
        summary = sorted(
            (
                a.payload["modo"],
                a.norma_alvo,
                a.payload["caminho"]["artigo"],
                a.payload["caminho"]["paragrafo"],
                a.payload["caminho"]["inciso"],
                a.payload["caminho"]["alinea"],
                a.extracao,
                a.grau,
            )
            for a in found
        )
        self.assertEqual(
            summary,
            [
                ("externa", "LO 10/2010", 200, 0, 200, 0, "verificada_no_kernel", "provavel"),
                ("externa", "LO 10/2010", 300, 0, 100, 100, "verificada_no_kernel", "provavel"),
                ("interna_explicita", "LO 20/2024", 500, 1, 0, 0, "verificada_no_kernel", "provavel"),
                ("interna_nomeada", "LO 20/2024", 400, 100, 0, 0, "verificada_no_kernel", "provavel"),
            ],
        )

    def test_analyzer_negative_controls_no_false_positives(self) -> None:
        # 1) Unique target
        m1 = _make_meta(8201, "LO", "101", "2024-06-15", data_publicacao="2024-06-16")
        t1 = "Art. 1º Aplica-se o art. 2º desta Lei.\nArt. 2º Regra única.\nArt. 3º Outra regra.\n"
        # 2) One of two occurrences revoked
        m2 = _make_meta(8202, "LO", "102", "2024-06-15", data_publicacao="2024-06-16")
        t2 = (
            "Art. 1º Aplica-se o art. 2º desta Lei.\n"
            "Art. 2º Primeira regra. (Revogado pela Lei nº 500/2024)\n"
            "Art. 2º Segunda regra ativa.\n"
        )
        # 3) Distinct parents (§ 1º in Art. 2º and § 1º in Art. 3º; I in caput vs I in § 1º)
        m3 = _make_meta(8203, "LO", "103", "2024-06-15", data_publicacao="2024-06-16")
        t3 = (
            "Art. 1º Aplica-se o § 1º do art. 2º desta Lei e o inciso I do art. 2º desta Lei.\n"
            "Art. 2º Caput.\n"
            "I - inciso do caput.\n"
            "§ 1º Parágrafo de art 2:\n"
            "I - inciso do parágrafo.\n"
            "Art. 3º Outro artigo.\n"
            "§ 1º Parágrafo de art 3.\n"
        )
        # 4) Suffixed article (Art. 2º vs Art. 2º-A)
        m4 = _make_meta(8204, "LO", "104", "2024-06-15", data_publicacao="2024-06-16")
        t4 = (
            "Art. 1º Aplica-se o art. 2º desta Lei.\n"
            "Art. 2º Regra base.\n"
            "Art. 2º-A Regra acrescida.\n"
        )
        # 5) Ambiguous parent: two active Art. 2º when citing § 1º do art. 2º
        m5 = _make_meta(8205, "LO", "105", "2024-06-15", data_publicacao="2024-06-16")
        t5 = (
            "Art. 1º Aplica-se o § 1º do art. 2º desta Lei.\n"
            "Art. 2º Primeiro art. 2º.\n"
            "§ 1º Único § 1º do primeiro art. 2º.\n"
            "Art. 2º Segundo art. 2º.\n"
            "§ 1º Único § 1º do segundo art. 2º.\n"
        )
        # 6) Target law wholly revoked or enacted after source
        m6_tgt_rev = _make_meta(8206, "LO", "106", "2010-01-10", data_publicacao="2010-01-11")
        t6_tgt_rev = "Art. 1º Um.\nArt. 2º A.\nArt. 2º B.\n"
        m6_repealer = _make_meta(8207, "LO", "107", "2015-01-10", data_publicacao="2015-01-11")
        t6_repealer = "Art. 1º Fica revogada a Lei nº 106/2010.\n"
        m6_future = _make_meta(8208, "LO", "108", "2025-01-10", data_publicacao="2025-01-11")
        t6_future = "Art. 1º Um.\nArt. 2º A.\nArt. 2º B.\n"
        m6_src = _make_meta(8209, "LO", "109", "2020-01-10", data_publicacao="2020-01-11")
        t6_src = (
            "Art. 1º Aplica-se o art. 2º da Lei nº 106/2010 e o art. 2º da Lei nº 108/2025.\n"
        )

        achados, _ = _run_fixture(
            [
                (m1, t1),
                (m2, t2),
                (m3, t3),
                (m4, t4),
                (m5, t5),
                (m6_tgt_rev, t6_tgt_rev),
                (m6_repealer, t6_repealer),
                (m6_future, t6_future),
                (m6_src, t6_src),
            ]
        )
        found = [a for a in achados if a.categoria == "remissao_dispositivo_duplicado"]
        self.assertEqual(found, [])

    def test_analyzer_rejects_non_lean_whitespace_and_da_mesma_lei(self) -> None:
        # 1) Page-break form feed (\f) and narrow no-break space (\u202f) fail strict decoding just like Lean.
        self.assertIsNone(decode_device_citation_strict("art. 2º\f\n desta Lei"))
        self.assertIsNone(decode_device_citation_strict("art. 2º\u202fdesta Lei"))
        self.assertIsNone(decode_device_citation_strict("art. 2º da mesma Lei"))

        m_ff = _make_meta(8210, "LO", "110", "2024-06-15", data_publicacao="2024-06-16")
        t_ff = (
            "Art. 1º Aplica-se o art. 2º\f\n desta Lei e o art. 2º\u202fdesta Lei.\n"
            "Art. 2º Primeira regra.\n"
            "Art. 2º Segunda regra.\n"
        )
        ach_ff, _ = _run_fixture([(m_ff, t_ff)])
        self.assertEqual([a for a in ach_ff if a.categoria == "remissao_dispositivo_duplicado"], [])

        # Control: the identical fixture with an ordinary space emits a verified finding.
        t_sp = (
            "Art. 1º Aplica-se o art. 2º desta Lei.\n"
            "Art. 2º Primeira regra.\n"
            "Art. 2º Segunda regra.\n"
        )
        ach_sp, _ = _run_fixture([(m_ff, t_sp)])
        self.assertEqual(len([a for a in ach_sp if a.categoria == "remissao_dispositivo_duplicado"]), 1)

        # 2) Two-law negative control: `da mesma Lei` refers back to LO 10/2010 (unique Art. 2º), not LO 11/2024.
        m_10 = _make_meta(8211, "LO", "10", "2010-05-10", data_publicacao="2010-05-11")
        t_10 = "Art. 1º Regra 1.\nArt. 2º Regra única na LO 10.\n"
        m_11 = _make_meta(8212, "LO", "11", "2024-06-15", data_publicacao="2024-06-16")
        t_11 = (
            "Art. 1º Aplica-se o art. 1º da Lei nº 10/2010 e o art. 2º da mesma Lei.\n"
            "Art. 2º Primeira regra na LO 11.\n"
            "Art. 2º Segunda regra na LO 11.\n"
        )
        ach_mesma, _ = _run_fixture([(m_10, t_10), (m_11, t_11)])
        self.assertEqual([a for a in ach_mesma if a.categoria == "remissao_dispositivo_duplicado"], [])

    def test_gen_lean_rejects_unverified_fallback_and_tampered_evidence(self) -> None:
        m = _make_meta(8301, "LO", "301", "2024-06-15", data_publicacao="2024-06-16")
        t = (
            "Art. 1º Aplica-se o art. 2º desta Lei.\n"
            "Art. 2º Primeira regra.\n"
            "Art. 2º Segunda regra.\n"
        )
        achados, _ = _run_fixture([(m, t)])
        item = next(a for a in achados if a.categoria == "remissao_dispositivo_duplicado")
        raw = asdict(item)
        raw["id"] = "RD-00001"
        raw["teorema"] = "rd_00001"

        fallback = json.loads(json.dumps(raw))
        fallback["extracao"] = "nao_verificada"
        with self.assertRaises(ValueError):
            _render_module("FallbackBlocked", [fallback])

        bad_pos = json.loads(json.dumps(raw))
        bad_pos["payload"]["pos2"] = bad_pos["payload"]["pos1"]
        with self.assertRaises(ValueError):
            _render_module("BadPosBlocked", [bad_pos])


if __name__ == "__main__":
    unittest.main()
