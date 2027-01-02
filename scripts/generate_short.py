import subprocess
from pathlib import Path
from video_engine.script_generator import generate_script
from video_engine.voxel_renderer import render_voxel_frames_and_captions, FRAMES_DIR, CAPTIONS_PATH
from video_engine.voice_generator import generate_voice
from video_engine.video_pipeline import (
    validate_security,
    create_directories,
    validate_video,
    build_manifest,
    verify_final_video,
    run_command,
    OUTPUT,
)
from video_engine.animated_renderer import build_instagram_metadata

def main():
    validate_security()
    create_directories()

    story = generate_script()
    render_voxel_frames_and_captions()

    narration_full = " ".join(s.get("narration", "") for s in story.get("scenes", []))
    audio_path = generate_voice(narration_full, output="media/audio/voice.mp3")

    has_subtitles = "subtitles" in run_command(["ffmpeg", "-hide_banner", "-filters"]).stdout
    vf_parts = [
        "scale=1080:1920:force_original_aspect_ratio=decrease",
        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
        "format=yuv420p",
    ]
    if has_subtitles and CAPTIONS_PATH.exists():
        vf_parts.append(f"subtitles={CAPTIONS_PATH}")

    run_command([
        "ffmpeg", "-y",
        "-framerate", "30",
        "-i", str(FRAMES_DIR / "frame_%05d.png"),
        "-i", str(audio_path),
        "-vf", ",".join(vf_parts),
        "-r", "30",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-af", "loudnorm",
        "-shortest",
        "-movflags", "+faststart",
        str(OUTPUT),
    ])

    validate_video()
    manifest = build_manifest()
    build_instagram_metadata(str(OUTPUT), "media/renders/instagram_metadata.json", title=story["title"])
    verify_final_video()
    print("MANIFEST_SHA256:", manifest["sha256"])
    print("NO_AUTO_UPLOAD: MANUAL_ONLY=True, AUTO_PUBLISH=False, AGENT_PUBLISH=False")

if __name__ == "__main__":
    main()
