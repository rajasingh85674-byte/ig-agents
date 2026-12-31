"""Approval gate over state.json review_queue. Dry run is the default."""
import uuid

from core import review_cli, store

DRY_RUN = True


def add(brief, path=store.STATE, source_id=None):
    state = store.read_json(path)
    item = {"id": uuid.uuid4().hex[:8], "status": "pending", "source_id": source_id,
            "created_at": review_cli.now(), "brief": brief}
    state.setdefault("review_queue", []).append(item)
    store.write_json(path, state)
    return item["id"]


def approve(item_id, path=store.STATE):
    review_cli.decide(path, item_id, "approved")


def require_approved(item_id, path=store.STATE):
    item = review_cli.find(store.read_json(path), item_id)
    if item.get("status") != "approved":
        raise SystemExit(f"{item_id} is not approved")
    return item

def approve_and_queue_reply(path, item_id, dry_run=True, token_path=None):
    from core import review_cli, store, youtube_reply_agent

    review_cli.decide(path, item_id, "approved")
    item = review_cli.find(store.read_json(path), item_id) or {"id": item_id}
    kwargs = {"dry_run": dry_run}
    if token_path is not None:
        kwargs["token_path"] = token_path
    return youtube_reply_agent.run_for_item(item, **kwargs)
