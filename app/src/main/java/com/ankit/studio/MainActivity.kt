package com.ankit.studio

import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val bridge = StudioChannelBridge(applicationContext)
        val uploadGate = PrivateUploadGate()
        val viewModel = ViewModelProvider(
            this,
            object : ViewModelProvider.Factory {
                @Suppress("UNCHECKED_CAST")
                override fun <T : ViewModel> create(modelClass: Class<T>): T {
                    return StudioViewModel(bridge) as T
                }
            }
        )[StudioViewModel::class.java]

        setContent {
            MaterialTheme {
                val state by viewModel.uiState.collectAsState()
                var stagedInfo by remember { mutableStateOf<String?>(null) }

                Column(modifier = Modifier.padding(8.dp)) {
                    StudioScreen(
                        viewModel = viewModel,
                        manifestPath = "drafts/sample.json",
                        onStartPrivateResumableUpload = { channelId, sha256, videoPath ->
                            val result = uploadGate.stagePrivateResumableUpload(
                                channelId = channelId,
                                sha256 = sha256,
                                videoPath = videoPath,
                                dryRunPassed = state.dryRunPassed,
                                privacyStatus = state.privacyStatus
                            )
                            result.onSuccess { session ->
                                stagedInfo = "Staged private: ${session.status} (${session.sha256.take(12)}...)"
                                Toast.makeText(this@MainActivity, stagedInfo, Toast.LENGTH_SHORT).show()
                            }.onFailure { err ->
                                stagedInfo = "Blocked: ${err.message}"
                            }
                        }
                    )
                    stagedInfo?.let {
                        Text(text = it, modifier = Modifier.padding(horizontal = 16.dp))
                    }
                }
            }
        }
    }
}
