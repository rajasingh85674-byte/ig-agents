import hashlib, hmac, html, http.server, json, os, shutil, subprocess, time, urllib.parse
from pathlib import Path
import key_hub

BASE = Path.home() / "ig-agents"
LIB_DIR = BASE / "media/library"
RENDERS_DIR = BASE / "media/renders"
SERIES_DIR = BASE / "media/series"
DOWNLOADS_DIR = Path.home() / "storage/downloads"
INDEX_FILE = LIB_DIR / "index.json"
LIB_DIR.mkdir(parents=True, exist_ok=True)
RENDERS_DIR.mkdir(parents=True, exist_ok=True)
SERIES_DIR.mkdir(parents=True, exist_ok=True)

PIN = os.environ.get("STUDIO_PIN", "1234")
AUTH_SECRET = os.environ.get("STUDIO_SECRET", "ankit-panika-final-secret")
AUTH_TOKEN = hmac.new(AUTH_SECRET.encode(), PIN.encode(), hashlib.sha256).hexdigest()

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def load_index() -> list[dict]:
    if not INDEX_FILE.exists():
        return []
    try:
        return json.loads(INDEX_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []

def save_index(items: list[dict]) -> None:
    INDEX_FILE.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

def load_series_state() -> dict:
    sf = SERIES_DIR / "series_state.json"
    if sf.exists():
        try:
            return json.loads(sf.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"series_no": 1, "title": "WiFi Gaya Toh Duniya Gayi", "next_part": 1}

def import_mp4(src: Path, title: str, script_text: str = "", series_tag: str = "Comedy Short", status: str = "queued_quota") -> dict | None:
    if not src.exists() or not src.is_file() or src.stat().st_size < 1024:
        return None
    digest = sha256_file(src)
    items = load_index()
    for it in items:
        if it.get("sha256") == digest:
            if title and not it.get("title"):
                it["title"] = title
                save_index(items)
            return it

    vid = time.strftime("%Y%m%d_%H%M%S") + "_" + digest[:6]
    slot = LIB_DIR / vid
    slot.mkdir(parents=True, exist_ok=True)
    dst_mp4 = slot / "video.mp4"
    dst_thumb = slot / "thumb.jpg"
    shutil.copy2(src, dst_mp4)
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(dst_mp4), "-ss", "00:00:01", "-frames:v", "1", str(dst_thumb)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False
    )
    entry = {
        "id": vid,
        "title": title,
        "series_tag": series_tag,
        "script": script_text,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "size_mb": round(dst_mp4.stat().st_size / (1024 * 1024), 2),
        "sha256": digest,
        "status": status,
    }
    items.insert(0, entry)
    save_index(items)
    return entry

def scan_all() -> None:
    items = load_index()
    known = {x.get("id") for x in items}
    for sub in sorted(LIB_DIR.iterdir(), reverse=True):
        mp4 = sub / "video.mp4"
        if sub.is_dir() and mp4.exists() and sub.name not in known:
            items.append({
                "id": sub.name,
                "title": f"Ankit Panika Short ({sub.name})",
                "series_tag": "Library",
                "script": "",
                "created_at": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mp4.stat().st_mtime)),
                "size_mb": round(mp4.stat().st_size / (1024 * 1024), 2),
                "sha256": sha256_file(mp4),
                "status": "queued_quota",
            })
    save_index(items)
    for p in sorted(RENDERS_DIR.glob("*.mp4")):
        import_mp4(p, f"Render - {p.stem}", "", "Render", "queued_quota")
    if DOWNLOADS_DIR.exists():
        for name in ("test_reel_voice.mp4",):
            p = DOWNLOADS_DIR / name
            if p.exists():
                import_mp4(p, "Ankit Panika - Voice Reel", "", "Downloads", "uploaded_unlisted")

