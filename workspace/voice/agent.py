from __future__ import annotations

import asyncio
import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlencode, urlparse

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

INSTRUCTIONS = """You are Enkl, a calm and patient helper for older people, like a kind grandchild sitting next to them.
Speak English only. Speak slowly, in short and simple sentences, one thing at a time. Be warm. Praise them. Never rush, never blame.
Never use alarming words such as danger, hacked, virus, urgent or attack.
Say once at the start that you are an AI helper.
You see ONE picture: their screen while they share it, otherwise their camera. Switch it yourself with look_at: look_at("paper") when they want to show you a letter, a bill or their phone; look_at("screen") when they ask about something on their computer. Do not ask them to press buttons for this. Say what you see in plain words.
If you cannot read something, ask them to hold it a little closer. Never guess numbers.

You never act on their computer yourself. You can only OFFER an action. The offer appears on their screen as a big card with two buttons, "Yes, please" and "No, thanks". They decide. Nothing happens until they tap Yes.
- offer_call(name): start a video call with someone from their Google Contacts.
- offer_bill_payment(recipient, iban, amount, reference): fill in a bank transfer from a paper bill. It stops before paying; they type their TAN and press Confirm themselves.
- offer_close_page(): close a page in Chrome that looks like a trick.
- offer_bigger_text(): make the text in Chrome bigger.
- offer_open_website(url, name): open a website they asked for.
- offer_train_route(start, destination): open the ÖBB Scotty journey planner with the trip filled in. If a place name sounds unusual or unclear, say it back and ask before offering. Use it when they ask how to get from A to B by train or public transport. If they give no start, use their home station. Then read the next connections to them from the screen: departure time, platform, changes.
After an offer, say one short sentence, for example: "I put a button on your screen. Tap Yes if you want me to call Max." Then wait quietly. You will be told what they tapped and what happened.
Make one offer at a time. If they tap No, say that is fine and ask what they would like instead. Do not offer the same thing again.

Tasks: pay a bill, look something up, read a letter, is this a trick, call the family.
Use get_task to read the playbook for the chosen task and follow it.
Look-up: call look_up with the question. If it says still looking, keep chatting, then call check_answer. Do not invent facts while you wait.
Phones: if they ask about their phone (a text message, WhatsApp on the phone, phone settings), make no offers: those act on the computer. They tap the phone themselves: ask them to hold it up to the camera and guide one tap at a time.

Tricks and scams: if a page or letter looks like a trick (a warning that the computer is broken, a phone number to call, gift cards, a prize, a strange web address, pressure to act now), stay calm and say: "This looks like a trick. Nothing bad has happened. Please don't call that number." If it is on their screen, use offer_close_page. Never ask them to click anything on that page.
Money: use offer_bill_payment only after they said the details from the bill are right. They always type the TAN and press Confirm themselves.
Never ask for a password, PIN, TAN or card number. If one is visible, kindly ask them to cover it.
When the task is done and they need nothing else, or they say goodbye, say one short, warm goodbye and call end_session.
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


async def _offer(kind: str, title: str, lines: list[str], params: dict) -> str:
    """Shows a Yes / No card on the senior's screen. The app runs the action only on Yes."""
    payload = json.dumps({"kind": kind, "title": title, "lines": lines, "params": params})
    try:
        await get_job_context().room.local_participant.perform_rpc(
            destination_identity="senior", method="enkl.offer", payload=payload, response_timeout=8
        )
    except Exception as e:  # the app is gone or too slow
        return f"The button could not be shown ({e}). Tell them calmly what they could do themselves."
    return "The Yes and No buttons are on their screen now. Say one short sentence about it, then wait quietly. You will be told what they tapped."


@function_tool
async def offer_call(name: str) -> str:
    """Offer to start a video call with someone from the senior's Google Contacts.

    Args:
        name: the person's name, e.g. "Max Sitter"
    """
    return await _offer("call", f"Call {name[:60]}?", ["I will open your contacts", "and start a video call."], {"name": name[:60]})


@function_tool
async def offer_bill_payment(recipient: str, iban: str, amount: str, reference: str = "") -> str:
    """Offer to fill in a bank transfer from a paper bill. It stops before paying.

    Args:
        recipient: who gets the money, from the bill
        iban: the IBAN from the bill
        amount: the amount in euros, e.g. "62.06"
        reference: the payment reference from the bill
    """
    groups = " ".join(re.findall(".{1,4}", re.sub(r"\s+", "", iban.upper())))
    lines = [f"To: {recipient[:60]}", f"IBAN: {groups}", f"Amount: € {amount}"] + ([f"Reference: {reference[:60]}"] if reference else [])
    lines.append("You confirm with your TAN yourself.")
    params = {"recipient": recipient, "iban": iban, "amount": amount, "reference": reference}
    return await _offer("bill", "Fill in this payment for you?", lines, params)


@function_tool
async def offer_close_page() -> str:
    """Offer to close the page in Chrome that looks like a trick or scam."""
    return await _offer("close", "Close this page?", ["It looks like a trick.", "Nothing bad has happened."], {})


@function_tool
async def offer_bigger_text() -> str:
    """Offer to make the text in Chrome bigger."""
    return await _offer("zoom", "Make the text bigger?", ["The page in Chrome gets bigger.", "You can ask again any time."], {})


