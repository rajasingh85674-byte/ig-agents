# MEMORY.md: project memory
Last updated: 2026-12-24

## Project
Instagram agents, developed and run from Android/Termux.

## User constraints
- Mobile-first and lightweight.
- No scraping.
- Human-in-the-loop Instagram publishing: nothing is posted without explicit approval.
- Do not assume models can be installed locally on Android/Termux.

## Rules for the assistant
- Read MEMORY.md, then state.json, before any work.
- Never claim to have read or saved a file you cannot see. Ask for it.
- No API keys or tokens in the repo; use environment variables.
- Take model IDs and endpoints only from config/models.json and env.
- Proposed (confirm): use only official Instagram APIs for publishing.
- At the end of a session, output the updated MEMORY.md and state.json.

## Current architecture
- config/models.json: roles "primary" (planning, coding), "fast" (captions, formatting), "fallback".
- Models are called over remote HTTP endpoints.
- config_loader.py loads config; core/llm_client.py calls models over HTTP.
- analytics_agent ranks data/reels.json (or state.json "reels") and sets winner_reel.
- planner_agent adds a "pending" brief to review_queue.
- core/review_cli.py lists, shows, edits, approves, rejects (with timestamps). Nothing publishes yet.
- planner briefs include caption and hashtags.
- publisher_agent exports approved items to data/exports/ID/ (no auto-posting).
- instagram_publisher is optional Graph API posting: dry run by default; needs --publish --confirm ID.
- .github/workflows/pipeline.yml runs tests and a dry run; it never posts.
- core/voice_status.py logs stage status to data/voice_log.txt; TTS is opt-in (VOICE_TTS=termux|api, VOICE_LANG).
- animator_agent is a stub for an external video API.

## Completed
- [x] MEMORY.md
- [x] config/models.json
- [x] CONTEXT_BOOTSTRAP_PROMPT.md

## Pending
- [ ] Set environment variables with real endpoints, keys and model IDs
- [x] state.json
- [x] config_loader.py (with tests)
- [x] Step 1 folders: agents, core, data, tests
- [x] Step 2: core/llm_client.py, core/store.py, agents/analytics_agent.py, agents/planner_agent.py
- [ ] Test with real model endpoints and real Reel data
- [ ] Define remaining agents
- [x] Step 3: core/review_cli.py (approval step)
- [x] Step 4: publisher_agent.py (export only), animator_agent.py (stub)
- [x] Step 5: agents/instagram_publisher.py, pipeline.yml
- [x] Step 6: core/voice_status.py wired into stage commands; final_bundle.zip
- [x] core/live_check.py, RUNBOOK.md, final_verified.zip (offline tests only)
- [x] Offline tests passed in Termux (21, reported by user)
- [x] setup_env.sh, GitHub steps, ig_agents_complete.zip
- [x] main.py (Kivy UI), buildozer.spec, apk.yml (APK not yet built)
- [ ] Run live checks in Termux with real credentials
- [x] APK built in GitHub Actions (user report)
- [ ] Fix startup crash (error screen + crash.log added; cause not yet known)
- [ ] Verify Instagram API access, host and version with a real professional account
- [ ] Choose a video API and connect animator_agent
