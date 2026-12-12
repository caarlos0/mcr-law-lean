"""Opt-in heuristic AI-drafting triage for SAPL legislative justifications.

Uses the TypeSafe System One API (pinned to ``jev-1.14.0``) to score
date- and law-number-redacted justification sections extracted from SAPL
``materialegislativa`` PDFs.

This module is strictly opt-in and isolated from the Lean 4 formal
verification pipeline (``scripts/analyze.py``, ``scripts/gen_lean.py``,
``resultados/achados.json``, and ``BrLaw/``). All emitted records carry
``evidencia: "heuristic_unverified"`` and are triage hints, not proof of
AI authorship.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable

from scripts.sources.sapl import MCR_CONFIG, USER_AGENT, NormaMeta, load_catalog

TYPESAFE_API_URL = "https://api.typesafe.ai/v1/systemone"
DEFAULT_MODEL = "jev-1.14.0"
PROMPT_VERSION = "v1"
EVIDENCIA_HEURISTIC = "heuristic_unverified"

DEFAULT_YEARS = "2023-2026"
DEFAULT_WORKERS = 8
DEFAULT_THRESHOLD = 0.5
DEFAULT_OUT = Path("resultados/ai_drafting.json")
DEFAULT_CACHE_DIR = Path("data/mcr/ai_drafting")
DEFAULT_CATALOG_PATH = Path("data/mcr/catalog.json")
DEFAULT_MAX_PDF_BYTES = 10 * 1024 * 1024  # 10 MB
MAX_STATE_CHARS = 24_000

# Published TypeSafe Jev 1.14 pricing: $0.042 per 1M input tokens, output free.
INPUT_COST_PER_MILLION_USD = 0.042
CHARS_PER_TOKEN_ESTIMATE = 4.0
PROMPT_OVERHEAD_TOKENS = 380

CALIBRATION_PRE_MAX_YEAR = 2021
CALIBRATION_RECENT_MIN_YEAR = 2023
CALIBRATION_PER_COHORT = 10

QUESTIONS_SCHEMA: dict[str, dict[str, Any]] = {
    "ai_drafted": {
        "type": "noul",
        "instructions": (
            "Estimate the probability that this Brazilian municipal legislative "
            "justification was substantially drafted or rewritten by an LLM/AI "
            "assistant rather than written directly by a human municipal drafter. "
            "Ignore redacted placeholders like [ANO], [DATA], [NORMA], [PROPOSICAO]."
        ),
    },
    "ai_likelihood": {
        "type": "score",
        "instructions": (
            "Rate the overall likelihood that this legislative justification was "
            "drafted or heavily rewritten with an LLM, based solely on prose style "
            "and rhetorical structure."
        ),
        "criteria": [
            "0: Strongly human-written; idiosyncratic local phrasing, conventional bureaucratic syntax, or uneven drafting",
            "1: Likely human-written; standard municipal administrative prose without clear LLM stylistic markers",
            "2: Ambiguous or mixed; some polished or generic phrasing, insufficient signal to distinguish",
            "3: Likely AI-assisted; multiple LLM markers such as formulaic transitions, symmetrical lists, or generic policy framing",
            "4: Strongly AI-drafted; pervasive LLM rhetorical structure, overly smooth generic synthesis, and characteristic AI cadence",
        ],
    },
    "llm_prose_style": {
        "type": "noul",
        "instructions": (
            "Does the text exhibit characteristic LLM prose style in Portuguese "
            "(formulaic topic-sentence paragraphs, generic policy platitudes, "
            "symmetrical tripartite lists, and smooth transitional signposting)?"
        ),
    },
    "federal_or_model_template": {
        "type": "noul",
        "instructions": (
            "Does the text appear to be copied or lightly adapted from a standard "
            "federal, state, or institutional model template rather than freshly drafted?"
        ),
    },
    "ocr_artifacts": {
        "type": "noul",
        "instructions": (
            "Does the text contain noticeable OCR or PDF extraction artifacts "
            "(broken words, garbled characters, merged columns, missing diacritics) "
            "that could distort stylistic judgment?"
        ),
    },
}

_MONTHS_PT = (
    r"janeiro|fevereiro|mar[cç]o|abril|maio|junho|julho|agosto|"
    r"setembro|outubro|novembro|dezembro"
)

_NUM_MARKER = r"(?:n[\.\s]*[º°o]|n\.?|n[úu]mero)?\s*"
_DOC_NUM = r"(?:\d{1,3}(?:\.\d{3})+|\d+)(?:[-–]\d+)?(?:/(?:\d{4}|\d{2}))?(?!\d)"

# Ordered from most specific compound patterns to general standalone years.
_REDACTION_RULES: tuple[tuple[str, re.Pattern[str], str], ...] = (
    (
        "proposicao",
        re.compile(
            r"\b(?:"
            r"Projeto\s+de\s+Lei\s+Complementar|"
            r"Projeto\s+de\s+Lei\s+Ordin[áa]ria|"
            r"Projeto\s+de\s+Lei|"
            r"Projeto\s+de\s+Resolu[çc][ãa]o|"
            r"Projeto\s+de\s+Decreto\s+Legislativo|"
            r"Emenda\s+[àa]\s+Lei\s+Org[âa]nica|"
            r"PLC|PLO|PL|PR|PDL|"
            r"Proposi[çc][ãa]o|Indica[çc][ãa]o|Requerimento|Mo[çc][ãa]o|"
            r"Of[íi]cio|Mensagem(?:\s+de\s+Lei)?|Protocolo|"
            r"Processo(?:\s+Administrativo|\s+Legislativo)?"
            r")\s+" + _NUM_MARKER + _DOC_NUM,
            re.IGNORECASE,
        ),
        "[PROPOSICAO]",
    ),
    (
        "norma",
        re.compile(
            r"\b(?:"
            r"Lei\s+Complementar(?:\s+(?:Municipal|Estadual|Federal))?|"
            r"Lei\s+Ordin[áa]ria(?:\s+(?:Municipal|Estadual|Federal))?|"
            r"Lei\s+(?:Municipal|Estadual|Federal)|"
            r"Lei|"
            r"Decreto\s+Legislativo|"
            r"Decreto(?:\s+(?:Municipal|Estadual|Federal))?|"
            r"Resolu[çc][ãa]o|Portaria|Medida\s+Provis[óo]ria|"
            r"LC|LO|MP"
            r")\s+" + _NUM_MARKER + _DOC_NUM,
            re.IGNORECASE,
        ),
        "[NORMA]",
    ),
    (
        "data_extenso_completa",
        re.compile(
            r"\b(?:aos\s+)?\d{1,2}\s*[º°o]?\s*(?:dias?\s+do\s+m[êe]s\s+)?de\s+"
            r"(?:" + _MONTHS_PT + r")\s+de\s+(?:19|20)\d{2}\b",
            re.IGNORECASE,
        ),
        "[DATA]",
    ),
    (
        "data_mes_ano",
        re.compile(
            r"\b(?:" + _MONTHS_PT + r")\s*(?:de|/)\s*(?:19|20)\d{2}\b",
            re.IGNORECASE,
        ),
        "[DATA]",
    ),
    (
        "data_iso",
        re.compile(r"\b(?:19|20)\d{2}[-/]\d{1,2}[-/]\d{1,2}\b"),
        "[DATA]",
    ),
    (
        "data_numerica",
        re.compile(r"\b\d{1,2}[/\.-]\d{1,2}[/\.-](?:(?:19|20)\d{2}|\d{2})\b"),
        "[DATA]",
    ),
    (
        "ano",
        re.compile(r"(?<!\d)(?:19|20)\d{2}(?!\d)"),
        "[ANO]",
    ),
)

_JUSTIF_HEADER_RE = re.compile(
    r"^\s*(?:[IVXLCDM]+\s*[-–\.\)]\s*)?"
    r"(?P<kind>JUSTIFICATIVA|EXPOSI[ÇC][ÃA]O\s+DE\s+MOTIVOS)"
    r"(?:\s*[:\-–].{0,80})?\s*$",
    re.IGNORECASE | re.MULTILINE,
)

_MENSAGEM_HEADER_RE = re.compile(
    r"^\s*(?:[IVXLCDM]+\s*[-–\.\)]\s*)?"
    r"(?P<kind>MENSAGEM(?:\s+(?:DE\s+LEI|JUSTIFICATIVA|EXPLICATIVA))?)"
    r"(?:\s+(?:N[\.\s]*[º°o]?\.?\s*\d+[^\n]{0,40})|\s*[:\-–].{0,80})?\s*$",
    re.IGNORECASE | re.MULTILINE,
)

_BILL_START_RE = re.compile(
    r"^\s*(?:"
    r"PROJETO\s+DE\s+LEI\b|"
    r"PROJETO\s+DE\s+RESOLU[ÇC][ÃA]O\b|"
    r"PROJETO\s+DE\s+DECRETO\s+LEGISLATIVO\b|"
    r"Art\.\s*1[º°o]?\b"
    r")",
    re.IGNORECASE | re.MULTILINE,
)


@dataclass
class MateriaItem:
    materia_id: int
    ano: int
    numero: str
    tipo: str
    ementa: str
    url_materia: str
    url_pdf: str | None
    norma_source_id: int | None = None
    urn: str | None = None


def parse_years_spec(spec: str) -> list[int]:
    """Parse a year specification such as ``2023-2026`` or ``2020,2021,2023-2026``."""
    years: set[int] = set()
    for part in spec.split(","):
        token = part.strip()
        if not token:
            continue
        if "-" in token:
            pieces = token.split("-", 1)
            start = int(pieces[0].strip())
            end = int(pieces[1].strip())
            if start > end:
                raise ValueError(f"Invalid year range: {token!r}")
            years.update(range(start, end + 1))
        else:
            years.add(int(token))
    if not years:
        raise ValueError(f"Empty year specification: {spec!r}")
    return sorted(years)


def redact_temporal_and_law_ids(text: str) -> tuple[str, int]:
    """Redact years (19xx/20xx), dates, and law/project/protocol identifiers.

    Returns ``(redacted_text, total_replacements)``.
    """
    redacted = text
    total = 0
    for _name, pattern, replacement in _REDACTION_RULES:
        redacted, count = pattern.subn(replacement, redacted)
        total += count
    return redacted, total


def _clean_extracted_text(text: str) -> str:
    cleaned = text.replace("\r\n", "\n").replace("\r", "\n").replace("\x0c", "\n\n")
    cleaned = re.sub(r"[ \t]+\n", "\n", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def extract_justification_section(text: str, max_chars: int = MAX_STATE_CHARS) -> tuple[str, str, bool]:
    """Locate the justification section of a SAPL legislative bill text.

    Returns ``(section_text, section_kind, truncated)`` where ``section_kind`` is
    one of ``justificativa``, ``exposicao_de_motivos``, ``mensagem``, or
    ``full_text``.
    """
    cleaned = _clean_extracted_text(text)
    if not cleaned:
        return "", "empty", False

    section = cleaned
    kind = "full_text"

    m_justif = _JUSTIF_HEADER_RE.search(cleaned)
    if m_justif:
        raw_kind = m_justif.group("kind").lower()
        kind = "exposicao_de_motivos" if "motivos" in raw_kind else "justificativa"
        tail = cleaned[m_justif.start() :].strip()
        # If the justification appears before the bill text, stop at the bill header.
        after_header = cleaned[m_justif.end() :]
        m_bill = _BILL_START_RE.search(after_header)
        if m_bill and m_bill.start() >= 120:
            tail = cleaned[m_justif.start() : m_justif.end() + m_bill.start()].strip()
        section = tail
    else:
        m_msg = _MENSAGEM_HEADER_RE.search(cleaned)
        if m_msg:
            kind = "mensagem"
            after_header = cleaned[m_msg.end() :]
            m_bill = _BILL_START_RE.search(after_header)
            if m_bill and m_bill.start() >= 120:
                section = cleaned[m_msg.start() : m_msg.end() + m_bill.start()].strip()
            else:
                section = cleaned[m_msg.start() :].strip()

    truncated = len(section) > max_chars
    if truncated:
        section = section[:max_chars].rstrip()
    return section, kind, truncated


def compute_cache_key(redacted_text: str, model: str, prompt_version: str = PROMPT_VERSION) -> str:
    """Compute deterministic cache key ``sha256(redacted_text + model + prompt_version)``."""
    h = hashlib.sha256()
    h.update(redacted_text.encode("utf-8"))
    h.update(b"\x00")
    h.update(model.encode("utf-8"))
    h.update(b"\x00")
    h.update(prompt_version.encode("utf-8"))
    return h.hexdigest()


def _atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def load_cached_response(cache_dir: Path, cache_key: str) -> dict[str, Any] | None:
    path = cache_dir / "responses" / f"{cache_key}.json"
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def save_cached_response(cache_dir: Path, cache_key: str, response: dict[str, Any]) -> Path:
    path = cache_dir / "responses" / f"{cache_key}.json"
    _atomic_write_json(path, response)
    return path


def estimate_tokens(char_count: int) -> int:
    if char_count <= 0:
        return 0
    return math.ceil(char_count / CHARS_PER_TOKEN_ESTIMATE) + PROMPT_OVERHEAD_TOKENS


def estimate_cost_usd(input_tokens: int) -> float:
    return round((input_tokens / 1_000_000.0) * INPUT_COST_PER_MILLION_USD, 6)


def build_systemone_payload(redacted_text: str, model: str = DEFAULT_MODEL) -> dict[str, Any]:
    return {
        "model": model,
        "state": redacted_text,
        "questions": QUESTIONS_SCHEMA,
    }


def parse_systemone_response(raw: dict[str, Any]) -> tuple[dict[str, float | None], dict[str, int]]:
    """Extract normalized 5-question scores and token usage from a TypeSafe response."""
    answers = raw.get("answers")
    if not isinstance(answers, dict):
        raise ValueError("TypeSafe response missing 'answers' object")

    def _noul(name: str) -> float | None:
        entry = answers.get(name)
        if not isinstance(entry, dict):
            return None
        val = entry.get("noul")
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            return round(float(val), 6)
        return None

    def _score(name: str) -> float | None:
        entry = answers.get(name)
        if not isinstance(entry, dict):
            return None
        val = entry.get("score")
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            return round(float(val), 6)
        return None

    scores: dict[str, float | None] = {
        "ai_drafted": _noul("ai_drafted"),
        "ai_likelihood": _score("ai_likelihood"),
        "llm_prose_style": _noul("llm_prose_style"),
        "federal_or_model_template": _noul("federal_or_model_template"),
        "ocr_artifacts": _noul("ocr_artifacts"),
    }

    raw_usage = raw.get("usage") if isinstance(raw.get("usage"), dict) else {}
    usage = {
        "input_tokens": int(raw_usage.get("input_tokens") or 0),
        "output_tokens": int(raw_usage.get("output_tokens") or 0),
    }
    return scores, usage


def call_typesafe_api(
    redacted_text: str,
    *,
    api_key: str,
    model: str = DEFAULT_MODEL,
    api_url: str = TYPESAFE_API_URL,
    timeout: int = 60,
    max_retries: int = 2,
    urlopen: Callable[..., Any] = urllib.request.urlopen,
) -> dict[str, Any]:
    """Call TypeSafe ``POST /v1/systemone`` using stdlib ``urllib.request``.

    Never logs or returns ``api_key``.
    """
    payload = build_systemone_payload(redacted_text, model=model)
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        api_url,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
    )

    last_err: Exception | None = None
    for attempt in range(max_retries + 1):
        try:
            with urlopen(req, timeout=timeout) as resp:
                raw_bytes = resp.read()
            parsed = json.loads(raw_bytes.decode("utf-8"))
            if not isinstance(parsed, dict):
                raise ValueError("TypeSafe API returned non-object JSON")
            return parsed
        except urllib.error.HTTPError as exc:
            code = exc.code
            exc.close()
            last_err = RuntimeError(f"TypeSafe API HTTP {code}")
            if code in {429, 500, 502, 503, 504} and attempt < max_retries:
                time.sleep(0.5 * (2**attempt))
                continue
            raise last_err from None
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_err = RuntimeError(f"TypeSafe API network error: {exc.reason if hasattr(exc, 'reason') else exc}")
            if attempt < max_retries:
                time.sleep(0.5 * (2**attempt))
                continue
            raise last_err from None
    raise RuntimeError(str(last_err or "TypeSafe API request failed"))


def _normalize_https(url: str | None, base_url: str) -> str | None:
    if not url:
        return None
    if url.startswith("http://") and base_url.startswith("https://"):
        return "https://" + url[len("http://") :]
    if url.startswith("/"):
        return base_url.rstrip("/") + url
    return url


def _http_get_json(
    url: str,
    *,
    timeout: int = 30,
    urlopen: Callable[..., Any] = urllib.request.urlopen,
) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object from {url}")
    return data


def download_pdf_capped(
    url: str,
    dest: Path,
    *,
    max_bytes: int = DEFAULT_MAX_PDF_BYTES,
    timeout: int = 30,
    urlopen: Callable[..., Any] = urllib.request.urlopen,
) -> tuple[bool, str | None]:
    """Download a PDF enforcing a strict byte cap and ``%PDF-`` magic check."""
    if dest.exists() and 0 < dest.stat().st_size <= max_bytes:
        head = dest.read_bytes()[:5]
        if head == b"%PDF-":
            return True, None

    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(req, timeout=timeout) as resp:
            content_length = None
            headers = getattr(resp, "headers", None)
            if headers is not None:
                raw_cl = headers.get("Content-Length")
                if raw_cl and str(raw_cl).strip().isdigit():
                    content_length = int(str(raw_cl).strip())
            if content_length is not None and content_length > max_bytes:
                return False, f"pdf_too_large:{content_length}"

            chunks: list[bytes] = []
            total = 0
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                total += len(chunk)
                if total > max_bytes:
                    return False, f"pdf_too_large:>{max_bytes}"
                chunks.append(chunk)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return False, f"download_error:{exc}"

    data = b"".join(chunks)
    if not data.startswith(b"%PDF-"):
        return False, "invalid_pdf_header"

    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{dest.name}.", suffix=".tmp", dir=str(dest.parent))
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.replace(tmp_name, dest)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    return True, None


def extract_pdf_text_pdftotext(pdf_path: Path, timeout: int = 30) -> tuple[str | None, str | None]:
    """Extract PDF text using ``pdftotext -layout -enc UTF-8``."""
    binary = shutil.which("pdftotext")
    if not binary:
        return None, "pdftotext_not_found"
    try:
        proc = subprocess.run(
            [binary, "-layout", "-enc", "UTF-8", str(pdf_path), "-"],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return None, f"pdftotext_error:{exc}"
    if proc.returncode != 0:
        err = (proc.stderr or "").strip().splitlines()
        detail = err[0] if err else f"rc={proc.returncode}"
        return None, f"pdftotext_failed:{detail}"
    return proc.stdout, None


def _fetch_materia_detail(
    base_url: str,
    materia_id: int,
    cache_dir: Path,
    *,
    timeout: int = 30,
    urlopen: Callable[..., Any] = urllib.request.urlopen,
) -> dict[str, Any] | None:
    cache_path = cache_dir / "materias" / f"{materia_id}.json"
    if cache_path.exists():
        try:
            data = json.loads(cache_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (OSError, ValueError):
            pass

    url = f"{base_url.rstrip('/')}/api/materia/materialegislativa/{materia_id}/?format=json"
    try:
        data = _http_get_json(url, timeout=timeout, urlopen=urlopen)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return None
    _atomic_write_json(cache_path, data)
    return data


def _materia_from_api_record(
    rec: dict[str, Any],
    base_url: str,
    norma: NormaMeta | None = None,
) -> MateriaItem | None:
    raw_id = rec.get("id")
    if not isinstance(raw_id, int) or raw_id <= 0:
        return None
    link_backend = rec.get("link_detail_backend") or f"/materia/{raw_id}"
    return MateriaItem(
        materia_id=raw_id,
        ano=int(rec.get("ano") or (norma.ano if norma else 0)),
        numero=str(rec.get("numero") or (norma.numero if norma else "")).strip(),
        tipo=str(rec.get("__str__") or (norma.tipo_sigla if norma else "")).strip(),
        ementa=str(rec.get("ementa") or (norma.ementa if norma else "")).strip(),
        url_materia=_normalize_https(link_backend, base_url) or "",
        url_pdf=_normalize_https(rec.get("texto_original"), base_url),
        norma_source_id=norma.source_id if norma else None,
        urn=norma.urn if norma else None,
    )


def collect_materias_for_years(
    years: Iterable[int],
    *,
    base_url: str,
    cache_dir: Path,
    catalog_path: Path | None = None,
    limit: int | None = None,
    delay_seconds: float = 0.15,
    urlopen: Callable[..., Any] = urllib.request.urlopen,
) -> list[MateriaItem]:
    """Collect SAPL ``materialegislativa`` items for ``years``.

    Uses cached ``catalog.json`` when present to link laws to their originating
    ``materia_id``; otherwise queries ``/api/materia/materialegislativa/?ano=...``
    directly.
    """
    year_set = set(years)
    items: list[MateriaItem] = []
    seen_materias: set[int] = set()

    if catalog_path is not None and catalog_path.exists():
        catalog = load_catalog(catalog_path)
        matching = [n for n in catalog if n.ano in year_set and n.materia_id is not None]
        matching.sort(key=lambda n: (n.ano, n.source_id))
        for norma in matching:
            assert norma.materia_id is not None
            if norma.materia_id in seen_materias:
                continue
            seen_materias.add(norma.materia_id)
            rec = _fetch_materia_detail(base_url, norma.materia_id, cache_dir, urlopen=urlopen)
            if rec is None:
                continue
            item = _materia_from_api_record(rec, base_url, norma=norma)
            if item is not None:
                items.append(item)
            if limit is not None and len(items) >= limit:
                return items
        return items

    for year in sorted(year_set):
        params = urllib.parse.urlencode({"format": "json", "ano": year, "page_size": 100})
        url: str | None = f"{base_url.rstrip('/')}/api/materia/materialegislativa/?{params}"
        seen_urls: set[str] = set()
        while url and url not in seen_urls:
            seen_urls.add(url)
            data = _http_get_json(url, urlopen=urlopen)
            for rec in data.get("results", []):
                if not isinstance(rec, dict):
                    continue
                item = _materia_from_api_record(rec, base_url)
                if item is None or item.materia_id in seen_materias:
                    continue
                seen_materias.add(item.materia_id)
                items.append(item)
                if limit is not None and len(items) >= limit:
                    return items
            next_url = data.get("pagination", {}).get("links", {}).get("next")
            url = _normalize_https(next_url, base_url)
            if url and delay_seconds > 0:
                time.sleep(delay_seconds)
    return items


def compute_calibration_metrics(
    pre_2022_results: list[dict[str, Any]],
    recent_results: list[dict[str, Any]],
    *,
    threshold: float = DEFAULT_THRESHOLD,
) -> dict[str, Any]:
    """Compute confusion matrix and false-positive rate for pre-2022 vs recent cohorts."""

    def _valid_scores(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [
            r
            for r in rows
            if r.get("status") == "ok"
            and isinstance((r.get("scores") or {}).get("ai_drafted"), (int, float))
        ]

    pre_ok = _valid_scores(pre_2022_results)
    rec_ok = _valid_scores(recent_results)

    fp = sum(1 for r in pre_ok if float(r["scores"]["ai_drafted"]) >= threshold)
    tn = len(pre_ok) - fp
    tp_cohort = sum(1 for r in rec_ok if float(r["scores"]["ai_drafted"]) >= threshold)
    fn_cohort = len(rec_ok) - tp_cohort

    fpr = round(fp / len(pre_ok), 4) if pre_ok else None
    recent_flag_rate = round(tp_cohort / len(rec_ok), 4) if rec_ok else None

    def _mean(rows: list[dict[str, Any]], key: str) -> float | None:
        vals = [
            float(r["scores"][key])
            for r in rows
            if isinstance((r.get("scores") or {}).get(key), (int, float))
        ]
        return round(sum(vals) / len(vals), 4) if vals else None

    return {
        "threshold": threshold,
        "pre_2022_total": len(pre_ok),
        "recent_total": len(rec_ok),
        "confusion_matrix": {
            "pre_2022_flagged_fp": fp,
            "pre_2022_unflagged_tn": tn,
            "recent_flagged": tp_cohort,
            "recent_unflagged": fn_cohort,
        },
        "false_positive_rate": fpr,
        "recent_flag_rate": recent_flag_rate,
        "mean_ai_drafted_pre_2022": _mean(pre_ok, "ai_drafted"),
        "mean_ai_drafted_recent": _mean(rec_ok, "ai_drafted"),
        "mean_ai_likelihood_pre_2022": _mean(pre_ok, "ai_likelihood"),
        "mean_ai_likelihood_recent": _mean(rec_ok, "ai_likelihood"),
    }


def score_item(
    item: MateriaItem,
    *,
    cache_dir: Path,
    model: str,
    api_key: str | None,
    threshold: float = DEFAULT_THRESHOLD,
    dry_run: bool = False,
    max_pdf_bytes: int = DEFAULT_MAX_PDF_BYTES,
    api_url: str = TYPESAFE_API_URL,
    urlopen: Callable[..., Any] = urllib.request.urlopen,
    pdf_extractor: Callable[[Path], tuple[str | None, str | None]] = extract_pdf_text_pdftotext,
) -> dict[str, Any]:
    """Download, extract, redact, and score (or dry-run estimate) one SAPL materia."""
    base: dict[str, Any] = {
        "evidencia": EVIDENCIA_HEURISTIC,
        "materia_id": item.materia_id,
        "norma_source_id": item.norma_source_id,
        "urn": item.urn,
        "tipo": item.tipo,
        "numero": item.numero,
        "ano": item.ano,
        "ementa": item.ementa,
        "source_pdf_url": item.url_pdf,
        "source_materia_url": item.url_materia,
    }

    if not item.url_pdf:
        return {**base, "status": "skipped", "error": "missing_pdf_url"}

    pdf_path = cache_dir / "pdfs" / f"materia_{item.materia_id}.pdf"
    ok, err = download_pdf_capped(item.url_pdf, pdf_path, max_bytes=max_pdf_bytes, urlopen=urlopen)
    if not ok:
        return {**base, "status": "error", "error": err or "download_failed"}

    raw_text, ext_err = pdf_extractor(pdf_path)
    if raw_text is None:
        return {**base, "status": "error", "error": ext_err or "extraction_failed"}

    section_text, section_kind, truncated = extract_justification_section(raw_text)
    if not section_text:
        return {**base, "status": "skipped", "error": "empty_text"}

    redacted_text, redactions_count = redact_temporal_and_law_ids(section_text)
    cache_key = compute_cache_key(redacted_text, model, PROMPT_VERSION)
    est_tokens = estimate_tokens(len(redacted_text))

    cached_raw = load_cached_response(cache_dir, cache_key)
    meta_fields = {
        "section_kind": section_kind,
        "raw_chars": len(section_text),
        "redacted_chars": len(redacted_text),
        "truncated": truncated,
        "redactions_count": redactions_count,
        "cache_key": cache_key,
        "estimated_input_tokens": est_tokens,
    }

    if dry_run:
        return {
            **base,
            **meta_fields,
            "status": "dry_run",
            "cached": cached_raw is not None,
            "estimated_cost_usd": 0.0 if cached_raw is not None else estimate_cost_usd(est_tokens),
        }

    cached = cached_raw is not None
    if cached_raw is not None:
        raw_resp = cached_raw
    else:
        if not api_key:
            return {**base, **meta_fields, "status": "error", "error": "missing_api_key"}
        try:
            raw_resp = call_typesafe_api(
                redacted_text,
                api_key=api_key,
                model=model,
                api_url=api_url,
                urlopen=urlopen,
            )
        except Exception as exc:
            return {**base, **meta_fields, "status": "error", "error": str(exc)}
        save_cached_response(cache_dir, cache_key, raw_resp)

    try:
        scores, usage = parse_systemone_response(raw_resp)
    except ValueError as exc:
        return {**base, **meta_fields, "status": "error", "error": str(exc)}

    ai_prob = scores.get("ai_drafted")
    flagged = bool(ai_prob is not None and ai_prob >= threshold)
    return {
        **base,
        **meta_fields,
        "status": "ok",
        "cached": cached,
        "scores": scores,
        "flagged": flagged,
        "usage": usage,
    }


def _score_batch(
    items: list[MateriaItem],
    *,
    workers: int,
    **kwargs: Any,
) -> list[dict[str, Any]]:
    if not items:
        return []
    if workers <= 1 or len(items) == 1:
        return [score_item(it, **kwargs) for it in items]
    results: list[dict[str, Any] | None] = [None] * len(items)
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        future_to_idx = {pool.submit(score_item, it, **kwargs): idx for idx, it in enumerate(items)}
        for fut in concurrent.futures.as_completed(future_to_idx):
            results[future_to_idx[fut]] = fut.result()
    return [r for r in results if r is not None]


def summarize_results(results: list[dict[str, Any]], *, dry_run: bool = False) -> dict[str, Any]:
    total = len(results)
    ok_rows = [r for r in results if r.get("status") == "ok"]
    dry_rows = [r for r in results if r.get("status") == "dry_run"]
    cached_count = sum(1 for r in results if r.get("cached") is True)
    skipped_count = sum(1 for r in results if r.get("status") == "skipped")
    error_count = sum(1 for r in results if r.get("status") == "error")
    flagged_count = sum(1 for r in ok_rows if r.get("flagged") is True)

    total_chars = sum(int(r.get("redacted_chars") or 0) for r in results)
    if dry_run:
        uncached_tokens = sum(
            int(r.get("estimated_input_tokens") or 0)
            for r in dry_rows
            if not r.get("cached")
        )
        total_est_tokens = sum(int(r.get("estimated_input_tokens") or 0) for r in dry_rows)
        return {
            "total": total,
            "eligible": len(dry_rows),
            "cached": cached_count,
            "uncached": len(dry_rows) - cached_count,
            "skipped": skipped_count,
            "errors": error_count,
            "total_redacted_chars": total_chars,
            "estimated_total_input_tokens": total_est_tokens,
            "estimated_uncached_input_tokens": uncached_tokens,
            "estimated_cost_usd": estimate_cost_usd(uncached_tokens),
        }

    total_in = sum(int((r.get("usage") or {}).get("input_tokens") or 0) for r in ok_rows)
    total_out = sum(int((r.get("usage") or {}).get("output_tokens") or 0) for r in ok_rows)
    uncached_in = sum(
        int((r.get("usage") or {}).get("input_tokens") or 0)
        for r in ok_rows
        if not r.get("cached")
    )
    return {
        "total": total,
        "scored": len(ok_rows),
        "cached": cached_count,
        "skipped": skipped_count,
        "errors": error_count,
        "flagged": flagged_count,
        "total_redacted_chars": total_chars,
        "total_input_tokens": total_in,
        "total_output_tokens": total_out,
        "uncached_input_tokens": uncached_in,
        "estimated_cost_usd": estimate_cost_usd(uncached_in),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Opt-in heuristic AI-drafting triage for SAPL legislative justifications "
            "using TypeSafe System One (jev-1.14.0). Isolated from Lean 4 Achados."
        )
    )
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"TypeSafe model ID (default: {DEFAULT_MODEL})")
    parser.add_argument("--years", default=DEFAULT_YEARS, help=f"Years to screen, e.g. 2023-2026 (default: {DEFAULT_YEARS})")
    parser.add_argument("--limit", type=int, default=None, help="Maximum number of matters to process")
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS, help=f"Concurrent worker threads (default: {DEFAULT_WORKERS})")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD, help=f"Flag threshold on ai_drafted noul (default: {DEFAULT_THRESHOLD})")
    parser.add_argument("--calibrate", action="store_true", help="Run 20-doc date-masked pre-2022 vs recent calibration check")
    parser.add_argument("--dry-run", action="store_true", help="Estimate char/token/USD cost without calling TypeSafe API")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help=f"Output JSON path (default: {DEFAULT_OUT})")
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR, help=f"Disk cache directory (default: {DEFAULT_CACHE_DIR})")
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG_PATH, help=f"Optional SAPL catalog path (default: {DEFAULT_CATALOG_PATH})")
    parser.add_argument("--base-url", default=MCR_CONFIG.base_url, help=f"SAPL base URL (default: {MCR_CONFIG.base_url})")
    parser.add_argument("--max-pdf-bytes", type=int, default=DEFAULT_MAX_PDF_BYTES, help=f"Max PDF size in bytes (default: {DEFAULT_MAX_PDF_BYTES})")
    return parser


_PROTECTED_RESULT_FILES = frozenset({
    "achados.json",
    "achados.csv",
    "faixas_multa.json",
    "resumo.json",
    "quorum.json",
})
_REPO_ROOT = Path(__file__).resolve().parent.parent


def validate_output_path(out_path: Path) -> None:
    """Reject output paths that target protected Lean or main-pipeline artifacts."""
    resolved = out_path.resolve()
    if resolved.name in _PROTECTED_RESULT_FILES and resolved.parent.name == "resultados":
        raise ValueError(f"Refusing to overwrite protected pipeline artifact: {out_path}")
    for root in {_REPO_ROOT.resolve(), Path.cwd().resolve()}:
        for protected_dir in (root / "BrLaw",):
            if resolved == protected_dir or protected_dir in resolved.parents:
                raise ValueError(f"Refusing to write heuristic output inside protected directory: {out_path}")


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        validate_output_path(args.out)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    years = parse_years_spec(args.years)

    api_key = os.environ.get("TYPESAFE_AI_API_KEY")
    if not args.dry_run and not api_key:
        print(
            "Error: TYPESAFE_AI_API_KEY environment variable is required unless --dry-run is set.",
            file=sys.stderr,
        )
        return 2

    common_kwargs: dict[str, Any] = {
        "cache_dir": args.cache_dir,
        "model": args.model,
        "api_key": api_key,
        "threshold": args.threshold,
        "dry_run": args.dry_run,
        "max_pdf_bytes": args.max_pdf_bytes,
    }

    calibration_meta: dict[str, Any] | None = None
    if args.calibrate:
        pre_years = list(range(2018, CALIBRATION_PRE_MAX_YEAR + 1))
        recent_years = [y for y in years if y >= CALIBRATION_RECENT_MIN_YEAR] or [2023, 2024, 2025, 2026]
        pre_items = collect_materias_for_years(
            pre_years,
            base_url=args.base_url,
            cache_dir=args.cache_dir,
            catalog_path=args.catalog,
            limit=CALIBRATION_PER_COHORT,
        )
        recent_items = collect_materias_for_years(
            recent_years,
            base_url=args.base_url,
            cache_dir=args.cache_dir,
            catalog_path=args.catalog,
            limit=CALIBRATION_PER_COHORT,
        )
        pre_results = _score_batch(pre_items, workers=args.workers, **common_kwargs)
        recent_results = _score_batch(recent_items, workers=args.workers, **common_kwargs)
        if args.dry_run:
            cal_summary = summarize_results(pre_results + recent_results, dry_run=True)
            print(json.dumps({"mode": "calibrate_dry_run", "summary": cal_summary}, indent=2))
            return 0
        calibration_meta = compute_calibration_metrics(
            pre_results, recent_results, threshold=args.threshold
        )
        cm = calibration_meta["confusion_matrix"]
        print(
            f"Calibration ({calibration_meta['pre_2022_total']} pre-2022 vs "
            f"{calibration_meta['recent_total']} recent, threshold={args.threshold}):"
        )
        print(
            f"  Pre-2022 (human baseline): FP={cm['pre_2022_flagged_fp']} "
            f"TN={cm['pre_2022_unflagged_tn']} FPR={calibration_meta['false_positive_rate']}"
        )
        print(
            f"  Recent cohort:             flagged={cm['recent_flagged']} "
            f"unflagged={cm['recent_unflagged']} rate={calibration_meta['recent_flag_rate']}"
        )
        if (
            calibration_meta["false_positive_rate"] is not None
            and calibration_meta["false_positive_rate"] > 0.10
        ):
            print("  Warning: pre-2022 false-positive rate exceeds 10%.", file=sys.stderr)

    items = collect_materias_for_years(
        years,
        base_url=args.base_url,
        cache_dir=args.cache_dir,
        catalog_path=args.catalog,
        limit=args.limit,
    )
    results = _score_batch(items, workers=args.workers, **common_kwargs)
    summary = summarize_results(results, dry_run=args.dry_run)

    if args.dry_run:
        print(
            f"Dry-run ({args.model}, years={args.years}): "
            f"{summary['eligible']} eligible ({summary['cached']} cached, {summary['uncached']} uncached), "
            f"{summary['total_redacted_chars']} redacted chars, "
            f"~{summary['estimated_uncached_input_tokens']} uncached input tokens, "
            f"~${summary['estimated_cost_usd']:.6f} USD"
        )
        return 0

    output_payload = {
        "evidencia": EVIDENCIA_HEURISTIC,
        "aviso": (
            "Heuristic unverified triage scores from TypeSafe System One. "
            "Isolated from Lean 4 formal proofs; scores do not prove AI authorship."
        ),
        "model": args.model,
        "prompt_version": PROMPT_VERSION,
        "generated_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "years": years,
        "threshold": args.threshold,
        "calibration": calibration_meta,
        "summary": summary,
        "items": results,
    }
    _atomic_write_json(args.out, output_payload)
    print(
        f"Wrote {args.out}: {summary['scored']}/{summary['total']} scored "
        f"({summary['cached']} cached, {summary['flagged']} flagged >= {args.threshold}, "
        f"~${summary['estimated_cost_usd']:.6f} USD)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
