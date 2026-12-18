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

  // A slim window on the right edge that stays on top, so Enkl is always there.
  const area = screen.getPrimaryDisplay().workArea;
  const width = 460;
  const win = new BrowserWindow({
    x: area.x + area.width - width,
    y: area.y,
    width,
    height: area.height,
    title: "Enkl",
    alwaysOnTop: true,
    backgroundColor: "#f4ead8",
  });
  win.loadURL(ENKL);
  // Links open in the normal browser, never in this window.
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:/.test(url)) shell.openExternal(url);
    return { action: "deny" };
  });
  win.webContents.on("will-navigate", (e, url) => {
    if (!ours(url)) e.preventDefault();
  });
});

app.on("window-all-closed", () => app.quit());
