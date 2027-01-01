import os
from urllib.parse import unquote
import json, subprocess, time
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
SECRETS = REPO / ".secrets"
QUEUE_DIR = ROOT / "queue"
COMMUNITY_DIR = ROOT / "community"
BACKOFF = ROOT / "upload_backoff.json"
DRAFTS_FILE = COMMUNITY_DIR / "drafts.json"

COMMUNITY_DIR.mkdir(parents=True, exist_ok=True)

def get_status():
    now = int(time.time())
    rem = 0
    if BACKOFF.exists():
        d = json.loads(BACKOFF.read_text(encoding="utf-8"))
        rem = max(0, int(d.get("blocked_until_epoch", 0)) - now)
    return {
        "client_secret": (SECRETS / "client_secret.json").exists(),
        "token": (SECRETS / "token.json").exists(),
        "gemini_keys": (SECRETS / "gemini_keys.json").exists(),
        "queued_mp4": len(list(QUEUE_DIR.glob("*.mp4"))),
        "backoff_seconds": rem,
    }

# __STUDIO_EXT_ROUTES__
import json as _json
from pathlib import Path as _Path
try:
    from pipeline.youtube_studio_ext import list_recent_comments, reply_to_comment, get_video_stats
except ImportError:
    from .youtube_studio_ext import list_recent_comments, reply_to_comment, get_video_stats

try:
    from pipeline.ai_studio import generate_metadata
except ImportError:
    try:
        from ai_studio import generate_metadata
    except ImportError:
        generate_metadata = None

def _studio_ext_dispatch(path: str, query: dict, body: dict):
    hist = _Path(__file__).resolve().parent / "upload_history.json"
    if path == "/api/history":
        return 200, _json.loads(hist.read_text(encoding="utf-8")) if hist.exists() else []
    if path == "/api/comments":
        vid = (query.get("video_id") or [""])[0]
        return 200, {"items": list_recent_comments(vid)} if vid else (400, {"error": "video_id_required"})
    if path == "/api/reply":
        return 200, reply_to_comment(body.get("parent_id", ""), body.get("text", ""))
    if path == "/api/stats":
        ids = [x.strip() for x in (query.get("ids") or [""])[0].split(",") if x.strip()]
        return 200, {"items": get_video_stats(ids)}
        return 200, generate_metadata(body.get("topic", "comedy reel"), body.get("style", "comedy reel"))
    return None


def _resolve_media_path(raw_path):
    import os
    clean = unquote(raw_path.split("?", 1)[0])
    rel = clean.removeprefix("/media/").removeprefix("media/").lstrip("/")
    root = os.path.realpath(os.path.expanduser("~/ig-agents/media"))
    cand = os.path.realpath(os.path.join(root, rel))
    if cand.startswith(root + os.sep) and os.path.isfile(cand):
        return cand
    return None


def _yt_channel_cfg(root: Path, job_id: str = "COMEDY_0001") -> dict:
    mp4_p = root / "queued_mp4" / f"{job_id}.mp4"
    sec_p = root / "secrets" / "client_secret.json"
    tok_p = root / "secrets" / "token.json"
    missing = []
    if not (sec_p.exists() and sec_p.stat().st_size > 0):
        missing.append("secrets/client_secret.json")
    if not (tok_p.exists() and tok_p.stat().st_size > 0):
        missing.append("secrets/token.json")
    if not (mp4_p.exists() and mp4_p.stat().st_size > 0):
        missing.append(f"queued_mp4/{job_id}.mp4")
    return {
        "job_id": job_id,
        "category_id": "23",
        "default_language": "hi",
        "privacy_status": "private",
        "made_for_kids": False,
        "mp4_size_bytes": mp4_p.stat().st_size if mp4_p.exists() else 0,
        "missing_items": missing,
        "ready_for_private_upload": len(missing) == 0,
    }


