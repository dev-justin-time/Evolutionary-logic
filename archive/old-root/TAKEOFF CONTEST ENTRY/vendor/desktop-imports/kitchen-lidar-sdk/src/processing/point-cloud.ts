/**
 * Kitchen LiDAR SDK - Point Cloud Processing Utilities
 * Pure TypeScript implementations for web fallback and post-processing
 */

import { Point3D, Vector3, PointCloud, BoundingBox, Mesh } from '../types';

export class PointCloudProcessor {
  /**
   * Downsample a point cloud using voxel grid filtering
   */
  static voxelGridFilter(points: Point3D[], voxelSizeM: number = 0.01): Point3D[] {
    const voxelMap = new Map<string, Point3D>();

    for (const pt of points) {
      const vx = Math.floor(pt.position.x / voxelSizeM);
      const vy = Math.floor(pt.position.y / voxelSizeM);
      const vz = Math.floor(pt.position.z / voxelSizeM);
      const key = `${vx},${vy},${vz}`;

      if (!voxelMap.has(key)) {
        voxelMap.set(key, pt);
      }
    }

    return Array.from(voxelMap.values());
  }

  /**
   * Remove statistical outliers using distance to k-nearest neighbors
   */
  static removeOutliers(points: Point3D[], k: number = 10, stdDevMul: number = 2.0): Point3D[] {
    if (points.length < k + 1) return points;

    const meanDistances: number[] = [];

    for (let i = 0; i < points.length; i++) {
      const distances: number[] = [];
      for (let j = 0; j < points.length; j++) {
        if (i !== j) {
          distances.push(this.distance(points[i].position, points[j].position));
        }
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

  /**
   * Estimate normals for each point using PCA on local neighborhood
   */
  static estimateNormals(points: Point3D[], k: number = 15): { point: Point3D; normal: Vector3 }[] {
    const result: { point: Point3D; normal: Vector3 }[] = [];

    for (let i = 0; i < points.length; i++) {
      const pt = points[i];
      // Find k nearest neighbors
      const neighbors = points
        .map((p, idx) => ({ idx, dist: this.distance(pt.position, p.position) }))
        .filter(n => n.dist > 0)
        .sort((a, b) => a.dist - b.dist)
        .slice(0, k)
        .map(n => points[n.idx].position);

      if (neighbors.length < 3) {
        result.push({ point: pt, normal: { x: 0, y: 1, z: 0 } });
        continue;
      }

      // Compute covariance matrix
      const centroid = this.centroid(neighbors);
      let covXX = 0, covYY = 0, covZZ = 0, covXY = 0, covXZ = 0, covYZ = 0;

      for (const n of neighbors) {
        const dx = n.x - centroid.x;
        const dy = n.y - centroid.y;
        const dz = n.z - centroid.z;
        covXX += dx * dx; covYY += dy * dy; covZZ += dz * dz;
        covXY += dx * dy; covXZ += dx * dz; covYZ += dy * dz;
      }

      const nCount = neighbors.length;
      covXX /= nCount; covYY /= nCount; covZZ /= nCount;
      covXY /= nCount; covXZ /= nCount; covYZ /= nCount;

      // Simple normal estimation using cross product of two vectors from centroid
      const v1 = this.subtract(neighbors[0], centroid);
      const v2 = this.subtract(neighbors[1], centroid);
      let normal = this.normalize(this.cross(v1, v2));

      // Orient normal upward (positive Y) for floor-like surfaces
      if (normal.y < 0) {
        normal = { x: -normal.x, y: -normal.y, z: -normal.z };
      }

      result.push({ point: pt, normal });
    }

    return result;
  }

  /**
   * Compute axis-aligned bounding box
   */
  static computeBoundingBox(points: Point3D[]): BoundingBox {
    if (points.length === 0) {
      return { min: {x:0,y:0,z:0}, max: {x:0,y:0,z:0}, center: {x:0,y:0,z:0}, dimensions: {x:0,y:0,z:0} };
    }

    let minX = Infinity, minY = Infinity, minZ = Infinity;
    let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;

    for (const pt of points) {
      minX = Math.min(minX, pt.position.x);
      minY = Math.min(minY, pt.position.y);
      minZ = Math.min(minZ, pt.position.z);
      maxX = Math.max(maxX, pt.position.x);
      maxY = Math.max(maxY, pt.position.y);
      maxZ = Math.max(maxZ, pt.position.z);
    }

    return {
      min: { x: minX, y: minY, z: minZ },
      max: { x: maxX, y: maxY, z: maxZ },
      center: { x: (minX + maxX) / 2, y: (minY + maxY) / 2, z: (minZ + maxZ) / 2 },
      dimensions: { x: maxX - minX, y: maxY - minY, z: maxZ - minZ },
    };
  }

  /**
   * Segment ground plane using RANSAC
   */
  static segmentGroundPlane(points: Point3D[], iterations: number = 100, thresholdM: number = 0.02): {
    inliers: Point3D[];
    outliers: Point3D[];
    plane: { normal: Vector3; center: Vector3 };
  } {
    if (points.length < 3) return { inliers: [], outliers: points, plane: { normal: {x:0,y:1,z:0}, center: {x:0,y:0,z:0} } };

    let bestInliers: Point3D[] = [];
    let bestPlane = { normal: { x: 0, y: 1, z: 0 } as Vector3, center: { x: 0, y: 0, z: 0 } as Vector3 };

    for (let i = 0; i < iterations; i++) {
      // Random sample 3 points
      const idx = [0, 1, 2].map(() => Math.floor(Math.random() * points.length));
      const sample = idx.map(j => points[j].position);

      // Compute plane from 3 points
      const v1 = this.subtract(sample[1], sample[0]);
      const v2 = this.subtract(sample[2], sample[0]);
      const normal = this.normalize(this.cross(v1, v2));
      const center = sample[0];

      // Count inliers
      const inliers = points.filter(pt => {
        const d = this.pointPlaneDistance(pt.position, normal, center);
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

  /**
   * Convert point cloud to PLY format string
   */
  static toPLY(points: Point3D[]): string {
    const header = `ply
format ascii 1.0
element vertex ${points.length}
property float x
property float y
property float z
property uchar red
property uchar green
property uchar blue
end_header
`;
    const body = points.map(pt => {
      const r = pt.color ? Math.round(pt.color.r * 255) : 128;
      const g = pt.color ? Math.round(pt.color.g * 255) : 128;
      const b = pt.color ? Math.round(pt.color.b * 255) : 128;
      return `${pt.position.x.toFixed(6)} ${pt.position.y.toFixed(6)} ${pt.position.z.toFixed(6)} ${r} ${g} ${b}`;
    }).join('\n');
    return header + body;
  }

  // Math helpers
  private static distance(a: Vector3, b: Vector3): number {
    return Math.sqrt((a.x-b.x)**2 + (a.y-b.y)**2 + (a.z-b.z)**2);
  }
  private static subtract(a: Vector3, b: Vector3): Vector3 {
    return { x: a.x-b.x, y: a.y-b.y, z: a.z-b.z };
  }
  private static cross(a: Vector3, b: Vector3): Vector3 {
    return { x: a.y*b.z - a.z*b.y, y: a.z*b.x - a.x*b.z, z: a.x*b.y - a.y*b.x };
  }
  private static dot(a: Vector3, b: Vector3): number {
    return a.x*b.x + a.y*b.y + a.z*b.z;
  }
  private static normalize(v: Vector3): Vector3 {
    const len = Math.sqrt(v.x**2 + v.y**2 + v.z**2);
    return len > 0 ? { x: v.x/len, y: v.y/len, z: v.z/len } : { x: 0, y: 1, z: 0 };
  }
  private static centroid(points: Vector3[]): Vector3 {
    const sum = points.reduce((acc, p) => ({ x: acc.x+p.x, y: acc.y+p.y, z: acc.z+p.z }), {x:0,y:0,z:0});
    return { x: sum.x/points.length, y: sum.y/points.length, z: sum.z/points.length };
  }
  private static pointPlaneDistance(point: Vector3, normal: Vector3, planePoint: Vector3): number {
    return this.dot(this.subtract(point, planePoint), normal);
  }
}

/**
 * Poisson surface reconstruction (simplified web fallback)
 * Full implementation requires CGAL or PCL - this is a placeholder
 */
export class SurfaceReconstructor {
  static poissonReconstruct(points: Point3D[], depth: number = 8): Mesh {
    // Placeholder: In production, delegate to native PCL/CGAL
    console.warn('Poisson reconstruction requires native PCL/CGAL. Returning empty mesh.');
    return { id: 'mesh_' + Date.now(), vertices: [], normals: [], indices: [] };
  }
}
