# MISSING.MD

Files present before the rebuild but not in `OPENTAKEOFF/` after the rebuild.

## Merged into OpenTakeoff.MD

These root Markdown files were merged into `OpenTakeoff.MD` (one section per file) and then removed:

- `ADD.md` — Desktop Logic Inventory and Integration Plan
- `HOSTING.md` — Hosting Options
- `MANIFEST.md` — Manifest
- `policy.md` — Policy
- `SECURITY.md` — Security

## Build artifacts (not copied, regenerated on build)

- `*.o` object files
- `*.lock` files
- `dep-graph.part.bin`

These are produced by cargo/npm and are not source files.

## Notes

All other source, config, test, and asset files from the pre-rebuild project are present in `OPENTAKEOFF/`. Old copies are archived under `archive/old-root/`.