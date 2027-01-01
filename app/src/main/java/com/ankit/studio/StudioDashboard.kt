package com.ankit.studio

import androidx.compose.foundation.background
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
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private val Bg = Color(0xFF0F0F0F)
private val CardBg = Color(0xFF202020)
private val Accent = Color(0xFFFF0033)
private val Online = Color(0xFF00E676)
private val Secondary = Color(0xFFAAAAAA)

data class StudioAgent(
    val id: String,
    val name: String,
    val description: String,
    val online: Boolean,
    val lastReply: String
)

@Composable
fun StudioDashboard(
    client: BridgeClient = remember { BridgeClient() }
) {
    var selectedTab by remember { mutableStateOf("Home") }
    var search by remember { mutableStateOf("") }
    var bridgeStatus by remember { mutableStateOf("CHECKING") }
    var queueCount by remember { mutableStateOf(0) }
    var videos by remember { mutableStateOf(listOf<String>()) }
    var manualApproved by remember { mutableStateOf(false) }

    var agents by remember {
        mutableStateOf(
            listOf(
                StudioAgent("trend", "Trend & Script Agent", "Viral ideas, hooks & dialogues", false, "Waiting for topic"),
                StudioAgent("scene", "Scene & 9-Part Remake Agent", "60m -> 9 parts & cast", false, "Ready for remake"),
                StudioAgent("qa", "QA & Guard Agent", "Auto publish locked (false)", false, "Manual review required"),
                StudioAgent("pub", "Publisher Bridge Agent", "127.0.0.1:8766 status", false, "Awaiting approval")
            )
        )
    }
    var drafts by remember { mutableStateOf(mutableMapOf<String, String>()) }
    val scope = rememberCoroutineScope()

    LaunchedEffect(Unit) {
        while (true) {
            val ok = withContext(Dispatchers.IO) { client.pingStatus() }
            bridgeStatus = if (ok) "CONNECTED" else "DISCONNECTED"
            agents = agents.map { currentAgent: StudioAgent -> currentAgent.copy(online = ok) } else {
        currentAgent
    }
}
            if (ok) {
                val list = withContext(Dispatchers.IO) { client.fetchLibrary() }
                videos = list
                queueCount = list.size
            }
            delay(10_000)
        }
    }

    Scaffold(
        containerColor = Bg,
        bottomBar = {
            NavigationBar(containerColor = CardBg) {
                listOf("Home", "Studio Queue", "Library", "AI Agents", "Approvals").forEach { tab ->
                    NavigationBarItem(
                        selected = selectedTab == tab,
                        onClick = { selectedTab = tab },
                        icon = { Text(tab.take(1)) },
                        label = { Text(tab, maxLines = 1) }
                    )
                }
            }
        }
    ) { padding ->
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(horizontal = 16.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            item {
                Spacer(Modifier.height(8.dp))
                Text("ANKIT STUDIO", color = Color.White, fontSize = 24.sp, fontWeight = FontWeight.Bold)
                Text("AI YOUTUBE CONTROL CENTER", color = Secondary, fontSize = 11.sp)
            }

            item {
                OutlinedTextField(
                    value = search,
                    onValueChange = { search = it },
                    modifier = Modifier.fillMaxWidth(),
                    placeholder = { Text("Search videos and agents") },
                    singleLine = true,
                    shape = RoundedCornerShape(14.dp)
                )
            }

            item {
                Surface(color = CardBg, shape = RoundedCornerShape(14.dp), modifier = Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Box(
                                Modifier
                                    .size(10.dp)
                                    .background(if (bridgeStatus == "CONNECTED") Online else Accent, RoundedCornerShape(50))
                            )
                            Spacer(Modifier.width(8.dp))
                            Text("BRIDGE: $bridgeStatus", color = Color.White, fontWeight = FontWeight.Bold)
                        }
                        Text("Queue: $queueCount  |  Agents: 4  |  Auto Publish: OFF", color = Secondary, fontSize = 13.sp)
                    }
                }
            }

            if (selectedTab == "Home" || selectedTab == "Library") {
                item { Text("LOCAL VIDEO LIBRARY", color = Color.White, fontWeight = FontWeight.Bold) }
                items(videos.filter { search.isBlank() || it.contains(search, true) }) { vid ->
                    Surface(color = CardBg, shape = RoundedCornerShape(12.dp), modifier = Modifier.fillMaxWidth()) {
                        Row(Modifier.padding(12.dp), horizontalArrangement = Arrangement.SpaceBetween) {
                            Text(vid, color = Color.White)
                            Text("MP4", color = Online)
                        }
                    }
                }
            }

            if (selectedTab == "Home" || selectedTab == "AI Agents") {
                item { Text("AI AGENTS (4)", color = Color.White, fontSize = 18.sp, fontWeight = FontWeight.Bold) }
                items(agents.filter { search.isBlank() || it.name.contains(search, true) }) { agent ->
                    val input = drafts[agent.id] ?: ""
                    Surface(color = CardBg, shape = RoundedCornerShape(14.dp), modifier = Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                Text(agent.name, color = Color.White, fontWeight = FontWeight.Bold)
                                Text(if (agent.online) "ONLINE" else "OFFLINE", color = if (agent.online) Online else Accent)
                            }
                            Text(agent.lastReply, color = Secondary, fontSize = 13.sp)
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                OutlinedTextField(
                                    value = input,
                                    onValueChange = { drafts = drafts.toMutableMap().apply { put(agent.id, it) } },
                                    modifier = Modifier.weight(1f),
                                    placeholder = { Text("Ask ${agent.name.substringBefore(" ")}...") },
                                    singleLine = true
                                )
                                Spacer(Modifier.width(8.dp))
                                Button(
                                    onClick = {
                                        val msg = input.trim()
                                        if (msg.isNotEmpty()) {
                                            drafts = drafts.toMutableMap().apply { put(agent.id, "") }
                                            scope.launch {
                                                val reply = withContext(Dispatchers.IO) { client.askAgent(agent.id, msg) }
                                                agents = agents.map { currentAgent: StudioAgent ->
    if (currentAgent.id == agent.id) {
        currentAgent.copy(lastReply = reply)
    } else {
        currentAgent
    }
}
                                            }
                                        }
                                    },
                                    colors = ButtonDefaults.buttonColors(containerColor = Accent)
                                ) { Text("Send") }
                            }
                        }
                    }
                }
            }

            if (selectedTab == "Approvals") {
                item {
                    Surface(color = CardBg, shape = RoundedCornerShape(14.dp), modifier = Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Text("MANUAL UPLOAD APPROVAL", color = Color.White, fontWeight = FontWeight.Bold)
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Checkbox(checked = manualApproved, onCheckedChange = { manualApproved = it })
                                Text("I reviewed the MP4 in DCIM/AnkitStudio", color = Color.White)
                            }
                            Button(
                                enabled = manualApproved && bridgeStatus == "CONNECTED",
                                onClick = {
                                    scope.launch {
                                        withContext(Dispatchers.IO) { client.queueApprovedUpload(true) }
                                    }
                                },
                                colors = ButtonDefaults.buttonColors(containerColor = Accent)
                            ) { Text("Queue Approved Upload") }
                        }
                    }
                }
            }
        }
    }
}

interface BridgeClient {
    fun pingStatus(): Boolean
    fun fetchLibrary(): List<String>
    fun askAgent(agentId: String, prompt: String): String
    fun queueApprovedUpload(approved: Boolean): String
}
