"""Official SAPL REST API source adapter.

Works for Marechal Candido Rondon and any Brazilian camara municipal running Interlegis SAPL.
"""

from __future__ import annotations

import http.client
import json
import os
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from scripts.urn import build_urn

USER_AGENT = "mcr-law-lean/0.1 (+https://github.com/caarlos0/mcr-law-lean)"
DEFAULT_MAX_PDF_BYTES = 50 * 1024 * 1024  # 50 MB


@dataclass
class SaplConfig:
    base_url: str
    estado: str
    municipio: str
    esfera: str = "M"
    delay_seconds: float = 0.2


MCR_CONFIG = SaplConfig(
    base_url="https://sapl.marechalcandidorondon.pr.leg.br",
    estado="Paraná",
    municipio="Marechal Cândido Rondon",
)


@dataclass
class NormaMeta:
    urn: str
    source_id: int
    tipo_id: int
    tipo_sigla: str
    tipo_descricao: str
    numero: str
    ano: int
    data: str
    data_publicacao: str | None
    ementa: str
    url_norma: str
    url_pdf: str | None
    materia_id: int | None = None


def http_get_json(
    url: str,
    timeout: int = 30,
    *,
    urlopen: Callable[..., Any] = urllib.request.urlopen,
) -> dict[str, Any]:
    req = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"}
    )
    with urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object from {url}")
    return data


_get_json = http_get_json


def normalize_https(url: str | None, base_url: str) -> str | None:
    if not url:
        return None
    if url.startswith("http://") and base_url.startswith("https://"):
        return "https://" + url[len("http://") :]
    if url.startswith("/"):
        return base_url.rstrip("/") + url
    return url


_normalize_https = normalize_https


def fetch_tipos(cfg: SaplConfig) -> dict[int, tuple[str, str]]:
    """Return mapping of tipo_id -> (sigla, descricao)."""
    tipos: dict[int, tuple[str, str]] = {}
    url: str | None = (
        f"{cfg.base_url.rstrip('/')}/api/norma/tiponormajuridica/?format=json&page_size=100"
    )
    while url:
        data = _get_json(url)
        for item in data.get("results", []):
            tipos[int(item["id"])] = (item.get("sigla", ""), item.get("descricao", ""))
        next_url = data.get("pagination", {}).get("links", {}).get("next")
        url = _normalize_https(next_url, cfg.base_url)
        if url:
            time.sleep(cfg.delay_seconds)
    return tipos


def _parse_optional_int_id(raw: object) -> int | None:
    if isinstance(raw, bool) or raw is None:
        return None
    if isinstance(raw, int):
        return raw if raw > 0 else None
    if isinstance(raw, str) and raw.strip().isdigit():
        val = int(raw.strip())
        return val if val > 0 else None
    return None


def iter_normas(
    cfg: SaplConfig,
    tipo_ids: Iterable[int],
    limit: int | None = None,
) -> list[NormaMeta]:
    """Fetch metadata for all norms matching tipo_ids."""
    tipos = fetch_tipos(cfg)
    out: list[NormaMeta] = []
    for tipo_id in tipo_ids:
        sigla, desc = tipos.get(tipo_id, (f"T{tipo_id}", f"Tipo {tipo_id}"))
        params = urllib.parse.urlencode(
            {"format": "json", "tipo": tipo_id, "page_size": 100}
        )
        url: str | None = (
            f"{cfg.base_url.rstrip('/')}/api/norma/normajuridica/?{params}"
        )
        while url:
            data = _get_json(url)
            for item in data.get("results", []):
                numero = str(item.get("numero", "")).strip()
                ano = int(item.get("ano") or 0)
                data_str = str(item.get("data") or "")
                urn = build_urn(
                    esfera=cfg.esfera,
                    tipo_sigla=sigla,
                    data_iso=data_str,
                    numero=numero,
                    estado=cfg.estado,
                    municipio=cfg.municipio,
                )
                link_backend = item.get("link_detail_backend") or f"/norma/{item['id']}"
                out.append(
                    NormaMeta(
                        urn=urn,
                        source_id=int(item["id"]),
                        tipo_id=tipo_id,
                        tipo_sigla=sigla,
                        tipo_descricao=desc,
                        numero=numero,
                        ano=ano,
                        data=data_str,
                        data_publicacao=item.get("data_publicacao"),
                        ementa=(item.get("ementa") or "").strip(),
                        url_norma=_normalize_https(link_backend, cfg.base_url) or "",
                        url_pdf=_normalize_https(
                            item.get("texto_integral"), cfg.base_url
                        ),
                        materia_id=_parse_optional_int_id(item.get("materia")),
                    )
                )
                if limit is not None and len(out) >= limit:
                    return out
            next_url = data.get("pagination", {}).get("links", {}).get("next")
            url = _normalize_https(next_url, cfg.base_url)
            if url:
                time.sleep(cfg.delay_seconds)
    return out


