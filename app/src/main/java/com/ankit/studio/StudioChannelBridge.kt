package com.ankit.studio

import com.chaquo.python.Python
import org.json.JSONObject

data class StudioChannelStatus(
    val connected: Boolean,
    val channelFound: Boolean,
    val channelId: String?,
    val channelName: String?,
    val subscribers: String,
    val totalViews: String,
    val videoCount: String,
    val uploadTokenPresent: Boolean,
    val manualOnly: Boolean,
    val autoPublish: Boolean,
    val agentPublish: Boolean,
)

object StudioChannelBridge {
    fun fetchStatus(): StudioChannelStatus {
        val py = Python.getInstance()
        val bridge = py.getModule("igbrain.studio_bridge")
        val raw = bridge.callAttr("get_channel_connection_status").toString()
        val json = JSONObject(raw)

        return StudioChannelStatus(
            connected = json.optBoolean("connected", false),
            channelFound = json.optBoolean("channel_found", false),
            channelId = json.optString("channel_id", "").ifEmpty { null },
            channelName = json.optString("channel_name", "").ifEmpty { null },
            subscribers = json.optString("subscribers", "0"),
            totalViews = json.optString("total_views", "0"),
            videoCount = json.optString("video_count", "0"),
            uploadTokenPresent = json.optBoolean("upload_token_present", false),
            manualOnly = json.optBoolean("manual_only", true),
            autoPublish = json.optBoolean("auto_publish", false),
            agentPublish = json.optBoolean("agent_publish", false),
        )
    }
}
