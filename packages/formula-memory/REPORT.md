# Formula-Memory (NAKC) State & Gap Report

## State

- Core graph: `FormulaGraph` with cycle-safe edges, topological order, path finding, taxonomy/vector-space filters.
- Atomic formulas: shoelace, abs, perimeter, wall_area plus high-value algorithms (zscore_anomaly, cosine_similarity, shannon_entropy, hmac_sha256, exponential_moving_avg, jaccard_similarity, topological_void_count, reaction_diffusion_step).
- Composite composition: `FormulaComposer` with compatibility checks and composite registration.
- Consolidation: prune, merge duplicates, decay.
- Optimizer: bottleneck detection, refactor suggestion, usage recording.
- Provenance: creation records with versioning.
- NLP interface: keyword routing to atomic formulas including security/pattern topics.
- Storage: SQLite persistence with metadata (NAKC fields) round-trip; distributed stub.
- NAKC: `FormulaMeta`, `AcgDocument`, `MutationInstruction`, `AcgGraph`, parse/load helpers, directory loader.
- Seed ACG documents: ALGO-TOPO-001, ALGO-BIO-004, ALGO-SEC-001, ALGO-PAT-001, ALGO-AUTH-001.
- GUI templates: RFI, Submittal Log, Change Order JSON schemas.
- Human docs: ALGO-TOPO-001, ALGO-BIO-004.

## Gaps

- No ingestion pipeline (paper_ingestor) in Rust; would require Python or external service; not wired.
- Distributed store is a stub (no multi-node sync).
- Consolidation prune now removes nodes (graph `remove_node`/`prune_unused` added).
- Optimizer refactor suggestions are static strings; no automatic substitution.
- NLP interface is keyword-only; no semantic parsing.
- No mutation engine runtime that writes new composition configs; only data-level ACG files.
- No frontend (visual editor/dashboard) in this repo.
- GPU/TPU execution lives in hardware-optimizer, not formula-memory.
- Tests added for remove/prune, search/route (NAKC helpers). Broader high-value atomic tests still limited.

## Pattern Recognition Ability

- Security: z-score anomaly detection on metric streams; Shannon entropy for traffic/information anomalies; HMAC-SHA256 for message authentication; exponential moving average for adaptive baselines.
- Pattern recognition: cosine similarity for feature vectors; Jaccard similarity for sets; topological void count for spatial clash patterns; reaction-diffusion for generative pattern growth.
- Other useful topics: construction quantity takeoff (shoelace, wall_area), structural growth (morphogenetic grammar), topology (persistent homology), and document authentication (HMAC).

## Cross-Reference Map

- ACG files: `formulas/acg/*.acg.json` mirror seed library and high-value algorithms.
- Human docs: `formulas/*.md`.
- Templates: `formulas/templates/*.json`.
- Rust schema: `src/graph.rs` (`FormulaMeta`, `AcgDocument`).
- Atomic catalog: `src/atomic.rs` (`builtin_atomics`, `high_value_atomics`).
- NLP routing: `src/nlp_interface.rs`.
- Persistence: `src/storage/sqlite.rs` (`metadata` column).
- Composition: `src/composite.rs`.
- Optimization/consolidation: `src/optimizer.rs`, `src/consolidation.rs`.
- Available system abilities: `ability-composition` `system_abilities()` catalog (19 abilities).
- Cross-references: ACG `related_abilities`/`related_blocks`/`related_artifacts`; Artifact `cross_references`; AbilityMeta `related_formulas`/`related_blocks`/`related_artifacts`.
- Graph keyword search: `FormulaGraph::search`, `NlpInterface::route`.