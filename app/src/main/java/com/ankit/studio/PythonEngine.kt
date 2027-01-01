package com.ankit.studio

import android.content.Context
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform

class PythonEngine(private val context: Context) {

    fun start() {
        if (!Python.isStarted()) {
            Python.start(AndroidPlatform(context))
        }
    }

    private fun module() = Python.getInstance().getModule("igbrain.android_api")

    private fun dataDir(): String = context.filesDir.absolutePath

    fun getStatus(): String {
        start()
        return module().callAttr("get_status", dataDir()).toString()
    }

    fun setupCheck(): String {
        start()
        return module().callAttr("setup_check", dataDir()).toString()
    }

    fun compileProject(): String {
        start()
        return module().callAttr("compile_project", dataDir()).toString()
    }

    fun getHistory(): String {
        start()
        return module().callAttr("get_history", dataDir()).toString()
    }

    fun prepareComedy0002(): String {
        start()
        return module().callAttr("prepare_comedy_0002", dataDir()).toString()
    }

    fun inspectApprovedQueue(): String {
        start()
        return module().callAttr("inspect_approved_queue", dataDir()).toString()
    }
}
