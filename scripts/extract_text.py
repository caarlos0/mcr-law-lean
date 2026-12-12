"""PDF text extraction using poppler's pdftotext, pypdf fallback, and OCR with provenance."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from collections import Counter
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

EXTRACTION_VERSION = 1

RE_BAD_ART_HEAD = re.compile(r"(?m)^\s*Art(?:igo)?\.?\s+[a-z]\b")
RE_BASE_ART = re.compile(r"(?m)^\s*Art(?:igo)?\.?\s*(\d{1,3})(?:\s*[º°o])?[\.,\s\-–—]")
RE_PLACEHOLDER_LEI = re.compile(r"^\s*Lei\s+proveniente\s+do\(a\)\s+", re.IGNORECASE)
RE_PLACEHOLDER_HTML = re.compile(r"^\s*<html\b", re.IGNORECASE)
RE_KEEP_PREFIX = re.compile(
    r"^(Art\.|§|Parágrafo|LEI|DECRETO|EMENDA|RESOLUÇÃO|[IVXLCDM]+[\.\-–\s]|[a-z]\)|R\$|\d+[\.\-)/])",
    re.IGNORECASE,
)
RE_ALPHA_WORD = re.compile(r"[A-Za-zÀ-ÿ]+")
RE_BROKEN_GLYPH = re.compile(r"¢|\ufffd|[A-Za-zÀ-ÿ][?|][A-Za-zÀ-ÿ]")
RE_DATE_DAY_SWAP = re.compile(
    r"\b[Il|][0-9]\s+d[eé]\s+(?:jan|fev|mar|abr|mai|jun|jul|ag[oô]|ac[oô]s|set|out|nov|dez)[A-Za-zÀ-ÿ]*",
    re.IGNORECASE,
)
RE_PDFINFO_PAGES = re.compile(r"^Pages:\s+(\d+)\s*$", re.MULTILINE)
RE_CURRENCY_VALUE = re.compile(
    r"\b(?:NCz\$|NCr\$|Cz\$|Cr\$|R\$|UFIR|UFM)\s*\d[\d.]*(?:,\d{1,2})?",
    re.IGNORECASE,
)
RE_WRITTEN_DATE_VALUE = re.compile(
    r"\b\d{1,2}\s+de\s+(?:janeiro|fevereiro|mar[cç]o|abril|maio|junho|julho|ag[oô]sto|setembro|outubro|novembro|dezembro)\s+de\s+\d{4}\b",
    re.IGNORECASE,
)
RE_NUMERIC_DATE_VALUE = re.compile(r"\b\d{1,2}/\d{1,2}/\d{4}\b")

_OCR_ENGINE_ERROR_PREFIXES = (
    "tesseract_page_failed:",
    "tesseract_unavailable:",
    "pdftoppm_failed:",
    "pdftoppm_no_pages_rendered",
    "vision_compile_failed:",
    "vision_unavailable:",
    "vision_failed:",
    "vision_error:",
)

_MIXED_CASE_EXEMPT = frozenset(
    {
        "kwh",
        "mwh",
        "gwh",
        "ph",
        "db",
        "ml",
        "cl",
        "dl",
        "kv",
        "mv",
        "ma",
        "kb",
        "mb",
        "gb",
        "tb",
        "ios",
        "macos",
        "whatsapp",
        "youtube",
        "github",
        "esocial",
    }
)
_DIGIT_SWAP_CONFUSABLES = frozenset("IlOSTZB|")
_TOKEN_STRIP_CHARS = ".,;:()[]\"'“”‘’!?-–—/"

_VISION_LOCK = threading.Lock()
_VISION_BIN: Path | None = None
_VISION_CHECKED = False
_VISION_COMPILE_ERROR: str | None = None
_VERSION_CACHE: dict[str, str | None] = {}
_VERSION_LOCK = threading.Lock()


@dataclass
class OcrQualityMetrics:
    score: int
    char_count: int
    word_count: int
    line_count: int
    mixed_case_words: int
    digit_letter_swaps: int
    noisy_lines: int
    broken_glyphs: int
    bad_art_heads: int
    article_count: int
    looks_bad: bool

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass
class ExtractionProvenance:
    source_pdf_sha256: str | None
    method: str
    engine: str
    engine_version: str | None
    settings: dict[str, object] = field(default_factory=dict)
    pages_total: int | None = None
    pages_expected: int | None = None
    pages_processed: int = 0
    pages_with_text: int = 0
    warnings: list[str] = field(default_factory=list)
    text_sha256: str | None = None
    extracted_at: str = field(
        default_factory=lambda: datetime.now(UTC).isoformat().replace("+00:00", "Z")
    )
    extraction_version: int = EXTRACTION_VERSION

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass
class ExtractionResult:
    text: str | None
    method: str
    provenance: ExtractionProvenance


@dataclass
class _OcrAttempt:
    text: str | None
    engine: str
    engine_version: str | None
    settings: dict[str, object]
    pages_total: int | None
    pages_expected: int | None
    pages_processed: int
    pages_with_text: int
    warnings: list[str]
    complete: bool


def _sha256_file(path: Path) -> str | None:
    try:
        h = hashlib.sha256()
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def _sha256_text(text: str | None) -> str | None:
    if not text:
        return None
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_text_atomic(path: Path, text: str) -> None:
    """Atomically write UTF-8 text to path via a sibling temp file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _tool_version(key: str, cmd: list[str]) -> str | None:
    with _VERSION_LOCK:
        if key in _VERSION_CACHE:
            return _VERSION_CACHE[key]
    version: str | None = None
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        out = (proc.stdout or proc.stderr or "").strip()
        if out:
            version = out.splitlines()[0].strip()
    except OSError:
        version = None
    with _VERSION_LOCK:
        _VERSION_CACHE[key] = version
    return version


