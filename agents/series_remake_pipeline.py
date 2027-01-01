import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIBRARY_FILE = ROOT / "agents" / "video_library.jsonl"
HISTORY_FILE = ROOT / "pipeline" / "upload_history.json"
CAST_FILE = ROOT / "assets" / "cast_manifest.json"
OUT_FILE = ROOT / "agents" / "series_9parts_plan.json"

def load_json_safe(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default

def pick_top_viral_topic(fallback_topic: str) -> dict:
    history = load_json_safe(HISTORY_FILE, [])
    if isinstance(history, list) and history:
        best = max(
            history,
            key=lambda x: (x.get("views", 0), x.get("likes", 0)) if isinstance(x, dict) else 0,
            default=None,
        )
        if isinstance(best, dict) and (best.get("title") or best.get("topic")):
            return {
                "source": "upload_history.json",
                "topic": best.get("title") or best.get("topic"),
                "video_id": best.get("video_id", ""),
            }
    return {"source": "fallback", "topic": fallback_topic, "video_id": ""}

def pick_new_cast(used_ids: set) -> list:
    cast = load_json_safe(CAST_FILE, {}).get("characters", [])
    fresh = [c for c in cast if c.get("id") not in used_ids]
    return fresh if fresh else cast

def append_library_line(entry: dict) -> None:
    LIBRARY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LIBRARY_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def build_9_part_remake(total_minutes: int = 60, fallback_topic: str = "desi comedy remake") -> dict:
    viral = pick_top_viral_topic(fallback_topic)
    new_cast = pick_new_cast({"raju", "shamu"})
    total_sec = total_minutes * 60
    part_sec = round(total_sec / 9)

    parts = []
    for idx in range(1, 10):
        start_sec = (idx - 1) * part_sec
        end_sec = total_sec if idx == 9 else idx * part_sec
        char = new_cast[(idx - 1) % max(1, len(new_cast))] if new_cast else {"id": "new_lead"}
        parts.append({
            "part": idx,
            "of": 9,
            "start_sec": start_sec,
            "end_sec": end_sec,
            "duration_sec": end_sec - start_sec,
            "remake_style": f"fresh_style_v{idx}",
            "character": char.get("id", "new_lead"),
            "output_path": f"/sdcard/DCIM/AnkitStudio/remake_part_{idx:02d}.mp4",
            "manual_approved": False,
        })

    plan = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source_viral": viral,
        "script_preserved": True,
        "parts_count": 9,
        "note": "60 min / 9 parts = ~6m40s each (for 20m slots use 3 parts).",
        "qa": {"auto_publish_allowed": False, "requires_manual_approval": True},
        "parts": parts,
    }
    OUT_FILE.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")

    append_library_line({
        "ts": plan["created_at"],
        "topic": viral["topic"],
        "parts": 9,
        "status": "QUEUED_FOR_LOCAL_RENDER_AND_REVIEW",
    })
    return plan

if __name__ == "__main__":
    res = build_9_part_remake(total_minutes=60)
    print(f"Saved {OUT_FILE} | parts={res['parts_count']} | auto_publish={res['qa']['auto_publish_allowed']}")
