function isPlainObject(v) {
  return Boolean(v) && typeof v === "object" && !Array.isArray(v);
}

function readSiteData() {
  const data = globalThis.MCR_SITE_DATA;
  if (
    !isPlainObject(data) ||
    !isPlainObject(data.resumo) ||
    !Array.isArray(data.rows) ||
    !isPlainObject(data.categories)
  ) {
    return null;
  }
  return data;
}

function showStartupError(message) {
  const banner = document.getElementById("startup-error");
  if (banner) {
    banner.textContent = message;
    banner.hidden = false;
    if (banner.style) banner.style.display = "";
    return;
  }
  const fallback = document.getElementById("view-home") || document.body;
  if (fallback) {
    fallback.textContent = message;
    fallback.hidden = false;
    if (fallback.style) fallback.style.display = "";
  }
}

const DATA = readSiteData();
if (!DATA) {
  const msg =
    "Não foi possível carregar os dados do painel (assets/data.js). Recarregue a página ou tente novamente mais tarde.";
  showStartupError(msg);
  throw new Error(msg);
}

function readSiteAssets() {
  const empty = { laws: "", search: {}, txt: {} };
  const el = document.getElementById("site-assets");
  if (!el || typeof el.textContent !== "string" || !el.textContent.trim()) {
    return empty;
  }
  try {
    const parsed = JSON.parse(el.textContent);
    if (!isPlainObject(parsed)) {
      return empty;
    }
    return {
      laws: typeof parsed.laws === "string" ? parsed.laws : "",
      search: isPlainObject(parsed.search) ? parsed.search : {},
      txt: isPlainObject(parsed.txt) ? parsed.txt : {},
    };
  } catch (_err) {
    return empty;
  }
}
const SITE_ASSETS = readSiteAssets();

const KNOWN_ROUTE_SEGMENTS = new Set([
  "inicio",
  "auditoria",
  "achados",
  "catalogo",
]);

function normalizeBasePath(path) {
  let p = String(path || "/");
  if (!p.startsWith("/")) p = `/${p}`;
  p = p.replace(/\/+/g, "/");
  if (!p.endsWith("/")) p += "/";
  return p;
}

function detectBasePath() {
  if (
    typeof document !== "undefined" &&
    document.currentScript &&
    typeof document.currentScript.src === "string" &&
    document.currentScript.src
  ) {
    try {
      const origin =
        typeof location !== "undefined" && location.href
          ? location.href
          : "https://example.invalid/";
      const scriptUrl = new URL(document.currentScript.src, origin);
      const m = scriptUrl.pathname.match(/^(.*\/)assets\/app\.js$/);
      if (m) return normalizeBasePath(m[1]);
    } catch (_err) {
      // Fall back to location.pathname detection.
    }
  }
  const rawPath =
    typeof location !== "undefined" && typeof location.pathname === "string"
      ? location.pathname
      : "/";
  const pathname = rawPath.replace(/\/index\.html$/i, "/");
  const segments = pathname.split("/").filter(Boolean);
  if (
    segments.length > 0 &&
    KNOWN_ROUTE_SEGMENTS.has(segments[segments.length - 1])
  ) {
    segments.pop();
  }
  return segments.length ? `/${segments.join("/")}/` : "/";
}

const BASE_PATH = detectBasePath();

function resolveSiteAssetUrl(relUrl) {
  if (!relUrl || typeof relUrl !== "string") return "";
  if (/^(?:[a-z][a-z0-9+.-]*:|\/\/|\/)/i.test(relUrl)) return relUrl;
  return `${BASE_PATH}${relUrl.replace(/^\.\//, "")}`;
}

function buildRouteUrl(routeName, queryStr = "") {
  const cleanName = String(routeName || "").replace(/^\/+|\/+$/g, "");
  const path =
    !cleanName || cleanName === "inicio"
      ? BASE_PATH
      : `${BASE_PATH}${cleanName}`;
  return queryStr ? `${path}?${queryStr}` : path;
}

function currentRouteUrl() {
  const pathname =
    typeof location !== "undefined" &&
    typeof location.pathname === "string" &&
    location.pathname
      ? location.pathname
      : BASE_PATH;
  const search =
    typeof location !== "undefined" && typeof location.search === "string"
      ? location.search
      : "";
  return `${pathname}${search}`;
}

function currentFullLocationStr() {
  const hash =
    typeof location !== "undefined" && typeof location.hash === "string"
      ? location.hash
      : "";
  return `${currentRouteUrl()}${hash}`;
}

function replaceRouteUrl(url) {
  if (
    typeof history !== "undefined" &&
    typeof history.replaceState === "function"
  ) {
    history.replaceState(null, "", url);
  }
}

function extractRouteParts(rawTarget) {
  const raw = String(rawTarget || "").trim();
  if (!raw) return null;
  if (raw.startsWith("#")) {
    const body = raw.slice(1);
    const qIdx = body.indexOf("?");
    const base = (qIdx === -1 ? body : body.slice(0, qIdx)).replace(
      /^\/+|\/+$/g,
      "",
    );
    const queryStr = qIdx === -1 ? "" : body.slice(qIdx + 1);
    return {
      base,
      queryStr,
      hasTrailingQuery: qIdx !== -1 && queryStr === "",
      fromHash: true,
      hasTrailingSlash: false,
      hadIndexHtml: false,
    };
  }
  if (/^[a-z][a-z0-9+.-]*:/i.test(raw) || raw.startsWith("//")) {
    try {
      const origin =
        typeof location !== "undefined" && location.origin
          ? location.origin
          : "";
      const parsed = new URL(raw);
      if (!origin || parsed.origin !== origin) return null;
      return extractRouteParts(`${parsed.pathname}${parsed.search}`);
    } catch (_err) {
      return null;
    }
  }
  const hashIdx = raw.indexOf("#");
  const withoutHash = hashIdx === -1 ? raw : raw.slice(0, hashIdx);
  const qIdx = withoutHash.indexOf("?");
  let pathPart = qIdx === -1 ? withoutHash : withoutHash.slice(0, qIdx);
  const queryStr = qIdx === -1 ? "" : withoutHash.slice(qIdx + 1);
  if (pathPart.startsWith("./") || pathPart.startsWith("../")) {
    const stripped = pathPart.replace(/^(?:\.\.?\/)+/, "");
    pathPart = `${BASE_PATH}${stripped}`;
  } else if (pathPart === "." || pathPart === "..") {
    pathPart = BASE_PATH;
  } else if (!pathPart.startsWith("/")) {
    pathPart = `${BASE_PATH}${pathPart}`;
  }
  const hadIndexHtml = /\/index\.html$/i.test(pathPart);
  if (hadIndexHtml) {
    pathPart = pathPart.replace(/\/index\.html$/i, "/");
  }
  const normalizedBase = BASE_PATH;
  let relPath = "";
  if (pathPart === normalizedBase.slice(0, -1)) {
    relPath = "";
  } else if (pathPart.startsWith(normalizedBase)) {
    relPath = pathPart.slice(normalizedBase.length);
  } else if (normalizedBase === "/") {
    relPath = pathPart.replace(/^\/+/, "");
  } else {
    return null;
  }
  const hasTrailingSlash = relPath.length > 0 && relPath.endsWith("/");
  const base = relPath.replace(/^\/+|\/+$/g, "");
  return {
    base,
    queryStr,
    hasTrailingQuery: qIdx !== -1 && queryStr === "",
    fromHash: false,
    hasTrailingSlash,
    hadIndexHtml,
  };
}

function resolveInternalRouteHref(rawHref) {
  const raw = String(rawHref || "").trim();
  if (!raw || raw === "#") return null;
  const parts = extractRouteParts(raw);
  if (!parts) return null;
  if (parts.base !== "" && !KNOWN_ROUTE_SEGMENTS.has(parts.base)) {
    return null;
  }
  return buildRouteUrl(parts.base, parts.queryStr);
}

function isFindingsDeepLinkHref(rawHref) {
  const parts = extractRouteParts(rawHref);
  if (!parts) return false;
  return (
    (parts.base === "achados" || parts.base === "auditoria") &&
    parts.queryStr.length > 0
  );
}

const { resumo, rows, categories } = DATA;
const PAGE_SIZE = 25;
function paginateList(list, pageState, pagerIds) {
  const totalPages = Math.max(1, Math.ceil(list.length / PAGE_SIZE));
  const page = Math.min(Math.max(1, Number(pageState.page) || 1), totalPages);
  pageState.page = page;
  const start = (page - 1) * PAGE_SIZE;
  const slice = list.slice(start, start + PAGE_SIZE);
  document.getElementById(pagerIds.info).textContent =
    `Página ${page} / ${totalPages}`;
  document.getElementById(pagerIds.prev).disabled = page <= 1;
  document.getElementById(pagerIds.next).disabled = page >= totalPages;
  return { page, totalPages, slice };
}
const TIPO_LABELS = {
  LO: "Lei Ordinária",
  LC: "Lei Complementar",
  LOM: "Lei Orgânica",
  ELO: "Emenda à Lei Orgânica",
};
const SEVERITIES = DATA.severities || {
  high: "Crítico",
  med: "Médio",
  low: "Baixo",
};
const SEVERITY_ORDER = Object.keys(SEVERITIES);
const SEVERITY_RANK = { low: 1, med: 2, high: 3 };
const FINDINGS_SORT_DEFAULTS = new Map([
  ["sev", "desc"],
  ["norma", "asc"],
  ["ano", "desc"],
  ["cat", "asc"],
]);
const validAuditSevs = new Set(SEVERITY_ORDER);
const state = {
  q: "",
  sev: "",
  cat: "",
  leg: 0,
  tipo: "",
  ano: 0,
  lei: 0,
  sort: "",
  dir: "",
  page: 1,
};
const rowInputOrder = new Map(rows.map((r, idx) => [r, idx]));
const expandedFindingKeys = new Set();
const originLawLabels = new Map();
const linkedNormMeta = new Map();
const validAuditCats = new Set();
const validAuditTipos = new Set();
const validAuditYears = new Set();
const rowCountByLeg = new Map();
for (const r of rows) {
  if (Number.isInteger(r.legislatura) && r.legislatura > 0) {
    rowCountByLeg.set(
      r.legislatura,
      (rowCountByLeg.get(r.legislatura) || 0) + 1,
    );
  }
}
const validAuditLegs = new Set();
const legislatureByNum = new Map();
const legSource = resumo.achados_por_legislatura;
if (
  legSource &&
  typeof legSource === "object" &&
  Array.isArray(legSource.legislaturas)
) {
  for (const item of legSource.legislaturas) {
    const num = Number(item && item.numero);
    if (Number.isInteger(num) && num > 0) {
      legislatureByNum.set(num, item);
      const aggCount = Number(item.achados || 0);
      const matchedCount = rowCountByLeg.get(num) || 0;
      if (
        matchedCount === aggCount &&
        (aggCount > 0 || rowCountByLeg.size > 0)
      ) {
        validAuditLegs.add(num);
      }
    }
  }
}
const evidenceByLawId = new Map();
const evidenceByKey = new Map();
const EVIDENCE_FINGERPRINT =
  typeof DATA.evidence_fingerprint === "string"
    ? DATA.evidence_fingerprint
    : "";
const QUALITY_REASONS = DATA.quality_reasons || {};
const LOW_QUALITY_SOURCES = DATA.low_quality_sources || {};
const AI_DRAFTING_META =
  DATA.ai_drafting_meta && typeof DATA.ai_drafting_meta === "object"
    ? DATA.ai_drafting_meta
    : null;
const AI_MODEL_NAME =
  AI_DRAFTING_META &&
  typeof AI_DRAFTING_META.model === "string" &&
  AI_DRAFTING_META.model
    ? AI_DRAFTING_META.model
    : "jev-1.14.0";
const catalogLawsById = new Map();
const QUALITY_BAND_META = {
  alta: { label: "Alta", cls: "ok" },
  media: { label: "Média", cls: "warn" },
  baixa: { label: "Baixa", cls: "rev" },
  sem_texto: { label: "Sem texto", cls: "muted" },
};
const AI_BAND_META = {
  baixo: { label: "Baixo", cls: "ok" },
  moderado: { label: "Moderado", cls: "warn" },
  alto: { label: "Alto", cls: "rev" },
};
function aiScoreValue(law) {
  const ai = law && law.ai && typeof law.ai === "object" ? law.ai : null;
  if (!ai || typeof ai.s !== "number" || !Number.isFinite(ai.s)) return null;
  return Math.max(0, Math.min(100, Math.round(ai.s)));
}
function aiBand(law) {
  const score = aiScoreValue(law);
  if (score === null) return "";
  if (score >= 70) return "alto";
  if (score >= 50) return "moderado";
  return "baixo";
}
function aiSectionLabel(law) {
  const ai = law && law.ai && typeof law.ai === "object" ? law.ai : null;
  const k = ai && typeof ai.k === "string" ? ai.k.trim() : "";
  const truncated = Boolean(ai && ai.tr);
  if (k === "justificativa") {
    return truncated
      ? "de trecho truncado da justificativa"
      : "da justificativa";
  }
  if (k === "exposicao_de_motivos") {
    return truncated
      ? "de trecho truncado da exposição de motivos"
      : "da exposição de motivos";
  }
  if (k === "mensagem") {
    return truncated ? "de trecho truncado da mensagem" : "da mensagem";
  }
  return truncated
    ? "de trecho truncado do texto da matéria (justificativa não isolada)"
    : "do texto extraído da matéria (justificativa não isolada)";
}
function aiBadgeHtml(law) {
  const score = aiScoreValue(law);
  if (score === null) {
    return `<span class="ai-unscored" style="color:var(--text-muted)" title="Sem avaliação heurística de sinais de IA">—</span>`;
  }
  const band = aiBand(law);
  const meta = AI_BAND_META[band] || AI_BAND_META.baixo;
  const title = `Triagem heurística ${aiSectionLabel(law)} no SAPL (${AI_MODEL_NAME}): ${meta.label} (${score}%). Não constitui prova formal em Lean 4.`;
  return `<span class="badge ${meta.cls}" data-ai-band="${esc(band)}" title="${esc(title)}">${esc(`${meta.label} (${score}%)`)}</span>`;
}
function qualityReasonText(code) {
  return QUALITY_REASONS[code] || code;
}
function qualityBand(law) {
  if (!law || !law.x || !law.q || !law.q.b) return "sem_texto";
  return QUALITY_BAND_META[law.q.b] ? law.q.b : "sem_texto";
}
function qualityBadgeHtml(law) {
  const band = qualityBand(law);
  const meta = QUALITY_BAND_META[band] || QUALITY_BAND_META.sem_texto;
  const q = law && law.q ? law.q : null;
  const reasons = q && Array.isArray(q.r) ? q.r : [];
  const title = reasons.length
    ? reasons.map(qualityReasonText).join(" ")
    : band === "alta"
      ? "Sem sinais relevantes de ruído de extração ou OCR."
      : "Texto integral não extraído.";
  const text =
    band !== "sem_texto" && q && typeof q.s === "number"
      ? `${meta.label} (${q.s})`
      : meta.label;
  return `<span class="badge ${meta.cls}" data-quality-band="${esc(band)}" title="${esc(title)}">${esc(text)}</span>`;
}
function getLowQualityForSourceId(sid) {
  if (!Number.isSafeInteger(sid) || sid <= 0) return null;
  const embedded = LOW_QUALITY_SOURCES[String(sid)];
  if (embedded && embedded.b === "baixa") {
    return {
      sid,
      s: embedded.s,
      b: embedded.b,
      r: Array.isArray(embedded.r) ? embedded.r : [],
      p: embedded.p || "",
      u: embedded.u || "",
    };
  }
  const law = catalogLawsById.get(sid);
  if (law && law.q && law.q.b === "baixa") {
    return {
      sid,
      s: law.q.s,
      b: law.q.b,
      r: Array.isArray(law.q.r) ? law.q.r : [],
      p: law.p || "",
      u: law.u || "",
    };
  }
  return null;
}
function getLowQualityForFinding(r, excludeSourceId = 0) {
  const candidates = [];
  const evs = Array.isArray(r.evidencias) ? r.evidencias : [];
  if (evs.length > 0) {
    for (const ev of evs) {
      if (
        ev &&
        ev.tipo_fonte === "texto_extraido" &&
        Number.isSafeInteger(ev.source_id) &&
        ev.source_id > 0 &&
        !candidates.includes(ev.source_id)
      ) {
        candidates.push(ev.source_id);
      }
    }
  } else {
    const rawOrigId =
      r.origin_link_id != null ? r.origin_link_id : r.origin_law_id;
    if (Number.isSafeInteger(rawOrigId) && rawOrigId > 0)
      candidates.push(rawOrigId);
  }
  for (const sid of candidates) {
    if (excludeSourceId > 0 && sid === excludeSourceId) continue;
    const info = getLowQualityForSourceId(sid);
    if (info) return info;
  }
  return null;
}
function syncModalSidebarVisibility() {
  const sidebar = document.getElementById("modal-sidebar");
  const layout = document.getElementById("modal-layout");
  const qualityEl = document.getElementById("modal-quality");
  const aiEl = document.getElementById("modal-ai");
  const findingsEl = document.getElementById("modal-findings");
  const show = Boolean(
    (qualityEl && !qualityEl.hidden) ||
      (aiEl && !aiEl.hidden) ||
      (findingsEl && !findingsEl.hidden),
  );
  if (sidebar) sidebar.hidden = !show;
  if (layout && layout.classList) layout.classList.toggle("has-sidebar", show);
}
function renderModalAi(law) {
  const el = document.getElementById("modal-ai");
  if (!el) return;
  const score = aiScoreValue(law);
  if (score === null) {
    el.hidden = true;
    el.className = "modal-ai";
    el.innerHTML = "";
    syncModalSidebarVisibility();
    return;
  }
  const ai = law.ai;
  const band = aiBand(law);
  const meta = AI_BAND_META[band] || AI_BAND_META.baixo;
  const desc = `Triagem heurística ${aiSectionLabel(law)} no SAPL via TypeSafe ${AI_MODEL_NAME} (datas e números redigidos). Não constitui prova formal em Lean 4 nem confirma autoria por IA.`;
  const signals = [];
  if (typeof ai.p === "number" && Number.isFinite(ai.p)) {
    signals.push(`Estilo de prosa LLM: ${Math.round(ai.p)}%`);
  }
  if (typeof ai.t === "number" && Number.isFinite(ai.t)) {
    signals.push(`Modelo federal ou padrão institucional: ${Math.round(ai.t)}%`);
  }
  if (typeof ai.o === "number" && Number.isFinite(ai.o)) {
    signals.push(`Artefatos de OCR/extração: ${Math.round(ai.o)}%`);
  }
  if (typeof ai.l === "number" && Number.isFinite(ai.l)) {
    signals.push(
      `Índice de estilo (0–4): ${ai.l.toFixed(2).replace(".", ",")}`,
    );
  }
  const signalsHtml = signals.length
    ? `<ul class="modal-ai-signals">${signals.map((s) => `<li>${esc(s)}</li>`).join("")}</ul>`
    : "";
  const pdfUrl =
    typeof ai.u === "string" && /^https?:\/\//i.test(ai.u.trim())
      ? ai.u.trim()
      : "";
  const linksHtml = pdfUrl
    ? `<div class="modal-ai-links"><a href="${esc(pdfUrl)}" target="_blank" rel="noopener noreferrer">Abrir PDF da matéria no SAPL</a></div>`
    : "";
  el.className =
    band === "alto"
      ? "modal-ai is-high"
      : band === "moderado"
        ? "modal-ai is-med"
        : "modal-ai";
  el.innerHTML = `
        <div class="modal-ai-head">
          <span class="modal-ai-label">Sinais de IA (heurístico)</span>
          <span class="badge ${meta.cls}" data-ai-band="${esc(band)}">${esc(`${meta.label} (${score}%)`)}</span>
        </div>
        <p class="modal-ai-desc">${esc(desc)}</p>
        ${signalsHtml}
        ${linksHtml}
      `;
  el.hidden = false;
  syncModalSidebarVisibility();
}
function renderModalQuality(law) {
  const el = document.getElementById("modal-quality");
  if (!el) return;
  if (!law) {
    el.hidden = true;
    el.className = "modal-quality";
    el.innerHTML = "";
    syncModalSidebarVisibility();
    return;
  }
  const band = qualityBand(law);
  const meta = QUALITY_BAND_META[band] || QUALITY_BAND_META.sem_texto;
  const q = law.q || null;
  const reasons = q && Array.isArray(q.r) ? q.r : [];
  const scoreText =
    band !== "sem_texto" && q && typeof q.s === "number"
      ? `${meta.label} (${q.s}/100)`
      : meta.label;
  const desc =
    band === "alta"
      ? "Texto extraído sem sinais relevantes de ruído de OCR."
      : band === "media"
        ? "Texto extraído com alguns sinais de ruído; recomenda-se conferir trechos críticos no documento oficial."
        : band === "baixa"
          ? "Texto extraído com sinais relevantes de ruído de OCR; datas, números e artigos podem conter erros."
          : "Não há texto integral extraído para esta norma.";
  const reasonsHtml = reasons.length
    ? `<ul class="modal-quality-reasons">${reasons.map((code) => `<li>${esc(qualityReasonText(code))}</li>`).join("")}</ul>`
    : "";
  el.className =
    band === "baixa"
      ? "modal-quality is-low"
      : band === "media"
        ? "modal-quality is-med"
        : "modal-quality";
  el.innerHTML = `
        <div class="modal-quality-head">
          <span class="modal-quality-label">Qualidade do texto</span>
          <span class="badge ${meta.cls}" data-quality-band="${esc(band)}">${esc(scoreText)}</span>
        </div>
        <p class="modal-quality-desc">${esc(desc)}</p>
        ${reasonsHtml}
      `;
  el.hidden = false;
  syncModalSidebarVisibility();
}
const findingsByLawId = new Map();
const rowsById = new Map();
function registerFindingForLaw(lawId, row) {
  if (!Number.isSafeInteger(lawId) || lawId <= 0) return;
  let bucket = findingsByLawId.get(lawId);
  if (!bucket) {
    bucket = { seenIds: new Set(), rows: [] };
    findingsByLawId.set(lawId, bucket);
  }
  const fid = String((row && row.id) || "");
  if (fid && bucket.seenIds.has(fid)) return;
  if (fid) bucket.seenIds.add(fid);
  bucket.rows.push(row);
}
function registerLinkedNorm(lawId, label, url, findingId) {
  if (!Number.isSafeInteger(lawId) || lawId <= 0) return;
  const cleanLabel = String(label || "").trim() || `Norma #${lawId}`;
  const cleanUrl = String(url || "").trim();
  let entry = linkedNormMeta.get(lawId);
  if (!entry) {
    entry = { label: cleanLabel, url: cleanUrl, byFinding: new Map() };
    linkedNormMeta.set(lawId, entry);
  } else if (!entry.url && cleanUrl) {
    entry.url = cleanUrl;
  }
  if (findingId && !entry.byFinding.has(findingId)) {
    entry.byFinding.set(findingId, { label: cleanLabel, url: cleanUrl });
  }
}
for (const r of rows) {
  if (r.id && !rowsById.has(r.id)) rowsById.set(r.id, r);
  if (r.categoria) validAuditCats.add(r.categoria);
  if (r.tipo) validAuditTipos.add(r.tipo);
  if (Number.isInteger(Number(r.ano)) && Number(r.ano) > 0)
    validAuditYears.add(Number(r.ano));
  if (
    Number.isSafeInteger(r.origin_law_id) &&
    r.origin_law_id > 0 &&
    !originLawLabels.has(r.origin_law_id)
  ) {
    originLawLabels.set(
      r.origin_law_id,
      r.norma_origem || `Norma #${r.origin_law_id}`,
    );
  }
  const rawOrigLinkId =
    r.origin_link_id != null ? r.origin_link_id : r.origin_law_id;
  registerLinkedNorm(rawOrigLinkId, r.norma_origem, r.url_origem, r.id);
  registerLinkedNorm(r.target_link_id, r.norma_alvo, r.url_alvo, r.id);
  registerFindingForLaw(rawOrigLinkId, r);
  registerFindingForLaw(r.target_link_id, r);
  const evs = Array.isArray(r.evidencias) ? r.evidencias : [];
  for (let evIdx = 0; evIdx < evs.length; evIdx++) {
    const ev = evs[evIdx];
    if (!ev || ev.tipo_fonte !== "texto_extraido") continue;
    const sid = ev.source_id;
    const sha =
      typeof ev.sha256 === "string" ? ev.sha256.trim().toLowerCase() : "";
    const inicio = ev.inicio;
    const fim = ev.fim;
    if (
      !Number.isSafeInteger(sid) ||
      sid <= 0 ||
      !/^[0-9a-f]{64}$/.test(sha) ||
      !Number.isSafeInteger(inicio) ||
      !Number.isSafeInteger(fim) ||
      inicio < 0 ||
      fim <= inicio
    )
      continue;
    registerFindingForLaw(sid, r);
    const key = `${r.id}:${evIdx}`;
    const entry = {
      key,
      rowId: r.id,
      evIndex: evIdx,
      sourceId: sid,
      categoria: r.categoria || "",
      papel: ev.papel || "",
      sha256: sha,
      inicio,
      fim,
      linha_inicio:
        Number.isSafeInteger(ev.linha_inicio) && ev.linha_inicio >= 1
          ? ev.linha_inicio
          : 1,
      linha_fim:
        Number.isSafeInteger(ev.linha_fim) && ev.linha_fim >= 1
          ? ev.linha_fim
          : 1,
    };
    evidenceByKey.set(key, entry);
    let list = evidenceByLawId.get(sid);
    if (!list) {
      list = [];
      evidenceByLawId.set(sid, list);
    }
    list.push(entry);
  }
}

