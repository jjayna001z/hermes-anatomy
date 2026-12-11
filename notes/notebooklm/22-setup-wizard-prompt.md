# บท 22: prompt ทำคลิปสรุปด้วย NotebookLM

prompt นี้ทำเฉพาะสำหรับบท 22 (setup wizard, API key และ .env สองไฟล์) ใช้ตัวละคร ขั้นตอน คำสั่ง ไฟล์ log และ error ของบทนี้จริง

## วิธีใช้

1. เปิด NotebookLM แล้วสร้าง notebook ใหม่
2. เพิ่มแหล่งข้อมูลเป็นไฟล์ `D:\hermes-learn\hermes-anatomy\notes\22-setup-wizard.md` (อัปโหลดไฟล์) เพียงไฟล์เดียว ไฟล์นี้ไม่มี key หรือรหัสผ่านจริง
3. ใน Studio เลือก Video Overview → กดปุ่มปรับแต่ง แล้ววาง prompt ด้านล่างทั้งก้อน
4. ดูคลิปแล้วเช็กว่าไม่มีค่า key / รหัสผ่านขึ้นจอ ถ้ามีให้สร้างใหม่

prompt ยาว 5,505 ตัวอักษร ถ้าช่องปรับแต่งรับไม่หมด ให้ตัดหัวข้อ "คำศัพท์" และ "ปิดท้าย" ออกก่อน

## Prompt

