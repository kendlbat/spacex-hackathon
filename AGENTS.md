# AGENTS.md

Guide for AI coding agents working in this repo.

## Context: Grok Build Hackathon Vienna

- **When:** Friday 18 December 2026, WU Library & Learning Center, Vienna. About 300 builders.
- **Timeline (CET):**
  - 12:00 build starts. Teams are locked from then on (solo or up to 4).
  - **18:00 build ends. This is a hard deadline: the demo must work before then.**
  - 18:00 to 19:30 judging, 19:30 to 20:30 winners and demos.
- **Theme:** AI agents that do real work end to end: business workflows, life sciences, biology, chemistry, engineering, Web3 and more.
- **Rule of thumb from the organizers:** "No pitch decks. No slideware. Just agents that work." A live, working demo beats anything else.
- **Credits:** handed out on-site for all Grok models, Grok Build, Grok Bot and Mazed. Use them freely.
- **Tracks (final list from the organizers on the day):**
  1. Build something cool.
  2. Build something that can see and talk (Mazed challenge: Percept-1).
  3. The best shared workspace for a team and its AI coding agents.
  4. Crypto.
- **Fit:** this repo (a web UI where several agents work together and talk to a human) is a natural base for track 3 and for track 1.

### Track setup

Secrets for the tracks live in the root `.env` (git-ignored; template in `.env.example`). Never commit or print them.

