package com.ankit.studio

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject

data class StudioGateUiState(
    val isLoading: Boolean = false,
    val expectedChannelId: String = "UCTGDbnoOFlhkW8D1IUrvfFsA",
    val actualChannelId: String? = null,
    val privacyStatus: String = "private",
    val sha256: String? = null,
    val videoPath: String? = null,
    val dryRunPassed: Boolean = false,
    val uploadCalled: Boolean = false,
    val errorReason: String? = null,
    val userConfirmed: Boolean = false,
    val dualFlagApproved: Boolean = false
)

class StudioViewModel(
    private val bridge: StudioChannelBridge
) : ViewModel() {

    private val _uiState = MutableStateFlow(StudioGateUiState())
    val uiState: StateFlow<StudioGateUiState> = _uiState.asStateFlow()

    fun setUserConfirmed(value: Boolean) {
        _uiState.value = _uiState.value.copy(userConfirmed = value, dryRunPassed = false)
    }

    fun setDualFlagApproved(value: Boolean) {
        _uiState.value = _uiState.value.copy(dualFlagApproved = value, dryRunPassed = false)
    }

    fun runGatedDryRun(manifestPath: String) {
        val current = _uiState.value
        if (!current.userConfirmed || !current.dualFlagApproved) {
            _uiState.value = current.copy(errorReason = "DUAL_APPROVAL_REQUIRED")
            return
        }

        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true, errorReason = null)
            val rawJson = withContext(Dispatchers.IO) {
                bridge.runGatedUploadDryRun(
                    manifestPath = manifestPath,
                    userConfirmed = true,
                    dualFlagApproved = true
                )
            }

            val json = JSONObject(rawJson)
            val ok = json.optBoolean("ok", false)
            val channelId = json.optString("channel_id", "")
            val privacy = json.optString("privacy_status", "private")
            val uploadCalled = json.optBoolean("upload_called", true)
            val verified = ok &&
                channelId == _uiState.value.expectedChannelId &&
                privacy == "private" &&
                !uploadCalled

            _uiState.value = _uiState.value.copy(
                isLoading = false,
                actualChannelId = channelId.ifBlank { null },
                privacyStatus = privacy,
                sha256 = json.optString("sha256").ifBlank { null },
                videoPath = json.optString("video_path").ifBlank { null },
                uploadCalled = uploadCalled,
                dryRunPassed = verified,
                errorReason = if (verified) null else json.optString("reason", "DRY_RUN_FAILED")
            )
        }
    }
}
