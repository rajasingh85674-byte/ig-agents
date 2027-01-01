from pathlib import Path

def upload_private_draft(mp4_path: Path, metadata: dict, token_path: Path) -> dict:
    if not token_path.exists():
        raise FileNotFoundError("Missing secrets/token.json; OAuth authorization required")
    privacy = metadata.get("privacyStatus", "private")
    if privacy not in ("private", "unlisted"):
        privacy = "private"
    return {
        "status": "MANUAL_UPLOAD_REQUIRED",
        "mp4": str(mp4_path),
        "privacyStatus": privacy,
        "auto_publish_allowed": False,
    }
