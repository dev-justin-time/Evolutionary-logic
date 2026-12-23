import ARKit
import RoomPlan
import SceneKit
import Foundation

/**
 * Kitchen LiDAR SDK - iOS Room Capture Manager
 * Wraps ARKit + RoomPlan for high-fidelity room scanning
 * Requires iOS 16+ and LiDAR-capable device for best results
 */

@available(iOS 16.0, *)
public class RoomCaptureManager: NSObject, ObservableObject {

    // MARK: - Published State
    @Published public var captureStatus: CaptureStatus = .idle
    @Published public var progressPercent: Double = 0.0
    @Published public var pointsCaptured: Int = 0
    @Published public var planesDetected: Int = 0
    @Published public var areaCoveredSqM: Double = 0.0
    @Published public var currentRoom: CapturedRoom?
    @Published public var errorMessage: String?

    // MARK: - Private Properties
    private var session: ARSession?
    private var roomCaptureView: RoomCaptureView?
    private var captureSessionConfig: RoomCaptureSession.Configuration
    private var isScanning = false
    private var pointCloudAccumulator = PointCloudAccumulator()
    private var detectedPlanes: [ARPlaneAnchor] = []
    private var scanStartTime: Date?

    // MARK: - Callbacks
    public var onPointCloudUpdate: (([SIMD3<Float>], [SIMD3<Float>]) -> Void)?
    public var onRoomBoundaryUpdate: ((CapturedRoom) -> Void)?
    public var onError: ((Error) -> Void)?

    // MARK: - Initialization
    public override init() {
        self.captureSessionConfig = RoomCaptureSession.Configuration()
        super.init()
        setupConfiguration()
    }

    private func setupConfiguration() {
        captureSessionConfig.isCoachingEnabled = true
        captureSessionConfig.captureMode = .room
    }

    // MARK: - Public API

    public func initialize(config: ScanConfig) {
        captureSessionConfig.captureMode = config.enableRoomPlan ? .room : .scan
    }

    public func startScanning(in view: UIView) {
        guard ARWorldTrackingConfiguration.supportsSceneReconstruction(.meshWithClassification) else {
            errorMessage = "LiDAR not available on this device"
            onError?(ScanError.lidarNotAvailable)
            return
        }

        let roomCaptureView = RoomCaptureView(frame: view.bounds)
        roomCaptureView.captureSession.delegate = self
        roomCaptureView.delegate = self

        view.addSubview(roomCaptureView)
        roomCaptureView.translatesAutoresizingMaskIntoConstraints = false
        NSLayoutConstraint.activate([
            roomCaptureView.topAnchor.constraint(equalTo: view.topAnchor),
            roomCaptureView.leadingAnchor.constraint(equalTo: view.leadingAnchor),
            roomCaptureView.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            roomCaptureView.bottomAnchor.constraint(equalTo: view.bottomAnchor)
        ])

        self.roomCaptureView = roomCaptureView
        self.captureStatus = .initializing

        // Start with coaching
        roomCaptureView.captureSession.run(configuration: captureSessionConfig)

        scanStartTime = Date()
        isScanning = true

        // Start point cloud accumulation
        startPointCloudAccumulation()
    }

    public func stopScanning() -> CapturedRoom? {
        guard isScanning else { return nil }

        isScanning = false
        roomCaptureView?.captureSession.stop()
        captureStatus = .processing

        // Finalize point cloud
        let finalPointCloud = pointCloudAccumulator.finalize()

        // Process room structure
        if let room = currentRoom {
            DispatchQueue.global(qos: .userInitiated).async { [weak self] in
                self?.processFinalRoom(room, pointCloud: finalPointCloud)
            }
            return room
        }

        return nil
    }

    public func exportToUSDZ() -> URL? {
        guard let room = currentRoom else { return nil }

        do {
            let url = FileManager.default.temporaryDirectory
                .appendingPathComponent("kitchen_scan_\(UUID().uuidString).usdz")
            try room.export(to: url)
            return url
        } catch {
            onError?(error)
            return nil
        }
    }

    public func exportPointCloudToPLY() -> URL? {
        let points = pointCloudAccumulator.allPoints
        guard !points.isEmpty else { return nil }

        let ply = PointCloudExporter.generatePLY(points: points)
        let url = FileManager.default.temporaryDirectory
            .appendingPathComponent("kitchen_points_\(UUID().uuidString).ply")

        do {
            try ply.write(to: url, atomically: true, encoding: .utf8)
            return url
        } catch {
            onError?(error)
            return nil
        }
    }

    // MARK: - Private Methods

    private func startPointCloudAccumulation() {
        Timer.scheduledTimer(withTimeInterval: 0.1, repeats: true) { [weak self] timer in
            guard let self = self, self.isScanning else {
                timer.invalidate()
                return
            }
            self.accumulateCurrentPointCloud()
        }
    }

