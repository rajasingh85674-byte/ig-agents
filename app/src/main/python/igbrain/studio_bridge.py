import hashlib
import json
from pathlib import Path
from typing import Any

from igbrain.youtube_client import fetch_channel_stats

CONFIG_DIR = Path.home() / ".config/ankit-studio"
READONLY_TOKEN = CONFIG_DIR / "youtube-readonly.json"
UPLOAD_TOKEN = CONFIG_DIR / "youtube-upload.json"

MANUAL_ONLY = True
AUTO_PUBLISH = False
AGENT_PUBLISH = False
EXPECTED_CHANNEL_ID = "UCTGDbnoOFlhkW8D1IUrvfFsA"


def compute_sha256(file_path: str) -> str:
    path = Path(file_path)
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _extract_channel_id(stats: dict[str, Any]) -> str | None:
    if stats.get("channel_id"):
        return stats["channel_id"]
    channel = stats.get("channel")
    if isinstance(channel, dict) and channel.get("id"):
        return channel["id"]
    items = stats.get("items")
    if isinstance(items, list) and items and isinstance(items[0], dict):
        return items[0].get("id")
    return None


def get_channel_connection_status() -> dict[str, Any]:
    if not READONLY_TOKEN.exists():
        return {"connected": False, "reason": "READONLY_TOKEN_MISSING"}
    stats = fetch_channel_stats(str(READONLY_TOKEN))
    return {
        **stats,
        "upload_token_present": UPLOAD_TOKEN.exists(),
        "manual_only": MANUAL_ONLY,
        "auto_publish": AUTO_PUBLISH,
        "agent_publish": AGENT_PUBLISH,
    }


def verify_draft_manifest(manifest_path: str) -> dict[str, Any]:
    m_path = Path(manifest_path)
    if not m_path.exists():
        return {"ok": False, "reason": "MANIFEST_MISSING"}

    manifest = json.loads(m_path.read_text(encoding="utf-8"))
    video_path = Path(manifest.get("video_path", ""))
    expected_sha = manifest.get("sha256", "")

    if not video_path.exists():
        return {"ok": False, "reason": "DRAFT_VIDEO_MISSING"}

    actual_sha = compute_sha256(str(video_path))
    if not expected_sha or actual_sha != expected_sha:
        return {
            "ok": False,
            "reason": "SHA256_MISMATCH",
            "expected": expected_sha,
            "actual": actual_sha,
        }

    return {
        "ok": True,
        "video_path": str(video_path),
        "sha256": actual_sha,
        "title": manifest.get("title", "Untitled Draft"),
        "privacy_status": "private",
    }


def gated_upload_draft(
    manifest_path: str,
    user_confirmed: bool,
    dual_flag_approved: bool,
    dry_run: bool = True,
) -> dict[str, Any]:
    if not (MANUAL_ONLY and not AUTO_PUBLISH and not AGENT_PUBLISH):
        return {"ok": False, "reason": "SECURITY_LOCKS_VIOLATED"}

    if not (user_confirmed and dual_flag_approved):
        return {"ok": False, "reason": "DUAL_APPROVAL_REQUIRED"}

    if not UPLOAD_TOKEN.exists():
        return {"ok": False, "reason": "UPLOAD_TOKEN_MISSING"}

    stats = fetch_channel_stats(str(READONLY_TOKEN))
    actual_channel_id = (_extract_channel_id(stats) or "").strip()
    if actual_channel_id != EXPECTED_CHANNEL_ID.strip():
        return {
            "ok": False,
            "reason": "CHANNEL_IDENTITY_MISMATCH",
            "expected": EXPECTED_CHANNEL_ID,
            "actual": actual_channel_id,
            "keys": list(stats.keys()) if isinstance(stats, dict) else None,
        }

    check = verify_draft_manifest(manifest_path)
    if not check.get("ok"):
        return check

    if dry_run:
        return {
            "ok": True,
            "mode": "DRY_RUN",
            "channel_id": EXPECTED_CHANNEL_ID,
            "privacy_status": "private",
            "sha256": check["sha256"],
            "video_path": check["video_path"],
            "upload_called": False,
        }

    return {
        "ok": False,
        "reason": "LIVE_UPLOAD_NOT_ENABLED_YET",
        "privacy_status": "private",
        "sha256": check["sha256"],
    }
