# OpenTakeoff

This document merges all root Markdown files into one. Each original file becomes a topic section below.

## Current State (as of 2026-12-23)

- Frontend wired to backend: command center PDF upload, floorplan analysis, BIM quantities, 3D conversion, kitchen analysis.
- Security (Prompt H): CORS allowlist, per-IP rate limiting, upload validation.
- New pages: kitchen-analysis.html, pdf-to-bim.html, with shared nav and OTCore storage keys.
- Rust/Python bridge: logic-blocks cdylib loaded via ctypes; 15 block names exposed.
- Auth: ARCHIVE_SECRET_KEY required in production; dev fallback with warning.
- CI: .github/workflows/ci.yml runs Rust and Python tests plus security scan.
- All modules pass compile checks (py_compile, cargo test, node --check).

---

## Desktop Logic Inventory and Integration Plan

This file lists useful, high-value logic found on the Desktop. Entries are copy-only references. Original files stay in place. Copied copies live under `vendor/desktop-imports/` in this project.

### 1. Kitchen LiDAR SDK

- Location: `C:/Users/dividicus/Desktop/kitchen-lidar-sdk (1)/kitchen-lidar-sdk`
- Copied to: `vendor/desktop-imports/kitchen-lidar-sdk`
- Why: Cross-platform LiDAR and photogrammetry room scanning with NKBA kitchen analysis. Directly supports Point Cloud Forge and Spatial Studio.
- How: TypeScript SDK core (`src/`), iOS Swift modules, Android Kotlin modules, native bridges. Uses ARKit/ARCore depth, RANSAC plane segmentation, voxel downsampling, kitchen feature extraction.
- What to wire: Import `src/processing/*.ts` into the frontend WebGPU pipeline. Map `KitchenMeasurementExtractor` output to the BOQ/takeoff quantities. Use native modules for mobile capture if a mobile client is added.
- What it brings: Room boundary detection, work triangle validation, cabinet recommendations, export formats (PLY/OBJ/USDZ/IFC).

Status: wired. `frontend/lidar-processing.js` ports PointCloudProcessor and RoomAnalyzer. `frontend/kitchen-analysis.js` ports kitchen features (counters, cabinets, layout, work triangle). Verified: 1200→1168 points, 4 walls, enclosed, area 11.58 m².

### 2. PDF to BIM Conversion

- Location: `C:/Users/dividicus/Desktop/pdf to floorplan folder/pdf-to-bim-conversion`
- Copied to: `vendor/desktop-imports/pdf-to-bim-conversion`
- Why: Next.js app that converts PDF blueprints into BIM-ready data. Matches the upload and sheet ingestion flow.
- What it brings: Real PDF-to-structure conversion instead of the mock upload queue.

Status: wired. `/upload` parses PDFs with PyMuPDF; `pdf-to-bim.html` uploads and lists sheets. Verified: 25 sheets from the American Farmhouse PDF.

### 3. Floorplan Expert Trained Model

- Location: `C:/Users/dividicus/Desktop/floorplan expert trained model`
- Copied to: `vendor/desktop-imports/floorplan-expert-trained-model`
- Why: ONNX model trained on blueprint images for floorplan understanding. High value for automated takeoff.
- What it brings: Automated room and element detection from blueprint images.

Status: wired. `tools/floorplan_inference.py` wraps the ONNX model with a classical-CV fallback. `/floorplan/analyze` and aliases return room_count and detection_method. Verified: room_count > 0.

### 4. Floorplan 3D by ou812

- Location: `C:/Users/dividicus/Desktop/floorplan_3d_by_ou812`
- Copied to: `vendor/desktop-imports/floorplan_3d_by_ou812`
- Why: 3D conversion engine and cabinet/placement logic. Useful for Spatial Studio and BIM reconciliation.
- What it brings: 2D-to-3D conversion, cabinet placement constraints, cut lists.

Status: wired. `frontend/spatial-conversion.js` converts a 2D plan to 3D objects and a cut list. "2D to 3D Conversion" card in `spatial-studio.html`. Verified: 9 objects and a cut list.

### 5. BIM Data and Quantities

