"""Unit tests for the opt-in SAPL AI-drafting heuristic triage script."""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from scripts import screen_ai_drafting as sad

REPO_ROOT = Path(__file__).resolve().parent.parent


class _FakeHTTPResponse:
    def __init__(
        self, body: bytes, headers: dict[str, str] | None = None, status: int = 200
    ):
        self._buf = io.BytesIO(body)
        self.headers = headers or {}
        self.status = status

    def read(self, n: int = -1) -> bytes:
        return self._buf.read(n)

    def __enter__(self) -> _FakeHTTPResponse:
        return self

    def __exit__(self, *args: object) -> None:
        self._buf.close()


def _sample_typesafe_response(
    *,
    ai_drafted: float = 0.82,
    ai_likelihood: float = 3.2,
    llm_prose_style: float = 0.78,
    federal_or_model_template: float = 0.15,
    ocr_artifacts: float = 0.04,
    input_tokens: int = 620,
    output_tokens: int = 40,
) -> dict:
    return {
        "model": sad.DEFAULT_MODEL,
        "answers": {
            "ai_drafted": {"type": "noul", "noul": ai_drafted},
            "ai_likelihood": {
                "type": "score",
                "score": ai_likelihood,
                "confidence": 0.91,
                "probabilities": {"0": 0.01, "1": 0.04, "2": 0.1, "3": 0.55, "4": 0.3},
            },
            "llm_prose_style": {"type": "noul", "noul": llm_prose_style},
            "federal_or_model_template": {
                "type": "noul",
                "noul": federal_or_model_template,
            },
            "ocr_artifacts": {"type": "noul", "noul": ocr_artifacts},
        },
        "usage": {
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
        },
    }


class TestRedactionAndYears(unittest.TestCase):
    def test_parse_years_spec(self) -> None:
        self.assertEqual(sad.parse_years_spec("2023-2026"), [2023, 2024, 2025, 2026])
        self.assertEqual(sad.parse_years_spec("2025"), [2025])
        self.assertEqual(sad.parse_years_spec("2020, 2023-2024"), [2020, 2023, 2024])
        with self.assertRaises(ValueError):
            sad.parse_years_spec("2026-2023")
        with self.assertRaises(ValueError):
            sad.parse_years_spec(" , ")

    def test_redact_dates_years_and_law_numbers(self) -> None:
        sample = (
            "A Lei nº 5.707/2026 e a Lei Complementar n.º 167/2025 alteram a Lei 1.234/1998. "
            "Conforme o PL 12/2026, o Projeto de Lei Ordinária nº 34/2025 e o Protocolo nº 9876/2026, "
            "encaminhados pela Mensagem nº 15/2026 em 12 de dezembro de 2025 e 1º de janeiro de 2024 "
            "(publicado em março de 2026, vigência em 05/03/2026, ISO 2025-11-30, ponto 14.07.2023). "
            "O plano plurianual de 2022 a 2026 e o censo de 1995 embasam esta proposta."
        )
        expected = (
            "A [NORMA] e a [NORMA] alteram a [NORMA]. "
            "Conforme o [PROPOSICAO], o [PROPOSICAO] e o [PROPOSICAO], "
            "encaminhados pela [PROPOSICAO] em [DATA] e [DATA] "
            "(publicado em [DATA], vigência em [DATA], ISO [DATA], ponto [DATA]). "
            "O plano plurianual de [ANO] a [ANO] e o censo de [ANO] embasam esta proposta."
        )
        redacted, count = sad.redact_temporal_and_law_ids(sample)
        self.assertEqual(redacted, expected)
        self.assertGreaterEqual(count, 10)
        self.assertIsNone(re.search(r"\d", redacted), redacted)


