import RoomPlan
import simd

/**
 * Kitchen LiDAR SDK - Kitchen Measurement Extractor
 * Extracts NKBA-compliant measurements, work triangle, and cabinet placements
 * from a CapturedRoom structure
 */

@available(iOS 16.0, *)
public class KitchenMeasurementExtractor {

    // MARK: - NKBA Standards
    private struct NKBAStandards {
        static let workTriangleMin: Float = 3.7  // meters
        static let workTriangleMax: Float = 8.2  // meters
        static let workTriangleLegMin: Float = 1.2
        static let workTriangleLegMax: Float = 2.7
        static let counterHeight: Float = 0.914  // 36 inches
        static let counterDepth: Float = 0.61      // 24 inches
        static let wallCabinetHeight: Float = 0.72 // 28-30 inches
        static let wallCabinetDepth: Float = 0.30  // 12 inches
        static let aisleWidthMin: Float = 1.067    // 42 inches
        static let aisleWidthWorkMin: Float = 1.22 // 48 inches
    }

    // MARK: - Kitchen Feature Extraction

    public static func extractKitchenFeatures(from room: CapturedRoom) -> KitchenFeatures {
        let walls = extractWallSegments(from: room)
        let floor = extractFloor(from: room)
        let appliances = detectAppliances(from: room)
        let sink = detectSink(from: room, walls: walls)
        let counters = extractCounterSpaces(walls: walls, floor: floor)
        let workTriangle = buildWorkTriangle(appliances: appliances, sink: sink)
        let cabinets = recommendCabinets(walls: walls, counters: counters)
        let layout = classifyLayout(walls: walls, counters: counters)

        return KitchenFeatures(
            walls: walls,
            floor: floor,
            appliances: appliances,
            sink: sink,
            counters: counters,
            workTriangle: workTriangle,
            cabinets: cabinets,
            layout: layout,
            areaSqM: computeRoomArea(walls: walls),
            perimeterM: computePerimeter(walls: walls)
        )
    }

    // MARK: - Wall Extraction

    private static func extractWallSegments(from room: CapturedRoom) -> [KitchenWall] {
        return room.walls.map { wall in
            let length = distance(wall.transform.columns.3.xyz, wall.transform.columns.3.xyz)
            return KitchenWall(
                id: UUID().uuidString,
                start: wall.transform.columns.3.xyz,
                end: wall.transform.columns.3.xyz + wall.transform.columns.0.xyz * wall.dimensions.x,
                height: wall.dimensions.y,
                thickness: wall.dimensions.z,
                normal: wall.transform.columns.2.xyz,
                hasWindow: wall.category == .window,
                hasDoor: wall.category == .door
            )
        }
    }

    // MARK: - Appliance Detection

    private static func detectAppliances(from room: CapturedRoom) -> [KitchenAppliance] {
        var appliances: [KitchenAppliance] = []

        for object in room.objects {
            let type = classifyObject(object)
            guard type != .unknown else { continue }

            appliances.append(KitchenAppliance(
                id: UUID().uuidString,
                type: type,
                position: object.transform.columns.3.xyz,
                dimensions: object.dimensions,
                confidence: 0.85
            ))
        }

        return appliances
    }

    private static func classifyObject(_ object: CapturedRoom.Object) -> ApplianceType {
        let dims = object.dimensions
        let volume = dims.x * dims.y * dims.z

        // Heuristic classification based on dimensions
        if dims.y > 1.5 && dims.y < 2.0 && volume > 0.5 {
            return .refrigerator
        } else if dims.y > 0.9 && dims.y < 1.2 && dims.z > 0.6 && volume > 0.3 {
            return .range
        } else if dims.y > 0.8 && dims.y < 1.0 && dims.z < 0.6 {
            return .dishwasher
        } else if dims.y > 0.3 && dims.y < 0.5 {
            return .microwave
        }

        return .unknown
    }

    // MARK: - Sink Detection

