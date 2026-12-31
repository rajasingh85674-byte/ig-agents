import subprocess, urllib.parse, urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"
TMP = OUT / "cast_parts"
TMP.mkdir(parents=True, exist_ok=True)

lines = [
    ("Scene 1/3", "Ghar ke bahar gaadi aayi aur sab mohalle wale jama ho gaye!"),
    ("Scene 2/3", "Bittu ne bola gaadi meri hai, padosi bole chabi kahan hai?"),
    ("Scene 3/3", "Aakhir mein petrol bharwane ki baari aayi to sab bhaag gaye!"),
]

parts = []
for i, (hook, line) in enumerate(lines, 1):
    mp3 = TMP / f"s{i}.mp3"
    mp4 = TMP / f"s{i}.mp4"
    q = urllib.parse.quote(line[:180])
    url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={q}&tl=hi&client=tw-ob"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        mp3.write_bytes(r.read())

    fc = (
        "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=18:4[bg];"
        "[0:v]scale=1040:-1[fg];"
        "[bg][fg]overlay=x=(W-w)/2:y=520+20*sin(2*PI*t*1.6)[v1];"
        f"[v1]drawbox=x=60:y=160:w=960:h=120:color=0xfacc15@0.95:t=fill,"
        f"drawtext=text='{hook}':fontcolor=black:fontsize=48:x=95:y=196,"
        f"drawbox=x=60:y=1530:w=960:h=220:color=0x000000@0.82:t=fill,"
        f"drawtext=text='{line[:44]}':fontcolor=white:fontsize=38:x=90:y=1605[vout]"
    )
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(OUT / "scene_cast.png"),
        "-i", str(mp3),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "1:a",
        "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
        "-pix_fmt", "yuv420p", "-shortest", str(mp4),
    ]
    subprocess.run(cmd, check=True)
    parts.append(f"file '{mp4.resolve()}'")

concat = TMP / "concat.txt"
concat.write_text("\n".join(parts) + "\n")
out_mp4 = OUT / "cast_drama_preview.mp4"
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(out_mp4)], check=True)
print("READY CAST PREVIEW:", out_mp4)
