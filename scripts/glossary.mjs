// glossary.mjs: สร้างหัวข้อ "คำศัพท์ที่ควรรู้" จาก site/data/glossary.json (ไม่มี dependency)
//
// ทำ 3 อย่าง:
//   1. ใส่/อัปเดตหัวข้อคำศัพท์ท้ายหน้าเว็บของบท (site/lessons/NN-*.html) ก่อน </main>
//   2. ใส่/อัปเดตหัวข้อคำศัพท์ท้าย notes/NN-*.md
//   3. สร้างหน้ารวมคำศัพท์ทุกบท site/glossary.html (ลิงก์กลับไปบทต้นทาง)
// ส่วนที่สร้างอยู่ระหว่าง <!-- glossary:start ... --> กับ <!-- glossary:end --> ห้ามแก้มือ ให้แก้ glossary.json แล้วรันใหม่
//
// ใช้งาน (บนเครื่องผู้เรียนรันผ่าน Docker):
//   docker compose run --rm glossary        → เขียนไฟล์
//   node scripts/glossary.mjs --check       → ไม่เขียน แค่บอกว่าไฟล์ไหนไม่ตรงกับ glossary.json (check.mjs ใช้)
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const START = "<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->";
export const END = "<!-- glossary:end -->";
const BLOCK_RE = /[ \t]*<!-- glossary:start[\s\S]*?<!-- glossary:end -->\n?/;
export const HEADING = "คำศัพท์ที่ควรรู้";

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
// `code` → <code>code</code> ส่วนอื่น escape ตามปกติ
const inline = (s) => String(s).split(/(`[^`]+`)/).map((p) => (p.startsWith("`") && p.endsWith("`") && p.length > 1 ? `<code>${esc(p.slice(1, -1))}</code>` : esc(p))).join("");
const plain = (s) => String(s).replace(/`/g, "");
const mdCell = (s) => String(s).replace(/\|/g, "\\|").replace(/\n/g, " ");

export function load(root) {
  const site = path.join(root, "site");
  const G = JSON.parse(fs.readFileSync(path.join(site, "data/glossary.json"), "utf8"));
  const L = JSON.parse(fs.readFileSync(path.join(site, "data/lessons.json"), "utf8"));
  const lessons = new Map(L.lessons.map((l) => [l.id, l]));
  const notesDir = path.join(root, "notes");
  const notes = new Map();
  if (fs.existsSync(notesDir)) for (const f of fs.readdirSync(notesDir)) { const m = f.match(/^(\d\d)-.*\.md$/); if (m) notes.set(m[1], f); }
  const byId = new Map();
  for (const [lid, e] of Object.entries(G.lessons || {})) for (const t of e.terms || []) byId.set(t.id, { ...t, lesson: lid });
  return { G, lessons, notes, byId, site, root };
}

// เลขหัวข้อ: มากกว่าเลขหัวข้อ h2 / ## ที่มากที่สุดในไฟล์ (ไม่นับบล็อกคำศัพท์เดิม) อยู่ 1
function nextNumber(text, re) {
  let n = 0;
  for (const m of text.replace(BLOCK_RE, "").matchAll(re)) n = Math.max(n, Number(m[1]));
  return n ? `${n + 1}. ` : "";
}

const lessonLabel = (ctx, id) => `บท ${id}`;
const pageOf = (ctx, id) => (ctx.lessons.get(id) || {}).page || null; // "lessons/NN-x.html"

