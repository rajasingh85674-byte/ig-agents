import json
import os
import subprocess
import sys
from pathlib import Path

BASE = Path.home() / "ankit-studio-apk"
BUS = BASE / "swarm_bus.jsonl"
VIDEO = "/data/data/com.termux/files/home/storage/downloads/agent_final_real_edit.mp4"

def upload_is_blocked() -> bool:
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

def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--upload"]
    force_upload = "--upload" in sys.argv[1:]
    transcript = " ".join(args).strip()
    if not transcript:
        res = subprocess.run(["termux-speech-to-text"], capture_output=True, text=True)
        transcript = res.stdout.strip()

    print(f"VOICE_CMD: {transcript}")
    subprocess.run(["python3", str(BASE / "render_characters_pack.py")], check=True)

    if not force_upload and upload_is_blocked():
        print("UPLOAD_SKIPPED: YouTube upload gated/deferred (use --upload and SKIP_YT_UPLOAD=0 after quota reset).")
        return

    subprocess.run(["python3", str(BASE / "upload_yt.py"), VIDEO], check=True)

if __name__ == "__main__":
    main()
