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
    _resolve_origin_law_ids,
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


def _require_lean_fixture_lake(tc: unittest.TestCase, reason: str) -> str:
    if os.environ.get("RUN_LEAN_FIXTURES") != "1":
        tc.skipTest(f"Set RUN_LEAN_FIXTURES=1 to {reason}")
    lake = shutil.which("lake")
    tc.assertIsNotNone(lake, "RUN_LEAN_FIXTURES=1 requires `lake` in PATH")
    assert lake is not None
    return lake


def _resolve_site_asset_path(out_html: Path, url: str) -> tuple[Path, str]:
    m = re.fullmatch(r"\./([^?#]+)\?v=([0-9a-f]{8})", url)
    if not m:
        raise AssertionError(f"Expected relative versioned URL './<path>?v=<8hex>', got {url!r}")
    return out_html.parent / m.group(1), m.group(2)


def _parse_data_js_payload(data_js: str) -> dict:
    m = re.fullmatch(
        r"globalThis\.MCR_SITE_DATA\s*=\s*JSON\.parse\((.+)\);\s*",
        data_js,
        re.S,
    )
    if not m:
        raise AssertionError(f"Unexpected data.js format: {data_js[:120]!r}")
    return json.loads(json.loads(m.group(1)))


def _load_generated_site(out_html: Path) -> dict:
    html = out_html.read_text(encoding="utf-8")
    css_m = re.search(r'<link\s+rel="stylesheet"\s+href="([^"]+)"\s*/?>', html)
    if not css_m:
        raise AssertionError("Missing stylesheet link in generated HTML")
    assets_m = re.search(
        r'<script\s+id="site-assets"\s+type="application/json">(.*?)</script>',
        html,
        re.S,
    )
    if not assets_m:
        raise AssertionError("Missing site-assets JSON script in generated HTML")
    script_srcs = re.findall(r'<script\s+src="([^"]+)"></script>', html)
    if len(script_srcs) != 2:
        raise AssertionError(f"Expected 2 external classic scripts (data.js, app.js), got {script_srcs!r}")
    css_url = css_m.group(1)
    data_url, app_url = script_srcs

    css_path, css_hash = _resolve_site_asset_path(out_html, css_url)
    data_path, data_hash = _resolve_site_asset_path(out_html, data_url)
    app_path, app_hash = _resolve_site_asset_path(out_html, app_url)

    styles_css = css_path.read_text(encoding="utf-8")
    data_js = data_path.read_text(encoding="utf-8")
    app_js = app_path.read_text(encoding="utf-8")
    asset_urls_raw = assets_m.group(1)
    return {
        "html": html,
        "styles_css": styles_css,
        "data_js": data_js,
        "app_js": app_js,
        "payload": _parse_data_js_payload(data_js),
        "asset_urls": json.loads(asset_urls_raw),
        "asset_urls_raw": asset_urls_raw,
        "styles_url": css_url,
        "data_url": data_url,
        "app_url": app_url,
        "styles_path": css_path,
        "data_path": data_path,
        "app_path": app_path,
        "styles_hash": css_hash,
        "data_hash": data_hash,
        "app_hash": app_hash,
    }


def _normalize_html_ws(fragment: str) -> str:
    return re.sub(r"\s+(/?>)", r"\1", re.sub(r"\s+", " ", fragment)).strip()


def _extract_css_block(css: str, header_pattern: str) -> str | None:
    m = re.search(rf"{header_pattern}\s*\{{", css)
    if not m:
        return None
    depth = 1
    pos = m.end()
    n = len(css)
    while pos < n and depth > 0:
        if css[pos] == "{":
            depth += 1
        elif css[pos] == "}":
            depth -= 1
        pos += 1
    return css[m.end() : pos - 1] if depth == 0 else None


class TestUrnAndDesig(unittest.TestCase):
    def test_urn_municipal_estadual_federal(self) -> None:
        self.assertEqual(
            build_urn("M", "LC", "2025-12-16", "167", estado="Paraná", municipio="Marechal Cândido Rondon"),
            "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2025-12-16;167",
        )
        self.assertEqual(
            build_urn("E", "LO", "2026-11-25", "23535", estado="Paraná"),
            "urn:lex:br;parana:estadual:lei:2026-11-25;23535",
        )
        self.assertEqual(
            build_urn("F", "LC", "1998-02-26", "95"),
            "urn:lex:br:federal:lei.complementar:1998-02-26;95",
        )

    def test_desig_lc95(self) -> None:
        self.assertEqual(encode_artigo(14, "A"), 1401)
        self.assertEqual(decode_artigo(1401), "Art. 14-A")
        self.assertEqual(encode_paragrafo(unico=True), 1)
        self.assertEqual(decode_paragrafo(1), "parágrafo único")
        self.assertEqual(encode_paragrafo(2, "B"), 202)
        self.assertEqual(decode_paragrafo(202), "§ 2º-B")
        self.assertEqual(encode_inciso("XIV"), 1400)
        self.assertEqual(decode_inciso(1400), "XIV")
        self.assertEqual(encode_inciso("II", "A"), 201)
        self.assertEqual(decode_inciso(201), "II-A")
        self.assertTrue(is_canonical_roman("XIV"))
        self.assertFalse(is_canonical_roman("IIII"))
        self.assertFalse(is_canonical_roman("IIV"))
        self.assertIsNone(roman_to_int("IIII"))
        self.assertIsNone(encode_inciso("IIV"))
        self.assertEqual(encode_alinea("a"), 100)
        self.assertEqual(encode_alinea("z"), 2600)
        self.assertEqual(decode_alinea(100), "a)")
        self.assertEqual(decode_alinea(2600), "z)")
        self.assertIsNone(encode_alinea("ab"))

    def test_bad_ocr_quality_gate(self) -> None:
        self.assertTrue(looks_like_bad_ocr("Art. 1º Em fun¢do do cargo de diretor municipal.\nArt. 2º Revoga."))
        self.assertTrue(looks_like_bad_ocr("Art. 1º Texto inicial.\nArt. r Texto com OCR ruim.\nArt. 3º Vigência."))
        self.assertTrue(
            looks_like_bad_ocr(
                "Art. 1º Um.\nArt. 2º Dois.\nArt. 3º Três.\nArt. 4º Quatro.\nArt. 6º Seis."
            )
        )
        self.assertTrue(
            looks_like_bad_ocr(
                "LEI 5727/2026\n"
                + "= a 2 8|5 E) &\n" * 6
                + "zis 2! bB E e|lg a Ss\n" * 6
            )
        )
        self.assertFalse(
            looks_like_bad_ocr(
                "Art. 1º Um.\nArt. 2º Dois.\nArt. 3º Três.\nArt. 4º Quatro.\nArt. 5º Cinco."
            )
        )

    def test_placeholder_detection(self) -> None:
        self.assertTrue(is_placeholder_text("Lei proveniente do(a) PROJETO DE LEI 44/2009"))
        self.assertTrue(is_placeholder_text("<html><body>ALTERA LEI COMPLEMENTAR N 26/2002<br /></body></html>"))
        self.assertFalse(is_placeholder_text("Art. 1º Fica autorizada a abertura de crédito suplementar."))


class TestParseAnalyzeAndGenLean(unittest.TestCase):
    def test_end_to_end_fault_detection_and_lean_gen(self) -> None:
        lc_old = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2010-05-10;10",
            source_id=10,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="10",
            ano=2010,
            data="2010-05-10",
            data_publicacao="2010-05-11",
            ementa="Norma antiga",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/10",
            url_pdf=None,
        )
        lc_repealer = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2020-03-01;20",
            source_id=20,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="20",
            ano=2020,
            data="2020-03-01",
            data_publicacao="2020-03-02",
            ementa="Revoga norma antiga",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/20",
            url_pdf=None,
        )
        lc_active = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-06-15;30",
            source_id=30,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="30",
            ano=2024,
            data="2024-06-15",
            data_publicacao="2024-06-20",
            ementa="Norma vigente com erros",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/30",
            url_pdf=None,
        )

        text_old = """
Art. 1º Disposição inicial.
Parágrafo único. Detalhe.
Art. 2º (Revogado)
"""
        text_repealer = """
Art. 1º Fica revogada, na íntegra, a Lei Complementar nº 10/2010.
Art. 2º Disposição complementar.
Art. 3º Esta lei entra em vigor na data de sua publicação.
"""
        text_active = """
Art. 1º Aplica-se o disposto no art. 1º da Lei Complementar nº 10/2010.
Art. 2º O relatório será entregue até 31 de abril de 2024 e deverá apresentar até 10 de maio de 2024.
Art. 2º O conselho que que fiscalizará acompanhará o art. 99 da Lei Complementar nº 20/2020.
Parágrafo único. Em fun¢do do cargo vigente até 15 de dezembro de 1998.
"""

        # Target with an interior OCR gap (Art. 1, Art. 3 -> Art. 2 garbled to "Art. r")
        lc_ocr_gap = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2019-08-16;40",
            source_id=40,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="40",
            ano=2019,
            data="2019-08-16",
            data_publicacao="2019-08-20",
            ementa="Norma com OCR ruim",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/40",
            url_pdf=None,
        )
        text_ocr_gap = """
Art. 1º Disposição inicial.
Art. r Disposição com OCR corrompido.
Art. 3º Esta lei entra em vigor na data de sua publicação.
"""
        text_active += "\nArt. 3º Altera o art. 2º da Lei Complementar nº 40/2019.\n"

        parsed = {
            lc_old.urn: parse_norma_text(text_old),
            lc_repealer.urn: parse_norma_text(text_repealer),
            lc_active.urn: parse_norma_text(text_active),
            lc_ocr_gap.urn: parse_norma_text(text_ocr_gap),
        }

        achados, summary = analyze_corpus([lc_old, lc_repealer, lc_active, lc_ocr_gap], parsed)
        cats = {a.categoria for a in achados}

        self.assertIn("remissao_norma_revogada", cats)
        self.assertIn("remissao_artigo_inexistente", cats)
        missing_targets = [a.norma_alvo for a in achados if a.categoria == "remissao_artigo_inexistente"]
        self.assertEqual(missing_targets, ["LC 20/2020"])
        self.assertIn("numeracao_duplicada", cats)
        self.assertIn("data_impossivel", cats)
        self.assertIn("prazo_vencido_na_publicacao", cats)
        self.assertIn("palavra_repetida", cats)
        self.assertEqual(summary["total_achados"], len(achados))

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(achados, summary, out_dir)
            n = generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            self.assertEqual(n, len(achados))
            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertIn("decide +kernel", lean_code)
            self.assertIn("BrLaw.Evidencia.DataExtraidaConfere", lean_code)
            self.assertIn("BrLaw.Evidencia.RemissaoNormaRevogadaConfere", lean_code)
            self.assertNotIn("BrLaw.Evidencia.RemissaoArtigoInexistenteConfere", lean_code)
            self.assertIn("RegraSobreDadosExtraidos", lean_code)

            out_html = root / "docs" / "index.html"
            site_rows = generate_site(out_dir, out_html)
            self.assertEqual(site_rows, len(achados))
            site = _load_generated_site(out_html)
            self.assertNotIn("law-data", site["html"])
            self.assertIn("BrLaw/Achados/Mcr.lean#L", site["data_js"])
            self.assertIn("remissao_norma_revogada", site["data_js"])
            self.assertIn("verificada_no_kernel", site["data_js"])
            self.assertIn("modal-excerpt-quote", site["app_js"])

            node = shutil.which("node")
            if node:
                for js_path in (site["data_path"], site["app_path"]):
                    res = subprocess.run([node, "--check", str(js_path)], capture_output=True, text=True)
                    self.assertEqual(res.returncode, 0, res.stderr)

    def test_evidence_snapshot_fingerprint_ignores_invalid_or_missing_source_ids(self) -> None:
        valid_ev = {
            "tipo_fonte": "texto_extraido",
            "source_id": 42,
            "sha256": "abc123",
            "inicio": 10,
            "fim": 25,
        }
        invalid_evs = [
            {"tipo_fonte": "texto_extraido", "source_id": True, "sha256": "x", "inicio": 1, "fim": 2},
            {"tipo_fonte": "texto_extraido", "source_id": 0, "sha256": "x", "inicio": 1, "fim": 2},
            {"tipo_fonte": "texto_extraido", "source_id": -5, "sha256": "x", "inicio": 1, "fim": 2},
            {"tipo_fonte": "texto_extraido", "source_id": "42", "sha256": "x", "inicio": 1, "fim": 2},
            {"tipo_fonte": "texto_extraido", "sha256": "x", "inicio": 1, "fim": 2},
            {"tipo_fonte": "catalogo_sapl", "source_id": 42, "sha256": "x", "inicio": 1, "fim": 2},
        ]
        row_only_valid = [{"id": "MCR-1", "evidencias": _compact_evidence([valid_ev])}]
        row_with_invalids = [{"id": "MCR-1", "evidencias": _compact_evidence([valid_ev, *invalid_evs])}]
        self.assertEqual(
            _evidence_snapshot_fingerprint(row_with_invalids),
            _evidence_snapshot_fingerprint(row_only_valid),
        )
        expected = hashlib.sha256(b"MCR-1|0|42|abc123|10|25\n").hexdigest()[:12]
        self.assertEqual(_evidence_snapshot_fingerprint(row_only_valid), expected)

    def test_lean_files_have_no_sorry(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        for lean_file in sorted((repo_root / "BrLaw").rglob("*.lean")):
            content = lean_file.read_text(encoding="utf-8")
            self.assertIsNone(
                re.search(r"\bsorry\b", content),
                f"Found `sorry` in {lean_file.relative_to(repo_root)}",
            )

    def test_new_rules_hierarchy_structure_graph_budget_timeline(self) -> None:
        lc_base = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2010-05-10;10",
            source_id=10,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="10",
            ano=2010,
            data="2010-05-10",
            data_publicacao="2010-05-11",
            ementa="Base LC",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/10",
            url_pdf=None,
        )
        lc_rep1 = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2015-03-01;20",
            source_id=20,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="20",
            ano=2015,
            data="2015-03-01",
            data_publicacao="2015-03-02",
            ementa="First repealer",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/20",
            url_pdf=None,
        )
        lo_bad = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2018-06-15;5000",
            source_id=5000,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="5000",
            ano=2018,
            data="2018-06-15",
            data_publicacao="2018-06-10",
            ementa="LO with multiple defects",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/5000",
            url_pdf=None,
        )
        lo_future = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-01-20;5400",
            source_id=5400,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="5400",
            ano=2022,
            data="2022-01-20",
            data_publicacao="2022-01-21",
            ementa="Future law",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/5400",
            url_pdf=None,
        )

        text_base = "Art. 1º Base.\n"
        text_rep1 = "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n"
        text_bad = """
Art. 1º Fica aberto crédito adicional suplementar no valor de R$ 100.000,00:
3.3.90.30.0000 - Material de Consumo R$ 40.000,00
3.3.90.39.0000 - Serviços R$ 50.000,00
TOTAL R$ 100.000,00
Parágrafo único. Detalhe único.
§ 1º Primeiro parágrafo conflitante.
Art. 2º Aplica-se a Lei nº 5400/2022.
Art. 3º Fica revogada a Lei Complementar nº 10/2010.
Art. 4º Revogam-se as disposições em contrário.
"""
        text_future = "Art. 1º Norma futura.\n"

        parsed = {
            lc_base.urn: parse_norma_text(text_base),
            lc_rep1.urn: parse_norma_text(text_rep1),
            lo_bad.urn: parse_norma_text(text_bad),
            lo_future.urn: parse_norma_text(text_future),
        }

        achados, summary = analyze_corpus([lc_base, lc_rep1, lo_bad, lo_future], parsed)
        cats = {a.categoria for a in achados}
        for expected in (
            "hierarquia_normativa",
            "paragrafo_unico_com_numerado",
            "revogacao_duplicada",
            "remissao_futura",
            "credito_adicional_soma_incorreta",
            "publicacao_anterior_sancao",
            "clausula_revogacao_generica",
        ):
            self.assertIn(expected, cats, f"Missing category {expected}")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(achados, summary, out_dir)
            n = generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            self.assertEqual(n, len(achados))
            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertIn("BrLaw.Regras.podeAlterar", lean_code)
            self.assertIn("BrLaw.Evidencia.CoexistenciaParagrafoUnicoConfere", lean_code)
            self.assertIn("BrLaw.Evidencia.RevogacaoDuplicadaConfere", lean_code)
            self.assertIn("BrLaw.Evidencia.RemissaoFuturaConfere", lean_code)
            self.assertIn("BrLaw.Evidencia.CreditoAdicionalSomaIncorretaExtraidaConfere", lean_code)
            self.assertIn("BrLaw.Evidencia.PublicacaoAnteriorSancaoExtraidaConfere", lean_code)
            self.assertIn("BrLaw.Evidencia.ClausulaRevogacaoGenericaConfere", lean_code)

    def test_audit_false_positive_guards(self) -> None:
        # Attached Estatuto after Gabinete do Prefeito, hyphenated wrap, OCR table, "Art. 18 - O",
        # budget table header "Art. 2º, Par. 1º", mid-sentence "Parágrafo único dos Artigos", OCR splits.
        text = """
Art. 1º Fica declarada de utilidade pública.
§ 1º O cultivo nas áreas previstas no
Parágrafo único dos Artigos 2º e 3º desta Lei.
Art. 2º Esta Lei entra em vigor na data de sua publicação.
Art. 2º, Par. 1º, Alínea I da Lei 4.320/64
Esta-
do do Paraná. Esta do do Paraná. Rê de de Iluminação. 13 de de embro de 2019. 23 de de - sembro.
| Receita | Do do | = no no o
' Gabinete do Prefeito, em 10 de maio de 2020.
Art. 18 - O Conselho reunir-se-á anualmente.
§ 1º Primeiro.
Parágrafo único. Único.
31 cectereraere cera cera ererenen NCZ$ 7.689,00
"""
        parsed = parse_norma_text(text)
        self.assertEqual(parsed.artigos_ordem, [100, 200])
        self.assertEqual(parsed.repeticoes, [])
        self.assertEqual(parsed.artigos[0].paragrafos, [100])
        self.assertEqual(parsed.artigos[-1].paragrafos, [])

        # Unquoted/multi-line amendment block ("seguinte redação:") must not trigger duplicate article or paragraph conflict
        amend = """
Art. 1º O art. 1º da Lei nº 3.887/2008 passa a vigorar com a seguinte redação:
Art. 1º Novo texto.
Parágrafo único. Único do alvo.
§ 1º Primeiro do alvo.
Art. 2º Esta Lei entra em vigor na data de sua publicação.
"""
        p_amend = parse_norma_text(amend)
        self.assertEqual(p_amend.artigos_ordem, [100, 200])
        # Dotted-leader / separator-line OCR gibberish must be ignored
        leader = "Art. 1º cererrcercorcorercrreraro roca roca ra DZ 523,00.\nSOMA erre erre R$ 225.000,00\n"
        self.assertEqual(parse_norma_text(leader).repeticoes, [])

    def test_catalog_and_search_shards(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data"
            txt_dir = data_dir / "txt"
            txt_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            catalog = [
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-02-10;100",
                    "source_id": 101,
                    "tipo_sigla": "LO",
                    "numero": "100",
                    "ano": 2020,
                    "data": "2020-02-10",
                    "ementa": "Institui programa de arborização urbana.",
                    "url_norma": "https://example.org/101",
                    "url_pdf": "https://example.org/101.pdf",
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-08-15;50",
                    "source_id": 102,
                    "tipo_sigla": "LC",
                    "numero": "50",
                    "ano": 2024,
                    "data": "2024-08-15",
                    "ementa": "Altera o código tributário.",
                    "url_norma": "https://example.org/102",
                    "url_pdf": None,
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
            (txt_dir / "101.txt").write_text(
                "Art. 1º Fica instituído o programa de reciclagem municipal.",
                encoding="utf-8",
            )
            (txt_dir / "102.txt").write_text(
                "Lei proveniente do(a) PROJETO DE LEI 44/2009",
                encoding="utf-8",
            )

            count = generate_catalog_assets(
                data_dir,
                achados=[
                    {
                        "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-02-10;100",
                        "norma_origem": "LO 100/2020",
                        "url_origem": "https://example.org/101",
                    }
                ],
                resumo={"revogadas": {"101": "LO 200/2023"}},
                docs_dir=docs_dir,
            )
            self.assertEqual(count, 2)

            laws = json.loads((docs_dir / "laws.json").read_text(encoding="utf-8"))
            self.assertEqual([l["id"] for l in laws], [102, 101])
            self.assertEqual(laws[0]["x"], 0)  # placeholder skipped
            self.assertEqual(laws[1]["x"], 1)
            self.assertEqual(laws[1]["r"], "LO 200/2023")
            self.assertEqual(laws[1]["f"], 1)

            txt_2020 = json.loads((docs_dir / "txt" / "2020.json").read_text(encoding="utf-8"))
            self.assertIn("reciclagem", txt_2020["101"])
            self.assertFalse((docs_dir / "txt" / "2024.json").exists())

            shard_idx = _fnv1a32("reciclagem") & 63
            shard = json.loads(
                (docs_dir / "search" / f"{shard_idx:02x}.json").read_text(encoding="utf-8")
            )
            self.assertEqual(shard.get("reciclagem"), [101])
            self.assertEqual(laws[0]["c"], "tributos")
            self.assertEqual(laws[1]["c"], "ambiente_rural")
            self.assertEqual(
                categorize_law("Altera dispositivos da Lei 100/2020.", "Art. 1º Fica aberto crédito adicional suplementar no orçamento."),
                "orcamento",
            )

    def test_catalog_shards_preserve_untrimmed_newlines_and_compact_evidence_source_id(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data" / "mcr"
            txt_dir = data_dir / "txt"
            txt_dir.mkdir(parents=True)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            raw_bytes = b"\r\n\r\nArt. 1\xc2\xba Texto com \xf0\x9f\x93\x9c astral.\rArt. 2\xc2\xba Fim.\r\n  "
            expected_text = "\n\nArt. 1º Texto com 📜 astral.\nArt. 2º Fim.\n  "
            expected_sha = hashlib.sha256(expected_text.encode("utf-8")).hexdigest()
            (txt_dir / "201.txt").write_bytes(raw_bytes)
            (txt_dir / "202.txt").write_text("\n\nArt. 1º Norma alvo compartilhada.\n", encoding="utf-8")

            catalog = [
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-02-10;201",
                    "source_id": 201,
                    "tipo_sigla": "LO",
                    "numero": "201",
                    "ano": 2020,
                    "data": "2020-02-10",
                    "ementa": "Norma origem.",
                    "url_norma": "https://example.org/201",
                    "url_pdf": None,
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2021-03-11;202",
                    "source_id": 202,
                    "tipo_sigla": "LO",
                    "numero": "202",
                    "ano": 2021,
                    "data": "2021-03-11",
                    "ementa": "Norma alvo.",
                    "url_norma": "https://example.org/202",
                    "url_pdf": None,
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")

            target_slice = "astral."
            start = expected_text.index(target_slice)
            end = start + len(target_slice)

            achados = [
                {
                    "id": "MCR-00001",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certo",
                    "urn_origem": catalog[0]["urn"],
                    "norma_origem": "LO 201/2020",
                    "url_origem": catalog[0]["url_norma"],
                    "norma_alvo": "LO 202/2021",
                    "url_alvo": catalog[1]["url_norma"],
                    "detalhe": "Teste de evidências.",
                    "trecho": target_slice,
                    "teorema": "thm_1",
                    "evidencias": [
                        {
                            "papel": "origem",
                            "tipo_fonte": "texto_extraido",
                            "source_id": 201,
                            "snapshot": "txt/201.txt",
                            "sha256": expected_sha,
                            "trecho_exato": target_slice,
                            "inicio": start,
                            "fim": end,
                            "linha_inicio": 3,
                            "linha_fim": 3,
                            "ponteiro_json": "",
                        },
                        {
                            "papel": "alvo",
                            "tipo_fonte": "texto_extraido",
                            "source_id": 202,
                            "snapshot": "txt/202.txt",
                            "sha256": hashlib.sha256("\n\nArt. 1º Norma alvo compartilhada.\n".encode("utf-8")).hexdigest(),
                            "trecho_exato": "Norma alvo",
                            "inicio": 10,
                            "fim": 20,
                            "linha_inicio": 3,
                            "linha_fim": 3,
                            "ponteiro_json": "",
                        },
                        {
                            "papel": "catalogo",
                            "tipo_fonte": "catalogo_sapl",
                            "source_id": 201,
                            "snapshot": "catalog.json",
                            "sha256": "0" * 64,
                            "trecho_exato": "201",
                            "inicio": 0,
                            "fim": 3,
                            "linha_inicio": 1,
                            "linha_fim": 1,
                            "ponteiro_json": "/source_id",
                        },
                        {
                            "papel": "sem_sid",
                            "tipo_fonte": "texto_extraido",
                            "snapshot": "txt/201.txt",
                            "sha256": expected_sha,
                            "trecho_exato": target_slice,
                            "inicio": start,
                            "fim": end,
                            "linha_inicio": 3,
                            "linha_fim": 3,
                            "ponteiro_json": "",
                        },
                    ],
                }
            ]
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(
                json.dumps(
                    {
                        "normas_no_catalogo": 2,
                        "normas_com_texto": 2,
                        "normas_revogadas_detectadas": 0,
                        "total_achados": 1,
                        "revogadas": {},
                    }
                ),
                encoding="utf-8",
            )

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=data_dir)

            txt_2020 = json.loads((docs_dir / "txt" / "2020.json").read_text(encoding="utf-8"))
            self.assertEqual(txt_2020["201"], expected_text)
            self.assertEqual(hashlib.sha256(txt_2020["201"].encode("utf-8")).hexdigest(), expected_sha)
            self.assertEqual(txt_2020["201"][start:end], target_slice)

            site = _load_generated_site(out_html)
            payload = site["payload"]
            self.assertRegex(payload.get("evidence_fingerprint", ""), r"^[0-9a-f]{12}$")

            evs = payload["rows"][0]["evidencias"]
            self.assertEqual(evs[0].get("source_id"), 201)
            self.assertEqual(evs[1].get("source_id"), 202)
            self.assertNotIn("source_id", evs[2])  # catalogo_sapl must not carry source_id
            self.assertNotIn("source_id", evs[3])  # missing source_id must not substitute origin_law_id or parse snapshot

    def test_quorum_integration_findings_lean_and_site(self) -> None:
        lc_fail_approved = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-04-12;151",
            source_id=1501,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="151",
            ano=2024,
            data="2024-04-12",
            data_publicacao="2024-04-13",
            ementa="LC aprovada abaixo do quórum.",
            url_norma="https://sapl.example.invalid/norma/1501",
            url_pdf=None,
            materia_id=9002,
        )
        lc_fail_rejected = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-04-15;152",
            source_id=1502,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="152",
            ano=2024,
            data="2024-04-15",
            data_publicacao="2024-04-16",
            ementa="LC rejeitada abaixo do quórum (não deve gerar achado).",
            url_norma="https://sapl.example.invalid/norma/1502",
            url_pdf=None,
            materia_id=9006,
        )
        lc_invalid = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-06-01;153",
            source_id=1503,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="153",
            ano=2024,
            data="2024-06-01",
            data_publicacao="2024-06-02",
            ementa="LC com contagem inválida (não deve gerar achado).",
            url_norma="https://sapl.example.invalid/norma/1503",
            url_pdf=None,
            materia_id=9004,
        )
        lc_missing = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-07-01;154",
            source_id=1504,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="154",
            ano=2024,
            data="2024-07-01",
            data_publicacao="2024-07-02",
            ementa="LC sem registro de votação (desconhecido, não gera achado).",
            url_norma="https://sapl.example.invalid/norma/1504",
            url_pdf=None,
            materia_id=9005,
        )

        quorum_config = {"membros": 13, "regras_por_tipo": {"LC": "maioriaAbsoluta"}}
        votacoes = [
            {
                "id": 7002,
                "materia": 9002,
                "numero_votos_sim": 6,
                "numero_votos_nao": 5,
                "numero_votos_abstencoes": 1,
                "resultado_nome": "Aprovado",
                "resultado_natureza": "A",
            },
            {
                "id": 7006,
                "materia": 9006,
                "numero_votos_sim": 4,
                "numero_votos_nao": 8,
                "numero_votos_abstencoes": 0,
                "resultado_nome": "Rejeitado",
                "resultado_natureza": "R",
            },
            {
                "id": 7005,
                "materia": 9004,
                "numero_votos_sim": 8,
                "numero_votos_nao": 4,
                "numero_votos_abstencoes": 2,
                "resultado_nome": "Aprovado",
                "resultado_natureza": "A",
            },
        ]

        achados, summary = analyze_corpus(
            [lc_fail_approved, lc_fail_rejected, lc_invalid, lc_missing],
            {},
            quorum_config=quorum_config,
            votacoes=votacoes,
        )
        quorum_achados = [a for a in achados if a.categoria == "quorum_insuficiente"]
        self.assertEqual(len(quorum_achados), 1)
        qa = quorum_achados[0]
        self.assertEqual(qa.norma_origem, "LC 151/2024")
        self.assertEqual(summary["quorum"]["insuficiente"], 2)
        self.assertEqual(summary["quorum"]["insuficiente_aprovado"], 1)
        self.assertEqual(summary["quorum"]["dadosInvalidos"], 1)
        self.assertEqual(summary["quorum"]["desconhecido"], 1)

        ev_by_papel = {ev.papel: ev for ev in qa.evidencias}
        self.assertEqual(
            set(ev_by_papel.keys()),
            {
                "cat_norma_source_id",
                "cat_norma_urn",
                "cat_norma_tipo_sigla",
                "cat_norma_numero",
                "cat_norma_ano",
                "cat_norma_data",
                "cat_norma_materia_id",
                "votacao_sapl",
                "config_quorum",
            },
        )
        self.assertEqual(qa.extracao, "verificada_no_kernel")
        vote_ev = ev_by_papel["votacao_sapl"]
        cfg_ev = ev_by_papel["config_quorum"]
        self.assertEqual(vote_ev.tipo_fonte, "votacao_sapl")
        self.assertEqual(vote_ev.snapshot, "votacoes.json?id=7002")
        self.assertEqual(cfg_ev.tipo_fonte, "config_quorum")
        self.assertEqual(cfg_ev.snapshot, "quorum_config.json")
        cfg_parsed = json.loads(cfg_ev.trecho_exato)
        self.assertEqual(cfg_parsed["membros"], 13)
        self.assertEqual(cfg_parsed["regras_por_tipo"]["LC"], "maioriaAbsoluta")

        # Changing the vote counts must change the cited vote evidence and its hash.
        votacoes_alt = json.loads(json.dumps(votacoes))
        votacoes_alt[0]["numero_votos_sim"] = 5
        votacoes_alt[0]["numero_votos_nao"] = 6
        achados_alt, _ = analyze_corpus(
            [lc_fail_approved],
            {},
            quorum_config=quorum_config,
            votacoes=votacoes_alt,
        )
        vote_ev_alt = next(
            ev
            for a in achados_alt
            if a.categoria == "quorum_insuficiente"
            for ev in a.evidencias
            if ev.papel == "votacao_sapl"
        )
        self.assertNotEqual(vote_ev.sha256, vote_ev_alt.sha256)
        self.assertNotEqual(vote_ev.trecho_exato, vote_ev_alt.trecho_exato)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            votacoes_path = root / "votacoes.json"
            save_votacoes_cache(votacoes, votacoes_path)
            resolved_json, resolved_rec = resolve_vote_evidence(votacoes_path, vote_ev)
            self.assertEqual(resolved_json, vote_ev.trecho_exato)
            self.assertEqual(resolved_rec["id"], 7002)
            self.assertEqual(resolved_rec["numero_votos_sim"], qa.payload["sim"])
            self.assertEqual(resolved_rec["numero_votos_nao"], qa.payload["nao"])
            self.assertEqual(resolved_rec["numero_votos_abstencoes"], qa.payload["abstencoes"])

            out_dir = root / "resultados"
            write_results(achados, summary, out_dir)
            n = generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            self.assertEqual(n, 1)
            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertIn("import BrLaw.Quorum", lean_code)
            self.assertIn("tipoFonte := .votacaoSapl", lean_code)
            self.assertIn("tipoFonte := .configQuorum", lean_code)
            self.assertIn("votacoes.json?id=7002", lean_code)
            self.assertIn(
                "BrLaw.Quorum.QuorumInsuficienteConfere",
                lean_code,
            )

            out_html = root / "docs" / "index.html"
            site_rows = generate_site(out_dir, out_html)
            self.assertEqual(site_rows, 1)
            site = _load_generated_site(out_html)
            self.assertIn("quorum_insuficiente", site["payload"]["categories"])
            self.assertEqual(site["payload"]["categories"]["quorum_insuficiente"][0], "Quórum insuficiente")

    def _mk_meta(self, sid: int, data: str = "2024-06-15", ano: int = 2024) -> NormaMeta:
        return NormaMeta(
            urn=f"urn:lex:br;parana;marechal.candido.rondon:municipal:lei:{data};{sid}",
            source_id=sid,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero=str(sid),
            ano=ano,
            data=data,
            data_publicacao=data,
            ementa=f"Norma sintética {sid}",
            url_norma=f"https://example.org/norma/{sid}",
            url_pdf=None,
        )

    def test_lc95_article_formatting(self) -> None:
        cases = [
            (
                "valid_transition_and_suffixes",
                "Art. 1º Um.\nArt. 8° Oito.\nArt. 9º Nove.\nArt. 9º-A Nove A.\nArt. 10. Dez.\nArt. 10-A. Dez A.\n",
                "2024-06-15",
                [],
            ),
            (
                "invalid_art9_and_art10_and_prefix",
                "Artigo 1º Um.\nArt. 9. Nove sem ordinal.\nArt. 9-A. Nove A sem ordinal.\nArt. 10º Dez com ordinal.\nArt. 10º-A Dez A com ordinal.\n",
                "2024-06-15",
                [
                    (1, False, True),
                    (9, True, False),
                    (9, True, False),
                    (10, True, True),
                    (10, True, True),
                ],
            ),
            (
                "suspect_ocr_o_skipped",
                "Art. 1o Um OCR.\nArt. 9o Nove OCR.\nArt. 10o Dez OCR.\nArt. 11 O. Cento e dez OCR.\n",
                "2024-06-15",
                [],
            ),
            (
                "pre_lc95_skipped",
                "Artigo 1º Um.\nArt. 9. Nove.\nArt. 10º Dez.\n",
                "1995-05-10",
                [],
            ),
        ]
        for name, text, data, expected in cases:
            with self.subTest(name=name):
                meta = self._mk_meta(700, data=data, ano=int(data[:4]))
                achados, _ = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
                fmt_findings = [a for a in achados if a.categoria == "formatacao_artigo_lc95"]
                fmts = [
                    (a.payload["numero"], a.payload["usa_prefixo_art"], a.payload["usa_ordinal"])
                    for a in fmt_findings
                ]
                self.assertEqual(fmts, expected)
                for a in fmt_findings:
                    self.assertEqual(a.extracao, "verificada_no_kernel")
                    self.assertEqual(a.payload["data_sancao"], int(data.replace("-", "")))
                    self.assertEqual([ev.papel for ev in a.evidencias], ["artigo_formatacao", "metadado_sancao"])
                    self.assertEqual(a.evidencias[0].tipo_fonte, "texto_extraido")
                    self.assertEqual(a.evidencias[1].tipo_fonte, "catalogo_sapl")
                    self.assertEqual(a.evidencias[1].ponteiro_json, "/data")
                    self.assertEqual(a.evidencias[1].trecho_exato, f'"data":"{data}"')

        # Bare "Art " without dot is unsupported by the strict Lean grammar -> stays nao_verificada.
        meta_bare = self._mk_meta(701, data="2024-06-15", ano=2024)
        bare_text = "Art 9. Nove sem ponto no prefixo.\n"
        achados_bare, summary_bare = analyze_corpus([meta_bare], {meta_bare.urn: parse_norma_text(bare_text)})
        bare_fmts = [a for a in achados_bare if a.categoria == "formatacao_artigo_lc95"]
        self.assertEqual(len(bare_fmts), 1)
        self.assertEqual(bare_fmts[0].extracao, "nao_verificada")
        self.assertEqual([ev.papel for ev in bare_fmts[0].evidencias], ["artigo_formatacao", "metadado_sancao"])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(bare_fmts, summary_bare, out_dir)
            self.assertEqual(generate_lean(out_dir / "achados.json", root, module_name="BareFallback"), 1)
            lean_code = (root / "BrLaw" / "Achados" / "BareFallback.lean").read_text(encoding="utf-8")
            self.assertIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", lean_code)
            self.assertIn("BrLaw.Regras.formatacaoArtigoLC95Valida 9 true false = false", lean_code)
            self.assertNotIn("BrLaw.Evidencia.ArtigoFormatacaoLC95Confere", lean_code)

        # Duplicate URN across distinct source_ids cannot prove text/metadata come from the same record.
        shared_urn = "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;940"
        meta_940 = NormaMeta(
            urn=shared_urn,
            source_id=940,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="940",
            ano=2024,
            data="2024-06-15",
            data_publicacao="2024-06-20",
            ementa="Registro 940",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/940",
            url_pdf=None,
        )
        meta_941 = NormaMeta(
            urn=shared_urn,
            source_id=941,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="940",
            ano=2024,
            data="2024-06-15",
            data_publicacao="2024-06-20",
            ementa="Registro 941",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/941",
            url_pdf=None,
        )
        # Simulates extract_corpus_texts overwriting URN-keyed text from source 940 with source 941.
        parsed_by_urn_dup = {shared_urn: parse_norma_text("Art. 1º Um.\nArt. 10. Dez.\n")}
        parsed_by_urn_dup[shared_urn] = parse_norma_text("Art. 1º Um.\nArt. 10º Dez.\n")
        dup_achados, dup_summary = analyze_corpus([meta_940, meta_941], parsed_by_urn_dup)
        dup_fmts = [a for a in dup_achados if a.categoria == "formatacao_artigo_lc95"]
        self.assertEqual(len(dup_fmts), 2)
        for a in dup_fmts:
            self.assertEqual(a.extracao, "nao_verificada")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(dup_fmts, dup_summary, out_dir)
            self.assertEqual(generate_lean(out_dir / "achados.json", root, module_name="DupUrnFallback"), 2)
            lean_code = (root / "BrLaw" / "Achados" / "DupUrnFallback.lean").read_text(encoding="utf-8")
            self.assertIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", lean_code)
            self.assertNotIn("BrLaw.Evidencia.ArtigoFormatacaoLC95Confere", lean_code)

    def test_lc95_article_gaps_vetoed_suffixes_and_duplicates(self) -> None:
        cases = [
            (
                "gap_detected",
                "Art. 1º Um.\nArt. 2º Dois.\nArt. 4º Quatro.\n",
                [(200, 400)],
            ),
            (
                "vetoed_slot_no_gap",
                "Art. 1º Um.\nArt. 2º (Vetado).\nArt. 3º Três.\n",
                [],
            ),
            (
                "suffix_insertion_no_gap",
                "Art. 1º Um.\nArt. 2º Dois.\nArt. 2º-A Dois A.\nArt. 3º Três.\n",
                [],
            ),
            (
                "ocr_placeholder_and_ellipsis_suppress_gap",
                "Art. 1º Um.\n...\nArt. 4º Quatro.\n",
                [],
            ),
            (
                "ocr_noise_suppressed_while_clean_gap_kept",
                "Art. 1º Um.\nArt. r Dois corrompido.\nArt. 3º Três.\n",
                [],
            ),
            (
                "consolidated_history_suppresses_gap",
                "Art. 1º Um. (Redação dada pela Lei nº 100/2020)\nArt. 3º Três.\n",
                [],
            ),
        ]
        for name, text, expected_gaps in cases:
            with self.subTest(name=name):
                meta = self._mk_meta(710)
                achados, _ = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
                gaps = [
                    (a.payload["anterior"], a.payload["posterior"])
                    for a in achados
                    if a.categoria == "salto_numeracao_artigo"
                ]
                self.assertEqual(gaps, expected_gaps)

        # Split OCR noise from absence: clean gap must NOT be treated as OCR noise
        clean_gap = "Art. 1º Um.\nArt. 2º Dois.\nArt. 3º Três.\nArt. 5º Cinco.\n"
        self.assertFalse(has_ocr_noise(clean_gap))
        self.assertTrue(looks_like_bad_ocr(clean_gap))

    def test_lc95_lone_numbered_paragraph(self) -> None:
        cases = [
            (
                "lone_par1_flagged",
                "Art. 1º Caput.\n§ 1º Único parágrafo numerado.\nArt. 2º Vigência.\n",
                [100],
            ),
            (
                "paragrafo_unico_ok",
                "Art. 1º Caput.\nParágrafo único. Correto.\nArt. 2º Vigência.\n",
                [],
            ),
            (
                "surviving_par2_with_par1_revoked_ok",
                "Art. 1º Caput.\n§ 1º (Revogado).\n§ 2º Sobrevivente.\nArt. 2º Vigência.\n",
                [],
            ),
            (
                "two_active_paragraphs_ok",
                "Art. 1º Caput.\n§ 1º Primeiro.\n§ 2º Segundo.\n",
                [],
            ),
        ]
        for name, text, expected_arts in cases:
            with self.subTest(name=name):
                meta = self._mk_meta(720)
                achados, _ = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
                lone = [a.artigo for a in achados if a.categoria == "paragrafo_unico_numerado"]
                self.assertEqual(lone, expected_arts)

    def test_lc95_child_scopes_paragraphs_incisos_alineas_and_orphans(self) -> None:
        # Distinct parents reuse labels without colliding; orphan alíneas do not attach to prior inciso;
        # duplicate article occurrences stay separate; noncanonical Roman incisos rejected.
        text = """
Art. 1º Primeiro artigo:
I - inciso um;
a) alínea a;
b) alínea b;
b) alínea b duplicada;
d) alínea d com salto;
II - inciso dois;
II - inciso dois duplicado;
IV - inciso quatro com salto.
§ 1º Primeiro parágrafo:
a) alínea órfã antes de inciso não deve anexar ao inciso IV do caput;
I - inciso um do parágrafo;
II-A - inciso dois A (sufixo não gera salto);
III - inciso três do parágrafo.
§ 1º Primeiro parágrafo duplicado.
§ 3º Terceiro parágrafo com salto.
Art. 2º Primeiro Art. 2º:
I - inciso um;
II - inciso dois.
Art. 2º Segundo Art. 2º (não mesclar filhos com o primeiro):
I - inciso um do segundo Art. 2º;
II - inciso dois do segundo Art. 2º.
Art. 3º Inciso romano não canônico:
I - primeiro;
IIII - inválido;
III - terceiro.
"""
        meta = self._mk_meta(730)
        parsed = parse_norma_text(text)

        # Verify orphan alínea did NOT attach to Art. 1º caput inciso IV
        art1_occ = parsed.artigo_ocorrencias[0]
        self.assertEqual(art1_occ.incisos[-1].desig, 400)
        self.assertEqual(art1_occ.incisos[-1].alineas, [])

        # Verify Art. 3º rejected IIII and flagged unparsed inciso
        art3_occ = parsed.artigo_ocorrencias[-1]
        self.assertEqual([i.desig for i in art3_occ.incisos], [100, 300])
        self.assertTrue(art3_occ.has_unparsed_inciso)

        achados, summary = analyze_corpus([meta], {meta.urn: parsed})
        by_cat: dict[str, list] = {}
        for a in achados:
            by_cat.setdefault(a.categoria, []).append(a)

        self.assertIn("numeracao_duplicada", by_cat)
        self.assertEqual(len(by_cat.get("paragrafo_duplicado", [])), 1)
        self.assertEqual(len(by_cat.get("salto_numeracao_paragrafo", [])), 1)
        # Only Art. 1º caput has duplicate/gap incisos; Art. 1º § 1º (I, II-A, III), Art. 2º occurrences,
        # and Art. 3º (unparsed IIII) must not produce false findings.
        self.assertEqual(len(by_cat.get("inciso_duplicado", [])), 1)
        self.assertEqual(len(by_cat.get("salto_numeracao_inciso", [])), 1)
        self.assertEqual(len(by_cat.get("alinea_duplicada", [])), 1)
        self.assertEqual(len(by_cat.get("salto_numeracao_alinea", [])), 1)

        # End-to-end JSON -> Lean -> dashboard verification for all new categories,
        # including a wrapped article heading ("Artigo\n7º") that must stay on one Lean comment line.
        full_text = (
            text
            + "\nArt. 4. Artigo 4 sem ordinal.\n"
            + "§ 1º Único parágrafo numerado.\n"
            + "Art. 6º Salto de artigo.\n"
            + "Artigo\n7º Cabeçalho quebrado em duas linhas.\n"
        )
        meta_full = self._mk_meta(731)
        achados_full, summary_full = analyze_corpus([meta_full], {meta_full.urn: parse_norma_text(full_text)})
        expected_new_cats = {
            "formatacao_artigo_lc95",
            "salto_numeracao_artigo",
            "paragrafo_unico_numerado",
            "paragrafo_duplicado",
            "salto_numeracao_paragrafo",
            "inciso_duplicado",
            "salto_numeracao_inciso",
            "alinea_duplicada",
            "salto_numeracao_alinea",
        }
        found_cats = {a.categoria for a in achados_full}
        self.assertTrue(expected_new_cats.issubset(found_cats), f"Missing: {expected_new_cats - found_cats}")
        for cat in expected_new_cats:
            self.assertIn(cat, CATEGORY_META)
        for a in achados_full:
            self.assertNotIn("\n", a.detalhe)
        wrapped_fmts = [a for a in achados_full if a.categoria == "formatacao_artigo_lc95"]
        self.assertEqual(len(wrapped_fmts), 2)
        for a in wrapped_fmts:
            self.assertEqual(a.extracao, "verificada_no_kernel")
            self.assertEqual([ev.papel for ev in a.evidencias], ["artigo_formatacao", "metadado_sancao"])
            self.assertEqual(a.evidencias[1].trecho_exato, '"data":"2024-06-15"')
        self.assertTrue(any(a.evidencias[0].trecho_exato.startswith("Artigo\n7º") for a in wrapped_fmts))

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(achados_full, summary_full, out_dir)
            n = generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            self.assertEqual(n, len(achados_full))
            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertIn("BrLaw.Evidencia.ArtigoFormatacaoLC95Confere", lean_code)
            self.assertIn("BrLaw.Evidencia.ParagrafoUnicoNumeradoConfere", lean_code)
            self.assertIn("BrLaw.Evidencia.DuplicadoExtraidoConfere", lean_code)
            self.assertIn("BrLaw.Evidencia.SaltoExtraidoConfere", lean_code)
            self.assertIn("Artigo 7º", lean_code)
            self.assertEqual(
                len(re.findall(r"^theorem ", lean_code, re.MULTILINE)),
                len(achados_full),
            )
            self.assertIn("decide +kernel", lean_code)
            self.assertNotIn("native_decide", lean_code)
            self.assertNotIn("sorry", lean_code)
            self.assertNotIn("axiom ", lean_code)
            for line in lean_code.splitlines():
                stripped = line.strip()
                if not stripped:
                    continue
                self.assertFalse(
                    stripped.startswith("7º"),
                    f"Wrapped heading escaped Lean comment: {line!r}",
                )

            out_html = root / "docs" / "index.html"
            site_rows = generate_site(out_dir, out_html)
            self.assertEqual(site_rows, len(achados_full))
            site = _load_generated_site(out_html)
            for cat in expected_new_cats:
                self.assertIn(cat, site["payload"]["categories"])

    def test_lc95_spaced_paragraph_suffix(self) -> None:
        text = (
            "Art. 1º Disposição principal.\n"
            "§ 1º Primeiro.\n"
            "§ 1º - A Acrescido.\n"
            "§ 2º Segundo.\n"
        )
        parsed = parse_norma_text(text)
        self.assertEqual(parsed.artigos[0].paragrafos, [100, 101, 200])
        self.assertEqual([p.desig for p in parsed.artigo_ocorrencias[0].paragrafos], [100, 101, 200])

        meta = self._mk_meta(732)
        achados, _ = analyze_corpus([meta], {meta.urn: parsed})
        cats = [a.categoria for a in achados]
        self.assertNotIn("paragrafo_duplicado", cats)
        self.assertNotIn("salto_numeracao_paragrafo", cats)

    def test_lc95_mixed_case_roman_inciso_recovery(self) -> None:
        text = (
            "Art. 1º Incisos no caput:\n"
            "I - um;\n"
            "II - dois;\n"
            "III - tres;\n"
            "IV - quatro;\n"
            "V - cinco;\n"
            "VI - seis;\n"
            "VII - sete;\n"
            "VIII - oito;\n"
            "Ix - nove com erro de caixa;\n"
            "X - dez;\n"
            "XII - doze com salto real.\n"
            "Art. 2º Inciso minusculo de uma letra:\n"
            "I - um;\n"
            "II - dois;\n"
            "III - tres;\n"
            "IV - quatro;\n"
            "V - cinco;\n"
            "VI - seis;\n"
            "VII - sete;\n"
            "VIII - oito;\n"
            "IX - nove;\n"
            "x - dez minusculo;\n"
            "XI - onze.\n"
            "Art. 3º Sequencia mista dentro de paragrafo:\n"
            "§ 1º Disposicao do paragrafo:\n"
            "I - um;\n"
            "II - dois;\n"
            "III - tres;\n"
            "IV - quatro;\n"
            "V - cinco;\n"
            "VI - seis;\n"
            "ViI - sete;\n"
            "ViII - oito;\n"
            "Ix. nove com ponto;\n"
            "X - dez;\n"
            "XI - onze;\n"
            "XII - doze;\n"
            "XiII - treze;\n"
            "XIV - quatorze.\n"
        )
        parsed = parse_norma_text(text)

        art1 = parsed.artigo_ocorrencias[0]
        self.assertEqual(
            [i.desig for i in art1.incisos],
            [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1200],
        )
        self.assertEqual(art1.incisos[8].raw_head, "Ix -")
        self.assertFalse(art1.has_unparsed_inciso)

        art2 = parsed.artigo_ocorrencias[1]
        self.assertEqual(
            [i.desig for i in art2.incisos],
            [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100],
        )
        self.assertEqual(art2.incisos[9].raw_head, "x -")
        self.assertFalse(art2.has_unparsed_inciso)

        par1 = parsed.artigo_ocorrencias[2].paragrafos[0]
        self.assertEqual(
            [i.desig for i in par1.incisos],
            [n * 100 for n in range(1, 15)],
        )
        self.assertEqual(par1.incisos[6].raw_head, "ViI -")
        self.assertEqual(par1.incisos[7].raw_head, "ViII -")
        self.assertEqual(par1.incisos[8].raw_head, "Ix.")
        self.assertEqual(par1.incisos[12].raw_head, "XiII -")
        self.assertFalse(par1.has_unparsed_inciso)

        meta = self._mk_meta(733)
        achados, _ = analyze_corpus([meta], {meta.urn: parsed})
        gaps = [a for a in achados if a.categoria == "salto_numeracao_inciso"]
        self.assertEqual(len(gaps), 1)
        self.assertIn("Art. 1", gaps[0].detalhe)
        self.assertIn("XI", gaps[0].detalhe)
        self.assertNotIn("IX", gaps[0].detalhe)

    def test_lc95_mixed_case_roman_inciso_negative_cases(self) -> None:
        text = (
            "Art. 1º Alineas e prosa fora de sequencia:\n"
            "VIII - oito:\n"
            "a) alinea a;\n"
            "b) alinea b;\n"
            "c) alinea c;\n"
            "d) alinea d;\n"
            "i) alinea i;\n"
            "v) alinea v;\n"
            "x) alinea x.\n"
            "Vi - o texto comum nao e inciso.\n"
            "Li - outro texto comum.\n"
            "Ci - mais texto comum.\n"
            "X - dez.\n"
            "Art. 2º Referencia quebrada e fronteira de paragrafo:\n"
            "VIII - conforme inciso\n"
            "Ix - citado na linha anterior;\n"
            "X - dez.\n"
            "§ 1º Novo paragrafo:\n"
            "Ix - nao deve atravessar fronteira de paragrafo;\n"
            "X - dez.\n"
            "Art. 3º Nao canonicos, sufixados, parciais e ponto em letra unica:\n"
            "I - um;\n"
            "Il - nao e dois;\n"
            "III - tres;\n"
            "iiII - nao e quatro;\n"
            "V - cinco;\n"
            "VIII - oito;\n"
            "Ix-A - sufixado nao recupera;\n"
            "X - dez;\n"
            "IX - nove;\n"
            "x. ponto em letra unica nao recupera;\n"
            "XI - onze;\n"
            "XII - doze;\n"
            "XiII - parcial sem quatorze nao recupera;\n"
            "XV - quinze.\n"
            "Art. 4º Maiusculo malformado bloqueia ponte e legado permanece intacto:\n"
            "I - um;\n"
            "II-A - dois A;\n"
            "III - tres;\n"
            "IV. quatro com ponto;\n"
            "V) cinco com parentese;\n"
            "IIII - malformado maiusculo;\n"
            "ViI - sete nao pode cruzar malformado;\n"
            "VIII - oito.\n"
            "Art. 5º Prosa ambigua exatamente na lacuna romana:\n"
            "V - inciso anterior;\n"
            "Vi - em consulta ao processo - que a medida era necessaria.\n"
            "VII - inciso posterior;\n"
            "L - cinquenta;\n"
            "Li - o relatorio anexo.\n"
            "LII - cinquenta e dois;\n"
            "C - cem;\n"
            "Ci - ciencia do fato.\n"
            "CII - cento e dois;\n"
            "D - quinhentos;\n"
            "Di - diante do exposto.\n"
            "DII - quinhentos e dois;\n"
            "M - mil;\n"
            "Mi - ministerio publico.\n"
            "MII - mil e dois.\n"
        )
        parsed = parse_norma_text(text)

        art1 = parsed.artigo_ocorrencias[0]
        self.assertEqual([i.desig for i in art1.incisos], [800, 1000])
        self.assertEqual(
            [a.desig for a in art1.incisos[0].alineas],
            [100, 200, 300, 400, 900, 2200, 2400],
        )
        self.assertFalse(art1.has_unparsed_inciso)

        art2 = parsed.artigo_ocorrencias[1]
        self.assertEqual([i.desig for i in art2.incisos], [800, 1000])
        self.assertEqual([i.desig for i in art2.paragrafos[0].incisos], [1000])
        self.assertFalse(art2.has_unparsed_inciso)
        self.assertFalse(art2.paragrafos[0].has_unparsed_inciso)

        art3 = parsed.artigo_ocorrencias[2]
        self.assertEqual(
            [i.desig for i in art3.incisos],
            [100, 300, 500, 800, 1000, 900, 1100, 1200, 1500],
        )
        self.assertFalse(art3.has_unparsed_inciso)

        art4 = parsed.artigo_ocorrencias[3]
        self.assertEqual([i.desig for i in art4.incisos], [100, 201, 300, 400, 500, 800])
        self.assertTrue(art4.has_unparsed_inciso)

        art5 = parsed.artigo_ocorrencias[4]
        self.assertEqual(
            [i.desig for i in art5.incisos],
            [500, 700, 5000, 5200, 10000, 10200, 50000, 50200, 100000, 100200],
        )
        self.assertFalse(art5.has_unparsed_inciso)

    def test_lc95_mixed_case_roman_inciso_fine_range_ownership(self) -> None:
        text = (
            "Art. 1º Penalidades:\n"
            "VIII - advertencia;\n"
            "Ix - multa de R$ 100,00 a R$ 500,00;\n"
            "X - multa de R$ 600,00 a R$ 900,00.\n"
            "§ 1º No paragrafo:\n"
            "VIII - advertencia;\n"
            "Ix - multa de 10 a 20 UFM;\n"
            "X - suspensao.\n"
            "Art. 2º Paragrafo malformado redefine dono da faixa:\n"
            "§ 1º Primeiro paragrafo:\n"
            "I - advertencia.\n"
            "§ a Paragrafo malformado:\n"
            "VIII - advertencia;\n"
            "Ix - multa de R$ 100,00 a R$ 500,00;\n"
            "X - suspensao.\n"
        )
        parsed = parse_norma_text(text)
        self.assertEqual(len(parsed.faixas_multa), 4)
        r0, r1, r2, r3 = parsed.faixas_multa
        self.assertEqual((r0.artigo, r0.paragrafo, r0.inciso), (100, 0, 900))
        self.assertEqual((r0.min_value, r0.max_value, r0.unit), (10000, 50000, "BRL"))
        self.assertEqual((r1.artigo, r1.paragrafo, r1.inciso), (100, 0, 1000))
        self.assertEqual((r1.min_value, r1.max_value, r1.unit), (60000, 90000, "BRL"))
        self.assertEqual((r2.artigo, r2.paragrafo, r2.inciso), (100, 100, 900))
        self.assertEqual((r2.min_value, r2.max_value, r2.unit), (1000, 2000, "UFM"))

        art2 = parsed.artigo_ocorrencias[1]
        self.assertEqual([i.desig for i in art2.paragrafos[0].incisos], [100])
        recovered_ix = next(i for i in art2.incisos if i.desig == 900)
        self.assertEqual(
            (r3.artigo, r3.paragrafo, r3.inciso),
            (recovered_ix.parent_artigo, recovered_ix.parent_paragrafo, recovered_ix.desig),
        )
        self.assertEqual((r3.artigo, r3.paragrafo, r3.inciso), (200, 0, 900))

    def test_generate_site_origin_law_id_and_deeplinks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data" / "mcr"
            (data_dir / "txt").mkdir(parents=True)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            dup_urn = "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2021-03-05;200"
            same_url_dup_urn = "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-04-06;300"

            catalog = [
                # Duplicate labels ("LO 100/2020") with different URNs
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                    "source_id": 1001,
                    "tipo_sigla": "LO",
                    "numero": "100",
                    "ano": 2020,
                    "data": "2020-01-10",
                    "ementa": "Primeira LO 100/2020.",
                    "url_norma": "https://example.org/norma/1001",
                    "url_pdf": None,
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-06-20;100",
                    "source_id": 1002,
                    "tipo_sigla": "LO",
                    "numero": "100",
                    "ano": 2020,
                    "data": "2020-06-20",
                    "ementa": "Segunda LO 100/2020.",
                    "url_norma": "https://example.org/norma/1002",
                    "url_pdf": None,
                },
                # Duplicate URNs with distinct SAPL URLs
                {
                    "urn": dup_urn,
                    "source_id": 2001,
                    "tipo_sigla": "LO",
                    "numero": "200",
                    "ano": 2021,
                    "data": "2021-03-05",
                    "ementa": "LO 200/2021 candidato A.",
                    "url_norma": "https://example.org/norma/2001",
                    "url_pdf": None,
                },
                {
                    "urn": dup_urn,
                    "source_id": 2002,
                    "tipo_sigla": "LO",
                    "numero": "200",
                    "ano": 2021,
                    "data": "2021-03-05",
                    "ementa": "LO 200/2021 candidato B.",
                    "url_norma": "https://example.org/norma/2002",
                    "url_pdf": None,
                },
                # Duplicate URNs with identical SAPL URL (unresolvably ambiguous)
                {
                    "urn": same_url_dup_urn,
                    "source_id": 3001,
                    "tipo_sigla": "LO",
                    "numero": "300",
                    "ano": 2022,
                    "data": "2022-04-06",
                    "ementa": "LO 300/2022 A.",
                    "url_norma": "https://example.org/norma/3000",
                    "url_pdf": None,
                },
                {
                    "urn": same_url_dup_urn,
                    "source_id": 3002,
                    "tipo_sigla": "LO",
                    "numero": "300",
                    "ano": 2022,
                    "data": "2022-04-06",
                    "ementa": "LO 300/2022 B.",
                    "url_norma": "https://example.org/norma/3000",
                    "url_pdf": None,
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")

            achados = [
                # Two findings for source_id 1001
                {
                    "id": "MCR-00001",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                    "norma_origem": "LO 100/2020",
                    "url_origem": "https://example.org/norma/1001",
                    "norma_alvo": "LO 100/2020",
                    "url_alvo": "https://example.org/norma/1001",
                    "detalhe": "Primeiro achado em 1001",
                    "trecho": "trecho 1",
                    "teorema": "thm_1",
                },
                {
                    "id": "MCR-00002",
                    "categoria": "numeracao_duplicada",
                    "grau": "certo",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                    "norma_origem": "LO 100/2020",
                    "url_origem": "https://example.org/norma/1001",
                    "norma_alvo": "LO 100/2020",
                    "url_alvo": "https://example.org/norma/1001",
                    "detalhe": "Segundo achado em 1001",
                    "trecho": "trecho 2",
                    "teorema": "thm_2",
                },
                # Duplicate URN disambiguated by exact url_origem/url_norma -> 2002
                {
                    "id": "MCR-00003",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "urn_origem": dup_urn,
                    "norma_origem": "LO 200/2021",
                    "url_origem": "https://example.org/norma/2002",
                    "norma_alvo": "LO 200/2021",
                    "url_alvo": "https://example.org/norma/2002",
                    "detalhe": "Desambiguado por URL",
                    "trecho": "trecho 3",
                    "teorema": "thm_3",
                },
                # Duplicate URN with empty url_origem -> ambiguous (None)
                {
                    "id": "MCR-00004",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "urn_origem": dup_urn,
                    "norma_origem": "LO 200/2021",
                    "url_origem": "",
                    "norma_alvo": "LO 200/2021",
                    "url_alvo": "",
                    "detalhe": "Ambíguo sem URL",
                    "trecho": "trecho 4",
                    "teorema": "thm_4",
                },
                # Duplicate URN where URL still matches 2 candidates -> ambiguous (None)
                {
                    "id": "MCR-00005",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "urn_origem": same_url_dup_urn,
                    "norma_origem": "LO 300/2022",
                    "url_origem": "https://example.org/norma/3000",
                    "norma_alvo": "LO 300/2022",
                    "url_alvo": "https://example.org/norma/3000",
                    "detalhe": "Ambíguo mesmo com URL",
                    "trecho": "trecho 5",
                    "teorema": "thm_5",
                },
                # Unmatched URN even though label and URL match 1002 -> must stay None
                {
                    "id": "MCR-00006",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2099-01-01;999",
                    "norma_origem": "LO 100/2020",
                    "url_origem": "https://example.org/norma/1002",
                    "norma_alvo": "LO 100/2020",
                    "url_alvo": "https://example.org/norma/1002",
                    "detalhe": "URN ausente no catálogo",
                    "trecho": "trecho 6",
                    "teorema": "thm_6",
                },
            ]
            resumo = {
                "normas_no_catalogo": len(catalog),
                "normas_com_texto": 0,
                "normas_revogadas_detectadas": 0,
                "total_achados": len(achados),
                "revogadas": {},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")

            out_html = docs_dir / "index.html"
            count = generate_site(res_dir, out_html, data_dir=data_dir)
            self.assertEqual(count, len(achados))

            site = _load_generated_site(out_html)
            html = site["html"]
            payload = site["payload"]
            rows_by_id = {r["id"]: r for r in payload["rows"]}
            self.assertEqual(rows_by_id["MCR-00001"]["origin_law_id"], 1001)
            self.assertEqual(rows_by_id["MCR-00002"]["origin_law_id"], 1001)
            self.assertEqual(rows_by_id["MCR-00003"]["origin_law_id"], 2002)
            self.assertIsNone(rows_by_id["MCR-00004"]["origin_law_id"])
            self.assertIsNone(rows_by_id["MCR-00005"]["origin_law_id"])
            self.assertIsNone(rows_by_id["MCR-00006"]["origin_law_id"])

            laws = json.loads((docs_dir / "laws.json").read_text(encoding="utf-8"))
            f_by_id = {l["id"]: l["f"] for l in laws}
            self.assertEqual(
                f_by_id,
                {1001: 2, 1002: 0, 2001: 0, 2002: 1, 3001: 0, 3002: 0},
            )

            self.assertIn('id="modal-achados"', html)
            self.assertIn('id="audit-findings-panel"', html)
            self.assertIn("auditLawHref", site["app_js"])
            self.assertIn("parseFindingsParams", site["app_js"])
            self.assertIn("applyRoute", site["app_js"])

    def test_evidence_spans_hashes_and_catalog_pointers(self) -> None:
        lc_base = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2010-05-10;10",
            source_id=10,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="10",
            ano=2010,
            data="2010-05-10",
            data_publicacao="2010-05-11",
            ementa="Norma base com acentuação",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/10",
            url_pdf=None,
        )
        lc_rep1 = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2015-03-01;20",
            source_id=20,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="20",
            ano=2015,
            data="2015-03-01",
            data_publicacao="2015-03-02",
            ementa="Primeira revogação",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/20",
            url_pdf=None,
        )
        lo_bad = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2018-06-15;5000",
            source_id=5000,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="5000",
            ano=2018,
            data="2018-06-15",
            data_publicacao="2018-06-10",
            ementa="Lei ordinária com múltiplos defeitos",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/5000",
            url_pdf=None,
        )
        lo_future = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-01-20;5400",
            source_id=5400,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="5400",
            ano=2022,
            data="2022-01-20",
            data_publicacao="2022-01-21",
            ementa="Lei futura",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/5400",
            url_pdf=None,
        )

        texts = {
            lc_base.urn: "Art. 1º Base.\nArt. 2º (Revogado)\n",
            lc_rep1.urn: "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n",
            lo_bad.urn: (
                "PREÂMBULO: Município de Marechal Cândido Rondon — Paraná.\n"
                "Art. 1º Fica aberto crédito adicional suplementar no valor de R$ 100.000,00 (duzentos mil reais):\n"
                "3.3.90.30.0000 - Material de Consumo R$ 40.000,00\n"
                "3.3.90.39.0000 - Serviços R$ 50.000,00\n"
                "TOTAL R$ 100.000,00\n"
                "Parágrafo único. Detalhe único.\n"
                "§ 1º Primeiro parágrafo conflitante.\n"
                "Art. 2º Aplica-se a Lei nº 5400/2022 e o art. 2º da Lei Complementar nº 10/2010.\n"
                "Art. 2º O relatório será entregue até 31 de abril de 2024, até 31º de abril de 2024 e até 31 de abríl de 2024, "
                "além de até 10 de maio de 2018 que que registra o art. 99 da Lei Complementar nº 20/2015.\n"
                "Art. 3º Fica revogada a Lei Complementar nº 10/2010.\n"
                "Art. 4º Revogam-se as disposições em contrário.\n"
            ),
            lo_future.urn: "Art. 1º Norma futura.\n",
        }
        metas = [lc_base, lc_rep1, lo_bad, lo_future]
        meta_by_urn = {m.urn: m for m in metas}
        parsed = {urn: parse_norma_text(txt) for urn, txt in texts.items()}
        achados, summary = analyze_corpus(metas, parsed)

        self.assertGreater(len(achados), 0)
        self.assertIn("por_extracao", summary)

        for a in achados:
            self.assertTrue(a.evidencias, f"{a.id} ({a.categoria}) is missing evidencias")
            for ev in a.evidencias:
                self.assertEqual(len(ev.sha256), 64)
                self.assertGreaterEqual(ev.inicio, 0)
                self.assertGreater(ev.fim, ev.inicio)
                self.assertGreaterEqual(ev.linha_inicio, 1)
                self.assertGreaterEqual(ev.linha_fim, ev.linha_inicio)
                if ev.tipo_fonte == "texto_extraido":
                    raw = texts[ev.urn]
                    self.assertEqual(raw[ev.inicio : ev.fim], ev.trecho_exato)
                    self.assertEqual(ev.sha256, hashlib.sha256(raw.encode("utf-8")).hexdigest())
                    self.assertEqual(ev.ponteiro_json, "")
                elif ev.tipo_fonte == "catalogo_sapl":
                    canon = canonical_catalog_record(meta_by_urn[ev.urn])
                    self.assertEqual(canon[ev.inicio : ev.fim], ev.trecho_exato)
                    self.assertEqual(ev.sha256, hashlib.sha256(canon.encode("utf-8")).hexdigest())
                    self.assertIsNotNone(ev.ponteiro_json)
                    self.assertTrue(ev.ponteiro_json.startswith("/"))
                    self.assertEqual(ev.snapshot, f"catalog.json?source_id={ev.source_id}")
                else:
                    self.fail(f"Unexpected tipo_fonte: {ev.tipo_fonte}")

        impossible_dates = [a for a in achados if a.categoria == "data_impossivel"]
        self.assertEqual(len(impossible_dates), 3)
        by_quote = {a.evidencias[0].trecho_exato: a for a in impossible_dates}
        self.assertIn("31 de abril de 2024", by_quote)
        self.assertEqual(by_quote["31 de abril de 2024"].extracao, "verificada_no_kernel")
        self.assertIn("31º de abril de 2024", by_quote)
        self.assertEqual(by_quote["31º de abril de 2024"].extracao, "verificada_no_kernel")
        self.assertIn("31 de abríl de 2024", by_quote)
        self.assertEqual(by_quote["31 de abríl de 2024"].extracao, "nao_verificada")

        pub_before_sancao = [a for a in achados if a.categoria == "publicacao_anterior_sancao"]
        self.assertEqual(len(pub_before_sancao), 1)
        self.assertEqual(pub_before_sancao[0].extracao, "verificada_no_kernel")
        self.assertEqual(
            [ev.ponteiro_json for ev in pub_before_sancao[0].evidencias],
            ["/data", "/data_publicacao"],
        )

        credit_findings = [a for a in achados if a.categoria == "credito_adicional_soma_incorreta"]
        self.assertEqual(len(credit_findings), 1)
        self.assertEqual(credit_findings[0].extracao, "verificada_no_kernel")
        self.assertIn("bloco_credito", [ev.papel for ev in credit_findings[0].evidencias])

        numeral_findings = [a for a in achados if a.categoria == "numeral_extenso_divergente"]
        self.assertEqual(len(numeral_findings), 1)
        self.assertEqual(numeral_findings[0].extracao, "verificada_no_kernel")

        # Saved catalog with nonconsecutive source_ids (and 1-record catalog) must resolve locator + pointers.
        with tempfile.TemporaryDirectory() as tmp:
            cat_path = Path(tmp) / "catalog.json"
            save_catalog([lo_bad], cat_path)
            for ev, expected_val in zip(
                pub_before_sancao[0].evidencias,
                [lo_bad.data, lo_bad.data_publicacao],
            ):
                self.assertEqual(ev.snapshot, f"catalog.json?source_id={lo_bad.source_id}")
                canon, resolved_val = resolve_catalog_evidence(cat_path, ev)
                self.assertEqual(resolved_val, expected_val)
                self.assertEqual(canon[ev.inicio : ev.fim], ev.trecho_exato)

            multi_cat_path = Path(tmp) / "catalog_multi.json"
            save_catalog(metas, multi_cat_path)
            for a in achados:
                for ev in a.evidencias:
                    if ev.tipo_fonte == "catalogo_sapl":
                        canon, _ = resolve_catalog_evidence(multi_cat_path, ev)
                        self.assertEqual(canon[ev.inicio : ev.fim], ev.trecho_exato)

        # Changing 1 byte outside the quote must change the SHA-256 snapshot digest.
        altered_texts = dict(texts)
        altered_texts[lo_bad.urn] = texts[lo_bad.urn] + " "
        altered_parsed = {urn: parse_norma_text(txt) for urn, txt in altered_texts.items()}
        altered_achados, _ = analyze_corpus(metas, altered_parsed)
        orig_date_ev = by_quote["31 de abril de 2024"].evidencias[0]
        alt_date_ev = [
            a.evidencias[0]
            for a in altered_achados
            if a.categoria == "data_impossivel" and a.evidencias[0].trecho_exato == "31 de abril de 2024"
        ][0]
        self.assertEqual(orig_date_ev.trecho_exato, alt_date_ev.trecho_exato)
        self.assertNotEqual(orig_date_ev.sha256, alt_date_ev.sha256)

    def test_heading_spans_ignore_leading_blank_lines(self) -> None:
        meta = self._mk_meta(7777, data="2024-06-15", ano=2024)
        text = (
            "Art. 1º Dispõe sobre teste.\n"
            "\n"
            "Art. 2º Primeira ocorrência.\n"
            "\n"
            "  § 1º Primeiro parágrafo.\n"
            "\n"
            "  § 1º Parágrafo duplicado.\n"
            "\n"
            "  I - Primeiro inciso;\n"
            "\n"
            "  I - Inciso duplicado;\n"
            "\n"
            "  a) primeira alínea;\n"
            "\n"
            "  a) alínea duplicada.\n"
            "\n"
            "Art. 2º Segunda ocorrência.\n"
        )
        parsed = {meta.urn: parse_norma_text(text)}
        achados, _ = analyze_corpus([meta], parsed)

        dup_art = [a for a in achados if a.categoria == "numeracao_duplicada"]
        self.assertEqual(len(dup_art), 1)
        self.assertEqual(dup_art[0].extracao, "verificada_no_kernel")
        self.assertEqual(dup_art[0].evidencias[-1].papel, "recorte_estrutural")
        self.assertEqual(
            [
                (ev.trecho_exato, ev.linha_inicio, ev.linha_fim)
                for ev in dup_art[0].evidencias
                if ev.papel != "recorte_estrutural"
            ],
            [
                ("Art. 2º Primeira ocorrência.", 3, 3),
                ("Art. 2º Segunda ocorrência.", 17, 17),
            ],
        )

        dup_par = [a for a in achados if a.categoria == "paragrafo_duplicado"]
        self.assertEqual(len(dup_par), 1)
        self.assertEqual(dup_par[0].extracao, "verificada_no_kernel")
        self.assertEqual(dup_par[0].evidencias[-1].papel, "recorte_estrutural")
        self.assertEqual(
            [
                (ev.trecho_exato, ev.linha_inicio, ev.linha_fim)
                for ev in dup_par[0].evidencias
                if ev.papel != "recorte_estrutural"
            ],
            [
                ("§ 1º Primeiro parágrafo.", 5, 5),
                ("§ 1º Parágrafo duplicado.", 7, 7),
            ],
        )

        dup_inc = [a for a in achados if a.categoria == "inciso_duplicado"]
        self.assertEqual(len(dup_inc), 1)
        self.assertEqual(dup_inc[0].extracao, "verificada_no_kernel")
        self.assertEqual(dup_inc[0].evidencias[-1].papel, "recorte_estrutural")
        self.assertEqual(
            [
                (ev.trecho_exato, ev.linha_inicio, ev.linha_fim)
                for ev in dup_inc[0].evidencias
                if ev.papel != "recorte_estrutural"
            ],
            [
                ("I - Primeiro inciso;", 9, 9),
                ("I - Inciso duplicado;", 11, 11),
            ],
        )

        dup_al = [a for a in achados if a.categoria == "alinea_duplicada"]
        self.assertEqual(len(dup_al), 1)
        self.assertEqual(dup_al[0].extracao, "verificada_no_kernel")
        self.assertEqual(dup_al[0].evidencias[-1].papel, "recorte_estrutural")
        self.assertEqual(
            [
                (ev.trecho_exato, ev.linha_inicio, ev.linha_fim)
                for ev in dup_al[0].evidencias
                if ev.papel != "recorte_estrutural"
            ],
            [
                ("a) primeira alínea;", 13, 13),
                ("a) alínea duplicada.", 15, 15),
            ],
        )

        for a in achados:
            for ev in a.evidencias:
                self.assertLess(ev.inicio, ev.fim)
                self.assertEqual(text[ev.inicio : ev.fim], ev.trecho_exato)

    def test_inserting_a_rule_preserves_other_proof_shards_and_links(self) -> None:
        entries = [
            (_make_meta(i, "LO", str(i), "2024-06-15"), "Art. 1º Prazo: 31 de abril de 2024.\n")
            for i in range(1, 5)
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "resultados"
            shards = root / "BrLaw" / "Achados"

            def generate(rows):
                findings, summary = _run_fixture(rows)
                write_results(findings, summary, out)
                generate_lean(out / "achados.json", root, shard_size=2)
                return {a.id: a.teorema for a in findings}

            generate(entries[:2])
            single = shards / "Mcr.lean"
            content = single.read_bytes()
            generate(entries[1::-1])
            self.assertEqual(single.read_bytes(), content)

            original = generate(entries)
            self.assertFalse(single.exists())
            self.assertEqual(len(original), 4)
            before = {p: p.read_bytes() for p in shards.glob("*.lean")}
            self.assertGreaterEqual(len(before), 2)
            for path in before:
                os.utime(path, (1, 1))
            extra = (_make_meta(5, "LO", "5", "2024-06-15"), "Art. 1º Um.\nArt. 3º Três.\n")
            updated = generate([extra, *reversed(entries)])
            self.assertGreater(len(updated), len(original))
            self.assertLessEqual(original.items(), updated.items())
            for path, content in before.items():
                self.assertEqual(path.read_bytes(), content)
                self.assertEqual(path.stat().st_mtime, 1)
                self.assertNotIn(b"import BrLaw.Evidencia.Estrutura", content)
            links = _index_lean_theorems(root)
            self.assertEqual(set(links), set(updated.values()))
            for theorem, url in links.items():
                filename, line = url.rsplit("/", 1)[1].split("#L")
                code = (shards / filename).read_text(encoding="utf-8").splitlines()
                self.assertTrue(code[int(line) - 1].startswith(f"theorem {theorem} :"), url)

            self.assertEqual(generate(entries), original)
            self.assertEqual(set(shards.glob("*.lean")), set(before))

    def test_tampered_or_missing_verified_evidence_fails_generation(self) -> None:
        meta = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;7001",
            source_id=7001,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="7001",
            ano=2024,
            data="2024-06-15",
            data_publicacao="2024-06-20",
            ementa="Teste data impossível",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/7001",
            url_pdf=None,
        )
        text = "Art. 1º O prazo encerra em 31 de abril de 2024.\n"
        achados, summary = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
        date_findings = [a for a in achados if a.categoria == "data_impossivel"]
        self.assertEqual(len(date_findings), 1)
        self.assertEqual(date_findings[0].extracao, "verificada_no_kernel")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(date_findings, summary, out_dir)
            achados_path = out_dir / "achados.json"
            raw_items = json.loads(achados_path.read_text(encoding="utf-8"))

            # Tamper payload numbers while keeping the exact quote "31 de abril de 2024" -> must fail fast.
            tampered = json.loads(json.dumps(raw_items))
            tampered[0]["payload"]["dia"] = 30
            tampered[0]["payload"]["mes"] = 2
            tampered_path = out_dir / "tampered.json"
            tampered_path.write_text(json.dumps(tampered), encoding="utf-8")
            with self.assertRaises(ValueError):
                generate_lean(tampered_path, root, module_name="Tampered")

            # Remove evidencias on a verificada_no_kernel finding -> must fail fast.
            missing_ev = json.loads(json.dumps(raw_items))
            missing_ev[0]["evidencias"] = []
            missing_path = out_dir / "missing.json"
            missing_path.write_text(json.dumps(missing_ev), encoding="utf-8")
            with self.assertRaises(ValueError):
                generate_lean(missing_path, root, module_name="Missing")

            # Valid generation compiles with Lean 4 kernel, whereas tampering the Lean theorem fails kernel check.
            n = generate_lean(achados_path, root, module_name="Valid")
            self.assertEqual(n, 1)
            valid_lean = root / "BrLaw" / "Achados" / "Valid.lean"
            valid_root = root / "BrLaw" / "Achados.lean"
            valid_code = valid_lean.read_text(encoding="utf-8")
            valid_root_code = valid_root.read_text(encoding="utf-8")
            self.assertIn("BrLaw.Evidencia.DataExtraidaConfere", valid_code)

            # Rejecting a tampered regeneration into the same module_name preserves prior files intact.
            with self.assertRaises(ValueError):
                generate_lean(tampered_path, root, module_name="Valid")
            self.assertTrue(valid_lean.exists())
            self.assertEqual(valid_lean.read_text(encoding="utf-8"), valid_code)
            self.assertEqual(valid_root.read_text(encoding="utf-8"), valid_root_code)

            # Rejecting a bad later shard preserves all prior shards and Achados.lean intact.
            two_valid = [json.loads(json.dumps(raw_items[0])), json.loads(json.dumps(raw_items[0]))]
            two_valid[1]["id"] = "MCR-00002"
            two_valid[1]["teorema"] = "thm_data_2"
            two_valid_path = out_dir / "two_valid.json"
            two_valid_path.write_text(json.dumps(two_valid), encoding="utf-8")
            self.assertEqual(generate_lean(two_valid_path, root, module_name="Shard", shard_size=1), 2)
            shard1, shard2 = sorted((root / "BrLaw" / "Achados").glob("Shard*.lean"))
            prior_shard1 = shard1.read_text(encoding="utf-8")
            prior_shard2 = shard2.read_text(encoding="utf-8")
            prior_root = valid_root.read_text(encoding="utf-8")

            two_bad = json.loads(json.dumps(two_valid))
            two_bad[1]["payload"]["dia"] = 30
            two_bad[1]["payload"]["mes"] = 2
            two_bad_path = out_dir / "two_bad.json"
            two_bad_path.write_text(json.dumps(two_bad), encoding="utf-8")
            with self.assertRaises(ValueError):
                generate_lean(two_bad_path, root, module_name="Shard", shard_size=1)
            self.assertEqual(shard1.read_text(encoding="utf-8"), prior_shard1)
            self.assertEqual(shard2.read_text(encoding="utf-8"), prior_shard2)
            self.assertEqual(valid_root.read_text(encoding="utf-8"), prior_root)

            # LC 95 article formatting verified evidence tampering checks.
            lc95_text = "Art. 1º Um.\nArt. 10º Dez com ordinal indevido.\n"
            lc95_achados, lc95_summary = analyze_corpus([meta], {meta.urn: parse_norma_text(lc95_text)})
            lc95_findings = [a for a in lc95_achados if a.categoria == "formatacao_artigo_lc95"]
            self.assertEqual(len(lc95_findings), 1)
            self.assertEqual(lc95_findings[0].extracao, "verificada_no_kernel")
            lc95_out = root / "lc95_res"
            write_results(lc95_findings, lc95_summary, lc95_out)
            lc95_raw = json.loads((lc95_out / "achados.json").read_text(encoding="utf-8"))

            lc95_mutations = [
                ("tampered_numero", lambda it: it["payload"].__setitem__("numero", 11)),
                ("tampered_heading_quote", lambda it: it["evidencias"][0].__setitem__("trecho_exato", "Art. 10. Dez correto.")),
                ("missing_sanction_ev", lambda it: it.__setitem__("evidencias", [it["evidencias"][0]])),
                ("wrong_pointer", lambda it: it["evidencias"][1].__setitem__("ponteiro_json", "/data_publicacao")),
                ("pre_cutoff_date", lambda it: (
                    it["payload"].__setitem__("data_sancao", 19980527),
                    it["evidencias"][1].__setitem__("trecho_exato", '"data":"1998-05-27"'),
                )),
                ("malformed_date", lambda it: (
                    it["payload"].__setitem__("data_sancao", 20240230),
                    it["evidencias"][1].__setitem__("trecho_exato", '"data":"2024-02-30"'),
                )),
                ("mismatched_source_id", lambda it: it["evidencias"][1].__setitem__("source_id", 7002)),
                ("mismatched_urn", lambda it: it["evidencias"][1].__setitem__("urn", meta.urn + "9")),
                (
                    "zero_width_heading_span",
                    lambda it: it["evidencias"][0].__setitem__("fim", it["evidencias"][0]["inicio"]),
                ),
                (
                    "zero_width_sanction_span",
                    lambda it: it["evidencias"][1].__setitem__("fim", it["evidencias"][1]["inicio"]),
                ),
            ]
            for mut_name, mut_fn in lc95_mutations:
                with self.subTest(lc95_mutation=mut_name):
                    mutated = json.loads(json.dumps(lc95_raw))
                    mut_fn(mutated[0])
                    mut_path = lc95_out / f"{mut_name}.json"
                    mut_path.write_text(json.dumps(mutated), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        generate_lean(mut_path, root, module_name=f"Bad_{mut_name}")

    def test_verified_evidence_theorems_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(self, "verify extracted-evidence theorems under Lean")
        meta = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;7001",
            source_id=7001,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="7001",
            ano=2024,
            data="2024-06-15",
            data_publicacao="2024-06-10",
            ementa="Teste todas as seis categorias verificadas no kernel",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/7001",
            url_pdf=None,
        )
        text = (
            "Art. 1º Fica aberto crédito adicional suplementar no valor de R$ 100.000,00 (duzentos mil reais):\n"
            "3.3.90.30.0000 - Material de Consumo R$ 40.000,00\n"
            "3.3.90.39.0000 - Serviços R$ 50.000,00\n"
            "TOTAL R$ 100.000,00\n"
            "Art. 2º O relatório será entregue até 1º de junho de 2024 e o prazo encerra em 31 de abril de 2024.\n"
            "Art. 3º Pela infração ao art. 2º desta Lei, aplicável ao proprietário, multa de 80 a 30 UFM.\n"
            "Art. 10º Dez com ordinal indevido.\n"
        )
        achados, summary = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
        expected_cats = {
            "data_impossivel",
            "formatacao_artigo_lc95",
            "publicacao_anterior_sancao",
            "prazo_vencido_na_publicacao",
            "numeral_extenso_divergente",
            "credito_adicional_soma_incorreta",
            "multa_faixa_invertida",
        }
        verified = [a for a in achados if a.categoria in expected_cats]
        self.assertEqual({a.categoria for a in verified}, expected_cats)
        for a in verified:
            self.assertEqual(a.extracao, "verificada_no_kernel", f"{a.categoria} was not verified")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(verified, summary, out_dir)
            achados_path = out_dir / "achados.json"
            self.assertEqual(generate_lean(achados_path, root, module_name="ValidAll"), len(verified))
            valid_lean = root / "BrLaw" / "Achados" / "ValidAll.lean"
            valid_code = valid_lean.read_text(encoding="utf-8")
            self.assertIn("BrLaw.Evidencia.DataExtraidaConfere", valid_code)
            self.assertIn("BrLaw.Evidencia.ArtigoFormatacaoLC95Confere", valid_code)
            self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", valid_code)

            repo_root = Path(__file__).resolve().parent.parent
            ok = subprocess.run(
                [lake, "env", "lean", str(valid_lean)],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(ok.returncode, 0, ok.stderr + ok.stdout)

            tampered_lean = root / "BrLaw" / "Achados" / "TamperedLean.lean"
            tampered_code = valid_code.replace(" 31 4 2024 :=", " 30 2 2024 :=")
            self.assertNotEqual(tampered_code, valid_code)
            tampered_lean.write_text(tampered_code, encoding="utf-8")
            bad = subprocess.run(
                [lake, "env", "lean", str(tampered_lean)],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(bad.returncode, 0, "Tampered DataExtraidaConfere theorem unexpectedly compiled")

            # Bypass Python validation by mutating generated Lean literals for ArtigoFormatacaoLC95Confere.
            lc95_lean_mutations = [
                ("lc95_tampered_numero", " 10 true true 20240615 :=", " 11 true true 20240615 :="),
                ("lc95_tampered_cutoff", '\\"data\\":\\"2024-06-15\\"', '\\"data\\":\\"1998-05-27\\"'),
                ("lc95_tampered_origin", 'ponteiroJson := "/data"', 'ponteiroJson := "/data_publicacao"'),
            ]
            for mut_name, old_lit, new_lit in lc95_lean_mutations:
                with self.subTest(lean_mutation=mut_name):
                    mut_code = valid_code.replace(old_lit, new_lit, 1)
                    self.assertNotEqual(mut_code, valid_code)
                    mut_lean = root / "BrLaw" / "Achados" / f"{mut_name}.lean"
                    mut_lean.write_text(mut_code, encoding="utf-8")
                    res = subprocess.run(
                        [lake, "env", "lean", str(mut_lean)],
                        cwd=repo_root,
                        capture_output=True,
                        text=True,
                    )
                    self.assertNotEqual(
                        res.returncode,
                        0,
                        f"Tampered ArtigoFormatacaoLC95Confere ({mut_name}) unexpectedly compiled",
                    )

            # High-symbol canonical Roman numeral (288 = CCLXXXVIII) must compile in Lean without fuel truncation.
            meta_288 = self._mk_meta(91288, data="2024-06-15", ano=2024)
            txt_288 = (
                "Art. 1º Regra:\n"
                "CCLXXXVIII - primeiro item duzentos e oitenta e oito;\n"
                "CCLXXXVIII - segundo item duzentos e oitenta e oito.\n"
            )
            ach_288, _ = analyze_corpus([meta_288], {meta_288.urn: parse_norma_text(txt_288)})
            dup_288 = [a for a in ach_288 if a.categoria == "inciso_duplicado"]
            self.assertEqual(len(dup_288), 1)
            self.assertEqual(dup_288[0].extracao, "verificada_no_kernel")
            code_288, count_288 = _render_module("Roman288", [asdict(dup_288[0])])
            self.assertEqual(count_288, 1)
            self.assertIn("BrLaw.Evidencia.DuplicadoExtraidoConfere", code_288)
            self.assertIn(".inciso [28800]", code_288)
            lean_288 = root / "BrLaw" / "Achados" / "Roman288.lean"
            lean_288.write_text(code_288, encoding="utf-8")
            ok_288 = subprocess.run(
                [lake, "env", "lean", str(lean_288)],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                ok_288.returncode,
                0,
                f"Expected CCLXXXVIII DuplicadoExtraidoConfere theorem to compile:\n{ok_288.stdout}\n{ok_288.stderr}",
            )

            # Nonbreaking space (U+00A0) after Art. period must compile in Lean identically to Python.
            meta_nbsp = self._mk_meta(91289, data="2024-06-15", ano=2024)
            txt_nbsp = "Art.\u00a01º Um.\nArt. 3º Três.\n"
            ach_nbsp, _ = analyze_corpus([meta_nbsp], {meta_nbsp.urn: parse_norma_text(txt_nbsp)})
            gap_nbsp = [a for a in ach_nbsp if a.categoria == "salto_numeracao_artigo"]
            self.assertEqual(len(gap_nbsp), 1)
            self.assertEqual(gap_nbsp[0].extracao, "verificada_no_kernel")
            code_nbsp, count_nbsp = _render_module("NbspGap", [asdict(gap_nbsp[0])])
            self.assertEqual(count_nbsp, 1)
            self.assertIn("BrLaw.Evidencia.SaltoExtraidoConfere", code_nbsp)
            self.assertIn(".artigo 100 300", code_nbsp)
            lean_nbsp = root / "BrLaw" / "Achados" / "NbspGap.lean"
            lean_nbsp.write_text(code_nbsp, encoding="utf-8")
            ok_nbsp = subprocess.run(
                [lake, "env", "lean", str(lean_nbsp)],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                ok_nbsp.returncode,
                0,
                f"Expected U+00A0 SaltoExtraidoConfere theorem to compile:\n{ok_nbsp.stdout}\n{ok_nbsp.stderr}",
            )

            # Compact Roman hyphen (e.g. "V- ações;", "VII-", "XI-") must compile in Lean identically to Python.
            meta_compact = self._mk_meta(91291, data="2024-06-15", ano=2024)
            txt_compact = (
                "Art. 1º Compete ao órgão:\n"
                "V- ações iniciais;\n"
                "VI - ações intermediárias;\n"
                "V- ações repetidas;\n"
                "VII- ações finais;\n"
                "XI- ações complementares;\n"
            )
            ach_compact, _ = analyze_corpus(
                [meta_compact], {meta_compact.urn: parse_norma_text(txt_compact)}
            )
            dup_compact = [a for a in ach_compact if a.categoria == "inciso_duplicado"]
            self.assertEqual(len(dup_compact), 1)
            self.assertEqual(dup_compact[0].extracao, "verificada_no_kernel")
            code_compact, count_compact = _render_module("CompactHyphen", [asdict(dup_compact[0])])
            self.assertEqual(count_compact, 1)
            self.assertIn("BrLaw.Evidencia.DuplicadoExtraidoConfere", code_compact)
            self.assertIn(".inciso [500]", code_compact)
            lean_compact = root / "BrLaw" / "Achados" / "CompactHyphen.lean"
            lean_compact.write_text(code_compact, encoding="utf-8")
            ok_compact = subprocess.run(
                [lake, "env", "lean", "-M", "2048", str(lean_compact)],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                ok_compact.returncode,
                0,
                f"Expected compact Roman hyphen DuplicadoExtraidoConfere theorem to compile:\n{ok_compact.stdout}\n{ok_compact.stderr}",
            )

            # Long structural span (~6,900 codepoints, reproducing the MCR-01036 / 6,939-char worst-case
            # failure shape) must emit chunked `trechoPartes` and compile under -M 2048 via decide +kernel.
            meta_long = self._mk_meta(91290, data="2024-06-15", ano=2024)
            filler_line = (
                "Disposição regulamentar contínua com acentuação portuguesa: "
                "órgãos municipais, funções administrativas, parágrafos, dotações e critérios técnicos.\n"
            )
            txt_long = (
                "Art. 1º Disposição introdutória.\n"
                "Art. 2º Regra inicial com corpo normativo extenso.\n"
                + filler_line * 44
                + "Art. 2º Repetição após recorte extenso em múltiplos blocos UTF-8.\n"
            )
            self.assertGreater(len(txt_long), 6000)
            self.assertLess(len(txt_long), 8192)
            ach_long, _ = analyze_corpus([meta_long], {meta_long.urn: parse_norma_text(txt_long)})
            dup_long = [a for a in ach_long if a.categoria == "numeracao_duplicada"]
            self.assertEqual(len(dup_long), 1)
            self.assertEqual(dup_long[0].extracao, "verificada_no_kernel")
            code_long, count_long = _render_module("LongRecorte", [asdict(dup_long[0])])
            self.assertEqual(count_long, 1)
            self.assertIn("trechoPartes := [", code_long)
            self.assertIn('trechoExato := "", ', code_long)
            self.assertIn("BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes", code_long)
            self.assertIn("decide +kernel", code_long)
            self.assertNotIn("native_decide", code_long)
            self.assertNotIn("sorry", code_long)
            self.assertNotIn("axiom ", code_long)
            lean_long = root / "BrLaw" / "Achados" / "LongRecorte.lean"
            lean_long.write_text(code_long, encoding="utf-8")
            ok_long = subprocess.run(
                [lake, "env", "lean", "-M", "2048", str(lean_long)],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                ok_long.returncode,
                0,
                f"Expected ~6.9k-char chunked DuplicadoExtraidoConfere theorem to compile under -M 2048:\n{ok_long.stdout}\n{ok_long.stderr}",
            )

            meta_single = self._mk_meta(91295, data="2024-06-15", ano=2024)
            txt_single = (
                "Art. 1º "
                + ("disposição regulamentar " * 305)
                + "\nArt. 1º Repetição após linha física longa única.\n"
            )
            self.assertGreater(len(txt_single), 7000)
            self.assertLess(len(txt_single), 8192)
            ach_single, _ = analyze_corpus([meta_single], {meta_single.urn: parse_norma_text(txt_single)})
            dup_single = [a for a in ach_single if a.categoria == "numeracao_duplicada"]
            self.assertEqual(len(dup_single), 1)
            self.assertEqual(dup_single[0].extracao, "verificada_no_kernel")
            code_single, count_single = _render_module("LongSingleLineRecorte", [asdict(dup_single[0])])
            self.assertEqual(count_single, 1)
            self.assertIn("BrLaw.Evidencia.escanearParte_sem_quebra", code_single)
            self.assertIn("decide +kernel", code_single)
            self.assertNotIn("native_decide", code_single)
            self.assertNotIn("sorry", code_single)
            self.assertNotIn("axiom ", code_single)
            lean_single = root / "BrLaw" / "Achados" / "LongSingleLineRecorte.lean"
            lean_single.write_text(code_single, encoding="utf-8")
            ok_single = subprocess.run(
                [lake, "env", "lean", "-M", "2048", str(lean_single)],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                ok_single.returncode,
                0,
                f"Expected ~7.3k-char single-line DuplicadoExtraidoConfere theorem to compile under -M 2048:\n{ok_single.stdout}\n{ok_single.stderr}",
            )

            meta_acc = self._mk_meta(91297, data="2024-06-15", ano=2024)
            txt_acc = (
                "Art. 1º Disposições gerais:\n"
                "I - primeira regra municipal.\n"
                + ("Observação complementar de controle interno.\n" * 6)
                + "Observação (revogådo).\n"
                + "I - primeira regra repetida.\n"
            )
            self.assertGreater(len(txt_acc.encode("utf-8")), 192)
            ach_acc, _ = analyze_corpus([meta_acc], {meta_acc.urn: parse_norma_text(txt_acc)})
            dup_acc = [a for a in ach_acc if a.categoria == "inciso_duplicado"]
            self.assertEqual(len(dup_acc), 1)
            self.assertEqual(dup_acc[0].extracao, "verificada_no_kernel")
            code_acc, count_acc = _render_module("AccentedRevokedMarker", [asdict(dup_acc[0])])
            self.assertEqual(count_acc, 1)
            self.assertIn("trechoPartes := [", code_acc)
            self.assertIn("(.texto, true)", code_acc)
            self.assertIn("decide +kernel", code_acc)
            lean_acc = root / "BrLaw" / "Achados" / "AccentedRevokedMarker.lean"
            lean_acc.write_text(code_acc, encoding="utf-8")
            ok_acc = subprocess.run(
                [lake, "env", "lean", "-M", "2048", str(lean_acc)],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                ok_acc.returncode,
                0,
                f"Expected chunked duplicate-inciso theorem with accented '(revogådo)' marker to compile under -M 2048:\n{ok_acc.stdout}\n{ok_acc.stderr}",
            )

    def test_compact_roman_hyphen_and_coupled_suffix_forms(self) -> None:
        # Compact Roman hyphens ("I-", "V-", "VII-", "XI-") parse as plain incisos.
        meta_ok = self._mk_meta(91292, data="2024-06-15", ano=2024)
        txt_ok = (
            "Art. 1º Regras:\n"
            "I- primeiro;\n"
            "V- quinto;\n"
            "V- quinto repetido;\n"
            "VII- sétimo;\n"
            "XI- décimo primeiro;\n"
        )
        ach_ok, _ = analyze_corpus([meta_ok], {meta_ok.urn: parse_norma_text(txt_ok)})
        dups_ok = [a for a in ach_ok if a.categoria == "inciso_duplicado"]
        self.assertEqual(len(dups_ok), 1)
        self.assertEqual(dups_ok[0].extracao, "verificada_no_kernel")
        self.assertEqual(dups_ok[0].payload["duplicados"], [500])

        # Coupled suffix forms ("V-A - ...", "Art. 1º-A", "§ 1º-A") stay distinct from base numbers.
        meta_sfx = self._mk_meta(91293, data="2024-06-15", ano=2024)
        txt_sfx = (
            "Art. 1º Caput.\n"
            "§ 1º Primeiro.\n"
            "§ 1º-A Acrescido.\n"
            "V - quinto;\n"
            "V-A - quinto A;\n"
            "Art. 1º-A Artigo acrescido.\n"
        )
        ach_sfx, _ = analyze_corpus([meta_sfx], {meta_sfx.urn: parse_norma_text(txt_sfx)})
        dup_cats = {a.categoria for a in ach_sfx}
        self.assertNotIn("inciso_duplicado", dup_cats)
        self.assertNotIn("paragrafo_duplicado", dup_cats)
        self.assertNotIn("numeracao_duplicada", dup_cats)

        # Malformed coupled suffixes ("V-AB", "V-a", "V-1", "V-A-B", "V--", "Art. 1º--A", "§ 1º--A") are rejected as headings.
        from scripts.analyze import (
            _decode_article_heading_strict,
            _decode_inciso_heading_strict,
            _decode_paragraph_heading_strict,
        )

        self.assertEqual(_decode_inciso_heading_strict("V- ações;"), 500)
        self.assertEqual(_decode_inciso_heading_strict("VII- ações;"), 700)
        self.assertEqual(_decode_inciso_heading_strict("XI- ações;"), 1100)
        self.assertEqual(_decode_inciso_heading_strict("V-A - ações;"), 501)
        self.assertEqual(_decode_inciso_heading_strict("V-A- ações;"), 501)
        for bad_line in (
            "V-AB - inválido;",
            "V-a - inválido;",
            "V-1 - inválido;",
            "V-A-B - inválido;",
            "V-- inválido;",
        ):
            self.assertIsNone(
                _decode_inciso_heading_strict(bad_line),
                f"Expected malformed coupled suffix {bad_line!r} to be rejected",
            )
            meta_bad = self._mk_meta(91294, data="2024-06-15", ano=2024)
            txt_bad = f"Art. 1º Regras:\nV - quinto;\n{bad_line}\n"
            ach_bad, _ = analyze_corpus([meta_bad], {meta_bad.urn: parse_norma_text(txt_bad)})
            dups_bad = [a for a in ach_bad if a.categoria == "inciso_duplicado"]
            self.assertEqual(
                dups_bad,
                [],
                f"Malformed coupled suffix {bad_line!r} must not parse as duplicate inciso V",
            )

        self.assertIsNone(_decode_article_heading_strict("Art. 1º--A texto."))
        self.assertIsNone(_decode_paragraph_heading_strict("§ 1º--A texto."))
        meta_double_dash = self._mk_meta(91296, data="2024-06-15", ano=2024)
        txt_double_dash = (
            "Art. 1º Regra inicial.\n"
            "§ 1º Primeiro.\n"
            "§ 1º--A texto.\n"
            "Art. 1º--A texto.\n"
        )
        ach_dd, _ = analyze_corpus(
            [meta_double_dash], {meta_double_dash.urn: parse_norma_text(txt_double_dash)}
        )
        dd_verified = [
            a
            for a in ach_dd
            if a.categoria in ("numeracao_duplicada", "paragrafo_duplicado")
            and a.extracao == "verificada_no_kernel"
        ]
        self.assertEqual(
            dd_verified,
            [],
            "Repeated attached dashes ('Art. 1º--A', '§ 1º--A') must never certify a duplicate in the kernel",
        )
        dd_code, _ = _render_module("DoubleDashNeg", [asdict(a) for a in ach_dd])
        self.assertNotIn("DuplicadoExtraidoConfere", dd_code)

    def test_sequence_duplicate_and_repeated_word_verified_and_tampered(self) -> None:
        cases = [
            (
                "palavra_repetida",
                "Art. 1º O conselho conselho deliberará mensalmente.\n",
                "BrLaw.Evidencia.PalavraRepetidaExtraidaConfere",
                False,
            ),
            (
                "numeracao_duplicada",
                "Art. 1º Um.\nArt. 2º Dois A.\nArt. 2º Dois B.\nArt. 3º Três.\n",
                "BrLaw.Evidencia.DuplicadoExtraidoConfere",
                True,
            ),
            (
                "paragrafo_duplicado",
                "Art. 1º Regra.\n§ 1º Um.\n§ 2º Dois A.\n§ 2º Dois B.\n",
                "BrLaw.Evidencia.DuplicadoExtraidoConfere",
                True,
            ),
            (
                "inciso_duplicado",
                "Art. 1º Regra:\nI - um;\nII - dois A;\nII - dois B.\n",
                "BrLaw.Evidencia.DuplicadoExtraidoConfere",
                True,
            ),
            (
                "alinea_duplicada",
                "Art. 1º Regra:\nI - um:\na) a;\nb) b1;\nb) b2.\n",
                "BrLaw.Evidencia.DuplicadoExtraidoConfere",
                True,
            ),
            (
                "salto_numeracao_artigo",
                "Art. 1º Um.\nArt. 2º Dois.\nArt. 4º Quatro.\n",
                "BrLaw.Evidencia.SaltoExtraidoConfere",
                True,
            ),
            (
                "salto_numeracao_paragrafo",
                "Art. 1º Regra.\n§ 1º Um.\n§ 3º Três.\n",
                "BrLaw.Evidencia.SaltoExtraidoConfere",
                True,
            ),
            (
                "salto_numeracao_inciso",
                "Art. 1º Regra:\nI - um;\nIII - três.\n",
                "BrLaw.Evidencia.SaltoExtraidoConfere",
                True,
            ),
            (
                "salto_numeracao_alinea",
                "Art. 1º Regra:\nI - um:\na) um;\nc) três.\n",
                "BrLaw.Evidencia.SaltoExtraidoConfere",
                True,
            ),
            (
                "paragrafo_unico_com_numerado",
                "Art. 1º Regra.\nParágrafo único. Único.\n§ 1º Numerado.\n",
                "BrLaw.Evidencia.CoexistenciaParagrafoUnicoConfere",
                True,
            ),
            (
                "paragrafo_unico_numerado",
                "Art. 1º Regra.\n§ 1º Único numerado.\nArt. 2º Vigência.\n",
                "BrLaw.Evidencia.ParagrafoUnicoNumeradoConfere",
                True,
            ),
        ]
        for idx, (cat, text, expected_witness, expects_recorte) in enumerate(cases, start=1):
            with self.subTest(categoria=cat):
                meta = self._mk_meta(7100 + idx, data="2024-06-15", ano=2024)
                achados, _ = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
                matched = [a for a in achados if a.categoria == cat]
                self.assertEqual(len(matched), 1)
                f = matched[0]
                self.assertEqual(f.extracao, "verificada_no_kernel")
                for ev in f.evidencias:
                    self.assertEqual(text[ev.inicio : ev.fim], ev.trecho_exato)
                if expects_recorte:
                    self.assertEqual(f.evidencias[-1].papel, "recorte_estrutural")
                    self.assertGreaterEqual(len(f.evidencias), 2)
                else:
                    self.assertEqual([ev.papel for ev in f.evidencias], ["palavra_repetida"])

                item = asdict(f)
                lean_code, count = _render_module("Single", [item])
                self.assertEqual(count, 1)
                self.assertIn(expected_witness, lean_code)
                self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", lean_code)

                # Tampering source quote must raise ValueError (never silently downgrade)
                tampered_quote = json.loads(json.dumps(item))
                tampered_quote["evidencias"][-1]["trecho_exato"] = "Art. 1º Texto adulterado sem falha."
                with self.assertRaises(ValueError):
                    _render_module("TamperedQuote", [tampered_quote])

                # Metadata-only tampering (leaving a valid quote intact) must raise ValueError
                metadata_mutations = [
                    ("zero_span", {"inicio": 0, "fim": 0}),
                    ("wrong_urn", {"urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;999999"}),
                    ("wrong_source_id", {"source_id": 999999}),
                    ("wrong_snapshot", {"snapshot": "missing.txt"}),
                    ("short_sha256", {"sha256": "x"}),
                ]
                if expects_recorte:
                    metadata_mutations.append(("mismatched_companion_sha256", {"sha256": "0" * 64}))
                for mut_label, patch in metadata_mutations:
                    with self.subTest(categoria=cat, metadata_tamper=mut_label):
                        tampered_meta = json.loads(json.dumps(item))
                        tampered_meta["evidencias"][-1].update(patch)
                        with self.assertRaises(ValueError):
                            _render_module(f"Tampered_{mut_label}", [tampered_meta])

                if expects_recorte:
                    # Dropping recorte_estrutural while keeping verificada_no_kernel must raise
                    missing_recorte = json.loads(json.dumps(item))
                    missing_recorte["evidencias"] = [
                        ev for ev in missing_recorte["evidencias"] if ev["papel"] != "recorte_estrutural"
                    ]
                    with self.assertRaises(ValueError):
                        _render_module("MissingRecorte", [missing_recorte])

                    # Dropping companion evidence so recorte_estrutural stands alone must raise
                    recorte_only = json.loads(json.dumps(item))
                    recorte_only["evidencias"] = [
                        ev for ev in recorte_only["evidencias"] if ev["papel"] == "recorte_estrutural"
                    ]
                    with self.assertRaises(ValueError):
                        _render_module("RecorteOnly", [recorte_only])

    def test_sequence_duplicate_and_repeated_word_fail_closed_controls(self) -> None:
        # 1. paragrafo_unico_numerado without closing boundary fails closed; with signature or ANEXO succeeds
        meta_no_end = self._mk_meta(7201, data="2024-06-15", ano=2024)
        txt_no_end = "Art. 1º Regra.\n§ 1º Único numerado.\n"
        ach_no_end, _ = analyze_corpus([meta_no_end], {meta_no_end.urn: parse_norma_text(txt_no_end)})
        f_no_end = [a for a in ach_no_end if a.categoria == "paragrafo_unico_numerado"]
        self.assertEqual(len(f_no_end), 1)
        self.assertEqual(f_no_end[0].extracao, "nao_verificada")
        self.assertNotIn("recorte_estrutural", [ev.papel for ev in f_no_end[0].evidencias])

        for suffix, sid in (("Gabinete do Prefeito, 2024.\n", 7202), ("ANEXO I\nTabela.\n", 7203)):
            meta_end = self._mk_meta(sid, data="2024-06-15", ano=2024)
            txt_end = "Art. 1º Regra.\n§ 1º Único numerado.\n" + suffix
            ach_end, _ = analyze_corpus([meta_end], {meta_end.urn: parse_norma_text(txt_end)})
            f_end = [a for a in ach_end if a.categoria == "paragrafo_unico_numerado"]
            self.assertEqual(len(f_end), 1)
            self.assertEqual(f_end[0].extracao, "verificada_no_kernel")
            self.assertEqual(f_end[0].evidencias[-1].papel, "recorte_estrutural")

        # 2. Oversize slice (> 8192 codepoints and > 256 lines) fails closed without recorte_estrutural
        meta_big = self._mk_meta(7204, data="2024-06-15", ano=2024)
        txt_big_chars = "Art. 1º Um.\nArt. 2º " + ("x" * 8300) + ".\nArt. 4º Quatro.\n"
        ach_big, _ = analyze_corpus([meta_big], {meta_big.urn: parse_norma_text(txt_big_chars)})
        f_big = [a for a in ach_big if a.categoria == "salto_numeracao_artigo"]
        self.assertEqual(len(f_big), 1)
        self.assertEqual(f_big[0].extracao, "nao_verificada")
        self.assertNotIn("recorte_estrutural", [ev.papel for ev in f_big[0].evidencias])

        meta_lines = self._mk_meta(7205, data="2024-06-15", ano=2024)
        txt_big_lines = "Art. 1º Um.\nArt. 2º Dois.\n" + ("linha de texto\n" * 260) + "Art. 4º Quatro.\n"
        ach_lines, _ = analyze_corpus([meta_lines], {meta_lines.urn: parse_norma_text(txt_big_lines)})
        f_lines = [a for a in ach_lines if a.categoria == "salto_numeracao_artigo"]
        self.assertEqual(len(f_lines), 1)
        self.assertEqual(f_lines[0].extracao, "nao_verificada")
        self.assertNotIn("recorte_estrutural", [ev.papel for ev in f_lines[0].evidencias])

        # 3. paragrafo_unico_com_numerado split across two occurrences of Art. 1º fails closed
        meta_split = self._mk_meta(7206, data="2024-06-15", ano=2024)
        txt_split = (
            "Art. 1º Primeira.\nParágrafo único. Único.\n"
            "Art. 1º Segunda.\n§ 1º Numerado.\n"
        )
        ach_split, _ = analyze_corpus([meta_split], {meta_split.urn: parse_norma_text(txt_split)})
        f_split = [a for a in ach_split if a.categoria == "paragrafo_unico_com_numerado"]
        self.assertEqual(len(f_split), 1)
        self.assertEqual(f_split[0].extracao, "nao_verificada")
        self.assertNotIn("recorte_estrutural", [ev.papel for ev in f_split[0].evidencias])

        # 3b. Malformed alínea heading (`b)Dois;`) between `a)` and `c)` must fail closed
        meta_mal_ali = self._mk_meta(7207, data="2024-06-15", ano=2024)
        txt_mal_ali = "Art. 1º Regra:\nI - item:\na) Um;\nb)Dois;\nc) Três.\n"
        ach_mal_ali, _ = analyze_corpus([meta_mal_ali], {meta_mal_ali.urn: parse_norma_text(txt_mal_ali)})
        f_mal_ali = [a for a in ach_mal_ali if a.categoria == "salto_numeracao_alinea"]
        self.assertEqual(len(f_mal_ali), 1)
        self.assertEqual(f_mal_ali[0].extracao, "nao_verificada")
        self.assertNotIn("recorte_estrutural", [ev.papel for ev in f_mal_ali[0].evidencias])

        # 4. Direct negative controls on strict Python mirrors (mirroring Lean kernel rules)
        self.assertFalse(verify_salto_recorte_strict("a) Um;\nb)Dois;\nc) Três.", "alinea", 100, 300))
        self.assertIsNone(decode_repeated_word_pair_strict("conselho  conselho"))
        self.assertIsNone(decode_repeated_word_pair_strict("a×b a×b"))
        self.assertIsNone(decode_repeated_word_pair_strict("a" * 65 + " " + "a" * 65))
        self.assertIsNone(decode_repeated_word_pair_strict("lei, lei"))
        self.assertFalse(verify_duplicado_recorte_strict("I - um;\nIIV - invalido;\nI - dois.", "inciso", [100]))
        self.assertFalse(verify_duplicado_recorte_strict("D) um;\nD) dois.", "inciso", [50000]))
        self.assertFalse(verify_duplicado_recorte_strict("Art. 1º A:\nI - um;\nArt. 2º B:\nI - dois.", "inciso", [100]))
        self.assertFalse(verify_duplicado_recorte_strict("Art. 2º A.\nArt. 2º B.", "artigo", [200, 300]))
        self.assertFalse(verify_salto_recorte_strict("§ 1º Um.\n§ 2º (Revogado).\n§ 3º Três.", "paragrafo", 100, 300))
        self.assertFalse(verify_salto_recorte_strict("Art. 2º Dois.\n(omissis)\nArt. 4º Quatro.", "artigo", 200, 400))
        self.assertFalse(
            verify_salto_recorte_strict(
                "Art. 2º Passa a vigorar com a seguinte redação:\nArt. 4º Quatro.", "artigo", 200, 400
            )
        )
        self.assertFalse(verify_salto_recorte_strict("Art. 2º Nos termos do\nArt. 4º desta lei.", "artigo", 200, 400))
        self.assertFalse(
            verify_coexistencia_paragrafo_unico_strict(
                "Art. 1º Regra.\nParágrafo único. (Revogado).\n§ 1º Numerado.", [1, 100]
            )
        )
        self.assertFalse(
            verify_paragrafo_unico_numerado_strict(
                "Art. 1º Regra.\n§ 1º Único.\n§ 2º (Revogado).\nArt. 2º Vigência.", 100
            )
        )

    def test_corpus_active_rows_verify_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(self, "verify real corpus rows under Lean")
        repo_root = Path(__file__).resolve().parent.parent
        corpus_path = repo_root / "resultados" / "achados.json"
        if not corpus_path.exists():
            self.skipTest("resultados/achados.json not present")
        raw_items = json.loads(corpus_path.read_text(encoding="utf-8"))
        target_cats = {
            "data_impossivel",
            "publicacao_anterior_sancao",
            "prazo_vencido_na_publicacao",
            "numeral_extenso_divergente",
            "credito_adicional_soma_incorreta",
            "multa_faixa_invertida",
        }
        selected = []
        for item in raw_items:
            if item.get("categoria") not in target_cats:
                continue
            copy_item = json.loads(json.dumps(item))
            copy_item["extracao"] = "verificada_no_kernel"
            if copy_item["categoria"] == "numeral_extenso_divergente":
                ev0 = copy_item["evidencias"][0]
                if ev0["trecho_exato"].startswith(("Cr$", "CR$")) and not any(
                    ev.get("papel") == "data_norma" for ev in copy_item["evidencias"]
                ):
                    m_date = re.search(r"(\d{4}-\d{2}-\d{2})", copy_item["urn_origem"])
                    self.assertIsNotNone(m_date)
                    d_iso = m_date.group(1)
                    copy_item["evidencias"].append(
                        {
                            "papel": "data_norma",
                            "tipo_fonte": "catalogo_sapl",
                            "urn": ev0["urn"],
                            "source_id": ev0["source_id"],
                            "snapshot": f"catalog.json?source_id={ev0['source_id']}",
                            "sha256": "0" * 64,
                            "trecho_exato": f'"data":"{d_iso}"',
                            "inicio": 0,
                            "fim": 19,
                            "linha_inicio": 1,
                            "linha_fim": 1,
                            "ponteiro_json": "/data",
                        }
                    )
            selected.append(copy_item)
        self.assertGreaterEqual(len(selected), 36)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            in_path = root / "corpus_target.json"
            in_path.write_text(json.dumps(selected, ensure_ascii=False), encoding="utf-8")
            n = generate_lean(in_path, root, module_name="CorpusVerified")
            self.assertEqual(n, len(selected))
            lean_file = root / "BrLaw" / "Achados" / "CorpusVerified.lean"
            lean_code = lean_file.read_text(encoding="utf-8")
            self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", lean_code)
            res = subprocess.run(
                [lake, "env", "lean", str(lean_file)],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)

    def test_six_verified_categories_fail_closed_and_fallback_rules(self) -> None:
        # Deadline without real data_publicacao must stay nao_verificada (never verify /data as /data_publicacao).
        meta_no_pub = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;7002",
            source_id=7002,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="7002",
            ano=2024,
            data="2024-06-15",
            data_publicacao=None,
            ementa="Sem data de publicação",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/7002",
            url_pdf=None,
        )
        text_prazo = "Art. 1º O conselho deverá apresentar até 1º de junho de 2024.\n"
        achados_np, summary_np = analyze_corpus([meta_no_pub], {meta_no_pub.urn: parse_norma_text(text_prazo)})
        prazos_np = [a for a in achados_np if a.categoria == "prazo_vencido_na_publicacao"]
        self.assertEqual(len(prazos_np), 1)
        self.assertEqual(prazos_np[0].extracao, "nao_verificada")

        # Tampering /data as /data_publicacao on a verificada_no_kernel claim must fail generation.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(prazos_np, summary_np, out_dir)
            raw = json.loads((out_dir / "achados.json").read_text(encoding="utf-8"))
            raw[0]["extracao"] = "verificada_no_kernel"
            bad_path = out_dir / "bad_prazo.json"
            bad_path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(ValueError):
                generate_lean(bad_path, root, module_name="BadPrazo")

        # Historical Cr$ numeral requires /data catalog evidence; dropping data_norma fails generation.
        meta_cr = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1992-05-10;7003",
            source_id=7003,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="7003",
            ano=1992,
            data="1992-05-10",
            data_publicacao="1992-05-11",
            ementa="Cruzeiros",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/7003",
            url_pdf=None,
        )
        text_cr = "Art. 1º Valor de Cr$ 1.000,00 (dois mil cruzeiros).\n"
        achados_cr, summary_cr = analyze_corpus([meta_cr], {meta_cr.urn: parse_norma_text(text_cr, norma_data=meta_cr.data)})
        nums_cr = [a for a in achados_cr if a.categoria == "numeral_extenso_divergente"]
        self.assertEqual(len(nums_cr), 1)
        self.assertEqual(nums_cr[0].extracao, "verificada_no_kernel")
        self.assertEqual([ev.papel for ev in nums_cr[0].evidencias], ["numeral_extenso", "data_norma"])

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(nums_cr, summary_cr, out_dir)
            raw = json.loads((out_dir / "achados.json").read_text(encoding="utf-8"))
            raw[0]["evidencias"] = [ev for ev in raw[0]["evidencias"] if ev["papel"] != "data_norma"]
            bad_path = out_dir / "bad_cr.json"
            bad_path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(ValueError):
                generate_lean(bad_path, root, module_name="BadCr")

        # Extra digit on credit TOTAL line (`TOTAL R$ 100.000,001`) must not be truncated or kernel-verified.
        meta_edge = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;7004",
            source_id=7004,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="7004",
            ano=2024,
            data="2024-06-15",
            data_publicacao="2024-06-16",
            ementa="Regressões de borda para crédito e multa",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/7004",
            url_pdf=None,
        )
        text_trunc_total = (
            "Art. 1º Fica aberto crédito adicional suplementar no valor de R$ 100.000,00:\n"
            "3.3.90.30.0000 - Material de Consumo R$ 40.000,00\n"
            "3.3.90.39.0000 - Serviços R$ 50.000,00\n"
            "TOTAL R$ 100.000,001\n"
        )
        achados_tt, summary_tt = analyze_corpus([meta_edge], {meta_edge.urn: parse_norma_text(text_trunc_total)})
        creds_tt = [a for a in achados_tt if a.categoria == "credito_adicional_soma_incorreta"]
        self.assertEqual(len(creds_tt), 1)
        self.assertEqual(creds_tt[0].extracao, "nao_verificada")
        bloco_evs = [ev for ev in creds_tt[0].evidencias if ev.papel == "bloco_credito"]
        self.assertEqual(len(bloco_evs), 1)
        self.assertTrue(bloco_evs[0].trecho_exato.endswith("TOTAL R$ 100.000,001"))

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(creds_tt, summary_tt, out_dir)
            raw = json.loads((out_dir / "achados.json").read_text(encoding="utf-8"))
            raw[0]["extracao"] = "verificada_no_kernel"
            bad_path = out_dir / "bad_trunc_total.json"
            bad_path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(ValueError):
                generate_lean(bad_path, root, module_name="BadTruncTotal")

        # Nonbreaking space (U+00A0) in fine range must stay nao_verificada (fail closed).
        text_nbsp_fine = (
            "Art. 1º Pela infração ao art. 1º desta Lei, aplicável ao proprietário, "
            "multa de 80 a\u00a030 UFM.\n"
        )
        achados_nb, summary_nb = analyze_corpus([meta_edge], {meta_edge.urn: parse_norma_text(text_nbsp_fine)})
        fines_nb = [a for a in achados_nb if a.categoria == "multa_faixa_invertida"]
        self.assertEqual(len(fines_nb), 1)
        self.assertEqual(fines_nb[0].extracao, "nao_verificada")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(fines_nb, summary_nb, out_dir)
            raw = json.loads((out_dir / "achados.json").read_text(encoding="utf-8"))
            raw[0]["extracao"] = "verificada_no_kernel"
            bad_path = out_dir / "bad_nbsp_fine.json"
            bad_path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(ValueError):
                generate_lean(bad_path, root, module_name="BadNbspFine")

    def test_lean_fixture_opt_in_fails_when_lake_missing(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("RUN_LEAN_FIXTURES", None)
            with self.assertRaises(unittest.SkipTest):
                _require_lean_fixture_lake(self, "verify Lean fixtures")
        with mock.patch.dict(os.environ, {"RUN_LEAN_FIXTURES": "0"}, clear=False):
            with self.assertRaises(unittest.SkipTest):
                _require_lean_fixture_lake(self, "verify Lean fixtures")
        with mock.patch.dict(os.environ, {"RUN_LEAN_FIXTURES": "1"}, clear=False):
            with mock.patch("shutil.which", return_value=None):
                with self.assertRaises(AssertionError):
                    _require_lean_fixture_lake(self, "verify Lean fixtures")

    def test_taskfile_python_test_blocks_inherited_lean_fixture_opt_in(self) -> None:
        taskfile = (Path(__file__).resolve().parent.parent / "Taskfile.yaml").read_text(encoding="utf-8")
        test_block = re.search(r"(?ms)^  test:\n(.*?)(?=^  \S|\Z)", taskfile)
        fixtures_block = re.search(r"(?ms)^  test-lean-fixtures:\n(.*?)(?=^  \S|\Z)", taskfile)
        analyze_block = re.search(r"(?ms)^  analyze:\n(.*?)(?=^  \S|\Z)", taskfile)
        check_block = re.search(r"(?ms)^  check:\n(.*?)(?=^  \S|\Z)", taskfile)
        self.assertIsNotNone(test_block)
        self.assertIsNotNone(fixtures_block)
        self.assertIsNotNone(analyze_block)
        self.assertIsNotNone(check_block)

        assert (
            test_block is not None
            and fixtures_block is not None
            and analyze_block is not None
            and check_block is not None
        )
        self.assertIn("RUN_LEAN_FIXTURES=0 uv run python -m unittest discover -s tests -v", test_block.group(1))
        build_pos = fixtures_block.group(1).find("lake build BrLaw")
        opt_in_pos = fixtures_block.group(1).find("RUN_LEAN_FIXTURES=1")
        self.assertGreaterEqual(build_pos, 0)
        self.assertGreater(opt_in_pos, build_pos)
        self.assertIn(
            "tests.test_pipeline.TestNegativeControlsAndEvidence.test_verify_lean_cli_publishes_kernel_verified",
            fixtures_block.group(1),
        )

        self.assertIn(
            "uv run python -m scripts.run_mcr --tipos {{.TIPOS}} --skip-fetch --skip-download --no-ocr --verify-lean {{.CLI_ARGS}}",
            analyze_block.group(1),
        )

        test_pos = check_block.group(1).find("task: test\n")
        fixtures_pos = check_block.group(1).find("task: test-lean-fixtures")
        analyze_pos = check_block.group(1).find("task: analyze")
        self.assertGreaterEqual(test_pos, 0)
        self.assertGreater(fixtures_pos, test_pos)
        self.assertGreater(analyze_pos, fixtures_pos)
        self.assertNotIn("scripts.run_mcr", check_block.group(1))
        self.assertRegex(check_block.group(1)[analyze_pos:], r'(?m)^\s+CLI_ARGS:\s*""\s*$')

        task_bin = shutil.which("task")
        if task_bin:
            repo_root = Path(__file__).resolve().parent.parent
            dry_analyze = subprocess.run(
                [task_bin, "--dry", "analyze", "--", "--workers", "1"],
                cwd=repo_root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(dry_analyze.returncode, 0, dry_analyze.stderr + dry_analyze.stdout)
            self.assertIn("--verify-lean --workers 1", dry_analyze.stdout + dry_analyze.stderr)

            dry_check = subprocess.run(
                [task_bin, "--dry", "check", "--", "--dry-run"],
                cwd=repo_root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(dry_check.returncode, 0, dry_check.stderr + dry_check.stdout)
            combined = dry_check.stdout + dry_check.stderr
            self.assertIn("--verify-lean", combined)
            self.assertNotIn("--dry-run", combined)

    def test_chunk_lean_text_and_fonte_trecho_lit_chunking(self) -> None:
        from scripts.gen_lean import _MAX_LEAN_STR_CHUNK_BYTES, _chunk_lean_text, _fonte_trecho_lit

        sample = (
            "Art. 1º Dispõe sobre o órgão público — seção única.\n"
            + ("§ 1º Acentuação portuguesa: ação, órgão, função, execução e orçamento.\n" * 6)
            + ("palavra_longa_com_acentuação_çãõéíóú_" * 12)
        )
        chunks = _chunk_lean_text(sample)
        self.assertGreater(len(chunks), 3)
        self.assertEqual("".join(chunks), sample)
        for chunk in chunks:
            self.assertTrue(chunk)
            self.assertLessEqual(len(chunk.encode("utf-8")), _MAX_LEAN_STR_CHUNK_BYTES)

        base_ev = {
            "papel": "recorte_estrutural",
            "tipo_fonte": "texto_extraido",
            "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;1",
            "source_id": 1,
            "snapshot": "txt/1.txt",
            "sha256": "a" * 64,
            "trecho_exato": sample,
            "inicio": 0,
            "fim": len(sample),
            "linha_inicio": 1,
            "linha_fim": 8,
        }
        lit_long = _fonte_trecho_lit(base_ev)
        self.assertIn('trechoExato := "", ', lit_long)
        self.assertIn("trechoPartes := [", lit_long)

        lit_credit = _fonte_trecho_lit({**base_ev, "papel": "bloco_credito"})
        self.assertIn('trechoExato := "", ', lit_credit)
        self.assertIn("trechoPartes := [", lit_credit)

        lit_short = _fonte_trecho_lit({**base_ev, "trecho_exato": "Art. 1º Curto.\nArt. 1º Fim."})
        self.assertNotIn("trechoPartes", lit_short)

        lit_non_chunkable = _fonte_trecho_lit({**base_ev, "papel": "data_citada"})
        self.assertNotIn("trechoPartes", lit_non_chunkable)

    def test_bounded_lake_build_flags_and_env(self) -> None:
        from unittest import mock
        from scripts.run_mcr import _run_lake_build

        repo_root = Path(__file__).resolve().parent.parent
        lakefile = (repo_root / "lakefile.toml").read_text(encoding="utf-8")
        self.assertIn('moreLeanArgs = ["-M", "2048"]', lakefile)

        taskfile = (repo_root / "Taskfile.yaml").read_text(encoding="utf-8")
        build_block = re.search(r"(?ms)^  build:\n(.*?)(?=^  \S|\Z)", taskfile)
        self.assertIsNotNone(build_block)
        assert build_block is not None
        self.assertIn(
            "LEAN_NUM_THREADS=${LEAN_NUM_THREADS:-{{max 1 (div numCPU 2)}}} lake --fail-fast build",
            build_block.group(1),
        )

        for cpus, env, expected in [(12, {}, "6"), (1, {}, "1"), (12, {"LEAN_NUM_THREADS": "2"}, "2")]:
            with (
                self.subTest(cpus=cpus, env=env),
                mock.patch.dict(os.environ, env, clear=True),
                mock.patch("os.cpu_count", return_value=cpus),
                mock.patch("scripts.run_mcr.subprocess.run") as mock_run,
            ):
                mock_run.return_value = mock.Mock(returncode=0)
                self.assertEqual(_run_lake_build(repo_root), 0)
                args, kwargs = mock_run.call_args
                self.assertEqual(args[0], ["lake", "--fail-fast", "build"])
                self.assertEqual(kwargs["env"]["LEAN_NUM_THREADS"], expected)

    def test_generate_site_home_view_and_shared_footer(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            achados = [
                {
                    "id": "MCR-00001",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certo",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                    "norma_origem": "LO 100/2020",
                    "url_origem": "https://example.org/norma/1001",
                    "norma_alvo": "LO 10/2010",
                    "url_alvo": "https://example.org/norma/10",
                    "detalhe": "Cita norma revogada",
                    "trecho": "Art. 1º Aplica-se a Lei 10/2010.",
                    "teorema": "thm_1",
                },
            ]
            resumo = {
                "normas_no_catalogo": 10,
                "normas_com_texto": 9,
                "normas_revogadas_detectadas": 1,
                "total_achados": 1,
                "revogadas": {},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=root / "missing-data")
            site = _load_generated_site(out_html)
            html = site["html"]

            # Primary nav order: Início, Auditoria, Achados, Catálogo
            idx_home = html.index('id="tab-home"')
            idx_audit = html.index('id="tab-audit"')
            idx_findings = html.index('id="tab-findings"')
            idx_cat = html.index('id="tab-catalog"')
            self.assertLess(idx_home, idx_audit)
            self.assertLess(idx_audit, idx_findings)
            self.assertLess(idx_findings, idx_cat)

            # Extract Home, Audit, Findings, and shared footer blocks
            home_match = re.search(r'<main class="content" id="view-home">(.*?)</main>', html, re.S)
            audit_match = re.search(
                r'<main class="content" id="view-audit"[^>]*>(.*?)</main>', html, re.S
            )
            findings_match = re.search(
                r'<main class="content" id="view-findings"[^>]*>(.*?)</main>', html, re.S
            )
            foot_match = re.search(r'<footer class="site-foot">(.*?)</footer>', html, re.S)
            self.assertIsNotNone(home_match)
            self.assertIsNotNone(audit_match)
            self.assertIsNotNone(findings_match)
            self.assertIsNotNone(foot_match)
            home_html = home_match.group(1)
            audit_html = audit_match.group(1)
            findings_html = findings_match.group(1)
            foot_html = foot_match.group(1)

            # Shared footer follows the last <main>
            self.assertGreater(html.index('<footer class="site-foot">'), html.rindex("</main>"))

            # Home headings, plain-language disclaimer, and CTA hash anchors
            self.assertIn("<h1>Auditoria da legislação de Marechal Cândido Rondon</h1>", home_html)
            self.assertIn("Marechal Cândido Rondon", home_html)
            self.assertNotIn("em linguagem clara", html.lower())
            self.assertNotIn("home-eyebrow", home_html)
            self.assertNotIn("home-section-kicker", home_html)
            self.assertNotIn("Metodologia", home_html)
            self.assertIn("O que este projeto faz", home_html)
            self.assertIn("O que é Lean?", home_html)
            intro_match = re.search(
                r"<h2>O que este projeto faz</h2>(.*?)<h2>O que é Lean\?</h2>",
                home_html,
                re.S,
            )
            self.assertIsNotNone(intro_match)
            intro_html = _normalize_html_ws(intro_match.group(1))
            intro_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", intro_html)).strip()
            self.assertEqual(
                intro_text,
                "Coleta as leis públicas do SAPL da Câmara, extrai o texto para consulta aberta e confere "
                "regras objetivas (datas impossíveis, artigos duplicados, somas orçamentárias erradas e "
                "citações a leis revogadas) usando Lean 4.",
            )
            self.assertIn(
                '<a href="https://sapl.marechalcandidorondon.pr.leg.br/" target="_blank" rel="noopener noreferrer">'
                '<abbr title="Sistema de Apoio ao Processo Legislativo">SAPL</abbr></a>',
                intro_html,
            )
            self.assertIn(
                '<a href="https://lean-lang.org/" target="_blank" rel="noopener noreferrer"><i>Lean 4</i></a>',
                intro_html,
            )
            lean_match = re.search(
                r"<h2>O que é Lean\?</h2>(.*?)<h2>O que é um achado\?</h2>",
                home_html,
                re.S,
            )
            self.assertIsNotNone(lean_match)
            lean_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", lean_match.group(1))).strip()
            home_html_norm = _normalize_html_ws(home_html)
            audit_html_norm = _normalize_html_ws(audit_html)
            self.assertIn("teoremas matemáticos", lean_text)
            self.assertIn("O que é um achado?", home_html_norm)
            self.assertIn("não decide se uma lei é válida ou inválida", home_html_norm)
            self.assertIn("não substitui decisão judicial", home_html_norm)
            self.assertNotIn("Uma mesma norma pode ter múltiplos achados.", home_html_norm)
            self.assertNotIn(
                "Por padrão, a regra se aplica a valores extraídos pelo parser Python",
                audit_html_norm,
            )
            self.assertIn("Uma mesma norma pode ter múltiplos achados.", audit_html_norm)
            self.assertNotIn("Por padrão, o Lean prova", findings_html)
            self.assertIn(
                'Por padrão, a regra se aplica a valores extraídos pelo parser Python; a verificação no kernel do Lean confirma a proposição codificada, mas não garante a fidelidade do <abbr title="Portable Document Format">PDF</abbr>, <abbr title="Reconhecimento Óptico de Caracteres">OCR</abbr> ou dos metadados do <abbr title="Sistema de Apoio ao Processo Legislativo">SAPL</abbr>. Clique em qualquer achado para ver detalhes, trechos e hash da fonte.',
                _normalize_html_ws(findings_html),
            )
            self.assertIn('<option value="ELO">Emenda à Lei Orgânica (ELO)</option>', html)
            self.assertIn('ELO: "Emenda à Lei Orgânica"', site["app_js"])
            self.assertIn('class="btn-primary" id="home-cta-findings" href="./achados"', home_html_norm)
            self.assertIn('class="btn-secondary" id="home-cta-catalog" href="./catalogo"', home_html_norm)
            self.assertNotIn("BrLaw", home_html)

            # Framed legislature ranking panel sits after #home-stats and before explanatory sections
            idx_home_stats = home_html.index('id="home-stats"')
            idx_home_leg = home_html.index('id="home-legislature-panel"')
            idx_home_about = home_html.index('id="home-about"')
            idx_home_pipeline = home_html.index('id="home-pipeline"')
            idx_home_explanations = home_html.index('id="home-explanations"')
            self.assertLess(idx_home_stats, idx_home_leg)
            self.assertLess(idx_home_leg, idx_home_about)
            self.assertLess(idx_home_about, idx_home_pipeline)
            self.assertLess(idx_home_pipeline, idx_home_explanations)
            self.assertEqual(home_html.count('id="home-pipeline"'), 1)

            pipeline_match = re.search(
                r'<section\s+class="home-pipeline"\s+id="home-pipeline"[^>]*>(.*?)</section>',
                home_html,
                re.S,
            )
            self.assertIsNotNone(pipeline_match)
            pipeline_html = pipeline_match.group(1)
            pipeline_html_norm = _normalize_html_ws(pipeline_html)
            self.assertIn("Como o pipeline funciona", pipeline_html_norm)
            self.assertIn(
                "O caminho tracejado leva os metadados do SAPL direto às regras, sem passar pelo PDF. Nas execuções verificadas, o kernel do Lean 4 (<code>decide +kernel</code>) checa proposições em todas as categorias: decodifica o trecho citado quando aplicável e checa a regra sobre valores extraídos pelo analisador nos demais casos.",
                pipeline_html_norm,
            )
            self.assertNotIn("sem lean", pipeline_html_norm.lower())
            self.assertNotIn("Prova da proposição", pipeline_html_norm)
            self.assertNotIn("Modo opcional: execução sem o kernel do Lean", pipeline_html_norm)
            self.assertNotIn("Estamos trabalhando para provar todos os achados no Lean", pipeline_html_norm)
            self.assertNotIn("Em andamento: provar todos os achados no Lean", pipeline_html_norm)
            self.assertNotIn("Sem verificação no Lean", pipeline_html_norm)
            self.assertNotIn("26 categorias", pipeline_html_norm)
            self.assertIn("O Lean verifica a proposição codificada.", pipeline_html_norm)
            self.assertIn("LO 2157/1989", pipeline_html_norm)
            self.assertIn("linha 145 do texto extraído", pipeline_html_norm)
            self.assertIn("31 de novembro de 1989", pipeline_html_norm)
            self.assertIn(
                "Proposição: decodificação da data citada e checagem da regra de calendário; novembro não tem dia 31.",
                pipeline_html_norm,
            )
            self.assertRegex(
                pipeline_html_norm,
                r'<a href="https://sapl\.marechalcandidorondon\.pr\.leg\.br/norma/12952" target="_blank" rel="noopener noreferrer">\s*Consultar norma no SAPL\s*</a>',
            )
            self.assertRegex(
                pipeline_html_norm,
                r'<a id="home-pipeline-audit-link" href="\./achados">\s*Ver achados na auditoria\s*</a>',
            )
            self.assertNotIn("kernel_verified", pipeline_html)
            self.assertNotIn("verificada pelo Lean", pipeline_html)
            decoded_pipeline = html_unescape(pipeline_html)
            self.assertNotIn("\u2192", pipeline_html)
            self.assertNotIn("\u2197", pipeline_html)
            self.assertNotIn("\u2192", decoded_pipeline)
            self.assertNotIn("\u2197", decoded_pipeline)

            pipeline_svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", pipeline_html, re.S)
            self.assertEqual(len(pipeline_svgs), 2)
            seen_ids: set[str] = set()
            seen_layouts: list[str] = []
            for svg_raw in pipeline_svgs:
                self.assertNotRegex(svg_raw, r"(?:fill|stroke)\s*=\s*['\"]#")
                self.assertNotIn("<style", svg_raw)
                root_el = ET.fromstring(svg_raw)
                layout = (
                    "desktop"
                    if root_el.attrib.get("data-figure") == "pipeline-infographic"
                    else "mobile"
                )
                seen_layouts.append(layout)
                local_ids = self._assert_pipeline_svg_graph(root_el, layout=layout)
                self.assertTrue(seen_ids.isdisjoint(local_ids))
                seen_ids.update(local_ids)
            self.assertEqual(seen_layouts, ["desktop", "mobile"])
            self.assertRegex(
                home_html_norm,
                r'<h2 class="panel-title" id="home-legislature-title">\s*Achados por legislatura\s*</h2>',
            )
            self.assertIn('id="home-legislature-chart"', home_html)
            self.assertNotIn('id="home-legislature-metric-total"', home_html)
            self.assertNotIn('id="home-legislature-metric-rate"', home_html)
            self.assertNotIn("Ordenar ranking por", home_html)
            self.assertNotIn("Achados por 100 normas", home_html)
            self.assertRegex(
                home_html_norm,
                r'id="home-legislature-audit-link" href="\./auditoria">\s*Ver detalhes na auditoria\s*</a>',
            )
            self.assertNotIn("↗", home_html)
            self.assertNotIn("→", home_html)

            # Methodology stays in #home-explanations; glossary lives once in the shared footer
            self.assertEqual(html.count('id="glossary"'), 1)
            self.assertEqual(html.count('id="glossary-count"'), 1)
            self.assertNotIn('id="home-glossary-disclosure"', html)
            mains = re.findall(r"<main\b[^>]*>(.*?)</main>", html, re.S)
            self.assertEqual(len(mains), 4)
            for main_html in mains:
                self.assertNotIn('id="glossary"', main_html)
                self.assertNotIn('id="glossary-count"', main_html)
            self.assertIn('<abbr title="Lei Complementar">LC</abbr> 95/1998', home_html_norm)
            self.assertIn("LC 107/2001", home_html_norm)
            self.assertIn("<cite>Lei Complementar nº 95/1998</cite>", home_html_norm)
            self.assertIn("<cite>Lei Complementar nº 107/2001</cite>", home_html_norm)
            self.assertIn('<abbr title="Uniform Resource Name">URN</abbr>', home_html_norm)
            self.assertIn("LexML URN", home_html_norm)
            self.assertIn("decide +kernel", home_html_norm)
            self.assertNotIn("<footer", audit_html)
            self.assertNotIn("<footer", findings_html)

            # Shared footer: closed glossary disclosure plus source and repo links, no methodology block
            details_matches = re.findall(r"<details\b([^>]*)>(.*?)</details>", foot_html, re.S)
            self.assertEqual(len(details_matches), 1)
            details_attrs, details_body = details_matches[0]
            details_body_norm = _normalize_html_ws(details_body)
            foot_html_norm = _normalize_html_ws(foot_html)
            self.assertNotRegex(details_attrs, r"\bopen\b")
            self.assertIn("<summary", details_body_norm)
            self.assertIn("O que significa cada categoria", details_body_norm)
            self.assertIn('id="glossary"', details_body_norm)
            self.assertIn('id="glossary-count"', details_body_norm)
            self.assertIn(
                '<span id="glossary-count"></span><cite><abbr title="Lei Complementar">LC</abbr> 95/1998</cite> · <cite>LC 107/2001</cite>',
                details_body_norm,
            )
            self.assertIn(
                '<abbr title="Sistema de Apoio ao Processo Legislativo">SAPL</abbr> da Câmara Municipal',
                foot_html_norm,
            )
            self.assertIn("GitHub", foot_html_norm)
            self.assertNotIn("Padrão:", foot_html_norm)
            self.assertNotIn("Prova:", foot_html_norm)
            self.assertNotIn("decide +kernel", foot_html_norm)

            # Routing and search/shortcut guards
            self.assertIn("parseRoute", site["app_js"])
            self.assertIn("navigateRoute", site["app_js"])
            self.assertIn('base === "inicio"', site["app_js"])
            self.assertIn('base === "achados"', site["app_js"])
            self.assertIn('base === "catalogo"', site["app_js"])
            self.assertIn('if (activeView !== "findings" && activeView !== "catalog") return;', site["app_js"])

    def test_back_from_catalog_closes_law_modal(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data" / "mcr"
            (data_dir / "txt").mkdir(parents=True)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            catalog = [
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-02-10;100",
                    "source_id": 101,
                    "tipo_sigla": "LO",
                    "numero": "100",
                    "ano": 2020,
                    "data": "2020-02-10",
                    "ementa": "Lei de teste.",
                    "url_norma": "https://example.org/norma/101",
                    "url_pdf": None,
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
            (data_dir / "txt" / "101.txt").write_text("Art. 1º Texto da lei.", encoding="utf-8")
            (res_dir / "achados.json").write_text("[]", encoding="utf-8")
            (res_dir / "resumo.json").write_text(
                json.dumps(
                    {
                        "normas_no_catalogo": 1,
                        "normas_com_texto": 1,
                        "normas_revogadas_detectadas": 0,
                        "total_achados": 0,
                        "revogadas": {},
                    }
                ),
                encoding="utf-8",
            )

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=data_dir)
            site = _load_generated_site(out_html)

            laws_json = (docs_dir / "laws.json").read_text(encoding="utf-8")
            txt_2020_json = (docs_dir / "txt" / "2020.json").read_text(encoding="utf-8")

            harness = root / "test_back_modal.mjs"
            harness.write_text(
                f"""
import assert from "node:assert/strict";
import vm from "node:vm";

const elements = new Map();
function makeEl(id) {{
  const listeners = new Map();
  const classes = new Set();
  const attrs = new Map();
  const el = {{
    id,
    style: {{ display: "" }},
    value: "",
    textContent: "",
    innerHTML: "",
    open: false,
    disabled: false,
    placeholder: "",
    parentElement: {{ clientWidth: 600 }},
    classList: {{
      toggle(name, force) {{
        if (force) classes.add(name);
        else classes.delete(name);
      }},
      contains(name) {{ return classes.has(name); }},
    }},
    addEventListener(type, fn) {{
      if (!listeners.has(type)) listeners.set(type, []);
      listeners.get(type).push(fn);
    }},
    dispatchEvent(type, ev = {{}}) {{
      for (const fn of listeners.get(type) || []) fn(ev);
    }},
    querySelectorAll() {{ return []; }},
    setAttribute(k, v) {{ attrs.set(k, v); }},
    getAttribute(k) {{ return attrs.get(k) || null; }},
    removeAttribute(k) {{ attrs.delete(k); }},
    getBoundingClientRect() {{ return {{ width: 600 }}; }},
    blur() {{}},
    focus() {{}},
    showModal() {{ el.open = true; }},
    close() {{
      if (!el.open) return;
      el.open = false;
      el.dispatchEvent("close");
    }},
  }};
  return el;
}}

function getEl(id) {{
  if (!elements.has(id)) elements.set(id, makeEl(id));
  return elements.get(id);
}}

getEl("site-assets").textContent = {json.dumps(site["asset_urls_raw"])};

const winListeners = new Map();
const docListeners = new Map();
const locationObj = {{ pathname: "/", search: "", hash: "" }};
function setLoc(url) {{
  const s = String(url || "/");
  const hIdx = s.indexOf("#");
  const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
  locationObj.hash = hIdx === -1 ? "" : s.slice(hIdx);
  const qIdx = beforeHash.indexOf("?");
  locationObj.pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
  locationObj.search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
}}
const sandbox = {{
  console,
  URLSearchParams,
  setTimeout,
  clearTimeout,
  location: locationObj,
  history: {{
    replaceState(_s, _t, url) {{ setLoc(url); }},
    pushState(_s, _t, url) {{ setLoc(url); }},
  }},
  document: {{
    activeElement: null,
    getElementById: getEl,
    addEventListener(type, fn) {{
      if (!docListeners.has(type)) docListeners.set(type, []);
      docListeners.get(type).push(fn);
    }},
  }},
  window: {{
    addEventListener(type, fn) {{
      if (!winListeners.has(type)) winListeners.set(type, []);
      winListeners.get(type).push(fn);
    }},
  }},
  fetch: async (url) => {{
    if (url === {json.dumps(site["asset_urls"]["laws"].removeprefix("."))}) {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(laws_json)}) }};
    }}
    if (url === {json.dumps(site["asset_urls"]["txt"]["2020"].removeprefix("."))}) {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(txt_2020_json)}) }};
    }}
    return {{ ok: false, status: 404, json: async () => ({{}}) }};
  }},
}};

const ctx = vm.createContext(sandbox);
vm.runInContext({json.dumps(site["data_js"])}, ctx);
vm.runInContext({json.dumps(site["app_js"])}, ctx);

function firePop(nextUrl) {{
  setLoc(nextUrl);
  for (const fn of winListeners.get("popstate") || []) fn();
}}

// 1. Starts on Início
assert.equal(getEl("view-home").style.display, "");
assert.equal(getEl("view-catalog").style.display, "none");
assert.equal(getEl("law-modal").open, false);

// 2. Follow catalog link
firePop("/catalogo");
assert.equal(getEl("view-catalog").style.display, "");
await sandbox.loadCatalog();

// 3. Open law dialog
await sandbox.openLawModal(101, {{ fromCatalog: true }});
assert.equal(getEl("law-modal").open, true);

// 4. Press browser Back to Início
firePop("/");
assert.equal(getEl("view-home").style.display, "");
assert.equal(getEl("view-catalog").style.display, "none");
assert.equal(getEl("law-modal").open, false);

// 5. Enter sorted catalog, open modal (URL unchanged), Back to Início closes modal
firePop("/catalogo?sort=achados&dir=desc");
assert.equal(getEl("view-catalog").style.display, "");
assert.equal(locationObj.pathname + locationObj.search, "/catalogo?sort=achados&dir=desc");
await sandbox.openLawModal(101, {{ fromCatalog: true }});
assert.equal(getEl("law-modal").open, true);
assert.equal(locationObj.pathname + locationObj.search, "/catalogo?sort=achados&dir=desc");
firePop("/");
assert.equal(getEl("view-home").style.display, "");
assert.equal(getEl("law-modal").open, false);
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(harness)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)

    def test_law_modal_verified_finding_highlights_deeplinks_and_async_fences(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data" / "mcr"
            (data_dir / "txt").mkdir(parents=True)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            text_101 = (
                "\n\nArt. 1º 📜 <script>alert(1)</script> trecho crítico comum.\n"
                "Art. 2º Cláusula duplicada e sobreposta.\n"
            )
            text_102 = (
                "\nArt. 1º trecho crítico comum em outra norma.\n"
                "Art. 2º <img src=x onerror=alert(1)> texto alvo.\n"
            )
            text_103 = "Art. 1º Texto alterado sem correspondência de hash.\n"
            sha_101 = hashlib.sha256(text_101.encode("utf-8")).hexdigest()
            sha_102 = hashlib.sha256(text_102.encode("utf-8")).hexdigest()
            stale_sha = "a" * 64

            (data_dir / "txt" / "101.txt").write_bytes(text_101.replace("\n", "\r\n").encode("utf-8"))
            (data_dir / "txt" / "102.txt").write_text(text_102, encoding="utf-8")
            (data_dir / "txt" / "103.txt").write_text(text_103, encoding="utf-8")

            catalog = [
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-02-10;101",
                    "source_id": 101,
                    "tipo_sigla": "LO",
                    "numero": "101",
                    "ano": 2020,
                    "data": "2020-02-10",
                    "ementa": "Norma origem com astral e HTML.",
                    "url_norma": "https://example.org/norma/101",
                    "url_pdf": None,
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2021-05-12;102",
                    "source_id": 102,
                    "tipo_sigla": "LO",
                    "numero": "102",
                    "ano": 2021,
                    "data": "2021-05-12",
                    "ementa": "Norma alvo cross-law.",
                    "url_norma": "https://example.org/norma/102",
                    "url_pdf": None,
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-07-15;103",
                    "source_id": 103,
                    "tipo_sigla": "LO",
                    "numero": "103",
                    "ano": 2022,
                    "data": "2022-07-15",
                    "ementa": "Norma com hash divergente.",
                    "url_norma": "https://example.org/norma/103",
                    "url_pdf": None,
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-05-28;5585",
                    "source_id": 11401,
                    "tipo_sigla": "LO",
                    "numero": "5585",
                    "ano": 2025,
                    "data": "2025-05-28",
                    "ementa": "Norma somente metadados (origem/alvo iguais).",
                    "url_norma": "https://example.org/norma/11401",
                    "url_pdf": None,
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-06-01;5586",
                    "source_id": 11402,
                    "tipo_sigla": "LO",
                    "numero": "5586",
                    "ano": 2025,
                    "data": "2025-06-01",
                    "ementa": "Norma alvo catalogada somente metadados.",
                    "url_norma": "https://example.org/norma/11402",
                    "url_pdf": None,
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-06-02;5585",
                    "source_id": 11403,
                    "tipo_sigla": "LO",
                    "numero": "5585",
                    "ano": 2025,
                    "data": "2025-06-02",
                    "ementa": "Segunda LO 5585/2025 com source_id distinto.",
                    "url_norma": "https://example.org/norma/11403",
                    "url_pdf": None,
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-07-01;9000",
                    "source_id": 11404,
                    "tipo_sigla": "LO",
                    "numero": "9000",
                    "ano": 2025,
                    "data": "2025-07-01",
                    "ementa": "Entrada ambígua A.",
                    "url_norma": "https://example.org/norma/11404",
                    "url_pdf": None,
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-07-01;9000",
                    "source_id": 11405,
                    "tipo_sigla": "LO",
                    "numero": "9000",
                    "ano": 2025,
                    "data": "2025-07-01",
                    "ementa": "Entrada ambígua B.",
                    "url_norma": "https://example.org/norma/11405",
                    "url_pdf": None,
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-07-02;9001",
                    "source_id": 11406,
                    "tipo_sigla": "LO",
                    "numero": "9001",
                    "ano": 2025,
                    "data": "2025-07-02",
                    "ementa": "URL compartilhada A.",
                    "url_norma": "https://example.org/norma/shared",
                    "url_pdf": None,
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-07-03;9002",
                    "source_id": 11407,
                    "tipo_sigla": "LO",
                    "numero": "9002",
                    "ano": 2025,
                    "data": "2025-07-03",
                    "ementa": "URL compartilhada B.",
                    "url_norma": "https://example.org/norma/shared",
                    "url_pdf": None,
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")

            s_hostile = text_101.index("<script>alert(1)</script> trecho")
            e_hostile = s_hostile + len("<script>alert(1)</script> trecho")
            s_dup_outer = text_101.index("Cláusula duplicada e sobreposta.")
            e_dup_outer = s_dup_outer + len("Cláusula duplicada e sobreposta.")
            s_dup_inner = text_101.index("duplicada")
            e_dup_inner = s_dup_inner + len("duplicada")
            s_adj = e_dup_inner
            e_adj = text_101.index("sobreposta.") + len("sobreposta.")
            s_102 = text_102.index("<img src=x onerror=alert(1)> texto alvo.")
            e_102 = s_102 + len("<img src=x onerror=alert(1)> texto alvo.")

            achados = [
                {
                    "id": "MCR-00001",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certo",
                    "urn_origem": catalog[0]["urn"],
                    "norma_origem": "LO 101/2020",
                    "url_origem": catalog[0]["url_norma"],
                    "norma_alvo": "LO 102/2021",
                    "url_alvo": catalog[1]["url_norma"],
                    "detalhe": "Achado com sobreposição e evidência cross-law.",
                    "trecho": text_101[s_hostile:e_hostile],
                    "teorema": "thm_1",
                    "evidencias": [
                        {
                            "papel": "remissao",
                            "tipo_fonte": "texto_extraido",
                            "source_id": 101,
                            "snapshot": "txt/101.txt",
                            "sha256": sha_101,
                            "trecho_exato": text_101[s_hostile:e_hostile],
                            "inicio": s_hostile,
                            "fim": e_hostile,
                            "linha_inicio": 3,
                            "linha_fim": 3,
                            "ponteiro_json": "",
                        },
                        {
                            "papel": "duplicada_externa",
                            "tipo_fonte": "texto_extraido",
                            "source_id": 101,
                            "snapshot": "txt/101.txt",
                            "sha256": sha_101,
                            "trecho_exato": text_101[s_dup_outer:e_dup_outer],
                            "inicio": s_dup_outer,
                            "fim": e_dup_outer,
                            "linha_inicio": 4,
                            "linha_fim": 4,
                            "ponteiro_json": "",
                        },
                        {
                            "papel": "duplicada_interna",
                            "tipo_fonte": "texto_extraido",
                            "source_id": 101,
                            "snapshot": "txt/101.txt",
                            "sha256": sha_101,
                            "trecho_exato": text_101[s_dup_inner:e_dup_inner],
                            "inicio": s_dup_inner,
                            "fim": e_dup_inner,
                            "linha_inicio": 4,
                            "linha_fim": 4,
                            "ponteiro_json": "",
                        },
                        {
                            "papel": "alvo_revogado",
                            "tipo_fonte": "texto_extraido",
                            "source_id": 102,
                            "snapshot": "txt/102.txt",
                            "sha256": sha_102,
                            "trecho_exato": text_102[s_102:e_102],
                            "inicio": s_102,
                            "fim": e_102,
                            "linha_inicio": 3,
                            "linha_fim": 3,
                            "ponteiro_json": "",
                        },
                        {
                            "papel": "metadado",
                            "tipo_fonte": "catalogo_sapl",
                            "source_id": 101,
                            "snapshot": "catalog.json",
                            "sha256": "0" * 64,
                            "trecho_exato": "101",
                            "inicio": 0,
                            "fim": 3,
                            "linha_inicio": 1,
                            "linha_fim": 1,
                            "ponteiro_json": "/source_id",
                        },
                    ],
                },
                {
                    "id": "MCR-00002",
                    "categoria": "data_impossivel",
                    "grau": "certo",
                    "urn_origem": catalog[0]["urn"],
                    "norma_origem": "LO 101/2020",
                    "url_origem": catalog[0]["url_norma"],
                    "norma_alvo": "",
                    "url_alvo": "",
                    "detalhe": "Achado adjacente no mesmo texto.",
                    "trecho": text_101[s_adj:e_adj],
                    "teorema": "thm_2",
                    "evidencias": [
                        {
                            "papel": "adjacente",
                            "tipo_fonte": "texto_extraido",
                            "source_id": 101,
                            "snapshot": "txt/101.txt",
                            "sha256": sha_101,
                            "trecho_exato": text_101[s_adj:e_adj],
                            "inicio": s_adj,
                            "fim": e_adj,
                            "linha_inicio": 4,
                            "linha_fim": 4,
                            "ponteiro_json": "",
                        }
                    ],
                },
                {
                    "id": "MCR-00003",
                    "categoria": "data_impossivel",
                    "grau": "certo",
                    "urn_origem": catalog[2]["urn"],
                    "norma_origem": "LO 103/2022",
                    "url_origem": catalog[2]["url_norma"],
                    "norma_alvo": "",
                    "url_alvo": "",
                    "detalhe": "Achado com hash antigo.",
                    "trecho": "Texto alterado",
                    "teorema": "thm_3",
                    "evidencias": [
                        {
                            "papel": "origem",
                            "tipo_fonte": "texto_extraido",
                            "source_id": 103,
                            "snapshot": "txt/103.txt",
                            "sha256": stale_sha,
                            "trecho_exato": "Texto alterado",
                            "inicio": 8,
                            "fim": 22,
                            "linha_inicio": 1,
                            "linha_fim": 1,
                            "ponteiro_json": "",
                        }
                    ],
                },
                {
                    "id": "MCR-00060",
                    "categoria": "publicacao_anterior_sancao",
                    "grau": "certo",
                    "urn_origem": catalog[3]["urn"],
                    "norma_origem": "LO 5585/2025",
                    "url_origem": catalog[3]["url_norma"],
                    "urn_alvo": catalog[3]["urn"],
                    "norma_alvo": "LO 5585/2025",
                    "url_alvo": catalog[3]["url_norma"],
                    "detalhe": "Publicação (20250526) anterior à sanção (20250528)",
                    "trecho": '"data":"2025-05-28"; "data_publicacao":"2025-05-26"',
                    "teorema": "pub_ant_00060",
                    "evidencias": [
                        {
                            "papel": "metadado_sancao",
                            "tipo_fonte": "catalogo_sapl",
                            "source_id": 11401,
                            "snapshot": "catalog.json?source_id=11401",
                            "sha256": "0" * 64,
                            "trecho_exato": '"data":"2025-05-28"',
                            "inicio": 0,
                            "fim": 18,
                            "linha_inicio": 1,
                            "linha_fim": 1,
                            "ponteiro_json": "/data",
                        }
                    ],
                },
                {
                    "id": "MCR-00061",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certo",
                    "urn_origem": catalog[0]["urn"],
                    "norma_origem": "LO 101/2020",
                    "url_origem": catalog[0]["url_norma"],
                    "urn_alvo": catalog[4]["urn"],
                    "norma_alvo": "LO 5586/2025",
                    "url_alvo": catalog[4]["url_norma"],
                    "detalhe": "Cross-law para alvo catalogado somente metadados.",
                    "trecho": "LO 5586/2025",
                    "teorema": "thm_61",
                },
                {
                    "id": "MCR-00062",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certo",
                    "urn_origem": catalog[3]["urn"],
                    "norma_origem": "LO 5585/2025",
                    "url_origem": catalog[3]["url_norma"],
                    "urn_alvo": catalog[5]["urn"],
                    "norma_alvo": "LO 5585/2025",
                    "url_alvo": catalog[5]["url_norma"],
                    "detalhe": "Mesmo rótulo com source_id diferente não deve suprimir alvo.",
                    "trecho": "LO 5585/2025",
                    "teorema": "thm_62",
                },
                {
                    "id": "MCR-00063",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certo",
                    "urn_origem": catalog[0]["urn"],
                    "norma_origem": "LO 101/2020",
                    "url_origem": catalog[0]["url_norma"],
                    "urn_alvo": "urn:lex:br:external:999",
                    "norma_alvo": "LO 999/1999",
                    "url_alvo": "https://external.example.org/norma/999",
                    "detalhe": "Alvo externo não catalogado.",
                    "trecho": "LO 999/1999",
                    "teorema": "thm_63",
                },
                {
                    "id": "MCR-00064",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certo",
                    "urn_origem": catalog[0]["urn"],
                    "norma_origem": "LO 101/2020",
                    "url_origem": catalog[0]["url_norma"],
                    "urn_alvo": "",
                    "norma_alvo": "LO 888/1998",
                    "url_alvo": "",
                    "detalhe": "Alvo sem URL vira texto simples.",
                    "trecho": "LO 888/1998",
                    "teorema": "thm_64",
                },
                {
                    "id": "MCR-00065",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certo",
                    "urn_origem": "",
                    "norma_origem": "LO 5585/2025",
                    "url_origem": catalog[3]["url_norma"],
                    "urn_alvo": "urn:lex:br:missing:5586",
                    "norma_alvo": "LO 5586/2025",
                    "url_alvo": catalog[4]["url_norma"],
                    "detalhe": "Fallback por url_norma exata única sem alterar origin_law_id.",
                    "trecho": "fallback url",
                    "teorema": "thm_65",
                },
                {
                    "id": "MCR-00066",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certo",
                    "urn_origem": catalog[6]["urn"],
                    "norma_origem": "LO 9000/2025",
                    "url_origem": catalog[3]["url_norma"],
                    "urn_alvo": "",
                    "norma_alvo": "LO 9001/2025",
                    "url_alvo": "https://example.org/norma/shared",
                    "detalhe": "URN ambígua e URL compartilhada não devem resolver link IDs.",
                    "trecho": "ambiguo",
                    "teorema": "thm_66",
                },
            ]
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(
                json.dumps(
                    {
                        "normas_no_catalogo": len(catalog),
                        "normas_com_texto": 3,
                        "normas_revogadas_detectadas": 0,
                        "total_achados": len(achados),
                        "revogadas": {},
                    }
                ),
                encoding="utf-8",
            )

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=data_dir)
            site = _load_generated_site(out_html)
            html = site["html"]
            self.assertNotIn("↗", html)
            self.assertNotIn("→", html)

            payload = site["payload"]
            rows_by_id = {row["id"]: row for row in payload["rows"]}
            # Exact-URL fallback resolves link IDs without altering origin_law_id filters/counts
            self.assertIsNone(rows_by_id["MCR-00065"]["origin_law_id"])
            self.assertEqual(rows_by_id["MCR-00065"]["origin_link_id"], 11401)
            self.assertEqual(rows_by_id["MCR-00065"]["target_link_id"], 11402)
            # Ambiguous URN and shared catalog URL must not resolve
            self.assertIsNone(rows_by_id["MCR-00066"]["origin_law_id"])
            self.assertIsNone(rows_by_id["MCR-00066"]["origin_link_id"])
            self.assertIsNone(rows_by_id["MCR-00066"]["target_link_id"])
            # Laws catalog finding count for 11401 reflects only origin_law_id (MCR-00060, MCR-00062), not URL fallback MCR-00065
            laws_parsed = json.loads((docs_dir / "laws.json").read_text(encoding="utf-8"))
            laws_by_id = {law["id"]: law for law in laws_parsed}
            self.assertEqual(laws_by_id[11401]["f"], 2)
            fp = payload["evidence_fingerprint"]
            laws_json = (docs_dir / "laws.json").read_text(encoding="utf-8")
            txt_2020_json = (docs_dir / "txt" / "2020.json").read_text(encoding="utf-8")
            txt_2021_json = (docs_dir / "txt" / "2021.json").read_text(encoding="utf-8")
            txt_2022_json = (docs_dir / "txt" / "2022.json").read_text(encoding="utf-8")

            harness = root / "test_modal_highlights.mjs"
            harness.write_text(
                f"""
import assert from "node:assert/strict";
import {{ webcrypto }} from "node:crypto";
import vm from "node:vm";

function makeNode(tagName, id = "") {{
  const listeners = new Map();
  const classes = new Set();
  const attrs = new Map();
  let _text = "";
  let _innerHTML = "";
  const node = {{
    nodeType: 1,
    tagName: String(tagName || "DIV").toUpperCase(),
    id,
    children: [],
    style: {{ display: "" }},
    value: "",
    open: false,
    hidden: false,
    disabled: false,
    placeholder: "",
    isConnected: true,
    focusCalls: 0,
    scrollCalls: [],
    innerHTMLWrites: 0,
    parentElement: {{ clientWidth: 600 }},
    get className() {{ return Array.from(classes).join(" "); }},
    set className(v) {{
      classes.clear();
      for (const part of String(v || "").split(/\\s+/).filter(Boolean)) classes.add(part);
    }},
    get textContent() {{
      if (node.children.length) return node.children.map(c => c.textContent).join("");
      return _text;
    }},
    set textContent(v) {{
      node.children = [];
      _text = String(v ?? "");
    }},
    get innerHTML() {{ return _innerHTML; }},
    set innerHTML(v) {{
      node.innerHTMLWrites++;
      node.children = [];
      _innerHTML = String(v ?? "");
      _text = _innerHTML;
    }},
    contains() {{ return true; }},
    appendChild(child) {{
      if (child && child.nodeType === 11) {{
        for (const c of child.children) node.children.push(c);
        child.children = [];
        return child;
      }}
      node.children.push(child);
      return child;
    }},
    classList: {{
      toggle(name, force) {{
        if (force) classes.add(name);
        else classes.delete(name);
      }},
      contains(name) {{ return classes.has(name); }},
    }},
    addEventListener(type, fn) {{
      if (!listeners.has(type)) listeners.set(type, []);
      listeners.get(type).push(fn);
    }},
    dispatchEvent(type, ev = {{}}) {{
      for (const fn of listeners.get(type) || []) fn(ev);
    }},
    querySelectorAll() {{ return []; }},
    setAttribute(k, v) {{ attrs.set(k, String(v)); }},
    getAttribute(k) {{ return attrs.has(k) ? attrs.get(k) : null; }},
    removeAttribute(k) {{ attrs.delete(k); }},
    getBoundingClientRect() {{ return {{ width: 600 }}; }},
    blur() {{}},
    focus() {{ node.focusCalls++; doc.activeElement = node; }},
    scrollIntoView(opts) {{ node.scrollCalls.push(opts || {{}}); }},
    showModal() {{ node.open = true; }},
    close() {{
      if (!node.open) return;
      node.open = false;
      setTimeout(() => node.dispatchEvent("close"), 0);
    }},
  }};
  return node;
}}

const elements = new Map();
function getEl(id) {{
  if (!elements.has(id)) elements.set(id, makeNode("DIV", id));
  return elements.get(id);
}}
getEl("site-assets").textContent = {json.dumps(site["asset_urls_raw"])};

const winListeners = new Map();
const docListeners = new Map();
const locationObj = {{ hash: "" }};
const doc = {{
  activeElement: null,
  documentElement: {{ dataset: {{}} }},
  getElementById: getEl,
  createTextNode(text) {{ return {{ nodeType: 3, textContent: String(text ?? "") }}; }},
  createElement(tag) {{ return makeNode(tag); }},
  createDocumentFragment() {{
    return {{
      nodeType: 11,
      children: [],
      appendChild(c) {{ this.children.push(c); return c; }},
    }};
  }},
  addEventListener(type, fn) {{
    if (!docListeners.has(type)) docListeners.set(type, []);
    docListeners.get(type).push(fn);
  }},
}};

const fetchLog = [];
let failNext2022 = true;
let delay2020Gate = null;
let delayDigestGate = null;

const customCrypto = {{
  subtle: {{
    async digest(alg, bytes) {{
      if (delayDigestGate) {{
        const gate = delayDigestGate;
        delayDigestGate = null;
        await gate;
      }}
      return webcrypto.subtle.digest(alg, bytes);
    }},
  }},
}};

function setLoc(url) {{
  const s = String(url || "/");
  const hIdx = s.indexOf("#");
  const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
  locationObj.hash = hIdx === -1 ? "" : s.slice(hIdx);
  const qIdx = beforeHash.indexOf("?");
  locationObj.pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
  locationObj.search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
}}
function curUrl() {{
  return (locationObj.pathname || "/") + (locationObj.search || "") + (locationObj.hash || "");
}}
setLoc("/achados");

const sandbox = {{
  console,
  URLSearchParams,
  TextEncoder,
  crypto: customCrypto,
  setTimeout,
  clearTimeout,
  location: locationObj,
  history: {{
    replaceState(_s, _t, url) {{ setLoc(url); }},
    pushState(_s, _t, url) {{ setLoc(url); }},
  }},
  document: doc,
  window: {{
    matchMedia(q) {{
      return {{ matches: q === "(prefers-reduced-motion: reduce)" }};
    }},
    addEventListener(type, fn) {{
      if (!winListeners.has(type)) winListeners.set(type, []);
      winListeners.get(type).push(fn);
    }},
  }},
  fetch: async (url) => {{
    fetchLog.push(url);
    if (url === {json.dumps(site["asset_urls"]["laws"].removeprefix("."))}) {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(laws_json)}) }};
    }}
    if (url === {json.dumps(site["asset_urls"]["txt"]["2020"].removeprefix("."))}) {{
      if (delay2020Gate) {{
        const gate = delay2020Gate;
        delay2020Gate = null;
        await gate;
      }}
      return {{ ok: true, json: async () => JSON.parse({json.dumps(txt_2020_json)}) }};
    }}
    if (url === {json.dumps(site["asset_urls"]["txt"]["2021"].removeprefix("."))}) {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(txt_2021_json)}) }};
    }}
    if (url === {json.dumps(site["asset_urls"]["txt"]["2022"].removeprefix("."))}) {{
      if (failNext2022) {{
        failNext2022 = false;
        return {{ ok: false, status: 503, json: async () => ({{}}) }};
      }}
      return {{ ok: true, json: async () => JSON.parse({json.dumps(txt_2022_json)}) }};
    }}
    return {{ ok: false, status: 404, json: async () => ({{}}) }};
  }},
}};

const ctx = vm.createContext(sandbox);
vm.runInContext({json.dumps(site["data_js"])}, ctx);
vm.runInContext({json.dumps(site["app_js"])}, ctx);

function fireRoute(nextUrl) {{
  if (String(nextUrl || "").startsWith("#")) {{
    locationObj.hash = nextUrl;
    for (const fn of winListeners.get("hashchange") || []) fn();
  }} else {{
    setLoc(nextUrl);
    for (const fn of winListeners.get("popstate") || []) fn();
  }}
}}

// 1. Achados table renders semantic <tr> rows with modal links (no inline 'Ver trecho na norma' in the list)
const tbodyHtml = getEl("tbody").innerHTML;
assert.match(tbodyHtml, /<tr class="finding-row"[^>]*data-open-id="101" data-finding-id="MCR-00001"[\s\S]*?<a class="finding-row-link finding-norm num"[^>]*data-open-id="101" data-finding-id="MCR-00001"/);
assert.doesNotMatch(tbodyHtml, /Ver trecho na norma/);
assert.doesNotMatch(tbodyHtml, /data-evidence-key="MCR-00001:4"/);

// 2. Open law 101 from catalog with active search token overlapping findings + astral char + hostile HTML
vm.runInContext('catState.ftTokens = ["trecho", "duplicada"];', ctx);
await sandbox.openLawModal(101, {{ fromCatalog: true, findingId: "MCR-00001" }});
const body = getEl("modal-body");
assert.equal(body.textContent, {json.dumps(text_101)});
const marks = body.children.filter(c => c.nodeType === 1 && c.tagName === "MARK");
assert.ok(marks.length >= 4, "expected multiple mark segments");
// Zero nested marks
for (const m of marks) {{
  assert.equal(m.children.length, 0, "mark must not contain nested elements");
}}
// Astral char before span: hostile HTML slice is exact and treated as literal text
const hostileMarks = marks.filter(m => (m.getAttribute("data-evidence-keys") || "").split(",").includes("MCR-00001:0"));
assert.equal(hostileMarks.map(m => m.textContent).join(""), "<script>alert(1)</script> trecho");
assert.ok(hostileMarks[0].classList.contains("is-selected"));
assert.equal(hostileMarks[0].getAttribute("tabindex"), "-1");
assert.equal(hostileMarks[0].scrollCalls[0].behavior, "auto");
// Duplicate/overlapping spans of same finding keep coverage after inner span ends, and adjacent MCR-00002 joins cleanly
const outerCoverage = marks
  .filter(m => (m.getAttribute("data-evidence-keys") || "").split(",").includes("MCR-00001:1"))
  .map(m => m.textContent)
  .join("");
assert.equal(outerCoverage, "Cláusula duplicada e sobreposta.");
const overlapMark = marks.find(m => m.textContent === "duplicada");
assert.equal(overlapMark.getAttribute("data-finding-ids"), "MCR-00001");
assert.equal(overlapMark.getAttribute("data-evidence-keys"), "MCR-00001:1,MCR-00001:2");
assert.ok(overlapMark.classList.contains("law-mark-finding"));
assert.ok(overlapMark.classList.contains("law-mark-search"));
const adjMark = marks.find(m => (m.getAttribute("data-finding-ids") || "") === "MCR-00001,MCR-00002");
assert.equal(adjMark.textContent, " e sobreposta.");

// Sidebar groups findings per law (2 finding groups) with 4 clickable jump buttons + 1 cross-law link
function collectNodes(root, pred, out = []) {{
  if (!root || typeof root !== "object") return out;
  if (pred(root)) out.push(root);
  for (const c of root.children || []) collectNodes(c, pred, out);
  return out;
}}
const jumpGroups = getEl("modal-jump-list").children;
assert.equal(jumpGroups.length, 5);
const jumpButtons = collectNodes(getEl("modal-jump-list"), n => n.tagName === "BUTTON" && (n.className || "").includes("jump-item"));
assert.equal(jumpButtons.length, 4);
for (const btn of jumpButtons) {{
  assert.equal(btn.type, "button");
  assert.equal(btn.getAttribute("role"), null);
  assert.ok(btn.textContent.trim().length > 0, "jump button must have accessible name text");
}}
const crossLawLinks = collectNodes(
  getEl("modal-jump-list"),
  n => n.tagName === "A" && n.getAttribute("data-open-id") === "102" && n.getAttribute("data-evidence-key") === "MCR-00001:3"
);
assert.equal(crossLawLinks.length, 1);
assert.equal(jumpButtons[0].getAttribute("aria-current"), "true");
// Activating another jump button selects and focuses its passage mark
jumpButtons[1].dispatchEvent("click");
assert.equal(jumpButtons[1].getAttribute("aria-current"), "true");
assert.equal(jumpButtons[0].getAttribute("aria-current"), null);
const secondMark = marks.find(m => (m.getAttribute("data-evidence-keys") || "").split(",").includes("MCR-00001:1"));
assert.equal(doc.activeElement, secondMark);

// 3. Cross-law passage route while a law modal is ALREADY open and new digest is pending:
// queued close event from outgoing modal must not cancel the new request or rewrite the new URL.
let releaseRouteDigest;
delayDigestGate = new Promise(r => {{ releaseRouteDigest = r; }});
const passageUrl = `/achados?trecho=MCR-00001:3&rev={fp}`;
fireRoute(passageUrl);
// Let the queued close event from the outgoing modal fire while the new digest is still pending
await new Promise(r => setTimeout(r, 20));
assert.equal(getEl("law-modal").open, true);
assert.equal(curUrl(), passageUrl, "queued close must not rewrite the new passage URL");
releaseRouteDigest();
await new Promise(r => setTimeout(r, 25));
assert.equal(getEl("law-modal").open, true);
assert.equal(curUrl(), passageUrl);
assert.equal(body.textContent, {json.dumps(text_102)});
const crossMarks = body.children.filter(c => c.nodeType === 1 && c.tagName === "MARK");
assert.equal(crossMarks.length, 1);
assert.equal(crossMarks[0].textContent, "<img src=x onerror=alert(1)> texto alvo.");
assert.equal(crossMarks[0].getAttribute("data-evidence-keys"), "MCR-00001:3");
assert.ok(crossMarks[0].classList.contains("is-selected"));
// Close modal manually -> queued close cleans URL back to /achados
getEl("law-modal").close();
await new Promise(r => setTimeout(r, 15));
assert.equal(getEl("law-modal").open, false);
assert.equal(curUrl(), "/achados");

// Opening from a closed modal restores focus to the opener on close
const opener = makeNode("A", "fake-opener");
doc.activeElement = opener;
fireRoute(passageUrl);
await new Promise(r => setTimeout(r, 25));
assert.equal(getEl("law-modal").open, true);
getEl("law-modal").close();
await new Promise(r => setTimeout(r, 15));
assert.equal(getEl("law-modal").open, false);
assert.equal(curUrl(), "/achados");
assert.equal(opener.focusCalls, 1);

// 4. Stale route fingerprint (including legacy #auditoria?...): no fetch, cleans URL to /achados, sets status
const fetchesBeforeStale = fetchLog.length;
fireRoute("#auditoria?trecho=MCR-00001:3&rev=deadbeef0000");
await new Promise(r => setTimeout(r, 15));
assert.equal(getEl("law-modal").open, false);
assert.equal(fetchLog.length, fetchesBeforeStale);
assert.equal(curUrl(), "/achados");
assert.equal(getEl("audit-route-status").hidden, false);
assert.match(getEl("audit-route-status").textContent, /não corresponde/i);

// 5. Legacy ?lei= filter semantics stay intact, redirect to /achados?lei=101, and do not open modal
fireRoute("#auditoria?lei=101");
assert.equal(getEl("law-modal").open, false);
assert.equal(vm.runInContext("activeView", ctx), "findings");
assert.equal(vm.runInContext("state.lei", ctx), 101);
assert.equal(curUrl(), "/achados?lei=101");

// 6. Failed shard fetch is not cached as empty map; retry succeeds, then stale SHA-256 falls back to plain text + status
await sandbox.openLawModal(103, {{ fromCatalog: false, evidenceKey: "MCR-00003:0" }});
assert.match(body.textContent, /Não foi possível carregar/);
// Retry now succeeds, but SHA-256 mismatches -> plain text without marks + Portuguese status
await sandbox.openLawModal(103, {{ fromCatalog: false, evidenceKey: "MCR-00003:0" }});
assert.equal(body.textContent, {json.dumps(text_103)});
assert.equal(body.children.filter(c => c.nodeType === 1 && c.tagName === "MARK").length, 0);
assert.match(getEl("modal-status").textContent, /correspondência exata/i);

// 7. Out-of-order async load fencing: slow 101 must not overwrite fast 102
let release2020;
delay2020Gate = new Promise(r => {{ release2020 = r; }});
vm.runInContext("txtCache.delete(2020);", ctx);
const pSlow = sandbox.openLawModal(101, {{ fromCatalog: false }});
const pFast = sandbox.openLawModal(102, {{ fromCatalog: false }});
await pFast;
assert.equal(body.textContent, {json.dumps(text_102)});
release2020();
await pSlow;
assert.equal(body.textContent, {json.dumps(text_102)}, "late request must not overwrite newer modal content");

// 8. Close during async Web Crypto digest fencing
let releaseDigest;
delayDigestGate = new Promise(r => {{ releaseDigest = r; }});
const pClosing = sandbox.openLawModal(102, {{ fromCatalog: false, evidenceKey: "MCR-00001:3" }});
await new Promise(r => setTimeout(r, 10));
getEl("law-modal").close();
releaseDigest();
await pClosing;
assert.equal(getEl("law-modal").open, false);
assert.equal(getEl("modal-findings").hidden, true);

// 9. Achados compact row links: native modal path links (no target="_blank"), finding-only button fallback for uncataloged rows, zero arrows
fireRoute("/achados");
const cardsHtml = getEl("tbody").innerHTML;
assert.doesNotMatch(cardsHtml, /[↗→]/);
// Metadata-only cataloged finding (11401): native path href, no target=_blank
assert.match(
  cardsHtml,
  /<a class="finding-row-link finding-norm num" href="\\/achados\\?norma=11401&amp;achado=MCR-00060" data-open-id="11401" data-finding-id="MCR-00060" data-sapl-url="https:\\/\\/example\\.org\\/norma\\/11401"/
);
// Cross-law finding with cataloged origin (101)
assert.match(
  cardsHtml,
  /<a class="finding-row-link finding-norm num" href="\\/achados\\?norma=101&amp;achado=MCR-00061" data-open-id="101" data-finding-id="MCR-00061" data-sapl-url="https:\\/\\/example\\.org\\/norma\\/101"/
);
// Same label but distinct catalog IDs (origin 11401)
assert.match(
  cardsHtml,
  /<a class="finding-row-link finding-norm num" href="\\/achados\\?norma=11401&amp;achado=MCR-00062" data-open-id="11401" data-finding-id="MCR-00062" data-sapl-url="https:\\/\\/example\\.org\\/norma\\/11401"/
);
// Cataloged origin with external/plain targets still opens origin modal from row
assert.match(
  cardsHtml,
  /<a class="finding-row-link finding-norm num" href="\\/achados\\?norma=101&amp;achado=MCR-00063" data-open-id="101" data-finding-id="MCR-00063" data-sapl-url="https:\\/\\/example\\.org\\/norma\\/101"/
);
assert.match(
  cardsHtml,
  /<a class="finding-row-link finding-norm num" href="\\/achados\\?norma=101&amp;achado=MCR-00064" data-open-id="101" data-finding-id="MCR-00064" data-sapl-url="https:\\/\\/example\\.org\\/norma\\/101"/
);
// Exact-URL fallback resolves origin (11401) modal link
assert.match(
  cardsHtml,
  /<a class="finding-row-link finding-norm num" href="\\/achados\\?norma=11401&amp;achado=MCR-00065" data-open-id="11401" data-finding-id="MCR-00065" data-sapl-url="https:\\/\\/example\\.org\\/norma\\/11401"/
);
// Ambiguous URN and shared catalog URL (no resolved catalog law ID) render a finding-only fallback button
assert.match(
  cardsHtml,
  /<button type="button" class="finding-row-link finding-norm num" data-finding-only="MCR-00066" data-row-index="\\d+"/
);

// 10. Plain click, in-place open preserving filters/page & #tbody, user close stripping norma/achado, Back, same-URL reopen, modified clicks, cold load, invalid IDs
fireRoute("/achados?sev=high&q=5585");
vm.runInContext('state.page = 2;', ctx);
const tbodyEl = getEl("tbody");
const normHref = "/achados?sev=high&q=5585&norma=11401&achado=MCR-00060";
const mockNormLink = makeNode("A", "norm-link-11401");
mockNormLink.dataset = {{ openId: "11401", findingId: "MCR-00060", saplUrl: "https://example.org/norma/11401" }};
mockNormLink.textContent = "LO 5585/2025";
mockNormLink.setAttribute("href", normHref);
mockNormLink.closest = (sel) => sel === "a[data-open-id]" ? mockNormLink : null;
doc.activeElement = mockNormLink;

function dispatchCardClick(overrides = {{}}) {{
  const ev = {{
    defaultPrevented: false,
    button: 0,
    metaKey: false,
    ctrlKey: false,
    shiftKey: false,
    altKey: false,
    target: mockNormLink,
    currentTarget: tbodyEl,
    preventDefault() {{ this.defaultPrevented = true; }},
    ...overrides,
  }};
  tbodyEl.dispatchEvent("click", ev);
  return ev;
}}

// Plain click intercepts SPA path navigation in-place: #tbody must NOT be rewritten, filters/page preserved, modal opens for 11401
const writesBeforeInPlace = tbodyEl.innerHTMLWrites;
const htmlBeforeInPlace = tbodyEl.innerHTML;
const plainEv = dispatchCardClick();
assert.equal(plainEv.defaultPrevented, true);
await new Promise(r => setTimeout(r, 20));
assert.equal(curUrl(), normHref);
assert.equal(tbodyEl.innerHTMLWrites, writesBeforeInPlace, "in-place open must not replace #tbody");
assert.equal(tbodyEl.innerHTML, htmlBeforeInPlace);
assert.equal(vm.runInContext("state.sev", ctx), "high");
assert.equal(vm.runInContext("state.q", ctx), "5585");
assert.equal(vm.runInContext("state.page", ctx), 2);
assert.equal(getEl("law-modal").open, true);
assert.match(getEl("modal-title").textContent, /LO 5585\\/2025/);
assert.equal(getEl("modal-sapl").href, "https://example.org/norma/11401");
assert.match(body.textContent, /Texto não extraído/);

// User close strips norma/achado preserving underlying findings facets (/achados?sev=high&q=5585) and restores focus
getEl("law-modal").close();
await new Promise(r => setTimeout(r, 20));
assert.equal(getEl("law-modal").open, false);
assert.equal(curUrl(), "/achados?sev=high&q=5585");
assert.equal(vm.runInContext("state.page", ctx), 2);
assert.equal(mockNormLink.focusCalls, 1);

// Same-URL plain click intercepts to reopen; modified/middle clicks always keep native href semantics
doc.activeElement = mockNormLink;
setLoc(normHref);
assert.equal(dispatchCardClick({{ metaKey: true }}).defaultPrevented, false);
assert.equal(dispatchCardClick({{ ctrlKey: true }}).defaultPrevented, false);
assert.equal(dispatchCardClick({{ button: 1 }}).defaultPrevented, false);
assert.equal(getEl("law-modal").open, false);
const sameUrlEv = dispatchCardClick();
assert.equal(sameUrlEv.defaultPrevented, true);
await new Promise(r => setTimeout(r, 20));
assert.equal(getEl("law-modal").open, true);

// Browser Back from filtered page > 1 dismisses modal via route-close fencing without resetting page or rewriting #tbody, restoring focus to opener
const writesBeforeBack = tbodyEl.innerHTMLWrites;
const htmlBeforeBack = tbodyEl.innerHTML;
const focusBeforeBack = mockNormLink.focusCalls;
fireRoute("/achados?sev=high&q=5585");
await new Promise(r => setTimeout(r, 20));
assert.equal(getEl("law-modal").open, false);
assert.equal(curUrl(), "/achados?sev=high&q=5585");
assert.equal(vm.runInContext("pendingRouteCloses", ctx), 0);
assert.equal(vm.runInContext("state.sev", ctx), "high");
assert.equal(vm.runInContext("state.q", ctx), "5585");
assert.equal(vm.runInContext("state.page", ctx), 2);
assert.equal(tbodyEl.innerHTMLWrites, writesBeforeBack, "Back to unchanged findings facets must not rewrite #tbody");
assert.equal(tbodyEl.innerHTML, htmlBeforeBack, "Back to unchanged findings facets must keep card DOM intact");
assert.equal(mockNormLink.focusCalls, focusBeforeBack + 1, "Back dismissal must return focus to opener");

// Cold load from / via legacy #auditoria?... enters /achados first, normalizes URL, and opens cataloged metadata-only target modal (11402)
fireRoute("/");
assert.equal(vm.runInContext("activeView", ctx), "home");
fireRoute("#auditoria?sev=high&norma=11402&achado=MCR-00061");
await new Promise(r => setTimeout(r, 20));
assert.equal(vm.runInContext("activeView", ctx), "findings");
assert.equal(curUrl(), "/achados?sev=high&norma=11402&achado=MCR-00061");
assert.equal(vm.runInContext("state.sev", ctx), "high");
assert.equal(getEl("law-modal").open, true);
assert.match(getEl("modal-title").textContent, /LO 5586\\/2025/);
getEl("law-modal").close();
await new Promise(r => setTimeout(r, 20));
assert.equal(curUrl(), "/achados?sev=high");

// Invalid norma IDs are rejected without opening modal or fetching
const fetchesBeforeInvalid = fetchLog.length;
for (const badUrl of [
  "/achados?norma=0",
  "/achados?norma=-1",
  "/achados?norma=abc",
  "/achados?norma=999999",
  "/achados?norma=9007199254740992",
]) {{
  fireRoute(badUrl);
  await new Promise(r => setTimeout(r, 10));
  assert.equal(getEl("law-modal").open, false, `bad url must not open modal: ${{badUrl}}`);
  assert.equal(fetchLog.length, fetchesBeforeInvalid, `bad url must not fetch: ${{badUrl}}`);
  assert.equal(curUrl(), "/achados");
}}
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(harness)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)

    def test_audit_charts_grid_and_wrapping_labels(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            (res_dir / "achados.json").write_text("[]", encoding="utf-8")
            (res_dir / "resumo.json").write_text(
                json.dumps(
                    {
                        "normas_no_catalogo": 10,
                        "normas_com_texto": 8,
                        "normas_revogadas_detectadas": 0,
                        "total_achados": 0,
                        "revogadas": {},
                    }
                ),
                encoding="utf-8",
            )

            out_html = root / "index.html"
            generate_site(res_dir, out_html)
            site = _load_generated_site(out_html)
            html = site["html"]
            styles_css = site["styles_css"]

            self.assertEqual(html.count('<section class="charts-grid">'), 1)
            self.assertNotIn('<section class="grid-2">', html)
            self.assertNotIn('<div class="charts-stack">', html)

            audit_match = re.search(
                r'<main class="content" id="view-audit"[^>]*>(.*?)</main>', html, re.S
            )
            self.assertIsNotNone(audit_match)
            audit_html = audit_match.group(1)

            grid_match = re.search(r'<section class="charts-grid">(.*?)</section>', audit_html, re.S)
            self.assertIsNotNone(grid_match)
            grid_html = grid_match.group(1)

            # Band order in #view-audit: full-width year chart -> stacked full-width donuts -> full-width legislature chart
            year_pos = audit_html.find('id="year-chart"')
            grid_pos = audit_html.find('<section class="charts-grid">')
            cat_pos = grid_html.find('id="cat-chart"')
            ext_pos = grid_html.find('id="extraction-chart"')
            leg_pos = audit_html.find('id="legislature-chart"')
            self.assertTrue(0 < year_pos < grid_pos < leg_pos)
            self.assertTrue(0 < cat_pos < ext_pos)
            self.assertIn("Leis publicadas e achados por ano", audit_html)
            self.assertNotIn('id="stats"', audit_html)
            self.assertNotIn('id="audit-findings-panel"', audit_html)
            self.assertNotIn("laws-year-chart", html)
            self.assertNotIn("laws-year-meta", html)
            self.assertNotIn("renderLawsByYearChart", html)
            self.assertNotIn("renderBarChart", html)

            # Tooltips must live outside clipping .panel containers (after </main> / .shell)
            tooltip_pos = html.find('id="year-tooltip"')
            donut_tooltip_pos = html.find('id="donut-tooltip"')
            shell_end_pos = html.find('id="law-modal"')
            self.assertTrue(0 < audit_match.end() < tooltip_pos < donut_tooltip_pos < shell_end_pos)
            self.assertRegex(html, r'<div class="chart-tooltip" id="donut-tooltip" role="tooltip" hidden></div>')

            grid_css = re.search(r"\.charts-grid\s*\{([^}]*)\}", styles_css)
            self.assertIsNotNone(grid_css)
            self.assertIn("grid-template-columns: minmax(0, 1fr);", grid_css.group(1))
            self.assertIn("align-items: start;", grid_css.group(1))
            self.assertNotIn("align-items: stretch;", grid_css.group(1))

            # All 28 category tokens exist in light and dark themes with >= 3:1 contrast
            def hex_lum(h: str) -> float:
                h = h.lstrip("#")
                rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
                lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
                return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

            def contrast_ratio(a: str, b: str) -> float:
                la, lb = hex_lum(a), hex_lum(b)
                hi, lo = max(la, lb), min(la, lb)
                return (hi + 0.05) / (lo + 0.05)

            dark_block_m = re.search(
                r"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{\s*:root\s*\{([^}]*)\}",
                styles_css,
                re.S,
            )
            self.assertIsNotNone(dark_block_m)
            light_block_m = re.search(r":root\s*\{([^}]*)\}", styles_css, re.S)
            self.assertIsNotNone(light_block_m)
            light_css = light_block_m.group(1)
            dark_css = dark_block_m.group(1)
            light_bg = re.search(r"--surface-subtle:\s*(#[0-9A-Fa-f]{6})", light_css).group(1)
            light_panel = re.search(r"--surface:\s*(#[0-9A-Fa-f]{6})", light_css).group(1)
            dark_bg = re.search(r"--surface-subtle:\s*(#[0-9A-Fa-f]{6})", dark_css).group(1)
            dark_panel = re.search(r"--surface:\s*(#[0-9A-Fa-f]{6})", dark_css).group(1)
            for idx in range(1, 31):
                lm = re.search(rf"--cat-{idx}:\s*(#[0-9A-Fa-f]{{6}})", light_css)
                dm = re.search(rf"--cat-{idx}:\s*(#[0-9A-Fa-f]{{6}})", dark_css)
                self.assertIsNotNone(lm, f"missing light --cat-{idx}")
                self.assertIsNotNone(dm, f"missing dark --cat-{idx}")
                self.assertGreaterEqual(contrast_ratio(lm.group(1), light_bg), 3.0, f"light track --cat-{idx}")
                self.assertGreaterEqual(contrast_ratio(lm.group(1), light_panel), 3.0, f"light panel --cat-{idx}")
                self.assertGreaterEqual(contrast_ratio(dm.group(1), dark_bg), 3.0, f"dark track --cat-{idx}")
                self.assertGreaterEqual(contrast_ratio(dm.group(1), dark_panel), 3.0, f"dark panel --cat-{idx}")

            stats_css = re.search(r"\.stats\s*\{([^}]*)\}", styles_css)
            self.assertIsNotNone(stats_css)
            self.assertIn("align-items: stretch;", stats_css.group(1))

            media_760 = _extract_css_block(styles_css, r"@media\s*\(max-width:\s*760px\)")
            self.assertIsNotNone(media_760)
            self.assertRegex(
                media_760,
                r"\.donut-layout[^{]*\{[^}]*flex-direction:\s*column;",
            )
            media_560 = _extract_css_block(styles_css, r"@media\s*\(max-width:\s*560px\)")
            self.assertIsNotNone(media_560)
            self.assertRegex(
                media_560,
                r"\.donut-legend--multi[^{]*\{\s*grid-template-columns:\s*minmax\(0,\s*1fr\);",
            )

            donut_tooltip_label_css = re.search(r"\.donut-tooltip-label\s*\{([^}]*)\}", styles_css)
            self.assertIsNotNone(donut_tooltip_label_css)
            self.assertIn("overflow-wrap: anywhere;", donut_tooltip_label_css.group(1))
            self.assertNotIn("white-space: nowrap", donut_tooltip_label_css.group(1))
            self.assertNotIn("text-overflow: ellipsis", donut_tooltip_label_css.group(1))

            donut_layout_css = re.search(r"\.donut-layout\s*\{([^}]*)\}", styles_css)
            self.assertIsNotNone(donut_layout_css)
            self.assertIn("flex-direction: row;", donut_layout_css.group(1))
            self.assertIn("align-items: center;", donut_layout_css.group(1))

            donut_legend_css = re.search(r"\.donut-legend\s*\{([^}]*)\}", styles_css)
            self.assertIsNotNone(donut_legend_css)
            self.assertIn("display: grid;", donut_legend_css.group(1))
            self.assertIn("max-width: 380px;", donut_legend_css.group(1))

            donut_legend_multi_css = re.search(r"\.donut-legend--multi\s*\{([^}]*)\}", styles_css)
            self.assertIsNotNone(donut_legend_multi_css)
            self.assertIn("max-width: none;", donut_legend_multi_css.group(1))
            self.assertIn("grid-template-columns: repeat(2, minmax(0, 1fr));", donut_legend_multi_css.group(1))

            donut_legend_target_css = re.search(r"\.donut-legend-target\s*\{([^}]*)\}", styles_css)
            self.assertIsNotNone(donut_legend_target_css)
            self.assertIn("min-width: 0;", donut_legend_target_css.group(1))
            self.assertIn("align-items: baseline;", donut_legend_target_css.group(1))

            donut_legend_label_css = re.search(r"\.donut-legend-label\s*\{([^}]*)\}", styles_css)
            self.assertIsNotNone(donut_legend_label_css)
            self.assertIn("min-width: 0;", donut_legend_label_css.group(1))
            self.assertIn("white-space: nowrap;", donut_legend_label_css.group(1))
            self.assertIn("overflow: hidden;", donut_legend_label_css.group(1))
            self.assertIn("text-overflow: ellipsis;", donut_legend_label_css.group(1))
            self.assertNotIn("overflow-wrap: anywhere;", donut_legend_label_css.group(1))

            donut_legend_val_css = re.search(r"\.donut-legend-val\s*\{([^}]*)\}", styles_css)
            self.assertIsNotNone(donut_legend_val_css)
            self.assertIn("min-width: 5ch;", donut_legend_val_css.group(1))
            self.assertIn("text-align: right;", donut_legend_val_css.group(1))

            donut_legend_pct_css = re.search(r"\.donut-legend-pct\s*\{([^}]*)\}", styles_css)
            self.assertIsNotNone(donut_legend_pct_css)
            self.assertIn("min-width: 5.5ch;", donut_legend_pct_css.group(1))
            self.assertIn("text-align: right;", donut_legend_pct_css.group(1))

            self.assertNotRegex(
                styles_css,
                r"\.donut-figure\.has-active\s+\.donut-legend-target[^{]*\{[^}]*opacity:",
            )

            donut_focus_css = re.search(r"\.donut-slice-target:focus-visible\s*\{([^}]*)\}", styles_css)
            self.assertIsNotNone(donut_focus_css)
            self.assertIn("outline:", donut_focus_css.group(1))

            donut_tip_css = re.search(r"#donut-tooltip\s*\{([^}]*)\}", styles_css)
            self.assertIsNotNone(donut_tip_css)
            self.assertIn("pointer-events: auto;", donut_tip_css.group(1))

            donut_wrap_css = re.search(r"\.donut-wrap\s*\{([^}]*)\}", styles_css)
            self.assertIsNotNone(donut_wrap_css)
            self.assertIn("width: min(248px, 100%);", donut_wrap_css.group(1))
            self.assertIn("aspect-ratio: 1;", donut_wrap_css.group(1))

            self.assertNotIn(".donut-small-slices", styles_css)
            self.assertNotIn(".donut-small-slice-link", styles_css)
            self.assertNotIn(".donut-note", styles_css)
            self.assertNotIn(".donut-detail", styles_css)
            self.assertNotIn(".donut-figure--stacked", styles_css)

    def test_combined_year_chart_behavior(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            achados = [
                {
                    "id": "A1",
                    "categoria": "citacao_lei_revogada",
                    "norma_origem": "LO 10/2020",
                    "norma_alvo": "LO 1/2000",
                    "url_origem": "https://example.org/10",
                    "url_alvo": "https://example.org/1",
                    "ano": 2020,
                    "tipo": "LO",
                    "tema": "administrativo",
                    "detalhe": "Detalhe 2020 A",
                    "trecho": "",
                    "teorema": "t1",
                },
                {
                    "id": "A2",
                    "categoria": "citacao_lei_revogada",
                    "norma_origem": "LO 11/2020",
                    "norma_alvo": "LO 1/2000",
                    "url_origem": "https://example.org/11",
                    "url_alvo": "https://example.org/1",
                    "ano": 2020,
                    "tipo": "LO",
                    "tema": "administrativo",
                    "detalhe": "Detalhe 2020 B",
                    "trecho": "",
                    "teorema": "t2",
                },
                {
                    "id": "A3",
                    "categoria": "citacao_lei_revogada",
                    "norma_origem": "LO 12/2022",
                    "norma_alvo": "LO 1/2000",
                    "url_origem": "https://example.org/12",
                    "url_alvo": "https://example.org/1",
                    "ano": 2022,
                    "tipo": "LO",
                    "tema": "administrativo",
                    "detalhe": "Detalhe 2022",
                    "trecho": "",
                    "teorema": "t3",
                },
                {
                    "id": "A0",
                    "categoria": "citacao_lei_revogada",
                    "norma_origem": "LO 0/0",
                    "norma_alvo": "LO 1/2000",
                    "url_origem": "https://example.org/0",
                    "url_alvo": "https://example.org/1",
                    "ano": 0,
                    "tipo": "LO",
                    "tema": "administrativo",
                    "detalhe": "Ano invalido",
                    "trecho": "",
                    "teorema": "t0",
                },
            ]
            resumo_full = {
                "normas_no_catalogo": 20,
                "normas_com_texto": 18,
                "normas_revogadas_detectadas": 1,
                "total_achados": len(achados),
                "revogadas": {},
                "normas_por_ano": {"2021": 5, "2019": 4, "2020": 8, "0": 99},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo_full), encoding="utf-8")

            out_html = root / "index.html"
            generate_site(res_dir, out_html)
            site = _load_generated_site(out_html)

            harness = root / "test_year_chart.mjs"
            harness.write_text(
                f"""
import assert from "node:assert/strict";
import vm from "node:vm";

function runDashboard(payloadObj) {{
  const elements = new Map();
  let focusedEl = null;

  function parseYearGroups(html, svgEl) {{
    const groups = [];
    const re = /<g class="([^"]*)" data-ano="(\\d+)" data-index="(\\d+)" tabindex="([^"]*)"/g;
    let m;
    while ((m = re.exec(html)) !== null) {{
      const classes = new Set(m[1].split(/\\s+/).filter(Boolean));
      const attrs = new Map([
        ["data-ano", m[2]],
        ["data-index", m[3]],
        ["tabindex", m[4]],
      ]);
      const listeners = new Map();
      const g = {{
        dataset: {{ ano: m[2], index: m[3] }},
        classList: {{
          add(c) {{ classes.add(c); }},
          remove(c) {{ classes.delete(c); }},
          contains(c) {{ return classes.has(c); }},
        }},
        addEventListener(type, fn) {{
          if (!listeners.has(type)) listeners.set(type, []);
          listeners.get(type).push(fn);
        }},
        dispatchEvent(type, ev = {{}}) {{
          for (const fn of listeners.get(type) || []) fn(ev);
        }},
        setAttribute(k, v) {{ attrs.set(k, String(v)); }},
        getAttribute(k) {{ return attrs.get(k) ?? null; }},
        getBoundingClientRect() {{ return {{ left: 100 + groups.length * 40, top: 200, width: 32, height: 150 }}; }},
        focus() {{
          focusedEl = g;
          sandbox.document.activeElement = g;
          g.dispatchEvent("focus");
        }},
        _svg: svgEl,
      }};
      groups.push(g);
    }}
    return groups;
  }}

  function makeEl(id) {{
    const listeners = new Map();
    const classes = new Set();
    const attrs = new Map();
    let _innerHTML = "";
    let _groups = [];
    const el = {{
      id,
      style: {{ display: "", left: "", top: "" }},
      hidden: id === "year-tooltip",
      value: "",
      textContent: "",
      get innerHTML() {{ return _innerHTML; }},
      set innerHTML(v) {{
        _innerHTML = String(v);
        if (id === "year-chart") _groups = parseYearGroups(_innerHTML, el);
      }},
      open: false,
      disabled: false,
      placeholder: "",
      parentElement: {{ clientWidth: 640, clientHeight: 240 }},
      classList: {{
        add(name) {{ classes.add(name); }},
        remove(name) {{ classes.delete(name); }},
        toggle(name, force) {{
          if (force) classes.add(name);
          else classes.delete(name);
        }},
        contains(name) {{ return classes.has(name); }},
      }},
      addEventListener(type, fn) {{
        if (!listeners.has(type)) listeners.set(type, []);
        listeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        for (const fn of listeners.get(type) || []) fn(ev);
      }},
      querySelectorAll(sel) {{
        if (id === "year-chart" && sel === ".year-group") return _groups;
        return [];
      }},
      querySelector(sel) {{
        if (id === "year-chart") {{
          const m = sel.match(/data-ano="(\\d+)"/);
          if (m) return _groups.find(g => g.dataset.ano === m[1]) || null;
        }}
        return null;
      }},
      contains(node) {{
        if (id === "year-chart") return node === el || _groups.includes(node);
        return node === el;
      }},
      setAttribute(k, v) {{ attrs.set(k, String(v)); }},
      getAttribute(k) {{ return attrs.get(k) ?? null; }},
      removeAttribute(k) {{ attrs.delete(k); }},
      getBoundingClientRect() {{
        if (id === "year-tooltip") return {{ width: 220, height: 100 }};
        return {{ width: 640, height: 240, left: 40, top: 80 }};
      }},
      blur() {{}},
      focus() {{ focusedEl = el; }},
      showModal() {{ el.open = true; }},
      close() {{ el.open = false; }},
    }};
    return el;
  }}

  function getEl(id) {{
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  }}

  const winListeners = new Map();
  const docListeners = new Map();
  const locationObj = {{ pathname: "/auditoria", search: "", hash: "" }};
  function setLoc(url) {{
    const s = String(url || "/");
    const hIdx = s.indexOf("#");
    const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
    locationObj.hash = hIdx === -1 ? "" : s.slice(hIdx);
    const qIdx = beforeHash.indexOf("?");
    locationObj.pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
    locationObj.search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
  }}
  const sandbox = {{
    console,
    URLSearchParams,
    setTimeout,
    clearTimeout,
    location: locationObj,
    history: {{
      replaceState(_s, _t, url) {{ setLoc(url); }},
      pushState(_s, _t, url) {{ setLoc(url); }},
    }},
    document: {{
      activeElement: null,
      getElementById: getEl,
      addEventListener(type, fn) {{
        if (!docListeners.has(type)) docListeners.set(type, []);
        docListeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        for (const fn of docListeners.get(type) || []) fn(ev);
      }},
    }},
    window: {{
      innerWidth: 1200,
      innerHeight: 800,
      addEventListener(type, fn) {{
        if (!winListeners.has(type)) winListeners.set(type, []);
        winListeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        for (const fn of winListeners.get(type) || []) fn(ev);
      }},
    }},
    fetch: async () => ({{ ok: false, status: 404, json: async () => ({{}}) }}),
  }};

  const ctx = vm.createContext(sandbox);
  vm.runInContext(`globalThis.MCR_SITE_DATA = JSON.parse(${{JSON.stringify(JSON.stringify(payloadObj))}});`, ctx);
  vm.runInContext({json.dumps(site["app_js"])}, ctx);
  const getAno = () => vm.runInContext("state.ano", ctx);
  return {{ sandbox, getEl, getAno, getFocused: () => focusedEl }};
}}

const basePayload = {json.dumps(site["payload"])};
const plain = v => JSON.parse(JSON.stringify(v));

// 1. Sorted numeric union of positive years, absent entries are 0, filters do not alter series
{{
  const {{ sandbox, getEl, getAno }} = runDashboard(basePayload);
  const data = sandbox.buildYearTimelineData();
  assert.deepEqual(plain(data.years), [2019, 2020, 2021, 2022]);
  assert.equal(data.hasLawsSeries, true);
  assert.deepEqual(plain(data.points), [
    {{ year: 2019, leis: 4, achados: 0 }},
    {{ year: 2020, leis: 8, achados: 2 }},
    {{ year: 2021, leis: 5, achados: 0 }},
    {{ year: 2022, leis: 0, achados: 1 }},
  ]);
  assert.equal(getEl("year-meta").textContent, "2019–2022");
  assert.match(getEl("year-legend").innerHTML, /Leis publicadas/);
  assert.match(getEl("year-legend").innerHTML, /Achados/);

  // Tooltip formatting + ratio guard
  const tip2020 = sandbox.formatYearTooltip(data.points[1], true);
  assert.equal(tip2020.leisText, "8");
  assert.equal(tip2020.achadosText, "2");
  assert.equal(tip2020.ratioText, "0,25");
  assert.match(tip2020.html, /Achados por lei publicada/);

  // Zero catalog denominator omits ratio
  const tip2022 = sandbox.formatYearTooltip(data.points[3], true);
  assert.equal(tip2022.leisText, "0");
  assert.equal(tip2022.achadosText, "1");
  assert.equal(tip2022.ratioText, null);
  assert.doesNotMatch(tip2022.html, /Achados por lei publicada/);

  // Hover opens tooltip; Escape dismisses without clearing filter
  const svg = getEl("year-chart");
  let groups = svg.querySelectorAll(".year-group");
  assert.equal(groups.length, 4);

  // Clicking catalog-only year (2019) shows tooltip without navigating
  groups[0].dispatchEvent("click");
  assert.equal(getAno(), 0);
  assert.equal(sandbox.location.pathname + sandbox.location.search, "/auditoria");
  assert.equal(getEl("year-tooltip").hidden, false);
  assert.match(getEl("year-tooltip").innerHTML, /2019/);

  // Clicking year with findings (2020) navigates to /achados?ano=2020 (charts stay unfiltered on Auditoria)
  groups[1].dispatchEvent("click");
  assert.equal(sandbox.location.pathname + sandbox.location.search, "/achados?ano=2020");
  assert.equal(sandbox.buildYearTimelineData().years.length, 4);

  // Return to Auditoria to test hover/Escape and keyboard navigation
  sandbox.navigateRoute("/auditoria");
  groups = svg.querySelectorAll(".year-group");
  assert.equal(groups[1].classList.contains("is-selected"), false);
  assert.equal(groups[0].classList.contains("is-dimmed"), false);

  // Hover + Escape dismisses tooltip
  groups[1].dispatchEvent("mouseenter", {{ clientX: 250, clientY: 300 }});
  assert.equal(getEl("year-tooltip").hidden, false);
  sandbox.document.dispatchEvent("keydown", {{ key: "Escape", preventDefault() {{}} }});
  assert.equal(getEl("year-tooltip").hidden, true);

  // Keyboard navigation: ArrowRight / ArrowLeft / Home / End and Enter/Space drill-down
  groups[1].dispatchEvent("keydown", {{ key: "ArrowRight", preventDefault() {{}} }});
  assert.equal(sandbox.document.activeElement.dataset.ano, "2021");
  groups[2].dispatchEvent("keydown", {{ key: "ArrowLeft", preventDefault() {{}} }});
  assert.equal(sandbox.document.activeElement.dataset.ano, "2020");
  groups[1].dispatchEvent("keydown", {{ key: "End", preventDefault() {{}} }});
  assert.equal(sandbox.document.activeElement.dataset.ano, "2022");
  groups[3].dispatchEvent("keydown", {{ key: "Home", preventDefault() {{}} }});
  assert.equal(sandbox.document.activeElement.dataset.ano, "2019");
  groups[0].dispatchEvent("keydown", {{ key: "ArrowRight", preventDefault() {{}} }});
  assert.equal(sandbox.document.activeElement.dataset.ano, "2020");

  // Pressing Enter on 2020 navigates to /achados?ano=2020
  groups[1].dispatchEvent("keydown", {{ key: "Enter", preventDefault() {{}} }});
  assert.equal(sandbox.location.pathname + sandbox.location.search, "/achados?ano=2020");

  // Pressing Space on 2022 navigates to /achados?ano=2022
  sandbox.navigateRoute("/auditoria");
  groups = svg.querySelectorAll(".year-group");
  groups[3].dispatchEvent("keydown", {{ key: " ", preventDefault() {{}} }});
  assert.equal(sandbox.location.pathname + sandbox.location.search, "/achados?ano=2022");

  // Touchstart -> click on a year with findings navigates to /achados?ano=2020
  sandbox.navigateRoute("/auditoria");
  groups = svg.querySelectorAll(".year-group");
  groups[1].dispatchEvent("touchstart");
  groups[1].dispatchEvent("click");
  assert.equal(sandbox.location.pathname + sandbox.location.search, "/achados?ano=2020");

  // Resize preserves focused year on the replacement group so next arrow key keeps navigating years
  sandbox.navigateRoute("/auditoria");
  groups = svg.querySelectorAll(".year-group");
  groups[2].focus();
  const oldFocused = sandbox.document.activeElement;
  assert.equal(oldFocused.dataset.ano, "2021");
  sandbox.window.dispatchEvent("resize");
  const resizedGroups = svg.querySelectorAll(".year-group");
  assert.equal(sandbox.document.activeElement, resizedGroups[2]);
  assert.notEqual(sandbox.document.activeElement, oldFocused);
  sandbox.document.activeElement.dispatchEvent("keydown", {{ key: "ArrowRight", preventDefault() {{}} }});
  assert.equal(sandbox.document.activeElement, resizedGroups[3]);
  assert.equal(sandbox.document.activeElement.dataset.ano, "2022");
}}

// 2. Absent catalog series marks unavailable and omits ratio
{{
  const noCatalog = structuredClone(basePayload);
  delete noCatalog.resumo.normas_por_ano;
  const {{ sandbox, getEl }} = runDashboard(noCatalog);
  const data = sandbox.buildYearTimelineData();
  assert.equal(data.hasLawsSeries, false);
  assert.deepEqual(plain(data.years), [2020, 2022]);
  assert.match(getEl("year-legend").innerHTML, /indisponível/i);
  const tip = sandbox.formatYearTooltip(data.points[0], false);
  assert.equal(tip.leisText, "Indisponível");
  assert.equal(tip.ratioText, null);
  assert.doesNotMatch(tip.html, /Achados por lei publicada/);
}}

// 3. Empty union shows 'Sem dados por ano'
{{
  const emptyPayload = structuredClone(basePayload);
  emptyPayload.rows = [];
  emptyPayload.resumo.normas_por_ano = {{}};
  const {{ getEl }} = runDashboard(emptyPayload);
  assert.match(getEl("year-chart").innerHTML, /Sem dados por ano/);
  assert.equal(getEl("year-meta").textContent, "");
}}
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(harness)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)

    def test_ui_redesign_theme_nav_and_organic_constraints(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            data_dir = root / "data"
            data_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            achados = [
                {
                    "id": "MCR-00001",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certo",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                    "norma_origem": "LO 100/2020",
                    "url_origem": "https://example.org/norma/1001",
                    "norma_alvo": "LO 10/2010",
                    "url_alvo": "https://example.org/norma/10",
                    "detalhe": "Cita norma revogada",
                    "trecho": "Art. 1º Aplica-se a Lei 10/2010.",
                    "teorema": "thm_1",
                },
            ]
            resumo = {
                "normas_no_catalogo": 5,
                "normas_com_texto": 4,
                "normas_revogadas_detectadas": 1,
                "total_achados": 1,
                "normas_por_ano": {"2020": 5},
                "revogadas": {},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=data_dir)
            site = _load_generated_site(out_html)
            html = site["html"]
            css = site["styles_css"]

            # Organic handcrafted constraints: zero shadows, <=2 font families, subtle paper texture
            self.assertNotIn("box-shadow", css)
            self.assertNotIn("drop-shadow", css)
            font_families = re.findall(r"font-family\s*:\s*([^;]+);", css)
            self.assertTrue(len(font_families) >= 1)
            for ff in font_families:
                self.assertIn(ff.strip(), {"var(--sans)", "var(--mono)", "inherit"})
            self.assertIn("body::before", css)
            self.assertIn("feTurbulence", css)
            self.assertNotIn("hand-rule", html)
            self.assertNotIn("home-eyebrow", html)
            self.assertNotIn("home-section-kicker", html)
            self.assertNotIn("ev-checked", html)
            self.assertIn('<span class="panel-title">Catálogo de leis</span>', html)
            self.assertNotIn("Catálogo completo de leis", html)

            # Automatic light/dark theme tokens via prefers-color-scheme (no manual switcher)
            self.assertRegex(css, r":root\s*\{\s*color-scheme:\s*light;")
            self.assertRegex(
                css,
                r"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{\s*:root\s*\{\s*color-scheme:\s*dark;",
            )
            self.assertNotIn("theme-init", html)
            self.assertNotIn("theme-toggle", html)
            self.assertNotIn("data-theme", html)
            self.assertNotIn("mcr-theme", html)

            # Floating pill nav replaces sidebar and stays a single-row pill on mobile
            self.assertIn('class="nav-wrap"', html)
            self.assertIn('class="nav-pill"', html)
            self.assertNotIn("nav-brand", html)
            self.assertNotIn('class="sidebar"', html)
            self.assertNotIn('id="audit-nav-cats"', html)
            self.assertNotIn('id="audit-nav-tipos"', html)
            self.assertNotIn('id="nav-cats"', html)
            self.assertNotIn('id="nav-tipos"', html)

            mobile_nav_css = _extract_css_block(css, r"@media\s*\(max-width:\s*640px\)")
            self.assertIsNotNone(mobile_nav_css)
            self.assertRegex(mobile_nav_css, r"\.nav-pill\s*\{[^}]*border-radius:\s*var\(--radius-panel\);")
            self.assertRegex(mobile_nav_css, r"\.nav-pill\s*\{[^}]*padding:\s*5px;")
            self.assertRegex(mobile_nav_css, r"\.nav-links\s*\{[^}]*flex-wrap:\s*wrap;")
            self.assertRegex(mobile_nav_css, r"\.nav-link\s*\{[^}]*flex:\s*1 1 calc\(50% - 4px\);")
            self.assertRegex(mobile_nav_css, r"\.nav-link\s*\{[^}]*min-height:\s*44px;")
            self.assertRegex(mobile_nav_css, r"\.nav-link:focus-visible\s*\{[^}]*outline-offset:\s*-2px;")
            self.assertNotRegex(css, r"\.nav-link\.active\s*\{[^}]*text-decoration:\s*underline;")
            self.assertNotRegex(css, r"\.home-hero\s+h1\s*\{[^}]*max-width:")
            self.assertNotRegex(css, r"\.home-lead\s*\{[^}]*max-width:")
            self.assertIn('<table class="findings-table">', html)
            self.assertIn('<tbody id="tbody"></tbody>', html)
            self.assertRegex(
                css,
                r"table\s*\{[^}]*table-layout:\s*fixed;",
            )
            self.assertRegex(css, r"\.finding-id\s*\{[^}]*font-family:\s*var\(--mono\);")
            self.assertRegex(css, r"\.finding-summary\s*\{[^}]*display:\s*block;")
            self.assertRegex(css, r"\.modal-layout\.has-sidebar\s*\{[^}]*grid-template-columns:")
            self.assertIn('<tr class="law-row" data-open-id=', site["app_js"])

            # Editorial landing hero: unboxed, fluid headline, 44px CTAs, card-backed Home stats
            home_hero_css = re.search(r"\.home-hero\s*\{([^}]*)\}", css)
            self.assertIsNotNone(home_hero_css)
            self.assertNotIn("background:", home_hero_css.group(1))
            self.assertNotIn("border:", home_hero_css.group(1))
            self.assertNotIn("border-radius:", home_hero_css.group(1))
            self.assertRegex(css, r"\.home-hero\s+h1\s*\{[^}]*font-size:\s*clamp\(")
            self.assertRegex(css, r"\.btn-primary,\s*\.btn-secondary\s*\{[^}]*min-height:\s*44px;")
            self.assertIn('id="home-stats"', html)
            home_stats_css = re.search(r"#home-stats\s*\{([^}]*)\}", css)
            self.assertIsNotNone(home_stats_css)
            self.assertNotIn("border-top:", home_stats_css.group(1))
            self.assertNotIn("border-bottom:", home_stats_css.group(1))
            self.assertNotIn("#home-stats .stat + .stat", css)
            def _iter_css_rules(sheet: str) -> list[tuple[str, str]]:
                cleaned = re.sub(r"/\*.*?\*/", "", sheet, flags=re.S)
                rules: list[tuple[str, str]] = []
                idx = 0
                n = len(cleaned)
                while idx < n:
                    brace = cleaned.find("{", idx)
                    if brace == -1:
                        break
                    prelude = cleaned[idx:brace].strip()
                    depth = 1
                    pos = brace + 1
                    while pos < n and depth > 0:
                        if cleaned[pos] == "{":
                            depth += 1
                        elif cleaned[pos] == "}":
                            depth -= 1
                        pos += 1
                    body = cleaned[brace + 1 : pos - 1]
                    idx = pos
                    if prelude.startswith("@media") or prelude.startswith("@supports"):
                        rules.extend(_iter_css_rules(body))
                    elif not prelude.startswith("@"):
                        rules.append((prelude, body))
                return rules

            css_rules = _iter_css_rules(css)

            def _selector_decls(target: str) -> str:
                return "\n".join(
                    body
                    for sel_list, body in css_rules
                    if target in [s.strip() for s in sel_list.split(",")]
                )

            for surface_sel in (".stat", "#home-legislature-panel", ".home-editorial", ".home-method-item"):
                surface_body = _selector_decls(surface_sel)
                self.assertIn("background: var(--surface);", surface_body, surface_sel)
                self.assertIn("border: 1px solid var(--border);", surface_body, surface_sel)
                self.assertIn("border-radius: var(--radius-panel);", surface_body, surface_sel)
            self.assertIsNone(re.search(r"#home-stats\s+\.stat\s*\{", css))
            home_leg_head_css = re.search(r"#home-legislature-panel\s+\.panel-head\s*\{([^}]*)\}", css)
            self.assertIsNotNone(home_leg_head_css)
            self.assertIn("border-bottom: none;", home_leg_head_css.group(1))
            home_leg_body_css = re.search(r"#home-legislature-panel\s+\.panel-body\s*\{([^}]*)\}", css)
            self.assertIsNotNone(home_leg_body_css)
            self.assertIn("padding: 0;", home_leg_body_css.group(1))
            home_leg_foot_css = re.search(r"#home-legislature-panel\s+\.legislature-foot\s*\{([^}]*)\}", css)
            self.assertIsNotNone(home_leg_foot_css)
            self.assertIn("border-top: none;", home_leg_foot_css.group(1))
            for sel in (r"\.home-story", r"\.home-disclaimer", r"\.home-explanations"):
                block = re.search(rf"{sel}\s*\{{([^}}]*)\}}", css)
                self.assertIsNotNone(block)
                self.assertNotIn("border-top:", block.group(1))
            self.assertNotIn('id="stats"', html)

            # Framed Home legislature panel, story panel, and method cards; closed-by-default 1-column glossary in footer
            html_norm = _normalize_html_ws(html)
            self.assertIn('<section class="home-legislature" id="home-legislature-panel"', html_norm)
            self.assertIn('<section class="home-explanations" id="home-explanations"', html_norm)
            self.assertNotIn('<section class="home-grid">', html)
            self.assertIn('<details class="glossary-disclosure">', html)
            self.assertNotIn('id="home-glossary-disclosure"', html)
            glossary_disclosure_css = re.search(r"\.glossary-disclosure\s*\{([^}]*)\}", css)
            self.assertIsNotNone(glossary_disclosure_css)
            self.assertIn("flex: 0 0 100%;", glossary_disclosure_css.group(1))
            self.assertIn("min-width: 0;", glossary_disclosure_css.group(1))
            self.assertNotIn("margin-top:", glossary_disclosure_css.group(1))
            self.assertNotIn("border-top:", glossary_disclosure_css.group(1))
            self.assertIn("border-bottom: 1px solid var(--border);", glossary_disclosure_css.group(1))
            glossary_css = re.search(r"\.glossary\s*\{([^}]*)\}", css)
            glossary_list_css = re.search(r"\.glossary-list\s*\{([^}]*)\}", css)
            self.assertIsNotNone(glossary_css)
            self.assertIsNotNone(glossary_list_css)
            self.assertNotIn("grid-template-columns", glossary_css.group(1))
            self.assertNotIn("grid-template-columns", glossary_list_css.group(1))
            self.assertIn("flex-direction: column;", glossary_list_css.group(1))
            self.assertIn("Nenhuma categoria registrada na auditoria atual.", site["app_js"])

            # Home sections use full .page-shell width without internal width caps
            self.assertRegex(css, r"\.page-shell\s*\{[^}]*max-width:\s*1240px;")
            home_editorial_css = re.search(r"\.home-editorial\s*\{([^}]*)\}", css)
            home_method_css = re.search(r"\.home-method\s*\{([^}]*)\}", css)
            self.assertIsNotNone(home_editorial_css)
            self.assertIsNotNone(home_method_css)
            self.assertRegex(
                home_editorial_css.group(1),
                r"grid-template-columns:\s*repeat\(3,\s*minmax\(0,\s*1fr\)\);",
            )
            self.assertRegex(
                home_method_css.group(1),
                r"grid-template-columns:\s*repeat\(2,\s*minmax\(0,\s*1fr\)\);",
            )
            stack_760_match = re.search(r"@media\s*\(max-width:\s*760px\)\s*\{(.*?)\n\s*\}", css, re.S)
            self.assertIsNotNone(stack_760_match)
            self.assertRegex(
                stack_760_match.group(1),
                r"\.home-editorial,\s*\.home-method\s*\{[^}]*grid-template-columns:\s*minmax\(0,\s*1fr\);",
            )

            home_selector_re = re.compile(
                r"(?:#view-home\b|[.#]home-[a-zA-Z0-9_-]*|[.#]glossary[a-zA-Z0-9_-]*|"
                r"\.(?:content|stats|panel-head|panel-body|evidence-note|legislature-[a-zA-Z0-9_-]*)\b)"
            )
            excluded_selector_re = re.compile(
                r"(?:\.page-shell\b|\.legislature-bar-fill\b|\.cat-bar-fill\b|\.bar-fill\b|\.home-pipeline-svg-mobile\b)"
            )
            ch_ex_re = re.compile(r"(?:^|[^a-zA-Z_-])\d+(?:\.\d+)?(?:ch|ex)\b", re.I)

            for selector_list, body in css_rules:
                selectors = [s.strip() for s in selector_list.split(",") if s.strip()]
                matched = [
                    s for s in selectors if home_selector_re.search(s) and not excluded_selector_re.search(s)
                ]
                if not matched:
                    continue
                for decl in body.split(";"):
                    if ":" not in decl:
                        continue
                    prop, val = decl.split(":", 1)
                    prop_name = prop.strip().lower()
                    val_clean = re.sub(r"\s*!important\s*$", "", val.strip(), flags=re.I).lower()
                    if prop_name in {"max-width", "max-inline-size"}:
                        self.assertIn(
                            val_clean,
                            {"none", "100%"},
                            f"Unexpected {prop_name}: {val.strip()} in {matched}",
                        )
                    elif prop_name in {"width", "inline-size", "grid-template-columns"}:
                        self.assertIsNone(
                            ch_ex_re.search(val_clean),
                            f"Unexpected ch/ex cap in {prop_name}: {val.strip()} for {matched}",
                        )

            # Consistent dropdown toolbars above tables in both Achados and Catálogo
            for el_id in ("audit-cat", "audit-sev", "audit-leg", "audit-tipo", "audit-ano", "q", "law-tema", "law-tipo", "law-ano", "law-status", "law-q"):
                self.assertIn(f'id="{el_id}"', html)
            self.assertLess(html.index('id="audit-cat"'), html.index('id="tbody"'))
            self.assertLess(html.index('id="audit-sev"'), html.index('id="tbody"'))
            self.assertLess(html.index('id="law-tema"'), html.index('id="law-tbody"'))

            # Combined year chart preserves hatch pattern and secondary token for colorblind safety
            self.assertIn('id="laws-hatch"', site["app_js"])
            self.assertIn("var(--chart-secondary)", site["app_js"])

            # Pipeline SVG classes use existing theme tokens and container-query responsive switching
            container_match = re.search(
                r"@container\s+home-pipeline\s*\(min-width:\s*700px\)\s*\{((?:[^{}]|\{[^}]*\})*)\}",
                css,
                re.S,
            )
            self.assertIsNotNone(container_match)
            container_body = container_match.group(1)
            self.assertRegex(
                container_body,
                r"\.home-pipeline-svg-desktop\s*\{[^}]*display:\s*block",
            )
            self.assertRegex(
                container_body,
                r"\.home-pipeline-svg-mobile\s*\{[^}]*display:\s*none",
            )
            self.assertNotIn(".pl-bypass-label", css)
            self.assertNotIn(".pl-bg", css)
            self.assertNotIn(".pl-frame", css)
            for pl_selector, expected_vars in (
                (r"\.pl-divider", ("var(--border)",)),
                (r"\.pl-kicker", ("var(--text-muted)",)),
                (r"\.pl-headline", ("var(--text)",)),
                (r"\.pl-legend-text", ("var(--text-secondary)",)),
                (r"\.pl-card", ("var(--surface)", "var(--border-strong)")),
                (r"\.pl-card-kernel", ("var(--accent-soft)", "var(--accent)")),
                (r"\.pl-card-meta", ("var(--surface-subtle)",)),
                (r"\.pl-chip", ("var(--accent-soft)",)),
                (r"\.pl-chip-num", ("var(--accent)",)),
                (r"\.pl-tag", ("var(--text-muted)",)),
                (r"\.pl-tag-kernel", ("var(--accent)",)),
                (r"\.pl-kernel-rule", ("var(--accent)",)),
                (r"\.pl-title", ("var(--text)",)),
                (r"\.pl-detail", ("var(--text-secondary)",)),
                (r"\.pl-meta-title", ("var(--text)",)),
                (r"\.pl-meta-detail", ("var(--text-secondary)",)),
                (r"\.pl-edge", ("var(--accent)",)),
                (r"\.pl-arrow", ("var(--accent)",)),
            ):
                pl_match = re.search(rf"{pl_selector}\s*\{{([^}}]*)\}}", css)
                self.assertIsNotNone(pl_match, f"Missing CSS rule for {pl_selector}")
                for expected_var in expected_vars:
                    self.assertIn(expected_var, pl_match.group(1))
                self.assertNotRegex(pl_match.group(1), r"#[0-9a-fA-F]{3,8}")
            bypass_match = re.search(r"\.pl-edge-bypass\s*\{([^}]*)\}", css)
            self.assertIsNotNone(bypass_match)
            self.assertIn("stroke-dasharray", bypass_match.group(1))

    def _assert_pipeline_svg_graph(self, root_el: ET.Element, *, layout: str) -> set[str]:
        svg_ns = {"svg": "http://www.w3.org/2000/svg"}
        expected_stages = [
            ("01", "sapl", "SAPL", "API / catálogo"),
            ("02", "pdf", "PDF", "Arquivo oficial"),
            ("03", "texto", "Texto", "UTF-8 / OCR"),
            ("04", "parser", "Parser", "Artigos / refs."),
            ("05", "regras", "Regras", "Trechos + hash"),
            ("06", "lean", "Lean 4", "Kernel"),
            ("07", "painel", "Painel", "Site estático"),
        ]
        if layout == "desktop":
            expected_figure = "pipeline-infographic"
            expected_dims = ("960", "356", "0 0 960 356")
            expected_aria = ["pipeline-desktop-title", "pipeline-desktop-desc"]
            expected_marker = "pl-desktop-arrow"
            expected_solid = [
                ("sapl", "pdf", "M232 132 H258"),
                ("pdf", "texto", "M466 132 H492"),
                ("texto", "parser", "M700 132 H726"),
                ("parser", "regras", "M832 178 V214"),
                ("regras", "lean", "M730 264 H704"),
                ("lean", "painel", "M496 264 H470"),
            ]
            expected_dashed = [
                ("sapl", "metadados", "M130 178 V214"),
                ("metadados", "regras", "M130 310 V332 H832 V314"),
            ]
        elif layout == "mobile":
            expected_figure = "pipeline-infographic-mobile"
            expected_dims = ("360", "742", "0 0 360 742")
            expected_aria = ["pipeline-mobile-title", "pipeline-mobile-desc"]
            expected_marker = "pl-mobile-arrow"
            expected_solid = [
                ("sapl", "pdf", "M244 146 V164"),
                ("pdf", "texto", "M244 240 V258"),
                ("texto", "parser", "M244 334 V352"),
                ("parser", "regras", "M244 428 V446"),
                ("regras", "lean", "M244 522 V540"),
                ("lean", "painel", "M244 616 V634"),
            ]
            expected_dashed = [
                ("sapl", "metadados", "M144 110 H70 V282"),
                ("metadados", "regras", "M70 354 V486 H140"),
            ]
        else:
            self.fail(f"Unknown pipeline layout: {layout}")

        self.assertEqual(root_el.attrib.get("role"), "img")
        self.assertEqual(root_el.attrib.get("data-figure"), expected_figure)
        self.assertEqual(
            (
                root_el.attrib.get("width"),
                root_el.attrib.get("height"),
                root_el.attrib.get("viewBox"),
            ),
            expected_dims,
        )

        all_ids = [el.attrib["id"] for el in root_el.iter() if "id" in el.attrib]
        self.assertEqual(len(all_ids), len(set(all_ids)))
        local_ids = set(all_ids)
        labelled_by = (root_el.attrib.get("aria-labelledby") or "").split()
        self.assertEqual(labelled_by, expected_aria)
        for ref_id in labelled_by:
            self.assertIn(ref_id, local_ids)

        title_el = root_el.find("svg:title", svg_ns)
        desc_el = root_el.find("svg:desc", svg_ns)
        self.assertIsNotNone(title_el)
        self.assertIsNotNone(desc_el)
        self.assertEqual(
            (title_el.text or "").strip(),
            "Pipeline em sete etapas do SAPL ao painel público",
        )
        desc_text = (desc_el.text or "").strip()
        self.assertTrue(
            desc_text.startswith(
                "Fluxo em sete etapas: SAPL, PDF, Texto, Parser, Regras, Lean 4 e Painel. Os metadados do SAPL seguem por um caminho tracejado até Regras, sem passar pelo PDF."
            )
        )
        self.assertIn(
            "Nas execuções verificadas, o kernel do Lean 4 (decide +kernel) checa proposições em todas as categorias, decodificando o trecho citado quando aplicável e checando a regra sobre valores extraídos pelo analisador nos demais casos, sem certificar a fidelidade do PDF, do OCR ou dos metadados do SAPL.",
            desc_text,
        )
        self.assertNotIn("sem lean", desc_text.lower())
        self.assertNotIn(
            "Estamos trabalhando para provar todos os achados no Lean",
            desc_text,
        )
        self.assertNotIn("26 categorias", desc_text)

        marker_ids = [
            el.attrib["id"]
            for el in root_el.findall(".//svg:marker", svg_ns)
            if "id" in el.attrib
        ]
        self.assertEqual(marker_ids, [expected_marker])
        for path_el in root_el.findall(".//svg:path[@marker-end]", svg_ns):
            self.assertEqual(path_el.attrib["marker-end"], f"url(#{expected_marker})")

        self.assertEqual(
            root_el.findall(".//svg:text[@class='pl-bypass-label']", svg_ns),
            [],
        )
        self.assertEqual(
            root_el.findall(".//svg:rect[@class='pl-bg']", svg_ns),
            [],
        )
        self.assertEqual(
            root_el.findall(".//svg:rect[@class='pl-frame']", svg_ns),
            [],
        )
        self.assertEqual(
            len(root_el.findall(".//svg:line[@class='pl-divider']", svg_ns)),
            1,
        )
        kickers = [
            "".join(el.itertext()).strip()
            for el in root_el.findall(".//svg:text[@class='pl-kicker']", svg_ns)
        ]
        self.assertEqual(kickers, ["FLUXO DE AUDITORIA"])

        stage_rects = root_el.findall(
            ".//svg:g[@data-layer='nodes']/svg:rect[@data-stage]", svg_ns
        )
        self.assertEqual(
            [r.attrib["data-stage"] for r in stage_rects],
            [key for _, key, _, _ in expected_stages],
        )
        kernel_rects = [
            r.attrib["data-stage"]
            for r in stage_rects
            if "pl-card-kernel" in (r.attrib.get("class") or "").split()
        ]
        self.assertEqual(kernel_rects, ["lean"])

        stage_groups = root_el.findall(
            ".//svg:g[@data-layer='labels']/svg:g[@data-stage]", svg_ns
        )
        actual_stages = []
        for group in stage_groups:
            num_el = group.find("svg:text[@class='pl-chip-num']", svg_ns)
            title_node = group.find("svg:text[@class='pl-title']", svg_ns)
            detail_node = group.find("svg:text[@class='pl-detail']", svg_ns)
            self.assertIsNotNone(num_el)
            self.assertIsNotNone(title_node)
            self.assertIsNotNone(detail_node)
            actual_stages.append(
                (
                    "".join(num_el.itertext()).strip(),
                    group.attrib["data-stage"],
                    "".join(title_node.itertext()).strip(),
                    "".join(detail_node.itertext()).strip(),
                )
            )
        self.assertEqual(actual_stages, expected_stages)

        meta_rects = root_el.findall(
            ".//svg:g[@data-layer='nodes']/svg:rect[@data-node='metadados']", svg_ns
        )
        self.assertEqual(len(meta_rects), 1)
        self.assertEqual(meta_rects[0].attrib.get("class"), "pl-card pl-card-meta")
        meta_groups = root_el.findall(
            ".//svg:g[@data-layer='labels']/svg:g[@data-node='metadados']", svg_ns
        )
        self.assertEqual(len(meta_groups), 1)
        self.assertIsNone(meta_groups[0].find("svg:text[@class='pl-chip-num']", svg_ns))
        meta_title = meta_groups[0].find("svg:text[@class='pl-meta-title']", svg_ns)
        meta_detail = meta_groups[0].find("svg:text[@class='pl-meta-detail']", svg_ns)
        self.assertIsNotNone(meta_title)
        self.assertIsNotNone(meta_detail)
        self.assertEqual("".join(meta_title.itertext()).strip(), "Metadados")
        self.assertEqual("".join(meta_detail.itertext()).strip(), "JSON / catálogo")

        connector_paths = root_el.findall(
            ".//svg:g[@data-layer='connectors']/svg:path", svg_ns
        )
        solid_edges = [
            (p.attrib.get("data-from"), p.attrib.get("data-to"), p.attrib.get("d"))
            for p in connector_paths
            if p.attrib.get("class") == "pl-edge"
        ]
        dashed_edges = [
            (p.attrib.get("data-from"), p.attrib.get("data-to"), p.attrib.get("d"))
            for p in connector_paths
            if p.attrib.get("class") == "pl-edge pl-edge-bypass"
        ]
        self.assertEqual(solid_edges, expected_solid)
        self.assertEqual(dashed_edges, expected_dashed)
        return local_ids

    def test_readme_pipeline_assets(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        svg_path = repo_root / "docs" / "pipeline-infographic.svg"
        png_path = repo_root / "docs" / "pipeline-infographic.png"
        dark_png_path = repo_root / "docs" / "pipeline-infographic-dark.png"
        readme_path = repo_root / "README.md"

        self.assertTrue(svg_path.is_file(), f"Missing {svg_path}")
        self.assertTrue(png_path.is_file(), f"Missing {png_path}")
        self.assertTrue(dark_png_path.is_file(), f"Missing {dark_png_path}")

        svg_ns = {"svg": "http://www.w3.org/2000/svg"}
        svg_text = svg_path.read_text(encoding="utf-8")
        self.assertNotIn("sem lean", svg_text.lower())
        svg_root = ET.fromstring(svg_text)
        style_el = svg_root.find("svg:style", svg_ns)
        self.assertIsNotNone(style_el)
        style_text = style_el.text or ""
        self.assertNotIn(".pl-bg", style_text)
        self.assertNotIn(".pl-frame", style_text)
        self.assertIn("@media (prefers-color-scheme: dark)", style_text)
        self.assertIn("#191815", style_text)
        self.assertIn("#F0AF95", style_text)
        self._assert_pipeline_svg_graph(svg_root, layout="desktop")

        from scripts.gen_site import _load_pipeline_desktop_svg, _render_pipeline_mobile_svg

        desktop_svg_raw = _load_pipeline_desktop_svg()
        mobile_svg_raw = _render_pipeline_mobile_svg()
        self.assertNotIn("sem lean", desktop_svg_raw.lower())
        self.assertNotIn("sem lean", mobile_svg_raw.lower())
        self.assertNotIn("<style", desktop_svg_raw)
        self.assertNotIn("<style", mobile_svg_raw)
        desktop_svg = ET.fromstring(desktop_svg_raw)
        mobile_svg = ET.fromstring(mobile_svg_raw)
        desktop_ids = self._assert_pipeline_svg_graph(desktop_svg, layout="desktop")
        mobile_ids = self._assert_pipeline_svg_graph(mobile_svg, layout="mobile")
        self.assertTrue(desktop_ids.isdisjoint(mobile_ids))

        for asset_path in (png_path, dark_png_path):
            png_bytes = asset_path.read_bytes()
            self.assertEqual(png_bytes[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(png_bytes[12:16], b"IHDR")
            width, height = struct.unpack(">II", png_bytes[16:24])
            self.assertEqual((width, height), (1920, 712))
            self.assertEqual(png_bytes[25], 6, f"{asset_path.name} must be RGBA (color type 6)")

        readme = readme_path.read_text(encoding="utf-8")
        picture_match = re.search(r"<picture>(.*?)</picture>", readme, re.S)
        self.assertIsNotNone(picture_match)
        picture_html = picture_match.group(1)
        self.assertIn(
            'media="(prefers-color-scheme: dark)" srcset="docs/pipeline-infographic-dark.png"',
            picture_html,
        )
        self.assertIn(
            'media="(prefers-color-scheme: light)" srcset="docs/pipeline-infographic.png"',
            picture_html,
        )
        img_match = re.search(
            r'<img\s+alt="([^"]+)"\s+src="(docs/pipeline-infographic\.png)"\s*/?>',
            picture_html,
        )
        self.assertIsNotNone(img_match)
        alt_text = img_match.group(1).strip()
        self.assertGreaterEqual(len(alt_text), 30)
        self.assertIn("Seven stages from SAPL", alt_text)
        self.assertIn("SAPL metadata takes a dashed path directly to the rules", alt_text)
        self.assertIn("Lean 4 kernel checks span all categories on verified runs", alt_text)
        self.assertNotIn("no-lean", alt_text.lower())
        pipeline_section_match = re.search(
            r"## From PDFs to auditable findings\n(.*?)\n## ",
            readme,
            re.S,
        )
        self.assertIsNotNone(pipeline_section_match)
        self.assertIn(
            "The dashed path takes SAPL catalog metadata directly to the rules without PDF text extraction.",
            pipeline_section_match.group(1),
        )
        self.assertNotIn("no-lean", pipeline_section_match.group(1).lower())
        self.assertNotIn("sem lean", pipeline_section_match.group(1).lower())
        self.assertNotIn("26 audit categories", readme)
        self.assertIn("decoding the quoted excerpt when applicable", readme)
        self.assertIn("checking the rule over analyzer-extracted values in the remaining cases", readme)
        self.assertIn("(docs/pipeline-infographic.svg)", readme)
        self.assertIn("(#source-evidence-and-proof-scope)", readme)
        self.assertIn("DataExtraidaConfere", readme)
        self.assertIn("decodificarDataExtenso", readme)
        self.assertIn("dataValida 31 11 1989 = false", readme)

    def test_home_pipeline_example_audit_link_clears_stale_search(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            achados = [
                {
                    "id": "MCR-00001",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certo",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                    "norma_origem": "LO 100/2020",
                    "url_origem": "https://sapl.marechalcandidorondon.pr.leg.br/norma/1001",
                    "norma_alvo": "LO 10/2010",
                    "url_alvo": "https://sapl.marechalcandidorondon.pr.leg.br/norma/10",
                    "detalhe": "Cita norma revogada",
                    "trecho": "Art. 1º Aplica-se a Lei 10/2010.",
                    "teorema": "thm_1",
                },
                {
                    "id": "MCR-01607",
                    "categoria": "data_impossivel",
                    "grau": "certo",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1989-11-30;2157",
                    "norma_origem": "LO 2157/1989",
                    "url_origem": "https://sapl.marechalcandidorondon.pr.leg.br/norma/12952",
                    "norma_alvo": "LO 2157/1989",
                    "url_alvo": "https://sapl.marechalcandidorondon.pr.leg.br/norma/12952",
                    "detalhe": "Data inexistente: 31/11/1989",
                    "trecho": "em 31 de novembro de 1989.",
                    "teorema": "data_imp_01607",
                    "evidencias": [
                        {
                            "papel": "data_citada",
                            "tipo_fonte": "texto_extraido",
                            "source_id": 12952,
                            "url": "https://sapl.marechalcandidorondon.pr.leg.br/norma/12952",
                            "snapshot": "txt/12952.txt",
                            "sha256": "ece34b8a1f07fc07c98a832c16310745df4607b73d51728624e18c6ff6f3a201",
                            "trecho_exato": "31 de novembro de 1989",
                            "inicio": 5651,
                            "fim": 5673,
                            "linha_inicio": 145,
                            "linha_fim": 145,
                        }
                    ],
                },
            ]
            resumo = {
                "normas_no_catalogo": 2,
                "normas_com_texto": 2,
                "normas_revogadas_detectadas": 1,
                "total_achados": 2,
                "revogadas": {},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")
            data_dir = root / "data" / "mcr"
            data_dir.mkdir(parents=True)
            catalog = [
                {
                    "source_id": 12952,
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1989-11-30;2157",
                    "tipo_sigla": "LO",
                    "numero": "2157",
                    "ano": 1989,
                    "data": "1989-11-30",
                    "ementa": "Lei Ordinária 2157/1989.",
                    "url_norma": "https://sapl.marechalcandidorondon.pr.leg.br/norma/12952",
                    "url_pdf": "https://sapl.marechalcandidorondon.pr.leg.br/norma/12952.pdf",
                }
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")

            no_cat_html = docs_dir / "no-cat.html"
            generate_site(res_dir, no_cat_html, data_dir=root / "missing-data")
            self.assertRegex(
                _normalize_html_ws(no_cat_html.read_text(encoding="utf-8")),
                r'<a id="home-pipeline-audit-link" href="\./achados\?categoria=data_impossivel&amp;tipo=LO&amp;ano=1989">\s*Ver achados na auditoria\s*</a>',
            )

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=data_dir)
            site = _load_generated_site(out_html)
            html = site["html"]

            link_match = re.search(
                r'<a id="home-pipeline-audit-link" href="([^"]+)">\s*Ver achados na auditoria\s*</a>',
                _normalize_html_ws(html),
            )
            self.assertIsNotNone(link_match)
            scoped_href = link_match.group(1)
            self.assertEqual(scoped_href, "./achados?lei=12952&amp;categoria=data_impossivel")
            scoped_url = html_unescape(scoped_href).removeprefix(".")

            data_js = site["data_js"]
            js_code = site["app_js"]

            harness = f"""
const assert = require("assert");
const vm = require("vm");

class FakeEl {{
  constructor(id, tag = "DIV") {{
    this.id = id;
    this.tagName = tag;
    this.style = {{}};
    this.dataset = {{}};
    this.attributes = new Map();
    this.listeners = new Map();
    this.children = [];
    this.value = "";
    this.textContent = "";
    this.innerHTML = "";
    this.hidden = false;
    this.open = false;
    this.classList = {{
      _set: new Set(),
      add(...xs) {{ xs.forEach(x => this._set.add(x)); }},
      remove(...xs) {{ xs.forEach(x => this._set.delete(x)); }},
      toggle(x, f) {{ if (f === undefined ? !this._set.has(x) : f) this._set.add(x); else this._set.delete(x); }},
      contains(x) {{ return this._set.has(x); }},
    }};
  }}
  addEventListener(type, fn) {{
    if (!this.listeners.has(type)) this.listeners.set(type, []);
    this.listeners.get(type).push(fn);
  }}
  dispatchEvent(type, ev = {{}}) {{
    const event = Object.assign({{ target: this, currentTarget: this, preventDefault() {{}} }}, ev);
    for (const fn of this.listeners.get(type) || []) fn(event);
  }}
  setAttribute(k, v) {{ this.attributes.set(k, String(v)); }}
  getAttribute(k) {{ return this.attributes.has(k) ? this.attributes.get(k) : null; }}
  removeAttribute(k) {{ this.attributes.delete(k); }}
  querySelector() {{ return null; }}
  querySelectorAll() {{ return []; }}
  appendChild(c) {{ this.children.push(c); return c; }}
  scrollIntoView() {{}}
  focus() {{}}
  close() {{ this.open = false; }}
  showModal() {{ this.open = true; }}
}}

const els = new Map();
function getEl(id, tag = "DIV") {{
  if (!els.has(id)) els.set(id, new FakeEl(id, tag));
  return els.get(id);
}}
for (const id of ["q", "law-q"]) getEl(id, "INPUT");
getEl("site-assets", "SCRIPT").textContent = {json.dumps(site["asset_urls_raw"])};
for (const id of ["audit-cat", "audit-sev", "audit-tipo", "audit-ano", "law-tema", "law-tipo", "law-ano", "law-status", "law-sort"]) getEl(id, "SELECT");
for (const id of ["law-modal"]) getEl(id, "DIALOG");

const winListeners = new Map();
const docListeners = new Map();
const loc = {{ pathname: "/achados", search: "", hash: "" }};
function setLoc(u) {{
  const s = String(u || "/");
  const hIdx = s.indexOf("#");
  const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
  loc.hash = hIdx === -1 ? "" : s.slice(hIdx);
  const qIdx = beforeHash.indexOf("?");
  loc.pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
  loc.search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
}}
const sandbox = {{
  console,
  URLSearchParams,
  Map,
  Set,
  Number,
  String,
  Array,
  Object,
  Math,
  Date,
  RegExp,
  JSON,
  Promise,
  setTimeout,
  clearTimeout,
  requestAnimationFrame: fn => fn(0),
  location: loc,
  history: {{
    replaceState(_s, _t, u) {{ setLoc(u); }},
    pushState(_s, _t, u) {{ setLoc(u); }},
  }},
  window: {{
    addEventListener(type, fn) {{
      if (!winListeners.has(type)) winListeners.set(type, []);
      winListeners.get(type).push(fn);
    }},
    dispatchEvent(type) {{
      for (const fn of winListeners.get(type) || []) fn({{}});
    }},
    matchMedia: () => ({{ matches: false, addEventListener() {{}} }}),
    scrollTo() {{}},
    innerWidth: 1200,
  }},
  document: {{
    getElementById(id) {{ return getEl(id); }},
    querySelector() {{ return null; }},
    querySelectorAll() {{ return []; }},
    createElement(tag) {{ return new FakeEl("", tag.toUpperCase()); }},
    addEventListener(type, fn) {{
      if (!docListeners.has(type)) docListeners.set(type, []);
      docListeners.get(type).push(fn);
    }},
    activeElement: null,
  }},
}};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext({json.dumps(data_js)}, sandbox);
vm.runInContext({json.dumps(js_code)}, sandbox);

// 1. Enter a nonmatching search in Audit -> 0 findings
const qEl = getEl("q");
qEl.value = "termo-sem-correspondencia-xyz";
qEl.dispatchEvent("input", {{ target: qEl }});
assert.equal(getEl("match-count").textContent, "0 / 2");
assert.doesNotMatch(getEl("tbody").innerHTML, /31\\/11\\/1989/);

// 2. Return to Home
setLoc("/");
sandbox.window.dispatchEvent("popstate");
assert.equal(getEl("view-home").style.display, "");
assert.equal(getEl("view-findings").style.display, "none");

// 3. Follow the pipeline example's scoped Findings link
setLoc({json.dumps(scoped_url)});
sandbox.window.dispatchEvent("popstate");
assert.equal(getEl("view-findings").style.display, "");
assert.equal(getEl("view-audit").style.display, "none");
assert.equal(qEl.value, "");
assert.equal(getEl("match-count").textContent, "1 / 2");
assert.match(getEl("tbody").innerHTML, /Data inexistente: 31\\/11\\/1989/);
assert.match(getEl("tbody").innerHTML, /LO 2157\\/1989/);
assert.doesNotMatch(getEl("tbody").innerHTML, /MCR-99999/);
"""
            harness_path = root / "harness.js"
            harness_path.write_text(harness, encoding="utf-8")
            res = subprocess.run(
                [node, str(harness_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, f"Node harness failed:\n{res.stderr}\n{res.stdout}")

    def test_auditoria_dropdown_filters_theme_skeleton_and_countup(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            achados = []
            for idx in range(1, 106):
                cat = "remissao_norma_revogada" if idx <= 102 else "lacuna_numeracao"
                tipo = "LO" if idx % 2 == 1 else "LC"
                ano = 2020 if idx <= 103 else 2021
                achados.append(
                    {
                        "id": f"MCR-{idx:05d}",
                        "categoria": cat,
                        "grau": "certo",
                        "urn_origem": f"urn:lex:br;parana;marechal.candido.rondon:municipal:lei:{ano}-01-10;{idx}",
                        "norma_origem": f"{tipo} {idx}/{ano}",
                        "url_origem": f"https://example.org/norma/{idx}",
                        "norma_alvo": "LO 10/2010",
                        "url_alvo": "https://example.org/norma/10",
                        "detalhe": f"Detalhe {idx}",
                        "trecho": f"Art. {idx}º texto.",
                        "teorema": f"thm_{idx}",
                    }
                )
            resumo = {
                "normas_no_catalogo": 120,
                "normas_com_texto": 115,
                "normas_revogadas_detectadas": 12,
                "total_achados": len(achados),
                "normas_por_ano": {"2020": 80, "2021": 40},
                "revogadas": {},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=root / "missing-data")
            site = _load_generated_site(out_html)

            harness = root / "test_redesign_behavior.mjs"
            harness.write_text(
                f"""
import assert from "node:assert/strict";
import vm from "node:vm";

const basePayload = {json.dumps(site["payload"])};
basePayload.catalog_count = 2;
basePayload.rows[0].origin_law_id = 1001;
const fakeAssets = {{
  laws: "./laws.json?v=00000000",
  search: Object.fromEntries(Array.from({{ length: 64 }}, (_, i) => [i.toString(16).padStart(2, "0"), `./search/${{i.toString(16).padStart(2, "0")}}.json?v=00000000`])),
  txt: {{}},
}};

function runApp(opts = {{}}) {{
  const payloadObj = structuredClone(opts.payload || basePayload);
  const elements = new Map();
  const reducedMotion = !!opts.reducedMotion;
  const rafQueue = [];
  const ioInstances = [];

  function parseCountEls(html) {{
    const found = [];
    const re = /data-count-target="(\\d+)"/g;
    let m;
    while ((m = re.exec(html)) !== null) {{
      const el = {{
        dataset: {{ countTarget: m[1] }},
        textContent: "",
      }};
      found.push(el);
    }}
    return found;
  }}

  function parseClearBtns(html) {{
    const found = [];
    const re = /data-clear="([^"]+)"/g;
    let m;
    while ((m = re.exec(html)) !== null) {{
      const btnListeners = new Map();
      const btn = {{
        dataset: {{ clear: m[1] }},
        addEventListener(type, fn) {{
          if (!btnListeners.has(type)) btnListeners.set(type, []);
          btnListeners.get(type).push(fn);
        }},
        dispatchEvent(type, ev = {{}}) {{
          for (const fn of btnListeners.get(type) || []) fn(ev);
        }},
      }};
      found.push(btn);
    }}
    return found;
  }}

  function makeEl(id) {{
    const listeners = new Map();
    const classes = new Set();
    const attrs = new Map();
    let _innerHTML = "";
    let _countEls = [];
    let _clearBtns = [];
    const el = {{
      id,
      style: {{ display: "", left: "", top: "" }},
      hidden: id === "year-tooltip",
      value: "",
      textContent: "",
      offsetWidth: 100,
      get innerHTML() {{ return _innerHTML; }},
      set innerHTML(v) {{
        _innerHTML = String(v);
        if (id === "home-stats" || id === "stats") _countEls = parseCountEls(_innerHTML);
        if (id === "active-filters") _clearBtns = parseClearBtns(_innerHTML);
      }},
      open: false,
      disabled: false,
      placeholder: "",
      parentElement: {{ clientWidth: 640, clientHeight: 240 }},
      classList: {{
        add(name) {{ classes.add(name); }},
        remove(name) {{ classes.delete(name); }},
        toggle(name, force) {{
          if (force === undefined) {{
            if (classes.has(name)) classes.delete(name);
            else classes.add(name);
          }} else if (force) {{
            classes.add(name);
          }} else {{
            classes.delete(name);
          }}
        }},
        contains(name) {{ return classes.has(name); }},
      }},
      addEventListener(type, fn) {{
        if (!listeners.has(type)) listeners.set(type, []);
        listeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        if (!ev.target) ev.target = el;
        if (!ev.currentTarget) ev.currentTarget = el;
        for (const fn of listeners.get(type) || []) fn(ev);
      }},
      querySelectorAll(sel) {{
        if (sel.includes("[data-count-target]")) return _countEls;
        if (sel.includes("[data-clear]")) return _clearBtns;
        return [];
      }},
      querySelector() {{ return null; }},
      contains(node) {{ return node === el; }},
      setAttribute(k, v) {{ attrs.set(k, String(v)); }},
      getAttribute(k) {{ return attrs.get(k) ?? null; }},
      removeAttribute(k) {{ attrs.delete(k); }},
      getBoundingClientRect() {{ return {{ width: 640, height: 240, left: 0, top: 0 }}; }},
      blur() {{}},
      focus() {{}},
      showModal() {{ el.open = true; }},
      close() {{ el.open = false; }},
    }};
    return el;
  }}

  function getEl(id) {{
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  }}

  getEl("site-assets").textContent = JSON.stringify(fakeAssets);

  const winListeners = new Map();
  const docListeners = new Map();
  const locationObj = {{ pathname: "/", search: "", hash: "" }};
  function setLoc(url) {{
    const s = String(url || "/");
    const hIdx = s.indexOf("#");
    const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
    locationObj.hash = hIdx === -1 ? "" : s.slice(hIdx);
    const qIdx = beforeHash.indexOf("?");
    locationObj.pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
    locationObj.search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
  }}
  if (opts.url) setLoc(opts.url);
  else if (opts.hash) locationObj.hash = opts.hash;
  const timers = [];

  let nowMs = 1000;
  const sandbox = {{
    console,
    URLSearchParams,
    performance: {{ now: () => nowMs }},
    setTimeout(fn, ms) {{
      const entry = {{ id: timers.length + 1, fn, ms, cleared: false }};
      timers.push(entry);
      return entry.id;
    }},
    clearTimeout(id) {{
      const entry = timers.find(t => t.id === id);
      if (entry) entry.cleared = true;
    }},
    requestAnimationFrame(fn) {{
      const id = rafQueue.length + 1;
      rafQueue.push({{ id, fn, cancelled: false }});
      return id;
    }},
    cancelAnimationFrame(id) {{
      const item = rafQueue.find(r => r.id === id);
      if (item) item.cancelled = true;
    }},
    IntersectionObserver: opts.noIO ? undefined : class FakeIO {{
      constructor(cb) {{
        this.cb = cb;
        this.observed = [];
        ioInstances.push(this);
      }}
      observe(el) {{ this.observed.push(el); }}
      unobserve() {{}}
      disconnect() {{ this.observed = []; }}
    }},
    location: locationObj,
    history: {{
      replaceState(_s, _t, url) {{ setLoc(url); }},
      pushState(_s, _t, url) {{ setLoc(url); }},
    }},
    document: {{
      activeElement: null,
      getElementById: getEl,
      addEventListener(type, fn) {{
        if (!docListeners.has(type)) docListeners.set(type, []);
        docListeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        for (const fn of docListeners.get(type) || []) fn(ev);
      }},
    }},
    window: {{
      innerWidth: 1200,
      innerHeight: 800,
      matchMedia(q) {{
        return {{
          matches: q.includes("prefers-reduced-motion") ? reducedMotion : false,
          addEventListener() {{}},
        }};
      }},
      addEventListener(type, fn) {{
        if (!winListeners.has(type)) winListeners.set(type, []);
        winListeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        for (const fn of winListeners.get(type) || []) fn(ev);
      }},
    }},
    fetch: opts.fetch || (async () => ({{ ok: false, status: 404, json: async () => ({{}}) }})),
  }};

  const ctx = vm.createContext(sandbox);
  vm.runInContext(`globalThis.MCR_SITE_DATA = JSON.parse(${{JSON.stringify(JSON.stringify(payloadObj))}});`, ctx);
  vm.runInContext({json.dumps(site["app_js"])}, ctx);
  return {{
    sandbox,
    ctx,
    getEl,
    timers,
    rafQueue,
    ioInstances,
    setNow(v) {{ nowMs = v; }},
    flushRaf(stepMs) {{
      nowMs += stepMs;
      const pending = rafQueue.splice(0, rafQueue.length);
      for (const item of pending) {{
        if (!item.cancelled) item.fn(nowMs);
      }}
    }},
    evalExpr(expr) {{ return vm.runInContext(expr, ctx); }},
  }};
}}

// 1. Count-up stats: IntersectionObserver + rAF count up from 0 and settle at exact fmt() value, with reduced-motion instant fallback
{{
  const app = runApp({{ hash: "#inicio", reducedMotion: false }});
  assert.ok(app.ioInstances.length >= 1);
  const io = app.ioInstances[app.ioInstances.length - 1];
  const targets = app.getEl("home-stats").querySelectorAll("[data-count-target]");
  assert.equal(targets.length, 4);
  io.cb(targets.map(target => ({{ isIntersecting: true, target }})));
  assert.equal(targets[0].textContent, "0");
  app.flushRaf(200);
  const midVal = Number(targets[0].textContent);
  assert.ok(midVal > 0 && midVal < 120, `expected intermediate count-up value, got ${{targets[0].textContent}}`);
  app.flushRaf(600);
  assert.equal(targets[0].textContent, "120");
  assert.equal(targets[1].textContent, "115");
  assert.equal(targets[2].textContent, "12");
  assert.equal(targets[3].textContent, "105");
}}
{{
  const app = runApp({{ hash: "#inicio", reducedMotion: true }});
  const targets = app.getEl("home-stats").querySelectorAll("[data-count-target]");
  assert.equal(targets.length, 4);
  assert.equal(targets[0].textContent, "120");
  assert.equal(targets[3].textContent, "105");
}}
// 3. Achados dropdown filters, pagination (25/page), chips, clear-all, deep links, and search isolation
{{
  const app = runApp({{ url: "/achados" }});
  const curUrl = () => app.sandbox.location.pathname + app.sandbox.location.search + app.sandbox.location.hash;
  const catSel = app.getEl("audit-cat");
  const tipoSel = app.getEl("audit-tipo");
  const anoSel = app.getEl("audit-ano");
  const renderedFindingIds = () =>
    Array.from(
      app.getEl("tbody").innerHTML.matchAll(/<span class="finding-id num"[^>]*>([^<]+)<\\/span>/g),
      m => m[1]
    );
  const allAuditIds = Array.from(app.evalExpr("filteredRows().map(r => r.id)"));
  assert.equal(new Set(allAuditIds).size, 105);
  assert.match(catSel.innerHTML, /remissao_norma_revogada/);
  assert.match(tipoSel.innerHTML, /LO/);
  assert.match(anoSel.innerHTML, /2020/);

  // Initial page 1 (105 rows -> 5 pages at 25/page)
  assert.equal(app.evalExpr("PAGE_SIZE"), 25);
  assert.equal(app.evalExpr("state.page"), 1);
  assert.deepEqual(renderedFindingIds(), allAuditIds.slice(0, 25));
  assert.equal(app.getEl("page-info").textContent, "Página 1 / 5");
  assert.equal(app.getEl("prev-btn").disabled, true);
  assert.equal(app.getEl("next-btn").disabled, false);
  assert.equal(curUrl(), "/achados");

  // Advance to page 2 (105 rows -> 5 pages at 25/page) without changing URL
  app.getEl("next-btn").dispatchEvent("click");
  assert.equal(app.evalExpr("state.page"), 2);
  assert.deepEqual(renderedFindingIds(), allAuditIds.slice(25, 50));
  assert.equal(app.getEl("page-info").textContent, "Página 2 / 5");
  assert.equal(app.getEl("prev-btn").disabled, false);
  assert.equal(app.getEl("next-btn").disabled, false);
  assert.equal(curUrl(), "/achados");

  // Previous button returns to page 1 without changing URL
  app.getEl("prev-btn").dispatchEvent("click");
  assert.equal(app.evalExpr("state.page"), 1);
  assert.deepEqual(renderedFindingIds(), allAuditIds.slice(0, 25));
  assert.equal(app.getEl("page-info").textContent, "Página 1 / 5");
  assert.equal(app.getEl("prev-btn").disabled, true);
  assert.equal(app.getEl("next-btn").disabled, false);
  assert.equal(curUrl(), "/achados");

  // Advance to last partial page (page 5 -> 5 rows)
  for (let p = 1; p < 5; p++) app.getEl("next-btn").dispatchEvent("click");
  assert.equal(app.evalExpr("state.page"), 5);
  assert.deepEqual(renderedFindingIds(), allAuditIds.slice(100, 105));
  assert.equal(app.getEl("page-info").textContent, "Página 5 / 5");
  assert.equal(app.getEl("prev-btn").disabled, false);
  assert.equal(app.getEl("next-btn").disabled, true);
  assert.equal(curUrl(), "/achados");

  // From page 2, applying a filter with >25 remaining matches (53 LO rows -> 3 pages) resets page to 1
  app.evalExpr("state.page = 2; renderTable();");
  assert.equal(app.evalExpr("state.page"), 2);
  tipoSel.value = "LO";
  tipoSel.dispatchEvent("change", {{ target: tipoSel }});
  assert.equal(app.evalExpr("state.page"), 1);
  assert.deepEqual(renderedFindingIds(), Array.from(app.evalExpr("filteredRows().slice(0, 25).map(r => r.id)")));
  assert.equal(app.getEl("page-info").textContent, "Página 1 / 3");
  assert.equal(app.getEl("prev-btn").disabled, true);
  assert.equal(app.getEl("next-btn").disabled, false);

  // Empty page renders 0 cards, Página 1 / 1, and disables both pager buttons
  app.getEl("q").value = "sem-correspondencia-xyz";
  app.getEl("q").dispatchEvent("input", {{ target: app.getEl("q") }});
  assert.deepEqual(renderedFindingIds(), []);
  assert.match(app.getEl("tbody").innerHTML, /Nenhum achado encontrado/);
  assert.equal(app.getEl("page-info").textContent, "Página 1 / 1");
  assert.equal(app.getEl("prev-btn").disabled, true);
  assert.equal(app.getEl("next-btn").disabled, true);

  // Reset filters and advance to page 2 before testing category filter reset
  app.getEl("clear-all").dispatchEvent("click");
  app.getEl("next-btn").dispatchEvent("click");
  assert.equal(app.evalExpr("state.page"), 2);

  // Changing dropdown resets page to 1 and filters rows
  catSel.value = "lacuna_numeracao";
  catSel.dispatchEvent("change", {{ target: catSel }});
  assert.equal(app.evalExpr("state.page"), 1);
  assert.equal(app.evalExpr("state.cat"), "lacuna_numeracao");
  assert.match(app.getEl("active-filters").innerHTML, /lacuna_numeracao|Lacuna/i);

  tipoSel.value = "LO";
  tipoSel.dispatchEvent("change", {{ target: tipoSel }});
  anoSel.value = "2021";
  anoSel.dispatchEvent("change", {{ target: anoSel }});
  assert.equal(app.evalExpr("state.tipo"), "LO");
  assert.equal(app.evalExpr("state.ano"), 2021);

  // Clear all resets dropdowns and search
  app.getEl("q").value = "Detalhe";
  app.getEl("q").dispatchEvent("input", {{ target: app.getEl("q") }});
  app.getEl("clear-all").dispatchEvent("click");
  assert.equal(app.evalExpr("state.cat"), "");
  assert.equal(app.evalExpr("state.tipo"), "");
  assert.equal(app.evalExpr("state.ano"), 0);
  assert.equal(app.evalExpr("state.q"), "");
  assert.equal(catSel.value, "");
  assert.equal(tipoSel.value, "");
  assert.equal(anoSel.value, "0");

  // Legacy #auditoria?... deep-link canonicalization to /achados?... & query parsing
  app.sandbox.location.hash = "#auditoria?categoria=lacuna_numeracao&tipo=LC&ano=2021";
  app.sandbox.window.dispatchEvent("hashchange");
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(app.evalExpr("state.cat"), "lacuna_numeracao");
  assert.equal(app.evalExpr("state.tipo"), "LC");
  assert.equal(app.evalExpr("state.ano"), 2021);
  assert.equal(curUrl(), "/achados?cat=lacuna_numeracao&tipo=LC&ano=2021");

  // Invalid query params canonicalize cleanly to /achados
  app.sandbox.location.hash = "#auditoria?categoria=nao_existe&ano=abc";
  app.sandbox.window.dispatchEvent("hashchange");
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(app.evalExpr("state.cat"), "");
  assert.equal(app.evalExpr("state.ano"), 0);
  assert.equal(curUrl(), "/achados");

  // Law-scoped deep link preserves ?lei= when changing Achados dropdowns and restores on reload
  app.sandbox.navigateRoute("/achados?lei=1001");
  assert.equal(app.evalExpr("state.lei"), 1001);
  catSel.value = "lacuna_numeracao";
  catSel.dispatchEvent("change", {{ target: catSel }});
  tipoSel.value = "LO";
  tipoSel.dispatchEvent("change", {{ target: tipoSel }});
  assert.equal(app.evalExpr("state.lei"), 1001);
  const scopedUrl = curUrl();
  assert.equal(scopedUrl, "/achados?lei=1001&cat=lacuna_numeracao&tipo=LO");

  const reloaded = runApp({{ url: scopedUrl }});
  const reloadedUrl = () => reloaded.sandbox.location.pathname + reloaded.sandbox.location.search + reloaded.sandbox.location.hash;
  assert.equal(reloaded.evalExpr("state.lei"), 1001);
  assert.equal(reloaded.evalExpr("state.cat"), "lacuna_numeracao");
  assert.equal(reloaded.evalExpr("state.tipo"), "LO");

  const leiClearBtn = reloaded.getEl("active-filters").querySelectorAll("button[data-clear]").find(
    b => b.dataset.clear === "lei"
  );
  assert.ok(leiClearBtn);
  leiClearBtn.dispatchEvent("click");
  assert.equal(reloaded.evalExpr("state.lei"), 0);
  assert.equal(reloadedUrl(), "/achados?cat=lacuna_numeracao&tipo=LO");
  reloaded.getEl("clear-all").dispatchEvent("click");
  assert.equal(reloadedUrl(), "/achados");

  // Isolation between Achados #q and Catálogo #law-q
  app.getEl("q").value = "audit-only";
  app.getEl("q").dispatchEvent("input", {{ target: app.getEl("q") }});
  app.getEl("law-q").value = "catalog-only";
  assert.equal(app.evalExpr("state.q"), "audit-only");
  assert.notEqual(app.evalExpr("catState.q"), "audit-only");
}}

// 4. Catálogo skeleton loading, error state, and full-text search race condition + failed shard retry
{{
  const pendingFetches = [];
  const fetchMock = url => new Promise((resolve, reject) => {{
    pendingFetches.push({{ url, resolve, reject }});
  }});
  const app = runApp({{ url: "/catalogo", fetch: fetchMock }});

  // Initial load shows 5-column skeleton and aria-busy="true"
  assert.equal(app.getEl("catalog-results").getAttribute("aria-busy"), "true");
  assert.match(app.getEl("law-tbody").innerHTML, /skeleton-row/);

  // Resolve laws.json
  assert.equal(pendingFetches[0].url, fakeAssets.laws.replace(/^\\./, ""));
  pendingFetches[0].resolve({{
    ok: true,
    json: async () => ([
      {{ id: 1, t: "LO", n: "100", y: 2020, d: "2020-01-10", e: "Alpha", c: "tributos", r: false, a: 1, h: true, u: "https://example.org/1" }},
      {{ id: 2, t: "LC", n: "200", y: 2021, d: "2021-02-10", e: "Beta", c: "obras", r: false, a: 0, h: true, u: "https://example.org/2" }},
    ]),
  }});
  await new Promise(r => setImmediate(r));
  assert.equal(app.getEl("catalog-results").getAttribute("aria-busy"), "false");
  assert.equal(app.getEl("cat-law-meta").textContent, "2 leis");
  assert.match(app.getEl("law-tbody").innerHTML, /Alpha/);

  // Trigger query 1 ("tributo"), fire its debounced timer so shard fetch starts
  const lawQ = app.getEl("law-q");
  lawQ.value = "tributo";
  lawQ.dispatchEvent("input", {{ target: lawQ }});
  const t1 = app.timers.find(t => !t.cleared);
  assert.ok(t1);
  t1.fn();
  assert.equal(pendingFetches.length, 2);
  const slowShard = pendingFetches[1];

  // Clear #law-q to blank before slowShard resolves
  lawQ.value = "";
  lawQ.dispatchEvent("input", {{ target: lawQ }});
  assert.equal(app.evalExpr("catState.ftBusy"), false);

  // Settle slowShard late -> must NOT overwrite ftIds or leave ftBusy true
  slowShard.resolve({{ ok: true, json: async () => ({{ tributo: [1] }}) }});
  await new Promise(r => setImmediate(r));
  assert.equal(app.evalExpr("catState.ftIds"), null);
  assert.equal(app.evalExpr("catState.ftBusy"), false);

  // Failed shard fetch sets ftError ("busca no texto indisponível") and is NOT cached so retry succeeds
  lawQ.value = "zelador";
  lawQ.dispatchEvent("input", {{ target: lawQ }});
  const t2 = app.timers.findLast(t => !t.cleared);
  t2.fn();
  const failShard = pendingFetches[pendingFetches.length - 1];
  failShard.reject(new Error("network"));
  await new Promise(r => setImmediate(r));
  assert.equal(app.evalExpr("catState.ftError"), true);
  assert.match(app.getEl("cat-law-meta").textContent, /busca no texto indisponível/i);

  // Retry same token -> must issue a new fetch rather than using a cached empty shard
  const beforeRetryCount = pendingFetches.length;
  lawQ.value = "zelador";
  lawQ.dispatchEvent("input", {{ target: lawQ }});
  const t3 = app.timers.findLast(t => !t.cleared);
  t3.fn();
  assert.equal(pendingFetches.length, beforeRetryCount + 1);
  pendingFetches[pendingFetches.length - 1].resolve({{ ok: true, json: async () => ({{ zelador: [2] }}) }});
  await new Promise(r => setImmediate(r));
  assert.equal(app.evalExpr("catState.ftError"), false);
  assert.equal(app.evalExpr("catState.ftIds.has(2)"), true);
  assert.equal(app.getEl("cat-law-meta").textContent, "1 / 2 leis");
}}

// 5. Catálogo pagination (25/page): full, partial, empty, disabled states, unchanged hash, and filter reset with >25 matches
{{
  const laws55 = Array.from({{ length: 55 }}, (_, idx) => ({{
    id: idx + 1,
    t: idx < 35 ? "LO" : "LC",
    n: String(100 + idx),
    y: idx < 35 ? 2020 : 2021,
    d: `${{idx < 35 ? 2020 : 2021}}-01-${{String((idx % 28) + 1).padStart(2, "0")}}`,
    e: `Ementa lei ${{idx + 1}}`,
    c: idx < 35 ? "tributos" : "obras",
    r: false,
    f: 0,
    x: 1,
    u: `https://example.org/${{idx + 1}}`,
  }}));
  const fetchMock = async url => {{
    if (url === fakeAssets.laws.replace(/^\\./, "")) return {{ ok: true, json: async () => laws55 }};
    throw new Error(`unexpected fetch: ${{url}}`);
  }};
  const app = runApp({{ url: "/catalogo", fetch: fetchMock }});
  const curUrl = () => app.sandbox.location.pathname + app.sandbox.location.search + app.sandbox.location.hash;
  await new Promise(r => setImmediate(r));

  const renderedLawIds = () =>
    Array.from(
      app.getEl("law-tbody").innerHTML.matchAll(/<tr class="law-row" data-open-id="(\\d+)">/g),
      m => Number(m[1])
    );
  const rangeIds = (start, end) => Array.from({{ length: end - start + 1 }}, (_, i) => start + i);
  assert.equal(app.evalExpr("catState.pageSize"), undefined);

  // Page 1 of 3 (25 rows: IDs 1..25)
  assert.equal(app.evalExpr("catState.page"), 1);
  assert.deepEqual(renderedLawIds(), rangeIds(1, 25));
  assert.equal(app.getEl("law-page-info").textContent, "Página 1 / 3");
  assert.equal(app.getEl("law-prev-btn").disabled, true);
  assert.equal(app.getEl("law-next-btn").disabled, false);
  assert.equal(curUrl(), "/catalogo");

  // Page 2 of 3 (25 rows: IDs 26..50), URL unchanged
  app.getEl("law-next-btn").dispatchEvent("click");
  assert.equal(app.evalExpr("catState.page"), 2);
  assert.deepEqual(renderedLawIds(), rangeIds(26, 50));
  assert.equal(app.getEl("law-page-info").textContent, "Página 2 / 3");
  assert.equal(app.getEl("law-prev-btn").disabled, false);
  assert.equal(app.getEl("law-next-btn").disabled, false);
  assert.equal(curUrl(), "/catalogo");

  // Page 3 of 3 (last partial page -> 5 rows: IDs 51..55), URL unchanged
  app.getEl("law-next-btn").dispatchEvent("click");
  assert.equal(app.evalExpr("catState.page"), 3);
  assert.deepEqual(renderedLawIds(), rangeIds(51, 55));
  assert.equal(app.getEl("law-page-info").textContent, "Página 3 / 3");
  assert.equal(app.getEl("law-prev-btn").disabled, false);
  assert.equal(app.getEl("law-next-btn").disabled, true);
  assert.equal(curUrl(), "/catalogo");

  // Previous button returns to page 2 (IDs 26..50) without changing URL
  app.getEl("law-prev-btn").dispatchEvent("click");
  assert.equal(app.evalExpr("catState.page"), 2);
  assert.deepEqual(renderedLawIds(), rangeIds(26, 50));
  assert.equal(app.getEl("law-page-info").textContent, "Página 2 / 3");
  assert.equal(app.getEl("law-prev-btn").disabled, false);
  assert.equal(app.getEl("law-next-btn").disabled, false);
  assert.equal(curUrl(), "/catalogo");

  // Filter from page 2 with >25 remaining matches (35 LO laws -> 2 pages) resets to page 1
  const lawTipo = app.getEl("law-tipo");
  lawTipo.value = "LO";
  lawTipo.dispatchEvent("change", {{ target: lawTipo }});
  assert.equal(app.evalExpr("catState.page"), 1);
  assert.deepEqual(renderedLawIds(), rangeIds(1, 25));
  assert.equal(app.getEl("law-page-info").textContent, "Página 1 / 2");
  assert.equal(app.getEl("law-prev-btn").disabled, true);
  assert.equal(app.getEl("law-next-btn").disabled, false);
  assert.equal(curUrl(), "/catalogo");

  // Empty page renders 0 rows, Página 1 / 1, and disables both buttons
  const lawStatus = app.getEl("law-status");
  lawStatus.value = "revogada";
  lawStatus.dispatchEvent("change", {{ target: lawStatus }});
  assert.equal(app.evalExpr("catState.page"), 1);
  assert.deepEqual(renderedLawIds(), []);
  assert.match(app.getEl("law-tbody").innerHTML, /Nenhuma lei encontrada/);
  assert.equal(app.getEl("law-page-info").textContent, "Página 1 / 1");
  assert.equal(app.getEl("law-prev-btn").disabled, true);
  assert.equal(app.getEl("law-next-btn").disabled, true);
}}
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(harness)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)

    def test_catalog_sort_options_headers_select_pagination_and_hash(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data" / "mcr"
            (data_dir / "txt").mkdir(parents=True)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            catalog = [
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-02-10;100",
                    "source_id": 101,
                    "tipo_sigla": "LO",
                    "numero": "100",
                    "ano": 2020,
                    "data": "2020-02-10",
                    "ementa": "Lei de teste.",
                    "url_norma": "https://example.org/norma/101",
                    "url_pdf": None,
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
            (data_dir / "txt" / "101.txt").write_text("Art. 1º Texto da lei.", encoding="utf-8")
            (res_dir / "achados.json").write_text("[]", encoding="utf-8")
            (res_dir / "resumo.json").write_text(
                json.dumps(
                    {
                        "normas_no_catalogo": 1,
                        "normas_com_texto": 1,
                        "normas_revogadas_detectadas": 0,
                        "total_achados": 0,
                        "revogadas": {},
                    }
                ),
                encoding="utf-8",
            )

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=data_dir)
            site = _load_generated_site(out_html)
            html = site["html"]

            # Markup & accessibility checks
            self.assertIn('<label for="law-sort">Ordenar por</label>', html)
            self.assertIn('<select id="law-sort">', html)
            for opt_val in (
                "",
                "achados:desc",
                "achados:asc",
                "data:desc",
                "data:asc",
                "norma:asc",
                "norma:desc",
            ):
                self.assertIn(f'<option value="{opt_val}">', html)
            html_norm = _normalize_html_ws(html)
            for key, label in (("norma", "Norma"), ("data", "Data"), ("achados", "Achados")):
                self.assertRegex(
                    html_norm,
                    rf'<th scope="col"[^>]*id="cat-th-{key}" aria-sort="none">\s*'
                    rf'<button class="sort-btn" id="cat-sort-{key}" type="button" data-sort-key="{key}">\s*'
                    rf'<span>{label}</span>\s*'
                    rf'<span class="sort-ind" aria-hidden="true"></span>\s*'
                    rf'</button>\s*</th>',
                )
            self.assertIn('<th scope="col">Ementa</th>', html)
            self.assertIn('<th scope="col">Situação</th>', html)
            self.assertNotIn("↗", html)
            self.assertNotIn("→", html)

            harness = root / "test_catalog_sort.mjs"
            harness.write_text(
                f"""
import assert from "node:assert/strict";
import vm from "node:vm";

const dataSrc = {json.dumps(site["data_js"])};
const scriptSrc = {json.dumps(site["app_js"])};
const assetUrls = {json.dumps(site["asset_urls"])};
const assetUrlsRaw = {json.dumps(site["asset_urls_raw"])};

// 12 rows covering all comparator tie-breakers (multi-page >25 behavior is tested in block 1b).
const fixtureLaws = [
  {{ id: 20, t: "LO",  n: "10",  y: 2021, d: "2021-06-15", e: "LO 10/2021",   c: "tributos", r: false, f: 3, x: 1, u: "https://ex/20" }},
  {{ id: 10, t: "LO",  n: "10",  y: 2021, d: "2021-06-15", e: "LO 10/2021 b", c: "tributos", r: false, f: 3, x: 1, u: "https://ex/10" }},
  {{ id: 15, t: "LO",  n: "10",  y: 2020, d: "2020-03-10", e: "LO 10/2020",   c: "obras",    r: false, f: 0, x: 1, u: "https://ex/15" }},
  {{ id: 5,  t: "LO",  n: "2",   y: 2022, d: "2022-05-01", e: "LO 2/2022",    c: "obras",    r: true,  f: 1, x: 1, u: "https://ex/5"  }},
  {{ id: 30, t: "LC",  n: "15",  y: 2022, d: "",           e: "LC sem data",  c: "tributos", r: false, f: 2, x: 1, u: "https://ex/30" }},
  {{ id: 8,  t: "LC",  n: "3",   y: 2019, d: "2019",       e: "LC data ano",  c: "tributos", r: false, f: 0, x: 1, u: "https://ex/8"  }},
  {{ id: 4,  t: "ELO", n: "1",   y: 2023, d: "2023-01-02", e: "ELO 1/2023",   c: "saude",    r: false, f: 4, x: 1, u: "https://ex/4"  }},
  {{ id: 18, t: "LOM", n: "S/N", y: 1990, d: "1990-04-05", e: "LOM 1990",     c: "saude",    r: false, f: 5, x: 1, u: "https://ex/18" }},
  {{ id: 22, t: "LO",  n: "2-A", y: 2022, d: "2022-05-01", e: "LO 2-A/2022",  c: "tributos", r: false, f: 0, x: 1, u: "https://ex/22" }},
  {{ id: 25, t: "LC",  n: "100", y: 2024, d: null,         e: "LC null data", c: "obras",    r: false, f: 1, x: 1, u: "https://ex/25" }},
  {{ id: 11, t: "LO",  n: "50",  y: 2025, d: "2025-12-01", e: "Mais recente", c: "tributos", r: false, f: 2, x: 1, u: "https://ex/11" }},
  {{ id: 12, t: "LO",  n: "51",  y: 2024, d: "2024-08-20", e: "Mais achados", c: "tributos", r: false, f: 9, x: 1, u: "https://ex/12" }},
];
const originalOrder = fixtureLaws.map(l => l.id);

function runApp(opts = {{}}) {{
  const elements = new Map();
  const winListeners = new Map();
  const docListeners = new Map();
  const timers = [];
  let viewEnterCount = 0;

  function makeEl(id) {{
    const listeners = new Map();
    const classes = new Set();
    const attrs = new Map();
    const el = {{
      id,
      style: {{ display: "" }},
      hidden: false,
      value: "",
      textContent: "",
      innerHTML: "",
      offsetWidth: 100,
      open: false,
      disabled: false,
      placeholder: "",
      parentElement: {{ clientWidth: 640, clientHeight: 240 }},
      classList: {{
        add(name) {{ classes.add(name); }},
        remove(name) {{ classes.delete(name); }},
        toggle(name, force) {{
          if (id === "view-catalog" && name === "view-enter" && force) viewEnterCount++;
          if (force === undefined) {{
            if (classes.has(name)) classes.delete(name);
            else classes.add(name);
          }} else if (force) {{
            classes.add(name);
          }} else {{
            classes.delete(name);
          }}
        }},
        contains(name) {{ return classes.has(name); }},
      }},
      addEventListener(type, fn) {{
        if (!listeners.has(type)) listeners.set(type, []);
        listeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        if (!ev.target) ev.target = el;
        if (!ev.currentTarget) ev.currentTarget = el;
        for (const fn of listeners.get(type) || []) fn(ev);
      }},
      querySelectorAll() {{ return []; }},
      querySelector() {{ return null; }},
      contains(node) {{ return node === el; }},
      setAttribute(k, v) {{ attrs.set(k, String(v)); }},
      getAttribute(k) {{ return attrs.get(k) ?? null; }},
      removeAttribute(k) {{ attrs.delete(k); }},
      getBoundingClientRect() {{ return {{ width: 640, height: 240, left: 0, top: 0 }}; }},
      blur() {{}},
      focus() {{}},
      showModal() {{ el.open = true; }},
      close() {{ el.open = false; }},
    }};
    return el;
  }}

  function getEl(id) {{
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  }}

  getEl("site-assets").textContent = assetUrlsRaw;
  const locationObj = {{ pathname: "/catalogo", search: "", hash: "" }};
  function setLoc(url) {{
    const s = String(url || "/");
    const hIdx = s.indexOf("#");
    const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
    locationObj.hash = hIdx === -1 ? "" : s.slice(hIdx);
    const qIdx = beforeHash.indexOf("?");
    locationObj.pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
    locationObj.search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
  }}
  if (opts.url) setLoc(opts.url);
  else if (opts.hash) locationObj.hash = opts.hash;

  const sandbox = {{
    console,
    URLSearchParams,
    performance: {{ now: () => 1000 }},
    setTimeout(fn, ms) {{
      const entry = {{ id: timers.length + 1, fn, ms, cleared: false }};
      timers.push(entry);
      return entry.id;
    }},
    clearTimeout(id) {{
      const entry = timers.find(t => t.id === id);
      if (entry) entry.cleared = true;
    }},
    requestAnimationFrame(fn) {{ return 1; }},
    cancelAnimationFrame() {{}},
    location: locationObj,
    history: {{
      replaceState(_s, _t, url) {{ setLoc(url); }},
      pushState(_s, _t, url) {{ setLoc(url); }},
    }},
    document: {{
      activeElement: null,
      documentElement: makeEl("html"),
      getElementById: getEl,
      addEventListener(type, fn) {{
        if (!docListeners.has(type)) docListeners.set(type, []);
        docListeners.get(type).push(fn);
      }},
    }},
    window: {{
      matchMedia() {{ return {{ matches: false }}; }},
      addEventListener(type, fn) {{
        if (!winListeners.has(type)) winListeners.set(type, []);
        winListeners.get(type).push(fn);
      }},
    }},
    fetch: opts.fetch,
  }};

  const ctx = vm.createContext(sandbox);
  vm.runInContext(dataSrc, ctx);
  vm.runInContext(scriptSrc, ctx);

  function firePopState() {{
    for (const fn of winListeners.get("popstate") || []) fn();
  }}
  function curUrl() {{
    return (locationObj.pathname || "/") + (locationObj.search || "") + (locationObj.hash || "");
  }}
  function renderedIds() {{
    return Array.from(
      getEl("law-tbody").innerHTML.matchAll(/<tr class="law-row" data-open-id="(\\d+)">/g),
      m => Number(m[1])
    );
  }}
  function allSortedIds() {{
    const p1 = renderedIds();
    if (!getEl("law-next-btn").disabled) {{
      getEl("law-next-btn").dispatchEvent("click");
      const p2 = renderedIds();
      getEl("law-prev-btn").dispatchEvent("click");
      return [...p1, ...p2];
    }}
    return p1;
  }}

  return {{
    sandbox,
    getEl,
    timers,
    setLoc,
    curUrl,
    firePopState,
    renderedIds,
    allSortedIds,
    getViewEnterCount: () => viewEnterCount,
    evalExpr: expr => vm.runInContext(expr, ctx),
  }};
}}

// 1. Default order, header clicks, select sync, pagination reset, comparators, tie-breakers, and no re-fetch
{{
  let lawsFetchCount = 0;
  const app = runApp({{
    url: "/catalogo",
    fetch: async url => {{
      if (url === assetUrls.laws.replace(/^\\./, "")) {{
        lawsFetchCount++;
        return {{ ok: true, json: async () => structuredClone(fixtureLaws) }};
      }}
      throw new Error(`unexpected fetch: ${{url}}`);
    }},
  }});
  await new Promise(r => setImmediate(r));

  assert.equal(lawsFetchCount, 1);
  assert.equal(app.getViewEnterCount(), 1);
  assert.deepEqual(app.allSortedIds(), originalOrder);
  assert.equal(app.getEl("law-sort").value, "");
  assert.equal(app.getEl("cat-th-norma").getAttribute("aria-sort"), "none");
  assert.equal(app.getEl("cat-th-data").getAttribute("aria-sort"), "none");
  assert.equal(app.getEl("cat-th-achados").getAttribute("aria-sort"), "none");

  // Clicking Achados header sorts globally, no re-fetch, no view-enter replay
  app.getEl("cat-sort-achados").dispatchEvent("click");
  assert.equal(app.curUrl(), "/catalogo?sort=achados&dir=desc");
  assert.equal(app.evalExpr("catState.page"), 1);
  assert.equal(lawsFetchCount, 1);
  assert.equal(app.getViewEnterCount(), 1);
  assert.equal(app.getEl("law-sort").value, "achados:desc");
  assert.equal(app.getEl("cat-th-achados").getAttribute("aria-sort"), "descending");
  assert.equal(app.getEl("cat-th-data").getAttribute("aria-sort"), "none");
  assert.equal(app.getEl("cat-th-norma").getAttribute("aria-sort"), "none");
  // Achados desc: 9(12), 5(18), 4(4), 3(10,20), 2(11,30), 1(5,25), 0(8,15,22)
  assert.deepEqual(app.allSortedIds(), [12, 18, 4, 10, 20, 11, 30, 5, 25, 8, 15, 22]);

  // Clicking active Achados header toggles to ascending (ties STILL id ascending!)
  app.getEl("cat-sort-achados").dispatchEvent("click");
  assert.equal(app.curUrl(), "/catalogo?sort=achados&dir=asc");
  assert.equal(app.getEl("law-sort").value, "achados:asc");
  assert.equal(app.getEl("cat-th-achados").getAttribute("aria-sort"), "ascending");
  assert.deepEqual(app.allSortedIds(), [8, 15, 22, 5, 25, 11, 30, 10, 20, 4, 18, 12]);

  // Clicking Data defaults to desc; missing/non-ISO dates (8, 25, 30) placed LAST in id-asc order
  app.getEl("cat-sort-data").dispatchEvent("click");
  assert.equal(app.curUrl(), "/catalogo?sort=data&dir=desc");
  assert.equal(app.getEl("law-sort").value, "data:desc");
  assert.equal(app.getEl("cat-th-data").getAttribute("aria-sort"), "descending");
  assert.equal(app.getEl("cat-th-achados").getAttribute("aria-sort"), "none");
  // Dated desc: 2025-12-01(11), 2024-08-20(12), 2023-01-02(4), 2022-05-01(5,22), 2021-06-15(10,20), 2020-03-10(15), 1990-04-05(18); Missing: 8,25,30
  assert.deepEqual(app.allSortedIds(), [11, 12, 4, 5, 22, 10, 20, 15, 18, 8, 25, 30]);

  // Clicking Data again toggles to asc; missing/non-ISO dates STILL LAST in id-asc order
  app.getEl("cat-sort-data").dispatchEvent("click");
  assert.equal(app.curUrl(), "/catalogo?sort=data&dir=asc");
  assert.equal(app.getEl("law-sort").value, "data:asc");
  assert.equal(app.getEl("cat-th-data").getAttribute("aria-sort"), "ascending");
  assert.deepEqual(app.allSortedIds(), [18, 15, 10, 20, 5, 22, 4, 12, 11, 8, 25, 30]);

  // Clicking Norma defaults to asc: ELO < LC < LO < LOM, numeric n (2 < 10), year (2020 < 2021), tie id asc
  app.getEl("cat-sort-norma").dispatchEvent("click");
  assert.equal(app.curUrl(), "/catalogo?sort=norma&dir=asc");
  assert.equal(app.getEl("law-sort").value, "norma:asc");
  assert.equal(app.getEl("cat-th-norma").getAttribute("aria-sort"), "ascending");
  // ELO 1/2023(4); LC 3/2019(8), 15/2022(30), 100/2024(25); LO 2/2022(5,22), 10/2020(15), 10/2021(10,20), 50/2025(11), 51/2024(12); LOM 0/1990(18)
  assert.deepEqual(app.allSortedIds(), [4, 8, 30, 25, 5, 22, 15, 10, 20, 11, 12, 18]);

  // Clicking Norma again toggles to desc; ties (5,22) and (10,20) remain id asc!
  app.getEl("cat-sort-norma").dispatchEvent("click");
  assert.equal(app.curUrl(), "/catalogo?sort=norma&dir=desc");
  assert.equal(app.getEl("law-sort").value, "norma:desc");
  assert.equal(app.getEl("cat-th-norma").getAttribute("aria-sort"), "descending");
  assert.deepEqual(app.allSortedIds(), [18, 12, 11, 10, 20, 15, 5, 22, 25, 30, 8, 4]);

  // Select control sets explicit direction and clears back to source order
  const sortSel = app.getEl("law-sort");
  sortSel.value = "data:desc";
  sortSel.dispatchEvent("change", {{ target: sortSel }});
  assert.equal(app.curUrl(), "/catalogo?sort=data&dir=desc");
  assert.equal(app.getEl("cat-th-data").getAttribute("aria-sort"), "descending");
  assert.equal(app.renderedIds()[0], 11);

  sortSel.value = "";
  sortSel.dispatchEvent("change", {{ target: sortSel }});
  assert.equal(app.curUrl(), "/catalogo");
  assert.equal(app.getEl("cat-th-data").getAttribute("aria-sort"), "none");
  assert.deepEqual(app.allSortedIds(), originalOrder);

  // Underlying catState.laws array was never mutated
  assert.deepEqual(app.evalExpr("catState.laws.map(l => l.id)"), originalOrder);
}}

// 1b. Multi-page (>25 rows): sorting from page 2 resets to page 1 globally, and re-clicking active Catálogo tab preserves page 2
{{
  const fillerLaws = Array.from({{ length: 15 }}, (_, i) => ({{
    id: 100 + i,
    t: "LO",
    n: String(200 + i),
    y: 2018,
    d: "2018-01-01",
    e: `Filler ${{i}}`,
    c: "obras",
    r: false,
    f: 0,
    x: 1,
    u: `https://ex/${{100 + i}}`,
  }}));
  // 27 rows: highest achados (id 12, f=9) and newest date (id 11) sit on page 2
  const laws27 = [...fillerLaws, ...fixtureLaws];
  let lawsFetchCount = 0;
  const app = runApp({{
    url: "/catalogo",
    fetch: async url => {{
      if (url === assetUrls.laws.replace(/^\\./, "")) {{
        lawsFetchCount++;
        return {{ ok: true, json: async () => structuredClone(laws27) }};
      }}
      throw new Error(`unexpected fetch: ${{url}}`);
    }},
  }});
  await new Promise(r => setImmediate(r));

  app.getEl("law-next-btn").dispatchEvent("click");
  assert.equal(app.evalExpr("catState.page"), 2);
  assert.deepEqual(app.renderedIds(), [11, 12]);
  app.getEl("cat-sort-achados").dispatchEvent("click");
  assert.equal(app.curUrl(), "/catalogo?sort=achados&dir=desc");
  assert.equal(app.evalExpr("catState.page"), 1);
  assert.equal(app.renderedIds()[0], 12);
  assert.equal(lawsFetchCount, 1);
  assert.equal(app.getViewEnterCount(), 1);

  // Re-clicking active Catálogo tab on page 2 preserves URL, sort controls, page, and rows
  app.getEl("law-next-btn").dispatchEvent("click");
  assert.equal(app.evalExpr("catState.page"), 2);
  const page2Ids = app.renderedIds();
  assert.equal(page2Ids.length, 2);
  app.getEl("tab-catalog").dispatchEvent("click");
  assert.equal(app.curUrl(), "/catalogo?sort=achados&dir=desc");
  assert.equal(app.evalExpr("catState.page"), 2);
  assert.equal(app.getEl("law-sort").value, "achados:desc");
  assert.equal(app.getEl("cat-th-achados").getAttribute("aria-sort"), "descending");
  assert.deepEqual(app.renderedIds(), page2Ids);
  assert.equal(app.getViewEnterCount(), 1);
}}

// 2. Pre-fetch URL sync, Back/Forward, bad key/dir handling, and unrelated param preservation
{{
  let resolveLaws;
  const app = runApp({{
    url: "/catalogo?foo=bar&sort=achados&dir=desc",
    fetch: url => {{
      if (url === assetUrls.laws.replace(/^\\./, "")) {{
        return new Promise(r => {{ resolveLaws = r; }});
      }}
      throw new Error(`unexpected fetch: ${{url}}`);
    }},
  }});

  // Before laws.json resolves, select and aria-sort are already synced
  assert.equal(app.getEl("law-sort").value, "achados:desc");
  assert.equal(app.getEl("cat-th-achados").getAttribute("aria-sort"), "descending");
  assert.equal(app.getEl("cat-th-norma").getAttribute("aria-sort"), "none");

  resolveLaws({{ ok: true, json: async () => structuredClone(fixtureLaws) }});
  await new Promise(r => setImmediate(r));
  assert.equal(app.renderedIds()[0], 12);

  // Changing sort preserves unrelated params (foo=bar)
  app.getEl("cat-sort-norma").dispatchEvent("click");
  assert.equal(app.curUrl(), "/catalogo?foo=bar&sort=norma&dir=asc");
  assert.equal(app.renderedIds()[0], 4);

  // Clearing sort removes only sort & dir, keeping foo=bar
  const sortSel = app.getEl("law-sort");
  sortSel.value = "";
  sortSel.dispatchEvent("change", {{ target: sortSel }});
  assert.equal(app.curUrl(), "/catalogo?foo=bar");
  assert.deepEqual(app.allSortedIds(), originalOrder);

  // Invalid sort key falls back to source order; valid key with missing/bad dir uses default
  app.setLoc("/catalogo?sort=bogus&dir=asc");
  app.firePopState();
  assert.equal(app.evalExpr("catState.sort"), "");
  assert.equal(app.getEl("law-sort").value, "");
  assert.deepEqual(app.allSortedIds(), originalOrder);

  app.setLoc("/catalogo?sort=data");
  app.firePopState();
  assert.equal(app.evalExpr("catState.sort"), "data");
  assert.equal(app.evalExpr("catState.dir"), "desc");
  assert.equal(app.getEl("law-sort").value, "data:desc");
  assert.equal(app.renderedIds()[0], 11);

  app.setLoc("/catalogo?sort=norma&dir=invalid");
  app.firePopState();
  assert.equal(app.evalExpr("catState.sort"), "norma");
  assert.equal(app.evalExpr("catState.dir"), "asc");
  assert.equal(app.getEl("law-sort").value, "norma:asc");
  assert.equal(app.renderedIds()[0], 4);
}}

// 3. Sorting with active filters and pending full-text search
{{
  let resolveShard;
  let lawsFetchCount = 0;
  const app = runApp({{
    url: "/catalogo",
    fetch: url => {{
      if (url === assetUrls.laws.replace(/^\\./, "")) {{
        lawsFetchCount++;
        return Promise.resolve({{ ok: true, json: async () => structuredClone(fixtureLaws) }});
      }}
      if (url.startsWith("/search/")) {{
        return new Promise(r => {{ resolveShard = r; }});
      }}
      throw new Error(`unexpected fetch: ${{url}}`);
    }},
  }});
  await new Promise(r => setImmediate(r));

  // Filter to LO only and start full-text search
  const tipoSel = app.getEl("law-tipo");
  tipoSel.value = "LO";
  tipoSel.dispatchEvent("change", {{ target: tipoSel }});
  const lawQ = app.getEl("law-q");
  lawQ.value = "tributo";
  lawQ.dispatchEvent("input", {{ target: lawQ }});
  app.timers[app.timers.length - 1].fn();
  assert.equal(app.evalExpr("catState.ftBusy"), true);

  // Change sort while full-text shard is in flight -> no new laws.json fetch
  app.getEl("cat-sort-achados").dispatchEvent("click");
  assert.equal(lawsFetchCount, 1);
  assert.equal(app.evalExpr("catState.ftBusy"), true);

  // Resolve full-text shard with LO IDs 15 (f=0), 5 (f=1), 12 (f=9) and LC ID 30 (filtered out by tipo=LO)
  resolveShard({{ ok: true, json: async () => ({{ tributo: [15, 5, 12, 30] }}) }});
  await new Promise(r => setImmediate(r));
  assert.equal(app.evalExpr("catState.ftBusy"), false);
  // Only LO matches rendered, in active achados:desc order: 12 (f=9), 5 (f=1), 15 (f=0)
  assert.deepEqual(app.renderedIds(), [12, 5, 15]);
}}

// 4. Failed initial laws.json load retries when re-clicking active Catálogo tab and preserves active sort
{{
  let attempt = 0;
  const app = runApp({{
    url: "/catalogo?sort=achados&dir=desc",
    fetch: async url => {{
      if (url === assetUrls.laws.replace(/^\\./, "")) {{
        attempt++;
        if (attempt === 1) throw new Error("network down");
        return {{ ok: true, json: async () => structuredClone(fixtureLaws) }};
      }}
      throw new Error(`unexpected fetch: ${{url}}`);
    }},
  }});
  await new Promise(r => setImmediate(r));

  assert.equal(attempt, 1);
  assert.equal(app.evalExpr("catState.laws"), null);
  assert.equal(app.evalExpr("catState.loading"), false);
  assert.match(app.getEl("law-tbody").innerHTML, /Não foi possível carregar laws\\.json/);

  // Re-click active Catálogo tab -> retries fetch and renders sorted rows
  app.getEl("tab-catalog").dispatchEvent("click");
  await new Promise(r => setImmediate(r));
  assert.equal(attempt, 2);
  assert.equal(app.curUrl(), "/catalogo?sort=achados&dir=desc");
  assert.equal(app.getEl("law-sort").value, "achados:desc");
  assert.equal(app.getEl("cat-th-achados").getAttribute("aria-sort"), "descending");
  assert.equal(app.renderedIds()[0], 12);
}}
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(harness)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)

    def test_catalog_colgroup_widths_fit_sortable_headers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data" / "mcr"
            (data_dir / "txt").mkdir(parents=True)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            (data_dir / "catalog.json").write_text("[]", encoding="utf-8")
            (res_dir / "achados.json").write_text("[]", encoding="utf-8")
            (res_dir / "resumo.json").write_text(
                json.dumps(
                    {
                        "normas_no_catalogo": 0,
                        "normas_com_texto": 0,
                        "normas_revogadas_detectadas": 0,
                        "total_achados": 0,
                        "revogadas": {},
                    }
                ),
                encoding="utf-8",
            )

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=data_dir)
            site = _load_generated_site(out_html)
            html = site["html"]

            self.assertRegex(site["styles_css"], r"\.table-scroll\s*\{\s*overflow-x:\s*auto;\s*\}")
            self.assertIn("min-width: 760px;", site["styles_css"])
            self.assertIn("table-layout: fixed;", site["styles_css"])

            colgroup_match = re.search(
                r'<div class="table-scroll" id="catalog-results"[^>]*>\s*<table>\s*<colgroup>(.*?)</colgroup>',
                _normalize_html_ws(html),
                re.S,
            )
            self.assertIsNotNone(colgroup_match)
            cols = re.findall(r"<col(?:\s+style=\"width:\s*(\d+)px\")?\s*/>", colgroup_match.group(1))
            self.assertEqual(len(cols), 6)
            norma_w, data_w, ementa_w, situacao_w, qualidade_w, achados_w = cols
            self.assertEqual(ementa_w, "")
            self.assertGreaterEqual(int(norma_w), 104)
            self.assertGreaterEqual(int(data_w), 96)
            self.assertGreaterEqual(int(situacao_w), 100)
            self.assertGreaterEqual(int(qualidade_w), 120)
            self.assertGreaterEqual(int(achados_w), 112)

    def test_link_arrows_removed_and_catalog_norma_link_styling(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data" / "mcr"
            (data_dir / "txt").mkdir(parents=True)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            catalog = [
                {
                    "source_id": 101,
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                    "tipo_sigla": "LO",
                    "numero": "100",
                    "ano": 2020,
                    "data": "2020-01-10",
                    "ementa": "Dispõe sobre tributos municipais.",
                    "assunto": "tributos",
                    "url_norma": "https://example.org/norma/101",
                    "url_pdf": "https://example.org/norma/101.pdf",
                }
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
            (data_dir / "txt" / "101.txt").write_text("Art. 1º Texto da Lei 100/2020.", encoding="utf-8")
            achados = [
                {
                    "id": "MCR-00001",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certo",
                    "urn_origem": catalog[0]["urn"],
                    "norma_origem": "LO 100/2020",
                    "url_origem": "https://example.org/norma/101",
                    "norma_alvo": "LO 10/2010",
                    "url_alvo": "https://example.org/norma/10",
                    "detalhe": "Cita norma revogada",
                    "trecho": "Art. 1º Aplica-se a Lei 10/2010.",
                    "teorema": "thm_1",
                }
            ]
            resumo = {
                "normas_no_catalogo": 1,
                "normas_com_texto": 1,
                "normas_revogadas_detectadas": 1,
                "total_achados": 1,
                "revogadas": {},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=data_dir)
            site = _load_generated_site(out_html)
            html = site["html"]

            # Exact anchor labels without ↗ and consistent rel="noopener noreferrer"
            html_norm = _normalize_html_ws(html)
            self.assertIn(
                '<a href="https://sapl.marechalcandidorondon.pr.leg.br/" target="_blank" rel="noopener noreferrer">'
                '<abbr title="Sistema de Apoio ao Processo Legislativo">SAPL</abbr></a>',
                html_norm,
            )
            self.assertIn(
                '<a href="https://lean-lang.org/" target="_blank" rel="noopener noreferrer"><i>Lean 4</i></a>',
                html_norm,
            )
            self.assertRegex(
                html_norm,
                r'<a href="[^"]+" target="_blank" rel="noopener noreferrer">\s*Ver provas em Lean 4\.36\s*</a>',
            )
            foot_match = re.search(r'<footer class="site-foot">(.*?)</footer>', html, re.S)
            self.assertIsNotNone(foot_match)
            foot_html = _normalize_html_ws(foot_match.group(1))
            self.assertRegex(
                foot_html,
                r'<a href="https://sapl\.marechalcandidorondon\.pr\.leg\.br/" target="_blank" rel="noopener noreferrer">\s*'
                r'<abbr title="Sistema de Apoio ao Processo Legislativo">SAPL</abbr> da Câmara Municipal\s*</a>',
            )
            self.assertRegex(
                foot_html,
                r'<a href="[^"]+" target="_blank" rel="noopener noreferrer">\s*GitHub\s*</a>',
            )
            self.assertIn(
                '<span>Por <a href="https://caarlos0.dev" target="_blank" rel="noopener noreferrer">Carlos Becker</a></span>',
                foot_html,
            )
            self.assertRegex(
                html_norm,
                r'<a class="badge-btn" id="modal-sapl" href="#" target="_blank" rel="noopener noreferrer" '
                r'aria-label="Abrir norma no SAPL \(Sistema de Apoio ao Processo Legislativo\)" '
                r'title="Sistema de Apoio ao Processo Legislativo">\s*SAPL\s*</a>',
            )
            self.assertRegex(
                html_norm,
                r'<a class="badge-btn" id="modal-pdf" href="#" target="_blank" rel="noopener noreferrer" '
                r'aria-label="Abrir documento oficial em PDF" title="Documento oficial em PDF">\s*PDF\s*</a>',
            )
            self.assertNotIn('rel="noopener"', html)
            self.assertNotIn("↗", html)
            self.assertNotIn("→", html)

            # Scoped CSS removes link underline/hover color for Catálogo NORMA anchor while preserving :focus-visible
            css = site["styles_css"]
            self.assertRegex(
                css,
                r":focus-visible\s*\{[^}]*outline:\s*2px solid var\(--accent\);",
            )
            global_hover_idx = css.index("a:hover {")
            catalog_rule_match = re.search(
                r"a\.catalog-law-link,\s*a\.catalog-law-link:hover\s*\{([^}]*)\}",
                css,
                re.S,
            )
            self.assertIsNotNone(catalog_rule_match)
            self.assertGreater(catalog_rule_match.start(), global_hover_idx)
            catalog_rule_body = catalog_rule_match.group(1)
            self.assertIn("color: inherit;", catalog_rule_body)
            self.assertIn("text-decoration: none;", catalog_rule_body)
            self.assertIn("transition: none;", catalog_rule_body)

            laws_json = (docs_dir / "laws.json").read_text(encoding="utf-8")
            txt_2020_json = (docs_dir / "txt" / "2020.json").read_text(encoding="utf-8")

            harness = root / "test_links_and_catalog_click.mjs"
            harness.write_text(
                f"""
import assert from "node:assert/strict";
import vm from "node:vm";

const elements = new Map();
function makeEl(id) {{
  const listeners = new Map();
  const classes = new Set();
  const attrs = new Map();
  const el = {{
    id,
    style: {{ display: "" }},
    value: "",
    textContent: "",
    innerHTML: "",
    open: false,
    disabled: false,
    placeholder: "",
    parentElement: {{ clientWidth: 600 }},
    children: [],
    dataset: {{}},
    appendChild(child) {{ el.children.push(child); return child; }},
    classList: {{
      toggle(name, force) {{
        if (force) classes.add(name);
        else classes.delete(name);
      }},
      contains(name) {{ return classes.has(name); }},
    }},
    addEventListener(type, fn) {{
      if (!listeners.has(type)) listeners.set(type, []);
      listeners.get(type).push(fn);
    }},
    dispatchEvent(type, ev = {{}}) {{
      for (const fn of listeners.get(type) || []) fn(ev);
    }},
    contains() {{ return true; }},
    querySelectorAll() {{ return []; }},
    setAttribute(k, v) {{ attrs.set(k, v); }},
    getAttribute(k) {{ return attrs.get(k) || null; }},
    removeAttribute(k) {{ attrs.delete(k); }},
    getBoundingClientRect() {{ return {{ width: 600 }}; }},
    blur() {{}},
    focus() {{}},
    showModal() {{ el.open = true; }},
    close() {{
      if (!el.open) return;
      el.open = false;
      el.dispatchEvent("close");
    }},
  }};
  return el;
}}

function getEl(id) {{
  if (!elements.has(id)) elements.set(id, makeEl(id));
  return elements.get(id);
}}

getEl("site-assets").textContent = {json.dumps(site["asset_urls_raw"])};

const locationObj = {{ pathname: "/achados", search: "", hash: "" }};
const sandbox = {{
  console,
  URLSearchParams,
  setTimeout,
  clearTimeout,
  location: locationObj,
  history: {{
    replaceState(_s, _t, url) {{
      const s = String(url || "/");
      const qIdx = s.indexOf("?");
      locationObj.pathname = (qIdx === -1 ? s : s.slice(0, qIdx)) || "/";
      locationObj.search = qIdx === -1 ? "" : s.slice(qIdx);
      locationObj.hash = "";
    }},
  }},
  document: {{
    activeElement: null,
    getElementById: getEl,
    createElement: tag => makeEl(tag),
    addEventListener() {{}},
  }},
  window: {{
    addEventListener() {{}},
    getSelection() {{ return ""; }},
  }},
  fetch: async (url) => {{
    if (url === {json.dumps(site["asset_urls"]["laws"].removeprefix("."))}) {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(laws_json)}) }};
    }}
    if (url === {json.dumps(site["asset_urls"]["txt"]["2020"].removeprefix("."))}) {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(txt_2020_json)}) }};
    }}
    return {{ ok: false, status: 404, json: async () => ({{}}) }};
  }},
}};

const ctx = vm.createContext(sandbox);
vm.runInContext({json.dumps(site["data_js"])}, ctx);
vm.runInContext({json.dumps(site["app_js"])}, ctx);

// 1. Audit table row has no → and uses a modal path link in the Norma cell for cataloged origin
const auditHtml = getEl("tbody").innerHTML;
assert.doesNotMatch(auditHtml, /→/);
assert.match(
  auditHtml,
  /<tr class="finding-row"[^>]*data-open-id="101" data-finding-id="MCR-00001" data-sapl-url="https:\\/\\/example\\.org\\/norma\\/101">[\\s\\S]*?<a class="finding-row-link finding-norm num" href="\\/achados\\?norma=101&amp;achado=MCR-00001" data-open-id="101" data-finding-id="MCR-00001" data-sapl-url="https:\\/\\/example\\.org\\/norma\\/101" title="LO 100\\/2020" aria-label="LO 100\\/2020 \\(MCR-00001\\)">LO 100\\/2020<\\/a>/
);

// 2. Catálogo renders NORMA anchor with catalog-law-link class
vm.runInContext("setView('catalog')", ctx);
await vm.runInContext("loadCatalog()", ctx);
await new Promise(r => setImmediate(r));
const catalogHtml = getEl("law-tbody").innerHTML;
assert.match(
  catalogHtml,
  /<a class="catalog-law-link" href="https:\\/\\/example\\.org\\/norma\\/101" data-open-id="101">LO 100\\/2020<\\/a>/
);

// 3. Delegated click on NORMA anchor and on a non-interactive cell both open the same modal
const lawTbody = getEl("law-tbody");
const modal = getEl("law-modal");

const normaLink = {{
  dataset: {{ openId: "101" }},
  textContent: "LO 100/2020",
  getAttribute(name) {{ return name === "href" ? "https://example.org/norma/101" : null; }},
  closest(sel) {{ return sel === "a[data-open-id]" || sel === "a, button" ? normaLink : null; }},
}};
const rowEl = {{
  dataset: {{ openId: "101" }},
  querySelector(sel) {{ return sel === "a[data-open-id]" ? normaLink : null; }},
}};
const nonInteractiveCell = {{
  closest(sel) {{
    if (sel === "tr[data-open-id]") return rowEl;
    return null;
  }},
}};

let anchorPrevented = false;
lawTbody.dispatchEvent("click", {{
  button: 0,
  defaultPrevented: false,
  metaKey: false,
  ctrlKey: false,
  shiftKey: false,
  altKey: false,
  currentTarget: lawTbody,
  target: normaLink,
  preventDefault() {{ anchorPrevented = true; }},
}});
await new Promise(r => setImmediate(r));
assert.equal(anchorPrevented, true);
assert.equal(modal.open, true);
const titleFromAnchor = getEl("modal-title").textContent;
assert.equal(titleFromAnchor, "LO 100/2020 · 2020-01-10");

modal.close();
assert.equal(modal.open, false);
getEl("modal-title").textContent = "";

lawTbody.dispatchEvent("click", {{
  button: 0,
  defaultPrevented: false,
  metaKey: false,
  ctrlKey: false,
  shiftKey: false,
  altKey: false,
  currentTarget: lawTbody,
  target: nonInteractiveCell,
  preventDefault() {{}},
}});
await new Promise(r => setImmediate(r));
assert.equal(modal.open, true);
assert.equal(getEl("modal-title").textContent, titleFromAnchor);
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(harness)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)

    def test_home_method_copy_qualifies_optional_source_evidence_for_legacy_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            results_dir = root / "resultados"
            results_dir.mkdir(parents=True, exist_ok=True)
            out = root / "docs" / "index.html"
            legacy_finding = {
                "id": "MCR-00001",
                "categoria": "salto_numeracao_artigo",
                "grau": "certo",
                "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                "norma_origem": "LO 100/2020",
                "norma_origem_id": 1001,
                "url_origem": "https://example.org/1001",
                "detalhe": "Salto de Art. 1 para Art. 3",
                "trecho": "Art. 1º texto.",
                "teorema": "thm_1",
            }
            (results_dir / "achados.json").write_text(
                json.dumps([legacy_finding]),
                encoding="utf-8",
            )
            (results_dir / "resumo.json").write_text(
                json.dumps(
                    {
                        "normas_no_catalogo": 1,
                        "normas_com_texto": 1,
                        "normas_revogadas_detectadas": 0,
                        "total_achados": 1,
                        "normas_por_ano": {"2020": 1},
                        "revogadas": {},
                    }
                ),
                encoding="utf-8",
            )
            generate_site(results_dir, out, data_dir=root / "missing-data")
            html = out.read_text(encoding="utf-8")
            home_start = html.index('id="view-home"')
            home_end = html.index('id="view-audit"')
            home_html = _normalize_html_ws(html[home_start:home_end])
            self.assertIn("decide +kernel", home_html)
            self.assertIn("Quando disponíveis no artefato", home_html)
            self.assertNotIn("com trecho e hash da fonte.", home_html)


EXPECTED_CATEGORIES = {
    "anterioridade_e_irretroatividade_tributaria",
    "revogacao_duplicada",
    "publicacao_anterior_sancao",
    "vigencia_anterior_sancao",
    "clausula_revogacao_generica",
    "delegacao_decreto_reserva_legal",
    "hierarquia_normativa",
    "colisao_normativa_simultanea",
    "quorum_insuficiente",
    "paragrafo_unico_com_numerado",
    "credito_adicional_soma_incorreta",
    "credito_adicional_sem_fonte_ou_ilimitado",
    "numeral_extenso_divergente",
    "multa_faixa_invertida",
    "multa_faixas_incompativeis",
    "numeracao_duplicada",
    "formatacao_artigo_lc95",
    "salto_numeracao_artigo",
    "paragrafo_unico_numerado",
    "paragrafo_duplicado",
    "salto_numeracao_paragrafo",
    "inciso_duplicado",
    "salto_numeracao_inciso",
    "alinea_duplicada",
    "salto_numeracao_alinea",
    "data_impossivel",
    "prazo_vencido_na_publicacao",
    "palavra_repetida",
    "remissao_futura",
    "remissao_norma_revogada",
    "remissao_artigo_inexistente",
    "remissao_artigo_revogado",
    "despesa_pessoal_periodo_eleitoral_lrf",
    "remissao_dispositivo_duplicado",
    "vinculacao_salario_minimo",
    "anexo_normativo_ausente",
    "comando_alterador_divergente",
}

_TIPO_INFO = {
    "LO": (1, "Lei Ordinária"),
    "LC": (2, "Lei Complementar"),
    "LOM": (3, "Lei Orgânica"),
    "ELO": (11, "Emenda à Lei Orgânica"),
    "DL": (12, "Decreto Legislativo"),
}


def _make_meta(
    source_id: int,
    tipo_sigla: str,
    numero: str,
    data: str,
    *,
    data_publicacao: str | None = None,
    ementa: str | None = None,
    materia_id: int | None = None,
) -> NormaMeta:
    tipo_id, tipo_desc = _TIPO_INFO[tipo_sigla]
    ano = int(data[:4])
    return NormaMeta(
        urn=build_urn(
            "M",
            tipo_sigla,
            data,
            numero,
            estado="Paraná",
            municipio="Marechal Cândido Rondon",
        ),
        source_id=source_id,
        tipo_id=tipo_id,
        tipo_sigla=tipo_sigla,
        tipo_descricao=tipo_desc,
        numero=numero,
        ano=ano,
        data=data,
        data_publicacao=data_publicacao,
        ementa=ementa or f"Ementa {tipo_sigla} {numero}/{ano}",
        url_norma=f"https://sapl.marechalcandidorondon.pr.leg.br/norma/{source_id}",
        url_pdf=None,
        materia_id=materia_id,
    )


def _run_fixture(
    entries: list[tuple[NormaMeta, str]],
    *,
    quorum_config: dict | None = None,
    votacoes: list[dict] | None = None,
):
    catalog = [m for m, _ in entries]
    parsed = {m.urn: parse_norma_text(txt) for m, txt in entries}
    return analyze_corpus(catalog, parsed, quorum_config=quorum_config, votacoes=votacoes)


def _build_negative_control_cases() -> list[dict]:
    lc_target = _make_meta(10, "LC", "10", "2010-05-10", data_publicacao="2010-05-11")
    lc_rep1 = _make_meta(20, "LC", "20", "2015-03-01", data_publicacao="2015-03-02")
    lc_rep2 = _make_meta(30, "LC", "30", "2018-06-15", data_publicacao="2018-06-16")
    lc_rep_same_day = _make_meta(31, "LC", "31", "2015-03-01", data_publicacao="2015-03-02")

    lc_well_parsed = _make_meta(40, "LC", "40", "2020-03-01", data_publicacao="2020-03-02")
    text_well_parsed = (
        "Art. 1º Primeira regra.\n"
        "Art. 2º Segunda regra.\n"
        "Art. 3º Esta lei entra em vigor na data de sua publicação.\n"
    )

    lo_future_target = _make_meta(50, "LO", "5400", "2022-01-20", data_publicacao="2022-01-21")
    lo_past_target = _make_meta(51, "LO", "4900", "2017-01-20", data_publicacao="2017-01-21")

    return [
        {
            "name": "revogacao_duplicada",
            "categoria": "revogacao_duplicada",
            "lean_token": "BrLaw.Evidencia.RevogacaoDuplicadaConfere",
            "bad": [
                (lc_target, "Art. 1º Norma base.\n"),
                (lc_rep1, "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n"),
                (lc_rep2, "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n"),
            ],
            "clean": [
                [
                    (lc_target, "Art. 1º Norma base.\n"),
                    (lc_rep1, "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n"),
                    (lc_rep2, "Art. 1º Disposição sem nova revogação.\n"),
                ],
                [
                    (lc_target, "Art. 1º Norma base.\n"),
                    (lc_rep1, "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n"),
                    (lc_rep_same_day, "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n"),
                ],
                [
                    (lc_target, "Art. 1º Norma base.\n"),
                    (
                        lc_rep1,
                        "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n"
                        "Art. 2º Fica revogada a Lei Complementar nº 10/2010.\n",
                    ),
                ],
            ],
            "expect": {
                "norma_origem": "LC 30/2018",
                "norma_alvo": "LC 10/2010",
                "payload_subset": {"primeira": 20150301, "segunda": 20180615, "base_data": "sancaoCatalogo"},
            },
        },
        {
            "name": "publicacao_anterior_sancao",
            "categoria": "publicacao_anterior_sancao",
            "lean_token": "BrLaw.Evidencia.PublicacaoAnteriorSancaoExtraidaConfere",
            "bad": [
                (
                    _make_meta(100, "LO", "100", "2018-06-15", data_publicacao="2018-06-10"),
                    "Art. 1º Regra.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(100, "LO", "100", "2018-06-15", data_publicacao="2018-06-15"),
                        "Art. 1º Regra.\n",
                    )
                ],
                [
                    (
                        _make_meta(100, "LO", "100", "2018-06-15", data_publicacao=None),
                        "Art. 1º Regra.\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LO 100/2018",
                "payload": {"data_sancao": 20180615, "data_publicacao": 20180610},
            },
        },
        {
            "name": "vigencia_anterior_sancao",
            "categoria": "vigencia_anterior_sancao",
            "lean_token": "BrLaw.Evidencia.VigenciaAnteriorSancaoExtraidaConfere",
            "bad": [
                (
                    _make_meta(105, "LO", "105", "2016-02-18", data_publicacao=None),
                    (
                        "Art. 1º Regra.\n"
                        "Art. 2º Esta Lei entrará em vigor em 1º de fevereiro de 2016.\n"
                        "Gabinete do Prefeito, em 18 de fevereiro de 2016.\n"
                    ),
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(105, "LO", "105", "2013-05-11", data_publicacao=None),
                        (
                            "Art. 1º Regra.\n"
                            "Art. 2º Esta Lei entra em vigor no dia 1º de maio de 2013.\n"
                            "Gabinete do Prefeito, em 22 de abril de 2013.\n"
                        ),
                    )
                ],
                [
                    (
                        _make_meta(105, "LO", "105", "2016-02-18", data_publicacao=None),
                        (
                            "Art. 1º Regra.\n"
                            "Art. 2º Esta Lei entra em vigor na data de sua publicação, "
                            "retroagindo seus efeitos a 1º de fevereiro de 2016.\n"
                            "Gabinete do Prefeito, em 18 de fevereiro de 2016.\n"
                        ),
                    )
                ],
                [
                    (
                        _make_meta(105, "LO", "105", "2016-02-18", data_publicacao=None),
                        (
                            "Art. 1º Regra.\n"
                            "Art. 2º Esta Lei entrará em vigor em 1º de fevereiro de 2016, "
                            "com efeitos retroativos.\n"
                            "Gabinete do Prefeito, em 18 de fevereiro de 2016.\n"
                        ),
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LO 105/2016",
                "payload": {
                    "data_vigencia": 20160201,
                    "data_sancao_catalogo": 20160218,
                    "data_assinatura_texto": 20160218,
                    "declara_retroatividade": False,
                },
            },
        },
        {
            "name": "clausula_revogacao_generica",
            "categoria": "clausula_revogacao_generica",
            "lean_token": "BrLaw.Evidencia.ClausulaRevogacaoGenericaConfere",
            "bad": [
                (
                    _make_meta(101, "LO", "101", "2001-04-27", data_publicacao="2001-04-28"),
                    "Art. 1º Disposição.\nArt. 2º Revogam-se as disposições em contrário.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(101, "LO", "101", "2001-04-26", data_publicacao="2001-04-27"),
                        "Art. 1º Disposição.\nArt. 2º Revogam-se as disposições em contrário.\n",
                    )
                ],
                [
                    (
                        _make_meta(101, "LO", "101", "2001-04-27", data_publicacao="2001-04-28"),
                        "Art. 1º Disposição.\nArt. 2º Esta lei entra em vigor na data de sua publicação.\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LO 101/2001",
                "payload": {"data_norma": 20010427},
            },
        },
        {
            "name": "anterioridade_e_irretroatividade_tributaria",
            "categoria": "anterioridade_e_irretroatividade_tributaria",
            "lean_token": "BrLaw.Evidencia.AnterioridadeTributariaConfere",
            "bad": [
                (
                    _make_meta(
                        102,
                        "LC",
                        "102",
                        "2019-10-15",
                        data_publicacao="2019-10-16",
                        ementa="Institui a taxa de fiscalização municipal.",
                    ),
                    "Art. 1º Fica instituída a taxa de fiscalização municipal no valor de R$ 100,00.\n"
                    "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            102,
                            "LC",
                            "102",
                            "2019-09-01",
                            data_publicacao="2019-09-02",
                            ementa="Institui a taxa de fiscalização municipal.",
                        ),
                        "Art. 1º Fica instituída a taxa de fiscalização municipal no valor de R$ 100,00.\n"
                        "Art. 2º Esta Lei entra em vigor em 1º de janeiro de 2020.\n",
                    )
                ],
                [
                    (
                        _make_meta(
                            102,
                            "LO",
                            "102",
                            "2015-12-23",
                            data_publicacao="2015-12-23",
                            ementa="Atualiza a Planta Genérica de Valores do IPTU.",
                        ),
                        "Art. 1º Fica atualizada a base de cálculo do IPTU conforme a Planta Genérica de Valores.\n"
                        "Art. 2º Esta Lei entra em vigor em 1º de janeiro de 2016.\n",
                    )
                ],
                [
                    (
                        _make_meta(
                            102,
                            "LC",
                            "102",
                            "2020-12-08",
                            data_publicacao="2020-12-10",
                            ementa="Concede isenção da taxa de licença de publicidade.",
                        ),
                        "Art. 1º Fica concedida isenção da taxa de licença de publicidade; a taxa não se aplica às entidades beneficentes.\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LC 102/2019",
                "payload_subset": {
                    "publicacao": [2019, 10, 16],
                    "efeitos": [2019, 10, 16],
                    "especie": "taxa",
                    "onera_contribuinte": True,
                },
            },
        },
        {
            "name": "hierarquia_normativa_revogacao",
            "categoria": "hierarquia_normativa",
            "lean_token": "BrLaw.Regras.podeAlterar",
            "bad": [
                (lc_target, "Art. 1º Norma complementar.\n"),
                (
                    _make_meta(200, "LO", "200", "2018-06-15", data_publicacao="2018-06-16"),
                    "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n",
                ),
            ],
            "clean": [
                [
                    (lc_target, "Art. 1º Norma complementar.\n"),
                    (
                        _make_meta(200, "LC", "200", "2018-06-15", data_publicacao="2018-06-16"),
                        "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LO 200/2018",
                "norma_alvo": "LC 10/2010",
                "detalhe_contains": "revogar",
                "payload": {"origem": "leiOrdinaria", "alvo": "leiComplementar"},
            },
        },
        {
            "name": "hierarquia_normativa_alteracao",
            "categoria": "hierarquia_normativa",
            "lean_token": "BrLaw.Regras.podeAlterar",
            "bad": [
                (lc_target, "Art. 1º Norma complementar.\n"),
                (
                    _make_meta(201, "LO", "201", "2018-06-15", data_publicacao="2018-06-16"),
                    "Art. 1º Altera a Lei Complementar nº 10/2010.\n",
                ),
            ],
            "clean": [
                [
                    (lc_target, "Art. 1º Norma complementar.\n"),
                    (
                        _make_meta(201, "LC", "201", "2018-06-15", data_publicacao="2018-06-16"),
                        "Art. 1º Altera a Lei Complementar nº 10/2010.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LO 201/2018",
                "norma_alvo": "LC 10/2010",
                "detalhe_contains": "alterar",
                "payload": {"origem": "leiOrdinaria", "alvo": "leiComplementar"},
            },
        },
        {
            "name": "paragrafo_unico_com_numerado",
            "categoria": "paragrafo_unico_com_numerado",
            "lean_token": "BrLaw.Evidencia.CoexistenciaParagrafoUnicoConfere",
            "bad": [
                (
                    _make_meta(300, "LO", "300", "2020-04-10", data_publicacao="2020-04-11"),
                    "Art. 1º Regra geral.\nParágrafo único. Detalhe único.\n§ 1º Primeiro parágrafo.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(300, "LO", "300", "2020-04-10", data_publicacao="2020-04-11"),
                        "Art. 1º Regra geral.\nParágrafo único. Detalhe único.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 300/2020",
                "artigo": 100,
                "payload": {"paragrafos": [1, 100]},
            },
        },
        {
            "name": "credito_adicional_soma_incorreta",
            "categoria": "credito_adicional_soma_incorreta",
            "lean_token": "BrLaw.Evidencia.CreditoAdicionalSomaIncorretaExtraidaConfere",
            "bad": [
                (
                    _make_meta(400, "LO", "400", "2020-05-10", data_publicacao="2020-05-11"),
                    "Art. 1º Fica aberto crédito adicional suplementar no valor de R$ 100.000,00:\n"
                    "3.3.90.30.0000 - Material de Consumo R$ 40.000,00\n"
                    "3.3.90.39.0000 - Serviços R$ 50.000,00\n"
                    "TOTAL R$ 100.000,00\n"
                    "Art. 2º Vigência.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(400, "LO", "400", "2020-05-10", data_publicacao="2020-05-11"),
                        "Art. 1º Fica aberto crédito adicional suplementar no valor de R$ 100.000,00:\n"
                        "3.3.90.30.0000 - Material de Consumo R$ 40.000,00\n"
                        "3.3.90.39.0000 - Serviços R$ 60.000,00\n"
                        "TOTAL R$ 100.000,00\n"
                        "Art. 2º Vigência.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 400/2020",
                "payload": {"declarado": 10000000, "parcelas": [4000000, 5000000]},
            },
        },
        {
            "name": "credito_adicional_sem_fonte_ou_ilimitado",
            "categoria": "credito_adicional_sem_fonte_ou_ilimitado",
            "lean_token": "BrLaw.Regras.creditoIlegal",
            "bad": [
                (
                    _make_meta(401, "LO", "401", "2020-05-10", data_publicacao="2020-05-11"),
                    "Art. 1º Fica o Poder Executivo autorizado a abrir créditos suplementares para "
                    "atender às despesas decorrentes da implantação deste Plano.\n"
                    "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(401, "LO", "401", "2020-05-10", data_publicacao="2020-05-11"),
                        "Art. 1º Fica o Poder Executivo autorizado a abrir crédito adicional "
                        "suplementar no valor de até R$ 100.000,00 (cem mil reais).\n"
                        "Art. 2º Servirá de recurso para a cobertura do crédito de que trata o "
                        "artigo anterior, na forma do art. 43, § 1º, inciso III, da Lei Federal "
                        "nº 4.320/1964, a redução parcial da seguinte dotação:\n"
                        "3.3.90.30.0000 - Material de Consumo R$ 100.000,00\n"
                        "Art. 3º Esta Lei entra em vigor na data de sua publicação.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 401/2020",
                "payload": {
                    "eh_loa": False,
                    "eh_extraordinario": False,
                    "teto_centavos": None,
                    "fonte": "ausente",
                    "cobertura_centavos": None,
                },
            },
        },
        {
            "name": "numeral_extenso_divergente",
            "categoria": "numeral_extenso_divergente",
            "lean_token": "BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere",
            "bad": [
                (
                    _make_meta(450, "LO", "450", "2023-08-10", data_publicacao="2023-08-11"),
                    "Art. 1º Fica autorizado o repasse de R$ 1.500,00 (dois mil reais).\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(450, "LO", "450", "2023-08-10", data_publicacao="2023-08-11"),
                        "Art. 1º Fica autorizado o repasse de R$ 1.500,00 (um mil e quinhentos reais).\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 450/2023",
                "payload_subset": {
                    "unidade": "centavos",
                    "numerico": 150000,
                    "por_extenso": 200000,
                },
            },
        },
        {
            "name": "numeracao_duplicada",
            "categoria": "numeracao_duplicada",
            "lean_token": "BrLaw.Evidencia.DuplicadoExtraidoConfere",
            "bad": [
                (
                    _make_meta(500, "LO", "500", "2021-07-01", data_publicacao="2021-07-02"),
                    "Art. 1º Primeira disposição.\n"
                    "Art. 2º Segunda disposição inicial.\n"
                    "Art. 2º Segunda disposição repetida com outro texto.\n"
                    "Art. 3º Terceira disposição.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(500, "LO", "500", "2021-07-01", data_publicacao="2021-07-02"),
                        "Art. 1º Primeira disposição.\n"
                        "Art. 2º Segunda disposição inicial.\n"
                        "Art. 3º Terceira disposição.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 500/2021",
                "artigo": 200,
                "payload_subset": {"duplicados": [200]},
            },
        },
        {
            "name": "data_impossivel",
            "categoria": "data_impossivel",
            "lean_token": "BrLaw.Evidencia.DataExtraidaConfere",
            "bad": [
                (
                    _make_meta(600, "LO", "600", "2024-03-01", data_publicacao="2024-03-02"),
                    "Art. 1º O relatório será entregue até 31 de abril de 2024.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(600, "LO", "600", "2024-03-01", data_publicacao="2024-03-02"),
                        "Art. 1º O relatório será entregue até 30 de abril de 2024.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 600/2024",
                "payload": {"dia": 31, "mes": 4, "ano": 2024},
            },
        },
        {
            "name": "prazo_vencido_na_publicacao",
            "categoria": "prazo_vencido_na_publicacao",
            "lean_token": "BrLaw.Evidencia.PrazoVencidoExtraidoConfere",
            "bad": [
                (
                    _make_meta(700, "LO", "700", "2024-05-10", data_publicacao="2024-05-11"),
                    "Art. 1º O conselho deverá apresentar até 10 de maio de 2024.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(700, "LO", "700", "2024-05-10", data_publicacao="2024-05-10"),
                        "Art. 1º O conselho deverá apresentar até 10 de maio de 2024.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 700/2024",
                "payload": {"prazo": 20240510, "publicacao": 20240511},
            },
        },
        {
            "name": "palavra_repetida",
            "categoria": "palavra_repetida",
            "lean_token": "BrLaw.Evidencia.PalavraRepetidaExtraidaConfere",
            "bad": [
                (
                    _make_meta(800, "LO", "800", "2024-06-01", data_publicacao="2024-06-02"),
                    "Art. 1º O conselho conselho deliberará mensalmente.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(800, "LO", "800", "2024-06-01", data_publicacao="2024-06-02"),
                        "Art. 1º O conselho deliberará mensalmente.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 800/2024",
                "payload": {"palavras": ["conselho", "conselho"]},
            },
        },
        {
            "name": "remissao_futura",
            "categoria": "remissao_futura",
            "lean_token": "BrLaw.Evidencia.RemissaoFuturaConfere",
            "bad": [
                (
                    _make_meta(900, "LO", "900", "2018-06-15", data_publicacao="2018-06-16"),
                    "Art. 1º Aplica-se a Lei nº 5400/2022.\n",
                ),
                (lo_future_target, "Art. 1º Norma posterior.\n"),
            ],
            "clean": [
                [
                    (
                        _make_meta(900, "LO", "900", "2018-06-15", data_publicacao="2018-06-16"),
                        "Art. 1º Aplica-se a Lei nº 4900/2017.\n",
                    ),
                    (lo_past_target, "Art. 1º Norma anterior.\n"),
                ]
            ],
            "expect": {
                "norma_origem": "LO 900/2018",
                "norma_alvo": "LO 5400/2022",
                "payload_subset": {"data_origem": 20180615, "data_alvo": 20220120},
            },
        },
        {
            "name": "remissao_norma_revogada",
            "categoria": "remissao_norma_revogada",
            "lean_token": "BrLaw.Evidencia.RemissaoNormaRevogadaConfere",
            "bad": [
                (lc_target, "Art. 1º Norma antiga.\n"),
                (lc_rep1, "Art. 1º Fica revogada, na íntegra, a Lei Complementar nº 10/2010.\n"),
                (
                    _make_meta(910, "LC", "910", "2020-08-10", data_publicacao="2020-08-11"),
                    "Art. 1º Aplica-se o art. 1º da Lei Complementar nº 10/2010.\n",
                ),
            ],
            "clean": [
                [
                    (lc_target, "Art. 1º Norma vigente.\n"),
                    (lc_rep1, "Art. 1º Sem revogação.\n"),
                    (
                        _make_meta(910, "LC", "910", "2020-08-10", data_publicacao="2020-08-11"),
                        "Art. 1º Aplica-se o art. 1º da Lei Complementar nº 10/2010.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 910/2020",
                "norma_alvo": "LC 10/2010",
                "payload_subset": {"revogada": True, "esperado": "normaRevogada"},
            },
        },
        {
            "name": "remissao_artigo_inexistente_out_of_bounds",
            "categoria": "remissao_artigo_inexistente",
            "lean_token": ".artigoInexistente",
            "bad": [
                (lc_well_parsed, text_well_parsed),
                (
                    _make_meta(920, "LC", "920", "2024-06-15", data_publicacao="2024-06-16"),
                    "Art. 1º Aplica-se o art. 99 da Lei Complementar nº 40/2020.\n",
                ),
            ],
            "clean": [
                [
                    (lc_well_parsed, text_well_parsed),
                    (
                        _make_meta(920, "LC", "920", "2024-06-15", data_publicacao="2024-06-16"),
                        "Art. 1º Aplica-se o art. 3º da Lei Complementar nº 40/2020.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 920/2024",
                "norma_alvo": "LC 40/2020",
                "artigo": 9900,
                "payload_subset": {"esperado": "artigoInexistente"},
            },
        },
        {
            "name": "remissao_artigo_inexistente_missing_suffix",
            "categoria": "remissao_artigo_inexistente",
            "lean_token": ".artigoInexistente",
            "bad": [
                (lc_well_parsed, text_well_parsed),
                (
                    _make_meta(921, "LC", "921", "2024-06-15", data_publicacao="2024-06-16"),
                    "Art. 1º Aplica-se o art. 2º-A da Lei Complementar nº 40/2020.\n",
                ),
            ],
            "clean": [
                [
                    (lc_well_parsed, text_well_parsed),
                    (
                        _make_meta(921, "LC", "921", "2024-06-15", data_publicacao="2024-06-16"),
                        "Art. 1º Aplica-se o art. 2º da Lei Complementar nº 40/2020.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 921/2024",
                "norma_alvo": "LC 40/2020",
                "artigo": 201,
                "payload_subset": {"esperado": "artigoInexistente"},
            },
        },
        {
            "name": "remissao_artigo_revogado_inline_marker",
            "categoria": "remissao_artigo_revogado",
            "lean_token": ".artigoRevogado",
            "bad": [
                (
                    lc_target,
                    "Art. 1º Primeira regra.\n"
                    "Art. 2º (Revogado)\n"
                    "Art. 3º Esta lei entra em vigor na data de sua publicação.\n",
                ),
                (
                    _make_meta(930, "LC", "930", "2024-06-15", data_publicacao="2024-06-16"),
                    "Art. 1º Aplica-se o art. 2º da Lei Complementar nº 10/2010.\n",
                ),
            ],
            "clean": [
                [
                    (
                        lc_target,
                        "Art. 1º Primeira regra.\n"
                        "Art. 2º Segunda regra vigente.\n"
                        "Art. 3º Esta lei entra em vigor na data de sua publicação.\n",
                    ),
                    (
                        _make_meta(930, "LC", "930", "2024-06-15", data_publicacao="2024-06-16"),
                        "Art. 1º Aplica-se o art. 2º da Lei Complementar nº 10/2010.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 930/2024",
                "norma_alvo": "LC 10/2010",
                "artigo": 200,
                "payload_subset": {"esperado": "artigoRevogado"},
            },
        },
        {
            "name": "remissao_artigo_revogado_external_repeal",
            "categoria": "remissao_artigo_revogado",
            "lean_token": "BrLaw.Evidencia.RemissaoArtigoRevogadoConfere",
            "bad": [
                (
                    lc_target,
                    "Art. 1º Primeira regra.\n"
                    "Art. 2º Segunda regra.\n"
                    "Art. 3º Esta lei entra em vigor na data de sua publicação.\n",
                ),
                (lc_rep1, "Art. 1º Fica revogado o art. 2º da Lei Complementar nº 10/2010.\n"),
                (
                    _make_meta(931, "LC", "931", "2024-06-15", data_publicacao="2024-06-16"),
                    "Art. 1º Aplica-se o art. 2º da Lei Complementar nº 10/2010.\n",
                ),
            ],
            "clean": [
                [
                    (
                        lc_target,
                        "Art. 1º Primeira regra.\n"
                        "Art. 2º Segunda regra.\n"
                        "Art. 3º Esta lei entra em vigor na data de sua publicação.\n",
                    ),
                    (lc_rep1, "Art. 1º Disposição sem revogação de artigo.\n"),
                    (
                        _make_meta(931, "LC", "931", "2024-06-15", data_publicacao="2024-06-16"),
                        "Art. 1º Aplica-se o art. 2º da Lei Complementar nº 10/2010.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 931/2024",
                "norma_alvo": "LC 10/2010",
                "artigo": 200,
                "payload_subset": {"esperado": "artigoRevogado"},
            },
        },
        {
            "name": "remissao_dispositivo_duplicado",
            "categoria": "remissao_dispositivo_duplicado",
            "lean_token": "BrLaw.Evidencia.RemissaoDispositivoDuplicadoConfere",
            "bad": [
                (
                    _make_meta(935, "LO", "935", "2024-06-15", data_publicacao="2024-06-16"),
                    "Art. 1º Aplica-se o disposto no art. 2º desta Lei.\n"
                    "Art. 2º Primeira regra.\n"
                    "Art. 2º Segunda regra.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(935, "LO", "935", "2024-06-15", data_publicacao="2024-06-16"),
                        "Art. 1º Aplica-se o disposto no art. 2º desta Lei.\n"
                        "Art. 2º Primeira regra.\n"
                        "Art. 3º Segunda regra.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 935/2024",
                "norma_alvo": "LO 935/2024",
                "payload_subset": {"modo": "interna_explicita"},
            },
        },
        {
            "name": "formatacao_artigo_lc95",
            "categoria": "formatacao_artigo_lc95",
            "lean_token": "BrLaw.Evidencia.ArtigoFormatacaoLC95Confere",
            "bad": [
                (
                    _make_meta(940, "LO", "940", "2020-06-01", data_publicacao="2020-06-02"),
                    "Art. 1º Um.\nArt. 10º Dez com ordinal indevido.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(940, "LO", "940", "2020-06-01", data_publicacao="2020-06-02"),
                        "Art. 1º Um.\nArt. 10. Dez com cardinal correto.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 940/2020",
                "payload": {
                    "numero": 10,
                    "usa_prefixo_art": True,
                    "usa_ordinal": True,
                    "data_sancao": 20200601,
                },
            },
        },
        {
            "name": "salto_numeracao_artigo",
            "categoria": "salto_numeracao_artigo",
            "lean_token": "BrLaw.Evidencia.SaltoExtraidoConfere",
            "bad": [
                (
                    _make_meta(941, "LO", "941", "2020-06-01", data_publicacao="2020-06-02"),
                    "Art. 1º Primeiro.\nArt. 2º Segundo.\nArt. 4º Quarto.\nArt. 5º Esta lei entra em vigor na data de sua publicação.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(941, "LO", "941", "2020-06-01", data_publicacao="2020-06-02"),
                        "Art. 1º Primeiro.\nArt. 2º Segundo.\nArt. 3º Terceiro.\nArt. 4º Esta lei entra em vigor na data de sua publicação.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 941/2020",
                "payload_subset": {"anterior": 200, "posterior": 400},
            },
        },
        {
            "name": "paragrafo_unico_numerado",
            "categoria": "paragrafo_unico_numerado",
            "lean_token": "BrLaw.Evidencia.ParagrafoUnicoNumeradoConfere",
            "bad": [
                (
                    _make_meta(942, "LO", "942", "2020-06-01", data_publicacao="2020-06-02"),
                    "Art. 1º Regra.\n§ 1º Único parágrafo numerado.\nArt. 2º Vigência.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(942, "LO", "942", "2020-06-01", data_publicacao="2020-06-02"),
                        "Art. 1º Regra.\nParágrafo único. Único parágrafo correto.\nArt. 2º Vigência.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 942/2020",
                "artigo": 100,
                "payload": {"ativos": [100], "revogados": []},
            },
        },
        {
            "name": "paragrafo_duplicado",
            "categoria": "paragrafo_duplicado",
            "lean_token": "BrLaw.Evidencia.DuplicadoExtraidoConfere",
            "bad": [
                (
                    _make_meta(943, "LO", "943", "2020-06-01", data_publicacao="2020-06-02"),
                    "Art. 1º Regra.\n§ 1º Primeiro.\n§ 2º Segundo A.\n§ 2º Segundo B.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(943, "LO", "943", "2020-06-01", data_publicacao="2020-06-02"),
                        "Art. 1º Regra.\n§ 1º Primeiro.\n§ 2º Segundo.\n§ 3º Terceiro.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 943/2020",
                "artigo": 100,
                "payload_subset": {"duplicados": [200]},
            },
        },
        {
            "name": "salto_numeracao_paragrafo",
            "categoria": "salto_numeracao_paragrafo",
            "lean_token": "BrLaw.Evidencia.SaltoExtraidoConfere",
            "bad": [
                (
                    _make_meta(944, "LO", "944", "2020-06-01", data_publicacao="2020-06-02"),
                    "Art. 1º Regra.\n§ 1º Primeiro.\n§ 3º Terceiro.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(944, "LO", "944", "2020-06-01", data_publicacao="2020-06-02"),
                        "Art. 1º Regra.\n§ 1º Primeiro.\n§ 2º Segundo.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 944/2020",
                "artigo": 100,
                "payload_subset": {"anterior": 100, "posterior": 300},
            },
        },
        {
            "name": "inciso_duplicado",
            "categoria": "inciso_duplicado",
            "lean_token": "BrLaw.Evidencia.DuplicadoExtraidoConfere",
            "bad": [
                (
                    _make_meta(945, "LO", "945", "2020-06-01", data_publicacao="2020-06-02"),
                    "Art. 1º Regra:\nI - primeiro;\nII - segundo A;\nII - segundo B.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(945, "LO", "945", "2020-06-01", data_publicacao="2020-06-02"),
                        "Art. 1º Regra:\nI - primeiro;\nII - segundo;\nIII - terceiro.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 945/2020",
                "artigo": 100,
                "payload_subset": {"duplicados": [200]},
            },
        },
        {
            "name": "salto_numeracao_inciso",
            "categoria": "salto_numeracao_inciso",
            "lean_token": "BrLaw.Evidencia.SaltoExtraidoConfere",
            "bad": [
                (
                    _make_meta(946, "LO", "946", "2020-06-01", data_publicacao="2020-06-02"),
                    "Art. 1º Regra:\nI - primeiro;\nIII - terceiro.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(946, "LO", "946", "2020-06-01", data_publicacao="2020-06-02"),
                        "Art. 1º Regra:\nI - primeiro;\nII - segundo.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 946/2020",
                "artigo": 100,
                "payload_subset": {"anterior": 100, "posterior": 300},
            },
        },
        {
            "name": "alinea_duplicada",
            "categoria": "alinea_duplicada",
            "lean_token": "BrLaw.Evidencia.DuplicadoExtraidoConfere",
            "bad": [
                (
                    _make_meta(947, "LO", "947", "2020-06-01", data_publicacao="2020-06-02"),
                    "Art. 1º Regra:\nI - primeiro:\na) item A;\nb) item B1;\nb) item B2.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(947, "LO", "947", "2020-06-01", data_publicacao="2020-06-02"),
                        "Art. 1º Regra:\nI - primeiro:\na) item A;\nb) item B;\nc) item C.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 947/2020",
                "artigo": 100,
                "payload_subset": {"duplicados": [200]},
            },
        },
        {
            "name": "salto_numeracao_alinea",
            "categoria": "salto_numeracao_alinea",
            "lean_token": "BrLaw.Evidencia.SaltoExtraidoConfere",
            "bad": [
                (
                    _make_meta(948, "LO", "948", "2020-06-01", data_publicacao="2020-06-02"),
                    "Art. 1º Regra:\nI - primeiro:\na) item A;\nc) item C.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(948, "LO", "948", "2020-06-01", data_publicacao="2020-06-02"),
                        "Art. 1º Regra:\nI - primeiro:\na) item A;\nb) item B.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 948/2020",
                "artigo": 100,
                "payload_subset": {"anterior": 100, "posterior": 300},
            },
        },
        {
            "name": "multa_faixa_invertida",
            "categoria": "multa_faixa_invertida",
            "lean_token": "BrLaw.Evidencia.FaixaMultaInvertidaExtraidaConfere",
            "bad": [
                (
                    _make_meta(949, "LC", "949", "2020-06-01", data_publicacao="2020-06-02"),
                    "Art. 1º Pela infração ao art. 1º desta Lei, aplicável ao proprietário, multa de 80 a 30 UFM.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(949, "LC", "949", "2020-06-01", data_publicacao="2020-06-02"),
                        "Art. 1º Pela infração ao art. 1º desta Lei, aplicável ao proprietário, multa de 30 a 80 UFM.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LC 949/2020",
                "artigo": 100,
                "payload_subset": {"min_value": 8000, "max_value": 3000},
            },
        },
        {
            "name": "multa_faixas_incompativeis",
            "categoria": "multa_faixas_incompativeis",
            "lean_token": "BrLaw.Regras.faixasCompativeis 1000 2000 3000 6000 = false",
            "bad": [
                (
                    _make_meta(950, "LC", "950", "2020-06-01", data_publicacao="2020-06-02"),
                    "Art. 5º Proibição geral.\nParágrafo único. Pela infração ao art. 5º desta Lei, aplicável ao proprietário, multa de 10 a 20 UFM.\n",
                ),
                (
                    _make_meta(951, "LC", "951", "2021-06-01", data_publicacao="2021-06-02"),
                    "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 950/2020, aplicável ao proprietário, multa de 30 a 60 UFM.\n",
                ),
            ],
            "clean": [
                [
                    (
                        _make_meta(950, "LC", "950", "2020-06-01", data_publicacao="2020-06-02"),
                        "Art. 5º Proibição geral.\nParágrafo único. Pela infração ao art. 5º desta Lei, aplicável ao proprietário, multa de 10 a 20 UFM.\n",
                    ),
                    (
                        _make_meta(951, "LC", "951", "2021-06-01", data_publicacao="2021-06-02"),
                        "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 950/2020, aplicável ao proprietário, multa de 20 a 25 UFM.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 950/2020",
                "payload_subset": {"lo1": 1000, "hi1": 2000, "lo2": 3000, "hi2": 6000},
            },
        },
        {
            "name": "colisao_normativa_simultanea_mesma_data",
            "categoria": "colisao_normativa_simultanea",
            "lean_token": "BrLaw.Regras.colisaoMesmaData",
            "bad": [
                (lc_target, "Art. 10. Dispositivo original.\n"),
                (
                    _make_meta(960, "LO", "5251", "2021-06-29", data_publicacao="2021-06-29"),
                    "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                    "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                ),
                (
                    _make_meta(961, "LC", "129", "2021-06-29", data_publicacao="2021-06-29"),
                    "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                    "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                ),
            ],
            "clean": [
                # Same effective date, different articles -> no collision
                [
                    (lc_target, "Art. 10. Original.\nArt. 11. Original.\n"),
                    (
                        _make_meta(960, "LC", "128", "2021-06-29", data_publicacao="2021-06-29"),
                        "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                    (
                        _make_meta(961, "LC", "129", "2021-06-29", data_publicacao="2021-06-29"),
                        "Art. 1º Fica alterado o art. 11 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                ],
                # Same sanction date, different publication/effective dates -> chronological succession (LINDB)
                [
                    (lc_target, "Art. 10. Original.\n"),
                    (
                        _make_meta(960, "LC", "128", "2021-06-29", data_publicacao="2021-06-29"),
                        "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                    (
                        _make_meta(961, "LC", "129", "2021-06-29", data_publicacao="2021-06-30"),
                        "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                ],
                # Same effective date, same article, but second norm expressly repeals the first
                [
                    (lc_target, "Art. 10. Original.\n"),
                    (
                        _make_meta(960, "LC", "128", "2021-06-29", data_publicacao="2021-06-29"),
                        "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                    (
                        _make_meta(961, "LC", "129", "2021-06-29", data_publicacao="2021-06-29"),
                        "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Fica revogada a Lei Complementar nº 128/2021.\n"
                        "Art. 3º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                ],
                # Same effective date, disjoint plural alíneas under the same inciso -> no collision
                [
                    (lc_target, "Art. 10. Original.\n"),
                    (
                        _make_meta(960, "LC", "128", "2021-06-29", data_publicacao="2021-06-29"),
                        "Art. 1º Ficam alteradas as alíneas a e b do inciso III do art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                    (
                        _make_meta(961, "LC", "129", "2021-06-29", data_publicacao="2021-06-29"),
                        "Art. 1º Ficam alteradas as alíneas c e d do inciso III do art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                ],
            ],
            "expect": {
                "norma_origem": "LO 5251/2021",
                "norma_alvo": "LC 10/2010",
                "payload_subset": {"modo": "mesma_data"},
            },
        },
        {
            "name": "colisao_normativa_simultanea_mesmo_ato",
            "categoria": "colisao_normativa_simultanea",
            "lean_token": "BrLaw.Regras.autocontradicaoMesmoAto",
            "bad": [
                (lc_target, "Art. 10. Dispositivo original.\n"),
                (
                    _make_meta(962, "LC", "130", "2021-07-01", data_publicacao="2021-07-02"),
                    "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                    "Art. 2º Fica revogado o art. 10 da Lei Complementar nº 10/2010.\n",
                ),
            ],
            "clean": [
                # Alter caput of art. 10 and repeal inciso III of art. 10 -> distinct structural levels
                [
                    (lc_target, "Art. 10. Dispositivo original.\n"),
                    (
                        _make_meta(962, "LC", "130", "2021-07-01", data_publicacao="2021-07-02"),
                        "Art. 1º Fica alterado o caput do art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Fica revogado o inciso III do art. 10 da Lei Complementar nº 10/2010.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 130/2021",
                "norma_alvo": "LC 10/2010",
                "payload_subset": {"modo": "mesmo_ato"},
            },
        },
        {
            "name": "quorum_insuficiente",
            "categoria": "quorum_insuficiente",
            "lean_token": "BrLaw.Quorum.QuorumInsuficienteConfere",
            "quorum_config": {"membros": 13, "regras_por_tipo": {"LC": "maioriaAbsoluta"}},
            "votacoes_bad": [
                {
                    "id": 8101,
                    "materia": 9801,
                    "numero_votos_sim": 6,
                    "numero_votos_nao": 5,
                    "numero_votos_abstencoes": 1,
                    "resultado_nome": "Aprovado",
                    "resultado_natureza": "A",
                }
            ],
            "votacoes_clean": [
                [
                    {
                        "id": 8102,
                        "materia": 9801,
                        "numero_votos_sim": 7,
                        "numero_votos_nao": 5,
                        "numero_votos_abstencoes": 1,
                        "resultado_nome": "Aprovado",
                        "resultado_natureza": "A",
                    }
                ]
            ],
            "bad": [
                (
                    _make_meta(952, "LC", "952", "2024-06-01", data_publicacao="2024-06-02", materia_id=9801),
                    "Art. 1º Disposição válida.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(952, "LC", "952", "2024-06-01", data_publicacao="2024-06-02", materia_id=9801),
                        "Art. 1º Disposição válida.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LC 952/2024",
                "payload_subset": {"regra": "maioriaAbsoluta", "membros": 13, "sim": 6, "nao": 5, "abstencoes": 1},
            },
        },
        {
            "name": "despesa_pessoal_periodo_eleitoral_lrf",
            "categoria": "despesa_pessoal_periodo_eleitoral_lrf",
            "lean_token": "BrLaw.Evidencia.DespesaPessoalPeriodoEleitoralLrfConfere",
            "bad": [
                (
                    _make_meta(953, "LO", "953", "2016-07-15", ementa="Fixa subsídios do Prefeito."),
                    "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                    "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.000,00.\n"
                    "Gabinete, em 15 de julho de 2016.\n",
                ),
                (
                    _make_meta(954, "LO", "954", "2020-10-08", ementa="Define os subsídios do Prefeito."),
                    "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                    "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.535,60.\n"
                    "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2021.\n"
                    "Gabinete, em 08 de outubro de 2020.\n",
                ),
            ],
            "clean": [
                [
                    (
                        _make_meta(953, "LO", "953", "2016-07-15", ementa="Fixa subsídios do Prefeito."),
                        "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                        "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.000,00.\n"
                        "Gabinete, em 15 de julho de 2016.\n",
                    ),
                    (
                        _make_meta(954, "LO", "954", "2020-10-08", ementa="Define os subsídios do Prefeito."),
                        "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                        "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 25.000,00.\n"
                        "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2021.\n"
                        "Gabinete, em 08 de outubro de 2020.\n",
                    ),
                ],
                [
                    (
                        _make_meta(953, "LO", "953", "2016-07-15", ementa="Fixa subsídios do Prefeito."),
                        "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                        "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.000,00.\n"
                        "Gabinete, em 15 de julho de 2016.\n",
                    ),
                    (
                        _make_meta(954, "LO", "954", "2020-10-08", ementa="Define os subsídios do Prefeito."),
                        "PROJETO DE LEI nº 101/2020.\n"
                        "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.535,60.\n",
                    ),
                ],
            ],
            "expect": {
                "norma_origem": "LO 954/2020",
                "norma_alvo": "LO 953/2016",
                "payload_subset": {
                    "cargo": "prefeito",
                    "data_sancao": 20201008,
                    "data_eficacia": 20210101,
                    "valor_anterior": 2600000,
                    "valor_novo": 2653560,
                    "regime": "pos_lc173",
                },
            },
        },
        {
            "name": "vinculacao_salario_minimo",
            "categoria": "vinculacao_salario_minimo",
            "lean_token": "BrLaw.Evidencia.VinculacaoSalarioMinimoConfere",
            "bad": [
                (
                    _make_meta(953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"),
                    "Art. 1º Fica instituída bolsa de estágio estipulada em valor equivalente a 85% (oitenta e cinco por cento) do salário mínimo nacional vigente.\n",
                )
            ],
            "clean": [
                # Pre-CF/88 law (1988-10-04) is excluded from post-CF/88 prohibition
                [
                    (
                        _make_meta(953, "LO", "953", "1988-10-04", data_publicacao="1988-10-05"),
                        "Art. 1º Fica instituída bolsa de estágio no valor de 85% do salário mínimo vigente.\n",
                    )
                ],
                # Constitutional income / poverty eligibility criterion
                [
                    (
                        _make_meta(953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"),
                        "Art. 1º Terão direito à isenção de taxa as famílias com renda familiar mensal de até 3 (três) salários mínimos.\n",
                    )
                ],
                # Constitutional minimum-wage salary floor guarantee
                [
                    (
                        _make_meta(953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"),
                        "Art. 1º Nenhum servidor municipal perceberá vencimento inferior ao salário mínimo nacional.\n",
                    )
                ],
                # Constitutional RPV ceiling (ADCT art. 87)
                [
                    (
                        _make_meta(953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"),
                        "Art. 1º Os débitos judiciais de até 10 (dez) salários mínimos serão pagos mediante Requisição de Pequeno Valor (RPV).\n",
                    )
                ],
                # Administrative fine in multiples of the minimum wage (permitted by STF Tema 1.244)
                [
                    (
                        _make_meta(953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"),
                        "Art. 1º A infração sujeita o infrator a multa de 5 (cinco) salários mínimos vigentes.\n",
                    )
                ],
                # Expressly negated minimum-wage indexation (including 'não tem como base de cálculo')
                [
                    (
                        _make_meta(953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"),
                        "Art. 1º O adicional de insalubridade não será calculado com base no salário mínimo.\n",
                    )
                ],
                [
                    (
                        _make_meta(953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"),
                        "Art. 1º O adicional de insalubridade não tem como base de cálculo o salário mínimo.\n",
                    )
                ],
                [
                    (
                        _make_meta(953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"),
                        "Art. 1º O auxílio será pago em valor fixo, sem qualquer vinculação ao salário mínimo.\n",
                    )
                ],
                # Valid non-SM municipal index (UFM)
                [
                    (
                        _make_meta(953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"),
                        "Art. 1º A infração sujeita o infrator a multa de 10 (dez) UFM.\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LO 953/2023",
                "artigo": 100,
                "payload": {
                    "data_norma": 20230316,
                    "uso": "indexadorAuxilioBolsaTaxa",
                    "multiplicador_bps": 8500,
                },
            },
        },
        {
            "name": "anexo_normativo_ausente",
            "categoria": "anexo_normativo_ausente",
            "lean_token": "AnexoNormativoAusenteConfere",
            "bad": [
                (
                    _make_meta(953, "LO", "953", "2024-06-10", data_publicacao="2024-06-11"),
                    "Art. 1º Os valores de diárias constam no Anexo I da presente Lei.\n"
                    "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                    "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 10 de junho de 2024.\n"
                    "FULANO DE TAL\nPrefeito\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(953, "LO", "953", "2024-06-10", data_publicacao="2024-06-11"),
                        "Art. 1º Os valores de diárias constam no Anexo I da presente Lei.\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                        "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 10 de junho de 2024.\n"
                        "FULANO DE TAL\nPrefeito\n\nANEXO I\nTABELA DE DIÁRIAS\n",
                    )
                ],
                [
                    (
                        _make_meta(953, "LO", "953", "2024-06-10", data_publicacao="2024-06-11"),
                        "Art. 1º Os valores de diárias constam no Anexo I da presente Lei.\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                        "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 10 de junho de 2024.\n"
                        "FULANO DE TAL\nPrefeito\n(Segue / Fls. 03)\n",
                    )
                ],
                [
                    (
                        _make_meta(953, "LO", "953", "2024-06-10", data_publicacao="2024-06-11"),
                        "Art. 1º Os valores seguem o Anexo I da Lei nº 4.320/1964.\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                        "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 10 de junho de 2024.\n"
                        "FULANO DE TAL\nPrefeito\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LO 953/2024",
                "artigo": 1,
                "detalhe_contains": "ANEXO I",
                "payload_subset": {"anexo": "ANEXO I"},
            },
        },
        {
            "name": "delegacao_decreto_reserva_legal",
            "categoria": "delegacao_decreto_reserva_legal",
            "lean_token": "DelegacaoDecretoReservaLegalConfere",
            "bad": [
                (
                    _make_meta(953, "LO", "953", "2023-10-05", data_publicacao="2023-10-10"),
                    "Art. 1º Disposição válida.\n"
                    "Art. 2º A fixação do valor da multa será definida pelo Poder Executivo através de Decreto.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(953, "LO", "953", "2023-10-05", data_publicacao="2023-10-10"),
                        "Art. 1º A infração sujeita o infrator à multa de 10 a 100 UFM.\n"
                        "Art. 2º O Poder Executivo regulamentará esta Lei por Decreto no prazo de 90 dias.\n",
                    )
                ],
                [
                    (
                        _make_meta(954, "LO", "954", "2023-10-05", data_publicacao="2023-10-10"),
                        "Art. 1º A atualização monetária da Tabela de Valores por m² do IPTU será feita por Decreto, limitada à variação do INPC.\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LO 953/2023",
                "payload": {
                    "materia": "fixacaoMultaSemFaixa",
                    "instrumento": "decreto",
                    "possui_limite_inflacao_ou_faixa_legal": False,
                },
            },
        },
        {
            "name": "comando_alterador_divergente",
            "categoria": "comando_alterador_divergente",
            "lean_token": "ComandoAlteradorDivergenteConfere",
            "bad": [
                (
                    _make_meta(953, "LC", "953", "2025-05-01", data_publicacao="2025-05-02"),
                    "Art. 1º O Art. 122 da Lei Complementar nº 154/2024 passa a vigorar com a seguinte redação:\n"
                    "“Art. 88. Ao ocupante do cargo de Diretor fica assegurada gratificação.”\n"
                    "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(953, "LC", "953", "2025-05-01", data_publicacao="2025-05-02"),
                        "Art. 1º O Art. 122 da Lei Complementar nº 154/2024 passa a vigorar com a seguinte redação:\n"
                        "“Art. 122. Ao ocupante do cargo de Diretor fica assegurada gratificação.”\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                    )
                ],
                [
                    (
                        _make_meta(953, "LC", "953", "2025-05-01", data_publicacao="2025-05-02"),
                        "Art. 1º Os arts. 122 e 123 da Lei Complementar nº 154/2024 passam a vigorar com a seguinte redação:\n"
                        "“Art. 88. Ao ocupante do cargo de Diretor fica assegurada gratificação.”\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                    )
                ],
                [
                    (
                        _make_meta(953, "LC", "953", "2025-05-01", data_publicacao="2025-05-02"),
                        "Art. 1º O Art. 122 da Lei Complementar nº 154/2024 passa a vigorar com a seguinte redação:\n"
                        "Texto sem cabeçalho de artigo transcrito.\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LC 953/2025",
                "artigo": 12200,
                "payload_subset": {"art_comando": 12200, "art_transcrito": 8800},
            },
        },
    ]


class TestNegativeControlsAndEvidence(unittest.TestCase):
    def test_negative_controls_all_categories(self) -> None:
        self.assertEqual(EXPECTED_CATEGORIES, set(CATEGORY_META.keys()))
        cases = _build_negative_control_cases()
        emitted_categories: set[str] = set()
        union_findings = []
        seq = 0

        for case in cases:
            with self.subTest(case=case["name"]):
                achados, _ = _run_fixture(
                    case["bad"],
                    quorum_config=case.get("quorum_config"),
                    votacoes=case.get("votacoes_bad"),
                )
                matched = [a for a in achados if a.categoria == case["categoria"]]
                self.assertEqual(
                    len(matched),
                    1,
                    f"{case['name']} expected 1 {case['categoria']} finding, got {achados}",
                )
                finding = matched[0]
                emitted_categories.add(finding.categoria)
                self.assertEqual(finding.evidencia, "structurally_checked")

                exp = case["expect"]
                if "norma_origem" in exp:
                    self.assertEqual(finding.norma_origem, exp["norma_origem"])
                if "norma_alvo" in exp:
                    self.assertEqual(finding.norma_alvo, exp["norma_alvo"])
                if "artigo" in exp:
                    self.assertEqual(finding.artigo, exp["artigo"])
                if "detalhe_contains" in exp:
                    self.assertIn(exp["detalhe_contains"], finding.detalhe)
                if "payload" in exp:
                    self.assertEqual(finding.payload, exp["payload"])
                for k, v in exp.get("payload_subset", {}).items():
                    self.assertEqual(finding.payload.get(k), v)

                votacoes_clean_list = case.get("votacoes_clean") or []
                for clean_idx, clean_entries in enumerate(case["clean"]):
                    clean_achados, _ = _run_fixture(
                        clean_entries,
                        quorum_config=case.get("quorum_config"),
                        votacoes=votacoes_clean_list[clean_idx] if clean_idx < len(votacoes_clean_list) else None,
                    )
                    clean_cats = [a.categoria for a in clean_achados]
                    self.assertNotIn(
                        case["categoria"],
                        clean_cats,
                        f"{case['name']} clean[{clean_idx}] unexpectedly emitted {case['categoria']}",
                    )

                seq += 1
                finding.id = f"NC-{seq:05d}"
                finding.teorema = f"nc_{case['name']}_{seq:03d}"
                union_findings.append((case, finding))

        self.assertEqual(emitted_categories, EXPECTED_CATEGORIES)

        all_achados = [f for _, f in union_findings]
        summary = {
            "normas_no_catalogo": len(all_achados),
            "normas_com_texto": len(all_achados),
            "normas_revogadas_detectadas": 0,
            "total_achados": len(all_achados),
            "por_categoria": {},
            "revogadas": {},
        }

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(all_achados, summary, out_dir)

            # JSON preserves evidencia per ID
            raw_json = json.loads((out_dir / "achados.json").read_text(encoding="utf-8"))
            json_by_id = {row["id"]: row for row in raw_json}
            for _, f in union_findings:
                self.assertEqual(json_by_id[f.id]["evidencia"], "structurally_checked")

            # CSV appends evidencia column per ID
            with (out_dir / "achados.csv").open("r", encoding="utf-8", newline="") as fp:
                reader = csv.DictReader(fp)
                self.assertEqual(reader.fieldnames[-1], "evidencia")
                csv_by_id = {row["id"]: row for row in reader}
            for _, f in union_findings:
                self.assertEqual(csv_by_id[f.id]["evidencia"], "structurally_checked")

            # Lean generation produces 1 theorem per finding with expected predicate/constructor
            n_lean = generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            self.assertEqual(n_lean, len(all_achados))
            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertNotIn("cada achado possui um teorema verificado", lean_code.lower())
            self.assertIsNone(re.search(r"\bsorry\b", lean_code))
            for case, f in union_findings:
                self.assertIn(f"theorem {f.teorema} :", lean_code)
                self.assertIn(case["lean_token"], lean_code)

            # Site embeds evidencia per ID, honest headings, badge rendering, and valid JS
            out_html = root / "docs" / "index.html"
            n_site = generate_site(out_dir, out_html)
            self.assertEqual(n_site, len(all_achados))
            site = _load_generated_site(out_html)
            html = site["html"]
            self.assertNotIn("Achados verificados", html)
            self.assertNotIn("Teoremas verificados", html)
            self.assertNotIn("Ver proposição em Lean", html)
            self.assertIn("Evidência não registrada", json.dumps(site["payload"], ensure_ascii=False))
            self.assertNotIn("ev-badge", site["styles_css"])
            for removed_text in (
                "O kernel do Lean aceitou a proposição sobre os valores codificados. Isso não confirma que esses valores correspondam ao texto ou aos metadados da fonte.",
                "Proposição codificada verificada pelo Lean",
                "Extração verificada no kernel",
            ):
                self.assertNotIn(removed_text, site["app_js"])
                self.assertNotIn(removed_text, html)

            payload = site["payload"]
            self.assertEqual(set(payload["evidence"].keys()), set(EVIDENCIA_VALUES))
            rows_by_id = {r["id"]: r for r in payload["rows"]}
            for _, f in union_findings:
                self.assertEqual(rows_by_id[f.id]["evidencia"], "structurally_checked")
                self.assertIn("BrLaw/Achados/Mcr.lean#L", rows_by_id[f.id]["url_prova"])

    def test_gen_lean_rejects_unknown_category_and_duplicate_theorem(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            achados_path = root / "achados.json"

            achados_path.write_text(
                json.dumps(
                    [
                        {
                            "id": "MCR-00001",
                            "categoria": "categoria_inexistente",
                            "norma_origem": "LO 1/2024",
                            "detalhe": "teste",
                            "teorema": "thm_unknown",
                            "payload": {},
                        }
                    ]
                ),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                generate_lean(achados_path, root, module_name="Mcr")

            achados_path.write_text(
                json.dumps(
                    [
                        {
                            "id": "MCR-00001",
                            "categoria": "data_impossivel",
                            "norma_origem": "LO 1/2024",
                            "detalhe": "d1",
                            "teorema": "thm_dup",
                            "payload": {"dia": 31, "mes": 4, "ano": 2024},
                        },
                        {
                            "id": "MCR-00002",
                            "categoria": "data_impossivel",
                            "norma_origem": "LO 2/2024",
                            "detalhe": "d2",
                            "teorema": "thm_dup",
                            "payload": {"dia": 31, "mes": 4, "ano": 2024},
                        },
                    ]
                ),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                generate_lean(achados_path, root, module_name="Mcr")

    def test_generate_site_preserves_persisted_and_legacy_evidencia(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            achados = [
                {
                    "id": "MCR-00001",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "norma_origem": "LO 1/2024",
                    "url_origem": "https://example.org/1",
                    "norma_alvo": "LO 1/2024",
                    "url_alvo": "https://example.org/1",
                    "detalhe": "d1",
                    "trecho": "t1",
                    "teorema": "thm_1",
                    "evidencia": "source_extracted",
                },
                {
                    "id": "MCR-00002",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "norma_origem": "LO 2/2024",
                    "url_origem": "https://example.org/2",
                    "norma_alvo": "LO 2/2024",
                    "url_alvo": "https://example.org/2",
                    "detalhe": "d2",
                    "trecho": "t2",
                    "teorema": "thm_2",
                    "evidencia": "kernel_verified",
                },
                {
                    "id": "MCR-00003",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "norma_origem": "LO 3/2024",
                    "url_origem": "https://example.org/3",
                    "norma_alvo": "LO 3/2024",
                    "url_alvo": "https://example.org/3",
                    "detalhe": "legacy missing key",
                    "trecho": "t3",
                    "teorema": "thm_3",
                },
                {
                    "id": "MCR-00004",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "norma_origem": "LO 4/2024",
                    "url_origem": "https://example.org/4",
                    "norma_alvo": "LO 4/2024",
                    "url_alvo": "https://example.org/4",
                    "detalhe": "unknown value",
                    "trecho": "t4",
                    "teorema": "thm_4",
                    "evidencia": "unexpected_value",
                },
                {
                    "id": "MCR-00005",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "norma_origem": "LO 5/2024",
                    "url_origem": "https://example.org/5",
                    "norma_alvo": "LO 5/2024",
                    "url_alvo": "https://example.org/5",
                    "detalhe": "default checked without scope",
                    "trecho": "t5",
                    "teorema": "thm_5",
                    "evidencia": "structurally_checked",
                },
                {
                    "id": "MCR-00006",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "norma_origem": "LO 6/2024",
                    "url_origem": "https://example.org/6",
                    "norma_alvo": "LO 6/2024",
                    "url_alvo": "https://example.org/6",
                    "detalhe": "default checked with scope",
                    "trecho": "t6",
                    "teorema": "thm_6",
                    "evidencia": "structurally_checked",
                    "extracao": "verificada_no_kernel",
                },
                {
                    "id": "MCR-00007",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "norma_origem": "LO 7/2024",
                    "url_origem": "https://example.org/7",
                    "norma_alvo": "LO 7/2024",
                    "url_alvo": "https://example.org/7",
                    "detalhe": "default checked with nao_verificada scope",
                    "trecho": "t7",
                    "teorema": "thm_7",
                    "evidencia": "structurally_checked",
                    "extracao": "nao_verificada",
                },
                {
                    "id": "MCR-00008",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "norma_origem": "LO 8/2024",
                    "url_origem": "https://example.org/8",
                    "norma_alvo": "LO 8/2024",
                    "url_alvo": "https://example.org/8",
                    "detalhe": "kernel verified with nao_verificada scope",
                    "trecho": "t8",
                    "teorema": "thm_8",
                    "evidencia": "kernel_verified",
                    "extracao": "nao_verificada",
                },
                {
                    "id": "MCR-00009",
                    "categoria": "data_impossivel",
                    "grau": "certo",
                    "norma_origem": "LO 9/2024",
                    "url_origem": "https://example.org/9",
                    "norma_alvo": "LO 9/2024",
                    "url_alvo": "https://example.org/9",
                    "detalhe": "kernel verified with verificada_no_kernel scope",
                    "trecho": "t9",
                    "teorema": "thm_9",
                    "evidencia": "kernel_verified",
                    "extracao": "verificada_no_kernel",
                },
            ]
            resumo = {
                "normas_no_catalogo": 9,
                "normas_com_texto": 9,
                "normas_revogadas_detectadas": 0,
                "total_achados": 9,
                "revogadas": {},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")

            out_html = root / "docs" / "index.html"
            generate_site(res_dir, out_html)
            site = _load_generated_site(out_html)
            html = site["html"]
            payload = site["payload"]
            by_id = {r["id"]: r["evidencia"] for r in payload["rows"]}
            self.assertEqual(
                by_id,
                {
                    "MCR-00001": "source_extracted",
                    "MCR-00002": "kernel_verified",
                    "MCR-00003": "",
                    "MCR-00004": "unexpected_value",
                    "MCR-00005": "structurally_checked",
                    "MCR-00006": "structurally_checked",
                    "MCR-00007": "structurally_checked",
                    "MCR-00008": "kernel_verified",
                    "MCR-00009": "kernel_verified",
                },
            )
            by_extracao = {r["id"]: r["extracao"] for r in payload["rows"]}
            self.assertEqual(by_extracao["MCR-00007"], "nao_verificada")
            self.assertEqual(by_extracao["MCR-00008"], "nao_verificada")
            self.assertEqual(by_extracao["MCR-00009"], "verificada_no_kernel")
            self.assertEqual(payload["evidence"]["source_extracted"][0], EVIDENCE_META["source_extracted"][0])
            self.assertEqual(payload["evidence"]["structurally_checked"][0], "")
            self.assertEqual(payload["evidence_unknown"][0], "Evidência não registrada")
            self.assertNotIn("Regra checada pelo analisador", html)
            self.assertNotIn("Escopo: regra sobre dados extraídos", html)
            self.assertNotIn("Regra sobre dados extraídos", html)
            self.assertNotIn("ev-checked", html)
            legacy_row = next(r for r in payload["rows"] if r["id"] == "MCR-00003")
            self.assertEqual(legacy_row["extracao"], "")

            node = shutil.which("node")
            if node:
                probe = root / "probe_evidencia.mjs"
                probe.write_text(
                    f"""
import assert from "node:assert/strict";
import vm from "node:vm";

const elements = new Map();
function getEl(id) {{
  if (!elements.has(id)) {{
    elements.set(id, {{
      id,
      innerHTML: "",
      textContent: "",
      value: "",
      hidden: false,
      disabled: false,
      style: {{}},
      dataset: {{}},
      classList: {{ toggle() {{}}, add() {{}}, remove() {{}} }},
      setAttribute() {{}},
      getAttribute() {{ return null; }},
      removeAttribute() {{}},
      addEventListener() {{}},
      querySelectorAll() {{ return []; }},
      querySelector() {{ return null; }},
      getBoundingClientRect() {{ return {{ width: 640, height: 220 }}; }},
    }});
  }}
  return elements.get(id);
}}
getEl("site-assets").textContent = {json.dumps(site["asset_urls_raw"])};
const sandbox = {{
  console,
  URLSearchParams,
  document: {{
    getElementById: getEl,
    querySelectorAll() {{ return []; }},
    querySelector() {{ return null; }},
    addEventListener() {{}},
  }},
  window: {{
    addEventListener() {{}},
    innerWidth: 1200,
    matchMedia() {{ return {{ matches: true }}; }},
  }},
  location: {{ hash: "#auditoria" }},
  history: {{ replaceState() {{}} }},
  requestAnimationFrame(fn) {{ fn(); }},
  setTimeout,
  clearTimeout,
}};
const ctx = vm.createContext(sandbox);
vm.runInContext({json.dumps(site["data_js"])}, ctx);
vm.runInContext({json.dumps(site["app_js"])}, ctx);
const rowsHtml = getEl("tbody").innerHTML;
const rowItems = [...rowsHtml.matchAll(/<tr class="finding-row"[^>]*>([\\s\\S]*?)<\\/tr>/g)].map(m => m[1]);
const byRowId = Object.fromEntries(rowItems.map(c => [c.match(/finding-id num"[^>]*>([^<]+)</)[1], c]));

// All persisted evidencia/extracao combinations render as compact single-line rows without Lean verification badges or removed strings
for (const id of ["MCR-00001", "MCR-00002", "MCR-00003", "MCR-00004", "MCR-00005", "MCR-00006", "MCR-00007", "MCR-00008", "MCR-00009"]) {{
  assert.ok(byRowId[id], `missing compact row for ${{id}}`);
  assert.doesNotMatch(byRowId[id], /<footer class="finding-foot">/);
  assert.doesNotMatch(byRowId[id], /ev-badge|ev-desc/);
  assert.doesNotMatch(
    byRowId[id],
    /O kernel do Lean aceitou a proposição sobre os valores codificados|Proposição codificada verificada pelo Lean|Extração verificada no kernel|Decodificação no kernel pendente/
  );
}}
""",
                    encoding="utf-8",
                )
                res = subprocess.run([node, str(probe)], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(legacy_row["evidencias"], [])

    def test_verify_lean_serializes_concurrent_runs_and_rejects_mid_build_swap(self) -> None:
        meta_a = _make_meta(601, "LO", "601", "2024-03-01", data_publicacao="2024-03-02")
        text_a = "Art. 1º O relatório será entregue até 31 de abril de 2024.\n"
        meta_b = _make_meta(602, "LO", "602", "2024-03-01", data_publicacao="2024-03-02")
        text_b = "Art. 1º O relatório será entregue até 30 de fevereiro de 2024.\n"

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"

            achados_a, summary_a = _run_fixture([(meta_a, text_a)])
            achados_b, summary_b = _run_fixture([(meta_b, text_b)])
            self.assertEqual(len(achados_a), 1)
            self.assertEqual(len(achados_b), 1)

            build_barrier = threading.Barrier(2)
            b_entered_gen = threading.Event()
            seen_by_a_build: list[str] = []
            rc_holder: dict[str, int] = {}

            def _builder_a(r: Path) -> int:
                # Synchronize with thread B at the build boundary before reading generated Lean.
                build_barrier.wait(timeout=5)
                # Give B time to hit the repo publish lock; B must not regenerate yet.
                b_entered_gen.wait(timeout=0.15)
                seen_by_a_build.append((r / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8"))
                return 0

            def _gen_lean_b(achados_path: Path, r: Path, mod: str) -> int:
                b_entered_gen.set()
                return generate_lean(achados_path, r, module_name=mod)

            def _run_a() -> None:
                rc_holder["a"] = emit_and_verify_outputs(
                    achados_a,
                    summary_a,
                    out_dir,
                    root,
                    verify_lean=True,
                    lean_builder=_builder_a,
                )

            def _run_b() -> None:
                build_barrier.wait(timeout=5)
                rc_holder["b"] = emit_and_verify_outputs(
                    achados_b,
                    summary_b,
                    out_dir,
                    root,
                    verify_lean=False,
                    generate_lean_fn=_gen_lean_b,
                )

            t_a = threading.Thread(target=_run_a)
            t_b = threading.Thread(target=_run_b)
            t_a.start()
            t_b.start()
            t_a.join(timeout=10)
            t_b.join(timeout=10)

            self.assertEqual(rc_holder.get("a"), 0)
            self.assertEqual(rc_holder.get("b"), 0)
            self.assertEqual(len(seen_by_a_build), 1)
            self.assertIn("31 4 2024 := by decide +kernel", seen_by_a_build[0])
            self.assertNotIn("30 2 2024 := by decide +kernel", seen_by_a_build[0])
            self.assertEqual(achados_a[0].evidencia, "kernel_verified")
            self.assertEqual(achados_b[0].evidencia, "structurally_checked")

            # Defense-in-depth: if an external writer mutates BrLaw/Achados during build, refuse promotion.
            achados_a2, summary_a2 = _run_fixture([(meta_a, text_a)])

            def _builder_external_swap(r: Path) -> int:
                shard = r / "BrLaw" / "Achados" / "Mcr.lean"
                shard.write_text(
                    shard.read_text(encoding="utf-8").replace("31 4 2024", "30 2 2024"),
                    encoding="utf-8",
                )
                return 0

            rc = emit_and_verify_outputs(
                achados_a2,
                summary_a2,
                out_dir,
                root,
                verify_lean=True,
                lean_builder=_builder_external_swap,
            )
            self.assertEqual(rc, 1)
            self.assertEqual(achados_a2[0].evidencia, "structurally_checked")
            self.assertEqual(
                json.loads((out_dir / "achados.json").read_text(encoding="utf-8"))[0]["evidencia"],
                "structurally_checked",
            )

    def test_verify_lean_serializes_separate_processes_across_tmpdir_and_lake_reset(self) -> None:
        if sys.platform == "win32":
            self.skipTest("fcntl.flock cross-process lock is POSIX-only")
        meta_a = _make_meta(603, "LO", "603", "2024-03-01", data_publicacao="2024-03-02")
        text_a = "Art. 1º O relatório será entregue até 31 de abril de 2024.\n"
        repo_cwd = Path(__file__).resolve().parent.parent

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "checkout"
            out_dir = root / "resultados"
            lake_dir = root / ".lake"
            lake_dir.mkdir(parents=True, exist_ok=True)
            (lake_dir / "sentinel").write_text("old", encoding="utf-8")
            tmp_a = base / "tmp_a"
            tmp_b = base / "tmp_b"
            tmp_a.mkdir()
            tmp_b.mkdir()
            gen_flag = base / "b_generated"

            achados_a, summary_a = _run_fixture([(meta_a, text_a)])
            seen_by_a_build: list[str] = []
            proc_b_holder: list[subprocess.Popen[str]] = []
            pipe_r_holder: list[int] = []

            def _make_child_code(pipe_w: int) -> str:
                return (
                    "import fcntl\n"
                    "import os\n"
                    "import types\n"
                    "from pathlib import Path\n"
                    "from scripts import run_mcr\n"
                    "from scripts.analyze import analyze_corpus\n"
                    "from scripts.gen_lean import generate_lean\n"
                    "from scripts.parse_norma import parse_norma_text\n"
                    "from scripts.sources.sapl import NormaMeta\n"
                    "from scripts.urn import build_urn\n"
                    f"root = Path({str(root)!r})\n"
                    f"out_dir = Path({str(out_dir)!r})\n"
                    f"pipe_w = {pipe_w}\n"
                    "meta_b = NormaMeta(\n"
                    "    urn=build_urn('M', 'LO', '2024-03-01', '604', estado='Paraná', municipio='Marechal Cândido Rondon'),\n"
                    "    source_id=604, tipo_id=1, tipo_sigla='LO', tipo_descricao='Lei Ordinária',\n"
                    "    numero='604', ano=2024, data='2024-03-01', data_publicacao='2024-03-02',\n"
                    "    ementa='LO 604/2024', url_norma='https://example.invalid/604', url_pdf=None,\n"
                    ")\n"
                    "txt_b = 'Art. 1º O relatório será entregue até 30 de fevereiro de 2024.\\n'\n"
                    "achados_b, summary_b = analyze_corpus([meta_b], {meta_b.urn: parse_norma_text(txt_b)})\n"
                    "real_flock = run_mcr.fcntl.flock\n"
                    "probed = False\n"
                    "def _wrapped_flock(fd, op):\n"
                    "    global probed\n"
                    "    if op == fcntl.LOCK_EX and not probed:\n"
                    "        probed = True\n"
                    "        try:\n"
                    "            real_flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
                    "        except BlockingIOError:\n"
                    "            os.write(pipe_w, b'contended\\n')\n"
                    "        else:\n"
                    "            real_flock(fd, fcntl.LOCK_UN)\n"
                    "            os.write(pipe_w, b'acquired\\n')\n"
                    "        os.close(pipe_w)\n"
                    "    return real_flock(fd, op)\n"
                    "run_mcr.fcntl = types.SimpleNamespace(LOCK_EX=fcntl.LOCK_EX, LOCK_UN=fcntl.LOCK_UN, flock=_wrapped_flock)\n"
                    "def _gen_b(p, r, m):\n"
                    f"    Path({str(gen_flag)!r}).write_text('1', encoding='utf-8')\n"
                    "    return generate_lean(p, r, module_name=m)\n"
                    "rc = run_mcr.emit_and_verify_outputs(achados_b, summary_b, out_dir, root, verify_lean=False, generate_lean_fn=_gen_b)\n"
                    "raise SystemExit(rc)\n"
                )

            env_b = {**os.environ, "TMPDIR": str(tmp_b), "TEMP": str(tmp_b), "TMP": str(tmp_b)}
            old_tmpdir = os.environ.get("TMPDIR")
            os.environ["TMPDIR"] = str(tmp_a)
            try:
                def _builder_a(r: Path) -> int:
                    # Simulate a Lake cache reset while A holds the publish lock.
                    (r / ".lake").rename(r / ".lake.old")
                    (r / ".lake").mkdir(parents=True, exist_ok=True)
                    r_fd, w_fd = os.pipe()
                    pipe_r_holder.append(r_fd)
                    try:
                        proc = subprocess.Popen(
                            [sys.executable, "-B", "-c", _make_child_code(w_fd)],
                            cwd=str(repo_cwd),
                            env=env_b,
                            pass_fds=(w_fd,),
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE,
                            text=True,
                        )
                        proc_b_holder.append(proc)
                    finally:
                        os.close(w_fd)

                    chunks: list[bytes] = []
                    while True:
                        ready, _, _ = select.select([r_fd], [], [], 5.0)
                        if not ready:
                            self.fail("Child process B did not report lock contention in time")
                        chunk = os.read(r_fd, 64)
                        if not chunk:
                            break
                        chunks.append(chunk)
                    probe_result = b"".join(chunks).decode("utf-8").strip()
                    self.assertEqual(
                        probe_result,
                        "contended",
                        "Child process B acquired lock while A held it after .lake reset",
                    )
                    self.assertFalse(gen_flag.exists(), "Child process B bypassed checkout lock during A's build")
                    seen_by_a_build.append((r / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8"))
                    return 0

                rc_a = emit_and_verify_outputs(
                    achados_a,
                    summary_a,
                    out_dir,
                    root,
                    verify_lean=True,
                    lean_builder=_builder_a,
                )
                self.assertEqual(rc_a, 0)
                self.assertEqual(len(proc_b_holder), 1)
                out_b, err_b = proc_b_holder[0].communicate(timeout=10)
                self.assertEqual(proc_b_holder[0].returncode, 0, f"Child B failed: {out_b}\n{err_b}")
                self.assertTrue(gen_flag.exists(), "Child B should run after A releases checkout lock")
                self.assertEqual(len(seen_by_a_build), 1)
                self.assertIn("31 4 2024 := by decide +kernel", seen_by_a_build[0])
                self.assertNotIn("30 2 2024 := by decide +kernel", seen_by_a_build[0])
                self.assertEqual(achados_a[0].evidencia, "kernel_verified")
                self.assertTrue((root / ".run_mcr.lock").exists())
                self.assertFalse((root / ".lake" / "run_mcr.lock").exists())
            finally:
                for fd in pipe_r_holder:
                    os.close(fd)
                for proc in proc_b_holder:
                    if proc.poll() is None:
                        proc.terminate()
                        try:
                            proc.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            proc.kill()
                            proc.wait(timeout=5)
                    if proc.stdout is not None:
                        proc.stdout.close()
                    if proc.stderr is not None:
                        proc.stderr.close()
                if old_tmpdir is None:
                    os.environ.pop("TMPDIR", None)
                else:
                    os.environ["TMPDIR"] = old_tmpdir

    def test_verify_lean_promotion_success_and_failure_paths(self) -> None:
        meta = _make_meta(600, "LO", "600", "2024-03-01", data_publicacao="2024-03-02")
        text = "Art. 1º O relatório será entregue até 31 de abril de 2024.\n"

        def _extract_embedded_data(html_path: Path) -> dict:
            return _load_generated_site(html_path)["payload"]

        def _extract_embedded_rows(html_path: Path) -> list[dict]:
            return _extract_embedded_data(html_path)["rows"]

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            html_path = root / "docs" / "index.html"

            # 1. Default unverified run: stays structurally_checked even with url_prova populated
            achados, summary = _run_fixture([(meta, text)])
            rc = emit_and_verify_outputs(achados, summary, out_dir, root, verify_lean=False)
            self.assertEqual(rc, 0)
            rows = _extract_embedded_rows(html_path)
            self.assertEqual(rows[0]["evidencia"], "structurally_checked")
            self.assertEqual(rows[0]["extracao"], "verificada_no_kernel")
            self.assertIn("BrLaw/Achados/Mcr.lean#L", rows[0]["url_prova"])

            # 2. --verify-lean success: promotes JSON, CSV, and dashboard to kernel_verified
            achados, summary = _run_fixture([(meta, text)])
            rc = emit_and_verify_outputs(
                achados,
                summary,
                out_dir,
                root,
                verify_lean=True,
                lean_builder=lambda _root: 0,
            )
            self.assertEqual(rc, 0)
            self.assertEqual(
                json.loads((out_dir / "achados.json").read_text(encoding="utf-8"))[0]["evidencia"],
                "kernel_verified",
            )
            with (out_dir / "achados.csv").open("r", encoding="utf-8", newline="") as fp:
                self.assertEqual(next(csv.DictReader(fp))["evidencia"], "kernel_verified")
            verified_rows = _extract_embedded_rows(html_path)
            self.assertEqual(verified_rows[0]["evidencia"], "kernel_verified")

            # 3. --verify-lean build failure reusing previously verified rows: demotes before build,
            # returns nonzero, no promotion, and refreshes stale verified JSON/CSV/dashboard
            self.assertEqual(achados[0].evidencia, "kernel_verified")
            mid_build_states: dict[str, str] = {}

            def _failing_builder(_root: Path) -> int:
                mid_build_states["json"] = json.loads(
                    (out_dir / "achados.json").read_text(encoding="utf-8")
                )[0]["evidencia"]
                with (out_dir / "achados.csv").open("r", encoding="utf-8", newline="") as fp:
                    mid_build_states["csv"] = next(csv.DictReader(fp))["evidencia"]
                mid_build_states["html"] = _extract_embedded_rows(html_path)[0]["evidencia"]
                return 1

            rc = emit_and_verify_outputs(
                achados,
                summary,
                out_dir,
                root,
                verify_lean=True,
                lean_builder=_failing_builder,
            )
            self.assertEqual(rc, 1)
            self.assertEqual(
                mid_build_states,
                {
                    "json": "structurally_checked",
                    "csv": "structurally_checked",
                    "html": "structurally_checked",
                },
            )
            self.assertEqual(
                json.loads((out_dir / "achados.json").read_text(encoding="utf-8"))[0]["evidencia"],
                "structurally_checked",
            )
            with (out_dir / "achados.csv").open("r", encoding="utf-8", newline="") as fp:
                self.assertEqual(next(csv.DictReader(fp))["evidencia"], "structurally_checked")
            failed_rows = _extract_embedded_rows(html_path)
            self.assertEqual(failed_rows[0]["evidencia"], "structurally_checked")

            # 3b. No-verify rerun with previously verified row demotes kernel_verified, preserves source_extracted
            achados[0].evidencia = "kernel_verified"
            rc = emit_and_verify_outputs(achados, summary, out_dir, root, verify_lean=False)
            self.assertEqual(rc, 0)
            self.assertEqual(
                json.loads((out_dir / "achados.json").read_text(encoding="utf-8"))[0]["evidencia"],
                "structurally_checked",
            )
            with (out_dir / "achados.csv").open("r", encoding="utf-8", newline="") as fp:
                self.assertEqual(next(csv.DictReader(fp))["evidencia"], "structurally_checked")
            self.assertEqual(_extract_embedded_rows(html_path)[0]["evidencia"], "structurally_checked")

            achados[0].evidencia = "source_extracted"
            rc = emit_and_verify_outputs(achados, summary, out_dir, root, verify_lean=False)
            self.assertEqual(rc, 0)
            self.assertEqual(
                json.loads((out_dir / "achados.json").read_text(encoding="utf-8"))[0]["evidencia"],
                "source_extracted",
            )
            with (out_dir / "achados.csv").open("r", encoding="utf-8", newline="") as fp:
                self.assertEqual(next(csv.DictReader(fp))["evidencia"], "source_extracted")
            self.assertEqual(_extract_embedded_rows(html_path)[0]["evidencia"], "source_extracted")

            # 4. --verify-lean declaration count mismatch: fails nonzero without invoking lake build or promoting
            achados, summary = _run_fixture([(meta, text)])
            build_called = False

            def _should_not_build(_root: Path) -> int:
                nonlocal build_called
                build_called = True
                return 0

            rc = emit_and_verify_outputs(
                achados,
                summary,
                out_dir,
                root,
                verify_lean=True,
                generate_lean_fn=lambda _p, _r, _m: 0,
                lean_builder=_should_not_build,
            )
            self.assertEqual(rc, 1)
            self.assertFalse(build_called)
            self.assertEqual(
                json.loads((out_dir / "achados.json").read_text(encoding="utf-8"))[0]["evidencia"],
                "structurally_checked",
            )

    def test_negative_control_theorems_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(self, "verify negative-control theorems under Lean")

        cases = _build_negative_control_cases()
        items = []
        for idx, case in enumerate(cases, start=1):
            achados, _ = _run_fixture(
                case["bad"],
                quorum_config=case.get("quorum_config"),
                votacoes=case.get("votacoes_bad"),
            )
            matched = [a for a in achados if a.categoria == case["categoria"]]
            self.assertEqual(len(matched), 1)
            finding = matched[0]
            finding.id = f"NC-{idx:05d}"
            finding.teorema = f"nc_{case['name']}_{idx:03d}"
            items.append(asdict(finding))

        content, count = _render_module("NegativeControls", items)
        self.assertEqual(count, len(items))

        repo_root = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as tmp:
            shard = Path(tmp) / "NegativeControls.lean"
            shard.write_text(content, encoding="utf-8")
            res = subprocess.run(
                [lake, "env", "lean", str(shard)],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + "\n" + res.stderr)

            # Flip one proposition assertion in a scratch copy and require Lean to reject it
            flipped = content.replace(
                "31 4 2024 := by decide +kernel",
                "30 4 2024 := by decide +kernel",
                1,
            )
            self.assertNotEqual(flipped, content)
            bad_shard = Path(tmp) / "NegativeControlsBad.lean"
            bad_shard.write_text(flipped, encoding="utf-8")
            bad_res = subprocess.run(
                [lake, "env", "lean", str(bad_shard)],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(bad_res.returncode, 0, "Expected Lean to reject flipped proposition")

    def test_verify_lean_cli_publishes_kernel_verified(self) -> None:
        _require_lean_fixture_lake(self, "verify CLI --verify-lean promotion under Lean")
        from scripts import run_mcr

        repo_root = Path(__file__).resolve().parent.parent
        meta = _make_meta(7002, "LO", "7002", "2024-03-01", data_publicacao="2024-03-02")
        text = "Art. 1º O prazo encerra em 31 de abril de 2024.\n"

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("lakefile.toml", "lean-toolchain", "BrLaw.lean"):
                shutil.copy2(repo_root / name, root / name)
            shutil.copytree(
                repo_root / "BrLaw", root / "BrLaw",
                ignore=shutil.ignore_patterns("Achados", "Achados.lean"),
            )

            data_dir = root / "data" / "mcr"
            txt_dir = data_dir / "txt"
            txt_dir.mkdir(parents=True, exist_ok=True)
            save_catalog([meta], data_dir / "catalog.json")
            (txt_dir / f"{meta.source_id}.txt").write_text(text, encoding="utf-8")

            with (
                mock.patch.object(run_mcr, "iter_normas", side_effect=AssertionError("unexpected live fetch")),
                mock.patch.object(run_mcr, "download_pdf", side_effect=AssertionError("unexpected PDF download")),
            ):
                run_mcr.main(
                    ["--tipos", "1", "--skip-fetch", "--skip-download", "--no-ocr", "--verify-lean"],
                    repo_root=root,
                )

            out_dir = root / "resultados"
            persisted_json = json.loads((out_dir / "achados.json").read_text(encoding="utf-8"))
            self.assertEqual(len(persisted_json), 1)
            self.assertEqual(persisted_json[0]["categoria"], "data_impossivel")
            self.assertEqual(persisted_json[0]["evidencia"], "kernel_verified")

            with (out_dir / "achados.csv").open("r", encoding="utf-8", newline="") as fp:
                csv_rows = list(csv.DictReader(fp))
            self.assertEqual(len(csv_rows), 1)
            self.assertEqual(csv_rows[0]["evidencia"], "kernel_verified")

            embedded_rows = _load_generated_site(root / "docs" / "index.html")["payload"]["rows"]
            self.assertEqual(len(embedded_rows), 1)
            self.assertEqual(embedded_rows[0]["evidencia"], "kernel_verified")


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


class TestCatalogDateNumeralsAndDashboard(unittest.TestCase):
    def test_catalog_date_plumbing_dashboard_copy_and_brl_controls(self) -> None:
        lo_1993 = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1993-10-01;301",
            source_id=301,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="301",
            ano=1993,
            data="1993-10-01",
            data_publicacao="1993-10-02",
            ementa="Crédito em cruzeiros reais.",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/301",
            url_pdf=None,
        )
        lo_1966 = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1966-06-15;302",
            source_id=302,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="302",
            ano=1966,
            data="1966-06-15",
            data_publicacao="1966-06-16",
            ementa="Crédito em cruzeiros antigos.",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/302",
            url_pdf=None,
        )
        lo_brl = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-05-01;303",
            source_id=303,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="303",
            ano=2025,
            data="2025-05-01",
            data_publicacao="2025-05-02",
            ementa="Controle de orçamento e multa em BRL.",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/303",
            url_pdf=None,
        )

        text_1993 = "Art. 1º Fica aberto crédito de CR$ 200.000,00 (cem mil cruzeiros reais)."
        text_1966 = "Art. 1º Fica aberto crédito de CR$ 200.000 (cem mil cruzeiros)."
        text_brl = (
            "Art. 1º Fica aberto crédito adicional suplementar no valor de R$ 500.00.\n"
            "3.3.90.30 Material de Consumo R$ 200.00\n"
            "Art. 2º Multa de R$ 50.00 a R$ 10.00 por infração.\n"
        )

        catalog = [lo_1993, lo_1966, lo_brl]
        texts = {lo_1993.urn: text_1993, lo_1966.urn: text_1966, lo_brl.urn: text_brl}
        parsed_by_urn = {
            meta.urn: parse_norma_text(texts[meta.urn], norma_data=meta.data)
            for meta in catalog
        }

        # Dot-decimal BRL must not leak into budget totals or fine ranges
        self.assertEqual(parsed_by_urn[lo_brl.urn].creditos_orcamentarios, [])
        self.assertEqual(parsed_by_urn[lo_brl.urn].faixas_multa, [])

        achados, summary = analyze_corpus(catalog, parsed_by_urn)
        nums = [a for a in achados if a.categoria == "numeral_extenso_divergente"]
        self.assertEqual(len(nums), 2)
        by_urn = {a.urn_origem: a for a in nums}
        self.assertEqual(by_urn[lo_1993.urn].payload["moeda"], "CR$")
        self.assertIn("CR$ 200.000,00", by_urn[lo_1993.urn].detalhe)
        self.assertEqual(by_urn[lo_1966.urn].payload["moeda"], "Cr$")
        self.assertIn("Cr$ 200.000,00", by_urn[lo_1966.urn].detalhe)

        self.assertIn("valor monetário ou percentual", CATEGORY_META["numeral_extenso_divergente"][2])
        self.assertNotIn("em reais", CATEGORY_META["numeral_extenso_divergente"][2])

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(achados, summary, out_dir)
            generate_site(out_dir, root / "docs" / "index.html")
            site = _load_generated_site(root / "docs" / "index.html")
            payload_text = json.dumps(site["payload"], ensure_ascii=False)
            self.assertIn("valor monetário ou percentual", payload_text)
            self.assertIn("CR$ 200.000,00", payload_text)
            self.assertIn("Cr$ 200.000,00", payload_text)

    def test_auditoria_severity_filter_kpi_link_and_hash_routing(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            data_dir = root / "data"
            textos_dir = data_dir / "txt"
            textos_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            law_text = "Art. 1º Em 31 de novembro de 2020 fica instituída regra.\n"
            law_sha = hashlib.sha256(law_text.encode("utf-8")).hexdigest()
            (textos_dir / "1001.txt").write_text(law_text, encoding="utf-8")
            catalogo = [
                {
                    "source_id": 1001,
                    "tipo": "LO",
                    "numero": "100",
                    "ano": 2020,
                    "data": "2020-01-10",
                    "ementa": "Lei de teste 100/2020",
                    "url": "https://example.org/norma/1001",
                },
                {
                    "source_id": 1002,
                    "tipo": "LC",
                    "numero": "200",
                    "ano": 2021,
                    "data": "2021-02-10",
                    "ementa": "Lei complementar 200/2021",
                    "url": "https://example.org/norma/1002",
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalogo), encoding="utf-8")

            # Build 105 findings across high, med, low across multiple pages
            achados = []
            for i in range(1, 106):
                if i <= 36:
                    cat = "data_impossivel" if i % 2 == 1 else "hierarquia_normativa"
                elif i <= 70:
                    cat = "remissao_norma_revogada"
                else:
                    cat = "palavra_repetida"
                is_lo = i % 2 == 1
                row = {
                    "id": f"MCR-{i:05d}",
                    "categoria": cat,
                    "grau": "certo",
                    "evidencia": "kernel_verified",
                    "urn_origem": (
                        "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100"
                        if is_lo
                        else "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-02-10;200"
                    ),
                    "norma_origem": "LO 100/2020" if is_lo else "LC 200/2021",
                    "url_origem": "https://example.org/norma/1001" if is_lo else "https://example.org/norma/1002",
                    "norma_alvo": "",
                    "url_alvo": "",
                    "detalhe": f"Detalhe {i}",
                    "trecho": "Art. 1º Em 31 de novembro de 2020",
                    "teorema": f"thm_{i}",
                }
                if i == 1:
                    row["evidencias"] = [
                        {
                            "papel": "origem",
                            "tipo_fonte": "texto_extraido",
                            "source_id": 1001,
                            "snapshot": "textos/1001.txt",
                            "sha256": law_sha,
                            "inicio": 0,
                            "fim": len("Art. 1º Em 31 de novembro de 2020"),
                            "linha_inicio": 1,
                            "linha_fim": 1,
                            "trecho_exato": "Art. 1º Em 31 de novembro de 2020",
                        }
                    ]
                achados.append(row)

            resumo = {
                "normas_no_catalogo": 2,
                "normas_com_texto": 2,
                "normas_revogadas_detectadas": 0,
                "total_achados": len(achados),
                "normas_por_ano": {"2020": 1, "2021": 1},
                "revogadas": {},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=data_dir)
            site = _load_generated_site(out_html)
            html = site["html"]

            # Verify labeled #audit-sev select beside #audit-cat in #audit-controls
            self.assertIn('<label for="audit-sev">Severidade</label>', html)
            self.assertIn('<select id="audit-sev">', html)
            self.assertIn('<option value="">Todas as severidades</option>', html)
            self.assertNotIn(".stat-sub", site["styles_css"])
            self.assertNotIn("achadosSummarySub", site["app_js"])

            payload_json = json.dumps(site["payload"], ensure_ascii=False)
            app_js = site["app_js"]

            # Also generate a 0-critical site to verify passive span when highCount == 0
            res_zero = root / "resultados_zero"
            res_zero.mkdir(parents=True)
            zero_achados = [r for r in achados if r["categoria"] == "palavra_repetida"][:2]
            zero_resumo = dict(resumo, total_achados=len(zero_achados))
            (res_zero / "achados.json").write_text(json.dumps(zero_achados), encoding="utf-8")
            (res_zero / "resumo.json").write_text(json.dumps(zero_resumo), encoding="utf-8")
            out_zero = root / "docs_zero" / "index.html"
            generate_site(res_zero, out_zero, data_dir=data_dir)
            zero_payload_json = json.dumps(_load_generated_site(out_zero)["payload"], ensure_ascii=False)

            harness = root / "sev_harness.mjs"
            harness.write_text(
                f"""
import vm from "node:vm";
import assert from "node:assert/strict";

const SCRIPT = {json.dumps(app_js)};
const PAYLOAD = {json.dumps(payload_json)};
const ZERO_PAYLOAD = {json.dumps(zero_payload_json)};

function runApp(opts = {{}}) {{
  const elements = new Map();
  const scrollCalls = [];

  function parseClearBtns(html) {{
    const out = [];
    const re = /data-clear="([^"]+)"/g;
    let m;
    while ((m = re.exec(html)) !== null) {{
      const listeners = new Map();
      const btn = {{
        dataset: {{ clear: m[1] }},
        addEventListener(type, fn) {{
          if (!listeners.has(type)) listeners.set(type, []);
          listeners.get(type).push(fn);
        }},
        dispatchEvent(type, ev = {{}}) {{
          if (!ev.target) ev.target = btn;
          if (!ev.currentTarget) ev.currentTarget = btn;
          for (const fn of listeners.get(type) || []) fn(ev);
        }},
      }};
      out.push(btn);
    }}
    return out;
  }}

  function makeEl(id) {{
    const listeners = new Map();
    const attrs = new Map();
    const classes = new Set();
    let _innerHTML = "";
    let _clearBtns = [];
    const el = {{
      id,
      style: {{ display: "", left: "", top: "" }},
      hidden: id === "year-tooltip" || id === "audit-route-status",
      value: "",
      textContent: "",
      offsetWidth: 100,
      get innerHTML() {{ return _innerHTML; }},
      set innerHTML(v) {{
        _innerHTML = String(v);
        if (id === "active-filters") _clearBtns = parseClearBtns(_innerHTML);
      }},
      open: false,
      disabled: false,
      placeholder: "",
      parentElement: {{ clientWidth: 640, clientHeight: 240 }},
      classList: {{
        add(name) {{ classes.add(name); }},
        remove(name) {{ classes.delete(name); }},
        toggle(name, force) {{
          if (force === undefined) {{
            if (classes.has(name)) classes.delete(name);
            else classes.add(name);
          }} else if (force) {{
            classes.add(name);
          }} else {{
            classes.delete(name);
          }}
        }},
        contains(name) {{ return classes.has(name); }},
      }},
      addEventListener(type, fn) {{
        if (!listeners.has(type)) listeners.set(type, []);
        listeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        if (!ev.target) ev.target = el;
        if (!ev.currentTarget) ev.currentTarget = el;
        for (const fn of listeners.get(type) || []) fn(ev);
      }},
      querySelectorAll(sel) {{
        if (sel.includes("[data-clear]")) return _clearBtns;
        return [];
      }},
      querySelector() {{ return null; }},
      contains(node) {{ return node === el || (node && node._parent === el); }},
      setAttribute(k, v) {{ attrs.set(k, String(v)); }},
      getAttribute(k) {{ return attrs.get(k) ?? null; }},
      removeAttribute(k) {{ attrs.delete(k); }},
      getBoundingClientRect() {{ return {{ width: 640, height: 240, left: 0, top: 0 }}; }},
      scrollIntoView(arg) {{ scrollCalls.push({{ id, arg }}); }},
      blur() {{}},
      focus() {{}},
      showModal() {{ el.open = true; }},
      close() {{
        el.open = false;
        el.dispatchEvent("close");
      }},
    }};
    return el;
  }}

  function getEl(id) {{
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  }}

  getEl("site-assets").textContent = {json.dumps(site["asset_urls_raw"])};

  const winListeners = new Map();
  const docListeners = new Map();
  const locationObj = {{ pathname: "/", search: "", hash: "" }};
  function setLoc(url) {{
    const s = String(url || "/");
    const hIdx = s.indexOf("#");
    const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
    locationObj.hash = hIdx === -1 ? "" : s.slice(hIdx);
    const qIdx = beforeHash.indexOf("?");
    locationObj.pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
    locationObj.search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
  }}
  if (opts.url) setLoc(opts.url);
  else if (opts.hash) locationObj.hash = opts.hash;
  const sandbox = {{
    console,
    URLSearchParams,
    MCR_SITE_DATA: JSON.parse(opts.payload ?? PAYLOAD),
    performance: {{ now: () => 1000 }},
    setTimeout(fn) {{ return 1; }},
    clearTimeout() {{}},
    requestAnimationFrame() {{ return 1; }},
    cancelAnimationFrame() {{}},
    location: locationObj,
    history: {{
      replaceState(_s, _t, url) {{ setLoc(url); }},
      pushState(_s, _t, url) {{ setLoc(url); }},
    }},
    fetch: opts.fetch || (async () => ({{ ok: false, status: 404, text: async () => "", json: async () => [] }})),
    document: {{
      activeElement: null,
      getElementById: getEl,
      addEventListener(type, fn) {{
        if (!docListeners.has(type)) docListeners.set(type, []);
        docListeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        for (const fn of docListeners.get(type) || []) fn(ev);
      }},
    }},
    window: {{
      innerWidth: 1200,
      matchMedia() {{ return {{ matches: true, addEventListener() {{}} }}; }},
      addEventListener(type, fn) {{
        if (!winListeners.has(type)) winListeners.set(type, []);
        winListeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        for (const fn of winListeners.get(type) || []) fn(ev);
      }},
    }},
  }};
  sandbox.globalThis = sandbox;
  const ctx = vm.createContext(sandbox);
  vm.runInContext(SCRIPT, ctx);
  return {{
    sandbox,
    getEl,
    scrollCalls,
    evalExpr(expr) {{ return vm.runInContext(expr, ctx); }},
  }};
}}

// 1. Home renders 4 KPI tiles (with passive spans + clickable '36 críticos' linking to #achados?sev=high); Auditoria has no #stats; no .stat-sub subtitles
{{
  const droppedSubtitles = [
    "stat-sub",
    "LO, LC, LOM e Emendas",
    "Extração nativa + cache",
    "via OCR",
    "Revogação expressa",
    "checados pelo analisador",
    "proposições verificadas pelo Lean",
    "dados extraídos",
  ];
  const app = runApp({{ url: "/" }});
  const homeHtml = app.getEl("home-stats").innerHTML;
  assert.equal([...homeHtml.matchAll(/class="stat"/g)].length, 4);
  assert.match(homeHtml, /<span class="delta neu">SAPL<\\/span>/);
  assert.match(homeHtml, /<a class="delta neg delta-link" href="\\/achados\\?sev=high"[^>]*>36 críticos<\\/a>/);
  assert.doesNotMatch(homeHtml, /[↗→]/);
  for (const s of droppedSubtitles) {{
    assert.equal(homeHtml.includes(s), false, `home-stats must not render ${{s}}`);
  }}

  // OCR extraction + structurally_checked payload also renders without .stat-sub or OCR subtitle
  const parsedPayload = JSON.parse(PAYLOAD);
  const ocrPayload = JSON.stringify({{
    ...parsedPayload,
    resumo: {{ ...parsedPayload.resumo, extracao: {{ ocr: 12 }} }},
    rows: parsedPayload.rows.map(r => ({{ ...r, evidencia: "structurally_checked" }})),
  }});
  const ocrApp = runApp({{ hash: "#inicio", payload: ocrPayload }});
  const ocrHtml = ocrApp.getEl("home-stats").innerHTML;
  for (const s of droppedSubtitles) {{
    assert.equal(ocrHtml.includes(s), false, `home-stats (OCR) must not render ${{s}}`);
  }}

  // 0 críticos stays a passive span in Home (4 tiles)
  const zeroApp = runApp({{ hash: "#inicio", payload: ZERO_PAYLOAD }});
  const zeroHtml = zeroApp.getEl("home-stats").innerHTML;
  assert.equal([...zeroHtml.matchAll(/class="stat"/g)].length, 4);
  assert.match(zeroHtml, /<span class="delta pos">0 críticos<\\/span>/);
  assert.doesNotMatch(zeroHtml, /delta-link/);
  for (const s of droppedSubtitles) {{
    assert.equal(zeroHtml.includes(s), false, `home-stats (zero) must not render ${{s}}`);
  }}
}}

// 2. Severity dropdown options, card severity labels, page-2 reset, URL creation from bare /achados, and facet composition
{{
  const app = runApp({{ url: "/achados" }});
  const curUrl = () => app.sandbox.location.pathname + app.sandbox.location.search + app.sandbox.location.hash;
  const sevSel = app.getEl("audit-sev");
  const catSel = app.getEl("audit-cat");
  const tipoSel = app.getEl("audit-tipo");
  const anoSel = app.getEl("audit-ano");

  // Ordered severity options: Crítico, Médio, Baixo
  const idxHigh = sevSel.innerHTML.indexOf('value="high"');
  const idxMed = sevSel.innerHTML.indexOf('value="med"');
  const idxLow = sevSel.innerHTML.indexOf('value="low"');
  assert.ok(idxHigh > 0 && idxMed > idxHigh && idxLow > idxMed);
  assert.match(sevSel.innerHTML, /Crítico \\(36\\)/);
  assert.match(sevSel.innerHTML, /Médio \\(34\\)/);
  assert.match(sevSel.innerHTML, /Baixo \\(35\\)/);

  // Compact rows render visible severity label next to sev-dot and category without Lean verification badges
  const cardsHtml = app.getEl("tbody").innerHTML;
  assert.match(cardsHtml, /sev-dot sev-high[^>]*><\\/span>\\s*<span class="sev-label sev-text-high">Crítico<\\/span>/);
  assert.doesNotMatch(cardsHtml, /ev-badge/);
  assert.doesNotMatch(cardsHtml, /Proposição codificada verificada pelo Lean|Extração verificada no kernel/);

  // Advance to page 2, then select severity -> resets to page 1, filters rows, and writes /achados?sev=high
  app.getEl("next-btn").dispatchEvent("click");
  assert.equal(app.evalExpr("state.page"), 2);

  sevSel.value = "high";
  sevSel.dispatchEvent("change", {{ target: sevSel }});
  assert.equal(app.evalExpr("state.page"), 1);
  assert.equal(app.evalExpr("state.sev"), "high");
  assert.equal(app.evalExpr("filteredRows().length"), 36);
  assert.equal(curUrl(), "/achados?sev=high");
  assert.match(app.getEl("active-filters").innerHTML, /Severidade: Crítico/);

  // Composes with cat, tipo, ano
  catSel.value = "data_impossivel";
  catSel.dispatchEvent("change", {{ target: catSel }});
  tipoSel.value = "LO";
  tipoSel.dispatchEvent("change", {{ target: tipoSel }});
  anoSel.value = "2020";
  anoSel.dispatchEvent("change", {{ target: anoSel }});
  assert.equal(app.evalExpr("filteredRows().length"), 18);
  assert.equal(curUrl(), "/achados?sev=high&cat=data_impossivel&tipo=LO&ano=2020");

  // Reloading preserves sev and other facets
  const reloaded = runApp({{ url: curUrl() }});
  const reloadedUrl = () => reloaded.sandbox.location.pathname + reloaded.sandbox.location.search + reloaded.sandbox.location.hash;
  assert.equal(reloaded.evalExpr("state.sev"), "high");
  assert.equal(reloaded.evalExpr("state.cat"), "data_impossivel");
  assert.equal(reloaded.evalExpr("state.tipo"), "LO");
  assert.equal(reloaded.evalExpr("state.ano"), 2020);
  assert.equal(reloaded.getEl("audit-sev").value, "high");

  // Removing Severidade chip resets page 1 and syncs URL while keeping other facets
  const sevChipBtn = reloaded.getEl("active-filters").querySelectorAll("button[data-clear]").find(
    b => b.dataset.clear === "sev"
  );
  assert.ok(sevChipBtn);
  sevChipBtn.dispatchEvent("click");
  assert.equal(reloaded.evalExpr("state.sev"), "");
  assert.equal(reloaded.evalExpr("state.page"), 1);
  assert.equal(reloaded.getEl("audit-sev").value, "");
  assert.equal(reloadedUrl(), "/achados?cat=data_impossivel&tipo=LO&ano=2020");

  // Limpar resets sev + all filters, page 1, and URL to /achados
  reloaded.getEl("audit-sev").value = "med";
  reloaded.getEl("audit-sev").dispatchEvent("change", {{ target: reloaded.getEl("audit-sev") }});
  assert.equal(reloaded.evalExpr("state.sev"), "med");
  reloaded.getEl("clear-all").dispatchEvent("click");
  assert.equal(reloaded.evalExpr("state.sev"), "");
  assert.equal(reloaded.evalExpr("state.cat"), "");
  assert.equal(reloaded.evalExpr("state.page"), 1);
  assert.equal(reloaded.getEl("audit-sev").value, "");
  assert.equal(reloadedUrl(), "/achados");
}}

// 3. Home KPI link navigation, transient search clearing, legacy #auditoria?... redirect, Back/Forward, and invalid sev cleanup
{{
  const app = runApp({{ url: "/achados" }});
  const curUrl = () => app.sandbox.location.pathname + app.sandbox.location.search + app.sandbox.location.hash;
  app.getEl("q").value = "transient-search";
  app.getEl("q").dispatchEvent("input", {{ target: app.getEl("q") }});
  assert.equal(app.evalExpr("state.q"), "transient-search");

  // Navigate to /achados?sev=high (as Home KPI pill does)
  app.sandbox.navigateRoute("/achados?sev=high");
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(app.evalExpr("state.sev"), "high");
  assert.equal(app.evalExpr("state.q"), "");
  assert.equal(app.getEl("q").value, "");

  // Clicking KPI pill while already on /achados?sev=high re-applies route
  let prevented = false;
  const homeStatsEl = app.getEl("home-stats");
  const fakeLink = {{
    _parent: homeStatsEl,
    closest(sel) {{ return sel.includes("a.delta-link") ? fakeLink : null; }},
    getAttribute(k) {{ return k === "href" ? "/achados?sev=high" : null; }},
  }};
  homeStatsEl.dispatchEvent("click", {{
    button: 0,
    target: fakeLink,
    currentTarget: homeStatsEl,
    preventDefault() {{ prevented = true; }},
  }});
  assert.equal(prevented, true);

  // Back/Forward to bare /achados from a combined facet route clears all serialized facets and restores all rows
  app.sandbox.location.hash = "#auditoria?sev=high&categoria=data_impossivel&tipo=LO&ano=2020";
  app.sandbox.window.dispatchEvent("hashchange");
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(curUrl(), "/achados?sev=high&cat=data_impossivel&tipo=LO&ano=2020");
  assert.equal(app.evalExpr("filteredRows().length"), 18);
  app.sandbox.navigateRoute("/achados");
  assert.equal(app.evalExpr("state.sev"), "");
  assert.equal(app.evalExpr("state.cat"), "");
  assert.equal(app.evalExpr("state.tipo"), "");
  assert.equal(app.evalExpr("state.ano"), 0);
  assert.equal(app.evalExpr("state.lei"), 0);
  assert.equal(app.getEl("audit-sev").value, "");
  assert.equal(app.getEl("audit-cat").value, "");
  assert.equal(app.getEl("audit-tipo").value, "");
  assert.equal(app.getEl("audit-ano").value, "0");
  assert.equal(app.getEl("active-filters").innerHTML, "");
  assert.equal(app.evalExpr("filteredRows().length"), 105);

  // Expired passage deep link with a valid severity facet drops stale search text, redirects legacy #auditoria?, and renders the facet results
  app.getEl("q").value = "sem-correspondencia-xyz";
  app.getEl("q").dispatchEvent("input", {{ target: app.getEl("q") }});
  assert.equal(app.evalExpr("filteredRows().length"), 0);
  app.sandbox.location.hash = "#auditoria?sev=high&trecho=MCR-00001:0&rev=old";
  app.sandbox.window.dispatchEvent("hashchange");
  assert.equal(curUrl(), "/achados?sev=high");
  assert.equal(app.evalExpr("state.sev"), "high");
  assert.equal(app.evalExpr("state.q"), "");
  assert.equal(app.getEl("q").value, "");
  assert.equal(app.evalExpr("filteredRows().length"), 36);
  assert.equal(app.getEl("audit-route-status").hidden, false);

  // Invalid sev cleans up to bare /achados
  app.sandbox.location.hash = "#auditoria?sev=critical";
  app.sandbox.window.dispatchEvent("hashchange");
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(app.evalExpr("state.sev"), "");
  assert.equal(curUrl(), "/achados");

  // Invalid sev mixed with valid facet cleans only invalid sev and redirects to /achados?tipo=LO
  app.sandbox.location.hash = "#auditoria?sev=bogus&tipo=LO";
  app.sandbox.window.dispatchEvent("hashchange");
  assert.equal(app.evalExpr("state.sev"), "");
  assert.equal(app.evalExpr("state.tipo"), "LO");
  assert.equal(curUrl(), "/achados?tipo=LO");
}}

// 4. Passage modal close preserves sev in state and URL path
{{
  const parsed = JSON.parse(PAYLOAD);
  const fp = parsed.evidence_fingerprint;
  assert.ok(fp);
  const app = runApp({{ hash: `#auditoria?sev=high&trecho=MCR-00001:0&rev=${{fp}}` }});
  const curUrl = () => app.sandbox.location.pathname + app.sandbox.location.search + app.sandbox.location.hash;
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(app.evalExpr("state.sev"), "high");
  assert.equal(app.getEl("law-modal").open, true);

  app.getEl("law-modal").close();
  assert.equal(app.getEl("law-modal").open, false);
  assert.equal(app.evalExpr("state.sev"), "high");
  assert.equal(curUrl(), "/achados?sev=high");
}}
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(harness)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)


class TestLegislatureRankings(unittest.TestCase):
    @staticmethod
    def _meta(
        source_id: int,
        numero: str,
        ano: int,
        data: str,
        *,
        data_publicacao: str | None = None,
        urn: str | None = None,
        url_norma: str | None = None,
        tipo_sigla: str = "LO",
    ) -> NormaMeta:
        return NormaMeta(
            urn=urn or f"urn:lex:br;parana;marechal.candido.rondon:municipal:lei:{data or f'{ano}-01-01'};{numero}",
            source_id=source_id,
            tipo_id=1,
            tipo_sigla=tipo_sigla,
            tipo_descricao="Lei Ordinária",
            numero=numero,
            ano=ano,
            data=data,
            data_publicacao=data_publicacao,
            ementa=f"Dispõe sobre norma {numero}/{ano}.",
            url_norma=url_norma or f"https://sapl.marechalcandidorondon.pr.leg.br/norma/{source_id}",
            url_pdf=None,
        )

    def test_official_snapshot_validation_and_rejection_cases(self) -> None:
        self.assertEqual(len(OFFICIAL_LEGISLATURAS), 16)
        self.assertEqual([leg.numero for leg in OFFICIAL_LEGISLATURAS], list(range(1, 17)))
        self.assertTrue(SAPL_LEGISLATURAS_SOURCE_URL.startswith("https://sapl.marechalcandidorondon.pr.leg.br/"))
        self.assertIsNotNone(parse_strict_iso_date(SAPL_LEGISLATURAS_CAPTURED_AT))
        self.assertIn(11292, DATE_OVERRIDES)
        validate_legislaturas(OFFICIAL_LEGISLATURAS, DATE_OVERRIDES)

        with self.assertRaises(ValueError):
            validate_legislaturas([])
        with self.assertRaises(ValueError):
            validate_legislaturas([Legislatura(0, "2021-01-01", "2024-12-31")])
        with self.assertRaises(ValueError):
            validate_legislaturas([Legislatura(True, "2021-01-01", "2024-12-31")])  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            validate_legislaturas(
                [
                    Legislatura(1, "2021-01-01", "2024-12-31"),
                    Legislatura(1, "2025-01-01", "2028-12-31"),
                ]
            )
        with self.assertRaises(ValueError):
            validate_legislaturas([Legislatura(1, "2024-12-31", "2021-01-01")])
        with self.assertRaises(ValueError):
            validate_legislaturas([Legislatura(1, "2024-02-30", "2024-12-31")])
        with self.assertRaises(ValueError):
            validate_legislaturas(
                [
                    Legislatura(1, "2021-01-01", "2024-12-31"),
                    Legislatura(2, "2024-12-31", "2028-12-31"),
                ]
            )
        with self.assertRaises(ValueError):
            validate_legislaturas(
                OFFICIAL_LEGISLATURAS,
                {
                    999: DateOverride(
                        source_id=1000,
                        norma="LO 1/2024",
                        data_catalogo="2025-01-01",
                        data_efetiva="2024-12-01",
                        motivo="mismatched key",
                        url_norma="https://example.org/norma/1000",
                    )
                },
            )

    def test_interval_boundaries_transition_days_cross_year_and_unidentified(self) -> None:
        boundary_cases = [
            ("1961-12-02", 1),
            ("1965-12-01", 1),
            ("1965-12-02", 2),
            ("1970-01-30", 2),
            ("1970-01-31", 3),
            ("1973-01-30", 3),
            ("1973-01-31", 4),
            ("1977-01-30", 4),
            ("1977-01-31", 5),
            ("1983-01-31", 5),
            ("1983-02-01", 6),
            ("1988-12-31", 6),
            ("1989-01-01", 7),
            ("2024-12-31", 15),
            ("2025-01-01", 16),
            ("2028-12-31", 16),
        ]
        for iso, expected_num in boundary_cases:
            leg = assign_legislatura(parse_strict_iso_date(iso))
            self.assertIsNotNone(leg, iso)
            assert leg is not None
            self.assertEqual(leg.numero, expected_num, iso)

        # Cross-year promulgation vs publication: must use catalog `data`, never `ano` or `data_publicacao`
        cross_year = self._meta(
            101,
            "5560",
            2025,
            "2024-12-30",
            data_publicacao="2025-01-04",
        )
        missing_date = self._meta(102, "5561", 2024, "", data_publicacao="2024-06-01")
        invalid_date = self._meta(103, "5562", 2024, "2024-02-30", data_publicacao="2024-03-01")
        before_first = self._meta(104, "1", 1961, "1961-12-01", data_publicacao="1961-12-05")
        after_last = self._meta(105, "9999", 2029, "2029-01-01", data_publicacao="2029-01-02")

        agg = compute_legislature_aggregates(
            [cross_year, missing_date, invalid_date, before_first, after_last],
            [],
            usable_text_source_ids={101, 102},
        )
        by_num = {row["numero"]: row for row in agg["legislaturas"]}
        self.assertEqual(by_num[15]["normas_catalogo"], 1)
        self.assertEqual(by_num[15]["normas_com_texto"], 1)
        self.assertEqual(by_num[16]["normas_catalogo"], 0)
        self.assertEqual(agg["periodo_nao_identificado"]["rotulo"], "Período não identificado")
        self.assertEqual(agg["periodo_nao_identificado"]["normas_catalogo"], 4)
        self.assertEqual(agg["periodo_nao_identificado"]["normas_com_texto"], 1)
        self.assertEqual(agg["reconciliacao"]["normas_catalogo_total"], 5)
        self.assertEqual(agg["reconciliacao"]["normas_com_texto_total"], 2)

    def test_override_11292_provenance_and_mcr00069_unchanged(self) -> None:
        lo_5553 = self._meta(
            11292,
            "5553",
            2024,
            "2025-01-18",
            data_publicacao="2024-12-20",
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-01-18;5553",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/11292",
        )
        lo_2025 = self._meta(11300, "5600", 2025, "2025-06-10", data_publicacao="2025-06-11")

        achados, summary = analyze_corpus(
            [lo_5553, lo_2025],
            {lo_5553.urn: parse_norma_text("Art. 1º Fica autorizado.\n", norma_data=lo_5553.data)},
            usable_text_source_ids={11292},
        )

        # Existing publicacao_anterior_sancao finding remains unchanged
        pub_ant = [a for a in achados if a.categoria == "publicacao_anterior_sancao"]
        self.assertEqual(len(pub_ant), 1)
        self.assertEqual(pub_ant[0].payload["data_sancao"], 20250118)
        self.assertEqual(pub_ant[0].payload["data_publicacao"], 20241220)

        leg_agg = summary["achados_por_legislatura"]
        self.assertEqual(leg_agg["versao"], 1)
        self.assertEqual(len(leg_agg["overrides_aplicados"]), 1)
        ov = leg_agg["overrides_aplicados"][0]
        self.assertEqual(ov["source_id"], 11292)
        self.assertEqual(ov["norma"], "LO 5553/2024")
        self.assertEqual(ov["data_catalogo"], "2025-01-18")
        self.assertEqual(ov["data_efetiva"], "2024-12-18")
        self.assertIn("MCR-00069", ov["motivo"])

        by_num = {row["numero"]: row for row in leg_agg["legislaturas"]}
        # Assigned to 15th legislature (2021-2024), not 16th
        self.assertEqual(by_num[15]["normas_catalogo"], 1)
        self.assertEqual(by_num[15]["normas_com_texto"], 1)
        self.assertEqual(by_num[15]["normas_afetadas"], 1)
        self.assertEqual(by_num[15]["achados"], 1)
        self.assertEqual(by_num[15]["achados_por_100_normas"], 100.0)
        self.assertFalse(by_num[15]["em_andamento"])

        # 16th legislature is partial current term as of dados_ate=2025-06-10
        self.assertEqual(leg_agg["dados_ate"], "2025-06-10")
        self.assertEqual(by_num[16]["normas_catalogo"], 1)
        self.assertEqual(by_num[16]["achados"], 0)
        self.assertTrue(by_num[16]["em_andamento"])

    def test_duplicate_urns_multiple_findings_zero_denominators_and_reconciliation(self) -> None:
        dup_urn = "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-05-10;400"
        amb_urn = "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2023-05-10;401"
        n_dup_a = self._meta(
            2001,
            "400",
            2022,
            "2022-05-10",
            urn=dup_urn,
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/2001",
        )
        n_dup_b = self._meta(
            2002,
            "400",
            2022,
            "2022-05-10",
            urn=dup_urn,
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/2002",
        )
        n_amb_a = self._meta(
            2003,
            "401",
            2023,
            "2023-05-10",
            urn=amb_urn,
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/2000",
        )
        n_amb_b = self._meta(
            2004,
            "401",
            2023,
            "2023-05-10",
            urn=amb_urn,
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/2000",
        )
        n_term16 = self._meta(2005, "500", 2026, "2026-03-10")
        n_unid = self._meta(2006, "501", 2022, "")
        catalog = [n_dup_a, n_dup_b, n_amb_a, n_amb_b, n_term16, n_unid]

        # Two mixed findings on n_dup_b (resolved via exact url_origem tiebreak),
        # one finding on unidentified-date norm n_unid,
        # one finding on ambiguous URN (unlinked, never double-counted),
        # and target urn_alvo/url_alvo pointing to n_term16 must NOT be joined.
        achados = [
            {
                "id": "MCR-00001",
                "categoria": "publicacao_anterior_sancao",
                "grau": "certo",
                "urn_origem": dup_urn,
                "url_origem": n_dup_b.url_norma,
                "urn_alvo": n_term16.urn,
                "url_alvo": n_term16.url_norma,
            },
            {
                "id": "MCR-00002",
                "categoria": "clausula_revogacao_generica",
                "grau": "provavel",
                "urn_origem": dup_urn,
                "url_origem": n_dup_b.url_norma,
                "urn_alvo": n_term16.urn,
                "url_alvo": n_term16.url_norma,
            },
            {
                "id": "MCR-00003",
                "categoria": "numeracao_duplicada",
                "grau": "certo",
                "urn_origem": n_unid.urn,
                "url_origem": n_unid.url_norma,
                "urn_alvo": n_term16.urn,
                "url_alvo": n_term16.url_norma,
            },
            {
                "id": "MCR-00004",
                "categoria": "remissao_norma_revogada",
                "grau": "certo",
                "urn_origem": amb_urn,
                "url_origem": n_amb_a.url_norma,
                "urn_alvo": n_term16.urn,
                "url_alvo": n_term16.url_norma,
            },
        ]

        # Shared resolver matches gen_site wrapper on dict inputs
        catalog_dicts = [asdict(m) for m in catalog]
        self.assertEqual(resolve_origin_law_ids(achados, catalog), [2002, 2002, 2006, None])
        self.assertEqual(_resolve_origin_law_ids(achados, catalog_dicts), [2002, 2002, 2006, None])

        # Only source_id 2002 and 2005 have usable analysis text (not 2001 despite same URN)
        agg = compute_legislature_aggregates(
            catalog,
            achados,
            usable_text_source_ids={2002, 2005},
        )
        by_num = {row["numero"]: row for row in agg["legislaturas"]}
        self.assertEqual(by_num[15]["normas_catalogo"], 4)
        self.assertEqual(by_num[15]["normas_com_texto"], 1)
        self.assertEqual(by_num[15]["normas_afetadas"], 1)
        self.assertEqual(by_num[15]["achados"], 2)
        self.assertEqual(by_num[15]["achados_por_100_normas"], 50.0)
        self.assertEqual(
            by_num[15]["por_categoria"],
            {
                "clausula_revogacao_generica": 1,
                "publicacao_anterior_sancao": 1,
            },
        )
        self.assertEqual(by_num[15]["por_grau"], {"certo": 1, "provavel": 1})

        # Unidentified period carries its own category and certainty breakdowns
        unid_bucket = agg["periodo_nao_identificado"]
        self.assertEqual(unid_bucket["normas_catalogo"], 1)
        self.assertEqual(unid_bucket["achados"], 1)
        self.assertEqual(unid_bucket["por_categoria"], {"numeracao_duplicada": 1})
        self.assertEqual(unid_bucket["por_grau"], {"certo": 1})

        # Every bucket's category and certainty maps sum to its achados count
        for bucket_row in [*agg["legislaturas"], unid_bucket]:
            self.assertEqual(sum(bucket_row["por_categoria"].values()), bucket_row["achados"])
            self.assertEqual(sum(bucket_row["por_grau"].values()), bucket_row["achados"])

        # Target norm n_term16 was never credited with origin findings
        self.assertEqual(by_num[16]["normas_catalogo"], 1)
        self.assertEqual(by_num[16]["normas_com_texto"], 1)
        self.assertEqual(by_num[16]["normas_afetadas"], 0)
        self.assertEqual(by_num[16]["achados"], 0)
        self.assertEqual(by_num[16]["achados_por_100_normas"], 0.0)
        self.assertEqual(by_num[16]["por_categoria"], {})
        self.assertEqual(by_num[16]["por_grau"], {})
        self.assertTrue(by_num[16]["em_andamento"])

        # Zero denominator legislature has rate=None
        self.assertEqual(by_num[1]["normas_catalogo"], 0)
        self.assertIsNone(by_num[1]["achados_por_100_normas"])

        # Exact reconciliation totals
        rec = agg["reconciliacao"]
        self.assertEqual(rec["normas_catalogo_total"], 6)
        self.assertEqual(rec["normas_com_texto_total"], 2)
        self.assertEqual(rec["normas_afetadas_total"], 2)
        self.assertEqual(rec["achados_total"], 4)
        self.assertEqual(rec["achados_nao_vinculados"], 1)
        self.assertEqual(
            sum(r["normas_catalogo"] for r in agg["legislaturas"])
            + agg["periodo_nao_identificado"]["normas_catalogo"],
            rec["normas_catalogo_total"],
        )
        self.assertEqual(
            sum(r["achados"] for r in agg["legislaturas"])
            + agg["periodo_nao_identificado"]["achados"]
            + rec["achados_nao_vinculados"],
            rec["achados_total"],
        )

    def test_mayor_intervals_split_legislatures_dedup_and_backfill(self) -> None:
        self.assertTrue(PREFEITURA_PREFEITOS_SOURCE_URL.startswith("https://www.mcr.pr.gov.br/"))
        validate_prefeitos(OFFICIAL_PREFEITOS)
        with self.assertRaises(ValueError):
            validate_prefeitos([])
        with self.assertRaises(ValueError):
            validate_prefeitos([PrefeitoMandato("", "2021-01-01", "2024-12-31", "eleito", ("prefeitura",))])
        with self.assertRaises(ValueError):
            validate_prefeitos([PrefeitoMandato("A", "2024-12-31", "2021-01-01", "eleito", ("prefeitura",))])
        with self.assertRaises(ValueError):
            validate_prefeitos([PrefeitoMandato("A", "2024-02-30", "2024-12-31", "eleito", ("prefeitura",))])
        with self.assertRaises(ValueError):
            validate_prefeitos([PrefeitoMandato("A", "2021-01-01", "2024-12-31", "eleito", ())])
        with self.assertRaises(ValueError):
            validate_prefeitos(
                [
                    PrefeitoMandato("A", "2021-01-01", "2024-12-31", "eleito", ("prefeitura",)),
                    PrefeitoMandato("B", "2024-12-31", "2028-12-31", "eleito", ("prefeitura",)),
                ]
            )

        expected_by_leg = {
            1: ["Arlindo Alberto Lamb"],
            2: ["Werner Wanderer"],
            3: ["Werner Wanderer", "Dealmo Selmiro Poersch", "Almiro Bauermann"],
            4: ["Almiro Bauermann"],
            5: ["Almiro Bauermann", "Verno Scherer"],
            6: ["Verno Scherer", "Dieter Leonhard Seyboth", "Ilmar Priesnitz"],
            7: ["Dieter Leonhard Seyboth"],
            8: ["Ademir Bier"],
            9: ["Aríston Limberger"],
            10: ["Edson Wasem"],
            11: ["Edson Wasem"],
            12: ["Moacir Froehlich"],
            13: ["Moacir Froehlich"],
            14: ["Marcio Rauber"],
            15: ["Marcio Rauber"],
            16: ["Adriano Backes"],
        }
        for leg in OFFICIAL_LEGISLATURAS:
            self.assertEqual(
                prefeitos_for_interval(leg.data_inicio, leg.data_fim),
                expected_by_leg[leg.numero],
                f"legislature {leg.numero}",
            )

        # Consecutive same-person statuses (Verno Scherer interino + nomeado) deduplicate cleanly
        self.assertEqual(
            prefeitos_for_interval("1978-04-17", "1983-01-31"),
            ["Verno Scherer"],
        )

        agg = compute_legislature_aggregates([], [])
        self.assertEqual(agg["fonte_prefeitos"]["url"], PREFEITURA_PREFEITOS_SOURCE_URL)
        by_num = {row["numero"]: row for row in agg["legislaturas"]}
        for num, expected_names in expected_by_leg.items():
            self.assertEqual(by_num[num]["prefeitos"], expected_names)

        # Backfill older persisted summary without prefeitos/fonte_prefeitos; counts stay untouched
        old_persisted = {
            "versao": 1,
            "fonte": agg["fonte"],
            "dados_ate": "2025-06-01",
            "legislaturas": [
                {
                    "numero": 15,
                    "rotulo": "15ª Legislatura",
                    "data_inicio": "2021-01-01",
                    "data_fim": "2024-12-31",
                    "achados": 77,
                    "normas_catalogo": 100,
                },
                {
                    "numero": 3,
                    "rotulo": "3ª Legislatura",
                    "data_inicio": "1970-01-31",
                    "data_fim": "1973-01-30",
                    "achados": 12,
                    "normas_catalogo": 20,
                },
                {
                    "numero": 15,
                    "rotulo": "15ª Legislatura (custom dates)",
                    "data_inicio": "2021-02-01",
                    "data_fim": "2024-12-31",
                    "achados": 5,
                    "normas_catalogo": 5,
                },
            ],
        }
        backfilled = backfill_legislature_mayors(old_persisted)
        self.assertEqual(backfilled["fonte_prefeitos"]["url"], PREFEITURA_PREFEITOS_SOURCE_URL)
        self.assertEqual(backfilled["legislaturas"][0]["prefeitos"], ["Marcio Rauber"])
        self.assertEqual(backfilled["legislaturas"][0]["achados"], 77)
        self.assertEqual(
            backfilled["legislaturas"][1]["prefeitos"],
            ["Werner Wanderer", "Dealmo Selmiro Poersch", "Almiro Bauermann"],
        )
        self.assertEqual(backfilled["legislaturas"][1]["achados"], 12)
        self.assertNotIn("prefeitos", backfilled["legislaturas"][2])
        # Original dict was not mutated
        self.assertNotIn("prefeitos", old_persisted["legislaturas"][0])

    def test_dashboard_legislature_panel_rendering_a11y_mobile_and_legacy_resumo(self) -> None:
        # Build fixture spanning 5 terms with distinct denominators and ties + 1 unidentified norm
        n12 = self._meta(301, "100", 2010, "2010-05-01")
        n13a = self._meta(302, "200", 2014, "2014-05-01")
        n13b = self._meta(310, "201", 2015, "2015-05-01")
        n14 = self._meta(303, "300", 2018, "2018-05-01")
        n15a = self._meta(304, "400", 2022, "2022-05-01")
        n15b = self._meta(307, "401", 2022, "2022-06-01")
        n15c = self._meta(308, "402", 2023, "2023-06-01")
        n15d = self._meta(309, "403", 2024, "2024-06-01")
        n16 = self._meta(305, "500", 2026, "2026-02-15")
        n_unid = self._meta(306, "600", 2020, "")
        catalog = [n12, n13a, n13b, n14, n15a, n15b, n15c, n15d, n16, n_unid]

        # Term 15: 2 findings / 4 norms (50.0)
        # Term 16: 1 finding / 1 norm (100.0, partial)
        # Term 14: 1 finding / 1 norm (100.0)
        # Term 13: 1 finding / 2 norms (50.0)
        # Term 12: 0 findings / 1 norm (0.0)
        # Terms 1..11: 0 findings / 0 norms (null rate)
        texts = {
            n15a.urn: "Art. 1º Texto A.\nArt. 1º Texto B.\n",
            n15b.urn: "Art. 1º Texto A.\nArt. 1º Texto B.\n",
            n15c.urn: "Art. 1º Texto normal.\n",
            n15d.urn: "Art. 1º Texto normal.\n",
            n14.urn: "Art. 1º Texto.\nArt. 1º Repetido.\n",
            n13a.urn: "Art. 1º Texto.\nArt. 1º Repetido.\n",
            n13b.urn: "Art. 1º Texto normal.\n",
            n16.urn: "Art. 1º Texto.\nArt. 1º Repetido.\n",
            n12.urn: "Art. 1º Texto normal.\n",
        }
        parsed_by_urn = {
            meta.urn: parse_norma_text(texts[meta.urn], norma_data=meta.data)
            for meta in catalog
            if meta.urn in texts
        }
        usable_sids = {meta.source_id for meta in catalog if meta.urn in texts}
        achados, summary = analyze_corpus(
            catalog,
            parsed_by_urn,
            usable_text_source_ids=usable_sids,
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            docs_dir = root / "docs"
            write_results(achados, summary, out_dir)
            generate_site(out_dir, docs_dir / "index.html")
            site = _load_generated_site(docs_dir / "index.html")
            html = site["html"]
            styles_css = site["styles_css"]

            # Persisted in resumo.json
            persisted_resumo = json.loads((out_dir / "resumo.json").read_text(encoding="utf-8"))
            self.assertIn("achados_por_legislatura", persisted_resumo)
            by_num = {
                row["numero"]: row
                for row in persisted_resumo["achados_por_legislatura"]["legislaturas"]
            }
            self.assertEqual((by_num[15]["achados"], by_num[15]["normas_catalogo"], by_num[15]["achados_por_100_normas"]), (2, 4, 50.0))
            self.assertEqual((by_num[16]["achados"], by_num[16]["normas_catalogo"], by_num[16]["achados_por_100_normas"]), (1, 1, 100.0))
            self.assertEqual((by_num[14]["achados"], by_num[14]["normas_catalogo"], by_num[14]["achados_por_100_normas"]), (1, 1, 100.0))
            self.assertEqual((by_num[13]["achados"], by_num[13]["normas_catalogo"], by_num[13]["achados_por_100_normas"]), (1, 2, 50.0))

            # Audit panel placement: after .charts-grid inside #view-audit; 4-tab nav
            html_norm = _normalize_html_ws(html)
            charts_idx = html_norm.index('<section class="charts-grid">')
            leg_idx = html_norm.index('<section class="panel" id="legislature-panel"')
            findings_idx = html_norm.index('<section class="panel" id="audit-findings-panel">')
            self.assertLess(charts_idx, leg_idx)
            self.assertLess(leg_idx, findings_idx)
            self.assertEqual(len(re.findall(r'class="nav-link(?:\s|")', html)), 4)

            # Home panel placement: between #home-stats and #home-about
            home_stats_idx = html.index('id="home-stats"')
            home_leg_idx = html.index('id="home-legislature-panel"')
            home_about_idx = html.index('id="home-about"')
            self.assertLess(home_stats_idx, home_leg_idx)
            self.assertLess(home_leg_idx, home_about_idx)

            home_section_match = re.search(
                r'<main class="content" id="view-home">(.*?)</main>',
                html,
                re.S,
            )
            self.assertIsNotNone(home_section_match)
            home_section_html = home_section_match.group(1)

            # Copy, a11y, mobile CSS, flat hairline style (no box-shadow), no arrow glyphs in links
            self.assertIn(
                "Achados da auditoria agrupados pela data da norma. Os números não indicam autoria nem responsabilidade. Uma mesma norma pode ter múltiplos achados. “Com texto extraído” mostra quantas normas do catálogo têm texto que o sistema conseguiu extrair para a auditoria. Normas sem PDF disponível ou com PDF ilegível ficam fora dessa contagem.",
                html_norm,
            )
            self.assertNotIn("Achados / 100 normas", html)
            self.assertNotIn("Texto útil", html)
            self.assertNotIn("formatRatePer100", html)
            self.assertNotIn("Achados por 100 normas", home_section_html)
            self.assertNotIn("home-legislature-metric-total", home_section_html)
            self.assertNotIn("home-legislature-metric-rate", home_section_html)
            self.assertIn('id="home-legislature-chart"', home_section_html)
            self.assertIn('id="legislature-chart"', html)
            self.assertNotIn('id="legislature-toggle"', html)
            self.assertNotIn('class="legislature-table"', html)
            self.assertIn(".legislature-chart", styles_css)
            self.assertIn(".legislature-bar-link", styles_css)
            self.assertIn(".legislature-bar-meta", styles_css)
            self.assertRegex(styles_css, r"#legislature-panel\[hidden\],\s*#home-legislature-panel\[hidden\]\s*\{\s*display:\s*none;\s*\}")
            self.assertNotIn("box-shadow", styles_css)
            self.assertIn('target="_blank" rel="noopener noreferrer">SAPL (legislaturas oficiais)</a>', site["app_js"])
            self.assertIn('target="_blank" rel="noopener noreferrer">Prefeitura (galeria de prefeitos)</a>', site["app_js"])
            self.assertNotIn("SAPL (legislaturas oficiais) ↗", site["app_js"])
            self.assertNotIn("Prefeitura (galeria de prefeitos) ↗", site["app_js"])
            self.assertRegex(
                html_norm,
                r'id="home-legislature-audit-link" href="\./auditoria">\s*Ver detalhes na auditoria\s*</a>',
            )

            # Legacy resumo.json without achados_por_legislatura and WITHOUT catalog stays hidden
            legacy_out = root / "resultados_legacy"
            legacy_out.mkdir(parents=True)
            (legacy_out / "achados.json").write_text(
                (out_dir / "achados.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            legacy_resumo = dict(persisted_resumo)
            legacy_resumo.pop("achados_por_legislatura", None)
            (legacy_out / "resumo.json").write_text(json.dumps(legacy_resumo), encoding="utf-8")
            legacy_html_path = root / "docs_legacy" / "index.html"
            generate_site(legacy_out, legacy_html_path)
            legacy_embedded = _load_generated_site(legacy_html_path)["payload"]
            self.assertNotIn("achados_por_legislatura", legacy_embedded["resumo"])

            # Legacy resumo.json without achados_por_legislatura WITH catalog computes exact parity
            fallback_data_dir = root / "data_fallback"
            (fallback_data_dir / "txt").mkdir(parents=True)
            catalog_json = [
                {
                    "source_id": m.source_id,
                    "tipo_sigla": m.tipo_sigla,
                    "tipo_descricao": m.tipo_descricao,
                    "numero": m.numero,
                    "ano": m.ano,
                    "data": m.data,
                    "data_publicacao": m.data_publicacao,
                    "ementa": m.ementa,
                    "urn": m.urn,
                    "url_norma": m.url_norma,
                    "url_pdf": m.url_pdf,
                }
                for m in catalog
            ]
            (fallback_data_dir / "catalog.json").write_text(
                json.dumps(catalog_json), encoding="utf-8"
            )
            for m in catalog:
                if m.urn in texts:
                    (fallback_data_dir / "txt" / f"{m.source_id}.txt").write_text(
                        texts[m.urn], encoding="utf-8"
                    )
            fallback_html_path = root / "docs_fallback" / "index.html"
            generate_site(legacy_out, fallback_html_path, data_dir=fallback_data_dir)
            fallback_embedded = _load_generated_site(fallback_html_path)["payload"]
            self.assertEqual(
                fallback_embedded["resumo"].get("achados_por_legislatura"),
                persisted_resumo["achados_por_legislatura"],
            )

            # Persisted achados_por_legislatura takes precedence over conflicting catalog
            conflict_data_dir = root / "data_conflict"
            conflict_data_dir.mkdir(parents=True)
            conflict_norm = self._meta(999, "1", 1962, "1962-05-01")
            (conflict_data_dir / "catalog.json").write_text(
                json.dumps(
                    [
                        {
                            "source_id": conflict_norm.source_id,
                            "tipo_sigla": conflict_norm.tipo_sigla,
                            "tipo_descricao": conflict_norm.tipo_descricao,
                            "numero": conflict_norm.numero,
                            "ano": conflict_norm.ano,
                            "data": conflict_norm.data,
                            "data_publicacao": conflict_norm.data_publicacao,
                            "ementa": conflict_norm.ementa,
                            "urn": conflict_norm.urn,
                            "url_norma": conflict_norm.url_norma,
                            "url_pdf": conflict_norm.url_pdf,
                        }
                    ]
                ),
                encoding="utf-8",
            )
            conflict_html_path = root / "docs_conflict" / "index.html"
            generate_site(out_dir, conflict_html_path, data_dir=conflict_data_dir)
            conflict_embedded = _load_generated_site(conflict_html_path)["payload"]
            self.assertEqual(
                conflict_embedded["resumo"].get("achados_por_legislatura"),
                persisted_resumo["achados_por_legislatura"],
            )

            # Old persisted resumo.json lacking prefeitos/fonte_prefeitos backfills mayors while persisted counts win
            old_persisted_out = root / "resultados_old_persisted"
            old_persisted_out.mkdir(parents=True)
            (old_persisted_out / "achados.json").write_text(
                (out_dir / "achados.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            old_persisted_resumo = json.loads((out_dir / "resumo.json").read_text(encoding="utf-8"))
            old_leg = old_persisted_resumo["achados_por_legislatura"]
            old_leg.pop("fonte_prefeitos", None)
            for row in old_leg["legislaturas"]:
                row.pop("prefeitos", None)
                if row["numero"] == 3:
                    row["achados"] = 99
            (old_persisted_out / "resumo.json").write_text(
                json.dumps(old_persisted_resumo), encoding="utf-8"
            )
            old_persisted_html_path = root / "docs_old_persisted" / "index.html"
            generate_site(old_persisted_out, old_persisted_html_path, data_dir=conflict_data_dir)
            old_persisted_embedded = _load_generated_site(old_persisted_html_path)["payload"]
            old_embedded_leg = old_persisted_embedded["resumo"]["achados_por_legislatura"]
            self.assertEqual(
                old_embedded_leg["fonte_prefeitos"]["url"],
                PREFEITURA_PREFEITOS_SOURCE_URL,
            )
            old_by_num = {r["numero"]: r for r in old_embedded_leg["legislaturas"]}
            self.assertEqual(old_by_num[3]["achados"], 99)
            self.assertEqual(
                old_by_num[3]["prefeitos"],
                ["Werner Wanderer", "Dealmo Selmiro Poersch", "Almiro Bauermann"],
            )
            self.assertEqual(old_by_num[15]["achados"], 2)
            self.assertEqual(old_by_num[15]["prefeitos"], ["Marcio Rauber"])

            # All-zero findings fixture to verify zero-width proportional bars
            zero_out = root / "resultados_zero"
            zero_out.mkdir(parents=True)
            (zero_out / "achados.json").write_text("[]", encoding="utf-8")
            zero_resumo = json.loads((out_dir / "resumo.json").read_text(encoding="utf-8"))
            zero_resumo["total_achados"] = 0
            for row in zero_resumo["achados_por_legislatura"]["legislaturas"]:
                row["achados"] = 0
                row["achados_por_100_normas"] = 0.0 if row["normas_catalogo"] > 0 else None
            (zero_out / "resumo.json").write_text(json.dumps(zero_resumo), encoding="utf-8")
            zero_html_path = root / "docs_zero" / "index.html"
            generate_site(zero_out, zero_html_path)

            node = shutil.which("node")
            if node:
                probe = root / "probe_legislatures.mjs"
                probe.write_text(
                    f"""
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

function runDashboard(htmlPath) {{
  const html = fs.readFileSync(htmlPath, "utf8");
  const baseDir = path.dirname(htmlPath);
  const assetsMatch = html.match(/<script id="site-assets" type="application\\/json">([\\s\\S]*?)<\\/script>/);
  assert.ok(assetsMatch, "missing site-assets script");
  const dataSrcMatch = html.match(/<script src="([^"]*assets\\/data\\.js[^"]*)"><\\/script>/);
  const appSrcMatch = html.match(/<script src="([^"]*assets\\/app\\.js[^"]*)"><\\/script>/);
  assert.ok(dataSrcMatch, "missing data.js script");
  assert.ok(appSrcMatch, "missing app.js script");
  const dataJs = fs.readFileSync(path.join(baseDir, dataSrcMatch[1].split("?")[0]), "utf8");
  const appJs = fs.readFileSync(path.join(baseDir, appSrcMatch[1].split("?")[0]), "utf8");
  const elements = new Map();
  function getEl(id) {{
    if (!elements.has(id)) {{
      const listeners = {{}};
      const attrs = {{}};
      elements.set(id, {{
        id,
        hidden: id === "legislature-panel" || id === "home-legislature-panel" || id === "legislature-toggle",
        innerHTML: "",
        textContent: "",
        value: "",
        disabled: false,
        style: {{}},
        dataset: {{}},
        classList: {{ toggle() {{}}, add() {{}}, remove() {{}} }},
        setAttribute(k, v) {{ attrs[k] = String(v); }},
        getAttribute(k) {{ return attrs[k]; }},
        removeAttribute(k) {{ delete attrs[k]; }},
        addEventListener(ev, fn) {{ (listeners[ev] ||= []).push(fn); }},
        click() {{ (listeners.click || []).forEach(fn => fn()); }},
        querySelectorAll() {{ return []; }},
        querySelector() {{ return null; }},
        getBoundingClientRect() {{ return {{ width: 640, height: 220 }}; }},
      }});
    }}
    return elements.get(id);
  }}
  const sandbox = {{
    console,
    URLSearchParams,
    document: {{
      getElementById(id) {{
        if (id === "site-assets") return {{ textContent: assetsMatch[1] }};
        return getEl(id);
      }},
      querySelectorAll() {{ return []; }},
      querySelector() {{ return null; }},
      addEventListener() {{}},
      body: {{ classList: {{ toggle() {{}}, add() {{}}, remove() {{}} }} }},
    }},
    window: {{
      addEventListener() {{}},
      innerWidth: 360,
      matchMedia() {{ return {{ matches: false }}; }},
    }},
    location: {{ hash: "#auditoria" }},
    history: {{ replaceState() {{}} }},
    requestAnimationFrame(fn) {{ fn(); }},
    setTimeout,
    clearTimeout,
  }};
  const ctx = vm.createContext(sandbox);
  vm.runInContext(dataJs, ctx);
  vm.runInContext(appJs, ctx);
  return {{ getEl, html }};
}}

const full = runDashboard({json.dumps(str(docs_dir / "index.html"))});
const panel = full.getEl("legislature-panel");
const auditChart = full.getEl("legislature-chart");
const source = full.getEl("legislature-source");

assert.equal(panel.hidden, false);
assert.equal(full.getEl("legislature-meta").textContent, "16 legislaturas + período não identificado");
assert.ok(!full.getEl("legislature-meta").textContent.includes("Dados até"));

// Audit renders all 16 legislatures in reverse chronological order (16 -> 1) plus unidentified bucket last (17 items total)
const auditItems = [...auditChart.innerHTML.matchAll(/<li class="legislature-bar-item[^"]*">([\\s\\S]*?)<\\/li>/g)].map(m => m[1]);
assert.equal(auditItems.length, 17, auditChart.innerHTML);
// No-catalog fixture cannot reconcile row membership, so bars keep persisted aggregates visible without drill-down links
assert.equal(full.getEl("audit-leg-field").hidden, true);
// First bar: 16th legislature (2025-2028, Adriano Backes, Em andamento, count 1, 50.00% width, non-link without catalog)
assert.ok(!auditItems[0].includes("href="), auditItems[0]);
assert.ok(auditItems[0].includes("2025-2028"), auditItems[0]);
assert.ok(auditItems[0].includes("Adriano Backes"), auditItems[0]);
assert.ok(auditItems[0].includes("Em andamento"), auditItems[0]);
assert.ok(auditItems[0].includes('<span class="legislature-bar-count">1</span>'), auditItems[0]);
assert.ok(auditItems[0].includes('style="width:50.00%"'), auditItems[0]);
assert.ok(auditItems[0].includes("Com texto extraído: 1 / 1 (100,0%)"), auditItems[0]);
// Second bar: 15th legislature (2021-2024, Marcio Rauber, count 2, 100.00% width, non-link without catalog)
assert.ok(!auditItems[1].includes("href="), auditItems[1]);
assert.ok(auditItems[1].includes("2021-2024"), auditItems[1]);
assert.ok(auditItems[1].includes("Marcio Rauber"), auditItems[1]);
assert.ok(auditItems[1].includes('<span class="legislature-bar-count">2</span>'), auditItems[1]);
assert.ok(auditItems[1].includes('style="width:100.00%"'), auditItems[1]);
assert.ok(auditItems[1].includes("Com texto extraído: 4 / 4 (100,0%)"), auditItems[1]);
// Third bar: 14th legislature (2017-2020, Marcio Rauber, count 1, non-link without catalog)
assert.ok(!auditItems[2].includes("href="), auditItems[2]);
assert.ok(auditItems[2].includes("2017-2020"), auditItems[2]);
// Last identified bar (index 15): 1st legislature (1961-1965), 0 findings -> non-link
assert.ok(auditItems[15].includes("1961-1965"), auditItems[15]);
assert.ok(!auditItems[15].includes("href="), auditItems[15]);
// Final bar (index 16): Período não identificado -> non-link, no mayor
assert.ok(auditItems[16].includes("Período não identificado"), auditItems[16]);
assert.ok(!auditItems[16].includes("href="), auditItems[16]);
assert.ok(!auditItems[16].includes('class="legislature-bar-mayor"'), auditItems[16]);
assert.ok(!source.innerHTML.includes("↗"));
assert.ok(!source.innerHTML.includes("→"));

// Home top 3 horizontal bar chart strictly by absolute achados desc, tiebreak numero desc:
// 15 (2021-2024, Marcio Rauber, 2), 16 (2025-2028, Adriano Backes, 1, Em andamento), 14 (2017-2020, Marcio Rauber, 1)
const homePanel = full.getEl("home-legislature-panel");
const homeChart = full.getEl("home-legislature-chart");
const homeMeta = full.getEl("home-legislature-meta");
const homeSource = full.getEl("home-legislature-source");

assert.equal(homePanel.hidden, false);
const barItems = [...homeChart.innerHTML.matchAll(/<li class="legislature-bar-item">([\\s\\S]*?)<\\/li>/g)].map(m => m[1]);
assert.equal(barItems.length, 3, homeChart.innerHTML);

// Bar 1: 15th legislature (2021-2024, Marcio Rauber, count 2, 100.00% width)
assert.ok(barItems[0].includes("2021-2024"), barItems[0]);
assert.ok(barItems[0].includes("Marcio Rauber"), barItems[0]);
assert.ok(barItems[0].includes('<span class="legislature-bar-count">2</span>'), barItems[0]);
assert.ok(barItems[0].includes('aria-hidden="true"'), barItems[0]);
assert.ok(barItems[0].includes('style="width:100.00%"'), barItems[0]);

// Bar 2: 16th legislature (2025-2028, Adriano Backes, Em andamento, count 1, 50.00% width)
assert.ok(barItems[1].includes("2025-2028"), barItems[1]);
assert.ok(barItems[1].includes("Adriano Backes"), barItems[1]);
assert.ok(barItems[1].includes("Em andamento"), barItems[1]);
assert.ok(barItems[1].includes('<span class="legislature-bar-count">1</span>'), barItems[1]);
assert.ok(barItems[1].includes('style="width:50.00%"'), barItems[1]);

// Bar 3: 14th legislature (2017-2020, Marcio Rauber, count 1, 50.00% width)
assert.ok(barItems[2].includes("2017-2020"), barItems[2]);
assert.ok(barItems[2].includes("Marcio Rauber"), barItems[2]);
assert.ok(barItems[2].includes('<span class="legislature-bar-count">1</span>'), barItems[2]);
assert.ok(barItems[2].includes('style="width:50.00%"'), barItems[2]);

assert.ok(!homeChart.innerHTML.includes("Período não identificado"));
assert.equal(homeMeta.textContent, "Top 3 de 16 legislaturas");
assert.ok(!homeMeta.textContent.includes("Dados até"));
assert.ok(homeSource.innerHTML.includes("Dados até"));
assert.ok(source.innerHTML.includes("Dados até"));
assert.ok(homeSource.innerHTML.includes('target="_blank" rel="noopener noreferrer">SAPL (legislaturas oficiais)</a>'));
assert.ok(homeSource.innerHTML.includes('target="_blank" rel="noopener noreferrer">Prefeitura (galeria de prefeitos)</a>'));
assert.ok(!homeSource.innerHTML.includes("↗"));
assert.ok(!homeSource.innerHTML.includes("→"));
assert.ok(!full.html.includes('id="home-legislature-metric-total"'));
assert.ok(!full.html.includes('id="home-legislature-metric-rate"'));

// All-zero fixture renders 0% width bars without NaN or division errors
const zero = runDashboard({json.dumps(str(zero_html_path))});
const zeroChart = zero.getEl("home-legislature-chart");
const zeroItems = [...zeroChart.innerHTML.matchAll(/<li class="legislature-bar-item">([\\s\\S]*?)<\\/li>/g)].map(m => m[1]);
assert.equal(zeroItems.length, 3);
for (const itemHtml of zeroItems) {{
  assert.ok(itemHtml.includes('style="width:0%"'), itemHtml);
  assert.ok(itemHtml.includes('<span class="legislature-bar-count">0</span>'), itemHtml);
}}

// Old persisted resumo without prefeitos backfills split mayor names and preserves persisted counts
const oldPersisted = runDashboard({json.dumps(str(old_persisted_html_path))});
const oldChart = oldPersisted.getEl("home-legislature-chart");
const oldItems = [...oldChart.innerHTML.matchAll(/<li class="legislature-bar-item">([\\s\\S]*?)<\\/li>/g)].map(m => m[1]);
assert.equal(oldItems.length, 3);
assert.ok(oldItems[0].includes("1970-1973"), oldItems[0]);
assert.ok(oldItems[0].includes("Werner Wanderer, Dealmo Selmiro Poersch, Almiro Bauermann"), oldItems[0]);
assert.ok(oldItems[0].includes('<span class="legislature-bar-count">99</span>'), oldItems[0]);
const oldAuditItems = [...oldPersisted.getEl("legislature-chart").innerHTML.matchAll(/<li class="legislature-bar-item[^"]*">([\\s\\S]*?)<\\/li>/g)].map(m => m[1]);
assert.equal(oldAuditItems.length, 17);
// 3rd legislature is at index 13 in reverse chronological order (16..1)
assert.ok(oldAuditItems[13].includes("1970-1973"), oldAuditItems[13]);
assert.ok(oldAuditItems[13].includes("Werner Wanderer, Dealmo Selmiro Poersch, Almiro Bauermann"), oldAuditItems[13]);
assert.ok(oldAuditItems[13].includes('<span class="legislature-bar-count">99</span>'), oldAuditItems[13]);

// Legacy resumo WITHOUT catalog keeps both Audit and Home legislature panels hidden cleanly
const legacy = runDashboard({json.dumps(str(legacy_html_path))});
assert.equal(legacy.getEl("legislature-panel").hidden, true);
assert.equal(legacy.getEl("home-legislature-panel").hidden, true);

// Legacy resumo WITH catalog renders both Audit and Home panels via fallback with mayor names
const fallback = runDashboard({json.dumps(str(fallback_html_path))});
assert.equal(fallback.getEl("legislature-panel").hidden, false);
assert.equal(fallback.getEl("home-legislature-panel").hidden, false);
assert.ok(fallback.getEl("home-legislature-chart").innerHTML.includes("2021-2024"));
assert.ok(fallback.getEl("home-legislature-chart").innerHTML.includes("Marcio Rauber"));
const fallbackAuditItems = [...fallback.getEl("legislature-chart").innerHTML.matchAll(/<li class="legislature-bar-item[^"]*">([\\s\\S]*?)<\\/li>/g)].map(m => m[1]);
assert.equal(fallbackAuditItems.length, 17);
assert.ok(fallbackAuditItems[0].includes("2025-2028"), fallbackAuditItems[0]);
assert.ok(fallbackAuditItems[0].includes("Adriano Backes"), fallbackAuditItems[0]);
assert.ok(fallbackAuditItems[1].includes("2021-2024"), fallbackAuditItems[1]);
assert.ok(fallbackAuditItems[1].includes("Marcio Rauber"), fallbackAuditItems[1]);
""",
                    encoding="utf-8",
                )
                res = subprocess.run([node, str(probe)], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, f"node probe failed:\n{res.stdout}\n{res.stderr}")

    def test_split_auditoria_achados_donuts_legislature_filter_and_routing(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            catalog_dir = root / "catalog"
            catalog_dir.mkdir(parents=True)
            laws = [
                {
                    "source_id": 1001,
                    "urn": "urn:lex:br;pr;mcr:municipal:lei:2022;5001",
                    "tipo": "LO",
                    "tipo_nome": "Lei Ordinária",
                    "numero": "5001",
                    "ano": 2022,
                    "data": "2022-05-10",
                    "ementa": "Lei da 15a legislatura",
                    "url": "https://example.org/1001",
                    "texto_chars": 1200,
                },
                {
                    "source_id": 1002,
                    "urn": "urn:lex:br;pr;mcr:municipal:lei.complementar:2025;200",
                    "tipo": "LC",
                    "tipo_nome": "Lei Complementar",
                    "numero": "200",
                    "ano": 2025,
                    "data": "2025-03-15",
                    "ementa": "Lei da 16a legislatura",
                    "url": "https://example.org/1002",
                    "texto_chars": 900,
                },
                {
                    "source_id": 1003,
                    "urn": "urn:lex:br;pr;mcr:municipal:lei:2018;4001",
                    "tipo": "LO",
                    "tipo_nome": "Lei Ordinária",
                    "numero": "4001",
                    "ano": 2018,
                    "data": "2018-04-01",
                    "ementa": "Lei da 14a legislatura",
                    "url": "https://example.org/1003",
                    "texto_chars": 0,
                },
            ]
            urn_by_sid = {law["source_id"]: law["urn"] for law in laws}
            (catalog_dir / "catalog.json").write_text(json.dumps(laws), encoding="utf-8")

            def build_site(
                name: str,
                achados: list[dict],
                resumo: dict,
                with_catalog: bool = True,
            ) -> Path:
                out_res = root / f"res_{name}"
                out_docs = root / f"docs_{name}"
                out_res.mkdir(parents=True, exist_ok=True)
                (out_res / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
                (out_res / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")
                generate_site(
                    out_res,
                    out_docs / "index.html",
                    data_dir=catalog_dir if with_catalog else root / "missing_data",
                )
                return out_docs / "index.html"

            # 1. Six categories (>5 -> top 4 + Outras categorias tail) + full 5-bucket extraction + legislatures
            six_cats = [
                ("remissao_norma_revogada", 1001, 2022, "LO"),
                ("remissao_norma_revogada", 1001, 2022, "LO"),
                ("remissao_norma_revogada", 1001, 2022, "LO"),
                ("data_impossivel", 1002, 2025, "LC"),
                ("data_impossivel", 1002, 2025, "LC"),
                ("lacuna_numeracao", 1001, 2022, "LO"),
                ("lacuna_numeracao", 1003, 2018, "LO"),
                ("alteracao_lei_revogada", 1001, 2022, "LO"),
                ("vigencia_inconsistente", 1002, 2025, "LC"),
                ("multa_contraditoria", 1003, 2018, "LO"),
            ]
            achados_6 = [
                {
                    "id": f"MCR-{i + 1:05d}",
                    "categoria": cat,
                    "norma_origem": f"{tipo} {100 + i}/{ano}",
                    "urn_origem": urn_by_sid[sid],
                    "norma_alvo": "",
                    "url_origem": f"https://example.org/{sid}",
                    "url_alvo": "",
                    "origem_sapl_id": sid,
                    "ano": ano,
                    "tipo": tipo,
                    "tema": "administrativo",
                    "detalhe": f"Detalhe {i + 1}",
                    "trecho": "",
                    "teorema": f"t_{i + 1}",
                }
                for i, (cat, sid, ano, tipo) in enumerate(six_cats)
            ]
            resumo_6 = {
                "normas_no_catalogo": 100,
                "normas_com_texto": 70,
                "normas_revogadas_detectadas": 5,
                "total_achados": len(achados_6),
                "por_categoria": {
                    "remissao_norma_revogada": 3,
                    "data_impossivel": 2,
                    "lacuna_numeracao": 2,
                    "alteracao_lei_revogada": 1,
                    "vigencia_inconsistente": 1,
                    "multa_contraditoria": 1,
                },
                "por_extracao": {"verificada_no_kernel": len(achados_6)},
                "extracao": {
                    "cached_none": 10,
                    "none": 2,
                    "no_pdf": 15,
                    "no_pdf_sem_url": 5,
                    "sem_url_pdf": 5,
                    "skip_download": False,
                    "placeholder": 3,
                },
            }
            html_6 = build_site("six", achados_6, resumo_6)

            # 2. Single-slice category (100%) + legacy residual extraction (sum < total)
            achados_1 = [achados_6[0]]
            resumo_1 = {
                "normas_no_catalogo": 100,
                "normas_com_texto": 40,
                "total_achados": 1,
                "por_categoria": {"remissao_norma_revogada": 1},
                "extracao": {},
            }
            html_1 = build_site("single", achados_1, resumo_1)

            # 3. Empty findings (0) + inconsistent extraction (sum > normas_no_catalogo)
            resumo_inconsistent = {
                "normas_no_catalogo": 10,
                "normas_com_texto": 8,
                "total_achados": 0,
                "por_categoria": {},
                "extracao": {"cached_none": 5, "no_pdf": 2, "sem_url_pdf": 1},
            }
            html_inconsistent = build_site("inconsistent", [], resumo_inconsistent)

            # 4. Empty catalog (normas_no_catalogo == 0)
            resumo_zero = {
                "normas_no_catalogo": 0,
                "normas_com_texto": 0,
                "total_achados": 0,
                "por_categoria": {},
                "extracao": {},
            }
            html_zero = build_site("zero", [], resumo_zero, with_catalog=False)

            # 5. 18 observed registered categories (including 1-finding slices) and rank-swapped variant
            eighteen_counts = [
                ("formatacao_artigo_lc95", 886),
                ("clausula_revogacao_generica", 248),
                ("salto_numeracao_inciso", 166),
                ("inciso_duplicado", 119),
                ("remissao_norma_revogada", 107),
                ("salto_numeracao_artigo", 91),
                ("paragrafo_unico_numerado", 28),
                ("numeral_extenso_divergente", 24),
                ("paragrafo_unico_com_numerado", 20),
                ("alinea_duplicada", 15),
                ("salto_numeracao_alinea", 15),
                ("numeracao_duplicada", 11),
                ("publicacao_anterior_sancao", 11),
                ("salto_numeracao_paragrafo", 11),
                ("paragrafo_duplicado", 3),
                ("remissao_futura", 2),
                ("data_impossivel", 1),
                ("revogacao_duplicada", 1),
            ]
            achados_18 = []
            idx_18 = 0
            for cat, count in eighteen_counts:
                for _ in range(count):
                    idx_18 += 1
                    achados_18.append(
                        {
                            "id": f"MCR-18-{idx_18:05d}",
                            "categoria": cat,
                            "norma_origem": "LO 5001/2022",
                            "urn_origem": urn_by_sid[1001],
                            "norma_alvo": "",
                            "url_origem": "https://example.org/1001",
                            "url_alvo": "",
                            "origem_sapl_id": 1001,
                            "ano": 2022,
                            "tipo": "LO",
                            "tema": "administrativo",
                            "detalhe": f"Detalhe 18-{idx_18}",
                            "trecho": "",
                            "teorema": f"t18_{idx_18}",
                        }
                    )
            resumo_18 = {
                "normas_no_catalogo": 100,
                "normas_com_texto": 80,
                "normas_revogadas_detectadas": 5,
                "total_achados": len(achados_18),
                "por_categoria": dict(eighteen_counts),
                "por_extracao": {"verificada_no_kernel": len(achados_18)},
                "extracao": {"cached_none": 10, "none": 0, "no_pdf": 10, "placeholder": 0},
            }
            html_18 = build_site("eighteen", achados_18, resumo_18)

            # Swap counts between formatacao_artigo_lc95 (rank 1) and data_impossivel (rank 17)
            swapped_counts = [
                ("data_impossivel", 20),
                ("revogacao_duplicada", 10),
                ("formatacao_artigo_lc95", 1),
            ]
            achados_18_swapped = []
            idx_sw = 0
            for cat, count in swapped_counts:
                for _ in range(count):
                    idx_sw += 1
                    achados_18_swapped.append(
                        {
                            "id": f"MCR-SW-{idx_sw:05d}",
                            "categoria": cat,
                            "norma_origem": "LO 5001/2022",
                            "urn_origem": urn_by_sid[1001],
                            "norma_alvo": "",
                            "url_origem": "https://example.org/1001",
                            "url_alvo": "",
                            "origem_sapl_id": 1001,
                            "ano": 2022,
                            "tipo": "LO",
                            "tema": "administrativo",
                            "detalhe": f"Detalhe SW-{idx_sw}",
                            "trecho": "",
                            "teorema": f"tsw_{idx_sw}",
                        }
                    )
            resumo_18_swapped = {
                "normas_no_catalogo": 100,
                "normas_com_texto": 80,
                "normas_revogadas_detectadas": 5,
                "total_achados": len(achados_18_swapped),
                "por_categoria": dict(swapped_counts),
                "por_extracao": {"verificada_no_kernel": len(achados_18_swapped)},
                "extracao": {"cached_none": 10, "none": 0, "no_pdf": 10, "placeholder": 0},
            }
            html_18_swapped = build_site("eighteen_swapped", achados_18_swapped, resumo_18_swapped)

            probe = root / "probe_split.mjs"
            probe.write_text(
                rf"""
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

function runDashboard(htmlPath, initialHash = "#auditoria") {{
  const html = fs.readFileSync(htmlPath, "utf8");
  const baseDir = path.dirname(htmlPath);
  const assetsMatch = html.match(/<script id="site-assets" type="application\/json">([\s\S]*?)<\/script>/);
  assert.ok(assetsMatch, "embedded site-assets missing");
  const dataSrcMatch = html.match(/<script src="([^"]*assets\/data\.js[^"]*)"><\/script>/);
  const appSrcMatch = html.match(/<script src="([^"]*assets\/app\.js[^"]*)"><\/script>/);
  assert.ok(dataSrcMatch, "data.js script missing");
  assert.ok(appSrcMatch, "app.js script missing");
  const dataJs = fs.readFileSync(path.join(baseDir, dataSrcMatch[1].split("?")[0]), "utf8");
  const appJs = fs.readFileSync(path.join(baseDir, appSrcMatch[1].split("?")[0]), "utf8");

  const elements = new Map();
  const winListeners = new Map();
  const docListeners = new Map();
  const replaceCalls = [];
  const locationObj = {{ pathname: "/", search: "", hash: "" }};
  function setLoc(url) {{
    const s = String(url || "/");
    const hIdx = s.indexOf("#");
    const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
    locationObj.hash = hIdx === -1 ? "" : s.slice(hIdx);
    const qIdx = beforeHash.indexOf("?");
    locationObj.pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
    locationObj.search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
  }}
  function curUrl() {{
    return (locationObj.pathname || "/") + (locationObj.search || "") + (locationObj.hash || "");
  }}
  if (String(initialHash || "").startsWith("#")) locationObj.hash = initialHash;
  else setLoc(initialHash);
  function fireHash(h) {{
    if (String(h || "").startsWith("#")) {{
      locationObj.hash = h;
      for (const fn of winListeners.get("hashchange") || []) fn();
    }} else {{
      setLoc(h);
      for (const fn of winListeners.get("popstate") || []) fn();
    }}
  }}
  let activeEl = null;
  let nextTimerId = 1;
  const pendingTimers = new Map();
  function fakeSetTimeout(fn) {{
    const id = nextTimerId++;
    pendingTimers.set(id, fn);
    return id;
  }}
  function fakeClearTimeout(id) {{
    pendingTimers.delete(id);
  }}
  function flushTimers() {{
    const batch = [...pendingTimers.entries()];
    pendingTimers.clear();
    for (const [, fn] of batch) fn();
  }}

  function makeEl(id) {{
    const listeners = new Map();
    const attrs = new Map();
    const classes = new Set();
    let _html = "";
    let _clearBtns = [];
    let _donutFigure = null;
    let _donutSegments = [];
    let _donutTargets = [];
    let _donutLegendTargets = [];
    let _donutSmallLinks = [];
    let _rect = id === "year-tooltip" || id === "donut-tooltip"
      ? {{ width: 220, height: 100, left: 0, top: 0 }}
      : {{ width: 720, height: 240, left: 0, top: 0 }};
    const el = {{
      id,
      hidden: id === "year-tooltip" || id === "donut-tooltip",
      disabled: false,
      value: "",
      textContent: "",
      get innerHTML() {{ return _html; }},
      set innerHTML(v) {{
        _html = String(v);
        _clearBtns = [..._html.matchAll(/data-clear="([^"]+)"/g)].map(m => {{
          const b = makeEl(`clear-${{m[1]}}`);
          b.dataset.clear = m[1];
          return b;
        }});
        if (_html.includes('class="donut-figure')) {{
          _donutFigure = makeEl(`${{id}}-figure`);
          _donutSegments = [..._html.matchAll(/<(path|circle)[^>]*class="donut-segment"[^>]*data-donut-key="([^"]+)"[^>]*>/g)].map(m => {{
            const s = makeEl(`${{id}}-seg-${{m[2]}}`);
            s.setAttribute("data-donut-key", m[2]);
            s.tagName = m[1].toUpperCase();
            return s;
          }});
          _donutTargets = [..._html.matchAll(/<(a|g)[^>]*class="[^"]*donut-slice-target[^"]*"[^>]*data-donut-key="([^"]+)"([^>]*)>/g)].map((m, idx) => {{
            const t = makeEl(`${{id}}-target-${{m[2]}}`);
            t.setAttribute("data-donut-key", m[2]);
            t.tagName = m[1].toUpperCase();
            const hrefM = m[3].match(/href="([^"]+)"/);
            if (hrefM) t.setAttribute("href", hrefM[1]);
            const tabM = m[3].match(/tabindex="([^"]+)"/);
            if (tabM) t.setAttribute("tabindex", tabM[1]);
            const roleM = m[3].match(/role="([^"]+)"/);
            if (roleM) t.setAttribute("role", roleM[1]);
            const ariaLabelM = m[3].match(/aria-label="([^"]+)"/);
            if (ariaLabelM) t.setAttribute("aria-label", ariaLabelM[1]);
            const ariaDescM = m[3].match(/aria-description="([^"]+)"/);
            if (ariaDescM) t.setAttribute("aria-description", ariaDescM[1]);
            t.setRect({{ left: 200 + idx * 10, top: 240, width: 40, height: 40 }});
            return t;
          }});
          _donutLegendTargets = [..._html.matchAll(/<(a|button)[^>]*class="[^"]*donut-legend-target[^"]*"[^>]*data-donut-key="([^"]+)"([^>]*)>/g)].map((m, idx) => {{
            const lt = makeEl(`${{id}}-legend-${{m[2]}}`);
            lt.setAttribute("data-donut-key", m[2]);
            lt.tagName = m[1].toUpperCase();
            const hrefM = m[3].match(/href="([^"]+)"/);
            if (hrefM) lt.setAttribute("href", hrefM[1]);
            const ariaLabelM = m[3].match(/aria-label="([^"]+)"/);
            if (ariaLabelM) lt.setAttribute("aria-label", ariaLabelM[1]);
            const ariaDescM = m[3].match(/aria-description="([^"]+)"/);
            if (ariaDescM) lt.setAttribute("aria-description", ariaDescM[1]);
            lt.setRect({{ left: 480, top: 180 + idx * 28, width: 220, height: 24 }});
            return lt;
          }});
          _donutSmallLinks = [..._html.matchAll(/<a[^>]*class="[^"]*donut-small-slice-link[^"]*"[^>]*data-donut-key="([^"]+)"([^>]*)>/g)].map((m, idx) => {{
            const a = makeEl(`${{id}}-small-${{m[1]}}`);
            a.setAttribute("data-donut-key", m[1]);
            a.tagName = "A";
            const hrefM = m[2].match(/href="([^"]+)"/);
            if (hrefM) a.setAttribute("href", hrefM[1]);
            const ariaLabelM = m[2].match(/aria-label="([^"]+)"/);
            if (ariaLabelM) a.setAttribute("aria-label", ariaLabelM[1]);
            a.setRect({{ left: 100 + idx * 10, top: 320, width: 120, height: 28 }});
            return a;
          }});
        }} else {{
          _donutFigure = null;
          _donutSegments = [];
          _donutTargets = [];
          _donutLegendTargets = [];
          _donutSmallLinks = [];
        }}
      }},
      style: {{ display: "", left: "", top: "" }},
      dataset: {{}},
      focusCalls: 0,
      parentElement: {{ clientWidth: 720 }},
      classList: {{
        add(c) {{ classes.add(c); }},
        remove(c) {{ classes.delete(c); }},
        toggle(c, f) {{ if (f === undefined) {{ if (classes.has(c)) classes.delete(c); else classes.add(c); }} else if (f) classes.add(c); else classes.delete(c); }},
        contains(c) {{ return classes.has(c); }},
      }},
      setAttribute(k, v) {{ attrs.set(k, String(v)); }},
      getAttribute(k) {{ return attrs.has(k) ? attrs.get(k) : null; }},
      removeAttribute(k) {{ attrs.delete(k); }},
      addEventListener(type, fn) {{
        if (!listeners.has(type)) listeners.set(type, []);
        listeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        let prevented = !!ev.defaultPrevented;
        const eventObj = Object.assign({{}}, ev, {{
          get defaultPrevented() {{ return prevented; }},
          preventDefault() {{
            prevented = true;
            if (typeof ev.preventDefault === "function") ev.preventDefault();
          }},
          currentTarget: el,
          target: ev.target || el,
        }});
        for (const fn of listeners.get(type) || []) fn(eventObj);
        if (!prevented && el.tagName === "A" && el.getAttribute("href")) {{
          if (type === "click" || (type === "keydown" && eventObj.key === "Enter")) {{
            fireHash(el.getAttribute("href"));
          }}
        }}
      }},
      querySelector(sel) {{
        if (sel === ".donut-figure") return _donutFigure;
        return null;
      }},
      querySelectorAll(sel) {{
        if (sel === "button[data-clear]") return _clearBtns;
        if (sel === ".donut-segment") return _donutSegments;
        if (sel === ".donut-slice-target") return _donutTargets;
        if (sel === ".donut-legend-target") return _donutLegendTargets;
        if (sel === ".donut-small-slice-link") return _donutSmallLinks;
        return [];
      }},
      contains(node) {{
        if (!node) return false;
        return node === el || node === _donutFigure || _donutTargets.includes(node) || _donutLegendTargets.includes(node) || _donutSegments.includes(node) || _donutSmallLinks.includes(node);
      }},
      setRect(r) {{ _rect = Object.assign({{ left: 0, top: 0, width: 0, height: 0 }}, r); }},
      getBoundingClientRect() {{ return _rect; }},
      focus() {{ el.focusCalls += 1; activeEl = el; }},
      blur() {{ if (activeEl === el) activeEl = null; }},
      scrollIntoView() {{}},
      close() {{}},
      showModal() {{}},
    }};
    return el;
  }}

  function getEl(id) {{
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  }}

  getEl("site-assets").textContent = assetsMatch[1];

  const sandbox = {{
    console,
    Math,
    Date,
    JSON,
    Number,
    String,
    Array,
    Object,
    Set,
    Map,
    RegExp,
    URLSearchParams,
    Intl,
    setTimeout: fakeSetTimeout,
    clearTimeout: fakeClearTimeout,
    requestAnimationFrame(cb) {{ cb(0); return 1; }},
    cancelAnimationFrame() {{}},
    location: locationObj,
    history: {{
      replaceState(_s, _t, url) {{
        replaceCalls.push(url);
        setLoc(url);
      }},
      pushState(_s, _t, url) {{
        setLoc(url);
      }},
    }},
    localStorage: {{ getItem() {{ return null; }}, setItem() {{}} }},
    document: {{
      documentElement: makeEl("html"),
      get activeElement() {{ return activeEl; }},
      set activeElement(v) {{ activeEl = v; }},
      getElementById: getEl,
      createElement: (tag) => makeEl(tag),
      createElementNS: (_ns, tag) => makeEl(tag),
      querySelectorAll() {{ return []; }},
      addEventListener(type, fn) {{
        if (!docListeners.has(type)) docListeners.set(type, []);
        docListeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        for (const fn of docListeners.get(type) || []) fn(ev);
      }},
    }},
    window: {{
      innerWidth: 1200,
      innerHeight: 800,
      matchMedia() {{ return {{ matches: false, addEventListener() {{}} }}; }},
      addEventListener(type, fn) {{
        if (!winListeners.has(type)) winListeners.set(type, []);
        winListeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        for (const fn of winListeners.get(type) || []) fn(ev);
      }},
      scrollTo() {{}},
      getSelection() {{ return ""; }},
    }},
    fetch: async () => ({{ ok: false, status: 404, json: async () => ({{}}) }}),
  }};
  sandbox.globalThis = sandbox;
  const ctx = vm.createContext(sandbox);
  vm.runInContext(dataJs, ctx);
  vm.runInContext(appJs, ctx);
  return {{
    getEl,
    locationObj,
    curUrl,
    replaceCalls,
    sandbox,
    flushTimers,
    evalExpr(expr) {{ return vm.runInContext(expr, ctx); }},
    fireHash,
  }};
}}

// 1. Category donut (all 6 categories rendered individually, no Outras categorias / <details>) and 5-bucket extraction donut + shared hover/focus interactivity
{{
  const app = runDashboard({json.dumps(str(html_6))}, "#auditoria");
  assert.equal(app.evalExpr("activeView"), "audit");
  assert.equal(app.getEl("tab-audit").getAttribute("aria-current"), "page");
  assert.equal(app.getEl("tab-findings").getAttribute("aria-current"), null);
  assert.equal(app.getEl("view-audit").style.display, "");
  assert.equal(app.getEl("view-findings").style.display, "none");
  assert.equal(app.getEl("tab-findings-count").textContent, "10");

  const catEl = app.getEl("cat-chart");
  const catHtml = catEl.innerHTML;
  const donutTip = app.getEl("donut-tooltip");
  assert.equal(donutTip.hidden, true);
  assert.match(catHtml, /<svg class="donut-svg"[^>]*role="group"/);
  assert.doesNotMatch(catHtml, /<svg class="donut-svg"[^>]*aria-hidden=/);
  assert.match(catHtml, /<circle class="donut-track"[^>]*aria-hidden="true"/);
  assert.match(catHtml, /<div class="donut-center" aria-hidden="true">/);
  assert.doesNotMatch(catHtml, /donut-note/);
  assert.doesNotMatch(catHtml, /Selecione qualquer categoria/);
  assert.doesNotMatch(catHtml, /donut-small-slices/);
  assert.doesNotMatch(catHtml, /Fatias menores/);
  assert.doesNotMatch(catHtml, /Outras categorias/);
  assert.doesNotMatch(catHtml, /<details/);
  assert.doesNotMatch(catHtml, /stroke-dasharray=/);
  assert.match(catHtml, /<ul class="donut-legend"/);
  assert.doesNotMatch(catHtml, /donut-legend--multi/);
  assert.equal([...catHtml.matchAll(/<a class="donut-legend-target donut-legend-link"/g)].length, 6);
  assert.doesNotMatch(catHtml, /data-donut-detail/);
  assert.doesNotMatch(catHtml, /Passe o cursor ou navegue com Tab/);
  assert.doesNotMatch(catHtml, /<(?:a|g|path|circle|button)\b[^>]*\stitle="/);
  assert.equal([...catHtml.matchAll(/<span class="donut-legend-label" title="[^"]+">/g)].length, 6);
  assert.equal([...catHtml.matchAll(/<path class="donut-segment"/g)].length, 6);
  assert.equal([...catHtml.matchAll(/stroke-linecap="butt"/g)].length, 6);
  assert.equal([...catHtml.matchAll(/pointer-events="stroke"/g)].length, 6);
  assert.equal([...catHtml.matchAll(/<a class="donut-slice-target donut-slice-link"/g)].length, 6);
  assert.match(catHtml, /href="\/achados\?cat=remissao_norma_revogada"/);
  assert.match(catHtml, /href="\/achados\?cat=data_impossivel"/);
  assert.match(catHtml, /href="\/achados\?cat=lacuna_numeracao"/);
  assert.match(catHtml, /href="\/achados\?cat=alteracao_lei_revogada"/);
  assert.match(catHtml, /href="\/achados\?cat=vigencia_inconsistente"/);
  assert.match(catHtml, /href="\/achados\?cat=multa_contraditoria"/);
  assert.match(catHtml, /aria-label="[^"]*30,0%\)"/);
  assert.match(catHtml, /aria-label="[^"]*10,0%\)"/);
  // SVG decorative shapes must not be in tab order (one Tab stop per positive slice on <a>)
  assert.doesNotMatch(catHtml, /<path[^>]*tabindex=/);
  assert.doesNotMatch(catHtml, /<circle[^>]*tabindex=/);

  // Floating tooltip hover, positioning, focus precedence, and dismissal on category donut
  const catFigure = catEl.querySelector(".donut-figure");
  const catSegs = catEl.querySelectorAll(".donut-segment");
  const catTargets = catEl.querySelectorAll(".donut-slice-target");
  assert.equal(catSegs.length, 6);
  assert.equal(catTargets.length, 6);
  assert.equal(catTargets[0].tagName, "A");
  assert.match(catTargets[0].getAttribute("aria-label"), /Norma revogada: 3 \(30,0%\)/);
  assert.ok(catTargets[0].getAttribute("aria-description"));

  // Pointer hover shows floating tooltip +14px right and 12px above, flips left at right edge
  const target0 = catTargets[0];
  const seg0 = catSegs[0];
  target0.dispatchEvent("mouseenter", {{ clientX: 300, clientY: 260 }});
  assert.equal(catFigure.classList.contains("has-active"), true);
  assert.equal(seg0.classList.contains("is-active"), true);
  assert.equal(donutTip.hidden, false);
  assert.equal(donutTip.getAttribute("data-active-key"), "remissao_norma_revogada");
  assert.match(donutTip.innerHTML, /Norma revogada/);
  assert.match(donutTip.innerHTML, /30,0%/);
  assert.match(donutTip.innerHTML, /chart-tooltip-desc/);
  assert.equal(donutTip.style.left, "314px");
  assert.equal(donutTip.style.top, "148px");

  // Mousemove near right edge flips left (-tipW - 14)
  target0.dispatchEvent("mousemove", {{ clientX: 1100, clientY: 260 }});
  assert.equal(donutTip.style.left, "866px");

  // WCAG 1.4.13 hoverable tooltip without time limit: slow pointer crossing from slice into #donut-tooltip stays open
  target0.dispatchEvent("mouseenter", {{ clientX: 300, clientY: 260 }});
  assert.equal(donutTip.style.left, "314px");
  assert.equal(donutTip.style.top, "148px");
  // Leave slice & figure into the 12-16px gap toward #donut-tooltip (314..534, 148..248)
  target0.dispatchEvent("mouseleave", {{ clientX: 307, clientY: 254 }});
  catFigure.dispatchEvent("mouseleave", {{ clientX: 307, clientY: 254 }});
  // Flushing all timers simulates taking arbitrarily longer than 200ms to cross the gap
  app.flushTimers();
  assert.equal(donutTip.hidden, false);
  assert.equal(donutTip.getAttribute("data-active-key"), "remissao_norma_revogada");
  app.sandbox.document.dispatchEvent("mousemove", {{ clientX: 311, clientY: 250 }});
  app.flushTimers();
  assert.equal(donutTip.hidden, false);
  donutTip.dispatchEvent("mouseenter");
  assert.equal(donutTip.hidden, false);
  app.sandbox.document.dispatchEvent("pointerdown", {{ target: donutTip }});
  assert.equal(donutTip.hidden, false);
  // Escape dismisses immediately even while pointer is over #donut-tooltip
  app.sandbox.document.dispatchEvent("keydown", {{ key: "Escape" }});
  assert.equal(donutTip.hidden, true);

  // Moving outside the slice-to-tooltip corridor dismisses immediately
  target0.dispatchEvent("mouseenter", {{ clientX: 300, clientY: 260 }});
  target0.dispatchEvent("mouseleave", {{ clientX: 307, clientY: 254 }});
  assert.equal(donutTip.hidden, false);
  app.sandbox.document.dispatchEvent("mousemove", {{ clientX: 250, clientY: 310 }});
  assert.equal(catFigure.classList.contains("has-active"), false);
  assert.equal(seg0.classList.contains("is-active"), false);
  assert.equal(donutTip.hidden, true);
  assert.equal(donutTip.getAttribute("data-active-key"), null);

  // Leaving #donut-tooltip dismisses immediately
  target0.dispatchEvent("mouseenter", {{ clientX: 300, clientY: 260 }});
  target0.dispatchEvent("mouseleave", {{ clientX: 307, clientY: 254 }});
  donutTip.dispatchEvent("mouseenter");
  donutTip.dispatchEvent("mouseleave", {{ clientX: 600, clientY: 220 }});
  assert.equal(catFigure.classList.contains("has-active"), false);
  assert.equal(seg0.classList.contains("is-active"), false);
  assert.equal(donutTip.hidden, true);
  assert.equal(donutTip.getAttribute("data-active-key"), null);

  // Focus on target1 centers tooltip above slice; near top edge falls back below with 10px clamp
  const seg1 = catSegs[1];
  const target1 = catTargets[1];
  const seg5 = catSegs[5];
  const target5 = catTargets[5];
  target1.setRect({{ left: 300, top: 240, width: 40, height: 40 }});
  target1.dispatchEvent("focus");
  assert.equal(donutTip.hidden, false);
  assert.equal(donutTip.getAttribute("data-active-key"), "data_impossivel");
  assert.equal(donutTip.style.left, "210px");
  assert.equal(donutTip.style.top, "128px");
  target1.setRect({{ left: 20, top: 20, width: 40, height: 40 }});
  target1.dispatchEvent("focus");
  assert.equal(donutTip.style.left, "10px");
  assert.equal(donutTip.style.top, "70px");

  // Focus on target1, hover target5, then mouseleave target5 restores focused target1
  target5.dispatchEvent("mouseenter", {{ clientX: 400, clientY: 300 }});
  assert.equal(donutTip.getAttribute("data-active-key"), "vigencia_inconsistente");
  assert.match(donutTip.innerHTML, /vigencia_inconsistente/);
  assert.match(donutTip.innerHTML, /10,0%/);
  target5.dispatchEvent("mouseleave");
  app.flushTimers();
  assert.equal(donutTip.getAttribute("data-active-key"), "data_impossivel");
  assert.equal(seg1.classList.contains("is-active"), true);
  assert.equal(seg5.classList.contains("is-active"), false);

  // Figure mouseleave also restores focused target1
  target5.dispatchEvent("mouseenter", {{ clientX: 400, clientY: 300 }});
  assert.equal(donutTip.getAttribute("data-active-key"), "vigencia_inconsistente");
  catFigure.dispatchEvent("mouseleave");
  app.flushTimers();
  assert.equal(donutTip.getAttribute("data-active-key"), "data_impossivel");
  assert.equal(seg1.classList.contains("is-active"), true);

  // Escape dismisses tooltip and mouseleave does NOT resurrect dismissed focus
  app.sandbox.document.dispatchEvent("keydown", {{ key: "Escape" }});
  assert.equal(catFigure.classList.contains("has-active"), false);
  assert.equal(donutTip.hidden, true);
  assert.equal(donutTip.getAttribute("data-active-key"), null);
  catFigure.dispatchEvent("mouseleave");
  app.flushTimers();
  assert.equal(donutTip.hidden, true);

  // Blur clears focus cleanly
  target1.dispatchEvent("focus");
  assert.equal(donutTip.hidden, false);
  target1.dispatchEvent("blur");
  assert.equal(donutTip.hidden, true);

  // Extraction donut: non-link focusable targets reveal floating tooltip on hover/focus/tap without navigating
  const extEl = app.getEl("extraction-chart");
  const extHtml = extEl.innerHTML;
  assert.match(extHtml, /<svg class="donut-svg"[^>]*role="group"/);
  assert.doesNotMatch(extHtml, /<svg class="donut-svg"[^>]*aria-hidden=/);
  assert.doesNotMatch(extHtml, /<a\b/);
  assert.match(extHtml, /<ul class="donut-legend"/);
  assert.doesNotMatch(extHtml, /donut-legend--multi/);
  assert.equal([...extHtml.matchAll(/<button type="button" class="donut-legend-target"/g)].length, 5);
  assert.doesNotMatch(extHtml, /data-donut-detail/);
  assert.match(extHtml, /Texto extraído: 70 \(70,0%\)/);
  assert.match(extHtml, /PDF sem texto \/ ilegível: 12 \(12,0%\)/);
  assert.match(extHtml, /PDF indisponível no SAPL: 10 \(10,0%\)/);
  assert.match(extHtml, /Stub de migração: 3 \(3,0%\)/);
  assert.match(extHtml, /Sem link de PDF: 5 \(5,0%\)/);
  assert.doesNotMatch(extHtml, /motivo não informado/);

  const extFigure = extEl.querySelector(".donut-figure");
  const extSegs = extEl.querySelectorAll(".donut-segment");
  const extTargets = extEl.querySelectorAll(".donut-slice-target");
  assert.equal(extSegs.length, 5);
  assert.equal(extTargets.length, 5);
  assert.equal(extTargets[0].tagName, "G");
  assert.equal(extTargets[0].getAttribute("tabindex"), "0");
  extTargets[1].dispatchEvent("focus");
  assert.equal(extFigure.classList.contains("has-active"), true);
  assert.equal(extSegs[1].classList.contains("is-active"), true);
  assert.equal(donutTip.hidden, false);
  assert.match(donutTip.innerHTML, /PDF sem texto \/ ilegível/);
  assert.match(donutTip.innerHTML, /12,0%/);
  assert.doesNotMatch(donutTip.innerHTML, /filtrar achados/i);

  // Tap/click on extraction slice keeps tooltip visible without changing URL
  extTargets[2].dispatchEvent("touchstart");
  extTargets[2].dispatchEvent("click");
  assert.equal(app.curUrl(), "/auditoria");
  assert.equal(donutTip.hidden, false);
  assert.match(donutTip.innerHTML, /PDF indisponível no SAPL/);

  // Slice-to-hole mouseleave on extraction donut restores focused slice
  extTargets[0].dispatchEvent("mouseenter", {{ clientX: 320, clientY: 260 }});
  assert.match(donutTip.innerHTML, /Texto extraído/);
  extTargets[0].dispatchEvent("mouseleave");
  app.flushTimers();
  assert.equal(extSegs[1].classList.contains("is-active"), true);
  assert.match(donutTip.innerHTML, /PDF sem texto \/ ilegível/);

  // Rerendering cat-chart resets cat-chart WITHOUT hiding extraction-chart's active tooltip
  app.evalExpr("renderCatChart()");
  assert.equal(donutTip.hidden, false);
  assert.match(donutTip.innerHTML, /PDF sem texto \/ ilegível/);

  // Empty data on cat-chart also does NOT hide extraction-chart's active tooltip
  app.evalExpr('renderDonutChart(document.getElementById("cat-chart"), {{ total: 0, slices: [] }})');
  assert.equal(donutTip.hidden, false);
  assert.match(donutTip.innerHTML, /PDF sem texto \/ ilegível/);
  app.evalExpr("renderCatChart()");

  // Scroll and outside pointerdown hide active tooltip; inside pointerdown preserves it
  app.sandbox.document.dispatchEvent("pointerdown", {{ target: extTargets[1] }});
  assert.equal(donutTip.hidden, false);
  app.sandbox.document.dispatchEvent("pointerdown", {{ target: app.getEl("view-audit") }});
  assert.equal(donutTip.hidden, true);
  extTargets[1].dispatchEvent("focus");
  assert.equal(donutTip.hidden, false);
  app.sandbox.window.dispatchEvent("scroll");
  assert.equal(donutTip.hidden, true);

  // Real click on category slice <a> navigates, filters findings, and hides tooltip
  const freshCatTargets = app.getEl("cat-chart").querySelectorAll(".donut-slice-target");
  const multaTarget = freshCatTargets.find(t => t.getAttribute("data-donut-key") === "multa_contraditoria");
  assert.ok(multaTarget);
  multaTarget.dispatchEvent("mouseenter", {{ clientX: 300, clientY: 260 }});
  assert.equal(donutTip.hidden, false);
  multaTarget.dispatchEvent("click", {{ button: 0 }});
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(app.evalExpr("state.cat"), "multa_contraditoria");
  assert.equal(app.evalExpr("filteredRows().length"), 1);
  assert.equal(donutTip.hidden, true);

  // Return to #auditoria and test Enter activation on category slice <a>
  app.fireHash("#auditoria");
  assert.equal(app.evalExpr("activeView"), "audit");
  const dataTarget = app.getEl("cat-chart").querySelectorAll(".donut-slice-target").find(t => t.getAttribute("data-donut-key") === "data_impossivel");
  assert.ok(dataTarget);
  dataTarget.dispatchEvent("focus");
  assert.equal(donutTip.hidden, false);
  dataTarget.dispatchEvent("keydown", {{ key: "Enter" }});
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(app.evalExpr("state.cat"), "data_impossivel");
  assert.equal(donutTip.hidden, true);

  // Route exit from #auditoria clears active donut tooltip
  app.fireHash("#auditoria");
  app.getEl("extraction-chart").querySelectorAll(".donut-slice-target")[0].dispatchEvent("mouseenter", {{ clientX: 300, clientY: 260 }});
  assert.equal(donutTip.hidden, false);
  app.fireHash("#achados");
  assert.equal(donutTip.hidden, true);

  // Return to #auditoria for remaining routing checks
  app.fireHash("#auditoria");
  assert.equal(app.evalExpr("activeView"), "audit");

  // "/" shortcut on #auditoria does NOT focus #q or #law-q
  app.sandbox.document.activeElement = null;
  app.sandbox.document.dispatchEvent("keydown", {{ key: "/", preventDefault() {{}} }});
  assert.equal(app.getEl("q").focusCalls, 0);
  assert.equal(app.getEl("law-q").focusCalls, 0);

  // Bare #auditoria? stays on Auditoria (no redirect to #achados)
  app.fireHash("#auditoria?");
  assert.equal(app.evalExpr("activeView"), "audit");

  // Legislature drill-down #achados?leg=15 switches to findings, populates #audit-leg, filters rows, renders chip
  app.fireHash("#achados?leg=15");
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(app.getEl("tab-findings").getAttribute("aria-current"), "page");
  assert.equal(app.getEl("view-findings").style.display, "");
  assert.equal(app.getEl("view-audit").style.display, "none");
  assert.equal(app.evalExpr("state.leg"), 15);
  assert.equal(app.getEl("audit-leg").value, "15");
  assert.equal(app.getEl("audit-leg-field").hidden, false);
  assert.equal(app.evalExpr("filteredRows().length"), 5);
  assert.match(app.getEl("active-filters").innerHTML, /Legislatura: 2021-2024/);

  // "/" shortcut on #achados focuses #q
  app.sandbox.document.activeElement = null;
  app.sandbox.document.dispatchEvent("keydown", {{ key: "/", preventDefault() {{}} }});
  assert.equal(app.getEl("q").focusCalls, 1);

  // Removing leg chip clears state.leg and URL
  const legClear = app.getEl("active-filters").querySelectorAll("button[data-clear]").find(b => b.dataset.clear === "leg");
  assert.ok(legClear);
  legClear.dispatchEvent("click");
  assert.equal(app.evalExpr("state.leg"), 0);
  assert.equal(app.getEl("audit-leg").value, "0");
  assert.equal(app.curUrl(), "/achados");

  // Changing #audit-leg dropdown filters rows and updates URL
  app.getEl("audit-leg").value = "16";
  app.getEl("audit-leg").dispatchEvent("change", {{ target: app.getEl("audit-leg") }});
  assert.equal(app.evalExpr("state.leg"), 16);
  assert.equal(app.evalExpr("filteredRows().length"), 3);
  assert.equal(app.curUrl(), "/achados?leg=16");

  // Legacy #auditoria?categoria=...&law=...&leg=... redirects via history.replaceState to canonical /achados?...
  const replacesBefore = app.replaceCalls.length;
  app.fireHash("#auditoria?categoria=data_impossivel&law=1002&leg=16");
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(app.curUrl(), "/achados?lei=1002&cat=data_impossivel&leg=16");
  assert.ok(app.replaceCalls.length > replacesBefore);
  assert.equal(app.evalExpr("state.lei"), 1002);
  assert.equal(app.evalExpr("state.cat"), "data_impossivel");
  assert.equal(app.evalExpr("state.leg"), 16);

  // Invalid leg params are rejected cleanly
  app.fireHash("/achados?leg=99");
  assert.equal(app.evalExpr("state.leg"), 0);
  assert.equal(app.curUrl(), "/achados");
}}

// 2. Single-slice 100% category donut uses full <circle> (no stroke-dasharray) and legacy residual extraction bucket
{{
  const app = runDashboard({json.dumps(str(html_1))}, "#auditoria");
  const catHtml = app.getEl("cat-chart").innerHTML;
  assert.equal([...catHtml.matchAll(/<circle\b/g)].length, 2); // track + 100% ring
  assert.doesNotMatch(catHtml, /stroke-dasharray=/);
  assert.doesNotMatch(catHtml, /Outras categorias/);
  assert.doesNotMatch(catHtml, /<details/);

  const extHtml = app.getEl("extraction-chart").innerHTML;
  assert.match(extHtml, /Sem texto \(motivo não informado\)/);
  assert.match(extHtml, /60/);
}}

// 3. Empty findings (0) + inconsistent extraction (sum > normas_no_catalogo) fallback
{{
  const app = runDashboard({json.dumps(str(html_inconsistent))}, "#auditoria");
  const catHtml = app.getEl("cat-chart").innerHTML;
  assert.doesNotMatch(catHtml, /<svg/);
  assert.match(catHtml, /Nenhum achado/);

  const extHtml = app.getEl("extraction-chart").innerHTML;
  assert.match(extHtml, /inconsistente/i);
  assert.match(extHtml, /Sem texto extraído/);
  assert.doesNotMatch(extHtml, /NaN/);
}}

// 4. Empty catalog (normas_no_catalogo == 0) renders extraction empty state cleanly
{{
  const app = runDashboard({json.dumps(str(html_zero))}, "#auditoria");
  const extHtml = app.getEl("extraction-chart").innerHTML;
  assert.doesNotMatch(extHtml, /<svg/);
  assert.doesNotMatch(extHtml, /NaN/);
}}

// 5. 18-category distribution (including 1-finding slices): no Outras categorias, 18 unique stable-by-ID colors, zero-count registry entries omitted
{{
  const app18 = runDashboard({json.dumps(str(html_18))}, "#auditoria");
  const catHtml18 = app18.getEl("cat-chart").innerHTML;
  assert.equal(app18.getEl("cat-meta").textContent, "18 categorias");
  assert.doesNotMatch(catHtml18, /Outras categorias/);
  assert.doesNotMatch(catHtml18, /<details/);
  // Zero-count registered category must NOT be materialized
  assert.doesNotMatch(catHtml18, /hierarquia_normativa/);
  assert.doesNotMatch(catHtml18, /palavra_repetida/);

  const segMatches18 = [...catHtml18.matchAll(/<path class="donut-segment" data-donut-key="([^"]+)"[^>]*stroke="([^"]+)"/g)];
  assert.equal(segMatches18.length, 18);
  assert.match(catHtml18, /<ul class="donut-legend donut-legend--multi"/);
  const legendTargets18 = app18.getEl("cat-chart").querySelectorAll(".donut-legend-target");
  assert.equal(legendTargets18.length, 18);
  const revDupLegend = legendTargets18.find(t => t.getAttribute("data-donut-key") === "revogacao_duplicada");
  assert.ok(revDupLegend);
  const segByKey18 = new Map(app18.getEl("cat-chart").querySelectorAll(".donut-segment").map(s => [s.getAttribute("data-donut-key"), s]));
  revDupLegend.dispatchEvent("mouseenter", {{ clientX: 500, clientY: 220 }});
  assert.equal(segByKey18.get("revogacao_duplicada").classList.contains("is-active"), true);
  assert.equal(revDupLegend.classList.contains("is-active"), true);
  assert.equal(app18.getEl("donut-tooltip").hidden, false);
  revDupLegend.dispatchEvent("mouseleave", {{ clientX: 50, clientY: 50 }});
  app18.flushTimers();
  assert.equal(app18.getEl("donut-tooltip").hidden, true);
  const colorByCat18 = new Map(segMatches18.map(m => [m[1], m[2]]));
  // All 18 categories must have distinct colors (no palette recycling)
  assert.equal(new Set(colorByCat18.values()).size, 18);
  // 1-finding slices must have valid SVG arc targets and NO fallback pill list or hint text below the donut
  assert.match(catHtml18, /href="\/achados\?cat=data_impossivel"/);
  assert.match(catHtml18, /href="\/achados\?cat=revogacao_duplicada"/);
  assert.doesNotMatch(catHtml18, /donut-small-slices/);
  assert.doesNotMatch(catHtml18, /donut-small-slice-link/);
  assert.doesNotMatch(catHtml18, /Fatias menores/);
  assert.doesNotMatch(catHtml18, /Selecione qualquer categoria/);
  assert.doesNotMatch(catHtml18, /donut-note/);
  assert.equal(app18.getEl("cat-chart").querySelectorAll(".donut-small-slice-link").length, 0);
  const revDupTarget = app18.getEl("cat-chart").querySelectorAll(".donut-slice-target").find(t => t.getAttribute("data-donut-key") === "revogacao_duplicada");
  assert.ok(revDupTarget);
  const tip18 = app18.getEl("donut-tooltip");
  revDupTarget.dispatchEvent("mouseenter", {{ clientX: 200, clientY: 320 }});
  assert.equal(tip18.hidden, false);
  assert.equal(tip18.getAttribute("data-active-key"), "revogacao_duplicada");
  revDupTarget.dispatchEvent("click", {{ button: 0 }});
  assert.equal(app18.evalExpr("activeView"), "findings");
  assert.equal(app18.evalExpr("state.cat"), "revogacao_duplicada");
  assert.equal(app18.evalExpr("filteredRows().length"), 1);
  assert.equal(tip18.hidden, true);

  // Rank-independent stable colors: swapping counts keeps exact same color per category ID
  const appSwapped = runDashboard({json.dumps(str(html_18_swapped))}, "#auditoria");
  const catHtmlSwapped = appSwapped.getEl("cat-chart").innerHTML;
  const segMatchesSwapped = [...catHtmlSwapped.matchAll(/<path class="donut-segment" data-donut-key="([^"]+)"[^>]*stroke="([^"]+)"/g)];
  assert.equal(segMatchesSwapped.length, 3);
  const colorByCatSwapped = new Map(segMatchesSwapped.map(m => [m[1], m[2]]));
  assert.equal(colorByCatSwapped.get("formatacao_artigo_lc95"), colorByCat18.get("formatacao_artigo_lc95"));
  assert.equal(colorByCatSwapped.get("data_impossivel"), colorByCat18.get("data_impossivel"));
  assert.equal(colorByCatSwapped.get("revogacao_duplicada"), colorByCat18.get("revogacao_duplicada"));
}}
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(probe)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f"node probe failed:\n{res.stdout}\n{res.stderr}")

    def test_legislature_drilldown_matches_aggregate_and_excludes_unidentified_year_rows(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data"
            data_dir.mkdir(parents=True)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            out_html = root / "site" / "index.html"
            out_html.parent.mkdir(parents=True)

            catalog = [
                NormaMeta(
                    source_id=2001,
                    tipo_id=1,
                    tipo_sigla="LO",
                    tipo_descricao="Lei Ordinária",
                    numero="100",
                    ano=2022,
                    data="2022-05-10",
                    data_publicacao=None,
                    ementa="Lei com data válida",
                    urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-05-10;100",
                    url_norma="https://example.org/norma/2001",
                    url_pdf="https://example.org/2001.pdf",
                ),
                NormaMeta(
                    source_id=2002,
                    tipo_id=1,
                    tipo_sigla="LO",
                    tipo_descricao="Lei Ordinária",
                    numero="101",
                    ano=2022,
                    data="",
                    data_publicacao=None,
                    ementa="Lei sem data no catálogo",
                    urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022;101",
                    url_norma="https://example.org/norma/2002",
                    url_pdf="https://example.org/2002.pdf",
                ),
                NormaMeta(
                    source_id=2003,
                    tipo_id=1,
                    tipo_sigla="LO",
                    tipo_descricao="Lei Ordinária",
                    numero="102",
                    ano=2022,
                    data="data-invalida",
                    data_publicacao=None,
                    ementa="Lei com data inválida no catálogo",
                    urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022;102",
                    url_norma="https://example.org/norma/2003",
                    url_pdf="https://example.org/2003.pdf",
                ),
            ]
            save_catalog(catalog, data_dir / "catalog.json")

            achados = [
                {
                    "id": "MCR-2022-VALID",
                    "categoria": "data_impossivel",
                    "grau": "certo",
                    "norma_origem": "LO 100/2022",
                    "urn_origem": catalog[0].urn,
                    "url_origem": catalog[0].url_norma,
                    "detalhe": "Data impossível em norma com data válida",
                    "teorema": "t_valid",
                    "evidencia": "kernel_verified",
                    "extracao": "verificada_no_kernel",
                },
                {
                    "id": "MCR-2022-MISSING",
                    "categoria": "data_impossivel",
                    "grau": "certo",
                    "norma_origem": "LO 101/2022",
                    "urn_origem": catalog[1].urn,
                    "url_origem": catalog[1].url_norma,
                    "detalhe": "Data impossível em norma sem data de catálogo",
                    "teorema": "t_missing",
                    "evidencia": "kernel_verified",
                    "extracao": "verificada_no_kernel",
                },
                {
                    "id": "MCR-2022-INVALID",
                    "categoria": "data_impossivel",
                    "grau": "certo",
                    "norma_origem": "LO 102/2022",
                    "urn_origem": catalog[2].urn,
                    "url_origem": catalog[2].url_norma,
                    "detalhe": "Data impossível em norma com data inválida",
                    "teorema": "t_invalid",
                    "evidencia": "kernel_verified",
                    "extracao": "verificada_no_kernel",
                },
            ]
            resumo = {
                "normas_no_catalogo": 3,
                "normas_com_texto": 3,
                "total_achados": 3,
                "por_categoria": {"data_impossivel": 3},
                "extracao": {},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")
            generate_site(res_dir, out_html, data_dir=data_dir)

            probe = root / "probe_leg_parity.mjs"
            probe.write_text(
                rf"""
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

const htmlPath = {json.dumps(str(out_html))};
const html = fs.readFileSync(htmlPath, "utf8");
const baseDir = path.dirname(htmlPath);
const assetsMatch = html.match(/<script id="site-assets" type="application\/json">([\s\S]*?)<\/script>/);
assert.ok(assetsMatch);
const dataSrcMatch = html.match(/<script src="([^"]*assets\/data\.js[^"]*)"><\/script>/);
const appSrcMatch = html.match(/<script src="([^"]*assets\/app\.js[^"]*)"><\/script>/);
assert.ok(dataSrcMatch);
assert.ok(appSrcMatch);
const dataJs = fs.readFileSync(path.join(baseDir, dataSrcMatch[1].split("?")[0]), "utf8");
const appJs = fs.readFileSync(path.join(baseDir, appSrcMatch[1].split("?")[0]), "utf8");

const elements = new Map();
function makeEl(id) {{
  let _html = "";
  const attrs = new Map();
  const classes = new Set();
  return {{
    id,
    hidden: false,
    disabled: false,
    value: "",
    textContent: "",
    get innerHTML() {{ return _html; }},
    set innerHTML(v) {{ _html = String(v); }},
    style: {{ display: "" }},
    dataset: {{}},
    parentElement: {{ clientWidth: 720 }},
    classList: {{
      add(c) {{ classes.add(c); }},
      remove(c) {{ classes.delete(c); }},
      toggle(c, f) {{ if (f === undefined) {{ if (classes.has(c)) classes.delete(c); else classes.add(c); }} else if (f) classes.add(c); else classes.delete(c); }},
      contains(c) {{ return classes.has(c); }},
    }},
    setAttribute(k, v) {{ attrs.set(k, String(v)); }},
    getAttribute(k) {{ return attrs.has(k) ? attrs.get(k) : null; }},
    removeAttribute(k) {{ attrs.delete(k); }},
    addEventListener() {{}},
    querySelector() {{ return null; }},
    querySelectorAll() {{ return []; }},
    closest() {{ return null; }},
    focus() {{}},
    scrollIntoView() {{}},
    getBoundingClientRect() {{ return {{ width: 720, height: 240 }}; }},
  }};
}}
function getEl(id) {{
  if (!elements.has(id)) elements.set(id, makeEl(id));
  return elements.get(id);
}}
getEl("site-assets").textContent = assetsMatch[1];

const winListeners = new Map();
const locationObj = {{ hash: "", pathname: "/auditoria", search: "" }};
function setLoc(url) {{
  const s = String(url || "/");
  const hIdx = s.indexOf("#");
  const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
  locationObj.hash = hIdx === -1 ? "" : s.slice(hIdx);
  const qIdx = beforeHash.indexOf("?");
  locationObj.pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
  locationObj.search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
}}
const sandbox = {{
  console,
  URLSearchParams,
  setTimeout,
  clearTimeout,
  requestAnimationFrame: fn => fn(),
  location: locationObj,
  history: {{
    replaceState(_s, _t, url) {{ setLoc(url); }},
    pushState(_s, _t, url) {{ setLoc(url); }},
  }},
  window: {{
    innerWidth: 1200,
    addEventListener(type, fn) {{
      if (!winListeners.has(type)) winListeners.set(type, []);
      winListeners.get(type).push(fn);
    }},
    scrollTo() {{}},
  }},
  document: {{
    activeElement: null,
    body: {{ style: {{ overflow: "" }} }},
    getElementById: getEl,
    querySelector() {{ return null; }},
    querySelectorAll() {{ return []; }},
    addEventListener() {{}},
  }},
  fetch: async () => ({{ ok: false, status: 404, json: async () => ({{}}), text: async () => "" }}),
}};
sandbox.window.location = locationObj;
sandbox.window.history = sandbox.history;
sandbox.globalThis = sandbox;
const ctx = vm.createContext(sandbox);
vm.runInContext(dataJs, ctx);
vm.runInContext(appJs, ctx);

// Chart aggregate has 1 in 15ª Legislatura and 2 in Período não identificado
const legChartHtml = getEl("legislature-chart").innerHTML;
const leg15Link = legChartHtml.match(/<a class="legislature-bar-link" href="(\/achados\?leg=15)">([\s\S]*?)<\/a>/);
assert.ok(leg15Link, "15ª Legislatura bar link missing");
assert.match(leg15Link[2], /2021-2024/);
assert.match(leg15Link[2], /<span class="legislature-bar-count">1<\/span>/);
assert.match(legChartHtml, /Período não identificado[\s\S]*?<span class="legislature-bar-count">2<\/span>/);

// Following the bar link returns ONLY MCR-2022-VALID (never the unidentified 2022 findings)
setLoc(leg15Link[1]);
for (const fn of winListeners.get("popstate") || []) fn();
const reachedIds = Array.from(vm.runInContext("filteredRows().map(r => r.id)", ctx));
assert.deepEqual(reachedIds, ["MCR-2022-VALID"]);
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(probe)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f"node probe failed:\n{res.stdout}\n{res.stderr}")

    def test_extraction_donut_cache_hit_blank_url_and_skip_download_label(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data"
            pdf_dir = data_dir / "pdfs"
            txt_dir = data_dir / "txt"
            pdf_dir.mkdir(parents=True)
            txt_dir.mkdir(parents=True)

            # 1 blank-URL law with cached text, 1 blank-URL law with no PDF, 1 URL-present law with no local PDF
            catalog = [
                NormaMeta(
                    source_id=3001,
                    tipo_id=1,
                    tipo_sigla="LO",
                    tipo_descricao="Lei Ordinária",
                    numero="1",
                    ano=2022,
                    data="2022-01-10",
                    data_publicacao=None,
                    ementa="Blank URL with cached text",
                    urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-01-10;1",
                    url_norma="https://example.org/norma/3001",
                    url_pdf="",
                ),
                NormaMeta(
                    source_id=3002,
                    tipo_id=1,
                    tipo_sigla="LO",
                    tipo_descricao="Lei Ordinária",
                    numero="2",
                    ano=2022,
                    data="2022-01-11",
                    data_publicacao=None,
                    ementa="Blank URL with no PDF",
                    urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-01-11;2",
                    url_norma="https://example.org/norma/3002",
                    url_pdf="",
                ),
                NormaMeta(
                    source_id=3003,
                    tipo_id=1,
                    tipo_sigla="LO",
                    tipo_descricao="Lei Ordinária",
                    numero="3",
                    ano=2022,
                    data="2022-01-12",
                    data_publicacao=None,
                    ementa="Has URL but no local PDF",
                    urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-01-12;3",
                    url_norma="https://example.org/norma/3003",
                    url_pdf="https://example.org/3003.pdf",
                ),
            ]
            save_catalog(catalog, data_dir / "catalog.json")
            (txt_dir / "3001.txt").write_text("Art. 1º Lei com texto em cache.", encoding="utf-8")

            parsed_by_urn, usable_ids, counts = extract_corpus_texts(
                catalog,
                pdf_dir,
                txt_dir,
                skip_download=True,
                use_ocr=False,
                workers=1,
            )
            self.assertEqual(len(parsed_by_urn), 1)
            self.assertEqual(usable_ids, {3001})
            self.assertEqual(counts["cached"], 1)
            self.assertEqual(counts["no_pdf"], 2)
            self.assertEqual(counts["sem_url_pdf"], 2)
            self.assertEqual(counts["no_pdf_sem_url"], 1)
            self.assertIs(counts["skip_download"], True)

            def render_site(name: str, extracao: dict, *, site_data_dir: Path | None = data_dir) -> Path:
                res_dir = root / f"res_{name}"
                res_dir.mkdir(parents=True)
                out_html = root / f"site_{name}" / "index.html"
                out_html.parent.mkdir(parents=True)
                resumo = {
                    "normas_no_catalogo": 3,
                    "normas_com_texto": 1,
                    "total_achados": 0,
                    "por_categoria": {},
                    "extracao": extracao,
                }
                (res_dir / "achados.json").write_text("[]", encoding="utf-8")
                (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")
                generate_site(res_dir, out_html, data_dir=site_data_dir)
                return out_html

            html_fresh = render_site("fresh", counts)
            legacy_counts = {k: v for k, v in counts.items() if k not in {"no_pdf_sem_url", "skip_download"}}
            empty_data_dir = root / "empty_data"
            empty_data_dir.mkdir(parents=True)
            html_legacy_no_catalog = render_site("legacy_no_cat", legacy_counts, site_data_dir=empty_data_dir)
            # Mutate local cache after analysis (delete cached txt for blank-URL law 3001)
            (txt_dir / "3001.txt").unlink()
            html_legacy_changed_cache = render_site("legacy_changed_cache", legacy_counts, site_data_dir=data_dir)

            probe = root / "probe_ext_cache.mjs"
            probe.write_text(
                rf"""
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

function renderExtractionHtml(htmlPath) {{
  const html = fs.readFileSync(htmlPath, "utf8");
  const baseDir = path.dirname(htmlPath);
  const assetsMatch = html.match(/<script id="site-assets" type="application\/json">([\s\S]*?)<\/script>/);
  assert.ok(assetsMatch);
  const dataSrcMatch = html.match(/<script src="([^"]*assets\/data\.js[^"]*)"><\/script>/);
  const appSrcMatch = html.match(/<script src="([^"]*assets\/app\.js[^"]*)"><\/script>/);
  assert.ok(dataSrcMatch);
  assert.ok(appSrcMatch);
  const dataJs = fs.readFileSync(path.join(baseDir, dataSrcMatch[1].split("?")[0]), "utf8");
  const appJs = fs.readFileSync(path.join(baseDir, appSrcMatch[1].split("?")[0]), "utf8");
  const elements = new Map();
  function makeEl(id) {{
    let _html = "";
    const attrs = new Map();
    const classes = new Set();
    return {{
      id,
      hidden: false,
      disabled: false,
      value: "",
      textContent: "",
      get innerHTML() {{ return _html; }},
      set innerHTML(v) {{ _html = String(v); }},
      style: {{ display: "" }},
      dataset: {{}},
      parentElement: {{ clientWidth: 720 }},
      classList: {{
        add(c) {{ classes.add(c); }},
        remove(c) {{ classes.delete(c); }},
        toggle(c, f) {{ if (f === undefined) {{ if (classes.has(c)) classes.delete(c); else classes.add(c); }} else if (f) classes.add(c); else classes.delete(c); }},
        contains(c) {{ return classes.has(c); }},
      }},
      setAttribute(k, v) {{ attrs.set(k, String(v)); }},
      getAttribute(k) {{ return attrs.has(k) ? attrs.get(k) : null; }},
      removeAttribute(k) {{ attrs.delete(k); }},
      addEventListener() {{}},
      querySelector() {{ return null; }},
      querySelectorAll() {{ return []; }},
      closest() {{ return null; }},
      focus() {{}},
      scrollIntoView() {{}},
      getBoundingClientRect() {{ return {{ width: 720, height: 240 }}; }},
    }};
  }}
  function getEl(id) {{
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  }}
  getEl("site-assets").textContent = assetsMatch[1];
  const locationObj = {{ hash: "#auditoria", pathname: "/index.html", search: "" }};
  const sandbox = {{
    console,
    URLSearchParams,
    setTimeout,
    clearTimeout,
    requestAnimationFrame: fn => fn(),
    location: locationObj,
    history: {{ replaceState() {{}} }},
    window: {{ innerWidth: 1200, addEventListener() {{}}, scrollTo() {{}} }},
    document: {{
      activeElement: null,
      body: {{ style: {{ overflow: "" }} }},
      getElementById: getEl,
      querySelector() {{ return null; }},
      querySelectorAll() {{ return []; }},
      addEventListener() {{}},
    }},
    fetch: async () => ({{ ok: false, status: 404, json: async () => ({{}}), text: async () => "" }}),
  }};
  sandbox.window.location = locationObj;
  sandbox.window.history = sandbox.history;
  sandbox.globalThis = sandbox;
  const ctx = vm.createContext(sandbox);
  vm.runInContext(dataJs, ctx);
  vm.runInContext(appJs, ctx);
  return getEl("extraction-chart").innerHTML;
}}

// Persisted intersection splits no_pdf cleanly into 1 absent local PDF + 1 missing link
const freshHtml = renderExtractionHtml({json.dumps(str(html_fresh))});
assert.doesNotMatch(freshHtml, /inconsistente/i);
assert.doesNotMatch(freshHtml, /PDF indisponível no SAPL/);
assert.doesNotMatch(freshHtml, /Sem PDF disponível/);
assert.match(freshHtml, /aria-label="Texto extraído: 1 \(33,3%\)"/);
assert.match(freshHtml, /aria-label="PDF ausente localmente: 1 \(33,3%\)"/);
assert.match(freshHtml, /aria-label="Sem link de PDF: 1 \(33,3%\)"/);

// Legacy artifacts without persisted no_pdf_sem_url (no catalog OR changed cache) keep no_pdf combined
for (const htmlPath of [{json.dumps(str(html_legacy_no_catalog))}, {json.dumps(str(html_legacy_changed_cache))}]) {{
  const legacyHtml = renderExtractionHtml(htmlPath);
  assert.doesNotMatch(legacyHtml, /inconsistente/i);
  assert.doesNotMatch(legacyHtml, /PDF indisponível no SAPL/);
  assert.doesNotMatch(legacyHtml, /Sem link de PDF/);
  assert.match(legacyHtml, /aria-label="Texto extraído: 1 \(33,3%\)"/);
  assert.match(legacyHtml, /aria-label="Sem PDF disponível: 2 \(66,7%\)"/);
}}
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(probe)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f"node probe failed:\n{res.stdout}\n{res.stderr}")


class _HeadParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.html_lang: str | None = None
        self.in_head = False
        self.in_title = False
        self.titles: list[str] = []
        self._title_chunks: list[str] = []
        self.metas: list[dict[str, str | None]] = []
        self.links: list[dict[str, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "html":
            self.html_lang = attr_map.get("lang")
        elif tag == "head":
            self.in_head = True
        elif self.in_head:
            if tag == "title":
                self.in_title = True
                self._title_chunks = []
            elif tag == "meta":
                self.metas.append(attr_map)
            elif tag == "link":
                self.links.append(attr_map)

    def handle_endtag(self, tag: str) -> None:
        if tag == "head":
            self.in_head = False
        elif tag == "title" and self.in_title:
            self.in_title = False
            self.titles.append("".join(self._title_chunks))

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self._title_chunks.append(data)


class TestSiteSocialMetaTags(unittest.TestCase):
    def test_generated_head_social_and_seo_meta_tags(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir()
            (res_dir / "achados.json").write_text("[]", encoding="utf-8")
            (res_dir / "resumo.json").write_text(
                json.dumps({"total_achados": 0, "por_categoria": {}, "por_grau": {}}),
                encoding="utf-8",
            )
            out_html = root / "docs" / "index.html"
            generate_site(res_dir, out_html, data_dir=root / "missing-data")

            parser = _HeadParser()
            parser.feed(out_html.read_text(encoding="utf-8"))

        expected_title = "Auditoria da legislação de Marechal Cândido Rondon"
        self.assertEqual(SITE_TITLE, expected_title)
        self.assertEqual(SITE_NAME, expected_title)
        self.assertIn(expected_title, SITE_SOCIAL_IMAGE_ALT)

        self.assertEqual(parser.html_lang, "pt-BR")
        self.assertEqual(parser.titles, [expected_title])

        charset_metas = [m for m in parser.metas if "charset" in m]
        self.assertEqual(len(charset_metas), 1)
        self.assertEqual(charset_metas[0]["charset"], "utf-8")

        by_name: dict[str, list[dict[str, str | None]]] = {}
        by_prop: dict[str, list[dict[str, str | None]]] = {}
        for m in parser.metas:
            if m.get("name"):
                by_name.setdefault(m["name"], []).append(m)
            if m.get("property"):
                by_prop.setdefault(m["property"], []).append(m)

        self.assertEqual(len(by_name.get("viewport", [])), 1)
        self.assertEqual(by_name.get("description"), [{"name": "description", "content": SITE_DESCRIPTION}])

        expected_light_bg, expected_dark_bg = _extract_theme_bg_colors(
            SITE_STYLES_PATH.read_text(encoding="utf-8")
        )
        self.assertEqual(expected_light_bg.lower(), "#fcf9f3")
        self.assertEqual(expected_dark_bg.lower(), "#10100f")
        theme_colors = by_name.get("theme-color", [])
        self.assertEqual(len(theme_colors), 2)
        theme_by_media = {m.get("media"): m.get("content") for m in theme_colors}
        self.assertEqual(
            theme_by_media,
            {
                "(prefers-color-scheme: light)": expected_light_bg,
                "(prefers-color-scheme: dark)": expected_dark_bg,
            },
        )

        canonicals = [lnk for lnk in parser.links if lnk.get("rel") == "canonical"]
        self.assertEqual(canonicals, [{"rel": "canonical", "href": SITE_URL}])
        self.assertEqual(SITE_URL, "https://mcr.lean.caarlos0.dev/")

        icons = [lnk for lnk in parser.links if lnk.get("rel") == "icon"]
        self.assertEqual(icons, [{"rel": "icon", "href": "./favicon.svg", "type": "image/svg+xml"}])

        expected_og = {
            "og:type": "website",
            "og:site_name": expected_title,
            "og:locale": "pt_BR",
            "og:title": expected_title,
            "og:description": SITE_DESCRIPTION,
            "og:url": SITE_URL,
            "og:image": SITE_SOCIAL_IMAGE_URL,
            "og:image:type": "image/png",
            "og:image:width": str(SITE_SOCIAL_IMAGE_WIDTH),
            "og:image:height": str(SITE_SOCIAL_IMAGE_HEIGHT),
            "og:image:alt": SITE_SOCIAL_IMAGE_ALT,
        }
        self.assertEqual(set(by_prop.keys()), set(expected_og.keys()))
        for prop, expected_val in expected_og.items():
            self.assertEqual(len(by_prop[prop]), 1, f"duplicate {prop}")
            self.assertEqual(by_prop[prop][0].get("content"), expected_val)

        expected_twitter = {
            "twitter:card": "summary_large_image",
            "twitter:title": expected_title,
            "twitter:description": SITE_DESCRIPTION,
            "twitter:image": SITE_SOCIAL_IMAGE_URL,
            "twitter:image:alt": SITE_SOCIAL_IMAGE_ALT,
        }
        twitter_keys = {k for k in by_name if k.startswith("twitter:")}
        self.assertEqual(twitter_keys, set(expected_twitter.keys()))
        self.assertNotIn("twitter:site", by_name)
        self.assertNotIn("twitter:creator", by_name)
        for name, expected_val in expected_twitter.items():
            self.assertEqual(len(by_name[name]), 1, f"duplicate {name}")
            self.assertEqual(by_name[name][0].get("content"), expected_val)

        for value in [SITE_TITLE, SITE_NAME, SITE_DESCRIPTION, SITE_SOCIAL_IMAGE_ALT]:
            self.assertNotIn("↗", value)
            self.assertNotIn("→", value)

    def test_social_card_png_and_favicon_svg_assets(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent

        png_path = repo_root / "docs" / "social-card.png"
        self.assertTrue(png_path.is_file(), f"missing {png_path}")
        raw = png_path.read_bytes()
        self.assertEqual(raw[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(raw[12:16], b"IHDR")
        width, height = struct.unpack(">II", raw[16:24])
        self.assertEqual((width, height), (SITE_SOCIAL_IMAGE_WIDTH, SITE_SOCIAL_IMAGE_HEIGHT))
        self.assertEqual((width, height), (1200, 630))

        svg_path = repo_root / "docs" / "favicon.svg"
        self.assertTrue(svg_path.is_file(), f"missing {svg_path}")
        svg_text = svg_path.read_text(encoding="utf-8")
        self.assertNotIn("↗", svg_text)
        self.assertNotIn("→", svg_text)
        root_el = ET.fromstring(svg_text)
        self.assertTrue(root_el.tag.endswith("}svg") or root_el.tag == "svg")

    def test_gen_site_compiles_without_invalid_escape_warnings(self) -> None:
        gen_site_path = Path(__file__).resolve().parent.parent / "scripts" / "gen_site.py"
        source_bytes = gen_site_path.read_bytes()
        with warnings.catch_warnings():
            warnings.simplefilter("error", SyntaxWarning)
            warnings.simplefilter("error", DeprecationWarning)
            compile(source_bytes, str(gen_site_path), "exec")

    def test_site_app_js_passes_node_syntax_check(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        res = subprocess.run(
            [node, "--check", str(SITE_APP_JS_PATH)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, f"node --check failed:\n{res.stdout}\n{res.stderr}")

    def test_extract_theme_bg_colors_rejects_missing_or_invalid_tokens(self) -> None:
        for bad_css in (
            ":root { --bg: #FCF9F3; }",
            "@media (prefers-color-scheme: dark) { :root { --bg: #10100F; } }",
            ":root { --bg: red; } @media (prefers-color-scheme: dark) { :root { --bg: #10100F; } }",
            ":root { --bg: #FCF9F3; } @media (prefers-color-scheme: dark) { :root { --bg: #101; } }",
        ):
            with self.assertRaises(ValueError):
                _extract_theme_bg_colors(bad_css)


class TestOcrPipelineUpgrade(unittest.TestCase):
    def test_looks_like_bad_ocr_catches_lo_870_1972_patterns_and_avoids_clean_false_positives(self) -> None:
        from scripts.extract_text import count_digit_letter_swaps, count_mixed_case_ocr_words, score_ocr_quality

        lo_870_mixed_case = (
            "GABINETE PreFetTO MuniGiPAL DE MARECHAL CÂNDIDO RONDON, EM 17 DE AGOSTO DE 1972.\n"
            "Art. 1º Fica autorizada a criação de cargo de auxiliar de escritório."
        )
        self.assertGreaterEqual(count_mixed_case_ocr_words(lo_870_mixed_case), 2)
        self.assertTrue(looks_like_bad_ocr(lo_870_mixed_case))

        lo_870_digit_swap = (
            "GABINETE PREFEITO MUNICIPAL DE MARECHAL CÂNDIDO RONDON, EM I7 DE AGOSTO DE I9T2.\n"
            "Art. 1º Fica aberto crédito adicional especial no valor de Cr$ 4.560,00."
        )
        self.assertGreaterEqual(count_digit_letter_swaps(lo_870_digit_swap), 2)
        self.assertTrue(looks_like_bad_ocr(lo_870_digit_swap))

        clean_law = (
            "LEI COMPLEMENTAR Nº 120/2024\n"
            "Art. 1º As ONGs, os CPFs e as LCs seguem o padrão ISO9001 na zona ZR10, consumo em kWh e área em m2.\n"
            "Art. 2º O atendimento relativo à COVID19 observa as normas sanitárias vigentes no Município.\n"
            "Art. 3º Esta Lei entra em vigor na data de sua publicação em 17 de agosto de 2024."
        )
        self.assertEqual(count_mixed_case_ocr_words(clean_law), 0)
        self.assertEqual(count_digit_letter_swaps(clean_law), 0)
        self.assertFalse(looks_like_bad_ocr(clean_law))
        self.assertGreaterEqual(score_ocr_quality(clean_law).score, 95)

    def test_vision_swift_removes_unsupported_pt_locale(self) -> None:
        swift_path = Path(__file__).resolve().parent.parent / "scripts" / "vision_ocr.swift"
        src = swift_path.read_text(encoding="utf-8")
        self.assertIn('["pt-BR", "en-US"]', src)
        self.assertNotIn('"pt",', src)
        self.assertNotIn(', "pt"', src)

    def test_vision_error_and_incomplete_pages_fallback_to_tesseract_with_warnings(self) -> None:
        from unittest import mock
        from scripts import extract_text

        clean_text = (
            "LEI Nº 870/72\n"
            "Art. 1º Fica o Poder Executivo autorizado a criar cargo de auxiliar.\n"
            "Art. 2º Fica aberto crédito adicional especial no valor de Cr$ 4.560,00."
        )
        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = Path(tmp) / "13663.pdf"
            pdf_path.write_bytes(b"%PDF-1.4\nfake-pdf-bytes\n")

            vision_err_attempt = extract_text._OcrAttempt(
                text=None,
                engine="vision",
                engine_version="macos-27.3",
                settings={"languages": ["pt-BR", "en-US"], "dpi": 200, "max_pages": 30},
                pages_total=1,
                pages_expected=1,
                pages_processed=1,
                pages_with_text=0,
                warnings=["vision_error: page 1 (.up): nilError", "vision_incomplete_pages: 0/1 pages with text"],
                complete=False,
            )
            tess_ok_attempt = extract_text._OcrAttempt(
                text=clean_text,
                engine="tesseract",
                engine_version="tesseract 5.5.5",
                settings={"lang": "por", "dpi": 220, "psm": 6, "grayscale": False, "max_pages": 30, "allow_eng_fallback": False},
                pages_total=1,
                pages_expected=1,
                pages_processed=1,
                pages_with_text=1,
                warnings=[],
                complete=True,
            )

            with (
                mock.patch.object(extract_text.sys, "platform", "darwin"),
                mock.patch.object(extract_text, "_vision_ocr_pdf", return_value=vision_err_attempt),
                mock.patch.object(extract_text, "_tesseract_ocr_pdf", return_value=tess_ok_attempt),
            ):
                res = extract_text.extract_pdf_text_with_provenance(pdf_path, force_ocr=True)
                self.assertEqual(res.method, "ocr")
                self.assertEqual(res.text, clean_text)
                self.assertEqual(res.provenance.engine, "tesseract")
                self.assertEqual(res.provenance.pages_expected, 1)
                self.assertEqual(res.provenance.pages_processed, 1)
                self.assertEqual(res.provenance.pages_with_text, 1)
                self.assertIn("vision_error: page 1 (.up): nilError", res.provenance.warnings)
                self.assertIn("vision_fallback_to_tesseract", res.provenance.warnings)
                self.assertEqual(res.provenance.source_pdf_sha256, hashlib.sha256(b"%PDF-1.4\nfake-pdf-bytes\n").hexdigest())
                self.assertEqual(res.provenance.text_sha256, hashlib.sha256(clean_text.encode("utf-8")).hexdigest())

            vision_partial_attempt = extract_text._OcrAttempt(
                text=clean_text,
                engine="vision",
                engine_version="macos-27.3",
                settings={"languages": ["pt-BR", "en-US"], "dpi": 200, "max_pages": 30},
                pages_total=2,
                pages_expected=2,
                pages_processed=2,
                pages_with_text=1,
                warnings=["vision_incomplete_pages: 1/2 pages with text"],
                complete=False,
            )
            with (
                mock.patch.object(extract_text.sys, "platform", "darwin"),
                mock.patch.object(extract_text, "_vision_ocr_pdf", return_value=vision_partial_attempt),
                mock.patch.object(extract_text, "_tesseract_ocr_pdf", return_value=tess_ok_attempt) as tess_mock,
            ):
                res2 = extract_text.extract_pdf_text_with_provenance(pdf_path, force_ocr=True)
                tess_mock.assert_called_once()
                self.assertIn("vision_incomplete_pages: 1/2 pages with text", res2.provenance.warnings)
                self.assertIn("vision_fallback_to_tesseract", res2.provenance.warnings)

    def test_tesseract_does_not_silently_fallback_to_eng_unless_opted_in_and_logged(self) -> None:
        from unittest import mock
        from scripts import extract_text

        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = Path(tmp) / "scan.pdf"
            pdf_path.write_bytes(b"%PDF-1.4\nfake\n")

            def fake_run(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
                if cmd[0].endswith("pdftoppm"):
                    prefix = Path(cmd[-1])
                    Path(f"{prefix}-1.png").write_bytes(b"png")
                    return subprocess.CompletedProcess(cmd, 0, "", "")
                if cmd[0].endswith("tesseract"):
                    if "--version" in cmd:
                        return subprocess.CompletedProcess(cmd, 0, "tesseract 5.5.5\n", "")
                    lang = cmd[cmd.index("-l") + 1]
                    if lang == "por":
                        return subprocess.CompletedProcess(cmd, 1, "", "Error opening data file por.traineddata")
                    return subprocess.CompletedProcess(
                        cmd,
                        0,
                        "Art. 1º Texto extraido com fallback explicito em ingles para teste unitario.",
                        "",
                    )
                return subprocess.CompletedProcess(cmd, 1, "", "")

            with (
                mock.patch.object(extract_text.shutil, "which", side_effect=lambda name: f"/usr/bin/{name}" if name in ("pdftoppm", "tesseract") else None),
                mock.patch.object(extract_text, "_pdf_page_count", return_value=1),
                mock.patch.object(extract_text.subprocess, "run", side_effect=fake_run) as run_mock,
            ):
                attempt_default = extract_text._tesseract_ocr_pdf(pdf_path, lang="por", allow_eng_fallback=False)
                self.assertIsNone(attempt_default.text)
                self.assertTrue(any("tesseract_page_failed: page 1 lang=por" in w for w in attempt_default.warnings))
                eng_calls = [c for c in run_mock.call_args_list if "-l" in c.args[0] and "eng" in c.args[0]]
                self.assertEqual(len(eng_calls), 0)

                attempt_opt_in = extract_text._tesseract_ocr_pdf(pdf_path, lang="por", allow_eng_fallback=True)
                self.assertIsNotNone(attempt_opt_in.text)
                self.assertEqual(attempt_opt_in.settings.get("fallback_lang"), "eng")
                self.assertTrue(any("tesseract_fallback_eng: page 1 lang=por failed" in w for w in attempt_opt_in.warnings))

    def test_pypdf_fallback_runs_even_when_installed_pdftotext_fails(self) -> None:
        from types import SimpleNamespace
        from unittest import mock
        from scripts import extract_text

        expected = "Art. 1º Fica instituído o programa municipal de transparência legislativa."

        class FakeReader:
            def __init__(self, _path: str) -> None:
                self.pages = [SimpleNamespace(extract_text=lambda: expected)]

        fake_pypdf = SimpleNamespace(PdfReader=FakeReader, __version__="7.3.1")

        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = Path(tmp) / "doc.pdf"
            pdf_path.write_bytes(b"%PDF-1.4\nfake\n")

            with (
                mock.patch.object(extract_text.shutil, "which", side_effect=lambda name: "/usr/bin/pdftotext" if name == "pdftotext" else None),
                mock.patch.object(extract_text.subprocess, "run", return_value=subprocess.CompletedProcess(["pdftotext"], 1, "", "Syntax Error")),
                mock.patch.dict(sys.modules, {"pypdf": fake_pypdf}),
            ):
                res = extract_text.extract_pdf_text_with_provenance(pdf_path, ocr=False)
                self.assertEqual(res.method, "pypdf")
                self.assertEqual(res.text, expected)
                self.assertEqual(res.provenance.engine, "pypdf")
                self.assertEqual(res.provenance.engine_version, "pypdf 7.3.1")
                self.assertTrue(any("pdftotext_failed" in w for w in res.provenance.warnings))

    def test_run_mcr_targeted_reocr_dry_run_gating_and_provenance(self) -> None:
        from unittest import mock
        from scripts import run_mcr
        from scripts.extract_text import ExtractionProvenance, ExtractionResult, provenance_path_for

        meta = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1972-08-17;870",
            source_id=13663,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="870",
            ano=1972,
            data="1972-08-17",
            data_publicacao="1972-08-17",
            ementa="Cria cargo e abre crédito",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/13663",
            url_pdf="https://sapl.marechalcandidorondon.pr.leg.br/media/13663.pdf",
        )
        bad_cached = (
            "GABINETE PreFetTO MuniGiPAL DE MARECHAL CÂNDIDO RONDON, EM I7 DE AGOSTO DE I9T2.\n"
            "Art. 1º Fica autorizada a criação de cargo de auxiliar de escritório com vencimentos mensais de Cr$ 380,00.\n"
            "Art. 2º Fica aberto crédito adicional especial no valor de Cr$ 45.560,00 (quatro mil, quinhentos e sessenta cruzeiros)."
        )
        clean_candidate = (
            "GABINETE PREFEITO MUNICIPAL DE MARECHAL CÂNDIDO RONDON, EM 17 DE AGOSTO DE 1972.\n"
            "Art. 1º Fica autorizada a criação de cargo de auxiliar de escritório com vencimentos mensais de Cr$ 380,00.\n"
            "Art. 2º Fica aberto crédito adicional especial no valor de Cr$ 4.560,00 (quatro mil, quinhentos e sessenta cruzeiros)."
        )
        mutated_salary_candidate = (
            "GABINETE PREFEITO MUNICIPAL DE MARECHAL CÂNDIDO RONDON, EM 17 DE AGOSTO DE 1972.\n"
            "Art. 1º Fica autorizada a criação de cargo de auxiliar de escritório com vencimentos mensais de Cr$ 880,00.\n"
            "Art. 2º Fica aberto crédito adicional especial no valor de Cr$ 4.560,00 (quatro mil, quinhentos e sessenta cruzeiros)."
        )
        truncated_candidate = "Art. 1º Texto truncado curto demais para substituir a lei completa."
        verified_fields = ["Cr$ 4.560,00", "17 de agosto de 1972"]

        self.assertEqual(run_mcr._parse_source_ids(["13663", "10, 20"]), {13663, 10, 20})

        with tempfile.TemporaryDirectory() as tmp:
            pdf_dir = Path(tmp) / "pdfs"
            txt_dir = Path(tmp) / "txt"
            pdf_dir.mkdir()
            txt_dir.mkdir()
            pdf_path = pdf_dir / "13663.pdf"
            txt_path = txt_dir / "13663.txt"
            pdf_path.write_bytes(b"%PDF-1.4\ncached-pdf\n")
            txt_path.write_text(bad_cached, encoding="utf-8")

            good_result = ExtractionResult(
                text=clean_candidate,
                method="ocr",
                provenance=ExtractionProvenance(
                    source_pdf_sha256="abc123",
                    method="ocr",
                    engine="tesseract",
                    engine_version="tesseract 5.5.5",
                    settings={"lang": "por", "dpi": 300, "psm": 6},
                    pages_total=1,
                    pages_expected=1,
                    pages_processed=1,
                    pages_with_text=1,
                    warnings=[],
                    text_sha256=hashlib.sha256(clean_candidate.encode("utf-8")).hexdigest(),
                ),
            )
            mutated_salary_result = ExtractionResult(
                text=mutated_salary_candidate,
                method="ocr",
                provenance=ExtractionProvenance(
                    source_pdf_sha256="abc123",
                    method="ocr",
                    engine="tesseract",
                    engine_version="tesseract 5.5.5",
                    settings={"lang": "por", "dpi": 300, "psm": 6},
                    pages_total=1,
                    pages_expected=1,
                    pages_processed=1,
                    pages_with_text=1,
                    warnings=[],
                    text_sha256=hashlib.sha256(mutated_salary_candidate.encode("utf-8")).hexdigest(),
                ),
            )
            truncated_result = ExtractionResult(
                text=truncated_candidate,
                method="ocr",
                provenance=ExtractionProvenance(
                    source_pdf_sha256="abc123",
                    method="ocr",
                    engine="tesseract",
                    engine_version="tesseract 5.5.5",
                    pages_total=1,
                    pages_expected=1,
                    pages_processed=1,
                    pages_with_text=1,
                ),
            )
            incomplete_result = ExtractionResult(
                text=clean_candidate,
                method="ocr",
                provenance=ExtractionProvenance(
                    source_pdf_sha256="abc123",
                    method="ocr",
                    engine="tesseract",
                    engine_version="tesseract 5.5.5",
                    pages_total=2,
                    pages_expected=2,
                    pages_processed=2,
                    pages_with_text=1,
                ),
            )

            # 1) Unverified legal value change is rejected even when overall score improves
            unverified_report: list[dict[str, object]] = []
            with mock.patch.object(run_mcr, "extract_pdf_text_with_provenance", return_value=good_result):
                _urn, text, method = run_mcr._process_one(
                    meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=True,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=True,
                    report_out=unverified_report,
                )
                self.assertEqual(method, "reocr_rejected")
                self.assertEqual(text, bad_cached)
                self.assertEqual(txt_path.read_text(encoding="utf-8"), bad_cached)
                self.assertEqual(unverified_report[0]["reason"], "unverified_legal_value_change")

            # 2) Candidate mutating a correct legal value (Cr$ 380,00 -> Cr$ 880,00) is rejected
            mutated_report: list[dict[str, object]] = []
            with mock.patch.object(run_mcr, "extract_pdf_text_with_provenance", return_value=mutated_salary_result):
                _urn, text, method = run_mcr._process_one(
                    meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=True,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=True,
                    verified_legal_values=verified_fields,
                    report_out=mutated_report,
                )
                self.assertEqual(method, "reocr_rejected")
                self.assertEqual(text, bad_cached)
                self.assertEqual(txt_path.read_text(encoding="utf-8"), bad_cached)
                self.assertEqual(mutated_report[0]["reason"], "unverified_legal_value_change")

            # 3) Dry-run with verified fields must not modify cached txt or write provenance sidecar or refetch PDF
            dry_report: list[dict[str, object]] = []
            with (
                mock.patch.object(run_mcr, "download_pdf") as dl_mock,
                mock.patch.object(run_mcr, "extract_pdf_text_with_provenance", return_value=good_result),
            ):
                _urn, text, method = run_mcr._process_one(
                    meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=False,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=True,
                    dry_run=True,
                    verified_legal_values=verified_fields,
                    report_out=dry_report,
                )
                dl_mock.assert_not_called()
                self.assertEqual(method, "dry_run_accept")
                self.assertEqual(text, bad_cached)
                self.assertEqual(txt_path.read_text(encoding="utf-8"), bad_cached)
                self.assertFalse(provenance_path_for(txt_path).exists())
                self.assertEqual(len(dry_report), 1)
                self.assertEqual(dry_report[0]["action"], "accept")

            # 4) Truncated candidate is rejected without overwriting cache
            with mock.patch.object(run_mcr, "extract_pdf_text_with_provenance", return_value=truncated_result):
                _urn, text, method = run_mcr._process_one(
                    meta, pdf_dir, txt_dir, skip_download=True, ocr=True, ocr_max_pages=30, reocr_bad=True
                )
                self.assertEqual(method, "reocr_rejected")
                self.assertEqual(text, bad_cached)
                self.assertEqual(txt_path.read_text(encoding="utf-8"), bad_cached)

            # 5) Incomplete page coverage candidate is rejected without overwriting cache
            with mock.patch.object(run_mcr, "extract_pdf_text_with_provenance", return_value=incomplete_result):
                _urn, text, method = run_mcr._process_one(
                    meta, pdf_dir, txt_dir, skip_download=True, ocr=True, ocr_max_pages=30, reocr_bad=True
                )
                self.assertEqual(method, "reocr_rejected")
                self.assertEqual(txt_path.read_text(encoding="utf-8"), bad_cached)

            # 6) Strictly better complete-page candidate with verified fields promotes atomically and writes provenance sidecar
            with (
                mock.patch.object(run_mcr, "download_pdf") as dl_mock,
                mock.patch.object(run_mcr, "extract_pdf_text_with_provenance", return_value=good_result),
            ):
                _urn, text, method = run_mcr._process_one(
                    meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=False,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=True,
                    verified_legal_values=verified_fields,
                )
                dl_mock.assert_not_called()
                self.assertEqual(method, "reocr")
                self.assertEqual(text, clean_candidate)
                self.assertEqual(txt_path.read_text(encoding="utf-8"), clean_candidate)
                meta_path = provenance_path_for(txt_path)
                self.assertTrue(meta_path.exists())
                saved_meta = json.loads(meta_path.read_text(encoding="utf-8"))
                self.assertEqual(saved_meta["source_pdf_sha256"], "abc123")
                self.assertEqual(saved_meta["engine"], "tesseract")
                self.assertEqual(saved_meta["pages_expected"], 1)
                self.assertEqual(saved_meta["pages_with_text"], 1)

            # 7) Novo cruzeiro (NCr$) mutation is rejected without explicit verification
            from scripts.extract_text import should_replace_cached_text

            ncr_cached = (
                "GABINETE PreFetTO MuniGiPAL DE MARECHAL CÂNDIDO RONDON.\n"
                "Art. 1º Fica fixado o vencimento mensal em NCr$ 380,00."
            )
            ncr_mutated = (
                "GABINETE PREFEITO MUNICIPAL DE MARECHAL CÂNDIDO RONDON.\n"
                "Art. 1º Fica fixado o vencimento mensal em NCr$ 880,00."
            )
            accepted_unverified, reason_unverified, _, _ = should_replace_cached_text(
                ncr_cached,
                ncr_mutated,
                good_result.provenance,
            )
            self.assertFalse(accepted_unverified)
            self.assertEqual(reason_unverified, "unverified_legal_value_change")

            accepted_verified, reason_verified, _, _ = should_replace_cached_text(
                ncr_cached,
                ncr_mutated,
                good_result.provenance,
                verified_legal_values=["NCr$880,00"],
            )
            self.assertTrue(accepted_verified)
            self.assertEqual(reason_verified, "improved_quality")

    def test_run_mcr_live_reports_missing_por_ocr_error(self) -> None:
        import contextlib
        import io
        from unittest import mock
        from scripts import run_mcr
        from scripts.extract_text import ExtractionProvenance, ExtractionResult

        cached_bad = (
            "GABINETE PreFetTO MuniGiPAL DE MARECHAL CÂNDIDO RONDON, EM I7 DE AGOSTO DE I9T2.\n"
            "Art. 1º Texto com OCR degradado.\n"
        )
        missing_por_result = ExtractionResult(
            text=None,
            method="none",
            provenance=ExtractionProvenance(
                source_pdf_sha256="abc123",
                method="none",
                engine="tesseract",
                engine_version="tesseract 5.5.5",
                settings={"lang": "por", "dpi": 220, "psm": 6},
                pages_total=1,
                pages_expected=1,
                pages_processed=1,
                pages_with_text=0,
                warnings=[
                    "tesseract_page_failed:page-1.png:Error opening data file /usr/share/tessdata/por.traineddata"
                ],
            ),
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data" / "mcr"
            pdf_dir = data_dir / "pdfs"
            txt_dir = data_dir / "txt"
            pdf_dir.mkdir(parents=True)
            txt_dir.mkdir(parents=True)

            catalog_rows = [
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1972-08-17;870",
                    "source_id": 13663,
                    "tipo_id": 1,
                    "tipo_sigla": "LO",
                    "tipo_descricao": "Lei Ordinária",
                    "numero": "870",
                    "ano": 1972,
                    "data": "1972-08-17",
                    "data_publicacao": "1972-08-17",
                    "ementa": "Lei com cache degradado",
                    "url_norma": "https://sapl.marechalcandidorondon.pr.leg.br/norma/13663",
                    "url_pdf": "https://sapl.marechalcandidorondon.pr.leg.br/media/13663.pdf",
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1972-08-18;871",
                    "source_id": 13664,
                    "tipo_id": 1,
                    "tipo_sigla": "LO",
                    "tipo_descricao": "Lei Ordinária",
                    "numero": "871",
                    "ano": 1972,
                    "data": "1972-08-18",
                    "data_publicacao": "1972-08-18",
                    "ementa": "Lei escaneada sem cache",
                    "url_norma": "https://sapl.marechalcandidorondon.pr.leg.br/norma/13664",
                    "url_pdf": "https://sapl.marechalcandidorondon.pr.leg.br/media/13664.pdf",
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog_rows), encoding="utf-8")
            (pdf_dir / "13663.pdf").write_bytes(b"%PDF-1.4\n13663\n")
            (pdf_dir / "13664.pdf").write_bytes(b"%PDF-1.4\n13664\n")
            (txt_dir / "13663.txt").write_text(cached_bad, encoding="utf-8")

            # 1) Live targeted --reocr-bad surfaces missing por.traineddata and exits non-zero without touching cache
            stderr_buf = io.StringIO()
            stdout_buf = io.StringIO()
            with (
                mock.patch.object(run_mcr, "extract_pdf_text_with_provenance", return_value=missing_por_result),
                contextlib.redirect_stdout(stdout_buf),
                contextlib.redirect_stderr(stderr_buf),
            ):
                with self.assertRaises(SystemExit) as ctx:
                    run_mcr.main(
                        [
                            "--skip-fetch",
                            "--skip-download",
                            "--reocr-bad",
                            "--source-id",
                            "13663",
                            "--ocr-engine",
                            "tesseract",
                            "--workers",
                            "1",
                        ],
                        repo_root=root,
                    )
            self.assertEqual(ctx.exception.code, 1)
            self.assertIn("source_id=13663", stderr_buf.getvalue())
            self.assertIn("por.traineddata", stderr_buf.getvalue())
            self.assertEqual((txt_dir / "13663.txt").read_text(encoding="utf-8"), cached_bad)
            self.assertFalse((txt_dir / "13663.notext").exists())

            # 2) Live uncached --ocr does not write .notext on OCR engine failure and surfaces stderr diagnostic
            stderr_buf = io.StringIO()
            stdout_buf = io.StringIO()
            with (
                mock.patch.object(run_mcr, "extract_pdf_text_with_provenance", return_value=missing_por_result),
                contextlib.redirect_stdout(stdout_buf),
                contextlib.redirect_stderr(stderr_buf),
            ):
                with self.assertRaises(SystemExit) as ctx:
                    run_mcr.main(
                        [
                            "--skip-fetch",
                            "--skip-download",
                            "--source-id",
                            "13664",
                            "--ocr-engine",
                            "tesseract",
                            "--workers",
                            "1",
                        ],
                        repo_root=root,
                    )
            self.assertEqual(ctx.exception.code, 1)
            self.assertIn("source_id=13664", stderr_buf.getvalue())
            self.assertIn("por.traineddata", stderr_buf.getvalue())
            self.assertFalse((txt_dir / "13664.notext").exists())

            # 3) Live uncached text-bearing partial failure (page 1 ok, page 2 fails) must not populate cache
            partial_failure_result = ExtractionResult(
                text="Art. 1º Texto da página 1 com mais de quarenta caracteres extraídos antes da falha.",
                method="ocr",
                provenance=ExtractionProvenance(
                    source_pdf_sha256="def456",
                    method="ocr",
                    engine="tesseract",
                    engine_version="tesseract 5.5.5",
                    settings={"lang": "por", "dpi": 220, "psm": 6},
                    pages_total=2,
                    pages_expected=2,
                    pages_processed=2,
                    pages_with_text=1,
                    warnings=["tesseract_page_failed:page-2.png:exit 1"],
                ),
            )
            stderr_buf = io.StringIO()
            stdout_buf = io.StringIO()
            with (
                mock.patch.object(run_mcr, "extract_pdf_text_with_provenance", return_value=partial_failure_result),
                contextlib.redirect_stdout(stdout_buf),
                contextlib.redirect_stderr(stderr_buf),
            ):
                with self.assertRaises(SystemExit) as ctx:
                    run_mcr.main(
                        [
                            "--skip-fetch",
                            "--skip-download",
                            "--source-id",
                            "13664",
                            "--ocr-engine",
                            "tesseract",
                            "--workers",
                            "1",
                        ],
                        repo_root=root,
                    )
            self.assertEqual(ctx.exception.code, 1)
            self.assertIn("source_id=13664", stderr_buf.getvalue())
            self.assertIn("tesseract_page_failed:page-2.png", stderr_buf.getvalue())
            self.assertFalse((txt_dir / "13664.txt").exists())
            self.assertFalse((txt_dir / "13664.meta.json").exists())
            self.assertFalse((txt_dir / "13664.notext").exists())

            # 4) Ordinary bulk run with valid embedded pdftotext fallback + failed OCR retry persists the
            #    evidence snapshot (so findings, laws.json, and docs/txt/<year>.json publish the passage)
            #    while marking retry-pending provenance so the next OCR-enabled run retries OCR.
            embedded_text = (
                "GABINETE PreFetTO MuniGiPAL DE MARECHAL CÂNDIDO RONDON.\n"
                "Art. 1º Fica autorizado o pagamento de R$ 100,00 (duzentos reais) para suplemento de vitamina B12.\n"
            )
            embedded_fallback_result = ExtractionResult(
                text=embedded_text,
                method="pdftotext",
                provenance=ExtractionProvenance(
                    source_pdf_sha256="ghi789",
                    method="pdftotext",
                    engine="pdftotext",
                    engine_version="pdftotext 25.02.0",
                    settings={"layout": True, "encoding": "UTF-8"},
                    pages_total=1,
                    pages_expected=1,
                    pages_processed=1,
                    pages_with_text=1,
                    warnings=[
                        "embedded_text_looks_like_bad_ocr",
                        "tesseract_page_failed:page-1.png:Error opening data file /usr/share/tessdata/por.traineddata",
                    ],
                ),
            )
            stderr_buf = io.StringIO()
            stdout_buf = io.StringIO()
            with (
                mock.patch.object(
                    run_mcr, "extract_pdf_text_with_provenance", return_value=embedded_fallback_result
                ),
                contextlib.redirect_stdout(stdout_buf),
                contextlib.redirect_stderr(stderr_buf),
            ):
                run_mcr.main(
                    [
                        "--skip-fetch",
                        "--skip-download",
                        "--ocr-engine",
                        "tesseract",
                        "--workers",
                        "1",
                    ],
                    repo_root=root,
                )
            self.assertIn("source_id=13664", stderr_buf.getvalue())
            self.assertEqual((txt_dir / "13664.txt").read_text(encoding="utf-8"), embedded_text)
            self.assertTrue((txt_dir / "13664.meta.json").exists())
            laws_json = json.loads((root / "docs" / "laws.json").read_text(encoding="utf-8"))
            law_13664 = next(row for row in laws_json if row["id"] == 13664)
            self.assertEqual(law_13664["x"], 1)
            year_txt = json.loads((root / "docs" / "txt" / "1972.json").read_text(encoding="utf-8"))
            self.assertIn("R$ 100,00 (duzentos reais)", year_txt["13664"])
            achados_json = json.loads((root / "resultados" / "achados.json").read_text(encoding="utf-8"))
            self.assertTrue(
                any(
                    ev.get("snapshot") == "txt/13664.txt"
                    for item in achados_json
                    for ev in item.get("evidencias", [])
                )
            )

            # 5) Automatic retry must apply the replacement gate: reject unverified amount mutation
            #    (R$ 100,00 -> R$ 900,00), preserve the published snapshot + extraction provenance,
            #    and clear pending retry so the next ordinary fetch hits cache without re-running OCR.
            embedded_meta = NormaMeta(**catalog_rows[1])
            unverified_retry_result = ExtractionResult(
                text=(
                    "GABINETE PREFEITO MUNICIPAL DE MARECHAL CÂNDIDO RONDON.\n"
                    "Art. 1º Fica autorizado o pagamento de R$ 900,00 (duzentos reais) para suplemento de vitamina B12.\n"
                ),
                method="ocr",
                provenance=ExtractionProvenance(
                    source_pdf_sha256="ghi789",
                    method="ocr",
                    engine="tesseract",
                    engine_version="tesseract 5.5.5",
                    settings={"lang": "por", "dpi": 220, "psm": 6},
                    pages_total=1,
                    pages_expected=1,
                    pages_processed=1,
                    pages_with_text=1,
                    warnings=[],
                ),
            )
            rejected_retry_report: list[dict[str, object]] = []
            with mock.patch.object(
                run_mcr, "extract_pdf_text_with_provenance", return_value=unverified_retry_result
            ) as rejected_retry_mock:
                _urn, text, method = run_mcr._process_one(
                    embedded_meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=True,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=False,
                    report_out=rejected_retry_report,
                )
            rejected_retry_mock.assert_called_once()
            self.assertEqual(method, "reocr_rejected")
            self.assertEqual(text, embedded_text)
            self.assertEqual((txt_dir / "13664.txt").read_text(encoding="utf-8"), embedded_text)
            self.assertEqual(rejected_retry_report[0]["reason"], "unverified_legal_value_change")
            sidecar_after_reject = json.loads((txt_dir / "13664.meta.json").read_text(encoding="utf-8"))
            self.assertEqual(sidecar_after_reject["method"], "pdftotext")
            self.assertTrue(sidecar_after_reject["ocr_retry_completed"])
            self.assertEqual(sidecar_after_reject["ocr_retry_resolution"], "unverified_legal_value_change")

            # 6) Next ordinary fetch hits cache without re-running OCR
            with mock.patch.object(
                run_mcr, "extract_pdf_text_with_provenance", side_effect=AssertionError("should use cache")
            ):
                _urn, text, method = run_mcr._process_one(
                    embedded_meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=True,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=False,
                )
            self.assertEqual(method, "cached")
            self.assertEqual(text, embedded_text)

            # 7) Explicit --reocr-bad remains available and promotes a clean value-preserving improvement
            restored_ocr_text = (
                "GABINETE PREFEITO MUNICIPAL DE MARECHAL CÂNDIDO RONDON.\n"
                "Art. 1º Fica autorizado o pagamento de R$ 100,00 (cem reais) para suplemento de vitamina B12.\n"
            )
            restored_ocr_result = ExtractionResult(
                text=restored_ocr_text,
                method="ocr",
                provenance=ExtractionProvenance(
                    source_pdf_sha256="ghi789",
                    method="ocr",
                    engine="tesseract",
                    engine_version="tesseract 5.5.5",
                    settings={"lang": "por", "dpi": 220, "psm": 6},
                    pages_total=1,
                    pages_expected=1,
                    pages_processed=1,
                    pages_with_text=1,
                    warnings=[],
                ),
            )
            with mock.patch.object(
                run_mcr, "extract_pdf_text_with_provenance", return_value=restored_ocr_result
            ) as retry_extract_mock:
                _urn, text, method = run_mcr._process_one(
                    embedded_meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=True,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=True,
                )
            retry_extract_mock.assert_called_once()
            self.assertEqual(method, "reocr")
            self.assertEqual(text, restored_ocr_text)
            self.assertEqual((txt_dir / "13664.txt").read_text(encoding="utf-8"), restored_ocr_text)

            # 8) Once OCR succeeds and replaces provenance, a subsequent normal run uses cache
            with mock.patch.object(
                run_mcr, "extract_pdf_text_with_provenance", side_effect=AssertionError("should use cache")
            ):
                _urn, text, method = run_mcr._process_one(
                    embedded_meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=True,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=False,
                )
            self.assertEqual(method, "cached")
            self.assertEqual(text, restored_ocr_text)

            # 9) Unchanged successful retry (no_quality_improvement) clears pending retry while
            #    preserving text and original extraction provenance, so the next ordinary fetch hits cache
            unchanged_txt = txt_dir / "13665.txt"
            unchanged_pdf = pdf_dir / "13665.pdf"
            unchanged_pdf.write_bytes(b"%PDF-1.4\n%%EOF\n")
            unchanged_meta = NormaMeta(
                **{
                    **catalog_rows[1],
                    "source_id": 13665,
                    "numero": "872",
                    "urn": "urn:mcr:lo:872:1972",
                }
            )
            unchanged_txt.write_text(embedded_text, encoding="utf-8")
            run_mcr.write_provenance(unchanged_txt, embedded_fallback_result.provenance)
            unchanged_ocr_result = ExtractionResult(
                text=embedded_text,
                method="ocr",
                provenance=ExtractionProvenance(
                    source_pdf_sha256="ghi789",
                    method="ocr",
                    engine="tesseract",
                    engine_version="tesseract 5.5.5",
                    settings={"lang": "por", "dpi": 220, "psm": 6},
                    pages_total=1,
                    pages_expected=1,
                    pages_processed=1,
                    pages_with_text=1,
                    warnings=[],
                ),
            )
            unchanged_report: list[dict[str, object]] = []
            with mock.patch.object(
                run_mcr, "extract_pdf_text_with_provenance", return_value=unchanged_ocr_result
            ) as unchanged_retry_mock:
                _urn, text, method = run_mcr._process_one(
                    unchanged_meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=True,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=False,
                    report_out=unchanged_report,
                )
            unchanged_retry_mock.assert_called_once()
            self.assertEqual(method, "reocr_rejected")
            self.assertEqual(text, embedded_text)
            self.assertEqual(unchanged_report[0]["reason"], "no_quality_improvement")
            unchanged_sidecar = json.loads((txt_dir / "13665.meta.json").read_text(encoding="utf-8"))
            self.assertEqual(unchanged_sidecar["method"], "pdftotext")
            self.assertEqual(unchanged_sidecar["warnings"], embedded_fallback_result.provenance.warnings)
            self.assertTrue(unchanged_sidecar["ocr_retry_completed"])
            self.assertEqual(unchanged_sidecar["ocr_retry_resolution"], "no_quality_improvement")
            with mock.patch.object(
                run_mcr, "extract_pdf_text_with_provenance", side_effect=AssertionError("should use cache")
            ):
                _urn, text, method = run_mcr._process_one(
                    unchanged_meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=True,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=False,
                )
            self.assertEqual(method, "cached")
            self.assertEqual(text, embedded_text)

            # 10) Short/incomplete OCR (< 40 chars and partial pages_with_text without engine_error)
            #     must NOT clear retry_pending, so the next ordinary fetch invokes OCR again.
            incomplete_txt = txt_dir / "13666.txt"
            incomplete_pdf = pdf_dir / "13666.pdf"
            incomplete_pdf.write_bytes(b"%PDF-1.4\n%%EOF\n")
            incomplete_meta = NormaMeta(
                **{
                    **catalog_rows[1],
                    "source_id": 13666,
                    "numero": "873",
                    "urn": "urn:mcr:lo:873:1972",
                }
            )
            incomplete_txt.write_text(embedded_text, encoding="utf-8")
            run_mcr.write_provenance(incomplete_txt, embedded_fallback_result.provenance)
            short_incomplete_ocr_result = ExtractionResult(
                text=None,
                method="none",
                provenance=ExtractionProvenance(
                    source_pdf_sha256="ghi789",
                    method="none",
                    engine="tesseract",
                    engine_version="tesseract 5.5.5",
                    settings={"lang": "por", "dpi": 220, "psm": 6},
                    pages_total=2,
                    pages_expected=2,
                    pages_processed=2,
                    pages_with_text=1,
                    warnings=[],
                ),
            )
            incomplete_report: list[dict[str, object]] = []
            with mock.patch.object(
                run_mcr, "extract_pdf_text_with_provenance", return_value=short_incomplete_ocr_result
            ) as incomplete_retry_mock:
                _urn, text, method = run_mcr._process_one(
                    incomplete_meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=True,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=False,
                    report_out=incomplete_report,
                )
            incomplete_retry_mock.assert_called_once()
            self.assertEqual(method, "reocr_rejected")
            self.assertEqual(text, embedded_text)
            self.assertEqual(incomplete_report[0]["reason"], "candidate_empty_or_short")
            incomplete_sidecar = json.loads((txt_dir / "13666.meta.json").read_text(encoding="utf-8"))
            self.assertNotIn("ocr_retry_completed", incomplete_sidecar)
            self.assertTrue(run_mcr.has_pending_ocr_retry(incomplete_txt))
            with mock.patch.object(
                run_mcr, "extract_pdf_text_with_provenance", return_value=restored_ocr_result
            ) as next_ordinary_retry_mock:
                _urn, text, method = run_mcr._process_one(
                    incomplete_meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=True,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=False,
                )
            next_ordinary_retry_mock.assert_called_once()
            self.assertEqual(method, "reocr")
            self.assertEqual(text, restored_ocr_text)


class TestTextQualityIndexAndUI(unittest.TestCase):
    LO_870_NOISY_SAMPLE = (
        "LEI Nº 870, DE I7 DE AGÔSTO DE I9T2.\n"
        "SÚMULA: AUTORIZA O PODER EXECUTIVO A ABRIR CRÉDITO ADICIONAL ESPECIAL.\n"
        "O PreFetTO MuniGiPAL DE MARECHAL CÂNDIDO RONDON, ESTADO DO PARANÁ, "
        "FAÇO SABER QUE A CÂMARA MuniGiPAL APROVOU E EU SANCIONO A SEGUINTE LEI:\n"
        "Art. 1º FICA O PreFetTO MuniGiPAL AUTORIZADO A ABRIR NO CORRENTE EXERCÍCIO "
        "UM CRÉDITO ADICIONAL ESPECIAL NO VALÔR DE Cr$ 45560,00 (QUATRO MIL, "
        "QUINHENTOS E SESSENTA CRUZEIROS), DESTINADO A DESPESAS DE SERVIÇOS.\n"
        "ART. 2º = CoMO RECURSO FINANCEIRO PARA ATENDER AS DESPESAS DECORRENTES "
        "DA EXECUÇÃO DESTA LEI, SERÃO UTILIZADOS RECURSOS DO ORÇAMENTO VIGENTE.\n"
        "ART. 3º = CoMO DISPOSIÇÃO FINAL, ESTA LEI ENTRA EM VIGOR NA DATA DE SUA "
        "PUBLICAÇÃO, REVOGADAS AS DISPOSIÇÕES EM CONTRÁRIO.\n"
        "GABINETE DO PreFetTO MuniGiPAL DE MARECHAL CÂNDIDO RONDON, EM I7 DE "
        "AGÔSTO DE I9T2.\n"
        "SeCREtArIo GERAL DA PREFEITURA MuniGiPAL.\n"
    )

    CLEAN_NATIVE_SAMPLE = (
        "EMENDA À LEI ORGÂNICA Nº 9, DE 15 DE AGÔSTO DE 2004.\n"
        "Altera dispositivos da Lei Orgânica do Município de Marechal Cândido Rondon.\n"
        "A Mesa Diretora da Câmara Municipal de Marechal Cândido Rondon, Estado do Paraná, "
        "nos termos do Decreto-Lei aplicável e do art. 38 da Lei Orgânica, promulga:\n"
        "Art. 1º Fica alterada a redação do Art. 1º-A, observados os registros de CPFs, "
        "UBSs, PDFs, eSocial e dados de consumo em kWh, mL e emissões de CO2 junto à "
        "rodovia BR-163 e à zona ZR1, conforme o valôr estabelecido para êste govêrno.\n"
        "Art. 2º Sôbre tôdas as despesas dos mêses de exercício financeiro, aplica-se o "
        "acôrdo firmado pelo ex-Prefeito no distrito d'Oeste no valor de R$ 1.250,00.\n"
        "01.02.03    1.200,00    3.400,00    4.600,00\n"
        "01.02.04    2.100,00    1.900,00    4.000,00\n"
        "Art. 3º Esta Emenda entra em vigor na data de sua publicação, revogadas as "
        "disposições em contrário.\n"
    )

    MEDIUM_QUALITY_SAMPLE = (
        "EMENDA À LEI ORGÂNICA Nº 21, DE 10 DE MARÇO DE 2013.\n"
        "Art. 1º Fica o Poder Executivo autorizado a abrir crédito suplementar no "
        "orçamento municipal de Marechal Cândido Rondon, Estado do Paraná, conforme "
        "os termos da legislação vigente e as disposições do exercício financeiro.\n"
        "Art. 2º Os recursos para atender as despesas desta lei decorrem de anulação "
        "parcial de dotações orçamentárias do Município de Marechal Cândido Rondon.\n"
        "Art. 3º Esta lei entra em vigor na data de sua publicação, revogadas as "
        "disposições em contrário.\n"
        "Prefeito Municipal de Marechal Cândido Rondon, em I0 de março de 2013.\n"
    )

    def test_lo_870_1972_scores_low_and_preserves_input_offsets(self) -> None:
        nfd_sample = unicodedata.normalize("NFD", self.LO_870_NOISY_SAMPLE)
        snapshot = str(nfd_sample)

        res1 = score_text_quality(nfd_sample)
        res2 = score_text_quality(nfd_sample)

        self.assertEqual(res1, res2)
        self.assertEqual(nfd_sample, snapshot)
        self.assertEqual(res1["score_version"], SCORE_VERSION)
        self.assertEqual(res1["status"], "ok")
        self.assertEqual(res1["band"], "baixa")
        self.assertIsInstance(res1["score"], int)
        self.assertLess(res1["score"], 75)
        self.assertIn("mixed_case", res1["reasons"])
        self.assertIn("digit_confusable", res1["reasons"])

    def test_clean_native_laws_and_exemptions_score_high(self) -> None:
        res = score_text_quality(self.CLEAN_NATIVE_SAMPLE)
        self.assertEqual(res["score_version"], SCORE_VERSION)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["band"], "alta")
        self.assertGreaterEqual(res["score"], 90)
        self.assertEqual(res["reasons"], [])

    def test_currency_amount_scoring_separates_punctuation_and_units(self) -> None:
        base = (
            "LEI ORDINÁRIA Nº 1.234/2020\n"
            "A Câmara Municipal de Marechal Cândido Rondon, Estado do Paraná, aprovou "
            "e o Prefeito sanciona a seguinte Lei:\n"
            "Art. 1º Fica fixado o valor de {amount} para o exercício vigente.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação, revogadas as "
            "disposições em contrário no Município de Marechal Cândido Rondon.\n"
        )
        corrupted = score_text_quality(base.format(amount="Cr$ 45;560,00"))
        self.assertIn("digit_confusable", corrupted["reasons"])
        self.assertLess(corrupted["score"], 100)

        clean_amount = score_text_quality(base.format(amount="R$ 1.234,56;"))
        self.assertEqual(clean_amount["score"], 100)
        self.assertEqual(clean_amount["band"], "alta")
        self.assertEqual(clean_amount["reasons"], [])

        clean_rate = score_text_quality(base.format(amount="R$ 50/hora e R$ 50,00/mês"))
        self.assertEqual(clean_rate["score"], 100)
        self.assertEqual(clean_rate["band"], "alta")
        self.assertEqual(clean_rate["reasons"], [])

    def test_missing_placeholder_and_short_text_handling(self) -> None:
        for empty_val in (None, "", "   \n\t  "):
            res = score_text_quality(empty_val)
            self.assertEqual(res["score_version"], SCORE_VERSION)
            self.assertIsNone(res["score"])
            self.assertIsNone(res["band"])
            self.assertEqual(res["status"], "sem_texto")
            self.assertEqual(res["reasons"], ["sem_texto"])

        placeholder = score_text_quality("Lei proveniente do(a) PROJETO DE LEI 44/2009")
        self.assertIsNone(placeholder["score"])
        self.assertIsNone(placeholder["band"])
        self.assertEqual(placeholder["status"], "sem_texto")
        self.assertEqual(placeholder["reasons"], ["placeholder"])

        short_res = score_text_quality("Art. 1º Revoga.")
        self.assertEqual(short_res["status"], "ok")
        self.assertLessEqual(short_res["score"], 85)
        self.assertNotEqual(short_res["band"], "alta")
        self.assertIn("short_text", short_res["reasons"])

    def test_laws_json_serialization_and_ui_quality_badges_filter_modal_and_warning(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data" / "mcr"
            txt_dir = data_dir / "txt"
            txt_dir.mkdir(parents=True)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            (txt_dir / "13663.txt").write_text(self.LO_870_NOISY_SAMPLE, encoding="utf-8")
            (txt_dir / "11401.txt").write_text(self.LO_870_NOISY_SAMPLE, encoding="utf-8")
            (txt_dir / "15507.txt").write_text(self.CLEAN_NATIVE_SAMPLE, encoding="utf-8")
            (txt_dir / "1656.txt").write_text(self.MEDIUM_QUALITY_SAMPLE, encoding="utf-8")
            (txt_dir / "9999.txt").write_text(
                "Lei proveniente do(a) PROJETO DE LEI 44/2009",
                encoding="utf-8",
            )

            catalog = [
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1972-08-17;870",
                    "source_id": 13663,
                    "tipo_sigla": "LO",
                    "numero": "870",
                    "ano": 1972,
                    "data": "1972-08-17",
                    "ementa": "Autoriza abertura de crédito adicional especial.",
                    "url_norma": "https://sapl.example.org/norma/13663",
                    "url_pdf": "https://sapl.example.org/media/13663.pdf",
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-05-28;5585",
                    "source_id": 11401,
                    "tipo_sigla": "LO",
                    "numero": "5585",
                    "ano": 2025,
                    "data": "2025-05-28",
                    "ementa": "Norma com divergência apenas de metadados no catálogo SAPL.",
                    "url_norma": "https://sapl.example.org/norma/11401",
                    "url_pdf": "https://sapl.example.org/media/11401.pdf",
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:emenda.lei.organica:2004-08-15;9",
                    "source_id": 15507,
                    "tipo_sigla": "ELO",
                    "numero": "9",
                    "ano": 2004,
                    "data": "2004-08-15",
                    "ementa": "Altera dispositivos da Lei Orgânica.",
                    "url_norma": "https://sapl.example.org/norma/15507",
                    "url_pdf": "https://sapl.example.org/media/15507.pdf",
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:emenda.lei.organica:2013-03-10;21",
                    "source_id": 1656,
                    "tipo_sigla": "ELO",
                    "numero": "21",
                    "ano": 2013,
                    "data": "2013-03-10",
                    "ementa": "Abre crédito suplementar.",
                    "url_norma": "https://sapl.example.org/norma/1656",
                    "url_pdf": "https://sapl.example.org/media/1656.pdf",
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-05-01;50",
                    "source_id": 9999,
                    "tipo_sigla": "LC",
                    "numero": "50",
                    "ano": 2024,
                    "data": "2024-05-01",
                    "ementa": "Norma apenas com stub de migração.",
                    "url_norma": "https://sapl.example.org/norma/9999",
                    "url_pdf": "https://sapl.example.org/media/9999.pdf",
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")

            sha_13663 = hashlib.sha256(self.LO_870_NOISY_SAMPLE.encode("utf-8")).hexdigest()
            snippet_13663 = "Cr$ 45560,00 (QUATRO MIL, QUINHENTOS E SESSENTA CRUZEIROS)"
            start_13663 = self.LO_870_NOISY_SAMPLE.index(snippet_13663)
            achados = [
                {
                    "id": "MCR-01620",
                    "categoria": "numeral_extenso_divergente",
                    "grau": "provavel",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1972-08-17;870",
                    "norma_origem": "LO 870/1972",
                    "url_origem": "https://sapl.example.org/norma/13663",
                    "urn_alvo": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1972-08-17;870",
                    "norma_alvo": "LO 870/1972",
                    "url_alvo": "https://sapl.example.org/norma/13663",
                    "detalhe": "Valor numérico diverge do valor por extenso.",
                    "trecho": snippet_13663,
                    "teorema": "num_extenso_01620",
                    "evidencia": "structurally_checked",
                    "evidencias": [
                        {
                            "papel": "numeral_extenso",
                            "tipo_fonte": "texto_extraido",
                            "source_id": 13663,
                            "sha256": sha_13663,
                            "trecho_exato": snippet_13663,
                            "inicio": start_13663,
                            "fim": start_13663 + len(snippet_13663),
                            "linha_inicio": 4,
                            "linha_fim": 4,
                        }
                    ],
                },
                {
                    "id": "MCR-00060",
                    "categoria": "publicacao_anterior_sancao",
                    "grau": "certo",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-05-28;5585",
                    "norma_origem": "LO 5585/2025",
                    "url_origem": "https://sapl.example.org/norma/11401",
                    "urn_alvo": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-05-28;5585",
                    "norma_alvo": "LO 5585/2025",
                    "url_alvo": "https://sapl.example.org/norma/11401",
                    "detalhe": "Publicação (20250526) anterior à sanção (20250528)",
                    "trecho": '"data":"2025-05-28"; "data_publicacao":"2025-05-26"',
                    "teorema": "pub_ant_00060",
                    "evidencia": "structurally_checked",
                    "evidencias": [
                        {
                            "papel": "metadado_sancao",
                            "tipo_fonte": "catalogo_sapl",
                            "source_id": 11401,
                            "snapshot": "catalog.json?source_id=11401",
                            "sha256": "0" * 64,
                            "trecho_exato": '"data":"2025-05-28"',
                            "inicio": 0,
                            "fim": 19,
                            "linha_inicio": 1,
                            "linha_fim": 1,
                            "ponteiro_json": "/data",
                        }
                    ],
                },
                {
                    "id": "MCR-00099",
                    "categoria": "artigo_duplicado",
                    "grau": "provavel",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1972-08-17;870",
                    "norma_origem": "LO 870/1972",
                    "url_origem": "https://sapl.example.org/norma/13663",
                    "urn_alvo": "",
                    "norma_alvo": "",
                    "url_alvo": "",
                    "detalhe": "Achado legado sem evidencias em lei de baixa qualidade.",
                    "trecho": "Art. 1º",
                    "teorema": "art_dup_00099",
                    "evidencia": "structurally_checked",
                    "evidencias": [],
                },
                {
                    "id": "MCR-00001",
                    "categoria": "artigo_duplicado",
                    "grau": "certo",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:emenda.lei.organica:2004-08-15;9",
                    "norma_origem": "ELO 9/2004",
                    "url_origem": "https://sapl.example.org/norma/15507",
                    "urn_alvo": "",
                    "norma_alvo": "",
                    "url_alvo": "",
                    "detalhe": "Artigo duplicado em texto limpo.",
                    "trecho": "Art. 1º",
                    "teorema": "art_dup_00001",
                    "evidencia": "kernel_verified",
                    "evidencias": [],
                },
            ]
            resumo = {
                "normas_no_catalogo": 5,
                "normas_com_texto": 4,
                "normas_revogadas_detectadas": 0,
                "total_achados": 4,
                "por_categoria": {
                    "numeral_extenso_divergente": 1,
                    "publicacao_anterior_sancao": 1,
                    "artigo_duplicado": 2,
                },
                "revogadas": {},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")

            out_html = docs_dir / "index.html"
            count = generate_site(res_dir, out_html, data_dir=data_dir)
            self.assertEqual(count, 4)

            laws = json.loads((docs_dir / "laws.json").read_text(encoding="utf-8"))
            by_id = {entry["id"]: entry for entry in laws}
            self.assertEqual(by_id[13663]["x"], 1)
            self.assertEqual(by_id[13663]["f"], 2)
            self.assertEqual(by_id[13663]["q"]["v"], SCORE_VERSION)
            self.assertEqual(by_id[13663]["q"]["b"], "baixa")
            self.assertLess(by_id[13663]["q"]["s"], 75)
            self.assertEqual(by_id[11401]["q"]["b"], "baixa")

            self.assertEqual(by_id[15507]["x"], 1)
            self.assertEqual(by_id[15507]["q"]["b"], "alta")
            self.assertGreaterEqual(by_id[15507]["q"]["s"], 90)

            self.assertEqual(by_id[1656]["x"], 1)
            self.assertEqual(by_id[1656]["q"]["b"], "media")
            self.assertTrue(75 <= by_id[1656]["q"]["s"] <= 89)

            self.assertEqual(by_id[9999]["x"], 0)
            self.assertIsNone(by_id[9999]["q"]["s"])
            self.assertIsNone(by_id[9999]["q"]["b"])
            self.assertEqual(by_id[9999]["q"]["r"], ["placeholder"])

            site = _load_generated_site(out_html)
            html = site["html"]
            self.assertNotIn("→", html)
            self.assertNotIn("↗", html)
            self.assertIn('id="law-qualidade"', html)
            self.assertIn('id="modal-quality"', html)

            embedded = site["payload"]
            self.assertIn("13663", embedded["low_quality_sources"])
            self.assertNotIn("11401", embedded["low_quality_sources"])
            self.assertNotIn("15507", embedded["low_quality_sources"])
            rows_by_id = {row["id"]: row for row in embedded["rows"]}
            self.assertEqual(rows_by_id["MCR-01620"]["evidencias"][0]["sha256"], sha_13663)
            self.assertEqual(rows_by_id["MCR-01620"]["evidencia"], "structurally_checked")
            self.assertEqual(rows_by_id["MCR-00001"]["evidencia"], "kernel_verified")

            laws_json = (docs_dir / "laws.json").read_text(encoding="utf-8")
            txt_1972 = (docs_dir / "txt" / "1972.json").read_text(encoding="utf-8")
            txt_2004 = (docs_dir / "txt" / "2004.json").read_text(encoding="utf-8")

            harness = root / "test_quality_ui.mjs"
            harness.write_text(
                f"""
import assert from "node:assert/strict";
import vm from "node:vm";

const elements = new Map();
function makeEl(id) {{
  const listeners = new Map();
  const attrs = new Map();
  const el = {{
    id,
    innerHTML: "",
    textContent: "",
    value: "",
    href: "",
    className: "",
    children: [],
    hidden: false,
    open: false,
    disabled: false,
    style: {{}},
    dataset: {{}},
    appendChild(child) {{ el.children.push(child); return child; }},
    classList: {{
      _set: new Set(),
      add(...cs) {{ for (const c of cs) this._set.add(c); }},
      remove(...cs) {{ for (const c of cs) this._set.delete(c); }},
      toggle(c, on) {{ if (on === undefined) {{ this._set.has(c) ? this._set.delete(c) : this._set.add(c); }} else if (on) this._set.add(c); else this._set.delete(c); }},
      contains(c) {{ return this._set.has(c); }},
    }},
    addEventListener(type, fn) {{
      if (!listeners.has(type)) listeners.set(type, []);
      listeners.get(type).push(fn);
    }},
    dispatchEvent(type, ev = {{}}) {{
      for (const fn of listeners.get(type) || []) fn({{ target: el, currentTarget: el, ...ev }});
    }},
    setAttribute(k, v) {{ attrs.set(k, String(v)); }},
    getAttribute(k) {{ return attrs.has(k) ? attrs.get(k) : null; }},
    removeAttribute(k) {{ attrs.delete(k); }},
    querySelectorAll() {{ return []; }},
    querySelector() {{ return null; }},
    focus() {{}},
    showModal() {{ el.open = true; }},
    close() {{ if (!el.open) return; el.open = false; el.dispatchEvent("close"); }},
  }};
  return el;
}}

function getEl(id) {{
  if (!elements.has(id)) elements.set(id, makeEl(id));
  return elements.get(id);
}}

getEl("site-assets").textContent = {json.dumps(site["asset_urls_raw"])};

const locationObj = {{ hash: "#auditoria" }};
const sandbox = {{
  console,
  URLSearchParams,
  setTimeout,
  clearTimeout,
  location: locationObj,
  history: {{ replaceState(_s, _t, url) {{ locationObj.hash = url; }} }},
  document: {{
    activeElement: null,
    getElementById: getEl,
    createElement: tag => makeEl(tag),
    addEventListener() {{}},
  }},
  window: {{
    addEventListener() {{}},
    getSelection() {{ return ""; }},
  }},
  fetch: async (url) => {{
    if (url === {json.dumps(site["asset_urls"]["laws"].removeprefix("."))}) {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(laws_json)}) }};
    }}
    if (url === {json.dumps(site["asset_urls"]["txt"]["1972"].removeprefix("."))}) {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(txt_1972)}) }};
    }}
    if (url === {json.dumps(site["asset_urls"]["txt"]["2004"].removeprefix("."))}) {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(txt_2004)}) }};
    }}
    return {{ ok: false, status: 404, json: async () => ({{}}) }};
  }},
}};

const ctx = vm.createContext(sandbox);
vm.runInContext({json.dumps(site["data_js"])}, ctx);
vm.runInContext({json.dumps(site["app_js"])}, ctx);

// 1. Findings view:
// - Compact rows render all 4 findings without inline OCR warnings or arrows
// - low_quality_sources excludes metadata-only 11401 and includes texto_extraido 13663
const embeddedData = sandbox.MCR_SITE_DATA;
assert.equal("11401" in (embeddedData.low_quality_sources || {{}}), false);
assert.equal("13663" in (embeddedData.low_quality_sources || {{}}), true);

function rowById(html, id) {{
  const found = html.split('<tr class="finding-row"').slice(1).find(c => c.includes(id));
  assert.ok(found, `missing finding row ${{id}}`);
  return found;
}}
const auditHtml = getEl("tbody").innerHTML;
assert.equal(auditHtml.split('<tr class="finding-row"').slice(1).length, 4);
assert.ok(rowById(auditHtml, "MCR-01620"));
assert.ok(rowById(auditHtml, "MCR-00060"));
assert.ok(rowById(auditHtml, "MCR-00099"));
assert.ok(rowById(auditHtml, "MCR-00001"));
assert.doesNotMatch(auditHtml, /finding-quality-warning/);
assert.doesNotMatch(auditHtml, /[→↗]/);

// 2. Catálogo view: renders Alta/Média/Baixa/Sem texto badges and filters by #law-qualidade
vm.runInContext("setView('catalog')", ctx);
await vm.runInContext("loadCatalog()", ctx);
await new Promise(r => setImmediate(r));
const allCatalogHtml = getEl("law-tbody").innerHTML;
assert.match(allCatalogHtml, /data-quality-band="baixa"/);
assert.match(allCatalogHtml, /data-quality-band="alta"/);
assert.match(allCatalogHtml, /data-quality-band="media"/);
assert.match(allCatalogHtml, /data-quality-band="sem_texto"/);
assert.doesNotMatch(allCatalogHtml, /[→↗]/);

const qualSelect = getEl("law-qualidade");
qualSelect.value = "baixa";
qualSelect.dispatchEvent("change");
const lowOnlyIds = [...getEl("law-tbody").innerHTML.matchAll(/data-open-id="(\\d+)"/g)].map(m => Number(m[1]));
assert.deepEqual([...new Set(lowOnlyIds)].sort((a, b) => a - b), [11401, 13663]);

// Re-render findings after catalog loaded (catalogLawsById now has 11401 as baixa):
// MCR-00060 (metadata-only) must STILL not have a low-quality source entry
vm.runInContext("setView('auditoria'); render();", ctx);
assert.equal(vm.runInContext("getLowQualityForFinding(DATA.rows.find(r => r.id === 'MCR-00060'))", ctx), null);
vm.runInContext("setView('catalog')", ctx);

qualSelect.value = "sem_texto";
qualSelect.dispatchEvent("change");
const noTextIds = [...getEl("law-tbody").innerHTML.matchAll(/data-open-id="(\\d+)"/g)].map(m => Number(m[1]));
assert.deepEqual([...new Set(noTextIds)], [9999]);

qualSelect.value = "";
qualSelect.dispatchEvent("change");

// 3. Law modal: sidebar shows score/band and plain-Portuguese reasons without duplicating header PDF/SAPL links
await vm.runInContext("openLawModal(13663, {{ fromCatalog: true }})", ctx);
const modalQualityLow = getEl("modal-quality");
assert.equal(modalQualityLow.hidden, false);
assert.match(modalQualityLow.className, /is-low/);
assert.match(modalQualityLow.innerHTML, /Baixa \\(\\d+\\/100\\)/);
assert.match(modalQualityLow.innerHTML, /modal-quality-reasons/);
assert.doesNotMatch(modalQualityLow.innerHTML, /Conferir no PDF oficial|Abrir registro no SAPL/);
assert.equal(getEl("modal-pdf").href, "https://sapl.example.org/media/13663.pdf");
assert.equal(getEl("modal-sapl").href, "https://sapl.example.org/norma/13663");
assert.doesNotMatch(modalQualityLow.innerHTML, /[→↗]/);
assert.equal(getEl("modal-sidebar").hidden, false);
assert.equal(getEl("modal-findings").hidden, false);
assert.equal(getEl("modal-jump-list").children.length, 2);

await vm.runInContext("openLawModal(15507, {{ fromCatalog: true }})", ctx);
const modalQualityHigh = getEl("modal-quality");
assert.equal(modalQualityHigh.hidden, false);
assert.doesNotMatch(modalQualityHigh.className, /is-low/);
assert.match(modalQualityHigh.innerHTML, /Alta \\(\\d+\\/100\\)/);

await vm.runInContext("openLawModal(9999, {{ fromCatalog: true }})", ctx);
const modalQualityEmpty = getEl("modal-quality");
assert.equal(modalQualityEmpty.hidden, false);
assert.match(modalQualityEmpty.innerHTML, /Sem texto/);
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(harness)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)

    def test_achados_sort_options_select_pagination_hash_and_overlays(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data" / "mcr"
            (data_dir / "txt").mkdir(parents=True)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            sample_txt = "Art. 1º Texto da norma de teste para evidência.\nArt. 2º Revogam-se disposições.\n"
            sample_sha = hashlib.sha256(sample_txt.encode("utf-8")).hexdigest()

            # Deliberately invert source_ids relative to norm order to prove SAPL IDs are never used for sorting.
            catalog = [
                {
                    "source_id": 901,
                    "urn": "urn:lex:br;pr;mcr:municipal:lei:2021;10",
                    "tipo_sigla": "LO",
                    "numero": "10",
                    "ano": 2021,
                    "data": "2021-06-15",
                    "ementa": "LO 10/2021",
                    "url_norma": "https://example.org/norma/901",
                    "url_pdf": None,
                },
                {
                    "source_id": 102,
                    "urn": "urn:lex:br;pr;mcr:municipal:lei:2022;2",
                    "tipo_sigla": "LO",
                    "numero": "2",
                    "ano": 2022,
                    "data": "2022-05-01",
                    "ementa": "LO 2/2022",
                    "url_norma": "https://example.org/norma/102",
                    "url_pdf": None,
                },
                {
                    "source_id": 503,
                    "urn": "urn:lex:br;pr;mcr:municipal:lei:2020;10",
                    "tipo_sigla": "LO",
                    "numero": "10",
                    "ano": 2020,
                    "data": "2020-03-10",
                    "ementa": "LO 10/2020",
                    "url_norma": "https://example.org/norma/503",
                    "url_pdf": None,
                },
                {
                    "source_id": 404,
                    "urn": "urn:lex:br;pr;mcr:municipal:lei.complementar:2022;15",
                    "tipo_sigla": "LC",
                    "numero": "15",
                    "ano": 2022,
                    "data": "2022-07-01",
                    "ementa": "LC 15/2022",
                    "url_norma": "https://example.org/norma/404",
                    "url_pdf": None,
                },
                {
                    "source_id": 305,
                    "urn": "urn:lex:br;pr;mcr:municipal:emenda.lei.organica:2023;1",
                    "tipo_sigla": "ELO",
                    "numero": "1",
                    "ano": 2023,
                    "data": "2023-01-02",
                    "ementa": "ELO 1/2023",
                    "url_norma": "https://example.org/norma/305",
                    "url_pdf": None,
                },
                {
                    "source_id": 206,
                    "urn": "urn:lex:br;pr;mcr:municipal:lei.organica:1990;sn",
                    "tipo_sigla": "LOM",
                    "numero": "S/N",
                    "ano": 1990,
                    "data": "1990-04-05",
                    "ementa": "LOM S/N/1990",
                    "url_norma": "https://example.org/norma/206",
                    "url_pdf": None,
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
            for law in catalog:
                (data_dir / "txt" / f"{law['source_id']}.txt").write_text(sample_txt, encoding="utf-8")

            # 12 deliberately shuffled rows (>10) with:
            # - inverted grau vs category severity (high category with grau="baixo", low category with grau="certo")
            # - numeric norm order (LO 2/2022 vs LO 10/2020 vs LO 10/2021, LO 2-A/2022, LOM S/N/1990, ELO 1/2023, LC 15/2022)
            # - unparseable norms & year 0
            # - duplicate sort keys with natural ID ties (MCR-2 vs MCR-10) and equal IDs (MCR-DUP x2)
            achados = [
                {
                    "id": "MCR-10",
                    "categoria": "alinea_duplicada",  # low ("Alínea duplicada")
                    "grau": "certo",  # inverted vs low severity
                    "norma_origem": "LO 10/2021",
                    "urn_origem": catalog[0]["urn"],
                    "url_origem": catalog[0]["url_norma"],
                    "detalhe": "Detalhe alpha LO 10/2021",
                    "evidencias": [
                        {
                            "tipo_fonte": "texto_extraido",
                            "source_id": 901,
                            "sha256": sample_sha,
                            "inicio": 0,
                            "fim": 24,
                            "linha_inicio": 1,
                            "linha_fim": 1,
                            "trecho_exato": sample_txt[:24],
                        }
                    ],
                },
                {
                    "id": "MCR-2",
                    "categoria": "data_impossivel",  # high ("Data impossível")
                    "grau": "baixo",  # inverted vs high severity
                    "norma_origem": "LO 10/2021",
                    "urn_origem": catalog[0]["urn"],
                    "url_origem": catalog[0]["url_norma"],
                    "detalhe": "Detalhe alpha LO 10/2021 critico",
                },
                {
                    "id": "MCR-7",
                    "categoria": "remissao_norma_revogada",  # med ("Norma revogada")
                    "grau": "certo",
                    "norma_origem": "LO 2/2022",
                    "urn_origem": catalog[1]["urn"],
                    "url_origem": catalog[1]["url_norma"],
                    "detalhe": "Detalhe LO 2/2022",
                },
                {
                    "id": "MCR-3",
                    "categoria": "remissao_artigo_inexistente",  # high ("Artigo inexistente")
                    "grau": "provavel",
                    "norma_origem": "LO 10/2020",
                    "urn_origem": catalog[2]["urn"],
                    "url_origem": catalog[2]["url_norma"],
                    "detalhe": "Detalhe LO 10/2020",
                },
                {
                    "id": "MCR-11",
                    "categoria": "clausula_revogacao_generica",  # low ("Revogação genérica")
                    "grau": "certo",
                    "norma_origem": "LC 15/2022",
                    "urn_origem": catalog[3]["urn"],
                    "url_origem": catalog[3]["url_norma"],
                    "detalhe": "Detalhe LC 15/2022",
                },
                {
                    "id": "MCR-4",
                    "categoria": "publicacao_anterior_sancao",  # high ("Publicação < sanção")
                    "grau": "certo",
                    "norma_origem": "ELO 1/2023",
                    "urn_origem": catalog[4]["urn"],
                    "url_origem": catalog[4]["url_norma"],
                    "detalhe": "Detalhe ELO 1/2023",
                },
                {
                    "id": "MCR-8",
                    "categoria": "paragrafo_unico_com_numerado",  # med ("Parágrafo único + §")
                    "grau": "certo",
                    "norma_origem": "LOM S/N/1990",
                    "urn_origem": catalog[5]["urn"],
                    "url_origem": catalog[5]["url_norma"],
                    "detalhe": "Detalhe LOM S/N/1990",
                },
                {
                    "id": "MCR-5",
                    "categoria": "data_impossivel",  # high
                    "grau": "certo",
                    "norma_origem": "LO 2-A/2022",
                    "urn_origem": "",
                    "url_origem": "",
                    "detalhe": "Detalhe LO 2-A/2022",
                },
                {
                    "id": "MCR-12",
                    "categoria": "remissao_norma_revogada",  # med
                    "grau": "certo",
                    "norma_origem": "Norma sem formato",
                    "urn_origem": "",
                    "url_origem": "",
                    "detalhe": "Detalhe norma invalida 12",
                },
                {
                    "id": "MCR-1",
                    "categoria": "alinea_duplicada",  # low
                    "grau": "certo",
                    "norma_origem": "",
                    "urn_origem": "",
                    "url_origem": "",
                    "detalhe": "Detalhe sem norma 1",
                },
                {
                    "id": "MCR-DUP",
                    "categoria": "data_impossivel",  # high
                    "grau": "certo",
                    "norma_origem": "LO 2/2022",
                    "urn_origem": catalog[1]["urn"],
                    "url_origem": catalog[1]["url_norma"],
                    "detalhe": "Duplicado primeiro na entrada",
                },
                {
                    "id": "MCR-DUP",
                    "categoria": "data_impossivel",  # high
                    "grau": "certo",
                    "norma_origem": "LO 2/2022",
                    "urn_origem": catalog[1]["urn"],
                    "url_origem": catalog[1]["url_norma"],
                    "detalhe": "Duplicado segundo na entrada",
                },
            ]
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(
                json.dumps(
                    {
                        "normas_no_catalogo": len(catalog),
                        "normas_com_texto": len(catalog),
                        "normas_revogadas_detectadas": 0,
                        "total_achados": len(achados),
                        "revogadas": {},
                    }
                ),
                encoding="utf-8",
            )

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=data_dir)
            html = out_html.read_text(encoding="utf-8")

            # Markup & accessibility checks
            self.assertIn('<label for="audit-sort">Ordenar por</label>', html)
            self.assertIn('<select id="audit-sort">', html)
            for opt_val in (
                "",
                "sev:desc",
                "sev:asc",
                "norma:asc",
                "norma:desc",
                "ano:desc",
                "ano:asc",
                "cat:asc",
                "cat:desc",
            ):
                self.assertIn(f'<option value="{opt_val}">', html)
            findings_section_match = re.search(
                r'<main class="content" id="view-findings"[\s\S]*?</main>', html
            )
            self.assertIsNotNone(findings_section_match)
            self.assertIn('id="audit-th-norma" aria-sort="none"', findings_section_match.group(0))
            self.assertIn('id="audit-th-cat" aria-sort="none"', findings_section_match.group(0))
            self.assertNotIn("↗", html)
            self.assertNotIn("→", html)

            harness = root / "test_achados_sort.mjs"
            harness.write_text(
                rf"""
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

const htmlPath = {json.dumps(str(out_html))};
const html = fs.readFileSync(htmlPath, "utf8");
const baseDir = path.dirname(htmlPath);
const assetsMatch = html.match(/<script id="site-assets" type="application\/json">([\s\S]*?)<\/script>/);
assert.ok(assetsMatch);
const dataSrcMatch = html.match(/<script src="([^"]*assets\/data\.js[^"]*)"><\/script>/);
const appSrcMatch = html.match(/<script src="([^"]*assets\/app\.js[^"]*)"><\/script>/);
assert.ok(dataSrcMatch);
assert.ok(appSrcMatch);
const dataJs = fs.readFileSync(path.join(baseDir, dataSrcMatch[1].split("?")[0]), "utf8");
const appJs = fs.readFileSync(path.join(baseDir, appSrcMatch[1].split("?")[0]), "utf8");

function makeDom(initialUrl = "/achados", extraRows = 0) {{
  const elements = new Map();
  const winListeners = new Map();
  function splitUrl(u) {{
    const s = String(u || "/");
    if (s.startsWith("#")) return {{ pathname: "/", search: "", hash: s }};
    const hIdx = s.indexOf("#");
    const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
    const hash = hIdx === -1 ? "" : s.slice(hIdx);
    const qIdx = beforeHash.indexOf("?");
    const pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
    const search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
    return {{ pathname, search, hash }};
  }}
  let historyStack = [splitUrl(initialUrl)];
  let historyIdx = 0;

  function fireWin(type) {{
    for (const fn of winListeners.get(type) || []) fn({{ type }});
  }}
  function curUrl() {{
    const e = historyStack[historyIdx] || {{ pathname: "/", search: "", hash: "" }};
    return (e.pathname || "/") + (e.search || "") + (e.hash || "");
  }}

  const locationObj = {{
    get pathname() {{ return (historyStack[historyIdx] || {{}}).pathname || "/"; }},
    get search() {{ return (historyStack[historyIdx] || {{}}).search || ""; }},
    get hash() {{ return (historyStack[historyIdx] || {{}}).hash || ""; }},
    set hash(v) {{
      const next = splitUrl(String(v || ""));
      if (next.pathname === this.pathname && next.search === this.search && next.hash === this.hash) return;
      historyStack = historyStack.slice(0, historyIdx + 1);
      historyStack.push(next);
      historyIdx = historyStack.length - 1;
      fireWin(String(v || "").startsWith("#") ? "hashchange" : "popstate");
    }},
  }};

  const historyObj = {{
    replaceState(_s, _t, url) {{
      historyStack[historyIdx] = splitUrl(url);
    }},
    pushState(_s, _t, url) {{
      historyStack = historyStack.slice(0, historyIdx + 1);
      historyStack.push(splitUrl(url));
      historyIdx = historyStack.length - 1;
    }},
    back() {{
      if (historyIdx > 0) {{
        historyIdx--;
        fireWin("popstate");
      }}
    }},
    forward() {{
      if (historyIdx < historyStack.length - 1) {{
        historyIdx++;
        fireWin("popstate");
      }}
    }},
  }};

  function makeEl(id) {{
    let _html = "";
    const listeners = new Map();
    const attrs = new Map();
    const classes = new Set();
    const el = {{
      id,
      hidden: false,
      disabled: false,
      open: false,
      value: "",
      textContent: "",
      style: {{ display: "" }},
      dataset: {{}},
      parentElement: {{ clientWidth: 720 }},
      classList: {{
        add(c) {{ classes.add(c); }},
        remove(c) {{ classes.delete(c); }},
        toggle(c, f) {{
          if (f === undefined) {{
            if (classes.has(c)) classes.delete(c); else classes.add(c);
          }} else if (f) classes.add(c);
          else classes.delete(c);
        }},
        contains(c) {{ return classes.has(c); }},
      }},
      get innerHTML() {{ return _html; }},
      set innerHTML(v) {{ _html = String(v); }},
      setAttribute(k, v) {{ attrs.set(k, String(v)); }},
      getAttribute(k) {{ return attrs.has(k) ? attrs.get(k) : null; }},
      removeAttribute(k) {{ attrs.delete(k); }},
      addEventListener(type, fn) {{
        if (!listeners.has(type)) listeners.set(type, []);
        listeners.get(type).push(fn);
      }},
      dispatch(type, extra = {{}}) {{
        for (const fn of listeners.get(type) || []) {{
          fn({{ target: el, currentTarget: el, preventDefault() {{}}, ...extra }});
        }}
      }},
      showModal() {{ el.open = true; }},
      close() {{
        if (!el.open) return;
        el.open = false;
        el.dispatch("close");
      }},
      querySelector() {{ return null; }},
      querySelectorAll(sel) {{
        if (id === "active-filters" && sel === "button[data-clear]") {{
          return [];
        }}
        return [];
      }},
      closest() {{ return null; }},
      children: [],
      appendChild(child) {{ el.children.push(child); return child; }},
      focus() {{}},
      scrollIntoView() {{}},
      getBoundingClientRect() {{ return {{ width: 720, height: 240 }}; }},
    }};
    return el;
  }}

  function getEl(id) {{
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  }}
  getEl("site-assets").textContent = assetsMatch[1];

  const sandbox = {{
    console,
    URLSearchParams,
    setTimeout,
    clearTimeout,
    requestAnimationFrame: fn => fn(),
    location: locationObj,
    history: historyObj,
    window: {{
      innerWidth: 1200,
      addEventListener(type, fn) {{
        if (!winListeners.has(type)) winListeners.set(type, []);
        winListeners.get(type).push(fn);
      }},
      scrollTo() {{}},
    }},
    document: {{
      activeElement: null,
      body: {{ style: {{ overflow: "" }} }},
      getElementById: getEl,
      createElement: tag => makeEl(tag),
      querySelector() {{ return null; }},
      querySelectorAll() {{ return []; }},
      addEventListener() {{}},
    }},
    fetch: async (url) => {{
      const s = String(url || "").split("?")[0];
      if (s.endsWith("laws.json")) {{
        return {{
          ok: true,
          status: 200,
          json: async () => [
            {{ id: 901, t: "LO", n: "10", y: 2021, d: "2021-06-15", e: "LO 10/2021", c: "outros", r: false, f: 2, x: 1, u: "https://example.org/norma/901" }},
          ],
          text: async () => "[]",
        }};
      }}
      if (s.endsWith(".json")) {{
        return {{
          ok: true,
          status: 200,
          json: async () => ({{ "901": {json.dumps(sample_txt)} }}),
          text: async () => JSON.stringify({{ "901": {json.dumps(sample_txt)} }}),
        }};
      }}
      return {{
        ok: true,
        status: 200,
        json: async () => ({{}}),
        text: async () => {json.dumps(sample_txt)},
      }};
    }},
  }};
  sandbox.window.location = locationObj;
  sandbox.window.history = historyObj;
  sandbox.globalThis = sandbox;
  const ctx = vm.createContext(sandbox);
  vm.runInContext(dataJs, ctx);
  if (extraRows > 0) {{
    vm.runInContext(
      `for (let i = 0; i < ${{extraRows}}; i++) globalThis.MCR_SITE_DATA.rows.push({{ ...globalThis.MCR_SITE_DATA.rows[0], id: "MCR-EXTRA-" + i }});`,
      ctx
    );
  }}
  vm.runInContext(appJs, ctx);

  function renderedKeys() {{
    const htmlStr = getEl("tbody").innerHTML;
    const rows = [...htmlStr.matchAll(/<tr class="finding-row"[^>]*>([\s\S]*?)<\/tr>/g)];
    return rows.map(m => {{
      const id = (m[1].match(/<span class="finding-id num"[^>]*>([^<]+)<\/span>/) || [])[1] || "";
      const det = (m[1].match(/<span class="finding-summary"[^>]*>([^<]+)<\/span>/) || [])[1] || "";
      return id === "MCR-DUP" ? `${{id}}:${{det.includes("primeiro") ? "1" : "2"}}` : id;
    }});
  }}

  function collectAllPages() {{
    assert.equal(getEl("page-info").textContent, "Página 1 / 1");
    return renderedKeys();
  }}

  return {{ ctx, getEl, locationObj, historyObj, curUrl, renderedKeys, collectAllPages }};
}}

const initialInputOrder = [
  "MCR-10", "MCR-2", "MCR-7", "MCR-3", "MCR-11", "MCR-4",
  "MCR-8", "MCR-5", "MCR-12", "MCR-1", "MCR-DUP:1", "MCR-DUP:2",
];

// 1. Default order preserves input order and omits sort/dir from URL.
const app = makeDom("/achados");
assert.equal(app.curUrl(), "/achados");
assert.equal(app.getEl("audit-sort").value, "");
assert.equal(app.getEl("match-count").textContent, "12 / 12");
assert.deepEqual(app.collectAllPages(), initialInputOrder);

function selectSort(val) {{
  const sel = app.getEl("audit-sort");
  sel.value = val;
  sel.dispatch("change");
}}

// 2. Severity desc (high -> med -> low, using category severity NOT grau, natural ID + input order ties).
selectSort("sev:desc");
assert.equal(app.curUrl(), "/achados?sort=sev&dir=desc");
assert.deepEqual(app.collectAllPages(), [
  "MCR-2", "MCR-3", "MCR-4", "MCR-5", "MCR-DUP:1", "MCR-DUP:2",
  "MCR-7", "MCR-8", "MCR-12",
  "MCR-1", "MCR-10", "MCR-11",
]);

// 3. Severity asc (low -> med -> high).
selectSort("sev:asc");
assert.equal(app.curUrl(), "/achados?sort=sev&dir=asc");
assert.equal(app.getEl("page-info").textContent, "Página 1 / 1");
assert.deepEqual(app.collectAllPages(), [
  "MCR-1", "MCR-10", "MCR-11",
  "MCR-7", "MCR-8", "MCR-12",
  "MCR-2", "MCR-3", "MCR-4", "MCR-5", "MCR-DUP:1", "MCR-DUP:2",
]);

// 3b. Multi-page (>25 rows): switching sort from page 2 resets page to 1.
const pagedApp = makeDom("/achados?sort=sev&dir=desc", 15);
pagedApp.getEl("next-btn").dispatch("click");
assert.equal(pagedApp.getEl("page-info").textContent, "Página 2 / 2");
const pagedSel = pagedApp.getEl("audit-sort");
pagedSel.value = "sev:asc";
pagedSel.dispatch("change");
assert.equal(pagedApp.curUrl(), "/achados?sort=sev&dir=asc");
assert.equal(pagedApp.getEl("page-info").textContent, "Página 1 / 2");

// 4. Norma de origem asc (tipo, numeric number 2 < 10, year; missing/unparseable last; natural ID + input order ties).
selectSort("norma:asc");
assert.equal(app.curUrl(), "/achados?sort=norma&dir=asc");
assert.deepEqual(app.collectAllPages(), [
  "MCR-4",          // ELO 1/2023
  "MCR-11",         // LC 15/2022
  "MCR-5",          // LO 2-A/2022 (num 2, year 2022)
  "MCR-7",          // LO 2/2022   (num 2, year 2022)
  "MCR-DUP:1",      // LO 2/2022   (num 2, year 2022, equal ID input order 1)
  "MCR-DUP:2",      // LO 2/2022   (num 2, year 2022, equal ID input order 2)
  "MCR-3",          // LO 10/2020  (num 10, year 2020)
  "MCR-2",          // LO 10/2021  (num 10, year 2021, natural ID MCR-2 < MCR-10)
  "MCR-10",         // LO 10/2021  (num 10, year 2021)
  "MCR-8",          // LOM S/N/1990 (num 0, year 1990)
  "MCR-1",          // "" (missing last, natural ID MCR-1 < MCR-12)
  "MCR-12",         // "Norma sem formato" (unparseable last)
]);

// 5. Norma de origem desc (missing/unparseable STILL last; ties STILL natural ascending ID + input order).
selectSort("norma:desc");
assert.equal(app.curUrl(), "/achados?sort=norma&dir=desc");
assert.deepEqual(app.collectAllPages(), [
  "MCR-8",          // LOM S/N/1990
  "MCR-2",          // LO 10/2021 (tie ascending ID: MCR-2 before MCR-10)
  "MCR-10",         // LO 10/2021
  "MCR-3",          // LO 10/2020
  "MCR-5",          // LO 2-A/2022 (ties ascending ID: MCR-5, MCR-7, MCR-DUP:1, MCR-DUP:2)
  "MCR-7",          // LO 2/2022
  "MCR-DUP:1",      // LO 2/2022
  "MCR-DUP:2",      // LO 2/2022
  "MCR-11",         // LC 15/2022
  "MCR-4",          // ELO 1/2023
  "MCR-1",          // missing last
  "MCR-12",         // unparseable last
]);

// 6. Ano desc (2023 -> 2022 -> 2021 -> 2020 -> 1990 -> 0 last) & Ano asc (1990 -> 2023 -> 0 last).
selectSort("ano:desc");
assert.equal(app.curUrl(), "/achados?sort=ano&dir=desc");
assert.deepEqual(app.collectAllPages(), [
  "MCR-4",                                        // 2023
  "MCR-5", "MCR-7", "MCR-11", "MCR-DUP:1", "MCR-DUP:2", // 2022
  "MCR-2", "MCR-10",                              // 2021
  "MCR-3",                                        // 2020
  "MCR-8",                                        // 1990
  "MCR-1", "MCR-12",                              // 0 last
]);

selectSort("ano:asc");
assert.equal(app.curUrl(), "/achados?sort=ano&dir=asc");
assert.deepEqual(app.collectAllPages(), [
  "MCR-8",                                        // 1990
  "MCR-3",                                        // 2020
  "MCR-2", "MCR-10",                              // 2021
  "MCR-5", "MCR-7", "MCR-11", "MCR-DUP:1", "MCR-DUP:2", // 2022
  "MCR-4",                                        // 2023
  "MCR-1", "MCR-12",                              // 0 last
]);

// 7. Categoria asc (pt-BR label order) & desc.
// Displayed pt-BR labels:
// - Alínea duplicada (MCR-1, MCR-10)
// - Artigo inexistente (MCR-3)
// - Data impossível (MCR-2, MCR-5, MCR-DUP:1, MCR-DUP:2)
// - Norma revogada (MCR-7, MCR-12)
// - Parágrafo único + § (MCR-8)
// - Publicação < sanção (MCR-4)
// - Revogação genérica (MCR-11)
selectSort("cat:asc");
assert.equal(app.curUrl(), "/achados?sort=cat&dir=asc");
assert.deepEqual(app.collectAllPages(), [
  "MCR-1", "MCR-10",
  "MCR-3",
  "MCR-2", "MCR-5", "MCR-DUP:1", "MCR-DUP:2",
  "MCR-7", "MCR-12",
  "MCR-8",
  "MCR-4",
  "MCR-11",
]);

selectSort("cat:desc");
assert.equal(app.curUrl(), "/achados?sort=cat&dir=desc");
assert.deepEqual(app.collectAllPages(), [
  "MCR-11",
  "MCR-4",
  "MCR-8",
  "MCR-7", "MCR-12",
  "MCR-2", "MCR-5", "MCR-DUP:1", "MCR-DUP:2",
  "MCR-3",
  "MCR-1", "MCR-10",
]);

// 8. Back/Forward history restores prior sort & select value.
app.historyObj.back();
assert.equal(app.curUrl(), "/achados?sort=cat&dir=asc");
assert.equal(app.getEl("audit-sort").value, "cat:asc");
app.historyObj.forward();
assert.equal(app.curUrl(), "/achados?sort=cat&dir=desc");
assert.equal(app.getEl("audit-sort").value, "cat:desc");

// 9. Filter + search + clear preserve sort & dir; selecting Ordem padrão removes only sort & dir.
app.getEl("audit-sev").value = "high";
app.getEl("audit-sev").dispatch("change");
assert.equal(app.curUrl(), "/achados?sev=high&sort=cat&dir=desc");
assert.equal(app.getEl("match-count").textContent, "6 / 12");
assert.deepEqual(app.renderedKeys(), ["MCR-4", "MCR-2", "MCR-5", "MCR-DUP:1", "MCR-DUP:2", "MCR-3"]);

app.getEl("q").value = "LO";
app.getEl("q").dispatch("input");
assert.equal(app.curUrl(), "/achados?sev=high&q=LO&sort=cat&dir=desc");
assert.equal(app.getEl("match-count").textContent, "6 / 12"); // ELO 1/2023 also contains "LO"

// Clear all filters preserves sort & dir.
app.getEl("clear-all").dispatch("click");
assert.equal(app.curUrl(), "/achados?sort=cat&dir=desc");
assert.equal(app.getEl("audit-sort").value, "cat:desc");

// Re-apply sev=high, then reset sort to Ordem padrão -> keeps sev=high, drops sort/dir.
app.getEl("audit-sev").value = "high";
app.getEl("audit-sev").dispatch("change");
selectSort("");
assert.equal(app.curUrl(), "/achados?sev=high");
assert.equal(app.getEl("audit-sort").value, "");
assert.deepEqual(app.renderedKeys(), ["MCR-2", "MCR-3", "MCR-4", "MCR-5", "MCR-DUP:1", "MCR-DUP:2"]);

// 10. DATA.rows was never mutated by any sort.
const dataRowsOrder = Array.from(vm.runInContext("DATA.rows.map(r => r.id === 'MCR-DUP' ? (r.detalhe.includes('primeiro') ? 'MCR-DUP:1' : 'MCR-DUP:2') : r.id)", app.ctx));
assert.deepEqual(dataRowsOrder, initialInputOrder);

// 11. Cold URL/hash load, per-key defaults, invalid/orphan params, overlays, stale cleanup, legacy redirect, independence.
for (const [raw, canonical, expectedVal] of [
  ["/achados?sort=sev", "/achados?sort=sev&dir=desc", "sev:desc"],
  ["/achados?sort=norma", "/achados?sort=norma&dir=asc", "norma:asc"],
  ["/achados?sort=ano", "/achados?sort=ano&dir=desc", "ano:desc"],
  ["/achados?sort=cat", "/achados?sort=cat&dir=asc", "cat:asc"],
  ["/achados?sort=ano&dir=bogus", "/achados?sort=ano&dir=desc", "ano:desc"],
  ["/achados?sort=bogus&dir=asc", "/achados", ""],
  ["/achados?dir=desc", "/achados", ""],
  ["#auditoria?sev=high&sort=norma&dir=desc", "/achados?sev=high&sort=norma&dir=desc", "norma:desc"],
]) {{
  const cold = makeDom(raw);
  assert.equal(cold.curUrl(), canonical, `cold load canonical for ${{raw}}`);
  assert.equal(cold.getEl("audit-sort").value, expectedVal, `cold select value for ${{raw}}`);
}}

// 12. Overlay links carry sort/dir + filters; closing modal or Back preserves sort/dir and page; stale trecho preserves sort/dir.
const ov = makeDom("/achados?sort=ano&dir=asc", 15);
assert.equal(ov.getEl("audit-sort").value, "ano:asc");
const tbodyHtml = ov.getEl("tbody").innerHTML;
assert.match(tbodyHtml, /href="\/achados\?sort=ano&amp;dir=asc&amp;norma=901&amp;achado=MCR-10"/);

// Go to page 2, open overlay with same list state, close modal -> preserves page 2 and sort/dir!
ov.getEl("next-btn").dispatch("click");
assert.equal(ov.getEl("page-info").textContent, "Página 2 / 2");
ov.locationObj.hash = "/achados?sort=ano&dir=asc&norma=901&achado=MCR-10";
assert.equal(ov.getEl("law-modal").open, true);
assert.equal(ov.getEl("page-info").textContent, "Página 2 / 2");
await new Promise(resolve => setTimeout(resolve, 0));
assert.equal(ov.getEl("modal-achados").href, "/achados?lei=901&sort=ano&dir=asc");
ov.getEl("law-modal").close();
assert.equal(ov.curUrl(), "/achados?sort=ano&dir=asc");
assert.equal(ov.getEl("page-info").textContent, "Página 2 / 2");

// Following the modal "Ver achados" CTA from Achados retains active sort/dir and filtered order.
const ovSingle = makeDom("/achados?sort=ano&dir=asc");
ovSingle.locationObj.hash = "/achados?sort=ano&dir=asc&norma=901&achado=MCR-10";
await new Promise(resolve => setTimeout(resolve, 0));
const modalCtaHref = ovSingle.getEl("modal-achados").href;
ovSingle.locationObj.hash = modalCtaHref;
assert.equal(ovSingle.curUrl(), "/achados?lei=901&sort=ano&dir=asc");
assert.equal(ovSingle.getEl("audit-sort").value, "ano:asc");
assert.deepEqual(ovSingle.renderedKeys(), ["MCR-2", "MCR-10"]);

// Opening the same law modal from Catálogo keeps its "Ver achados" CTA at default sort (no sort/dir).
await vm.runInContext("openLawModal(901, {{ fromCatalog: true }})", ov.ctx);
assert.equal(ov.getEl("modal-achados").href, "/achados?lei=901");
ov.getEl("law-modal").close();

// Stale trecho strips only trecho/rev and keeps sort/dir + filters.
const stale = makeDom("/achados?sev=high&sort=norma&dir=desc&trecho=MCR-10:0&rev=deadbeef");
assert.equal(stale.curUrl(), "/achados?sev=high&sort=norma&dir=desc");
assert.equal(stale.getEl("audit-sort").value, "norma:desc");
assert.equal(stale.getEl("audit-route-status").hidden, false);

// 13. Bare /auditoria charts and /catalogo sort remain independent of /achados sort.
ov.locationObj.hash = "/auditoria";
assert.equal(ov.getEl("view-audit").style.display, "");
assert.equal(ov.getEl("view-findings").style.display, "none");
ov.locationObj.hash = "/catalogo?sort=norma&dir=desc";
assert.equal(ov.getEl("law-sort").value, "norma:desc");
assert.equal(vm.runInContext("state.sort + ':' + state.dir", ov.ctx), "ano:asc");
ov.locationObj.hash = "#achados?sort=ano&dir=asc";
assert.equal(ov.getEl("audit-sort").value, "ano:asc");
assert.equal(vm.runInContext("catState.sort + ':' + catState.dir", ov.ctx), "norma:desc");
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(harness)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)

    def test_compact_achados_rows_and_modal_sidebar_details(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not available")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            out_dir.mkdir()
            data_dir = root / "data"
            (data_dir / "txt").mkdir(parents=True)

            text_101 = "Art. 1º Prazo vence em 31 de novembro de 2020.\nArt. 2º Aplica-se a LO 10/2010."
            text_102 = self.LO_870_NOISY_SAMPLE
            sha_101 = hashlib.sha256(text_101.encode("utf-8")).hexdigest()
            sha_102 = hashlib.sha256(text_102.encode("utf-8")).hexdigest()
            span_101 = "31 de novembro de 2020"
            span_102 = "Cr$ 45560,00 (QUATRO MIL, QUINHENTOS E SESSENTA CRUZEIROS)"
            s1 = text_101.index(span_101)
            s2 = text_102.index(span_102)

            catalog = [
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                    "source_id": 101,
                    "tipo_sigla": "LO",
                    "numero": "100",
                    "ano": 2020,
                    "data": "2020-01-10",
                    "ementa": "Norma 101 limpa.",
                    "url_norma": "https://sapl.example.org/norma/101",
                    "url_pdf": "https://sapl.example.org/media/101.pdf",
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2010-05-01;10",
                    "source_id": 102,
                    "tipo_sigla": "LO",
                    "numero": "10",
                    "ano": 2010,
                    "data": "2010-05-01",
                    "ementa": "Norma 102 com OCR ruim.",
                    "url_norma": "https://sapl.example.org/norma/102",
                    "url_pdf": "https://sapl.example.org/media/102.pdf",
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
            (data_dir / "txt" / "101.txt").write_text(text_101, encoding="utf-8")
            (data_dir / "txt" / "102.txt").write_text(text_102, encoding="utf-8")

            achados = [
                {
                    "id": "MCR-00001",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certeza",
                    "urn_origem": catalog[0]["urn"],
                    "norma_origem": "LO 100/2020",
                    "url_origem": "https://sapl.example.org/norma/101",
                    "urn_alvo": catalog[1]["urn"],
                    "norma_alvo": "LO 10/2010",
                    "url_alvo": "https://sapl.example.org/norma/102",
                    "ano_origem": 2020,
                    "topico": "administrativo",
                    "detalhe": "Cita norma revogada em outro texto.",
                    "teorema": "achado_MCR_00001",
                    "url_prova": "https://github.com/example/repo/blob/main/BrLaw/Achados/Mcr.lean#L10",
                    "evidencia": "kernel_verified",
                    "extracao": "verificada_no_kernel",
                    "evidencias": [
                        {
                            "tipo_fonte": "texto_extraido",
                            "source_id": 101,
                            "trecho_exato": span_101,
                            "inicio": s1,
                            "fim": s1 + len(span_101),
                            "sha256": sha_101,
                        },
                        {
                            "tipo_fonte": "texto_extraido",
                            "source_id": 102,
                            "trecho_exato": span_102,
                            "inicio": s2,
                            "fim": s2 + len(span_102),
                            "sha256": sha_102,
                        },
                    ],
                },
                {
                    "id": "MCR-00002",
                    "categoria": "publicacao_anterior_sancao",
                    "grau": "certeza",
                    "urn_origem": catalog[0]["urn"],
                    "norma_origem": "LO 100/2020",
                    "url_origem": "https://sapl.example.org/norma/101",
                    "urn_alvo": catalog[0]["urn"],
                    "norma_alvo": "LO 100/2020",
                    "url_alvo": "https://sapl.example.org/norma/101",
                    "ano_origem": 2020,
                    "topico": "administrativo",
                    "detalhe": "Publicada antes da sanção no catálogo.",
                    "teorema": "achado_MCR_00002",
                    "url_prova": "https://github.com/example/repo/blob/main/BrLaw/Achados/Mcr.lean#L20",
                    "evidencia": "kernel_verified",
                    "extracao": "nao_verificada",
                    "evidencias": [
                        {
                            "tipo_fonte": "catalogo_sapl",
                            "source_id": 101,
                            "trecho_exato": "data=2020-01-10; publicacao=2020-01-05",
                            "sha256": "deadbeef" * 8,
                        },
                    ],
                },
                {
                    "id": "MCR-00003",
                    "categoria": "data_impossivel",
                    "grau": "certeza",
                    "norma_origem": "LO 999/1999",
                    "url_origem": "https://sapl.example.org/norma/999",
                    "norma_alvo": "LO 999/1999",
                    "ano_origem": 1999,
                    "topico": "tributario",
                    "detalhe": "Achado sem norma no catálogo para validar modal fallback.",
                    "teorema": "achado_MCR_00003",
                    "url_prova": "https://github.com/example/repo/blob/main/BrLaw/Achados/Mcr.lean#L30",
                    "evidencia": "kernel_verified",
                    "extracao": "verificada_no_kernel",
                    "evidencias": [
                        {
                            "tipo_fonte": "texto_extraido",
                            "source_id": 999,
                            "trecho_exato": "31 de fevereiro de 1999",
                            "sha256": "cafebabe" * 8,
                        },
                    ],
                },
            ]
            (out_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (out_dir / "resumo.json").write_text(
                json.dumps({"normas_no_catalogo": 2, "normas_com_texto": 2, "total_achados": 3}),
                encoding="utf-8",
            )

            out_html = root / "docs" / "index.html"
            generate_site(out_dir, out_html, data_dir=data_dir)
            site = _load_generated_site(out_html)
            # Achados uses a semantic <table> wrapped in .table-scroll with fixed column sizing
            self.assertIn('<div class="table-scroll" id="findings-results">', site["html"])
            self.assertIn('<table class="findings-table">', site["html"])
            self.assertIn('<th scope="col">ID</th>', site["html"])
            self.assertIn('id="audit-th-norma"', site["html"])
            self.assertIn('id="audit-th-cat"', site["html"])
            self.assertIn('<th scope="col">Descrição</th>', site["html"])
            self.assertIn('<tbody id="tbody"></tbody>', site["html"])
            self.assertRegex(site["styles_css"], r"\.tag\.finding-cat\s*\{[^}]*white-space:\s*nowrap;")
            laws_json = (root / "docs" / "laws.json").read_text(encoding="utf-8")
            txt_2020 = (root / "docs" / "txt" / "2020.json").read_text(encoding="utf-8")
            txt_2010 = (root / "docs" / "txt" / "2010.json").read_text(encoding="utf-8")

            harness = root / "test_compact_and_sidebar.mjs"
            harness.write_text(
                f"""
import assert from "node:assert/strict";
import vm from "node:vm";
import {{ webcrypto }} from "node:crypto";

function makeNode(tagName = "DIV", id = "") {{
  const listeners = new Map();
  const attrs = new Map();
  const classes = new Set();
  const node = {{
    nodeType: 1,
    tagName: tagName.toUpperCase(),
    id,
    type: "",
    href: "",
    target: "",
    rel: "",
    title: "",
    className: "",
    hidden: false,
    open: false,
    disabled: false,
    value: "",
    style: {{}},
    dataset: {{}},
    children: [],
    focusCalls: 0,
    _text: "",
    _html: "",
    get textContent() {{
      if (node.children.length) return node.children.map(c => c.textContent ?? "").join("");
      return node._text;
    }},
    set textContent(v) {{
      node.children = [];
      node._html = "";
      node._text = String(v ?? "");
    }},
    get innerHTML() {{ return node._html; }},
    set innerHTML(v) {{
      node.children = [];
      node._text = "";
      node._html = String(v ?? "");
    }},
    appendChild(child) {{
      if (child && child.nodeType === 11) {{
        for (const c of child.children) node.children.push(c);
        child.children = [];
        return child;
      }}
      node.children.push(child);
      return child;
    }},
    classList: {{
      add(...cs) {{ for (const c of cs) classes.add(c); }},
      remove(...cs) {{ for (const c of cs) classes.delete(c); }},
      toggle(name, force) {{
        if (force) classes.add(name);
        else classes.delete(name);
      }},
      contains(name) {{ return classes.has(name); }},
    }},
    addEventListener(type, fn) {{
      if (!listeners.has(type)) listeners.set(type, []);
      listeners.get(type).push(fn);
    }},
    dispatchEvent(type, ev = {{}}) {{
      for (const fn of listeners.get(type) || []) fn({{ currentTarget: node, ...ev }});
    }},
    contains() {{ return true; }},
    querySelectorAll() {{ return []; }},
    setAttribute(k, v) {{ attrs.set(k, String(v)); }},
    getAttribute(k) {{ return attrs.has(k) ? attrs.get(k) : null; }},
    removeAttribute(k) {{ attrs.delete(k); }},
    getBoundingClientRect() {{ return {{ width: 600 }}; }},
    blur() {{}},
    focus() {{ node.focusCalls++; doc.activeElement = node; }},
    scrollIntoView() {{}},
    showModal() {{ node.open = true; }},
    close() {{
      if (!node.open) return;
      node.open = false;
      node.dispatchEvent("close");
    }},
  }};
  return node;
}}

const elements = new Map();
function getEl(id) {{
  if (!elements.has(id)) elements.set(id, makeNode("DIV", id));
  return elements.get(id);
}}
getEl("site-assets").textContent = {json.dumps(site["asset_urls_raw"])};

const locationObj = {{ hash: "#achados" }};
const doc = {{
  activeElement: null,
  documentElement: {{ dataset: {{}} }},
  getElementById: getEl,
  createTextNode(text) {{ return {{ nodeType: 3, textContent: String(text ?? "") }}; }},
  createElement(tag) {{ return makeNode(tag); }},
  createDocumentFragment() {{
    return {{ nodeType: 11, children: [], appendChild(c) {{ this.children.push(c); return c; }} }};
  }},
  addEventListener() {{}},
}};

const winListeners = new Map();
const sandbox = {{
  console,
  URLSearchParams,
  TextEncoder,
  crypto: webcrypto,
  setTimeout,
  clearTimeout,
  location: locationObj,
  history: {{
    replaceState(_s, _t, url) {{ setLoc(url); }},
    pushState(_s, _t, url) {{ setLoc(url); }},
  }},
  document: doc,
  window: {{
    matchMedia() {{ return {{ matches: true }}; }},
    addEventListener(type, fn) {{
      if (!winListeners.has(type)) winListeners.set(type, []);
      winListeners.get(type).push(fn);
    }},
  }},
  fetch: async (url) => {{
    if (url === {json.dumps(site["asset_urls"]["laws"].removeprefix("."))}) {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(laws_json)}) }};
    }}
    if (url === {json.dumps(site["asset_urls"]["txt"]["2020"].removeprefix("."))}) {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(txt_2020)}) }};
    }}
    if (url === {json.dumps(site["asset_urls"]["txt"]["2010"].removeprefix("."))}) {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(txt_2010)}) }};
    }}
    return {{ ok: false, status: 404, json: async () => ({{}}) }};
  }},
}};

function setLoc(url) {{
  const s = String(url || "/");
  const hIdx = s.indexOf("#");
  const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
  locationObj.hash = hIdx === -1 ? "" : s.slice(hIdx);
  const qIdx = beforeHash.indexOf("?");
  locationObj.pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
  locationObj.search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
}}
function curUrl() {{
  return (locationObj.pathname || "/") + (locationObj.search || "") + (locationObj.hash || "");
}}
setLoc("/achados");

const ctx = vm.createContext(sandbox);
vm.runInContext({json.dumps(site["data_js"])}, ctx);
vm.runInContext({json.dumps(site["app_js"])}, ctx);

const REMOVED = [
  "O kernel do Lean aceitou a proposição sobre os valores codificados. Isso não confirma que esses valores correspondam ao texto ou aos metadados da fonte.",
  "Proposição codificada verificada pelo Lean",
  "Extração verificada no kernel",
];

// 1. Semantic table rows: 2 cataloged <a> rows + 1 finding-only <button> row with distinct accessible names; none of the 3 removed strings
const tbodyHtml = getEl("tbody").innerHTML;
for (const s of REMOVED) assert.equal(tbodyHtml.includes(s), false, `tbody must not contain ${{s}}`);
assert.match(tbodyHtml, /<tr class="finding-row"[^>]*data-open-id="101" data-finding-id="MCR-00001"[\s\S]*?<a class="finding-row-link finding-norm num"[^>]*data-open-id="101" data-finding-id="MCR-00001"[^>]*aria-label="LO 100\/2020 \(MCR-00001\)"/);
assert.match(tbodyHtml, /<tr class="finding-row"[^>]*data-open-id="101" data-finding-id="MCR-00002"[\s\S]*?<a class="finding-row-link finding-norm num"[^>]*data-open-id="101" data-finding-id="MCR-00002"[^>]*aria-label="LO 100\/2020 \(MCR-00002\)"/);
assert.match(tbodyHtml, /<tr class="finding-row"[^>]*data-finding-only="MCR-00003" data-row-index="2"[\s\S]*?<button type="button" class="finding-row-link finding-norm num" data-finding-only="MCR-00003" data-row-index="2"[^>]*aria-label="LO 999\/1999 \(MCR-00003\)"/);
assert.doesNotMatch(tbodyHtml, /<tr class="finding-detail-row"/);

// 2. Modified click on cataloged row does not intercept; plain click opens modal via SPA pushState and focus returns on close
const catalogRow = makeNode("A");
catalogRow.className = "finding-row-link";
catalogRow.dataset.openId = "101";
catalogRow.dataset.findingId = "MCR-00001";
catalogRow.setAttribute("href", "/achados?norma=101&achado=MCR-00001");
catalogRow.closest = sel => (sel.includes("a[data-open-id]") ? catalogRow : null);

let modPrevented = false;
getEl("tbody").dispatchEvent("click", {{
  button: 0, ctrlKey: true, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: catalogRow, preventDefault() {{ modPrevented = true; }},
}});
assert.equal(modPrevented, false);
assert.equal(getEl("law-modal").open, false);

let clickPrevented = false;
doc.activeElement = catalogRow;
getEl("tbody").dispatchEvent("click", {{
  button: 0, ctrlKey: false, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: catalogRow, preventDefault() {{ clickPrevented = true; }},
}});
assert.equal(clickPrevented, true);
await new Promise(r => setTimeout(r, 25));
assert.equal(curUrl(), "/achados?norma=101&achado=MCR-00001");
assert.equal(getEl("law-modal").open, true);
assert.equal(getEl("modal-sidebar").hidden, false);
assert.equal(getEl("modal-layout").classList.contains("has-sidebar"), true);

// Sidebar groups MCR-00001 and MCR-00002 cleanly, includes per-finding OCR warning ONLY for other law 102, and none of the 3 removed strings
const sidebarText = getEl("modal-jump-list").textContent;
for (const s of REMOVED) assert.equal(sidebarText.includes(s), false, `sidebar must not contain ${{s}}`);
assert.equal(getEl("modal-jump-list").children.length, 2);
assert.match(sidebarText, /Cita norma revogada em outro texto/);
assert.match(sidebarText, /Publicada antes da sanção no catálogo/);
assert.match(sidebarText, /achado_MCR_00001/);
assert.match(sidebarText, /Baixa qualidade do texto \\(\\d+\\/100\\)/);
assert.doesNotMatch(getEl("modal-quality").innerHTML, /Conferir no PDF oficial|Abrir registro no SAPL/);

// 2b. Activating "Ver trecho na outra norma" routes through its revisioned href so URL stays in sync and Back returns to law 101
function findNodes(root, pred, out = []) {{
  if (pred(root)) out.push(root);
  for (const c of root.children || []) findNodes(c, pred, out);
  return out;
}}
const crossLinks = findNodes(
  getEl("modal-jump-list"),
  n => n.tagName === "A" && n.getAttribute("data-open-id") === "102" && n.getAttribute("data-evidence-key") === "MCR-00001:1"
);
assert.equal(crossLinks.length, 1);
const crossLink = crossLinks[0];
const crossHref = crossLink.getAttribute("href") || "";
assert.match(crossHref, /^\\/achados\\?trecho=MCR-00001(?:%3A|:)1&rev=[0-9a-f]+$/);
crossLink.closest = sel => (sel.includes("a[data-open-id]") ? crossLink : null);
const prevUrl = curUrl();
assert.equal(prevUrl, "/achados?norma=101&achado=MCR-00001");
let crossPrevented = false;
getEl("modal-sidebar").dispatchEvent("click", {{
  button: 0, ctrlKey: false, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: crossLink, preventDefault() {{ crossPrevented = true; }},
}});
assert.equal(crossPrevented, true, "cross-law excerpt link must use SPA path navigation");
await new Promise(r => setTimeout(r, 25));
assert.equal(getEl("law-modal").open, true);
assert.equal(curUrl(), crossHref);
assert.equal(getEl("modal-body").textContent, {json.dumps(text_102)});
// Browser Back returns to law 101
setLoc(prevUrl);
for (const fn of winListeners.get("popstate") || []) fn();
await new Promise(r => setTimeout(r, 25));
assert.equal(getEl("law-modal").open, true);
assert.equal(curUrl(), "/achados?norma=101&achado=MCR-00001");
assert.equal(getEl("modal-body").textContent, {json.dumps(text_101)});

getEl("law-modal").close();
assert.equal(getEl("law-modal").open, false);
assert.equal(catalogRow.focusCalls, 1);

// 3. Space key on focused cataloged row link activates modal and prevents default scroll
let spacePrevented = false;
catalogRow.closest = sel => (sel.includes("a.finding-row-link[data-open-id]") ? catalogRow : null);
getEl("tbody").dispatchEvent("keydown", {{
  key: " ", target: catalogRow, preventDefault() {{ spacePrevented = true; }},
}});
assert.equal(spacePrevented, true);
assert.equal(curUrl(), "/achados?norma=101&achado=MCR-00001");
await new Promise(r => setTimeout(r, 25));
assert.equal(getEl("law-modal").open, true);
getEl("law-modal").close();

// 4. Finding-only fallback button opens modal with finding details, excerpt, and hash (without needing a catalog law ID)
const fallbackBtn = makeNode("BUTTON");
fallbackBtn.className = "finding-row-link";
fallbackBtn.dataset.findingOnly = "MCR-00003";
fallbackBtn.dataset.rowIndex = "2";
fallbackBtn.closest = sel => (sel.includes("button[data-finding-only]") ? fallbackBtn : null);
doc.activeElement = fallbackBtn;
getEl("tbody").dispatchEvent("click", {{
  button: 0, ctrlKey: false, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: fallbackBtn, preventDefault() {{}},
}});
assert.equal(getEl("law-modal").open, true);
assert.equal(getEl("modal-title").textContent, "MCR-00003 · LO 999/1999");
assert.equal(getEl("modal-sidebar").hidden, false);
assert.equal(getEl("modal-quality").hidden, true);
assert.equal(getEl("modal-findings").hidden, false);
assert.match(getEl("modal-jump-list").textContent, /Achado sem norma no catálogo/);
assert.match(getEl("modal-jump-list").textContent, /31 de fevereiro de 1999/);
assert.match(getEl("modal-jump-list").textContent, /cafebabe/);
for (const s of REMOVED) assert.equal(getEl("modal-jump-list").textContent.includes(s), false);
getEl("law-modal").close();
assert.equal(fallbackBtn.focusCalls, 1);

// 5. Same-law rows expose distinct accessible names and each opens its own finding without toggling the detail row
const sameLawControls = [...tbodyHtml.matchAll(/<a class="finding-row-link finding-norm num" href="([^"]+)" data-open-id="(\d+)" data-finding-id="([^"]+)"[^>]*aria-label="([^"]+)"/g)];
assert.equal(sameLawControls.length, 2);
const byAccName = Object.fromEntries(sameLawControls.map(m => [m[4], {{ href: m[1].replace(/&amp;/g, "&"), openId: m[2], findingId: m[3] }}]));
assert.ok(byAccName["LO 100/2020 (MCR-00001)"]);
assert.ok(byAccName["LO 100/2020 (MCR-00002)"]);
for (const [accName, expectedId] of [
  ["LO 100/2020 (MCR-00001)", "MCR-00001"],
  ["LO 100/2020 (MCR-00002)", "MCR-00002"],
]) {{
  const meta = byAccName[accName];
  const linkNode = makeNode("A");
  linkNode.className = "finding-row-link finding-norm num";
  linkNode.dataset.openId = meta.openId;
  linkNode.dataset.findingId = meta.findingId;
  linkNode.setAttribute("href", meta.href);
  linkNode.closest = sel => (sel.includes("a[data-open-id]") ? linkNode : null);
  getEl("tbody").dispatchEvent("click", {{
    button: 0, ctrlKey: false, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
    target: linkNode, preventDefault() {{}},
  }});
  assert.doesNotMatch(getEl("tbody").innerHTML, /<tr class="finding-detail-row"/, "activating LO link must not toggle detail row");
  locationObj.hash = meta.href;
  for (const fn of winListeners.get("hashchange") || []) fn();
  await new Promise(r => setTimeout(r, 25));
  assert.equal(getEl("law-modal").open, true);
  const activeGroups = getEl("modal-jump-list").children.filter(g => String(g.className || "").split(/\s+/).includes("is-active-finding"));
  assert.equal(activeGroups.length, 1);
  assert.equal(activeGroups[0].getAttribute("data-finding-id"), expectedId);
  getEl("law-modal").close();
}}

// 6. Keyboard-operable disclosure button and non-interactive row click toggle sibling <tr class="finding-detail-row"><td colspan="4"> without changing hash or modal
const hashBeforeDisclosure = locationObj.hash;
const toggleBtn = makeNode("BUTTON");
toggleBtn.className = "finding-detail-toggle";
toggleBtn.dataset.toggleDetail = "MCR-00001:0";
toggleBtn.closest = sel => (sel.includes("button[data-toggle-detail]") ? toggleBtn : null);
let togglePrevented = false;
getEl("tbody").dispatchEvent("click", {{
  button: 0, ctrlKey: false, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: toggleBtn, preventDefault() {{ togglePrevented = true; }},
}});
assert.equal(togglePrevented, true);
assert.equal(locationObj.hash, hashBeforeDisclosure, "disclosure must leave hash unchanged");
assert.equal(getEl("law-modal").open, false, "disclosure must leave modal closed");
assert.match(getEl("tbody").innerHTML, /data-toggle-detail="MCR-00001:0" aria-expanded="true" aria-controls="finding-detail-0"/);
assert.match(getEl("tbody").innerHTML, /<tr class="finding-detail-row" id="finding-detail-0" data-detail-for="MCR-00001:0"><td colspan="4">/);
// Clicking disclosure again collapses it
getEl("tbody").dispatchEvent("click", {{
  button: 0, ctrlKey: false, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: toggleBtn, preventDefault() {{}},
}});
assert.equal(locationObj.hash, hashBeforeDisclosure);
assert.equal(getEl("law-modal").open, false);
assert.doesNotMatch(getEl("tbody").innerHTML, /<tr class="finding-detail-row"/);

// Clicking a non-interactive cell on <tr class="finding-row"> toggles detail row without opening modal
const catTr = makeNode("TR");
catTr.className = "finding-row";
catTr.dataset.rowKey = "MCR-00002:1";
const idCell = makeNode("TD");
idCell.closest = sel => (sel === "tr.finding-row" ? catTr : null);
getEl("tbody").dispatchEvent("click", {{
  button: 0, ctrlKey: false, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: idCell, preventDefault() {{}},
}});
assert.equal(locationObj.hash, hashBeforeDisclosure);
assert.equal(getEl("law-modal").open, false);
assert.match(getEl("tbody").innerHTML, /<tr class="finding-detail-row" id="finding-detail-1" data-detail-for="MCR-00002:1"><td colspan="4">/);
// Activating the LO link while a row is expanded opens modal without toggling the detail row
getEl("tbody").dispatchEvent("click", {{
  button: 0, ctrlKey: false, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: catalogRow, preventDefault() {{}},
}});
assert.match(getEl("tbody").innerHTML, /<tr class="finding-detail-row" id="finding-detail-1" data-detail-for="MCR-00002:1"><td colspan="4">/);
assert.doesNotMatch(getEl("tbody").innerHTML, /data-detail-for="MCR-00001:0"/);
getEl("tbody").dispatchEvent("click", {{
  button: 0, ctrlKey: false, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: idCell, preventDefault() {{}},
}});
assert.doesNotMatch(getEl("tbody").innerHTML, /<tr class="finding-detail-row"/);

// 7. Sortable column header buttons toggle sort order and update aria-sort
assert.equal(getEl("audit-th-norma").getAttribute("aria-sort"), "none");
getEl("audit-sort-norma").dispatchEvent("click", {{}});
for (const fn of winListeners.get("hashchange") || []) fn();
assert.equal(getEl("audit-th-norma").getAttribute("aria-sort"), "ascending");
assert.equal(getEl("audit-th-cat").getAttribute("aria-sort"), "none");
getEl("audit-sort-norma").dispatchEvent("click", {{}});
for (const fn of winListeners.get("hashchange") || []) fn();
assert.equal(getEl("audit-th-norma").getAttribute("aria-sort"), "descending");
getEl("audit-sort-cat").dispatchEvent("click", {{}});
for (const fn of winListeners.get("hashchange") || []) fn();
assert.equal(getEl("audit-th-cat").getAttribute("aria-sort"), "ascending");
assert.equal(getEl("audit-th-norma").getAttribute("aria-sort"), "none");
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(harness)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)


class TestCrossRefAndQuorumKernelWitnesses(unittest.TestCase):
    """Focused tests for issue #57 source-bound kernel witnesses and fail-closed guards."""

    def test_parse_norma_self_revogada_and_closing_clause(self) -> None:
        text = (
            "LEI COMPLEMENTAR Nº 10/2010\n"
            "(Revogada pela Lei Complementar nº 20/2015)\n"
            "Art. 1º Primeira regra.\n"
            "Art. 2º Segunda regra.\n"
            "Art. 3º Esta lei entra em vigor na data de sua publicação.\n"
        )
        parsed = parse_norma_text(text)
        self.assertTrue(parsed.self_revogada)
        self.assertIsNotNone(parsed.self_revogada_span)
        assert parsed.self_revogada_span is not None
        self.assertIn("Revogada pela Lei Complementar nº 20/2015", parsed.self_revogada_span.trecho_exato)
        self.assertEqual(parsed.self_revogada_ref, ("LC", "20", 2015))
        self.assertIsNotNone(parsed.closing_clause_span)
        assert parsed.closing_clause_span is not None
        self.assertIn("entra em vigor", parsed.closing_clause_span.trecho_exato)

    def test_resolve_catalog_evidence_normalizes_defaults_and_checks_pointer(self) -> None:
        meta = _make_meta(701, "LC", "10", "2010-05-10", data_publicacao="2010-05-11")
        evs = catalog_record_evidence(meta, "cat_alvo")
        by_papel = {ev.papel: ev for ev in evs}
        # Raw catalog entry omitting `materia_id` must normalize to the same canonical record
        raw_entry = {
            "urn": meta.urn,
            "source_id": meta.source_id,
            "tipo_id": meta.tipo_id,
            "tipo_sigla": meta.tipo_sigla,
            "tipo_descricao": meta.tipo_descricao,
            "numero": meta.numero,
            "ano": meta.ano,
            "data": meta.data,
            "data_publicacao": meta.data_publicacao,
            "ementa": meta.ementa,
            "url_norma": meta.url_norma,
            "url_pdf": meta.url_pdf,
        }
        with tempfile.TemporaryDirectory() as tmp:
            cat_path = Path(tmp) / "catalog.json"
            cat_path.write_text(json.dumps([raw_entry]), encoding="utf-8")
            res_ok, detail_ok = resolve_catalog_evidence(cat_path, asdict(by_papel["cat_alvo_data"]))
            self.assertTrue(res_ok, detail_ok)
            self.assertEqual(detail_ok, "2010-05-10")

            # Tampered pointer must fail closed even if slice/hash remain valid
            bad_ptr = asdict(by_papel["cat_alvo_data"])
            bad_ptr["ponteiro_json"] = "/ano"
            with self.assertRaises(ValueError):
                resolve_catalog_evidence(cat_path, bad_ptr)

    def test_path_routing_entrypoints_subpath_popstate_and_legacy_hash_migration(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node is required to execute dashboard path routing tests")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            data_dir = root / "data"
            docs_dir = root / "docs"
            res_dir.mkdir(parents=True, exist_ok=True)
            (data_dir / "txt").mkdir(parents=True, exist_ok=True)
            docs_dir.mkdir(parents=True, exist_ok=True)

            (data_dir / "catalog.json").write_text(
                json.dumps(
                    [
                        {
                            "source_id": 101,
                            "tipo_sigla": "LO",
                            "numero": "10",
                            "ano": 2020,
                            "data": "2020-05-01",
                            "ementa": "Norma de exemplo.",
                            "url_norma": "https://sapl.example/norma/101",
                        }
                    ]
                ),
                encoding="utf-8",
            )
            (data_dir / "txt" / "101.txt").write_text("Art. 1º Texto da norma 101.\n", encoding="utf-8")
            (res_dir / "achados.json").write_text(
                json.dumps(
                    [
                        {
                            "id": "MCR-00001",
                            "categoria": "data_impossivel",
                            "grau": "certeza",
                            "norma_origem": "LO 10/2020",
                            "norma_origem_id": 101,
                            "detalhe": "Data 31/11/2020 não existe.",
                            "teorema_lean": "achado_MCR_00001",
                            "evidencias": [],
                        }
                    ]
                ),
                encoding="utf-8",
            )
            (res_dir / "resumo.json").write_text(
                json.dumps({"total_normas": 1, "total_achados": 1, "por_categoria": {"data_impossivel": 1}}),
                encoding="utf-8",
            )
            (res_dir / "metadata.json").write_text(
                json.dumps({"corpus_total_normas": 1, "corpus_com_texto": 1}),
                encoding="utf-8",
            )

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=data_dir)

            root_html = out_html.read_text(encoding="utf-8")
            self.assertIn('href="./favicon.svg"', root_html)
            self.assertIn('href="./assets/styles.css?v=', root_html)
            self.assertIn('src="./assets/data.js?v=', root_html)
            self.assertIn('src="./assets/app.js?v=', root_html)
            self.assertIn('href="./auditoria"', root_html)
            self.assertIn('href="./achados"', root_html)
            self.assertIn('href="./catalogo"', root_html)
            self.assertNotIn("<script>", root_html)

            for route in ("inicio", "auditoria", "achados", "catalogo"):
                route_html_path = docs_dir / route / "index.html"
                self.assertTrue(route_html_path.exists(), f"missing entrypoint {route_html_path}")
                route_html = route_html_path.read_text(encoding="utf-8")
                self.assertIn('href="../favicon.svg"', route_html)
                self.assertIn('href="../assets/styles.css?v=', route_html)
                self.assertIn('src="../assets/data.js?v=', route_html)
                self.assertIn('src="../assets/app.js?v=', route_html)
                self.assertIn('href="../"', route_html)
                self.assertIn('href="../auditoria"', route_html)
                self.assertIn('href="../achados"', route_html)
                self.assertIn('href="../catalogo"', route_html)
                self.assertNotIn("<script>", route_html)

            fallback_404_path = docs_dir / "404.html"
            self.assertTrue(fallback_404_path.exists(), f"missing fallback {fallback_404_path}")
            fallback_404_html = fallback_404_path.read_text(encoding="utf-8")
            self.assertNotIn("<script src=", fallback_404_html)
            self.assertNotIn("<link ", fallback_404_html)
            fallback_script_match = re.search(
                r"<script>([\s\S]*?)</script>",
                fallback_404_html,
            )
            self.assertIsNotNone(fallback_script_match)
            assert fallback_script_match is not None
            fallback_404_script = fallback_script_match.group(1)

            data_js = (docs_dir / "assets" / "data.js").read_text(encoding="utf-8")
            app_js = (docs_dir / "assets" / "app.js").read_text(encoding="utf-8")
            laws_json = (docs_dir / "laws.json").read_text(encoding="utf-8")
            assets_match = re.search(
                r'<script id="site-assets" type="application/json">([\s\S]*?)</script>',
                root_html,
            )
            self.assertIsNotNone(assets_match)
            assert assets_match is not None
            site_assets_json = assets_match.group(1)
            laws_rel_url = json.loads(site_assets_json)["laws"]

            harness = root / "test_path_routing.mjs"
            harness.write_text(
                rf"""
import assert from "node:assert/strict";
import vm from "node:vm";

const dataJs = {json.dumps(data_js)};
const appJs = {json.dumps(app_js)};
const fallback404Script = {json.dumps(fallback_404_script)};
const lawsJson = {json.dumps(laws_json)};
const siteAssetsJson = {json.dumps(site_assets_json)};
const lawsRelUrl = {json.dumps(laws_rel_url)};

function makeApp({{ initialUrl = "/", scriptSrc = null }} = {{}}) {{
  const elements = new Map();
  const winListeners = new Map();
  const docListeners = new Map();
  const fetchedUrls = [];

  function splitUrl(u) {{
    const s = String(u || "/");
    if (s.startsWith("#")) return {{ pathname: "/", search: "", hash: s }};
    const hIdx = s.indexOf("#");
    const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
    const hash = hIdx === -1 ? "" : s.slice(hIdx);
    const qIdx = beforeHash.indexOf("?");
    const pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
    const search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
    return {{ pathname, search, hash }};
  }}

  let stack = [splitUrl(initialUrl)];
  let idx = 0;

  function curUrl() {{
    const e = stack[idx] || {{ pathname: "/", search: "", hash: "" }};
    return (e.pathname || "/") + (e.search || "") + (e.hash || "");
  }}
  function fireWin(type) {{
    for (const fn of winListeners.get(type) || []) fn({{ type }});
  }}
  function fireDoc(type, ev) {{
    for (const fn of docListeners.get(type) || []) fn(ev);
  }}

  const locationObj = {{
    origin: "https://example.github.io",
    get pathname() {{ return (stack[idx] || {{}}).pathname || "/"; }},
    get search() {{ return (stack[idx] || {{}}).search || ""; }},
    get hash() {{ return (stack[idx] || {{}}).hash || ""; }},
  }};

  const historyObj = {{
    pushState(_s, _t, url) {{
      stack = stack.slice(0, idx + 1);
      stack.push(splitUrl(url));
      idx = stack.length - 1;
    }},
    replaceState(_s, _t, url) {{
      stack[idx] = splitUrl(url);
    }},
    back() {{
      if (idx > 0) {{
        idx--;
        fireWin("popstate");
      }}
    }},
    forward() {{
      if (idx < stack.length - 1) {{
        idx++;
        fireWin("popstate");
      }}
    }},
  }};

  function makeEl(id, tagName = "DIV") {{
    const attrs = new Map();
    const classes = new Set();
    const listeners = new Map();
    let _html = "";
    const el = {{
      id,
      tagName,
      hidden: false,
      disabled: false,
      open: false,
      value: "",
      textContent: "",
      style: {{ display: "" }},
      dataset: {{}},
      classList: {{
        add(c) {{ classes.add(c); }},
        remove(c) {{ classes.delete(c); }},
        toggle(c, f) {{
          if (f === undefined) {{ if (classes.has(c)) classes.delete(c); else classes.add(c); }}
          else if (f) classes.add(c);
          else classes.delete(c);
        }},
        contains(c) {{ return classes.has(c); }},
      }},
      get innerHTML() {{ return _html; }},
      set innerHTML(v) {{ _html = String(v); }},
      get href() {{ return attrs.get("href") || ""; }},
      set href(v) {{ attrs.set("href", String(v)); }},
      setAttribute(k, v) {{ attrs.set(k, String(v)); }},
      getAttribute(k) {{ return attrs.has(k) ? attrs.get(k) : null; }},
      removeAttribute(k) {{ attrs.delete(k); }},
      addEventListener(type, fn) {{
        if (!listeners.has(type)) listeners.set(type, []);
        listeners.get(type).push(fn);
      }},
      dispatch(type, extra = {{}}) {{
        for (const fn of listeners.get(type) || []) fn({{ target: el, currentTarget: el, preventDefault() {{}}, ...extra }});
      }},
      closest(sel) {{
        if (sel === "a[href]" && el.tagName === "A" && attrs.has("href")) return el;
        return null;
      }},
      querySelector() {{ return null; }},
      querySelectorAll() {{ return []; }},
      appendChild() {{}},
      focus() {{}},
      scrollIntoView() {{}},
      showModal() {{ el.open = true; }},
      close() {{ el.open = false; }},
      getBoundingClientRect() {{ return {{ width: 600, height: 240 }}; }},
    }};
    return el;
  }}

  function getEl(id) {{
    if (!elements.has(id)) {{
      const tag = id.startsWith("tab-") || id === "brand-home-link" ? "A" : "DIV";
      elements.set(id, makeEl(id, tag));
    }}
    return elements.get(id);
  }}
  getEl("site-assets").textContent = siteAssetsJson;

  const doc = {{
    currentScript: scriptSrc ? {{ src: scriptSrc }} : null,
    documentElement: {{ setAttribute() {{}}, removeAttribute() {{}}, getAttribute() {{ return null; }} }},
    body: makeEl("body"),
    getElementById: getEl,
    querySelector() {{ return null; }},
    querySelectorAll() {{ return []; }},
    createElement(tag) {{ return makeEl("", tag.toUpperCase()); }},
    addEventListener(type, fn) {{
      if (!docListeners.has(type)) docListeners.set(type, []);
      docListeners.get(type).push(fn);
    }},
  }};

  const sandbox = {{
    console,
    URL,
    URLSearchParams,
    setTimeout,
    clearTimeout,
    document: doc,
    location: locationObj,
    history: historyObj,
    localStorage: {{ getItem() {{ return null; }}, setItem() {{}}, removeItem() {{}} }},
    window: {{
      matchMedia() {{ return {{ matches: true }}; }},
      addEventListener(type, fn) {{
        if (!winListeners.has(type)) winListeners.set(type, []);
        winListeners.get(type).push(fn);
      }},
    }},
    fetch: async (url) => {{
      fetchedUrls.push(String(url));
      if (String(url).endsWith(lawsRelUrl.replace(/^\.\//, "/"))) {{
        return {{ ok: true, json: async () => JSON.parse(lawsJson) }};
      }}
      return {{ ok: false, status: 404, json: async () => ({{}}) }};
    }},
  }};

  const ctx = vm.createContext(sandbox);
  vm.runInContext(dataJs, ctx);
  vm.runInContext(appJs, ctx);
  return {{ ctx, getEl, curUrl, historyObj, fireDoc, fetchedUrls, makeEl }};
}}

// 1. Subpath BASE_PATH detected from document.currentScript.src + asset fetch resolution.
const sub = makeApp({{
  initialUrl: "/mcr-law-lean/catalogo?sort=norma&dir=desc",
  scriptSrc: "https://example.github.io/mcr-law-lean/assets/app.js?v=deadbeef",
}});
assert.equal(vm.runInContext("BASE_PATH", sub.ctx), "/mcr-law-lean/");
assert.equal(sub.curUrl(), "/mcr-law-lean/catalogo?sort=norma&dir=desc");
assert.equal(sub.getEl("tab-home").getAttribute("href"), "/mcr-law-lean/");
assert.equal(sub.getEl("tab-audit").getAttribute("href"), "/mcr-law-lean/auditoria");
assert.equal(sub.getEl("tab-findings").getAttribute("href"), "/mcr-law-lean/achados");
assert.equal(sub.getEl("tab-catalog").getAttribute("href"), "/mcr-law-lean/catalogo");
await new Promise(r => setTimeout(r, 20));
assert.equal(sub.fetchedUrls[0], "/mcr-law-lean/" + lawsRelUrl.replace(/^\.\//, ""));

// 2. Subpath BASE_PATH detected from location.pathname fallback when currentScript is absent.
const fallback = makeApp({{ initialUrl: "/mcr-law-lean/achados/" }});
assert.equal(vm.runInContext("BASE_PATH", fallback.ctx), "/mcr-law-lean/");
assert.equal(fallback.curUrl(), "/mcr-law-lean/achados");

// 3. Delegated SPA click interception: plain click prevents default & pushes state; modified/middle click passes through.
const nav = makeApp({{ initialUrl: "/" }});
assert.equal(nav.curUrl(), "/");

let plainPrevented = false;
nav.fireDoc("click", {{
  button: 0, ctrlKey: false, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: nav.getEl("tab-findings"),
  preventDefault() {{ plainPrevented = true; }},
}});
assert.equal(plainPrevented, true);
assert.equal(nav.curUrl(), "/achados");
assert.equal(nav.getEl("view-findings").style.display, "");

let ctrlPrevented = false;
nav.fireDoc("click", {{
  button: 0, ctrlKey: true, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: nav.getEl("tab-audit"),
  preventDefault() {{ ctrlPrevented = true; }},
}});
assert.equal(ctrlPrevented, false);
assert.equal(nav.curUrl(), "/achados");

let middlePrevented = false;
nav.fireDoc("click", {{
  button: 1, ctrlKey: false, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: nav.getEl("tab-audit"),
  preventDefault() {{ middlePrevented = true; }},
}});
assert.equal(middlePrevented, false);
assert.equal(nav.curUrl(), "/achados");

// 4. popstate back/forward restores views and query params cleanly.
nav.fireDoc("click", {{
  button: 0, ctrlKey: false, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: nav.getEl("tab-audit"),
  preventDefault() {{}},
}});
assert.equal(nav.curUrl(), "/auditoria");
assert.equal(nav.getEl("view-audit").style.display, "");

nav.historyObj.back();
assert.equal(nav.curUrl(), "/achados");
assert.equal(nav.getEl("view-findings").style.display, "");

nav.historyObj.back();
assert.equal(nav.curUrl(), "/");
assert.equal(nav.getEl("view-home").style.display, "");

nav.historyObj.forward();
assert.equal(nav.curUrl(), "/achados");

// 5. Legacy hash URLs migrate via replaceState to clean paths without #.
for (const [legacy, expected] of [
  ["/#achados?sev=high", "/achados?sev=high"],
  ["/#auditoria", "/auditoria"],
  ["/#catalogo?sort=data&dir=desc", "/catalogo?sort=data&dir=desc"],
  ["/#inicio", "/"],
  ["/#auditoria?sev=high", "/achados?sev=high"],
]) {{
  const migrated = makeApp({{ initialUrl: legacy }});
  assert.equal(migrated.curUrl(), expected, `legacy ${{legacy}} should migrate to ${{expected}}`);
}}

// 6. Tracked Audit path URLs stay on Audit and preserve query params; legacy #auditoria?... under subpath still redirects to Findings.
const trackedAuditSub = makeApp({{
  initialUrl: "/mcr-law-lean/auditoria/?utm_source=email",
  scriptSrc: "https://example.github.io/mcr-law-lean/assets/app.js?v=deadbeef",
}});
assert.equal(trackedAuditSub.curUrl(), "/mcr-law-lean/auditoria?utm_source=email");
assert.equal(trackedAuditSub.getEl("view-audit").style.display, "");
assert.equal(trackedAuditSub.getEl("view-findings").style.display, "none");

const trackedAuditRoot = makeApp({{ initialUrl: "/auditoria?utm_source=email" }});
assert.equal(trackedAuditRoot.curUrl(), "/auditoria?utm_source=email");
assert.equal(trackedAuditRoot.getEl("view-audit").style.display, "");
assert.equal(trackedAuditRoot.getEl("view-findings").style.display, "none");

const legacyAuditSub = makeApp({{
  initialUrl: "/mcr-law-lean/#auditoria?sev=high",
  scriptSrc: "https://example.github.io/mcr-law-lean/assets/app.js?v=deadbeef",
}});
assert.equal(legacyAuditSub.curUrl(), "/mcr-law-lean/achados?sev=high");
assert.equal(legacyAuditSub.getEl("view-findings").style.display, "");
assert.equal(legacyAuditSub.getEl("view-audit").style.display, "none");

// 7. GitHub Pages 404.html fallback redirects unmatched paths to the project prefix or root without relative asset loads.
for (const [hostname, pathname, expectedTarget] of [
  ["caarlos0.github.io", "/mcr-law-lean/achados/12952", "/mcr-law-lean/"],
  ["caarlos0.github.io", "/mcr-law-lean/unmatched/deep/path", "/mcr-law-lean/"],
  ["mcr-law.example.com", "/achados/12952", "/"],
  ["mcr-law.example.com", "/unmatched/deep/path", "/"],
  ["caarlos0.github.io", "/mcr-law-lean/", null],
]) {{
  let replaced = null;
  const ctx404 = vm.createContext({{
    location: {{
      hostname,
      pathname,
      replace(target) {{ replaced = target; }},
    }},
  }});
  vm.runInContext(fallback404Script, ctx404);
  assert.equal(replaced, expectedTarget, `404 fallback for ${{hostname}}${{pathname}}`);
}}
""",
                encoding="utf-8",
            )
            proc = subprocess.run([node, str(harness)], capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 0, f"stderr:\n{proc.stderr}\nstdout:\n{proc.stdout}")

    def test_resolve_quorum_config_evidence(self) -> None:
        cfg = {"membros": 13, "regras_por_tipo": {"LC": "maioriaAbsoluta"}}
        lc = _make_meta(702, "LC", "151", "2024-04-12", materia_id=9002)
        vot = [
            {
                "id": 7002,
                "materia": 9002,
                "numero_votos_sim": 6,
                "numero_votos_nao": 5,
                "numero_votos_abstencoes": 1,
                "resultado_nome": "Aprovado",
                "resultado_natureza": "A",
            }
        ]
        achados, _ = analyze_corpus([lc], {}, quorum_config=cfg, votacoes=vot)
        qa = next(a for a in achados if a.categoria == "quorum_insuficiente")
        cfg_ev = next(ev for ev in qa.evidencias if ev.papel == "config_quorum")

        with tempfile.TemporaryDirectory() as tmp:
            cfg_path = Path(tmp) / "quorum_config.json"
            cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
            ok, detail_ok = resolve_quorum_config_evidence(cfg_path, asdict(cfg_ev))
            self.assertTrue(ok, detail_ok)

            cfg_path.write_text(json.dumps({"membros": 15, "regras_por_tipo": {"LC": "maioriaAbsoluta"}}), encoding="utf-8")
            with self.assertRaises(ValueError):
                resolve_quorum_config_evidence(cfg_path, asdict(cfg_ev))

    def test_fail_closed_cross_ref_and_quorum_guards(self) -> None:
        # 1. Duplicate catalog key (LC, 10, 2010) must fail closed on promotion
        lc10_a = _make_meta(10, "LC", "10", "2010-05-10")
        lc10_b = _make_meta(11, "LC", "10", "2010-05-12")
        lc_rep = _make_meta(20, "LC", "20", "2015-03-01")
        lc_src = _make_meta(30, "LC", "30", "2020-08-10")
        ach_dup, _ = _run_fixture(
            [
                (lc10_a, "Art. 1º Base A.\n"),
                (lc10_b, "Art. 1º Base B.\n"),
                (lc_rep, "Art. 1º Fica revogada, na íntegra, a Lei Complementar nº 10/2010.\n"),
                (lc_src, "Art. 1º Aplica-se a Lei Complementar nº 10/2010.\n"),
            ]
        )
        rem_dup = [a for a in ach_dup if a.categoria == "remissao_norma_revogada"]
        self.assertTrue(rem_dup)
        self.assertEqual(rem_dup[0].extracao, "nao_verificada")
        self.assertEqual(rem_dup[0].extracao_motivo, "chave_catalogo_ambigua")

        # 2. Written date conflicting with catalog date must fail closed
        lo_fut = _make_meta(50, "LO", "5400", "2022-01-20")
        lo_src = _make_meta(51, "LO", "900", "2018-06-15")
        ach_date_conflict, _ = _run_fixture(
            [
                (lo_src, "Art. 1º Aplica-se a Lei nº 5400, de 25 de janeiro de 2022.\n"),
                (lo_fut, "Art. 1º Norma posterior.\n"),
            ]
        )
        rem_fut = [a for a in ach_date_conflict if a.categoria == "remissao_futura"]
        self.assertEqual(len(rem_fut), 1)
        self.assertEqual(rem_fut[0].extracao, "nao_verificada")

        # 3. Consolidated-header-only repeal without operative repealer stays nao_verificada
        lc_hdr = _make_meta(60, "LC", "60", "2010-05-10")
        lc_ref_hdr = _make_meta(61, "LC", "61", "2020-08-10")
        ach_hdr, _ = _run_fixture(
            [
                (lc_hdr, "(Revogada pela Lei Complementar nº 99/2015)\nArt. 1º Base.\n"),
                (lc_ref_hdr, "Art. 1º Aplica-se a Lei Complementar nº 60/2010.\n"),
            ]
        )
        rem_hdr = [a for a in ach_hdr if a.categoria == "remissao_norma_revogada"]
        self.assertEqual(len(rem_hdr), 1)
        self.assertEqual(rem_hdr[0].extracao, "nao_verificada")
        self.assertEqual(rem_hdr[0].extracao_motivo, "cabecalho_consolidado_sem_clausula_operativa")

        # 4. Fixed as_of_date before repeal date -> revogadaAposCorte, does not promote
        lc_t = _make_meta(70, "LC", "70", "2010-05-10")
        lc_r = _make_meta(71, "LC", "71", "2025-03-01")
        lc_s = _make_meta(72, "LC", "72", "2020-08-10")
        ach_cutoff, summary_cutoff = analyze_corpus(
            [lc_t, lc_r, lc_s],
            {
                lc_t.urn: parse_norma_text("Art. 1º Base.\n"),
                lc_r.urn: parse_norma_text("Art. 1º Fica revogada, na íntegra, a Lei Complementar nº 70/2010.\n"),
                lc_s.urn: parse_norma_text("Art. 1º Aplica-se a Lei Complementar nº 70/2010.\n"),
            },
            as_of_date="2024-01-01",
        )
        self.assertEqual(summary_cutoff["data_corte"], 20240101)
        rem_cut = [a for a in ach_cutoff if a.categoria == "remissao_norma_revogada"]
        self.assertEqual(len(rem_cut), 1)
        self.assertEqual(rem_cut[0].extracao, "nao_verificada")
        self.assertEqual(rem_cut[0].extracao_motivo, "revogada_apos_corte")

        # 5. Inline undated (Revogado) article marker without external repealer stays nao_verificada
        lc_art = _make_meta(80, "LC", "80", "2010-05-10")
        lc_ref_art = _make_meta(81, "LC", "81", "2024-06-15")
        ach_inline, _ = _run_fixture(
            [
                (lc_art, "Art. 1º Um.\nArt. 2º (Revogado)\nArt. 3º Vigência.\n"),
                (lc_ref_art, "Art. 1º Aplica-se o art. 2º da Lei Complementar nº 80/2010.\n"),
            ]
        )
        rem_inline = [a for a in ach_inline if a.categoria == "remissao_artigo_revogado"]
        self.assertEqual(len(rem_inline), 1)
        self.assertEqual(rem_inline[0].extracao, "nao_verificada")
        self.assertEqual(rem_inline[0].extracao_motivo, "marcador_inline_sem_data")

        # 6. Quorum with duplicate vote ID fails closed
        lc_q = _make_meta(90, "LC", "90", "2024-04-12", materia_id=9900)
        cfg = {"membros": 13, "regras_por_tipo": {"LC": "maioriaAbsoluta"}}
        dup_vots = [
            {
                "id": 9901,
                "materia": 9900,
                "numero_votos_sim": 6,
                "numero_votos_nao": 5,
                "numero_votos_abstencoes": 1,
                "resultado_nome": "Aprovado",
                "resultado_natureza": "A",
            },
            {
                "id": 9901,
                "materia": 9900,
                "numero_votos_sim": 6,
                "numero_votos_nao": 5,
                "numero_votos_abstencoes": 1,
                "resultado_nome": "Aprovado",
                "resultado_natureza": "A",
            },
        ]
        ach_q, _ = analyze_corpus([lc_q], {}, quorum_config=cfg, votacoes=dup_vots)
        qa_dup = [a for a in ach_q if a.categoria == "quorum_insuficiente"]
        self.assertEqual(qa_dup, [])

        # 7. Qualified whole-law repeal must not be clipped or promoted to verificada_no_kernel (P1 #1)
        lo_base = _make_meta(100, "LO", "10", "2010-05-10")
        lo_qual = _make_meta(101, "LO", "20", "2015-03-01")
        lo_src = _make_meta(102, "LO", "30", "2020-08-10")
        ach_qual, _ = _run_fixture(
            [
                (lo_base, "Art. 1º Regra base.\n"),
                (lo_qual, "Art. 1º Fica revogada a Lei nº 10/2010 apenas quanto aos benefícios fiscais.\n"),
                (lo_src, "Art. 1º Aplica-se a Lei nº 10/2010.\n"),
            ]
        )
        rem_qual = [a for a in ach_qual if a.categoria == "remissao_norma_revogada"]
        self.assertEqual(len(rem_qual), 1)
        self.assertEqual(rem_qual[0].extracao, "nao_verificada")
        rev_evs = [e for e in rem_qual[0].evidencias if e.papel == "revogacao_alvo"]
        self.assertTrue(rev_evs)
        self.assertIn("apenas quanto aos benefícios fiscais", rev_evs[0].trecho_exato)

        ach_unqual, _ = _run_fixture(
            [
                (lo_base, "Art. 1º Regra base.\n"),
                (lo_qual, "Art. 1º Fica revogada a Lei nº 10/2010.\n"),
                (lo_src, "Art. 1º Aplica-se a Lei nº 10/2010.\n"),
            ]
        )
        rem_unqual = [a for a in ach_unqual if a.categoria == "remissao_norma_revogada"]
        self.assertEqual(len(rem_unqual), 1)
        self.assertEqual(rem_unqual[0].extracao, "verificada_no_kernel")

        # 7b. Negated, semicolon-ended, and scan-truncated repeal clauses fail closed
        for label, rep_text, ref_text, expect_prefix in (
            ("negacao_inicio", "Não fica revogada a Lei nº 10/2010.\n", "Art. 1º Aplica-se a Lei nº 10/2010.\n", "Não "),
            (
                "negacao_artigo",
                "Art. 1º Não fica revogada a Lei nº 10/2010.\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                "Não ",
            ),
            (
                "negacao_atras_401_espacos",
                "Não" + (" " * 401) + "fica revogada a Lei nº 10/2010.\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                None,
            ),
            (
                "ponto_e_virgula_ressalva",
                "Art. 1º Fica revogada a Lei nº 10/2010; fica ressalvado o art. 2º da mesma lei.\n",
                "Art. 1º Aplica-se o art. 2º da Lei nº 10/2010.\n",
                None,
            ),
            (
                "linha_em_branco",
                "Art. 1º Fica revogada a Lei nº 10/2010\n\napenas quanto aos benefícios fiscais.\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                None,
            ),
            (
                "limite_400_chars",
                "Art. 1º Fica revogada a Lei nº 10/2010" + (" " * 420) + "apenas quanto aos benefícios fiscais.\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                None,
            ),
            (
                "proposta_rejeitada_citacao_aspas",
                "Art. 1º Fica rejeitada a seguinte proposta: “A medida produz efeitos imediatos. Fica revogada a Lei nº 10/2010.”\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                "Fica rejeitada",
            ),
            (
                "proposta_rejeitada_multilinha_aspas",
                "Art. 1º Fica rejeitada a seguinte proposta:\n“A medida produz efeitos imediatos.\nArt. 2º Fica revogada a Lei nº 10/2010.”\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                None,
            ),
            (
                "proposta_rejeitada_aspas_simples_multilinha",
                "Art. 1º Fica rejeitada a seguinte proposta:\n‘A medida produz efeitos imediatos.\nArt. 2º Fica revogada a Lei nº 10/2010.\nArt. 3º Outra disposição.’\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                None,
            ),
            (
                "proposta_rejeitada_aspas_simples_retas",
                "Art. 1º Fica rejeitada a seguinte proposta:\n'A medida produz efeitos imediatos.\nArt. 2º Fica revogada a Lei nº 10/2010.\nArt. 3º Outra disposição.'\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                None,
            ),
            (
                "proposta_rejeitada_aspas_simples_apostrofo",
                "Art. 1º Fica rejeitada a seguinte proposta:\n‘Local: James’ Bar.\nArt. 2º Fica revogada a Lei nº 10/2010.\nArt. 3º Outra disposição.’\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                None,
            ),
            (
                "proposta_rejeitada_aspas_simples_minuto",
                "Art. 1º Fica rejeitada a seguinte proposta:\n'Coordenada 54° 02' oeste.\nArt. 2º Fica revogada a Lei nº 10/2010.\nArt. 3º Outra disposição.'\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                None,
            ),
            (
                "proposta_rejeitada_aspas_duplas_polegada",
                'Art. 1º Fica rejeitada a seguinte proposta:\n"Art. 2º O tubo mede 12" de diâmetro.\nArt. 3º Fica revogada a Lei nº 10/2010.\nArt. 4º Outra disposição."\n',
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                None,
            ),
            (
                "proposta_rejeitada_guillemet_nao_fechado",
                "Art. 1º Fica rejeitada a seguinte proposta:\n«A medida produz efeitos imediatos.\nArt. 2º Fica revogada a Lei nº 10/2010.\nArt. 3º Outra disposição.»\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                None,
            ),
            (
                "inciso_condicional_caput",
                "Art. 1º Se for constatada fraude, aplicam-se as seguintes medidas:\nI - Fica revogada a Lei nº 10/2010.\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                "Se for constatada fraude",
            ),
            (
                "paragrafo_condicional_caput",
                "Art. 1º Se for constatada fraude, aplicam-se as seguintes medidas:\n§ 1º Fica revogada a Lei nº 10/2010.\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                "Se for constatada fraude",
            ),
            (
                "abreviacao_condicional_etc",
                "Em caso de fraude, omissão etc. fica revogada a Lei nº 10/2010.\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                "Em caso de fraude",
            ),
            (
                "abreviacao_desconhecida_minuscula",
                "Salvo decisão adm. fica revogada a Lei nº 10/2010.\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                "Salvo decisão",
            ),
            (
                "digitos_nao_ascii_revogacao",
                "Art. 1º Fica revogada a Lei nº 10/٢٠١٠.\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                None,
            ),
            (
                "digitos_nao_ascii_citacao",
                "Art. 1º Fica revogada a Lei nº 10/2010.\n",
                "Art. 1º Aplica-se a Lei nº 10/٢٠١٠.\n",
                None,
            ),
            (
                "espaco_unicode_nao_suportado",
                "Art. 1º Fica revogada a Lei\u2003nº 10/2010.\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                None,
            ),
        ):
            with self.subTest(repeal_guard=label):
                ach_guard, _ = _run_fixture(
                    [
                        (lo_base, "Art. 1º Regra base.\nArt. 2º Regra ressalvada.\n"),
                        (lo_qual, rep_text),
                        (lo_src, ref_text),
                    ]
                )
                rem_guard = [a for a in ach_guard if a.categoria == "remissao_norma_revogada"]
                self.assertEqual(len(rem_guard), 1)
                self.assertEqual(rem_guard[0].extracao, "nao_verificada")
                if expect_prefix is not None:
                    rev_evs_g = [e for e in rem_guard[0].evidencias if e.papel == "revogacao_alvo"]
                    self.assertTrue(rev_evs_g)
                    self.assertTrue(
                        rev_evs_g[0].trecho_exato.startswith(expect_prefix),
                        rev_evs_g[0].trecho_exato,
                    )

        # 7b1. Balanced guillemet quotation in a prior article does not block a later repeal witness (P2)
        ach_guil, _ = _run_fixture(
            [
                (lo_base, "Art. 1º Regra base.\n"),
                (
                    lo_qual,
                    "Art. 1º Fica instituído o programa «Cidade Limpa».\nArt. 2º Fica revogada a Lei nº 10/2010.\n",
                ),
                (lo_src, "Art. 1º Aplica-se a Lei nº 10/2010.\n"),
            ]
        )
        rem_guil = [a for a in ach_guil if a.categoria == "remissao_norma_revogada"]
        self.assertEqual(len(rem_guil), 1)
        self.assertEqual(rem_guil[0].extracao, "verificada_no_kernel")

        # 7b2. Nonbreaking space (U+00A0) in repeal clause verifies identically in Python and Lean (P2)
        ach_nbsp, _ = _run_fixture(
            [
                (lo_base, "Art. 1º Regra base.\n"),
                (lo_qual, "Art. 1º Fica revogada a Lei\u00a0nº 10/2010.\n"),
                (lo_src, "Art. 1º Aplica-se a Lei nº 10/2010.\n"),
            ]
        )
        rem_nbsp = [a for a in ach_nbsp if a.categoria == "remissao_norma_revogada"]
        self.assertEqual(len(rem_nbsp), 1)
        self.assertEqual(rem_nbsp[0].extracao, "verificada_no_kernel")
        rem_nbsp[0].id = "NBSP-00001"
        rem_nbsp[0].teorema = "nbsp_repeal_witness"
        nbsp_lean, nbsp_count = _render_module("NbspRepealCheck", [asdict(rem_nbsp[0])])
        self.assertEqual(nbsp_count, 1)
        self.assertIn("BrLaw.Evidencia.RemissaoNormaRevogadaConfere", nbsp_lean)
        if os.environ.get("RUN_LEAN_FIXTURES") == "1":
            lake = _require_lean_fixture_lake(self, "verify U+00A0 repeal witness under Lean kernel")
            repo_root = Path(__file__).resolve().parent.parent
            with tempfile.TemporaryDirectory() as tmp:
                nbsp_file = Path(tmp) / "nbsp_repeal.lean"
                nbsp_file.write_text(nbsp_lean, encoding="utf-8")
                res_nbsp = subprocess.run(
                    [lake, "env", "lean", str(nbsp_file)],
                    cwd=repo_root,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(res_nbsp.returncode, 0, res_nbsp.stdout + "\n" + res_nbsp.stderr)

        # 7c. Configured DL quorum shortfall generates a valid Lean kernel witness (P2)
        dl_q = _make_meta(120, "DL", "12", "2024-05-10", materia_id=9920)
        dl_cfg = {"membros": 13, "regras_por_tipo": {"DL": "maioriaAbsoluta"}}
        dl_vots = [
            {
                "id": 9921,
                "materia": 9920,
                "numero_votos_sim": 6,
                "numero_votos_nao": 5,
                "numero_votos_abstencoes": 1,
                "resultado_nome": "Aprovado",
                "resultado_natureza": "A",
            }
        ]
        ach_dl, _ = analyze_corpus([dl_q], {}, quorum_config=dl_cfg, votacoes=dl_vots)
        qa_dl = [a for a in ach_dl if a.categoria == "quorum_insuficiente"]
        self.assertEqual(len(qa_dl), 1)
        self.assertEqual(qa_dl[0].extracao, "verificada_no_kernel")
        qa_dl[0].id = "DL-00001"
        qa_dl[0].teorema = "dl_quorum_shortfall"
        dl_lean, dl_count = _render_module("DlQuorumCheck", [asdict(qa_dl[0])])
        self.assertEqual(dl_count, 1)
        self.assertIn("BrLaw.Quorum.QuorumInsuficienteConfere", dl_lean)
        if os.environ.get("RUN_LEAN_FIXTURES") == "1":
            lake = _require_lean_fixture_lake(self, "verify DL quorum witness under Lean kernel")
            repo_root = Path(__file__).resolve().parent.parent
            with tempfile.TemporaryDirectory() as tmp:
                dl_file = Path(tmp) / "dl_quorum.lean"
                dl_file.write_text(dl_lean, encoding="utf-8")
                res_dl = subprocess.run(
                    [lake, "env", "lean", str(dl_file)],
                    cwd=repo_root,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(res_dl.returncode, 0, res_dl.stdout + "\n" + res_dl.stderr)

        # 8. Uppercase final article (`ART. 4º`) must never be certified as missing in the kernel (P1 #2)
        lo_upper = _make_meta(110, "LO", "40", "2010-05-10")
        lo_ref_upper = _make_meta(111, "LO", "41", "2020-08-10")
        ach_upper, _ = _run_fixture(
            [
                (
                    lo_upper,
                    "Art. 1º Primeira regra.\n"
                    "Art. 2º Segunda regra.\n"
                    "Art. 3º Terceira regra.\n"
                    "ART. 4º Esta Lei entra em vigor na data de sua publicação.\n",
                ),
                (lo_ref_upper, "Art. 1º Aplica-se o art. 4º da Lei nº 40/2010.\n"),
            ]
        )
        rem_upper = [a for a in ach_upper if a.categoria == "remissao_artigo_inexistente"]
        for finding in rem_upper:
            self.assertEqual(finding.extracao, "nao_verificada")
            self.assertEqual(finding.extracao_motivo, "ausencia_sem_cobertura_integral_no_kernel")
            forged = asdict(finding)
            forged["extracao"] = "verificada_no_kernel"
            with self.assertRaises(ValueError):
                _render_module("ForgedMissingArt", [forged])

    def test_five_witness_categories_tampering_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(self, "verify tampering rejection for all 5 new kernel witness categories")
        cases_by_name = {c["name"]: c for c in _build_negative_control_cases()}
        targets = [
            ("revogacao_duplicada", "20150301 20180615", "20150301 20150301"),
            ("remissao_futura", "20180615 20220120", "20220120 20180615"),
            ("remissao_norma_revogada", ".jaQuebradaNaOrigem", ".vigente"),
            ("remissao_artigo_revogado_external_repeal", " 200 0 .jaQuebradaNaOrigem", " 200 0 .vigente"),
            ("quorum_insuficiente", " 13 7 6 5 1 9801 8101 :=", " 13 7 7 5 1 9801 8101 :="),
        ]
        repo_root = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as tmp:
            for name, old_tok, new_tok in targets:
                with self.subTest(case=name):
                    case = cases_by_name[name]
                    achados, _ = _run_fixture(
                        case["bad"],
                        quorum_config=case.get("quorum_config"),
                        votacoes=case.get("votacoes_bad"),
                    )
                    finding = next(a for a in achados if a.categoria == case["categoria"])
                    self.assertEqual(finding.extracao, "verificada_no_kernel")
                    finding.id = "TM-00001"
                    finding.teorema = f"tm_{name}"
                    content, count = _render_module("TamperCheck", [asdict(finding)])
                    self.assertEqual(count, 1)

                    good_file = Path(tmp) / f"{name}_good.lean"
                    good_file.write_text(content, encoding="utf-8")
                    ok = subprocess.run([lake, "env", "lean", str(good_file)], cwd=repo_root, capture_output=True, text=True)
                    self.assertEqual(ok.returncode, 0, ok.stdout + "\n" + ok.stderr)

                    tampered = content.replace(old_tok, new_tok, 1)
                    self.assertNotEqual(tampered, content, f"Replacement token {old_tok!r} not found in {name}")
                    # Prove the tampered claim is strictly false in the kernel (¬ P := by decide +kernel)
                    negated = re.sub(
                        r"(theorem tm_\w+ : )(.+)( := by decide \+kernel)",
                        r"\1¬ (\2)\3",
                        tampered,
                        count=1,
                    )
                    self.assertNotEqual(negated, tampered)
                    bad_file = Path(tmp) / f"{name}_neg.lean"
                    bad_file.write_text(negated, encoding="utf-8")
                    neg_ok = subprocess.run([lake, "env", "lean", str(bad_file)], cwd=repo_root, capture_output=True, text=True)
                    self.assertEqual(neg_ok.returncode, 0, f"Expected kernel to prove ¬(tampered {name}):\n{neg_ok.stdout}\n{neg_ok.stderr}")

    def test_fallback_duplicates_prove_all_designators_and_reject_empty(self) -> None:
        base_ev = {
            "papel": "recorte_estrutural",
            "tipo_fonte": "texto_extraido",
            "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;9001",
            "source_id": 9001,
            "snapshot": "txt/9001.txt",
            "sha256": "0" * 64,
            "trecho_exato": "Art. 1º A.",
            "inicio": 0,
            "fim": 10,
            "linha_inicio": 1,
            "linha_fim": 1,
            "ponteiro_json": "",
        }
        cases = [
            ("numeracao_duplicada", "artigos_ordem", [100, 200, 100, 300, 200], [100, 200]),
            ("paragrafo_duplicado", "sequencia", [100, 200, 100, 200], [100, 200]),
            ("inciso_duplicado", "sequencia", [400, 500, 400, 600, 500], [400, 500]),
            ("alinea_duplicada", "sequencia", [100, 200, 300, 100, 200], [100, 200]),
        ]
        for cat, seq_key, seq, dups in cases:
            with self.subTest(categoria=cat):
                item = {
                    "id": f"FB-{cat}",
                    "categoria": cat,
                    "grau": "certo",
                    "norma_origem": "LO 9001/2024",
                    "detalhe": "Duplicidade sintética",
                    "teorema": f"fb_{cat}",
                    "payload": {seq_key: seq, "duplicados": dups},
                    "evidencias": [base_ev],
                    "extracao": "nao_verificada",
                }
                content, count = _render_module("FallbackDups", [item])
                self.assertEqual(count, 1)
                seq_str = ", ".join(str(x) for x in seq)
                dups_str = ", ".join(str(x) for x in dups)
                self.assertIn(f"BrLaw.todosDuplicados [{seq_str}] [{dups_str}] = true", content)
                self.assertNotIn("BrLaw.duplicados", content)

                empty_item = dict(item, payload={seq_key: seq, "duplicados": []})
                with self.assertRaises(ValueError):
                    _render_module("FallbackDupsEmpty", [empty_item])

    def test_clausula_revogacao_generica_verified_extraction_and_validation(self) -> None:
        for phrase in (
            "Revogam-se as disposições em contrário",
            "revogadas as\ndisposições em\ncontrário",
            "revogada as disposicoes em contrario",
            "Revogam-se    as Disposições em contrário",
        ):
            with self.subTest(valid_phrase=phrase):
                self.assertTrue(is_generic_repeal_clause_strict(phrase))

        for bad_phrase in (
            "",
            "Esta Lei entra em vigor na data",
            " Revogam-se as disposições em contrário",
            "Revogam-se as disposições em contrário ",
            "Revogam-se as disposições em contrário, especialmente a Lei 1/2000",
            "Revogam as disposições em contrário",
        ):
            with self.subTest(invalid_phrase=bad_phrase):
                self.assertFalse(is_generic_repeal_clause_strict(bad_phrase))

        meta = _make_meta(9201, "LO", "9201", "2001-04-27", data_publicacao="2001-04-28")
        text = "Art. 1º Disposição.\nArt. 2º Esta Lei entra em vigor, revogadas as\ndisposicoes em contrario.\n"
        achados, _ = _run_fixture([(meta, text)])
        rev_gen = [a for a in achados if a.categoria == "clausula_revogacao_generica"]
        self.assertEqual(len(rev_gen), 1)
        self.assertEqual(rev_gen[0].extracao, "verificada_no_kernel")
        content, count = _render_module("RevGenVerified", [asdict(rev_gen[0])])
        self.assertEqual(count, 1)
        self.assertIn("BrLaw.Evidencia.ClausulaRevogacaoGenericaConfere", content)
        self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", content)

        # Python validation rejects forged clause quote, pre-cutoff date, and mismatched source_id.
        base_dict = asdict(rev_gen[0])
        forged_phrase = json.loads(json.dumps(base_dict))
        forged_phrase["evidencias"][0]["trecho_exato"] = "Esta Lei entra em vigor na data"
        forged_phrase["evidencias"][0]["fim"] = (
            forged_phrase["evidencias"][0]["inicio"] + len(forged_phrase["evidencias"][0]["trecho_exato"])
        )
        with self.assertRaises(ValueError):
            _render_module("RevGenBadPhrase", [forged_phrase])

        forged_cutoff = json.loads(json.dumps(base_dict))
        forged_cutoff["evidencias"][1]["trecho_exato"] = '"data":"2001-04-26"'
        forged_cutoff["payload"]["data_norma"] = 20010426
        with self.assertRaises(ValueError):
            _render_module("RevGenBadCutoff", [forged_cutoff])

        forged_source = json.loads(json.dumps(base_dict))
        forged_source["evidencias"][1]["source_id"] = 99999
        with self.assertRaises(ValueError):
            _render_module("RevGenBadSource", [forged_source])

    def test_vigencia_anterior_sancao_verified_extraction_and_guardrails(self) -> None:
        self.assertEqual(
            decode_fixed_vigencia_clause_strict(
                "Esta LEl entrará em vigor em 1° de fevereiro de 2016."
            ),
            (20160201, False),
        )
        self.assertEqual(
            decode_fixed_vigencia_clause_strict(
                "Esta Lei entrará em vigor a partir de 1° de janeiro de 2000,\nrevogadas as disposições em contrário."
            ),
            (20000101, False),
        )
        self.assertEqual(
            decode_fixed_vigencia_clause_strict(
                "Esta Lei entra em vigor em 1º de fevereiro de 2016, com efeitos retroativos."
            ),
            (20160201, True),
        )
        self.assertIsNone(
            decode_fixed_vigencia_clause_strict(
                "Esta Lei entra em vigor na data de sua publicação, retroagindo seus efeitos a 1º de fevereiro de 2016."
            )
        )
        self.assertEqual(
            decode_signature_date_strict(
                "Gabinete do Prefeito do Município de Marechal Cândido Rondon, Estado do\nParaná, em 18 de fevereiro de 2016."
            ),
            20160218,
        )
        self.assertEqual(
            decode_signature_date_strict("GABINETE DO PRESIDENTE, 10 de março de 2000"),
            20000310,
        )
        self.assertIsNone(decode_signature_date_strict("Art. 1º 10 de março de 2000"))

        # True violation: both SAPL catalog date and internal signature strictly after fixed vigência
        meta_bad = _make_meta(9210, "LO", "9210", "2016-02-18", data_publicacao=None)
        text_bad = (
            "Art. 1º Regra.\n"
            "Art. 4º Esta LEl entrará em vigor em 1° de fevereiro de 2016.\n"
            "Gabinete do Prefeito do Município de Marechal Cândido Rondon, Estado do\n"
            "Paraná, em 18 de fevereiro de 2016.\n"
        )
        achados, _ = _run_fixture([(meta_bad, text_bad)])
        vig_hits = [a for a in achados if a.categoria == "vigencia_anterior_sancao"]
        self.assertEqual(len(vig_hits), 1)
        self.assertEqual(vig_hits[0].extracao, "verificada_no_kernel")
        self.assertEqual(
            [ev.papel for ev in vig_hits[0].evidencias],
            ["clausula_vigencia", "data_assinatura_texto", "data_sancao_catalogo"],
        )
        content, count = _render_module("VigAntVerified", [asdict(vig_hits[0])])
        self.assertEqual(count, 1)
        self.assertIn("BrLaw.Evidencia.VigenciaAnteriorSancaoExtraidaConfere", content)
        self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", content)

        # True violation with preceding article deadline mentioning Câmara Municipal
        meta_deadline = _make_meta(9220, "LO", "9220", "2016-02-18", data_publicacao=None)
        text_deadline = (
            "Art. 1º A proposta será elaborada pela Câmara Municipal e encaminhada ao Executivo "
            "até a data de 15 de março de 2016.\n"
            "Art. 2º Esta Lei entra em vigor em 1º de fevereiro de 2016.\n"
            "Gabinete do Prefeito, em 18 de fevereiro de 2016.\n"
        )
        achados_dl, _ = _run_fixture([(meta_deadline, text_deadline)])
        dl_hits = [a for a in achados_dl if a.categoria == "vigencia_anterior_sancao"]
        self.assertEqual(len(dl_hits), 1)
        self.assertEqual(dl_hits[0].extracao, "verificada_no_kernel")
        self.assertEqual(dl_hits[0].payload["data_vigencia"], 20160201)
        self.assertEqual(dl_hits[0].payload["data_assinatura_texto"], 20160218)

        # Guardrail 1: SAPL catalog error (signature <= vigência) must not fire
        meta_sapl_err = _make_meta(9211, "LO", "9211", "2013-05-11", data_publicacao=None)
        text_sapl_err = (
            "Art. 1º Regra.\n"
            "Art. 2º Esta Lei entra em vigor no dia 1° de maio de 2013.\n"
            "Gabinete do Prefeito, em 22 de abril de 2013.\n"
        )
        achados_err, _ = _run_fixture([(meta_sapl_err, text_sapl_err)])
        self.assertEqual([a for a in achados_err if a.categoria == "vigencia_anterior_sancao"], [])

        # Guardrail 2: proper retroactivity technique must not fire
        text_retro_ok = (
            "Art. 1º Regra.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação, "
            "retroagindo seus efeitos a 1º de fevereiro de 2016.\n"
            "Gabinete do Prefeito, em 18 de fevereiro de 2016.\n"
        )
        achados_retro_ok, _ = _run_fixture([(meta_bad, text_retro_ok)])
        self.assertEqual([a for a in achados_retro_ok if a.categoria == "vigencia_anterior_sancao"], [])

        # Distinction from publicacao_anterior_sancao
        meta_pub_ant = _make_meta(9212, "LO", "9212", "2020-05-10", data_publicacao="2020-05-01")
        text_pub_ant = (
            "Art. 1º Regra.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
            "Gabinete do Prefeito, em 10 de maio de 2020.\n"
        )
        achados_pub, _ = _run_fixture([(meta_pub_ant, text_pub_ant)])
        self.assertEqual(len([a for a in achados_pub if a.categoria == "publicacao_anterior_sancao"]), 1)
        self.assertEqual([a for a in achados_pub if a.categoria == "vigencia_anterior_sancao"], [])

        # Negative 4: express effects-date phrase without retroag-/retroativ- word
        self.assertEqual(
            decode_fixed_vigencia_clause_strict(
                "Esta Lei entra em vigor em 1º de fevereiro de 2016, com efeitos a contar de 1º de fevereiro de 2016."
            ),
            (20160201, True),
        )
        meta_effects = _make_meta(9216, "LO", "9216", "2016-02-18", data_publicacao=None)
        text_effects = (
            "LEI Nº 9216, DE 18 DE FEVEREIRO DE 2016.\n"
            "Art. 1º Fica autorizada a revisao.\n"
            "Art. 2º Esta Lei entra em vigor em 1º de fevereiro de 2016, "
            "com efeitos a contar de 1º de fevereiro de 2016.\n"
            "Gabinete do Prefeito, em 18 de fevereiro de 2016.\n"
        )
        achados_eff, _ = _run_fixture([(meta_effects, text_effects)])
        self.assertEqual([a for a in achados_eff if a.categoria == "vigencia_anterior_sancao"], [])

        # Negative 5: host law closes normally, followed by attached protocol without ANEXO heading
        for idx, (host_closing, proto_closing) in enumerate((
            ("Gabinete do Prefeito, em 18 de fevereiro de 2016.", "Gabinete do Presidente, 20 de fevereiro de 2016."),
            ("Câmara Municipal de Marechal Cândido Rondon, em 18 de fevereiro de 2016.", "Prefeitura Municipal, em 20 de fevereiro de 2016."),
            ("Prefeitura Municipal de Marechal Cândido Rondon, em 18 de fevereiro de 2016.", "Câmara Municipal, em 20 de fevereiro de 2016."),
        )):
            sid = 9217 + idx
            meta_attached = _make_meta(sid, "LO", str(sid), "2016-02-18", data_publicacao=None)
            text_attached = (
                f"LEI Nº {sid}, DE 18 DE FEVEREIRO DE 2016.\n"
                "Art. 1º Fica ratificado o protocolo anexo.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                f"{host_closing}\n"
                "PROTOCOLO DE INTENÇÕES\n"
                "Cláusula 10ª Esta Lei entra em vigor em 1º de fevereiro de 2016.\n"
                f"{proto_closing}\n"
            )
            achados_att, _ = _run_fixture([(meta_attached, text_attached)])
            self.assertEqual([a for a in achados_att if a.categoria == "vigencia_anterior_sancao"], [])

        # Validation rejects tampered evidence
        base_dict = asdict(vig_hits[0])
        for forged_text in (
            "Esta Lei entra em vigor em 1° de fevereiro de 2016, com efeitos retroativos.",
            "Esta Lei entra em vigor em 1º de fevereiro de 2016, com efeitos a contar de 1º de fevereiro de 2016.",
        ):
            forged_retro = json.loads(json.dumps(base_dict))
            forged_retro["evidencias"][0]["trecho_exato"] = forged_text
            forged_retro["evidencias"][0]["fim"] = (
                forged_retro["evidencias"][0]["inicio"] + len(forged_text)
            )
            with self.assertRaises(ValueError):
                _render_module("VigAntBadRetro", [forged_retro])

        forged_sha = json.loads(json.dumps(base_dict))
        forged_sha["evidencias"][1]["sha256"] = "f" * 64
        with self.assertRaises(ValueError):
            _render_module("VigAntBadSha", [forged_sha])

    def test_vinculacao_salario_minimo_verified_extraction_and_validation(self) -> None:
        valid_cases = (
            ("bolsa de estágio equivalente a 85% (oitenta e cinco por cento) do salário mínimo", 8500),
            ("auxílio-transporte no valor equivalente a 10% (dez por cento) do salário mínimo", 1000),
            ("bolsa de estágio equivalente a 1,25 (um vírgula vinte e cinco) salário mínimo", 12500),
            ("subsídio financeiro acrescido de ½ salário mínimo", 5000),
            ("adicional de insalubridade incide à razão de 20% sobre o salário mínimo", 2000),
            ("adicional de insalubridade será calculado com base no salário mínimo", 10000),
            ("adicional de insalubridade tem como base de cálculo o salário mínimo", 10000),
            ("auxílio financeiro em importância não superior ao salário mínimo", 10000),
            (
                "Os membros do Conselho Deliberativo receberão auxílio financeiro para exercício de suas funções e comparecimento à reuniões ordinárias em importância não superior ao salário mínimo vigente, sendo vedada a remuneração para comparecimento a sessões extraordinárias.",
                10000,
            ),
            ("subvenção financeira de até três salários mínimos", 30000),
        )
        for phrase, expected_bps in valid_cases:
            with self.subTest(valid_sm=phrase):
                self.assertTrue(is_sm_indexation_clause_strict(phrase))
                self.assertEqual(decode_sm_multiplier_bps_strict(phrase), expected_bps)

        rejected_cases = (
            "",
            " bolsa de 85% do salário mínimo",
            "bolsa de 85% do salário mínimo ",
            "multa de 5 (cinco) salários mínimos",
            "A infração sujeita o infrator a multa de 5 (cinco) salários mínimos vigentes",
            "O adicional de insalubridade não será calculado com base no salário mínimo",
            "O adicional de insalubridade não tem como base de cálculo o salário mínimo",
            "É vedada a vinculação da bolsa de estágio ao salário mínimo",
            "A vinculação da bolsa de estágio ao salário mínimo é vedada",
            "O auxílio será pago em valor fixo, sem qualquer vinculação ao salário mínimo",
            "O auxílio será pago em valor fixo, sem vinculação ao salário mínimo",
            "O servidor mencionou o salário mínimo em sua declaração de auxílio",
            "isenção de taxa para renda familiar de até 3 salários mínimos",
            "benefício assistencial para renda per capita inferior a ½ salário mínimo",
            "nenhum servidor receberá vencimento abaixo do salário mínimo",
            "fica assegurado o piso salarial nunca inferior ao salário mínimo",
            "débitos judiciais de até 10 salários mínimos serão pagos por RPV",
            "benefício de prestação continuada (BPC/LOAS) de 1 salário mínimo",
            "menciona o salário mínimo em exposição de motivos sem indexação",
        )
        for bad_phrase in rejected_cases:
            with self.subTest(rejected_sm=bad_phrase):
                self.assertFalse(is_sm_indexation_clause_strict(bad_phrase))

        # Exact CF/88 boundary: 1988-10-05 emits finding, 1988-10-04 does not.
        meta_on = _make_meta(9301, "LO", "9301", "1988-10-05", data_publicacao="1988-10-06")
        meta_pre = _make_meta(9302, "LO", "9302", "1988-10-04", data_publicacao="1988-10-05")
        text = "Art. 1º Fica instituído auxílio-transporte no valor equivalente a 2 (dois) salários mínimos.\n"
        ach_on, _ = _run_fixture([(meta_on, text)])
        ach_pre, _ = _run_fixture([(meta_pre, text)])
        vsm_on = [a for a in ach_on if a.categoria == "vinculacao_salario_minimo"]
        vsm_pre = [a for a in ach_pre if a.categoria == "vinculacao_salario_minimo"]
        self.assertEqual(len(vsm_on), 1)
        self.assertEqual(len(vsm_pre), 0)
        self.assertEqual(vsm_on[0].extracao, "verificada_no_kernel")
        self.assertEqual(
            vsm_on[0].payload,
            {
                "data_norma": 19881005,
                "uso": "indexadorAuxilioBolsaTaxa",
                "multiplicador_bps": 20000,
            },
        )

        content, count = _render_module("VincSMVerified", [asdict(vsm_on[0])])
        self.assertEqual(count, 1)
        self.assertIn("BrLaw.Evidencia.VinculacaoSalarioMinimoConfere", content)

        # Corpus positive control: LO 4542/2013 with unrelated trailing prohibition ('sendo vedada ...').
        lo4542_meta = _make_meta(1579, "LO", "4542", "2013-05-03", data_publicacao="2013-05-04")
        lo4542_text = (
            "Art. 4º Os membros do Conselho Deliberativo receberão auxílio financeiro para exercício "
            "de suas funções e comparecimento à reuniões ordinárias em importância não superior ao "
            "salário mínimo vigente, sendo vedada a remuneração para comparecimento a sessões extraordinárias.\n"
        )
        ach_4542, _ = _run_fixture([(lo4542_meta, lo4542_text)])
        vsm_4542 = [a for a in ach_4542 if a.categoria == "vinculacao_salario_minimo"]
        self.assertEqual(len(vsm_4542), 1)
        self.assertEqual(vsm_4542[0].extracao, "verificada_no_kernel")
        self.assertEqual(vsm_4542[0].payload["multiplicador_bps"], 10000)

        # Express negation ('não tem como base de cálculo') vs affirmative counterpart.
        neg_meta = _make_meta(9304, "LO", "9304", "2023-03-16", data_publicacao="2023-03-17")
        ach_aff, _ = _run_fixture(
            [(neg_meta, "Art. 1º O adicional de insalubridade tem como base de cálculo o salário mínimo.\n")]
        )
        ach_neg, _ = _run_fixture(
            [(neg_meta, "Art. 1º O adicional de insalubridade não tem como base de cálculo o salário mínimo.\n")]
        )
        vsm_aff = [a for a in ach_aff if a.categoria == "vinculacao_salario_minimo"]
        vsm_neg = [a for a in ach_neg if a.categoria == "vinculacao_salario_minimo"]
        self.assertEqual(len(vsm_aff), 1)
        self.assertEqual(vsm_aff[0].extracao, "verificada_no_kernel")
        self.assertEqual(vsm_aff[0].payload["multiplicador_bps"], 10000)
        self.assertEqual(len(vsm_neg), 0)
        self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", content)

        # Python validation rejects forged clause, forged multiplier, pre-CF/88 cutoff, and mismatched source_id.
        base_dict = asdict(vsm_on[0])
        forged_phrase = json.loads(json.dumps(base_dict))
        forged_phrase["evidencias"][0]["trecho_exato"] = "renda familiar de até 2 salários mínimos"
        forged_phrase["evidencias"][0]["fim"] = (
            forged_phrase["evidencias"][0]["inicio"] + len(forged_phrase["evidencias"][0]["trecho_exato"])
        )
        with self.assertRaises(ValueError):
            _render_module("VincSMBadPhrase", [forged_phrase])

        forged_bps = json.loads(json.dumps(base_dict))
        forged_bps["payload"]["multiplicador_bps"] = 30000
        with self.assertRaises(ValueError):
            _render_module("VincSMBadBps", [forged_bps])

        forged_cutoff = json.loads(json.dumps(base_dict))
        forged_cutoff["evidencias"][1]["trecho_exato"] = '"data":"1988-10-04"'
        forged_cutoff["payload"]["data_norma"] = 19881004
        with self.assertRaises(ValueError):
            _render_module("VincSMBadCutoff", [forged_cutoff])

        forged_source = json.loads(json.dumps(base_dict))
        forged_source["evidencias"][1]["source_id"] = 99999
        with self.assertRaises(ValueError):
            _render_module("VincSMBadSource", [forged_source])

    def test_duplicates_and_generic_repeal_tampering_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(self, "verify Lean kernel tampering for fallback duplicates and generic repeal")
        repo_root = Path(__file__).resolve().parent.parent
        base_ev = {
            "papel": "recorte_estrutural",
            "tipo_fonte": "texto_extraido",
            "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;9002",
            "source_id": 9002,
            "snapshot": "txt/9002.txt",
            "sha256": "0" * 64,
            "trecho_exato": "Art. 1º A.",
            "inicio": 0,
            "fim": 10,
            "linha_inicio": 1,
            "linha_fim": 1,
            "ponteiro_json": "",
        }
        dup_cases = [
            ("numeracao_duplicada", "artigos_ordem", [100, 200, 100, 300, 200], [100, 200]),
            ("paragrafo_duplicado", "sequencia", [100, 200, 100, 300, 200], [100, 200]),
            ("inciso_duplicado", "sequencia", [100, 200, 100, 300, 200], [100, 200]),
            ("alinea_duplicada", "sequencia", [100, 200, 100, 300, 200], [100, 200]),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for cat, seq_key, seq, dups in dup_cases:
                with self.subTest(fallback_dup=cat):
                    item = {
                        "id": f"FB-{cat}",
                        "categoria": cat,
                        "grau": "certo",
                        "norma_origem": "LO 9002/2024",
                        "detalhe": "Duplicidade sintética",
                        "teorema": f"fb_{cat}",
                        "payload": {seq_key: seq, "duplicados": dups},
                        "evidencias": [base_ev],
                        "extracao": "nao_verificada",
                    }
                    content, _ = _render_module("FallbackDupCheck", [item])
                    good_file = Path(tmp) / f"{cat}_good.lean"
                    good_file.write_text(content, encoding="utf-8")
                    ok = subprocess.run([lake, "env", "lean", str(good_file)], cwd=repo_root, capture_output=True, text=True)
                    self.assertEqual(ok.returncode, 0, ok.stdout + "\n" + ok.stderr)

                    # Tamper with non-first designator (200 -> 300, which appears only once) and empty list.
                    for mut_name, old_tok, new_tok in (
                        ("non_first", "[100, 200] = true", "[100, 300] = true"),
                        ("empty", "[100, 200] = true", "[] = true"),
                    ):
                        tampered = content.replace(old_tok, new_tok, 1)
                        self.assertNotEqual(tampered, content)
                        bad_file = Path(tmp) / f"{cat}_{mut_name}.lean"
                        bad_file.write_text(tampered, encoding="utf-8")
                        bad = subprocess.run([lake, "env", "lean", str(bad_file)], cwd=repo_root, capture_output=True, text=True)
                        self.assertNotEqual(
                            bad.returncode,
                            0,
                            f"Tampered fallback duplicate ({cat}/{mut_name}) unexpectedly compiled",
                        )

            # Generic repeal clause positive + negative tampering controls under Lean kernel.
            meta = _make_meta(9202, "LO", "9202", "2001-04-27", data_publicacao="2001-04-28")
            text = "Art. 1º Disposição.\nArt. 2º Revogam-se as disposições em contrário.\n"
            achados, _ = _run_fixture([(meta, text)])
            rev_gen = next(a for a in achados if a.categoria == "clausula_revogacao_generica")
            rev_gen.id = "RG-00001"
            rev_gen.teorema = "rg_00001"
            rg_content, _ = _render_module("RevGenCheck", [asdict(rev_gen)])
            rg_good = Path(tmp) / "rev_gen_good.lean"
            rg_good.write_text(rg_content, encoding="utf-8")
            rg_ok = subprocess.run([lake, "env", "lean", str(rg_good)], cwd=repo_root, capture_output=True, text=True)
            self.assertEqual(rg_ok.returncode, 0, rg_ok.stdout + "\n" + rg_ok.stderr)

            for mut_name, repls in (
                ("unrelated_phrase", [("Revogam-se as disposições em contrário", "Esta Lei entra em vigor na data")]),
                ("pre_cutoff_date", [('\\"data\\":\\"2001-04-27\\"', '\\"data\\":\\"2001-04-26\\"'), (" 20010427 :=", " 20010426 :=")]),
                ("mismatched_source", [("sourceId := 9202", "sourceId := 9999")]),
            ):
                with self.subTest(generic_repeal_mutation=mut_name):
                    mut_code = rg_content
                    for old_tok, new_tok in repls:
                        updated = mut_code.replace(old_tok, new_tok, 1)
                        self.assertNotEqual(updated, mut_code, f"Token {old_tok!r} not found")
                        mut_code = updated
                    mut_file = Path(tmp) / f"rev_gen_{mut_name}.lean"
                    mut_file.write_text(mut_code, encoding="utf-8")
                    mut_res = subprocess.run([lake, "env", "lean", str(mut_file)], cwd=repo_root, capture_output=True, text=True)
                    self.assertNotEqual(
                        mut_res.returncode,
                        0,
                        f"Tampered ClausulaRevogacaoGenericaConfere ({mut_name}) unexpectedly compiled",
                    )

            # Minimum-wage indexation positive + negative tampering controls under Lean kernel.
            sm_meta = _make_meta(9303, "LO", "9303", "2023-03-16", data_publicacao="2023-03-17")
            sm_text = "Art. 1º Fica instituída subvenção financeira de até 5 (cinco) salários mínimos vigentes.\n"
            sm_achados, _ = _run_fixture([(sm_meta, sm_text)])
            vsm = next(a for a in sm_achados if a.categoria == "vinculacao_salario_minimo")
            vsm.id = "SM-00001"
            vsm.teorema = "sm_00001"
            sm_content, _ = _render_module("VincSMCheck", [asdict(vsm)])
            sm_good = Path(tmp) / "vsm_good.lean"
            sm_good.write_text(sm_content, encoding="utf-8")
            sm_ok = subprocess.run([lake, "env", "lean", str(sm_good)], cwd=repo_root, capture_output=True, text=True)
            self.assertEqual(sm_ok.returncode, 0, sm_ok.stdout + "\n" + sm_ok.stderr)

            for mut_name, repls in (
                ("administrative_fine", [("subvenção financeira de até 5 (cinco) salários mínimos", "multa administrativa de até 5 (cinco) salários mínimos")]),
                ("negated_indexation", [("subvenção financeira de até 5 (cinco) salários mínimos", "adicional de insalubridade não será calculado com base no salário mínimo"), ("50000⟩ :=", "10000⟩ :=")]),
                ("negated_nao_tem_base", [("subvenção financeira de até 5 (cinco) salários mínimos", "adicional de insalubridade não tem como base de cálculo o salário mínimo"), ("50000⟩ :=", "10000⟩ :=")]),
                ("sem_qualquer_vinculacao", [("subvenção financeira de até 5 (cinco) salários mínimos", "auxílio será pago em valor fixo, sem qualquer vinculação ao salário mínimo"), ("50000⟩ :=", "10000⟩ :=")]),
                ("income_criterion", [("subvenção financeira de até 5 (cinco) salários mínimos", "renda familiar de até 5 (cinco) salários mínimos")]),
                ("tampered_bps", [("50000⟩ :=", "60000⟩ :=")]),
                ("pre_cf88_date", [('\\"data\\":\\"2023-03-16\\"', '\\"data\\":\\"1988-10-04\\"'), ("⟨20230316,", "⟨19881004,")]),
                ("mismatched_source", [("sourceId := 9303", "sourceId := 9999")]),
            ):
                with self.subTest(vinculacao_sm_mutation=mut_name):
                    mut_code = sm_content
                    for old_tok, new_tok in repls:
                        updated = mut_code.replace(old_tok, new_tok, 1)
                        self.assertNotEqual(updated, mut_code, f"Token {old_tok!r} not found")
                        mut_code = updated
                    mut_file = Path(tmp) / f"vsm_{mut_name}.lean"
                    mut_file.write_text(mut_code, encoding="utf-8")
                    mut_res = subprocess.run([lake, "env", "lean", str(mut_file)], cwd=repo_root, capture_output=True, text=True)
                    self.assertNotEqual(
                        mut_res.returncode,
                        0,
                        f"Tampered VinculacaoSalarioMinimoConfere ({mut_name}) unexpectedly compiled",
                    )

    def test_anterioridade_tributaria_extraction_validation_and_controls(self) -> None:
        # 1. Irretroatividade + anterioridade anual + noventena (LO 5174/2020 pattern)
        meta_retro = _make_meta(
            9301,
            "LO",
            "9301",
            "2020-04-23",
            data_publicacao="2020-04-24",
            ementa="Dispõe sobre a Planta Genérica de Valores do IPTU.",
        )
        text_retro = (
            "Art. 1º Fica aprovada a Planta Genérica de Valores para fins de cálculo do IPTU.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação, com efeitos a partir de 1º de janeiro de 2020.\n"
        )
        ach_retro, _ = _run_fixture([(meta_retro, text_retro)])
        hits_retro = [a for a in ach_retro if a.categoria == "anterioridade_e_irretroatividade_tributaria"]
        self.assertEqual(len(hits_retro), 1)
        self.assertEqual(hits_retro[0].extracao, "verificada_no_kernel")
        self.assertEqual(hits_retro[0].payload["especie"], "iptuBaseCalculo")
        self.assertIn("irretroatividade", hits_retro[0].payload["violacoes"])
        self.assertIn("anterioridade_anual", hits_retro[0].payload["violacoes"])
        self.assertNotIn("noventena", hits_retro[0].payload["violacoes"])

        # 2. Post-EC 42/2003 noventena-only violation (10-day vacatio into next year)
        meta_nov = _make_meta(
            9302,
            "LC",
            "9302",
            "2003-12-22",
            data_publicacao=None,
            ementa="Institui a taxa de expediente municipal.",
        )
        text_nov = (
            "Art. 1º Fica instituída a taxa de expediente municipal no valor de R$ 20,00.\n"
            "Art. 2º Esta Lei entrará em vigor a partir de 01 de janeiro de 2004.\n"
        )
        ach_nov, _ = _run_fixture([(meta_nov, text_nov)])
        hits_nov = [a for a in ach_nov if a.categoria == "anterioridade_e_irretroatividade_tributaria"]
        self.assertEqual(len(hits_nov), 1)
        self.assertEqual(hits_nov[0].payload["violacoes"], ["noventena"])
        self.assertEqual(hits_nov[0].evidencias[2].ponteiro_json, "/data")

        # 3. Pre-EC 42/2003 (before 2003-12-19) with next-year vacatio -> clean (no noventena yet)
        meta_pre_ec42 = _make_meta(
            9303,
            "LC",
            "9303",
            "2003-12-18",
            data_publicacao="2003-12-18",
            ementa="Institui a taxa de expediente municipal.",
        )
        ach_pre_ec42, _ = _run_fixture([(meta_pre_ec42, text_nov)])
        self.assertFalse(
            any(a.categoria == "anterioridade_e_irretroatividade_tributaria" for a in ach_pre_ec42)
        )

        # 4. Safeguard clause referencing CF/88 art. 150, III -> clean
        meta_safe = _make_meta(
            9304,
            "LC",
            "9304",
            "2019-11-10",
            data_publicacao="2019-11-11",
            ementa="Majora alíquota do ISSQN.",
        )
        text_safe = (
            "Art. 1º Fica majorada a alíquota do ISSQN para 5%.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação, observado o art. 150, III da Constituição Federal.\n"
        )
        ach_safe, _ = _run_fixture([(meta_safe, text_safe)])
        self.assertFalse(
            any(a.categoria == "anterioridade_e_irretroatividade_tributaria" for a in ach_safe)
        )

        # 4b. Negative control: disclosure-only IPTU bill rule (no tax institution or increase)
        meta_disclosure = _make_meta(
            9306,
            "LO",
            "9306",
            "2024-11-19",
            data_publicacao="2024-11-20",
            ementa="Dispõe sobre informações obrigatórias no carnê do IPTU.",
        )
        text_disclosure = (
            "Art. 1º O carnê do IPTU deverá informar a alíquota vigente e o prazo para pagamento.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        ach_disclosure, _ = _run_fixture([(meta_disclosure, text_disclosure)])
        self.assertFalse(
            any(a.categoria == "anterioridade_e_irretroatividade_tributaria" for a in ach_disclosure)
        )

        # 4c. Negative control: distinct general commencement date vs express compliant tax-effects date
        meta_eff = _make_meta(
            9307,
            "LC",
            "9307",
            "2024-11-19",
            data_publicacao="2024-11-20",
            ementa="Altera a alíquota do ISSQN no Município.",
        )
        text_eff = (
            "Art. 1º Fica majorada a alíquota do ISSQN para 5%.\n"
            "Art. 2º Esta Lei entra em vigor em 1º de dezembro de 2024, produzindo efeitos tributários a partir de 1º de abril de 2025.\n"
        )
        ach_eff, _ = _run_fixture([(meta_eff, text_eff)])
        self.assertFalse(
            any(a.categoria == "anterioridade_e_irretroatividade_tributaria" for a in ach_eff)
        )

        # 4d. Negative control: December IPTU tax-base increase without PGV naming, effective Jan 1 next year
        # (CF/88 art. 150 § 1º exempts base de cálculo do IPTU from noventena)
        meta_iptu_base = _make_meta(
            9308,
            "LO",
            "9308",
            "2024-12-19",
            data_publicacao="2024-12-20",
            ementa="Altera a base de cálculo do IPTU.",
        )
        text_iptu_base = (
            "Art. 1º Fica majorada a base de cálculo do IPTU.\n"
            "Art. 2º Esta Lei entra em vigor em 1º de janeiro de 2025.\n"
        )
        ach_iptu_base, _ = _run_fixture([(meta_iptu_base, text_iptu_base)])
        self.assertFalse(
            any(a.categoria == "anterioridade_e_irretroatividade_tributaria" for a in ach_iptu_base)
        )
        # Same-year immediate IPTU base increase (no PGV) still flags annual anteriority as iptuBaseCalculo
        text_iptu_base_imm = (
            "Art. 1º Fica majorada a base de cálculo do IPTU.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        ach_iptu_base_imm, _ = _run_fixture([(meta_iptu_base, text_iptu_base_imm)])
        hits_iptu_base_imm = [
            a for a in ach_iptu_base_imm if a.categoria == "anterioridade_e_irretroatividade_tributaria"
        ]
        self.assertEqual(len(hits_iptu_base_imm), 1)
        self.assertEqual(hits_iptu_base_imm[0].payload["especie"], "iptuBaseCalculo")
        self.assertEqual(hits_iptu_base_imm[0].payload["violacoes"], ["anterioridade_anual"])

        # Explicit IPTU rate increase in December effective Jan 1 next year flags noventena as iptuAliquota
        meta_iptu_aliq = _make_meta(
            9309,
            "LO",
            "9309",
            "2024-12-19",
            data_publicacao="2024-12-20",
            ementa="Altera a alíquota do IPTU.",
        )
        text_iptu_aliq = (
            "Art. 1º Fica majorada a alíquota do IPTU para 2%.\n"
            "Art. 2º Esta Lei entra em vigor em 1º de janeiro de 2025.\n"
        )
        ach_iptu_aliq, _ = _run_fixture([(meta_iptu_aliq, text_iptu_aliq)])
        hits_iptu_aliq = [
            a for a in ach_iptu_aliq if a.categoria == "anterioridade_e_irretroatividade_tributaria"
        ]
        self.assertEqual(len(hits_iptu_aliq), 1)
        self.assertEqual(hits_iptu_aliq[0].payload["especie"], "iptuAliquota")
        self.assertEqual(hits_iptu_aliq[0].payload["violacoes"], ["noventena"])

        # 4e. Negative control: IPTU base increase with unchanged rates ("mantidas as alíquotas vigentes")
        meta_iptu_kept = _make_meta(
            9310,
            "LO",
            "9310",
            "2024-12-19",
            data_publicacao="2024-12-20",
            ementa="Altera a base de cálculo do IPTU.",
        )
        text_iptu_kept = (
            "Art. 1º Fica majorada a base de cálculo do IPTU, mantidas as alíquotas vigentes.\n"
            "Art. 2º Esta Lei entra em vigor em 1º de janeiro de 2025.\n"
        )
        ach_iptu_kept, _ = _run_fixture([(meta_iptu_kept, text_iptu_kept)])
        self.assertFalse(
            any(a.categoria == "anterioridade_e_irretroatividade_tributaria" for a in ach_iptu_kept)
        )

        # Positive control: clause raising BOTH IPTU base and rate flags noventena as iptuAliquota
        meta_iptu_both = _make_meta(
            9311,
            "LO",
            "9311",
            "2024-12-19",
            data_publicacao="2024-12-20",
            ementa="Altera a base de cálculo e a alíquota do IPTU.",
        )
        text_iptu_both = (
            "Art. 1º Fica majorada a base de cálculo e a alíquota do IPTU para 2%.\n"
            "Art. 2º Esta Lei entra em vigor em 1º de janeiro de 2025.\n"
        )
        ach_iptu_both, _ = _run_fixture([(meta_iptu_both, text_iptu_both)])
        hits_iptu_both = [
            a for a in ach_iptu_both if a.categoria == "anterioridade_e_irretroatividade_tributaria"
        ]
        self.assertEqual(len(hits_iptu_both), 1)
        self.assertEqual(hits_iptu_both[0].payload["especie"], "iptuAliquota")
        self.assertEqual(hits_iptu_both[0].payload["violacoes"], ["noventena"])

        # Positive control: spelled-out full IPTU tax name in rate phrase still flags noventena
        meta_iptu_full = _make_meta(
            9312,
            "LO",
            "9312",
            "2024-12-19",
            data_publicacao="2024-12-20",
            ementa="Altera a alíquota do Imposto Predial e Territorial Urbano.",
        )
        text_iptu_full = (
            "Art. 1º A alíquota do Imposto Predial e Territorial Urbano (IPTU) fica majorada para 2%.\n"
            "Art. 2º Esta Lei entra em vigor em 1º de janeiro de 2025.\n"
        )
        ach_iptu_full, _ = _run_fixture([(meta_iptu_full, text_iptu_full)])
        hits_iptu_full = [
            a for a in ach_iptu_full if a.categoria == "anterioridade_e_irretroatividade_tributaria"
        ]
        self.assertEqual(len(hits_iptu_full), 1)
        self.assertEqual(hits_iptu_full[0].payload["especie"], "iptuAliquota")
        self.assertEqual(hits_iptu_full[0].payload["violacoes"], ["noventena"])

        # Positive control: official IPTU name without the IPTU acronym in text or ementa
        meta_iptu_official = _make_meta(
            9313,
            "LO",
            "9313",
            "2024-12-19",
            data_publicacao="2024-12-20",
            ementa="Altera a alíquota do Imposto sobre a Propriedade Predial e Territorial Urbana.",
        )
        text_iptu_official = (
            "Art. 1º A alíquota do Imposto sobre a Propriedade Predial e Territorial Urbana fica majorada para 2%.\n"
            "Art. 2º Esta Lei entra em vigor em 1º de janeiro de 2025.\n"
        )
        ach_iptu_official, _ = _run_fixture([(meta_iptu_official, text_iptu_official)])
        hits_iptu_official = [
            a for a in ach_iptu_official if a.categoria == "anterioridade_e_irretroatividade_tributaria"
        ]
        self.assertEqual(len(hits_iptu_official), 1)
        self.assertEqual(hits_iptu_official[0].payload["especie"], "iptuAliquota")
        self.assertEqual(hits_iptu_official[0].payload["violacoes"], ["noventena"])
        self.assertEqual(hits_iptu_official[0].extracao, "verificada_no_kernel")

        # 5. Python validation rejects forged tax clause, vigência, pub date, and source_id
        content, count = _render_module("AntTribVerified", [asdict(hits_retro[0])])
        self.assertEqual(count, 1)
        self.assertIn("BrLaw.Evidencia.AnterioridadeTributariaConfere", content)
        self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", content)

        base_dict = asdict(hits_retro[0])
        for label, mutator in (
            ("bad_tax", lambda d: d["evidencias"][0].update(trecho_exato="Art. 1º Disposição administrativa.")),
            ("bad_vig", lambda d: d["evidencias"][1].update(trecho_exato="Art. 2º Disposição final.")),
            ("bad_pub", lambda d: d["evidencias"][2].update(trecho_exato='"data_publicacao":"1988-10-04"')),
            ("bad_src", lambda d: d["evidencias"][2].update(source_id=99999)),
        ):
            with self.subTest(validation_mutation=label):
                forged = json.loads(json.dumps(base_dict))
                mutator(forged)
                if label in ("bad_tax", "bad_vig"):
                    idx = 0 if label == "bad_tax" else 1
                    forged["evidencias"][idx]["fim"] = (
                        forged["evidencias"][idx]["inicio"] + len(forged["evidencias"][idx]["trecho_exato"])
                    )
                with self.assertRaises(ValueError):
                    _render_module(f"AntTrib_{label}", [forged])

    def test_anterioridade_tributaria_tampering_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(
            self, "verify Lean kernel positive and tampering proofs for anterioridade_e_irretroatividade_tributaria"
        )
        repo_root = Path(__file__).resolve().parent.parent
        meta = _make_meta(
            9305,
            "LC",
            "9305",
            "2019-10-15",
            data_publicacao="2019-10-16",
            ementa="Institui a taxa de fiscalização municipal.",
        )
        text = (
            "Art. 1º Fica instituída a taxa de fiscalização municipal no valor de R$ 100,00.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        achados, _ = _run_fixture([(meta, text)])
        hit = next(a for a in achados if a.categoria == "anterioridade_e_irretroatividade_tributaria")
        hit.id = "AT-00001"
        hit.teorema = "at_00001"
        content, _ = _render_module("AntTribCheck", [asdict(hit)])

        with tempfile.TemporaryDirectory() as tmp:
            good_file = Path(tmp) / "ant_trib_good.lean"
            good_file.write_text(content, encoding="utf-8")
            ok = subprocess.run([lake, "env", "lean", str(good_file)], cwd=repo_root, capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + "\n" + ok.stderr)

            for mut_name, repls in (
                ("unrelated_tax_clause", [("taxa de fiscalização municipal", "disposição administrativa geral")]),
                (
                    "disclosure_only_clause",
                    [("Fica instituída a taxa de fiscalização municipal no valor de R$ 100,00.", "O boleto da taxa de fiscalização municipal deverá informar o prazo de pagamento.")],
                ),
                ("unrelated_vigencia", [("entra em vigor na data de sua publicação", "terá regulamentação posterior")]),
                (
                    "compliant_dates",
                    [
                        ("Data.mk 2019 10 16, BrLaw.Regras.Data.mk 2019 10 16", "Data.mk 2019 9 1, BrLaw.Regras.Data.mk 2020 1 1"),
                        ('\\"data_publicacao\\":\\"2019-10-16\\"', '\\"data_publicacao\\":\\"2019-09-01\\"'),
                    ],
                ),
                ("mismatched_source", [("sourceId := 9305", "sourceId := 9999")]),
            ):
                with self.subTest(anterioridade_mutation=mut_name):
                    mut_code = content
                    for old_tok, new_tok in repls:
                        updated = mut_code.replace(old_tok, new_tok, 1)
                        self.assertNotEqual(updated, mut_code, f"Token {old_tok!r} not found")
                        mut_code = updated
                    mut_file = Path(tmp) / f"ant_trib_{mut_name}.lean"
                    mut_file.write_text(mut_code, encoding="utf-8")
                    mut_res = subprocess.run(
                        [lake, "env", "lean", str(mut_file)], cwd=repo_root, capture_output=True, text=True
                    )
                    self.assertNotEqual(
                        mut_res.returncode,
                        0,
                        f"Tampered AnterioridadeTributariaConfere ({mut_name}) unexpectedly compiled",
                    )

    def test_despesa_pessoal_periodo_eleitoral_lrf_extraction_and_guardrails(self) -> None:
        for formula in (
            "sanciono a seguinte LEI",
            "sanciono seguinte LEI",
            "promulgo a seguinte Lei",
            "sanciono e promulgo a seguinte lei",
        ):
            with self.subTest(valid_formula=formula):
                self.assertTrue(is_sanction_formula_strict(formula))
        for bad_formula in ("", "aprovou a seguinte LEI", "PROJETO DE LEI", "sanciono esta lei"):
            with self.subTest(invalid_formula=bad_formula):
                self.assertFalse(is_sanction_formula_strict(bad_formula))

        self.assertEqual(decode_brl_value_strict("R$ 26.535,60"), 2653560)
        self.assertEqual(decode_brl_value_strict("R$\n7.654,50"), 765450)
        self.assertEqual(decode_brl_value_strict("R$900,00"), 90000)
        self.assertIsNone(decode_brl_value_strict("R$ 1234,00"))
        self.assertIsNone(decode_brl_value_strict("26.535,60"))

        self.assertEqual(decode_written_date_dia_strict("1º de janeiro de 2021"), 20210101)
        self.assertEqual(decode_written_date_dia_strict("1 ° de janeiro de 2021"), 20210101)
        self.assertIsNone(decode_written_date_dia_strict("31 de fevereiro de 2021"))

        # Boundary checks matching BrLaw.Regras.violaLrfArt21.
        self.assertEqual(violates_lrf_art21(20000504, 20010101, 100000, 200000), (False, False))
        self.assertEqual(violates_lrf_art21(20040704, 20050101, 100000, 200000), (False, False))
        self.assertEqual(violates_lrf_art21(20040705, 20050101, 100000, 200000), (True, False))
        self.assertEqual(violates_lrf_art21(20201008, 20210101, 2600000, 2653560), (True, True))
        self.assertEqual(violates_lrf_art21(20240603, 20250101, 2653560, 3211500), (False, True))
        self.assertEqual(violates_lrf_art21(20201008, 20210101, 2600000, 2600000), (False, False))
        self.assertEqual(violates_lrf_art21(20210801, 20220101, 2600000, 2800000), (False, False))

        # Synthetic multi-legislature corpus with positive cases and negative controls.
        fixtures = [
            # 1998 pre-LRF baseline
            (
                _make_meta(9301, "LO", "9301", "1998-09-01", ementa="Fixa subsídios do Prefeito."),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 9.550,00.\n"
                "Gabinete, em 01 de setembro de 1998.\n",
            ),
            # 2000 reduction (NOT a violation: 9.000,00 < 9.550,00)
            (
                _make_meta(9302, "LO", "9302", "2000-09-26", ementa="Fixa subsídios do Prefeito."),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 9.000,00.\n"
                "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2001.\n"
                "Gabinete, em 26 de setembro de 2000.\n",
            ),
            # 2004 pre-LC 173 violation (LRF art. 21, II)
            (
                _make_meta(9303, "LO", "9303", "2004-08-25", ementa="Fixa subsídios do Prefeito."),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 14.777,40.\n"
                "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2005.\n"
                "Gabinete, em 25 de agosto de 2004.\n",
            ),
            # 2012 draft bill without sanction formula (NOT a violation)
            (
                _make_meta(9304, "LO", "9304", "2012-09-10", ementa="Fixa subsídios do Prefeito."),
                "PROJETO DE LEI nº 101/2012.\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 19.000,00.\n",
            ),
            # 2012 internal signature date mismatch vs SAPL /data (NOT a violation)
            (
                _make_meta(9305, "LO", "9305", "2012-07-10", ementa="Fixa subsídios do Prefeito."),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 20.000,00.\n"
                "Gabinete, em 27 de junho de 2012.\n",
            ),
            # 2020 post-LC 173 violation (LRF art. 21, II, III e IV) with OCR-glitched year Q020
            (
                _make_meta(9306, "LO", "9306", "2020-10-08", ementa="Define os subsídios do Prefeito."),
                "A Câmara aprovou e eu, Prefeito, sanciono seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.535,60.\n"
                "Art. 2º Esta Lei produz efeitos a partir de 1 ° de janeiro de 2021.\n"
                "Gabinete, em 08 de outubro de Q020.\n",
            ),
            # 2024 post-LC 173 pre-July-5 violation (LRF art. 21, III e IV only)
            (
                _make_meta(9307, "LO", "9307", "2024-06-03", ementa="Define os subsídios do Prefeito."),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 32.115,00.\n"
                "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2025.\n"
                "Gabinete, em 03 de junho de 2024.\n",
            ),
            # 2024 RGA subsidy-fixing increase inside final 180 days (LRF art. 21, II violation)
            (
                _make_meta(9308, "LO", "9308", "2024-08-10", ementa="Fixa os subsídios do Prefeito por revisão geral anual."),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 34.000,00.\n"
                "Gabinete, em 10 de agosto de 2024.\n",
            ),
        ]

        achados, _ = _run_fixture(fixtures)
        lrf = [a for a in achados if a.categoria == "despesa_pessoal_periodo_eleitoral_lrf"]
        self.assertEqual([a.norma_origem for a in lrf], ["LO 9303/2004", "LO 9306/2020", "LO 9307/2024", "LO 9308/2024"])
        self.assertTrue(all(a.extracao == "verificada_no_kernel" for a in lrf))
        self.assertEqual(lrf[0].payload["regime"], "pre_lc173")
        self.assertTrue(lrf[0].payload["viola_inciso_ii"])
        self.assertFalse(lrf[0].payload["viola_incisos_iii_iv"])
        self.assertEqual(lrf[1].payload["regime"], "pos_lc173")
        self.assertTrue(lrf[1].payload["viola_inciso_ii"])
        self.assertTrue(lrf[1].payload["viola_incisos_iii_iv"])
        self.assertEqual(lrf[2].payload["regime"], "pos_lc173")
        self.assertFalse(lrf[2].payload["viola_inciso_ii"])
        self.assertTrue(lrf[2].payload["viola_incisos_iii_iv"])
        self.assertEqual(lrf[3].payload["regime"], "pos_lc173")
        self.assertTrue(lrf[3].payload["viola_inciso_ii"])
        self.assertFalse(lrf[3].payload["viola_incisos_iii_iv"])

        # Paired LC 173/2020 publication-date boundary (DOU 2020-05-28, art. 11):
        # 2020-05-27 with post-mandate effective date 2021-01-01 is NOT a violation;
        # 2020-05-28 with the same post-mandate effective date IS an incisos III/IV violation.
        base_2016 = (
            _make_meta(9320, "LO", "9320", "2016-06-10", ementa="Fixa subsídios do Prefeito."),
            "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
            "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.000,00.\n"
            "Gabinete, em 10 de junho de 2016.\n",
        )
        may27_achados, _ = _run_fixture(
            [
                base_2016,
                (
                    _make_meta(9321, "LO", "9321", "2020-05-27", ementa="Fixa subsídios do Prefeito."),
                    "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                    "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.535,60.\n"
                    "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2021.\n"
                    "Gabinete, em 27 de maio de 2020.\n",
                ),
            ]
        )
        self.assertEqual(
            [a for a in may27_achados if a.categoria == "despesa_pessoal_periodo_eleitoral_lrf"],
            [],
        )
        may28_achados, _ = _run_fixture(
            [
                base_2016,
                (
                    _make_meta(9322, "LO", "9322", "2020-05-28", ementa="Fixa subsídios do Prefeito."),
                    "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                    "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.535,60.\n"
                    "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2021.\n"
                    "Gabinete, em 28 de maio de 2020.\n",
                ),
            ]
        )
        may28_lrf = [a for a in may28_achados if a.categoria == "despesa_pessoal_periodo_eleitoral_lrf"]
        self.assertEqual([a.norma_origem for a in may28_lrf], ["LO 9322/2020"])
        self.assertEqual(may28_lrf[0].payload["regime"], "pos_lc173")
        self.assertFalse(may28_lrf[0].payload["viola_inciso_ii"])
        self.assertTrue(may28_lrf[0].payload["viola_incisos_iii_iv"])

        content, count = _render_module("LrfVerified", [asdict(a) for a in lrf])
        self.assertEqual(count, 4)
        self.assertIn("BrLaw.Evidencia.DespesaPessoalPeriodoEleitoralLrfConfere", content)
        self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", content)

        # Python validation rejects forged sanction formula, reduction, and same-URN baseline.
        base_dict = asdict(lrf[1])
        forged_formula = json.loads(json.dumps(base_dict))
        forged_formula["evidencias"][0]["trecho_exato"] = "aprovou a seguinte LEI"
        forged_formula["evidencias"][0]["fim"] = (
            forged_formula["evidencias"][0]["inicio"] + len(forged_formula["evidencias"][0]["trecho_exato"])
        )
        with self.assertRaises(ValueError):
            _render_module("LrfBadFormula", [forged_formula])

        forged_reduction = json.loads(json.dumps(base_dict))
        forged_reduction["evidencias"][2]["trecho_exato"] = "R$ 10.000,00"
        forged_reduction["evidencias"][2]["fim"] = (
            forged_reduction["evidencias"][2]["inicio"] + len("R$ 10.000,00")
        )
        forged_reduction["payload"]["valor_novo"] = 1000000
        with self.assertRaises(ValueError):
            _render_module("LrfBadReduction", [forged_reduction])

        forged_same_urn = json.loads(json.dumps(base_dict))
        forged_same_urn["evidencias"][3]["urn"] = forged_same_urn["evidencias"][2]["urn"]
        with self.assertRaises(ValueError):
            _render_module("LrfBadSameUrn", [forged_same_urn])

    def test_despesa_pessoal_periodo_eleitoral_lrf_tampering_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(self, "verify Lean kernel tampering for LRF art. 21")
        repo_root = Path(__file__).resolve().parent.parent
        fixtures = [
            (
                _make_meta(9311, "LO", "9311", "2016-07-15", ementa="Fixa subsídios do Prefeito."),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.000,00.\n"
                "Gabinete, em 15 de julho de 2016.\n",
            ),
            (
                _make_meta(9312, "LO", "9312", "2020-10-08", ementa="Define os subsídios do Prefeito."),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.535,60.\n"
                "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2021.\n"
                "Gabinete, em 08 de outubro de 2020.\n",
            ),
        ]
        achados, _ = _run_fixture(fixtures)
        lrf = next(a for a in achados if a.categoria == "despesa_pessoal_periodo_eleitoral_lrf")
        lrf.id = "LRF-00001"
        lrf.teorema = "lrf_00001"
        lrf_content, _ = _render_module("LrfKernelCheck", [asdict(lrf)])

        with tempfile.TemporaryDirectory() as tmp:
            good_file = Path(tmp) / "lrf_good.lean"
            good_file.write_text(lrf_content, encoding="utf-8")
            ok = subprocess.run([lake, "env", "lean", str(good_file)], cwd=repo_root, capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + "\n" + ok.stderr)

            for mut_name, repls in (
                ("forged_formula", [("sanciono a seguinte LEI", "aprovou a seguinte LEI")]),
                ("reduction_not_increase", [("R$ 26.535,60", "R$ 25.000,00"), (" 2653560 :=", " 2500000 :=")]),
                ("non_earlier_baseline", [('\\"data\\":\\"2016-07-15\\"', '\\"data\\":\\"2020-10-08\\"'), (" 20160715 ", " 20201008 ")]),
                ("mismatched_source", [("sourceId := 9312", "sourceId := 9999")]),
            ):
                with self.subTest(lrf_mutation=mut_name):
                    mut_code = lrf_content
                    for old_tok, new_tok in repls:
                        updated = mut_code.replace(old_tok, new_tok, 1)
                        self.assertNotEqual(updated, mut_code, f"Token {old_tok!r} not found")
                        mut_code = updated
                    mut_file = Path(tmp) / f"lrf_{mut_name}.lean"
                    mut_file.write_text(mut_code, encoding="utf-8")
                    mut_res = subprocess.run([lake, "env", "lean", str(mut_file)], cwd=repo_root, capture_output=True, text=True)
                    self.assertNotEqual(
                        mut_res.returncode,
                        0,
                        f"Tampered DespesaPessoalPeriodoEleitoralLrfConfere ({mut_name}) unexpectedly compiled",
                    )

    def test_delegacao_decreto_reserva_legal_verified_extraction_and_guardrails(self) -> None:
        positive_cases = [
            (
                "Art. 3º A fixação do valor e do procedimento para fiscalização e aplicação da multa serão definidos pelo Poder Executivo Municipal através de Decreto.",
                ("fixacaoMultaSemFaixa", "decreto", False),
            ),
            (
                "Art. 29 - As multas terão seus valores fixados através de decreto regulamentar, conforme a gravidade da infração.",
                ("fixacaoMultaSemFaixa", "decreto", False),
            ),
            (
                "§ 4° O Poder Executivo fica autorizado a estabelecer, por Decreto, redução sobre o ISSQN Fixo limitada a 20% (vinte por cento) do tributo.",
                ("reducaoTributaria", "decreto", False),
            ),
            (
                "Art. 20 A atualização do Anexo 11 e Anexo 111 - Tabela de Valores por m2 se fará através de Decreto do Executivo Municipal.",
                ("atualizacaoTabelaIptuSemIndice", "decreto", False),
            ),
            (
                "Art. 1º O Poder Executivo poderá fixar por Decreto o valor da multa.",
                ("fixacaoMultaSemFaixa", "decreto", False),
            ),
        ]
        for clause, expected in positive_cases:
            with self.subTest(positive_clause=clause):
                self.assertEqual(decode_delegation_clause_strict(clause), expected)

        guarded_cases = [
            (
                "Art. 2º A atualização monetária da Tabela de Valores por m² do IPTU será feita por Decreto, limitada ao INPC.",
                ("atualizacaoTabelaIptuSemIndice", "decreto", True),
            ),
            (
                "Art. 2º A atualização da Tabela de Valores do IPTU por Decreto observará o IPCA.",
                ("atualizacaoTabelaIptuSemIndice", "decreto", True),
            ),
            (
                "Art. 2º A atualização da Tabela de Valores do IPTU por Decreto observará o IGP-M.",
                ("atualizacaoTabelaIptuSemIndice", "decreto", True),
            ),
            (
                "Art. 5º O valor da multa será fixado por Decreto, observados o mínimo de 10 UFM e o máximo de 100 UFM.",
                ("fixacaoMultaSemFaixa", "decreto", True),
            ),
            (
                "Art. 5º O valor da multa será fixado por Decreto de 100 a 500 reais.",
                ("fixacaoMultaSemFaixa", "decreto", True),
            ),
            (
                "Art. 1º O valor da multa será fixado por Decreto entre 0,5% e 2,5% do valor da operação.",
                ("fixacaoMultaSemFaixa", "decreto", True),
            ),
            (
                "Art. 1º O valor da multa será fixado por Decreto de R$ 1.000,50 a R$ 5.000,00.",
                ("fixacaoMultaSemFaixa", "decreto", True),
            ),
        ]
        for clause, expected in guarded_cases:
            with self.subTest(guarded_clause=clause):
                self.assertEqual(decode_delegation_clause_strict(clause), expected)

        non_matches = [
            "",
            " Art. 3º O valor da multa será fixado por Decreto.",
            "Art. 4º Fica o Poder Executivo autorizado a regulamentar esta Lei por Decreto no prazo de 90 dias.",
            "Art. 3º Fica o Executivo autorizado a promover, por Decreto, a redução de dotações orçamentárias.",
            "I - 50% de desconto sobre a Taxa de Licença para microempresas definidas pelo Decreto nº 613.",
            "Art. 26. O Executivo editará Decreto atualizando o descritivo do anexo da Planta Genérica de Valores.",
            "Art. 1º É vedado ao Poder Executivo fixar por Decreto o valor da multa.",
            "Art. 1º É proibida a fixação por Decreto do valor da multa.",
            "Art. 1º O Poder Executivo não poderá fixar por Decreto o valor da multa.",
            "Art. 1º Não será concedida redução sobre o ISSQN por Decreto.",
        ]
        for clause in non_matches:
            with self.subTest(non_match=clause):
                self.assertIsNone(decode_delegation_clause_strict(clause))

        # End-to-end fixture across all 3 domains
        entries = [
            (
                _make_meta(9301, "LO", "9301", "2023-10-05", data_publicacao="2023-10-10"),
                "Art. 1º Obrigação.\nArt. 2º A fixação do valor da multa será definida por Decreto.\n",
            ),
            (
                _make_meta(9302, "LC", "9302", "2019-12-18", data_publicacao="2019-12-20"),
                "Art. 1º O Executivo fica autorizado a estabelecer, por Decreto, redução sobre o ISSQN Fixo até 20%.\n",
            ),
            (
                _make_meta(9303, "LO", "9303", "2020-04-23", data_publicacao="2020-04-24"),
                "Art. 1º Inclui imóveis na Planta Genérica de Valores.\n"
                "Art. 2º A atualização da Tabela de Valores por m² se fará através de Decreto do Executivo.\n",
            ),
            # Guardrail: fine law that fixes a legal range in the same article
            (
                _make_meta(9304, "LO", "9304", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º A infração sujeita o infrator à multa de 10 a 100 UFM.\n"
                "§ 1º O valor da multa será definido em Decreto conforme a gravidade.\n",
            ),
            # Guardrail: fine law that explicitly links to the article defining the legal range
            (
                _make_meta(9306, "LO", "9306", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º A infração sujeita o infrator à multa de 10 a 100 UFM.\n"
                "Art. 2º O valor da multa prevista no art. 1º será definido em Decreto conforme a gravidade.\n",
            ),
            # Guardrail: explicit prohibition of delegation must NOT emit a violation
            (
                _make_meta(9307, "LO", "9307", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º É vedado ao Poder Executivo fixar por Decreto o valor da multa.\n",
            ),
            # Mixed-offense positive case: unrelated fine range in Art. 1º must NOT suppress delegation in Art. 2º
            (
                _make_meta(9308, "LO", "9308", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º A obstrução de via pública sujeita o infrator à multa de 10 a 100 UFM.\n"
                "Art. 2º O Poder Executivo poderá fixar por Decreto o valor da multa por fraude.\n",
            ),
            # Mixed-inciso positive case: fine range in inciso I must NOT suppress unbounded delegation in inciso II
            (
                _make_meta(9309, "LO", "9309", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º São infrações administrativas:\n"
                "I - obstruir via pública, com multa de 10 a 100 UFM;\n"
                "II - fraudar licença, cujo valor da multa será fixado por Decreto.\n",
            ),
            # Guardrail: fractional percentage range bounds must NOT emit a violation
            (
                _make_meta(9311, "LO", "9311", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º O valor da multa será fixado por Decreto entre 0,5% e 2,5% do valor da operação.\n",
            ),
            # Cross-article paragraph mismatch: § 1º range must NOT suppress delegation referencing § 2º do art. 1º
            (
                _make_meta(9312, "LO", "9312", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º São infrações administrativas.\n"
                "§ 1º Obstruir via pública, com multa de 10 a 100 UFM.\n"
                "§ 2º Fraudar licença.\n"
                "Art. 2º O valor da multa pela infração prevista no § 2º do art. 1º será fixado por Decreto.\n",
            ),
            # Guardrail: cross-article paragraph match (§ 1º do art. 1º) DOES suppress delegation
            (
                _make_meta(9313, "LO", "9313", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º São infrações administrativas.\n"
                "§ 1º Obstruir via pública, com multa de 10 a 100 UFM.\n"
                "§ 2º Fraudar licença.\n"
                "Art. 2º O valor da multa pela infração prevista no § 1º do art. 1º será fixado por Decreto.\n",
            ),
            # Revoked range must NOT suppress delegation on surviving clause
            (
                _make_meta(9314, "LO", "9314", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º A infração sujeita o infrator à multa de 10 a 100 UFM. (Revogado)\n"
                "Art. 2º O valor da multa prevista no art. 1º será fixado por Decreto.\n",
            ),
            # Guardrail: enclosing paragraph heading (§ 2º) must not shadow attached suffix ref (art. 1º, § 1º)
            (
                _make_meta(9315, "LO", "9315", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º São infrações administrativas.\n"
                "§ 1º Obstruir via pública, com multa de 10 a 100 UFM.\n"
                "Art. 2º Disposições gerais.\n"
                "§ 2º A multa do art. 1º, § 1º, terá seu valor fixado por Decreto.\n",
            ),
            # Guardrail: enclosing paragraph heading (§ 2º) with prefix ref (§ 1º do art. 1º) also suppresses
            (
                _make_meta(9316, "LO", "9316", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º São infrações administrativas.\n"
                "§ 1º Obstruir via pública, com multa de 10 a 100 UFM.\n"
                "Art. 2º Disposições gerais.\n"
                "§ 2º A multa do § 1º do art. 1º terá seu valor fixado por Decreto.\n",
            ),
            # Guardrail: IPTU update with grouped thousands amount (R$ 1.000,00) keeps IPCA limit in clause
            (
                _make_meta(9317, "LO", "9317", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º A atualização da Tabela de Valores do IPTU por Decreto, sobre a base de R$ 1.000,00, fica limitada à variação do IPCA.\n",
            ),
            # Cross-article subdivision (§ 1º do art. 1º) must NOT leak into same-article § 1º range matching
            (
                _make_meta(9318, "LO", "9318", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º São infrações administrativas.\n"
                "§ 1º Fraudar licença.\n"
                "Art. 2º Infrações e multas.\n"
                "§ 1º Obstruir via pública, com multa de 10 a 100 UFM.\n"
                "§ 2º O valor da multa por fraude de licença prevista no § 1º do art. 1º será fixado por Decreto.\n",
            ),
            # Guardrail: IPTU update tied to official INPC index
            (
                _make_meta(9305, "LO", "9305", "2023-11-01", data_publicacao="2023-11-02"),
                "Art. 1º A atualização monetária da Tabela de Valores por m² se fará por Decreto, limitada ao INPC.\n",
            ),
        ]
        achados, _ = _run_fixture(entries)
        delegs = [a for a in achados if a.categoria == "delegacao_decreto_reserva_legal"]
        self.assertEqual(len(delegs), 8, f"Expected 8 delegation findings, got {delegs}")
        self.assertEqual(
            {a.norma_origem for a in delegs},
            {
                "LO 9301/2023",
                "LC 9302/2019",
                "LO 9303/2020",
                "LO 9308/2023",
                "LO 9309/2023",
                "LO 9312/2023",
                "LO 9314/2023",
                "LO 9318/2023",
            },
        )
        self.assertEqual(
            {a.payload["materia"] for a in delegs},
            {"fixacaoMultaSemFaixa", "reducaoTributaria", "atualizacaoTabelaIptuSemIndice"},
        )
        for finding in delegs:
            self.assertEqual(finding.extracao, "verificada_no_kernel")
            content, count = _render_module("DelegVerified", [asdict(finding)])
            self.assertEqual(count, 1)
            self.assertIn("BrLaw.Evidencia.DelegacaoDecretoReservaLegalConfere", content)
            self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", content)

        # Validation rejects forged quote (with INPC limit) and mismatched materia
        base_dict = asdict(delegs[0])
        forged_limit = json.loads(json.dumps(base_dict))
        forged_limit["evidencias"][0]["trecho_exato"] = (
            "Art. 2º O valor da multa será fixado por Decreto, respeitando o mínimo de 10 UFM."
        )
        forged_limit["evidencias"][0]["fim"] = (
            forged_limit["evidencias"][0]["inicio"] + len(forged_limit["evidencias"][0]["trecho_exato"])
        )
        with self.assertRaises(ValueError):
            _render_module("DelegBadLimit", [forged_limit])

        forged_materia = json.loads(json.dumps(base_dict))
        forged_materia["payload"]["materia"] = "reducaoTributaria"
        with self.assertRaises(ValueError):
            _render_module("DelegBadMateria", [forged_materia])

    def test_delegacao_decreto_reserva_legal_tampering_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(self, "verify Lean kernel proofs and tampering for delegacao_decreto_reserva_legal")
        repo_root = Path(__file__).resolve().parent.parent
        meta = _make_meta(9310, "LO", "9310", "2023-10-05", data_publicacao="2023-10-10")
        text = (
            "Art. 1º Obrigação.\n"
            "Art. 2º A fixação do valor da multa será definida pelo Poder Executivo através de Decreto.\n"
        )
        achados, _ = _run_fixture([(meta, text)])
        deleg = next(a for a in achados if a.categoria == "delegacao_decreto_reserva_legal")
        deleg.id = "DD-00001"
        deleg.teorema = "dd_00001"
        dd_content, _ = _render_module("DelegCheck", [asdict(deleg)])
        with tempfile.TemporaryDirectory() as tmp:
            dd_good = Path(tmp) / "deleg_good.lean"
            dd_good.write_text(dd_content, encoding="utf-8")
            dd_ok = subprocess.run([lake, "env", "lean", str(dd_good)], cwd=repo_root, capture_output=True, text=True)
            self.assertEqual(dd_ok.returncode, 0, dd_ok.stdout + "\n" + dd_ok.stderr)

            for mut_name, repls in (
                (
                    "procedural_regulation",
                    [(
                        "Art. 2º A fixação do valor da multa será definida pelo Poder Executivo através de Decreto.",
                        "Art. 2º O Poder Executivo regulamentará esta Lei por Decreto no prazo de 90 dias.",
                    )],
                ),
                (
                    "prohibited_delegation",
                    [(
                        "Art. 2º A fixação do valor da multa será definida pelo Poder Executivo através de Decreto.",
                        "Art. 2º É vedado ao Poder Executivo fixar por Decreto o valor da multa.",
                    )],
                ),
                (
                    "with_legal_range",
                    [(
                        "Art. 2º A fixação do valor da multa será definida pelo Poder Executivo através de Decreto.",
                        "Art. 2º A fixação do valor da multa será definida por Decreto entre o mínimo de 10 e máximo de 100 UFM.",
                    )],
                ),
                (
                    "fractional_percent_range",
                    [(
                        "Art. 2º A fixação do valor da multa será definida pelo Poder Executivo através de Decreto.",
                        "Art. 2º O valor da multa será fixado por Decreto entre 0,5% e 2,5% do valor da operação.",
                    )],
                ),
                (
                    "wrong_materia",
                    [("materia := .fixacaoMultaSemFaixa", "materia := .reducaoTributaria")],
                ),
                (
                    "limite_true",
                    [("possuiLimiteInflacaoOuFaixaLegal := false", "possuiLimiteInflacaoOuFaixaLegal := true")],
                ),
            ):
                with self.subTest(delegation_mutation=mut_name):
                    mut_code = dd_content
                    for old_tok, new_tok in repls:
                        updated = mut_code.replace(old_tok, new_tok, 1)
                        self.assertNotEqual(updated, mut_code, f"Token {old_tok!r} not found")
                        mut_code = updated
                    mut_file = Path(tmp) / f"deleg_{mut_name}.lean"
                    mut_file.write_text(mut_code, encoding="utf-8")
                    mut_res = subprocess.run([lake, "env", "lean", str(mut_file)], cwd=repo_root, capture_output=True, text=True)
                    self.assertNotEqual(
                        mut_res.returncode,
                        0,
                        f"Tampered DelegacaoDecretoReservaLegalConfere ({mut_name}) unexpectedly compiled",
                    )

    def test_comando_alterador_divergente_tampering_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(self, "verify Lean kernel proofs and tampering for comando_alterador_divergente")
        repo_root = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as tmp:
            # Divergent amending command positive + negative tampering controls under Lean kernel.
            cmd_meta = _make_meta(9203, "LC", "9203", "2025-05-10", data_publicacao="2025-05-11")
            cmd_text = (
                "Art. 1º O Art. 122 da Lei Complementar nº 154/2024 passa a vigorar com a seguinte alteração:\n"
                "“Art. 88. Ao ocupante do cargo fica assegurada a vantagem.”\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
            )
            cmd_achados, _ = _run_fixture([(cmd_meta, cmd_text)])
            cmd_f = next(a for a in cmd_achados if a.categoria == "comando_alterador_divergente")
            cmd_f.id = "CD-00001"
            cmd_f.teorema = "cd_00001"
            cd_content, _ = _render_module("CmdDivCheck", [asdict(cmd_f)])
            cd_good = Path(tmp) / "cmd_div_good.lean"
            cd_good.write_text(cd_content, encoding="utf-8")
            cd_ok = subprocess.run([lake, "env", "lean", str(cd_good)], cwd=repo_root, capture_output=True, text=True)
            self.assertEqual(cd_ok.returncode, 0, cd_ok.stdout + "\n" + cd_ok.stderr)

            for mut_name, repls in (
                ("equal_articles", [("“Art. 88.", "“Art. 122."), ("artTranscrito := 8800", "artTranscrito := 12200")]),
                ("plural_command", [("O Art. 122", "Os Arts. 122")]),
                ("insertion_anchor", [("O Art. 122", "Fica acrescido, após o Art. 122")]),
                ("missing_art_prefix", [("“Art. 88.", "“Art 88.")]),
                ("mismatched_art_transcrito", [("artTranscrito := 8800", "artTranscrito := 9900")]),
                (
                    "intervening_unquoted_art",
                    [("alteração:\\n“Art. 88.", "alteração:\\nArt. 2º Outro.\\n“Art. 88.")],
                ),
            ):
                with self.subTest(comando_alterador_mutation=mut_name):
                    mut_code = cd_content
                    for old_tok, new_tok in repls:
                        updated = mut_code.replace(old_tok, new_tok, 1)
                        self.assertNotEqual(updated, mut_code, f"Token {old_tok!r} not found")
                        mut_code = updated
                    mut_file = Path(tmp) / f"cmd_div_{mut_name}.lean"
                    mut_file.write_text(mut_code, encoding="utf-8")
                    mut_res = subprocess.run([lake, "env", "lean", str(mut_file)], cwd=repo_root, capture_output=True, text=True)
                    self.assertNotEqual(
                        mut_res.returncode,
                        0,
                        f"Tampered ComandoAlteradorDivergenteConfere ({mut_name}) unexpectedly compiled",
                    )

            # Real suffix mismatch with coupled en-dash compiles cleanly under Lean kernel.
            dash_meta = _make_meta(9204, "LC", "9204", "2025-05-12", data_publicacao="2025-05-13")
            dash_text = (
                "Art. 1º O art. 10-A da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n"
                "“Art. 10–B. Novo texto.”\n"
            )
            dash_achados, _ = _run_fixture([(dash_meta, dash_text)])
            dash_f = next(a for a in dash_achados if a.categoria == "comando_alterador_divergente")
            dash_f.id = "CD-00002"
            dash_f.teorema = "cd_00002"
            dash_content, _ = _render_module("CmdDivDashCheck", [asdict(dash_f)])
            dash_good = Path(tmp) / "cmd_div_dash_good.lean"
            dash_good.write_text(dash_content, encoding="utf-8")
            dash_ok = subprocess.run([lake, "env", "lean", str(dash_good)], cwd=repo_root, capture_output=True, text=True)
            self.assertEqual(dash_ok.returncode, 0, dash_ok.stdout + "\n" + dash_ok.stderr)

    def test_comando_alterador_divergente_extraction_validation_and_guards(self) -> None:
        # Positive cases: quoted, unquoted with OCR noise, coupled letter suffixes.
        pos_cases = [
            (
                "quoted_lc162_style",
                "Art. 17. Acrescenta o parágrafo único ao art. 257 da Lei Complementar nº 026, de 23 de dezembro de 2002, que passa a vigorar com a seguinte redação:\n"
                "“Art. 297. Parágrafo único. Texto alterado.”\n",
                25700,
                29700,
            ),
            (
                "unquoted_lc168_style",
                "Art. 1º O Art. 122, da Lei Complementar nº 154/2024 passa a vigorar com a seguinte alteração:\n"
                "fa)\n"
                "Art. 88. Ao ocupante do cargo fica assegurada a gratificação.\n"
                "”\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                12200,
                8800,
            ),
            (
                "coupled_suffix_mismatch",
                "Art. 1º O art. 10-A da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n"
                "“Art. 10-B. Novo texto.”\n",
                1001,
                1002,
            ),
            (
                "coupled_suffix_en_dash_mismatch",
                "Art. 1º O art. 10-A da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n"
                "“Art. 10–B. Novo texto.”\n",
                1001,
                1002,
            ),
            (
                "spaced_hyphen_not_suffix",
                "Art. 1º O art. 24 da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n"
                "“Art. 25 - A concessão será regulamentada.”\n",
                2400,
                2500,
            ),
        ]
        for name, text, exp_decl, exp_trans in pos_cases:
            with self.subTest(positive=name):
                meta = _make_meta(9301, "LC", "9301", "2025-05-01", data_publicacao="2025-05-02")
                achados, _ = _run_fixture([(meta, text)])
                hits = [a for a in achados if a.categoria == "comando_alterador_divergente"]
                self.assertEqual(len(hits), 1, f"{name}: got {hits}")
                self.assertEqual(hits[0].extracao, "verificada_no_kernel")
                self.assertEqual(hits[0].payload["art_comando"], exp_decl)
                self.assertEqual(hits[0].payload["art_transcrito"], exp_trans)
                content, count = _render_module("CmdDivPos", [asdict(hits[0])])
                self.assertEqual(count, 1)
                self.assertIn("BrLaw.Evidencia.ComandoAlteradorDivergenteConfere", content)
                self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", content)

        # Negative guardrails: must emit zero comando_alterador_divergente findings.
        neg_cases = [
            (
                "equal_articles",
                "Art. 1º O Art. 24 da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n"
                "“Art. 24 - A concessão será regulamentada.”\n",
            ),
            (
                "same_suffix_en_dash",
                "Art. 1º O art. 10-A da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n"
                "“Art. 10–A. Novo texto.”\n",
            ),
            (
                "same_suffix_em_dash",
                "Art. 1º O art. 10-A da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n"
                "“Art. 10—A. Novo texto.”\n",
            ),
            (
                "insertion_anchor_apos",
                "Art. 1º Fica acrescido, após o art. 10 da Lei nº 100/2020, o seguinte dispositivo, com a seguinte redação:\n"
                "“Art. 10-A. O benefício será concedido na forma do regulamento.”\n",
            ),
            (
                "insertion_anchor_antes",
                "Art. 1º Fica inserido, antes do art. 10 da Lei nº 100/2020, novo artigo com a seguinte redação:\n"
                "“Art. 9º-A. Novo texto.”\n",
            ),
            (
                "plural_command",
                "Art. 1º Os arts. 10 e 11 da Lei nº 100/2020 passam a vigorar com a seguinte redação:\n"
                "“Art. 11. Texto.”\n",
            ),
            (
                "structural_chapter_command",
                "Art. 1º O Capítulo II da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n"
                "“Art. 10. Texto.”\n",
            ),
            (
                "missing_art_dot_prefix",
                "Art. 7º Altera o art. 19 da Lei nº 100/2020, que passa a vigorar com a seguinte redação:\n"
                "“Art 197. Texto com OCR corrompido.”\n",
            ),
            (
                "next_unquoted_amending_article",
                "Art. 19. Altera o art. 275 da Lei nº 100/2020, que passa a vigorar com a seguinte redação:\n"
                "CA 27S. Texto ilegível.\n"
                "Art. 20. Ficam alterados outros dispositivos.\n",
            ),
            (
                "sentence_break_ocr_merged_articles",
                "Art. 2º Fica revogado o art. 6º da Lei nº 100/2020. Fica alterado o dispositivo seguinte, que passa a vigorar com a seguinte redação:\n"
                "“Art. 7º Novo texto.”\n",
            ),
            (
                "two_target_articles_in_command",
                "Art. 1º O art. 10 e o art. 11 da Lei nº 100/2020 passam a vigorar com a seguinte redação:\n"
                "“Art. 11. Texto.”\n",
            ),
            (
                "wrapped_article_list_newline_e",
                "Art. 1º Dá-se nova redação ao art. 10 e\n"
                "11 da Lei nº 100/2020, com a seguinte redação:\n"
                "“Art. 11. Novo texto.”\n",
            ),
            (
                "wrapped_article_list_newline_e_ordinal",
                "Art. 1º Dá-se nova redação ao art. 8º e\n"
                "9º da Lei nº 100/2020, com a seguinte redação:\n"
                "“Art. 9º. Novo texto.”\n",
            ),
            (
                "wrapped_article_list_newline_comma",
                "Art. 1º Dá-se nova redação ao art. 10,\n"
                "11 da Lei nº 100/2020, com a seguinte redação:\n"
                "“Art. 11. Novo texto.”\n",
            ),
            (
                "later_quotation_after_completed_quote_and_introducer",
                "Art. 1º O art. 10 da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n"
                "“Parágrafo único. Texto novo.”\n"
                "§ 1º Para fins de comparação, transcreve-se o seguinte dispositivo:\n"
                "“Art. 11. Texto anterior.”\n",
            ),
            (
                "later_quotation_after_completed_quote_only",
                "Art. 1º O art. 10 da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n"
                "“Parágrafo único. Texto novo.”\n"
                "“Art. 11. Outro texto.”\n",
            ),
            (
                "later_quotation_after_new_introducer",
                "Art. 1º O art. 10 da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n"
                "§ 1º Para fins de comparação, transcreve-se o seguinte dispositivo:\n"
                "“Art. 11. Texto anterior.”\n",
            ),
        ]
        for name, text in neg_cases:
            with self.subTest(negative=name):
                meta = _make_meta(9302, "LO", "9302", "2025-05-01", data_publicacao="2025-05-02")
                achados, _ = _run_fixture([(meta, text)])
                hits = [a for a in achados if a.categoria == "comando_alterador_divergente"]
                self.assertEqual(hits, [], f"{name}: unexpectedly emitted {hits}")

        # Python validation rejects tampered verified evidence.
        meta = _make_meta(9303, "LC", "9303", "2025-05-01", data_publicacao="2025-05-02")
        text = (
            "Art. 1º O Art. 122 da Lei Complementar nº 154/2024 passa a vigorar com a seguinte redação:\n"
            "“Art. 88. Novo texto.”\n"
        )
        achados, _ = _run_fixture([(meta, text)])
        base_dict = asdict(next(a for a in achados if a.categoria == "comando_alterador_divergente"))

        forged_equal = json.loads(json.dumps(base_dict))
        forged_equal["payload"]["art_transcrito"] = 12200
        with self.assertRaises(ValueError):
            _render_module("CmdDivBadEqual", [forged_equal])

        forged_plural = json.loads(json.dumps(base_dict))
        forged_plural["evidencias"][0]["trecho_exato"] = forged_plural["evidencias"][0]["trecho_exato"].replace("O Art. 122", "Os Arts. 122")
        forged_plural["evidencias"][0]["fim"] = (
            forged_plural["evidencias"][0]["inicio"] + len(forged_plural["evidencias"][0]["trecho_exato"])
        )
        with self.assertRaises(ValueError):
            _render_module("CmdDivBadPlural", [forged_plural])

        forged_trans = json.loads(json.dumps(base_dict))
        forged_trans["payload"]["art_transcrito"] = 9900
        with self.assertRaises(ValueError):
            _render_module("CmdDivBadTrans", [forged_trans])

        # Fallback non-verified generation uses RegraSobreDadosExtraidos + comandoDivergente.
        fallback = json.loads(json.dumps(base_dict))
        fallback["extracao"] = "nao_verificada"
        fb_content, fb_count = _render_module("CmdDivFallback", [fallback])
        self.assertEqual(fb_count, 1)
        self.assertIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", fb_content)
        self.assertIn("comandoDivergente", fb_content)


class TestSiteStaticAssetSplit(unittest.TestCase):
    """Focused tests for split static site assets, content hashing, and startup checks."""

    @staticmethod
    def _write_minimal_results(res_dir: Path, achados: list[dict], resumo: dict | None = None) -> None:
        res_dir.mkdir(parents=True, exist_ok=True)
        (res_dir / "achados.json").write_text(json.dumps(achados, ensure_ascii=False), encoding="utf-8")
        resumo_obj = resumo or {
            "normas_no_catalogo": 1,
            "normas_com_texto": 1,
            "normas_revogadas_detectadas": 0,
            "total_achados": len(achados),
            "revogadas": {},
        }
        (res_dir / "resumo.json").write_text(json.dumps(resumo_obj, ensure_ascii=False), encoding="utf-8")

    @staticmethod
    def _write_minimal_catalog(data_dir: Path, text: str = "Art. 1º Tributo municipal anual.\n") -> None:
        (data_dir / "txt").mkdir(parents=True, exist_ok=True)
        catalog = [
            {
                "source_id": 101,
                "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                "tipo_sigla": "LO",
                "numero": "100",
                "ano": 2020,
                "data": "2020-01-10",
                "ementa": "Dispõe sobre tributos municipais.",
                "assunto": "tributos",
                "url_norma": "https://example.org/norma/101",
                "url_pdf": "https://example.org/norma/101.pdf",
            }
        ]
        (data_dir / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False), encoding="utf-8")
        (data_dir / "txt" / "101.txt").write_text(text, encoding="utf-8")

    @staticmethod
    def _url_hash(url: str) -> str:
        m = re.search(r"\?v=([0-9a-f]{8})$", url)
        assert m is not None, f"missing ?v=<8hex> in {url!r}"
        return m.group(1)

    def test_static_asset_urls_hashes_determinism_and_independent_invalidation(self) -> None:
        import scripts.gen_site as gen_site_mod

        achado_v1 = [
            {
                "id": "MCR-00001",
                "categoria": "data_impossivel",
                "grau": "certo",
                "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                "norma_origem": "LO 100/2020",
                "url_origem": "https://example.org/norma/101",
                "detalhe": "Data impossível 31/04/2020",
                "trecho": "Art. 1º Prazo até 31 de abril de 2020.",
                "teorema": "thm_1",
            }
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            data_dir = root / "data"
            docs_a = root / "docs_a"
            docs_b = root / "docs_b"
            self._write_minimal_results(res_dir, achado_v1)
            self._write_minimal_catalog(data_dir)

            count_a = generate_site(res_dir, docs_a / "index.html", data_dir=data_dir)
            count_b = generate_site(res_dir, docs_b / "index.html", data_dir=data_dir)
            self.assertEqual(count_a, 1)
            self.assertEqual(count_b, 1)

            site_a = _load_generated_site(docs_a / "index.html")
            site_b = _load_generated_site(docs_b / "index.html")

            # Deterministic HTML and URLs across repeated runs
            self.assertEqual(site_a["html"], site_b["html"])
            self.assertEqual(site_a["asset_urls"], site_b["asset_urls"])

            # Shell structure: external stylesheet in <head>, ordered classic scripts at end of <body>, no inline payloads
            html = site_a["html"]
            self.assertNotIn("<style>", html)
            self.assertNotIn('<script id="law-data"', html)
            self.assertIsNone(re.search(r"<script(?:\s+type=\"text/javascript\")?>", html))
            self.assertTrue(site_a["styles_url"].startswith("./assets/styles.css?v="))
            self.assertTrue(site_a["data_url"].startswith("./assets/data.js?v="))
            self.assertTrue(site_a["app_url"].startswith("./assets/app.js?v="))
            self.assertLess(html.index(site_a["styles_url"]), html.index("</head>"))
            self.assertLess(html.index(site_a["data_url"]), html.index(site_a["app_url"]))
            self.assertLess(html.index(site_a["app_url"]), html.index("</body>"))

            # Exact sha256[:8] matches written bytes for every asset and lazy-fetch JSON
            for url in (site_a["styles_url"], site_a["data_url"], site_a["app_url"], site_a["asset_urls"]["laws"]):
                self.assertTrue(url.startswith("./"), url)
                path, version = _resolve_site_asset_path(docs_a / "index.html", url)
                expected = hashlib.sha256(path.read_bytes()).hexdigest()[:8]
                self.assertEqual(version, expected, url)
                self.assertEqual(self._url_hash(url), expected, url)
            self.assertTrue(site_a["asset_urls"]["txt"])
            self.assertTrue(site_a["asset_urls"]["search"])
            for group in ("txt", "search"):
                for url in site_a["asset_urls"][group].values():
                    self.assertTrue(url.startswith("./"), url)
                    path, version = _resolve_site_asset_path(docs_a / "index.html", url)
                    expected = hashlib.sha256(path.read_bytes()).hexdigest()[:8]
                    self.assertEqual(version, expected, url)
                    self.assertEqual(self._url_hash(url), expected, url)

            # Independent cache invalidation 1: editing only findings changes data.js hash only
            achado_v2 = [dict(achado_v1[0], detalhe="Data impossível atualizada")]
            self._write_minimal_results(res_dir, achado_v2)
            docs_data_changed = root / "docs_data_changed"
            generate_site(res_dir, docs_data_changed / "index.html", data_dir=data_dir)
            site_data_changed = _load_generated_site(docs_data_changed / "index.html")
            self.assertNotEqual(site_data_changed["data_url"], site_a["data_url"])
            self.assertEqual(site_data_changed["styles_url"], site_a["styles_url"])
            self.assertEqual(site_data_changed["app_url"], site_a["app_url"])
            self.assertEqual(site_data_changed["asset_urls"]["txt"], site_a["asset_urls"]["txt"])

            # Independent cache invalidation 2: editing only law text changes txt/search hashes, not styles/app
            self._write_minimal_results(res_dir, achado_v1)
            self._write_minimal_catalog(data_dir, text="Art. 1º Nova redação tributária municipal.\n")
            docs_txt_changed = root / "docs_txt_changed"
            generate_site(res_dir, docs_txt_changed / "index.html", data_dir=data_dir)
            site_txt_changed = _load_generated_site(docs_txt_changed / "index.html")
            self.assertNotEqual(site_txt_changed["asset_urls"]["txt"]["2020"], site_a["asset_urls"]["txt"]["2020"])
            self.assertNotEqual(site_txt_changed["asset_urls"]["search"], site_a["asset_urls"]["search"])
            self.assertEqual(site_txt_changed["styles_url"], site_a["styles_url"])
            self.assertEqual(site_txt_changed["app_url"], site_a["app_url"])

            # Independent cache invalidation 3: editing only styles.css or app.js changes only that asset's hash
            self._write_minimal_catalog(data_dir)
            site_copy = root / "site_src"
            shutil.copytree(gen_site_mod.SITE_ASSETS_DIR, site_copy)
            orig_styles = gen_site_mod.SITE_STYLES_PATH
            orig_app_js = gen_site_mod.SITE_APP_JS_PATH
            try:
                gen_site_mod.SITE_STYLES_PATH = site_copy / "styles.css"
                gen_site_mod.SITE_APP_JS_PATH = site_copy / "app.js"
                (site_copy / "styles.css").write_text(
                    (site_copy / "styles.css").read_text(encoding="utf-8") + "\n/* cache-test */\n",
                    encoding="utf-8",
                )
                docs_css_changed = root / "docs_css_changed"
                generate_site(res_dir, docs_css_changed / "index.html", data_dir=data_dir)
                site_css_changed = _load_generated_site(docs_css_changed / "index.html")
                self.assertNotEqual(site_css_changed["styles_url"], site_a["styles_url"])
                self.assertEqual(site_css_changed["data_url"], site_a["data_url"])
                self.assertEqual(site_css_changed["app_url"], site_a["app_url"])
                self.assertEqual(site_css_changed["asset_urls"], site_a["asset_urls"])

                (site_copy / "app.js").write_text(
                    (site_copy / "app.js").read_text(encoding="utf-8") + "\n// cache-test\n",
                    encoding="utf-8",
                )
                docs_app_changed = root / "docs_app_changed"
                generate_site(res_dir, docs_app_changed / "index.html", data_dir=data_dir)
                site_app_changed = _load_generated_site(docs_app_changed / "index.html")
                self.assertEqual(site_app_changed["styles_url"], site_css_changed["styles_url"])
                self.assertEqual(site_app_changed["data_url"], site_a["data_url"])
                self.assertNotEqual(site_app_changed["app_url"], site_a["app_url"])
                self.assertEqual(site_app_changed["asset_urls"], site_a["asset_urls"])
            finally:
                gen_site_mod.SITE_STYLES_PATH = orig_styles
                gen_site_mod.SITE_APP_JS_PATH = orig_app_js

    def test_missing_catalog_and_text_handling(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            self._write_minimal_results(res_dir, [])

            for label, data_dir in (("none", None), ("missing_catalog", root / "empty_data")):
                with self.subTest(mode=label):
                    if data_dir is not None:
                        data_dir.mkdir(parents=True, exist_ok=True)
                    docs_dir = root / f"docs_{label}"
                    count = generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)
                    self.assertEqual(count, 0)
                    site = _load_generated_site(docs_dir / "index.html")
                    self.assertEqual(site["asset_urls"], {"laws": "", "search": {}, "txt": {}})
                    self.assertFalse((docs_dir / "laws.json").exists())
                    self.assertFalse((docs_dir / "search").exists())
                    self.assertFalse((docs_dir / "txt").exists())

    def test_data_js_special_character_and_script_tag_round_trip(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        tricky_detail = 'Aspas "duplas", \'simples\', barra \\, quebra\nlinha, </script><!-- tag -->, acentuação çãé, sep\u2028\u2029.'
        achados = [
            {
                "id": "MCR-99999",
                "categoria": "data_impossivel",
                "grau": "certo",
                "norma_origem": "LO 1/2024",
                "detalhe": tricky_detail,
                "trecho": "</script><script>alert(1)</script>",
                "teorema": "thm_tricky",
            }
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            self._write_minimal_results(res_dir, achados)
            docs_dir = root / "docs"
            generate_site(res_dir, docs_dir / "index.html")
            site = _load_generated_site(docs_dir / "index.html")

            # data.js must be pure ASCII and contain no raw </script>
            site["data_js"].encode("ascii")
            self.assertNotIn("</script>", site["data_js"].lower())
            self.assertEqual(site["payload"]["rows"][0]["detalhe"], tricky_detail)
            self.assertEqual(site["payload"]["rows"][0]["trecho"], "</script><script>alert(1)</script>")

            probe = root / "probe_roundtrip.mjs"
            probe.write_text(
                f"""
import assert from "node:assert/strict";
import vm from "node:vm";

const ctx = vm.createContext({{}});
vm.runInContext({json.dumps(site["data_js"])}, ctx);
assert.equal(ctx.MCR_SITE_DATA.rows[0].detalhe, {json.dumps(tricky_detail)});
assert.equal(ctx.MCR_SITE_DATA.rows[0].trecho, "</script><script>alert(1)</script>");
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(probe)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)

    def test_app_js_missing_or_invalid_site_data_shows_startup_error(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            self._write_minimal_results(res_dir, [])
            docs_dir = root / "docs"
            generate_site(res_dir, docs_dir / "index.html")
            site = _load_generated_site(docs_dir / "index.html")

            probe = root / "probe_startup_error.mjs"
            probe.write_text(
                f"""
import assert from "node:assert/strict";
import vm from "node:vm";

const appJs = {json.dumps(site["app_js"])};
for (const badValue of [undefined, null, "broken", {{ rows: "not-an-array" }}]) {{
  const startupEl = {{ hidden: true, textContent: "" }};
  const sandbox = {{
    console,
    URLSearchParams,
    document: {{
      getElementById(id) {{
        if (id === "startup-error") return startupEl;
        return null;
      }},
      addEventListener() {{}},
    }},
    window: {{ addEventListener() {{}} }},
    location: {{ hash: "#inicio" }},
    history: {{ replaceState() {{}} }},
    setTimeout,
    clearTimeout,
  }};
  if (badValue !== undefined) sandbox.MCR_SITE_DATA = badValue;
  const ctx = vm.createContext(sandbox);
  assert.throws(() => vm.runInContext(appJs, ctx), /assets\\/data\\.js/);
  assert.equal(startupEl.hidden, false);
  assert.match(startupEl.textContent, /Não foi possível carregar os dados do painel/);
}}
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(probe)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)

    def test_modal_evidence_excerpt_formatting(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            evidencias = [
                {"tipo_fonte": "catalogo_sapl", "ponteiro_json": "/tipo_sigla", "trecho_exato": '"tipo_sigla":"LO"'},
                {"tipo_fonte": "catalogo_sapl", "ponteiro_json": "/numero", "trecho_exato": '"numero":"4767"'},
                {"tipo_fonte": "catalogo_sapl", "ponteiro_json": "/ano", "trecho_exato": '"ano":2015'},
                {"tipo_fonte": "catalogo_sapl", "ponteiro_json": "/data", "trecho_exato": '"data":"2015-06-25"'},
                {"tipo_fonte": "catalogo_sapl", "ponteiro_json": "/data_publicacao", "trecho_exato": '"data_publicacao":"2025-05-26"'},
                {"tipo_fonte": "catalogo_sapl", "ponteiro_json": "/source_id", "trecho_exato": '"source_id":1318'},
                {
                    "tipo_fonte": "catalogo_sapl",
                    "ponteiro_json": "/urn",
                    "trecho_exato": '"urn":"urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2011-08-31;4353"',
                },
                {"tipo_fonte": "catalogo_sapl", "ponteiro_json": "/materia_id", "trecho_exato": '"materia_id":9001'},
                {"tipo_fonte": "catalogo_sapl", "ponteiro_json": "/ementa", "trecho_exato": '"ementa":"Dispõe sobre \\"orçamento\\" municipal"'},
                {"tipo_fonte": "catalogo_sapl", "ponteiro_json": "/campo_extra", "trecho_exato": '"campo_extra":"valor"'},
                {"tipo_fonte": "catalogo_sapl", "ponteiro_json": "/constructor", "trecho_exato": '"constructor":"x"'},
                {"tipo_fonte": "catalogo_sapl", "ponteiro_json": "/data_publicacao", "trecho_exato": '"data_publicacao":null'},
                {"tipo_fonte": "catalogo_sapl", "ponteiro_json": "/ementa", "trecho_exato": '"ementa":"Texto truncado sem fechar'},
                {"tipo_fonte": "catalogo_sapl", "trecho_exato": "data=2020-01-10; publicacao=2020-01-05"},
                {"tipo_fonte": "votacao_sapl", "trecho_exato": '{"sim":8,"nao":4,"abstencao":0}'},
                {"tipo_fonte": "config_quorum", "trecho_exato": '{"total_cadeiras":13,"tipo":"maioria_absoluta"}'},
                {"tipo_fonte": "texto_extraido", "trecho_exato": "Art. 1º Fica revogada a Lei nº 123."},
            ]
            achados = [
                {
                    "id": "MCR-90001",
                    "categoria": "publicacao_anterior_sancao",
                    "grau": "certeza",
                    "norma_origem": "LO 4767/2015",
                    "url_origem": "https://sapl.example.org/norma/1318",
                    "norma_alvo": "LO 4767/2015",
                    "url_alvo": "https://sapl.example.org/norma/1318",
                    "ano_origem": 2015,
                    "topico": "administrativo",
                    "detalhe": "Evidências diversas para validar formatação de trechos no modal.",
                    "teorema": "achado_MCR_90001",
                    "evidencia": "kernel_verified",
                    "extracao": "verificada_no_kernel",
                    "evidencias": [
                        {
                            "papel": f"ev_{idx}",
                            "snapshot": "catalog.json",
                            "inicio": 0,
                            "fim": len(ev["trecho_exato"]),
                            "sha256": f"{idx:064x}",
                            **ev,
                        }
                        for idx, ev in enumerate(evidencias)
                    ],
                }
            ]
            self._write_minimal_results(res_dir, achados, {"normas_no_catalogo": 0, "normas_com_texto": 0, "total_achados": 1})
            docs_dir = root / "docs"
            generate_site(res_dir, docs_dir / "index.html")
            site = _load_generated_site(docs_dir / "index.html")

            probe = root / "probe_modal_excerpts.mjs"
            probe.write_text(
                f"""
import assert from "node:assert/strict";
import vm from "node:vm";

function makeNode(tagName = "DIV", id = "") {{
  const listeners = new Map();
  const attrs = new Map();
  const classes = new Set();
  const node = {{
    nodeType: 1,
    tagName: tagName.toUpperCase(),
    id,
    type: "",
    href: "",
    target: "",
    rel: "",
    title: "",
    className: "",
    hidden: false,
    open: false,
    disabled: false,
    value: "",
    style: {{}},
    dataset: {{}},
    children: [],
    _text: "",
    _html: "",
    get textContent() {{
      if (node.children.length) return node.children.map(c => c.textContent ?? "").join("");
      return node._text;
    }},
    set textContent(v) {{
      node.children = [];
      node._html = "";
      node._text = String(v ?? "");
    }},
    get innerHTML() {{ return node._html; }},
    set innerHTML(v) {{
      node.children = [];
      node._text = "";
      node._html = String(v ?? "");
    }},
    appendChild(child) {{
      if (child && child.nodeType === 11) {{
        for (const c of child.children) node.children.push(c);
        child.children = [];
        return child;
      }}
      node.children.push(child);
      return child;
    }},
    classList: {{
      toggle(name, force) {{
        if (force) classes.add(name);
        else classes.delete(name);
      }},
      contains(name) {{ return classes.has(name); }},
    }},
    addEventListener(type, fn) {{
      if (!listeners.has(type)) listeners.set(type, []);
      listeners.get(type).push(fn);
    }},
    dispatchEvent(type, ev = {{}}) {{
      for (const fn of listeners.get(type) || []) fn({{ currentTarget: node, ...ev }});
    }},
    contains() {{ return true; }},
    querySelectorAll() {{ return []; }},
    setAttribute(k, v) {{ attrs.set(k, String(v)); }},
    getAttribute(k) {{ return attrs.has(k) ? attrs.get(k) : null; }},
    removeAttribute(k) {{ attrs.delete(k); }},
    getBoundingClientRect() {{ return {{ width: 600 }}; }},
    blur() {{}},
    focus() {{}},
    scrollIntoView() {{}},
    showModal() {{ node.open = true; }},
    close() {{ node.open = false; }},
  }};
  return node;
}}

const elements = new Map();
function getEl(id) {{
  if (!elements.has(id)) elements.set(id, makeNode("DIV", id));
  return elements.get(id);
}}
getEl("site-assets").textContent = {json.dumps(site["asset_urls_raw"])};

const doc = {{
  activeElement: null,
  documentElement: {{ dataset: {{}} }},
  getElementById: getEl,
  createTextNode(text) {{ return {{ nodeType: 3, textContent: String(text ?? "") }}; }},
  createElement(tag) {{ return makeNode(tag); }},
  createDocumentFragment() {{
    return {{ nodeType: 11, children: [], appendChild(c) {{ this.children.push(c); return c; }} }};
  }},
  addEventListener() {{}},
}};

const sandbox = {{
  console,
  URLSearchParams,
  setTimeout,
  clearTimeout,
  location: {{ hash: "#achados" }},
  history: {{ replaceState() {{}} }},
  document: doc,
  window: {{
    matchMedia() {{ return {{ matches: true }}; }},
    addEventListener() {{}},
  }},
  fetch: async () => ({{ ok: false, status: 404, json: async () => ({{}}) }}),
}};

const ctx = vm.createContext(sandbox);
vm.runInContext({json.dumps(site["data_js"])}, ctx);
vm.runInContext({json.dumps(site["app_js"])}, ctx);

const fallbackBtn = makeNode("BUTTON");
fallbackBtn.className = "finding-row-link";
fallbackBtn.dataset.findingOnly = "MCR-90001";
fallbackBtn.dataset.rowIndex = "0";
fallbackBtn.closest = sel => (sel.includes("button[data-finding-only]") ? fallbackBtn : null);
getEl("tbody").dispatchEvent("click", {{
  button: 0, ctrlKey: false, metaKey: false, shiftKey: false, altKey: false, defaultPrevented: false,
  target: fallbackBtn, preventDefault() {{}},
}});
assert.equal(getEl("law-modal").open, true);

function findNodes(root, pred, out = []) {{
  if (pred(root)) out.push(root);
  for (const c of root.children || []) findNodes(c, pred, out);
  return out;
}}
const rendered = findNodes(
  getEl("modal-jump-list"),
  n => n.className === "modal-excerpt-quote"
).map(n => n.textContent);

assert.deepEqual(rendered, [
  "Tipo: LO",
  "Número: 4767",
  "Ano: 2015",
  "Data: 2015-06-25",
  "Data de publicação: 2025-05-26",
  "ID no SAPL: 1318",
  "URN: urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2011-08-31;4353",
  "ID da matéria: 9001",
  'Ementa: Dispõe sobre "orçamento" municipal',
  "Campo extra: valor",
  "Constructor: x",
  "Data de publicação: —",
  '"ementa":"Texto truncado sem fechar',
  "data=2020-01-10; publicacao=2020-01-05",
  '{{"sim":8,"nao":4,"abstencao":0}}',
  '{{"total_cadeiras":13,"tipo":"maioria_absoluta"}}',
  "“Art. 1º Fica revogada a Lei nº 123.”",
]);

// Raw trecho_exato in DATA remains untouched for hash/audit/search fidelity
assert.equal(ctx.MCR_SITE_DATA.rows[0].evidencias[0].trecho_exato, '"tipo_sigla":"LO"');
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(probe)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)


class TestSiteGenerationCache(unittest.TestCase):
    def _write_fixture(
        self,
        root: Path,
        *,
        catalog: list[dict] | None = None,
        texts: dict[int, str] | None = None,
        achados: list[dict] | None = None,
    ) -> tuple[Path, Path]:
        res_dir = root / "resultados"
        res_dir.mkdir(parents=True, exist_ok=True)
        achados_list = achados if achados is not None else []
        (res_dir / "achados.json").write_text(
            json.dumps(achados_list, ensure_ascii=False), encoding="utf-8"
        )
        (res_dir / "resumo.json").write_text(
            json.dumps(
                {
                    "normas_no_catalogo": len(catalog or []),
                    "normas_com_texto": len(texts or {}),
                    "total_achados": len(achados_list),
                    "por_categoria": {},
                    "por_grau": {},
                    "revogadas": {},
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        data_dir = root / "data" / "mcr"
        txt_dir = data_dir / "txt"
        txt_dir.mkdir(parents=True, exist_ok=True)
        if catalog is None:
            catalog = [
                {
                    "source_id": 101,
                    "tipo_sigla": "LO",
                    "numero": "10",
                    "ano": 2022,
                    "data": "2022-03-10",
                    "ementa": "Dispõe sobre orçamento municipal de saúde.",
                    "urn": "urn:lex:br;pr;mcr:municipal:lei:2022-03-10;10",
                    "url_norma": "https://example.test/norma/101",
                    "url_pdf": "https://example.test/pdf/101.pdf",
                },
                {
                    "source_id": 102,
                    "tipo_sigla": "LO",
                    "numero": "20",
                    "ano": 2023,
                    "data": "2023-05-15",
                    "ementa": "Institui programa de educação ambiental.",
                    "urn": "urn:lex:br;pr;mcr:municipal:lei:2023-05-15;20",
                    "url_norma": "https://example.test/norma/102",
                    "url_pdf": "https://example.test/pdf/102.pdf",
                },
            ]
        if texts is None:
            texts = {
                101: "Art. 1º Fica aberto crédito suplementar para saúde municipal.\n",
                102: "Art. 1º Fica instituído o programa de reciclagem escolar.\n",
            }
        (data_dir / "catalog.json").write_text(
            json.dumps(catalog, ensure_ascii=False), encoding="utf-8"
        )
        for sid, content in texts.items():
            (txt_dir / f"{sid}.txt").write_text(content, encoding="utf-8")
        return res_dir, data_dir

    def _snapshot_tree(self, docs_dir: Path) -> dict[str, bytes]:
        return {
            p.relative_to(docs_dir).as_posix(): p.read_bytes()
            for p in sorted(docs_dir.rglob("*"))
            if p.is_file()
        }

    def test_cold_vs_warm_byte_exact_and_cache_location(self) -> None:
        import scripts.gen_site as gen_site_mod

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir, data_dir = self._write_fixture(root)
            docs_nocache = root / "docs_nocache"
            docs_cached = root / "docs_cached"

            generate_site(res_dir, docs_nocache / "index.html", data_dir=data_dir, use_cache=False)
            self.assertFalse((data_dir / gen_site_mod.CACHE_FILENAME).exists())

            generate_site(res_dir, docs_cached / "index.html", data_dir=data_dir, use_cache=True)
            cache_file = data_dir / gen_site_mod.CACHE_FILENAME
            self.assertTrue(cache_file.exists())
            self.assertFalse((docs_cached / gen_site_mod.CACHE_FILENAME).exists())

            cold_snap = self._snapshot_tree(docs_cached)
            self.assertEqual(cold_snap, self._snapshot_tree(docs_nocache))

            # Push txt mtimes back >2s so warm run exercises stat-only fast path (no re-scoring).
            old_ts = time.time() - 10
            for txt_file in (data_dir / "txt").glob("*.txt"):
                os.utime(txt_file, (old_ts, old_ts))
            generate_site(res_dir, docs_cached / "index.html", data_dir=data_dir, use_cache=True)

            with mock.patch.object(
                gen_site_mod,
                "score_text_quality",
                side_effect=AssertionError("warm run should not re-score unchanged texts"),
            ):
                generate_site(res_dir, docs_cached / "index.html", data_dir=data_dir, use_cache=True)

            self.assertEqual(cold_snap, self._snapshot_tree(docs_cached))

            # Missing catalog must never create cache DB.
            missing_data = root / "no_catalog"
            generate_site(res_dir, root / "docs_missing" / "index.html", data_dir=missing_data)
            self.assertFalse((missing_data / gen_site_mod.CACHE_FILENAME).exists())

    def test_racy_same_second_same_length_txt_edit_invalidates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir, data_dir = self._write_fixture(root)
            docs_dir = root / "docs"
            txt_path = data_dir / "txt" / "101.txt"
            original = "Art. 1º Palavra alfa1234 para teste de cache.\n"
            edited = "Art. 1º Palavra beta5678 para teste de cache.\n"
            self.assertEqual(len(original.encode("utf-8")), len(edited.encode("utf-8")))
            txt_path.write_text(original, encoding="utf-8")

            generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)
            st_before = txt_path.stat()
            txt_path.write_text(edited, encoding="utf-8")
            # Force identical mtime_ns within the current second to exercise the racy-clean guard.
            os.utime(txt_path, ns=(st_before.st_atime_ns, st_before.st_mtime_ns))

            generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)
            year_txt = json.loads((docs_dir / "txt" / "2022.json").read_text(encoding="utf-8"))
            self.assertEqual(year_txt["101"], edited)

            # Search shards must contain beta5678 and no longer contain alfa1234.
            all_tokens: dict[str, list[int]] = {}
            for shard in (docs_dir / "search").glob("*.json"):
                all_tokens.update(json.loads(shard.read_text(encoding="utf-8")))
            self.assertIn("beta5678", all_tokens)
            self.assertNotIn("alfa1234", all_tokens)

    def test_deleting_txt_removes_orphan_year_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir, data_dir = self._write_fixture(root)
            docs_dir = root / "docs"
            generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)
            self.assertTrue((docs_dir / "txt" / "2022.json").exists())
            self.assertTrue((docs_dir / "txt" / "2023.json").exists())

            (data_dir / "txt" / "101.txt").unlink()
            generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)
            self.assertFalse((docs_dir / "txt" / "2022.json").exists())
            self.assertTrue((docs_dir / "txt" / "2023.json").exists())

            laws = {row["id"]: row for row in json.loads((docs_dir / "laws.json").read_text(encoding="utf-8"))}
            self.assertEqual(laws[101]["x"], 0)
            self.assertEqual(laws[102]["x"], 1)

    def test_catalog_metadata_and_year_move_invalidation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir, data_dir = self._write_fixture(root)
            docs_dir = root / "docs"
            generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)
            self.assertTrue((docs_dir / "txt" / "2022.json").exists())

            catalog = json.loads((data_dir / "catalog.json").read_text(encoding="utf-8"))
            catalog[0]["ano"] = 2024
            catalog[0]["numero"] = "999"
            catalog[0]["ementa"] = "Altera tributação e imposto predial exclusivo999."
            (data_dir / "catalog.json").write_text(
                json.dumps(catalog, ensure_ascii=False), encoding="utf-8"
            )

            generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)
            self.assertFalse((docs_dir / "txt" / "2022.json").exists())
            self.assertTrue((docs_dir / "txt" / "2024.json").exists())
            txt_2024 = json.loads((docs_dir / "txt" / "2024.json").read_text(encoding="utf-8"))
            self.assertIn("101", txt_2024)

            all_tokens: dict[str, list[int]] = {}
            for shard in (docs_dir / "search").glob("*.json"):
                all_tokens.update(json.loads(shard.read_text(encoding="utf-8")))
            self.assertIn("exclusivo999", all_tokens)
            self.assertIn("999", all_tokens)

    def test_resultados_change_updates_laws_and_data_js_without_rescoring(self) -> None:
        import scripts.gen_site as gen_site_mod

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir, data_dir = self._write_fixture(root)
            docs_dir = root / "docs"
            old_ts = time.time() - 10
            for txt_file in (data_dir / "txt").glob("*.txt"):
                os.utime(txt_file, (old_ts, old_ts))

            generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)

            achados = [
                {
                    "id": "MCR-1",
                    "categoria": "data_impossivel",
                    "grau": "certo",
                    "norma_origem": "LO 10/2022",
                    "urn_origem": "urn:lex:br;pr;mcr:municipal:lei:2022-03-10;10",
                    "url_origem": "https://example.test/norma/101",
                    "detalhe": "Data inválida.",
                    "trecho": "31 de novembro",
                    "teorema": "thm_1",
                }
            ]
            (res_dir / "achados.json").write_text(
                json.dumps(achados, ensure_ascii=False), encoding="utf-8"
            )

            with mock.patch.object(
                gen_site_mod,
                "score_text_quality",
                side_effect=AssertionError("resultados change should not re-score texts"),
            ):
                count = generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)
            self.assertEqual(count, 1)

            laws = {row["id"]: row for row in json.loads((docs_dir / "laws.json").read_text(encoding="utf-8"))}
            self.assertEqual(laws[101]["f"], 1)
            self.assertEqual(laws[102]["f"], 0)
            site = _load_generated_site(docs_dir / "index.html")
            self.assertEqual(len(site["payload"]["rows"]), 1)

    def test_code_sig_change_and_corrupt_sqlite_fallback(self) -> None:
        import scripts.gen_site as gen_site_mod

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir, data_dir = self._write_fixture(root)
            docs_dir = root / "docs"
            old_ts = time.time() - 10
            for txt_file in (data_dir / "txt").glob("*.txt"):
                os.utime(txt_file, (old_ts, old_ts))

            generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)
            expected = self._snapshot_tree(docs_dir)

            # Schema version bump forces full recompute.
            calls = 0
            orig_score = gen_site_mod.score_text_quality

            def counting_score(text: str | None) -> dict:
                nonlocal calls
                calls += 1
                return orig_score(text)

            with (
                mock.patch.object(gen_site_mod, "CACHE_SCHEMA_VERSION", gen_site_mod.CACHE_SCHEMA_VERSION + 1),
                mock.patch.object(gen_site_mod, "score_text_quality", side_effect=counting_score),
            ):
                generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)
            self.assertEqual(calls, 2)
            self.assertEqual(self._snapshot_tree(docs_dir), expected)

            # Corrupt SQLite file recovers cleanly without raising.
            cache_file = data_dir / gen_site_mod.CACHE_FILENAME
            cache_file.write_bytes(b"not a valid sqlite database header")
            generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)
            self.assertEqual(self._snapshot_tree(docs_dir), expected)

    def test_manual_output_delete_or_edit_auto_heals(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir, data_dir = self._write_fixture(root)
            docs_dir = root / "docs"
            generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)
            expected = self._snapshot_tree(docs_dir)

            (docs_dir / "txt" / "2022.json").unlink()
            (docs_dir / "search" / "00.json").write_text('{"corrupt":true}', encoding="utf-8")

            generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)
            self.assertEqual(self._snapshot_tree(docs_dir), expected)

    def test_two_output_dirs_share_one_data_dir_cache(self) -> None:
        import scripts.gen_site as gen_site_mod

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir, data_dir = self._write_fixture(root)
            old_ts = time.time() - 10
            for txt_file in (data_dir / "txt").glob("*.txt"):
                os.utime(txt_file, (old_ts, old_ts))

            docs_a = root / "docs_a"
            docs_b = root / "docs_b"
            generate_site(res_dir, docs_a / "index.html", data_dir=data_dir)

            with mock.patch.object(
                gen_site_mod,
                "score_text_quality",
                side_effect=AssertionError("second out_dir should reuse cached scores"),
            ):
                generate_site(res_dir, docs_b / "index.html", data_dir=data_dir)

            self.assertEqual(self._snapshot_tree(docs_a), self._snapshot_tree(docs_b))

            # Edit law 101, rebuild docs_a (updates shared laws cache), then rebuild docs_b.
            # docs_b must refresh its search shards even though laws rows are already clean.
            txt_101 = data_dir / "txt" / "101.txt"
            txt_101.write_text(
                "Art. 1º Fica instituído o programa beta5678 municipal.\n" * 6,
                encoding="utf-8",
            )
            os.utime(txt_101, (old_ts + 5, old_ts + 5))

            generate_site(res_dir, docs_a / "index.html", data_dir=data_dir)
            generate_site(res_dir, docs_b / "index.html", data_dir=data_dir)

            docs_ref = root / "docs_ref"
            generate_site(res_dir, docs_ref / "index.html", data_dir=data_dir, use_cache=False)

            ref_tree = self._snapshot_tree(docs_ref)
            self.assertEqual(self._snapshot_tree(docs_a), ref_tree)
            self.assertEqual(self._snapshot_tree(docs_b), ref_tree)

            b_search_blob = b"".join(
                (docs_b / "search" / f"{i:02x}.json").read_bytes()
                for i in range(gen_site_mod.SEARCH_SHARDS)
            )
            self.assertIn(b"beta5678", b_search_blob)
            self.assertNotIn(b"alfa1234", b_search_blob)

    def test_locked_cache_falls_back_without_replacing_db_file(self) -> None:
        import sqlite3
        import scripts.gen_site as gen_site_mod

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir, data_dir = self._write_fixture(root)
            docs_dir = root / "docs"
            generate_site(res_dir, docs_dir / "index.html", data_dir=data_dir)

            cache_path = data_dir / gen_site_mod.CACHE_FILENAME
            orig_ino = cache_path.stat().st_ino

            docs_ref = root / "docs_ref"
            generate_site(res_dir, docs_ref / "index.html", data_dir=data_dir, use_cache=False)
            expected = self._snapshot_tree(docs_ref)

            blocker = sqlite3.connect(str(cache_path), isolation_level=None)
            try:
                blocker.execute("BEGIN EXCLUSIVE")
                with mock.patch.object(gen_site_mod, "_CACHE_CONNECT_TIMEOUT", 0.05):
                    docs_locked = root / "docs_locked"
                    generate_site(res_dir, docs_locked / "index.html", data_dir=data_dir)
                self.assertEqual(self._snapshot_tree(docs_locked), expected)
                self.assertEqual(cache_path.stat().st_ino, orig_ino)
            finally:
                blocker.execute("ROLLBACK")
                blocker.close()

    def test_cli_no_cache_flag_passes_use_cache_false(self) -> None:
        import scripts.gen_site as gen_site_mod

        with mock.patch.object(gen_site_mod, "generate_site", return_value=0) as mocked:
            gen_site_mod.main(["--no-cache"])
            self.assertEqual(mocked.call_count, 1)
            self.assertIs(mocked.call_args.kwargs["use_cache"], False)

        with mock.patch.object(gen_site_mod, "generate_site", return_value=0) as mocked:
            gen_site_mod.main([])
            self.assertEqual(mocked.call_count, 1)
            self.assertIs(mocked.call_args.kwargs["use_cache"], True)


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


class TestColisaoNormativaSimultanea(unittest.TestCase):
    def test_mcr_chapter_collision_out_of_catalog_and_ocr_normalization(self) -> None:
        m_lo = _make_meta(10352, "LO", "5251", "2021-06-29", data_publicacao="2021-06-29")
        m_lc = _make_meta(10353, "LC", "129", "2021-06-29", data_publicacao="2021-06-29")
        txt_lo = (
            "LEI nº 5.251, DE 29 DE JUNHO DE 2021\n"
            "Art. 1º Fica alterado o Livro Segundo, Título Il, Capítulo Ill, da Lei\n"
            "Complementar nº 026/2002, que passa a vigorar com a seguinte redação:\n"
            "Art. 2º Fica acrescido o inciso V, ao art. 117, da Lei Complementar\n"
            "Municipal nº 026/2002, com a seguinte redação:\n"
            "Art. 3º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        txt_lc = (
            "LEI COMPLEMENTAR nº 129, DE 29 DE JUNHO DE 2021\n"
            "Art. 1º Fica alterado o Livro Segundo, Título II, Capítulo III, da Lei\n"
            "Complementar nº 026/2002, que passa a vigorar com a seguinte redação:\n"
            "Art. 2º Fica acrescido o inciso V, ao art. 117, da Lei Complementar\n"
            "Municipal nº 026/2002, com a seguinte redação:\n"
            "Art. 3º Esta Lei Complementar entra em vigor na data de sua publicação.\n"
        )
        achados, _ = _run_fixture([(m_lo, txt_lo), (m_lc, txt_lc)])
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(len(hits), 1)
        hit = hits[0]
        self.assertEqual(hit.norma_origem, "LO 5251/2021")
        self.assertEqual(hit.norma_alvo, "LC 26/2002")
        self.assertEqual(hit.payload["modo"], "mesma_data")
        self.assertEqual(hit.payload["a"]["data_vigencia"], 20210629)
        self.assertEqual(hit.payload["b"]["data_vigencia"], 20210629)
        self.assertEqual(hit.payload["a"]["dispositivo"], "livro.2:titulo.II:capitulo.III")
        self.assertIn("art.117:inc.V", hit.detalhe)

    def test_same_sanction_different_publication_dates_is_sequential_not_collision(self) -> None:
        base = _make_meta(10, "LC", "10", "2010-01-01", data_publicacao="2010-01-02")
        m_a = _make_meta(10352, "LO", "5251", "2021-06-29", data_publicacao="2021-06-29")
        m_b = _make_meta(10353, "LC", "129", "2021-06-29", data_publicacao="2021-06-30")
        txt_a = (
            "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        txt_b = (
            "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n"
        )
        achados, _ = _run_fixture([(base, "Art. 10. Base.\n"), (m_a, txt_a), (m_b, txt_b)])
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(hits, [])

    def test_unestablished_commencement_is_skipped(self) -> None:
        base = _make_meta(10, "LC", "10", "2010-01-01", data_publicacao="2010-01-02")
        m_a = _make_meta(200, "LC", "200", "2021-06-29", data_publicacao="2021-06-29")
        m_b = _make_meta(201, "LC", "201", "2021-06-29", data_publicacao="2021-06-29")
        # No commencement clause -> cannot establish effective date -> must skip
        txt = "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
        achados, _ = _run_fixture([(base, "Art. 10. Base.\n"), (m_a, txt), (m_b, txt)])
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(hits, [])

    def test_semicolon_exception_in_commencement_clause_is_rejected(self) -> None:
        base = _make_meta(10, "LC", "10", "2010-01-01", data_publicacao="2010-01-02")
        m_a = _make_meta(210, "LC", "210", "2021-06-29", data_publicacao="2021-06-29")
        m_b = _make_meta(211, "LC", "211", "2021-06-29", data_publicacao="2021-06-29")
        txt_a = (
            "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação; "
            "exceto o art. 1º, que entra em vigor em 1º de julho de 2021.\n"
        )
        txt_b = (
            "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n"
        )
        achados, _ = _run_fixture([(base, "Art. 10. Base.\n"), (m_a, txt_a), (m_b, txt_b)])
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(hits, [])

    def test_disjoint_plural_child_lists_do_not_collapse_to_parent(self) -> None:
        base = _make_meta(10, "LC", "10", "2010-01-01", data_publicacao="2010-01-02")
        m_a = _make_meta(300, "LC", "300", "2021-06-29", data_publicacao="2021-06-29")
        m_b = _make_meta(301, "LC", "301", "2021-06-29", data_publicacao="2021-06-29")
        txt_a = (
            "Art. 1º Ficam alteradas as alíneas a e b do inciso III do art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 2º Ficam alterados os incisos I e II do § 1º do art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 3º Esta Lei Complementar entra em vigor na data de sua publicação.\n"
        )
        txt_b = (
            "Art. 1º Ficam alteradas as alíneas c e d do inciso III do art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 2º Ficam alterados os incisos III e IV do § 1º do art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 3º Esta Lei Complementar entra em vigor na data de sua publicação.\n"
        )
        achados, _ = _run_fixture([(base, "Art. 10. Base.\n"), (m_a, txt_a), (m_b, txt_b)])
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(hits, [])

    def test_guardrails_passive_notes_generic_clauses_and_distinct_levels(self) -> None:
        base = _make_meta(10, "LC", "10", "2010-01-01", data_publicacao="2010-01-02")
        m1 = _make_meta(100, "LO", "100", "2021-06-29", data_publicacao="2021-06-29")
        m2 = _make_meta(101, "LO", "101", "2021-06-29", data_publicacao="2021-06-29")
        txt1 = (
            "Art. 1º Conforme redação alterada pela Lei Complementar nº 10/2010.\n"
            "Art. 2º Fica autorizado a alterar, no que couber, a Lei Complementar nº 10/2010.\n"
            "Art. 3º Fica alterado o caput do art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 4º Fica revogado o inciso III do art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 5º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        txt2 = (
            "Art. 1º Conforme redação alterada pela Lei Complementar nº 10/2010.\n"
            "Art. 2º Fica autorizado a alterar, no que couber, a Lei Complementar nº 10/2010.\n"
            "Art. 3º Fica alterado o art. 11 da Lei Complementar nº 10/2010.\n"
            "Art. 4º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        achados, _ = _run_fixture([(base, "Art. 10. Base.\nArt. 11. Base.\n"), (m1, txt1), (m2, txt2)])
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(hits, [])

    def test_colisao_normativa_simultanea_lean_kernel_check(self) -> None:
        lake = _require_lean_fixture_lake(self, "verify colisao_normativa_simultanea under Lean")
        base = _make_meta(42, "LC", "26", "2002-12-19", data_publicacao="2002-12-20")
        m_lo = _make_meta(10352, "LO", "5251", "2021-06-29", data_publicacao="2021-06-29")
        m_lc = _make_meta(10353, "LC", "129", "2021-06-29", data_publicacao="2021-06-29")
        m_self = _make_meta(10354, "LC", "130", "2021-07-05", data_publicacao="2021-07-06")
        achados, _ = _run_fixture([
            (base, "Art. 10. Base.\n"),
            (
                m_lo,
                "Art. 1º Fica alterado o Capítulo III da Lei Complementar nº 26/2002.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
            ),
            (
                m_lc,
                "Art. 1º Fica alterado o Capítulo III da Lei Complementar nº 26/2002.\n"
                "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
            ),
            (
                m_self,
                "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 26/2002.\n"
                "Art. 2º Fica revogado o art. 10 da Lei Complementar nº 26/2002.\n",
            ),
        ])
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(len(hits), 2)
        items = [asdict(h) for h in hits]
        content, count = _render_module("ColisaoFixture", items)
        self.assertEqual(count, 2)
        self.assertIn("BrLaw.Regras.colisaoMesmaData", content)
        self.assertIn("BrLaw.Regras.autocontradicaoMesmoAto", content)

        repo_root = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as tmp:
            shard = Path(tmp) / "ColisaoFixture.lean"
            shard.write_text(content, encoding="utf-8")
            res = subprocess.run(
                [lake, "env", "lean", str(shard)],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + "\n" + res.stderr)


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

    def test_remissao_dispositivo_duplicado_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(self, "verify Lean kernel proofs for remissao_dispositivo_duplicado")
        repo_root = Path(__file__).resolve().parent.parent

        # 1) Short internal explicit
        m_int = _make_meta(8401, "LO", "401", "2024-06-15", data_publicacao="2024-06-16")
        t_int = (
            "Art. 1º Aplica-se o art. 2º desta Lei.\n"
            "Art. 2º Primeira regra.\n"
            "Art. 2º Segunda regra.\n"
        )
        # 2) External cross-law
        m_ext_tgt = _make_meta(8402, "LO", "402", "2010-05-10", data_publicacao="2010-05-11")
        t_ext_tgt = (
            "Art. 1º Base.\n"
            "Art. 2º Caput:\n"
            "I - primeiro inciso A;\n"
            "I - primeiro inciso B.\n"
        )
        m_ext_src = _make_meta(8403, "LO", "403", "2024-06-15", data_publicacao="2024-06-16")
        t_ext_src = "Art. 1º Aplica-se o inciso I do art. 2º da Lei nº 402/2010.\n"
        # 3) Chunked (> 192 UTF-8 bytes) target recorte
        filler = "Texto administrativo extenso para forçar divisão em partes no recorte estrutural. " * 4
        m_chunk = _make_meta(8404, "LO", "404", "2024-06-15", data_publicacao="2024-06-16")
        t_chunk = (
            "Art. 1º Aplica-se o § 1º do art. 2º desta Lei.\n"
            f"Art. 2º {filler}\n"
            f"§ 1º {filler}\n"
            f"§ 1º {filler}\n"
        )

        achados, _ = _run_fixture(
            [
                (m_int, t_int),
                (m_ext_tgt, t_ext_tgt),
                (m_ext_src, t_ext_src),
                (m_chunk, t_chunk),
            ]
        )
        items = [asdict(a) for a in achados if a.categoria == "remissao_dispositivo_duplicado"]
        self.assertEqual(len(items), 3)
        for idx, it in enumerate(items, 1):
            it["id"] = f"RD-{idx:05d}"
            it["teorema"] = f"rd_{idx:05d}"

        content, count = _render_module("RemissaoDupKernelCheck", items)
        self.assertEqual(count, 3)
        self.assertIn("remissaoDispositivoDuplicadoConfere_of_partes", content)

        with tempfile.TemporaryDirectory() as tmp:
            good_file = Path(tmp) / "remissao_dup_good.lean"
            good_file.write_text(content, encoding="utf-8")
            ok = subprocess.run([lake, "env", "lean", str(good_file)], cwd=repo_root, capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + "\n" + ok.stderr)

            # Prove negations directly with `decide +kernel` for mutated witnesses.
            neg_lean = """import BrLaw.Evidencia

namespace BrLaw.TestNegRemissaoDup

private def citOk : BrLaw.Evidencia.FonteTrecho := {
  papel := "remissao_origem"
  tipoFonte := .textoExtraido
  urn := "urn:lex:br;pr;mcr:lei:2024;401"
  sourceId := 8401
  snapshot := "txt/8401.txt"
  sha256 := "abc"
  trechoExato := "art. 2º desta Lei"
  inicio := 0
  fim := 17
  linhaInicio := 1
  linhaFim := 1
  ponteiroJson := ""
}

private def alvoOk : BrLaw.Evidencia.FonteTrecho := {
  papel := "recorte_estrutural"
  tipoFonte := .textoExtraido
  urn := "urn:lex:br;pr;mcr:lei:2024;401"
  sourceId := 8401
  snapshot := "txt/8401.txt"
  sha256 := "abc"
  trechoExato := "Art. 2º Primeira regra.\\nArt. 2º Segunda regra."
  inicio := 0
  fim := 47
  linhaInicio := 2
  linhaFim := 3
  ponteiroJson := ""
}

private def alvoCrossParent : BrLaw.Evidencia.FonteTrecho := {
  alvoOk with
  trechoExato := "Art. 2º Um.\\n§ 1º A.\\nArt. 3º Dois.\\n§ 1º B."
}

private def citPar : BrLaw.Evidencia.FonteTrecho := {
  citOk with
  trechoExato := "§ 1º do art. 2º desta Lei"
}

private def alvoWrongSid : BrLaw.Evidencia.FonteTrecho := {
  alvoOk with sourceId := 9999
}

-- 1) Wrong target designator / suffix (200 -> 201 = Art. 2º-A)
theorem neg_wrong_designator :
    ¬ BrLaw.Evidencia.RemissaoDispositivoDuplicadoConfere
        citOk alvoOk .internaExplicita { artigo := 201, paragrafo := 0, inciso := 0, alinea := 0 } 0 1 := by
  decide +kernel

-- 2) Wrong second head position
theorem neg_wrong_pos2 :
    ¬ BrLaw.Evidencia.RemissaoDispositivoDuplicadoConfere
        citOk alvoOk .internaExplicita { artigo := 200, paragrafo := 0, inciso := 0, alinea := 0 } 0 2 := by
  decide +kernel

-- 3) Mismatched source identity
theorem neg_wrong_source_id :
    ¬ BrLaw.Evidencia.RemissaoDispositivoDuplicadoConfere
        citOk alvoWrongSid .internaExplicita { artigo := 200, paragrafo := 0, inciso := 0, alinea := 0 } 0 1 := by
  decide +kernel

-- 4) Target occurrence crossing parent boundary (Art. 2º § 1º vs Art. 3º § 1º)
theorem neg_cross_parent :
    ¬ BrLaw.Evidencia.RemissaoDispositivoDuplicadoConfere
        citPar alvoCrossParent .internaExplicita { artigo := 200, paragrafo := 100, inciso := 0, alinea := 0 } 1 3 := by
  decide +kernel

-- 5) Form-feed page break inside citation fails Lean whitespace decoding
private def citFormFeed : BrLaw.Evidencia.FonteTrecho := {
  citOk with trechoExato := "art. 2º\\x0c\\n desta Lei"
}

theorem neg_form_feed :
    ¬ BrLaw.Evidencia.RemissaoDispositivoDuplicadoConfere
        citFormFeed alvoOk .internaExplicita { artigo := 200, paragrafo := 0, inciso := 0, alinea := 0 } 0 1 := by
  decide +kernel

-- 6) Ambiguous anaphoric `da mesma Lei` is not accepted as explicit self-reference
private def citMesmaLei : BrLaw.Evidencia.FonteTrecho := {
  citOk with trechoExato := "art. 2º da mesma Lei"
}

theorem neg_da_mesma_lei :
    ¬ BrLaw.Evidencia.RemissaoDispositivoDuplicadoConfere
        citMesmaLei alvoOk .internaExplicita { artigo := 200, paragrafo := 0, inciso := 0, alinea := 0 } 0 1 := by
  decide +kernel

end BrLaw.TestNegRemissaoDup
"""
            neg_file = Path(tmp) / "remissao_dup_neg.lean"
            neg_file.write_text(neg_lean, encoding="utf-8")
            neg_res = subprocess.run([lake, "env", "lean", str(neg_file)], cwd=repo_root, capture_output=True, text=True)
            self.assertEqual(neg_res.returncode, 0, neg_res.stdout + "\n" + neg_res.stderr)


class TestAnexoNormativoAusente(unittest.TestCase):
    def test_true_positive_emits_verified_finding_and_lean_proof(self) -> None:
        meta = _make_meta(4467, "LO", "4467", "2012-06-27", data_publicacao="2012-06-28")
        text = (
            "Art. 1º Os valores das diárias constam no Anexo I da presente Lei.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
            "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 27 de junho de 2012.\n"
            "MOACIR LUIZ FROEHLICH\nPrefeito\n"
        )
        achados, _ = _run_fixture([(meta, text)])
        matched = [a for a in achados if a.categoria == "anexo_normativo_ausente"]
        self.assertEqual(len(matched), 1)
        f = matched[0]
        self.assertEqual(f.extracao, "verificada_no_kernel")
        self.assertEqual(f.artigo, 1)
        self.assertEqual(f.payload["anexo"], "ANEXO I")
        self.assertEqual(len(f.evidencias), 2)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            achados_path = root / "achados.json"
            achados_path.write_text(json.dumps([asdict(f)], ensure_ascii=False), encoding="utf-8")
            n = generate_lean(achados_path, root, module_name="Mcr")
            self.assertEqual(n, 1)
            lean_src = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertIn("AnexoNormativoAusenteConfere", lean_src)
            self.assertIn("decide +kernel", lean_src)

    def test_long_closings_split_proofs_below_the_finding_limit(self) -> None:
        text = (
            "Art. 1º Os cargos constam no Anexo I desta Lei.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
            "Gabinete do Prefeito, em 15 de junho de 2020.\n"
            "FULANO DE TAL\nPrefeito\n" + "Secretaria Municipal de Administração\n" * 10
        )
        findings, _ = _run_fixture([
            (_make_meta(i, "LO", str(i), "2020-06-15"), text) for i in range(1, 17)
        ])
        rows = [asdict(a) for a in findings if a.categoria == "anexo_normativo_ausente"]
        self.assertEqual(len(rows), 16)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "achados.json"
            path.write_text(json.dumps(rows), encoding="utf-8")
            self.assertEqual(generate_lean(path, root), len(rows))
            shards = list((root / "BrLaw" / "Achados").glob("*.lean"))
            self.assertGreater(len(shards), 1)
            for shard in shards:
                self.assertIn("trechoPartes := [", shard.read_text(encoding="utf-8"))
            self.assertEqual(set(_index_lean_theorems(root)), {row["teorema"] for row in rows})

    def test_guardrails_reject_non_violations(self) -> None:
        base_meta = _make_meta(5001, "LO", "5001", "2020-05-10", data_publicacao="2020-05-11")
        cases = [
            (
                "ocr_anexo_il_present",
                base_meta,
                "Art. 1º Conforme o Anexo II desta Lei.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n\nANEXO Il\nMETAS\n",
            ),
            (
                "quoted_amendment",
                base_meta,
                "Art. 1º O art. 240 da Lei Complementar nº 26/2002 passa a vigorar com a seguinte redação:\n"
                '"Art. 240 O imposto segue o Anexo II desta Lei."\n'
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n",
            ),
            (
                "unquoted_amendment_after_seguinte_redacao",
                base_meta,
                "Art. 1º O art. 8º da Lei nº 5.381/2022 passa a vigorar com a seguinte redação:\n"
                "Art. 8º As gratificações são distribuídas na forma do Anexo Unico, desta lei:\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n",
            ),
            (
                "ocr_dropped_opening_quote_amendment",
                base_meta,
                "Art. 4º O § 2º da Lei nº 4.000/2009 passa a vigorar:\n"
                "(...)\n"
                '§ 2º O valor segue a tabela constante do Anexo III, da presente lei."\n'
                "Art. 5º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n",
            ),
            (
                "separate_download_link",
                base_meta,
                "Art. 1º Conforme o Anexo I desta Lei.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n"
                "Download: Anexo - Lei 5001/2020\n",
            ),
            (
                "trailing_demonstrativos_after_signature",
                base_meta,
                "Art. 1º Conforme o Anexo I desta Lei.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n"
                "DEMONSTRATIVOS FISCAIS\nReceita Corrente: R$ 1.000.000,00\n",
            ),
            (
                "missing_signature_truncated",
                base_meta,
                "Art. 1º Conforme o Anexo I desta Lei.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
            ),
            (
                "external_annex_with_desta_lei_in_clause",
                base_meta,
                "Art. 1º O Anexo I previsto no Decreto nº 123/2020 aplica-se à execução desta Lei.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n",
            ),
            (
                "sapl_separate_annex_metadata",
                base_meta,
                "Art. 1º Conforme o Anexo I desta Lei.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n",
            ),
        ]
        for name, meta, txt in cases:
            with self.subTest(case=name):
                if name == "sapl_separate_annex_metadata":
                    meta = NormaMeta(**asdict(base_meta))
                    meta.anexos = ["https://sapl.example.org/media/anexo1.pdf"]  # type: ignore[attr-defined]
                achados, _ = _run_fixture([(meta, txt)])
                matched = [a for a in achados if a.categoria == "anexo_normativo_ausente"]
                self.assertEqual(matched, [], f"{name} unexpectedly emitted {matched}")

    def test_gen_lean_validation_rejects_bad_anexo_evidences(self) -> None:
        from scripts.gen_lean import _validate_item_evidence

        def _ev(papel: str, trecho: str) -> dict:
            return {
                "papel": papel,
                "tipo_fonte": "texto_extraido",
                "source_id": 5001,
                "trecho_exato": trecho,
                "inicio": 0,
                "fim": len(trecho),
                "linha_inicio": 1,
                "linha_fim": 1,
                "sha256": "0" * 64,
            }

        bad_cases = [
            {
                "id": "MCR-90001",
                "categoria": "anexo_normativo_ausente",
                "extracao": "verificada_no_kernel",
                "payload": {"anexo": "ANEXO I", "anexos_presentes": ["ANEXO I"]},
                "evidencias": [
                    _ev("anexo_ref", "Anexo I desta Lei"),
                    _ev("fecho_completo", "Esta Lei entra em vigor. Prefeito"),
                ],
            },
            {
                "id": "MCR-90002",
                "categoria": "anexo_normativo_ausente",
                "extracao": "verificada_no_kernel",
                "payload": {"anexo": "ANEXO I", "anexos_presentes": []},
                "evidencias": [
                    _ev("anexo_ref", "Anexo I da Lei 4320/1964"),
                    _ev("fecho_completo", "Esta Lei entra em vigor. Prefeito"),
                ],
            },
            {
                "id": "MCR-90003",
                "categoria": "anexo_normativo_ausente",
                "extracao": "verificada_no_kernel",
                "payload": {"anexo": "ANEXO I", "anexos_presentes": []},
                "evidencias": [
                    _ev("anexo_ref", "Anexo I desta Lei"),
                    _ev("fecho_completo", "Esta Lei entra em vigor. Prefeito (Segue / Fls. 03)"),
                ],
            },
        ]
        for row in bad_cases:
            with self.subTest(id=row["id"]):
                with self.assertRaises(ValueError):
                    _validate_item_evidence(row)

    def test_partial_annex_publication_reports_only_missing_sibling(self) -> None:
        meta = _make_meta(5002, "LO", "5002", "2020-06-15", data_publicacao="2020-06-16")
        text = (
            "Art. 1º Os cargos constam no Anexo I desta Lei.\n"
            "Art. 2º Os vencimentos constam no Anexo II desta Lei.\n"
            "Art. 3º Esta Lei entra em vigor na data de sua publicação.\n"
            "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 15 de junho de 2020.\n"
            "FULANO DE TAL\nPrefeito\n\n"
            "ANEXO I\nQUADRO DE CARGOS\n" + ("Cargo efetivo - 40h\n" * 40)
        )
        achados, _ = _run_fixture([(meta, text)])
        matched = [a for a in achados if a.categoria == "anexo_normativo_ausente"]
        self.assertEqual([a.payload["anexo"] for a in matched], ["ANEXO II"])
        self.assertEqual(matched[0].extracao, "verificada_no_kernel")
        self.assertEqual(matched[0].payload["anexos_presentes"], ["ANEXO I"])
        self.assertEqual(matched[0].artigo, 2)

    def test_both_annexes_present_with_inline_title_heading_emits_no_finding(self) -> None:
        meta = _make_meta(5003, "LO", "5003", "2020-06-15", data_publicacao="2020-06-16")
        text = (
            "Art. 1º Os cargos constam no Anexo I desta Lei.\n"
            "Art. 2º Os vencimentos constam no Anexo II desta Lei.\n"
            "Art. 3º Esta Lei entra em vigor na data de sua publicação.\n"
            "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 15 de junho de 2020.\n"
            "FULANO DE TAL\nPrefeito\n\n"
            "ANEXO I\nQUADRO DE CARGOS\n" + ("Cargo efetivo - 40h\n" * 40)
            + "\nANEXO II QUADRO DE VENCIMENTOS\nProfessor R$ 4.000,00\n"
        )
        achados, _ = _run_fixture([(meta, text)])
        matched = [a for a in achados if a.categoria == "anexo_normativo_ausente"]
        self.assertEqual(matched, [])

    def test_gen_lean_validation_rejects_unbound_self_ref_clause(self) -> None:
        from scripts.gen_lean import _validate_item_evidence

        trecho = "O Anexo I previsto no Decreto nº 123/2020 aplica-se à execução desta Lei."
        fecho = "Art. 2º Esta Lei entra em vigor na data de sua publicação. Prefeito"
        row = {
            "id": "MCR-90004",
            "categoria": "anexo_normativo_ausente",
            "extracao": "verificada_no_kernel",
            "payload": {"anexo": "ANEXO I", "anexos_presentes": []},
            "evidencias": [
                {
                    "papel": "anexo_ref",
                    "tipo_fonte": "texto_extraido",
                    "source_id": 5001,
                    "trecho_exato": trecho,
                    "inicio": 0,
                    "fim": len(trecho),
                    "linha_inicio": 1,
                    "linha_fim": 1,
                    "sha256": "0" * 64,
                },
                {
                    "papel": "fecho_completo",
                    "tipo_fonte": "texto_extraido",
                    "source_id": 5001,
                    "trecho_exato": fecho,
                    "inicio": 100,
                    "fim": 100 + len(fecho),
                    "linha_inicio": 2,
                    "linha_fim": 3,
                    "sha256": "0" * 64,
                },
            ],
        }
        with self.assertRaises(ValueError):
            _validate_item_evidence(row)


if __name__ == "__main__":
    unittest.main()