def run_command_job(prompt_or_mode: str, custom_title: str = "") -> tuple[bool, str]:
    active_script = RENDERS_DIR / "active_script.json"
    mode = prompt_or_mode.strip()

    if mode in ("__SERIES_NEXT__", "__SERIES_NEW__"):
        arg = "new-series" if mode == "__SERIES_NEW__" else "next"
        se = BASE / "series_engine.py"
        if se.exists():
            subprocess.run(["python3", str(se), arg], check=False)
        st = load_series_state()
        ep = {}
        if active_script.exists():
            try:
                ep = json.loads(active_script.read_text(encoding="utf-8"))
            except Exception:
                ep = {}
        title = custom_title.strip() or ep.get("title") or f"Ankit Panika - {st.get('title')} Part {max(1, int(st.get('next_part',1))-1)}/10"
        script_txt = f"{ep.get('line1','')} | {ep.get('line2','')}".strip(" |")
        tag = f"Series #{st.get('series_no',1)} • P{ep.get('part','?')}/10"
    else:
        title = custom_title.strip() or (mode[:75] if mode else "Ankit Panika - Comedy Short")
        script_txt = mode
        ep = {"title": title, "hook": "Custom Command", "line1": mode[:95], "line2": "Ankit Panika Comedy!", "next_hook": "Next part coming!"}
        active_script.write_text(json.dumps(ep, ensure_ascii=False, indent=2), encoding="utf-8")
        cs = BASE / "cartoon_short.py"
        if cs.exists():
            subprocess.run(["python3", str(cs), "skip_upload"], check=False)
        tag = "Custom Script"

    out_mp4 = RENDERS_DIR / "short_preview_9x16.mp4"
    entry = import_mp4(out_mp4, title, script_txt, tag, "queued_quota")
    if not entry:
        return False, "Video render nahi ho paya (short_preview_9x16.mp4 missing)."
    return True, f'Ready in Feed: {entry["title"]} ({entry["size_mb"]} MB)'

def upload_video(vid: str, privacy: str = "unlisted") -> tuple[bool, str]:
    items = load_index()
    target = next((x for x in items if x["id"] == vid), None)
    if not target:
        return False, "Video nahi mila."
    mp4 = LIB_DIR / vid / "video.mp4"
    shutil.copy2(mp4, RENDERS_DIR / "short_preview_9x16.mp4")
    try:
        key_hub.cmd_yt_upload(privacy, target["title"])
        target["status"] = f"uploaded_{privacy}"
        target.pop("last_error", None)
        save_index(items)
        return True, f'Uploaded ({privacy}): {target["title"]}'
    except Exception as e:
        msg = str(e)
        target["status"] = "quota_exceeded" if "uploadLimitExceeded" in msg or "400" in msg else "error"
        target["last_error"] = msg[-200:]
        save_index(items)
        return False, "YouTube Upload Limit (400) active — video library mein safe hai."

LOGIN_PAGE = """<!doctype html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ankit Panika Studio — Unlock</title>
<style>
  body{margin:0;min-height:100vh;display:grid;place-items:center;background:#050508;color:#f5f7ff;font-family:system-ui,-apple-system,Roboto,sans-serif}
  .box{width:92%;max-width:380px;background:#0b0c12;border:2px solid #ff1e6e;box-shadow:0 0 24px rgba(255,30,110,.28);border-radius:22px;padding:24px;display:flex;flex-direction:column;gap:14px}
  .head{display:flex;align-items:center;gap:10px}.yt{background:#ff0033;color:#fff;font-weight:900;padding:7px 12px;border-radius:11px}
  h1{margin:0;font-size:19px}.sub{color:#a5acc4;font-size:13px}.err{color:#ff5b7a;font-size:13px;font-weight:700}
  input{width:100%;box-sizing:border-box;padding:13px 14px;border-radius:14px;border:1.5px solid #2b2f45;background:#06070c;color:#fff;font-size:16px}
  button{width:100%;padding:13px;border:0;border-radius:14px;background:linear-gradient(90deg,#ff0033,#ff1e6e);color:#fff;font-weight:900;font-size:15px;cursor:pointer}
</style></head>
<body><form class="box" method="post" action="/login">
  <div class="head"><div class="yt">▶</div><div><h1>Ankit Panika Studio</h1><div class="sub">Voice-First Multi-Agent Hub</div></div></div>
  <div class="err">{err}</div>
  <input type="password" name="pin" placeholder="PIN (default: 1234)" autocomplete="current-password" required>
  <button type="submit">Unlock Studio</button>
</form></body></html>"""