- **Track 2, Mazed Percept-1** (docs: https://percept.mazed.ai): a voice and vision model that joins a **LiveKit room over WebRTC**. It is not a plain REST chat API.
  - Needs `MAZED_API_KEY` (already in `.env`, $50 credit) plus a LiveKit project: `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`.
  - Python 3.10+ only: `pip install "livekit-plugins-mazed @ https://percept.mazed.ai/downloads/livekit_plugins_mazed-0.1.0-py3-none-any.whl"` (needs `livekit-agents~=1.8`).
  - Use it as `AgentSession(llm=mazed.realtime.RealtimeModel(voice="sophie"))`. Voices: `derek`, `sophie`. It sees the user's camera or screen share automatically. English only; tool calls time out after 55 s.
  - Run with `python agent.py dev`. Test UI: https://agents-playground.livekit.io
- **Data (any track):** Apify ($50, code `CURSORVIENNA2026`, redeem by 19 Dec) and Olostep (50k credits, promo `GRKOLO50K`). Put the tokens in `APIFY_TOKEN` and `OLOSTEP_API_KEY`.
- **Grok:** the harness uses the Grok Build CLI (`grok`), which runs on the Grok account's included credits. No xAI API key is needed.

## What we are building: Enkl

**Enkl** is the patient grandchild that is always there: it sees an older person's screen and camera and talks them through everyday digital tasks (pay a bill, look something up, read a letter, spot a scam, video call the family). Mazed Percept-1 sees and talks; Grok agents do background work. **The full plan, owners, contracts and demo script are in `workspace/BRIEF.md`. Read it first.**

Run it (each in its own terminal):

```bash
cd grok-orchestrator && PORT=3001 npm start          # agent harness (researcher)
cd workspace/site && node serve.mjs                   # demo bank and scam page, :8080
cd workspace/desktop && npm install && ./make-desktop-app.sh   # once: builds "Enkl Call.app", the Enkl window
open workspace/app/Enkl.app                           # Enkl app, :8090, opens the Enkl window (build once: workspace/app/make-mac-app.sh; every rebuild needs the Accessibility switch again)
cd workspace/voice && uv run python agent.py dev      # Enkl voice agent (Percept-1)
```

Enkl.app runs the app server as its own Mac app, so macOS asks **Enkl** (not a terminal or Claude) for Accessibility permission, which it needs to type and press keys. Allow it once in System Settings, Privacy & Security, Accessibility. Quit Enkl.app to stop the server. The Enkl window (Enkl Call.app) shares the whole screen by itself, with no Chrome picker; macOS asks "Enkl" once for screen, camera and microphone.

## What this repo is

A multi-agent harness for Grok: a web UI where you create several agents, message them, and watch them talk to each other. Each agent is a Grok Build CLI session (`grok`), so it runs on the Grok account's included credits.

| File | Purpose |
| --- | --- |
| `grok-orchestrator/server.js` | HTTP server, message routing, runs `grok` per agent turn |
| `grok-orchestrator/agentctl.mjs` | The command agents run to talk to the harness (`send`, `list`, `start`) |
| `grok-orchestrator/index.html` | The whole web UI (vanilla JS, no build step) |
| `grok-orchestrator/test.mjs` | Offline self-check with a fake `grok` |
| `grok-orchestrator/.env.example` | Optional harness settings. Copy to `grok-orchestrator/.env` |
| `.env.example` | Track secrets (Mazed, LiveKit, Apify, Olostep). Copy to `.env` |
| `workspace/` | Where the agents work (created on start, change with `AGENT_CWD`) |
| `brainrot.mjs` | Separate tool, not part of the harness: reports this laptop's AI coding-tool token usage to the team board |

## Commands

```bash
brew install --cask grok-build   # the `grok` CLI. NOT `brew install grok`: that is an unrelated regex tool
grok login                       # once
cd grok-orchestrator
npm start                        # http://localhost:3000
npm test                         # must print "ok"
```

Node 22.9 or later. No dependencies, no build step, no API key. Restart the server after changes to `server.js`; changes to `index.html` show on browser reload.

## Starting agents

- **Top-level agents** are created by the user in the web UI or with the HTTP API. They can start helpers.
- **Helper agents** are started by a top-level agent. They can message anyone, but they cannot start agents.

HTTP API (localhost only, JSON body required):

```bash
curl -s localhost:3000/api/agents -H 'content-type: application/json' \
  -d '{"name":"planner","system":"Split the task and delegate to helpers."}'
curl -s localhost:3000/api/send -H 'content-type: application/json' \
  -d '{"to":"planner","text":"Build a landing page for our demo."}'
```

An agent starts a helper with `node <path>/agentctl.mjs --token <its token> start <name> '<role>' '<first task>'`. Its instructions (`--rules`) contain the exact command.

**Helpers cannot start more agents.** This is enforced four ways; keep all of them:

1. A helper's instructions contain no `start` command (`rules()` in `server.js`).
2. `startHelper()` refuses when the calling token belongs to a helper.
3. The helper's instructions say it must NOT start, create or spawn other agents or subagents.
4. Helpers run with `grok --no-subagents`.

Each top-level agent can have at most 5 helpers (`cfg.maxHelpers`).

## How it works

- One incoming message = one headless turn: `grok -p "[from <sender>] <text>" --output-format json --rules <harness instructions>`. The first turn uses `--session-id <uuid>`, later turns `--resume <uuid>`.
- Agents talk only through `agentctl.mjs`, which POSTs to `/api/agentctl` with the agent's token. The token starts with the harness port and identifies the agent; nothing else in the request can claim a name.
- Permissions: `--permission-mode auto` (grok's reviewer approves or blocks each command) plus an allow rule for `Bash(node <path>/agentctl.mjs --token <token> *)`. Other modes break headless runs: the first command nobody can approve ends the whole turn. `GROK_ALLOW` adds rules.
- Messages queue per agent. An agent handles one at a time; agents run in parallel.
- Loop guards: `MAX_HOPS` (default 20) for agent-to-agent chains, `TURN_TIMEOUT_MIN` (default 15) per grok turn.
- Spending cap: `BUDGET_USD` (default $50), counted from `total_cost_usd` in grok's JSON result and saved in `grok-orchestrator/spend.json`. The Grok plan's own limit applies as well (`grok usage`).
- The browser gets live updates over Server-Sent Events (`/events`): an `init` snapshot, then `agents`, `log` and `budget` events.
- Agents and logs are in memory. A restart clears them; grok keeps the sessions (`grok sessions`).

## Rules for changes

- Keep it dependency-free unless a dependency saves real work. Prefer Node built-ins and plain browser APIs.
- A new agent command goes in `agentCall()` in `server.js`, in `rules()` so agents know about it, and in one case in `test.mjs`.
- Run `npm test` after every change to `server.js`.
- Do not remove the safety measures: binding to `127.0.0.1`, the Host header check, the JSON content-type check on POST, agent tokens, the narrow allow rule, the hop limit, the budget check, and the four helper guards.
- Never commit `.env` files or print secrets.
- Render untrusted text (model output, messages) with `textContent`, never `innerHTML`.
- Model names change often. Use `grok models` (the UI's model list) and do not hard-code new names.
- Time is short: ship the smallest thing that demos well and works before 18:00. Do not polish or refactor before that.

## Working as a team (two humans, several agents)

- **One owner per folder.** Agents edit only their own folder (see `workspace/BRIEF.md`). Shared root files (`AGENTS.md`, `.env.example`, `.gitignore`, `pyproject.toml`, `uv.lock`) change only when a human asks for it.
- **Agents commit, humans push.** An agent may `git add <its own folder>` and commit. It never uses `git add .`, `git push`, `git pull`, rebases or force-pushes.
- **Humans sync with `git pull --rebase && git push`**, small and every 20 to 30 minutes.
- **One agent per checkout.** Parallel agents on one laptop each get their own worktree (`grok -w=<name>`).
- **The contracts in `workspace/BRIEF.md` are fixed** (task files, `/open`, `/tasks`, the `task` attribute, `researcher` look-ups). Agree out loud before changing one, then update `BRIEF.md`.
- **Team updates go to Discord** with `./notify.sh "text"` (webhook in the root `.env`). Post when a part works, when something breaks, and before you change a contract.
- **Secrets travel outside git** (Signal or AirDrop). Both laptops use the same `MAZED_API_KEY` and LiveKit project.
- **Submission (blast 12:17):** https://cursoraustria.com/submit, one per team, by 18:00. Needs a **public** GitHub repo, plus a pitch video (2 min max) or a live demo.
  - Scoring: agent capability 30%, usefulness & impact 25%, use of Grok Build 15%, creativity 15%, demo & pitch 15%.