def _yt_channel_cfg_safe(root: Path, job_id: str = "COMEDY_0001") -> dict:
    mp4_p = root / "queued_mp4" / f"{job_id}.mp4"
    sec_p = root / "secrets" / "client_secret.json"
    tok_p = root / "secrets" / "token.json"
    missing = []
    if not (sec_p.exists() and sec_p.stat().st_size > 0):
        missing.append("secrets/client_secret.json")
    if not (tok_p.exists() and tok_p.stat().st_size > 0):
        missing.append("secrets/token.json")
    if not (mp4_p.exists() and mp4_p.stat().st_size > 0):
        missing.append(f"queued_mp4/{job_id}.mp4")
    return {
        "job_id": job_id,
        "category_id": "23",
        "default_language": "hi",
        "privacy_status": "private",
        "made_for_kids": False,
        "mp4_size_bytes": mp4_p.stat().st_size if mp4_p.exists() else 0,
        "missing_items": missing,
        "ready_for_private_upload": len(missing) == 0,
    }


def _yt_channel_cfg_live(root: Path, job_id: str = "COMEDY_0001") -> dict:
    mp4_p = root / "queued_mp4" / f"{job_id}.mp4"
    sec_p = root / "secrets" / "client_secret.json"
    tok_p = root / "secrets" / "token.json"
    missing = []
    if not (sec_p.exists() and sec_p.stat().st_size > 0):
        missing.append("secrets/client_secret.json")
    if not (tok_p.exists() and tok_p.stat().st_size > 0):
        missing.append("secrets/token.json")
    if not (mp4_p.exists() and mp4_p.stat().st_size > 0):
        missing.append(f"queued_mp4/{job_id}.mp4")
    return {
        "job_id": job_id,
        "category_id": "23",
        "default_language": "hi",
        "privacy_status": "private",
        "made_for_kids": False,
        "mp4_size_bytes": mp4_p.stat().st_size if mp4_p.exists() else 0,
        "missing_items": missing,
        "ready_for_private_upload": len(missing) == 0,
    }


def _yt_cfg_runtime(job_id: str = "COMEDY_0001") -> dict:
    from pathlib import Path as _P
    root = _P.cwd()
    mp4_p = root / "queued_mp4" / f"{job_id}.mp4"
    sec_p = root / "secrets" / "client_secret.json"
    tok_p = root / "secrets" / "token.json"
    missing = []
    if not (sec_p.exists() and sec_p.stat().st_size > 0):
        missing.append("secrets/client_secret.json")
    if not (tok_p.exists() and tok_p.stat().st_size > 0):
        missing.append("secrets/token.json")
    if not (mp4_p.exists() and mp4_p.stat().st_size > 0):
        missing.append(f"queued_mp4/{job_id}.mp4")
    return {
        "job_id": job_id,
        "category_id": "23",
        "default_language": "hi",
        "privacy_status": "private",
        "made_for_kids": False,
        "mp4_size_bytes": mp4_p.stat().st_size if mp4_p.exists() else 0,
        "missing_items": missing,
        "ready_for_private_upload": len(missing) == 0,
    }

