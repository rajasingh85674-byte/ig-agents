import hashlib, json, os, shutil, subprocess, time

BASE = os.path.expanduser("~/ankit-studio-apk")
OUT_MP4 = os.path.expanduser("~/storage/downloads/agent_final_real_edit.mp4")
MANIFEST = os.path.join(BASE, "build_manifest.json")

# 1. Security gate
keys_path = os.path.join(BASE, "keys_config.json")
if os.path.exists(keys_path):
    mode = oct(os.stat(keys_path).st_mode & 0o777)
    if mode != "0o600":
        os.chmod(keys_path, 0o600)
        mode = "0o600"
    print(f"[security] keys_config.json mode={mode} (never logged)", flush=True)

# 2. Doctor pre-flight
rc_doc = subprocess.call(["python3", os.path.join(BASE, "doctor_all.py")])
if rc_doc != 0:
    raise SystemExit("doctor_all.py failed; build aborted")

# 3. Swarm + render new build
env = {**os.environ, "TMPDIR": os.path.join(os.environ.get("PREFIX", BASE), "tmp")}
subprocess.check_call(["python3", os.path.join(BASE, "swarm_all_in_one.py")], env=env)
subprocess.check_call(["python3", os.path.join(BASE, "render_real_edit.py")], env=env)

# 4. Build hash manifest (for duplicate-upload guard)
sha256 = ""
size = 0
if os.path.exists(OUT_MP4):
    size = os.path.getsize(OUT_MP4)
    h = hashlib.sha256()
    with open(OUT_MP4, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    sha256 = h.hexdigest()

manifest = {
    "built_at_epoch": int(time.time()),
    "output_mp4": OUT_MP4,
    "size_bytes": size,
    "sha256": sha256,
    "upload_guard": "manual_review_required_no_duplicate",
    "disabled_slots": ["fal_ai", "luma"]
}
with open(MANIFEST, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)
print(f"[build_ok] sha256={sha256[:16]}... size={size}", flush=True)