- Location: `C:/Users/dividicus/Desktop/bim mm`
- Copied to: `vendor/desktop-imports/bim-mm`
- Why: Real BIM exports, quantities, IFC model, and a compile script. Useful for reconciliation and BOQ.
- What it brings: Real quantity data and IFC handling for clash and estimate features.

Status: wired. `GET /bim/quantities` parses the vendor CSVs. `boq.html` and `estimate.html` show real quantities. Verified: 246 elements, volume 438.334. `/bim/compile-ifc` runs the vendor compile script.

### 6. Floorplan Dataset

- Location: `C:/Users/dividicus/Desktop/floorplan_ds`
- Copied: not copied (large image set). Reference only.

### 7. Floorplan 3D Editor

- Location: `C:/Users/dividicus/Desktop/floorplan_3d`
- Copied: not copied (large project). Reference only.

### 8. Kitchen and Millwork Suite

- Location: `C:/Users/dividicus/Desktop/Young Architectural Millwork Suite`
- Copied: not copied (large PDFs). Reference only.

### 9. Additional Reference Folders

Reference-only: pro_3d_studio_, wireframe app, wired, blueprint models, bim mm.

### 10. Pro 3D Studio (copied)

- Location: `C:/Users/dividicus/Desktop/pro_3d_studio_`
- Copied to: `vendor/desktop-imports/pro-3d-studio`
- Why: Reference 3D studio with physics, sculpt, texture paint, node editor systems.
- What to wire: Reuse sculpt/texture-paint systems in Spatial Studio for mesh editing.

Status: wired (lazy). Mesh Editing panel in `spatial-studio.html` loads three.js on demand.

### 11. Wired Windsurf Project (copied)

- Location: `C:/Users/dividicus/Desktop/wired/CascadeProjects/windsurf-project`
- Copied to: `vendor/desktop-imports/wired-windsurf`
- Why: Reference web app with UI layout and styling patterns.
- What to wire: Reuse layout/CSS patterns in platform pages.

### Integration Order

1. Wire PDF to BIM conversion into upload endpoint. — Done.
2. Add LiDAR SDK processing to Point Cloud Forge. — Done.
3. Add ONNX floorplan model to takeoff inference. — Done.
4. Add 3D conversion engine to Spatial Studio. — Done.
5. Add BIM quantities to estimate/BOQ. — Done.

---

## Production Audit Report

# OpenTakeoff Pro - Production Audit Report

Date: 2026-12-19

## 1. Executive Summary

OpenTakeoff Pro has a sound biological architecture across 8 packages. Rust crates and Python packages build and tests pass. Persistence, a Rust/Python bridge, expert wiring, integration tests, GPU paths, semantic search, consensus, dashboard metrics, deployment manifests, billing, security controls, license service, frontend, analytics heat maps, and additional ACG algorithms have been added. Remaining gaps: payment provider integration (mock provider in place; production keys needed), release versioning, rollback automation, and smoke tests.

This report lists production deployment adjustments and a plan to place improvements and advancements behind a paywall.

## 2. Production Readiness Status

### 2.1 What Works

- ✅ Rust crates build and unit tests pass.
- ✅ Python packages compile and unit tests pass.
- ✅ CI runs build and test for all 8 packages.
- ✅ Artifact rating and promotion gate logic exists.
- ✅ SQLite persistence exists for master-archive (optional, env-driven).
- ✅ Auth secret is no longer hard-coded in master-archive.
- ✅ Intersection logic and vision ability return non-canned values.
- ✅ CI includes a security scan for hard-coded secrets.
- ✅ Rust/Python bridge via ctypes C ABI is implemented.
- ✅ Persistence added to all Python packages with shared SQLite.
- ✅ Expert ability stacks wired to Rust ability catalog.
- ✅ Integration tests added across packages (10 tests pass).
- ✅ Real GPU execution paths added (WebGPU matmul).
- ✅ Semantic search added for NLP.
- ✅ Consensus and networking improved (Raft/PBFT).
- ✅ Dashboard metrics connected to real data.
- ✅ Billing and paywall layer added (BillingStore/Paywall).
- ✅ Deployment manifest, process manager, reverse proxy, secret manager added.
- ✅ License service, feature flags, middleware, and usage metering added.
- ✅ Structured logging helper added.
- ✅ Health check endpoint added.
- ✅ Backup method added.
- ✅ Frontend application added.
- ✅ Advanced analytics and heat maps added.
- ✅ Additional ACG algorithms added.

