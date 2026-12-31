import http.server, json, os, shutil, subprocess, urllib.parse
ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(ROOT, "data", "reels.json")
CHANNEL_ID = "UCTGDBnOFlhkW8D1IUrvfFsA"
def load_reels():
    if not os.path.exists(DATA_FILE): return []
    try:
        d = json.load(open(DATA_FILE, encoding="utf-8"))
        return d if isinstance(d, list) else []
    except Exception: return []
def save_reels(items):
    json.dump(items, open(DATA_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
HTML = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>YT Studio</title><style>
body{margin:0;background:#0f0f0f;color:#f1f1f1;font-family:system-ui}
header{display:flex;justify-content:space-between;padding:12px 16px;background:#212121;border-bottom:1px solid #333}
.brand{font-weight:700;color:#ff0033}.sub{font-size:12px;color:#aaa}
.wrap{padding:14px;max-width:960px;margin:auto}
.card{background:#181818;border:1px solid #2c2c2c;border-radius:12px;padding:12px;margin-bottom:12px}
input,button{padding:8px 10px;border-radius:8px;border:1px solid #3a3a3a;background:#121212;color:#fff;margin:4px 2px}
button{background:#c00;border:none;font-weight:600}button.sec{background:#303030}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
video{width:100%;border-radius:8px;background:#000;max-height:220px}
</style></head><body>
<header><div><div class="brand">YouTube Studio</div><div class="sub">Channel: __CH__ • Token: __TOK__</div></div><div id="count" class="sub"></div></header>
<div class="wrap"><div class="card"><b>Add Reel</b><br><input id="t" placeholder="Title"><input id="f" placeholder="media/archive/a.mp4"><button onclick="add()">Save</button></div><div id="list" class="grid"></div></div>
<script>
async function load(){const items=await(await fetch("/api/reels")).json();count.innerText=items.length+" saved";list.innerHTML="";
items.forEach((it,i)=>{const d=document.createElement("div");d.className="card";
const s=it.file?"/media/"+encodeURIComponent(it.file):"";
d.innerHTML=`<b>${it.title||"Untitled"}</b> <span class="sub">(${it.version||"v1"})</span><br>${s?`<video controls src="${s}"></video>`:""}
<div style="margin-top:8px"><button class="sec" onclick="regen(${i},'Cyberpunk')">Regen Cyberpunk</button><button class="sec" onclick="regen(${i},'Comedy')">Regen Comedy</button><button onclick="trimV(${i})">Trim 15s</button></div>`;
list.appendChild(d);});}
async function add(){await fetch("/api/add",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({title:t.value,file:f.value})});t.value="";f.value="";load();}
async function regen(idx,style){await fetch("/api/regen",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({idx,style})});load();}
async function trimV(idx){const j=await(await fetch("/api/trim",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({idx,seconds:15})})).json();alert(j.msg||"Done");load();}
load();</script><div class="card"><b>Voice AI</b> <button id="micBtn" onclick="toggleListen()">Mic</button> <span id="vstatus" class="sub">Ready — bol kar command dein</span></div><script>let rec=null,listening=false;function speak(t){if("speechSynthesis" in window){window.speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t);u.lang="hi-IN";window.speechSynthesis.speak(u);}}function toggleListen(){const SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){vstatus.innerText="Is browser me mic support nahi hai";return;}if(listening&&rec){rec.stop();return;}rec=new SR();rec.lang="hi-IN";rec.interimResults=false;rec.maxAlternatives=1;listening=true;micBtn.innerText="Stop";vstatus.innerText="Sun raha hoon...";rec.onresult=async e=>{const txt=e.results[0][0].transcript;vstatus.innerText="Suna: "+txt;const r=await fetch("/api/voice",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text:txt})});const j=await r.json();const msg=j.reply||"Done";vstatus.innerText=msg;speak(msg);load();};rec.onerror=ev=>{vstatus.innerText="Mic error: "+(ev.error||"retry");};rec.onend=()=>{listening=false;micBtn.innerText="Mic";};rec.start();}</script></body></html>"""
class H(http.server.BaseHTTPRequestHandler):
    def _j(self,o,c=200):
        b=json.dumps(o,ensure_ascii=False).encode()
        self.send_response(c);self.send_header("Content-Type","application/json");self.send_header("Content-Length",len(b));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.path=="/api/reels": return self._j(load_reels())
        if self.path.startswith("/media/"):
            p=os.path.normpath(os.path.join(ROOT,urllib.parse.unquote(self.path[7:])))
            if not p.startswith(ROOT) or not os.path.exists(p): self.send_response(404);return self.end_headers()
            d=open(p,"rb").read();self.send_response(200);self.send_header("Content-Type","video/mp4");self.send_header("Content-Length",len(d));self.end_headers();return self.wfile.write(d)
        tok="OK" if os.path.exists(os.path.join(ROOT,"token.json")) else "MISSING"
        h=HTML.replace("__CH__",CHANNEL_ID).replace("__TOK__",tok).encode()
        self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",len(h));self.end_headers();self.wfile.write(h)
    def do_POST(self):
        d=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or b"{}")
        items=load_reels()
        if self.path=="/api/add":
            rel=d.get("file","").strip(); src=os.path.join(ROOT,rel); out=f"media/archive/reel_{len(items)+1}_v1.mp4"
            if rel and os.path.exists(src): shutil.copy2(src,os.path.join(ROOT,out))
            else: out=rel
            items.append({"title":d.get("title") or f"Reel {len(items)+1}","version":"v1","file":out}); save_reels(items); return self._j({"ok":True})
        if self.path=="/api/regen":
            idx=int(d.get("idx",0)); style=d.get("style","Alt"); base=items[idx]
            ver=f"v{sum(1 for x in items if x.get('title')==base.get('title'))+1}"
            nf=base.get("file","")
            if nf and os.path.exists(os.path.join(ROOT,nf)):
                dst=f"media/archive/reel_{idx+1}_{ver}_{style.lower()}.mp4"
                shutil.copy2(os.path.join(ROOT,nf),os.path.join(ROOT,dst)); nf=dst
            items.append({"title":base.get("title"),"version":f"{ver}-{style}","file":nf}); save_reels(items); return self._j({"ok":True})
        if self.path=="/api/trim":
            idx=int(d.get("idx",0)); sec=int(d.get("seconds",15)); base=items[idx]
            src=os.path.join(ROOT,base.get("file",""))
            if not src or not os.path.exists(src): return self._j({"ok":False,"msg":"MP4 not found"})
            out=f"media/edits/trim_{idx+1}_{sec}s.mp4"
            r=subprocess.run(["ffmpeg","-y","-i",src,"-t",str(sec),"-c","copy",os.path.join(ROOT,out)],capture_output=True,text=True)
            if r.returncode!=0: return self._j({"ok":False,"msg":r.stderr[-200:]})
            items.append({"title":base.get("title")+f" ({sec}s)","version":"edit","file":out}); save_reels(items); return self._j({"ok":True,"msg":"Saved "+out})
        if self.path=="/api/voice":
            from voice_agent import run_voice
            return self._j(run_voice(d.get("text","")))
        self._j({"ok":False},404)
print("Open http://127.0.0.1:8787")
http.server.ThreadingHTTPServer(("127.0.0.1",8787),H).serve_forever()
