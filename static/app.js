/* Synthetic Survey Engine v2 — Live Interactive Web UI */

const STATE = {
  data: null,
  activeTab: "overview",
  studioDraft: {
    name: "Aarav_Tech",
    age: 28,
    occupation: "software engineer",
    interests: "technology",
    budget: "medium",
    psychology: {
      risk_taking: "medium",
      price_sensitivity: "medium",
      brand_loyalty: "medium",
      technology_adoption: "high",
    },
  },
  lastJourneySim: null,
  lastOrchestrator: null,
  selectedAgentStage: null,
  selectedExpReport: null,
};

const SOURCE_LABELS = {
  random: { label: "Random Single", color: "#4f46e5" },
  custom: { label: "Custom Builder", color: "#06b6d4" },
  batch: { label: "Batch Cohort", color: "#10b981" },
  panel: { label: "Multi-Agent Panel", color: "#8b5cf6" },
  funnel: { label: "Funnel Sim", color: "#f59e0b" },
  dashboard: { label: "Cohort Dashboard", color: "#ec4899" },
  experiment: { label: "Experiments", color: "#14b8a6" },
};

const BEHAVIOR_COLORS = {
  "Price Conscious": "#f59e0b",
  "Technology Focused": "#4f46e5",
  "Value Focused": "#10b981",
  "Convenience Focused": "#06b6d4",
};

const LEVEL_PCT = { low: 33, medium: 66, high: 100 };

/* ---------------- API Helpers ---------------- */
async function api(url, method = "GET", body = null) {
  const opts = { method, headers: { "Content-Type": "application/json" } };
  if (body !== null) opts.body = JSON.stringify(body);
  const res = await fetch(url, opts);
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(errText || `HTTP ${res.status}`);
  }
  return res.json();
}

/* ---------------- Tooltip Helpers ---------------- */
const tooltipEl = () => document.getElementById("chartTooltip");

function bindTooltips(container) {
  const tip = tooltipEl();
  container.querySelectorAll("[data-tip]").forEach((el) => {
    el.addEventListener("mouseenter", (e) => {
      tip.textContent = el.getAttribute("data-tip");
      tip.classList.add("visible");
      moveTip(e);
    });
    el.addEventListener("mousemove", moveTip);
    el.addEventListener("mouseleave", () => {
      tip.classList.remove("visible");
    });
  });
}

function moveTip(e) {
  const tip = tooltipEl();
  tip.style.left = `${e.clientX + 14}px`;
  tip.style.top = `${e.clientY - 12}px`;
}

/* ---------------- Navigation & Theme ---------------- */
function switchTab(tabName) {
  STATE.activeTab = tabName;
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === tabName);
  });
  document.querySelectorAll(".tab-panel").forEach((panel) => {
    panel.classList.toggle("active", panel.id === `tab-${tabName}`);
  });
}

function initNavigation() {
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  document.getElementById("btnThemeToggle").addEventListener("click", () => {
    const root = document.documentElement;
    const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
  });
}

/* ---------------- Telemetry & Sidebar Inspector ---------------- */
function renderTelemetry() {
  const d = STATE.data;
  if (!d) return;
  const p = d.active_persona;
  const idx = d.active_indexes;
  const reg = d.registry;

  // Personas Created KPI
  document.getElementById("kpiTotalPersonas").textContent = reg.total_personas.toLocaleString();
  document.getElementById("kpiSourceSplit").textContent = `${reg.interactive_personas} Interactive • ${reg.simulated_personas} Sim`;

  const pillsHost = document.getElementById("kpiSourcePills");
  pillsHost.innerHTML = Object.entries(reg.by_source)
    .filter(([, count]) => count > 0)
    .map(([src, count]) => {
      const info = SOURCE_LABELS[src] || { label: src, color: "#64748b" };
      return `<span class="mini-src-pill" style="border-left:3px solid ${info.color}">${info.label}: <strong>${count}</strong></span>`;
    })
    .join("");
  if (!pillsHost.innerHTML) {
    pillsHost.innerHTML = `<span class="mini-src-pill">Ready to create</span>`;
  }

  // Active Persona KPI
  document.getElementById("kpiActiveName").textContent = `${p.name} (${p.age}y)`;
  document.getElementById("kpiActiveBehavior").textContent = p.behavior;
  document.getElementById("kpiActiveMeta").textContent = `${p.occupation} • ${p.interests} • ${p.budget} budget`;

  // Conversion Index
  document.getElementById("kpiConvIndex").textContent = `${idx.conversion_index}%`;
  document.getElementById("kpiCohortConv").textContent = `Cohort: ${reg.cohort_avg_conversion}%`;
  document.getElementById("barConvIndex").style.width = `${idx.conversion_index}%`;

  // Feature Acceptance Index
  document.getElementById("kpiFeatIndex").textContent = `${idx.feature_acceptance_index}%`;
  document.getElementById("kpiFeatScoreRaw").textContent = `${idx.avg_feature_rating} / 5.0`;
  document.getElementById("barFeatIndex").style.width = `${idx.feature_acceptance_index}%`;

  // Friction Risk Index
  const risk = idx.friction_risk_index;
  document.getElementById("kpiFrictionIndex").textContent = `${risk}%`;
  document.getElementById("barFrictionIndex").style.width = `${risk}%`;
  const riskBadge = document.getElementById("kpiRiskLevel");
  if (risk < 35) {
    riskBadge.textContent = "Low Risk";
    riskBadge.className = "kpi-badge badge-emerald";
  } else if (risk < 55) {
    riskBadge.textContent = "Moderate Risk";
    riskBadge.className = "kpi-badge badge-amber";
  } else {
    riskBadge.textContent = "Elevated Risk";
    riskBadge.className = "kpi-badge badge-rose";
  }

  // Sidebar Inspector
  document.getElementById("inspectorIdPill").textContent = `#${d.active_persona_id}`;
  document.getElementById("inspectorBasics").innerHTML = `
    <div class="insp-row"><span>Name</span><strong>${escapeHtml(p.name)}</strong></div>
    <div class="insp-row"><span>Age</span><strong>${p.age} yrs</strong></div>
    <div class="insp-row"><span>Occupation</span><strong>${escapeHtml(p.occupation)}</strong></div>
    <div class="insp-row"><span>Interest</span><strong>${escapeHtml(p.interests)}</strong></div>
    <div class="insp-row"><span>Budget</span><strong>${escapeHtml(p.budget)}</strong></div>
    <div class="insp-row"><span>Behavior</span><strong>${escapeHtml(p.behavior)}</strong></div>
  `;

  const psych = p.psychology || {};
  const traitLabels = [
    ["risk_taking", "Risk Taking", "#4f46e5"],
    ["price_sensitivity", "Price Sensitivity", "#f59e0b"],
    ["brand_loyalty", "Brand Loyalty", "#10b981"],
    ["technology_adoption", "Tech Adoption", "#06b6d4"],
  ];
  document.getElementById("inspectorTraits").innerHTML = traitLabels
    .map(([key, label, color]) => {
      const val = psych[key] || "medium";
      const pct = LEVEL_PCT[val] || 66;
      return `
        <div>
          <div class="trait-item-head">
            <span>${label}</span>
            <strong style="color:${color}">${val}</strong>
          </div>
          <div class="progress-track">
            <div class="progress-fill" style="width:${pct}%; background:${color}"></div>
          </div>
        </div>
      `;
    })
    .join("");
}

