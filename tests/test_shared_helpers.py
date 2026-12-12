"""Unit tests for shared text/date/Roman helpers and safe SAPL PDF download."""

from __future__ import annotations

import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts.desig import int_to_roman, roman_to_int
from scripts.sources import sapl
from scripts.text_utils import (
    fold_accents_lower,
    fold_latin1_lower,
    has_token_seq,
    is_valid_ymd,
    normalize_ascii,
    valid_iso_date_int,
)


class _FakeHTTPResponse:
    def __init__(self, body: bytes, headers: dict[str, str] | None = None) -> None:
        self._buf = io.BytesIO(body)
        self.headers = headers or {}

    def read(self, n: int = -1) -> bytes:
        return self._buf.read(n)

    def __enter__(self) -> _FakeHTTPResponse:
        return self

    def __exit__(self, *args: object) -> bool:
        return False


class TestTextAndDateUtils(unittest.TestCase):
    def test_normalize_ascii_and_fold_accents_lower(self) -> None:
        self.assertEqual(
            normalize_ascii("Parágrafo Único — Art. 1º"), "paragrafo unico  art. 1o"
        )
        folded = fold_accents_lower("Parágrafo Único — Art. 1º § 2°")
        self.assertEqual(folded, "paragrafo unico — art. 1º § 2°")
        self.assertEqual(len(folded), len("Parágrafo Único — Art. 1º § 2°"))
        # Non-Latin-1 combining accents fallback
        self.assertEqual(fold_accents_lower("e\u0301 A\u0303 \u0100"), "e a a")
        # One-to-one Latin-1 fold keeps decomposed combining marks intact (Lean parity)
        decomposed = "redac\u0327a\u0303o"
        self.assertEqual(fold_latin1_lower(decomposed), decomposed)
        self.assertEqual(fold_latin1_lower("Redação"), "redacao")

    def test_has_token_seq(self) -> None:
        toks = ["esta", "lei", "entra", "em", "vigor"]
        self.assertTrue(has_token_seq(toks, ("entra", "em", "vigor")))
        self.assertTrue(has_token_seq(toks, ["esta", "lei"]))
        self.assertFalse(has_token_seq(toks, ("em", "vigor", "hoje")))
        self.assertFalse(has_token_seq(toks, ()))

    def test_date_helpers(self) -> None:
        self.assertTrue(is_valid_ymd(2024, 2, 29))
        self.assertFalse(is_valid_ymd(2023, 2, 29))
        self.assertFalse(is_valid_ymd(0, 1, 1))
        self.assertEqual(valid_iso_date_int("2024-02-29"), 20240229)
        self.assertIsNone(valid_iso_date_int("2023-02-29"))
        self.assertIsNone(valid_iso_date_int("0000-01-01"))
        self.assertIsNone(valid_iso_date_int("2024-02-29T00:00:00Z"))


class TestRomanStrictMode(unittest.TestCase):
    def test_strict_vs_lenient_roman(self) -> None:
        self.assertEqual(roman_to_int(" iv "), 4)
        self.assertIsNone(roman_to_int(" iv ", strict=True))
        self.assertIsNone(roman_to_int("iv", strict=True))
        self.assertIsNone(roman_to_int(" IV", strict=True))
        self.assertIsNone(roman_to_int("IIII", strict=True))
        self.assertEqual(roman_to_int("MMMDCCCLXXXVIII", strict=True), 3888)
        self.assertEqual(int_to_roman(3888), "MMMDCCCLXXXVIII")


