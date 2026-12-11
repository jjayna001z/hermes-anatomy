# บท 25: prompt ทำคลิปสรุปด้วย NotebookLM

prompt นี้ทำเฉพาะสำหรับบท 25 (dashboard ที่ 127.0.0.1:9119 และ auth gate) ใช้ตัวละคร ขั้นตอน คำสั่ง ไฟล์ log และ error ของบทนี้จริง

## วิธีใช้

1. เปิด NotebookLM แล้วสร้าง notebook ใหม่
2. เพิ่มแหล่งข้อมูลเป็นไฟล์ `D:\hermes-learn\hermes-anatomy\notes\25-dashboard.md` (อัปโหลดไฟล์) เพียงไฟล์เดียว ไฟล์นี้ไม่มี key หรือรหัสผ่านจริง
3. ใน Studio เลือก Video Overview → กดปุ่มปรับแต่ง แล้ววาง prompt ด้านล่างทั้งก้อน
4. ดูคลิปแล้วเช็กว่าไม่มีค่า key / รหัสผ่านขึ้นจอ ถ้ามีให้สร้างใหม่

prompt ยาว 6,005 ตัวอักษร ถ้าช่องปรับแต่งรับไม่หมด ให้ตัดหัวข้อ "คำศัพท์" และ "ปิดท้าย" ออกก่อน

## Prompt

