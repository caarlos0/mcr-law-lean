"""PDF text extraction using poppler's pdftotext, pypdf fallback, and tesseract OCR."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

RE_BAD_ART_HEAD = re.compile(r"(?m)^\s*Art(?:igo)?\.?\s+[a-z]\b")
RE_BASE_ART = re.compile(r"(?m)^\s*Art(?:igo)?\.?\s*(\d{1,3})(?:\s*[º°o])?[\.,\s\-–—]")
RE_PLACEHOLDER_LEI = re.compile(r"^\s*Lei\s+proveniente\s+do\(a\)\s+", re.IGNORECASE)
RE_PLACEHOLDER_HTML = re.compile(r"^\s*<html\b", re.IGNORECASE)
RE_KEEP_PREFIX = re.compile(
    r"^(Art\.|§|Parágrafo|LEI|DECRETO|EMENDA|RESOLUÇÃO|[IVXLCDM]+[\.\-–\s]|[a-z]\)|R\$|\d+[\.\-)/])",
    re.IGNORECASE,
)

_VISION_LOCK = threading.Lock()
_VISION_BIN: Path | None = None
_VISION_CHECKED = False


def _is_noisy_ocr_line(line: str) -> bool:
    s = line.strip()
    if not s or RE_KEEP_PREFIX.match(s):
        return False
    tokens = s.split()
    alnum = sum(c.isalnum() for c in s)
    digits = sum(c.isdigit() for c in s)
    if len(s) <= 12 and not re.search(r"[A-Za-zÀ-ÿ]{4,}", s) and digits < 2:
        return True
    symbols = sum(1 for c in s if c in "|=[]{}<>~^`\\/*+@#$%&")
    if symbols >= 2 and (symbols / max(len(s), 1) >= 0.08 or len(s) < 35):
        return True
    if len(s) >= 6 and alnum / len(s) < 0.5:
        return True
    word_tokens = [re.sub(r"[^A-Za-zÀ-ÿ0-9]", "", t) for t in tokens]
    short = sum(1 for t in word_tokens if len(t) <= 2)
    long_words = sum(1 for t in word_tokens if len(t) >= 4 and t.isalpha())
    if len(tokens) >= 3 and short / len(tokens) >= 0.65 and long_words == 0:
        return True
    if len(tokens) >= 4 and short / len(tokens) >= 0.72 and long_words <= 1:
        return True
    return False


def is_placeholder_text(text: str) -> bool:
    """Detect SAPL migration placeholder PDFs containing only a stub or ementa."""
    stripped = text.strip()
    if not stripped:
        return False
    if RE_PLACEHOLDER_LEI.match(stripped) and len(stripped) < 300 and not RE_BASE_ART.search(stripped):
        return True
    if RE_PLACEHOLDER_HTML.match(stripped) and len(stripped) < 500 and not RE_BASE_ART.search(stripped):
        return True
    return False


def has_ocr_noise(text: str) -> bool:
    """Detect OCR corruption signals independent of missing-article absence checks."""
    if not text:
        return True
    if "¢" in text:
        return True
    if RE_BAD_ART_HEAD.search(text):
        return True
    lines = [l for l in text.splitlines() if l.strip()]
    if len(lines) >= 8:
        noisy = sum(1 for l in lines if _is_noisy_ocr_line(l))
        ratio = noisy / len(lines)
        if (len(lines) >= 15 and ratio >= 0.18) or ratio >= 0.25:
            return True
    return False


def looks_like_bad_ocr(text: str) -> bool:
    """Detect low-quality embedded OCR layers shipped inside SAPL PDFs."""
    if not text or len(text.strip()) < 40:
        return True
    if has_ocr_noise(text):
        return True
    nums = sorted({int(m.group(1)) for m in RE_BASE_ART.finditer(text) if 1 <= int(m.group(1)) <= 200})
    if len(nums) >= 4:
        max_n = nums[-1]
        if max_n <= 120 and len(nums) < max_n:
            # Missing interior article(s) in a contiguous LC 95/1998 sequence
            return True
    return False


def _ensure_vision_ocr_bin() -> Path | None:
    """Compile scripts/vision_ocr.swift once on macOS and return the binary path."""
    global _VISION_BIN, _VISION_CHECKED
    if _VISION_CHECKED:
        return _VISION_BIN
    with _VISION_LOCK:
        if _VISION_CHECKED:
            return _VISION_BIN
        _VISION_CHECKED = True
        if sys.platform != "darwin":
            return None
        swiftc = shutil.which("swiftc")
        src = Path(__file__).resolve().parent / "vision_ocr.swift"
        if not swiftc or not src.exists():
            return None
        out = Path(tempfile.gettempdir()) / "mcr_vision_ocr"
        if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
            res = subprocess.run(
                [swiftc, "-O", str(src), "-o", str(out)],
                capture_output=True,
                check=False,
            )
            if res.returncode != 0:
                return None
        _VISION_BIN = out
        return _VISION_BIN


def _vision_ocr_pdf(pdf_path: Path, max_pages: int = 30, dpi: int = 200) -> str | None:
    bin_path = _ensure_vision_ocr_bin()
    if not bin_path:
        return None
    proc = subprocess.run(
        [str(bin_path), str(pdf_path), str(max_pages), str(dpi)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout:
        return None
    combined = proc.stdout.strip()
    return combined if len(combined) >= 40 else None


def _ocr_pdf(pdf_path: Path, lang: str = "por", max_pages: int = 30, dpi: int = 220) -> str | None:
    """Run Apple Vision OCR on macOS, falling back to pdftoppm + tesseract."""
    vision_text = _vision_ocr_pdf(pdf_path, max_pages=max_pages, dpi=min(dpi, 200))
    if vision_text:
        return vision_text

    pdftoppm = shutil.which("pdftoppm")
    tesseract = shutil.which("tesseract")
    if not pdftoppm or not tesseract:
        return None

    with tempfile.TemporaryDirectory(prefix="mcr_ocr_") as tmp:
        prefix = Path(tmp) / "page"
        render = subprocess.run(
            [pdftoppm, "-png", "-r", str(dpi), "-f", "1", "-l", str(max_pages), str(pdf_path), str(prefix)],
            capture_output=True,
            check=False,
        )
        if render.returncode != 0:
            return None

        images = sorted(Path(tmp).glob("page-*.png"))
        if not images:
            return None

        parts: list[str] = []
        for img in images:
            proc = subprocess.run(
                [tesseract, str(img), "stdout", "-l", lang, "--psm", "6"],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0 and lang != "eng":
                proc = subprocess.run(
                    [tesseract, str(img), "stdout", "-l", "eng", "--psm", "6"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
            if proc.returncode == 0 and proc.stdout:
                parts.append(proc.stdout)

        combined = "\n".join(parts).strip()
        return combined if len(combined) >= 40 else None


def extract_pdf_text(
    pdf_path: Path,
    ocr: bool = True,
    ocr_lang: str = "por",
    ocr_max_pages: int = 30,
) -> tuple[str | None, str]:
    """Extract UTF-8 text from a PDF.

    Returns (text_or_none, method) where method is 'pdftotext', 'pypdf', 'ocr', or 'none'.
    """
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        return None, "none"

    text: str | None = None
    method = "none"
    pdftotext = shutil.which("pdftotext")
    if pdftotext:
        proc = subprocess.run(
            [pdftotext, "-layout", "-enc", "UTF-8", str(pdf_path), "-"],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            text = proc.stdout
            method = "pdftotext"
    else:
        try:
            import pypdf  # type: ignore[import-not-found]

            reader = pypdf.PdfReader(str(pdf_path))
            parts = [(page.extract_text() or "") for page in reader.pages]
            text = "\n".join(parts)
            method = "pypdf"
        except Exception:
            text = None

    if text and len(text.strip()) >= 40:
        cleaned = text.strip()
        if is_placeholder_text(cleaned):
            return None, "placeholder"
        if ocr and looks_like_bad_ocr(cleaned):
            ocr_text = _ocr_pdf(pdf_path, lang=ocr_lang, max_pages=ocr_max_pages)
            if ocr_text:
                return ocr_text, "ocr"
        return cleaned, method

    if ocr:
        ocr_text = _ocr_pdf(pdf_path, lang=ocr_lang, max_pages=ocr_max_pages)
        if ocr_text:
            return ocr_text, "ocr"

    return None, "none"
