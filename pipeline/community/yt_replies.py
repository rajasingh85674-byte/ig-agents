import json
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

REPO = Path(__file__).resolve().parents[2]
SECRETS = REPO / ".secrets"
CFG = json.loads((REPO / "pipeline" / "agents_config.json").read_text(encoding="utf-8"))
OUT = Path(__file__).resolve().parent / "replies_draft.json"

def get_yt():
    creds = Credentials.from_authorized_user_file(
        str(SECRETS / "token.json"),
        CFG["youtube"]["scopes"],
    )
    return build("youtube", "v3", credentials=creds)

def fetch_drafts(max_threads=10):
    yt = get_yt()
    ch = yt.channels().list(part="id,snippet", mine=True).execute()
    items = ch.get("items", [])
    if not items:
        print("No YouTube channel found for this OAuth token.")
        return
    channel_id = items[0]["id"]
    title = items[0]["snippet"]["title"]

    res = yt.commentThreads().list(
        part="snippet",
        allThreadsRelatedToChannelId=channel_id,
        maxResults=max_threads,
        textFormat="plainText",
    ).execute()

    drafts = []
    for t in res.get("items", []):
        top = t["snippet"]["topLevelComment"]["snippet"]
        text = top.get("textDisplay", "")
        author = top.get("authorDisplayName", "Viewer")
        drafts.append({
            "thread_id": t["id"],
            "author": author,
            "comment": text,
            "status": "needs_approval",
            "draft_reply": "Thanks for watching! Hum next update jaldi share karenge.",
        })

    OUT.write_text(json.dumps(drafts, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Channel: {title} | Drafts saved: {len(drafts)} -> {OUT}")

if __name__ == "__main__":
    fetch_drafts()
