from pathlib import Path

def get_youtube_readiness(repo_root: Path, job_id: str = "COMEDY_0001") -> dict:
    secrets_dir = repo_root / "secrets"
    client_secret = secrets_dir / "client_secret.json"
    token_file = secrets_dir / "token.json"
    mp4_file = repo_root / "queued_mp4" / f"{job_id}.mp4"
    meta_file = repo_root / "metadata" / f"{job_id}.json"
    return {
        "job_id": job_id,
        "client_secret_present": client_secret.exists(),
        "token_present": token_file.exists(),
        "mp4_present": mp4_file.exists(),
        "metadata_present": meta_file.exists(),
        "ready_for_private_upload": (
            client_secret.exists() and token_file.exists() and mp4_file.exists() and meta_file.exists()
        ),
        "default_privacy": "private",
        "auto_publish_allowed": False,
    }
