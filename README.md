<p align="center"><img src="workspace/brand/logo.png" alt="Enkl" width="360"></p>

# Enkl

Enkl sees an older person's screen, talks them through one step, and works the computer with them.

Older people get stuck once the bill only exists on a website. A wrong digit is easy to miss. A fake support page is worse when nobody from the family is in the room.

## Demo

Open http://localhost:8090. Home has five emoji tiles, plus Just talk to Enkl: Pay a bill, Ask a question, Read a letter, Is this a scam?, Call family. One tap turns on the microphone, the camera, and screen share.

1. Pay a bill. Hold the paper bill up to the camera. Enkl reads the recipient, the IBAN, the amount, and the reference, opens the bank, and types the IBAN into the field the senior clicked. A wrong digit gets named out loud. The senior types the PIN or TAN and presses Confirm.
2. Is this a scam? The page says the PC is infected and prints a number to call. Enkl says it is a scam and tells them not to call. Then it closes the tab.
3. Call family. Enkl starts a Jitsi room for the family, or opens a link they already have. Tapping the tile only starts Enkl. The room opens when Enkl places the call.
4. Ask a question. Enkl sends the question to a researcher and reads the answer back in short sentences. Read a letter is the same idea with paper: who sent it, what they want, the deadline.

## How it works

Mazed Percept-1 joins a LiveKit room. It sees the camera and the screen share, and it talks.

When Enkl should act, the voice agent calls the app on port 8090. That app opens the page, types, scrolls, zooms, closes a tab, or starts the video call, on the Mac.

A look-up goes to a Grok agent named researcher, running in the background. Enkl keeps talking while it waits, then reads whatever the researcher sent back.

Grok Build agents built this in parallel in one afternoon, one folder each: app, voice, tasks, site. Grok Build Hackathon Vienna, 18 December 2026. Mazed track: something that can see and talk.

## How to run

macOS. Node.js 22.9 or later, uv, Python 3.12, the `grok` CLI (`grok login`), a Mazed API key, and a LiveKit project.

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

At http://localhost:3001, start an agent named `researcher` before a look-up. It must send each answer to user. Technical details explain why a panel reply is ignored.

Then open http://localhost:8090.

Demo pages: http://localhost:8080/bank, http://localhost:8080/scam, and http://localhost:8080/bill.html.

Grant Accessibility before you expect keystrokes. Steps are in Technical details.

## Technical details

The voice agent posts to `http://localhost:8090`. The site server on port 8080 only serves files.

Opening a site works on macOS. `POST /open` runs the macOS `open` command, which loads a page such as http://localhost:8080/bank.

`POST /control` runs `osascript` against System Events. Actions: `type`, `enter`, `tab`, `escape`, `backspace`, `scroll_up`, `scroll_down`, `zoom_in`, `zoom_out`, `zoom_reset`, `close_tab`, `go_back`, `reload`. Voice tools: `control_pc` and `type_text`. `type_text` types into the field the senior has clicked. A 4 to 8 digit code returns 403. That is the PIN or TAN. The senior types it and presses Confirm.

`POST /meeting` opens `https://meet.jit.si/Enkl-Family-` plus 8 hex characters and returns the url. Voice tool: `start_video_call`.

The process that runs `workspace/app/serve.mjs` needs Accessibility permission (System Settings, Privacy & Security, Accessibility), or the keystrokes fail. `workspace/app/make-mac-app.sh` builds `Enkl.app` so the prompt names Enkl. After that, `open workspace/app/Enkl.app` can replace the third command. Quit Enkl.app to stop that server.

`look_up` posts `QUESTION: ...` to the agent named `researcher` (`POST http://localhost:3001/api/send`), then polls `GET /api/status` for up to 8 seconds. `recent` is the last five log entries with kind `msg` and `to` `user`. `look_up` keeps only those whose `from` is `researcher`.

The researcher role must answer each QUESTION by sending that answer to user. A panel reply is stored as kind `say` and is ignored. Look-ups arrive as `[from user]`, so a role that only answers in the panel will not be heard.

```
senior's browser
        | mic, camera, screen share
        v
Enkl app :8090 ---- LiveKit ----> voice agent (Percept-1)
                                        | reads workspace/tasks
                                        | POST /open
                                        | POST /control
                                        | POST /meeting
                                        v
                                  Enkl app :8090
                                        | macOS open, or osascript
                                        v
                                  browser page on :8080, or Jitsi

voice agent -- look_up --> grok-orchestrator :3001
                                |
                                v
                          researcher
                          sends the answer to user
```

| Path | What it is |
| --- | --- |
| `workspace/app` | Senior app on :8090 |
| `workspace/voice` | Percept-1 voice agent |
| `workspace/tasks` | The five playbooks |
| `workspace/site` | Demo sites on :8080 |
| `workspace/BRIEF.md` | Product plan and contracts |
| `grok-orchestrator` | Agent harness. Hosts `researcher` on :3001 |
| `.env.example` | Variable names to copy into `.env` |
| `AGENTS.md` | Notes for coding agents |