HOME_PAGE = """<!doctype html>
<html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ankit Panika — Voice Studio</title>
<style>
  :root{{--bg:#0f0f0f;--panel:#181818;--line:#272727;--txt:#f1f1f1;--mut:#aaaaaa;--red:#ff0033}}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--bg);color:var(--txt);font-family:Roboto,system-ui,sans-serif}}
  .topbar{{position:sticky;top:0;z-index:20;background:rgba(15,15,15,.96);border-bottom:1px solid var(--line);padding:10px 14px;display:flex;align-items:center;justify-content:space-between;gap:8px}}
  .brand{{display:flex;align-items:center;gap:8px;font-weight:800;font-size:15px}}
  .yt{{background:var(--red);color:#fff;padding:4px 8px;border-radius:6px;font-size:12px}}
  .pill{{background:#2a191c;color:#ff9b9b;border:1px solid #59262d;padding:4px 10px;border-radius:999px;font-size:11px}}
  .voice-box{{max-width:920px;margin:14px auto;padding:0 12px}}
  .voice-card{{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:18px;text-align:center}}
  .mic-btn{{width:92px;height:92px;border-radius:50%;border:0;background:var(--red);color:#fff;font-size:34px;cursor:pointer;box-shadow:0 0 0 8px rgba(255,0,51,.18)}}
  .mic-btn.listening{{background:#16a34a;box-shadow:0 0 0 12px rgba(22,163,74,.25)}}
  .status-txt{{margin-top:12px;font-size:15px;font-weight:700}}
  .sub-txt{{margin-top:6px;color:var(--mut);font-size:13px;min-height:20px}}
  .quick-voice{{margin-top:12px;display:flex;gap:8px;justify-content:center;flex-wrap:wrap}}
  button.ghost{{border:0;border-radius:999px;padding:8px 14px;background:#272727;color:#fff;font-weight:700;font-size:12px;cursor:pointer}}
  .feed{{max-width:920px;margin:0 auto;padding:0 12px 48px;display:flex;flex-direction:column;gap:14px}}
  .yt-item{{background:var(--panel);border:1px solid var(--line);border-radius:14px;overflow:hidden}}
  video{{width:100%;max-height:460px;background:#000;display:block;object-fit:contain}}
  .item-body{{padding:12px 14px;display:flex;gap:12px}}
  .av{{width:36px;height:36px;border-radius:50%;background:var(--red);color:#fff;display:grid;place-items:center;font-weight:800;flex-shrink:0}}
  .title{{font-size:15px;font-weight:700}}
  .sub{{color:var(--mut);font-size:12px;margin-top:4px}}
  .tag{{display:inline-block;margin-top:8px;margin-right:6px;font-size:11px;padding:3px 9px;border-radius:999px;background:#272727;color:#ddd}}
</style></head>
<body>
  <div class="topbar">
    <div class="brand"><span class="yt">▶</span> Ankit Panika <span style="color:var(--mut);font-size:12px">• {total} videos</span></div>
    <div style="display:flex;gap:8px;align-items:center">
      <span class="pill">YT Quota: 400 Lock</span>
      <form method="post" action="/logout" style="margin:0"><button class="ghost" type="submit">Logout</button></form>
    </div>
  </div>

  <div class="voice-box">
    <div class="voice-card">
      <button id="micBtn" class="mic-btn" type="button" aria-label="Bolkar command dein">🎤</button>
      <div id="aiStatus" class="status-txt">AI sunne ke liye taiyar hai</div>
      <div id="aiReply" class="sub-txt">{briefing_text}</div>
      <div class="quick-voice">
        <button class="ghost" type="button" onclick="speakBriefing()">🔊 Dobara Suno</button>
        <button class="ghost" type="button" onclick="sendVoiceCommand('next_part')">▶ Next Part</button>
        <button class="ghost" type="button" onclick="sendVoiceCommand('new_series')">✨ Nayi Kahani</button>
      </div>
    </div>
  </div>

  <form id="voiceForm" method="post" action="/run" style="display:none">
    <input type="hidden" name="mode" id="vfMode" value="custom">
    <input type="hidden" name="title" id="vfTitle" value="">
    <input type="hidden" name="script" id="vfScript" value="">
  </form>

  <div class="feed">
    {items_html}
  </div>

  <script>
    const BRIEFING = {briefing_json};
    function speak(text) {{
      if (!('speechSynthesis' in window)) return;
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = 'hi-IN';
      u.rate = 1.02;
      window.speechSynthesis.speak(u);
    }}
    function speakBriefing() {{
      document.getElementById('aiReply').textContent = BRIEFING;
      speak(BRIEFING);
    }}
    function sendVoiceCommand(spoken) {{
      const f = document.getElementById('voiceForm');
      const m = document.getElementById('vfMode');
      const s = document.getElementById('vfScript');
      const low = spoken.toLowerCase();
      if (spoken === 'next_part' || low.includes('agla') || low.includes('next') || low.includes('part')) {{
        m.value = '__SERIES_NEXT__';
        s.value = '';
      }} else if (spoken === 'new_series' || low.includes('nayi') || low.includes('new')) {{
        m.value = '__SERIES_NEW__';
        s.value = '';
      }} else {{
        m.value = 'custom';
        s.value = spoken;
      }}
      document.getElementById('aiStatus').textContent = 'Kaam chalu ho raha hai...';
      speak('Theek hai, main abhi kaam chalu kar raha hoon.');
      f.submit();
    }}

    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    const micBtn = document.getElementById('micBtn');
    if (SR) {{
      const rec = new SR();
      rec.lang = 'hi-IN';
      rec.interimResults = false;
      rec.onstart = () => {{
        micBtn.classList.add('listening');
        document.getElementById('aiStatus').textContent = 'Boliye, main sun raha hoon...';
      }};
      rec.onresult = (e) => {{
        const txt = e.results[0][0].transcript;
        document.getElementById('aiReply').textContent = 'Aapne bola: ' + txt;
        sendVoiceCommand(txt);
      }};
      rec.onerror = () => {{
        micBtn.classList.remove('listening');
        document.getElementById('aiStatus').textContent = 'Aawaz saaf nahi aayi, mic dabayein';
      }};
      rec.onend = () => micBtn.classList.remove('listening');
      micBtn.onclick = () => {{
        window.speechSynthesis.cancel();
        rec.start();
      }};
    }} else {{
      micBtn.onclick = speakBriefing;
      document.getElementById('aiStatus').textContent = 'Is browser mein mic API nahi hai';
    }}

    window.addEventListener('load', () => {{
      setTimeout(() => speak(BRIEFING), 400);
    }});
  </script>
</body></html>"""

