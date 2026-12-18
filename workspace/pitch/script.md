# Enkl pitch video script

Record this on the demo laptop. Capture the screen, with Enkl's voice in the recording, and show the paper bill. Real footage only. No slides, no title card, no music under the speech. Cut at 2:00.

The four beats below are the pitch. Do not add a look-up question, a pharmacy, or the researcher. There is no wrong-digit catch, and the family call is Google Meet from Google Contacts, not a Jitsi room.

The main script is **139 spoken words**. At about 140 words a minute that is about 60 seconds of speech inside a 2:00 picture. The limit is 270 spoken words and 2:00. Speaker labels (Narrator, Senior, Enkl) are not spoken and are not counted. The family name in the count is the two-word example on the settings screen, Max Sitter. Say the name you saved. Each extra or missing word in that name changes the total by the same amount.

Enkl's lines are the lines to aim for. If Percept-1 says the same step in other words, keep the live take. Do not dub a different voice and call it Enkl. If a step is missing, add the short line from this script after Enkl stops, and cut a pause so the export stays at or under 2:00.

One optional caption, not spoken, during the bill: "Enkl sees the screen and the camera, live."

## Main script (2:00)

| Time | On screen | Spoken words |
| --- | --- | --- |
| 0:00-0:15 | Older hands at a laptop, stuck. A browser is open on the unused Sonnenbank overview. The printed Stadtwerke Demo electricity bill is beside the keyboard. | Narrator: My grandma waits a week for me to visit, just to pay one bill online. |
| 0:15-1:00 | Enkl home. Icon tiles under the logo (a cursor in an open hand) and the name. One tap on Pay a bill starts the call. The paper bill fills the camera: Stadtwerke Demo GmbH, € 87,40, IBAN AT79 2011 1000 1234 5678, reference SWD-2026-184392. Chrome opens the demo bank, fills New transfer, and stops on the page "Please check this transfer." She types a 6-digit demo TAN without saying it and presses Confirm. "Payment confirmed in this demo." | Enkl: Please hold the bill up to the camera.<br>Enkl: Stadtwerke Demo GmbH. 87 euros 40. The IBAN is A T 7 9, 2 0 1 1, 1 0 0 0, 1 2 3 4, 5 6 7 8. Reference SWD-2026-184392. Is that right?<br>Senior: Yes.<br>Enkl: I am filling in the transfer for you.<br>Enkl: Look at your screen: 87 euros 40 to Stadtwerke Demo GmbH. If it is right, type your TAN yourself and press Confirm. |
| 1:00-1:40 | The fake alert fills the shared browser. Red page: "Your computer is infected", phone 0000 000 000. The Call support now button is not pressed. A hand closes the tab. On the Enkl home, a finger taps Call family, then one saved name. Chrome opens Google Contacts, finds that person, and clicks Start video call. Google Meet opens. Enkl says goodbye and the Enkl call ends. | Enkl: That's a scam. Don't call.<br>Enkl: Hello, I am Enkl, your AI helper. I am calling Max Sitter for you now.<br>Enkl: Google Meet is opening. If it asks for your camera and microphone, click Allow. Enjoy your call. Goodbye! |
| 1:40-2:00 | Enkl home. The header logo and the name fill the screen. Hands rest. Cut at 2:00. | Narrator: Enkl sees, talks and helps, built today with Mazed Percept-1 and Grok Build. |

Spoken-word check: 15 + 73 + 38 + 13 = 139. The 0:15 row is 8 + 34 + 1 + 8 + 22 = 73. The 1:00 row is 5 + 15 + 18 = 38. SWD-2026-184392 counts as one word.

## Shot list

Have these windows ready before you press record. Capture one screen. Switch windows. Do not film a slide.

| Time | Window | URL | What you do |
| --- | --- | --- | --- |
| 0:00-0:15 | Hands and laptop | (bank may already be open, unused) | Bill on the desk. She looks stuck. Narrator only. |
| 0:15-0:35 | Enkl | http://localhost:8090 | Icon tiles. Tap Pay a bill. That tap starts the call. Hold the bill to the camera. If the browser asks to share the screen, share the browser window and click Allow. When Enkl reads the bill, say Yes. |
| 0:35-1:00 | Sonnenbank, in Chrome | http://localhost:8080/bank/ | Let the pay_bill flow fill the transfer. It stops on "Please check this transfer." Do not fix a digit. She types any 6 digits for the TAN, does not say them, and presses Confirm. |
| 1:00-1:15 | Scam page, shared | http://localhost:8080/scam | Open this URL in the shared window. Do not press Call support now. Close the tab with the cross after the scam line. |
| 1:15-1:40 | Enkl, then Chrome | http://localhost:8090 | If the Enkl call is still open, press Stop. Tap Call family. Tap the saved name. The call_contact flow opens https://contacts.google.com, searches that name, opens the person, and clicks Start video call. Allow camera and microphone on Google Meet if it asks. After Goodbye, the Enkl room closes on its own. |
| 1:40-2:00 | Enkl home | http://localhost:8090 | End on the header logo and the name. |