/* ---------------- Overview & Indexes Charts ---------------- */
function renderOverview() {
  const d = STATE.data;
  if (!d) return;
  const reg = d.registry;

  document.getElementById("overviewTotalBadge").textContent = `${reg.total_personas} Total Personas`;

  renderCreationDonut(reg.by_source, reg.total_personas);
  renderRadarChart(d.active_indexes, reg.cohort_radar);

  renderHorizontalBars(
    "chartBehaviorBars",
    Object.entries(reg.by_behavior).map(([k, v]) => ({
      label: k,
      value: v,
      color: BEHAVIOR_COLORS[k] || "#4f46e5",
    })),
    reg.total_personas
  );

  renderHorizontalBars(
    "chartOccupationBars",
    Object.entries(reg.by_occupation)
      .sort((a, b) => b[1] - a[1])
      .map(([k, v]) => ({ label: k, value: v, color: "#6366f1" })),
    reg.total_personas
  );

  document.getElementById("budgetSummaryPills").innerHTML = ["low", "medium", "high"]
    .map((b) => `<span class="mini-src-pill">Budget ${b}: <strong>${reg.by_budget[b] || 0}</strong></span>`)
    .join("");

  renderHorizontalBars(
    "chartAgeBars",
    Object.entries(reg.age_buckets).map(([k, v]) => ({
      label: `${k} yrs`,
      value: v,
      color: "#0891b2",
    })),
    reg.total_personas
  );

  document.getElementById("interestSummaryPills").innerHTML = Object.entries(reg.by_interest)
    .sort((a, b) => b[1] - a[1])
    .map(([k, v]) => `<span class="mini-src-pill">${k}: <strong>${v}</strong></span>`)
    .join("");

  renderRegistryTable();
}

function renderCreationDonut(bySource, total) {
  const host = document.getElementById("chartCreationDonut");
  const legendHost = document.getElementById("creationLegend");

  const entries = Object.entries(SOURCE_LABELS).map(([key, meta]) => ({
    key,
    label: meta.label,
    color: meta.color,
    value: bySource[key] || 0,
  }));

  const cx = 100;
  const cy = 100;
  const r = 74;
  const circ = 2 * Math.PI * r;
  let offset = 0;

  const slices = entries
    .filter((e) => e.value > 0)
    .map((e) => {
      const frac = total > 0 ? e.value / total : 0;
      const dash = frac * circ;
      const svgSlice = `
        <circle cx="${cx}" cy="${cy}" r="${r}" fill="none"
          stroke="${e.color}" stroke-width="26"
          stroke-dasharray="${dash.toFixed(2)} ${(circ - dash).toFixed(2)}"
          stroke-dashoffset="${(-offset).toFixed(2)}"
          transform="rotate(-90 ${cx} ${cy})"
          data-tip="${e.label}: ${e.value} personas (${(frac * 100).toFixed(1)}%)"
          style="cursor:pointer; transition: stroke-width 0.15s;"
        />
      `;
      offset += dash;
      return svgSlice;
    })
    .join("");

  host.innerHTML = `
    <svg viewBox="0 0 200 200" width="200" height="200">
      <circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="var(--border)" stroke-width="26" />
      ${slices}
      <text x="${cx}" y="${cy - 4}" text-anchor="middle" fill="var(--text-main)" font-size="24" font-weight="800">${total}</text>
      <text x="${cx}" y="${cy + 16}" text-anchor="middle" fill="var(--text-muted)" font-size="11" font-weight="600">PERSONAS</text>
    </svg>
  `;
  bindTooltips(host);

  legendHost.innerHTML = entries
    .map((e) => {
      const pct = total > 0 ? ((e.value / total) * 100).toFixed(1) : "0.0";
      return `
        <div class="legend-row">
          <div class="legend-left">
            <span class="legend-swatch" style="background:${e.color}"></span>
            <span>${e.label}</span>
          </div>
          <strong>${e.value} <span style="color:var(--text-muted);font-weight:500">(${pct}%)</span></strong>
        </div>
      `;
    })
    .join("");
}

