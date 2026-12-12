"""Unit tests for the BrLaw Python pipeline."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts.extract_text import looks_like_bad_ocr
from scripts.sources.sapl import NormaMeta


class TestOcrPipelineUpgrade(unittest.TestCase):
    def test_looks_like_bad_ocr_catches_lo_870_1972_patterns_and_avoids_clean_false_positives(
        self,
    ) -> None:
        from scripts.extract_text import (
            count_digit_letter_swaps,
            count_mixed_case_ocr_words,
            score_ocr_quality,
        )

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
        swift_path = (
            Path(__file__).resolve().parent.parent / "scripts" / "vision_ocr.swift"
        )
        src = swift_path.read_text(encoding="utf-8")
        self.assertIn('["pt-BR", "en-US"]', src)
        self.assertNotIn('"pt",', src)
        self.assertNotIn(', "pt"', src)

    def test_vision_error_and_incomplete_pages_fallback_to_tesseract_with_warnings(
        self,
    ) -> None:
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
                warnings=[
                    "vision_error: page 1 (.up): nilError",
                    "vision_incomplete_pages: 0/1 pages with text",
                ],
                complete=False,
            )
            tess_ok_attempt = extract_text._OcrAttempt(
                text=clean_text,
                engine="tesseract",
                engine_version="tesseract 5.5.5",
                settings={
                    "lang": "por",
                    "dpi": 220,
                    "psm": 6,
                    "grayscale": False,
                    "max_pages": 30,
                    "allow_eng_fallback": False,
                },
                pages_total=1,
                pages_expected=1,
                pages_processed=1,
                pages_with_text=1,
                warnings=[],
                complete=True,
            )

            with (
                mock.patch.object(extract_text.sys, "platform", "darwin"),
                mock.patch.object(
                    extract_text, "_vision_ocr_pdf", return_value=vision_err_attempt
                ),
                mock.patch.object(
                    extract_text, "_tesseract_ocr_pdf", return_value=tess_ok_attempt
                ),
            ):
                res = extract_text.extract_pdf_text_with_provenance(
                    pdf_path, force_ocr=True
                )
                self.assertEqual(res.method, "ocr")
                self.assertEqual(res.text, clean_text)
                self.assertEqual(res.provenance.engine, "tesseract")
                self.assertEqual(res.provenance.pages_expected, 1)
                self.assertEqual(res.provenance.pages_processed, 1)
                self.assertEqual(res.provenance.pages_with_text, 1)
                self.assertIn(
                    "vision_error: page 1 (.up): nilError", res.provenance.warnings
                )
                self.assertIn("vision_fallback_to_tesseract", res.provenance.warnings)
                self.assertEqual(
                    res.provenance.source_pdf_sha256,
                    hashlib.sha256(b"%PDF-1.4\nfake-pdf-bytes\n").hexdigest(),
                )
                self.assertEqual(
                    res.provenance.text_sha256,
                    hashlib.sha256(clean_text.encode("utf-8")).hexdigest(),
                )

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
                mock.patch.object(
                    extract_text, "_vision_ocr_pdf", return_value=vision_partial_attempt
                ),
                mock.patch.object(
                    extract_text, "_tesseract_ocr_pdf", return_value=tess_ok_attempt
                ) as tess_mock,
            ):
                res2 = extract_text.extract_pdf_text_with_provenance(
                    pdf_path, force_ocr=True
                )
                tess_mock.assert_called_once()
                self.assertIn(
                    "vision_incomplete_pages: 1/2 pages with text",
                    res2.provenance.warnings,
                )
                self.assertIn("vision_fallback_to_tesseract", res2.provenance.warnings)

    def test_tesseract_does_not_silently_fallback_to_eng_unless_opted_in_and_logged(
        self,
    ) -> None:
        from scripts import extract_text

        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = Path(tmp) / "scan.pdf"
            pdf_path.write_bytes(b"%PDF-1.4\nfake\n")

            def fake_run(
                cmd: list[str], **kwargs: object
            ) -> subprocess.CompletedProcess[str]:
                if cmd[0].endswith("pdftoppm"):
                    prefix = Path(cmd[-1])
                    Path(f"{prefix}-1.png").write_bytes(b"png")
                    return subprocess.CompletedProcess(cmd, 0, "", "")
                if cmd[0].endswith("tesseract"):
                    if "--version" in cmd:
                        return subprocess.CompletedProcess(
                            cmd, 0, "tesseract 5.5.5\n", ""
                        )
                    lang = cmd[cmd.index("-l") + 1]
                    if lang == "por":
                        return subprocess.CompletedProcess(
                            cmd, 1, "", "Error opening data file por.traineddata"
                        )
                    return subprocess.CompletedProcess(
                        cmd,
                        0,
                        "Art. 1º Texto extraido com fallback explicito em ingles para teste unitario.",
                        "",
                    )
                return subprocess.CompletedProcess(cmd, 1, "", "")

            with (
                mock.patch.object(
                    extract_text.shutil,
                    "which",
                    side_effect=lambda name: (
                        f"/usr/bin/{name}"
                        if name in ("pdftoppm", "tesseract")
                        else None
                    ),
                ),
                mock.patch.object(extract_text, "_pdf_page_count", return_value=1),
                mock.patch.object(
                    extract_text.subprocess, "run", side_effect=fake_run
                ) as run_mock,
            ):
                attempt_default = extract_text._tesseract_ocr_pdf(
                    pdf_path, lang="por", allow_eng_fallback=False
                )
                self.assertIsNone(attempt_default.text)
                self.assertTrue(
                    any(
                        "tesseract_page_failed: page 1 lang=por" in w
                        for w in attempt_default.warnings
                    )
                )
                eng_calls = [
                    c
                    for c in run_mock.call_args_list
                    if "-l" in c.args[0] and "eng" in c.args[0]
                ]
                self.assertEqual(len(eng_calls), 0)

                attempt_opt_in = extract_text._tesseract_ocr_pdf(
                    pdf_path, lang="por", allow_eng_fallback=True
                )
                self.assertIsNotNone(attempt_opt_in.text)
                self.assertEqual(attempt_opt_in.settings.get("fallback_lang"), "eng")
                self.assertTrue(
                    any(
                        "tesseract_fallback_eng: page 1 lang=por failed" in w
                        for w in attempt_opt_in.warnings
                    )
                )

    def test_pypdf_fallback_runs_even_when_installed_pdftotext_fails(self) -> None:
        from types import SimpleNamespace

        from scripts import extract_text

        expected = (
            "Art. 1º Fica instituído o programa municipal de transparência legislativa."
        )

        class FakeReader:
            def __init__(self, _path: str) -> None:
                self.pages = [SimpleNamespace(extract_text=lambda: expected)]

        fake_pypdf = SimpleNamespace(PdfReader=FakeReader, __version__="7.3.1")

        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = Path(tmp) / "doc.pdf"
            pdf_path.write_bytes(b"%PDF-1.4\nfake\n")

            with (
                mock.patch.object(
                    extract_text.shutil,
                    "which",
                    side_effect=lambda name: (
                        "/usr/bin/pdftotext" if name == "pdftotext" else None
                    ),
                ),
                mock.patch.object(
                    extract_text.subprocess,
                    "run",
                    return_value=subprocess.CompletedProcess(
                        ["pdftotext"], 1, "", "Syntax Error"
                    ),
                ),
                mock.patch.dict(sys.modules, {"pypdf": fake_pypdf}),
            ):
                res = extract_text.extract_pdf_text_with_provenance(pdf_path, ocr=False)
                self.assertEqual(res.method, "pypdf")
                self.assertEqual(res.text, expected)
                self.assertEqual(res.provenance.engine, "pypdf")
                self.assertEqual(res.provenance.engine_version, "pypdf 7.3.1")
                self.assertTrue(
                    any("pdftotext_failed" in w for w in res.provenance.warnings)
                )

    def test_run_mcr_targeted_reocr_dry_run_gating_and_provenance(self) -> None:
        from scripts import run_mcr
        from scripts.extract_text import (
            ExtractionProvenance,
            ExtractionResult,
            provenance_path_for,
        )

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
        truncated_candidate = (
            "Art. 1º Texto truncado curto demais para substituir a lei completa."
        )
        verified_fields = ["Cr$ 4.560,00", "17 de agosto de 1972"]

        self.assertEqual(
            run_mcr._parse_source_ids(["13663", "10, 20"]), {13663, 10, 20}
        )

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
                    text_sha256=hashlib.sha256(
                        clean_candidate.encode("utf-8")
                    ).hexdigest(),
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
                    text_sha256=hashlib.sha256(
                        mutated_salary_candidate.encode("utf-8")
                    ).hexdigest(),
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
            with mock.patch.object(
                run_mcr, "extract_pdf_text_with_provenance", return_value=good_result
            ):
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
                self.assertEqual(
                    unverified_report[0]["reason"], "unverified_legal_value_change"
                )

            # 2) Candidate mutating a correct legal value (Cr$ 380,00 -> Cr$ 880,00) is rejected
            mutated_report: list[dict[str, object]] = []
            with mock.patch.object(
                run_mcr,
                "extract_pdf_text_with_provenance",
                return_value=mutated_salary_result,
            ):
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
                self.assertEqual(
                    mutated_report[0]["reason"], "unverified_legal_value_change"
                )

            # 3) Dry-run with verified fields must not modify cached txt or write provenance sidecar or refetch PDF
            dry_report: list[dict[str, object]] = []
            with (
                mock.patch.object(run_mcr, "download_pdf") as dl_mock,
                mock.patch.object(
                    run_mcr,
                    "extract_pdf_text_with_provenance",
                    return_value=good_result,
                ),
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
            with mock.patch.object(
                run_mcr,
                "extract_pdf_text_with_provenance",
                return_value=truncated_result,
            ):
                _urn, text, method = run_mcr._process_one(
                    meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=True,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=True,
                )
                self.assertEqual(method, "reocr_rejected")
                self.assertEqual(text, bad_cached)
                self.assertEqual(txt_path.read_text(encoding="utf-8"), bad_cached)

            # 5) Incomplete page coverage candidate is rejected without overwriting cache
            with mock.patch.object(
                run_mcr,
                "extract_pdf_text_with_provenance",
                return_value=incomplete_result,
            ):
                _urn, text, method = run_mcr._process_one(
                    meta,
                    pdf_dir,
                    txt_dir,
                    skip_download=True,
                    ocr=True,
                    ocr_max_pages=30,
                    reocr_bad=True,
                )
                self.assertEqual(method, "reocr_rejected")
                self.assertEqual(txt_path.read_text(encoding="utf-8"), bad_cached)

            # 6) Strictly better complete-page candidate with verified fields promotes atomically and writes provenance sidecar
            with (
                mock.patch.object(run_mcr, "download_pdf") as dl_mock,
                mock.patch.object(
                    run_mcr,
                    "extract_pdf_text_with_provenance",
                    return_value=good_result,
                ),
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
            (data_dir / "catalog.json").write_text(
                json.dumps(catalog_rows), encoding="utf-8"
            )
            (pdf_dir / "13663.pdf").write_bytes(b"%PDF-1.4\n13663\n")
            (pdf_dir / "13664.pdf").write_bytes(b"%PDF-1.4\n13664\n")
            (txt_dir / "13663.txt").write_text(cached_bad, encoding="utf-8")

            # 1) Live targeted --reocr-bad surfaces missing por.traineddata and exits non-zero without touching cache
            stderr_buf = io.StringIO()
            stdout_buf = io.StringIO()
            with (
                mock.patch.object(
                    run_mcr,
                    "extract_pdf_text_with_provenance",
                    return_value=missing_por_result,
                ),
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
            self.assertEqual(
                (txt_dir / "13663.txt").read_text(encoding="utf-8"), cached_bad
            )
            self.assertFalse((txt_dir / "13663.notext").exists())

            # 2) Live uncached --ocr does not write .notext on OCR engine failure and surfaces stderr diagnostic
            stderr_buf = io.StringIO()
            stdout_buf = io.StringIO()
            with (
                mock.patch.object(
                    run_mcr,
                    "extract_pdf_text_with_provenance",
                    return_value=missing_por_result,
                ),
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
                mock.patch.object(
                    run_mcr,
                    "extract_pdf_text_with_provenance",
                    return_value=partial_failure_result,
                ),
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
                    run_mcr,
                    "extract_pdf_text_with_provenance",
                    return_value=embedded_fallback_result,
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
            self.assertEqual(
                (txt_dir / "13664.txt").read_text(encoding="utf-8"), embedded_text
            )
            self.assertTrue((txt_dir / "13664.meta.json").exists())
            laws_json = json.loads(
                (root / "docs" / "laws.json").read_text(encoding="utf-8")
            )
            law_13664 = next(row for row in laws_json if row["id"] == 13664)
            self.assertEqual(law_13664["x"], 1)
            year_txt = json.loads(
                (root / "docs" / "txt" / "1972.json").read_text(encoding="utf-8")
            )
            self.assertIn("R$ 100,00 (duzentos reais)", year_txt["13664"])
            achados_json = json.loads(
                (root / "resultados" / "achados.json").read_text(encoding="utf-8")
            )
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
                run_mcr,
                "extract_pdf_text_with_provenance",
                return_value=unverified_retry_result,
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
            self.assertEqual(
                (txt_dir / "13664.txt").read_text(encoding="utf-8"), embedded_text
            )
            self.assertEqual(
                rejected_retry_report[0]["reason"], "unverified_legal_value_change"
            )
            sidecar_after_reject = json.loads(
                (txt_dir / "13664.meta.json").read_text(encoding="utf-8")
            )
            self.assertEqual(sidecar_after_reject["method"], "pdftotext")
            self.assertTrue(sidecar_after_reject["ocr_retry_completed"])
            self.assertEqual(
                sidecar_after_reject["ocr_retry_resolution"],
                "unverified_legal_value_change",
            )

            # 6) Next ordinary fetch hits cache without re-running OCR
            with mock.patch.object(
                run_mcr,
                "extract_pdf_text_with_provenance",
                side_effect=AssertionError("should use cache"),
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
                run_mcr,
                "extract_pdf_text_with_provenance",
                return_value=restored_ocr_result,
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
            self.assertEqual(
                (txt_dir / "13664.txt").read_text(encoding="utf-8"), restored_ocr_text
            )

            # 8) Once OCR succeeds and replaces provenance, a subsequent normal run uses cache
            with mock.patch.object(
                run_mcr,
                "extract_pdf_text_with_provenance",
                side_effect=AssertionError("should use cache"),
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
                run_mcr,
                "extract_pdf_text_with_provenance",
                return_value=unchanged_ocr_result,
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
            unchanged_sidecar = json.loads(
                (txt_dir / "13665.meta.json").read_text(encoding="utf-8")
            )
            self.assertEqual(unchanged_sidecar["method"], "pdftotext")
            self.assertEqual(
                unchanged_sidecar["warnings"],
                embedded_fallback_result.provenance.warnings,
            )
            self.assertTrue(unchanged_sidecar["ocr_retry_completed"])
            self.assertEqual(
                unchanged_sidecar["ocr_retry_resolution"], "no_quality_improvement"
            )
            with mock.patch.object(
                run_mcr,
                "extract_pdf_text_with_provenance",
                side_effect=AssertionError("should use cache"),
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
            run_mcr.write_provenance(
                incomplete_txt, embedded_fallback_result.provenance
            )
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
                run_mcr,
                "extract_pdf_text_with_provenance",
                return_value=short_incomplete_ocr_result,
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
            incomplete_sidecar = json.loads(
                (txt_dir / "13666.meta.json").read_text(encoding="utf-8")
            )
            self.assertNotIn("ocr_retry_completed", incomplete_sidecar)
            self.assertTrue(run_mcr.has_pending_ocr_retry(incomplete_txt))
            with mock.patch.object(
                run_mcr,
                "extract_pdf_text_with_provenance",
                return_value=restored_ocr_result,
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


if __name__ == "__main__":
    unittest.main()
