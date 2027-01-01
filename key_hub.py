import getpass, json, os, sys, urllib.parse, urllib.request
from pathlib import Path

ENV_PATH = Path(".ig_env")

KEY_SPECS = [
    ("GEMINI_API_KEY", "required_ai", "https://aistudio.google.com/"),
    ("YT_CLIENT_ID", "required_yt", "https://console.cloud.google.com/"),
    ("YT_CLIENT_SECRET", "required_yt", "https://console.cloud.google.com/"),
    ("YT_ACCESS_TOKEN", "required_yt", "https://console.cloud.google.com/"),
    ("YT_REFRESH_TOKEN", "required_yt", "https://console.cloud.google.com/"),
    ("ELEVENLABS_API_KEY", "optional_voice", "https://elevenlabs.io/"),
    ("PEXELS_API_KEY", "optional_media", "https://www.pexels.com/api/"),
    ("PIXABAY_API_KEY", "optional_media", "https://pixabay.com/api/docs/"),
    ("IG_USER_ID", "later_ig", "https://developers.facebook.com/"),
    ("IG_ACCESS_TOKEN", "later_ig", "https://developers.facebook.com/"),
    ("IG_APP_ID", "later_ig", "https://developers.facebook.com/"),
    ("IG_APP_SECRET", "later_ig", "https://developers.facebook.com/"),
    ("DEFAULT_VIDEO_URL", "later_ig", "https://developers.facebook.com/"),
]

def load_env() -> dict[str, str]:
    env = {}
    if not ENV_PATH.exists():
        return env
    for line in ENV_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        k = k.replace("export ", "", 1).strip()
        env[k] = v.strip().strip('"').strip("'")
    return env

def save_env_key(key: str, value: str) -> None:
    lines = ENV_PATH.read_text(encoding="utf-8", errors="ignore").splitlines() if ENV_PATH.exists() else []
    out, replaced = [], False
    for line in lines:
        raw = line.strip()
        k = raw.split("=", 1)[0].replace("export ", "", 1).strip() if "=" in raw else ""
        if k == key:
            out.append(f"{key}={value}")
            replaced = True
        else:
            out.append(line)
    if not replaced:
        out.append(f"{key}={value}")
    ENV_PATH.write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
    os.chmod(ENV_PATH, 0o600)

def cmd_status() -> None:
    env = load_env()
    for k, group, url in KEY_SPECS:
        val = env.get(k, "")
        flag = "SET" if val and val != "https://" else "EMPTY"
        print(f"{k:20} | {group:14} | {flag:5} | {url}")

def cmd_set(key: str) -> None:
    valid = {k for k, _, _ in KEY_SPECS}
    if key not in valid:
        raise SystemExit(f"UNKNOWN_KEY: {key}")
    val = getpass.getpass(f"Enter {key} (hidden): ").strip()
    if not val:
        raise SystemExit("EMPTY_VALUE_ABORTED")
    save_env_key(key, val)
    print(f"SAVED_MASKED: {key} (len={len(val)})")

def refresh_yt_token(env: dict[str, str]) -> str:
    data = urllib.parse.urlencode({
        "client_id": env["YT_CLIENT_ID"],
        "client_secret": env["YT_CLIENT_SECRET"],
        "refresh_token": env["YT_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data, method="POST")
    with urllib.request.urlopen(req, timeout=15) as resp:
        body = json.loads(resp.read().decode())
    token = body.get("access_token", "")
    if not token:
        raise RuntimeError(f"YT_TOKEN_REFRESH_FAILED: {body}")
    save_env_key("YT_ACCESS_TOKEN", token)
    return token

def cmd_yt_check(video_id: str = "d2CFxIr1mIE") -> None:
    env = load_env()
    token = refresh_yt_token(env)
    q = urllib.parse.urlencode({"part": "snippet,status", "id": video_id})
    req = urllib.request.Request(
        f"https://www.googleapis.com/youtube/v3/videos?{q}",
        headers={"Authorization": f"Bearer {token}"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode())
    items = data.get("items", [])
    if not items:
        print("YT_VIDEO_NOT_FOUND:", video_id)
        return
    it = items[0]
    print("YT_VIDEO_OK:", video_id)
    print("  title:", it.get("snippet", {}).get("title"))
    print("  privacy:", it.get("status", {}).get("privacyStatus"))
    print("  uploadStatus:", it.get("status", {}).get("uploadStatus"))
    print("  shorts_url:", f"https://www.youtube.com/shorts/{video_id}")

def cmd_yt_upload(privacy: str = "unlisted", title: str = "Chai time - YT hub test") -> None:
    import yt_service
    mp4 = Path("media/renders/short_preview_9x16.mp4")
    if not mp4.exists():
        raise SystemExit(f"MISSING_RENDER: {mp4}")
    yt_service.upload_reel(str(mp4), title=title, privacy=privacy)

def cmd_gemini_test() -> None:
    env = load_env()
    key = env.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise SystemExit("GEMINI_API_KEY_EMPTY")
    qkey = urllib.parse.quote(key)
    payload = {
        "contents": [{"parts": [{"text": "Ek short 12-second Hindi comedy reel ke liye 2 short lines likho."}]}]
    }
    models = []
    try:
        with urllib.request.urlopen(f"https://generativelanguage.googleapis.com/v1beta/models?key={qkey}", timeout=15) as resp:
            info = json.loads(resp.read().decode())
        for m in info.get("models", []):
            if "generateContent" in m.get("supportedGenerationMethods", []):
                models.append(("v1beta", m["name"].replace("models/", "")))
    except Exception:
        pass
    for ver, name in models + [("v1beta", "gemini-2.5-flash"), ("v1beta", "gemini-2.0-flash"), ("v1", "gemini-2.5-flash")]:
        url = f"https://generativelanguage.googleapis.com/{ver}/models/{name}:generateContent?key={qkey}"
        req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode())
            cands = data.get("candidates", [])
            txt = cands[0]["content"]["parts"][0]["text"] if cands else ""
            print(f"GEMINI_OK ({ver}/{name}):", txt.strip()[:240])
            return
        except urllib.error.HTTPError as e:
            if e.code == 404:
                continue
            raise RuntimeError(f"GEMINI_ERR_{e.code}: {e.read().decode('utf-8', errors='ignore')[:240]}")
    raise RuntimeError("GEMINI_NO_WORKING_MODEL_404")

def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] == "status":
        cmd_status()
    elif args[0] == "set" and len(args) == 2:
        cmd_set(args[1])
    elif args[0] == "gemini-test":
        cmd_gemini_test()
    elif args[0] == "yt-check":
        cmd_yt_check(args[1] if len(args) > 1 else "d2CFxIr1mIE")
    elif args[0] == "yt-upload":
        privacy = args[1] if len(args) > 1 else "unlisted"
        title = " ".join(args[2:]) if len(args) > 2 else "Chai time - YT hub test"
        cmd_yt_upload(privacy, title)
    else:
        print("Usage: python3 key_hub.py [status | set <KEY> | gemini-test | yt-check [VIDEO_ID] | yt-upload [unlisted|private|public] [TITLE]]")

if __name__ == "__main__":
    main()
