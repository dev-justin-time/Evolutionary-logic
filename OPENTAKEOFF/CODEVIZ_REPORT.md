# CodeViz Report — OpenTakeoff Pro Contest Entry

## System Overview

```mermaid
graph TD
    user[External User] --> nginx[Nginx]
    nginx --> master[Master Archive Service]
    master --> db[(SQLite Database)]
    bot[Bot Evolution Service] --> db
    swarm[Swarm Coordination Service] --> db
    feedback[Feedback Loop Service] --> db
    pm[Process Manager] --> master
    pm --> bot
    pm --> swarm
    pm --> feedback
    frontend[Frontend Pages] --> api[API Server]
    api --> db
    vendor[Vendor Imports] --> frontend
```

## Takeoff Flow

```mermaid
graph TD
    start[Start] --> upload[Upload PDF or Image]
    upload --> parse[Parse Sheets]
    parse --> detect[Detect Rooms and Elements]
    detect --> quantity[Compute Quantities]
    quantity --> estimate[Generate Estimate]
    estimate --> export[Export BOQ]
    export --> end[End]
```

## File Inventory (Real Files)

- frontend/: 12 pages + api.js + ot-core.js + index.html
- tools/: api_server.py
- packages/: 8 packages with Rust and Python sources
- vendor/desktop-imports/: kitchen-lidar-sdk, pdf-to-bim-conversion, floorplan-expert-trained-model, floorplan_3d_by_ou812, bim-mm
- docs/, ADD.md, PLAN.md, PROMPTS.md, HOSTING.md, SECURITY.md

## Build Status

- Python compileall: pass
- Rust cargo build/test (logic-blocks): pass
- Node syntax check (api.js, ot-core.js): pass
- Pytest (bot-evolution): pass
```