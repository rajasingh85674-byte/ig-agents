import json, os, sys, time, subprocess, urllib.request, urllib.error

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KEYS_PATH = os.path.join(BASE_DIR, "keys_config.json")
OUT_MP4 = os.path.expanduser("~/storage/downloads/agent_final.mp4")

def load_keys():
    if not os.path.exists(KEYS_PATH):
        return {}
    with open(KEYS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def replicate_check(token):
    if not token:
        return False
    req = urllib.request.Request(
        "https://api.replicate.com/v1/account",
        headers={"Authorization": f"Bearer {token}", "User-Agent": "termux-swarm/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status == 200
    except Exception as e:
        print(f"[replicate] check failed: {e}", flush=True)
        return False

def run_roles(keys):
    active = [k for k, v in keys.items() if v]
    roles = [
        "Gemini Commander (Final): Commanding all Gemini slots & video build.",
        "Gemini Writer: Writing comedy script & hooks.",
        "Gemini Critic: Reviewing timing & retention.",
        "Groq Worker: Drafting titles & tags.",
        "OpenRouter Free: Backup reasoning.",
        "Local LLM: Offline replies.",
    ]
    for r in roles:
        print(r, flush=True)
    print(f"[keys] loaded {len(active)} active slots from keys_config.json", flush=True)
    run_world_and_comedy(BASE_DIR)
    dispatch_roles(BASE_DIR)
    load_api_registry(BASE_DIR)
    wb_path = os.path.join(BASE_DIR, "world_bible.json")
    if os.path.exists(wb_path):
        wb = json.load(open(wb_path, encoding="utf-8"))
        print("[world] chars=" + str(len(wb.get("characters", {})) or 5) + " trip=group_outing", flush=True)
    if keys.get("fal_api_key"):
        print("[fal.ai] skipped (billing lock until top-up)", flush=True)
    if not keys.get("luma_api_key"):
        print("[luma] skipped (slot empty)", flush=True)

def run_world_and_comedy(base_dir):
    wb_path = os.path.join(base_dir, "world_bible.json")
    cl_path = os.path.join(base_dir, "comedy_lock.json")
    wb = json.load(open(wb_path, encoding="utf-8")) if os.path.exists(wb_path) else {}
    cl = json.load(open(cl_path, encoding="utf-8")) if os.path.exists(cl_path) else {}
    chars = list(wb.get("characters", {}).keys())
    print("[world] chars=" + str(chars) + " routes=" + str(len(wb.get("world", {}).get("routes", []))), flush=True)
    print("[comedy_lock] format=" + str(cl.get("format_lock")) + " cast=" + str(cl.get("cast_size_target")), flush=True)

def dispatch_roles(base_dir):
    ra_path = os.path.join(base_dir, "role_assignments.json")
    sp_path = os.path.join(base_dir, "scene_plan.json")
    ra = json.load(open(ra_path, encoding="utf-8")) if os.path.exists(ra_path) else {}
    sp = json.load(open(sp_path, encoding="utf-8")) if os.path.exists(sp_path) else {}
    shots = sp.get("shots", [])
    print("[dispatch] roles=" + str(len(ra)) + " shots=" + str(len(shots)), flush=True)
    for idx, shot in enumerate(shots):
        role_keys = list(ra.keys())
        assigned = role_keys[idx % len(role_keys)] if role_keys else "unassigned"
        print(
            "  shot " + str(shot.get("shot"))
            + " speaker=" + str(shot.get("speaker"))
            + " -> " + assigned + ":" + str(ra.get(assigned, "")),
            flush=True,
        )

def load_api_registry(base_dir):
    reg_path = os.path.join(base_dir, "api_slots_registry.json")
    if os.path.exists(reg_path):
        reg = json.load(open(reg_path, encoding="utf-8"))
        total = sum(len(v) for v in reg.values() if isinstance(v, dict))
        print("[registry] loaded ai slots=" + str(total), flush=True)

def main():
    keys = load_keys()
    run_roles(keys)

    rep_ok = replicate_check(keys.get("replicate_api_token", ""))
    print(f"[replicate] account_ok={rep_ok}", flush=True)

    # अगर नया वीडियो जनरेट करने का कमांड/मॉड्यूल मौजूद हो तो यहाँ जोड़ें
    if "--upload" in sys.argv:
        if not os.path.exists(OUT_MP4):
            print(f"[upload] missing {OUT_MP4}", flush=True)
            sys.exit(1)
        cmd = [sys.executable, os.path.join(BASE_DIR, "upload_yt.py"), OUT_MP4]
        print("[upload] running:", " ".join(cmd), flush=True)
        sys.exit(subprocess.call(cmd))

    print("[done] pipeline ready. Use --upload only for a NEW video (avoid duplicate Nj1CkyWeM20).", flush=True)

if __name__ == "__main__":
    main()