def _is_valid_cached_pdf(dest: Path, max_bytes: int) -> bool:
    if not dest.exists():
        return False
    size = dest.stat().st_size
    if not (0 < size <= max_bytes):
        return False
    with dest.open("rb") as fh:
        return fh.read(5) == b"%PDF-"


def download_pdf_capped(
    url: str,
    dest: Path,
    *,
    max_bytes: int = DEFAULT_MAX_PDF_BYTES,
    timeout: int = 30,
    urlopen: Callable[..., Any] = urllib.request.urlopen,
) -> tuple[bool, str | None]:
    """Download a PDF atomically, enforcing a strict byte cap and ``%PDF-`` magic check."""
    if _is_valid_cached_pdf(dest, max_bytes):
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
    except (
        urllib.error.URLError,
        http.client.HTTPException,
        TimeoutError,
        OSError,
    ) as exc:
        return False, f"download_error:{exc}"

    if content_length is not None and total != content_length:
        return False, f"incomplete_download:{total}/{content_length}"

    data = b"".join(chunks)
    if not data.startswith(b"%PDF-"):
        return False, "invalid_pdf_header"

    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{dest.name}.", suffix=".tmp", dir=str(dest.parent)
    )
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


def download_pdf(
    url: str,
    dest: Path,
    delay_seconds: float = 0.2,
    timeout: int = 30,
    *,
    max_bytes: int = DEFAULT_MAX_PDF_BYTES,
    urlopen: Callable[..., Any] = urllib.request.urlopen,
) -> bool:
    """Download a PDF if not already cached. Returns True if a valid PDF exists after call."""
    if _is_valid_cached_pdf(dest, max_bytes):
        return True
    try:
        ok, _ = download_pdf_capped(
            url, dest, max_bytes=max_bytes, timeout=timeout, urlopen=urlopen
        )
    except OSError:
        return False
    if ok:
        if delay_seconds > 0:
            time.sleep(delay_seconds)
        return True
    return False


