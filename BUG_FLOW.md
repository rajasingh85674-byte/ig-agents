# Bug flow: Loading... ke baad app crash

## 1. Build check
GitHub > Actions > apk: run green ho (last: "Add files via upload #5"). Artifact `igagents-debug-apk.zip` ke andar `igagents-0.1-arm64-v8a-debug.apk`.
Dekhein ki run naye `main.py` wale commit ka hai.

## 2. Install & test
1. Termux repo mein backup: `cp state.json MEMORY.md ~/`
2. Purana app uninstall. App ke andar ka data (queue, keys) mit jayega, Termux backup usse cover nahi karta.
3. Naya APK install, kholein, crash hone dein.

## 3. Error screen aaye
**Copy error** dabayein, text paste karein.

## 4. Screen na aaye (phone-only)
1. Developer options > **Take bug report** (crash ke turant baad).
2. Ban jaane par notification se Share/Save karke Downloads mein rakhein. Na mile to Files app mein "bugreport" search karein.
3. Termux:
```bash
pkg install unzip
termux-setup-storage
cd ~/ig-agents && bash scripts/extract_crash.sh
```
4. `~/crash.txt` padhein, phir uski lines bhejein.

## 5. Repo sync check
```bash
cd ~/ig-agents && git fetch && git ls-tree -r --name-only origin/main | grep -E "approval_queue|auto_pipeline|multi_publisher"
```
Teeno dikhein to pushed. Jo na dikhe, woh main par nahi hai.

## 6. Safety
- Keys, tokens ya poori bug report repo ya chat mein kabhi nahi.
- DRY_RUN default; live post sirf approval ke baad.
