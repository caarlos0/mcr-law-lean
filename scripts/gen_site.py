"""Generate a self-contained static data dashboard (docs/index.html) from resultados/."""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

from scripts.categorize import TOPIC_LABELS, categorize_law
from scripts.extract_text import is_placeholder_text

EVIDENCE_META = {
    "source_extracted": (
        "Dado extraído",
        "O pipeline extraiu texto ou metadados. Nenhuma regra foi checada para este dado.",
    ),
    "structurally_checked": (
        "Regra checada pelo analisador",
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
        "Artigo possui apenas § 1º sem outros parágrafos numerados, quando a LC 95/1998, art. 10, II prevê 'Parágrafo único'.",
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
    by_urn: dict[str, list[dict]] = {}
    for entry in catalog:
        urn = (entry.get("urn") or "").strip()
        if urn:
            by_urn.setdefault(urn, []).append(entry)

    resolved: list[int | None] = []
    for item in achados:
        urn = (item.get("urn_origem") or "").strip()
        if not urn:
            resolved.append(None)
            continue
        candidates = by_urn.get(urn) or []
        if len(candidates) == 1:
            resolved.append(int(candidates[0]["source_id"]))
            continue
        if len(candidates) > 1:
            url_origem = (item.get("url_origem") or "").strip()
            if url_origem:
                matched = [
                    c for c in candidates if (c.get("url_norma") or "").strip() == url_origem
                ]
                if len(matched) == 1:
                    resolved.append(int(matched[0]["source_id"]))
                    continue
        resolved.append(None)
    return resolved


def generate_catalog_assets(
    data_dir: Path,
    achados: list[dict],
    resumo: dict,
    docs_dir: Path,
    topics_out: dict[str, str] | None = None,
    origin_ids_out: list[int | None] | None = None,
) -> int:
    """Write docs/laws.json, docs/txt/<year>.json, and 64 inverted-index shards."""
    catalog_path = data_dir / "catalog.json"
    if not catalog_path.exists():
        if origin_ids_out is not None:
            origin_ids_out[:] = [None] * len(achados)
        return 0

    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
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
        text = ""
        if txt_path.exists():
            raw = txt_path.read_text(encoding="utf-8", errors="replace").strip()
            if raw and not is_placeholder_text(raw):
                text = raw
                txt_by_year.setdefault(ano, {})[str(sid)] = text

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
RE_THEOREM_DEF = re.compile(r"^theorem\s+(\S+)\s*:")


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
        out.append(
            {
                "papel": ev.get("papel", ""),
                "tipo_fonte": ev.get("tipo_fonte", ""),
                "snapshot": ev.get("snapshot", ""),
                "sha256": ev.get("sha256", ""),
                "trecho_exato": (ev.get("trecho_exato") or "")[:320],
                "inicio": int(ev.get("inicio", 0)),
                "fim": int(ev.get("fim", 0)),
                "linha_inicio": int(ev.get("linha_inicio", 1)),
                "linha_fim": int(ev.get("linha_fim", 1)),
                "ponteiro_json": ev.get("ponteiro_json") or "",
            }
        )
    return out


def _compact_rows(
    achados: list[dict],
    theorem_urls: dict[str, str] | None = None,
    topic_by_norma: dict[str, str] | None = None,
    origin_law_ids: list[int | None] | None = None,
) -> list[dict]:
    theorem_urls = theorem_urls or {}
    topic_by_norma = topic_by_norma or {}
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
        rows.append(
            {
                "id": item.get("id", ""),
                "categoria": item.get("categoria", ""),
                "grau": item.get("grau", ""),
                "extracao": item.get("extracao") or "",
                "tipo": tipo,
                "ano": ano,
                "norma_origem": norma_origem,
                "origin_law_id": origin_law_id,
                "url_origem": item.get("url_origem", ""),
                "norma_alvo": item.get("norma_alvo", ""),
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
    catalog_count = generate_catalog_assets(
        data_dir,
        achados,
        resumo,
        out_path.parent,
        topics_out=topic_by_norma,
        origin_ids_out=origin_law_ids,
    )
    rows = _compact_rows(achados, theorem_urls, topic_by_norma, origin_law_ids)

    resumo_embed = {k: v for k, v in resumo.items() if k != "revogadas"}
    payload_json = json.dumps(
        {
            "resumo": resumo_embed,
            "rows": rows,
            "categories": CATEGORY_META,
            "evidence": EVIDENCE_META,
            "evidence_unknown": EVIDENCE_UNKNOWN,
            "topics": TOPIC_LABELS,
            "catalog_count": catalog_count,
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")

    html = f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Legislação Municipal: Marechal Cândido Rondon (PR)</title>
  <style>
    :root {{
      --bg: #fafafa;
      --surface: #ffffff;
      --surface-subtle: #f4f4f5;
      --surface-hover: #f4f4f5;
      --border: #e4e4e7;
      --border-strong: #d4d4d8;
      --text: #09090b;
      --text-secondary: #52525b;
      --text-muted: #71717a;
      --accent: #4f46e5;
      --accent-soft: rgba(79, 70, 229, 0.08);
      --pos: #15803d;
      --pos-bg: rgba(21, 128, 61, 0.09);
      --neg: #b91c1c;
      --neg-bg: rgba(185, 28, 28, 0.09);
      --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      --sans: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --bg: #09090b;
        --surface: #111113;
        --surface-subtle: #18181b;
        --surface-hover: #1c1c20;
        --border: #27272a;
        --border-strong: #3f3f46;
        --text: #fafafa;
        --text-secondary: #a1a1aa;
        --text-muted: #71717a;
        --accent: #818cf8;
        --accent-soft: rgba(129, 140, 248, 0.14);
        --pos: #4ade80;
        --pos-bg: rgba(74, 222, 128, 0.12);
        --neg: #f87171;
        --neg-bg: rgba(248, 113, 113, 0.12);
      }}
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      background: var(--bg);
      color: var(--text);
      font-family: var(--sans);
      font-size: 13px;
      line-height: 1.45;
      -webkit-font-smoothing: antialiased;
    }}
    .num {{
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
    }}
    .shell {{
      display: grid;
      grid-template-columns: 224px minmax(0, 1fr);
      min-height: 100vh;
    }}
    aside {{
      background: var(--surface);
      border-right: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      position: sticky;
      top: 0;
      height: 100vh;
      overflow-y: auto;
    }}
    .brand {{
      height: 48px;
      padding: 0 16px;
      display: flex;
      align-items: center;
      gap: 8px;
      border-bottom: 1px solid var(--border);
      font-weight: 600;
      font-size: 13px;
      letter-spacing: -0.01em;
    }}
    .brand-mark {{
      width: 18px;
      height: 18px;
      border-radius: 4px;
      background: var(--accent);
      color: #fff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-family: var(--mono);
      font-size: 10px;
      font-weight: 700;
      flex-shrink: 0;
    }}
    .nav-group {{ padding: 12px 8px 6px; }}
    .nav-title {{
      padding: 0 8px 6px;
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-muted);
    }}
    .nav-item {{
      width: 100%;
      background: transparent;
      border: none;
      color: var(--text-secondary);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 6px 8px;
      border-radius: 6px;
      font-size: 12.5px;
      cursor: pointer;
      text-align: left;
      font-family: inherit;
    }}
    .nav-item:hover {{ background: var(--surface-hover); color: var(--text); }}
    .nav-item.active {{ background: var(--accent-soft); color: var(--accent); font-weight: 600; }}
    .nav-count {{
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-size: 11px;
      color: var(--text-muted);
    }}
    .nav-item.active .nav-count {{ color: var(--accent); }}
    .sidebar-foot {{
      margin-top: auto;
      padding: 12px 16px;
      border-top: 1px solid var(--border);
      font-size: 11px;
      color: var(--text-muted);
      line-height: 1.5;
    }}
    .main {{ display: flex; flex-direction: column; min-width: 0; }}
    .topbar {{
      height: 48px;
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      padding: 0 20px;
      display: flex;
      align-items: center;
      gap: 12px;
      position: sticky;
      top: 0;
      z-index: 20;
    }}
    .topbar-title {{ font-weight: 600; font-size: 13.5px; letter-spacing: -0.01em; white-space: nowrap; }}
    .topbar-sep {{ color: var(--border-strong); }}
    .topbar-sub {{
      color: var(--text-muted);
      font-size: 12px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .search-box {{ margin-left: auto; position: relative; width: 280px; max-width: 40vw; }}
    .search-box input {{
      width: 100%;
      height: 30px;
      padding: 0 28px 0 10px;
      border: 1px solid var(--border);
      border-radius: 6px;
      background: var(--bg);
      color: var(--text);
      font-size: 12.5px;
      font-family: inherit;
      outline: none;
    }}
    .search-box input:focus {{ border-color: var(--accent); background: var(--surface); }}
    .kbd {{
      position: absolute;
      right: 7px;
      top: 50%;
      transform: translateY(-50%);
      font-family: var(--mono);
      font-size: 10px;
      color: var(--text-muted);
      border: 1px solid var(--border);
      border-radius: 3px;
      padding: 0 4px;
      line-height: 16px;
      pointer-events: none;
    }}
    .kernel-pill {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      height: 24px;
      padding: 0 8px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      font-family: var(--mono);
      font-size: 11px;
      color: var(--text-secondary);
      white-space: nowrap;
    }}
    .kernel-dot {{ width: 6px; height: 6px; border-radius: 50%; background: var(--pos); }}
    .content {{ padding: 16px 20px 40px; display: flex; flex-direction: column; gap: 14px; }}
    .stats {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); align-items: stretch; gap: 10px; }}
    .stat {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px 14px;
      display: flex;
      flex-direction: column;
    }}
    .stat-head {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
    .stat-label {{ font-size: 11.5px; font-weight: 500; color: var(--text-muted); }}
    .delta {{
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-size: 11px;
      font-weight: 600;
      padding: 1px 6px;
      border-radius: 4px;
    }}
    .delta.pos {{ color: var(--pos); background: var(--pos-bg); }}
    .delta.neg {{ color: var(--neg); background: var(--neg-bg); }}
    .delta.neu {{ color: var(--text-secondary); background: var(--surface-subtle); }}
    .stat-val {{
      margin-top: 6px;
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-size: 22px;
      font-weight: 600;
      letter-spacing: -0.02em;
      line-height: 1.15;
    }}
    .stat-sub {{ margin-top: 4px; font-size: 11.5px; color: var(--text-muted); }}
    .charts-grid {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(0, 1.35fr);
      align-items: stretch;
      gap: 10px;
    }}
    .charts-stack {{
      display: flex;
      flex-direction: column;
      gap: 10px;
      height: 100%;
      min-width: 0;
    }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      min-width: 0;
    }}
    .panel-head {{
      padding: 10px 14px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }}
    .panel-title {{ font-size: 12.5px; font-weight: 600; }}
    .panel-meta {{
      font-size: 11.5px;
      color: var(--text-muted);
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
    }}
    .panel-body {{ padding: 12px 14px; }}
    .cat-row {{
      display: grid;
      grid-template-columns: minmax(0, 3fr) minmax(0, 2fr) 52px 44px;
      align-items: center;
      gap: 10px;
      padding: 5px 6px;
      border-radius: 5px;
      cursor: pointer;
    }}
    .cat-row:hover {{ background: var(--surface-hover); }}
    .cat-row.active {{ background: var(--accent-soft); }}
    .cat-name {{
      font-size: 12.5px;
      line-height: 1.3;
      color: var(--text);
      min-width: 0;
      overflow-wrap: anywhere;
    }}
    .cat-track {{ height: 6px; background: var(--surface-subtle); border-radius: 3px; overflow: hidden; }}
    .cat-fill {{ height: 100%; background: var(--accent); border-radius: 3px; }}
    .cat-num, .cat-pct {{
      text-align: right;
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-size: 12px;
    }}
    .cat-pct {{ color: var(--text-muted); font-size: 11px; }}
    .glossary {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 10px 18px;
    }}
    .glossary-item {{ font-size: 12px; color: var(--text-secondary); line-height: 1.4; }}
    .glossary-item strong {{ color: var(--text); font-weight: 600; }}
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
      gap: 6px 14px;
      font-size: 11.5px;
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
      width: 10px;
      height: 10px;
      border-radius: 2px;
      flex-shrink: 0;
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
    .year-group {{ outline: none; }}
    .year-group.is-filterable {{ cursor: pointer; }}
    .year-group.is-catalog-only {{ cursor: default; }}
    .year-hit {{
      fill: transparent;
      transition: fill 120ms ease, fill-opacity 120ms ease;
    }}
    .year-bar {{ transition: fill-opacity 120ms ease; }}
    .year-group:hover .year-hit,
    .year-group:focus-visible .year-hit,
    .year-group.is-hovered .year-hit {{
      fill: var(--text);
      fill-opacity: 0.06;
    }}
    .year-group:focus-visible .year-hit {{
      stroke: var(--accent);
      stroke-width: 1.5;
      stroke-opacity: 0.85;
    }}
    .year-group.is-selected .year-hit,
    .year-group.is-selected:hover .year-hit,
    .year-group.is-selected:focus-visible .year-hit {{
      fill: var(--accent-soft);
      fill-opacity: 1;
    }}
    .year-group.is-dimmed .year-bar {{ fill-opacity: 0.28; }}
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
      padding: 8px 10px;
      border-radius: 7px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--text);
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.14);
      font-size: 11.5px;
      line-height: 1.4;
    }}
    .chart-tooltip[hidden] {{ display: none; }}
    .chart-tooltip-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 5px;
      padding-bottom: 4px;
      border-bottom: 1px solid var(--border);
      font-weight: 600;
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
    }}
    .chart-tooltip-tag {{
      font-family: var(--sans);
      font-size: 10.5px;
      font-weight: 500;
      color: var(--accent);
    }}
    .chart-tooltip-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-top: 2px;
    }}
    .chart-tooltip-label {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      color: var(--text-secondary);
    }}
    .chart-tooltip-val {{
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-weight: 600;
      color: var(--text);
    }}
    .chart-tooltip-note {{
      margin-top: 5px;
      padding-top: 4px;
      border-top: 1px solid var(--border);
      font-size: 10.5px;
      color: var(--text-muted);
    }}
    .toolbar {{
      padding: 8px 14px;
      border-bottom: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }}
    .chip {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 2px 8px;
      border-radius: 4px;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      font-size: 11.5px;
      color: var(--text-secondary);
    }}
    .chip button {{
      border: none;
      background: transparent;
      color: var(--text-muted);
      cursor: pointer;
      padding: 0;
      font-size: 13px;
      line-height: 1;
    }}
    .chip button:hover {{ color: var(--text); }}
    .btn-ghost {{
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text-secondary);
      border-radius: 5px;
      padding: 4px 8px;
      font-size: 11.5px;
      cursor: pointer;
      font-family: inherit;
    }}
    .btn-ghost:hover {{ background: var(--surface-hover); color: var(--text); }}
    .btn-ghost:disabled {{ opacity: 0.4; cursor: default; }}
    .table-scroll {{ overflow-x: auto; }}
    table {{ width: 100%; min-width: 780px; border-collapse: collapse; table-layout: fixed; }}
    th, td {{
      padding: 8px 12px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      vertical-align: top;
      overflow-wrap: break-word;
    }}
    th {{
      background: var(--surface-subtle);
      color: var(--text-muted);
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      position: sticky;
      top: 0;
      white-space: nowrap;
    }}
    th.r, td.r {{ text-align: right; }}
    tbody tr:hover {{ background: var(--surface-hover); }}
    tbody tr:last-child td {{ border-bottom: none; }}
    .tag {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 1px 7px;
      border-radius: 4px;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      font-size: 11.5px;
      color: var(--text-secondary);
      white-space: nowrap;
    }}
    .sev-dot {{ width: 6px; height: 6px; border-radius: 50%; flex-shrink: 0; }}
    .sev-high {{ background: var(--neg); }}
    .sev-med {{ background: var(--accent); }}
    .sev-low {{ background: var(--text-muted); }}
    a {{ color: var(--text); text-decoration: none; border-bottom: 1px solid var(--border-strong); }}
    a:hover {{ color: var(--accent); border-bottom-color: var(--accent); }}
    .snippet {{ margin-top: 3px; font-size: 11.5px; color: var(--text-muted); line-height: 1.45; }}
    .evidence-list {{ margin-top: 6px; display: flex; flex-direction: column; gap: 4px; }}
    .evidence-item {{
      border-left: 2px solid var(--border-strong);
      padding-left: 8px;
      font-size: 11.5px;
      line-height: 1.4;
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
      font-size: 10.5px;
      color: var(--text-muted);
    }}
    .thm {{
      font-family: var(--mono);
      font-size: 11.5px;
      color: var(--text-secondary);
      background: var(--surface-subtle);
      padding: 1px 5px;
      border-radius: 4px;
      white-space: nowrap;
    }}
    .table-foot {{
      padding: 8px 14px;
      border-top: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 12px;
      color: var(--text-muted);
    }}
    .cat-controls {{
      padding: 10px 14px;
      border-bottom: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }}
    .cat-controls select {{
      background: var(--surface-subtle);
      border: 1px solid var(--border);
      border-radius: 6px;
      color: var(--text);
      font-family: var(--sans);
      font-size: 12.5px;
      padding: 5px 10px;
      outline: none;
    }}
    .cat-controls select:focus {{ border-color: var(--accent); }}
    .badge {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 1px 7px;
      border-radius: 4px;
      font-size: 11px;
      font-weight: 500;
      white-space: nowrap;
    }}
    .badge.ok {{ color: var(--pos); background: var(--pos-bg); }}
    .badge.rev {{ color: var(--neg); background: var(--neg-bg); }}
    .badge.muted {{ color: var(--text-muted); background: var(--surface-subtle); }}
    .badge.ev-checked {{ color: var(--accent); background: var(--accent-soft); }}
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
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      color: var(--text);
      border-radius: 4px;
      padding: 2px 7px;
      font-size: 11.5px;
      font-family: var(--mono);
      cursor: pointer;
      white-space: nowrap;
    }}
    .badge-btn:hover {{ border-color: var(--accent); color: var(--accent); }}
    dialog.law-modal {{
      width: min(860px, 94vw);
      max-height: 86vh;
      padding: 0;
      border: 1px solid var(--border-strong);
      border-radius: 10px;
      background: var(--surface);
      color: var(--text);
      overflow: hidden;
    }}
    dialog.law-modal::backdrop {{ background: rgba(0, 0, 0, 0.55); }}
    .modal-head {{
      padding: 12px 16px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 12px;
    }}
    .modal-title {{ font-size: 14px; font-weight: 600; }}
    .modal-sub {{ font-size: 12px; color: var(--text-muted); margin-top: 2px; }}
    .modal-body {{
      padding: 14px 16px;
      overflow-y: auto;
      max-height: calc(86vh - 80px);
      white-space: pre-wrap;
      font-family: var(--mono);
      font-size: 12px;
      line-height: 1.55;
      color: var(--text-secondary);
    }}
    .modal-body mark {{
      background: var(--accent-soft);
      color: var(--text);
      padding: 0 2px;
      border-radius: 2px;
    }}
    .home-hero {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 20px 22px;
    }}
    .home-hero h1 {{
      margin: 0;
      font-size: 20px;
      font-weight: 600;
      letter-spacing: -0.02em;
      line-height: 1.25;
    }}
    .home-lead {{
      margin: 8px 0 0;
      font-size: 13.5px;
      line-height: 1.55;
      color: var(--text-secondary);
      max-width: 72ch;
    }}
    .home-actions {{
      margin-top: 14px;
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .btn-primary, .btn-secondary {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 7px 12px;
      border-radius: 6px;
      font-size: 12.5px;
      font-weight: 500;
      text-decoration: none;
    }}
    .btn-primary {{
      background: var(--accent);
      border: 1px solid var(--accent);
      color: #fff;
    }}
    .btn-primary:hover {{
      color: #fff;
      border-color: var(--accent);
      opacity: 0.92;
    }}
    .btn-secondary {{
      background: var(--surface-subtle);
      border: 1px solid var(--border);
      color: var(--text);
    }}
    .btn-secondary:hover {{
      background: var(--surface-hover);
      border-color: var(--border-strong);
      color: var(--accent);
    }}
    .home-grid {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      align-items: stretch;
      gap: 10px;
    }}
    .home-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 16px 18px;
      display: flex;
      flex-direction: column;
    }}
    .home-card h2 {{
      margin: 0 0 6px;
      font-size: 14px;
      font-weight: 600;
      letter-spacing: -0.01em;
    }}
    .home-card p {{
      margin: 0;
      font-size: 13px;
      line-height: 1.55;
      color: var(--text-secondary);
    }}
    .home-card p + p {{ margin-top: 8px; }}
    .home-disclaimer {{
      font-size: 12px;
      color: var(--text-muted);
    }}
    .home-details {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
    }}
    .home-details summary {{
      padding: 10px 14px;
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      list-style: none;
      font-size: 12.5px;
      font-weight: 600;
    }}
    .home-details summary::-webkit-details-marker {{ display: none; }}
    .home-details summary::before {{
      content: "▸";
      color: var(--text-muted);
      font-size: 11px;
    }}
    .home-details[open] summary::before {{ content: "▾"; }}
    .home-details summary .panel-meta {{ margin-left: auto; }}
    .home-details summary:hover {{ background: var(--surface-hover); }}
    .home-details[open] summary {{ border-bottom: 1px solid var(--border); }}
    .home-method {{
      padding: 12px 14px;
      border-top: 1px solid var(--border);
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 10px 18px;
      font-size: 12px;
      color: var(--text-secondary);
      line-height: 1.5;
    }}
    .home-method strong {{ color: var(--text); font-weight: 600; }}
    .home-method code {{
      font-family: var(--mono);
      font-size: 11px;
      color: var(--text);
      background: var(--surface-subtle);
      padding: 1px 4px;
      border-radius: 3px;
    }}
    @media (max-width: 960px) {{
      .shell {{ grid-template-columns: 1fr; }}
      aside {{ position: static; height: auto; border-right: none; border-bottom: 1px solid var(--border); }}
      .stats {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .charts-grid, .home-grid {{ grid-template-columns: minmax(0, 1fr); }}
      .charts-stack {{ height: auto; }}
      .year-panel {{ flex: none; }}
      .year-svg {{ height: 200px; }}
      .topbar-sub, .topbar-sep, .kernel-pill {{ display: none; }}
    }}
    @media (max-width: 480px) {{
      .cat-row {{
        grid-template-columns: minmax(0, 1fr) 52px 44px;
        gap: 4px 10px;
      }}
      .cat-name {{ grid-column: 1; grid-row: 1; }}
      .cat-num {{ grid-column: 2; grid-row: 1; }}
      .cat-pct {{ grid-column: 3; grid-row: 1; }}
      .cat-track {{ grid-column: 1 / -1; grid-row: 2; }}
    }}
  </style>
</head>
<body>
  <div class="shell">
    <aside>
      <div class="brand">
        <span class="brand-mark">PR</span>
        <span>Marechal Cândido Rondon</span>
      </div>

      <div class="nav-group">
        <div class="nav-title">Visão</div>
        <button class="nav-item active" id="tab-home" type="button">
          <span>Início</span>
        </button>
        <button class="nav-item" id="tab-catalog" type="button" style="display:none">
          <span>Catálogo de leis</span><span class="nav-count" id="tab-catalog-count"></span>
        </button>
        <button class="nav-item" id="tab-audit" type="button">
          <span>Auditoria</span><span class="nav-count" id="tab-audit-count"></span>
        </button>
      </div>

      <div class="nav-group" id="audit-nav-cats" style="display:none">
        <div class="nav-title">Categorias</div>
        <div id="nav-cats"></div>
      </div>

      <div class="nav-group" id="audit-nav-tipos" style="display:none">
        <div class="nav-title">Tipo de norma</div>
        <div id="nav-tipos"></div>
      </div>

      <div class="sidebar-foot">
        Fonte: <a href="https://sapl.marechalcandidorondon.pr.leg.br/" target="_blank" rel="noopener">SAPL Câmara Municipal ↗</a><br />
        Código: <a href="{REPO_URL}" target="_blank" rel="noopener">GitHub ↗</a>
      </div>
    </aside>

    <div class="main">
      <header class="topbar">
        <span class="topbar-title" id="topbar-title">Início</span>
        <span class="topbar-sep">/</span>
        <span class="topbar-sub">Marechal Cândido Rondon, PR</span>
        <div class="search-box" id="search-box" style="display:none">
          <input id="q" type="search" placeholder="Filtrar norma, detalhe, trecho, teorema..." />
          <span class="kbd">/</span>
        </div>
        <a class="kernel-pill" href="{REPO_URL}" target="_blank" rel="noopener" style="text-decoration:none"><span class="kernel-dot"></span>Lean 4.36 · 0 sorry ↗</a>
      </header>

      <main class="content" id="view-home">
        <section class="home-hero">
          <h1>Legislação de Marechal Cândido Rondon em linguagem clara</h1>
          <p class="home-lead">
            Este site reúne as leis públicas da Câmara Municipal de Marechal Cândido Rondon (PR)
            para pesquisa rápida e aplica conferências automáticas que apontam inconsistências
            objetivas nos textos oficiais.
          </p>
          <div class="home-actions">
            <a class="btn-primary" id="home-cta-catalog" href="#catalogo" style="display:none">Explorar catálogo de leis</a>
            <a class="btn-secondary" id="home-cta-audit" href="#auditoria">Ver auditoria</a>
          </div>
        </section>

        <section class="home-grid">
          <article class="home-card">
            <h2>O que este projeto faz</h2>
            <p>
              Coleta as leis públicas do SAPL da Câmara, extrai o texto para consulta aberta e confere
              regras objetivas (datas impossíveis, artigos duplicados, somas orçamentárias erradas e
              citações a leis revogadas). Usa o Lean 4 para verificar cada achado.
            </p>
          </article>

          <article class="home-card">
            <h2>O que é Lean?</h2>
            <p>
              Lean é um programa que confere demonstrações lógicas e matemáticas passo a passo, sem
              aceitar atalhos. Aqui, cada inconsistência vira uma checagem automática que o Lean
              valida sozinho a partir dos dados extraídos.
            </p>
          </article>

          <article class="home-card">
            <h2>O que é um achado?</h2>
            <p>
              É uma inconsistência objetiva encontrada no texto ou no cadastro de uma lei, como citar
              uma norma já revogada ou repetir o número de um artigo.
            </p>
            <p class="home-disclaimer">
              Um achado não decide se uma lei é válida ou inválida e não substitui decisão judicial
              nem parecer jurídico oficial.
            </p>
          </article>
        </section>

        <details class="home-details" id="home-explanations">
          <summary>
            <span>O que significa cada categoria</span>
            <span class="panel-meta">LC 95/1998 · LC 107/2001</span>
          </summary>
          <div class="panel-body glossary" id="glossary"></div>
          <div class="home-method">
            <div>
              <strong>Padrão (LC 95/1998, LC 107/2001 e LexML URN):</strong>
              As Leis Complementares federais 95/1998 e 107/2001 definem como leis brasileiras devem
              ser escritas, numeradas e revogadas. Cada norma também recebe um código padronizado
              (LexML URN) para organizar as referências.
            </div>
            <div>
              <strong>Prova (<code>decide +kernel</code>):</strong>
              Cada achado é checado pelo núcleo do Lean 4 com <code>decide +kernel</code>, sem etapas
              puladas (<code>0 sorry</code>), garantindo que a regra realmente se aplica ao texto
              extraído do SAPL.
            </div>
          </div>
        </details>
      </main>

      <main class="content" id="view-audit" style="display:none">
        <section class="stats" id="stats"></section>

        <section class="charts-grid">
          <div class="panel">
            <div class="panel-head">
              <span class="panel-title">Distribuição por categoria</span>
              <span class="panel-meta" id="cat-meta"></span>
            </div>
            <div class="panel-body" id="cat-chart"></div>
          </div>

          <div class="charts-stack">
            <div class="panel year-panel">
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
            </div>

            <div class="panel">
              <div class="panel-head">
                <span class="panel-title">Extração de texto</span>
                <span class="panel-meta" id="extraction-meta"></span>
              </div>
              <div class="panel-body" id="extraction-chart"></div>
            </div>
          </div>
        </section>

        <section class="panel" id="audit-findings-panel">
          <div class="panel-head">
            <span class="panel-title">Achados</span>
            <span class="panel-meta" id="match-count"></span>
          </div>
          <div class="evidence-note">
            O selo de evidência indica o estágio da proposição codificada (extração, regra do analisador ou verificação pelo kernel do Lean). Nenhum selo confirma automaticamente a fidelidade da extração de PDF, OCR ou metadados do SAPL.
          </div>
          <div class="toolbar" id="active-filters" style="display:none"></div>
          <div class="table-scroll">
            <table>
              <colgroup>
                <col style="width:76px" />
                <col style="width:225px" />
                <col style="width:230px" />
                <col style="width:68px" />
                <col />
              </colgroup>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Categoria</th>
                  <th>Leis</th>
                  <th class="r">Ano</th>
                  <th>Detalhe</th>
                </tr>
              </thead>
              <tbody id="tbody"></tbody>
            </table>
          </div>
          <div class="table-foot">
            <span class="num" id="page-info"></span>
            <div style="display:flex;gap:6px">
              <button class="btn-ghost" id="prev-btn" type="button">Anterior</button>
              <button class="btn-ghost" id="next-btn" type="button">Próxima</button>
            </div>
          </div>
        </section>
      </main>

      <main class="content" id="view-catalog" style="display:none">
        <section class="panel">
          <div class="panel-head">
            <span class="panel-title">Catálogo completo de leis</span>
            <span class="panel-meta" id="cat-law-meta"></span>
          </div>
          <div class="cat-controls">
            <select id="law-tema" aria-label="Tema">
              <option value="">Todos os temas</option>
            </select>
            <select id="law-tipo" aria-label="Tipo de norma">
              <option value="">Todos os tipos</option>
              <option value="LO">Lei Ordinária (LO)</option>
              <option value="LC">Lei Complementar (LC)</option>
              <option value="LOM">Lei Orgânica (LOM)</option>
              <option value="ELO">Emenda à LOM (ELO)</option>
            </select>
            <select id="law-ano" aria-label="Ano">
              <option value="0">Todos os anos</option>
            </select>
            <select id="law-status" aria-label="Situação">
              <option value="">Todas as situações</option>
              <option value="vigente">Em vigor</option>
              <option value="revogada">Revogadas</option>
              <option value="achados">Com achados</option>
              <option value="sem_texto">Sem texto extraído</option>
            </select>
          </div>
          <div class="table-scroll">
            <table>
              <colgroup>
                <col style="width:130px" />
                <col style="width:108px" />
                <col />
                <col style="width:105px" />
                <col style="width:88px" />
              </colgroup>
              <thead>
                <tr>
                  <th>Norma</th>
                  <th>Data</th>
                  <th>Ementa</th>
                  <th>Situação</th>
                  <th class="r">Achados</th>
                </tr>
              </thead>
              <tbody id="law-tbody"></tbody>
            </table>
          </div>
          <div class="table-foot">
            <span class="num" id="law-page-info"></span>
            <div style="display:flex;gap:6px">
              <button class="btn-ghost" id="law-prev-btn" type="button">Anterior</button>
              <button class="btn-ghost" id="law-next-btn" type="button">Próxima</button>
            </div>
          </div>
        </section>
      </main>
    </div>
  </div>

  <div class="chart-tooltip" id="year-tooltip" role="tooltip" hidden></div>

  <dialog class="law-modal" id="law-modal">
    <div class="modal-head">
      <div>
        <div class="modal-title" id="modal-title"></div>
        <div class="modal-sub" id="modal-sub"></div>
      </div>
      <div style="display:flex;gap:8px;align-items:center">
        <a class="badge-btn" id="modal-achados" style="display:none"></a>
        <a class="badge-btn" id="modal-sapl" href="#" target="_blank" rel="noopener">SAPL ↗</a>
        <a class="badge-btn" id="modal-pdf" href="#" target="_blank" rel="noopener">PDF ↗</a>
        <button class="btn-ghost" id="modal-close" type="button">Fechar</button>
      </div>
    </div>
    <div class="modal-body" id="modal-body">Carregando...</div>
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
    const PAGE_SIZE = 100;
    const state = {{ q: "", cat: "", tipo: "", ano: 0, lei: 0, page: 1 }};
    const originLawLabels = new Map();
    for (const r of rows) {{
      if (Number.isSafeInteger(r.origin_law_id) && r.origin_law_id > 0 && !originLawLabels.has(r.origin_law_id)) {{
        originLawLabels.set(r.origin_law_id, r.norma_origem || `Norma #${{r.origin_law_id}}`);
      }}
    }}

    function auditLawHref(lawId) {{
      const params = new URLSearchParams();
      params.set("lei", String(lawId));
      return `#auditoria?${{params.toString()}}`;
    }}

    function parseAuditLawId(hash) {{
      const raw = String(hash || "").replace(/^#/, "");
      const qIdx = raw.indexOf("?");
      const base = qIdx === -1 ? raw : raw.slice(0, qIdx);
      if (base !== "auditoria") return {{ isAudit: false, hasQuery: false, lawId: 0 }};
      if (qIdx === -1) return {{ isAudit: true, hasQuery: false, lawId: 0 }};
      const params = new URLSearchParams(raw.slice(qIdx + 1));
      if (!params.has("lei")) return {{ isAudit: true, hasQuery: true, lawId: 0 }};
      const val = (params.get("lei") || "").trim();
      if (!/^[1-9]\\d*$/.test(val)) return {{ isAudit: true, hasQuery: true, lawId: 0 }};
      const num = Number(val);
      if (!Number.isSafeInteger(num) || num <= 0 || !originLawLabels.has(num)) {{
        return {{ isAudit: true, hasQuery: true, lawId: 0 }};
      }}
      return {{ isAudit: true, hasQuery: true, lawId: num }};
    }}

    function parseHashRoute(hash) {{
      const raw = String(hash || "").replace(/^#/, "");
      const qIdx = raw.indexOf("?");
      const base = qIdx === -1 ? raw : raw.slice(0, qIdx);
      if (base === "" || base === "inicio") return {{ view: "home" }};
      if (base === "catalogo") return {{ view: "catalog" }};
      if (base === "auditoria") {{
        const audit = parseAuditLawId(hash);
        return {{ view: "audit", hasQuery: audit.hasQuery, lawId: audit.lawId }};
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
      if (ev === "structurally_checked") return "ev-checked";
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

    function achadosSummarySub(list) {{
      const verifiedCount = list.filter(r => r.evidencia === "kernel_verified").length;
      if (verifiedCount > 0) {{
        return `${{verifiedCount.toLocaleString("pt-BR")}} / ${{list.length.toLocaleString("pt-BR")}} proposições verificadas pelo Lean`;
      }}
      const checkedCount = list.filter(r => r.evidencia === "structurally_checked").length;
      if (checkedCount > 0) {{
        return `${{checkedCount.toLocaleString("pt-BR")}} / ${{list.length.toLocaleString("pt-BR")}} checados pelo analisador`;
      }}
      const extractedCount = list.filter(r => r.evidencia === "source_extracted").length;
      if (extractedCount > 0) {{
        return `${{extractedCount.toLocaleString("pt-BR")}} / ${{list.length.toLocaleString("pt-BR")}} dados extraídos`;
      }}
      return "0 proposições verificadas pelo Lean";
    }}

    function renderStats() {{
      const total = resumo.normas_no_catalogo || 0;
      const comTexto = resumo.normas_com_texto || 0;
      const pct = total ? (comTexto / total) * 100 : 0;
      const pctClass = pct >= 85 ? "pos" : "neu";
      const rev = resumo.normas_revogadas_detectadas || 0;
      const ach = resumo.total_achados || rows.length;
      const ocr = (resumo.extracao && resumo.extracao.ocr) || 0;
      const highCount = rows.filter(r => catSev(r.categoria) === "high").length;
      const achSub = achadosSummarySub(rows);

      const tiles = [
        ["Normas no catálogo", total.toLocaleString("pt-BR"), "SAPL", "neu", "LO, LC, LOM e Emendas"],
        ["Textos extraídos", comTexto.toLocaleString("pt-BR"), `${{pct.toFixed(1)}}%`, pctClass, ocr ? `${{ocr.toLocaleString("pt-BR")}} via OCR` : "Extração nativa + cache"],
        ["Normas revogadas", rev.toLocaleString("pt-BR"), `${{comTexto ? ((rev / comTexto) * 100).toFixed(1) : "0.0"}}%`, "neu", "Revogação expressa"],
        ["Achados", ach.toLocaleString("pt-BR"), highCount ? `${{highCount}} críticos` : "0 críticos", highCount ? "neg" : "pos", achSub],
      ];

      document.getElementById("stats").innerHTML = tiles.map(([label, val, delta, cls, sub]) => `
        <div class="stat">
          <div class="stat-head">
            <span class="stat-label">${{esc(label)}}</span>
            <span class="delta ${{cls}}">${{esc(delta)}}</span>
          </div>
          <div class="stat-val">${{esc(val)}}</div>
          <div class="stat-sub">${{esc(sub)}}</div>
        </div>
      `).join("");
    }}

    function renderSidebar() {{
      const catCounts = {{}};
      const tipoCounts = {{}};
      for (const r of rows) {{
        catCounts[r.categoria] = (catCounts[r.categoria] || 0) + 1;
        tipoCounts[r.tipo] = (tipoCounts[r.tipo] || 0) + 1;
      }}

      const catEntries = Object.entries(catCounts).sort((a, b) => b[1] - a[1]);
      document.getElementById("nav-cats").innerHTML =
        `<button class="nav-item ${{state.cat === "" ? "active" : ""}}" data-cat="">
           <span>Todos</span><span class="nav-count">${{rows.length}}</span>
         </button>` +
        catEntries.map(([c, n]) => `
          <button class="nav-item ${{state.cat === c ? "active" : ""}}" data-cat="${{esc(c)}}" title="${{esc(catDesc(c))}}">
            <span>${{esc(catLabel(c))}}</span><span class="nav-count">${{n}}</span>
          </button>
        `).join("");

      document.getElementById("nav-cats").querySelectorAll("button").forEach(btn => {{
        btn.addEventListener("click", () => {{
          state.cat = btn.dataset.cat;
          state.page = 1;
          render();
        }});
      }});

      const tipoLabels = {{ LO: "Lei Ordinária", LC: "Lei Complementar", LOM: "Lei Orgânica", ELO: "Emenda à LOM" }};
      const tipoEntries = Object.entries(tipoCounts).sort((a, b) => b[1] - a[1]);
      document.getElementById("nav-tipos").innerHTML =
        `<button class="nav-item ${{state.tipo === "" ? "active" : ""}}" data-tipo="">
           <span>Todos os tipos</span><span class="nav-count">${{rows.length}}</span>
         </button>` +
        tipoEntries.map(([t, n]) => `
          <button class="nav-item ${{state.tipo === t ? "active" : ""}}" data-tipo="${{esc(t)}}">
            <span>${{esc(tipoLabels[t] || t)}}</span><span class="nav-count">${{n}}</span>
          </button>
        `).join("");

      document.getElementById("nav-tipos").querySelectorAll("button").forEach(btn => {{
        btn.addEventListener("click", () => {{
          state.tipo = btn.dataset.tipo;
          state.page = 1;
          render();
        }});
      }});
    }}

    function renderCatChart() {{
      const counts = {{}};
      for (const r of rows) counts[r.categoria] = (counts[r.categoria] || 0) + 1;
      const entries = Object.entries(counts).sort((a, b) => b[1] - a[1]);
      const max = entries.length ? entries[0][1] : 1;
      const total = rows.length || 1;
      document.getElementById("cat-meta").textContent = `${{entries.length}} categorias`;

      const el = document.getElementById("cat-chart");
      el.innerHTML = entries.map(([cat, n]) => `
        <div class="cat-row ${{state.cat === cat ? "active" : ""}}" data-cat="${{esc(cat)}}" title="${{esc(catDesc(cat))}}">
          <span class="cat-name">${{esc(catLabel(cat))}}</span>
          <div class="cat-track"><div class="cat-fill" style="width:${{(n / max) * 100}}%"></div></div>
          <span class="cat-num">${{n.toLocaleString("pt-BR")}}</span>
          <span class="cat-pct">${{((n / total) * 100).toFixed(0)}}%</span>
        </div>
      `).join("");

      el.querySelectorAll(".cat-row").forEach(row => {{
        row.addEventListener("click", () => {{
          const c = row.dataset.cat;
          state.cat = state.cat === c ? "" : c;
          state.page = 1;
          render();
        }});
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
      const selected = state.ano === point.year;
      const filterable = point.achados > 0;
      const leisText = hasLawsSeries ? point.leis.toLocaleString("pt-BR") : "Indisponível";
      const achadosText = point.achados.toLocaleString("pt-BR");
      const ratioText = hasLawsSeries && point.leis > 0
        ? (point.achados / point.leis).toLocaleString("pt-BR", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }})
        : null;
      const note = filterable
        ? (selected ? "Clique ou pressione Enter para remover filtro" : "Clique ou pressione Enter para filtrar")
        : "Sem achados neste ano";
      const ratioHtml = ratioText !== null
        ? `<div class="chart-tooltip-row"><span class="chart-tooltip-label">Achados por lei publicada</span><span class="chart-tooltip-val">${{esc(ratioText)}}</span></div>`
        : "";
      const html = `
        <div class="chart-tooltip-head">
          <span>${{point.year}}</span>
          ${{selected ? `<span class="chart-tooltip-tag">Filtro ativo</span>` : ""}}
        </div>
        <div class="chart-tooltip-row">
          <span class="chart-tooltip-label"><span class="chart-legend-swatch" style="background:${{hasLawsSeries ? "var(--pos)" : "var(--text-muted)"}}"></span>Leis publicadas</span>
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
        selected,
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

    function toggleYearFilter(year, achados, restoreFocus) {{
      if (achados <= 0) return false;
      state.ano = state.ano === year ? 0 : year;
      state.page = 1;
      render();
      const svg = document.getElementById("year-chart");
      const nextGroup = svg && typeof svg.querySelector === "function"
        ? svg.querySelector(`.year-group[data-ano="${{year}}"]`)
        : null;
      if (restoreFocus && nextGroup && typeof nextGroup.focus === "function") {{
        if (document.activeElement !== nextGroup) nextGroup.focus();
      }} else if (nextGroup) {{
        const {{ hasLawsSeries, points }} = buildYearTimelineData();
        const pt = points.find(p => p.year === year);
        if (pt) showYearTooltip(pt, hasLawsSeries, nextGroup);
      }}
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
          ? `<span class="chart-legend-item"><span class="chart-legend-swatch" style="background:var(--pos)"></span>Leis publicadas</span>`
          : `<span class="chart-legend-item is-unavailable"><span class="chart-legend-swatch" style="background:var(--text-muted)"></span>Leis publicadas (indisponível)</span>`;
        legendEl.innerHTML = `${{lawsLegend}}<span class="chart-legend-item"><span class="chart-legend-swatch" style="background:var(--accent)"></span>Achados</span>`;
      }}

      hideYearTooltip();
      if (!years.length) {{
        if (metaEl) metaEl.textContent = "";
        svg.setAttribute("viewBox", "0 0 480 184");
        svg.innerHTML = `<text x="240" y="92" text-anchor="middle" dominant-baseline="middle" font-size="12.5" fill="currentColor" fill-opacity="0.55">Sem dados por ano</text>`;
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

      const parts = [];
      for (const val of ticks) {{
        const y = padT + innerH - (val / axisMax) * innerH;
        parts.push(`<line x1="${{padL}}" y1="${{y.toFixed(1)}}" x2="${{W - padR}}" y2="${{y.toFixed(1)}}" stroke="currentColor" stroke-opacity="${{val === 0 ? "0.18" : "0.1"}}" />`);
        parts.push(`<text x="${{padL - 6}}" y="${{(y + 3).toFixed(1)}}" text-anchor="end" font-family="ui-monospace,monospace" font-size="10" fill="currentColor" fill-opacity="0.5">${{val.toLocaleString("pt-BR")}}</text>`);
      }}

      const pairGap = step >= 10 ? 1.5 : 0.5;
      const groupPad = Math.max(1, Math.min(6, step * 0.14));
      const availW = Math.max(2, step - groupPad * 2);
      const groupedBarW = Math.max(1.5, Math.min(18, (availW - pairGap) / 2));
      const singleBarW = Math.max(3, Math.min(24, step - 3));
      const preferredYear = focusedYear || state.ano;
      const focusIdx = Math.max(0, points.findIndex(p => p.year === preferredYear));

      points.forEach((p, i) => {{
        const slotX = padL + i * step;
        const selected = state.ano === p.year;
        const dimmed = state.ano > 0 && !selected;
        const filterable = p.achados > 0;
        const info = formatYearTooltip(p, hasLawsSeries);
        const cls = [
          "year-group",
          filterable ? "is-filterable" : "is-catalog-only",
          selected ? "is-selected" : "",
          dimmed ? "is-dimmed" : "",
        ].filter(Boolean).join(" ");
        const tabIdx = i === focusIdx ? "0" : "-1";
        const roleAttr = filterable ? ` role="button" aria-pressed="${{selected ? "true" : "false"}}"` : ` aria-disabled="true"`;

        const groupParts = [];
        groupParts.push(`<rect class="year-hit" x="${{slotX.toFixed(1)}}" y="${{padT}}" width="${{step.toFixed(1)}}" height="${{innerH.toFixed(1)}}" rx="3" />`);
        if (selected) {{
          groupParts.push(`<line class="year-sel-bar" x1="${{(slotX + 2).toFixed(1)}}" y1="${{(padT + 1.5).toFixed(1)}}" x2="${{(slotX + step - 2).toFixed(1)}}" y2="${{(padT + 1.5).toFixed(1)}}" stroke="var(--accent)" stroke-width="2.5" stroke-linecap="round" />`);
        }}

        if (hasLawsSeries) {{
          const pairW = groupedBarW * 2 + pairGap;
          const pairX = slotX + (step - pairW) / 2;
          if (p.leis > 0) {{
            const hL = Math.max(2, (p.leis / axisMax) * innerH);
            const topL = padT + innerH - hL;
            groupParts.push(`<rect class="year-bar year-bar-laws" x="${{pairX.toFixed(1)}}" y="${{topL.toFixed(1)}}" width="${{groupedBarW.toFixed(1)}}" height="${{hL.toFixed(1)}}" rx="1.5" fill="var(--pos)" fill-opacity="0.88" />`);
          }}
          if (p.achados > 0) {{
            const hA = Math.max(2, (p.achados / axisMax) * innerH);
            const topA = padT + innerH - hA;
            groupParts.push(`<rect class="year-bar year-bar-achados" x="${{(pairX + groupedBarW + pairGap).toFixed(1)}}" y="${{topA.toFixed(1)}}" width="${{groupedBarW.toFixed(1)}}" height="${{hA.toFixed(1)}}" rx="1.5" fill="var(--accent)" fill-opacity="0.92" />`);
          }}
        }} else if (p.achados > 0) {{
          const hA = Math.max(2, (p.achados / axisMax) * innerH);
          const topA = padT + innerH - hA;
          const barX = slotX + (step - singleBarW) / 2;
          groupParts.push(`<rect class="year-bar year-bar-achados" x="${{barX.toFixed(1)}}" y="${{topA.toFixed(1)}}" width="${{singleBarW.toFixed(1)}}" height="${{hA.toFixed(1)}}" rx="1.5" fill="var(--accent)" fill-opacity="0.92" />`);
        }}

        parts.push(`<g class="${{cls}}" data-ano="${{p.year}}" data-index="${{i}}" tabindex="${{tabIdx}}"${{roleAttr}} aria-label="${{esc(info.ariaLabel)}}">${{groupParts.join("")}}</g>`);

        const showLabel = i === points.length - 1
          || (i % labelEvery === 0 && (points.length - 1 - i) >= Math.ceil(labelEvery * 0.6));
        if (showLabel) {{
          parts.push(`<text x="${{(slotX + step / 2).toFixed(1)}}" y="${{H - 6}}" text-anchor="middle" font-family="ui-monospace,monospace" font-size="10" fill="currentColor" fill-opacity="0.55">${{p.year}}</text>`);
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
            toggleYearFilter(point.year, point.achados, false);
          }} else {{
            showYearTooltip(point, hasLawsSeries, group);
          }}
        }});
        group.addEventListener("keydown", e => {{
          if (e.key === "Enter" || e.key === " ") {{
            if (typeof e.preventDefault === "function") e.preventDefault();
            if (point.achados > 0) {{
              toggleYearFilter(point.year, point.achados, true);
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
      const total = resumo.normas_no_catalogo || 0;
      const comTexto = resumo.normas_com_texto || 0;
      const ext = resumo.extracao || {{}};
      const semTexto = (ext.cached_none || 0) + (ext.none || 0);
      const placeholder = ext.placeholder || 0;
      const noPdf = ext.no_pdf || 0;
      const semUrl = ext.sem_url_pdf || 0;
      const downloadFalhou = Math.max(0, noPdf - semUrl);

      const items = [
        ["Texto extraído", comTexto, "var(--pos)"],
        ["PDF sem texto / ilegível", semTexto, "var(--neg)"],
        ["PDF indisponível no SAPL", downloadFalhou, "var(--neg)"],
        ["Stub de migração", placeholder, "var(--text-muted)"],
        ["Sem link de PDF", semUrl, "var(--text-muted)"],
      ].filter(([, n]) => n > 0);

      const faltam = Math.max(0, total - comTexto);
      document.getElementById("extraction-meta").textContent =
        `${{comTexto.toLocaleString("pt-BR")}} / ${{total.toLocaleString("pt-BR")}} (${{faltam.toLocaleString("pt-BR")}} sem texto)`;

      const max = total || 1;
      document.getElementById("extraction-chart").innerHTML = items.map(([label, n, color]) => `
        <div class="cat-row" style="cursor:default">
          <span class="cat-name">${{esc(label)}}</span>
          <div class="cat-track"><div class="cat-fill" style="width:${{Math.max(0.8, (n / max) * 100)}}%;background:${{color}}"></div></div>
          <span class="cat-num">${{n.toLocaleString("pt-BR")}}</span>
          <span class="cat-pct">${{((n / max) * 100).toFixed(1)}}%</span>
        </div>
      `).join("");
    }}

    function filteredRows() {{
      const q = state.q.trim().toLowerCase();
      return rows.filter(r => {{
        if (state.cat && r.categoria !== state.cat) return false;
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
      const counts = {{}};
      for (const r of rows) counts[r.categoria] = (counts[r.categoria] || 0) + 1;
      const entries = Object.entries(counts).sort((a, b) => b[1] - a[1]);
      document.getElementById("glossary").innerHTML = entries.map(([cat]) => `
        <div class="glossary-item">
          <strong>${{esc(catLabel(cat))}}:</strong> ${{esc(catDesc(cat))}}
        </div>
      `).join("");
    }}

    function renderFilterBar() {{
      const bar = document.getElementById("active-filters");
      const chips = [];
      if (state.lei) chips.push(["lei", `Norma: ${{originLawLabels.get(state.lei) || `#${{state.lei}}`}}`]);
      if (state.cat) chips.push(["cat", `Categoria: ${{catLabel(state.cat)}}`]);
      if (state.tipo) chips.push(["tipo", `Tipo: ${{state.tipo}}`]);
      if (state.ano) chips.push(["ano", `Ano: ${{state.ano}}`]);
      if (state.q.trim()) chips.push(["q", `Busca: "${{state.q.trim()}}"`]);

      if (!chips.length) {{
        bar.style.display = "none";
        bar.innerHTML = "";
        return;
      }}
      bar.style.display = "flex";
      bar.innerHTML =
        chips.map(([k, label]) => `<span class="chip">${{esc(label)}} <button data-clear="${{k}}" aria-label="Remover filtro">×</button></span>`).join("") +
        `<button class="btn-ghost" id="clear-all" type="button" style="margin-left:auto">Limpar</button>`;

      bar.querySelectorAll("button[data-clear]").forEach(btn => {{
        btn.addEventListener("click", () => {{
          const k = btn.dataset.clear;
          if (k === "ano") state.ano = 0;
          else if (k === "lei") {{
            state.lei = 0;
            if (location.hash !== "#auditoria") history.replaceState(null, "", "#auditoria");
          }} else state[k] = "";
          if (k === "q") document.getElementById("q").value = "";
          state.page = 1;
          render();
        }});
      }});
      document.getElementById("clear-all").addEventListener("click", () => {{
        const hadLei = state.lei !== 0;
        state.q = ""; state.cat = ""; state.tipo = ""; state.ano = 0; state.lei = 0; state.page = 1;
        document.getElementById("q").value = "";
        if (hadLei && location.hash !== "#auditoria") history.replaceState(null, "", "#auditoria");
        render();
      }});
    }}

    function renderTable() {{
      const list = filteredRows();
      const totalPages = Math.max(1, Math.ceil(list.length / PAGE_SIZE));
      if (state.page > totalPages) state.page = totalPages;
      const start = (state.page - 1) * PAGE_SIZE;
      const slice = list.slice(start, start + PAGE_SIZE);

      document.getElementById("match-count").textContent =
        `${{list.length.toLocaleString("pt-BR")}} / ${{rows.length.toLocaleString("pt-BR")}}`;

      document.getElementById("tbody").innerHTML = slice.map(r => {{
        const idHtml = r.url_prova
          ? `<a href="${{esc(r.url_prova)}}" target="_blank" rel="noopener" title="Ver proposição em Lean (${{esc(r.teorema)}})">${{esc(r.id)}} ↗</a>`
          : esc(r.id);
        const origemHtml = r.origin_law_id != null
          ? `<a href="${{esc(r.url_origem || "#")}}" target="_blank" rel="noopener" data-open-id="${{r.origin_law_id}}">${{esc(r.norma_origem)}}</a>`
          : `<a href="${{esc(r.url_origem)}}" target="_blank" rel="noopener">${{esc(r.norma_origem)}}</a>`;
        const alvoHtml = r.norma_alvo && r.norma_alvo !== r.norma_origem
          ? `<span style="color:var(--text-muted);margin:0 5px">→</span><a href="${{esc(r.url_alvo)}}" target="_blank" rel="noopener">${{esc(r.norma_alvo)}}</a>`
          : "";
        const scopeHtml = renderScopeBadge(r);
        const evs = Array.isArray(r.evidencias) ? r.evidencias : [];
        const evidenceHtml = evs.length
          ? `<div class="evidence-list">${{evs.map(ev => `
              <div class="evidence-item">
                <div class="evidence-quote">“${{esc(ev.trecho_exato)}}”</div>
                <div class="evidence-meta" title="${{esc(ev.sha256 ? `SHA-256: ${{ev.sha256}}` : "")}}">${{esc(formatEvidenceLoc(ev))}}</div>
              </div>
            `).join("")}}</div>`
          : (r.trecho ? `<div class="snippet">${{esc(r.trecho)}}</div>` : "");
        return `
        <tr>
          <td class="num" style="white-space:nowrap;color:var(--text-muted)">${{idHtml}}</td>
          <td>
            <span class="tag" title="${{esc(catDesc(r.categoria))}}">
              <span class="sev-dot sev-${{catSev(r.categoria)}}"></span>
              ${{esc(catLabel(r.categoria))}}
            </span>
            <div class="ev-wrap">
              <span class="badge ev-badge ${{evClass(r.evidencia)}}">${{esc(evLabel(r.evidencia))}}</span>
              <div class="ev-desc">${{esc(evDesc(r.evidencia))}}</div>
            </div>
            ${{scopeHtml}}
          </td>
          <td>
            <div style="line-height:1.45">${{origemHtml}}${{alvoHtml}}</div>
            <div style="margin-top:3px"><span class="badge muted">${{esc(topicLabel(r.tema))}}</span></div>
          </td>
          <td class="r num" style="color:var(--text-muted)">${{r.ano || "—"}}</td>
          <td>
            <div>${{esc(r.detalhe)}}</div>
            ${{evidenceHtml}}
          </td>
        </tr>
      `;
      }}).join("");

      document.getElementById("page-info").textContent = `Página ${{state.page}} / ${{totalPages}}`;
      document.getElementById("prev-btn").disabled = state.page <= 1;
      document.getElementById("next-btn").disabled = state.page >= totalPages;
    }}

    function render() {{
      renderSidebar();
      renderCatChart();
      renderYearChart();
      renderFilterBar();
      renderTable();
    }}

    renderStats();
    renderExtractionChart();
    renderGlossary();
    render();
    window.addEventListener("resize", () => {{
      if (activeView === "audit") {{
        renderYearChart();
      }}
    }});

    const searchInput = document.getElementById("q");
    let ftTimer = null;
    searchInput.addEventListener("input", e => {{
      if (activeView === "audit") {{
        state.q = e.target.value;
        state.page = 1;
        renderFilterBar();
        renderTable();
      }} else if (activeView === "catalog") {{
        catState.q = e.target.value;
        catState.page = 1;
        renderCatalog();
        clearTimeout(ftTimer);
        ftTimer = setTimeout(() => runFullTextSearch(catState.q), 180);
      }}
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
    let activeView = "home";
    const catState = {{
      laws: null,
      loading: false,
      q: "",
      tema: "",
      tipo: "",
      ano: 0,
      status: "",
      page: 1,
      pageSize: 100,
      ftIds: null,
      ftTokens: [],
      ftBusy: false,
    }};
    const shardCache = new Map();
    const txtCache = new Map();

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
      const p = fetch(`search/${{hex}}.json`).then(r => r.ok ? r.json() : {{}}).catch(() => ({{}}));
      shardCache.set(idx, p);
      return p;
    }}
    let catalogPromise = null;
    function loadCatalog() {{
      if (catState.laws) return Promise.resolve(catState.laws);
      if (catalogPromise) return catalogPromise;
      catState.loading = true;
      if (activeView === "catalog") {{
        document.getElementById("law-tbody").innerHTML = `<tr><td colspan="5" class="empty">Carregando catálogo de leis...</td></tr>`;
      }}
      catalogPromise = (async () => {{
        try {{
          const res = await fetch("laws.json");
          if (!res.ok) throw new Error(res.statusText || `HTTP ${{res.status}}`);
          const laws = await res.json();
          catState.laws = laws;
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
            document.getElementById("law-tbody").innerHTML = `<tr><td colspan="5" class="empty">Não foi possível carregar laws.json.</td></tr>`;
          }}
          throw err;
        }} finally {{
          catState.loading = false;
          catalogPromise = null;
          if (catState.laws && activeView === "catalog") {{
            renderCatalog();
          }}
        }}
      }})();
      return catalogPromise;
    }}
    let ftReqSeq = 0;
    async function runFullTextSearch(rawQ) {{
      const tokens = tokenizeQuery(rawQ);
      catState.ftTokens = tokens;
      if (!tokens.length) {{
        catState.ftIds = null;
        catState.ftBusy = false;
        renderCatalog();
        return;
      }}
      const seq = ++ftReqSeq;
      catState.ftBusy = true;
      renderCatalog();
      const shardIds = [...new Set(tokens.map(t => fnv1a32(t) & 63))];
      const loaded = await Promise.all(shardIds.map(fetchShard));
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
        if (qRaw) {{
          const metaHit = normAscii(`${{l.t}} ${{l.n}}/${{l.y}} ${{l.e}}`).includes(qRaw);
          const ftHit = catState.ftIds ? catState.ftIds.has(l.id) : false;
          if (!metaHit && !ftHit) return false;
        }}
        return true;
      }});
    }}
    function renderCatalog() {{
      if (!catState.laws) return;
      const list = filteredLaws();
      const total = list.length;
      const totalPages = Math.max(1, Math.ceil(total / catState.pageSize));
      if (catState.page > totalPages) catState.page = totalPages;
      const start = (catState.page - 1) * catState.pageSize;
      const slice = list.slice(start, start + catState.pageSize);
      const statusSuffix = catState.ftBusy ? " · buscando no texto integral..." : "";
      document.getElementById("cat-law-meta").textContent = `${{fmt(total)}} / ${{fmt(catState.laws.length)}} leis${{statusSuffix}}`;
      const tbody = document.getElementById("law-tbody");
      if (!slice.length) {{
        tbody.innerHTML = `<tr><td colspan="5" class="empty">Nenhuma lei encontrada com esses filtros.</td></tr>`;
      }} else {{
        tbody.innerHTML = slice.map(l => {{
          const label = `${{l.t}} ${{l.n}}/${{l.y}}`;
          const statusHtml = l.r
            ? `<span class="badge rev" title="Revogada por ${{esc(l.r)}}">Revogada</span>`
            : `<span class="badge ok">Em vigor</span>`;
          const achHtml = l.f > 0
            ? `<a class="badge-btn" href="${{esc(auditLawHref(l.id))}}">${{l.f}}</a>`
            : `<span style="color:var(--text-muted)">0</span>`;
          return `
            <tr>
              <td class="norma">
                <a href="${{esc(l.u || "#")}}" data-open-id="${{l.id}}">${{esc(label)}}</a>
              </td>
              <td class="num" style="white-space:nowrap">${{esc(l.d || String(l.y))}}</td>
              <td>
                <div>${{esc(l.e || "(sem ementa)")}}</div>
                <div style="margin-top:3px"><span class="badge muted">${{esc(topicLabel(l.c))}}</span></div>
              </td>
              <td>${{statusHtml}}</td>
              <td class="r">${{achHtml}}</td>
            </tr>`;
        }}).join("");
      }}
      document.getElementById("law-page-info").textContent = `Página ${{catState.page}} / ${{totalPages}}`;
      document.getElementById("law-prev-btn").disabled = catState.page <= 1;
      document.getElementById("law-next-btn").disabled = catState.page >= totalPages;
    }}

    function onLawLinkClick(e) {{
      const link = e.target.closest("a[data-open-id]");
      if (!link || !e.currentTarget.contains(link)) return;
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      const id = Number(link.dataset.openId);
      const fromCatalog = e.currentTarget.id === "law-tbody";
      openLawModal(id, {{
        fromCatalog,
        fallbackTitle: link.textContent.trim(),
        fallbackUrl: link.getAttribute("href") || "",
      }});
    }}
    document.getElementById("tbody").addEventListener("click", onLawLinkClick);
    document.getElementById("law-tbody").addEventListener("click", onLawLinkClick);

    let modalReqSeq = 0;
    async function openLawModal(id, opts = {{}}) {{
      const seq = ++modalReqSeq;
      const fromCatalog = !!opts.fromCatalog;
      const fallbackTitle = opts.fallbackTitle || "";
      const fallbackUrl = opts.fallbackUrl && opts.fallbackUrl !== "#" ? opts.fallbackUrl : "";
      const modal = document.getElementById("law-modal");
      const titleEl = document.getElementById("modal-title");
      const subEl = document.getElementById("modal-sub");
      const achadosLink = document.getElementById("modal-achados");
      const saplLink = document.getElementById("modal-sapl");
      const pdfLink = document.getElementById("modal-pdf");
      const body = document.getElementById("modal-body");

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
        body.textContent = "Carregando...";
        if (!modal.open) modal.showModal();
        try {{
          await loadCatalog();
        }} catch (err) {{
          if (seq !== modalReqSeq) return;
          subEl.textContent = "Não foi possível carregar os metadados do catálogo.";
          body.textContent = fallbackUrl
            ? "Não foi possível carregar laws.json. Use o link SAPL acima para abrir o documento oficial."
            : "Não foi possível carregar laws.json.";
          return;
        }}
        if (seq !== modalReqSeq) return;
      }}

      const law = (catState.laws || []).find(l => l.id === id);
      if (!law) {{
        titleEl.textContent = fallbackTitle || `Norma #${{id}}`;
        subEl.textContent = "Norma não encontrada no catálogo.";
        resetLinks(fallbackUrl);
        body.textContent = fallbackUrl
          ? "Esta norma não foi encontrada em laws.json. Use o link SAPL acima para abrir o documento oficial."
          : "Esta norma não foi encontrada em laws.json.";
        if (!modal.open) modal.showModal();
        return;
      }}

      const label = `${{law.t}} ${{law.n}}/${{law.y}}`;
      titleEl.textContent = label + (law.d ? ` · ${{law.d}}` : "");
      subEl.textContent = law.e || "";
      resetLinks(law.u || fallbackUrl);
      if (law.p) {{
        pdfLink.href = law.p;
        pdfLink.style.display = "";
      }}
      if (law.f > 0) {{
        achadosLink.href = auditLawHref(law.id);
        achadosLink.textContent = `Ver achados (${{fmt(law.f)}})`;
        achadosLink.style.display = "";
      }}
      if (!modal.open) modal.showModal();
      if (!law.x) {{
        body.textContent = "Texto não extraído para esta norma. Consulte no SAPL ou no PDF oficial.";
        return;
      }}
      body.textContent = "Carregando texto integral...";
      let yearMap = txtCache.get(law.y);
      if (!yearMap) {{
        yearMap = fetch(`txt/${{law.y}}.json`).then(r => r.ok ? r.json() : {{}}).catch(() => ({{}}));
        txtCache.set(law.y, yearMap);
      }}
      const resolved = await yearMap;
      if (seq !== modalReqSeq) return;
      const text = resolved[String(law.id)] || "Texto não disponível.";
      let html = esc(text);
      if (fromCatalog && catState.ftTokens.length) {{
        const pat = catState.ftTokens.map(t => t.replace(/[.*+?^${{}}()|[\\]\\\\]/g, "\\\\$&")).join("|");
        if (pat) html = html.replace(new RegExp(`(${{pat}})`, "gi"), "<mark>$1</mark>");
      }}
      body.innerHTML = html;
    }}

    function setView(view) {{
      const modal = document.getElementById("law-modal");
      if (modal && modal.open) modal.close();
      activeView = view;
      const isHome = view === "home";
      const isAudit = view === "audit";
      const isCatalog = view === "catalog";
      document.getElementById("topbar-title").textContent = isHome
        ? "Início"
        : isAudit
          ? "Auditoria Legislativa"
          : "Catálogo Legislativo";
      document.getElementById("view-home").style.display = isHome ? "" : "none";
      document.getElementById("view-audit").style.display = isAudit ? "" : "none";
      document.getElementById("view-catalog").style.display = isCatalog ? "" : "none";
      document.getElementById("audit-nav-cats").style.display = isAudit ? "" : "none";
      document.getElementById("audit-nav-tipos").style.display = isAudit ? "" : "none";
      document.getElementById("search-box").style.display = isHome ? "none" : "";
      if (!isHome) {{
        searchInput.value = isAudit ? state.q : catState.q;
        searchInput.placeholder = isAudit
          ? "Filtrar norma, detalhe, trecho, teorema..."
          : "Buscar número, ementa ou texto integral das leis...";
      }} else if (document.activeElement === searchInput) {{
        searchInput.blur();
      }}
      document.getElementById("tab-home").classList.toggle("active", isHome);
      document.getElementById("tab-audit").classList.toggle("active", isAudit);
      document.getElementById("tab-catalog").classList.toggle("active", isCatalog);
      if (!isAudit) hideYearTooltip();
      if (isAudit) {{
        renderYearChart();
      }} else if (isCatalog) {{
        if (catState.laws) {{
          renderCatalog();
        }} else {{
          document.getElementById("law-tbody").innerHTML = `<tr><td colspan="5" class="empty">Carregando catálogo de leis...</td></tr>`;
          loadCatalog().catch(() => {{
            if (activeView === "catalog") {{
              document.getElementById("law-tbody").innerHTML = `<tr><td colspan="5" class="empty">Não foi possível carregar laws.json.</td></tr>`;
            }}
          }});
        }}
      }}
    }}

    function applyHashRoute(hash = location.hash) {{
      const route = parseHashRoute(hash);
      if (route.view === "home") {{
        setView("home");
        return;
      }}
      if (route.view === "catalog") {{
        if (DATA.catalog_count > 0) {{
          setView("catalog");
          return;
        }}
        history.replaceState(null, "", "#auditoria");
        if (state.lei !== 0) {{
          state.lei = 0;
          state.page = 1;
        }}
        setView("audit");
        render();
        return;
      }}
      if (route.lawId > 0) {{
        state.q = "";
        state.cat = "";
        state.tipo = "";
        state.ano = 0;
        state.lei = route.lawId;
        state.page = 1;
        searchInput.value = "";
        setView("audit");
        render();
        const panel = document.getElementById("audit-findings-panel");
        if (panel && typeof panel.scrollIntoView === "function") {{
          panel.scrollIntoView({{ behavior: "smooth", block: "start" }});
        }}
        return;
      }}
      if (route.hasQuery) {{
        history.replaceState(null, "", "#auditoria");
      }}
      if (state.lei !== 0) {{
        state.lei = 0;
        state.page = 1;
      }}
      setView("audit");
      render();
    }}

    function navigateHash(targetHash) {{
      if (location.hash === targetHash) {{
        applyHashRoute(targetHash);
      }} else {{
        location.hash = targetHash;
      }}
    }}

    document.getElementById("tab-audit-count").textContent = fmt(DATA.rows.length);
    if (DATA.catalog_count > 0) {{
      document.getElementById("tab-catalog").style.display = "";
      document.getElementById("tab-catalog-count").textContent = fmt(DATA.catalog_count);
      document.getElementById("home-cta-catalog").style.display = "";
    }}
    document.getElementById("tab-home").addEventListener("click", () => navigateHash("#inicio"));
    document.getElementById("tab-catalog").addEventListener("click", () => navigateHash("#catalogo"));
    document.getElementById("tab-audit").addEventListener("click", () => navigateHash("#auditoria"));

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
      modalReqSeq++;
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
    document.addEventListener("keydown", e => {{
      if (e.key === "Escape") {{
        hideYearTooltip();
        return;
      }}
      if (activeView === "home") return;
      if (e.key === "/" && document.activeElement !== searchInput) {{
        e.preventDefault();
        searchInput.focus();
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
