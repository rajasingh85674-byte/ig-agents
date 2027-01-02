package com.ankit.studio

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

data class StudioAgent(
    val id: String,
    val name: String,
    val role: String,
    val online: Boolean = false,
    val lastReply: String = ""
)

interface BridgeClient {
    fun pingStatus(): Boolean
    fun fetchLibrary(): List<String>
    fun askAgent(agentId: String, prompt: String): String
    fun queueApprovedUpload(approved: Boolean): String
}

private fun initialAgents(): List<StudioAgent> = listOf(
    StudioAgent("script", "Script Agent", "Hindi Hook & Comedy"),
    StudioAgent("voice", "Voice Agent", "hi-IN Narration"),
    StudioAgent("visual", "Visual Agent", "Shorts & Thumbnails"),
    StudioAgent("qa", "QA Agent", "Safety & Metadata")
)

@Composable
fun StudioDashboard(
    client: BridgeClient,
    modifier: Modifier = Modifier
) {
    val scope = rememberCoroutineScope()
    var search by remember { mutableStateOf("") }
    var bridgeStatus by remember { mutableStateOf("CHECKING") }
    var manualApproved by remember { mutableStateOf(false) }
    var uploadStatus by remember { mutableStateOf("MANUAL_ONLY=True | AUTO_PUBLISH=False | AGENT_PUBLISH=False") }
    var videos by remember { mutableStateOf<List<String>>(emptyList()) }
    var agents by remember { mutableStateOf(initialAgents()) }
    var drafts by remember { mutableStateOf<Map<String, String>>(emptyMap()) }

    LaunchedEffect(Unit) {
        val ok = withContext(Dispatchers.IO) {
            runCatching { client.pingStatus() }.getOrDefault(false)
        }
        bridgeStatus = if (ok) "ONLINE" else "OFFLINE"
        agents = agents.map { currentAgent: StudioAgent ->
            currentAgent.copy(online = ok)
        }
        videos = withContext(Dispatchers.IO) {
            runCatching { client.fetchLibrary() }.getOrDefault(emptyList())
        }
    }

    val filteredVideos = videos.filter { it.isBlank() || it.contains(search, ignoreCase = true) }
    val filteredAgents = agents.filter {
        search.isBlank() ||
            it.name.contains(search, ignoreCase = true) ||
            it.role.contains(search, ignoreCase = true)
    }

    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text(
            text = "Ankit Studio — Single AI Brain",
            fontSize = 20.sp,
            fontWeight = FontWeight.Bold
        )

        Text(
            text = "Bridge: $bridgeStatus | $uploadStatus",
            color = if (bridgeStatus == "ONLINE") Color(0xFF2E7D32) else Color(0xFFC62828),
            fontWeight = FontWeight.Medium
        )

        OutlinedTextField(
            value = search,
            onValueChange = { search = it },
            modifier = Modifier.fillMaxWidth(),
            singleLine = true,
            placeholder = { Text("Search videos and agents") }
        )

        LazyColumn(
            modifier = Modifier.weight(1f),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            items(filteredAgents, key = { it.id }) { agent ->
                val promptText = drafts[agent.id].orEmpty()
                Surface(
                    shape = RoundedCornerShape(12.dp),
                    tonalElevation = 2.dp,
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Column(
                        modifier = Modifier.padding(12.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text(
                            text = "${agent.name} (${if (agent.online) "ONLINE" else "OFFLINE"})",
                            fontWeight = FontWeight.SemiBold,
                            color = if (agent.online) Color(0xFF1B5E20) else Color(0xFF757575)
                        )
                        Text(text = agent.role, fontSize = 13.sp)

                        OutlinedTextField(
                            value = promptText,
                            onValueChange = { updated ->
                                drafts = drafts + (agent.id to updated)
                            },
                            modifier = Modifier.fillMaxWidth(),
                            placeholder = { Text("Ask ${agent.name} (hi-IN)") }
                        )

                        Button(
                            onClick = {
                                val msg = promptText.ifBlank { "Generate Hindi hook" }
                                scope.launch {
                                    val reply = withContext(Dispatchers.IO) {
                                        runCatching { client.askAgent(agent.id, msg) }
                                            .getOrElse { err -> "Error: ${err.message}" }
                                    }
                                    agents = agents.map { currentAgent: StudioAgent ->
                                        if (currentAgent.id == agent.id) {
                                            return@map currentAgent.copy(lastReply = reply)
                                        } else {
                                            return@map currentAgent
                                        }
                                    }
                                }
                            }
                        ) {
                            Text("Send to ${agent.name}")
                        }

                        if (agent.lastReply.isNotBlank()) {
                            Text(text = "Reply: ${agent.lastReply}")
                        }
                    }
                }
            }

            items(filteredVideos) { vid ->
                Surface(
                    shape = RoundedCornerShape(8.dp),
                    tonalElevation = 1.dp,
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text(
                        text = vid,
                        modifier = Modifier.padding(10.dp)
                    )
                }
            }
        }

        Surface(
            shape = RoundedCornerShape(12.dp),
            tonalElevation = 3.dp,
            modifier = Modifier.fillMaxWidth()
        ) {
            Column(
                modifier = Modifier.padding(12.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Text(
                    text = "Manual Approval Gate",
                    color = Color(0xFF1565C0),
                    fontWeight = FontWeight.Bold
                )
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    Checkbox(
                        checked = manualApproved,
                        onCheckedChange = { manualApproved = it }
                    )
                    Text(
                        text = "I manually verified this upload",
                        color = if (manualApproved) Color(0xFF2E7D32) else Color.Unspecified
                    )
                }
                Button(
                    enabled = manualApproved && bridgeStatus == "ONLINE",
                    onClick = {
                        scope.launch {
                            val res = withContext(Dispatchers.IO) {
                                runCatching { client.queueApprovedUpload(manualApproved) }
                                    .getOrElse { err -> "Blocked: ${err.message}" }
                            }
                            uploadStatus = res
                        }
                    },
                    colors = ButtonDefaults.buttonColors(
                        containerColor = MaterialTheme.colorScheme.primary
                    )
                ) {
                    Text("Queue Approved Upload")
                }
            }
        }
    }
}
