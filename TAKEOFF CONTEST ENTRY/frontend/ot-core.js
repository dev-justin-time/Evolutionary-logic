(function () {
  window.OTCore = {
    storageKeys: {
      wallet: "opentakeoff_web3_wallet",
      tier: "opentakeoff_subscription_tier",
      theme: "opentakeoff_theme"
    },
    get: function (key) { try { return localStorage.getItem(key); } catch (e) { return null; } },
    set: function (key, value) { try { localStorage.setItem(key, value); } catch (e) {} },
    remove: function (key) { try { localStorage.removeItem(key); } catch (e) {} }
  };
})();
"