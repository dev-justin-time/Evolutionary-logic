# Security

## Implemented (Prompt H)
- CORS allowlist via `OT_CORS_ORIGINS` (default local dev origins).
- Per-IP rate limiting via `OT_RATE_LIMIT`/`OT_RATE_WINDOW` (default 60 req/60s).
- Upload validation: filename safety, max size (`OT_MAX_UPLOAD_BYTES`, default 25MB), content-type allowlist. and Abuse Protection

- Keep secrets in env vars; never in frontend.
- Validate all inputs in api_server.py.
- Rate limit endpoints (e.g., 60 req/min per IP).
- Use CORS allowlist instead of * in production.
- Serve assets read-only.
- Log errors without exposing internals.
- Use HTTPS in production.
"