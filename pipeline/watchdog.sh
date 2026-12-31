#!/data/data/com.termux/files/usr/bin/sh
cd "$HOME/ankit-studio-apk" || exit 1
termux-wake-lock 2>/dev/null || true
while true; do
  if ! curl -sf http://127.0.0.1:8766/api/status >/dev/null 2>&1; then
    pkill -f bridge_server.py 2>/dev/null || true
    nohup python3 pipeline/bridge_server.py > pipeline/bridge.log 2>&1 &
  fi
  sleep 30
done
