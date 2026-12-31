import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"
SRC = OUT / "cast_drama_preview.mp4"
DST = OUT / "reel_ready.mp4"

if not SRC.exists():
    raise SystemExit("Missing out/cast_drama_preview.mp4")

cmd = [
    "ffmpeg", "-y",
    "-i", str(SRC),
    "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:0x0f172a,setsar=1",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
    "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
    "-movflags", "+faststart",
    str(DST),
]
subprocess.run(cmd, check=True)
print("READY REEL:", DST)
