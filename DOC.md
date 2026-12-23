# HTML Gaps and Wiring Plan

## Scope
This document lists gaps in the frontend HTML pages under `frontend/` and `frontend/pages/`. It also records the plan to wire available project logic first, then create new logic as needed.

## Current HTML State
- `frontend/index.html` is a simple navigation shell. It links to all pages but shows static welcome text.
- `frontend/pages/*.html` are full Stitch screens. They contain large inline CSS/JS and mock data.
- No page calls backend APIs. All metrics, lists, and statuses are hardcoded.

## Gap List
1. No backend connection. Pages do not fetch data from Python/Rust logic.
2. Mock data everywhere. Metrics, projects, uploads, clashes, and BOQ values are static.
3. No authentication flow. No login, token storage, or role checks in UI.
4. File upload is mock. `handleRealFiles` stores names in localStorage only.
5. No real takeoff/estimate/clash execution from UI.
6. No billing/subscription integration. Subscription page is static.
7. No smart contract/NFT license status in UI.
8. No worksheet or algorithm inventory views.
9. No location report or compliance views.
10. No monitoring dashboard data.
11. Remote placeholder images may fail offline.
12. Internal links were Stitch paths; now rewired to local pages.
13. No loading, empty, or error states.
14. No accessibility review beyond basic markup.
15. No responsive verification.
16. No tests for frontend behavior.

## Available Project Logic
- Rust crates: logic-blocks, formula-memory, hardware-optimizer, ability-composition.
- Python packages: bot-evolution, swarm-coordination, master-archive, feedback-loop.
- Master archive: artifacts, billing, license, smart contract, worksheets, backup, migration.
- Feedback loop: monitoring, anomaly detection, dashboard, benchmarking.
- REST handlers in `packages/master-archive/src/api/rest.py`.

## Wiring Plan
1. Add a small HTTP API server exposing available logic.
2. Add a shared frontend client (`frontend/api.js`).
3. Wire Command Center to health, metrics, and project data first.
4. Wire Subscription to billing/smart contract endpoints.
5. Wire remaining pages to their matching logic.
6. Create new logic only where no implementation exists.

## New Logic Needed
- HTTP server wrapper for existing handlers.
- Frontend auth token storage and refresh.
- Real upload endpoint and job status.
- Real takeoff/estimate/clash endpoints.
- Dashboard aggregation endpoint.
- Worksheet and algorithm inventory endpoints.
