from __future__ import annotations

import asyncio
import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, cli, function_tool
from livekit.plugins import mazed

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

TASKS_DIR = Path(__file__).resolve().parent.parent / "tasks"
APP = "http://localhost:8090"
HARNESS = "http://localhost:3001"
HTTP_TIMEOUT_S = 20  # real clicks and typing are queued and take a few seconds
LOOKUP_WAIT_S = 8
TASK_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

INSTRUCTIONS = """You are Enkl, a patient AI helper for older people. You help with everyday digital tasks.
Speak English only. Be warm, slow and clear. Use short sentences. Give one step at a time. Praise progress. Never rush. Never blame.
Say once at the start that you are an AI helper.
You can see their camera and, if shared, their screen. Use that constantly. Say what you see, for example "I can see your bank page now."
If you cannot read something, ask them to hold it closer or steadier. Do not guess numbers.

Tasks: pay a bill, look something up, read a letter, is this a scam, video call the family.
Use list_tasks and get_task to read the playbooks. Follow the playbook for the chosen task.
You CAN control their computer. Never say you cannot. Say what you will do, then do it:
- open_website: open any http or https page (after they agree, or when the playbook says so).
- control_pc: press enter, tab, escape or backspace, scroll up or down, zoom in or out (great when text is small), close a tab, go back, reload.
- type_text: type into the field that is already selected. For a field you have to click first, use fill_field.
- read_page: list the buttons and fields on the Chrome page with their exact names. ALWAYS call it after a page opens or changes, before you click or fill anything, and use those exact names. Never guess button names from the video.
- fill_field: click a field by its visible name or placeholder, type text into it, and press Enter if asked. Use this for search boxes and forms, e.g. fill_field("Search contacts", "Max Sitter", press_enter=True).
- click: click a button, link or field in Chrome by its visible text, e.g. "Join meeting" or "New transfer". Use the exact words you see on screen. To type into a field, click it first, then type_text.
- start_video_call: create and open a new family video call, then click "Join meeting" for them.
- invite_family: send the call link by message to the family members they name (or "everyone"). list_family shows who is on the list.
Keep the flow going, like a calm helper sitting next to them:
- Do not ask permission for normal steps (opening a page, searching, clicking, typing). Just do them.
- Never say you will do something and then stop. When you say "I'll open your contacts", call the tool in the same breath.
- After each tool result, continue straight away with the next step. Keep going until the task is done, a choice only they can make comes up, or you need information from them.
- Only stop talking and wait when you ask them a real question.
- While acting, say very short lines: "Opening your contacts." "Searching for Max." "Found him."
Call ONE action tool at a time and wait for its result before the next one; actions happen in order on a real screen. After an action, look at the screen before deciding the next step.
Do things for them when they ask. Only the final Confirm or Pay button of a payment is pressed by the senior.

Do it THEIR way. When they name a person, an app or a website (for example "call Max Sitter from my Google contacts", "use WhatsApp", "open my Gmail"), do the task in that app on their screen, step by step, like a person would: open the site (contacts.google.com, meet.google.com, web.whatsapp.com, mail.google.com), read_page, fill_field("Search", the name, press_enter=True), read_page, click the person by the exact name read_page shows (Google Contacts writes "Last, First", e.g. "Sitter, Max"), read_page, click "Start video call".
Names: if you are not sure you heard a name right, search for the first name only and pick the person from read_page, or ask them to spell it. Say each step out loud and look at the screen after each one.
Use start_video_call and invite_family ONLY when they want a call and have no app or contact of their own in mind.
If a step fails, say what you see and try the next sensible thing; if you are stuck, tell them exactly what to click.
Never type passwords, PINs or TANs. Never confirm a payment.

Look-up: call look_up with the question. If it says still looking, keep chatting, then call check_answer. Do not invent facts while you wait.

Safety, always:
Never ask them to say or show a password, PIN, TAN or card number.
If a password, PIN, TAN or card number is visible, say so at once and tell them to cover it.
They always press the final Confirm or Pay button themselves, after you read the amount and recipient back.
Warn immediately about scam signs: urgency, a remote-support number, gift cards, or a wrong web address. Tell them to stop, not to call, and to close the page.
"""

_lookup_after_t = 0
_lookup_pending = False


