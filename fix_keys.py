import json
from pathlib import Path

p = Path("keys_config.json")
data = json.loads(p.read_text()) if p.exists() else {}
keys = [k.strip() for k in data.get("gemini_keys", []) if k and not k.startswith("GEMINI_K")]
data["gemini_keys"] = keys
p.write_text(json.dumps(data, indent=2))
print("Remaining real keys:", len(keys))
