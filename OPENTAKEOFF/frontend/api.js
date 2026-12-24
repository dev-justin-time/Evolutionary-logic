(function () {
  const BASE = (window.OPENTAKEOFF_API_BASE || "http://localhost:8000");
  async function request(path, options) {
    let res;
    try { res = await fetch(BASE + path, options); }
    catch (e) { throw new Error("Network error: " + (e && e.message ? e.message : e)); }
    if (!res.ok) throw new Error("HTTP " + res.status);
    const ct = res.headers.get('content-type') || '';
    if (ct.indexOf('application/json') === -1) return null;
    try { return await res.json(); } catch (e) { return null; }
  }
  window.OTAPI = {
    base: BASE,
    health: () => request("/health"),
    billingStatus: (wallet) => request("/billing/status/" + encodeURIComponent(wallet)),
    billingPurchase: (wallet, asset, period, txHash) =>
      request("/billing/purchase", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ wallet, asset, period, tx_hash: txHash || "" })
      }),
    billingConfirm: (id, txHash) =>
      request("/billing/confirm/" + id + "?tx_hash=" + encodeURIComponent(txHash || ""), { method: "POST" }),
    scPurchase: (wallet, asset, period, txHash) =>
      request("/smart-contract/purchase", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ wallet, asset, period, tx_hash: txHash || "" })
      }),
    scConfirm: (id, txHash) =>
      request("/smart-contract/confirm/" + id + "?tx_hash=" + encodeURIComponent(txHash || ""), { method: "POST" }),
    worksheets: () => request("/worksheets"),
    monitoringRecent: () => request("/monitoring/recent"),
    upload: (file) => {
      const fd = new FormData();
      fd.append("file", file);
      return request("/upload", { method: "POST", body: fd });
    },
    floorplanAnalyze: (file) => {
      const fd = new FormData();
      fd.append("file", file);
      return request("/floorplan/analyze", { method: "POST", body: fd });
    },
    bimQuantities: () => request("/bim/quantities"),
    compileIfc: () => request("/bim/compile-ifc", { method: "POST" }),
    artifacts: () => request("/artifacts"),
    createArtifact: (payload) => request("/artifacts", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    deleteArtifact: (id) => request("/artifacts/" + encodeURIComponent(id), { method: "DELETE" }),
    swarmAllocate: (payload) => request("/swarm/allocate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    swarmConsensus: (payload) => request("/swarm/consensus", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    swarmDecompose: (payload) => request("/swarm/decompose", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    feedbackAnomaly: (payload) => request("/feedback/anomaly", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    feedbackMonitor: (payload) => request("/feedback/monitor", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    feedbackDashboard: (payload) => request("/feedback/dashboard", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    botTakeoff: (payload) => request("/bot/takeoff", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    botEstimate: (payload) => request("/bot/estimate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    botClash: (payload) => request("/bot/clash", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    logicBlocks: () => request("/logic-blocks"),
    logicBlockRun: (payload) => request("/logic-blocks/run", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    hardwareSelect: (payload) => request("/hardware/select", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    formulaEvaluate: (payload) => request("/formula/evaluate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    trackingList: () => request("/tracking/list"),
    trackingCreate: (payload) => request("/tracking/create", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    analyticsSummary: () => request("/analytics/summary"),
    governanceAction: (payload) => request("/governance/action", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    indexingTaxonomy: () => request("/indexing/taxonomy"),
    indexingSearch: (payload) => request("/indexing/search", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    leaderboardList: () => request("/leaderboard/list"),
    leaderboardUpdate: (payload) => request("/leaderboard/update", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    ratingRate: (payload) => request("/rating/rate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    backupCreate: (payload) => request("/backup/create", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    worksheetTemplates: () => request("/worksheet/templates"),
    aggregationMerge: (payload) => request("/aggregation/merge", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    blackboardPost: (payload) => request("/blackboard/post", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    blackboardTopics: () => request("/blackboard/topics"),
    networkBroadcast: (payload) => request("/network/broadcast", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    queueSubmit: (payload) => request("/queue/submit", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    visualizationTopology: (payload) => request("/visualization/topology", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    learningAnalyze: (payload) => request("/learning/analyze", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    opportunityAnalyze: (payload) => request("/opportunity/analyze", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    automationPipeline: (payload) => request("/automation/pipeline", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    benchmarkingRun: (payload) => request("/benchmarking/run", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    marketplaceList: () => request("/marketplace/list"),
    marketplacePublish: (payload) => request("/marketplace/publish", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    memorySearch: (payload) => request("/memory/search", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    evolutionStep: (payload) => request("/evolution/step", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    swarmPost: (payload) => request("/swarm/post", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    monitoringLog: (payload) => request("/monitoring/log", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    reinforcementAct: (payload) => request("/reinforcement/act", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    secretGet: (payload) => request("/secret/get", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    lineageLink: (payload) => request("/lineage/link", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    locationReport: (payload) => request("/location/report", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    distillationRun: (payload) => request("/distillation/run", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    humanLoopSubmit: (payload) => request("/human-loop/submit", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    rustAbilities: () => request("/rust-abilities"),
    rustAbilityExecute: (payload) => request("/rust-ability/execute", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    expertsCatalog: () => request("/experts/catalog"),
    competitionRun: (payload) => request("/competition/run", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    swarmAgentSend: (payload) => request("/swarm-agent/send", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    swarmMemoryStore: (payload) => request("/swarm-memory/store", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    swarmSimRun: (payload) => request("/swarm-sim/run", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    licenseFlags: () => request("/license/flags"),
    storageStatus: () => request("/storage/status"),
    botRfi: (payload) => request("/bot/rfi", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    botScheduler: (payload) => request("/bot/scheduler", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    rlAct: (payload) => request("/rl/act", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    authSecretKey: () => request("/auth/secret-key"),
    graphqlQuery: (payload) => request("/graphql/query", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    graphqlMutate: (payload) => request("/graphql/mutate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    gitSync: (payload) => request("/git/sync", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    kbExport: (payload) => request("/kb/export", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
    logEvent: () => request("/log/event")
  };
})();