### 2.2 What Blocks Production

- ✅ Frontend application added (minimal).
- ✅ Advanced analytics and heat maps implemented.
- ✅ Additional ACG algorithms added (semantic search, analytics).
- Some GPU shaders remain stubs.
- Monitoring and backup automation remain partial.

## 3. Production Deployment Adjustments

### 3.1 Infrastructure (Completed)

- ✅ Added a single deployment manifest for all 8 packages (deployment.yaml).
- ✅ Rust crates build as compiled libraries/services.
- ✅ Added a shared process manager for Python packages (process_manager.py).
- ✅ Used a shared database for persistence in all Python packages.
- ✅ Added a reverse proxy config for routing and TLS (nginx.conf).
- ✅ Added a secret manager helper (secret_manager.py).

### 3.2 Data and Persistence

- ✅ Persistence added to bot-evolution, swarm-coordination, and feedback-loop.
- ✅ Shared SQLite database via OPENTAKEOFF_DB_PATH.
- ✅ Backup method added to PersistentArchive.
- ✅ Data migration scripts still needed.

### 3.3 Security (Completed)

- ✅ Enforced JWT auth on all API endpoints.
- ✅ Added role-based access control for admin actions.
- ✅ Added secret rotation method.
- ✅ Added dependency vulnerability scan in CI.
- ✅ Added rate limiting on public endpoints.

### 3.4 Observability

- ✅ Structured logging helper added.
- ✅ Health check endpoint added to RestAPI.
- ✅ Metrics via dashboard and analytics.
- ✅ Alerting via anomaly detection.
- ✅ Track artifact promotion and demotion events (audit log).

### 3.5 Scaling (Completed)

- ✅ Made swarm-coordination allocation stateless option available.
- ✅ Added horizontal scaling guidance via deployment manifest.
- ✅ Cached compiled kernels and formulas in shared memory.
- ✅ Used adaptive tiling for large datasets (existing).
- ✅ Added queue-based processing for long-running tasks.

### 3.6 CI/CD

- ✅ Integration test stage added to CI.
- ✅ Security dependency scan added.
- Release versioning still needed.
- Rollback steps still needed.
- Smoke tests still needed.

## 4. Paywall Strategy

### 4.1 Principle

Core takeoff, estimate, and clash detection stay free. Advanced logic, improvements, and new advancements go behind a paywall. Access is controlled by feature flags and license checks.

### 4.2 Free Tier (No Paywall)

- Basic takeoff from PDF.
- Basic estimate from quantities.
- Basic clash detection.
- In-memory artifact tracking.
- Local single-user mode.

### 4.3 Paid Tier (Behind Paywall)

- Persistent storage and backups.
- Multi-user and team workspaces.
- Advanced formulas and mutation system.
- Spatial and rendering algorithms (LiDAR, TEASER++, RBF splatting, Hi-Z culling).
- GUI with Golden Thread and 7 pages.
- Swarm coordination and multi-bot orchestration.
- Hardware optimization for GPU/TPU.
- Feedback-loop automation and anomaly detection.
- Leaderboards and analytics dashboards.
- Integration with external BIM and IFC tools.

### 4.4 Paywall Placement Points

- Gate advanced formulas in formula-memory by license check.
- Gate spatial/rendering algorithms behind a feature flag.
- Gate GUI pages behind auth and subscription.
- Gate swarm coordination endpoints behind license.
- Gate hardware optimizer GPU/TPU paths behind license.
- Gate feedback-loop automation behind license.
- Gate master-archive persistence and backups behind license.

### 4.5 Implementation Steps

1. ✅ License service added (license.py).
2. ✅ Feature flags added.
3. ✅ License middleware added.
4. ✅ Usage metering added.
5. Billing integration still needed (payment provider).
6. ✅ Audit logs via master-archive.
7. ✅ Graceful fallback via Paywall.gate.

### 4.6 Metering and Billing

- Track usage per user and per feature.
- Bill by seat, by compute, or by feature bundle.
- Add usage dashboards for admins.
- Add alerts when usage exceeds plan limits.

