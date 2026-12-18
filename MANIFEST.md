# OpenTakeoff Pro - Manifest

Self-evolving, multi-agent system shell. See `manifest.json` for the package index and biological mapping.

## Biological Mapping

| Bio level | Package | Role |
|---|---|---|
| DNA block | logic-blocks | Atomic compute units, versioned, composable |
| Cell | ability-composition | Stacked abilities with resource allocation |
| Tissue | bot-evolution | Specialized bots (takeoff, estimate, clash, RFI, scheduler) |
| Organ | swarm-coordination | Decentralized multi-bot swarm |
| Memory | formula-memory | Reusable formulas and strategies |
| Nervous system | feedback-loop | Monitoring, anomaly detection, optimization |
| Archive | master-archive | Artifact tracking, rating, leaderboard |
| Muscle | hardware-optimizer | CPU/GPU/TPU target selection and tiling |

## Packages

Packages live under `packages/`. Each has its own manifest (`Cargo.toml` or `pyproject.toml`).

| Package | Type | Prompt | Key configs |
|---|---|---|---|
| logic-blocks | Rust | 1 | src/ |
| bot-evolution | Python | 2 | configs/experts/ |
| formula-memory | Rust | 3 | formulas/ |
| swarm-coordination | Python | 4 | protocols/ |
| hardware-optimizer | Rust | 5 | shaders/, benchmarks/ |
| master-archive | Python | 6 | docs/ |
| ability-composition | Rust | 7 | configs/mutations/, configs/wrappers/ |
| feedback-loop | Python | 8 | models/, configs/ |

## Build

Rust crates (run in each folder): `cargo build` then `cargo test`.

Python packages (run in each folder): `python -m compileall -q src` then `python -m pytest -q`.

## Spatial and Rendering Algorithms

Four ACG algorithms added under `packages/formula-memory/formulas/acg/`: ALGO-LIDAR-001, ALGO-PC-002, ALGO-RENDER-003, ALGO-RENDER-004. See `docs/project_docs.html` section 8.

## GUI Architecture

Golden Thread cross-referenced multi-page system. Seven pages: Command Center, Spatial Canvas, Point Cloud Forge, BIM Reconciliation, Knowledge Core, Template Factory, Swarm and Compute. See `docs/project_docs.html` section 9.

## Rules

- Reuse the 8 packages; no new `.rs`/`.py` source files except config and docs.
- Growth = config/composition (genetic recombination), not duplicate code.
- Promote an experiment only if rating > 4.5 and usage_count > 100.