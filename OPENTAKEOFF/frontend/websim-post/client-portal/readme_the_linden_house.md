# Fieldwork — Build Review (The Linden House)

Interactive client cost review and construction monitoring portal for **The Linden House** (`$684,250 USD` baseline estimate · `2,840 sq ft`), built on the **Fieldwork** architectural design system.

---

## Project Structure & Links

- **Primary Screen:** [Build Review — The Linden House](./screens/build-review/BuildReview.html)
- **Design System:** [DESIGN.md](./DESIGN.md)
- **Tailwind Configuration:** [tailwind.config.js](./tailwind.config.js)
- **Component Kit:**
  - [Button](./components/button.html)
  - [Card](./components/card.html)
  - [Table](./components/table.html)
  - [Tabs](./components/tabs.html)

---

## Key Features

1. **Architectural Hero & Interactive 3D Floor Plan Viewer**
   - Switch between **Spec Callouts**, **3D Floor Plan**, and **Clean View** with ambient golden-hour motion controls.
   - Drag-to-orbit and tilt across Level 1 (Ground) and Level 2 (Upper) isometric floor plans with clickable room area and finish allowance readouts.
2. **Material Swatch Customizer & Cross-Tab Sync**
   - Select finish upgrades across **Structural Timber & Cedar**, **Honed Limestone & Slab**, and **Triple-Glazed Openings**.
   - Selections recalculate the Overview total, cost per sq ft, trade distribution bars, Budget cap meter, Quantities unit/extended pricing, payment milestone draws, and Changes revised total in real time.
3. **Contractor Live Video Feed & Milestone Cam**
   - Toggle between **Cam 01 · Crane South-West** and **Cam 02 · Timber Yard**, pause/resume the live feed, and review archived milestone snapshots.

---

## Image Assets

All raster assets are stored under [`./images/`](./images/) and linked below:

| Asset | Purpose | File Link |
| :--- | :--- | :--- |
| **Hero Architectural Render** | Overview hero visual & Week 01 survey snapshot | [images/linden_house_hero.jpg](./images/linden_house_hero.jpg) |
| **Structural Timber & Cedar** | Material card 01 swatch & framing reference | [images/material_timber.jpg](./images/material_timber.jpg) |
| **Honed Limestone & Slab** | Material card 02 swatch & masonry reference | [images/material_stone.jpg](./images/material_stone.jpg) |
| **Triple-Glazed Openings** | Material card 03 swatch & fenestration reference | [images/material_glazing.jpg](./images/material_glazing.jpg) |
| **Milestone Cam 01 (Main Site)** | Live foundation & perimeter footings camera feed | [images/site_cam_main.jpg](./images/site_cam_main.jpg) |
| **Milestone Cam 02 (Timber Yard)** | Live timber staging & glulam beam camera feed | [images/site_cam_timber.jpg](./images/site_cam_timber.jpg) |
