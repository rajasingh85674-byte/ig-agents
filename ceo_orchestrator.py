import json
import os
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

BASE = Path.home() / "ankit-studio-apk"
BUS = BASE / "swarm_bus.jsonl"
QUEUE_FILE = BASE / "build_work" / "daily_upload_queue.json"
VIDEO = "/data/data/com.termux/files/home/storage/downloads/agent_final_real_edit.mp4"

def quota_blocked() -> bool:
    if os.environ.get("SKIP_YT_UPLOAD", "1") == "1":
        return True
    if not BUS.exists():
        return False
    for line in reversed(BUS.read_text(encoding="utf-8").splitlines()):
        if not line.strip():
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("reason") == "uploadLimitExceeded" or ev.get("stage") == "deferred":
            return True
    return False

def schedule_morning_slots(count: int, topic: str) -> list:
    QUEUE_FILE.parent.mkdir(parents=True, exist_ok=True)
    queue = json.loads(QUEUE_FILE.read_text(encoding="utf-8")) if QUEUE_FILE.exists() else []
    base_day = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    slots = ["07:00", "08:30", "10:00"][:max(1, min(3, count))]
    for slot in slots:
        queue.append({
            "scheduled_for": f"{base_day} {slot}",
            "topic": topic,
            "video": VIDEO,
            "status": "queued_quota_safe"
        })
    QUEUE_FILE.write_text(json.dumps(queue, ensure_ascii=False, indent=2), encoding="utf-8")
    return slots

def main() -> None:
    args = sys.argv[1:]
    count = 3
    if "--count" in args:
        idx = args.index("--count")
        if idx + 1 < len(args):
            count = int(args[idx + 1])
            del args[idx:idx + 2]
    topic = " ".join(args).strip() or "daily viral comedy reel"

    subprocess.run(["python3", str(BASE / "brain_script.py"), topic], check=True)
    subprocess.run(["python3", str(BASE / "render_characters_pack.py")], check=True)

    if quota_blocked():
        slots = schedule_morning_slots(count, topic)
        print(f"CEO_STATUS: QUEUED_FOR_MORNING slots={slots} (uploadLimitExceeded safe)")
        return

    for _ in range(max(1, min(3, count))):
        subprocess.run(["python3", str(BASE / "upload_yt.py"), VIDEO], check=True)
    print("CEO_STATUS: UPLOADED")

if __name__ == "__main__":
    main()
