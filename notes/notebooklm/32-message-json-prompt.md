# บท 32: prompt ทำคลิปสรุปด้วย NotebookLM

prompt นี้ทำเฉพาะสำหรับบท 32 (รูปแบบ message JSON) ใช้ตัวละคร ขั้นตอน คำสั่ง ไฟล์ log และ error ของบทนี้จริง

## วิธีใช้

1. เปิด NotebookLM แล้วสร้าง notebook ใหม่
2. เพิ่มแหล่งข้อมูลเป็นไฟล์ `D:\hermes-learn\hermes-anatomy\notes\32-message-json.md` (อัปโหลดไฟล์) เพียงไฟล์เดียว ไฟล์นี้ไม่มี key หรือรหัสผ่านจริง
3. ใน Studio เลือก Video Overview → กดปุ่มปรับแต่ง แล้ววาง prompt ด้านล่างทั้งก้อน
4. ดูคลิปแล้วเช็กว่าไม่มีค่า key / รหัสผ่านขึ้นจอ ถ้ามีให้สร้างใหม่

prompt ยาว 6,655 ตัวอักษร ถ้าช่องปรับแต่งรับไม่หมด ให้ตัดหัวข้อ "คำศัพท์" และ "ปิดท้าย" ออกก่อน

## Prompt

