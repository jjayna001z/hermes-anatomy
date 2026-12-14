# บท 31: prompt ทำคลิปสรุปด้วย NotebookLM

prompt นี้ทำเฉพาะสำหรับบท 31 (เส้นทางจากคำสั่ง hermes ถึง agent loop) ใช้ตัวละคร ขั้นตอน คำสั่ง ไฟล์ log และ error ของบทนี้จริง

## วิธีใช้

1. เปิด NotebookLM แล้วสร้าง notebook ใหม่
2. เพิ่มแหล่งข้อมูลเป็นไฟล์ `D:\hermes-learn\hermes-anatomy\notes\31-cli-to-loop.md` (อัปโหลดไฟล์) เพียงไฟล์เดียว ไฟล์นี้ไม่มี key หรือรหัสผ่านจริง
3. ใน Studio เลือก Video Overview → กดปุ่มปรับแต่ง แล้ววาง prompt ด้านล่างทั้งก้อน
4. ดูคลิปแล้วเช็กว่าไม่มีค่า key / รหัสผ่านขึ้นจอ ถ้ามีให้สร้างใหม่

prompt ยาว 6,708 ตัวอักษร ถ้าช่องปรับแต่งรับไม่หมด ให้ตัดหัวข้อ "คำศัพท์" และ "ปิดท้าย" ออกก่อน

## Prompt

