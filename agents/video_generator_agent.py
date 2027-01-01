import os
from pathlib import Path

def run(job: dict, repo_root: Path) -> dict:
    has_gemini = bool(os.environ.get("GEMINI_API_KEY", "").strip())
    job_id = job["job_id"]
    ws = repo_root / "workspace" / job_id
    (ws / "script").mkdir(parents=True, exist_ok=True)
    (ws / "audio").mkdir(parents=True, exist_ok=True)
    (ws / "visuals").mkdir(parents=True, exist_ok=True)
    (ws / "render").mkdir(parents=True, exist_ok=True)

    if not has_gemini:
        job["status"] = "WAITING_FOR_PROVIDER"
        job["error"] = "GEMINI_API_KEY missing; no fake AI generation performed"
        return job

    job["status"] = "SCRIPT_READY"
    job["next_agent"] = "metadata"
    return job
