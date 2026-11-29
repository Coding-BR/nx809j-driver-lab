const state = {
  drivers: [],
  filter: "all",
  category: "",
  query: "",
  shown: 18,
  overview: null
};

const locale = window.NXLabLocale?.locale || "en";
const t = (key, values = {}) => window.NXLabLocale?.translate(key, values) || key;
const sourceText = window.NXLabLocale?.source || {};
const number = value => new Intl.NumberFormat(locale).format(value ?? 0);
const formatPercent = value => `${new Intl.NumberFormat(locale, { minimumFractionDigits: 1, maximumFractionDigits: 1 }).format(value)}%`;
const escapeHtml = value => String(value ?? "").replace(/[&<>"']/g, character => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
}[character]));
const shortHash = value => value ? `${value.slice(0, 12)}…${value.slice(-6)}` : "—";

async function request(path) {
  const response = await fetch(path, { method: "GET", headers: { Accept: "application/json" } });
  const text = await response.text();
  let data = null;
  if (text) {
    try { data = JSON.parse(text); } catch { data = text; }
  }
  if (!response.ok) {
    const message = data?.detail || data?.title || `HTTP ${response.status}`;
    throw new Error(message);
  }
  return data;
}

function renderProgressMetric(key, numerator, denominator) {
  const percent = denominator > 0 ? Math.max(0, Math.min(100, numerator / denominator * 100)) : 0;
  const known = denominator > 0;
  const percentText = known ? formatPercent(percent) : "—";
  document.querySelector(`#progress-${key}-ratio`).textContent = known
    ? `${number(numerator)} / ${number(denominator)}`
    : "—";
  document.querySelector(`#progress-${key}-percent`).textContent = percentText;
  const meter = document.querySelector(`#progress-${key}-meter`);
  meter.setAttribute("aria-valuenow", percent.toFixed(1));
  meter.setAttribute("aria-valuetext", known ? `${number(numerator)} / ${number(denominator)} · ${percentText}` : "—");
  document.querySelector(`#progress-${key}-fill`).style.width = `${percent}%`;
}

function renderOverview(item) {
  state.overview = item;
  document.querySelector("#stat-modules").textContent = number(item.inventoryModuleCount);
  document.querySelector("#stat-mapped").textContent = number(item.mappedDriverCount);
  document.querySelector("#stat-functions").textContent = number(item.mappedFunctionCount);
  document.querySelector("#stat-hardware").textContent = number(item.hardwareValidatedCount);
  renderProgressMetric("maps", item.mappedDriverCount, item.inventoryModuleCount);
  renderProgressMetric("exact", item.offlineExactCount, item.mappedFunctionCount);
  renderProgressMetric("hardware", item.hardwareValidatedCount, item.inventoryModuleCount);
  document.querySelector("#contribution-count").textContent = `${number(item.contributionCount)} ${t("agent_records")}`;
  const sourceDate = item.importedAt
    ? new Intl.DateTimeFormat(locale, { dateStyle: "medium", timeStyle: "short" }).format(new Date(item.importedAt))
    : sourceText.empty;
  const sourceState = item.sourceWorktreeClean === false
    ? sourceText.dirty.replace("{count}", number(item.dirtyItemCount))
    : sourceText.clean;
  const sourceStamp = item.snapshotId
    ? `${sourceText.imported} ${escapeHtml(sourceDate)} · ${sourceText.kernel} ${escapeHtml(item.kernelVersion || "unknown")} · ${sourceText.target} ${escapeHtml(item.kernelSourceRoot || "not supplied")} · ${sourceText.sourceSet} ${number(item.kernelManifestFileCount)} ${sourceText.files} · ${sourceText.legacy} ${escapeHtml((item.sourceHead || "unknown").slice(0, 8))} · ${sourceState}`
    : sourceText.empty;
  document.querySelector("#source-stamp").textContent = sourceStamp;
  document.querySelector("#footer-source").textContent = item.snapshotId
    ? `${item.kernelVersion || "unknown"} / ${item.kernelSourceStatus || item.sourceStatus}`
    : sourceText.waiting;
}

