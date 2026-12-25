# ig-agents: Project Note (25 Dec 2026)

Repo: rajasingh85674-byte/ig-agents

## Goal
Android app se Instagram aur YouTube ke liye animated video drafts banana. Live post sirf meri approval ke baad. Dry run default.

## Jo files bani hain
- `.github/workflows/apk.yml`: ubuntu-22.04, Python 3.11, build-log hamesha upload
- `buildozer.spec`: API 33, NDK 25b, p4a v2024.01.21
- `main.py`: UI, approval, dry run, BOOT_ERROR screen, crash.log
- `agents/`: analytics, planner, animator (stub), publisher (export), instagram_publisher
- `core/`: llm_client, store, review_cli (approval), voice_status, live_check

## Files status (meri jaankari; Claude ne nahi dekhi)
`core/approval_queue.py`, `agents/auto_pipeline_agent.py`, `agents/multi_publisher.py` taiyaar batayi gayi hain. main branch mein hain ya nahi, verify karein (teeno naam dikhne chahiye):
```bash
cd ~/ig-agents && git fetch && git ls-tree -r --name-only origin/main | grep -E "approval_queue|auto_pipeline|multi_publisher"
```

## Pending
- Instagram Graph API publisher ka code hai, real live test baaki
- YouTube Data API publishing
- Asli video rendering (animator stub hai)
- Kivy `main.py` mein basic approval UI hai; nayi 3 files se jodna baaki
- Dry run default hi rahe

## Problem: Loading... ke baad app band
Status: **asli wajah abhi pata nahi**. APK build successful hai (meri report).

Pehle check:
1. GitHub par nayi `main.py` aur `buildozer.spec` commit hui?
2. Uske baad naya build bana, purana app uninstall karke nayi APK install ki?
3. Error screen dikhi to "Copy error" karke bhejein.

Build-log sirf build ki error batata hai, phone par hone wala crash nahi. App ka private `crash.log` bina root ke Termux se nahi padh sakte.

Screen na dikhe to (phone-only, adb ke bina):
1. Developer options ON karein, app kholkar crash hone dein.
2. Turant Developer options > **Take bug report**. Ban jaane par zip ko Downloads mein save karein.
3. Termux mein sirf kaam ki lines nikaalein:

```bash
pkg install unzip
termux-setup-storage
cd ~/storage/downloads
unzip -p bugreport-*.zip 'bugreport-*.txt' | grep -E " python *:|FATAL EXCEPTION|AndroidRuntime|Fatal signal|igagents" | tail -60 > ~/crash.txt
cat ~/crash.txt
```
Poori bug report kisi ko na bhejein (usmein phone ka private data hota hai). `crash.txt` mein bhi key/token dikhe to hata dein.

## Agle steps
1. Crash log se wajah pakadna aur fix karna.
2. App stable hone par approval UI behtar karna.
3. Phir video provider chunna, aur YouTube publisher (dry run + approval ke saath).

## Safety
- API keys/tokens repo, zip ya chat mein kabhi nahi.
- `state.json` aur `MEMORY.md` ka backup rakhein. App uninstall karne se app ke andar ka data mit jata hai.
- Har live post se pehle approval aur confirm.
