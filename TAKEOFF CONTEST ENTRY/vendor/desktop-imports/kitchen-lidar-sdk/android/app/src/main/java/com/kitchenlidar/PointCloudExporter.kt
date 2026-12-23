package com.kitchenlidar

import org.json.JSONObject
import org.json.JSONArray

/**
 * Kitchen LiDAR SDK - Android Point Cloud Exporter
 * Exports to PLY, OBJ, and JSON formats
 */

class PointCloudExporter {

    data class Point3D(val x: Float, val y: Float, val z: Float, val r: Int = 128, val g: Int = 128, val b: Int = 128)

    companion object {

        fun toPLY(points: List<Point3D>): String {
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
                "${it.x} ${it.y} ${it.z} ${it.r} ${it.g} ${it.b}"
            }

            return "$header\n$body"
        }

        fun toOBJ(vertices: List<Point3D>, faces: List<List<Int>>): String {
            val sb = StringBuilder()
            sb.append("# Kitchen LiDAR Scan Export\n")
            sb.append("# Vertices: ${vertices.size}\n")
            sb.append("# Faces: ${faces.size}\n\n")

            vertices.forEach { v ->
                sb.append("v ${v.x} ${v.y} ${v.z}\n")
            }

            faces.forEach { face ->
                val indices = face.joinToString(" ") { "${it + 1}" }
                sb.append("f $indices\n")
            }

            return sb.toString()
        }

        fun toJSON(
            points: List<Point3D>,
            deviceInfo: DeviceInfo,
            scanDuration: Long
        ): String {
            val json = JSONObject().apply {
                put("version", "1.0.0")
                put("createdAt", System.currentTimeMillis())
                put("pointCount", points.size)
                put("scanDurationMs", scanDuration)

                put("boundingBox", JSONObject().apply {
                    if (points.isNotEmpty()) {
                        put("minX", points.minOf { it.x })
                        put("minY", points.minOf { it.y })
                        put("minZ", points.minOf { it.z })
                        put("maxX", points.maxOf { it.x })
                        put("maxY", points.maxOf { it.y })
                        put("maxZ", points.maxOf { it.z })
                    }
                })

                put("device", JSONObject().apply {
                    put("model", deviceInfo.model)
                    put("manufacturer", deviceInfo.manufacturer)
                    put("androidVersion", deviceInfo.androidVersion)
                    put("hasDepthSensor", deviceInfo.hasDepthSensor)
                })

                put("points", JSONArray().apply {
                    points.forEach { pt ->
                        put(JSONObject().apply {
                            put("x", pt.x)
                            put("y", pt.y)
                            put("z", pt.z)
                            put("r", pt.r)
                            put("g", pt.g)
                            put("b", pt.b)
                        })
                    }
                })
            }

            return json.toString(2)
        }
    }

    data class DeviceInfo(
        val model: String,
        val manufacturer: String,
        val androidVersion: String,
        val hasDepthSensor: Boolean
    )
}
