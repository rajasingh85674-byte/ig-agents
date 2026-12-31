import json, urllib.request
from pathlib import Path
from key_pool import load_keys

def generate_metadata(topic: str, style: str = "comedy reel"):
    keys = load_keys()
    fallback = {
        "title": f"{topic[:80]} #shorts",
        "description": f"{topic}\n\n#comedy #reels #shorts",
        "reply_template": "Thanks for watching! 😄",
    }
    if not keys:
        return fallback
    prompt = (
        f"Create YouTube {style} metadata for: {topic}. "
        "Return strict JSON with keys: title, description, reply_template."
    )
    payload = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    for k in keys:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={k}"
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                data = json.loads(r.read().decode("utf-8"))
            txt = data["candidates"][0]["content"]["parts"][0]["text"].strip()
            txt = txt.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            parsed = json.loads(txt)
            if isinstance(parsed, dict) and parsed.get("title"):
                return parsed
        except Exception:
            continue
    return fallback
