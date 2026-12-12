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


class TestCreditoAdicionalLegalidade(unittest.TestCase):
    def _analyze_one(
        self,
        text: str,
        *,
        tipo_sigla: str = "LO",
        numero: str = "9001",
        data: str = "2020-06-10",
        ementa: str = "Dispõe sobre abertura de crédito adicional.",
    ):
        meta = _make_meta(
            int(numero),
            tipo_sigla,
            numero,
            data,
            data_publicacao=data,
            ementa=ementa,
        )
        achados, _ = _run_fixture([(meta, text)])
        return [a for a in achados if a.categoria == "credito_adicional_sem_fonte_ou_ilimitado"]

    def test_unlimited_and_missing_source_detected(self) -> None:
        text = (
            "Art. 52. Fica o Poder Executivo autorizado a abrir créditos suplementares para "
            "atender às despesas decorrentes da implantação deste Plano.\n"
            "Art. 53. Esta Lei entra em vigor na data de sua publicação.\n"
        )
        hits = self._analyze_one(text, numero="4351", data="2011-05-10")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].payload["fonte"], "ausente")
        self.assertIsNone(hits[0].payload["teto_centavos"])
        self.assertEqual(hits[0].artigo, 5200)

    def test_delegated_to_decreto_detected(self) -> None:
        text = (
            "Art. 2º Fica o Chefe do Poder Executivo autorizado a abrir, no corrente exercício, "
            "um Crédito Adicional Especial até o limite de Cr$ 60.000,00 (sessenta mil cruzeiros).\n"
            "Art. 3º O Senhor Prefeito Municipal indicará através de Decreto a redução de "
            "dotação orçamentária até o valor mencionado no artigo anterior.\n"
            "Art. 4º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        hits = self._analyze_one(text, numero="997", data="1973-08-10")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].payload["fonte"], "delegadaDecreto")
        self.assertEqual(hits[0].payload["teto_centavos"], 6000000)

    def test_generic_dotacao_and_unlimited_detected(self) -> None:
        text = (
            "Art. 3º Fica autorizado o Executivo Municipal a abrir o crédito adicional especial "
            "para atender as despesas decorrentes da presente Lei.\n"
            "Parágrafo único. Os recursos para a cobertura do crédito adicional especial serão "
            "advindos de dotações da Secretaria Municipal de Indústria e Comércio.\n"
            "Art. 4º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        hits = self._analyze_one(text, numero="2620", data="1992-08-10")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].payload["fonte"], "dotacaoGenerica")
        self.assertIsNone(hits[0].payload["teto_centavos"])

    def test_insufficient_art43_coverage_detected(self) -> None:
        text = (
            "Art. 1º Fica o Chefe do Poder Executivo autorizado a abrir crédito adicional "
            "suplementar no valor de até R$ 100.000,00 (cem mil reais).\n"
            "Art. 2º Servirá de recurso para a cobertura do crédito de que trata o artigo "
            "anterior, na forma do art. 43, § 1º, inciso III, da Lei Federal nº 4.320/1964, "
            "a redução parcial das seguintes dotações:\n"
            "3.3.90.30.0000 - Material de Consumo R$ 50.000,00\n"
            "3.3.90.39.0000 - Serviços de Terceiros R$ 30.000,00\n"
            "TOTAL R$ 80.000,00\n"
            "Art. 3º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        hits = self._analyze_one(text, numero="9010")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].payload["fonte"], "art43Especificada")
        self.assertEqual(hits[0].payload["teto_centavos"], 10000000)
        self.assertEqual(hits[0].payload["cobertura_centavos"], 8000000)

    def test_negative_controls_produce_zero_findings(self) -> None:
        # 1. Valid credit with ceiling and full art. 43 coverage
        valid_credit = (
            "Art. 1º Fica autorizado o Executivo a abrir crédito adicional suplementar de "
            "R$ 100.000,00 (cem mil reais).\n"
            "Art. 2º Servirá de recurso para a cobertura do crédito, na forma do art. 43, § 1º, "
            "inciso III, da Lei Federal nº 4.320/1964, a redução parcial da dotação:\n"
            "3.3.90.30.0000 - Material de Consumo R$ 100.000,00\n"
            "Art. 3º Vigência.\n"
        )
        self.assertEqual(self._analyze_one(valid_credit, numero="9020"), [])

        # 2. LOA law authorizing supplemental credits up to a percentage
        loa_law = (
            "Estima a receita e fixa a despesa do Município para o exercício de 2024.\n"
            "Art. 5º Fica o Poder Executivo autorizado a abrir créditos adicionais suplementares "
            "até o limite de 20% da despesa fixada.\n"
        )
        self.assertEqual(
            self._analyze_one(
                loa_law,
                numero="9021",
                ementa="Estima a receita e fixa a despesa do Município para o exercício de 2024.",
            ),
            [],
        )

        # 3. LOM excluded by tipo_sigla
        lom_law = (
            "Art. 100. Fica autorizado a abrir créditos suplementares sem fonte.\n"
        )
        self.assertEqual(self._analyze_one(lom_law, tipo_sigla="LOM", numero="1"), [])

        # 4. Extraordinary credit (CF/88 art. 167, § 3º)
        extraordinario = (
            "Art. 1º Fica o Poder Executivo autorizado a abrir crédito adicional extraordinário "
            "para atender despesas decorrentes de calamidade pública.\n"
        )
        self.assertEqual(self._analyze_one(extraordinario, numero="9022"), [])

        # 5. Prohibitive norm echoing CF/88 art. 167, V
        prohibitive = (
            "Art. 10. É vedada a abertura de crédito suplementar ou especial sem prévia "
            "autorização legislativa e sem indicação dos recursos correspondentes.\n"
        )
        self.assertEqual(self._analyze_one(prohibitive, numero="9023"), [])

        # 6. OCR-corrupted dotação code in coverage table must abstain (no false positive)
        ocr_corrupt_cov = (
            "Art. 1º Fica autorizado a abrir crédito adicional suplementar de R$ 140.000,00.\n"
            "Art. 2º Servirá de recurso para a cobertura do crédito, na forma do art. 43, § 1º, "
            "inciso III, da Lei Federal nº 4.320/1964, a redução parcial:\n"
            "3.3.90.397.0000 - Serviços R$ 40.000,00\n"
            "4.4.90.52.0000 - Equipamentos R$ 100.000,00\n"
            "Art. 3º Vigência.\n"
        )
        self.assertEqual(self._analyze_one(ocr_corrupt_cov, numero="9024"), [])

        # 7. Long dotação table (> 4000 chars) before valid Art. 2º funding source
        long_table = "3.3.90.30.0000 - Material de Consumo R$ 1.000,00\n" * 120
        long_credit = (
            "Art. 1º Fica autorizado a abrir crédito adicional suplementar de R$ 120.000,00:\n"
            + long_table
            + "Art. 2º Servirá de recurso para a cobertura do crédito o excesso de arrecadação "
            "na forma do art. 43, § 1º, inciso II, da Lei nº 4.320/1964.\n"
        )
        self.assertEqual(self._analyze_one(long_credit, numero="9025"), [])

    def test_two_credit_law_does_not_cross_attribute_coverage(self) -> None:
        # Both credits funded: Art. 1º via prior-year superávit financeiro, Art. 2º via Art. 3º
        two_credits = (
            "Art. 1º Fica o Poder Executivo autorizado a abrir crédito adicional especial "
            "no valor de R$ 100.000,00 utilizando o superávit financeiro do exercício anterior.\n"
            "Art. 2º Fica o Poder Executivo autorizado a abrir crédito adicional suplementar "
            "no valor de R$ 10.000,00.\n"
            "Art. 3º Servirá de recurso para a cobertura do crédito de que trata o art. 2º "
            "o excesso de arrecadação de R$ 10.000,00.\n"
            "Art. 4º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        self.assertEqual(self._analyze_one(two_credits, numero="9026"), [])

        # When Art. 3º under-covers Art. 2º, only Art. 2º is flagged (not Art. 1º)
        two_credits_short = (
            "Art. 1º Fica o Poder Executivo autorizado a abrir crédito adicional especial "
            "no valor de R$ 100.000,00 utilizando o superávit financeiro do exercício anterior.\n"
            "Art. 2º Fica o Poder Executivo autorizado a abrir crédito adicional suplementar "
            "no valor de R$ 10.000,00.\n"
            "Art. 3º Servirá de recurso para a cobertura do crédito de que trata o art. 2º "
            "o excesso de arrecadação de R$ 8.000,00.\n"
            "Art. 4º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        hits = self._analyze_one(two_credits_short, numero="9027")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].artigo, 200)
        self.assertEqual(hits[0].payload["teto_centavos"], 1000000)
        self.assertEqual(hits[0].payload["cobertura_centavos"], 800000)

        # Joint coverage clause for both arts. 1º e 2º must abstain (no false positive)
        joint_coverage = (
            "Art. 1º Fica o Poder Executivo autorizado a abrir crédito adicional especial "
            "no valor de R$ 50.000,00.\n"
            "Art. 2º Fica o Poder Executivo autorizado a abrir crédito adicional suplementar "
            "no valor de R$ 50.000,00.\n"
            "Art. 3º Servirá de recurso para a cobertura dos créditos de que tratam os arts. "
            "1º e 2º o excesso de arrecadação de R$ 100.000,00.\n"
        )
        self.assertEqual(self._analyze_one(joint_coverage, numero="9028"), [])

        # Two authorization articles followed by separate, explicitly referenced funding articles
        deferred_funding = (
            "Art. 1º Fica o Poder Executivo autorizado a abrir crédito adicional especial "
            "no valor de R$ 100.000,00.\n"
            "Art. 2º Fica o Poder Executivo autorizado a abrir crédito adicional suplementar "
            "no valor de R$ 10.000,00.\n"
            "Art. 3º Servirá de recurso para a cobertura do crédito de que trata o art. 1º "
            "o superávit financeiro de R$ 80.000,00.\n"
            "Art. 4º Servirá de recurso para a cobertura do crédito de que trata o art. 2º "
            "o excesso de arrecadação de R$ 10.000,00.\n"
        )
        hits = self._analyze_one(deferred_funding, numero="9032")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].artigo, 100)
        self.assertEqual(hits[0].payload["fonte"], "art43Especificada")
        self.assertEqual(hits[0].payload["teto_centavos"], 10000000)
        self.assertEqual(hits[0].payload["cobertura_centavos"], 8000000)

    def test_whole_real_cap_not_treated_as_unlimited(self) -> None:
        for idx, cap in enumerate(("R$ 100.000", "R$ 100.000,00", "RS 100.000", "R$ 100.50"), start=9029):
            text = (
                f"Art. 1º Fica o Executivo autorizado a abrir crédito especial até {cap}.\n"
                "Art. 2º Servirá de recurso para a cobertura do crédito o superávit financeiro "
                "no valor de R$ 100.000,00.\n"
                "Art. 3º Esta Lei entra em vigor na data de sua publicação.\n"
            )
            self.assertEqual(self._analyze_one(text, numero=str(idx)), [], f"unexpected hit for {cap}")

    def test_deadline_not_parsed_as_whole_real_cap(self) -> None:
        text = (
            "Art. 1º Fica o Executivo autorizado a abrir créditos suplementares até o dia "
            "31 de dezembro, com recursos de superávit financeiro.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        hits = self._analyze_one(text, numero="9033")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].payload["fonte"], "art43Especificada")
        self.assertIsNone(hits[0].payload["teto_centavos"])

    def test_gen_lean_renders_all_four_fonte_variants(self) -> None:
        cases = [
            (
                "4351",
                "2011-05-10",
                "Art. 52. Fica o Poder Executivo autorizado a abrir créditos suplementares para "
                "atender às despesas decorrentes da implantação deste Plano.\n"
                "Art. 53. Vigência.\n",
                "tetoCentavos := none, fonte := .ausente",
            ),
            (
                "997",
                "1973-08-10",
                "Art. 2º Fica o Chefe do Poder Executivo autorizado a abrir um Crédito Adicional "
                "Especial até o limite de Cr$ 60.000,00.\n"
                "Art. 3º O Prefeito indicará através de Decreto a redução de dotação orçamentária.\n",
                "tetoCentavos := (some 6000000), fonte := .delegadaDecreto",
            ),
            (
                "2620",
                "1992-08-10",
                "Art. 3º Fica autorizado o Executivo Municipal a abrir o crédito adicional especial "
                "para atender as despesas decorrentes da presente Lei.\n"
                "Parágrafo único. Os recursos para a cobertura do crédito serão advindos de "
                "dotações da Secretaria Municipal de Indústria e Comércio.\n",
                "tetoCentavos := none, fonte := .dotacaoGenerica",
            ),
            (
                "9010",
                "2020-06-10",
                "Art. 1º Fica o Chefe do Poder Executivo autorizado a abrir crédito adicional "
                "suplementar no valor de até R$ 100.000,00.\n"
                "Art. 2º Servirá de recurso para a cobertura do crédito, na forma do art. 43, "
                "§ 1º, inciso III, da Lei Federal nº 4.320/1964, a redução parcial:\n"
                "3.3.90.30.0000 - Material de Consumo R$ 50.000,00\n"
                "3.3.90.39.0000 - Serviços R$ 30.000,00\n"
                "TOTAL R$ 80.000,00\n",
                "tetoCentavos := (some 10000000), fonte := (.art43Especificada 8000000)",
            ),
        ]
        items = []
        expected_tokens = []
        for idx, (num, dt, text, token) in enumerate(cases, start=1):
            hits = self._analyze_one(text, numero=num, data=dt)
            self.assertEqual(len(hits), 1)
            finding = hits[0]
            finding.id = f"CREDLEG-{idx:05d}"
            finding.teorema = f"cred_leg_variant_{idx}"
            items.append(asdict(finding))
            expected_tokens.append(token)
        content, count = _render_module("CreditoLegTest", items)
        self.assertEqual(count, 4)
        for token in expected_tokens:
            self.assertIn(token, content)


if __name__ == "__main__":
    unittest.main()
