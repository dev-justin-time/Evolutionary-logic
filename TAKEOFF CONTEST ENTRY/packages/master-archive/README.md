# master-archive

Python package. Archive layer: artifact tracking, rating, leaderboard, indexing.

Bio role: Archive. See root README.md and MANIFEST.md.

Structure: `src/` (models, tracking, rating, leaderboard, indexing, lineage, analytics, governance, api, integrations). Plus `docs/`, `migrations/`, `tests/`.

Build: `python -m compileall -q src` then `python -m pytest -q` in this folder.