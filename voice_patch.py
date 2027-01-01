from pathlib import Path

p = Path.home() / "ig-agents/studio_app.py"
txt = p.read_text(encoding="utf-8")

start = txt.find("HOME_PAGE = ")
end = txt.find("class Handler(")
if start == -1 or end == -1:
    raise SystemExit("Could not locate HOME_PAGE / Handler")

voice_home = '''HOME_PAGE = """<!doctype html>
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

'''

old_home_call = txt[txt.find("def _home("):end]
new_home_call = '''def _home(self, msg: str = "") -> None:
        scan_all()
        items = load_index()
        st = load_series_state()
        cards = []
        for it in items:
            vid = html.escape(it.get("id", ""))
            title = html.escape(it.get("title", "Ankit Panika Short"))
            tag = html.escape(it.get("series_tag", "Comedy Short"))
            status = html.escape(it.get("status", "queued_quota"))
            sub = html.escape(f'{it.get("created_at","")} • {it.get("size_mb",0)} MB')
            cards.append(f"""
            <article class="yt-item">
              <video controls preload="metadata" poster="/media/{vid}/thumb.jpg" src="/media/{vid}/video.mp4"></video>
              <div class="item-body">
                <div class="av">AP</div>
                <div style="flex:1;min-width:0">
                  <div class="title">{title}</div>
                  <div class="sub">{sub}</div>
                  <span class="tag">{tag}</span>
                  <span class="tag">{status}</span>
                </div>
              </div>
            </article>
            """)
        series_no = st.get("series_no", 1)
        series_title = st.get("title", "Comedy Series")
        next_part = st.get("next_part", 1)
        briefing = (
            f"Namaste Raja, Ankit Panika Studio ready hai. "
            f"Library mein {len(items)} video hain. "
            f"Series {series_no}, {series_title}, ka agla part {next_part} of 10 hai. "
            f"YouTube upload quota 400 lock hai, video local feed mein safe hain. "
            + (f"Update: {msg}." if msg else "Boliye, kya banana hai?")
        )
        page = HOME_PAGE.format(
            total=len(items),
            briefing_text=html.escape(briefing),
            briefing_json=json.dumps(briefing, ensure_ascii=False),
            items_html="\\n".join(cards) or '<div class="yt-item"><div class="item-body"><div class="title">Abhi koi video nahi hai. Mic dabakar boliye.</div></div></div>',
        )
        self._send_html(page)

'''

txt = txt[:start] + voice_home + new_home_call + txt[end:]
p.write_text(txt, encoding="utf-8")
print("Voice-first studio_app.py updated")
