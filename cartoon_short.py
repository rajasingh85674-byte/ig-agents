import json, shutil, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw
import key_hub

BASE = Path.home() / "ig-agents"
FRAMES_DIR = BASE / "media/cartoon_frames"
AUDIO_WAV = BASE / "media/renders/voice.wav"
OUT_MP4 = BASE / "media/renders/short_preview_9x16.mp4"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)
OUT_MP4.parent.mkdir(parents=True, exist_ok=True)

W, H = 1080, 1920

def get_script(api_key: str) -> tuple[str, str, str]:
    fallback = (
        "Ankit Panika - WiFi aur Chai",
        "WiFi gaya toh laga duniya khatam!",
        "Chai aayi toh sab set hai!"
    )
    if not api_key:
        return fallback
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={urllib.parse.quote(api_key)}"
    payload = {
        "contents": [{
            "parts": [{
                "text": (
                    "Ek 9-second Hindi comedy YouTube Short ke liye sirf JSON do: "
                    '{"title":"short title","line1":"funny line 1","line2":"punchline 2"}'
                )
            }]
        }]
    }
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            txt = json.loads(r.read().decode())["candidates"][0]["content"]["parts"][0]["text"].strip()
        txt = txt.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        d = json.loads(txt)
        return (
            str(d.get("title") or fallback[0])[:80],
            str(d.get("line1") or fallback[1])[:90],
            str(d.get("line2") or fallback[2])[:90],
        )
    except Exception:
        return fallback

def make_voice(text: str) -> Path | None:
    if shutil.which("espeak"):
        subprocess.run(["espeak", "-v", "hi", "-w", str(AUDIO_WAV), text], check=False)
        if AUDIO_WAV.exists() and AUDIO_WAV.stat().st_size > 1000:
            return AUDIO_WAV
    return None

def draw_character_frame(idx: int, title: str, subtitle: str) -> Path:
    img = Image.new("RGB", (W, H), "#121624")
    draw = ImageDraw.Draw(img)

    # Top banner
    draw.rectangle([60, 120, W - 60, 250], fill="#ff6b35")
    draw.text((100, 165), title, fill="#ffffff")

    # Bobbing cartoon character
    bob = int(((idx % 12) - 6) * 4)
    cx = W // 2
    cy = 920 + bob

    # Body
    draw.rounded_rectangle([cx - 240, cy + 160, cx + 240, cy + 620], radius=60, fill="#2ec4b6")
    # Head
    draw.ellipse([cx - 220, cy - 240, cx + 220, cy + 200], fill="#ffd166", outline="#111111", width=10)
    # Hair
    draw.pieslice([cx - 225, cy - 260, cx + 225, cy - 40], 180, 360, fill="#1d1e2c")
    # Eyes (blink every 30 frames)
    if idx % 30 in (0, 1):
        draw.line([cx - 120, cy - 40, cx - 40, cy - 40], fill="#111111", width=10)
        draw.line([cx + 40, cy - 40, cx + 120, cy - 40], fill="#111111", width=10)
    else:
        draw.ellipse([cx - 115, cy - 85, cx - 45, cy - 5], fill="#ffffff", outline="#111111", width=6)
        draw.ellipse([cx + 45, cy - 85, cx + 115, cy - 5], fill="#ffffff", outline="#111111", width=6)
        draw.ellipse([cx - 90, cy - 60, cx - 60, cy - 25], fill="#111111")
        draw.ellipse([cx + 60, cy - 60, cx + 90, cy - 25], fill="#111111")

    # Talking mouth animation
    mouth_open = (idx // 4) % 2 == 0
    if mouth_open:
        draw.ellipse([cx - 75, cy + 45, cx + 75, cy + 135], fill="#9b2226", outline="#111111", width=6)
    else:
        draw.arc([cx - 75, cy + 60, cx + 75, cy + 120], 0, 180, fill="#111111", width=8)

    # Subtitle box
    draw.rectangle([60, 1560, W - 60, 1780], fill="#000000", outline="#ffe66d", width=6)
    draw.text((100, 1640), subtitle, fill="#ffe66d")

    out = FRAMES_DIR / f"frame_{idx:03d}.png"
    img.save(out)
    return out

def main() -> None:
    privacy = sys.argv[1] if len(sys.argv) > 1 else "unlisted"
    env = key_hub.load_env()
    title, line1, line2 = get_script(env.get("GEMINI_API_KEY", "").strip())
    spoken = f"{line1}. {line2}"
    print("SCRIPT:", title, "|", spoken)

    for p in FRAMES_DIR.glob("*.png"):
        p.unlink()

    fps = 30
    total_frames = fps * 9
    for i in range(total_frames):
        sub = line1 if i < total_frames // 2 else line2
        draw_character_frame(i, title, sub)

    voice = make_voice(spoken)
    cmd = ["ffmpeg", "-y", "-framerate", str(fps), "-i", str(FRAMES_DIR / "frame_%03d.png")]
    if voice:
        cmd += ["-i", str(voice), "-c:a", "aac", "-b:a", "128k", "-shortest"]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100", "-c:a", "aac", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-b:v", "2500k", str(OUT_MP4)]
    subprocess.run(cmd, check=True)

    key_hub.cmd_yt_upload(privacy, title)

if __name__ == "__main__":
    main()
