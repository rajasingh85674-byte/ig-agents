import json, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path
import key_hub

BASE = Path.home() / "ig-agents"
SERIES_DIR = BASE / "media/series"
STATE_FILE = SERIES_DIR / "series_state.json"
SERIES_DIR.mkdir(parents=True, exist_ok=True)

MAX_PARTS = 10

def load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "series_no": 1,
        "title": "WiFi Gaya Toh Duniya Gayi",
        "characters": "Ankit (dramatic dost) & Bunty (practical padosi)",
        "next_part": 1,
        "episodes": [],
        "completed": [],
    }

def save_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")

def call_gemini_json(api_key: str, prompt: str) -> dict | None:
    if not api_key:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={urllib.parse.quote(api_key)}"
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            txt = json.loads(r.read().decode("utf-8"))["candidates"][0]["content"]["parts"][0]["text"].strip()
        txt = txt.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        return json.loads(txt)
    except Exception:
        return None

def start_new_series(state: dict, api_key: str) -> None:
    if state.get("episodes"):
        state["completed"].append({
            "series_no": state["series_no"],
            "title": state["title"],
            "parts_count": len(state["episodes"]),
        })
    state["series_no"] = int(state.get("series_no", 1)) + 1
    used = [c.get("title", "") for c in state["completed"]]
    idea = call_gemini_json(
        api_key,
        "Ek naya Hindi comedy YouTube Shorts series concept do jo 10 parts tak chale. "
        f"In purane titles se alag ho: {used}. "
        'Sirf JSON do: {"title":"series title","characters":"2 funny characters","premise":"1 line story"}'
    )
    if idea and idea.get("title"):
        state["title"] = str(idea["title"])[:70]
        state["characters"] = str(idea.get("characters") or "Ankit & Bunty")[:90]
    else:
        fallbacks = [
            ("Padosi Ki Chai Mission", "Ankit & Chacha"),
            ("Shaadi Ka Baraat Jugaad", "Ankit & Mama"),
            ("Hostel Roommate Comedy", "Ankit & Tinku"),
        ]
        t, c = fallbacks[(state["series_no"] - 1) % len(fallbacks)]
        state["title"] = t
        state["characters"] = c
    state["next_part"] = 1
    state["episodes"] = []

def generate_episode_script(state: dict, api_key: str) -> dict:
    part = int(state["next_part"])
    prev_summary = " | ".join(
        f"P{e.get('part', '?')}: {e.get('punchline') or e.get('line2') or e.get('hook') or ''}" for e in state.get("episodes", [])[-4:]
    )
    prompt = (
        f"Tum Ankit Panika channel ke comedy writer ho. Series: '{state['title']}', "
        f"Characters: {state['characters']}. Yeh Part {part} of {MAX_PARTS} hai. "
        f"Pichle parts: {prev_summary or 'Koi nahi (shuruat)'}. "
        "Ek tight, relatable, funny Hindi/Hinglish Short script likho jisme setup, punchline aur agle part ka hook ho "
        "(agar Part 10 hai toh satisfying finale). "
        'Sirf JSON do: {"hook":"short hook","line1":"setup line","line2":"punchline","next_hook":"cliffhanger"}'
    )
    data = call_gemini_json(api_key, prompt)
    if not data:
        data = {
            "hook": f"Part {part} Twist",
            "line1": f"{state['title']} mein aaj naya kand ho gaya!",
            "line2": "Agla scene dekh kar hasi nahi rukegi.",
            "next_hook": f"Part {part + 1} mein asli pol khulegi!" if part < MAX_PARTS else "Series khatam, naya kaand shuru!",
        }
    return {
        "part": part,
        "title": f"Ankit Panika - {state['title']} (Part {part}/{MAX_PARTS})",
        "hook": str(data.get("hook") or "")[:70],
        "line1": str(data.get("line1") or "")[:95],
        "line2": str(data.get("line2") or "")[:95],
        "next_hook": str(data.get("next_hook") or "")[:80],
    }

def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "next"
    env = key_hub.load_env()
    api_key = env.get("GEMINI_API_KEY", "").strip()
    state = load_state()

    if mode == "new-series" or state["next_part"] > MAX_PARTS:
        start_new_series(state, api_key)

    ep = generate_episode_script(state, api_key)
    state["episodes"].append(ep)
    state["next_part"] = ep["part"] + 1
    save_state(state)

    # Active script ko renders folder mein save karein taaki cartoon_short.py / studio_app ise use kare
    active_script = BASE / "media/renders/active_script.json"
    active_script.write_text(json.dumps(ep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(ep, ensure_ascii=False, indent=2))

    if (BASE / "cartoon_short.py").exists():
        subprocess.run(["python3", str(BASE / "cartoon_short.py"), "skip_upload"], check=False)

if __name__ == "__main__":
    main()
