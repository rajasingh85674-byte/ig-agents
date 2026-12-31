import json
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import AuthorizedSession

DEFAULT_TOKEN_PATH = Path.home() / "cyberpunk-ai-uploader/token.json"
COMMENTS_URL = "https://www.googleapis.com/youtube/v3/commentThreads"


def load_session(token_path: Path = DEFAULT_TOKEN_PATH) -> AuthorizedSession:
    creds = Credentials.from_authorized_user_file(str(token_path))
    return AuthorizedSession(creds)


def fetch_comment_threads(video_id: str, session: AuthorizedSession | None = None, max_results: int = 20) -> dict:
    s = session or load_session()
    resp = s.get(
        COMMENTS_URL,
        params={"part": "snippet", "videoId": video_id, "maxResults": max_results},
    )
    if resp.status_code == 404:
        return {"status": "skipped_not_found", "video_id": video_id, "items": []}
    if resp.status_code == 403:
        return {"status": "skipped_comments_disabled", "video_id": video_id, "items": []}
    resp.raise_for_status()
    data = resp.json()
    return {"status": "ok", "video_id": video_id, "items": data.get("items", [])}


def run_for_item(item: dict, dry_run: bool = True, token_path: Path = DEFAULT_TOKEN_PATH) -> dict:
    video_id = item.get("yt_id") or item.get("video_id")
    if not video_id:
        return {"status": "skipped_no_video_id", "item_id": item.get("id")}
    res = fetch_comment_threads(video_id, session=load_session(token_path))
    res["dry_run"] = dry_run
    res["item_id"] = item.get("id")
    return res
