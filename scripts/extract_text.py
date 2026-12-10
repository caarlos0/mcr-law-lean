"""PDF text extraction using poppler's pdftotext, pypdf fallback, and tesseract OCR."""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

RE_BAD_ART_HEAD = re.compile(r"(?m)^\s*Art(?:igo)?\.?\s+[a-z]\b")
RE_BASE_ART = re.compile(r"(?m)^\s*Art(?:igo)?\.?\s*(\d{1,3})(?:\s*[º°o])?[\.,\s\-–—]")
RE_PLACEHOLDER_LEI = re.compile(r"^\s*Lei\s+proveniente\s+do\(a\)\s+", re.IGNORECASE)
RE_PLACEHOLDER_HTML = re.compile(r"^\s*<html\b", re.IGNORECASE)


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


def looks_like_bad_ocr(text: str) -> bool:
    """Detect low-quality embedded OCR layers shipped inside SAPL PDFs."""
    if not text or len(text.strip()) < 40:
        return True
    if "¢" in text:
        return True
    if RE_BAD_ART_HEAD.search(text):
        return True
    nums = sorted({int(m.group(1)) for m in RE_BASE_ART.finditer(text) if 1 <= int(m.group(1)) <= 200})
    if len(nums) >= 4:
        max_n = nums[-1]
        if max_n <= 120 and len(nums) < max_n:
            # Missing interior article(s) in a contiguous LC 95/1998 sequence
            return True
    return False


def _ocr_pdf(pdf_path: Path, lang: str = "por", max_pages: int = 30, dpi: int = 220) -> str | None:
    """Render PDF pages with pdftoppm and run tesseract OCR."""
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