export function renderHtml(ctx, id, current) {
  const e = ctx.G.lessons[id];
  const num = nextNumber(current, /<h2\b[^>]*>(\d+)\./g);
  const items = e.terms.map((t) =>
    `      <div class="g-item" id="g-${esc(t.id)}">\n` +
    `        <dt>${inline(t.term)}</dt>\n` +
    `        <dd><p class="g-simple">${inline(t.simple)}</p><p class="g-analogy"><b>นึกภาพ:</b> ${inline(t.analogy)}</p></dd>\n` +
    `      </div>`).join("\n");
  const see = (e.seeAlso || []).map((sid) => {
    const t = ctx.byId.get(sid);
    const page = path.basename(pageOf(ctx, t.lesson));
    return `<a href="${esc(page)}#g-${esc(sid)}">${inline(t.term)}</a> (${lessonLabel(ctx, t.lesson)})`;
  });
  return [
    `    ${START}`,
    `    <h2 id="glossary">${num}${HEADING}</h2>`,
    `    <p class="meta">คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · ดูคำศัพท์ทุกบทได้ที่ <a href="../glossary.html">หน้ารวมคำศัพท์</a></p>`,
    `    <dl class="glossary">`,
    items,
    `    </dl>`,
    see.length ? `    <p class="g-seealso"><b>คำที่เคยอธิบายแล้วและใช้ในบทนี้:</b> ${see.join(" · ")}</p>` : null,
    `    ${END}`
  ].filter((x) => x !== null).join("\n") + "\n";
}

