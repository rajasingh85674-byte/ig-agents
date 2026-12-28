import os, runpy
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
BASE = Path(__file__).resolve().parent

def get_yt_client():
    token_path = BASE / "token.json"
    if not token_path.exists():
        raise FileNotFoundError("token.json missing; run auth_yt.py on desktop/Termux first")
    creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    return build("youtube", "v3", credentials=creds)

def upload_reel(video_path: str, title: str = "Chai time", privacy: str = "unlisted"):
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video not found: {video_path}")
    yt = get_yt_client()
    ns = {"yt": yt, "video_path": video_path, "title": title, "privacy": privacy}
    runpy.run_path(str(BASE / "upload_yt.py"), init_globals=ns)
    return ns.get("response")
