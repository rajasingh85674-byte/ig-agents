import json, os, shutil, subprocess, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
KEYS_FILE = os.path.join(BASE, "keys_config.json")
OUT_TEST = os.path.expanduser("~/storage/downloads/agent_test_edit.mp4")

keys = json.load(open(KEYS_FILE, encoding="utf-8")) if os.path.exists(KEYS_FILE) else {}
active = [k for k, v in keys.items() if v]
print(f"[keys] active_slots={len(active)}", flush=True)

# 1. Replicate check
rep_token = keys.get("replicate_api_token") or keys.get("REPLICATE_API_TOKEN") or ""
rep_status = "missing_key"
if rep_token:
    try:
        req = urllib.request.Request(
            "https://api.replicate.com/v1/account",
            headers={"Authorization": f"Bearer {rep_token}", "User-Agent": "termux-test/1.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as r:
            rep_status = f"OK ({r.status})"
    except Exception as e:
        rep_status = f"FAIL ({e})"
print(f"[replicate] {rep_status}", flush=True)

# 2. Skipped providers check
print("[fal.ai] SKIP (billing lock)", flush=True)
print("[luma] SKIP (empty slot)", flush=True)

# 3. Role assignments check
ra = json.load(open(os.path.join(BASE, "role_assignments.json"), encoding="utf-8")) if os.path.exists(os.path.join(BASE, "role_assignments.json")) else {}
for role, task in ra.items():
    print(f"[role] {role} -> {task}", flush=True)

# 4. ffmpeg local editing test (5 shots from scene_plan.json)
ffmpeg = shutil.which("ffmpeg")
print(f"[ffmpeg] {'OK' if ffmpeg else 'MISSING'}", flush=True)
if ffmpeg:
    sp = json.load(open(os.path.join(BASE, "scene_plan.json"), encoding="utf-8")) if os.path.exists(os.path.join(BASE, "scene_plan.json")) else {"shots": []}
    shots = sp.get("shots", []) or [{"shot": 1, "speaker": "raju", "duration_sec": 2}]
    os.makedirs(os.path.join(os.environ.get("PREFIX", BASE), "tmp", "swarm_test"), exist_ok=True)
    colors = ["0x2b4c7e", "0x5677fc", "0x8e44ad", "0xd35400", "0x16a085"]
    concat_list = []
    for i, s in enumerate(shots[:5]):
        clip = f"$PREFIX/tmp/swarm_test/shot_{i+1}.mp4"
        dur = min(int(s.get("duration_sec", 2)), 2)
        cmd = [
            ffmpeg, "-y", "-f", "lavfi", "-i", f"color=c={colors[i%len(colors)]}:s=640x360:d={dur}",
            "-f", "lavfi", "-i", f"sine=frequency={440 + i*80}:duration={dur}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", clip
        ]
        rc = subprocess.call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[edit] shot_{i+1} ({s.get('speaker')}) rc={rc}", flush=True)
        if rc == 0:
            concat_list.append(f"file '{clip}'")
    list_path = "$PREFIX/tmp/swarm_test/list.txt"
    open(list_path, "w").write("\n".join(concat_list) + "\n")
    rc_final = subprocess.call([
        ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", list_path, "-c", "copy", OUT_TEST
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"[final_test_mp4] {OUT_TEST} rc={rc_final} exists={os.path.exists(OUT_TEST)}", flush=True)
