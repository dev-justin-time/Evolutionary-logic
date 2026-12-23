/**
 * Kitchen LiDAR SDK - Native Bridge
 * Cross-platform abstraction over iOS (ARKit/RoomPlan) and Android (ARCore)
 */

import {
  ScanConfig,
  ScanProgress,
  RoomCaptureSession,
  PointCloud,
  ScanError,
  RoomBoundary,
  KitchenFeatures,
  Measurement,
  ExportFormat,
  Vector3,
} from '../types';

export interface NativeBridge {
  initialize(config: ScanConfig): Promise<void>;
  startScan(): Promise<string>; // returns sessionId
  pauseScan(): Promise<void>;
  resumeScan(): Promise<void>;
  stopScan(): Promise<RoomCaptureSession>;
  getProgress(sessionId: string): Promise<ScanProgress>;
  getPointCloud(sessionId: string): Promise<PointCloud>;
  getRoomBoundary(sessionId: string): Promise<RoomBoundary>;
  getKitchenFeatures(sessionId: string): Promise<KitchenFeatures>;
  addMeasurement(start: Vector3, end: Vector3): Promise<Measurement>;
  exportSession(sessionId: string, format: ExportFormat, path: string): Promise<string>;
  releaseSession(sessionId: string): Promise<void>;
  isLidarAvailable(): Promise<boolean>;
  isARCoreAvailable(): Promise<boolean>;
  requestCameraPermission(): Promise<boolean>;
}

// Event emitter for real-time scan updates
export type ScanEventType =
  | 'onProgress'
  | 'onPointCloudUpdate'
  | 'onPlaneDetected'
  | 'onRoomBoundaryUpdate'
  | 'onKitchenFeaturesDetected'
  | 'onError'
  | 'onComplete';

export interface ScanEventPayload {
  sessionId: string;
  type: ScanEventType;
  payload: unknown;
}

export class ScanEventEmitter {
  private listeners: Map<ScanEventType, Set<(payload: ScanEventPayload) => void>> = new Map();

  on(event: ScanEventType, callback: (payload: ScanEventPayload) => void): () => void {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, new Set());
    }
    this.listeners.get(event)!.add(callback);
    return () => this.listeners.get(event)?.delete(callback);
  }

  emit(event: ScanEventType, payload: ScanEventPayload): void {
    this.listeners.get(event)?.forEach(cb => {
      try { cb(payload); } catch (e) { console.error('Scan event handler error:', e); }
    });
  }

  removeAllListeners(): void {
    this.listeners.clear();
  }
}

// Platform detection
export const Platform = {
  isIOS: typeof navigator !== 'undefined' && /iPad|iPhone|iPod/.test(navigator.userAgent),
  isAndroid: typeof navigator !== 'undefined' && /Android/.test(navigator.userAgent),
  isWeb: typeof window !== 'undefined' && !(/iPad|iPhone|iPod|Android/.test(navigator.userAgent)),
};
