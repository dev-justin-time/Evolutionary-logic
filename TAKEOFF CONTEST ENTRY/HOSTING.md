# Hosting Options

| Option | Cost | Best For | Notes |
|---|---|---|---|
| GitHub Pages | Free | Static frontend | Simple, no backend |
| Cloudflare Pages | Free | Static frontend | Fast CDN |
| Render free tier | Free | Python backend | Sleeps after idle |
| Fly.io free allowance | Free-ish | Python backend | Good for small APIs |
| Turso | Free tier | SQLite DB | Edge-friendly |
| Cloudflare R2 | Free tier | Large assets | Good for models |
| Vercel | Free tier | Next.js PDF app | Easy deploy |

Recommendation: frontend on Cloudflare Pages, backend on Render free tier, DB as SQLite file, large assets on R2.

## Deployment Plan
1. Frontend: build static files from `frontend/` and deploy to Cloudflare Pages. Set `OT_API_BASE` to the backend URL.
2. Backend: deploy `tools/api_server.py` to Render. Set env vars: `OT_CORS_ORIGINS`, `OT_RATE_LIMIT`, `OT_MAX_UPLOAD_BYTES`, `OT_RATE_WINDOW`.
3. Assets: upload ONNX model and vendor CSVs to Cloudflare R2; point `ROOT` vendor path or mount R2.
4. Health check: `GET /health` must return `{"status":"ok"}`.
5. Smoke test: `/upload` with a sample PDF, `/floorplan/analyze` with a blueprint image, `/bim/quantities` returns totals.
"