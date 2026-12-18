# Pixel (voice/)

Percept-1 voice and vision agent for Napkin. Pixel joins a LiveKit room, sees the camera (and screen share), and sends app specs and changes to `builder`.

## Run

Keys live in the repo root `.env` (`MAZED_API_KEY`, `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`). Do not print them.

```bash
cd workspace/voice
uv sync
uv run python agent.py dev
```

Leave that process running.

## Join

Use the Napkin stage page at http://localhost:8090 (Start turns on mic and camera), or:

1. Open https://agents-playground.livekit.io
2. Sign in with the same LiveKit Cloud project as `LIVEKIT_URL`, or connect with that project URL and a room token.
3. Click Connect, allow the microphone and camera.
4. Hold a sketch up to the camera and explain it. Example: "This is a tip calculator."

Pixel is an unnamed worker, so it auto-joins any new room. Console mode (`python agent.py console`) is not supported.
