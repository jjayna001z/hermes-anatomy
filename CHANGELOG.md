# CHANGELOG

บันทึกการเปลี่ยนแปลงของ repo บทเรียน หนึ่งหัวข้อต่อหนึ่งบท (tag `lesson-NN`)

## lesson-00: วางโครงเว็บบทเรียน (2026-12-03)

issue #3 · PR #4

- เพิ่มเว็บบทเรียนแบบ static ใน `site/`: หน้า Learning Timeline, แผนที่ anatomy (Windows host / Docker Desktop (WSL2) / container / volume), หน้าบท 00
- แม่แบบหน้าบท: data-flow animation (play/pause/step + payload จริง), ตาราง data shape, ลิงก์โค้ดไปที่ commit ที่ปักหมุด, กล่องคำสั่งแยกสีตาม shell พร้อมปุ่ม copy, checklist (localStorage), quiz, รองรับ `prefers-reduced-motion`
- `compose.yaml`: service `web` (dev server ที่ `127.0.0.1:8080`), `check`, `build` บน `node:22-alpine` ล็อก digest ไม่ต้องติดตั้ง Node บน Windows
- `scripts/check.mjs`: ตรวจลิงก์โค้ดกับ upstream, กล่องคำสั่ง 6 ส่วน, quiz, flow, ลิงก์ภายใน และ secret
- `.github/workflows/pages.yml` + `scripts/build-pages.sh`: build ทุก PR, deploy GitHub Pages จาก `main` พร้อม snapshot `/v/NN/` ของทุก tag `lesson-NN`
- issue template, PR template, labels (`lesson`, `phase:0-6`, `anatomy:*`, `shell:*`), milestones Phase 0-6
- `.gitignore` กัน `.env` และ `hermes-data/`, `.gitattributes` เก็บไฟล์เป็น LF
- `notes/00-lesson-site.md`