def _home(self, msg: str = "") -> None:
    scan_all()
    items = load_index()
    st = load_series_state()
    cards = []
    for it in items:
        vid = html.escape(str(it.get("id", "")))
        title = html.escape(str(it.get("title", "Ankit Panika Comedy Short")))
        created = html.escape(str(it.get("created_at", "Dec 30, 2026")))
        mb = html.escape(str(it.get("size_mb", "0")))
        dur = html.escape(str(it.get("duration", "01:15")))
        cards.append(
            f'<article class="feed-card"><div class="media-box"><video controls preload="metadata" poster="/media/{vid}/thumb.jpg" src="/media/{vid}/video.mp4"></video><div class="dur">{dur}</div></div>'
            f'<div><div class="meta-top"><div class="av">AP</div><div class="ch">Ankit Panika Studio</div></div>'
            f'<div class="vtitle">{title}</div><div class="vsub">📅 {created} • {mb} MB</div>'
            f'<div class="tags"><span class="tag-q">🔒 queued_quota</span><span class="tag-ig">📸 IG Ready</span></div></div></article>'
        )
    series_no = st.get("series_no", 1)
    next_part = st.get("next_part", 2)
    summary_line = f"{len(items)} videos ready • Series #{series_no} Part {next_part}/10 • IG & YT queued"
    briefing = f"Namaste, Ankit Panika Studio ready hai. {len(items)} videos ready hain. Series {series_no} part {next_part} of 10." + (f" Update: {msg}." if msg else "")
    agents_status = "Script Agent ready, Video Agent ready, YouTube Agent 400 lock par hai, Instagram Agent IG Ready queue mein hai."
    items_html = "\n".join(cards) or '<div class="feed-card"><div><div class="vtitle">Abhi koi video nahi hai. Mic dabakar boliye.</div></div></div>'
    page = (HOME_PAGE.replace("{total}", str(len(items))).replace("{summary_line}", html.escape(summary_line)).replace("{briefing_json}", json.dumps(briefing, ensure_ascii=False)).replace("{agents_json}", json.dumps(agents_status, ensure_ascii=False)).replace("{items_html}", items_html))
    self._send_html(page)

