import atexit
import os
import sys
import threading
import traceback
from datetime import datetime, timezone
from pathlib import Path

def crash_log_path() -> Path:
    base = Path(os.environ.get("APP_DATA_DIR") or Path.home() / ".ig_agents_app")
    base.mkdir(parents=True, exist_ok=True)
    return base / "last_crash.txt"

def record_crash(source: str, exc_type, exc_val, exc_tb) -> None:
    tb_text = "".join(traceback.format_exception(exc_type, exc_val, exc_tb))
    payload = (
        f"time={datetime.now(timezone.utc).isoformat()}\n"
        f"source={source}\n"
        f"{tb_text}\n"
    )
    try:
        crash_log_path().write_text(payload, encoding="utf-8")
    except Exception:
        pass

def install_crash_hooks() -> None:
    prev_sys = sys.excepthook
    def _sys_hook(exc_type, exc_val, exc_tb):
        record_crash("sys", exc_type, exc_val, exc_tb)
        if prev_sys:
            prev_sys(exc_type, exc_val, exc_tb)
    sys.excepthook = _sys_hook

    if hasattr(threading, "excepthook"):
        prev_th = threading.excepthook
        def _th_hook(args):
            record_crash(f"thread:{args.thread.name}", args.exc_type, args.exc_value, args.exc_traceback)
            if prev_th:
                prev_th(args)
        threading.excepthook = _th_hook

    def _exit_hook():
        p = crash_log_path()
        if not p.exists():
            try:
                p.write_text(
                    f"time={datetime.now(timezone.utc).isoformat()}\nsource=atexit_clean_or_killed\n",
                    encoding="utf-8",
                )
            except Exception:
                pass
    atexit.register(_exit_hook)

def read_last_crash() -> str:
    p = crash_log_path()
    return p.read_text(encoding="utf-8", errors="ignore").strip() if p.exists() else ""

def clear_last_crash() -> None:
    p = crash_log_path()
    if p.exists():
        p.unlink()
