# Enkl: submission draft and pitch script

Draft for https://cursoraustria.com/submit (open until 18:00; one per team; the repo must be **public**).
The form has ~7 project questions and 3–4 about Grok Build. The exact questions are only visible after GitHub sign-in, so these are answers to the likely ones. Fix the facts once the demo runs.

Scoring: agent capability 30%, usefulness & impact 25%, use of Grok Build 15%, creativity 15%, demo & pitch 15%.

## Project

**Name:** Enkl

**One-liner:** The patient AI grandchild that sees your screen and talks you through everyday digital tasks.

**Problem:** Older people are being left behind by digital-only services: online banking, government letters, booking a doctor, video calls with family. When they get stuck, they wait days for a grandchild to visit, or they get help from the wrong person: scammers. Phone-support and "remote support" scams target exactly this group.

**What it does:** "Enkl suggests. You decide." The senior taps a big tile; Enkl sees the screen and the camera and talks in short, calm sentences. Enkl never clicks or types by itself: every action is a big card with "Yes, please" / "No, thanks", and only Yes runs a fixed, tested flow in the app.
- **Read a letter.** Hold it to the camera; Enkl reads who it is from, what it wants, dates and amounts. If the screen is shared, Enkl switches to the camera itself (`look_at`).
- **Pay a bill.** Enkl reads the paper bill, then offers a card with recipient, IBAN and amount. Yes fills the demo-bank transfer and stops on the check page (about 4 s). The senior types the TAN and presses Confirm.
- **Is this a scam?** "This looks like a trick. Nothing bad has happened." plus a card *Close this page?* Yes closes the tab.
- **Call family.** Up to five names from Settings. One tap: Google Contacts, search, Start video call (about 5 s). Enkl says goodbye and ends its call.
- **Ask a question.** A background Grok researcher agent answers; Enkl reads it back.
- **Train trips.** "How do I get to Graz?" gives a card *Show trains to Graz Hbf?* that opens ÖBB Scotty from the saved home station.
- **Bigger phone text.** The phone is held to the camera; Enkl talks the senior through it. No computer actions at all.
- Safety: the app refuses to press payment or delete buttons and to type 4 to 8 digit codes (403). Calm words only: no "danger", "virus", "hacked".

**Who it's for:** Seniors who want to stay independent, and the families who currently do this help by phone.

**How it works (tech):**
- **Mazed Percept-1** (full-duplex voice + vision, in a LiveKit room) is Enkl: it watches screen share and camera and talks in real time.
- **Offers over LiveKit RPC:** the agent sends `enkl.offer` (a card), the app answers `enkl.tapped` with Yes/No and what happened, so Enkl always reports the real result. Fixed flows: `/flow/transfer`, `/flow/call`, `/flow/close-tab`, `/open`.
- **Task playbooks** (`workspace/tasks`) tell Enkl what to say per tile.
- **A Grok agent harness** runs a `researcher` agent that answers look-up questions in the background.
- **A senior-first web app:** huge buttons, live captions, one red Stop button. The header mark is a cursor in an open hand (`workspace/brand/`).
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

**Share of code written by Grok Build:** About 27% by a git count: 2,879 of the 10,637 lines added today (text files only, no images, video, fonts or lockfiles) are in commits whose message credits a Grok Build agent. The Grok harness agents also wrote the README drafts, the test sheet, the pitch script and the video overlays. Commit messages credit the voice-dev Grok agent for `workspace/voice` (12:22 and 12:59 CET) and the site-dev Grok agent for the first demo site (12:18 CET). `workspace/BRIEF.md` assigns `workspace/app`, `workspace/tasks` and `workspace/site` to app-dev, tasks-dev and demo-dev. Those Enkl files are in the 13:02 CET snapshot. Humans wrote the brief, `AGENTS.md`, `RESEARCH.md` and this draft.

## Pitch (max 2:00)

**One sentence:** Enkl is the patient grandchild that sees your screen, talks you through it, and runs the bill and the family call for you.

| Time | Show | Say |
| --- | --- | --- |
| 0:00 | Grandma at a laptop, stuck | "My grandma waits a week for me to visit, just to pay one bill online." |
| 0:15 | Tap "Read a letter", hold a letter to the camera | Enkl reads it out in plain words. |
| 0:35 | Tap "Pay a bill", hold the bill up | Enkl reads it; the card shows recipient, IBAN, amount. Tap **Yes, please**: the demo bank fills and stops on the check page. She types the TAN herself. |
| 1:10 | Fake virus page | Enkl: "This looks like a trick. Nothing bad has happened." Card *Close this page?* Yes. Then "Call family", tap a name: Google Meet opens, Enkl says goodbye. |
| 1:45 | Enkl logo | "Enkl suggests. You decide. Built today with Mazed Percept-1 and Grok Build." |

Rules: real footage only, no slides, under 2:00.

## Before submitting

- [x] Repo is public: https://github.com/kendlbat/spacex-hackathon (since 16:23 CET). History scanned 15:15 and 16:21 CET: no secrets in any commit.
- [x] README explains Enkl and how to run it.
- [ ] Video uploaded (unlisted YouTube or Drive with link access), link works in a private window.
- [ ] Demo runs end to end on the demo laptop.
