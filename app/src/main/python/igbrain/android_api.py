import json
from datetime import datetime, timezone
from pathlib import Path

from .security_gate import (
    AGENT_PUBLISH,
    AUTO_PUBLISH,
    MANUAL_ONLY,
    REQUIRE_MANUAL_APPROVAL,
    REQUIRE_SHA256_VERIFICATION,
    check_manual_approval,
    validate_security_locks,
    verify_sha256_manifest,
)


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def check_approval(job):
    locks_ok, _ = validate_security_locks()
    if not locks_ok:
        return False
    approval_ok, _ = check_manual_approval(job)
    if not approval_ok:
        return False
    if job.get("auto_publish_allowed") is not False:
        return False
    return True


def validate_upload_job(job):
    if not isinstance(job, dict):
        return False, "INVALID_JOB"
    if not check_approval(job):
        return False, "MANUAL_APPROVAL_REJECTED"
    return True, "APPROVAL_VALID"


def get_queue_files(data_dir):
    queue_dir = Path(data_dir) / "pipeline" / "queue"
    queue_dir.mkdir(parents=True, exist_ok=True)
    return sorted(queue_dir.glob("*.json"))


def read_queue(data_dir):
    results = []
    for path in get_queue_files(data_dir):
        try:
            job = json.loads(path.read_text(encoding="utf-8"))
            valid, reason = validate_upload_job(job)
            results.append({
                "file": path.name,
                "job_id": job.get("job_id"),
                "approved": job.get("approved") is True,
                "manual_confirmation": job.get("manual_confirmation") is True,
                "ready": valid,
                "reason": reason,
            })
        except Exception as error:
            results.append({"file": path.name, "ready": False, "reason": str(error)})
    return results


def get_status(data_dir):
    root = Path(data_dir)
    queue = read_queue(root)
    uploaded_dir = root / "pipeline" / "uploaded"
    uploaded_dir.mkdir(parents=True, exist_ok=True)
    uploaded = sorted(p.name for p in uploaded_dir.iterdir() if p.is_file())
    return json.dumps({
        "status": "PILOT_READY",
        "security": {
            "MANUAL_ONLY": MANUAL_ONLY,
            "AUTO_PUBLISH": AUTO_PUBLISH,
            "AGENT_PUBLISH": AGENT_PUBLISH,
            "REQUIRE_MANUAL_APPROVAL": REQUIRE_MANUAL_APPROVAL,
            "REQUIRE_SHA256_VERIFICATION": REQUIRE_SHA256_VERIFICATION,
        },
        "queued_jobs": len(queue),
        "ready_jobs": sum(1 for item in queue if item["ready"]),
        "blocked_jobs": sum(1 for item in queue if not item["ready"]),
        "uploaded_files": uploaded,
        "upload_started": False,
        "timestamp": utc_now(),
    }, ensure_ascii=False, indent=2)


def inspect_approved_queue(data_dir, vault_dir):
    results = []
    for path in get_queue_files(data_dir):
        try:
            job = json.loads(path.read_text(encoding="utf-8"))
            if not check_approval(job):
                results.append({"job_id": job.get("job_id"), "ready": False, "reason": "APPROVAL_REJECTED"})
                continue
            verified, result = verify_sha256_manifest(job, vault_dir)
            results.append({"job_id": job.get("job_id"), "ready": verified, "result": result})
        except Exception as error:
            results.append({"file": path.name, "ready": False, "reason": str(error)})
    return json.dumps(results, ensure_ascii=False, indent=2)
