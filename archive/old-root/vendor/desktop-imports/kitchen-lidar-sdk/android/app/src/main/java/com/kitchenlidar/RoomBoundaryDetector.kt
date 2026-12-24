package com.kitchenlidar

import kotlin.math.*

/**
 * Kitchen LiDAR SDK - Android Room Boundary Detector
 * Extracts walls, floors, and room geometry from point clouds using RANSAC
 * Pure Kotlin implementation for cross-platform compatibility
 */

class RoomBoundaryDetector {

    data class Vector3(val x: Float, val y: Float, val z: Float)
    data class Plane(val normal: Vector3, val center: Vector3, val inliers: List<Vector3>)
    data class WallSegment(
        val id: String,
        val start: Vector3,
        val end: Vector3,
        val height: Float,
        val thickness: Float = 0.15f,
        val normal: Vector3
    )
    data class RoomBoundary(
        val walls: List<WallSegment>,
        val floor: FloorPlane,
        val corners: List<Vector3>,
        val areaSqM: Float,
        val perimeterM: Float,
        val isEnclosed: Boolean
    )
    data class FloorPlane(val center: Vector3, val normal: Vector3, val area: Float, val boundary: List<Vector3>)

    /**
     * Analyze point cloud and extract room boundary
     */
    fun analyzeRoom(points: List<Vector3>): RoomBoundary {
        // Step 1: Find floor plane
        val floorResult = segmentGroundPlane(points, iterations = 200, threshold = 0.025f)
        val floorPoints = floorResult.inliers
        val remainingPoints = points.filter { it !in floorResult.inliers }

        // Step 2: Find walls
        val wallPlanes = segmentWallPlanes(remainingPoints, floorResult.plane.normal)

        // Step 3: Extract wall segments
        val walls = extractWallSegments(wallPlanes)

        // Step 4: Find corners
        val corners = findWallIntersections(walls)

        // Step 5: Compute floor boundary
        val floorBoundary = computeFloorBoundary(floorPoints)
        val floor = FloorPlane(
            center = floorResult.plane.center,
            normal = floorResult.plane.normal,
            area = computePolygonArea(floorBoundary),
            boundary = floorBoundary
        )

        return RoomBoundary(
            walls = walls,
            floor = floor,
            corners = corners,
            areaSqM = floor.area,
            perimeterM = computePerimeter(floorBoundary),
            isEnclosed = walls.size >= 3
        )
    }

    /**
     * RANSAC ground plane segmentation
     */
    fun segmentGroundPlane(
        points: List<Vector3>,
        iterations: Int = 100,
        threshold: Float = 0.02f
    ): PlaneResult {
        if (points.size < 3) {
            return PlaneResult(Plane(Vector3(0f, 1f, 0f), Vector3(0f, 0f, 0f), emptyList()), points)
        }

        var bestInliers = emptyList<Vector3>()
        var bestPlane = Plane(Vector3(0f, 1f, 0f), Vector3(0f, 0f, 0f), emptyList())

        repeat(iterations) {
            val sample = List(3) { points.random() }
            val plane = fitPlane(sample[0], sample[1], sample[2])

            val inliers = points.filter { pointPlaneDistance(it, plane) < threshold }

            if (inliers.size > bestInliers.size) {
                bestInliers = inliers
                bestPlane = plane
            }
        }

        val inlierSet = bestInliers.toSet()
        return PlaneResult(bestPlane, points.filter { it !in inlierSet })
    }

    private fun segmentWallPlanes(points: List<Vector3>, floorNormal: Vector3): List<Plane> {
        val wallPlanes = mutableListOf<Plane>()
        var remaining = points.toMutableList()

        repeat(8) {
            if (remaining.size < 100) return@repeat

            val result = segmentGroundPlane(remaining, iterations = 100, threshold = 0.03f)
            val normal = result.plane.normal

            // Check if plane is vertical (perpendicular to floor)
            val dot = abs(dot(normal, floorNormal))
            if (dot < 0.3f && result.plane.inliers.size > 100) {
                wallPlanes.add(result.plane)
            }
            remaining = result.outliers.toMutableList()
        }

        return wallPlanes
    }

    private fun extractWallSegments(wallPlanes: List<Plane>): List<WallSegment> {
        return wallPlanes.mapIndexed { index, plane ->
            val projected = plane.inliers.map { Vector3(it.x, 0f, it.z) }
            val (start, end) = findWallLine(projected)
            val height = plane.inliers.maxOf { it.y }

            WallSegment(
                id = "wall_$index",
                start = Vector3(start.x, 0f, start.z),
                end = Vector3(end.x, 0f, end.z),
                height = height,
                normal = plane.normal
            )
        }
    }