```text
สร้าง Video Overview ภาษาไทย ยาว 10-15 นาที สำหรับผู้เริ่มต้นที่ไม่เคยใช้ terminal, Git หรือ Docker มาก่อน
สรุป "setup wizard, API key และ .env สองไฟล์" (บท 22 ของคอร์ส Hermes Anatomy) โดยใช้เฉพาะเนื้อหาในแหล่งข้อมูลที่แนบ ห้ามเติมข้อมูลจากที่อื่น
พากย์ภาษาไทย ศัพท์เทคนิค ชื่อไฟล์ และคำสั่ง อ่านเป็นภาษาอังกฤษ

## เรื่องเปรียบเทียบของบทนี้ (ใช้เรื่องเดียวตลอดคลิป)
ร้านอาหารเปิดใหม่ (Hermes) ต้องมีบัตรสมาชิกของตลาดสด (API key ของ provider) ก่อนจะสั่งวัตถุดิบได้ ผู้จัดการ (setup wizard) เดินมาถามว่าใช้ตลาดไหน แล้วเก็บบัตรใส่ตู้เซฟในครัว (hermes-data\.env) และเขียนชื่อตลาดประจำไว้บนกระดานเมนู (config.yaml) ส่วนสมุดคำสั่งของเจ้าของตึก (hermes-docker\.env ของ compose) เป็นอีกเล่มที่ไม่เกี่ยวกับบัตรสมาชิก

ตาราง "ในเรื่อง ↔ ของจริง" (แสดงเป็นภาพแรกหลังเปิดเรื่อง และแสดงซ้ำตอนสรุป):
- ตลาดสด ↔ provider (เช่น Anthropic Console ที่ platform.claude.com)
- บัตรสมาชิก ↔ API key (แสดงเป็น •••• เท่านั้น)
- ผู้จัดการที่เดินมาถาม ↔ `hermes setup model` (setup wizard ที่ต้องมี TTY)
- ตู้เซฟในครัว ↔ `D:\hermes-learn\hermes-data\.env` = `/opt/data/.env` (ไฟล์ที่ 2 ของ Hermes)
- สมุดของเจ้าของตึก ↔ `D:\hermes-learn\hermes-docker\.env` (ไฟล์ที่ 1 ของ compose: HERMES_IMAGE, HERMES_TIMEZONE)
- กระดานเมนู ↔ `config.yaml` (`model.provider`, `model.default`)
- พนักงานหน้าร้าน ↔ gateway (อ่าน .env ใหม่เองก่อนเริ่มงานแต่ละครั้ง)

จุดที่เรื่องเปรียบเทียบไม่เหมือนของจริง (ต้องพูดในคลิป):
- ตู้เซฟจริงคือไฟล์ข้อความธรรมดา ใครเปิดไฟล์ได้ก็เห็นค่า จึงห้ามแปะเนื้อไฟล์
- ค่าที่ส่งมาทาง `docker compose exec -e` แพ้ค่าใน .env ของ Hermes (override) ต่างจากที่หลายคนคาด

## ภาพรวมแบบชั้น (ฉากที่ 2)
วาดซ้อนกัน 4 ชั้น: Windows (CMD, เบราว์เซอร์, D:\hermes-learn) → Docker Desktop (WSL2) → container → โฟลเดอร์ D:\hermes-learn\hermes-data ที่ bind mount กับ /opt/data
ไฮไลต์: .env สองไฟล์อยู่คนละชั้น (ไฟล์ที่ 1 อยู่ฝั่ง Windows ให้ compose อ่าน, ไฟล์ที่ 2 อยู่ใน hermes-data ให้ Hermes ใน container อ่าน)

## ลำดับฉากหลัก (เล่าตามลำดับนี้ ทุกข้อเป็นจอแบ่งครึ่ง)
1. สำรวจก่อนใส่ key: `docker compose ps -a`, `docker compose start`, อ่าน `container-boot.log` เพื่อปิดคำถาม Exited (137), `hermes status` เห็น `Providers: none`
2. .env ไฟล์ที่ 1: `type .env` ใน hermes-docker, `printenv HERMES_IMAGE` ไม่พบ + `echo %ERRORLEVEL%`, `printenv HERMES_TIMEZONE` พบ (เพราะส่งผ่าน `environment:`)
3. .env ไฟล์ที่ 2: `hermes config env-path`, นับบรรทัดก่อนด้วย `find /c /v ""`, เช็กว่ายังไม่มี key ด้วย `findstr`
4. สร้าง key ที่เว็บ provider (ฉากเบราว์เซอร์ ปิดค่า)
5. หัวใจของบท: `docker compose exec hermes hermes setup model` แสดงทีละหน้าจอของ wizard จนเห็น `✓ API key saved.` (ทางเลือก: setup-token ของ Claude Pro/Max)
6. หลังใส่ key: นับบรรทัดหลัง (+2), ดูชื่อตัวแปรแบบตัดค่า, `hermes auth list`, `config get model.provider` / `model.default`, `dir backups\config` (สำเนา pre-setup), `hermes status` เห็น provider
7. ใครชนะ: `exec -e ANTHROPIC_API_KEY=from-docker-e` แล้วผลยังเป็นค่าใน .env
8. gateway รู้เอง: `findstr /c:"Platform reconcile" D:\hermes-learn\hermes-data\logs\gateway.log` แล้ว `restart` และเทียบ `findstr /c:"Model context warmed" D:\hermes-learn\hermes-data\logs\gateway.log` ก่อน/หลัง
9. `docker compose stop` และ `ps -a` ดูรหัสจบ

## ไฟล์ที่ต้องโชว์ก่อน/หลัง
- `hermes-data\.env`: ก่อน/หลัง = จำนวนบรรทัดเพิ่ม 2 บรรทัด (แสดงชื่อตัวแปร ค่าเป็น ••••)
- `config.yaml`: `model.provider` จาก `auto` เป็น provider ที่เลือก และ `model.default` เปลี่ยน พร้อมสำเนาใน `backups\config`

## บรรทัด log ที่ต้องขึ้นจอ (ไฮไลต์คำสำคัญ)
`Platform reconcile` (gateway เห็นว่า .env/config เปลี่ยน), `Model context warmed` (model ที่ใช้หลัง restart)

## การ์ด error ของบทนี้
`Non-interactive mode` (ไม่มี TTY ห้ามใส่ `-T`), `FIND: Parameter format not correct` (ลืม `""`), `Providers: none connected` หลังใส่ key, `401 authentication_error` (key ผิด), เห็น `sk-ant-` บนจอ (ลืม `cut`)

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
- ขั้นที่ดูชื่อตัวแปร key ให้แสดงเฉพาะชื่อเช่น `ANTHROPIC_API_KEY=` ตามด้วย •••• ห้ามแสดงขึ้นต้น `sk-ant-` ใด ๆ
- ห้ามแสดงหน้าจอ Console ที่มี key จริง ใช้ภาพจำลองที่ปิดค่าไว้

## คำศัพท์ (ช่วงท้าย อย่างน้อย 10 คำ ตามรายการนี้)
provider, API key, setup wizard, TTY, override, .env สองไฟล์ (compose กับ Hermes), environment variable ของ container, secret, config.yaml, exit code, Exited (137)
แต่ละคำแสดง: คำอังกฤษ, คำอ่านภาษาไทย, ประโยคง่าย 1 ประโยค, ภาพเปรียบเทียบ, ความหมายจริงในบทนี้, ตัวอย่างจริงจากบท (คำสั่งหรือไฟล์), และคู่ที่มักสับสน

## ปิดท้าย
- checklist สิ่งที่ผู้เรียนทำได้หลังจบบท:
  - บอกได้ว่า .env ไฟล์ไหนใครอ่าน
  - ใส่ key ด้วย wizard ได้โดยไม่เปิดดูค่า
  - อ่าน `model.provider` / `model.default` และเช็ก `hermes status`
  - อธิบายได้ว่าค่าใน .env ของ Hermes ชนะ `-e`
- ภาพสุดท้าย: ภาพรวมชั้นจากฉากที่ 2 ซ้อนด้วยตัวละครจากเรื่องเปรียบเทียบ ทุกตัวมีป้ายชื่อจริง
```
