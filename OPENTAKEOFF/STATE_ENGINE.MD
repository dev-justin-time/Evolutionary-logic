# Centralized State Engine — OpenTakeoff Pro

Date: December 24, 2026

## Purpose

Single source of truth for all runtime state across frontend and backend.

## Frontend (ot-core.js)

- Shared pub/sub over localStorage with cross-tab sync (BroadcastChannel + storage events).
- `OTCore.setShared(key, value)` / `getShared(key)` / `on(key, fn)`.
- Storage keys: see `STORAGE_KEYS` in `ot-core.js` (16 keys).
- Lazy-load metrics recorded to `storageKeys.webgpuMetrics`.

## Backend (tools/api_server.py)

- `/state/snapshot` aggregates all SQLite stores: archive, bot_evolution, swarm, feedback, smart_contracts.
- Each package persists to its own SQLite DB via `storage.py` modules.
- Request IDs propagated via `X-Request-ID` header on every response.

## Cross-Reference Map

| Frontend key | Backend store | Endpoint |
|---|---|---|
| opentakeoff_active_project | archive.db | /tracking/* |
| opentakeoff_uploaded_sheets | uploads | /upload |
| opentakeoff_last_floorplan | - | /floorplan/analyze |
| opentakeoff_committed_quantities | - | /bim/quantities |
| opentakeoff_webgpuMetrics | - | /metrics |
| opentakeoff_knowledgeSync | archive.db | /state/snapshot |
| opentakeoff_last_conversion | - | /spatial (client) |

## State Sync Flow

1. User action -> frontend calls OTAPI method.
2. Backend persists to package storage (SQLite).
3. Frontend calls `/state/snapshot` to refresh centralized view.
4. `OTCore.setShared` broadcasts updates to all tabs.
