(function () {
  "use strict";

  function v3(x, y, z) { return { x: x, y: y, z: z }; }

  class PointCloudProcessor {
    static voxelGridFilter(points, voxelSizeM) {
      voxelSizeM = (typeof voxelSizeM === "number" ? voxelSizeM : 0.01);
      const voxelMap = new Map();
      for (const pt of points) {
        const p = pt.position || pt;
        const vx = Math.floor(p.x / voxelSizeM);
        const vy = Math.floor(p.y / voxelSizeM);
        const vz = Math.floor(p.z / voxelSizeM);
        const key = vx + "," + vy + "," + vz;
        if (!voxelMap.has(key)) voxelMap.set(key, pt);
      }
      return Array.from(voxelMap.values());
    }

    static removeOutliers(points, k, stdDevMul) {
      k = k || 10; stdDevMul = stdDevMul || 2.0;
      if (points.length < k + 1) return points.slice();
      const meanDistances = [];
      for (let i = 0; i < points.length; i++) {
        const distances = [];
        for (let j = 0; j < points.length; j++) {
          if (i !== j) distances.push(this.distance(points[i].position || points[i], points[j].position || points[j]));
        }
        distances.sort((a, b) => a - b);
        const meanK = distances.slice(0, k).reduce((a, b) => a + b, 0) / k;
        meanDistances.push(meanK);
      }
      const globalMean = meanDistances.reduce((a, b) => a + b, 0) / meanDistances.length;
      const variance = meanDistances.reduce((sum, d) => sum + Math.pow(d - globalMean, 2), 0) / meanDistances.length;
      const stdDev = Math.sqrt(variance);
      const threshold = globalMean + stdDevMul * stdDev;
      return points.filter((_, i) => meanDistances[i] < threshold);
    }

    static computeBoundingBox(points) {
      if (!points || points.length === 0) {
        return { min: v3(0, 0, 0), max: v3(0, 0, 0), center: v3(0, 0, 0), dimensions: v3(0, 0, 0) };
      }
      let minX = Infinity, minY = Infinity, minZ = Infinity;
      let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;
      for (const pt of points) {
        const p = pt.position || pt;
        minX = Math.min(minX, p.x); minY = Math.min(minY, p.y); minZ = Math.min(minZ, p.z);
        maxX = Math.max(maxX, p.x); maxY = Math.max(maxY, p.y); maxZ = Math.max(maxZ, p.z);
      }
      return {
        min: v3(minX, minY, minZ),
        max: v3(maxX, maxY, maxZ),
        center: v3((minX + maxX) / 2, (minY + maxY) / 2, (minZ + maxZ) / 2),
        dimensions: v3(maxX - minX, maxY - minY, maxZ - minZ),
      };
    }

    static segmentGroundPlane(points, iterations, thresholdM) {
      iterations = iterations || 100; thresholdM = thresholdM || 0.02;
      if (points.length < 3) return { inliers: [], outliers: points.slice(), plane: { normal: v3(0, 1, 0), center: v3(0, 0, 0) } };
      let bestInliers = [];
      let bestPlane = { normal: v3(0, 1, 0), center: v3(0, 0, 0) };
      for (let i = 0; i < iterations; i++) {
        const idx = [0, 1, 2].map(() => Math.floor(Math.random() * points.length));
        const sample = idx.map(j => (points[j].position || points[j]));
        const v1 = this.subtract(sample[1], sample[0]);
        const v2 = this.subtract(sample[2], sample[0]);
        const normal = this.normalize(this.cross(v1, v2));
        const center = sample[0];
        const inliers = points.filter(pt => {
          const d = this.pointPlaneDistance(pt.position || pt, normal, center);
          return Math.abs(d) < thresholdM;
        });
        if (inliers.length > bestInliers.length) {
          bestInliers = inliers;
          bestPlane = { normal, center };
        }
      }
      const inlierSet = new Set(bestInliers);
      const outliers = points.filter(p => !inlierSet.has(p));
      return { inliers: bestInliers, outliers, plane: bestPlane };
    }

    static centroid(points) {
      const sum = points.reduce((acc, p) => ({ x: acc.x + p.x, y: acc.y + p.y, z: acc.z + p.z }), { x: 0, y: 0, z: 0 });
      return { x: sum.x / points.length, y: sum.y / points.length, z: sum.z / points.length };
    }

    static subtract(a, b) { return { x: a.x - b.x, y: a.y - b.y, z: a.z - b.z }; }
    static cross(a, b) { return { x: a.y * b.z - a.z * b.y, y: a.z * b.x - a.x * b.z, z: a.x * b.y - a.y * b.x }; }
    static dot(a, b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
    static normalize(v) {
      const len = Math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z);
      return len > 0 ? { x: v.x / len, y: v.y / len, z: v.z / len } : { x: 0, y: 1, z: 0 };
    }
    static distance(a, b) { return Math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (a.z - b.z) ** 2); }
    static pointPlaneDistance(point, normal, planePoint) { return this.dot(this.subtract(point, planePoint), normal); }
  }

  class RoomAnalyzer {
    static analyzeRoomBoundary(pointCloud) {
      const points = (pointCloud && pointCloud.points) ? pointCloud.points : (Array.isArray(pointCloud) ? pointCloud : []);
      const groundResult = PointCloudProcessor.segmentGroundPlane(points, 200, 0.025);
      const floorPoints = groundResult.inliers;
      const remainingPoints = groundResult.outliers;

      const ceilingResult = this.findCeilingPlane(remainingPoints);
      const wallPlanes = this.segmentWallPlanes(remainingPoints, groundResult.plane.normal);
      const walls = this.extractWallSegments(wallPlanes, floorPoints, ceilingResult.height);

      const floorBoundary = this.computeFloorBoundary(floorPoints);
      const floor = {
        center: groundResult.plane.center,
        normal: groundResult.plane.normal,
        area: this.computePolygonArea(floorBoundary),
        boundary: floorBoundary,
      };

      const ceiling = ceilingResult.found ? {
        center: ceilingResult.center,
        normal: v3(0, -1, 0),
        height: ceilingResult.height,
        boundary: floorBoundary.map(p => ({ x: p.x, y: ceilingResult.height, z: p.z })),
      } : undefined;

      const corners = this.findWallIntersections(walls);
      const enclosed = walls.length >= 3 && this.isEnclosed(walls);

      return {
        walls,
        floor,
        ceiling,
        corners,
        enclosed,
        areaSqM: floor.area,
        perimeterM: this.computePerimeter(floorBoundary),
      };
    }

    static findCeilingPlane(points) {
      if (!points || points.length === 0) return { found: false, height: 0, center: v3(0, 0, 0) };
      const yValues = points.map(p => (p.position || p).y);
      const maxY = Math.max(...yValues);
      const minY = Math.min(...yValues);
      const ceilingThreshold = maxY - (maxY - minY) * 0.15;
      const ceilingPoints = points.filter(p => (p.position || p).y > ceilingThreshold);
      if (ceilingPoints.length < 50) return { found: false, height: maxY, center: v3(0, maxY, 0) };
      const center = PointCloudProcessor.centroid(ceilingPoints.map(p => (p.position || p)));
      return { found: true, height: center.y, center };
    }

    static segmentWallPlanes(points, floorNormal) {
      const wallCandidates = [];
      let remaining = points.slice();
      for (let i = 0; i < 8 && remaining.length > 100; i++) {
        const result = PointCloudProcessor.segmentGroundPlane(remaining, 100, 0.03);
        const normal = result.plane.normal;
        const dot = Math.abs(this.dot(normal, floorNormal));
        if (dot < 0.3 && result.inliers.length > 100) {
          wallCandidates.push({ points: result.inliers, normal });
        }
        remaining = result.outliers;
      }
      return wallCandidates;
    }

    static extractWallSegments(wallPlanes, floorPoints, ceilingHeight) {
      const segments = [];
      for (let i = 0; i < wallPlanes.length; i++) {
        const plane = wallPlanes[i];
        const projected = plane.points.map(p => this.projectToHorizontal((p.position || p)));
        const { start, end } = this.findWallLine(projected);
        const height = ceilingHeight - Math.min(...plane.points.map(p => (p.position || p).y));
        segments.push({
          id: "wall_" + i,
          start: { x: start.x, y: 0, z: start.y },
          end: { x: end.x, y: 0, z: end.y },
          height: height,
          thickness: 0.15,
          normal: plane.normal,
          hasWindow: false,
          hasDoor: false,
          openings: [],
          planeId: "plane_" + i,
        });
      }
      return segments;
    }

    static findWallLine(points) {
      let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
      for (const p of points) {
        minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x);
        minZ = Math.min(minZ, p.z); maxZ = Math.max(maxZ, p.z);
      }
      const dx = maxX - minX;
      const dz = maxZ - minZ;
      if (dx > dz) {
        return { start: { x: minX, y: (minZ + maxZ) / 2 }, end: { x: maxX, y: (minZ + maxZ) / 2 } };
      }
      return { start: { x: (minX + maxX) / 2, y: minZ }, end: { x: (minX + maxX) / 2, y: maxZ } };
    }

    static computeFloorBoundary(floorPoints) {
      const projected = floorPoints.map(p => ({ x: (p.position || p).x, z: (p.position || p).z }));
      return this.convexHull(projected).map(p => ({ x: p.x, y: 0, z: p.z }));
    }

    static convexHull(points) {
      if (points.length < 3) return points.slice();
      const sorted = points.slice().sort((a, b) => a.x === b.x ? a.z - b.z : a.x - b.x);
      const cross = (o, a, b) => (a.x - o.x) * (b.z - o.z) - (a.z - o.z) * (b.x - o.x);
      const lower = [];
      for (const p of sorted) {
        while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], p) <= 0) lower.pop();
        lower.push(p);
      }
      const upper = [];
      for (let i = sorted.length - 1; i >= 0; i--) {
        const p = sorted[i];
        while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], p) <= 0) upper.pop();
        upper.push(p);
      }
      lower.pop();
      upper.pop();
      return [...lower, ...upper];
    }

    static findWallIntersections(walls) {
      const corners = [];
      for (let i = 0; i < walls.length; i++) {
        for (let j = i + 1; j < walls.length; j++) {
          const intersection = this.lineIntersection(
            { x: walls[i].start.x, z: walls[i].start.z },
            { x: walls[i].end.x, z: walls[i].end.z },
            { x: walls[j].start.x, z: walls[j].start.z },
            { x: walls[j].end.x, z: walls[j].end.z }
          );
          if (intersection) corners.push({ x: intersection.x, y: 0, z: intersection.z });
        }
      }
      return corners;
    }

    static lineIntersection(p1, p2, p3, p4) {
      const denom = (p1.x - p2.x) * (p3.z - p4.z) - (p1.z - p2.z) * (p3.x - p4.x);
      if (Math.abs(denom) < 1e-6) return null;
      const t = ((p1.x - p3.x) * (p3.z - p4.z) - (p1.z - p3.z) * (p3.x - p4.x)) / denom;
      return { x: p1.x + t * (p2.x - p1.x), z: p1.z + t * (p2.z - p1.z) };
    }

    static isEnclosed(walls) { return walls.length >= 3; }

    static computePolygonArea(points) {
      if (points.length < 3) return 0;
      let area = 0;
      for (let i = 0; i < points.length; i++) {
        const j = (i + 1) % points.length;
        area += points[i].x * points[j].z;
        area -= points[j].x * points[i].z;
      }
      return Math.abs(area) / 2;
    }

    static computePerimeter(points) {
      let perimeter = 0;
      for (let i = 0; i < points.length; i++) {
        const j = (i + 1) % points.length;
        perimeter += Math.sqrt((points[j].x - points[i].x) ** 2 + (points[j].z - points[i].z) ** 2);
      }
      return perimeter;
    }

    static projectToHorizontal(v) { return { x: v.x, z: v.z }; }

    static dot(a, b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
  }

  window.LidarProcessing = {
    PointCloudProcessor: PointCloudProcessor,
    RoomAnalyzer: RoomAnalyzer,
    version: "1.0.0",
  };
})();