    private func accumulateCurrentPointCloud() {
        guard let frame = roomCaptureView?.captureSession.arSession.currentFrame else { return }

        // Extract LiDAR depth points
        if let depthMap = frame.sceneDepth?.depthMap {
            let points = extractPointCloud(from: frame, depthMap: depthMap)
            pointCloudAccumulator.add(points: points)

            DispatchQueue.main.async { [weak self] in
                self?.pointsCaptured = self?.pointCloudAccumulator.totalPoints ?? 0
                self?.onPointCloudUpdate?(points, [])
            }
        }
    }

    private func extractPointCloud(from frame: ARFrame, depthMap: CVPixelBuffer) -> [SIMD3<Float>] {
        let width = CVPixelBufferGetWidth(depthMap)
        let height = CVPixelBufferGetHeight(depthMap)

        CVPixelBufferLockBaseAddress(depthMap, .readOnly)
        defer { CVPixelBufferUnlockBaseAddress(depthMap, .readOnly) }

        guard let baseAddress = CVPixelBufferGetBaseAddress(depthMap) else { return [] }
        let bytesPerRow = CVPixelBufferGetBytesPerRow(depthMap)
        let floatBuffer = baseAddress.assumingMemoryBound(to: Float.self)

        var points: [SIMD3<Float>] = []
        let cameraTransform = frame.camera.transform

        // Sample every 8th point for performance
        let step = 8
        for y in stride(from: 0, to: height, by: step) {
            for x in stride(from: 0, to: width, by: step) {
                let depth = floatBuffer[y * bytesPerRow / MemoryLayout<Float>.size + x]
                guard depth > 0 && depth < 5.0 else { continue } // Filter invalid depths

                // Unproject to 3D
                let screenPoint = CGPoint(x: CGFloat(x) / CGFloat(width), y: CGFloat(y) / CGFloat(height))
                let ray = frame.camera.unprojectPoint(screenPoint, ontoPlane: matrix_identity_float4x4, orientation: .portrait, viewportSize: frame.camera.imageResolution)

                var point = ray * depth
                point = (cameraTransform * SIMD4<Float>(point, 1)).xyz
                points.append(point)
            }
        }

        return points
    }

    private func processFinalRoom(_ room: CapturedRoom, pointCloud: [Point3D]) {
        // Run room analysis on background thread
        let analyzer = RoomStructureAnalyzer()
        let boundary = analyzer.analyze(capturedRoom: room, pointCloud: pointCloud)

        DispatchQueue.main.async { [weak self] in
            self?.captureStatus = .completed
            self?.areaCoveredSqM = boundary.areaSqM
            self?.onRoomBoundaryUpdate?(room)
        }
    }
}

// MARK: - RoomCaptureSession Delegate
@available(iOS 16.0, *)
extension RoomCaptureManager: RoomCaptureSessionDelegate {
    public func captureSession(_ session: RoomCaptureSession, didUpdate room: CapturedRoom) {
        DispatchQueue.main.async { [weak self] in
            self?.currentRoom = room
            self?.planesDetected = room.walls.count + (room.floor != nil ? 1 : 0)

            if self?.captureStatus == .initializing {
                self?.captureStatus = .scanning
            }
        }
    }

    public func captureSession(_ session: RoomCaptureSession, didStartWith configuration: RoomCaptureSession.Configuration) {
        // Session started
    }

    public func captureSession(_ session: RoomCaptureSession, didProvide instruction: RoomCaptureSession.Instruction) {
        // Handle coaching instructions
        print("RoomPlan Instruction: \(instruction)")
    }
}

// MARK: - RoomCaptureView Delegate
@available(iOS 16.0, *)
extension RoomCaptureManager: RoomCaptureViewDelegate {
    public func captureView(shouldPresent roomCaptureView: RoomCaptureView, error: Error) -> Bool {
        self.errorMessage = error.localizedDescription
        self.onError?(error)
        return true
    }
}

// MARK: - Supporting Types
public enum CaptureStatus: String {
    case idle = "idle"
    case initializing = "initializing"
    case scanning = "scanning"
    case processing = "processing"
    case completed = "completed"
    case error = "error"
}

public enum ScanError: Error {
    case lidarNotAvailable
    case insufficientPoints
    case roomNotDetected
    case exportFailed
}

public struct Point3D {
    public let position: SIMD3<Float>
    public let color: SIMD3<Float>?
    public let confidence: Float?
}

public struct ScanConfig {
    public var enableRoomPlan: Bool = true
    public var enableObjectDetection: Bool = true
    public var pointCloudDensity: PointCloudDensity = .high

    public enum PointCloudDensity {
        case low, medium, high, ultra
    }
}
