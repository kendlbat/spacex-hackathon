import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFile } from "node:child_process";
import { fileURLToPath } from "node:url";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const TASKS_DIR = path.resolve(ROOT, "../tasks");
const PORT = 8090;
const ENV_PATH = path.resolve(ROOT, "../../.env");
const TASK_ORDER = ["pay-bill", "look-up", "read-letter", "scam-check", "video-call"];

function loadEnv(file) {
  const out = {};
  if (!fs.existsSync(file)) return out;
  for (const line of fs.readFileSync(file, "utf8").split(/\r?\n/)) {
    const t = line.trim();
    if (!t || t.startsWith("#")) continue;
    const i = t.indexOf("=");
    if (i < 1) continue;
    let v = t.slice(i + 1).trim();
    if ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'"))) {
      v = v.slice(1, -1);
    }
    out[t.slice(0, i).trim()] = v;
  }
  return out;
}

const env = { ...loadEnv(ENV_PATH), ...process.env };

function b64url(buf) {
  return Buffer.from(buf).toString("base64url");
}

function signJwt(payload, secret) {
  const header = b64url(JSON.stringify({ alg: "HS256", typ: "JWT" }));
  const body = b64url(JSON.stringify(payload));
  const sig = crypto.createHmac("sha256", secret).update(`${header}.${body}`).digest("base64url");
  return `${header}.${body}.${sig}`;
}

function json(res, status, obj) {
  res.writeHead(status, { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" });
  res.end(JSON.stringify(obj));
}

function safeTaskId(raw) {
  const id = String(raw || "").trim();
  if (!id) return "";
  return /^[a-z0-9-]{1,64}$/i.test(id) ? id : "";
}

function makeToken(task, contact) {
  const url = env.LIVEKIT_URL;
  const key = env.LIVEKIT_API_KEY;
  const secret = env.LIVEKIT_API_SECRET;
  if (!url || !key || !secret) {
    const err = new Error("LiveKit env is incomplete");
    err.status = 500;
    throw err;
  }
  const now = Math.floor(Date.now() / 1000);
  const room = `enkl-${Date.now()}`;
  const token = signJwt(
    {
      exp: now + 6 * 3600,
      nbf: now - 10,
      iss: key,
      sub: "senior",
      name: "senior",
      // contact: only a name from the family list, so a link cannot smuggle text in.
      attributes: { task: safeTaskId(task), contact: family().some((p) => p.name === contact) ? contact : "" },
      video: {
        roomJoin: true,
        room,
        canPublish: true,
        canSubscribe: true,
        canPublishData: true,
      },
    },
    secret,
  );
  return { url, token };
}

function parseTaskFile(name, text) {
  const lines = text.split(/\r?\n/);
  const title = (lines[0] || "").replace(/^#\s*/, "").trim();
  const second = (lines[1] || "").trim();
  const summary = second.startsWith(">") ? second.replace(/^>\s*/, "").trim() : second;
  return { id: name.replace(/\.md$/i, ""), title, summary };
}

function listTasks() {
  if (!fs.existsSync(TASKS_DIR)) return [];
  const tasks = [];
  for (const name of fs.readdirSync(TASKS_DIR)) {
    if (!name.endsWith(".md") || name.startsWith(".")) continue;
    const text = fs.readFileSync(path.join(TASKS_DIR, name), "utf8");
    const task = parseTaskFile(name, text);
    if (task.id && task.title) tasks.push(task);
  }
  tasks.sort((a, b) => {
    const ia = TASK_ORDER.indexOf(a.id);
    const ib = TASK_ORDER.indexOf(b.id);
    if (ia === -1 && ib === -1) return a.title.localeCompare(b.title);
    if (ia === -1) return 1;
    if (ib === -1) return -1;
    return ia - ib;
  });
  return tasks;
}

function readBody(req, limit = 8192) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let size = 0;
    req.on("data", (chunk) => {
      size += chunk.length;
      if (size > limit) {
        reject(Object.assign(new Error("too large"), { status: 413 }));
        req.destroy();
        return;
      }
      chunks.push(chunk);
    });
    req.on("end", () => resolve(Buffer.concat(chunks).toString("utf8")));
    req.on("error", reject);
  });
}