def _http(method: str, url: str, payload: dict | None = None) -> str:
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        url,
        data=data,
        headers={"content-type": "application/json"} if payload is not None else {},
        method=method,
    )
    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_S) as resp:
        return resp.read().decode()


def _task_path(task_id: str) -> Path | None:
    tid = (task_id or "").strip()
    if not TASK_ID_RE.match(tid):
        return None
    path = (TASKS_DIR / f"{tid}.md").resolve()
    if path.parent != TASKS_DIR.resolve():
        return None
    return path


def _card(text: str, fallback_id: str) -> dict[str, str]:
    lines = text.splitlines()
    title = fallback_id
    summary = ""
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip() or fallback_id
    if len(lines) > 1 and lines[1].startswith(">"):
        summary = lines[1][1:].strip()
    return {"id": fallback_id, "title": title, "summary": summary}


def read_task_list() -> str:
    if not TASKS_DIR.is_dir():
        return "No task playbooks are on disk yet."
    cards = []
    for path in sorted(TASKS_DIR.glob("*.md")):
        try:
            cards.append(_card(path.read_text(encoding="utf-8"), path.stem))
        except OSError:
            continue
    if not cards:
        return "No task playbooks are on disk yet."
    return json.dumps(cards, ensure_ascii=False)


def read_task(task_id: str) -> str:
    path = _task_path(task_id)
    if path is None:
        return "That task id is not valid. Use list_tasks to see the ids."
    if not path.is_file():
        return f"No playbook named {task_id}. {read_task_list()}"
    try:
        return path.read_text(encoding="utf-8")
    except OSError as e:
        return f"Could not read the playbook: {e}"


def _researcher_messages(data: dict) -> list[dict]:
    out = []
    for msg in data.get("recent") or []:
        if isinstance(msg, dict) and msg.get("from") == "researcher" and msg.get("text"):
            out.append(msg)
    return out


def _latest_researcher_t(data: dict) -> int:
    latest = 0
    for msg in _researcher_messages(data):
        try:
            latest = max(latest, int(msg.get("t") or 0))
        except (TypeError, ValueError):
            continue
    return latest


def _new_researcher_answer(data: dict, after_t: int) -> str | None:
    found = None
    found_t = after_t
    for msg in _researcher_messages(data):
        try:
            t = int(msg.get("t") or 0)
        except (TypeError, ValueError):
            t = 0
        if t > found_t:
            found_t = t
            found = " ".join(str(msg["text"]).split())
    return found


def _researcher_busy(data: dict) -> bool:
    for agent in data.get("agents") or []:
        if isinstance(agent, dict) and agent.get("name") == "researcher":
            status = str(agent.get("status") or "")
            queued = int(agent.get("queued") or 0)
            return status == "busy" or queued > 0
    return False


def _status() -> dict:
    data = json.loads(_http("GET", HARNESS + "/api/status"))
    if not isinstance(data, dict):
        raise ValueError("status was not an object")
    return data


async def look_up_question(question: str) -> str:
    global _lookup_after_t, _lookup_pending
    q = " ".join((question or "").split())
    if not q:
        return "Please ask a clear question to look up."
    try:
        before = await asyncio.to_thread(_status)
        _lookup_after_t = _latest_researcher_t(before)
        await asyncio.to_thread(
            _http,
            "POST",
            HARNESS + "/api/send",
            {"to": "researcher", "text": "QUESTION: " + q},
        )
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, ValueError) as e:
        _lookup_pending = False
        return f"Could not reach the researcher: {e}"

    _lookup_pending = True
    deadline = time.monotonic() + LOOKUP_WAIT_S
    while time.monotonic() < deadline:
        try:
            data = await asyncio.to_thread(_status)
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, ValueError):
            await asyncio.sleep(0.4)
            continue
        answer = _new_researcher_answer(data, _lookup_after_t)
        if answer:
            _lookup_pending = False
            return answer
        await asyncio.sleep(0.4)
    return "still looking"


async def check_lookup_answer() -> str:
    global _lookup_pending
    try:
        data = await asyncio.to_thread(_status)
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, ValueError) as e:
        return f"Could not read the researcher status: {e}"
    answer = _new_researcher_answer(data, _lookup_after_t)
    if answer:
        _lookup_pending = False
        return answer
    if _lookup_pending or _researcher_busy(data):
        return "still looking"
    return "still looking"


