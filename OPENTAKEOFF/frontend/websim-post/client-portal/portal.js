const demo = {
  project_name: "The Linden House",
  client_name: "The Linden family",
  total_cost: 684250,
  total_elements: 1452,
  total_area: 2480,
  revision: "ISSUED FOR APPROVAL · v2.1",
  budget_cap: 720000,
  tax_rate: 0.0825,
  contingency_rate: 0.08,
  overhead_rate: 0.06,
  categories: [
    { name: "Site preparation", amount: 42800 },
    { name: "Foundations & concrete", amount: 102400 },
    { name: "Framing & structure", amount: 148650 },
    { name: "Roofing & exterior", amount: 76500 },
    { name: "Windows & doors", amount: 49200 },
    { name: "Mechanical, electrical & plumbing", amount: 93600 },
    { name: "Interior finishes", amount: 123700 },
    { name: "General conditions", amount: 47500 },
  ],
  materials: [
    {
      name: "Ready-mix concrete",
      category: "Foundations & concrete",
      quantity: "42 cubic yards",
      unit_cost: 350,
      total_cost: 14700,
    },
    {
      name: "Structural lumber",
      category: "Framing & structure",
      quantity: "12,400 board feet",
      unit_cost: 2.4,
      total_cost: 29760,
    },
    {
      name: "Architectural glazing",
      category: "Windows & doors",
      quantity: "1,260 sq ft",
      unit_cost: 76,
      total_cost: 95760,
    },
    {
      name: "Standing seam roof",
      category: "Roofing & exterior",
      quantity: "2,100 sq ft",
      unit_cost: 18,
      total_cost: 37800,
    },
    {
      name: "Copper piping",
      category: "Mechanical, electrical & plumbing",
      quantity: "840 linear feet",
      unit_cost: 16,
      total_cost: 13440,
    },
    {
      name: "Engineered flooring",
      category: "Interior finishes",
      quantity: "1,900 sq ft",
      unit_cost: 12,
      total_cost: 22800,
    },
  ],
  milestones: [
    { label: "Contract & mobilization", amount: 136850, date: "" },
    { label: "Foundation complete", amount: 136850, date: "" },
    { label: "Framing & dry-in", amount: 205275, date: "" },
    { label: "Substantial completion", amount: 205275, date: "" },
  ],
  checklist: [
    { label: "Review project scope and drawings", done: false },
    { label: "Confirm key material selections", done: false },
    { label: "Review total budget and allowances", done: false },
  ],
  files: [],
  risks: [],
  changeOrders: [],
  timeline: [
    { label: "Estimate issued for review", time: "Current issue" },
    { label: "Client review & approval", time: "Awaiting your decision" },
    { label: "Procurement & scheduling", time: "Next phase" },
  ],
};
const $ = (id) => document.getElementById(id);
const val = (...xs) =>
  xs.find((x) => x !== undefined && x !== null && x !== "");
const num = (x) => {
  if (typeof x === "number") return Number.isFinite(x) ? x : 0;
  const n = Number(String(x ?? "").replace(/[$,\s%]/g, ""));
  return Number.isFinite(n) ? n : 0;
};
const cash = (x) =>
  new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(num(x));
const exactCash = (x) =>
  new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 2,
  }).format(num(x));
const safeText = (x) => (x === undefined || x === null ? "" : String(x));
const esc = (x) =>
  safeText(x).replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
let data = structuredClone(demo),
  rows = [],
  categories = [],
  baseTotal = 0,
  grandTotal = 0,
  target = window.parent,
  targetOrigin = "*",
  activeTab = "overview",
  rating = 0;