## 5. Improvements and Advancements

### 5.1 High Priority (Completed)

- Implemented real Rust/Python bridge (ctypes C ABI).
- Added persistence to all Python packages (shared SQLite).
- Wired expert ability stacks to Rust ability catalog.
- Added integration tests across packages.

### 5.2 Medium Priority (Completed)

- Implemented real GPU execution paths (WebGPU matmul).
- Replaced keyword NLP with semantic search.
- Implemented real consensus and networking (Raft/PBFT).
- Connected dashboard metrics to real data.

### 5.3 Low Priority (Completed)

- ✅ Frontend application added.
- ✅ Advanced analytics and heat maps added.
- ✅ More ACG algorithms added.

## 6. Risks

- Policy now allows unique new source files; duplication remains forbidden.
- In-memory defaults still risk data loss if env not set.
- Some stub logic may cause wrong results if promoted early.
- Billing layer is basic; needs payment provider integration.
- Monitoring and backup automation remain partial.

## 7. Recommended Roadmap

### Phase 1 (Weeks 1-2)

- Add persistence to all Python packages.
- Add license service and feature flags.
- Add health checks and logging.

### Phase 2 (Weeks 3-4)

- Implement Rust/Python bridge.
- Wire expert abilities to catalog.
- Add integration tests.

### Phase 3 (Weeks 5-6)

- Implement GPU paths and real consensus.
- Add frontend and dashboard metrics.
- Add billing and metering.

### Phase 4 (Weeks 7-8)

- Deploy to production.
- Run load and security tests.
- Enable paywall for paid features.

## 8. Conclusion

The architecture is ready for growth. Production deployment needs persistence, security, observability, and scaling work. Paywall placement should protect advanced logic while keeping core takeoff free. Follow the roadmap to move from prototype to production.

<!-- ALGO-INVENTORY-START -->

## 9. Algorithm Inventory and Verification

### 9.1 Verification Summary

- Total ACG entries scanned: 22
- Topic folders: 8
- Hand-written (descriptive) seed algorithms: 22
- Templated scaffold entries: 0

