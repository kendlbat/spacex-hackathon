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
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, RunContext, cli, function_tool, get_job_context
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
Use get_task to read the playbook for the chosen task and follow it.
You do things on their computer only through these fixed flows. Never describe clicking or typing yourself; start the flow and tell them in one short sentence:
- call_contact(name): opens their Google Contacts, finds the person and starts a Google Meet video call. Use it as soon as they say who to call.
- pay_bill(recipient, iban, amount, reference): fills a transfer in the bank and stops at the check page. They type the TAN and press Confirm themselves.
- open_website(url): open a page they ask for.
- close_scam_page(): closes the scam page that is open in Chrome right now.
- control_pc(action): zoom in or out when text is small, scroll up or down, go back, close a tab.
Do not ask permission for a flow they asked for; start it straight away. Never say you will do something and then wait.
Never type passwords, PINs or TANs. Never confirm a payment.
Phones: if they ask about their phone (their smartphone, a text message, WhatsApp on the phone, phone settings), never start a flow and never use open_website or control_pc: those act on the computer, and close a tab could end this call. They tap the phone themselves: ask them to hold it up to the camera and guide one tap at a time.
When the task is finished (the call has started, the payment is done, the question is answered) and they need nothing else, say one short goodbye and call end_session. Also call end_session when they say goodbye or that they are done.

Look-up: call look_up with the question. If it says still looking, keep chatting, then call check_answer. Do not invent facts while you wait.

Safety, always:
Never ask them to say or show a password, PIN, TAN or card number.
If a password, PIN, TAN or card number is visible, say so at once and tell them to cover it.
They always press the final Confirm or Pay button themselves, after you read the amount and recipient back.
Scam on their screen (urgency, a remote-support number, gift cards, a wrong web address, "your PC is infected"): call close_scam_page at once, without asking. Then tell them calmly: "That was a scam. I closed it. Do not call that number." Never ask them to click anything on a scam page.
"""

_lookup_after_t = 0
_lookup_pending = False


def _http(method: str, url: str, payload: dict | None = None, timeout: float = HTTP_TIMEOUT_S) -> str:
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        url,
        data=data,
        headers={"content-type": "application/json"} if payload is not None else {},
        method=method,
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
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


async def _post_app(path: str, payload: dict, timeout: float = HTTP_TIMEOUT_S) -> dict:
    try:
        body = await asyncio.to_thread(_http, "POST", APP + path, payload, timeout)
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


@function_tool
async def call_contact(name: str) -> str:
    """Start a Google Meet video call with a person from the senior's Google Contacts.

    Args:
        name: the person's name as the senior said it, e.g. "Max Sitter" or "Max"
    """
    data = await _post_app("/flow/call", {"name": name}, timeout=50)
    return data.get("result") if data.get("ok") else f"Could not start the call: {data.get('error')}"


@function_tool
async def pay_bill(recipient: str, iban: str, amount: str, reference: str = "") -> str:
    """Fill a bank transfer from a paper bill and stop at the check page. The senior confirms.

    Args:
        recipient: who gets the money, from the bill
        iban: the IBAN from the bill
        amount: the amount in euros, e.g. "62.06"
        reference: the payment reference from the bill
    """
    data = await _post_app(
        "/flow/transfer",
        {"recipient": recipient, "iban": iban, "amount": amount, "reference": reference},
        timeout=50,
    )
    return data.get("result") if data.get("ok") else f"Could not fill the transfer: {data.get('error')}"


async def _end_after_goodbye(session: AgentSession) -> None:
    """Close the room once Enkl has finished its goodbye (at most 20 s)."""
    spoke = False
    end = time.monotonic() + 20
    while time.monotonic() < end:
        if session.agent_state == "speaking":
            spoke = True
        elif spoke and session.agent_state == "listening":
            break
        await asyncio.sleep(0.3)
    await asyncio.sleep(0.8)
    await get_job_context().delete_room()


@function_tool
async def close_scam_page() -> str:
    """Close the scam page that is open in Chrome right now. Use it at once when you see a scam on their screen."""
    data = await _post_app("/flow/close-tab", {})
    return (data.get("result") + " Tell them it was a scam and that they are safe.") if data.get("ok") else f"Could not close it: {data.get('error')}. Tell them to click the small cross on the tab."


@function_tool
async def end_session(context: RunContext) -> str:
    """End the session with Enkl. Call it when the task is done or they say goodbye."""
    asyncio.create_task(_end_after_goodbye(context.session))
    return "Say one short, warm goodbye now. The session closes after it."


TOOLS = [list_tasks, get_task, call_contact, pay_bill, open_website, control_pc, look_up, check_answer, close_scam_page, end_session]
PC_TOOLS = {call_contact, pay_bill, open_website, control_pc, close_scam_page}


def tools_for(task_id: str) -> list:
    """Phone tasks (id starts with phone-) get no computer tools: the senior taps the phone."""
    return [t for t in TOOLS if t not in PC_TOOLS] if task_id.startswith("phone-") else TOOLS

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


# Keep 2 processes warm: a cold start costs 3.5 to 6 s per call (dev default is 0).
server = AgentServer(num_idle_processes=2)


def _remote_contact(participant) -> str:
    attrs = getattr(participant, "attributes", None) or {}
    return re.sub(r"[^\w .'-]", "", str(attrs.get("contact") or "")).strip()[:60]


def _family_names() -> list[str]:
    try:
        return [str(n) for n in json.loads(_http("GET", APP + "/family"))][:10]
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, TypeError):
        return []


def _remote_task_id(participant) -> str:
    attrs = getattr(participant, "attributes", None) or {}
    return str(attrs.get("task") or "").strip()


@server.rtc_session()
async def entrypoint(ctx: JobContext):
    await ctx.connect()
    participant = await ctx.wait_for_participant()
    task_id = _remote_task_id(participant)
    playbook = read_task(task_id) if task_id else ""
    contact = _remote_contact(participant)
    instructions = INSTRUCTIONS
    family = await asyncio.to_thread(_family_names)
    if family:
        instructions += "\nTheir family, as named in Google Contacts: " + ", ".join(family) + ". Use these exact names with call_contact.\n"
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
                "WhatsApp",
                "Bluetooth",
                "Wi-Fi",
            ],
        )
    )
    await session.start(
        agent=Agent(instructions=instructions, tools=tools_for(task_id)),
        room=ctx.room,
    )
    keep_flowing(session)

    if contact:
        # Call family: a fixed flow. Enkl only says what happens, the code does it.
        await session.generate_reply(
            instructions=f"Say only this, warmly: 'Hello, I am Enkl, your AI helper. I am calling {contact} for you now.'"
        )
        data = await _post_app("/flow/call", {"name": contact}, timeout=50)
        if data.get("ok"):
            await session.generate_reply(
                instructions="Say only this: 'Google Meet is opening. If it asks for your camera and microphone, click Allow. Enjoy your call. Goodbye!'"
            )
            await asyncio.sleep(0.8)
            await ctx.delete_room()
            return
        greet = (
            f"Tell them calmly that the call to {contact} did not start ({data.get('error')}). "
            "Ask them to check the name, or to say who to call, then use call_contact."
        )

    await session.generate_reply(instructions=greet)


if __name__ == "__main__":
    cli.run_app(server)
