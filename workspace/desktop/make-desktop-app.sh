#!/bin/sh
# Builds "Enkl Call.app": the Enkl window (Electron) that shares the screen by itself.
# Needs: npm install (in this folder). Enkl.app starts it automatically.
set -e
cd "$(dirname "$0")"
APP="Enkl Call.app"
rm -rf "$APP"
cp -R node_modules/electron/dist/Electron.app "$APP"
mkdir -p "$APP/Contents/Resources/app"
cp package.json main.js "$APP/Contents/Resources/app/"
P="$APP/Contents/Info.plist"
plutil -replace CFBundleName -string Enkl "$P"
plutil -replace CFBundleDisplayName -string Enkl "$P"
plutil -replace CFBundleIdentifier -string at.enkl.call "$P"
plutil -replace NSCameraUsageDescription -string "Enkl looks at the letters and bills you hold up." "$P"
plutil -replace NSMicrophoneUsageDescription -string "Enkl listens so you can talk to it." "$P"
plutil -replace NSScreenCaptureUsageDescription -string "Enkl sees your screen to guide you." "$P" 2>/dev/null || plutil -insert NSScreenCaptureUsageDescription -string "Enkl sees your screen to guide you." "$P"
codesign --force --deep --sign - "$APP" 2>/dev/null
echo "Built $(pwd)/$APP"
