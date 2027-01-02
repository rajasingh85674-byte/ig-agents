import json
from pathlib import Path

OUTPUT = Path("media/renders/story.json")

STORY = {
    "title": "THE STONE GOLEM",
    "format": "9:16",
    "resolution": "1080x1920",
    "fps": 30,
    "scenes": [
        {"id": 1, "name": "CLASS REVEAL", "duration": 5, "narration": "A forgotten warrior awakens in a dark world.", "visual": "hero awakening in a fantasy dungeon"},
        {"id": 2, "name": "GOLEM BUILD", "duration": 5, "narration": "Ancient stones begin forming a giant golem.", "visual": "stone blocks assembling into a giant golem"},
        {"id": 3, "name": "DUNGEON FIGHT", "duration": 7, "narration": "The warrior faces the guardian of the dungeon.", "visual": "hero fighting a giant stone monster"},
        {"id": 4, "name": "FINAL REVEAL", "duration": 5, "narration": "But the real power was hidden inside the stone.", "visual": "glowing magical stone reveal"},
    ],
}

def generate_script():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(STORY, indent=2), encoding="utf-8")
    print("SCRIPT_GENERATED:", OUTPUT)
    return STORY

if __name__ == "__main__":
    generate_script()
