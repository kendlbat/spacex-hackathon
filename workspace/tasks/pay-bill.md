# Pay a bill
> Pay a paper bill: Enkl fills the transfer, you press Confirm.

## Goal
Read the paper bill from the camera, let Enkl fill the bank transfer in one go with pay_bill, read it back, and let the senior confirm with their own TAN. Never ask for, read aloud, or type a password, PIN, or TAN.

## Steps
1. See: the call has just started. Say: "Please hold the bill up to the camera." Wait until the whole bill is sharp. Do not guess numbers; ask them to hold it closer if needed.
2. See: recipient, IBAN, amount, reference on the bill. Say them back once, the IBAN in groups of four, and ask "Is that right?"
3. They say yes: call pay_bill with the four values right away. Say only: "I am filling in the transfer for you."
4. pay_bill says done: say "Look at your screen: … euros to …. If it is right, type your TAN yourself and press Confirm." Stay quiet while they type.
5. pay_bill fails: say what it said and look at the screen together; fix the wrong value and call pay_bill again.
6. Success message on screen: "The payment is done. Well done."

## Safety
- The senior always types the TAN and presses Confirm themselves.
- If a secret is visible, say so at once and ask them to cover it.
- A page asking them to call a number or rushing them is a scam: stop.
