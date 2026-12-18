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
- **Prizes:**
  - 1st place (SpaceXSI): EUR 1,500 for the best overall AI agent.
  - Mazed challenge: EUR 1,000 + EUR 500 Mazed credits for the best voice or video call agent powered by Mazed.
  - Imploa "Beyond the Terminal": EUR 1,000 for the best shared workspace where a team and their AI coding agents run a client project together, no terminal needed.
  - Crypto challenge (Crypto Club Vienna, Team1): EUR 500 for the best crypto project.
- **Fit:** this repo (a web UI where several agents work together and talk to a human) is a natural base for the Imploa challenge and for "best overall agent".

## What this repo is

A multi-agent harness for Grok: a web UI where you create several agents, message them, and watch them talk to each other.

| File | Purpose |
| --- | --- |
| `grok-orchestrator/server.js` | HTTP server, agent loop, message routing, xAI API client |
| `grok-orchestrator/index.html` | The whole web UI (vanilla JS, no build step) |
| `grok-orchestrator/test.mjs` | Offline self-check with a fake xAI API |
| `grok-orchestrator/.env.example` | Config template. Copy it to `grok-orchestrator/.env` |
| `brainrot.mjs` | Separate tool, not part of the harness: reports this laptop's AI coding-tool token usage to the team board |

## Commands

Run these inside `grok-orchestrator/`:

```bash
npm start   # http://localhost:3000, reads .env
npm test    # must print "ok"
```

Node 22.9 or later. No dependencies and no build step. Restart the server after changes to `server.js`; changes to `index.html` show on browser reload.

## How it works

- xAI **Responses API** (`POST {XAI_BASE_URL}/responses`), not the deprecated Chat Completions API.
- Each agent keeps its conversation on the xAI side through `previous_response_id` (`store: true`). The system prompt goes only on the first call.
- Tools are flat: `{ type: 'function', name, description, parameters }`. Results go back as `{ type: 'function_call_output', call_id, output }`, and `output` is a string.
- Agent tools: `send_message(to, message)` (`to` = agent name, `all` or `user`) and `list_agents()`.
- Messages queue per agent. An agent handles one at a time; agents run in parallel.
- Loop guards: `MAX_HOPS` (default 20) for agent-to-agent message chains, and 10 tool rounds per incoming message.
- The browser gets live updates over Server-Sent Events (`/events`): an `init` snapshot, then `agents` and `log` events.
- Spending cap: `BUDGET_USD` (default $50), checked in `callModel()` before every call. Cost comes from `usage.cost_in_usd_ticks` (1e-10 USD) and is saved in `grok-orchestrator/spend.json`.
- All other state is in memory. A restart clears it.

## Rules for changes

- Keep it dependency-free unless a dependency saves real work. Prefer Node built-ins and plain browser APIs.
- Add a new agent tool in three places: the `TOOLS` array, `execTool()` in `server.js`, and one case in `test.mjs`.
- Run `npm test` after every change to `server.js`.
- Do not remove the safety measures: binding to `127.0.0.1`, the Host header check, the JSON content-type check on POST, the hop limit, and the budget check.
- Never commit `.env` or put the API key in client code. The key stays on the server.
- Render untrusted text (model output, messages) with `textContent`, never `innerHTML`.
- Model names change often. Use the model list from `/api/models` and do not hard-code new names; the default comes from `GROK_MODEL`.
- Time is short: ship the smallest thing that demos well and works before 18:00. Do not polish or refactor before that.
