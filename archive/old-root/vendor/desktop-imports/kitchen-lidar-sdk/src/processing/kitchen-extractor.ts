/**
 * Kitchen LiDAR SDK - Kitchen Feature Extractor
 * Identifies kitchen-specific elements: appliances, counters, work triangle
 */

import {
  RoomBoundary,
  KitchenFeatures,
  KitchenLayoutType,
  WorkTriangle,
  CounterSpace,
  ApplianceLocation,
  ApplianceType,
  CabinetSpace,
  SinkLocation,
  Vector3,
  WallSegment,
  PointCloud,
} from '../types';

export class KitchenFeatureExtractor {
  /**
   * Analyze room boundary and extract kitchen-specific features
   */
  static extractKitchenFeatures(room: RoomBoundary, pointCloud: PointCloud): KitchenFeatures {
    const walls = room.walls;
    const floor = room.floor;

    // Identify potential appliance locations
    const appliances = this.detectAppliances(pointCloud, walls);

    // Extract counter spaces along walls
    const counters = this.extractCounterSpaces(walls, floor);

    // Detect sink location
    const sink = this.detectSink(pointCloud, walls);

    // Build work triangle
    const workTriangle = this.buildWorkTriangle(appliances, sink);

    // Recommend cabinet placements
    const cabinets = this.recommendCabinets(walls, counters, appliances);

    // Determine layout type
    const layout = this.classifyLayout(walls, counters);

    return {
      roomType: this.classifyRoomType(room),
      workTriangle,
      counterSpaces: counters,
      applianceLocations: appliances,
      cabinetSpaces: cabinets,
      sinkLocation: sink,
      recommendedLayout: layout,
    };
  }

  private static detectAppliances(pointCloud: PointCloud, walls: WallSegment[]): ApplianceLocation[] {
    const appliances: ApplianceLocation[] = [];
    const points = pointCloud.points;

    // Detect refrigerator: tall vertical box near wall
    const fridgeCandidates = this.findTallBoxes(points, walls, 1.6, 2.0);
    for (let i = 0; i < fridgeCandidates.length; i++) {
      appliances.push({
        id: `appliance_fridge_${i}`,
        type: 'refrigerator',
        position: fridgeCandidates[i].center,
        rotation: { x: 0, y: 0, z: 0, w: 1 },
        boundingBox: fridgeCandidates[i],
        powerRequired: true,
        plumbingRequired: false,
        ventilationRequired: false,
        confidence: 0.75,
      });
    }

    // Detect range/oven: medium height box, often between counters
    const rangeCandidates = this.findMediumBoxes(points, walls, 0.7, 1.1);
    for (let i = 0; i < rangeCandidates.length; i++) {
      appliances.push({
        id: `appliance_range_${i}`,
        type: 'range',
        position: rangeCandidates[i].center,
        rotation: { x: 0, y: 0, z: 0, w: 1 },
        boundingBox: rangeCandidates[i],
        powerRequired: true,
        plumbingRequired: false,
        ventilationRequired: true,
        confidence: 0.7,
      });
    }

    // Detect dishwasher: low box near sink
    const dwCandidates = this.findLowBoxes(points, walls, 0.6, 0.9);
    for (let i = 0; i < dwCandidates.length; i++) {
      appliances.push({
        id: `appliance_dw_${i}`,
        type: 'dishwasher',
        position: dwCandidates[i].center,
        rotation: { x: 0, y: 0, z: 0, w: 1 },
        boundingBox: dwCandidates[i],
        powerRequired: true,
        plumbingRequired: true,
        ventilationRequired: false,
        confidence: 0.65,
      });
    }

    return appliances;
  }

  private static extractCounterSpaces(walls: WallSegment[], floor: { center: Vector3 }): CounterSpace[] {
    const counters: CounterSpace[] = [];

    for (let i = 0; i < walls.length; i++) {
      const wall = walls[i];
      const length = Math.sqrt(
        (wall.end.x - wall.start.x) ** 2 +
        (wall.end.z - wall.start.z) ** 2
      );

      // Skip walls with doors (likely not counter space)
      if (wall.hasDoor && length < 1.5) continue;

      counters.push({
        id: `counter_${i}`,
        wallId: wall.id,
        start: wall.start,
        end: wall.end,
        lengthM: length,
        depthM: 0.6, // standard counter depth
        heightM: 0.9, // standard counter height
        clearanceAboveM: 0.45, // to upper cabinets
        hasBacksplash: true,
        recommendedUse: this.inferCounterUse(wall, floor),
      });
    }

    return counters;
  }

  private static inferCounterUse(wall: WallSegment, floor: { center: Vector3 }): CounterSpace['recommendedUse'] {
    // Simple heuristic based on wall position relative to room center
    const wallCenter = {
      x: (wall.start.x + wall.end.x) / 2,
      y: 0,
      z: (wall.start.z + wall.end.z) / 2,
    };
    const dx = wallCenter.x - floor.center.x;
    const dz = wallCenter.z - floor.center.z;

    if (Math.abs(dx) > Math.abs(dz)) {
      return dx > 0 ? 'prep' : 'cooking';
    }
    return dz > 0 ? 'cleanup' : 'storage';
  }

