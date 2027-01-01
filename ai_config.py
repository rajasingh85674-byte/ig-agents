import os, json

ROOT = os.path.dirname(os.path.abspath(__file__))

# App UI me koi API key nahi; code-level defaults + local non-git overrides
AI_SLOTS = {
    "script":  {"provider": "local_fallback", "model": "template_v1", "timeout": 20},
    "visual":  {"provider": "local_fallback", "model": "motion_9x16", "timeout": 30},
    "voice":   {"provider": "local_fallback", "model": "tts_safe",    "timeout": 30},
    "editor":  {"provider": "ffmpeg_local",   "model": " libx264_aac", "timeout": 120},
    "qa":      {"provider": "ffprobe_check",  "model": "stream_guard", "timeout": 15},
}

def load_local_keys():
    keys = {}
    # 1) Optional untracked python dict file (never commit)
    py_secrets = os.path.join(ROOT, ".secrets_local.py")
    if os.path.exists(py_secrets):
        ns = {}
        try:
            with open(py_secrets, encoding="utf-8") as f:
                exec(f.read(), ns)
            if isinstance(ns.get("API_KEYS"), dict):
                keys.update(ns["API_KEYS"])
        except Exception:
            pass
    # 2) Optional untracked env file
    for env_name in (".ig_env", ".env"):
        p = os.path.join(ROOT, env_name)
        if os.path.exists(p):
            try:
                with open(p, encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if not line or line.startswith("#") or "=" not in line:
                            continue
                        k, v = line.split("=", 1)
                        keys.setdefault(k.strip(), v.strip().strip('"').strip("'"))
            except Exception:
                pass
    # 3) Process env highest priority
    for k in ("OPENAI_API_KEY", "GEMINI_API_KEY", "GROQ_API_KEY", "ELEVENLABS_API_KEY"):
        if os.environ.get(k):
            keys[k] = os.environ[k]
    return keys

def has_key(name):
    v = load_local_keys().get(name, "")
    return bool(v and "YOUR_" not in v and "PASTE" not in v)

FEATURES = {
    "PIPELINE_ENABLED": True,
    "LLM_SCRIPT_ENABLED": True,
    "ENGAGEMENT_DRY_RUN": True,
    "PUBLISH_HOLD": False,
}
