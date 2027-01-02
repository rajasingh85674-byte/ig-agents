import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

STORY_PATH = Path("media/renders/story.json")
FRAMES_DIR = Path("media/frames")
CAPTIONS_PATH = Path("media/captions/latest.srt")

PALETTES = {
    "CLASS REVEAL": ((14, 18, 30), (64, 140, 255), (255, 204, 72)),
    "GOLEM BUILD": ((28, 22, 18), (150, 128, 96), (235, 165, 65)),
    "DUNGEON FIGHT": ((24, 12, 18), (220, 65, 65), (255, 120, 50)),
    "FINAL REVEAL": ((12, 24, 28), (50, 225, 195), (170, 255, 235)),
}

def _fmt_srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h = ms // 3600000
    m = (ms % 3600000) // 60000
    s = (ms % 60000) // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"

def _draw_voxel_cube(draw: ImageDraw.ImageDraw, cx: int, cy: int, size: int, fill, shade, light):
    hs = size // 2
    q = max(4, size // 4)
    top = [(cx, cy - hs), (cx + hs, cy - q), (cx, cy + 2), (cx - hs, cy - q)]
    left = [(cx - hs, cy - q), (cx, cy + 2), (cx, cy + hs + q), (cx - hs, cy + hs)]
    right = [(cx, cy + 2), (cx + hs, cy - q), (cx + hs, cy + hs), (cx, cy + hs + q)]
    draw.polygon(top, fill=light)
    draw.polygon(left, fill=fill)
    draw.polygon(right, fill=shade)

def render_voxel_frames_and_captions(story_path: Path = STORY_PATH) -> tuple[Path, Path]:
    if not story_path.exists():
        raise FileNotFoundError(f"Missing story file: {story_path}")

    story = json.loads(story_path.read_text(encoding="utf-8"))
    fps = int(story.get("fps", 30))
    scenes = story.get("scenes", [])
    if not scenes:
        raise ValueError("story.json has no scenes")

    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    CAPTIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default()

    srt_entries = []
    cursor_s = 0.0
    frame_idx = 0

    for idx, scene in enumerate(scenes, start=1):
        name = scene.get("name", f"SCENE {idx}")
        duration = float(scene.get("duration", 4))
        narration = scene.get("narration", "")
        bg, main_c, accent_c = PALETTES.get(name, ((18, 20, 28), (90, 160, 240), (255, 210, 90)))
        shade_c = tuple(max(0, int(c * 0.6)) for c in main_c)
        light_c = tuple(min(255, int(c * 1.25)) for c in main_c)

        total_frames = max(1, int(round(duration * fps)))
        print(f"SCENE_START {idx}/{len(scenes)}: {name} ({total_frames} frames)", flush=True)

        for f in range(total_frames):
            t = f / total_frames
            # Render at 540x960 for speed in Termux, FFmpeg scales cleanly to 1080x1920
            img = Image.new("RGB", (540, 960), bg)
            draw = ImageDraw.Draw(img)

            bob = int(math.sin(t * math.pi * 2) * 9)
            base_y = 520 + bob
            for gx in range(-2, 3):
                for gy in range(-1, 2):
                    px = 270 + gx * 60 + gy * 20
                    py = base_y + gy * 35 + abs(gx) * 6
                    _draw_voxel_cube(draw, px, py, 48, main_c, shade_c, light_c)

            core_y = 430 - int(t * 45) + bob
            _draw_voxel_cube(draw, 270, core_y, 85, accent_c, shade_c, (255, 255, 220))

            draw.rectangle([35, 80, 505, 125], fill=(10, 12, 18))
            draw.text((50, 96), f"{story.get('title', 'RPG')} | {name}", fill=accent_c, font=font)

            draw.rectangle([35, 760, 505, 860], fill=(10, 12, 18))
            draw.text((50, 798), narration[:56], fill=(245, 245, 245), font=font)

            frame_idx += 1
            img.save(FRAMES_DIR / f"frame_{frame_idx:05d}.png", compress_level=1)

            if frame_idx % 60 == 0:
                print(f"FRAME_PROGRESS: {frame_idx}", flush=True)

        start_s = cursor_s
        end_s = cursor_s + duration
        srt_entries.append(
            f"{idx}\n{_fmt_srt_time(start_s)} --> {_fmt_srt_time(end_s)}\n{narration}\n"
        )
        cursor_s = end_s

    CAPTIONS_PATH.write_text("\n".join(srt_entries), encoding="utf-8")
    print(f"VOXEL_FRAMES_GENERATED: {frame_idx} frames -> {FRAMES_DIR}", flush=True)
    print(f"CAPTIONS_GENERATED: {CAPTIONS_PATH}", flush=True)
    return FRAMES_DIR, CAPTIONS_PATH

if __name__ == "__main__":
    render_voxel_frames_and_captions()
