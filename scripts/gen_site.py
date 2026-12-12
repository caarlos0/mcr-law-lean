"""Generate the static data dashboard bundle (docs/index.html + assets/) from resultados/."""

from __future__ import annotations

import argparse
from datetime import date

try:
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX
    fcntl = None  # type: ignore[assignment]
import hashlib
import json
import math
import os
import re
import sqlite3
import time
from html import escape as html_escape
from pathlib import Path
from string import Template

from scripts.categorize import TOPIC_LABELS, categorize_law
from scripts.extract_text import is_placeholder_text
from scripts.legislaturas import (
    DATE_OVERRIDES,
    OFFICIAL_LEGISLATURAS,
    backfill_legislature_mayors,
    compute_legislature_aggregates,
    resolve_norm_date,
    resolve_origin_law_ids,
)
from scripts.text_quality import (
    QUALITY_REASON_META,
    compact_quality,
    score_text_quality,
)
from scripts.text_utils import normalize_ascii

EVIDENCE_META = {
    "source_extracted": (
        "Dado extraído",
        "O pipeline extraiu texto ou metadados. Nenhuma regra foi checada para este dado.",
    ),
    "structurally_checked": (
        "",
        "O analisador aplicou uma regra aos valores extraídos. Este resultado não confirma a extração nem registra uma checagem do kernel.",
    ),
    "kernel_verified": (
        "Proposição codificada verificada pelo Lean",
        "O kernel do Lean aceitou a proposição sobre os valores codificados. Isso não confirma que esses valores correspondam ao texto ou aos metadados da fonte.",
    ),
}

EVIDENCE_UNKNOWN = (
    "Evidência não registrada",
    "Este artefato não registra um estado de evidência reconhecido. Não presuma verificação pelo kernel nem fidelidade à fonte.",
)

SEVERITY_META = {
    "high": "Crítico",
    "med": "Médio",
    "low": "Baixo",
}

CATEGORY_META = {
    "comando_alterador_divergente": (
        "Comando alterador divergente",
        "high",
        "Divergência entre o dispositivo declarado no comando alterador e o dispositivo transcrito (LC 95/1998, art. 12, III; CF/88, art. 5º, caput e XXXVI).",
        34,
    ),
    "anterioridade_e_irretroatividade_tributaria": (
        "Violação da anterioridade tributária anual, nonagesimal ou irretroatividade",
        "high",
        "Lei municipal institui ou majora tributo com efeitos retroativos, vigência imediata ou vacatio inferior a 90 dias, violando CF/88 art. 150, III, 'a', 'b' e 'c' (observada a exceção do § 1º para base de cálculo do IPTU) e CTN art. 104.",
        36,
    ),
    "hierarquia_normativa": (
        "Hierarquia normativa",
        "high",
        "Lei de hierarquia menor tenta alterar ou revogar norma superior (como Lei Ordinária alterando Lei Complementar).",
        19,
    ),
    "colisao_normativa_simultanea": (
        "Colisão normativa simultânea",
        "high",
        "Duas normas que entram em vigor na mesma data alteram o mesmo dispositivo sem revogação expressa entre si (LINDB art. 2º, § 1º), ou o mesmo ato simultaneamente altera e revoga o mesmo dispositivo (LC 95/1998 arts. 9º e 12).",
        29,
    ),
    "vinculacao_salario_minimo": (
        "Vinculação ao salário mínimo",
        "high",
        "Vinculação de remuneração, bolsa, auxílio, subsídio ou taxa ao salário mínimo (vedada pela CF/88, art. 7º, IV, e Súmula Vinculante nº 4/STF; excluídas multas administrativas, STF Tema 1.244).",
        30,
    ),
    "delegacao_decreto_reserva_legal": (
        "Delegação a Decreto em matéria sob reserva legal estrita (multas e tributos)",
        "high",
        "Lei delega a Decreto a fixação de multas sem faixa legal, reduções tributárias ou atualização da Tabela de Valores do IPTU sem índice oficial (CF/88 art. 5º, II e art. 150, I e § 6º; CTN art. 97, II, V e VI; Súmula 160/STJ).",
        32,
    ),
    "quorum_insuficiente": (
        "Quórum insuficiente",
        "high",
        "Votação registrada como aprovada no SAPL com votos favoráveis abaixo do quórum exigido pela regra selecionada.",
        20,
    ),
    "credito_adicional_soma_incorreta": (
        "Soma orçamentária",
        "high",
        "Total declarado de crédito adicional não bate com a soma das dotações listadas na lei.",
        21,
    ),
    "credito_adicional_sem_fonte_ou_ilimitado": (
        "Crédito adicional sem limite de valor, sem fonte legal ou com cobertura insuficiente",
        "high",
        "Autoriza crédito adicional suplementar ou especial sem teto monetário (CF/88, art. 167, VII), sem fonte legal do art. 43 da Lei 4.320/1964 ou delegando a escolha a Decreto (CF/88, art. 167, V), ou com cobertura inferior ao crédito autorizado.",
        31,
    ),
    "numeral_extenso_divergente": (
        "Numeral por extenso",
        "high",
        "Valor numérico (valor monetário ou percentual) diverge do valor escrito por extenso entre parênteses.",
        8,
    ),
    "remissao_artigo_inexistente": (
        "Artigo inexistente",
        "high",
        "Norma cita um número de artigo que não aparece no texto extraído da norma referenciada.",
        22,
    ),
    "remissao_artigo_revogado": (
        "Artigo revogado",
        "high",
        "Lei em vigor cita um artigo que já foi revogado.",
        23,
    ),
    "data_impossivel": (
        "Data impossível",
        "high",
        "Texto registra uma data que não existe no calendário (como 31 de novembro).",
        17,
    ),
    "publicacao_anterior_sancao": (
        "Publicação < sanção",
        "high",
        "Catálogo oficial registra data de publicação anterior à data de assinatura (sanção).",
        13,
    ),
    "vigencia_anterior_sancao": (
        "Vigência < sanção",
        "high",
        "Cláusula de vigência com data fixa anterior à sanção/publicação sem retroatividade expressa (LINDB art. 1º; LC 95/1998 art. 8º; CF/88 art. 5º, XXXVI).",
        28,
    ),
    "multa_faixa_invertida": (
        "Multa com faixa invertida",
        "high",
        "Valor mínimo da multa é maior que o valor máximo na mesma cláusula (erro aritmético de redação).",
        24,
    ),
    "anexo_normativo_ausente": (
        "Anexo normativo ausente",
        "high",
        "Anexo ou tabela essencial referenciado no texto mas ausente do ato publicado (CF/88 art. 37, LINDB art. 1º, LC 95/1998 art. 3º). Distingue-se omissão de publicação oficial de eventual arquivamento separado no portal SAPL.",
        33,
    ),
    "multa_faixas_incompativeis": (
        "Faixas de multa incompatíveis",
        "med",
        "Duas cláusulas vigentes para a mesma infração, unidade e sujeito fixam faixas de multa sem sobreposição.",
        25,
    ),
    "paragrafo_unico_com_numerado": (
        "Parágrafo único + §",
        "med",
        "Mesmo artigo declara 'Parágrafo único' junto com parágrafos numerados (viola a LC 95/1998, art. 10).",
        9,
    ),
    "revogacao_duplicada": (
        "Revogação duplicada",
        "med",
        "Revoga uma lei que outra norma anterior já havia revogado.",
        18,
    ),
    "remissao_futura": (
        "Remissão futura",
        "med",
        "Lei cita outra norma cuja data de sanção no catálogo é posterior à sua própria data de sanção.",
        16,
    ),
    "remissao_norma_revogada": (
        "Norma revogada",
        "med",
        "Lei em vigor cita outra lei que já perdeu validade, gerando dúvida sobre qual regra vale.",
        5,
    ),
    "remissao_dispositivo_duplicado": (
        "Remissão a dispositivo duplicado",
        "med",
        "A norma cita um dispositivo cuja designação aparece mais de uma vez na mesma lei ou dentro do mesmo dispositivo pai, sem indicar a ocorrência pretendida.",
        37,
    ),
    "prazo_vencido_na_publicacao": (
        "Prazo vencido",
        "med",
        "Texto fixa prazo anterior à data de publicação registrada no catálogo (ou à data de sanção quando a publicação não consta).",
        26,
    ),
    "clausula_revogacao_generica": (
        "Revogação genérica",
        "low",
        "Usa 'revogam-se as disposições em contrário' sem indicar qual lei acabou (proibido pela LC 107/2001).",
        2,
    ),
    "numeracao_duplicada": (
        "Numeração duplicada",
        "low",
        "Repete o mesmo número de artigo mais de uma vez dentro da mesma lei.",
        12,
    ),
    "formatacao_artigo_lc95": (
        "Formatação de artigo (LC 95)",
        "low",
        "Formatação de artigo diverge da LC 95/1998, art. 10, I (abreviatura 'Art.', ordinal até 9º e cardinal a partir de 10).",
        1,
    ),
    "salto_numeracao_artigo": (
        "Salto de artigo",
        "low",
        "Pula número de artigo na sequência da lei (anomalia redacional da LC 95/1998).",
        6,
    ),
    "paragrafo_unico_numerado": (
        "§ 1º isolado",
        "low",
        "Artigo possui apenas § 1º sem outros parágrafos numerados, embora a LC 95/1998 (art. 10, II) preveja 'Parágrafo único'.",
        7,
    ),
    "paragrafo_duplicado": (
        "Parágrafo duplicado",
        "low",
        "Repete o mesmo número de parágrafo dentro do mesmo artigo.",
        15,
    ),
    "salto_numeracao_paragrafo": (
        "Salto de parágrafo",
        "low",
        "Pula número de parágrafo na sequência do mesmo artigo.",
        14,
    ),
    "inciso_duplicado": (
        "Inciso duplicado",
        "low",
        "Repete o mesmo algarismo romano de inciso dentro do mesmo dispositivo.",
        4,
    ),
    "salto_numeracao_inciso": (
        "Salto de inciso",
        "low",
        "Pula algarismo romano de inciso na sequência do mesmo dispositivo.",
        3,
    ),
    "alinea_duplicada": (
        "Alínea duplicada",
        "low",
        "Repete a mesma letra de alínea dentro do mesmo inciso.",
        10,
    ),
    "salto_numeracao_alinea": (
        "Salto de alínea",
        "low",
        "Pula letra de alínea na sequência do mesmo inciso.",
        11,
    ),
    "palavra_repetida": (
        "Palavra repetida",
        "low",
        "Texto extraído apresenta a mesma palavra repetida em sequência (pode refletir digitação no original ou artefato de extração/OCR).",
        27,
    ),
    "despesa_pessoal_periodo_eleitoral_lrf": (
        "Despesa de pessoal em período eleitoral (LRF)",
        "high",
        "Lei sancionada nos últimos 180 dias do mandato ou com eficácia financeira após o término do mandato que eleva subsídios de agentes políticos em afronta ao art. 21, II, III e IV da LRF (LC 101/2000 e LC 173/2020).",
        35,
    ),
}

