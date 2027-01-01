from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

AGENTS = {
    "ceo": "Main CEO Agent",
    "animated_video": "Animated Video Generator Agent",
    "qa_guard": "QA & Guard Agent",
    "publisher": "Publisher Bridge Agent",
}

def route_agent(agent_id: str, message: str) -> dict:
    msg = str(message or "").strip()
    if not msg:
        return {"ok": False, "error": "Please enter a message."}
    if agent_id not in AGENTS:
        raise ValueError(f"Unknown agent: {agent_id}")

    if agent_id == "ceo":
        return {
            "role": AGENTS[agent_id],
            "message": msg,
            "delegation": ["animated_video", "qa_guard", "publisher"],
            "next_action": "WAITING_FOR_USER_REVIEW",
        }
    if agent_id == "animated_video":
        return {
            "role": AGENTS[agent_id],
            "message": msg,
            "render_engine": "render_real_edit.py",
            "manifest": str(ROOT / "assets" / "cast_manifest.json"),
            "output": "/sdcard/DCIM/AnkitStudio/",
        }
    if agent_id == "qa_guard":
        return {
            "role": AGENTS[agent_id],
            "message": msg,
            "auto_publish_allowed": False,
            "requires_manual_approval": True,
        }
    return {
        "role": AGENTS[agent_id],
        "message": msg,
        "bridge": "127.0.0.1:8766",
        "upload_requires_confirmation": True,
    }