class Handler(BaseHTTPRequestHandler):
    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        try:
            if self.path.startswith("/api/dashboard") and isinstance(body, (bytes, bytearray)):
                try:
                    import json as _j; from pathlib import Path as _P
                    _d = _j.loads(body.decode("utf-8"))
                    if isinstance(_d, dict) and not _d.get("youtube_channel_config"):
                        _jid = _d.get("job_id") or "COMEDY_0001"
                        _r = _P.cwd()
                        _miss = [k for k, fp in [("secrets/client_secret.json", _r/"secrets/client_secret.json"), ("secrets/token.json", _r/"secrets/token.json"), (f"queued_mp4/{_jid}.mp4", _r/"queued_mp4"/f"{_jid}.mp4")] if not (fp.exists() and fp.stat().st_size > 0)]
                        _mp4 = _r/"queued_mp4"/f"{_jid}.mp4"
                        _d["youtube_channel_config"] = {"job_id": _jid, "category_id": "23", "default_language": "hi", "privacy_status": "private", "made_for_kids": False, "mp4_size_bytes": _mp4.stat().st_size if _mp4.exists() else 0, "missing_items": _miss, "ready_for_private_upload": len(_miss) == 0}
                        body = _j.dumps(_d).encode("utf-8")
                except Exception:
                    pass
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            return

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_HEAD(self):
        self._is_head = True
        try:
            self.do_GET()
        finally:
            self._is_head = False

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/api/dashboard":
            from pipeline.app_payload import build_app_dashboard
            payload = build_app_dashboard(Path(__file__).resolve().parents[1])
            if isinstance(payload, dict):
                payload.setdefault("youtube_channel_config", _yt_channel_cfg_safe(Path.cwd(), payload.get("job_id") or "COMEDY_0001"))
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if self.path.startswith("/media/"):
            fp = _resolve_media_path(self.path)
            if not fp:
                self.send_response(404)
                self.end_headers()
                return
            import os
            size = os.path.getsize(fp)
            ctype = "video/mp4" if fp.endswith(".mp4") else "application/octet-stream"
            if getattr(self, "_is_head", False):
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Length", str(size))
                self.end_headers()
                return
            rng = self.headers.get("Range")
            if rng and rng.startswith("bytes="):
                spec = rng.split("=", 1)[1].split(",", 1)[0]
                a, b = (spec.split("-", 1) + [""])[:2]
                start = int(a) if a else 0
                end = min(int(b) if b else size - 1, size - 1)
                length = max(0, end - start + 1)
                self.send_response(206)
                self.send_header("Content-Type", ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
                self.send_header("Content-Length", str(length))
                self.end_headers()
                with open(fp, "rb") as f:
                    f.seek(start)
                    rem = length
                    while rem > 0:
                        chunk = f.read(min(65536, rem))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        rem -= len(chunk)
                return
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(size))
            self.end_headers()
            with open(fp, "rb") as f:
                while True:
                    chunk = f.read(65536)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
            return
        from urllib.parse import urlparse, parse_qs
        _u = urlparse(self.path)
        _ext = _studio_ext_dispatch(_u.path, parse_qs(_u.query), {})
        if _ext is not None:
            _code, _payload = _ext
            _raw = _json.dumps(_payload, ensure_ascii=False).encode('utf-8')
            self.send_response(_code)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(_raw)))
            self.end_headers()
            self.wfile.write(_raw)
            return
        if self.path == "/api/status":
            self._json(200, get_status())
        elif self.path == "/api/queue":
            files = sorted([p.name for p in QUEUE_DIR.glob("*.mp4")])
            self._json(200, {"files": files})
        elif self.path == "/ui":
            html = (ROOT / "apk_controller.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html)
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        from urllib.parse import urlparse, parse_qs
        _u = urlparse(self.path)
        _ln = int(self.headers.get('Content-Length', '0') or '0')
        _body = {}
        if _ln > 0:
            try:
                _body = _json.loads(self.rfile.read(_ln).decode('utf-8'))
            except Exception:
                _body = {}
        _ext = _studio_ext_dispatch(_u.path, parse_qs(_u.query), _body)
        if _ext is not None:
            _code, _payload = _ext
            _raw = _json.dumps(_payload, ensure_ascii=False).encode('utf-8')
            self.send_response(_code)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(_raw)))
            self.end_headers()
            self.wfile.write(_raw)
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        if self.path == "/api/run-upload":
            st = get_status()
            if st["backoff_seconds"] > 0:
                self._json(200, {"ok": False, "reason": "backoff_active", "backoff_seconds": st["backoff_seconds"]})
                return
            p = subprocess.run(["python3", str(ROOT / "yt_upload_queue.py")], capture_output=True, text=True)
            self._json(200, {"ok": p.returncode == 0, "stdout": p.stdout[-500:], "stderr": p.stderr[-500:]})
        elif self.path == "/api/generate":
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception:
                data = {}
            title = str(data.get("title", "APK Clip")).strip() or "APK Clip"
            out_file = QUEUE_DIR / f"apk_gen_{int(time.time())}.mp4"
            cmd = [
                "ffmpeg", "-y",
                "-f", "lavfi", "-i", "color=c=0x111827:s=720x1280:d=5",
                "-f", "lavfi", "-i", "sine=frequency=440:duration=5",
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-shortest",
                str(out_file)
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True)
            self._json(200, {
                "ok": proc.returncode == 0 and out_file.exists(),
                "file": out_file.name,
                "title": title,
                "stderr": proc.stderr[-300:]
            })
        elif self.path == "/api/draft":
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception:
                data = {}
            drafts = []
            if DRAFTS_FILE.exists():
                drafts = json.loads(DRAFTS_FILE.read_text(encoding="utf-8"))
            entry = {
                "ts": int(time.time()),
                "title": str(data.get("title", "")).strip(),
                "text": str(data.get("text", "")).strip(),
            }
            drafts.append(entry)
            DRAFTS_FILE.write_text(json.dumps(drafts, ensure_ascii=False, indent=2), encoding="utf-8")
            self._json(200, {"ok": True, "saved": entry, "total_drafts": len(drafts)})
        else:
            self._json(404, {"error": "not found"})

    def log_message(self, *args): pass

