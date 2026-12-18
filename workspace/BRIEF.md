# Enkl: team brief

Grok Build Hackathon Vienna, Mazed track ("build something that can see and talk").
Build ends **18:00 today**. Every part must work alone by **15:00**; 15:00 to 17:00 is joint testing and the demo; 17:00 to 18:00 pitch video and submission.

## The product

**Enkl** (from "Enkel", grandchild) is the patient grandchild that is always there. It helps older people with everyday digital tasks.

- The senior opens the Enkl app and presses one big button. Enkl **sees their screen** (screen share) and **their camera** (e.g. a paper bill held up), and **talks them through the task** step by step: "Now click the big blue button at the top right. Yes, that one."
- It watches what they do and **catches mistakes and scams as they happen**: "Stop, this page is not your bank. Close it."
- **Predefined tasks** (big cards in the app): pay a bill, look something up, read a letter, is this a scam?, video call the family. Each task is a playbook Enkl follows.
- **Light remote access:** Enkl can open the right website on the senior's PC for them. It never types passwords, PINs or TANs and never confirms a payment: the senior always does that themselves.

Why Mazed: everything above is live vision plus voice in one model (Percept-1). No chatbot that needs screenshots uploaded can do this.
Why Grok: the `researcher` Grok agent answers "look something up" questions in the background, and Grok Build built all of this.

## Demo script (3 minutes, all on this laptop)

