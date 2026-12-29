from pathlib import Path
import subprocess, sys

q = Path("pending_uploads.txt")
if not q.exists():
    print("No pending uploads.")
    sys.exit(0)

lines = [l.strip() for l in q.read_text(encoding="utf-8").splitlines() if l.strip()]
remaining = []

for path in lines:
    if not Path(path).exists():
        print(f"Skip missing: {path}")
        continue
    print(f"Uploading {path}...")
    rc = subprocess.call([sys.executable, "upload_yt.py", path])
    if rc == 0:
        print(f"Uploaded: {path}")
    else:
        print(f"Still blocked/failed (rc={rc}), keeping in queue: {path}")
        remaining.append(path)

q.write_text("\n".join(remaining) + ("\n" if remaining else ""), encoding="utf-8")
