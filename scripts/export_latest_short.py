import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.pipeline_policy import (
    AGENT_PUBLISH,
    AUTO_PUBLISH,
    MANUAL_ONLY,
    validate_policy,
)

VIDEO = ROOT / "media/renders/latest_short.mp4"
MANIFEST = ROOT / "media/renders/latest_manifest.json"
DOWNLOADS = Path.home() / "storage/downloads"
EXPORT_NAME = "AnkitStudio_latest_short.mp4"


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_manifest():
    if not MANIFEST.is_file():
        raise RuntimeError("MANIFEST_MISSING")
    with open(MANIFEST, encoding="utf-8") as file:
        data = json.load(file)
    expected = data.get("sha256")
    if not isinstance(expected, str):
        raise RuntimeError("MANIFEST_SHA256_MISSING")
    return data, expected.lower()


def verify_video():
    validate_policy()
    if not MANUAL_ONLY or AUTO_PUBLISH or AGENT_PUBLISH:
        raise RuntimeError("PUBLISH_LOCK_VIOLATION")
    if not VIDEO.is_file():
        raise RuntimeError("LATEST_VIDEO_MISSING")
    if VIDEO.stat().st_size <= 0:
        raise RuntimeError("EMPTY_VIDEO")

    manifest, expected = load_manifest()
    actual = sha256_file(VIDEO)
    if actual != expected:
        raise RuntimeError("SHA256_MISMATCH")

    recorded_path = manifest.get("file_path")
    if recorded_path:
        recorded = Path(recorded_path)
        if not recorded.is_absolute():
            recorded = ROOT / recorded
        if recorded.resolve() != VIDEO.resolve():
            raise RuntimeError("MANIFEST_PATH_MISMATCH")

    print("[PASS] SOURCE VIDEO")
    print("[PASS] SHA256 VERIFIED")
    print("[SHA256]", actual)
    return actual


def export_video(expected_hash):
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    destination = DOWNLOADS / EXPORT_NAME
    temporary = destination.with_suffix(".tmp.mp4")

    shutil.copy2(VIDEO, temporary)
    copied_hash = sha256_file(temporary)
    if copied_hash != expected_hash:
        temporary.unlink(missing_ok=True)
        raise RuntimeError("EXPORT_HASH_MISMATCH")

    temporary.replace(destination)
    print("[PASS] EXPORT COMPLETE")
    print("[FILE]", destination)
    return destination


def share_video(path):
    command = shutil.which("termux-share")
    if not command:
        raise RuntimeError("TERMUX_SHARE_NOT_INSTALLED")
    subprocess.run(
        [command, "-a", "send", "-c", "video/mp4", "-t", "Ankit Studio Video", str(path)],
        check=True,
    )
    print("[PASS] ANDROID SHARE INTENT OPENED")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--confirm-reviewed", action="store_true")
    parser.add_argument("--share", action="store_true")
    args = parser.parse_args()

    if not args.confirm_reviewed:
        raise RuntimeError("MANUAL_REVIEW_CONFIRMATION_REQUIRED")

    digest = verify_video()
    exported = export_video(digest)
    if args.share:
        share_video(exported)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("[EXPORT ERROR]", error)
        sys.exit(1)
