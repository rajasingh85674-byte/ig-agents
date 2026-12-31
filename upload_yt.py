import json
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
creds = Credentials.from_authorized_user_file(str(Path.home() / "ig-agents/token.json"), SCOPES)
yt = build("youtube", "v3", credentials=creds)

import os, sys
video_path = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("VIDEO_PATH", "/data/data/com.termux/files/home/storage/downloads/agent_final.mp4")
body = {
    "snippet": {
        "title": "Chai time",
        "description": "Chai time reel",
        "categoryId": "22",
    },
    "status": {
        "privacyStatus": "unlisted",
    },
}

media = MediaFileUpload(video_path, mimetype="video/mp4", resumable=True)
req = yt.videos().insert(part="snippet,status", body=body, media_body=media)

response = None
while response is None:
    status, response = req.next_chunk()
    if status:
        print(f"Upload progress: {int(status.progress() * 100)}%")

print("Uploaded video ID:", response.get("id"))
