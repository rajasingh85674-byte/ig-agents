from pathlib import Path

def run(job: dict, repo_root: Path) -> dict:
    job_id = job["job_id"]
    mp4_path = repo_root / "queued_mp4" / f"{job_id}.mp4"
    if not mp4_path.exists():
        job["status"] = "WAITING_FOR_PROVIDER"
        job["error"] = f"Missing rendered asset: {mp4_path}"
        return job
    job["output"]["queued_mp4"] = str(mp4_path)
    job["status"] = "RENDER_COMPLETE"
    job["next_agent"] = "gatekeeper"
    return job
