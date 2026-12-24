# Termux runbook

## 1. Install (put final_verified.zip in Downloads)
```bash
pkg install -y python unzip termux-api nano
termux-setup-storage
mkdir -p ~/ig-agents && cd ~/ig-agents
Z=~/storage/downloads/final_verified.zip
if [ -f state.json ]; then
  cp state.json ~/state.json.bak; cp MEMORY.md ~/MEMORY.md.bak
  unzip -o $Z -x state.json
else
  unzip -o $Z
fi
python -m unittest discover -s tests -t . -v
```
Offline tests use fakes. Passing does not prove your credentials work.

## 2. Settings (kept outside the repo)
```bash
nano ~/.ig_env
```
Paste, then fill in your own values:
```bash
export OMNIROUTE_BASE_URL=""      # ends in /v1
export OMNIROUTE_API_KEY=""
export MODEL_PRIMARY=""
export MODEL_FAST=""
export LLM_FALLBACK_BASE_URL=""
export LLM_FALLBACK_API_KEY=""
export MODEL_FALLBACK=""
export VOICE_TTS="termux"
export VOICE_LANG="hinglish"
export IG_API_HOST="graph.instagram.com"   # Facebook Login: graph.facebook.com
export IG_USER_ID=""
export IG_ACCESS_TOKEN=""
```
Without OmniRoute, use LLM_BASE_URL and LLM_API_KEY instead of the OMNIROUTE pair.
```bash
chmod 600 ~/.ig_env && source ~/.ig_env && cd ~/ig-agents
```

## 3. Live checks (nothing is posted)
```bash
python -m core.live_check
python -m core.live_check --models
python -m core.live_check --tts
python -m core.live_check --instagram
```
Each line shows OK, WARN, SKIP or FAIL.

## 4. Pipeline with your own data
```bash
[ -f data/reels.json ] || cp data/reels.example.json data/reels.json
nano data/reels.json      # replace the examples with your real numbers
python -m agents.analytics_agent
python -m agents.planner_agent
python -m core.review_cli list
```
Then, with the id from the list:
```bash
ID=paste_id_here
python -m core.review_cli show $ID
python -m core.review_cli approve $ID
python -m agents.publisher_agent
python -m agents.instagram_publisher $ID      # dry run
```

## 5. Real publish (optional: this creates a public post)
Make the video yourself and host it at a public https link.
```bash
python -m agents.instagram_publisher $ID --publish --confirm $ID \
  --video-url "https://YOUR-HOST/reel.mp4"
```
If it fails after publishing started, check Instagram before doing anything else.

## 6. Free keys (quickest setup, replaces section 2)
- Groq: https://console.groq.com/keys
- Gemini: https://aistudio.google.com/apikey
```bash
cd ~/ig-agents && bash setup_env.sh && source ~/.ig_env
```

## 7. Put the project on GitHub (private)
```bash
pkg install -y git gh
gh auth login -s workflow
git config --global user.name "YOUR_NAME"
git config --global user.email "YOUR_GITHUB_EMAIL"
cd ~/ig-agents
git init -b main
git add .
git commit -m "Instagram agents"
gh repo create ig-agents --private --source=. --push
```
GitHub Actions runs offline tests and a dry run only. Run live checks in Termux.
