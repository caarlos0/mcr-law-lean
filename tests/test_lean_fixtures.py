"""Opt-in Lean 4 kernel fixture tests and suite-discovery guardrails."""

from __future__ import annotations

import csv
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path
from unittest import mock

from scripts.analyze import analyze_corpus, write_results
from scripts.gen_lean import _render_module, generate_lean
from scripts.parse_norma import parse_norma_text
from scripts.sources.sapl import NormaMeta, save_catalog
from tests._fixtures import (
    _build_negative_control_cases,
    _load_generated_site,
    _make_meta,
    _run_fixture,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
DISCOVERY_ARGS = "python -m unittest discover -s tests -p 'test_lean_fixtures.py' -v"


def _require_lean_fixture_lake(tc: unittest.TestCase, reason: str) -> str:
    if os.environ.get("RUN_LEAN_FIXTURES") != "1":
        tc.skipTest(f"Set RUN_LEAN_FIXTURES=1 to {reason}")
    lake = shutil.which("lake")
    tc.assertIsNotNone(lake, "RUN_LEAN_FIXTURES=1 requires `lake` in PATH")
    assert lake is not None
    return lake


def _mk_synthetic_meta(
    sid: int, data: str = "2024-06-15", ano: int = 2024
) -> NormaMeta:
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


class TestLeanFixtureSuiteGuard(unittest.TestCase):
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

    def test_no_lean_fixture_gating_outside_this_module(self) -> None:
        tests_dir = REPO_ROOT / "tests"
        this_file = Path(__file__).resolve()
        offenders: list[str] = []
        for path in sorted(tests_dir.rglob("*.py")):
            if path.resolve() == this_file:
                continue
            source = path.read_text(encoding="utf-8")
            for token in ("_require_lean_fixture_lake", "RUN_LEAN_FIXTURES"):
                if token in source:
                    offenders.append(f"{path.relative_to(REPO_ROOT)}: {token}")
        self.assertEqual(
            offenders,
            [],
            "Lean fixture gating must live only in tests/test_lean_fixtures.py so Taskfile and CI auto-discover every Lean test.",
        )

    def test_taskfile_python_test_blocks_inherited_lean_fixture_opt_in(self) -> None:
        taskfile = (REPO_ROOT / "Taskfile.yaml").read_text(encoding="utf-8")
        test_block = re.search(r"(?ms)^  test:\n(.*?)(?=^  \S|\Z)", taskfile)
        fixtures_block = re.search(
            r"(?ms)^  test-lean-fixtures:\n(.*?)(?=^  \S|\Z)", taskfile
        )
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
        self.assertIn(
            "RUN_LEAN_FIXTURES=0 uv run python -m unittest discover -s tests -v",
            test_block.group(1),
        )
        build_pos = fixtures_block.group(1).find("lake build BrLaw")
        opt_in_cmd = f"RUN_LEAN_FIXTURES=1 uv run {DISCOVERY_ARGS}"
        opt_in_pos = fixtures_block.group(1).find(opt_in_cmd)
        self.assertGreaterEqual(build_pos, 0)
        self.assertGreater(opt_in_pos, build_pos)
        self.assertNotIn("tests.test_pipeline.", fixtures_block.group(1))

        ci_yml = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(
            encoding="utf-8"
        )
        lean_job = re.search(r"(?ms)^  lean:\n(.*?)(?=^  \S|\Z)", ci_yml)
        self.assertIsNotNone(lean_job)
        assert lean_job is not None
        ci_build_pos = lean_job.group(1).find("lake build BrLaw")
        ci_discover_cmd = f"uv run --locked {DISCOVERY_ARGS}"
        ci_discover_pos = lean_job.group(1).find(ci_discover_cmd)
        self.assertIn('RUN_LEAN_FIXTURES: "1"', lean_job.group(1))
        self.assertGreaterEqual(ci_build_pos, 0)
        self.assertGreater(ci_discover_pos, ci_build_pos)
        self.assertNotIn("tests.test_pipeline.", lean_job.group(1))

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
        self.assertRegex(
            check_block.group(1)[analyze_pos:], r'(?m)^\s+CLI_ARGS:\s*""\s*$'
        )

        task_bin = shutil.which("task")
        if task_bin:
            dry_analyze = subprocess.run(
                [task_bin, "--dry", "analyze", "--", "--workers", "1"],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                dry_analyze.returncode, 0, dry_analyze.stderr + dry_analyze.stdout
            )
            self.assertIn(
                "--verify-lean --workers 1", dry_analyze.stdout + dry_analyze.stderr
            )

            dry_check = subprocess.run(
                [task_bin, "--dry", "check", "--", "--dry-run"],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                dry_check.returncode, 0, dry_check.stderr + dry_check.stdout
            )
            combined = dry_check.stdout + dry_check.stderr
            self.assertIn("--verify-lean", combined)
            self.assertNotIn("--dry-run", combined)


class TestLeanKernelFixtures(unittest.TestCase):
    def test_verified_evidence_theorems_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(
            self, "verify extracted-evidence theorems under Lean"
        )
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
            self.assertEqual(
                a.extracao, "verificada_no_kernel", f"{a.categoria} was not verified"
            )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(verified, summary, out_dir)
            achados_path = out_dir / "achados.json"
            self.assertEqual(
                generate_lean(achados_path, root, module_name="ValidAll"), len(verified)
            )
            valid_lean = root / "BrLaw" / "Achados" / "ValidAll.lean"
            valid_code = valid_lean.read_text(encoding="utf-8")
            self.assertIn("BrLaw.Evidencia.DataExtraidaConfere", valid_code)
            self.assertIn("BrLaw.Evidencia.ArtigoFormatacaoLC95Confere", valid_code)
            self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", valid_code)

            ok = subprocess.run(
                [lake, "env", "lean", str(valid_lean)],
                cwd=REPO_ROOT,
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
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(
                bad.returncode,
                0,
                "Tampered DataExtraidaConfere theorem unexpectedly compiled",
            )

            # Bypass Python validation by mutating generated Lean literals for ArtigoFormatacaoLC95Confere.
            lc95_lean_mutations = [
                (
                    "lc95_tampered_numero",
                    " 10 true true 20240615 :=",
                    " 11 true true 20240615 :=",
                ),
                (
                    "lc95_tampered_cutoff",
                    '\\"data\\":\\"2024-06-15\\"',
                    '\\"data\\":\\"1998-05-27\\"',
                ),
                (
                    "lc95_tampered_origin",
                    'ponteiroJson := "/data"',
                    'ponteiroJson := "/data_publicacao"',
                ),
            ]
            for mut_name, old_lit, new_lit in lc95_lean_mutations:
                with self.subTest(lean_mutation=mut_name):
                    mut_code = valid_code.replace(old_lit, new_lit, 1)
                    self.assertNotEqual(mut_code, valid_code)
                    mut_lean = root / "BrLaw" / "Achados" / f"{mut_name}.lean"
                    mut_lean.write_text(mut_code, encoding="utf-8")
                    res = subprocess.run(
                        [lake, "env", "lean", str(mut_lean)],
                        cwd=REPO_ROOT,
                        capture_output=True,
                        text=True,
                    )
                    self.assertNotEqual(
                        res.returncode,
                        0,
                        f"Tampered ArtigoFormatacaoLC95Confere ({mut_name}) unexpectedly compiled",
                    )

            # High-symbol canonical Roman numeral (288 = CCLXXXVIII) must compile in Lean without fuel truncation.
            meta_288 = _mk_synthetic_meta(91288, data="2024-06-15", ano=2024)
            txt_288 = (
                "Art. 1º Regra:\n"
                "CCLXXXVIII - primeiro item duzentos e oitenta e oito;\n"
                "CCLXXXVIII - segundo item duzentos e oitenta e oito.\n"
            )
            ach_288, _ = analyze_corpus(
                [meta_288], {meta_288.urn: parse_norma_text(txt_288)}
            )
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
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                ok_288.returncode,
                0,
                f"Expected CCLXXXVIII DuplicadoExtraidoConfere theorem to compile:\n{ok_288.stdout}\n{ok_288.stderr}",
            )

            # Nonbreaking space (U+00A0) after Art. period must compile in Lean identically to Python.
            meta_nbsp = _mk_synthetic_meta(91289, data="2024-06-15", ano=2024)
            txt_nbsp = "Art.\u00a01º Um.\nArt. 3º Três.\n"
            ach_nbsp, _ = analyze_corpus(
                [meta_nbsp], {meta_nbsp.urn: parse_norma_text(txt_nbsp)}
            )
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
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                ok_nbsp.returncode,
                0,
                f"Expected U+00A0 SaltoExtraidoConfere theorem to compile:\n{ok_nbsp.stdout}\n{ok_nbsp.stderr}",
            )

            # Compact Roman hyphen (e.g. "V- ações;", "VII-", "XI-") must compile in Lean identically to Python.
            meta_compact = _mk_synthetic_meta(91291, data="2024-06-15", ano=2024)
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
            code_compact, count_compact = _render_module(
                "CompactHyphen", [asdict(dup_compact[0])]
            )
            self.assertEqual(count_compact, 1)
            self.assertIn("BrLaw.Evidencia.DuplicadoExtraidoConfere", code_compact)
            self.assertIn(".inciso [500]", code_compact)
            lean_compact = root / "BrLaw" / "Achados" / "CompactHyphen.lean"
            lean_compact.write_text(code_compact, encoding="utf-8")
            ok_compact = subprocess.run(
                [lake, "env", "lean", "-M", "2048", str(lean_compact)],
                cwd=REPO_ROOT,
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
            meta_long = _mk_synthetic_meta(91290, data="2024-06-15", ano=2024)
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
            ach_long, _ = analyze_corpus(
                [meta_long], {meta_long.urn: parse_norma_text(txt_long)}
            )
            dup_long = [a for a in ach_long if a.categoria == "numeracao_duplicada"]
            self.assertEqual(len(dup_long), 1)
            self.assertEqual(dup_long[0].extracao, "verificada_no_kernel")
            code_long, count_long = _render_module("LongRecorte", [asdict(dup_long[0])])
            self.assertEqual(count_long, 1)
            self.assertIn("trechoPartes := [", code_long)
            self.assertIn('trechoExato := "", ', code_long)
            self.assertIn(
                "BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes", code_long
            )
            self.assertIn("decide +kernel", code_long)
            self.assertNotIn("native_decide", code_long)
            self.assertNotIn("sorry", code_long)
            self.assertNotIn("axiom ", code_long)
            lean_long = root / "BrLaw" / "Achados" / "LongRecorte.lean"
            lean_long.write_text(code_long, encoding="utf-8")
            ok_long = subprocess.run(
                [lake, "env", "lean", "-M", "2048", str(lean_long)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                ok_long.returncode,
                0,
                f"Expected ~6.9k-char chunked DuplicadoExtraidoConfere theorem to compile under -M 2048:\n{ok_long.stdout}\n{ok_long.stderr}",
            )

            meta_single = _mk_synthetic_meta(91295, data="2024-06-15", ano=2024)
            txt_single = (
                "Art. 1º "
                + ("disposição regulamentar " * 305)
                + "\nArt. 1º Repetição após linha física longa única.\n"
            )
            self.assertGreater(len(txt_single), 7000)
            self.assertLess(len(txt_single), 8192)
            ach_single, _ = analyze_corpus(
                [meta_single], {meta_single.urn: parse_norma_text(txt_single)}
            )
            dup_single = [a for a in ach_single if a.categoria == "numeracao_duplicada"]
            self.assertEqual(len(dup_single), 1)
            self.assertEqual(dup_single[0].extracao, "verificada_no_kernel")
            code_single, count_single = _render_module(
                "LongSingleLineRecorte", [asdict(dup_single[0])]
            )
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
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                ok_single.returncode,
                0,
                f"Expected ~7.3k-char single-line DuplicadoExtraidoConfere theorem to compile under -M 2048:\n{ok_single.stdout}\n{ok_single.stderr}",
            )

            meta_acc = _mk_synthetic_meta(91297, data="2024-06-15", ano=2024)
            txt_acc = (
                "Art. 1º Disposições gerais:\n"
                "I - primeira regra municipal.\n"
                + ("Observação complementar de controle interno.\n" * 6)
                + "Observação (revogådo).\n"
                + "I - primeira regra repetida.\n"
            )
            self.assertGreater(len(txt_acc.encode("utf-8")), 192)
            ach_acc, _ = analyze_corpus(
                [meta_acc], {meta_acc.urn: parse_norma_text(txt_acc)}
            )
            dup_acc = [a for a in ach_acc if a.categoria == "inciso_duplicado"]
            self.assertEqual(len(dup_acc), 1)
            self.assertEqual(dup_acc[0].extracao, "verificada_no_kernel")
            code_acc, count_acc = _render_module(
                "AccentedRevokedMarker", [asdict(dup_acc[0])]
            )
            self.assertEqual(count_acc, 1)
            self.assertIn("trechoPartes := [", code_acc)
            self.assertIn("(.texto, true)", code_acc)
            self.assertIn("decide +kernel", code_acc)
            lean_acc = root / "BrLaw" / "Achados" / "AccentedRevokedMarker.lean"
            lean_acc.write_text(code_acc, encoding="utf-8")
            ok_acc = subprocess.run(
                [lake, "env", "lean", "-M", "2048", str(lean_acc)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                ok_acc.returncode,
                0,
                f"Expected chunked duplicate-inciso theorem with accented '(revogådo)' marker to compile under -M 2048:\n{ok_acc.stdout}\n{ok_acc.stderr}",
            )

    def test_corpus_active_rows_verify_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(self, "verify real corpus rows under Lean")
        if not (REPO_ROOT / "data" / "mcr").is_dir():
            self.skipTest("data/mcr/ corpus cache not present")
        corpus_path = REPO_ROOT / "resultados" / "achados.json"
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
            in_path.write_text(
                json.dumps(selected, ensure_ascii=False), encoding="utf-8"
            )
            n = generate_lean(in_path, root, module_name="CorpusVerified")
            self.assertEqual(n, len(selected))
            lean_file = root / "BrLaw" / "Achados" / "CorpusVerified.lean"
            lean_code = lean_file.read_text(encoding="utf-8")
            self.assertNotIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", lean_code)
            res = subprocess.run(
                [lake, "env", "lean", str(lean_file)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)

    def test_negative_control_theorems_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(
            self, "verify negative-control theorems under Lean"
        )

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

        with tempfile.TemporaryDirectory() as tmp:
            shard = Path(tmp) / "NegativeControls.lean"
            shard.write_text(content, encoding="utf-8")
            res = subprocess.run(
                [lake, "env", "lean", str(shard)],
                cwd=REPO_ROOT,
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
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(
                bad_res.returncode, 0, "Expected Lean to reject flipped proposition"
            )

    def test_verify_lean_cli_publishes_kernel_verified(self) -> None:
        _require_lean_fixture_lake(
            self, "verify CLI --verify-lean promotion under Lean"
        )
        from scripts import run_mcr

        meta = _make_meta(
            7002, "LO", "7002", "2024-03-01", data_publicacao="2024-03-02"
        )
        text = "Art. 1º O prazo encerra em 31 de abril de 2024.\n"

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("lakefile.toml", "lean-toolchain", "BrLaw.lean"):
                shutil.copy2(REPO_ROOT / name, root / name)
            shutil.copytree(
                REPO_ROOT / "BrLaw",
                root / "BrLaw",
                ignore=shutil.ignore_patterns("Achados", "Achados.lean"),
            )

            data_dir = root / "data" / "mcr"
            txt_dir = data_dir / "txt"
            txt_dir.mkdir(parents=True, exist_ok=True)
            save_catalog([meta], data_dir / "catalog.json")
            (txt_dir / f"{meta.source_id}.txt").write_text(text, encoding="utf-8")

            with (
                mock.patch.object(
                    run_mcr,
                    "iter_normas",
                    side_effect=AssertionError("unexpected live fetch"),
                ),
                mock.patch.object(
                    run_mcr,
                    "download_pdf",
                    side_effect=AssertionError("unexpected PDF download"),
                ),
            ):
                run_mcr.main(
                    [
                        "--tipos",
                        "1",
                        "--skip-fetch",
                        "--skip-download",
                        "--no-ocr",
                        "--verify-lean",
                    ],
                    repo_root=root,
                )

            out_dir = root / "resultados"
            persisted_json = json.loads(
                (out_dir / "achados.json").read_text(encoding="utf-8")
            )
            self.assertEqual(len(persisted_json), 1)
            self.assertEqual(persisted_json[0]["categoria"], "data_impossivel")
            self.assertEqual(persisted_json[0]["evidencia"], "kernel_verified")

            with (out_dir / "achados.csv").open(
                "r", encoding="utf-8", newline=""
            ) as fp:
                csv_rows = list(csv.DictReader(fp))
            self.assertEqual(len(csv_rows), 1)
            self.assertEqual(csv_rows[0]["evidencia"], "kernel_verified")

            embedded_rows = _load_generated_site(root / "docs" / "index.html")[
                "payload"
            ]["rows"]
            self.assertEqual(len(embedded_rows), 1)
            self.assertEqual(embedded_rows[0]["evidencia"], "kernel_verified")

    def test_nbsp_repeal_witness_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(
            self, "verify U+00A0 repeal witness under Lean kernel"
        )
        lo_base = _make_meta(100, "LO", "10", "2010-05-10")
        lo_qual = _make_meta(101, "LO", "20", "2015-03-01")
        lo_src = _make_meta(102, "LO", "30", "2020-08-10")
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
        with tempfile.TemporaryDirectory() as tmp:
            nbsp_file = Path(tmp) / "nbsp_repeal.lean"
            nbsp_file.write_text(nbsp_lean, encoding="utf-8")
            res_nbsp = subprocess.run(
                [lake, "env", "lean", str(nbsp_file)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                res_nbsp.returncode, 0, res_nbsp.stdout + "\n" + res_nbsp.stderr
            )

    def test_dl_quorum_witness_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(
            self, "verify DL quorum witness under Lean kernel"
        )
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
        with tempfile.TemporaryDirectory() as tmp:
            dl_file = Path(tmp) / "dl_quorum.lean"
            dl_file.write_text(dl_lean, encoding="utf-8")
            res_dl = subprocess.run(
                [lake, "env", "lean", str(dl_file)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_dl.returncode, 0, res_dl.stdout + "\n" + res_dl.stderr)

    def test_five_witness_categories_tampering_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(
            self, "verify tampering rejection for all 5 new kernel witness categories"
        )
        cases_by_name = {c["name"]: c for c in _build_negative_control_cases()}
        targets = [
            ("revogacao_duplicada", "20150301 20180615", "20150301 20150301"),
            ("remissao_futura", "20180615 20220120", "20220120 20180615"),
            ("remissao_norma_revogada", ".jaQuebradaNaOrigem", ".vigente"),
            (
                "remissao_artigo_revogado_external_repeal",
                " 200 0 .jaQuebradaNaOrigem",
                " 200 0 .vigente",
            ),
            (
                "quorum_insuficiente",
                " 13 7 6 5 1 9801 8101 :=",
                " 13 7 7 5 1 9801 8101 :=",
            ),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for name, old_tok, new_tok in targets:
                with self.subTest(case=name):
                    case = cases_by_name[name]
                    achados, _ = _run_fixture(
                        case["bad"],
                        quorum_config=case.get("quorum_config"),
                        votacoes=case.get("votacoes_bad"),
                    )
                    finding = next(
                        a for a in achados if a.categoria == case["categoria"]
                    )
                    self.assertEqual(finding.extracao, "verificada_no_kernel")
                    finding.id = "TM-00001"
                    finding.teorema = f"tm_{name}"
                    content, count = _render_module("TamperCheck", [asdict(finding)])
                    self.assertEqual(count, 1)

                    good_file = Path(tmp) / f"{name}_good.lean"
                    good_file.write_text(content, encoding="utf-8")
                    ok = subprocess.run(
                        [lake, "env", "lean", str(good_file)],
                        cwd=REPO_ROOT,
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(ok.returncode, 0, ok.stdout + "\n" + ok.stderr)

                    tampered = content.replace(old_tok, new_tok, 1)
                    self.assertNotEqual(
                        tampered,
                        content,
                        f"Replacement token {old_tok!r} not found in {name}",
                    )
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
                    neg_ok = subprocess.run(
                        [lake, "env", "lean", str(bad_file)],
                        cwd=REPO_ROOT,
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(
                        neg_ok.returncode,
                        0,
                        f"Expected kernel to prove ¬(tampered {name}):\n{neg_ok.stdout}\n{neg_ok.stderr}",
                    )

    def test_duplicates_and_generic_repeal_tampering_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(
            self,
            "verify Lean kernel tampering for fallback duplicates and generic repeal",
        )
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
            (
                "numeracao_duplicada",
                "artigos_ordem",
                [100, 200, 100, 300, 200],
                [100, 200],
            ),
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
                    ok = subprocess.run(
                        [lake, "env", "lean", str(good_file)],
                        cwd=REPO_ROOT,
                        capture_output=True,
                        text=True,
                    )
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
                        bad = subprocess.run(
                            [lake, "env", "lean", str(bad_file)],
                            cwd=REPO_ROOT,
                            capture_output=True,
                            text=True,
                        )
                        self.assertNotEqual(
                            bad.returncode,
                            0,
                            f"Tampered fallback duplicate ({cat}/{mut_name}) unexpectedly compiled",
                        )

            # Generic repeal clause positive + negative tampering controls under Lean kernel.
            meta = _make_meta(
                9202, "LO", "9202", "2001-04-27", data_publicacao="2001-04-28"
            )
            text = (
                "Art. 1º Disposição.\nArt. 2º Revogam-se as disposições em contrário.\n"
            )
            achados, _ = _run_fixture([(meta, text)])
            rev_gen = next(
                a for a in achados if a.categoria == "clausula_revogacao_generica"
            )
            rev_gen.id = "RG-00001"
            rev_gen.teorema = "rg_00001"
            rg_content, _ = _render_module("RevGenCheck", [asdict(rev_gen)])
            rg_good = Path(tmp) / "rev_gen_good.lean"
            rg_good.write_text(rg_content, encoding="utf-8")
            rg_ok = subprocess.run(
                [lake, "env", "lean", str(rg_good)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(rg_ok.returncode, 0, rg_ok.stdout + "\n" + rg_ok.stderr)

            for mut_name, repls in (
                (
                    "unrelated_phrase",
                    [
                        (
                            "Revogam-se as disposições em contrário",
                            "Esta Lei entra em vigor na data",
                        )
                    ],
                ),
                (
                    "pre_cutoff_date",
                    [
                        ('\\"data\\":\\"2001-04-27\\"', '\\"data\\":\\"2001-04-26\\"'),
                        (" 20010427 :=", " 20010426 :="),
                    ],
                ),
                ("mismatched_source", [("sourceId := 9202", "sourceId := 9999")]),
            ):
                with self.subTest(generic_repeal_mutation=mut_name):
                    mut_code = rg_content
                    for old_tok, new_tok in repls:
                        updated = mut_code.replace(old_tok, new_tok, 1)
                        self.assertNotEqual(
                            updated, mut_code, f"Token {old_tok!r} not found"
                        )
                        mut_code = updated
                    mut_file = Path(tmp) / f"rev_gen_{mut_name}.lean"
                    mut_file.write_text(mut_code, encoding="utf-8")
                    mut_res = subprocess.run(
                        [lake, "env", "lean", str(mut_file)],
                        cwd=REPO_ROOT,
                        capture_output=True,
                        text=True,
                    )
                    self.assertNotEqual(
                        mut_res.returncode,
                        0,
                        f"Tampered ClausulaRevogacaoGenericaConfere ({mut_name}) unexpectedly compiled",
                    )

            # Minimum-wage indexation positive + negative tampering controls under Lean kernel.
            sm_meta = _make_meta(
                9303, "LO", "9303", "2023-03-16", data_publicacao="2023-03-17"
            )
            sm_text = "Art. 1º Fica instituída subvenção financeira de até 5 (cinco) salários mínimos vigentes.\n"
            sm_achados, _ = _run_fixture([(sm_meta, sm_text)])
            vsm = next(
                a for a in sm_achados if a.categoria == "vinculacao_salario_minimo"
            )
            vsm.id = "SM-00001"
            vsm.teorema = "sm_00001"
            sm_content, _ = _render_module("VincSMCheck", [asdict(vsm)])
            sm_good = Path(tmp) / "vsm_good.lean"
            sm_good.write_text(sm_content, encoding="utf-8")
            sm_ok = subprocess.run(
                [lake, "env", "lean", str(sm_good)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(sm_ok.returncode, 0, sm_ok.stdout + "\n" + sm_ok.stderr)

            for mut_name, repls in (
                (
                    "administrative_fine",
                    [
                        (
                            "subvenção financeira de até 5 (cinco) salários mínimos",
                            "multa administrativa de até 5 (cinco) salários mínimos",
                        )
                    ],
                ),
                (
                    "negated_indexation",
                    [
                        (
                            "subvenção financeira de até 5 (cinco) salários mínimos",
                            "adicional de insalubridade não será calculado com base no salário mínimo",
                        ),
                        ("50000⟩ :=", "10000⟩ :="),
                    ],
                ),
                (
                    "negated_nao_tem_base",
                    [
                        (
                            "subvenção financeira de até 5 (cinco) salários mínimos",
                            "adicional de insalubridade não tem como base de cálculo o salário mínimo",
                        ),
                        ("50000⟩ :=", "10000⟩ :="),
                    ],
                ),
                (
                    "sem_qualquer_vinculacao",
                    [
                        (
                            "subvenção financeira de até 5 (cinco) salários mínimos",
                            "auxílio será pago em valor fixo, sem qualquer vinculação ao salário mínimo",
                        ),
                        ("50000⟩ :=", "10000⟩ :="),
                    ],
                ),
                (
                    "income_criterion",
                    [
                        (
                            "subvenção financeira de até 5 (cinco) salários mínimos",
                            "renda familiar de até 5 (cinco) salários mínimos",
                        )
                    ],
                ),
                ("tampered_bps", [("50000⟩ :=", "60000⟩ :=")]),
                (
                    "pre_cf88_date",
                    [
                        ('\\"data\\":\\"2023-03-16\\"', '\\"data\\":\\"1988-10-04\\"'),
                        ("⟨20230316,", "⟨19881004,"),
                    ],
                ),
                ("mismatched_source", [("sourceId := 9303", "sourceId := 9999")]),
            ):
                with self.subTest(vinculacao_sm_mutation=mut_name):
                    mut_code = sm_content
                    for old_tok, new_tok in repls:
                        updated = mut_code.replace(old_tok, new_tok, 1)
                        self.assertNotEqual(
                            updated, mut_code, f"Token {old_tok!r} not found"
                        )
                        mut_code = updated
                    mut_file = Path(tmp) / f"vsm_{mut_name}.lean"
                    mut_file.write_text(mut_code, encoding="utf-8")
                    mut_res = subprocess.run(
                        [lake, "env", "lean", str(mut_file)],
                        cwd=REPO_ROOT,
                        capture_output=True,
                        text=True,
                    )
                    self.assertNotEqual(
                        mut_res.returncode,
                        0,
                        f"Tampered VinculacaoSalarioMinimoConfere ({mut_name}) unexpectedly compiled",
                    )

    def test_anterioridade_tributaria_tampering_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(
            self,
            "verify Lean kernel positive and tampering proofs for anterioridade_e_irretroatividade_tributaria",
        )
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
        hit = next(
            a
            for a in achados
            if a.categoria == "anterioridade_e_irretroatividade_tributaria"
        )
        hit.id = "AT-00001"
        hit.teorema = "at_00001"
        content, _ = _render_module("AntTribCheck", [asdict(hit)])

        with tempfile.TemporaryDirectory() as tmp:
            good_file = Path(tmp) / "ant_trib_good.lean"
            good_file.write_text(content, encoding="utf-8")
            ok = subprocess.run(
                [lake, "env", "lean", str(good_file)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(ok.returncode, 0, ok.stdout + "\n" + ok.stderr)

            for mut_name, repls in (
                (
                    "unrelated_tax_clause",
                    [
                        (
                            "taxa de fiscalização municipal",
                            "disposição administrativa geral",
                        )
                    ],
                ),
                (
                    "disclosure_only_clause",
                    [
                        (
                            "Fica instituída a taxa de fiscalização municipal no valor de R$ 100,00.",
                            "O boleto da taxa de fiscalização municipal deverá informar o prazo de pagamento.",
                        )
                    ],
                ),
                (
                    "unrelated_vigencia",
                    [
                        (
                            "entra em vigor na data de sua publicação",
                            "terá regulamentação posterior",
                        )
                    ],
                ),
                (
                    "compliant_dates",
                    [
                        (
                            "Data.mk 2019 10 16, BrLaw.Regras.Data.mk 2019 10 16",
                            "Data.mk 2019 9 1, BrLaw.Regras.Data.mk 2020 1 1",
                        ),
                        (
                            '\\"data_publicacao\\":\\"2019-10-16\\"',
                            '\\"data_publicacao\\":\\"2019-09-01\\"',
                        ),
                    ],
                ),
                ("mismatched_source", [("sourceId := 9305", "sourceId := 9999")]),
            ):
                with self.subTest(anterioridade_mutation=mut_name):
                    mut_code = content
                    for old_tok, new_tok in repls:
                        updated = mut_code.replace(old_tok, new_tok, 1)
                        self.assertNotEqual(
                            updated, mut_code, f"Token {old_tok!r} not found"
                        )
                        mut_code = updated
                    mut_file = Path(tmp) / f"ant_trib_{mut_name}.lean"
                    mut_file.write_text(mut_code, encoding="utf-8")
                    mut_res = subprocess.run(
                        [lake, "env", "lean", str(mut_file)],
                        cwd=REPO_ROOT,
                        capture_output=True,
                        text=True,
                    )
                    self.assertNotEqual(
                        mut_res.returncode,
                        0,
                        f"Tampered AnterioridadeTributariaConfere ({mut_name}) unexpectedly compiled",
                    )

    def test_despesa_pessoal_periodo_eleitoral_lrf_tampering_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(
            self, "verify Lean kernel tampering for LRF art. 21"
        )
        fixtures = [
            (
                _make_meta(
                    9311,
                    "LO",
                    "9311",
                    "2016-07-15",
                    ementa="Fixa subsídios do Prefeito.",
                ),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.000,00.\n"
                "Gabinete, em 15 de julho de 2016.\n",
            ),
            (
                _make_meta(
                    9312,
                    "LO",
                    "9312",
                    "2020-10-08",
                    ementa="Define os subsídios do Prefeito.",
                ),
                "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.535,60.\n"
                "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2021.\n"
                "Gabinete, em 08 de outubro de 2020.\n",
            ),
        ]
        achados, _ = _run_fixture(fixtures)
        lrf = next(
            a for a in achados if a.categoria == "despesa_pessoal_periodo_eleitoral_lrf"
        )
        lrf.id = "LRF-00001"
        lrf.teorema = "lrf_00001"
        lrf_content, _ = _render_module("LrfKernelCheck", [asdict(lrf)])

        with tempfile.TemporaryDirectory() as tmp:
            good_file = Path(tmp) / "lrf_good.lean"
            good_file.write_text(lrf_content, encoding="utf-8")
            ok = subprocess.run(
                [lake, "env", "lean", str(good_file)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(ok.returncode, 0, ok.stdout + "\n" + ok.stderr)

            for mut_name, repls in (
                (
                    "forged_formula",
                    [("sanciono a seguinte LEI", "aprovou a seguinte LEI")],
                ),
                (
                    "reduction_not_increase",
                    [("R$ 26.535,60", "R$ 25.000,00"), (" 2653560 :=", " 2500000 :=")],
                ),
                (
                    "non_earlier_baseline",
                    [
                        ('\\"data\\":\\"2016-07-15\\"', '\\"data\\":\\"2020-10-08\\"'),
                        (" 20160715 ", " 20201008 "),
                    ],
                ),
                ("mismatched_source", [("sourceId := 9312", "sourceId := 9999")]),
            ):
                with self.subTest(lrf_mutation=mut_name):
                    mut_code = lrf_content
                    for old_tok, new_tok in repls:
                        updated = mut_code.replace(old_tok, new_tok, 1)
                        self.assertNotEqual(
                            updated, mut_code, f"Token {old_tok!r} not found"
                        )
                        mut_code = updated
                    mut_file = Path(tmp) / f"lrf_{mut_name}.lean"
                    mut_file.write_text(mut_code, encoding="utf-8")
                    mut_res = subprocess.run(
                        [lake, "env", "lean", str(mut_file)],
                        cwd=REPO_ROOT,
                        capture_output=True,
                        text=True,
                    )
                    self.assertNotEqual(
                        mut_res.returncode,
                        0,
                        f"Tampered DespesaPessoalPeriodoEleitoralLrfConfere ({mut_name}) unexpectedly compiled",
                    )

    def test_delegacao_decreto_reserva_legal_tampering_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(
            self,
            "verify Lean kernel proofs and tampering for delegacao_decreto_reserva_legal",
        )
        meta = _make_meta(
            9310, "LO", "9310", "2023-10-05", data_publicacao="2023-10-10"
        )
        text = (
            "Art. 1º Obrigação.\n"
            "Art. 2º A fixação do valor da multa será definida pelo Poder Executivo através de Decreto.\n"
        )
        achados, _ = _run_fixture([(meta, text)])
        deleg = next(
            a for a in achados if a.categoria == "delegacao_decreto_reserva_legal"
        )
        deleg.id = "DD-00001"
        deleg.teorema = "dd_00001"
        dd_content, _ = _render_module("DelegCheck", [asdict(deleg)])
        with tempfile.TemporaryDirectory() as tmp:
            dd_good = Path(tmp) / "deleg_good.lean"
            dd_good.write_text(dd_content, encoding="utf-8")
            dd_ok = subprocess.run(
                [lake, "env", "lean", str(dd_good)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(dd_ok.returncode, 0, dd_ok.stdout + "\n" + dd_ok.stderr)

            for mut_name, repls in (
                (
                    "procedural_regulation",
                    [
                        (
                            "Art. 2º A fixação do valor da multa será definida pelo Poder Executivo através de Decreto.",
                            "Art. 2º O Poder Executivo regulamentará esta Lei por Decreto no prazo de 90 dias.",
                        )
                    ],
                ),
                (
                    "prohibited_delegation",
                    [
                        (
                            "Art. 2º A fixação do valor da multa será definida pelo Poder Executivo através de Decreto.",
                            "Art. 2º É vedado ao Poder Executivo fixar por Decreto o valor da multa.",
                        )
                    ],
                ),
                (
                    "with_legal_range",
                    [
                        (
                            "Art. 2º A fixação do valor da multa será definida pelo Poder Executivo através de Decreto.",
                            "Art. 2º A fixação do valor da multa será definida por Decreto entre o mínimo de 10 e máximo de 100 UFM.",
                        )
                    ],
                ),
                (
                    "fractional_percent_range",
                    [
                        (
                            "Art. 2º A fixação do valor da multa será definida pelo Poder Executivo através de Decreto.",
                            "Art. 2º O valor da multa será fixado por Decreto entre 0,5% e 2,5% do valor da operação.",
                        )
                    ],
                ),
                (
                    "wrong_materia",
                    [
                        (
                            "materia := .fixacaoMultaSemFaixa",
                            "materia := .reducaoTributaria",
                        )
                    ],
                ),
                (
                    "limite_true",
                    [
                        (
                            "possuiLimiteInflacaoOuFaixaLegal := false",
                            "possuiLimiteInflacaoOuFaixaLegal := true",
                        )
                    ],
                ),
            ):
                with self.subTest(delegation_mutation=mut_name):
                    mut_code = dd_content
                    for old_tok, new_tok in repls:
                        updated = mut_code.replace(old_tok, new_tok, 1)
                        self.assertNotEqual(
                            updated, mut_code, f"Token {old_tok!r} not found"
                        )
                        mut_code = updated
                    mut_file = Path(tmp) / f"deleg_{mut_name}.lean"
                    mut_file.write_text(mut_code, encoding="utf-8")
                    mut_res = subprocess.run(
                        [lake, "env", "lean", str(mut_file)],
                        cwd=REPO_ROOT,
                        capture_output=True,
                        text=True,
                    )
                    self.assertNotEqual(
                        mut_res.returncode,
                        0,
                        f"Tampered DelegacaoDecretoReservaLegalConfere ({mut_name}) unexpectedly compiled",
                    )

    def test_comando_alterador_divergente_tampering_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(
            self,
            "verify Lean kernel proofs and tampering for comando_alterador_divergente",
        )
        with tempfile.TemporaryDirectory() as tmp:
            # Divergent amending command positive + negative tampering controls under Lean kernel.
            cmd_meta = _make_meta(
                9203, "LC", "9203", "2025-05-10", data_publicacao="2025-05-11"
            )
            cmd_text = (
                "Art. 1º O Art. 122 da Lei Complementar nº 154/2024 passa a vigorar com a seguinte alteração:\n"
                "“Art. 88. Ao ocupante do cargo fica assegurada a vantagem.”\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
            )
            cmd_achados, _ = _run_fixture([(cmd_meta, cmd_text)])
            cmd_f = next(
                a for a in cmd_achados if a.categoria == "comando_alterador_divergente"
            )
            cmd_f.id = "CD-00001"
            cmd_f.teorema = "cd_00001"
            cd_content, _ = _render_module("CmdDivCheck", [asdict(cmd_f)])
            cd_good = Path(tmp) / "cmd_div_good.lean"
            cd_good.write_text(cd_content, encoding="utf-8")
            cd_ok = subprocess.run(
                [lake, "env", "lean", str(cd_good)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(cd_ok.returncode, 0, cd_ok.stdout + "\n" + cd_ok.stderr)

            for mut_name, repls in (
                (
                    "equal_articles",
                    [
                        ("“Art. 88.", "“Art. 122."),
                        ("artTranscrito := 8800", "artTranscrito := 12200"),
                    ],
                ),
                ("plural_command", [("O Art. 122", "Os Arts. 122")]),
                (
                    "insertion_anchor",
                    [("O Art. 122", "Fica acrescido, após o Art. 122")],
                ),
                ("missing_art_prefix", [("“Art. 88.", "“Art 88.")]),
                (
                    "mismatched_art_transcrito",
                    [("artTranscrito := 8800", "artTranscrito := 9900")],
                ),
                (
                    "intervening_unquoted_art",
                    [
                        (
                            "alteração:\\n“Art. 88.",
                            "alteração:\\nArt. 2º Outro.\\n“Art. 88.",
                        )
                    ],
                ),
            ):
                with self.subTest(comando_alterador_mutation=mut_name):
                    mut_code = cd_content
                    for old_tok, new_tok in repls:
                        updated = mut_code.replace(old_tok, new_tok, 1)
                        self.assertNotEqual(
                            updated, mut_code, f"Token {old_tok!r} not found"
                        )
                        mut_code = updated
                    mut_file = Path(tmp) / f"cmd_div_{mut_name}.lean"
                    mut_file.write_text(mut_code, encoding="utf-8")
                    mut_res = subprocess.run(
                        [lake, "env", "lean", str(mut_file)],
                        cwd=REPO_ROOT,
                        capture_output=True,
                        text=True,
                    )
                    self.assertNotEqual(
                        mut_res.returncode,
                        0,
                        f"Tampered ComandoAlteradorDivergenteConfere ({mut_name}) unexpectedly compiled",
                    )

            # Real suffix mismatch with coupled en-dash compiles cleanly under Lean kernel.
            dash_meta = _make_meta(
                9204, "LC", "9204", "2025-05-12", data_publicacao="2025-05-13"
            )
            dash_text = (
                "Art. 1º O art. 10-A da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n"
                "“Art. 10–B. Novo texto.”\n"
            )
            dash_achados, _ = _run_fixture([(dash_meta, dash_text)])
            dash_f = next(
                a for a in dash_achados if a.categoria == "comando_alterador_divergente"
            )
            dash_f.id = "CD-00002"
            dash_f.teorema = "cd_00002"
            dash_content, _ = _render_module("CmdDivDashCheck", [asdict(dash_f)])
            dash_good = Path(tmp) / "cmd_div_dash_good.lean"
            dash_good.write_text(dash_content, encoding="utf-8")
            dash_ok = subprocess.run(
                [lake, "env", "lean", str(dash_good)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                dash_ok.returncode, 0, dash_ok.stdout + "\n" + dash_ok.stderr
            )

    def test_colisao_normativa_simultanea_lean_kernel_check(self) -> None:
        lake = _require_lean_fixture_lake(
            self, "verify colisao_normativa_simultanea under Lean"
        )
        base = _make_meta(42, "LC", "26", "2002-12-19", data_publicacao="2002-12-20")
        m_lo = _make_meta(
            10352, "LO", "5251", "2021-06-29", data_publicacao="2021-06-29"
        )
        m_lc = _make_meta(
            10353, "LC", "129", "2021-06-29", data_publicacao="2021-06-29"
        )
        m_self = _make_meta(
            10354, "LC", "130", "2021-07-05", data_publicacao="2021-07-06"
        )
        achados, _ = _run_fixture(
            [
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
            ]
        )
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(len(hits), 2)
        items = [asdict(h) for h in hits]
        content, count = _render_module("ColisaoFixture", items)
        self.assertEqual(count, 2)
        self.assertIn("BrLaw.Regras.colisaoMesmaData", content)
        self.assertIn("BrLaw.Regras.autocontradicaoMesmoAto", content)

        with tempfile.TemporaryDirectory() as tmp:
            shard = Path(tmp) / "ColisaoFixture.lean"
            shard.write_text(content, encoding="utf-8")
            res = subprocess.run(
                [lake, "env", "lean", str(shard)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stdout + "\n" + res.stderr)

    def test_remissao_dispositivo_duplicado_under_lean(self) -> None:
        lake = _require_lean_fixture_lake(
            self, "verify Lean kernel proofs for remissao_dispositivo_duplicado"
        )

        # 1) Short internal explicit
        m_int = _make_meta(
            8401, "LO", "401", "2024-06-15", data_publicacao="2024-06-16"
        )
        t_int = (
            "Art. 1º Aplica-se o art. 2º desta Lei.\n"
            "Art. 2º Primeira regra.\n"
            "Art. 2º Segunda regra.\n"
        )
        # 2) External cross-law
        m_ext_tgt = _make_meta(
            8402, "LO", "402", "2010-05-10", data_publicacao="2010-05-11"
        )
        t_ext_tgt = (
            "Art. 1º Base.\n"
            "Art. 2º Caput:\n"
            "I - primeiro inciso A;\n"
            "I - primeiro inciso B.\n"
        )
        m_ext_src = _make_meta(
            8403, "LO", "403", "2024-06-15", data_publicacao="2024-06-16"
        )
        t_ext_src = "Art. 1º Aplica-se o inciso I do art. 2º da Lei nº 402/2010.\n"
        # 3) Chunked (> 192 UTF-8 bytes) target recorte
        filler = (
            "Texto administrativo extenso para forçar divisão em partes no recorte estrutural. "
            * 4
        )
        m_chunk = _make_meta(
            8404, "LO", "404", "2024-06-15", data_publicacao="2024-06-16"
        )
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
        items = [
            asdict(a)
            for a in achados
            if a.categoria == "remissao_dispositivo_duplicado"
        ]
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
            ok = subprocess.run(
                [lake, "env", "lean", str(good_file)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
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
            neg_res = subprocess.run(
                [lake, "env", "lean", str(neg_file)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                neg_res.returncode, 0, neg_res.stdout + "\n" + neg_res.stderr
            )


if __name__ == "__main__":
    unittest.main()