RE_NORMA_LABEL = re.compile(r"^([A-Z]+)\s+.+?/(\d{4})$")
RE_TOKEN = re.compile(r"[a-z0-9]{3,}")
SEARCH_SHARDS = 64
STOPWORDS = frozenset(
    {
        "que",
        "para",
        "com",
        "dos",
        "das",
        "nos",
        "nas",
        "por",
        "uma",
        "uns",
        "umas",
        "pelo",
        "pela",
        "pelos",
        "pelas",
        "como",
        "mais",
        "mas",
        "nao",
        "seu",
        "sua",
        "seus",
        "suas",
        "esta",
        "este",
        "isto",
        "isso",
        "aquele",
        "aquela",
        "entre",
        "sobre",
        "ate",
        "sem",
        "sob",
        "aos",
        "foi",
        "sao",
        "ser",
        "tem",
        "ter",
        "num",
        "numa",
    }
)


def _tokenize(text: str) -> set[str]:
    norm = normalize_ascii(text)
    return {t for t in RE_TOKEN.findall(norm) if t not in STOPWORDS and len(t) <= 32}


def _fnv1a32(token: str) -> int:
    h = 2166136261
    for b in token.encode("ascii", "ignore"):
        h ^= b
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def _resolve_norm_link_ids(
    records: list[dict],
    catalog: list[dict],
    base_ids: list[int | None] | None = None,
) -> list[int | None]:
    """Resolve norm link IDs via URN lookup with exact unique url_norma fallback when URN is not ambiguous."""
    resolved = (
        list(base_ids)
        if base_ids is not None
        else resolve_origin_law_ids(records, catalog)
    )
    if not catalog:
        return resolved

    urn_counts: dict[str, int] = {}
    by_url: dict[str, list[int]] = {}
    for entry in catalog:
        raw_sid = entry.get("source_id")
        if raw_sid is None or isinstance(raw_sid, bool):
            continue
        sid = int(raw_sid)
        urn = str(entry.get("urn") or "").strip()
        if urn:
            urn_counts[urn] = urn_counts.get(urn, 0) + 1
        url_norma = str(entry.get("url_norma") or "").strip()
        if url_norma:
            by_url.setdefault(url_norma, []).append(sid)

    for idx, item in enumerate(records):
        if resolved[idx] is not None:
            continue
        urn = str(item.get("urn_origem") or "").strip()
        if urn and urn_counts.get(urn, 0) > 1:
            continue
        url = str(item.get("url_origem") or "").strip()
        if not url:
            continue
        url_matches = by_url.get(url) or []
        if len(url_matches) == 1:
            resolved[idx] = url_matches[0]
    return resolved


CACHE_FILENAME = ".gen_site_cache.sqlite3"
CACHE_SCHEMA_VERSION = 1
_RACY_CLEAN_NS = 1_000_000_000
_CACHE_CONNECT_TIMEOUT = 5.0
_SEARCH_MANIFEST_REL_PATH = "search/.manifest"
_CACHE_CODE_FILES = (
    Path(__file__).resolve(),
    Path(__file__).resolve().parent / "text_quality.py",
    Path(__file__).resolve().parent / "categorize.py",
    Path(__file__).resolve().parent / "extract_text.py",
)

