import os
from playwright.sync_api import sync_playwright

BASE = os.getenv("OT_FRONTEND_URL", "http://127.0.0.1:8080")
PAGES = [
    "index.html",
    "pages/api-explorer.html",
    "pages/bim-reconciliation.html",
    "pages/block-editor.html",
    "pages/boq.html",
    "pages/command-center.html",
    "pages/demos.html",
    "pages/estimate.html",
    "pages/kitchen-analysis.html",
    "pages/knowledge-core.html",
    "pages/model.html",
    "pages/agent.html",
    "pages/landing.html",
    "pages/pdf-to-bim.html",
    "pages/point-cloud-forge.html",
    "pages/permit-review.html",
    "pages/client-approval.html",
    "pages/forma-ar.html",
    "pages/ar-vr.html",
    "pages/build-review.html",
    "pages/phone-link.html",
    "pages/packages.html",
    "pages/spatial-canvas.html",
    "pages/spatial-studio.html",
    "pages/subscription.html",
    "pages/swarm-compute.html",
    "pages/template-factory.html",
    "pages/websim-api-manager.html",
]

def test_pages_load():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        for pg in PAGES:
            url = f"{BASE}/{pg}"
            resp = page.goto(url, wait_until="domcontentloaded", timeout=30000)
            assert resp is not None and resp.ok, f"{pg} failed to load: {resp}"
            # use cases panel injected
            page.wait_for_timeout(500)
            # use-case panel injected on every page
            assert page.locator("#ot-usecases").count() >= 1, f"{pg} missing use-case panel"
        browser.close()
        # allow some console errors but report
        print("console errors:", len(errors))
        for e in errors[:10]:
            print(" -", e)

if __name__ == "__main__":
    test_pages_load()
    print("ALL PAGES LOADED")
