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
"