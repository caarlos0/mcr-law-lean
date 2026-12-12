"""Unit tests for the BrLaw Python pipeline."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path

from scripts.analyze import (
    analyze_corpus,
    catalog_record_evidence,
    decode_brl_value_strict,
    decode_delegation_clause_strict,
    decode_fixed_vigencia_clause_strict,
    decode_signature_date_strict,
    decode_sm_multiplier_bps_strict,
    decode_written_date_dia_strict,
    is_generic_repeal_clause_strict,
    is_sanction_formula_strict,
    is_sm_indexation_clause_strict,
    resolve_catalog_evidence,
    resolve_quorum_config_evidence,
    violates_lrf_art21,
)
from scripts.gen_lean import _render_module
from scripts.gen_site import (
    generate_site,
)
from scripts.parse_norma import parse_norma_text
from tests._fixtures import (
    _make_meta,
    _run_fixture,
)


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
        self.assertIn(
            "Revogada pela Lei Complementar nº 20/2015",
            parsed.self_revogada_span.trecho_exato,
        )
        self.assertEqual(parsed.self_revogada_ref, ("LC", "20", 2015))
        self.assertIsNotNone(parsed.closing_clause_span)
        assert parsed.closing_clause_span is not None
        self.assertIn("entra em vigor", parsed.closing_clause_span.trecho_exato)

    def test_resolve_catalog_evidence_normalizes_defaults_and_checks_pointer(
        self,
    ) -> None:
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
            res_ok, detail_ok = resolve_catalog_evidence(
                cat_path, asdict(by_papel["cat_alvo_data"])
            )
            self.assertTrue(res_ok, detail_ok)
            self.assertEqual(detail_ok, "2010-05-10")

            # Tampered pointer must fail closed even if slice/hash remain valid
            bad_ptr = asdict(by_papel["cat_alvo_data"])
            bad_ptr["ponteiro_json"] = "/ano"
            with self.assertRaises(ValueError):
                resolve_catalog_evidence(cat_path, bad_ptr)

    def test_path_routing_entrypoints_subpath_popstate_and_legacy_hash_migration(
        self,
    ) -> None:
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
            (data_dir / "txt" / "101.txt").write_text(
                "Art. 1º Texto da norma 101.\n", encoding="utf-8"
            )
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
                json.dumps(
                    {
                        "total_normas": 1,
                        "total_achados": 1,
                        "por_categoria": {"data_impossivel": 1},
                    }
                ),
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
                self.assertTrue(
                    route_html_path.exists(), f"missing entrypoint {route_html_path}"
                )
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
            self.assertTrue(
                fallback_404_path.exists(), f"missing fallback {fallback_404_path}"
            )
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
            proc = subprocess.run(
                [node, str(harness)], capture_output=True, text=True, check=False
            )
            self.assertEqual(
                proc.returncode, 0, f"stderr:\n{proc.stderr}\nstdout:\n{proc.stdout}"
            )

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

            cfg_path.write_text(
                json.dumps(
                    {"membros": 15, "regras_por_tipo": {"LC": "maioriaAbsoluta"}}
                ),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                resolve_quorum_config_evidence(cfg_path, asdict(cfg_ev))

    def test_dotted_catalog_number_uniqueness(self) -> None:
        # Single dotted catalog number must be treated as unique (kernel-verifiable).
        lo_target = _make_meta(1234, "LO", "1.234", "2024-05-10")
        lo_src = _make_meta(1235, "LO", "900", "2020-06-15")
        ach_single, _ = _run_fixture(
            [
                (lo_src, "Art. 1º Aplica-se o art. 1º da Lei nº 1.234/2024.\n"),
                (lo_target, "Art. 1º Norma posterior.\n"),
            ]
        )
        rem_single = [a for a in ach_single if a.categoria == "remissao_futura"]
        self.assertEqual(len(rem_single), 1)
        self.assertEqual(rem_single[0].extracao, "verificada_no_kernel")

        # Two catalog entries spelled "1.234" and "1234" normalize to the same key -> ambiguous.
        lo_target_plain = _make_meta(1236, "LO", "1234", "2024-05-12")
        ach_dup, _ = _run_fixture(
            [
                (lo_src, "Art. 1º Aplica-se o art. 1º da Lei nº 1.234/2024.\n"),
                (lo_target, "Art. 1º Norma posterior A.\n"),
                (lo_target_plain, "Art. 1º Norma posterior B.\n"),
            ]
        )
        rem_dup = [a for a in ach_dup if a.categoria == "remissao_futura"]
        self.assertEqual(len(rem_dup), 1)
        self.assertEqual(rem_dup[0].extracao, "nao_verificada")
        self.assertEqual(rem_dup[0].extracao_motivo, "chave_catalogo_ambigua")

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
                (
                    lc_rep,
                    "Art. 1º Fica revogada, na íntegra, a Lei Complementar nº 10/2010.\n",
                ),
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
                (
                    lo_src,
                    "Art. 1º Aplica-se a Lei nº 5400, de 25 de janeiro de 2022.\n",
                ),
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
                (
                    lc_hdr,
                    "(Revogada pela Lei Complementar nº 99/2015)\nArt. 1º Base.\n",
                ),
                (lc_ref_hdr, "Art. 1º Aplica-se a Lei Complementar nº 60/2010.\n"),
            ]
        )
        rem_hdr = [a for a in ach_hdr if a.categoria == "remissao_norma_revogada"]
        self.assertEqual(len(rem_hdr), 1)
        self.assertEqual(rem_hdr[0].extracao, "nao_verificada")
        self.assertEqual(
            rem_hdr[0].extracao_motivo, "cabecalho_consolidado_sem_clausula_operativa"
        )

        # 4. Fixed as_of_date before repeal date -> revogadaAposCorte, does not promote
        lc_t = _make_meta(70, "LC", "70", "2010-05-10")
        lc_r = _make_meta(71, "LC", "71", "2025-03-01")
        lc_s = _make_meta(72, "LC", "72", "2020-08-10")
        ach_cutoff, summary_cutoff = analyze_corpus(
            [lc_t, lc_r, lc_s],
            {
                lc_t.urn: parse_norma_text("Art. 1º Base.\n"),
                lc_r.urn: parse_norma_text(
                    "Art. 1º Fica revogada, na íntegra, a Lei Complementar nº 70/2010.\n"
                ),
                lc_s.urn: parse_norma_text(
                    "Art. 1º Aplica-se a Lei Complementar nº 70/2010.\n"
                ),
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
                (
                    lc_ref_art,
                    "Art. 1º Aplica-se o art. 2º da Lei Complementar nº 80/2010.\n",
                ),
            ]
        )
        rem_inline = [
            a for a in ach_inline if a.categoria == "remissao_artigo_revogado"
        ]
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
                (
                    lo_qual,
                    "Art. 1º Fica revogada a Lei nº 10/2010 apenas quanto aos benefícios fiscais.\n",
                ),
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
            (
                "negacao_inicio",
                "Não fica revogada a Lei nº 10/2010.\n",
                "Art. 1º Aplica-se a Lei nº 10/2010.\n",
                "Não ",
            ),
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
                "Art. 1º Fica revogada a Lei nº 10/2010"
                + (" " * 420)
                + "apenas quanto aos benefícios fiscais.\n",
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
                rem_guard = [
                    a for a in ach_guard if a.categoria == "remissao_norma_revogada"
                ]
                self.assertEqual(len(rem_guard), 1)
                self.assertEqual(rem_guard[0].extracao, "nao_verificada")
                if expect_prefix is not None:
                    rev_evs_g = [
                        e
                        for e in rem_guard[0].evidencias
                        if e.papel == "revogacao_alvo"
                    ]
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
        rem_upper = [
            a for a in ach_upper if a.categoria == "remissao_artigo_inexistente"
        ]
        for finding in rem_upper:
            self.assertEqual(finding.extracao, "nao_verificada")
            self.assertEqual(
                finding.extracao_motivo, "ausencia_sem_cobertura_integral_no_kernel"
            )
            forged = asdict(finding)
            forged["extracao"] = "verificada_no_kernel"
            with self.assertRaises(ValueError):
                _render_module("ForgedMissingArt", [forged])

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
            (
                "numeracao_duplicada",
                "artigos_ordem",
                [100, 200, 100, 300, 200],
                [100, 200],
            ),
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
                self.assertIn(
                    f"BrLaw.todosDuplicados [{seq_str}] [{dups_str}] = true", content
                )
                self.assertNotIn("BrLaw.duplicados", content)

                empty_item = dict(item, payload={seq_key: seq, "duplicados": []})
                with self.assertRaises(ValueError):
                    _render_module("FallbackDupsEmpty", [empty_item])

    def test_clausula_revogacao_generica_verified_extraction_and_validation(
        self,
    ) -> None:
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

        meta = _make_meta(
            9201, "LO", "9201", "2001-04-27", data_publicacao="2001-04-28"
        )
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
        forged_phrase["evidencias"][0]["trecho_exato"] = (
            "Esta Lei entra em vigor na data"
        )
        forged_phrase["evidencias"][0]["fim"] = forged_phrase["evidencias"][0][
            "inicio"
        ] + len(forged_phrase["evidencias"][0]["trecho_exato"])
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
        meta_deadline = _make_meta(
            9220, "LO", "9220", "2016-02-18", data_publicacao=None
        )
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
        meta_sapl_err = _make_meta(
            9211, "LO", "9211", "2013-05-11", data_publicacao=None
        )
        text_sapl_err = (
            "Art. 1º Regra.\n"
            "Art. 2º Esta Lei entra em vigor no dia 1° de maio de 2013.\n"
            "Gabinete do Prefeito, em 22 de abril de 2013.\n"
        )
        achados_err, _ = _run_fixture([(meta_sapl_err, text_sapl_err)])
        self.assertEqual(
            [a for a in achados_err if a.categoria == "vigencia_anterior_sancao"], []
        )

        # Guardrail 2: proper retroactivity technique must not fire
        text_retro_ok = (
            "Art. 1º Regra.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação, "
            "retroagindo seus efeitos a 1º de fevereiro de 2016.\n"
            "Gabinete do Prefeito, em 18 de fevereiro de 2016.\n"
        )
        achados_retro_ok, _ = _run_fixture([(meta_bad, text_retro_ok)])
        self.assertEqual(
            [a for a in achados_retro_ok if a.categoria == "vigencia_anterior_sancao"],
            [],
        )

        # Distinction from publicacao_anterior_sancao
        meta_pub_ant = _make_meta(
            9212, "LO", "9212", "2020-05-10", data_publicacao="2020-05-01"
        )
        text_pub_ant = (
            "Art. 1º Regra.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
            "Gabinete do Prefeito, em 10 de maio de 2020.\n"
        )
        achados_pub, _ = _run_fixture([(meta_pub_ant, text_pub_ant)])
        self.assertEqual(
            len(
                [a for a in achados_pub if a.categoria == "publicacao_anterior_sancao"]
            ),
            1,
        )
        self.assertEqual(
            [a for a in achados_pub if a.categoria == "vigencia_anterior_sancao"], []
        )

        # Negative 4: express effects-date phrase without retroag-/retroativ- word
        self.assertEqual(
            decode_fixed_vigencia_clause_strict(
                "Esta Lei entra em vigor em 1º de fevereiro de 2016, com efeitos a contar de 1º de fevereiro de 2016."
            ),
            (20160201, True),
        )
        meta_effects = _make_meta(
            9216, "LO", "9216", "2016-02-18", data_publicacao=None
        )
        text_effects = (
            "LEI Nº 9216, DE 18 DE FEVEREIRO DE 2016.\n"
            "Art. 1º Fica autorizada a revisao.\n"
            "Art. 2º Esta Lei entra em vigor em 1º de fevereiro de 2016, "
            "com efeitos a contar de 1º de fevereiro de 2016.\n"
            "Gabinete do Prefeito, em 18 de fevereiro de 2016.\n"
        )
        achados_eff, _ = _run_fixture([(meta_effects, text_effects)])
        self.assertEqual(
            [a for a in achados_eff if a.categoria == "vigencia_anterior_sancao"], []
        )

        # Negative 5: host law closes normally, followed by attached protocol without ANEXO heading
        for idx, (host_closing, proto_closing) in enumerate(
            (
                (
                    "Gabinete do Prefeito, em 18 de fevereiro de 2016.",
                    "Gabinete do Presidente, 20 de fevereiro de 2016.",
                ),
                (
                    "Câmara Municipal de Marechal Cândido Rondon, em 18 de fevereiro de 2016.",
                    "Prefeitura Municipal, em 20 de fevereiro de 2016.",
                ),
                (
                    "Prefeitura Municipal de Marechal Cândido Rondon, em 18 de fevereiro de 2016.",
                    "Câmara Municipal, em 20 de fevereiro de 2016.",
                ),
            )
        ):
            sid = 9217 + idx
            meta_attached = _make_meta(
                sid, "LO", str(sid), "2016-02-18", data_publicacao=None
            )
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
            self.assertEqual(
                [a for a in achados_att if a.categoria == "vigencia_anterior_sancao"],
                [],
            )

        # Validation rejects tampered evidence
        base_dict = asdict(vig_hits[0])
        for forged_text in (
            "Esta Lei entra em vigor em 1° de fevereiro de 2016, com efeitos retroativos.",
            "Esta Lei entra em vigor em 1º de fevereiro de 2016, com efeitos a contar de 1º de fevereiro de 2016.",
        ):
            forged_retro = json.loads(json.dumps(base_dict))
            forged_retro["evidencias"][0]["trecho_exato"] = forged_text
            forged_retro["evidencias"][0]["fim"] = forged_retro["evidencias"][0][
                "inicio"
            ] + len(forged_text)
            with self.assertRaises(ValueError):
                _render_module("VigAntBadRetro", [forged_retro])

        forged_sha = json.loads(json.dumps(base_dict))
        forged_sha["evidencias"][1]["sha256"] = "f" * 64
        with self.assertRaises(ValueError):
            _render_module("VigAntBadSha", [forged_sha])

    def test_vinculacao_salario_minimo_verified_extraction_and_validation(self) -> None:
        valid_cases = (
            (
                "bolsa de estágio equivalente a 85% (oitenta e cinco por cento) do salário mínimo",
                8500,
            ),
            (
                "auxílio-transporte no valor equivalente a 10% (dez por cento) do salário mínimo",
                1000,
            ),
            (
                "bolsa de estágio equivalente a 1,25 (um vírgula vinte e cinco) salário mínimo",
                12500,
            ),
            ("subsídio financeiro acrescido de ½ salário mínimo", 5000),
            (
                "adicional de insalubridade incide à razão de 20% sobre o salário mínimo",
                2000,
            ),
            (
                "adicional de insalubridade será calculado com base no salário mínimo",
                10000,
            ),
            (
                "adicional de insalubridade tem como base de cálculo o salário mínimo",
                10000,
            ),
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
        meta_on = _make_meta(
            9301, "LO", "9301", "1988-10-05", data_publicacao="1988-10-06"
        )
        meta_pre = _make_meta(
            9302, "LO", "9302", "1988-10-04", data_publicacao="1988-10-05"
        )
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
        lo4542_meta = _make_meta(
            1579, "LO", "4542", "2013-05-03", data_publicacao="2013-05-04"
        )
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
        neg_meta = _make_meta(
            9304, "LO", "9304", "2023-03-16", data_publicacao="2023-03-17"
        )
        ach_aff, _ = _run_fixture(
            [
                (
                    neg_meta,
                    "Art. 1º O adicional de insalubridade tem como base de cálculo o salário mínimo.\n",
                )
            ]
        )
        ach_neg, _ = _run_fixture(
            [
                (
                    neg_meta,
                    "Art. 1º O adicional de insalubridade não tem como base de cálculo o salário mínimo.\n",
                )
            ]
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
        forged_phrase["evidencias"][0]["trecho_exato"] = (
            "renda familiar de até 2 salários mínimos"
        )
        forged_phrase["evidencias"][0]["fim"] = forged_phrase["evidencias"][0][
            "inicio"
        ] + len(forged_phrase["evidencias"][0]["trecho_exato"])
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
        hits_retro = [
            a
            for a in ach_retro
            if a.categoria == "anterioridade_e_irretroatividade_tributaria"
        ]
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
        hits_nov = [
            a
            for a in ach_nov
            if a.categoria == "anterioridade_e_irretroatividade_tributaria"
        ]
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
            any(
                a.categoria == "anterioridade_e_irretroatividade_tributaria"
                for a in ach_pre_ec42
            )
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
            any(
                a.categoria == "anterioridade_e_irretroatividade_tributaria"
                for a in ach_safe
            )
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
            any(
                a.categoria == "anterioridade_e_irretroatividade_tributaria"
                for a in ach_disclosure
            )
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
            any(
                a.categoria == "anterioridade_e_irretroatividade_tributaria"
                for a in ach_eff
            )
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
            any(
                a.categoria == "anterioridade_e_irretroatividade_tributaria"
                for a in ach_iptu_base
            )
        )
        # Same-year immediate IPTU base increase (no PGV) still flags annual anteriority as iptuBaseCalculo
        text_iptu_base_imm = (
            "Art. 1º Fica majorada a base de cálculo do IPTU.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        ach_iptu_base_imm, _ = _run_fixture([(meta_iptu_base, text_iptu_base_imm)])
        hits_iptu_base_imm = [
            a
            for a in ach_iptu_base_imm
            if a.categoria == "anterioridade_e_irretroatividade_tributaria"
        ]
        self.assertEqual(len(hits_iptu_base_imm), 1)
        self.assertEqual(hits_iptu_base_imm[0].payload["especie"], "iptuBaseCalculo")
        self.assertEqual(
            hits_iptu_base_imm[0].payload["violacoes"], ["anterioridade_anual"]
        )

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
            a
            for a in ach_iptu_aliq
            if a.categoria == "anterioridade_e_irretroatividade_tributaria"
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
            any(
                a.categoria == "anterioridade_e_irretroatividade_tributaria"
                for a in ach_iptu_kept
            )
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
            a
            for a in ach_iptu_both
            if a.categoria == "anterioridade_e_irretroatividade_tributaria"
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
            a
            for a in ach_iptu_full
            if a.categoria == "anterioridade_e_irretroatividade_tributaria"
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
            a
            for a in ach_iptu_official
            if a.categoria == "anterioridade_e_irretroatividade_tributaria"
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
            (
                "bad_tax",
                lambda d: d["evidencias"][0].update(
                    trecho_exato="Art. 1º Disposição administrativa."
                ),
            ),
            (
                "bad_vig",
                lambda d: d["evidencias"][1].update(
                    trecho_exato="Art. 2º Disposição final."
                ),
            ),
            (
                "bad_pub",
                lambda d: d["evidencias"][2].update(
                    trecho_exato='"data_publicacao":"1988-10-04"'
                ),
            ),
            ("bad_src", lambda d: d["evidencias"][2].update(source_id=99999)),
        ):
            with self.subTest(validation_mutation=label):
                forged = json.loads(json.dumps(base_dict))
                mutator(forged)
                if label in ("bad_tax", "bad_vig"):
                    idx = 0 if label == "bad_tax" else 1
                    forged["evidencias"][idx]["fim"] = forged["evidencias"][idx][
                        "inicio"
                    ] + len(forged["evidencias"][idx]["trecho_exato"])
                with self.assertRaises(ValueError):
                    _render_module(f"AntTrib_{label}", [forged])

    def test_despesa_pessoal_periodo_eleitoral_lrf_extraction_and_guardrails(
        self,
    ) -> None:
        for formula in (
            "sanciono a seguinte LEI",
            "sanciono seguinte LEI",
            "promulgo a seguinte Lei",
            "sanciono e promulgo a seguinte lei",
        ):
            with self.subTest(valid_formula=formula):
                self.assertTrue(is_sanction_formula_strict(formula))
        for bad_formula in (
            "",
            "aprovou a seguinte LEI",
            "PROJETO DE LEI",
            "sanciono esta lei",
        ):
            with self.subTest(invalid_formula=bad_formula):
                self.assertFalse(is_sanction_formula_strict(bad_formula))

        self.assertEqual(decode_brl_value_strict("R$ 26.535,60"), 2653560)
        self.assertEqual(decode_brl_value_strict("R$\n7.654,50"), 765450)
        self.assertEqual(decode_brl_value_strict("R$900,00"), 90000)
        self.assertIsNone(decode_brl_value_strict("R$ 1234,00"))
        self.assertIsNone(decode_brl_value_strict("26.535,60"))

        self.assertEqual(
            decode_written_date_dia_strict("1º de janeiro de 2021"), 20210101
        )
        self.assertEqual(
            decode_written_date_dia_strict("1 ° de janeiro de 2021"), 20210101
        )
        self.assertIsNone(decode_written_date_dia_strict("31 de fevereiro de 2021"))

        # Boundary checks matching BrLaw.Regras.violaLrfArt21.
        self.assertEqual(
            violates_lrf_art21(20000504, 20010101, 100000, 200000), (False, False)
        )
        self.assertEqual(
            violates_lrf_art21(20040704, 20050101, 100000, 200000), (False, False)
        )
        self.assertEqual(
            violates_lrf_art21(20040705, 20050101, 100000, 200000), (True, False)
        )
        self.assertEqual(
            violates_lrf_art21(20201008, 20210101, 2600000, 2653560), (True, True)
        )
        self.assertEqual(
            violates_lrf_art21(20240603, 20250101, 2653560, 3211500), (False, True)
        )
        self.assertEqual(
            violates_lrf_art21(20201008, 20210101, 2600000, 2600000), (False, False)
        )
        self.assertEqual(
            violates_lrf_art21(20210801, 20220101, 2600000, 2800000), (False, False)
        )

        # Synthetic multi-legislature corpus with positive cases and negative controls.
        fixtures = [
            # 1998 pre-LRF baseline
            (
                _make_meta(
                    9301,
                    "LO",
                    "9301",
                    "1998-09-01",
                    ementa="Fixa subsídios do Prefeito.",
                ),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 9.550,00.\n"
                "Gabinete, em 01 de setembro de 1998.\n",
            ),
            # 2000 reduction (NOT a violation: 9.000,00 < 9.550,00)
            (
                _make_meta(
                    9302,
                    "LO",
                    "9302",
                    "2000-09-26",
                    ementa="Fixa subsídios do Prefeito.",
                ),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 9.000,00.\n"
                "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2001.\n"
                "Gabinete, em 26 de setembro de 2000.\n",
            ),
            # 2004 pre-LC 173 violation (LRF art. 21, II)
            (
                _make_meta(
                    9303,
                    "LO",
                    "9303",
                    "2004-08-25",
                    ementa="Fixa subsídios do Prefeito.",
                ),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 14.777,40.\n"
                "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2005.\n"
                "Gabinete, em 25 de agosto de 2004.\n",
            ),
            # 2012 draft bill without sanction formula (NOT a violation)
            (
                _make_meta(
                    9304,
                    "LO",
                    "9304",
                    "2012-09-10",
                    ementa="Fixa subsídios do Prefeito.",
                ),
                "PROJETO DE LEI nº 101/2012.\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 19.000,00.\n",
            ),
            # 2012 internal signature date mismatch vs SAPL /data (NOT a violation)
            (
                _make_meta(
                    9305,
                    "LO",
                    "9305",
                    "2012-07-10",
                    ementa="Fixa subsídios do Prefeito.",
                ),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 20.000,00.\n"
                "Gabinete, em 27 de junho de 2012.\n",
            ),
            # 2020 post-LC 173 violation (LRF art. 21, II, III e IV) with OCR-glitched year Q020
            (
                _make_meta(
                    9306,
                    "LO",
                    "9306",
                    "2020-10-08",
                    ementa="Define os subsídios do Prefeito.",
                ),
                "A Câmara aprovou e eu, Prefeito, sanciono seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.535,60.\n"
                "Art. 2º Esta Lei produz efeitos a partir de 1 ° de janeiro de 2021.\n"
                "Gabinete, em 08 de outubro de Q020.\n",
            ),
            # 2024 post-LC 173 pre-July-5 violation (LRF art. 21, III e IV only)
            (
                _make_meta(
                    9307,
                    "LO",
                    "9307",
                    "2024-06-03",
                    ementa="Define os subsídios do Prefeito.",
                ),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 32.115,00.\n"
                "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2025.\n"
                "Gabinete, em 03 de junho de 2024.\n",
            ),
            # 2024 RGA subsidy-fixing increase inside final 180 days (LRF art. 21, II violation)
            (
                _make_meta(
                    9308,
                    "LO",
                    "9308",
                    "2024-08-10",
                    ementa="Fixa os subsídios do Prefeito por revisão geral anual.",
                ),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 34.000,00.\n"
                "Gabinete, em 10 de agosto de 2024.\n",
            ),
        ]

        achados, _ = _run_fixture(fixtures)
        lrf = [
            a for a in achados if a.categoria == "despesa_pessoal_periodo_eleitoral_lrf"
        ]
        self.assertEqual(
            [a.norma_origem for a in lrf],
            ["LO 9303/2004", "LO 9306/2020", "LO 9307/2024", "LO 9308/2024"],
        )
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
            _make_meta(
                9320, "LO", "9320", "2016-06-10", ementa="Fixa subsídios do Prefeito."
            ),
            "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
            "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.000,00.\n"
            "Gabinete, em 10 de junho de 2016.\n",
        )
        may27_achados, _ = _run_fixture(
            [
                base_2016,
                (
                    _make_meta(
                        9321,
                        "LO",
                        "9321",
                        "2020-05-27",
                        ementa="Fixa subsídios do Prefeito.",
                    ),
                    "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                    "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.535,60.\n"
                    "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2021.\n"
                    "Gabinete, em 27 de maio de 2020.\n",
                ),
            ]
        )
        self.assertEqual(
            [
                a
                for a in may27_achados
                if a.categoria == "despesa_pessoal_periodo_eleitoral_lrf"
            ],
            [],
        )
        may28_achados, _ = _run_fixture(
            [
                base_2016,
                (
                    _make_meta(
                        9322,
                        "LO",
                        "9322",
                        "2020-05-28",
                        ementa="Fixa subsídios do Prefeito.",
                    ),
                    "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                    "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.535,60.\n"
                    "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2021.\n"
                    "Gabinete, em 28 de maio de 2020.\n",
                ),
            ]
        )
        may28_lrf = [
            a
            for a in may28_achados
            if a.categoria == "despesa_pessoal_periodo_eleitoral_lrf"
        ]
        self.assertEqual([a.norma_origem for a in may28_lrf], ["LO 9322/2020"])
        self.assertEqual(may28_lrf[0].payload["regime"], "pos_lc173")
        self.assertFalse(may28_lrf[0].payload["viola_inciso_ii"])
        self.assertTrue(may28_lrf[0].payload["viola_incisos_iii_iv"])

        content, count = _render_module("LrfVerified", [asdict(a) for a in lrf])
        self.assertEqual(count, 4)
        self.assertIn(
            "BrLaw.Evidencia.DespesaPessoalPeriodoEleitoralLrfConfere", content
        )
        self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", content)

        # Python validation rejects forged sanction formula, reduction, and same-URN baseline.
        base_dict = asdict(lrf[1])
        forged_formula = json.loads(json.dumps(base_dict))
        forged_formula["evidencias"][0]["trecho_exato"] = "aprovou a seguinte LEI"
        forged_formula["evidencias"][0]["fim"] = forged_formula["evidencias"][0][
            "inicio"
        ] + len(forged_formula["evidencias"][0]["trecho_exato"])
        with self.assertRaises(ValueError):
            _render_module("LrfBadFormula", [forged_formula])

        forged_reduction = json.loads(json.dumps(base_dict))
        forged_reduction["evidencias"][2]["trecho_exato"] = "R$ 10.000,00"
        forged_reduction["evidencias"][2]["fim"] = forged_reduction["evidencias"][2][
            "inicio"
        ] + len("R$ 10.000,00")
        forged_reduction["payload"]["valor_novo"] = 1000000
        with self.assertRaises(ValueError):
            _render_module("LrfBadReduction", [forged_reduction])

        forged_same_urn = json.loads(json.dumps(base_dict))
        forged_same_urn["evidencias"][3]["urn"] = forged_same_urn["evidencias"][2][
            "urn"
        ]
        with self.assertRaises(ValueError):
            _render_module("LrfBadSameUrn", [forged_same_urn])

    def test_delegacao_decreto_reserva_legal_verified_extraction_and_guardrails(
        self,
    ) -> None:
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
                _make_meta(
                    9301, "LO", "9301", "2023-10-05", data_publicacao="2023-10-10"
                ),
                "Art. 1º Obrigação.\nArt. 2º A fixação do valor da multa será definida por Decreto.\n",
            ),
            (
                _make_meta(
                    9302, "LC", "9302", "2019-12-18", data_publicacao="2019-12-20"
                ),
                "Art. 1º O Executivo fica autorizado a estabelecer, por Decreto, redução sobre o ISSQN Fixo até 20%.\n",
            ),
            (
                _make_meta(
                    9303, "LO", "9303", "2020-04-23", data_publicacao="2020-04-24"
                ),
                "Art. 1º Inclui imóveis na Planta Genérica de Valores.\n"
                "Art. 2º A atualização da Tabela de Valores por m² se fará através de Decreto do Executivo.\n",
            ),
            # Guardrail: fine law that fixes a legal range in the same article
            (
                _make_meta(
                    9304, "LO", "9304", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º A infração sujeita o infrator à multa de 10 a 100 UFM.\n"
                "§ 1º O valor da multa será definido em Decreto conforme a gravidade.\n",
            ),
            # Guardrail: fine law that explicitly links to the article defining the legal range
            (
                _make_meta(
                    9306, "LO", "9306", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º A infração sujeita o infrator à multa de 10 a 100 UFM.\n"
                "Art. 2º O valor da multa prevista no art. 1º será definido em Decreto conforme a gravidade.\n",
            ),
            # Guardrail: explicit prohibition of delegation must NOT emit a violation
            (
                _make_meta(
                    9307, "LO", "9307", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º É vedado ao Poder Executivo fixar por Decreto o valor da multa.\n",
            ),
            # Mixed-offense positive case: unrelated fine range in Art. 1º must NOT suppress delegation in Art. 2º
            (
                _make_meta(
                    9308, "LO", "9308", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º A obstrução de via pública sujeita o infrator à multa de 10 a 100 UFM.\n"
                "Art. 2º O Poder Executivo poderá fixar por Decreto o valor da multa por fraude.\n",
            ),
            # Mixed-inciso positive case: fine range in inciso I must NOT suppress unbounded delegation in inciso II
            (
                _make_meta(
                    9309, "LO", "9309", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º São infrações administrativas:\n"
                "I - obstruir via pública, com multa de 10 a 100 UFM;\n"
                "II - fraudar licença, cujo valor da multa será fixado por Decreto.\n",
            ),
            # Guardrail: fractional percentage range bounds must NOT emit a violation
            (
                _make_meta(
                    9311, "LO", "9311", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º O valor da multa será fixado por Decreto entre 0,5% e 2,5% do valor da operação.\n",
            ),
            # Cross-article paragraph mismatch: § 1º range must NOT suppress delegation referencing § 2º do art. 1º
            (
                _make_meta(
                    9312, "LO", "9312", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º São infrações administrativas.\n"
                "§ 1º Obstruir via pública, com multa de 10 a 100 UFM.\n"
                "§ 2º Fraudar licença.\n"
                "Art. 2º O valor da multa pela infração prevista no § 2º do art. 1º será fixado por Decreto.\n",
            ),
            # Guardrail: cross-article paragraph match (§ 1º do art. 1º) DOES suppress delegation
            (
                _make_meta(
                    9313, "LO", "9313", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º São infrações administrativas.\n"
                "§ 1º Obstruir via pública, com multa de 10 a 100 UFM.\n"
                "§ 2º Fraudar licença.\n"
                "Art. 2º O valor da multa pela infração prevista no § 1º do art. 1º será fixado por Decreto.\n",
            ),
            # Revoked range must NOT suppress delegation on surviving clause
            (
                _make_meta(
                    9314, "LO", "9314", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º A infração sujeita o infrator à multa de 10 a 100 UFM. (Revogado)\n"
                "Art. 2º O valor da multa prevista no art. 1º será fixado por Decreto.\n",
            ),
            # Guardrail: enclosing paragraph heading (§ 2º) must not shadow attached suffix ref (art. 1º, § 1º)
            (
                _make_meta(
                    9315, "LO", "9315", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º São infrações administrativas.\n"
                "§ 1º Obstruir via pública, com multa de 10 a 100 UFM.\n"
                "Art. 2º Disposições gerais.\n"
                "§ 2º A multa do art. 1º, § 1º, terá seu valor fixado por Decreto.\n",
            ),
            # Guardrail: enclosing paragraph heading (§ 2º) with prefix ref (§ 1º do art. 1º) also suppresses
            (
                _make_meta(
                    9316, "LO", "9316", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º São infrações administrativas.\n"
                "§ 1º Obstruir via pública, com multa de 10 a 100 UFM.\n"
                "Art. 2º Disposições gerais.\n"
                "§ 2º A multa do § 1º do art. 1º terá seu valor fixado por Decreto.\n",
            ),
            # Guardrail: IPTU update with grouped thousands amount (R$ 1.000,00) keeps IPCA limit in clause
            (
                _make_meta(
                    9317, "LO", "9317", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º A atualização da Tabela de Valores do IPTU por Decreto, sobre a base de R$ 1.000,00, fica limitada à variação do IPCA.\n",
            ),
            # Cross-article subdivision (§ 1º do art. 1º) must NOT leak into same-article § 1º range matching
            (
                _make_meta(
                    9318, "LO", "9318", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º São infrações administrativas.\n"
                "§ 1º Fraudar licença.\n"
                "Art. 2º Infrações e multas.\n"
                "§ 1º Obstruir via pública, com multa de 10 a 100 UFM.\n"
                "§ 2º O valor da multa por fraude de licença prevista no § 1º do art. 1º será fixado por Decreto.\n",
            ),
            # Guardrail: IPTU update tied to official INPC index
            (
                _make_meta(
                    9305, "LO", "9305", "2023-11-01", data_publicacao="2023-11-02"
                ),
                "Art. 1º A atualização monetária da Tabela de Valores por m² se fará por Decreto, limitada ao INPC.\n",
            ),
        ]
        achados, _ = _run_fixture(entries)
        delegs = [
            a for a in achados if a.categoria == "delegacao_decreto_reserva_legal"
        ]
        self.assertEqual(
            len(delegs), 8, f"Expected 8 delegation findings, got {delegs}"
        )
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
            {
                "fixacaoMultaSemFaixa",
                "reducaoTributaria",
                "atualizacaoTabelaIptuSemIndice",
            },
        )
        for finding in delegs:
            self.assertEqual(finding.extracao, "verificada_no_kernel")
            content, count = _render_module("DelegVerified", [asdict(finding)])
            self.assertEqual(count, 1)
            self.assertIn(
                "BrLaw.Evidencia.DelegacaoDecretoReservaLegalConfere", content
            )
            self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", content)

        # Validation rejects forged quote (with INPC limit) and mismatched materia
        base_dict = asdict(delegs[0])
        forged_limit = json.loads(json.dumps(base_dict))
        forged_limit["evidencias"][0]["trecho_exato"] = (
            "Art. 2º O valor da multa será fixado por Decreto, respeitando o mínimo de 10 UFM."
        )
        forged_limit["evidencias"][0]["fim"] = forged_limit["evidencias"][0][
            "inicio"
        ] + len(forged_limit["evidencias"][0]["trecho_exato"])
        with self.assertRaises(ValueError):
            _render_module("DelegBadLimit", [forged_limit])

        forged_materia = json.loads(json.dumps(base_dict))
        forged_materia["payload"]["materia"] = "reducaoTributaria"
        with self.assertRaises(ValueError):
            _render_module("DelegBadMateria", [forged_materia])

    def test_comando_alterador_divergente_extraction_validation_and_guards(
        self,
    ) -> None:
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
                meta = _make_meta(
                    9301, "LC", "9301", "2025-05-01", data_publicacao="2025-05-02"
                )
                achados, _ = _run_fixture([(meta, text)])
                hits = [
                    a for a in achados if a.categoria == "comando_alterador_divergente"
                ]
                self.assertEqual(len(hits), 1, f"{name}: got {hits}")
                self.assertEqual(hits[0].extracao, "verificada_no_kernel")
                self.assertEqual(hits[0].payload["art_comando"], exp_decl)
                self.assertEqual(hits[0].payload["art_transcrito"], exp_trans)
                content, count = _render_module("CmdDivPos", [asdict(hits[0])])
                self.assertEqual(count, 1)
                self.assertIn(
                    "BrLaw.Evidencia.ComandoAlteradorDivergenteConfere", content
                )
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
                meta = _make_meta(
                    9302, "LO", "9302", "2025-05-01", data_publicacao="2025-05-02"
                )
                achados, _ = _run_fixture([(meta, text)])
                hits = [
                    a for a in achados if a.categoria == "comando_alterador_divergente"
                ]
                self.assertEqual(hits, [], f"{name}: unexpectedly emitted {hits}")

        # Python validation rejects tampered verified evidence.
        meta = _make_meta(
            9303, "LC", "9303", "2025-05-01", data_publicacao="2025-05-02"
        )
        text = (
            "Art. 1º O Art. 122 da Lei Complementar nº 154/2024 passa a vigorar com a seguinte redação:\n"
            "“Art. 88. Novo texto.”\n"
        )
        achados, _ = _run_fixture([(meta, text)])
        base_dict = asdict(
            next(a for a in achados if a.categoria == "comando_alterador_divergente")
        )

        forged_equal = json.loads(json.dumps(base_dict))
        forged_equal["payload"]["art_transcrito"] = 12200
        with self.assertRaises(ValueError):
            _render_module("CmdDivBadEqual", [forged_equal])

        forged_plural = json.loads(json.dumps(base_dict))
        forged_plural["evidencias"][0]["trecho_exato"] = forged_plural["evidencias"][0][
            "trecho_exato"
        ].replace("O Art. 122", "Os Arts. 122")
        forged_plural["evidencias"][0]["fim"] = forged_plural["evidencias"][0][
            "inicio"
        ] + len(forged_plural["evidencias"][0]["trecho_exato"])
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


if __name__ == "__main__":
    unittest.main()