let state = {
  comments: [],
  revisions: [],
  audit: [],
  checklist: structuredClone(demo.checklist),
  milestones: structuredClone(demo.milestones),
  files: [],
  risks: [],
  changes: [],
  timeline: structuredClone(demo.timeline),
  signed: false,
};
function getRows(source) {
  let list = val(
    source.items,
    source.line_items,
    source.boq_items,
    source.materials,
    source.quantities,
    [],
  );
  if (!Array.isArray(list)) list = [];
  if (!list.length && Array.isArray(source.categories))
    list = source.categories.flatMap((c) =>
      (c.items || c.line_items || []).map((item) => ({
        ...item,
        category: item.category || c.name || c.label,
      })),
    );
  return list.map((item, index) => {
    const quantity = val(
      item.quantity,
      item.qty,
      item.takeoff,
      item.amount_quantity,
      "",
    );
    const q = typeof quantity === "number" ? quantity : num(quantity);
    const unit = num(
      val(item.unit_cost, item.rate, item.price_per_unit, item.unit_price, 0),
    );
    const amount = num(
      val(
        item.total_cost,
        item.extended_cost,
        item.line_total,
        item.total,
        item.amount_usd,
        item.cost,
        item.value,
        unit && q ? unit * q : 0,
      ),
    );
    return {
      id: item.id || "line-" + index,
      name: val(
        item.name,
        item.material,
        item.description,
        item.label,
        item.item,
        "BOQ item " + (index + 1),
      ),
      category: val(
        item.category,
        item.trade,
        item.group,
        item.cost_code,
        item.division,
        "Uncategorized",
      ),
      quantity,
      unit,
      amount,
      unitLabel: val(item.unit, item.unit_of_measure, item.uom, ""),
    };
  });
}
function derive(source) {
  rows = getRows(source);
  const rawCats = val(
    source.categories,
    source.trades,
    source.cost_categories,
    source.category_breakdown,
    [],
  );
  const map = new Map();
  for (const row of rows)
    map.set(row.category, (map.get(row.category) || 0) + row.amount);
  if (Array.isArray(rawCats))
    for (const c of rawCats) {
      const name = val(c.name, c.label, c.category, c.trade, "Other");
      const amount = num(
        val(c.amount, c.total_cost, c.total, c.cost, c.value, c.budget, 0),
      );
      if (amount || !map.has(name)) map.set(name, amount || map.get(name) || 0);
    }
  categories = [...map.entries()]
    .map(([name, amount]) => ({ name, amount }))
    .filter((c) => c.amount !== 0 || categories.length === 0)
    .sort((a, b) => b.amount - a.amount);
  const catsSum = categories.reduce((s, c) => s + c.amount, 0);
  const explicit = val(
    source.total_cost,
    source.totalCost,
    source.grand_total,
    source.total,
    source.summary && source.summary.total,
  );
  baseTotal =
    explicit !== undefined
      ? num(explicit)
      : catsSum || rows.reduce((s, r) => s + r.amount, 0);
  if (!categories.length && baseTotal)
    categories = [{ name: "Project costs", amount: baseTotal }];
  if (explicit !== undefined && catsSum < baseTotal - 1)
    categories.push({
      name: "Other / unallocated",
      amount: baseTotal - catsSum,
    });
  const taxRate = num(val(source.tax_rate, source.taxRate, 0));
  const contingencyRate = num(
    val(source.contingency_rate, source.contingencyRate, 0),
  );
  const overheadRate = num(val(source.overhead_rate, source.overheadRate, 0));
  const additions = num(val(source.additional_costs, source.fees, 0));
  const included =
    source.total_cost_includes_adjustments !== false &&
    source.total_excludes_adjustments !== true;
  grandTotal =
    num(val(source.total_including_adjustments, source.final_total, 0)) ||
    (explicit !== undefined && included
      ? num(explicit)
      : baseTotal +
        baseTotal * taxRate +
        baseTotal * contingencyRate +
        baseTotal * overheadRate +
        additions);
}
function audit(action, detail) {
  state.audit.unshift({
    id: Date.now() + Math.random(),
    action,
    detail,
    time: new Date().toLocaleString(),
  });
  drawAudit();
}
function metric(label, value, detail = "") {
  const el = document.createElement("div");
  el.className = "metric-card";
  const a = document.createElement("span");
  a.textContent = label;
  const b = document.createElement("strong");
  b.textContent = value;
  el.append(a, b);
  if (detail) {
    const c = document.createElement("small");
    c.textContent = detail;
    el.append(c);
  }
  return el;
}
function renderMaterialCards() {
  const host = $("materials-list");
  const list = rows
    .slice()
    .sort((a, b) => b.amount - a.amount)
    .slice(0, 3);
  const shown = list.length ? list : [];
  host.replaceChildren(
    ...shown.map((item, i) => {
      const card = document.createElement("article");
      card.className = "material-card";
      card.style.setProperty(
        "--share",
        Math.max(
          12,
          Math.round((item.amount / (shown[0]?.amount || 1)) * 100),
        ) + "%",
      );
      const idx = document.createElement("div");
      idx.className = "material-index";
      idx.textContent = "LINE ITEM 0" + (i + 1);
      const name = document.createElement("div");
      name.className = "material-name";
      name.textContent = item.name;
      const q = document.createElement("div");
      q.className = "material-quantity";
      q.textContent =
        (item.quantity || "Quantity not supplied") +
        (item.unitLabel ? " " + item.unitLabel : "");
      const cost = document.createElement("span");
      cost.className = "material-amount";
      cost.textContent = cash(item.amount);
      card.append(idx, name, q, cost);
      return card;
    }),
  );
  if (!shown.length)
    host.textContent =
      "BOQ line items will appear when the project data is received.";
}
function renderCategories() {
  const host = $("category-bars"),
    summary = $("category-summary");
  const max = Math.max(...categories.map((c) => c.amount), 1);
  host.replaceChildren(
    ...categories.slice(0, 6).map((cat) => {
      const row = document.createElement("div");
      row.className = "bar-row";
      const label = document.createElement("span");
      label.textContent = cat.name;
      const track = document.createElement("div");
      track.className = "bar-track";
      const fill = document.createElement("i");
      fill.style.width = Math.max(2, (cat.amount / max) * 100) + "%";
      track.append(fill);
      const cost = document.createElement("strong");
      cost.textContent = cash(cat.amount);
      row.append(label, track, cost);
      return row;
    }),
  );
  summary.replaceChildren(
    ...[
      metric("Base estimate", cash(baseTotal)),
      metric(
        "Cost per sq ft",
        data.total_area
          ? exactCash(baseTotal / num(data.total_area)) + " / sq ft"
          : "Area not provided",
      ),
    ],
  );
}
function renderMetrics() {
  const count = num(val(data.total_elements, data.element_count, rows.length));
  const area = num(
    val(data.total_area, data.floor_area, data.area, data.square_feet, 0),
  );
  const units = rows.filter(
    (r) => r.quantity !== "" && r.quantity !== null,
  ).length;
  const m = [
    metric(
      "Priced line items",
      count.toLocaleString(),
      "Across the current BOQ",
    ),
    metric("Measured items", units.toLocaleString(), "With quantity data"),
    metric(
      "Project area",
      area ? area.toLocaleString() + " sq ft" : "Not provided",
      area
        ? exactCash(baseTotal / area) + " per sq ft"
        : "Add area to calculate",
    ),
    metric(
      "Average line item",
      rows.length
        ? cash(rows.reduce((s, r) => s + r.amount, 0) / rows.length)
        : cash(0),
      "Based on listed items",
    ),
  ];
  $("overview-metrics").replaceChildren(...m);
  $("quantity-metrics").replaceChildren(
    metric("Line items", rows.length.toLocaleString()),
    metric("Quantity supplied", units.toLocaleString()),
    metric("BOQ cost", cash(rows.reduce((s, r) => s + r.amount, 0))),
    metric(
      "Largest category",
      categories[0]?.name || "—",
      categories.length ? cash(categories[0].amount) : "No category data",
    ),
  );
  const cap = num($("budget-cap").value) || num(data.budget_cap) || 0;
  const variance = cap - grandTotal;
  $("budget-metrics").replaceChildren(
    metric("Current estimate", cash(grandTotal)),
    metric("Budget cap", cap ? cash(cap) : "Not set"),
    metric(
      variance >= 0 ? "Remaining budget" : "Over budget",
      cash(Math.abs(variance)),
      variance >= 0 ? "Available for project" : "Above the cap",
    ),
    metric(
      "Budget utilization",
      cap ? Math.round((grandTotal / cap) * 100) + "%" : "—",
      "Estimate against cap",
    ),
  );
}
function renderBudget() {
  const cap = num($("budget-cap").value) || num(data.budget_cap) || 0;
  const variance = cap - grandTotal;
  const pct = cap ? (grandTotal / cap) * 100 : 0;
  $("budget-percent").textContent = cap ? Math.round(pct) + "%" : "Set a cap";
  $("budget-meter-fill").style.width = Math.min(100, Math.max(0, pct)) + "%";
  $("budget-meter-fill").classList.toggle("over", pct > 100);
  $("budget-caption").textContent =
    variance >= 0 ? "Remaining in budget" : "Over budget";
  $("budget-variance").textContent = cash(Math.abs(variance));
  const tax = num(val(data.tax_rate, data.taxRate, 0));
  const cont = num(val(data.contingency_rate, data.contingencyRate, 0));
  const overhead = num(val(data.overhead_rate, data.overheadRate, 0));
  const adds = num(val(data.additional_costs, data.fees, 0));
  const included =
    data.total_cost_includes_adjustments !== false &&
    data.total_excludes_adjustments !== true &&
    val(data.total_cost, data.totalCost, data.grand_total, data.total) !==
      undefined;
  const tag = included ? " · included" : "";
  const arr = [
    ["Base estimate", baseTotal],
    ["Contingency" + (cont ? " (" + cont + "%)" : "") + tag, baseTotal * cont],
    ["Tax" + (tax ? " (" + tax + "%)" : "") + tag, baseTotal * tax],
    [
      "Overhead" + (overhead ? " (" + overhead + "%)" : "") + tag,
      baseTotal * overhead,
    ],
    ["Other allowances" + tag, adds],
  ];
  $("cost-adjustments").replaceChildren(
    ...arr.map(([label, value]) => {
      const line = document.createElement("div");
      line.className = "calc-line";
      line.innerHTML =
        "<span>" + esc(label) + "</span><strong>" + cash(value) + "</strong>";
      return line;
    }),
  );
  $("trade-total").textContent = cash(
    categories.reduce((s, c) => s + c.amount, 0),
  );
  $("trade-list").replaceChildren(
    ...categories.map((c) => {
      const row = document.createElement("div");
      row.className = "trade-row";
      const name = document.createElement("span");
      name.textContent = c.name;
      const bar = document.createElement("div");
      bar.className = "trade-track";
      const fill = document.createElement("i");
      fill.style.width =
        Math.max(1, Math.min(100, (c.amount / (grandTotal || 1)) * 100)) + "%";
      bar.append(fill);
      const amt = document.createElement("strong");
      amt.textContent = cash(c.amount);
      const pct = document.createElement("small");
      pct.textContent = grandTotal
        ? Math.round((c.amount / grandTotal) * 100) + "%"
        : "0%";
      row.append(name, bar, amt, pct);
      return row;
    }),
  );
  renderMilestones();
  renderMetrics();
}
function renderMilestones() {
  const host = $("milestones-body");
  host.replaceChildren(
    ...state.milestones.map((m, i) => {
      const tr = document.createElement("tr");
      tr.innerHTML =
        '<td><input data-milestone="label" data-index="' +
        i +
        '" value="' +
        esc(m.label) +
        '" aria-label="Milestone"></td><td><input data-milestone="amount" data-index="' +
        i +
        '" type="number" min="0" value="' +
        num(m.amount) +
        '" aria-label="Milestone amount"></td><td><input data-milestone="date" data-index="' +
        i +
        '" type="date" value="' +
        esc(m.date || "") +
        '" aria-label="Due date"></td><td><button class="icon-button" data-remove-milestone="' +
        i +
        '" aria-label="Remove milestone">×</button></td>';
      return tr;
    }),
  );
  $("milestone-total").textContent = cash(
    state.milestones.reduce((s, m) => s + num(m.amount), 0),
  );
}
function renderQuantities() {
  const host = $("quantity-body");
  const ordered = rows.slice().sort((a, b) => b.amount - a.amount);
  host.replaceChildren(
    ...ordered.map((row) => {
      const tr = document.createElement("tr");
      const qty =
        typeof row.quantity === "object"
          ? JSON.stringify(row.quantity)
          : safeText(row.quantity);
      tr.innerHTML =
        "<td>" +
        esc(row.name) +
        "</td><td><span class=category-tag>" +
        esc(row.category) +
        "</span></td><td>" +
        esc(qty) +
        (row.unitLabel ? " " + esc(row.unitLabel) : "") +
        "</td><td>" +
        (row.unit ? exactCash(row.unit) : "—") +
        "</td><td class=amount-cell>" +
        cash(row.amount) +
        "</td>";
      return tr;
    }),
  );
  $("quantity-count").textContent = rows.length + " line items";
  $("quantity-total").textContent = cash(
    rows.reduce((s, r) => s + r.amount, 0),
  );
  $("quantity-categories").replaceChildren(
    ...categories.map((c) => {
      const el = document.createElement("div");
      el.className = "category-pill";
      el.innerHTML =
        "<span>" +
        esc(c.name) +
        "</span><strong>" +
        cash(c.amount) +
        "</strong><small>" +
        (baseTotal ? Math.round((c.amount / baseTotal) * 100) : 0) +
        "% of base estimate</small>";
      return el;
    }),
  );
}
function renderChecklist() {
  const host = $("checklist");
  host.replaceChildren(
    ...state.checklist.map((c, i) => {
      const label = document.createElement("label");
      label.className = "check-item";
      const input = document.createElement("input");
      input.type = "checkbox";
      input.checked = !!c.done;
      input.dataset.check = i;
      const text = document.createElement("span");
      text.textContent = c.label;
      label.append(input, text);
      return label;
    }),
  );
  const done = state.checklist.filter((c) => c.done).length;
  $("check-progress").textContent =
    done + " / " + state.checklist.length + " complete";
}
function drawComments() {
  const host = $("comment-list");
  host.replaceChildren(
    ...(state.comments.length
      ? state.comments.map((c) => {
          const item = document.createElement("article");
          item.className = "comment-item";
          const head = document.createElement("div");
          head.className = "comment-meta";
          const author = document.createElement("strong");
          author.textContent = c.author;
          const time = document.createElement("span");
          time.textContent = c.time;
          head.append(author, time);
          const body = document.createElement("p");
          body.textContent = c.text;
          item.append(head, body);
          return item;
        })
      : [
          Object.assign(document.createElement("p"), {
            className: "empty-state",
            textContent:
              "No comments yet. Start the conversation with your project team.",
          }),
        ]),
  );
  $("comment-count").textContent = state.comments.length + " notes";
}
function drawRevisions() {
  const host = $("revision-list");
  host.replaceChildren(
    ...(state.revisions.length
      ? state.revisions.map((r) => {
          const item = document.createElement("div");
          item.className = "revision-item";
          item.innerHTML =
            "<i></i><div><strong>" +
            esc(r.label) +
            "</strong><small>" +
            esc(r.time) +
            "</small></div>";
          return item;
        })
      : [
          Object.assign(document.createElement("p"), {
            className: "empty-state",
            textContent: "Revision history will appear here.",
          }),
        ]),
  );
}
function drawFiles() {
  const host = $("file-list");
  host.replaceChildren(
    ...(state.files.length
      ? state.files.map((f) => {
          const row = document.createElement("div");
          row.className = "file-row";
          const icon = document.createElement("span");
          icon.className = "file-icon";
          icon.textContent = (f.type || "FILE")
            .toString()
            .slice(0, 4)
            .toUpperCase();
          const text = document.createElement("span");
          text.className = "file-name";
          text.textContent = f.name || f.filename || "Project file";
          row.append(icon, text);
          if (f.url) {
            const a = document.createElement("a");
            a.href = f.url;
            a.target = "_blank";
            a.rel = "noopener noreferrer";
            a.textContent = "Open ↗";
            row.append(a);
          }
          host.append(row);
        })
      : [
          Object.assign(document.createElement("p"), {
            className: "empty-state",
            textContent: "No project files have been attached.",
          }),
        ]),
  );
}
function drawRisks() {
  const host = $("risk-list");
  host.replaceChildren(
    ...(state.risks.length
      ? state.risks.map((x) => {
          const row = document.createElement("div");
          row.className = "risk-item";
          row.innerHTML = "<i>!</i><span>" + esc(x) + "</span>";
          return row;
        })
      : [
          Object.assign(document.createElement("p"), {
            className: "empty-state",
            textContent: "No risk flags recorded.",
          }),
        ]),
  );
}
function drawChanges() {
  const host = $("change-list");
  host.replaceChildren(
    ...(state.changes.length
      ? state.changes.map((c) => {
          const row = document.createElement("div");
          row.className = "change-row";
          row.innerHTML =
            "<div><strong>" +
            esc(c.id) +
            "</strong><small>" +
            esc(c.reason) +
            "</small></div><strong>" +
            cash(c.amount) +
            "</strong>";
          return row;
        })
      : [
          Object.assign(document.createElement("p"), {
            className: "empty-state",
            textContent: "No change orders recorded.",
          }),
        ]),
  );
  const total = state.changes.reduce((s, c) => s + num(c.amount), 0);
  $("change-total").textContent = cash(total);
  $("revised-total").textContent = cash(grandTotal + total);
}
function drawTimeline() {
  const host = $("timeline-list");
  host.replaceChildren(
    ...state.timeline.map((t, i) => {
      const row = document.createElement("div");
      row.className = "timeline-item";
      row.innerHTML =
        "<i class=timeline-dot " +
        (i === 0 ? "done" : "") +
        "></i><div><strong>" +
        esc(t.label) +
        "</strong><small>" +
        esc(t.time || "") +
        "</small></div>";
      return row;
    }),
  );
}
function drawAudit() {
  const host = $("audit-list");
  host.replaceChildren(
    ...(state.audit.length
      ? state.audit.map((a) => {
          const row = document.createElement("div");
          row.className = "audit-item";
          row.innerHTML =
            "<span class=audit-dot></span><div><strong>" +
            esc(a.action) +
            "</strong><p>" +
            esc(a.detail) +
            "</p></div><time>" +
            esc(a.time) +
            "</time>";
          return row;
        })
      : [
          Object.assign(document.createElement("p"), {
            className: "empty-state",
            textContent: "Project activity will be recorded here.",
          }),
        ]),
  );
  $("audit-count").textContent = state.audit.length + " activities";
}
function draw() {
  derive(data);
  const client = data.client || {};
  [
    ["client-name", val(client.name, data.client_name, "")],
    ["client-email", val(client.email, data.client_email, "")],
    ["client-phone", val(client.phone, data.client_phone, "")],
    ["client-company", val(client.company, data.client_company, "")],
  ].forEach(([id, value]) => {
    if (!$(id).value) $(id).value = value;
  });
  $("project-name").textContent = val(
    data.project_name,
    data.projectName,
    data.name,
    data.project && data.project.name,
    "Untitled Project",
  );
  $("total-cost").innerHTML = cash(grandTotal) + " <span>USD</span>";
  $("prepared-for").textContent = val(
    data.client_name,
    data.client && data.client.name,
    data.prepared_for,
    "Your project",
  );
  $("revision-label").textContent = val(
    data.revision,
    data.version,
    data.boq_id,
    "ISSUED FOR APPROVAL",
  );
  $("element-count").textContent = num(
    val(data.total_elements, data.element_count, rows.length),
  ).toLocaleString();
  renderMaterialCards();
  renderCategories();
  renderBudget();
  renderQuantities();
  renderChecklist();
  drawComments();
  drawRevisions();
  drawFiles();
  drawRisks();
  drawChanges();
  drawTimeline();
  drawAudit();
}
function activate(tab) {
  activeTab = tab;
  document
    .querySelectorAll(".tab")
    .forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
  document
    .querySelectorAll(".tab-panel")
    .forEach((p) => p.classList.toggle("active", p.id === "panel-" + tab));
}
document
  .querySelectorAll(".tab")
  .forEach((b) => b.addEventListener("click", () => activate(b.dataset.tab)));
