import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const PORT = 8080;
const WATCH = ["index.html", "style.css"];
const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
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

if (process.argv.includes("--reset")) {
  for (const name of WATCH) {
    fs.copyFileSync(path.join(ROOT, "original", name), path.join(ROOT, name));
  }
}

function newestMtime() {
  return String(Math.max(...WATCH.map((name) => fs.statSync(path.join(ROOT, name)).mtimeMs)));
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url, `http://localhost:${PORT}`);

  if (url.pathname === "/__version") {
    res.writeHead(200, { "content-type": "text/plain; charset=utf-8", "cache-control": "no-store" });
    res.end(newestMtime());
    return;
  }

  const rel = url.pathname === "/" ? "index.html" : url.pathname.replace(/^\/+/, "");
  const abs = path.normalize(path.join(ROOT, rel));
  if (!abs.startsWith(ROOT + path.sep) && abs !== ROOT) {
    res.writeHead(403);
    res.end("Forbidden");
    return;
  }
  if (rel.startsWith("original/") || rel === "serve.mjs") {
    res.writeHead(404);
    res.end("Not found");
    return;
  }

  fs.readFile(abs, (err, data) => {
    if (err) {
      res.writeHead(404);
      res.end("Not found");
      return;
    }
    const ext = path.extname(abs);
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
  console.log(`Café Sonnenschein at http://localhost:${PORT}`);
});
