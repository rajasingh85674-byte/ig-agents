import json
import os
import time
import urllib.request
from pathlib import Path
from pipeline.job_io import now_iso, write_json_atomic
from telegram.approval_buttons import build_review_keyboard
from telegram.command_parser import parse_command

REPO_ROOT = Path(__file__).resolve().parents[1]

def load_telegram_env() -> tuple[str, str, str]:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_ALLOWED_CHAT_ID", "").strip()
    user_id = os.getenv("TELEGRAM_ALLOWED_USER_ID", "").strip()
    if not token or not chat_id or not user_id:
        raise RuntimeError("Missing TELEGRAM_BOT_TOKEN, TELEGRAM_ALLOWED_CHAT_ID, or TELEGRAM_ALLOWED_USER_ID")
    return token, chat_id, user_id

def is_authorized(chat_id: str, user_id: str, allowed_chat: str, allowed_user: str) -> bool:
    return str(chat_id) == str(allowed_chat) and str(user_id) == str(allowed_user)

def send_message(token: str, chat_id: str, text: str, reply_markup: dict | None = None) -> None:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}
    if reply_markup:
        payload["reply_markup"] = json.dumps(reply_markup)
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20):
        pass

def enqueue_job_from_telegram(topic: str, user_id: str) -> Path:
    job_id = f"TG_{int(time.time())}"
    job = {
        "schema_version": "1.0",
        "job_id": job_id,
        "source": "telegram",
        "task": "create_comedy_video",
        "status": "CREATED",
        "next_agent": "planner",
        "created_at": now_iso(),
        "updated_at": now_iso(),
        "input": {
            "topic": topic or "Indian Village Comedy",
            "language": "Hindi",
            "duration": 30,
            "scenes": 4,
            "aspect_ratio": "9:16",
            "requested_by": user_id,
        },
        "output": {},
        "approval": {"approved": False, "approved_by": None},
        "auto_publish_allowed": False,
        "requires_manual_approval": True,
    }
    out_path = REPO_ROOT / "jobs" / "incoming" / f"{job_id}.json"
    write_json_atomic(out_path, job)
    return out_path

def poll_once(offset: int | None = None) -> int | None:
    token, allowed_chat, allowed_user = load_telegram_env()
    url = f"https://api.telegram.org/bot{token}/getUpdates?timeout=25"
    if offset is not None:
        url += f"&offset={offset}"
    with urllib.request.urlopen(url, timeout=35) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    for upd in data.get("result", []):
        offset = upd["update_id"] + 1
        msg = upd.get("message") or {}
        chat_id = str((msg.get("chat") or {}).get("id", ""))
        user_id = str((msg.get("from") or {}).get("id", ""))
        if not is_authorized(chat_id, user_id, allowed_chat, allowed_user):
            continue
        parsed = parse_command(msg.get("text", ""))
        if parsed["action"] in ("create", "text_job"):
            path = enqueue_job_from_telegram(parsed["arg"] or parsed["raw"], user_id)
            send_message(token, chat_id, f"Queued: {path.name} (MANUAL_ONLY)")
        elif parsed["action"] == "status":
            proc_count = len(list((REPO_ROOT / "jobs" / "processing").glob("*.json")))
            send_message(token, chat_id, f"Processing jobs: {proc_count} | AUTO_PUBLISH: false")
        elif parsed["action"] == "help":
            send_message(token, chat_id, "/create <topic>, /status, /jobs, /queue, /approve <id>, /reject <id>")
    return offset

if __name__ == "__main__":
    off = None
    while True:
        try:
            off = poll_once(off)
        except Exception as exc:
            print("Gateway error:", exc)
            time.sleep(5)
