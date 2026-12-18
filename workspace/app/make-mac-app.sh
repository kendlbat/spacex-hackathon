#!/bin/sh
# Builds Enkl.app: a small Mac app that runs the Enkl app server (serve.mjs).
# macOS then asks for Accessibility permission for "Enkl" (needed to type and press keys).
# Quit Enkl.app to stop the server. Log: /tmp/enkl-app.log
set -e
cd "$(dirname "$0")"
NODE="$(command -v node)"
DIR="$(pwd)"
cat > /tmp/enkl-app.applescript <<APPLESCRIPT
property pid : ""
on run
  set pid to do shell script "cd '$DIR' && '$NODE' serve.mjs > /tmp/enkl-app.log 2>&1 & echo \$!"
  display notification "Enkl is running" with title "Enkl"
end run
on quit
  if pid is not "" then do shell script "kill " & pid & " || true"
  continue quit
end quit
APPLESCRIPT
rm -rf Enkl.app
osacompile -s -o Enkl.app /tmp/enkl-app.applescript
echo "Built $DIR/Enkl.app"