document
  .querySelectorAll("[data-open-tab]")
  .forEach((b) =>
    b.addEventListener("click", () => activate(b.dataset.openTab)),
  );
function getPayload(m) {
  if (!m || typeof m !== "object") return null;
  if (m.type === "golden_thread_boq") return m.payload || m.data || m;
  if (m.golden_thread_boq) return m.golden_thread_boq;
  if (m.payload && m.payload.type === "golden_thread_boq")
    return m.payload.payload || m.payload.data || m.payload;
  if (m.type === "LOAD_BOQ") return m.payload || m.data;
  return null;
}
window.addEventListener("message", (event) => {
  const incoming = getPayload(event.data);
  if (!incoming || typeof incoming !== "object") return;
  target = event.source || window.parent;
  targetOrigin = event.origin && event.origin !== "null" ? event.origin : "*";
  data = { ...demo, ...incoming };
  if (incoming.budget_cap !== undefined)
    $("budget-cap").value = String(incoming.budget_cap);
  [
    [
      "client-name",
      (incoming.client && incoming.client.name) || incoming.client_name || "",
    ],
    [
      "client-email",
      (incoming.client && incoming.client.email) || incoming.client_email || "",
    ],
    [
      "client-phone",
      (incoming.client && incoming.client.phone) || incoming.client_phone || "",
    ],
    [
      "client-company",
      (incoming.client && incoming.client.company) ||
        incoming.client_company ||
        "",
    ],
  ].forEach(([id, value]) => ($(id).value = value));
  state.milestones = Array.isArray(incoming.milestones)
    ? incoming.milestones
    : structuredClone(demo.milestones);
  state.checklist = Array.isArray(incoming.checklist)
    ? incoming.checklist
    : structuredClone(demo.checklist);
  state.files = Array.isArray(incoming.files) ? incoming.files : [];
  state.risks = Array.isArray(incoming.risks) ? incoming.risks : [];
  state.changes = Array.isArray(incoming.change_orders)
    ? incoming.change_orders
    : Array.isArray(incoming.changeOrders)
      ? incoming.changeOrders
      : [];
  state.timeline = Array.isArray(incoming.timeline)
    ? incoming.timeline
    : structuredClone(demo.timeline);
  state.comments = Array.isArray(incoming.comments) ? incoming.comments : [];
  state.revisions = Array.isArray(incoming.revisions) ? incoming.revisions : [];
  draw();
  audit("BOQ received", "Project data loaded for client review");
  $("response-note").textContent =
    "Project estimate received and ready for review.";
});
function respond(action) {
  const reply = {
    type: "golden_thread_boq_response",
    action,
    decision: action,
    project: val(
      data.project_name,
      data.projectName,
      data.name,
      "Untitled Project",
    ),
    boq_id: val(data.boq_id, data.id, null),
    timestamp: new Date().toISOString(),
    comment: $("comment-input")?.value || "",
    signature: state.signed
      ? { name: $("signature-name").value, signed: true }
      : null,
    checklist: state.checklist,
    client: {
      name: $("client-name").value,
      email: $("client-email").value,
      phone: $("client-phone").value,
      company: $("client-company").value,
    },
  };
  try {
    target.postMessage(reply, targetOrigin);
    $("status-label").textContent =
      action === "approve" ? "Estimate approved" : "Revision requested";
    $("approval-chip").textContent =
      action === "approve" ? "APPROVED" : "REVISION REQUESTED";
    $("decision-card").classList.toggle("approved", action === "approve");
    $("decision-card").classList.toggle(
      "revision-requested",
      action === "request_revision",
    );
    $("response-note").textContent =
      action === "approve"
        ? "Your approval has been sent to the project team."
        : "Your revision request has been sent to the project team.";
    audit(
      "Client response",
      action === "approve" ? "Estimate approved" : "Revision requested",
    );
  } catch (e) {
    $("response-note").textContent =
      "We couldn't send your response. Please try again.";
  }
}
["approve-button", "approval-approve"].forEach((id) =>
  $(id).addEventListener("click", () => respond("approve")),
);
["revision-button", "approval-revision"].forEach((id) =>
  $(id).addEventListener("click", () => respond("request_revision")),
);
$("budget-cap").value = String(demo.budget_cap);
$("budget-cap").addEventListener("input", () => {
  data.budget_cap = num($("budget-cap").value);
  renderBudget();
});
$("add-milestone").addEventListener("click", () => {
  state.milestones.push({ label: "New milestone", amount: 0, date: "" });
  renderMilestones();
  audit("Milestone added", "Payment schedule updated");
});
$("milestones-body").addEventListener("input", (e) => {
  const el = e.target;
  if (!el.dataset.milestone) return;
  const item = state.milestones[Number(el.dataset.index)];
  item[el.dataset.milestone] =
    el.dataset.milestone === "amount" ? num(el.value) : el.value;
  $("milestone-total").textContent = cash(
    state.milestones.reduce((s, m) => s + num(m.amount), 0),
  );
});
$("milestones-body").addEventListener("click", (e) => {
  const b = e.target.closest("[data-remove-milestone]");
  if (b) {
    state.milestones.splice(Number(b.dataset.removeMilestone), 1);
    renderMilestones();
  }
});
$("checklist").addEventListener("change", (e) => {
  if (e.target.dataset.check !== undefined) {
    state.checklist[Number(e.target.dataset.check)].done = e.target.checked;
    renderChecklist();
  }
});
$("add-check").addEventListener("click", () => {
  const value = $("check-input").value.trim();
  if (!value) return;
  state.checklist.push({ label: value, done: false });
  $("check-input").value = "";
  renderChecklist();
  audit("Checklist updated", value);
});
$("sign-button").addEventListener("click", () => {
  if (!$("signature-name").value.trim()) {
    $("signature-name").focus();
    $("signature-state").textContent = "Enter your name to sign";
    return;
  }
  state.signed = true;
  $("signature-state").textContent =
    "Signed by " +
    $("signature-name").value.trim() +
    " · " +
    new Date().toLocaleString();
  audit(
    "Electronic signature",
    $("signature-name").value.trim() + " signed the review",
  );
});
$("comment-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const text = $("comment-input").value.trim();
  if (!text) return;
  state.comments.unshift({
    author: val(data.client_name, data.client && data.client.name, "Client"),
    text,
    time: new Date().toLocaleString(),
  });
  $("comment-input").value = "";
  drawComments();
  audit("Comment posted", "Client added a project note");
});
$("add-revision").addEventListener("click", () => {
  const revision = {
    label: "Revision " + (state.revisions.length + 1),
    time: new Date().toLocaleString(),
  };
  state.revisions.unshift(revision);
  drawRevisions();
  audit("Revision logged", revision.label);
});
$("request-files").addEventListener("click", () => {
  target.postMessage(
    {
      type: "REQUEST_PRODUCT_FILES",
      payload: {
        project: val(data.project_name, data.projectName, data.name, "Project"),
      },
    },
    targetOrigin,
  );
  $("response-note").textContent = "File request sent to the project team.";
  audit("Files requested", "Requested project documents");
});
$("doc-version").addEventListener("change", (e) => {
  data.version = e.target.value;
  audit("Document version changed", e.target.value);
});
$("add-risk").addEventListener("click", () => {
  const note = prompt("Describe the risk or review flag:");
  if (note && note.trim()) {
    state.risks.push(note.trim());
    drawRisks();
    audit("Risk flag added", note.trim());
  }
});
$("add-change").addEventListener("click", () => {
  const reason = prompt("Describe this change order:");
  if (reason === null) return;
  const amount = Number(prompt("Enter the change amount in USD:") || 0);
  state.changes.push({
    id: "CO-" + String(state.changes.length + 1).padStart(3, "0"),
    reason: reason || "Change order",
    amount,
  });
  drawChanges();
  audit("Change order added", reason || "Change order");
});
$("rating-stars").addEventListener("click", (e) => {
  const b = e.target.closest("[data-rating]");
  if (!b) return;
  rating = Number(b.dataset.rating);
  $("rating-stars")
    .querySelectorAll("button")
    .forEach((x) =>
      x.classList.toggle("selected", Number(x.dataset.rating) <= rating),
    );
  audit("Experience rating", rating + " out of 5 stars");
});
["pref-email", "pref-sms", "pref-inapp", "pref-dark"].forEach((id) =>
  $(id).addEventListener("change", () => {
    document.body.classList.toggle("dark-theme", $("pref-dark").checked);
    audit(
      "Preference updated",
      id.replace("pref-", "") + " notifications/display",
    );
  }),
);
$("pref-font").addEventListener("input", (e) => {
  document.documentElement.style.setProperty(
    "--portal-font-size",
    e.target.value + "px",
  );
  $("font-size-label").textContent = e.target.value + " px";
});
$("export-summary").addEventListener("click", () => {
  const report = {
    project: data.project_name || data.projectName,
    total: grandTotal,
    baseEstimate: baseTotal,
    categories,
    items: rows,
    budgetCap: num($("budget-cap").value),
    variance: num($("budget-cap").value) - grandTotal,
    milestones: state.milestones,
    changeOrders: state.changes,
    comments: state.comments,
    status: $("status-label").textContent,
  };
  const blob = new Blob([JSON.stringify(report, null, 2)], {
    type: "application/json",
  });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "project-review-summary.json";
  a.click();
  URL.revokeObjectURL(a.href);
  audit("Summary exported", "Downloaded project review summary");
});
$("save-draft").addEventListener("click", () => {
  try {
    localStorage.setItem(
      "fieldwork-review",
      JSON.stringify({
        data,
        state,
        budgetCap: $("budget-cap").value,
        rating,
        client: {
          name: $("client-name").value,
          email: $("client-email").value,
          phone: $("client-phone").value,
          company: $("client-company").value,
        },
      }),
    );
    $("save-status").textContent =
      "Draft saved " + new Date().toLocaleTimeString();
    audit("Draft saved", "Review saved in this browser");
  } catch (e) {
    $("save-status").textContent = "Unable to save draft in this browser.";
  }
});
try {
  const saved = JSON.parse(localStorage.getItem("fieldwork-review") || "null");
  if (saved) {
    if (saved.data) data = { ...data, ...saved.data };
    if (saved.state) state = { ...state, ...saved.state };
    if (saved.budgetCap) data.budget_cap = num(saved.budgetCap);
    if (saved.rating) rating = saved.rating;
    if (saved.client) {
      $("client-name").value = saved.client.name || "";
      $("client-email").value = saved.client.email || "";
      $("client-phone").value = saved.client.phone || "";
      $("client-company").value = saved.client.company || "";
    }
  }
} catch (e) {}
document
  .querySelectorAll(".client-field")
  .forEach((input) =>
    input.addEventListener("change", () =>
      audit("Client profile updated", input.dataset.client + " updated"),
    ),
  );
draw();
if (window.websim && window.websim.screenshotReady)
  window.websim.screenshotReady();