"""Review pending briefs: list, show, approve, edit, reject. Stdlib only."""
import argparse
import json
import os
import shlex
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from agents.planner_agent import copied, parse
from core import store


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def find(state, item_id):
    for item in state.get("review_queue", []):
        if item.get("id") == item_id:
            return item
    raise SystemExit(f"No item with id {item_id}")


def pending(state, item_id):
    item = find(state, item_id)
    if item.get("status") != "pending":
        raise SystemExit(f"{item_id} is already {item.get('status')}")
    return item


def decide(path, item_id, status, reason=None):
    state = store.read_json(path)
    item = pending(state, item_id)
    item.update(status=status, reviewed_at=now())
    if reason:
        item["reason"] = reason
    store.write_json(path, state)


def open_editor(text):
    with tempfile.TemporaryDirectory() as d:
        file = Path(d, "brief.json")
        file.write_text(text, encoding="utf-8")
        editor = shlex.split(os.environ.get("EDITOR") or "nano")
        subprocess.run([*editor, str(file)], check=True)
        return file.read_text(encoding="utf-8")


def edit(path, item_id, editor=open_editor):
    old = pending(store.read_json(path), item_id)["brief"]
    text = editor(json.dumps(old, ensure_ascii=False, indent=2))
    try:
        new = parse(text)
    except ValueError as e:
        raise SystemExit(f"Not saved: {e}")
    if new == old:
        return "No changes."
    state = store.read_json(path)  # re-read after the editor closes
    item = pending(state, item_id)
    item.update(brief=new, edited_at=now())
    store.write_json(path, state)
    source = state.get("winner_reel") or {}
    if source.get("id") == item.get("source_id") and copied(new, source):
        return "Saved, still pending. WARNING: it repeats source wording."
    return "Saved, still pending."


def main(argv=None, path=store.STATE):
    ap = argparse.ArgumentParser(prog="python -m core.review_cli")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("list")
    for name in ("show", "approve", "edit", "reject"):
        p = sub.add_parser(name)
        p.add_argument("id")
        if name == "reject":
            p.add_argument("--reason")
    args = ap.parse_args(argv)

    if args.cmd in (None, "list"):
        items = [i for i in store.read_json(path).get("review_queue", [])
                 if i.get("status") == "pending"]
        for i in items:
            print(f"{i['id']}  {i.get('created_at', '')[:10]}  {i['brief']['hook']}")
        if not items:
            print("Nothing pending.")
    elif args.cmd == "show":
        print(json.dumps(find(store.read_json(path), args.id), ensure_ascii=False, indent=2))
    elif args.cmd == "edit":
        print(edit(path, args.id))
    else:
        status = "approved" if args.cmd == "approve" else "rejected"
        decide(path, args.id, status, getattr(args, "reason", None))
        print(f"{args.id} {status}. Nothing was published.")


if __name__ == "__main__":
    import sys

    from core.voice_status import status
    with status("review_cli", " ".join(sys.argv[1:3])):
        main()
