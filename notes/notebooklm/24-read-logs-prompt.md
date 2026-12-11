# บท 24: prompt ทำคลิปสรุปด้วย NotebookLM

prompt นี้ทำเฉพาะสำหรับบท 24 (อ่าน log และระดับ debug) ใช้ตัวละคร ขั้นตอน คำสั่ง ไฟล์ log และ error ของบทนี้จริง

## วิธีใช้

1. เปิด NotebookLM แล้วสร้าง notebook ใหม่
2. เพิ่มแหล่งข้อมูลเป็นไฟล์ `D:\hermes-learn\hermes-anatomy\notes\24-read-logs.md` (อัปโหลดไฟล์) เพียงไฟล์เดียว ไฟล์นี้ไม่มี key หรือรหัสผ่านจริง
3. ใน Studio เลือก Video Overview → กดปุ่มปรับแต่ง แล้ววาง prompt ด้านล่างทั้งก้อน
4. ดูคลิปแล้วเช็กว่าไม่มีค่า key / รหัสผ่านขึ้นจอ ถ้ามีให้สร้างใหม่

prompt ยาว 5,350 ตัวอักษร ถ้าช่องปรับแต่งรับไม่หมด ให้ตัดหัวข้อ "คำศัพท์" และ "ปิดท้าย" ออกก่อน

## Prompt

```text
สร้าง Video Overview ภาษาไทย ยาว 10-15 นาที สำหรับผู้เริ่มต้นที่ไม่เคยใช้ terminal, Git หรือ Docker มาก่อน
สรุป "อ่าน log และระดับ debug" (บท 24 ของคอร์ส Hermes Anatomy) โดยใช้เฉพาะเนื้อหาในแหล่งข้อมูลที่แนบ ห้ามเติมข้อมูลจากที่อื่น
พากย์ภาษาไทย ศัพท์เทคนิค ชื่อไฟล์ และคำสั่ง อ่านเป็นภาษาอังกฤษ

## เรื่องเปรียบเทียบของบทนี้ (ใช้เรื่องเดียวตลอดคลิป)
กล้องวงจรปิดในโรงงาน (Hermes): มีเครื่องบันทึก (`setup_logging()`) ที่แยกเทปเป็น 3 ม้วน ม้วนรวม (agent.log), ม้วนเหตุผิดปกติ (errors.log) และม้วนประตูหน้า (gateway.log) ทุกฉากมีป้ายเวลา ป้ายห้อง (session tag) และป้ายแผนก (logger) ปุ่มความละเอียด (logging.level) ปรับได้ แต่ถ้าละเอียดสุด (DEBUG) กล้องจะเห็นเอกสารลับบนโต๊ะด้วย

ตาราง "ในเรื่อง ↔ ของจริง" (แสดงเป็นภาพแรกหลังเปิดเรื่อง และแสดงซ้ำตอนสรุป):
- เครื่องบันทึก ↔ `setup_logging()` (+ `RedactingFormatter` ที่ปิดค่า key)
- ม้วนรวม / ม้วนผิดปกติ / ม้วนประตูหน้า ↔ `agent.log` / `errors.log` (WARNING ขึ้นไป) / `gateway.log` ใน `hermes-data\logs`
- ป้ายห้อง ↔ session tag `[local-…]`
- ป้ายแผนก ↔ ชื่อ logger / `--component`
- ปุ่มความละเอียด ↔ `logging.level` ใน config.yaml (อ่านตอนเริ่มเท่านั้น ต้อง restart)
- จอเฝ้าสด ↔ CMD หน้าต่างที่ 2 รัน `hermes logs -f`
- เทปจากกล้องหน้าตึก ↔ `docker compose logs` (stdout ของ container คนละแหล่งกับไฟล์ log)

จุดที่เรื่องเปรียบเทียบไม่เหมือนของจริง (ต้องพูดในคลิป):
- เทปจริงไม่มีภาพ มีแต่บรรทัดข้อความ และไฟล์หมุนเก็บ (5 MB × 3 สำหรับ agent.log) ของเก่าจะหายเอง
- DEBUG จดคำขอทั้งก้อนรวม system prompt (ไม่พบ key เพราะถูกปิดค่า) จึงต้องคืนเป็น INFO

## ภาพรวมแบบชั้น (ฉากที่ 2)
วาดซ้อนกัน 4 ชั้น: Windows (CMD, เบราว์เซอร์, D:\hermes-learn) → Docker Desktop (WSL2) → container → โฟลเดอร์ D:\hermes-learn\hermes-data ที่ bind mount กับ /opt/data
ไฮไลต์: ไฟล์ log เขียนใน /opt/data/logs (ชั้น container) แต่เห็นที่ D:\hermes-learn\hermes-data\logs ทันที ส่วน docker compose logs อยู่ในชั้น Docker Desktop

## ลำดับฉากหลัก (เล่าตามลำดับนี้ ทุกข้อเป็นจอแบ่งครึ่ง)
1. เตรียม: `chcp 65001`, `start`, `ps`
2. รู้จักม้วนเทป: `dir hermes-data\logs`, `hermes logs list`, `hermes logs -n 15`, `logs errors -n 20`, `logs gateway -n 15`
3. อ่านหนึ่งบรรทัด: เวลา, ระดับ, ชื่อ logger, session tag, ข้อความ (ภาพแยกท่อน)
4. เทียบ `docker compose logs --tail 20 hermes` ว่าเป็นคนละแหล่ง
5. ตัวกรอง: `--level WARNING`, `--session local-`, `--component agent`, `--since 10m`
6. ฉากหลัก (จอแบ่งสองหน้าต่าง): `start "hermes-logs" cmd /k ...` เปิดหน้าต่างที่ 2 + `chcp 65001` + `hermes logs -f` ฝั่งหนึ่ง อีกฝั่งถามให้ใช้ tool `terminal` (`date`)
7. รอยหนึ่ง turn ที่ใช้ tool: `ws accepted` → `inbound message` → `conversation turn` → `API call #1` (tool_use) → `tool terminal completed` → `API call #2` → `Turn ended ... tool_turns=1` → `response ready` → `ws closed` แล้ว peek v2 เห็นแถว role `tool`
8. ระดับ DEBUG: `config get logging.level`, `config set logging.level DEBUG`, `findstr` ใน config.yaml, `restart`, ถามหนึ่งคำถาม, `find /c " DEBUG "`, `findstr /c:"Sending HTTP Request" /c:"HTTP Response" D:\hermes-learn\hermes-data\logs\agent.log` แล้วคืน INFO + restart
9. `exec sh` → `ls -la /opt/data/logs` → `exit`, `dir agent.log` ดูขนาด, `stop`

