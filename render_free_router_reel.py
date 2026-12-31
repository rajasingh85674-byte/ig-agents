import json, math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"
FRAMES = OUT / "router_frames"
FRAMES.mkdir(parents=True, exist_ok=True)

script_path = OUT / "free_script.json"
scenes = json.loads(script_path.read_text(errors="ignore")) if script_path.exists() else []

W, H = 1080, 1920
FPS = 24
DUR = 6
TOTAL = FPS * DUR

for f in range(TOTAL):
    t = f / FPS
    img = Image.new("RGB", (W, H), (56, 189, 248))
    d = ImageDraw.Draw(img)

    # Houses
    d.rectangle([40, 680, 420, 1180], fill=(254, 243, 199), outline=(15, 23, 42), width=8)
    d.polygon([(20, 680), (230, 500), (440, 680)], fill=(185, 28, 28), outline=(15, 23, 42))
    d.rectangle([660, 710, 1040, 1180], fill=(224, 242, 254), outline=(15, 23, 42), width=8)
    d.polygon([(640, 710), (850, 530), (1060, 710)], fill=(30, 64, 175), outline=(15, 23, 42))

    # Road
    d.rectangle([0, 1160, W, H], fill=(55, 65, 81))
    d.rectangle([0, 1160, W, 1210], fill=(34, 197, 94))

    # Moving car
    car_x = int((t * 170) % (W + 420)) - 360
    car_y = 1230
    d.rounded_rectangle([car_x, car_y + 50, car_x + 360, car_y + 155], radius=26, fill=(239, 68, 68), outline=(15, 23, 42), width=6)
    d.polygon([(car_x + 65, car_y + 50), (car_x + 125, car_y - 10), (car_x + 250, car_y - 10), (car_x + 305, car_y + 50)], fill=(248, 113, 113), outline=(15, 23, 42))
    for wx in (car_x + 80, car_x + 280):
        d.ellipse([wx - 36, car_y + 125, wx + 36, car_y + 197], fill=(17, 24, 39), outline=(226, 232, 240), width=6)

    # 6 bouncing characters
    colors = [(37, 99, 235), (245, 158, 11), (16, 185, 129), (168, 85, 247), (236, 72, 153), (14, 165, 233)]
    xs = [70, 235, 400, 565, 730, 895]
    for i, (cx, col) in enumerate(zip(xs, colors)):
        bob = int(28 * abs(math.sin(2 * math.pi * 2.1 * t + i * 0.7)))
        by = 1430 - bob
        d.rounded_rectangle([cx, by + 95, cx + 115, by + 265], radius=30, fill=col, outline=(15, 23, 42), width=5)
        d.ellipse([cx + 12, by, cx + 103, by + 95], fill=(246, 194, 155), outline=(15, 23, 42), width=5)

    idx = 0 if t < 2 else (1 if t < 4 else 2)
    badge = str(scenes[idx].get("hook", idx + 1)) if idx < len(scenes) else str(idx + 1)
    d.ellipse([430, 190, 650, 410], fill=(250, 204, 21), outline=(15, 23, 42), width=10)
    d.text((518, 255), badge[:2], fill=(15, 23, 42))

    img.save(FRAMES / f"f_{f:04d}.png")

voices = [OUT / f"free_voice_{i}.mp3" for i in (1, 2, 3) if (OUT / f"free_voice_{i}.mp3").exists()]
merged_mp3 = OUT / "free_merged.mp3"
if voices:
    lst = OUT / "free_voice_list.txt"
    lst.write_text("\n".join(f"file '{p.resolve()}'" for p in voices) + "\n")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "libmp3lame", "-q:a", "4", str(merged_mp3)], check=True)
else:
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(DUR), "-c:a", "libmp3lame", str(merged_mp3)], check=True)

out_mp4 = OUT / "free_router_reel.mp4"
subprocess.run([
    "ffmpeg", "-y",
    "-framerate", str(FPS), "-i", str(FRAMES / "f_%04d.png"),
    "-i", str(merged_mp3),
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
    "-c:a", "aac", "-b:a", "128k", "-pix_fmt", "yuv420p",
    "-movflags", "+faststart", "-shortest", str(out_mp4),
], check=True)
print("READY:", out_mp4)
