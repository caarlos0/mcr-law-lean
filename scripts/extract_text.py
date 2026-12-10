"""PDF text extraction using poppler's pdftotext, pypdf fallback, and tesseract OCR."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path


def _ocr_pdf(pdf_path: Path, lang: str = "por", max_pages: int = 30) -> str | None:
    """Render PDF pages with pdftoppm and run tesseract OCR."""
    pdftoppm = shutil.which("pdftoppm")
    tesseract = shutil.which("tesseract")
    if not pdftoppm or not tesseract:
        return None

    with tempfile.TemporaryDirectory(prefix="mcr_ocr_") as tmp:
        prefix = Path(tmp) / "page"
        render = subprocess.run(
            [pdftoppm, "-png", "-r", "200", "-f", "1", "-l", str(max_pages), str(pdf_path), str(prefix)],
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
        return text.strip(), method

    if ocr:
        ocr_text = _ocr_pdf(pdf_path, lang=ocr_lang, max_pages=ocr_max_pages)
        if ocr_text:
            return ocr_text, "ocr"

    return None, "none"
