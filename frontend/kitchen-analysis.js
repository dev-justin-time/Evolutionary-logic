(function () {
  function dist(a, b) { return Math.sqrt((a.x-b.x)**2 + (a.y-b.y)**2 + (a.z-b.z)**2); }

  function analyzeRoom(pc) {
    var LP = window.LidarProcessing;
    if (!LP) return null;
    var voxelSize = 0.05;
    var filtered = LP.PointCloudProcessor.voxelGridFilter(pc.points, voxelSize);
    var filteredPc = { points: filtered, pointCount: filtered.length, boundingBox: LP.PointCloudProcessor.computeBoundingBox(filtered), id: pc.id, capturedAt: pc.capturedAt, deviceInfo: pc.deviceInfo };
    var boundary = LP.RoomAnalyzer.analyzeRoomBoundary(filteredPc);
    var walls = boundary.walls || [];
    var area = boundary.areaSqM || 0;
    var perimeter = boundary.perimeterM || 0;
    var wallCount = walls.length;
    var layout = 'single_wall';
    if (wallCount === 2) layout = 'galley';
    else if (wallCount === 3) layout = 'u_shape';
    else if (wallCount >= 4) layout = 'l_shape';
    var roomType = area < 4 ? 'kitchenette' : (area > 15 && wallCount > 4 ? 'open_plan' : 'kitchen');

    // Counters: one per wall (standard depth 0.6m)
    var counters = walls.map(function (w, i) {
      var len = Math.sqrt((w.end.x-w.start.x)**2 + (w.end.z-w.start.z)**2);
      return { id: 'counter_' + i, wallId: w.id, lengthM: len, depthM: 0.6, heightM: 0.9 };
    });

    // Cabinets: base + wall per counter
    var cabinets = [];
    counters.forEach(function (c, i) {
      cabinets.push({ id: 'base_' + i, type: 'base', widthMm: Math.round(c.lengthM * 1000), heightMm: 870, depthMm: 560 });
      cabinets.push({ id: 'wall_' + i, type: 'wall', widthMm: Math.round(c.lengthM * 1000), heightMm: 720, depthMm: 300 });
    });

    // Work triangle (simplified: sink on longest wall, fridge/range approximated)
    var sink = null;
    if (walls.length) {
      var longest = walls.slice().sort(function (a, b) {
        var la = Math.sqrt((a.end.x-a.start.x)**2 + (a.end.z-a.start.z)**2);
        var lb = Math.sqrt((b.end.x-b.start.x)**2 + (b.end.z-b.start.z)**2);
        return lb - la;
      })[0];
      sink = { x: (longest.start.x + longest.end.x) / 2, y: 0.9, z: (longest.start.z + longest.end.z) / 2 };
    }
    var fridge = { x: 0, y: 1.0, z: 0 };
    var stove = { x: 1.2, y: 0.9, z: 0 };
    var workTriangle = null;
    if (sink) {
      var d1 = dist(sink, stove), d2 = dist(stove, fridge), d3 = dist(fridge, sink);
      var perim = d1 + d2 + d3;
      var violations = [];
      if (perim < 3.7) violations.push('Work triangle too small (<3.7m)');
      if (perim > 8.2) violations.push('Work triangle too large (>8.2m)');
      if (d1 < 1.2) violations.push('Sink-stove too short');
      if (d2 < 1.2) violations.push('Stove-fridge too short');
      if (d3 < 1.2) violations.push('Fridge-sink too short');
      workTriangle = { perimeterM: perim, isValid: violations.length === 0, violations: violations };
    }

    return {
      roomBoundary: boundary,
      roomType: roomType,
      layout: layout,
      areaSqM: area,
      perimeterM: perimeter,
      wallCount: wallCount,
      enclosed: boundary.enclosed,
      counters: counters,
      cabinets: cabinets,
      workTriangle: workTriangle
    };
  }
  window.KitchenAnalysis = { analyzeRoom: analyzeRoom };
})();