function renderRadarChart(activeIdx, cohortRadar) {
  const host = document.getElementById("chartRadar");
  const axes = [
    { key: "risk_appetite_index", cKey: "risk_taking", label: "Risk Appetite" },
    { key: "price_sensitivity_index", cKey: "price_sensitivity", label: "Price Sensitivity" },
    { key: "brand_loyalty_index", cKey: "brand_loyalty", label: "Brand Loyalty" },
    { key: "tech_readiness_index", cKey: "technology_adoption", label: "Tech Readiness" },
    { key: "conversion_index", cKey: "conversion_index", label: "Conversion" },
    { key: "feature_acceptance_index", cKey: "feature_acceptance_index", label: "Feature Fit" },
  ];

  const size = 270;
  const cx = size / 2;
  const cy = size / 2;
  const maxR = 88;
  const n = axes.length;

  const pt = (idx, pct) => {
    const angle = (Math.PI * 2 * idx) / n - Math.PI / 2;
    const rad = (pct / 100) * maxR;
    return [cx + Math.cos(angle) * rad, cy + Math.sin(angle) * rad];
  };

  const rings = [25, 50, 75, 100]
    .map((lvl) => {
      const pts = axes.map((_, i) => pt(i, lvl).join(",")).join(" ");
      return `<polygon points="${pts}" fill="none" stroke="var(--border-strong)" stroke-width="1" stroke-dasharray="${lvl === 100 ? "none" : "3 3"}" />`;
    })
    .join("");

  const spokes = axes
    .map((ax, i) => {
      const [x, y] = pt(i, 100);
      const [lx, ly] = pt(i, 121);
      return `
        <line x1="${cx}" y1="${cy}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" stroke="var(--border)" stroke-width="1" />
        <text x="${lx.toFixed(1)}" y="${(ly + 4).toFixed(1)}" text-anchor="middle" fill="var(--text-secondary)" font-size="10.5" font-weight="600">${ax.label}</text>
      `;
    })
    .join("");

  const cohortPts = axes.map((ax, i) => pt(i, cohortRadar[ax.cKey] || 50).join(",")).join(" ");
  const activePts = axes.map((ax, i) => pt(i, activeIdx[ax.key] || 50).join(",")).join(" ");

  const activeDots = axes
    .map((ax, i) => {
      const val = activeIdx[ax.key] || 0;
      const cVal = cohortRadar[ax.cKey] || 0;
      const [x, y] = pt(i, val);
      return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="4.5" fill="var(--indigo)" stroke="#fff" stroke-width="1.5"
        data-tip="${ax.label}: Active ${val}% vs Cohort ${cVal}%" style="cursor:pointer" />`;
    })
    .join("");

  host.innerHTML = `
    <svg viewBox="0 0 ${size} ${size}" width="280" height="270">
      ${rings}
      ${spokes}
      <polygon points="${cohortPts}" fill="rgba(16,185,129,0.12)" stroke="#10b981" stroke-width="2" stroke-dasharray="4 3" />
      <polygon points="${activePts}" fill="rgba(79,70,229,0.22)" stroke="#4f46e5" stroke-width="2.4" />
      ${activeDots}
    </svg>
  `;
  bindTooltips(host);
}

function renderHorizontalBars(hostId, items, totalForPct) {
  const host = document.getElementById(hostId);
  if (!items.length) {
    host.innerHTML = `<div class="muted-empty">No data yet</div>`;
    return;
  }
  const maxVal = Math.max(...items.map((i) => i.value), 1);
  const rowH = 30;
  const width = 360;
  const height = items.length * rowH + 10;

  const rows = items
    .map((item, idx) => {
      const y = idx * rowH + 6;
      const barMax = 166;
      const w = Math.max(4, (item.value / maxVal) * barMax);
      const pct = totalForPct ? ((item.value / totalForPct) * 100).toFixed(0) : "";
      const suffix = totalForPct ? `${item.value} (${pct}%)` : `${item.value}`;
      return `
        <g data-tip="${item.label}: ${suffix}" style="cursor:pointer">
          <text x="2" y="${y + 15}" fill="var(--text-secondary)" font-size="11" font-weight="600">${escapeHtml(truncate(item.label, 22))}</text>
          <rect x="142" y="${y + 4}" width="${barMax}" height="14" rx="7" fill="var(--bg-subtle)" />
          <rect x="142" y="${y + 4}" width="${w.toFixed(1)}" height="14" rx="7" fill="${item.color}" />
          <text x="316" y="${y + 15}" fill="var(--text-main)" font-size="11.5" font-weight="700">${item.value}</text>
        </g>
      `;
    })
    .join("");

  host.innerHTML = `<svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}">${rows}</svg>`;
  bindTooltips(host);
}

function renderRegistryTable() {
  const d = STATE.data;
  if (!d) return;
  const srcFilter = document.getElementById("registrySourceFilter").value;
  const behFilter = document.getElementById("registryBehaviorFilter").value;
  const rows = d.registry.recent_personas.filter((p) => {
    if (srcFilter !== "all" && p.source !== srcFilter) return false;
    if (behFilter !== "all" && p.behavior !== behFilter) return false;
    return true;
  });

  const tbody = document.getElementById("registryTableBody");
  if (!rows.length) {
    tbody.innerHTML = `<tr><td colspan="11" style="text-align:center;color:var(--text-muted);padding:18px;">No matching personas in registry.</td></tr>`;
    return;
  }

  tbody.innerHTML = rows
    .map((p) => {
      const isAct = p.id === d.active_persona_id;
      const srcInfo = SOURCE_LABELS[p.source] || { label: p.source, color: "#64748b" };
      return `
        <tr class="${isAct ? "active-row" : ""}" onclick="selectPersonaFromRegistry(${p.id})">
          <td><strong>#${p.id}</strong></td>
          <td><strong>${escapeHtml(p.name)}</strong></td>
          <td><span class="mini-src-pill" style="border-left:3px solid ${srcInfo.color}">${srcInfo.label}</span></td>
          <td>${p.age}</td>
          <td style="text-transform:capitalize">${escapeHtml(p.occupation)}</td>
          <td style="text-transform:capitalize">${escapeHtml(p.interests)}</td>
          <td style="text-transform:capitalize">${escapeHtml(p.budget)}</td>
          <td><span class="kpi-badge badge-cyan">${escapeHtml(p.behavior)}</span></td>
          <td><strong>${p.conversion_index}%</strong></td>
          <td>${p.avg_feature_rating}/5</td>
          <td><button class="btn btn-sm ${isAct ? "btn-primary" : "btn-secondary"}" type="button">${isAct ? "Active" : "Activate"}</button></td>
        </tr>
      `;
    })
    .join("");
}

async function selectPersonaFromRegistry(personaId) {
  try {
    STATE.data = await api(`/api/persona/select/${personaId}`, "POST");
    STATE.lastJourneySim = null;
    renderAll();
  } catch (err) {
    console.error(err);
  }
}

/* ---------------- Persona Studio (Live Preview + Builder) ---------------- */
function initStudioControls() {
  const meta = STATE.data.metadata;
  const draft = STATE.studioDraft;

  const makePills = (hostId, list, current, onPick) => {
    const host = document.getElementById(hostId);
    host.innerHTML = list
      .map((val) => `<button type="button" class="choice-pill ${val === current ? "selected" : ""}" data-val="${val}">${val}</button>`)
      .join("");
    host.querySelectorAll(".choice-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        host.querySelectorAll(".choice-pill").forEach((b) => b.classList.remove("selected"));
        btn.classList.add("selected");
        onPick(btn.dataset.val);
        triggerStudioPreview();
      });
    });
  };

  makePills("pillOccupation", meta.occupations, draft.occupation, (v) => (draft.occupation = v));
  makePills("pillInterest", meta.interests, draft.interests, (v) => (draft.interests = v));
  makePills("pillBudget", meta.budgets, draft.budget, (v) => (draft.budget = v));

  const psychTraits = [
    ["risk_taking", "Risk Taking"],
    ["price_sensitivity", "Price Sensitivity"],
    ["brand_loyalty", "Brand Loyalty"],
    ["technology_adoption", "Tech Adoption"],
  ];
  const psychHost = document.getElementById("psychControls");
  psychHost.innerHTML = psychTraits
    .map(([key, label]) => {
      const cur = draft.psychology[key];
      return `
        <div class="psych-card" data-trait="${key}">
          <div class="psych-card-title">${label}</div>
          <div class="level-seg">
            ${meta.levels
              .map(
                (lvl) =>
                  `<button type="button" class="level-btn ${lvl === cur ? "selected" : ""}" data-lvl="${lvl}">${lvl}</button>`
              )
              .join("")}
          </div>
        </div>
      `;
    })
    .join("");

  psychHost.querySelectorAll(".psych-card").forEach((card) => {
    const trait = card.dataset.trait;
    card.querySelectorAll(".level-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        card.querySelectorAll(".level-btn").forEach((b) => b.classList.remove("selected"));
        btn.classList.add("selected");
        draft.psychology[trait] = btn.dataset.lvl;
        triggerStudioPreview();
      });
    });
  });

  document.getElementById("inputName").addEventListener("input", (e) => {
    draft.name = e.target.value;
    triggerStudioPreview();
  });

  document.getElementById("inputAge").addEventListener("input", (e) => {
    draft.age = Number(e.target.value);
    document.getElementById("lblAgeVal").textContent = draft.age;
    triggerStudioPreview();
  });

  document.getElementById("customPersonaForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    STATE.data = await api("/api/persona/custom", "POST", STATE.studioDraft);
    STATE.lastJourneySim = null;
    renderAll();
    switchTab("overview");
  });

  document.getElementById("btnStudioRandom").addEventListener("click", () => {
    const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
    draft.name = `user_${Math.floor(100 + Math.random() * 899)}`;
    draft.age = Math.floor(18 + Math.random() * 43);
    draft.occupation = pick(meta.occupations);
    draft.interests = pick(meta.interests);
    draft.budget = pick(meta.budgets);
    Object.keys(draft.psychology).forEach((k) => {
      draft.psychology[k] = pick(meta.levels);
    });
    document.getElementById("inputName").value = draft.name;
    document.getElementById("inputAge").value = draft.age;
    document.getElementById("lblAgeVal").textContent = draft.age;
    initStudioControls();
    triggerStudioPreview();
  });

  const batchSlider = document.getElementById("inputBatchCount");
  batchSlider.addEventListener("input", (e) => {
    document.getElementById("lblBatchCount").textContent = `${e.target.value} Personas`;
  });
  document.getElementById("btnRunBatch").addEventListener("click", async () => {
    const count = Number(batchSlider.value);
    const res = await api("/api/persona/batch", "POST", { count });
    STATE.data = res.state;
    STATE.lastJourneySim = null;
    renderAll();
  });

  triggerStudioPreview();
}

