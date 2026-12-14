# บท 33: prompt ทำคลิปสรุปด้วย NotebookLM

prompt นี้ทำเฉพาะสำหรับบท 33 (provider และ auth) ใช้ตัวละคร ขั้นตอน คำสั่ง ไฟล์ log และ error ของบทนี้จริง

## วิธีใช้

1. เปิด NotebookLM แล้วสร้าง notebook ใหม่
2. เพิ่มแหล่งข้อมูลเป็นไฟล์ `D:\hermes-learn\hermes-anatomy\notes\33-provider-auth.md` (อัปโหลดไฟล์) เพียงไฟล์เดียว ไฟล์นี้ไม่มี key หรือรหัสผ่านจริง
3. ใน Studio เลือก Video Overview → กดปุ่มปรับแต่ง แล้ววาง prompt ด้านล่างทั้งก้อน
4. ดูคลิปแล้วเช็กว่าไม่มีค่า key / รหัสผ่านขึ้นจอ ถ้ามีให้สร้างใหม่

prompt ยาว 6,032 ตัวอักษร ถ้าช่องปรับแต่งรับไม่หมด ให้ตัดหัวข้อ "คำศัพท์" และ "ปิดท้าย" ออกก่อน

## Prompt

```text
สร้าง Video Overview ภาษาไทย ยาว 10-15 นาที สำหรับผู้เริ่มต้นที่ไม่เคยใช้ terminal, Git หรือ Docker มาก่อน
สรุป "provider และ auth" (บท 33 ของคอร์ส Hermes Anatomy) โดยใช้เฉพาะเนื้อหาในแหล่งข้อมูลที่แนบ ห้ามเติมข้อมูลจากที่อื่น
พากย์ภาษาไทย ศัพท์เทคนิค ชื่อไฟล์ และคำสั่ง อ่านเป็นภาษาอังกฤษ

## เรื่องเปรียบเทียบของบทนี้ (ใช้เรื่องเดียวตลอดคลิป)
ร้านอาหาร (ต่อจากบท 32): ก่อนโทรสั่งของ ผู้จัดการจัดซื้อ (`resolve_runtime_provider`) ต้องตอบ 3 ข้อ: โทรหาตลาดไหน (provider + `base_url`), ใช้แบบฟอร์มภาษาอะไร (`api_mode`), แสดงบัตรสมาชิกใบไหนและยังไง (key + header) เขาเปิดกระดานเมนู (`config.yaml` `model.provider`), ตู้เซฟ (`.env` `ANTHROPIC_API_KEY`) และสมุดทะเบียนบัตร (`auth.json` credential pool) แล้วไล่เช็กทีละขั้นตามบันได ขั้นแรกที่ได้คำตอบชนะ ทุกครั้งที่หยิบบัตรจากสมุด เขาขีดนับหนึ่งครั้ง (`request_count`) แม้ยังไม่ได้โทร บัตรสมาชิกถาวร (API key `sk-ant-api…`) ยื่นที่ช่อง `x-api-key` ส่วนบัตรผ่านรายวัน (OAuth token `sk-ant-oat…`) ยื่นที่ช่อง `Authorization: Bearer`

ตาราง "ในเรื่อง ↔ ของจริง" (แสดงเป็นภาพแรกหลังเปิดเรื่อง และแสดงซ้ำตอนสรุป):
- กระดานเมนู ↔ `hermes-data\config.yaml` หมวด `model` (`provider: anthropic`)
- ตู้เซฟ ↔ `hermes-data\.env` (`ANTHROPIC_API_KEY`)
- สมุดทะเบียนบัตร ↔ `hermes-data\auth.json` ช่อง `credential_pool` (`source`, `base_url`, `request_count`, `secret_fingerprint`)
- ผู้จัดการจัดซื้อ ↔ `resolve_runtime_provider()` (`hermes_cli/runtime_provider.py:1268`) + `_ladder_rungs()` (`:1335`)
- ใบสั่งงานที่ได้ ↔ runtime dict (`provider`, `api_mode`, `base_url`, `api_key`, `source`)
- ช่องยื่นบัตร ↔ `_auth_style()` (`agent/anthropic_adapter.py:510`) → header `x-api-key` หรือ `Authorization: Bearer`
- เบอร์โทรของตลาด ↔ `base_url` (`https://api.anthropic.com` + `/v1/messages`)

จุดที่เรื่องเปรียบเทียบไม่เหมือนของจริง (ต้องพูดในคลิป):
- สมุดทะเบียนของจริงไม่มีตัวบัตรของแถวที่มาจาก .env (เก็บแค่ลายนิ้วมือ) แต่ถ้า login OAuth จะมี token ในไฟล์
- `request_count` นับการหยิบบัตร ไม่ใช่จำนวนครั้งที่โทร (หนึ่งคำถามใน cloud +6)
- ใน cloud ใช้ key ปลอม ผลจาก cloud ไม่ได้ติดต่อ Anthropic จริง

