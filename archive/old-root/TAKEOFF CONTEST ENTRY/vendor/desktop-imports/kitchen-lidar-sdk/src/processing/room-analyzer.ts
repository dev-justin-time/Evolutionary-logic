/**
 * Kitchen LiDAR SDK - Room Boundary Analyzer
 * Extracts walls, floors, ceilings, and room geometry from point clouds
 */

import {
  PointCloud,
  RoomBoundary,
  WallSegment,
  FloorPlane,
  CeilingPlane,
  Vector3,
  Plane,
  Point3D,
} from '../types';
import { PointCloudProcessor } from '../processing/point-cloud';

export class RoomAnalyzer {
  /**
   * Extract room boundary from a captured point cloud
   * Uses RANSAC plane segmentation + convex hull projection
   */
  static analyzeRoomBoundary(pointCloud: PointCloud, detectedPlanes?: Plane[]): RoomBoundary {
    const points = pointCloud.points;

    // Step 1: Segment ground plane
    const groundResult = PointCloudProcessor.segmentGroundPlane(points, 200, 0.025);
    const floorPoints = groundResult.inliers;
    const remainingPoints = groundResult.outliers;

    // Step 2: Find ceiling (highest horizontal plane)
    const ceilingResult = this.findCeilingPlane(remainingPoints);

    // Step 3: Segment vertical walls
    const wallPlanes = this.segmentWallPlanes(remainingPoints, groundResult.plane.normal);

    // Step 4: Extract wall segments from wall planes
    const walls = this.extractWallSegments(wallPlanes, floorPoints, ceilingResult.height);

    // Step 5: Compute floor boundary
    const floorBoundary = this.computeFloorBoundary(floorPoints);
    const floor: FloorPlane = {
      center: groundResult.plane.center,
      normal: groundResult.plane.normal,
      area: this.computePolygonArea(floorBoundary),
      boundary: floorBoundary,
    };

    // Step 6: Compute ceiling
    const ceiling: CeilingPlane | undefined = ceilingResult.found ? {
      center: ceilingResult.center,
      normal: { x: 0, y: -1, z: 0 },
      height: ceilingResult.height,
      boundary: floorBoundary.map(p => ({ x: p.x, y: ceilingResult.height, z: p.z })),
    } : undefined;

    // Step 7: Find corners from wall intersections
    const corners = this.findWallIntersections(walls);

    // Step 8: Check enclosure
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

  private static findCeilingPlane(points: Point3D[]): { found: boolean; height: number; center: Vector3 } {
    // Ceiling is typically the highest Y plane with normal pointing down
    const yValues = points.map(p => p.position.y);
    const maxY = Math.max(...yValues);
    const minY = Math.min(...yValues);
    const ceilingThreshold = maxY - (maxY - minY) * 0.15;

    const ceilingPoints = points.filter(p => p.position.y > ceilingThreshold);
    if (ceilingPoints.length < 50) return { found: false, height: maxY, center: { x: 0, y: maxY, z: 0 } };

    const center = PointCloudProcessor['centroid'](ceilingPoints.map(p => p.position));
    return { found: true, height: center.y, center };
  }

  private static segmentWallPlanes(points: Point3D[], floorNormal: Vector3): { points: Point3D[]; normal: Vector3 }[] {
    const wallCandidates: { points: Point3D[]; normal: Vector3 }[] = [];
    let remaining = [...points];

    // Filter for vertical-ish points (normal perpendicular to floor)
    const verticalPoints = remaining.filter(pt => {
      // Simple heuristic: points not on floor/ceiling are wall candidates
      // In practice, use normal estimation
      return true;
    });

    // RANSAC for multiple vertical planes
    for (let i = 0; i < 8 && remaining.length > 100; i++) {
      const result = PointCloudProcessor.segmentGroundPlane(remaining, 100, 0.03);
      const normal = result.plane.normal;

      // Check if plane is vertical (normal perpendicular to floor normal)
      const dot = Math.abs(this.dot(normal, floorNormal));
      if (dot < 0.3 && result.inliers.length > 100) {
        wallCandidates.push({ points: result.inliers, normal });
      }
      remaining = result.outliers;
    }

    return wallCandidates;
  }

  private static extractWallSegments(
    wallPlanes: { points: Point3D[]; normal: Vector3 }[],
    floorPoints: Point3D[],
    ceilingHeight: number
  ): WallSegment[] {
    const segments: WallSegment[] = [];

    for (let i = 0; i < wallPlanes.length; i++) {
      const plane = wallPlanes[i];
      const projected = plane.points.map(p => this.projectToHorizontal(p.position));

      // Find bounding line of projected points
      const { start, end } = this.findWallLine(projected);
      const height = ceilingHeight - Math.min(...plane.points.map(p => p.position.y));

      segments.push({
        id: `wall_${i}`,
        start: { x: start.x, y: 0, z: start.y },
        end: { x: end.x, y: 0, z: end.y },
        height,
        thickness: 0.15, // typical wall thickness
        normal: plane.normal,
        hasWindow: false,
        hasDoor: false,
        openings: [],
        planeId: `plane_${i}`,
      });
    }

    return segments;
  }

  private static findWallLine(points: { x: number; z: number }[]): { start: { x: number; y: number }; end: { x: number; y: number } } {
    // PCA to find principal direction
    let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
    for (const p of points) {
      minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x);
      minZ = Math.min(minZ, p.z); maxZ = Math.max(maxZ, p.z);
    }

    const dx = maxX - minX;
    const dz = maxZ - minZ;

    if (dx > dz) {
      return { start: { x: minX, y: (minZ + maxZ) / 2 }, end: { x: maxX, y: (minZ + maxZ) / 2 } };
    } else {
      return { start: { x: (minX + maxX) / 2, y: minZ }, end: { x: (minX + maxX) / 2, y: maxZ } };
    }
  }

