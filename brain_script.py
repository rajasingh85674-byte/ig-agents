import json
import os
import random
import urllib.request
from pathlib import Path

BASE = Path.home() / "ankit-studio-apk"
BANK_PATH = BASE / "characters_bank.json"
OUT_SCRIPT = BASE / "build_work" / "latest_script.json"
OUT_SCRIPT.parent.mkdir(parents=True, exist_ok=True)

def load_bank():
    if not BANK_PATH.exists():
        return []
    raw = json.loads(BANK_PATH.read_text(encoding="utf-8"))
    return raw.get("characters", raw) if isinstance(raw, dict) else raw

def offline_script(topic: str, bank: list) -> dict:
    picks = bank[:5] if len(bank) >= 5 else bank
    scenes = []
    hooks = [
        "3 सेकंड में प्लॉट ट्विस्ट: किसी ने भी यह उम्मीद नहीं की थी!",
        "ऑफिस/घर का सबसे बड़ा झूठ जो सब पकड़ लेते हैं।",
        "जब कॉमेडी सीन अचानक सीरियस हो जाए।"
    ]
    for i, c in enumerate(picks, start=1):
        cid = c.get("id", f"c{i:02d}") if isinstance(c, dict) else f"c{i:02d}"
        name = c.get("name", cid) if isinstance(c, dict) else str(c)
        scenes.append({
            "shot": i,
            "duration_sec": 9,
            "character": name,
            "dialogue": f"{name}: '{topic}' पर मेरा पंचलाइन यह है — प्लान A फेल, प्लान B वायरल!"
        })
    return {
        "source": "offline_fallback",
        "topic": topic,
        "hook": random.choice(hooks),
        "scenes": scenes
    }

def gemini_script(topic: str, api_key: str, bank: list) -> dict:
    prompt = (
        "Return strict JSON with keys hook, title, scenes (list of 5 items: shot, duration_sec, character, dialogue). "
        f"Topic: {topic}. Language: Hinglish comedy for 45s vertical reel. "
        f"Cast sample: {[ (c.get('name') if isinstance(c, dict) else str(c)) for c in bank[:6] ]}"
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    parsed = json.loads(text)
    parsed["source"] = "gemini_api"
    parsed["topic"] = topic
    return parsed

def main():
    import sys
    topic = " ".join(sys.argv[1:]).strip() or "desi office comedy twist"
    bank = load_bank()
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key:
        try:
            script = gemini_script(topic, api_key, bank)
        except Exception as e:
            script = offline_script(topic, bank)
            script["fallback_reason"] = str(e)
    else:
        script = offline_script(topic, bank)

    OUT_SCRIPT.write_text(json.dumps(script, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"SCRIPT_SAVED: {OUT_SCRIPT} | source={script.get('source')}")

if __name__ == "__main__":
    main()