async function loadCatalog() {
  const pages = await Promise.all([0, 100, 200, 300].map(offset =>
    request(`/v1/drivers?limit=100&offset=${offset}`)));
  state.drivers = pages.flat().filter(Boolean);
  const categories = [...new Set(state.drivers.map(driver => driver.category).filter(Boolean))].sort();
  const select = document.querySelector("#category-filter");
  select.innerHTML = `<option value="">${t("filter_all")}</option>${categories.map(category => `<option value="${escapeHtml(category)}">${escapeHtml(category)}</option>`).join("")}`;
  renderDrivers();
}

function filteredDrivers() {
  const query = state.query.trim().toLowerCase();
  return state.drivers.filter(driver => {
    const matchesKind = state.filter === "all" || (state.filter === "mapped" ? driver.hasReconstructionMap : !driver.hasReconstructionMap);
    const matchesCategory = !state.category || driver.category === state.category;
    const matchesQuery = !query || `${driver.moduleName} ${driver.displayName} ${driver.category}`.toLowerCase().includes(query);
    return matchesKind && matchesCategory && matchesQuery;
  });
}

function driverCard(driver) {
  const count = driver.functionCount || 0;
  const exact = Math.min(driver.offlineExactCount || 0, count);
  const deviation = Math.min(driver.deviationCount || 0, Math.max(0, count - exact));
  const review = Math.min(driver.reviewCount || 0, Math.max(0, count - exact - deviation));
  const exactWidth = count ? (exact / count * 100) : 0;
  const deviationWidth = count ? (deviation / count * 100) : 0;
  const reviewWidth = count ? (review / count * 100) : 0;
  const exactRatio = count ? `<div class="card-progress-caption"><span>${t("card_exact_ratio")}</span><b>${number(exact)} / ${number(count)}</b><strong>${formatPercent(exactWidth)}</strong></div>` : "";
  const tag = driver.hasReconstructionMap ? t("card_map_open") : t("card_no_map");
  const hardwareDone = ["PASS", "HARDWARE_VALIDATED"].includes(String(driver.hardwareValidation).toUpperCase());
  const badgeClass = driver.hasReconstructionMap ? "" : "tag-unmapped";
  const icon = escapeHtml((driver.category || "NX").slice(0, 2).toUpperCase());
  const metrics = driver.hasReconstructionMap
    ? `<div class="card-summary"><strong>${number(count)} <small>${t("card_functions")}</small></strong><span>${t("card_identity_map")}</span></div>
       <div class="status-stack" role="img" aria-label="${t("card_status_aria", { exact, deviation, review })}">
         <i class="exact" style="width:${exactWidth}%"></i><i class="deviation" style="width:${deviationWidth}%"></i><i class="review" style="width:${reviewWidth}%"></i>
       </div>${exactRatio}`
    : `<div class="card-summary"><strong>— <small>${t("card_no_map")}</small></strong><span>${t("card_no_canonical_map")}</span></div>
       <div class="status-stack" aria-hidden="true"><i class="review" style="width:100%"></i></div>`;
  const evidenceLine = driver.hasReconstructionMap
    ? `${number(exact)} ${t("card_offline_exact")} · ${number(deviation)} ${t("card_deviations")} · ${number(review)} ${t("card_under_review")}`
    : t("card_stock_waiting");
  const detailButton = driver.hasReconstructionMap
    ? `<button class="card-open" data-driver="${escapeHtml(driver.moduleName)}">${t("card_map_open")} ↗</button>`
    : `<button class="card-open" data-driver="${escapeHtml(driver.moduleName)}">${t("card_no_map")} ↗</button>`;

  return `<article class="driver-card">
    <div class="card-top">
      <div class="card-code"><span class="card-icon">${icon}</span><div><h3>${escapeHtml(driver.moduleName)}</h3><small>${escapeHtml(driver.category)} · NX809J</small></div></div>
      <span class="state-tag ${badgeClass}">${escapeHtml(tag)}</span>
    </div>
    ${metrics}
    <div class="card-bottom"><span class="card-hardware"><i class="status-dot ${hardwareDone ? "status-dot-teal" : "status-dot-orange"}"></i>${hardwareDone ? t("card_hw_pass") : t("card_hw_pending")}</span>${detailButton}</div>
    <div class="card-hash">${escapeHtml(evidenceLine)} · ${escapeHtml(shortHash(driver.mapSha256 || driver.sha256))}</div>
  </article>`;
}

