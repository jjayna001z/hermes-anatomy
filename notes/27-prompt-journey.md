# บท 27: สรุป phase 2: 1 prompt เดินทางยังไงจนได้คำตอบ

> Phase 2 · สรุปท้าย phase · [issue #61](https://github.com/jjayna001z/hermes-anatomy/issues/61) · [PR #62](https://github.com/jjayna001z/hermes-anatomy/pull/62) · หน้าเว็บ `site/lessons/27-prompt-journey.html`
> หน้านี้ไม่มีคำสั่งให้รัน ใช้ผลจริงจากบท 23-24 · ทุกโค้ดอ้างที่ commit `a6d60eda` ของ `upstream/hermes-agent`

## คำตอบสั้นที่สุด

คำถามของคุณเดินทาง 9 สถานี ข้ามจาก Windows เข้า container ไปให้ Claude อ่าน ถ้า Claude ขอใช้เครื่องมือ Hermes จะวนไปทำให้ก่อน แล้วจดทุกอย่างลงไดรฟ์ D: ก่อนส่งคำตอบกลับมา

ภาพเปรียบเทียบตลอดบท: **🍜 ร้านอาหาร** คุณคือลูกค้า, Hermes คือร้าน, Claude คือที่ปรึกษาสูตรอาหารทางโทรศัพท์ · ตัวอย่างคือคำถามของบท 24: `Use the terminal tool to run the date command, then tell me the date.`

## 1. ภาพเดียวจบ

```text
┌ Windows (เครื่องคุณ) ─────────────────────────────────────────────┐   ┌ อินเทอร์เน็ต ┐
│ ① คุณ (CMD)                                                       │   │              │
│     │   ┌ Docker Desktop (WSL2) ─────────────────────────────────┐ │   │              │
│     └──▶│ ② docker exec ─ shim                                   │ │   │              │
│         │ ┌ container hermes-learn-hermes-1 ──────────────────┐  │ │   │              │
│         │ │ ③ hermes chat ──▶ ④ gateway ──▶ ⑤ agent loop ◀──┼──┼─┼──▶│ ⑥ Claude     │
│         │ │   (client)        (รับงาน)       │      ▲      │  │ │   │  (วนได้หลาย  │
│ ⑨ คุณ ◀─┼─┼── ws เส้นเดิม ◀──────────────────┤   ⑦ tool    │  │ │   │   รอบ)       │
│  เห็นคำตอบ│ └──────────────────────────────────┼─────────────┘  │ │   └──────────────┘
│         └────────────────────────────────────┼─────────────────┘ │
│  ┌ D:\hermes-learn\hermes-data ↔ /opt/data ─▼──────────────────┐ │
│  │ ⑧ state.db (ความจำ) + logs\agent.log (สมุดเวร)              │ │
│  └─────────────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────────────┘
```

ลำดับ 10 ขั้นในภาพเคลื่อนไหว: 1 คุณพิมพ์คำถาม → 2 Docker พาเข้า container → 3 hermes chat ต่อสายหา gateway → 4 gateway รับงาน → 5 agent loop จัดแฟ้ม → 6 Claude รอบ 1: ขอใช้ tool → 7 tool terminal รัน date → 6 Claude รอบ 2: ตอบจริง → 8 จดลง state.db + agent.log → 9 คำตอบกลับถึงคุณ

## 2. 9 สถานี ทีละสถานี

### สถานี 1: คุณพิมพ์คำถามใน CMD

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| คุณพิมพ์คำสั่งใน CMD ที่ `D:\hermes-learn\hermes-docker` ตอนนี้คำถามยังเป็นแค่ตัวอักษรหนึ่งก้อน (string) ยังไม่มีใครเข้าใจมัน | ลูกค้าเขียนใบสั่งอาหารที่หน้าร้าน |

ของที่ถืออยู่ในมือ (ของจริงจากบท 23-24):
```text
docker compose exec hermes hermes chat -q "Use the terminal tool to run the date command, then tell me the date." --oneshot
```
- **เห็นได้ที่:** ใช้คำถามเดียวกับบท 24 (คำถามที่ต้องใช้ tool) · `-q` = คำถาม, `--oneshot` = ถามครั้งเดียวแล้วจบ
- **โค้ด:** `hermes_cli/_parser.py:239`

### สถานี 2: Docker พาคำสั่งข้ามเข้า container

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| `docker compose exec` ส่งคำสั่งจาก Windows ผ่าน Docker Desktop (WSL2) เข้าไปรันใน container ที่รันอยู่แล้ว · `hermes` ตัวแรกที่เจอคือ shim (ตัวคั่นกลาง) ที่เปลี่ยนจาก root เป็น user `hermes` ก่อน ไฟล์ที่เขียนลง `/opt/data` จะได้เป็นของคนเดียวกับ gateway | ลูกค้าเดินผ่านประตูศูนย์อาหาร (Docker) เข้าร้าน ยามหน้าร้าน (shim) ให้ติดป้ายพนักงานร้านก่อนเข้าไปข้างใน |

ของที่ถืออยู่ในมือ (ของจริงจากบท 23-24):
```text
docker exec → /opt/hermes/bin/hermes (shim)
       → s6-setuidgid hermes → hermes chat -q "..." --oneshot
```
- **เห็นได้ที่:** บท 15 (`exec`) และบท 18 (shim, user `hermes` uid 10000)
- **โค้ด:** `docker/hermes-exec-shim.sh:3` · `docker/hermes-exec-shim.sh:23`

### สถานี 3: hermes chat เป็นแค่ client ที่ส่งต่อ

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| `hermes chat` ไม่ได้คิดคำตอบเอง (โค้ดเขียนไว้บรรทัดแรกว่า never AIAgent) มันขอบัตรผ่าน (ticket) จาก gateway ทาง unix socket `gateway.sock` แล้วเปิด websocket (สายที่เปิดค้างไว้คุยได้สองทาง) สร้างห้องด้วย `session.create` และส่งคำถามด้วย `prompt.submit` | พนักงานรับออเดอร์ไม่ได้ทำอาหาร แค่กดบัตรคิวที่ช่องหลังร้าน แล้วยกหูโทรศัพท์สายตรงเข้าครัวค้างไว้ อ่านใบสั่งให้ครัวฟัง |

ของที่ถืออยู่ในมือ (ของจริงจากบท 23-24):
```text
RPC prompt.submit
  session_id = local-dad6d020…
  input_id   = <uuid ใหม่>
  text       = "Use the terminal tool to run the date command, then tell me the date."
```
- **เห็นได้ที่:** log: `ws accepted peer=127.0.0.1:48438`
- **โค้ด:** `hermes_cli/gateway_chat.py:1` · `hermes_cli/gateway_client.py:288` · `hermes_cli/gateway_client.py:334` · `hermes_cli/gateway_chat.py:246` · `hermes_cli/gateway_chat_view.py:355` · `tui_gateway/ws.py:656`

### สถานี 4: gateway รับงานแล้วส่งให้ agent ของห้องนั้น

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| gateway คือโปรแกรมที่ s6 เปิดค้างไว้ตั้งแต่บูต (บท 21) มันรับ `prompt.submit` ทำความสะอาดข้อความ หา agent ของห้องนั้น แล้วสั่ง `agent.run_conversation()` | ผู้จัดการร้านรับใบสั่ง ดูว่าเป็นโต๊ะไหน หยิบแฟ้มของโต๊ะนั้น แล้วยื่นให้เชฟ |

ของที่ถืออยู่ในมือ (ของจริงจากบท 23-24):
```text
log: inbound message: platform=local user=h:5fb0fde2e4 chat=h:f1ae98e0a5 msg_len=69
```
- **เห็นได้ที่:** log: `inbound message ... msg_len=69` (69 = ความยาวคำถาม เห็นจริงในบท 24) · ในโค้ด `prompt.submit` วิ่งตรงไป `run_conversation()` และจดบรรทัด `tui prompt accepted` (ทางนี้ใช้เมื่อ gateway ไม่มี session authority) · **อัปเดตจากบท 31 (ยืนยันด้วย call stack จริงใน lab):** image v0.23.6 ที่ตั้งแบบบท 20 ส่ง `prompt.submit` เข้า `SessionAuthority` (`tui_gateway/ws.py:406-408`) แล้วไป `GatewayRunner._handle_message_with_agent()` ซึ่งจดบรรทัด `inbound message` (`gateway/run_turn.py:171-172`) ไม่ผ่าน `tui_gateway/prompt_turn.py` ดูเส้นทางเต็มในบท 31
- **โค้ด:** `tui_gateway/methods_prompt.py:856` · `tui_gateway/prompt_turn.py:1181` · `tui_gateway/prompt_turn.py:830` · `tui_gateway/ws.py:408` · `gateway/run_turn.py:172`

### สถานี 5: agent loop จัดแฟ้มส่งให้ Claude

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| `run_conversation()` เริ่มหนึ่ง turn (หนึ่งรอบถาม-ตอบ): ดึงประวัติห้อง (`history=0` เพราะห้องใหม่) ประกอบ system prompt (มี `SOUL.md` เป็นตัวตนข้อแรก) + รายชื่อ tool + ข้อความทั้งหมด แล้วแปลงเป็นรูปแบบของ Anthropic | เชฟจัดแฟ้มให้ที่ปรึกษา: หน้าแรกเป็นกฎของร้าน (system prompt) ต่อด้วยรายการเครื่องมือในครัว และใบสั่งทุกใบของโต๊ะนี้ |

ของที่ถืออยู่ในมือ (ของจริงจากบท 23-24):
```text
POST /v1/messages
{"model": "claude-sonnet-5-5",
 "system": [2 ก้อน],
 "tools": [18 ตัว มี terminal],
 "messages": [{"role": "user", "content": "Use the terminal tool to run the date command, then tell me the date."}],
 "stream": true}
```
- **เห็นได้ที่:** log: `conversation turn: ... history=0 msg='Use the terminal tool to run the dat…'`
- **โค้ด:** `agent/conversation_loop.py:1820` · `agent/turn_context.py:1278` · `agent/system_prompt.py:838` · `agent/prompt_builder.py:1523` · `agent/anthropic_message_convert.py:761` · `agent/anthropic_adapter.py:718`

### สถานี 6: Claude อ่านทั้งแฟ้มแล้วเลือกทาง

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| Claude ไม่มีความจำ ต้องอ่านทั้งแฟ้มใหม่ทุกครั้ง แล้วตอบได้ 2 แบบ: (ก) ข้อความคำตอบ = จบ (ข) `tool_use` = ขอให้ใช้ tool ก่อน · รอบที่ 1 ของคำถามนี้ Claude เลือก (ข) ขอให้รัน `date` · รอบที่ 2 (หลังสถานี 7) แฟ้มมีผลของ tool เพิ่มมา Claude จึงตอบเป็นข้อความ | ที่ปรึกษาทางโทรศัพท์จำอะไรไม่ได้เลย ต้องอ่านแฟ้มทุกหน้าใหม่ทุกครั้ง ตอบได้สองแบบ: "นี่คือสูตร" หรือ "ไปเปิดตู้เย็นดูก่อนว่ามีอะไร" |

ของที่ถืออยู่ในมือ (ของจริงจากบท 23-24):
```text
รอบ 1 ได้กลับมา: {"type": "tool_use", "name": "terminal", "input": {"command": "date"}}
รอบ 2 ได้กลับมา: ข้อความคำตอบ (finish_reason = stop)
```
- **เห็นได้ที่:** log: `API call #1 ... out=30` แล้วต่อมา `API call #2 ... out=42`
- **โค้ด:** `agent/turn_usage.py:280` · `agent/conversation_loop.py:1800`

### สถานี 7: tool terminal ทำงานแล้วรายงานผล

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| agent loop เห็นว่าคำตอบมี `tool_calls` จึงเข้าทาง `run_tool_round` เรียก tool `terminal` ให้รัน `date` ใน container (backend แบบ local) ได้ผลเป็น JSON แล้วต่อท้ายแฟ้มเป็นข้อความ role `tool` จากนั้นวนกลับไปถาม Claude ใหม่ (สถานี 6 รอบที่ 2) | เชฟส่งลูกมือไปเปิดตู้เย็น ลูกมือกลับมารายงานว่า "มีไข่ 3 ฟอง" เชฟแนบรายงานลงแฟ้มแล้วโทรหาที่ปรึกษาอีกรอบ |

ของที่ถืออยู่ในมือ (ของจริงจากบท 23-24):
```text
{"output": "Thu Dec 10 04:15:09 UTC 2026", "exit_code": 0, "error": null}
```
- **เห็นได้ที่:** log: `tool terminal completed (0.16s, 73 chars)` · เวลาเป็น UTC เพราะ `date` รันใน container
- **โค้ด:** `agent/conversation_loop.py:1762` · `agent/tool_executor.py:1134` · `tools/terminal_tool.py:1394`

### สถานี 8: จดลงสมุด: state.db และ agent.log

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| จบ turn (log `Turn ended`) agent loop บันทึกข้อความทั้ง 4 ก้อนของ turn นี้ลง `state.db` ส่วนทุกขั้นที่ผ่านมาถูกเขียนลง `logs/agent.log` ไปเรื่อย ๆ ทั้งสองไฟล์อยู่ใน `/opt/data` ซึ่ง bind mount ออกมาเป็น `D:\hermes-learn\hermes-data` | แคชเชียร์จดทุกอย่างลงสมุดบัญชีของโต๊ะ (state.db) ส่วนกล้องวงจรปิด (agent.log) อัดทุกการเคลื่อนไหวไว้ให้ย้อนดู |

ของที่ถืออยู่ในมือ (ของจริงจากบท 23-24):
```text
state.db › messages ของห้องนี้:
  user       คำถาม
  assistant  (ว่าง มีแต่ tool_calls)
  tool       {"output": "Thu Dec 10 04:15:09 UTC 2026", ...}
  assistant  คำตอบสุดท้าย
```
- **เห็นได้ที่:** log: `Turn ended: reason=text_response(finish_reason=stop) ... api_calls=2/500 ... tool_turns=1` · ส่อง state.db ด้วย `peek_state.py` ของบท 23
- **โค้ด:** `agent/turn_finalizer.py:384` · `agent/turn_finalizer.py:767` · `agent/session_persistence.py:512` · `hermes_state.py:420` · `hermes_logging.py:3`

### สถานี 9: คำตอบเดินทางกลับมาที่ CMD

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| gateway ส่งคำตอบกลับเป็น event `message.complete` ทาง websocket เส้นเดิม `hermes chat` พิมพ์คำตอบลง CMD แล้ววางสาย (`ws closed`) เพราะเป็น `--oneshot` | พนักงานคนเดิมยกจานมาเสิร์ฟทางเดิม แล้ววางหูโทรศัพท์ |

ของที่ถืออยู่ในมือ (ของจริงจากบท 23-24):
```text
log: response ready: ... time=3.9s api_calls=2 response=73 chars
CMD: ข้อความคำตอบของ Claude (73 ตัวอักษร)
```
- **เห็นได้ที่:** ในโค้ด คำตอบส่งกลับเป็น event `message.complete` ทาง websocket · log ที่เห็นในบท 24: `response ready` แล้ว `ws closed ... reason=client_disconnect` · **อัปเดตจากบท 31 (ยืนยันแล้ว):** turn ของ `hermes chat` วิ่งใน `GatewayRunner` จริง จึงจด `response ready` ที่ `gateway/run_turn_persistence.py:163-164` แล้วส่ง `message.complete` ผ่าน `_publish_completion()` (`gateway/session_settlement_recovery.py:95`, `:108`) ส่วน `tui_gateway/prompt_turn.py:1223` เป็นทางสำรองเมื่อไม่มี session authority
- **โค้ด:** `tui_gateway/prompt_turn.py:1223` · `tui_gateway/ws.py:768` · `gateway/run_turn_persistence.py:164` · `gateway/session_settlement_recovery.py:108`

## 3. หัวใจของเรื่อง: วงวน tool

สถานี 5 → 6 → 7 → 5 → 6 เป็นวง agent loop ถาม Claude แล้วดูคำตอบ: มี `tool_calls` → `run_tool_round` (ทำ tool แล้ววนกลับ) ไม่มี → `finish_text_response` (จบ) · วนตราบที่ยังไม่ถึงงบ (`agent/conversation_loop.py:1762`, `:1800`) ใน log คือ `api_calls=2/500`

| | ถามธรรมดา (บท 23) | ถามแบบต้องใช้ tool (บท 24) |
|---|---|---|
| คำถาม | `Say hello and introduce yourself in one short sentence.` | `Use the terminal tool to run the date command, then tell me the date.` |
| เรียก Claude | 1 รอบ | 2 รอบ (รอบแรกได้ `tool_use`) |
| state.db | +2 ข้อความ (user, assistant) | +4 ข้อความ (user, assistant+tool_calls, tool, assistant) |
| log | `api_calls=1/500` | `api_calls=2/500 tool_turns=1` |
| 🍜 | ถามว่า "ร้านเราชื่ออะไร" ตอบได้ทันที | ถามว่า "ทำไข่เจียวได้ไหม" ที่ปรึกษาให้ไปเปิดตู้เย็นดูก่อน |

## 4. หลักฐาน: ตามรอยใน agent.log

ผลจริงจากบท 24 (`D:\hermes-learn\hermes-data\logs\agent.log`, รันใน cloud กับ mock server ตัวเลข `out=` จึงไม่ใช่ของ Claude จริง)

| สถานี | บรรทัด log | ความหมาย |
|---|---|---|
| 3 | `04:15:04 INFO tui_gateway.ws: ws accepted peer=127.0.0.1:48438` | hermes chat ต่อสายเข้า gateway |
| 4 | `04:15:06 INFO gateway.run: inbound message: platform=local ... msg_len=69` | gateway รับงาน |
| 5 | `04:15:09 INFO agent.turn_context: conversation turn: ... history=0 msg='Use the terminal tool to run the dat…'` | agent loop เริ่ม turn (ห้องใหม่ ประวัติ 0) |
| 6 | `04:15:09 INFO agent.conversation_loop: API call #1: model=claude-sonnet-5-5 ... out=30` | Claude รอบ 1 ตอบว่าขอใช้ tool |
| 7 | `04:15:09 INFO agent.tool_executor: tool terminal completed (0.16s, 73 chars)` | ลูกมือรัน date เสร็จ |
| 6 | `04:15:10 INFO agent.conversation_loop: API call #2: model=claude-sonnet-5-5 ... out=42` | Claude รอบ 2 ตอบเป็นข้อความ |
| 8 | `04:15:10 INFO agent.conversation_loop: Turn ended: reason=text_response(finish_reason=stop) ... api_calls=2/500 ... tool_turns=1` | จบ turn แล้วจดลง state.db |
| 9 | `04:15:10 INFO gateway.run: response ready: ... time=3.9s api_calls=2 response=73 chars` | คำตอบพร้อมส่งกลับ |
| 9 | `04:15:11 INFO tui_gateway.ws: ws closed peer=127.0.0.1:48438 reason=client_disconnect ...` | hermes chat วางสาย |

| ไฟล์บน D: | path ใน container | สถานีที่เขียน | เก็บอะไร | เปิดดูยังไง |
|---|---|---|---|---|
| `hermes-data\state.db` | `/opt/data/state.db` | 8 | ห้องและทุกข้อความ = ความจำ | `peek_state.py` (บท 23) |
| `hermes-data\logs\agent.log` | `/opt/data/logs/agent.log` | 3-9 | สมุดเวรทุกขั้น | `hermes logs`, `findstr` (บท 24) |
| `hermes-data\SOUL.md` | `/opt/data/SOUL.md` | อ่านที่ 5 | ตัวตนของ Hermes | `type`, VS Code (บท 21) |
| `hermes-data\config.yaml`, `.env` | `/opt/data/config.yaml`, `/opt/data/.env` | อ่านที่ 5-6 | model, provider, API key | `hermes config get` (บท 22) · ห้ามแชร์ .env |

## 5. phase 2 ทั้ง 7 บท ให้ชิ้นไหนของเส้นทาง

| บท | เรื่อง | ให้อะไร | สถานี |
|---|---|---|---|
| 20 | เขียน compose.yaml และ .env | สร้าง "ร้าน" (container) และสายเชื่อม hermes-data | สถานี 2, 8 |
| 21 | บูตครั้งแรก | s6 เปิด gateway ค้างไว้ และเห็นไฟล์ใน hermes-data ครั้งแรก | สถานี 4, 8 |
| 22 | setup wizard และ API key | ให้เบอร์โทรของที่ปรึกษา (provider + key) | สถานี 6 |
| 23 | คุยครั้งแรก + state.db | เห็นว่า hermes chat เป็นแค่ client และความจำอยู่ใน state.db | สถานี 3, 5, 8 |
| 24 | อ่าน log | เห็นทุกสถานีใน agent.log รวมถึงวง tool | สถานี 3-9 |
| 25 | dashboard 9119 | หน้าต่างอีกบานดูข้อมูลชุดเดียวกัน (ไม่อยู่บนเส้นทาง prompt นี้) | ข้างทาง |
| 26 | อัปเดตและ backup | เปลี่ยนโปรแกรมทั้งร้าน (image) แต่ต้องเก็บสมุดบัญชี (hermes-data) ไว้เอง | ทั้งเส้นทาง |

## 6. จำ 3 ข้อนี้ก็พอ

1. **`hermes chat` เป็นแค่พนักงานรับออเดอร์** ตัวที่คิดและเรียก Claude จริงคือ agent loop ที่อยู่ใน gateway ซึ่ง s6 เปิดค้างไว้ใน container
2. **Claude จำอะไรไม่ได้** ทุกครั้ง Hermes ส่งทั้งแฟ้ม (system prompt + tools + ประวัติจาก `state.db`) ไปใหม่ ความจำจริงอยู่ใน `hermes-data` บนไดรฟ์ D: ของคุณ
3. **ถาม 1 ครั้ง = 1 turn แต่เรียก Claude ได้หลายรอบ** วนตราบที่ Claude ยังขอใช้ tool และยังไม่เกินงบ ออกจากวงเมื่อ Claude ตอบเป็นข้อความ

ต่อไป phase 3 (บท 30-36) จะผ่าทีละสถานีให้ละเอียด

## 7. เช็กความเข้าใจ

- [ ] เล่นภาพเดียวจบจนครบ 10 ขั้น และเล่า 9 สถานีด้วยคำพูดตัวเองได้
- [ ] อธิบายได้ว่าทำไมถาม 1 ครั้งแต่ log มี API call 2 ครั้ง
- [ ] จับคู่บรรทัดใน agent.log กับสถานีบนแผนที่ได้
- [ ] บอกได้ว่า state.db และ agent.log อยู่ที่ไหนทั้งบน D: และใน container

### Quiz

1. ใครเป็นคนเรียก Claude จริง ๆ
   - ◻️ `hermes chat` ใน CMD
   - ◻️ Docker Desktop
   - ✅ agent loop ที่อยู่ใน gateway
   - ◻️ VS Code
   - เฉลย: สถานี 3-5 · `hermes_cli/gateway_chat.py:1` เขียนว่า never AIAgent: client แค่ส่ง `prompt.submit` ให้ gateway

2. ถามครั้งเดียวด้วยคำถามที่ต้องใช้ tool ทำไม log มี `API call #1` และ `#2`
   - ◻️ Hermes ส่งซ้ำเพราะ error
   - ✅ รอบแรก Claude ขอใช้ tool, รอบสองได้ผล tool แล้วจึงตอบ
   - ◻️ ใช้ model สองตัว
   - ◻️ Docker restart ระหว่างทาง
   - เฉลย: หัวข้อ 4 · `agent/conversation_loop.py:1800` เลือก `run_tool_round` ถ้ามี `tool_calls`

3. ถ้าถามต่อในห้องเดิม Claude รู้คำถามเก่าได้ยังไง
   - ◻️ Claude จำเอง
   - ✅ Hermes อ่านประวัติจาก state.db แล้วส่งไปใหม่ทั้งหมด
   - ◻️ อ่านจาก agent.log
   - ◻️ เก็บใน container อย่างเดียว
   - เฉลย: สถานี 5 และ 8 · model ไม่มีความจำ (บท 23) ความจำคือแถวใน state.db

4. ไฟล์ไหนบน D: ที่ใช้ตามรอยว่า prompt ผ่านสถานีไหนบ้างตามลำดับเวลา
   - ✅ `hermes-data\logs\agent.log`
   - ◻️ `hermes-docker\compose.yaml`
   - ◻️ `hermes-data\SOUL.md`
   - ◻️ `hermes-docker\.env`
   - เฉลย: หัวข้อ 5 · บรรทัด `ws accepted` → ... → `ws closed`

## ขั้นตอน GitHub ท้ายบท

เหมือนทุกบท (บท 09): `gh pr view <เลข>` → `gh pr checkout <เลข>` → เปิดเว็บใน Docker ที่ http://127.0.0.1:8080/lessons/27-prompt-journey.html → `gh pr merge <เลข>` → `git switch main` → `git pull` → `git submodule update --init` → ติด tag `lesson-27`

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 8. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| agent loop (`run_conversation()`) | ส่วนที่คิดงานจริงของ Hermes อยู่ใน gateway: ส่งแฟ้มให้ model ดูคำตอบ ถ้า model ขอใช้ tool ก็ทำให้แล้ววนกลับไปถามใหม่ จนกว่า model จะตอบเป็นข้อความหรือหมดงบจำนวนรอบ | เหมือนเชฟหัวหน้าที่คอยโทรถามที่ปรึกษา ส่งลูกมือไปทำตามที่ที่ปรึกษาบอก แล้วโทรกลับไปรายงานจนได้สูตรสุดท้าย |
| system prompt | ข้อความกฎและตัวตนที่ Hermes แนบไปหน้าแรกของทุกคำขอถึง model ประกอบจาก `SOUL.md`, config และคำอธิบายเครื่องมือ ผู้ใช้ไม่ได้พิมพ์เอง | เหมือนหน้าแรกของแฟ้มที่เขียนว่า "ร้านเราเป็นใคร มีกฎอะไร" ที่ปรึกษาต้องอ่านก่อนอ่านใบสั่ง |
| turn (หนึ่งรอบถาม-ตอบ) | ช่วงตั้งแต่ผู้ใช้ส่งคำถามหนึ่งข้อจนได้คำตอบสุดท้าย ใน log เริ่มที่ `conversation turn` จบที่ `Turn ended` หนึ่ง turn อาจเรียก model หลายครั้ง (`api_calls=2`) ถ้ามีการใช้ tool | เหมือนหนึ่งออเดอร์ของลูกค้า ตั้งแต่สั่งจนได้จาน ระหว่างนั้นครัวอาจโทรถามที่ปรึกษาหลายสาย |
| websocket | การเชื่อมต่อแบบเปิดค้างไว้ที่ส่งข้อความได้ทั้งสองทาง `hermes chat` ใช้ต่อกับ gateway เพื่อส่ง `prompt.submit` และรับคำตอบที่ไหลกลับมาทีละชิ้น ใน log คือ `ws accepted` และ `ws closed` | เหมือนยกหูโทรศัพท์สายตรงเข้าครัวค้างไว้ พูดและฟังได้ตลอด ไม่ต้องโทรใหม่ทุกประโยค |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [shim (hermes-exec-shim.sh)](15-exec-inspect.md) (บท 15) · [gateway](21-first-boot.md) (บท 21) · [SOUL.md](21-first-boot.md) (บท 21) · [unix socket (gateway.sock)](21-first-boot.md) (บท 21) · [SQLite / state.db](21-first-boot.md) (บท 21) · [session (ห้องสนทนา)](23-first-chat.md) (บท 23) · [client กับ gateway](23-first-chat.md) (บท 23) · [model ไม่มีความจำ (ส่งประวัติทุกครั้ง)](23-first-chat.md) (บท 23) · [tool call (tool_use / tool_result)](24-read-logs.md) (บท 24) · [log (ไฟล์บันทึกการทำงาน)](24-read-logs.md) (บท 24)
<!-- glossary:end -->
