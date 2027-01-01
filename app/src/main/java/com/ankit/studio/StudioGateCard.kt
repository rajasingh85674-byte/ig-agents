package com.ankit.studio

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

@Composable
fun StudioGateCard(
    state: StudioGateUiState,
    manifestPath: String,
    onToggleUserConfirmed: (Boolean) -> Unit,
    onToggleDualFlag: (Boolean) -> Unit,
    onRunDryRun: (String) -> Unit
) {
    Card(modifier = Modifier.fillMaxWidth().padding(16.dp)) {
        Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text("Ankit Panika — Manual-Only Gate", style = MaterialTheme.typography.titleMedium)
            Text("Channel: ${state.expectedChannelId}", style = MaterialTheme.typography.bodySmall)
            Text("Locks: MANUAL_ONLY=true | AUTO_PUBLISH=false | AGENT_PUBLISH=false", style = MaterialTheme.typography.bodySmall)

            Row(verticalAlignment = Alignment.CenterVertically) {
                Checkbox(checked = state.userConfirmed, onCheckedChange = onToggleUserConfirmed)
                Text("Manual user confirmation")
            }
            Row(verticalAlignment = Alignment.CenterVertically) {
                Checkbox(checked = state.dualFlagApproved, onCheckedChange = onToggleDualFlag)
                Text("Dual-flag manifest approval")
            }

            Button(
                onClick = { onRunDryRun(manifestPath) },
                enabled = !state.isLoading && state.userConfirmed && state.dualFlagApproved
            ) {
                Text(if (state.isLoading) "Verifying..." else "Run Gated Dry-Run")
            }

            if (state.dryRunPassed) {
                Text(
                    "DRY_RUN PASSED • privacy=${state.privacyStatus} • upload_called=${state.uploadCalled}",
                    color = MaterialTheme.colorScheme.primary
                )
                state.sha256?.let { Text("SHA-256: $it", style = MaterialTheme.typography.bodySmall) }
            } else if (state.errorReason != null) {
                Text("Blocked: ${state.errorReason}", color = MaterialTheme.colorScheme.error)
            }
        }
    }
}
