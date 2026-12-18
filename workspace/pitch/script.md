# Enkl pitch video script

Record this on the demo laptop. Capture the screen, with Enkl's voice in the recording, and show the paper bill. Real footage only. No slides, no title card, no music under the speech. Cut at 2:00.

The four beats below are the pitch. Do not add a look-up question, a pharmacy, or the researcher.

The main script is **111 spoken words**. At about 140 words a minute that is about 48 seconds of speech inside a 2:00 picture. The limit is 270 spoken words and 2:00. Speaker labels (Narrator, Enkl) are not spoken and are not counted.

Enkl's lines are the lines to aim for. If Percept-1 says the same step in other words, keep the live take. Do not dub a different voice and call it Enkl. If a step is missing, add the short line from this script after Enkl stops, and cut a pause so the export stays at or under 2:00.

One optional caption, not spoken, during the bill: "Enkl sees the screen and the camera, live."

## Main script (2:00)

| Time | On screen | Spoken words |
| --- | --- | --- |
| 0:00-0:15 | Older hands at a laptop, stuck. A browser is open on the unused Sonnenbank overview. The printed Stadtwerke Demo electricity bill is beside the keyboard. | Narrator: My grandma waits a week for me to visit, just to pay one bill online. |
| 0:15-1:00 | Enkl home. The heading greets her and asks how it can help. Icon tiles. One tap on Pay a bill starts the call. The paper bill fills the camera: Stadtwerke Demo, € 87,40, IBAN AT79 2011 1000 1234 5678, reference SWD-2026-184392. Sonnenbank opens, DEMO ribbon, "Good afternoon, Maria Huber." Enkl types the transfer. The fourth IBAN group shows 1235, the page says the IBAN does not look right, then 1235 goes back to 1234. She types a 6-digit demo TAN without saying it and presses Confirm. "Payment confirmed in this demo." | Enkl: Hold the paper bill up to the camera.<br>Enkl: I can see Stadtwerke Demo. 87 euros 40. The IBAN starts A T 7 9.<br>Enkl: I will open the bank now. I will not type your password.<br>Enkl: Click the IBAN box. I will type it from the bill.<br>Enkl: Stop. That digit is wrong. I will fix it.<br>Enkl: You type the TAN yourself. Then you press Confirm. |
| 1:00-1:40 | The fake alert fills the shared browser. Red page: "Your computer is infected", phone 0000 000 000. The Call support now button is not pressed. The tab closes. Back on the Enkl home, a finger taps the Call family tile. One tap starts the call. A meet.jit.si tab opens. | Enkl: That's a scam. Don't call.<br>Enkl: I will close that page.<br>Enkl: Tap Call family. I am starting the video call. |
| 1:40-2:00 | Enkl home. The name and the mark fill the screen. Hands rest. Cut at 2:00. | Narrator: Enkl sees, talks and helps, built today with Mazed Percept-1 and Grok Build. |

Spoken-word check: 15 + 64 + 19 + 13 = 111. The 0:15 row is 8 + 15 + 12 + 11 + 9 + 9 = 64. The 9 words "Stop. That digit is wrong. I will fix it." are spoken only when the fourth group is actually wrong. If Enkl typed 1234 the first time, that row is 55 and the total is 102. The 1:00 row is 5 + 5 + 9 = 19.

## Shot list

Have these windows ready before you press record. Capture one screen. Switch windows. Do not film a slide.

| Time | Window | URL | What you do |
| --- | --- | --- | --- |
| 0:00-0:15 | Hands and laptop | (bank may already be open, unused) | Bill on the desk. She looks stuck. Narrator only. |
| 0:15-0:30 | Enkl | http://localhost:8090 | Icon tiles. Tap Pay a bill. That one tap starts the call. Hold the bill to the camera. If the browser asks to share the screen, share the browser window and click Allow. |
| 0:30-1:00 | Sonnenbank, shared | http://localhost:8080/bank | Let Enkl open the bank and type. Click the IBAN box when Enkl asks, and leave the cursor there. Fourth group on the bill is 1234. If the field shows 1235, wait for Enkl to say so and to type 1234. Do not invent a wrong digit if 1234 is already there. She types any 6 digits for the TAN, does not say them, and presses Confirm. |
| 1:00-1:15 | Scam page, shared | http://localhost:8080/scam | The page comes up in the shared window. Do not press Call support now. After the scam line, let Enkl close the tab. |
| 1:15-1:40 | Enkl, then Jitsi | http://localhost:8090 | Press Stop so the tiles show again. Tap Call family. That tap starts a new call, and Enkl opens a meet.jit.si room. |
| 1:40-2:00 | Enkl home | http://localhost:8090 | Leave Jitsi. End on the name and the mark. |