    private fun findWallLine(points: List<Vector3>): Pair<Vector3, Vector3> {
        val minX = points.minOf { it.x }
        val maxX = points.maxOf { it.x }
        val minZ = points.minOf { it.z }
        val maxZ = points.maxOf { it.z }

        return if ((maxX - minX) > (maxZ - minZ)) {
            Pair(Vector3(minX, 0f, (minZ + maxZ) / 2), Vector3(maxX, 0f, (minZ + maxZ) / 2))
        } else {
            Pair(Vector3((minX + maxX) / 2, 0f, minZ), Vector3((minX + maxX) / 2, 0f, maxZ))
        }
    }

    private fun findWallIntersections(walls: List<WallSegment>): List<Vector3> {
        val corners = mutableListOf<Vector3>()
        for (i in walls.indices) {
            for (j in i + 1 until walls.size) {
                val intersection = lineIntersection2D(
                    walls[i].start, walls[i].end,
                    walls[j].start, walls[j].end
                )
                intersection?.let { corners.add(Vector3(it.x, 0f, it.z)) }
            }
        }
        return corners
    }

    private fun computeFloorBoundary(floorPoints: List<Vector3>): List<Vector3> {
        val projected = floorPoints.map { Vector3(it.x, 0f, it.z) }
        return convexHull(projected)
    }

    private fun convexHull(points: List<Vector3>): List<Vector3> {
        if (points.size < 3) return points

        val sorted = points.sortedWith(compareBy({ it.x }, { it.z }))

        fun cross(o: Vector3, a: Vector3, b: Vector3): Float {
            return (a.x - o.x) * (b.z - o.z) - (a.z - o.z) * (b.x - o.x)
        }

        val lower = mutableListOf<Vector3>()
        for (p in sorted) {
            while (lower.size >= 2 && cross(lower[lower.size - 2], lower[lower.size - 1], p) <= 0) {
                lower.removeAt(lower.size - 1)
            }
            lower.add(p)
        }

        val upper = mutableListOf<Vector3>()
        for (i in sorted.size - 1 downTo 0) {
            val p = sorted[i]
            while (upper.size >= 2 && cross(upper[upper.size - 2], upper[upper.size - 1], p) <= 0) {
                upper.removeAt(upper.size - 1)
            }
            upper.add(p)
        }

        lower.removeAt(lower.size - 1)
        upper.removeAt(upper.size - 1)
        return lower + upper
    }

    private fun fitPlane(p1: Vector3, p2: Vector3, p3: Vector3): Plane {
        val v1 = subtract(p2, p1)
        val v2 = subtract(p3, p1)
        var normal = cross(v1, v2)
        val len = length(normal)
        if (len > 1e-6f) {
            normal = Vector3(normal.x / len, normal.y / len, normal.z / len)
        }
        return Plane(normal, p1, emptyList())
    }

    private fun pointPlaneDistance(point: Vector3, plane: Plane): Float {
        return abs(dot(subtract(point, plane.center), plane.normal))
    }

    private fun lineIntersection2D(
        p1: Vector3, p2: Vector3,
        p3: Vector3, p4: Vector3
    ): Vector3? {
        val denom = (p1.x - p2.x) * (p3.z - p4.z) - (p1.z - p2.z) * (p3.x - p4.x)
        if (abs(denom) < 1e-6f) return null

        val t = ((p1.x - p3.x) * (p3.z - p4.z) - (p1.z - p3.z) * (p3.x - p4.x)) / denom
        return Vector3(p1.x + t * (p2.x - p1.x), 0f, p1.z + t * (p2.z - p1.z))
    }

    private fun computePolygonArea(points: List<Vector3>): Float {
        if (points.size < 3) return 0f
        var area = 0f
        for (i in points.indices) {
            val j = (i + 1) % points.size
            area += points[i].x * points[j].z
            area -= points[j].x * points[i].z
        }
        return abs(area) / 2f
    }

    private fun computePerimeter(points: List<Vector3>): Float {
        var perimeter = 0f
        for (i in points.indices) {
            val j = (i + 1) % points.size
            perimeter += distance(points[i], points[j])
        }
        return perimeter
    }

    // Vector math helpers
    private fun subtract(a: Vector3, b: Vector3) = Vector3(a.x - b.x, a.y - b.y, a.z - b.z)
    private fun cross(a: Vector3, b: Vector3) = Vector3(
        a.y * b.z - a.z * b.y,
        a.z * b.x - a.x * b.z,
        a.x * b.y - a.y * b.x
    )
    private fun dot(a: Vector3, b: Vector3) = a.x * b.x + a.y * b.y + a.z * b.z
    private fun length(v: Vector3) = sqrt(v.x * v.x + v.y * v.y + v.z * v.z)
    private fun distance(a: Vector3, b: Vector3) = length(subtract(a, b))

    data class PlaneResult(val plane: Plane, val outliers: List<Vector3>)
}
