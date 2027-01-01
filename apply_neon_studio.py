from pathlib import Path
import re

app_path = Path.home() / "ig-agents/studio_app.py"
bak_path = Path.home() / "ig-agents/studio_app.py.bak"
src = app_path.read_text(encoding="utf-8")
bak_path.write_text(src, encoding="utf-8")

# 1. टूटी हुई (self): हेडर मरम्मत (यदि पहले से हो)
src = re.sub(r'\n[ \t]*\(self\):\s*\n', '\n    def do_GET(self):\n', src)

# 2. HOME_PAGE ब्लॉक बदलें
h_start = src.find("HOME_PAGE = ")
h_end = src.find("\nclass Handler(", h_start)
if h_start == -1:
    h_end = src.find("\nclass StudioHandler(", h_start)
if h_start == -1 or h_end == -1:
    raise SystemExit("HOME_PAGE या Handler क्लास नहीं मिली")

neon_home = '''HOME_PAGE = """<!doctype html>
<html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ankit Panika — Voice Studio</title>
<style>
  :root{
    --bg:#050508;--card:#0b0c12;--line:#262938;--txt:#f5f7ff;--mut:#a5acc4;
    --red:#ff0033;--cyan:#00e5ff;--green:#16db65;--amber:#ffb000;--pink:#ff2e93;--violet:#9b5cff;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--txt);font-family:system-ui,-apple-system,Roboto,sans-serif;padding-bottom:84px}
  .wrap{max-width:960px;margin:0 auto;padding:10px 10px 24px;display:flex;flex-direction:column;gap:12px}
  .topbar{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 10px;background:#090a10;border:1px solid #2b1420;border-radius:16px;position:sticky;top:6px;z-index:30}
  .brand{display:flex;align-items:center;gap:8px}
  .yt-ico{background:var(--red);color:#fff;font-weight:900;padding:6px 11px;border-radius:10px;font-size:15px}
  .brand-title{font-weight:800;font-size:16px;line-height:1.1}
  .brand-sub{font-size:12px;color:var(--mut)}
  .quota-pill{border:1.5px solid #ff2a55;color:#ff5b7a;background:#1a070d;border-radius:12px;padding:5px 10px;font-size:11px;font-weight:800;text-align:center;line-height:1.15}
  .logout-btn{background:linear-gradient(180deg,#ff1744,#c9002b);color:#fff;border:0;border-radius:12px;padding:9px 13px;font-weight:800;font-size:13px;cursor:pointer}

  .brief-box{border:2px solid #ff1e6e;box-shadow:0 0 18px rgba(255,30,110,.25);background:radial-gradient(circle at 50% 24%,rgba(255,0,51,.22),rgba(8,8,14,.96) 62%);border-radius:22px;padding:14px}
  .brief-head{display:flex;align-items:center;justify-content:space-between;gap:8px}
  .brief-title{display:flex;align-items:center;gap:8px;font-weight:900;font-size:18px}
  .brief-title span{color:#ff2e7a}
  .ai-on{border:1.5px solid var(--green);color:#4dff91;background:#071b10;border-radius:999px;padding:5px 12px;font-size:12px;font-weight:800;cursor:pointer}
  .mic-stage{display:flex;align-items:center;justify-content:center;gap:14px;padding:14px 0 10px}
  .wave{display:flex;flex-direction:column;gap:6px}
  .wave i{display:block;height:4px;border-radius:999px;background:linear-gradient(90deg,#ff0033,#ff5e7e);opacity:.85}
  .wave.l i:nth-child(1){width:26px;margin-left:18px}.wave.l i:nth-child(2){width:40px;margin-left:6px}.wave.l i:nth-child(3){width:46px}.wave.l i:nth-child(4){width:34px;margin-left:10px}
  .wave.r i:nth-child(1){width:26px}.wave.r i:nth-child(2){width:40px}.wave.r i:nth-child(3){width:46px}.wave.r i:nth-child(4){width:34px}
  .mic-btn{width:112px;height:112px;border-radius:50%;border:3px solid #ff4d73;background:radial-gradient(circle,#ff1a4b 0%,#9e0022 72%);color:#fff;font-size:44px;cursor:pointer;box-shadow:0 0 28px rgba(255,0,51,.65);transition:transform .15s}
  .mic-btn.listening{border-color:#4dff91;background:radial-gradient(circle,#16db65 0%,#0b5c2b 75%);box-shadow:0 0 32px rgba(22,219,101,.75);transform:scale(1.05)}
  .status-pill{border:1.5px solid var(--green);background:#07190f;color:#4dff91;border-radius:999px;padding:9px 14px;text-align:center;font-weight:800;font-size:15px}
  .summary-pill{margin-top:9px;border:1.5px solid #b52bff;background:#160824;color:#f3e6ff;border-radius:999px;padding:9px 14px;text-align:center;font-weight:700;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .brief-actions{margin-top:10px;display:grid;grid-template-columns:1fr 1fr;gap:10px}
  .act-btn{border:1.5px solid #ff1e56;background:#14060c;color:#fff;border-radius:999px;padding:10px 12px;font-weight:800;font-size:14px;cursor:pointer}

  .agents-box{border:1.5px solid #ff1e6e;background:#090910;border-radius:20px;padding:12px}
  .agents-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px}
  .agents-head h2{margin:0;font-size:17px;font-weight:900}
  .agents-head h2 span{color:#ff2a6d}
  .active-badge{border:1.5px solid #b52bff;color:#e7c6ff;background:#160824;border-radius:999px;padding:4px 11px;font-size:12px;font-weight:800}
  .agents-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
  @media(max-width:640px){.agents-grid{grid-template-columns:repeat(2,1fr)}}
  .ag-card{background:#0d1018;border:1.5px solid var(--line);border-radius:15px;padding:10px 8px;text-align:center;cursor:pointer;color:var(--txt)}
  .ag-card[data-ag="script"]{border-color:var(--cyan);box-shadow:inset 0 0 12px rgba(0,229,255,.14)}
  .ag-card[data-ag="video"]{border-color:var(--green);box-shadow:inset 0 0 12px rgba(22,219,101,.14)}
  .ag-card[data-ag="youtube"]{border-color:var(--amber);box-shadow:inset 0 0 12px rgba(255,176,0,.14)}
  .ag-card[data-ag="instagram"]{border-color:var(--pink);box-shadow:inset 0 0 12px rgba(255,46,147,.14)}
  .ag-card.selected{transform:translateY(-2px);outline:2px solid #fff}
  .ag-ico{font-size:24px;display:block;margin-bottom:4px}
  .ag-name{font-weight:900;font-size:13px}
  .ag-desc{font-size:11px;color:var(--mut);margin-top:3px;line-height:1.25}
  .ag-lock{color:#ff4d6d;font-weight:800}

  .talk-strip{border:1.5px solid #ff1e6e;background:#0d0714;border-radius:999px;padding:7px 10px 7px 14px;display:flex;align-items:center;justify-content:space-between;gap:8px}
  .talk-left{display:flex;align-items:center;gap:8px;font-weight:800;font-size:13px;white-space:nowrap}
  .talk-name{color:var(--cyan)}
  .bars{display:flex;align-items:center;gap:2px;height:24px;overflow:hidden;flex:1;justify-content:center}
  .bars i{display:block;width:3px;border-radius:999px;background:linear-gradient(180deg,#00e5ff,#ff2e93)}
  .talk-btn{border:1.5px solid #ff2a6d;background:linear-gradient(90deg,#9e0022,#ff004c);color:#fff;border-radius:999px;padding:8px 14px;font-weight:800;font-size:12px;cursor:pointer;white-space:nowrap}

  .feed{display:flex;flex-direction:column;gap:12px}
  .feed-card{border:1.5px solid #ff1e6e;background:#0a0b12;border-radius:18px;padding:10px;display:grid;grid-template-columns:1.05fr 1fr;gap:12px;align-items:center}
  @media(max-width:680px){.feed-card{grid-template-columns:1fr}}
  .media-box{position:relative;border-radius:13px;overflow:hidden;background:#000;aspect-ratio:16/10}
  .media-box video{width:100%;height:100%;object-fit:cover;display:block}
  .dur{position:absolute;right:8px;bottom:8px;background:rgba(0,0,0,.82);color:#fff;font-size:11px;font-weight:800;padding:2px 6px;border-radius:6px}
  .meta-top{display:flex;align-items:center;gap:8px}
  .av{width:30px;height:30px;border-radius:50%;background:var(--red);color:#fff;font-weight:900;font-size:12px;display:grid;place-items:center}
  .ch{font-weight:800;font-size:13px}
  .vtitle{font-weight:900;font-size:15px;margin-top:6px;line-height:1.25}
  .vsub{color:var(--mut);font-size:12px;margin-top:5px}
  .tags{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
  .tag-q{border:1.5px solid #ff2a55;color:#ff6b88;background:#1a070d;border-radius:999px;padding:4px 10px;font-size:11px;font-weight:800}
  .tag-ig{border:1.5px solid #d946ef;color:#f5b4ff;background:#1d0826;border-radius:999px;padding:4px 10px;font-size:11px;font-weight:800}

  .bnav{position:fixed;left:0;right:0;bottom:0;z-index:40;background:#07070c;border-top:1.5px solid #2b1420;display:grid;grid-template-columns:repeat(5,1fr);padding:4px 6px}
  .bnav button{background:transparent;border:0;color:#b8bfd6;display:flex;flex-direction:column;align-items:center;gap:2px;padding:6px 4px;border-radius:12px;font-size:11px;font-weight:800;cursor:pointer}
  .bnav button.active{background:var(--red);color:#fff}
  .bnav span{font-size:18px;line-height:1}
</style></head>
<body>
<div class="wrap">
  <header class="topbar">
    <div class="brand">
      <div class="yt-ico">▶</div>
      <div>
        <div class="brand-title">Ankit Panika</div>
        <div class="brand-sub">• {total} videos</div>
      </div>
    </div>
    <div style="display:flex;align-items:center;gap:8px">
      <div class="quota-pill">🔒 YT Quota:<br>400 Lock</div>
      <form method="post" action="/logout" style="margin:0"><button class="logout-btn" type="submit">↪ Logout</button></form>
    </div>
  </header>

  <section class="brief-box" id="sec-brief">
    <div class="brief-head">
      <div class="brief-title">🤖 <span>Auto-Briefing</span></div>
      <button class="ai-on" id="aiToggle" type="button" onclick="toggleAi()">● AI ON</button>
    </div>
    <div class="mic-stage">
      <div class="wave l"><i></i><i></i><i></i><i></i></div>
      <button id="micBtn" class="mic-btn" type="button" aria-label="Bolkar command dein">🎤</button>
      <div class="wave r"><i></i><i></i><i></i><i></i></div>
    </div>
    <div class="status-pill" id="aiStatus">✓ AI sunne ke liye taiyar hai</div>
    <div class="summary-pill" id="aiSummary">▶ {summary_line}</div>
    <div class="brief-actions">
      <button class="act-btn" type="button" onclick="speakBriefing()">🔊 Dobara Suno</button>
      <button class="act-btn" type="button" onclick="speakAgentsStatus()">▶ Sab Agents Status</button>
    </div>
  </section>

  <section class="agents-box" id="sec-agents">
    <div class="agents-head">
      <h2>👥 AI <span>Agents</span></h2>
      <div class="active-badge">4 Active Agents</div>
    </div>
    <div class="agents-grid">
      <button class="ag-card selected" data-ag="script" type="button" onclick="selectAgent('script','✍️ Script Agent','#00e5ff')">
        <span class="ag-ico">✍️</span><div class="ag-name">Script Agent</div>
        <div class="ag-desc">writes comedy scripts &amp; 10-part continuity</div>
      </button>
      <button class="ag-card" data-ag="video" type="button" onclick="selectAgent('video','🎬 Video Agent','#16db65')">
        <span class="ag-ico">🎬</span><div class="ag-name">Video Agent</div>
        <div class="ag-desc">generates &amp; renders MP4 + thumbnail</div>
      </button>
      <button class="ag-card" data-ag="youtube" type="button" onclick="selectAgent('youtube','▶ YouTube Agent','#ffb000')">
        <span class="ag-ico">▶</span><div class="ag-name">YouTube Agent</div>
        <div class="ag-desc">posts to YT, shows <span class="ag-lock">400 Lock</span></div>
      </button>
      <button class="ag-card" data-ag="instagram" type="button" onclick="selectAgent('instagram','📸 Instagram Agent','#ff2e93')">
        <span class="ag-ico">📸</span><div class="ag-name">Instagram Agent</div>
        <div class="ag-desc">posts Reels/posts to IG</div>
      </button>
    </div>
  </section>

  <div class="talk-strip">
    <div class="talk-left">🎙️ Talking to: <span class="talk-name" id="talkLabel">✍️ Script Agent</span></div>
    <div class="bars" id="bars"></div>
    <button class="talk-btn" type="button" onclick="startMic()">🎤 Is Agent Se Bolo</button>
  </div>

  <section class="feed" id="sec-feed">
    {items_html}
  </section>
</div>

<form id="voiceForm" method="post" action="/run" style="display:none">
  <input type="hidden" name="mode" id="vfMode" value="custom">
  <input type="hidden" name="title" id="vfTitle" value="">
  <input type="hidden" name="script" id="vfScript" value="">
  <input type="hidden" name="agent" id="vfAgent" value="script">
</form>

<nav class="bnav">
  <button class="active" type="button" onclick="navTo('yt',this)"><span>🏠</span>YT</button>
  <button type="button" onclick="navTo('videos',this)"><span>▶</span>Videos</button>
  <button type="button" onclick="navTo('library',this)"><span>★</span>Library</button>
  <button type="button" onclick="navTo('settings',this)"><span>⚙</span>Settings</button>
  <button type="button" onclick="navTo('pro',this)"><span>👑</span>Pro</button>
</nav>

<script>
  const BRIEFING = {briefing_json};
  const AGENTS_STATUS = {agents_json};
  let aiEnabled = true;
  let currentAgent = 'script';
  let currentAgentLabel = '✍️ Script Agent';

  const barsEl = document.getElementById('bars');
  for (let i=0;i<26;i++){
    const b = document.createElement('i');
    b.style.height = (6 + ((i*7)%18)) + 'px';
    barsEl.appendChild(b);
  }

  function speak(text){
    if(!aiEnabled || !('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = 'hi-IN'; u.rate = 1.02;
    window.speechSynthesis.speak(u);
  }
  function toggleAi(){
    aiEnabled = !aiEnabled;
    const btn = document.getElementById('aiToggle');
    btn.textContent = aiEnabled ? '● AI ON' : '○ AI OFF';
    if(aiEnabled) speak(BRIEFING); else window.speechSynthesis.cancel();
  }
  function speakBriefing(){
    document.getElementById('aiSummary').textContent = '▶ ' + BRIEFING;
    const prev = aiEnabled; aiEnabled = true; speak(BRIEFING); aiEnabled = prev;
  }
  function speakAgentsStatus(){
    document.getElementById('aiSummary').textContent = '▶ ' + AGENTS_STATUS;
    const prev = aiEnabled; aiEnabled = true; speak(AGENTS_STATUS); aiEnabled = prev;
  }
  function selectAgent(key, label, color){
    currentAgent = key; currentAgentLabel = label;
    document.getElementById('vfAgent').value = key;
    const lbl = document.getElementById('talkLabel');
    lbl.textContent = label; lbl.style.color = color;
    document.querySelectorAll('.ag-card').forEach(el => el.classList.toggle('selected', el.dataset.ag === key));
    speak(label + ' active hai. Boliye.');
  }
  function navTo(tab, btn){
    document.querySelectorAll('.bnav button').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    if(tab === 'yt') window.scrollTo({top:0,behavior:'smooth'});
    else if(tab === 'videos') document.getElementById('sec-feed').scrollIntoView({behavior:'smooth'});
    else if(tab === 'library') speakBriefing();
    else if(tab === 'settings') speakAgentsStatus();
    else if(tab === 'pro') speak('Pro voice pipeline active hai. Local library safe hai.');
  }
  function runCommand(spoken){
    const low = spoken.toLowerCase();
    const f = document.getElementById('voiceForm');
    const m = document.getElementById('vfMode');
    const s = document.getElementById('vfScript');
    if(low.includes('script agent') || low.includes('स्क्रिप्ट')) selectAgent('script','✍️ Script Agent','#00e5ff');
    if(low.includes('video agent') || low.includes('वीडियो')) selectAgent('video','🎬 Video Agent','#16db65');
    if(low.includes('youtube') || low.includes('यूट्यूब')) selectAgent('youtube','▶ YouTube Agent','#ffb000');
    if(low.includes('instagram') || low.includes('इंस्टा')) selectAgent('instagram','📸 Instagram Agent','#ff2e93');
    if(low.includes('status') || low.includes('स्टेटस')){ speakAgentsStatus(); return; }
    if(low.includes('agla') || low.includes('next') || low.includes('part')) m.value = '__SERIES_NEXT__';
    else if(low.includes('nayi') || low.includes('new')) m.value = '__SERIES_NEW__';
    else { m.value = 'custom'; s.value = spoken; }
    document.getElementById('aiStatus').textContent = '⏳ ' + currentAgentLabel + ' kaam kar raha hai...';
    speak(currentAgentLabel + ' aapka kaam shuru kar raha hai.');
    f.submit();
  }

  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  let rec = null;
  if(SR){
    rec = new SR(); rec.lang = 'hi-IN'; rec.interimResults = false;
    rec.onstart = () => {
      document.getElementById('micBtn').classList.add('listening');
      document.getElementById('aiStatus').textContent = '🎙️ ' + currentAgentLabel + ' sun raha hai...';
    };
    rec.onresult = (e) => {
      const txt = e.results[0][0].transcript;
      document.getElementById('aiSummary').textContent = '▶ Aapne bola: ' + txt;
      runCommand(txt);
    };
    rec.onerror = () => {
      document.getElementById('micBtn').classList.remove('listening');
      document.getElementById('aiStatus').textContent = '✓ AI sunne ke liye taiyar hai';
    };
    rec.onend = () => document.getElementById('micBtn').classList.remove('listening');
  }
  function startMic(){
    if(!rec){ speakBriefing(); return; }
    window.speechSynthesis.cancel();
    try{ rec.start(); }catch(_){}
  }
  document.getElementById('micBtn').onclick = startMic;
  window.addEventListener('load', () => setTimeout(() => speak(BRIEFING), 450));
</script>
</body></html>"""
'''

