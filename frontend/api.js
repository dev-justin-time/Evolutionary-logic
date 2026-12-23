(function () {
  const BASE = (window.OPENTAKEOFF_API_BASE || "http://localhost:8000");
  async function request(path, options) {
    const res = await fetch(BASE + path, options);
    if (!res.ok) throw new Error("HTTP " + res.status);
    return res.json();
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
    monitoringRecent: () => request("/monitoring/recent")
  };
})();
