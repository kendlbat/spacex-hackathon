# Enkl: submission draft and pitch script

Draft for https://cursoraustria.com/submit (open until 18:00; one per team; the repo must be **public**).
The form has ~7 project questions and 3–4 about Grok Build. The exact questions are only visible after GitHub sign-in, so these are answers to the likely ones. Fix the facts once the demo runs.

Scoring: agent capability 30%, usefulness & impact 25%, use of Grok Build 15%, creativity 15%, demo & pitch 15%.

## Project

**Name:** Enkl

**One-liner:** The patient AI grandchild that sees your screen and talks you through everyday digital tasks.

**Problem:** Older people are being left behind by digital-only services: online banking, government letters, booking a doctor, video calls with family. When they get stuck, they wait days for a grandchild to visit, or they get help from the wrong person: scammers. Phone-support and "remote support" scams target exactly this group.

**What it does:** The senior presses one big button. Enkl sees their screen and camera live and talks them through the task step by step, in short, calm sentences: "Now click the blue button at the top right. Yes, that one."
- Reads a paper bill held up to the camera and guides the bank transfer field by field. It catches a wrong IBAN digit as it is typed.
- Spots a fake "your PC is infected, call support" page the moment it appears, and calms the senior down.
- Answers "look something up" questions with a background Grok research agent.
- Opens the right website for them.
- Never asks for or reads out passwords, PINs or TANs. The senior always confirms a payment themselves.

**Who it's for:** Seniors who want to stay independent, and the families who currently do this help by phone.

**How it works (tech):**
- **Mazed Percept-1** (full-duplex voice + vision, in a LiveKit room) is Enkl: it watches screen share and camera and talks in real time, with tool calls into our code.
- **Task playbooks** (pay a bill, look something up, read a letter, scam check, video call) tell Enkl what to watch for at each step.
- **A Grok agent harness** runs a `researcher` agent that answers look-up questions in the background.
- **A senior-first web app:** huge buttons, live captions, one red Stop button.
- Demo websites (a fictional bank and a scam page) make the demo safe and repeatable.

**What's next:** German and more languages (Percept-1 is English-only in beta), a phone-call entry point, a family dashboard ("Mum paid the electricity bill today"), more playbooks.

## Built with Grok Build

**How did you use Grok Build?** The whole project was built by Grok Build agents working in parallel, in our own multi-agent harness:
- One human acted as team lead and wrote a brief with owners and fixed contracts.
- Four Grok Build agents each owned one folder: app, voice agent, task playbooks, demo sites. They built their parts in parallel and reported back.
- At runtime a Grok agent (`researcher`) is part of the product.

**What worked well:**
- Headless `grok -p` turns made it easy to run several agents at once.
- Clear folder ownership and contracts meant agents didn't overwrite each other.
- Fast iteration: <fill in: e.g. we pivoted twice and rebuilt in under an hour>.

**What was hard:** <fill in honestly: e.g. live voice + screen share latency, Percept-1 is English-only, coordinating agents across two laptops>.

**Share of code written by Grok Build:** <fill in, e.g. "nearly all; humans wrote the brief and reviewed">.

## Pitch video script (max 2:00)

Record on the demo laptop: screen capture with Enkl's voice audible, plus a phone shot of the paper bill.

| Time | Picture | Words |
| --- | --- | --- |
| 0:00–0:15 | Older hands at a laptop, an online-banking login | "My grandma can pay a bill at the bank counter in two minutes. Online, it takes her a week: she waits until I visit. Millions of older people are stuck like this, and scammers know it." |
| 0:15–0:25 | Enkl home screen, big cards | "This is Enkl, the patient grandchild that's always there. One big button." |
| 0:25–1:00 | Tap "Pay a bill", hold the paper bill to the camera, Enkl reads it out; demo bank, Enkl guides field by field and catches the wrong IBAN digit | Let Enkl's voice carry this part. One overlay line: "Enkl sees the screen and the camera, live." |
| 1:00–1:20 | Fake virus page pops up; Enkl: "That's a scam. Don't call. Close the tab." | "And when something's wrong, Enkl notices first." |
| 1:20–1:35 | "When does the pharmacy close?" → answer a few seconds later | "Questions go to a Grok research agent in the background." |
| 1:35–1:50 | Quick montage: agents working in the harness UI, the repo | "Built today by four Grok Build agents in parallel, with Mazed Percept-1 as Enkl's eyes and voice." |
| 1:50–2:00 | Enkl logo, "Enkl: the patient grandchild." | "Enkl. Nobody should need to wait for a visit to pay a bill." |

Rules: under 2:00, no slides, real footage only (the organisers: "No pitch decks. No slideware.").

## Before submitting

- [ ] Repo is public (kendlbat: Settings → Danger zone → Change visibility). Check first that no secrets were ever committed.
- [ ] README explains Enkl and how to run it.
- [ ] Video uploaded (unlisted YouTube or Drive with link access), link works in a private window.
- [ ] Demo runs end to end on the demo laptop.