class TestJustificationExtraction(unittest.TestCase):
    def test_extracts_justificativa_after_bill(self) -> None:
        text = (
            "PROJETO DE LEI Nº 12/2025\n"
            "Art. 1º Fica instituído o programa municipal conforme justificativa anexa.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n\n"
            "JUSTIFICATIVA\n\n"
            "A presente proposição visa modernizar o atendimento ao cidadão.\n"
            "Sala das Sessões, 10 de maio de 2025.\n"
        )
        section, kind, truncated = sad.extract_justification_section(text)
        self.assertEqual(kind, "justificativa")
        self.assertFalse(truncated)
        self.assertTrue(section.startswith("JUSTIFICATIVA"))
        self.assertNotIn("Art. 1º", section)
        self.assertIn("modernizar o atendimento", section)

    def test_extracts_exposicao_de_motivos(self) -> None:
        text = (
            "Art. 1º Dispõe sobre o orçamento.\n\n"
            "EXPOSIÇÃO DE MOTIVOS\n"
            "Encaminhamos a proposta para apreciação desta Casa de Leis.\n"
        )
        section, kind, truncated = sad.extract_justification_section(text)
        self.assertEqual(kind, "exposicao_de_motivos")
        self.assertFalse(truncated)
        self.assertIn("apreciação desta Casa", section)

    def test_extracts_mensagem_before_projeto_de_lei(self) -> None:
        body = "Senhor Presidente, encaminhamos a matéria com foco na melhoria dos serviços públicos municipais e transparência administrativa."
        text = (
            "MENSAGEM Nº 22/2025\n\n"
            f"{body}\n\n"
            "PROJETO DE LEI Nº 22/2025\n"
            "Art. 1º Fica criado o fundo municipal.\n"
        )
        section, kind, _ = sad.extract_justification_section(text)
        self.assertEqual(kind, "mensagem")
        self.assertIn("melhoria dos serviços públicos", section)
        self.assertNotIn("Art. 1º", section)

    def test_fallback_full_text_and_truncation(self) -> None:
        text = "Texto corrido sem cabeçalho específico. " * 20
        section, kind, truncated = sad.extract_justification_section(
            text, max_chars=100
        )
        self.assertEqual(kind, "full_text")
        self.assertTrue(truncated)
        self.assertLessEqual(len(section), 100)


