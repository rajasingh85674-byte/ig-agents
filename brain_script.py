import json
import os
import random
import urllib.error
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

def offline_script(topic: str, bank: list, reason: str = "") -> dict:
    picks = bank[:5] if len(bank) >= 5 else bank
    lines = [
        "बॉस, प्लान A फेल हो गया — अब क्या करें?",
        "रील्स में व्यूज़ चाहिए तो पहले 3 सेकंड में झूठ बोलो!",
        "मैंने कहा था स्क्रिप्ट लिख लो, अब खुद देखो क्या बना है।",
        "ट्विस्ट यह है कि क्लाइंट को यही पसंद आ गया।",
        "कल कोटा खुलेगा, तब तक बस वॉइस से मज़े लो।"
    ]
    scenes = []
    for i, c in enumerate(picks, start=1):
        name = c.get("name", f"c{i:02d}") if isinstance(c, dict) else str(c)
        scenes.append({
            "shot": i,
            "duration_sec": 9,
            "character": name,
            "dialogue": f"{name}: {lines[(i - 1) % len(lines)]}"
        })
    out = {
        "source": "offline_fallback",
        "topic": topic,
        "hook": random.choice([
            "3 सेकंड में प्लॉट ट्विस्ट!",
            "ऑफिस/घर का सबसे बड़ा झूठ!",
            "जब कॉमेडी सीन अचानक पलट जाए।"
        ]),
        "scenes": scenes
    }
    if reason:
        out["fallback_reason"] = reason
    return out

def gemini_script(topic: str, api_key: str, bank: list) -> dict:
    cast = [(c.get("name") if isinstance(c, dict) else str(c)) for c in bank[:6]]
    prompt = (
        f"Write a 45s Hinglish comedy reel script for topic '{topic}' using characters {cast}. "
        "Return ONLY valid JSON: {\"title\":\"...\",\"hook\":\"...\",\"scenes\":[{\"shot\":1,\"duration_sec\":9,\"character\":\"...\",\"dialogue\":\"...\"}]}"
    )
    models = ["gemini-2.5-flash", "gemini-2.0-flash"]
    last_err = ""
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
            if text.startswith("```"):
                text = text.strip("`").replace("json", "", 1).strip()
            parsed = json.loads(text)
            parsed["source"] = model
            parsed["topic"] = topic
            return parsed
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="ignore")[:300]
            last_err = f"HTTP {e.code} ({model}): {body}"
        except Exception as e:
            last_err = f"{model}: {e}"
    raise RuntimeError(last_err)

def main():
    import sys
    topic = " ".join(sys.argv[1:]).strip() or "desi office comedy twist"
    bank = load_bank()
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key:
        try:
            script = gemini_script(topic, api_key, bank)
        except Exception as e:
            script = offline_script(topic, bank, str(e))
    else:
        script = offline_script(topic, bank, "GEMINI_API_KEY not set")

    OUT_SCRIPT.write_text(json.dumps(script, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"SCRIPT_SAVED: {OUT_SCRIPT} | source={script.get('source')}")
    if "fallback_reason" in script:
        print("REASON:", script["fallback_reason"])

if __name__ == "__main__":
    main()
