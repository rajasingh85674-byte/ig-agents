import json, subprocess
from pathlib import Path
from video_engine.manifest_manager import write_manifest, verify_manifest
from video_engine.script_generator import generate_script

ROOT = Path("media")
FRAMES = ROOT / "frames"
AUDIO = ROOT / "audio"
RENDERS = ROOT / "renders"
OUTPUT = RENDERS / "latest_short.mp4"
MANIFEST = RENDERS / "latest_manifest.json"
CAPTIONS = ROOT / "captions" / "latest.srt"

MANUAL_ONLY = True
AUTO_PUBLISH = False
AGENT_PUBLISH = False

def run_command(command):
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr)
    return result

def create_directories():
    for path in [FRAMES, AUDIO, RENDERS, CAPTIONS.parent]:
        path.mkdir(parents=True, exist_ok=True)

def validate_security():
    if not MANUAL_ONLY:
        raise RuntimeError("MANUAL_ONLY_REQUIRED")
    if AUTO_PUBLISH:
        raise RuntimeError("AUTO_PUBLISH_FORBIDDEN")
    if AGENT_PUBLISH:
        raise RuntimeError("AGENT_PUBLISH_FORBIDDEN")

def validate_video():
    result = run_command([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,codec_name",
        "-of", "json", str(OUTPUT),
    ])
    stream = json.loads(result.stdout)["streams"][0]
    if stream["width"] != 1080: raise RuntimeError("INVALID_WIDTH")
    if stream["height"] != 1920: raise RuntimeError("INVALID_HEIGHT")
    if stream["codec_name"] != "h264": raise RuntimeError("INVALID_VIDEO_CODEC")
    if stream["r_frame_rate"] != "30/1": raise RuntimeError("INVALID_FPS")

def render_video(source_video, audio, captions):
    vf = (
        f"scale=1080:1920:force_original_aspect_ratio=decrease,"
        f"pad=1080:1920:(ow-iw)/2:(oh-ih)/2,subtitles={captions}"
    )
    run_command([
        "ffmpeg", "-y", "-i", str(source_video), "-i", str(audio),
        "-vf", vf, "-r", "30", "-c:v", "libx264", "-preset", "medium",
        "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-af", "loudnorm", "-shortest", "-movflags", "+faststart", str(OUTPUT),
    ])
    return OUTPUT

def build_manifest():
    return write_manifest(str(OUTPUT), str(MANIFEST), platform="youtube")

def verify_final_video():
    valid, message = verify_manifest(str(OUTPUT), str(MANIFEST))
    if not valid:
        raise RuntimeError(message)
    validate_video()
    print("VIDEO_VERIFIED\nSHA256:", message)
    return True

def run_pipeline(source_video, audio, captions):
    validate_security()
    create_directories()
    generate_script()
    render_video(source_video, audio, captions)
    validate_video()
    manifest = build_manifest()
    print("RENDER_COMPLETE\n" + json.dumps(manifest, indent=2))
    return verify_final_video()

if __name__ == "__main__":
    print("VIDEO PIPELINE MODULE READY", MANUAL_ONLY, AUTO_PUBLISH, AGENT_PUBLISH)