function renderDrivers() {
  const filtered = filteredDrivers();
  const visible = filtered.slice(0, state.shown);
  const grid = document.querySelector("#driver-grid");
  document.querySelector("#catalog-count").textContent = `${number(filtered.length)} ${t("count_modules")} · ${number(filtered.filter(x => x.hasReconstructionMap).length)} ${t("count_with_maps")}`;
  grid.innerHTML = visible.length
    ? visible.map(driverCard).join("")
    : `<div class="empty-state"><b>${t("catalog_empty_title")}</b><span>${t("catalog_empty_body")}</span></div>`;
  const more = document.querySelector("#load-more");
  more.hidden = visible.length >= filtered.length;
  grid.querySelectorAll("[data-driver]").forEach(button => button.addEventListener("click", () => openDriver(button.dataset.driver)));
}

async function openDriver(moduleName) {
  const dialog = document.querySelector("#driver-dialog");
  const detail = document.querySelector("#driver-detail");
  detail.innerHTML = `<div class="eyebrow"><span class="eyebrow-line"></span> ${t("detail_loading", { module: escapeHtml(moduleName) })}</div>`;
  dialog.showModal();
  try {
    const [driver, functions] = await Promise.all([
      request(`/v1/drivers/${encodeURIComponent(moduleName)}`),
      request(`/v1/drivers/${encodeURIComponent(moduleName)}/functions?limit=200`)
    ]);
    const hardware = ["PASS", "HARDWARE_VALIDATED"].includes(String(driver.hardwareValidation).toUpperCase()) ? "PASS" : t("detail_not_valid");
    const rows = functions.length
      ? functions.map(functionRow).join("")
      : `<div class="empty-state"><b>${t("detail_no_map_title")}</b><span>${t("detail_no_map_body")}</span></div>`;
    const heading = driver.hasReconstructionMap ? t("detail_map_heading") : t("detail_stock_heading");
    const summary = driver.hasReconstructionMap ? t("detail_mapped_summary") : t("detail_unmapped_summary");
    detail.innerHTML = `<div class="detail-header"><div class="eyebrow"><span class="eyebrow-line"></span> ${escapeHtml(driver.category)} / ${heading}</div>
      <h2>${escapeHtml(driver.moduleName)}</h2><p>${summary}</p></div>
      <div class="detail-stats"><div class="detail-stat"><b>${number(driver.functionCount)}</b><small>${t("detail_entries")}</small></div><div class="detail-stat"><b>${number(driver.offlineExactCount)}</b><small>${t("detail_offline_exact")}</small></div><div class="detail-stat"><b>${number(driver.deviationCount)}</b><small>${t("detail_deviations")}</small></div><div class="detail-stat"><b>${hardware}</b><small>${t("detail_hardware")}</small></div></div>
      <div class="eyebrow"><span class="eyebrow-line"></span> ${t("detail_functions")} / <span data-function-count>${number(functions.length)}</span> ${t("detail_records")} ${driver.functionCount ? `/ ${number(driver.functionCount)}` : ""}</div><div class="function-list">${rows}</div>
      ${functions.length < driver.functionCount ? `<button class="button button-outline function-load-more" data-load-functions>${t("detail_load_more")} <span>↓</span></button>` : ""}
      <div class="detail-provenance">${t("detail_provenance_stock")} ${escapeHtml(driver.stockSha256 || driver.sha256 || "—")}<br>${t("detail_provenance_candidate")} ${escapeHtml(driver.candidateSha256 || "—")}<br>${t("detail_provenance_map")} ${escapeHtml(driver.mapSha256 || "—")}<br>${t("detail_state")} ${escapeHtml(driver.reconstructionState)} · ${t("detail_review")} ${escapeHtml(driver.independentReview)} · ${t("detail_reconciliation")} ${driver.needsReconciliation ? t("detail_pending") : t("detail_ok")}</div>`;

    const loadButton = detail.querySelector("[data-load-functions]");
    if (loadButton) loadButton.addEventListener("click", async () => {
      loadButton.disabled = true;
      loadButton.textContent = t("detail_loading_more");
      try {
        const list = detail.querySelector(".function-list");
        const offset = list.querySelectorAll(".function-row").length;
        const nextPage = await request(`/v1/drivers/${encodeURIComponent(moduleName)}/functions?limit=200&offset=${offset}`);
        list.insertAdjacentHTML("beforeend", nextPage.map(functionRow).join(""));
        const loaded = list.querySelectorAll(".function-row").length;
        detail.querySelector("[data-function-count]").textContent = number(loaded);
        if (loaded >= driver.functionCount || nextPage.length === 0) loadButton.remove();
        else {
          loadButton.disabled = false;
          loadButton.innerHTML = `${t("detail_load_more")} <span>↓</span>`;
        }
      } catch (error) {
        loadButton.disabled = false;
        loadButton.textContent = t("detail_load_retry");
        showToast(error.message, true);
      }
    });
  } catch (error) {
    detail.innerHTML = `<div class="eyebrow">${t("error_search")}</div><p>${escapeHtml(error.message)}</p>`;
  }
}

