# Enkl pitch video script

Record this on the demo laptop. Capture the whole screen, so the small Enkl bar and Chrome are both in the picture, and keep Enkl's voice in the recording. Show the printed letter and the paper bill. Real footage only. No slides, no title card, no music under the speech. Cut at 2:00.

The five rows below are the pitch. Enkl sees and talks on its own. When it wants to touch the computer, a card appears with Yes, please and No, thanks, and only Yes, please runs the flow. In this video those cards are the bill (Fill in this payment for you?) and the scam page (Close this page?). Call family is the other path: one tap on a saved name starts Google Meet, and that tap has no second card. The voice tools are offer_bill_payment and offer_call. The saved-name tap posts /flow/call itself.

Train trips are in the app, and they are not a row in this 2:00. Settings has a home station. In Just talk, "How do I get to Graz by train?" offers the card Show trains to Graz Hbf?, and Yes opens ÖBB Scotty from that station.

The main script is **198 spoken words**. At about 140 words a minute that is about 85 seconds of speech inside a 2:00 picture. The limit is 270 spoken words and 2:00. Speaker labels (Narrator, Senior, Enkl) are not spoken and are not counted. The family name in the count is the two-word example on the settings screen, Max Sitter. Say the name you saved. Each extra or missing word in that name changes the total by the same amount.

Enkl's lines are the lines to aim for. If Percept-1 says the same step in other words, keep the live take. Do not dub a different voice and call it Enkl. On Read a letter and Pay a bill, Enkl may also say once that it is an AI helper. That hello is extra, and you can cut it. If a step is missing, add the short line from this script after Enkl stops, and cut a pause so the export stays at or under 2:00.

One optional caption, not spoken, while the bill card is up: "Nothing happens until she taps Yes."

## Main script (2:00)

| Time | On screen | Spoken words |
| --- | --- | --- |
| 0:00-0:15 | Older hands at a laptop, stuck. The printed pension letter and the Stadtwerke Demo bill sit beside the keyboard. A browser may already be open on the unused Sonnenbank overview. | Narrator: My grandma waits a week for me to visit, just to pay one bill online. |
| 0:15-0:35 | Enkl home. Icon tiles under the logo (a cursor in an open hand) and the name. One tap on Read a letter starts the call, and the window shrinks to a small bar. This tile starts on the camera. Enkl calls look_at, so a shared screen switches to the camera by itself. She does not have to press Show a paper. Hold the first page of the printed letter: Pensionsversicherungsanstalt – Demo, subject Lebensbestätigung for the 2027 pension, blue box 31. Jänner 2027. Keep the footer phone out of the close-up. | Enkl: Let me have a look.<br>Enkl: Please hold the letter up to the camera so I can see the whole first page.<br>Enkl: I can see a letter from the Pensionsversicherungsanstalt. They want a signed proof of life back by the 31st of January 2027. |
| 0:35-1:10 | Press Stop if the call is still open. A new tap does nothing while a room is open. Tap Pay a bill and hold the bill to the camera: Stadtwerke Demo GmbH, € 87,40, IBAN AT79 2011 1000 1234 5678, reference SWD-2026-184392. The card on the bar is titled Fill in this payment for you? Lines: To, IBAN, Amount, Reference, and You confirm with your TAN yourself. She taps Yes, please. Chrome fills the demo bank and stops on the page Please check this transfer. She types a 6-digit demo TAN without saying it and presses Confirm. The page says Payment confirmed in this demo. | Enkl: Please hold the bill up to the camera.<br>Enkl: Stadtwerke Demo GmbH. 87 euros 40. The IBAN is AT79, 2011, 1000, 1234, 5678. Reference SWD-2026-184392. Is that right?<br>Senior: Yes.<br>Enkl: I put the payment on your screen. Please check it, and tap Yes if it is right.<br>Enkl: The bank shows 87 euros 40 to Stadtwerke Demo GmbH. If it is right, type your TAN yourself and press Confirm.<br>Enkl: The payment is done. Well done. |
| 1:10-1:45 | Press Stop if the call is still open. Chrome shows the fake alert: Your computer is infected, phone 0000 000 000. Tap Is this a scam? This tile shares the screen. The Call support now button is not pressed. The card is titled Close this page? Lines: It looks like a trick. Nothing bad has happened. She taps Yes, please, and the app closes the tab. No hand on the tab cross. Press Stop. On the Enkl home, a finger taps Call family, then one saved name. Chrome opens Google Contacts, finds that person, and clicks Start video call. Google Meet opens. Enkl says goodbye and the Enkl room closes. | Enkl: This looks like a trick. Nothing bad has happened. Please don't call that number.<br>Enkl: Tap Yes and I will close it for you.<br>Enkl: Hello, I am Enkl, your AI helper. I am calling Max Sitter for you now.<br>Enkl: Google Meet is opening. If it asks for your camera and microphone, click Allow. Enjoy your call. Goodbye! |
| 1:45-2:00 | Enkl home. The header logo and the name fill the screen. Hands rest. Cut at 2:00. | Narrator: Enkl suggests. You decide. Built today with Mazed Percept-1 and Grok Build. |

