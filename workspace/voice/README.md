# Enkl (voice/)

Percept-1 voice and vision agent for Enkl. Enkl joins a LiveKit room, sees the senior's camera and screen share, and talks them through everyday tasks one step at a time.

## Run

Keys live in the repo root `.env` (`MAZED_API_KEY`, `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`). Do not print them.

```bash
cd workspace/voice
uv sync
uv run python agent.py dev
```

Leave that process running during a call. Stop it afterwards.

## Join

Use the Enkl app at http://localhost:8090. The app puts the chosen task id in the LiveKit participant attribute `task`. Enkl reads that when the session starts. An empty `task` means "just help me": Enkl asks what they want and offers the playbooks.

Playbooks are read from `../tasks/*.md`.

## Tools

- `list_tasks()` / `get_task(task_id)` — read the playbooks from disk
- `open_website(url)` — `POST http://localhost:8090/open` with `{"url":"..."}` (http/https only)
- `look_up(question)` — send `QUESTION: ...` to `researcher` on the harness at http://localhost:3001, then poll `/api/status` for up to 8 seconds
- `check_answer()` — read a later researcher reply from `/api/status` (`recent`)

HTTP runs in a worker thread so it does not stall audio. Keep each tool under 10 seconds.

## Safety

Enkl never asks the senior to say or show a password, PIN, TAN or card number. If one is visible, Enkl tells them to cover it. The senior always presses Confirm or Pay themselves. Enkl warns at once about scam signs.

Console mode (`python agent.py console`) is not supported. English only.
