# Research: Mazed + Imploa lanes (18 Dec 2026)

## UPDATE 12:05: the Mazed challenge uses Percept-1, not the no-code canvas
The Luma blast (11:40) gives every team a Mazed API key for **Percept-1** (https://percept.mazed.ai). Its docs replace the Mazed guesses further down.
- **What it is:** a full-duplex voice + vision model. It sees the user's camera or screen share.
- **How it runs:** as a **LiveKit Agents plugin**, Python only:
  - Install: `uv add "livekit-plugins-mazed @ https://percept.mazed.ai/downloads/livekit_plugins_mazed-0.1.0-py3-none-any.whl"`
  - Use: `AgentSession(llm=mazed.realtime.RealtimeModel(voice="sophie"))`, or `mazed.PerceptSession(...)`
- **Tools are plain `@function_tool` Python functions in our process.** No HTTP action nodes or tunnel URLs needed: the voice agent calls our project-room code directly (create task, status, approve). Limits: 55 s timeout, ~14 KB result.
- **Needs a LiveKit Cloud project** (`LIVEKIT_URL/API_KEY/API_SECRET`). A localhost LiveKit server won't work. Talk to the agent from LiveKit's Agent Console/Playground or any LiveKit frontend; `console` mode is not supported.
- **Beta limits:**
  - English only.
  - Voices: `derek` and `sophie`.
  - Sessions up to 6 h; concurrency is per key.
  - No session resumption.
- **Key:** `MAZED_API_KEY` is in `.env`, which git ignores. It is checked: `POST /v1/sessions` returns 400 `invalid_livekit_url` (auth OK).
- **Organiser ranking from the blast:**
  1. Build something cool.
  2. Build something that can see and talk (Mazed).
  3. Best shared workspace (Imploa).
  4. Crypto.

Sources retrieved 2026-12-18. Nothing here has been tested against the live products yet.

## The one product
**AI project room**: a client and the team share one live board. Grok Build agents do the work and stream progress in plain language. The client reviews previews (not diffs) and approves or requests changes, in the browser or **by calling a Mazed voice agent**.

That is the gap no existing tool covers. Devin, Codex cloud, Cursor and Agent HQ are built for developers reading diffs. Lovable and Bolt are single-user. Nobody has a client-facing layer with sign-off and a voice channel.

## What the sponsors care about
**Imploa** (Imploa AI GmbH, Freiburg)
- Founders: Jannek Drexl and Achilleas Summa.
- They implement AI for German-speaking Mittelstand companies. Their main product is a **voice agent**.
- Their pain: AI projects stall at the pilot stage.
- They value agents that say they are AI, hand off to humans, and act only within granted rights.
- They are hiring Forward Deployed Engineers in Vienna from Jan 2027, so the challenge is partly recruiting.
- No judging criteria are published.

**Mazed** (Vienna startup, Mazed Labs Inc.)
- The CEO, Muhlis Olcay, is a host of this hackathon, and Mazed is **launching "AI Live Agents" at this event** ([brutkasten](https://brutkasten.com/artikel/mazed-ai-stellt-ihre-neuen-ai-agents-bei-grok-build-hackathon-vor)).
- They want their first 100 users and showcase-worthy products for the Austrian market.
- A 14-person jury judges **live demos only**.
- "Video" means the agent **sees the caller's screen or camera**; there is no avatar.
- Features: Native Actions (mid-call API calls), knowledge bases, memory, German support, phone/web/embed deploy.
- Their docs are empty ("under construction"), so how action nodes are configured is unknown.

## Ranked features (build in this order)
1. **Live shared board**: client and team views update in real time (~1.5 h).
2. **Plain-language activity feed**: Grok turns tool calls into "Editing the contact form", raw detail collapsible (~1 h).
3. **Approve / request changes**: feedback resumes the same agent session; audit trail of who approved what (~1 h).
4. **Mazed call-in** (~1.5–2 h). Covers both prizes:
   - Voice brief creates tasks live while the board moves on screen.
   - "Where are we?" status call.
   - Approve or reject by voice.
   - The agent announces itself as AI.
5. **Preview instead of diff**: before/after iframe per task (~1–1.5 h).
6. **Auto client status report in German**: done, open, needs your decision (~30 min).
7. *Stretch:* screen-share review, where the client shares the preview and the Mazed agent comments on it (Mazed's flagship feature).
8. *Stretch:* two agent variants side by side, and the client picks A or B.
9. *Stretch:* "needs a human" card that pauses a risky action until the PM approves it.

Cut: video avatar (Mazed doesn't have one), real deploy, real roles (a name picker is enough), cost meter.

## Technical recipe
**Run a task**
- Command: `grok -p "<task>" --cwd <repo> -w=<task-id> --output-format stream-json --always-approve`
- Use `-w=name`; a bare `-w` swallows the next argument.
- Events (NDJSON): `system/init` (carries `session_id`), `thinking`, `assistant`, `tool_call` started/completed, `result/success`.
- A failed run writes **no `result` line**, so check the exit code.

**Request changes**
- `grok -p "<feedback>" -r <session_id> --cwd <worktree>`, without `-w` (untested).

**Browser transport**
- Cloudflare quick tunnels **don't support SSE**. Use WebSocket or polling.

**Mazed action endpoints** (written for the weakest assumptions, because the action config is undocumented)
- Accept GET and POST, JSON/form/query.
- Accept the secret as `?token=` as well as an `Authorization` header.
- Reply in under 1 s with `{"ok":true,"say":"..."}`.
- Endpoints:
  - `POST /api/voice/tasks` with `{title, description}` creates a task and starts the agent.
  - `GET /api/voice/status` returns a pre-computed one-sentence status.
  - `GET /api/voice/tasks/next-review` returns the oldest deliverable awaiting approval.
  - `POST /api/voice/tasks/{id}/decision` with `{decision, feedback}`.
  - `POST /api/voice/note` logs a call summary to the timeline.
- Use "next"/"latest" semantics. Never make the caller speak task IDs.

## Risks
- **`--always-approve` behind a public URL = remote code execution on the laptop.** Add a shared-secret login and `--deny` rules.
- The quick-tunnel URL changes on restart and must be re-pasted into every Mazed action. Keep cloudflared running or use a named tunnel.
- Venue Wi-Fi and noise: phone hotspot, headset, and a recorded backup of a successful call.
- Mazed is on launch day, so expect bugs. Keep the canvas flow to one prompt node plus five actions.

## Ask at 12:00
**Mazed team**
- Action node details: methods, headers, body templating, timeout, how the response reaches the LLM.
- Embed snippet or share link, and whether screen share works there.
- Custom LLM base URL (Grok).
- MCP support.
- Post-call webhook.
- Judging criteria.

**Imploa booth**
- Judging criteria and who judges.

**Smoke test (5 min)**
- `stream-json` event shapes on grok-4.7.
- `-r` resume into an existing worktree.
- WebSocket through the quick tunnel.
