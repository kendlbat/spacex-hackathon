<p align="center"><img src="workspace/brand/logo.png" alt="Enkl" width="360"></p>

# Enkl: Enkl suggests. You decide.

Enkl is the patient grandchild who is always there. It sees an older person's screen and camera, talks in short, calm sentences, and offers to do the fiddly part: fill in a bank transfer, start a video call with family, close a fake warning page, find a train. **Nothing happens on the computer until the senior taps a big "Yes, please".**

Built in one afternoon at the Grok Build Hackathon Vienna (18 December 2026) with **Mazed Percept-1** (sees and talks) and **Grok Build** agents (built the product, and run the researcher live).

## Why

Banks, city offices and doctors are moving online, and older people are left to wait for a grandchild's visit, or get "help" from a scammer. The AI helpers we tried while building this were scary for exactly this group: things happen on the screen by themselves. So we built Enkl around one rule:

> Enkl may see and talk freely. It may only **act** after a tap on Yes.

## What it does

The senior taps one of the big tiles; that tap starts a voice call with Enkl.

| Tile | What happens |
| --- | --- |
| **Read a letter** | Hold a letter up to the camera. Enkl reads it in plain words: who it is from, what it wants, dates and amounts, what to do next. If the screen is shared, Enkl switches to the camera on its own (`look_at`). |
| **Pay a bill** | Enkl reads the paper bill from the camera, then shows a card: *recipient, IBAN, amount, "You confirm with your TAN yourself"*. Yes: the app fills the bank transfer and stops on the check page (about 4 s). The senior types the TAN. |
| **Is this a scam?** | Enkl looks at the screen or letter. A fake "your computer is infected" page: *"This looks like a trick. Nothing bad has happened."* and a card *Close this page?* Yes closes the tab. |
| **Call family** | Up to five names from Settings. One tap: Google Contacts, search, Start video call (about 5 s). Enkl says goodbye and ends its own call. |
| **Ask a question** | Enkl hands the question to a Grok **researcher** agent and reads the short answer back. |
| **Bigger phone text** | Hold the phone to the camera; Enkl talks the senior through the settings, one tap at a time. It never touches the computer here. |
| **Just talk** | Free conversation. Ask "How do I get to Graz by train?" and Enkl offers *Show trains to Graz Hbf?* (ÖBB Scotty, from the home station in Settings). |

During a call, the Enkl window shrinks to a small always-on-top bar in the corner, so the rest of the computer stays usable.

### Safety, built in

- **Offer, never act.** The voice model has no click or type tools. Its only way to change the computer is an offer card; the app runs a fixed, tested flow after Yes.
- **The senior presses money and delete buttons.** The app refuses to click payment-confirm or delete buttons and refuses to type 4 to 8 digit codes (TANs, PINs): HTTP 403.
- **Calm language.** No "danger", "virus" or "hacked". Scams are "a trick", and Enkl says what to do next.
- **Local by default.** Family names and the home station stay on the laptop (`family.json`, `settings.json`, mode 600, git-ignored). The app only listens on localhost and checks Host and content type on every POST.

## How it works

```
 Enkl window (Electron, shares screen without a picker)
     | mic, camera, screen share            ^ offer cards (RPC enkl.offer)
     v                                      | "Yes" / "No" (RPC enkl.tapped)
 LiveKit room  <------------------->  voice agent: Mazed Percept-1 realtime
                                            |  playbooks in workspace/tasks
                                            |  look_up --> Grok researcher (grok-orchestrator :3001)
 Enkl app :8090  <-- after "Yes" ----------- +
     | fixed flows: /flow/transfer, /flow/call, /flow/close-tab, /open
     v
 Enkl.app (macOS, Accessibility) --> Chrome: demo bank, Google Contacts, Scotty
```

- **Mazed Percept-1** is Enkl's voice and eyes: full-duplex speech plus live video in a LiveKit room. Warm worker processes bring the first words in about 4.5 s.
- **Offers** are LiveKit RPCs from the agent to the app. The answer (Yes or No, and what happened) goes back as an RPC, so Enkl always knows the result and says it.
- **Fixed flows** in `workspace/app/serve.mjs` drive Chrome with AppleScript and set form values with JavaScript, so page shortcuts and typos cannot interfere.
- **Grok Build** wrote most of the code through our multi-agent harness `grok-orchestrator/` (one Grok agent per folder, agents talk via `agentctl.mjs`), and runs the live **researcher** agent for look-ups.

## Run it

macOS with Google Chrome, Node.js 22.9+, `uv` (Python 3.12), the `grok` CLI (`brew install --cask grok-build`, then `grok login`), a Mazed API key and a LiveKit Cloud project.

```bash
cp .env.example .env    # fill MAZED_API_KEY, LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET
```

Once:

```bash
cd workspace/app && ./make-mac-app.sh                       # builds Enkl.app (server + keystrokes)
cd workspace/desktop && npm install && ./make-desktop-app.sh # builds "Enkl Call.app" (the Enkl window)
```

Then, each in its own terminal:

```bash
cd grok-orchestrator && PORT=3001 npm start        # Grok agent harness; start an agent named "researcher"
cd workspace/site && node serve.mjs                 # demo bank, scam page, paper bill on :8080
open workspace/app/Enkl.app                         # Enkl app on :8090, opens the Enkl window
cd workspace/voice && uv run python agent.py dev    # Enkl voice agent (Percept-1)
```

macOS asks once: allow **Enkl** under Privacy & Security, Accessibility (rebuilding Enkl.app needs this again), and allow the Enkl window to use the screen, camera and microphone. In Chrome, turn on View, Developer, Allow JavaScript from Apple Events. Add family names and your home station with the gear.

Demo props: http://localhost:8080/bank/ (fictional Sonnenbank), http://localhost:8080/scam (fake virus alert), http://localhost:8080/bill.html (paper bill to print or show on a phone).

## Repo map

| Path | What it is |
| --- | --- |
| `workspace/app` | Enkl app and server (:8090): tiles, offer cards, fixed flows, settings |
| `workspace/desktop` | The Enkl window (Electron): big at home, small bar during a call |
| `workspace/voice` | Percept-1 voice agent: persona, offer tools, `look_at`, `look_up` |
| `workspace/tasks` | Playbooks per tile |
| `workspace/site` | Demo bank, scam page and paper bill (:8080) |
| `workspace/brand`, `workspace/pitch` | Logo, pitch script and video |
| `grok-orchestrator` | Multi-agent harness for Grok Build agents (web UI, agent-to-agent messages, budget cap) |
| `workspace/BRIEF.md`, `AGENTS.md` | Plan, contracts and rules the agents worked by |

## Limits and next steps

Percept-1 is English-only for now, so Enkl speaks English; German is the first thing we would add. Next: a family dashboard ("Mum paid the electricity bill today"), a phone-call entry point for people without a computer, and more flows behind the same Yes card.
