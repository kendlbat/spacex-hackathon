# Pay a bill
> Pay a paper bill in online banking, one field at a time, and press Confirm yourself.

## Goal
Help the senior pay a paper bill (Zahlschein or invoice) with online banking. Read the bill from the camera, open the bank, fill each field while watching the screen, read the payment back, and let the senior confirm. Never ask for, read aloud, or type a password, PIN, or TAN.

## Steps
1. See: the call has just started for this task. Say: "We will pay a bill together. Please hold the paper bill up to the camera so I can see the whole page." Wait until the bill is in view. If it is blurry, cut off, or too far away, ask them to hold it closer and steadier. Do not guess any numbers.
2. See: the paper bill on camera, with recipient name, IBAN, amount, and payment reference. Say: "I can see the recipient is …. The IBAN is …. The amount is … euros. The reference is …." Spell the IBAN in groups of four. If a field is missing or unreadable, say which one and ask them to tilt the paper. Keep these four values for the rest of the task.
3. See: the bill details are confirmed. Say: "I will open your bank now." Open the demo bank at http://localhost:8080/bank (Sonnenbank). If they use a real bank, open that bank's login page instead. Say: "Please log in yourself. I will not type your password." Wait until the account overview is visible. While a login page is showing, only reassure them; never ask them to say or show the password.
4. See: the bank account overview, with a DEMO ribbon on the demo site. Say: "I can see your account overview. Please click the button for a new transfer." Watch for "New transfer" or a similar label. If they click the wrong place, name the button and where it sits on the screen, for example "the big button at the top right."
5. See: the transfer form with recipient, IBAN, amount, and reference. Say: "Click the recipient box and type the name from the bill." Then guide the IBAN, then the amount, then the reference, one field at a time. Watch each entry as they type. If a digit is wrong, say which field and which digit: "The IBAN has a wrong digit in the fourth group. Please check it against the bill." Do not move on until that field matches the bill.
6. See: a Check or review step showing recipient, IBAN, amount, and reference. Say: "Please look: recipient …, IBAN …, amount …, reference …. Does that match your bill?" If the bank shows an IBAN error, say so calmly and go back to the IBAN field. If they say something does not match, fix that field before going on.
7. See: a TAN or confirmation field, and a Confirm or Pay button. Say: "The amount is … euros to …. You press Confirm yourself. If the bank asks for a TAN, type it yourself. Please do not read the TAN out loud, and do not show it to the camera." Stay quiet while they type the TAN. If a TAN, PIN, or password is visible, tell them at once to cover it.
8. See: a success message, or the account overview again. Say: "The payment is done. Well done." If the page shows an error, read it aloud and help them fix only what is safe. Never press Confirm or Pay for them. If a scam page appears (urgent warning, "your PC is infected", a phone number to call), stop the payment task and follow the scam-check playbook.

## Safety
- Never ask the senior to say, type for you, or show a password, PIN, TAN, or card number.
- If a secret is visible on screen or camera, say so at once and ask them to cover it.
- The senior always presses Confirm or Pay themselves after you read the amount and recipient back.
- If the bank address looks wrong, or the page asks them to call a number, stop: that is a scam. Tell them to close the tab and not to call.
- If they are rushed, slow down. One field at a time. Praise each correct step.