async function triggerStudioPreview() {
  try {
    const res = await api("/api/persona/preview", "POST", STATE.studioDraft);
    const pp = res.preview_persona;
    const pi = res.preview_indexes;

    document.getElementById("previewBehaviorBadge").textContent = pp.behavior;
    document.getElementById("prevConvIdx").textContent = `${pi.conversion_index}%`;
    document.getElementById("prevRiskIdx").textContent = `${pi.friction_risk_index}%`;
    document.getElementById("prevTechIdx").textContent = `${pi.tech_readiness_index}%`;
    document.getElementById("prevStepsCount").textContent = `${pi.journey_steps.length} steps`;

    renderJourneyFlowDiagram("previewJourneyDiagram", pi.journey_steps, null, true);

    const branchReasons = pi.journey_steps
      .filter((s) => !s.is_base)
      .map((s) => `<strong>+${s.step}</strong> (${s.reason})`);

    document.getElementById("previewRuleExplanation").innerHTML = `
      <strong>Live Rule Engine Output:</strong>
      Occupation <code>${escapeHtml(pp.occupation)}</code> maps to behavior <strong>${escapeHtml(pp.behavior)}</strong>.
      ${
        branchReasons.length
          ? `Conditional journey branches inserted: ${branchReasons.join(", ")}.`
          : "Uses standard 6-step baseline journey."
      }
    `;
  } catch (err) {
    console.error("Preview error:", err);
  }
}

/* ---------------- Journey Flow Diagram & Funnel ---------------- */
function renderJourneyFlowDiagram(hostId, steps, simResult = null, compact = false) {
  const host = document.getElementById(hostId);
  if (!steps || !steps.length) return;

  const logMap = {};
  if (simResult && simResult.log) {
    simResult.log.forEach((entry) => {
      logMap[entry.step] = entry;
    });
  }

  const cols = compact ? 3 : 4;
  const nodeW = compact ? 168 : 192;
  const nodeH = compact ? 64 : 74;
  const gapX = compact ? 24 : 30;
  const gapY = compact ? 30 : 38;
  const padX = 16;
  const padY = 16;

  const rows = Math.ceil(steps.length / cols);
  const svgW = cols * nodeW + (cols - 1) * gapX + padX * 2;
  const svgH = rows * nodeH + (rows - 1) * gapY + padY * 2;

  const coords = steps.map((_, idx) => {
    const r = Math.floor(idx / cols);
    const cInRow = idx % cols;
    // Serpentine layout so flow snakes cleanly left->right then right->left
    const c = r % 2 === 0 ? cInRow : cols - 1 - cInRow;
    const x = padX + c * (nodeW + gapX);
    const y = padY + r * (nodeH + gapY);
    return { x, y, cx: x + nodeW / 2, cy: y + nodeH / 2, r, c };
  });

  // Edges
  const edges = [];
  for (let i = 0; i < coords.length - 1; i++) {
    const a = coords[i];
    const b = coords[i + 1];
    let x1 = a.cx;
    let y1 = a.cy;
    let x2 = b.cx;
    let y2 = b.cy;
    if (a.r === b.r) {
      if (b.x > a.x) {
        x1 = a.x + nodeW;
        x2 = b.x;
      } else {
        x1 = a.x;
        x2 = b.x + nodeW;
      }
    } else {
      y1 = a.y + nodeH;
      y2 = b.y;
    }
    edges.push(`
      <line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"
        stroke="var(--border-strong)" stroke-width="2.2" marker-end="url(#arrow-${hostId})" />
    `);
  }

  const nodes = steps
    .map((s, idx) => {
      const pos = coords[idx];
      const sim = logMap[s.step];
      let fill = "var(--bg-surface)";
      let stroke = s.is_base ? "var(--indigo)" : "#0891b2";
      let dash = s.is_base ? "" : 'stroke-dasharray="5 3"';
      let badgeBg = s.is_base ? "var(--indigo-soft)" : "var(--cyan-soft)";
      let badgeTxt = s.is_base ? "var(--indigo)" : "var(--cyan)";
      let subline = `Drop risk: ${s.drop_chance_pct}%`;

      if (sim) {
        if (sim.status === "DROPPED OFF") {
          fill = "var(--rose-soft)";
          stroke = "var(--rose)";
          dash = "";
          badgeBg = "var(--rose)";
          badgeTxt = "#fff";
          subline = `DROPPED • ${sim.seconds}s`;
        } else {
          fill = "var(--emerald-soft)";
          stroke = "var(--emerald)";
          dash = "";
          badgeBg = "var(--emerald)";
          badgeTxt = "#fff";
          subline = `DONE • ${sim.seconds}s`;
        }
      }

      return `
        <g data-tip="${s.step} | ${s.reason} | Step drop chance: ${s.drop_chance_pct}%" style="cursor:pointer">
          <rect x="${pos.x}" y="${pos.y}" width="${nodeW}" height="${nodeH}" rx="10"
            fill="${fill}" stroke="${stroke}" stroke-width="2" ${dash} />
          <rect x="${pos.x + 8}" y="${pos.y + 8}" width="22" height="18" rx="5" fill="${badgeBg}" />
          <text x="${pos.x + 19}" y="${pos.y + 20}" text-anchor="middle" fill="${badgeTxt}" font-size="10.5" font-weight="800">${idx + 1}</text>
          <text x="${pos.x + 36}" y="${pos.y + 21}" fill="var(--text-main)" font-size="11.5" font-weight="700">${escapeHtml(truncate(s.step, 19))}</text>
          <text x="${pos.x + 10}" y="${pos.y + 40}" fill="var(--text-muted)" font-size="9.8">${escapeHtml(truncate(s.reason, 30))}</text>
          <text x="${pos.x + 10}" y="${pos.y + 55}" fill="${sim ? stroke : "var(--text-secondary)"}" font-size="10.5" font-weight="700">${subline}</text>
        </g>
      `;
    })
    .join("");

  host.innerHTML = `
    <svg viewBox="0 0 ${svgW} ${svgH}" width="100%" height="${svgH}">
      <defs>
        <marker id="arrow-${hostId}" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,0 L8,4 L0,8 Z" fill="var(--border-strong)" />
        </marker>
      </defs>
      ${edges.join("")}
      ${nodes}
    </svg>
  `;
  bindTooltips(host);
}

