import argparse, json
from pathlib import Path
from agents.publisher_agent import EXPORTS
from core import store

VOICE_LOG = store.ROOT / "data" / "voice_log.txt"

def build_report(state_path=store.STATE, exports_dir=EXPORTS):
    state = store.read_json(state_path) if state_path.exists() else {}
    queue = state.get("review_queue", [])
    running, done, blocked, previews = [], [], [], []
    for item in queue:
        iid = str(item.get("id", "unknown"))
        status = item.get("status", "pending")
        brief = item.get("brief") or {}
        exp_dir = exports_dir / iid
        bundle_ok = (exp_dir / "bundle.json").exists()
        videos = sorted(exp_dir.glob("*.mp4")) if exp_dir.exists() else []
        yt_id, ig_id = item.get("youtube_video_id"), item.get("media_id")
        reasons = []
        if status != "approved": reasons.append(f"status={status}")
        if status == "approved" and not brief.get("scenes"): reasons.append("scenes missing")
        if status == "approved" and not bundle_ok: reasons.append("bundle.json missing")
        if bundle_ok and not videos and not yt_id: reasons.append("mp4 pending")
        if videos or yt_id or ig_id:
            v = videos[0] if videos else None
            previews.append({"id": iid, "video_path": str(v) if v else None, "yt": yt_id, "ig": ig_id})
        if item.get("publish_started_at") and not (yt_id or ig_id):
            running.append({"id": iid, "stage": "uploading"})
        elif yt_id or ig_id:
            done.append({"id": iid, "yt": yt_id, "ig": ig_id})
        elif reasons:
            blocked.append({"id": iid, "reasons": reasons})
        else:
            running.append({"id": iid, "stage": "ready"})
    logs = VOICE_LOG.read_text(encoding="utf-8", errors="replace").splitlines()[-8:] if VOICE_LOG.exists() else []
    return {"winner": (state.get("winner_reel") or {}).get("id"), "running": running, "done": done, "blocked": blocked, "final_videos": previews, "logs": logs}

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    rep = build_report()
    print(json.dumps(rep, ensure_ascii=False, indent=2) if args.json else rep)

if __name__ == "__main__":
    main()
