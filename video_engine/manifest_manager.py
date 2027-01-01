import hashlib, json, os
from datetime import datetime, timezone
from pathlib import Path

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def write_manifest(video_path: str, manifest_path: str, platform: str = "youtube") -> dict:
    p = Path(video_path)
    if not p.exists():
        raise FileNotFoundError(f"Video missing: {p}")
    data = {
        "file_path": str(p),
        "sha256": sha256_file(p),
        "size_bytes": p.stat().st_size,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "platform": platform,
    }
    m = Path(manifest_path)
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(json.dumps(data, indent=2))
    return data

def verify_manifest(video_path: str, manifest_path: str) -> tuple[bool, str]:
    m = Path(manifest_path)
    p = Path(video_path)
    if not m.exists():
        return False, "UPLOAD BLOCKED: manifest missing"
    if not p.exists():
        return False, "UPLOAD BLOCKED: video file missing"
    data = json.loads(m.read_text())
    if p.stat().st_size != data.get("size_bytes"):
        return False, "UPLOAD BLOCKED: size mismatch"
    if sha256_file(p) != data.get("sha256"):
        return False, "UPLOAD BLOCKED: SHA256 MISMATCH"
    return True, "VERIFIED"
