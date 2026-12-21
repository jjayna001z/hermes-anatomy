# hermes-anatomy

> agent ที่จะเข้ามาทำงานใน repo นี้ อ่าน [AGENTS.md](AGENTS.md) ก่อน

บทเรียนเรียนรู้ Hermes Agent (NousResearch/hermes-agent) ตั้งแต่ติดตั้งบน Windows จนเข้าใจ anatomy ภายในทุกชั้น

- เนื้อหาแต่ละบท: GitHub Issues (หนึ่งบทต่อหนึ่ง issue)
- โค้ดต้นทาง: `upstream/hermes-agent` (git submodule ปักหมุด commit)

## Commit ที่ปักหมุด

| submodule | commit | release | Docker image |
|---|---|---|---|
| `upstream/hermes-agent` | [`a6d60eda`](https://github.com/NousResearch/hermes-agent/commit/a6d60eda2aa6d0bf59189a79647ca8e35600a141) (2026-12-01) | `v0.23.6` | `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b` |

ทุกบทอ้างอิง path:line จาก commit นี้ และรัน Hermes ด้วย image ข้างบนซึ่งสร้างจาก commit เดียวกัน (เช็กได้จาก `/opt/hermes/install-stamp.json` ใน container) การเลื่อน commit ต้องได้รับอนุมัติก่อน

## เว็บบทเรียน

- เวอร์ชันล่าสุด: https://jjayna001z.github.io/hermes-anatomy/ (หลังเปิด GitHub Pages ตามบท 00)
- เวอร์ชันของแต่ละบท: `https://jjayna001z.github.io/hermes-anatomy/v/NN/`
- รันบนเครื่องผ่าน Docker (บท 09): `docker compose up -d` แล้วเปิด http://127.0.0.1:8080/
- ตรวจ / build: `docker compose run --rm check`, `docker compose run --rm build`

| โฟลเดอร์ | เนื้อหา |
|---|---|
| `site/` | ตัวเว็บ (Timeline, หน้าบท, แผนที่ anatomy, flows, data) |
| `notes/` | โน้ตบทเรียนแบบ Markdown หนึ่งไฟล์ต่อบท |
| `scripts/` | dev server, ตัวตรวจ, build, ตัวสร้างหัวข้อคำศัพท์ (`glossary.mjs`) |
| `.github/` | workflow GitHub Pages, issue/PR template |
| `authoring/` | ตัวสร้างบท (generator) ของบท 50 ขึ้นไป และสคริปต์ทดลองใน cloud (สำหรับคนเขียนบท) |

## คำศัพท์ที่ควรรู้ (ทุกบท)

ท้ายทุกบทมีหัวข้อ "คำศัพท์ที่ควรรู้" และมีหน้ารวม `site/glossary.html` ทั้งหมดสร้างจาก `site/data/glossary.json` ไฟล์เดียว

1. เพิ่มคำของบทใหม่ใน `site/data/glossary.json` ใต้ `lessons."NN".terms`: `id` (ตัวเล็ก-ขีด), `term`, `simple` (ภาษาง่าย), `analogy` (ภาพเปรียบเทียบในชีวิตประจำวัน) · เลือกเฉพาะคำที่ใหม่หรือสำคัญในบทนั้น
2. คำที่บทก่อนอธิบายแล้วอย่าเขียนซ้ำ ใส่ `id` ไว้ใน `lessons."NN".seeAlso` เพื่อลิงก์กลับบทเดิม
3. รัน `docker compose run --rm glossary` เพื่อใส่หัวข้อท้ายหน้าเว็บและ notes ของบท และอัปเดตหน้ารวม (อย่าแก้บล็อก `glossary:start`/`glossary:end` ด้วยมือ)
4. `docker compose run --rm check` บังคับว่าบท 22 ขึ้นไปต้องมีอย่างน้อย 3 คำ และไฟล์ทุกไฟล์ต้องตรงกับ `glossary.json`

## ขั้นตอนปล่อยบท (release)

1. PR ของบทผ่าน check `pages / build` แล้วผู้เรียน merge
2. ติด tag `lesson-NN` ที่ merge commit แล้ว push tag
3. รัน workflow `pages` บน `main` (Actions → pages → Run workflow หรือ `gh workflow run pages.yml`) เพื่อ build `/v/NN/`
4. ปิด issue ของบท
