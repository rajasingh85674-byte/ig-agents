# ig-agents-check — 5-Agent Manual-Only Architecture
- Bridge: 127.0.0.1:8766 (pipeline.run_server)
- Android: BridgeComposerAdapter + BridgeModels.kt
- Publishing Mode: MANUAL_ONLY (auto_publish_allowed=false always)
- Agents: planner -> video_generator -> metadata -> studio -> gatekeeper
- Queue: jobs/{incoming,processing,completed,failed} with atomic temp+rename writes
