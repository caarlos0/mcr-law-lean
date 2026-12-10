"""Official SAPL REST API source adapter.

Works for Marechal Candido Rondon and any Brazilian camara municipal running Interlegis SAPL.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

from scripts.urn import build_urn

USER_AGENT = "mcr-law-lean/0.1 (+https://github.com/caarlos0/mcr-law-lean)"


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


def _get_json(url: str, timeout: int = 30) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _normalize_https(url: str | None, base_url: str) -> str | None:
    if not url:
        return None
    if url.startswith("http://") and base_url.startswith("https://"):
        return "https://" + url[len("http://") :]
    if url.startswith("/"):
        return base_url.rstrip("/") + url
    return url


def fetch_tipos(cfg: SaplConfig) -> dict[int, tuple[str, str]]:
    """Return mapping of tipo_id -> (sigla, descricao)."""
    tipos: dict[int, tuple[str, str]] = {}
    url: str | None = f"{cfg.base_url.rstrip('/')}/api/norma/tiponormajuridica/?format=json&page_size=100"
    while url:
        data = _get_json(url)
        for item in data.get("results", []):
            tipos[int(item["id"])] = (item.get("sigla", ""), item.get("descricao", ""))
        next_url = data.get("pagination", {}).get("links", {}).get("next")
        url = _normalize_https(next_url, cfg.base_url)
        if url:
            time.sleep(cfg.delay_seconds)
    return tipos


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
        params = urllib.parse.urlencode({"format": "json", "tipo": tipo_id, "page_size": 100})
        url: str | None = f"{cfg.base_url.rstrip('/')}/api/norma/normajuridica/?{params}"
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
                        url_pdf=_normalize_https(item.get("texto_integral"), cfg.base_url),
                    )
                )
                if limit is not None and len(out) >= limit:
                    return out
            next_url = data.get("pagination", {}).get("links", {}).get("next")
            url = _normalize_https(next_url, cfg.base_url)
            if url:
                time.sleep(cfg.delay_seconds)
    return out


def download_pdf(url: str, dest: Path, delay_seconds: float = 0.2, timeout: int = 30) -> bool:
    """Download a PDF if not already cached. Returns True if file exists after call."""
    if dest.exists() and dest.stat().st_size > 0:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        time.sleep(delay_seconds)
        return True
    except (urllib.error.URLError, TimeoutError, OSError):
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