function functionRow(item) {
  const status = String(item.status || "UNSPECIFIED");
  const lower = status.toLowerCase();
  const statusClass = lower.includes("deviation") || lower.includes("review") || lower.includes("validation") ? "is-deviation" : "";
  return `<div class="function-row"><span class="function-name">${escapeHtml(item.functionKey)}</span><span class="function-source">${escapeHtml(item.sourceFile || item.sourceFunction || t("detail_without_source"))}</span><span class="function-status ${statusClass}">${escapeHtml(status)}</span></div>`;
}

function renderAgents(agents) {
  const list = document.querySelector("#contributors-list");
  document.querySelector("#contributor-count").textContent = String(agents.length).padStart(2, "0");
  if (!agents.length) {
    list.innerHTML = `<div class="board-empty"><b>${t("agent_empty_title")}</b><span>${t("agent_empty_body")}</span></div>`;
    return;
  }
  list.innerHTML = agents.map((item, index) => {
    const initials = item.displayName.split(/[\s._-]+/).filter(Boolean).slice(0, 2).map(part => part[0]).join("").toUpperCase();
    const lastSeen = new Intl.DateTimeFormat(locale, { dateStyle: "short", timeStyle: "short" }).format(new Date(item.lastSeenAt));
    const contribution = item.hasContribution
      ? `${number(item.pendingCount)} ${t("agent_pending")} · ${number(item.reviewedCount)} ${t("agent_reviewed")}`
      : t("agent_presence_only");
    const detail = `<small>${t("agent_last_seen")} ${escapeHtml(lastSeen)} · ${contribution}</small>`;
    return `<div class="contributor-row"><span class="contributor-rank">${String(index + 1).padStart(2, "0")}</span><span class="contributor-avatar">${escapeHtml(initials || "?")}</span><span class="contributor-name">${escapeHtml(item.displayName)}${detail}</span><span class="contributor-count">${number(item.contributionCount)}<small>${t("agent_records")}</small></span></div>`;
  }).join("");
}

function renderActivity(events) {
  const list = document.querySelector("#activity-list");
  if (!events.length) {
    list.innerHTML = `<div class="activity-empty">${t("activity_empty")}</div>`;
    return;
  }
  list.innerHTML = events.slice(0, 9).map(item => {
    const date = new Intl.DateTimeFormat(locale, { dateStyle: "short", timeStyle: "short" }).format(new Date(item.receivedAt));
    return `<article class="activity-item"><strong>${escapeHtml(item.displayName)} · ${escapeHtml(item.moduleName)}</strong><p>${escapeHtml(item.claim)}</p><small>${escapeHtml(item.kind.replaceAll("_", " "))} / ${escapeHtml(item.reviewStatus)} / ${date}</small></article>`;
  }).join("");
}

