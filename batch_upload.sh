#!/data/data/com.termux/files/usr/bin/bash
set -e
PRIVACY="${1:-unlisted}"
LOG="upload_history.log"

for f in out/*.mp4; do
  [ -e "$f" ] || continue
  base=$(basename "$f" .mp4)
  if grep -q "^${base}|" "$LOG" 2>/dev/null; then
    echo "SKIP (already uploaded): $f"
    continue
  fi
  title="${base//_/ }"
  echo "UPLOADING: $f -> $title ($PRIVACY)"
  OUT=$(OAUTHLIB_INSECURE_TRANSPORT=1 python3 -u youtube_uploader.py "$f" "$title" "$PRIVACY")
  echo "$OUT"
  VID=$(echo "$OUT" | awk -F'UPLOADED_ID:[[:space:]]*' '/UPLOADED_ID:/{print $2}' | tr -d '[:space:]')
  if [ -n "$VID" ]; then
    echo "${base}|${VID}|${PRIVACY}|$(date -Iseconds)" >> "$LOG"
    echo "SAVED LINK: https://youtu.be/${VID}"
  fi
  sleep 8
done
