package com.kitchenlidar

import android.content.Context
import com.google.ar.core.*
import com.google.ar.core.exceptions.*
import java.nio.FloatBuffer
import java.util.*
import kotlin.math.*

/**
 * Kitchen LiDAR SDK - Android ARCore Depth Processor
 * Handles depth sensing, point cloud capture, and plane detection on Android devices
 * Supports ARCore Depth API (time-of-flight and stereo depth)
 */

class ARCoreDepthProcessor(private val context: Context) {

    private var session: Session? = null
    private val pointCloudAccumulator = PointCloudAccumulator()
    private val planeDetector = PlaneDetector()

    data class ScanConfig(
        val useDepthAPI: Boolean = true,
        val pointCloudDensity: PointCloudDensity = PointCloudDensity.HIGH,
        val enablePlaneDetection: Boolean = true,
        val enableObjectDetection: Boolean = false
    )

    enum class PointCloudDensity { LOW, MEDIUM, HIGH, ULTRA }

    data class Point3D(
        val x: Float, val y: Float, val z: Float,
        val confidence: Float = 1.0f,
        val r: Int? = null, val g: Int? = null, val b: Int? = null
    )

    data class DetectedPlane(
        val id: String,
        val center: FloatArray,
        val normal: FloatArray,
        val extentX: Float,
        val extentZ: Float,
        val type: PlaneType,
        val boundary: List<FloatArray>
    ) {
        enum class PlaneType { WALL, FLOOR, CEILING, TABLE, UNKNOWN }
    }

    /**
     * Initialize ARCore session with depth support
     */
    fun initialize(config: ScanConfig): Boolean {
        return try {
            val sessionConfig = Config(session).apply {
                depthMode = if (config.useDepthAPI && session!!.isDepthModeSupported(Config.DepthMode.AUTOMATIC)) {
                    Config.DepthMode.AUTOMATIC
                } else Config.DepthMode.DISABLED

                planeFindingMode = if (config.enablePlaneDetection) {
                    Config.PlaneFindingMode.HORIZONTAL_AND_VERTICAL
                } else Config.PlaneFindingMode.DISABLED

                lightEstimationMode = Config.LightEstimationMode.ENVIRONMENTAL_HDR
                updateMode = Config.UpdateMode.LATEST_CAMERA_IMAGE
            }
            session!!.configure(sessionConfig)
            true
        } catch (e: Exception) {
            e.printStackTrace()
            false
        }
    }

    /**
     * Process a single ARCore frame and extract depth points
     */
    fun processFrame(frame: Frame, config: ScanConfig): FrameResult {
        val points = mutableListOf<Point3D>()
        val planes = mutableList<DetectedPlane>()

        // Extract depth point cloud
        if (config.useDepthAPI) {
            frame.acquireDepthImage()?.use { depthImage ->
                val depthPoints = extractDepthPoints(frame, depthImage, config.pointCloudDensity)
                points.addAll(depthPoints)
                pointCloudAccumulator.add(depthPoints)
            }
        }

        // Extract raw point cloud from ARCore
        frame.acquirePointCloud().use { pointCloud ->
            val rawPoints = extractRawPointCloud(pointCloud)
            points.addAll(rawPoints)
        }

        // Detect planes
        if (config.enablePlaneDetection) {
            val detected = planeDetector.detectPlanes(frame)
            planes.addAll(detected)
        }

        return FrameResult(
            points = points,
            planes = planes,
            cameraPose = frame.camera.pose,
            timestamp = frame.timestamp
        )
    }

    private fun extractDepthPoints(
        frame: Frame,
        depthImage: android.media.Image,
        density: PointCloudDensity
    ): List<Point3D> {
        val points = mutableListOf<Point3D>()
        val step = when (density) {
            PointCloudDensity.LOW -> 16
            PointCloudDensity.MEDIUM -> 8
            PointCloudDensity.HIGH -> 4
            PointCloudDensity.ULTRA -> 2
        }

        val width = depthImage.width
        val height = depthImage.height
        val buffer = depthImage.planes[0].buffer
        val stride = depthImage.planes[0].rowStride

        val cameraPose = frame.camera.pose
        val cameraTranslation = floatArrayOf(
            cameraPose.tx(), cameraPose.ty(), cameraPose.tz()
        )

        for (y in 0 until height step step) {
            for (x in 0 until width step step) {
                val index = y * stride + x * 2
                if (index + 1 >= buffer.remaining()) continue

                val depthMM = (buffer.get(index).toInt() and 0xFF) or 
                              ((buffer.get(index + 1).toInt() and 0xFF) shl 8)
                val depthM = depthMM / 1000.0f

                if (depthM <= 0 || depthM > 5.0f) continue

                // Unproject to 3D
                val point = unprojectPixelTo3D(x, y, depthM, width, height, cameraPose)
                points.add(Point3D(point[0], point[1], point[2], confidence = 1.0f))
            }
        }

        return points
    }

