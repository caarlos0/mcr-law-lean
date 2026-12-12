"""Generate the static data dashboard bundle (docs/index.html + assets/) from resultados/."""

from __future__ import annotations

from datetime import date
import hashlib
from html import escape as html_escape
import json
import re
from string import Template
import unicodedata
from pathlib import Path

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
    "hierarquia_normativa": (
        "Hierarquia normativa",
        "high",
        "Lei de hierarquia menor tenta alterar ou revogar norma superior (como Lei Ordinária alterando Lei Complementar).",
    ),
    "quorum_insuficiente": (
        "Quórum insuficiente",
        "high",
        "Votação registrada como aprovada no SAPL com votos favoráveis abaixo do quórum exigido pela regra selecionada.",
    ),
    "credito_adicional_soma_incorreta": (
        "Soma orçamentária",
        "high",
        "Total declarado de crédito adicional não bate com a soma das dotações listadas na lei.",
    ),
    "numeral_extenso_divergente": (
        "Numeral por extenso",
        "high",
        "Valor numérico (valor monetário ou percentual) diverge do valor escrito por extenso entre parênteses.",
    ),
    "remissao_artigo_inexistente": (
        "Artigo inexistente",
        "high",
        "Norma cita um número de artigo que não aparece no texto extraído da norma referenciada.",
    ),
    "remissao_artigo_revogado": (
        "Artigo revogado",
        "high",
        "Lei em vigor cita um artigo que já foi revogado.",
    ),
    "data_impossivel": (
        "Data impossível",
        "high",
        "Texto registra uma data que não existe no calendário (como 31 de novembro).",
    ),
    "publicacao_anterior_sancao": (
        "Publicação < sanção",
        "high",
        "Catálogo oficial registra data de publicação anterior à data de assinatura (sanção).",
    ),
    "multa_faixa_invertida": (
        "Multa com faixa invertida",
        "high",
        "Valor mínimo da multa é maior que o valor máximo na mesma cláusula (erro aritmético de redação).",
    ),
    "multa_faixas_incompativeis": (
        "Faixas de multa incompatíveis",
        "med",
        "Duas cláusulas vigentes para a mesma infração, unidade e sujeito fixam faixas de multa sem sobreposição.",
    ),
    "paragrafo_unico_com_numerado": (
        "Parágrafo único + §",
        "med",
        "Mesmo artigo declara 'Parágrafo único' junto com parágrafos numerados (viola a LC 95/1998, art. 10).",
    ),
    "revogacao_duplicada": (
        "Revogação duplicada",
        "med",
        "Revoga uma lei que outra norma anterior já havia revogado.",
    ),
    "remissao_futura": (
        "Remissão futura",
        "med",
        "Lei cita outra norma cuja data de sanção no catálogo é posterior à sua própria data de sanção.",
    ),
    "remissao_norma_revogada": (
        "Norma revogada",
        "med",
        "Lei em vigor cita outra lei que já perdeu validade, gerando dúvida sobre qual regra vale.",
    ),
    "prazo_vencido_na_publicacao": (
        "Prazo vencido",
        "med",
        "Texto fixa prazo anterior à data de publicação registrada no catálogo (ou à data de sanção quando a publicação não consta).",
    ),
    "clausula_revogacao_generica": (
        "Revogação genérica",
        "low",
        "Usa 'revogam-se as disposições em contrário' sem indicar qual lei acabou (proibido pela LC 107/2001).",
    ),
    "numeracao_duplicada": (
        "Numeração duplicada",
        "low",
        "Repete o mesmo número de artigo mais de uma vez dentro da mesma lei.",
    ),
    "formatacao_artigo_lc95": (
        "Formatação de artigo (LC 95)",
        "low",
        "Formatação de artigo diverge da LC 95/1998, art. 10, I (abreviatura 'Art.', ordinal até 9º e cardinal a partir de 10).",
    ),
    "salto_numeracao_artigo": (
        "Salto de artigo",
        "low",
        "Pula número de artigo na sequência da lei (anomalia redacional da LC 95/1998).",
    ),
    "paragrafo_unico_numerado": (
        "§ 1º isolado",
        "low",
        "Artigo possui apenas § 1º sem outros parágrafos numerados, embora a LC 95/1998 (art. 10, II) preveja 'Parágrafo único'.",
    ),
    "paragrafo_duplicado": (
        "Parágrafo duplicado",
        "low",
        "Repete o mesmo número de parágrafo dentro do mesmo artigo.",
    ),
    "salto_numeracao_paragrafo": (
        "Salto de parágrafo",
        "low",
        "Pula número de parágrafo na sequência do mesmo artigo.",
    ),
    "inciso_duplicado": (
        "Inciso duplicado",
        "low",
        "Repete o mesmo algarismo romano de inciso dentro do mesmo dispositivo.",
    ),
    "salto_numeracao_inciso": (
        "Salto de inciso",
        "low",
        "Pula algarismo romano de inciso na sequência do mesmo dispositivo.",
    ),
    "alinea_duplicada": (
        "Alínea duplicada",
        "low",
        "Repete a mesma letra de alínea dentro do mesmo inciso.",
    ),
    "salto_numeracao_alinea": (
        "Salto de alínea",
        "low",
        "Pula letra de alínea na sequência do mesmo inciso.",
    ),
    "palavra_repetida": (
        "Palavra repetida",
        "low",
        "Texto extraído apresenta a mesma palavra repetida em sequência (pode refletir digitação no original ou artefato de extração/OCR).",
    ),
}

