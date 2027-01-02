#!/data/data/com.termux/files/usr/bin/bash
set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FRAMES="$ROOT/media/frames"
VIDEO="$ROOT/media/renders/latest_short.mp4"
MANIFEST="$ROOT/media/renders/latest_manifest.json"

if [ ! -f "$VIDEO" ]; then
    echo "ERROR: Latest video missing"
    exit 1
fi

if [ ! -f "$MANIFEST" ]; then
    echo "ERROR: Manifest missing"
    exit 1
fi

echo "Frames selected for cleanup:"
find "$FRAMES" -type f -not -name '.gitkeep'

echo
read -r -p "Type DELETE-REVIEWED-FRAMES: " CONFIRM
if [ "$CONFIRM" != "DELETE-REVIEWED-FRAMES" ]; then
    echo "Cleanup cancelled"
    exit 1
fi

find "$FRAMES" -type f -not -name '.gitkeep' -delete
echo "Frame cleanup completed"