function safeMatchMedia(query) {
  if (
    typeof window !== "undefined" &&
    typeof window.matchMedia === "function"
  ) {
    return window.matchMedia(query);
  }
  return null;
}

function prefersReducedMotion() {
  const mq = safeMatchMedia("(prefers-reduced-motion: reduce)");
  return !!(mq && mq.matches);
}

function currentListFilters() {
  return {
    lawId: state.lei,
    sev: state.sev,
    cat: state.cat,
    leg: state.leg,
    tipo: state.tipo,
    ano: state.ano,
    q: state.q,
    sort: state.sort,
    dir: state.dir,
  };
}

function buildFindingsUrl(opts = {}) {
  const params = new URLSearchParams();
  if (opts.lawId > 0) params.set("lei", String(opts.lawId));
  if (opts.sev && validAuditSevs.has(opts.sev)) params.set("sev", opts.sev);
  if (opts.cat && validAuditCats.has(opts.cat)) params.set("cat", opts.cat);
  if (opts.leg > 0 && validAuditLegs.has(opts.leg))
    params.set("leg", String(opts.leg));
  if (opts.tipo && validAuditTipos.has(opts.tipo))
    params.set("tipo", opts.tipo);
  if (opts.ano > 0 && validAuditYears.has(opts.ano))
    params.set("ano", String(opts.ano));
  const trimmedQ = typeof opts.q === "string" ? opts.q.trim() : "";
  if (trimmedQ) params.set("q", trimmedQ);
  const sortKey = typeof opts.sort === "string" ? opts.sort.trim() : "";
  if (FINDINGS_SORT_DEFAULTS.has(sortKey)) {
    const resolvedDir =
      opts.dir === "asc" || opts.dir === "desc"
        ? opts.dir
        : FINDINGS_SORT_DEFAULTS.get(sortKey);
    params.set("sort", sortKey);
    params.set("dir", resolvedDir);
  }
  if (opts.trecho) {
    params.set("trecho", String(opts.trecho));
    if (opts.rev) params.set("rev", String(opts.rev));
  } else if (opts.normaId > 0) {
    params.set("norma", String(opts.normaId));
    if (opts.achadoId) params.set("achado", String(opts.achadoId));
  }
  return buildRouteUrl("achados", params.toString());
}

function auditLawHref(lawId) {
  return buildFindingsUrl({ lawId: Number(lawId) || 0 });
}

function auditPassageHref(findingId, evIndex) {
  return buildFindingsUrl({
    ...currentListFilters(),
    trecho: `${findingId}:${evIndex}`,
    rev: EVIDENCE_FINGERPRINT || "",
  });
}

function auditNormHref(lawId, findingId = "") {
  return buildFindingsUrl({
    ...currentListFilters(),
    normaId: Number(lawId) || 0,
    achadoId: findingId ? String(findingId) : "",
  });
}

function parseFindingsParams(queryStr) {
  const params = new URLSearchParams(queryStr || "");
  const rawLei =
    (params.has("lei") ? params.get("lei") : params.get("law")) || "";
  const leiTrim = rawLei.trim();
  let lawId = 0;
  if (/^[1-9]\d*$/.test(leiTrim)) {
    const num = Number(leiTrim);
    if (Number.isSafeInteger(num) && num > 0 && originLawLabels.has(num)) {
      lawId = num;
    }
  }
  const sevParam = (params.get("sev") || "").trim();
  const rawCat = params.has("cat")
    ? params.get("cat")
    : params.get("categoria");
  const catParam = (rawCat || "").trim();
  const legParam = (params.get("leg") || "").trim();
  const tipoParam = (params.get("tipo") || "").trim();
  const anoParam = (params.get("ano") || "").trim();
  const qParam = (params.get("q") || "").trim();

  const sev = validAuditSevs.has(sevParam) ? sevParam : "";
  const cat = validAuditCats.has(catParam) ? catParam : "";
  const legNum = /^[1-9]\d*$/.test(legParam) ? Number(legParam) : 0;
  const leg = validAuditLegs.has(legNum) ? legNum : 0;
  const tipo = validAuditTipos.has(tipoParam) ? tipoParam : "";
  const anoNum = /^[1-9]\d*$/.test(anoParam) ? Number(anoParam) : 0;
  const ano = validAuditYears.has(anoNum) ? anoNum : 0;
  const sortParam = (params.get("sort") || "").trim();
  const dirParam = (params.get("dir") || "").trim();
  const sort = FINDINGS_SORT_DEFAULTS.has(sortParam) ? sortParam : "";
  const dir = sort
    ? dirParam === "asc" || dirParam === "desc"
      ? dirParam
      : FINDINGS_SORT_DEFAULTS.get(sort)
    : "";

  const hasTrecho = params.has("trecho");
  const trechoParam = (params.get("trecho") || "").trim();
  const revParam = (params.get("rev") || "").trim();
  let trechoKey = "";
  let trechoStale = false;
  if (hasTrecho) {
    const validFormat = /^[^:]+:(?:0|[1-9]\d*)$/.test(trechoParam);
    const validRev =
      !!EVIDENCE_FINGERPRINT && revParam === EVIDENCE_FINGERPRINT;
    if (validFormat && validRev && evidenceByKey.has(trechoParam)) {
      trechoKey = trechoParam;
    } else {
      trechoStale = true;
    }
  }
  const normaParam = (params.get("norma") || "").trim();
  const achadoParam = (params.get("achado") || "").trim();
  let normaId = 0;
  let achadoId = "";
  if (!hasTrecho && params.has("norma") && /^[1-9]\d*$/.test(normaParam)) {
    const num = Number(normaParam);
    if (Number.isSafeInteger(num) && num > 0 && linkedNormMeta.has(num)) {
      normaId = num;
      const meta = linkedNormMeta.get(num);
      if (achadoParam && meta && meta.byFinding.has(achadoParam)) {
        achadoId = achadoParam;
      }
    }
  }
  return {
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
  };
}

const CATALOG_SORT_DEFAULTS = new Map([
  ["norma", "asc"],
  ["data", "desc"],
  ["ia", "desc"],
  ["achados", "desc"],
]);

function buildCatalogUrl(sort, dir, currentTarget = currentRouteUrl()) {
  const parts = extractRouteParts(currentTarget);
  const params =
    parts && parts.base === "catalogo" && parts.queryStr
      ? new URLSearchParams(parts.queryStr)
      : new URLSearchParams();
  if (CATALOG_SORT_DEFAULTS.has(sort)) {
    const resolvedDir =
      dir === "asc" || dir === "desc" ? dir : CATALOG_SORT_DEFAULTS.get(sort);
    params.set("sort", sort);
    params.set("dir", resolvedDir);
  } else {
    params.delete("sort");
    params.delete("dir");
  }
  return buildRouteUrl("catalogo", params.toString());
}

function parseRoute(target) {
  let parts = null;
  if (target === undefined) {
    const rawHash =
      typeof location !== "undefined" && typeof location.hash === "string"
        ? location.hash
        : "";
    if (rawHash && rawHash.length > 1) {
      const hashParts = extractRouteParts(rawHash);
      if (
        hashParts &&
        (hashParts.base === "" || KNOWN_ROUTE_SEGMENTS.has(hashParts.base))
      ) {
        parts = hashParts;
      }
    }
    if (!parts) {
      parts = extractRouteParts(currentRouteUrl());
    }
  } else {
    parts = extractRouteParts(target);
  }
  if (!parts) {
    return { view: "home", needsNormalize: false };
  }
  const {
    base,
    queryStr,
    hasTrailingQuery,
    fromHash,
    hasTrailingSlash,
    hadIndexHtml,
  } = parts;
  if (base === "" || base === "inicio") {
    return {
      view: "home",
      needsNormalize:
        fromHash || base === "inicio" || hadIndexHtml || hasTrailingQuery,
    };
  }
  if (base === "catalogo") {
    const params = queryStr
      ? new URLSearchParams(queryStr)
      : new URLSearchParams();
    const sortParam = (params.get("sort") || "").trim();
    const dirParam = (params.get("dir") || "").trim();
    const sort = CATALOG_SORT_DEFAULTS.has(sortParam) ? sortParam : "";
    const dir = sort
      ? dirParam === "asc" || dirParam === "desc"
        ? dirParam
        : CATALOG_SORT_DEFAULTS.get(sort)
      : "";
    return {
      view: "catalog",
      sort,
      dir,
      rawQuery: queryStr,
      needsNormalize: fromHash || hasTrailingSlash || hasTrailingQuery,
    };
  }
  if (base === "auditoria") {
    if (fromHash && queryStr) {
      return {
        view: "findings",
        legacyRedirect: true,
        ...parseFindingsParams(queryStr),
      };
    }
    return {
      view: "audit",
      rawQuery: queryStr,
      hasTrailingQuery,
      needsNormalize: fromHash || hasTrailingSlash || hasTrailingQuery,
    };
  }
  if (base === "achados") {
    return {
      view: "findings",
      legacyRedirect: fromHash || hasTrailingSlash || hasTrailingQuery,
      ...parseFindingsParams(queryStr),
    };
  }
  return { view: "home", needsNormalize: fromHash };
}

function esc(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
function fmt(n) {
  return Number(n || 0).toLocaleString("pt-BR");
}

function catLabel(c) {
  return (categories[c] && categories[c][0]) || c;
}
function catSev(c) {
  return (categories[c] && categories[c][1]) || "low";
}
function sevLabel(s) {
  return SEVERITIES[s] || s;
}
function catDesc(c) {
  return (categories[c] && categories[c][2]) || "";
}
const TOPICS = DATA.topics || {};
function topicLabel(k) {
  return TOPICS[k] || k || "Outros";
}
const CATALOG_FIELD_LABELS = new Map([
  ["tipo_sigla", "Tipo"],
  ["numero", "Número"],
  ["ano", "Ano"],
  ["data", "Data"],
  ["data_publicacao", "Data de publicação"],
  ["source_id", "ID no SAPL"],
  ["urn", "URN"],
  ["materia_id", "ID da matéria"],
  ["tipo_id", "ID do tipo"],
  ["tipo_descricao", "Descrição do tipo"],
  ["ementa", "Ementa"],
  ["url_norma", "URL da norma"],
  ["url_pdf", "URL do PDF"],
]);

function humanizeCatalogKey(key) {
  const words = String(key || "")
    .replace(/[_-]+/g, " ")
    .trim();
  if (!words) return String(key || "");
  return words.charAt(0).toUpperCase() + words.slice(1);
}

function formatEvidenceExcerpt(ev) {
  const raw = String((ev && ev.trecho_exato) || "");
  const sourceType = ev && ev.tipo_fonte;
  if (sourceType === "catalogo_sapl") {
    try {
      const parsed = JSON.parse(`{${raw}}`);
      if (
        parsed !== null &&
        typeof parsed === "object" &&
        !Array.isArray(parsed)
      ) {
        const keys = Object.keys(parsed);
        if (keys.length === 1) {
          const key = keys[0];
          const label =
            CATALOG_FIELD_LABELS.get(key) || humanizeCatalogKey(key);
          const val = parsed[key];
          let formattedVal;
          if (val === null) {
            formattedVal = "—";
          } else if (typeof val === "string") {
            formattedVal = val;
          } else if (typeof val === "number" || typeof val === "boolean") {
            formattedVal = String(val);
          } else {
            formattedVal = JSON.stringify(val);
          }
          return `${label}: ${formattedVal}`;
        }
      }
    } catch {
      // Malformed or truncated JSON fragment falls back to raw excerpt.
    }
    return raw;
  }
  if (sourceType && sourceType !== "texto_extraido") {
    return raw;
  }
  return `“${raw}”`;
}

function formatEvidenceLoc(ev) {
  const parts = [];
  if (ev.papel) parts.push(ev.papel);
  if (ev.snapshot) parts.push(ev.snapshot);
  if (ev.tipo_fonte !== "texto_extraido" && ev.ponteiro_json) {
    parts.push(`json:${ev.ponteiro_json}`);
  } else {
    const ln =
      ev.linha_inicio === ev.linha_fim
        ? `L${ev.linha_inicio}`
        : `L${ev.linha_inicio}-${ev.linha_fim}`;
    parts.push(ln);
  }
  parts.push(`chars ${ev.inicio}..${ev.fim}`);
  if (ev.sha256) parts.push(`sha256:${ev.sha256.slice(0, 12)}`);
  return parts.join(" · ");
}

function buildStatTiles() {
  const total = resumo.normas_no_catalogo || 0;
  const comTexto = resumo.normas_com_texto || 0;
  const pct = total ? (comTexto / total) * 100 : 0;
  const pctClass = pct >= 85 ? "pos" : "neu";
  const rev = resumo.normas_revogadas_detectadas || 0;
  const ach = resumo.total_achados || rows.length;
  const highCount = rows.filter((r) => catSev(r.categoria) === "high").length;

  return [
    ["Normas no catálogo", total, "SAPL", "neu", ""],
    ["Textos extraídos", comTexto, `${pct.toFixed(1)}%`, pctClass, ""],
    [
      "Normas revogadas",
      rev,
      `${comTexto ? ((rev / comTexto) * 100).toFixed(1) : "0.0"}%`,
      "neu",
      "",
    ],
    [
      "Achados",
      ach,
      highCount ? `${highCount} críticos` : "0 críticos",
      highCount ? "neg" : "pos",
      highCount ? buildFindingsUrl({ sev: "high" }) : "",
    ],
  ];
}

function renderStatsInto(containerId, tiles) {
  const el = document.getElementById(containerId);
  if (!el) return;
  el.innerHTML = tiles
    .map(([label, rawVal, delta, cls, deltaHref]) => {
      const deltaHtml = deltaHref
        ? `<a class="delta ${cls} delta-link" href="${esc(deltaHref)}" title="Filtrar achados críticos">${esc(delta)}</a>`
        : `<span class="delta ${cls}">${esc(delta)}</span>`;
      return `
        <div class="stat">
          <div class="stat-head">
            <span class="stat-label">${esc(label)}</span>
            ${deltaHtml}
          </div>
          <div class="stat-val" data-count-target="${Number(rawVal || 0)}" aria-label="${esc(fmt(rawVal))}">${esc(fmt(rawVal))}</div>
        </div>
      `;
    })
    .join("");
}

function renderStats() {
  const tiles = buildStatTiles();
  renderStatsInto("home-stats", tiles);
}

const activeCountUps = new Set();
let countUpObserver = null;

function cancelCountUps() {
  if (countUpObserver && typeof countUpObserver.disconnect === "function") {
    countUpObserver.disconnect();
  }
  countUpObserver = null;
  for (const job of activeCountUps) {
    if (typeof cancelAnimationFrame === "function" && job.rafId) {
      cancelAnimationFrame(job.rafId);
    }
    job.el.textContent = fmt(job.target);
  }
  activeCountUps.clear();
}

function startCountUp(el) {
  const target = Number(el.dataset && el.dataset.countTarget);
  if (!Number.isFinite(target) || target <= 0) {
    el.textContent = fmt(target || 0);
    return;
  }
  if (prefersReducedMotion() || typeof requestAnimationFrame !== "function") {
    el.textContent = fmt(target);
    return;
  }
  const duration = 700;
  const startTime =
    typeof performance !== "undefined" && typeof performance.now === "function"
      ? performance.now()
      : Date.now();
  el.textContent = "0";
  const job = { el, target, rafId: 0 };
  activeCountUps.add(job);
  function step(now) {
    const ts = typeof now === "number" ? now : Date.now();
    const progress = Math.min(1, Math.max(0, (ts - startTime) / duration));
    const eased = 1 - Math.pow(1 - progress, 3);
    const current = progress >= 1 ? target : Math.round(target * eased);
    el.textContent = fmt(current);
    if (progress < 1) {
      job.rafId = requestAnimationFrame(step);
    } else {
      el.textContent = fmt(target);
      activeCountUps.delete(job);
    }
  }
  job.rafId = requestAnimationFrame(step);
}

function animateCountUp(container) {
  if (!container || typeof container.querySelectorAll !== "function") return;
  const nodes = Array.from(
    container.querySelectorAll(".stat-val[data-count-target]"),
  );
  if (!nodes.length) return;
  if (
    prefersReducedMotion() ||
    typeof IntersectionObserver !== "function" ||
    typeof requestAnimationFrame !== "function"
  ) {
    for (const el of nodes) {
      const target = Number(el.dataset && el.dataset.countTarget);
      el.textContent = fmt(target || 0);
      if (el.dataset) el.dataset.counted = "1";
    }
    return;
  }
  const pending = nodes.filter(
    (el) => !(el.dataset && el.dataset.counted === "1"),
  );
  if (!pending.length) return;
  countUpObserver = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        const el = entry.target;
        if (
          countUpObserver &&
          typeof countUpObserver.unobserve === "function"
        ) {
          countUpObserver.unobserve(el);
        }
        if (el.dataset) el.dataset.counted = "1";
        startCountUp(el);
      }
    },
    { threshold: 0.1 },
  );
  for (const el of pending) {
    countUpObserver.observe(el);
  }
}

const reducedMotionMq = safeMatchMedia("(prefers-reduced-motion: reduce)");
if (reducedMotionMq && typeof reducedMotionMq.addEventListener === "function") {
  reducedMotionMq.addEventListener("change", () => {
    if (prefersReducedMotion()) cancelCountUps();
  });
}

function initAuditFilters() {
  const sevCounts = {};
  const catCounts = {};
  const tipoCounts = {};
  const yearSet = new Set();
  for (const r of rows) {
    const s = catSev(r.categoria);
    sevCounts[s] = (sevCounts[s] || 0) + 1;
    if (r.categoria) catCounts[r.categoria] = (catCounts[r.categoria] || 0) + 1;
    if (r.tipo) tipoCounts[r.tipo] = (tipoCounts[r.tipo] || 0) + 1;
    const y = Number(r.ano);
    if (Number.isInteger(y) && y > 0) yearSet.add(y);
  }

  const sevSel = document.getElementById("audit-sev");
  if (sevSel) {
    sevSel.innerHTML =
      `<option value="">Todas as severidades</option>` +
      SEVERITY_ORDER.map(
        (s) =>
          `<option value="${esc(s)}">${esc(sevLabel(s))} (${fmt(sevCounts[s] || 0)})</option>`,
      ).join("");
  }

  const catSel = document.getElementById("audit-cat");
  if (catSel) {
    const catEntries = Object.entries(catCounts).sort(
      (a, b) =>
        b[1] - a[1] || catLabel(a[0]).localeCompare(catLabel(b[0]), "pt-BR"),
    );
    catSel.innerHTML =
      `<option value="">Todas as categorias</option>` +
      catEntries
        .map(
          ([c, n]) =>
            `<option value="${esc(c)}">${esc(catLabel(c))} (${fmt(n)})</option>`,
        )
        .join("");
  }

  const tipoSel = document.getElementById("audit-tipo");
  if (tipoSel) {
    const tipoEntries = Object.entries(tipoCounts).sort(
      (a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "pt-BR"),
    );
    tipoSel.innerHTML =
      `<option value="">Todos os tipos</option>` +
      tipoEntries
        .map(([t, n]) => {
          const label = TIPO_LABELS[t] ? `${TIPO_LABELS[t]} (${t})` : t;
          return `<option value="${esc(t)}">${esc(label)} (${fmt(n)})</option>`;
        })
        .join("");
  }

  const anoSel = document.getElementById("audit-ano");
  if (anoSel) {
    const years = [...yearSet].sort((a, b) => b - a);
    anoSel.innerHTML =
      `<option value="0">Todos os anos</option>` +
      years.map((y) => `<option value="${y}">${y}</option>`).join("");
  }

  const legField = document.getElementById("audit-leg-field");
  const legSel = document.getElementById("audit-leg");
  if (legField && legSel) {
    const legData = resumo.achados_por_legislatura;
    if (hasLegislatureData(legData) && validAuditLegs.size > 0) {
      const sortedLegs = [...legData.legislaturas]
        .filter((item) => validAuditLegs.has(Number(item && item.numero)))
        .sort((a, b) => Number(b.numero || 0) - Number(a.numero || 0));
      legSel.innerHTML =
        `<option value="0">Todas as legislaturas</option>` +
        sortedLegs
          .map((item) => {
            const years = formatLegislatureYears(item);
            const count = Number(item.achados || 0);
            return `<option value="${item.numero}">${esc(years)} · ${esc(item.rotulo || `${item.numero}ª Legislatura`)} (${fmt(count)})</option>`;
          })
          .join("");
      legField.hidden = false;
    } else {
      legField.hidden = true;
    }
  }
}

function syncAuditControls() {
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
  const expectedSortVal = state.sort ? `${state.sort}:${state.dir}` : "";
  if (sortSel && sortSel.value !== expectedSortVal)
    sortSel.value = expectedSortVal;
  for (const key of FINDINGS_SORT_DEFAULTS.keys()) {
    const th = document.getElementById(`audit-th-${key}`);
    if (!th) continue;
    th.setAttribute(
      "aria-sort",
      state.sort === key
        ? state.dir === "asc"
          ? "ascending"
          : "descending"
        : "none",
    );
  }
  if (qEl && qEl.value !== state.q) qEl.value = state.q;
}

function formatPctPtBr(part, total) {
  if (!Number.isFinite(part) || !Number.isFinite(total) || total <= 0)
    return "0,0%";
  const pct = (part / total) * 100;
  return `${pct.toLocaleString("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 })}%`;
}

const donutControllers = new Map();
const DONUT_BRIDGE_PAD_PX = 12;
let activeDonutOwner = null;
let donutGlobalEventsBound = false;
let donutTooltipHovered = false;
let donutTargetHovered = false;

