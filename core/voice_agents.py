import json
import os
import re
import time
import urllib.request
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, Any

@dataclass
class VoiceContext:
    dry_run: bool = False
    selected_id: str = "reel_01"
    editor_text: str = ""
    video_url: str = ""
    youtube_title: str = "Comedy Reel"
    last_plan: Dict[str, Any] = field(default_factory=dict)

class FiveAgentVoiceOrchestrator:
    """5-agent orchestrator with full live trace output for UI and JSONL log."""

    def __init__(self, controller: Any, log_fn: Callable[[str], None], dry_run: bool = False, trace_path: str = "agents_trace.jsonl"):
        self.c = controller
        self.log = log_fn
        self.ctx = VoiceContext(dry_run=dry_run)
        self.trace_file = Path(trace_path)

    def _emit(self, agent: str, stage: str, msg: str, status: str = "info") -> str:
        ts = time.strftime("%H:%M:%S")
        line = f"[{ts}] [{agent}] [{stage}] {msg}"
        try:
            self.log(line)
        except Exception:
            pass
        try:
            self.trace_file.parent.mkdir(parents=True, exist_ok=True)
            with self.trace_file.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": ts, "agent": agent, "stage": stage, "status": status, "msg": msg}, ensure_ascii=False) + "\n")
        except Exception:
            pass
        return line

    def hear_and_route(self, spoken_text: str, confirmed: bool = True) -> str:
        text = (spoken_text or "").strip()
        self._emit("Router Agent", "START", f"Input: {text or '<empty>'}", "running")
        if not text:
            return self._emit("Router Agent", "END", "Kuch sunai nahi diya.", "error")
        low = text.lower()

        if any(k in low for k in ["idea", "comedy", "script", "reel", "banao", "video"]):
            self._emit("Router Agent", "ROUTE", "Full pipeline -> Script -> Media -> Queue -> Export", "running")
            brief = self.script_agent(text)
            self.media_agent("animate")
            self.queue_agent("save_reels", payload=brief)
            self.queue_agent("approve")
            self.publish_agent("export", confirmed=True)
            if any(p in low for p in ["post", "publish", "upload", "instagram", "youtube", "live"]):
                res = self.publish_agent("publish_all", confirmed=confirmed)
                return self._emit("Router Agent", "DONE", res, "ok")
            return self._emit("Router Agent", "DONE", "Script, animation, approval aur export poore.", "ok")

        if "youtube" in low:
            return self.publish_agent("youtube", confirmed=confirmed)
        if "instagram" in low or "insta" in low:
            return self.publish_agent("instagram", confirmed=confirmed)
        if "publish" in low or "post" in low or "upload" in low:
            return self.publish_agent("publish_all", confirmed=confirmed)
        if "export" in low:
            return self.publish_agent("export", confirmed=True)

        self._emit("Router Agent", "ROUTE", "Fallback -> Script + Queue", "running")
        brief = self.script_agent(text)
        return self.queue_agent("save_reels", payload=brief)

    def script_agent(self, prompt: str) -> str:
        self._emit("Script Agent", "START", "Comedy reel JSON bana raha hai...", "running")
        clean = re.sub(r"\s+", " ", prompt).strip()
        data = {
            "id": self.ctx.selected_id,
            "mode": "voice_comedy_reel",
            "prompt": clean,
            "hook": f"Wait for it: {clean[:90]}",
            "status": "approved",
        }
        self.ctx.last_plan = data
        self.ctx.editor_text = json.dumps(data, ensure_ascii=False, indent=2)
        self._emit("Script Agent", "DONE", f"Hook ready: {data['hook']}", "ok")
        return self.ctx.editor_text

    def media_agent(self, action: str) -> str:
        self._emit("Media Agent", "START", f"Action={action}, id={self.ctx.selected_id}", "running")
        if hasattr(self.c, "animate"):
            res = self.c.animate(self.ctx.selected_id)
            return self._emit("Media Agent", "DONE", str(res), "ok")
        return self._emit("Media Agent", "DONE", f"{action} queued.", "ok")

    def queue_agent(self, action: str, payload: str = "") -> str:
        self._emit("Queue Agent", "START", f"Action={action}", "running")
        if action == "save_reels" and hasattr(self.c, "save_reels"):
            res = self.c.save_reels(payload or self.ctx.editor_text)
            return self._emit("Queue Agent", "DONE", str(res), "ok")
        if action == "approve" and hasattr(self.c, "decide"):
            res = self.c.decide(self.ctx.selected_id, "approved")
            return self._emit("Queue Agent", "DONE", str(res), "ok")
        return self._emit("Queue Agent", "DONE", f"{action} ok.", "ok")

    def _post_instagram(self) -> str:
        self._emit("IG Publisher", "START", "Graph API container check...", "running")
        ig_user = os.getenv("IG_USER_ID", "").strip()
        ig_token = os.getenv("IG_ACCESS_TOKEN", "").strip()
        url = self.ctx.video_url.strip()
        if not (ig_user and ig_token and url.startswith("https://")):
            return self._emit("IG Publisher", "SKIP", "Missing IG_USER_ID, IG_ACCESS_TOKEN, ya https video_url.", "warn")
        endpoint = f"https://graph.facebook.com/v21.0/{ig_user}/media"
        data = urllib.parse.urlencode({
            "media_type": "REELS",
            "video_url": url,
            "caption": self.ctx.last_plan.get("hook", self.ctx.youtube_title),
            "access_token": ig_token,
        }).encode()
        req = urllib.request.Request(endpoint, data=data, method="POST")
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode()[:200]
            return self._emit("IG Publisher", "DONE", f"Container created: {body}", "ok")

    def _post_youtube_stub(self) -> str:
        self._emit("YT Publisher", "START", "Checking YT_ACCESS_TOKEN...", "running")
        yt_token = os.getenv("YT_ACCESS_TOKEN", "").strip()
        if not yt_token:
            return self._emit("YT Publisher", "SKIP", "Missing YT_ACCESS_TOKEN.", "warn")
        return self._emit("YT Publisher", "DONE", "Token present; resumable upload hook ready.", "ok")

    def publish_agent(self, action: str, confirmed: bool = True) -> str:
        self._emit("Publisher Agent", "START", f"Action={action}, dry_run={self.ctx.dry_run}", "running")
        if action == "export" and hasattr(self.c, "export"):
            res = self.c.export()
            return self._emit("Publisher Agent", "DONE", str(res), "ok")
        if self.ctx.dry_run:
            return self._emit("Publisher Agent", "BLOCKED", "DRY RUN ON hai.", "warn")
        if not confirmed:
            return self._emit("Publisher Agent", "BLOCKED", "Confirmation required.", "warn")
        if action == "instagram":
            return self._post_instagram()
        if action == "youtube":
            return self._post_youtube_stub()
        if action == "publish_all":
            ig_res = self._post_instagram()
            yt_res = self._post_youtube_stub()
            c_res = self.c.publish(self.ctx.selected_id, self.ctx.video_url, False) if hasattr(self.c, "publish") else ""
            return self._emit("Publisher Agent", "DONE", f"{ig_res} | {yt_res} | {c_res}".strip(" |"), "ok")
        return self._emit("Publisher Agent", "DONE", "Ready.", "ok")
