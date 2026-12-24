/**
 * Kitchen LiDAR SDK - Main Entry Point
 * Cross-platform room scanning and kitchen feature extraction
 */

export * from './types';
export * from './bridge';
export { PointCloudProcessor, SurfaceReconstructor } from './processing/point-cloud';
export { RoomAnalyzer } from './processing/room-analyzer';
export { KitchenFeatureExtractor } from './processing/kitchen-extractor';

import {
  ScanConfig,
  RoomCaptureSession,
  ScanProgress,
  PointCloud,
  RoomBoundary,
  KitchenFeatures,
  Measurement,
  ExportFormat,
  Vector3,
} from './types';
import { NativeBridge, ScanEventEmitter, ScanEventType, ScanEventPayload } from './bridge';
import { RoomAnalyzer } from './processing/room-analyzer';
import { KitchenFeatureExtractor } from './processing/kitchen-extractor';

/**
 * Main SDK class for kitchen room scanning
 */
export class KitchenLidarSDK {
  private bridge: NativeBridge;
  private events: ScanEventEmitter;
  private activeSessionId?: string;
  private config: ScanConfig;

  constructor(config: ScanConfig) {
    this.config = config;
    this.events = new ScanEventEmitter();
    // Platform-specific bridge initialization would happen here
  }

  /**
   * Initialize the SDK with scan configuration
   */
  async initialize(): Promise<void> {
    // Initialize native modules
    console.log('Kitchen LiDAR SDK initialized', this.config);
  }

  /**
   * Start a new room scanning session
   */
  async startScan(): Promise<string> {
    this.activeSessionId = `session_${Date.now()}`;
    this.events.emit('onProgress', {
      sessionId: this.activeSessionId,
      type: 'onProgress',
      payload: { status: 'scanning', progressPercent: 0, message: 'Scan started' }
    });
    return this.activeSessionId;
  }

  /**
   * Stop scanning and process results
   */
  async stopScan(): Promise<RoomCaptureSession> {
    // Placeholder: In production, delegates to native module
    const session: RoomCaptureSession = {
      id: this.activeSessionId || '',
      status: 'completed',
      startTime: Date.now(),
      endTime: Date.now(),
      pointClouds: [],
      planes: [],
      meshes: [],
    };
    return session;
  }

  /**
   * Get current scan progress
   */
  async getProgress(): Promise<ScanProgress> {
    return {
      status: 'scanning',
      progressPercent: 50,
      pointsCaptured: 150000,
      planesDetected: 6,
      areaCoveredSqM: 12.5,
      message: 'Scanning in progress...',
    };
  }

  /**
   * Analyze room boundary from point cloud
   */
  analyzeRoomBoundary(pointCloud: PointCloud): RoomBoundary {
    return RoomAnalyzer.analyzeRoomBoundary(pointCloud);
  }

  /**
   * Extract kitchen-specific features
   */
  extractKitchenFeatures(room: RoomBoundary, pointCloud: PointCloud): KitchenFeatures {
    return KitchenFeatureExtractor.extractKitchenFeatures(room, pointCloud);
  }

  /**
   * Add manual measurement
   */
  async addMeasurement(start: Vector3, end: Vector3): Promise<Measurement> {
    const dx = end.x - start.x;
    const dy = end.y - start.y;
    const dz = end.z - start.z;
    const dist = Math.sqrt(dx*dx + dy*dy + dz*dz);

    return {
      id: `meas_${Date.now()}`,
      type: 'linear',
      value: dist,
      unit: 'm',
      startPoint: start,
      endPoint: end,
      confidence: 0.95,
    };
  }

  /**
   * Export session to file
   */
  async exportSession(sessionId: string, format: ExportFormat, path: string): Promise<string> {
    console.log(`Exporting ${sessionId} to ${format} at ${path}`);
    return path;
  }

  /**
   * Subscribe to scan events
   */
  on(event: ScanEventType, callback: (payload: ScanEventPayload) => void): () => void {
    return this.events.on(event, callback);
  }

  /**
   * Check if LiDAR is available on device
   */
  async isLidarAvailable(): Promise<boolean> {
    // Platform-specific check
    return false;
  }

  /**
   * Release resources
   */
  async dispose(): Promise<void> {
    this.events.removeAllListeners();
    this.activeSessionId = undefined;
  }
}
