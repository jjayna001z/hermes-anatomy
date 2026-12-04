// serve.mjs: dev server เล็ก ๆ สำหรับเปิดเว็บบทเรียน ไม่มี dependency (ใช้แค่ Node ใน container)
// รันผ่าน: docker compose up  → เปิด http://127.0.0.1:8080/
// อ่านไฟล์จากโฟลเดอร์ site/ ทุกครั้งที่มี request จึงแก้ไฟล์แล้วกด refresh ได้ทันที
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", process.env.SITE_DIR || "site");
const PORT = Number(process.env.PORT || 8080);
const HOST = process.env.HOST || "0.0.0.0"; // ใน container ต้องฟังทุก interface ฝั่ง Windows จำกัดเองด้วย 127.0.0.1 ใน compose.yaml

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".ico": "image/x-icon",
  ".md": "text/markdown; charset=utf-8",
  ".txt": "text/plain; charset=utf-8"
};

// แปลง URL เป็น path ของไฟล์ และกันไม่ให้หลุดออกนอกโฟลเดอร์ site/
export function resolveRequest(root, urlPath) {
  let p;
  try { p = decodeURIComponent(urlPath.split("?")[0]); } catch { return null; }
  const full = path.resolve(root, "." + path.posix.normalize("/" + p));
  if (full !== root && !full.startsWith(root + path.sep)) return null;
  return full;
}

function handle(req, res) {
  const started = Date.now();
  let file = resolveRequest(ROOT, req.url);
  const done = (code) => console.log(`${new Date().toISOString()} ${req.method} ${req.url} → ${code} (${Date.now() - started}ms)`);
  if (!file) { res.writeHead(400); res.end("bad path"); return done(400); }
  fs.stat(file, (err, st) => {
    if (!err && st.isDirectory()) {
      if (!req.url.split("?")[0].endsWith("/")) {
        res.writeHead(301, { Location: req.url.replace(/(\?|$)/, "/$1") });
        res.end();
        return done(301);
      }
      file = path.join(file, "index.html");
    }
    fs.readFile(file, (err2, data) => {
      if (err2) { res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" }); res.end("404 ไม่พบไฟล์: " + req.url); return done(404); }
      res.writeHead(200, { "Content-Type": TYPES[path.extname(file)] || "application/octet-stream", "Cache-Control": "no-store" });
      res.end(data);
      done(200);
    });
  });
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  http.createServer(handle).listen(PORT, HOST, () => {
    console.log(`hermes-anatomy dev server: เสิร์ฟ ${ROOT}`);
    console.log(`ฟังที่ ${HOST}:${PORT} ใน container → เปิด http://127.0.0.1:8080/ บน Windows (หรือ port ที่ตั้งใน WEB_PORT)`);
  });
}