```text
สร้าง Video Overview ภาษาไทย ยาว 10-15 นาที สำหรับผู้เริ่มต้นที่ไม่เคยใช้ terminal, Git หรือ Docker มาก่อน
สรุป "รูปแบบ message JSON" (บท 32 ของคอร์ส Hermes Anatomy) โดยใช้เฉพาะเนื้อหาในแหล่งข้อมูลที่แนบ ห้ามเติมข้อมูลจากที่อื่น
พากย์ภาษาไทย ศัพท์เทคนิค ชื่อไฟล์ และคำสั่ง อ่านเป็นภาษาอังกฤษ

## เรื่องเปรียบเทียบของบทนี้ (ใช้เรื่องเดียวตลอดคลิป)
ร้านอาหาร (ต่อจากบท 27, 31): เชฟ (agent loop) จดทุกอย่างลงสมุดเล่มเดียวเป็นภาษาไทยแบบเดียวเสมอ (รูปแบบ OpenAI: role + content, คำขอใช้ลูกมือจดในช่อง tool_calls, ผลจากลูกมือจดเป็นบรรทัด role tool) ก่อนโทรหาที่ปรึกษา (Claude) ล่าม (`convert_messages_to_anthropic`) ต้องแปลสมุดทั้งเล่มเป็นแบบฟอร์มของที่ปรึกษา (content blocks: text, tool_use, tool_result) ทุกครั้ง เพราะที่ปรึกษาไม่มีแฟ้มเก็บ ต้องส่งทั้งเล่มทุกรอบ ที่ปรึกษาตอบกลับมาเป็นแบบฟอร์มของเขา ล่ามขากลับ (`normalize_response`) แปลกลับเป็นภาษาสมุด บทนี้เราเปิดเครื่องถ่ายเอกสาร (`HERMES_DUMP_REQUESTS`) ถ่ายใบสั่งทุกใบก่อนโทร แล้วเทียบกับสมุดบัญชี (state.db)

ตาราง "ในเรื่อง ↔ ของจริง" (แสดงเป็นภาพแรกหลังเปิดเรื่อง และแสดงซ้ำตอนสรุป):
- สมุดของเชฟ ↔ list ของ message แบบ OpenAI ใน agent loop และตาราง `messages` ใน `hermes-data\state.db`
- ล่ามขาไป ↔ `convert_messages_to_anthropic()` (`agent/anthropic_message_convert.py:761`)
- แบบฟอร์มของที่ปรึกษา ↔ Anthropic Messages API: `system`, `tools`, `messages` ที่ content เป็น block `text` / `tool_use` / `tool_result`
- ล่ามขากลับ ↔ `AnthropicTransport.normalize_response()` (`agent/transports/anthropic.py:71`) + `_STOP_REASON_MAP`
- เครื่องถ่ายเอกสาร ↔ env `HERMES_DUMP_REQUESTS=1` ใน `compose.dump.yaml` → `hermes-data\sessions\request_dump_*.json`
- ลูกมือ ↔ tool `terminal` ที่รัน `date -u`
- ป้าย "จบ / ขอเช็กก่อน" ↔ `stop_reason` `end_turn` / `tool_use` → `finish_reason` `stop` / `tool_calls`

จุดที่เรื่องเปรียบเทียบไม่เหมือนของจริง (ต้องพูดในคลิป):
- ที่ปรึกษาตัวจริงไม่มีความจำระหว่างโทร: ทุกรอบส่ง system prompt + tools + ประวัติทั้งหมด (ไฟล์ dump ราว 55 KB)
- สำเนาใน dump ไม่ตรงกับสายจริง 3 จุด: url ไม่มี `/v1`, header เขียนเป็น `Authorization: Bearer` (ของจริง `x-api-key`), ไม่มี `stream: true`
- คลิปนี้ทำจากผลใน cloud ที่ใช้ server จำลอง ข้อความคำตอบเป็นของ mock แต่รูปแบบ JSON เป็นของจริง

## ภาพรวมแบบชั้น (ฉากที่ 2)
วาดซ้อนกัน 4 ชั้น: Windows (CMD, เบราว์เซอร์, D:\hermes-learn) → Docker Desktop (WSL2) → container → โฟลเดอร์ D:\hermes-learn\hermes-data ที่ bind mount กับ /opt/data
ไฮไลต์: CMD → `docker compose -f compose.yaml -f compose.dump.yaml up -d` → container → gateway process → agent loop → ตัวแปลง → Anthropic API และไฟล์สองชนิดที่โผล่ใน hermes-data บน D: (`state.db` = แบบที่เก็บ, `sessions\request_dump_*.json` = แบบที่ส่ง)

## ลำดับฉากหลัก (เล่าตามลำดับนี้ ทุกข้อเป็นจอแบ่งครึ่ง)
1. เตรียม: `cd /d D:\hermes-learn\hermes-docker`, `chcp 65001`, `docker compose up -d`, `mkdir lab32`
2. เปิดเครื่องถ่ายเอกสาร: เขียน `compose.dump.yaml` (`HERMES_DUMP_REQUESTS: "1"`) แล้ว `docker compose -f compose.yaml -f compose.dump.yaml up -d` (Recreate) ตรวจด้วย `printenv HERMES_DUMP_REQUESTS` = 1
3. ถามคำถามที่ต้องใช้ลูกมือ: `hermes chat -q "What is today's date in UTC? Run date -u with the terminal tool, ..."` เห็น `💻 $ date -u` และ `Messages: 4 (1 user, 2 tool calls)`
4. นับสำเนา: `dir /b ...\sessions\request_dump_*` = 2 ไฟล์ = เรียก model 2 รอบ
5. อ่านแบบที่ส่ง: เขียนและรัน `lab32\wire.py` คำขอที่ 2 มี `[assistant] tool_use` และ `[user] tool_result`
6. อ่านแบบที่เก็บ: เขียนและรัน `lab32\rows.py` เห็น `tool_calls` (arguments เป็นข้อความ JSON), แถว `role=tool`, `finish_reason: tool_calls / stop`
7. เรียกล่ามตัวจริง: เขียนและรัน `lab32\convert.py` role `user, assistant, tool` → `user, assistant, user`
8. ปิดเครื่องถ่ายเอกสาร: `docker compose up -d`, `printenv` ไม่มีค่า, `echo %ERRORLEVEL%` = 1, `del ...\request_dump_*.json`, กลับ repo บทเรียน

## ไฟล์ที่ต้องโชว์ก่อน/หลัง
- `compose.dump.yaml`: แสดงเต็ม 7 บรรทัด ไฮไลต์ `HERMES_DUMP_REQUESTS: "1"`
- `lab32\wire.py`, `lab32\rows.py`, `lab32\convert.py`: แสดงเต็ม ไฮไลต์ `mode=ro` และ `convert_messages_to_anthropic(openai_style)`
- ภาพเทียบซ้าย-ขวา: แถว assistant ใน state.db (`tool_calls` + `function.arguments`) กับ block `tool_use` (`input` เป็น object)

## บรรทัด log ที่ต้องขึ้นจอ (ไฮไลต์คำสำคัญ)
ผลของ wire.py: `[assistant] tool_use: id=toolu_... name=terminal input={"command": "date -u"}`, `[user] tool_result +cache: tool_use_id=toolu_...` · ผลของ rows.py: `role=tool`, `finish_reason: tool_calls` · ผลของ convert.py: `หลังแปลง (Anthropic): 3 message | role: ['user', 'assistant', 'user']`

## การ์ด error ของบทนี้
`File Not Found` ตอน dir (gateway ไม่เห็นตัวแปร ลืม `-f compose.dump.yaml`), Claude ไม่ใช้ tool (มีคำขอเดียว รันใหม่), `the input device is not a TTY` (ลืม `-T`), `unable to open database file` (ลืม `-u hermes`), `ModuleNotFoundError: No module named 'agent'`, ลืมถอดแผ่นใส (dump โตทุกคำขอ)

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
- ขั้นที่ 8 เรียก Claude จริง 2 ครั้ง (ค่า token เล็กน้อย)
- ไฟล์ dump มี system prompt และข้อความที่คุยทั้งหมด (key ถูกปิดเป็น `sk-ant-a...xxxx`) ห้ามแสดงทั้งไฟล์ แสดงเฉพาะผลของ wire.py

## คำศัพท์ (ช่วงท้าย อย่างน้อย 10 คำ ตามรายการนี้)
รูปแบบ message (OpenAI vs Anthropic), content block, `tool_use` / `tool_result`, `finish_reason` / `stop_reason`, request dump, prompt caching (`cache_control`), agent loop, turn, system prompt, tool call, compose override, SQLite
แต่ละคำแสดง: คำอังกฤษ, คำอ่านภาษาไทย, ประโยคง่าย 1 ประโยค, ภาพเปรียบเทียบ, ความหมายจริงในบทนี้, ตัวอย่างจริงจากบท (คำสั่งหรือไฟล์), และคู่ที่มักสับสน

## ปิดท้าย
- checklist สิ่งที่ผู้เรียนทำได้หลังจบบท:
  - ชี้ได้ว่า state.db เก็บ message แบบไหน และ Anthropic รับแบบไหน
  - อธิบายได้ว่าผลของ tool กลายเป็น `tool_result` ใน message ของ user
  - รู้ว่าหนึ่งคำถามที่ใช้ tool = เรียก model 2 ครั้ง และส่งประวัติทั้งหมดทุกครั้ง
  - เปิด/ปิดสวิตช์ dump ด้วยไฟล์ compose ซ้อนได้
- ภาพสุดท้าย: ภาพรวมชั้นจากฉากที่ 2 ซ้อนด้วยตัวละครจากเรื่องเปรียบเทียบ ทุกตัวมีป้ายชื่อจริง
```
