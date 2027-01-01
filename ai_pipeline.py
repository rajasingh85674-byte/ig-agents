import os, json, time, subprocess
from ai_config import AI_SLOTS, has_key, ROOT

OUT_DIR = os.path.join(ROOT, "media", "renders")
os.makedirs(OUT_DIR, exist_ok=True)

def safe_stage(name, fn, fallback_fn):
    t0 = time.time()
    try:
        res = fn()
        return {"ok": True, "stage": name, "used_fallback": False, "ms": int((time.time()-t0)*1000), "data": res}
    except Exception as e:
        try:
            res = fallback_fn()
            return {"ok": True, "stage": name, "used_fallback": True, "error": str(e)[:180], "ms": int((time.time()-t0)*1000), "data": res}
        except Exception as e2:
            return {"ok": False, "stage": name, "used_fallback": True, "error": f"{e} | {e2}"[:220], "data": None}

def run_studio_dry_or_local(topic="Chai time comedy", render_test=False):
    report = {"topic": topic, "slots": {}, "keys_present": {
        "GEMINI_API_KEY": has_key("GEMINI_API_KEY"),
        "OPENAI_API_KEY": has_key("OPENAI_API_KEY"),
        "GROQ_API_KEY": has_key("GROQ_API_KEY"),
    }}

    report["slots"]["script"] = safe_stage(
        "script",
        lambda: (_ for _ in ()).throw(RuntimeError("cloud_disabled_in_hold")) if not report["keys_present"]["GEMINI_API_KEY"] else {"lines": [topic]},
        lambda: {"hook": topic, "lines": [f"{topic}: Part 1", "Wait for the twist!"]},
    )
    report["slots"]["visual"] = safe_stage(
        "visual",
        lambda: {"resolution": "1080x1920", "fps": 30, "motion": "zoom_pan"},
        lambda: {"resolution": "1080x1920", "fps": 24, "motion": "static_safe"},
    )
    report["slots"]["voice"] = safe_stage(
        "voice",
        lambda: {"engine": "edge_tts_or_local", "ready": True},
        lambda: {"engine": "silent_safe_track", "ready": True},
    )

    out_mp4 = os.path.join(OUT_DIR, "safe_preview_9x16.mp4")
    try:
        import studio_renderer
        def do_studio_render():
            res = studio_renderer.render_short_preview(topic=topic)
            if not res.get("ok"):
                raise RuntimeError(res.get("error", "render_not_ok"))
            return res
        report["slots"]["studio_render"] = safe_stage("studio_render", do_studio_render, lambda: {"ok": False, "skipped": True})
    except Exception as e:
        report["slots"]["studio_render"] = {"ok": False, "stage": "studio_render", "used_fallback": True, "error": str(e)[:180]}

    if render_test:
        def do_render():
            cmd = [
                "ffmpeg", "-y",
                "-f", "lavfi", "-i", "color=c=0x14141c:s=1080x1920:d=5",
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                out_mp4
            ]
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=AI_SLOTS["editor"]["timeout"])
            if p.returncode != 0:
                raise RuntimeError(p.stderr[-200:])
            return {"file": out_mp4, "size": os.path.getsize(out_mp4)}
        report["slots"]["editor"] = safe_stage("editor", do_render, lambda: {"file": None, "skipped": True})
    else:
        report["slots"]["editor"] = {"ok": True, "stage": "editor", "used_fallback": True, "data": {"dry_run": True}}

    def do_qa():
        f = report["slots"]["editor"].get("data", {}).get("file")
        if not f or not os.path.exists(f):
            return {"status": "dry_run_ok"}
        p = subprocess.run(["ffprobe", "-v", "error", "-show_format", f], capture_output=True, text=True, timeout=15)
        return {"status": "ok" if p.returncode == 0 else "warn", "file": f}
    report["slots"]["qa"] = safe_stage("qa", do_qa, lambda: {"status": "safe_skip"})
    return report

if __name__ == "__main__":
    print(json.dumps(run_studio_dry_or_local("Chai time", render_test=False), ensure_ascii=False, indent=2))
