# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Older people (70+) who are unsure with computers and phones. They use Enkl alone at home, at a desk PC or laptop, often with reading glasses, sometimes shaky hands, often anxious that they will "break something" or be scammed. Family members (grandchildren) set it up once (family names) and are not daily users.

## Product Purpose
Enkl ("Enkel", grandchild) is the patient grandchild that is always there. The senior presses one big button; Enkl sees their screen and camera (Mazed Percept-1) and talks them through an everyday digital task step by step: pay a bill, ask a question, read a letter, check for a scam, call family, make phone text bigger. Success: the senior finishes the task themselves, calmly, without calling a relative.

## Positioning
Live sight plus voice in one model: Enkl watches the actual screen and the paper in the senior's hand and speaks, instead of a chatbot that needs screenshots typed or uploaded. It catches scams as they appear.

## Operating Context
The Enkl window is a slim panel (about 460 px wide, full screen height) that stays on top at the right edge of the screen while the senior's normal browser fills the rest. Also reachable at http://localhost:8090. During a call the microphone, camera and whole screen are shared. Enkl may open websites and press keys; it never types PINs/TANs or confirms payments.

## Capabilities and Constraints
- Home: task list from `GET /tasks` (ids: pay-bill, look-up, read-letter, scam-check, video-call, phone-text-size) plus "just talk to Enkl".
- Call family: pick a name from `GET /family`; family names are set in a settings screen (`POST /family`).
- Call screen: status (connecting, listening, Enkl talking, busy, failed), live captions of what Enkl says, own camera preview, re-share screen button, Stop.
- The page must fit one screen without scrolling. Single HTML file, vanilla JS, livekit-client from esm.sh. No build step.
- English only (Percept-1).

## Brand Commitments
Name "Enkl", lowercase wordmark in Source Serif 4 Semibold. Logo: a cursor resting in an open hand (workspace/brand/). Colours: navy #152944, cream #f4ead8, ochre cursor. Voice: warm, short, plain sentences, like a patient grandchild.

## Evidence on Hand
Logo and icons in workspace/brand/. Task playbooks in workspace/tasks/. No testimonials or user research: do not invent any.

## Product Principles
1. One thing at a time: each screen asks one question.
2. Nothing can go wrong by tapping: big targets, a way back everywhere, no hidden gestures.
3. Always say what is happening now (listening, talking, connecting) in words, not only signals.
4. Calm over clever: no surprise motion, no jargon, no blame in errors.

## Accessibility & Inclusion
Assumed (not confirmed with users): large type (body ≥ 22 px), WCAG AAA contrast where possible, targets ≥ 64 px, no information by colour alone, respect prefers-reduced-motion, keyboard focus visible, labels as words plus icons.
