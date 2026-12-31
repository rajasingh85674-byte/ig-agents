import json, subprocess, urllib.parse, urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"
TMP = OUT / "char_parts"
TMP.mkdir(parents=True, exist_ok=True)

scenes_file = BASE / "drama_script.json"
scenes = json.loads(scenes_file.read_text()) if scenes_file.exists() else [
    {"scene": 1, "hook": "Bittu Live", "line": "Ab dekho character aa gaya, blue screen khatam!"}
]

char_img = BASE / "character.png"
parts = []

def esc(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")

for s in scenes:
    idx = s["scene"]
    mp3 = TMP / f"c{idx}.mp3"
    mp4 = TMP / f"c{idx}.mp4"

    q = urllib.parse.quote(s["line"][:180])
    url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={q}&tl=hi&client=tw-ob"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        mp3.write_bytes(r.read())

    # Background + subtle bounce on character.png + hook/caption boxes
    fc = (
        "[0:v]scale=1080:1920[bg];"
        "[1:v]scale=760:-1[ch];"
        "[bg][ch]overlay=x=(W-w)/2:y=560+35*sin(2*PI*t*2.2)[v1];"
        f"[v1]drawbox=x=60:y=190:w=960:h=145:color=0xf59e0b@0.95:t=fill,"
        f"drawtext=text='{esc(s['hook'])}':fontcolor=black:fontsize=52:x=95:y=236,"
        f"drawbox=x=60:y=1540:w=960:h=220:color=0x000000@0.82:t=fill,"
        f"drawtext=text='{esc(s['line'][:44])}':fontcolor=white:fontsize=40:x=90:y=1615[vout]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "color=c=0x0f172a:s=1080x1920:r=24",
        "-loop", "1", "-i", str(char_img),
        "-i", str(mp3),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "2:a",
        "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
        "-pix_fmt", "yuv420p", "-shortest", str(mp4)
    ]
    subprocess.run(cmd, check=True)
    parts.append(f"file '{mp4.resolve()}'")

concat = TMP / "concat.txt"
concat.write_text("\n".join(parts) + "\n")
final_mp4 = OUT / "drama_char_preview.mp4"
subprocess.run([
    "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
    "-c", "copy", str(final_mp4)
], check=True)
print("READY CHARACTER PREVIEW:", final_mp4)
