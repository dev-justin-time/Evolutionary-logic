# Security and Abuse Protection

- Keep secrets in env vars; never in frontend.
- Validate all inputs in api_server.py.
- Rate limit endpoints (e.g., 60 req/min per IP).
- Use CORS allowlist instead of * in production.
- Serve assets read-only.
- Log errors without exposing internals.
- Use HTTPS in production.
"