(function () {
  var API_BASE = (window.OPENTAKEOFF_API_BASE || "http://localhost:8000");
  window.OPENTAKEOFF_API_BASE = API_BASE;

  var STORAGE_KEYS = {
    web3Wallet: "opentakeoff_web3_wallet",
    subscriptionTier: "opentakeoff_subscription_tier",
    themeMode: "opentakeoff_theme_mode",
    activeProject: "opentakeoff_active_project",
    uploadedSheets: "opentakeoff_uploaded_sheets",
    lastUpload: "opentakeoff_last_upload",
    lastFloorplan: "opentakeoff_last_floorplan",
    committedQuantities: "opentakeoff_committed_quantities",
    promotedMutations: "opentakeoff_promoted_mutations",
    apiKey: "opentakeoff_api_key",
    webgpuMetrics: "opentakeoff_webgpu_metrics",
    canvasTakeoff: "opentakeoff_canvas_takeoff",
    lidarAlignment: "opentakeoff_lidar_alignment",
    knowledgeSync: "opentakeoff_knowledge_sync",
    batchExport: "opentakeoff_batch_export",
    lastConversion: "opentakeoff_last_conversion"
  };

  function get(key) { try { return localStorage.getItem(key); } catch (e) { return null; } }
  function set(key, value) { try { localStorage.setItem(key, value); } catch (e) {} }
  function remove(key) { try { localStorage.removeItem(key); } catch (e) {} }

  function applyTheme(mode) {
    var isVellum = mode === "vellum";
    document.documentElement.classList.toggle("vellum", isVellum);
    document.documentElement.classList.toggle("dark", !isVellum);
  }

  function setTheme(mode) {
    set(STORAGE_KEYS.themeMode, mode);
    applyTheme(mode);
  }

  function getTheme() {
    return get(STORAGE_KEYS.themeMode) || "dark";
  }

  function initTheme() {
    applyTheme(getTheme());
  }

  var _cleanupFns = [];
  function onCleanup(fn) { if (typeof fn === "function") _cleanupFns.push(fn); }
  function cleanup() {
    _cleanupFns.forEach(function (fn) { try { fn(); } catch (e) {} });
    _cleanupFns = [];
    // release large canvases/contexts if present
    try {
      document.querySelectorAll("canvas").forEach(function (c) {
        var ctx = c.getContext && c.getContext("2d");
        if (ctx && ctx.clearRect) ctx.clearRect(0, 0, c.width, c.height);
      });
    } catch (e) {}
  }
  var _lazyStats = { loaded: [], totalMs: 0 };
  function lazyLoad(src) {
    return new Promise(function (resolve, reject) {
      if (document.querySelector('script[src="' + src + '"]')) { resolve(); return; }
      var start = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
      var s = document.createElement("script");
      s.src = src; s.async = true;
      s.onload = function () {
        var end = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
        _lazyStats.loaded.push({ src: src, ms: Math.round(end - start) });
        _lazyStats.totalMs += Math.round(end - start);
        try { set(STORAGE_KEYS.webgpuMetrics, JSON.stringify(_lazyStats)); } catch (e) {}
        resolve();
      };
      s.onerror = function () { reject(new Error("Failed to load " + src)); };
      document.head.appendChild(s);
    });
  }
  function lazyLoadStats() { return _lazyStats; }
  if (typeof window !== "undefined") {
    window.addEventListener("pagehide", cleanup);
    window.addEventListener("beforeunload", cleanup);
  }

  // Shared data system: pub/sub over localStorage with cross-tab updates.
  var _listeners = {};
  function emit(key, value) {
    var list = _listeners[key] || [];
    list.forEach(function (fn) { try { fn(value); } catch (e) {} });
    // cross-tab via storage event is automatic; also broadcast via BroadcastChannel if available
    try { if (window.BroadcastChannel) { var bc = new BroadcastChannel('ot-core'); bc.postMessage({ key: key, value: value }); bc.close(); } } catch (e) {}
  }
  function on(key, fn) {
    if (!_listeners[key]) _listeners[key] = [];
    _listeners[key].push(fn);
    return function () { _listeners[key] = (_listeners[key] || []).filter(function (f) { return f !== fn; }); };
  }
  function setShared(key, value) {
    set(key, typeof value === 'string' ? value : JSON.stringify(value));
    emit(key, value);
  }
  function getShared(key) {
    var raw = get(key);
    if (raw === null) return null;
    try { return JSON.parse(raw); } catch (e) { return raw; }
  }
  try {
    window.addEventListener('storage', function (ev) {
      if (ev.key && _listeners[ev.key]) {
        var v = ev.newValue;
        try { v = JSON.parse(v); } catch (e) {}
        emit(ev.key, v);
      }
    });
    if (window.BroadcastChannel) {
      var _bc = new BroadcastChannel('ot-core');
      _bc.onmessage = function (e) { if (e.data && e.data.key) emit(e.data.key, e.data.value); };
    }
  } catch (e) {}

  window.OTCore = {
    apiBase: API_BASE,
    storageKeys: STORAGE_KEYS,
    get: get,
    set: set,
    remove: remove,
    applyTheme: applyTheme,
    setTheme: setTheme,
    getTheme: getTheme,
    initTheme: initTheme,
    onCleanup: onCleanup,
    cleanup: cleanup,
    lazyLoad: lazyLoad,
    lazyLoadStats: lazyLoadStats,
    on: on,
    emit: emit,
    setShared: setShared,
    getShared: getShared
  };
})();