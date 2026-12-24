# TAKEOFF CONTEST ENTRY — Deployment Plan

## Contest Strategy

Goal: deliver the best user value at the lowest dev cost. Judging is on final product output. Longer work is allowed if it improves output.

Core bet: one portable folder, zero paid infra, client-first compute, shared logic, and proven desktop assets wired by prompts.

## Topic 1: Architecture and Portability

- Method: single self-contained folder with frontend, backend, and vendor assets.
- Why better: judges can run it anywhere with one command. No hidden cloud deps.
- How: copy frontend pages, api.js, api_server.py, and vendor imports. Keep paths relative.

## Topic 2: Frontend GUI Value

- Method: keep 12 existing pages and add domain sections for LiDAR, PDF-to-BIM, floorplan AI, 3D conversion, BIM quantities.
- Why better: covers the full takeoff loop in one UI.
- How: add pages that reuse shared OTAPI and storage keys.

## Topic 3: Centralized Logic

- Method: create `frontend/ot-core.js` for storage keys, API base, theme, and shared helpers.
- Why better: cuts duplication and bugs across pages.
- How: load ot-core.js before page scripts; replace inline duplicates.

## Topic 4: Performance and Compute

- Method: use the user device for storage and compute where practical; cache ONNX and point clouds locally; stream large data.
- Why better: lowers server cost and latency.
- How: IndexedDB for point clouds, localStorage for settings, Web Worker for parsing.

## Topic 5: Memory and Risk Reduction

- Method: lazy-load heavy modules; release buffers after use; guard nulls.
- Why better: stable on low-end devices.
- How: dynamic import and explicit cleanup.

## Topic 6: Hosting and Cost

- Free/low-cost options:
  - Frontend: GitHub Pages or Cloudflare Pages (free).
  - Backend: Render free tier or Fly.io free allowance.
  - Database: SQLite file on persistent disk (free tiers) or Turso free.
  - Large assets: GitHub releases or Cloudflare R2 free tier.
- Why better: zero to near-zero cost while keeping full features.
- Plan: start free; upgrade only if usage demands.

## Topic 7: Security and Abuse Protection

- Method: validate inputs, rate-limit endpoints, CORS allowlist, secret via env, read-only public assets.
- Why better: protects project from theft and abuse at low cost.
- How: FastAPI middleware, env-based secrets, no keys in frontend.

## Topic 8: Integration of ADD.MD Findings

- Method: use PROMPTS.md to wire each asset into codebase and pages.
- Why better: clear, repeatable steps for any model.
- How: each prompt names source, target, and acceptance check.

## Topic 9: Metrics to Win

- Track: page load time, API latency, error rate, memory use, and user task completion.
- Why better: proves improvement with numbers.
- How: simple console metrics and server logs.

## Topic 10: Final Output

- Deliverable: portable folder with runnable app, docs, and prompts.
- Acceptance: open index.html, run backend, complete one takeoff flow.
"