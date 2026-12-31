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
    from pipeline.ai_studio import generate_metadata
except Exception:
    from youtube_studio_ext import list_recent_comments, reply_to_comment, get_video_stats
    from ai_studio import generate_metadata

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
    if path == "/api/ai-meta":
        return 200, generate_metadata(body.get("topic", "comedy reel"), body.get("style", "comedy reel"))
    return None

class Handler(BaseHTTPRequestHandler):
    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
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
    HTTPServer(("127.0.0.1", 8766), Handler).serve_forever()

# __STUDIO_EXT_ROUTES__
import json
from pathlib import Path as _Path
try:
    from pipeline.youtube_studio_ext import list_recent_comments, reply_to_comment, get_video_stats
    from pipeline.ai_studio import generate_metadata
except Exception:
    from youtube_studio_ext import list_recent_comments, reply_to_comment, get_video_stats
    from ai_studio import generate_metadata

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
