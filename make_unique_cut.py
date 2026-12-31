import hashlib, json, random, subprocess, sys, time
from pathlib import Path

VIDEO = Path("/data/data/com.termux/files/home/storage/downloads/agent_final_real_edit.mp4")
DB = Path("uploaded_hashes.json")
KNOWN_DUPES = {
    "a69b9e6f0aec68d2b3fa611302fe970c9a3f69b98596c19e34e5146acddf92ae",  # HmUY8P3nvLc
}

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    if not VIDEO.exists():
        print("ERROR: video missing", VIDEO)
        sys.exit(1)

    seen = set(json.loads(DB.read_text(encoding="utf-8"))) if DB.exists() else set()
    blocked = seen | KNOWN_DUPES
    old_hash = sha256_file(VIDEO)

    tmp_out = VIDEO.with_name(f"unique_tmp_{int(time.time())}.mp4")
    freq = random.choice([420, 560, 680, 790, 920])
    tag = f"EP-{int(time.time())}-{random.randint(100,999)}"

    # Re-encode video & mix a subtle unique SFX tone so frame/audio bytes are genuinely new
    cmd = [
        "ffmpeg", "-y", "-i", str(VIDEO),
        "-f", "lavfi", "-i", f"sine=frequency={freq}:duration=0.35",
        "-filter_complex",
        f"[0:v]drawtext=text='{tag}':x=20:y=20:fontsize=20:fontcolor=white@0.65[v];"
        f"anullsrc=r=48000:cl=stereo:d=60[base];[1:0]adelay=400|400,volume=0.06[sfx];[base][sfx]amix=inputs=2:duration=first:normalize=0[a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        "-metadata", f"comment={tag}",
        str(tmp_out),
    ]
    rc = subprocess.call(cmd)
    if rc != 0 or not tmp_out.exists():
        print("ERROR: ffmpeg unique re-encode failed rc=", rc)
        sys.exit(1)

    new_hash = sha256_file(tmp_out)
    if new_hash in blocked or new_hash == old_hash:
        tmp_out.unlink(missing_ok=True)
        print("BLOCKED: still duplicate sha256", new_hash)
        sys.exit(2)

    tmp_out.replace(VIDEO)
    print(f"OK: old={old_hash[:12]}... -> NEW={new_hash} (tag={tag})")

if __name__ == "__main__":
    main()
