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


if __name__ == "__main__":
    unittest.main()
