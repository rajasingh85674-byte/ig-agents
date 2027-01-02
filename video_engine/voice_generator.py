import asyncio, shutil, subprocess
from pathlib import Path

async def generate_edge_voice(text, output):
    import edge_tts
    communicate = edge_tts.Communicate(text, "en-US-GuyNeural")
    await communicate.save(str(output))

def generate_voice(text, output="media/audio/voice.mp3"):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    if shutil.which("espeak-ng"):
        wav = output.with_suffix(".wav")
        res = subprocess.run(["espeak-ng", "-w", str(wav), text], capture_output=True, text=True)
        if res.returncode == 0:
            print("VOICE_GENERATED")
            return str(wav)
    try:
        asyncio.run(generate_edge_voice(text, output))
        print("VOICE_GENERATED")
        return str(output)
    except Exception as exc:
        raise RuntimeError(f"VOICE_GENERATION_FAILED: {exc}") from exc