_CACHE_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS laws (
    sid INTEGER PRIMARY KEY,
    ano INTEGER NOT NULL,
    txt_exists INTEGER NOT NULL,
    mtime_ns INTEGER NOT NULL,
    size INTEGER NOT NULL,
    ctime_ns INTEGER NOT NULL,
    ino INTEGER NOT NULL,
    txt_sha256 TEXT NOT NULL,
    meta_sig TEXT NOT NULL,
    usable INTEGER NOT NULL,
    topic TEXT NOT NULL,
    quality_json TEXT NOT NULL,
    tokens_blob BLOB NOT NULL
);
CREATE TABLE IF NOT EXISTS outputs (
    docs_dir TEXT NOT NULL,
    rel_path TEXT NOT NULL,
    input_sig TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    file_size INTEGER NOT NULL,
    file_mtime_ns INTEGER NOT NULL,
    PRIMARY KEY (docs_dir, rel_path)
);
"""


def _compute_cache_code_sig() -> str:
    h = hashlib.sha256()
    h.update(f"schema={CACHE_SCHEMA_VERSION}\0".encode())
    for path in _CACHE_CODE_FILES:
        h.update(path.name.encode("utf-8"))
        h.update(b"\0")
        h.update(path.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def _is_sqlite_corrupt_error(exc: sqlite3.DatabaseError) -> bool:
    code = getattr(exc, "sqlite_errorcode", None)
    if isinstance(code, int):
        return (code & 0xFF) in (11, 26)
    msg = str(exc).lower()
    return (
        "file is not a database" in msg
        or "database disk image is malformed" in msg
        or "malformed" in msg
        or "corrupt" in msg
    )


def _unlink_cache_files(cache_path: Path) -> None:
    for suffix in ("", "-wal", "-shm", "-journal"):
        p = Path(f"{cache_path}{suffix}")
        try:
            p.unlink()
        except OSError:
            pass


def _try_unlink_corrupt_cache(cache_path: Path) -> bool:
    if not cache_path.exists():
        return True
    if fcntl is None:
        _unlink_cache_files(cache_path)
        return True
    try:
        with cache_path.open("r+b") as fh:
            fcntl.lockf(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            _unlink_cache_files(cache_path)
            return True
    except (BlockingIOError, OSError):
        return False


def _open_site_cache(cache_path: Path, code_sig: str) -> sqlite3.Connection | None:
    for attempt in range(2):
        conn: sqlite3.Connection | None = None
        try:
            conn = sqlite3.connect(cache_path, timeout=_CACHE_CONNECT_TIMEOUT)
            conn.execute("PRAGMA synchronous = NORMAL")
            conn.executescript(_CACHE_SCHEMA_SQL)
            row = conn.execute(
                "SELECT value FROM meta WHERE key = 'code_sig'"
            ).fetchone()
            if row is None or row[0] != code_sig:
                conn.execute("DELETE FROM laws")
                conn.execute("DELETE FROM outputs")
                conn.execute(
                    "INSERT OR REPLACE INTO meta(key, value) VALUES ('code_sig', ?)",
                    (code_sig,),
                )
                conn.commit()
            return conn
        except sqlite3.DatabaseError as exc:
            if conn is not None:
                try:
                    conn.close()
                except sqlite3.Error:
                    pass
            if (
                attempt == 0
                and _is_sqlite_corrupt_error(exc)
                and _try_unlink_corrupt_cache(cache_path)
            ):
                continue
            return None
    return None


def _is_output_valid_on_disk(
    path: Path, expected_size: int, expected_mtime_ns: int
) -> bool:
    try:
        st = path.stat()
    except OSError:
        return False
    return st.st_size == expected_size and st.st_mtime_ns == expected_mtime_ns


def _scan_txt_stats(txt_dir: Path) -> dict[int, tuple[int, int, int, int, Path]]:
    stats: dict[int, tuple[int, int, int, int, Path]] = {}
    if not txt_dir.is_dir():
        return stats
    with os.scandir(txt_dir) as it:
        for entry in it:
            name = entry.name
            if not name.endswith(".txt"):
                continue
            sid_str = name[:-4]
            if not sid_str.isdigit():
                continue
            try:
                if not entry.is_file():
                    continue
                st = entry.stat()
            except OSError:
                continue
            stats[int(sid_str)] = (
                st.st_mtime_ns,
                st.st_size,
                st.st_ctime_ns,
                st.st_ino,
                Path(entry.path),
            )
    return stats


def _write_versioned_bytes(path: Path, data: bytes) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()[:8]


def _build_search_shards(postings: dict[str, list[int]]) -> list[dict[str, list[int]]]:
    shards: list[dict[str, list[int]]] = [{} for _ in range(SEARCH_SHARDS)]
    for tok, sids in postings.items():
        shards[_fnv1a32(tok) & (SEARCH_SHARDS - 1)][tok] = sorted(set(sids))
    return shards


def _cleanup_orphan_txt_years(
    out_txt_dir: Path,
    active_year_names: set[str],
) -> list[str]:
    removed_rel_paths: list[str] = []
    if not out_txt_dir.is_dir():
        return removed_rel_paths
    for existing in out_txt_dir.glob("*.json"):
        if existing.stem not in active_year_names:
            try:
                existing.unlink()
            except OSError:
                continue
            removed_rel_paths.append(f"txt/{existing.name}")
    return removed_rel_paths


def _finite_float(val: object) -> float | None:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        return None
    try:
        f = float(val)
    except OverflowError:
        return None
    return f if math.isfinite(f) else None


def _load_ai_drafting(resultados_dir: Path) -> tuple[dict[int, dict], dict | None]:
    """Optionally load heuristic AI-drafting scores from resultados/ai_drafting.json.

    Returns ``(by_sid, meta)``. Missing or malformed files fall back cleanly to
    ``({}, None)``. Never touches Lean 4 formal findings.
    """
    path = resultados_dir / "ai_drafting.json"
    if not path.is_file():
        return {}, None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}, None
    if not isinstance(raw, dict):
        return {}, None
    items = raw.get("items")
    if not isinstance(items, list):
        return {}, None

    model = str(raw.get("model") or "jev-1.14.0").strip() or "jev-1.14.0"
    threshold_val = _finite_float(raw.get("threshold"))
    threshold = (
        threshold_val
        if threshold_val is not None and 0.0 <= threshold_val <= 1.0
        else 0.5
    )

    by_sid: dict[int, dict] = {}
    for item in items:
        if not isinstance(item, dict) or item.get("status") != "ok":
            continue
        sid = item.get("norma_source_id")
        if isinstance(sid, bool) or not isinstance(sid, int) or sid <= 0:
            continue
        scores = item.get("scores")
        if not isinstance(scores, dict):
            continue
        ai_drafted = _finite_float(scores.get("ai_drafted"))
        if ai_drafted is None or not (0.0 <= ai_drafted <= 1.0):
            continue

        compact: dict[str, object] = {
            "s": round(ai_drafted * 100),
        }
        ai_likelihood = _finite_float(scores.get("ai_likelihood"))
        if ai_likelihood is not None and 0.0 <= ai_likelihood <= 4.0:
            compact["l"] = round(ai_likelihood, 2)
        for src_key, dst_key in (
            ("llm_prose_style", "p"),
            ("federal_or_model_template", "t"),
            ("ocr_artifacts", "o"),
        ):
            v = _finite_float(scores.get(src_key))
            if v is not None and 0.0 <= v <= 1.0:
                compact[dst_key] = round(v * 100)

        pdf_url = str(item.get("source_pdf_url") or "").strip()
        if pdf_url.startswith(("https://", "http://")):
            compact["u"] = pdf_url
        mat_url = str(item.get("source_materia_url") or "").strip()
        if mat_url.startswith(("https://", "http://")):
            compact["m"] = mat_url
        section_kind = str(item.get("section_kind") or "").strip()
        if section_kind:
            compact["k"] = section_kind
        if item.get("truncated") is True:
            compact["tr"] = 1

        by_sid[sid] = compact

    if not by_sid:
        return {}, None
    return by_sid, {"model": model, "threshold": threshold}


def generate_catalog_assets(
    data_dir: Path,
    achados: list[dict],
    resumo: dict,
    docs_dir: Path,
    topics_out: dict[str, str] | None = None,
    origin_ids_out: list[int | None] | None = None,
    catalog_out: list[dict] | None = None,
    usable_text_ids_out: set[int] | None = None,
    quality_by_sid_out: dict[int, dict] | None = None,
    asset_urls_out: dict | None = None,
    use_cache: bool = True,
    ai_drafting_by_sid: dict[int, dict] | None = None,
) -> int:
    """Write docs/laws.json, docs/txt/<year>.json, and 64 inverted-index shards."""
    catalog_path = data_dir / "catalog.json"
    if not catalog_path.exists():
        if origin_ids_out is not None:
            origin_ids_out[:] = [None] * len(achados)
        if catalog_out is not None:
            catalog_out.clear()
        if usable_text_ids_out is not None:
            usable_text_ids_out.clear()
        if quality_by_sid_out is not None:
            quality_by_sid_out.clear()
        if asset_urls_out is not None:
            asset_urls_out.clear()
            asset_urls_out.update({"laws": "", "search": {}, "txt": {}})
        return 0

    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    if catalog_out is not None:
        catalog_out[:] = catalog
    if usable_text_ids_out is not None:
        usable_text_ids_out.clear()
    if quality_by_sid_out is not None:
        quality_by_sid_out.clear()
    txt_dir = data_dir / "txt"
    revogadas = resumo.get("revogadas") or {}

    resolved_origin_ids = resolve_origin_law_ids(achados, catalog)
    if origin_ids_out is not None:
        origin_ids_out[:] = resolved_origin_ids

    findings_by_sid: dict[int, int] = {}
    for sid in resolved_origin_ids:
        if sid is not None:
            findings_by_sid[sid] = findings_by_sid.get(sid, 0) + 1

    cache_path = data_dir / CACHE_FILENAME
    conn: sqlite3.Connection | None = None
    if use_cache:
        conn = _open_site_cache(cache_path, _compute_cache_code_sig())

    try:
        cached_laws: dict[int, tuple] = {}
        cached_outputs: dict[str, tuple[str, str, int, int]] = {}
        docs_key = str(docs_dir.resolve())
        if conn is not None:
            try:
                for row in conn.execute(
                    "SELECT sid, ano, txt_exists, mtime_ns, size, ctime_ns, ino, "
                    "txt_sha256, meta_sig, usable, topic, quality_json FROM laws"
                ):
                    cached_laws[int(row[0])] = row
                for row in conn.execute(
                    "SELECT rel_path, input_sig, content_hash, file_size, file_mtime_ns "
                    "FROM outputs WHERE docs_dir = ?",
                    (docs_key,),
                ):
                    cached_outputs[row[0]] = (row[1], row[2], int(row[3]), int(row[4]))
            except sqlite3.DatabaseError as exc:
                conn.close()
                conn = None
                if _is_sqlite_corrupt_error(exc) and _try_unlink_corrupt_cache(
                    cache_path
                ):
                    conn = _open_site_cache(cache_path, _compute_cache_code_sig())
                cached_laws.clear()
                cached_outputs.clear()

        txt_stats = _scan_txt_stats(txt_dir) if conn is not None else {}
        now_ns = time.time_ns()

        laws: list[dict] = []
        usable_sids_by_year: dict[int, list[int]] = {}
        raw_by_sid: dict[int, str] = {}
        txt_sha_by_sid: dict[int, str] = {}
        meta_sig_by_sid: dict[int, str] = {}
        recomputed_tokens: dict[int, set[str]] = {}
        dirty_token_sids: set[int] = set()
        dirty_years: set[int] = set()
        current_sids: set[int] = set()

        law_upserts: list[tuple] = []
        law_stat_updates: list[tuple] = []
        law_ano_updates: list[tuple] = []

        for entry in catalog:
            sid = int(entry["source_id"])
            current_sids.add(sid)
            ano = int(entry.get("ano") or 0)
            sigla = entry.get("tipo_sigla") or ""
            numero = str(entry.get("numero") or "")
            ementa = (entry.get("ementa") or "").strip()
            label = f"{sigla} {numero}/{ano}"

            if conn is None:
                txt_path = txt_dir / f"{sid}.txt"
                raw: str | None = None
                text = ""
                usable = 0
                if txt_path.exists():
                    raw = txt_path.read_text(encoding="utf-8", errors="replace")
                    trimmed = raw.strip()
                    if trimmed and not is_placeholder_text(trimmed):
                        text = trimmed
                        usable = 1
                        raw_by_sid[sid] = raw

                quality = compact_quality(score_text_quality(raw))
                tokens = _tokenize(f"{numero} {ementa}")
                if text:
                    tokens.update(_tokenize(text))
                recomputed_tokens[sid] = tokens
                topic = categorize_law(ementa, text)
            else:
                meta_sig = hashlib.sha256(f"{numero}\0{ementa}".encode()).hexdigest()
                meta_sig_by_sid[sid] = meta_sig
                cached = cached_laws.get(sid)
                stat_info = txt_stats.get(sid)
                raw = None

                if stat_info is None:
                    txt_exists = 0
                    mtime_ns = size = ctime_ns = ino = 0
                    txt_sha256 = ""
                    txt_changed = cached is None or cached[2] != 0
                else:
                    mtime_ns, size, ctime_ns, ino, txt_path = stat_info
                    txt_exists = 1
                    stat_matches = (
                        cached is not None
                        and cached[2] == 1
                        and cached[3] == mtime_ns
                        and cached[4] == size
                        and cached[5] == ctime_ns
                        and cached[6] == ino
                    )
                    racy = abs(now_ns - mtime_ns) < _RACY_CLEAN_NS
                    if stat_matches and not racy:
                        txt_changed = False
                        txt_sha256 = cached[7]
                    else:
                        raw_bytes = txt_path.read_bytes()
                        txt_sha256 = hashlib.sha256(raw_bytes).hexdigest()
                        if (
                            cached is not None
                            and cached[2] == 1
                            and cached[7] == txt_sha256
                        ):
                            txt_changed = False
                            if not stat_matches:
                                law_stat_updates.append(
                                    (mtime_ns, size, ctime_ns, ino, sid)
                                )
                        else:
                            txt_changed = True
                            raw = (
                                raw_bytes.decode("utf-8", errors="replace")
                                .replace("\r\n", "\n")
                                .replace("\r", "\n")
                            )

                txt_sha_by_sid[sid] = txt_sha256
                meta_changed = cached is None or cached[8] != meta_sig
                ano_changed = cached is not None and cached[1] != ano

                if cached is None or txt_changed or meta_changed:
                    if txt_exists == 1 and raw is None:
                        raw = stat_info[4].read_text(encoding="utf-8", errors="replace")
                    text = ""
                    usable = 0
                    if raw is not None:
                        trimmed = raw.strip()
                        if trimmed and not is_placeholder_text(trimmed):
                            text = trimmed
                            usable = 1
                            raw_by_sid[sid] = raw

                    quality = compact_quality(score_text_quality(raw))
                    quality_json = json.dumps(
                        quality, ensure_ascii=False, separators=(",", ":")
                    )
                    tokens = _tokenize(f"{numero} {ementa}")
                    if text:
                        tokens.update(_tokenize(text))
                    recomputed_tokens[sid] = tokens
                    tokens_blob = "\n".join(sorted(tokens)).encode("ascii")
                    topic = categorize_law(ementa, text)

                    dirty_token_sids.add(sid)
                    if cached is None:
                        if usable:
                            dirty_years.add(ano)
                    else:
                        old_ano = cached[1]
                        old_usable = cached[9]
                        if txt_changed and (old_usable or usable):
                            dirty_years.add(ano)
                        if ano_changed and (old_usable or usable):
                            dirty_years.add(old_ano)
                            dirty_years.add(ano)

                    law_upserts.append(
                        (
                            sid,
                            ano,
                            txt_exists,
                            mtime_ns,
                            size,
                            ctime_ns,
                            ino,
                            txt_sha256,
                            meta_sig,
                            usable,
                            topic,
                            quality_json,
                            tokens_blob,
                        )
                    )
                else:
                    usable = cached[9]
                    topic = cached[10]
                    quality = json.loads(cached[11])
                    if ano_changed:
                        if usable:
                            dirty_years.add(cached[1])
                            dirty_years.add(ano)
                        law_ano_updates.append((ano, sid))

            if usable:
                usable_sids_by_year.setdefault(ano, []).append(sid)
                if usable_text_ids_out is not None:
                    usable_text_ids_out.add(sid)
            if quality_by_sid_out is not None:
                quality_by_sid_out[sid] = quality
            if topics_out is not None:
                topics_out[label] = topic

            law_row = {
                "id": sid,
                "t": sigla,
                "n": numero,
                "y": ano,
                "d": entry.get("data") or "",
                "e": ementa,
                "u": entry.get("url_norma") or "",
                "p": entry.get("url_pdf") or "",
                "r": revogadas.get(str(sid), ""),
                "f": findings_by_sid.get(sid, 0),
                "x": usable,
                "c": topic,
                "q": quality,
            }
            if ai_drafting_by_sid:
                ai_entry = ai_drafting_by_sid.get(sid)
                if ai_entry is not None:
                    law_row["ai"] = ai_entry
            laws.append(law_row)

        removed_sids: list[int] = []
        if conn is not None:
            for cached_sid, cached_row in cached_laws.items():
                if cached_sid not in current_sids:
                    removed_sids.append(cached_sid)
                    dirty_token_sids.add(cached_sid)
                    if cached_row[9]:
                        dirty_years.add(cached_row[1])

        def _sort_key(row: dict) -> tuple:
            num_digits = re.sub(r"\D", "", row["n"])
            num_val = int(num_digits) if num_digits else 0
            return (row["y"], row["d"], num_val, row["id"])

        laws.sort(key=_sort_key, reverse=True)

        docs_dir.mkdir(parents=True, exist_ok=True)
        output_upserts: list[tuple] = []
        output_deletes: list[str] = []

        laws_bytes = json.dumps(laws, ensure_ascii=False, separators=(",", ":")).encode(
            "utf-8"
        )
        laws_sha = hashlib.sha256(laws_bytes).hexdigest()
        laws_path = docs_dir / "laws.json"
        cached_laws_out = cached_outputs.get("laws.json")
        if (
            conn is not None
            and cached_laws_out is not None
            and cached_laws_out[0] == laws_sha
            and _is_output_valid_on_disk(
                laws_path, cached_laws_out[2], cached_laws_out[3]
            )
        ):
            laws_hash = cached_laws_out[1]
        else:
            laws_hash = _write_versioned_bytes(laws_path, laws_bytes)
            if conn is not None:
                st = laws_path.stat()
                output_upserts.append(
                    (
                        docs_key,
                        "laws.json",
                        laws_sha,
                        laws_hash,
                        st.st_size,
                        st.st_mtime_ns,
                    )
                )

        out_txt_dir = docs_dir / "txt"
        out_txt_dir.mkdir(parents=True, exist_ok=True)
        active_years = sorted(usable_sids_by_year)
        output_deletes.extend(
            _cleanup_orphan_txt_years(out_txt_dir, {str(y) for y in active_years})
        )
        txt_urls: dict[str, str] = {}
        for year in active_years:
            rel_path = f"txt/{year}.json"
            year_path = out_txt_dir / f"{year}.json"
            year_sids = usable_sids_by_year[year]
            if conn is not None:
                sig_h = hashlib.sha256()
                for ysid in sorted(set(year_sids)):
                    sig_h.update(
                        f"{ysid}:{txt_sha_by_sid.get(ysid, '')}\n".encode("ascii")
                    )
                year_sig = sig_h.hexdigest()
                cached_year_out = cached_outputs.get(rel_path)
                if (
                    year not in dirty_years
                    and cached_year_out is not None
                    and cached_year_out[0] == year_sig
                    and _is_output_valid_on_disk(
                        year_path, cached_year_out[2], cached_year_out[3]
                    )
                ):
                    txt_urls[str(year)] = f"./txt/{year}.json?v={cached_year_out[1]}"
                    continue
            else:
                year_sig = ""

            year_map: dict[str, str] = {}
            for ysid in year_sids:
                raw_text = raw_by_sid.get(ysid)
                if raw_text is None:
                    raw_text = (txt_dir / f"{ysid}.txt").read_text(
                        encoding="utf-8", errors="replace"
                    )
                year_map[str(ysid)] = raw_text
            year_bytes = json.dumps(
                year_map,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
            year_hash = _write_versioned_bytes(year_path, year_bytes)
            if conn is not None:
                st = year_path.stat()
                output_upserts.append(
                    (
                        docs_key,
                        rel_path,
                        year_sig,
                        year_hash,
                        st.st_size,
                        st.st_mtime_ns,
                    )
                )
            txt_urls[str(year)] = f"./txt/{year}.json?v={year_hash}"

        out_search_dir = docs_dir / "search"
        out_search_dir.mkdir(parents=True, exist_ok=True)
        search_urls: dict[str, str] = {}

        search_input_sig = ""
        if conn is not None:
            search_sig_h = hashlib.sha256()
            for sid_key in sorted(current_sids):
                search_sig_h.update(
                    f"{sid_key}:{meta_sig_by_sid.get(sid_key, '')}:{txt_sha_by_sid.get(sid_key, '')}\n".encode(
                        "ascii"
                    )
                )
            search_input_sig = search_sig_h.hexdigest()

        cached_search_manifest = cached_outputs.get(_SEARCH_MANIFEST_REL_PATH)
        all_shards_clean = (
            conn is not None
            and not dirty_token_sids
            and cached_search_manifest is not None
            and cached_search_manifest[0] == search_input_sig
        )
        if all_shards_clean:
            for i in range(SEARCH_SHARDS):
                hex_key = f"{i:02x}"
                rel_path = f"search/{hex_key}.json"
                cached_shard = cached_outputs.get(rel_path)
                if cached_shard is None or not _is_output_valid_on_disk(
                    out_search_dir / f"{hex_key}.json", cached_shard[2], cached_shard[3]
                ):
                    all_shards_clean = False
                    break

        if all_shards_clean:
            for i in range(SEARCH_SHARDS):
                hex_key = f"{i:02x}"
                search_urls[hex_key] = (
                    f"./search/{hex_key}.json?v={cached_outputs[f'search/{hex_key}.json'][1]}"
                )
        else:
            postings: dict[str, list[int]] = {}
            for sid, tokens in recomputed_tokens.items():
                for tok in tokens:
                    postings.setdefault(tok, []).append(sid)
            if conn is not None:
                loaded_sids: set[int] = set(recomputed_tokens)
                try:
                    for row_sid, blob in conn.execute(
                        "SELECT sid, tokens_blob FROM laws"
                    ):
                        sid_int = int(row_sid)
                        if sid_int in loaded_sids or sid_int not in current_sids:
                            continue
                        loaded_sids.add(sid_int)
                        if blob:
                            for tok in blob.decode("ascii").split("\n"):
                                postings.setdefault(tok, []).append(sid_int)
                except sqlite3.DatabaseError as exc:
                    conn.close()
                    conn = None
                    if _is_sqlite_corrupt_error(exc):
                        _try_unlink_corrupt_cache(cache_path)
                    for entry in catalog:
                        sid_int = int(entry["source_id"])
                        if sid_int in loaded_sids:
                            continue
                        loaded_sids.add(sid_int)
                        numero = str(entry.get("numero") or "")
                        ementa = (entry.get("ementa") or "").strip()
                        tokens = _tokenize(f"{numero} {ementa}")
                        raw_text = raw_by_sid.get(sid_int)
                        if raw_text is None:
                            txt_path = txt_dir / f"{sid_int}.txt"
                            if txt_path.exists():
                                raw_text = txt_path.read_text(
                                    encoding="utf-8", errors="replace"
                                )
                        if raw_text:
                            trimmed = raw_text.strip()
                            if trimmed and not is_placeholder_text(trimmed):
                                tokens.update(_tokenize(trimmed))
                        for tok in tokens:
                            postings.setdefault(tok, []).append(sid_int)
            shards = _build_search_shards(postings)
            for i, bucket in enumerate(shards):
                hex_key = f"{i:02x}"
                rel_path = f"search/{hex_key}.json"
                shard_path = out_search_dir / f"{hex_key}.json"
                compact = {k: bucket[k] for k in sorted(bucket)}
                shard_bytes = json.dumps(
                    compact, ensure_ascii=False, separators=(",", ":")
                ).encode("utf-8")
                shard_sha = hashlib.sha256(shard_bytes).hexdigest()
                cached_shard = cached_outputs.get(rel_path)
                if (
                    conn is not None
                    and cached_shard is not None
                    and cached_shard[0] == shard_sha
                    and _is_output_valid_on_disk(
                        shard_path, cached_shard[2], cached_shard[3]
                    )
                ):
                    search_urls[hex_key] = (
                        f"./search/{hex_key}.json?v={cached_shard[1]}"
                    )
                    continue
                shard_hash = _write_versioned_bytes(shard_path, shard_bytes)
                if conn is not None:
                    st = shard_path.stat()
                    output_upserts.append(
                        (
                            docs_key,
                            rel_path,
                            shard_sha,
                            shard_hash,
                            st.st_size,
                            st.st_mtime_ns,
                        )
                    )
                search_urls[hex_key] = f"./search/{hex_key}.json?v={shard_hash}"
            if conn is not None:
                output_upserts.append(
                    (docs_key, _SEARCH_MANIFEST_REL_PATH, search_input_sig, "", 0, 0)
                )

        if conn is not None and (
            law_upserts
            or law_stat_updates
            or law_ano_updates
            or removed_sids
            or output_upserts
            or output_deletes
        ):
            try:
                if law_upserts:
                    conn.executemany(
                        "INSERT OR REPLACE INTO laws ("
                        "sid, ano, txt_exists, mtime_ns, size, ctime_ns, ino, "
                        "txt_sha256, meta_sig, usable, topic, quality_json, tokens_blob"
                        ") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        law_upserts,
                    )
                if law_stat_updates:
                    conn.executemany(
                        "UPDATE laws SET mtime_ns = ?, size = ?, ctime_ns = ?, ino = ? WHERE sid = ?",
                        law_stat_updates,
                    )
                if law_ano_updates:
                    conn.executemany(
                        "UPDATE laws SET ano = ? WHERE sid = ?", law_ano_updates
                    )
                if removed_sids:
                    conn.executemany(
                        "DELETE FROM laws WHERE sid = ?", [(s,) for s in removed_sids]
                    )
                if output_upserts:
                    conn.executemany(
                        "INSERT OR REPLACE INTO outputs ("
                        "docs_dir, rel_path, input_sig, content_hash, file_size, file_mtime_ns"
                        ") VALUES (?, ?, ?, ?, ?, ?)",
                        output_upserts,
                    )
                if output_deletes:
                    conn.executemany(
                        "DELETE FROM outputs WHERE docs_dir = ? AND rel_path = ?",
                        [(docs_key, rp) for rp in output_deletes],
                    )
                conn.commit()
            except sqlite3.DatabaseError as exc:
                conn.close()
                conn = None
                if _is_sqlite_corrupt_error(exc):
                    _try_unlink_corrupt_cache(cache_path)

        if asset_urls_out is not None:
            asset_urls_out.clear()
            asset_urls_out.update(
                {
                    "laws": f"./laws.json?v={laws_hash}",
                    "search": search_urls,
                    "txt": txt_urls,
                }
            )

        return len(laws)
    finally:
        if conn is not None:
            conn.close()


REPO_URL = "https://github.com/caarlos0/mcr-law-lean"
SAPL_URL = "https://sapl.marechalcandidorondon.pr.leg.br/"
LEAN_URL = "https://lean-lang.org/"
SITE_URL = "https://mcr.lean.caarlos0.dev/"
SITE_TITLE = "Auditoria da legislação de Marechal Cândido Rondon"
SITE_NAME = SITE_TITLE
SITE_DESCRIPTION = (
    "Pesquise as leis públicas da Câmara Municipal de Marechal Cândido Rondon (PR) "
    "e consulte inconsistências objetivas verificadas automaticamente nos textos oficiais."
)
SITE_SOCIAL_IMAGE_URL = f"{SITE_URL}social-card.png"
SITE_SOCIAL_IMAGE_WIDTH = 1200
SITE_SOCIAL_IMAGE_HEIGHT = 630
SITE_SOCIAL_IMAGE_ALT = (
    "Auditoria da legislação de Marechal Cândido Rondon: pesquisa de leis públicas "
    "da Câmara Municipal e verificação automatizada dos textos oficiais."
)
RE_THEOREM_DEF = re.compile(r"^theorem\s+(\S+)\s*:")

SITE_ASSETS_DIR = Path(__file__).resolve().parent / "site"
SITE_TEMPLATE_PATH = SITE_ASSETS_DIR / "index.html"
SITE_STYLES_PATH = SITE_ASSETS_DIR / "styles.css"
SITE_APP_JS_PATH = SITE_ASSETS_DIR / "app.js"

RE_DARK_MEDIA_ROOT = re.compile(
    r"@media\s*\(\s*prefers-color-scheme\s*:\s*dark\s*\)\s*\{\s*:root\s*\{([^}]*)\}",
    re.S,
)
RE_ROOT_BLOCK = re.compile(r":root\s*\{([^}]*)\}", re.S)
RE_BG_HEX = re.compile(r"(?:^|[;\s])--bg\s*:\s*(#[0-9A-Fa-f]{6})\s*;")


def _extract_theme_bg_colors(styles_css: str) -> tuple[str, str]:
    """Extract and validate light and dark --bg hex colors from styles.css."""
    dark_match = RE_DARK_MEDIA_ROOT.search(styles_css)
    if not dark_match:
        raise ValueError(
            "Missing @media (prefers-color-scheme: dark) :root block in styles.css"
        )
    without_dark = styles_css[: dark_match.start()] + styles_css[dark_match.end() :]
    light_match = RE_ROOT_BLOCK.search(without_dark)
    if not light_match:
        raise ValueError("Missing light :root block in styles.css")
    light_bg = RE_BG_HEX.search(light_match.group(1))
    dark_bg = RE_BG_HEX.search(dark_match.group(1))
    if not light_bg:
        raise ValueError("Missing or invalid light --bg hex color in styles.css")
    if not dark_bg:
        raise ValueError("Missing or invalid dark --bg hex color in styles.css")
    return light_bg.group(1), dark_bg.group(1)


PIPELINE_STAGES: tuple[tuple[str, str, str, str, str], ...] = (
    ("01", "sapl", "SAPL", "API / catálogo", "FONTE"),
    ("02", "pdf", "PDF", "Arquivo oficial", "DOCUMENTO"),
    ("03", "texto", "Texto", "UTF-8 / OCR", "EXTRAÇÃO"),
    ("04", "parser", "Parser", "Artigos / refs.", "ESTRUTURA"),
    ("05", "regras", "Regras", "Trechos + hash", "AUDITORIA"),
    ("06", "lean", "Lean 4", "Kernel", "decide +kernel"),
    ("07", "painel", "Painel", "Site estático", "PUBLICAÇÃO"),
)


def _load_pipeline_desktop_svg() -> str:
    svg_path = Path(__file__).resolve().parents[1] / "docs" / "pipeline-infographic.svg"
    svg = svg_path.read_text(encoding="utf-8").strip()
    svg = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", svg)
    svg = re.sub(r"\s*<style>.*?</style>", "", svg, count=1, flags=re.S)
    return re.sub(
        r"<svg\b",
        '<svg class="home-pipeline-svg home-pipeline-svg-desktop"',
        svg,
        count=1,
    )


def _render_pipeline_mobile_svg() -> str:
    x = 144
    nodes: list[str] = []
    labels: list[str] = [
        '    <text class="pl-kicker" x="16" y="28">FLUXO DE AUDITORIA</text>',
        '    <text class="pl-headline" x="16" y="48">Do SAPL ao painel em Lean 4</text>',
    ]
    for i, (num, key, title, artifact, tag) in enumerate(PIPELINE_STAGES):
        y = 74 + 94 * i
        card_class = "pl-card pl-card-kernel" if key == "lean" else "pl-card"
        tag_class = "pl-tag-kernel" if key == "lean" else "pl-tag"
        node_lines = [
            f'    <rect class="{card_class}" data-stage="{html_escape(key)}" x="{x}" y="{y}" width="200" height="72" rx="10" />',
            f'    <rect class="pl-chip" x="{x + 12}" y="{y + 7}" width="28" height="19" rx="5" />',
        ]
        if key == "lean":
            node_lines.append(
                f'    <line class="pl-kernel-rule" x1="190" y1="{y + 16}" x2="226" y2="{y + 16}" />'
            )
        nodes.append("\n".join(node_lines))
        labels.append(
            f'    <g data-stage="{html_escape(key)}">\n'
            f'      <text class="pl-chip-num" x="{x + 26}" y="{y + 21}" text-anchor="middle">{html_escape(num)}</text>\n'
            f'      <text class="{tag_class}" x="{x + 188}" y="{y + 21}" text-anchor="end">{html_escape(tag)}</text>\n'
            f'      <text class="pl-title" x="{x + 12}" y="{y + 44}">{html_escape(title)}</text>\n'
            f'      <text class="pl-detail" x="{x + 12}" y="{y + 63}">{html_escape(artifact)}</text>\n'
            "    </g>"
        )
    nodes.append(
        '    <rect class="pl-card pl-card-meta" data-node="metadados" x="12" y="286" width="116" height="68" rx="10" />'
    )
    labels.append(
        '    <g data-node="metadados">\n'
        '      <text class="pl-tag" x="22" y="305">VIA DIRETA</text>\n'
        '      <text class="pl-meta-title" x="22" y="325">Metadados</text>\n'
        '      <text class="pl-meta-detail" x="22" y="343">JSON / catálogo</text>\n'
        "    </g>"
    )
    nodes_svg = "\n".join(nodes)
    labels_svg = "\n".join(labels)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg"\n'
        '     class="home-pipeline-svg home-pipeline-svg-mobile"\n'
        '     viewBox="0 0 360 742"\n'
        '     width="360"\n'
        '     height="742"\n'
        '     role="img"\n'
        '     aria-labelledby="pipeline-mobile-title pipeline-mobile-desc"\n'
        '     data-figure="pipeline-infographic-mobile">\n'
        '  <title id="pipeline-mobile-title">Pipeline em sete etapas do SAPL ao painel público</title>\n'
        '  <desc id="pipeline-mobile-desc">Fluxo em sete etapas: SAPL, PDF, Texto, Parser, Regras, Lean 4 e Painel. Os metadados do SAPL seguem por um caminho tracejado até Regras, sem passar pelo PDF. Nas execuções verificadas, o kernel do Lean 4 (decide +kernel) checa proposições em todas as categorias, decodificando o trecho citado quando aplicável e checando a regra sobre valores extraídos pelo analisador nos demais casos, sem certificar a fidelidade do PDF, do OCR ou dos metadados do SAPL.</desc>\n'
        "  <defs>\n"
        '    <marker id="pl-mobile-arrow" viewBox="0 0 8 8" markerWidth="8" markerHeight="8" refX="8" refY="4" orient="auto" markerUnits="userSpaceOnUse">\n'
        '      <path class="pl-arrow" d="M0 0 L8 4 L0 8 Z" />\n'
        "    </marker>\n"
        "  </defs>\n"
        '  <g data-layer="background">\n'
        '    <line class="pl-divider" x1="16" y1="60" x2="344" y2="60" />\n'
        "  </g>\n"
        '  <g data-layer="connectors">\n'
        '    <path class="pl-edge" data-from="sapl" data-to="pdf" d="M244 146 V164" marker-end="url(#pl-mobile-arrow)" />\n'
        '    <path class="pl-edge" data-from="pdf" data-to="texto" d="M244 240 V258" marker-end="url(#pl-mobile-arrow)" />\n'
        '    <path class="pl-edge" data-from="texto" data-to="parser" d="M244 334 V352" marker-end="url(#pl-mobile-arrow)" />\n'
        '    <path class="pl-edge" data-from="parser" data-to="regras" d="M244 428 V446" marker-end="url(#pl-mobile-arrow)" />\n'
        '    <path class="pl-edge" data-from="regras" data-to="lean" d="M244 522 V540" marker-end="url(#pl-mobile-arrow)" />\n'
        '    <path class="pl-edge" data-from="lean" data-to="painel" d="M244 616 V634" marker-end="url(#pl-mobile-arrow)" />\n'
        '    <path class="pl-edge pl-edge-bypass" data-from="sapl" data-to="metadados" d="M144 110 H70 V282" marker-end="url(#pl-mobile-arrow)" />\n'
        '    <path class="pl-edge pl-edge-bypass" data-from="metadados" data-to="regras" d="M70 354 V486 H140" marker-end="url(#pl-mobile-arrow)" />\n'
        "  </g>\n"
        '  <g data-layer="nodes">\n'
        f"{nodes_svg}\n"
        "  </g>\n"
        '  <g data-layer="labels">\n'
        f"{labels_svg}\n"
        "  </g>\n"
        "</svg>"
    )


SITE_ROUTE_ENTRYPOINTS = ("inicio", "auditoria", "achados", "catalogo")


def _render_404_fallback(site_title: str) -> str:
    escaped_title = html_escape(site_title, quote=True)
    return (
        "<!doctype html>\n"
        '<html lang="pt-BR">\n'
        "  <head>\n"
        '    <meta charset="utf-8" />\n'
        '    <meta name="viewport" content="width=device-width, initial-scale=1" />\n'
        f"    <title>{escaped_title}</title>\n"
        "    <script>\n"
        "      (function () {\n"
        '        var pathname = (typeof location !== "undefined" && location.pathname) || "/";\n'
        '        var hostname = (typeof location !== "undefined" && location.hostname) || "";\n'
        '        var segments = pathname.split("/").filter(Boolean);\n'
        "        var known = { inicio: 1, auditoria: 1, achados: 1, catalogo: 1 };\n"
        '        var basePath = "/";\n'
        "        for (var i = 0; i < segments.length; i++) {\n"
        "          if (known[segments[i]]) {\n"
        '            basePath = i > 0 ? "/" + segments.slice(0, i).join("/") + "/" : "/";\n'
        "            break;\n"
        "          }\n"
        "        }\n"
        '        if (basePath === "/" && /\\.github\\.io$/i.test(hostname) && segments.length > 0) {\n'
        '          basePath = "/" + segments[0] + "/";\n'
        "        }\n"
        '        if (typeof location !== "undefined" && typeof location.replace === "function" && pathname !== basePath) {\n'
        "          location.replace(basePath);\n"
        "        }\n"
        "      })();\n"
        "    </script>\n"
        "  </head>\n"
        "  <body>\n"
        '    <noscript><p><a href="/">Voltar ao início</a></p></noscript>\n'
        "  </body>\n"
        "</html>\n"
    )


def _pipeline_example_audit_href(rows: list[dict], root_prefix: str = "./") -> str:
    for row in rows:
        if row.get("categoria") != "data_impossivel":
            continue
        origin_id = row.get("origin_law_id")
        is_target_law = (
            origin_id == 12952
            or "/norma/12952" in str(row.get("url_origem", ""))
            or row.get("norma_origem") == "LO 2157/1989"
        )
        if not is_target_law:
            continue
        has_quote = "31 de novembro de 1989" in str(row.get("trecho", "")) or any(
            isinstance(ev, dict) and ev.get("trecho_exato") == "31 de novembro de 1989"
            for ev in (row.get("evidencias") or [])
        )
        if not has_quote:
            continue
        if isinstance(origin_id, int) and origin_id > 0:
            return f"{root_prefix}achados?lei={origin_id}&categoria=data_impossivel"
        tipo = str(row.get("tipo") or "")
        ano = row.get("ano")
        if tipo and isinstance(ano, int) and ano > 0:
            return (
                f"{root_prefix}achados?categoria=data_impossivel&tipo={tipo}&ano={ano}"
            )
        return f"{root_prefix}achados?categoria=data_impossivel"
    return f"{root_prefix}achados"


def _index_lean_theorems(repo_root: Path) -> dict[str, str]:
    achados_dir = repo_root / "BrLaw" / "Achados"
    if not achados_dir.is_dir():
        return {}
    urls: dict[str, str] = {}
    for path in sorted(achados_dir.glob("*.lean")):
        for lineno, line in enumerate(
            path.read_text(encoding="utf-8", errors="replace").splitlines(),
            start=1,
        ):
            m = RE_THEOREM_DEF.match(line)
            if m:
                urls[m.group(1)] = (
                    f"{REPO_URL}/blob/main/BrLaw/Achados/{path.name}#L{lineno}"
                )
    return urls


def _compact_evidence(evidencias: list[dict] | None) -> list[dict]:
    out: list[dict] = []
    for ev in evidencias or []:
        tipo_fonte = ev.get("tipo_fonte", "")
        item = {
            "papel": ev.get("papel", ""),
            "tipo_fonte": tipo_fonte,
            "snapshot": ev.get("snapshot", ""),
            "sha256": ev.get("sha256", ""),
            "trecho_exato": (ev.get("trecho_exato") or "")[:320],
            "inicio": int(ev.get("inicio", 0)),
            "fim": int(ev.get("fim", 0)),
            "linha_inicio": int(ev.get("linha_inicio", 1)),
            "linha_fim": int(ev.get("linha_fim", 1)),
            "ponteiro_json": ev.get("ponteiro_json") or "",
        }
        if tipo_fonte == "texto_extraido":
            raw_sid = ev.get("source_id")
            if (
                isinstance(raw_sid, int)
                and not isinstance(raw_sid, bool)
                and raw_sid > 0
            ):
                item["source_id"] = raw_sid
        out.append(item)
    return out


def _evidence_snapshot_fingerprint(rows: list[dict]) -> str:
    h = hashlib.sha256()
    for r in rows:
        row_id = str(r.get("id") or "")
        for idx, ev in enumerate(r.get("evidencias") or []):
            if ev.get("tipo_fonte") != "texto_extraido" or "source_id" not in ev:
                continue
            h.update(
                f"{row_id}|{idx}|{ev['source_id']}|{ev.get('sha256', '')}|{ev.get('inicio', 0)}|{ev.get('fim', 0)}\n".encode()
            )
    return h.hexdigest()[:12]


def _build_legislatura_by_sid(catalog_entries: list[dict]) -> dict[int, int]:
    leg_bounds = [
        (
            leg.numero,
            date.fromisoformat(leg.data_inicio),
            date.fromisoformat(leg.data_fim),
        )
        for leg in OFFICIAL_LEGISLATURAS
    ]
    out: dict[int, int] = {}
    for entry in catalog_entries:
        sid = entry.get("source_id")
        if sid is None or isinstance(sid, bool):
            continue
        sid_int = int(sid)
        if sid_int in out:
            continue
        eff_date, _ = resolve_norm_date(entry, DATE_OVERRIDES)
        if eff_date is None:
            continue
        for num, start, end in leg_bounds:
            if start <= eff_date <= end:
                out[sid_int] = num
                break
    return out


def _compact_rows(
    achados: list[dict],
    theorem_urls: dict[str, str] | None = None,
    topic_by_norma: dict[str, str] | None = None,
    origin_law_ids: list[int | None] | None = None,
    origin_link_ids: list[int | None] | None = None,
    target_link_ids: list[int | None] | None = None,
    legislatura_by_sid: dict[int, int] | None = None,
) -> list[dict]:
    theorem_urls = theorem_urls or {}
    topic_by_norma = topic_by_norma or {}
    legislatura_by_sid = legislatura_by_sid or {}
    rows: list[dict] = []
    for idx, item in enumerate(achados):
        norma_origem = item.get("norma_origem", "")
        m = RE_NORMA_LABEL.match(norma_origem)
        tipo = m.group(1) if m else "OUTRO"
        ano = int(m.group(2)) if m else 0
        teorema = item.get("teorema", "")
        origin_law_id = (
            origin_law_ids[idx]
            if origin_law_ids is not None and idx < len(origin_law_ids)
            else None
        )
        origin_link_id = (
            origin_link_ids[idx]
            if origin_link_ids is not None and idx < len(origin_link_ids)
            else origin_law_id
        )
        target_link_id = (
            target_link_ids[idx]
            if target_link_ids is not None and idx < len(target_link_ids)
            else None
        )
        leg_num = (
            legislatura_by_sid.get(origin_law_id) if origin_law_id is not None else None
        )
        rows.append(
            {
                "id": item.get("id", ""),
                "categoria": item.get("categoria", ""),
                "grau": item.get("grau", ""),
                "extracao": item.get("extracao") or "",
                "tipo": tipo,
                "ano": ano,
                "legislatura": leg_num,
                "norma_origem": norma_origem,
                "origin_law_id": origin_law_id,
                "origin_link_id": origin_link_id,
                "url_origem": item.get("url_origem", ""),
                "norma_alvo": item.get("norma_alvo", ""),
                "target_link_id": target_link_id,
                "url_alvo": item.get("url_alvo", ""),
                "detalhe": item.get("detalhe", ""),
                "trecho": (item.get("trecho") or "")[:320],
                "evidencias": _compact_evidence(item.get("evidencias")),
                "teorema": teorema,
                "url_prova": theorem_urls.get(teorema, ""),
                "tema": topic_by_norma.get(norma_origem, "outros"),
                "evidencia": item.get("evidencia", ""),
            }
        )
    return rows


def generate_site(
    resultados_dir: Path,
    out_path: Path,
    data_dir: Path | None = None,
    use_cache: bool = True,
) -> int:
    """Write the HTML dashboard shell, versioned static assets, and catalog/search data. Returns finding count."""
    achados = json.loads((resultados_dir / "achados.json").read_text(encoding="utf-8"))
    resumo = json.loads((resultados_dir / "resumo.json").read_text(encoding="utf-8"))
    repo_root = out_path.parent.parent
    theorem_urls = _index_lean_theorems(repo_root)

    if data_dir is None:
        data_dir = repo_root / "data" / "mcr"
    topic_by_norma: dict[str, str] = {}
    origin_law_ids: list[int | None] = []
    catalog_entries: list[dict] = []
    usable_text_ids: set[int] = set()
    quality_by_sid: dict[int, dict] = {}
    asset_urls: dict[str, object] = {}
    ai_drafting_by_sid, ai_drafting_meta = _load_ai_drafting(resultados_dir)
    catalog_count = generate_catalog_assets(
        data_dir,
        achados,
        resumo,
        out_path.parent,
        topics_out=topic_by_norma,
        origin_ids_out=origin_law_ids,
        catalog_out=catalog_entries,
        usable_text_ids_out=usable_text_ids,
        quality_by_sid_out=quality_by_sid,
        asset_urls_out=asset_urls,
        use_cache=use_cache,
        ai_drafting_by_sid=ai_drafting_by_sid,
    )
    origin_link_ids = _resolve_norm_link_ids(
        achados,
        catalog_entries,
        base_ids=origin_law_ids,
    )
    target_records = [
        {
            "urn_origem": item.get("urn_alvo", ""),
            "url_origem": item.get("url_alvo", ""),
        }
        for item in achados
    ]
    target_link_ids = _resolve_norm_link_ids(target_records, catalog_entries)
    legislatura_by_sid = (
        _build_legislatura_by_sid(catalog_entries) if catalog_entries else {}
    )
    rows = _compact_rows(
        achados,
        theorem_urls,
        topic_by_norma,
        origin_law_ids,
        origin_link_ids,
        target_link_ids,
        legislatura_by_sid,
    )

    catalog_by_sid = {int(entry["source_id"]): entry for entry in catalog_entries}
    referenced_sids: set[int] = set()
    for row in rows:
        evs = row.get("evidencias") or []
        if evs:
            for ev in evs:
                if ev.get("tipo_fonte") != "texto_extraido":
                    continue
                sid = ev.get("source_id")
                if isinstance(sid, int) and sid > 0:
                    referenced_sids.add(sid)
        else:
            for key in ("origin_link_id", "origin_law_id"):
                sid = row.get(key)
                if isinstance(sid, int) and sid > 0:
                    referenced_sids.add(sid)
    low_quality_sources: dict[str, dict] = {}
    for sid in sorted(referenced_sids):
        q = quality_by_sid.get(sid)
        if q and q.get("b") == "baixa":
            cat_entry = catalog_by_sid.get(sid) or {}
            low_quality_sources[str(sid)] = {
                **q,
                "p": cat_entry.get("url_pdf") or "",
                "u": cat_entry.get("url_norma") or "",
            }

    resumo_embed = {k: v for k, v in resumo.items() if k != "revogadas"}
    persisted_leg = resumo_embed.get("achados_por_legislatura")
    has_persisted_leg = (
        isinstance(persisted_leg, dict)
        and isinstance(persisted_leg.get("legislaturas"), list)
        and len(persisted_leg["legislaturas"]) > 0
    )
    if has_persisted_leg:
        resumo_embed["achados_por_legislatura"] = backfill_legislature_mayors(
            persisted_leg
        )
    elif catalog_entries:
        resumo_embed["achados_por_legislatura"] = compute_legislature_aggregates(
            catalog_entries,
            achados,
            usable_text_source_ids=usable_text_ids,
        )
    evidence_fingerprint = _evidence_snapshot_fingerprint(rows)
    payload_json = json.dumps(
        {
            "resumo": resumo_embed,
            "rows": rows,
            "severities": SEVERITY_META,
            "categories": CATEGORY_META,
            "stopwords": sorted(STOPWORDS),
            "evidence": EVIDENCE_META,
            "evidence_unknown": EVIDENCE_UNKNOWN,
            "topics": TOPIC_LABELS,
            "catalog_count": catalog_count,
            "evidence_fingerprint": evidence_fingerprint,
            "quality_reasons": QUALITY_REASON_META,
            "low_quality_sources": low_quality_sources,
            "ai_drafting_meta": ai_drafting_meta,
        },
        ensure_ascii=True,
        separators=(",", ":"),
    )
    payload_js_literal = json.dumps(payload_json, ensure_ascii=True).replace(
        "<", "\\u003c"
    )
    data_js_bytes = (
        f"globalThis.MCR_SITE_DATA = JSON.parse({payload_js_literal});\n".encode()
    )

    template_text = SITE_TEMPLATE_PATH.read_text(encoding="utf-8")
    styles_bytes = SITE_STYLES_PATH.read_bytes()
    styles_css = styles_bytes.decode("utf-8")
    app_js_bytes = SITE_APP_JS_PATH.read_bytes()

    theme_color_light, theme_color_dark = _extract_theme_bg_colors(styles_css)
    pipeline_desktop_svg = _load_pipeline_desktop_svg()
    pipeline_mobile_svg = _render_pipeline_mobile_svg()

    assets_dir = out_path.parent / "assets"
    styles_hash = _write_versioned_bytes(assets_dir / "styles.css", styles_bytes)
    data_hash = _write_versioned_bytes(assets_dir / "data.js", data_js_bytes)
    app_hash = _write_versioned_bytes(assets_dir / "app.js", app_js_bytes)

    asset_urls_json = json.dumps(
        asset_urls,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
    ).replace("</", "<\\/")

    template = Template(template_text)
    common_ctx = dict(
        site_title=html_escape(SITE_TITLE, quote=True),
        site_name=html_escape(SITE_NAME, quote=True),
        site_description=html_escape(SITE_DESCRIPTION, quote=True),
        site_url=html_escape(SITE_URL, quote=True),
        social_image_url=html_escape(SITE_SOCIAL_IMAGE_URL, quote=True),
        social_image_width=str(SITE_SOCIAL_IMAGE_WIDTH),
        social_image_height=str(SITE_SOCIAL_IMAGE_HEIGHT),
        social_image_alt=html_escape(SITE_SOCIAL_IMAGE_ALT, quote=True),
        theme_color_light=html_escape(theme_color_light, quote=True),
        theme_color_dark=html_escape(theme_color_dark, quote=True),
        sapl_url=html_escape(SAPL_URL, quote=True),
        lean_url=html_escape(LEAN_URL, quote=True),
        repo_url=html_escape(REPO_URL, quote=True),
        pipeline_desktop_svg=pipeline_desktop_svg,
        pipeline_mobile_svg=pipeline_mobile_svg,
        asset_urls_json=asset_urls_json,
    )

    def _render_shell(root_prefix: str) -> str:
        return template.substitute(
            **common_ctx,
            favicon_url=html_escape(f"{root_prefix}favicon.svg", quote=True),
            styles_css_url=html_escape(
                f"{root_prefix}assets/styles.css?v={styles_hash}", quote=True
            ),
            home_href=html_escape(root_prefix, quote=True),
            audit_href=html_escape(f"{root_prefix}auditoria", quote=True),
            findings_href=html_escape(f"{root_prefix}achados", quote=True),
            catalog_href=html_escape(f"{root_prefix}catalogo", quote=True),
            pipeline_example_audit_href=html_escape(
                _pipeline_example_audit_href(rows, root_prefix=root_prefix),
                quote=True,
            ),
            data_js_url=html_escape(
                f"{root_prefix}assets/data.js?v={data_hash}", quote=True
            ),
            app_js_url=html_escape(
                f"{root_prefix}assets/app.js?v={app_hash}", quote=True
            ),
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(_render_shell("./"), encoding="utf-8")
    route_shell_html = _render_shell("../")
    for route_name in SITE_ROUTE_ENTRYPOINTS:
        route_path = out_path.parent / route_name / "index.html"
        route_path.parent.mkdir(parents=True, exist_ok=True)
        route_path.write_text(route_shell_html, encoding="utf-8")
    (out_path.parent / "404.html").write_text(
        _render_404_fallback(SITE_TITLE), encoding="utf-8"
    )
    return len(rows)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Generate the static dashboard bundle."
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Disable the incremental SQLite cache and rebuild all catalog assets.",
    )
    args = parser.parse_args(argv)
    repo_root = Path(__file__).resolve().parent.parent
    n = generate_site(
        repo_root / "resultados",
        repo_root / "docs" / "index.html",
        use_cache=not args.no_cache,
    )
    print(f"Generated docs/index.html with {n} findings.")


if __name__ == "__main__":
    main()