def _pdf_page_count(pdf_path: Path) -> int | None:
    pdfinfo = shutil.which("pdfinfo")
    if pdfinfo:
        proc = subprocess.run(
            [pdfinfo, str(pdf_path)], capture_output=True, text=True, check=False
        )
        if proc.returncode == 0:
            m = RE_PDFINFO_PAGES.search(proc.stdout or "")
            if m:
                return int(m.group(1))
    try:
        import pypdf  # type: ignore[import-not-found]

        return len(pypdf.PdfReader(str(pdf_path)).pages)
    except Exception:
        return None


def provenance_path_for(txt_path: Path) -> Path:
    """Return sidecar provenance JSON path alongside an extracted .txt file."""
    return txt_path.with_suffix(".meta.json")


def write_provenance(txt_path: Path, provenance: ExtractionProvenance) -> Path:
    """Atomically write extraction provenance JSON next to txt_path."""
    meta_path = provenance_path_for(txt_path)
    payload = json.dumps(provenance.to_dict(), ensure_ascii=False, indent=2) + "\n"
    write_text_atomic(meta_path, payload)
    return meta_path


def _is_mixed_case_ocr_word(word: str) -> bool:
    if len(word) < 4:
        return False
    if word.islower() or word.isupper():
        return False
    if word[0].isupper() and word[1:].islower():
        return False
    # Pluralized all-caps acronyms such as ONGs, CPFs, UFs, LCs
    if word[:-1].isupper() and word[-1] == "s":
        return False
    low = word.lower()
    if low in _MIXED_CASE_EXEMPT:
        return False
    if (
        (word.startswith("Mc") or word.startswith("Mac"))
        and len(word) >= 4
        and word[2:].istitle()
    ):
        return False
    return True


def count_mixed_case_ocr_words(text: str) -> int:
    """Count alphabetic words with abnormal mid-word case transitions (e.g. PreFetTO, MuniGiPAL)."""
    return sum(
        1 for m in RE_ALPHA_WORD.finditer(text) if _is_mixed_case_ocr_word(m.group(0))
    )


def _is_digit_letter_swap_token(raw_token: str) -> bool:
    token = raw_token.strip(_TOKEN_STRIP_CHARS)
    if len(token) < 2:
        return False
    # Pipe-for-1 swap like |972 or |2
    if token.startswith("|") and len(token) >= 2 and token[1:].isdigit():
        return True
    if len(token) < 3:
        return False
    # Allow a single trailing lowercase 's' (OCR punctuation misread like I9T2s)
    core = token[:-1] if token.endswith("s") and len(token) >= 4 else token
    digits = sum(1 for c in core if c.isdigit())
    confusables = sum(1 for c in core if c in _DIGIT_SWAP_CONFUSABLES)
    if digits < 2 or confusables < 1:
        return False
    if digits + confusables != len(core):
        return False
    # Reject real alphanumeric codes with 2+ consecutive letters (e.g. ISO9001, COVID19, ZR10)
    run = 0
    for c in core:
        if c in _DIGIT_SWAP_CONFUSABLES:
            run += 1
            if run >= 2:
                return False
        else:
            run = 0
    return True


def count_digit_letter_swaps(text: str) -> int:
    """Count OCR digit-letter confusable tokens (e.g. I9T2, |972, I7 de agôsto)."""
    token_hits = sum(1 for tok in text.split() if _is_digit_letter_swap_token(tok))
    date_hits = sum(1 for _ in RE_DATE_DAY_SWAP.finditer(text))
    return token_hits + date_hits


def count_broken_glyphs(text: str) -> int:
    """Count broken OCR glyph artifacts (cent sign, replacement char, mid-word ? or |)."""
    return sum(1 for _ in RE_BROKEN_GLYPH.finditer(text))


_NOISY_SYMBOLS = "|=[]{}<>~^`\\/*+@#$%&"
_DELETE_NOISY_SYMBOLS = str.maketrans("", "", _NOISY_SYMBOLS)
_RE_ALPHA_4 = re.compile(r"[A-Za-zÀ-ÿ]{4,}")
_RE_NON_ALNUM_LOCAL = re.compile(r"[^A-Za-zÀ-ÿ0-9]")
_LATIN1_DELETE_ALNUM = str.maketrans(
    "", "", "".join(chr(i) for i in range(256) if chr(i).isalnum())
)
_LATIN1_DELETE_DIGIT = str.maketrans(
    "", "", "".join(chr(i) for i in range(256) if chr(i).isdigit())
)
_LATIN1_STRIP_NON_ALNUM_LOCAL = str.maketrans(
    "", "", "".join(chr(i) for i in range(256) if _RE_NON_ALNUM_LOCAL.match(chr(i)))
)


