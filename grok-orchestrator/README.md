# Grok Agents

Run several Grok agents at once from a web UI. Each agent is a Grok Build CLI session, so it uses your Grok account's included credits. Agents talk to each other (and to you) through a small command, `agentctl.mjs`.

## Setup

```bash
brew install --cask grok-build   # installs the `grok` command (NOT `brew install grok`, that is a different tool)
grok login                       # once, in a browser; or: grok login --device-code
npm start                        # http://localhost:3000
npm test                         # offline self-check with a fake grok
```

Needs Node 22.9 or later. No dependencies, no API key. Optional settings are in `.env.example`; copy it to `.env`.

## Starting agents

There are two kinds of agents:

- **Top-level agents** are created by you. They can start helpers.
- **Helper agents** are started by a top-level agent. They can message anyone, but they cannot start agents.

### Start a top-level agent

In the web UI, fill in **New agent** (name, model, role) and click **Create agent**. Leave the model empty for the account default. Then send it a message from the **Send** box or its own panel.

Scripts can use the HTTP API instead. It only answers on `localhost` and needs a JSON body:

```bash
curl -s localhost:3000/api/agents -H 'content-type: application/json' \
  -d '{"name":"planner","system":"Split the task and delegate to helpers."}'

curl -s localhost:3000/api/send -H 'content-type: application/json' \
  -d '{"to":"planner","text":"Build a landing page for our demo."}'
```

`model` is optional. `to` can be an agent name or `all`. The API always creates top-level agents.

### How an agent starts a helper

A top-level agent runs `node agentctl.mjs --token <its token> start <name> '<role>' '<first task>'`. The harness creates the helper with the parent's model, sends it the first task, and the helper reports back with `send`. The web UI shows "Helper of <parent>" on the helper's card.

### Helpers cannot start more agents

This is enforced four ways:

1. A helper's instructions contain no `start` command.
2. If a helper runs `start` anyway, the harness refuses: it knows from the token which agent is calling.
3. The helper's instructions say: you are a HELPER agent, you must NOT start, create or spawn other agents or subagents.
4. Helpers run with `grok --no-subagents`, so Grok's own subagents are off too.

Each top-level agent can have at most 5 helpers.

## How it works

- Each incoming message is one headless grok turn: `grok -p "[from <sender>] <text>" --output-format json`. The first turn creates the session with `--session-id`; later turns use `--resume`, so the agent remembers the conversation.
- The harness instructions go in with `--rules`, on top of Grok's own system prompt. They tell the agent its name, role and token, and how to use `agentctl.mjs`:
  - `send <to> '<message>'` where `to` is an agent name, `all` or `user`
  - `list`
  - `start <name> '<role>' '<task>'` (top-level agents only)
- Permissions: agents run with `--permission-mode auto`: grok's own reviewer approves or blocks each command, so nobody has to click. Their `agentctl` command always has an allow rule. Do not use `default`, `acceptEdits` or `dontAsk` here: a headless run cannot ask for approval, so the first unlisted command ends the whole turn. `GROK_ALLOW` adds allow rules, for example `GROK_ALLOW=Bash(npm *)`.
- Agents work in `../workspace` (change with `AGENT_CWD`).
- Messages queue per agent; each agent handles one at a time, agents run in parallel.
- Loop guard: an agent-to-agent chain stops after `MAX_HOPS` (default 20) messages. A grok turn is stopped after `TURN_TIMEOUT_MIN` (default 15) minutes.
- Pause stops the running grok process and holds the queue. Reset starts a new grok session. Stop all pauses everyone and clears queues.
- Spending cap: `BUDGET_USD` (default 50), counted from the `total_cost_usd` grok reports per turn and saved in `spend.json`. Your Grok plan's own limit applies as well; check it with `grok usage`.
- The server listens on 127.0.0.1 only. Agent tokens are random, so an agent cannot act as another agent.
- Agents and logs are in memory: restarting the server clears them. Grok keeps the sessions themselves (`grok sessions`).
