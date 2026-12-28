import json, subprocess, uuid
from dataclasses import dataclass
from pathlib import Path
from yt_service import upload_reel

BASE = Path(__file__).resolve().parent
EXPORTS = BASE / "data" / "exports"

@dataclass
class Scene:
    dialogue: str
    visual_prompt: str
    duration_sec: int = 4

def generate_script(topic: str) -> dict:
    import json, os, urllib.request
    from pathlib import Path

    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            os.environ.setdefault(k, v)

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    fallback = {
        "title": f"{topic} anime reel",
        "scenes": [
            {"dialogue": f"Aaj ka topic: {topic}!", "duration": 4},
            {"dialogue": "Wait for the twist!", "duration": 4},
        ],
        "tags": ["anime", "shorts", "comedy"],
    }
    if not api_key or api_key == "your_key_here":
        return fallback

    prompt = (
        f'Create a short 2-scene Hindi/Hinglish anime comedy reel script about "{topic}". '
        'Return ONLY valid JSON with keys: "title" (string), "scenes" (list of 2 objects '
        'with "dialogue" string and "duration" integer 4), "tags" (list of 3 strings).'
    )
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={api_key}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(text)
        if isinstance(parsed, dict) and isinstance(parsed.get("scenes"), list) and parsed["scenes"]:
            parsed.setdefault("title", fallback["title"])
            parsed.setdefault("tags", fallback["tags"])
            return parsed
    except Exception as exc:
        print(f"[generate_script] Gemini fallback: {exc}")
    return fallback

def generate_scene_video(scene: Scene, out_mp4: Path) -> Path:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    assets_dir = BASE / "assets" / "anime"
    imgs = sorted(
        [x for x in assets_dir.glob("*") if x.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}],
    ) if assets_dir.exists() else []
    d = scene.get("duration_sec", scene.get("duration", 4)) if isinstance(scene, dict) else getattr(scene, "duration_sec", getattr(scene, "duration", 4))
    if imgs:
        img = imgs[hash((scene.get("visual_prompt", scene.get("dialogue", "")) if isinstance(scene, dict) else getattr(scene, "visual_prompt", getattr(scene, "dialogue", "")))) % len(imgs)]
        frames = max(1, d * 25)
        vf = (
            f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
            f"zoompan=z='min(zoom+0.0015,1.15)':d={frames}:s=1080x1920:fps=25,format=yuv420p"
        )
        safe_txt = (scene.get("dialogue", "") if isinstance(scene, dict) else getattr(scene, "dialogue", "")).replace("'", "").replace(":", " ")
        vf_sub = (
            f"{vf},drawbox=x=60:y=1520:w=960:h=240:color=black@0.55:t=fill,"
            f"drawtext=text='{safe_txt}':fontcolor=white:fontsize=44:x=(w-text_w)/2:y=1615"
        )
        res = subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", str(img), "-t", str(d),
            "-vf", vf_sub, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24", str(out_mp4)
        ], check=False)
        if res.returncode != 0:
            subprocess.run([
                "ffmpeg", "-y", "-loop", "1", "-i", str(img), "-t", str(d),
                "-vf", vf, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24", str(out_mp4)
            ], check=True)
    else:
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=0x14142b:s=1080x1920:d={d}",
            "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "ultrafast", str(out_mp4)
        ], check=True)
    return out_mp4

def generate_voice(dialogue: str, out_wav: Path) -> Path:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    import shutil
    if shutil.which("espeak-ng"):
        for voice in ("en-us", "hi"):
            subprocess.run(
                ["espeak-ng", "-v", voice, "-s", "155", "-p", "65", "-w", str(out_wav), dialogue],
                check=False,
            )
            if out_wav.exists() and out_wav.stat().st_size > 1024:
                return out_wav
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=4",
        "-c:a", "pcm_s16le", str(out_wav)
    ], check=True)
    return out_wav

def merge_scenes(clips: list[Path], voices: list[Path], final_mp4: Path) -> Path:
    # Step 4a (Merger): हर सीन के क्लिप + वॉइस को जोड़कर final 9:16 MP4 बनाएँ
    work = final_mp4.parent
    merged_parts = []
    for i, (c, v) in enumerate(zip(clips, voices)):
        part = work / f"part_{i}.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-i", str(c), "-i", str(v),
            "-c:v", "libx264", "-preset", "ultrafast",
            "-c:a", "aac", "-b:a", "128k", "-shortest", str(part)
        ], check=True)
        merged_parts.append(part)

    cmd = ["ffmpeg", "-y"]
    for mp in merged_parts:
        cmd += ["-i", str(mp)]
    n = len(merged_parts)
    inputs = "".join(f"[{i}:v][{i}:a]" for i in range(n))
    cmd += [
        "-filter_complex", f"{inputs}concat=n={n}:v=1:a=1[v][a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
        str(final_mp4),
    ]
    subprocess.run(cmd, check=True)
    return final_mp4

def run_auto_reel(topic: str, privacy: str = "unlisted", upload: bool = True) -> Path:
    reel_id = uuid.uuid4().hex[:8]
    work = EXPORTS / reel_id
    script_data = generate_script(topic)
    if isinstance(script_data, dict):
        title = script_data.get("title", f"{topic} anime reel")
        scenes = script_data.get("scenes", [])
    else:
        title, scenes = script_data

    clips = [generate_scene_video(s, work / f"clip_{i}.mp4") for i, s in enumerate(scenes)]
    voices = [generate_voice((s.get("dialogue", "") if isinstance(s, dict) else getattr(s, "dialogue", "")), work / f"voice_{i}.wav") for i, s in enumerate(scenes)]
    final_mp4 = merge_scenes(clips, voices, work / f"{reel_id}.mp4")

    (work / "script.json").write_text(
        json.dumps({"title": title, "scenes": [s if isinstance(s, dict) else getattr(s, '__dict__', str(s)) for s in scenes]}, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    if upload:
        upload_reel(str(final_mp4), title, privacy)
    return final_mp4