def _is_noisy_ocr_line(line: str) -> bool:
    s = line.strip()
    if not s or RE_KEEP_PREFIX.match(s):
        return False
    n_s = len(s)
    is_latin1 = max(s) <= "\xff"
    if n_s <= 12 and not _RE_ALPHA_4.search(s):
        digits = (
            n_s - len(s.translate(_LATIN1_DELETE_DIGIT))
            if is_latin1
            else sum(c.isdigit() for c in s)
        )
        if digits < 2:
            return True
    symbols = n_s - len(s.translate(_DELETE_NOISY_SYMBOLS))
    if symbols >= 2 and (symbols / n_s >= 0.08 or n_s < 35):
        return True
    if n_s >= 6:
        alnum = (
            n_s - len(s.translate(_LATIN1_DELETE_ALNUM))
            if is_latin1
            else sum(c.isalnum() for c in s)
        )
        if alnum / n_s < 0.5:
            return True
    tokens = s.split()
    n_tokens = len(tokens)
    if n_tokens < 3:
        return False
    short = 0
    long_words = 0
    if is_latin1:
        for t in tokens:
            wt = t.translate(_LATIN1_STRIP_NON_ALNUM_LOCAL)
            n = len(wt)
            if n <= 2:
                short += 1
            elif n >= 4 and wt.isalpha():
                long_words += 1
                if long_words >= 2:
                    return False
    else:
        for t in tokens:
            wt = _RE_NON_ALNUM_LOCAL.sub("", t)
            n = len(wt)
            if n <= 2:
                short += 1
            elif n >= 4 and wt.isalpha():
                long_words += 1
                if long_words >= 2:
                    return False
    if short / n_tokens >= 0.65 and long_words == 0:
        return True
    if n_tokens >= 4 and short / n_tokens >= 0.72 and long_words <= 1:
        return True
    return False


def is_placeholder_text(text: str) -> bool:
    """Detect SAPL migration placeholder PDFs containing only a stub or ementa."""
    stripped = text.strip()
    if not stripped:
        return False
    if (
        RE_PLACEHOLDER_LEI.match(stripped)
        and len(stripped) < 300
        and not RE_BASE_ART.search(stripped)
    ):
        return True
    if (
        RE_PLACEHOLDER_HTML.match(stripped)
        and len(stripped) < 500
        and not RE_BASE_ART.search(stripped)
    ):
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
    lines = [line for line in text.splitlines() if line.strip()]
    if len(lines) >= 8:
        noisy = sum(1 for line in lines if _is_noisy_ocr_line(line))
        ratio = noisy / len(lines)
        if (len(lines) >= 15 and ratio >= 0.18) or ratio >= 0.25:
            return True
    return False


def looks_like_bad_ocr(text: str) -> bool:
    """Detect low-quality embedded or cached OCR text."""
    if not text or len(text.strip()) < 40:
        return True
    if has_ocr_noise(text):
        return True
    words = RE_ALPHA_WORD.findall(text)
    mixed_case = sum(1 for w in words if _is_mixed_case_ocr_word(w))
    if mixed_case >= 2 and (mixed_case / max(len(words), 1) >= 0.02 or mixed_case >= 4):
        return True
    if count_digit_letter_swaps(text) >= 1:
        return True
    nums = sorted(
        {
            int(m.group(1))
            for m in RE_BASE_ART.finditer(text)
            if 1 <= int(m.group(1)) <= 200
        }
    )
    if len(nums) >= 4:
        max_n = nums[-1]
        if max_n <= 120 and len(nums) < max_n:
            # Missing interior article(s) in a contiguous LC 95/1998 sequence
            return True
    return False


def score_ocr_quality(text: str) -> OcrQualityMetrics:
    """Compute a deterministic 0-100 OCR quality score and signal counts for comparison."""
    stripped = text.strip()
    lines = [line for line in stripped.splitlines() if line.strip()]
    words = RE_ALPHA_WORD.findall(stripped)
    word_count = len(words)
    line_count = len(lines)
    mixed_case = sum(1 for w in words if _is_mixed_case_ocr_word(w))
    swaps = count_digit_letter_swaps(stripped)
    noisy = sum(1 for line in lines if _is_noisy_ocr_line(line))
    broken = count_broken_glyphs(stripped)
    bad_heads = sum(1 for _ in RE_BAD_ART_HEAD.finditer(stripped))
    article_count = len(
        {
            int(m.group(1))
            for m in RE_BASE_ART.finditer(stripped)
            if 1 <= int(m.group(1)) <= 200
        }
    )

    p_mixed = min(25, round(300 * mixed_case / max(word_count, 40)))
    p_glyph = min(25, round(500 * broken / max(word_count, 40)))
    p_noisy = min(15, round(80 * noisy / max(line_count, 8)))
    p_heads = min(12, 12 * bad_heads)
    p_swaps = min(18, 18 * swaps)
    score = max(0, 100 - (p_mixed + p_glyph + p_noisy + p_heads + p_swaps))

    return OcrQualityMetrics(
        score=score,
        char_count=len(stripped),
        word_count=word_count,
        line_count=line_count,
        mixed_case_words=mixed_case,
        digit_letter_swaps=swaps,
        noisy_lines=noisy,
        broken_glyphs=broken,
        bad_art_heads=bad_heads,
        article_count=article_count,
        looks_bad=looks_like_bad_ocr(stripped),
    )


