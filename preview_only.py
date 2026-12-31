import json, subprocess, urllib.parse, urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"
OUT.mkdir(exist_ok=True)

topic = "Sharma ji ka WiFi password"
hook = "Ruko! Aaj ka sach:"
line = "Sharma ji ne WiFi ka password rakha hai 'BachaPadhRahaHai' — padosi bhi ab padhne lage!"

char_img = BASE / "character.png"
mp3 = OUT / "preview.mp3"
mp4 = OUT / "preview.mp4"

q = urllib.parse.quote(line[:180])
url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={q}&tl=hi&client=tw-ob"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=20) as r:
    mp3.write_bytes(r.read())

# Safe text escaping for ffmpeg drawtext
def esc(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")

vf_base = (
    "scale=1080:1920:force_original_aspect_ratio=decrease,"
    "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:0x111827,"
    f"drawbox=x=60:y=260:w=960:h=160:color=0xf59e0b@0.9:t=fill,"
    f"drawtext=text='{esc(hook)}':fontcolor=black:fontsize=54:x=95:y=310,"
    f"drawbox=x=60:y=1420:w=960:h=260:color=0x000000@0.75:t=fill,"
    f"drawtext=text='{esc(line[:42])}':fontcolor=white:fontsize=42:x=90:y=1480"
)

if char_img.exists():
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", str(char_img), "-i", str(mp3),
        "-vf", vf_base,
        "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "128k",
        "-pix_fmt", "yuv420p", "-shortest", str(mp4)
    ]
else:
    cmd = [
        "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x1e1b4b:s=1080x1920:r=24",
        "-i", str(mp3),
        "-vf", vf_base,
        "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
        "-pix_fmt", "yuv420p", "-shortest", str(mp4)
    ]

subprocess.run(cmd, check=True)
print("READY PREVIEW (NOT UPLOADED):", mp4)
