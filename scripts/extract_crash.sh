#!/usr/bin/env bash
# Usage: bash scripts/extract_crash.sh [bugreport.zip]  -> ~/crash.txt
zip="$1"
[ -n "$zip" ] || zip=$(ls -t "$HOME"/storage/downloads/*bugreport*.zip 2>/dev/null | head -1)
[ -f "$zip" ] || { echo "Bug report zip nahi mila. Path dein: bash $0 /path/file.zip"; exit 1; }
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
unzip -q -o "$zip" -d "$tmp" || exit 1
# some phones (MIUI) put a second zip inside
find "$tmp" -name '*.zip' | while read -r z; do unzip -q -o "$z" -d "$z.d"; done
umask 077
find "$tmp" -name '*bugreport*.txt' -exec cat {} + |
  grep -aE " python *:|FATAL EXCEPTION|AndroidRuntime|Fatal signal|igagents" |
  tail -80 |
  sed -E 's/(gsk_|AIza|IGAA|EAA|ghp_|github_pat_)[A-Za-z0-9_-]{8,}/***/g; s/Bearer [^ "]+/Bearer ***/g' > "$HOME/crash.txt"
[ -s "$HOME/crash.txt" ] || { echo "Koi matching line nahi mili."; exit 1; }
echo "Saved $HOME/crash.txt ($(wc -l < "$HOME/crash.txt") lines). Bhejne se pehle padh lein."
