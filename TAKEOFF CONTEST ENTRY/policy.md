# Policy — OpenTakeoff Pro

## Rules

1. Reuse the 8 packages; new source files are allowed when they are unique (not duplicating existing logic). Duplication of existing source is forbidden; prefer composition and config.
2. Keep modules small; prefer composition over new code.
3. Python imports use try/except fallback for package and standalone use.
4. Rust crates must build with `cargo build` in their folder.
5. Python packages must pass `python -m compileall`.
6. Every artifact is tracked in master-archive with rating and lineage.
7. Promote an experiment only if rating > 4.5 and usage_count > 100.
8. Failed experiments are archived with cause and feed mutation seeds.

## Exceptions

1. YAML expert profiles under `bot-evolution/configs/experts/` are allowed.
2. Markdown reports/docs (policy.md, suggestionbox.md, aireport.md) are allowed.
3. WGSL shaders and benchmark assets are allowed.
4. `.gitkeep` for empty directories.