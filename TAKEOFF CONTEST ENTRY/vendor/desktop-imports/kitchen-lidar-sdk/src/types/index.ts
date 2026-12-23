/**
 * Kitchen LiDAR SDK - Core Type Definitions
 * Cross-platform types for point cloud, room geometry, and kitchen features
 */

export interface Vector3 {
  x: number;
  y: number;
  z: number;
}

export interface Quaternion {
  x: number;
  y: number;
  z: number;
  w: number;
}

export interface BoundingBox {
  min: Vector3;
  max: Vector3;
  center: Vector3;
  dimensions: Vector3; // width, height, depth in meters
}

export interface Point3D {
  position: Vector3;
  color?: { r: number; g: number; b: number; a: number };
  confidence?: number; // 0-1
  timestamp?: number;
}

export interface PointCloud {
  id: string;
  points: Point3D[];
  boundingBox: BoundingBox;
  pointCount: number;
  capturedAt: number;
  deviceInfo: DeviceInfo;
}

export interface DeviceInfo {
  model: string;
  hasLidar: boolean;
  osVersion: string;
  appVersion: string;
}

export interface Plane {
  id: string;
  normal: Vector3;
  center: Vector3;
  extent: { width: number; height: number };
  boundary: Vector3[];
  classification: PlaneClassification;
  confidence: number;
}

export type PlaneClassification =
  | 'wall'
  | 'floor'
  | 'ceiling'
  | 'table'
  | 'seat'
  | 'window'
  | 'door'
  | 'unknown';

export interface RoomCaptureSession {
  id: string;
  status: CaptureStatus;
  startTime: number;
  endTime?: number;
  pointClouds: PointCloud[];
  planes: Plane[];
  meshes: Mesh[];
  roomBoundary?: RoomBoundary;
  kitchenFeatures?: KitchenFeatures;
}

export type CaptureStatus =
  | 'idle'
  | 'initializing'
  | 'scanning'
  | 'processing'
  | 'completed'
  | 'error';

export interface Mesh {
  id: string;
  vertices: Vector3[];
  normals: Vector3[];
  uvs?: Vector3[];
  indices: number[];
  material?: MeshMaterial;
}

export interface MeshMaterial {
  color?: { r: number; g: number; b: number; a: number };
  textureUri?: string;
  metallic?: number;
  roughness?: number;
}

export interface RoomBoundary {
  walls: WallSegment[];
  floor: FloorPlane;
  ceiling?: CeilingPlane;
  corners: Vector3[];
  enclosed: boolean;
  areaSqM: number;
  perimeterM: number;
}

export interface WallSegment {
  id: string;
  start: Vector3;
  end: Vector3;
  height: number;
  thickness: number;
  normal: Vector3;
  hasWindow: boolean;
  hasDoor: boolean;
  openings: WallOpening[];
  planeId: string;
}

export interface WallOpening {
  type: 'door' | 'window' | 'archway';
  position: Vector3;
  width: number;
  height: number;
  bottomElevation: number;
}

export interface FloorPlane {
  center: Vector3;
  normal: Vector3;
  area: number;
  boundary: Vector3[];
}

export interface CeilingPlane {
  center: Vector3;
  normal: Vector3;
  height: number;
  boundary: Vector3[];
}

// ============================================================
// KITCHEN-SPECIFIC TYPES
// ============================================================

export interface KitchenFeatures {
  roomType: 'kitchen' | 'kitchenette' | 'open_plan';
  workTriangle?: WorkTriangle;
  counterSpaces: CounterSpace[];
  applianceLocations: ApplianceLocation[];
  cabinetSpaces: CabinetSpace[];
  sinkLocation?: SinkLocation;
  recommendedLayout?: KitchenLayoutType;
}

export type KitchenLayoutType =
  | 'galley'
  | 'l_shape'
  | 'u_shape'
  | 'single_wall'
  | 'island'
  | 'peninsula'
  | 'g_shape';

export interface WorkTriangle {
  sink: Vector3;
  stove: Vector3;
  refrigerator: Vector3;
  perimeterM: number;
  isValid: boolean; // 3.7m - 8.2m per NKBA
  violations: string[];
}

export interface CounterSpace {
  id: string;
  wallId: string;
  start: Vector3;
  end: Vector3;
  lengthM: number;
  depthM: number;
  heightM: number;
  clearanceAboveM: number;
  hasBacksplash: boolean;
  recommendedUse: 'prep' | 'cooking' | 'cleanup' | 'storage' | 'serving';
}

export interface ApplianceLocation {
  id: string;
  type: ApplianceType;
  position: Vector3;
  rotation: Quaternion;
  boundingBox: BoundingBox;
  powerRequired: boolean;
  plumbingRequired: boolean;
  ventilationRequired: boolean;
  confidence: number;
}

export type ApplianceType =
  | 'refrigerator'
  | 'range'
  | 'oven'
  | 'microwave'
  | 'dishwasher'
  | 'sink'
  | 'cooktop'
  | 'range_hood'
  | 'wine_cooler'
  | 'trash_compactor'
  | 'unknown';

export interface CabinetSpace {
  id: string;
  type: 'base' | 'wall' | 'tall' | 'drawer_bank' | 'corner' | 'pantry';
  position: Vector3;
  rotation: Quaternion;
  dimensions: Vector3; // w, h, d in meters
  wallAttachment?: string; // wallId
  recommendedWidthMm: number;
  recommendedHeightMm: number;
  recommendedDepthMm: number;
  doorStyle?: string;
  constraints: CabinetConstraint[];
}

export interface CabinetConstraint {
  type: 'plumbing' | 'electrical' | 'ventilation' | 'appliance' | 'clearance';
  description: string;
  minimumClearanceMm?: number;
}

export interface SinkLocation {
  position: Vector3;
  wallId: string;
  widthM: number;
  depthM: number;
  drainPosition: Vector3;
  plumbingWallDistanceM: number;
  recommendedCabinetWidthMm: number;
}

// ============================================================
// SCAN CONFIGURATION
// ============================================================

export interface ScanConfig {
  captureMode: 'lidar' | 'photogrammetry' | 'hybrid';
  pointCloudDensity: 'low' | 'medium' | 'high' | 'ultra';
  meshResolution: 'low' | 'medium' | 'high';
  enableRoomPlan: boolean;
  enableObjectDetection: boolean;
  enableMeasurement: boolean;
  autoStopOnCompletion: boolean;
  minScanDurationMs: number;
  maxScanDurationMs: number;
  exportFormats: ExportFormat[];
}

export type ExportFormat =
  | 'usdz'
  | 'obj'
  | 'ply'
  | 'e57'
  | 'las'
  | 'json'
  | 'ifc'
  | 'dwg';

export interface ScanProgress {
  status: CaptureStatus;
  progressPercent: number;
  pointsCaptured: number;
  planesDetected: number;
  areaCoveredSqM: number;
  message: string;
  estimatedTimeRemainingSec?: number;
}

export interface Measurement {
  id: string;
  type: 'linear' | 'area' | 'volume' | 'angle';
  value: number;
  unit: 'm' | 'cm' | 'mm' | 'sq_m' | 'cu_m';
  startPoint?: Vector3;
  endPoint?: Vector3;
  planeId?: string;
  confidence: number;
  rawPoints?: Point3D[];
}

export interface ScanError {
  code: string;
  message: string;
  recoverable: boolean;
  suggestedAction?: string;
}
