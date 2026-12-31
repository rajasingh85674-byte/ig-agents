import json, os, subprocess, urllib.parse, urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
KEYS_FILE = BASE / "keys_config.json"
LOG_FILE = BASE / "upload_history.log"
MEM_FILE = BASE / "viral_memory.json"

def load_keys():
    if KEYS_FILE.exists():
        return json.loads(KEYS_FILE.read_text()).get("gemini_keys", [])
    k = os.environ.get("GEMINI_API_KEY", "").strip()
    return [k] if k else []

def read_uploaded_ids():
    ids = []
    if LOG_FILE.exists():
        for line in LOG_FILE.read_text().splitlines():
            parts = line.split("|")
            if len(parts) >= 2 and parts[1].strip():
                ids.append(parts[1].strip())
    return ids

def fetch_video_stats(video_ids, api_key):
    if not video_ids or not api_key:
        return []
    clean_ids = [v.strip() for v in video_ids[-20:] if v and v.strip()]
    if not clean_ids:
        return []
    q = urllib.parse.urlencode({
        "part": "snippet,statistics",
        "id": ",".join(clean_ids),
        "key": api_key,
    })
    url = f"https://www.googleapis.com/youtube/v3/videos?{q}"
    with urllib.request.urlopen(url, timeout=20) as r:
        data = json.loads(r.read().decode())
    rows = []
    for item in data.get("items", []):
        st = item.get("statistics", {})
        rows.append({
            "id": item["id"],
            "title": item.get("snippet", {}).get("title", ""),
            "views": int(st.get("viewCount", 0)),
            "likes": int(st.get("likeCount", 0)),
            "comments": int(st.get("commentCount", 0)),
        })
    return sorted(rows, key=lambda x: x["views"], reverse=True)

def ask_gemini_next_brief(stats, keys):
    prompt = (
        "You are a YouTube Shorts comedy growth analyst. "
        "Look at these video stats and tell which hook/topic pattern is winning and give 1 new topic + hook. "
        "Return ONLY JSON: {\"winner_reason\":\"...\",\"next_topic\":\"...\",\"next_hook\":\"...\"}\n"
        + json.dumps(stats, ensure_ascii=False)
    )
    for k in keys:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={k}"
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"}, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                txt = json.loads(r.read().decode())["candidates"][0]["content"]["parts"][0]["text"].strip()
            txt = txt.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            return json.loads(txt)
        except Exception as e:
            print(f"[ANALYST] key {k[:8]}... failed: {e}")
    return {
        "winner_reason": "Relatable desi situations + short punchy hook",
        "next_topic": "Sharma ji ka naya jugad",
        "next_hook": "Ruko! Ye sun ke hansi nahi rukegi"
    }

def main():
    keys = load_keys()
    ids = read_uploaded_ids()
    try:
        stats = fetch_video_stats(ids, keys[0] if keys else "")
    except Exception as e:
        print(f"[STATS] skipped due to API error: {e}")
        stats = []
    brief = ask_gemini_next_brief(stats, keys)
    MEM_FILE.write_text(json.dumps({"stats": stats, "latest_brief": brief}, indent=2, ensure_ascii=False))
    print("[VIRAL_LOOP] Saved:", MEM_FILE)
    print(json.dumps(brief, indent=2, ensure_ascii=False))

    # Build next preview WITHOUT uploading (saves YouTube API quota)
    next_topic = brief.get("next_topic", "Desi comedy reel")
    if Path("multi_agent_pipeline.py").exists():
        subprocess.run(["python3", "-u", "multi_agent_pipeline.py", next_topic], check=False)

if __name__ == "__main__":
    main()