    private static func detectSink(from room: CapturedRoom, walls: [KitchenWall]) -> SinkLocation? {
        // Look for sink in captured objects
        if let sinkObject = room.objects.first(where: { $0.category == .sink }) {
            return SinkLocation(
                position: sinkObject.transform.columns.3.xyz,
                dimensions: sinkObject.dimensions
            )
        }

        // Fallback: place sink on longest wall
        guard let longestWall = walls.max(by: { distance($0.start, $0.end) < distance($1.start, $1.end) }) else {
            return nil
        }

        let center = (longestWall.start + longestWall.end) / 2
        return SinkLocation(
            position: SIMD3<Float>(center.x, NKBAStandards.counterHeight, center.z),
            dimensions: SIMD3<Float>(0.6, 0.25, 0.46)
        )
    }

    // MARK: - Counter Space Extraction

    private static func extractCounterSpaces(walls: [KitchenWall], floor: FloorInfo) -> [CounterSpace] {
        return walls.enumerated().compactMap { index, wall in
            let length = distance(wall.start, wall.end)
            guard length > 0.6 else { return nil } // Skip short walls

            return CounterSpace(
                id: "counter_\(index)",
                wallId: wall.id,
                start: wall.start,
                end: wall.end,
                lengthM: length,
                depthM: NKBAStandards.counterDepth,
                heightM: NKBAStandards.counterHeight,
                recommendedUse: inferCounterUse(wall: wall, floor: floor)
            )
        }
    }

    private static func inferCounterUse(wall: KitchenWall, floor: FloorInfo) -> CounterUse {
        // Simple heuristic based on wall position
        let wallCenter = (wall.start + wall.end) / 2
        let dx = wallCenter.x - floor.center.x
        let dz = wallCenter.z - floor.center.z

        if abs(dx) > abs(dz) {
            return dx > 0 ? .prep : .cooking
        }
        return dz > 0 ? .cleanup : .storage
    }

    // MARK: - Work Triangle

    private static func buildWorkTriangle(appliances: [KitchenAppliance], sink: SinkLocation?) -> WorkTriangle? {
        guard let sink = sink,
              let fridge = appliances.first(where: { $0.type == .refrigerator }),
              let stove = appliances.first(where: { $0.type == .range || $0.type == .cooktop }) else {
            return nil
        }

        let d1 = distance(sink.position, stove.position)
        let d2 = distance(stove.position, fridge.position)
        let d3 = distance(fridge.position, sink.position)
        let perimeter = d1 + d2 + d3

        var violations: [String] = []
        if perimeter < NKBAStandards.workTriangleMin {
            violations.append("Work triangle perimeter too small: \(String(format: "%.2f", perimeter))m (min: \(NKBAStandards.workTriangleMin)m)")
        }
        if perimeter > NKBAStandards.workTriangleMax {
            violations.append("Work triangle perimeter too large: \(String(format: "%.2f", perimeter))m (max: \(NKBAStandards.workTriangleMax)m)")
        }
        [d1, d2, d3].forEach { d in
            if d < NKBAStandards.workTriangleLegMin {
                violations.append("Work triangle leg too short: \(String(format: "%.2f", d))m")
            }
            if d > NKBAStandards.workTriangleLegMax {
                violations.append("Work triangle leg too long: \(String(format: "%.2f", d))m")
            }
        }

        return WorkTriangle(
            sink: sink.position,
            stove: stove.position,
            refrigerator: fridge.position,
            perimeterM: perimeter,
            isValid: violations.isEmpty,
            violations: violations
        )
    }

    // MARK: - Cabinet Recommendations

    private static func recommendCabinets(walls: [KitchenWall], counters: [CounterSpace]) -> [CabinetRecommendation] {
        var cabinets: [CabinetRecommendation] = []

        for (index, counter) in counters.enumerated() {
            // Base cabinet
            cabinets.append(CabinetRecommendation(
                id: "base_\(index)",
                type: .base,
                position: SIMD3<Float>(
                    (counter.start.x + counter.end.x) / 2,
                    NKBAStandards.counterHeight / 2,
                    (counter.start.z + counter.end.z) / 2
                ),
                dimensions: SIMD3<Float>(counter.lengthM, NKBAStandards.counterHeight, NKBAStandards.counterDepth),
                wallId: counter.wallId
            ))

            // Wall cabinet
            cabinets.append(CabinetRecommendation(
                id: "wall_\(index)",
                type: .wall,
                position: SIMD3<Float>(
                    (counter.start.x + counter.end.x) / 2,
                    NKBAStandards.counterHeight + 0.45 + NKBAStandards.wallCabinetHeight / 2,
                    (counter.start.z + counter.end.z) / 2
                ),
                dimensions: SIMD3<Float>(counter.lengthM, NKBAStandards.wallCabinetHeight, NKBAStandards.wallCabinetDepth),
                wallId: counter.wallId
            ))
        }

        return cabinets
    }

