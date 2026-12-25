// check.mjs: ตรวจเว็บบทเรียนก่อน build (ไม่มี dependency)
// - lessons.json / anatomy.json / flows/*.json ถูกรูปแบบ
// - ลิงก์โค้ด (a.code-ref) ชี้ไฟล์และบรรทัดที่มีจริงใน upstream/hermes-agent ที่ปักหมุด
// - กล่องคำสั่ง (.cmd) มีครบ 6 ส่วนตามรูปแบบการเขียนคำสั่ง
// - หน้าที่มี <main data-step-flows> (บท 18 ขึ้นไป): ทุกกล่องคำสั่งมี diagram การทำงานของโปรแกรมวางติดกัน
//   แบบ static (section.step-flow-wrap ไม่มี <details>) · บท 18: ทุก node มี role และทุกขั้นย่อยมี simple + analogy
//   · บท 19 ขึ้นไป: role / simple / analogy ไม่บังคับ (ใส่เฉพาะส่วนที่เข้าใจยากหรือของใหม่) แต่ทุกขั้นย่อยต้องมี label
//     และคำอธิบายอย่างน้อยหนึ่งแบบ (simple หรือ explain) และถ้าใส่ analogy ต้องมี simple คู่กัน
// - บท 36 ขึ้นไป: กล่อง 📋 ต้องมีสรุปผลใน 1 ประโยค (.gist) + ตารางอ่านผลทีละส่วน (table.read-out) · บท 42 ขึ้นไปมี "อ่านผลแบบง่าย" (.out-plain) ด้วย
// - บท 40 ขึ้นไป: ทุกกล่องคำสั่งมี "คำสั่งนี้ทำอะไร" (.plain) คำอธิบายสั้นภาษาง่ายใต้คำสั่ง
// - คำศัพท์ที่ควรรู้ (site/data/glossary.json): ทุกคำมี term / simple / analogy, id และชื่อคำไม่ซ้ำข้ามบท,
//   seeAlso ชี้คำของบทก่อนหน้า · บท 22 ขึ้นไปต้องมีหัวข้อนี้ (อย่างน้อย 3 คำ) ทั้งในหน้าเว็บและ notes
//   · หน้าเว็บ, notes และ site/glossary.html ต้องตรงกับ glossary.json (สร้างด้วย docker compose run --rm glossary)
// - บท 44 ขึ้นไป: ต้นบทมี "บทนี้จะได้เรียนรู้อะไร" (section.learn) อย่างน้อย 3 ข้อ และตาราง "ผลที่คาดว่าจะได้รับ" (table.outcomes) · การทดลองแบบเทียบ 2 ทาง (🔀 กล่อง data-variant) อย่างน้อย 2 กล่อง
// - กล่องไฟล์ (.file) มี path และเนื้อไฟล์ · บท 42 ขึ้นไปมี "โค้ดนี้ทำอะไร (ฉบับย่อ)" (.code-plain)
// - ลิงก์ภายในเว็บไม่เสีย
// - ไม่มี secret หลุดในไฟล์ของ repo
// รัน: docker compose run --rm check
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { sync as glossarySync, HEADING as GLOSSARY_HEADING } from "./glossary.mjs";

const SHELLS = ["cmd", "powershell", "container", "ui", "browser"];
const STATUSES = ["done", "planned"];
const GLOSSARY_FROM = 22;     // บทแรกที่บังคับหัวข้อ "คำศัพท์ที่ควรรู้"
const GLOSSARY_MIN_TERMS = 3; // จำนวนคำขั้นต่ำต่อบท (บทที่บังคับ)

function walk(dir, skip, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (skip.includes(e.name)) continue;
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, skip, out); else out.push(p);
  }
  return out;
}

