# บท 30: prompt ทำคลิปสรุปด้วย NotebookLM

prompt นี้ทำเฉพาะสำหรับบท 30 (แผนที่โค้ดทั้ง repo) ใช้ตัวละคร ขั้นตอน คำสั่ง ไฟล์ log และ error ของบทนี้จริง

## วิธีใช้

1. เปิด NotebookLM แล้วสร้าง notebook ใหม่
2. เพิ่มแหล่งข้อมูลเป็นไฟล์ `D:\hermes-learn\hermes-anatomy\notes\30-code-map.md` (อัปโหลดไฟล์) เพียงไฟล์เดียว ไฟล์นี้ไม่มี key หรือรหัสผ่านจริง
3. ใน Studio เลือก Video Overview → กดปุ่มปรับแต่ง แล้ววาง prompt ด้านล่างทั้งก้อน
4. ดูคลิปแล้วเช็กว่าไม่มีค่า key / รหัสผ่านขึ้นจอ ถ้ามีให้สร้างใหม่

prompt ยาว 5,628 ตัวอักษร ถ้าช่องปรับแต่งรับไม่หมด ให้ตัดหัวข้อ "คำศัพท์" และ "ปิดท้าย" ออกก่อน

## Prompt

```text
สร้าง Video Overview ภาษาไทย ยาว 10-15 นาที สำหรับผู้เริ่มต้นที่ไม่เคยใช้ terminal, Git หรือ Docker มาก่อน
สรุป "แผนที่โค้ดทั้ง repo" (บท 30 ของคอร์ส Hermes Anatomy) โดยใช้เฉพาะเนื้อหาในแหล่งข้อมูลที่แนบ ห้ามเติมข้อมูลจากที่อื่น
พากย์ภาษาไทย ศัพท์เทคนิค ชื่อไฟล์ และคำสั่ง อ่านเป็นภาษาอังกฤษ

## เรื่องเปรียบเทียบของบทนี้ (ใช้เรื่องเดียวตลอดคลิป)
ห้างสรรพสินค้าใหญ่ (repo hermes-agent) ที่มีป้ายผังชั้นหน้าทางเข้า (AGENTS.md Routing Table) ป้ายหน้าตึกบอกว่าประตูไหนเข้าแผนกไหน (`[project.scripts]` ใน pyproject.toml) เคาน์เตอร์ต้อนรับบาง ๆ ส่งงานต่อให้แผนกจริงด้านหลัง (facade: `run_agent.py` → `agent/`) ห้างสาขาที่เปิดจริง (image ใน container) ยกสินค้ามาเฉพาะที่ขาย ไม่ยกห้องเก็บเอกสาร (`tests/`, `website/`, `nix/` ถูกตัดโดย `.dockerignore`) และมีดัชนีท้ายเล่มให้ค้นว่าของอยู่ชั้นไหน (`git grep`)

ตาราง "ในเรื่อง ↔ ของจริง" (แสดงเป็นภาพแรกหลังเปิดเรื่อง และแสดงซ้ำตอนสรุป):
- ห้างทั้งห้าง ↔ `upstream/hermes-agent` ที่ปักหมุด commit a6d60eda (v0.23.6)
- ป้ายผังชั้น ↔ `AGENTS.md` หัวข้อ Project Structure และ Routing Table
- ป้ายหน้าตึก ↔ `pyproject.toml` `[project.scripts]` (`hermes = "hermes_cli.main:main"`)
- แผนก ↔ โฟลเดอร์ `agent/`, `hermes_cli/`, `gateway/`, `tui_gateway/`, `tools/`, `plugins/`
- เคาน์เตอร์ต้อนรับ ↔ ไฟล์ facade เช่น `run_agent.py` (`class AIAgent`), `cli.py` (`HermesCLI`)
- ห้างสาขา ↔ `/opt/hermes` ใน container
- รายการของที่ไม่ยกไปสาขา ↔ `.dockerignore` (`tests/`, `website/`, `nix/`)
- ใบรับรองว่าสาขาสร้างจากแบบเดียวกัน ↔ `/opt/hermes/install-stamp.json`
- พนักงานนับของ ↔ สคริปต์ `lab30\codemap.py` ที่ผู้เรียนเขียนเองแล้วรันใน container

จุดที่เรื่องเปรียบเทียบไม่เหมือนของจริง (ต้องพูดในคลิป):
- โค้ดใน image ไม่ใช่ทุกไฟล์ใน repo: ไฟล์ที่ `.dockerignore` ตัดไม่มีใน container
- `tools/` ใน image มี runtime (python, node) เพิ่มเข้ามา ไม่ใช่โค้ด Hermes ทั้งหมด
- docs (architecture.md) ยังพูดถึง `tools/environments/` แต่ backend จริงย้ายไป `terminal_backends/` (ถือโค้ด)

## ภาพรวมแบบชั้น (ฉากที่ 2)
วาดซ้อนกัน 4 ชั้น: Windows (CMD, เบราว์เซอร์, D:\hermes-learn) → Docker Desktop (WSL2) → container → โฟลเดอร์ D:\hermes-learn\hermes-data ที่ bind mount กับ /opt/data
ไฮไลต์: repo บทเรียนบน D: มี submodule `upstream\hermes-agent` (โค้ดครบ) ส่วน container มี `/opt/hermes` (โค้ดที่ build แล้วบางส่วน)

## ลำดับฉากหลัก (เล่าตามลำดับนี้ ทุกข้อเป็นจอแบ่งครึ่ง)
1. repo บทเรียน: `cd /d D:\hermes-learn\hermes-anatomy`, `git submodule status` (เห็น a6d60eda)
2. เดินดูห้าง: `dir /b /ad upstream\hermes-agent`, `dir /b upstream\hermes-agent\*.py`
3. ประตูเข้า: `findstr /n ... pyproject.toml` เห็น `hermes = "hermes_cli.main:main"` ที่บรรทัด 607
4. นับไฟล์ `agent\*.py` ด้วย `dir /s /b ... | find /c /v ""` (อธิบาย pipe)
5. ดัชนี: `git -C upstream\hermes-agent grep -n "def run_conversation" -- agent hermes_cli`
6. ป้ายผัง: `code upstream\hermes-agent\AGENTS.md` ชี้ Project Structure และ Routing Table
7. สาขา: `cd /d D:\hermes-learn\hermes-docker`, `docker compose up -d`, `ls -d /opt/hermes/...` (tests/website/nix ไม่มี), `findstr ... .dockerignore`, `cat /opt/hermes/install-stamp.json`
8. นับของเอง: `mkdir lab30`, เขียน `codemap.py`, `docker compose exec -T hermes python3 - < lab30\codemap.py`
9. ค้นของเดิมในสาขา: `grep -rn "def run_conversation" /opt/hermes/agent /opt/hermes/hermes_cli` แล้วกลับ repo บทเรียน

## ไฟล์ที่ต้องโชว์ก่อน/หลัง
- `lab30\codemap.py`: แสดงเต็ม ไฮไลต์ส่วนข้ามโฟลเดอร์ runtime ใน `tools/` และส่วนพิมพ์ตาราง
- `pyproject.toml` บรรทัด 606-609 (`[project.scripts]`)
- `.dockerignore` บรรทัด `tests/`, `website/`, `nix/`

## บรรทัด log ที่ต้องขึ้นจอ (ไฮไลต์คำสำคัญ)
ผลของ `codemap.py` (จำนวนไฟล์ .py ต่อโฟลเดอร์), ผล `git grep` รูปแบบ `path:บรรทัด:ข้อความ`, `ls: cannot access '/opt/hermes/tests'`

## การ์ด error ของบทนี้
`fatal: not a git repository` (ลืม `-C` หรืออยู่ผิดโฟลเดอร์), submodule ว่าง (ลืม `--recurse-submodules` ตอน clone), `service "hermes" is not running` (ลืม `up -d`), `The system cannot find the file specified` (อยู่ผิดโฟลเดอร์ตอนใช้ `<`), `python3: can't open file` (ลืม `-T`)

