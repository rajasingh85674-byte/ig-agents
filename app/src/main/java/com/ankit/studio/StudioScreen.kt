package com.ankit.studio

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

@Composable
fun StudioScreen(
    viewModel: StudioViewModel,
    manifestPath: String = "drafts/sample.json",
    onStartPrivateResumableUpload: (channelId: String, sha256: String, videoPath: String) -> Unit = { _, _, _ -> }
) {
    val state by viewModel.uiState.collectAsState()
    val canStagePrivateUpload = state.dryRunPassed &&
        state.actualChannelId == state.expectedChannelId &&
        state.privacyStatus == "private" &&
        !state.uploadCalled &&
        state.sha256 != null &&
        state.videoPath != null

    Column(modifier = Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        StudioGateCard(
            state = state,
            manifestPath = manifestPath,
            onToggleUserConfirmed = viewModel::setUserConfirmed,
            onToggleDualFlag = viewModel::setDualFlagApproved,
            onRunDryRun = viewModel::runGatedDryRun
        )

        Button(
            onClick = {
                val sha = state.sha256
                val path = state.videoPath
                val channel = state.actualChannelId
                if (canStagePrivateUpload && sha != null && path != null && channel != null) {
                    onStartPrivateResumableUpload(channel, sha, path)
                }
            },
            enabled = canStagePrivateUpload,
            modifier = Modifier.fillMaxWidth()
        ) {
            Text(
                if (canStagePrivateUpload) "Stage Private Resumable Upload (Manual)"
                else "Private Upload Locked (Complete Dry-Run Gate)"
            )
        }
    }
}
