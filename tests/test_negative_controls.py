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


if __name__ == "__main__":
    unittest.main()