## วิธีเล่าทุกขั้น
- ทุกขั้นและทุกขั้นย่อยเป็นจอแบ่งครึ่ง: ซ้าย "ในเรื่อง" ขวา "เรื่องจริง" ปิดท้ายด้วยประโยค "ในเรื่อง X คือของจริง Y และมันทำ Z"
- ทุกคำสั่งแสดงเป็นการ์ด: ป้าย shell ([CMD] / [Container] / [เบราว์เซอร์]), โฟลเดอร์ที่ต้องอยู่, คำสั่งเต็ม, แยกความหมายทีละท่อน, ผลที่ควรเห็น, และ "เปลี่ยนอะไรบนเครื่อง"
- ไฟล์ที่ถูกแก้ แสดงเนื้อไฟล์และไฮไลต์บล็อกที่เปลี่ยน พร้อมฉากก่อน/หลัง
- ทุก error แสดงเป็นการ์ด: ข้อความ error, สาเหตุ, วิธีแก้, วิธีย้อนกลับ (undo)

## ข้อความบนจอ (บังคับ)
- ทุกภาพมีชื่อภาพ, ทุกตัวละครและกล่องมีป้ายทั้งชื่อในเรื่องและชื่อจริง, ทุกลูกศรมีป้ายว่าส่งอะไร
- คำบรรยายอยู่ใต้ภาพ, ห้ามมีภาพที่ไม่มีป้าย, ข้อความบนจอตรงกับเสียงพากย์
- ห้ามมีฉากที่เล่าแต่เรื่องเปรียบเทียบโดยไม่โยงกลับไปของจริง

## ความปลอดภัย (บังคับ)
- ห้ามแสดง API key, รหัสผ่าน, secret หรือค่าใด ๆ ในไฟล์ .env ถ้าต้องโชว์ให้แทนด้วย •••• (แสดงได้แค่ชื่อตัวแปร)
- บทนี้ไม่เปิด `.env` เลย ถ้ามีฉาก hermes-docker ให้แสดงแค่ `compose.yaml`

## คำศัพท์ (ช่วงท้าย อย่างน้อย 10 คำ ตามรายการนี้)
entry point, `pyproject.toml`, facade, `.dockerignore`, `git grep`, pipe (`|`), submodule, pinned commit, build context, install-stamp, stdin redirect (`<`), exec
แต่ละคำแสดง: คำอังกฤษ, คำอ่านภาษาไทย, ประโยคง่าย 1 ประโยค, ภาพเปรียบเทียบ, ความหมายจริงในบทนี้, ตัวอย่างจริงจากบท (คำสั่งหรือไฟล์), และคู่ที่มักสับสน

## ปิดท้าย
- checklist สิ่งที่ผู้เรียนทำได้หลังจบบท:
  - บอกได้ว่าโฟลเดอร์หลักของ hermes-agent ทำหน้าที่อะไร
  - หาประตูเข้าของคำสั่ง `hermes` ใน `pyproject.toml` ได้
  - ค้นหาฟังก์ชันด้วย `git grep` แล้วได้ path:บรรทัด
  - อธิบายได้ว่าทำไมบางโฟลเดอร์ไม่มีใน container
- ภาพสุดท้าย: ภาพรวมชั้นจากฉากที่ 2 ซ้อนด้วยตัวละครจากเรื่องเปรียบเทียบ ทุกตัวมีป้ายชื่อจริง
```
