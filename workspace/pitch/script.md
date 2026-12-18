# Enkl pitch video script

Record this on the demo laptop. Capture the screen, with Enkl's voice in the recording, and show the paper bill. Real footage only. No slides, no title card, no music under the speech.

The main script is **200 spoken words**. At about 140 words a minute that is about 86 seconds of speech inside a 2:00 picture. The limit is 270 spoken words and 2:00. Speaker labels (Narrator, Senior, Enkl) are not spoken and are not counted.

Enkl's lines are the lines to aim for. If Percept-1 says the same step in other words, keep the live take. Do not dub a different voice and call it Enkl. If a step is missing, add the short line from this script after Enkl stops, and cut a pause so the export stays at or under 2:00.

One optional caption, not spoken, during the bill: "Enkl sees the screen and the camera, live."

## Main script (2:00)

| Time | On screen | Spoken words |
| --- | --- | --- |
| 0:00-0:14 | Older hands at a laptop. A browser is open on the unused Sonnenbank overview. The printed Stadtwerke Demo electricity bill is beside the keyboard. | Narrator: My grandma can pay a bill at the counter in two minutes. Online, she waits until I visit. Older people get stuck the same way, and scammers look for them. |
| 0:14-0:24 | Enkl home, full screen. Heading: "Good afternoon. What would you like to do?" Big cards, including Pay a bill. A finger taps Pay a bill. | Narrator: This is Enkl. One big button. It sees the screen and the camera, and talks you through the task. |
| 0:24-0:40 | Enkl call. Large status, live captions, camera preview, red Stop button. The paper bill fills the camera: Stadtwerke Demo, € 87,40, IBAN AT79 2011 1000 1234 5678, reference SWD-2026-184392. | Senior: Please help me pay this bill.<br>Enkl: Hold the paper bill up to the camera. I can see Stadtwerke Demo. The amount is 87 euros 40. The IBAN starts A T 7 9. |
| 0:40-1:02 | Shared browser on Sonnenbank. DEMO ribbon. "Good afternoon, Maria Huber." Click New transfer. Recipient Stadtwerke Demo GmbH, amount 87,40, reference SWD-2026-184392. IBAN typed wrong in the fourth group: AT79 2011 1000 1235 5678. The page says "This IBAN does not look right. Please check each digit and try again." Change 1235 back to 1234. Check. The person types a 6-digit demo TAN without saying it and presses Confirm. "Payment confirmed in this demo." | Enkl: I can see the bank. I will not type your password. Click New transfer. Type the IBAN from the bill. Stop. That digit is wrong. Check the bill and fix it. You press Confirm yourself. |
| 1:02-1:18 | The shared browser opens the fake alert. Red page: "Your computer is infected", phone 0000 000 000. Captions show Enkl. A hand closes the tab. The Call support now button is not pressed. | Enkl: That is a scam. Don't call. Close the tab.<br>Narrator: When the page is wrong, Enkl notices first. |
| 1:18-1:36 | Still in the Enkl call, the senior asks. Cut to the harness: a message to the researcher, then the reply. Cut back to Enkl's captions. If the reply is late, Enkl says it does not know yet. If the reply is in, Enkl reads one short sentence of the real closing time instead of "I do not know yet." | Senior: When does the pharmacy on Mariahilfer Straße close?<br>Enkl: I am looking that up now.<br>Narrator: A Grok agent answers in the background.<br>Enkl: Here is what I found. I do not know yet. |
| 1:36-1:50 | The harness window, or the four real folders side by side: workspace/app, workspace/voice, workspace/tasks, workspace/site. If those build agents are not still in the harness, show the folders. Do not stage a fake agent list. | Narrator: Four Grok Build agents built this in parallel today: the app, the voice, the playbooks, and the demo sites. Percept-1 sees and talks. |
| 1:50-2:00 | Enkl home again. The name and the mark fill the screen. Hands rest. Cut at 2:00. | Narrator: Enkl. Nobody should have to wait for a visit to pay a bill. |

Spoken-word check: 30 + 19 + 32 + 35 + 17 + 31 + 23 + 13 = 200.

## Shot list

Have these windows ready before you press record. Capture one screen. Switch windows. Do not film a slide.