def _normalize_legal_value(value: str) -> str:
    collapsed = re.sub(r"\s+", " ", value.strip()).lower()
    # Normalize spacing after currency symbols like "Cr$4.560,00" or "NCr$380,00" -> "ncr$ 380,00"
    return re.sub(r"^(ncz\$|ncr\$|cz\$|cr\$|r\$|ufir|ufm)\s*", r"\1 ", collapsed)


def extract_legal_values(text: str) -> dict[str, Counter[str]]:
    """Extract normalized critical legal values (amounts, dates, article IDs) for change gating."""
    amounts = Counter(
        _normalize_legal_value(m.group(0)) for m in RE_CURRENCY_VALUE.finditer(text)
    )
    dates = Counter(
        _normalize_legal_value(m.group(0)) for m in RE_WRITTEN_DATE_VALUE.finditer(text)
    )
    dates.update(
        _normalize_legal_value(m.group(0)) for m in RE_NUMERIC_DATE_VALUE.finditer(text)
    )
    articles = Counter(
        f"art.{int(m.group(1))}"
        for m in RE_BASE_ART.finditer(text)
        if 1 <= int(m.group(1)) <= 200
    )
    return {"amounts": amounts, "dates": dates, "articles": articles}


def ocr_engine_errors(provenance: ExtractionProvenance | None) -> list[str]:
    """Return active OCR engine/tool failure diagnostics, excluding handled Vision->Tesseract fallbacks."""
    if provenance is None:
        return []
    handled_vision_fallback = (
        provenance.method == "ocr"
        and provenance.engine == "tesseract"
        and "vision_fallback_to_tesseract" in provenance.warnings
    )
    errors: list[str] = []
    for warning in provenance.warnings:
        if handled_vision_fallback and warning.startswith("vision_"):
            continue
        if warning.startswith(_OCR_ENGINE_ERROR_PREFIXES):
            errors.append(warning)
    return errors


def has_pending_ocr_retry(txt_path: Path) -> bool:
    """Return True when a cached embedded-text snapshot came from a run whose OCR retry failed."""
    meta_path = provenance_path_for(txt_path)
    if not meta_path.exists():
        return False
    try:
        data = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if not isinstance(data, dict) or data.get("method") not in {"pdftotext", "pypdf"}:
        return False
    if data.get("ocr_retry_completed") is True:
        return False
    warnings = data.get("warnings")
    if not isinstance(warnings, list):
        return False
    prov = ExtractionProvenance(
        source_pdf_sha256=str(data.get("source_pdf_sha256") or ""),
        method=str(data.get("method") or ""),
        engine=str(data.get("engine") or ""),
        engine_version=str(data["engine_version"])
        if data.get("engine_version") is not None
        else None,
        warnings=[str(w) for w in warnings],
    )
    return bool(ocr_engine_errors(prov))


def is_complete_ocr_result(result: ExtractionResult) -> bool:
    """Return True when OCR ran without engine errors, produced usable non-placeholder text, and covered all expected pages."""
    if ocr_engine_errors(result.provenance):
        return False
    if (
        not result.text
        or len(result.text.strip()) < 40
        or is_placeholder_text(result.text)
    ):
        return False
    prov = result.provenance
    if (
        prov is not None
        and prov.pages_expected is not None
        and prov.pages_expected > 0
        and prov.pages_with_text < prov.pages_expected
    ):
        return False
    return True


