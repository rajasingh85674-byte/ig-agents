[app]
title = IG Agents
package.name = igagents
package.domain = org.example
source.dir = .
source.include_exts = py,json,md
source.exclude_dirs = tests,.github,docs,examples,data/exports
source.exclude_patterns = state.json,*.bak,*.pyc,*.mp4
version = 0.1
requirements = python3,kivy,openssl,certifi,filetype,pyjnius,requests
orientation = portrait
android.permissions = INTERNET,RECORD_AUDIO
android.archs = arm64-v8a
android.allow_backup = False
android.accept_sdk_license = True
p4a.branch = v2024.01.21
android.api = 33
android.minapi = 21
android.ndk = 25b

[buildozer]
log_level = 2