function renderJourneyTab() {
  const d = STATE.data;
  if (!d) return;
  const p = d.active_persona;
  document.getElementById("journeyPersonaTitle").textContent = `${p.name} (${p.behavior}, ${p.budget} budget)`;
  renderJourneyFlowDiagram("mainJourneyDiagram", d.active_indexes.journey_steps, STATE.lastJourneySim, false);

  const badge = document.getElementById("journeyOutcomeBadge");
  const logHost = document.getElementById("journeyStepLog");

  if (!STATE.lastJourneySim) {
    badge.textContent = "Ready to Simulate";
    badge.className = "kpi-badge badge-indigo";
    logHost.innerHTML = `<span class="muted-empty" style="padding:4px;">Click "Run Live Journey Simulation" to animate this persona walking through the funnel.</span>`;
    return;
  }

  const res = STATE.lastJourneySim;
  if (res.completed) {
    badge.textContent = `PURCHASE COMPLETED (${res.total_seconds}s)`;
    badge.className = "kpi-badge badge-emerald";
  } else {
    badge.textContent = `DROPPED AT ${res.dropped_at} (${res.total_seconds}s)`;
    badge.className = "kpi-badge badge-rose";
  }

  logHost.innerHTML = res.log
    .map(
      (entry, i) => `
      <div class="step-log-pill ${entry.status === "DROPPED OFF" ? "dropped" : "done"}">
        ${i + 1}. ${escapeHtml(entry.step)} • ${entry.seconds}s (${entry.drop_chance_pct}% risk) — ${entry.status}
      </div>
    `
    )
    .join("");
}

async function runSingleJourneySim() {
  const res = await api("/api/journey/single", "POST");
  STATE.lastJourneySim = res.result;
  renderJourneyTab();
}

async function runFunnelSimulation() {
  const count = Number(document.getElementById("inputFunnelUsers").value);
  const res = await api("/api/journey/funnel", "POST", { count });

  document.getElementById("fTotal").textContent = res.total;
  document.getElementById("fCompleted").textContent = res.completed;
  document.getElementById("fRate").textContent = `${res.completion_rate_pct}%`;
  document.getElementById("fAvgTime").textContent = `${res.avg_time_seconds}s`;

  renderFunnelWaterfall(res.step_funnel, res.total);
  renderHorizontalBars(
    "chartFunnelBehavior",
    res.by_behavior.map((b) => ({
      label: `${b.behavior} (${b.completed}/${b.total})`,
      value: b.rate_pct,
      color: BEHAVIOR_COLORS[b.behavior] || "#4f46e5",
    })),
    null
  );

  // Update registry counters live
  STATE.data.registry = res.registry;
  renderTelemetry();
  renderOverview();
}

function renderFunnelWaterfall(steps, totalUsers) {
  const host = document.getElementById("chartFunnelWaterfall");
  if (!steps.length) {
    host.innerHTML = `<div class="muted-empty">Run funnel simulation to view drop-off chart.</div>`;
    return;
  }
  const rowH = 30;
  const width = 440;
  const height = steps.length * rowH + 16;

  const rows = steps
    .map((s, idx) => {
      const y = idx * rowH + 8;
      const maxBar = 210;
      const reachedW = Math.max(4, (s.reached / totalUsers) * maxBar);
      const dropW = s.dropped ? Math.max(3, (s.dropped / totalUsers) * maxBar) : 0;
      return `
        <g data-tip="${s.step}: Reached ${s.reached} users | Dropped ${s.dropped} users" style="cursor:pointer">
          <text x="2" y="${y + 15}" fill="var(--text-secondary)" font-size="11.5" font-weight="600">${escapeHtml(truncate(s.step, 19))}</text>
          <rect x="148" y="${y + 4}" width="${maxBar}" height="14" rx="7" fill="var(--bg-subtle)" />
          <rect x="148" y="${y + 4}" width="${reachedW.toFixed(1)}" height="14" rx="7" fill="#4f46e5" />
          ${dropW ? `<rect x="${(148 + reachedW - dropW).toFixed(1)}" y="${y + 4}" width="${dropW.toFixed(1)}" height="14" rx="4" fill="#e11d48" />` : ""}
          <text x="366" y="${y + 15}" fill="var(--text-main)" font-size="11" font-weight="700">${s.reached} (-${s.dropped})</text>
        </g>
      `;
    })
    .join("");

  host.innerHTML = `<svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}">${rows}</svg>`;
  bindTooltips(host);
}

