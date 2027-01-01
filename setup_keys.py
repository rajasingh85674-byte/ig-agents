import getpass
import key_hub

STEPS = [
    ("GEMINI_API_KEY", "Google AI Studio API key", "https://aistudio.google.com/app/apikey", True),
    ("GEMINI_MODEL", "Model name e.g. gemini-2.5-flash (optional)", "https://aistudio.google.com/", False),
    ("YT_CLIENT_ID", "YouTube OAuth Client ID", "https://console.cloud.google.com/", False),
    ("YT_CLIENT_SECRET", "YouTube OAuth Client Secret", "https://console.cloud.google.com/", False),
    ("YT_ACCESS_TOKEN", "YouTube Access Token (auto-refreshes)", "https://console.cloud.google.com/", False),
    ("YT_REFRESH_TOKEN", "YouTube Refresh Token", "https://console.cloud.google.com/", False),
    ("PEXELS_API_KEY", "Pexels stock video API key (optional)", "https://www.pexels.com/api/", False),
    ("PIXABAY_API_KEY", "Pixabay media API key (optional)", "https://pixabay.com/api/docs/", False),
    ("ELEVENLABS_API_KEY", "ElevenLabs voice API key (optional)", "https://elevenlabs.io/", False),
    ("IG_USER_ID", "Instagram User ID (later)", "https://developers.facebook.com/", False),
    ("IG_ACCESS_TOKEN", "Instagram Access Token (later)", "https://developers.facebook.com/", False),
    ("IG_APP_ID", "Instagram App ID (later)", "https://developers.facebook.com/", False),
    ("IG_APP_SECRET", "Instagram App Secret (later)", "https://developers.facebook.com/", False),
    ("DEFAULT_VIDEO_URL", "Fallback video URL for IG (later)", "https://developers.facebook.com/", False),
]

env = key_hub.load_env()
with open("/dev/tty", "r", encoding="utf-8") as tty_in, open("/dev/tty", "w", encoding="utf-8") as tty_out:
    for i, (k, desc, url, secret) in enumerate(STEPS, 1):
        cur = "SET" if env.get(k) else "EMPTY"
        tty_out.write(f"\n[{i}/{len(STEPS)}] {k} ({cur}) — {desc}\nLink: {url}\nPaste value or Enter to skip: ")
        tty_out.flush()
        if secret:
            val = getpass.getpass("", stream=tty_out).strip()
        else:
            line = tty_in.readline()
            if line == "":
                break
            val = line.strip()
        if val:
            key_hub.save_env_key(k, val)
            tty_out.write(f"SAVED: {k}\n")
        else:
            tty_out.write(f"SKIPPED: {k}\n")
        tty_out.flush()

print("\n--- CURRENT STATUS ---")
key_hub.cmd_status()
