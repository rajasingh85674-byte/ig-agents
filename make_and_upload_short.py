import json, os, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path
import key_hub

BASE = Path.home() / "ig-agents"
OUT_MP4 = BASE / "media/renders/short_preview_9x16.mp4"
OUT_MP4.parent.mkdir(parents=True, exist_ok=True)

def generate_script(api_key: str) -> tuple[str, str]:
    fallback_title = "Ankit Panika - Chai aur WiFi"
    fallback_lines = "Line 1: WiFi gaya toh laga duniya khatam. Line 2: Chai aayi toh laga sab set hai!"
    if not api_key:
        return fallback_title, fallback_lines
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={urllib.parse.quote(api_key)}"
    payload = {
        "contents": [{
            "parts": [{
                "text": (
                    "Ek 10-second Hindi comedy YouTube Short ke liye JSON do: "
                    '{"title":"short catchy title","line1":"funny 5-word line","line2":"punchline 5-word line"}'
                )
            }]
        }]
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode())
        text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        obj = json.loads(text)
        title = obj.get("title") or fallback_title
        lines = f"{obj.get('line1', '')}  |  {obj.get('line2', '')}".strip(" |")
        return title[:90], lines or fallback_lines
    except Exception:
        return fallback_title, fallback_lines

def make_character_video(title: str, lines: str) -> None:
    # Agar ~/storage/downloads/character.png ho to use karein, warna clean animated character/card render karein
    char_img = Path.home() / "storage/downloads/character.png"
    safe_title = title.replace(":", " ").replace("'", "")
    safe_lines = lines.replace(":", " ").replace("'", "")

    if char_img.exists():
        vf = (
            "scale=1080:1920:force_original_aspect_ratio=decrease,"
            "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=#141824,"
            "zoompan=z='min(zoom+0.0015,1.15)':d=300:s=1080x1920:fps=30,"
            "format=yuv420p"
        )
        cmd = [
            "ffmpeg", "-y", "-loop", "1", "-i", str(char_img),
            "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-vf", vf, "-t", "10", "-c:v", "libx264", "-c:a", "aac", "-shortest",
            str(OUT_MP4),
        ]
    else:
        # Animated 9:16 comedy character scene (stylized avatar box + moving badge + text)
        vf = (
            "drawbox=x=140:y=360:w=800:h=860:color=#ff6b35@0.95:t=fill,"
            "drawbox=x=390:y=500:w=300:h=300:color=#fff3e6:t=fill,"
            "drawbox=x=455:y=600:w=55:h=55:color=#111111:t=fill,"
            "drawbox=x=570:y=600:w=55:h=55:color=#111111:t=fill,"
            "drawbox=x=465:y=720:w=150:h=32:color=#c1121f:t=fill,"
            f"drawtext=text='{safe_title}':fontcolor=white:fontsize=46:x=(w-text_w)/2:y=190,"
            f"drawtext=text='{safe_lines}':fontcolor=#ffe66d:fontsize=40:x=(w-text_w)/2:y=1340:box=1:boxcolor=black@0.65:boxborderw=18,"
            "format=yuv420p"
        )
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "color=c=#10131d:s=1080x1920:r=30:d=10",
            "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-vf", vf, "-c:v", "libx264", "-c:a", "aac", "-shortest",
            str(OUT_MP4),
        ]
    subprocess.run(cmd, check=True)

def main() -> None:
    privacy = sys.argv[1] if len(sys.argv) > 1 else "unlisted"
    env = key_hub.load_env()
    title, lines = generate_script(env.get("GEMINI_API_KEY", "").strip())
    print("SCRIPT:", title, "->", lines)
    make_character_video(title, lines)
    key_hub.cmd_yt_upload(privacy, title)

if __name__ == "__main__":
    main()
