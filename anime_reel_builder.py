import os, shutil, subprocess, uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
EXPORTS = BASE / "data" / "exports"
ASSETS = BASE / "assets" / "anime"  # यहाँ अपनी एनिमी इमेज/क्लिप्स रखें

def _make_voice(text: str, out_wav: Path) -> bool:
    if shutil.which("termux-tts-speak"):
        # Termux API हो तो voice फ़ाइल/प्लेबैक के लिए; फ़ाइल जनरेट न हो तो fallback नीचे है
        pass
    if shutil.which("espeak-ng"):
        subprocess.run(["espeak-ng", "-s", "165", "-p", "65", "-w", str(out_wav), text], check=False)
        return out_wav.exists() and out_wav.stat().st_size > 0
    if shutil.which("espeak"):
        subprocess.run(["espeak", "-s", "165", "-p", "65", "-w", str(out_wav), text], check=False)
        return out_wav.exists() and out_wav.stat().st_size > 0
    return False

def build_anime_mp4(lines: list[str], title: str = "Chai time") -> Path:
    reel_id = uuid.uuid4().hex[:8]
    out_dir = EXPORTS / reel_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = out_dir / f"{reel_id}.mp4"

    imgs = sorted([p for p in ASSETS.glob("*") if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}]) if ASSETS.exists() else []
    voice_text = " ".join(lines) if lines else title
    wav_path = out_dir / "voice.wav"
    has_voice = _make_voice(voice_text, wav_path)

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg नहीं मिला। Termux में: pkg install ffmpeg")

    if imgs:
        # पहले उपलब्ध इमेज को 9:16 स्केल करके लूप करें (बेसिक एनिमी सीन)
        img = imgs[0]
        cmd = [
            ffmpeg, "-y",
            "-loop", "1", "-i", str(img),
        ]
        if has_voice:
            cmd += ["-i", str(wav_path), "-shortest"]
        else:
            cmd += ["-t", "8"]
        cmd += [
            "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "26",
        ]
        if has_voice:
            cmd += ["-c:a", "aac", "-b:a", "128k"]
        cmd += [str(out_mp4)]
        subprocess.run(cmd, check=True)
    else:
        # इमेज न हो तो कम से कम वैध 9:16 टेस्ट MP4 बना दें ताकि पाइपलाइन रुके नहीं
        cmd = [
            ffmpeg, "-y",
            "-f", "lavfi", "-i", "color=c=0x14142b:s=1080x1920:d=8",
            "-vf", "format=yuv420p",
            "-c:v", "libx264", "-preset", "ultrafast",
            str(out_mp4),
        ]
        subprocess.run(cmd, check=True)
    return out_mp4
