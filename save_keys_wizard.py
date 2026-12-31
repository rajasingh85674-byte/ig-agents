import getpass, json, subprocess
from pathlib import Path

CFG = Path("keys_config.json")
data = json.loads(CFG.read_text(errors="ignore") or "{}") if CFG.exists() else {}
data.setdefault("gemini_keys", [])
data.setdefault("youtube_oauth_client", "Desktop client 3")

fields = [
    ("gemini_keys", "Gemini API Key (list - enter to skip)", True),
    ("openrouter_api_key", "OpenRouter API Key", False),
    ("groq_api_key", "Groq API Key", False),
    ("huggingface_api_key", "Hugging Face Token", False),
    ("sambanova_api_key", "SambaNova API Key", False),
    ("cloudflare_api_token", "Cloudflare API Token", False),
    ("nvidia_nim_api_key", "NVIDIA NIM API Key", False),
    ("youtube_api_key", "YouTube Data API Key", False),
]

print("=== One-by-One API Key Saver ===")
for key, label, is_list in fields:
    cur = data.get(key, [] if is_list else "")
    status = f"{len(cur)} set" if is_list else ("SET" if str(cur).strip() else "EMPTY")
    val = getpass.getpass(f"[{status}] {label}: ").strip()
    if not val:
        continue
    if is_list:
        for k in [x.strip() for x in val.split(",") if x.strip()]:
            if k not in data["gemini_keys"]:
                data["gemini_keys"].append(k)
    else:
        data[key] = val
    CFG.write_text(json.dumps(data, indent=2) + "\n")
    subprocess.run(["chmod", "600", str(CFG)], check=True)
    print(f"Saved -> {key}")

print("\nFinal status:")
for k, v in data.items():
    if isinstance(v, list):
        print(f"  {k}: {len(v)} keys")
    else:
        print(f"  {k}: {'SET' if str(v).strip() else 'EMPTY'}")