function getDonutTooltipRect(tip) {
  if (!tip || tip.hidden) return null;
  const r =
    typeof tip.getBoundingClientRect === "function"
      ? tip.getBoundingClientRect()
      : {};
  const styleLeft = parseFloat(tip.style && tip.style.left);
  const styleTop = parseFloat(tip.style && tip.style.top);
  const left = Number.isFinite(styleLeft) ? styleLeft : r.left || 0;
  const top = Number.isFinite(styleTop) ? styleTop : r.top || 0;
  const width = r.width || 220;
  const height = r.height || 104;
  return { left, top, right: left + width, bottom: top + height };
}

function isPointInDonutCorridor(clientX, clientY, origin, tip) {
  if (!Number.isFinite(clientX) || !Number.isFinite(clientY)) return false;
  const tipRect = getDonutTooltipRect(tip);
  if (!tipRect) return false;
  const hasOrigin =
    origin && Number.isFinite(origin.x) && Number.isFinite(origin.y);
  const minX =
    (hasOrigin ? Math.min(tipRect.left, origin.x) : tipRect.left) -
    DONUT_BRIDGE_PAD_PX;
  const maxX =
    (hasOrigin ? Math.max(tipRect.right, origin.x) : tipRect.right) +
    DONUT_BRIDGE_PAD_PX;
  const minY =
    (hasOrigin ? Math.min(tipRect.top, origin.y) : tipRect.top) -
    DONUT_BRIDGE_PAD_PX;
  const maxY =
    (hasOrigin ? Math.max(tipRect.bottom, origin.y) : tipRect.bottom) +
    DONUT_BRIDGE_PAD_PX;
  return (
    clientX >= minX && clientX <= maxX && clientY >= minY && clientY <= maxY
  );
}

function shouldKeepDonutHoverOpen(e, origin) {
  if (donutTooltipHovered || donutTargetHovered) return true;
  const tip = document.getElementById("donut-tooltip");
  if (
    e &&
    e.relatedTarget &&
    tip &&
    typeof tip.contains === "function" &&
    tip.contains(e.relatedTarget)
  ) {
    return true;
  }
  return Boolean(
    e && isPointInDonutCorridor(e.clientX, e.clientY, origin, tip),
  );
}

function positionFloatingTooltip(tip, anchorEl, clientX, clientY) {
  if (!tip) return;
  const pad = 10;
  const vw =
    typeof window.innerWidth === "number" && window.innerWidth > 0
      ? window.innerWidth
      : 1024;
  const vh =
    typeof window.innerHeight === "number" && window.innerHeight > 0
      ? window.innerHeight
      : 768;
  const tipRect =
    typeof tip.getBoundingClientRect === "function"
      ? tip.getBoundingClientRect()
      : {};
  const tipW = tipRect.width || 220;
  const tipH = tipRect.height || 104;
  const anchorRect =
    anchorEl && typeof anchorEl.getBoundingClientRect === "function"
      ? anchorEl.getBoundingClientRect()
      : { left: 0, top: 0, width: 0, height: 0 };
  const hasPointer =
    typeof clientX === "number" &&
    Number.isFinite(clientX) &&
    typeof clientY === "number" &&
    Number.isFinite(clientY);
  const ax = hasPointer
    ? clientX
    : (anchorRect.left || 0) + (anchorRect.width || 0) / 2;
  const ay = hasPointer ? clientY : anchorRect.top || 0;

  let left = hasPointer ? ax + 14 : ax - tipW / 2;
  if (left + tipW + pad > vw)
    left = hasPointer ? ax - tipW - 14 : vw - tipW - pad;
  left = Math.max(pad, Math.min(vw - tipW - pad, left));

  let top = ay - tipH - 12;
  if (top < pad)
    top = hasPointer
      ? ay + 16
      : (anchorRect.top || 0) + (anchorRect.height || 0) + 10;
  top = Math.max(pad, Math.min(vh - tipH - pad, top));

  tip.style.left = `${Math.round(left)}px`;
  tip.style.top = `${Math.round(top)}px`;
}

function formatDonutTooltip(slice) {
  const descHtml = slice.description
    ? `<div class="chart-tooltip-desc">${esc(slice.description)}</div>`
    : "";
  const noteHtml = slice.href
    ? `<div class="chart-tooltip-note">Clique ou pressione Enter para filtrar achados</div>`
    : "";
  return `
        <div class="chart-tooltip-head">
          <span class="donut-tooltip-title">
            <span class="donut-swatch" style="background:${slice.color}" aria-hidden="true"></span>
            <span class="donut-tooltip-label">${esc(slice.label)}</span>
          </span>
        </div>
        <div class="chart-tooltip-row">
          <span class="chart-tooltip-label">Total</span>
          <span class="chart-tooltip-val">${esc(slice.valText)}</span>
        </div>
        <div class="chart-tooltip-row">
          <span class="chart-tooltip-label">Participação</span>
          <span class="chart-tooltip-val">${esc(slice.pctText)}</span>
        </div>
        ${descHtml}
        ${noteHtml}
      `;
}

function hideDonutTooltip(ownerEl = null) {
  if (ownerEl && activeDonutOwner && activeDonutOwner !== ownerEl) return;
  donutTooltipHovered = false;
  donutTargetHovered = false;
  const tip = document.getElementById("donut-tooltip");
  if (tip) {
    tip.hidden = true;
    tip.removeAttribute("data-active-key");
  }
  if (!ownerEl || activeDonutOwner === ownerEl) {
    activeDonutOwner = null;
  }
}

function showDonutTooltip(ownerEl, slice, anchorEl, clientX, clientY) {
  const tip = document.getElementById("donut-tooltip");
  if (!tip || !slice) return;
  if (activeDonutOwner && activeDonutOwner !== ownerEl) {
    const prevCtrl = donutControllers.get(activeDonutOwner);
    if (prevCtrl) prevCtrl.clear(false);
  }
  activeDonutOwner = ownerEl || null;
  tip.innerHTML = formatDonutTooltip(slice);
  tip.setAttribute("data-active-key", slice.key);
  tip.hidden = false;
  positionFloatingTooltip(tip, anchorEl, clientX, clientY);
}

function bindDonutGlobalEvents() {
  if (donutGlobalEventsBound) return;
  donutGlobalEventsBound = true;
  const tip = document.getElementById("donut-tooltip");
  if (tip && typeof tip.addEventListener === "function") {
    tip.addEventListener("mouseenter", () => {
      donutTooltipHovered = true;
    });
    tip.addEventListener("mouseleave", (e) => {
      donutTooltipHovered = false;
      if (donutTargetHovered) return;
      if (
        e &&
        e.relatedTarget &&
        activeDonutOwner &&
        typeof activeDonutOwner.contains === "function" &&
        activeDonutOwner.contains(e.relatedTarget)
      ) {
        return;
      }
      const ctrl = activeDonutOwner
        ? donutControllers.get(activeDonutOwner)
        : null;
      if (ctrl && typeof ctrl.onHoverExit === "function") {
        ctrl.onHoverExit();
      } else {
        hideDonutTooltip(null);
      }
    });
  }
  document.addEventListener("mousemove", (e) => {
    if (!activeDonutOwner || donutTooltipHovered || donutTargetHovered) return;
    const ctrl = donutControllers.get(activeDonutOwner);
    if (!ctrl || typeof ctrl.hasHover !== "function" || !ctrl.hasHover())
      return;
    const tipEl = document.getElementById("donut-tooltip");
    if (
      !e ||
      !isPointInDonutCorridor(
        e.clientX,
        e.clientY,
        ctrl.getHoverOrigin(),
        tipEl,
      )
    ) {
      ctrl.onHoverExit();
    }
  });
  document.addEventListener("mouseleave", () => {
    donutTooltipHovered = false;
    donutTargetHovered = false;
    const ctrl = activeDonutOwner
      ? donutControllers.get(activeDonutOwner)
      : null;
    if (ctrl && typeof ctrl.onHoverExit === "function") {
      ctrl.onHoverExit();
    }
  });
  window.addEventListener("scroll", () => clearAllDonutTooltips(false), {
    passive: true,
  });
  document.addEventListener("pointerdown", (e) => {
    const target = e && e.target;
    const tipEl = document.getElementById("donut-tooltip");
    if (
      target &&
      tipEl &&
      typeof tipEl.contains === "function" &&
      tipEl.contains(target)
    ) {
      return;
    }
    for (const [el, ctrl] of donutControllers.entries()) {
      if (
        !target ||
        (typeof el.contains === "function" && !el.contains(target))
      ) {
        ctrl.clear(false);
      }
    }
  });
}

function clearAllDonutTooltips(fromEscape = false) {
  for (const ctrl of donutControllers.values()) {
    ctrl.clear(fromEscape);
  }
  hideDonutTooltip(null);
}

function buildDonutArcPath(cx, cy, r, startAngle, sweep) {
  const clampedSweep = Math.min(sweep, 2 * Math.PI - 0.0001);
  const endAngle = startAngle + clampedSweep;
  const x1 = cx + r * Math.cos(startAngle);
  const y1 = cy + r * Math.sin(startAngle);
  const x2 = cx + r * Math.cos(endAngle);
  const y2 = cy + r * Math.sin(endAngle);
  const largeArc = clampedSweep > Math.PI ? 1 : 0;
  return `M ${x1.toFixed(3)} ${y1.toFixed(3)} A ${r} ${r} 0 ${largeArc} 1 ${x2.toFixed(3)} ${y2.toFixed(3)}`;
}

function renderDonutChart(el, config) {
  if (!el) return;
  bindDonutGlobalEvents();
  if (donutControllers.has(el)) {
    donutControllers.get(el).clear(false);
    donutControllers.delete(el);
  }
  const total = Number(config.total || 0);
  const rawSlices = Array.isArray(config.slices) ? config.slices : [];
  const positiveSlices = rawSlices.filter((s) => Number(s.value) > 0);
  const warningHtml = config.warning
    ? `<p class="donut-warning" role="status">${esc(config.warning)}</p>`
    : "";

  if (total <= 0 || !positiveSlices.length) {
    el.innerHTML = `${warningHtml}<div class="empty">${esc(config.emptyMessage || "Sem dados disponíveis.")}</div>`;
    return;
  }

  const r = 96;
  const cx = 124;
  const cy = 124;
  const strokeWidth = 32;
  const sliceByKey = new Map();
  const sliceEntries = positiveSlices.map((s, idx) => {
    const key = String(s.key !== undefined && s.key !== null ? s.key : idx);
    const entry = {
      key,
      label: s.label,
      value: Number(s.value),
      color: s.color,
      href: s.href || "",
      description: s.description || s.title || "",
      valText: fmt(s.value),
      pctText: formatPctPtBr(s.value, total),
    };
    sliceByKey.set(key, entry);
    return entry;
  });

  function wrapDonutSlice(s, shapeHtml) {
    const ariaLabel = `${s.label}: ${s.valText} (${s.pctText})`;
    const ariaDescAttr = s.description
      ? ` aria-description="${esc(s.description)}"`
      : "";
    if (s.href) {
      return `<a class="donut-slice-target donut-slice-link" data-donut-key="${esc(s.key)}" href="${esc(s.href)}" aria-label="${esc(ariaLabel)}"${ariaDescAttr}>${shapeHtml}</a>`;
    }
    return `<g class="donut-slice-target" data-donut-key="${esc(s.key)}" tabindex="0" role="img" aria-label="${esc(ariaLabel)}"${ariaDescAttr}>${shapeHtml}</g>`;
  }

  const svgSegments = [];
  if (sliceEntries.length === 1) {
    const s = sliceEntries[0];
    const shapeHtml = `<circle class="donut-segment" data-donut-key="${esc(s.key)}" cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${s.color}" stroke-width="${strokeWidth}" pointer-events="stroke" aria-hidden="true" />`;
    svgSegments.push(wrapDonutSlice(s, shapeHtml));
  } else {
    let angle = -Math.PI / 2;
    for (const s of sliceEntries) {
      const frac = Math.max(0, Math.min(1, s.value / total));
      const sweep = frac * 2 * Math.PI;
      const d = buildDonutArcPath(cx, cy, r, angle, sweep);
      const shapeHtml = `<path class="donut-segment" data-donut-key="${esc(s.key)}" d="${d}" fill="none" stroke="${s.color}" stroke-width="${strokeWidth}" stroke-linecap="butt" pointer-events="stroke" aria-hidden="true" />`;
      svgSegments.push(wrapDonutSlice(s, shapeHtml));
      angle += sweep;
    }
  }

  const legendClass =
    sliceEntries.length > 6
      ? "donut-legend donut-legend--multi"
      : "donut-legend";
  const legendItemsHtml = sliceEntries
    .map((s) => {
      const ariaLabel = `${s.label}: ${s.valText} (${s.pctText})`;
      const ariaDescAttr = s.description
        ? ` aria-description="${esc(s.description)}"`
        : "";
      const inner = `<span class="donut-swatch" style="background:${s.color}" aria-hidden="true"></span><span class="donut-legend-label" title="${esc(s.label)}">${esc(s.label)}</span><span class="donut-legend-meta"><span class="donut-legend-val">${esc(s.valText)}</span><span class="donut-legend-pct">${esc(s.pctText)}</span></span>`;
      if (s.href) {
        return `<li class="donut-legend-item"><a class="donut-legend-target donut-legend-link" data-donut-key="${esc(s.key)}" href="${esc(s.href)}" aria-label="${esc(ariaLabel)}"${ariaDescAttr}>${inner}</a></li>`;
      }
      return `<li class="donut-legend-item"><button type="button" class="donut-legend-target" data-donut-key="${esc(s.key)}" aria-label="${esc(ariaLabel)}"${ariaDescAttr}>${inner}</button></li>`;
    })
    .join("");

  el.innerHTML = `
        <figure class="donut-figure" aria-label="${esc(config.ariaLabel || "")}">
          ${warningHtml}
          <div class="donut-layout">
            <div class="donut-wrap">
              <svg class="donut-svg" viewBox="0 0 248 248" role="group" aria-label="${esc(config.ariaLabel || "")}">
                <circle class="donut-track" cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="var(--surface-subtle)" stroke-width="${strokeWidth}" aria-hidden="true" />
                ${svgSegments.join("")}
              </svg>
              <div class="donut-center" aria-hidden="true">
                <span class="donut-total">${fmt(total)}</span>
                <span class="donut-total-label">${esc(config.totalLabel || "")}</span>
              </div>
            </div>
            <ul class="${legendClass}" aria-label="Legenda: ${esc(config.ariaLabel || "")}">
              ${legendItemsHtml}
            </ul>
          </div>
        </figure>
      `;

  const figure =
    typeof el.querySelector === "function"
      ? el.querySelector(".donut-figure")
      : null;
  const segments =
    typeof el.querySelectorAll === "function"
      ? [...el.querySelectorAll(".donut-segment")]
      : [];
  const targets =
    typeof el.querySelectorAll === "function"
      ? [...el.querySelectorAll(".donut-slice-target")]
      : [];
  const legendTargets =
    typeof el.querySelectorAll === "function"
      ? [...el.querySelectorAll(".donut-legend-target")]
      : [];
  if (!figure) return;

  const segByKey = new Map();
  for (const seg of segments) {
    const k = seg.getAttribute("data-donut-key");
    if (k !== null) segByKey.set(k, seg);
  }
  const targetByKey = new Map();
  for (const t of targets) {
    const k = t.getAttribute("data-donut-key");
    if (k !== null) targetByKey.set(k, t);
  }
  const legendByKey = new Map();
  for (const lt of legendTargets) {
    const k = lt.getAttribute("data-donut-key");
    if (k !== null) legendByKey.set(k, lt);
  }

  let hoveredKey = null;
  let hoveredAnchorEl = null;
  let hoveredCoords = null;
  let focusedKey = null;
  let focusedAnchorEl = null;
  let dismissedByEscape = false;
  let activeKey = null;
  let activeDescribedEl = null;

  function clearActiveClasses() {
    if (activeDescribedEl) {
      activeDescribedEl.removeAttribute("aria-describedby");
      activeDescribedEl = null;
    }
    if (activeKey === null) return;
    const prevSeg = segByKey.get(activeKey);
    const prevTarget = targetByKey.get(activeKey);
    const prevLegend = legendByKey.get(activeKey);
    if (prevSeg) prevSeg.classList.remove("is-active");
    if (prevTarget) prevTarget.classList.remove("is-active");
    if (prevLegend) prevLegend.classList.remove("is-active");
  }

  function setActive(nextKey, anchorEl, clientX, clientY) {
    const resolved =
      nextKey !== null && sliceByKey.has(nextKey) ? nextKey : null;
    if (resolved === null) {
      clearActiveClasses();
      activeKey = null;
      figure.classList.remove("has-active");
      hideDonutTooltip(el);
      return;
    }
    if (resolved !== activeKey) {
      clearActiveClasses();
      activeKey = resolved;
      figure.classList.add("has-active");
      const nextSeg = segByKey.get(activeKey);
      const nextTarget = targetByKey.get(activeKey);
      const nextLegend = legendByKey.get(activeKey);
      if (nextSeg) nextSeg.classList.add("is-active");
      if (nextTarget) nextTarget.classList.add("is-active");
      if (nextLegend) nextLegend.classList.add("is-active");
    }
    const activeTarget = anchorEl || targetByKey.get(activeKey);
    if (activeDescribedEl && activeDescribedEl !== activeTarget) {
      activeDescribedEl.removeAttribute("aria-describedby");
    }
    if (activeTarget) {
      activeTarget.setAttribute("aria-describedby", "donut-tooltip");
      activeDescribedEl = activeTarget;
    }
    showDonutTooltip(
      el,
      sliceByKey.get(activeKey),
      activeTarget,
      clientX,
      clientY,
    );
  }

  function finishHoverClear() {
    if (donutTooltipHovered) return;
    donutTargetHovered = false;
    hoveredKey = null;
    hoveredAnchorEl = null;
    hoveredCoords = null;
    if (focusedKey !== null && !dismissedByEscape) {
      setActive(focusedKey, focusedAnchorEl || targetByKey.get(focusedKey));
    } else {
      setActive(null);
    }
  }

  function bindInteractiveTarget(targetEl) {
    const k = targetEl.getAttribute("data-donut-key");
    if (k === null) return;
    const slice = sliceByKey.get(k);
    targetEl.addEventListener("mouseenter", (e) => {
      donutTargetHovered = true;
      hoveredKey = k;
      hoveredAnchorEl = targetEl;
      hoveredCoords = { x: e && e.clientX, y: e && e.clientY };
      dismissedByEscape = false;
      setActive(k, targetEl, hoveredCoords.x, hoveredCoords.y);
    });
    targetEl.addEventListener("mousemove", (e) => {
      if (hoveredKey === k && activeKey === k && activeDonutOwner === el) {
        hoveredCoords = { x: e && e.clientX, y: e && e.clientY };
        positionFloatingTooltip(
          document.getElementById("donut-tooltip"),
          targetEl,
          hoveredCoords.x,
          hoveredCoords.y,
        );
      }
    });
    targetEl.addEventListener("mouseleave", (e) => {
      if (hoveredKey === k) {
        donutTargetHovered = false;
        if (!shouldKeepDonutHoverOpen(e, hoveredCoords)) {
          finishHoverClear();
        }
      }
    });
    targetEl.addEventListener("focus", () => {
      focusedKey = k;
      focusedAnchorEl = targetEl;
      dismissedByEscape = false;
      setActive(k, targetEl);
    });
    targetEl.addEventListener("blur", () => {
      if (focusedKey === k) {
        focusedKey = null;
        focusedAnchorEl = null;
        dismissedByEscape = false;
      }
      if (hoveredKey !== null) {
        setActive(
          hoveredKey,
          hoveredAnchorEl || targetByKey.get(hoveredKey),
          hoveredCoords && hoveredCoords.x,
          hoveredCoords && hoveredCoords.y,
        );
      } else {
        setActive(null);
      }
    });
    targetEl.addEventListener(
      "touchstart",
      () => {
        dismissedByEscape = false;
        setActive(k, targetEl);
      },
      { passive: true },
    );
    targetEl.addEventListener("click", (e) => {
      if (slice && slice.href) {
        if (
          e &&
          (e.defaultPrevented ||
            (typeof e.button === "number" && e.button !== 0) ||
            e.metaKey ||
            e.ctrlKey ||
            e.shiftKey ||
            e.altKey)
        ) {
          return;
        }
        clearAllDonutTooltips(false);
        pendingFocusFindingsHeading = true;
        if (e && typeof e.preventDefault === "function") e.preventDefault();
        navigateRoute(slice.href);
      } else {
        dismissedByEscape = false;
        setActive(k, targetEl);
      }
    });
    targetEl.addEventListener("keydown", (e) => {
      if (e && e.key === "Escape") {
        if (typeof e.preventDefault === "function") e.preventDefault();
        const ctrl = donutControllers.get(el);
        if (ctrl) ctrl.clear(true);
      }
    });
  }

  for (const targetEl of targets) {
    bindInteractiveTarget(targetEl);
  }
  for (const legendEl of legendTargets) {
    bindInteractiveTarget(legendEl);
  }

  figure.addEventListener("mouseleave", (e) => {
    if (hoveredKey !== null) {
      donutTargetHovered = false;
      if (!shouldKeepDonutHoverOpen(e, hoveredCoords)) {
        finishHoverClear();
      }
    }
  });

  donutControllers.set(el, {
    hasHover() {
      return hoveredKey !== null;
    },
    getHoverOrigin() {
      return hoveredCoords;
    },
    onHoverExit() {
      finishHoverClear();
    },
    clear(fromEscape) {
      donutTargetHovered = false;
      hoveredKey = null;
      hoveredAnchorEl = null;
      hoveredCoords = null;
      if (fromEscape && focusedKey !== null) {
        dismissedByEscape = true;
      } else {
        focusedKey = null;
        focusedAnchorEl = null;
        dismissedByEscape = false;
      }
      setActive(null);
    },
  });
}

const CAT_DONUT_COLOR_BY_ID = {
  formatacao_artigo_lc95: "var(--cat-1)",
  clausula_revogacao_generica: "var(--cat-2)",
  salto_numeracao_inciso: "var(--cat-3)",
  inciso_duplicado: "var(--cat-4)",
  remissao_norma_revogada: "var(--cat-5)",
  salto_numeracao_artigo: "var(--cat-6)",
  paragrafo_unico_numerado: "var(--cat-7)",
  numeral_extenso_divergente: "var(--cat-8)",
  paragrafo_unico_com_numerado: "var(--cat-9)",
  alinea_duplicada: "var(--cat-10)",
  salto_numeracao_alinea: "var(--cat-11)",
  numeracao_duplicada: "var(--cat-12)",
  publicacao_anterior_sancao: "var(--cat-13)",
  salto_numeracao_paragrafo: "var(--cat-14)",
  paragrafo_duplicado: "var(--cat-15)",
  remissao_futura: "var(--cat-16)",
  data_impossivel: "var(--cat-17)",
  revogacao_duplicada: "var(--cat-18)",
  hierarquia_normativa: "var(--cat-19)",
  quorum_insuficiente: "var(--cat-20)",
  credito_adicional_soma_incorreta: "var(--cat-21)",
  remissao_artigo_inexistente: "var(--cat-22)",
  remissao_artigo_revogado: "var(--cat-23)",
  multa_faixa_invertida: "var(--cat-24)",
  multa_faixas_incompativeis: "var(--cat-25)",
  prazo_vencido_na_publicacao: "var(--cat-26)",
  palavra_repetida: "var(--cat-27)",
  vigencia_anterior_sancao: "var(--cat-28)",
  colisao_normativa_simultanea: "var(--cat-29)",
  vinculacao_salario_minimo: "var(--cat-30)",
  credito_adicional_sem_fonte_ou_ilimitado: "var(--cat-31)",
  delegacao_decreto_reserva_legal: "var(--cat-32)",
  anexo_normativo_ausente: "var(--cat-33)",
  comando_alterador_divergente: "var(--cat-34)",
  despesa_pessoal_periodo_eleitoral_lrf: "var(--cat-35)",
  anterioridade_e_irretroatividade_tributaria: "var(--cat-36)",
};

