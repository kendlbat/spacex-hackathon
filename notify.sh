#!/bin/sh
# Post a team update to Discord: ./notify.sh "text". Needs DISCORD_WEBHOOK_URL in the root .env.
set -a; . "$(dirname "$0")/.env"; set +a
node -e 'fetch(process.env.DISCORD_WEBHOOK_URL,{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({content:process.argv[1]})}).then(r=>{if(!r.ok){console.error("discord:",r.status);process.exit(1)}})' "$1"
