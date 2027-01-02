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