RE_NORMA_LABEL = re.compile(r"^([A-Z]+)\s+.+?/(\d{4})$")
RE_TOKEN = re.compile(r"[a-z0-9]{3,}")
SEARCH_SHARDS = 64
STOPWORDS = frozenset(
    {
        "que", "para", "com", "dos", "das", "nos", "nas", "por", "uma", "uns",
        "umas", "pelo", "pela", "pelos", "pelas", "como", "mais", "mas", "nao",
        "seu", "sua", "seus", "suas", "esta", "este", "isto", "isso", "aquele",
        "aquela", "entre", "sobre", "ate", "sem", "sob", "aos", "foi", "sao",
        "ser", "tem", "ter", "num", "numa",
    }
)


def _normalize_ascii(text: str) -> str:
    return (
        unicodedata.normalize("NFKD", text.lower())
        .encode("ascii", "ignore")
        .decode("ascii")
    )


def _tokenize(text: str) -> set[str]:
    norm = _normalize_ascii(text)
    return {t for t in RE_TOKEN.findall(norm) if t not in STOPWORDS and len(t) <= 32}


def _fnv1a32(token: str) -> int:
    h = 2166136261
    for b in token.encode("ascii", "ignore"):
        h ^= b
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def _resolve_origin_law_ids(
    achados: list[dict],
    catalog: list[dict],
) -> list[int | None]:
    """Resolve each finding's origin to a catalog source_id via URN (and exact URL tiebreak)."""
    return resolve_origin_law_ids(achados, catalog)


def _resolve_norm_link_ids(
    records: list[dict],
    catalog: list[dict],
    base_ids: list[int | None] | None = None,
) -> list[int | None]:
    """Resolve norm link IDs via URN lookup with exact unique url_norma fallback when URN is not ambiguous."""
    resolved = list(base_ids) if base_ids is not None else _resolve_origin_law_ids(records, catalog)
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