class TestSaplDownloadPdfSafeguards(unittest.TestCase):
    def test_atomic_write_valid_pdf_and_cached_hit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "sub" / "law.pdf"
            payload = b"%PDF-1.4\n%valid\n"
            calls = 0

            def fake_open(_req: object, timeout: int = 30) -> _FakeHTTPResponse:
                nonlocal calls
                calls += 1
                return _FakeHTTPResponse(payload)

            with mock.patch(
                "scripts.sources.sapl.os.replace", wraps=sapl.os.replace
            ) as rep_mock:
                ok = sapl.download_pdf(
                    "https://example.invalid/law.pdf",
                    dest,
                    delay_seconds=0,
                    max_bytes=1024,
                    urlopen=fake_open,
                )
            self.assertTrue(ok)
            self.assertEqual(calls, 1)
            self.assertEqual(rep_mock.call_count, 1)
            self.assertEqual(dest.read_bytes(), payload)
            self.assertEqual([p.name for p in dest.parent.iterdir()], ["law.pdf"])

            # Cached valid PDF skips network call
            ok_cached = sapl.download_pdf(
                "https://example.invalid/law.pdf",
                dest,
                delay_seconds=0,
                max_bytes=1024,
                urlopen=lambda *_a, **_kw: (_ for _ in ()).throw(
                    AssertionError("unexpected fetch")
                ),
            )
            self.assertTrue(ok_cached)

    def test_rejects_oversized_header_and_stream(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "big.pdf"

            def fake_big_header(_req: object, timeout: int = 30) -> _FakeHTTPResponse:
                return _FakeHTTPResponse(
                    b"%PDF-1.4", headers={"Content-Length": "99999"}
                )

            self.assertFalse(
                sapl.download_pdf(
                    "https://example.invalid/big.pdf",
                    dest,
                    delay_seconds=0,
                    max_bytes=256,
                    urlopen=fake_big_header,
                )
            )
            self.assertFalse(dest.exists())

            def fake_big_stream(_req: object, timeout: int = 30) -> _FakeHTTPResponse:
                return _FakeHTTPResponse(b"%PDF-" + b"a" * 512)

            self.assertFalse(
                sapl.download_pdf(
                    "https://example.invalid/stream.pdf",
                    dest,
                    delay_seconds=0,
                    max_bytes=256,
                    urlopen=fake_big_stream,
                )
            )
            self.assertFalse(dest.exists())
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_rejects_non_pdf_header_and_cleans_up_on_replace_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "bad.pdf"

            def fake_html(_req: object, timeout: int = 30) -> _FakeHTTPResponse:
                return _FakeHTTPResponse(b"<html>404</html>")

            self.assertFalse(
                sapl.download_pdf(
                    "https://example.invalid/bad.pdf",
                    dest,
                    delay_seconds=0,
                    max_bytes=1024,
                    urlopen=fake_html,
                )
            )
            self.assertFalse(dest.exists())

            def fake_pdf(_req: object, timeout: int = 30) -> _FakeHTTPResponse:
                return _FakeHTTPResponse(b"%PDF-1.4\nok")

            with mock.patch(
                "scripts.sources.sapl.os.replace", side_effect=OSError("disk full")
            ):
                self.assertFalse(
                    sapl.download_pdf(
                        "https://example.invalid/ok.pdf",
                        dest,
                        delay_seconds=0,
                        max_bytes=1024,
                        urlopen=fake_pdf,
                    )
                )
            self.assertFalse(dest.exists())
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_rejects_premature_eof_with_valid_pdf_prefix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "truncated.pdf"

            def fake_truncated(_req: object, timeout: int = 30) -> _FakeHTTPResponse:
                return _FakeHTTPResponse(
                    b"%PDF-1.4\n", headers={"Content-Length": "100"}
                )

            ok, err = sapl.download_pdf_capped(
                "https://example.invalid/truncated.pdf",
                dest,
                max_bytes=1024,
                urlopen=fake_truncated,
            )
            self.assertFalse(ok)
            self.assertEqual(err, "incomplete_download:9/100")
            self.assertFalse(dest.exists())
            self.assertEqual(list(Path(tmp).iterdir()), [])

            self.assertFalse(
                sapl.download_pdf(
                    "https://example.invalid/truncated.pdf",
                    dest,
                    delay_seconds=0,
                    max_bytes=1024,
                    urlopen=fake_truncated,
                )
            )
            self.assertFalse(dest.exists())
            self.assertEqual(list(Path(tmp).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