/* ---------------- Interview & Memory ---------------- */
function renderInterviewTab() {
  const d = STATE.data;
  if (!d) return;
  document.getElementById("chatPersonaName").textContent = `${d.active_persona.name} • ${d.active_persona.behavior}`;

  const chipsHost = document.getElementById("suggestedPromptChips");
  chipsHost.innerHTML = d.metadata.suggested_questions
    .map((q) => `<button type="button" class="prompt-chip">${escapeHtml(q)}</button>`)
    .join("");
  chipsHost.querySelectorAll(".prompt-chip").forEach((btn) => {
    btn.addEventListener("click", () => sendInterviewQuestion(btn.textContent));
  });

  renderMemoryList(d.memory);
}

async function sendInterviewQuestion(questionText) {
  const q = questionText.trim();
  if (!q) return;
  const feed = document.getElementById("chatFeed");
  if (feed.querySelector(".chat-empty")) feed.innerHTML = "";

  const res = await api("/api/interview", "POST", { question: q });

  feed.insertAdjacentHTML(
    "beforeend",
    `
    <div class="chat-msg pm">
      <div class="chat-msg-author">Product Manager (You)</div>
      <div>${escapeHtml(res.question)}</div>
    </div>
    <div class="chat-msg persona">
      <div class="chat-msg-author">${escapeHtml(res.persona_name)}</div>
      <div>${escapeHtml(res.answer)}</div>
    </div>
  `
  );
  feed.scrollTop = feed.scrollHeight;

  document.getElementById("ruleTraceBox").innerHTML = res.triggered_rules
    .map(
      (r) => `
      <div class="rule-badge-item">
        <strong>${escapeHtml(r.rule)}</strong>
        <span>${escapeHtml(r.effect)}</span>
      </div>
    `
    )
    .join("");

  STATE.data.memory = res.memory;
  renderMemoryList(res.memory);
}

function renderMemoryList(items) {
  document.getElementById("memoryCountBadge").textContent = items.length;
  const host = document.getElementById("memoryList");
  if (!items.length) {
    host.innerHTML = `<div class="muted-empty">No Q&A records in memory.json yet.</div>`;
    return;
  }
  host.innerHTML = [...items]
    .reverse()
    .map(
      (item) => `
      <div class="memory-item">
        <div class="memory-item-q">Q: ${escapeHtml(item.question)}</div>
        <div class="memory-item-a">A: ${escapeHtml(item.answer)}</div>
      </div>
    `
    )
    .join("");
}

/* ---------------- Feature Lab & Cohort Analytics ---------------- */
function renderFeaturesTab() {
  const d = STATE.data;
  if (!d) return;
  const ratings = d.active_indexes.feature_ratings || [];
  document.getElementById("activeFeatAvgBadge").textContent = `Avg: ${d.active_indexes.avg_feature_rating} / 5`;

  document.getElementById("activeFeatureBars").innerHTML = ratings
    .map((r) => {
      const pct = (r.rating / 5) * 100;
      const color = r.rating >= 4 ? "#10b981" : r.rating === 3 ? "#f59e0b" : "#e11d48";
      const stars = "★".repeat(r.rating) + "☆".repeat(5 - r.rating);
      return `
        <div class="feature-bar-card">
          <div class="feature-bar-top">
            <span>${escapeHtml(r.feature)}</span>
            <span style="color:${color}">${stars} (${r.rating}/5)</span>
          </div>
          <div class="progress-track">
            <div class="progress-fill" style="width:${pct}%; background:${color}"></div>
          </div>
        </div>
      `;
    })
    .join("");
}

async function runCohortFeatureDashboard() {
  const count = Number(document.getElementById("inputDashUsers").value);
  const res = await api("/api/features/dashboard", "POST", { count });

  const sumHost = document.getElementById("cohortFeatureSummary");
  sumHost.innerHTML = res.summary
    .map((item) => {
      const cls = item.avg_rating >= 4 ? "badge-emerald" : item.avg_rating >= 3 ? "badge-amber" : "badge-rose";
      return `
        <div class="feature-bar-card">
          <div class="feature-bar-top">
            <span>${escapeHtml(item.feature)}</span>
            <span class="kpi-badge ${cls}">${item.avg_rating}/5 • ${escapeHtml(item.insight)}</span>
          </div>
          <div class="progress-track">
            <div class="progress-fill fill-indigo" style="width:${(item.avg_rating / 5) * 100}%"></div>
          </div>
          <div style="font-size:12px;color:var(--text-muted)">${item.responses} responses • ${item.problem_count} low ratings (≤ ${res.low_rating_threshold})</div>
        </div>
      `;
    })
    .join("");

  renderGroupedBehaviorChart(res.by_behavior);
  renderHorizontalBars(
    "chartProblemCounts",
    res.summary.map((s) => ({
      label: s.feature,
      value: s.problem_count,
      color: "#e11d48",
    })),
    null
  );

  document.getElementById("featureImprovementList").innerHTML = res.improvements
    .map((tip) => `<div class="rec-item">💡 ${escapeHtml(tip)}</div>`)
    .join("");

  STATE.data.registry = res.registry;
  renderTelemetry();
  renderOverview();
}

