"""Instagram / YouTube wrapper with approval and dry-run checks.

python -m agents.multi_publisher ID instagram|youtube
Real Instagram post: add --live --confirm ID --video-url https://...
"""
import argparse

from agents import instagram_publisher, publisher_agent
from core import approval_queue, store

PLATFORMS = ("instagram", "youtube")


def publish(item_id, platform, dry_run=approval_queue.DRY_RUN, confirm="",
            video_url="", state_path=store.STATE, exports=publisher_agent.EXPORTS):
    if platform not in PLATFORMS:
        raise SystemExit(f"Unknown platform: {platform}")
    item = approval_queue.require_approved(item_id, state_path)
    if dry_run:
        return f"DRY RUN {platform}: {item_id} | {item['brief']['hook']} | nothing sent"
    if confirm != item_id:
        raise SystemExit("Live post needs --confirm with the same id")
    if platform == "youtube":
        raise SystemExit("YouTube live upload is not implemented yet")
    if not (exports / item_id).exists():
        exports.mkdir(parents=True, exist_ok=True)
        publisher_agent.export_item(item, exports)
    media = instagram_publisher.publish(item_id, video_url, state_path, exports)
    return f"Published: {media}"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m agents.multi_publisher")
    ap.add_argument("id")
    ap.add_argument("platform", choices=PLATFORMS)
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--confirm", default="")
    ap.add_argument("--video-url", default="")
    a = ap.parse_args(argv)
    print(publish(a.id, a.platform, not a.live, a.confirm, a.video_url))


if __name__ == "__main__":
    main()
