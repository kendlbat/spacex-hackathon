import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const PORT = 8090;
const ENV_PATH = path.resolve(ROOT, "../../.env");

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

function makeToken() {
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

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://127.0.0.1:${PORT}`);

  if (req.method === "GET" && url.pathname === "/token") {
    try {
      json(res, 200, makeToken());
    } catch (e) {
      json(res, e.status || 500, { error: "token unavailable" });
    }
    return;
  }

  if (req.method === "GET" && url.pathname === "/status") {
    try {
      const r = await fetch("http://localhost:3001/api/status");
      const body = await r.text();
      res.writeHead(r.status, {
        "content-type": r.headers.get("content-type") || "application/json; charset=utf-8",
        "cache-control": "no-store",
      });
      res.end(body);
    } catch {
      json(res, 502, { error: "status unavailable" });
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