    private fun extractRawPointCloud(pointCloud: PointCloud): List<Point3D> {
        val points = mutableListOf<Point3D>()
        val buffer = pointCloud.points

        while (buffer.hasRemaining()) {
            val x = buffer.get()
            val y = buffer.get()
            val z = buffer.get()
            val confidence = buffer.get()

            if (confidence > 0.5f) {
                points.add(Point3D(x, y, z, confidence))
            }
        }

        return points
    }

    private fun unprojectPixelTo3D(
        x: Int, y: Int, depth: Float,
        width: Int, height: Int,
        cameraPose: Pose
    ): FloatArray {
        // Simplified unprojection using camera intrinsics
        val u = (x.toFloat() / width) * 2f - 1f
        val v = (y.toFloat() / height) * 2f - 1f

        val point = floatArrayOf(
            u * depth,
            v * depth,
            -depth
        )

        // Transform by camera pose
        val result = FloatArray(3)
        cameraPose.transformPoint(point, 0, result, 0)
        return result
    }

    /**
     * Finalize scan and return accumulated point cloud
     */
    fun finalizeScan(): AccumulatedPointCloud {
        return pointCloudAccumulator.finalize()
    }

    /**
     * Export to PLY format
     */
    fun exportToPLY(): String {
        val points = pointCloudAccumulator.getAllPoints()
        val header = """
            ply
            format ascii 1.0
            element vertex ${points.size}
            property float x
            property float y
            property float z
            property uchar red
            property uchar green
            property uchar blue
            end_header
        """.trimIndent()

        val body = points.joinToString("\n") { 
            "${it.x} ${it.y} ${it.z} 128 128 128"
        }

        return "$header\n$body"
    }

    data class FrameResult(
        val points: List<Point3D>,
        val planes: List<DetectedPlane>,
        val cameraPose: Pose,
        val timestamp: Long
    )

    data class AccumulatedPointCloud(
        val points: List<Point3D>,
        val pointCount: Int,
        val boundingBox: BoundingBox
    )

    data class BoundingBox(
        val minX: Float, val minY: Float, val minZ: Float,
        val maxX: Float, val maxY: Float, val maxZ: Float
    )

    private class PointCloudAccumulator {
        private val points = Collections.synchronizedList(mutableListOf<Point3D>())

        fun add(newPoints: List<Point3D>) {
            points.addAll(newPoints)
        }

        fun getAllPoints(): List<Point3D> = points.toList()

        fun finalize(): AccumulatedPointCloud {
            val allPoints = points.toList()
            if (allPoints.isEmpty()) {
                return AccumulatedPointCloud(emptyList(), 0, BoundingBox(0f,0f,0f,0f,0f,0f))
            }

            val bb = computeBoundingBox(allPoints)
            return AccumulatedPointCloud(allPoints, allPoints.size, bb)
        }

        private fun computeBoundingBox(points: List<Point3D>): BoundingBox {
            val xs = points.map { it.x }
            val ys = points.map { it.y }
            val zs = points.map { it.z }
            return BoundingBox(
                xs.minOrNull()!!, ys.minOrNull()!!, zs.minOrNull()!!,
                xs.maxOrNull()!!, ys.maxOrNull()!!, zs.maxOrNull()!!
            )
        }
    }

    private class PlaneDetector {
        fun detectPlanes(frame: Frame): List<DetectedPlane> {
            val planes = mutableListOf<DetectedPlane>()

            for (plane in frame.getUpdatedTrackables(Plane::class.java)) {
                val type = when (plane.type) {
                    Plane.Type.HORIZONTAL_UPWARD_FACING -> DetectedPlane.PlaneType.FLOOR
                    Plane.Type.HORIZONTAL_DOWNWARD_FACING -> DetectedPlane.PlaneType.CEILING
                    Plane.Type.VERTICAL -> DetectedPlane.PlaneType.WALL
                    else -> DetectedPlane.PlaneType.UNKNOWN
                }

                val center = plane.centerPose.translation
                val normal = plane.centerPose.zAxis

                planes.add(DetectedPlane(
                    id = plane.hashCode().toString(),
                    center = center,
                    normal = floatArrayOf(normal[0], normal[1], normal[2]),
                    extentX = plane.extentX,
                    extentZ = plane.extentZ,
                    type = type,
                    boundary = plane.polygon.map { floatArrayOf(it.x, it.y, it.z) }
                ))
            }

            return planes
        }
    }
}