def save_catalog(normas: list[NormaMeta], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps([asdict(n) for n in normas], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def load_catalog(path: Path) -> list[NormaMeta]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [NormaMeta(**item) for item in raw]


def fetch_tipos_resultado_votacao(
    cfg: SaplConfig, timeout: int = 30
) -> dict[int, dict[str, str]]:
    """Return mapping of tipo_resultado_votacao id -> {nome, natureza}."""
    tipos: dict[int, dict[str, str]] = {}
    url: str | None = (
        f"{cfg.base_url.rstrip('/')}/api/sessao/tiporesultadovotacao/?format=json&page_size=100"
    )
    while url:
        try:
            data = _get_json(url, timeout=timeout)
        except (urllib.error.URLError, TimeoutError, OSError, ValueError):
            break
        for item in data.get("results", []):
            tid = _parse_optional_int_id(item.get("id"))
            if tid is None:
                continue
            tipos[tid] = {
                "nome": str(item.get("nome") or item.get("__str__") or "").strip(),
                "natureza": str(item.get("natureza") or "").strip(),
            }
        next_url = data.get("pagination", {}).get("links", {}).get("next")
        url = _normalize_https(next_url, cfg.base_url)
        if url:
            time.sleep(cfg.delay_seconds)
    return tipos


def fetch_votacoes_materias(
    cfg: SaplConfig,
    materia_ids: Iterable[int],
    *,
    timeout: int = 30,
    include_tipos_resultado: bool = True,
) -> dict:
    """Opt-in fetch of SAPL `sessao/registrovotacao/` records for explicitly selected matters.

    Paginates each matter query, deduplicates vote records by `id`, and collects per-matter
    fetch errors without raising so callers can treat unavailable records as unknown.
    """
    selected: list[int] = []
    seen_materias: set[int] = set()
    for raw_id in materia_ids:
        mid = _parse_optional_int_id(raw_id)
        if mid is not None and mid not in seen_materias:
            seen_materias.add(mid)
            selected.append(mid)

    tipos_resultado = (
        fetch_tipos_resultado_votacao(cfg, timeout=timeout)
        if (include_tipos_resultado and selected)
        else {}
    )

    records_by_id: dict[int, dict] = {}
    ordered_records: list[dict] = []
    errors: list[dict] = []

    for mid in selected:
        params = urllib.parse.urlencode(
            {"format": "json", "materia": mid, "page_size": 100}
        )
        url: str | None = (
            f"{cfg.base_url.rstrip('/')}/api/sessao/registrovotacao/?{params}"
        )
        seen_urls: set[str] = set()
        while url and url not in seen_urls:
            seen_urls.add(url)
            try:
                data = _get_json(url, timeout=timeout)
            except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
                errors.append({"materia_id": mid, "url": url, "error": str(exc)})
                break
            for item in data.get("results", []):
                if not isinstance(item, dict):
                    continue
                vid = _parse_optional_int_id(item.get("id"))
                if vid is None or vid in records_by_id:
                    continue
                rec = dict(item)
                tid = _parse_optional_int_id(rec.get("tipo_resultado_votacao"))
                if tid is not None and tid in tipos_resultado:
                    rec.setdefault("resultado_nome", tipos_resultado[tid]["nome"])
                    rec.setdefault(
                        "resultado_natureza", tipos_resultado[tid]["natureza"]
                    )
                records_by_id[vid] = rec
                ordered_records.append(rec)
            next_url = data.get("pagination", {}).get("links", {}).get("next")
            url = _normalize_https(next_url, cfg.base_url)
            if url:
                time.sleep(cfg.delay_seconds)

    incomplete_materia_ids = sorted(
        {
            mid
            for err in errors
            if (mid := _parse_optional_int_id(err.get("materia_id"))) is not None
        }
    )

    return {
        "fetched_materia_ids": selected,
        "incomplete_materia_ids": incomplete_materia_ids,
        "records": ordered_records,
        "errors": errors,
    }


def _collect_incomplete_materia_ids(cache_data: dict) -> list[int]:
    ids: set[int] = set()
    for raw_id in cache_data.get("incomplete_materia_ids") or []:
        mid = _parse_optional_int_id(raw_id)
        if mid is not None:
            ids.add(mid)
    for err in cache_data.get("errors") or []:
        if isinstance(err, dict):
            mid = _parse_optional_int_id(err.get("materia_id"))
            if mid is not None:
                ids.add(mid)
    return sorted(ids)


def save_votacoes_cache(cache_data: dict | list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(cache_data, list):
        payload = {
            "fetched_materia_ids": [],
            "incomplete_materia_ids": [],
            "records": cache_data,
            "errors": [],
        }
    else:
        payload = {
            "fetched_materia_ids": list(cache_data.get("fetched_materia_ids") or []),
            "incomplete_materia_ids": _collect_incomplete_materia_ids(cache_data),
            "records": list(cache_data.get("records") or []),
            "errors": list(cache_data.get("errors") or []),
        }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def load_votacoes_cache_data(path: Path) -> dict:
    """Load cached SAPL vote bundle offline, preserving incomplete matter IDs and errors."""
    empty = {
        "fetched_materia_ids": [],
        "incomplete_materia_ids": [],
        "records": [],
        "errors": [],
    }
    if not path.exists():
        return empty
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return {
            **empty,
            "records": [r for r in raw if isinstance(r, dict)],
        }
    if isinstance(raw, dict):
        return {
            "fetched_materia_ids": [
                mid
                for raw_id in (raw.get("fetched_materia_ids") or [])
                if (mid := _parse_optional_int_id(raw_id)) is not None
            ],
            "incomplete_materia_ids": _collect_incomplete_materia_ids(raw),
            "records": [r for r in (raw.get("records") or []) if isinstance(r, dict)],
            "errors": [e for e in (raw.get("errors") or []) if isinstance(e, dict)],
        }
    return empty


def load_votacoes_cache(path: Path) -> list[dict]:
    """Load cached SAPL vote records offline. Returns [] if cache file is missing."""
    return load_votacoes_cache_data(path)["records"]
