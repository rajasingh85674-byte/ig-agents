import os
import subprocess
import sys
from pathlib import Path
from .manifest_manager import verify_manifest

def run_safe_youtube_unlisted_upload(
    video_path: str = "media/renders/latest_short.mp4",
    manifest_path: str = "media/renders/latest_manifest.json",
    log_path: str = "media/yt_studio.log",
    upload_script: str = "upload_yt.py",
) -> str:
    manual_only = os.getenv("MANUAL_ONLY", "True").lower() == "true"
    auto_publish = os.getenv("AUTO_PUBLISH", "False").lower() == "true"
    agent_publish = os.getenv("AGENT_PUBLISH", "False").lower() == "true"
    if not manual_only or auto_publish or agent_publish:
        raise RuntimeError("UPLOAD BLOCKED: safety flags violated")

    ok, reason = verify_manifest(video_path, manifest_path)
    log_p = Path(log_path)
    log_p.parent.mkdir(parents=True, exist_ok=True)
    if not ok:
        with log_p.open("a") as f:
            f.write(f"{reason} | video={video_path}\n")
        raise RuntimeError(reason)

    env = os.environ.copy()
    env["VIDEO_PATH"] = str(Path(video_path).resolve())
    env["MANUAL_ONLY"] = "True"
    env["AUTO_PUBLISH"] = "False"
    env["AGENT_PUBLISH"] = "False"

    proc = subprocess.run(
        [sys.executable, upload_script],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    with log_p.open("a") as f:
        f.write(f"VERIFIED_UPLOAD | video={video_path} | {proc.stdout.strip()}\n")
    return proc.stdout.strip()
