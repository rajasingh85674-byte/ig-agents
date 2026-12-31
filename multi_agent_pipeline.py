import argparse, json, os, subprocess, urllib.parse, urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"
OUT.mkdir(exist_ok=True)
KEYS_FILE = BASE / "keys_config.json"

def load_keys():
    if KEYS_FILE.exists():
        data = json.loads(KEYS_FILE.read_text())
        keys = [k.strip() for k in data.get("gemini_keys", []) if k and "YOUR_REAL_KEY" not in k]
        if keys:
            return keys
    env_k = os.environ.get("GEMINI_API_KEY", "").strip()
    return [env_k] if env_k and "YOUR_REAL_KEY" not in env_k else []

def fallback_scenes(topic: str):
    return [
        {"scene": 1, "hook": "Bittu Live", "line": f"{topic} ka sabse bada drama abhi shuru hua hai."},
        {"scene": 2, "hook": "Twist", "line": "Mohalle mein har koi expert hai, par jugad sirf apna chalta hai."},
        {"scene": 3, "hook": "Punchline", "line": "Aakhir mein bill aaya to sabki hansi gayab ho gayi."},
    ]

def call_gemini(prompt: str, keys):
    for k in keys:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={k}"
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"}, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                txt = json.loads(r.read().decode())["candidates"][0]["content"]["parts"][0]["text"].strip()
            return txt
        except Exception as e:
            print(f"[PIPELINE] key {k[:8]}... failed: {e}")
    return ""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("topic", nargs="?", default="Sharma ji ka naya jugad")
    ap.add_argument("--upload", action="store_true")
    args = ap.parse_args()

    keys = load_keys()
    raw = call_gemini(
        f"Return ONLY JSON list of 3 Hinglish comedy scenes for '{args.topic}' with keys scene,hook,line.",
        keys
    ) if keys else ""

    try:
        clean = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        scenes = json.loads(clean)
        if not isinstance(scenes, list) or not scenes:
            scenes = fallback_scenes(args.topic)
    except Exception:
        scenes = fallback_scenes(args.topic)

    tmp = OUT / "pipeline_parts"
    tmp.mkdir(parents=True, exist_ok=True)
    char_img = BASE / "character.png"
    parts = []

    def esc(s):
        return str(s).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")

    for i, s in enumerate(scenes, 1):
        mp3 = tmp / f"p{i}.mp3"
        mp4 = tmp / f"p{i}.mp4"
        q = urllib.parse.quote(str(s.get("line", ""))[:180])
        url = f"https://translate.google.com/translate_tts?ie=UTF-8&q=](https://translate.google.com/translate_tts?ie=UTF-8&q=){q}&tl=hi&client=tw-ob"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            mp3.write_bytes(r.read())

        if char_img.exists():
            fc = (
                "[0:v]scale=1080:1920[bg];[1:v]scale=760:-1[ch];"
                "[bg][ch]overlay=x=(W-w)/2:y=560+35*sin(2*PI*t*2.2)[v1];"
                f"[v1]drawbox=x=60:y=190:w=960:h=145:color=0xf59e0b@0.95:t=fill,"
                f"drawtext=text='{esc(s.get('hook','Bittu'))}':fontcolor=black:fontsize=52:x=95:y=236,"
                f"drawbox=x=60:y=1540:w=960:h=220:color=0x000000@0.82:t=fill,"
                f"drawtext=text='{esc(str(s.get('line',''))[:44])}':fontcolor=white:fontsize=40:x=90:y=1615[vout]"
            )
            cmd = [
                "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x0f172a:s=1080x1920:r=24",
                "-loop", "1", "-i", str(char_img), "-i", str(mp3),
                "-filter_complex", fc, "-map", "[vout]", "-map", "2:a",
                "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k", "-pix_fmt", "yuv420p", "-shortest", str(mp4)
            ]
        else:
            cmd = [
                "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x0f172a:s=1080x1920:r=24",
                "-i", str(mp3), "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k", "-pix_fmt", "yuv420p", "-shortest", str(mp4)
            ]
        subprocess.run(cmd, check=True)
        parts.append(mp4)

    concat = tmp / "concat.txt"
    concat.write_text("\n".join(f"file '{p.resolve()}'" for p in parts) + "\n")
    out_mp4 = OUT / "agent_final.mp4"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(out_mp4)], check=True)
    print("READY AGENT FINAL (NOT UPLOADED):", out_mp4)

    if args.upload:
        env = os.environ.copy()
        env["OAUTHLIB_INSECURE_TRANSPORT"] = "1"
        subprocess.run(["python3", "-u", "youtube_uploader.py", str(out_mp4), args.topic, "unlisted"], env=env, check=True)

if __name__ == "__main__":
    main()
