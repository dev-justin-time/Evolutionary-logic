# Integration Prompts

Use these prompts to wire ADD.MD assets into the project.

## Prompt A — PDF to BIM Upload

"Integrate vendor/desktop-imports/pdf-to-bim-conversion into the backend upload endpoint. Replace mock upload queue in command-center.html with real PDF parsing. Acceptance: upload a PDF and get sheet list."

## Prompt B — LiDAR Processing

"Wire kitchen-lidar-sdk/src/processing into Point Cloud Forge. Add voxel filter and room analyzer calls. Acceptance: load a point cloud and show room boundary."

## Prompt C — Floorplan AI

"Load floorplan-expert-trained-model ONNX in a Python inference service. Call it from takeoff endpoints. Acceptance: upload blueprint image and get detected rooms."

## Prompt D — 3D Conversion

"Import 3dConversionEngine.js into Spatial Studio. Add cabinet and cutlist modules. Acceptance: convert a 2D plan to 3D and show cut list."

## Prompt E — BIM Quantities

"Feed bim-mm CSV quantities into estimate and BOQ pages. Acceptance: show real quantities from imported BIM data."

## Prompt F — Centralized Logic

"Create frontend/ot-core.js with storage keys, API base, theme helpers. Update all pages to use it. Acceptance: no duplicate key strings."

## Prompt G — Performance

"Add lazy loading and cleanup for heavy modules. Acceptance: memory use drops on page switch."

## Prompt H — Security

"Add rate limiting and input validation to api_server.py. Acceptance: abuse requests return 429."
"