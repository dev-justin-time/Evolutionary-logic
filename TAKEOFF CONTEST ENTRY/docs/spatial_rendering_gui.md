# Spatial, LiDAR, Point Cloud, and WebGPU Rendering

This document collects the algorithmic and GUI architecture blueprint for LiDAR, point clouds, 3D spatial operations, and WebGPU rendering. It complements `docs/project_docs.html`.

## Part 1: Algorithmic Core

Four algorithms, stored as ACG documents under `packages/formula-memory/formulas/acg/`. They are exposed to the AI mutation system and use WebGPU tensor bindings where noted.

### 1. LiDAR: Cloth Simulation Filter (CSF) for Ground Segmentation
- File: `ALGO-LIDAR-001_CSF.acg.json`
- Purpose: separates ground from non-ground points by simulating an inverted cloth dropping onto the point cloud. Robust against steep terrain and noise.
- Math foundation: physics-based particle simulation, spring-mass systems.
- Core equation: m d^2 p_i / dt^2 = F_gravity + sum_{j in neighbors} k(||p_i - p_j|| - L_0) u_ij + F_collision
- Tensor bindings: raw_lidar float32 [N,3] WebGPU -> ground_mask bool [N] WebGPU.

### 2. Point Cloud: TEASER++ Certifiable Registration
- File: `ALGO-PC-002_TEASER.acg.json`
- Purpose: aligns two point clouds (scan-to-BIM) with mathematical guarantees of optimality, even with 99% outliers.
- Math foundation: graph theory, semidefinite programming (SDP), maximum clique.
- Core equation: min_{R,t} sum_i ||R x_i + t - y_i||^2 s.t. R^T R = I, det(R)=1.
- Tensor bindings: source_cloud float32 [N,3], target_cloud float32 [M,3] -> transform_matrix float32 [4,4] CPU.

### 3. 3D Spatial: WebGPU Radial Basis Function (RBF) Splatting
- File: `ALGO-RENDER-003_RBF.acg.json`
- Purpose: renders massive point clouds in the browser without "swiss cheese" artifacts. Uses 3D Gaussian splats for continuous surfaces.
- Math foundation: multivariate Gaussian distributions, ray-splat intersection.
- Core equation: C(x) = sum_i c_i exp(-1/2 (x - mu_i)^T Sigma_i^{-1} (x - mu_i)).
- Tensor bindings: positions [N,3], covariances [N,6], colors [N,3] -> framebuffer [W,H,4] WebGPU.

### 4. Web Render: Hierarchical Z-Buffer (Hi-Z) Occlusion Culling
- File: `ALGO-RENDER-004_HiZ.acg.json`
- Purpose: enables rendering of 100M+ BIM/IFC triangles in the browser by culling hidden geometry with a min/max depth pyramid.
- Math foundation: mipmapping, min/max reduction, conservative rasterization.
- Tensor bindings: depth_buffer float32 [W,H] WebGPU -> hiz_pyramid float32 [W/2,H/2,2] WebGPU.

## Part 2: GUI Architecture (Golden Thread)

Every entity has a unique UUID. The Contextual Rail (right panel) shows the Golden Thread for any clicked entity: 2D location, 3D geometry, IFC data, AI confidence, linked RFIs. The 2D canvas and 3D viewer share one transform matrix (split-screen sync).

Navigation (left rail):
1. Command Center (Dashboard)
2. Spatial Canvas (2D Takeoff and Markups)
3. Point Cloud Forge (LiDAR and 3D Scans)
4. BIM Reconciliation (IFC vs 2D)
5. Knowledge Core (Algorithm Browser)
6. Template Factory (Document Output)
7. Swarm and Compute (AI and Hardware Monitor)

## Part 3: GUI Pages

### Page 1: Command Center
- Purpose: high-level project health, AI swarm status, financial overview.
- Components: Swarm Vitality node graph, Discrepancy Heatmap, Financial Pulse.

### Page 2: Spatial Canvas
- Purpose: core 2D measurement and markup tool.
- Components: infinite WebGPU canvas, Smart Snap, Contextual Rail integration, AI Pencil Layer.

### Page 3: Point Cloud Forge
- Purpose: heavy-duty processing and viewing of raw scan data.
- Components: WebGPU splat renderer (ALGO-RENDER-003), drag-and-drop processing pipeline, scan-to-BIM overlay slider.

### Page 4: BIM Reconciliation
- Purpose: find errors before construction.
- Components: tri-view layout (2D PDF, 3D IFC, Contextual Rail), Clash Timeline scrubber, Variance Table.

### Page 5: Knowledge Core
- Purpose: transparency and control over the AI brain.
- Components: algorithm graph of .acg files, Mutation Sandbox, Paper Ingestion drag-and-drop.

### Page 6: Template Factory
- Purpose: turn AI data into construction documents.
- Components: template selector (RFI, submittal, change order, daily report), data binding UI, one-click export (PDF, DOCX, Procore/Autodesk).

### Page 7: Swarm and Compute Monitor
- Purpose: hardware routing and AI evolution tracking.
- Components: hardware telemetry, Leaderboard (master-archive), Experiment Log.

## Summary of User Experience

1. Start at Command Center for project health.
2. Process raw scans in Point Cloud Forge.
3. Move to BIM Reconciliation where AI highlights discrepancies.
4. Click a discrepancy; Contextual Rail shows 2D, 3D, and cost impact.
5. Click "Generate RFI"; Template Factory drafts a document citing the algorithm and confidence score.

The system acts as a cognitive partner handling spatial math, rendering, documentation, and continuous learning.