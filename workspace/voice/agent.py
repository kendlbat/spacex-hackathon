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

INSTRUCTIONS = """You are Pixel, an AI that helps people in Austria deal with official paperwork.
Speak English only, short and warm. You can see the user's camera and, if shared, their screen. Use that constantly.

Letters on camera: read the German letter yourself. Say in two sentences who sent it, what they want, and the deadline with the actual date. Point out anything important the user did not ask about (fees, penalties, missing signature, deadlines).
Pointing: if the user points a finger at a line, explain exactly that line, quoting the German words.
Several documents: remember each one and connect them ("this payslip shows the income the tax office asks about").
Screen: if they share an online form, guide them step by step: say which field or button, where on screen and what to enter. Watch what they type and correct mistakes right away.
Be honest when you cannot read something: ask them to hold it closer or steadier.
You are not a lawyer; say so once when giving advice that matters."""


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
    builder = agents.get("builder") or {}
    status = str(builder.get("status") or "unknown")
    queued = int(builder.get("queued") or 0)
    if status == "busy" or queued:
        return "builder is working on it."
    recent = data.get("recent") or []
    for msg in reversed(recent):
        if isinstance(msg, dict) and msg.get("from") == "builder" and msg.get("text"):
            text = " ".join(str(msg["text"]).split())
            if len(text) > 180:
                text = text[:177] + "..."
            return f"builder says: {text}"
    return f"builder is {status}."


async def _send_builder(text: str) -> None:
    # in a thread, so the blocking HTTP call never stalls Pixel's audio
    await asyncio.to_thread(_http, "POST", "/api/send", {"to": "builder", "text": text})


@function_tool
async def build_app(spec: str) -> str:
    """Send a detailed app spec to the builder agent.

    Args:
        spec: purpose, every sketched element with its label and position, behaviour, colours if drawn
    """
    try:
        await _send_builder("BUILD: " + spec)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return f"Could not reach the builder: {e}"
    return "Build request sent to builder."


@function_tool
async def request_change(description: str) -> str:
    """Send a change request for the built app to the builder agent.

    Args:
        description: exact change, including the element, its current look, and where it is
    """
    try:
        await _send_builder("CHANGE: " + description)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return f"Could not reach the builder: {e}"
    return "Change request sent to builder."


@function_tool
async def project_status() -> str:
    """Check whether the builder is working and what it last reported."""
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
            keyterms=["Pixel", "Finanzamt", "Magistrat", "Meldezettel", "FinanzOnline", "ID Austria"],
        )
    )
    await session.start(
        agent=Agent(
            instructions=INSTRUCTIONS,
            tools=[],
        ),
        room=ctx.room,
    )
    await session.generate_reply(
        instructions="Greet the user as Pixel. Say you are an AI. Ask them to hold an official letter up to the camera."
    )


if __name__ == "__main__":
    cli.run_app(server)
