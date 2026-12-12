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


if __name__ == "__main__":
    unittest.main()