function attrs(tag) {
  const a = {};
  for (const m of tag.matchAll(/([a-zA-Z_:][-a-zA-Z0-9_:.]*)(?:\s*=\s*("([^"]*)"|'([^']*)'|([^\s>]+)))?/g)) {
    a[m[1]] = (m[3] ?? m[4] ?? m[5] ?? "").replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
  }
  return a;
}

// หา element ทั้งก้อน (รวม tag ซ้อน) ที่ขึ้นต้นด้วย opening tag ที่ index start
function elementAt(html, start, name) {
  const re = new RegExp(`<(/?)${name}\\b[^>]*>`, "gi");
  re.lastIndex = start;
  let depth = 0, m;
  while ((m = re.exec(html))) {
    depth += m[1] ? -1 : 1;
    if (depth === 0) return html.slice(start, re.lastIndex);
  }
  return html.slice(start);
}

function lineOf(html, idx) { return html.slice(0, idx).split("\n").length; }

export function runChecks({ root = process.cwd(), requireUpstream = false } = {}) {
  const errors = [], warnings = [];
  const site = path.join(root, "site");
  const rel = (p) => path.relative(root, p);
  const upstream = path.join(root, "upstream", "hermes-agent");
  const hasUpstream = fs.existsSync(path.join(upstream, "Dockerfile"));
  if (!hasUpstream) {
    (requireUpstream ? errors : warnings).push("ไม่พบ upstream/hermes-agent (ยังไม่ได้ git submodule update --init) จึงข้ามการตรวจลิงก์โค้ด");
  }

  // ---- lessons.json ----
  let lessons = { lessons: [], phases: [] }, anatomy = { nodes: [], edges: [] };
  try { lessons = JSON.parse(fs.readFileSync(path.join(site, "data/lessons.json"), "utf8")); } catch (e) { errors.push("site/data/lessons.json: " + e.message); }
  try { anatomy = JSON.parse(fs.readFileSync(path.join(site, "data/anatomy.json"), "utf8")); } catch (e) { errors.push("site/data/anatomy.json: " + e.message); }
  const nodeIds = new Set(anatomy.nodes.filter((n) => n.id).map((n) => n.id));
  const nodeKeys = new Set(anatomy.nodes.map((n) => n.id || n.label));
  for (const e of anatomy.edges || []) {
    if (!nodeKeys.has(e.from) || !nodeKeys.has(e.to)) errors.push(`anatomy.json: edge ${e.from} → ${e.to} อ้าง node ที่ไม่มี`);
    if (!Array.isArray(e.points) || e.points.length < 2) errors.push(`anatomy.json: edge ${e.from} → ${e.to} ต้องมี points อย่างน้อย 2 จุด`);
  }
  const phaseIds = new Set(lessons.phases.map((p) => p.id));
  const seen = new Set();
  for (const l of lessons.lessons) {
    const where = `lessons.json บท ${l.id}`;
    if (!/^\d\d$/.test(l.id)) errors.push(`${where}: id ต้องเป็นตัวเลข 2 หลัก`);
    if (seen.has(l.id)) errors.push(`${where}: id ซ้ำ`);
    seen.add(l.id);
    if (!phaseIds.has(l.phase)) errors.push(`${where}: phase ${l.phase} ไม่มีใน phases`);
    if (!STATUSES.includes(l.status)) errors.push(`${where}: status ต้องเป็น ${STATUSES.join("/")}`);
    for (const a of l.anatomy) if (!nodeIds.has(a)) errors.push(`${where}: anatomy "${a}" ไม่มีใน anatomy.json`);
    for (const s of l.shells) if (!["cmd", "powershell", "container"].includes(s)) errors.push(`${where}: shell "${s}" ไม่รู้จัก`);
    if (l.page && !fs.existsSync(path.join(site, l.page))) errors.push(`${where}: ไม่พบหน้า ${l.page}`);
    if (l.status === "done" && (!l.page || !l.date)) errors.push(`${where}: บทที่ done ต้องมี page และ date`);
  }

  // ---- roadmap.json: ทุกบทต้องมีเกรดความสำคัญต่อโปรเจกต์ (หน้า site/roadmap.html) ----
  try {
    const rm = JSON.parse(fs.readFileSync(path.join(site, "data/roadmap.json"), "utf8"));
    const grades = Object.keys(rm.grades || {});
    for (const l of lessons.lessons) {
      const x = (rm.lessons || {})[l.id];
      if (!x) errors.push(`roadmap.json: บท ${l.id} ยังไม่มีเกรด (ใส่ g และ why)`);
      else if (!grades.includes(x.g) || !String(x.why || "").trim()) errors.push(`roadmap.json บท ${l.id}: ต้องมี g เป็น ${grades.join("/")} และ why`);
    }
    for (const id of Object.keys(rm.lessons || {})) if (!seen.has(id)) errors.push(`roadmap.json: บท ${id} ไม่มีใน lessons.json`);
    for (const f of rm.focus || []) for (const id of f.ids || []) if (!seen.has(id)) errors.push(`roadmap.json focus: บท ${id} ไม่มีใน lessons.json`);
  } catch (e) { errors.push("site/data/roadmap.json: " + e.message); }

  // ---- คำศัพท์ที่ควรรู้ ----
  let glossary = null;
  try { glossary = JSON.parse(fs.readFileSync(path.join(site, "data/glossary.json"), "utf8")); } catch (e) { errors.push("site/data/glossary.json: " + e.message); }
  if (glossary) {
    const G = glossary.lessons || {};
    const termLesson = new Map(), termNames = new Map();
    for (const lid of Object.keys(G).sort()) {
      const where = `glossary.json บท ${lid}`;
      if (!seen.has(lid)) errors.push(`${where}: ไม่มีบทนี้ใน lessons.json`);
      const terms = G[lid].terms;
      if (!Array.isArray(terms) || !terms.length) { errors.push(`${where}: ต้องมี terms อย่างน้อย 1 คำ`); continue; }
      for (const t of terms) {
        if (!/^[a-z0-9][a-z0-9-]*$/.test(t.id || "")) errors.push(`${where}: id "${t.id}" ต้องเป็นตัวเล็ก ตัวเลข และ - เท่านั้น`);
        for (const k of ["term", "simple", "analogy"]) if (!t[k] || !String(t[k]).trim()) errors.push(`${where} คำ ${t.id}: ต้องมี ${k}${k === "analogy" ? " (ภาพเปรียบเทียบ)" : k === "simple" ? " (คำอธิบายภาษาง่าย)" : ""}`);
        if (termLesson.has(t.id)) errors.push(`${where}: id "${t.id}" ซ้ำกับบท ${termLesson.get(t.id)} (คำเดิมให้ใส่ใน seeAlso แทน)`);
        termLesson.set(t.id, lid);
        const name = String(t.term || "").replace(/`/g, "").trim().toLowerCase();
        if (termNames.has(name)) errors.push(`${where}: คำ "${t.term}" ซ้ำกับบท ${termNames.get(name)} (คำเดิมให้ใส่ใน seeAlso แทน)`);
        termNames.set(name, lid);
      }
    }
    for (const lid of Object.keys(G)) for (const sid of G[lid].seeAlso || []) {
      if (!termLesson.has(sid)) errors.push(`glossary.json บท ${lid}: seeAlso "${sid}" ไม่มีคำนี้`);
      else if (termLesson.get(sid) >= lid) errors.push(`glossary.json บท ${lid}: seeAlso "${sid}" ต้องเป็นคำของบทก่อนหน้า (อยู่บท ${termLesson.get(sid)})`);
    }
    // บท 22 ขึ้นไป: บังคับหัวข้อคำศัพท์
    const notesDir = path.join(root, "notes");
    const notesFiles = fs.existsSync(notesDir) ? fs.readdirSync(notesDir) : [];
    for (const l of lessons.lessons) {
      if (Number(l.id) < GLOSSARY_FROM || !l.page || !fs.existsSync(path.join(site, l.page))) continue;
      const where = `บท ${l.id}`;
      const n = ((G[l.id] || {}).terms || []).length;
      if (n < GLOSSARY_MIN_TERMS) errors.push(`${where}: ต้องมีหัวข้อ "${GLOSSARY_HEADING}" อย่างน้อย ${GLOSSARY_MIN_TERMS} คำใน site/data/glossary.json (ตอนนี้ ${n} คำ)`);
      if (!fs.readFileSync(path.join(site, l.page), "utf8").includes('<h2 id="glossary">')) errors.push(`${where}: ${l.page} ไม่มีหัวข้อ "${GLOSSARY_HEADING}" (รัน docker compose run --rm glossary)`);
      const nf = notesFiles.find((f) => f.startsWith(l.id + "-") && f.endsWith(".md"));
      if (!nf) errors.push(`${where}: ไม่พบ notes/${l.id}-*.md`);
      else if (!fs.readFileSync(path.join(notesDir, nf), "utf8").includes(GLOSSARY_HEADING)) errors.push(`${where}: notes/${nf} ไม่มีหัวข้อ "${GLOSSARY_HEADING}" (รัน docker compose run --rm glossary)`);
    }
    // ไฟล์ที่สร้างต้องตรงกับ glossary.json
    if (!errors.some((e) => e.startsWith("glossary.json"))) {
      try {
        for (const f of glossarySync({ root, write: false })) errors.push(`${f}: หัวข้อคำศัพท์ไม่ตรงกับ site/data/glossary.json (รัน docker compose run --rm glossary)`);
      } catch (e) { errors.push("glossary.mjs: " + e.message); }
    }
  }

  // ---- HTML ----
  const htmlFiles = walk(site, []).filter((f) => f.endsWith(".html"));
  for (const file of htmlFiles) {
    const html = fs.readFileSync(file, "utf8");
    const R = rel(file);

    // ลิงก์โค้ด
    for (const m of html.matchAll(/<a\b[^>]*class="[^"]*\bcode-ref\b[^"]*"[^>]*>/g)) {
      const a = attrs(m[0]), at = `${R}:${lineOf(html, m.index)}`;
      if (!a["data-path"]) { errors.push(`${at}: code-ref ไม่มี data-path`); continue; }
      const base = a["data-repo"] === "self" ? root : upstream;
      if (a["data-repo"] !== "self" && !hasUpstream) continue;
      const target = path.join(base, a["data-path"]);
      if (!fs.existsSync(target)) { errors.push(`${at}: ไม่พบไฟล์ ${a["data-path"]}`); continue; }
      if (a["data-line"]) {
        const [s, e = s] = a["data-line"].split("-").map(Number);
        const lines = fs.readFileSync(target, "utf8").split("\n");
        if (!(s >= 1 && e >= s && e <= lines.length)) { errors.push(`${at}: บรรทัด ${a["data-line"]} เกินความยาวไฟล์ ${a["data-path"]} (${lines.length} บรรทัด)`); continue; }
        if (a["data-expect"] && !lines.slice(s - 1, e).join("\n").includes(a["data-expect"])) {
          errors.push(`${at}: ${a["data-path"]}:${a["data-line"]} ไม่มีข้อความ "${a["data-expect"]}"`);
        }
      } else if (a["data-expect"] && !fs.readFileSync(target, "utf8").includes(a["data-expect"])) {
        errors.push(`${at}: ${a["data-path"]} ไม่มีข้อความ "${a["data-expect"]}"`);
      }
    }

    // บท 44 ขึ้นไป: ต้นบทต้องมี "บทนี้จะได้เรียนรู้อะไร" เป็นข้อ ๆ (section.learn, อย่างน้อย 3 ข้อ) ผู้เรียนขอ 2026-12-17
    const pageLesson = Number((path.basename(file).match(/^(\d\d)-/) || [])[1]);
    if (pageLesson >= 44) {
      const li = html.indexOf('class="learn"');
      const learn = li < 0 ? "" : elementAt(html, html.lastIndexOf("<section", li), "section");
      if (!learn.includes("บทนี้จะได้เรียนรู้อะไร") || (learn.match(/<li>/g) || []).length < 3) errors.push(`${R}: บท 44 ขึ้นไปต้องมีกล่อง "บทนี้จะได้เรียนรู้อะไร" (section.learn) อย่างน้อย 3 ข้อ`);
      // และการทดลองแบบเทียบ 2 ทาง (🔀 ลองอีกแบบ) อย่างน้อย 2 กล่อง: กล่องคำสั่งที่มี data-variant ต้องมี "ทายก่อนรัน" (.predict) ตารางเทียบ (table.vs) และ "ได้เรียนรู้อะไรจากการเทียบ" (.take) ผู้เรียนขอ 2026-12-17
      const variants = [...html.matchAll(/<div\b[^>]*class="cmd"[^>]*data-variant[^>]*>/g)].map((m) => elementAt(html, m.index, "div"));
      if (variants.length < 2) errors.push(`${R}: บท 44 ขึ้นไปต้องมีการทดลองแบบเทียบ 2 ทาง (กล่องคำสั่ง data-variant) อย่างน้อย 2 กล่อง`);
      for (const v of variants) if (!(v.includes('class="predict"') && v.includes('class="vs"') && v.includes('class="take"'))) errors.push(`${R}: กล่อง 🔀 ลองอีกแบบ ต้องมี .predict, table.vs และ .take`);
      // และตาราง "ผลที่คาดว่าจะได้รับ" (table.outcomes): ทดลองแล้วเห็นอะไร คู่กับเอาไปใช้จริงยังไง อย่างน้อย 2 แถว
      if (!learn.includes('class="outcomes"') || (learn.match(/<tr><td>/g) || []).length < 2) errors.push(`${R}: บท 44 ขึ้นไปต้องมีตาราง "ผลที่คาดว่าจะได้รับ" (table.outcomes) อย่างน้อย 2 แถว ในกล่อง section.learn`);
    }

    // บท 50 ขึ้นไป: ท้ายการทดลองต้องมีตาราง token (#tokens), "ปัญหาและอุปสรรคที่เจอ" (#problems) และแบบให้คะแนน score.md ผู้เรียนขอ 2026-12-21
    if (pageLesson >= 50) {
      if (!/<h2 id="tokens"/.test(html)) errors.push(`${R}: บท 50 ขึ้นไปต้องมีหัวข้อผลการใช้ token (h2#tokens)`);
      if (!/<h2 id="problems"[^>]*>[^<]*ปัญหาและอุปสรรคที่เจอ/.test(html)) errors.push(`${R}: บท 50 ขึ้นไปต้องมีหัวข้อ "ปัญหาและอุปสรรคที่เจอ" (h2#problems)`);
      if (!html.includes("score.md")) errors.push(`${R}: บท 50 ขึ้นไปต้องมีแบบให้คะแนน score.md`);
    }

    // บท 54 ขึ้นไปที่มีการทดลอง: แบ่ง Hands-on เป็นหัวข้อใหญ่ (section.part จาก PARTS ใน authoring/dataNN.py) ผู้เรียนขอ 2026-12-23 และ 2026-12-25
    if (pageLesson >= 54 && html.includes('id="handson"')) {
      const parts = [...html.matchAll(/<section class="part"[^>]*>/g)].map((m) => elementAt(html, m.index, "section"));
      const heads = parts.map((p) => (p.match(/<h3>([^<]*)/) || [])[1] || "");
      if (!html.includes('id="parts-overview"')) errors.push(`${R}: บท 54 ขึ้นไปต้องมีตารางรวมหัวข้อใหญ่ (h3#parts-overview)`);
      if (!heads.some((h) => h.startsWith("การทดลองที่"))) errors.push(`${R}: บท 54 ขึ้นไปต้องมีหัวข้อใหญ่ "การทดลองที่ N: ..." (section.part)`);
      if (!heads.some((h) => h.startsWith("คืนค่าให้ Hermes"))) errors.push(`${R}: บท 54 ขึ้นไปต้องมีหัวข้อใหญ่ "คืนค่าให้ Hermes: ..." (section.part)`);
      for (const [i, p] of parts.entries()) if (!p.includes("ทำเพื่อ:") || !p.includes("จบแล้วควรเห็น:")) errors.push(`${R}: หัวข้อใหญ่ "${heads[i]}" ต้องบอก "ทำเพื่อ:" และ "จบแล้วควรเห็น:"`);
    }

    // กล่องคำสั่ง 6 ส่วน
    for (const m of html.matchAll(/<div\b[^>]*class="cmd"[^>]*>/g)) {
      const a = attrs(m[0]), at = `${R}:${lineOf(html, m.index)}`;
      const body = elementAt(html, m.index, "div");
      if (!SHELLS.includes(a["data-shell"])) errors.push(`${at}: กล่องคำสั่งต้องมี data-shell เป็น ${SHELLS.join("/")}`);
      if (!a["data-cwd"]) errors.push(`${at}: กล่องคำสั่งต้องบอกโฟลเดอร์/หน้าที่ต้องอยู่ (data-cwd)`);
      const need = { "class=\"purpose\"": "ทำไปเพื่ออะไร (.purpose)", "class=\"run\"": "คำสั่ง (pre.run หรือ ol.run)", "class=\"explain\"": "อธิบายทีละส่วน (.explain)", "class=\"expect\"": "ผลที่ควรเห็น (details.expect)", "class=\"error\"": "ถ้า error (details.error)" };
      for (const [k, v] of Object.entries(need)) if (!body.includes(k)) errors.push(`${at}: กล่องคำสั่งขาด ${v}`);
      // บท 36 ขึ้นไป: กล่องที่ให้แปะผล (📋) ต้องอธิบายผลให้ย่อยง่าย = สรุปผลใน 1 ประโยค (.gist) + ตารางอ่านผลทีละส่วน (table.read-out)
      const boxLesson = Number((path.basename(file).match(/^(\d\d)-/) || [])[1]);
      // บท 40 ขึ้นไป: ใต้คำสั่งต้องมีคำอธิบายสั้นภาษาง่ายว่าคำสั่งนี้ทำอะไร (.plain) ผู้เรียนขอ 2026-12-15
      if (boxLesson >= 40 && !body.includes('class="plain"')) errors.push(`${at}: กล่องคำสั่งของบท 40 ขึ้นไปต้องมี "คำสั่งนี้ทำอะไร" (.plain) ใต้คำสั่ง`);
      if (boxLesson >= 36 && body.includes("📋") && !(body.includes('class="gist"') && body.includes("read-out"))) {
        errors.push(`${at}: กล่อง 📋 ของบท 36 ขึ้นไปต้องมี "สรุปผลใน 1 ประโยค" (.gist) และตาราง "อ่านผลทีละส่วน" (table.read-out) ในผลที่ควรเห็น`);
      }
      // บท 42 ขึ้นไป: กล่อง 📋 ต้องมี "อ่านผลแบบง่าย (ทีละช่วง)" (.out-plain) ผู้เรียนขอ 2026-12-17
      if (boxLesson >= 42 && body.includes("📋") && !body.includes('class="out-plain"')) errors.push(`${at}: กล่อง 📋 ของบท 42 ขึ้นไปต้องมี "อ่านผลแบบง่าย" (.out-plain) ในผลที่ควรเห็น`);
      if (a["data-shell"] === "cmd" || a["data-shell"] === "powershell") {
        const run = (body.match(/<pre class="run">([\s\S]*?)<\/pre>/) || [])[1] || "";
        if (/&amp;&amp;|&&/.test(run) && !a["data-allow-chain"]) errors.push(`${at}: ห้ามรวบหลายคำสั่งด้วย && (ถ้าตั้งใจ ให้อธิบายแล้วใส่ data-allow-chain)`);
      }
    }

    // quiz
    for (const m of html.matchAll(/<div\b[^>]*class="quiz"[^>]*>/g)) {
      const a = attrs(m[0]), at = `${R}:${lineOf(html, m.index)}`;
      const body = elementAt(html, m.index, "div");
      const n = (body.match(/<li\b/g) || []).length;
      const ans = Number(a["data-answer"]);
      if (!(ans >= 0 && ans < n)) errors.push(`${at}: quiz data-answer=${a["data-answer"]} ไม่อยู่ในตัวเลือก 0..${n - 1}`);
      if (!body.includes("class=\"why\"")) errors.push(`${at}: quiz ต้องมีคำอธิบาย (.why)`);
    }

    // data-flow
    const stepPage = /<main\b[^>]*data-step-flows/.test(html);
    // บทที่ 19 ขึ้นไป: คำอธิบายภาษาง่ายและคำเปรียบเทียบใส่เฉพาะขั้นที่เข้าใจยาก/ของใหม่ ไม่บังคับทุกขั้น
    const lessonNo = Number((path.basename(file).match(/^(\d\d)-/) || [])[1]);
    const strictAnalogy = stepPage && !(lessonNo >= 19);
    for (const m of html.matchAll(/<div\b[^>]*class="flow(?: step-flow)?"[^>]*>/g)) {
      const a = attrs(m[0]), at = `${R}:${lineOf(html, m.index)}`;
      const fp = path.join(site, a["data-src"] || "");
      if (!a["data-src"] || !fs.existsSync(fp)) { errors.push(`${at}: ไม่พบไฟล์ flow ${a["data-src"]}`); continue; }
      const name = a["data-src"] + (a["data-key"] ? "#" + a["data-key"] : "");
      try {
        const D = JSON.parse(fs.readFileSync(fp, "utf8"));
        const F = a["data-key"] ? (D.flows || {})[a["data-key"]] : D;
        if (!F) { errors.push(`${at}: ไม่พบ flow "${a["data-key"]}" ใน ${a["data-src"]}`); continue; }
        if (!F.nodes || !F.steps || !F.steps.length) { errors.push(`${name}: ต้องมี nodes และ steps`); continue; }
        const ids = new Set(F.nodes.map((n) => n.id));
        if (strictAnalogy) F.nodes.forEach((n) => { if (!n.role) errors.push(`${name} node ${n.id}: ต้องมี role (บทบาทในคำเปรียบเทียบ)`); });
        F.steps.forEach((s, i) => {
          if (!ids.has(s.from) || !ids.has(s.to)) errors.push(`${name} ขั้น ${i + 1}: from/to ไม่มีใน nodes`);
          if (strictAnalogy) {
            // diagram การทำงานของโปรแกรม (บท 18): label = ทำอะไร, simple = ภาษาง่าย, analogy = คำเปรียบเทียบ (explain ไม่บังคับ)
            if (!s.label || !s.simple || !s.analogy) errors.push(`${name} ขั้น ${i + 1}: ต้องมี label, simple (คำอธิบายภาษาง่าย) และ analogy (คำเปรียบเทียบ)`);
          } else if (stepPage) {
            // บท 19 ขึ้นไป: simple / analogy ใส่เฉพาะขั้นที่ยากหรือใหม่
            if (!s.label || !(s.simple || s.explain)) errors.push(`${name} ขั้น ${i + 1}: ต้องมี label และ simple หรือ explain อย่างน้อยหนึ่งอย่าง`);
            if (s.analogy && !s.simple) errors.push(`${name} ขั้น ${i + 1}: มี analogy ต้องมี simple (คำอธิบายภาษาง่าย) คู่กัน`);
          } else if (!s.label || !s.explain) errors.push(`${name} ขั้น ${i + 1}: ต้องมี label และ explain`);
          if (a["data-key"] && !s.payload) errors.push(`${name} ขั้น ${i + 1}: diagram รายขั้นต้องมี payload (ข้อมูลจริงที่ส่ง)`);
        });
      } catch (e) { errors.push(`${a["data-src"]}: ${e.message}`); }
    }

    // diagram รายขั้น: ทุกกล่องคำสั่งต้องตามด้วย section.step-flow-wrap ที่มี .flow ทันที แสดงแบบ static (ห้ามพับเก็บ)
    if (stepPage) {
      for (const m of html.matchAll(/<div\b[^>]*class="cmd"[^>]*>/g)) {
        const body = elementAt(html, m.index, "div");
        const after = html.slice(m.index + body.length).replace(/^\s+/, "");
        if (!after.startsWith("<section class=\"step-flow-wrap\"") || !/^<section[^>]*>[\s\S]*?class="flow step-flow"/.test(after.slice(0, 900))) {
          errors.push(`${R}:${lineOf(html, m.index)}: กล่องคำสั่งต้องมี diagram การทำงานของโปรแกรมของขั้นนั้นวางติดกัน (section.step-flow-wrap)`);
        }
      }
      for (const m of html.matchAll(/<section class="step-flow-wrap"/g)) {
        const body = elementAt(html, m.index, "section");
        if (/<details\b/.test(body)) errors.push(`${R}:${lineOf(html, m.index)}: diagram การทำงานของโปรแกรมต้องเปิดไว้ตลอด ห้ามใช้ <details>`);
      }
      if (/<details class="step-flow-wrap"/.test(html)) errors.push(`${R}: ยังมี details.step-flow-wrap แบบพับเก็บ ให้เปลี่ยนเป็น section.step-flow-wrap`);
    }

    // กล่องไฟล์
    for (const m of html.matchAll(/<div\b[^>]*class="file"[^>]*>/g)) {
      const a = attrs(m[0]), at = `${R}:${lineOf(html, m.index)}`;
      const body = elementAt(html, m.index, "div");
      if (!a["data-path"]) errors.push(`${at}: กล่องไฟล์ต้องมี data-path`);
      if (!body.includes("class=\"file-code\"")) errors.push(`${at}: กล่องไฟล์ต้องมี pre.file-code`);
      // บท 42 ขึ้นไป: กล่องไฟล์ต้องมีสรุปสั้นภาษาง่ายว่าโค้ดทำอะไร (.code-plain) ผู้เรียนขอ 2026-12-17
      const fileLesson = Number((path.basename(file).match(/^(\d\d)-/) || [])[1]);
      if (fileLesson >= 42 && !body.includes('class="code-plain"')) errors.push(`${at}: กล่องไฟล์ของบท 42 ขึ้นไปต้องมี "โค้ดนี้ทำอะไร (ฉบับย่อ)" (.code-plain)`);
    }

    // ลิงก์ภายใน
    for (const m of html.matchAll(/\s(?:href|src)="([^"]+)"/g)) {
      const u = m[1];
      if (/^(https?:|mailto:|#|data:)/.test(u)) continue;
      const target = path.resolve(path.dirname(file), u.split(/[?#]/)[0]);
      const ok = fs.existsSync(target) && (fs.statSync(target).isFile() || fs.existsSync(path.join(target, "index.html")));
      if (!ok) errors.push(`${R}:${lineOf(html, m.index)}: ลิงก์ภายใน "${u}" ไม่พบไฟล์`);
    }
  }

  // ---- secret scan ----
  const SECRET = [
    [/sk-(?:ant-|or-|proj-)?[A-Za-z0-9_-]{20,}/, "API key รูปแบบ sk-..."],
    [/gh[pousr]_[A-Za-z0-9]{30,}/, "GitHub token"],
    [/github_pat_[A-Za-z0-9_]{30,}/, "GitHub fine-grained token"],
    [/AKIA[0-9A-Z]{16}/, "AWS access key"],
    [/xox[abpr]-[A-Za-z0-9-]{10,}/, "Slack token"],
    [/AIza[0-9A-Za-z_-]{35}/, "Google API key"],
    [/^\s*[A-Z0-9_]*(?:API_KEY|TOKEN|SECRET)\s*=\s*(?!<|\$|%|your|xxx|\.\.\.)[^\s#]{12,}/m, "ค่า KEY=... ที่ดูเหมือน secret จริง"]
  ];
  const files = walk(root, [".git", "upstream", "node_modules", "dist", "_site", ".env"]);
  for (const f of files) {
    if (/\.(png|jpe?g|gif|ico|woff2?)$/i.test(f)) continue;
    const t = fs.readFileSync(f, "utf8");
    for (const [re, what] of SECRET) {
      const m = t.match(re);
      if (m && !rel(f).startsWith("scripts/check.mjs")) errors.push(`${rel(f)}:${lineOf(t, m.index)}: อาจมี secret (${what})`);
    }
  }
  if (fs.existsSync(path.join(root, ".env"))) warnings.push(".env มีอยู่ในโฟลเดอร์ repo (ไม่เป็นไรถ้า .gitignore กันไว้ อย่า commit)");

  return { errors, warnings, htmlFiles: htmlFiles.length, lessons: lessons.lessons.length };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
  const r = runChecks({ root, requireUpstream: process.argv.includes("--require-upstream") });
  r.warnings.forEach((w) => console.log("คำเตือน: " + w));
  r.errors.forEach((e) => console.log("ผิด: " + e));
  console.log(`ตรวจ ${r.htmlFiles} หน้า, ${r.lessons} บทใน lessons.json → ${r.errors.length ? "ไม่ผ่าน " + r.errors.length + " ข้อ" : "ผ่าน"}`);
  process.exit(r.errors.length ? 1 : 0);
}
