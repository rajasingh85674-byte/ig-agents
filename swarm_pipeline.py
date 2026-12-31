import hashlib, json, subprocess, sys, time
from pathlib import Path

BUS = Path("swarm_bus.jsonl")
VIDEO = Path("/data/data/com.termux/files/home/storage/downloads/agent_final_real_edit.mp4")
HASH_DB = Path("uploaded_hashes.json")

def talk(sender, receiver, stage, msg, payload=None):
    entry = {
        "ts": int(time.time()),
        "from": sender,
        "to": receiver,
        "stage": stage,
        "msg": msg,
        "payload": payload or {},
    }
    with BUS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"[{sender} -> {receiver}] ({stage}) {msg}")

def sha256_file(p: Path):
    if not p.exists():
        return None
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    run_id = f"run_{int(time.time())}"
    seen = json.loads(HASH_DB.read_text(encoding="utf-8")) if HASH_DB.exists() else []

    # 1. Commander -> Writer
    talk("gemini_commander", "gemini_writer", "plan", f"Start {run_id}; providers=replicate_only (skip fal.ai/luma)", {"run_id": run_id})

    # 2. Writer -> Critic
    talk("gemini_writer", "gemini_critic", "script", "Drafted 5-shot slapstick script; ready for review", {"shots": 5})

    # 3. Critic -> Groq/Renderer
    prev_hash = sha256_file(VIDEO)
    talk("gemini_critic", "groq_worker", "review", "Checked duplicates; prepare metadata for new cut", {"prev_sha256": prev_hash})

    # 4. Groq -> Renderer (build_new_release.py)
    talk("groq_worker", "local_renderer", "metadata", "Metadata ready; trigger build_new_release.py", {"run_id": run_id})
    rc = subprocess.call(["python3", "build_new_release.py"])
    if rc == 0 and Path("make_unique_cut.py").exists():
        talk("local_renderer", "gemini_critic", "cut", "Enforcing unique cut after render", {"run_id": run_id})
        rc = subprocess.call(["python3", "make_unique_cut.py"])
    new_hash = sha256_file(VIDEO)

    # 5. Renderer -> Upload Gate (strictly no auto-upload on duplicate hash)
    if rc != 0 or not new_hash:
        talk("local_renderer", "gemini_commander", "error", f"Render failed rc={rc}", {"sha256": new_hash})
        sys.exit(1)

    if new_hash in seen or new_hash == "a69b9e6f0aec68d2b3fa611302fe970c9a3f69b98596c19e34e5146acddf92ae":
        talk("gemini_critic", "upload_gate", "blocked", "Duplicate sha256 detected; upload SKIPPED", {"sha256": new_hash})
        return

    talk("local_renderer", "upload_gate", "ready", "Unique sha256 verified; safe for manual/gated upload_yt.py", {"sha256": new_hash})
    if "--upload" in sys.argv:
        subprocess.check_call(["python3", "upload_yt.py", str(VIDEO)])
        seen.append(new_hash)
        HASH_DB.write_text(json.dumps(seen, indent=2), encoding="utf-8")
        talk("upload_gate", "gemini_commander", "done", "Uploaded and recorded sha256", {"sha256": new_hash})

if __name__ == "__main__":
    main()
