import json, os, time
from pathlib import Path

ENV_PATH = Path.home() / "ankit-studio-apk/.env.swarm"
STATE_PATH = Path.home() / "ankit-studio-apk/agents_state.json"

def load_env_names(path: Path):
    active = {}
    if not path.exists():
        return active
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        active[k.strip()] = bool(v.strip())
    return active

AGENTS = [
    ("gemini_writer", "Gemini Writer", "GEMINI_API_KEY", "Comedy script & hooks"),
    ("gemini_critic", "Gemini Critic", "GEMINI_CRITIC_KEY", "Retention & policy review"),
    ("groq_fast", "Groq Worker", "GROQ_API_KEY", "Fast title/tag drafts"),
    ("openrouter_free", "OpenRouter Free", "OPENROUTER_API_KEY", "Backup free-tier reasoning"),
    ("openai_compat", "OpenAI Slot", "OPENAI_API_KEY", "Optional extra slot"),
    ("hf_worker", "Hugging Face", "HF_TOKEN", "Skipped/pending if 403"),
    ("local_llm", "Local LLM", "LOCAL_LLM_URL", "Offline/Termux replies"),
]

env_status = load_env_names(ENV_PATH)
state = {}
if STATE_PATH.exists():
    state = json.loads(STATE_PATH.read_text())

print("=== SWARM STATUS: क्या काम कर रहे हो? ===")
for agent_id, label, env_key, default_task in AGENTS:
    configured = env_status.get(env_key, False)
    entry = state.get(agent_id, {
        "status": "ready" if configured else "unconfigured",
        "task": default_task,
        "last_note": "Waiting for first swarm run",
        "updated_at": int(time.time()),
    })
    state[agent_id] = entry
    mark = "READY" if configured else "SKIP"
    print(f"[{mark}] {label} ({env_key}) -> {entry['status']} | Task: {entry['task']} | Note: {entry['last_note']}")

STATE_PATH.write_text(json.dumps(state, indent=2, ensure_ascii=False))
