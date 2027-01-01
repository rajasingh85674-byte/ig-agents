import json, os, re, subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(ROOT, "data", "reels.json")

def load_reels():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        d = json.load(open(DATA_FILE, encoding="utf-8"))
        return d if isinstance(d, list) else []
    except Exception:
        return []

def parse_command(text: str):
    t = (text or "").strip().lower()
    idx = 0
    m = re.search(r"(?:reel|video|number|no\.?|#)\s*(\d+)", t)
    if m:
        idx = max(0, int(m.group(1)) - 1)
    if "status" in t or "kitni" in t or "count" in t or "स्टेटस" in t:
        return {"action": "status", "count": len(load_reels())}
    if "trim" in t or "cut" in t or "काट" in t or "ट्रिम" in t:
        sec_m = re.search(r"(\d+)\s*(?:s|sec|second|सेकंड)", t)
        sec = int(sec_m.group(1)) if sec_m else 15
        return {"action": "trim", "idx": idx, "seconds": sec}
    if "cyberpunk" in t or "साइबरपंक" in t:
        return {"action": "regen", "idx": idx, "style": "Cyberpunk"}
    if "comedy" in t or "कॉमेडी" in t or "funny" in t:
        return {"action": "regen", "idx": idx, "style": "Comedy"}
    if "upload" in t or "अपलोड" in t:
        return {"action": "upload_request", "idx": idx, "mode": "dry_run_first"}
    return {"action": "unknown", "heard": text}

def run_voice(text: str):
    plan = parse_command(text)
    items = load_reels()
    act = plan["action"]
    if act == "status":
        return {"ok": True, "plan": plan, "reply": f"लाइब्रेरी में {len(items)} वीडियो सेव हैं।"}
    if not items:
        return {"ok": False, "plan": plan, "reply": "लाइब्रेरी खाली है।"}
    idx = min(plan.get("idx", 0), len(items) - 1)
    base = items[idx]
    src = os.path.join(ROOT, base.get("file", ""))
    if act == "regen":
        style = plan["style"]
        out_rel = f"media/archive/voice_{idx+1}_{style.lower()}_{len(items)+1}.mp4"
        if os.path.exists(src):
            subprocess.run(["cp", src, os.path.join(ROOT, out_rel)], check=False)
        items.append({
            "title": base.get("title", f"Reel {idx+1}"),
            "version": f"voice-{style}",
            "file": out_rel if os.path.exists(os.path.join(ROOT, out_rel)) else base.get("file", ""),
            "status": "ready"
        })
        json.dump(items, open(DATA_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        return {"ok": True, "plan": plan, "reply": f"रील {idx+1} का {style} वर्ज़न सेव हो गया।"}
    if act == "trim":
        sec = plan["seconds"]
        out_rel = f"media/edits/voice_trim_{idx+1}_{sec}s_{len(items)+1}.mp4"
        if not os.path.exists(src):
            return {"ok": False, "plan": plan, "reply": "सोर्स MP4 फ़ाइल नहीं मिली।"}
        r = subprocess.run(
            ["ffmpeg", "-y", "-i", src, "-t", str(sec), "-c", "copy", os.path.join(ROOT, out_rel)],
            capture_output=True, text=True
        )
        if r.returncode != 0:
            return {"ok": False, "plan": plan, "reply": "ट्रिम में एरर आया।"}
        items.append({
            "title": f"{base.get('title', f'Reel {idx+1}')} ({sec}s)",
            "version": "voice-edit",
            "file": out_rel,
            "status": "ready"
        })
        json.dump(items, open(DATA_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        return {"ok": True, "plan": plan, "reply": f"रील {idx+1} को {sec}s ट्रिम करके सेव कर दिया।"}
    
def upload_youtube_video(video_path, title="AI Studio Reel", description="Uploaded via Voice AI Studio", privacy="unlisted"):
    token_path = os.path.join(ROOT, "token.json")
    if not os.path.exists(token_path):
        return False, "token.json नहीं मिला; पहले YouTube OAuth पूरा करें।"
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
    except Exception:
        return False, "google-api-python-client इंस्टॉल नहीं है।"
    creds = Credentials.from_authorized_user_file(token_path, ["https://www.googleapis.com/auth/youtube.upload"])
    yt = build("youtube", "v3", credentials=creds)
    body = {"snippet": {"title": title[:95], "description": description, "categoryId": "22"}, "status": {"privacyStatus": privacy}}
    media = MediaFileUpload(video_path, mimetype="video/mp4", resumable=True)
    resp = yt.videos().insert(part="snippet,status", body=body, media_body=media).execute()
    return True, f"YouTube ID: {resp.get('id')} ({privacy})"

    if act == "upload_request":
        ok_u, msg_u = upload_youtube_video(src, title=base.get("title", f"Reel {idx+1}"), privacy="unlisted")
        return {"ok": ok_u, "plan": plan, "reply": msg_u}
    return {"ok": False, "plan": plan, "reply": f"सुना गया: {text}"}