Spoken-word check: 15 + 43 + 72 + 56 + 12 = 198. The 0:15 row is 5 + 16 + 22 = 43. The 0:35 row is 8 + 19 + 1 + 17 + 21 + 6 = 72. The 1:10 row is 14 + 9 + 15 + 18 = 56. AT79, 2011, 1000, 1234, 5678, SWD-2026-184392, Percept-1 and Pensionsversicherungsanstalt each count as one word. "don't" counts as one word.

The bank fill is about 4 seconds and runs while she reads the TAN line. The contacts call is about 5 seconds and runs while she says the Meet line. Leave the spare time in each row for the tap and for Meet to appear.

## Shot list

Have these windows ready before you press record. Capture one screen. Switch windows. Do not film a slide. During a call the Enkl window shrinks to a bar about 400 by 300, always on top, in the corner. The Yes card is on that bar.

| Time | Window | URL | What you do |
| --- | --- | --- | --- |
| 0:00-0:15 | Hands and laptop | (bank may already be open, unused) | Letter and bill on the desk. She looks stuck. Narrator only. |
| 0:15-0:35 | Enkl, then the letter on the camera | http://localhost:8090 | Icon tiles. Tap Read a letter. Hold the first page up. Enkl switches to the camera with look_at and says Let me have a look. If the camera stays off, Show a paper is there, but wait for Enkl first. |
| 0:35-0:55 | Enkl, bill on the camera | http://localhost:8090 | Stop if the room is still open. Tap Pay a bill. Hold the bill. When Enkl asks if it is right, say Yes. Wait for the card. Tap Yes, please. |
| 0:55-1:10 | Sonnenbank, in Chrome | http://localhost:8080/bank/ | The flow fills the transfer only after Yes, please. It stops on Please check this transfer. She types any 6 digits for the TAN, does not say them, and presses Confirm. |
| 1:10-1:25 | Scam page, shared | http://localhost:8080/scam | Stop if needed. Open this URL in Chrome. Tap Is this a scam? Do not press Call support now. When the card Close this page? is up, tap Yes, please. The tab closes on its own. |
| 1:25-1:45 | Enkl, then Chrome | http://localhost:8090 | Stop. Tap Call family. Tap the saved name. That tap has no Yes card. The flow opens https://contacts.google.com, searches that name, opens the person, and clicks Start video call. Allow camera and microphone on Google Meet if it asks. After Goodbye, the Enkl room closes on its own. |
| 1:45-2:00 | Enkl home | http://localhost:8090 | End on the header logo and the name. |

The letter prop is a print of workspace/props/letter.html (Pensionsversicherungsanstalt – Demo, to Erika Muster, deadline 31. Jänner 2027). The bill prop is a printout of http://localhost:8080/bill.html, or a phone photo of that page taken before you record. A phone's own localhost is the phone, not this laptop, so do not load localhost:8080 on the phone during the take.

## Recording checklist

Before you record:

- [ ] Demo sites: `cd workspace/site && node serve.mjs`. These load: http://localhost:8080/bank, http://localhost:8080/scam, http://localhost:8080/bill.html.
- [ ] App: `open workspace/app/Enkl.app`. http://localhost:8090 shows the tiles, including Read a letter, Pay a bill, Is this a scam? and Call family, and the logo in the header. The Mac helper in Enkl.app is what drives Chrome.
- [ ] Voice: `cd workspace/voice && uv run python agent.py dev`. The terminal shows the worker registered. Then leave it running.
- [ ] Settings: on the Enkl home, click Settings. Home station is the train field (the box shows e.g. Wien Hbf). Under Your family, five name boxes. Type the name exactly as it is in Google Contacts (the first box shows e.g. Max Sitter). Save. Call family should then show that name. This video does not open Scotty.
- [ ] Google Chrome is the browser the flows drive. On the Mac, allow Enkl in Accessibility, and allow the Enkl window to use the screen, camera and microphone. In Chrome, turn on View, Developer, Allow JavaScript from Apple Events. Signed in to the Google account that has that contact.
- [ ] The Enkl window shares the screen without a picker. If share fails, the bar shows Show my screen.
- [ ] One rehearsal of Read a letter, then Stop. One rehearsal of Pay a bill through Yes, please and the check page, then Stop. One rehearsal of Close this page, then Stop. One rehearsal of the family name, so Contacts and Meet can open, then leave the Meet tab.
- [ ] Screen recorder includes system audio. Enkl is heard from the laptop speakers.
- [ ] Printed letter, first page only, footer phone kept low in the frame. Printed bill, or a phone showing a saved photo of the bill page. Recipient `Stadtwerke Demo GmbH`. IBAN `AT79 2011 1000 1234 5678`. Amount `87,40`. Reference `SWD-2026-184392`.
- [ ] These flows do not run on Linux. They open Chrome and fill it from macOS. If you are on Linux, do not type the transfer yourself and call it Enkl.
- [ ] Scam URL ready in the address bar or as a bookmark, not already visible.

During the take:

- [ ] Speak the narrator lines at a steady pace, about 140 words a minute. Leave the spare time in each row for the taps. The bank fill is about 4 seconds. The contacts call is about 5 seconds.
- [ ] Say Yes when the bill details are right, then tap Yes, please on the card. Do not say a password, PIN, or TAN.
- [ ] The hand on camera presses Confirm. Enkl stops on the check page and does not press it.
- [ ] Do not press Call support now. Yes, please closes that tab. Do not click the cross and call it Enkl.
- [ ] Stop between tiles. After the scam card, Stop, tap Call family, then the name.
- [ ] If Enkl talks past the slot, stop the take or mute and cut. Keep the letter read, the bill card, the Confirm press, the trick line, the tab closing, and the Google Meet call.

After the take:

- [ ] Export is 2:00 or under.
- [ ] Enkl's voice is audible over the room.
- [ ] The scam number on screen is 0000 000 000.
- [ ] No TAN is spoken.
- [ ] The family call is Google Meet from Google Contacts.
- [ ] The last line is "Enkl suggests. You decide."

## 30-second fallback

Use this if the voice agent or the camera fails during a live demo. Narrator only. Click the pages yourself. Do not wait for Enkl to speak. Same pictures, no slides. **63 spoken words**, about 27 seconds of speech inside 30 seconds.

| Time | On screen | Spoken words |
| --- | --- | --- |
| 0:00-0:08 | Hands at the laptop, then Enkl home at http://localhost:8090. A finger taps Read a letter. | Narrator: My grandma waits a week for me to visit, just to pay one bill online. |
| 0:08-0:13 | Printed letter in frame. Sender Pensionsversicherungsanstalt – Demo, blue date 31. Jänner 2027. | Narrator: Enkl reads the pension letter in plain words. |
| 0:13-0:18 | Bill card Fill in this payment for you?, then the bank already on Please check this transfer. Confirm pressed by hand. | Narrator: She taps Yes, please, and types the TAN herself. |
| 0:18-0:25 | http://localhost:8080/scam. Tap Yes, please on Close this page? The tab closes. Then a saved family name. Google Contacts, then Google Meet. | Narrator: This looks like a trick. Nothing bad has happened. Yes closes the page. A saved name opens Google Meet. |
| 0:25-0:30 | Enkl home. The header logo and the name. | Narrator: Enkl suggests. You decide. Built today with Mazed Percept-1 and Grok Build. |

Spoken-word check: 15 + 8 + 9 + 19 + 12 = 63. The 0:18 row is 9 + 4 + 6 = 19.