```text
สร้าง Video Overview ภาษาไทย ยาว 10-15 นาที สำหรับผู้เริ่มต้นที่ไม่เคยใช้ terminal, Git หรือ Docker มาก่อน
สรุป "dashboard ที่ 127.0.0.1:9119 และ auth gate" (บท 25 ของคอร์ส Hermes Anatomy) โดยใช้เฉพาะเนื้อหาในแหล่งข้อมูลที่แนบ ห้ามเติมข้อมูลจากที่อื่น
พากย์ภาษาไทย ศัพท์เทคนิค ชื่อไฟล์ และคำสั่ง อ่านเป็นภาษาอังกฤษ

## เรื่องเปรียบเทียบของบทนี้ (ใช้เรื่องเดียวตลอดคลิป)
ร้านที่เพิ่งเปิดเคาน์เตอร์บริการหน้าร้าน (dashboard) กฎของร้านคือ วันไหนไม่มียามตรวจบัตร ห้ามเปิดประตูเคาน์เตอร์ (auth gate, fail closed) เราจึงต้องจ้างบริษัทยาม (auth provider แบบ basic) ให้รหัสผ่าน (ในตู้เซฟ .env) ยามแจกสายรัดข้อมือ (session cookie) ให้คนที่ผ่าน และจดสมุดลงชื่อ (audit log) ทุกครั้ง ประตูรั้วหน้าบ้าน (port 127.0.0.1:9119 ฝั่ง Windows) เปิดให้เฉพาะคนในบ้าน

ตาราง "ในเรื่อง ↔ ของจริง" (แสดงเป็นภาพแรกหลังเปิดเรื่อง และแสดงซ้ำตอนสรุป):
- เคาน์เตอร์บริการ ↔ `hermes dashboard` (uvicorn ฟังที่ 0.0.0.0:9119 ใน container)
- หัวหน้ากะที่เรียกพนักงาน ↔ s6-overlay ช่อง `dashboard` (เปิดเมื่อ `HERMES_DASHBOARD=1`)
- กฎ "ไม่มียาม ไม่เปิดร้าน" ↔ auth gate (`_configure_auth_gate`) ปฏิเสธแล้วจบด้วย exit 78
- พนักงานบอกว่ากุญแจหาย หัวหน้าเลยไม่เรียกซ้ำ ↔ exit 78 → s6 จอดช่อง (`down (exitcode 78)`)
- บริษัทยาม ↔ provider `basic` (`HERMES_DASHBOARD_BASIC_AUTH_USERNAME / _PASSWORD / _SECRET` ใน hermes-data\.env)
- สายรัดข้อมือ ↔ cookie `hermes_session_at` (12 ชม.) / `_rt` (30 วัน) เซ็นด้วย SECRET
- สมุดลงชื่อ ↔ `logs/dashboard-auth.log` (JSONL)
- ป้ายประกาศหน้าร้าน (ไม่ต้องมีบัตร) ↔ `/api/status`
- ประตูรั้วหน้าบ้าน ↔ `ports: - "127.0.0.1:9119:9119"` ใน compose.yaml v4

จุดที่เรื่องเปรียบเทียบไม่เหมือนของจริง (ต้องพูดในคลิป):
- ใน container ต้องฟัง 0.0.0.0 (ไม่ใช่ 127.0.0.1) เพราะคำขอจาก Windows เข้ามาจาก IP อื่น ความปลอดภัยจริงมาจากรั้วฝั่ง Windows + ยาม ไม่ใช่จากประตูใน
- docs บอกว่าด่านทำงานเมื่อ bind ไม่ใช่ loopback และมี provider แต่โค้ดจริงปฏิเสธเลยถ้าไม่มี provider (โค้ดเป็นหลัก)

## ภาพรวมแบบชั้น (ฉากที่ 2)
วาดซ้อนกัน 4 ชั้น: Windows (CMD, เบราว์เซอร์, D:\hermes-learn) → Docker Desktop (WSL2) → container → โฟลเดอร์ D:\hermes-learn\hermes-data ที่ bind mount กับ /opt/data
ไฮไลต์: เส้นทางเบราว์เซอร์ → 127.0.0.1:9119 (Windows) → port forward ของ Docker Desktop → 0.0.0.0:9119 ใน container → auth gate และไฟล์ .env / dashboard-auth.log ที่อยู่ใน hermes-data

## ลำดับฉากหลัก (เล่าตามลำดับนี้ ทุกข้อเป็นจอแบ่งครึ่ง)
1. ก่อนเปิด: `chcp 65001`, `start`, `docker compose ps` (ยังไม่มี 9119), `curl.exe` ได้ (7) เชื่อมต่อไม่ได้, `s6-svstat` ช่อง dashboard ปิด
2. เขียน compose.yaml v4 (เพิ่ม `HERMES_DASHBOARD: "1"` และ `ports`) แล้ว `docker compose config`, `up -d` (Recreate), `ps` เห็น `127.0.0.1:9119->9119/tcp`
3. ถูกปฏิเสธ: `docker compose logs --tail 25` เห็น `Refusing to bind dashboard to 0.0.0.0 ... no auth providers are registered`, s6 แสดง `down (exitcode 78)`, curl ได้ (56) reset
4. จ้างยาม: สุ่มรหัสด้วย `python3 -c "import secrets; print(secrets.token_hex(12))"`, `hermes config set` username / password / secret, เช็กชื่อตัวแปรแบบไม่เอาค่า
5. `docker compose restart` ปลุกช่องที่ถูกจอด, s6 เป็น up, `findstr /c:"Dashboard binding" D:\hermes-learn\hermes-data\logs\agent.log` เห็น `Dashboard binding to 0.0.0.0 with auth gate enabled. Providers: basic`
6. ทดสอบด่านด้วย curl: `/` ได้ 302 ไป `/login`, `/api/sessions` ได้ 401 `no_cookie`, `/api/status` เปิดให้ทุกคน
7. เบราว์เซอร์: รหัสผิดเห็น `Invalid username or password.` แล้ว login จริงเดินดู 3 หน้า
8. อ่านสมุดลงชื่อ `dashboard-auth.log` (เหตุการณ์, เวลา, ip 172.18.0.1 ไม่มีรหัสผ่าน)
9. ตรวจรั้ว: `netstat` เห็น 127.0.0.1:9119 อย่างเดียว, `docker compose port`, `stop`

## ไฟล์ที่ต้องโชว์ก่อน/หลัง
- `compose.yaml` v3 → v4: แสดงไฟล์เต็มและไฮไลต์ 2 บล็อกที่เพิ่ม (`HERMES_DASHBOARD: "1"` ใต้ `environment:` และ `ports:` 127.0.0.1:9119:9119)
- `hermes-data\.env`: เพิ่ม 3 ชื่อตัวแปร `HERMES_DASHBOARD_BASIC_AUTH_*` (ค่า ••••)
- `logs/dashboard-auth.log`: บรรทัด JSON ตัวอย่าง

## บรรทัด log ที่ต้องขึ้นจอ (ไฮไลต์คำสำคัญ)
`Refusing to bind dashboard to 0.0.0.0 ...`, `down (exitcode 78)`, `Dashboard binding to 0.0.0.0 with auth gate enabled. Providers: basic`

## การ์ด error ของบทนี้
curl (7) ก่อนเปิด port, curl (56) reset ตอนถูกปฏิเสธ, `exitcode 78`, `Invalid username or password.`, 401 `no_cookie`, ช่อง dashboard ยัง down หลังตั้งรหัส (ต้อง restart), port 9119 ถูกใช้อยู่แล้ว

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
- รหัสผ่านที่สุ่มในขั้นที่ 14 และ secret ในขั้นที่ 17 ต้องแสดงเป็น •••• เสมอ (แม้ในแหล่งข้อมูลจะมีตัวอย่าง)
- ฉาก login ในเบราว์เซอร์ ให้ช่องรหัสผ่านเป็นจุด

## คำศัพท์ (ช่วงท้าย อย่างน้อย 10 คำ ตามรายการนี้)
dashboard, bind 0.0.0.0 กับ 127.0.0.1, auth gate, auth provider, session cookie, audit log, exit 78, port publish, localhost, s6-overlay, secret, .env สองไฟล์
แต่ละคำแสดง: คำอังกฤษ, คำอ่านภาษาไทย, ประโยคง่าย 1 ประโยค, ภาพเปรียบเทียบ, ความหมายจริงในบทนี้, ตัวอย่างจริงจากบท (คำสั่งหรือไฟล์), และคู่ที่มักสับสน

## ปิดท้าย
- checklist สิ่งที่ผู้เรียนทำได้หลังจบบท:
  - เปิด dashboard ที่ 127.0.0.1:9119 อย่างปลอดภัย
  - อธิบายได้ว่าทำไมไม่มี provider แล้ว dashboard ไม่ยอมเปิด (exit 78)
  - ตั้ง username/password/secret โดยไม่ให้ค่าโผล่บนจอ
  - อ่าน audit log และเช็กว่า port เปิดแค่ในเครื่อง
- ภาพสุดท้าย: ภาพรวมชั้นจากฉากที่ 2 ซ้อนด้วยตัวละครจากเรื่องเปรียบเทียบ ทุกตัวมีป้ายชื่อจริง
```