## ไฟล์ที่ต้องโชว์ก่อน/หลัง
- `config.yaml`: `logging.level` INFO → DEBUG → INFO (ไฮไลต์บรรทัด `  level: DEBUG`)
- `agent.log`: จำนวนบรรทัด DEBUG ก่อน/หลัง

## บรรทัด log ที่ต้องขึ้นจอ (ไฮไลต์คำสำคัญ)
ลำดับ 9 บรรทัดของ turn ที่ใช้ tool (ฉาก 7), `Sending HTTP Request` / `HTTP Response` ตอน DEBUG

## การ์ด error ของบทนี้
`Invalid --level` (ต้องตัวใหญ่), `Unknown component`, หน้าต่างใหม่เปิดแล้วปิดทันที (ใช้ `/c` แทน `/k`), Ctrl+C แล้วไม่หยุด, ไม่พบบรรทัด DEBUG (ยังไม่ restart), `the input device is not a TTY`, เห็น `401` ในคำขอ HTTP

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
- ฉาก DEBUG ห้ามแสดงเนื้อ system prompt หรือ header ของคำขอ แสดงแค่ชื่อบรรทัด `Sending HTTP Request` / `HTTP Response`

## คำศัพท์ (ช่วงท้าย อย่างน้อย 10 คำ ตามรายการนี้)
log, ระดับ log (DEBUG/INFO/WARNING/ERROR), logger / component, session tag, `hermes logs -f`, log rotation, tool call (tool_use / tool_result), DEBUG กับข้อมูลส่วนตัว, `docker compose logs -f`, stdin, code page
แต่ละคำแสดง: คำอังกฤษ, คำอ่านภาษาไทย, ประโยคง่าย 1 ประโยค, ภาพเปรียบเทียบ, ความหมายจริงในบทนี้, ตัวอย่างจริงจากบท (คำสั่งหรือไฟล์), และคู่ที่มักสับสน

## ปิดท้าย
- checklist สิ่งที่ผู้เรียนทำได้หลังจบบท:
  - เลือกอ่าน log ไฟล์ไหนเมื่อไร และกรองด้วย `--level/--session/--component/--since`
  - เฝ้า log สดในหน้าต่างที่ 2 และตามรอย turn ที่ใช้ tool
  - เปิด/ปิด DEBUG ได้ และรู้ว่าทำไมต้องปิด
- ภาพสุดท้าย: ภาพรวมชั้นจากฉากที่ 2 ซ้อนด้วยตัวละครจากเรื่องเปรียบเทียบ ทุกตัวมีป้ายชื่อจริง
```