def _write_versioned_bytes(path: Path, data: bytes) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()[:8]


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

    resolved_origin_ids = _resolve_origin_law_ids(achados, catalog)
    if origin_ids_out is not None:
        origin_ids_out[:] = resolved_origin_ids

    findings_by_sid: dict[int, int] = {}
    for sid in resolved_origin_ids:
        if sid is not None:
            findings_by_sid[sid] = findings_by_sid.get(sid, 0) + 1

    txt_by_year: dict[int, dict[str, str]] = {}
    shards: list[dict[str, list[int]]] = [{} for _ in range(SEARCH_SHARDS)]
    laws: list[dict] = []

    for entry in catalog:
        sid = int(entry["source_id"])
        ano = int(entry.get("ano") or 0)
        sigla = entry.get("tipo_sigla") or ""
        numero = str(entry.get("numero") or "")
        ementa = (entry.get("ementa") or "").strip()
        label = f"{sigla} {numero}/{ano}"

        txt_path = txt_dir / f"{sid}.txt"
        raw: str | None = None
        text = ""
        if txt_path.exists():
            raw = txt_path.read_text(encoding="utf-8", errors="replace")
            trimmed = raw.strip()
            if trimmed and not is_placeholder_text(trimmed):
                text = trimmed
                txt_by_year.setdefault(ano, {})[str(sid)] = raw
                if usable_text_ids_out is not None:
                    usable_text_ids_out.add(sid)

        quality = compact_quality(score_text_quality(raw))
        if quality_by_sid_out is not None:
            quality_by_sid_out[sid] = quality

        tokens = _tokenize(f"{numero} {ementa}")
        if text:
            tokens.update(_tokenize(text))
        for tok in tokens:
            bucket = shards[_fnv1a32(tok) & (SEARCH_SHARDS - 1)]
            bucket.setdefault(tok, []).append(sid)

        topic = categorize_law(ementa, text)
        if topics_out is not None:
            topics_out[label] = topic

        laws.append(
            {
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
                "x": 1 if text else 0,
                "c": topic,
                "q": quality,
            }
        )

    def _sort_key(row: dict) -> tuple:
        num_digits = re.sub(r"\D", "", row["n"])
        num_val = int(num_digits) if num_digits else 0
        return (row["y"], row["d"], num_val, row["id"])

    laws.sort(key=_sort_key, reverse=True)

    docs_dir.mkdir(parents=True, exist_ok=True)
    laws_bytes = json.dumps(laws, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    laws_hash = _write_versioned_bytes(docs_dir / "laws.json", laws_bytes)

    out_txt_dir = docs_dir / "txt"
    out_txt_dir.mkdir(parents=True, exist_ok=True)
    txt_urls: dict[str, str] = {}
    for year in sorted(txt_by_year):
        year_bytes = json.dumps(
            txt_by_year[year],
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        year_hash = _write_versioned_bytes(out_txt_dir / f"{year}.json", year_bytes)
        txt_urls[str(year)] = f"./txt/{year}.json?v={year_hash}"

    out_search_dir = docs_dir / "search"
    out_search_dir.mkdir(parents=True, exist_ok=True)
    search_urls: dict[str, str] = {}
    for i, bucket in enumerate(shards):
        hex_key = f"{i:02x}"
        compact = {k: sorted(set(v)) for k, v in sorted(bucket.items())}
        shard_bytes = json.dumps(compact, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        shard_hash = _write_versioned_bytes(out_search_dir / f"{hex_key}.json", shard_bytes)
        search_urls[hex_key] = f"./search/{hex_key}.json?v={shard_hash}"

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
        raise ValueError("Missing @media (prefers-color-scheme: dark) :root block in styles.css")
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
        '    <rect class="pl-bg" x="0" y="0" width="360" height="742" />\n'
        '    <rect class="pl-frame" x="6" y="8" width="348" height="726" rx="12" />\n'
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


def _pipeline_example_audit_href(rows: list[dict]) -> str:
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
            return f"#achados?lei={origin_id}&categoria=data_impossivel"
        tipo = str(row.get("tipo") or "")
        ano = row.get("ano")
        if tipo and isinstance(ano, int) and ano > 0:
            return f"#achados?categoria=data_impossivel&tipo={tipo}&ano={ano}"
        return "#achados?categoria=data_impossivel"
    return "#achados"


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
                urls[m.group(1)] = f"{REPO_URL}/blob/main/BrLaw/Achados/{path.name}#L{lineno}"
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
            if isinstance(raw_sid, int) and not isinstance(raw_sid, bool) and raw_sid > 0:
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
                f"{row_id}|{idx}|{ev['source_id']}|{ev.get('sha256', '')}|{ev.get('inicio', 0)}|{ev.get('fim', 0)}\n".encode(
                    "utf-8"
                )
            )
    return h.hexdigest()[:12]


def _build_legislatura_by_sid(catalog_entries: list[dict]) -> dict[int, int]:
    leg_bounds = [
        (leg.numero, date.fromisoformat(leg.data_inicio), date.fromisoformat(leg.data_fim))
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
        leg_num = legislatura_by_sid.get(origin_law_id) if origin_law_id is not None else None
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
    legislatura_by_sid = _build_legislatura_by_sid(catalog_entries) if catalog_entries else {}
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
        resumo_embed["achados_por_legislatura"] = backfill_legislature_mayors(persisted_leg)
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
            "evidence": EVIDENCE_META,
            "evidence_unknown": EVIDENCE_UNKNOWN,
            "topics": TOPIC_LABELS,
            "catalog_count": catalog_count,
            "evidence_fingerprint": evidence_fingerprint,
            "quality_reasons": QUALITY_REASON_META,
            "low_quality_sources": low_quality_sources,
        },
        ensure_ascii=True,
        separators=(",", ":"),
    )
    payload_js_literal = json.dumps(payload_json, ensure_ascii=True).replace("<", "\\u003c")
    data_js_bytes = f"globalThis.MCR_SITE_DATA = JSON.parse({payload_js_literal});\n".encode("utf-8")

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

    html = Template(template_text).substitute(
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
        styles_css_url=html_escape(f"./assets/styles.css?v={styles_hash}", quote=True),
        sapl_url=html_escape(SAPL_URL, quote=True),
        lean_url=html_escape(LEAN_URL, quote=True),
        repo_url=html_escape(REPO_URL, quote=True),
        pipeline_desktop_svg=pipeline_desktop_svg,
        pipeline_mobile_svg=pipeline_mobile_svg,
        pipeline_example_audit_href=html_escape(_pipeline_example_audit_href(rows), quote=True),
        asset_urls_json=asset_urls_json,
        data_js_url=html_escape(f"./assets/data.js?v={data_hash}", quote=True),
        app_js_url=html_escape(f"./assets/app.js?v={app_hash}", quote=True),
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    return len(rows)


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    n = generate_site(repo_root / "resultados", repo_root / "docs" / "index.html")
    print(f"Generated docs/index.html with {n} findings.")


if __name__ == "__main__":
    main()
