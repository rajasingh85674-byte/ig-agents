import json, os, shutil, py_compile

BASE = os.path.expanduser("~/ankit-studio-apk")
checks = []

def ok(name, detail):
    checks.append(("OK", name, detail))
    print(f"[OK] {name}: {detail}", flush=True)

def warn(name, detail):
    checks.append(("WARN", name, detail))
    print(f"[WARN] {name}: {detail}", flush=True)

def fail(name, detail):
    checks.append(("FAIL", name, detail))
    print(f"[FAIL] {name}: {detail}", flush=True)

# 1. Python syntax checks
for py in ["swarm_all_in_one.py", "test_all_apis.py", "render_real_edit.py"]:
    p = os.path.join(BASE, py)
    if os.path.exists(p):
        try:
            py_compile.compile(p, doraise=True)
            ok("py_compile", py)
        except Exception as e:
            fail("py_compile", f"{py} -> {e}")
    else:
        warn("py_compile", f"{py} missing")

# 2. JSON configs & active/busy state
json_files = [
    "keys_config.json",
    "world_bible.json",
    "comedy_lock.json",
    "scene_plan.json",
    "role_assignments.json",
    "api_slots_registry.json",
]
data = {}
for jf in json_files:
    p = os.path.join(BASE, jf)
    if not os.path.exists(p):
        fail("json", f"{jf} missing")
        continue
    try:
        data[jf] = json.load(open(p, encoding="utf-8"))
        ok("json", jf)
    except Exception as e:
        fail("json", f"{jf} invalid -> {e}")

# 3. Keys permission check (Termux security)
kf = os.path.join(BASE, "keys_config.json")
if os.path.exists(kf):
    mode = oct(os.stat(kf).st_mode & 0o777)
    if mode == "0o600":
        ok("keys_perm", mode)
    else:
        warn("keys_perm", f"{mode} (recommended 0o600)")

# 4. World, Cast, Shots, Roles alignment
wb = data.get("world_bible.json", {})
sp = data.get("scene_plan.json", {})
ra = data.get("role_assignments.json", {})
chars = list(wb.get("characters", {}).keys())
shots = sp.get("shots", [])
if len(chars) >= 5:
    ok("cast", f"{len(chars)} chars ({', '.join(chars)})")
else:
    warn("cast", f"only {len(chars)} chars")

if len(shots) == 5 and all(s.get("lip_sync") is True for s in shots):
    ok("shots_lipsync", "5/5 shots lip_sync=true")
else:
    warn("shots_lipsync", f"shots={len(shots)}")

# 5. Disabled slots check (expected skips)
for slot, reason in [("fal_ai", "billing_lock"), ("luma", "empty_slot")]:
    val = ra.get(slot, "")
    if "disabled" in str(val) or "skip" in str(val):
        ok("slot_guard", f"{slot} -> {val}")
    else:
        warn("slot_guard", f"{slot} -> {val}")

# 6. Binaries & outputs
for bin_name in ["ffmpeg", "python3"]:
    path = shutil.which(bin_name)
    ok("bin", path) if path else fail("bin", f"{bin_name} missing")

for out_name in ["agent_test_edit.mp4", "agent_final_real_edit.mp4", "agent_final.mp4"]:
    out_p = os.path.expanduser(f"~/storage/downloads/{out_name}")
    if os.path.exists(out_p):
        ok("media", f"{out_name} ({os.path.getsize(out_p)} bytes)")
    else:
        warn("media", f"{out_name} not present")

if os.path.exists(os.path.join(BASE, "Edit.php")):
    ok("php_ui", "Edit.php present")
else:
    warn("php_ui", "Edit.php missing")

fails = sum(1 for s, _, _ in checks if s == "FAIL")
warns = sum(1 for s, _, _ in checks if s == "WARN")
print(f"\n[SUMMARY] OK={len(checks)-fails-warns} WARN={warns} FAIL={fails}", flush=True)
raise SystemExit(1 if fails else 0)
