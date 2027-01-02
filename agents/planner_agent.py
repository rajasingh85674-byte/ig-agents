def run(job: dict) -> dict:
    inp = job.get("input", {})
    topic = inp.get("topic", "Indian Village Comedy")
    duration = int(inp.get("duration", 30))
    scenes = int(inp.get("scenes", 4))
    language = inp.get("language", "Hindi")
    job["output"]["plan"] = {
        "topic": topic,
        "duration": duration,
        "scenes": scenes,
        "language": language,
        "hook": f"{topic} - Hook",
    }
    job["status"] = "PLANNED"
    job["next_agent"] = "video_generator"
    return job

def copied(a, b) -> bool:
    if not isinstance(a, dict) or not isinstance(b, dict):
        return a == b
    for k in ("title", "hook", "script", "caption", "text", "body"):
        if a.get(k) and b.get(k) and a.get(k) == b.get(k):
            return True
    return False

def parse(text: str) -> dict:
    if not text:
        return {}
    if isinstance(text, dict):
        return text
    s = str(text).strip()
    return {"raw": s, "summary": s[:200]}