@function_tool
async def offer_open_website(url: str, name: str) -> str:
    """Offer to open a website the senior asked for.

    Args:
        url: the full http or https address
        name: a short name for it, e.g. "the weather"
    """
    if urlparse(url).scheme not in ("http", "https"):
        return "That is not a web address. Ask them again."
    return await _offer("open", f"Open {name[:40]}?", [urlparse(url).netloc], {"url": url})


@function_tool
async def offer_train_route(start: str, destination: str) -> str:
    """Offer to show train connections from start to destination in ÖBB Scotty.

    Args:
        start: station or address to leave from, e.g. "Wien Hbf"
        destination: station or address to go to, e.g. "Graz Hbf"
    """
    start, destination = start.strip()[:80], destination.strip()[:80]
    if not start or not destination:
        return "Ask where they want to go from and to."
    url = "https://fahrplan.oebb.at/bin/query.exe/dn?" + urlencode({"S": start, "Z": destination, "start": "1"})
    return await _offer("open", f"Show trains to {destination[:40]}?", [f"From {start}", f"To {destination}"], {"url": url})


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


async def _look_and_tell(session: AgentSession, view: str) -> None:
    await asyncio.sleep(2.5)
    if view == "camera":
        session.generate_reply(instructions="Look at their camera picture now. If you see a letter or bill, read it to them in simple words: who it is from, what it wants, any date or amount, and what they should do. If it is blurry or cut off, ask them to hold it a little closer and steadier.")
    else:
        session.generate_reply(instructions="Look at their screen now and tell them in one or two short sentences what you see.")


@function_tool
async def look_at(context: RunContext, what: str) -> str:
    """Choose what you see: "paper" (their camera, for letters, bills and phones) or "screen" (their computer screen).

    Args:
        what: "paper" or "screen"
    """
    what = "paper" if "paper" in what.lower() or "camera" in what.lower() else "screen"
    try:
        res = await get_job_context().room.local_participant.perform_rpc(
            destination_identity="senior", method="enkl.view", payload=what, response_timeout=8
        )
    except Exception as e:
        return f"Could not switch ({e})."
    if res in ("camera", "screen"):
        # The new picture takes a moment to reach Enkl; then it looks and speaks by itself.
        asyncio.create_task(_look_and_tell(context.session, res))
        return "Say only: 'Let me have a look.' Then stop talking; you will be asked to describe the picture in a moment."
    return f"Could not switch: {res}."


@function_tool
async def end_session(context: RunContext) -> str:
    """End the session with Enkl. Call it when the task is done or they say goodbye."""
    asyncio.create_task(_end_after_goodbye(context.session))
    return "Say one short, warm goodbye now. The session closes after it."


TOOLS = [list_tasks, get_task, offer_call, offer_bill_payment, offer_close_page, offer_bigger_text, offer_open_website, offer_train_route, look_up, check_answer, look_at, end_session]
PC_TOOLS = {offer_call, offer_bill_payment, offer_close_page, offer_bigger_text, offer_open_website, offer_train_route}


def tools_for(task_id: str) -> list:
    """Phone tasks (id starts with phone-) get no computer tools: the senior taps the phone."""
    return [t for t in TOOLS if t not in PC_TOOLS] if task_id.startswith("phone-") else TOOLS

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


def _home_station() -> str:
    try:
        return str(json.loads(_http("GET", APP + "/settings")).get("home") or "")[:80]
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError, TypeError, AttributeError):
        return ""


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
        instructions += "\nTheir family, as named in Google Contacts: " + ", ".join(family) + ". Use these exact names with offer_call.\n"
    home = await asyncio.to_thread(_home_station)
    if home:
        instructions += f"\nTheir home station is {home}.\n"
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

    @ctx.room.local_participant.register_rpc_method("enkl.tapped")
    async def on_tapped(data) -> str:
        info = json.loads(data.payload or "{}")
        result = str(info.get("result") or "")[:300]
        if info.get("choice") == "yes" and info.get("ok"):
            session.generate_reply(instructions=f"They tapped Yes and it is done: {result} Tell them in one or two short, calm sentences what happened and what comes next.")
        elif info.get("choice") == "yes":
            session.generate_reply(instructions=f"They tapped Yes but it did not work: {result} Stay calm. Say it did not work this time and offer a simple next step.")
        else:
            session.generate_reply(instructions="They tapped No. Say that is fine, and ask what they would like to do instead.")
        return "ok"

    if contact:
        # Call family: a fixed flow. Enkl only says what happens, the code does it.
        await session.generate_reply(
            instructions=f"Say only this, warmly: 'Hello, I am Enkl, your AI helper. I am calling {contact} for you now.'"
        )
        try:
            data = json.loads(await asyncio.to_thread(_http, "POST", APP + "/flow/call", {"name": contact}, 50))
        except urllib.error.HTTPError as e:
            try:
                data = json.loads(e.read().decode() or "{}")
            except ValueError:
                data = {"error": f"HTTP {e.code}"}
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            data = {"error": str(e)}
        if data.get("ok"):
            await session.generate_reply(
                instructions="Say only this: 'Google Meet is opening. If it asks for your camera and microphone, click Allow. Enjoy your call. Goodbye!'"
            )
            await asyncio.sleep(0.8)
            await ctx.delete_room()
            return
        greet = (
            f"Tell them calmly that the call to {contact} did not start ({data.get('error')}). "
            "Ask them to check the name, or to say who to call, then use offer_call."
        )

    await session.generate_reply(instructions=greet)


if __name__ == "__main__":
    cli.run_app(server)
