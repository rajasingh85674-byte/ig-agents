package com.ankit.studio

import android.content.Context
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform

class StudioChannelBridge(private val appContext: Context) {

    init {
        if (!Python.isStarted()) {
            Python.start(AndroidPlatform(appContext))
        }
    }

    fun runGatedUploadDryRun(
        manifestPath: String,
        userConfirmed: Boolean,
        dualFlagApproved: Boolean
    ): String {
        val py = Python.getInstance()
        val module = py.getModule("igbrain.studio_bridge")
        return module
            .callAttr("gated_upload_draft", manifestPath, userConfirmed, dualFlagApproved, true)
            .toString()
    }
}
