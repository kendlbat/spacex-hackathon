# Point & Fix: brief for the agent team

Grok Build Hackathon Vienna, Mazed track ("build something that can see and talk").
Build ends **18:00 today. MVP target: 14:00.** A live demo that works beats features.

## The demo

A client shares their screen with a voice agent, points at their website and says what to change:
"Make this headline bigger." "This button should be green." "Add our Sunday opening hours."

1. **Mazed Percept-1** sees the shared screen and hears the client. It turns the request into a precise change description ("the hero headline 'Fresh coffee in Neubau' at the top: increase its font size") and hands it to the Grok agent team.
2. The **`fixer`** Grok agent edits the website.
3. The page on the client's screen **reloads by itself**, and the voice agent says what changed.

## Folders (all inside `workspace/`)

| Folder | Owner | What |
| --- | --- | --- |
| `site/` | `site-dev` | The demo website plus its live-reload server |
| `voice/` | `voice-dev` | The Percept-1 voice and vision agent (Python, LiveKit) |

Do not edit anything outside your own folder, and never outside `workspace/`.

## 1. `site/` (owner: site-dev)

- A one-page website for a fictional Vienna cafe, **"Café Sonnenschein"** (Neubau): hero with headline and a "Reserve a table" button, menu with 6 items and prices, opening hours, location, footer. `index.html` + `style.css`, no frameworks, no external assets (no CDN, no web fonts; inline SVG or CSS shapes are fine).
- It must look good on a projector: big type, strong colours, clearly separate sections. Every element should be easy to point at and name.
- Keep the HTML simple and well-named (e.g. `id="hero-title"`, `class="reserve-button"`), so another agent can find and change elements fast.
- `serve.mjs` (Node, no dependencies): serves `site/` on **http://localhost:8080** and makes the page **reload by itself** when `index.html` or `style.css` changes (for example: inject a small script that polls `/__version`, which returns the newest file modification time, once per second).
- Demo reset: keep a pristine copy in `site/original/`, and make `node serve.mjs --reset` copy it back before serving.
- Check it: run the server briefly, confirm `/` and `/__version` answer, then stop it.

## 2. `voice/` (owner: voice-dev)

Read the Percept-1 docs first: https://percept.mazed.ai (the whole page; it is the only docs page).

Facts we already know from the docs:
- Percept-1 joins a **LiveKit room over WebRTC**. Python 3.10+ only, needs `livekit-agents~=1.8`.
- Install: `uv add "livekit-plugins-mazed @ https://percept.mazed.ai/downloads/livekit_plugins_mazed-0.1.0-py3-none-any.whl"`, import `from livekit.plugins import mazed`.
- Realtime mode: `AgentSession(llm=mazed.realtime.RealtimeModel(voice="sophie"))`. Do not add STT, TTS, VAD or a turn detector. Voices: `derek`, `sophie`.
- It sees the user's camera or **screen share** automatically. English only. Tool calls time out after 55 s.
- Run with `python agent.py dev`. Test UI: https://agents-playground.livekit.io
- Env vars (in the repo root `.env`, i.e. `../../.env` from `voice/`): `MAZED_API_KEY`, `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`. Never print or commit them.

Build:
- A uv project in `voice/` pinned to **Python 3.12** (`uv init --python 3.12`); the system Python is 3.15, which LiveKit may not support.
- `agent.py`: persona **"Pixel"**. Pixel says it is an AI at the start. It helps the client change their website by looking at the shared screen. When the client asks for a change, Pixel describes exactly what it sees (element, its text, where it is), calls `request_change`, and tells the client it is on it. Short, friendly sentences.
- Tools (must return within a few seconds, never wait for the edit to finish):
  - `request_change(description)`: `POST http://localhost:3001/api/send` with JSON `{"to": "fixer", "text": description}` and header `content-type: application/json`. Returns a short confirmation.
  - `project_status()`: `GET http://localhost:3001/api/status`. Returns JSON `{agents: [{name, status, queued}], recent: [{from, text}]}`; `recent` holds the latest messages agents sent to the user. Summarize it in one sentence (e.g. "fixer is working on it" or "fixer says: headline is now 20% bigger").
- `README.md` in `voice/`: exact steps to run it and open the Agents Playground.
- Check it: install deps, import everything, and run whatever check works without LiveKit credentials (e.g. `uv run python -c "import agent"` or `uv run python agent.py --help`). If the LiveKit keys are missing from `.env`, say so to user; do not invent them.

## 3. `fixer` (runtime agent, created after site/ exists)

Gets change requests from Pixel during the demo, edits `site/index.html` / `site/style.css` with the smallest change that does it, then sends a one-line summary to `user`.

## Team rules

- Work only in your folder. Use your `send` command to report to `user` when your MVP works, with what you checked.
- Ask `user` if you are blocked. Do not wait on each other: site and voice are independent.
- No new paid services, no secrets in code or logs.