# 3. _home मेथड को सुरक्षित .replace() से बदलें
m_home = re.search(r'\n[ \t]*def _home\([^\n]*\n[\s\S]*?(?=\n[ \t]*def (?:do_GET|do_POST|_send_html)\b)', src)
if not m_home:
    raise SystemExit("_home मेथड नहीं मिला")

new_home = '''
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
                f'<article class="feed-card">'
                f'<div class="media-box"><video controls preload="metadata" poster="/media/{vid}/thumb.jpg" src="/media/{vid}/video.mp4"></video><div class="dur">{dur}</div></div>'
                f'<div><div class="meta-top"><div class="av">AP</div><div class="ch">Ankit Panika Studio</div></div>'
                f'<div class="vtitle">{title}</div>'
                f'<div class="vsub">📅 {created} • {mb} MB</div>'
                f'<div class="tags"><span class="tag-q">🔒 queued_quota</span><span class="tag-ig">📸 IG Ready</span></div>'
                f'</div></article>'
            )
        series_no = st.get("series_no", 1)
        next_part = st.get("next_part", 2)
        summary_line = f"{len(items)} videos ready • Series #{series_no} Part {next_part}/10 • IG & YT queued"
        briefing = (
            f"Namaste, Ankit Panika Studio ready hai. {len(items)} videos ready hain. "
            f"Series {series_no} ka agla part {next_part} of 10 hai. YouTube quota 400 lock hai."
            + (f" Update: {msg}." if msg else "")
        )
        agents_status = (
            "Script Agent ready, Video Agent ready, YouTube Agent 400 lock par hai, "
            "Instagram Agent IG Ready queue mein hai."
        )
        items_html = "\\n".join(cards) or '<div class="feed-card"><div><div class="vtitle">Abhi koi video nahi hai. Mic dabakar boliye.</div></div></div>'
        page = (
            HOME_PAGE
            .replace("{total}", str(len(items)))
            .replace("{summary_line}", html.escape(summary_line))
            .replace("{briefing_json}", json.dumps(briefing, ensure_ascii=False))
            .replace("{agents_json}", json.dumps(agents_status, ensure_ascii=False))
            .replace("{items_html}", items_html)
        )
        self._send_html(page)
'''

updated = src[:h_start] + neon_home + src[h_end:m_home.start()] + new_home + src[m_home.end():]
app_path.write_text(updated, encoding="utf-8")
print("Neon Voice Studio applied successfully.")