export function renderMd(ctx, id, current) {
  const e = ctx.G.lessons[id];
  const num = nextNumber(current, /^## (\d+)[. ]/gm);
  const rows = e.terms.map((t) => `| ${mdCell(t.term)} | ${mdCell(t.simple)} | ${mdCell(t.analogy)} |`);
  const see = (e.seeAlso || []).map((sid) => {
    const t = ctx.byId.get(sid);
    const f = ctx.notes.get(t.lesson);
    return f ? `[${plain(t.term)}](${f}) (${lessonLabel(ctx, t.lesson)})` : `${plain(t.term)} (${lessonLabel(ctx, t.lesson)})`;
  });
  return [
    START,
    `## ${num}${HEADING}`,
    "",
    "คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`",
    "",
    "| คำ | ความหมายแบบง่าย | นึกภาพ |",
    "|---|---|---|",
    ...rows,
    ...(see.length ? ["", `**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** ${see.join(" · ")}`] : []),
    END
  ].join("\n") + "\n";
}

// แทนบล็อกเดิม หรือใส่ใหม่ (html: ก่อน </main>, md: ท้ายไฟล์)
export function inject(current, block, kind) {
  if (BLOCK_RE.test(current)) return current.replace(BLOCK_RE, block);
  if (kind === "html") {
    const i = current.lastIndexOf("  </main>");
    if (i < 0) throw new Error("ไม่พบ </main>");
    return current.slice(0, i) + "\n" + block + current.slice(i);
  }
  return current.replace(/\s*$/, "\n\n") + block;
}

export function renderIndex(ctx) {
  const ids = Object.keys(ctx.G.lessons).sort();
  const total = ids.reduce((n, id) => n + ctx.G.lessons[id].terms.length, 0);
  const sections = ids.map((id) => {
    const l = ctx.lessons.get(id) || { title: "" };
    const page = pageOf(ctx, id);
    const head = page ? `<a href="${esc(page)}#glossary">${lessonLabel(ctx, id)}: ${inline(l.title)}</a>` : `${lessonLabel(ctx, id)}: ${inline(l.title)}`;
    const items = ctx.G.lessons[id].terms.map((t) =>
      `      <div class="g-item" data-text="${esc((plain(t.term) + " " + plain(t.simple) + " " + plain(t.analogy)).toLowerCase())}">\n` +
      `        <dt>${page ? `<a href="${esc(page)}#g-${esc(t.id)}">${inline(t.term)}</a>` : inline(t.term)} <span class="badge">${lessonLabel(ctx, id)}</span></dt>\n` +
      `        <dd><p class="g-simple">${inline(t.simple)}</p><p class="g-analogy"><b>นึกภาพ:</b> ${inline(t.analogy)}</p></dd>\n` +
      `      </div>`).join("\n");
    return `    <section class="g-lesson" id="lesson-${id}">\n      <h2>${head}</h2>\n    <dl class="glossary">\n${items}\n    </dl>\n    </section>`;
  }).join("\n");
  return `<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>คำศัพท์ทุกบท · Hermes Anatomy</title>
  <link rel="stylesheet" href="assets/style.css">
  <script src="assets/config.js"></script>
  <script src="assets/site.js" defer></script>
</head>
<body>
  <!-- หน้านี้สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ -->
  <nav class="topbar">
    <a class="brand" href="index.html">Hermes Anatomy</a>
    <a href="index.html">← Timeline</a>
    <span class="badge" data-version-label></span>
    <span class="spacer"></span>
    <span class="meta" data-upstream-label></span>
  </nav>
  <main>
    <h1>คำศัพท์ทุกบท</h1>
    <p class="lead">รวม ${total} คำจาก ${ids.length} บท เรียงตามบทที่อธิบายครั้งแรก กดชื่อคำเพื่อไปที่บทต้นทาง (ศัพท์ ชื่อไฟล์ และคำสั่งเป็นภาษาอังกฤษ คำอธิบายเป็นภาษาไทย)</p>
    <p><label for="g-filter">ค้นคำ: </label><input id="g-filter" type="search" placeholder="เช่น bind mount, port, ตู้เย็น" autocomplete="off"> <span class="meta" id="g-count"></span></p>
    <p class="meta">ไปที่บท: ${ids.map((id) => `<a href="#lesson-${id}">${id}</a>`).join(" · ")}</p>
${sections}
  </main>
  <footer>
    hermes-anatomy · เนื้อหาอ้างอิงโค้ด <span data-upstream-label></span> ·
    <a href="https://github.com/jjayna001z/hermes-anatomy">GitHub</a>
  </footer>
  <script>
    // ค้นคำ: ซ่อนคำที่ไม่ตรง และซ่อนบทที่ไม่เหลือคำ
    (function () {
      var box = document.getElementById("g-filter"), count = document.getElementById("g-count");
      function run() {
        var q = box.value.trim().toLowerCase(), shown = 0;
        document.querySelectorAll(".g-lesson").forEach(function (sec) {
          var any = false;
          sec.querySelectorAll(".g-item").forEach(function (it) {
            var ok = !q || it.getAttribute("data-text").indexOf(q) >= 0;
            it.hidden = !ok; if (ok) { any = true; shown++; }
          });
          sec.hidden = !any;
        });
        count.textContent = q ? "เจอ " + shown + " คำ" : "";
      }
      box.addEventListener("input", run);
    })();
  </script>
</body>
</html>
`;
}

// คืนรายการไฟล์ที่ไม่ตรงกับ glossary.json (write = เขียนทับให้ตรง)
export function sync({ root, write = false }) {
  const ctx = load(root);
  const changed = [];
  const put = (file, next) => {
    const cur = fs.existsSync(file) ? fs.readFileSync(file, "utf8") : null;
    if (cur === next) return;
    changed.push(path.relative(root, file));
    if (write) fs.writeFileSync(file, next);
  };
  for (const id of Object.keys(ctx.G.lessons).sort()) {
    const page = pageOf(ctx, id);
    if (page && fs.existsSync(path.join(ctx.site, page))) {
      const f = path.join(ctx.site, page), cur = fs.readFileSync(f, "utf8");
      put(f, inject(cur, renderHtml(ctx, id, cur), "html"));
    }
    const nf = ctx.notes.get(id);
    if (nf) {
      const f = path.join(root, "notes", nf), cur = fs.readFileSync(f, "utf8");
      put(f, inject(cur, renderMd(ctx, id, cur), "md"));
    }
  }
  put(path.join(ctx.site, "glossary.html"), renderIndex(ctx));
  return changed;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
  const check = process.argv.includes("--check");
  try {
    const changed = sync({ root, write: !check });
    if (check) {
      changed.forEach((f) => console.log("ไม่ตรงกับ glossary.json: " + f));
      console.log(changed.length ? `ต้องรัน glossary ใหม่ ${changed.length} ไฟล์` : "คำศัพท์ตรงกับ glossary.json ทุกไฟล์");
      process.exit(changed.length ? 1 : 0);
    }
    console.log(changed.length ? `อัปเดตคำศัพท์ ${changed.length} ไฟล์:\n  ` + changed.join("\n  ") : "ไม่มีไฟล์ต้องอัปเดต");
  } catch (e) {
    console.error("glossary ไม่ผ่าน: " + e.message);
    process.exit(1);
  }
}
