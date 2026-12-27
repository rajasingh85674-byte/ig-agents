import subprocess
from pathlib import Path
"""Stub for an external video API. No local rendering, no network calls yet."""
import os
import sys

from agents.publisher_agent import EXPORTS
from core import store


def build_request(bundle):
    """Provider-neutral payload; adapt it once a video API is chosen."""
    return {"aspect_ratio": "9:16", "scenes": bundle["scenes"],
            "voiceover": bundle["voiceover"]}


def submit(payload, env=os.environ):
    """TODO: call the provider using ANIMATOR_API_URL and ANIMATOR_API_KEY."""
    raise NotImplementedError("No video API connected yet.")



def _render_local_mp4(item_id: str, bundle: dict, exports: Path) -> Path:
    out_dir = exports / item_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = out_dir / f"{item_id}.mp4"
    title = ((bundle.get("brief") or {}).get("title") or item_id).replace(":", " -").replace("'", "")
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "color=c=0x101820:s=1080x1920:d=5:r=24",
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-shortest",
        "-c:a", "aac", "-b:a", "128k",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,zoompan=z='min(zoom+0.0015,1.25)':d=125:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=25", str(out_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {res.stderr[-400:]}")
    return out_mp4

def render(item_id, exports=EXPORTS, send=submit):
    # only exported (therefore approved) items can be rendered
    bundle_path = exports / item_id / "bundle.json"
    bundle = store.read_json(bundle_path)
    try:
        return send(build_request(bundle))
    except NotImplementedError:
        mp4 = _render_local_mp4(item_id, bundle, Path(exports))
        return {"status": "rendered_local", "mp4": str(mp4)}


if __name__ == "__main__":
    from core.voice_status import status
    with status("animator", " ".join(sys.argv[1:3])):
        if len(sys.argv) != 2:
            raise SystemExit("Usage: python -m agents.animator_agent ID")
        try:
            render(sys.argv[1])
        except (FileNotFoundError, NotImplementedError) as e:
            raise SystemExit(str(e))
