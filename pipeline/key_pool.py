import json, os, time
from pathlib import Path

POOL_FILE = Path(".secrets/gemini_keys.json")

def load_keys():
    if POOL_FILE.exists():
        data = json.loads(POOL_FILE.read_text(encoding="utf-8"))
        keys = [k.strip() for k in data.get("keys", []) if k.strip()]
        if keys:
            return keys
    env_keys = os.getenv("GEMINI_API_KEYS", "")
    return [k.strip() for k in env_keys.split(",") if k.strip()]

class KeyRotator:
    def __init__(self):
        self.keys = load_keys()
        self.idx = 0
        self.cooldowns = {}

    def next_key(self):
        if not self.keys:
            raise RuntimeError("No Gemini API keys found in .secrets/gemini_keys.json or GEMINI_API_KEYS")
        now = time.time()
        for _ in range(len(self.keys)):
            key = self.keys[self.idx]
            self.idx = (self.idx + 1) % len(self.keys)
            if self.cooldowns.get(key, 0) <= now:
                return key
        return self.keys[0]

    def mark_limited(self, key, seconds=60):
        self.cooldowns[key] = time.time() + seconds

if __name__ == "__main__":
    keys = load_keys()
    print("Loaded keys count:", len(keys))
