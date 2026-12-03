# CHANGELOG

บันทึกการเปลี่ยนแปลงของ repo บทเรียน หนึ่งหัวข้อต่อหนึ่งบท (tag `lesson-NN`)

## lesson-02: สร้างโครงโฟลเดอร์ D:\hermes-learn (2026-12-03)

issue #7 · PR #PRNUM

- บทแบบสั้น (ผู้เรียนรู้พื้นฐาน CMD แล้ว): หน้า `site/lessons/02-folders.html` และ `notes/02-folders.md` 6 กล่องคำสั่ง (`mkdir D:\hermes-learn`, `cd /d`, `mkdir hermes-docker hermes-data docker-disk`, `dir`, `explorer .`, `rmdir /s` สำหรับเริ่มใหม่)
- data-flow `site/flows/02-folders.json` จาก `mkdir` ถึง `/opt/data`: `Dockerfile:503` (`HERMES_HOME`), `Dockerfile:557` (`VOLUME`), `docker/stage2-hook.sh:350-364` (โฟลเดอร์ย่อย 14 ตัว) และผลจริงของ `docker compose config` กับ path `D:\...`
- ตาราง data shape ของ 4 โฟลเดอร์ (path บน D: ↔ path ใน container), quiz 3 ข้อ
- `lessons.json`: บท 02 เป็น done
- บท 01: ผู้เรียนรันบน Windows แล้ว ผลตรงกับบท จึงเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออก (หน้าเว็บ, notes, flows) และปิดคำถามค้าง
- คำสั่งบท 02 ยังไม่ได้ทดสอบบน Windows

## lesson-01: เปิด CMD และ PowerShell (2026-12-03)

issue #5 · PR #6

- หน้าบท `site/lessons/01-open-cmd.html` และ `notes/01-open-cmd.md`: 22 ขั้น (25 กล่องบนเว็บ) ครบ 6 ส่วน (CMD: `ver`, `cd`, `cd /d`, `dir`, `mkdir`, `rmdir`, `cls`, `exit`; PowerShell: `$PSVersionTable`, `cd`, `ls`, `$env:USERPROFILE`; ต่อบรรทัด `^` กับ backtick; path ที่มีช่องว่าง; ลบโฟลเดอร์ฝึกแบบปลอดภัย)
- data-flow `site/flows/01-dir.json` (พิมพ์ `dir` แล้วเกิดอะไรขึ้น) และ `site/flows/01-userprofile.json` (`USERPROFILE` จาก Windows ถึง `docker-compose.windows.yml:18`) ขั้น compose เป็นผลจริงจาก `docker compose config`
- ตาราง data shape ของสถานะหน้าต่างคำสั่ง (current directory, `PROMPT`, `USERPROFILE`, `PATH`, `ERRORLEVEL`), ตารางเทียบ CMD กับ PowerShell, checklist, quiz 5 ข้อ
- ขั้นตอนท้ายบทเพิ่มการติด tag `lesson-NN` ผ่านหน้า Releases (cloud push tag ไม่ได้)
- `lessons.json`: บท 01 เป็น done
- ทุกคำสั่งยังไม่ได้ทดสอบบน Windows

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