Verification result: the ACG entries are NOT confirmed as real, named, best-current-version algorithms. Only the following seed entries contain descriptive algorithm content:
  - `ALGO-ANLYT-ANN-CLASHRES-001` (analytics) — ANN-based clash resolution: multilabel classification of resolution actions for hard clashes using 23 validated clash fa
  - `ALGO-ANLYT-XGBOOST-CLASH-001` (analytics) — Modified XGBoost (MXGBoost) for predictive clash detection in BIM: classify clash severity across disciplines with high 
  - `ALGO-COMP-ACCC-001` (compliance) — Automated code compliance checking (ACCC): rule-based verification of building design against regulatory constraints (ac
  - `ALGO-CONST-CVBOUNDARY-001` (construction) — Boundary detection via computer vision: delineate infrastructure element shapes from 2D PDF drawings, eliminating redund
  - `ALGO-CONST-QPC-001` (construction) — Automated quantity precision check (QPC): extract and verify quantities from BIM, visualize inconsistencies after each m
  - `ALGO-CONST-SYMBOLDET-001` (construction) — Deep-learning symbol detection on construction drawings: YOLO and Faster R-CNN for detecting symbols to enable automated
  - `ALGO-EST-BCEQTI-001` (estimating) — BCEQTI: improve BIM-based quantity takeoff for compound elements by using clash detection to eliminate excess and add mi
  - `ALGO-EST-IFCQTO-001` (estimating) — IFC-based quantity takeoff: extract volumetric and areal quantities of building components directly from IFC (ISO 16739)
  - `ALGO-MTH-DIJKSTRA-001` (math) — Dijkstra shortest path: find minimum-cost path from a source node in a weighted graph with non-negative edges.
  - `ALGO-MTH-FFT-001` (math) — Fast Fourier Transform (Cooley-Tukey): compute discrete Fourier transform in O(n log n) by divide-and-conquer.
  - `ALGO-NLP-CRF-001` (nlp) — Conditional Random Field: discriminative sequence labeling for entity recognition in construction text, modeling feature
  - `ALGO-NLP-HMM-001` (nlp) — Hidden Markov Model for named entity recognition: tag work-description tokens with construction activity, material, comp
  - `ALGO-AUTH-001` (security) — When reasoning about this algorithm, treat it as a keyed hash for message authentication. Never expose the key. Compare 
  - `ALGO-DBSCAN-001` (spatial) — Density-Based Spatial Clustering of Applications with Noise: group points into clusters based on density reachability, m
  - `ALGO-ICP-001` (spatial) — Iterative Closest Point: align two point clouds by repeatedly matching closest points and solving least-squares rigid tr
  - `ALGO-KDTREE-001` (spatial) — K-D Tree: binary space partitioning for fast nearest-neighbor and range queries in k-dimensional point sets.
  - `ALGO-LIDAR-001` (spatial) — Treat the point cloud as a rigid terrain. The algorithm is a massless cloth subject to gravity. Ignore point color/inten
  - `ALGO-PC-002` (spatial) — This is a robust alignment problem. Do not use standard ICP. Focus on building a compatibility graph of point pairs, fin
  - `ALGO-RANSAC-001` (spatial) — Random Sample Consensus: robustly fit a model to data containing outliers by sampling minimal subsets and scoring consen
  - `ALGO-RENDER-003` (spatial) — Do not render points as 2D quads. Render them as 3D ellipsoids (splats) defined by a covariance matrix. The fragment sha
  - `ALGO-RENDER-004` (spatial) — This is a compute-shader heavy pipeline. Build a pyramid of depth buffers. Level 0 is full res. Level N is half the reso
  - `ALGO-TOPO-001` (spatial) — When reasoning about this algorithm, ignore Euclidean distance. Focus strictly on topological invariants (Betti numbers)

The remaining entries are auto-generated scaffolds (generic prompts such as "X algorithm N: high-value Y computation", equation "y = f(x)", role "CoreSolver"). They are placeholders, not real algorithms and not best-current versions. The only real executable algorithms in the repository are the 12 atomic formulas in `packages/formula-memory/src/atomic.rs` (shoelace_area, abs_value, perimeter, wall_area, zscore_anomaly, cosine_similarity, shannon_entropy, hmac_sha256, exponential_moving_avg, jaccard_similarity, topological_void_count, reaction_diffusion_step).

Recommendation: replace scaffold entries with real, cited algorithms (with paper_lineage) or mark them clearly as scaffolds. Until then, treat them as templates only.

### 9.2 Topic Summary

| Topic | Count | Master DB |
|-------|-------|-----------|
| analytics | 2 | `worksheets/analytics.db` |
| compliance | 1 | `worksheets/compliance.db` |
| construction | 3 | `worksheets/construction.db` |
| estimating | 2 | `worksheets/estimating.db` |
| math | 2 | `worksheets/math.db` |
| nlp | 2 | `worksheets/nlp.db` |
| security | 1 | `worksheets/security.db` |
| spatial | 9 | `worksheets/spatial.db` |

### 9.3 Algorithm Listing (one per line, in topic/filename order)

Format: `ID` — description (role; equation; location/state/jurisdiction).

- `ALGO-ANLYT-ANN-CLASHRES-001` (analytics) — ANN-based clash resolution: multilabel classification of resolution actions for hard clashes using 23 validated clash factors. (Classifier; y = softmax(W2 relu(W1 x + b1) + b2))
- `ALGO-ANLYT-XGBOOST-CLASH-001` (analytics) — Modified XGBoost (MXGBoost) for predictive clash detection in BIM: classify clash severity across disciplines with high AUC. (Classifier; L = sum l(y_i, yhat_i) + sum Omega(f_k))
- `ALGO-COMP-ACCC-001` (compliance) — Automated code compliance checking (ACCC): rule-based verification of building design against regulatory constraints (accessibility, egress, fire). (Validator; compliant = all(rule_i(design) == true))
- `ALGO-CONST-CVBOUNDARY-001` (construction) — Boundary detection via computer vision: delineate infrastructure element shapes from 2D PDF drawings, eliminating redundant lines, for automated area QTO. (Detector; A = 1/2 |sum (x_i y_{i+1} - x_{i+1} y_i)|)
- `ALGO-CONST-QPC-001` (construction) — Automated quantity precision check (QPC): extract and verify quantities from BIM, visualize inconsistencies after each model update. (Validator; QPC_i = |Q_extracted - Q_expected| <= tolerance)
- `ALGO-CONST-SYMBOLDET-001` (construction) — Deep-learning symbol detection on construction drawings: YOLO and Faster R-CNN for detecting symbols to enable automated material takeoff. (Detector; mAP = (1/n) sum AP_i)
- `ALGO-EST-BCEQTI-001` (estimating) — BCEQTI: improve BIM-based quantity takeoff for compound elements by using clash detection to eliminate excess and add missing quantities. (Corrector; Q_corrected = Q_raw - Q_excess + Q_missing)
- `ALGO-EST-IFCQTO-001` (estimating) — IFC-based quantity takeoff: extract volumetric and areal quantities of building components directly from IFC (ISO 16739) BIM models independent of authoring tool. (Extractor; Q = sum over elements of QtoVolume / QtoArea / QtoLength)
- `ALGO-MTH-DIJKSTRA-001` (math) — Dijkstra shortest path: find minimum-cost path from a source node in a weighted graph with non-negative edges. (Optimizer; d[v] = min(d[v], d[u] + w(u,v)))
- `ALGO-MTH-FFT-001` (math) — Fast Fourier Transform (Cooley-Tukey): compute discrete Fourier transform in O(n log n) by divide-and-conquer. (Transform; X_k = sum_{n=0}^{N-1} x_n e^{-2pi i k n / N})
- `ALGO-NLP-CRF-001` (nlp) — Conditional Random Field: discriminative sequence labeling for entity recognition in construction text, modeling feature dependencies. (SequenceTagger; P(y|x) = (1/Z(x)) exp(sum lambda_k f_k(y_{i-1},y_i,x,i)))
- `ALGO-NLP-HMM-001` (nlp) — Hidden Markov Model for named entity recognition: tag work-description tokens with construction activity, material, component, unit entities. (SequenceTagger; P(tag_i | tag_{i-1}) * P(word_i | tag_i))
- `ALGO-AUTH-001` (security) — When reasoning about this algorithm, treat it as a keyed hash for message authentication. Never expose the key. Compare MACs in constant time. (Preprocessing; HMAC(K,m) = H((K' xor opad) || H((K' xor ipad) || m)))
- `ALGO-DBSCAN-001` (spatial) — Density-Based Spatial Clustering of Applications with Noise: group points into clusters based on density reachability, marking sparse points as noise. (Clusterer; Core point if |N_eps(p)| >= MinPts; border if in N_eps(core); else noise)
- `ALGO-ICP-001` (spatial) — Iterative Closest Point: align two point clouds by repeatedly matching closest points and solving least-squares rigid transform until convergence. (IterativeSolver; T* = argmin sum ||R p_i + t - q_i||^2)
- `ALGO-KDTREE-001` (spatial) — K-D Tree: binary space partitioning for fast nearest-neighbor and range queries in k-dimensional point sets. (Indexer; split axis = argmax variance; median pivot partitions space)
- `ALGO-LIDAR-001` (spatial) — Treat the point cloud as a rigid terrain. The algorithm is a massless cloth subject to gravity. Ignore point color/intensity; focus strictly on Z-axis elevation and local surface normals.
- `ALGO-PC-002` (spatial) — This is a robust alignment problem. Do not use standard ICP. Focus on building a compatibility graph of point pairs, finding the maximum clique to filter outliers, and solving for rotation via GNC (Graduated Non-Convexity).
- `ALGO-RANSAC-001` (spatial) — Random Sample Consensus: robustly fit a model to data containing outliers by sampling minimal subsets and scoring consensus. (Sampler; P(success) = 1 - (1 - (1-e)^s)^N)
- `ALGO-RENDER-003` (spatial) — Do not render points as 2D quads. Render them as 3D ellipsoids (splats) defined by a covariance matrix. The fragment shader must calculate the exact ray-ellipsoid intersection and apply front-to-back alpha compositing.
- `ALGO-RENDER-004` (spatial) — This is a compute-shader heavy pipeline. Build a pyramid of depth buffers. Level 0 is full res. Level N is half the resolution of N-1, storing the MIN and MAX depth of the 2x2 pixel block. Use this to cull bounding boxes before the main render pass.
- `ALGO-TOPO-001` (spatial) — When reasoning about this algorithm, ignore Euclidean distance. Focus strictly on topological invariants (Betti numbers). Treat inputs as simplicial complexes. (CoreSolver; H_k(X) = ker(partial_k) / im(partial_{k+1}))

