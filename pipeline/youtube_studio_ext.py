import json
from pathlib import Path
from googleapiclient.http import MediaFileUpload
try:
    from pipeline.youtube_upload import get_service
except ImportError:
    from .youtube_upload import get_service

REPO = Path(__file__).resolve().parents[1]
HISTORY = REPO / "pipeline" / "upload_history.json"

def record_history(entry: dict):
    items = []
    if HISTORY.exists():
        try:
            items = json.loads(HISTORY.read_text(encoding="utf-8"))
            if not isinstance(items, list):
                items = []
        except Exception:
            items = []
    items.append(entry)
    HISTORY.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

def list_recent_comments(video_id: str, max_results: int = 20):
    yt = get_service()
    res = yt.commentThreads().list(
        part="snippet,replies",
        videoId=video_id,
        maxResults=max_results,
        textFormat="plainText",
    ).execute()
    return res.get("items", [])

def reply_to_comment(parent_id: str, text: str):
    yt = get_service()
    body = {"snippet": {"parentId": parent_id, "textOriginal": text}}
    return yt.comments().insert(part="snippet", body=body).execute()

def set_thumbnail(video_id: str, image_path: Path):
    yt = get_service()
    media = MediaFileUpload(str(image_path), resumable=True)
    return yt.thumbnails().set(videoId=video_id, media_body=media).execute()

def get_video_stats(video_ids: list[str]):
    if not video_ids:
        return []
    yt = get_service()
    res = yt.videos().list(
        part="snippet,status,statistics",
        id=",".join(video_ids[:50]),
    ).execute()
    return res.get("items", [])
