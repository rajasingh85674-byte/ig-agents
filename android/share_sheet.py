from pathlib import Path

def build_share_payload(job_id: str, repo_root: Path) -> dict:
    mp4 = repo_root / "queued_mp4" / f"{job_id}.mp4"
    meta = repo_root / "metadata" / f"{job_id}.json"
    return {
        "job_id": job_id,
        "mp4_path": str(mp4),
        "mp4_exists": mp4.exists(),
        "metadata_path": str(meta),
        "metadata_exists": meta.exists(),
        "auto_publish_allowed": False,
    }
