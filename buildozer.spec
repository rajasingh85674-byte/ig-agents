[app]
title = IG Agents
package.name = igagents
package.domain = org.example
source.dir = .
source.include_exts = py,json
source.exclude_dirs = tests,data,.github
source.exclude_patterns = state.json
version = 0.1
requirements = python3,kivy,openssl,certifi,filetype,pyjnius
orientation = portrait
android.permissions = INTERNET
android.archs = arm64-v8a
android.allow_backup = False
android.accept_sdk_license = True

[buildozer]
log_level = 2