function categoryColor(cat) {
  const key = String(cat || "");
  if (Object.prototype.hasOwnProperty.call(CAT_DONUT_COLOR_BY_ID, key)) {
    return CAT_DONUT_COLOR_BY_ID[key];
  }
  let h = 2166136261;
  for (let i = 0; i < key.length; i += 1) {
    h ^= key.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  const hue = (h >>> 0) % 360;
  return `hsl(${hue} 52% var(--cat-fallback-l))`;
}

function renderCatChart() {
  const counts = {};
  for (const r of rows) {
    if (r.categoria) counts[r.categoria] = (counts[r.categoria] || 0) + 1;
  }
  const entries = Object.entries(counts).sort(
    (a, b) =>
      b[1] - a[1] || catLabel(a[0]).localeCompare(catLabel(b[0]), "pt-BR"),
  );
  const total = rows.length;
  const metaEl = document.getElementById("cat-meta");
  if (metaEl) {
    metaEl.textContent =
      entries.length === 1
        ? "1 categoria"
        : `${fmt(entries.length)} categorias`;
  }

  const slices = entries.map(([cat, n]) => ({
    key: cat,
    label: catLabel(cat),
    value: n,
    color: categoryColor(cat),
    href: buildFindingsUrl({ cat }),
    description: catDesc(cat),
  }));

  renderDonutChart(document.getElementById("cat-chart"), {
    ariaLabel: "Distribuição de achados por categoria",
    total,
    totalLabel: total === 1 ? "achado" : "achados",
    slices,
    emptyMessage: "Nenhum achado registrado.",
  });
}

let yearChartBound = false;
let activeTooltipGroup = null;

function buildYearTimelineData() {
  const achadosByYear = {};
  for (const r of rows) {
    const y = Number(r.ano);
    if (Number.isInteger(y) && y > 0) {
      achadosByYear[y] = (achadosByYear[y] || 0) + 1;
    }
  }

  const rawLaws = resumo.normas_por_ano;
  const lawsByYear = {};
  let hasLawsSeries = false;
  if (rawLaws && typeof rawLaws === "object" && !Array.isArray(rawLaws)) {
    for (const [k, v] of Object.entries(rawLaws)) {
      const y = Number(k);
      const n = Number(v);
      if (Number.isInteger(y) && y > 0 && Number.isFinite(n) && n >= 0) {
        lawsByYear[y] = n;
        hasLawsSeries = true;
      }
    }
  }

  const yearSet = new Set([
    ...Object.keys(achadosByYear).map(Number),
    ...(hasLawsSeries ? Object.keys(lawsByYear).map(Number) : []),
  ]);
  const years = [...yearSet]
    .filter((y) => Number.isInteger(y) && y > 0)
    .sort((a, b) => a - b);
  const points = years.map((y) => ({
    year: y,
    leis: hasLawsSeries ? lawsByYear[y] || 0 : null,
    achados: achadosByYear[y] || 0,
  }));
  return { years, hasLawsSeries, points };
}

function integerAxisTicks(maxVal) {
  const hi = Math.max(1, Math.ceil(maxVal));
  if (hi <= 4) {
    return { axisMax: hi, ticks: Array.from({ length: hi + 1 }, (_, i) => i) };
  }
  const rawStep = hi / 4;
  const pow = Math.pow(10, Math.floor(Math.log10(rawStep)));
  const norm = rawStep / pow;
  const nice = norm <= 1 ? 1 : norm <= 2 ? 2 : norm <= 5 ? 5 : 10;
  const step = Math.max(1, Math.ceil(nice * pow));
  const axisMax = Math.ceil(hi / step) * step;
  const ticks = [];
  for (let v = 0; v <= axisMax; v += step) ticks.push(v);
  return { axisMax, ticks };
}

function formatYearTooltip(point, hasLawsSeries) {
  const filterable = point.achados > 0;
  const leisText = hasLawsSeries
    ? point.leis.toLocaleString("pt-BR")
    : "Indisponível";
  const achadosText = point.achados.toLocaleString("pt-BR");
  const ratioText =
    hasLawsSeries && point.leis > 0
      ? (point.achados / point.leis).toLocaleString("pt-BR", {
          minimumFractionDigits: 2,
          maximumFractionDigits: 2,
        })
      : null;
  const note = filterable
    ? "Clique ou pressione Enter para ver achados"
    : "Sem achados neste ano";
  const ratioHtml =
    ratioText !== null
      ? `<div class="chart-tooltip-row"><span class="chart-tooltip-label">Achados por lei publicada</span><span class="chart-tooltip-val">${esc(ratioText)}</span></div>`
      : "";
  const html = `
        <div class="chart-tooltip-head">
          <span>${point.year}</span>
        </div>
        <div class="chart-tooltip-row">
          <span class="chart-tooltip-label"><span class="chart-legend-swatch ${hasLawsSeries ? "is-hatched" : ""}" style="background-color:${hasLawsSeries ? "var(--chart-secondary)" : "var(--text-muted)"}"></span>Leis publicadas</span>
          <span class="chart-tooltip-val">${esc(leisText)}</span>
        </div>
        <div class="chart-tooltip-row">
          <span class="chart-tooltip-label"><span class="chart-legend-swatch" style="background:var(--accent)"></span>Achados</span>
          <span class="chart-tooltip-val">${esc(achadosText)}</span>
        </div>
        ${ratioHtml}
        <div class="chart-tooltip-note">${esc(note)}</div>
      `;
  const ariaParts = [
    `${point.year}`,
    `Leis publicadas: ${leisText}`,
    `Achados: ${achadosText}`,
  ];
  if (ratioText !== null)
    ariaParts.push(`Achados por lei publicada: ${ratioText}`);
  if (!filterable) ariaParts.push("Sem achados para filtrar");
  return {
    year: point.year,
    leisText,
    achadosText,
    ratioText,
    filterable,
    html,
    ariaLabel: ariaParts.join(". "),
  };
}

function hideYearTooltip() {
  const tip = document.getElementById("year-tooltip");
  if (tip) tip.hidden = true;
  if (activeTooltipGroup && activeTooltipGroup.classList) {
    activeTooltipGroup.classList.remove("is-hovered");
  }
  activeTooltipGroup = null;
}

function positionYearTooltip(groupEl, clientX, clientY) {
  positionFloatingTooltip(
    document.getElementById("year-tooltip"),
    groupEl,
    clientX,
    clientY,
  );
}

function showYearTooltip(point, hasLawsSeries, groupEl, clientX, clientY) {
  const tip = document.getElementById("year-tooltip");
  if (!tip) return;
  if (
    activeTooltipGroup &&
    activeTooltipGroup !== groupEl &&
    activeTooltipGroup.classList
  ) {
    activeTooltipGroup.classList.remove("is-hovered");
  }
  activeTooltipGroup = groupEl || null;
  if (activeTooltipGroup && activeTooltipGroup.classList) {
    activeTooltipGroup.classList.add("is-hovered");
  }
  const info = formatYearTooltip(point, hasLawsSeries);
  tip.innerHTML = info.html;
  tip.hidden = false;
  positionYearTooltip(groupEl, clientX, clientY);
}

function openYearFindings(year, achados) {
  if (achados <= 0) return false;
  hideYearTooltip();
  pendingFocusFindingsHeading = true;
  navigateRoute(buildFindingsUrl({ ano: year }));
  return true;
}

function renderYearChart() {
  const svg = document.getElementById("year-chart");
  const metaEl = document.getElementById("year-meta");
  const legendEl = document.getElementById("year-legend");
  if (!svg) return;

  const activeEl = document.activeElement;
  const focusedYear =
    activeEl &&
    activeEl.dataset &&
    activeEl.dataset.ano &&
    typeof svg.contains === "function" &&
    svg.contains(activeEl)
      ? Number(activeEl.dataset.ano)
      : 0;

  const { years, hasLawsSeries, points } = buildYearTimelineData();
  if (legendEl) {
    const lawsLegend = hasLawsSeries
      ? `<span class="chart-legend-item"><span class="chart-legend-swatch is-hatched" style="background-color:var(--chart-secondary)"></span>Leis publicadas</span>`
      : `<span class="chart-legend-item is-unavailable"><span class="chart-legend-swatch" style="background:var(--text-muted)"></span>Leis publicadas (indisponível)</span>`;
    legendEl.innerHTML = `${lawsLegend}<span class="chart-legend-item"><span class="chart-legend-swatch" style="background:var(--accent)"></span>Achados</span>`;
  }

  hideYearTooltip();
  if (!years.length) {
    if (metaEl) metaEl.textContent = "";
    svg.setAttribute("viewBox", "0 0 480 184");
    svg.innerHTML = `<text class="year-axis-label" x="240" y="92" text-anchor="middle" dominant-baseline="middle" font-size="12.5">Sem dados por ano</text>`;
    return;
  }

  if (metaEl) {
    metaEl.textContent =
      years.length === 1
        ? String(years[0])
        : `${years[0]}–${years[years.length - 1]}`;
  }

  const svgRect =
    typeof svg.getBoundingClientRect === "function"
      ? svg.getBoundingClientRect()
      : {};
  const parent = svg.parentElement || {};
  const W = Math.max(
    360,
    Math.round(svgRect.width || parent.clientWidth || 560),
  );
  const H = Math.max(
    184,
    Math.round(svgRect.height || parent.clientHeight || 184),
  );

  const maxVal = Math.max(
    ...points.map((p) => Math.max(p.achados, hasLawsSeries ? p.leis : 0)),
    1,
  );
  const { axisMax, ticks } = integerAxisTicks(maxVal);
  const padL = Math.max(36, axisMax.toLocaleString("pt-BR").length * 7 + 12);
  const padR = 10;
  const padT = 12;
  const padB = 24;
  const innerW = W - padL - padR;
  const innerH = H - padT - padB;
  const step = innerW / points.length;
  const labelEvery = Math.max(
    1,
    Math.ceil(points.length / Math.max(6, Math.floor(innerW / 54))),
  );

  const parts = [
    `<defs><pattern id="laws-hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" fill="var(--chart-secondary)" /><line x1="0" y1="0" x2="0" y2="5" stroke="var(--surface)" stroke-width="1.4" /></pattern></defs>`,
  ];
  for (const val of ticks) {
    const y = padT + innerH - (val / axisMax) * innerH;
    parts.push(
      `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="${val === 0 ? "var(--border-strong)" : "var(--border)"}" />`,
    );
    parts.push(
      `<text class="year-axis-label" x="${padL - 6}" y="${(y + 3).toFixed(1)}" text-anchor="end">${val.toLocaleString("pt-BR")}</text>`,
    );
  }

  const pairGap = step >= 10 ? 1.5 : 0.5;
  const groupPad = Math.max(1, Math.min(6, step * 0.14));
  const availW = Math.max(2, step - groupPad * 2);
  const groupedBarW = Math.max(1.5, Math.min(18, (availW - pairGap) / 2));
  const singleBarW = Math.max(3, Math.min(24, step - 3));
  const focusIdx = Math.max(
    0,
    points.findIndex((p) => p.year === focusedYear),
  );

  points.forEach((p, i) => {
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
    groupParts.push(
      `<rect class="year-hit" x="${slotX.toFixed(1)}" y="${padT}" width="${step.toFixed(1)}" height="${innerH.toFixed(1)}" rx="3" />`,
    );

    if (hasLawsSeries) {
      const pairW = groupedBarW * 2 + pairGap;
      const pairX = slotX + (step - pairW) / 2;
      if (p.leis > 0) {
        const hL = Math.max(2, (p.leis / axisMax) * innerH);
        const topL = padT + innerH - hL;
        groupParts.push(
          `<rect class="year-bar year-bar-laws" x="${pairX.toFixed(1)}" y="${topL.toFixed(1)}" width="${groupedBarW.toFixed(1)}" height="${hL.toFixed(1)}" rx="1.5" fill="url(#laws-hatch)" />`,
        );
      }
      if (p.achados > 0) {
        const hA = Math.max(2, (p.achados / axisMax) * innerH);
        const topA = padT + innerH - hA;
        groupParts.push(
          `<rect class="year-bar year-bar-achados" x="${(pairX + groupedBarW + pairGap).toFixed(1)}" y="${topA.toFixed(1)}" width="${groupedBarW.toFixed(1)}" height="${hA.toFixed(1)}" rx="1.5" fill="var(--accent)" />`,
        );
      }
    } else if (p.achados > 0) {
      const hA = Math.max(2, (p.achados / axisMax) * innerH);
      const topA = padT + innerH - hA;
      const barX = slotX + (step - singleBarW) / 2;
      groupParts.push(
        `<rect class="year-bar year-bar-achados" x="${barX.toFixed(1)}" y="${topA.toFixed(1)}" width="${singleBarW.toFixed(1)}" height="${hA.toFixed(1)}" rx="1.5" fill="var(--accent)" />`,
      );
    }

    parts.push(
      `<g class="${cls}" data-ano="${p.year}" data-index="${i}" tabindex="${tabIdx}"${roleAttr} aria-label="${esc(info.ariaLabel)}">${groupParts.join("")}</g>`,
    );

    const showLabel =
      i === points.length - 1 ||
      (i % labelEvery === 0 &&
        points.length - 1 - i >= Math.ceil(labelEvery * 0.6));
    if (showLabel) {
      parts.push(
        `<text class="year-axis-label" x="${(slotX + step / 2).toFixed(1)}" y="${H - 6}" text-anchor="middle">${p.year}</text>`,
      );
    }
  });

  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.innerHTML = parts.join("");

  const groups = Array.from(svg.querySelectorAll(".year-group"));
  function setRovingFocus(nextIdx) {
    if (!groups.length) return;
    const clamped = Math.max(0, Math.min(groups.length - 1, nextIdx));
    groups.forEach((g, idx) =>
      g.setAttribute("tabindex", idx === clamped ? "0" : "-1"),
    );
    const target = groups[clamped];
    if (target && typeof target.focus === "function") target.focus();
    showYearTooltip(points[clamped], hasLawsSeries, target);
  }

  groups.forEach((group, i) => {
    const point = points[i];
    group.addEventListener("mouseenter", (e) =>
      showYearTooltip(point, hasLawsSeries, group, e.clientX, e.clientY),
    );
    group.addEventListener("mousemove", (e) =>
      showYearTooltip(point, hasLawsSeries, group, e.clientX, e.clientY),
    );
    group.addEventListener("focus", () => {
      groups.forEach((g, idx) =>
        g.setAttribute("tabindex", idx === i ? "0" : "-1"),
      );
      showYearTooltip(point, hasLawsSeries, group);
    });
    group.addEventListener("blur", (e) => {
      const next = e && e.relatedTarget;
      if (
        !next ||
        (typeof svg.contains === "function" && !svg.contains(next))
      ) {
        hideYearTooltip();
      }
    });
    group.addEventListener(
      "touchstart",
      () => showYearTooltip(point, hasLawsSeries, group),
      { passive: true },
    );
    group.addEventListener("click", () => {
      if (point.achados > 0) {
        openYearFindings(point.year, point.achados);
      } else {
        showYearTooltip(point, hasLawsSeries, group);
      }
    });
    group.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        if (typeof e.preventDefault === "function") e.preventDefault();
        if (point.achados > 0) {
          openYearFindings(point.year, point.achados);
        } else {
          showYearTooltip(point, hasLawsSeries, group);
        }
      } else if (e.key === "ArrowLeft") {
        if (typeof e.preventDefault === "function") e.preventDefault();
        setRovingFocus(i - 1);
      } else if (e.key === "ArrowRight") {
        if (typeof e.preventDefault === "function") e.preventDefault();
        setRovingFocus(i + 1);
      } else if (e.key === "Home") {
        if (typeof e.preventDefault === "function") e.preventDefault();
        setRovingFocus(0);
      } else if (e.key === "End") {
        if (typeof e.preventDefault === "function") e.preventDefault();
        setRovingFocus(groups.length - 1);
      } else if (e.key === "Escape") {
        if (typeof e.preventDefault === "function") e.preventDefault();
        hideYearTooltip();
      }
    });
  });

  if (focusedYear > 0) {
    const nextIdx = points.findIndex((p) => p.year === focusedYear);
    if (nextIdx >= 0 && groups[nextIdx]) {
      groups.forEach((g, idx) =>
        g.setAttribute("tabindex", idx === nextIdx ? "0" : "-1"),
      );
      if (typeof groups[nextIdx].focus === "function") groups[nextIdx].focus();
    }
  }

  if (!yearChartBound) {
    yearChartBound = true;
    svg.addEventListener("mouseleave", () => hideYearTooltip());
    window.addEventListener("scroll", () => hideYearTooltip(), {
      passive: true,
    });
    document.addEventListener("pointerdown", (e) => {
      const target = e && e.target;
      if (
        !target ||
        (typeof svg.contains === "function" && !svg.contains(target))
      ) {
        hideYearTooltip();
      }
    });
  }
}

function renderExtractionChart() {
  const total = Number(resumo.normas_no_catalogo || 0);
  const comTexto = Number(resumo.normas_com_texto || 0);
  const ext =
    resumo.extracao && typeof resumo.extracao === "object"
      ? resumo.extracao
      : {};
  const metaEl = document.getElementById("extraction-meta");
  const chartEl = document.getElementById("extraction-chart");

  if (!Number.isFinite(total) || total <= 0) {
    if (metaEl) metaEl.textContent = "Sem dados";
    renderDonutChart(chartEl, {
      ariaLabel: "Extração de texto no catálogo",
      total: 0,
      totalLabel: "normas",
      slices: [],
      emptyMessage: "Sem dados de extração no catálogo.",
    });
    return;
  }

  const cachedNone = Number(ext.cached_none || 0);
  const rawNone = Number(ext.none || 0);
  const semTexto = cachedNone + rawNone;
  const placeholder = Number(ext.placeholder || 0);
  const noPdf = Number(ext.no_pdf || 0);
  const hasNoPdfSemUrl =
    ext.no_pdf_sem_url !== undefined && ext.no_pdf_sem_url !== null;
  const semUrl = hasNoPdfSemUrl ? Number(ext.no_pdf_sem_url) : 0;
  const absentPdfLabel =
    ext.skip_download === false
      ? "PDF indisponível no SAPL"
      : "PDF ausente localmente";

  const hasInvalidTotals =
    !Number.isFinite(comTexto) || comTexto < 0 || comTexto > total;
  const hasInvalidParts =
    !Number.isFinite(cachedNone) ||
    cachedNone < 0 ||
    !Number.isFinite(rawNone) ||
    rawNone < 0 ||
    !Number.isFinite(placeholder) ||
    placeholder < 0 ||
    !Number.isFinite(noPdf) ||
    noPdf < 0 ||
    (hasNoPdfSemUrl &&
      (!Number.isFinite(semUrl) || semUrl < 0 || noPdf < semUrl));

  const downloadFalhou = hasInvalidParts
    ? 0
    : hasNoPdfSemUrl
      ? noPdf - semUrl
      : noPdf;
  const knownSum = comTexto + semTexto + downloadFalhou + placeholder + semUrl;
  const overrunsTotal = knownSum > total;

  if (hasInvalidTotals) {
    if (metaEl) metaEl.textContent = "Dados inconsistentes";
    renderDonutChart(chartEl, {
      ariaLabel: "Extração de texto no catálogo",
      total: 0,
      totalLabel: "normas",
      slices: [],
      warning: "Totais de extração inconsistentes no artefato.",
      emptyMessage: "Detalhamento de extração indisponível.",
    });
    return;
  }

  const faltam = Math.max(0, total - comTexto);
  if (metaEl) {
    metaEl.textContent = `${fmt(comTexto)} / ${fmt(total)} (${fmt(faltam)} sem texto)`;
  }

  if (hasInvalidParts || overrunsTotal) {
    renderDonutChart(chartEl, {
      ariaLabel: "Extração de texto no catálogo",
      total,
      totalLabel: total === 1 ? "norma" : "normas",
      slices: [
        { label: "Texto extraído", value: comTexto, color: "var(--pos)" },
        { label: "Sem texto extraído", value: faltam, color: "var(--neg)" },
      ],
      warning:
        "Detalhamento dos motivos de falha inconsistente no artefato; exibindo apenas totais reconciliados.",
    });
    return;
  }

  const slices = hasNoPdfSemUrl
    ? [
        { label: "Texto extraído", value: comTexto, color: "var(--pos)" },
        {
          label: "PDF sem texto / ilegível",
          value: semTexto,
          color: "var(--neg)",
        },
        {
          label: absentPdfLabel,
          value: downloadFalhou,
          color: "var(--chart-4)",
        },
        {
          label: "Stub de migração",
          value: placeholder,
          color: "var(--chart-3)",
        },
        {
          label: "Sem link de PDF",
          value: semUrl,
          color: "var(--chart-muted)",
        },
      ]
    : [
        { label: "Texto extraído", value: comTexto, color: "var(--pos)" },
        {
          label: "PDF sem texto / ilegível",
          value: semTexto,
          color: "var(--neg)",
        },
        { label: "Sem PDF disponível", value: noPdf, color: "var(--chart-4)" },
        {
          label: "Stub de migração",
          value: placeholder,
          color: "var(--chart-3)",
        },
      ];
  const residual = total - knownSum;
  if (residual > 0) {
    slices.push({
      label: "Sem texto (motivo não informado)",
      value: residual,
      color: "var(--chart-5)",
    });
  }

  renderDonutChart(chartEl, {
    ariaLabel: "Extração de texto no catálogo",
    total,
    totalLabel: total === 1 ? "norma" : "normas",
    slices,
    emptyMessage: "Sem dados de extração no catálogo.",
  });
}

function formatIsoDatePtBr(iso) {
  if (typeof iso !== "string") return "";
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso.trim());
  return m ? `${m[3]}/${m[2]}/${m[1]}` : iso;
}

function formatLegislatureYears(item) {
  const startMatch =
    typeof item.data_inicio === "string"
      ? /^(\d{4})-/.exec(item.data_inicio.trim())
      : null;
  const endMatch =
    typeof item.data_fim === "string"
      ? /^(\d{4})-/.exec(item.data_fim.trim())
      : null;
  if (startMatch && endMatch) {
    return `${startMatch[1]}-${endMatch[1]}`;
  }
  return item.rotulo || `${item.numero}ª Legislatura`;
}

function formatLegislatureMayors(item) {
  if (!item || !Array.isArray(item.prefeitos)) return "";
  return item.prefeitos
    .map((name) => (typeof name === "string" ? name.trim() : ""))
    .filter(Boolean)
    .join(", ");
}

function formatTextCoverage(comTexto, total) {
  const catN = Number(total || 0);
  if (catN <= 0) return "—";
  const txtN = Number(comTexto || 0);
  const pct = ((txtN / catN) * 100).toLocaleString("pt-BR", {
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  });
  return `${fmt(txtN)} / ${fmt(catN)} (${pct}%)`;
}

function hasLegislatureData(legData) {
  return Boolean(
    legData &&
    typeof legData === "object" &&
    Array.isArray(legData.legislaturas) &&
    legData.legislaturas.length > 0,
  );
}

function rankLegislatures(legData) {
  if (!hasLegislatureData(legData)) return [];
  return [...legData.legislaturas].sort(
    (a, b) =>
      Number(b.achados || 0) - Number(a.achados || 0) ||
      Number(b.numero || 0) - Number(a.numero || 0),
  );
}

