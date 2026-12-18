#!/bin/sh
# Builds Enkl.app: a small Mac app that runs the Enkl app server (serve.mjs) and
# presses keys for it, so macOS asks for Accessibility permission for "Enkl".
# Quit Enkl.app to stop the server. Log: /tmp/enkl-app.log
set -e
cd "$(dirname "$0")"
sed -e "s|__DIR__|$(pwd)|" -e "s|__NODE__|$(command -v node)|" enkl.applescript > /tmp/enkl-app.applescript
rm -rf Enkl.app
osacompile -s -o Enkl.app /tmp/enkl-app.applescript
# A fixed app ID, so macOS keeps the Accessibility permission for Enkl.
plutil -replace CFBundleIdentifier -string at.enkl.app Enkl.app/Contents/Info.plist
plutil -replace NSAppleEventsUsageDescription -string "Enkl presses keys to help you." Enkl.app/Contents/Info.plist
# No Dock icon: the Enkl window is the one app people see.
plutil -replace LSUIElement -bool true Enkl.app/Contents/Info.plist
codesign --force --sign - --identifier at.enkl.app Enkl.app
echo "Built $(pwd)/Enkl.app"
