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

function makeToken(task) {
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
      attributes: { task: safeTaskId(task) },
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

function openInBrowser(url) {
  return new Promise((resolve, reject) => {
    execFile("open", [url], (err) => (err ? reject(err) : resolve()));
  });
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://127.0.0.1:${PORT}`);

  if (req.method === "GET" && url.pathname === "/token") {
    try {
      json(res, 200, makeToken(url.searchParams.get("task")));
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
});
