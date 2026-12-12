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


if __name__ == "__main__":
    unittest.main()
