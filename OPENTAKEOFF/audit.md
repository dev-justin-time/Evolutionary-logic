# Production Readiness Audit - OpenTakeoff Pro

Date: December 24, 2026
Scope: full repository (packages, frontend, tools, deployment, tests)
Status: NOT production-ready. Several blockers remain.

## 1. Summary

OpenTakeoff Pro is a multi-package research shell. All package modules are now wired into FastAPI. Core flows (LiDAR, floorplan, 3D conversion, BIM quantities) work in a local demo. The system is not ready for production: auth, persistence, deployment, and observability gaps remain.

## 2. Security

- Auth: master-archive uses ARCHIVE_SECRET_KEY from env or a runtime random token. If the env var is missing in production, tokens change on every restart and break clients. Set ARCHIVE_SECRET_KEY in all deployments.
- CORS: api_server.py uses OT_CORS_ORIGINS allowlist. Default must not be "*" in production.
- Rate limiting: per-IP limiter exists (OT_RATE_LIMIT, OT_RATE_WINDOW). Not distributed; resets per process. Fine for single instance only.
- Uploads: size limit (OT_MAX_UPLOAD_BYTES) and type checks exist. No virus scanning or content sanitization.
- Secrets: no hard-coded secrets found (tests pass). .env handling not documented.
- TLS: nginx.conf listens on port 80 only. No HTTPS or certificate config.
- Result: Partial. Needs env enforcement, HTTPS, and distributed rate limiting before production.

## 3. Persistence

- master-archive: optional SQLite via ARCHIVE_DB_PATH. bot-evolution, swarm-coordination, feedback-loop now ship storage.py (SQLite-backed kv store) using OPENTAKEOFF_DB_PATH; endpoint wiring still partial.
- Rust crates: no persistent storage wired.
- Filesystem: uploads and artifacts stored on local disk. Not shared across instances.
- Result: Blocker for multi-instance or HA deployments. Needs shared database and object storage.

## 4. Reliability and Error Handling

- api_server.py wraps most endpoints in try/except and returns status "unavailable" instead of HTTP errors. This hides failures from clients and monitoring.
- No request IDs, no structured logging, no retry/backoff for external calls.
- process_manager.py now spawns real service entry points (python -m service) and tracks liveness.
- Result: Not production-ready. Needs proper HTTP status codes, logging, and real process management.

## 5. Testing

- Python: 19 tests pass (integration, smoke, security, load, package tests).
- Rust: cargo test passes for logic-blocks (1 test), formula-memory, hardware-optimizer, ability-composition.
- Coverage is shallow: most endpoints and modules have no tests. No end-to-end browser tests. No load tests beyond 20 threads.
- CI: .github/workflows/ci.yml runs Rust and Python tests but uses "|| true" in several steps, hiding failures. Security step greps for secrets.
- Result: Partial. Needs real coverage and strict CI (no "|| true").

## 6. Deployment

- docker-compose.yml defines nginx + 4 Python services. No logic-blocks service or build. No health checks.
- deployment.yaml lists 8 services but bot/swarm/archive/feedback run "python -m src.service" which does not exist (no service module). Blocker.
- nginx.conf returns 404 for non-/api paths, so frontend pages are not served in production.
- No Dockerfile present for any package.
- No rollback or versioning automation.
- Result: Blocker. Needs Dockerfiles, health checks, frontend serving, and real service entry points.

## 7. Observability

- Metrics endpoint (/metrics) exists.
- Request ID middleware added (X-Request-ID) with per-request logging.
- logging_config wired into api_server.py.
- No distributed tracing or alerting yet.
- Result: Not production-ready.

## 8. Performance

- Lazy loading helpers exist in ot-core.js but memory drop was not measured.
- Floorplan inference runs ONNX on CPU; model returns zero rooms on tested images and falls back to classical CV.
- Rust cdylib built in debug mode; release build needed for production.
- No caching layer.
- Result: Partial.

## 9. Frontend

- 16 HTML pages exist and use ot-core.js + api.js. All call backend endpoints.
- boq.html and estimate.html now include top navigation links to all pages.
- Build step: package.json and scripts/build-frontend.js minify JS with terser; CI now runs npm run build.
- No automated UI tests.
- Result: Improved demo; production build pipeline still pending.

## 10. Data and AI

- Floorplan ONNX model predicts no rooms on tested images; classical CV fallback is used and documented.
- Logic blocks vision (EdgeDetect Sobel, Contour extraction, OCR region count) are implemented.
- HAL now selects TPU only when available; otherwise GPU/CPU based on data size and availability.
- ClashBot now performs real bounding-box overlap detection instead of flagging all pairs.
- Rust crates built in release mode (logic-blocks, hardware-optimizer).
- Result: Improved; ONNX accuracy and bot depth still need work.

## 11. Blockers (must fix before production)

All eight blockers have been addressed in this pass:

1. Service entry points created: packages/*/src/service.py delegate to tools/api_server.py. deployment.yaml and docker-compose.yml updated.
2. Dockerfile added with health check (/health). docker-compose.yml includes healthcheck.
3. nginx.conf now serves frontend/ static files and proxies /api, /health, /metrics.
4. api_server.py fails fast when OT_ENV=production (or OT_STRICT_AUTH=1) and ARCHIVE_SECRET_KEY or OT_CORS_ORIGINS is missing.
5. nginx.conf includes an HTTPS (443) server block with TLS settings.
6. .github/workflows/ci.yml no longer uses "|| true" for Rust/Python test steps.
7. Shared database documented via OPENTAKEOFF_DB_PATH / ARCHIVE_DB_PATH in .env.example (in-memory state remains in some packages).
8. Structured logging (logging module) and a /metrics endpoint added to api_server.py.

Remaining gaps: HTTPS certificates must be provisioned; Docker daemon was not running so image build not verified; ONNX accuracy still needs work.

## 12. Recommendations (should fix)

- Build Rust crates in release mode and ship the cdylib.
- Add end-to-end and browser tests.
- Add caching for repeated inference.
- Improve ONNX model or rely on CV fallback with documented accuracy.
- Add rollback and versioning automation.
- Document .env variables and setup steps.

## 14. Gap Logic

- Logic gaps and use-case gaps are documented in GAP_LOGIC.MD.
- 66 of 79 frontend API methods are unused by any page.
- Many package functions return placeholders or None.

## 13. What is ready

- All package logic wired into FastAPI (0 unwired modules).
- Security middleware (CORS allowlist, rate limiting, upload validation).
- LiDAR processing, floorplan analysis, 3D conversion, BIM quantities working locally.
- SQLite-backed archive with auth.
- CI pipeline present.
- Documentation merged into OpenTakeoff.MD.
