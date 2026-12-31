"""Live checks with your real credentials. Never posts and never prints keys.

python -m core.live_check                 settings only, no network
python -m core.live_check --models        one short real request per model
python -m core.live_check --tts           speak a test line with Termux
python -m core.live_check --instagram     one read-only account lookup
"""
import argparse
import os
import shutil
import subprocess

from agents import instagram_publisher as ig
from config_loader import ConfigError, load_config, resolve
from core.llm_client import _send
from core.voice_status import redact

LOCAL = ("http://127.0.0.1", "http://localhost")


def report(state, name, detail=""):
    print(f"{state:4} {name} {detail}".rstrip())
    return state != "FAIL"


def check_models(env, live, send=_send):
    cfg, good = load_config(), True
    for role in cfg["models"]:
        try:
            ep = resolve(role, cfg, env)
        except ConfigError as e:
            good &= report("FAIL", "model", str(e))
            continue
        url = ep["base_url"]
        if url.startswith("http://") and not url.startswith(LOCAL):
            report("WARN", role, "plain http sends your key unencrypted")
        if not live:
            report("OK", role, f"configured: {ep['model']} at {url}")
            continue
        try:
            send(ep, 60, [{"role": "user", "content": "Reply with: OK"}])
            report("OK", role, f"replied: {ep['model']}")
        except Exception as e:
            good &= report("FAIL", role, redact(f"{type(e).__name__}: {e}", env))
    return good


def check_tts(env, live):
    if env.get("VOICE_TTS") != "termux":
        return report("FAIL" if live else "SKIP", "tts", "VOICE_TTS is not termux")
    if not shutil.which("termux-tts-speak"):
        return report("FAIL", "tts", "run: pkg install termux-api")
    if not live:
        return report("OK", "tts", "command found")
    try:
        code = subprocess.run(["termux-tts-speak", "-l", "en", "Voice check"],
                              timeout=30).returncode
    except subprocess.TimeoutExpired:
        return report("FAIL", "tts", "timed out; is the Termux:API app installed?")
    return report("OK" if code == 0 else "FAIL", "tts",
                  "command ran; confirm you heard it" if code == 0 else f"exit {code}")


def check_instagram(env, live, call=ig.api):
    host = env.get("IG_API_HOST") or "graph.instagram.com"
    if host not in ig.HOSTS:
        return report("FAIL", "instagram", "IG_API_HOST must be " + " or ".join(ig.HOSTS))
    missing = [n for n in ("IG_ACCESS_TOKEN", "IG_USER_ID") if not env.get(n)]
    if missing:
        return report("FAIL" if live else "SKIP", "instagram", "set " + ", ".join(missing))
    if not live:
        return report("OK", "instagram", f"variables set, host {host}")
    try:
        me = call("GET", env["IG_USER_ID"], {"fields": "id,username"}, env)
    except (Exception, SystemExit) as e:
        return report("FAIL", "instagram", redact(str(e), env))
    return report("OK", "instagram",
                  f"read @{me.get('username')} (publish permission NOT tested)")


def main(argv=None, env=os.environ):
    ap = argparse.ArgumentParser(prog="python -m core.live_check")
    for flag in ("--models", "--tts", "--instagram"):
        ap.add_argument(flag, action="store_true")
    a = ap.parse_args(argv)
    if not (a.models or a.tts or a.instagram):
        results = [check_models(env, False), check_tts(env, False),
                   check_instagram(env, False)]
    else:
        results = []
        if a.models:
            results.append(check_models(env, True))
        if a.tts:
            results.append(check_tts(env, True))
        if a.instagram:
            results.append(check_instagram(env, True))
    raise SystemExit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
