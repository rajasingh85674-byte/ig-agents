import os, sys
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"]

def get_service(client_secrets="client_secret.json", token_file="token.json"):
    creds = None
    if os.path.exists(token_file):
        creds = Credentials.from_authorized_user_file(token_file, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(client_secrets, SCOPES)
            flow.redirect_uri = "http://localhost:8080/"
            auth_url, _ = flow.authorization_url(
                access_type="offline",
                include_granted_scopes="true",
                prompt="select_account consent",
            )
            print("\nOPEN THIS URL IN PHONE BROWSER:\n" + auth_url + "\n", flush=True)
            redirect_response = input("Paste the full localhost redirect URL here: ").strip()
            flow.fetch_token(authorization_response=redirect_response)
            creds = flow.credentials
        with open(token_file, "w") as f:
            f.write(creds.to_json())
    return build("youtube", "v3", credentials=creds)

def upload_video(file_path, title, description="", tags=None, privacy="unlisted"):
    youtube = get_service()
    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": tags or ["comedy", "shorts"],
            "categoryId": "23",
        },
        "status": {"privacyStatus": privacy},
    }
    media = MediaFileUpload(file_path, chunksize=-1, resumable=True)
    req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    print("UPLOADED_ID:", resp.get("id"), flush=True)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 youtube_uploader.py <video.mp4> <title> [privacy]")
        sys.exit(1)
    privacy = sys.argv[3] if len(sys.argv) > 3 else "unlisted"
    upload_video(sys.argv[1], sys.argv[2], privacy=privacy)