function sortLegislaturesDesc(legData) {
  if (!hasLegislatureData(legData)) return [];
  return [...legData.legislaturas].sort(
    (a, b) =>
      Number(b.numero || 0) - Number(a.numero || 0) ||
      String(b.data_inicio || "").localeCompare(String(a.data_inicio || "")),
  );
}

function renderLegislatureSourceHtml(legData) {
  const parts = [];
  const sourceLinks = [];
  const fonte = legData.fonte || {};
  if (fonte.url) {
    sourceLinks.push(
      `<a href="${esc(fonte.url)}" target="_blank" rel="noopener noreferrer">SAPL (legislaturas oficiais)</a>`,
    );
  }
  const fontePrefeitos = legData.fonte_prefeitos || {};
  if (fontePrefeitos.url) {
    sourceLinks.push(
      `<a href="${esc(fontePrefeitos.url)}" target="_blank" rel="noopener noreferrer">Prefeitura (galeria de prefeitos)</a>`,
    );
  }
  if (sourceLinks.length) {
    const label = sourceLinks.length > 1 ? "Fontes" : "Fonte";
    parts.push(`<span>${label}: ${sourceLinks.join(" · ")}</span>`);
  }
  if (legData.dados_ate) {
    parts.push(
      `<span>Dados até ${esc(formatIsoDatePtBr(legData.dados_ate))}</span>`,
    );
  }
  if (
    Array.isArray(legData.overrides_aplicados) &&
    legData.overrides_aplicados.length
  ) {
    const normas = legData.overrides_aplicados
      .map((o) => o.norma)
      .filter(Boolean)
      .join(", ");
    if (normas) {
      parts.push(`<span>Ajuste documental de data: ${esc(normas)}</span>`);
    }
  }
  return parts.join("");
}

function renderHomeLegislatures() {
  const panel = document.getElementById("home-legislature-panel");
  if (!panel) return;
  const legData = resumo.achados_por_legislatura;
  if (!hasLegislatureData(legData)) {
    panel.hidden = true;
    return;
  }
  panel.hidden = false;

  const ranked = rankLegislatures(legData);
  const topRows = ranked.slice(0, 3);
  const maxCount = topRows.reduce(
    (m, item) => Math.max(m, Number(item.achados || 0)),
    0,
  );

  const metaEl = document.getElementById("home-legislature-meta");
  if (metaEl)
    metaEl.textContent = `Top ${topRows.length} de ${ranked.length} legislaturas`;

  const chartEl = document.getElementById("home-legislature-chart");
  if (chartEl) {
    chartEl.innerHTML = topRows
      .map((item) => {
        const count = Number(item.achados || 0);
        const widthPct =
          maxCount > 0 && count > 0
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
                <span class="legislature-bar-term">${esc(years)}</span>
                ${mayors ? `<span class="legislature-bar-mayor">${esc(mayors)}</span>` : ""}
                ${badgeHtml}
              </div>
              <span class="legislature-bar-count">${fmt(count)}</span>
              <div class="legislature-bar-track" aria-hidden="true">
                <div class="legislature-bar-fill" style="width:${widthPct}%"></div>
              </div>
            </li>
          `;
      })
      .join("");
  }

  const sourceEl = document.getElementById("home-legislature-source");
  if (sourceEl) {
    sourceEl.innerHTML = renderLegislatureSourceHtml(legData);
  }
}

function renderLegislatures() {
  const panel = document.getElementById("legislature-panel");
  if (!panel) return;
  const legData = resumo.achados_por_legislatura;
  if (!hasLegislatureData(legData)) {
    panel.hidden = true;
    return;
  }
  panel.hidden = false;

  const sorted = sortLegislaturesDesc(legData);
  const unid = legData.periodo_nao_identificado;
  const includeUnid = Boolean(
    unid &&
    (Number(unid.normas_catalogo || 0) > 0 || Number(unid.achados || 0) > 0),
  );
  const allRows = includeUnid
    ? [...sorted, { ...unid, _unidentified: true }]
    : sorted;
  const maxCount = allRows.reduce(
    (m, item) => Math.max(m, Number(item.achados || 0)),
    0,
  );

  const metaEl = document.getElementById("legislature-meta");
  if (metaEl) {
    const legLabel =
      sorted.length === 1
        ? "1 legislatura"
        : `${fmt(sorted.length)} legislaturas`;
    metaEl.textContent = includeUnid
      ? `${legLabel} + período não identificado`
      : legLabel;
  }

  const chartEl = document.getElementById("legislature-chart");
  if (chartEl) {
    chartEl.innerHTML = allRows
      .map((item) => {
        const isUnid = Boolean(item._unidentified);
        const count = Number(item.achados || 0);
        const widthPct =
          maxCount > 0 && count > 0
            ? ((count / maxCount) * 100).toFixed(2)
            : "0";
        const term = isUnid
          ? item.rotulo || "Período não identificado"
          : formatLegislatureYears(item);
        const mayors = !isUnid ? formatLegislatureMayors(item) : "";
        const badgeHtml =
          !isUnid && item.em_andamento
            ? `<span class="badge muted">Em andamento</span>`
            : "";
        const catCount = Number(item.normas_catalogo || 0);
        const coverageText =
          catCount > 0
            ? `Com texto extraído: ${formatTextCoverage(item.normas_com_texto, catCount)}`
            : "Cobertura indisponível";
        const affectedCount = Number(item.normas_afetadas || 0);
        const affectedText =
          affectedCount === 1
            ? "1 norma afetada"
            : `${fmt(affectedCount)} normas afetadas`;
        const innerHtml = `
            <div class="legislature-bar-head">
              <span class="legislature-bar-term">${esc(term)}</span>
              ${mayors ? `<span class="legislature-bar-mayor">${esc(mayors)}</span>` : ""}
              ${badgeHtml}
            </div>
            <span class="legislature-bar-count">${fmt(count)}</span>
            <div class="legislature-bar-track" aria-hidden="true">
              <div class="legislature-bar-fill" style="width:${widthPct}%"></div>
            </div>
            <div class="legislature-bar-meta">
              <span>${esc(coverageText)}</span>
              <span>${esc(affectedText)}</span>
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
        ) {
          const href = buildFindingsUrl({ leg: legNum });
          return `<li class="legislature-bar-item"><a class="legislature-bar-link" href="${esc(href)}">${innerHtml}</a></li>`;
        }
        return `<li class="legislature-bar-item${isUnid ? " is-unidentified" : ""}">${innerHtml}</li>`;
      })
      .join("");
  }

  const sourceEl = document.getElementById("legislature-source");
  if (sourceEl) {
    sourceEl.innerHTML = renderLegislatureSourceHtml(legData);
  }
}

function rowMatchesLegislature(r, legNum) {
  if (!legNum) return true;
  return Number.isInteger(r.legislatura) && r.legislatura === legNum;
}

