def parse_command(text: str) -> dict:
    raw = (text or "").strip()
    if not raw:
        return {"action": "unknown", "raw": ""}
    parts = raw.split(maxsplit=1)
    cmd = parts[0].lower()
    arg = parts[1].strip() if len(parts) > 1 else ""
    mapping = {
        "/start": "start",
        "/help": "help",
        "/create": "create",
        "/status": "status",
        "/jobs": "jobs",
        "/queue": "queue",
        "/approve": "approve",
        "/reject": "reject",
        "/cancel": "cancel",
        "/history": "history",
    }
    return {"action": mapping.get(cmd, "text_job"), "arg": arg, "raw": raw}
