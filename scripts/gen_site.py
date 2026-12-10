"""Generate a self-contained static dashboard (docs/index.html) from resultados/."""

from __future__ import annotations

import json
import re
from pathlib import Path

CATEGORY_META = {
    "remissao_artigo_inexistente": ("Remissão a artigo inexistente", "#dc2626"),
    "remissao_artigo_revogado": ("Remissão a artigo revogado", "#ea580c"),
    "remissao_norma_revogada": ("Remissão a norma revogada", "#d97706"),
    "data_impossivel": ("Data impossível", "#9333ea"),
    "prazo_vencido_na_publicacao": ("Prazo vencido na publicação", "#be185d"),
    "numeracao_duplicada": ("Numeração duplicada", "#2563eb"),
    "palavra_repetida": ("Palavra repetida", "#0d9488"),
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
                "trecho": (item.get("trecho") or "")[:360],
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
  <title>BrLaw — Marechal Cândido Rondon (PR)</title>
  <style>
    :root {{
      --bg: #f8fafc;
      --surface: #ffffff;
      --surface-2: #f1f5f9;
      --border: #e2e8f0;
      --text: #0f172a;
      --muted: #475569;
      --accent: #2563eb;
      --code-bg: #f1f5f9;
      --shadow: 0 1px 2px rgba(15, 23, 42, 0.05);
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --bg: #0b1120;
        --surface: #111827;
        --surface-2: #1e293b;
        --border: #1f2937;
        --text: #f1f5f9;
        --muted: #94a3b8;
        --accent: #60a5fa;
        --code-bg: #1e293b;
        --shadow: 0 1px 2px rgba(0, 0, 0, 0.35);
      }}
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }}
    .wrap {{
      max-width: 1240px;
      margin: 0 auto;
      padding: 24px 20px 56px;
    }}
    header {{
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 20px;
    }}
    h1 {{
      margin: 0;
      font-size: 1.55rem;
      letter-spacing: -0.02em;
    }}
    .sub {{
      margin: 4px 0 0;
      color: var(--muted);
      font-size: 0.92rem;
    }}
    .badge {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 0.8rem;
      font-weight: 600;
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--muted);
    }}
    .dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #16a34a;
      display: inline-block;
    }}
    .kpis {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 12px;
      margin-bottom: 18px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px;
      box-shadow: var(--shadow);
    }}
    .kpi-label {{
      font-size: 0.8rem;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    .kpi-value {{
      font-size: 1.85rem;
      font-weight: 700;
      margin-top: 4px;
      font-variant-numeric: tabular-nums;
    }}
    .kpi-note {{
      font-size: 0.82rem;
      color: var(--muted);
      margin-top: 2px;
      font-variant-numeric: tabular-nums;
    }}
    .charts {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
      gap: 12px;
      margin-bottom: 18px;
    }}
    .card h2 {{
      margin: 0 0 12px;
      font-size: 0.98rem;
      font-weight: 600;
    }}
    .bar-row {{
      display: grid;
      grid-template-columns: 200px 1fr 48px;
      align-items: center;
      gap: 10px;
      margin-bottom: 8px;
      font-size: 0.85rem;
      cursor: pointer;
      padding: 4px 6px;
      border-radius: 6px;
    }}
    .bar-row:hover {{
      background: var(--surface-2);
    }}
    .bar-row.active {{
      outline: 2px solid var(--accent);
      background: var(--surface-2);
    }}
    .bar-track {{
      height: 10px;
      background: var(--surface-2);
      border-radius: 999px;
      overflow: hidden;
    }}
    .bar-fill {{
      height: 100%;
      border-radius: 999px;
    }}
    .num {{
      text-align: right;
      font-variant-numeric: tabular-nums;
      font-weight: 600;
    }}
    .year-svg {{
      width: 100%;
      height: 190px;
      display: block;
    }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      margin-bottom: 12px;
    }}
    .controls input, .controls select, .controls button {{
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 10px;
      font-size: 0.88rem;
    }}
    .controls input {{
      flex: 1 1 240px;
    }}
    .controls button {{
      cursor: pointer;
      font-weight: 500;
    }}
    .controls button:hover {{
      background: var(--surface-2);
    }}
    .count {{
      margin-left: auto;
      font-size: 0.85rem;
      color: var(--muted);
      font-variant-numeric: tabular-nums;
    }}
    .table-wrap {{
      overflow-x: auto;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      box-shadow: var(--shadow);
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.86rem;
    }}
    th, td {{
      padding: 10px 12px;
      text-align: left;
      border-bottom: 1px solid var(--border);
      vertical-align: top;
    }}
    th {{
      font-size: 0.76rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
      background: var(--surface-2);
      position: sticky;
      top: 0;
    }}
    tr:last-child td {{ border-bottom: none; }}
    .pill {{
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 0.75rem;
      font-weight: 600;
      color: #fff;
      white-space: nowrap;
    }}
    a {{
      color: var(--accent);
      text-decoration: none;
    }}
    a:hover {{ text-decoration: underline; }}
    code {{
      background: var(--code-bg);
      padding: 2px 5px;
      border-radius: 4px;
      font-size: 0.8rem;
    }}
    .snippet {{
      margin-top: 4px;
      color: var(--muted);
      font-size: 0.8rem;
      max-width: 480px;
    }}
    .pager {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-top: 12px;
      font-size: 0.86rem;
      color: var(--muted);
    }}
    .pager button {{
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 6px 12px;
      cursor: pointer;
    }}
    .pager button:disabled {{
      opacity: 0.45;
      cursor: default;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div>
        <h1>BrLaw — Marechal Cândido Rondon (PR)</h1>
        <p class="sub">Verificação formal da legislação municipal via SAPL + Lean 4 (LC 95/1998 &amp; LexML URN)</p>
      </div>
      <span class="badge"><span class="dot"></span>Lean 4.36 · decide +kernel · 0 sorry</span>
    </header>

    <section class="kpis" id="kpis"></section>

    <section class="charts">
      <div class="card">
        <h2>Achados por categoria (clique para filtrar)</h2>
        <div id="cat-chart"></div>
      </div>
      <div class="card">
        <h2>Achados por ano da norma de origem</h2>
        <svg class="year-svg" id="year-chart" role="img" aria-label="Achados por ano"></svg>
      </div>
    </section>

    <section class="controls">
      <input id="q" type="search" placeholder="Buscar por norma, artigo, trecho ou teorema..." />
      <select id="cat-filter"></select>
      <select id="tipo-filter">
        <option value="">Todos os tipos</option>
        <option value="LO">Lei Ordinária (LO)</option>
        <option value="LC">Lei Complementar (LC)</option>
        <option value="LOM">Lei Orgânica (LOM)</option>
        <option value="ELO">Emenda à LOM (ELO)</option>
      </select>
      <button id="reset-btn" type="button">Limpar filtros</button>
      <span class="count" id="match-count"></span>
    </section>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID / Categoria</th>
            <th>Norma de origem</th>
            <th>Alvo</th>
            <th>Detalhe e trecho</th>
            <th>Teorema Lean</th>
          </tr>
        </thead>
        <tbody id="tbody"></tbody>
      </table>
    </div>

    <div class="pager">
      <button id="prev-btn" type="button">Anterior</button>
      <span id="page-info"></span>
      <button id="next-btn" type="button">Próxima</button>
    </div>
  </div>

  <script id="brlaw-data" type="application/json">{payload_json}</script>
  <script>
    const DATA = JSON.parse(document.getElementById("brlaw-data").textContent);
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
    function catColor(c) {{ return (categories[c] && categories[c][1]) || "#64748b"; }}

    function renderKpis() {{
      const total = resumo.normas_no_catalogo || 0;
      const comTexto = resumo.normas_com_texto || 0;
      const pct = total ? ((comTexto / total) * 100).toFixed(1) : "0.0";
      const ocr = (resumo.extracao && resumo.extracao.ocr) || 0;
      const cards = [
        ["Normas no catálogo", total.toLocaleString("pt-BR"), "SAPL Câmara Municipal"],
        ["Textos extraídos", comTexto.toLocaleString("pt-BR"), `${{pct}}% do catálogo${{ocr ? ` (${{ocr}} OCR)` : ""}}`],
        ["Normas revogadas", (resumo.normas_revogadas_detectadas || 0).toLocaleString("pt-BR"), "Detectadas por cláusula/cabeçalho"],
        ["Teoremas Lean 4", (resumo.total_achados || rows.length).toLocaleString("pt-BR"), "Provados com decide +kernel"],
      ];
      document.getElementById("kpis").innerHTML = cards.map(([l, v, n]) => `
        <div class="card">
          <div class="kpi-label">${{esc(l)}}</div>
          <div class="kpi-value">${{esc(v)}}</div>
          <div class="kpi-note">${{esc(n)}}</div>
        </div>
      `).join("");
    }}

    function renderCatChart() {{
      const counts = {{}};
      for (const r of rows) counts[r.categoria] = (counts[r.categoria] || 0) + 1;
      const entries = Object.entries(counts).sort((a, b) => b[1] - a[1]);
      const max = entries.length ? entries[0][1] : 1;
      const el = document.getElementById("cat-chart");
      el.innerHTML = entries.map(([cat, n]) => `
        <div class="bar-row ${{state.cat === cat ? "active" : ""}}" data-cat="${{esc(cat)}}">
          <span>${{esc(catLabel(cat))}}</span>
          <div class="bar-track"><div class="bar-fill" style="width:${{(n / max) * 100}}%;background:${{catColor(cat)}}"></div></div>
          <span class="num">${{n}}</span>
        </div>
      `).join("");
      for (const row of el.querySelectorAll(".bar-row")) {{
        row.addEventListener("click", () => {{
          const c = row.dataset.cat;
          state.cat = state.cat === c ? "" : c;
          state.page = 1;
          document.getElementById("cat-filter").value = state.cat;
          render();
        }});
      }}
    }}

    function renderYearChart() {{
      const counts = {{}};
      for (const r of rows) {{
        if (r.ano > 0) counts[r.ano] = (counts[r.ano] || 0) + 1;
      }}
      const years = Object.keys(counts).map(Number).sort((a, b) => a - b);
      const svg = document.getElementById("year-chart");
      if (!years.length) {{
        svg.innerHTML = "";
        return;
      }}
      const W = 540, H = 190, padL = 28, padR = 10, padT = 12, padB = 28;
      const innerW = W - padL - padR;
      const innerH = H - padT - padB;
      const max = Math.max(...years.map(y => counts[y]), 1);
      const barW = Math.max(3, innerW / years.length - 2);
      const step = innerW / years.length;
      const labelEvery = Math.max(1, Math.ceil(years.length / 8));

      let out = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
      out += `<line x1="${{padL}}" y1="${{padT + innerH}}" x2="${{W - padR}}" y2="${{padT + innerH}}" stroke="currentColor" stroke-opacity="0.2" />`;
      years.forEach((y, i) => {{
        const n = counts[y];
        const h = (n / max) * innerH;
        const x = padL + i * step + 1;
        const top = padT + innerH - h;
        const fill = state.ano === y ? "#dc2626" : "#2563eb";
        out += `<rect x="${{x.toFixed(1)}}" y="${{top.toFixed(1)}}" width="${{barW.toFixed(1)}}" height="${{h.toFixed(1)}}" rx="2" fill="${{fill}}" data-ano="${{y}}" style="cursor:pointer"><title>${{y}}: ${{n}} achados</title></rect>`;
        if (i % labelEvery === 0 || i === years.length - 1) {{
          out += `<text x="${{(x + barW / 2).toFixed(1)}}" y="${{H - 8}}" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity="0.65">${{y}}</text>`;
        }}
      }});
      out += `<text x="4" y="${{padT + 8}}" font-size="10" fill="currentColor" fill-opacity="0.65">${{max}}</text>`;
      out += `</svg>`;
      svg.outerHTML = out.replace("<svg ", '<svg class="year-svg" id="year-chart" role="img" aria-label="Achados por ano" ');
      document.getElementById("year-chart").querySelectorAll("rect[data-ano]").forEach(rect => {{
        rect.addEventListener("click", () => {{
          const y = Number(rect.dataset.ano);
          state.ano = state.ano === y ? 0 : y;
          state.page = 1;
          render();
        }});
      }});
    }}

    function populateSelect() {{
      const sel = document.getElementById("cat-filter");
      const cats = Array.from(new Set(rows.map(r => r.categoria))).sort();
      sel.innerHTML = `<option value="">Todas as categorias</option>` +
        cats.map(c => `<option value="${{esc(c)}}">${{esc(catLabel(c))}}</option>`).join("");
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

    function renderTable() {{
      const list = filteredRows();
      const totalPages = Math.max(1, Math.ceil(list.length / PAGE_SIZE));
      if (state.page > totalPages) state.page = totalPages;
      const start = (state.page - 1) * PAGE_SIZE;
      const slice = list.slice(start, start + PAGE_SIZE);

      document.getElementById("match-count").textContent =
        `${{list.length.toLocaleString("pt-BR")}} de ${{rows.length.toLocaleString("pt-BR")}} achados` +
        (state.ano ? ` (ano ${{state.ano}})` : "");

      document.getElementById("tbody").innerHTML = slice.map(r => `
        <tr>
          <td>
            <div><strong>${{esc(r.id)}}</strong></div>
            <span class="pill" style="background:${{catColor(r.categoria)}}">${{esc(catLabel(r.categoria))}}</span>
          </td>
          <td><a href="${{esc(r.url_origem)}}" target="_blank" rel="noopener">${{esc(r.norma_origem)}}</a></td>
          <td>${{r.norma_alvo && r.norma_alvo !== r.norma_origem
            ? `<a href="${{esc(r.url_alvo)}}" target="_blank" rel="noopener">${{esc(r.norma_alvo)}}</a>`
            : `<span style="color:var(--muted)">—</span>`}}</td>
          <td>
            <div>${{esc(r.detalhe)}}</div>
            ${{r.trecho ? `<div class="snippet">${{esc(r.trecho)}}</div>` : ""}}
          </td>
          <td><code>${{esc(r.teorema)}}</code></td>
        </tr>
      `).join("");

      document.getElementById("page-info").textContent = `Página ${{state.page}} de ${{totalPages}}`;
      document.getElementById("prev-btn").disabled = state.page <= 1;
      document.getElementById("next-btn").disabled = state.page >= totalPages;
    }}

    function render() {{
      renderCatChart();
      renderYearChart();
      renderTable();
    }}

    renderKpis();
    populateSelect();
    render();

    document.getElementById("q").addEventListener("input", e => {{
      state.q = e.target.value;
      state.page = 1;
      renderTable();
    }});
    document.getElementById("cat-filter").addEventListener("change", e => {{
      state.cat = e.target.value;
      state.page = 1;
      render();
    }});
    document.getElementById("tipo-filter").addEventListener("change", e => {{
      state.tipo = e.target.value;
      state.page = 1;
      renderTable();
    }});
    document.getElementById("reset-btn").addEventListener("click", () => {{
      state.q = ""; state.cat = ""; state.tipo = ""; state.ano = 0; state.page = 1;
      document.getElementById("q").value = "";
      document.getElementById("cat-filter").value = "";
      document.getElementById("tipo-filter").value = "";
      render();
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
