"""Topic -> draft -> pending queue. Never approves or publishes.

python -m agents.auto_pipeline_agent "topic" [--stub]
"""
import sys

from agents import planner_agent
from core import approval_queue, store


def stub_brief(topic):
    """Offline placeholder, no model call."""
    return {"hook": f"Draft: {topic}", "voiceover": "TODO",
            "scenes": [{"visual": "TODO", "on_screen_text": topic, "seconds": 3}],
            "caption": topic, "hashtags": []}


def run(topic, path=store.STATE, stub=False):
    if not topic.strip():
        raise SystemExit("Topic chahiye")
    brief = stub_brief(topic) if stub else planner_agent.plan({"new_topic": topic})
    return approval_queue.add(brief, path)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--stub"]
    print("Pending:", run(" ".join(args), stub="--stub" in sys.argv))