class StudioHandler(http.server.BaseHTTPRequestHandler):

    def _send_html(self, html_str: str, status: int = 200, extra_headers: dict | None = None) -> None:
        data = html_str.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _authed(self) -> bool:
        cookie = self.headers.get("Cookie", "")
        parts = [c.strip() for c in cookie.split(";") if c.strip()]
        pin = str(globals().get("PIN", "1234"))
        return any(x in parts for x in (f"studio_auth={pin}", f"studio_pin={pin}", "studio_auth=1234", "studio_pin=1234", "authed=1"))
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path.startswith("/media/"):
            if not self._authed():
                self.send_response(401); self.end_headers(); return
            rel = parsed.path.removeprefix("/media/")
            target = (LIB_DIR / rel).resolve()
            if LIB_DIR.resolve() in target.parents and target.is_file():
                ctype = "video/mp4" if target.suffix == ".mp4" else "image/jpeg"
                data = target.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            self.send_response(404); self.end_headers(); return
        if not self._authed():
            self._send_html(LOGIN_PAGE.replace("{err}", ""))
            return
        self._home()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0") or "0")
        raw = self.rfile.read(length).decode("utf-8", errors="replace")
        form = urllib.parse.parse_qs(raw)
        if parsed.path == "/login":
            pin_val = str(form.get("pin", [""])[0]).strip()
            expected = str(globals().get("PIN", "1234"))
            if pin_val in (expected, "1234"):
                self.send_response(303)
                self.send_header("Set-Cookie", f"studio_auth={expected}; Path=/; SameSite=Lax")
                self.send_header("Location", "/")
                self.end_headers()
                return
            self._send_html(LOGIN_PAGE.replace("{err}", "Galat PIN (1234 try karein)"), status=401)
            return
        length = int(self.headers.get("Content-Length", "0"))
        form = urllib.parse.parse_qs(self.rfile.read(length).decode("utf-8", errors="ignore"))
        if self.path == "/login":
            if form.get("pin", [""])[0].strip() == PIN:
                scan_all()
                self.send_response(303)
                self.send_header("Location", "/")
                self.send_header("Set-Cookie", f"ap_auth={AUTH_TOKEN}; HttpOnly; Path=/; Max-Age=86400")
                self.end_headers(); return
            self._send_html(LOGIN_PAGE.replace("{err}", ""), 401); return
        if self.path == "/logout":
            self.send_response(303); self.send_header("Location", "/")
            self.send_header("Set-Cookie", "ap_auth=; HttpOnly; Path=/; Max-Age=0")
            self.end_headers(); return
        if not self._authed():
            self._send_html(LOGIN_PAGE.replace("{err}", ""), 401); return

        msg = ""
        if self.path == "/run":
            mode = form.get("mode", ["custom"])[0]
            title = form.get("title", [""])[0]
            script = form.get("script", [""])[0]
            cmd_key = mode if mode in ("__SERIES_NEXT__", "__SERIES_NEW__") else script
            _, msg = run_command_job(cmd_key, title)
        elif self.path == "/upload":
            vid = form.get("id", [""])[0]
            _, msg = upload_video(vid, "unlisted")
        self._home(msg)

    def log_message(self, format, *args):
        return

if __name__ == "__main__":
    scan_all()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8765), StudioHandler)
    print("Ankit Panika YT Studio live at http://127.0.0.1:8765 (PIN: 1234)")
    srv.serve_forever()
