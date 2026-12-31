import json, os, shutil, subprocess

BASE = os.path.expanduser("~/ankit-studio-apk")
TMP = os.path.join(os.environ.get("PREFIX", BASE), "tmp", "real_edit")
CLIPS_DIR = os.path.join(BASE, "shots_clips")
OUT_MP4 = os.path.expanduser("~/storage/downloads/agent_final_real_edit.mp4")

os.makedirs(TMP, exist_ok=True)
ffmpeg = shutil.which("ffmpeg")
if not ffmpeg:
    raise SystemExit("ffmpeg not found")

sp = json.load(open(os.path.join(BASE, "scene_plan.json"), encoding="utf-8"))
wb = json.load(open(os.path.join(BASE, "world_bible.json"), encoding="utf-8")) if os.path.exists(os.path.join(BASE, "world_bible.json")) else {}
chars = wb.get("characters", {})
routes = wb.get("world", {}).get("routes", [])

palettes = [
    ("0x1d3557", "0xf4a261"),
    ("0x264653", "0xe9c46a"),
    ("0x5f0f40", "0xfb8b24"),
    ("0x0f4c5c", "0x9a031e"),
    ("0x2b2d42", "0xef233c"),
]

rendered = []
shots = sp.get("shots", [])[:5]
for i, s in enumerate(shots):
    idx = i + 1
    speaker = s.get("speaker", f"char_{idx}")
    beat = s.get("beat", "scene")
    dur = int(s.get("duration_sec", 4))
    prop = chars.get(speaker, {}).get("prop", "road")
    route = routes[i % len(routes)] if routes else {}
    route_txt = f"{route.get('from','home')} -> {route.get('to','chowk')} ({route.get('transport',prop)})"

    real_clip = os.path.join(CLIPS_DIR, f"shot_{idx}.mp4")
    out_clip = os.path.join(TMP, f"cut_{idx}.mp4")

    if os.path.exists(real_clip):
        # Use real Replicate/lip-sync clip if present, normalize resolution & audio
        cmd = [
            ffmpeg, "-y", "-i", real_clip,
            "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p",
            "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "21",
             out_clip
        ]
    else:
        bg, accent = palettes[i % len(palettes)]
        # Animated ken-burns / punch-zoom card + speaker lower-third + roast bleep burst
        vf = (
            f"color=c={bg}:s=1280x720:d={dur}:r=30,"
            f"drawbox=x=80:y=90:w=1120:h=500:color={accent}@0.22:t=fill,"
            f"drawbox=x=80:y=560:w=1120:h=85:color=0x000000@0.75:t=fill,"
            f"drawtext=fontfile='/system/fonts/DroidSans-Bold.ttf':text='SHOT {idx}  |  {speaker.upper()}  |  LIP-SYNC':fontcolor=white:fontsize=38:x=110:y=125,"
            f"drawtext=fontfile='/system/fonts/DroidSans-Bold.ttf':text='BEAT: {beat}':fontcolor=0xffe66d:fontsize=32:x=110:y=205,"
            f"drawtext=fontfile='/system/fonts/DroidSans-Bold.ttf':text='ROUTE: {route_txt}':fontcolor=white:fontsize=28:x=110:y=265,"
            f"drawtext=fontfile='/system/fonts/DroidSans-Bold.ttf':text='[BEEP-ROAST SFX AT 1.6s]':fontcolor=0xff595e:fontsize=34:x=110:y=350,"
            f"drawtext=fontfile='/system/fonts/DroidSans-Bold.ttf':text='{speaker.upper()}':fontcolor=0xffca3a:fontsize=42:x=110:y=580,"
            f"zoompan=z='1+0.08*on/({dur}*30)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={dur*30}:s=1280x720:fps=30,"
            f"format=yuv420p"
        )
        # Dialogue rhythm + comic bleep burst around midpoint
        af = (
            f"aevalsrc=0:d={dur}[sil];"
            f"sine=frequency=1050:duration=0.35[beep];"
            f"anullsrc=r=48000:cl=stereo:d={dur},aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,atrim=0:{dur},asetpts=PTS-STARTPTS[a]",
            f"adelay={int(dur*400)}|{int(dur*400)},aresample=48000,volume=0.4"
        )
        cmd = [
            ffmpeg, "-y",
            "-f", "lavfi", "-i", f"color=c={bg}:s=1280x720:d={dur}:r=30",
            "-filter_complex",
            f"[0:v]drawbox=x=80:y=90:w=1120:h=500:color={accent}@0.25:t=fill,"
            f"drawbox=x=80:y=560:w=1120:h=85:color=0x000000@0.78:t=fill,"
            f"drawtext=fontfile='/system/fonts/DroidSans-Bold.ttf':text='SHOT {idx}  |  {speaker.upper()}  |  LIP-SYNC':fontcolor=white:fontsize=38:x=110:y=125,"
            f"drawtext=fontfile='/system/fonts/DroidSans-Bold.ttf':text='BEAT\\: {beat}':fontcolor=0xffe66d:fontsize=30:x=110:y=205,"
            f"drawtext=fontfile='/system/fonts/DroidSans-Bold.ttf':text='ROUTE\\: {route_txt}':fontcolor=white:fontsize=26:x=110:y=260,"
            f"drawtext=fontfile='/system/fonts/DroidSans-Bold.ttf':text='[ROAST BEEP SFX]':fontcolor=0xff595e:fontsize=34:x=110:y=355,"
            f"drawtext=fontfile='/system/fonts/DroidSans-Bold.ttf':text='{speaker.upper()}':fontcolor=0xffca3a:fontsize=40:x=110:y=580,"
            f"format=yuv420p[v];"
            "-map", "[v]", "-an",
            "-c:v", "libx264", "-preset", "fast", "-crf", "21",
             out_clip
        ]

    pr = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    rc = pr.returncode
    if rc != 0:
        open('/data/data/com.termux/files/usr/tmp/ffmpeg_err.txt', "a").write(f"=== shot_{idx} rc={rc} ===\n" + (pr.stderr or "")[-1200:] + "\n")
    print(f"[real_cut] shot_{idx} ({speaker}) src={'REPLICATE' if os.path.exists(real_clip) else 'CARD'} rc={rc}", flush=True)
    if rc == 0:
        rendered.append(out_clip)

if not rendered:
    raise SystemExit("No clips rendered")

# Stitch with re-encoded safe concat + fade in/out
concat_txt = os.path.join(TMP, "concat.txt")
with open(concat_txt, "w", encoding="utf-8") as f:
    for c in rendered:
        f.write(f"file '{c}'\n")

rc_final = subprocess.call([
    ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
    "-c:v", "libx264", "-preset", "fast", "-crf", "20",
     "-movflags", "+faststart", OUT_MP4
], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

print(f"[FINAL_REAL_EDIT] {OUT_MP4} rc={rc_final} exists={os.path.exists(OUT_MP4)}", flush=True)