function filteredRows() {
  const q = state.q.trim().toLowerCase();
  return rows.filter((r) => {
    if (state.sev && catSev(r.categoria) !== state.sev) return false;
    if (state.cat && r.categoria !== state.cat) return false;
    if (state.leg && !rowMatchesLegislature(r, state.leg)) return false;
    if (state.tipo && r.tipo !== state.tipo) return false;
    if (state.ano && r.ano !== state.ano) return false;
    if (state.lei && r.origin_law_id !== state.lei) return false;
    if (q) {
      const evHay = (r.evidencias || [])
        .map(
          (ev) =>
            `${ev.trecho_exato} ${ev.snapshot} ${ev.sha256} ${ev.ponteiro_json}`,
        )
        .join(" ");
      const hay =
        `${r.id} ${r.norma_origem} ${r.norma_alvo} ${r.detalhe} ${r.trecho} ${r.teorema} ${r.extracao} ${evHay}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
}

function renderGlossary() {
  const el = document.getElementById("glossary");
  if (!el) return;
  const counts = {};
  for (const r of rows) counts[r.categoria] = (counts[r.categoria] || 0) + 1;
  const entries = Object.entries(counts).sort((a, b) => b[1] - a[1]);
  const metaEl = document.getElementById("glossary-count");
  if (metaEl) {
    metaEl.textContent = entries.length
      ? `${fmt(entries.length)} ${entries.length === 1 ? "categoria" : "categorias"} · `
      : "";
  }
  if (!entries.length) {
    el.innerHTML = `<p class="glossary-empty">Nenhuma categoria registrada na auditoria atual.</p>`;
    return;
  }
  el.innerHTML = `<dl class="glossary-list">${entries
    .map(
      ([cat]) => `
        <div class="glossary-item">
          <dt class="glossary-term">${esc(catLabel(cat))}</dt>
          <dd class="glossary-desc">${esc(catDesc(cat))}</dd>
        </div>
      `,
    )
    .join("")}</dl>`;
}

function syncFindingsQueryUrl() {
  const current = currentFullLocationStr();
  const hasAnyFilter = !!(
    state.lei > 0 ||
    state.sev ||
    state.cat ||
    state.leg > 0 ||
    state.tipo ||
    state.ano > 0 ||
    state.q.trim() ||
    state.sort
  );
  if (
    activeView !== "findings" &&
    !hasAnyFilter &&
    !isFindingsDeepLinkHref(current)
  ) {
    return;
  }
  const target = buildFindingsUrl(currentListFilters());
  if (current !== target) {
    replaceRouteUrl(target);
  }
}

function renderFilterBar() {
  const bar = document.getElementById("active-filters");
  const chips = [];
  if (state.lei)
    chips.push([
      "lei",
      `Norma: ${originLawLabels.get(state.lei) || `#${state.lei}`}`,
    ]);
  if (state.sev) chips.push(["sev", `Severidade: ${sevLabel(state.sev)}`]);
  if (state.cat) chips.push(["cat", `Categoria: ${catLabel(state.cat)}`]);
  if (state.leg) {
    const legItem = legislatureByNum.get(state.leg);
    const legLabel = legItem
      ? formatLegislatureYears(legItem)
      : `${state.leg}ª Legislatura`;
    chips.push(["leg", `Legislatura: ${legLabel}`]);
  }
  if (state.tipo)
    chips.push(["tipo", `Tipo: ${TIPO_LABELS[state.tipo] || state.tipo}`]);
  if (state.ano) chips.push(["ano", `Ano: ${state.ano}`]);
  if (state.q.trim()) chips.push(["q", `Busca: "${state.q.trim()}"`]);

  if (!chips.length) {
    bar.style.display = "none";
    bar.innerHTML = "";
    return;
  }
  bar.style.display = "flex";
  bar.innerHTML =
    chips
      .map(
        ([k, label]) =>
          `<span class="chip">${esc(label)} <button type="button" data-clear="${k}" aria-label="Remover filtro ${esc(label)}">×</button></span>`,
      )
      .join("") +
    `<button class="btn-ghost" id="clear-all" type="button" style="margin-left:auto">Limpar</button>`;

  bar.querySelectorAll("button[data-clear]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const k = btn.dataset.clear;
      if (k === "ano") state.ano = 0;
      else if (k === "lei") state.lei = 0;
      else if (k === "leg") state.leg = 0;
      else state[k] = "";
      syncFindingsQueryUrl();
      state.page = 1;
      render();
    });
  });
  document.getElementById("clear-all").addEventListener("click", () => {
    state.q = "";
    state.sev = "";
    state.cat = "";
    state.leg = 0;
    state.tipo = "";
    state.ano = 0;
    state.lei = 0;
    state.page = 1;
    syncFindingsQueryUrl();
    render();
  });
}

function isSameNormTarget(r, origId, targId) {
  if (origId > 0 && targId > 0) return origId === targId;
  if (origId > 0 || targId > 0) return false;
  if (r.norma_alvo !== r.norma_origem) return false;
  const uOrig = String(r.url_origem || "").trim();
  const uTarg = String(r.url_alvo || "").trim();
  return !uOrig || !uTarg || uOrig === uTarg;
}

function getRowOriginId(r) {
  const rawOrigId =
    r.origin_link_id != null ? r.origin_link_id : r.origin_law_id;
  return Number.isSafeInteger(rawOrigId) && rawOrigId > 0 ? rawOrigId : 0;
}

function getRowTargetId(r) {
  return Number.isSafeInteger(r.target_link_id) && r.target_link_id > 0
    ? r.target_link_id
    : 0;
}

function compareNaturalId(a, b) {
  const sa = String(a ?? "");
  const sb = String(b ?? "");
  if (sa === sb) return 0;
  const cmp = sa.localeCompare(sb, "pt-BR", { numeric: true });
  if (cmp !== 0) return cmp;
  return sa < sb ? -1 : 1;
}

function compareFindingTieBreak(a, b) {
  const idCmp = compareNaturalId(a && a.id, b && b.id);
  if (idCmp !== 0) return idCmp;
  return (rowInputOrder.get(a) ?? 0) - (rowInputOrder.get(b) ?? 0);
}

function parseFindingOriginNorm(row) {
  const label = String((row && row.norma_origem) || "").trim();
  const m = /^([A-Z]+)\s+(.+?)\/(\d{4})$/.exec(label);
  if (!m) return null;
  const tipo = m[1];
  const rawNum = m[2].trim();
  const year = Number(m[3]);
  if (!rawNum || !Number.isInteger(year) || year <= 0) return null;
  return { tipo, num: parseLawNumber(rawNum), year };
}

function parseFindingYear(row) {
  const y = Number(row && row.ano);
  return Number.isInteger(y) && y > 0 ? y : 0;
}

function compareFindings(a, b, key, dir) {
  const mult = dir === "desc" ? -1 : 1;
  if (key === "sev") {
    const sa = SEVERITY_RANK[catSev(a && a.categoria)] || 0;
    const sb = SEVERITY_RANK[catSev(b && b.categoria)] || 0;
    if (sa !== sb) return (sa - sb) * mult;
  } else if (key === "norma") {
    const na = parseFindingOriginNorm(a);
    const nb = parseFindingOriginNorm(b);
    if (!na && !nb) return compareFindingTieBreak(a, b);
    if (!na) return 1;
    if (!nb) return -1;
    let cmp = na.tipo < nb.tipo ? -1 : na.tipo > nb.tipo ? 1 : 0;
    if (cmp === 0) cmp = na.num - nb.num;
    if (cmp === 0) cmp = na.year - nb.year;
    if (cmp !== 0) return cmp * mult;
  } else if (key === "ano") {
    const ya = parseFindingYear(a);
    const yb = parseFindingYear(b);
    if (!ya && !yb) return compareFindingTieBreak(a, b);
    if (!ya) return 1;
    if (!yb) return -1;
    if (ya !== yb) return (ya - yb) * mult;
  } else if (key === "cat") {
    const ca = String(catLabel(a && a.categoria) || "").trim();
    const cb = String(catLabel(b && b.categoria) || "").trim();
    if (!ca && !cb) return compareFindingTieBreak(a, b);
    if (!ca) return 1;
    if (!cb) return -1;
    const cmp = ca.localeCompare(cb, "pt-BR");
    if (cmp !== 0) return cmp * mult;
  }
  return compareFindingTieBreak(a, b);
}

function findingRowKey(row) {
  const rowIdx = rowInputOrder.get(row);
  return rowIdx != null ? `${row.id}:${rowIdx}` : String(row.id || "");
}

function toggleFindingDetail(rowKey, restoreFocus = false) {
  if (!rowKey) return;
  if (expandedFindingKeys.has(rowKey)) {
    expandedFindingKeys.delete(rowKey);
  } else {
    expandedFindingKeys.add(rowKey);
  }
  renderTable();
  if (restoreFocus) {
    const tbodyEl = document.getElementById("tbody");
    if (tbodyEl && typeof tbodyEl.querySelectorAll === "function") {
      for (const btn of tbodyEl.querySelectorAll("button[data-toggle-detail]")) {
        const k =
          (btn.dataset && btn.dataset.toggleDetail) ||
          (typeof btn.getAttribute === "function"
            ? btn.getAttribute("data-toggle-detail")
            : "");
        if (k === rowKey && typeof btn.focus === "function") {
          btn.focus();
          break;
        }
      }
    }
  }
}

function renderTable() {
  const list = filteredRows();
  if (FINDINGS_SORT_DEFAULTS.has(state.sort)) {
    list.sort((a, b) => compareFindings(a, b, state.sort, state.dir));
  }
  const { slice } = paginateList(list, state, {
    info: "page-info",
    prev: "prev-btn",
    next: "next-btn",
  });

  document.getElementById("match-count").textContent =
    `${list.length.toLocaleString("pt-BR")} / ${rows.length.toLocaleString("pt-BR")}`;

  const tbody = document.getElementById("tbody");
  if (!rows.length) {
    tbody.innerHTML = `<tr><td colspan="4" class="empty">Nenhum achado registrado na auditoria atual.</td></tr>`;
  } else if (!slice.length) {
    tbody.innerHTML = `<tr><td colspan="4" class="empty">Nenhum achado encontrado com esses filtros.</td></tr>`;
  } else {
    tbody.innerHTML = slice
      .map((r) => {
        const origId = getRowOriginId(r);
        const sev = catSev(r.categoria);
        const normLabel = r.norma_origem || "—";
        const detailText = r.detalhe || "";
        const catDescText = catDesc(r.categoria) || "";
        const rowIdx = rowInputOrder.get(r);
        const rowKey = findingRowKey(r);
        const isExpanded = expandedFindingKeys.has(rowKey);
        const detailRowId = `finding-detail-${rowIdx != null ? rowIdx : String(r.id || "").replace(/[^a-zA-Z0-9_-]/g, "_")}`;
        const popupAriaLabel = `${normLabel} (${r.id})`;
        const idCell = `<td class="finding-id-cell"><span class="finding-id num" title="${esc(r.id)}">${esc(r.id)}</span></td>`;
        const catCell = `<td class="finding-cat-cell"><span class="tag finding-cat" title="${esc(catDescText)}"><span class="sev-dot sev-${sev}" aria-hidden="true"></span><span class="sev-label sev-text-${sev}">${esc(sevLabel(sev))}</span><span class="tag-sep" aria-hidden="true">·</span><span class="finding-cat-name">${esc(catLabel(r.categoria))}</span></span></td>`;
        const summaryCell = `<td class="finding-summary-cell"><button type="button" class="finding-detail-toggle" data-toggle-detail="${esc(rowKey)}" aria-expanded="${isExpanded ? "true" : "false"}" aria-controls="${esc(detailRowId)}"><span class="finding-summary" title="${esc(detailText)}">${esc(detailText)}</span></button></td>`;
        const detailRow = isExpanded
          ? `<tr class="finding-detail-row" id="${esc(detailRowId)}" data-detail-for="${esc(rowKey)}"><td colspan="4"><div class="finding-detail-panel"><p class="finding-detail-text">${esc(detailText)}</p>${catDescText ? `<p class="finding-detail-meta">${esc(catDescText)}</p>` : ""}</div></td></tr>`
          : "";
        const expandedCls = isExpanded ? " is-expanded" : "";
        if (DATA.catalog_count > 0 && origId > 0) {
          const href = auditNormHref(origId, r.id);
          const url = String(r.url_origem || "").trim();
          const saplAttr = url ? ` data-sapl-url="${esc(url)}"` : "";
          return `<tr class="finding-row${expandedCls}" data-row-key="${esc(rowKey)}" data-open-id="${origId}" data-finding-id="${esc(r.id)}"${saplAttr}>${idCell}<td class="finding-norm-cell"><a class="finding-row-link finding-norm num" href="${esc(href)}" data-open-id="${origId}" data-finding-id="${esc(r.id)}"${saplAttr} title="${esc(normLabel)}" aria-label="${esc(popupAriaLabel)}">${esc(normLabel)}</a></td>${catCell}${summaryCell}</tr>${detailRow}`;
        }
        const rowIdxAttr = rowIdx != null ? ` data-row-index="${rowIdx}"` : "";
        return `<tr class="finding-row${expandedCls}" data-row-key="${esc(rowKey)}" data-finding-only="${esc(r.id)}"${rowIdxAttr}>${idCell}<td class="finding-norm-cell"><button type="button" class="finding-row-link finding-norm num" data-finding-only="${esc(r.id)}"${rowIdxAttr} title="${esc(normLabel)}" aria-label="${esc(popupAriaLabel)}">${esc(normLabel)}</button></td>${catCell}${summaryCell}</tr>${detailRow}`;
      })
      .join("");
  }
}

function renderAuditCharts() {
  renderCatChart();
  renderYearChart();
  renderExtractionChart();
  renderLegislatures();
}

function render() {
  syncAuditControls();
  renderFilterBar();
  renderTable();
}

let activeView = "home";
let pendingFocusFindingsHeading = false;

renderStats();
initAuditFilters();
renderHomeLegislatures();
renderAuditCharts();
renderGlossary();
render();
window.addEventListener("resize", () => {
  if (activeView === "audit") {
    renderYearChart();
  }
});

const auditSevSelect = document.getElementById("audit-sev");
if (auditSevSelect) {
  auditSevSelect.addEventListener("change", (e) => {
    state.sev = e.target.value;
    state.page = 1;
    syncFindingsQueryUrl();
    render();
  });
}
const auditCatSelect = document.getElementById("audit-cat");
if (auditCatSelect) {
  auditCatSelect.addEventListener("change", (e) => {
    state.cat = e.target.value;
    state.page = 1;
    syncFindingsQueryUrl();
    render();
  });
}
const auditLegSelect = document.getElementById("audit-leg");
if (auditLegSelect) {
  auditLegSelect.addEventListener("change", (e) => {
    state.leg = Number(e.target.value) || 0;
    state.page = 1;
    syncFindingsQueryUrl();
    render();
  });
}
const auditTipoSelect = document.getElementById("audit-tipo");
if (auditTipoSelect) {
  auditTipoSelect.addEventListener("change", (e) => {
    state.tipo = e.target.value;
    state.page = 1;
    syncFindingsQueryUrl();
    render();
  });
}
const auditAnoSelect = document.getElementById("audit-ano");
if (auditAnoSelect) {
  auditAnoSelect.addEventListener("change", (e) => {
    state.ano = Number(e.target.value) || 0;
    state.page = 1;
    syncFindingsQueryUrl();
    render();
  });
}
function setFindingsSort(sort, dir) {
  navigateRoute(buildFindingsUrl({ ...currentListFilters(), sort, dir }));
}
const auditSortSelect = document.getElementById("audit-sort");
if (auditSortSelect) {
  auditSortSelect.addEventListener("change", (e) => {
    const val = String(e.target.value || "");
    if (!val) {
      setFindingsSort("", "");
      return;
    }
    const [key, dir] = val.split(":");
    if (FINDINGS_SORT_DEFAULTS.has(key)) {
      setFindingsSort(key, dir);
    } else {
      setFindingsSort("", "");
    }
  });
}
for (const [key, defaultDir] of FINDINGS_SORT_DEFAULTS) {
  const btn = document.getElementById(`audit-sort-${key}`);
  if (!btn) continue;
  btn.addEventListener("click", () => {
    const nextDir =
      state.sort === key
        ? state.dir === "asc"
          ? "desc"
          : "asc"
        : defaultDir;
    setFindingsSort(key, nextDir);
  });
}

const searchInput = document.getElementById("q");
searchInput.addEventListener("input", (e) => {
  state.q = e.target.value;
  state.page = 1;
  syncFindingsQueryUrl();
  renderFilterBar();
  renderTable();
});
document.getElementById("prev-btn").addEventListener("click", () => {
  if (state.page > 1) {
    state.page--;
    renderTable();
  }
});
document.getElementById("next-btn").addEventListener("click", () => {
  state.page++;
  renderTable();
});

// --- Catálogo de leis + busca full-text em shards ---
const STOPWORDS = new Set([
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
]);
const catState = {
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
};
const shardCache = new Map();
const txtCache = new Map();

function setCatalogBusy(busy) {
  const el = document.getElementById("catalog-results");
  if (el) el.setAttribute("aria-busy", busy ? "true" : "false");
}

function renderTableSkeleton(message, rowCount = 4) {
  const widths = [
    ["72%", "70%", "88%", "68%", "72%", "64%", "45%"],
    ["64%", "70%", "74%", "62%", "66%", "58%", "40%"],
    ["78%", "70%", "92%", "64%", "70%", "62%", "48%"],
    ["68%", "70%", "80%", "66%", "68%", "60%", "42%"],
  ];
  const rowsHtml = Array.from({ length: rowCount }, (_, i) => {
    const w = widths[i % widths.length];
    return `<tr class="skeleton-row" aria-hidden="true">${w.map((pct) => `<td><span class="skeleton-line" style="width:${pct}"></span></td>`).join("")}</tr>`;
  }).join("");
  return `<tr><td colspan="7" class="skeleton-status">${esc(message)}</td></tr>${rowsHtml}`;
}

function renderModalSkeleton(message) {
  return (
    `<div class="skeleton-status" style="text-align:left;padding:0 0 10px">${esc(message)}</div>` +
    `<span class="skeleton-line" style="width:92%;margin-bottom:8px" aria-hidden="true"></span>` +
    `<span class="skeleton-line" style="width:78%;margin-bottom:8px" aria-hidden="true"></span>` +
    `<span class="skeleton-line" style="width:85%" aria-hidden="true"></span>`
  );
}

function normAscii(s) {
  return String(s || "")
    .toLowerCase()
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "");
}
function tokenizeQuery(q) {
  const matches = normAscii(q).match(/[a-z0-9]{3,}/g) || [];
  return [
    ...new Set(matches.filter((t) => !STOPWORDS.has(t) && t.length <= 32)),
  ];
}
function fnv1a32(tok) {
  let h = 2166136261 >>> 0;
  for (let i = 0; i < tok.length; i++) {
    h ^= tok.charCodeAt(i) & 0xff;
    h = Math.imul(h, 16777619) >>> 0;
  }
  return h >>> 0;
}
async function fetchShard(idx) {
  if (shardCache.has(idx)) return shardCache.get(idx);
  const hex = idx.toString(16).padStart(2, "0");
  const rawUrl =
    typeof SITE_ASSETS.search[hex] === "string" ? SITE_ASSETS.search[hex] : "";
  const url = resolveSiteAssetUrl(rawUrl);
  if (!url) {
    throw new Error(`Índice de busca indisponível (${hex})`);
  }
  const p = fetch(url)
    .then((r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return r.json();
    })
    .catch((err) => {
      shardCache.delete(idx);
      throw err;
    });
  shardCache.set(idx, p);
  return p;
}
let catalogPromise = null;
function loadCatalog() {
  if (catState.laws) return Promise.resolve(catState.laws);
  if (catalogPromise) return catalogPromise;
  catState.loading = true;
  if (activeView === "catalog") {
    setCatalogBusy(true);
    document.getElementById("law-tbody").innerHTML = renderTableSkeleton(
      "Carregando catálogo de leis...",
    );
  }
  catalogPromise = (async () => {
    try {
      const url = resolveSiteAssetUrl(SITE_ASSETS.laws);
      if (!url) throw new Error("Catálogo indisponível");
      const res = await fetch(url);
      if (!res.ok) throw new Error(res.statusText || `HTTP ${res.status}`);
      const laws = await res.json();
      catState.laws = laws;
      catalogLawsById.clear();
      for (const l of laws) catalogLawsById.set(l.id, l);
      const years = [...new Set(laws.map((l) => l.y).filter(Boolean))].sort(
        (a, b) => b - a,
      );
      const sel = document.getElementById("law-ano");
      sel.innerHTML =
        `<option value="0">Todos os anos</option>` +
        years.map((y) => `<option value="${y}">${y}</option>`).join("");
      const topicCounts = {};
      for (const l of laws) {
        const k = l.c || "outros";
        topicCounts[k] = (topicCounts[k] || 0) + 1;
      }
      const topicKeys = Object.keys(topicCounts).sort(
        (a, b) => topicCounts[b] - topicCounts[a],
      );
      const temaSel = document.getElementById("law-tema");
      temaSel.innerHTML =
        `<option value="">Todos os temas</option>` +
        topicKeys
          .map(
            (k) =>
              `<option value="${esc(k)}">${esc(topicLabel(k))} (${fmt(topicCounts[k])})</option>`,
          )
          .join("");
      return laws;
    } catch (err) {
      if (activeView === "catalog") {
        setCatalogBusy(false);
        document.getElementById("law-tbody").innerHTML =
          `<tr><td colspan="7" class="empty">Não foi possível carregar laws.json.</td></tr>`;
      }
      throw err;
    } finally {
      catState.loading = false;
      catalogPromise = null;
      if (catState.laws && activeView === "catalog") {
        renderCatalog();
      } else if (!catState.ftBusy) {
        setCatalogBusy(false);
      }
    }
  })();
  return catalogPromise;
}
let ftReqSeq = 0;
let ftTimer = null;
async function runFullTextSearch(rawQ, expectedSeq) {
  const seq = typeof expectedSeq === "number" ? expectedSeq : ++ftReqSeq;
  const tokens = tokenizeQuery(rawQ);
  catState.ftTokens = tokens;
  if (!tokens.length) {
    if (seq !== ftReqSeq) return;
    catState.ftIds = null;
    catState.ftBusy = false;
    catState.ftError = false;
    renderCatalog();
    return;
  }
  catState.ftBusy = true;
  catState.ftError = false;
  renderCatalog();
  const shardIds = [...new Set(tokens.map((t) => fnv1a32(t) & 63))];
  let loaded;
  try {
    loaded = await Promise.all(shardIds.map(fetchShard));
  } catch (_err) {
    if (seq !== ftReqSeq) return;
    catState.ftIds = null;
    catState.ftBusy = false;
    catState.ftError = true;
    renderCatalog();
    return;
  }
  if (seq !== ftReqSeq) return;
  const byShard = new Map(shardIds.map((id, i) => [id, loaded[i]]));
  let acc = null;
  for (const tok of tokens) {
    const shard = byShard.get(fnv1a32(tok) & 63) || {};
    const hits = shard[tok] || [];
    if (acc === null) {
      acc = new Set(hits);
    } else {
      const next = new Set();
      for (const id of hits) if (acc.has(id)) next.add(id);
      acc = next;
    }
    if (acc.size === 0) break;
  }
  catState.ftIds = acc || new Set();
  catState.ftBusy = false;
  catState.ftError = false;
  renderCatalog();
}
function filteredLaws() {
  if (!catState.laws) return [];
  const qRaw = normAscii(catState.q.trim());
  return catState.laws.filter((l) => {
    if (catState.tema && (l.c || "outros") !== catState.tema) return false;
    if (catState.tipo && l.t !== catState.tipo) return false;
    if (catState.ano && l.y !== catState.ano) return false;
    if (catState.status === "vigente" && l.r) return false;
    if (catState.status === "revogada" && !l.r) return false;
    if (catState.status === "achados" && l.f === 0) return false;
    if (catState.status === "sem_texto" && l.x === 1) return false;
    if (catState.qualidade && qualityBand(l) !== catState.qualidade)
      return false;
    if (qRaw) {
      const metaHit = normAscii(`${l.t} ${l.n}/${l.y} ${l.e}`).includes(qRaw);
      const ftHit = catState.ftIds ? catState.ftIds.has(l.id) : false;
      if (!metaHit && !ftHit) return false;
    }
    return true;
  });
}
function parseLawNumber(n) {
  const digits = String(n ?? "").replace(/[^0-9]/g, "");
  return digits ? Number(digits) : 0;
}
function isoDateOrEmpty(d) {
  const s = String(d ?? "").trim();
  return /^\d{4}-\d{2}-\d{2}$/.test(s) ? s : "";
}
function compareCatalogLaws(a, b, key, dir) {
  const mult = dir === "desc" ? -1 : 1;
  if (key === "norma") {
    const ta = String(a.t || "");
    const tb = String(b.t || "");
    let cmp = ta < tb ? -1 : ta > tb ? 1 : 0;
    if (cmp === 0) cmp = parseLawNumber(a.n) - parseLawNumber(b.n);
    if (cmp === 0) cmp = (Number(a.y) || 0) - (Number(b.y) || 0);
    if (cmp !== 0) return cmp * mult;
  } else if (key === "data") {
    const da = isoDateOrEmpty(a.d);
    const db = isoDateOrEmpty(b.d);
    if (!da && !db) return (Number(a.id) || 0) - (Number(b.id) || 0);
    if (!da) return 1;
    if (!db) return -1;
    if (da !== db) return (da < db ? -1 : 1) * mult;
  } else if (key === "ia") {
    const sa = aiScoreValue(a);
    const sb = aiScoreValue(b);
    if (sa === null && sb === null)
      return (Number(a.id) || 0) - (Number(b.id) || 0);
    if (sa === null) return 1;
    if (sb === null) return -1;
    if (sa !== sb) return (sa - sb) * mult;
  } else if (key === "achados") {
    const cmp = (Number(a.f) || 0) - (Number(b.f) || 0);
    if (cmp !== 0) return cmp * mult;
  }
  return (Number(a.id) || 0) - (Number(b.id) || 0);
}
function syncCatalogSortControls() {
  const sel = document.getElementById("law-sort");
  const expectedVal = catState.sort ? `${catState.sort}:${catState.dir}` : "";
  if (sel && sel.value !== expectedVal) {
    sel.value = expectedVal;
  }
  for (const key of CATALOG_SORT_DEFAULTS.keys()) {
    const th = document.getElementById(`cat-th-${key}`);
    if (!th) continue;
    th.setAttribute(
      "aria-sort",
      catState.sort === key
        ? catState.dir === "asc"
          ? "ascending"
          : "descending"
        : "none",
    );
  }
}
function renderCatalog() {
  if (!catState.laws) return;
  const list = filteredLaws();
  if (CATALOG_SORT_DEFAULTS.has(catState.sort)) {
    list.sort((a, b) => compareCatalogLaws(a, b, catState.sort, catState.dir));
  }
  const total = list.length;
  const { slice } = paginateList(list, catState, {
    info: "law-page-info",
    prev: "law-prev-btn",
    next: "law-next-btn",
  });
  const statusSuffix = catState.ftBusy
    ? " · buscando no texto integral..."
    : catState.ftError
      ? " · busca no texto indisponível"
      : "";
  setCatalogBusy(catState.loading || catState.ftBusy);
  const countText =
    total === catState.laws.length
      ? `${fmt(total)} leis`
      : `${fmt(total)} / ${fmt(catState.laws.length)} leis`;
  document.getElementById("cat-law-meta").textContent =
    `${countText}${statusSuffix}`;
  const tbody = document.getElementById("law-tbody");
  if (!slice.length) {
    if (catState.ftBusy) {
      tbody.innerHTML = renderTableSkeleton(
        "Buscando no texto integral das leis...",
        3,
      );
    } else {
      tbody.innerHTML = `<tr><td colspan="7" class="empty">Nenhuma lei encontrada com esses filtros.</td></tr>`;
    }
  } else {
    tbody.innerHTML = slice
      .map((l) => {
        const label = `${l.t} ${l.n}/${l.y}`;
        const statusHtml = l.r
          ? `<span class="badge rev" title="Revogada por ${esc(l.r)}">Revogada</span>`
          : `<span class="badge ok">Em vigor</span>`;
        const qualHtml = qualityBadgeHtml(l);
        const aiHtml = aiBadgeHtml(l);
        const achHtml =
          l.f > 0
            ? `<a class="badge-btn" href="${esc(auditLawHref(l.id))}">${l.f}</a>`
            : `<span style="color:var(--text-muted)">0</span>`;
        return `
            <tr class="law-row" data-open-id="${l.id}">
              <td class="norma">
                <a class="catalog-law-link" href="${esc(l.u || "#")}" data-open-id="${l.id}">${esc(label)}</a>
              </td>
              <td class="num" style="white-space:nowrap">${esc(l.d || String(l.y))}</td>
              <td>
                <div>${esc(l.e || "(sem ementa)")}</div>
                <div style="margin-top:3px"><span class="badge muted">${esc(topicLabel(l.c))}</span></div>
              </td>
              <td>${statusHtml}</td>
              <td>${qualHtml}</td>
              <td>${aiHtml}</td>
              <td class="r">${achHtml}</td>
            </tr>`;
      })
      .join("");
  }
}

const catalogSearchInput = document.getElementById("law-q");
if (catalogSearchInput) {
  catalogSearchInput.addEventListener("input", (e) => {
    clearTimeout(ftTimer);
    const seq = ++ftReqSeq;
    catState.q = e.target.value;
    catState.page = 1;
    catState.ftIds = null;
    catState.ftError = false;
    const tokens = tokenizeQuery(catState.q);
    catState.ftTokens = tokens;
    if (!tokens.length) {
      catState.ftBusy = false;
      renderCatalog();
      return;
    }
    catState.ftBusy = true;
    renderCatalog();
    ftTimer = setTimeout(() => runFullTextSearch(catState.q, seq), 180);
  });
}

function findRowForButton(btn) {
  const idxRaw =
    (btn.dataset && btn.dataset.rowIndex) ||
    (typeof btn.getAttribute === "function"
      ? btn.getAttribute("data-row-index")
      : "");
  if (idxRaw !== "" && idxRaw != null && /^\d+$/.test(String(idxRaw))) {
    const idx = Number(idxRaw);
    if (idx >= 0 && idx < rows.length) return rows[idx];
  }
  const fid =
    (btn.dataset && btn.dataset.findingOnly) ||
    (typeof btn.getAttribute === "function"
      ? btn.getAttribute("data-finding-only")
      : "");
  return fid ? rowsById.get(fid) || null : null;
}

function onLawLinkClick(e) {
  if (
    e.defaultPrevented ||
    e.button !== 0 ||
    e.metaKey ||
    e.ctrlKey ||
    e.shiftKey ||
    e.altKey
  )
    return;
  const fromCatalog = e.currentTarget.id === "law-tbody";
  if (!fromCatalog && e.currentTarget.id === "tbody") {
    const toggleBtn =
      e.target && typeof e.target.closest === "function"
        ? e.target.closest("button[data-toggle-detail]")
        : null;
    if (toggleBtn && e.currentTarget.contains(toggleBtn)) {
      e.preventDefault();
      const rowKey =
        (toggleBtn.dataset && toggleBtn.dataset.toggleDetail) ||
        (typeof toggleBtn.getAttribute === "function"
          ? toggleBtn.getAttribute("data-toggle-detail")
          : "") ||
        "";
      toggleFindingDetail(rowKey, true);
      return;
    }
  }
  const findingOnlyBtn =
    e.target && typeof e.target.closest === "function"
      ? e.target.closest("button[data-finding-only]")
      : null;
  if (findingOnlyBtn && e.currentTarget.contains(findingOnlyBtn)) {
    e.preventDefault();
    const row = findRowForButton(findingOnlyBtn);
    if (row) openFindingOnlyModal(row, { opener: findingOnlyBtn });
    return;
  }
  const link =
    e.target && typeof e.target.closest === "function"
      ? e.target.closest("a[data-open-id]")
      : null;
  if (link && e.currentTarget.contains(link)) {
    const rawHref = link.getAttribute("href") || "";
    const evidenceKey =
      (link.dataset && link.dataset.evidenceKey) ||
      (typeof link.getAttribute === "function"
        ? link.getAttribute("data-evidence-key")
        : "") ||
      "";
    if (!fromCatalog && e.currentTarget.id !== "modal-sidebar")
      pendingModalOpener = link;
    if (!fromCatalog && isFindingsDeepLinkHref(rawHref)) {
      const targetUrl = resolveInternalRouteHref(rawHref);
      if (targetUrl) {
        e.preventDefault();
        navigateRoute(targetUrl);
        return;
      }
    }
    e.preventDefault();
    const id = Number(
      (link.dataset && link.dataset.openId) ||
        (typeof link.getAttribute === "function"
          ? link.getAttribute("data-open-id")
          : 0),
    );
    const findingId =
      (link.dataset && link.dataset.findingId) ||
      (typeof link.getAttribute === "function"
        ? link.getAttribute("data-finding-id")
        : "") ||
      "";
    const saplUrl =
      (link.dataset && link.dataset.saplUrl) ||
      (typeof link.getAttribute === "function"
        ? link.getAttribute("data-sapl-url")
        : "") ||
      "";
    openLawModal(id, {
      fromCatalog,
      findingId,
      evidenceKey,
      fallbackTitle: evidenceKey ? "" : link.textContent.trim(),
      fallbackUrl:
        saplUrl || (rawHref && !rawHref.startsWith("#") ? rawHref : ""),
    });
    return;
  }
  if (!fromCatalog && e.currentTarget.id !== "tbody") return;
  if (
    e.target &&
    typeof e.target.closest === "function" &&
    e.target.closest("a, button")
  )
    return;
  if (
    typeof window !== "undefined" &&
    typeof window.getSelection === "function" &&
    String(window.getSelection()).trim()
  )
    return;
  if (!fromCatalog) {
    const findingRow =
      e.target && typeof e.target.closest === "function"
        ? e.target.closest("tr.finding-row")
        : null;
    if (!findingRow || !e.currentTarget.contains(findingRow)) return;
    const rowKey =
      (findingRow.dataset && findingRow.dataset.rowKey) ||
      (typeof findingRow.getAttribute === "function"
        ? findingRow.getAttribute("data-row-key")
        : "") ||
      "";
    toggleFindingDetail(rowKey, false);
    return;
  }
  const row = e.target.closest("tr[data-open-id]");
  if (!row || !e.currentTarget.contains(row)) return;
  const rowLink =
    typeof row.querySelector === "function"
      ? row.querySelector("a[data-open-id]")
      : null;
  const rawHref = rowLink ? rowLink.getAttribute("href") || "" : "";
  openLawModal(Number(row.dataset.openId), {
    fromCatalog: true,
    fallbackTitle: rowLink ? rowLink.textContent.trim() : "",
    fallbackUrl: rawHref && !rawHref.startsWith("#") ? rawHref : "",
  });
}
const findingsListEl = document.getElementById("tbody");
findingsListEl.addEventListener("click", onLawLinkClick);
findingsListEl.addEventListener("keydown", (e) => {
  if (e.defaultPrevented) return;
  if (e.key !== " " && e.key !== "Spacebar") return;
  if (e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
  const link =
    e.target && typeof e.target.closest === "function"
      ? e.target.closest("a.finding-row-link[data-open-id]")
      : null;
  if (!link || !e.currentTarget.contains(link)) return;
  e.preventDefault();
  pendingModalOpener = link;
  const rawHref = link.getAttribute("href") || "";
  if (isFindingsDeepLinkHref(rawHref)) {
    const targetUrl = resolveInternalRouteHref(rawHref);
    if (targetUrl) {
      navigateRoute(targetUrl);
      return;
    }
  }
  const id = Number(
    (link.dataset && link.dataset.openId) ||
      (typeof link.getAttribute === "function"
        ? link.getAttribute("data-open-id")
        : 0),
  );
  const findingId =
    (link.dataset && link.dataset.findingId) ||
    (typeof link.getAttribute === "function"
      ? link.getAttribute("data-finding-id")
      : "") ||
    "";
  const saplUrl =
    (link.dataset && link.dataset.saplUrl) ||
    (typeof link.getAttribute === "function"
      ? link.getAttribute("data-sapl-url")
      : "") ||
    "";
  openLawModal(id, {
    fromCatalog: false,
    findingId,
    fallbackTitle: link.textContent.trim(),
    fallbackUrl: saplUrl,
  });
});
document.getElementById("law-tbody").addEventListener("click", onLawLinkClick);
const modalSidebarEl = document.getElementById("modal-sidebar");
if (modalSidebarEl) modalSidebarEl.addEventListener("click", onLawLinkClick);

function formatLineLabel(entry) {
  return entry.linha_inicio === entry.linha_fim
    ? `L${entry.linha_inicio}`
    : `L${entry.linha_inicio}-${entry.linha_fim}`;
}

async function sha256Hex(text) {
  if (
    typeof crypto === "undefined" ||
    !crypto ||
    !crypto.subtle ||
    typeof crypto.subtle.digest !== "function" ||
    typeof TextEncoder === "undefined"
  ) {
    return null;
  }
  try {
    const bytes = new TextEncoder().encode(text);
    const buf = await crypto.subtle.digest("SHA-256", bytes);
    return Array.from(new Uint8Array(buf), (b) =>
      b.toString(16).padStart(2, "0"),
    ).join("");
  } catch (_err) {
    return null;
  }
}

function mapCodePointOffsetsToUtf16(text, entries) {
  const needed = new Set();
  for (const e of entries) {
    needed.add(e.inicio);
    needed.add(e.fim);
  }
  const cpToU16 = new Map();
  if (needed.has(0)) cpToU16.set(0, 0);
  let cp = 0;
  let u16 = 0;
  while (u16 < text.length) {
    const code = text.charCodeAt(u16);
    const step =
      code >= 0xd800 && code <= 0xdbff && u16 + 1 < text.length
        ? text.charCodeAt(u16 + 1) >= 0xdc00 &&
          text.charCodeAt(u16 + 1) <= 0xdfff
          ? 2
          : 1
        : 1;
    u16 += step;
    cp += 1;
    if (needed.has(cp)) cpToU16.set(cp, u16);
  }
  return { codePointLength: cp, cpToU16 };
}

function findSearchRanges(text, tokens) {
  const ranges = [];
  if (!tokens || !tokens.length) return ranges;
  const pat = tokens
    .map((t) => t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"))
    .join("|");
  if (!pat) return ranges;
  const re = new RegExp(pat, "gi");
  let m;
  while ((m = re.exec(text)) !== null) {
    if (m[0].length === 0) {
      re.lastIndex++;
      continue;
    }
    ranges.push({ start: m.index, end: m.index + m[0].length });
  }
  return ranges;
}

function renderLawTextWithHighlights(
  body,
  text,
  verifiedEntries,
  searchRanges,
) {
  const firstMarkByKey = new Map();
  const marksByKey = new Map();
  if (!verifiedEntries.length && !searchRanges.length) {
    body.textContent = text;
    return { firstMarkByKey, marksByKey };
  }

  const startsByPos = new Map();
  const endsByPos = new Map();
  const searchDelta = new Map();
  const posSet = new Set([0, text.length]);

  for (const ev of verifiedEntries) {
    posSet.add(ev.start);
    posSet.add(ev.end);
    let sList = startsByPos.get(ev.start);
    if (!sList) {
      sList = [];
      startsByPos.set(ev.start, sList);
    }
    sList.push(ev);
    let eList = endsByPos.get(ev.end);
    if (!eList) {
      eList = [];
      endsByPos.set(ev.end, eList);
    }
    eList.push(ev);
  }
  for (const sr of searchRanges) {
    if (sr.start < 0 || sr.end > text.length || sr.start >= sr.end) continue;
    posSet.add(sr.start);
    posSet.add(sr.end);
    searchDelta.set(sr.start, (searchDelta.get(sr.start) || 0) + 1);
    searchDelta.set(sr.end, (searchDelta.get(sr.end) || 0) - 1);
  }

  const positions = Array.from(posSet).sort((a, b) => a - b);
  const activeEvs = new Set();
  let activeSearch = 0;
  const segments = [];

  for (let i = 0; i < positions.length; i++) {
    const pos = positions[i];
    const ending = endsByPos.get(pos);
    if (ending) {
      for (const ev of ending) activeEvs.delete(ev);
    }
    if (searchDelta.has(pos)) {
      activeSearch += searchDelta.get(pos);
    }
    const starting = startsByPos.get(pos);
    if (starting) {
      for (const ev of starting) activeEvs.add(ev);
    }
    if (i + 1 < positions.length) {
      const nextPos = positions[i + 1];
      if (nextPos > pos) {
        const evs = Array.from(activeEvs).sort((a, b) =>
          a.rowId < b.rowId
            ? -1
            : a.rowId > b.rowId
              ? 1
              : a.evIndex - b.evIndex,
        );
        const hasSearch = activeSearch > 0;
        const sig = (hasSearch ? "S|" : "N|") + evs.map((e) => e.key).join(",");
        const prev = segments.length ? segments[segments.length - 1] : null;
        if (prev && prev.sig === sig && prev.end === pos) {
          prev.end = nextPos;
        } else {
          segments.push({ start: pos, end: nextPos, evs, hasSearch, sig });
        }
      }
    }
  }

  body.textContent = "";
  const container =
    typeof document.createDocumentFragment === "function"
      ? document.createDocumentFragment()
      : body;

  for (const seg of segments) {
    const slice = text.slice(seg.start, seg.end);
    if (!seg.evs.length && !seg.hasSearch) {
      container.appendChild(document.createTextNode(slice));
      continue;
    }
    const mark = document.createElement("mark");
    mark.textContent = slice;
    const classes = ["law-mark"];
    if (seg.evs.length) classes.push("law-mark-finding");
    if (seg.hasSearch) classes.push("law-mark-search");
    mark.className = classes.join(" ");
    if (seg.evs.length) {
      const findingIds = [...new Set(seg.evs.map((e) => e.rowId))];
      const cats = [
        ...new Set(seg.evs.map((e) => e.categoria).filter(Boolean)),
      ];
      const evKeys = seg.evs.map((e) => e.key);
      mark.setAttribute("data-finding-ids", findingIds.join(","));
      mark.setAttribute("data-evidence-keys", evKeys.join(","));
      if (cats.length) mark.setAttribute("data-finding-cats", cats.join(","));
      const tip = seg.evs
        .map(
          (e) =>
            `${e.rowId} · ${catLabel(e.categoria)}${e.papel ? ` (${e.papel})` : ""}`,
        )
        .join(" | ");
      mark.setAttribute("title", tip);
      for (const ev of seg.evs) {
        if (!firstMarkByKey.has(ev.key)) firstMarkByKey.set(ev.key, mark);
        let list = marksByKey.get(ev.key);
        if (!list) {
          list = [];
          marksByKey.set(ev.key, list);
        }
        list.push(mark);
      }
    }
    container.appendChild(mark);
  }

  if (container !== body) {
    body.appendChild(container);
  }
  return { firstMarkByKey, marksByKey };
}

let modalReqSeq = 0;
let modalOpener = null;
let pendingModalOpener = null;
let pendingRouteCloses = 0;
let modalFirstMarkByKey = new Map();
let modalMarksByKey = new Map();
let modalJumpButtonsByKey = new Map();
let modalEntriesByKey = new Map();
let modalSelectedKey = "";
let modalFocusedMark = null;

function captureModalOpener(explicitOpener = null) {
  if (explicitOpener) {
    modalOpener = explicitOpener;
    pendingModalOpener = null;
    return;
  }
  const activeEl = document.activeElement;
  if (
    activeEl &&
    activeEl !== document.body &&
    activeEl !== document.documentElement
  ) {
    modalOpener = activeEl;
  } else if (pendingModalOpener) {
    modalOpener = pendingModalOpener;
  } else if (activeEl) {
    modalOpener = activeEl;
  }
  pendingModalOpener = null;
}

function setAuditRouteStatus(message) {
  const el = document.getElementById("audit-route-status");
  if (!el) return;
  if (message) {
    el.textContent = message;
    el.hidden = false;
  } else {
    el.textContent = "";
    el.hidden = true;
  }
}

function resetModalFindings() {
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
  if (list) {
    list.textContent = "";
    list.hidden = true;
  }
  if (box) box.hidden = true;
  syncModalSidebarVisibility();
}

function setModalStatus(message) {
  const box = document.getElementById("modal-findings");
  const status = document.getElementById("modal-status");
  if (status) status.textContent = message || "";
  if (box && message) box.hidden = false;
  syncModalSidebarVisibility();
}

function selectEvidencePassage(evKey, opts = {}) {
  if (!modalFirstMarkByKey.has(evKey)) return false;
  if (modalSelectedKey) {
    for (const m of modalMarksByKey.get(modalSelectedKey) || []) {
      if (m.classList) m.classList.toggle("is-selected", false);
    }
    const prevBtn = modalJumpButtonsByKey.get(modalSelectedKey);
    if (prevBtn) {
      if (prevBtn.classList) prevBtn.classList.toggle("is-selected", false);
      prevBtn.removeAttribute("aria-current");
    }
  }
  if (modalFocusedMark) {
    modalFocusedMark.removeAttribute("tabindex");
    modalFocusedMark = null;
  }

  modalSelectedKey = evKey;
  for (const m of modalMarksByKey.get(evKey) || []) {
    if (m.classList) m.classList.toggle("is-selected", true);
  }
  const btn = modalJumpButtonsByKey.get(evKey);
  if (btn) {
    if (btn.classList) btn.classList.toggle("is-selected", true);
    btn.setAttribute("aria-current", "true");
  }

  const firstMark = modalFirstMarkByKey.get(evKey);
  firstMark.setAttribute("tabindex", "-1");
  modalFocusedMark = firstMark;
  if (typeof firstMark.scrollIntoView === "function") {
    firstMark.scrollIntoView({
      behavior: prefersReducedMotion() ? "auto" : "smooth",
      block: "center",
    });
  }
  if (opts.focusMark !== false && typeof firstMark.focus === "function") {
    try {
      firstMark.focus({ preventScroll: true });
    } catch (_err) {
      firstMark.focus();
    }
  }
  const entry = modalEntriesByKey.get(evKey);
  if (entry) {
    const parts = [entry.rowId, catLabel(entry.categoria)];
    if (entry.papel) parts.push(entry.papel);
    parts.push(formatLineLabel(entry));
    setModalStatus(`Trecho selecionado: ${parts.join(" · ")}`);
  }
  return true;
}

function buildSidebarNormNode(
  label,
  lawId,
  externalUrl,
  findingId,
  currentLawId,
) {
  const text =
    String(label || "").trim() || (lawId > 0 ? `Norma #${lawId}` : "—");
  const url = String(externalUrl || "").trim();
  if (currentLawId > 0 && lawId === currentLawId) {
    const span = document.createElement("span");
    span.className = "modal-norm-current";
    span.textContent = text;
    return span;
  }
  if (DATA.catalog_count > 0 && Number.isSafeInteger(lawId) && lawId > 0) {
    const a = document.createElement("a");
    const href = auditNormHref(lawId, findingId);
    a.setAttribute("href", href);
    a.setAttribute("data-open-id", String(lawId));
    if (findingId) a.setAttribute("data-finding-id", String(findingId));
    if (url) a.setAttribute("data-sapl-url", url);
    if (a.dataset) {
      a.dataset.openId = String(lawId);
      if (findingId) a.dataset.findingId = String(findingId);
      if (url) a.dataset.saplUrl = url;
    }
    a.textContent = text;
    return a;
  }
  if (url) {
    const a = document.createElement("a");
    a.setAttribute("href", url);
    a.setAttribute("target", "_blank");
    a.setAttribute("rel", "noopener noreferrer");
    a.textContent = text;
    return a;
  }
  const span = document.createElement("span");
  span.textContent = text;
  return span;
}

function buildFindingQualityWarningNode(r, excludeSourceId) {
  const info = getLowQualityForFinding(r, excludeSourceId);
  if (!info) return null;
  const box = document.createElement("div");
  box.className = "finding-quality-warning";
  box.setAttribute("role", "note");
  box.setAttribute("data-quality-band", "baixa");
  box.setAttribute("data-source-id", String(info.sid));
  const scoreText = typeof info.s === "number" ? `${info.s}/100` : "baixa";
  const badge = document.createElement("span");
  badge.className = "badge rev";
  badge.textContent = `Baixa qualidade do texto (${scoreText})`;
  box.appendChild(badge);
  const reasonLabels = info.r.slice(0, 2).map(qualityReasonText);
  const reasonSuffix = reasonLabels.length ? ` ${reasonLabels.join(" ")}` : "";
  const txt = document.createElement("span");
  txt.className = "finding-quality-text";
  txt.textContent = `Este achado vem de texto extraído com sinais de ruído de OCR.${reasonSuffix} Confira no documento original.`;
  box.appendChild(txt);
  const links = [];
  if (info.p) links.push(["PDF oficial", info.p]);
  const saplUrl = info.u || String(r.url_origem || "").trim();
  if (saplUrl) links.push(["SAPL", saplUrl]);
  if (links.length) {
    const linksWrap = document.createElement("span");
    linksWrap.className = "finding-quality-links";
    links.forEach(([label, href], idx) => {
      if (idx > 0) {
        const sep = document.createElement("span");
        sep.textContent = " · ";
        linksWrap.appendChild(sep);
      }
      const a = document.createElement("a");
      a.setAttribute("href", href);
      a.setAttribute("target", "_blank");
      a.setAttribute("rel", "noopener noreferrer");
      a.textContent = label;
      linksWrap.appendChild(a);
    });
    box.appendChild(linksWrap);
  }
  return box;
}

function getRowsForLaw(lawId, extraFindingId = "") {
  const bucket = findingsByLawId.get(lawId);
  const result = bucket ? bucket.rows.slice() : [];
  if (extraFindingId && !result.some((r) => r.id === extraFindingId)) {
    const extra = rowsById.get(extraFindingId);
    if (extra) result.push(extra);
  }
  return result;
}

function renderModalFindings(lawRows, verifiedEntries, opts = {}) {
  const box = document.getElementById("modal-findings");
  const title = document.getElementById("modal-findings-title");
  const status = document.getElementById("modal-status");
  const list = document.getElementById("modal-jump-list");
  modalJumpButtonsByKey = new Map();
  modalEntriesByKey = new Map();
  if (!box || !list) return;

  const currentLawId = Number(opts.currentLawId) || 0;
  const statusMessage = opts.statusMessage || "";
  const activeFindingId = opts.activeFindingId || "";
  const verifiedByKey = new Map();
  for (const entry of verifiedEntries || []) {
    verifiedByKey.set(entry.key, entry);
  }

  const sourceRows = Array.isArray(lawRows) ? lawRows.slice() : [];
  if (!sourceRows.length) {
    if (title) title.textContent = "";
    list.textContent = "";
    list.hidden = true;
    if (status) status.textContent = statusMessage;
    box.hidden = !statusMessage;
    syncModalSidebarVisibility();
    return;
  }

  if (activeFindingId) {
    const activeIdx = sourceRows.findIndex((r) => r.id === activeFindingId);
    if (activeIdx > 0) {
      const [chosen] = sourceRows.splice(activeIdx, 1);
      sourceRows.unshift(chosen);
    }
  }

  if (title) {
    if (currentLawId === 0) {
      title.textContent = "Detalhes do achado";
    } else {
      title.textContent =
        sourceRows.length === 1
          ? "1 achado nesta norma"
          : `${fmt(sourceRows.length)} achados nesta norma`;
    }
  }
  if (status) status.textContent = statusMessage;
  list.textContent = "";
  list.hidden = false;

  for (const r of sourceRows) {
    const group = document.createElement("li");
    group.className =
      activeFindingId && r.id === activeFindingId
        ? "modal-finding-group is-active-finding"
        : "modal-finding-group";
    group.setAttribute("data-finding-id", String(r.id || ""));

    const head = document.createElement("div");
    head.className = "modal-finding-head";
    const idSpan = document.createElement("span");
    idSpan.className = "finding-id num";
    idSpan.textContent = r.id || "";
    head.appendChild(idSpan);

    const sev = catSev(r.categoria);
    const tag = document.createElement("span");
    tag.className = "tag";
    tag.setAttribute("title", catDesc(r.categoria));
    const dot = document.createElement("span");
    dot.className = `sev-dot sev-${sev}`;
    dot.setAttribute("aria-hidden", "true");
    const sevSpan = document.createElement("span");
    sevSpan.className = `sev-label sev-text-${sev}`;
    sevSpan.textContent = sevLabel(sev);
    const sep = document.createElement("span");
    sep.className = "tag-sep";
    sep.setAttribute("aria-hidden", "true");
    sep.textContent = "·";
    const catSpan = document.createElement("span");
    catSpan.textContent = catLabel(r.categoria);
    tag.appendChild(dot);
    tag.appendChild(sevSpan);
    tag.appendChild(sep);
    tag.appendChild(catSpan);
    head.appendChild(tag);

    const topicBadge = document.createElement("span");
    topicBadge.className = "badge muted";
    topicBadge.textContent = topicLabel(r.tema);
    head.appendChild(topicBadge);

    if (r.ano) {
      const yearSpan = document.createElement("span");
      yearSpan.className = "modal-finding-year num";
      yearSpan.textContent = String(r.ano);
      head.appendChild(yearSpan);
    }
    group.appendChild(head);

    const origId = getRowOriginId(r);
    const targId = getRowTargetId(r);
    if (r.norma_origem || r.norma_alvo) {
      const norms = document.createElement("div");
      norms.className = "modal-finding-norms";
      norms.appendChild(
        buildSidebarNormNode(
          r.norma_origem,
          origId,
          r.url_origem,
          r.id,
          currentLawId,
        ),
      );
      if (r.norma_alvo && !isSameNormTarget(r, origId, targId)) {
        const paraSpan = document.createElement("span");
        paraSpan.textContent = " para ";
        norms.appendChild(paraSpan);
        norms.appendChild(
          buildSidebarNormNode(
            r.norma_alvo,
            targId,
            r.url_alvo,
            r.id,
            currentLawId,
          ),
        );
      }
      group.appendChild(norms);
    }

    if (r.detalhe) {
      const detailP = document.createElement("p");
      detailP.className = "modal-finding-detail";
      detailP.textContent = r.detalhe;
      group.appendChild(detailP);
    }

    if (r.teorema) {
      const proofDiv = document.createElement("div");
      proofDiv.className = "modal-finding-proof";
      const proofLabel = document.createElement("span");
      proofLabel.textContent = "Prova Lean: ";
      proofDiv.appendChild(proofLabel);
      const codeEl = document.createElement("code");
      codeEl.textContent = r.teorema;
      if (r.url_prova) {
        const proofLink = document.createElement("a");
        proofLink.setAttribute("href", r.url_prova);
        proofLink.setAttribute("target", "_blank");
        proofLink.setAttribute("rel", "noopener noreferrer");
        proofLink.appendChild(codeEl);
        proofDiv.appendChild(proofLink);
      } else {
        proofDiv.appendChild(codeEl);
      }
      group.appendChild(proofDiv);
    }

    const warnNode = buildFindingQualityWarningNode(r, currentLawId);
    if (warnNode) group.appendChild(warnNode);

    const evs = Array.isArray(r.evidencias) ? r.evidencias : [];
    if (evs.length) {
      const exList = document.createElement("div");
      exList.className = "modal-excerpt-list";
      for (let evIdx = 0; evIdx < evs.length; evIdx++) {
        const ev = evs[evIdx];
        if (!ev) continue;
        const evKey = `${r.id}:${evIdx}`;
        const verifiedEntry = verifiedByKey.get(evKey);
        const locText = formatEvidenceLoc(ev);
        const shaTitle = ev.sha256 ? `SHA-256: ${ev.sha256}` : "";
        if (verifiedEntry) {
          modalEntriesByKey.set(evKey, verifiedEntry);
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "jump-item";
          btn.setAttribute("data-evidence-key", evKey);
          const quoteSpan = document.createElement("span");
          quoteSpan.className = "modal-excerpt-quote";
          quoteSpan.textContent = formatEvidenceExcerpt(ev);
          const metaSpan = document.createElement("span");
          metaSpan.className = "modal-excerpt-meta";
          if (shaTitle) metaSpan.setAttribute("title", shaTitle);
          metaSpan.textContent = locText;
          btn.appendChild(quoteSpan);
          btn.appendChild(metaSpan);
          btn.addEventListener("click", () =>
            selectEvidencePassage(evKey, { focusMark: true }),
          );
          modalJumpButtonsByKey.set(evKey, btn);
          exList.appendChild(btn);
        } else {
          const staticBox = document.createElement("div");
          staticBox.className = "modal-excerpt-static";
          const quoteDiv = document.createElement("div");
          quoteDiv.className = "modal-excerpt-quote";
          quoteDiv.textContent = formatEvidenceExcerpt(ev);
          const metaDiv = document.createElement("div");
          metaDiv.className = "modal-excerpt-meta";
          if (shaTitle) metaDiv.setAttribute("title", shaTitle);
          metaDiv.textContent = locText;
          staticBox.appendChild(quoteDiv);
          staticBox.appendChild(metaDiv);
          if (
            ev.tipo_fonte === "texto_extraido" &&
            Number.isSafeInteger(ev.source_id) &&
            ev.source_id > 0 &&
            ev.source_id !== currentLawId &&
            DATA.catalog_count > 0 &&
            evidenceByKey.has(evKey)
          ) {
            const actDiv = document.createElement("div");
            actDiv.className = "modal-excerpt-actions";
            const link = document.createElement("a");
            link.className = "evidence-link";
            link.setAttribute("href", auditPassageHref(r.id, evIdx));
            link.setAttribute("data-open-id", String(ev.source_id));
            link.setAttribute("data-evidence-key", evKey);
            if (link.dataset) {
              link.dataset.openId = String(ev.source_id);
              link.dataset.evidenceKey = evKey;
            }
            link.textContent = "Ver trecho na outra norma";
            actDiv.appendChild(link);
            staticBox.appendChild(actDiv);
          }
          exList.appendChild(staticBox);
        }
      }
      group.appendChild(exList);
    } else if (r.trecho) {
      const exList = document.createElement("div");
      exList.className = "modal-excerpt-list";
      const staticBox = document.createElement("div");
      staticBox.className = "modal-excerpt-static";
      const quoteDiv = document.createElement("div");
      quoteDiv.className = "modal-excerpt-quote";
      quoteDiv.textContent = r.trecho;
      staticBox.appendChild(quoteDiv);
      exList.appendChild(staticBox);
      group.appendChild(exList);
    }

    list.appendChild(group);
  }
  box.hidden = false;
  syncModalSidebarVisibility();
}

function openFindingOnlyModal(row, opts = {}) {
  if (!row) return;
  ++modalReqSeq;
  const modal = document.getElementById("law-modal");
  const titleEl = document.getElementById("modal-title");
  const subEl = document.getElementById("modal-sub");
  const achadosLink = document.getElementById("modal-achados");
  const saplLink = document.getElementById("modal-sapl");
  const pdfLink = document.getElementById("modal-pdf");
  const body = document.getElementById("modal-body");

  if (!modal.open) captureModalOpener(opts.opener || null);
  resetModalFindings();
  renderModalQuality(null);
  renderModalAi(null);

  titleEl.textContent = row.norma_origem
    ? `${row.id} · ${row.norma_origem}`
    : String(row.id || "");
  subEl.textContent = [catLabel(row.categoria), row.ano ? String(row.ano) : ""]
    .filter(Boolean)
    .join(" · ");

  achadosLink.removeAttribute("href");
  achadosLink.textContent = "";
  achadosLink.style.display = "none";
  const lowInfo = getLowQualityForFinding(row, 0);
  const pdfUrl = lowInfo && lowInfo.p ? lowInfo.p : "";
  if (pdfUrl) {
    pdfLink.href = pdfUrl;
    pdfLink.style.display = "";
  } else {
    pdfLink.removeAttribute("href");
    pdfLink.style.display = "none";
  }
  const saplUrl = String(row.url_origem || (lowInfo && lowInfo.u) || "").trim();
  if (saplUrl) {
    saplLink.href = saplUrl;
    saplLink.style.display = "";
  } else {
    saplLink.removeAttribute("href");
    saplLink.style.display = "none";
  }

  renderModalFindings([row], [], {
    currentLawId: 0,
    activeFindingId: row.id || "",
  });
  body.setAttribute("aria-busy", "false");
  body.textContent =
    "Texto integral indisponível no catálogo para esta norma. Consulte o registro oficial ou os trechos registrados ao lado.";
  if (!modal.open) modal.showModal();
}

async function openLawModal(id, opts = {}) {
  const seq = ++modalReqSeq;
  const fromCatalog = !!opts.fromCatalog;
  const requestedEvidenceKey = opts.evidenceKey || "";
  const requestedFindingId = opts.findingId || "";
  const activeFindingId =
    requestedFindingId ||
    (requestedEvidenceKey && evidenceByKey.has(requestedEvidenceKey)
      ? evidenceByKey.get(requestedEvidenceKey).rowId
      : "");
  const fallbackTitle = opts.fallbackTitle || "";
  const fallbackUrl =
    opts.fallbackUrl && opts.fallbackUrl !== "#" ? opts.fallbackUrl : "";
  const modal = document.getElementById("law-modal");
  const titleEl = document.getElementById("modal-title");
  const subEl = document.getElementById("modal-sub");
  const achadosLink = document.getElementById("modal-achados");
  const saplLink = document.getElementById("modal-sapl");
  const pdfLink = document.getElementById("modal-pdf");
  const body = document.getElementById("modal-body");

  if (!modal.open) {
    captureModalOpener(opts.opener || null);
  }
  resetModalFindings();
  renderModalQuality(null);
  renderModalAi(null);

  function resetLinks(saplUrl) {
    achadosLink.removeAttribute("href");
    achadosLink.textContent = "";
    achadosLink.style.display = "none";
    pdfLink.removeAttribute("href");
    pdfLink.style.display = "none";
    if (saplUrl) {
      saplLink.href = saplUrl;
      saplLink.style.display = "";
    } else {
      saplLink.removeAttribute("href");
      saplLink.style.display = "none";
    }
  }

  if (!catState.laws) {
    titleEl.textContent = fallbackTitle || `Norma #${id}`;
    subEl.textContent = "Carregando metadados da norma...";
    resetLinks(fallbackUrl);
    body.setAttribute("aria-busy", "true");
    body.innerHTML = renderModalSkeleton("Carregando metadados da norma...");
    if (!modal.open) modal.showModal();
    try {
      await loadCatalog();
    } catch (_err) {
      if (seq !== modalReqSeq || !modal.open) return;
      body.setAttribute("aria-busy", "false");
      subEl.textContent = "Não foi possível carregar os metadados do catálogo.";
      body.textContent = fallbackUrl
        ? "Não foi possível carregar laws.json. Use o link SAPL acima para abrir o documento oficial."
        : "Não foi possível carregar laws.json.";
      const fallbackRows = getRowsForLaw(id, activeFindingId);
      renderModalFindings(fallbackRows, [], {
        currentLawId: id,
        activeFindingId,
        statusMessage: requestedEvidenceKey
          ? "Não foi possível carregar os metadados para localizar o trecho solicitado."
          : "",
      });
      return;
    }
    if (seq !== modalReqSeq || !modal.open) return;
  }

  const law = (catState.laws || []).find((l) => l.id === id);
  if (!law) {
    titleEl.textContent = fallbackTitle || `Norma #${id}`;
    subEl.textContent = "Norma não encontrada no catálogo.";
    resetLinks(fallbackUrl);
    body.setAttribute("aria-busy", "false");
    body.textContent = fallbackUrl
      ? "Esta norma não foi encontrada em laws.json. Use o link SAPL acima para abrir o documento oficial."
      : "Esta norma não foi encontrada em laws.json.";
    const fallbackRows = getRowsForLaw(id, activeFindingId);
    renderModalFindings(fallbackRows, [], {
      currentLawId: id,
      activeFindingId,
      statusMessage: requestedEvidenceKey
        ? "Não foi possível localizar o trecho solicitado porque esta norma não consta no catálogo."
        : "",
    });
    if (!modal.open) modal.showModal();
    return;
  }

  const lawRows = getRowsForLaw(law.id, activeFindingId);
  const label = `${law.t} ${law.n}/${law.y}`;
  titleEl.textContent = label + (law.d ? ` · ${law.d}` : "");
  subEl.textContent = law.e || "";
  resetLinks(law.u || fallbackUrl);
  renderModalQuality(law);
  renderModalAi(law);
  if (law.p) {
    pdfLink.href = law.p;
    pdfLink.style.display = "";
  }
  if (law.f > 0) {
    achadosLink.href = !fromCatalog
      ? buildFindingsUrl({ lawId: law.id, sort: state.sort, dir: state.dir })
      : auditLawHref(law.id);
    achadosLink.textContent = `Ver achados (${fmt(law.f)})`;
    achadosLink.style.display = "";
  }
  if (!modal.open) modal.showModal();
  if (!law.x) {
    body.setAttribute("aria-busy", "false");
    body.textContent =
      "Texto não extraído para esta norma. Consulte no SAPL ou no PDF oficial.";
    renderModalFindings(lawRows, [], {
      currentLawId: law.id,
      activeFindingId,
      statusMessage: requestedEvidenceKey
        ? "Não foi possível localizar o trecho solicitado porque o texto desta norma não foi extraído."
        : "",
    });
    return;
  }
  body.setAttribute("aria-busy", "true");
  body.innerHTML = renderModalSkeleton("Carregando texto integral...");
  let yearMapPromise = txtCache.get(law.y);
  if (!yearMapPromise) {
    const rawTxtUrl =
      typeof SITE_ASSETS.txt[String(law.y)] === "string"
        ? SITE_ASSETS.txt[String(law.y)]
        : "";
    const txtUrl = resolveSiteAssetUrl(rawTxtUrl);
    if (!txtUrl) {
      body.setAttribute("aria-busy", "false");
      body.textContent = "Não foi possível carregar o texto desta norma.";
      renderModalFindings(lawRows, [], {
        currentLawId: law.id,
        activeFindingId,
        statusMessage: requestedEvidenceKey
          ? "Não foi possível carregar o texto para localizar o trecho solicitado."
          : "",
      });
      return;
    }
    yearMapPromise = fetch(txtUrl)
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .catch((err) => {
        txtCache.delete(law.y);
        throw err;
      });
    txtCache.set(law.y, yearMapPromise);
  }
  let resolved;
  try {
    resolved = await yearMapPromise;
  } catch (_err) {
    if (seq !== modalReqSeq || !modal.open) return;
    body.setAttribute("aria-busy", "false");
    body.textContent = "Não foi possível carregar o texto desta norma.";
    renderModalFindings(lawRows, [], {
      currentLawId: law.id,
      activeFindingId,
      statusMessage: requestedEvidenceKey
        ? "Não foi possível carregar o texto para localizar o trecho solicitado."
        : "",
    });
    return;
  }
  if (seq !== modalReqSeq || !modal.open) return;
  const rawText =
    resolved && typeof resolved === "object"
      ? resolved[String(law.id)]
      : undefined;
  if (typeof rawText !== "string") {
    body.setAttribute("aria-busy", "false");
    body.textContent = "Texto não disponível.";
    renderModalFindings(lawRows, [], {
      currentLawId: law.id,
      activeFindingId,
      statusMessage: requestedEvidenceKey
        ? "Texto indisponível para localizar o trecho solicitado."
        : "",
    });
    return;
  }

  const candidates = evidenceByLawId.get(law.id) || [];
  let digestHex = null;
  if (candidates.length) {
    digestHex = await sha256Hex(rawText);
    if (seq !== modalReqSeq || !modal.open) return;
  }

  const verifiedEntries = [];
  if (candidates.length && digestHex) {
    const { codePointLength, cpToU16 } = mapCodePointOffsetsToUtf16(
      rawText,
      candidates,
    );
    for (const cand of candidates) {
      if (cand.sourceId !== law.id) continue;
      if (cand.sha256 !== digestHex) continue;
      if (
        !Number.isSafeInteger(cand.inicio) ||
        !Number.isSafeInteger(cand.fim) ||
        cand.inicio < 0 ||
        cand.fim <= cand.inicio ||
        cand.fim > codePointLength
      )
        continue;
      const uStart = cpToU16.get(cand.inicio);
      const uEnd = cpToU16.get(cand.fim);
      if (uStart === undefined || uEnd === undefined || uStart >= uEnd)
        continue;
      verifiedEntries.push({ ...cand, start: uStart, end: uEnd });
    }
    verifiedEntries.sort(
      (a, b) =>
        a.start - b.start ||
        a.end - b.end ||
        (a.rowId < b.rowId
          ? -1
          : a.rowId > b.rowId
            ? 1
            : a.evIndex - b.evIndex),
    );
  }

  const searchRanges =
    fromCatalog && catState.ftTokens.length
      ? findSearchRanges(rawText, catState.ftTokens)
      : [];

  const rendered = renderLawTextWithHighlights(
    body,
    rawText,
    verifiedEntries,
    searchRanges,
  );
  modalFirstMarkByKey = rendered.firstMarkByKey;
  modalMarksByKey = rendered.marksByKey;
  body.setAttribute("aria-busy", "false");

  let statusMessage = "";
  if (
    candidates.length &&
    !digestHex &&
    (requestedEvidenceKey || requestedFindingId)
  ) {
    statusMessage =
      "Verificação criptográfica indisponível neste navegador; exibindo o texto sem destaques de achados.";
  }
  renderModalFindings(lawRows, verifiedEntries, {
    currentLawId: law.id,
    statusMessage,
    activeFindingId,
  });

  if (requestedEvidenceKey) {
    if (!selectEvidencePassage(requestedEvidenceKey, { focusMark: true })) {
      setModalStatus(
        statusMessage ||
          "Não foi possível localizar o trecho solicitado com correspondência exata nesta versão do texto.",
      );
    }
  } else if (requestedFindingId) {
    const firstForRow = verifiedEntries.find(
      (e) => e.rowId === requestedFindingId,
    );
    if (firstForRow) {
      selectEvidencePassage(firstForRow.key, { focusMark: true });
    } else if (statusMessage) {
      setModalStatus(statusMessage);
    }
  }
}

function triggerViewEnter(el) {
  if (!el || !el.classList || prefersReducedMotion()) return;
  el.classList.toggle("view-enter", false);
  void el.offsetWidth;
  el.classList.toggle("view-enter", true);
}

function setNavState(id, active) {
  const el = document.getElementById(id);
  if (!el) return;
  el.classList.toggle("active", active);
  if (active) el.setAttribute("aria-current", "page");
  else el.removeAttribute("aria-current");
}

function closeModalForRoute() {
  const modal = document.getElementById("law-modal");
  if (modal && modal.open) {
    modalReqSeq++;
    resetModalFindings();
    const body = document.getElementById("modal-body");
    if (body) body.setAttribute("aria-busy", "false");
    pendingRouteCloses++;
    modal.close();
    return true;
  }
  return false;
}

function setView(view) {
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
  if (!isAudit) {
    hideYearTooltip();
    clearAllDonutTooltips(false);
  }
  if (!isFindings) {
    setAuditRouteStatus("");
    pendingFocusFindingsHeading = false;
  }
  if (!isCatalog) setCatalogBusy(false);
  if (isHome) {
    triggerViewEnter(homeEl);
    animateCountUp(document.getElementById("home-stats"));
  } else if (isAudit) {
    triggerViewEnter(auditEl);
    renderYearChart();
  } else if (isFindings) {
    triggerViewEnter(findingsEl);
    syncAuditControls();
    if (pendingFocusFindingsHeading) {
      pendingFocusFindingsHeading = false;
      const heading = document.getElementById("findings-heading");
      if (heading && typeof heading.focus === "function") {
        try {
          heading.focus({ preventScroll: true });
        } catch (_err) {
          heading.focus();
        }
      }
    }
  } else if (isCatalog) {
    triggerViewEnter(catalogEl);
    if (catalogSearchInput && catalogSearchInput.value !== catState.q) {
      catalogSearchInput.value = catState.q;
    }
    if (catState.laws) {
      renderCatalog();
    } else {
      setCatalogBusy(true);
      document.getElementById("law-tbody").innerHTML = renderTableSkeleton(
        "Carregando catálogo de leis...",
      );
      loadCatalog().catch(() => {
        if (activeView === "catalog") {
          setCatalogBusy(false);
          document.getElementById("law-tbody").innerHTML =
            `<tr><td colspan="7" class="empty">Não foi possível carregar laws.json.</td></tr>`;
        }
      });
    }
  }
}

function onStatPillClick(e) {
  if (
    e.defaultPrevented ||
    e.button !== 0 ||
    e.metaKey ||
    e.ctrlKey ||
    e.shiftKey ||
    e.altKey
  )
    return;
  const link =
    e.target && typeof e.target.closest === "function"
      ? e.target.closest("a.delta-link[href]")
      : null;
  if (!link || !e.currentTarget.contains(link)) return;
  const href = link.getAttribute("href");
  if (!href) return;
  const targetUrl = resolveInternalRouteHref(href);
  if (targetUrl) {
    e.preventDefault();
    navigateRoute(targetUrl);
  }
}

function routeListFilters(route) {
  return {
    lawId: route.lawId,
    sev: route.sev,
    cat: route.cat,
    leg: route.leg,
    tipo: route.tipo,
    ano: route.ano,
    q: route.q,
    sort: route.sort,
    dir: route.dir,
  };
}

function routeHasExplicitFilters(route) {
  return !!(
    route.lawId > 0 ||
    route.sev ||
    route.cat ||
    route.leg > 0 ||
    route.tipo ||
    route.ano > 0 ||
    route.q ||
    route.sort
  );
}

function routeFiltersMatchState(route) {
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
}

function applyRouteFiltersToState(route) {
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
  if (changed) {
    state.page = 1;
  }
}

function buildCanonicalModalUrl(route) {
  return buildFindingsUrl({
    ...routeListFilters(route),
    trecho: route.trechoKey || "",
    rev: route.trechoKey ? EVIDENCE_FINGERPRINT || "" : "",
    normaId: route.normaId || 0,
    achadoId: route.achadoId || "",
  });
}

function applyRoute(target) {
  const route = parseRoute(target);
  const currentUrl =
    target !== undefined ? String(target) : currentFullLocationStr();
  if (route.view === "home") {
    if (route.needsNormalize) {
      replaceRouteUrl(buildRouteUrl("inicio"));
    }
    setView("home");
    return;
  }
  if (route.view === "audit") {
    if (route.needsNormalize) {
      replaceRouteUrl(buildRouteUrl("auditoria", route.rawQuery || ""));
    }
    setView("audit");
    return;
  }
  if (route.view === "catalog") {
    if (DATA.catalog_count > 0) {
      if (route.needsNormalize) {
        replaceRouteUrl(buildRouteUrl("catalogo", route.rawQuery || ""));
      }
      const sortChanged =
        route.sort !== catState.sort || route.dir !== catState.dir;
      catState.sort = route.sort;
      catState.dir = route.dir;
      if (sortChanged) {
        catState.page = 1;
      }
      syncCatalogSortControls();
      if (activeView === "catalog") {
        closeModalForRoute();
        if (catState.laws) {
          renderCatalog();
        } else if (!catState.loading && !catalogPromise) {
          setView("catalog");
        }
      } else {
        setView("catalog");
      }
      return;
    }
    replaceRouteUrl(buildRouteUrl("auditoria"));
    setView("audit");
    return;
  }

  const cleaned = buildFindingsUrl(routeListFilters(route));
  if (route.trechoStale) {
    if (currentUrl !== cleaned) {
      replaceRouteUrl(cleaned);
    }
    applyRouteFiltersToState(route);
    setView("findings");
    render();
    setAuditRouteStatus(
      "O link do trecho solicitado não corresponde a esta versão dos achados.",
    );
    return;
  }
  setAuditRouteStatus("");
  if (route.trechoKey) {
    if (route.legacyRedirect) {
      const canonical = buildCanonicalModalUrl(route);
      if (currentUrl !== canonical) {
        replaceRouteUrl(canonical);
      }
    }
    const entry = evidenceByKey.get(route.trechoKey);
    const hasExplicit = routeHasExplicitFilters(route);
    const filtersChanged = !routeFiltersMatchState(route);
    const needViewEnter = activeView !== "findings";
    if (hasExplicit && (needViewEnter || filtersChanged)) {
      applyRouteFiltersToState(route);
    }
    if (needViewEnter) {
      setView("findings");
      render();
    } else if (hasExplicit && filtersChanged) {
      render();
    }
    if (entry && DATA.catalog_count > 0) {
      openLawModal(entry.sourceId, {
        fromCatalog: false,
        evidenceKey: entry.key,
      });
    }
    return;
  }
  if (route.normaId > 0) {
    if (route.legacyRedirect) {
      const canonical = buildCanonicalModalUrl(route);
      if (currentUrl !== canonical) {
        replaceRouteUrl(canonical);
      }
    }
    const hasExplicit = routeHasExplicitFilters(route);
    const filtersChanged = !routeFiltersMatchState(route);
    const needViewEnter = activeView !== "findings";
    if (hasExplicit && (needViewEnter || filtersChanged)) {
      applyRouteFiltersToState(route);
    }
    if (needViewEnter) {
      setView("findings");
      render();
    } else if (hasExplicit && filtersChanged) {
      render();
    }
    if (DATA.catalog_count > 0) {
      const meta = linkedNormMeta.get(route.normaId);
      const findingMeta =
        route.achadoId && meta ? meta.byFinding.get(route.achadoId) : null;
      openLawModal(route.normaId, {
        fromCatalog: false,
        findingId: route.achadoId,
        fallbackTitle:
          (findingMeta && findingMeta.label) || (meta && meta.label) || "",
        fallbackUrl:
          (findingMeta && findingMeta.url) || (meta && meta.url) || "",
      });
    }
    return;
  }
  if (
    activeView === "findings" &&
    routeFiltersMatchState(route) &&
    closeModalForRoute()
  ) {
    if ((route.hasQuery || route.legacyRedirect) && currentUrl !== cleaned) {
      replaceRouteUrl(cleaned);
    }
    return;
  }
  if ((route.hasQuery || route.legacyRedirect) && currentUrl !== cleaned) {
    replaceRouteUrl(cleaned);
  }
  applyRouteFiltersToState(route);
  setView("findings");
  render();
}

function navigateRoute(targetUrl, { replace = false } = {}) {
  const hasHash = Boolean(typeof location !== "undefined" && location.hash);
  if (!hasHash && currentRouteUrl() === targetUrl) {
    applyRoute(targetUrl);
    return;
  }
  if (typeof history !== "undefined") {
    if (replace && typeof history.replaceState === "function") {
      history.replaceState(null, "", targetUrl);
    } else if (typeof history.pushState === "function") {
      history.pushState(null, "", targetUrl);
    } else if (typeof history.replaceState === "function") {
      history.replaceState(null, "", targetUrl);
    }
  }
  applyRoute(targetUrl);
}

function isPlainLeftClick(e) {
  return (
    !e ||
    (!e.defaultPrevented &&
      (typeof e.button !== "number" || e.button === 0) &&
      !e.metaKey &&
      !e.ctrlKey &&
      !e.shiftKey &&
      !e.altKey)
  );
}

function syncStaticNavHrefs() {
  const staticTargets = [
    ["tab-home", buildRouteUrl("inicio")],
    ["tab-audit", buildRouteUrl("auditoria")],
    ["tab-findings", buildRouteUrl("achados")],
    ["tab-catalog", buildRouteUrl("catalogo")],
    ["home-cta-findings", buildRouteUrl("achados")],
    ["home-cta-catalog", buildRouteUrl("catalogo")],
    ["home-legislature-audit-link", buildRouteUrl("auditoria")],
  ];
  for (const [id, url] of staticTargets) {
    const el = document.getElementById(id);
    if (el && typeof el.setAttribute === "function") {
      el.setAttribute("href", url);
    }
  }
  const pipelineLink = document.getElementById("home-pipeline-audit-link");
  if (pipelineLink && typeof pipelineLink.getAttribute === "function") {
    const resolved = resolveInternalRouteHref(
      pipelineLink.getAttribute("href"),
    );
    if (resolved && typeof pipelineLink.setAttribute === "function") {
      pipelineLink.setAttribute("href", resolved);
    }
  }
}

syncStaticNavHrefs();

document.getElementById("tab-findings-count").textContent = fmt(
  DATA.rows.length,
);
if (DATA.catalog_count > 0) {
  document.getElementById("tab-catalog").style.display = "";
  document.getElementById("tab-catalog-count").textContent = fmt(
    DATA.catalog_count,
  );
  document.getElementById("home-cta-catalog").style.display = "";
}
document.getElementById("tab-home").addEventListener("click", (e) => {
  if (!isPlainLeftClick(e)) return;
  if (e && typeof e.preventDefault === "function") e.preventDefault();
  navigateRoute(buildRouteUrl("inicio"));
});
document.getElementById("tab-audit").addEventListener("click", (e) => {
  if (!isPlainLeftClick(e)) return;
  if (e && typeof e.preventDefault === "function") e.preventDefault();
  navigateRoute(buildRouteUrl("auditoria"));
});
document.getElementById("tab-findings").addEventListener("click", (e) => {
  if (!isPlainLeftClick(e)) return;
  if (e && typeof e.preventDefault === "function") e.preventDefault();
  navigateRoute(buildRouteUrl("achados"));
});
document.getElementById("tab-catalog").addEventListener("click", (e) => {
  if (!isPlainLeftClick(e)) return;
  if (e && typeof e.preventDefault === "function") e.preventDefault();
  const cur = currentRouteUrl();
  const curParts = extractRouteParts(cur);
  navigateRoute(
    activeView === "catalog" && curParts && curParts.base === "catalogo"
      ? buildRouteUrl("catalogo", curParts.queryStr)
      : buildRouteUrl("catalogo"),
  );
});
const homeStatsEl = document.getElementById("home-stats");
if (homeStatsEl) homeStatsEl.addEventListener("click", onStatPillClick);

document.getElementById("law-tema").addEventListener("change", (e) => {
  catState.tema = e.target.value;
  catState.page = 1;
  renderCatalog();
});
document.getElementById("law-tipo").addEventListener("change", (e) => {
  catState.tipo = e.target.value;
  catState.page = 1;
  renderCatalog();
});
document.getElementById("law-ano").addEventListener("change", (e) => {
  catState.ano = Number(e.target.value);
  catState.page = 1;
  renderCatalog();
});
document.getElementById("law-status").addEventListener("change", (e) => {
  catState.status = e.target.value;
  catState.page = 1;
  renderCatalog();
});
const lawQualidadeEl = document.getElementById("law-qualidade");
if (lawQualidadeEl) {
  lawQualidadeEl.addEventListener("change", (e) => {
    catState.qualidade = e.target.value;
    catState.page = 1;
    renderCatalog();
  });
}
function setCatalogSort(sort, dir) {
  navigateRoute(buildCatalogUrl(sort, dir));
}
const lawSortSelect = document.getElementById("law-sort");
if (lawSortSelect) {
  lawSortSelect.addEventListener("change", (e) => {
    const val = String(e.target.value || "");
    if (!val) {
      setCatalogSort("", "");
      return;
    }
    const [key, dir] = val.split(":");
    if (CATALOG_SORT_DEFAULTS.has(key)) {
      setCatalogSort(key, dir);
    } else {
      setCatalogSort("", "");
    }
  });
}
for (const [key, defaultDir] of CATALOG_SORT_DEFAULTS) {
  const btn = document.getElementById(`cat-sort-${key}`);
  if (!btn) continue;
  btn.addEventListener("click", () => {
    const nextDir =
      catState.sort === key
        ? catState.dir === "asc"
          ? "desc"
          : "asc"
        : defaultDir;
    setCatalogSort(key, nextDir);
  });
}
document.getElementById("law-prev-btn").addEventListener("click", () => {
  if (catState.page > 1) {
    catState.page--;
    renderCatalog();
  }
});
document.getElementById("law-next-btn").addEventListener("click", () => {
  catState.page++;
  renderCatalog();
});
document.getElementById("modal-close").addEventListener("click", () => {
  document.getElementById("law-modal").close();
});
document.getElementById("law-modal").addEventListener("close", () => {
  const modal = document.getElementById("law-modal");
  const fromRoute = pendingRouteCloses > 0;
  if (fromRoute) pendingRouteCloses--;
  if (modal && modal.open) return;
  if (!fromRoute) {
    modalReqSeq++;
    resetModalFindings();
    const body = document.getElementById("modal-body");
    if (body) body.setAttribute("aria-busy", "false");
    const current = currentFullLocationStr();
    const parts = extractRouteParts(current);
    if (
      parts &&
      (parts.base === "achados" || parts.base === "auditoria") &&
      parts.queryStr
    ) {
      const params = new URLSearchParams(parts.queryStr);
      if (params.has("trecho") || params.has("norma") || params.has("achado")) {
        const cleaned = buildFindingsUrl(currentListFilters());
        if (current !== cleaned) {
          replaceRouteUrl(cleaned);
        }
      }
    }
  }
  if (
    modalOpener &&
    modalOpener.isConnected !== false &&
    typeof modalOpener.focus === "function"
  ) {
    modalOpener.focus();
  }
  modalOpener = null;
});
document.getElementById("law-modal").addEventListener("click", (e) => {
  if (e.target === e.currentTarget) e.currentTarget.close();
});
document.getElementById("modal-achados").addEventListener("click", (e) => {
  if (!isPlainLeftClick(e)) return;
  const href = e.currentTarget.getAttribute("href");
  if (!href) return;
  const targetUrl = resolveInternalRouteHref(href);
  if (!targetUrl) return;
  const modal = document.getElementById("law-modal");
  if (modal.open) modal.close();
  e.preventDefault();
  navigateRoute(targetUrl);
});
document.addEventListener("click", (e) => {
  if (!isPlainLeftClick(e)) return;
  const link =
    e && e.target && typeof e.target.closest === "function"
      ? e.target.closest("a[href]")
      : null;
  if (!link) return;
  if (
    typeof link.getAttribute === "function" &&
    (link.getAttribute("target") === "_blank" ||
      link.getAttribute("download") !== null)
  ) {
    return;
  }
  const href =
    typeof link.getAttribute === "function"
      ? link.getAttribute("href")
      : link.href;
  const targetUrl = resolveInternalRouteHref(href);
  if (!targetUrl) return;
  if (typeof e.preventDefault === "function") e.preventDefault();
  navigateRoute(targetUrl);
});
function isEditableTarget(el) {
  if (!el) return false;
  const tag = String(el.tagName || "").toUpperCase();
  return (
    tag === "INPUT" ||
    tag === "TEXTAREA" ||
    tag === "SELECT" ||
    !!el.isContentEditable
  );
}
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    hideYearTooltip();
    clearAllDonutTooltips(true);
    return;
  }
  if (activeView !== "findings" && activeView !== "catalog") return;
  const modal = document.getElementById("law-modal");
  if (modal && modal.open) return;
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.key === "/" && !isEditableTarget(document.activeElement)) {
    const targetInput =
      activeView === "catalog" ? catalogSearchInput : searchInput;
    if (targetInput && document.activeElement !== targetInput) {
      e.preventDefault();
      targetInput.focus();
    }
  }
});
window.addEventListener("popstate", () => applyRoute());
window.addEventListener("hashchange", () => applyRoute());
applyRoute();
