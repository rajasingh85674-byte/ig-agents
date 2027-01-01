package com.ankitstudio.video

import android.content.ContentValues
import android.content.Context
import android.os.Build
import android.provider.MediaStore
import org.json.JSONObject
import java.io.File
import java.text.SimpleDateFormat
import java.util.Locale
import java.util.TimeZone

class StepVideoComposer(private val context: Context) {

    fun loadCastManifest(): JSONObject {
        val raw = context.assets.open("cast_manifest.json").bufferedReader().use { it.readText() }
        return JSONObject(raw)
    }

    fun loadStudioConfig(): JSONObject {
        val raw = context.assets.open("studio_config.json").bufferedReader().use { it.readText() }
        return JSONObject(raw)
    }

    fun buildStepQueue(voiceMixPath: String): List<Pair<String, String>> {
        val m = loadCastManifest()
        val scenes = m.optJSONObject("scenes")
        val chars = m.optJSONObject("characters")
        return listOf(
            "step1_bg" to (scenes?.optString("scene1") ?: ""),
            "step2_bittu" to (chars?.optString("bittu") ?: ""),
            "step3_padosi" to (chars?.optString("padosi") ?: ""),
            "step4_bhai" to (chars?.optString("bhai") ?: ""),
            "step5_audio" to voiceMixPath
        )
    }

    fun canAutoUploadNow(): Boolean {
        val cfg = loadStudioConfig()
        val unlockIso = cfg.optString("upload_unlock_ist", "2027-01-01T16:28:55+05:30")
        return try {
            val sdf = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ssXXX", Locale.US)
            sdf.timeZone = TimeZone.getTimeZone("Asia/Kolkata")
            val unlockMs = sdf.parse(unlockIso)?.time ?: return false
            System.currentTimeMillis() >= unlockMs
        } catch (_: Exception) {
            false
        }
    }

    fun publishToGallery(mp4File: File, displayName: String): Boolean {
        if (!mp4File.exists()) return false
        val resolver = context.contentResolver
        val values = ContentValues().apply {
            put(MediaStore.Video.Media.DISPLAY_NAME, displayName)
            put(MediaStore.Video.Media.MIME_TYPE, "video/mp4")
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                put(MediaStore.Video.Media.RELATIVE_PATH, "DCIM/AnkitStudio")
                put(MediaStore.Video.Media.IS_PENDING, 1)
            }
        }
        val uri = resolver.insert(MediaStore.Video.Media.EXTERNAL_CONTENT_URI, values) ?: return false
        resolver.openOutputStream(uri)?.use { out ->
            mp4File.inputStream().use { input -> input.copyTo(out) }
        } ?: return false

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            values.clear()
            values.put(MediaStore.Video.Media.IS_PENDING, 0)
            resolver.update(uri, values, null, null)
        }
        return true
    }
}
