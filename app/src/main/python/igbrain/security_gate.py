import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

MANUAL_ONLY = True
AUTO_PUBLISH = False
AGENT_PUBLISH = False

REQUIRE_MANUAL_APPROVAL = True
REQUIRE_SHA256_VERIFICATION = True

DEFAULT_PRIVACY_STATUS = "private"


class SecurityGateError(Exception):
    pass


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def sha256_file(file_path):
    path = Path(file_path)
    if not path.is_file():
        raise SecurityGateError("VIDEO_FILE_NOT_FOUND")
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_vault_path(vault_dir, relative_path):
    root = Path(vault_dir).resolve()
    candidate = (root / relative_path).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        raise SecurityGateError("VAULT_PATH_ESCAPE")
    if not candidate.is_file():
        raise SecurityGateError("VIDEO_FILE_NOT_FOUND")
    return candidate


def write_sha256_manifest(job_id, video_path, vault_dir):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", str(job_id)):
        raise SecurityGateError("INVALID_JOB_ID")
    root = Path(vault_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    video = Path(video_path).resolve()
    try:
        relative_path = video.relative_to(root)
    except ValueError:
        raise SecurityGateError("VIDEO_OUTSIDE_VAULT")
    if not video.is_file():
        raise SecurityGateError("VIDEO_FILE_NOT_FOUND")

    digest = sha256_file(video)
    manifest = {
        "job_id": job_id,
        "video_path": relative_path.as_posix(),
        "sha256": digest,
        "created_at": utc_now(),
        "algorithm": "SHA-256",
    }
    manifest_path = root / f"{job_id}.manifest.json"
    tmp_path = manifest_path.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    tmp_path.replace(manifest_path)
    return manifest


def verify_sha256_manifest(job, vault_dir):
    if not isinstance(job, dict):
        return False, "INVALID_JOB"
    job_id = job.get("job_id")
    if not isinstance(job_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", job_id):
        return False, "INVALID_JOB_ID"

    root = Path(vault_dir).resolve()
    manifest_path = root / f"{job_id}.manifest.json"
    if not manifest_path.is_file():
        return False, "MANIFEST_NOT_FOUND"

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("job_id") != job_id:
            return False, "MANIFEST_JOB_MISMATCH"
        if manifest.get("algorithm") != "SHA-256":
            return False, "INVALID_HASH_ALGORITHM"

        video = safe_vault_path(root, manifest["video_path"])
        actual_hash = sha256_file(video)

        manifest_hash = manifest.get("sha256")
        if not isinstance(manifest_hash, str) or not re.fullmatch(r"[a-fA-F0-9]{64}", manifest_hash):
            return False, "INVALID_MANIFEST_HASH"
        if actual_hash.lower() != manifest_hash.lower():
            return False, "SHA256_MISMATCH"

        job_hash = job.get("sha256")
        if job_hash is not None:
            if not isinstance(job_hash, str) or actual_hash.lower() != job_hash.lower():
                return False, "JOB_HASH_MISMATCH"

        job_video_path = job.get("video_path")
        if job_video_path is not None:
            supplied = Path(job_video_path)
            rel = supplied.resolve().relative_to(root) if supplied.is_absolute() else supplied
            if rel.as_posix() != manifest["video_path"]:
                return False, "JOB_VIDEO_PATH_MISMATCH"

        return True, {
            "job_id": job_id,
            "video_path": str(video),
            "sha256": actual_hash,
            "verified": True,
        }
    except SecurityGateError as error:
        return False, str(error)
    except Exception as error:
        return False, f"MANIFEST_ERROR: {error}"


def check_manual_approval(job):
    if not isinstance(job, dict):
        return False, "INVALID_JOB"
    if job.get("approved") is not True:
        return False, "APPROVED_FLAG_MISSING"
    if job.get("manual_confirmation") is not True:
        return False, "MANUAL_CONFIRMATION_MISSING"
    return True, "MANUAL_APPROVAL_VALID"


def validate_security_locks():
    if MANUAL_ONLY is not True:
        return False, "MANUAL_ONLY_LOCK_FAILED"
    if AUTO_PUBLISH is not False:
        return False, "AUTO_PUBLISH_LOCK_FAILED"
    if AGENT_PUBLISH is not False:
        return False, "AGENT_PUBLISH_LOCK_FAILED"
    if REQUIRE_MANUAL_APPROVAL is not True:
        return False, "MANUAL_APPROVAL_REQUIREMENT_FAILED"
    if REQUIRE_SHA256_VERIFICATION is not True:
        return False, "SHA256_REQUIREMENT_FAILED"
    return True, "SECURITY_LOCKS_VALID"


def validate_upload_security(job, vault_dir):
    locks_ok, locks_msg = validate_security_locks()
    if not locks_ok:
        return False, locks_msg
    approval_ok, approval_msg = check_manual_approval(job)
    if not approval_ok:
        return False, approval_msg
    if job.get("auto_publish_allowed") is not False:
        return False, "AUTO_PUBLISH_NOT_DISABLED"
    return verify_sha256_manifest(job, vault_dir)
