from pathlib import Path
from igbrain.youtube_client import fetch_channel_stats

CONFIG_DIR = Path.home() / ".config/ankit-studio"
READONLY_TOKEN = CONFIG_DIR / "youtube-readonly.json"
UPLOAD_TOKEN = CONFIG_DIR / "youtube-upload.json"


def get_channel_connection_status() -> dict:
    if not READONLY_TOKEN.exists():
        return {"connected": False, "reason": "READONLY_TOKEN_MISSING"}
    stats = fetch_channel_stats(str(READONLY_TOKEN))
    return {
        **stats,
        "upload_token_present": UPLOAD_TOKEN.exists(),
        "manual_only": True,
        "auto_publish": False,
        "agent_publish": False,
    }
