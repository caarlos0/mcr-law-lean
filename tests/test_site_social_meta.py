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

    def test_category_metadata_and_color_token_parity(self) -> None:
        from scripts.gen_lean import _EVIDENCE_FAMILY, _RULE_ONLY_FAMILY, VERIFIED_CATEGORIES

        expected_slot_by_cat = {
            "formatacao_artigo_lc95": 1,
            "clausula_revogacao_generica": 2,
            "salto_numeracao_inciso": 3,
            "inciso_duplicado": 4,
            "remissao_norma_revogada": 5,
            "salto_numeracao_artigo": 6,
            "paragrafo_unico_numerado": 7,
            "numeral_extenso_divergente": 8,
            "paragrafo_unico_com_numerado": 9,
            "alinea_duplicada": 10,
            "salto_numeracao_alinea": 11,
            "numeracao_duplicada": 12,
            "publicacao_anterior_sancao": 13,
            "salto_numeracao_paragrafo": 14,
            "paragrafo_duplicado": 15,
            "remissao_futura": 16,
            "data_impossivel": 17,
            "revogacao_duplicada": 18,
            "hierarquia_normativa": 19,
            "quorum_insuficiente": 20,
            "credito_adicional_soma_incorreta": 21,
            "remissao_artigo_inexistente": 22,
            "remissao_artigo_revogado": 23,
            "multa_faixa_invertida": 24,
            "multa_faixas_incompativeis": 25,
            "prazo_vencido_na_publicacao": 26,
            "palavra_repetida": 27,
            "vigencia_anterior_sancao": 28,
            "colisao_normativa_simultanea": 29,
            "vinculacao_salario_minimo": 30,
            "credito_adicional_sem_fonte_ou_ilimitado": 31,
            "delegacao_decreto_reserva_legal": 32,
            "anexo_normativo_ausente": 33,
            "comando_alterador_divergente": 34,
            "despesa_pessoal_periodo_eleitoral_lrf": 35,
            "anterioridade_e_irretroatividade_tributaria": 36,
            "remissao_dispositivo_duplicado": 37,
        }

        self.assertEqual(
            VERIFIED_CATEGORIES,
            frozenset(_EVIDENCE_FAMILY) | {"quorum_insuficiente"},
        )
        self.assertTrue(
            set(VERIFIED_CATEGORIES).isdisjoint(set(_RULE_ONLY_FAMILY)),
            "VERIFIED_CATEGORIES and _RULE_ONLY_FAMILY must not overlap",
        )
        lean_categories = set(VERIFIED_CATEGORIES) | set(_RULE_ONLY_FAMILY)
        site_categories = set(CATEGORY_META.keys())
        self.assertEqual(lean_categories, site_categories)
        self.assertEqual(site_categories, EXPECTED_CATEGORIES)

        actual_slot_by_cat: dict[str, int] = {}
        for cat, meta in CATEGORY_META.items():
            self.assertEqual(len(meta), 4, f"CATEGORY_META[{cat!r}] must have 4 elements")
            slot = meta[3]
            self.assertIs(type(slot), int, f"CATEGORY_META[{cat!r}][3] must be an int")
            actual_slot_by_cat[cat] = slot
        expected_slots = set(range(1, len(CATEGORY_META) + 1))
        self.assertEqual(actual_slot_by_cat, expected_slot_by_cat)
        self.assertEqual(set(actual_slot_by_cat.values()), expected_slots)

        css_text = SITE_STYLES_PATH.read_text(encoding="utf-8")
        dark_marker = "@media (prefers-color-scheme: dark)"
        dark_idx = css_text.index(dark_marker)
        light_root_m = re.search(r":root\s*\{([^}]*)\}", css_text[:dark_idx], re.S)
        dark_root_m = re.search(r":root\s*\{([^}]*)\}", css_text[dark_idx:], re.S)
        self.assertIsNotNone(light_root_m, "Missing light :root block in styles.css")
        self.assertIsNotNone(dark_root_m, "Missing dark :root block in styles.css")
        light_tokens = {int(n) for n in re.findall(r"--cat-(\d+)\s*:", light_root_m.group(1))}
        dark_tokens = {int(n) for n in re.findall(r"--cat-(\d+)\s*:", dark_root_m.group(1))}
        self.assertEqual(light_tokens, expected_slots)
        self.assertEqual(dark_tokens, expected_slots)

        app_js = SITE_APP_JS_PATH.read_text(encoding="utf-8")
        self.assertNotIn("CAT_DONUT_COLOR_BY_ID", app_js)

        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir()
            (res_dir / "resumo.json").write_text(
                json.dumps(
                    {
                        "normas_no_catalogo": 0,
                        "normas_com_texto": 0,
                        "normas_revogadas_detectadas": 0,
                        "total_achados": 0,
                        "por_categoria": {},
                        "revogadas": {},
                    }
                ),
                encoding="utf-8",
            )
            (res_dir / "achados.json").write_text("[]", encoding="utf-8")
            out_html = root / "docs" / "index.html"
            generate_site(res_dir, out_html, data_dir=root / "missing-data")
            site = _load_generated_site(out_html)

            harness = f"""
const assert = require("node:assert/strict");
const vm = require("node:vm");

const DATA_JS = {json.dumps(site["data_js"])};
const APP_JS = {json.dumps(site["app_js"])};
const EXPECTED = {json.dumps(expected_slot_by_cat)};

function makeEl(id) {{
  const classes = new Set();
  const attrs = new Map();
  const el = {{
    id, value: "", textContent: "", innerHTML: "", hidden: false, disabled: false,
    dataset: {{}}, style: {{}},
    classList: {{
      add(c) {{ classes.add(c); }},
      remove(c) {{ classes.delete(c); }},
      toggle(c, f) {{ if (f === undefined ? !classes.has(c) : f) classes.add(c); else classes.delete(c); }},
      contains(c) {{ return classes.has(c); }},
    }},
    addEventListener() {{}},
    querySelectorAll() {{ return []; }},
    querySelector() {{ return null; }},
    contains() {{ return false; }},
    setAttribute(k, v) {{ attrs.set(k, String(v)); }},
    getAttribute(k) {{ return attrs.get(k) ?? null; }},
    removeAttribute(k) {{ attrs.delete(k); }},
    getBoundingClientRect() {{ return {{ width: 640, height: 240, left: 0, top: 0 }}; }},
    scrollIntoView() {{}},
    blur() {{}},
    focus() {{}},
  }};
  return el;
}}
const elements = new Map();
const getEl = (id) => {{
  if (!elements.has(id)) elements.set(id, makeEl(id));
  return elements.get(id);
}};
getEl("site-assets").textContent = {json.dumps(site["asset_urls_raw"])};

const sandbox = {{
  console,
  URLSearchParams,
  performance: {{ now: () => 1000 }},
  setTimeout() {{ return 1; }},
  clearTimeout() {{}},
  requestAnimationFrame() {{ return 1; }},
  cancelAnimationFrame() {{}},
  location: {{ pathname: "/", search: "", hash: "" }},
  history: {{ replaceState() {{}}, pushState() {{}} }},
  fetch: async () => ({{ ok: false, status: 404, text: async () => "", json: async () => [] }}),
  document: {{ activeElement: null, getElementById: getEl, addEventListener() {{}} }},
  window: {{
    innerWidth: 1200,
    matchMedia() {{ return {{ matches: false, addEventListener() {{}} }}; }},
    addEventListener() {{}},
  }},
}};
sandbox.globalThis = sandbox;
const ctx = vm.createContext(sandbox);
vm.runInContext(DATA_JS, ctx);
vm.runInContext(APP_JS, ctx);

for (const [cat, slot] of Object.entries(EXPECTED)) {{
  const got = vm.runInContext(`categoryColor(${{JSON.stringify(cat)}})`, ctx);
  assert.equal(got, `var(--cat-${{slot}})`, `wrong color token for ${{cat}}`);
}}
const fallback = vm.runInContext('categoryColor("categoria_desconhecida")', ctx);
assert.match(fallback, /^hsl\\(\\d+ 52% var\\(--cat-fallback-l\\)\\)$/);
"""
            res = subprocess.run([node], input=harness, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f"node categoryColor check failed:\n{res.stdout}\n{res.stderr}")

    def test_stopwords_emitted_in_site_data_without_app_js_duplication(self) -> None:
        from scripts.gen_site import STOPWORDS

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir()
            (res_dir / "resumo.json").write_text(
                json.dumps(
                    {
                        "normas_no_catalogo": 0,
                        "normas_com_texto": 0,
                        "normas_revogadas_detectadas": 0,
                        "total_achados": 0,
                        "por_categoria": {},
                        "revogadas": {},
                    }
                ),
                encoding="utf-8",
            )
            (res_dir / "achados.json").write_text("[]", encoding="utf-8")
            out_html = root / "docs" / "index.html"
            generate_site(res_dir, out_html, data_dir=root / "missing-data")
            site = _load_generated_site(out_html)

            payload = site["payload"]
            self.assertEqual(payload.get("stopwords"), sorted(STOPWORDS))
            self.assertEqual(set(payload["categories"].keys()), set(CATEGORY_META.keys()))
            for cat, meta in CATEGORY_META.items():
                self.assertEqual(payload["categories"][cat][3], meta[3])

            app_js = site["app_js"]
            self.assertIn("DATA.stopwords", app_js)
            self.assertNotRegex(app_js, r"const\s+STOPWORDS\s*=\s*new\s+Set\(\s*\[")

            node = shutil.which("node")
            if not node:
                self.skipTest("node not installed")
            tributo_shard = f"{_fnv1a32('tributo') & 63:02x}"
            asset_urls = {
                "laws": "./laws.json?v=11111111",
                "search": {tributo_shard: f"./search/{tributo_shard}.json?v=22222222"},
                "txt": {},
            }
            harness = f"""
const assert = require("node:assert/strict");
const vm = require("node:vm");

const PAYLOAD_JSON = {json.dumps(json.dumps(payload))};
const APP_JS = {json.dumps(app_js)};
const ASSET_URLS_RAW = {json.dumps(json.dumps(asset_urls))};
const TRIBUTO_SHARD = {json.dumps(tributo_shard)};

const FIXTURE_LAWS = [
  {{ id: 42, t: "LO", n: "42", y: 2024, d: "2024-05-01", e: "Dispõe sobre organização administrativa.", c: "adm", r: 0, f: 0, x: 1, q: "good" }},
  {{ id: 99, t: "LO", n: "99", y: 2024, d: "2024-05-02", e: "Norma sobre orçamento municipal.", c: "orc", r: 0, f: 0, x: 1, q: "good" }},
];

function boot(payloadObj) {{
  const elements = new Map();
  const fetched = [];
  function makeEl(id) {{
    const classes = new Set();
    const attrs = new Map();
    const listeners = new Map();
    const el = {{
      id, value: "", textContent: "", innerHTML: "", hidden: false, disabled: false,
      dataset: {{}}, style: {{}},
      classList: {{
        add(c) {{ classes.add(c); }},
        remove(c) {{ classes.delete(c); }},
        toggle(c, f) {{ if (f === undefined ? !classes.has(c) : f) classes.add(c); else classes.delete(c); }},
        contains(c) {{ return classes.has(c); }},
      }},
      addEventListener(type, fn) {{
        if (!listeners.has(type)) listeners.set(type, []);
        listeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        if (!ev.target) ev.target = el;
        for (const fn of listeners.get(type) || []) fn(ev);
      }},
      querySelectorAll() {{ return []; }},
      querySelector() {{ return null; }},
      contains() {{ return false; }},
      setAttribute(k, v) {{ attrs.set(k, String(v)); }},
      getAttribute(k) {{ return attrs.get(k) ?? null; }},
      removeAttribute(k) {{ attrs.delete(k); }},
      getBoundingClientRect() {{ return {{ width: 640, height: 240, left: 0, top: 0 }}; }},
      scrollIntoView() {{}},
      blur() {{}},
      focus() {{}},
    }};
    return el;
  }}
  const getEl = (id) => {{
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  }};
  getEl("site-assets").textContent = ASSET_URLS_RAW;

  const sandbox = {{
    console,
    URLSearchParams,
    MCR_SITE_DATA: payloadObj,
    performance: {{ now: () => 1000 }},
    setTimeout() {{ return 1; }},
    clearTimeout() {{}},
    requestAnimationFrame() {{ return 1; }},
    cancelAnimationFrame() {{}},
    location: {{ pathname: "/catalogo", search: "", hash: "" }},
    history: {{ replaceState() {{}}, pushState() {{}} }},
    fetch: async (url) => {{
      const s = String(url);
      fetched.push(s);
      if (s.includes("laws.json")) {{
        return {{ ok: true, status: 200, json: async () => FIXTURE_LAWS }};
      }}
      if (s.includes(`/search/${{TRIBUTO_SHARD}}.json`)) {{
        return {{ ok: true, status: 200, json: async () => ({{ tributo: [42] }}) }};
      }}
      return {{ ok: false, status: 404, json: async () => ({{}}) }};
    }},
    document: {{ activeElement: null, getElementById: getEl, addEventListener() {{}} }},
    window: {{
      innerWidth: 1200,
      matchMedia() {{ return {{ matches: false, addEventListener() {{}} }}; }},
      addEventListener() {{}},
    }},
  }};
  sandbox.globalThis = sandbox;
  const ctx = vm.createContext(sandbox);
  vm.runInContext(APP_JS, ctx);
  return {{ ctx, getEl, fetched }};
}}

(async () => {{
  // 1. With emitted stopwords: "para tributo" finds law 42 via full-text shard even though metadata lacks "tributo".
  const withStop = boot(JSON.parse(PAYLOAD_JSON));
  await vm.runInContext("loadCatalog()", withStop.ctx);
  vm.runInContext('catState.q = "para tributo";', withStop.ctx);
  await vm.runInContext('runFullTextSearch("para tributo")', withStop.ctx);
  const hitsWithStop = vm.runInContext("filteredLaws().map((l) => l.id)", withStop.ctx);
  assert.deepEqual(hitsWithStop, [42]);
  assert.equal(vm.runInContext("catState.ftError", withStop.ctx), false);
  assert.ok(!withStop.getEl("cat-law-meta").textContent.includes("busca no texto indisponível"));

  // 2. Without stopwords metadata: full-text search reports unavailable warning instead of silently dropping hits,
  //    while metadata search still works.
  const payloadNoStop = JSON.parse(PAYLOAD_JSON);
  delete payloadNoStop.stopwords;
  const noStop = boot(payloadNoStop);
  await vm.runInContext("loadCatalog()", noStop.ctx);
  noStop.fetched.length = 0;

  const searchEl = noStop.getEl("law-q");
  searchEl.value = "para tributo";
  searchEl.dispatchEvent("input");
  assert.equal(vm.runInContext("catState.ftError", noStop.ctx), true);
  assert.ok(noStop.getEl("cat-law-meta").textContent.includes("busca no texto indisponível"));
  assert.deepEqual(noStop.fetched, []);

  await vm.runInContext('runFullTextSearch("para tributo")', noStop.ctx);
  assert.equal(vm.runInContext("catState.ftError", noStop.ctx), true);
  assert.deepEqual(noStop.fetched, []);

  searchEl.value = "orcamento";
  searchEl.dispatchEvent("input");
  const metaHits = vm.runInContext("filteredLaws().map((l) => l.id)", noStop.ctx);
  assert.deepEqual(metaHits, [99]);
  assert.equal(vm.runInContext("catState.ftError", noStop.ctx), true);
  assert.ok(noStop.getEl("cat-law-meta").textContent.includes("busca no texto indisponível"));

  searchEl.value = "";
  searchEl.dispatchEvent("input");
  assert.equal(vm.runInContext("catState.ftError", noStop.ctx), false);
}})().catch((err) => {{
  console.error(err);
  process.exit(1);
}});
"""
            res = subprocess.run([node], input=harness, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f"node stopwords runtime check failed:\n{res.stdout}\n{res.stderr}")


if __name__ == "__main__":
    unittest.main()
