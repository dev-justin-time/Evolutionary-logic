(function () {
  "use strict";

  // Sample arguments per method (positional). Fallback is [] or [{}].
  var SAMPLES = {
    billingStatus: ["0xabc"],
    billingPurchase: ["0xabc", "asset1", "monthly", ""],
    billingConfirm: ["1", ""],
    scPurchase: ["0xabc", "asset1", "monthly", ""],
    scConfirm: ["1", ""],
    worksheets: [],
    monitoringRecent: [],
    docsList: [],
    fetchDocFile: ["American Farmhouse 201225 full.pdf"],
    bimQuantities: [],
    compileIfc: [],
    artifacts: [],
    createArtifact: [{ name: "demo-artifact", type: "bim", payload: {} }],
    deleteArtifact: ["demo-artifact"],
    swarmAllocate: [{ tasks: [{ id: 1, name: "task" }], agents: [{ id: 1, name: "agent" }] }],
    swarmConsensus: [{ votes: [1, 2, 3] }],
    swarmDecompose: [{ task: "build wall" }],
    feedbackAnomaly: [{ values: [1, 2, 3, 100] }],
    feedbackMonitor: [{}],
    feedbackDashboard: [{}],
    botTakeoff: [{ project: "demo" }],
    botEstimate: [{ items: [{ qty: 10, unit: "m2" }] }],
    botClash: [{ elements: [{ x: 0, y: 0, w: 2, h: 2 }, { x: 1, y: 1, w: 2, h: 2 }] }],
    botRfi: [{ subject: "demo rfi" }],
    botScheduler: [{ jobs: [{ id: 1 }] }],
    logicBlocks: [],
    logicBlockRun: [{ block: "AddBlock", inputs: [1, 2] }],
    hardwareSelect: [{ workload: "inference" }],
    formulaEvaluate: [{ formula: "a + b", vars: { a: 1, b: 2 } }],
    trackingList: [],
    trackingCreate: [{ name: "demo-track" }],
    analyticsSummary: [],
    governanceAction: [{ action: "approve" }],
    indexingTaxonomy: [],
    indexingSearch: [{ query: "wall" }],
    leaderboardList: [],
    leaderboardUpdate: [{ user: "demo", score: 10 }],
    ratingRate: [{ item: "demo", rating: 5 }],
    backupCreate: [{ label: "demo-backup" }],
    worksheetTemplates: [],
    aggregationMerge: [{ lists: [[1, 2], [3, 4]] }],
    blackboardPost: [{ topic: "demo", message: "hello" }],
    blackboardTopics: [],
    networkBroadcast: [{ message: "hello" }],
    queueSubmit: [{ job: "demo-job" }],
    visualizationTopology: [{ nodes: [], edges: [] }],
    learningAnalyze: [{ data: [1, 2, 3, 4] }],
    opportunityAnalyze: [{ context: "demo" }],
    automationPipeline: [{ steps: [] }],
    benchmarkingRun: [{}],
    marketplaceList: [],
    marketplacePublish: [{ name: "demo-ability", price: 1 }],
    memorySearch: [{ query: "demo" }],
    evolutionStep: [{}],
    swarmPost: [{ message: "hello" }],
    monitoringLog: [{ event: "demo" }],
    reinforcementAct: [{ state: "s", action: "a" }],
    secretGet: [{ key: "demo" }],
    lineageLink: [{ parent: "a", child: "b" }],
    locationReport: [{ loc: "site" }],
    distillationRun: [{}],
    authSecretKey: [],
    gitSync: [{}],
    graphqlQuery: [{ query: "{ health }" }],
    graphqlMutate: [{ mutation: "mutation { x }" }],
    rlAct: [{ state: "s" }],
    rustAbilities: [],
    rustAbilityExecute: [{ name: "demo", input: {} }],
    competitionRun: [{}],
    humanLoopSubmit: [{ input: "demo" }],
    kbExport: [{}],
    storageStatus: [],
    logEvent: [{ event: "demo" }],
    licenseFlags: [],
    expertsCatalog: [],
    health: [],
    stateSnapshot: [],
    permitSubmit: [{ application: { id: "P1", project: "Demo", permitType: "building", applicant: "Test", address: "123 Main", value: 100000, sqft: 2000, description: "Demo project" } }],
    permitList: [],
    permitGet: ["P1"],
    permitReview: [{ id: "P1" }],
    permitPull: [{ id: "P1" }],
    permitInspection: [{ id: "P1" }],
    permitAttach: [{ id: "P1", file: { name: "plan.pdf", url: "", type: "plan" } }],
    permitPlansUpload: [],
    clientBoq: [{ boq: { project_name: "Demo", total_cost: 100000, total_elements: 100, materials: [] } }],
    clientResponse: [{ project: "Demo", action: "approve", comment: "ok" }],
    clientApprovals: [],
    clientApprovalGet: ["Demo"],
    clientChangeOrder: [{ project: "Demo", reason: "revision", amount: 5000 }],
    clientAttach: [{ project: "Demo", file: { name: "doc.pdf", url: "", type: "product" } }],
    clientFilesUpload: [],
    websimSites: [],
    websimRegister: [{ key: "demo", name: "Demo Site", url: "https://example.com", type: "generic" }],
    websimDispatch: [{ site: "permit-review", type: "RFI_PERMIT_APPLICATION", payload: {} }],
    websimResponse: [{ site: "permit-review", type: "PERMIT_REVIEW_COMPLETE", payload: {} }],
    websimHistory: []
  };

  // Primary page assignment for each method.
  var PAGE = {
    subscription: ["billingStatus", "billingPurchase", "billingConfirm", "scPurchase", "scConfirm"],
    "bim-reconciliation": ["bimQuantities", "compileIfc", "artifacts", "createArtifact", "deleteArtifact"],
    "swarm-compute": ["swarmAllocate", "swarmConsensus", "swarmDecompose", "swarmPost", "aggregationMerge", "blackboardPost", "blackboardTopics", "networkBroadcast", "queueSubmit", "visualizationTopology", "swarmAgentSend", "swarmMemoryStore", "swarmSimRun"],
    "command-center": ["botTakeoff", "botEstimate", "botClash", "botRfi", "botScheduler", "upload", "docsList", "fetchDocFile", "floorplanAnalyze"],
    "knowledge-core": ["trackingList", "trackingCreate", "analyticsSummary", "stateSnapshot", "governanceAction", "indexingTaxonomy", "indexingSearch", "leaderboardList", "leaderboardUpdate", "ratingRate", "backupCreate", "worksheetTemplates", "worksheets", "secretGet", "lineageLink", "locationReport", "distillationRun", "authSecretKey", "gitSync", "graphqlQuery", "graphqlMutate", "rlAct", "kbExport", "storageStatus", "logEvent", "licenseFlags", "expertsCatalog", "rustAbilities", "rustAbilityExecute", "competitionRun", "humanLoopSubmit", "monitoringRecent", "monitoringLog", "marketplaceList", "marketplacePublish", "memorySearch", "evolutionStep", "reinforcementAct", "learningAnalyze", "opportunityAnalyze", "automationPipeline", "benchmarkingRun"],
    "block-editor": ["logicBlocks", "logicBlockRun"],
    "spatial-studio": ["hardwareSelect", "formulaEvaluate"],
    "template-factory": ["marketplaceList", "marketplacePublish", "memorySearch", "evolutionStep"],
    demos: [],
    "api-explorer": [],
    "permit-review": ["permitSubmit", "permitList", "permitGet", "permitReview", "permitPull", "permitInspection", "permitAttach", "permitPlansUpload"],
    "client-approval": ["clientBoq", "clientResponse", "clientApprovals", "clientApprovalGet", "clientChangeOrder", "clientAttach", "clientFilesUpload"],
    "websim-api-manager": ["websimSites", "websimRegister", "websimDispatch", "websimResponse", "websimHistory"],
    "forma-ar": ["websimSites", "websimDispatch", "websimResponse"],
    "ar-vr": ["websimSites", "websimDispatch", "websimResponse"]
  };

  // Build reverse map method -> page
  var METHOD_PAGE = {};
  Object.keys(PAGE).forEach(function (p) {
    PAGE[p].forEach(function (m) { METHOD_PAGE[m] = p; });
  });

  var ALL_METHODS = Object.keys(SAMPLES);

  function pageOf(method) {
    return METHOD_PAGE[method] || "knowledge-core";
  }

  function sampleOf(method) {
    return (method in SAMPLES) ? SAMPLES[method] : [];
  }

  function makeCard(method) {
    var card = document.createElement("div");
    card.className = "uc-card";
    card.style.cssText = "background:#1E201E;border:1px solid #414844;border-radius:8px;padding:10px;margin:6px 0;";
    var title = document.createElement("div");
    title.style.cssText = "font-weight:600;margin-bottom:4px;";
    title.textContent = method;
    var meta = document.createElement("div");
    meta.style.cssText = "font-size:11px;color:#9AA0A6;margin-bottom:6px;";
    meta.textContent = "OTAPI." + method + "(...)  ->  " + pageOf(method);
    var argsInput = document.createElement("input");
    argsInput.type = "text";
    argsInput.value = JSON.stringify(sampleOf(method));
    argsInput.style.cssText = "width:100%;background:#0C0F0D;border:1px solid #414844;border-radius:4px;color:#E2E3E0;padding:4px;font-family:monospace;font-size:12px;margin-bottom:6px;";
    var btn = document.createElement("button");
    btn.textContent = "Run";
    btn.style.cssText = "padding:4px 10px;background:#2563eb;border:none;border-radius:4px;color:#fff;cursor:pointer;font-size:12px;margin-right:6px;";
    var status = document.createElement("span");
    status.style.cssText = "font-size:12px;color:#9AA0A6;";
    status.textContent = "Idle";
    var pre = document.createElement("pre");
    pre.style.cssText = "background:#0C0F0D;padding:6px;border-radius:4px;max-height:200px;overflow:auto;font-size:11px;margin-top:6px;white-space:pre-wrap;";
    pre.textContent = "";
    btn.onclick = async function () {
      var args;
      try { args = JSON.parse(argsInput.value.trim()); }
      catch (e) { status.textContent = "Bad JSON"; return; }
      if (!Array.isArray(args)) args = [args];
      status.textContent = "Running...";
      try {
        var res = await OTAPI[method].apply(OTAPI, args);
        status.textContent = "Done";
        pre.textContent = JSON.stringify(res, null, 2);
      } catch (e) {
        status.textContent = "Error";
        pre.textContent = (e && e.message) ? e.message : String(e);
      }
    };
    card.appendChild(title);
    card.appendChild(meta);
    card.appendChild(argsInput);
    card.appendChild(btn);
    card.appendChild(status);
    card.appendChild(pre);
    return card;
  }

  function render(container, pageFilter) {
    if (!container) return;
    container.innerHTML = "";
    var list = ALL_METHODS.filter(function (m) {
      if (pageFilter === "all") return true;
      return pageOf(m) === pageFilter;
    });
    list.forEach(function (m) {
      container.appendChild(makeCard(m));
    });
    if (list.length === 0) {
      container.textContent = "No use cases for this page.";
    }
  }

  function autoInject() {
    if (typeof OTAPI === "undefined") return;
    var file = (location.pathname.split("/").pop() || "").replace(".html", "");
    var pageFilter = file;
    // normalize
    if (file === "api-explorer" || file === "demos") pageFilter = "all";

    var section = document.createElement("section");
    section.id = "ot-usecases";
    section.style.cssText = "margin:24px 16px;padding:16px;background:#151816;border-top:1px solid #414844;";
    var h = document.createElement("h2");
    h.textContent = "Backend use cases (" + (pageFilter === "all" ? "all endpoints" : pageFilter) + ")";
    h.style.cssText = "font-size:16px;font-weight:700;margin-bottom:8px;color:#E2E3E0;";
    var desc = document.createElement("p");
    desc.textContent = "Each card calls one OTAPI method with editable sample args. Edit the JSON and click Run.";
    desc.style.cssText = "font-size:12px;color:#9AA0A6;margin-bottom:12px;";
    var grid = document.createElement("div");
    grid.style.cssText = "display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:8px;";
    section.appendChild(h);
    section.appendChild(desc);
    section.appendChild(grid);
    document.body.appendChild(section);
    render(grid, pageFilter);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", autoInject);
  } else {
    autoInject();
  }

  window.OTUseCases = { render: render, list: ALL_METHODS, pageOf: pageOf, sampleOf: sampleOf };
})();