class TestPdfDownloadCaps(unittest.TestCase):
    def test_rejects_oversized_content_length(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "big.pdf"

            def fake_open(_req: object, timeout: int = 30) -> _FakeHTTPResponse:
                return _FakeHTTPResponse(
                    b"%PDF-1.4 small", headers={"Content-Length": "99999999"}
                )

            ok, err = sad.download_pdf_capped(
                "https://example.invalid/big.pdf",
                dest,
                max_bytes=1024,
                urlopen=fake_open,
            )
            self.assertFalse(ok)
            self.assertIn("pdf_too_large", err or "")
            self.assertFalse(dest.exists())

    def test_rejects_oversized_stream_and_non_pdf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "stream.pdf"

            def fake_stream(_req: object, timeout: int = 30) -> _FakeHTTPResponse:
                return _FakeHTTPResponse(b"%PDF-" + b"x" * 2048)

            ok, err = sad.download_pdf_capped(
                "https://example.invalid/s.pdf",
                dest,
                max_bytes=512,
                urlopen=fake_stream,
            )
            self.assertFalse(ok)
            self.assertIn("pdf_too_large", err or "")

            def fake_html(_req: object, timeout: int = 30) -> _FakeHTTPResponse:
                return _FakeHTTPResponse(b"<html><body>Not Found</body></html>")

            ok2, err2 = sad.download_pdf_capped(
                "https://example.invalid/h.pdf", dest, max_bytes=4096, urlopen=fake_html
            )
            self.assertFalse(ok2)
            self.assertEqual(err2, "invalid_pdf_header")


class TestCacheApiAndDryRun(unittest.TestCase):
    def test_cache_key_depends_on_text_model_and_prompt_version(self) -> None:
        k1 = sad.compute_cache_key("texto", "jev-1.14.0", "v1")
        k2 = sad.compute_cache_key("texto", "jev-1.14.0", "v1")
        k3 = sad.compute_cache_key("outro", "jev-1.14.0", "v1")
        k4 = sad.compute_cache_key("texto", "jev-1.13.0", "v1")
        k5 = sad.compute_cache_key("texto", "jev-1.14.0", "v2")
        self.assertEqual(k1, k2)
        self.assertEqual(len({k1, k3, k4, k5}), 4)

    def test_mocked_typesafe_api_call_and_disk_cache_hit(self) -> None:
        secret_key = "ts-secret-test-key-never-persist"
        captured_requests: list[tuple[str, dict[str, str], dict]] = []

        def fake_urlopen(req: object, timeout: int = 60) -> _FakeHTTPResponse:
            url = req.full_url  # type: ignore[attr-defined]
            if url.endswith(".pdf"):
                return _FakeHTTPResponse(b"%PDF-1.7 dummy")
            headers = dict(req.header_items())  # type: ignore[attr-defined]
            body = json.loads(req.data.decode("utf-8"))  # type: ignore[attr-defined]
            captured_requests.append((url, headers, body))
            return _FakeHTTPResponse(
                json.dumps(_sample_typesafe_response()).encode("utf-8")
            )

        def fake_extractor(_pdf: Path) -> tuple[str, None]:
            return (
                "Art. 1º Cria norma.\n\nJUSTIFICATIVA\n"
                "A Lei nº 5.707/2026 de 12 de março de 2026 propõe melhoria contínua.\n",
                None,
            )

        item = sad.MateriaItem(
            materia_id=42,
            ano=2026,
            numero="12",
            tipo="PL 12/2026",
            ementa="Dispõe sobre atendimento.",
            url_materia="https://sapl.example/materia/42",
            url_pdf="https://sapl.example/media/pl_12.pdf",
            norma_source_id=1001,
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2026-03-12;5707",
        )

        with tempfile.TemporaryDirectory() as tmp:
            cache_dir = Path(tmp) / "cache"
            first = sad.score_item(
                item,
                cache_dir=cache_dir,
                model=sad.DEFAULT_MODEL,
                api_key=secret_key,
                urlopen=fake_urlopen,
                pdf_extractor=fake_extractor,
            )
            self.assertEqual(first["status"], "ok")
            self.assertEqual(first["evidencia"], "heuristic_unverified")
            self.assertFalse(first["cached"])
            self.assertTrue(first["flagged"])
            self.assertEqual(first["scores"]["ai_drafted"], 0.82)
            self.assertEqual(first["scores"]["ai_likelihood"], 3.2)
            self.assertEqual(first["usage"]["input_tokens"], 620)
            self.assertEqual(len(captured_requests), 1)

            url, headers, payload = captured_requests[0]
            self.assertEqual(url, sad.TYPESAFE_API_URL)
            self.assertEqual(headers.get("Authorization"), f"Bearer {secret_key}")
            self.assertEqual(payload["model"], "jev-1.14.0")
            self.assertEqual(
                set(payload["questions"].keys()),
                {
                    "ai_drafted",
                    "ai_likelihood",
                    "llm_prose_style",
                    "federal_or_model_template",
                    "ocr_artifacts",
                },
            )
            # Ensure redacted text was sent to the API without years/law IDs or trailing digits.
            self.assertEqual(
                payload["state"],
                "JUSTIFICATIVA\nA [NORMA] de [DATA] propõe melhoria contínua.",
            )

            # Second call must hit disk cache and not invoke the API again.
            second = sad.score_item(
                item,
                cache_dir=cache_dir,
                model=sad.DEFAULT_MODEL,
                api_key=secret_key,
                urlopen=fake_urlopen,
                pdf_extractor=fake_extractor,
            )
            self.assertEqual(second["status"], "ok")
            self.assertTrue(second["cached"])
            self.assertEqual(second["scores"], first["scores"])
            self.assertEqual(len(captured_requests), 1)

            # Secret API key must never appear in cache files or serialized result.
            self.assertNotIn(secret_key, json.dumps(first))
            for cached_file in (cache_dir / "responses").glob("*.json"):
                self.assertNotIn(secret_key, cached_file.read_text(encoding="utf-8"))

    def test_dry_run_estimates_cost_without_api_key_or_api_calls(self) -> None:
        api_calls = 0

        def fake_urlopen(req: object, timeout: int = 60) -> _FakeHTTPResponse:
            nonlocal api_calls
            url = req.full_url  # type: ignore[attr-defined]
            if url.endswith(".pdf"):
                return _FakeHTTPResponse(b"%PDF-1.7 dummy")
            api_calls += 1
            raise AssertionError("Dry-run must not call TypeSafe API")

        def fake_extractor(_pdf: Path) -> tuple[str, None]:
            return (
                "JUSTIFICATIVA\n" + ("Texto de justificativa municipal. " * 40),
                None,
            )

        item = sad.MateriaItem(
            materia_id=7,
            ano=2025,
            numero="7",
            tipo="PL 7/2025",
            ementa="Teste dry run.",
            url_materia="https://sapl.example/materia/7",
            url_pdf="https://sapl.example/media/pl_7.pdf",
        )

        with tempfile.TemporaryDirectory() as tmp:
            row = sad.score_item(
                item,
                cache_dir=Path(tmp),
                model=sad.DEFAULT_MODEL,
                api_key=None,
                dry_run=True,
                urlopen=fake_urlopen,
                pdf_extractor=fake_extractor,
            )
            self.assertEqual(api_calls, 0)
            self.assertEqual(row["status"], "dry_run")
            self.assertFalse(row["cached"])
            self.assertGreater(
                row["estimated_input_tokens"], sad.PROMPT_OVERHEAD_TOKENS
            )
            self.assertGreater(row["estimated_cost_usd"], 0.0)

            summary = sad.summarize_results([row], dry_run=True)
            self.assertEqual(summary["eligible"], 1)
            self.assertEqual(summary["uncached"], 1)
            self.assertEqual(summary["estimated_cost_usd"], row["estimated_cost_usd"])

    def test_api_retries_on_429_without_leaking_key(self) -> None:
        attempts = 0
        secret_key = "ts-retry-secret-xyz"

        def flaky_urlopen(req: object, timeout: int = 60) -> _FakeHTTPResponse:
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise urllib.error.HTTPError(
                    sad.TYPESAFE_API_URL,
                    429,
                    "Too Many Requests",
                    {},
                    io.BytesIO(b"rate limit"),
                )
            return _FakeHTTPResponse(
                json.dumps(_sample_typesafe_response()).encode("utf-8")
            )

        with mock.patch.object(sad.time, "sleep", return_value=None):
            resp = sad.call_typesafe_api(
                "texto redigido", api_key=secret_key, urlopen=flaky_urlopen
            )
        self.assertEqual(attempts, 2)
        self.assertIn("answers", resp)


class TestCalibrationAndIsolation(unittest.TestCase):
    def test_calibration_confusion_matrix_and_fpr(self) -> None:
        pre = [
            {"status": "ok", "scores": {"ai_drafted": 0.1, "ai_likelihood": 0.5}}
            for _ in range(9)
        ] + [{"status": "ok", "scores": {"ai_drafted": 0.7, "ai_likelihood": 3.0}}]
        recent = [
            {"status": "ok", "scores": {"ai_drafted": 0.85, "ai_likelihood": 3.5}}
            for _ in range(6)
        ] + [
            {"status": "ok", "scores": {"ai_drafted": 0.2, "ai_likelihood": 1.0}}
            for _ in range(4)
        ]
        metrics = sad.compute_calibration_metrics(pre, recent, threshold=0.5)
        self.assertEqual(metrics["pre_2022_total"], 10)
        self.assertEqual(metrics["recent_total"], 10)
        self.assertEqual(metrics["confusion_matrix"]["pre_2022_flagged_fp"], 1)
        self.assertEqual(metrics["confusion_matrix"]["pre_2022_unflagged_tn"], 9)
        self.assertEqual(metrics["confusion_matrix"]["recent_flagged"], 6)
        self.assertEqual(metrics["confusion_matrix"]["recent_unflagged"], 4)
        self.assertAlmostEqual(metrics["false_positive_rate"], 0.1)
        self.assertAlmostEqual(metrics["recent_flag_rate"], 0.6)
        self.assertAlmostEqual(metrics["mean_ai_drafted_pre_2022"], 0.16)
        self.assertAlmostEqual(metrics["mean_ai_drafted_recent"], 0.59)

    def test_cli_requires_api_key_unless_dry_run(self) -> None:
        buf = io.StringIO()
        with (
            mock.patch.dict(os.environ, {}, clear=True),
            contextlib.redirect_stderr(buf),
        ):
            rc = sad.main(["--years", "2025", "--limit", "1"])
        self.assertEqual(rc, 2)
        self.assertIn("TYPESAFE_AI_API_KEY", buf.getvalue())

    def test_cli_rejects_protected_lean_output_paths_without_overwriting(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            protected = Path(tmp) / "resultados" / "achados.json"
            protected.parent.mkdir(parents=True, exist_ok=True)
            sentinel = '{"achados": ["preserved"]}\n'
            protected.write_text(sentinel, encoding="utf-8")

            buf = io.StringIO()
            with (
                mock.patch.dict(
                    os.environ, {"TYPESAFE_AI_API_KEY": "ts-dummy"}, clear=True
                ),
                mock.patch.object(
                    sad,
                    "collect_materias_for_years",
                    side_effect=AssertionError("must not fetch"),
                ),
                contextlib.redirect_stderr(buf),
            ):
                rc = sad.main(["--years", "2025", "--out", str(protected)])

            self.assertEqual(rc, 2)
            self.assertIn("protected", buf.getvalue().lower())
            self.assertEqual(protected.read_text(encoding="utf-8"), sentinel)

        for bad in (
            Path("resultados/achados.json"),
            Path("resultados/achados.csv"),
            Path("resultados/resumo.json"),
            REPO_ROOT / "BrLaw" / "Achados.lean",
        ):
            with self.assertRaises(ValueError):
                sad.validate_output_path(bad)
        sad.validate_output_path(Path("resultados/ai_drafting.json"))

    def test_isolated_from_lean_pipeline(self) -> None:
        for rel in ("scripts/analyze.py", "scripts/gen_lean.py", "scripts/run_mcr.py"):
            content = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn(
                "screen_ai_drafting",
                content,
                f"{rel} must not import screen_ai_drafting",
            )
            self.assertNotIn(
                "ai_drafting.json",
                content,
                f"{rel} must not couple to ai_drafting.json",
            )
        gen_site_content = (REPO_ROOT / "scripts/gen_site.py").read_text(
            encoding="utf-8"
        )
        self.assertNotIn(
            "screen_ai_drafting",
            gen_site_content,
            "scripts/gen_site.py must not import screen_ai_drafting",
        )


class TestSiteAiDraftingScores(unittest.TestCase):
    def _write_minimal_site_inputs(
        self, root: Path, *, with_ai: bool = True
    ) -> tuple[Path, Path, Path]:
        data_dir = root / "data" / "mcr"
        txt_dir = data_dir / "txt"
        txt_dir.mkdir(parents=True)
        res_dir = root / "resultados"
        res_dir.mkdir(parents=True)
        docs_dir = root / "docs"

        sample_text = "LEI ORDINÁRIA Nº 5.500/2025\nArt. 1º Fica instituído o programa municipal.\nArt. 2º Esta Lei entra em vigor na data de sua publicação.\n"
        for sid in (1001, 1002, 1003, 1004):
            (txt_dir / f"{sid}.txt").write_text(sample_text, encoding="utf-8")

        catalog = [
            {
                "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-05-10;5501",
                "source_id": 1001,
                "tipo_sigla": "LO",
                "numero": "5501",
                "ano": 2025,
                "data": "2025-05-10",
                "ementa": "Lei com sinal alto de IA.",
                "url_norma": "https://sapl.example.org/norma/1001",
                "url_pdf": "https://sapl.example.org/media/1001.pdf",
            },
            {
                "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-04-10;5502",
                "source_id": 1002,
                "tipo_sigla": "LO",
                "numero": "5502",
                "ano": 2025,
                "data": "2025-04-10",
                "ementa": "Lei com sinal moderado de IA.",
                "url_norma": "https://sapl.example.org/norma/1002",
                "url_pdf": "https://sapl.example.org/media/1002.pdf",
            },
            {
                "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-03-10;5403",
                "source_id": 1003,
                "tipo_sigla": "LO",
                "numero": "5403",
                "ano": 2024,
                "data": "2024-03-10",
                "ementa": "Lei com sinal baixo de IA.",
                "url_norma": "https://sapl.example.org/norma/1003",
                "url_pdf": "https://sapl.example.org/media/1003.pdf",
            },
            {
                "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-02-10;5100",
                "source_id": 1004,
                "tipo_sigla": "LO",
                "numero": "5100",
                "ano": 2020,
                "data": "2020-02-10",
                "ementa": "Lei anterior sem avaliação de IA.",
                "url_norma": "https://sapl.example.org/norma/1004",
                "url_pdf": "https://sapl.example.org/media/1004.pdf",
            },
        ]
        (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
        (res_dir / "achados.json").write_text("[]", encoding="utf-8")
        (res_dir / "resumo.json").write_text(
            json.dumps(
                {
                    "normas_no_catalogo": 4,
                    "normas_com_texto": 4,
                    "normas_revogadas_detectadas": 0,
                    "total_achados": 0,
                    "revogadas": {},
                }
            ),
            encoding="utf-8",
        )
        if with_ai:
            ai_payload = {
                "evidencia": "heuristic_unverified",
                "model": "jev-1.14.0",
                "threshold": 0.5,
                "items": [
                    {
                        "status": "ok",
                        "norma_source_id": 1001,
                        "section_kind": "justificativa",
                        "source_pdf_url": "https://sapl.example.org/justif/1001.pdf",
                        "source_materia_url": "https://sapl.example.org/materia/1001",
                        "scores": {
                            "ai_drafted": 0.76,
                            "ai_likelihood": 2.85,
                            "llm_prose_style": 0.81,
                            "federal_or_model_template": 0.22,
                            "ocr_artifacts": 0.05,
                        },
                    },
                    {
                        "status": "ok",
                        "norma_source_id": 1002,
                        "section_kind": "mensagem",
                        "source_pdf_url": "https://sapl.example.org/justif/1002.pdf",
                        "scores": {
                            "ai_drafted": 0.58,
                            "ai_likelihood": 1.9,
                            "llm_prose_style": 0.62,
                            "federal_or_model_template": 0.44,
                            "ocr_artifacts": 0.12,
                        },
                    },
                    {
                        "status": "ok",
                        "norma_source_id": 1003,
                        "section_kind": "full_text",
                        "truncated": True,
                        "source_pdf_url": "https://sapl.example.org/justif/1003.pdf",
                        "scores": {
                            "ai_drafted": 0.35,
                            "ai_likelihood": 0.8,
                            "llm_prose_style": 0.3,
                            "federal_or_model_template": 0.85,
                            "ocr_artifacts": 0.9,
                        },
                    },
                    {
                        "status": "skipped",
                        "norma_source_id": 1004,
                        "error": "missing_pdf_url",
                    },
                ],
            }
            (res_dir / "ai_drafting.json").write_text(
                json.dumps(ai_payload), encoding="utf-8"
            )
        return data_dir, res_dir, docs_dir

    def test_generate_site_optional_ai_drafting_json(self) -> None:
        from scripts.gen_site import generate_site

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir, res_dir, docs_dir = self._write_minimal_site_inputs(
                root, with_ai=False
            )
            generate_site(
                res_dir, docs_dir / "index.html", data_dir=data_dir, use_cache=False
            )
            laws = json.loads((docs_dir / "laws.json").read_text(encoding="utf-8"))
            self.assertEqual(len(laws), 4)
            self.assertTrue(all("ai" not in row for row in laws))

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir, res_dir, docs_dir = self._write_minimal_site_inputs(
                root, with_ai=True
            )
            generate_site(
                res_dir, docs_dir / "index.html", data_dir=data_dir, use_cache=False
            )
            laws = {
                row["id"]: row
                for row in json.loads(
                    (docs_dir / "laws.json").read_text(encoding="utf-8")
                )
            }
            self.assertEqual(laws[1001]["ai"]["s"], 76)
            self.assertEqual(laws[1001]["ai"]["p"], 81)
            self.assertEqual(laws[1001]["ai"]["t"], 22)
            self.assertEqual(laws[1001]["ai"]["o"], 5)
            self.assertEqual(
                laws[1001]["ai"]["u"], "https://sapl.example.org/justif/1001.pdf"
            )
            self.assertNotIn("tr", laws[1001]["ai"])
            self.assertEqual(laws[1002]["ai"]["s"], 58)
            self.assertEqual(laws[1003]["ai"]["s"], 35)
            self.assertEqual(laws[1003]["ai"]["tr"], 1)
            self.assertNotIn("ai", laws[1004])

    def test_generate_site_ai_drafting_handles_overflow_integers(self) -> None:
        from scripts.gen_site import _load_ai_drafting, generate_site

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir, res_dir, docs_dir = self._write_minimal_site_inputs(
                root, with_ai=False
            )
            huge_int = "1" + "0" * 309
            raw_json = (
                '{"evidencia":"heuristic_unverified","model":"jev-1.14.0",'
                f'"threshold":{huge_int},'
                '"items":['
                f'{{"status":"ok","norma_source_id":1001,"scores":{{"ai_drafted":{huge_int}}}}},'
                '{"status":"ok","norma_source_id":1002,"section_kind":"full_text","scores":{"ai_drafted":0.64,"llm_prose_style":'
                + huge_int
                + "}}"
                "]}"
            )
            (res_dir / "ai_drafting.json").write_text(raw_json, encoding="utf-8")

            by_sid, meta = _load_ai_drafting(res_dir)
            self.assertIsNotNone(meta)
            assert meta is not None
            self.assertEqual(meta["threshold"], 0.5)
            self.assertNotIn(1001, by_sid)
            self.assertEqual(by_sid[1002]["s"], 64)
            self.assertNotIn("p", by_sid[1002])

            generate_site(
                res_dir, docs_dir / "index.html", data_dir=data_dir, use_cache=False
            )
            laws = {
                row["id"]: row
                for row in json.loads(
                    (docs_dir / "laws.json").read_text(encoding="utf-8")
                )
            }
            self.assertNotIn("ai", laws[1001])
            self.assertEqual(laws[1002]["ai"]["s"], 64)

    def test_site_ui_renders_catalog_ai_column_sorting_and_modal_section(self) -> None:
        import shutil
        import subprocess

        from scripts.gen_site import generate_site

        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir, res_dir, docs_dir = self._write_minimal_site_inputs(
                root, with_ai=True
            )
            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=data_dir, use_cache=False)

            html = out_html.read_text(encoding="utf-8")
            self.assertIn('id="cat-th-ia"', html)
            self.assertIn('id="cat-sort-ia"', html)
            self.assertIn(
                '<section class="modal-ai" id="modal-ai" hidden></section>', html
            )
            self.assertLess(
                html.index("Qualidade do texto</th>"), html.index('id="cat-th-ia"')
            )
            self.assertLess(
                html.index('id="cat-th-ia"'), html.index('id="cat-th-achados"')
            )
            self.assertLess(
                html.index('id="modal-quality"'), html.index('id="modal-ai"')
            )
            self.assertNotIn("↗", html)
            self.assertNotIn("→", html)

            data_js = (docs_dir / "assets" / "data.js").read_text(encoding="utf-8")
            app_js = (docs_dir / "assets" / "app.js").read_text(encoding="utf-8")
            laws_json = (docs_dir / "laws.json").read_text(encoding="utf-8")

            harness = root / "test_ai_ui.mjs"
            harness.write_text(
                f"""
import assert from "node:assert/strict";
import vm from "node:vm";

const dataSrc = {json.dumps(data_js)};
const scriptSrc = {json.dumps(app_js)};
const lawsData = {laws_json};

function makeEl(id, tag = "DIV") {{
  const listeners = new Map();
  const attrs = new Map();
  const classes = new Set();
  return {{
    id,
    tagName: tag,
    value: "",
    innerHTML: "",
    textContent: "",
    hidden: false,
    open: false,
    className: "",
    style: {{}},
    dataset: {{}},
    classList: {{
      add: (c) => classes.add(c),
      remove: (c) => classes.delete(c),
      toggle: (c, force) => (force === undefined ? (classes.has(c) ? classes.delete(c) : classes.add(c)) : (force ? classes.add(c) : classes.delete(c))),
      contains: (c) => classes.has(c),
    }},
    setAttribute: (k, v) => attrs.set(k, String(v)),
    getAttribute: (k) => (attrs.has(k) ? attrs.get(k) : null),
    removeAttribute: (k) => attrs.delete(k),
    addEventListener: (ev, fn) => {{
      if (!listeners.has(ev)) listeners.set(ev, []);
      listeners.get(ev).push(fn);
    }},
    dispatchEvent: (ev) => {{
      const name = typeof ev === "string" ? ev : ev.type;
      const evt = typeof ev === "string" ? {{ type: name, target: null, preventDefault() {{}} }} : ev;
      for (const fn of listeners.get(name) || []) fn(evt);
    }},
    querySelectorAll: () => [],
    querySelector: () => null,
    appendChild: () => {{}},
    focus: () => {{}},
    showModal() {{ this.open = true; }},
    close() {{ this.open = false; }},
  }};
}}

const els = new Map();
function getEl(id, tag = "DIV") {{
  if (!els.has(id)) els.set(id, makeEl(id, tag));
  return els.get(id);
}}

for (const id of [
  "law-tema", "law-tipo", "law-ano", "law-status", "law-qualidade", "law-sort",
  "audit-cat", "audit-sev", "audit-tipo", "audit-ano",
]) getEl(id, "SELECT");
for (const id of ["law-q", "audit-q"]) getEl(id, "INPUT");
for (const id of ["law-prev-btn", "law-next-btn", "modal-close", "cat-sort-norma", "cat-sort-data", "cat-sort-ia", "cat-sort-achados"]) getEl(id, "BUTTON");
getEl("law-modal", "DIALOG");
getEl("modal-quality", "SECTION").hidden = true;
getEl("modal-ai", "SECTION").hidden = true;
getEl("modal-findings", "SECTION").hidden = true;
getEl("modal-sidebar", "ASIDE").hidden = true;

const ctx = {{
  console,
  setTimeout,
  clearTimeout,
  URLSearchParams,
  Map,
  Set,
  Number,
  Math,
  Date,
  JSON,
  Array,
  Object,
  String,
  Boolean,
  RegExp,
  Promise,
  location: {{ hash: "#catalogo", pathname: "/", search: "" }},
  history: {{ replaceState: () => {{}}, pushState: () => {{}} }},
  matchMedia: () => ({{ matches: false, addEventListener: () => {{}} }}),
  localStorage: {{ getItem: () => null, setItem: () => {{}} }},
  addEventListener: () => {{}},
  fetch: async () => ({{ ok: true, json: async () => lawsData }}),
  document: {{
    documentElement: makeEl("html", "HTML"),
    body: makeEl("body", "BODY"),
    getElementById: (id) => getEl(id),
    querySelectorAll: () => [],
    querySelector: () => null,
    addEventListener: () => {{}},
    createElement: (t) => makeEl("dyn", t.toUpperCase()),
  }},
}};
ctx.window = ctx;
ctx.globalThis = ctx;

const context = vm.createContext(ctx);
vm.runInContext(dataSrc, context);
vm.runInContext(scriptSrc, context);

context.__lawsData = lawsData;
vm.runInContext("catState.laws = __lawsData.slice(); renderCatalog();", context);
const tbodyHtml = getEl("law-tbody").innerHTML;
assert.match(tbodyHtml, /data-ai-band="alto"[^>]*title="[^"]*Triagem heurística da justificativa no SAPL[^"]*"[^>]*>Alto \\(76%\\)</);
assert.match(tbodyHtml, /data-ai-band="moderado"[^>]*title="[^"]*Triagem heurística da mensagem no SAPL[^"]*"[^>]*>Moderado \\(58%\\)</);
assert.match(tbodyHtml, /data-ai-band="baixo"[^>]*title="[^"]*Triagem heurística de trecho truncado do texto da matéria \\(justificativa não isolada\\) no SAPL[^"]*"[^>]*>Baixo \\(35%\\)</);
assert.doesNotMatch(tbodyHtml, /texto completo/);
assert.match(tbodyHtml, /class="ai-unscored"[^>]*>—</);

// Sort descending: 76 -> 58 -> 35 -> unscored (1004)
vm.runInContext('catState.sort = "ia"; catState.dir = "desc"; renderCatalog();', context);
const idsDesc = [...getEl("law-tbody").innerHTML.matchAll(/data-open-id="(\\d+)"/g)]
  .map((m) => Number(m[1]))
  .filter((v, i, a) => a.indexOf(v) === i);
assert.deepEqual(idsDesc, [1001, 1002, 1003, 1004]);

// Sort ascending: 35 -> 58 -> 76 -> unscored (1004 still last)
vm.runInContext('catState.dir = "asc"; renderCatalog();', context);
const idsAsc = [...getEl("law-tbody").innerHTML.matchAll(/data-open-id="(\\d+)"/g)]
  .map((m) => Number(m[1]))
  .filter((v, i, a) => a.indexOf(v) === i);
assert.deepEqual(idsAsc, [1003, 1002, 1001, 1004]);

// Modal for scored law shows #modal-ai with disclaimer, signals, and PDF link
vm.runInContext(`
  const scoredLaw = __lawsData.find((l) => l.id === 1001);
  renderModalQuality(scoredLaw);
  renderModalAi(scoredLaw);
`, context);
const aiEl = getEl("modal-ai");
assert.equal(aiEl.hidden, false);
assert.equal(aiEl.className, "modal-ai is-high");
assert.match(aiEl.innerHTML, /Sinais de IA \\(heurístico\\)/);
assert.match(aiEl.innerHTML, /Alto \\(76%\\)/);
assert.match(aiEl.innerHTML, /jev-1\\.14\\.0/);
assert.match(aiEl.innerHTML, /Lean 4/);
assert.match(aiEl.innerHTML, /Estilo de prosa LLM: 81%/);
assert.match(aiEl.innerHTML, /Modelo federal ou padrão institucional: 22%/);
assert.match(aiEl.innerHTML, /Artefatos de OCR\\/extração: 5%/);
assert.match(aiEl.innerHTML, /Triagem heurística da justificativa no SAPL via TypeSafe jev-1\\.14\\.0/);
assert.match(aiEl.innerHTML, /https:\\/\\/sapl\\.example\\.org\\/justif\\/1001\\.pdf/);
assert.match(aiEl.innerHTML, /Abrir PDF da matéria no SAPL/);
assert.doesNotMatch(aiEl.innerHTML, /[↗→]/);

// Modal for truncated full_text fallback identifies truncated excerpt and never claims full text
vm.runInContext(`
  const fullTextLaw = __lawsData.find((l) => l.id === 1003);
  renderModalQuality(fullTextLaw);
  renderModalAi(fullTextLaw);
`, context);
assert.equal(aiEl.hidden, false);
assert.equal(aiEl.className, "modal-ai");
assert.match(aiEl.innerHTML, /Triagem heurística de trecho truncado do texto da matéria \\(justificativa não isolada\\) no SAPL via TypeSafe jev-1\\.14\\.0/);
assert.doesNotMatch(aiEl.innerHTML, /Triagem heurística da justificativa/);
assert.doesNotMatch(aiEl.innerHTML, /texto completo/);
assert.match(aiEl.innerHTML, /https:\\/\\/sapl\\.example\\.org\\/justif\\/1003\\.pdf/);
assert.match(aiEl.innerHTML, /Abrir PDF da matéria no SAPL/);

// Modal for non-truncated full_text fallback uses neutral extracted-text phrasing
vm.runInContext(`
  const baseLaw = __lawsData.find((l) => l.id === 1003);
  const fullTextNotTruncated = Object.assign({{}}, baseLaw, {{ ai: Object.assign({{}}, baseLaw.ai, {{ tr: 0 }}) }});
  renderModalAi(fullTextNotTruncated);
`, context);
assert.match(aiEl.innerHTML, /Triagem heurística do texto extraído da matéria \\(justificativa não isolada\\) no SAPL via TypeSafe jev-1\\.14\\.0/);
assert.doesNotMatch(aiEl.innerHTML, /texto completo/);

// Modal for unscored law hides #modal-ai
vm.runInContext(`
  const unscoredLaw = __lawsData.find((l) => l.id === 1004);
  renderModalQuality(unscoredLaw);
  renderModalAi(unscoredLaw);
`, context);
assert.equal(getEl("modal-ai").hidden, true);
assert.equal(getEl("modal-quality").hidden, false);
assert.equal(getEl("modal-sidebar").hidden, false);
""",
                encoding="utf-8",
            )
            proc = subprocess.run(
                [node, str(harness)], capture_output=True, text=True, check=False
            )
            self.assertEqual(
                proc.returncode,
                0,
                f"Node test failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
            )


if __name__ == "__main__":
    unittest.main()