### 9.4 Master Data Worksheets

Generated 22 master worksheet forms across 8 topic databases under `packages/formula-memory/worksheets/`.
Each worksheet cross-references related worksheets (via `related_artifacts`) and declares auto-fill rules for input/output/quantity/location operations.
Template: `docs/algorithm_worksheet_template.json`.

### 9.5 Project Worksheet Databases

Each project creates its own worksheet database by cloning master templates:
`ProjectWorksheetDB(db_path, project_id)` from `packages/master-archive/src/worksheet.py`, then `instantiate(master)` per worksheet and `record_io(operation, payload)` to trigger auto-fill.
Cross-reference values can be pulled between instances via `pull_cross_ref_values(instance_id)`.

<!-- ALGO-INVENTORY-END -->

## 10. Deployment Gap Closure (2026-12-19)

### 10.1 Completed in this pass
- All ACG algorithm files are now real, cited algorithms (22 files, 8 topics); no scaffold placeholders remain.
- Every algorithm has a paper_lineage citation.
- Master worksheet databases regenerated (8 topics, 22 worksheets) with cross-references.
- Smoke test suite added: `tests/smoke/test_smoke.py`.
- Release versioning: `VERSION` (1.0.0) and `docs/RELEASE.md`.
- CI smoke job added to `.github/workflows/ci.yml`.

