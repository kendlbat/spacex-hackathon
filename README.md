# Enkl

The patient grandchild that sees your screen and talks you through everyday digital tasks.

## The problem

Older people get stuck when banking, letters, and everyday errands move online. A wrong digit or a fake support page is easy to miss. Family is not always there, so a bill waits for the next visit, or help comes from the wrong person.

## What Enkl does

The senior opens the app and presses one big button. Enkl watches the screen and the camera and talks through one step at a time, in short sentences. Five tasks, each a playbook:

1. **Pay a bill.** Read a paper bill on the camera (recipient, IBAN, amount, reference), open the bank, and guide each field. The senior presses Confirm.
2. **Look something up.** Take the question, ask a background researcher, and read the answer slowly.
3. **Read a letter.** Explain who sent it, what they want, and any deadline.
4. **Is this a scam?** Look at the screen or the letter, name the warning signs, and say what to do.
5. **Video call the family.** Open the call link and help with camera and microphone.

Enkl can open the right website. It does not ask for passwords, PINs, or TANs, and it does not confirm a payment. The senior does that.

## How it works

Mazed Percept-1 joins a LiveKit room. It sees the screen share and the camera and talks in real time.

Task playbooks in `workspace/tasks` say what to watch for and what to say at each step.

A Grok agent named `researcher` runs in the `grok-orchestrator` harness and answers look-up questions in the background.

Grok Build agents built the project in one afternoon, working in parallel, one agent per folder (`app`, `voice`, `tasks`, `site`).

## Architecture

```
senior's browser
       |
       | mic, camera, screen share
       v
Enkl app :8090 ----------------------+
       |                             |
       | LiveKit                     | POST /open
       v                             v
voice agent (Percept-1)       demo sites :8080
       |                      bank, scam page, paper bill
       | reads playbooks
       v
workspace/tasks
       |
       | look-up
       v
grok-orchestrator :3001
       |
       v
researcher (grok CLI)
```

## How to run

Prerequisites:

- Node.js 22.9 or later
- uv and Python 3.12
- the `grok` CLI, already logged in (`grok login`)
- a Mazed API key and a LiveKit project

```bash
cp .env.example .env
```

Fill these in `.env`. Keep the file local.

- `MAZED_API_KEY`
- `LIVEKIT_URL`
- `LIVEKIT_API_KEY`
- `LIVEKIT_API_SECRET`

The same file also lists `APIFY_TOKEN`, `OLOSTEP_API_KEY`, `XAI_API_KEY`, `TEST_PHONE_NUMBER`, and `DISCORD_WEBHOOK_URL`. Leave them empty for this demo.

Run each command in its own terminal, from the repo root:

```bash
cd grok-orchestrator && PORT=3001 npm start          # agent harness (researcher)
cd workspace/site && node serve.mjs                   # demo bank and scam page, :8080
cd workspace/app && node serve.mjs                    # Enkl app, :8090
cd workspace/voice && uv run python agent.py dev      # Enkl voice agent (Percept-1)
```

In the harness UI at http://localhost:3001, start an agent named `researcher` before a look-up. Then open http://localhost:8090.

Demo pages: http://localhost:8080/bank, http://localhost:8080/scam, and a printable bill at http://localhost:8080/bill.html.

## Repo map

| Path | What it is |
| --- | --- |
| `workspace/app` | Senior app on :8090 (task cards, call, captions) |
| `workspace/voice` | Enkl voice agent (Percept-1 over LiveKit) |
| `workspace/tasks` | The five task playbooks |
| `workspace/site` | Fictional demo sites on :8080 |
| `workspace/BRIEF.md` | Product plan, owners, and contracts |
| `grok-orchestrator` | Agent harness; hosts `researcher` on :3001 |
| `.env.example` | Variable names to copy into `.env` |
| `AGENTS.md` | Notes for coding agents in this repo |

## Team and track

Grok Build Hackathon Vienna, 18 December 2026. Mazed track: build something that can see and talk.