    // MARK: - Layout Classification

    private static func classifyLayout(walls: [KitchenWall], counters: [CounterSpace]) -> KitchenLayout {
        let wallCount = walls.count
        let counterCount = counters.count

        if counterCount <= 1 { return .singleWall }
        if wallCount == 2 && counterCount == 2 { return .galley }
        if wallCount >= 3 && counterCount >= 3 { return .uShape }
        if wallCount >= 4 { return .lShape }
        return .singleWall
    }

    // MARK: - Geometry Helpers

    private static func distance(_ a: SIMD3<Float>, _ b: SIMD3<Float>) -> Float {
        return length(a - b)
    }

    private static func computeRoomArea(walls: [KitchenWall]) -> Float {
        guard walls.count >= 3 else { return 0 }
        var area: Float = 0
        let corners = walls.map { $0.start }
        for i in 0..<corners.count {
            let j = (i + 1) % corners.count
            area += corners[i].x * corners[j].z
            area -= corners[j].x * corners[i].z
        }
        return abs(area) / 2
    }

    private static func computePerimeter(walls: [KitchenWall]) -> Float {
        return walls.reduce(0) { $0 + distance($1.start, $1.end) }
    }

    private static func extractFloor(from room: CapturedRoom) -> FloorInfo {
        let floor = room.floor
        return FloorInfo(
            center: floor?.transform.columns.3.xyz ?? SIMD3<Float>(0, 0, 0),
            area: floor?.dimensions.x ?? 0 * (floor?.dimensions.z ?? 0)
        )
    }
}

// MARK: - Supporting Types

public struct KitchenFeatures {
    public let walls: [KitchenWall]
    public let floor: FloorInfo
    public let appliances: [KitchenAppliance]
    public let sink: SinkLocation?
    public let counters: [CounterSpace]
    public let workTriangle: WorkTriangle?
    public let cabinets: [CabinetRecommendation]
    public let layout: KitchenLayout
    public let areaSqM: Float
    public let perimeterM: Float
}

public struct KitchenWall {
    public let id: String
    public let start: SIMD3<Float>
    public let end: SIMD3<Float>
    public let height: Float
    public let thickness: Float
    public let normal: SIMD3<Float>
    public let hasWindow: Bool
    public let hasDoor: Bool
}

public struct KitchenAppliance {
    public let id: String
    public let type: ApplianceType
    public let position: SIMD3<Float>
    public let dimensions: SIMD3<Float>
    public let confidence: Float
}

public enum ApplianceType {
    case refrigerator, range, oven, microwave, dishwasher, sink, unknown
}

public struct SinkLocation {
    public let position: SIMD3<Float>
    public let dimensions: SIMD3<Float>
}

public struct CounterSpace {
    public let id: String
    public let wallId: String
    public let start: SIMD3<Float>
    public let end: SIMD3<Float>
    public let lengthM: Float
    public let depthM: Float
    public let heightM: Float
    public let recommendedUse: CounterUse
}

public enum CounterUse {
    case prep, cooking, cleanup, storage, serving
}

public struct WorkTriangle {
    public let sink: SIMD3<Float>
    public let stove: SIMD3<Float>
    public let refrigerator: SIMD3<Float>
    public let perimeterM: Float
    public let isValid: Bool
    public let violations: [String]
}

public struct CabinetRecommendation {
    public let id: String
    public let type: CabinetType
    public let position: SIMD3<Float>
    public let dimensions: SIMD3<Float>
    public let wallId: String
}

public enum CabinetType {
    case base, wall, tall, drawerBank, corner, pantry
}

public enum KitchenLayout {
    case galley, lShape, uShape, singleWall, island, peninsula, gShape
}

public struct FloorInfo {
    public let center: SIMD3<Float>
    public let area: Float
}

extension matrix_float4x4 {
    var xyz: SIMD3<Float> {
        return SIMD3<Float>(columns.3.x, columns.3.y, columns.3.z)
    }
}
