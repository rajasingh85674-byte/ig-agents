from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from .security_gate import DEFAULT_PRIVACY_STATUS, validate_upload_security

YOUTUBE_READONLY_SCOPE = "https://www.googleapis.com/auth/youtube.readonly"
YOUTUBE_UPLOAD_SCOPE = "https://www.googleapis.com/auth/youtube.upload"


def load_credentials(token_path, required_scope):
    token_file = Path(token_path)
    if not token_file.is_file():
        raise RuntimeError("OAUTH_TOKEN_FILE_NOT_FOUND")
    credentials = Credentials.from_authorized_user_file(str(token_file))
    if not credentials.has_scopes([required_scope]):
        raise RuntimeError("REQUIRED_OAUTH_SCOPE_MISSING")
    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
    if not credentials.valid:
        raise RuntimeError("OAUTH_CREDENTIALS_INVALID")
    return credentials


def fetch_channel_stats(token_path):
    credentials = load_credentials(token_path, YOUTUBE_READONLY_SCOPE)
    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)
    response = youtube.channels().list(part="snippet,statistics", mine=True).execute()
    items = response.get("items", [])
    if not items:
        return {"connected": True, "channel_found": False}
    channel = items[0]
    snippet = channel.get("snippet", {})
    statistics = channel.get("statistics", {})
    return {
        "connected": True,
        "channel_found": True,
        "channel_id": channel.get("id"),
        "channel_name": snippet.get("title"),
        "custom_url": snippet.get("customUrl"),
        "subscribers": statistics.get("subscriberCount"),
        "total_views": statistics.get("viewCount"),
        "video_count": statistics.get("videoCount"),
        "hidden_subscriber_count": statistics.get("hiddenSubscriberCount", False),
    }


def upload_video_manual_gated(
    job,
    vault_dir,
    token_path,
    title,
    description="",
    tags=None,
    category_id="22",
    privacy_status=DEFAULT_PRIVACY_STATUS,
    dry_run=False,
):
    if privacy_status not in ("private", "unlisted"):
        raise RuntimeError("INVALID_PRIVACY_STATUS")
    if not isinstance(job, dict) or job.get("approved") is not True:
        raise RuntimeError("APPROVAL_REJECTED")
    if job.get("manual_confirmation") is not True:
        raise RuntimeError("MANUAL_CONFIRMATION_REQUIRED")
    if job.get("auto_publish_allowed") is not False:
        raise RuntimeError("AUTO_PUBLISH_NOT_DISABLED")

    valid, result = validate_upload_security(job, vault_dir)
    if not valid:
        raise RuntimeError(str(result))

    video_path = Path(result["video_path"])
    if dry_run:
        return {
            "dry_run": True,
            "upload_started": False,
            "approved": True,
            "sha256_verified": True,
            "privacy_status": privacy_status,
            "video_path": str(video_path),
            "sha256": result["sha256"],
        }

    credentials = load_credentials(token_path, YOUTUBE_UPLOAD_SCOPE)
    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", resumable=True)
    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": title,
                "description": description,
                "tags": tags or [],
                "categoryId": category_id,
            },
            "status": {
                "privacyStatus": privacy_status,
                "selfDeclaredMadeForKids": False,
            },
        },
        media_body=media,
    )

    valid, final_result = validate_upload_security(job, vault_dir)
    if not valid:
        raise RuntimeError(f"FINAL_SECURITY_CHECK_FAILED: {final_result}")
    if final_result["sha256"] != result["sha256"]:
        raise RuntimeError("VIDEO_CHANGED_AFTER_INITIAL_CHECK")

    response = request.execute()
    video_id = response.get("id")
    if not video_id:
        raise RuntimeError("YOUTUBE_VIDEO_ID_MISSING")

    return {
        "upload_started": True,
        "upload_success": True,
        "video_id": video_id,
        "privacy_status": response.get("status", {}).get("privacyStatus"),
        "video_url": f"https://www.youtube.com/watch?v={video_id}",
        "sha256": final_result["sha256"],
    }