```text
สร้าง Video Overview ภาษาไทย ยาว 10-15 นาที สำหรับผู้เริ่มต้นที่ไม่เคยใช้ terminal, Git หรือ Docker มาก่อน
สรุป "เส้นทางจากคำสั่ง hermes ถึง agent loop" (บท 31 ของคอร์ส Hermes Anatomy) โดยใช้เฉพาะเนื้อหาในแหล่งข้อมูลที่แนบ ห้ามเติมข้อมูลจากที่อื่น
พากย์ภาษาไทย ศัพท์เทคนิค ชื่อไฟล์ และคำสั่ง อ่านเป็นภาษาอังกฤษ

## เรื่องเปรียบเทียบของบทนี้ (ใช้เรื่องเดียวตลอดคลิป)
ร้านอาหาร (ต่อจากบท 27): ลูกค้าพูดกับยามหน้าร้าน (shim) ยามเปลี่ยนบัตรเป็นพนักงาน (root → hermes) แล้วส่งต่อพนักงานเปิดประตูชั้นใน (launcher) ที่เชิญพนักงานรับออร์เดอร์ (`hermes chat` + GatewayAgent) เข้ามา พนักงานรับออร์เดอร์ไม่ทำอาหารเอง แค่ส่งใบสั่ง (JSON-RPC `prompt.submit`) ทางสายในร้าน (websocket) ไปที่โต๊ะรับออร์เดอร์ของผู้จัดการ (SessionAuthority) ผู้จัดการจดในสมุดว่ารับงานแล้ว (log `inbound message`) แล้วส่งให้เชฟในครัวแยก (thread `hermes-gateway_1`) ทำอาหาร (agent loop) บทนี้เราแอบติดกล้องจับลำดับคนส่งต่อ (call stack) ด้วยไฟล์ที่วางทับชั่วคราว (compose override + `.pth`)

ตาราง "ในเรื่อง ↔ ของจริง" (แสดงเป็นภาพแรกหลังเปิดเรื่อง และแสดงซ้ำตอนสรุป):
- ยามหน้าร้าน ↔ shim `/opt/hermes/bin/hermes` (`docker/hermes-exec-shim.sh:87` s6-setuidgid)
- พนักงานเปิดประตูชั้นใน ↔ launcher `/opt/hermes/.venv/bin/hermes` (bash จาก `scripts/build/launchers.py`)
- พนักงานรับออร์เดอร์ ↔ `hermes_cli/main.py:main` → `cli.py:main` → `HermesCLI` + `GatewayAgent` (ไม่สร้าง agent)
- ใบสั่ง ↔ JSON-RPC `session.create`, `prompt.submit` (`session_id`, `text`, `finite: true`)
- สายในร้าน ↔ websocket `tui_gateway/ws.py` `handle_ws`
- โต๊ะรับออร์เดอร์ ↔ `SessionAuthority.submit` / `_drain`
- สมุดจดงาน ↔ log `inbound message` (`gateway/run_turn.py:171-172`), `response ready` (`gateway/run_turn_persistence.py:163-164`)
- เชฟ ↔ `AIAgent.run_conversation` (`agent/conversation_loop.py`) ใน thread `hermes-gateway_1`
- กล้องจับลำดับคนส่งต่อ ↔ `zz_trace_hook.py` + `zz_trace.pth` ที่ mount ด้วย `compose.trace.yaml`

จุดที่เรื่องเปรียบเทียบไม่เหมือนของจริง (ต้องพูดในคลิป):
- บท 27 เคยบอกว่า `prompt.submit` ไป `tui_gateway/prompt_turn.py` ซึ่งเป็นทางสำรองเมื่อไม่มี session authority บทนี้ยืนยันด้วย call stack จริงว่าไม่ผ่าน (`findstr prompt_turn` ไม่เจอ)
- ตัวจับ log เป็นเครื่องมือส่องดูชั่วคราว ไม่ใช่ฟีเจอร์ของ Hermes ต้องถอดออกหลังใช้
- `inbound message` บอก platform=local (ทางเข้า) แต่ `conversation turn` บอก platform=cli

## ภาพรวมแบบชั้น (ฉากที่ 2)
วาดซ้อนกัน 4 ชั้น: Windows (CMD, เบราว์เซอร์, D:\hermes-learn) → Docker Desktop (WSL2) → container → โฟลเดอร์ D:\hermes-learn\hermes-data ที่ bind mount กับ /opt/data
ไฮไลต์: CMD บน Windows → `docker compose exec` → shim/launcher/hermes chat (process หนึ่ง) → websocket → gateway (อีก process, user hermes) → thread ของ agent loop → Anthropic API และไฟล์ `trace-stacks.txt` ที่โผล่ใน hermes-data บน D:

## ลำดับฉากหลัก (เล่าตามลำดับนี้ ทุกข้อเป็นจอแบ่งครึ่ง)
1. เตรียม: `cd /d D:\hermes-learn\hermes-docker`, `chcp 65001`, `docker compose up -d`
2. ชั้นที่ 1-2: `sh -c "command -v hermes"` → `/opt/hermes/bin/hermes`, `head -n 3` (shim), `tail -n 1` launcher (`exec "$PYTHON" -P -c ... main()`)
3. สอง process: `pgrep -u hermes -f "gateway run"` (gateway อยู่ตลอด) ต่างจาก `hermes chat` ที่เกิดแล้วจบ
4. เขียนเครื่องมือ: `mkdir lab31\trace`, `whereis.py` (หาไฟล์และบรรทัดของฟังก์ชันใน container) แล้วรัน
5. ติดกล้อง: `zz_trace_hook.py`, `zz_trace.pth`, `compose.trace.yaml` แล้ว `docker compose -f compose.yaml -f compose.trace.yaml config` และ `up -d` (Recreate) ตรวจ `ls ...zz_trace.pth`, pgrep ใหม่
6. ถามหนึ่งคำถาม: `hermes chat -q "..." --oneshot` แล้ว `findstr /c:"=====" ...trace-stacks.txt` เห็น 7 ก้อน (ws accepted, inbound message, conversation turn, API call #1, Turn ended, response ready, Sending response)
7. อ่าน stack: เขียน `stacks.py` แล้วรัน เห็นเส้นทาง `handle_ws` → `SessionAuthority.submit` → `_handle_message_with_agent` → thread → `run_conversation`
8. ปิดคำถามค้างบท 27: `findstr /c:"prompt_turn" ...` ไม่เจอ แล้ว `echo %ERRORLEVEL%` = 1
9. ถอดกล้อง: `docker compose up -d` (ไม่มี -f ไฟล์ที่สอง) ตรวจว่า `.pth` หาย, `del ...trace-stacks.txt`, กลับ repo บทเรียน

## ไฟล์ที่ต้องโชว์ก่อน/หลัง
- `lab31\whereis.py`, `lab31\stacks.py`: แสดงเต็ม
- `lab31\trace\zz_trace_hook.py`: ไฮไลต์ KEYS และบรรทัด `logging.Logger.handle = _handle`
- `lab31\trace\zz_trace.pth`: บรรทัดเดียว `import zz_trace_hook`
- `compose.trace.yaml`: แสดงเต็ม ชี้ bind mount สองไฟล์ไปที่ site-packages แบบ `:ro`

## บรรทัด log ที่ต้องขึ้นจอ (ไฮไลต์คำสำคัญ)
`===== pid=... thread=MainThread logger=gateway.run msg=inbound message: platform=local ...`, `thread=hermes-gateway_1 ... conversation turn`, `response ready: platform=local ...`, `[Local] Sending response`

## การ์ด error ของบทนี้
`trace-stacks.txt` ไม่มี (ลืม `-f compose.trace.yaml` หรือ gateway ยังไม่ Recreate), `no such service` / yaml indent ผิดใน `compose.trace.yaml`, `ls: cannot access ... zz_trace.pth` ตอนข้อ 16 (mount ไม่ติด), chat ค้างหรือ 401 (key ใน .env), ลืมถอดตัวจับ (log ช้าลงและไฟล์โตขึ้นเรื่อย ๆ)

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
- คำสั่งที่ 18 เรียก Claude จริงหนึ่งครั้ง (เสียค่า token เล็กน้อย) ห้ามแสดง `.env`
- ไฟล์ `trace-stacks.txt` มีแค่ path ของโค้ดและข้อความ log 100 ตัวอักษรแรก ไม่มี key

## คำศัพท์ (ช่วงท้าย อย่างน้อย 10 คำ ตามรายการนี้)
launcher, compose override (`-f` หลายไฟล์), ไฟล์ `.pth`, monkeypatch, call stack, JSON-RPC, thread, shim, entry point, gateway, websocket, logger name
แต่ละคำแสดง: คำอังกฤษ, คำอ่านภาษาไทย, ประโยคง่าย 1 ประโยค, ภาพเปรียบเทียบ, ความหมายจริงในบทนี้, ตัวอย่างจริงจากบท (คำสั่งหรือไฟล์), และคู่ที่มักสับสน

## ปิดท้าย
- checklist สิ่งที่ผู้เรียนทำได้หลังจบบท:
  - ไล่ชั้นของคำสั่ง `hermes` ใน container ได้ (shim → launcher → main())
  - อธิบายได้ว่า `hermes chat` ไม่รัน agent เอง แต่ส่ง `prompt.submit` ให้ gateway
  - อ่าน call stack แล้วชี้ได้ว่า `inbound message` / `response ready` มาจากไฟล์ไหน
  - ใส่และถอดไฟล์ compose ซ้อนแบบชั่วคราวได้
- ภาพสุดท้าย: ภาพรวมชั้นจากฉากที่ 2 ซ้อนด้วยตัวละครจากเรื่องเปรียบเทียบ ทุกตัวมีป้ายชื่อจริง
```
