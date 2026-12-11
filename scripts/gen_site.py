"""Generate a self-contained static data dashboard (docs/index.html) from resultados/."""

from __future__ import annotations

from datetime import date
import hashlib
from html import escape as html_escape
import json
import re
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
    (docs_dir / "laws.json").write_text(
        json.dumps(laws, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    out_txt_dir = docs_dir / "txt"
    out_txt_dir.mkdir(parents=True, exist_ok=True)
    for year, mapping in txt_by_year.items():
        (out_txt_dir / f"{year}.json").write_text(
            json.dumps(mapping, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )

    out_search_dir = docs_dir / "search"
    out_search_dir.mkdir(parents=True, exist_ok=True)
    for i, bucket in enumerate(shards):
        compact = {k: sorted(set(v)) for k, v in bucket.items()}
        (out_search_dir / f"{i:02x}.json").write_text(
            json.dumps(compact, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )

    return len(laws)


REPO_URL = "https://github.com/caarlos0/mcr-law-lean"
SAPL_URL = "https://sapl.marechalcandidorondon.pr.leg.br/"
LEAN_URL = "https://lean-lang.org/"
SITE_URL = "https://mcr.lean.caarlos0.dev/"
SITE_TITLE = "Legislação Municipal: Marechal Cândido Rondon (PR)"
SITE_NAME = SITE_TITLE
SITE_DESCRIPTION = (
    "Pesquise as leis públicas da Câmara Municipal de Marechal Cândido Rondon (PR) "
    "e consulte inconsistências objetivas verificadas automaticamente nos textos oficiais."
)
SITE_SOCIAL_IMAGE_URL = f"{SITE_URL}social-card.png"
SITE_SOCIAL_IMAGE_WIDTH = 1200
SITE_SOCIAL_IMAGE_HEIGHT = 630
SITE_SOCIAL_IMAGE_ALT = (
    "Painel de Legislação Municipal de Marechal Cândido Rondon (PR) com pesquisa "
    "de leis públicas e auditoria automatizada dos textos oficiais."
)
RE_THEOREM_DEF = re.compile(r"^theorem\s+(\S+)\s*:")

THEME_TOKENS: dict[str, tuple[str, str]] = {
    "--bg": ("#FCF9F3", "#10100F"),
    "--page-tint": ("#F3EBDF", "#171411"),
    "--surface": ("#FFFCF6", "#191815"),
    "--surface-subtle": ("#F1E8DA", "#25211C"),
    "--surface-hover": ("#EBDFCE", "#302920"),
    "--border": ("#D8CABA", "#443A31"),
    "--border-strong": ("#816E5E", "#A19383"),
    "--text": ("#24211C", "#F9F2E8"),
    "--text-secondary": ("#51483D", "#DED2C4"),
    "--text-muted": ("#60554A", "#BDAF9F"),
    "--accent": ("#853F2E", "#F0AF95"),
    "--accent-soft": ("#F1D9CE", "#392821"),
    "--pos": ("#31543C", "#BED6AD"),
    "--pos-bg": ("#E0ECD9", "#263427"),
    "--warn": ("#7A4E0B", "#E8C684"),
    "--warn-bg": ("#F5E9CE", "#362B1A"),
    "--neg": ("#8A352B", "#FFC1B3"),
    "--neg-bg": ("#F5DAD3", "#382623"),
    "--chart-secondary": ("#40634A", "#AFC79A"),
    "--chart-1": ("#853F2E", "#F0AF95"),
    "--chart-2": ("#40634A", "#AFC79A"),
    "--chart-3": ("#3B5E7A", "#9AC2E0"),
    "--chart-4": ("#9B6A24", "#E5BE78"),
    "--chart-5": ("#6D5478", "#C8B1D6"),
    "--chart-muted": ("#8E8377", "#9C9082"),
    "--mark-finding-bg": ("#F6DFD2", "#472C22"),
    "--mark-finding-underline": ("#853F2E", "#F0AF95"),
    "--mark-finding-selected-bg": ("#EAC3AE", "#61392B"),
    "--mark-search-bg": ("#DCEBD3", "#263D2B"),
    "--mark-search-underline": ("#31543C", "#BED6AD"),
    "--backdrop": ("rgba(27,22,17,.58)", "rgba(0,0,0,.72)"),
    "--radius-control": ("6px", "6px"),
    "--radius-panel": ("8px", "8px"),
    "--radius-pill": ("999px", "999px"),
    "--paper-noise-opacity": ("0.024", "0.032"),
}


def _css_theme_vars(mode: str, indent: str = "      ") -> str:
    idx = 0 if mode == "light" else 1
    lines = [f"{indent}color-scheme: {mode};"]
    for name, pair in THEME_TOKENS.items():
        lines.append(f"{indent}{name}: {pair[idx]};")
    return "\n".join(lines)


PIPELINE_STAGES: tuple[tuple[str, str, str, str], ...] = (
    ("01", "SAPL", "PDFs e metadados", "da Câmara Municipal"),
    ("02", "Extração de texto", "Texto do PDF ou OCR", "quando necessário"),
    ("03", "Parser estrutural", "Artigos, referências", "e datas"),
    ("04", "Regras e evidências", "Checagens objetivas", "com trechos e hashes"),
    ("05", "Kernel do Lean 4", "Prova da proposição", "quando habilitada"),
    ("06", "Painel público", "Achados, fontes", "e status da verificação"),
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
    ys = (16, 144, 272, 400, 528, 656)
    x = 34
    nodes: list[str] = []
    labels: list[str] = []
    for (num, title, line1, line2), y in zip(PIPELINE_STAGES, ys):
        nodes.append(
            f'    <rect class="pl-card" x="{x}" y="{y}" width="292" height="80" rx="12" />\n'
            f'    <rect class="pl-chip" x="{x + 16}" y="{y + 10}" width="28" height="22" rx="6" />'
        )
        labels.append(
            f'    <text class="pl-chip-num" x="{x + 30}" y="{y + 26}" text-anchor="middle">{html_escape(num)}</text>\n'
            f'    <text class="pl-title" x="{x + 52}" y="{y + 26}">{html_escape(title)}</text>\n'
            f'    <text class="pl-detail" x="{x + 16}" y="{y + 49}">\n'
            f'      <tspan x="{x + 16}" y="{y + 49}">{html_escape(line1)}</tspan>\n'
            f'      <tspan x="{x + 16}" y="{y + 68}">{html_escape(line2)}</tspan>\n'
            f"    </text>"
        )
    nodes_svg = "\n".join(nodes)
    labels_svg = "\n".join(labels)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg"\n'
        '     class="home-pipeline-svg home-pipeline-svg-mobile"\n'
        '     viewBox="0 0 360 764"\n'
        '     width="360"\n'
        '     height="764"\n'
        '     role="img"\n'
        '     aria-labelledby="pipeline-mobile-title pipeline-mobile-desc"\n'
        '     data-figure="pipeline-infographic-mobile">\n'
        '  <title id="pipeline-mobile-title">Pipeline em seis etapas do SAPL ao painel público</title>\n'
        '  <desc id="pipeline-mobile-desc">Fluxo vertical em seis etapas: 01 SAPL (PDFs e metadados da Câmara Municipal), 02 Extração de texto (texto do PDF ou OCR quando necessário), 03 Parser estrutural (artigos, referências e datas), 04 Regras e evidências (checagens objetivas com trechos e hashes), 05 Kernel do Lean 4 (prova da proposição quando habilitada) e 06 Painel público (achados, fontes e status da verificação). Uma linha tracejada à esquerda leva metadados do SAPL direto às regras e outra à direita leva achados estruturais direto ao painel sem verificação no Lean.</desc>\n'
        "  <defs>\n"
        '    <marker id="pl-mobile-arrow" markerWidth="8" markerHeight="8" refX="8" refY="4" orient="auto" markerUnits="userSpaceOnUse">\n'
        '      <path class="pl-arrow" d="M0 0 L8 4 L0 8 Z" />\n'
        "    </marker>\n"
        "  </defs>\n"
        '  <g data-layer="background">\n'
        '    <rect class="pl-bg" x="0" y="0" width="360" height="764" />\n'
        "  </g>\n"
        '  <g data-layer="connectors">\n'
        '    <path class="pl-edge" d="M180 96 V139" marker-end="url(#pl-mobile-arrow)" />\n'
        '    <path class="pl-edge" d="M180 224 V267" marker-end="url(#pl-mobile-arrow)" />\n'
        '    <path class="pl-edge" d="M180 352 V395" marker-end="url(#pl-mobile-arrow)" />\n'
        '    <path class="pl-edge" d="M180 480 V523" marker-end="url(#pl-mobile-arrow)" />\n'
        '    <path class="pl-edge" d="M180 608 V651" marker-end="url(#pl-mobile-arrow)" />\n'
        '    <path class="pl-edge pl-edge-bypass" d="M34 56 H14 V440 H29" marker-end="url(#pl-mobile-arrow)" />\n'
        '    <path class="pl-edge pl-edge-bypass" d="M326 440 H346 V696 H331" marker-end="url(#pl-mobile-arrow)" />\n'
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
    """Write a self-contained HTML dashboard and static catalog/search assets. Returns finding count."""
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
        ensure_ascii=False,
    ).replace("</", "<\\/")

    light_vars = _css_theme_vars("light", "      ")
    dark_media_vars = _css_theme_vars("dark", "        ")
    theme_color_light, theme_color_dark = THEME_TOKENS["--bg"]
    pipeline_desktop_svg = _load_pipeline_desktop_svg()
    pipeline_mobile_svg = _render_pipeline_mobile_svg()
    pipeline_example_audit_href = html_escape(_pipeline_example_audit_href(rows), quote=True)

    site_title_html = html_escape(SITE_TITLE, quote=True)
    site_name_html = html_escape(SITE_NAME, quote=True)
    site_description_html = html_escape(SITE_DESCRIPTION, quote=True)
    site_url_html = html_escape(SITE_URL, quote=True)
    social_image_url_html = html_escape(SITE_SOCIAL_IMAGE_URL, quote=True)
    social_image_alt_html = html_escape(SITE_SOCIAL_IMAGE_ALT, quote=True)
    theme_color_light_html = html_escape(theme_color_light, quote=True)
    theme_color_dark_html = html_escape(theme_color_dark, quote=True)

    html = f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{site_title_html}</title>
  <meta name="description" content="{site_description_html}" />
  <link rel="canonical" href="{site_url_html}" />
  <meta name="theme-color" media="(prefers-color-scheme: light)" content="{theme_color_light_html}" />
  <meta name="theme-color" media="(prefers-color-scheme: dark)" content="{theme_color_dark_html}" />
  <link rel="icon" href="./favicon.svg" type="image/svg+xml" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="{site_name_html}" />
  <meta property="og:locale" content="pt_BR" />
  <meta property="og:title" content="{site_title_html}" />
  <meta property="og:description" content="{site_description_html}" />
  <meta property="og:url" content="{site_url_html}" />
  <meta property="og:image" content="{social_image_url_html}" />
  <meta property="og:image:type" content="image/png" />
  <meta property="og:image:width" content="{SITE_SOCIAL_IMAGE_WIDTH}" />
  <meta property="og:image:height" content="{SITE_SOCIAL_IMAGE_HEIGHT}" />
  <meta property="og:image:alt" content="{social_image_alt_html}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{site_title_html}" />
  <meta name="twitter:description" content="{site_description_html}" />
  <meta name="twitter:image" content="{social_image_url_html}" />
  <meta name="twitter:image:alt" content="{social_image_alt_html}" />
  <style>
    :root {{
{light_vars}
      --sans: Inter, Helvetica, Arial, sans-serif;
      --mono: ui-monospace, monospace;
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
{dark_media_vars}
      }}
    }}
    * {{ box-sizing: border-box; }}
    html {{
      scroll-padding-top: 88px;
    }}
    html, body {{
      margin: 0;
      padding: 0;
      min-height: 100%;
      background-color: var(--bg);
      background-image: linear-gradient(180deg, var(--bg) 0%, var(--page-tint) 100%);
      color: var(--text);
      font-family: var(--sans);
      font-size: 13.5px;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }}
    body {{
      position: relative;
      min-height: 100vh;
    }}
    body::before {{
      content: "";
      position: absolute;
      inset: 0;
      pointer-events: none;
      z-index: 0;
      opacity: var(--paper-noise-opacity);
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
      background-repeat: repeat;
    }}
    :focus-visible {{
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }}
    .num {{
      font-family: var(--sans);
      font-variant-numeric: tabular-nums;
    }}
    .page-shell {{
      position: relative;
      z-index: 1;
      max-width: 1240px;
      margin: 0 auto;
      padding: 0 16px 40px;
      display: flex;
      flex-direction: column;
      min-height: 100vh;
    }}
    .nav-wrap {{
      position: sticky;
      top: 10px;
      z-index: 30;
      padding: 12px 0 8px;
      display: flex;
      justify-content: center;
    }}
    .nav-pill {{
      width: fit-content;
      max-width: 100%;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-pill);
      padding: 6px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: center;
      gap: 4px;
    }}
    .nav-links {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 4px;
    }}
    .nav-link {{
      background: transparent;
      border: 1px solid transparent;
      color: var(--text-secondary);
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 12px;
      border-radius: var(--radius-pill);
      font-size: 13px;
      font-weight: 500;
      white-space: nowrap;
      cursor: pointer;
      font-family: inherit;
      transition: background-color 120ms ease, border-color 120ms ease, color 120ms ease;
    }}
    .nav-link:hover {{
      background: var(--surface-hover);
      color: var(--text);
    }}
    .nav-link.active {{
      background: var(--accent-soft);
      border-color: var(--accent);
      color: var(--accent);
      font-weight: 600;
    }}
    .nav-count {{
      font-family: var(--sans);
      font-variant-numeric: tabular-nums;
      font-size: 11.5px;
      color: var(--text-muted);
    }}
    .nav-link.active .nav-count {{
      color: var(--accent);
    }}
    .content {{
      padding: 16px 0 24px;
      display: flex;
      flex-direction: column;
      gap: 24px;
      flex: 1;
      min-width: 0;
    }}
    @keyframes viewEnter {{
      from {{ opacity: 0; transform: translateY(4px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    .content.view-enter {{
      animation: viewEnter 160ms ease-out;
    }}
    .stats {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      align-items: stretch;
      gap: 16px;
    }}
    .stat {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-panel);
      padding: 16px;
      display: flex;
      flex-direction: column;
      min-width: 0;
    }}
    .stat-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }}
    .stat-label {{
      font-size: 12px;
      font-weight: 500;
      color: var(--text-muted);
    }}
    .delta {{
      font-family: var(--sans);
      font-variant-numeric: tabular-nums;
      font-size: 11.5px;
      font-weight: 600;
      padding: 2px 7px;
      border-radius: var(--radius-control);
      white-space: nowrap;
    }}
    .delta.pos {{ color: var(--pos); background: var(--pos-bg); }}
    .delta.neg {{ color: var(--neg); background: var(--neg-bg); }}
    .delta.neu {{ color: var(--text-secondary); background: var(--surface-subtle); }}
    a.delta-link {{
      display: inline-flex;
      align-items: center;
      text-decoration: underline;
      text-underline-offset: 2px;
      text-decoration-color: currentColor;
      border: 1px solid transparent;
      cursor: pointer;
      transition: border-color 120ms ease, background-color 120ms ease;
    }}
    a.delta-link.neg {{
      color: var(--neg);
      background: var(--neg-bg);
    }}
    a.delta-link:hover {{
      color: var(--neg);
      border-color: var(--neg);
      text-decoration-color: var(--neg);
    }}
    a.delta-link:focus-visible {{
      outline: 2px solid var(--accent);
      outline-offset: 2px;
      border-color: var(--neg);
    }}
    .stat-val {{
      margin-top: 8px;
      font-family: var(--sans);
      font-variant-numeric: tabular-nums;
      font-size: 24px;
      font-weight: 600;
      letter-spacing: -0.02em;
      line-height: 1.15;
      color: var(--text);
    }}
    .charts-grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      align-items: stretch;
      gap: 16px;
    }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-panel);
      overflow: hidden;
      display: flex;
      flex-direction: column;
      min-width: 0;
    }}
    #audit-findings-panel {{
      scroll-margin-top: 88px;
    }}
    #legislature-panel[hidden],
    #home-legislature-panel[hidden] {{
      display: none;
    }}
    .legislature-head-title {{
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 4px 10px;
      min-width: 0;
    }}
    .legislature-chart {{
      list-style: none;
      margin: 0;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    .legislature-bar-item {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) auto;
      gap: 6px 12px;
      align-items: baseline;
    }}
    .legislature-bar-head {{
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 4px 8px;
      min-width: 0;
    }}
    .legislature-bar-term {{
      font-size: 13px;
      font-weight: 600;
      color: var(--text);
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
    }}
    .legislature-bar-mayor {{
      font-size: 12.5px;
      color: var(--text-secondary);
      min-width: 0;
      overflow-wrap: anywhere;
    }}
    .legislature-bar-count {{
      font-size: 13px;
      font-weight: 600;
      color: var(--text);
      font-family: var(--sans);
      font-variant-numeric: tabular-nums;
      text-align: right;
      white-space: nowrap;
    }}
    .legislature-bar-track {{
      grid-column: 1 / -1;
      height: 8px;
      background: var(--surface-subtle);
      border-radius: 4px;
      overflow: hidden;
    }}
    .legislature-bar-fill {{
      height: 100%;
      background: var(--accent);
      border-radius: 4px;
    }}
    .legislature-bar-link {{
      grid-column: 1 / -1;
      display: grid;
      grid-template-columns: minmax(0, 1fr) auto;
      gap: 6px 12px;
      align-items: baseline;
      padding: 8px 10px;
      margin: -8px -10px;
      border-radius: var(--radius-control);
      border: 1px solid transparent;
      text-decoration: none;
      color: inherit;
      transition: background-color 120ms ease, border-color 120ms ease;
    }}
    .legislature-bar-link:hover {{
      background: var(--surface-hover);
      border-color: var(--border);
    }}
    .legislature-bar-link:focus-visible {{
      outline: 2px solid var(--accent);
      outline-offset: 2px;
      border-color: var(--accent);
    }}
    .legislature-bar-meta {{
      grid-column: 1 / -1;
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 4px 14px;
      font-size: 12px;
      color: var(--text-muted);
      font-variant-numeric: tabular-nums;
    }}
    .legislature-bar-item.is-unidentified {{
      margin-top: 4px;
      padding-top: 12px;
      border-top: 1px dashed var(--border);
    }}
    .legislature-bar-item.is-unidentified .legislature-bar-fill {{
      background: var(--chart-muted);
    }}
    .legislature-foot {{
      padding: 10px 16px;
      border-top: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      font-size: 12px;
      color: var(--text-muted);
    }}
    .legislature-source {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 4px 12px;
    }}
    .legislature-source a {{
      color: var(--accent);
      text-decoration: none;
    }}
    .legislature-source a:hover {{
      text-decoration: underline;
    }}
    .panel-head {{
      padding: 12px 16px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }}
    .panel-title {{
      font-size: 13.5px;
      font-weight: 600;
      color: var(--text);
    }}
    .panel-meta {{
      font-size: 12px;
      color: var(--text-muted);
      font-family: var(--sans);
      font-variant-numeric: tabular-nums;
    }}
    .panel-body {{ padding: 14px 16px; }}
    .donut-figure {{
      margin: 0;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }}
    .donut-layout {{
      display: grid;
      grid-template-columns: 152px minmax(0, 1fr);
      align-items: center;
      gap: 16px 20px;
    }}
    .donut-wrap {{
      position: relative;
      width: 152px;
      height: 152px;
      margin: 0 auto;
      flex-shrink: 0;
    }}
    .donut-svg {{
      width: 152px;
      height: 152px;
      display: block;
    }}
    .donut-center {{
      position: absolute;
      inset: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      pointer-events: none;
      padding: 18px;
    }}
    .donut-total {{
      font-family: var(--sans);
      font-variant-numeric: tabular-nums;
      font-size: 20px;
      font-weight: 600;
      line-height: 1.1;
      color: var(--text);
    }}
    .donut-total-label {{
      margin-top: 2px;
      font-size: 11px;
      color: var(--text-muted);
    }}
    .donut-legend {{
      list-style: none;
      margin: 0;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: 4px;
      min-width: 0;
    }}
    .donut-legend-item {{
      min-width: 0;
    }}
    .donut-legend-link,
    .donut-legend-static {{
      display: grid;
      grid-template-columns: 10px minmax(0, 1fr) auto auto;
      align-items: center;
      gap: 8px;
      padding: 5px 7px;
      border-radius: var(--radius-control);
      border: 1px solid transparent;
      font-size: 12.5px;
      line-height: 1.35;
      color: var(--text);
      text-decoration: none;
    }}
    .donut-legend-link {{
      transition: background-color 120ms ease, border-color 120ms ease;
    }}
    .donut-legend-link:hover {{
      background: var(--surface-hover);
      border-color: var(--border);
    }}
    .donut-legend-link:focus-visible {{
      outline: 2px solid var(--accent);
      outline-offset: 2px;
      border-color: var(--accent);
    }}
    .donut-swatch {{
      width: 10px;
      height: 10px;
      border-radius: 2px;
      flex-shrink: 0;
    }}
    .donut-label {{
      min-width: 0;
      overflow-wrap: anywhere;
    }}
    .donut-val,
    .donut-pct {{
      font-family: var(--sans);
      font-variant-numeric: tabular-nums;
      text-align: right;
      white-space: nowrap;
    }}
    .donut-val {{
      font-weight: 600;
      color: var(--text);
    }}
    .donut-pct {{
      min-width: 42px;
      font-size: 11.5px;
      color: var(--text-muted);
    }}
    .donut-tail-details {{
      border-top: 1px solid var(--border);
      padding-top: 8px;
    }}
    .donut-tail-summary {{
      cursor: pointer;
      font-size: 12px;
      font-weight: 500;
      color: var(--text-secondary);
      padding: 4px 2px;
      border-radius: var(--radius-control);
    }}
    .donut-tail-summary:hover {{
      color: var(--accent);
    }}
    .donut-tail-summary:focus-visible {{
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }}
    .donut-tail-list {{
      list-style: none;
      margin: 6px 0 0;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: 2px;
    }}
    .donut-note,
    .donut-warning {{
      margin: 0;
      font-size: 12px;
      line-height: 1.45;
    }}
    .donut-note {{
      color: var(--text-muted);
    }}
    .donut-warning {{
      color: var(--neg);
      background: var(--neg-bg);
      padding: 8px 10px;
      border-radius: var(--radius-control);
    }}
    .glossary-disclosure {{
      flex: 0 0 100%;
      min-width: 0;
      border-bottom: 1px solid var(--border);
    }}
    .glossary-summary {{
      min-height: 44px;
      padding: 14px 0;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      cursor: pointer;
      list-style: none;
      color: var(--text);
    }}
    .glossary-summary::-webkit-details-marker {{
      display: none;
    }}
    .glossary-summary-main {{
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 4px 12px;
      min-width: 0;
    }}
    .glossary-summary-title {{
      font-size: 15px;
      font-weight: 600;
      letter-spacing: -0.01em;
      color: var(--text);
    }}
    .glossary-summary-meta {{
      font-size: 12px;
      color: var(--text-muted);
      font-variant-numeric: tabular-nums;
    }}
    .glossary-summary::after {{
      content: "+";
      flex-shrink: 0;
      font-size: 18px;
      font-weight: 400;
      line-height: 1;
      color: var(--text-muted);
    }}
    .glossary-disclosure[open] > .glossary-summary::after {{
      content: "−";
    }}
    .glossary-summary:hover .glossary-summary-title {{
      color: var(--accent);
    }}
    .glossary {{
      padding: 4px 0 22px;
    }}
    .glossary-list {{
      display: flex;
      flex-direction: column;
      gap: 16px;
      margin: 0;
      padding: 0;
    }}
    .glossary-item {{
      padding-top: 16px;
      border-top: 1px solid var(--border);
    }}
    .glossary-item:first-child {{
      padding-top: 0;
      border-top: none;
    }}
    .glossary-term {{
      font-size: 14px;
      font-weight: 600;
      color: var(--text);
      line-height: 1.4;
    }}
    .glossary-desc {{
      margin: 4px 0 0;
      font-size: 13.5px;
      color: var(--text-secondary);
      line-height: 1.6;
    }}
    .glossary-empty {{
      margin: 0;
      font-size: 13.5px;
      color: var(--text-muted);
      line-height: 1.6;
    }}
    .year-panel {{ flex: 1; }}
    .year-panel-body {{
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 8px;
      min-height: 0;
    }}
    .chart-legend {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px 16px;
      font-size: 12px;
      color: var(--text-secondary);
    }}
    .chart-legend-item {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      white-space: nowrap;
    }}
    .chart-legend-item.is-unavailable {{ color: var(--text-muted); }}
    .chart-legend-swatch {{
      width: 11px;
      height: 11px;
      border-radius: 2px;
      flex-shrink: 0;
      border: 1px solid var(--border-strong);
    }}
    .chart-legend-swatch.is-hatched {{
      background-image: repeating-linear-gradient(
        -45deg,
        transparent,
        transparent 2px,
        var(--surface) 2px,
        var(--surface) 3.5px
      );
    }}
    .year-chart-wrap {{
      flex: 1;
      display: flex;
      flex-direction: column;
      min-height: 184px;
    }}
    .year-svg {{
      width: 100%;
      height: 100%;
      min-height: 184px;
      flex: 1;
      display: block;
    }}
    .year-axis-label {{
      font-family: var(--sans);
      font-variant-numeric: tabular-nums;
      font-size: 10.5px;
      fill: var(--text-muted);
    }}
    .year-group {{ outline: none; }}
    .year-group.is-filterable {{ cursor: pointer; }}
    .year-group.is-catalog-only {{ cursor: default; }}
    .year-hit {{
      fill: transparent;
      transition: fill 120ms ease, stroke 120ms ease;
    }}
    .year-bar {{ transition: fill-opacity 120ms ease; }}
    .year-group:hover .year-hit,
    .year-group:focus-visible .year-hit,
    .year-group.is-hovered .year-hit {{
      fill: var(--surface-hover);
    }}
    .year-group:focus-visible .year-hit {{
      stroke: var(--accent);
      stroke-width: 1.5;
    }}
    .year-group.is-selected .year-hit,
    .year-group.is-selected:hover .year-hit,
    .year-group.is-selected:focus-visible .year-hit {{
      fill: var(--accent-soft);
      stroke: var(--accent);
      stroke-width: 1;
    }}
    .year-group.is-dimmed .year-bar {{ fill-opacity: 0.55; }}
    .year-group:hover .year-bar,
    .year-group:focus-visible .year-bar,
    .year-group.is-hovered .year-bar,
    .year-group.is-selected .year-bar {{
      fill-opacity: 1;
    }}
    .chart-tooltip {{
      position: fixed;
      z-index: 60;
      pointer-events: none;
      min-width: 196px;
      max-width: 264px;
      padding: 10px 12px;
      border-radius: var(--radius-panel);
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--text);
      font-size: 12px;
      line-height: 1.45;
    }}
    .chart-tooltip[hidden] {{ display: none; }}
    .chart-tooltip-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 6px;
      padding-bottom: 4px;
      border-bottom: 1px solid var(--border);
      font-weight: 600;
      font-family: var(--sans);
      font-variant-numeric: tabular-nums;
    }}
    .chart-tooltip-tag {{
      font-family: var(--sans);
      font-size: 11px;
      font-weight: 600;
      color: var(--accent);
    }}
    .chart-tooltip-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-top: 3px;
    }}
    .chart-tooltip-label {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      color: var(--text-secondary);
    }}
    .chart-tooltip-val {{
      font-family: var(--sans);
      font-variant-numeric: tabular-nums;
      font-weight: 600;
      color: var(--text);
    }}
    .chart-tooltip-note {{
      margin-top: 6px;
      padding-top: 4px;
      border-top: 1px solid var(--border);
      font-size: 11px;
      color: var(--text-muted);
    }}
    .cat-controls {{
      padding: 12px 16px;
      border-bottom: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      align-items: flex-end;
      gap: 12px;
    }}
    .control-field {{
      display: flex;
      flex-direction: column;
      gap: 4px;
      min-width: 0;
      flex: 1 1 160px;
    }}
    .control-field.is-search {{
      flex: 1.6 1 220px;
    }}
    .control-field label {{
      font-size: 11.5px;
      font-weight: 600;
      color: var(--text-secondary);
    }}
    .control-field select,
    .control-field input[type="search"] {{
      width: 100%;
      height: 34px;
      padding: 0 10px;
      border: 1px solid var(--border-strong);
      border-radius: var(--radius-control);
      background: var(--surface);
      color: var(--text);
      font-family: var(--sans);
      font-size: 13px;
      transition: border-color 120ms ease, background-color 120ms ease;
    }}
    .control-field input[type="search"]::placeholder {{
      color: var(--text-muted);
    }}
    .search-input-wrap {{
      position: relative;
      width: 100%;
    }}
    .search-input-wrap input[type="search"] {{
      padding-right: 30px;
    }}
    .kbd {{
      position: absolute;
      right: 8px;
      top: 50%;
      transform: translateY(-50%);
      font-family: var(--mono);
      font-size: 10.5px;
      color: var(--text-muted);
      border: 1px solid var(--border);
      border-radius: 4px;
      padding: 0 5px;
      line-height: 18px;
      pointer-events: none;
    }}
    .toolbar {{
      padding: 10px 16px;
      border-bottom: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }}
    .chip {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 3px 9px;
      border-radius: var(--radius-control);
      border: 1px solid var(--border-strong);
      background: var(--surface-subtle);
      font-size: 12px;
      color: var(--text);
    }}
    .chip button {{
      border: none;
      background: transparent;
      color: var(--text-secondary);
      cursor: pointer;
      padding: 0 2px;
      font-size: 14px;
      line-height: 1;
    }}
    .chip button:hover {{ color: var(--accent); }}
    .btn-ghost {{
      display: inline-flex;
      align-items: center;
      text-decoration: none;
      border: 1px solid var(--border-strong);
      background: transparent;
      color: var(--text);
      border-radius: var(--radius-control);
      padding: 5px 11px;
      font-size: 12.5px;
      font-weight: 500;
      cursor: pointer;
      font-family: inherit;
      transition: background-color 120ms ease, border-color 120ms ease, color 120ms ease;
    }}
    .btn-ghost:hover {{
      background: var(--surface-hover);
      border-color: var(--accent);
      color: var(--accent);
    }}
    .btn-ghost:active {{
      background: var(--accent-soft);
    }}
    .btn-ghost:disabled {{
      opacity: 0.45;
      cursor: default;
    }}
    .btn-ghost:disabled:hover {{
      background: transparent;
      border-color: var(--border-strong);
      color: var(--text);
    }}
    .table-scroll {{ overflow-x: auto; }}
    table {{
      width: 100%;
      min-width: 760px;
      border-collapse: collapse;
      table-layout: fixed;
    }}
    th, td {{
      padding: 10px 14px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      vertical-align: top;
      overflow-wrap: break-word;
    }}
    th {{
      background: var(--surface-subtle);
      color: var(--text-secondary);
      font-size: 11.5px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      white-space: nowrap;
    }}
    th.r, td.r {{ text-align: right; }}
    th .sort-btn {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      margin: -4px -6px;
      padding: 4px 6px;
      border: 0;
      border-radius: 4px;
      background: transparent;
      color: inherit;
      font: inherit;
      text-transform: inherit;
      letter-spacing: inherit;
      cursor: pointer;
      transition: color 120ms ease, background-color 120ms ease;
    }}
    th.r .sort-btn {{
      justify-content: flex-end;
    }}
    th .sort-btn:hover {{
      color: var(--text);
      background: var(--surface-hover);
    }}
    th[aria-sort="ascending"] .sort-btn,
    th[aria-sort="descending"] .sort-btn {{
      color: var(--accent);
    }}
    .sort-ind {{
      display: inline-flex;
      flex-direction: column;
      gap: 2px;
      width: 8px;
      flex-shrink: 0;
    }}
    .sort-ind::before,
    .sort-ind::after {{
      content: "";
      display: block;
      width: 0;
      height: 0;
      border-left: 4px solid transparent;
      border-right: 4px solid transparent;
      opacity: 0.35;
      transition: opacity 120ms ease, border-color 120ms ease;
    }}
    .sort-ind::before {{
      border-bottom: 4px solid currentColor;
    }}
    .sort-ind::after {{
      border-top: 4px solid currentColor;
    }}
    th[aria-sort="ascending"] .sort-ind::before {{
      opacity: 1;
    }}
    th[aria-sort="ascending"] .sort-ind::after {{
      opacity: 0.2;
    }}
    th[aria-sort="descending"] .sort-ind::before {{
      opacity: 0.2;
    }}
    th[aria-sort="descending"] .sort-ind::after {{
      opacity: 1;
    }}
    tbody tr {{ transition: background-color 120ms ease; }}
    tbody tr:hover {{ background: var(--surface-hover); }}
    tbody tr.law-row {{ cursor: pointer; }}
    tbody tr:last-child td {{ border-bottom: none; }}
    td.empty, .findings-list .empty {{
      text-align: center;
      color: var(--text-secondary);
      padding: 24px 16px;
    }}
    .findings-list {{
      display: flex;
      flex-direction: column;
    }}
    .finding-card {{
      padding: 14px 16px;
      border-bottom: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      gap: 8px;
      transition: background-color 120ms ease;
    }}
    .finding-card:hover {{ background: var(--surface-hover); }}
    .finding-card:last-child {{ border-bottom: none; }}
    .finding-head {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px 10px;
    }}
    .finding-id {{
      font-size: 12px;
      font-weight: 600;
      color: var(--text-muted);
      white-space: nowrap;
    }}
    .finding-laws {{
      font-size: 13px;
      line-height: 1.45;
    }}
    .finding-year {{
      margin-left: auto;
      font-size: 12px;
      color: var(--text-muted);
      white-space: nowrap;
    }}
    .finding-detail {{
      margin: 0;
      font-size: 13.5px;
      line-height: 1.5;
      color: var(--text);
      overflow-wrap: break-word;
    }}
    .finding-foot {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px 10px;
      padding-top: 2px;
    }}
    .finding-foot .scope-badge {{
      margin-top: 0;
    }}
    .skeleton-line {{
      display: block;
      height: 12px;
      border-radius: var(--radius-control);
      background: var(--surface-subtle);
    }}
    .skeleton-status {{
      text-align: center;
      color: var(--text-secondary);
      font-size: 12.5px;
      padding: 12px 16px;
    }}
    .tag {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 2px 8px;
      border-radius: var(--radius-control);
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      font-size: 12px;
      color: var(--text);
      white-space: normal;
      overflow-wrap: anywhere;
    }}
    .sev-dot {{ width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }}
    .sev-high {{ background: var(--neg); }}
    .sev-med {{ background: var(--accent); }}
    .sev-low {{ background: var(--text-muted); }}
    .sev-label {{ font-weight: 600; }}
    .sev-text-high {{ color: var(--neg); }}
    .sev-text-med {{ color: var(--accent); }}
    .sev-text-low {{ color: var(--text-secondary); }}
    .tag-sep {{ color: var(--text-muted); }}
    a {{
      color: var(--text);
      text-decoration: underline;
      text-underline-offset: 2px;
      text-decoration-color: var(--border-strong);
      transition: color 120ms ease, text-decoration-color 120ms ease;
    }}
    a:hover {{
      color: var(--accent);
      text-decoration-color: var(--accent);
    }}
    abbr[title] {{
      text-decoration: underline dotted;
      text-underline-offset: 2px;
      cursor: help;
    }}
    a abbr[title] {{
      text-decoration: none;
      cursor: inherit;
    }}
    a.catalog-law-link,
    a.catalog-law-link:hover {{
      color: inherit;
      text-decoration: none;
      transition: none;
    }}
    .snippet {{
      margin-top: 4px;
      font-size: 12px;
      color: var(--text-muted);
      line-height: 1.45;
    }}
    .evidence-list {{
      margin-top: 2px;
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: 10px;
    }}
    .evidence-item {{
      min-width: 0;
      border-left: 2px solid var(--border-strong);
      padding-left: 8px;
      font-size: 12px;
      line-height: 1.45;
    }}
    .evidence-quote {{
      font-family: var(--mono);
      color: var(--text-secondary);
      white-space: pre-wrap;
      word-break: break-word;
    }}
    .evidence-meta {{
      margin-top: 2px;
      font-family: var(--mono);
      font-size: 11px;
      color: var(--text-muted);
    }}
    .evidence-actions {{
      margin-top: 4px;
    }}
    .evidence-link {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      font-size: 11.5px;
      font-weight: 500;
      color: var(--accent);
      text-decoration: underline;
      text-underline-offset: 2px;
    }}
    .evidence-link:hover {{
      color: var(--text);
    }}
    .route-status {{
      color: var(--accent);
      background: var(--accent-soft);
    }}
    .table-foot {{
      padding: 10px 16px;
      border-top: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      font-size: 12.5px;
      color: var(--text-secondary);
    }}
    .badge {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 2px 8px;
      border-radius: var(--radius-control);
      font-size: 11.5px;
      font-weight: 500;
      white-space: normal;
      overflow-wrap: anywhere;
    }}
    .badge.ok {{ color: var(--pos); background: var(--pos-bg); }}
    .badge.warn {{ color: var(--warn); background: var(--warn-bg); }}
    .badge.rev {{ color: var(--neg); background: var(--neg-bg); }}
    .badge.muted {{ color: var(--text-secondary); background: var(--surface-subtle); }}
    .finding-quality-warning {{
      margin-top: 8px;
      padding: 8px 11px;
      border-radius: var(--radius-control);
      border: 1px solid var(--border);
      border-left: 3px solid var(--neg);
      background: var(--neg-bg);
      color: var(--text);
      font-size: 12px;
      line-height: 1.45;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px 10px;
    }}
    .finding-quality-text {{ color: var(--text-secondary); flex: 1 1 260px; }}
    .finding-quality-links {{ display: inline-flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
    .finding-quality-links a {{ font-weight: 600; color: var(--neg); }}
    .modal-quality {{
      flex: 0 0 auto;
      padding: 10px 16px;
      border-bottom: 1px solid var(--border);
      background: var(--surface-subtle);
      font-size: 12px;
      line-height: 1.45;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    .modal-quality[hidden] {{ display: none; }}
    .modal-quality.is-low {{ background: var(--neg-bg); border-left: 3px solid var(--neg); }}
    .modal-quality.is-med {{ background: var(--warn-bg); border-left: 3px solid var(--warn); }}
    .modal-quality-head {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }}
    .modal-quality-label {{ font-weight: 600; color: var(--text); }}
    .modal-quality-desc {{ color: var(--text-secondary); }}
    .modal-quality-reasons {{
      margin: 0;
      padding-left: 18px;
      color: var(--text-secondary);
      font-size: 11.5px;
    }}
    .modal-quality-links {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      font-size: 11.5px;
    }}
    .modal-quality-links a {{ font-weight: 600; }}
    .ev-wrap {{ margin-top: 5px; display: flex; flex-direction: column; align-items: flex-start; gap: 3px; }}
    .ev-badge {{ white-space: normal; line-height: 1.3; }}
    .ev-desc {{ font-size: 11px; color: var(--text-muted); line-height: 1.35; }}
    .evidence-note {{
      padding: 8px 14px;
      border-bottom: 1px solid var(--border);
      background: var(--surface-subtle);
      font-size: 11.5px;
      color: var(--text-secondary);
      line-height: 1.45;
    }}
    .badge-btn {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      border: 1px solid var(--border-strong);
      background: transparent;
      color: var(--text);
      border-radius: var(--radius-control);
      padding: 3px 9px;
      font-size: 12px;
      font-family: var(--sans);
      font-variant-numeric: tabular-nums;
      text-decoration: none;
      cursor: pointer;
      white-space: nowrap;
      transition: background-color 120ms ease, border-color 120ms ease, color 120ms ease;
    }}
    .badge-btn:hover {{
      background: var(--surface-hover);
      border-color: var(--accent);
      color: var(--accent);
    }}
    dialog.law-modal {{
      width: min(860px, 94vw);
      max-height: 86vh;
      padding: 0;
      border: 1px solid var(--border-strong);
      border-radius: var(--radius-panel);
      background: var(--surface);
      color: var(--text);
      overflow: hidden;
    }}
    dialog.law-modal[open] {{
      display: flex;
      flex-direction: column;
    }}
    dialog.law-modal::backdrop {{ background: var(--backdrop); }}
    .modal-head {{
      padding: 14px 16px;
      border-bottom: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      align-items: flex-start;
      justify-content: space-between;
      gap: 12px;
      flex: 0 0 auto;
    }}
    .modal-head-info {{ min-width: 0; flex: 1 1 260px; }}
    .modal-actions {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }}
    .modal-title {{ font-size: 15px; font-weight: 600; color: var(--text); }}
    .modal-sub {{ font-size: 12.5px; color: var(--text-secondary); margin-top: 3px; }}
    .modal-findings {{
      flex: 0 0 auto;
      padding: 10px 16px;
      border-bottom: 1px solid var(--border);
      background: var(--surface-subtle);
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}
    .modal-findings[hidden] {{ display: none; }}
    .modal-findings-head {{
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      justify-content: space-between;
      gap: 8px;
      font-size: 12px;
    }}
    .modal-findings-title {{
      font-weight: 600;
      color: var(--text);
    }}
    .modal-status {{
      font-size: 11.5px;
      color: var(--text-secondary);
    }}
    .modal-jump-list {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin: 0;
      padding: 0;
      list-style: none;
      max-height: 112px;
      overflow-y: auto;
    }}
    .modal-jump-list[hidden] {{ display: none; }}
    .jump-item {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 9px;
      border: 1px solid var(--border-strong);
      border-radius: var(--radius-control);
      background: var(--surface);
      color: var(--text);
      font-family: var(--sans);
      font-size: 11.5px;
      line-height: 1.3;
      cursor: pointer;
      transition: background-color 120ms ease, border-color 120ms ease, color 120ms ease;
    }}
    .jump-item:hover {{
      background: var(--surface-hover);
      border-color: var(--accent);
    }}
    .jump-item.is-selected {{
      background: var(--mark-finding-selected-bg);
      border-color: var(--accent);
      color: var(--text);
      font-weight: 600;
    }}
    .jump-item:focus-visible {{
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }}
    .jump-id {{
      font-family: var(--mono);
      font-weight: 600;
    }}
    .jump-meta {{
      color: var(--text-secondary);
    }}
    .modal-body {{
      flex: 1 1 auto;
      min-height: 0;
      padding: 16px;
      overflow-y: auto;
      white-space: pre-wrap;
      font-family: var(--mono);
      font-size: 12.5px;
      line-height: 1.6;
      color: var(--text-secondary);
    }}
    .modal-body mark {{
      background: var(--mark-search-bg);
      color: var(--text);
      padding: 0;
      border-radius: 2px;
      text-decoration: underline;
      text-decoration-color: var(--mark-search-underline);
      text-decoration-thickness: 1.5px;
      text-underline-offset: 2px;
    }}
    .modal-body mark.law-mark-finding {{
      background: var(--mark-finding-bg);
      text-decoration-color: var(--mark-finding-underline);
    }}
    .modal-body mark.law-mark-finding.law-mark-search {{
      background: var(--mark-finding-bg);
      text-decoration-style: double;
      text-decoration-color: var(--mark-search-underline);
    }}
    .modal-body mark.law-mark.is-selected {{
      background: var(--mark-finding-selected-bg);
      text-decoration-color: var(--accent);
      text-decoration-thickness: 2px;
    }}
    .modal-body mark.law-mark:focus {{
      outline: 2px solid var(--accent);
      outline-offset: 1px;
    }}
    #view-home {{
      gap: 40px;
      padding: 24px 0 40px;
    }}
    .home-intro {{
      display: flex;
      flex-direction: column;
      gap: 24px;
    }}
    .home-hero {{
      padding: 24px 0 0;
    }}
    .home-hero h1 {{
      margin: 0;
      font-size: clamp(32px, 5vw, 60px);
      font-weight: 600;
      letter-spacing: -0.03em;
      line-height: 1.08;
      color: var(--text);
    }}
    .home-lead {{
      margin: 16px 0 0;
      font-size: clamp(15px, 1.4vw, 18px);
      line-height: 1.6;
      color: var(--text-secondary);
    }}
    .home-actions {{
      margin-top: 24px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 12px;
    }}
    .btn-primary, .btn-secondary {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      min-height: 44px;
      padding: 10px 20px;
      border-radius: var(--radius-control);
      font-size: 14px;
      text-decoration: none;
      background: transparent;
      transition: background-color 120ms ease, border-color 120ms ease, color 120ms ease, opacity 120ms ease;
    }}
    .btn-primary {{
      background: var(--accent);
      border: 1px solid var(--accent);
      color: var(--surface);
      font-weight: 600;
    }}
    .btn-primary:hover {{
      opacity: 0.9;
      color: var(--surface);
    }}
    .btn-secondary {{
      border: 1px solid var(--border-strong);
      color: var(--text);
      font-weight: 500;
    }}
    .btn-secondary:hover {{
      background: var(--surface-hover);
      border-color: var(--accent);
      color: var(--accent);
    }}
    #home-stats {{
      padding: 0;
      gap: 16px;
    }}
    #home-stats .stat-head {{
      flex-wrap: wrap;
      gap: 4px 8px;
    }}
    #home-stats .stat-val {{
      margin-top: 10px;
      font-size: clamp(26px, 2.8vw, 34px);
      letter-spacing: -0.025em;
    }}
    #home-stats a.delta-link:hover,
    #home-stats a.delta-link:focus-visible {{
      border-color: transparent;
    }}
    #home-legislature-panel,
    .home-editorial,
    .home-method-item {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-panel);
    }}
    #home-legislature-panel {{
      display: flex;
      flex-direction: column;
      gap: 12px;
      padding: 24px;
      min-width: 0;
    }}
    #home-legislature-panel .panel-head {{
      padding: 0;
      border-bottom: none;
    }}
    #home-legislature-panel .panel-title {{
      margin: 0;
      font-size: 20px;
      font-weight: 600;
      letter-spacing: -0.02em;
    }}
    #home-legislature-panel .evidence-note {{
      padding: 0;
      border-bottom: none;
      background: transparent;
      font-size: 12.5px;
      color: var(--text-muted);
    }}
    #home-legislature-panel .panel-body {{
      padding: 0;
    }}
    #home-legislature-panel .legislature-foot {{
      padding: 0;
      border-top: none;
    }}
    #home-legislature-audit-link {{
      min-height: 44px;
      padding: 0;
      border: none;
      background: transparent;
      color: var(--accent);
      font-size: 13px;
      font-weight: 500;
      text-decoration: underline;
      text-underline-offset: 2px;
    }}
    #home-legislature-audit-link:hover,
    #home-legislature-audit-link:active {{
      background: transparent;
      color: var(--accent);
      opacity: 0.85;
    }}
    .home-editorial {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 24px;
      padding: 24px;
    }}
    .home-story {{
      display: flex;
      flex-direction: column;
      gap: 8px;
      padding: 0;
      min-width: 0;
    }}
    .home-story h2 {{
      margin: 0;
      font-size: 18px;
      font-weight: 600;
      letter-spacing: -0.015em;
      line-height: 1.3;
      color: var(--text);
    }}
    .home-story-body {{
      min-width: 0;
    }}
    .home-story-body p {{
      margin: 0;
      font-size: 15px;
      line-height: 1.68;
      color: var(--text-secondary);
    }}
    .home-story-body p + p {{ margin-top: 12px; }}
    .home-story-body .home-disclaimer {{
      font-size: 13.5px;
      color: var(--text-muted);
    }}
    .home-pipeline {{
      display: flex;
      flex-direction: column;
      gap: 16px;
      min-width: 0;
    }}
    .home-pipeline-panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-panel);
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 16px;
      min-width: 0;
      container-type: inline-size;
      container-name: home-pipeline;
    }}
    .home-pipeline-figure {{
      margin: 0;
      display: flex;
      flex-direction: column;
      gap: 10px;
      min-width: 0;
    }}
    .home-pipeline-svg {{
      display: block;
      width: 100%;
      height: auto;
      border-radius: var(--radius-control);
    }}
    .home-pipeline-svg-desktop {{
      display: none;
    }}
    .home-pipeline-svg-mobile {{
      display: block;
    }}
    @container home-pipeline (min-width: 700px) {{
      .home-pipeline-svg-desktop {{
        display: block;
      }}
      .home-pipeline-svg-mobile {{
        display: none;
      }}
    }}
    .pl-bg {{
      fill: var(--bg);
    }}
    .pl-card {{
      fill: var(--surface);
      stroke: var(--border-strong);
      stroke-width: 1.5;
    }}
    .pl-chip {{
      fill: var(--accent-soft);
    }}
    .pl-chip-num {{
      fill: var(--accent);
      font-family: var(--sans);
      font-size: 14px;
      font-weight: 600;
    }}
    .pl-title {{
      fill: var(--text);
      font-family: var(--sans);
      font-size: 18px;
      font-weight: 600;
    }}
    .pl-detail {{
      fill: var(--text-secondary);
      font-family: var(--sans);
      font-size: 16px;
      font-weight: 400;
    }}
    .pl-edge {{
      fill: none;
      stroke: var(--accent);
      stroke-width: 2;
      stroke-linecap: round;
      stroke-linejoin: round;
    }}
    .pl-edge-bypass {{
      stroke-dasharray: 6 4;
    }}
    .pl-arrow {{
      fill: var(--accent);
    }}
    .pl-bypass-label {{
      fill: var(--accent);
      font-family: var(--sans);
      font-size: 13px;
      font-weight: 600;
    }}
    .home-pipeline-caption {{
      margin: 0;
      font-size: 13.5px;
      line-height: 1.55;
      color: var(--text-secondary);
    }}
    .home-pipeline-caveat {{
      margin: 0;
      font-size: 14px;
      line-height: 1.6;
      color: var(--text-secondary);
    }}
    .home-pipeline-example {{
      background: var(--surface-subtle);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: var(--radius-control);
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 6px;
      font-size: 14px;
      line-height: 1.55;
    }}
    .home-pipeline-example p {{
      margin: 0;
      overflow-wrap: break-word;
    }}
    .home-pipeline-example code {{
      font-family: var(--mono);
      font-size: 13px;
      color: var(--text);
      background: var(--surface);
      padding: 1px 5px;
      border-radius: 4px;
      overflow-wrap: anywhere;
    }}
    .home-pipeline-links {{
      margin-top: 6px;
      display: flex;
      flex-wrap: wrap;
      gap: 12px 20px;
    }}
    .home-pipeline-links a {{
      color: var(--accent);
      font-size: 13.5px;
      font-weight: 500;
      text-decoration: underline;
      text-underline-offset: 2px;
    }}
    .home-explanations {{
      padding-top: 0;
    }}
    .home-section-title {{
      margin: 0;
      font-size: 20px;
      font-weight: 600;
      letter-spacing: -0.02em;
      color: var(--text);
    }}
    .home-method {{
      margin-top: 16px;
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
      font-size: 14px;
      color: var(--text-secondary);
      line-height: 1.65;
    }}
    .home-method-item {{
      padding: 20px;
      min-width: 0;
    }}
    .home-method h3 {{
      margin: 0 0 8px;
      font-size: 15px;
      font-weight: 600;
      line-height: 1.35;
      color: var(--text);
      overflow-wrap: break-word;
    }}
    .home-method p {{
      margin: 0;
      overflow-wrap: break-word;
    }}
    .home-method a {{
      color: var(--accent);
      text-decoration: underline;
      text-underline-offset: 2px;
    }}
    .home-method code {{
      font-family: var(--mono);
      font-size: 12px;
      color: var(--text);
      background: var(--surface-subtle);
      padding: 1px 5px;
      border-radius: 4px;
      overflow-wrap: anywhere;
    }}
    .site-foot {{
      margin-top: auto;
      padding: 16px 4px 0;
      border-top: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px 16px;
      font-size: 12px;
      color: var(--text-muted);
    }}
    @media (max-width: 960px) {{
      .stats {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .charts-grid {{ grid-template-columns: minmax(0, 1fr); }}
      .year-svg {{ height: 200px; }}
    }}
    @media (max-width: 760px) {{
      .home-editorial,
      .home-method {{
        grid-template-columns: minmax(0, 1fr);
      }}
    }}
    @media (max-width: 640px) {{
      #view-home {{ gap: 32px; padding-top: 12px; }}
      .home-hero {{ padding: 16px 0 0; }}
      #home-legislature-panel,
      .home-editorial,
      .home-method-item {{
        padding: 16px;
      }}
      .home-pipeline-panel {{
        padding: 12px;
      }}
      .nav-wrap {{
        top: 8px;
        padding: 8px 0 6px;
      }}
      .nav-pill {{
        width: 100%;
        border-radius: var(--radius-panel);
        padding: 5px;
      }}
      .nav-links {{
        width: 100%;
        display: flex;
        flex-wrap: wrap;
        gap: 4px;
      }}
      .nav-link {{
        flex: 1 1 calc(50% - 4px);
        justify-content: center;
        min-height: 44px;
        padding: 6px 10px;
        font-size: 12.5px;
        gap: 4px;
      }}
      .nav-link:focus-visible {{
        outline-offset: -2px;
      }}
      .donut-layout {{
        grid-template-columns: minmax(0, 1fr);
      }}
    }}
    @media (max-width: 480px) {{
      .page-shell {{ padding: 0 10px 32px; }}
      .stats {{ grid-template-columns: minmax(0, 1fr); }}
      .legislature-foot {{
        padding: 10px 12px;
      }}
    }}
    @media (max-width: 360px) {{
      .nav-link {{
        padding: 6px 8px;
        font-size: 12px;
      }}
      .nav-count {{
        font-size: 11px;
      }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      *, *::before, *::after {{
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
      }}
    }}
  </style>
</head>
<body>
  <div class="page-shell">
    <header class="nav-wrap">
      <nav class="nav-pill" aria-label="Navegação principal">
        <div class="nav-links">
          <button class="nav-link active" id="tab-home" type="button" aria-current="page">
            <span>Início</span>
          </button>
          <button class="nav-link" id="tab-audit" type="button">
            <span>Auditoria</span>
          </button>
          <button class="nav-link" id="tab-findings" type="button">
            <span>Achados</span><span class="nav-count" id="tab-findings-count"></span>
          </button>
          <button class="nav-link" id="tab-catalog" type="button" style="display:none">
            <span>Catálogo de leis</span><span class="nav-count" id="tab-catalog-count"></span>
          </button>
        </div>
      </nav>
    </header>

    <main class="content" id="view-home">
      <div class="home-intro">
        <section class="home-hero">
          <h1>Auditoria da legislação de Marechal Cândido Rondon</h1>
          <p class="home-lead">
            Pesquise as leis públicas da Câmara Municipal e consulte inconsistências objetivas
            verificadas automaticamente nos textos oficiais.
          </p>
          <div class="home-actions">
            <a class="btn-primary" id="home-cta-findings" href="#achados">Ver achados</a>
            <a class="btn-secondary" id="home-cta-catalog" href="#catalogo" style="display:none">Explorar catálogo de leis</a>
          </div>
        </section>

        <section class="stats" id="home-stats" aria-label="Resumo do acervo"></section>
      </div>

      <section class="home-legislature" id="home-legislature-panel" aria-labelledby="home-legislature-title" hidden>
        <div class="panel-head">
          <div class="legislature-head-title">
            <h2 class="panel-title" id="home-legislature-title">Achados por legislatura</h2>
            <span class="panel-meta" id="home-legislature-meta"></span>
          </div>
        </div>
        <div class="evidence-note">
          Achados da auditoria agrupados pela data da norma. Os números não indicam autoria nem responsabilidade.
        </div>
        <div class="panel-body">
          <ol class="legislature-chart" id="home-legislature-chart" aria-label="Top 3 legislaturas por total de achados"></ol>
        </div>
        <div class="legislature-foot">
          <div class="legislature-source" id="home-legislature-source"></div>
          <a class="btn-ghost" id="home-legislature-audit-link" href="#auditoria">Ver detalhes na auditoria</a>
        </div>
      </section>

      <section class="home-editorial" id="home-about" aria-label="Sobre o projeto">
        <article class="home-story">
          <h2>O que este projeto faz</h2>
          <div class="home-story-body">
            <p>
              Coleta as leis públicas do <a href="{SAPL_URL}" target="_blank" rel="noopener noreferrer"><abbr title="Sistema de Apoio ao Processo Legislativo">SAPL</abbr></a> da Câmara, extrai o texto para consulta aberta e confere
              regras objetivas (datas impossíveis, artigos duplicados, somas orçamentárias erradas e
              citações a leis revogadas) usando <a href="{LEAN_URL}" target="_blank" rel="noopener noreferrer"><i>Lean 4</i></a>.
            </p>
          </div>
        </article>

        <article class="home-story">
          <h2>O que é Lean?</h2>
          <div class="home-story-body">
            <p>
              Lean é um assistente de provas que confere demonstrações lógicas passo a passo, sem
              aceitar atalhos.
            </p>
          </div>
        </article>

        <article class="home-story">
          <h2>O que é um achado?</h2>
          <div class="home-story-body">
            <p>
              É uma inconsistência objetiva encontrada no texto ou no cadastro de uma lei, como citar
              uma norma já revogada ou repetir o número de um artigo.
            </p>
            <p class="home-disclaimer">
              Um achado não decide se uma lei é válida ou inválida e não substitui decisão judicial
              nem parecer jurídico oficial.
            </p>
          </div>
        </article>
      </section>

      <section class="home-pipeline" id="home-pipeline" aria-labelledby="home-pipeline-title">
        <h2 class="home-section-title" id="home-pipeline-title">Como o pipeline funciona</h2>
        <div class="home-pipeline-panel">
          <figure class="home-pipeline-figure">
            {pipeline_desktop_svg}
            {pipeline_mobile_svg}
            <figcaption class="home-pipeline-caption">
              As linhas tracejadas mostram caminhos sem extração de PDF ou sem verificação no Lean.
            </figcaption>
          </figure>
          <p class="home-pipeline-caveat">
            O Lean verifica a proposição codificada. A conferência do <abbr title="Portable Document Format">PDF</abbr>,
            do <abbr title="Reconhecimento Óptico de Caracteres">OCR</abbr> e dos metadados exige consulta à fonte.
          </p>
          <div class="home-pipeline-example">
            <p><strong>Exemplo real</strong> · LO 2157/1989 · linha 145 do texto extraído</p>
            <p>Trecho: <code>31 de novembro de 1989</code></p>
            <p>Proposição: novembro não tem dia 31.</p>
            <div class="home-pipeline-links">
              <a href="https://sapl.marechalcandidorondon.pr.leg.br/norma/12952" target="_blank" rel="noopener noreferrer">Consultar norma no SAPL</a>
              <a id="home-pipeline-audit-link" href="{pipeline_example_audit_href}">Ver achados na auditoria</a>
            </div>
          </div>
        </div>
      </section>

      <section class="home-explanations" id="home-explanations" aria-labelledby="home-method-title">
        <h2 class="home-section-title" id="home-method-title">Padrão legislativo e verificação formal</h2>
        <div class="home-method">
          <div class="home-method-item">
            <h3>Padrão (<abbr title="Lei Complementar">LC</abbr> 95/1998, LC 107/2001 e LexML <abbr title="Uniform Resource Name">URN</abbr>)</h3>
            <p>
              As normas federais <cite>Lei Complementar nº 95/1998</cite> e
              <cite>Lei Complementar nº 107/2001</cite> definem como leis brasileiras devem
              ser escritas, numeradas e revogadas. Cada norma recebe um código padronizado
              (LexML URN) para organizar as referências.
            </p>
          </div>
          <div class="home-method-item">
            <h3>Proposição em Lean (<code>decide +kernel</code>)</h3>
            <p>
              As proposições codificadas em Lean 4 usam <code>decide +kernel</code> sem etapas
              puladas (<code>0 sorry</code>): parte decodifica o trecho exato no kernel e as demais
              checam a regra sobre os valores extraídos do SAPL. Quando disponíveis no artefato, o
              painel exibe o trecho estruturado e o hash SHA-256 da fonte na aba Achados.
              <a href="{REPO_URL}" target="_blank" rel="noopener noreferrer">Ver provas em Lean 4.36</a>
            </p>
          </div>
        </div>
      </section>
    </main>

    <main class="content" id="view-audit" style="display:none">
      <section class="panel year-panel">
        <div class="panel-head">
          <span class="panel-title">Leis publicadas e achados por ano</span>
          <span class="panel-meta" id="year-meta"></span>
        </div>
        <div class="panel-body year-panel-body">
          <div class="chart-legend" id="year-legend" aria-label="Legenda do gráfico"></div>
          <div class="year-chart-wrap">
            <svg class="year-svg" id="year-chart" role="img" aria-label="Leis publicadas e achados por ano"></svg>
          </div>
        </div>
      </section>

      <section class="charts-grid">
        <div class="panel">
          <div class="panel-head">
            <span class="panel-title">Distribuição por categoria</span>
            <span class="panel-meta" id="cat-meta"></span>
          </div>
          <div class="panel-body" id="cat-chart"></div>
        </div>

        <div class="panel">
          <div class="panel-head">
            <span class="panel-title">Extração de texto</span>
            <span class="panel-meta" id="extraction-meta"></span>
          </div>
          <div class="panel-body" id="extraction-chart"></div>
        </div>
      </section>

      <section class="panel" id="legislature-panel" aria-labelledby="legislature-title" hidden>
        <div class="panel-head">
          <span class="panel-title" id="legislature-title">Achados por legislatura</span>
          <span class="panel-meta" id="legislature-meta"></span>
        </div>
        <div class="evidence-note">
          Achados da auditoria agrupados pela data da norma. Os números não indicam autoria nem responsabilidade. Uma mesma norma pode ter múltiplos achados. “Com texto extraído” mostra quantas normas do catálogo têm texto que o sistema conseguiu extrair para a auditoria. Normas sem PDF disponível ou com PDF ilegível ficam fora dessa contagem.
        </div>
        <div class="panel-body">
          <ol class="legislature-chart" id="legislature-chart" aria-label="Achados da auditoria por legislatura"></ol>
        </div>
        <div class="legislature-foot">
          <div class="legislature-source" id="legislature-source"></div>
        </div>
      </section>
    </main>

    <main class="content" id="view-findings" style="display:none">
      <section class="panel" id="audit-findings-panel">
        <div class="panel-head">
          <span class="panel-title" id="findings-heading" tabindex="-1">Achados</span>
          <span class="panel-meta" id="match-count" aria-live="polite"></span>
        </div>
        <div class="evidence-note">
          A auditoria aplica regras aos dados extraídos. Os selos indicam extração, verificação de uma proposição pelo Lean ou falta de registro. Nenhum selo garante a fidelidade do <abbr title="Portable Document Format">PDF</abbr>, <abbr title="Reconhecimento Óptico de Caracteres">OCR</abbr> ou dos metadados do <abbr title="Sistema de Apoio ao Processo Legislativo">SAPL</abbr>.
        </div>
        <div class="cat-controls" id="audit-controls">
          <div class="control-field">
            <label for="audit-cat">Categoria</label>
            <select id="audit-cat">
              <option value="">Todas as categorias</option>
            </select>
          </div>
          <div class="control-field">
            <label for="audit-sev">Severidade</label>
            <select id="audit-sev">
              <option value="">Todas as severidades</option>
            </select>
          </div>
          <div class="control-field" id="audit-leg-field" hidden>
            <label for="audit-leg">Legislatura</label>
            <select id="audit-leg">
              <option value="0">Todas as legislaturas</option>
            </select>
          </div>
          <div class="control-field">
            <label for="audit-tipo">Tipo de norma</label>
            <select id="audit-tipo">
              <option value="">Todos os tipos</option>
            </select>
          </div>
          <div class="control-field">
            <label for="audit-ano">Ano</label>
            <select id="audit-ano">
              <option value="0">Todos os anos</option>
            </select>
          </div>
          <div class="control-field">
            <label for="audit-sort">Ordenar por</label>
            <select id="audit-sort">
              <option value="">Ordem padrão</option>
              <option value="sev:desc">Severidade: críticos primeiro</option>
              <option value="sev:asc">Severidade: baixos primeiro</option>
              <option value="norma:asc">Norma de origem: crescente</option>
              <option value="norma:desc">Norma de origem: decrescente</option>
              <option value="ano:desc">Ano: mais recentes</option>
              <option value="ano:asc">Ano: mais antigos</option>
              <option value="cat:asc">Categoria: A–Z</option>
              <option value="cat:desc">Categoria: Z–A</option>
            </select>
          </div>
          <div class="control-field is-search">
            <label for="q">Buscar achados</label>
            <div class="search-input-wrap">
              <input id="q" type="search" placeholder="Norma, detalhe, trecho, teorema..." />
              <span class="kbd" aria-hidden="true">/</span>
            </div>
          </div>
        </div>
        <div class="toolbar" id="active-filters" style="display:none"></div>
        <div class="evidence-note route-status" id="audit-route-status" role="status" aria-live="polite" hidden></div>
        <div class="findings-list" id="tbody"></div>
        <div class="table-foot">
          <span class="num" id="page-info"></span>
          <div style="display:flex;gap:8px">
            <button class="btn-ghost" id="prev-btn" type="button">Anterior</button>
            <button class="btn-ghost" id="next-btn" type="button">Próxima</button>
          </div>
        </div>
      </section>
    </main>

    <main class="content" id="view-catalog" style="display:none">
      <section class="panel">
        <div class="panel-head">
          <span class="panel-title">Catálogo de leis</span>
          <span class="panel-meta" id="cat-law-meta" aria-live="polite"></span>
        </div>
        <div class="cat-controls" id="catalog-controls">
          <div class="control-field">
            <label for="law-tema">Tema</label>
            <select id="law-tema">
              <option value="">Todos os temas</option>
            </select>
          </div>
          <div class="control-field">
            <label for="law-tipo">Tipo de norma</label>
            <select id="law-tipo">
              <option value="">Todos os tipos</option>
              <option value="LO">Lei Ordinária (LO)</option>
              <option value="LC">Lei Complementar (LC)</option>
              <option value="LOM">Lei Orgânica (LOM)</option>
              <option value="ELO">Emenda à Lei Orgânica (ELO)</option>
            </select>
          </div>
          <div class="control-field">
            <label for="law-ano">Ano</label>
            <select id="law-ano">
              <option value="0">Todos os anos</option>
            </select>
          </div>
          <div class="control-field">
            <label for="law-status">Situação</label>
            <select id="law-status">
              <option value="">Todas as situações</option>
              <option value="vigente">Em vigor</option>
              <option value="revogada">Revogadas</option>
              <option value="achados">Com achados</option>
              <option value="sem_texto">Sem texto extraído</option>
            </select>
          </div>
          <div class="control-field">
            <label for="law-qualidade">Qualidade do texto</label>
            <select id="law-qualidade">
              <option value="">Todas</option>
              <option value="alta">Alta (90-100)</option>
              <option value="media">Média (75-89)</option>
              <option value="baixa">Baixa (&lt; 75)</option>
              <option value="sem_texto">Sem texto</option>
            </select>
          </div>
          <div class="control-field">
            <label for="law-sort">Ordenar por</label>
            <select id="law-sort">
              <option value="">Ordem padrão</option>
              <option value="achados:desc">Achados: mais primeiro</option>
              <option value="achados:asc">Achados: menos primeiro</option>
              <option value="data:desc">Data: mais recentes</option>
              <option value="data:asc">Data: mais antigas</option>
              <option value="norma:asc">Norma: A–Z / crescente</option>
              <option value="norma:desc">Norma: Z–A / decrescente</option>
            </select>
          </div>
          <div class="control-field is-search">
            <label for="law-q">Buscar leis</label>
            <div class="search-input-wrap">
              <input id="law-q" type="search" placeholder="Número, ementa ou texto integral..." />
              <span class="kbd" aria-hidden="true">/</span>
            </div>
          </div>
        </div>
        <div class="table-scroll" id="catalog-results" aria-busy="false">
          <table>
            <colgroup>
              <col style="width:130px" />
              <col style="width:108px" />
              <col />
              <col style="width:105px" />
              <col style="width:132px" />
              <col style="width:112px" />
            </colgroup>
            <thead>
              <tr>
                <th scope="col" id="cat-th-norma" aria-sort="none">
                  <button class="sort-btn" id="cat-sort-norma" type="button" data-sort-key="norma">
                    <span>Norma</span>
                    <span class="sort-ind" aria-hidden="true"></span>
                  </button>
                </th>
                <th scope="col" id="cat-th-data" aria-sort="none">
                  <button class="sort-btn" id="cat-sort-data" type="button" data-sort-key="data">
                    <span>Data</span>
                    <span class="sort-ind" aria-hidden="true"></span>
                  </button>
                </th>
                <th scope="col">Ementa</th>
                <th scope="col">Situação</th>
                <th scope="col">Qualidade do texto</th>
                <th scope="col" class="r" id="cat-th-achados" aria-sort="none">
                  <button class="sort-btn" id="cat-sort-achados" type="button" data-sort-key="achados">
                    <span>Achados</span>
                    <span class="sort-ind" aria-hidden="true"></span>
                  </button>
                </th>
              </tr>
            </thead>
            <tbody id="law-tbody"></tbody>
          </table>
        </div>
        <div class="table-foot">
          <span class="num" id="law-page-info"></span>
          <div style="display:flex;gap:8px">
            <button class="btn-ghost" id="law-prev-btn" type="button">Anterior</button>
            <button class="btn-ghost" id="law-next-btn" type="button">Próxima</button>
          </div>
        </div>
      </section>
    </main>

    <footer class="site-foot">
      <details class="glossary-disclosure">
        <summary class="glossary-summary">
          <span class="glossary-summary-main">
            <span class="glossary-summary-title">O que significa cada categoria</span>
            <span class="glossary-summary-meta"><span id="glossary-count"></span><cite><abbr title="Lei Complementar">LC</abbr> 95/1998</cite> · <cite>LC 107/2001</cite></span>
          </span>
        </summary>
        <div class="glossary" id="glossary"></div>
      </details>
      <span>Fonte: <a href="{SAPL_URL}" target="_blank" rel="noopener noreferrer"><abbr title="Sistema de Apoio ao Processo Legislativo">SAPL</abbr> da Câmara Municipal</a></span>
      <span>Código: <a href="{REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub</a></span>
    </footer>
  </div>

  <div class="chart-tooltip" id="year-tooltip" role="tooltip" hidden></div>

  <dialog class="law-modal" id="law-modal" aria-labelledby="modal-title" aria-describedby="modal-sub">
    <div class="modal-head">
      <div class="modal-head-info">
        <div class="modal-title" id="modal-title"></div>
        <div class="modal-sub" id="modal-sub"></div>
      </div>
      <div class="modal-actions">
        <a class="badge-btn" id="modal-achados" style="display:none"></a>
        <a class="badge-btn" id="modal-sapl" href="#" target="_blank" rel="noopener noreferrer" aria-label="Abrir norma no SAPL (Sistema de Apoio ao Processo Legislativo)" title="Sistema de Apoio ao Processo Legislativo">SAPL</a>
        <a class="badge-btn" id="modal-pdf" href="#" target="_blank" rel="noopener noreferrer" aria-label="Abrir documento oficial em PDF" title="Documento oficial em PDF">PDF</a>
        <button class="btn-ghost" id="modal-close" type="button">Fechar</button>
      </div>
    </div>
    <div class="modal-quality" id="modal-quality" hidden></div>
    <div class="modal-findings" id="modal-findings" hidden>
      <div class="modal-findings-head">
        <span class="modal-findings-title" id="modal-findings-title"></span>
        <span class="modal-status" id="modal-status" role="status" aria-live="polite"></span>
      </div>
      <ul class="modal-jump-list" id="modal-jump-list" aria-label="Trechos de achados nesta norma"></ul>
    </div>
    <div class="modal-body" id="modal-body" aria-busy="false">Carregando...</div>
  </dialog>

  <script id="law-data" type="application/json">{payload_json}</script>
  <script>
    const DATA = JSON.parse(document.getElementById("law-data").textContent);
    const {{ resumo, rows, categories }} = DATA;
    const EVIDENCE = DATA.evidence || {{}};
    const EVIDENCE_FALLBACK = DATA.evidence_unknown || [
      "Evidência não registrada",
      "Este artefato não registra um estado de evidência reconhecido. Não presuma verificação pelo kernel nem fidelidade à fonte.",
    ];
    const PAGE_SIZE = 10;
    function paginateList(list, pageState, pagerIds) {{
      const totalPages = Math.max(1, Math.ceil(list.length / PAGE_SIZE));
      const page = Math.min(Math.max(1, Number(pageState.page) || 1), totalPages);
      pageState.page = page;
      const start = (page - 1) * PAGE_SIZE;
      const slice = list.slice(start, start + PAGE_SIZE);
      document.getElementById(pagerIds.info).textContent = `Página ${{page}} / ${{totalPages}}`;
      document.getElementById(pagerIds.prev).disabled = page <= 1;
      document.getElementById(pagerIds.next).disabled = page >= totalPages;
      return {{ page, totalPages, slice }};
    }}
    const TIPO_LABELS = {{
      LO: "Lei Ordinária",
      LC: "Lei Complementar",
      LOM: "Lei Orgânica",
      ELO: "Emenda à Lei Orgânica",
    }};
    const SEVERITIES = DATA.severities || {{
      high: "Crítico",
      med: "Médio",
      low: "Baixo",
    }};
    const SEVERITY_ORDER = Object.keys(SEVERITIES);
    const SEVERITY_RANK = {{ low: 1, med: 2, high: 3 }};
    const FINDINGS_SORT_DEFAULTS = new Map([
      ["sev", "desc"],
      ["norma", "asc"],
      ["ano", "desc"],
      ["cat", "asc"],
    ]);
    const validAuditSevs = new Set(SEVERITY_ORDER);
    const state = {{ q: "", sev: "", cat: "", leg: 0, tipo: "", ano: 0, lei: 0, sort: "", dir: "", page: 1 }};
    const rowInputOrder = new Map(rows.map((r, idx) => [r, idx]));
    const originLawLabels = new Map();
    const linkedNormMeta = new Map();
    const validAuditCats = new Set();
    const validAuditTipos = new Set();
    const validAuditYears = new Set();
    const rowCountByLeg = new Map();
    for (const r of rows) {{
      if (Number.isInteger(r.legislatura) && r.legislatura > 0) {{
        rowCountByLeg.set(r.legislatura, (rowCountByLeg.get(r.legislatura) || 0) + 1);
      }}
    }}
    const validAuditLegs = new Set();
    const legislatureByNum = new Map();
    const legSource = resumo.achados_por_legislatura;
    if (legSource && typeof legSource === "object" && Array.isArray(legSource.legislaturas)) {{
      for (const item of legSource.legislaturas) {{
        const num = Number(item && item.numero);
        if (Number.isInteger(num) && num > 0) {{
          legislatureByNum.set(num, item);
          const aggCount = Number(item.achados || 0);
          const matchedCount = rowCountByLeg.get(num) || 0;
          if (matchedCount === aggCount && (aggCount > 0 || rowCountByLeg.size > 0)) {{
            validAuditLegs.add(num);
          }}
        }}
      }}
    }}
    const evidenceByLawId = new Map();
    const evidenceByKey = new Map();
    const EVIDENCE_FINGERPRINT = typeof DATA.evidence_fingerprint === "string" ? DATA.evidence_fingerprint : "";
    const QUALITY_REASONS = DATA.quality_reasons || {{}};
    const LOW_QUALITY_SOURCES = DATA.low_quality_sources || {{}};
    const catalogLawsById = new Map();
    const QUALITY_BAND_META = {{
      alta: {{ label: "Alta", cls: "ok" }},
      media: {{ label: "Média", cls: "warn" }},
      baixa: {{ label: "Baixa", cls: "rev" }},
      sem_texto: {{ label: "Sem texto", cls: "muted" }},
    }};
    function qualityReasonText(code) {{
      return QUALITY_REASONS[code] || code;
    }}
    function qualityBand(law) {{
      if (!law || !law.x || !law.q || !law.q.b) return "sem_texto";
      return QUALITY_BAND_META[law.q.b] ? law.q.b : "sem_texto";
    }}
    function qualityBadgeHtml(law) {{
      const band = qualityBand(law);
      const meta = QUALITY_BAND_META[band] || QUALITY_BAND_META.sem_texto;
      const q = law && law.q ? law.q : null;
      const reasons = q && Array.isArray(q.r) ? q.r : [];
      const title = reasons.length
        ? reasons.map(qualityReasonText).join(" ")
        : (band === "alta" ? "Sem sinais relevantes de ruído de extração ou OCR." : "Texto integral não extraído.");
      const text = (band !== "sem_texto" && q && typeof q.s === "number")
        ? `${{meta.label}} (${{q.s}})`
        : meta.label;
      return `<span class="badge ${{meta.cls}}" data-quality-band="${{esc(band)}}" title="${{esc(title)}}">${{esc(text)}}</span>`;
    }}
    function getLowQualityForSourceId(sid) {{
      if (!Number.isSafeInteger(sid) || sid <= 0) return null;
      const embedded = LOW_QUALITY_SOURCES[String(sid)];
      if (embedded && embedded.b === "baixa") {{
        return {{
          sid,
          s: embedded.s,
          b: embedded.b,
          r: Array.isArray(embedded.r) ? embedded.r : [],
          p: embedded.p || "",
          u: embedded.u || "",
        }};
      }}
      const law = catalogLawsById.get(sid);
      if (law && law.q && law.q.b === "baixa") {{
        return {{
          sid,
          s: law.q.s,
          b: law.q.b,
          r: Array.isArray(law.q.r) ? law.q.r : [],
          p: law.p || "",
          u: law.u || "",
        }};
      }}
      return null;
    }}
    function getLowQualityForFinding(r) {{
      const candidates = [];
      const evs = Array.isArray(r.evidencias) ? r.evidencias : [];
      if (evs.length > 0) {{
        for (const ev of evs) {{
          if (
            ev &&
            ev.tipo_fonte === "texto_extraido" &&
            Number.isSafeInteger(ev.source_id) &&
            ev.source_id > 0 &&
            !candidates.includes(ev.source_id)
          ) {{
            candidates.push(ev.source_id);
          }}
        }}
      }} else {{
        const rawOrigId = r.origin_link_id != null ? r.origin_link_id : r.origin_law_id;
        if (Number.isSafeInteger(rawOrigId) && rawOrigId > 0) candidates.push(rawOrigId);
      }}
      for (const sid of candidates) {{
        const info = getLowQualityForSourceId(sid);
        if (info) return info;
      }}
      return null;
    }}
    function renderFindingQualityWarning(r) {{
      const info = getLowQualityForFinding(r);
      if (!info) return "";
      const scoreText = typeof info.s === "number" ? `${{info.s}}/100` : "baixa";
      const reasonLabels = info.r.slice(0, 2).map(qualityReasonText);
      const reasonSuffix = reasonLabels.length ? ` ${{reasonLabels.join(" ")}}` : "";
      const links = [];
      if (info.p) {{
        links.push(`<a href="${{esc(info.p)}}" target="_blank" rel="noopener noreferrer">PDF oficial</a>`);
      }}
      const saplUrl = info.u || String(r.url_origem || "").trim();
      if (saplUrl) {{
        links.push(`<a href="${{esc(saplUrl)}}" target="_blank" rel="noopener noreferrer">SAPL</a>`);
      }}
      const linksHtml = links.length ? `<span class="finding-quality-links">${{links.join(" · ")}}</span>` : "";
      return `
        <div class="finding-quality-warning" role="note" data-quality-band="baixa" data-source-id="${{info.sid}}">
          <span class="badge rev">Baixa qualidade do texto (${{esc(scoreText)}})</span>
          <span class="finding-quality-text">Este achado vem de texto extraído com sinais de ruído de OCR.${{esc(reasonSuffix)}} Confira no documento original.</span>
          ${{linksHtml}}
        </div>
      `;
    }}
    function renderModalQuality(law) {{
      const el = document.getElementById("modal-quality");
      if (!el) return;
      if (!law) {{
        el.hidden = true;
        el.className = "modal-quality";
        el.innerHTML = "";
        return;
      }}
      const band = qualityBand(law);
      const meta = QUALITY_BAND_META[band] || QUALITY_BAND_META.sem_texto;
      const q = law.q || null;
      const reasons = q && Array.isArray(q.r) ? q.r : [];
      const scoreText = (band !== "sem_texto" && q && typeof q.s === "number")
        ? `${{meta.label}} (${{q.s}}/100)`
        : meta.label;
      const desc = band === "alta"
        ? "Texto extraído sem sinais relevantes de ruído de OCR."
        : (band === "media"
          ? "Texto extraído com alguns sinais de ruído; recomenda-se conferir trechos críticos no documento oficial."
          : (band === "baixa"
            ? "Texto extraído com sinais relevantes de ruído de OCR; datas, números e artigos podem conter erros."
            : "Não há texto integral extraído para esta norma."));
      const reasonsHtml = reasons.length
        ? `<ul class="modal-quality-reasons">${{reasons.map(code => `<li>${{esc(qualityReasonText(code))}}</li>`).join("")}}</ul>`
        : "";
      const links = [];
      if (law.p) {{
        links.push(`<a href="${{esc(law.p)}}" target="_blank" rel="noopener noreferrer">Conferir no PDF oficial</a>`);
      }}
      if (law.u) {{
        links.push(`<a href="${{esc(law.u)}}" target="_blank" rel="noopener noreferrer">Abrir registro no SAPL</a>`);
      }}
      const linksHtml = links.length ? `<div class="modal-quality-links">${{links.join(" · ")}}</div>` : "";
      el.className = band === "baixa"
        ? "modal-quality is-low"
        : (band === "media" ? "modal-quality is-med" : "modal-quality");
      el.innerHTML = `
        <div class="modal-quality-head">
          <span class="modal-quality-label">Qualidade do texto:</span>
          <span class="badge ${{meta.cls}}" data-quality-band="${{esc(band)}}">${{esc(scoreText)}}</span>
          <span class="modal-quality-desc">${{esc(desc)}}</span>
        </div>
        ${{reasonsHtml}}
        ${{linksHtml}}
      `;
      el.hidden = false;
    }}
    function registerLinkedNorm(lawId, label, url, findingId) {{
      if (!Number.isSafeInteger(lawId) || lawId <= 0) return;
      const cleanLabel = String(label || "").trim() || `Norma #${{lawId}}`;
      const cleanUrl = String(url || "").trim();
      let entry = linkedNormMeta.get(lawId);
      if (!entry) {{
        entry = {{ label: cleanLabel, url: cleanUrl, byFinding: new Map() }};
        linkedNormMeta.set(lawId, entry);
      }} else if (!entry.url && cleanUrl) {{
        entry.url = cleanUrl;
      }}
      if (findingId && !entry.byFinding.has(findingId)) {{
        entry.byFinding.set(findingId, {{ label: cleanLabel, url: cleanUrl }});
      }}
    }}
    for (const r of rows) {{
      if (r.categoria) validAuditCats.add(r.categoria);
      if (r.tipo) validAuditTipos.add(r.tipo);
      if (Number.isInteger(Number(r.ano)) && Number(r.ano) > 0) validAuditYears.add(Number(r.ano));
      if (Number.isSafeInteger(r.origin_law_id) && r.origin_law_id > 0 && !originLawLabels.has(r.origin_law_id)) {{
        originLawLabels.set(r.origin_law_id, r.norma_origem || `Norma #${{r.origin_law_id}}`);
      }}
      const rawOrigLinkId = r.origin_link_id != null ? r.origin_link_id : r.origin_law_id;
      registerLinkedNorm(rawOrigLinkId, r.norma_origem, r.url_origem, r.id);
      registerLinkedNorm(r.target_link_id, r.norma_alvo, r.url_alvo, r.id);
      const evs = Array.isArray(r.evidencias) ? r.evidencias : [];
      for (let evIdx = 0; evIdx < evs.length; evIdx++) {{
        const ev = evs[evIdx];
        if (!ev || ev.tipo_fonte !== "texto_extraido") continue;
        const sid = ev.source_id;
        const sha = typeof ev.sha256 === "string" ? ev.sha256.trim().toLowerCase() : "";
        const inicio = ev.inicio;
        const fim = ev.fim;
        if (
          !Number.isSafeInteger(sid) || sid <= 0 ||
          !/^[0-9a-f]{{64}}$/.test(sha) ||
          !Number.isSafeInteger(inicio) || !Number.isSafeInteger(fim) ||
          inicio < 0 || fim <= inicio
        ) continue;
        const key = `${{r.id}}:${{evIdx}}`;
        const entry = {{
          key,
          rowId: r.id,
          evIndex: evIdx,
          sourceId: sid,
          categoria: r.categoria || "",
          papel: ev.papel || "",
          sha256: sha,
          inicio,
          fim,
          linha_inicio: Number.isSafeInteger(ev.linha_inicio) && ev.linha_inicio >= 1 ? ev.linha_inicio : 1,
          linha_fim: Number.isSafeInteger(ev.linha_fim) && ev.linha_fim >= 1 ? ev.linha_fim : 1,
        }};
        evidenceByKey.set(key, entry);
        let list = evidenceByLawId.get(sid);
        if (!list) {{
          list = [];
          evidenceByLawId.set(sid, list);
        }}
        list.push(entry);
      }}
    }}

    function safeMatchMedia(query) {{
      if (typeof window !== "undefined" && typeof window.matchMedia === "function") {{
        return window.matchMedia(query);
      }}
      return null;
    }}

    function prefersReducedMotion() {{
      const mq = safeMatchMedia("(prefers-reduced-motion: reduce)");
      return !!(mq && mq.matches);
    }}

    function currentListFilters() {{
      return {{
        lawId: state.lei,
        sev: state.sev,
        cat: state.cat,
        leg: state.leg,
        tipo: state.tipo,
        ano: state.ano,
        q: state.q,
        sort: state.sort,
        dir: state.dir,
      }};
    }}

    function buildFindingsHash(opts = {{}}) {{
      const params = new URLSearchParams();
      if (opts.lawId > 0) params.set("lei", String(opts.lawId));
      if (opts.sev && validAuditSevs.has(opts.sev)) params.set("sev", opts.sev);
      if (opts.cat && validAuditCats.has(opts.cat)) params.set("cat", opts.cat);
      if (opts.leg > 0 && validAuditLegs.has(opts.leg)) params.set("leg", String(opts.leg));
      if (opts.tipo && validAuditTipos.has(opts.tipo)) params.set("tipo", opts.tipo);
      if (opts.ano > 0 && validAuditYears.has(opts.ano)) params.set("ano", String(opts.ano));
      const trimmedQ = typeof opts.q === "string" ? opts.q.trim() : "";
      if (trimmedQ) params.set("q", trimmedQ);
      const sortKey = typeof opts.sort === "string" ? opts.sort.trim() : "";
      if (FINDINGS_SORT_DEFAULTS.has(sortKey)) {{
        const resolvedDir = opts.dir === "asc" || opts.dir === "desc"
          ? opts.dir
          : FINDINGS_SORT_DEFAULTS.get(sortKey);
        params.set("sort", sortKey);
        params.set("dir", resolvedDir);
      }}
      if (opts.trecho) {{
        params.set("trecho", String(opts.trecho));
        if (opts.rev) params.set("rev", String(opts.rev));
      }} else if (opts.normaId > 0) {{
        params.set("norma", String(opts.normaId));
        if (opts.achadoId) params.set("achado", String(opts.achadoId));
      }}
      const qs = params.toString();
      return qs ? `#achados?${{qs}}` : "#achados";
    }}

    function auditLawHref(lawId) {{
      return buildFindingsHash({{ lawId: Number(lawId) || 0 }});
    }}

    function auditPassageHref(findingId, evIndex) {{
      return buildFindingsHash({{
        ...currentListFilters(),
        trecho: `${{findingId}}:${{evIndex}}`,
        rev: EVIDENCE_FINGERPRINT || "",
      }});
    }}

    function auditNormHref(lawId, findingId = "") {{
      return buildFindingsHash({{
        ...currentListFilters(),
        normaId: Number(lawId) || 0,
        achadoId: findingId ? String(findingId) : "",
      }});
    }}

    function parseFindingsParams(queryStr) {{
      const params = new URLSearchParams(queryStr || "");
      const rawLei = (params.has("lei") ? params.get("lei") : params.get("law")) || "";
      const leiTrim = rawLei.trim();
      let lawId = 0;
      if (/^[1-9]\\d*$/.test(leiTrim)) {{
        const num = Number(leiTrim);
        if (Number.isSafeInteger(num) && num > 0 && originLawLabels.has(num)) {{
          lawId = num;
        }}
      }}
      const sevParam = (params.get("sev") || "").trim();
      const rawCat = params.has("cat") ? params.get("cat") : params.get("categoria");
      const catParam = (rawCat || "").trim();
      const legParam = (params.get("leg") || "").trim();
      const tipoParam = (params.get("tipo") || "").trim();
      const anoParam = (params.get("ano") || "").trim();
      const qParam = (params.get("q") || "").trim();

      const sev = validAuditSevs.has(sevParam) ? sevParam : "";
      const cat = validAuditCats.has(catParam) ? catParam : "";
      const legNum = /^[1-9]\\d*$/.test(legParam) ? Number(legParam) : 0;
      const leg = validAuditLegs.has(legNum) ? legNum : 0;
      const tipo = validAuditTipos.has(tipoParam) ? tipoParam : "";
      const anoNum = /^[1-9]\\d*$/.test(anoParam) ? Number(anoParam) : 0;
      const ano = validAuditYears.has(anoNum) ? anoNum : 0;
      const sortParam = (params.get("sort") || "").trim();
      const dirParam = (params.get("dir") || "").trim();
      const sort = FINDINGS_SORT_DEFAULTS.has(sortParam) ? sortParam : "";
      const dir = sort
        ? (dirParam === "asc" || dirParam === "desc" ? dirParam : FINDINGS_SORT_DEFAULTS.get(sort))
        : "";

      const hasTrecho = params.has("trecho");
      const trechoParam = (params.get("trecho") || "").trim();
      const revParam = (params.get("rev") || "").trim();
      let trechoKey = "";
      let trechoStale = false;
      if (hasTrecho) {{
        const validFormat = /^[^:]+:(?:0|[1-9]\\d*)$/.test(trechoParam);
        const validRev = !!EVIDENCE_FINGERPRINT && revParam === EVIDENCE_FINGERPRINT;
        if (validFormat && validRev && evidenceByKey.has(trechoParam)) {{
          trechoKey = trechoParam;
        }} else {{
          trechoStale = true;
        }}
      }}
      const normaParam = (params.get("norma") || "").trim();
      const achadoParam = (params.get("achado") || "").trim();
      let normaId = 0;
      let achadoId = "";
      if (!hasTrecho && params.has("norma") && /^[1-9]\\d*$/.test(normaParam)) {{
        const num = Number(normaParam);
        if (Number.isSafeInteger(num) && num > 0 && linkedNormMeta.has(num)) {{
          normaId = num;
          const meta = linkedNormMeta.get(num);
          if (achadoParam && meta && meta.byFinding.has(achadoParam)) {{
            achadoId = achadoParam;
          }}
        }}
      }}
      return {{
        hasQuery: Boolean(queryStr && queryStr.length > 0),
        hasModalParam: hasTrecho || params.has("norma") || params.has("achado"),
        lawId,
        sev,
        cat,
        leg,
        tipo,
        ano,
        q: qParam,
        sort,
        dir,
        trechoKey,
        trechoStale,
        normaId,
        achadoId,
      }};
    }}

    const CATALOG_SORT_DEFAULTS = new Map([
      ["norma", "asc"],
      ["data", "desc"],
      ["achados", "desc"],
    ]);

    function buildCatalogHash(sort, dir, currentHash = location.hash) {{
      const raw = String(currentHash || "").replace(/^#/, "");
      const qIdx = raw.indexOf("?");
      const base = qIdx === -1 ? raw : raw.slice(0, qIdx);
      const params = base === "catalogo" && qIdx !== -1
        ? new URLSearchParams(raw.slice(qIdx + 1))
        : new URLSearchParams();
      if (CATALOG_SORT_DEFAULTS.has(sort)) {{
        const resolvedDir = dir === "asc" || dir === "desc" ? dir : CATALOG_SORT_DEFAULTS.get(sort);
        params.set("sort", sort);
        params.set("dir", resolvedDir);
      }} else {{
        params.delete("sort");
        params.delete("dir");
      }}
      const qs = params.toString();
      return qs ? `#catalogo?${{qs}}` : "#catalogo";
    }}

    function parseHashRoute(hash) {{
      const raw = String(hash || "").replace(/^#/, "");
      const qIdx = raw.indexOf("?");
      const base = qIdx === -1 ? raw : raw.slice(0, qIdx);
      const queryStr = qIdx === -1 ? "" : raw.slice(qIdx + 1);
      if (base === "" || base === "inicio") return {{ view: "home" }};
      if (base === "catalogo") {{
        const params = qIdx === -1 ? new URLSearchParams() : new URLSearchParams(raw.slice(qIdx + 1));
        const sortParam = (params.get("sort") || "").trim();
        const dirParam = (params.get("dir") || "").trim();
        const sort = CATALOG_SORT_DEFAULTS.has(sortParam) ? sortParam : "";
        const dir = sort
          ? (dirParam === "asc" || dirParam === "desc" ? dirParam : CATALOG_SORT_DEFAULTS.get(sort))
          : "";
        return {{ view: "catalog", sort, dir }};
      }}
      if (base === "auditoria") {{
        if (!queryStr) {{
          return {{ view: "audit", hasTrailingQuery: qIdx !== -1 }};
        }}
        return {{
          view: "findings",
          legacyRedirect: true,
          ...parseFindingsParams(queryStr),
        }};
      }}
      if (base === "achados") {{
        return {{
          view: "findings",
          legacyRedirect: false,
          ...parseFindingsParams(queryStr),
        }};
      }}
      return {{ view: "home" }};
    }}

    function esc(s) {{
      return String(s ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }}
    function fmt(n) {{ return Number(n || 0).toLocaleString("pt-BR"); }}

    function catLabel(c) {{ return (categories[c] && categories[c][0]) || c; }}
    function catSev(c) {{ return (categories[c] && categories[c][1]) || "low"; }}
    function sevLabel(s) {{ return SEVERITIES[s] || s; }}
    function catDesc(c) {{ return (categories[c] && categories[c][2]) || ""; }}
    function evMeta(ev) {{
      if (typeof ev === "string" && Object.prototype.hasOwnProperty.call(EVIDENCE, ev)) {{
        return EVIDENCE[ev];
      }}
      return EVIDENCE_FALLBACK;
    }}
    function evLabel(ev) {{ return evMeta(ev)[0]; }}
    function evDesc(ev) {{ return evMeta(ev)[1]; }}
    function evClass(ev) {{
      if (ev === "kernel_verified") return "ok";
      return "muted";
    }}
    const TOPICS = DATA.topics || {{}};
    function topicLabel(k) {{ return TOPICS[k] || k || "Outros"; }}
    function extracaoClass(e, ev) {{
      return (ev === "kernel_verified" && e === "verificada_no_kernel") ? "ok" : "muted";
    }}
    function extracaoLabel(e, ev) {{
      if (ev !== "kernel_verified") {{
        return e === "verificada_no_kernel"
          ? "Decodificação no kernel pendente"
          : "Escopo: regra sobre dados extraídos";
      }}
      return e === "verificada_no_kernel"
        ? "Extração verificada no kernel"
        : "Regra sobre dados extraídos";
    }}
    function extracaoDesc(e, ev, hasSourceEv) {{
      if (ev !== "kernel_verified") {{
        if (e === "verificada_no_kernel") {{
          return "Proposição gerada para decodificação do trecho no kernel do Lean 4; ainda não verificada pelo kernel.";
        }}
        return hasSourceEv
          ? "Escopo da proposição: regra sobre valores extraídos pelo parser Python, acompanhados do trecho e do hash da fonte (verificação do kernel ainda não confirmada)."
          : "Escopo da proposição: regra sobre valores extraídos pelo parser Python (sem metadados estruturados de trecho e hash nesta linha e sem verificação do kernel confirmada).";
      }}
      if (e === "verificada_no_kernel") {{
        return "O kernel do Lean 4 decodifica o trecho exato da fonte e prova a regra sobre os valores decodificados.";
      }}
      return hasSourceEv
        ? "O kernel do Lean 4 prova a regra sobre os valores extraídos pelo parser Python, acompanhados do trecho e do hash da fonte."
        : "O kernel do Lean 4 prova a regra sobre os valores extraídos pelo parser Python (sem metadados estruturados de trecho e hash nesta linha).";
    }}
    function renderScopeBadge(r) {{
      if (!r.extracao) return "";
      const hasSourceEv = Array.isArray(r.evidencias) && r.evidencias.length > 0;
      const cls = extracaoClass(r.extracao, r.evidencia);
      return `<div style="margin-top:4px"><span class="badge ${{cls}}" title="${{esc(extracaoDesc(r.extracao, r.evidencia, hasSourceEv))}}">${{esc(extracaoLabel(r.extracao, r.evidencia))}}</span></div>`;
    }}
    function formatEvidenceLoc(ev) {{
      const parts = [];
      if (ev.papel) parts.push(ev.papel);
      if (ev.snapshot) parts.push(ev.snapshot);
      if (ev.tipo_fonte !== "texto_extraido" && ev.ponteiro_json) {{
        parts.push(`json:${{ev.ponteiro_json}}`);
      }} else {{
        const ln = ev.linha_inicio === ev.linha_fim
          ? `L${{ev.linha_inicio}}`
          : `L${{ev.linha_inicio}}-${{ev.linha_fim}}`;
        parts.push(ln);
      }}
      parts.push(`chars ${{ev.inicio}}..${{ev.fim}}`);
      if (ev.sha256) parts.push(`sha256:${{ev.sha256.slice(0, 12)}}`);
      return parts.join(" · ");
    }}

    function buildStatTiles() {{
      const total = resumo.normas_no_catalogo || 0;
      const comTexto = resumo.normas_com_texto || 0;
      const pct = total ? (comTexto / total) * 100 : 0;
      const pctClass = pct >= 85 ? "pos" : "neu";
      const rev = resumo.normas_revogadas_detectadas || 0;
      const ach = resumo.total_achados || rows.length;
      const highCount = rows.filter(r => catSev(r.categoria) === "high").length;

      return [
        ["Normas no catálogo", total, "SAPL", "neu", ""],
        ["Textos extraídos", comTexto, `${{pct.toFixed(1)}}%`, pctClass, ""],
        ["Normas revogadas", rev, `${{comTexto ? ((rev / comTexto) * 100).toFixed(1) : "0.0"}}%`, "neu", ""],
        ["Achados", ach, highCount ? `${{highCount}} críticos` : "0 críticos", highCount ? "neg" : "pos", highCount ? buildFindingsHash({{ sev: "high" }}) : ""],
      ];
    }}

    function renderStatsInto(containerId, tiles) {{
      const el = document.getElementById(containerId);
      if (!el) return;
      el.innerHTML = tiles.map(([label, rawVal, delta, cls, deltaHref]) => {{
        const deltaHtml = deltaHref
          ? `<a class="delta ${{cls}} delta-link" href="${{esc(deltaHref)}}" title="Filtrar achados críticos">${{esc(delta)}}</a>`
          : `<span class="delta ${{cls}}">${{esc(delta)}}</span>`;
        return `
        <div class="stat">
          <div class="stat-head">
            <span class="stat-label">${{esc(label)}}</span>
            ${{deltaHtml}}
          </div>
          <div class="stat-val" data-count-target="${{Number(rawVal || 0)}}" aria-label="${{esc(fmt(rawVal))}}">${{esc(fmt(rawVal))}}</div>
        </div>
      `;
      }}).join("");
    }}

    function renderStats() {{
      const tiles = buildStatTiles();
      renderStatsInto("home-stats", tiles);
    }}

    const activeCountUps = new Set();
    let countUpObserver = null;

    function cancelCountUps() {{
      if (countUpObserver && typeof countUpObserver.disconnect === "function") {{
        countUpObserver.disconnect();
      }}
      countUpObserver = null;
      for (const job of activeCountUps) {{
        if (typeof cancelAnimationFrame === "function" && job.rafId) {{
          cancelAnimationFrame(job.rafId);
        }}
        job.el.textContent = fmt(job.target);
      }}
      activeCountUps.clear();
    }}

    function startCountUp(el) {{
      const target = Number(el.dataset && el.dataset.countTarget);
      if (!Number.isFinite(target) || target <= 0) {{
        el.textContent = fmt(target || 0);
        return;
      }}
      if (prefersReducedMotion() || typeof requestAnimationFrame !== "function") {{
        el.textContent = fmt(target);
        return;
      }}
      const duration = 700;
      const startTime = (typeof performance !== "undefined" && typeof performance.now === "function")
        ? performance.now()
        : Date.now();
      el.textContent = "0";
      const job = {{ el, target, rafId: 0 }};
      activeCountUps.add(job);
      function step(now) {{
        const ts = typeof now === "number" ? now : Date.now();
        const progress = Math.min(1, Math.max(0, (ts - startTime) / duration));
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = progress >= 1 ? target : Math.round(target * eased);
        el.textContent = fmt(current);
        if (progress < 1) {{
          job.rafId = requestAnimationFrame(step);
        }} else {{
          el.textContent = fmt(target);
          activeCountUps.delete(job);
        }}
      }}
      job.rafId = requestAnimationFrame(step);
    }}

    function animateCountUp(container) {{
      if (!container || typeof container.querySelectorAll !== "function") return;
      const nodes = Array.from(container.querySelectorAll(".stat-val[data-count-target]"));
      if (!nodes.length) return;
      if (prefersReducedMotion() || typeof IntersectionObserver !== "function" || typeof requestAnimationFrame !== "function") {{
        for (const el of nodes) {{
          const target = Number(el.dataset && el.dataset.countTarget);
          el.textContent = fmt(target || 0);
          if (el.dataset) el.dataset.counted = "1";
        }}
        return;
      }}
      const pending = nodes.filter(el => !(el.dataset && el.dataset.counted === "1"));
      if (!pending.length) return;
      countUpObserver = new IntersectionObserver(entries => {{
        for (const entry of entries) {{
          if (!entry.isIntersecting) continue;
          const el = entry.target;
          if (countUpObserver && typeof countUpObserver.unobserve === "function") {{
            countUpObserver.unobserve(el);
          }}
          if (el.dataset) el.dataset.counted = "1";
          startCountUp(el);
        }}
      }}, {{ threshold: 0.1 }});
      for (const el of pending) {{
        countUpObserver.observe(el);
      }}
    }}

    const reducedMotionMq = safeMatchMedia("(prefers-reduced-motion: reduce)");
    if (reducedMotionMq && typeof reducedMotionMq.addEventListener === "function") {{
      reducedMotionMq.addEventListener("change", () => {{
        if (prefersReducedMotion()) cancelCountUps();
      }});
    }}

    function initAuditFilters() {{
      const sevCounts = {{}};
      const catCounts = {{}};
      const tipoCounts = {{}};
      const yearSet = new Set();
      for (const r of rows) {{
        const s = catSev(r.categoria);
        sevCounts[s] = (sevCounts[s] || 0) + 1;
        if (r.categoria) catCounts[r.categoria] = (catCounts[r.categoria] || 0) + 1;
        if (r.tipo) tipoCounts[r.tipo] = (tipoCounts[r.tipo] || 0) + 1;
        const y = Number(r.ano);
        if (Number.isInteger(y) && y > 0) yearSet.add(y);
      }}

      const sevSel = document.getElementById("audit-sev");
      if (sevSel) {{
        sevSel.innerHTML =
          `<option value="">Todas as severidades</option>` +
          SEVERITY_ORDER.map(s => `<option value="${{esc(s)}}">${{esc(sevLabel(s))}} (${{fmt(sevCounts[s] || 0)}})</option>`).join("");
      }}

      const catSel = document.getElementById("audit-cat");
      if (catSel) {{
        const catEntries = Object.entries(catCounts).sort((a, b) => b[1] - a[1] || catLabel(a[0]).localeCompare(catLabel(b[0]), "pt-BR"));
        catSel.innerHTML =
          `<option value="">Todas as categorias</option>` +
          catEntries.map(([c, n]) => `<option value="${{esc(c)}}">${{esc(catLabel(c))}} (${{fmt(n)}})</option>`).join("");
      }}

      const tipoSel = document.getElementById("audit-tipo");
      if (tipoSel) {{
        const tipoEntries = Object.entries(tipoCounts).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "pt-BR"));
        tipoSel.innerHTML =
          `<option value="">Todos os tipos</option>` +
          tipoEntries.map(([t, n]) => {{
            const label = TIPO_LABELS[t] ? `${{TIPO_LABELS[t]}} (${{t}})` : t;
            return `<option value="${{esc(t)}}">${{esc(label)}} (${{fmt(n)}})</option>`;
          }}).join("");
      }}

      const anoSel = document.getElementById("audit-ano");
      if (anoSel) {{
        const years = [...yearSet].sort((a, b) => b - a);
        anoSel.innerHTML =
          `<option value="0">Todos os anos</option>` +
          years.map(y => `<option value="${{y}}">${{y}}</option>`).join("");
      }}

      const legField = document.getElementById("audit-leg-field");
      const legSel = document.getElementById("audit-leg");
      if (legField && legSel) {{
        const legData = resumo.achados_por_legislatura;
        if (hasLegislatureData(legData) && validAuditLegs.size > 0) {{
          const sortedLegs = [...legData.legislaturas]
            .filter(item => validAuditLegs.has(Number(item && item.numero)))
            .sort((a, b) => Number(b.numero || 0) - Number(a.numero || 0));
          legSel.innerHTML =
            `<option value="0">Todas as legislaturas</option>` +
            sortedLegs.map(item => {{
              const years = formatLegislatureYears(item);
              const count = Number(item.achados || 0);
              return `<option value="${{item.numero}}">${{esc(years)}} · ${{esc(item.rotulo || `${{item.numero}}ª Legislatura`)}} (${{fmt(count)}})</option>`;
            }}).join("");
          legField.hidden = false;
        }} else {{
          legField.hidden = true;
        }}
      }}
    }}

    function syncAuditControls() {{
      const sevSel = document.getElementById("audit-sev");
      const catSel = document.getElementById("audit-cat");
      const legSel = document.getElementById("audit-leg");
      const tipoSel = document.getElementById("audit-tipo");
      const anoSel = document.getElementById("audit-ano");
      const sortSel = document.getElementById("audit-sort");
      const qEl = document.getElementById("q");
      if (sevSel) sevSel.value = state.sev || "";
      if (catSel) catSel.value = state.cat || "";
      if (legSel) legSel.value = String(state.leg || 0);
      if (tipoSel) tipoSel.value = state.tipo || "";
      if (anoSel) anoSel.value = String(state.ano || 0);
      const expectedSortVal = state.sort ? `${{state.sort}}:${{state.dir}}` : "";
      if (sortSel && sortSel.value !== expectedSortVal) sortSel.value = expectedSortVal;
      if (qEl && qEl.value !== state.q) qEl.value = state.q;
    }}

    function formatPctPtBr(part, total) {{
      if (!Number.isFinite(part) || !Number.isFinite(total) || total <= 0) return "0,0%";
      const pct = (part / total) * 100;
      return `${{pct.toLocaleString("pt-BR", {{ minimumFractionDigits: 1, maximumFractionDigits: 1 }})}}%`;
    }}

    function renderDonutChart(el, config) {{
      if (!el) return;
      const total = Number(config.total || 0);
      const rawSlices = Array.isArray(config.slices) ? config.slices : [];
      const positiveSlices = rawSlices.filter(s => Number(s.value) > 0);
      const warningHtml = config.warning
        ? `<p class="donut-warning" role="status">${{esc(config.warning)}}</p>`
        : "";
      const noteHtml = config.note
        ? `<p class="donut-note">${{esc(config.note)}}</p>`
        : "";

      if (total <= 0 || !positiveSlices.length) {{
        el.innerHTML = `${{warningHtml}}<div class="empty">${{esc(config.emptyMessage || "Sem dados disponíveis.")}}</div>`;
        return;
      }}

      const r = 56;
      const cx = 76;
      const cy = 76;
      const circ = 2 * Math.PI * r;
      let offset = 0;
      const svgSegments = [];
      if (positiveSlices.length === 1) {{
        svgSegments.push(
          `<circle cx="${{cx}}" cy="${{cy}}" r="${{r}}" fill="none" stroke="${{positiveSlices[0].color}}" stroke-width="22" />`
        );
      }} else {{
        for (const s of positiveSlices) {{
          const frac = Math.max(0, Math.min(1, Number(s.value) / total));
          const len = frac * circ;
          svgSegments.push(
            `<circle cx="${{cx}}" cy="${{cy}}" r="${{r}}" fill="none" stroke="${{s.color}}" stroke-width="22" stroke-dasharray="${{len.toFixed(2)}} ${{(circ - len).toFixed(2)}}" stroke-dashoffset="${{(-offset).toFixed(2)}}" transform="rotate(-90 ${{cx}} ${{cy}})" />`
          );
          offset += len;
        }}
      }}

      const legendItemsHtml = positiveSlices.map(s => {{
        const valText = fmt(s.value);
        const pctText = formatPctPtBr(s.value, total);
        const inner = `
          <span class="donut-swatch" style="background:${{s.color}}" aria-hidden="true"></span>
          <span class="donut-label">${{esc(s.label)}}</span>
          <span class="donut-val">${{valText}}</span>
          <span class="donut-pct">${{pctText}}</span>
        `;
        if (s.href) {{
          const titleAttr = s.title ? ` title="${{esc(s.title)}}"` : "";
          return `<li class="donut-legend-item"><a class="donut-legend-link" href="${{esc(s.href)}}"${{titleAttr}}>${{inner}}</a></li>`;
        }}
        return `<li class="donut-legend-item"><div class="donut-legend-static">${{inner}}</div></li>`;
      }}).join("");

      const tailItems = Array.isArray(config.tailItems) ? config.tailItems : [];
      const tailHtml = tailItems.length
        ? `<details class="donut-tail-details">
            <summary class="donut-tail-summary">${{esc(config.tailSummary || `Ver ${{tailItems.length}} outras categorias`)}}</summary>
            <ul class="donut-tail-list">${{tailItems.map(t => `
              <li class="donut-legend-item">
                <a class="donut-legend-link" href="${{esc(t.href)}}"${{t.title ? ` title="${{esc(t.title)}}"` : ""}}>
                  <span class="donut-swatch" style="background:var(--chart-muted)" aria-hidden="true"></span>
                  <span class="donut-label">${{esc(t.label)}}</span>
                  <span class="donut-val">${{fmt(t.value)}}</span>
                  <span class="donut-pct">${{formatPctPtBr(t.value, total)}}</span>
                </a>
              </li>
            `).join("")}}</ul>
          </details>`
        : "";

      el.innerHTML = `
        <figure class="donut-figure" aria-label="${{esc(config.ariaLabel || "")}}">
          ${{warningHtml}}
          <div class="donut-layout">
            <div class="donut-wrap">
              <svg class="donut-svg" viewBox="0 0 152 152" aria-hidden="true">
                <circle cx="${{cx}}" cy="${{cy}}" r="${{r}}" fill="none" stroke="var(--surface-subtle)" stroke-width="22" />
                ${{svgSegments.join("")}}
              </svg>
              <div class="donut-center" aria-hidden="true">
                <span class="donut-total">${{fmt(total)}}</span>
                <span class="donut-total-label">${{esc(config.totalLabel || "")}}</span>
              </div>
            </div>
            <ul class="donut-legend">${{legendItemsHtml}}</ul>
          </div>
          ${{noteHtml}}
          ${{tailHtml}}
        </figure>
      `;
    }}

    const CAT_DONUT_COLORS = [
      "var(--chart-1)",
      "var(--chart-2)",
      "var(--chart-3)",
      "var(--chart-4)",
    ];

    function renderCatChart() {{
      const counts = {{}};
      for (const r of rows) {{
        if (r.categoria) counts[r.categoria] = (counts[r.categoria] || 0) + 1;
      }}
      const entries = Object.entries(counts).sort(
        (a, b) => b[1] - a[1] || catLabel(a[0]).localeCompare(catLabel(b[0]), "pt-BR")
      );
      const total = rows.length;
      const metaEl = document.getElementById("cat-meta");
      if (metaEl) {{
        metaEl.textContent = entries.length === 1
          ? "1 categoria"
          : `${{fmt(entries.length)}} categorias`;
      }}

      const topEntries = entries.slice(0, 4);
      const tailEntries = entries.slice(4);
      const slices = topEntries.map(([cat, n], idx) => ({{
        label: catLabel(cat),
        value: n,
        color: CAT_DONUT_COLORS[idx % CAT_DONUT_COLORS.length],
        href: buildFindingsHash({{ cat }}),
        title: catDesc(cat),
      }}));
      let tailItems = [];
      let note = "";
      if (tailEntries.length > 0) {{
        const tailSum = tailEntries.reduce((acc, [, n]) => acc + n, 0);
        slices.push({{
          label: "Outras categorias",
          value: tailSum,
          color: "var(--chart-muted)",
          href: "",
        }});
        tailItems = tailEntries.map(([cat, n]) => ({{
          label: catLabel(cat),
          value: n,
          href: buildFindingsHash({{ cat }}),
          title: catDesc(cat),
        }}));
        note = `Top 4 categorias em destaque; as demais ${{fmt(tailEntries.length)}} agrupadas em Outras categorias. Selecione qualquer categoria para filtrar os achados.`;
      }} else if (entries.length > 0) {{
        note = "Selecione qualquer categoria para filtrar os achados.";
      }}

      renderDonutChart(document.getElementById("cat-chart"), {{
        ariaLabel: "Distribuição de achados por categoria",
        total,
        totalLabel: total === 1 ? "achado" : "achados",
        slices,
        tailItems,
        tailSummary: `Ver ${{fmt(tailEntries.length)}} outras categorias`,
        note,
        emptyMessage: "Nenhum achado registrado.",
      }});
    }}

    let yearChartBound = false;
    let activeTooltipGroup = null;

    function buildYearTimelineData() {{
      const achadosByYear = {{}};
      for (const r of rows) {{
        const y = Number(r.ano);
        if (Number.isInteger(y) && y > 0) {{
          achadosByYear[y] = (achadosByYear[y] || 0) + 1;
        }}
      }}

      const rawLaws = resumo.normas_por_ano;
      const lawsByYear = {{}};
      let hasLawsSeries = false;
      if (rawLaws && typeof rawLaws === "object" && !Array.isArray(rawLaws)) {{
        for (const [k, v] of Object.entries(rawLaws)) {{
          const y = Number(k);
          const n = Number(v);
          if (Number.isInteger(y) && y > 0 && Number.isFinite(n) && n >= 0) {{
            lawsByYear[y] = n;
            hasLawsSeries = true;
          }}
        }}
      }}

      const yearSet = new Set([
        ...Object.keys(achadosByYear).map(Number),
        ...(hasLawsSeries ? Object.keys(lawsByYear).map(Number) : []),
      ]);
      const years = [...yearSet].filter(y => Number.isInteger(y) && y > 0).sort((a, b) => a - b);
      const points = years.map(y => ({{
        year: y,
        leis: hasLawsSeries ? (lawsByYear[y] || 0) : null,
        achados: achadosByYear[y] || 0,
      }}));
      return {{ years, hasLawsSeries, points }};
    }}

    function integerAxisTicks(maxVal) {{
      const hi = Math.max(1, Math.ceil(maxVal));
      if (hi <= 4) {{
        return {{ axisMax: hi, ticks: Array.from({{ length: hi + 1 }}, (_, i) => i) }};
      }}
      const rawStep = hi / 4;
      const pow = Math.pow(10, Math.floor(Math.log10(rawStep)));
      const norm = rawStep / pow;
      const nice = norm <= 1 ? 1 : norm <= 2 ? 2 : norm <= 5 ? 5 : 10;
      const step = Math.max(1, Math.ceil(nice * pow));
      const axisMax = Math.ceil(hi / step) * step;
      const ticks = [];
      for (let v = 0; v <= axisMax; v += step) ticks.push(v);
      return {{ axisMax, ticks }};
    }}

    function formatYearTooltip(point, hasLawsSeries) {{
      const filterable = point.achados > 0;
      const leisText = hasLawsSeries ? point.leis.toLocaleString("pt-BR") : "Indisponível";
      const achadosText = point.achados.toLocaleString("pt-BR");
      const ratioText = hasLawsSeries && point.leis > 0
        ? (point.achados / point.leis).toLocaleString("pt-BR", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }})
        : null;
      const note = filterable
        ? "Clique ou pressione Enter para ver achados"
        : "Sem achados neste ano";
      const ratioHtml = ratioText !== null
        ? `<div class="chart-tooltip-row"><span class="chart-tooltip-label">Achados por lei publicada</span><span class="chart-tooltip-val">${{esc(ratioText)}}</span></div>`
        : "";
      const html = `
        <div class="chart-tooltip-head">
          <span>${{point.year}}</span>
        </div>
        <div class="chart-tooltip-row">
          <span class="chart-tooltip-label"><span class="chart-legend-swatch ${{hasLawsSeries ? "is-hatched" : ""}}" style="background-color:${{hasLawsSeries ? "var(--chart-secondary)" : "var(--text-muted)"}}"></span>Leis publicadas</span>
          <span class="chart-tooltip-val">${{esc(leisText)}}</span>
        </div>
        <div class="chart-tooltip-row">
          <span class="chart-tooltip-label"><span class="chart-legend-swatch" style="background:var(--accent)"></span>Achados</span>
          <span class="chart-tooltip-val">${{esc(achadosText)}}</span>
        </div>
        ${{ratioHtml}}
        <div class="chart-tooltip-note">${{esc(note)}}</div>
      `;
      const ariaParts = [
        `${{point.year}}`,
        `Leis publicadas: ${{leisText}}`,
        `Achados: ${{achadosText}}`,
      ];
      if (ratioText !== null) ariaParts.push(`Achados por lei publicada: ${{ratioText}}`);
      if (!filterable) ariaParts.push("Sem achados para filtrar");
      return {{
        year: point.year,
        leisText,
        achadosText,
        ratioText,
        filterable,
        html,
        ariaLabel: ariaParts.join(". "),
      }};
    }}

    function hideYearTooltip() {{
      const tip = document.getElementById("year-tooltip");
      if (tip) tip.hidden = true;
      if (activeTooltipGroup && activeTooltipGroup.classList) {{
        activeTooltipGroup.classList.remove("is-hovered");
      }}
      activeTooltipGroup = null;
    }}

    function positionYearTooltip(groupEl, clientX, clientY) {{
      const tip = document.getElementById("year-tooltip");
      if (!tip) return;
      const pad = 10;
      const vw = typeof window.innerWidth === "number" && window.innerWidth > 0 ? window.innerWidth : 1024;
      const vh = typeof window.innerHeight === "number" && window.innerHeight > 0 ? window.innerHeight : 768;
      const tipRect = typeof tip.getBoundingClientRect === "function" ? tip.getBoundingClientRect() : {{}};
      const tipW = tipRect.width || 220;
      const tipH = tipRect.height || 104;
      const anchorRect = groupEl && typeof groupEl.getBoundingClientRect === "function"
        ? groupEl.getBoundingClientRect()
        : {{ left: 0, top: 0, width: 0, height: 0 }};
      const hasPointer = typeof clientX === "number" && Number.isFinite(clientX)
        && typeof clientY === "number" && Number.isFinite(clientY);
      const ax = hasPointer ? clientX : (anchorRect.left || 0) + (anchorRect.width || 0) / 2;
      const ay = hasPointer ? clientY : (anchorRect.top || 0);

      let left = hasPointer ? ax + 14 : ax - tipW / 2;
      if (left + tipW + pad > vw) left = hasPointer ? ax - tipW - 14 : vw - tipW - pad;
      left = Math.max(pad, Math.min(vw - tipW - pad, left));

      let top = ay - tipH - 12;
      if (top < pad) top = (hasPointer ? ay + 16 : (anchorRect.top || 0) + (anchorRect.height || 0) + 10);
      top = Math.max(pad, Math.min(vh - tipH - pad, top));

      tip.style.left = `${{Math.round(left)}}px`;
      tip.style.top = `${{Math.round(top)}}px`;
    }}

    function showYearTooltip(point, hasLawsSeries, groupEl, clientX, clientY) {{
      const tip = document.getElementById("year-tooltip");
      if (!tip) return;
      if (activeTooltipGroup && activeTooltipGroup !== groupEl && activeTooltipGroup.classList) {{
        activeTooltipGroup.classList.remove("is-hovered");
      }}
      activeTooltipGroup = groupEl || null;
      if (activeTooltipGroup && activeTooltipGroup.classList) {{
        activeTooltipGroup.classList.add("is-hovered");
      }}
      const info = formatYearTooltip(point, hasLawsSeries);
      tip.innerHTML = info.html;
      tip.hidden = false;
      positionYearTooltip(groupEl, clientX, clientY);
    }}

    function openYearFindings(year, achados) {{
      if (achados <= 0) return false;
      hideYearTooltip();
      pendingFocusFindingsHeading = true;
      navigateHash(buildFindingsHash({{ ano: year }}));
      return true;
    }}

    function renderYearChart() {{
      const svg = document.getElementById("year-chart");
      const metaEl = document.getElementById("year-meta");
      const legendEl = document.getElementById("year-legend");
      if (!svg) return;

      const activeEl = document.activeElement;
      const focusedYear = activeEl && activeEl.dataset && activeEl.dataset.ano
        && typeof svg.contains === "function" && svg.contains(activeEl)
        ? Number(activeEl.dataset.ano)
        : 0;

      const {{ years, hasLawsSeries, points }} = buildYearTimelineData();
      if (legendEl) {{
        const lawsLegend = hasLawsSeries
          ? `<span class="chart-legend-item"><span class="chart-legend-swatch is-hatched" style="background-color:var(--chart-secondary)"></span>Leis publicadas</span>`
          : `<span class="chart-legend-item is-unavailable"><span class="chart-legend-swatch" style="background:var(--text-muted)"></span>Leis publicadas (indisponível)</span>`;
        legendEl.innerHTML = `${{lawsLegend}}<span class="chart-legend-item"><span class="chart-legend-swatch" style="background:var(--accent)"></span>Achados</span>`;
      }}

      hideYearTooltip();
      if (!years.length) {{
        if (metaEl) metaEl.textContent = "";
        svg.setAttribute("viewBox", "0 0 480 184");
        svg.innerHTML = `<text class="year-axis-label" x="240" y="92" text-anchor="middle" dominant-baseline="middle" font-size="12.5">Sem dados por ano</text>`;
        return;
      }}

      if (metaEl) {{
        metaEl.textContent = years.length === 1
          ? String(years[0])
          : `${{years[0]}}–${{years[years.length - 1]}}`;
      }}

      const svgRect = typeof svg.getBoundingClientRect === "function" ? svg.getBoundingClientRect() : {{}};
      const parent = svg.parentElement || {{}};
      const W = Math.max(360, Math.round(svgRect.width || parent.clientWidth || 560));
      const H = Math.max(184, Math.round(svgRect.height || parent.clientHeight || 184));

      const maxVal = Math.max(
        ...points.map(p => Math.max(p.achados, hasLawsSeries ? p.leis : 0)),
        1,
      );
      const {{ axisMax, ticks }} = integerAxisTicks(maxVal);
      const padL = Math.max(36, axisMax.toLocaleString("pt-BR").length * 7 + 12);
      const padR = 10;
      const padT = 12;
      const padB = 24;
      const innerW = W - padL - padR;
      const innerH = H - padT - padB;
      const step = innerW / points.length;
      const labelEvery = Math.max(1, Math.ceil(points.length / Math.max(6, Math.floor(innerW / 54))));

      const parts = [
        `<defs><pattern id="laws-hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" fill="var(--chart-secondary)" /><line x1="0" y1="0" x2="0" y2="5" stroke="var(--surface)" stroke-width="1.4" /></pattern></defs>`,
      ];
      for (const val of ticks) {{
        const y = padT + innerH - (val / axisMax) * innerH;
        parts.push(`<line x1="${{padL}}" y1="${{y.toFixed(1)}}" x2="${{W - padR}}" y2="${{y.toFixed(1)}}" stroke="${{val === 0 ? "var(--border-strong)" : "var(--border)"}}" />`);
        parts.push(`<text class="year-axis-label" x="${{padL - 6}}" y="${{(y + 3).toFixed(1)}}" text-anchor="end">${{val.toLocaleString("pt-BR")}}</text>`);
      }}

      const pairGap = step >= 10 ? 1.5 : 0.5;
      const groupPad = Math.max(1, Math.min(6, step * 0.14));
      const availW = Math.max(2, step - groupPad * 2);
      const groupedBarW = Math.max(1.5, Math.min(18, (availW - pairGap) / 2));
      const singleBarW = Math.max(3, Math.min(24, step - 3));
      const focusIdx = Math.max(0, points.findIndex(p => p.year === focusedYear));

      points.forEach((p, i) => {{
        const slotX = padL + i * step;
        const filterable = p.achados > 0;
        const info = formatYearTooltip(p, hasLawsSeries);
        const cls = [
          "year-group",
          filterable ? "is-filterable" : "is-catalog-only",
        ].join(" ");
        const tabIdx = i === focusIdx ? "0" : "-1";
        const roleAttr = filterable ? ` role="link"` : ` aria-disabled="true"`;

        const groupParts = [];
        groupParts.push(`<rect class="year-hit" x="${{slotX.toFixed(1)}}" y="${{padT}}" width="${{step.toFixed(1)}}" height="${{innerH.toFixed(1)}}" rx="3" />`);

        if (hasLawsSeries) {{
          const pairW = groupedBarW * 2 + pairGap;
          const pairX = slotX + (step - pairW) / 2;
          if (p.leis > 0) {{
            const hL = Math.max(2, (p.leis / axisMax) * innerH);
            const topL = padT + innerH - hL;
            groupParts.push(`<rect class="year-bar year-bar-laws" x="${{pairX.toFixed(1)}}" y="${{topL.toFixed(1)}}" width="${{groupedBarW.toFixed(1)}}" height="${{hL.toFixed(1)}}" rx="1.5" fill="url(#laws-hatch)" />`);
          }}
          if (p.achados > 0) {{
            const hA = Math.max(2, (p.achados / axisMax) * innerH);
            const topA = padT + innerH - hA;
            groupParts.push(`<rect class="year-bar year-bar-achados" x="${{(pairX + groupedBarW + pairGap).toFixed(1)}}" y="${{topA.toFixed(1)}}" width="${{groupedBarW.toFixed(1)}}" height="${{hA.toFixed(1)}}" rx="1.5" fill="var(--accent)" />`);
          }}
        }} else if (p.achados > 0) {{
          const hA = Math.max(2, (p.achados / axisMax) * innerH);
          const topA = padT + innerH - hA;
          const barX = slotX + (step - singleBarW) / 2;
          groupParts.push(`<rect class="year-bar year-bar-achados" x="${{barX.toFixed(1)}}" y="${{topA.toFixed(1)}}" width="${{singleBarW.toFixed(1)}}" height="${{hA.toFixed(1)}}" rx="1.5" fill="var(--accent)" />`);
        }}

        parts.push(`<g class="${{cls}}" data-ano="${{p.year}}" data-index="${{i}}" tabindex="${{tabIdx}}"${{roleAttr}} aria-label="${{esc(info.ariaLabel)}}">${{groupParts.join("")}}</g>`);

        const showLabel = i === points.length - 1
          || (i % labelEvery === 0 && (points.length - 1 - i) >= Math.ceil(labelEvery * 0.6));
        if (showLabel) {{
          parts.push(`<text class="year-axis-label" x="${{(slotX + step / 2).toFixed(1)}}" y="${{H - 6}}" text-anchor="middle">${{p.year}}</text>`);
        }}
      }});

      svg.setAttribute("viewBox", `0 0 ${{W}} ${{H}}`);
      svg.innerHTML = parts.join("");

      const groups = Array.from(svg.querySelectorAll(".year-group"));
      function setRovingFocus(nextIdx) {{
        if (!groups.length) return;
        const clamped = Math.max(0, Math.min(groups.length - 1, nextIdx));
        groups.forEach((g, idx) => g.setAttribute("tabindex", idx === clamped ? "0" : "-1"));
        const target = groups[clamped];
        if (target && typeof target.focus === "function") target.focus();
        showYearTooltip(points[clamped], hasLawsSeries, target);
      }}

      groups.forEach((group, i) => {{
        const point = points[i];
        group.addEventListener("mouseenter", e => showYearTooltip(point, hasLawsSeries, group, e.clientX, e.clientY));
        group.addEventListener("mousemove", e => showYearTooltip(point, hasLawsSeries, group, e.clientX, e.clientY));
        group.addEventListener("focus", () => {{
          groups.forEach((g, idx) => g.setAttribute("tabindex", idx === i ? "0" : "-1"));
          showYearTooltip(point, hasLawsSeries, group);
        }});
        group.addEventListener("blur", e => {{
          const next = e && e.relatedTarget;
          if (!next || (typeof svg.contains === "function" && !svg.contains(next))) {{
            hideYearTooltip();
          }}
        }});
        group.addEventListener("touchstart", () => showYearTooltip(point, hasLawsSeries, group), {{ passive: true }});
        group.addEventListener("click", () => {{
          if (point.achados > 0) {{
            openYearFindings(point.year, point.achados);
          }} else {{
            showYearTooltip(point, hasLawsSeries, group);
          }}
        }});
        group.addEventListener("keydown", e => {{
          if (e.key === "Enter" || e.key === " ") {{
            if (typeof e.preventDefault === "function") e.preventDefault();
            if (point.achados > 0) {{
              openYearFindings(point.year, point.achados);
            }} else {{
              showYearTooltip(point, hasLawsSeries, group);
            }}
          }} else if (e.key === "ArrowLeft") {{
            if (typeof e.preventDefault === "function") e.preventDefault();
            setRovingFocus(i - 1);
          }} else if (e.key === "ArrowRight") {{
            if (typeof e.preventDefault === "function") e.preventDefault();
            setRovingFocus(i + 1);
          }} else if (e.key === "Home") {{
            if (typeof e.preventDefault === "function") e.preventDefault();
            setRovingFocus(0);
          }} else if (e.key === "End") {{
            if (typeof e.preventDefault === "function") e.preventDefault();
            setRovingFocus(groups.length - 1);
          }} else if (e.key === "Escape") {{
            if (typeof e.preventDefault === "function") e.preventDefault();
            hideYearTooltip();
          }}
        }});
      }});

      if (focusedYear > 0) {{
        const nextIdx = points.findIndex(p => p.year === focusedYear);
        if (nextIdx >= 0 && groups[nextIdx]) {{
          groups.forEach((g, idx) => g.setAttribute("tabindex", idx === nextIdx ? "0" : "-1"));
          if (typeof groups[nextIdx].focus === "function") groups[nextIdx].focus();
        }}
      }}

      if (!yearChartBound) {{
        yearChartBound = true;
        svg.addEventListener("mouseleave", () => hideYearTooltip());
        window.addEventListener("scroll", () => hideYearTooltip(), {{ passive: true }});
        document.addEventListener("pointerdown", e => {{
          const target = e && e.target;
          if (!target || (typeof svg.contains === "function" && !svg.contains(target))) {{
            hideYearTooltip();
          }}
        }});
      }}
    }}

    function renderExtractionChart() {{
      const total = Number(resumo.normas_no_catalogo || 0);
      const comTexto = Number(resumo.normas_com_texto || 0);
      const ext = (resumo.extracao && typeof resumo.extracao === "object") ? resumo.extracao : {{}};
      const metaEl = document.getElementById("extraction-meta");
      const chartEl = document.getElementById("extraction-chart");

      if (!Number.isFinite(total) || total <= 0) {{
        if (metaEl) metaEl.textContent = "Sem dados";
        renderDonutChart(chartEl, {{
          ariaLabel: "Extração de texto no catálogo",
          total: 0,
          totalLabel: "normas",
          slices: [],
          emptyMessage: "Sem dados de extração no catálogo.",
        }});
        return;
      }}

      const cachedNone = Number(ext.cached_none || 0);
      const rawNone = Number(ext.none || 0);
      const semTexto = cachedNone + rawNone;
      const placeholder = Number(ext.placeholder || 0);
      const noPdf = Number(ext.no_pdf || 0);
      const hasNoPdfSemUrl = ext.no_pdf_sem_url !== undefined && ext.no_pdf_sem_url !== null;
      const semUrl = hasNoPdfSemUrl ? Number(ext.no_pdf_sem_url) : 0;
      const absentPdfLabel = ext.skip_download === false
        ? "PDF indisponível no SAPL"
        : "PDF ausente localmente";

      const hasInvalidTotals =
        !Number.isFinite(comTexto) || comTexto < 0 || comTexto > total;
      const hasInvalidParts =
        !Number.isFinite(cachedNone) || cachedNone < 0 ||
        !Number.isFinite(rawNone) || rawNone < 0 ||
        !Number.isFinite(placeholder) || placeholder < 0 ||
        !Number.isFinite(noPdf) || noPdf < 0 ||
        (hasNoPdfSemUrl && (!Number.isFinite(semUrl) || semUrl < 0 || noPdf < semUrl));

      const downloadFalhou = hasInvalidParts ? 0 : (hasNoPdfSemUrl ? (noPdf - semUrl) : noPdf);
      const knownSum = comTexto + semTexto + downloadFalhou + placeholder + semUrl;
      const overrunsTotal = knownSum > total;

      if (hasInvalidTotals) {{
        if (metaEl) metaEl.textContent = "Dados inconsistentes";
        renderDonutChart(chartEl, {{
          ariaLabel: "Extração de texto no catálogo",
          total: 0,
          totalLabel: "normas",
          slices: [],
          warning: "Totais de extração inconsistentes no artefato.",
          emptyMessage: "Detalhamento de extração indisponível.",
        }});
        return;
      }}

      const faltam = Math.max(0, total - comTexto);
      if (metaEl) {{
        metaEl.textContent = `${{fmt(comTexto)}} / ${{fmt(total)}} (${{fmt(faltam)}} sem texto)`;
      }}

      if (hasInvalidParts || overrunsTotal) {{
        renderDonutChart(chartEl, {{
          ariaLabel: "Extração de texto no catálogo",
          total,
          totalLabel: total === 1 ? "norma" : "normas",
          slices: [
            {{ label: "Texto extraído", value: comTexto, color: "var(--pos)" }},
            {{ label: "Sem texto extraído", value: faltam, color: "var(--neg)" }},
          ],
          warning: "Detalhamento dos motivos de falha inconsistente no artefato; exibindo apenas totais reconciliados.",
        }});
        return;
      }}

      const slices = hasNoPdfSemUrl
        ? [
            {{ label: "Texto extraído", value: comTexto, color: "var(--pos)" }},
            {{ label: "PDF sem texto / ilegível", value: semTexto, color: "var(--neg)" }},
            {{ label: absentPdfLabel, value: downloadFalhou, color: "var(--chart-4)" }},
            {{ label: "Stub de migração", value: placeholder, color: "var(--chart-3)" }},
            {{ label: "Sem link de PDF", value: semUrl, color: "var(--chart-muted)" }},
          ]
        : [
            {{ label: "Texto extraído", value: comTexto, color: "var(--pos)" }},
            {{ label: "PDF sem texto / ilegível", value: semTexto, color: "var(--neg)" }},
            {{ label: "Sem PDF disponível", value: noPdf, color: "var(--chart-4)" }},
            {{ label: "Stub de migração", value: placeholder, color: "var(--chart-3)" }},
          ];
      const residual = total - knownSum;
      if (residual > 0) {{
        slices.push({{
          label: "Sem texto (motivo não informado)",
          value: residual,
          color: "var(--chart-5)",
        }});
      }}

      renderDonutChart(chartEl, {{
        ariaLabel: "Extração de texto no catálogo",
        total,
        totalLabel: total === 1 ? "norma" : "normas",
        slices,
        emptyMessage: "Sem dados de extração no catálogo.",
      }});
    }}

    function formatIsoDatePtBr(iso) {{
      if (typeof iso !== "string") return "";
      const m = /^(\\d{{4}})-(\\d{{2}})-(\\d{{2}})$/.exec(iso.trim());
      return m ? `${{m[3]}}/${{m[2]}}/${{m[1]}}` : iso;
    }}

    function formatLegislatureYears(item) {{
      const startMatch = typeof item.data_inicio === "string"
        ? /^(\\d{{4}})-/.exec(item.data_inicio.trim())
        : null;
      const endMatch = typeof item.data_fim === "string"
        ? /^(\\d{{4}})-/.exec(item.data_fim.trim())
        : null;
      if (startMatch && endMatch) {{
        return `${{startMatch[1]}}-${{endMatch[1]}}`;
      }}
      return item.rotulo || `${{item.numero}}ª Legislatura`;
    }}

    function formatLegislatureMayors(item) {{
      if (!item || !Array.isArray(item.prefeitos)) return "";
      return item.prefeitos
        .map(name => (typeof name === "string" ? name.trim() : ""))
        .filter(Boolean)
        .join(", ");
    }}

    function formatTextCoverage(comTexto, total) {{
      const catN = Number(total || 0);
      if (catN <= 0) return "—";
      const txtN = Number(comTexto || 0);
      const pct = ((txtN / catN) * 100).toLocaleString("pt-BR", {{
        minimumFractionDigits: 1,
        maximumFractionDigits: 1,
      }});
      return `${{fmt(txtN)}} / ${{fmt(catN)}} (${{pct}}%)`;
    }}

    function hasLegislatureData(legData) {{
      return Boolean(
        legData &&
        typeof legData === "object" &&
        Array.isArray(legData.legislaturas) &&
        legData.legislaturas.length > 0
      );
    }}

    function rankLegislatures(legData) {{
      if (!hasLegislatureData(legData)) return [];
      return [...legData.legislaturas].sort((a, b) =>
        (Number(b.achados || 0) - Number(a.achados || 0)) ||
        (Number(b.numero || 0) - Number(a.numero || 0))
      );
    }}

    function sortLegislaturesDesc(legData) {{
      if (!hasLegislatureData(legData)) return [];
      return [...legData.legislaturas].sort((a, b) =>
        (Number(b.numero || 0) - Number(a.numero || 0)) ||
        String(b.data_inicio || "").localeCompare(String(a.data_inicio || ""))
      );
    }}

    function renderLegislatureSourceHtml(legData) {{
      const parts = [];
      const sourceLinks = [];
      const fonte = legData.fonte || {{}};
      if (fonte.url) {{
        sourceLinks.push(
          `<a href="${{esc(fonte.url)}}" target="_blank" rel="noopener noreferrer">SAPL (legislaturas oficiais)</a>`
        );
      }}
      const fontePrefeitos = legData.fonte_prefeitos || {{}};
      if (fontePrefeitos.url) {{
        sourceLinks.push(
          `<a href="${{esc(fontePrefeitos.url)}}" target="_blank" rel="noopener noreferrer">Prefeitura (galeria de prefeitos)</a>`
        );
      }}
      if (sourceLinks.length) {{
        const label = sourceLinks.length > 1 ? "Fontes" : "Fonte";
        parts.push(`<span>${{label}}: ${{sourceLinks.join(" · ")}}</span>`);
      }}
      if (legData.dados_ate) {{
        parts.push(`<span>Dados até ${{esc(formatIsoDatePtBr(legData.dados_ate))}}</span>`);
      }}
      if (Array.isArray(legData.overrides_aplicados) && legData.overrides_aplicados.length) {{
        const normas = legData.overrides_aplicados.map(o => o.norma).filter(Boolean).join(", ");
        if (normas) {{
          parts.push(`<span>Ajuste documental de data: ${{esc(normas)}}</span>`);
        }}
      }}
      return parts.join("");
    }}

    function renderHomeLegislatures() {{
      const panel = document.getElementById("home-legislature-panel");
      if (!panel) return;
      const legData = resumo.achados_por_legislatura;
      if (!hasLegislatureData(legData)) {{
        panel.hidden = true;
        return;
      }}
      panel.hidden = false;

      const ranked = rankLegislatures(legData);
      const topRows = ranked.slice(0, 3);
      const maxCount = topRows.reduce((m, item) => Math.max(m, Number(item.achados || 0)), 0);

      const metaEl = document.getElementById("home-legislature-meta");
      if (metaEl) metaEl.textContent = `Top ${{topRows.length}} de ${{ranked.length}} legislaturas`;

      const chartEl = document.getElementById("home-legislature-chart");
      if (chartEl) {{
        chartEl.innerHTML = topRows.map(item => {{
          const count = Number(item.achados || 0);
          const widthPct = maxCount > 0 && count > 0
            ? ((count / maxCount) * 100).toFixed(2)
            : "0";
          const years = formatLegislatureYears(item);
          const mayors = formatLegislatureMayors(item);
          const badgeHtml = item.em_andamento
            ? `<span class="badge muted">Em andamento</span>`
            : "";
          return `
            <li class="legislature-bar-item">
              <div class="legislature-bar-head">
                <span class="legislature-bar-term">${{esc(years)}}</span>
                ${{mayors ? `<span class="legislature-bar-mayor">${{esc(mayors)}}</span>` : ""}}
                ${{badgeHtml}}
              </div>
              <span class="legislature-bar-count">${{fmt(count)}}</span>
              <div class="legislature-bar-track" aria-hidden="true">
                <div class="legislature-bar-fill" style="width:${{widthPct}}%"></div>
              </div>
            </li>
          `;
        }}).join("");
      }}

      const sourceEl = document.getElementById("home-legislature-source");
      if (sourceEl) {{
        sourceEl.innerHTML = renderLegislatureSourceHtml(legData);
      }}
    }}

    function renderLegislatures() {{
      const panel = document.getElementById("legislature-panel");
      if (!panel) return;
      const legData = resumo.achados_por_legislatura;
      if (!hasLegislatureData(legData)) {{
        panel.hidden = true;
        return;
      }}
      panel.hidden = false;

      const sorted = sortLegislaturesDesc(legData);
      const unid = legData.periodo_nao_identificado;
      const includeUnid = Boolean(
        unid && (Number(unid.normas_catalogo || 0) > 0 || Number(unid.achados || 0) > 0)
      );
      const allRows = includeUnid ? [...sorted, {{ ...unid, _unidentified: true }}] : sorted;
      const maxCount = allRows.reduce((m, item) => Math.max(m, Number(item.achados || 0)), 0);

      const metaEl = document.getElementById("legislature-meta");
      if (metaEl) {{
        const legLabel = sorted.length === 1 ? "1 legislatura" : `${{fmt(sorted.length)}} legislaturas`;
        metaEl.textContent = includeUnid
          ? `${{legLabel}} + período não identificado`
          : legLabel;
      }}

      const chartEl = document.getElementById("legislature-chart");
      if (chartEl) {{
        chartEl.innerHTML = allRows.map(item => {{
          const isUnid = Boolean(item._unidentified);
          const count = Number(item.achados || 0);
          const widthPct = maxCount > 0 && count > 0
            ? ((count / maxCount) * 100).toFixed(2)
            : "0";
          const term = isUnid
            ? (item.rotulo || "Período não identificado")
            : formatLegislatureYears(item);
          const mayors = !isUnid ? formatLegislatureMayors(item) : "";
          const badgeHtml = !isUnid && item.em_andamento
            ? `<span class="badge muted">Em andamento</span>`
            : "";
          const catCount = Number(item.normas_catalogo || 0);
          const coverageText = catCount > 0
            ? `Com texto extraído: ${{formatTextCoverage(item.normas_com_texto, catCount)}}`
            : "Cobertura indisponível";
          const affectedCount = Number(item.normas_afetadas || 0);
          const affectedText = affectedCount === 1
            ? "1 norma afetada"
            : `${{fmt(affectedCount)}} normas afetadas`;
          const innerHtml = `
            <div class="legislature-bar-head">
              <span class="legislature-bar-term">${{esc(term)}}</span>
              ${{mayors ? `<span class="legislature-bar-mayor">${{esc(mayors)}}</span>` : ""}}
              ${{badgeHtml}}
            </div>
            <span class="legislature-bar-count">${{fmt(count)}}</span>
            <div class="legislature-bar-track" aria-hidden="true">
              <div class="legislature-bar-fill" style="width:${{widthPct}}%"></div>
            </div>
            <div class="legislature-bar-meta">
              <span>${{esc(coverageText)}}</span>
              <span>${{esc(affectedText)}}</span>
            </div>
          `;
          const legNum = Number(item.numero);
          if (
            !isUnid &&
            count > 0 &&
            Number.isInteger(legNum) &&
            legNum > 0 &&
            validAuditLegs.has(legNum) &&
            rowCountByLeg.get(legNum) === count
          ) {{
            const href = buildFindingsHash({{ leg: legNum }});
            return `<li class="legislature-bar-item"><a class="legislature-bar-link" href="${{esc(href)}}">${{innerHtml}}</a></li>`;
          }}
          return `<li class="legislature-bar-item${{isUnid ? " is-unidentified" : ""}}">${{innerHtml}}</li>`;
        }}).join("");
      }}

      const sourceEl = document.getElementById("legislature-source");
      if (sourceEl) {{
        sourceEl.innerHTML = renderLegislatureSourceHtml(legData);
      }}
    }}

    function rowMatchesLegislature(r, legNum) {{
      if (!legNum) return true;
      return Number.isInteger(r.legislatura) && r.legislatura === legNum;
    }}

    function filteredRows() {{
      const q = state.q.trim().toLowerCase();
      return rows.filter(r => {{
        if (state.sev && catSev(r.categoria) !== state.sev) return false;
        if (state.cat && r.categoria !== state.cat) return false;
        if (state.leg && !rowMatchesLegislature(r, state.leg)) return false;
        if (state.tipo && r.tipo !== state.tipo) return false;
        if (state.ano && r.ano !== state.ano) return false;
        if (state.lei && r.origin_law_id !== state.lei) return false;
        if (q) {{
          const evHay = (r.evidencias || [])
            .map(ev => `${{ev.trecho_exato}} ${{ev.snapshot}} ${{ev.sha256}} ${{ev.ponteiro_json}}`)
            .join(" ");
          const hay = `${{r.id}} ${{r.norma_origem}} ${{r.norma_alvo}} ${{r.detalhe}} ${{r.trecho}} ${{r.teorema}} ${{r.extracao}} ${{evHay}}`.toLowerCase();
          if (!hay.includes(q)) return false;
        }}
        return true;
      }});
    }}

    function renderGlossary() {{
      const el = document.getElementById("glossary");
      if (!el) return;
      const counts = {{}};
      for (const r of rows) counts[r.categoria] = (counts[r.categoria] || 0) + 1;
      const entries = Object.entries(counts).sort((a, b) => b[1] - a[1]);
      const metaEl = document.getElementById("glossary-count");
      if (metaEl) {{
        metaEl.textContent = entries.length
          ? `${{fmt(entries.length)}} ${{entries.length === 1 ? "categoria" : "categorias"}} · `
          : "";
      }}
      if (!entries.length) {{
        el.innerHTML = `<p class="glossary-empty">Nenhuma categoria registrada na auditoria atual.</p>`;
        return;
      }}
      el.innerHTML = `<dl class="glossary-list">${{entries.map(([cat]) => `
        <div class="glossary-item">
          <dt class="glossary-term">${{esc(catLabel(cat))}}</dt>
          <dd class="glossary-desc">${{esc(catDesc(cat))}}</dd>
        </div>
      `).join("")}}</dl>`;
    }}

    function syncFindingsQueryHash() {{
      const hash = String(location.hash || "");
      const hasAnyFilter = !!(
        state.lei > 0 || state.sev || state.cat || state.leg > 0 || state.tipo || state.ano > 0 || state.q.trim() || state.sort
      );
      if (activeView !== "findings" && !hasAnyFilter && !hash.startsWith("#achados?") && !hash.startsWith("#auditoria?")) {{
        return;
      }}
      const target = buildFindingsHash(currentListFilters());
      if (hash !== target) {{
        history.replaceState(null, "", target);
      }}
    }}

    function renderFilterBar() {{
      const bar = document.getElementById("active-filters");
      const chips = [];
      if (state.lei) chips.push(["lei", `Norma: ${{originLawLabels.get(state.lei) || `#${{state.lei}}`}}`]);
      if (state.sev) chips.push(["sev", `Severidade: ${{sevLabel(state.sev)}}`]);
      if (state.cat) chips.push(["cat", `Categoria: ${{catLabel(state.cat)}}`]);
      if (state.leg) {{
        const legItem = legislatureByNum.get(state.leg);
        const legLabel = legItem ? formatLegislatureYears(legItem) : `${{state.leg}}ª Legislatura`;
        chips.push(["leg", `Legislatura: ${{legLabel}}`]);
      }}
      if (state.tipo) chips.push(["tipo", `Tipo: ${{TIPO_LABELS[state.tipo] || state.tipo}}`]);
      if (state.ano) chips.push(["ano", `Ano: ${{state.ano}}`]);
      if (state.q.trim()) chips.push(["q", `Busca: "${{state.q.trim()}}"`]);

      if (!chips.length) {{
        bar.style.display = "none";
        bar.innerHTML = "";
        return;
      }}
      bar.style.display = "flex";
      bar.innerHTML =
        chips.map(([k, label]) => `<span class="chip">${{esc(label)}} <button type="button" data-clear="${{k}}" aria-label="Remover filtro ${{esc(label)}}">×</button></span>`).join("") +
        `<button class="btn-ghost" id="clear-all" type="button" style="margin-left:auto">Limpar</button>`;

      bar.querySelectorAll("button[data-clear]").forEach(btn => {{
        btn.addEventListener("click", () => {{
          const k = btn.dataset.clear;
          if (k === "ano") state.ano = 0;
          else if (k === "lei") state.lei = 0;
          else if (k === "leg") state.leg = 0;
          else state[k] = "";
          syncFindingsQueryHash();
          state.page = 1;
          render();
        }});
      }});
      document.getElementById("clear-all").addEventListener("click", () => {{
        state.q = ""; state.sev = ""; state.cat = ""; state.leg = 0; state.tipo = ""; state.ano = 0; state.lei = 0; state.page = 1;
        syncFindingsQueryHash();
        render();
      }});
    }}

    function isSameNormTarget(r, origId, targId) {{
      if (origId > 0 && targId > 0) return origId === targId;
      if (origId > 0 || targId > 0) return false;
      if (r.norma_alvo !== r.norma_origem) return false;
      const uOrig = String(r.url_origem || "").trim();
      const uTarg = String(r.url_alvo || "").trim();
      return !uOrig || !uTarg || uOrig === uTarg;
    }}

    function renderNormLink(label, lawId, externalUrl, findingId) {{
      const text = esc(label);
      const url = String(externalUrl || "").trim();
      if (DATA.catalog_count > 0 && Number.isSafeInteger(lawId) && lawId > 0) {{
        const href = auditNormHref(lawId, findingId);
        const saplAttr = url ? ` data-sapl-url="${{esc(url)}}"` : "";
        return `<a href="${{esc(href)}}" data-open-id="${{lawId}}" data-finding-id="${{esc(findingId)}}"${{saplAttr}}>${{text}}</a>`;
      }}
      if (url) {{
        return `<a href="${{esc(url)}}" target="_blank" rel="noopener noreferrer">${{text}}</a>`;
      }}
      return text;
    }}

    function compareNaturalId(a, b) {{
      const sa = String(a ?? "");
      const sb = String(b ?? "");
      if (sa === sb) return 0;
      const cmp = sa.localeCompare(sb, "pt-BR", {{ numeric: true }});
      if (cmp !== 0) return cmp;
      return sa < sb ? -1 : 1;
    }}

    function compareFindingTieBreak(a, b) {{
      const idCmp = compareNaturalId(a && a.id, b && b.id);
      if (idCmp !== 0) return idCmp;
      return (rowInputOrder.get(a) ?? 0) - (rowInputOrder.get(b) ?? 0);
    }}

    function parseFindingOriginNorm(row) {{
      const label = String((row && row.norma_origem) || "").trim();
      const m = /^([A-Z]+)\\s+(.+?)\\/(\\d{{4}})$/.exec(label);
      if (!m) return null;
      const tipo = m[1];
      const rawNum = m[2].trim();
      const year = Number(m[3]);
      if (!rawNum || !Number.isInteger(year) || year <= 0) return null;
      return {{ tipo, num: parseLawNumber(rawNum), year }};
    }}

    function parseFindingYear(row) {{
      const y = Number(row && row.ano);
      return Number.isInteger(y) && y > 0 ? y : 0;
    }}

    function compareFindings(a, b, key, dir) {{
      const mult = dir === "desc" ? -1 : 1;
      if (key === "sev") {{
        const sa = SEVERITY_RANK[catSev(a && a.categoria)] || 0;
        const sb = SEVERITY_RANK[catSev(b && b.categoria)] || 0;
        if (sa !== sb) return (sa - sb) * mult;
      }} else if (key === "norma") {{
        const na = parseFindingOriginNorm(a);
        const nb = parseFindingOriginNorm(b);
        if (!na && !nb) return compareFindingTieBreak(a, b);
        if (!na) return 1;
        if (!nb) return -1;
        let cmp = na.tipo < nb.tipo ? -1 : (na.tipo > nb.tipo ? 1 : 0);
        if (cmp === 0) cmp = na.num - nb.num;
        if (cmp === 0) cmp = na.year - nb.year;
        if (cmp !== 0) return cmp * mult;
      }} else if (key === "ano") {{
        const ya = parseFindingYear(a);
        const yb = parseFindingYear(b);
        if (!ya && !yb) return compareFindingTieBreak(a, b);
        if (!ya) return 1;
        if (!yb) return -1;
        if (ya !== yb) return (ya - yb) * mult;
      }} else if (key === "cat") {{
        const ca = String(catLabel(a && a.categoria) || "").trim();
        const cb = String(catLabel(b && b.categoria) || "").trim();
        if (!ca && !cb) return compareFindingTieBreak(a, b);
        if (!ca) return 1;
        if (!cb) return -1;
        const cmp = ca.localeCompare(cb, "pt-BR");
        if (cmp !== 0) return cmp * mult;
      }}
      return compareFindingTieBreak(a, b);
    }}

    function renderTable() {{
      const list = filteredRows();
      if (FINDINGS_SORT_DEFAULTS.has(state.sort)) {{
        list.sort((a, b) => compareFindings(a, b, state.sort, state.dir));
      }}
      const {{ slice }} = paginateList(list, state, {{
        info: "page-info",
        prev: "prev-btn",
        next: "next-btn",
      }});

      document.getElementById("match-count").textContent =
        `${{list.length.toLocaleString("pt-BR")}} / ${{rows.length.toLocaleString("pt-BR")}}`;

      const tbody = document.getElementById("tbody");
      if (!rows.length) {{
        tbody.innerHTML = `<div class="empty">Nenhum achado registrado na auditoria atual.</div>`;
      }} else if (!slice.length) {{
        tbody.innerHTML = `<div class="empty">Nenhum achado encontrado com esses filtros.</div>`;
      }} else {{
        tbody.innerHTML = slice.map(r => {{
          const rawOrigId = r.origin_link_id != null ? r.origin_link_id : r.origin_law_id;
          const origId = Number.isSafeInteger(rawOrigId) && rawOrigId > 0 ? rawOrigId : 0;
          const targId = Number.isSafeInteger(r.target_link_id) && r.target_link_id > 0 ? r.target_link_id : 0;
          const origemHtml = renderNormLink(r.norma_origem, origId, r.url_origem, r.id);
          const alvoHtml = r.norma_alvo && !isSameNormTarget(r, origId, targId)
            ? ` para ${{renderNormLink(r.norma_alvo, targId, r.url_alvo, r.id)}}`
            : "";
          const scopeHtml = renderScopeBadge(r);
          const evs = Array.isArray(r.evidencias) ? r.evidencias : [];
          const evidenceHtml = evs.length
            ? `<div class="evidence-list">${{evs.map((ev, evIdx) => {{
                const evKey = `${{r.id}}:${{evIdx}}`;
                const canOpenPassage = DATA.catalog_count > 0 && evidenceByKey.has(evKey);
                const actionHtml = canOpenPassage
                  ? `<div class="evidence-actions"><a class="evidence-link" href="${{esc(auditPassageHref(r.id, evIdx))}}" data-open-id="${{ev.source_id}}" data-evidence-key="${{esc(evKey)}}">Ver trecho na norma</a></div>`
                  : "";
                return `
                <div class="evidence-item">
                  <div class="evidence-quote">“${{esc(ev.trecho_exato)}}”</div>
                  <div class="evidence-meta" title="${{esc(ev.sha256 ? `SHA-256: ${{ev.sha256}}` : "")}}">${{esc(formatEvidenceLoc(ev))}}</div>
                  ${{actionHtml}}
                </div>
              `;
              }}).join("")}}</div>`
            : (r.trecho ? `<div class="snippet">${{esc(r.trecho)}}</div>` : "");
          const sev = catSev(r.categoria);
          const label = evLabel(r.evidencia);
          const evBadgeHtml = label
            ? `<span class="badge ev-badge ${{evClass(r.evidencia)}}">${{esc(label)}}</span>`
            : "";
          const evDescHtml = label
            ? `<span class="ev-desc">${{esc(evDesc(r.evidencia))}}</span>`
            : "";
          const footHtml = (evBadgeHtml || scopeHtml)
            ? `<footer class="finding-foot">
              ${{evBadgeHtml}}
              ${{scopeHtml}}
              ${{evDescHtml}}
            </footer>`
            : "";
          const qualityWarningHtml = renderFindingQualityWarning(r);
          return `
          <article class="finding-card">
            <header class="finding-head">
              <span class="finding-id num">${{esc(r.id)}}</span>
              <span class="tag" title="${{esc(catDesc(r.categoria))}}">
                <span class="sev-dot sev-${{sev}}" aria-hidden="true"></span>
                <span class="sev-label sev-text-${{sev}}">${{esc(sevLabel(sev))}}</span>
                <span class="tag-sep" aria-hidden="true">·</span>
                ${{esc(catLabel(r.categoria))}}
              </span>
              <span class="finding-laws">${{origemHtml}}${{alvoHtml}}</span>
              <span class="badge muted">${{esc(topicLabel(r.tema))}}</span>
              <span class="finding-year num">${{r.ano || "—"}}</span>
            </header>
            <p class="finding-detail">${{esc(r.detalhe)}}</p>
            ${{evidenceHtml}}
            ${{qualityWarningHtml}}
            ${{footHtml}}
          </article>
        `;
        }}).join("");
      }}
    }}

    function renderAuditCharts() {{
      renderCatChart();
      renderYearChart();
      renderExtractionChart();
      renderLegislatures();
    }}

    function render() {{
      syncAuditControls();
      renderFilterBar();
      renderTable();
    }}

    let activeView = "home";
    let pendingFocusFindingsHeading = false;

    renderStats();
    initAuditFilters();
    renderHomeLegislatures();
    renderAuditCharts();
    renderGlossary();
    render();
    window.addEventListener("resize", () => {{
      if (activeView === "audit") {{
        renderYearChart();
      }}
    }});

    const auditSevSelect = document.getElementById("audit-sev");
    if (auditSevSelect) {{
      auditSevSelect.addEventListener("change", e => {{
        state.sev = e.target.value;
        state.page = 1;
        syncFindingsQueryHash();
        render();
      }});
    }}
    const auditCatSelect = document.getElementById("audit-cat");
    if (auditCatSelect) {{
      auditCatSelect.addEventListener("change", e => {{
        state.cat = e.target.value;
        state.page = 1;
        syncFindingsQueryHash();
        render();
      }});
    }}
    const auditLegSelect = document.getElementById("audit-leg");
    if (auditLegSelect) {{
      auditLegSelect.addEventListener("change", e => {{
        state.leg = Number(e.target.value) || 0;
        state.page = 1;
        syncFindingsQueryHash();
        render();
      }});
    }}
    const auditTipoSelect = document.getElementById("audit-tipo");
    if (auditTipoSelect) {{
      auditTipoSelect.addEventListener("change", e => {{
        state.tipo = e.target.value;
        state.page = 1;
        syncFindingsQueryHash();
        render();
      }});
    }}
    const auditAnoSelect = document.getElementById("audit-ano");
    if (auditAnoSelect) {{
      auditAnoSelect.addEventListener("change", e => {{
        state.ano = Number(e.target.value) || 0;
        state.page = 1;
        syncFindingsQueryHash();
        render();
      }});
    }}
    function setFindingsSort(sort, dir) {{
      navigateHash(buildFindingsHash({{ ...currentListFilters(), sort, dir }}));
    }}
    const auditSortSelect = document.getElementById("audit-sort");
    if (auditSortSelect) {{
      auditSortSelect.addEventListener("change", e => {{
        const val = String(e.target.value || "");
        if (!val) {{
          setFindingsSort("", "");
          return;
        }}
        const [key, dir] = val.split(":");
        if (FINDINGS_SORT_DEFAULTS.has(key)) {{
          setFindingsSort(key, dir);
        }} else {{
          setFindingsSort("", "");
        }}
      }});
    }}

    const searchInput = document.getElementById("q");
    searchInput.addEventListener("input", e => {{
      state.q = e.target.value;
      state.page = 1;
      syncFindingsQueryHash();
      renderFilterBar();
      renderTable();
    }});
    document.getElementById("prev-btn").addEventListener("click", () => {{
      if (state.page > 1) {{ state.page--; renderTable(); }}
    }});
    document.getElementById("next-btn").addEventListener("click", () => {{
      state.page++; renderTable();
    }});

    // --- Catálogo de leis + busca full-text em shards ---
    const STOPWORDS = new Set([
      "que","para","com","dos","das","nos","nas","por","uma","uns","umas",
      "pelo","pela","pelos","pelas","como","mais","mas","nao","seu","sua",
      "seus","suas","esta","este","isto","isso","aquele","aquela","entre",
      "sobre","ate","sem","sob","aos","foi","sao","ser","tem","ter","num","numa"
    ]);
    const catState = {{
      laws: null,
      loading: false,
      q: "",
      tema: "",
      tipo: "",
      ano: 0,
      status: "",
      qualidade: "",
      sort: "",
      dir: "",
      page: 1,
      ftIds: null,
      ftTokens: [],
      ftBusy: false,
      ftError: false,
    }};
    const shardCache = new Map();
    const txtCache = new Map();

    function setCatalogBusy(busy) {{
      const el = document.getElementById("catalog-results");
      if (el) el.setAttribute("aria-busy", busy ? "true" : "false");
    }}

    function renderTableSkeleton(message, rowCount = 4) {{
      const widths = [
        ["72%", "70%", "88%", "68%", "72%", "45%"],
        ["64%", "70%", "74%", "62%", "66%", "40%"],
        ["78%", "70%", "92%", "64%", "70%", "48%"],
        ["68%", "70%", "80%", "66%", "68%", "42%"],
      ];
      const rowsHtml = Array.from({{ length: rowCount }}, (_, i) => {{
        const w = widths[i % widths.length];
        return `<tr class="skeleton-row" aria-hidden="true">${{w.map(pct => `<td><span class="skeleton-line" style="width:${{pct}}"></span></td>`).join("")}}</tr>`;
      }}).join("");
      return `<tr><td colspan="6" class="skeleton-status">${{esc(message)}}</td></tr>${{rowsHtml}}`;
    }}

    function renderModalSkeleton(message) {{
      return `<div class="skeleton-status" style="text-align:left;padding:0 0 10px">${{esc(message)}}</div>`
        + `<span class="skeleton-line" style="width:92%;margin-bottom:8px" aria-hidden="true"></span>`
        + `<span class="skeleton-line" style="width:78%;margin-bottom:8px" aria-hidden="true"></span>`
        + `<span class="skeleton-line" style="width:85%" aria-hidden="true"></span>`;
    }}

    function normAscii(s) {{
      return String(s || "").toLowerCase().normalize("NFKD").replace(/[\\u0300-\\u036f]/g, "");
    }}
    function tokenizeQuery(q) {{
      const matches = normAscii(q).match(/[a-z0-9]{{3,}}/g) || [];
      return [...new Set(matches.filter(t => !STOPWORDS.has(t) && t.length <= 32))];
    }}
    function fnv1a32(tok) {{
      let h = 2166136261 >>> 0;
      for (let i = 0; i < tok.length; i++) {{
        h ^= tok.charCodeAt(i) & 0xff;
        h = Math.imul(h, 16777619) >>> 0;
      }}
      return h >>> 0;
    }}
    async function fetchShard(idx) {{
      if (shardCache.has(idx)) return shardCache.get(idx);
      const hex = idx.toString(16).padStart(2, "0");
      const p = fetch(`search/${{hex}}.json`)
        .then(r => {{
          if (!r.ok) throw new Error(`HTTP ${{r.status}}`);
          return r.json();
        }})
        .catch(err => {{
          shardCache.delete(idx);
          throw err;
        }});
      shardCache.set(idx, p);
      return p;
    }}
    let catalogPromise = null;
    function loadCatalog() {{
      if (catState.laws) return Promise.resolve(catState.laws);
      if (catalogPromise) return catalogPromise;
      catState.loading = true;
      if (activeView === "catalog") {{
        setCatalogBusy(true);
        document.getElementById("law-tbody").innerHTML = renderTableSkeleton("Carregando catálogo de leis...");
      }}
      catalogPromise = (async () => {{
        try {{
          const res = await fetch("laws.json");
          if (!res.ok) throw new Error(res.statusText || `HTTP ${{res.status}}`);
          const laws = await res.json();
          catState.laws = laws;
          catalogLawsById.clear();
          for (const l of laws) catalogLawsById.set(l.id, l);
          const years = [...new Set(laws.map(l => l.y).filter(Boolean))].sort((a, b) => b - a);
          const sel = document.getElementById("law-ano");
          sel.innerHTML = `<option value="0">Todos os anos</option>` + years.map(y => `<option value="${{y}}">${{y}}</option>`).join("");
          const topicCounts = {{}};
          for (const l of laws) {{
            const k = l.c || "outros";
            topicCounts[k] = (topicCounts[k] || 0) + 1;
          }}
          const topicKeys = Object.keys(topicCounts).sort((a, b) => topicCounts[b] - topicCounts[a]);
          const temaSel = document.getElementById("law-tema");
          temaSel.innerHTML = `<option value="">Todos os temas</option>` + topicKeys.map(k =>
            `<option value="${{esc(k)}}">${{esc(topicLabel(k))}} (${{fmt(topicCounts[k])}})</option>`
          ).join("");
          return laws;
        }} catch (err) {{
          if (activeView === "catalog") {{
            setCatalogBusy(false);
            document.getElementById("law-tbody").innerHTML = `<tr><td colspan="6" class="empty">Não foi possível carregar laws.json.</td></tr>`;
          }}
          throw err;
        }} finally {{
          catState.loading = false;
          catalogPromise = null;
          if (catState.laws && activeView === "catalog") {{
            renderCatalog();
          }} else if (!catState.ftBusy) {{
            setCatalogBusy(false);
          }}
        }}
      }})();
      return catalogPromise;
    }}
    let ftReqSeq = 0;
    let ftTimer = null;
    async function runFullTextSearch(rawQ, expectedSeq) {{
      const seq = typeof expectedSeq === "number" ? expectedSeq : ++ftReqSeq;
      const tokens = tokenizeQuery(rawQ);
      catState.ftTokens = tokens;
      if (!tokens.length) {{
        if (seq !== ftReqSeq) return;
        catState.ftIds = null;
        catState.ftBusy = false;
        catState.ftError = false;
        renderCatalog();
        return;
      }}
      catState.ftBusy = true;
      catState.ftError = false;
      renderCatalog();
      const shardIds = [...new Set(tokens.map(t => fnv1a32(t) & 63))];
      let loaded;
      try {{
        loaded = await Promise.all(shardIds.map(fetchShard));
      }} catch (_err) {{
        if (seq !== ftReqSeq) return;
        catState.ftIds = null;
        catState.ftBusy = false;
        catState.ftError = true;
        renderCatalog();
        return;
      }}
      if (seq !== ftReqSeq) return;
      const byShard = new Map(shardIds.map((id, i) => [id, loaded[i]]));
      let acc = null;
      for (const tok of tokens) {{
        const shard = byShard.get(fnv1a32(tok) & 63) || {{}};
        const hits = shard[tok] || [];
        if (acc === null) {{
          acc = new Set(hits);
        }} else {{
          const next = new Set();
          for (const id of hits) if (acc.has(id)) next.add(id);
          acc = next;
        }}
        if (acc.size === 0) break;
      }}
      catState.ftIds = acc || new Set();
      catState.ftBusy = false;
      catState.ftError = false;
      renderCatalog();
    }}
    function filteredLaws() {{
      if (!catState.laws) return [];
      const qRaw = normAscii(catState.q.trim());
      return catState.laws.filter(l => {{
        if (catState.tema && (l.c || "outros") !== catState.tema) return false;
        if (catState.tipo && l.t !== catState.tipo) return false;
        if (catState.ano && l.y !== catState.ano) return false;
        if (catState.status === "vigente" && l.r) return false;
        if (catState.status === "revogada" && !l.r) return false;
        if (catState.status === "achados" && l.f === 0) return false;
        if (catState.status === "sem_texto" && l.x === 1) return false;
        if (catState.qualidade && qualityBand(l) !== catState.qualidade) return false;
        if (qRaw) {{
          const metaHit = normAscii(`${{l.t}} ${{l.n}}/${{l.y}} ${{l.e}}`).includes(qRaw);
          const ftHit = catState.ftIds ? catState.ftIds.has(l.id) : false;
          if (!metaHit && !ftHit) return false;
        }}
        return true;
      }});
    }}
    function parseLawNumber(n) {{
      const digits = String(n ?? "").replace(/[^0-9]/g, "");
      return digits ? Number(digits) : 0;
    }}
    function isoDateOrEmpty(d) {{
      const s = String(d ?? "").trim();
      return /^\\d{{4}}-\\d{{2}}-\\d{{2}}$/.test(s) ? s : "";
    }}
    function compareCatalogLaws(a, b, key, dir) {{
      const mult = dir === "desc" ? -1 : 1;
      if (key === "norma") {{
        const ta = String(a.t || "");
        const tb = String(b.t || "");
        let cmp = ta < tb ? -1 : (ta > tb ? 1 : 0);
        if (cmp === 0) cmp = parseLawNumber(a.n) - parseLawNumber(b.n);
        if (cmp === 0) cmp = (Number(a.y) || 0) - (Number(b.y) || 0);
        if (cmp !== 0) return cmp * mult;
      }} else if (key === "data") {{
        const da = isoDateOrEmpty(a.d);
        const db = isoDateOrEmpty(b.d);
        if (!da && !db) return (Number(a.id) || 0) - (Number(b.id) || 0);
        if (!da) return 1;
        if (!db) return -1;
        if (da !== db) return (da < db ? -1 : 1) * mult;
      }} else if (key === "achados") {{
        const cmp = (Number(a.f) || 0) - (Number(b.f) || 0);
        if (cmp !== 0) return cmp * mult;
      }}
      return (Number(a.id) || 0) - (Number(b.id) || 0);
    }}
    function syncCatalogSortControls() {{
      const sel = document.getElementById("law-sort");
      const expectedVal = catState.sort ? `${{catState.sort}}:${{catState.dir}}` : "";
      if (sel && sel.value !== expectedVal) {{
        sel.value = expectedVal;
      }}
      for (const key of CATALOG_SORT_DEFAULTS.keys()) {{
        const th = document.getElementById(`cat-th-${{key}}`);
        if (!th) continue;
        th.setAttribute(
          "aria-sort",
          catState.sort === key ? (catState.dir === "asc" ? "ascending" : "descending") : "none"
        );
      }}
    }}
    function renderCatalog() {{
      if (!catState.laws) return;
      const list = filteredLaws();
      if (CATALOG_SORT_DEFAULTS.has(catState.sort)) {{
        list.sort((a, b) => compareCatalogLaws(a, b, catState.sort, catState.dir));
      }}
      const total = list.length;
      const {{ slice }} = paginateList(list, catState, {{
        info: "law-page-info",
        prev: "law-prev-btn",
        next: "law-next-btn",
      }});
      const statusSuffix = catState.ftBusy
        ? " · buscando no texto integral..."
        : (catState.ftError ? " · busca no texto indisponível" : "");
      setCatalogBusy(catState.loading || catState.ftBusy);
      const countText = total === catState.laws.length
        ? `${{fmt(total)}} leis`
        : `${{fmt(total)}} / ${{fmt(catState.laws.length)}} leis`;
      document.getElementById("cat-law-meta").textContent = `${{countText}}${{statusSuffix}}`;
      const tbody = document.getElementById("law-tbody");
      if (!slice.length) {{
        if (catState.ftBusy) {{
          tbody.innerHTML = renderTableSkeleton("Buscando no texto integral das leis...", 3);
        }} else {{
          tbody.innerHTML = `<tr><td colspan="6" class="empty">Nenhuma lei encontrada com esses filtros.</td></tr>`;
        }}
      }} else {{
        tbody.innerHTML = slice.map(l => {{
          const label = `${{l.t}} ${{l.n}}/${{l.y}}`;
          const statusHtml = l.r
            ? `<span class="badge rev" title="Revogada por ${{esc(l.r)}}">Revogada</span>`
            : `<span class="badge ok">Em vigor</span>`;
          const qualHtml = qualityBadgeHtml(l);
          const achHtml = l.f > 0
            ? `<a class="badge-btn" href="${{esc(auditLawHref(l.id))}}">${{l.f}}</a>`
            : `<span style="color:var(--text-muted)">0</span>`;
          return `
            <tr class="law-row" data-open-id="${{l.id}}">
              <td class="norma">
                <a class="catalog-law-link" href="${{esc(l.u || "#")}}" data-open-id="${{l.id}}">${{esc(label)}}</a>
              </td>
              <td class="num" style="white-space:nowrap">${{esc(l.d || String(l.y))}}</td>
              <td>
                <div>${{esc(l.e || "(sem ementa)")}}</div>
                <div style="margin-top:3px"><span class="badge muted">${{esc(topicLabel(l.c))}}</span></div>
              </td>
              <td>${{statusHtml}}</td>
              <td>${{qualHtml}}</td>
              <td class="r">${{achHtml}}</td>
            </tr>`;
        }}).join("");
      }}
    }}

    const catalogSearchInput = document.getElementById("law-q");
    if (catalogSearchInput) {{
      catalogSearchInput.addEventListener("input", e => {{
        clearTimeout(ftTimer);
        const seq = ++ftReqSeq;
        catState.q = e.target.value;
        catState.page = 1;
        catState.ftIds = null;
        catState.ftError = false;
        const tokens = tokenizeQuery(catState.q);
        catState.ftTokens = tokens;
        if (!tokens.length) {{
          catState.ftBusy = false;
          renderCatalog();
          return;
        }}
        catState.ftBusy = true;
        renderCatalog();
        ftTimer = setTimeout(() => runFullTextSearch(catState.q, seq), 180);
      }});
    }}

    function onLawLinkClick(e) {{
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      const fromCatalog = e.currentTarget.id === "law-tbody";
      const link = e.target.closest("a[data-open-id]");
      if (link && e.currentTarget.contains(link)) {{
        const rawHref = link.getAttribute("href") || "";
        const evidenceKey = link.dataset.evidenceKey || "";
        if (!fromCatalog && !evidenceKey && (rawHref.startsWith("#achados?") || rawHref.startsWith("#auditoria?"))) {{
          if (location.hash === rawHref) {{
            e.preventDefault();
            applyHashRoute(rawHref);
          }}
          return;
        }}
        e.preventDefault();
        const id = Number(link.dataset.openId);
        const findingId = link.dataset.findingId || "";
        const saplUrl = link.dataset.saplUrl || "";
        openLawModal(id, {{
          fromCatalog,
          findingId,
          evidenceKey,
          fallbackTitle: evidenceKey ? "" : link.textContent.trim(),
          fallbackUrl: saplUrl || (rawHref && !rawHref.startsWith("#") ? rawHref : ""),
        }});
        return;
      }}
      if (!fromCatalog) return;
      if (e.target.closest("a, button")) return;
      if (typeof window !== "undefined" && typeof window.getSelection === "function" && String(window.getSelection()).trim()) return;
      const row = e.target.closest("tr[data-open-id]");
      if (!row || !e.currentTarget.contains(row)) return;
      const rowLink = typeof row.querySelector === "function" ? row.querySelector("a[data-open-id]") : null;
      const rawHref = rowLink ? (rowLink.getAttribute("href") || "") : "";
      openLawModal(Number(row.dataset.openId), {{
        fromCatalog: true,
        fallbackTitle: rowLink ? rowLink.textContent.trim() : "",
        fallbackUrl: rawHref && !rawHref.startsWith("#") ? rawHref : "",
      }});
    }}
    document.getElementById("tbody").addEventListener("click", onLawLinkClick);
    document.getElementById("law-tbody").addEventListener("click", onLawLinkClick);

    function formatLineLabel(entry) {{
      return entry.linha_inicio === entry.linha_fim
        ? `L${{entry.linha_inicio}}`
        : `L${{entry.linha_inicio}}-${{entry.linha_fim}}`;
    }}

    async function sha256Hex(text) {{
      if (
        typeof crypto === "undefined" ||
        !crypto ||
        !crypto.subtle ||
        typeof crypto.subtle.digest !== "function" ||
        typeof TextEncoder === "undefined"
      ) {{
        return null;
      }}
      try {{
        const bytes = new TextEncoder().encode(text);
        const buf = await crypto.subtle.digest("SHA-256", bytes);
        return Array.from(new Uint8Array(buf), b => b.toString(16).padStart(2, "0")).join("");
      }} catch (_err) {{
        return null;
      }}
    }}

    function mapCodePointOffsetsToUtf16(text, entries) {{
      const needed = new Set();
      for (const e of entries) {{
        needed.add(e.inicio);
        needed.add(e.fim);
      }}
      const cpToU16 = new Map();
      if (needed.has(0)) cpToU16.set(0, 0);
      let cp = 0;
      let u16 = 0;
      while (u16 < text.length) {{
        const code = text.charCodeAt(u16);
        const step = (code >= 0xD800 && code <= 0xDBFF && u16 + 1 < text.length)
          ? ((text.charCodeAt(u16 + 1) >= 0xDC00 && text.charCodeAt(u16 + 1) <= 0xDFFF) ? 2 : 1)
          : 1;
        u16 += step;
        cp += 1;
        if (needed.has(cp)) cpToU16.set(cp, u16);
      }}
      return {{ codePointLength: cp, cpToU16 }};
    }}

    function findSearchRanges(text, tokens) {{
      const ranges = [];
      if (!tokens || !tokens.length) return ranges;
      const pat = tokens.map(t => t.replace(/[.*+?^${{}}()|[\\]\\\\]/g, "\\\\$&")).join("|");
      if (!pat) return ranges;
      const re = new RegExp(pat, "gi");
      let m;
      while ((m = re.exec(text)) !== null) {{
        if (m[0].length === 0) {{
          re.lastIndex++;
          continue;
        }}
        ranges.push({{ start: m.index, end: m.index + m[0].length }});
      }}
      return ranges;
    }}

    function renderLawTextWithHighlights(body, text, verifiedEntries, searchRanges) {{
      const firstMarkByKey = new Map();
      const marksByKey = new Map();
      if (!verifiedEntries.length && !searchRanges.length) {{
        body.textContent = text;
        return {{ firstMarkByKey, marksByKey }};
      }}

      const startsByPos = new Map();
      const endsByPos = new Map();
      const searchDelta = new Map();
      const posSet = new Set([0, text.length]);

      for (const ev of verifiedEntries) {{
        posSet.add(ev.start);
        posSet.add(ev.end);
        let sList = startsByPos.get(ev.start);
        if (!sList) {{ sList = []; startsByPos.set(ev.start, sList); }}
        sList.push(ev);
        let eList = endsByPos.get(ev.end);
        if (!eList) {{ eList = []; endsByPos.set(ev.end, eList); }}
        eList.push(ev);
      }}
      for (const sr of searchRanges) {{
        if (sr.start < 0 || sr.end > text.length || sr.start >= sr.end) continue;
        posSet.add(sr.start);
        posSet.add(sr.end);
        searchDelta.set(sr.start, (searchDelta.get(sr.start) || 0) + 1);
        searchDelta.set(sr.end, (searchDelta.get(sr.end) || 0) - 1);
      }}

      const positions = Array.from(posSet).sort((a, b) => a - b);
      const activeEvs = new Set();
      let activeSearch = 0;
      const segments = [];

      for (let i = 0; i < positions.length; i++) {{
        const pos = positions[i];
        const ending = endsByPos.get(pos);
        if (ending) {{
          for (const ev of ending) activeEvs.delete(ev);
        }}
        if (searchDelta.has(pos)) {{
          activeSearch += searchDelta.get(pos);
        }}
        const starting = startsByPos.get(pos);
        if (starting) {{
          for (const ev of starting) activeEvs.add(ev);
        }}
        if (i + 1 < positions.length) {{
          const nextPos = positions[i + 1];
          if (nextPos > pos) {{
            const evs = Array.from(activeEvs).sort((a, b) => (
              a.rowId < b.rowId ? -1 : a.rowId > b.rowId ? 1 : a.evIndex - b.evIndex
            ));
            const hasSearch = activeSearch > 0;
            const sig = (hasSearch ? "S|" : "N|") + evs.map(e => e.key).join(",");
            const prev = segments.length ? segments[segments.length - 1] : null;
            if (prev && prev.sig === sig && prev.end === pos) {{
              prev.end = nextPos;
            }} else {{
              segments.push({{ start: pos, end: nextPos, evs, hasSearch, sig }});
            }}
          }}
        }}
      }}

      body.textContent = "";
      const container = typeof document.createDocumentFragment === "function"
        ? document.createDocumentFragment()
        : body;

      for (const seg of segments) {{
        const slice = text.slice(seg.start, seg.end);
        if (!seg.evs.length && !seg.hasSearch) {{
          container.appendChild(document.createTextNode(slice));
          continue;
        }}
        const mark = document.createElement("mark");
        mark.textContent = slice;
        const classes = ["law-mark"];
        if (seg.evs.length) classes.push("law-mark-finding");
        if (seg.hasSearch) classes.push("law-mark-search");
        mark.className = classes.join(" ");
        if (seg.evs.length) {{
          const findingIds = [...new Set(seg.evs.map(e => e.rowId))];
          const cats = [...new Set(seg.evs.map(e => e.categoria).filter(Boolean))];
          const evKeys = seg.evs.map(e => e.key);
          mark.setAttribute("data-finding-ids", findingIds.join(","));
          mark.setAttribute("data-evidence-keys", evKeys.join(","));
          if (cats.length) mark.setAttribute("data-finding-cats", cats.join(","));
          const tip = seg.evs
            .map(e => `${{e.rowId}} · ${{catLabel(e.categoria)}}${{e.papel ? ` (${{e.papel}})` : ""}}`)
            .join(" | ");
          mark.setAttribute("title", tip);
          for (const ev of seg.evs) {{
            if (!firstMarkByKey.has(ev.key)) firstMarkByKey.set(ev.key, mark);
            let list = marksByKey.get(ev.key);
            if (!list) {{
              list = [];
              marksByKey.set(ev.key, list);
            }}
            list.push(mark);
          }}
        }}
        container.appendChild(mark);
      }}

      if (container !== body) {{
        body.appendChild(container);
      }}
      return {{ firstMarkByKey, marksByKey }};
    }}

    let modalReqSeq = 0;
    let modalOpener = null;
    let pendingRouteCloses = 0;
    let modalFirstMarkByKey = new Map();
    let modalMarksByKey = new Map();
    let modalJumpButtonsByKey = new Map();
    let modalEntriesByKey = new Map();
    let modalSelectedKey = "";
    let modalFocusedMark = null;

    function setAuditRouteStatus(message) {{
      const el = document.getElementById("audit-route-status");
      if (!el) return;
      if (message) {{
        el.textContent = message;
        el.hidden = false;
      }} else {{
        el.textContent = "";
        el.hidden = true;
      }}
    }}

    function resetModalFindings() {{
      modalFirstMarkByKey = new Map();
      modalMarksByKey = new Map();
      modalJumpButtonsByKey = new Map();
      modalEntriesByKey = new Map();
      modalSelectedKey = "";
      modalFocusedMark = null;
      const box = document.getElementById("modal-findings");
      const title = document.getElementById("modal-findings-title");
      const status = document.getElementById("modal-status");
      const list = document.getElementById("modal-jump-list");
      if (title) title.textContent = "";
      if (status) status.textContent = "";
      if (list) {{
        list.textContent = "";
        list.hidden = true;
      }}
      if (box) box.hidden = true;
    }}

    function setModalStatus(message) {{
      const box = document.getElementById("modal-findings");
      const status = document.getElementById("modal-status");
      if (status) status.textContent = message || "";
      if (box && message) box.hidden = false;
    }}

    function selectEvidencePassage(evKey, opts = {{}}) {{
      if (!modalFirstMarkByKey.has(evKey)) return false;
      if (modalSelectedKey) {{
        for (const m of modalMarksByKey.get(modalSelectedKey) || []) {{
          if (m.classList) m.classList.toggle("is-selected", false);
        }}
        const prevBtn = modalJumpButtonsByKey.get(modalSelectedKey);
        if (prevBtn) {{
          if (prevBtn.classList) prevBtn.classList.toggle("is-selected", false);
          prevBtn.removeAttribute("aria-current");
        }}
      }}
      if (modalFocusedMark) {{
        modalFocusedMark.removeAttribute("tabindex");
        modalFocusedMark = null;
      }}

      modalSelectedKey = evKey;
      for (const m of modalMarksByKey.get(evKey) || []) {{
        if (m.classList) m.classList.toggle("is-selected", true);
      }}
      const btn = modalJumpButtonsByKey.get(evKey);
      if (btn) {{
        if (btn.classList) btn.classList.toggle("is-selected", true);
        btn.setAttribute("aria-current", "true");
      }}

      const firstMark = modalFirstMarkByKey.get(evKey);
      firstMark.setAttribute("tabindex", "-1");
      modalFocusedMark = firstMark;
      if (typeof firstMark.scrollIntoView === "function") {{
        firstMark.scrollIntoView({{
          behavior: prefersReducedMotion() ? "auto" : "smooth",
          block: "center",
        }});
      }}
      if (opts.focusMark !== false && typeof firstMark.focus === "function") {{
        try {{
          firstMark.focus({{ preventScroll: true }});
        }} catch (_err) {{
          firstMark.focus();
        }}
      }}
      const entry = modalEntriesByKey.get(evKey);
      if (entry) {{
        const parts = [entry.rowId, catLabel(entry.categoria)];
        if (entry.papel) parts.push(entry.papel);
        parts.push(formatLineLabel(entry));
        setModalStatus(`Trecho selecionado: ${{parts.join(" · ")}}`);
      }}
      return true;
    }}

    function renderModalFindings(verifiedEntries, statusMessage) {{
      const box = document.getElementById("modal-findings");
      const title = document.getElementById("modal-findings-title");
      const status = document.getElementById("modal-status");
      const list = document.getElementById("modal-jump-list");
      modalJumpButtonsByKey = new Map();
      modalEntriesByKey = new Map();
      if (!box || !list) return;

      if (!verifiedEntries.length) {{
        if (title) title.textContent = "";
        list.textContent = "";
        list.hidden = true;
        if (status) status.textContent = statusMessage || "";
        box.hidden = !statusMessage;
        return;
      }}

      if (title) {{
        title.textContent = verifiedEntries.length === 1
          ? "1 trecho destacado nesta norma"
          : `${{fmt(verifiedEntries.length)}} trechos destacados nesta norma`;
      }}
      if (status) status.textContent = statusMessage || "";
      list.textContent = "";
      list.hidden = false;

      for (const entry of verifiedEntries) {{
        modalEntriesByKey.set(entry.key, entry);
        const item = document.createElement("li");
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "jump-item";
        btn.setAttribute("data-evidence-key", entry.key);
        const idSpan = document.createElement("span");
        idSpan.className = "jump-id";
        idSpan.textContent = entry.rowId;
        const metaParts = [catLabel(entry.categoria)];
        if (entry.papel) metaParts.push(entry.papel);
        metaParts.push(formatLineLabel(entry));
        const metaSpan = document.createElement("span");
        metaSpan.className = "jump-meta";
        metaSpan.textContent = metaParts.join(" · ");
        btn.appendChild(idSpan);
        btn.appendChild(metaSpan);
        btn.addEventListener("click", () => selectEvidencePassage(entry.key, {{ focusMark: true }}));
        modalJumpButtonsByKey.set(entry.key, btn);
        item.appendChild(btn);
        list.appendChild(item);
      }}
      box.hidden = false;
    }}

    async function openLawModal(id, opts = {{}}) {{
      const seq = ++modalReqSeq;
      const fromCatalog = !!opts.fromCatalog;
      const requestedEvidenceKey = opts.evidenceKey || "";
      const requestedFindingId = opts.findingId || "";
      const fallbackTitle = opts.fallbackTitle || "";
      const fallbackUrl = opts.fallbackUrl && opts.fallbackUrl !== "#" ? opts.fallbackUrl : "";
      const modal = document.getElementById("law-modal");
      const titleEl = document.getElementById("modal-title");
      const subEl = document.getElementById("modal-sub");
      const achadosLink = document.getElementById("modal-achados");
      const saplLink = document.getElementById("modal-sapl");
      const pdfLink = document.getElementById("modal-pdf");
      const body = document.getElementById("modal-body");

      if (!modal.open && document.activeElement) {{
        modalOpener = document.activeElement;
      }}
      resetModalFindings();
      renderModalQuality(null);

      function resetLinks(saplUrl) {{
        achadosLink.removeAttribute("href");
        achadosLink.textContent = "";
        achadosLink.style.display = "none";
        pdfLink.removeAttribute("href");
        pdfLink.style.display = "none";
        if (saplUrl) {{
          saplLink.href = saplUrl;
          saplLink.style.display = "";
        }} else {{
          saplLink.removeAttribute("href");
          saplLink.style.display = "none";
        }}
      }}

      if (!catState.laws) {{
        titleEl.textContent = fallbackTitle || `Norma #${{id}}`;
        subEl.textContent = "Carregando metadados da norma...";
        resetLinks(fallbackUrl);
        body.setAttribute("aria-busy", "true");
        body.innerHTML = renderModalSkeleton("Carregando metadados da norma...");
        if (!modal.open) modal.showModal();
        try {{
          await loadCatalog();
        }} catch (_err) {{
          if (seq !== modalReqSeq || !modal.open) return;
          body.setAttribute("aria-busy", "false");
          subEl.textContent = "Não foi possível carregar os metadados do catálogo.";
          body.textContent = fallbackUrl
            ? "Não foi possível carregar laws.json. Use o link SAPL acima para abrir o documento oficial."
            : "Não foi possível carregar laws.json.";
          if (requestedEvidenceKey) {{
            setModalStatus("Não foi possível carregar os metadados para localizar o trecho solicitado.");
          }}
          return;
        }}
        if (seq !== modalReqSeq || !modal.open) return;
      }}

      const law = (catState.laws || []).find(l => l.id === id);
      if (!law) {{
        titleEl.textContent = fallbackTitle || `Norma #${{id}}`;
        subEl.textContent = "Norma não encontrada no catálogo.";
        resetLinks(fallbackUrl);
        body.setAttribute("aria-busy", "false");
        body.textContent = fallbackUrl
          ? "Esta norma não foi encontrada em laws.json. Use o link SAPL acima para abrir o documento oficial."
          : "Esta norma não foi encontrada em laws.json.";
        if (requestedEvidenceKey) {{
          setModalStatus("Não foi possível localizar o trecho solicitado porque esta norma não consta no catálogo.");
        }}
        if (!modal.open) modal.showModal();
        return;
      }}

      const label = `${{law.t}} ${{law.n}}/${{law.y}}`;
      titleEl.textContent = label + (law.d ? ` · ${{law.d}}` : "");
      subEl.textContent = law.e || "";
      resetLinks(law.u || fallbackUrl);
      renderModalQuality(law);
      if (law.p) {{
        pdfLink.href = law.p;
        pdfLink.style.display = "";
      }}
      if (law.f > 0) {{
        achadosLink.href = !fromCatalog
          ? buildFindingsHash({{ lawId: law.id, sort: state.sort, dir: state.dir }})
          : auditLawHref(law.id);
        achadosLink.textContent = `Ver achados (${{fmt(law.f)}})`;
        achadosLink.style.display = "";
      }}
      if (!modal.open) modal.showModal();
      if (!law.x) {{
        body.setAttribute("aria-busy", "false");
        body.textContent = "Texto não extraído para esta norma. Consulte no SAPL ou no PDF oficial.";
        if (requestedEvidenceKey) {{
          setModalStatus("Não foi possível localizar o trecho solicitado porque o texto desta norma não foi extraído.");
        }}
        return;
      }}
      body.setAttribute("aria-busy", "true");
      body.innerHTML = renderModalSkeleton("Carregando texto integral...");
      let yearMapPromise = txtCache.get(law.y);
      if (!yearMapPromise) {{
        yearMapPromise = fetch(`txt/${{law.y}}.json`)
          .then(r => {{
            if (!r.ok) throw new Error(`HTTP ${{r.status}}`);
            return r.json();
          }})
          .catch(err => {{
            txtCache.delete(law.y);
            throw err;
          }});
        txtCache.set(law.y, yearMapPromise);
      }}
      let resolved;
      try {{
        resolved = await yearMapPromise;
      }} catch (_err) {{
        if (seq !== modalReqSeq || !modal.open) return;
        body.setAttribute("aria-busy", "false");
        body.textContent = "Não foi possível carregar o texto desta norma.";
        if (requestedEvidenceKey) {{
          setModalStatus("Não foi possível carregar o texto para localizar o trecho solicitado.");
        }}
        return;
      }}
      if (seq !== modalReqSeq || !modal.open) return;
      const rawText = resolved && typeof resolved === "object" ? resolved[String(law.id)] : undefined;
      if (typeof rawText !== "string") {{
        body.setAttribute("aria-busy", "false");
        body.textContent = "Texto não disponível.";
        if (requestedEvidenceKey) {{
          setModalStatus("Texto indisponível para localizar o trecho solicitado.");
        }}
        return;
      }}

      const candidates = evidenceByLawId.get(law.id) || [];
      let digestHex = null;
      if (candidates.length) {{
        digestHex = await sha256Hex(rawText);
        if (seq !== modalReqSeq || !modal.open) return;
      }}

      const verifiedEntries = [];
      if (candidates.length && digestHex) {{
        const {{ codePointLength, cpToU16 }} = mapCodePointOffsetsToUtf16(rawText, candidates);
        for (const cand of candidates) {{
          if (cand.sourceId !== law.id) continue;
          if (cand.sha256 !== digestHex) continue;
          if (
            !Number.isSafeInteger(cand.inicio) || !Number.isSafeInteger(cand.fim) ||
            cand.inicio < 0 || cand.fim <= cand.inicio || cand.fim > codePointLength
          ) continue;
          const uStart = cpToU16.get(cand.inicio);
          const uEnd = cpToU16.get(cand.fim);
          if (uStart === undefined || uEnd === undefined || uStart >= uEnd) continue;
          verifiedEntries.push({{ ...cand, start: uStart, end: uEnd }});
        }}
        verifiedEntries.sort((a, b) => (
          a.start - b.start ||
          a.end - b.end ||
          (a.rowId < b.rowId ? -1 : a.rowId > b.rowId ? 1 : a.evIndex - b.evIndex)
        ));
      }}

      const searchRanges = fromCatalog && catState.ftTokens.length
        ? findSearchRanges(rawText, catState.ftTokens)
        : [];

      const rendered = renderLawTextWithHighlights(body, rawText, verifiedEntries, searchRanges);
      modalFirstMarkByKey = rendered.firstMarkByKey;
      modalMarksByKey = rendered.marksByKey;
      body.setAttribute("aria-busy", "false");

      let statusMessage = "";
      if (candidates.length && !digestHex && (requestedEvidenceKey || requestedFindingId)) {{
        statusMessage = "Verificação criptográfica indisponível neste navegador; exibindo o texto sem destaques de achados.";
      }}
      renderModalFindings(verifiedEntries, statusMessage);

      if (requestedEvidenceKey) {{
        if (!selectEvidencePassage(requestedEvidenceKey, {{ focusMark: true }})) {{
          setModalStatus(
            statusMessage ||
            "Não foi possível localizar o trecho solicitado com correspondência exata nesta versão do texto."
          );
        }}
      }} else if (requestedFindingId) {{
        const firstForRow = verifiedEntries.find(e => e.rowId === requestedFindingId);
        if (firstForRow) {{
          selectEvidencePassage(firstForRow.key, {{ focusMark: true }});
        }} else if (statusMessage) {{
          setModalStatus(statusMessage);
        }}
      }}
    }}

    function triggerViewEnter(el) {{
      if (!el || !el.classList || prefersReducedMotion()) return;
      el.classList.toggle("view-enter", false);
      void el.offsetWidth;
      el.classList.toggle("view-enter", true);
    }}

    function setNavState(id, active) {{
      const el = document.getElementById(id);
      if (!el) return;
      el.classList.toggle("active", active);
      if (active) el.setAttribute("aria-current", "page");
      else el.removeAttribute("aria-current");
    }}

    function closeModalForRoute() {{
      const modal = document.getElementById("law-modal");
      if (modal && modal.open) {{
        modalReqSeq++;
        resetModalFindings();
        const body = document.getElementById("modal-body");
        if (body) body.setAttribute("aria-busy", "false");
        pendingRouteCloses++;
        modal.close();
        return true;
      }}
      return false;
    }}

    function setView(view) {{
      closeModalForRoute();
      cancelCountUps();
      activeView = view;
      const isHome = view === "home";
      const isAudit = view === "audit";
      const isFindings = view === "findings";
      const isCatalog = view === "catalog";
      const homeEl = document.getElementById("view-home");
      const auditEl = document.getElementById("view-audit");
      const findingsEl = document.getElementById("view-findings");
      const catalogEl = document.getElementById("view-catalog");
      homeEl.style.display = isHome ? "" : "none";
      auditEl.style.display = isAudit ? "" : "none";
      findingsEl.style.display = isFindings ? "" : "none";
      catalogEl.style.display = isCatalog ? "" : "none";
      setNavState("tab-home", isHome);
      setNavState("tab-audit", isAudit);
      setNavState("tab-findings", isFindings);
      setNavState("tab-catalog", isCatalog);
      if (!isAudit) {{
        hideYearTooltip();
      }}
      if (!isFindings) {{
        setAuditRouteStatus("");
        pendingFocusFindingsHeading = false;
      }}
      if (!isCatalog) setCatalogBusy(false);
      if (isHome) {{
        triggerViewEnter(homeEl);
        animateCountUp(document.getElementById("home-stats"));
      }} else if (isAudit) {{
        triggerViewEnter(auditEl);
        renderYearChart();
      }} else if (isFindings) {{
        triggerViewEnter(findingsEl);
        syncAuditControls();
        if (pendingFocusFindingsHeading) {{
          pendingFocusFindingsHeading = false;
          const heading = document.getElementById("findings-heading");
          if (heading && typeof heading.focus === "function") {{
            try {{
              heading.focus({{ preventScroll: true }});
            }} catch (_err) {{
              heading.focus();
            }}
          }}
        }}
      }} else if (isCatalog) {{
        triggerViewEnter(catalogEl);
        if (catalogSearchInput && catalogSearchInput.value !== catState.q) {{
          catalogSearchInput.value = catState.q;
        }}
        if (catState.laws) {{
          renderCatalog();
        }} else {{
          setCatalogBusy(true);
          document.getElementById("law-tbody").innerHTML = renderTableSkeleton("Carregando catálogo de leis...");
          loadCatalog().catch(() => {{
            if (activeView === "catalog") {{
              setCatalogBusy(false);
              document.getElementById("law-tbody").innerHTML = `<tr><td colspan="6" class="empty">Não foi possível carregar laws.json.</td></tr>`;
            }}
          }});
        }}
      }}
    }}

    function onStatPillClick(e) {{
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      const link = e.target && typeof e.target.closest === "function" ? e.target.closest("a.delta-link[href]") : null;
      if (!link || !e.currentTarget.contains(link)) return;
      const href = link.getAttribute("href");
      if (!href) return;
      if (location.hash === href) {{
        e.preventDefault();
        applyHashRoute(href);
      }}
    }}

    function routeListFilters(route) {{
      return {{
        lawId: route.lawId,
        sev: route.sev,
        cat: route.cat,
        leg: route.leg,
        tipo: route.tipo,
        ano: route.ano,
        q: route.q,
        sort: route.sort,
        dir: route.dir,
      }};
    }}

    function routeHasExplicitFilters(route) {{
      return !!(
        route.lawId > 0 || route.sev || route.cat || route.leg > 0 || route.tipo || route.ano > 0 || route.q || route.sort
      );
    }}

    function routeFiltersMatchState(route) {{
      return (
        route.lawId === state.lei &&
        route.sev === state.sev &&
        route.cat === state.cat &&
        route.leg === state.leg &&
        route.tipo === state.tipo &&
        route.ano === state.ano &&
        route.q === state.q.trim() &&
        route.sort === state.sort &&
        route.dir === state.dir
      );
    }}

    function applyRouteFiltersToState(route) {{
      const changed = !routeFiltersMatchState(route);
      state.q = route.q;
      state.lei = route.lawId;
      state.sev = route.sev;
      state.cat = route.cat;
      state.leg = route.leg;
      state.tipo = route.tipo;
      state.ano = route.ano;
      state.sort = route.sort;
      state.dir = route.dir;
      if (changed) {{
        state.page = 1;
      }}
    }}

    function buildCanonicalModalHash(route) {{
      return buildFindingsHash({{
        ...routeListFilters(route),
        trecho: route.trechoKey || "",
        rev: route.trechoKey ? (EVIDENCE_FINGERPRINT || "") : "",
        normaId: route.normaId || 0,
        achadoId: route.achadoId || "",
      }});
    }}

    function applyHashRoute(hash = location.hash) {{
      const route = parseHashRoute(hash);
      if (route.view === "home") {{
        setView("home");
        return;
      }}
      if (route.view === "audit") {{
        if (route.hasQuery) {{
          history.replaceState(null, "", "#auditoria");
        }}
        setView("audit");
        return;
      }}
      if (route.view === "catalog") {{
        if (DATA.catalog_count > 0) {{
          const sortChanged = route.sort !== catState.sort || route.dir !== catState.dir;
          catState.sort = route.sort;
          catState.dir = route.dir;
          if (sortChanged) {{
            catState.page = 1;
          }}
          syncCatalogSortControls();
          if (activeView === "catalog") {{
            closeModalForRoute();
            if (catState.laws) {{
              renderCatalog();
            }} else if (!catState.loading && !catalogPromise) {{
              setView("catalog");
            }}
          }} else {{
            setView("catalog");
          }}
          return;
        }}
        history.replaceState(null, "", "#auditoria");
        setView("audit");
        return;
      }}

      const cleaned = buildFindingsHash(routeListFilters(route));
      if (route.trechoStale) {{
        if (String(hash || "") !== cleaned) {{
          history.replaceState(null, "", cleaned);
        }}
        applyRouteFiltersToState(route);
        setView("findings");
        render();
        setAuditRouteStatus("O link do trecho solicitado não corresponde a esta versão dos achados.");
        return;
      }}
      setAuditRouteStatus("");
      if (route.trechoKey) {{
        if (route.legacyRedirect) {{
          const canonical = buildCanonicalModalHash(route);
          if (String(hash || "") !== canonical) {{
            history.replaceState(null, "", canonical);
          }}
        }}
        const entry = evidenceByKey.get(route.trechoKey);
        const hasExplicit = routeHasExplicitFilters(route);
        const filtersChanged = !routeFiltersMatchState(route);
        const needViewEnter = activeView !== "findings";
        if (hasExplicit && (needViewEnter || filtersChanged)) {{
          applyRouteFiltersToState(route);
        }}
        if (needViewEnter) {{
          setView("findings");
          render();
        }} else if (hasExplicit && filtersChanged) {{
          render();
        }}
        if (entry && DATA.catalog_count > 0) {{
          openLawModal(entry.sourceId, {{
            fromCatalog: false,
            evidenceKey: entry.key,
          }});
        }}
        return;
      }}
      if (route.normaId > 0) {{
        if (route.legacyRedirect) {{
          const canonical = buildCanonicalModalHash(route);
          if (String(hash || "") !== canonical) {{
            history.replaceState(null, "", canonical);
          }}
        }}
        const hasExplicit = routeHasExplicitFilters(route);
        const filtersChanged = !routeFiltersMatchState(route);
        const needViewEnter = activeView !== "findings";
        if (hasExplicit && (needViewEnter || filtersChanged)) {{
          applyRouteFiltersToState(route);
        }}
        if (needViewEnter) {{
          setView("findings");
          render();
        }} else if (hasExplicit && filtersChanged) {{
          render();
        }}
        if (DATA.catalog_count > 0) {{
          const meta = linkedNormMeta.get(route.normaId);
          const findingMeta = route.achadoId && meta ? meta.byFinding.get(route.achadoId) : null;
          openLawModal(route.normaId, {{
            fromCatalog: false,
            findingId: route.achadoId,
            fallbackTitle: (findingMeta && findingMeta.label) || (meta && meta.label) || "",
            fallbackUrl: (findingMeta && findingMeta.url) || (meta && meta.url) || "",
          }});
        }}
        return;
      }}
      if (activeView === "findings" && routeFiltersMatchState(route) && closeModalForRoute()) {{
        if ((route.hasQuery || route.legacyRedirect) && String(hash || "") !== cleaned) {{
          history.replaceState(null, "", cleaned);
        }}
        return;
      }}
      if ((route.hasQuery || route.legacyRedirect) && String(hash || "") !== cleaned) {{
        history.replaceState(null, "", cleaned);
      }}
      applyRouteFiltersToState(route);
      setView("findings");
      render();
    }}

    function navigateHash(targetHash) {{
      if (location.hash === targetHash) {{
        applyHashRoute(targetHash);
      }} else {{
        location.hash = targetHash;
      }}
    }}

    document.getElementById("tab-findings-count").textContent = fmt(DATA.rows.length);
    if (DATA.catalog_count > 0) {{
      document.getElementById("tab-catalog").style.display = "";
      document.getElementById("tab-catalog-count").textContent = fmt(DATA.catalog_count);
      document.getElementById("home-cta-catalog").style.display = "";
    }}
    document.getElementById("tab-home").addEventListener("click", () => navigateHash("#inicio"));
    document.getElementById("tab-audit").addEventListener("click", () => navigateHash("#auditoria"));
    document.getElementById("tab-findings").addEventListener("click", () => navigateHash("#achados"));
    document.getElementById("tab-catalog").addEventListener("click", () => {{
      navigateHash(activeView === "catalog" && location.hash ? location.hash : "#catalogo");
    }});
    const homeStatsEl = document.getElementById("home-stats");
    if (homeStatsEl) homeStatsEl.addEventListener("click", onStatPillClick);

    document.getElementById("law-tema").addEventListener("change", e => {{
      catState.tema = e.target.value;
      catState.page = 1;
      renderCatalog();
    }});
    document.getElementById("law-tipo").addEventListener("change", e => {{
      catState.tipo = e.target.value;
      catState.page = 1;
      renderCatalog();
    }});
    document.getElementById("law-ano").addEventListener("change", e => {{
      catState.ano = Number(e.target.value);
      catState.page = 1;
      renderCatalog();
    }});
    document.getElementById("law-status").addEventListener("change", e => {{
      catState.status = e.target.value;
      catState.page = 1;
      renderCatalog();
    }});
    const lawQualidadeEl = document.getElementById("law-qualidade");
    if (lawQualidadeEl) {{
      lawQualidadeEl.addEventListener("change", e => {{
        catState.qualidade = e.target.value;
        catState.page = 1;
        renderCatalog();
      }});
    }}
    function setCatalogSort(sort, dir) {{
      navigateHash(buildCatalogHash(sort, dir));
    }}
    const lawSortSelect = document.getElementById("law-sort");
    if (lawSortSelect) {{
      lawSortSelect.addEventListener("change", e => {{
        const val = String(e.target.value || "");
        if (!val) {{
          setCatalogSort("", "");
          return;
        }}
        const [key, dir] = val.split(":");
        if (CATALOG_SORT_DEFAULTS.has(key)) {{
          setCatalogSort(key, dir);
        }} else {{
          setCatalogSort("", "");
        }}
      }});
    }}
    for (const [key, defaultDir] of CATALOG_SORT_DEFAULTS) {{
      const btn = document.getElementById(`cat-sort-${{key}}`);
      if (!btn) continue;
      btn.addEventListener("click", () => {{
        const nextDir = catState.sort === key
          ? (catState.dir === "asc" ? "desc" : "asc")
          : defaultDir;
        setCatalogSort(key, nextDir);
      }});
    }}
    document.getElementById("law-prev-btn").addEventListener("click", () => {{
      if (catState.page > 1) {{ catState.page--; renderCatalog(); }}
    }});
    document.getElementById("law-next-btn").addEventListener("click", () => {{
      catState.page++; renderCatalog();
    }});
    document.getElementById("modal-close").addEventListener("click", () => {{
      document.getElementById("law-modal").close();
    }});
    document.getElementById("law-modal").addEventListener("close", () => {{
      const modal = document.getElementById("law-modal");
      const fromRoute = pendingRouteCloses > 0;
      if (fromRoute) pendingRouteCloses--;
      if (modal && modal.open) return;
      if (!fromRoute) {{
        modalReqSeq++;
        resetModalFindings();
        const body = document.getElementById("modal-body");
        if (body) body.setAttribute("aria-busy", "false");
        const hash = String(location.hash || "");
        const modalPrefix = hash.startsWith("#achados?")
          ? "#achados?"
          : (hash.startsWith("#auditoria?") ? "#auditoria?" : "");
        if (modalPrefix) {{
          const params = new URLSearchParams(hash.slice(modalPrefix.length));
          if (params.has("trecho") || params.has("norma") || params.has("achado")) {{
            const cleaned = buildFindingsHash(currentListFilters());
            if (hash !== cleaned) {{
              history.replaceState(null, "", cleaned);
            }}
          }}
        }}
      }}
      if (modalOpener && modalOpener.isConnected !== false && typeof modalOpener.focus === "function") {{
        modalOpener.focus();
      }}
      modalOpener = null;
    }});
    document.getElementById("law-modal").addEventListener("click", e => {{
      if (e.target === e.currentTarget) e.currentTarget.close();
    }});
    document.getElementById("modal-achados").addEventListener("click", e => {{
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      const href = e.currentTarget.getAttribute("href");
      if (!href) return;
      const modal = document.getElementById("law-modal");
      if (modal.open) modal.close();
      if (location.hash === href) {{
        e.preventDefault();
        applyHashRoute(href);
      }}
    }});
    function isEditableTarget(el) {{
      if (!el) return false;
      const tag = String(el.tagName || "").toUpperCase();
      return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || !!el.isContentEditable;
    }}
    document.addEventListener("keydown", e => {{
      if (e.key === "Escape") {{
        hideYearTooltip();
        return;
      }}
      if (activeView !== "findings" && activeView !== "catalog") return;
      const modal = document.getElementById("law-modal");
      if (modal && modal.open) return;
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (e.key === "/" && !isEditableTarget(document.activeElement)) {{
        const targetInput = activeView === "catalog" ? catalogSearchInput : searchInput;
        if (targetInput && document.activeElement !== targetInput) {{
          e.preventDefault();
          targetInput.focus();
        }}
      }}
    }});
    window.addEventListener("hashchange", () => applyHashRoute());
    applyHashRoute();
  </script>
</body>
</html>
"""

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    return len(rows)


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    n = generate_site(repo_root / "resultados", repo_root / "docs" / "index.html")
    print(f"Generated docs/index.html with {n} findings.")


if __name__ == "__main__":
    main()
