"""Export approved briefs as ready-to-post folders. Never posts anything."""
import json
import re
import shutil

from core import store

EXPORTS = store.ROOT / "data" / "exports"


def hashtags(raw):
    tags = raw.split() if isinstance(raw, str) else raw or []
    clean = ("#" + str(t).strip().lstrip("#").replace(" ", "") for t in tags)
    return list(dict.fromkeys(t for t in clean if t != "#"))


def script(brief):
    lines = [f"HOOK: {brief['hook']}", "", "SCENES"]
    for n, s in enumerate(brief["scenes"], 1):
        lines.append(f"{n}. [{s.get('seconds', '?')}s] {s['visual']}")
        if s.get("on_screen_text"):
            lines.append(f"   Text: {s['on_screen_text']}")
    return "\n".join(lines + ["", "VOICEOVER", brief["voiceover"], ""])


def export_item(item, out=EXPORTS):
    item_id = str(item.get("id", ""))
    if not re.fullmatch(r"[A-Za-z0-9_-]+", item_id):
        raise ValueError(f"Unsafe item id: {item_id!r}")
    if item.get("status") != "approved" or not item.get("reviewed_at"):
        raise ValueError(f"{item_id} is not approved")
    brief = item["brief"]
    bundle = {"id": item_id, "approved_at_utc": item["reviewed_at"],
              "hook": brief["hook"], "scenes": brief["scenes"],
              "voiceover": brief["voiceover"],
              "caption": str(brief.get("caption") or ""),
              "hashtags": hashtags(brief.get("hashtags"))}
    post = "\n\n".join(x for x in (bundle["caption"], " ".join(bundle["hashtags"])) if x)

    final, tmp = out / item_id, out / f".{item_id}.tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    (tmp / "script.txt").write_text(script(brief), encoding="utf-8")
    (tmp / "caption.txt").write_text(post + "\n", encoding="utf-8")
    store.write_json(tmp / "bundle.json", bundle)
    tmp.rename(final)  # a folder appears only once it is complete
    return final


def run(state_path=store.STATE, out=EXPORTS):
    done = []
    for item in store.read_json(state_path).get("review_queue", []):
        # existing folders are left alone so your hand edits survive
        if item.get("status") == "approved" and not (out / str(item.get("id"))).exists():
            done.append(export_item(item, out))
    return done


if __name__ == "__main__":
    from core.voice_status import status
    with status("publisher"):
        exported = run()
        for folder in exported:
            print(folder)
            bundle_path = folder / "bundle.json"
            if not bundle_path.exists():
                print("  WARNING: missing bundle.json")
                continue
            bundle_data = json.loads(bundle_path.read_text(encoding="utf-8"))
            if not bundle_data.get("caption"):
                print("  WARNING: no caption; add one before posting.")
        if not exported:
            print("Nothing new to export.")
