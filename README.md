# OpenTakeoff Pro

Self-evolving, multi-agent system for construction takeoff, estimating, and clash detection.

OpenTakeoff Pro treats the codebase as a living organism. Growth happens through **config and composition** (genetic recombination), never by duplicating source code. The 8 packages are the only source modules; new capability = compose existing blocks/abilities.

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

## Packages (in order)

| # | Package | Type | Prompt | Path |
|---|---|---|---|---|
| 1 | logic-blocks | Rust | 1 | packages/logic-blocks |
| 2 | bot-evolution | Python | 2 | packages/bot-evolution |
| 3 | formula-memory | Rust | 3 | packages/formula-memory |
| 4 | swarm-coordination | Python | 4 | packages/swarm-coordination |
| 5 | hardware-optimizer | Rust | 5 | packages/hardware-optimizer |
| 6 | master-archive | Python | 6 | packages/master-archive |
| 7 | ability-composition | Rust | 7 | packages/ability-composition |
| 8 | feedback-loop | Python | 8 | packages/feedback-loop |

Each package has its own `README.md`, manifest (`Cargo.toml` or `pyproject.toml`), and tests.

## Repository Structure

```
OpenTakeoff Pro/
├── README.md
├── MANIFEST.md
├── manifest.json
├── policy.md
├── aireport.md
├── suggestionbox.md
├── prompt.txt
├── docs/
│   └── project_docs.html
├── .github/workflows/ci.yml
├── packages/
│   ├── logic-blocks/        (Rust)
│   ├── bot-evolution/       (Python) + configs/experts/
│   ├── formula-memory/      (Rust) + formulas/
│   ├── swarm-coordination/  (Python) + protocols/
│   ├── hardware-optimizer/  (Rust) + shaders/, benchmarks/
│   ├── master-archive/      (Python) + docs/
│   ├── ability-composition/ (Rust) + abilities/, configs/
│   └── feedback-loop/       (Python) + models/, configs/, benchmarks/
├── DNA Component Architecture/   (reserved)
└── Evolutionary Task Managers/   (reserved)
```

## Expert Team

Seven expert bots, each a `BaseBot` with a fixed ability stack, sharing formula memory:

- Architect Expert - designs block/ability stacks
- Performance Expert - hardware target, tiling, fusion
- Quality Expert - rates artifacts, tracks lineage
- Debug Expert - anomaly detection, root cause, rollback
- Coordination Expert - swarm decomposition and allocation
- Memory Expert - formula consolidation and sharing
- Evolution Expert - bot mutation, crossover, selection

Profiles live in `packages/bot-evolution/configs/experts/*.yaml`.

## Config-Level Mutation

New abilities are created as YAML composition files that compose existing atomic abilities. Unique new source files are allowed only when they add non-duplicated logic (for example bridges, persistence, or tests); duplication of existing source is forbidden. Example: `packages/ability-composition/configs/mutations/ifc_parse_cached_v1.yaml`.

Meta-ability wrappers (`configs/wrappers/`): cache, confidence, resilience (CPU fallback).

Promotion gate: an experiment is promoted only if `rating > 4.5` and `usage_count > 100`. Failed experiments are archived with cause and feed mutation seeds.

## Build and Test

Rust crates (run in each crate folder):

```
cargo build
cargo test
```

Python packages (run in each package folder):

```
python -m compileall -q src
python -m pytest -q
```

CI: `.github/workflows/ci.yml` runs Rust build/test and Python compile/test for all 8 packages.

## Analytical Logic

- Formula graph (formula-memory) with cycle detection.
- Schema compatibility check (logic-blocks) before chaining.
- Conflict detection on resource overlap (ability-composition).
- Consensus (swarm-coordination) for multi-bot decisions.

## Compute Saving

- hardware-optimizer selects target by data size (CPU small, GPU large, TPU ML).
- Adaptive tiling splits large datasets; kernel fusion reduces transfers.
- Memory pooling and GC of unused GPU buffers.
- Cache compiled kernels; reuse across bots via shared memory.
- Formula optimizer replaces O(n^2) with O(n log n) when available.

## Error and Failure Debugging

- Monitor records executions, health, feedback (feedback-loop).
- AnomalyDetector: z-score, root_cause, is_anomaly.
- Root cause traced to bot, ability, or block.
- Alert on critical anomalies; rollback optimization if regression.
- Master archive keeps immutable audit trail and version rollback.

## Novel Experimentation

Experiments run in a sandbox before production.

- Hypothesis: a proposed block/ability/composition change.
- Design: A/B test via feedback-loop automation; swarm simulation.
- Variables: genome params, ability stacks, hardware target, tile size, formula choice.
- Metrics: benchmark score, compute cost, error rate, rating delta.
- Novelty rule: an experiment is novel only if its composition hash is not in master-archive lineage; novel results with rating gain > threshold are promoted to shared memory.
- Failure handling: failed experiments archived with cause; traits feed mutation seeds.
- Exploration vs exploitation: feedback-loop balances new strategies vs proven ones.

## History, Results, and Rating

- Artifact model (master-archive): id, type, creator, performance, usage_count, rating, version, tags, lineage, history.
- RatingEngine: weighted performance/usage/feedback/maintainability, decay on unused.
- Leaderboards: top bots, formulas, blocks, swarm patterns, users.
- Lineage tracking: derived-from graph; impact analysis on update.
- Analytics: growth trends, heat maps, contribution stats.

## Spatial and Rendering Algorithms

Four ACG algorithms were added for LiDAR, point clouds, and WebGPU rendering. They live in `packages/formula-memory/formulas/acg/`:

- ALGO-LIDAR-001 - Cloth Simulation Filter ground segmentation (LiDAR).
- ALGO-PC-002 - TEASER++ certifiable registration (scan-to-BIM).
- ALGO-RENDER-003 - WebGPU RBF Gaussian splatting.
- ALGO-RENDER-004 - Hierarchical Z-Buffer occlusion culling.

Each ACG file includes math graph, mutation instructions, and tensor bindings. They are exposed to the mutation system.

## GUI Architecture (Golden Thread)

Cross-referenced multi-page system. Every entity has a UUID. A persistent Contextual Rail shows the Golden Thread (2D location, 3D geometry, IFC data, AI confidence, linked RFIs). The 2D canvas and 3D viewer share one transform matrix.

Navigation (left rail): Command Center, Spatial Canvas, Point Cloud Forge, BIM Reconciliation, Knowledge Core, Template Factory, Swarm and Compute, Websim API Manager.

GUI is documented only; no frontend assets exist yet. See `docs/project_docs.html` section 9.

## Cross-Cutting Gaps and Shortfalls

- Many modules are stubs or placeholders (see docs/project_docs.html).
- Persistence: master-archive now has optional SQLite store (env ARCHIVE_DB_PATH); other Python packages still in-memory.
- GPU/TPU/FPGA targets are minimal; shaders are stubs.
- NLP is keyword-only, not semantic.
- Consensus and networking are simplified.
- Dashboard impact metrics are hardcoded to zero.
- Expert profiles' ability stacks reference ability names not yet wired to the Rust ability catalog.
- No integration tests across packages.

## References

- `docs/project_docs.html` - full package/system/file/ability documentation with gaps.
- `docs/spatial_rendering_gui.md` - LiDAR, point cloud, 3D, WebGPU rendering algorithms and GUI architecture.
- `aireport.md` - AI Model Team of Experts plan.
- `suggestionbox.md` - mutation system, platform ideas, gap fixes.
- `policy.md` - project rules and exceptions.
- `prompt.txt` - the 8 original prompts.