## ภาพรวมแบบชั้น (ฉากที่ 2)
วาดซ้อนกัน 4 ชั้น: Windows (CMD, เบราว์เซอร์, D:\hermes-learn) → Docker Desktop (WSL2) → container → โฟลเดอร์ D:\hermes-learn\hermes-data ที่ bind mount กับ /opt/data
ไฮไลต์: CMD → `docker compose exec` → container → สคริปต์ provider.py / gateway → บันได provider → credential pool → Anthropic SDK → api.anthropic.com และไฟล์สามไฟล์ใน hermes-data บน D: (`config.yaml`, `.env`, `auth.json`)

## ลำดับฉากหลัก (เล่าตามลำดับนี้ ทุกข้อเป็นจอแบ่งครึ่ง)
1. เตรียม: `cd /d D:\hermes-learn\hermes-docker`, `chcp 65001`, `docker compose up -d`
2. กระดานเมนู: `hermes config get model` → `provider: anthropic`
3. ตู้เซฟแบบไม่เปิดซอง: `sh -c "grep -o '^ANTHROPIC_[A-Z_]*=' /opt/data/.env"` → `ANTHROPIC_API_KEY=`
4. สมุดทะเบียน: `hermes auth list` (`env:ANTHROPIC_API_KEY ←`) และ `findstr /n "label source base_url request_count" ...\auth.json`
5. ผู้จัดการจัดซื้อตัวจริง: `mkdir lab33`, เขียน `lab33\provider.py`, รันด้วย `-u hermes` → `source: env:ANTHROPIC_API_KEY`, `auth: api_key → header x-api-key`
6. ขีดนับ: findstr อีกครั้ง request_count +1 ทั้งที่ยังไม่ได้เรียก API
7. โทรจริงหนึ่งครั้ง: `hermes chat -q "Reply with just: ok"` แล้ว findstr อีกครั้ง เพิ่มหลายครั้ง
8. บันไดตกถึงล่างสุด: `hermes chat -q "hi" --provider deepseek` → `No usable credentials found for provider 'deepseek'. Set DEEPSEEK_API_KEY.`

## ไฟล์ที่ต้องโชว์ก่อน/หลัง
- `lab33\provider.py`: แสดงเต็ม ไฮไลต์ `resolve_runtime_provider()` และ `_auth_style(...)`
- `auth.json`: แสดงเฉพาะ 4 บรรทัด (label, source, base_url, request_count) ห้ามแสดงทั้งไฟล์
- ภาพเทียบ API key vs OAuth token: prefix, ช่องใน SDK, header

## บรรทัด log ที่ต้องขึ้นจอ (ไฮไลต์คำสำคัญ)
ผลของ provider.py: `source    : env:ANTHROPIC_API_KEY`, `auth      : api_key  →  header x-api-key: <key>`, `endpoint  : https://api.anthropic.com/v1/messages` · `hermes auth list`: `#1  ANTHROPIC_API_KEY    api_key id=... priority=0 env:ANTHROPIC_API_KEY ←`

## การ์ด error ของบทนี้
`AuthError: No Anthropic credentials found` (ไม่มี key ใน .env), `FINDSTR: Cannot open` (ยังไม่มี auth.json), grep แสดงค่า key เพราะลืม `-o` (อย่าแปะ), `401 authentication_error` (key ผิด/ถูกยกเลิก), `ANTHROPIC_BASE_URL` แปลก ๆ ใน .env (key ถูกส่งไปที่อื่น)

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
- ขั้นที่ 12 เรียก Claude จริง 1 ครั้ง
- ห้ามแสดงค่า key: ขั้นที่ 5 แสดงแค่ชื่อตัวแปร (`ANTHROPIC_API_KEY=`) ขั้นที่ 7 แสดงแค่ 4 ช่องของ auth.json และ provider.py ปิด key เป็น `sk-ant-api…0000`

## คำศัพท์ (ช่วงท้าย อย่างน้อย 10 คำ ตามรายการนี้)
provider, runtime provider, `api_mode`, `base_url`, credential pool, `request_count`, API key, OAuth token, `x-api-key` vs `Authorization: Bearer`, `.env`, `config.yaml`, secret
แต่ละคำแสดง: คำอังกฤษ, คำอ่านภาษาไทย, ประโยคง่าย 1 ประโยค, ภาพเปรียบเทียบ, ความหมายจริงในบทนี้, ตัวอย่างจริงจากบท (คำสั่งหรือไฟล์), และคู่ที่มักสับสน

## ปิดท้าย
- checklist สิ่งที่ผู้เรียนทำได้หลังจบบท:
  - บอกได้ว่าคำตอบสามข้อ (คุยกับใคร/ภาษาอะไร/แสดงบัตรยังไง) มาจากไฟล์ไหน
  - ดูชื่อ key ใน .env โดยไม่ให้ค่าขึ้นจอ
  - อ่านผล provider.py และอธิบาย `source` ได้
  - อธิบายได้ว่า `request_count` นับการเลือก ไม่ใช่การเรียก API
- ภาพสุดท้าย: ภาพรวมชั้นจากฉากที่ 2 ซ้อนด้วยตัวละครจากเรื่องเปรียบเทียบ ทุกตัวมีป้ายชื่อจริง
```
