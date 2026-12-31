import json, subprocess, shutil, time
from pathlib import Path

BASE = Path.home() / "ankit-studio-apk"
STATE_PATH = BASE / "agents_state.json"
OUT_MP4 = Path("/sdcard/Download/ankit_swarm_test.mp4")

state = json.loads(STATE_PATH.read_text()) if STATE_PATH.exists() else {}

roster = [
    ("gemini_commander", "Gemini Commander (Final)", "Commanding all Gemini slots & video build"),
    ("gemini_writer", "Gemini Writer", "Writing comedy script & hooks"),
    ("gemini_critic", "Gemini Critic", "Reviewing timing & retention"),
    ("groq_fast", "Groq Worker", "Drafting titles & tags"),
    ("openrouter_free", "OpenRouter Free", "Backup reasoning"),
    ("local_llm", "Local LLM", "Offline replies"),
]

plan = []
voice_lines = []
for key, label, task in roster:
    entry = state.get(key, {})
    entry.update({
        "label": label,
        "role": "commander" if key == "gemini_commander" else "worker",
        "status": "commanded",
        "task": task,
        "updated_at": int(time.time()),
    })
    state[key] = entry
    plan.append({"id": key, "label": label, "task": task})
    voice_lines.append(f"{label}: {task}.")

STATE_PATH.write_text(json.dumps(state, indent=2, ensure_ascii=False))
(BASE / "video_plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False))

spoken = " ".join(voice_lines)
print(spoken)

if shutil.which("termux-tts-speak"):
    subprocess.run(["termux-tts-speak", "-l", "hi-IN", spoken], check=False)

# Quick local video render check using ffmpeg (solid frame + silent audio track)
subprocess.run([
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "color=c=0x101820:s=1280x720:d=4",
    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
    "-t", "4",
    "-c:v", "libx264", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-shortest",
    str(OUT_MP4)
], check=False)
print("VIDEO_OUT:", OUT_MP4, "EXISTS:", OUT_MP4.exists())