function renderGroupedBehaviorChart(byBehavior) {
  const host = document.getElementById("chartFeatureByBehavior");
  const features = Object.keys(byBehavior);
  if (!features.length) return;

  const behaviors = Object.keys(BEHAVIOR_COLORS);
  const width = 460;
  const height = 210;
  const padL = 32;
  const padB = 34;
  const chartH = height - padB - 18;
  const groupW = (width - padL - 20) / features.length;

  let bars = "";
  features.forEach((feat, fi) => {
    const gx = padL + fi * groupW;
    const subW = Math.min(20, (groupW - 22) / behaviors.length);
    behaviors.forEach((beh, bi) => {
      const val = byBehavior[feat][beh] || 0;
      const bh = (val / 5) * chartH;
      const bx = gx + 10 + bi * (subW + 3);
      const by = 14 + chartH - bh;
      bars += `
        <rect x="${bx}" y="${by.toFixed(1)}" width="${subW}" height="${bh.toFixed(1)}" rx="3"
          fill="${BEHAVIOR_COLORS[beh]}" data-tip="${feat} • ${beh}: ${val}/5" style="cursor:pointer" />
      `;
    });
    bars += `<text x="${gx + groupW / 2}" y="${height - 10}" text-anchor="middle" fill="var(--text-secondary)" font-size="11" font-weight="600">${escapeHtml(feat)}</text>`;
  });

  const legend = behaviors
    .map(
      (b) => `<span class="mini-src-pill" style="border-left:3px solid ${BEHAVIOR_COLORS[b]}">${b}</span>`
    )
    .join("");

  host.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}">
      <line x1="${padL}" y1="${14 + chartH}" x2="${width - 10}" y2="${14 + chartH}" stroke="var(--border-strong)" />
      ${bars}
    </svg>
    <div class="mini-budget-row">${legend}</div>
  `;
  bindTooltips(host);
}

/* ---------------- Multi-Agent Architecture & Experiments ---------------- */
function renderAgentArchitectureDiagram(orchResult = null) {
  const host = document.getElementById("agentArchitectureDiagram");
  const stages = [
    { id: "persona", title: "1. Persona Agent", sub: "module5.build_full", status: orchResult ? orchResult.persona.name : "Idle" },
    { id: "interview", title: "2. Interview Agent", sub: "3 Q&A Prompts", status: orchResult ? `${orchResult.interview.length} Answers` : "Idle" },
    { id: "testing", title: "3. Testing Agent", sub: "module6.test_features", status: orchResult ? `Avg ${orchResult.analytics.average_rating}/5` : "Idle" },
    { id: "journey", title: "4. Journey Agent", sub: "module7.run_journey", status: orchResult ? (orchResult.journey.completed ? "Completed" : `Drop: ${orchResult.journey.dropped_at}`) : "Idle" },
    { id: "analytics", title: "5. Analytics Agent", sub: "Insights & Recs", status: orchResult ? `${orchResult.analytics.insights.length} Insights` : "Idle" },
  ];

  const boxW = 165;
  const boxH = 82;
  const gap = 26;
  const totalW = stages.length * boxW + (stages.length - 1) * gap + 20;

  const nodes = stages
    .map((st, idx) => {
      const x = 10 + idx * (boxW + gap);
      const y = 18;
      const active = Boolean(orchResult);
      const arrow =
        idx < stages.length - 1
          ? `<line x1="${x + boxW}" y1="${y + boxH / 2}" x2="${x + boxW + gap}" y2="${y + boxH / 2}" stroke="${active ? "var(--indigo)" : "var(--border-strong)"}" stroke-width="2.4" marker-end="url(#agentArrow)" />`
          : "";
      return `
        ${arrow}
        <g data-tip="${st.title}: ${st.status}" style="cursor:pointer">
          <rect x="${x}" y="${y}" width="${boxW}" height="${boxH}" rx="12"
            fill="${active ? "var(--indigo-soft)" : "var(--bg-subtle)"}"
            stroke="${active ? "var(--indigo)" : "var(--border-strong)"}" stroke-width="2" />
          <text x="${x + 12}" y="${y + 24}" fill="var(--text-main)" font-size="12" font-weight="800">${st.title}</text>
          <text x="${x + 12}" y="${y + 42}" fill="var(--text-muted)" font-size="10.5">${st.sub}</text>
          <rect x="${x + 12}" y="${y + 52}" width="${boxW - 24}" height="20" rx="6" fill="var(--bg-surface)" />
          <text x="${x + 20}" y="${y + 66}" fill="${active ? "var(--indigo)" : "var(--text-muted)"}" font-size="10.5" font-weight="700">${escapeHtml(truncate(st.status, 20))}</text>
        </g>
      `;
    })
    .join("");

  host.innerHTML = `
    <svg viewBox="0 0 ${totalW} 122" width="100%" height="122">
      <defs>
        <marker id="agentArrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,0 L8,4 L0,8 Z" fill="var(--indigo)" />
        </marker>
      </defs>
      ${nodes}
    </svg>
  `;
  bindTooltips(host);
}

async function runSingleOrchestrator() {
  const res = await api("/api/orchestrator/single", "POST");
  const r = res.result;
  STATE.lastOrchestrator = r;
  renderAgentArchitectureDiagram(r);

  document.getElementById("orchestratorTraceBox").innerHTML = `
    <div><strong>Agent Trace:</strong></div>
    ${r.trace.map((line) => `<div class="rule-badge-item">✓ ${escapeHtml(line)}</div>`).join("")}
    <div style="margin-top:6px"><strong>Generated Insights:</strong></div>
    ${r.analytics.insights.map((i) => `<div class="memory-item">• ${escapeHtml(i)}</div>`).join("")}
    <div style="margin-top:6px"><strong>Recommendations:</strong></div>
    ${r.analytics.recommendations.map((rec) => `<div class="rec-item">→ ${escapeHtml(rec)}</div>`).join("")}
  `;
}

async function runOrchestratorPanel() {
  const count = Number(document.getElementById("inputPanelUsers").value);
  const res = await api("/api/orchestrator/panel", "POST", { count });

  document.getElementById("panelSummaryBox").innerHTML = `
    <div class="kpi-badge badge-emerald" style="align-self:flex-start">
      Panel Completed: ${res.completed}/${res.total} (${res.completion_rate_pct}%)
    </div>
    <div><strong>Average Feature Ratings:</strong></div>
    ${res.avg_features.map((f) => `<div class="legend-row"><span>${escapeHtml(f.feature)}</span><strong>${f.avg_rating} / 5</strong></div>`).join("")}
    <div><strong>Top PM Recommendations:</strong></div>
    ${res.top_recommendations.map((t) => `<div class="rec-item">[${t.count} users] ${escapeHtml(t.recommendation)}</div>`).join("")}
  `;

  STATE.data.registry = res.registry;
  renderTelemetry();
  renderOverview();
}

function renderExperimentsTab() {
  const exps = STATE.data ? STATE.data.experiments : [];
  const tbody = document.getElementById("experimentsTableBody");

  if (!exps.length) {
    tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:var(--text-muted);padding:16px;">No saved experiments yet. Create one above!</td></tr>`;
    document.getElementById("chartExperimentCompare").innerHTML = `<div class="muted-empty">Run 1+ experiments to compare ratings.</div>`;
    return;
  }

  tbody.innerHTML = exps
    .map(
      (e) => `
      <tr onclick="loadExperimentReport(${e.experiment_id})">
        <td><strong>#${e.experiment_id}</strong></td>
        <td>${escapeHtml(e.product)}</td>
        <td>${e.number_of_users}</td>
        <td><span class="kpi-badge badge-emerald">${escapeHtml(e.best_feature)}</span></td>
        <td>${escapeHtml(e.date)}</td>
      </tr>
    `
    )
    .join("");

  renderExperimentComparison(exps.slice(0, 5));
}

