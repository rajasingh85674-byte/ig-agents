import json, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path.cwd()
BUS = BASE / "swarm_bus.jsonl"
DIRECTIVE = BASE / "ceo_directive.json"

HTML = """<!doctype html><html><head><meta charset="utf-8"><title>CEO Live</title>
<style>body{font-family:sans-serif;background:#111;color:#eee;padding:16px}
.row{border-bottom:1px solid #333;padding:8px 0}</style></head>
<body><h2>GEMINI COMMANDER — LIVE CEO SERVER</h2><div id="out">Loading...</div>
<script>
async function tick(){
  const r = await fetch('/api/live'); const d = await r.json();
  document.getElementById('out').innerHTML =
    `<p><b>Run:</b> ${d.run_id||'-'} | <b>Signed:</b> ${d.ceo_signed} | <b>Clips:</b> ${d.real_clips_found||0} | <b>Upload:</b> ${d.upload_policy||'FROZEN'}</p>` +
    d.events.map(e=>`<div class="row">[${e.ts}] <b>${e.from}</b> → <b>${e.to}</b> (${e.stage}): ${e.msg}</div>`).join('');
}
tick(); setInterval(tick, 1500);
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/live"):
            directive = json.loads(DIRECTIVE.read_text(encoding="utf-8")) if DIRECTIVE.exists() else {}
            lines = BUS.read_text(encoding="utf-8").splitlines()[-25:] if BUS.exists() else []
            events = []
            for ln in lines:
                try: events.append(json.loads(ln))
                except Exception: pass
            body = json.dumps({
                "run_id": directive.get("run_id"),
                "ceo_signed": directive.get("ceo_signed"),
                "real_clips_found": directive.get("real_clips_found"),
                "upload_policy": directive.get("upload_policy", "FROZEN_PROTECT_QUOTA"),
                "events": events,
            }, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
        else:
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
    def log_message(self, *args): pass

if __name__ == "__main__":
    print("CEO Live Server running at http://127.0.0.1:8765")
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
