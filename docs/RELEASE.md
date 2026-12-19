# Release and Rollback

## Versioning

- Current version is stored in `VERSION` at the repository root.
- Bump the version in `VERSION` for every release.
- Tag releases as `v<version>` (e.g. `v1.0.0`).

## Release Steps

1. Run the full test suite: `pytest tests/` and `cargo test` in each Rust crate.
2. Run smoke tests: `pytest tests/smoke`.
3. Build Rust cdylibs: `cargo build` in `packages/logic-blocks` and `packages/ability-composition`.
4. Build deployment artifacts per `deployment.yaml`.
5. Update `audit.md` with the release date and version.

## Rollback Steps

1. Revert to the previous tag: `git checkout v<previous>`.
2. Rebuild Rust cdylibs and Python packages.
3. Restore the database from the latest backup (`PersistentArchive.backup`).
4. Restart services via `process_manager.py`.
5. Verify health check endpoint returns 200.

## Smoke Tests

Smoke tests live in `tests/smoke/`. They verify:
- VERSION file exists and is valid.
- ACG algorithms load (>= 5 nodes, Security taxonomy present).
- Master worksheet store loads topics and worksheets.
- audit.md exists.
PY