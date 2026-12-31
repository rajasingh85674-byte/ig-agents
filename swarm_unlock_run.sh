#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
ENC="$HOME/ankit-studio-apk/.env.swarm.enc"
read -s -p "Vault Passphrase: " SWARM_PASS && echo
DECRYPTED="$(printf '%s' "$SWARM_PASS" | openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -pass stdin -in "$ENC" 2>/dev/null)" || {
  unset SWARM_PASS
  echo "Vault unlock failed: wrong passphrase or corrupted vault." >&2
  exit 1
}
unset SWARM_PASS
set -a
source <(printf '%s\n' "$DECRYPTED")
set +a
unset DECRYPTED
python3 -u "$HOME/ankit-studio-apk/swarm_commander.py"