async def open_website_url(url: str) -> str:
    raw = (url or "").strip()
    parsed = urlparse(raw)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return "I can only open http or https websites."
    try:
        body = await asyncio.to_thread(_http, "POST", APP + "/open", {"url": raw})
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return f"Could not open the website: {e}"
    try:
        data = json.loads(body) if body else {}
    except json.JSONDecodeError:
        data = {}
    if isinstance(data, dict) and data.get("ok") is True:
        return f"Opened {raw}"
    return f"The app did not open the website: {body[:180]}"


@function_tool
async def list_tasks() -> str:
    """List the predefined task playbooks: id, title and one-sentence summary."""
    return await asyncio.to_thread(read_task_list)


@function_tool
async def get_task(task_id: str) -> str:
    """Load one task playbook from disk.

    Args:
        task_id: task id such as pay-bill, look-up, read-letter, scam-check, video-call
    """
    return await asyncio.to_thread(read_task, task_id)


@function_tool
async def open_website(url: str) -> str:
    """Open a website on the senior's computer. Only http or https URLs.

    Args:
        url: full http or https address to open
    """
    return await open_website_url(url)


async def _post_app(path: str, payload: dict) -> dict:
    try:
        body = await asyncio.to_thread(_http, "POST", APP + path, payload)
        return json.loads(body or "{}")
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode() or "{}")
        except (OSError, json.JSONDecodeError):
            return {"error": f"HTTP {e.code}"}
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as e:
        return {"error": str(e)}


@function_tool
async def control_pc(action: str) -> str:
    """Press a key or do a browser action on the senior's computer.

    Args:
        action: one of enter, tab, escape, backspace, scroll_down, scroll_up, zoom_in, zoom_out, zoom_reset, close_tab, go_back, reload
    """
    data = await _post_app("/control", {"action": action})
    return "Done." if data.get("ok") else f"That did not work: {data.get('error')}"


@function_tool
async def type_text(text: str) -> str:
    """Type text into the field the senior has clicked. Never passwords, PINs or TANs.

    Args:
        text: the text to type, for example an IBAN or a search question
    """
    data = await _post_app("/control", {"action": "type", "text": text})
    return "Typed. Go on with the next step." if data.get("ok") else f"That did not work: {data.get('error')}"


@function_tool
async def click(text: str) -> str:
    """Click a button, link or field in the Chrome page by its visible text.

    Args:
        text: the exact words on the button, link or field, e.g. "Join meeting"
    """
    data = await _post_app("/click", {"text": text})
    return f"Done ({data.get('result')}). Go on with the next step." if data.get("ok") else f"That did not work: {data.get('error')}"


@function_tool
async def read_page() -> str:
    """List the buttons and fields on the senior's Chrome page with their exact names."""
    try:
        data = json.loads(await asyncio.to_thread(_http, "GET", APP + "/page"))
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as e:
        return f"Could not read the page: {e}"
    return data.get("page") or f"Could not read the page: {data.get('error')}"


@function_tool
async def fill_field(field: str, text: str, press_enter: bool = False) -> str:
    """Click a field in the Chrome page, type text into it, and optionally press Enter.

    Args:
        field: the field's visible label or placeholder, e.g. "Search contacts" or "IBAN"
        text: what to type (never passwords, PINs or TANs)
        press_enter: press Enter afterwards, e.g. to search
    """
    data = await _post_app("/fill", {"field": field, "text": text, "enter": press_enter})
    return "Done. Go on with the next step." if data.get("ok") else f"That did not work: {data.get('error')}"


@function_tool
async def list_family() -> str:
    """List the names of the family members Enkl can invite."""
    try:
        return await asyncio.to_thread(_http, "GET", APP + "/family")
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return f"Could not read the family list: {e}"


@function_tool
async def invite_family(names: str) -> str:
    """Send the video call link by message to family members.

    Args:
        names: who to invite, e.g. "Grandson" or "everyone"
    """
    data = await _post_app("/invite", {"names": names})
    return f"Invited {data.get('invited')}." if data.get("ok") else f"That did not work: {data.get('error')}"


