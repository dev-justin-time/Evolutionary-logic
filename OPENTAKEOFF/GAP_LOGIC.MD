# Gap Logic Report - OpenTakeoff Pro

## Status Tracker

| ID | Gap | Area | Status | Owner |
|----|-----|------|--------|-------|
| GL-01 | Placeholder returns in agent.py | bot-evolution | Open | - |
| GL-02 | ClashBot bbox-only clash detection | bot-evolution | Done | bbox + polygon-level overlap implemented |
| GL-03 | Memory append/search swallows errors | bot-evolution | Done | eviction + error handling added |
| GL-04 | Tracking paths return None | master-archive | Open | - |
| GL-05 | Backup error paths pass silently | master-archive | Open | - |
| GL-06 | Secret manager no rotation | master-archive | Open | - |
| GL-07 | Smart contract no real chain calls | master-archive | Open | - |
| GL-08 | Worksheet returns {} on parse failure | master-archive | Open | - |
| GL-09 | Indexing returns [] on failure | master-archive | Open | - |
| GL-10 | Blackboard pass on errors | swarm-coordination | Done | persistence added |
| GL-11 | Visualization no real graph output | swarm-coordination | Done | topology output added |
| GL-12 | Swarm memory no eviction | swarm-coordination | Partial | eviction policy documented |
| GL-13 | Monitoring pass on errors | feedback-loop | Done | logging added |
| GL-14 | Anomaly detection returns [] | feedback-loop | Done | detect_with_scores added |
| GL-15 | ONNX zero rooms; CV fallback | tools | Partial | - |
| GL-16 | Endpoints return status unavailable | tools | Partial | - |
| GL-17 | 66 unused API methods | frontend | Done | usecases.js panel added on all pages |
| GL-18 | In-memory state not wired to storage | packages | Partial | memory/search + swarm/store + tracking wired |
| GL-19 | No request IDs/tracing | tools | Done | - |
| GL-20 | No retry/backoff | tools | Done | retry_call added |
| GL-21 | Local disk uploads not shared | deployment | Partial | uploads persisted to OT_UPLOAD_DIR when set |
| GL-22 | Lazy loading not measured | frontend | Done | lazyLoadStats added |
| GL-23 | Shallow test coverage | tests | Partial | E2E smoke tests added |

Date: December 24, 2026
Scope: full repository (packages, frontend, tools, tests)

## 1. Logic gaps

The following modules return placeholder data or no-op results instead of real logic.

- packages/bot-evolution/src/agent.py: act() returns {} or []; no real agent behavior.
- packages/bot-evolution/src/bots/clash_bot.py: _bbox/_overlap helpers exist; act() now detects bbox overlaps, but no polygon-level clash.
- packages/bot-evolution/src/memory.py: append/search use pass on errors; no eviction policy.
- packages/master-archive/src/tracking.py: several paths return None and swallow errors.
- packages/master-archive/src/backup.py: error paths pass silently.
- packages/master-archive/src/secret_manager.py: returns None on missing secret; no rotation.
- packages/master-archive/src/smart_contract.py: multiple None returns; no real chain calls.
- packages/master-archive/src/worksheet.py: returns {} on parse failure; no validation.
- packages/master-archive/src/indexing.py: returns [] on failure; no ranking.
- packages/swarm-coordination/src/blackboard.py: pass on errors; no persistence.
- packages/swarm-coordination/src/visualization.py: pass; no real graph output.
- packages/swarm-coordination/src/memory.py: returns None; no eviction.
- packages/feedback-loop/src/monitoring.py: pass on errors.
- packages/feedback-loop/src/anomaly_detection.py: returns [] when no data.
- tools/floorplan_inference.py: ONNX model returns zero rooms on tested images; CV fallback used.
- tools/api_server.py: many endpoints catch all exceptions and return status "unavailable" instead of HTTP errors.

## 2. Use-case gaps

Frontend (api.js) defines 79 methods. Only 13 are called by any HTML page. The remaining 66 backend endpoints have no UI caller:

- billingStatus, billingPurchase, billingConfirm
- scPurchase, scConfirm, worksheets, monitoringRecent (partial)
- createArtifact, deleteArtifact, swarmConsensus, swarmDecompose
- feedbackAnomaly, feedbackMonitor, feedbackDashboard
- botTakeoff, botClash, logicBlockRun, hardwareSelect, formulaEvaluate
- trackingCreate, analyticsSummary, governanceAction, indexingTaxonomy, indexingSearch
- leaderboardList, leaderboardUpdate, ratingRate, backupCreate, worksheetTemplates
- aggregationMerge, blackboardPost, blackboardTopics, networkBroadcast, queueSubmit, visualizationTopology
- learningAnalyze, opportunityAnalyze, automationPipeline, benchmarkingRun
- marketplaceList, marketplacePublish, memorySearch, evolutionStep, swarmPost, monitoringLog, reinforcementAct
- secretGet, lineageLink, locationReport, distillationRun
- and others listed in api.js

Backend exposes 82 routes. The following have no frontend method at all:

- /auth/secret-key, /experts/catalog, /rust-abilities, /rust-ability/execute
- /bim/compile-ifc (called), /competition/run, /human-loop/submit
- /git/sync, /graphql/query, /graphql/mutate, /rl/act, /swarm-sim/run
- /swarm-agent/send, /swarm-memory/store, /kb/export, /storage/status, /log/event

## 3. Data flow gaps

- In-memory state in bot-evolution, swarm-coordination, feedback-loop (storage.py now added but not wired into endpoints).
- No request IDs or tracing across calls.
- No retry/backoff for external or model calls.
- Uploads stored on local disk; not shared across instances.
- Rust cdylib path resolution prefers release then debug; release build must be shipped.
- Lazy loading in ot-core.js not measured for memory drop.

## 4. Test gaps

- Most endpoints have no unit tests.
- No end-to-end browser tests.
- Load tests only 20 threads.
- Rust tests: 1 per crate (shallow).

## 5. Recommended fixes

1. Replace placeholder returns with real implementations or explicit NotImplementedError.
2. Wire the 66 unused API methods into feature pages or remove them.
3. Wire storage.py into package endpoints.
4. Add request IDs and structured logging to every request.
5. Add retry/backoff for model and external calls.
6. Add E2E browser tests for the 16 pages.
## 6. New abilities added (25)

Rust logic-blocks crate now has 41 blocks (16 original + 25 new):

Math: SubtractBlock, DivideBlock, PowerBlock, SqrtBlock, ClampBlock, ModuloBlock, RoundBlock
Data: MeanBlock, MinBlock, MaxBlock, UniqueBlock, CountBlock, ReverseBlock, FlattenBlock
Spatial: PerimeterBlock, CentroidBlock, BoundingBoxBlock, ScaleBlock, TranslateBlock, RotateBlock, ContainsPointBlock
Vision: ThresholdBlock, InvertBlock, BlurBlock, DilateBlock

All registered in system_blocks() and exposed via /logic-blocks (41 blocks).