if __name__ == "__main__":
    print("Bridge running at http://127.0.0.1:8766")
    _port = int(os.environ.get("BRIDGE_PORT", "8766"))
    HTTPServer.allow_reuse_address = True
    print(f"Bridge running at http://127.0.0.1:{_port}", flush=True)
    HTTPServer(("127.0.0.1", _port), Handler).serve_forever()

# __STUDIO_EXT_ROUTES__
import json
from pathlib import Path as _Path
try:
    from pipeline.youtube_studio_ext import list_recent_comments, reply_to_comment, get_video_stats
except ImportError:
    from .youtube_studio_ext import list_recent_comments, reply_to_comment, get_video_stats

def _studio_ext_dispatch(path: str, query: dict, body: dict):
    hist = _Path(__file__).resolve().parent / "upload_history.json"
    if path == "/api/history":
        return 200, json.loads(hist.read_text(encoding="utf-8")) if hist.exists() else []
    if path == "/api/comments":
        vid = (query.get("video_id") or [""])[0]
        return 200, {"items": list_recent_comments(vid)} if vid else (400, {"error": "video_id_required"})
    if path == "/api/reply":
        return 200, reply_to_comment(body.get("parent_id", ""), body.get("text", ""))
    if path == "/api/stats":
        ids = [x.strip() for x in (query.get("ids") or [""])[0].split(",") if x.strip()]
        return 200, {"items": get_video_stats(ids)}
    if path == "/api/ai-meta":
        return 200, generate_metadata(body.get("topic", "comedy reel"), body.get("style", "comedy reel"))
    return None


def studio_chat_reply(msg: str) -> str:
    m = (msg or "").strip()
    if not m:
        return "Topic ya command likhiye."
    return f"Hook/Script draft: {m} | 1) 3s hook 2) punchline 3) queue check"

def studio_generate_pipeline(mode: str = "queue_check") -> dict:
    q_dir = Path("queue")
    files = sorted([f.name for f in q_dir.glob("*.mp4")]) if q_dir.exists() else []
    return {"ok": True, "mode": mode, "queued_mp4": files}

def main():
    import os
    from http.server import ThreadingHTTPServer
    host = os.environ.get("BRIDGE_HOST", "127.0.0.1")
    port = int(os.environ.get("BRIDGE_PORT", "8766"))
    handler = globals().get("BridgeHandler") or globals().get("Handler")
    if handler is None:
        raise RuntimeError("No HTTP request handler found in bridge_server.py")
    server = ThreadingHTTPServer((host, port), handler)
    print(f"Bridge listening on http://{host}:{port}", flush=True)
    server.serve_forever()


try:
    import pipeline.app_payload as _ap
    if hasattr(_ap, "build_app_dashboard") and not getattr(_ap.build_app_dashboard, "_yt_wrapped", False):
        _orig_build = _ap.build_app_dashboard
        def _wrapped_build(*args, **kwargs):
            _res = _orig_build(*args, **kwargs)
            if isinstance(_res, dict):
                _res.setdefault("youtube_channel_config", _yt_cfg_runtime(_res.get("job_id") or "COMEDY_0001"))
            return _res
        _wrapped_build._yt_wrapped = True
        _ap.build_app_dashboard = _wrapped_build
except Exception:
    pass
