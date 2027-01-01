import subprocess
from pathlib import Path

def to_shorts_9x16(input_mp4: Path, output_mp4: Path):
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-i", str(input_mp4),
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        str(output_mp4),
    ]
    subprocess.run(cmd, check=True)
    return output_mp4