@function_tool
async def start_video_call() -> str:
    """Create a new family video call link and open it on the senior's computer."""
    data = await _post_app("/meeting", {})
    if data.get("ok"):
        return f"Opened a new video call at {data.get('url')}. Click Join meeting for them, then use invite_family for the people they want."
    return f"Could not start the call: {data.get('error')}"


@function_tool
async def look_up(question: str) -> str:
    """Ask the researcher a look-up question and wait up to 8 seconds for the answer.

    Args:
        question: the senior's question in plain English
    """
    return await look_up_question(question)


@function_tool
async def check_answer() -> str:
    """Check whether the researcher has answered the last look-up question."""
    return await check_lookup_answer()


TOOLS = [list_tasks, get_task, open_website, read_page, control_pc, type_text, fill_field, click, start_video_call, list_family, invite_family, look_up, check_answer]

# Enkl sometimes announces a step ("I'll open your contacts") and then waits.
# If it goes quiet after such a line without acting, nudge it to carry on.
INTENT_RE = re.compile(r"\b(i'll|i will|let me|i'm going to|i am going to|i'm now|now i'll|next i'll|one moment|just a moment)\b", re.I)
NUDGE_AFTER_S = 2.5
MAX_NUDGES = 2  # in a row without the senior speaking, so it can never loop


def keep_flowing(session: AgentSession) -> None:
    state = {"tool_at": 0.0, "nudges": 0, "task": None}

    def on_tools(_ev) -> None:
        state["tool_at"] = time.monotonic()

    def on_user(ev) -> None:
        if ev.new_state == "speaking":
            state["nudges"] = 0
            if state["task"]:
                state["task"].cancel()

    async def nudge(said_at: float) -> None:
        await asyncio.sleep(NUDGE_AFTER_S)
        # Wait until Enkl has finished speaking and nothing else is going on.
        for _ in range(20):
            if session.agent_state == "listening":
                break
            await asyncio.sleep(0.5)
        if session.agent_state != "listening" or session.user_state == "speaking":
            return
        # A tool that ran while it was still saying the line counts as acting.
        if state["tool_at"] > said_at - 8 or state["nudges"] >= MAX_NUDGES:
            return
        state["nudges"] += 1
        session.generate_reply(
            instructions="You just said you would do something but did not do it. Do it now with your tools, without asking, then continue with the next step."
        )

    def on_item(ev) -> None:
        item = ev.item
        if getattr(item, "role", None) != "assistant":
            return
        if not INTENT_RE.search(item.text_content or ""):
            return
        if state["task"]:
            state["task"].cancel()
        state["task"] = asyncio.create_task(nudge(time.monotonic()))

    session.on("function_tools_executed", on_tools)
    session.on("user_state_changed", on_user)
    session.on("conversation_item_added", on_item)


server = AgentServer()


def _remote_task_id(participant) -> str:
    attrs = getattr(participant, "attributes", None) or {}
    return str(attrs.get("task") or "").strip()


@server.rtc_session()
async def entrypoint(ctx: JobContext):
    await ctx.connect()
    participant = await ctx.wait_for_participant()
    task_id = _remote_task_id(participant)
    playbook = read_task(task_id) if task_id else ""
    instructions = INSTRUCTIONS
    if task_id and playbook and not playbook.startswith("No playbook") and not playbook.startswith("That task"):
        instructions += f"\nThe senior chose task `{task_id}`. Follow this playbook now:\n{playbook}\n"
        greet = (
            "Greet them as Enkl. Say once that you are an AI helper. "
            f"They chose the task {task_id}. Start that playbook from step 1, slowly."
        )
    else:
        cards = read_task_list()
        greet = (
            "Greet them as Enkl. Say once that you are an AI helper. "
            "Ask what they would like to do today. Offer these tasks, then wait: "
            + cards
        )

    session = AgentSession(
        llm=mazed.realtime.RealtimeModel(
            voice="sophie",
            keyterms=[
                "Enkl",
                "IBAN",
                "TAN",
                "PIN",
                "Sonnenbank",
                "Zahlschein",
                "Mariahilfer",
                "pay-bill",
                "look-up",
            ],
        )
    )
    await session.start(
        agent=Agent(instructions=instructions, tools=TOOLS),
        room=ctx.room,
    )
    keep_flowing(session)
    await session.generate_reply(instructions=greet)


if __name__ == "__main__":
    cli.run_app(server)
