import json, os, shutil, subprocess, time, urllib.request

BASE = os.path.expanduser("~/ankit-studio-apk")
TMP = os.path.join(os.environ.get("PREFIX", BASE), "tmp", "swarm_run")
CLIPS_DIR = os.path.join(BASE, "shots_clips")
os.makedirs(TMP, exist_ok=True)
os.makedirs(CLIPS_DIR, exist_ok=True)

keys = json.load(open(os.path.join(BASE, "keys_config.json"), encoding="utf-8")) if os.path.exists(os.path.join(BASE, "keys_config.json")) else {}
sp = json.load(open(os.path.join(BASE, "scene_plan.json"), encoding="utf-8"))
wb = json.load(open(os.path.join(BASE, "world_bible.json"), encoding="utf-8"))
ra = json.load(open(os.path.join(BASE, "role_assignments.json"), encoding="utf-8"))

def post_json(url, payload, headers):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

def call_llm_script():
    prompt = (
        "Write a YouTube-safe Indian 3D slapstick buddy-comedy 5-shot script "
        "for characters raju, shamu, wife_1, kid_1, mother_2. Use [BEEP] instead of slurs. "
        "Return JSON with title, tags, and 5 lines."
    )
    # 1. Gemini Commander / Writer
    gem_key = keys.get("gemini_api_key") or keys.get("GEMINI_API_KEY") or ""
    if gem_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gem_key}"
            res = post_json(url, {"contents": [{"parts": [{"text": prompt}]}]}, {})
            txt = res["candidates"][0]["content"]["parts"][0]["text"]
            open(os.path.join(TMP, "script_gemini.txt"), "w", encoding="utf-8").write(txt)
            print("[gemini_writer+commander] OK -> script_gemini.txt", flush=True)
            return txt
        except Exception as e:
            print(f"[gemini] FAIL ({e}) -> trying groq_worker", flush=True)

    # 2. Groq Worker fallback
    groq_key = keys.get("groq_api_key") or keys.get("GROQ_API_KEY") or ""
    if groq_key:
        try:
            res = post_json(
                "https://api.groq.com/openai/v1/chat/completions",
                {"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]},
                {"Authorization": f"Bearer {groq_key}"},
            )
            txt = res["choices"][0]["message"]["content"]
            open(os.path.join(TMP, "script_groq.txt"), "w", encoding="utf-8").write(txt)
            print("[groq_worker] OK -> script_groq.txt", flush=True)
            return txt
        except Exception as e:
            print(f"[groq_worker] FAIL ({e}) -> trying openrouter_free", flush=True)

    # 3. OpenRouter Free backup
    or_key = keys.get("openrouter_api_key") or keys.get("OPENROUTER_API_KEY") or ""
    if or_key:
        try:
            res = post_json(
                "https://openrouter.ai/api/v1/chat/completions",
                {"model": "openrouter/free", "messages": [{"role": "user", "content": prompt}]},
                {"Authorization": f"Bearer {or_key}"},
            )
            txt = res["choices"][0]["message"]["content"]
            open(os.path.join(TMP, "script_openrouter.txt"), "w", encoding="utf-8").write(txt)
            print("[openrouter_free] OK -> script_openrouter.txt", flush=True)
            return txt
        except Exception as e:
            print(f"[openrouter_free] FAIL ({e})", flush=True)

    print("[local_llm] using offline scene_plan fallback", flush=True)
    return json.dumps(sp)

def run_replicate_shots(script_txt):
    rep_token = keys.get("replicate_api_token") or keys.get("REPLICATE_API_TOKEN") or ""
    model_ver = keys.get("replicate_video_version") or ra.get("replicate_version") or ""
    if not rep_token or not model_ver:
        print("[replicate] SKIP live render (set replicate_api_token & replicate_video_version in keys_config.json)", flush=True)
        return

    for s in sp.get("shots", [])[:5]:
        idx = s["shot"]
        out_clip = os.path.join(CLIPS_DIR, f"shot_{idx}.mp4")
        prompt = (
            f"{wb.get('world', {}).get('style', 'Indian 3D slapstick cartoon')}, "
            f"shot {idx}, speaker {s['speaker']}, beat {s['beat']}, lip-synced dialogue, high quality"
        )
        try:
            pred = post_json(
                "https://api.replicate.com/v1/predictions",
                {"version": model_ver, "input": {"prompt": prompt}},
                {"Authorization": f"Bearer {rep_token}"},
            )
            pred_id = pred["id"]
            get_url = f"https://api.replicate.com/v1/predictions/{pred_id}"
            for _ in range(60):
                time.sleep(4)
                req = urllib.request.Request(get_url, headers={"Authorization": f"Bearer {rep_token}"})
                cur = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))
                if cur["status"] == "succeeded":
                    out = cur.get("output")
                    video_url = out[0] if isinstance(out, list) else out
                    if video_url:
                        urllib.request.urlretrieve(video_url, out_clip)
                        print(f"[replicate] shot_{idx} downloaded -> {out_clip}", flush=True)
                    break
                if cur["status"] in ("failed", "canceled"):
                    print(f"[replicate] shot_{idx} {cur['status']}", flush=True)
                    break
        except Exception as e:
            print(f"[replicate] shot_{idx} FAIL ({e})", flush=True)

print("[skip] fal_ai (billing lock) & luma (empty slot)", flush=True)
script_txt = call_llm_script()
run_replicate_shots(script_txt)

# Final high-quality stitch via ffmpeg_editor
rc = subprocess.call(["python3", os.path.join(BASE, "render_real_edit.py")], env={**os.environ, "TMPDIR": os.path.join(os.environ.get("PREFIX", BASE), "tmp")})
print(f"[ffmpeg_editor] render_real_edit.py rc={rc}", flush=True)
