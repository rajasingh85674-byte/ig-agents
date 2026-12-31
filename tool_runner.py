import json, os, time
from pathlib import Path

BASE = Path(__file__).resolve().parent
reg_path = BASE / "tools_registry.json"
bus_path = BASE / "swarm_bus.jsonl"

reg = json.loads(reg_path.read_text())
disabled = set(reg.get("visual_gen", {}).get("disabled_providers", []))
providers = reg.get("visual_gen", {}).get("providers", {})

shots = sorted((BASE / "shots_clips").glob("shot_*.mp4"))
voices = list((BASE / "assets_audio" / "voice").glob("*"))
sfx = list((BASE / "assets_audio" / "sfx").glob("*"))

report = {
    "ts": int(time.time()),
    "event": "tool_runner_check",
    "disabled_providers": sorted(disabled),
    "providers_ready": {k: v.get("mode") for k, v in providers.items() if k not in disabled},
    "shots_count": len(shots),
    "voice_count": len(voices),
    "sfx_count": len(sfx),
    "renderer_entry": reg.get("renderer", {}).get("entry", "render_real_edit.py"),
    "youtube_requires_force_quota": reg.get("upload", {}).get("youtube_requires_force_quota", True),
}

with bus_path.open("a", encoding="utf-8") as f:
    f.write(json.dumps(report) + "\n")

print(json.dumps(report, indent=2))
