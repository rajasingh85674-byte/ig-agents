import json, os, shutil, time
from pathlib import Path
from youtube_upload import upload_video
from youtube_studio_ext import record_history

ROOT = Path(__file__).resolve().parent
QUEUE = ROOT / "queue"
UPLOADED = ROOT / "uploaded"
BACKOFF = ROOT / "upload_backoff.json"
DRAFTS = ROOT / "community" / "drafts.json"

UPLOADED.mkdir(parents=True, exist_ok=True)

def load_draft(idx: int):
    if not DRAFTS.exists():
        return None
    try:
        items = json.loads(DRAFTS.read_text(encoding="utf-8"))
        if isinstance(items, list) and idx < len(items):
            return items[idx]
    except Exception:
        pass
    return None

def main():
    privacy = os.environ.get("YT_PRIVACY", "private").strip() or "private"
    now = int(time.time())
    if BACKOFF.exists():
        b = json.loads(BACKOFF.read_text(encoding="utf-8"))
        rem = int(b.get("blocked_until_epoch", 0)) - now
        if rem > 0:
            print(f"backoff_active:{rem}")
            return 1

    files = sorted(QUEUE.glob("*.mp4"))
    if not files:
        print("queue_empty")
        return 0

    for i, f in enumerate(files):
        if f.stat().st_size < 1024:
            record_history({"ts": now, "file": f.name, "status": "skipped_small"})
            print(f"skip_small:{f.name}")
            continue
        draft = load_draft(i) or {}
        title = (draft.get("title") or f.stem)[:100]
        desc = draft.get("text") or ""
        res = upload_video(f, title=title, description=desc, privacy_status=privacy)
        vid = res.get("id", "")
        shutil.move(str(f), str(UPLOADED / f.name))
        record_history({"ts": int(time.time()), "file": f.name, "video_id": vid, "privacy": privacy, "status": "uploaded"})
        print(f"uploaded:{f.name}->{vid}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
