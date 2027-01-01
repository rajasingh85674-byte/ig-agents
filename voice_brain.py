import json, os, subprocess, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANUAL_ONLY = True
AUTO_PUBLISH = False
AGENT_PUBLISH = False

def run_cmd(args):
    env = os.environ.copy()
    env["PYTHONPATH"] = f"{ROOT}:{ROOT / 'pipeline'}"
    p = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True, timeout=60)
    return {"ok": p.returncode == 0, "rc": p.returncode, "out": (p.stdout + p.stderr).strip()}

def get_status():
    hist_path = ROOT / "pipeline" / "upload_history.json"
    history = json.loads(hist_path.read_text()) if hist_path.exists() else {}
    return {
        "manual_only": MANUAL_ONLY,
        "auto_publish": AUTO_PUBLISH,
        "agent_publish": AGENT_PUBLISH,
        "queue_files": sorted(p.name for p in (ROOT / "pipeline" / "queue").glob("*") if p.is_file()) if (ROOT / "pipeline" / "queue").exists() else [],
        "uploaded_files": sorted(p.name for p in (ROOT / "pipeline" / "uploaded").glob("*") if p.is_file()) if (ROOT / "pipeline" / "uploaded").exists() else [],
        "comedy_0002_dirs": sorted(p.name for p in (ROOT / "workspace" / "COMEDY_0002").iterdir()) if (ROOT / "workspace" / "COMEDY_0002").exists() else [],
        "history": history,
    }

def handle_intent(text):
    t = (text or "").strip().lower()
    if "setup" in t or "secret" in t:
        has_link = (ROOT / ".secrets").exists() or (ROOT / "secrets").exists()
        return {"intent": "SETUP_CHECK", "spoken": "Secrets और setup check पूरा हुआ।", "data": {"secrets_present": has_link}}
    if "compile" in t:
        return {"intent": "COMPILE_CHECK", "spoken": "Python compile check चल गया।", "data": run_cmd([sys.executable, "-m", "compileall", "-q", "telegram", "youtube", "pipeline"])}
    if "history" in t:
        return {"intent": "HISTORY", "spoken": "Upload history लोड हो गई है।", "data": get_status()["history"]}
    if "comedy_0002" in t or "तैयार" in t:
        for d in ("audio", "render", "script", "visuals"):
            (ROOT / "workspace" / "COMEDY_0002" / d).mkdir(parents=True, exist_ok=True)
        return {"intent": "PREP_COMEDY_0002", "spoken": "COMEDY_0002 का workspace तैयार है।", "data": get_status()["comedy_0002_dirs"]}
    if "queue" in t or "approved" in t or "चलाओ" in t:
        qdir = ROOT / "pipeline" / "queue"
        approvals = list(qdir.glob("*.approval.json")) if qdir.exists() else []
        valid = []
        for af in approvals:
            try:
                obj = json.loads(af.read_text())
                if obj.get("approved") is True and obj.get("auto_publish_allowed") is False:
                    valid.append(af.name)
            except Exception:
                pass
        if not valid:
            return {"intent": "QUEUE_BLOCKED", "spoken": "MANUAL_ONLY सुरक्षा सक्रिय है: Queue में approved और auto_publish_allowed false वाला JSON नहीं मिला।", "data": {"valid_approvals": []}}
        return {"intent": "QUEUE_READY", "spoken": "Approved queue मिली। पहले yt_upload_queue entry point की पुष्टि करें।", "data": {"valid_approvals": valid, "note": "Verify pipeline.yt_upload_queue CLI entry point before live upload."}}
    return {"intent": "STATUS", "spoken": "Single AI Brain सक्रिय है। COMEDY_0001 private upload vg3wMSXNeRA दर्ज है।", "data": get_status()}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/status":
            body = json.dumps(get_status(), ensure_ascii=False, indent=2).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8"); self.end_headers(); self.wfile.write(body)
            return
        html = (ROOT / "index.html").read_bytes()
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(html)
    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        if self.path not in ("/api/intent", "/api/status"): self.send_response(404); self.end_headers(); return
        payload = json.loads(self.rfile.read(length) or b"{}")
        res = handle_intent(payload.get("command", ""))
        body = json.dumps(res, ensure_ascii=False, indent=2).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8"); self.end_headers(); self.wfile.write(body)
    def log_message(self, *args): pass

if __name__ == "__main__":
    port = int(os.environ.get("VOICE_BRAIN_PORT", "8767"))
    print(f"IG AGENTS Single AI Brain listening on http://127.0.0.1:{port}/")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