1. Senior opens http://localhost:8090, taps **"Pay a bill"**. Enkl greets them, asks them to hold the paper bill up to the camera, reads IBAN, amount and reference out loud.
2. Enkl opens the demo bank (http://localhost:8080/bank) on the PC and guides the transfer field by field, correcting a wrong digit in the IBAN live. The senior confirms the payment themselves.
3. A fake "Your PC is infected, call this number" page pops up. Enkl spots it immediately and calms them down: "That is a scam. Don't call. Close the tab."
4. "Enkl, when does the pharmacy on Mariahilfer Straße close?" Enkl asks the researcher and answers a few seconds later.

## Folders and owners (all inside `workspace/`)

| Folder | Owner | What |
| --- | --- | --- |
| `app/` | `app-dev` | The senior's app on :8090: big buttons, task cards, call, captions |
| `voice/` | `voice-dev` | Enkl, the Percept-1 agent (Python, LiveKit) |
| `tasks/` | `tasks-dev` | The predefined task playbooks (Markdown) |
| `site/` | `demo-dev` | Fictional demo websites for the live demo on :8080 (bank, scam page) |
| `props/` | Max | Demo props: paper letter, scam text message for the phone (`sms-scam.png`) |

Runtime Grok agent in the harness (http://localhost:3001): **`researcher`**, answers look-up questions.

Rules for agents: edit only your own folder, never anything outside `workspace/`, never run git (the team lead commits), no secrets in code, logs or messages, stop every server you start. Report to `user` with send when your part works, saying what you checked.

## Fixed contracts (change only after both humans agree, then update this file)

- **Tasks:** `tasks/<id>.md`. First line `# <Title>`, second line `> <one sentence for the task card>`, then `## Goal`, `## Steps` (numbered, each: what the senior should see on screen and what to say), `## Safety`. Ids: `pay-bill`, `look-up`, `read-letter`, `scam-check`, `video-call`, `phone-text-size` (phone tasks: ids start with `phone-`; the voice agent gives them no computer tools).
- **App to Enkl:** the app joins the LiveKit room with participant attribute `task` = the task id (or empty for "just help me"). Enkl reads it when the session starts.
- **Enkl opens a website:** `POST http://localhost:8090/open` with JSON `{"url": "https://..."}`. The app server opens it in the default browser (`open` on macOS). Only `http(s)` URLs; it answers `{"ok": true}`.
- **Enkl controls the PC:** `POST http://localhost:8090/control` with `{"action": "enter|tab|escape|backspace|scroll_down|scroll_up|zoom_in|zoom_out|zoom_reset|close_tab|go_back|reload"}` or `{"action": "type", "text": "..."}` (4 to 8 digit codes are refused: PINs and TANs are typed by the senior). macOS: Enkl.app presses the keys itself (the server queues them in ~/Library/Application Support/Enkl), so allow "Enkl" in Accessibility. `POST /meeting` creates and opens a new Jitsi family call and returns its `url`. All POSTs need `content-type: application/json` and Host `localhost:8090`.
- **Look-up:** Enkl sends `POST http://localhost:3001/api/send {"to":"researcher","text":"QUESTION: ..."}` and reads the answer from `GET http://localhost:3001/api/status` (`recent`, messages from `researcher`).
- **Task list:** `GET http://localhost:8090/tasks` returns `[{"id","title","summary"}]` read from `../tasks/*.md`.

## 1. `app/` (owner: app-dev)

`app/serve.mjs` already serves `index.html` and signs LiveKit tokens at `GET /token` (keys from the root `.env`, never sent to the browser or logged). Keep that. Build:

- `GET /tasks` and `POST /open` as in the contracts. `/open` must reject anything that is not `http:` or `https:` and must use `execFile` (no shell).
- `GET /token?task=<id>` puts the task id into the token as participant attribute `task` (JWT claim `attributes`).
- `index.html`, designed for a 75-year-old on a laptop: warm and calm, very large text (at least 24 px body), high contrast, no jargon, no small icons without labels. Name "Enkl" with a friendly mark.
  - Home: greeting ("Good afternoon. What would you like to do?"), the task cards from `/tasks` as big buttons, plus "Just help me".
  - Tapping a card: connect (livekit-client from `https://esm.sh/livekit-client`), turn on microphone and camera, start screen share (the browser asks once; explain that in one big sentence before).
  - In the call: a big status ("Enkl is listening" / "Enkl is speaking"), live captions of what Enkl says (LiveKit agent transcriptions, text stream topic `lk.transcription`), the small camera preview, and one big red **"Stop"** button that ends sharing and the call.
- Check: server starts, `/tasks` works (use a temporary test file if `tasks/` is empty), `/open` rejects `file:///etc/passwd` and `javascript:` (do not test a real open), `/token?task=pay-bill` decodes with the attribute, page loads without console errors.

## 2. `voice/` (owner: voice-dev)

`voice/agent.py` runs Percept-1 (`uv run python agent.py dev`). Turn it into **Enkl**:

- Persona: patient, warm, slow and clear, short sentences, one step at a time, praises progress, never rushes, never blames. Says once at the start that it is an AI helper. English only (a Percept-1 limit). Uses what it sees on screen and camera constantly, and says what it sees ("I can see your bank page now").
- At start: read participant attribute `task` of the remote participant. If set, load that playbook and start it; if empty, ask what they want to do and offer the tasks.
- Tools (keep blocking HTTP in `asyncio.to_thread`, keep every tool under 10 s; Percept-1 tool calls time out after 55 s):
  - `list_tasks()` and `get_task(task_id)`: read `../tasks/*.md` directly from disk.
  - `open_website(url)`: the `/open` contract.
  - `look_up(question)`: send to `researcher`, then poll `/api/status` for up to 8 s; if no answer yet, return "still looking" and Enkl checks again with `check_answer()` a bit later while chatting.
- Safety in the instructions (non-negotiable): never ask the senior to say or show passwords, PINs, TANs or card numbers; if one is visible, say so and tell them to cover it. The senior always presses the final "confirm/pay" button themselves after Enkl reads the amount and recipient back. Warn immediately about scam signs (urgency, remote-support numbers, gift cards, wrong web address).
- Remove the old Napkin tools (`build_app`, `request_change`). Update `voice/README.md`.
- Check: `uv run python -c "import agent"`, `get_task("pay-bill")` once tasks exist (use a temp file if not), `look_up` against the harness only if `researcher` exists. Start `agent.py dev` briefly, confirm "registered worker", stop it.

## 3. `tasks/` (owner: tasks-dev)

Write the five playbooks in the contract format, concrete and short (5 to 10 steps each). Write them for Enkl to follow while watching the screen: what the senior should see, what to say, what can go wrong.

- `pay-bill`: hold the paper bill (Zahlschein / invoice) to the camera, read IBAN, recipient, amount, reference; open online banking (demo: http://localhost:8080/bank); enter each field; read back; senior confirms themselves; never say the TAN out loud.
- `look-up`: understand the question, ask the researcher, read the answer slowly, offer to open the website.
- `read-letter`: hold the letter to the camera, explain who sent it, what they want, the deadline; suggest the next step.
- `scam-check`: look at the screen or the letter, list the warning signs found, say clearly if it is a scam and what to do (close, don't call, ask family).
- `video-call`: open the video call link from the family (demo: any meeting link given), help with camera and microphone permissions.
- Check: every file follows the contract exactly (title line, summary line, three sections).

## 4. `site/` (owner: demo-dev)

Replace the café with fictional demo websites, served by the existing `site/serve.mjs` on :8080 (keep live reload and `--reset`; put the originals in `site/original/`):

- `/bank` (`site/bank/index.html`): **"Sonnenbank" online banking**, clearly fictional, with a visible "DEMO" ribbon. Account overview, then "New transfer" with recipient, IBAN, amount, reference, a "Check" step, then a fake TAN field and "Confirm". Validates the IBAN checksum and shows a friendly error. Nothing is sent anywhere; all in the page.
- `/scam` (`site/scam/index.html`): a typical fake "Your computer is infected, call support now" alert page, red, urgent, with a fake support number (use 0000 000 000). Clearly a demo in the page source, convincing on screen.
- `/bill.html`: a printable paper bill from a fictional "Stadtwerke Demo" energy company with IBAN, amount and reference, for printing or showing on a phone.
- Check: run serve.mjs, all three pages load, the IBAN validation catches a wrong digit, `--reset` works, stop the server.

## For the second human

Pull, read this file and `AGENTS.md`, then pick up, in this order:
1. Print `http://localhost:8080/bill.html` (or show it on a phone) as the demo prop once demo-dev is done.
2. Own the **pitch video (max 2 min)** and the **submission** at https://cursoraustria.com/submit (needs the GitHub repo to be public).
3. Test Enkl like a real grandparent would, and write what breaks into `workspace/TESTING.md`.

Updates from the team lead arrive in Discord. Post your own with `./notify.sh "text"` from the repo root (needs `DISCORD_WEBHOOK_URL` in the root `.env`, shared outside git).
