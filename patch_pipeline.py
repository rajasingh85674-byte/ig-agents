from pathlib import Path

p = Path("swarm_pipeline.py")
src = p.read_text(encoding="utf-8")

hook = '    rc = subprocess.call(["python3", "build_new_release.py"])'
replacement = '''    rc = subprocess.call(["python3", "build_new_release.py"])
    if rc == 0 and Path("make_unique_cut.py").exists():
        talk("local_renderer", "gemini_critic", "cut", "Enforcing unique cut after render", {"run_id": run_id})
        rc = subprocess.call(["python3", "make_unique_cut.py"])'''

if hook in src and "make_unique_cut.py" not in src:
    src = src.replace(hook, replacement, 1)
    p.write_text(src, encoding="utf-8")
    print("PATCHED: swarm_pipeline.py now enforces unique cut on every run")
else:
    print("SKIP: already patched or hook not found")
