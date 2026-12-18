// Enkl window: shows the Enkl page and shares the whole screen with Enkl
// without Chrome's picker or "sharing" bar. macOS asks "Enkl" for screen,
// camera and microphone access once.
const { app, BrowserWindow, session, desktopCapturer, systemPreferences, screen, shell } = require("electron");

const ENKL = process.env.ENKL_URL || "http://localhost:8090";
const ours = (url) => typeof url === "string" && url.startsWith(ENKL);

app.setName("Enkl");

app.whenReady().then(async () => {
  if (process.platform === "darwin") {
    await systemPreferences.askForMediaAccess("microphone");
    await systemPreferences.askForMediaAccess("camera");
  }

  const s = session.defaultSession;
  // Only the Enkl page gets mic, camera and screen.
  s.setPermissionRequestHandler((wc, permission, cb) => cb(ours(wc.getURL()) && ["media", "display-capture"].includes(permission)));
  s.setPermissionCheckHandler((wc, permission, origin) => ours(origin) && ["media", "display-capture"].includes(permission));
  // Screen share picks the main screen by itself.
  s.setDisplayMediaRequestHandler((req, cb) => {
    if (!ours(req.securityOrigin || req.frame?.url)) return cb({});
    desktopCapturer.getSources({ types: ["screen"] }).then((src) => cb({ video: src[0] }), () => cb({}));
  });

  // Home: a normal window on the right. During a call: a small bar in the
  // bottom-right corner that stays on top and leaves the rest of the screen free.
  const area = screen.getPrimaryDisplay().workArea;
  const right = area.x + area.width;
  const big = { width: 460, height: area.height, x: right - 460, y: area.y };
  const small = { width: 380, height: 240, x: right - 380 - 16, y: area.y + area.height - 240 - 16 };
  // Liquid Glass: no title bar strip; the page's glass top bar carries the traffic lights.
  const win = new BrowserWindow({ ...big, title: "Enkl", titleBarStyle: "hiddenInset", trafficLightPosition: { x: 30, y: 38 },
    // Native macOS material (follows Light/Dark and Reduce Transparency by itself); the page stays transparent over it.
    ...(process.platform === "darwin" ? { vibrancy: "under-window", visualEffectState: "active", backgroundColor: "#00000000" } : { backgroundColor: "#dfe7f3" }) });
  // The page names its mode in the title: "Enkl call" while a call runs.
  win.webContents.on("page-title-updated", (_e, title) => {
    const inCall = title.endsWith(" call");
    if (process.platform === "darwin") win.setWindowButtonVisibility(!inCall);
    win.setAlwaysOnTop(inCall, "floating");
    win.setBounds(inCall ? small : big, true);
  });
  // "?glass" tells the page the window has the native material behind it.
  win.loadURL(process.platform === "darwin" ? `${ENKL}/?glass` : ENKL);
  // Links open in the normal browser, never in this window.
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:/.test(url)) shell.openExternal(url);
    return { action: "deny" };
  });
  win.webContents.on("will-navigate", (e, url) => {
    if (!ours(url)) e.preventDefault();
  });
});

// Closing the Enkl window ends all of Enkl, including the background part.
app.on("window-all-closed", () => {
  fetch(`${ENKL}/quit`, { method: "POST", headers: { "content-type": "application/json" }, body: "{}" })
    .catch(() => {})
    .finally(() => app.quit());
});
