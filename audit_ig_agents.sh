#!/usr/bin/env bash
set -u
cd ~/ig-agents-check || exit 1
echo "================================"
echo " IG AGENTS PROJECT AUDIT"
echo "================================"
echo ""
echo "1. ROOT FILES"
for f in voice_brain.py index.html README.txt render_real_edit.py auth_yt.py; do
  [ -f "$f" ] && echo "[FOUND] $f" || echo "[MISSING] $f"
done
echo ""
echo "2. PIPELINE FILES"
for f in pipeline/bridge_server.py pipeline/agent_router.py pipeline/yt_upload_queue.py pipeline/upload_history.json pipeline/youtube_upload.py; do
  [ -f "$f" ] && echo "[FOUND] $f" || echo "[MISSING] $f"
done
echo ""
echo "3. ANDROID FILES"
for f in settings.gradle.kts build.gradle.kts gradle.properties app/build.gradle.kts gradlew app/src/main/AndroidManifest.xml app/src/main/java/com/ankit/studio/MainActivity.kt app/src/main/java/com/ankit/studio/PythonEngine.kt app/src/main/assets/voicebrain/index.html app/src/main/python/igbrain/__init__.py app/src/main/python/igbrain/android_api.py .github/workflows/android-build.yml; do
  [ -f "$f" ] && echo "[FOUND] $f" || echo "[MISSING] $f"
done
echo ""
echo "4. WORKSPACE / ARCHIVE / QUEUE"
find workspace/COMEDY_0002 -maxdepth 1 -type d 2>/dev/null || true
find pipeline/uploaded -maxdepth 1 -type f 2>/dev/null || true
find pipeline/queue -maxdepth 1 -type f 2>/dev/null || true
echo ""
echo "5. SERVERS & PYTHON"
for port in 8766 8767; do
  curl -s --max-time 2 "http://127.0.0.1:$port/" >/dev/null && echo "[HTTP RESPONDING] $port" || echo "[NO HTTP RESPONSE] $port"
done
python --version 2>/dev/null || true
echo ""
echo "6. SAFETY GREP"
grep -R -n -E 'MANUAL_ONLY|AUTO_PUBLISH|AGENT_PUBLISH|auto_publish_allowed|manual_confirmation' pipeline app/src/main/python/igbrain 2>/dev/null || true
