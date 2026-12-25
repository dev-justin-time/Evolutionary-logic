# File Associations and Usage Map — OpenTakeoff Pro

Date: December 24, 2026
Scope: `OPENTAKEOFF/` (canonical project). Generated alongside `TREE.TXT`.

## 1. High-Level Domain Architecture

```mermaid
flowchart TB
    subgraph Frontend["Frontend (frontend/)"]
        Pages["18 HTML pages"]
        OtCore["ot-core.js (storage, theme, lazy load)"]
        ApiJs["api.js (OTAPI, 80 methods)"]
        FeatureJs["lidar-processing.js, spatial-conversion.js, kitchen-analysis.js"]
    end
    subgraph API["API Server (tools/api_server.py)"]
        Routes["84 HTTP routes"]
        Middleware["CORS, rate limit, request ID, metrics"]
    end
    subgraph Packages["Packages (packages/)"]
        LB["logic-blocks (Rust, 41 blocks)"]
        BE["bot-evolution (Python)"]
        FM["formula-memory (Rust)"]
        SC["swarm-coordination (Python)"]
        HO["hardware-optimizer (Rust)"]
        MA["master-archive (Python)"]
        AC["ability-composition (Rust)"]
        FL["feedback-loop (Python)"]
    end
    subgraph Data["Data / Storage"]
        DBs["archive.db, bot_evolution.db, swarm.db, feedback.db, smart_contracts.db"]
        Uploads["uploads/ (PDFs, images)"]
        Docs["docs/ (PDF blueprints)"]
    end
    Pages --> OtCore
    Pages --> ApiJs
    FeatureJs --> Pages
    ApiJs --> Routes
    Routes --> Middleware
    Routes --> Packages
    Packages --> DBs
    Routes --> Uploads
    Routes --> Docs
```

## 2. Frontend Page → Feature JS → API Wiring

```mermaid
flowchart LR
    subgraph Pages
        K["kitchen-analysis.html"]
        P["point-cloud-forge.html"]
        S["spatial-studio.html"]
        CC["command-center.html"]
        PDF["pdf-to-bim.html"]
        BIM["bim-reconciliation.html"]
        BOQ["boq.html"]
        EST["estimate.html"]
        KC["knowledge-core.html"]
        SC["swarm-compute.html"]
        AE["api-explorer.html"]
        DM["demos.html"]
    end
    subgraph FeatureJS
        LP["lidar-processing.js"]
        SCV["spatial-conversion.js"]
        KA["kitchen-analysis.js"]
    end
    subgraph OTAPI
        U["upload / docsList / fetchDocFile"]
        FL["floorplanAnalyze"]
        BQ["bimQuantities / compileIfc"]
        LG["logicBlocks / logicBlockRun"]
        SW["swarmAllocate / swarmConsensus / swarmDecompose"]
        FB["feedbackAnomaly / feedbackMonitor / feedbackDashboard"]
        BT["botTakeoff / botEstimate / botClash"]
        TR["tracking* / analyticsSummary / governanceAction"]
        MK["marketplace* / memorySearch / evolutionStep"]
    end
    K --> LP
    K --> KA
    P --> LP
    S --> SCV
    CC --> U
    CC --> FL
    PDF --> U
    PDF --> FL
    BIM --> BQ
    BOQ --> BQ
    EST --> BQ
    KC --> TR
    KC --> MK
    SC --> SW
    SC --> FB
    AE --> OTAPI
    DM --> OTAPI
```

## 3. Backend Route → Package Domain

```mermaid
flowchart TB
    R["tools/api_server.py (84 routes)"]
    R --> L1["/logic-blocks*, /rust-abilities* -> logic-blocks (Rust)"]
    R --> L2["/bot/* -> bot-evolution (Python)"]
    R --> L3["/formula/evaluate -> formula-memory (Rust)"]
    R --> L4["/swarm/*, /swarm-agent/*, /swarm-memory/*, /swarm-sim/*, /aggregation/*, /blackboard/*, /network/*, /queue/*, /visualization/* -> swarm-coordination (Python)"]
    R --> L5["/hardware/select -> hardware-optimizer (Rust)"]
    R --> L6["/tracking/*, /analytics/*, /governance/*, /indexing/*, /leaderboard/*, /rating/*, /backup/*, /worksheet/*, /auth/*, /secret/*, /lineage/*, /location/*, /distillation/*, /git/*, /graphql/*, /rl/*, /kb/*, /storage/*, /log/*, /license/* -> master-archive (Python)"]
    R --> L7["/feedback/*, /learning/*, /opportunity/*, /automation/*, /benchmarking/*, /monitoring/*, /human-loop/*, /competition/*, /reinforcement/* -> feedback-loop (Python)"]
    R --> L8["/marketplace/*, /memory/*, /evolution/*, /swarm (bot)/*, /agent/*, /experts/*, /monitoring (bot)/*, /competition (bot)/*, /rust_bridge/*, /training/* -> bot-evolution (Python)"]
    R --> L9["/upload, /floorplan*, /bim/*, /artifacts, /docs/*, /health, /metrics -> tools/* + storage"]
```

## 4. Unused Frontend API Methods (66 of 80)

Only 14 methods are called by any page: `upload`, `docsList`, `fetchDocFile`, `floorplanAnalyze`, `bimQuantities`, `compileIfc`, `artifacts`, `swarmAllocate`, `scPurchase`, `scConfirm`, `monitoringRecent`, `botEstimate`, `logicBlocks`, `health`.

The 66 unused methods, grouped by domain, with a suggested wiring target:

| Domain | Unused methods | Suggested page / action |
|---|---|---|
| Billing / Smart contract | billingStatus, billingPurchase, billingConfirm | subscription.html — show tier + purchase flow |
| Artifacts | createArtifact, deleteArtifact | knowledge-core.html — artifact CRUD panel |
| Swarm | swarmConsensus, swarmDecompose | swarm-compute.html — consensus + task decomposition |
| Feedback | feedbackAnomaly, feedbackMonitor, feedbackDashboard | swarm-compute.html or knowledge-core.html — anomaly dashboard |
| Bot evolution | botTakeoff, botClash, botRfi, botScheduler | command-center.html / kitchen-analysis.html — takeoff & clash actions |
| Logic blocks | logicBlockRun | block-editor.html — run a selected block |
| Hardware | hardwareSelect | spatial-studio.html — pick CPU/GPU/TPU |
| Formula | formulaEvaluate | spatial-canvas.html — evaluate formula |
| Master archive | trackingList, trackingCreate, analyticsSummary, governanceAction, indexingTaxonomy, indexingSearch, leaderboardList, leaderboardUpdate, ratingRate, backupCreate, worksheetTemplates, worksheets, secretGet, lineageLink, locationReport, distillationRun, authSecretKey, gitSync, graphqlQuery, graphqlMutate, rlAct, swarmSimRun, swarmAgentSend, swarmMemoryStore, kbExport, storageStatus, logEvent, licenseFlags, expertsCatalog, rustAbilities, rustAbilityExecute, competitionRun, humanLoopSubmit | knowledge-core.html / bim-reconciliation.html — archive, governance, indexing panels |
| Swarm coordination | aggregationMerge, blackboardPost, blackboardTopics, networkBroadcast, queueSubmit, visualizationTopology | swarm-compute.html — blackboard + topology view |
| Feedback loop | learningAnalyze, opportunityAnalyze, automationPipeline, benchmarkingRun | knowledge-core.html — learning & benchmarking |
| Bot evolution (extra) | marketplaceList, marketplacePublish, memorySearch, evolutionStep, swarmPost, monitoringLog, reinforcementAct | knowledge-core.html / template-factory.html |
| Misc | monitoringRecent (partial) | knowledge-core.html — recent monitoring |

## 5. Non-Source / Reference Files and Meaningful Uses

| File / Folder | Status | Meaningful use |
|---|---|---|
| `vendor/desktop-imports/*` | Reference only, not wired | Read vendor docs/specs; port logic into packages per domain |
| `assets/external/*` (`.bin`) | Cached CDN assets | Offline asset cache; serve via nginx static |
| `docs/*.pdf` | Input data | Feed `/upload` and `/floorplan/analyze`; drive demos |
| `demo/*` | Runnable scripts | Run `demo_all.py` for end-to-end checks |
| `tests/*` | Test suite | Run `pytest` for backend tests |
| `scripts/build-frontend.js` | Build tool | Run `npm run build` to minify JS |
| `packages/*/target/` | Build artifacts | Regenerate with `cargo build --release` |
| `packages/*/.pytest_cache/`, `__pycache__/` | Cache | Safe to delete; regenerated on run |
| `*.db` (root) | SQLite data | Inspect with sqlite3; back up before reset |
| `archive/old-root/` | Archived old project | Reference only; do not wire |
| `node_modules/` | Dependencies | Regenerate with `npm install` |
| `TREE.TXT` | Generated tree | Regenerate with a tree script |

## 6. File-to-Domain Ownership

| Domain | Key files |
|---|---|
| Frontend core | `frontend/ot-core.js`, `frontend/api.js`, `frontend/index.html` |
| LiDAR / point cloud | `frontend/lidar-processing.js`, `frontend/pages/point-cloud-forge.html`, `frontend/pages/kitchen-analysis.html` |
| Spatial / 3D | `frontend/spatial-conversion.js`, `frontend/pages/spatial-studio.html`, `frontend/pages/spatial-canvas.html` |
| Floorplan / BIM | `frontend/pages/pdf-to-bim.html`, `frontend/pages/bim-reconciliation.html`, `frontend/pages/boq.html`, `frontend/pages/estimate.html`, `tools/floorplan_inference.py` |
| Knowledge / swarm | `frontend/pages/knowledge-core.html`, `frontend/pages/swarm-compute.html`, `frontend/pages/template-factory.html` |
| API | `tools/api_server.py`, `tools/floorplan_inference.py` |
| Rust cores | `packages/logic-blocks/`, `packages/formula-memory/`, `packages/hardware-optimizer/`, `packages/ability-composition/` |
| Python cores | `packages/bot-evolution/`, `packages/swarm-coordination/`, `packages/master-archive/`, `packages/feedback-loop/` |
| Deployment | `Dockerfile`, `docker-compose.yml`, `nginx.conf`, `deployment.yaml`, `requirements.txt`, `.env.example`, `process_manager.py` |
| Docs | `docs/project_docs.html`, `OpenTakeoff.MD`, `GAP_LOGIC.MD`, `UNWIRED.MD`, `MISSING.MD`, `sujest.md`, `newaudit.md`, `audit.md` |

## 7. Notes

- `ot-core.js` must be included before `api.js` on every page (already done on all 18 pages).
- All 80 `OTAPI` methods map to one of the 84 backend routes; routes without a frontend method are listed in `GAP_LOGIC.MD` (use-case gaps).
- Build artifacts (`target/`, `__pycache__/`, `.pytest_cache/`) are not source and are excluded from `TREE.TXT`.