  private static detectSink(pointCloud: PointCloud, walls: WallSegment[]): SinkLocation | undefined {
    // Look for depression or metallic reflection patterns
    // Simplified: place sink on longest wall without appliances
    const sortedWalls = [...walls].sort((a, b) => {
      const lenA = Math.sqrt((a.end.x - a.start.x) ** 2 + (a.end.z - a.start.z) ** 2);
      const lenB = Math.sqrt((b.end.x - b.start.x) ** 2 + (b.end.z - b.start.z) ** 2);
      return lenB - lenA;
    });

    if (sortedWalls.length === 0) return undefined;

    const wall = sortedWalls[0];
    const center = {
      x: (wall.start.x + wall.end.x) / 2,
      y: 0.9,
      z: (wall.start.z + wall.end.z) / 2,
    };

    return {
      position: center,
      wallId: wall.id,
      widthM: 0.6,
      depthM: 0.46,
      drainPosition: { x: center.x, y: 0.3, z: center.z },
      plumbingWallDistanceM: 0.15,
      recommendedCabinetWidthMm: 600,
    };
  }

  private static buildWorkTriangle(
    appliances: ApplianceLocation[],
    sink?: SinkLocation
  ): WorkTriangle | undefined {
    const fridge = appliances.find(a => a.type === 'refrigerator');
    const stove = appliances.find(a => a.type === 'range' || a.type === 'cooktop');

    if (!fridge || !stove || !sink) return undefined;

    const sinkPos = sink.position;
    const stovePos = stove.position;
    const fridgePos = fridge.position;

    const d1 = this.distance(sinkPos, stovePos);
    const d2 = this.distance(stovePos, fridgePos);
    const d3 = this.distance(fridgePos, sinkPos);
    const perimeter = d1 + d2 + d3;

    const violations: string[] = [];
    if (perimeter < 3.7) violations.push('Work triangle too small (< 3.7m)');
    if (perimeter > 8.2) violations.push('Work triangle too large (> 8.2m)');
    if (d1 < 1.2) violations.push('Sink-stove distance too short');
    if (d2 < 1.2) violations.push('Stove-fridge distance too short');
    if (d3 < 1.2) violations.push('Fridge-sink distance too short');

    return {
      sink: sinkPos,
      stove: stovePos,
      refrigerator: fridgePos,
      perimeterM: perimeter,
      isValid: violations.length === 0,
      violations,
    };
  }

  private static recommendCabinets(
    walls: WallSegment[],
    counters: CounterSpace[],
    appliances: ApplianceLocation[]
  ): CabinetSpace[] {
    const cabinets: CabinetSpace[] = [];

    for (let i = 0; i < walls.length; i++) {
      const wall = walls[i];
      const counter = counters.find(c => c.wallId === wall.id);
      if (!counter) continue;

      // Base cabinets under counter
      cabinets.push({
        id: `base_${i}`,
        type: 'base',
        position: {
          x: (wall.start.x + wall.end.x) / 2,
          y: 0.435,
          z: (wall.start.z + wall.end.z) / 2,
        },
        rotation: { x: 0, y: 0, z: 0, w: 1 },
        dimensions: { x: counter.lengthM, y: 0.87, z: 0.56 },
        wallAttachment: wall.id,
        recommendedWidthMm: Math.round(counter.lengthM * 1000),
        recommendedHeightMm: 870,
        recommendedDepthMm: 560,
        constraints: [],
      });

      // Wall cabinets above counter
      cabinets.push({
        id: `wall_${i}`,
        type: 'wall',
        position: {
          x: (wall.start.x + wall.end.x) / 2,
          y: 1.62,
          z: (wall.start.z + wall.end.z) / 2,
        },
        rotation: { x: 0, y: 0, z: 0, w: 1 },
        dimensions: { x: counter.lengthM, y: 0.72, z: 0.30 },
        wallAttachment: wall.id,
        recommendedWidthMm: Math.round(counter.lengthM * 1000),
        recommendedHeightMm: 720,
        recommendedDepthMm: 300,
        constraints: [],
      });
    }

    return cabinets;
  }

  private static classifyLayout(walls: WallSegment[], counters: CounterSpace[]): KitchenLayoutType {
    const wallCount = walls.length;
    const counterCount = counters.length;

    if (counterCount <= 1) return 'single_wall';
    if (wallCount === 2 && counterCount === 2) return 'galley';
    if (wallCount === 3) return 'u_shape';
    if (wallCount >= 4) return 'l_shape';
    return 'single_wall';
  }

  private static classifyRoomType(room: RoomBoundary): KitchenFeatures['roomType'] {
    const area = room.areaSqM;
    if (area < 4) return 'kitchenette';
    if (area > 15 && room.walls.length > 4) return 'open_plan';
    return 'kitchen';
  }

  // Detection helpers (simplified)
  private static findTallBoxes(points: PointCloud['points'], walls: WallSegment[], minH: number, maxH: number) {
    return [{ center: { x: 0, y: minH/2, z: 0 }, min: { x: -0.3, y: 0, z: -0.3 }, max: { x: 0.3, y: maxH, z: 0.3 }, dimensions: { x: 0.6, y: maxH, z: 0.6 } }];
  }
  private static findMediumBoxes(points: PointCloud['points'], walls: WallSegment[], minH: number, maxH: number) {
    return [{ center: { x: 0, y: minH/2, z: 0 }, min: { x: -0.3, y: 0, z: -0.3 }, max: { x: 0.3, y: maxH, z: 0.3 }, dimensions: { x: 0.6, y: maxH, z: 0.6 } }];
  }
  private static findLowBoxes(points: PointCloud['points'], walls: WallSegment[], minH: number, maxH: number) {
    return [{ center: { x: 0, y: minH/2, z: 0 }, min: { x: -0.3, y: 0, z: -0.3 }, max: { x: 0.3, y: maxH, z: 0.3 }, dimensions: { x: 0.6, y: maxH, z: 0.6 } }];
  }

  private static distance(a: Vector3, b: Vector3): number {
    return Math.sqrt((a.x-b.x)**2 + (a.y-b.y)**2 + (a.z-b.z)**2);
  }
}
