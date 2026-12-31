import json
import subprocess
import sys
from pathlib import Path

BASE = Path.home() / "ankit-studio-apk"
BUS = BASE / "swarm_bus.jsonl"

def upload_is_deferred() -> bool:
    if not BUS.exists():
        return False
    for line in reversed(BUS.read_text(encoding="utf-8").splitlines()):
        if not line.strip():
            continue
        ev = json.loads(line)
        if ev.get("reason") == "uploadLimitExceeded":
            return ev.get("stage") == "deferred"
    return False

def main() -> None:
    transcript = " ".join(sys.argv[1:]).strip()
    if not transcript:
        res = subprocess.run(["termux-speech-to-text"], capture_output=True, text=True)
        transcript = res.stdout.strip()

    print(f"VOICE_CMD: {transcript}")
    subprocess.run(["python3", str(BASE / "render_characters_pack.py")], check=True)

    if upload_is_deferred():
        print("UPLOAD_SKIPPED: YouTube uploadLimitExceeded active (deferred).")
        return

    video = "/data/data/com.termux/files/home/storage/downloads/agent_final_real_edit.mp4"
    subprocess.run(["python3", str(BASE / "upload_yt.py"), video], check=True)

if __name__ == "__main__":
    main()
