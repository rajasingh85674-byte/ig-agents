import json
from pathlib import Path

def run(job: dict, repo_root: Path) -> dict:
    policy_path = repo_root / "security" / "policy.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8")) if policy_path.exists() else {}
    job["auto_publish_allowed"] = False
    job["requires_manual_approval"] = True

    if policy.get("auto_publish_allowed", False) is True:
        job["status"] = "REJECTED"
        job["error"] = "Policy violation: auto_publish_allowed must be false"
        return job

    mp4_path = repo_root / "queued_mp4" / f"{job['job_id']}.mp4"
    meta_path = repo_root / "metadata" / f"{job['job_id']}.json"
    if not (mp4_path.exists() and meta_path.exists()):
        job["status"] = "WAITING_FOR_PROVIDER"
        job["error"] = "Gatekeeper check pending: MP4 or metadata not ready"
        return job

    job["status"] = "READY_FOR_MANUAL_UPLOAD"
    job["output"]["gatekeeper_decision"] = "APPROVED_FOR_QUEUE"
    return job
