import os, shutil, subprocess, sys

BASE = os.path.expanduser("~/ankit-studio-apk")
GREETING = "नमस्ते! स्टूडियो तैयार है। वीडियो बनाना है तो बोलो।"

def speak(text: str):
    tts_bin = shutil.which("termux-tts-speak")
    if tts_bin:
        subprocess.call([tts_bin, "-l", "hi-IN", text])
    else:
        print(f"[VOICE_OUT] {text}", flush=True)

def handle_command(cmd: str):
    c = (cmd or "").strip().lower()
    if any(k in c for k in ["video", "वीडियो", "build", "बिल्ड", "banao", "बनाओ"]):
        speak("ठीक है, नया बिल्ड शुरू कर रहा हूँ।")
        env = {**os.environ, "TMPDIR": os.path.join(os.environ.get("PREFIX", BASE), "tmp")}
        rc = subprocess.call(["python3", os.path.join(BASE, "build_new_release.py")], env=env)
        speak("बिल्ड पूरा हो गया।" if rc == 0 else "बिल्ड में एरर आया, लॉग देखो।")
        return rc
    speak("कमांड समझ नहीं आई। वीडियो बनाने के लिए 'वीडियो बनाओ' बोलो।")
    return 1

if __name__ == "__main__":
    speak(GREETING)
    if len(sys.argv) > 1:
        sys.exit(handle_command(" ".join(sys.argv[1:])))
