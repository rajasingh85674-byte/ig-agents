#!/usr/bin/env bash
# Asks for your keys and writes ~/.ig_env (outside the repo). Enter = skip.
f="$HOME/.ig_env"
[ -f "$f" ] && cp "$f" "$f.bak"
ask() { read -r -s -p "$1: " REPLY; echo; REPLY="${REPLY//[[:space:]]/}"; }
put() { printf 'export %s=%q\n' "$1" "$2" >> "$f.new"; }
umask 077
: > "$f.new"
ask "Groq API key"; put LLM_API_KEY "$REPLY"
ask "Gemini API key"; put LLM_FALLBACK_API_KEY "$REPLY"
ask "Instagram token (optional)"; put IG_ACCESS_TOKEN "$REPLY"
ask "Instagram user id (optional)"; put IG_USER_ID "$REPLY"
put LLM_BASE_URL "https://api.groq.com/openai/v1"
put MODEL_PRIMARY "openai/gpt-oss-120b"
put MODEL_FAST "openai/gpt-oss-20b"
put LLM_FALLBACK_BASE_URL "https://generativelanguage.googleapis.com/v1beta/openai"
put MODEL_FALLBACK "gemini-3.7-flash"
put VOICE_TTS termux
put VOICE_LANG hinglish
put IG_API_HOST graph.instagram.com
mv "$f.new" "$f"
echo "Saved $f. Now run: source ~/.ig_env"
