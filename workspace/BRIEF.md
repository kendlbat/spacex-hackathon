# Napkin: brief for the agent team

Grok Build Hackathon Vienna, Mazed track ("build something that can see and talk").
Build ends **18:00 today. Each part should work by 14:30.** A live demo that works beats features.

## The demo

**Draw an app on a napkin, show it to the camera, watch it get built.**

1. A judge sketches an app on paper (tip calculator, to-do list, pomodoro timer, a tiny game...).
2. They hold it up to the webcam and explain it out loud.
3. **Pixel** (Mazed Percept-1, sees the camera and talks) describes what it sees, asks at most one short question, then calls `build_app` with a precise spec.
4. The **`builder`** Grok agent writes the app. It appears on the big screen by itself, within about a minute.
5. The judge keeps changing it by voice ("bigger button", "dark mode"). Pixel can look at the result (screen share) and confirm.

## Parts and owners (all inside `workspace/`)

| Folder | Owner | What |
| --- | --- | --- |
| `site/` | `site-dev` | Where the built app lives, served with live reload on :8080 |
| `voice/` | `voice-dev` | Pixel, the Percept-1 agent (Python, LiveKit) |
| `stage/` | `stage-dev` | The Napkin call page: what the audience sees, on :8090 |

Runtime agent (in the harness on :3001): **`builder`** receives specs and change requests from Pixel and edits `site/`.

Do not edit anything outside your own folder, never outside `workspace/`, and never run git: the team lead commits.

## 1. `site/` (owner: site-dev)

`serve.mjs` already serves `site/` on http://localhost:8080 with live reload (it polls `/__version`) and `--reset` (copies `site/original/` back). Keep that. Change:

- `site/original/index.html` (and the live `site/index.html`): replace the café with a **"waiting for your sketch" screen**: big friendly text "Draw an app. Show it to Pixel.", a subtle animated pencil or dots, dark background, projector-sized. Self-contained: inline CSS, no external assets. Keep `style.css` only if needed.
- Live reload must keep working when the builder **replaces `index.html` completely** with a self-contained app (inline `<style>` and `<script>`), including when it adds or removes `style.css` or `app.js`. Make `/__version` watch every file in `site/` except `original/` and `serve.mjs`, and handle missing files.
- Check: run it, confirm `/` and `/__version` work, replace `index.html` with a test page, confirm the version changes, restore with `--reset`, stop the server.

## 2. `voice/` (owner: voice-dev)

Pixel exists in `voice/agent.py` and works (tested live). Change it for Napkin:

- Instructions: Pixel is a friendly, quick AI app builder. At the start it says it is an AI and asks the user to hold their sketch up to the camera. When it sees a sketch: say in one sentence what it sees, ask at most ONE clarifying question if something important is unclear, then call `build_app`. While the app is being built, chat briefly (no silence over 5 s, no rambling). For changes, call `request_change`. If asked "is it done?", call `project_status`. If the user shares their screen, Pixel can look at the built app and comment on it.
- `build_app(spec)`: sends to harness agent **`builder`** (`POST http://localhost:3001/api/send`, `{"to": "builder", "text": "BUILD: " + spec}`). The spec must be detailed: purpose, every element seen on the sketch with its label and position, behaviour, colours if drawn. Return fast.
- `request_change(description)`: same, but to `builder` with prefix `CHANGE: `.
- `project_status()`: as now, but about `builder` instead of `fixer`.
- Keep the HTTP calls in `asyncio.to_thread` (blocking calls stall the audio).
- Rename nothing else. Keep `uv run python agent.py dev` working. Update `voice/README.md`.
- Check: import works, tools reach the harness (send a harmless `project_status`; do NOT call `build_app` in your check, it would trigger a real build).

## 3. `stage/` (owner: stage-dev)

The page the audience sees instead of the LiveKit playground. Read https://docs.livekit.io for the JS client (`livekit-client`) and token format.

- `stage/serve.mjs` (Node, no npm dependencies) on **http://localhost:8090**, bound to `127.0.0.1`:
  - serves `stage/index.html`;
  - `GET /token`: returns `{url, token}` for a fresh LiveKit room (`napkin-<timestamp>`), identity `judge`. Sign the JWT (HS256) yourself with Node `crypto`, using `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET` read from the repo root `.env` (`../../.env`). Grants: `roomJoin`, `room`, `canPublish`, `canSubscribe`, `canPublishData`. Never send the secret to the browser, never log it.
  - `GET /status`: proxies `http://localhost:3001/api/status`.
- `stage/index.html`: one screen, projector-friendly, dark, bold. Title **"Napkin"**, subtitle "Draw it. Show it. Ship it."
  - Big main area: `<iframe src="http://localhost:8080">`, the live app.
  - Side column: the judge's camera preview (large enough to see the sketch), a **Start** button (connects, turns on mic and camera), a **Share screen** toggle, a Pixel indicator (listening / speaking, from the remote audio level), and an activity feed polled from `/status` every 2 s ("builder is working...", builder's last message).
  - Play Pixel's audio track. Use `livekit-client` from `https://esm.sh/livekit-client` (ES module import), no build step.
  - Pixel (the Python worker) joins any new room automatically, so no dispatch call is needed.
- Check: start the server, confirm `/token` returns a well-formed JWT (decode header and payload, never print the signature or the secret), `/status` works, the page loads without console errors. Stop the server afterwards.

## Team rules

- Work only in your folder. Report to `user` with your send command when your part works, saying what you checked.
- Ask `user` if you are blocked. Parts are independent: do not wait on each other.
- No new paid services, no secrets in code, logs or messages.