function renderExperimentComparison(exps) {
  const host = document.getElementById("chartExperimentCompare");
  if (!exps.length) return;
  const feats = Object.keys(exps[0].feature_ratings || {});
  const colors = ["#4f46e5", "#06b6d4", "#10b981", "#f59e0b", "#ec4899"];

  const width = 460;
  const height = 190;
  const padL = 28;
  const padB = 34;
  const chartH = height - padB - 18;
  const groupW = (width - padL - 16) / exps.length;

  let bars = "";
  exps.forEach((exp, ei) => {
    const gx = padL + ei * groupW;
    const subW = Math.min(18, (groupW - 18) / Math.max(feats.length, 1));
    feats.forEach((f, fi) => {
      const val = exp.feature_ratings[f] || 0;
      const bh = (val / 5) * chartH;
      const bx = gx + 8 + fi * (subW + 3);
      const by = 14 + chartH - bh;
      bars += `<rect x="${bx}" y="${by.toFixed(1)}" width="${subW}" height="${bh.toFixed(1)}" rx="3"
        fill="${colors[fi % colors.length]}" data-tip="#${exp.experiment_id} • ${f}: ${val}/5" style="cursor:pointer" />`;
    });
    bars += `<text x="${gx + groupW / 2}" y="${height - 10}" text-anchor="middle" fill="var(--text-secondary)" font-size="11" font-weight="700">#${exp.experiment_id}</text>`;
  });

  const legend = feats
    .map((f, idx) => `<span class="mini-src-pill" style="border-left:3px solid ${colors[idx % colors.length]}">${f}</span>`)
    .join("");

  host.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}">
      <line x1="${padL}" y1="${14 + chartH}" x2="${width - 10}" y2="${14 + chartH}" stroke="var(--border-strong)" />
      ${bars}
    </svg>
    <div class="mini-budget-row">${legend}</div>
  `;
  bindTooltips(host);
}

async function loadExperimentReport(expId) {
  const res = await api(`/api/experiments/${expId}/report`);
  STATE.selectedExpReport = res;
  document.getElementById("experimentReportViewer").textContent = res.report_text;
  document.getElementById("btnDownloadReport").disabled = false;
}

/* ---------------- Master Render & Event Wiring ---------------- */
function renderAll() {
  renderTelemetry();
  renderOverview();
  renderJourneyTab();
  renderInterviewTab();
  renderFeaturesTab();
  renderAgentArchitectureDiagram(STATE.lastOrchestrator);
  renderExperimentsTab();
}

function wireGlobalEvents() {
  document.getElementById("btnQuickRandom").addEventListener("click", async () => {
    STATE.data = await api("/api/persona/random", "POST");
    STATE.lastJourneySim = null;
    renderAll();
  });

  document.getElementById("btnQuickBatch").addEventListener("click", async () => {
    const res = await api("/api/persona/batch", "POST", { count: 25 });
    STATE.data = res.state;
    STATE.lastJourneySim = null;
    renderAll();
  });

  document.getElementById("btnResetRegistry").addEventListener("click", async () => {
    if (!confirm("Reset persona registry counters to 1 fresh persona?")) return;
    STATE.data = await api("/api/registry/reset", "POST");
    STATE.lastJourneySim = null;
    renderAll();
  });

  document.getElementById("registrySourceFilter").addEventListener("change", renderRegistryTable);
  document.getElementById("registryBehaviorFilter").addEventListener("change", renderRegistryTable);

  // Journey events
  document.getElementById("btnSimulateSingleJourney").addEventListener("click", runSingleJourneySim);
  document.getElementById("inputFunnelUsers").addEventListener("input", (e) => {
    document.getElementById("lblFunnelUsers").textContent = e.target.value;
  });
  document.getElementById("btnRunFunnel").addEventListener("click", runFunnelSimulation);

  // Interview & Memory events
  document.getElementById("interviewForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const inp = document.getElementById("inputQuestion");
    const q = inp.value;
    inp.value = "";
    sendInterviewQuestion(q);
  });

  document.getElementById("inputMemorySearch").addEventListener("input", async (e) => {
    const res = await api(`/api/memory?q=${encodeURIComponent(e.target.value)}`);
    renderMemoryList(res.items);
  });

  document.getElementById("btnClearMemory").addEventListener("click", async () => {
    if (!confirm("Clear all saved Q&A items in memory.json?")) return;
    await api("/api/memory", "DELETE");
    STATE.data.memory = [];
    renderMemoryList([]);
  });

  // Feature Lab events
  document.getElementById("btnRetestActiveFeatures").addEventListener("click", async () => {
    const res = await api("/api/features/test", "POST");
    STATE.data.active_indexes = res.indexes;
    renderTelemetry();
    renderFeaturesTab();
    renderOverview();
  });

  document.getElementById("inputDashUsers").addEventListener("input", (e) => {
    document.getElementById("lblDashUsers").textContent = e.target.value;
  });
  document.getElementById("btnRunFeatureDash").addEventListener("click", runCohortFeatureDashboard);

  // Multi-Agent & Experiments events
  document.getElementById("btnRunSingleOrchestrator").addEventListener("click", runSingleOrchestrator);
  document.getElementById("inputPanelUsers").addEventListener("input", (e) => {
    document.getElementById("lblPanelUsers").textContent = e.target.value;
  });
  document.getElementById("btnRunPanel").addEventListener("click", runOrchestratorPanel);

  document.getElementById("inputExpUsers").addEventListener("input", (e) => {
    document.getElementById("lblExpUsers").textContent = e.target.value;
  });

  document.getElementById("experimentForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const product = document.getElementById("inputExpProduct").value.trim() || "Online Shopping App";
    const number_of_users = Number(document.getElementById("inputExpUsers").value);
    const res = await api("/api/experiments", "POST", { product, number_of_users });
    STATE.data.experiments = res.experiments;
    STATE.data.registry = res.registry;
    STATE.selectedExpReport = res;
    document.getElementById("experimentReportViewer").textContent = res.report_text;
    document.getElementById("btnDownloadReport").disabled = false;
    renderAll();
  });

  document.getElementById("btnDownloadReport").addEventListener("click", () => {
    if (!STATE.selectedExpReport) return;
    const blob = new Blob([STATE.selectedExpReport.report_text], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `report_${STATE.selectedExpReport.experiment.experiment_id}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  });
}

/* ---------------- Utilities ---------------- */
function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function truncate(str, maxLen) {
  const s = String(str ?? "");
  return s.length > maxLen ? `${s.slice(0, maxLen - 1)}…` : s;
}

/* ---------------- Bootstrap ---------------- */
window.addEventListener("DOMContentLoaded", async () => {
  initNavigation();
  wireGlobalEvents();
  try {
    STATE.data = await api("/api/state");
    initStudioControls();
    renderAll();
  } catch (err) {
    console.error("Failed to initialize state:", err);
  }
});
