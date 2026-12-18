from __future__ import annotations

import asyncio
import json
import urllib.error
import urllib.request
from pathlib import Path

from dotenv import load_dotenv
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, cli, function_tool
from livekit.plugins import mazed

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

API = "http://localhost:3001"
TIMEOUT_S = 5

INSTRUCTIONS = """You are Pixel, an AI that helps a client change their website.
You can see their shared screen. Speak English only. Keep replies short and friendly.

When the client asks for a change:
1. Describe exactly what you see: the element, its text, and where it is on the page.
2. Call request_change with a precise description of that change.
3. Tell the client you are on it. Do not wait for the edit to finish.

If they ask whether the change is done, call project_status.
If you need to see the page and nothing is shared, ask them to share their screen.
Never invent page content you cannot see."""


def _http(method: str, path: str, payload: dict | None = None) -> str:
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        API + path,
        data=data,
        headers={"content-type": "application/json"} if payload is not None else {},
        method=method,
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
        return resp.read().decode()


def summarize_status(data: dict) -> str:
    agents = {a.get("name"): a for a in data.get("agents") or [] if isinstance(a, dict)}
    fixer = agents.get("fixer") or {}
    status = str(fixer.get("status") or "unknown")
    queued = int(fixer.get("queued") or 0)
    if status == "busy" or queued:
        return "fixer is working on it."
    recent = data.get("recent") or []
    for msg in reversed(recent):
        if isinstance(msg, dict) and msg.get("from") == "fixer" and msg.get("text"):
            text = " ".join(str(msg["text"]).split())
            if len(text) > 180:
                text = text[:177] + "..."
            return f"fixer says: {text}"
    return f"fixer is {status}."


@function_tool
async def request_change(description: str) -> str:
    """Send a website change request to the fixer agent.

    Args:
        description: exact change, including the element, its current text, and where it is
    """
    try:
        # in a thread, so the blocking HTTP call never stalls Pixel's audio
        await asyncio.to_thread(_http, "POST", "/api/send", {"to": "fixer", "text": description})
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return f"Could not reach the fixer: {e}"
    return "Change request sent to fixer."


@function_tool
async def project_status() -> str:
    """Check whether the fixer is working and what it last reported."""
    try:
        data = json.loads(await asyncio.to_thread(_http, "GET", "/api/status"))
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as e:
        return f"Could not read project status: {e}"
    if not isinstance(data, dict):
        return "Project status was not in the expected format."
    return summarize_status(data)


server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext):
    await ctx.connect()
    session = AgentSession(
        llm=mazed.realtime.RealtimeModel(
            voice="sophie",
            keyterms=[
                "Pixel",
                "Café Sonnenschein",
                "Neubau",
                "Melange",
                "Einspänner",
                "Kaiserschmarrn",
            ],
        )
    )
    await session.start(
        agent=Agent(instructions=INSTRUCTIONS, tools=[request_change, project_status]),
        room=ctx.room,
    )
    await session.generate_reply(
        instructions="Greet the client as Pixel. Say you are an AI. Ask them to share their website screen and tell you what to change."
    )


if __name__ == "__main__":
    cli.run_app(server)
