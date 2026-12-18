import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const PORT = 8080;
const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".ico": "image/x-icon",
};

const RELOAD = `<script>
(() => {
  let last;
  setInterval(async () => {
    try {
      const v = await fetch("/__version").then((r) => r.text());
      if (last === undefined) last = v;
      else if (v !== last) location.reload();
    } catch {}
  }, 1000);
})();
</script>`;

function walkFiles(dir, base = dir, skipOriginal = false) {
  const out = [];
  for (const name of fs.readdirSync(dir)) {
    if (name === "serve.mjs") continue;
    if (skipOriginal && name === "original") continue;
    const abs = path.join(dir, name);
    const rel = path.relative(base, abs);
    if (fs.statSync(abs).isDirectory()) out.push(...walkFiles(abs, base, skipOriginal));
    else out.push(rel);
  }
  return out;
}

function copyOriginals() {
  const srcRoot = path.join(ROOT, "original");
  for (const rel of walkFiles(srcRoot)) {
    const dest = path.join(ROOT, rel);
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.copyFileSync(path.join(srcRoot, rel), dest);
  }
}

if (process.argv.includes("--reset")) copyOriginals();

function newestMtime() {
  const files = walkFiles(ROOT, ROOT, true);
  return String(Math.max(0, ...files.map((rel) => fs.statSync(path.join(ROOT, rel)).mtimeMs)));
}

function resolveFile(urlPath) {
  const rel = urlPath === "/" ? "index.html" : urlPath.replace(/^\/+/, "");
  let abs = path.normalize(path.join(ROOT, rel));
  if (!abs.startsWith(ROOT + path.sep) && abs !== ROOT) return { forbidden: true };
  if (rel === "original" || rel.startsWith("original/") || rel === "serve.mjs") return { missing: true };
  try {
    if (fs.statSync(abs).isDirectory()) {
      abs = path.join(abs, "index.html");
      if (!abs.startsWith(ROOT + path.sep)) return { forbidden: true };
    }
  } catch {
    return { missing: true };
  }
  return { abs };
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url, `http://localhost:${PORT}`);

  if (url.pathname === "/__version") {
    res.writeHead(200, { "content-type": "text/plain; charset=utf-8", "cache-control": "no-store" });
    res.end(newestMtime());
    return;
  }

  const found = resolveFile(url.pathname);
  if (found.forbidden) {
    res.writeHead(403);
    res.end("Forbidden");
    return;
  }
  if (found.missing) {
    res.writeHead(404);
    res.end("Not found");
    return;
  }

  fs.readFile(found.abs, (err, data) => {
    if (err) {
      res.writeHead(404);
      res.end("Not found");
      return;
    }
    const ext = path.extname(found.abs);
    if (ext === ".html") {
      data = Buffer.from(String(data).replace("</body>", `${RELOAD}</body>`));
    }
    res.writeHead(200, {
      "content-type": TYPES[ext] || "application/octet-stream",
      "cache-control": "no-store",
    });
    res.end(data);
  });
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`Enkl demo sites at http://localhost:${PORT}`);
});
