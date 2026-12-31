"""Status messages per stage: logged to data/voice_log.txt, optionally spoken.

VOICE_LANG = hinglish (default) | hi | en
VOICE_TTS  = off (default) | termux | api
  api also needs VOICE_TTS_URL (and VOICE_TTS_KEY if your service uses one).
No local voice models. A voice or log problem never stops the pipeline.
"""
import json
import os
import shutil
import subprocess
import urllib.request
from contextlib import contextmanager
from datetime import datetime, timezone

from core import store

LOG = store.ROOT / "data" / "voice_log.txt"
AUDIO = store.ROOT / "data" / "voice_last.audio"

STAGES = {
    "analytics": ("Analytics", "एनालिटिक्स"),
    "planner": ("Planner", "प्लानर"),
    "review_cli": ("Review", "रिव्यू"),
    "animator": ("Animator", "एनिमेटर"),
    "publisher": ("Export", "एक्सपोर्ट"),
    "instagram_publisher": ("Instagram publisher", "इंस्टाग्राम पब्लिशर"),
}
MESSAGES = {
    "en": {"start": "{} started.", "done": "{} finished.", "failed": "{} did not finish."},
    "hinglish": {"start": "{} shuru ho gaya.", "done": "{} poora ho gaya.",
                 "failed": "{} poora nahi hua."},
    "hi": {"start": "{} शुरू हो गया।", "done": "{} पूरा हो गया।",
           "failed": "{} पूरा नहीं हुआ।"},
}


def message(stage, event, lang="hinglish"):
    lang = lang if lang in MESSAGES else "hinglish"
    name = STAGES[stage][1 if lang == "hi" else 0]
    return MESSAGES[lang][event].format(name)


def redact(text, env):
    for key, value in env.items():
        if value and len(value) > 3 and key.endswith(("KEY", "TOKEN", "SECRET")):
            text = text.replace(value, "***")
    return " ".join(text.split())[:200]


def speak(text, lang, env):
    mode = env.get("VOICE_TTS", "off")
    if mode == "termux" and shutil.which("termux-tts-speak"):
        code = "en" if lang == "en" else "hi"
        subprocess.run(["termux-tts-speak", "-l", code, text], timeout=20, check=False)
    elif mode == "api" and env.get("VOICE_TTS_URL"):
        # Generic shape: JSON in, audio bytes out. Adapt to your provider.
        headers = {"Content-Type": "application/json"}
        if env.get("VOICE_TTS_KEY"):
            headers["Authorization"] = f"Bearer {env['VOICE_TTS_KEY']}"
        req = urllib.request.Request(
            env["VOICE_TTS_URL"], headers=headers,
            data=json.dumps({"text": text, "lang": lang}).encode())
        with urllib.request.urlopen(req, timeout=20) as res:
            AUDIO.write_bytes(res.read())
        if shutil.which("termux-media-player"):
            subprocess.run(["termux-media-player", "play", str(AUDIO)], timeout=20, check=False)


def notify(stage, event, detail="", env=os.environ):
    try:
        lang = env.get("VOICE_LANG", "hinglish")
        text = message(stage, event, lang)
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        extra = f" ({redact(detail, env)})" if detail else ""
        LOG.parent.mkdir(exist_ok=True)
        with LOG.open("a", encoding="utf-8") as f:
            f.write(f"{stamp} [{stage}] {text}{extra}\n")
        speak(text, lang, env)  # details are logged, never spoken
    except Exception as e:
        print(f"voice status skipped: {type(e).__name__}")


@contextmanager
def status(stage, detail=""):
    notify(stage, "start", detail)
    try:
        yield
    except SystemExit as e:
        if e.code not in (None, 0):
            notify(stage, "failed", str(e))
        raise
    except BaseException as e:
        notify(stage, "failed", f"{type(e).__name__}: {e}")
        raise
    else:
        notify(stage, "done", detail)
