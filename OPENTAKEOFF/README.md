# OpenTakeoff

Rebuilt project, organized by domain. See `docs/root/OpenTakeoff.MD` for the merged documentation.

## Domains

- `frontend/` — web UI, pages, shared `ot-core.js`.
- `packages/` — Rust and Python packages (logic-blocks, bot-evolution, formula-memory, swarm-coordination, hardware-optimizer, master-archive, ability-composition, feedback-loop).
- `tools/` — API server, inference, migration scripts.
- `vendor/` — copied desktop logic by domain.
- `tests/` — integration and smoke tests.

## Build

Rust: `cd packages/<crate> && cargo build && cargo test`
Python: `cd packages/<pkg> && python -m compileall -q src && python -m pytest -q`
API: `python tools/api_server.py`