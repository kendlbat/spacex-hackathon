# Setup: get Enkl running on your laptop

About 15 minutes. Secrets go only into the root `.env` (git-ignored). Never commit, paste in Discord, or put them in code.

## 1. Tools

```bash
brew install node uv                 # Node 22.9+, uv for Python
brew install --cask grok-build       # the grok CLI (NOT `brew install grok`, that is a different tool)
grok login                           # sign in with your Grok account
grok whoami                          # check it worked
```

Python 3.12 is installed by uv automatically.

## 2. Credentials

```bash
cp .env.example .env
```

Then fill in `.env`:

| Variable | Where to get it |
| --- | --- |
| `MAZED_API_KEY` | From the organizers' Mazed Percept-1 message (key starts with `mzd_`). Or ask the team lead over Signal: we share one key. |
| `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET` | **Easiest:** ask the team lead over Signal, so we use the same LiveKit project. **Own project:** sign up at https://cloud.livekit.io (free), create a project, then Settings → API Keys → Create key. The URL looks like `wss://<project>.livekit.cloud`. The secret is shown only once. |
| `DISCORD_WEBHOOK_URL` | Ask the team lead over Signal. (To make a new one: Discord channel → Edit Channel → Integrations → Webhooks → New Webhook → Copy URL.) |
| `APIFY_TOKEN` (optional) | https://console.apify.com → redeem code `CURSORVIENNA2026` (by 19 Dec) → Settings → API & Integrations → Personal API token. |
| `OLOSTEP_API_KEY` (optional) | https://www.olostep.com/dashboard → apply promo `GRKOLO50K` on the plans page → API keys. |
| `TEST_PHONE_NUMBER` (optional) | Only for phone tests, not needed for Enkl. |

Check without printing secrets:

```bash
grep -E '^[A-Z_]+=' .env | sed -E 's/=.+$/=<set>/'
```

## 3. Run it (four terminals, from the repo root)

```bash
cd grok-orchestrator && PORT=3001 npm start
```

```bash
cd workspace/site && node serve.mjs
```

```bash
cd workspace/app && node serve.mjs
```

```bash
cd workspace/voice && uv sync && uv run python agent.py dev
```

Then:

1. Open http://localhost:3001 and create an agent named `researcher` (role: see `workspace/BRIEF.md`).
2. Open http://localhost:8090, tap a task, allow microphone, camera and screen sharing.
3. Enkl greets you within a few seconds. If not, check that the `agent.py dev` terminal shows `registered worker`.

**Only one `agent.py dev` per LiveKit project should run at a time**, or calls land on a random laptop. Agree who runs it.

## 4. Team

- Plan, owners and contracts: `workspace/BRIEF.md`. Agent rules: `AGENTS.md`.
- Sync often: `git pull --rebase && git push`.
- Post updates: `./notify.sh "text"`.
