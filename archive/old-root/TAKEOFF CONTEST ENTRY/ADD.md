# ADD.MD — Desktop Logic Inventory and Integration Plan

This file lists useful, high-value logic found on the Desktop. Entries are copy-only references. Original files stay in place. Copied copies live under `vendor/desktop-imports/` in this project.

## 1. Kitchen LiDAR SDK

- Location: `C:/Users/dividicus/Desktop/kitchen-lidar-sdk (1)/kitchen-lidar-sdk`
- Copied to: `vendor/desktop-imports/kitchen-lidar-sdk`
- Why: Cross-platform LiDAR and photogrammetry room scanning with NKBA kitchen analysis. Directly supports Point Cloud Forge and Spatial Studio.
- How: TypeScript SDK core (`src/`), iOS Swift modules, Android Kotlin modules, native bridges. Uses ARKit/ARCore depth, RANSAC plane segmentation, voxel downsampling, kitchen feature extraction.
- What to wire: Import `src/processing/*.ts` into the frontend WebGPU pipeline. Map `KitchenMeasurementExtractor` output to the BOQ/takeoff quantities. Use native modules for mobile capture if a mobile client is added.
- What it brings: Room boundary detection, work triangle validation, cabinet recommendations, export formats (PLY/OBJ/USDZ/IFC).

## 2. PDF to BIM Conversion

- Location: `C:/Users/dividicus/Desktop/pdf to floorplan folder/pdf-to-bim-conversion`
- Copied to: `vendor/desktop-imports/pdf-to-bim-conversion`
- Why: Next.js app that converts PDF blueprints into BIM-ready data. Matches the upload and sheet ingestion flow.
- How: Next.js 14 app router, TypeScript, Tailwind. Public sample blueprint included.
- What to wire: Reuse its PDF parsing and layout extraction in the backend upload endpoint. Feed extracted sheets into the Command Center upload queue and takeoff pipeline.
- What it brings: Real PDF-to-structure conversion instead of the mock upload queue.

## 3. Floorplan Expert Trained Model

- Location: `C:/Users/dividicus/Desktop/floorplan expert trained model`
- Copied to: `vendor/desktop-imports/floorplan-expert-trained-model`
- Why: ONNX model trained on blueprint images for floorplan understanding. High value for automated takeoff.
- How: `floorplan_expert_team.onnx` plus `.onnx.data`, notebook `floorplan-expert-team.ipynb`, dataset metadata.
- What to wire: Load the ONNX model in a Python inference service. Call it from the takeoff/estimate endpoints. Use notebook to retrain or evaluate.
- What it brings: Automated room and element detection from blueprint images.

## 4. Floorplan 3D by ou812

- Location: `C:/Users/dividicus/Desktop/floorplan_3d_by_ou812`
- Copied to: `vendor/desktop-imports/floorplan_3d_by_ou812`
- Why: 3D conversion engine and cabinet/placement logic. Useful for Spatial Studio and BIM reconciliation.
- How: JavaScript/TypeScript modules: `3dConversionEngine.js`, `demo-floorplan-sync.js`, `CustomizationPanel.tsx`, `Cabinet.js`, `Cutlist.js`.
- What to wire: Import conversion engine into Spatial Studio. Use cabinet and cutlist modules for millwork quantities.
- What it brings: 2D-to-3D conversion, cabinet placement constraints, cut lists.

## 5. BIM Data and Quantities

- Location: `C:/Users/dividicus/Desktop/bim mm`
- Copied to: `vendor/desktop-imports/bim-mm`
- Why: Real BIM exports, quantities, IFC model, and a compile script. Useful for reconciliation and BOQ.
- How: CSV quantities, GLTF view, IFC door model, JSON exports, `compile_ifc_model.py`.
- What to wire: Feed `bim.quantities.csv` and `house_interrior-material-takeoff.csv` into the estimate/BOQ pipeline. Use `compile_ifc_model.py` for IFC import.
- What it brings: Real quantity data and IFC handling for clash and estimate features.

## 6. Floorplan Dataset

- Location: `C:/Users/dividicus/Desktop/floorplan_ds`
- Copied: not copied (large image set)
- Why: YOLO instance/semantic masks and metadata for training floorplan models.
- How: `data.yaml`, labels, masks, images, stats.
- What to wire: Use as training/evaluation data for the floorplan expert model. Reference paths in training scripts.
- What it brings: Labeled floorplan data for model improvement.

## 7. Floorplan 3D Editor

- Location: `C:/Users/dividicus/Desktop/floorplan_3d`
- Copied: not copied (large project)
- Why: Full 3D editor with engine, features, and docs. Useful reference for Spatial Studio.
- How: Modular engine under `engine/`, `features/`, `editor/`, docs.
- What to wire: Extract reusable 3D viewer and editing components into Spatial Studio.
- What it brings: Proven 3D editing UX and engine patterns.

## 8. Kitchen and Millwork Suite

- Location: `C:/Users/dividicus/Desktop/Young Architectural Millwork Suite`
- Copied: not copied (large PDFs)
- Why: Cabinet G-code libraries, design studio docs, and NKBA-style specs.
- How: Text specs, SVG drawings, PDF specbook.
- What to wire: Use specs and G-code samples for cabinet quantity and CNC export features.
- What it brings: Real millwork standards and manufacturing data.

## 9. Additional Reference Folders

## 10. Pro 3D Studio (copied)

- Location: `C:/Users/dividicus/Desktop/pro_3d_studio_`
- Copied to: `vendor/desktop-imports/pro-3d-studio`
- Why: Reference 3D studio with physics, sculpt, texture paint, node editor systems.
- What to wire: Reuse sculpt/texture-paint systems in Spatial Studio for mesh editing.

## 11. Wired Windsurf Project (copied)

- Location: `C:/Users/dividicus/Desktop/wired/CascadeProjects/windsurf-project`
- Copied to: `vendor/desktop-imports/wired-windsurf`
- Why: Reference web app with UI layout and styling patterns.
- What to wire: Reuse layout/CSS patterns in platform pages.

- `C:/Users/dividicus/Desktop/pro_3d_studio_` — 3D studio reference.
- `C:/Users/dividicus/Desktop/wireframe app` — wireframe UI reference.
- `C:/Users/dividicus/Desktop/wired` — wiring examples.
- `C:/Users/dividicus/Desktop/blueprint  models` — CAD/BIM object models.
- `C:/Users/dividicus/Desktop/bim mm` — BIM exports (copied).

These are reference-only. No copy was made to keep the project small.

## Integration Order

1. Wire PDF to BIM conversion into upload endpoint.
2. Add LiDAR SDK processing to Point Cloud Forge.
3. Add ONNX floorplan model to takeoff inference.
4. Add 3D conversion engine to Spatial Studio.
5. Add BIM quantities to estimate/BOQ.
" 