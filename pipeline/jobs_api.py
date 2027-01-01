import json
from pathlib import Path

def list_jobs_snapshot(repo_root: Path) -> dict:
    buckets = {}
    for name in ("incoming", "processing", "completed", "failed"):
        folder = repo_root / "jobs" / name
        files = sorted(p.name for p in folder.glob("*.json")) if folder.exists() else []
        buckets[name] = files

    meta_dir = repo_root / "metadata"
    metadata_files = sorted(p.name for p in meta_dir.glob("*.json")) if meta_dir.exists() else []

    mp4_dir = repo_root / "queued_mp4"
    queued_videos = sorted(p.name for p in mp4_dir.glob("*.mp4")) if mp4_dir.exists() else []

    sample_meta = None
    if metadata_files:
        try:
            sample_meta = json.loads((meta_dir / metadata_files[0]).read_text(encoding="utf-8"))
        except Exception as exc:
            sample_meta = {"error": str(exc)}

    return {
        "jobs": buckets,
        "metadata_count": len(metadata_files),
        "queued_mp4_count": len(queued_videos),
        "sample_metadata": sample_meta,
    }
