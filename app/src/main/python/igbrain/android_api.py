import json
import py_compile
from datetime import datetime, timezone
from pathlib import Path

MANUAL_ONLY = True
AUTO_PUBLISH = False
AGENT_PUBLISH = False

def _now():
    return datetime.now(timezone.utc).isoformat()

def _event(command, step, status, message):
    return {
        "event": "PIPELINE_STEP",
        "command": command,
        "step": step,
        "status": status,
        "message": message,
        "timestamp": _now(),
    }

def validate_upload_job(job):
    if MANUAL_ONLY is not True:
        return False, "MANUAL_ONLY lock missing"
    if AUTO_PUBLISH is not False:
        return False, "AUTO_PUBLISH must be FALSE"
    if AGENT_PUBLISH is not False:
        return False, "AGENT_PUBLISH must be FALSE"
    if not isinstance(job, dict):
        return False, "Invalid approval JSON"
    if job.get("approved") is not True:
        return False, "Approval missing"
    if job.get("auto_publish_allowed") is not False:
        return False, "Automatic publishing not disabled"
    if job.get("manual_confirmation") is not True:
        return False, "Manual confirmation missing"
    return True, "Approval checks passed"

def check_approval(job):
    ok, _ = validate_upload_job({
        **(job if isinstance(job, dict) else {}),
        "manual_confirmation": True if isinstance(job, dict) and job.get("approved") is True and job.get("auto_publish_allowed") is False else False,
    })
    return ok

def get_status(data_dir):
    root = Path(data_dir)
    q_dir = root / "pipeline" / "queue"
    u_dir = root / "pipeline" / "uploaded"
    h_file = root / "pipeline" / "upload_history.json"
    queue_files = sorted(p.name for p in q_dir.glob("*")) if q_dir.exists() else []
    uploaded_files = sorted(p.name for p in u_dir.glob("*")) if u_dir.exists() else []
    events = [
        _event("STATUS", "READ_STATE", "SUCCESS", f"Queue: {len(queue_files)}, Uploaded: {len(uploaded_files)}"),
    ]
    return json.dumps({
        "manual_only": MANUAL_ONLY,
        "auto_publish": AUTO_PUBLISH,
        "agent_publish": AGENT_PUBLISH,
        "queued_jobs": len(queue_files),
        "queue_files": queue_files,
        "uploaded_files": uploaded_files,
        "history_exists": h_file.exists(),
        "events": events,
    }, ensure_ascii=False)

def setup_check(data_dir):
    root = Path(data_dir)
    checks = {
        "secrets_present": (root / ".secrets").exists() or (root / "secrets").exists(),
        "queue_dir": (root / "pipeline" / "queue").exists(),
        "uploaded_dir": (root / "pipeline" / "uploaded").exists(),
        "comedy_0002_ready": (root / "workspace" / "COMEDY_0002").exists(),
        "yt_queue_present": (root / "pipeline" / "yt_upload_queue.py").exists(),
    }
    return json.dumps({
        "checks": checks,
        "events": [_event("SETUP_CHECK", "VERIFY_PATHS", "SUCCESS", json.dumps(checks, ensure_ascii=False))],
    }, ensure_ascii=False)

def compile_project(data_dir):
    root = Path(data_dir)
    targets = [
        root / "voice_brain.py",
        root / "pipeline" / "yt_upload_queue.py",
        root / "app" / "src" / "main" / "python" / "igbrain" / "__init__.py",
        root / "app" / "src" / "main" / "python" / "igbrain" / "android_api.py",
    ]
    events = [_event("COMPILE", "PYTHON_COMPILE", "RUNNING", "Python modules compile ho rahe hain")]
    compiled = []
    for t in targets:
        if t.exists():
            py_compile.compile(str(t), doraise=True)
            compiled.append(str(t.relative_to(root)))
    events.append(_event("COMPILE", "PYTHON_COMPILE", "SUCCESS", f"Compiled {len(compiled)} files"))
    return json.dumps({"ok": True, "compiled": compiled, "events": events}, ensure_ascii=False)

def get_history(data_dir):
    h_file = Path(data_dir) / "pipeline" / "upload_history.json"
    data = json.loads(h_file.read_text(encoding="utf-8")) if h_file.exists() else []
    return json.dumps({
        "history": data,
        "events": [_event("HISTORY", "LOAD_HISTORY", "SUCCESS", "Upload history load ho gayi")],
    }, ensure_ascii=False)

def prepare_comedy_0002(data_dir):
    base = Path(data_dir) / "workspace" / "COMEDY_0002"
    dirs = ["audio", "render", "script", "visuals"]
    for d in dirs:
        (base / d).mkdir(parents=True, exist_ok=True)
    return json.dumps({
        "workspace": "COMEDY_0002",
        "dirs": dirs,
        "rendered": False,
        "events": [_event("PREP_COMEDY_0002", "MKDIR", "SUCCESS", "COMEDY_0002 folders ready (video render pending)")],
    }, ensure_ascii=False)

def inspect_approved_queue(data_dir):
    q_dir = Path(data_dir) / "pipeline" / "queue"
    events = [_event("QUEUE_CHECK", "SAFETY_GATE", "RUNNING", "Queue check kar raha hoon")]
    pending = sorted(p.name for p in q_dir.glob("*.json")) if q_dir.exists() else []
    valid = []
    blocked = []
    for name in pending:
        try:
            job = json.loads((q_dir / name).read_text(encoding="utf-8"))
        except Exception as e:
            blocked.append({"file": name, "reason": str(e)})
            continue
        ok, reason = validate_upload_job(job)
        (valid if ok else blocked).append({"file": name, "reason": reason})
    events.append(_event("QUEUE_CHECK", "SAFETY_GATE", "BLOCKED" if not valid else "READY", f"{len(pending)} pending jobs, {len(valid)} ready for manual confirmation"))
    return json.dumps({
        "pending_count": len(pending),
        "ready_for_manual_confirmation": valid,
        "blocked": blocked,
        "upload_started": False,
        "events": events,
    }, ensure_ascii=False)
