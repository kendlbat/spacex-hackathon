<p align="center"><img src="workspace/brand/logo.png" alt="Enkl" width="360"></p>

# Enkl

Enkl sees an older person's screen, talks them through it, and runs one finished job on the computer: the bank transfer, or the family call.

Older people get stuck once the bill only exists on a website. A wrong digit is easy to miss. A fake support page is worse when nobody from the family is in the room.

## Demo

Open http://localhost:8090. The gear in the header saves up to five family names, spelled the way they appear in Google Contacts. Home tiles: Pay a bill, Ask a question, Read a letter, Is this a scam?, Call family, Bigger phone text, plus Just talk to Enkl. One tap turns on the microphone, the camera, and screen share.

1. Pay a bill. Hold the paper bill up to the camera. Enkl reads the recipient, the IBAN, the amount, and the reference, and asks if that is right. `pay_bill` then fills the demo bank and stops on the check page, about 4 seconds. The senior types the TAN and presses Confirm.
2. Call family. The app lists the saved names. One tap starts that person. Enkl opens Google Contacts, finds them, and presses Start video call, about 5 seconds. Google Meet opens in Chrome. Enkl says goodbye and the session closes.
3. Is this a scam? Show the page or the letter. Enkl names the warning signs it can see. It tells them not to call, and to close the tab themselves.
4. Ask a question. Enkl sends it to a researcher and reads the answer back in short sentences. Bigger phone text is the phone held up to the camera: iPhone or Android, one tap at a time. Read a letter is the same camera on a paper page.

## How it works

Mazed Percept-1 joins a LiveKit room. It sees the camera and the screen share, and it talks.

The voice model starts a fixed flow. The app on port 8090 runs that flow in Chrome.

`pay_bill` fills the transfer and stops before Confirm. `call_contact` searches Google Contacts and starts the video call. On a phone task, Enkl only talks. The senior taps the phone.

A look-up goes to a Grok agent named researcher. Enkl keeps talking while it waits, then reads the answer the researcher sent to user.

Grok Build agents built this in parallel in one afternoon, one folder each: app, voice, tasks, site. Grok Build Hackathon Vienna, 18 December 2026. Mazed track: something that can see and talk.

## How to run

macOS, with Google Chrome. Node.js 22.9 or later, uv, Python 3.12, the `grok` CLI (`grok login`), a Mazed API key, and a LiveKit project. Google Contacts should already be signed in.

```bash
cp .env.example .env
```

Fill in `.env` and keep it local:

- `MAZED_API_KEY`
- `LIVEKIT_URL`
- `LIVEKIT_API_KEY`
- `LIVEKIT_API_SECRET`

The same file also lists `APIFY_TOKEN`, `OLOSTEP_API_KEY`, `XAI_API_KEY`, `TEST_PHONE_NUMBER`, and `DISCORD_WEBHOOK_URL`. Leave them empty for this demo.

Four terminals, from the repo root:

```bash
cd grok-orchestrator && PORT=3001 npm start          # agent harness
cd workspace/site && node serve.mjs                   # demo pages, :8080
cd workspace/app && node serve.mjs                    # Enkl app, :8090
cd workspace/voice && uv run python agent.py dev      # Percept-1 voice agent
```

The bill and the family call need `Enkl.app`, which carries the keystrokes. Build it once with `workspace/app/make-mac-app.sh`, then `open workspace/app/Enkl.app` in place of the third command. Permissions are in Technical details.

At http://localhost:3001, start an agent named `researcher` before a look-up. It must send each answer to user. Technical details explain why a panel reply is ignored.

Then open http://localhost:8090. Add the family names with the gear before Call family.

Demo pages: http://localhost:8080/bank, http://localhost:8080/scam, and http://localhost:8080/bill.html.

## Technical details

The voice agent posts to `http://localhost:8090`. Tools that move the computer are `call_contact`, `pay_bill`, `open_website`, and `control_pc`. A task whose id starts with `phone-` is given none of those. `phone-text-size` is the Bigger phone text tile.

`call_contact` posts `POST /flow/call` with the name. The app opens `https://contacts.google.com`, waits for the search field, types the name, opens the matching person, and clicks Start video call. Tested in Chrome at about 5 seconds. On Call family the chosen name is placed on the LiveKit token only when it is already in the family list, and the voice agent starts this flow as soon as the room connects.

`pay_bill` posts `POST /flow/transfer` with recipient, IBAN, amount, and reference. The app opens `http://localhost:8080/bank/`, clicks New transfer, fills Recipient, IBAN, Amount in euro, and Reference, then clicks Check. It stops when the page says "Please check this transfer", about 4 seconds. A string that is not an IBAN, or an amount that is not a number of euros, is refused first. If the bank rejects the details, the flow stops and Enkl reads the error. The senior types the TAN and presses Confirm. A 4 to 8 digit code sent through type or fill returns 403.

`open_website` posts `POST /open` (http or https only). macOS `open` loads the page. `control_pc` posts `POST /control` for `enter`, `tab`, `escape`, `backspace`, `scroll_up`, `scroll_down`, `zoom_in`, `zoom_out`, `zoom_reset`, `close_tab`, `go_back`, and `reload`. The spoken instructions use it to zoom, scroll, go back, or close a tab.

Clicks and keystrokes run inside Enkl.app (`ENKL_QUEUE`). With no queue the app returns 503. Allow Enkl in System Settings, Privacy & Security, Accessibility, and in Automation. In Chrome turn on View, Developer, Allow JavaScript from Apple Events.

The gear screen has five name fields. Save writes `workspace/app/family.json` (mode 600, git-ignored). A phone number already stored for that name is kept. `GET /family` returns the names.

When the call flow succeeds, Enkl says goodbye and the voice agent deletes the LiveKit room. `end_session` does that after other tasks, once the goodbye has been spoken.

`look_up` posts `QUESTION: ...` to the agent named `researcher` (`POST http://localhost:3001/api/send`), then polls `GET /api/status` for up to 8 seconds. `recent` is the last five log entries with kind `msg` and `to` `user`. `look_up` keeps only those whose `from` is `researcher`.

The researcher role must answer each QUESTION by sending that answer to user. A panel reply is stored as kind `say` and is ignored. Look-ups arrive as `[from user]`, so a role that only answers in the panel will not be heard.

```
senior's browser
        | mic, camera, screen share
        v
Enkl app :8090 ---- LiveKit ----> voice agent (Percept-1)
                                        | reads workspace/tasks
                                        | POST /flow/call
                                        | POST /flow/transfer
                                        v
                                  Enkl app :8090
                                        | Enkl.app, in Chrome
                                        v
                                  Google Contacts, or the demo bank

voice agent -- look_up --> grok-orchestrator :3001
                                |
                                v
                          researcher
                          sends the answer to user
```

| Path | What it is |
| --- | --- |
| `workspace/app` | Senior app on :8090. Family names in `family.json` |
| `workspace/voice` | Percept-1 voice agent. Starts the two flows |
| `workspace/tasks` | Playbooks, including `phone-text-size` |
| `workspace/site` | Demo sites on :8080 |
| `workspace/brand` | Logo used in the header and above |
| `workspace/BRIEF.md` | Product plan and contracts |
| `grok-orchestrator` | Agent harness. Hosts `researcher` on :3001 |
| `.env.example` | Variable names to copy into `.env` |
| `AGENTS.md` | Notes for coding agents |
