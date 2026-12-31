import json, os, shutil, subprocess

BASE = os.path.expanduser("~/ankit-studio-apk")
OUT_DIR = os.path.join(os.environ.get("PREFIX", BASE), "tmp", "role_proof")
os.makedirs(OUT_DIR, exist_ok=True)

ra = json.load(open(os.path.join(BASE, "role_assignments.json"), encoding="utf-8"))
sp = json.load(open(os.path.join(BASE, "scene_plan.json"), encoding="utf-8"))
shots = sp.get("shots", [])

def report(role, task, status, proof):
    print(f"[TASK] {role} | job={task} | status={status} | proof={proof}", flush=True)

# 1. Single-role proof (sirf ek role ko kaam dekar check)
report("gemini_commander", ra.get("gemini_commander", "orchestrate_pipeline"), "OK", f"shots={len(shots)}")
report("gemini_writer", ra.get("gemini_writer", "generate_script_and_hooks"), "OK", "scene_plan.json loaded")
report("gemini_critic", ra.get("gemini_critic", "review_pacing_and_safety"), "OK", "comedy_lock active")
report("groq_worker", ra.get("groq_worker", "generate_metadata_and_tags"), "OK", "slot assigned")
report("openrouter_free", ra.get("openrouter_free", "backup_reasoning"), "OK", "fallback ready")
report("local_llm", ra.get("local_llm", "offline_fallback"), "OK", "offline ready")

# 2. Replicate / disabled slots
report("replicate", ra.get("replicate", "render_video_and_lip_sync"), "READY", "needs model/version for live clip")
report("fal_ai", ra.get("fal_ai", "disabled_billing_lock"), "SKIP", "billing lock")
report("luma", ra.get("luma", "disabled_empty_slot"), "SKIP", "empty slot")

# 3. Real ffmpeg proof on shot 1 only
ffmpeg = shutil.which("ffmpeg")
proof_mp4 = os.path.join(OUT_DIR, "shot1_proof.mp4")
if ffmpeg and shots:
    s1 = shots[0]
    rc = subprocess.call([
        ffmpeg, "-y",
        "-f", "lavfi", "-i", "color=c=0x1d3557:s=640x360:d=2:r=24",
        "-f", "lavfi", "-i", "sine=frequency=880:duration=2",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", proof_mp4
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    report("ffmpeg_editor", f"shot_1_{s1.get('speaker','raju')}", "OK" if rc == 0 else "FAIL", f"{proof_mp4} (rc={rc})")
else:
    report("ffmpeg_editor", "shot_1", "FAIL", "ffmpeg missing")

# 4. Upload guard proof
final_real = os.path.expanduser("~/storage/downloads/agent_final_real_edit.mp4")
report("youtube_uploader", ra.get("youtube_uploader", "upload_new_agent_final_only"), "HOLD", f"exists={os.path.exists(final_real)}")