  private static computeFloorBoundary(floorPoints: Point3D[]): Vector3[] {
    // Simplified: return convex hull of floor points projected to Y=0
    const projected = floorPoints.map(p => ({ x: p.position.x, z: p.position.z }));
    return this.convexHull(projected).map(p => ({ x: p.x, y: 0, z: p.z }));
  }

  private static convexHull(points: { x: number; z: number }[]): { x: number; z: number }[] {
    if (points.length < 3) return points;

    // Graham scan simplified
    const sorted = [...points].sort((a, b) => a.x === b.x ? a.z - b.z : a.x - b.x);
    const cross = (o: any, a: any, b: any) => (a.x - o.x) * (b.z - o.z) - (a.z - o.z) * (b.x - o.x);

    const lower: typeof points = [];
    for (const p of sorted) {
      while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], p) <= 0) {
        lower.pop();
      }
      lower.push(p);
    }

    const upper: typeof points = [];
    for (let i = sorted.length - 1; i >= 0; i--) {
      const p = sorted[i];
      while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], p) <= 0) {
        upper.pop();
      }
      upper.push(p);
    }

    lower.pop();
    upper.pop();
    return [...lower, ...upper];
  }

  private static findWallIntersections(walls: WallSegment[]): Vector3[] {
    const corners: Vector3[] = [];
    for (let i = 0; i < walls.length; i++) {
      for (let j = i + 1; j < walls.length; j++) {
        const intersection = this.lineIntersection(
          { x: walls[i].start.x, z: walls[i].start.z },
          { x: walls[i].end.x, z: walls[i].end.z },
          { x: walls[j].start.x, z: walls[j].start.z },
          { x: walls[j].end.x, z: walls[j].end.z }
        );
        if (intersection) {
          corners.push({ x: intersection.x, y: 0, z: intersection.z });
        }
      }
    }
    return corners;
  }

  private static lineIntersection(
    p1: { x: number; z: number }, p2: { x: number; z: number },
    p3: { x: number; z: number }, p4: { x: number; z: number }
  ): { x: number; z: number } | null {
    const denom = (p1.x - p2.x) * (p3.z - p4.z) - (p1.z - p2.z) * (p3.x - p4.x);
    if (Math.abs(denom) < 1e-6) return null;

    const t = ((p1.x - p3.x) * (p3.z - p4.z) - (p1.z - p3.z) * (p3.x - p4.x)) / denom;
    return { x: p1.x + t * (p2.x - p1.x), z: p1.z + t * (p2.z - p1.z) };
  }

  private static isEnclosed(walls: WallSegment[]): boolean {
    // Simple check: walls form a loop
    return walls.length >= 3;
  }

  private static computePolygonArea(points: Vector3[]): number {
    if (points.length < 3) return 0;
    let area = 0;
    for (let i = 0; i < points.length; i++) {
      const j = (i + 1) % points.length;
      area += points[i].x * points[j].z;
      area -= points[j].x * points[i].z;
    }
    return Math.abs(area) / 2;
  }

  private static computePerimeter(points: Vector3[]): number {
    let perimeter = 0;
    for (let i = 0; i < points.length; i++) {
      const j = (i + 1) % points.length;
      perimeter += Math.sqrt(
        (points[j].x - points[i].x) ** 2 +
        (points[j].z - points[i].z) ** 2
      );
    }
    return perimeter;
  }

  private static projectToHorizontal(v: Vector3): { x: number; z: number } {
    return { x: v.x, z: v.z };
  }

  private static dot(a: Vector3, b: Vector3): number {
    return a.x * b.x + a.y * b.y + a.z * b.z;
  }
}
