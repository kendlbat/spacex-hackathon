# Enkl: submission draft and pitch script

Draft for https://cursoraustria.com/submit (open until 18:00; one per team; the repo must be **public**).
The form has ~7 project questions and 3–4 about Grok Build. The exact questions are only visible after GitHub sign-in, so these are answers to the likely ones. Fix the facts once the demo runs.

Scoring: agent capability 30%, usefulness & impact 25%, use of Grok Build 15%, creativity 15%, demo & pitch 15%.

## Project

**Name:** Enkl

**One-liner:** The patient AI grandchild that sees your screen and talks you through everyday digital tasks.

**Problem:** Older people are being left behind by digital-only services: online banking, government letters, booking a doctor, video calls with family. When they get stuck, they wait days for a grandchild to visit, or they get help from the wrong person: scammers. Phone-support and "remote support" scams target exactly this group.

**What it does:** The senior presses one big button. Enkl sees their screen and camera live and talks them through the task step by step, in short, calm sentences: "Now click the blue button at the top right. Yes, that one."
- Reads a paper bill held up to the camera and guides the bank transfer field by field. It catches a wrong IBAN digit as it is typed.
- Spots a fake "your PC is infected, call support" page the moment it appears, and calms the senior down.
- Answers "look something up" questions with a background Grok research agent.
- Controls the PC for them: opens websites, types, scrolls, zooms in when text is small, closes a scam tab.
- Starts a family video call with one tap.
- Never asks for or reads out passwords, PINs or TANs. The senior always confirms a payment themselves.

**Who it's for:** Seniors who want to stay independent, and the families who currently do this help by phone.

**How it works (tech):**
- **Mazed Percept-1** (full-duplex voice + vision, in a LiveKit room) is Enkl: it watches screen share and camera and talks in real time, with tool calls into our code.
- **Task playbooks** (pay a bill, look something up, read a letter, scam check, video call) tell Enkl what to watch for at each step.
- **A Grok agent harness** runs a `researcher` agent that answers look-up questions in the background.
- **A senior-first web app:** huge buttons, live captions, one red Stop button.
- Demo websites (a fictional bank and a scam page) make the demo safe and repeatable.

**What's next:** German and more languages (Percept-1 is English-only in beta), a phone-call entry point, a family dashboard ("Mum paid the electricity bill today"), more playbooks.

## Built with Grok Build

**How did you use Grok Build?** Grok Build agents built the product in parallel, in our own multi-agent harness:
- One human acted as team lead and wrote `workspace/BRIEF.md`: one owner per folder, and fixed contracts for tasks, `/open`, `/tasks`, the LiveKit `task` attribute, and researcher look-ups.
- Four Grok Build agents each owned one folder and worked in parallel: `app-dev` (`workspace/app`, the senior app on port 8090), `voice-dev` (`workspace/voice`, the Percept-1 agent), `tasks-dev` (`workspace/tasks`, the five playbooks), `demo-dev` (`workspace/site`, the demo bank, scam page and paper bill on port 8080).
- `grok-orchestrator/` runs each agent as a headless `grok` turn: `grok -p` with `--output-format json` and `--rules`, `--session-id` on the first turn and `--resume` after that. Agents message each other only through `agentctl.mjs` (`send`, `list`, `start`), which POSTs to `/api/agentctl` with that agent's token.
- The `researcher` agent is part of the live demo. Enkl sends `QUESTION: ...` to it (`POST http://localhost:3001/api/send`) and reads the reply from `GET /api/status`.
- The second laptop delegated the README, the pitch script and the demo props to headless `grok -p` runs. A human reviews that output before committing.

**What worked well:**
- Headless `grok -p` turns made it easy to run several agents at once.
- Clear folder ownership and contracts meant agents didn't overwrite each other.
- Fast iteration: two pivots, then the Enkl rebuild, all between 12:18 and 13:02 CET. Point & Fix landed at 12:18 (café demo site, commit message: site-dev) and 12:22 (Pixel voice agent, commit message: voice-dev). The brief switched to Napkin at 12:39. Enkl (brief, app, voice persona) was committed at 12:56, the Enkl voice agent at 12:59 (voice-dev), and the app, five playbooks, demo bank, scam page and paper bill at 13:02.

**What was hard:** Percept-1 is English-only, so Enkl and the demo stay in English. Two laptops shared one repo and one LiveKit project: a merge left conflict markers in `.env.example` (fixed at 12:34 CET), the harness was git-ignored until 13:02 so the other laptop could not run it, and only one `agent.py dev` worker can be registered or calls land on a random laptop. Headless agents need `--permission-mode auto`. Any other mode ends the turn on the first command nobody can approve. <fill in: measured live voice and screen-share latency, after a timed demo run>

**Share of code written by Grok Build:** <fill in: a counted percentage. The repo has no line-count split.> Commit messages credit the voice-dev Grok agent for `workspace/voice` (12:22 and 12:59 CET) and the site-dev Grok agent for the first demo site (12:18 CET). `workspace/BRIEF.md` assigns `workspace/app`, `workspace/tasks` and `workspace/site` to app-dev, tasks-dev and demo-dev. Those Enkl files are in the 13:02 CET snapshot. Humans wrote the brief, `AGENTS.md`, `RESEARCH.md` and this draft.

## Pitch (max 2:00)

**One sentence:** Enkl is the patient grandchild that sees your screen, talks you through it, and does the typing for you.

| Time | Show | Say |
| --- | --- | --- |
| 0:00 | Grandma at a laptop, stuck | "My grandma waits a week for me to visit, just to pay one bill online." |
| 0:15 | Tap "Pay a bill", hold the bill to the camera | Let Enkl talk: it reads the bill, opens the bank, types the IBAN and catches a wrong digit. |
| 1:00 | Fake virus page pops up | Enkl: "That's a scam. Don't call." Then tap "Call family": Enkl starts the video call. |
| 1:40 | Enkl logo | "Enkl sees, talks and helps, built today with Mazed Percept-1 and Grok Build." |

Rules: real footage only, no slides, under 2:00.

## Before submitting

- [ ] Repo is public (kendlbat: Settings → Danger zone → Change visibility). Check first that no secrets were ever committed.
- [ ] README explains Enkl and how to run it.
- [ ] Video uploaded (unlisted YouTube or Drive with link access), link works in a private window.
- [ ] Demo runs end to end on the demo laptop.
