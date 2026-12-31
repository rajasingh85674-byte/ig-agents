import importlib.util
"""Instagram / YouTube wrapper with approval and dry-run checks.

python -m agents.multi_publisher ID instagram|youtube
Real Instagram post: add --live --confirm ID --video-url https://...
"""
import argparse

from agents import instagram_publisher, publisher_agent
from core import approval_queue, store
from pathlib import Path
import inspect

PLATFORMS = ("instagram", "youtube")


def _upload_youtube_via_core(video_path: Path, title: str, description: str = "", privacy: str = "unlisted"):
    core_path = Path.home() / "cyberpunk-ai-uploader" / "uploader_core.py"
    if not core_path.exists():
        raise FileNotFoundError(f"uploader_core.py not found: {core_path}")
    spec = importlib.util.spec_from_file_location("uploader_core", str(core_path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for fn_name in ("upload_video", "upload_youtube", "upload"):
        fn = getattr(mod, fn_name, None)
        if not callable(fn):
            continue
        params = inspect.signature(fn).parameters
        kwargs = {}
        if "title" in params:
            kwargs["title"] = title
        if "description" in params:
            kwargs["description"] = description
        for k in ("privacy", "privacy_status", "visibility"):
            if k in params:
                kwargs[k] = privacy
                break
        try:
            return fn(str(video_path), **kwargs)
        except TypeError:
            return fn(str(video_path), title, description)
    raise AttributeError("No upload function found in uploader_core.py")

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
        if not (exports / item_id).exists():
            exports.mkdir(parents=True, exist_ok=True)
            publisher_agent.export_item(item, exports)
        videos = sorted((exports / item_id).glob("*.mp4"))
        if not videos and video_url and Path(video_url).exists():
            videos = [Path(video_url)]
        if not videos:
            raise SystemExit(f"YouTube upload ke liye .mp4 nahi mila: {exports / item_id}")
        title = (item.get("brief") or {}).get("title") or f"Draft {item_id}"
        desc = (item.get("brief") or {}).get("caption") or ""
        yt_id = _upload_youtube_via_core(videos[0], title=title, description=desc, privacy="unlisted")
        return f"Published YouTube: {yt_id}"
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


