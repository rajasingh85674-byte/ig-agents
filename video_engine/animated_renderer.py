import json
import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from .manifest_manager import write_manifest

def build_instagram_metadata(video_path: str, out_path: str, title: str = "AI Cartoon Short") -> dict:
    payload = {
        "video_path": str(video_path),
        "aspect_ratio": "9:16",
        "resolution": "1080x1920",
        "codec": "h264_aac",
        "fps": 30,
        "title": title,
        "caption": f"{title} #shorts #reels #animation",
        "publish_mode": "manual_staged",
        "manual_only": True,
        "auto_publish": False,
        "agent_publish": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2))
    return payload

def render_latest_short(
    source_video: str = "media/renders/short_preview_9x16.mp4",
    frames_pattern: str = "media/cartoon_frames/frame_%03d.png",
    audio_path: str = "media/edits/voice_trim_1_15s_44.mp4",
    out_video: str = "media/renders/latest_short.mp4",
    manifest_path: str = "media/renders/latest_manifest.json",
    meta_path: str = "media/renders/instagram_metadata.json",
    platform: str = "youtube",
) -> dict:
    out_p = Path(out_video)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    src_p = Path(source_video)

    if src_p.exists():
        shutil.copy2(src_p, out_p)
    elif shutil.which("ffmpeg"):
        cmd = [
            "ffmpeg", "-y", "-framerate", "15", "-i", frames_pattern,
            "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
            "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(out_p),
        ]
        subprocess.run(cmd, check=True)
    else:
        raise FileNotFoundError("No source video or ffmpeg available")

    if Path(audio_path).exists() and shutil.which("ffmpeg"):
        muxed = out_p.with_suffix(".mux.mp4")
        cmd_mux = [
            "ffmpeg", "-y", "-i", str(out_p), "-i", audio_path,
            "-map", "0:v:0", "-map", "1:a:0?", "-c:v", "copy", "-c:a", "aac", "-shortest",
            str(muxed),
        ]
        res = subprocess.run(cmd_mux, capture_output=True, text=True)
        if res.returncode == 0 and muxed.exists():
            muxed.replace(out_p)

    manifest = write_manifest(str(out_p), manifest_path, platform=platform)
    build_instagram_metadata(str(out_p), meta_path)
    return manifest
