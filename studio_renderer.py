import textwrap
import os, shutil, subprocess, json
from ai_config import ROOT

OUT_DIR = os.path.join(ROOT, "media", "renders")
os.makedirs(OUT_DIR, exist_ok=True)

def _run(cmd, timeout=180):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

def make_voice_audio(text, out_wav):
    # Try edge-tts -> mp3 then convert, else espeak-ng/espeak, else silent safe wav
    edge = shutil.which("edge-tts")
    ffmpeg = shutil.which("ffmpeg")
    if edge and ffmpeg:
        mp3_tmp = out_wav + ".mp3"
        r = _run([edge, "--voice", "hi-IN-MadhurNeural", "--text", text, "--write-media", mp3_tmp], timeout=60)
        if r.returncode == 0 and os.path.exists(mp3_tmp) and os.path.getsize(mp3_tmp) > 0:
            r2 = _run([ffmpeg, "-y", "-i", mp3_tmp, "-ar", "44100", "-ac", "2", out_wav], timeout=60)
            if r2.returncode == 0 and os.path.exists(out_wav):
                return {"engine": "edge-tts", "file": out_wav}
    for bin_name in ("espeak-ng", "espeak"):
        b = shutil.which(bin_name)
        if b:
            r = _run([b, "-v", "hi", "-w", out_wav, text], timeout=40)
            if r.returncode == 0 and os.path.exists(out_wav) and os.path.getsize(out_wav) > 0:
                return {"engine": bin_name, "file": out_wav}
    if ffmpeg:
        r = _run([
            ffmpeg, "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
            "-t", "10", out_wav
        ], timeout=30)
        if r.returncode == 0 and os.path.exists(out_wav):
            return {"engine": "silent_fallback", "file": out_wav}
    return {"engine": "none", "file": None}

def make_animated_bg(out_mp4, seconds=10):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return None
    # Animated gradient/plasma-like motion via geq/hue on testsrc2 (no font dependency)
    vf = (
        "testsrc2=size=1080x1920:rate=30,"
        "hue=h='t*35':s=1.2,"
        "eq=contrast=1.08:brightness=0.02,"
        "format=yuv420p"
    )
    cmd = [
        ffmpeg, "-y", "-f", "lavfi", "-i", vf,
        "-t", str(seconds), "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "23", "-pix_fmt", "yuv420p", out_mp4
    ]
    r = _run(cmd, timeout=180)
    return out_mp4 if (r.returncode == 0 and os.path.exists(out_mp4)) else None


def make_caption_png(hook, punchline, out_png):
    try:
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        # Top hook banner + bottom punchline card
        d.rounded_rectangle([60, 220, 1020, 420], radius=32, fill=(18, 18, 28, 210))
        d.rounded_rectangle([60, 1460, 1020, 1700], radius=32, fill=(18, 18, 28, 220))
        font_paths = [
            "/system/fonts/NotoSansDevanagari-VF.ttf",
            "/system/fonts/NotoSansDevanagariUI-VF.ttf",
            "/system/fonts/NotoSerifDevanagari-VF.ttf",
        ]
        font = None
        for fp in font_paths:
            if os.path.exists(fp):
                try:
                    font = ImageFont.truetype(fp, 44)
                    break
                except Exception:
                    continue
        if font is None:
            font = ImageFont.load_default()
        hook_lines = textwrap.wrap(hook or "", width=28)[:2]
        punch_lines = textwrap.wrap(punchline or "", width=32)[:3]
        y_h = 250
        for line in hook_lines:
            d.text((95, y_h), line, fill=(255, 220, 90, 255), font=font)
            y_h += 62
        y_p = 1500
        for line in punch_lines:
            d.text((95, y_p), line, fill=(255, 255, 255, 255), font=font)
            y_p += 58
        img.save(out_png)
        return out_png
    except Exception:
        return None

def render_short_preview(topic="Chai time comedy", hook="चाय टाइम का असली ट्विस्ट!", punchline="ऑफिस का काम हो या कोडिंग, चाय के बिना कुछ नहीं!"):
    wav_path = os.path.join(OUT_DIR, "voice_preview.wav")
    bg_path = os.path.join(OUT_DIR, "bg_anim.mp4")
    cap_path = os.path.join(OUT_DIR, "caption.png")
    final_path = os.path.join(OUT_DIR, "short_preview_9x16.mp4")

    voice_info = make_voice_audio(f"{hook} {punchline}", wav_path)
    bg_ok = make_animated_bg(bg_path, seconds=12)
    cap_ok = make_caption_png(hook, punchline, cap_path)

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not bg_ok:
        return {"ok": False, "error": "ffmpeg_or_bg_missing", "voice": voice_info}

    has_wav = bool(voice_info.get("file") and os.path.exists(voice_info["file"]) and os.path.getsize(voice_info["file"]) > 0)

    if cap_ok and os.path.exists(cap_ok):
        cmd = [ffmpeg, "-y", "-stream_loop", "-1", "-i", bg_ok, "-i", cap_ok]
        if has_wav:
            cmd += ["-i", voice_info["file"]]
            fc = "[0:v][1:v]overlay=0:0:format=auto,scale=1080:1920[v];[2:a]apad=whole_dur=12[a]"
        else:
            cmd += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
            fc = "[0:v][1:v]overlay=0:0:format=auto,scale=1080:1920[v];[2:a]atrim=0:12[a]"
        cmd += [
            "-filter_complex", fc,
            "-map", "[v]", "-map", "[a]", "-t", "12",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", final_path
        ]
    else:
        cmd = [ffmpeg, "-y", "-stream_loop", "-1", "-i", bg_ok]
        if has_wav:
            cmd += ["-i", voice_info["file"], "-filter_complex", "[0:v]scale=1080:1920[v];[1:a]apad=whole_dur=12[a]"]
        else:
            cmd += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-filter_complex", "[0:v]scale=1080:1920[v];[1:a]atrim=0:12[a]"]
        cmd += ["-map", "[v]", "-map", "[a]", "-t", "12", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", final_path]

    r = _run(cmd, timeout=240)
    if r.returncode != 0 or not os.path.exists(final_path):
        return {"ok": False, "error": (r.stderr or "")[-300:], "voice": voice_info, "caption_png": cap_ok}

    qa = {"video": False, "audio": False, "duration": None}
    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        p_probe = _run([
            ffprobe, "-v", "error", "-show_entries", "stream=codec_type,width,height",
            "-show_entries", "format=duration", "-of", "json", final_path
        ], timeout=30)
        if p_probe.returncode == 0:
            info = json.loads(p_probe.stdout or "{}")
            streams = info.get("streams", [])
            qa["video"] = any(s.get("codec_type") == "video" for s in streams)
            qa["audio"] = any(s.get("codec_type") == "audio" for s in streams)
            qa["duration"] = info.get("format", {}).get("duration")
            qa["streams"] = streams

    return {
        "ok": qa["video"] and qa["audio"],
        "file": final_path,
        "caption_png": cap_ok,
        "size_bytes": os.path.getsize(final_path),
        "voice": voice_info,
        "qa": qa,
    }