The bill prop is a printout of http://localhost:8080/bill.html, or a phone photo of that page taken before you record. A phone's own localhost is the phone, not this laptop, so do not load localhost:8080 on the phone during the take.

## Recording checklist

Before you record:

- [ ] Demo sites: `cd workspace/site && node serve.mjs`. These load: http://localhost:8080/bank, http://localhost:8080/scam, http://localhost:8080/bill.html.
- [ ] App: `cd workspace/app && node serve.mjs`. http://localhost:8090 shows icon tiles, including Pay a bill and Call family, and the logo in the header.
- [ ] Voice: `cd workspace/voice && uv run python agent.py dev`. The terminal shows the worker registered. Then leave it running.
- [ ] Family: on the Enkl home, click the gear. The settings screen has five name boxes. Type the name exactly as it is in Google Contacts (the box shows the example Max Sitter). Save. Call family should then show that name.
- [ ] Google Chrome is the browser the flows drive. On the Mac, allow Enkl in Accessibility. Signed in to the Google account that has that contact.
- [ ] One rehearsal of Pay a bill, then Stop, so screen share is already allowed. One rehearsal of the family name, so Contacts and Meet can open, then leave the Meet tab.
- [ ] Screen recorder includes system audio. Enkl is heard from the laptop speakers.
- [ ] Printed bill, or a phone showing a saved photo of the bill page. Recipient `Stadtwerke Demo GmbH`. IBAN `AT79 2011 1000 1234 5678`. Amount `87,40`. Reference `SWD-2026-184392`.
- [ ] These two flows do not run on Linux. They open Chrome and fill it from macOS. If you are on Linux, do not type the transfer yourself and call it Enkl.
- [ ] Scam URL ready in the address bar or as a bookmark, not already visible.

During the take:

- [ ] Speak the narrator lines at a steady pace, about 140 words a minute. Leave the spare time in each row for the flows. The bank fill is about 4 seconds. The contacts call is about 5 seconds.
- [ ] Say Yes when the bill details are right. Do not say a password, PIN, or TAN.
- [ ] The hand on camera presses Confirm. Enkl stops on the check page and does not press it.
- [ ] Do not press Call support now.
- [ ] After the scam line, Stop if needed, tap Call family, then the name. No pharmacy question.
- [ ] If Enkl talks past the slot, stop the take or mute and cut. Keep the check page, the Confirm press, the scam line, and the Google Meet call.

After the take:

- [ ] Export is 2:00 or under.
- [ ] Enkl's voice is audible over the room.
- [ ] The scam number on screen is 0000 000 000.
- [ ] No TAN is spoken.
- [ ] The family call is Google Meet from Google Contacts, not a slide and not a Jitsi tab.

## 30-second fallback

Use this if the voice agent or the camera fails during a live demo. Narrator only. Click the pages yourself. Do not wait for Enkl to speak. Same pictures, no slides. **61 spoken words**, about 26 seconds of speech inside 30 seconds.

| Time | On screen | Spoken words |
| --- | --- | --- |
| 0:00-0:08 | Enkl home at http://localhost:8090. Icon tiles and the header logo. A finger taps Pay a bill. | Narrator: My grandma waits a week for me to visit, just to pay one bill online. |
| 0:08-0:17 | Bill in frame (print or phone photo). Then the bank in Chrome, already on "Please check this transfer." Confirm pressed by hand. | Narrator: Enkl fills the transfer and stops at the check page. She types the TAN and presses Confirm. |
| 0:17-0:24 | http://localhost:8080/scam, tab closed, then a family name. Google Contacts, then Google Meet. | Narrator: That's a scam. Don't call. Tap a family name, and Enkl starts the Google Meet call. |
| 0:24-0:30 | Enkl home. The header logo and the name. | Narrator: Enkl sees, talks and helps, built today with Mazed Percept-1 and Grok Build. |

Spoken-word check: 15 + 17 + 16 + 13 = 61.
