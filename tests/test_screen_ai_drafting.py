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
    def __init__(self, body: bytes, headers: dict[str, str] | None = None, status: int = 200):
        self._buf = io.BytesIO(body)
        self.headers = headers or {}
        self.status = status

    def read(self, n: int = -1) -> bytes:
        return self._buf.read(n)

    def __enter__(self) -> "_FakeHTTPResponse":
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
            "federal_or_model_template": {"type": "noul", "noul": federal_or_model_template},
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
        section, kind, truncated = sad.extract_justification_section(text, max_chars=100)
        self.assertEqual(kind, "full_text")
        self.assertTrue(truncated)
        self.assertLessEqual(len(section), 100)


class TestPdfDownloadCaps(unittest.TestCase):
    def test_rejects_oversized_content_length(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "big.pdf"

            def fake_open(_req: object, timeout: int = 30) -> _FakeHTTPResponse:
                return _FakeHTTPResponse(b"%PDF-1.4 small", headers={"Content-Length": "99999999"})

            ok, err = sad.download_pdf_capped("https://example.invalid/big.pdf", dest, max_bytes=1024, urlopen=fake_open)
            self.assertFalse(ok)
            self.assertIn("pdf_too_large", err or "")
            self.assertFalse(dest.exists())

    def test_rejects_oversized_stream_and_non_pdf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "stream.pdf"

            def fake_stream(_req: object, timeout: int = 30) -> _FakeHTTPResponse:
                return _FakeHTTPResponse(b"%PDF-" + b"x" * 2048)

            ok, err = sad.download_pdf_capped("https://example.invalid/s.pdf", dest, max_bytes=512, urlopen=fake_stream)
            self.assertFalse(ok)
            self.assertIn("pdf_too_large", err or "")

            def fake_html(_req: object, timeout: int = 30) -> _FakeHTTPResponse:
                return _FakeHTTPResponse(b"<html><body>Not Found</body></html>")

            ok2, err2 = sad.download_pdf_capped("https://example.invalid/h.pdf", dest, max_bytes=4096, urlopen=fake_html)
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
            return _FakeHTTPResponse(json.dumps(_sample_typesafe_response()).encode("utf-8"))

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
            return ("JUSTIFICATIVA\n" + ("Texto de justificativa municipal. " * 40), None)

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
            self.assertGreater(row["estimated_input_tokens"], sad.PROMPT_OVERHEAD_TOKENS)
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
                    sad.TYPESAFE_API_URL, 429, "Too Many Requests", {}, io.BytesIO(b"rate limit")
                )
            return _FakeHTTPResponse(json.dumps(_sample_typesafe_response()).encode("utf-8"))

        with mock.patch.object(sad.time, "sleep", return_value=None):
            resp = sad.call_typesafe_api("texto redigido", api_key=secret_key, urlopen=flaky_urlopen)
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
        with mock.patch.dict(os.environ, {}, clear=True), contextlib.redirect_stderr(buf):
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
                mock.patch.dict(os.environ, {"TYPESAFE_AI_API_KEY": "ts-dummy"}, clear=True),
                mock.patch.object(sad, "collect_materias_for_years", side_effect=AssertionError("must not fetch")),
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

    def test_isolated_from_lean_pipeline_and_site(self) -> None:
        for rel in ("scripts/analyze.py", "scripts/gen_lean.py", "scripts/run_mcr.py", "scripts/gen_site.py"):
            content = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn("screen_ai_drafting", content, f"{rel} must not import screen_ai_drafting")
            self.assertNotIn("ai_drafting.json", content, f"{rel} must not couple to ai_drafting.json")


if __name__ == "__main__":
    unittest.main()
