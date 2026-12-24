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
    compileIfc: () => request("/bim/compile-ifc", { method: "POST" })
  };
})();