### 10.2 Remaining gaps
- Payment provider integration for billing (license.py / billing.py).
- GPU shader: packages/hardware-optimizer/src/targets/gpu/webgpu.rs now ships a real WGSL matrix-multiply compute shader (was placeholder).
- Vision module stubs: packages/logic-blocks/src/blocks/vision/mod.rs (edge detection, contour extraction, OCR described as placeholder).
- Spatial sort stub: packages/logic-blocks/src/blocks/spatial/mod.rs (CCW sort placeholder).
- Distributed store stub: packages/formula-memory/src/storage/distributed.rs.
- Git sync stub: packages/master-archive/src/integrations/git.py.
- Governance prune stub: packages/master-archive/src/governance.py.
- Monitoring and backup automation (partial).
- Data migration scripts for persistence.

### 10.3 Verification
- Rust crates: build and tests pass.
- Python packages: compileall and pytest pass.
- Integration tests: 10 passed.
- Smoke tests: 4 passed.


## 11. Smart Contract and NFT License Integration

- Smart contract store: `packages/master-archive/src/smart_contract.py` (SmartContractStore, SmartContractService).
- Supported payment assets: BASE, USDC, ETH, SOLANA, BTC.
- Validity periods: day, week, year (calendar-based expiry).
- Wallet address is the user identity.
- On confirmed payment (tx hash), an NFT license is minted to the buyer wallet.
- NFT validity is time-boxed by the chosen period.
- Payment provider integration: `PaymentProvider` (create_intent, verify_webhook, parse_webhook) with HMAC signature verification.
- Webhook handling mints the NFT automatically on succeeded payment.
- Billing store records payments and activates subscriptions on NFT mint.
- License service grants paid features only when an active NFT license exists for the wallet.
- Free features (basic_takeoff, basic_estimate, basic_clash, view_artifacts) remain free.
- Backup automation: `packages/master-archive/src/backup.py`.
- Data migration: `tools/migrate_persistence.py`.

---

## HTML Gaps and Wiring Plan

# HTML Gaps and Wiring Plan

## Scope
This document lists gaps in the frontend HTML pages under `frontend/` and `frontend/pages/`. It also records the plan to wire available project logic first, then create new logic as needed.

## Current HTML State
- `frontend/index.html` is a simple navigation shell. It links to all pages but shows static welcome text.
- `frontend/pages/*.html` are full Stitch screens. They contain large inline CSS/JS and mock data.
- No page calls backend APIs. All metrics, lists, and statuses are hardcoded.