function allowedOpenUrl(raw) {
  let parsed;
  try {
    parsed = new URL(String(raw || ""));
  } catch {
    return null;
  }
  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") return null;
  return parsed.href;
}

// PC control: Enkl.app runs a small AppleScript built here from fixed templates,
// so macOS asks "Enkl" for Accessibility and Automation.
const QUEUE = process.env.ENKL_QUEUE || "";
const KEYS = {
  enter: "key code 36",
  tab: "key code 48",
  escape: "key code 53",
  backspace: "key code 51",
  scroll_down: "key code 121",
  scroll_up: "key code 116",
  zoom_in: 'keystroke "=" using command down',
  zoom_out: 'keystroke "-" using command down',
  zoom_reset: 'keystroke "0" using command down',
  close_tab: 'keystroke "w" using command down',
  go_back: 'keystroke "[" using command down',
  reload: 'keystroke "r" using command down',
};
// Final payment buttons stay with the senior.
// Never let Enkl delete things for the senior.
const DELETE_BUTTON = /^\s*(delete|remove|bin|trash|löschen|entfernen)\b/i;
const PAYMENT_BUTTON = /\b(confirm|pay|pay now|send money|buy|bezahlen|bestätigen|überweisen|kaufen|absenden)\b/i;

// Keys must land in the senior's browser, not in the Enkl window that stays on top.
const TO_CHROME = 'tell application "Google Chrome" to activate\ndelay 0.2';
const fail = (status, message) => Object.assign(new Error(message), { status });
const asStr = (t) => '"' + String(t).replace(/\\/g, "\\\\").replace(/"/g, '\\"') + '"';

// Runs one AppleScript inside Enkl.app and returns its result text.
// Strictly one at a time: Enkl often asks for several actions at once.
let chain = Promise.resolve();
function runInEnkl(script) {
  const next = chain.then(() => runNow(script));
  chain = next.catch(() => {});
  return next;
}

async function runNow(script) {
  if (!QUEUE) throw fail(503, "start Enkl.app to control the PC");
  const result = path.join(QUEUE, "result");
  fs.rmSync(result, { force: true });
  fs.writeFileSync(path.join(QUEUE, "cmd.tmp"), script, { mode: 0o600 });
  fs.renameSync(path.join(QUEUE, "cmd.tmp"), path.join(QUEUE, "cmd.applescript"));
  for (let i = 0; i < 80; i++) {
    await new Promise((r) => setTimeout(r, 100));
    if (fs.existsSync(result)) {
      const res = fs.readFileSync(result, "utf8");
      fs.rmSync(result, { force: true });
      if (!res.startsWith("error: ")) return res;
      console.error("enkl:", res);
      if (/not allowed to send keystrokes|assistive access/i.test(res)) throw fail(500, "allow Enkl in System Settings > Privacy & Security > Accessibility");
      if (/JavaScript through AppleScript is turned off|Apple Events/i.test(res)) throw fail(500, "in Chrome turn on View > Developer > Allow JavaScript from Apple Events");
      if (/Not authorized|-1743/i.test(res)) throw fail(500, "allow Enkl in System Settings > Privacy & Security > Automation");
      throw fail(500, res.slice(7, 200));
    }
  }
  throw fail(504, "Enkl.app did not answer");
}

async function control(action, text) {
  if (action === "type") {
    const t = String(text || "").replace(/[\r\n]+/g, " ");
    if (!t || t.length > 200) throw fail(400, "bad text");
    // PINs and TANs are short digit-only codes: the senior types those, never Enkl.
    if (/^\s*\d{4,8}\s*$/.test(t)) throw fail(403, "codes are typed by the senior");
    return runInEnkl(`${TO_CHROME}
tell application "System Events" to keystroke ${asStr(t)}`);
  }
  if (!KEYS[action]) throw fail(400, "unknown action");
  return runInEnkl(`${TO_CHROME}
tell application "System Events" to ${KEYS[action]}`);
}

// Clicks the button, link or field with this visible text in Chrome's front tab.
const CLICK_JS = `(() => {
  const want = WANT.toLowerCase().replace(/\\s+/g, " ").trim();
  const name = (e) => (e.getAttribute("aria-label") || (e.labels && e.labels[0] && e.labels[0].innerText) || e.innerText || e.value || e.placeholder || e.getAttribute("data-tooltip") || e.title || "").toLowerCase().replace(/\\s+/g, " ").trim();
  const shown = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const els = [...document.querySelectorAll("button,a,input,select,textarea,label,summary,[role=button],[role=link],[role=tab],[role=menuitem],[role=checkbox],[role=option],[role=row],[role=listitem],[onclick]")].filter(shown);
  let el = els.find((e) => name(e) === want) || els.find((e) => name(e).startsWith(want)) || els.find((e) => name(e).includes(want));
  if (!el) {
    // Fallback: the smallest visible element whose own text matches (list rows, names in a list).
    const all = [...document.querySelectorAll("body *")].filter((e) => e.children.length < 4 && shown(e));
    const hit = all.filter((e) => name(e) === want).concat(all.filter((e) => name(e).startsWith(want)));
    el = hit.sort((a, b) => a.innerText.length - b.innerText.length)[0];
    if (el) el = el.closest("a,button,[role],[tabindex],[jsaction]") || el;
  }
  if (!el) return "not found";
  if (el.tagName === "LABEL" && el.control) el = el.control;
  el.scrollIntoView({ block: "center" });
  el.focus();
  // Google's pages react to the full mouse sequence, not only to click().
  const r = el.getBoundingClientRect();
  const o = { bubbles: true, cancelable: true, view: window, clientX: r.x + r.width / 2, clientY: r.y + r.height / 2 };
  for (const t of ["pointerdown", "mousedown", "pointerup", "mouseup"]) el.dispatchEvent(new (t.startsWith("pointer") ? PointerEvent : MouseEvent)(t, o));
  el.click();
  return "clicked: " + (name(el).slice(0, 60) || el.tagName.toLowerCase());
})()`;

// Lists what can be clicked or filled on Chrome's front tab, with exact names.
const PAGE_JS = `(() => {
  const name = (e) => (e.getAttribute("aria-label") || (e.labels && e.labels[0] && e.labels[0].innerText) || e.innerText || e.value || e.placeholder || e.getAttribute("data-tooltip") || e.title || "").replace(/\\s+/g, " ").trim();
  const shown = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < innerHeight; };
  const seen = new Set();
  const items = [];
  for (const e of document.querySelectorAll("input,textarea,select,button,a,[role=button],[role=link],[role=tab],[role=menuitem],[role=option],[role=row],[role=listitem],[role=searchbox],[role=combobox]")) {
    if (!shown(e)) continue;
    const n = name(e).slice(0, 60);
    if (!n || seen.has(n)) continue;
    seen.add(n);
    const kind = /^(INPUT|TEXTAREA|SELECT)$/.test(e.tagName) || /searchbox|combobox/.test(e.getAttribute("role") || "") ? "field" : "button";
    items.push(kind + ": " + n);
    if (items.length >= 60) break;
  }
  // Plain visible text too (names in a list, headings), so Enkl can click by what it reads.
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let texts = 0;
  for (let t = walker.nextNode(); t && texts < 40; t = walker.nextNode()) {
    const n = t.textContent.replace(/\\s+/g, " ").trim().slice(0, 60);
    if (n.length < 2 || seen.has(n) || !t.parentElement || !shown(t.parentElement)) continue;
    seen.add(n);
    items.push("text: " + n);
    texts++;
  }
  return "Page: " + document.title + " (" + location.host + ")\\n" + items.join("\\n");
})()`;

async function readPage() {
  return runInEnkl(`tell application "Google Chrome" to execute active tab of front window javascript ${asStr(PAGE_JS)}`);
}

async function click(text) {
  const t = String(text || "").trim();
  if (!t || t.length > 80) throw fail(400, "say which button or field to click");
  if (PAYMENT_BUTTON.test(t)) throw fail(403, "the senior presses payment buttons themselves");
  if (DELETE_BUTTON.test(t)) throw fail(403, "Enkl does not delete things; the senior does that themselves");
  const js = CLICK_JS.replace("WANT", JSON.stringify(t));
  const res = await runInEnkl(`tell application "Google Chrome" to execute active tab of front window javascript ${asStr(js)}`);
  if (res === "not found") throw fail(404, `no button or field called "${t}" on the page`);
  return res;
}

// Whole actions (a fill is click + type + Enter) also run one after another.
let uiChain = Promise.resolve();
function serial(fn) {
  const next = uiChain.then(fn);
  uiChain = next.catch(() => {});
  return next;
}

// Click a field, type into it, optionally press Enter: in this order.
// Puts text straight into a field through the page (no key presses that could
// hit page shortcuts), then presses Enter only if the cursor is really in it.
const FILL_JS = `(() => {
  const want = WANT.toLowerCase().replace(/\\s+/g, " ").trim();
  const name = (e) => (e.getAttribute("aria-label") || (e.labels && e.labels[0] && e.labels[0].innerText) || e.placeholder || e.getAttribute("data-tooltip") || e.title || e.innerText || "").toLowerCase().replace(/\\s+/g, " ").trim();
  const shown = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const typable = (e) => e.isContentEditable || e.tagName === "TEXTAREA" || (e.tagName === "INPUT" && !/^(checkbox|radio|button|submit|hidden|file|image|reset)$/.test(e.type));
  const els = [...document.querySelectorAll("input,textarea,[contenteditable=true],[role=searchbox],[role=combobox],[role=textbox]")].filter(shown);
  let el = els.find((e) => name(e) === want) || els.find((e) => name(e).startsWith(want)) || els.find((e) => name(e).includes(want));
  if (el && !typable(el)) el = [...el.querySelectorAll("input,textarea,[contenteditable=true]")].find(typable) || null;
  if (!el) return "not found";
  el.scrollIntoView({ block: "center" });
  el.focus();
  if (el.isContentEditable) {
    el.textContent = FILLTEXT;
  } else {
    const proto = el.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    Object.getOwnPropertyDescriptor(proto, "value").set.call(el, FILLTEXT);
  }
  el.dispatchEvent(new InputEvent("input", { bubbles: true, data: FILLTEXT, inputType: "insertText" }));
  el.dispatchEvent(new Event("change", { bubbles: true }));
  window.__enklField = el;
  return "filled: " + (name(el).slice(0, 60) || el.tagName.toLowerCase());
})()`;

const REFOCUS_JS = `(() => { const el = window.__enklField; if (!el || !el.isConnected) return "no"; el.focus(); return document.activeElement === el ? "yes" : "no"; })()`;

async function fill(field, text, enter) {
  const f = String(field || "").trim();
  const t = String(text || "");
  if (!f || f.length > 80) throw fail(400, "say which field to fill");
  if (!t.trim() || t.length > 200) throw fail(400, "bad text");
  if (/^\s*\d{4,8}\s*$/.test(t)) throw fail(403, "codes are typed by the senior");
  const js = FILL_JS.replace("WANT", JSON.stringify(f)).replaceAll("FILLTEXT", JSON.stringify(t));
  const res = await runInEnkl(`tell application "Google Chrome" to execute active tab of front window javascript ${asStr(js)}`);
  if (res === "not found") throw fail(404, `no field called "${f}" on the page`);
  if (!enter) return res;
  // Bring Chrome to the front, check the cursor is still in the field, then press Enter.
  const ok = await runInEnkl(`${TO_CHROME}\ntell application "Google Chrome" to execute active tab of front window javascript ${asStr(REFOCUS_JS)}`);
  if (ok !== "yes") return res + " (Enter not pressed: the field lost focus)";
  await control("enter");
  return res + ", pressed Enter";
}

// ---- Fixed flows: the voice model only starts them, the steps are code. ----
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Polls the page until pick(lines) returns something, or gives up.
async function waitFor(pick, what, ms = 12000) {
  const end = Date.now() + ms;
  for (;;) {
    const lines = String(await readPage()).split("\n");
    const hit = pick(lines);
    if (hit) return hit;
    if (Date.now() > end) throw fail(504, `the page did not show ${what}`);
    await sleep(700);
  }
}

const has = (needle) => (lines) => lines.some((l) => l.toLowerCase().includes(needle.toLowerCase()));

// Google Contacts: search the person, open them, start a video call.
async function flowCall(rawName, dry = false) {
  const name = String(rawName || "").replace(/[^\p{L}\p{N} .'-]/gu, "").trim();
  if (!name || name.length > 60) throw fail(400, "say who to call");
  await openInBrowser("https://contacts.google.com");
  await sleep(1500);
  await waitFor(has("field: Search"), "the contacts search");
  await fill("Search", name, true);
  // A result button whose name has every word of the name ("Sitter, Max" for "Max Sitter").
  const words = name.toLowerCase().split(/\s+/);
  const person = await waitFor((lines) => {
    const hits = lines
      .filter((l) => l.startsWith("button: "))
      .map((l) => l.slice(8))
      .filter((b) => !/[@0-9]|^(copy|phone|send|email|edit|search|clear)/i.test(b))
      .filter((b) => words.every((w) => b.toLowerCase().includes(w)));
    return hits.sort((a, b) => a.length - b.length)[0];
  }, `a contact called ${name}`);
  await click(person);
  await waitFor(has("Start video call"), "the video call button");
  if (dry) return `Test: found ${person}, the video call button is ready.`;
  await click("Start video call");
  return `Started a video call with ${person}. Google Meet is opening in a new tab.`;
}

// Demo bank: fill a transfer and stop at the check page. The senior confirms.
async function flowTransfer({ recipient, iban, amount, reference }) {
  const ib = String(iban || "").toUpperCase().replace(/\s+/g, "");
  if (!/^[A-Z]{2}\d{2}[A-Z0-9]{10,30}$/.test(ib)) throw fail(400, "the IBAN does not look right");
  const amt = String(amount || "").replace(",", ".").replace(/[^0-9.]/g, "");
  if (!/^\d+(\.\d{1,2})?$/.test(amt)) throw fail(400, "the amount does not look right");
  const rec = String(recipient || "").slice(0, 80);
  if (!rec.trim()) throw fail(400, "say who gets the money");
  await openInBrowser("http://localhost:8080/bank/");
  await sleep(1000);
  await waitFor(has("New transfer"), "the bank page");
  await click("New transfer");
  await waitFor(has("field: IBAN"), "the transfer form");
  await fill("Recipient", rec);
  await fill("IBAN", ib.replace(/(.{4})/g, "$1 ").trim());
  await fill("Amount in euro", amt);
  if (String(reference || "").trim()) await fill("Reference", String(reference).slice(0, 100));
  await click("Check");
  try {
    await waitFor(has("Please check this transfer"), "the check page", 6000);
  } catch {
    throw fail(422, "the bank did not accept the details; look at the screen and read the error to them");
  }
  return "The transfer is filled in and on the check page. Read the recipient, IBAN and amount back to them; they enter the TAN and press Confirm themselves.";
}

// Scam page: close Chrome's front tab directly (no key presses), even if the
// page tries to keep people from leaving.
async function flowCloseTab() {
  const host = await runInEnkl(
    `tell application "Google Chrome" to execute active tab of front window javascript ${asStr("window.onbeforeunload = null; window.addEventListener('beforeunload', (e) => e.stopImmediatePropagation(), true); location.host")}`,
  );
  await runInEnkl(`tell application "Google Chrome" to close active tab of front window`);
  return `Closed the page${host && !host.startsWith("error") ? ` from ${host}` : ""}. It is gone from the screen.`;
}

// Family list for invites: family.json next to this file (not in git), e.g.
// [{"name": "Anna", "phone": "+43660..."}]. iMessage via the Messages app.
const FAMILY_FILE = path.join(ROOT, "family.json");
let lastMeeting = "";

function family() {
  try {
    return JSON.parse(fs.readFileSync(FAMILY_FILE, "utf8")).filter((p) => p && typeof p.name === "string" && p.name);
  } catch {
    return [];
  }
}

async function invite(names, link) {
  const people = family().filter((p) => p.phone);
  const wanted = String(names || "").toLowerCase();
  const chosen = /\b(all|everyone|everybody|family)\b/.test(wanted) ? people : people.filter((p) => wanted.includes(String(p.name).toLowerCase()));
  if (!chosen.length) throw fail(404, `nobody by that name; family list: ${people.map((p) => p.name).join(", ") || "empty"}`);
  if (!link) throw fail(400, "start the video call first");
  const msg = `Hello! Join my video call now: ${link} (sent by Enkl)`;
  for (const p of chosen) {
    await runInEnkl(`tell application "Messages"
  set s to 1st account whose service type = iMessage
  send ${asStr(msg)} to participant ${asStr(p.phone)} of s
end tell`);
  }
  return chosen.map((p) => p.name).join(", ");
}

// A video call link anyone can join without an account.
function meetingUrl() {
  return `https://meet.jit.si/Enkl-Family-${crypto.randomBytes(4).toString("hex")}`;
}

function openInBrowser(url) {
  return new Promise((resolve, reject) => {
    execFile("open", [url], (err) => (err ? reject(err) : resolve()));
  });
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://127.0.0.1:${PORT}`);

  if (req.method === "GET" && url.pathname === "/token") {
    try {
      json(res, 200, makeToken(url.searchParams.get("task"), url.searchParams.get("contact")));
    } catch (e) {
      json(res, e.status || 500, { error: "token unavailable" });
    }
    return;
  }

  if (req.method === "GET" && url.pathname === "/tasks") {
    try {
      json(res, 200, listTasks());
    } catch {
      json(res, 500, { error: "tasks unavailable" });
    }
    return;
  }

  // POSTs move the senior's PC: only local JSON requests (blocks other websites and DNS rebinding).
  if (req.method === "POST") {
    const host = String(req.headers.host || "");
    if (!/^(localhost|127\.0\.0\.1):8090$/.test(host) || !String(req.headers["content-type"] || "").startsWith("application/json")) {
      json(res, 403, { error: "forbidden" });
      return;
    }
  }

  if (req.method === "POST" && url.pathname === "/control") {
    try {
      const body = JSON.parse((await readBody(req)) || "{}");
      await serial(() => control(String(body.action || ""), body.text));
      json(res, 200, { ok: true });
    } catch (e) {
      json(res, e.status || 500, { error: e.status ? e.message : "control failed" });
    }
    return;
  }

  if (req.method === "POST" && url.pathname === "/click") {
    try {
      const body = JSON.parse((await readBody(req)) || "{}");
      json(res, 200, { ok: true, result: await serial(() => click(body.text)) });
    } catch (e) {
      json(res, e.status || 500, { error: e.status ? e.message : "click failed" });
    }
    return;
  }

  if (req.method === "POST" && url.pathname === "/fill") {
    try {
      const body = JSON.parse((await readBody(req)) || "{}");
      json(res, 200, { ok: true, result: await serial(() => fill(body.field, body.text, body.enter === true)) });
    } catch (e) {
      json(res, e.status || 500, { error: e.status ? e.message : "fill failed" });
    }
    return;
  }

  if (req.method === "POST" && ["/flow/call", "/flow/transfer", "/flow/close-tab"].includes(url.pathname)) {
    try {
      const body = JSON.parse((await readBody(req)) || "{}");
      const run = {
        "/flow/call": () => flowCall(body.name, body.dry === true),
        "/flow/transfer": () => flowTransfer(body),
        "/flow/close-tab": () => flowCloseTab(),
      }[url.pathname];
      const result = await serial(run);
      console.log(url.pathname, "ok");
      json(res, 200, { ok: true, result });
    } catch (e) {
      console.error(url.pathname, e.message);
      json(res, e.status || 500, { error: e.status ? e.message : "the flow failed" });
    }
    return;
  }

  if (req.method === "POST" && url.pathname === "/invite") {
    try {
      const body = JSON.parse((await readBody(req)) || "{}");
      json(res, 200, { ok: true, invited: await serial(() => invite(body.names, body.url || lastMeeting)) });
    } catch (e) {
      json(res, e.status || 500, { error: e.status ? e.message : "invite failed" });
    }
    return;
  }

  if (req.method === "GET" && url.pathname === "/page") {
    try {
      json(res, 200, { ok: true, page: await serial(readPage) });
    } catch (e) {
      json(res, e.status || 500, { error: e.status ? e.message : "could not read the page" });
    }
    return;
  }

  if (req.method === "GET" && url.pathname === "/family") {
    json(res, 200, family().map((p) => p.name));
    return;
  }

  // The Enkl window was closed: tell Enkl.app to quit (it stops this server).
  if (req.method === "POST" && url.pathname === "/quit") {
    if (QUEUE) fs.writeFileSync(path.join(QUEUE, "quit"), "", { mode: 0o600 });
    json(res, 200, { ok: true });
    return;
  }

  // Settings: home station for train trips (settings.json, not in git).
  if (url.pathname === "/settings") {
    const file = path.join(ROOT, "settings.json");
    const read = () => { try { return JSON.parse(fs.readFileSync(file, "utf8")); } catch { return {}; } };
    if (req.method === "GET") { json(res, 200, { home: String(read().home || "") }); return; }
    if (req.method === "POST") {
      try {
        const body = JSON.parse((await readBody(req)) || "{}");
        const home = String(body.home || "").replace(/[^\p{L}\p{N} .,'()-]/gu, "").trim().slice(0, 80);
        fs.writeFileSync(file, JSON.stringify({ ...read(), home }, null, 2) + "\n", { mode: 0o600 });
        json(res, 200, { ok: true, home });
      } catch { json(res, 400, { error: "could not save" }); }
      return;
    }
  }

  if (req.method === "POST" && url.pathname === "/family") {
    try {
      const body = JSON.parse((await readBody(req)) || "{}");
      const names = [...new Set((Array.isArray(body.names) ? body.names : []).map((n) => String(n).replace(/[^\p{L}\p{N} .'-]/gu, "").trim()).filter(Boolean))];
      if (names.length > 10 || names.some((n) => n.length > 60)) throw fail(400, "up to 10 names, 60 letters each");
      const old = family();
      const people = names.map((name) => ({ name, ...(old.find((p) => p.name === name)?.phone ? { phone: old.find((p) => p.name === name).phone } : {}) }));
      fs.writeFileSync(FAMILY_FILE, JSON.stringify(people, null, 2) + "\n", { mode: 0o600 });
      json(res, 200, { ok: true, names });
    } catch (e) {
      json(res, e.status || 400, { error: e.status ? e.message : "could not save" });
    }
    return;
  }

  if (req.method === "POST" && url.pathname === "/meeting") {
    try {
      const link = meetingUrl();
      lastMeeting = link;
      await openInBrowser(link);
      json(res, 200, { ok: true, url: link });
    } catch {
      json(res, 500, { error: "could not open the meeting" });
    }
    return;
  }

  if (req.method === "POST" && url.pathname === "/open") {
    try {
      const body = JSON.parse((await readBody(req)) || "{}");
      const target = allowedOpenUrl(body.url);
      if (!target) {
        json(res, 400, { error: "only http and https urls are allowed" });
        return;
      }
      await openInBrowser(target);
      json(res, 200, { ok: true });
    } catch (e) {
      json(res, e.status || 400, { error: "could not open" });
    }
    return;
  }

  if (req.method === "GET" && url.pathname === "/favicon.ico") {
    res.writeHead(204);
    res.end();
    return;
  }

  if (req.method === "GET" && (url.pathname === "/" || url.pathname === "/index.html")) {
    fs.readFile(path.join(ROOT, "index.html"), (err, data) => {
      if (err) {
        res.writeHead(404);
        res.end("Not found");
        return;
      }
      res.writeHead(200, { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" });
      res.end(data);
    });
    return;
  }

  res.writeHead(404);
  res.end("Not found");
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`Enkl app at http://localhost:${PORT}`);
  // Started by Enkl.app: open the Enkl window, which shares the screen by itself.
  const desk = path.resolve(ROOT, "../desktop");
  const win = path.join(desk, "Enkl Call.app");
  if (!QUEUE || !fs.existsSync(win)) return;
  const open = () => execFile("open", [win], (err) => err && console.error("enkl window:", err.message));
  // An older build carries its own copy of main.js: rebuild once so it runs the one in git.
  const stub = `require(${JSON.stringify(path.join(desk, "main.js"))});\n`;
  let bundled = "";
  try { bundled = fs.readFileSync(path.join(win, "Contents/Resources/app/main.js"), "utf8"); } catch {}
  if (bundled === stub || !fs.existsSync(path.join(desk, "node_modules/electron/dist"))) return open();
  console.log("updating the Enkl window…");
  execFile("sh", [path.join(desk, "make-desktop-app.sh")], (err, out, e) => { if (err) console.error("enkl window build:", e || err.message); open(); });
});
