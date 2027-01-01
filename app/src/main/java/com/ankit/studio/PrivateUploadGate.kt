package com.ankit.studio

object StudioSecurityLocks {
    const val MANUAL_ONLY = true
    const val AUTO_PUBLISH = false
    const val AGENT_PUBLISH = false
    const val EXPECTED_CHANNEL_ID = "UCTGDbnoOFlhkW8D1IUrvfFsA"
}

data class PrivateUploadSession(
    val channelId: String,
    val sha256: String,
    val videoPath: String,
    val privacyStatus: String = "private",
    val status: String = "STAGED_MANUAL_ONLY"
)

class PrivateUploadGate {
    fun stagePrivateResumableUpload(
        channelId: String,
        sha256: String,
        videoPath: String,
        dryRunPassed: Boolean,
        privacyStatus: String
    ): Result<PrivateUploadSession> {
        if (!StudioSecurityLocks.MANUAL_ONLY || StudioSecurityLocks.AUTO_PUBLISH || StudioSecurityLocks.AGENT_PUBLISH) {
            return Result.failure(IllegalStateException("JAIL_LOCK_VIOLATION"))
        }
        if (!dryRunPassed || channelId != StudioSecurityLocks.EXPECTED_CHANNEL_ID || privacyStatus != "private") {
            return Result.failure(IllegalStateException("GATE_NOT_SATISFIED"))
        }
        return Result.success(
            PrivateUploadSession(
                channelId = channelId,
                sha256 = sha256,
                videoPath = videoPath,
                privacyStatus = "private",
                status = "READY_FOR_MANUAL_RESUMABLE_SESSION"
            )
        )
    }
}
