import json, subprocess, urllib.parse, urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"
TMP = OUT / "drama_parts"
TMP.mkdir(parents=True, exist_ok=True)

scenes = json.loads((BASE / "drama_script.json").read_text())
char_img = BASE / "character.png"
parts_list = []

def esc(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")

for s in scenes:
    idx = s["scene"]
    mp3 = TMP / f"s{idx}.mp3"
    mp4 = TMP / f"s{idx}.mp4"

    q = urllib.parse.quote(s["line"][:180])
    url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={q}&tl=hi&client=tw-ob"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        mp3.write_bytes(r.read())

    vf = (
        "scale=1080:1920:force_original_aspect_ratio=decrease,"
        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:0x111827,"
        f"drawbox=x=60:y=240:w=960:h=150:color=0xf59e0b@0.92:t=fill,"
        f"drawtext=text='{esc(s['hook'])}':fontcolor=black:fontsize=52:x=95:y=288,"
        f"drawbox=x=60:y=1430:w=960:h=260:color=0x000000@0.78:t=fill,"
        f"drawtext=text='{esc(s['line'][:42])}':fontcolor=white:fontsize=40:x=90:y=1490"
    )

    if char_img.exists():
        cmd = [
            "ffmpeg", "-y", "-loop", "1", "-i", str(char_img), "-i", str(mp3),
            "-vf", vf, "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "128k",
            "-pix_fmt", "yuv420p", "-shortest", str(mp4)
        ]
    else:
        cmd = [
            "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x1e1b4b:s=1080x1920:r=24",
            "-i", str(mp3), "-vf", vf, "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
            "-pix_fmt", "yuv420p", "-shortest", str(mp4)
        ]
    subprocess.run(cmd, check=True)
    parts_list.append(f"file '{mp4.resolve()}'")

concat_file = TMP / "concat.txt"
concat_file.write_text("\n".join(parts_list) + "\n")

final_mp4 = OUT / "drama_preview.mp4"
subprocess.run([
    "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
    "-c", "copy", str(final_mp4)
], check=True)
print("READY DRAMA PREVIEW (NOT UPLOADED):", final_mp4)
