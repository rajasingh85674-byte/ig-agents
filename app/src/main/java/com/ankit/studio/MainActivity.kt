package com.ankit.studio

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.remember

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val engine = PythonEngine(this)

        setContent {
            Surface(color = MaterialTheme.colorScheme.background) {
                val initialStatus = remember { engine.getStatus() }
                StudioDashboard(
                    initialStatus = initialStatus,
                    onSetupCheck = { engine.setupCheck() },
                    onCompileProject = { engine.compileProject() },
                    onGetHistory = { engine.getHistory() },
                    onPrepareComedy0002 = { engine.prepareComedy0002() },
                    onInspectApprovedQueue = { engine.inspectApprovedQueue() }
                )
            }
        }
    }
}
