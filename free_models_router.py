import json, os, subprocess, urllib.parse, urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
KEYS_FILE = BASE / "keys_config.json"
OUT = BASE / "out"
OUT.mkdir(exist_ok=True)

def load_config():
    cfg = {}
    if KEYS_FILE.exists():
        cfg = json.loads(KEYS_FILE.read_text(errors="ignore") or "{}")
    keys = [
        k.strip() for k in cfg.get("gemini_keys", [])
        if isinstance(k, str) and k.strip() and "YOUR_REAL_KEY" not in k and not k.startswith("GEMINI_K")
    ]
    env_k = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_k and "YOUR_REAL_KEY" not in env_k and env_k not in keys:
        keys.append(env_k)
    cfg["gemini_keys"] = keys
    cfg.setdefault("free_stack", {
        "script": "gemini-2.5-flash (free-tier)",
        "tts": "google_tts / edge-tts (free)",
        "video": "ffmpeg + pillow (local free)",
        "upload_mode": "dry_run_until_quota_reset"
    })
    return cfg

def gemini_free_script(topic: str, keys: list[str]) -> list[dict]:
    fallback = [
        {"scene": 1, "hook": "1", "line": f"{topic} ka pehla scene shuru!"},
        {"scene": 2, "hook": "2", "line": "Sab dost milkar naya jugad banate hain."},
        {"scene": 3, "hook": "3", "line": "Ant mein twist sabko hansa deta hai."},
    ]
    prompt = (
        f"Return ONLY JSON list of 3 short Hindi comedy scenes for '{topic}' "
        "with keys scene, hook, line."
    )
    for k in keys:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={urllib.parse.quote(k)}"
        req = urllib.request.Request(
            url,
            data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                txt = json.loads(r.read().decode())["candidates"][0]["content"]["parts"][0]["text"].strip()
            txt = txt.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            data = json.loads(txt)
            if isinstance(data, list) and data:
                return data
        except Exception as e:
            print(f"[FREE_ROUTER] Gemini skip ({k[:8]}...): {e}")
    return fallback

def tts_free(text: str, out_mp3: Path) -> Path:
    q = urllib.parse.quote(text[:180])
    url = f"[https://translate.google.com/translate_tts?ie=UTF-8&q=](https://translate.google.com/translate_tts?ie=UTF-8&q=){q}&tl=hi&client=tw-ob"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            out_mp3.write_bytes(r.read())
        return out_mp3
    except Exception:
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
            "-t", "2", "-c:a", "libmp3lame", str(out_mp3)
        ], check=True)
        return out_mp3

def main():
    cfg = load_config()
    topic = os.environ.get("VIDEO_TOPIC", "Animated number cartoon reel")
    scenes = gemini_free_script(topic, cfg["gemini_keys"])
    (OUT / "free_script.json").write_text(json.dumps(scenes, indent=2, ensure_ascii=False))
    print("[FREE_ROUTER] Stack:", cfg["free_stack"])
    print("[FREE_ROUTER] Scenes saved:", OUT / "free_script.json")
    for i, s in enumerate(scenes, 1):
        mp3 = tts_free(str(s.get("line", "")), OUT / f"free_voice_{i}.mp3")
        print(f"  Scene {i} audio -> {mp3.name}")

if __name__ == "__main__":
    main()
