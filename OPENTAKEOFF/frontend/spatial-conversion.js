(function () {
  "use strict";

  var SCALE = 50; // pixels per meter (approx)
  var WALL_HEIGHT = 2.4;
  var WALL_THICKNESS = 0.15;

  function convert2DTo3D(plan) {
    plan = plan || {};
    var walls = plan.walls || [];
    var cabinets = plan.cabinets || [];
    var canvasW = plan.canvasWidth || 800;
    var canvasH = plan.canvasHeight || 600;

    var objects3D = [];
    // Floor
    objects3D.push({ type: "floor", width: canvasW / SCALE, depth: canvasH / SCALE, y: 0 });

    // Walls
    walls.forEach(function (wall, i) {
      var dx = (wall.end.x - wall.start.x) / SCALE;
      var dy = (wall.end.y - wall.start.y) / SCALE;
      var length = Math.sqrt(dx * dx + dy * dy);
      var angle = Math.atan2(dy, dx);
      var cx = ((wall.start.x + wall.end.x) / 2 - canvasW / 2) / SCALE;
      var cz = ((wall.start.y + wall.end.y) / 2 - canvasH / 2) / SCALE;
      objects3D.push({
        type: "wall",
        id: wall.id || "wall_" + i,
        length: +length.toFixed(3),
        height: WALL_HEIGHT,
        thickness: WALL_THICKNESS,
        center: { x: +cx.toFixed(3), y: WALL_HEIGHT / 2, z: +(-cz).toFixed(3) },
        rotationY: +(-angle).toFixed(3),
      });
    });

    // Cabinets
    cabinets.forEach(function (cab, i) {
      var x = (cab.x - canvasW / 2) / SCALE;
      var z = -(cab.y - canvasH / 2) / SCALE;
      objects3D.push({
        type: "cabinet",
        id: cab.id || "cabinet_" + i,
        name: cab.name || "Cabinet " + (i + 1),
        size: { w: cab.width || 0.6, h: cab.height || 0.87, d: cab.depth || 0.56 },
        position: { x: +x.toFixed(3), y: (cab.height || 0.87) / 2, z: +z.toFixed(3) },
        material: cab.material || "Plywood",
      });
    });

    return {
      objectCount: objects3D.length,
      walls: walls.length,
      cabinets: cabinets.length,
      objects3D: objects3D,
    };
  }

  function generateCutlist(cabinets) {
    cabinets = cabinets || [];
    var materials = {};
    cabinets.forEach(function (cabinet) {
      var material = cabinet.material || "Plywood";
      if (!materials[material]) materials[material] = [];
      var w = cabinet.width || 0.6;
      var h = cabinet.height || 0.87;
      var d = cabinet.depth || 0.56;
      // convert meters to inches for cut list (approx)
      var wi = Math.round(w * 39.37);
      var hi = Math.round(h * 39.37);
      var di = Math.round(d * 39.37);
      materials[material].push({ piece: cabinet.name + " - Top/Bottom", qty: 2, width: wi, height: di });
      materials[material].push({ piece: cabinet.name + " - Sides", qty: 2, width: hi, height: di });
      materials[material].push({ piece: cabinet.name + " - Back", qty: 1, width: wi, height: hi });
    });
    return materials;
  }

  // Sample 2D plan for demonstration
  function samplePlan() {
    return {
      canvasWidth: 800,
      canvasHeight: 600,
      walls: [
        { id: "w1", start: { x: 100, y: 100 }, end: { x: 700, y: 100 } },
        { id: "w2", start: { x: 700, y: 100 }, end: { x: 700, y: 500 } },
        { id: "w3", start: { x: 700, y: 500 }, end: { x: 100, y: 500 } },
        { id: "w4", start: { x: 100, y: 500 }, end: { x: 100, y: 100 } },
        { id: "w5", start: { x: 400, y: 100 }, end: { x: 400, y: 500 } },
      ],
      cabinets: [
        { id: "c1", name: "Base Cabinet 1", x: 250, y: 120, width: 1.2, height: 0.87, depth: 0.56, material: "Plywood" },
        { id: "c2", name: "Wall Cabinet 1", x: 250, y: 120, width: 1.2, height: 0.72, depth: 0.30, material: "Plywood" },
        { id: "c3", name: "Island", x: 550, y: 300, width: 1.0, height: 0.9, depth: 0.6, material: "MDF" },
      ],
    };
  }

  window.SpatialConversion = {
    convert2DTo3D: convert2DTo3D,
    generateCutlist: generateCutlist,
    samplePlan: samplePlan,
  };
})();
