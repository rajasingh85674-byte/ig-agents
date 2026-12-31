import json, os, time, urllib.request
from pathlib import Path

BASE = Path.cwd()
DIRECTIVE = BASE / "ceo_directive.json"
OUT_DIR = BASE / "shots_clips"
OUT_DIR.mkdir(exist_ok=True)

token = os.environ.get("REPLICATE_API_TOKEN", "").strip()
if not token:
    raise SystemExit("ERROR: REPLICATE_API_TOKEN set nahi hai (sirf replicate allowed hai).")

plan = json.loads(DIRECTIVE.read_text(encoding="utf-8")).get("momentum_plan", [])
model_version = os.environ.get("REPLICATE_VIDEO_VERSION", "").strip()
if not model_version:
    raise SystemExit("ERROR: REPLICATE_VIDEO_VERSION set karo (apna active video model version).")

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
}

for item in plan[:5]:
    idx = item["shot"]
    out_file = OUT_DIR / f"shot_{idx}.mp4"
    prompt = (
        f"Hindi comedy cartoon scene, character {item['speaker']}, "
        f"camera {item['camera']}, motion {item['momentum']}, "
        f"chai stall setting, expressive animation, no solid text card."
    )
    body = json.dumps({"version": model_version, "input": {"prompt": prompt}}).encode("utf-8")
    req = urllib.request.Request("https://api.replicate.com/v1/predictions", data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        pred = json.loads(r.read().decode("utf-8"))

    pred_url = pred["urls"]["get"]
    for _ in range(90):
        time.sleep(3)
        greq = urllib.request.Request(pred_url, headers=headers)
        with urllib.request.urlopen(greq, timeout=60) as gr:
            pred = json.loads(gr.read().decode("utf-8"))
        if pred["status"] in ("succeeded", "failed", "canceled"):
            break

    if pred["status"] != "succeeded":
        raise SystemExit(f"ERROR: shot_{idx} failed: {pred.get('error')}")

    output = pred.get("output")
    video_url = output[0] if isinstance(output, list) else output
    urllib.request.urlretrieve(video_url, out_file)
    print(f"SAVED: {out_file} ({out_file.stat().st_size} bytes)")
