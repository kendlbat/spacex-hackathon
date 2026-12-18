// Run with demo site (:8080) and app (:8090) up: node tools/shoot.mjs assets/shots  (needs playwright; set executablePath to a local Chromium)
// Captures the real Enkl screens (new design), demo bank, scam page and bill
// with staged demo data, for the promo video. Nothing is written to the app's family.json.
import { chromium } from "playwright";
import fs from "node:fs";

const OUT = process.argv[2];
fs.mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({ executablePath: "/home/maki/.cache/ms-playwright/chromium-1254/chrome-linux64/chrome" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const WALL = "linear-gradient(165deg,#c7d6ee 0%,#dfe3ee 45%,#f0dcc2 100%)";

// ---- Enkl app panel ----
async function appPage(w, h) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  await p.route("**/family", (r) => r.fulfill({ contentType: "application/json", body: JSON.stringify(["Lukas Berger", "Anna Berger"]) }));
  await p.route("https://esm.sh/**", (r) => r.fulfill({ contentType: "application/javascript", body: "export class Room{}; export const RoomEvent={}; export const Track={Source:{},Kind:{}};" }));
  await p.goto("http://localhost:8090/?glass");
  await p.addStyleTag({ content: `html.mac body{background:${WALL} !important}` });
  await sleep(600);
  return { ctx, p };
}
{
  const { ctx, p } = await appPage(460, 900);
  await p.screenshot({ path: `${OUT}/app-home.png` });
  await p.evaluate(() => [...document.querySelectorAll("#cards .row")].find((b) => b.textContent.includes("Call family")).click());
  await sleep(900);
  await p.screenshot({ path: `${OUT}/app-family.png` });
  await ctx.close();
}
const bars = [
  ["bar-idle", "listening", "Enkl is listening", ""],
  ["bar-hello", "listening", "Enkl is listening", "Hello Maria. Please hold the bill up to the camera."],
  ["bar-read", "speaking", "Enkl is talking", "Stadtwerke Demo GmbH. 87 euros 40. Reference SWD-2026-184392. Is that right?"],
  ["bar-fill", "wait", "Filling in the transfer…", "I am filling in the transfer for you."],
  ["bar-tan", "speaking", "Enkl is talking", "Look at your screen. If it is right, type your TAN yourself and press Confirm."],
  ["bar-scam", "speaking", "Enkl is talking", "This looks like a trick. Nothing bad has happened. Please don't call that number."],
  ["bar-ask", "wait", "Looking it up…", "Good question. One moment, I am looking it up."],
  ["bar-answer", "speaking", "Enkl is talking", "Sunday in Vienna: sunny, 4 degrees. A lovely day for a walk with Lukas."],
  ["bar-call", "speaking", "Enkl is talking", "I am calling Lukas for you now. Enjoy your call. Goodbye!"],
];
{
  const { ctx, p } = await appPage(380, 240);
  for (const [name, state, status, cap] of bars) {
    await p.evaluate(([state, status, cap]) => {
      for (const id of ["home", "family", "settings"]) document.getElementById(id).classList.add("hidden");
      const c = document.getElementById("call");
      c.classList.remove("hidden");
      c.dataset.state = state;
      document.getElementById("status").textContent = status;
      document.getElementById("captions").textContent = cap;
      document.getElementById("ring").style.animation = "none";
      document.querySelector(".presence").style.setProperty("--level", state === "speaking" ? ".7" : ".25");
    }, [state, status, cap]);
    await sleep(250);
    await p.screenshot({ path: `${OUT}/${name}.png` });
  }
  await ctx.close();
}

// ---- Demo bank, scam page, bill ----
{
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 820 }, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  await p.goto("http://localhost:8080/bank/");
  await sleep(700);
  await p.screenshot({ path: `${OUT}/bank-overview.png` });
  await p.click("#start-transfer");
  await sleep(300);
  await p.screenshot({ path: `${OUT}/bank-empty.png` });
  const vals = [["recipient", "Stadtwerke Demo GmbH"], ["iban", "AT79 2011 1000 1234 5678"], ["amount", "87.40"], ["reference", "SWD-2026-184392"]];
  for (const [id, v] of vals) await p.fill(`#${id}`, v);
  await sleep(200);
  await p.screenshot({ path: `${OUT}/bank-form.png` });
  await p.click("#check-button");
  await sleep(400);
  await p.screenshot({ path: `${OUT}/bank-check.png` });
  await p.fill("#tan", "482913");
  await sleep(150);
  await p.screenshot({ path: `${OUT}/bank-tan.png` });
  await p.click("#confirm-button");
  await sleep(500);
  await p.screenshot({ path: `${OUT}/bank-done.png` });
  await p.goto("http://localhost:8080/scam/");
  await p.addStyleTag({ content: ".flash{animation:none !important}" });
  await sleep(600);
  await p.screenshot({ path: `${OUT}/scam.png` });
  await ctx.close();
}
{
  const ctx = await browser.newContext({ viewport: { width: 820, height: 1100 }, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  await p.goto("http://localhost:8080/bill.html");
  await sleep(500);
  await p.screenshot({ path: `${OUT}/bill.png`, fullPage: true });
  await ctx.close();
}

await browser.close();
console.log("done", fs.readdirSync(OUT).join(" "));
