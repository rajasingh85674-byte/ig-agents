"""Optional Instagram Graph API publisher. Dry run unless --publish is given.

A real post needs: an item approved in state.json, its export folder,
--publish, --confirm ID, a public --video-url, IG_ACCESS_TOKEN and IG_USER_ID.
"""
import argparse
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from agents.publisher_agent import EXPORTS
from core import store


HOSTS = ("graph.instagram.com", "graph.facebook.com")


def api(method, path, params, env):
    host = env.get("IG_API_HOST") or "graph.instagram.com"
    if host not in HOSTS:  # the token must never go anywhere else
        raise SystemExit("IG_API_HOST must be " + " or ".join(HOSTS))
    version = env.get("IG_API_VERSION") or "v26.0"
    url = f"https://{host}/{version}/{path}"
    data = urllib.parse.urlencode(params).encode() if params else None
    if method == "GET" and params:
        url, data = f"{url}?{data.decode()}", None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {env['IG_ACCESS_TOKEN']}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as res:
            return json.load(res)
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        raise SystemExit(f"Instagram API error {e.code}: {detail}")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def approved(state, item_id=None):
    return [i for i in state.get("review_queue", [])
            if i.get("status") == "approved" and item_id in (None, i.get("id"))]


def preview(state_path, item_id, env):
    items = approved(store.read_json(state_path), item_id)
    print("DRY RUN: nothing is sent to Instagram.")
    for name in ("IG_ACCESS_TOKEN", "IG_USER_ID"):
        print(f"{name}: {'set' if env.get(name) else 'missing'}")
    if not items:
        print("No approved items.")
    for i in items:
        print(f"- {i['id']}: {i['brief']['hook']}")


def publish(item_id, video_url, state_path=store.STATE, exports=EXPORTS,
            env=os.environ, call=api, wait=time.sleep):
    if env.get("GITHUB_ACTIONS"):
        raise SystemExit("Publishing is disabled in GitHub Actions.")
    missing = [n for n in ("IG_ACCESS_TOKEN", "IG_USER_ID") if not env.get(n)]
    if missing:
        raise SystemExit("Set " + ", ".join(missing))
    if not (video_url or "").startswith("https://"):
        raise SystemExit("--video-url must be a public https link to the finished video.")
    items = approved(store.read_json(state_path), item_id)
    if not item_id or not items:
        raise SystemExit(f"{item_id} is not an approved item.")
    if items[0].get("publish_started_at"):
        raise SystemExit("Already attempted. Check Instagram before doing anything else.")
    caption_file = exports / item_id / "caption.txt"
    if not caption_file.exists():
        raise SystemExit("Export it first: python -m agents.publisher_agent")
    caption = caption_file.read_text(encoding="utf-8").strip()
    if len(caption) > 2200 or len(re.findall(r"#\w+", caption)) > 30:
        raise SystemExit("Caption limit is 2200 characters and 30 hashtags.")

    user = env["IG_USER_ID"]
    box = call("POST", f"{user}/media",
               {"media_type": "REELS", "video_url": video_url, "caption": caption}, env)["id"]
    for _ in range(10):  # up to about 5 minutes
        status = call("GET", box, {"fields": "status_code"}, env).get("status_code")
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            raise SystemExit(f"Video processing failed: {status}")
        wait(30)
    else:
        raise SystemExit("Video still processing. Nothing was published.")

    def mark(**fields):
        state = store.read_json(state_path)
        approved(state, item_id)[0].update(fields)
        store.write_json(state_path, state)

    # recorded BEFORE publishing, so a lost reply can't cause a double post
    mark(publish_started_at=now())
    media_id = call("POST", f"{user}/media_publish", {"creation_id": box}, env)["id"]
    mark(published_at=now(), media_id=media_id)
    return media_id


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m agents.instagram_publisher")
    ap.add_argument("id", nargs="?")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="default")
    mode.add_argument("--publish", action="store_true")
    ap.add_argument("--confirm", metavar="ID", help="repeat the id to approve posting")
    ap.add_argument("--video-url")
    args = ap.parse_args(argv)
    if not args.publish:
        return preview(store.STATE, args.id, os.environ)
    if not args.id or args.confirm != args.id:
        raise SystemExit("To post, pass the id and --confirm with the same id.")
    print("Published, media id", publish(args.id, args.video_url))


if __name__ == "__main__":
    import sys

    from core.voice_status import status
    with status("instagram_publisher", " ".join(sys.argv[1:3])):
        main()
