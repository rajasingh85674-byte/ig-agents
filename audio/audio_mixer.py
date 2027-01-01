from pathlib import Path

def build_mix_command(voice_wav: Path, bgm_wav: Path, out_m4a: Path) -> list[str]:
    return [
        "ffmpeg", "-y",
        "-i", str(voice_wav),
        "-i", str(bgm_wav),
        "-filter_complex",
        "[0:a]volume=1.0[voice];[1:a]volume=0.15[music];"
        "[voice][music]amix=inputs=2:duration=first:normalize=0,"
        "loudnorm=I=-16:TP=-1.5:LRA=11[out]",
        "-map", "[out]",
        "-c:a", "aac", "-b:a", "192k",
        str(out_m4a),
    ]

def build_vertical_render_command(visuals_mp4: Path, audio_m4a: Path, out_mp4: Path) -> list[str]:
    return [
        "ffmpeg", "-y",
        "-i", str(visuals_mp4),
        "-i", str(audio_m4a),
        "-map", "0:v:0", "-map", "1:a:0",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,"
               "pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-shortest",
        str(out_mp4),
    ]
