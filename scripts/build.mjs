// build.mjs: สร้างเว็บแบบ static จาก site/ ไปไว้ใน dist/ (หรือโฟลเดอร์ที่ระบุ)
//
// ใช้งาน:
//   node scripts/build.mjs                         → dist/ (โหมด latest)
//   node scripts/build.mjs --out _site --snapshots "00 01"
//   node scripts/build.mjs --root /tmp/snap --out _site/v/00 --snapshot 00
//
// บนเครื่องผู้เรียนให้รันผ่าน Docker: docker compose run --rm build
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { runChecks } from "./check.mjs";

function arg(name, def) {
  const i = process.argv.indexOf("--" + name);
  return i >= 0 ? process.argv[i + 1] : def;
}

export function build({ root, out, snapshot = null, snapshots = [], requireUpstream = false }) {
  const r = runChecks({ root, requireUpstream });
  r.warnings.forEach((w) => console.log("คำเตือน: " + w));
  if (r.errors.length) {
    r.errors.forEach((e) => console.log("ผิด: " + e));
    throw new Error(`ตรวจไม่ผ่าน ${r.errors.length} ข้อ จึงไม่ build`);
  }
  const site = path.join(root, "site");
  // ห้ามล้างโฟลเดอร์ที่ไม่ใช่ output (กันพลาดใส่ --out . หรือ --out site)
  const outAbs = path.resolve(out);
  if ([path.resolve(root), site, path.parse(outAbs).root].includes(outAbs)) throw new Error("--out ชี้ไปที่โฟลเดอร์ต้นทาง ไม่ปลอดภัย");
  fs.rmSync(outAbs, { recursive: true, force: true });
  fs.cpSync(site, outAbs, { recursive: true });

  // เขียน config.js ใหม่: บอกว่าเป็น latest หรือ snapshot และมี snapshot อะไรบ้าง
  const cfgPath = path.join(outAbs, "assets", "config.js");
  const src = fs.readFileSync(cfgPath, "utf8");
  const cfg = new Function("window", src + "; return window.HERMES_ANATOMY;")({});
  cfg.mode = snapshot ? "snapshot" : "latest";
  cfg.version = snapshot;
  cfg.snapshots = snapshot ? [] : snapshots;
  cfg.builtAt = new Date().toISOString();
  fs.writeFileSync(cfgPath, "// สร้างโดย scripts/build.mjs ห้ามแก้ไฟล์นี้ใน output\nwindow.HERMES_ANATOMY = " + JSON.stringify(cfg, null, 2) + ";\n");
  fs.writeFileSync(path.join(outAbs, ".nojekyll"), ""); // บอก GitHub Pages ว่าไม่ต้องแปลงด้วย Jekyll

  const count = (d) => fs.readdirSync(d, { withFileTypes: true }).reduce((n, e) => n + (e.isDirectory() ? count(path.join(d, e.name)) : 1), 0);
  console.log(`build ${cfg.mode}${snapshot ? " lesson-" + snapshot : ""} → ${outAbs} (${count(outAbs)} ไฟล์)`);
  return cfg;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  const here = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
  const root = path.resolve(arg("root", here));
  try {
    build({
      root,
      out: arg("out", path.join(root, "dist")),
      snapshot: arg("snapshot", null),
      snapshots: (arg("snapshots", "") || "").split(/[\s,]+/).filter(Boolean),
      requireUpstream: process.argv.includes("--require-upstream")
    });
  } catch (e) {
    console.error("build ไม่ผ่าน: " + e.message);
    process.exit(1);
  }
}
