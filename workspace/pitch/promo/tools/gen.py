#!/usr/bin/env python3
"""Writes index.html and compositions/*.html for the Enkl promo ("Maria's Tuesday").
Edit the scene functions here, then run: python3 tools/gen.py && npx hyperframes check
All screens are real captures in assets/shots (made by tools/shoot.mjs); only macOS chrome is drawn."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
K = 1.169  # app css px -> video px (460 x 900 panel shown 538 x 1052)
PANEL = (1382, 28)
BAR = (1458, 781, 444, 281)  # call bar 380 x 240 css at K, bottom right
BANK = (70, 120, 0.96)  # bank window left, top, content scale (1280 x 820 css)


def bank_pt(x, y):
    l, t, s = BANK
    return round(l + s * x), round(t + 40 + s * y)


def app_pt(x, y):
    return round(PANEL[0] + K * x), round(PANEL[1] + K * y)


CSS = """
@font-face { font-family: 'Enkl Serif'; src: url('assets/fonts/SourceSerif4-Semibold.otf'); font-weight: 600; }
#root { position: absolute; inset: 0; overflow: hidden; font-family: Inter, sans-serif; color: #152944; }
.cam { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 0 0; }
.wall { position: absolute; inset: 0; background: linear-gradient(165deg, #c7d6ee 0%, #dfe3ee 45%, #f0dcc2 100%); }
.menubar { position: absolute; left: 0; top: 0; width: 1920px; height: 28px; background: rgba(255,255,255,.6); display: flex; align-items: center; gap: 24px; padding: 0 22px; font: 500 15px Inter, sans-serif; color: #1d2433; }
.menubar b { font-weight: 700; }
.menubar .r { margin-left: auto; }
.win { position: absolute; border-radius: 14px; overflow: hidden; background: #fff; box-shadow: 0 30px 70px -20px rgba(15,31,56,.45), 0 0 0 1px rgba(15,31,56,.12); }
.win .tb { height: 40px; background: #eef1f5; border-bottom: 1px solid #dde2ea; display: flex; align-items: center; gap: 8px; padding: 0 14px; position: relative; }
.win .url { position: absolute; left: 50%; top: 7px; transform: translateX(-50%); background: #fff; border: 1px solid #dde2ea; border-radius: 8px; padding: 3px 22px; font: 500 15px Inter, sans-serif; color: #3b4863; }
.win .content { position: relative; overflow: hidden; }
.win .content img { position: absolute; left: 0; top: 0; width: 100%; height: 100%; }
.dot { width: 12px; height: 12px; border-radius: 50%; display: inline-block; }
.d1 { background: #ff5f57; } .d2 { background: #febc2e; } .d3 { background: #28c840; }
.panel { position: absolute; left: %PX%px; top: %PY%px; width: 538px; height: 1052px; border-radius: 14px 0 0 14px; overflow: hidden; box-shadow: -20px 0 60px -20px rgba(15,31,56,.35); transform-origin: 100% 100%; }
.panel img { position: absolute; left: 0; top: 0; width: 538px; height: 1052px; }
.panel .lights { position: absolute; left: 35px; top: 46px; display: flex; gap: 9px; }
.panel .lights .dot { width: 14px; height: 14px; }
.cbar { position: absolute; left: %BX%px; top: %BY%px; width: %BW%px; height: %BH%px; border-radius: 18px; overflow: hidden; box-shadow: 0 24px 50px -16px rgba(15,31,56,.5), 0 0 0 1px rgba(15,31,56,.1); transform-origin: 100% 100%; }
.cbar img { position: absolute; left: 0; top: 0; width: 100%; height: 100%; }
.cursor { position: absolute; left: 0; top: 0; width: 46px; height: 66px; z-index: 50; }
.title { position: absolute; font-family: 'Enkl Serif', Georgia, serif; font-weight: 600; letter-spacing: -.02em; line-height: 1.06; color: #152944; }
.hero { font-size: 132px; } .big { font-size: 92px; } .mid { font-size: 58px; line-height: 1.15; }
.sub { position: absolute; font: 600 46px/1.25 Inter, sans-serif; color: #152944; }
.say { position: absolute; font: 600 44px/1.3 Inter, sans-serif; color: #152944; }
.say .who { color: #a86a0c; }
.acc { color: #a86a0c; }
.on-navy { color: #fff; } .on-navy .acc { color: #f3c46a; }
.w { display: inline-block; }
.hl { position: absolute; border-radius: 6px; background: rgba(226,166,58,.30); box-shadow: 0 0 0 3px #e2a63a; }
.flood { position: absolute; inset: 0; background: #152944; }
""".replace("%PX%", str(PANEL[0])).replace("%PY%", str(PANEL[1])).replace("%BX%", str(BAR[0])).replace("%BY%", str(BAR[1])).replace("%BW%", str(BAR[2])).replace("%BH%", str(BAR[3]))

JS = """
const tl = gsap.timeline({ paused: true });
const CAM = (s, cx, cy) => { let x = 960 - s * cx, y = 540 - s * cy; x = Math.min(0, Math.max(1920 - 1920 * s, x)); y = Math.min(0, Math.max(1080 - 1080 * s, y)); return { scale: s, x, y }; };
const words = (sel, t, stag = 0.08) => tl.fromTo(sel + " .w", { opacity: 0, filter: "blur(8px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.18, stagger: stag, ease: "power4.out" }, t);
const out = (sel, t) => tl.to(sel, { opacity: 0, filter: "blur(8px)", duration: 0.2, ease: "power2.in" }, t);
const show = (sel, t, d = 0.25) => tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: d, ease: "power2.out" }, t);
const hide = (sel, t, d = 0.2) => tl.to(sel, { opacity: 0, duration: d, ease: "power2.in" }, t);
const cam = (sel, t, s, cx, cy, d = 0.6) => tl.to(sel, { ...CAM(s, cx, cy), duration: d, ease: "power2.inOut" }, t);
const move = (sel, t, x, y, d = 0.6, ease = "power2.inOut") => tl.to(sel, { x: x, y: y, duration: d, ease }, t);
const press = (sel, t) => { tl.to(sel, { scale: 0.86, duration: 0.06, ease: "power2.out" }, t); tl.to(sel, { scale: 1, duration: 0.14, ease: "power2.out" }, t + 0.06); };
"""

CURSOR = '<svg class="cursor" id="{id}" viewBox="0 0 28 40"><path d="M2 2 L2 31 L9 25 L14 37 L19 35 L14 23 L23 23 Z" fill="#111" stroke="#fff" stroke-width="2" stroke-linejoin="round"/></svg>'
LIGHTS = '<span class="dot d1"></span><span class="dot d2"></span><span class="dot d3"></span>'
MENU = '<div class="menubar"><b>Enkl</b><span>File</span><span>Edit</span><span>View</span><span>Window</span><span>Help</span><span class="r">Tue 18 Dec&nbsp;&nbsp;{time}</span></div>'


def W(text):
    out = []
    for x in text.split(" "):
        if x.startswith("[[") and x.endswith("]]"):
            out.append(f'<span class="w acc">{x[2:-2]}</span>')
        else:
            out.append(f'<span class="w">{x}</span>')
    return " ".join(out)


def bank_window(id_, imgs, url="sonnenbank.demo/transfer"):
    l, t, s = BANK
    w, h = round(1280 * s), round(820 * s)
    im = "".join(f'<img id="{id_}-{n}" src="assets/shots/{n}.png" style="opacity:{1 if i == 0 else 0}">' for i, n in enumerate(imgs))
    return f'<div class="win" id="{id_}" style="left:{l}px;top:{t}px;width:{w}px;height:{h + 40}px"><div class="tb">{LIGHTS}<span class="url">{url}</span></div><div class="content" style="width:{w}px;height:{h}px">{im}</div></div>'


def panel(id_, imgs):
    im = "".join(f'<img id="{id_}-{n}" src="assets/shots/{n}.png" style="opacity:{1 if i == 0 else 0}">' for i, n in enumerate(imgs))
    return f'<div class="panel" id="{id_}">{im}<div class="lights">{LIGHTS}</div></div>'


def cbar(id_, imgs, style=""):
    im = "".join(f'<img id="{id_}-{n}" src="assets/shots/{n}.png" style="opacity:0">' for n in imgs)
    return f'<div class="cbar" id="{id_}" style="{style}">{im}</div>'


def scene(cid, dur, body, script):
    return f"""<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080" data-duration="{dur}">
{body}
  </div>
  <script>
{JS}
{script}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""


SCENES = []


def add(cid, start, dur, body, script):
    SCENES.append((cid, start, dur))
    (ROOT / "compositions" / f"{cid}.html").write_text(scene(cid, dur, body, script))


# ---------------- 1. Hook (0 - 10.93) ----------------
add("hook", 0, 10.93, f"""
    <div class="wall"></div>
    <img data-layout-allow-overflow id="hook-bill" src="assets/shots/bill-paper.png" style="position:absolute;left:1180px;top:150px;width:600px;border-radius:4px;box-shadow:0 30px 60px -20px rgba(40,30,20,.45)">
    {bank_window("hook-bank", ["bank-overview"], "sonnenbank.demo")}
    <div class="title hero" id="hook-a" style="left:140px;top:300px">{W("Maria is 78.")}</div>
    <div class="title mid" id="hook-b" style="left:146px;top:470px;width:900px;color:#3b4863">{W("Her electricity bill is due on Friday.")}</div>
    <div class="title big" id="hook-c" style="left:1330px;top:330px;width:520px">{W("Lukas visits on Sunday.")}</div>
    <div class="title big" id="hook-d" style="left:1330px;top:560px;width:520px">{W('The bill [[can\'t]] wait.')}</div>
    {CURSOR.format(id="hook-cur")}
""", """
    tl.fromTo("#hook-bill", { rotation: -7, x: 60, y: 40 }, { rotation: -5, x: 0, y: 0, duration: 1.2, ease: "expo.out" }, 0);
    words("#hook-a", 0.25, 0.12);
    words("#hook-b", 1.9);
    out("#hook-a", 4.4); out("#hook-b", 4.45);
    tl.to("#hook-bill", { x: 900, y: 200, rotation: 10, opacity: 0, duration: 0.5, ease: "power3.in" }, 4.4);
    tl.fromTo("#hook-bank", { opacity: 0, y: 80, scale: 0.94 }, { opacity: 1, y: 0, scale: 1, duration: 0.7, ease: "expo.out" }, 4.55);
    tl.set("#hook-cur", { x: 700, y: 1150 }, 0);
    move("#hook-cur", 5.2, 560, 640, 0.9);
    move("#hook-cur", 6.3, 860, 560, 0.8);
    move("#hook-cur", 7.3, 600, 700, 0.9);
    move("#hook-cur", 8.4, 760, 610, 0.9);
    words("#hook-c", 5.6);
    words("#hook-d", 7.4, 0.1);
    out("#hook-c", 10.45); out("#hook-d", 10.5);
    tl.to("#hook-bank", { opacity: 0, scale: 0.96, duration: 0.25, ease: "power3.in" }, 10.5);
    hide("#hook-cur", 10.5);
""")

# ---------------- 2. Reveal (10.93 - 17.47) ----------------
add("reveal", 10.93, 6.54, f"""
    <div class="wall"></div>
    {MENU.format(time="10:14")}
    {panel("rv-panel", ["app-home"])}
    <div class="title" id="rv-a" style="left:150px;top:300px;font-size:230px;letter-spacing:-.04em">{W("Enkl")}</div>
    <div class="title mid" id="rv-b" style="left:158px;top:560px;width:1050px">{W("The patient grandchild that is always there.")}</div>
    <div class="sub" id="rv-c" style="left:160px;top:760px;width:1080px;font-weight:500;font-size:38px;color:#3b4863">{W("It sees your screen, talks calmly and does the fiddly parts.")}</div>
""", """
    tl.fromTo("#rv-panel", { x: 560 }, { x: 0, duration: 0.8, ease: "expo.out" }, 0);
    tl.fromTo("#rv-a .w", { opacity: 0, filter: "blur(10px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.25, ease: "power4.out" }, 0.35);
    words("#rv-b", 1.4);
    words("#rv-c", 2.5, 0.05);
    out("#rv-a", 6.1); out("#rv-b", 6.15); out("#rv-c", 6.2);
""")

# ---------------- 3. Pay a bill (17.47 - 50.2) ----------------
pay_x, pay_y = app_pt(230, 241)
fields = {n: bank_pt(267, y) for n, y in [("recipient", 303), ("iban", 414), ("amount", 525), ("reference", 636)]}
form_c = bank_pt(640, 470)
tan_x, tan_y = bank_pt(267, 494)
conf_x, conf_y = bank_pt(333, 602)
bar_c = (BAR[0] + BAR[2] / 2, BAR[1] + BAR[3] / 2)
fw = round(746 * BANK[2]); fh = round(60 * BANK[2])
masks = "".join(f'<div id="pay-m-{n}" style="position:absolute;left:{x - BANK[0]}px;top:{y - BANK[1] - 40}px;width:{fw}px;height:{fh}px;overflow:hidden;background:url(assets/shots/bank-form.png) {-(x - BANK[0])}px {-(y - BANK[1] - 40)}px / {round(1280 * BANK[2])}px {round(820 * BANK[2])}px no-repeat"></div>' for n, (x, y) in fields.items())
# bill: paper shown 900 px wide (css 794 -> x1.133), lines measured in the bill page
bs = 900 / 794
hls = "".join(f'<div class="hl" id="pay-hl{i}" style="left:{round(78 * bs)}px;top:{round((y - 87) * bs) - 3}px;width:{round(w * bs)}px;height:{round(30 * bs)}px;opacity:0"></div>' for i, (y, w) in enumerate([(623, 330), (654, 330), (715, 200), (746, 300)]))
add("pay", 17.47, 32.73, f"""
    <div class="cam" data-layout-allow-overflow id="pay-cam">
      <div class="wall"></div>
      {MENU.format(time="10:15")}
      <div id="pay-bankwrap" style="opacity:0">{bank_window("pay-bank", ["bank-empty", "bank-check", "bank-tan", "bank-done"])}</div>
      {panel("pay-panel", ["app-home"])}
      {cbar("pay-bar", ["bar-hello", "bar-fill", "bar-tan"], "opacity:0")}
      {CURSOR.format(id="pay-cur")}
    </div>
    <div id="pay-camview" style="position:absolute;inset:0;opacity:0;background:radial-gradient(120% 90% at 35% 40%, #c9b8a2 0%, #9d8a74 60%, #6f604f 100%)">
      <div id="pay-paper" style="position:absolute;left:250px;top:-300px;width:900px;transform-origin:50% 40%">
        <img src="assets/shots/bill-paper.png" style="width:900px;display:block;border-radius:3px;box-shadow:0 40px 80px -20px rgba(30,20,10,.6)">
        {hls}
      </div>
      {cbar("pay-bigbar", ["bar-read"], "left:1240px;top:600px;width:640px;height:404px;transform-origin:50% 50%")}
      <div class="say" id="pay-yes" style="left:1250px;top:470px;opacity:0"><span class="who">Maria:</span> Yes, that's right.</div>
    </div>
    <div id="pay-masks" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"></div>
    <div class="flood" id="pay-flood" style="clip-path:circle(0px at {conf_x}px {conf_y}px)"></div>
    <div class="title big on-navy" id="pay-t1" style="left:180px;top:360px">{W("Maria presses Confirm.")}</div>
    <div class="title big on-navy" id="pay-t2" style="left:180px;top:500px">{W('[[Never]] Enkl.')}</div>
    <div class="sub" id="pay-t3" style="left:186px;top:680px;width:1300px;color:#c9d3e4;font-weight:500;font-size:38px">{W("Enkl fills in the transfer. Passwords, PINs and TANs stay with her.")}</div>
""".replace('<div class="content"', '<div class="content"', 1), f"""
    // the filled fields are drawn inside the bank window: move the masks there once
    tl.set("#pay-cam", CAM(1, 960, 540), 0);
    tl.set("#pay-cur", {{ x: 900, y: 1150 }}, 0);
    move("#pay-cur", 0.1, {pay_x - 80}, {pay_y - 6}, 0.9, "power3.out");
    cam("#pay-cam", 0.3, 1.6, {pay_x - 120}, {pay_y + 120}, 0.8);
    press("#pay-cur", 1.15);
    tl.to("#pay-panel", {{ scale: 0.985, duration: 0.06 }}, 1.15).to("#pay-panel", {{ scale: 1, duration: 0.14 }}, 1.21);
    // the window becomes the small call bar (what the Mac app does)
    cam("#pay-cam", 1.45, 1, 960, 540, 0.6);
    tl.to("#pay-panel", {{ scaleX: {BAR[2] / 538:.4f}, scaleY: {BAR[3] / 1052:.4f}, x: -18, y: -18, opacity: 0, duration: 0.6, ease: "power3.inOut" }}, 1.5);
    hide("#pay-cur", 1.5, 0.15);
    tl.fromTo("#pay-bar", {{ opacity: 0, scale: 1.6 }}, {{ opacity: 1, scale: 1, duration: 0.55, ease: "power3.out" }}, 1.75);
    show("#pay-bar-bar-hello", 1.75, 0.01);
    cam("#pay-cam", 2.45, 2.0, {bar_c[0]}, {bar_c[1]}, 0.6);
    // camera: the bill
    tl.to("#pay-cam", {{ opacity: 0, duration: 0.2 }}, 5.2);
    tl.fromTo("#pay-camview", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, 5.2);
    tl.fromTo("#pay-paper", {{ y: 700, rotation: 6, filter: "blur(10px)" }}, {{ y: 0, rotation: -2.5, filter: "blur(0px)", duration: 0.7, ease: "expo.out" }}, 5.2);
    tl.fromTo("#pay-bigbar", {{ opacity: 0, x: 80 }}, {{ opacity: 1, x: 0, duration: 0.5, ease: "expo.out" }}, 6.0);
    show("#pay-bigbar-bar-read", 6.0, 0.01);
    for (let i = 0; i < 4; i++) tl.fromTo("#pay-hl" + i, {{ opacity: 0, scaleX: 0.2, transformOrigin: "0 50%" }}, {{ opacity: 1, scaleX: 1, duration: 0.35, ease: "expo.out" }}, 6.6 + i * 0.9);
    tl.fromTo("#pay-yes", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2 }}, 10.6);
    // back to the Mac: the bank form fills itself
    tl.to("#pay-camview", {{ opacity: 0, duration: 0.25 }}, 12.3);
    tl.to("#pay-cam", {{ opacity: 1, duration: 0.25 }}, 12.3);
    tl.set("#pay-cam", CAM(1, 960, 540), 12.3);
    show("#pay-bankwrap", 12.3, 0.3);
    tl.set("#pay-bar-bar-hello", {{ opacity: 0 }}, 12.3);
    show("#pay-bar-bar-fill", 12.3, 0.01);
    cam("#pay-cam", 12.9, 1.55, {form_c[0]}, {form_c[1]}, 0.7);
    {"".join(f'tl.fromTo("#pay-m-{n}", {{ clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: 0.7, ease: "none" }}, {13.8 + i * 0.85:.2f});' for i, n in enumerate(fields))}
    // check page, then Enkl's TAN line
    tl.to("#pay-bank .content > div", {{ opacity: 0, duration: 0.15 }}, 17.4);
    show("#pay-bank-bank-check", 17.4, 0.2);
    cam("#pay-cam", 17.6, 1, 960, 540, 0.6);
    tl.set("#pay-bar-bar-fill", {{ opacity: 0 }}, 18.0);
    show("#pay-bar-bar-tan", 18.0, 0.01);
    cam("#pay-cam", 18.3, 2.0, {bar_c[0]}, {bar_c[1]}, 0.6);
    // Maria types the TAN herself and presses Confirm
    cam("#pay-cam", 23.4, 1.7, {tan_x + 300}, {tan_y + 40}, 0.6);
    show("#pay-bank-bank-tan", 24.2, 0.5);
    tl.set("#pay-cur", {{ x: {tan_x + 700}, y: {tan_y + 260} }}, 24.6);
    show("#pay-cur", 24.6, 0.1);
    move("#pay-cur", 24.8, {conf_x - 10}, {conf_y - 6}, 0.7, "power3.out");
    press("#pay-cur", 25.6);
    show("#pay-bank-bank-done", 25.75, 0.15);
    tl.to("#pay-flood", {{ clipPath: "circle(2400px at {conf_x}px {conf_y}px)", duration: 0.9, ease: "power2.inOut" }}, 26.3);
    words("#pay-t1", 27.0);
    words("#pay-t2", 28.0, 0.12);
    words("#pay-t3", 29.4, 0.05);
""")

# move the field masks inside the bank window content (positions are content-relative)
p = ROOT / "compositions" / "pay.html"
s = p.read_text()
s = s.replace('<div id="pay-masks" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"></div>', "")
s = s.replace('<img id="pay-bank-bank-done"', masks + '<img id="pay-bank-bank-done"', 1)
p.write_text(s)

# ---------------- 4. Scam (50.2 - 63.29) ----------------
call_x, call_y = bank_pt(424, 654)
add("scam", 50.2, 13.09, f"""
    <div class="cam" data-layout-allow-overflow id="sc-cam">
      <div class="wall"></div>
      {MENU.format(time="10:22")}
      {bank_window("sc-bank", ["bank-overview", "scam"], "sonnenbank.demo")}
      {cbar("sc-bar", ["bar-idle", "bar-scam"])}
      {CURSOR.format(id="sc-cur")}
    </div>
    <div class="title big" id="sc-t1" style="left:150px;top:330px">{W('Spotted. Closed. [[Calm.]]')}</div>
    <div class="sub" id="sc-t2" style="left:156px;top:480px;width:1150px;font-weight:500;font-size:40px;color:#3b4863">{W("Fake pages, odd letters, strange texts: Enkl checks first.")}</div>
""", f"""
    tl.set("#sc-cam", CAM(1, 960, 540), 0);
    tl.set("#sc-bar", {{ opacity: 1 }}, 0);
    tl.set("#sc-bar-bar-idle", {{ opacity: 1 }}, 0);
    tl.set("#sc-cur", {{ x: 700, y: 600 }}, 0);
    // the scam page slams in
    tl.fromTo("#sc-bank-scam", {{ opacity: 0, scale: 1.08 }}, {{ opacity: 1, scale: 1, duration: 0.16, ease: "power4.out" }}, 0.8);
    tl.fromTo("#sc-bank", {{ x: 0 }}, {{ x: 14, duration: 0.05, yoyo: true, repeat: 5, ease: "none" }}, 0.8);
    move("#sc-cur", 2.0, {call_x - 40}, {call_y - 10}, 1.6, "power1.inOut");
    tl.set("#sc-bar-bar-idle", {{ opacity: 0 }}, 3.3);
    show("#sc-bar-bar-scam", 3.3, 0.01);
    tl.fromTo("#sc-bar", {{ scale: 1 }}, {{ scale: 1.04, duration: 0.12, yoyo: true, repeat: 1, ease: "power2.out" }}, 3.3);
    cam("#sc-cam", 3.5, 2.0, {BAR[0] + BAR[2] / 2}, {BAR[1] + BAR[3] / 2}, 0.6);
    cam("#sc-cam", 8.3, 1, 960, 540, 0.5);
    // Enkl closes it
    tl.to("#sc-bank", {{ scale: 0.3, opacity: 0, duration: 0.4, ease: "power3.in", transformOrigin: "50% 50%" }}, 8.9);
    hide("#sc-cur", 8.9, 0.2);
    words("#sc-t1", 9.4, 0.45);
    words("#sc-t2", 9.9, 0.05);
""")

# ---------------- 5. Ask (63.29 - 76.38) ----------------
add("ask", 63.29, 13.09, f"""
    <div class="cam" data-layout-allow-overflow id="ask-cam">
      <div class="wall"></div>
      {MENU.format(time="10:26")}
      {cbar("ask-bar", ["bar-idle", "bar-ask", "bar-answer"])}
    </div>
    <div class="say" id="ask-q" style="left:150px;top:420px;width:1100px"><span class="who">Maria:</span> {W("What's the weather on Sunday? Lukas is coming over.")}</div>
    <div class="title big" id="ask-t1" style="left:150px;top:360px;width:1200px">{W('Any question. A [[clear]] answer.')}</div>
    <div class="sub" id="ask-t2" style="left:156px;top:600px;width:1150px;font-weight:500;font-size:40px;color:#3b4863">{W("In short, calm sentences, at her pace.")}</div>
""", f"""
    tl.set("#ask-cam", CAM(1, 960, 540), 0);
    tl.set("#ask-bar", {{ opacity: 1 }}, 0);
    tl.set("#ask-bar-bar-idle", {{ opacity: 1 }}, 0);
    tl.fromTo("#ask-q .who", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, 0.3);
    words("#ask-q", 0.4, 0.09);
    out("#ask-q", 3.6);
    tl.set("#ask-bar-bar-idle", {{ opacity: 0 }}, 3.5);
    show("#ask-bar-bar-ask", 3.5, 0.01);
    cam("#ask-cam", 3.6, 2.0, {BAR[0] + BAR[2] / 2}, {BAR[1] + BAR[3] / 2}, 0.6);
    cam("#ask-cam", 6.3, 1, 960, 540, 0.6);
    words("#ask-t1", 6.7, 0.1);
    words("#ask-t2", 7.3, 0.05);
    out("#ask-t1", 9.55); out("#ask-t2", 9.6);
    tl.set("#ask-bar-bar-ask", {{ opacity: 0 }}, 9.6);
    show("#ask-bar-bar-answer", 9.6, 0.01);
    cam("#ask-cam", 9.6, 2.0, {BAR[0] + BAR[2] / 2}, {BAR[1] + BAR[3] / 2}, 0.6);
""")

# ---------------- 6. Call family (76.38 - 91.65) ----------------
fam_x, fam_y = app_pt(230, 632)
luk_x, luk_y = app_pt(230, 199)
add("call", 76.38, 15.27, f"""
    <div class="cam" data-layout-allow-overflow id="cf-cam">
      <div class="wall"></div>
      {MENU.format(time="10:31")}
      {panel("cf-panel", ["app-home", "app-family"])}
      {cbar("cf-bar", ["bar-call"])}
      {CURSOR.format(id="cf-cur")}
    </div>
    <div class="flood" id="cf-flood" style="opacity:0"></div>
    <div class="title hero on-navy" id="cf-t1" style="left:170px;top:330px">{W('Sunday came [[early.]]')}</div>
    <div class="sub on-navy" id="cf-t2" style="left:176px;top:520px;width:1300px;font-weight:500;font-size:40px;color:#c9d3e4">{W("One tap on a name. Enkl opens Google Contacts and starts the video call.")}</div>
""", f"""
    tl.set("#cf-cam", CAM(1, 960, 540), 0);
    tl.fromTo("#cf-panel", {{ scaleX: {BAR[2] / 538:.4f}, scaleY: {BAR[3] / 1052:.4f}, x: -18, y: -18, opacity: 0 }}, {{ scaleX: 1, scaleY: 1, x: 0, y: 0, opacity: 1, duration: 0.6, ease: "power3.inOut" }}, 0.1);
    tl.set("#cf-cur", {{ x: 900, y: 1150 }}, 0);
    move("#cf-cur", 0.7, {fam_x - 80}, {fam_y - 6}, 0.9, "power3.out");
    cam("#cf-cam", 0.9, 1.6, {fam_x - 120}, {(fam_y + luk_y) / 2}, 0.8);
    press("#cf-cur", 1.75);
    tl.to("#cf-panel-app-home", {{ opacity: 0, filter: "blur(8px)", duration: 0.18 }}, 1.95);
    tl.fromTo("#cf-panel-app-family", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2 }}, 2.1);
    move("#cf-cur", 2.4, {luk_x - 80}, {luk_y - 6}, 0.7, "power3.out");
    press("#cf-cur", 3.2);
    cam("#cf-cam", 3.45, 1, 960, 540, 0.6);
    tl.to("#cf-panel", {{ scaleX: {BAR[2] / 538:.4f}, scaleY: {BAR[3] / 1052:.4f}, x: -18, y: -18, opacity: 0, duration: 0.6, ease: "power3.inOut" }}, 3.5);
    hide("#cf-cur", 3.5, 0.15);
    tl.fromTo("#cf-bar", {{ opacity: 0, scale: 1.6 }}, {{ opacity: 1, scale: 1, duration: 0.55, ease: "power3.out" }}, 3.75);
    show("#cf-bar-bar-call", 3.75, 0.01);
    cam("#cf-cam", 4.4, 2.0, {BAR[0] + BAR[2] / 2}, {BAR[1] + BAR[3] / 2}, 0.6);
    // payoff
    tl.to("#cf-flood", {{ opacity: 1, duration: 0.45, ease: "power2.inOut" }}, 8.4);
    words("#cf-t1", 8.9, 0.2);
    words("#cf-t2", 10.6, 0.05);
""")

# ---------------- 7. How it works (91.65 - 105.3) ----------------
add("build", 91.65, 13.65, f"""
    <div class="wall"></div>
    {panel("bd-panel", ["app-home"])}
    <div class="title big" id="bd-t1" style="left:150px;top:400px;width:1150px">{W('Built today with [[Grok]] [[Build.]]')}</div>
    <div class="title mid" id="bd-t2" style="left:150px;top:300px;width:1150px">{W('Mazed Percept-1 [[sees]] and talks.')}</div>
    <div class="title mid" id="bd-t3" style="left:150px;top:430px;width:1150px">{W('Fixed flows do the clicking.')}</div>
    <div class="title mid" id="bd-t4" style="left:150px;top:560px;width:1150px">{W('Maria always has the [[last]] [[word.]]')}</div>
""", """
    tl.fromTo("#bd-panel", { x: 560 }, { x: 0, duration: 0.8, ease: "expo.out" }, 0.1);
    words("#bd-t1", 0.4, 0.1);
    out("#bd-t1", 3.6);
    words("#bd-t2", 4.0, 0.1);
    words("#bd-t3", 6.0, 0.1);
    words("#bd-t4", 8.0, 0.1);
    out("#bd-t2", 13.2); out("#bd-t3", 13.25); out("#bd-t4", 13.3);
""")

# ---------------- 8. End card (105.3 - 117.3) ----------------
add("endcard", 105.3, 12.0, f"""
    <div class="wall"></div>
    <img id="ec-mark" src="assets/enkl-icon.png" style="position:absolute;left:560px;top:300px;width:300px;height:300px;border-radius:66px;box-shadow:0 30px 60px -20px rgba(15,31,56,.5)">
    <div class="title" id="ec-word" style="left:910px;top:318px;font-size:230px;letter-spacing:-.04em">enkl</div>
    <div class="title mid" id="ec-line" style="left:0;top:660px;width:1920px;text-align:center">{W("The patient grandchild that is always there.")}</div>
    <div class="sub" id="ec-built" style="left:0;top:790px;width:1920px;text-align:center;font-size:32px;font-weight:500;color:#3b4863">{W("Mazed Percept-1 · Grok Build · Grok Build Hackathon Vienna 2026")}</div>
    <div class="sub" id="ec-credit" style="left:0;top:1000px;width:1920px;text-align:center;font-size:22px;font-weight:500;color:#525d77">Music: Sascha Ende, ende.app (CC BY 4.0) · Sounds: Kenney (CC0) · All data in this film is a staged demo.</div>
""", """
    tl.fromTo("#ec-mark", { scale: 0.4, opacity: 0, rotation: -8 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.8, ease: "back.out(1.3)" }, 0.2);
    tl.fromTo("#ec-word", { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: 0.7, ease: "power3.out" }, 0.9);
    words("#ec-line", 2.0);
    words("#ec-built", 3.4, 0.05);
    show("#ec-credit", 4.6, 0.4);
""")

# ---------------- root ----------------
TOTAL = 117.3
hosts = "\n".join(f'      <div id="{cid}" class="clip" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{st}" data-duration="{du}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>' for cid, st, du in SCENES)

# sound: (id, file, start, volume)
sfx = [
    ("s-rv", "impactSoft_heavy_003.ogg", 10.93, 0.9),
    ("s-c1", "click_002.ogg", 17.47 + 1.15, 1.0),
    ("s-bar1", "switch_002.ogg", 17.47 + 1.6, 0.7),
    ("s-bill", "drop_002.ogg", 17.47 + 5.3, 0.7),
    ("s-c2", "click_005.ogg", 17.47 + 25.6, 1.0),
    ("s-ok", "bong_001.ogg", 17.47 + 25.8, 0.9),
    ("s-flood", "impactSoft_medium_001.ogg", 17.47 + 26.4, 0.8),
    ("s-scam1", "error_005.ogg", 50.2 + 0.8, 0.8),
    ("s-scam2", "error_005.ogg", 50.2 + 1.2, 0.6),
    ("s-close", "switch_002.ogg", 50.2 + 8.9, 0.7),
    ("s-c3", "click_002.ogg", 76.38 + 1.75, 1.0),
    ("s-c4", "click2.ogg", 76.38 + 3.2, 1.0),
    ("s-pay", "impactSoft_heavy_003.ogg", 76.38 + 8.4, 0.9),
    ("s-mark", "impactSoft_heavy_003.ogg", 105.3 + 0.3, 0.9),
]
keys = ["keypress-003.wav", "keypress-007.wav", "keypress-012.wav", "keypress-019.wav", "keypress-024.wav"]
n = 0
for i in range(4):  # field typing
    for j in range(5):
        sfx.append((f"s-k{n}", keys[n % 5], round(17.47 + 13.8 + i * 0.85 + j * 0.13, 2), 0.45)); n += 1
for j in range(6):  # TAN
    sfx.append((f"s-k{n}", keys[n % 5], round(17.47 + 24.25 + j * 0.08, 2), 0.45)); n += 1
import subprocess
def flen(f):
    return round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ROOT / "assets/sfx" / f)], capture_output=True, text=True).stdout), 2)
audio = "\n".join(f'      <audio id="{i}" class="clip" src="assets/sfx/{f}" data-start="{s}" data-duration="{flen(f)}" data-track-index="{3 + k % 9}" data-volume="{v}"></audio>' for k, (i, f, s, v) in enumerate(sfx))

(ROOT / "index.html").write_text(f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #dfe3ee; }}
      #root {{ position: relative; width: 1920px; height: 1080px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-fps="30" data-width="1920" data-height="1080" data-motion-blur="on">
{hosts}
      <audio id="bed" class="clip" src="assets/music/bed.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-volume="0.8" data-fade-out="2"></audio>
{audio}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
print("wrote", len(SCENES), "scenes,", len(sfx), "sounds")
