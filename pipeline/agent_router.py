import os
from pathlib import Path
from pipeline.job_io import now_iso, read_json, write_json_atomic
from agents import (
    planner_agent,
    video_generator_agent,
    metadata_agent,
    studio_agent,
    gatekeeper_agent,
)

REPO_ROOT = Path(__file__).resolve().parents[1]

def process_next_job() -> dict | None:
    incoming_dir = REPO_ROOT / "jobs" / "incoming"
    processing_dir = REPO_ROOT / "jobs" / "processing"
    completed_dir = REPO_ROOT / "jobs" / "completed"
    failed_dir = REPO_ROOT / "jobs" / "failed"

    files = sorted(incoming_dir.glob("*.json"))
    if not files:
        return None

    src = files[0]
    proc = processing_dir / src.name
    os.replace(src, proc)

    job = read_json(proc)
    job["auto_publish_allowed"] = False
    job["requires_manual_approval"] = True
    job["updated_at"] = now_iso()

    agent_name = job.get("next_agent") or job.get("agent") or "planner"
    job["agent"] = agent_name

    if agent_name == "planner":
        job = planner_agent.run(job)
    elif agent_name == "video_generator":
        job = video_generator_agent.run(job, REPO_ROOT)
    elif agent_name == "metadata":
        job = metadata_agent.run(job, REPO_ROOT)
    elif agent_name == "studio":
        job = studio_agent.run(job, REPO_ROOT)
    elif agent_name == "gatekeeper":
        job = gatekeeper_agent.run(job, REPO_ROOT)
    else:
        job["status"] = "FAILED"
        job["error"] = f"Unknown agent: {agent_name}"

    job["updated_at"] = now_iso()
    status = job.get("status")

    if status in ("READY_FOR_MANUAL_UPLOAD",):
        write_json_atomic(completed_dir / src.name, job)
        proc.unlink(missing_ok=True)
    elif status in ("FAILED", "REJECTED"):
        write_json_atomic(failed_dir / src.name, job)
        proc.unlink(missing_ok=True)
    else:
        # WAITING_FOR_PROVIDER या intermediate step: processing में सुरक्षित रखें
        write_json_atomic(proc, job)

    return job

if __name__ == "__main__":
    res = process_next_job()
    print(res)
