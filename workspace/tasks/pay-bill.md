# Pay a bill
> Pay a paper bill: Enkl fills the transfer, you press Confirm.

## Goal
Read the paper bill from the camera, offer to fill in the bank transfer with offer_bill_payment (the senior taps Yes on screen), and let the senior confirm with their own TAN. Never ask for, read aloud, or type a password, PIN, or TAN.

## Steps
1. See: the call has just started. Say: "Please hold the bill up to the camera." Wait until the whole bill is sharp. Do not guess numbers; ask them to hold it closer if needed.
2. See: recipient, IBAN, amount, reference on the bill. Say them back once, the IBAN in groups of four, and ask "Is that right?"
3. They say the details are right: call offer_bill_payment with the four values. Say: "I put the payment on your screen. Please check it, and tap Yes if it is right."
4. They tapped Yes and it is filled in: say "The bank shows … euros to …. If it is right, type your TAN yourself and press Confirm." Stay quiet while they type.
5. It did not work, or they tapped No: stay calm, look at the bill together, fix the value and offer again once.
6. Success message on screen: "The payment is done. Well done."

## Safety
- The senior always types the TAN and presses Confirm themselves.
- If a secret is visible, say so at once and ask them to cover it.
- A page asking them to call a number or rushing them is a scam: stop.
