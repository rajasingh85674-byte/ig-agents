"""Minimal, stdlib-only loader for config/models.json."""
import json
import os
import re
import socket
import urllib.error
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent / "config" / "models.json"
VAR = re.compile(r"\$\{([A-Z0-9_]+)\}")


class ConfigError(Exception):
    pass


def load_config(path=CONFIG_PATH):
    try:
        cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ConfigError(f"Cannot load {path}: {e}") from e
    if not isinstance(cfg, dict) or not all(k in cfg for k in ("providers", "models", "routing")):
        raise ConfigError("models.json needs providers, models and routing")
    return cfg


def _expand(value, env):
    """Return value with ${VAR} filled in, plus the names of unset variables."""
    missing = [n for n in VAR.findall(value) if not env.get(n, "").strip()]
    return VAR.sub(lambda m: env.get(m.group(1), "").strip(), value), missing


def resolve(role, cfg, env=os.environ):
    model = cfg["models"][role]
    provider = dict(cfg["providers"][model["provider"]])
    # OMNIROUTE_BASE_URL reroutes the main provider without editing JSON.
    if model["provider"] == "main" and env.get("OMNIROUTE_BASE_URL", "").strip():
        provider["base_url"] = "${OMNIROUTE_BASE_URL}"
        provider["api_key"] = "${OMNIROUTE_API_KEY}"
    out, missing = {"role": role}, []
    for key, raw in (("base_url", provider["base_url"]),
                     ("api_key", provider["api_key"]),
                     ("model", model["model"])):
        out[key], unset = _expand(raw, env)
        missing += unset
    if missing:
        raise ConfigError(f"{role}: set {', '.join(missing)}")
    return out


def chain_for(task, cfg=None, env=os.environ):
    """Usable endpoints for a task, in the order to try them."""
    cfg = cfg or load_config()
    routing = cfg["routing"]
    first = routing["tasks"].get(task, routing["default"])
    chain, errors = [], []
    for role in [first, *routing["fallback_chain"]]:
        try:
            chain.append(resolve(role, cfg, env))
        except ConfigError as e:
            errors.append(str(e))
    if not chain:
        raise ConfigError("No usable model. " + "; ".join(errors))
    return chain


def _retryable(err):
    if isinstance(err, urllib.error.HTTPError):
        return err.code == 429 or err.code >= 500
    return isinstance(err, (urllib.error.URLError, TimeoutError, socket.timeout, ConnectionError))


def call_with_fallback(task, send, cfg=None, env=os.environ):
    """send(endpoint, timeout) does the HTTP request and returns the result."""
    cfg = cfg or load_config()
    timeout = cfg["routing"].get("timeout_seconds", 60)
    attempts = 1 + cfg["routing"].get("max_retries", 0)
    last = None
    for endpoint in chain_for(task, cfg, env):
        for _ in range(attempts):
            try:
                return send(endpoint, timeout)
            except Exception as e:
                if not _retryable(e):
                    raise
                last = e
    raise last


if __name__ == "__main__":
    # Prints status only, never keys.
    config = load_config()
    for name in config["models"]:
        try:
            resolve(name, config)
            print(f"{name}: ready")
        except ConfigError as e:
            print(e)