| Time | Window | URL | What you do |
| --- | --- | --- | --- |
| 0:00-0:14 | Hands and laptop | (bank may already be open, unused) | Bill on the desk. Narrator only. |
| 0:14-0:24 | Enkl | http://localhost:8090 | Tap Pay a bill. |
| 0:24-0:40 | Enkl call | http://localhost:8090 | Hold the bill to the camera. If the browser asks to share the screen, share the browser window and click Allow. |
| 0:40-1:02 | Sonnenbank, shared | http://localhost:8080/bank | If the bank does not open on its own, click this URL when Enkl says it can see the bank. Paste the wrong IBAN, fix the fourth group, press Confirm. |
| 1:02-1:18 | Scam page, shared | http://localhost:8080/scam | Open this URL in the shared window. Close the tab after Enkl warns. Do not press Call support now. |
| 1:18-1:28 | Enkl call | http://localhost:8090 | Ask the pharmacy question out loud. |
| 1:28-1:36 | Harness | http://localhost:3001 | Show the question sent to researcher and the reply. |
| 1:36-1:50 | Harness or files | http://localhost:3001 | Show the researcher, then the four folders app, voice, tasks, site. |
| 1:50-2:00 | Enkl home | http://localhost:8090 | End on the name. |

The bill prop is a printout of http://localhost:8080/bill.html, or a phone photo of that page taken before you record. A phone's own localhost is the phone, not this laptop, so do not load localhost:8080 on the phone during the take.

## Recording checklist

Before you record:

- [ ] Harness: `cd grok-orchestrator && PORT=3001 npm start`. An agent named `researcher` is in the list at http://localhost:3001.
- [ ] Demo sites: `cd workspace/site && node serve.mjs`. These load: http://localhost:8080/bank, http://localhost:8080/scam, http://localhost:8080/bill.html.
- [ ] App: `cd workspace/app && node serve.mjs`. http://localhost:8090 shows the big cards.
- [ ] Voice: `cd workspace/voice && uv run python agent.py dev`. The terminal shows the worker registered. Then leave it running.
- [ ] One rehearsal of Pay a bill, then Stop, so screen share is already allowed.
- [ ] Screen recorder includes system audio. Enkl is heard from the laptop speakers.
- [ ] Printed bill, or a phone showing a saved photo of the bill page.
- [ ] Sticky note, wrong IBAN: `AT79 2011 1000 1235 5678`. Correct fourth group on the bill: `1234`. Amount `87,40`. Recipient `Stadtwerke Demo GmbH`. Reference `SWD-2026-184392`.
- [ ] On this Linux laptop the app opens URLs with the macOS `open` command. If nothing pops up, you click http://localhost:8080/bank yourself. Keep that click in the shot.
- [ ] Scam URL ready in the address bar or as a bookmark, not already visible.

During the take:

- [ ] Speak the narrator lines at a steady pace, about 140 words a minute. Leave the spare time in each row for clicks.
- [ ] The senior lines can be the same person, spoken a bit slower.
- [ ] Do not say a password, PIN, or TAN. Type any 6 digits for the demo TAN and do not read them out.
- [ ] Do not press Confirm for the story. The hand on camera presses it.
- [ ] For the pharmacy line, use the researcher's real answer if it arrives, in one short sentence (about 8 words). Drop "I do not know yet." Do not invent a closing time. If there is no reply, say the scripted line.
- [ ] If Enkl talks past the slot, stop the take or mute and cut. Keep the wrong IBAN digit, the Confirm press, and the scam warning.

After the take:

- [ ] Export is 2:00 or under.
- [ ] Enkl's voice is audible over the room.
- [ ] The scam number on screen is 0000 000 000.
- [ ] No TAN is spoken.

## 30-second fallback

Use this if the voice agent, the camera, or the researcher fails during a live demo. Narrator only. Click the pages yourself. Do not wait for Enkl to speak. Same pictures, no slides. **65 spoken words**, about 28 seconds of speech inside 30 seconds.

| Time | On screen | Spoken words |
| --- | --- | --- |
| 0:00-0:09 | Enkl home at http://localhost:8090. A finger taps Pay a bill. | Narrator: Enkl is one big button. It sees the screen and the camera, and talks an older person through the task. |
| 0:09-0:20 | Bill in frame (print or phone photo). Then http://localhost:8080/bank: wrong IBAN, the error, the digit fixed, Confirm pressed by hand. | Narrator: It reads the paper bill, opens the demo bank, and catches a wrong IBAN digit. The person presses Confirm. Enkl never types the password. |
| 0:20-0:30 | http://localhost:8080/scam, then the tab closed. A short look at http://localhost:3001, or at the four folders. | Narrator: A scam page comes up. Do not call. Questions go to a Grok researcher. Four Grok Build agents built this today. |

Spoken-word check: 20 + 24 + 21 = 65.
