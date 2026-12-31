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


def render(item_id, exports=EXPORTS, send=submit):
    # only exported (therefore approved) items can be rendered
    return send(build_request(store.read_json(exports / item_id / "bundle.json")))


if __name__ == "__main__":
    from core.voice_status import status
    with status("animator", " ".join(sys.argv[1:3])):
        if len(sys.argv) != 2:
            raise SystemExit("Usage: python -m agents.animator_agent ID")
        try:
            render(sys.argv[1])
        except (FileNotFoundError, NotImplementedError) as e:
            raise SystemExit(str(e))