def mark_ocr_retry_completed(txt_path: Path, reason: str | None = None) -> Path | None:
    """Clear pending automatic OCR retry in the sidecar without altering snapshot extraction provenance."""
    meta_path = provenance_path_for(txt_path)
    if not meta_path.exists():
        return None
    try:
        data = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict):
        return None
    data["ocr_retry_completed"] = True
    if reason:
        data["ocr_retry_resolution"] = reason
    write_text_atomic(
        meta_path, json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    return meta_path


def should_replace_cached_text(
    existing_text: str,
    candidate_text: str | None,
    candidate_provenance: ExtractionProvenance | None = None,
    verified_legal_values: Iterable[str] | None = None,
) -> tuple[bool, str, OcrQualityMetrics, OcrQualityMetrics | None]:
    """Decide whether candidate OCR output should replace existing cached text.

    Rejects empty, placeholder, truncated, incomplete-page, regressing, or unverified legal-value changes.
    """
    existing_metrics = score_ocr_quality(existing_text)
    if not candidate_text or len(candidate_text.strip()) < 40:
        return False, "candidate_empty_or_short", existing_metrics, None
    cleaned = candidate_text.strip()
    if is_placeholder_text(cleaned):
        return False, "candidate_placeholder", existing_metrics, None

    candidate_metrics = score_ocr_quality(cleaned)

    if (
        candidate_provenance is not None
        and candidate_provenance.pages_expected is not None
        and candidate_provenance.pages_expected > 0
        and candidate_provenance.pages_with_text < candidate_provenance.pages_expected
    ):
        return False, "incomplete_page_coverage", existing_metrics, candidate_metrics

    if existing_metrics.char_count >= 200 and candidate_metrics.char_count < int(
        existing_metrics.char_count * 0.70
    ):
        return False, "candidate_truncated", existing_metrics, candidate_metrics

    if candidate_metrics.digit_letter_swaps > existing_metrics.digit_letter_swaps:
        return (
            False,
            "regression_digit_letter_swaps",
            existing_metrics,
            candidate_metrics,
        )

    if candidate_metrics.broken_glyphs > existing_metrics.broken_glyphs:
        return False, "regression_broken_glyphs", existing_metrics, candidate_metrics

    if (
        existing_metrics.article_count > 0
        and candidate_metrics.article_count < existing_metrics.article_count
    ):
        return False, "regression_article_count", existing_metrics, candidate_metrics

    verified_counts = Counter(
        _normalize_legal_value(v)
        for v in (verified_legal_values or ())
        if v and v.strip()
    )
    existing_values = extract_legal_values(existing_text)
    candidate_values = extract_legal_values(cleaned)
    for kind in ("amounts", "dates", "articles"):
        removed = existing_values[kind] - candidate_values[kind]
        added = candidate_values[kind] - existing_values[kind]
        if not removed and not added:
            continue
        if kind == "articles" and removed:
            return (
                False,
                "unverified_legal_value_change",
                existing_metrics,
                candidate_metrics,
            )
        if (added - verified_counts) or sum(removed.values()) > sum(added.values()):
            return (
                False,
                "unverified_legal_value_change",
                existing_metrics,
                candidate_metrics,
            )

    if candidate_metrics.score <= existing_metrics.score:
        return False, "no_quality_improvement", existing_metrics, candidate_metrics

    return True, "improved_quality", existing_metrics, candidate_metrics


def _ensure_vision_ocr_bin() -> tuple[Path | None, str | None]:
    """Compile scripts/vision_ocr.swift once on macOS and return (binary_path, error_or_none)."""
    global _VISION_BIN, _VISION_CHECKED, _VISION_COMPILE_ERROR
    if _VISION_CHECKED:
        return _VISION_BIN, _VISION_COMPILE_ERROR
    with _VISION_LOCK:
        if _VISION_CHECKED:
            return _VISION_BIN, _VISION_COMPILE_ERROR
        _VISION_CHECKED = True
        if sys.platform != "darwin":
            return None, None
        swiftc = shutil.which("swiftc")
        src = Path(__file__).resolve().parent / "vision_ocr.swift"
        if not swiftc or not src.exists():
            _VISION_COMPILE_ERROR = (
                "vision_unavailable: swiftc or vision_ocr.swift missing"
            )
            return None, _VISION_COMPILE_ERROR
        out = Path(tempfile.gettempdir()) / "mcr_vision_ocr"
        module_cache = Path(tempfile.gettempdir()) / "mcr_vision_swift_module_cache"
        if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
            module_cache.mkdir(parents=True, exist_ok=True)
            res = subprocess.run(
                [
                    swiftc,
                    "-O",
                    "-module-cache-path",
                    str(module_cache),
                    str(src),
                    "-o",
                    str(out),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if res.returncode != 0:
                detail = (res.stderr or res.stdout or "").strip().splitlines()
                first = detail[0] if detail else f"exit={res.returncode}"
                _VISION_COMPILE_ERROR = f"vision_compile_failed: {first}"
                return None, _VISION_COMPILE_ERROR
        _VISION_BIN = out
        return _VISION_BIN, None


def _vision_ocr_pdf(pdf_path: Path, max_pages: int = 30, dpi: int = 200) -> _OcrAttempt:
    version = f"macos-{platform.mac_ver()[0]}" if sys.platform == "darwin" else None
    settings: dict[str, object] = {
        "languages": ["pt-BR", "en-US"],
        "dpi": dpi,
        "max_pages": max_pages,
        "recognition_level": "accurate",
    }
    bin_path, compile_err = _ensure_vision_ocr_bin()
    if not bin_path:
        warnings = [compile_err] if compile_err else []
        return _OcrAttempt(
            text=None,
            engine="vision",
            engine_version=version,
            settings=settings,
            pages_total=None,
            pages_expected=None,
            pages_processed=0,
            pages_with_text=0,
            warnings=warnings,
            complete=False,
        )

    proc = subprocess.run(
        [str(bin_path), "--json", str(pdf_path), str(max_pages), str(dpi)],
        capture_output=True,
        text=True,
        check=False,
    )

    warnings: list[str] = []
    pages_total: int | None = None
    pages_expected: int | None = None
    pages_processed = 0
    pages_with_text = 0
    combined = ""
    parsed_json = False

    stdout = (proc.stdout or "").strip()
    if stdout:
        try:
            payload = json.loads(stdout)
            if isinstance(payload, dict):
                parsed_json = True
                pages_total = payload.get("pages_total")
                pages_expected = payload.get("pages_expected")
                pages_processed = int(payload.get("pages_processed") or 0)
                pages_with_text = int(payload.get("pages_with_text") or 0)
                combined = str(payload.get("text") or "").strip()
                for err in payload.get("errors") or []:
                    warnings.append(f"vision_error: {err}")
        except json.JSONDecodeError:
            combined = stdout

    if proc.returncode != 0:
        stderr_msg = (proc.stderr or "").strip()
        if not warnings:
            warnings.append(
                f"vision_failed: exit={proc.returncode}"
                + (f" ({stderr_msg})" if stderr_msg else "")
            )
    elif not parsed_json and proc.stderr and proc.stderr.strip():
        warnings.append(f"vision_stderr: {proc.stderr.strip()}")

    incomplete = (
        pages_expected is not None
        and pages_expected > 0
        and pages_with_text < pages_expected
    )
    if incomplete:
        warnings.append(
            f"vision_incomplete_pages: {pages_with_text}/{pages_expected} pages with text"
        )

    text_ok = combined if len(combined) >= 40 else None
    if text_ok is None and not warnings:
        warnings.append("vision_empty_output")

    complete = (
        proc.returncode == 0
        and text_ok is not None
        and not incomplete
        and not any(w.startswith("vision_error:") for w in warnings)
    )
    return _OcrAttempt(
        text=text_ok,
        engine="vision",
        engine_version=version,
        settings=settings,
        pages_total=pages_total,
        pages_expected=pages_expected,
        pages_processed=pages_processed,
        pages_with_text=pages_with_text,
        warnings=warnings,
        complete=complete,
    )


def _tesseract_ocr_pdf(
    pdf_path: Path,
    lang: str = "por",
    max_pages: int = 30,
    dpi: int = 220,
    psm: int = 6,
    grayscale: bool = False,
    allow_eng_fallback: bool = False,
) -> _OcrAttempt:
    pdftoppm = shutil.which("pdftoppm")
    tesseract = shutil.which("tesseract")
    version = (
        _tool_version("tesseract", [tesseract, "--version"]) if tesseract else None
    )
    settings: dict[str, object] = {
        "lang": lang,
        "dpi": dpi,
        "psm": psm,
        "grayscale": grayscale,
        "max_pages": max_pages,
        "allow_eng_fallback": allow_eng_fallback,
    }
    pages_total = _pdf_page_count(pdf_path)
    pages_expected = min(pages_total, max_pages) if pages_total is not None else None
    warnings: list[str] = []

    if not pdftoppm or not tesseract:
        missing = [
            name
            for name, path in (("pdftoppm", pdftoppm), ("tesseract", tesseract))
            if not path
        ]
        warnings.append(f"tesseract_unavailable: missing {', '.join(missing)}")
        return _OcrAttempt(
            text=None,
            engine="tesseract",
            engine_version=version,
            settings=settings,
            pages_total=pages_total,
            pages_expected=pages_expected,
            pages_processed=0,
            pages_with_text=0,
            warnings=warnings,
            complete=False,
        )

    with tempfile.TemporaryDirectory(prefix="mcr_ocr_") as tmp:
        prefix = Path(tmp) / "page"
        render_cmd = [pdftoppm, "-png"]
        if grayscale:
            render_cmd.append("-gray")
        render_cmd.extend(
            [
                "-r",
                str(dpi),
                "-f",
                "1",
                "-l",
                str(max_pages),
                str(pdf_path),
                str(prefix),
            ]
        )
        render = subprocess.run(render_cmd, capture_output=True, text=True, check=False)
        if render.returncode != 0:
            err_msg = (render.stderr or "").strip()
            warnings.append(
                f"pdftoppm_failed: exit={render.returncode}"
                + (f" ({err_msg})" if err_msg else "")
            )
            return _OcrAttempt(
                text=None,
                engine="tesseract",
                engine_version=version,
                settings=settings,
                pages_total=pages_total,
                pages_expected=pages_expected,
                pages_processed=0,
                pages_with_text=0,
                warnings=warnings,
                complete=False,
            )

        images = sorted(Path(tmp).glob("page-*.png"))
        if pages_expected is None:
            pages_expected = len(images)
        if not images:
            warnings.append("pdftoppm_no_pages_rendered")
            return _OcrAttempt(
                text=None,
                engine="tesseract",
                engine_version=version,
                settings=settings,
                pages_total=pages_total,
                pages_expected=pages_expected,
                pages_processed=0,
                pages_with_text=0,
                warnings=warnings,
                complete=False,
            )

        parts: list[str] = []
        pages_processed = 0
        pages_with_text = 0
        used_eng_fallback = False

        for idx, img in enumerate(images, start=1):
            pages_processed += 1
            proc = subprocess.run(
                [tesseract, str(img), "stdout", "-l", lang, "--psm", str(psm)],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0:
                stderr_first = (proc.stderr or "").strip().splitlines()
                detail = stderr_first[0] if stderr_first else f"exit={proc.returncode}"
                if allow_eng_fallback and lang != "eng":
                    warnings.append(
                        f"tesseract_fallback_eng: page {idx} lang={lang} failed ({detail}); retrying with eng"
                    )
                    used_eng_fallback = True
                    proc = subprocess.run(
                        [tesseract, str(img), "stdout", "-l", "eng", "--psm", str(psm)],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    if proc.returncode != 0:
                        fb_err = (proc.stderr or "").strip().splitlines()
                        fb_detail = fb_err[0] if fb_err else f"exit={proc.returncode}"
                        warnings.append(
                            f"tesseract_page_failed: page {idx} lang=eng ({fb_detail})"
                        )
                else:
                    warnings.append(
                        f"tesseract_page_failed: page {idx} lang={lang} ({detail})"
                    )

            if proc.returncode == 0 and proc.stdout and proc.stdout.strip():
                pages_with_text += 1
                parts.append(proc.stdout.strip())
            elif proc.returncode == 0:
                warnings.append(f"tesseract_page_empty: page {idx}")

        if used_eng_fallback:
            settings["fallback_lang"] = "eng"

        combined = "\n\n".join(parts).strip()
        text_ok = combined if len(combined) >= 40 else None
        if pages_expected > 0 and pages_with_text < pages_expected:
            warnings.append(
                f"tesseract_incomplete_pages: {pages_with_text}/{pages_expected} pages with text"
            )
        complete = text_ok is not None and (
            pages_expected == 0 or pages_with_text >= pages_expected
        )
        return _OcrAttempt(
            text=text_ok,
            engine="tesseract",
            engine_version=version,
            settings=settings,
            pages_total=pages_total,
            pages_expected=pages_expected,
            pages_processed=pages_processed,
            pages_with_text=pages_with_text,
            warnings=warnings,
            complete=complete,
        )


def _ocr_pdf_attempt(
    pdf_path: Path,
    lang: str = "por",
    max_pages: int = 30,
    dpi: int = 220,
    psm: int = 6,
    engine: str = "auto",
    grayscale: bool = False,
    allow_eng_fallback: bool = False,
) -> _OcrAttempt:
    """Run OCR with explicit diagnostics and fallback from Vision to Tesseract."""
    prior_warnings: list[str] = []

    if engine in ("auto", "vision") and sys.platform == "darwin":
        vision = _vision_ocr_pdf(pdf_path, max_pages=max_pages, dpi=min(dpi, 200))
        if vision.complete and vision.text:
            return vision
        if engine == "vision":
            return vision
        if vision.warnings:
            prior_warnings.extend(vision.warnings)
            prior_warnings.append("vision_fallback_to_tesseract")

    tess = _tesseract_ocr_pdf(
        pdf_path,
        lang=lang,
        max_pages=max_pages,
        dpi=dpi,
        psm=psm,
        grayscale=grayscale,
        allow_eng_fallback=allow_eng_fallback,
    )
    if prior_warnings:
        tess.warnings = prior_warnings + tess.warnings
    return tess


def _ocr_pdf(
    pdf_path: Path,
    lang: str = "por",
    max_pages: int = 30,
    dpi: int = 220,
    psm: int = 6,
    engine: str = "auto",
    grayscale: bool = False,
    allow_eng_fallback: bool = False,
) -> str | None:
    """Run Apple Vision OCR on macOS, falling back to pdftoppm + tesseract."""
    return _ocr_pdf_attempt(
        pdf_path,
        lang=lang,
        max_pages=max_pages,
        dpi=dpi,
        psm=psm,
        engine=engine,
        grayscale=grayscale,
        allow_eng_fallback=allow_eng_fallback,
    ).text


def _extract_embedded_text(
    pdf_path: Path,
) -> tuple[str | None, str, str | None, int | None, int, int, list[str]]:
    """Extract embedded PDF text using pdftotext with pypdf fallback on absence or failure."""
    warnings: list[str] = []
    pages_total = _pdf_page_count(pdf_path)

    pdftotext = shutil.which("pdftotext")
    if pdftotext:
        proc = subprocess.run(
            [pdftotext, "-layout", "-enc", "UTF-8", str(pdf_path), "-"],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            raw = proc.stdout or ""
            version = _tool_version("pdftotext", [pdftotext, "-v"])
            page_chunks = raw.split("\f")
            if page_chunks and not page_chunks[-1].strip() and len(page_chunks) > 1:
                page_chunks = page_chunks[:-1]
            pages_with_text = sum(1 for chunk in page_chunks if chunk.strip())
            pages_processed = (
                pages_total if pages_total is not None else len(page_chunks)
            )
            return (
                raw,
                "pdftotext",
                version,
                pages_total,
                pages_processed,
                pages_with_text,
                warnings,
            )
        stderr_first = (proc.stderr or "").strip().splitlines()
        detail = stderr_first[0] if stderr_first else f"exit={proc.returncode}"
        warnings.append(f"pdftotext_failed: {detail}; falling back to pypdf")

    try:
        import pypdf  # type: ignore[import-not-found]

        reader = pypdf.PdfReader(str(pdf_path))
        parts = [(page.extract_text() or "") for page in reader.pages]
        pages_processed = len(parts)
        pages_with_text = sum(1 for p in parts if p.strip())
        version = getattr(pypdf, "__version__", None)
        return (
            "\n".join(parts),
            "pypdf",
            f"pypdf {version}" if version else "pypdf",
            pages_total if pages_total is not None else pages_processed,
            pages_processed,
            pages_with_text,
            warnings,
        )
    except Exception as exc:
        if pdftotext:
            warnings.append(f"pypdf_fallback_failed: {exc}")
        return None, "none", None, pages_total, 0, 0, warnings


def _ocr_result(
    pdf_sha256: str | None,
    attempt: _OcrAttempt,
    pages_total: int | None,
    warnings: list[str],
) -> ExtractionResult:
    method = "ocr" if attempt.text else "none"
    return ExtractionResult(
        text=attempt.text,
        method=method,
        provenance=ExtractionProvenance(
            source_pdf_sha256=pdf_sha256,
            method=method,
            engine=attempt.engine,
            engine_version=attempt.engine_version,
            settings=attempt.settings,
            pages_total=attempt.pages_total
            if attempt.pages_total is not None
            else pages_total,
            pages_expected=attempt.pages_expected,
            pages_processed=attempt.pages_processed,
            pages_with_text=attempt.pages_with_text,
            warnings=warnings,
            text_sha256=_sha256_text(attempt.text),
        ),
    )


def extract_pdf_text_with_provenance(
    pdf_path: Path,
    ocr: bool = True,
    ocr_lang: str = "por",
    ocr_max_pages: int = 30,
    ocr_dpi: int = 220,
    ocr_psm: int = 6,
    ocr_engine: str = "auto",
    ocr_grayscale: bool = False,
    allow_eng_fallback: bool = False,
    force_ocr: bool = False,
) -> ExtractionResult:
    """Extract UTF-8 text from a PDF and return structured extraction provenance."""
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        return ExtractionResult(
            text=None,
            method="none",
            provenance=ExtractionProvenance(
                source_pdf_sha256=None,
                method="none",
                engine="none",
                engine_version=None,
                warnings=["pdf_missing_or_empty"],
            ),
        )

    pdf_sha256 = _sha256_file(pdf_path)
    warnings: list[str] = []

    if not force_ocr:
        (
            text,
            method,
            engine_version,
            pages_total,
            pages_processed,
            pages_with_text,
            embed_warnings,
        ) = _extract_embedded_text(pdf_path)
        warnings.extend(embed_warnings)

        if text and len(text.strip()) >= 40:
            cleaned = text.strip()
            if is_placeholder_text(cleaned):
                return ExtractionResult(
                    text=None,
                    method="placeholder",
                    provenance=ExtractionProvenance(
                        source_pdf_sha256=pdf_sha256,
                        method="placeholder",
                        engine=method,
                        engine_version=engine_version,
                        pages_total=pages_total,
                        pages_expected=pages_total,
                        pages_processed=pages_processed,
                        pages_with_text=pages_with_text,
                        warnings=warnings,
                        text_sha256=None,
                    ),
                )
            if ocr and looks_like_bad_ocr(cleaned):
                attempt = _ocr_pdf_attempt(
                    pdf_path,
                    lang=ocr_lang,
                    max_pages=ocr_max_pages,
                    dpi=ocr_dpi,
                    psm=ocr_psm,
                    engine=ocr_engine,
                    grayscale=ocr_grayscale,
                    allow_eng_fallback=allow_eng_fallback,
                )
                combined_warnings = (
                    warnings + ["embedded_text_looks_like_bad_ocr"] + attempt.warnings
                )
                if attempt.text:
                    return _ocr_result(
                        pdf_sha256, attempt, pages_total, combined_warnings
                    )
                warnings = combined_warnings
            return ExtractionResult(
                text=cleaned,
                method=method,
                provenance=ExtractionProvenance(
                    source_pdf_sha256=pdf_sha256,
                    method=method,
                    engine=method,
                    engine_version=engine_version,
                    settings={"layout": True, "encoding": "UTF-8"}
                    if method == "pdftotext"
                    else {},
                    pages_total=pages_total,
                    pages_expected=pages_total,
                    pages_processed=pages_processed,
                    pages_with_text=pages_with_text,
                    warnings=warnings,
                    text_sha256=_sha256_text(cleaned),
                ),
            )
    else:
        pages_total = _pdf_page_count(pdf_path)

    if ocr:
        attempt = _ocr_pdf_attempt(
            pdf_path,
            lang=ocr_lang,
            max_pages=ocr_max_pages,
            dpi=ocr_dpi,
            psm=ocr_psm,
            engine=ocr_engine,
            grayscale=ocr_grayscale,
            allow_eng_fallback=allow_eng_fallback,
        )
        return _ocr_result(
            pdf_sha256, attempt, pages_total, warnings + attempt.warnings
        )

    return ExtractionResult(
        text=None,
        method="none",
        provenance=ExtractionProvenance(
            source_pdf_sha256=pdf_sha256,
            method="none",
            engine="none",
            engine_version=None,
            pages_total=pages_total,
            pages_expected=pages_total,
            pages_processed=0,
            pages_with_text=0,
            warnings=warnings,
            text_sha256=None,
        ),
    )


def extract_pdf_text(
    pdf_path: Path,
    ocr: bool = True,
    ocr_lang: str = "por",
    ocr_max_pages: int = 30,
    ocr_dpi: int = 220,
    ocr_psm: int = 6,
    ocr_engine: str = "auto",
    ocr_grayscale: bool = False,
    allow_eng_fallback: bool = False,
) -> tuple[str | None, str]:
    """Extract UTF-8 text from a PDF.

    Returns (text_or_none, method) where method is 'pdftotext', 'pypdf', 'ocr', 'placeholder', or 'none'.
    """
    result = extract_pdf_text_with_provenance(
        pdf_path,
        ocr=ocr,
        ocr_lang=ocr_lang,
        ocr_max_pages=ocr_max_pages,
        ocr_dpi=ocr_dpi,
        ocr_psm=ocr_psm,
        ocr_engine=ocr_engine,
        ocr_grayscale=ocr_grayscale,
        allow_eng_fallback=allow_eng_fallback,
    )
    return result.text, result.method
