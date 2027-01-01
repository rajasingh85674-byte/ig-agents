import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def build_package(topic: str, manual_approved: bool = False) -> dict:
    # 1. Trend Scout (placeholder for official API / user-supplied signals)
    trends = [topic, f"{topic} comedy short", f"{topic} twist"]
    # 2. Script Brain
    script = {
        "hook": f"{trends[0]} — 3 second twist!",
        "beats": [
            {"t": "0-3s", "line": "Setup", "visual": "character_intro"},
            {"t": "3-12s", "line": "Escalation", "visual": "reaction_zoom"},
            {"t": "12-18s", "line": "Punchline", "visual": "freeze_caption"},
        ],
    }
    # 3. Scene Planner (feeds render_real_edit.py)
    render_job = {
        "output_dir": "/sdcard/DCIM/AnkitStudio",
        "script": script,
        "engine": "render_real_edit.py",
    }
    # 4. QA & Policy Guard
    qa = {
        "duplicate_check": "pending_history_check",
        "auto_publish_allowed": bool(manual_approved),
    }
    # 5. Publisher Controller (queues only; does not bypass manual approval)
    publish_job = {
        "queue_module": "pipeline/yt_upload_queue.py",
        "uploader_module": "pipeline/youtube_upload.py",
        "status": "READY_FOR_MANUAL_REVIEW" if not manual_approved else "APPROVED_FOR_QUEUE",
        "render_job": render_job,
        "qa": qa,
    }
    out = ROOT / "agents" / "last_package.json"
    out.write_text(json.dumps(publish_job, indent=2, ensure_ascii=False))
    return publish_job

if __name__ == "__main__":
    pkg = build_package("desi office comedy", manual_approved=False)
    print(json.dumps(pkg, indent=2, ensure_ascii=False))
