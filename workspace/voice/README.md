# Pixel (voice/)

Percept-1 voice and vision agent. Pixel joins a LiveKit room, sees the shared screen, and sends website changes to `fixer`.

## Run

Keys live in the repo root `.env` (`MAZED_API_KEY`, `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`). Do not print them.

```bash
cd workspace/voice
uv sync
uv run python agent.py dev
```

Leave that process running.

## Join from the Agents Playground

1. Open https://agents-playground.livekit.io
2. Sign in with the same LiveKit Cloud project as `LIVEKIT_URL`, or connect with that project URL and a room token.
3. Click Connect and allow the microphone.
4. Share the Café Sonnenschein tab (`http://localhost:8080`) with the screen-share button.
5. Talk to Pixel. Example: "Make this headline bigger."

Pixel is an unnamed worker, so it auto-joins the playground room. Console mode (`python agent.py console`) is not supported.
