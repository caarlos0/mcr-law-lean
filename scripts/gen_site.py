"""Generate a self-contained static data dashboard (docs/index.html) from resultados/."""

from __future__ import annotations

import json
import re
from pathlib import Path

CATEGORY_META = {
    "hierarquia_normativa": (
        "Hierarquia normativa",
        "high",
        "Lei de hierarquia menor tenta alterar ou revogar norma superior (como Lei Ordinária alterando Lei Complementar).",
    ),
    "credito_adicional_soma_incorreta": (
        "Soma orçamentária",
        "high",
        "Total declarado de crédito adicional não bate com a soma das dotações listadas na lei.",
    ),
    "remissao_artigo_inexistente": (
        "Artigo inexistente",
        "high",
        "Artigo cita um número de artigo que não existe na própria lei.",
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
        "Lei cita outra norma sancionada em data posterior à sua própria publicação.",
    ),
    "remissao_norma_revogada": (
        "Norma revogada",
        "med",
        "Lei em vigor cita outra lei que já perdeu validade, gerando dúvida sobre qual regra vale.",
    ),
    "prazo_vencido_na_publicacao": (
        "Prazo vencido",
        "med",
        "Lei entra em vigor fixando um prazo que já tinha expirado antes da publicação.",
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
    "palavra_repetida": (
        "Palavra repetida",
        "low",
        "Repete a mesma palavra em sequência por erro de digitação no texto oficial.",
    ),
}

RE_NORMA_LABEL = re.compile(r"^([A-Z]+)\s+.+?/(\d{4})$")


def _compact_rows(achados: list[dict]) -> list[dict]:
    rows: list[dict] = []
    for item in achados:
        norma_origem = item.get("norma_origem", "")
        m = RE_NORMA_LABEL.match(norma_origem)
        tipo = m.group(1) if m else "OUTRO"
        ano = int(m.group(2)) if m else 0
        rows.append(
            {
                "id": item.get("id", ""),
                "categoria": item.get("categoria", ""),
                "grau": item.get("grau", ""),
                "tipo": tipo,
                "ano": ano,
                "norma_origem": norma_origem,
                "url_origem": item.get("url_origem", ""),
                "norma_alvo": item.get("norma_alvo", ""),
                "url_alvo": item.get("url_alvo", ""),
                "detalhe": item.get("detalhe", ""),
                "trecho": (item.get("trecho") or "")[:320],
                "teorema": item.get("teorema", ""),
            }
        )
    return rows


def generate_site(resultados_dir: Path, out_path: Path) -> int:
    """Write a self-contained HTML dashboard to out_path. Returns row count."""
    achados = json.loads((resultados_dir / "achados.json").read_text(encoding="utf-8"))
    resumo = json.loads((resultados_dir / "resumo.json").read_text(encoding="utf-8"))
    rows = _compact_rows(achados)

    payload_json = json.dumps(
        {"resumo": resumo, "rows": rows, "categories": CATEGORY_META},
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
    .sidebar-foot code {{
      font-family: var(--mono);
      font-size: 10.5px;
      color: var(--text-secondary);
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
    .stats {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }}
    .stat {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px 14px;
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
    .grid-2 {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.35fr); gap: 10px; }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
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
      grid-template-columns: 150px minmax(0, 1fr) 52px 44px;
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
      color: var(--text);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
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
    .year-svg {{ width: 100%; height: 176px; display: block; }}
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
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{
      padding: 8px 12px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      vertical-align: top;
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
    .snippet {{ margin-top: 3px; font-size: 11.5px; color: var(--text-muted); max-width: 520px; }}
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
    @media (max-width: 960px) {{
      .shell {{ grid-template-columns: 1fr; }}
      aside {{ position: static; height: auto; border-right: none; border-bottom: 1px solid var(--border); }}
      .stats {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .grid-2 {{ grid-template-columns: 1fr; }}
      .topbar-sub, .topbar-sep, .kernel-pill {{ display: none; }}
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
        <div class="nav-title">Categorias</div>
        <div id="nav-cats"></div>
      </div>

      <div class="nav-group">
        <div class="nav-title">Tipo de norma</div>
        <div id="nav-tipos"></div>
      </div>

      <div class="sidebar-foot">
        Fonte: SAPL Câmara Municipal<br />
        Padrão: LC 95/1998 &amp; LexML URN<br />
        Prova: <code>decide +kernel</code>
      </div>
    </aside>

    <div class="main">
      <header class="topbar">
        <span class="topbar-title">Auditoria Legislativa</span>
        <span class="topbar-sep">/</span>
        <span class="topbar-sub">Marechal Cândido Rondon, PR</span>
        <div class="search-box">
          <input id="q" type="search" placeholder="Filtrar norma, detalhe, trecho, teorema..." />
          <span class="kbd">/</span>
        </div>
        <span class="kernel-pill"><span class="kernel-dot"></span>Lean 4.36 · 0 sorry</span>
      </header>

      <main class="content">
        <section class="stats" id="stats"></section>

        <section class="grid-2">
          <div class="panel">
            <div class="panel-head">
              <span class="panel-title">Distribuição por categoria</span>
              <span class="panel-meta" id="cat-meta"></span>
            </div>
            <div class="panel-body" id="cat-chart"></div>
          </div>

          <div class="panel">
            <div class="panel-head">
              <span class="panel-title">Achados por ano da norma</span>
              <span class="panel-meta" id="year-meta"></span>
            </div>
            <div class="panel-body">
              <svg class="year-svg" id="year-chart" role="img" aria-label="Achados por ano"></svg>
            </div>
          </div>
        </section>

        <section class="grid-2">
          <div class="panel">
            <div class="panel-head">
              <span class="panel-title">Extração de texto</span>
              <span class="panel-meta" id="extraction-meta"></span>
            </div>
            <div class="panel-body" id="extraction-chart"></div>
          </div>

          <div class="panel">
            <div class="panel-head">
              <span class="panel-title">Leis publicadas por ano</span>
              <span class="panel-meta" id="laws-year-meta"></span>
            </div>
            <div class="panel-body">
              <svg class="year-svg" id="laws-year-chart" role="img" aria-label="Leis publicadas por ano"></svg>
            </div>
          </div>
        </section>

        <section class="panel">
          <div class="panel-head">
            <span class="panel-title">Achados verificados</span>
            <span class="panel-meta" id="match-count"></span>
          </div>
          <div class="toolbar" id="active-filters" style="display:none"></div>
          <div class="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Categoria</th>
                  <th>Origem</th>
                  <th class="r">Ano</th>
                  <th>Alvo</th>
                  <th>Detalhe</th>
                  <th class="r">Teorema</th>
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

        <footer class="panel">
          <div class="panel-head">
            <span class="panel-title">O que significa cada categoria</span>
            <span class="panel-meta">LC 95/1998 · LC 107/2001</span>
          </div>
          <div class="panel-body glossary" id="glossary"></div>
        </footer>
      </main>
    </div>
  </div>

  <script id="law-data" type="application/json">{payload_json}</script>
  <script>
    const DATA = JSON.parse(document.getElementById("law-data").textContent);
    const {{ resumo, rows, categories }} = DATA;
    const PAGE_SIZE = 100;
    const state = {{ q: "", cat: "", tipo: "", ano: 0, page: 1 }};

    function esc(s) {{
      return String(s ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }}

    function catLabel(c) {{ return (categories[c] && categories[c][0]) || c; }}
    function catSev(c) {{ return (categories[c] && categories[c][1]) || "low"; }}
    function catDesc(c) {{ return (categories[c] && categories[c][2]) || ""; }}

    function renderStats() {{
      const total = resumo.normas_no_catalogo || 0;
      const comTexto = resumo.normas_com_texto || 0;
      const pct = total ? (comTexto / total) * 100 : 0;
      const pctClass = pct >= 85 ? "pos" : "neu";
      const rev = resumo.normas_revogadas_detectadas || 0;
      const ach = resumo.total_achados || rows.length;
      const ocr = (resumo.extracao && resumo.extracao.ocr) || 0;
      const highCount = rows.filter(r => catSev(r.categoria) === "high").length;

      const tiles = [
        ["Normas no catálogo", total.toLocaleString("pt-BR"), "SAPL", "neu", "LO, LC, LOM e Emendas"],
        ["Textos extraídos", comTexto.toLocaleString("pt-BR"), `${{pct.toFixed(1)}}%`, pctClass, ocr ? `${{ocr.toLocaleString("pt-BR")}} via OCR` : "Extração nativa + cache"],
        ["Normas revogadas", rev.toLocaleString("pt-BR"), `${{comTexto ? ((rev / comTexto) * 100).toFixed(1) : "0.0"}}%`, "neu", "Revogação expressa"],
        ["Teoremas verificados", ach.toLocaleString("pt-BR"), highCount ? `${{highCount}} críticos` : "0 críticos", highCount ? "neg" : "pos", "Kernel Lean 4 (decide +kernel)"],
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

    function renderBarChart(svgId, metaId, counts, opts = {{}}) {{
      const years = Object.keys(counts).map(Number).filter(y => y > 0).sort((a, b) => a - b);
      const svg = document.getElementById(svgId);
      if (!years.length) {{
        svg.innerHTML = "";
        return;
      }}
      const unit = opts.unit || "achados";
      const clickable = !!opts.clickable;
      const fill = opts.fill || "var(--accent)";
      document.getElementById(metaId).textContent = `${{years[0]}}–${{years[years.length - 1]}}`;

      const W = Math.max(480, Math.round(svg.getBoundingClientRect().width || svg.parentElement.clientWidth || 560));
      const H = 176, padL = 36, padR = 8, padT = 10, padB = 24;
      const innerW = W - padL - padR;
      const innerH = H - padT - padB;
      const max = Math.max(...years.map(y => counts[y]), 1);
      const step = innerW / years.length;
      const barW = Math.max(3, Math.min(28, step - 3));
      const labelEvery = Math.max(1, Math.ceil(years.length / Math.max(8, Math.floor(innerW / 70))));

      let parts = [];
      for (let g = 0; g <= 2; g++) {{
        const y = padT + (innerH * g) / 2;
        const val = Math.round(max * (1 - g / 2));
        parts.push(`<line x1="${{padL}}" y1="${{y.toFixed(1)}}" x2="${{W - padR}}" y2="${{y.toFixed(1)}}" stroke="currentColor" stroke-opacity="0.1" />`);
        parts.push(`<text x="${{padL - 6}}" y="${{(y + 3).toFixed(1)}}" text-anchor="end" font-family="ui-monospace,monospace" font-size="10" fill="currentColor" fill-opacity="0.5">${{val}}</text>`);
      }}
      years.forEach((y, i) => {{
        const n = counts[y];
        const h = (n / max) * innerH;
        const x = padL + i * step + (step - barW) / 2;
        const top = padT + innerH - h;
        const active = clickable && state.ano === y;
        const opacity = clickable && state.ano && !active ? "0.28" : "0.9";
        const cursor = clickable ? "cursor:pointer" : "cursor:default";
        parts.push(`<rect x="${{x.toFixed(1)}}" y="${{top.toFixed(1)}}" width="${{barW.toFixed(1)}}" height="${{Math.max(1, h).toFixed(1)}}" rx="1.5" fill="${{fill}}" fill-opacity="${{opacity}}" data-ano="${{y}}" style="${{cursor}}"><title>${{y}}: ${{n.toLocaleString("pt-BR")}} ${{unit}}</title></rect>`);
        if (i % labelEvery === 0 || i === years.length - 1) {{
          parts.push(`<text x="${{(x + barW / 2).toFixed(1)}}" y="${{H - 6}}" text-anchor="middle" font-family="ui-monospace,monospace" font-size="10" fill="currentColor" fill-opacity="0.55">${{y}}</text>`);
        }}
      }});

      svg.setAttribute("viewBox", `0 0 ${{W}} ${{H}}`);
      svg.innerHTML = parts.join("");
      if (clickable) {{
        svg.querySelectorAll("rect[data-ano]").forEach(rect => {{
          rect.addEventListener("click", () => {{
            const y = Number(rect.dataset.ano);
            state.ano = state.ano === y ? 0 : y;
            state.page = 1;
            render();
          }});
        }});
      }}
    }}

    function renderYearChart() {{
      const counts = {{}};
      for (const r of rows) {{
        if (r.ano > 0) counts[r.ano] = (counts[r.ano] || 0) + 1;
      }}
      renderBarChart("year-chart", "year-meta", counts, {{ clickable: true, unit: "achados" }});
    }}

    function renderLawsByYearChart() {{
      const counts = resumo.normas_por_ano || {{}};
      renderBarChart("laws-year-chart", "laws-year-meta", counts, {{
        clickable: false,
        unit: "leis",
        fill: "var(--pos)",
      }});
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
        if (q) {{
          const hay = `${{r.id}} ${{r.norma_origem}} ${{r.norma_alvo}} ${{r.detalhe}} ${{r.trecho}} ${{r.teorema}}`.toLowerCase();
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
          else state[k] = "";
          if (k === "q") document.getElementById("q").value = "";
          state.page = 1;
          render();
        }});
      }});
      document.getElementById("clear-all").addEventListener("click", () => {{
        state.q = ""; state.cat = ""; state.tipo = ""; state.ano = 0; state.page = 1;
        document.getElementById("q").value = "";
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

      document.getElementById("tbody").innerHTML = slice.map(r => `
        <tr>
          <td class="num" style="white-space:nowrap;color:var(--text-muted)">${{esc(r.id)}}</td>
          <td>
            <span class="tag" title="${{esc(catDesc(r.categoria))}}">
              <span class="sev-dot sev-${{catSev(r.categoria)}}"></span>
              ${{esc(catLabel(r.categoria))}}
            </span>
          </td>
          <td style="white-space:nowrap">
            <a href="${{esc(r.url_origem)}}" target="_blank" rel="noopener">${{esc(r.norma_origem)}}</a>
          </td>
          <td class="r num" style="color:var(--text-muted)">${{r.ano || "—"}}</td>
          <td style="white-space:nowrap">
            ${{r.norma_alvo && r.norma_alvo !== r.norma_origem
              ? `<a href="${{esc(r.url_alvo)}}" target="_blank" rel="noopener">${{esc(r.norma_alvo)}}</a>`
              : `<span style="color:var(--text-muted)">—</span>`}}
          </td>
          <td>
            <div>${{esc(r.detalhe)}}</div>
            ${{r.trecho ? `<div class="snippet">${{esc(r.trecho)}}</div>` : ""}}
          </td>
          <td class="r"><span class="thm">${{esc(r.teorema)}}</span></td>
        </tr>
      `).join("");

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
    renderLawsByYearChart();
    renderExtractionChart();
    renderGlossary();
    render();
    window.addEventListener("resize", () => {{
      renderYearChart();
      renderLawsByYearChart();
    }});

    const searchInput = document.getElementById("q");
    searchInput.addEventListener("input", e => {{
      state.q = e.target.value;
      state.page = 1;
      renderFilterBar();
      renderTable();
    }});
    document.addEventListener("keydown", e => {{
      if (e.key === "/" && document.activeElement !== searchInput) {{
        e.preventDefault();
        searchInput.focus();
      }}
    }});
    document.getElementById("prev-btn").addEventListener("click", () => {{
      if (state.page > 1) {{ state.page--; renderTable(); }}
    }});
    document.getElementById("next-btn").addEventListener("click", () => {{
      state.page++; renderTable();
    }});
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
