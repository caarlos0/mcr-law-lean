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


class TestFineRangeConflicts(unittest.TestCase):
    @staticmethod
    def _meta(source_id: int, tipo_sigla: str, numero: str, ano: int, data: str) -> NormaMeta:
        tipo_id = 2 if tipo_sigla == "LC" else 1
        tipo_desc = "Lei Complementar" if tipo_sigla == "LC" else "Lei Ordinária"
        return NormaMeta(
            urn=build_urn("M", tipo_sigla, data, numero, estado="Paraná", municipio="Marechal Cândido Rondon"),
            source_id=source_id,
            tipo_id=tipo_id,
            tipo_sigla=tipo_sigla,
            tipo_descricao=tipo_desc,
            numero=numero,
            ano=ano,
            data=data,
            data_publicacao=data,
            ementa=f"Norma {tipo_sigla} {numero}/{ano}",
            url_norma=f"https://sapl.marechalcandidorondon.pr.leg.br/norma/{source_id}",
            url_pdf=None,
        )

    def test_parse_supported_forms_offsets_and_rejections(self) -> None:
        text = (
            "Art. 10. Pela infração ao art. 5º desta Lei, aplicável ao proprietário, "
            "multa de R$ 100,50 a R$ 1.500,00.\n"
            "§ 1º Pela infração ao art. 5º desta Lei, aplicável à pessoa jurídica:\n"
            "I - multa entre 10 e 50 UFMs;\n"
            "II - em caso de reincidência, multa com mínimo de 5,25 e máximo de 20,5 VR.\n"
            "Art. 11. Rejeições e não junção de subitens:\n"
            "I - disposições:\n"
            "a) multa de R$ 100,00\n"
            "b) a R$ 500,00.\n"
            "II - multa de R$ 100,00 a 50 UFM.\n"
            "III - multa de 10 a 50.\n"
            "IV - multa de 10% a 50%.\n"
            "V - multa de 10 a 50 por cento.\n"
            "VI - multa de R$ 500,00.\n"
            "VII - parcelamento de multa de R$ 100,00 a R$ 500,00 em 2 a 6 parcelas.\n"
            "VIII - multa de R$ 100.50 a R$ 500,00.\n"
            "IX - multa de 10,123 a 20 UFM.\n"
            "Art. 12. O art. 9º da Lei nº 10/2010 passa a vigorar com a seguinte redação:\n"
            "\"Art. 9º Multa de R$ 900,00 a R$ 100,00.\"\n"
        )
        parsed = parse_norma_text(text)
        self.assertEqual(len(parsed.faixas_multa), 3)

        r0, r1, r2 = parsed.faixas_multa
        # Caput BRL range
        self.assertEqual((r0.artigo, r0.paragrafo, r0.inciso), (1000, 0, 0))
        self.assertEqual((r0.min_value, r0.max_value, r0.unit), (10050, 150000, "BRL"))
        self.assertEqual(text[r0.range_start : r0.range_end], r0.raw_range)
        self.assertEqual(r0.start_line, 1)
        self.assertEqual(r0.end_line, 1)
        self.assertIn(r0.raw_range, text[r0.clause_start : r0.clause_end])
        self.assertEqual(r0.offense_ref, {"scope": "self", "artigo": 500, "paragrafo": 0, "inciso": 0})
        self.assertEqual(r0.liable_party, "proprietario")
        self.assertEqual(r0.qualifiers, [])

        # Paragraph 1, Inciso I (UFM)
        self.assertEqual((r1.artigo, r1.paragrafo, r1.inciso), (1000, 100, 100))
        self.assertEqual((r1.min_value, r1.max_value, r1.unit), (1000, 5000, "UFM"))
        self.assertEqual(text[r1.range_start : r1.range_end], r1.raw_range)
        self.assertEqual(r1.start_line, 3)
        self.assertEqual(r1.end_line, 3)

        # Paragraph 1, Inciso II (VR + min/max + qualifier)
        self.assertEqual((r2.artigo, r2.paragrafo, r2.inciso), (1000, 100, 200))
        self.assertEqual((r2.min_value, r2.max_value, r2.unit), (525, 2050, "VR"))
        self.assertEqual(text[r2.range_start : r2.range_end], r2.raw_range)
        self.assertEqual(r2.start_line, 4)
        self.assertEqual(r2.end_line, 4)
        self.assertEqual(r2.qualifiers, ["reincidencia"])

    def test_inverted_incompatible_compatible_controls_and_lean_gen(self) -> None:
        lc_base = self._meta(100, "LC", "100", 2020, "2020-05-10")
        lc_conflict = self._meta(101, "LC", "101", 2021, "2021-06-15")
        lc_touch_and_controls = self._meta(102, "LC", "102", 2022, "2022-07-20")
        lc_old_repealed = self._meta(103, "LC", "103", 2015, "2015-03-01")
        lc_superseded = self._meta(104, "LC", "104", 2018, "2018-04-01")
        lc_amender = self._meta(105, "LC", "105", 2023, "2023-01-10")

        # LC 100: defines base offense Art. 5 + inverted fine range in Art. 6 (not sorted, excluded from pair checks)
        text_base = (
            "Art. 5º Proibição de descarte irregular.\n"
            "Parágrafo único. Pela infração ao art. 5º desta Lei, aplicável ao proprietário, "
            "multa de 10 a 20 UFM.\n"
            "Art. 6º Pela infração ao art. 5º desta Lei, aplicável ao proprietário, "
            "multa de 80 a 30 UFM.\n"
        )
        # LC 101: disjoint fine range for same offense (Art. 5 of LC 100/2020), same unit (UFM), same liable party
        text_conflict = (
            "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 100/2020, aplicável ao proprietário, "
            "multa de 30 até 60 UFM.\n"
        )
        # LC 102: touching range (20..25 UFM -> compatible with 10..20 UFM; disjoint with 30..60 UFM)
        # + negative controls: different liable party, different unit, different qualifier, ambiguous offense
        text_controls = (
            "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 100/2020, aplicável ao proprietário, "
            "multa de 20 a 25 UFM.\n"
            "Art. 2º Pela infração ao art. 5º da Lei Complementar nº 100/2020, aplicável à pessoa jurídica, "
            "multa de 200 a 300 UFM.\n"
            "Art. 3º Pela infração ao art. 5º da Lei Complementar nº 100/2020, aplicável ao proprietário, "
            "multa de R$ 500,00 a R$ 1.000,00.\n"
            "Art. 4º Em caso de reincidência na infração ao art. 5º da Lei Complementar nº 100/2020, "
            "aplicável ao proprietário, multa de 100 a 200 UFM.\n"
            "Art. 5º Pela infração às normas ambientais, aplicável ao proprietário, "
            "multa de 500 a 900 UFM.\n"
            "Art. 6º Pela infração aos arts. 5º e 6º da Lei Complementar nº 100/2020, aplicável ao proprietário, "
            "multa de 500 a 900 UFM.\n"
        )
        # LC 103: repealed norm (historical version control — must not conflict)
        text_old_repealed = (
            "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 100/2020, aplicável ao proprietário, "
            "multa de 400 a 500 UFM.\n"
        )
        # LC 104: Art. 1 superseded by LC 105 (historical version control — must not conflict)
        text_superseded = (
            "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 100/2020, aplicável ao proprietário, "
            "multa de 700 a 800 UFM.\n"
        )
        # LC 105: repeals LC 103 and supersedes Art. 1 of LC 104
        text_amender = (
            "Art. 1º Fica revogada, na íntegra, a Lei Complementar nº 103/2015.\n"
            "Art. 2º O art. 1º da Lei Complementar nº 104/2018 passa a vigorar com a seguinte redação:\n"
            "\"Art. 1º Sem penalidade pecuniária.\"\n"
        )

        catalog = [lc_base, lc_conflict, lc_touch_and_controls, lc_old_repealed, lc_superseded, lc_amender]
        parsed = {
            lc_base.urn: parse_norma_text(text_base),
            lc_conflict.urn: parse_norma_text(text_conflict),
            lc_touch_and_controls.urn: parse_norma_text(text_controls),
            lc_old_repealed.urn: parse_norma_text(text_old_repealed),
            lc_superseded.urn: parse_norma_text(text_superseded),
            lc_amender.urn: parse_norma_text(text_amender),
        }

        achados, summary = analyze_corpus(catalog, parsed)
        inv = [a for a in achados if a.categoria == "multa_faixa_invertida"]
        inc = [a for a in achados if a.categoria == "multa_faixas_incompativeis"]

        # Exactly 1 inverted range (80..30 UFM)
        self.assertEqual(len(inv), 1)
        self.assertEqual(inv[0].grau, "certo")
        self.assertEqual(inv[0].payload["min_value"], 8000)
        self.assertEqual(inv[0].payload["max_value"], 3000)

        # Matched group has 3 operative ordered ranges: [10..20], [30..60], [20..25]
        # Pairs: (10..20, 30..60) disjoint, (10..20, 20..25) touching=compatible, (30..60, 20..25) disjoint
        # -> 2 incompatible findings, 1 compatible pair; controls & historical versions excluded!
        self.assertEqual(len(inc), 2)
        for a in inc:
            self.assertEqual(a.grau, "provavel")

        fine_audit = summary["faixas_multa"]
        self.assertEqual(fine_audit["inverted_ranges"], 1)
        self.assertEqual(fine_audit["checked_pairs"], 3)
        self.assertEqual(fine_audit["compatible_pairs"], 1)
        self.assertEqual(fine_audit["incompatible_pairs"], 2)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(achados, summary, out_dir)
            self.assertTrue((out_dir / "faixas_multa.json").exists())

            n = generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            # Passing witnesses must NOT inflate finding theorem count
            self.assertEqual(n, len(achados))

            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertIn(
                "BrLaw.Evidencia.FaixaMultaInvertidaExtraidaConfere",
                lean_code,
            )
            self.assertIn("8000 3000 .ufm := by decide +kernel", lean_code)
            self.assertIn("BrLaw.Regras.faixasCompativeis", lean_code)

            witness_file = root / "BrLaw" / "Achados" / "McrFaixas.lean"
            self.assertTrue(witness_file.exists())
            witness_code = witness_file.read_text(encoding="utf-8")
            self.assertIn("BrLaw.Regras.faixaOrdenada 1000 2000 = true := by decide +kernel", witness_code)
            self.assertIn("BrLaw.Regras.faixasCompativeis 1000 2000 2000 2500 = true := by decide +kernel", witness_code)

            achados_root = (root / "BrLaw" / "Achados.lean").read_text(encoding="utf-8")
            self.assertIn("import BrLaw.Achados.McrFaixas", achados_root)

            site_rows = generate_site(out_dir, root / "docs" / "index.html")
            # Dashboard findings stay problem-only
            self.assertEqual(site_rows, len(achados))
            site = _load_generated_site(root / "docs" / "index.html")
            payload_text = json.dumps(site["payload"], ensure_ascii=False)
            self.assertIn("multa_faixa_invertida", payload_text)
            self.assertIn("multa_faixas_incompativeis", payload_text)

    def test_charging_basis_qualifiers_not_collapsed(self) -> None:
        lc_animal = self._meta(200, "LC", "200", 2020, "2020-05-10")
        lc_evento = self._meta(201, "LC", "201", 2021, "2021-06-15")
        lc_animal_conflict = self._meta(202, "LC", "202", 2022, "2022-07-20")

        text_animal = (
            "Art. 5º Proibição de maus-tratos.\n"
            "Art. 6º Pela infração ao art. 5º desta Lei, aplicável ao proprietário, "
            "multa de 10 a 20 UFM por animal.\n"
        )
        text_evento = (
            "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 200/2020, aplicável ao proprietário, "
            "multa de 30 a 40 UFM por evento.\n"
        )
        text_animal_conflict = (
            "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 200/2020, aplicável ao proprietário, "
            "multa de 30 a 40 UFM por animal.\n"
        )

        p_animal = parse_norma_text(text_animal)
        p_evento = parse_norma_text(text_evento)
        p_animal_conflict = parse_norma_text(text_animal_conflict)
        p_unidade = parse_norma_text("Art. 1º Multa de 10 a 20 UFM por unidade.\n")

        self.assertEqual(p_animal.faixas_multa[0].qualifiers, ["por_animal"])
        self.assertEqual(p_evento.faixas_multa[0].qualifiers, ["por_evento"])
        self.assertEqual(p_unidade.faixas_multa[0].qualifiers, ["por_unidade"])

        achados_diff, summary_diff = analyze_corpus(
            [lc_animal, lc_evento],
            {lc_animal.urn: p_animal, lc_evento.urn: p_evento},
        )
        inc_diff = [a for a in achados_diff if a.categoria == "multa_faixas_incompativeis"]
        self.assertEqual(inc_diff, [])
        diff_ranges = summary_diff["faixas_multa"]["ranges"]
        self.assertEqual(len(diff_ranges), 2)
        self.assertTrue(all(r["operative"] for r in diff_ranges))
        self.assertEqual(summary_diff["faixas_multa"]["checked_pairs"], 0)
        self.assertEqual(summary_diff["faixas_multa"]["incompatible_pairs"], 0)

        achados_same, summary_same = analyze_corpus(
            [lc_animal, lc_animal_conflict],
            {lc_animal.urn: p_animal, lc_animal_conflict.urn: p_animal_conflict},
        )
        inc_same = [a for a in achados_same if a.categoria == "multa_faixas_incompativeis"]
        self.assertEqual(len(inc_same), 1)
        same_ranges = summary_same["faixas_multa"]["ranges"]
        self.assertEqual(len(same_ranges), 2)
        self.assertTrue(all(r["operative"] for r in same_ranges))
        self.assertEqual(summary_same["faixas_multa"]["checked_pairs"], 1)
        self.assertEqual(summary_same["faixas_multa"]["incompatible_pairs"], 1)

    def test_repealed_child_paragraph_does_not_suppress_caput_inversion(self) -> None:
        lc = self._meta(210, "LC", "210", 2020, "2020-05-10")
        text = "Art. 1º Multa de 80 a 30 UFM.\n§ 1º (Revogado).\n"
        parsed = parse_norma_text(text)

        self.assertFalse(parsed.artigos[0].revogado)
        self.assertFalse(parsed.artigo_ocorrencias[0].revogado)
        self.assertEqual(parsed.artigos[0].paragrafos_revogados, [100])

        achados, summary = analyze_corpus([lc], {lc.urn: parsed})
        inv = [a for a in achados if a.categoria == "multa_faixa_invertida"]
        self.assertEqual(len(inv), 1)
        self.assertEqual(inv[0].artigo, 100)
        self.assertEqual(inv[0].paragrafo, 0)
        self.assertEqual(inv[0].payload["inciso"], 0)
        self.assertEqual(summary["faixas_multa"]["inverted_ranges"], 1)

    def test_repealed_sibling_inciso_does_not_suppress_active_inciso(self) -> None:
        lc = self._meta(211, "LC", "211", 2020, "2020-05-10")
        text = (
            "Art. 1º Disposições gerais sobre a fiscalização municipal de posturas e "
            "aplicação de penalidades administrativas previstas nesta Lei Complementar.\n"
            "§ 1º Para fins de aplicação das penalidades administrativas previstas neste capítulo, "
            "observar-se-ão os seguintes valores de multa conforme a infração apurada pela fiscalização municipal:\n"
            "I - Multa de 80 a 30 UFM.\n"
            "II - Multa de 90 a 20 UFM (Revogado).\n"
        )
        parsed = parse_norma_text(text)

        self.assertEqual(len(parsed.faixas_multa), 2)
        self.assertFalse(parsed.faixas_multa[0].revogado)
        self.assertTrue(parsed.faixas_multa[1].revogado)

        achados, summary = analyze_corpus([lc], {lc.urn: parsed})
        inv = [a for a in achados if a.categoria == "multa_faixa_invertida"]
        self.assertEqual(len(inv), 1)
        self.assertEqual(inv[0].artigo, 100)
        self.assertEqual(inv[0].paragrafo, 100)
        self.assertEqual(inv[0].payload["inciso"], 100)
        ranges = summary["faixas_multa"]["ranges"]
        self.assertEqual(summary["faixas_multa"]["total_ranges"], 2)
        self.assertEqual([r["operative"] for r in ranges], [True, False])
        self.assertEqual(summary["faixas_multa"]["inverted_ranges"], 1)

    def test_wrapped_reference_does_not_hide_article_repeal(self) -> None:
        lc = self._meta(212, "LC", "212", 2020, "2020-05-10")
        text = (
            "Art. 1º Conforme disposto no\n"
            "§ 2º desta Lei. (Revogado).\n"
            "I - Multa de 80 a 30 UFM.\n"
        )
        parsed = parse_norma_text(text)

        self.assertTrue(parsed.artigos[0].revogado)
        self.assertTrue(parsed.artigo_ocorrencias[0].revogado)
        self.assertEqual(len(parsed.faixas_multa), 1)
        self.assertTrue(parsed.faixas_multa[0].revogado)

        achados, summary = analyze_corpus([lc], {lc.urn: parsed})
        inv = [a for a in achados if a.categoria == "multa_faixa_invertida"]
        self.assertEqual(inv, [])
        self.assertEqual(summary["faixas_multa"]["inverted_ranges"], 0)
        self.assertEqual([r["operative"] for r in summary["faixas_multa"]["ranges"]], [False])

    def test_repealed_suffixed_alinea_does_not_suppress_active_inciso(self) -> None:
        lc = self._meta(213, "LC", "213", 2020, "2020-05-10")
        text = (
            "Art. 1º Das penalidades:\n"
            "I - Multa de 80 a 30 UFM.\n"
            "a-A) Multa de 90 a 20 UFM (Revogado).\n"
        )
        parsed = parse_norma_text(text)

        self.assertEqual(len(parsed.faixas_multa), 2)
        self.assertFalse(parsed.faixas_multa[0].revogado)
        self.assertTrue(parsed.faixas_multa[1].revogado)

        achados, summary = analyze_corpus([lc], {lc.urn: parsed})
        inv = [a for a in achados if a.categoria == "multa_faixa_invertida"]
        self.assertEqual(len(inv), 1)
        self.assertEqual(inv[0].artigo, 100)
        self.assertEqual(inv[0].paragrafo, 0)
        self.assertEqual(inv[0].payload["inciso"], 100)
        ranges = summary["faixas_multa"]["ranges"]
        self.assertEqual(summary["faixas_multa"]["total_ranges"], 2)
        self.assertEqual([r["operative"] for r in ranges], [True, False])
        self.assertEqual(summary["faixas_multa"]["inverted_ranges"], 1)

    def test_wrapped_alinea_reference_does_not_hide_parent_repeal(self) -> None:
        lc_art = self._meta(214, "LC", "214", 2020, "2020-05-10")
        text_art = (
            "Art. 1º Conforme disposto na alínea\n"
            "a) do inciso II desta Lei. (Revogado).\n"
            "I - Multa de 80 a 30 UFM.\n"
        )
        parsed_art = parse_norma_text(text_art)
        self.assertTrue(parsed_art.artigos[0].revogado)
        self.assertTrue(parsed_art.artigo_ocorrencias[0].revogado)
        self.assertEqual(len(parsed_art.faixas_multa), 1)
        self.assertTrue(parsed_art.faixas_multa[0].revogado)

        achados_art, summary_art = analyze_corpus([lc_art], {lc_art.urn: parsed_art})
        self.assertEqual([a for a in achados_art if a.categoria == "multa_faixa_invertida"], [])
        self.assertEqual(summary_art["faixas_multa"]["inverted_ranges"], 0)
        self.assertEqual([r["operative"] for r in summary_art["faixas_multa"]["ranges"]], [False])

        lc_inc = self._meta(215, "LC", "215", 2020, "2020-05-10")
        text_inc = (
            "Art. 1º Das penalidades:\n"
            "I - Conforme disposto na alínea\n"
            "a) do inciso II desta Lei. (Revogado).\n"
            "b) Multa de 80 a 30 UFM.\n"
        )
        parsed_inc = parse_norma_text(text_inc)
        self.assertFalse(parsed_inc.artigos[0].revogado)
        self.assertEqual(len(parsed_inc.faixas_multa), 1)
        self.assertTrue(parsed_inc.faixas_multa[0].revogado)

        achados_inc, summary_inc = analyze_corpus([lc_inc], {lc_inc.urn: parsed_inc})
        self.assertEqual([a for a in achados_inc if a.categoria == "multa_faixa_invertida"], [])
        self.assertEqual(summary_inc["faixas_multa"]["inverted_ranges"], 0)
        self.assertEqual([r["operative"] for r in summary_inc["faixas_multa"]["ranges"]], [False])


if __name__ == "__main__":
    unittest.main()
