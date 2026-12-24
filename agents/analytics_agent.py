"""Rank your own Reels from data you enter. No network, no scraping."""
from core import store

WEIGHTS = {"likes": 1, "comments": 2, "saves": 3, "shares": 4}


def score(reel):
    """Weighted engagement per account reached (falls back to views)."""
    base = reel.get("reach") or reel.get("views") or 0
    if base <= 0:
        return 0.0
    return sum(w * (reel.get(k) or 0) for k, w in WEIGHTS.items()) / base


def rank(reels, top=3):
    ranked = sorted(reels, key=score, reverse=True)[:top]
    return [{**r, "score": round(score(r), 4)} for r in ranked]


def run(state_path=store.STATE, reels_path=store.REELS):
    state = store.read_json(state_path)
    reels = store.read_json(reels_path) if reels_path.exists() else state.get("reels", [])
    if not reels:
        raise SystemExit("No reels found. Add them to data/reels.json.")
    best = rank(reels)
    state["winner_reel"] = best[0]
    store.write_json(state_path, state)
    return best


if __name__ == "__main__":
    from core.voice_status import status
    with status("analytics"):
        for i, r in enumerate(run(), 1):
            print(f"{i}. {r.get('id')}  score={r['score']}")