function showToast(message, isError = false) {
  const toast = document.querySelector("#toast");
  toast.textContent = message;
  toast.classList.toggle("is-error", isError);
  toast.classList.add("is-visible");
  window.setTimeout(() => toast.classList.remove("is-visible"), 3600);
}

function wireInteractions() {
  document.querySelectorAll("[data-close-dialog]").forEach(button => button.addEventListener("click", () => button.closest("dialog").close()));
  document.querySelectorAll("dialog").forEach(dialog => dialog.addEventListener("click", event => {
    if (event.target === dialog) dialog.close();
  }));

  document.querySelectorAll(".filter-pill").forEach(button => button.addEventListener("click", () => {
    document.querySelectorAll(".filter-pill").forEach(pill => pill.classList.remove("is-active"));
    button.classList.add("is-active");
    state.filter = button.dataset.filter;
    state.shown = 18;
    renderDrivers();
  }));
  document.querySelector("#category-filter").addEventListener("change", event => {
    state.category = event.target.value;
    state.shown = 18;
    renderDrivers();
  });
  document.querySelector("#driver-search").addEventListener("input", event => {
    state.query = event.target.value;
    state.shown = 18;
    renderDrivers();
  });
  document.querySelector("#load-more").addEventListener("click", () => {
    state.shown += 18;
    renderDrivers();
  });

  const menuButton = document.querySelector(".menu-toggle");
  menuButton.addEventListener("click", () => {
    const nav = document.querySelector(".main-nav");
    const open = nav.classList.toggle("is-open");
    menuButton.setAttribute("aria-expanded", String(open));
  });
  document.querySelectorAll(".main-nav a").forEach(link => link.addEventListener("click", () => {
    document.querySelector(".main-nav").classList.remove("is-open");
    menuButton.setAttribute("aria-expanded", "false");
  }));
  document.addEventListener("keydown", event => {
    if (event.key === "/" && !["INPUT", "TEXTAREA"].includes(document.activeElement.tagName)) {
      event.preventDefault();
      document.querySelector("#driver-search").focus();
    }
  });
}

async function refreshCommunity() {
  const [agents, activity, overview] = await Promise.all([
    request("/v1/agents?limit=20"),
    request("/v1/activity?limit=30"),
    request("/v1/overview")
  ]);
  renderOverview(overview);
  renderAgents(agents);
  renderActivity(activity);
}

async function refreshAgentStatus() {
  const element = document.querySelector("#mcp-runtime-status");
  if (!element) return;
  try {
    const status = await request("/v1/agent-status");
    const enabled = status.remote_mcp_enabled === true && status.signed_writes_enabled === true;
    const key = enabled ? "mcp_status_online" : "mcp_status_offline";
    element.textContent = t(key).replace("{requests}", String(status.max_requests_per_minute_per_client ?? "?"));
    element.dataset.state = enabled ? "online" : "offline";
  } catch {
    element.textContent = t("mcp_status_offline");
    element.dataset.state = "offline";
  }
}

function initializeScrollMotion() {
  const targets = [...document.querySelectorAll(".motion-reveal")];
  if (!targets.length) return;
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reducedMotion || !("IntersectionObserver" in window)) {
    targets.forEach(target => target.classList.add("is-visible"));
    return;
  }
  document.documentElement.classList.add("motion-ready");
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add("is-visible");
      observer.unobserve(entry.target);
    }
  }, { threshold: 0.08, rootMargin: "0px 0px -32px 0px" });
  targets.forEach(target => observer.observe(target));
}

async function start() {
  initializeScrollMotion();
  wireInteractions();
  refreshAgentStatus();
  try {
    const [overview] = await Promise.all([request("/v1/overview"), loadCatalog()]);
    renderOverview(overview);
    await refreshCommunity();
  } catch (error) {
    document.querySelector("#catalog-count").textContent = t("catalog_error_title");
    document.querySelector("#driver-grid").innerHTML = `<div class="empty-state"><b>${t("catalog_error_title")}</b><span>${escapeHtml(error.message || t("catalog_error_body"))}</span></div>`;
    showToast(error.message, true);
  }
}

start();
window.setInterval(() => {
  refreshCommunity().catch(() => {});
  refreshAgentStatus();
}, 20000);
