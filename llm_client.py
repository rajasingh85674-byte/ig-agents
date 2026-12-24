"""Minimal OpenAI-compatible chat client (stdlib only)."""
import http.client
import json
import os
import urllib.request

from config_loader import call_with_fallback


def _send(endpoint, timeout, messages):
    req = urllib.request.Request(
        endpoint["base_url"].rstrip("/") + "/chat/completions",
        data=json.dumps({"model": endpoint["model"], "messages": messages,
                         "stream": False}).encode(),
        headers={"Content-Type": "application/json",
                 "User-Agent": "ig-agents/1.0",  # some providers block urllib's default
                 "Authorization": f"Bearer {endpoint['api_key']}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            text = json.load(res)["choices"][0]["message"]["content"]
    except (http.client.HTTPException, ValueError, KeyError, IndexError, TypeError) as e:
        # A broken reply counts as a connection failure, so fallback applies.
        raise ConnectionError(f"Bad response from {endpoint['role']} model") from e
    if not isinstance(text, str) or not text.strip():
        raise ConnectionError(f"Empty response from {endpoint['role']} model")
    return text


def chat(task, messages, cfg=None, env=os.environ):
    return call_with_fallback(task, lambda ep, t: _send(ep, t, messages), cfg, env)
