from pathlib import Path
from pipeline.jobs_api import list_jobs_snapshot

def build_app_dashboard(repo_root: Path, job_id: str = "COMEDY_0001") -> dict:
    snap = list_jobs_snapshot(repo_root)
    secrets_dir = repo_root / "secrets"
    mp4_path = repo_root / "queued_mp4" / f"{job_id}.mp4"
    meta_path = repo_root / "metadata" / f"{job_id}.json"
    client_secret = (secrets_dir / "client_secret.json").exists()
    token_json = (secrets_dir / "token.json").exists()
    return {
        "bridge": "127.0.0.1:8766",
        "manual_only": True,
        "auto_publish_allowed": False,
        "telegram_enabled": False,
        "job_id": job_id,
        "queue_snapshot": snap,
        "youtube_readiness": {
            "client_secret_present": client_secret,
            "token_present": token_json,
            "mp4_present": mp4_path.exists(),
            "metadata_present": meta_path.exists(),
            "ready_for_private_upload": client_secret and token_json and mp4_path.exists() and meta_path.exists(),
            "default_privacy": "private",
        },
    }


def build_youtube_channel_config(root: Path, job_id: str = "COMEDY_0001") -> dict:
    mp4_path = root / "queued_mp4" / f"{job_id}.mp4"
    secret_path = root / "secrets" / "client_secret.json"
    token_path = root / "secrets" / "token.json"

    mp4_exists = mp4_path.exists() and mp4_path.stat().st_size > 0
    secret_exists = secret_path.exists() and secret_path.stat().st_size > 0
    token_exists = token_path.exists() and token_path.stat().st_size > 0

    missing = []
    if not secret_exists:
        missing.append("secrets/client_secret.json")
    if not token_exists:
        missing.append("secrets/token.json")
    if not mp4_exists:
        missing.append(f"queued_mp4/{job_id}.mp4")

    return {
        "job_id": job_id,
        "category_id": "23",
        "default_language": "hi",
        "privacy_status": "private",
        "made_for_kids": False,
        "mp4_size_bytes": mp4_path.stat().st_size if mp4_path.exists() else 0,
        "missing_items": missing,
        "ready_for_private_upload": len(missing) == 0,
    }
