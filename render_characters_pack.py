import hashlib
import json
import subprocess
import time
from pathlib import Path

BASE = Path.home() / "ankit-studio-apk"
BANK_PATH = BASE / "characters_bank.json"
BUS_PATH = BASE / "swarm_bus.jsonl"
OUT_VIDEO = Path("/data/data/com.termux/files/home/storage/downloads/agent_final_real_edit.mp4")
WORK_DIR = BASE / "build_work"
WORK_DIR.mkdir(parents=True, exist_ok=True)

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def append_bus(event: dict) -> None:
    event["ts"] = int(time.time())
    with BUS_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")

def build_scene(idx: int, char: dict) -> Path:
    cid = char.get("id", f"c{idx:02d}") if isinstance(char, dict) else f"c{idx:02d}"
    name = char.get("name", cid) if isinstance(char, dict) else str(char)
    line = (char.get("sample_line", f"{name} ki comedy entry!") if isinstance(char, dict) else f"{name} ki comedy entry!")
    line = str(line).replace(":", " ").replace("'", "")
    clip = WORK_DIR / f"shot_{idx:02d}_{cid}.mp4"

    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "color=c=0x141824:s=1080x1920:d=3:r=30",
        "-f", "lavfi", "-i", f"sine=frequency={260 + (idx * 22)}:duration=3",
        "-vf", (
            "drawbox=x=60:y=320:w=960:h=1280:color=0x1f2937@0.9:t=fill,"
            f"drawtext=text='{cid} - {name}':fontcolor=white:fontsize=64:x=110:y=420,"
            f"drawtext=text='{line[:48]}':fontcolor=0xfbbf24:fontsize=42:x=110:y=560:box=1:boxcolor=black@0.5:boxborderw=16"
        ),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        str(clip)
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return clip

def main() -> None:
    bank_raw = json.loads(BANK_PATH.read_text(encoding="utf-8"))
    bank = bank_raw.get("characters", bank_raw) if isinstance(bank_raw, dict) else bank_raw
    clips = [build_scene(i, c) for i, c in enumerate(bank, start=1)]
    concat_list = WORK_DIR / "concat.txt"
    concat_list.write_text("\n".join(f"file '{c.as_posix()}'" for c in clips) + "\n", encoding="utf-8")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-c:v", "libx264", "-preset", "fast", "-crf", "22", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        str(OUT_VIDEO)
    ], check=True)

    digest = sha256_file(OUT_VIDEO)
    append_bus({
        "from": "local_renderer",
        "to": "upload_gate",
        "stage": "ready_full_cast",
        "msg": f"Rendered {len(clips)} characters with audio",
        "payload": {"file": str(OUT_VIDEO), "sha256": digest, "size": OUT_VIDEO.stat().st_size}
    })
    print(f"DONE: {OUT_VIDEO} | size={OUT_VIDEO.stat().st_size} | sha256={digest}")

if __name__ == "__main__":
    main()