## Gap List
1. No backend connection. Pages do not fetch data from Python/Rust logic.
2. Mock data everywhere. Metrics, projects, uploads, clashes, and BOQ values are static.
3. No authentication flow. No login, token storage, or role checks in UI.
4. File upload is mock. `handleRealFiles` stores names in localStorage only.
5. No real takeoff/estimate/clash execution from UI.
6. No billing/subscription integration. Subscription page is static.
7. No smart contract/NFT license status in UI.
8. No worksheet or algorithm inventory views.
9. No location report or compliance views.
10. No monitoring dashboard data.
11. Remote placeholder images may fail offline.
12. Internal links were Stitch paths; now rewired to local pages.
13. No loading, empty, or error states.
14. No accessibility review beyond basic markup.
15. No responsive verification.
16. No tests for frontend behavior.

## Available Project Logic
- Rust crates: logic-blocks, formula-memory, hardware-optimizer, ability-composition.
- Python packages: bot-evolution, swarm-coordination, master-archive, feedback-loop.
- Master archive: artifacts, billing, license, smart contract, worksheets, backup, migration.
- Feedback loop: monitoring, anomaly detection, dashboard, benchmarking.
- REST handlers in `packages/master-archive/src/api/rest.py`.

## Wiring Plan
1. Add a small HTTP API server exposing available logic.
2. Add a shared frontend client (`frontend/api.js`).
3. Wire Command Center to health, metrics, and project data first.
4. Wire Subscription to billing/smart contract endpoints.
5. Wire remaining pages to their matching logic.
6. Create new logic only where no implementation exists.

## New Logic Needed
- HTTP server wrapper for existing handlers.
- Frontend auth token storage and refresh.
- Real upload endpoint and job status.
- Real takeoff/estimate/clash endpoints.
- Dashboard aggregation endpoint.
- Worksheet and algorithm inventory endpoints.

---

## Hosting Options

# Hosting Options

| Option | Cost | Best For | Notes |
|---|---|---|---|
| GitHub Pages | Free | Static frontend | Simple, no backend |
| Cloudflare Pages | Free | Static frontend | Fast CDN |
| Render free tier | Free | Python backend | Sleeps after idle |
| Fly.io free allowance | Free-ish | Python backend | Good for small APIs |
| Turso | Free tier | SQLite DB | Edge-friendly |
| Cloudflare R2 | Free tier | Large assets | Good for models |
| Vercel | Free tier | Next.js PDF app | Easy deploy |

Recommendation: frontend on Cloudflare Pages, backend on Render free tier, DB as SQLite file, large assets on R2.

## Deployment Plan
1. Frontend: build static files from `frontend/` and deploy to Cloudflare Pages. Set `OT_API_BASE` to the backend URL.
2. Backend: deploy `tools/api_server.py` to Render. Set env vars: `OT_CORS_ORIGINS`, `OT_RATE_LIMIT`, `OT_MAX_UPLOAD_BYTES`, `OT_RATE_WINDOW`.
3. Assets: upload ONNX model and vendor CSVs to Cloudflare R2; point `ROOT` vendor path or mount R2.
4. Health check: `GET /health` must return `{"status":"ok"}`.
5. Smoke test: `/upload` with a sample PDF, `/floorplan/analyze` with a blueprint image, `/bim/quantities` returns totals.
"
---

## Manifest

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
---

## Policy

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
---

## README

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
---

## Security

# Security

## Implemented (Prompt H)
- CORS allowlist via `OT_CORS_ORIGINS` (default local dev origins).
- Per-IP rate limiting via `OT_RATE_LIMIT`/`OT_RATE_WINDOW` (default 60 req/60s).
- Upload validation: filename safety, max size (`OT_MAX_UPLOAD_BYTES`, default 25MB), content-type allowlist. and Abuse Protection

- Keep secrets in env vars; never in frontend.
- Validate all inputs in api_server.py.
- Rate limit endpoints (e.g., 60 req/min per IP).
- Use CORS allowlist instead of * in production.
- Serve assets read-only.
- Log errors without exposing internals.
- Use HTTPS in production.
"
---