The bill prop is a printout of http://localhost:8080/bill.html, or a phone photo of that page taken before you record. A phone's own localhost is the phone, not this laptop, so do not load localhost:8080 on the phone during the take.

## Recording checklist

Before you record:

- [ ] Demo sites: `cd workspace/site && node serve.mjs`. These load: http://localhost:8080/bank, http://localhost:8080/scam, http://localhost:8080/bill.html.
- [ ] App: `cd workspace/app && node serve.mjs`. http://localhost:8090 shows icon tiles, including Pay a bill and Call family.
- [ ] Voice: `cd workspace/voice && uv run python agent.py dev`. The terminal shows the worker registered. Then leave it running.
- [ ] One rehearsal of Pay a bill, then Stop, so screen share is already allowed. One rehearsal of Call family, then close the Jitsi tab.
- [ ] Screen recorder includes system audio. Enkl is heard from the laptop speakers.
- [ ] Printed bill, or a phone showing a saved photo of the bill page.
- [ ] Sticky note. Wrong IBAN, if a digit fails: `AT79 2011 1000 1235 5678`. Correct fourth group on the bill: `1234`. Amount `87,40`. Recipient `Stadtwerke Demo GmbH`. Reference `SWD-2026-184392`.
- [ ] On this Linux laptop the app opens pages with the macOS `open` command, and typing uses macOS keystrokes. If the bank, the typing, or the Jitsi tab does not appear, you click and you type, and you keep that in the shot. Enkl still does not get a dubbed voice.
- [ ] Scam URL ready in the address bar or as a bookmark, not already visible.

During the take:

- [ ] Speak the narrator lines at a steady pace, about 140 words a minute. Leave the spare time in each row for clicks and for Enkl typing.
- [ ] Do not say a password, PIN, or TAN. Type any 6 digits for the demo TAN and do not read them out.
- [ ] Enkl types the IBAN. You click the box. You do not paste the IBAN unless the keystrokes never land.
- [ ] The hand on camera presses Confirm. Enkl does not.
- [ ] Do not press Call support now.
- [ ] After the scam line, Stop, then tap Call family. Skip the researcher. No pharmacy question.
- [ ] If Enkl talks past the slot, stop the take or mute and cut. Keep the Confirm press, the scam line, and the family call.

After the take:

- [ ] Export is 2:00 or under.
- [ ] Enkl's voice is audible over the room.
- [ ] The scam number on screen is 0000 000 000.
- [ ] No TAN is spoken.
- [ ] The family call is a meet.jit.si tab, not a slide.

## 30-second fallback

Use this if the voice agent or the camera fails during a live demo. Narrator only. Click the pages yourself. Do not wait for Enkl to speak. Same pictures, no slides. **63 spoken words**, about 27 seconds of speech inside 30 seconds.

| Time | On screen | Spoken words |
| --- | --- | --- |
| 0:00-0:08 | Enkl home at http://localhost:8090. Icon tiles. A finger taps Pay a bill. | Narrator: My grandma waits a week for me to visit, just to pay one bill online. |
| 0:08-0:17 | Bill in frame (print or phone photo). Then http://localhost:8080/bank: IBAN typed, a wrong digit if it shows, the digit fixed, Confirm pressed by hand. | Narrator: Enkl reads the bill, opens the bank, and types the IBAN. It catches a wrong digit. She presses Confirm. |
| 0:17-0:24 | http://localhost:8080/scam, tab closed, then tap Call family. A meet.jit.si tab. | Narrator: That's a scam. Don't call. One tap on Call family, and Enkl starts the video call. |
| 0:24-0:30 | Enkl home. The name and the mark. | Narrator: Enkl sees, talks and helps, built today with Mazed Percept-1 and Grok Build. |

Spoken-word check: 15 + 19 + 16 + 13 = 63.
