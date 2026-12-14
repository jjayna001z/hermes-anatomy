# บท 32: รูปแบบ message JSON

- Phase 3: Agent core · anatomy: `agent-loop`, `providers`, `sessions` · shell: [CMD] (บางคำสั่งรันใน container ผ่าน `docker compose exec`)
- issue #69 · PR #71 · หน้าเว็บ `site/lessons/32-message-json.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-14) กับ image v0.23.6 · **cloud ไม่มี API key จริง** จึงชี้ Hermes ไปที่ mock server: รูปแบบ JSON เป็นของจริง แต่ข้อความคำตอบเป็นของ mock · **ขั้นที่ 8 เรียก Claude จริง 2 ครั้ง**
> **ไฟล์ที่สร้างเอง:** `hermes-docker\compose.dump.yaml`, `hermes-docker\lab32\wire.py`, `lab32\rows.py`, `lab32\convert.py`
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** คำถามหนึ่งข้อถูกจดเป็น message **แบบของร้าน** (รูปแบบ OpenAI) ตลอดเวลา ทุกครั้งที่จะโทรหา Claude ตัวแปลงขาไปจะแปลงทั้งแฟ้มเป็น **แบบของ Anthropic** (content blocks) และพอ Claude ตอบกลับ ตัวแปลงขากลับก็แปลงกลับเป็นแบบของร้านก่อนจดลง `state.db` · คำถามที่ใช้ tool = แปลงไป-กลับ 2 รอบ

เส้นทางย่อ: คุณ → agent loop (แบบร้าน) → แปลงขาไป → Claude → แปลงขากลับ ⇄ tool terminal → state.db → คุณ

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** ร้านจดใบสั่งในแบบฟอร์มของร้านเอง ส่วนที่ปรึกษา (Claude) รับเฉพาะแบบฟอร์มของบริษัทเขา จึงต้องมีพนักงานกรอกแบบฟอร์มใหม่ทุกครั้งที่โทรออก และแปลกลับทุกครั้งที่วางสาย

1. **สถานี 1 · คุณพิมพ์คำถาม:** คำถามเป็นตัวอักษรก้อนเดียวบน Windows · *ร้านอาหาร:* ลูกค้าเขียนใบสั่ง
2. **สถานี 2 · agent loop จดเป็นแบบของร้าน:** ทุกข้อความในแฟ้มเป็น dict แบบ OpenAI: role + content · *ร้านอาหาร:* ร้านจดใบสั่งลงแบบฟอร์มของร้าน
3. **สถานี 3 · แปลงขาไป (รอบ 1):** convert_messages_to_anthropic() + build_anthropic_kwargs(): system แยกออกมา, tools 18 ตัว, ข้อความท้ายติด cache_control · *ร้านอาหาร:* พนักงานกรอกแบบฟอร์มของบริษัทที่ปรึกษา
4. **สถานี 4 · ถ่ายสำเนาคำขอ:** เฉพาะตอนเปิด HERMES_DUMP_REQUESTS=1: เขียน body ทั้งก้อนลง /opt/data/sessions ก่อนส่ง · *ร้านอาหาร:* ถ่ายเอกสารแบบฟอร์มเก็บไว้ก่อนโทรออก
5. **สถานี 5 · Claude รอบ 1: ขอใช้ tool:** ตอบกลับเป็น content blocks: text + tool_use, stop_reason = tool_use · *ร้านอาหาร:* ที่ปรึกษาตอบในแบบฟอร์มของเขา: "ไปเปิดตู้เย็นก่อน"
6. **สถานี 6 · แปลงขากลับ (รอบ 1):** normalize_response(): block tool_use → tool_calls (arguments เป็น string JSON), stop_reason tool_use → finish_reason tool_calls · *ร้านอาหาร:* พนักงานแปลคำตอบกลับเป็นแบบฟอร์มของร้าน
7. **สถานี 7 · tool terminal รัน date -u:** ผลกลายเป็น message role tool ที่จับคู่ด้วย tool_call_id · *ร้านอาหาร:* ลูกมือไปเปิดตู้เย็น แล้วแนบรายงานพร้อมเลขใบสั่ง
8. **สถานี 3 · แปลงขาไป (รอบ 2):** ทั้งแฟ้มถูกแปลงใหม่หมด: role tool กลายเป็น block tool_result ใน message role user · *ร้านอาหาร:* กรอกแบบฟอร์มใหม่ทั้งแฟ้ม รายงานลูกมือใส่ช่องของลูกค้า
9. **สถานี 5 · Claude รอบ 2: ตอบจริง:** ตอบเป็น text ล้วน stop_reason = end_turn · *ร้านอาหาร:* ที่ปรึกษาบอกสูตรสุดท้าย
10. **สถานี 6 · แปลงขากลับ (รอบ 2):** end_turn → finish_reason stop = ออกจากวง · *ร้านอาหาร:* แปลกลับ แล้วรู้ว่าจบงาน
11. **สถานี 8 · จดลง state.db:** 4 แถวของ turn นี้ จดแบบของร้าน (ไม่ใช่แบบ Anthropic) · *ร้านอาหาร:* สมุดบัญชีของร้านใช้แบบฟอร์มของร้านเสมอ
12. **สถานี 9 · คำตอบกลับถึงคุณ:** hermes chat พิมพ์คำตอบลง CMD · *ร้านอาหาร:* ยกจานมาเสิร์ฟ

### สถานีทีละสถานี

1. **คุณพิมพ์คำถามใน CMD**
   - โปรแกรมทำอะไร: คำสั่งเดิมของบท 23 แต่ถามให้ใช้ tool เพื่อให้เห็น message ครบ 4 role · ตอนนี้ยังเป็นแค่ string
   - 🍜 ในร้านอาหาร: ลูกค้าเขียนใบสั่งอาหารด้วยลายมือตัวเอง
   - เห็นได้ที่: Hands-on ขั้นที่ 8 · โค้ด: `hermes_cli/_parser.py:239`
   - ของที่ถืออยู่ในมือ:

   ```text
   docker compose exec hermes hermes chat -q "What is today's date in UTC? Run date -u with the terminal tool, then answer in one line."
   ```
2. **agent loop ถือ messages แบบของร้าน (OpenAI)**
   - โปรแกรมทำอะไร: agent loop เก็บแฟ้มเป็น list ของ dict รูปแบบ OpenAI: `role` (user/assistant/tool) + `content` และ `tool_calls` เมื่อ model ขอใช้ tool · แบบนี้แบบเดียวที่ทุกส่วนข้างในเห็น (memory, session, plugin ส่วนใหญ่)
   - 🍜 ในร้านอาหาร: ร้านมีแบบฟอร์มใบสั่งของตัวเองแบบเดียว ทุกแผนกอ่านแบบนี้
   - เห็นได้ที่: ผล rows.py ขั้นที่ 13 · โค้ด: `agent/chat_completion_helpers.py:1611`
   - ของที่ถืออยู่ในมือ:

   ```text
   [{"role": "user", "content": "What is today's date in UTC? Run date -u with the terminal tool, then answer in one line."}]
   ```
3. **ตัวแปลงขาไป: แบบร้าน → content blocks ของ Anthropic**
   - โปรแกรมทำอะไร: `build_request_payload()` ใส่ `cache_control` ก่อน แล้ว `build_anthropic_kwargs()` เรียก `convert_messages_to_anthropic()`: system ถูกแยกเป็นช่องของตัวเอง, assistant ที่มี `tool_calls` → block `tool_use`, role `tool` → block `tool_result` ใน message role user · **ทำใหม่ทั้งแฟ้มทุกรอบ**
   - 🍜 ในร้านอาหาร: พนักงานคัดลอกใบสั่งทุกใบลงแบบฟอร์มของบริษัทที่ปรึกษาใหม่ทุกครั้งที่จะโทร
   - เห็นได้ที่: ผล wire.py ขั้นที่ 11 และ convert.py ขั้นที่ 15 · โค้ด: `agent/turn_api_request.py:115` · `agent/anthropic_adapter.py:718` · `agent/anthropic_message_convert.py:761`
   - ของที่ถืออยู่ในมือ:

   ```text
   keys: model, messages, max_tokens, system, tools, tool_choice, thinking, output_config
   system: 2 block · tools: 18 ตัว (name, description, input_schema)
   ```
4. **สำเนาคำขอลงไฟล์ dump (เฉพาะตอนเปิดสวิตช์)**
   - โปรแกรมทำอะไร: `build_api_request()` เห็น `HERMES_DUMP_REQUESTS=1` (จาก `compose.dump.yaml`) จึงเขียนคำขอทั้งก้อนลง `/opt/data/sessions/` = `hermes-data\sessions` บน D: · key ใน header ถูกปิดตรงกลาง
   - 🍜 ในร้านอาหาร: ถ่ายเอกสารแบบฟอร์มเก็บเข้าแฟ้มก่อนโทร (บัตรสมาชิกถูกปิดเลขไว้)
   - เห็นได้ที่: Hands-on ขั้นที่ 9 (dir) · ลบทิ้งในขั้นที่ 19 · โค้ด: `agent/turn_api_request.py:212-213` · `agent/agent_runtime_helpers.py:1069`
   - ของที่ถืออยู่ในมือ:

   ```text
   request_dump_local-af89cd7b3ef8c24ab0a736fed07f2726235e9a19cc1b3578b43891e903d086ac_20261214_030227_335350.json
   ```
5. **Claude อ่านแล้วตอบเป็น content blocks**
   - โปรแกรมทำอะไร: Claude ได้ทั้งแฟ้มในแบบของ Anthropic และตอบเป็น list ของ block · รอบ 1: `text` + `tool_use` (`stop_reason: tool_use`) · รอบ 2: `text` ล้วน (`end_turn`)
   - 🍜 ในร้านอาหาร: ที่ปรึกษาตอบกลับในแบบฟอร์มของบริษัทเขา
   - เห็นได้ที่: ใน cloud มาจาก mock server รูปแบบเดียวกับของจริง · โค้ด: `agent/transports/anthropic.py:42-44`
   - ของที่ถืออยู่ในมือ:

   ```text
   รอบ 1: {"type": "tool_use", "id": "toolu_01Mock82d899e7", "name": "terminal", "input": {"command": "date -u"}}
   รอบ 2: {"type": "text", "text": "Today in UTC is ... (mock reply)."}
   ```
6. **ตัวแปลงขากลับ: content blocks → แบบร้าน**
   - โปรแกรมทำอะไร: `normalize_response()` รวม block text เป็น `content`, เปลี่ยน `tool_use` เป็น `tool_calls` ที่ `arguments` เป็น **string** JSON (ไม่ใช่ object) และแปลง `stop_reason` เป็น `finish_reason`
   - 🍜 ในร้านอาหาร: พนักงานแปลคำตอบกลับเป็นแบบฟอร์มของร้าน ก่อนส่งให้เชฟ
   - เห็นได้ที่: แถว 14 และ 16 ในผล rows.py ขั้นที่ 13 · โค้ด: `agent/transports/anthropic.py:71` · `agent/chat_completion_helpers.py:1583`
   - ของที่ถืออยู่ในมือ:

   ```text
   "tool_calls": [{"id": "toolu_01Mock82d899e7", "type": "function",
     "function": {"name": "terminal", "arguments": "{\"command\": \"date -u\"}"}}]
   finish_reason: tool_calls (รอบ 2 = stop)
   ```
7. **tool terminal รันแล้วได้ message role tool**
   - โปรแกรมทำอะไร: ผลของ tool ถูกห่อเป็น message `role: tool` พร้อม `tool_call_id` ที่ตรงกับ id ของ `tool_calls` แล้ววนกลับไปสถานี 3 (แปลงทั้งแฟ้มใหม่ ซึ่ง role tool กลายเป็น `tool_result`)
   - 🍜 ในร้านอาหาร: ลูกมือแนบรายงานพร้อมเลขใบสั่งเดิม เพื่อให้รู้ว่าตอบใบไหน
   - เห็นได้ที่: แถว 15 ในผล rows.py ขั้นที่ 13 · โค้ด: `agent/tool_dispatch_helpers.py:436` · `agent/anthropic_message_convert.py:465`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"role": "tool", "tool_call_id": "toolu_01Mock82d899e7", "content": "{\"output\": \"Mon Dec 14 03:02:27 UTC 2026\", \"exit_code\": 0, \"error\": null}"}
   ```
8. **จดลง state.db แบบของร้าน**
   - โปรแกรมทำอะไร: ทุก message ของ turn ถูกจดเป็นแถวในตาราง `messages` ของ `hermes-data\state.db` แบบ OpenAI · แบบ Anthropic ไม่เคยถูกจด (เห็นได้เฉพาะใน dump)
   - 🍜 ในร้านอาหาร: สมุดบัญชีของร้านจดด้วยแบบฟอร์มของร้านเสมอ ไม่ว่าโทรหาที่ปรึกษาบริษัทไหน
   - เห็นได้ที่: ผล rows.py ขั้นที่ 13 · โค้ด: `hermes_state.py:420` · `persistence/sqlite/_schema_ddl.py:210`
   - ของที่ถืออยู่ในมือ:

   ```text
   row 13 user · row 14 assistant (tool_calls, finish_reason=tool_calls)
   row 15 tool (tool_call_id) · row 16 assistant (finish_reason=stop)
   ```
9. **คำตอบกลับถึงคุณ**
   - โปรแกรมทำอะไร: hermes chat พิมพ์ข้อความคำตอบและสรุป `Messages: 4 (1 user, 2 tool calls)` · หนึ่งคำถามที่ใช้ tool = เรียก model 2 ครั้ง และแต่ละครั้งส่งประวัติทั้งหมด
   - 🍜 ในร้านอาหาร: ยกจานมาเสิร์ฟ: ลูกค้าเห็นแค่จาน ไม่เห็นแบบฟอร์มสองแบบข้างหลัง
   - เห็นได้ที่: Hands-on ขั้นที่ 8 · โค้ด: `agent/conversation_loop.py:1820`
   - ของที่ถืออยู่ในมือ:

   ```text
   💻 $ date -u
   ☤ Hermes
   Today in UTC is the date printed by the terminal (mock reply).
   Messages:       4 (1 user, 2 tool calls)
   ```

## 1. เป้าหมาย

- แยกรูปแบบ message ภายใน (OpenAI: role/content/tool_calls/role tool) กับรูปแบบที่ส่ง Anthropic (content blocks) ได้
- รู้ว่าแปลงที่ไหน: `convert_messages_to_anthropic()` (ขาไป) และ `normalize_response()` (ขากลับ)
- อ่านคำขอจริงด้วยสวิตช์ `HERMES_DUMP_REQUESTS` และอ่านแถวใน `state.db` ด้วยสคริปต์ของตัวเอง
- เข้าใจว่าทำไมหนึ่งคำถามที่ใช้ tool = เรียก model 2 ครั้ง และแต่ละครั้งส่งประวัติทั้งหมด

## 1.1 ความรู้ที่ต้องมีก่อน

บท 23 (`hermes chat`, state.db) · บท 24 (log ของ agent loop) · บท 27 (วงวน tool) · บท 30 (`python3 - < ไฟล์`) · บท 31 (compose override, agent loop รันใน gateway)


## 2. เข้าใจก่อนลงมือ
### 2.1 สองรูปแบบของ message

|  | แบบภายใน (agent loop + state.db) | แบบที่ส่ง (Anthropic Messages API) |
|---|---|---|
| หน้าตา | รูปแบบ OpenAI Chat Completions: `{"role", "content", ...}` | `{"role", "content": [block, ...]}` หรือ content เป็นข้อความล้วน |
| role ที่มี | `system`, `user`, `assistant`, `tool` | `user`, `assistant` เท่านั้น (system แยกเป็น parameter `system`) |
| model ขอใช้ tool | assistant มี `tool_calls: [{"id", "type": "function", "function": {"name", "arguments": "<ข้อความ JSON>"}}]` | assistant มี block `{"type": "tool_use", "id", "name", "input": {object}}` |
| ผลของ tool | message แยก `{"role": "tool", "tool_call_id", "content"}` | block `{"type": "tool_result", "tool_use_id", "content"}` ใน message ของ **user** |
| ทำไมจบ | `finish_reason`: `stop`, `tool_calls`, `length` | `stop_reason`: `end_turn`, `tool_use`, `max_tokens` |
| แปลงไป | แบบภายใน → แบบที่ส่ง | `convert_messages_to_anthropic()` `agent/anthropic_message_convert.py:761` (เรียกจาก `build_anthropic_kwargs()` `agent/anthropic_adapter.py:734`) |
| แปลงกลับ | แบบที่ส่ง → แบบภายใน | `AnthropicTransport.normalize_response()` `agent/transports/anthropic.py:71` + `_STOP_REASON_MAP` `:42-44` → `build_assistant_message()` `agent/chat_completion_helpers.py:1611` |

**ทำไมเก็บแบบ OpenAI:** Hermes คุยได้หลาย provider แต่ละตัวมี transport ของตัวเองใน `agent/transports/` (`anthropic.py`, `chat_completions.py`, `bedrock.py`, `codex.py`) และ docstring ของ `AnthropicTransport.convert_messages` เขียนตรง ๆ ว่า "Convert OpenAI messages to an Anthropic (system, messages) tuple" · ประวัติจึงมีรูปแบบกลางแบบเดียว เปลี่ยน provider กลางทางได้โดยไม่ต้องแปลง state.db (provider อยู่บท 33)
### 2.2 ทางเดินของ message ใน turn ที่ใช้ tool
```text
AIAgent.run_conversation()                     agent/conversation_loop.py:1820  (บท 31)
│ messages = [{"role": "user", "content": "What is today's date ..."}]
├ build_api_request()                          agent/turn_api_request.py:186
│ ├ build_request_payload()                    agent/turn_api_request.py:115
│ │ ├ apply_anthropic_cache_control()          agent/prompt_caching.py:503  (+cache_control ในสำเนาของคำขอ)
│ │ └ build_anthropic_kwargs()                 agent/anthropic_adapter.py:718
│ │   ├ convert_messages_to_anthropic()        agent/anthropic_message_convert.py:761
│ │   ├ convert_tools_to_anthropic()           agent/anthropic_message_convert.py:144
│ │   └ kwargs = {"model", "messages", "max_tokens"} + system, tools, thinking  :747
│ └ ★ HERMES_DUMP_REQUESTS → request_dump_*.json  agent/turn_api_request.py:212-213
├ Anthropic SDK → POST /v1/messages (stream)   คำตอบ: text + tool_use, stop_reason=tool_use
├ normalize_response()                         agent/transports/anthropic.py:71
├ build_assistant_message()                    agent/chat_completion_helpers.py:1611
│   tool_calls[i] = {"id", "call_id", "response_item_id", "type", "function"}  :1583
├ รัน tool terminal → make_tool_result_message()  agent/tool_dispatch_helpers.py:436
│   {"role": "tool", "name", "tool_name", "content", "tool_call_id"}
├ วนรอบ 2: แปลงประวัติทั้งหมดใหม่ → POST /v1/messages → end_turn → finish_reason "stop"
└ บันทึกทุก message → append_message()          hermes_state.py:420 → ตาราง messages
```
### 2.3 ไฟล์ request dump คืออะไร (และไม่ใช่อะไร)
`dump_api_request_debug()` (`agent/agent_runtime_helpers.py:1069`) เขียน `{"timestamp", "session_id", "reason", "request": {"method", "url", "headers", "body"}}` · `body` = `api_kwargs` ตัวจริงที่จะส่งให้ SDK · `reason` = `preflight` เมื่อเปิดสวิตช์ (Hermes ยังเขียนไฟล์นี้เองเมื่อ API ตอบ error ด้วย reason อื่น: `agent/turn_recovery.py:1052`)
**3 จุดที่ dump ไม่ตรงกับสิ่งที่วิ่งบนสายจริง** (เทียบกับ log ของ mock server ใน cloud): (1) url ไม่มี `/v1` เพราะ dump ต่อ `base_url` + `/messages` เอง (`:1090`) แต่ SDK ส่งไป `/v1/messages` · (2) header ใน dump เขียน `Authorization: Bearer ...` เสมอ (`:1092`) แต่ key แบบ `sk-ant-api…` ถูกส่งจริงเป็น `x-api-key` (บท 33) · (3) ไม่มี `"stream": true` เพราะ SDK เติมเอง · **docs ขัดกับโค้ด:** `website/docs/reference/environment-variables.md:142` บอกว่า dump ลง "log files" แต่โค้ดเขียนที่ `sessions/` (`agent/agent_init.py:1051`) ถือโค้ดเป็นหลัก
### 2.4 ของที่ถูกเติมระหว่างทาง
`cache_control: {"type": "ephemeral"}` = จุดคั่นให้ Anthropic จำ prefix ไว้ (prompt caching) Hermes ใส่สูงสุด 4 จุด: system 2 จุด + message ท้าย ๆ (docstring `agent/prompt_caching.py:1-5`) จึงเห็น `+cache` ใน message ล่าสุดของแต่ละคำขอ · `thinking` / `output_config` มาจาก reasoning config · ถ้า Claude คิดก่อนตอบ block `thinking` ที่มีลายเซ็น (signature) จะถูกเก็บใน `reasoning_details` แล้วส่งกลับไปตามลำดับเดิมในรอบถัดไป


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/32-message-json.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b32`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **AIAgent agent loop (thread hermes-gateway_1) → convert_messages_to_anthropic()** (messages แบบภายใน (OpenAI) → ตัวแปลง): agent loop ถือประวัติเป็น list ของ dict แบบ OpenAI (role + content) ตลอดเวลา · *เปรียบเทียบ:* สมุดของเชฟ
   - ▶ ข้อมูลเข้า:
      ```text
      history + ข้อความใหม่ (OpenAI)
      ```
   - ◀ ข้อมูลออก:
      ```text
      list ที่จะแปลง
      ```
2. **convert_messages_to_anthropic() → build_anthropic_kwargs()** (ได้ (system, messages แบบ Anthropic)): system แยกออก · assistant → block · tool → tool_result ใน user
   - ▶ ข้อมูลเข้า:
      ```text
      [user]
      ```
   - ◀ ข้อมูลออก:
      ```text
      (system=None, [user])
      ```
3. **build_anthropic_kwargs() → hermes-data\sessions\request_dump_*.json** (ประกอบคำขอ + dump (ถ้าเปิดสวิตช์)): `agent/anthropic_adapter.py:747` kwargs · tools → `convert_tools_to_anthropic()` `:144` · `agent/turn_api_request.py:212`
   - ▶ ข้อมูลเข้า:
      ```text
      messages + system + tools
      ```
   - ◀ ข้อมูลออก:
      ```text
      api_kwargs + request_dump_*.json
      ```
4. **build_anthropic_kwargs() → Anthropic SDK (client.messages.stream)** (ส่งให้ SDK): SDK เติม `stream: true`, header และ path `/v1/messages`
   - ▶ ข้อมูลเข้า:
      ```text
      api_kwargs
      ```
   - ◀ ข้อมูลออก:
      ```text
      HTTP request
      ```
5. **Anthropic SDK (client.messages.stream) → Anthropic API (/v1/messages)** (HTTP POST): เห็นจาก mock server ใน cloud
   - ▶ ข้อมูลเข้า:
      ```text
      HTTP request
      ```
   - ◀ ข้อมูลออก:
      ```text
      HTTP response (stream)
      ```
6. **Anthropic API (/v1/messages) → AnthropicTransport.normalize_response()** (content blocks + stop_reason): Anthropic API (/v1/messages) → AnthropicTransport.normalize_response()
   - ▶ ข้อมูลเข้า:
      ```text
      content blocks
      ```
   - ◀ ข้อมูลออก:
      ```text
      NormalizedResponse
      ```
7. **AnthropicTransport.normalize_response() → AIAgent agent loop (thread hermes-gateway_1)** (แปลงกลับเป็นแบบภายใน): ขากลับก็ต้องแปลง: block tool_use กลายเป็น tool_calls ที่ arguments เป็นข้อความ JSON และ tool_use กลายเป็น tool_calls · *เปรียบเทียบ:* ล่ามขากลับ
   - ▶ ข้อมูลเข้า:
      ```text
      NormalizedResponse
      ```
   - ◀ ข้อมูลออก:
      ```text
      assistant dict (tool_calls)
      ```
8. **AIAgent agent loop (thread hermes-gateway_1) → tool terminal (date -u)** (รัน tool ตาม tool_calls): บท 37 จะลงลึก
   - ▶ ข้อมูลเข้า:
      ```text
      tool_calls[0]
      ```
   - ◀ ข้อมูลออก:
      ```text
      ผลของ date -u
      ```
9. **tool terminal (date -u) → AIAgent agent loop (thread hermes-gateway_1)** (ผลกลายเป็น message role tool): `make_tool_result_message()` `agent/tool_dispatch_helpers.py:436`
   - ▶ ข้อมูลเข้า:
      ```text
      ผล
      ```
   - ◀ ข้อมูลออก:
      ```text
      dict role tool
      ```
10. **AIAgent agent loop (thread hermes-gateway_1) → Anthropic API (/v1/messages)** (รอบ 2: ส่งประวัติทั้งหมดอีกครั้ง): แปลงด้วยตัวแปลงเดิม
   - ▶ ข้อมูลเข้า:
      ```text
      [user, assistant, tool]
      ```
   - ◀ ข้อมูลออก:
      ```text
      [user, assistant, user]
      ```
11. **Anthropic API (/v1/messages) → AIAgent agent loop (thread hermes-gateway_1)** (คำตอบสุดท้าย end_turn → stop): Anthropic API (/v1/messages) → AIAgent agent loop (thread hermes-gateway_1)
   - ▶ ข้อมูลเข้า:
      ```text
      content end_turn
      ```
   - ◀ ข้อมูลออก:
      ```text
      assistant dict finish_reason stop
      ```
12. **AIAgent agent loop (thread hermes-gateway_1) → hermes-data\state.db ↔ /opt/data/state.db** (บันทึกทุก message เป็นแถว): `append_message()` `hermes_state.py:420` · ตาราง `persistence/sqlite/_schema_ddl.py:210`
   - ▶ ข้อมูลเข้า:
      ```text
      4 message dict
      ```
   - ◀ ข้อมูลออก:
      ```text
      4 แถวใน state.db
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `role` | string | ภายใน: `user` / `assistant` / `tool` (system ไม่ลง state.db) · ที่ส่ง: `user` / `assistant` | agent loop | ตัวแปลง, rows.py | `/opt/data/state.db` คอลัมน์ `role` | `hermes-data\state.db` |
| `content` | string หรือ list ของ block | ข้อความ · ใน state.db เป็นข้อความ · ที่ส่งอาจเป็น list ของ block | agent loop | ตัวแปลง | คอลัมน์ `content` | `hermes-data\state.db` |
| `tool_calls` | list (เก็บเป็นข้อความ JSON) | `id`, `call_id`, `response_item_id`, `type: function`, `function.name`, `function.arguments` (ข้อความ JSON) | `_assistant_tool_call_dict()` `agent/chat_completion_helpers.py:1562` | ตัวแปลง → `tool_use` | คอลัมน์ `tool_calls` | `hermes-data\state.db` |
| `tool_call_id` / `tool_name` | string | แถว role tool ชี้กลับไปที่ `tool_calls[].id` · ที่ส่งกลายเป็น `tool_use_id` | `make_tool_result_message()` `agent/tool_dispatch_helpers.py:436` | ตัวแปลง → `tool_result` | คอลัมน์ `tool_call_id`, `tool_name` | `hermes-data\state.db` |
| `finish_reason` | string | `stop` / `tool_calls` / `length` (แปลงจาก `stop_reason` ของ Anthropic) | `agent/transports/anthropic.py:42-44` | agent loop (วนต่อหรือจบ) | คอลัมน์ `finish_reason` | `hermes-data\state.db` |
| block `tool_use` | object | `id`, `name`, `input` (object ไม่ใช่ข้อความ) | `_tool_use_block()` `agent/anthropic_message_convert.py:120` | Anthropic API | body ของ dump | `hermes-data\sessions\request_dump_*.json` |
| block `tool_result` | object | `tool_use_id`, `content` ใน message ของ user | `agent/anthropic_message_convert.py:465` | Anthropic API | body ของ dump | `hermes-data\sessions\request_dump_*.json` |
| `tools[]` (ที่ส่ง) | list | `name`, `description`, `input_schema` (ภายในเป็น `{"type": "function", "function": {name, description, parameters}}`) | `convert_tools_to_anthropic()` `agent/anthropic_message_convert.py:144` | Anthropic API | body ของ dump | `hermes-data\sessions\request_dump_*.json` |
| request dump | JSON | `timestamp`, `session_id`, `reason`, `request.method/url/headers/body` (key ถูกปิด) | `dump_api_request_debug()` `agent/agent_runtime_helpers.py:1069` | wire.py | `/opt/data/sessions/` | `hermes-data\sessions\` (ลบขั้นที่ 19) |
| `compose.dump.yaml` | YAML (compose override) | `HERMES_DUMP_REQUESTS: "1"` | คุณ | docker compose (`-f`) | - | `hermes-docker\compose.dump.yaml` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `agent/turn_api_request.py:115`, `:186`, `:212-213`, `utils/env.py:20`
- `agent/anthropic_adapter.py:718`, `:734`, `:747`
- `agent/anthropic_message_convert.py:761`, `:398`, `:465`, `:481`, `:542`, `:144`
- `agent/prompt_caching.py:1-5`, `:503`
- `agent/agent_runtime_helpers.py:1069`, `:1090`, `:1092`, `:1104`, `agent/agent_init.py:1051`
- `agent/transports/anthropic.py:42-44`, `:71`, `agent/chat_completion_helpers.py:1583`, `:1611`, `agent/tool_dispatch_helpers.py:436`
- `hermes_state.py:420`, `:461`, `persistence/sqlite/_schema_ddl.py:210`, `persistence/conversation/messages.py:638`
- docs `website/docs/reference/environment-variables.md:142` (ขัดกับโค้ดเรื่องที่เก็บไฟล์)

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว · กล่อง 1-19 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `compose.dump.yaml`, `lab32\wire.py`, `lab32\rows.py`, `lab32\convert.py` · **กล่อง 8 เรียก Claude จริง 2 ครั้ง** · ต้องทำบท 31 ก่อน (compose override, agent loop อยู่ใน gateway)

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องจนถึงขั้นที่ 19 ทำกับ Hermes ตัวจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```
4. **อธิบาย:** `cd /d` = เปลี่ยนโฟลเดอร์และไดรฟ์ (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (บท 20)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 2: ให้ CMD แสดง UTF-8

1. **ทำไปเพื่ออะไร:** ให้ `☤`, `─`, `…` และภาษาไทยในผลแสดงถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```
4. **อธิบาย:** บท 23 · เปลี่ยนอะไร: การแสดงผลของหน้าต่างนี้
5. **ผลที่ควรเห็น:** 
   ```text
   Active code page: 65001
   ```
6. **ถ้า error:** undo: ปิดหน้าต่าง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (เปลี่ยน code page): เคยอธิบายแล้วในบท 23

#### ขั้นที่ 3: ให้ Hermes ตัวจริงรันอยู่

1. **ทำไปเพื่ออะไร:** จุดเริ่มเหมือนเดิม: compose.yaml v4 ไม่มีแผ่นใส
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** บท 11 · ถ้าวิ่งอยู่แล้วไม่ทำอะไร · ถ้าบท 31 ยังค้างตัวจับไว้ คำสั่งนี้ถอดออกให้ (Recreate) · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** `Running` หรือ `Started` (ถ้า Started/Recreated รอราว 30 วินาที)
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรงกับ compose.yaml อยู่แล้ว): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: สร้างโฟลเดอร์ lab32

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์อ่านข้อมูลของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab32
   ```
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab32`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab32 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab32`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 5: เขียน compose.dump.yaml (แผ่นใสเปิดสวิตช์ dump)

1. **ทำไปเพื่ออะไร:** เปิดสวิตช์ที่ Hermes มีอยู่แล้ว ให้บันทึกคำขอทุกครั้งก่อนส่งไป Anthropic
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code compose.dump.yaml
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\compose.dump.yaml` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```yaml
   # compose.dump.yaml: แผ่นใสของบท 32 ใช้คู่กับ compose.yaml v4 (ไม่แก้ไฟล์หลัก)
   # เปิด: docker compose -f compose.yaml -f compose.dump.yaml up -d
   # ปิด: docker compose up -d
   services:
     hermes:
       environment:
         HERMES_DUMP_REQUESTS: "1"
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# compose.dump.yaml ...` | คอมเมนต์: ใช้คู่กับ compose.yaml วิธีเปิดและปิด | ไม่แก้ compose.yaml v4 |
   | 4-5 | `services: / hermes:` | เพิ่มของให้ service ชื่อเดียวกับใน compose.yaml | compose รวมสองไฟล์ (บท 31) |
   | 6-7 | `environment: / HERMES_DUMP_REQUESTS: "1"` | `environment` แบบ map ของสองไฟล์ถูก**รวมกัน**: ได้ `HERMES_TIMEZONE`, `HERMES_DASHBOARD` เดิม + ตัวใหม่ · ต้องใส่ `"1"` เป็นข้อความ | `agent/turn_api_request.py:212-213`: `if env_var_enabled("HERMES_DUMP_REQUESTS"): agent._dump_api_request_debug(api_kwargs, reason="preflight")` · `env_var_enabled()` (`utils/env.py:20`) อ่าน `os.getenv` ของ process gateway ซึ่งได้ env ของ container |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · ไฟล์อยู่ข้าง `compose.yaml` · วิธีเดียวกับ `compose.trace.yaml` บท 31 แต่ครั้งนี้**ไม่ต้องใส่โค้ดของเราเข้า container** แค่ตั้งตัวแปรที่ Hermes อ่านเอง · เปลี่ยนอะไร: มีไฟล์ใหม่ (ไม่มีผลจนกว่าจะใช้ `-f`)
5. **ผลที่ควรเห็น:** 
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** ย่อหน้าเป็น tab = YAML พัง ใช้ช่องว่างเท่านั้น (บท 11) · undo: `del compose.dump.yaml`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-docker\compose.dump.yaml
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-docker\compose.dump.yaml** (คุณวางโค้ดแล้ว Save): Hermes มีสวิตช์ดีบักในตัว: ถ้าตัวแปร HERMES_DUMP_REQUESTS เป็น 1 ก่อนส่งคำขอไป model ทุกครั้งมันจะเขียนสำเนาคำขอลงไฟล์ JSON · *เปรียบเทียบ:* เหมือนเปิดเครื่องถ่ายเอกสารที่ถ่ายใบสั่งทุกใบก่อนส่งแฟกซ์

#### ขั้นที่ 6: Recreate ด้วยแผ่นใส

1. **ทำไปเพื่ออะไร:** ให้ gateway เริ่มใหม่พร้อมตัวแปร `HERMES_DUMP_REQUESTS=1`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose -f compose.yaml -f compose.dump.yaml up -d
   ```
4. **อธิบาย:** `-f` สองตัว = รวมสองไฟล์ตามลำดับ (บท 31) · env เปลี่ยน compose จึง **Recreate** container (ลบตัวเก่าสร้างใหม่ ข้อมูลใน hermes-data ไม่หาย) · agent loop รันใน gateway process (บท 31) ตัวแปรจึงต้องอยู่ใน env ของ container ไม่ใช่แค่ใน CMD · เปลี่ยนอะไร: container ใหม่ที่มีตัวแปรเพิ่ม
5. **ผลที่ควรเห็น:** 4 บรรทัด แล้วรอราว 30 วินาทีให้ gateway พร้อม
   ```text
    Container hermes-learn-hermes-1 Recreate
    Container hermes-learn-hermes-1 Recreated
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** `yaml: line ...` = ย่อหน้าผิดใน compose.dump.yaml · `no configuration file provided: not found` = ไม่ได้อยู่ใน hermes-docker · undo: `docker compose up -d` (ขั้นที่ 16)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.yaml (v4) → hermes-docker\compose.dump.yaml → Docker Engine (WSL2) → gateway process (user hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up พร้อมสองไฟล์): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes-docker\compose.yaml (v4)** (อ่านไฟล์หลัก): docker compose (CLI) → hermes-docker\compose.yaml (v4)
   - ③ **docker compose (CLI) → hermes-docker\compose.dump.yaml** (อ่านแผ่นใส แล้วรวม environment): map ของสองไฟล์รวมกัน ค่าที่ชื่อซ้ำไฟล์หลังชนะ
   - ④ **docker compose (CLI) → Docker Engine (WSL2)** (config เปลี่ยน → Recreate): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ⑤ **Docker Engine (WSL2) → gateway process (user hermes)** (s6 เริ่ม gateway ใหม่ (บท 18)): gateway เห็นตัวแปรใน `os.environ`

#### ขั้นที่ 7: เช็กว่า container เห็นตัวแปร 📋

1. **ทำไปเพื่ออะไร:** ยืนยันก่อนถาม ว่าสวิตช์เปิดแล้วจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes printenv HERMES_DUMP_REQUESTS
   ```
4. **อธิบาย:** `printenv ชื่อ` = พิมพ์ค่าของตัวแปร env ชื่อนั้นใน container · ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เลข 1 หนึ่งบรรทัด
   ```text
   1
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีอะไรขึ้น = ขั้นที่ 6 ลืม `-f compose.dump.yaml` · `service "hermes" is not running` = รอแล้วลองใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → printenv → env ของ container
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` → project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → printenv** (เริ่ม process เป็น root): ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim (บท 22)
   - ④ **printenv → env ของ container** (อ่านตัวแปร): ค่าจาก compose.dump.yaml
   - ⑤ **env ของ container → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 8: ถามคำถามที่ต้องใช้ tool 📋

1. **ทำไปเพื่ออะไร:** ได้ turn ที่มีครบทุกชนิดของ message: user → assistant (ขอใช้ tool) → tool → assistant (คำตอบ)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes chat -q "What is today's date in UTC? Run date -u with the terminal tool, then answer in one line."
   ```
4. **อธิบาย:** บท 23, 31 · ขอให้ใช้ tool `terminal` รัน `date -u` เพื่อบังคับให้ agent loop วน **2 รอบ** = ส่งคำขอไป Claude **2 ครั้ง** (ค่าใช้จ่ายน้อยมาก) · `'` ในประโยคใช้ได้เพราะอยู่ใน `"..."` ของ CMD · `💻 $ date -u` = tool terminal ทำงานใน container · เปลี่ยนอะไร: มี session ใหม่ใน state.db และไฟล์ dump 2 ไฟล์
5. **ผลที่ควรเห็น:** (คำตอบใน cloud มาจาก mock server ของจริงเป็นคำตอบของ Claude เลข session, เวลา และคำสั่งที่ Claude เลือกอาจต่างไป)
   ```text
   Query: What is today's date in UTC? Run date -u with the terminal tool, then
   answer in one line.
   
   ────────────────────────────────────────
   ☤ Hermes
   I will run date -u to check.
   ────────────────────────────────────────
   
   💻 $ date -u
   
   ────────────────────────────────────────
   ☤ Hermes
   Today in UTC is the date printed by the terminal (mock reply).
   ────────────────────────────────────────
   
   Resume this session with:
     hermes --resume local-af89cd7b3ef8c24ab0a736fed07f2726235e9a19cc1b3578b43891e903d086ac
   
   Session:        local-af89cd7b3ef8c24ab0a736fed07f2726235e9a19cc1b3578b43891e903d086ac
   Duration:       2s
   Messages:       4 (1 user, 2 tool calls)
   ```
   - 1. 👀 สังเกต `💻 $ date -u`: tool รันจริงระหว่างสองคำตอบ
   - 2. 👀 สังเกต `Messages:       4 (1 user, 2 tool calls)`: 4 message ใน session นี้
   📋 แปะผลนี้
6. **ถ้า error:** Claude ตอบโดยไม่ใช้ tool (ไม่มีบรรทัด `💻`) = มีคำขอเดียว รันคำสั่งเดิมอีกครั้ง · ถูกถามขออนุญาตรันคำสั่ง = ตอบอนุญาตครั้งเดียว (บท 41 จะเรียน approval) · `401` / `authentication_error` = key ใน `hermes-data\.env` (บท 22) · ห้ามแปะ key
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes chat (client) → gateway process (user hermes) → AIAgent agent loop (thread hermes-gateway_1) → hermes-data\sessions\request_dump_*.json → Anthropic API (/v1/messages) → tool terminal (date -u) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → hermes chat (client)** (exec hermes chat -q): เส้นทางจากบท 31: shim → launcher → client
   - ② **hermes chat (client) → gateway process (user hermes)** (prompt.submit ทาง websocket): บท 31
   - ③ **gateway process (user hermes) → AIAgent agent loop (thread hermes-gateway_1)** (run_conversation ใน thread): gateway process (user hermes) → AIAgent agent loop (thread hermes-gateway_1)
   - ④ **AIAgent agent loop (thread hermes-gateway_1) → hermes-data\sessions\request_dump_*.json** (รอบ 1: dump ก่อนส่ง): `agent/turn_api_request.py:212-213`
   - ⑤ **AIAgent agent loop (thread hermes-gateway_1) → Anthropic API (/v1/messages)** (รอบ 1: POST /v1/messages): AIAgent agent loop (thread hermes-gateway_1) → Anthropic API (/v1/messages)
   - ⑥ **Anthropic API (/v1/messages) → tool terminal (date -u)** (Claude ขอใช้ terminal): agent loop รัน tool เองใน container
   - ⑦ **tool terminal (date -u) → AIAgent agent loop (thread hermes-gateway_1)** (ผลของ tool): tool terminal (date -u) → AIAgent agent loop (thread hermes-gateway_1)
   - ⑧ **AIAgent agent loop (thread hermes-gateway_1) → hermes-data\sessions\request_dump_*.json** (รอบ 2: dump ก่อนส่ง): AIAgent agent loop (thread hermes-gateway_1) → hermes-data\sessions\request_dump_*.json
   - ⑨ **AIAgent agent loop (thread hermes-gateway_1) → Anthropic API (/v1/messages)** (รอบ 2: POST /v1/messages (มีผล tool)): AIAgent agent loop (thread hermes-gateway_1) → Anthropic API (/v1/messages)
   - ⑩ **AIAgent agent loop (thread hermes-gateway_1) → hermes-data\state.db ↔ /opt/data/state.db** (บันทึก 4 แถว): `hermes_state.py:420` `append_message()`
   - ⑪ **gateway process (user hermes) → CMD (cmd.exe)** (message.complete → จอ): หนึ่งคำถามที่ใช้ tool = agent loop เรียก model สองรอบ รอบแรก model ตอบว่า "ขอใช้ tool" รอบสองส่งผลของ tool กลับไปให้ model เขียนคำตอบ · *เปรียบเทียบ:* เหมือนโทรถามร้านว่ามีของไหม ร้านบอกขอเช็กสต๊อกก่อน แล้วโทรกลับมาบอกคำตอบ

#### ขั้นที่ 9: ดูไฟล์ dump ที่ได้ 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าคำถามเดียวได้คำขอ 2 ไฟล์ อยู่ใน hermes-data บน D:
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   dir /b D:\hermes-learn\hermes-data\sessions\request_dump_*
   ```
4. **อธิบาย:** `dir /b` = แสดงชื่อไฟล์อย่างเดียว (บท 01) · `request_dump_*` = ชื่อที่ขึ้นต้นแบบนี้ (`*` = อะไรก็ได้) · โฟลเดอร์ `sessions` คือ `/opt/data/sessions` ที่ agent ใช้เก็บไฟล์ debug (`agent/agent_init.py:1051`) · ชื่อไฟล์ = `request_dump_<session>_<วันที่_เวลา_ไมโครวินาที>.json` (`agent/agent_runtime_helpers.py:1104`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 2 บรรทัด เลข session ตรงกับขั้นที่ 8 (ของคุณต่างจากตัวอย่าง)
   ```text
   request_dump_local-af89cd7b3ef8c24ab0a736fed07f2726235e9a19cc1b3578b43891e903d086ac_20261214_030227_335350.json
   request_dump_local-af89cd7b3ef8c24ab0a736fed07f2726235e9a19cc1b3578b43891e903d086ac_20261214_030227_515431.json
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `File Not Found` = gateway ไม่เห็นตัวแปร (ทำขั้นที่ 6-7 ใหม่) แล้วถามใหม่ · มีมากกว่า 2 ไฟล์ = เคยถามหลายครั้ง ไม่เป็นไร wire.py เลือก session ล่าสุดเอง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → dir (Windows) → hermes-data\sessions
   - ① **CMD (cmd.exe) → dir (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → dir (Windows)
   - ② **dir (Windows) → hermes-data\sessions** (อ่านโฟลเดอร์ผ่าน bind mount): ไฟล์เดียวกับ `/opt/data/sessions` ใน container
   - ③ **hermes-data\sessions → CMD (cmd.exe)** (ชื่อไฟล์กลับมาที่จอ): hermes-data\sessions → CMD (cmd.exe)

#### ขั้นที่ 10: เขียน wire.py (อ่านคำขอที่ส่งจริง)

1. **ทำไปเพื่ออะไร:** ไฟล์ dump ยาวราว 55 KB (system prompt + tool 18 ตัว) สคริปต์นี้สรุปเฉพาะโครงสร้างให้อ่านง่าย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab32\wire.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab32\wire.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # wire.py: สรุปคำขอที่ Hermes ส่งไป Anthropic จากไฟล์ request_dump ของ session ล่าสุด (บท 32)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab32\wire.py
   import glob, json, os

   files = sorted(glob.glob("/opt/data/sessions/request_dump_*.json"), key=os.path.getmtime)
   sid = json.load(open(files[-1]))["session_id"]
   mine = [f for f in files if json.load(open(f))["session_id"] == sid]
   print("session:", sid, "| จำนวนคำขอ:", len(mine))


   def short(x, n=70):
       s = x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)
       return s[:n] + ("…" if len(s) > n else "")


   for i, f in enumerate(mine, 1):
       req = json.load(open(f))["request"]
       body = req["body"]
       print(f"\n=== คำขอที่ {i}: {req['method']} {req['url']}")
       print("  keys      :", ", ".join(body))
       print("  model     :", body["model"], "| max_tokens:", body["max_tokens"])
       sys_blocks = body.get("system") or []
       if isinstance(sys_blocks, str):          # ไม่มี cache_control = system เป็นข้อความล้วน
           sys_blocks = [{"text": sys_blocks}]
       print("  system    :", len(sys_blocks), "block, ยาว", sum(len(b.get("text", "")) for b in sys_blocks), "ตัวอักษร")
       tools = body.get("tools") or []
       term = next((t for t in tools if t["name"] == "terminal"), None)
       print("  tools     :", len(tools), "ตัว | terminal มี key:", ", ".join(term) if term else "-")
       for m in body["messages"]:
           c = m["content"]
           if isinstance(c, str):
               print(f"  [{m['role']}] (ข้อความล้วน) {short(c)}")
               continue
           for b in c:
               t = b["type"]
               cc = " +cache" if "cache_control" in b else ""
               if t == "text":
                   print(f"  [{m['role']}] text{cc}: {short(b['text'])}")
               elif t == "tool_use":
                   print(f"  [{m['role']}] tool_use{cc}: id={b['id']} name={b['name']} input={short(b['input'], 60)}")
               elif t == "tool_result":
                   print(f"  [{m['role']}] tool_result{cc}: tool_use_id={b['tool_use_id']} content={short(b['content'], 60)}")
               else:
                   print(f"  [{m['role']}] {t}{cc}")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# wire.py ...` | คอมเมนต์: ไฟล์นี้ทำอะไร รันยังไง | รูปแบบเดียวกับ whereis.py บท 31 |
   | 3 | `import glob, json, os` | `glob` = หาไฟล์ตามรูปแบบ `*` · `json` = อ่าน JSON · `os.path.getmtime` = เวลาแก้ไฟล์ | Python มาตรฐาน |
   | 5-8 | `files = sorted(glob.glob(...))` | หาไฟล์ dump ทั้งหมด เรียงตามเวลา เอาเลข session ของไฟล์ล่าสุด แล้วเลือกเฉพาะไฟล์ของ session นั้น | ชื่อไฟล์มาจาก `agent/agent_runtime_helpers.py:1104`: `request_dump_<session>_<เวลา>.json` ในโฟลเดอร์ `sessions/` (`agent/agent_init.py:1051`) |
   | 11-13 | `def short(x, n=70):` | ตัดข้อความยาวให้เหลือ 70 ตัวอักษร + `…` จะได้ไม่ท่วมจอ | - |
   | 16-21 | `for i, f in enumerate(mine, 1):` | ทีละไฟล์: พิมพ์ method + url และชื่อ key ทั้งหมดของ body | body = `api_kwargs` ที่ `build_anthropic_kwargs()` สร้าง (`agent/anthropic_adapter.py:747`) |
   | 22-28 | `sys_blocks = ... / term = ...` | นับ block ของ `system` กับความยาว (ถ้า system เป็นข้อความล้วน แปลงเป็น block เดียวก่อน) และดูว่า tool `terminal` มี key อะไรบ้าง | `convert_tools_to_anthropic()` (`agent/anthropic_message_convert.py:144`) สร้าง `name`, `description`, `input_schema` |
   | 29-33 | `for m in body["messages"]:` | ทีละ message: ถ้า `content` เป็นข้อความล้วนพิมพ์เลย | Anthropic ยอมให้ content เป็น string หรือ list ของ block |
   | 34-44 | `for b in c: ...` | ถ้าเป็น list พิมพ์ทีละ block ตาม `type`: text / tool_use / tool_result / อื่น ๆ (เช่น thinking) และติด `+cache` ถ้ามี `cache_control` | block ชนิดเหล่านี้สร้างใน `agent/anthropic_message_convert.py` (`:398`, `:465`) |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab32\wire.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab32\wire.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab32\wire.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab32\wire.py** (คุณวางโค้ดแล้ว Save): VS Code → lab32\wire.py

#### ขั้นที่ 11: รัน wire.py 📋

1. **ทำไปเพื่ออะไร:** เห็นรูปแบบ Anthropic Messages ที่ Hermes ส่งจริงทั้งสองรอบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab32\wire.py
   ```
4. **อธิบาย:** `docker compose exec -T -u hermes hermes python3 - < ไฟล์` = รัน Python ใน container ที่วิ่งอยู่ (บท 15) · `-T` = ไม่จอง TTY เพื่อให้ `<` ส่งไฟล์เข้า stdin ได้ (บท 30) · **`-u hermes` = รันเป็น user hermes** (ใหม่ในบทนี้) เพราะ `state.db` เป็นของ user hermes ถ้ารันเป็น root แล้ว SQLite สร้างไฟล์ข้าง ๆ (`-shm`) ขึ้นมา ไฟล์นั้นจะเป็นของ root และ gateway เขียนไม่ได้ · `hermes` ตัวที่สอง = ชื่อ service · `python3 -` = อ่านโปรแกรมจาก stdin · **อ่านผล:** คำขอที่ 1 มี message เดียว · คำขอที่ 2 มี 3 message: user, assistant ที่มี block `tool_use`, และ **user** ที่มี block `tool_result` (Anthropic ไม่มี role `tool` ผลของ tool จึงกลับไปในฐานะ user) · `+cache` = block ที่มี `cache_control` (ใส่โดย `agent/prompt_caching.py:503`) · url ใน dump ไม่มี `/v1` เพราะ dump ต่อ `base_url` + `/messages` เอง (`agent/agent_runtime_helpers.py:1090`) แต่ SDK ส่งไปที่ `/v1/messages` จริง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บน Windows url คือ `https://api.anthropic.com/messages` (cloud ชี้ไป mock) · ตัวเลข system / tools และข้อความอาจต่าง · ถ้า Claude คิดก่อนตอบ จะมีบรรทัด `[assistant] thinking` เพิ่ม
   ```text
   session: local-af89cd7b3ef8c24ab0a736fed07f2726235e9a19cc1b3578b43891e903d086ac | จำนวนคำขอ: 2
   
   === คำขอที่ 1: POST http://host.docker.internal:8765/messages
     keys      : model, messages, max_tokens, system, tools, tool_choice, thinking, output_config
     model     : claude-sonnet-5-5 | max_tokens: 128000
     system    : 2 block, ยาว 11379 ตัวอักษร
     tools     : 18 ตัว | terminal มี key: name, description, input_schema
     [user] text +cache: What is today's date in UTC? Run date -u with the terminal tool, then …
   
   === คำขอที่ 2: POST http://host.docker.internal:8765/messages
     keys      : model, messages, max_tokens, system, tools, tool_choice, thinking, output_config
     model     : claude-sonnet-5-5 | max_tokens: 128000
     system    : 2 block, ยาว 11379 ตัวอักษร
     tools     : 18 ตัว | terminal มี key: name, description, input_schema
     [user] (ข้อความล้วน) What is today's date in UTC? Run date -u with the terminal tool, then …
     [assistant] text +cache: I will run date -u to check.
     [assistant] tool_use: id=toolu_01Mock82d899e7 name=terminal input={"command": "date -u"}
     [user] tool_result +cache: tool_use_id=toolu_01Mock82d899e7 content={"output": "Mon Dec 14 03:02:27 UTC 2026", "exit_code": 0, "…
   ```
   - 1. 👀 สังเกต `[assistant] tool_use`: คำขอใช้ tool อยู่ใน content ของ assistant เป็น block
   - 2. 👀 สังเกต `[user] tool_result +cache`: ผลของ tool กลับไปเป็น role user
   - 3. 👀 สังเกต `terminal มี key: name, description, input_schema`: schema ของ tool แบบ Anthropic
   📋 แปะผลนี้
6. **ถ้า error:** `IndexError: list index out of range` = ไม่มีไฟล์ dump (ขั้นที่ 9) · `the input device is not a TTY` = ลืม `-T` · `unable to find user hermes` = พิมพ์ `-u hermes` ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab32\wire.py → docker compose (CLI) → Docker Engine (WSL2) → python3 ใน container (user hermes) → hermes-data\sessions\request_dump_*.json
   - ① **CMD (cmd.exe) → lab32\wire.py** (CMD ส่งไฟล์เข้า stdin): เครื่องหมาย `<` ของ CMD อ่านไฟล์บน D: แล้วป้อนให้คำสั่ง
   - ② **lab32\wire.py → docker compose (CLI)** (compose รับ stdin): lab32\wire.py → docker compose (CLI)
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (exec ไม่มี TTY เป็น user hermes): `-u hermes` ส่งไปกับคำขอ exec
   - ④ **Docker Engine (WSL2) → python3 ใน container (user hermes)** (python3 อ่านโปรแกรมจาก stdin): uid 10000 ตั้งแต่เริ่ม ไม่ผ่าน shim (ไม่ใช่คำสั่ง `hermes`)
   - ⑤ **python3 ใน container (user hermes) → hermes-data\sessions\request_dump_*.json** (อ่านไฟล์ dump ของ session ล่าสุด): สิ่งที่ส่งไป Anthropic ไม่ได้มีแค่ข้อความของเรา แต่มี system prompt ยาว รายชื่อ tool ทั้งหมด และประวัติทั้ง turn ทุกครั้ง model ไม่จำอะไรเอง ต้องส่งใหม่หมดทุกรอบ · *เปรียบเทียบ:* เหมือนส่งแฟกซ์สั่งของที่ต้องแนบสำเนาบทสนทนาทั้งหมดไปทุกครั้ง เพราะคนรับไม่มีแฟ้มเก็บ
   - ⑥ **hermes-data\sessions\request_dump_*.json → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 12: เขียน rows.py (อ่านแถวใน state.db)

1. **ทำไปเพื่ออะไร:** ดูว่า message ชุดเดียวกันถูก**เก็บ**ในรูปแบบไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab32\rows.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab32\rows.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # rows.py: อ่านทุกแถวของ session ล่าสุดในตาราง messages ของ state.db (บท 32)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab32\rows.py
   import json, sqlite3

   db = sqlite3.connect("file:/opt/data/state.db?mode=ro", uri=True)
   db.row_factory = sqlite3.Row
   sid = db.execute("SELECT session_id FROM messages ORDER BY id DESC LIMIT 1").fetchone()[0]
   print("session:", sid)
   rows = db.execute(
       "SELECT id, role, content, tool_calls, tool_call_id, tool_name, finish_reason"
       " FROM messages WHERE session_id = ? ORDER BY id", (sid,)).fetchall()
   for r in rows:
       print(f"--- row {r['id']}  role={r['role']}")
       if r["content"]:
           print("  content      :", r["content"][:120])
       if r["tool_calls"]:
           print("  tool_calls   :", json.dumps(json.loads(r["tool_calls"]), ensure_ascii=False)[:300])
       if r["tool_call_id"]:
           print("  tool_call_id :", r["tool_call_id"], " tool_name:", r["tool_name"])
       if r["finish_reason"]:
           print("  finish_reason:", r["finish_reason"])
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# rows.py ...` | คอมเมนต์ | - |
   | 3 | `import json, sqlite3` | `sqlite3` = อ่านไฟล์ฐานข้อมูล SQLite (state.db) มาพร้อม Python | Hermes ใช้ SQLite เก็บ session (บท 23) |
   | 5 | `sqlite3.connect("file:/opt/data/state.db?mode=ro", uri=True)` | เปิดแบบ**อ่านอย่างเดียว** (`mode=ro`) จะได้ไม่ไปแก้ฐานข้อมูลที่ gateway ใช้อยู่ | path ใน container = `hermes-data\state.db` บน D: |
   | 6 | `db.row_factory = sqlite3.Row` | ให้อ่านคอลัมน์ด้วยชื่อ เช่น `r["role"]` | - |
   | 7-8 | `SELECT session_id ... ORDER BY id DESC LIMIT 1` | หา session ของแถวล่าสุด = คำถามที่เพิ่งถาม | - |
   | 9-11 | `SELECT id, role, content, tool_calls, ...` | อ่านทุกแถวของ session นั้นเรียงตาม `id` (ลำดับเวลา) | คอลัมน์มาจาก `CREATE TABLE messages` (`persistence/sqlite/_schema_ddl.py:210`) ซึ่งมีมากกว่านี้อีกราว 25 คอลัมน์ |
   | 12-21 | `for r in rows: ...` | พิมพ์เฉพาะคอลัมน์ที่มีค่า · `tool_calls` เก็บเป็นข้อความ JSON จึง `json.loads` ก่อนพิมพ์ | แถวถูกเขียนผ่าน `append_message()` (`hermes_state.py:420`) |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab32\rows.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: `del lab32\rows.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab32\rows.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab32\rows.py** (คุณวางโค้ดแล้ว Save): VS Code → lab32\rows.py

#### ขั้นที่ 13: รัน rows.py 📋

1. **ทำไปเพื่ออะไร:** เห็นรูปแบบภายในของ Hermes (แบบ OpenAI) ใน state.db
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab32\rows.py
   ```
4. **อธิบาย:** `docker compose exec -T -u hermes hermes python3 - < ไฟล์` = รัน Python ใน container ที่วิ่งอยู่ (บท 15) · `-T` = ไม่จอง TTY เพื่อให้ `<` ส่งไฟล์เข้า stdin ได้ (บท 30) · **`-u hermes` = รันเป็น user hermes** (ใหม่ในบทนี้) เพราะ `state.db` เป็นของ user hermes ถ้ารันเป็น root แล้ว SQLite สร้างไฟล์ข้าง ๆ (`-shm`) ขึ้นมา ไฟล์นั้นจะเป็นของ root และ gateway เขียนไม่ได้ · `hermes` ตัวที่สอง = ชื่อ service · `python3 -` = อ่านโปรแกรมจาก stdin · **อ่านผล:** มี 4 แถว และ role `tool` เป็นแถวของตัวเอง · คำขอใช้ tool อยู่ในคอลัมน์ `tool_calls` ของแถว assistant: `type: function` + `function.arguments` เป็น**ข้อความ JSON** (มี `\"`) ไม่ใช่ object · `finish_reason` ใช้คำของ OpenAI (`tool_calls`, `stop`) ไม่ใช่ของ Anthropic (`tool_use`, `end_turn`) · เลข `row` ต่อจากแถวของ session ก่อน ๆ · เปลี่ยนอะไร: ไม่เปลี่ยน (อ่านอย่างเดียว)
5. **ผลที่ควรเห็น:** (คำตอบใน cloud มาจาก mock server ของจริงเป็นคำตอบของ Claude เลข session, เวลา และคำสั่งที่ Claude เลือกอาจต่างไป)
   ```text
   session: local-af89cd7b3ef8c24ab0a736fed07f2726235e9a19cc1b3578b43891e903d086ac
   --- row 13  role=user
     content      : What is today's date in UTC? Run date -u with the terminal tool, then answer in one line.
   --- row 14  role=assistant
     content      : I will run date -u to check.
     tool_calls   : [{"id": "toolu_01Mock82d899e7", "call_id": "toolu_01Mock82d899e7", "response_item_id": "fc_toolu_01Mock82d899e7", "type": "function", "function": {"name": "terminal", "arguments": "{\"command\": \"date -u\"}"}}]
     finish_reason: tool_calls
   --- row 15  role=tool
     content      : {"output": "Mon Dec 14 03:02:27 UTC 2026", "exit_code": 0, "error": null}
     tool_call_id : toolu_01Mock82d899e7  tool_name: terminal
   --- row 16  role=assistant
     content      : Today in UTC is the date printed by the terminal (mock reply).
     finish_reason: stop
   ```
   - 1. 👀 สังเกต `role=tool`: แถวของผล tool
   - 2. 👀 สังเกต `"arguments": "{\"command\": \"date -u\"}"`: arguments เป็นข้อความ JSON
   - 3. 👀 สังเกต `finish_reason: tool_calls`: คำของ OpenAI
   📋 แปะผลนี้
6. **ถ้า error:** `unable to open database file` = พิมพ์ path ผิด หรือยังไม่มี state.db (ทำขั้นที่ 8) · `database is locked` = รันซ้ำอีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab32\rows.py → docker compose (CLI) → Docker Engine (WSL2) → python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → lab32\rows.py** (CMD ส่งไฟล์เข้า stdin): เครื่องหมาย `<` ของ CMD อ่านไฟล์บน D: แล้วป้อนให้คำสั่ง
   - ② **lab32\rows.py → docker compose (CLI)** (compose รับ stdin): lab32\rows.py → docker compose (CLI)
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (exec ไม่มี TTY เป็น user hermes): `-u hermes` ส่งไปกับคำขอ exec
   - ④ **Docker Engine (WSL2) → python3 ใน container (user hermes)** (python3 อ่านโปรแกรมจาก stdin): uid 10000 ตั้งแต่เริ่ม ไม่ผ่าน shim (ไม่ใช่คำสั่ง `hermes`)
   - ⑤ **python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db** (SELECT ... FROM messages (อ่านอย่างเดียว)): Hermes เก็บประวัติในรูปแบบกลางแบบเดียว (แบบ OpenAI) เสมอ ไม่ว่าจะคุยกับ provider ไหน แล้วค่อยแปลงตอนจะส่ง · *เปรียบเทียบ:* เหมือนร้านที่จดบัญชีเป็นภาษาไทยเสมอ แล้วค่อยแปลเป็นภาษาของซัพพลายเออร์แต่ละเจ้าตอนสั่งของ
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 14: เขียน convert.py (เรียกตัวแปลงของ Hermes เอง)

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่ารูปแบบใน state.db กลายเป็นรูปแบบใน dump ด้วยฟังก์ชันไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab32\convert.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab32\convert.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # convert.py: เอาแถวใน state.db มาแปลงด้วยฟังก์ชันของ Hermes เอง แล้วดูว่าได้รูปแบบ Anthropic (บท 32)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab32\convert.py
   import json, sqlite3, sys

   sys.path.insert(0, "/opt/hermes")
   from agent.anthropic_message_convert import convert_messages_to_anthropic

   db = sqlite3.connect("file:/opt/data/state.db?mode=ro", uri=True)
   db.row_factory = sqlite3.Row
   sid = db.execute("SELECT session_id FROM messages ORDER BY id DESC LIMIT 1").fetchone()[0]
   rows = db.execute("SELECT role, content, tool_calls, tool_call_id FROM messages"
                     " WHERE session_id = ? ORDER BY id", (sid,)).fetchall()

   openai_style = []                                  # รูปแบบภายในของ Hermes (แบบ OpenAI)
   for r in rows[:-1]:                                # ไม่เอาคำตอบสุดท้าย = เหมือนตอนส่งคำขอที่ 2
       m = {"role": r["role"], "content": r["content"]}
       if r["tool_calls"]:
           m["tool_calls"] = json.loads(r["tool_calls"])
       if r["tool_call_id"]:
           m["tool_call_id"] = r["tool_call_id"]
       openai_style.append(m)

   system, anthropic_style = convert_messages_to_anthropic(openai_style)
   print("ก่อนแปลง (state.db):", len(openai_style), "message | role:", [m["role"] for m in openai_style])
   print("หลังแปลง (Anthropic):", len(anthropic_style), "message | role:", [m["role"] for m in anthropic_style])
   print(json.dumps(anthropic_style, ensure_ascii=False, indent=1))
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# convert.py ...` | คอมเมนต์ | - |
   | 5-6 | `from agent.anthropic_message_convert import convert_messages_to_anthropic` | import **ฟังก์ชันตัวจริง**ของ Hermes ที่ agent ใช้ทุกครั้งก่อนส่ง | `agent/anthropic_message_convert.py:761` · เรียกจาก `build_anthropic_kwargs()` (`agent/anthropic_adapter.py:734`) |
   | 8-12 | `db = sqlite3.connect(...)` | อ่านแถวของ session ล่าสุดเหมือน rows.py (อ่านอย่างเดียว) | - |
   | 14-21 | `openai_style = [] / for r in rows[:-1]:` | ประกอบ dict แบบที่ Hermes ใช้ภายใน (role, content, tool_calls, tool_call_id) · `rows[:-1]` = ไม่เอาคำตอบสุดท้าย เพราะตอนส่งคำขอที่ 2 คำตอบนั้นยังไม่เกิด | Hermes โหลดแบบเดียวกันตอน resume: `get_messages_as_conversation()` (`hermes_state.py:461`) → `as_openai_message()` (`persistence/conversation/messages.py:638`) |
   | 23 | `system, anthropic_style = convert_messages_to_anthropic(openai_style)` | แปลง · ได้สองอย่าง: `system` (แยกออกมาเป็น parameter ของตัวเอง) และ list ของ message แบบ Anthropic | role `system` ไม่มีใน state.db จึงได้ `None` |
   | 24-26 | `print(...)` | พิมพ์ role ก่อน/หลัง และ JSON ทั้งก้อน | เทียบกับคำขอที่ 2 ของ wire.py |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab32\convert.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: `del lab32\convert.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab32\convert.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab32\convert.py** (คุณวางโค้ดแล้ว Save): VS Code → lab32\convert.py

#### ขั้นที่ 15: รัน convert.py 📋

1. **ทำไปเพื่ออะไร:** ได้ message ชุดเดียวกับคำขอที่ 2 ของ wire.py โดยแปลงจาก state.db เอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab32\convert.py
   ```
4. **อธิบาย:** `docker compose exec -T -u hermes hermes python3 - < ไฟล์` = รัน Python ใน container ที่วิ่งอยู่ (บท 15) · `-T` = ไม่จอง TTY เพื่อให้ `<` ส่งไฟล์เข้า stdin ได้ (บท 30) · **`-u hermes` = รันเป็น user hermes** (ใหม่ในบทนี้) เพราะ `state.db` เป็นของ user hermes ถ้ารันเป็น root แล้ว SQLite สร้างไฟล์ข้าง ๆ (`-shm`) ขึ้นมา ไฟล์นั้นจะเป็นของ root และ gateway เขียนไม่ได้ · `hermes` ตัวที่สอง = ชื่อ service · `python3 -` = อ่านโปรแกรมจาก stdin · `sys.path.insert(0, "/opt/hermes")` ทำให้ import โค้ดของ Hermes ได้ (บท 31) · **อ่านผล:** ก่อนแปลง role คือ `user, assistant, tool` หลังแปลงเป็น `user, assistant, user` · `tool_calls` กลายเป็น block `tool_use` ที่ `input` เป็น object · แถว `tool` กลายเป็น block `tool_result` ใน message ของ user (`_convert_tool_message_to_result()` `agent/anthropic_message_convert.py:465`) · ต่างจาก dump แค่ไม่มี `cache_control` (prompt caching ใส่ลงสำเนา messages ของคำขอก่อนแปลง แล้วตัวแปลงส่งต่อด้วย `_carry_cache_control()` แต่ไม่ได้เก็บลง state.db) และไม่มี block thinking (เราไม่ได้ดึงคอลัมน์ `reasoning_details`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (คำตอบใน cloud มาจาก mock server ของจริงเป็นคำตอบของ Claude เลข session, เวลา และคำสั่งที่ Claude เลือกอาจต่างไป)
   ```text
   ก่อนแปลง (state.db): 3 message | role: ['user', 'assistant', 'tool']
   หลังแปลง (Anthropic): 3 message | role: ['user', 'assistant', 'user']
   [
    {
     "role": "user",
     "content": "What is today's date in UTC? Run date -u with the terminal tool, then answer in one line."
    },
    {
     "role": "assistant",
     "content": [
      {
       "type": "text",
       "text": "I will run date -u to check."
      },
      {
       "type": "tool_use",
       "id": "toolu_01Mock82d899e7",
       "name": "terminal",
       "input": {
        "command": "date -u"
       }
      }
     ]
    },
    {
     "role": "user",
     "content": [
      {
       "type": "tool_result",
       "tool_use_id": "toolu_01Mock82d899e7",
       "content": "{\"output\": \"Mon Dec 14 03:02:27 UTC 2026\", \"exit_code\": 0, \"error\": null}"
      }
     ]
    }
   ]
   ```
   - 1. 👀 สังเกต `หลังแปลง (Anthropic): 3 message | role: ['user', 'assistant', 'user']`: role tool หายไป กลายเป็น user
   - 2. 👀 สังเกต `"type": "tool_result"`: ผล tool เป็น block
   📋 แปะผลนี้
6. **ถ้า error:** `ModuleNotFoundError: No module named 'agent'` = ลืมบรรทัด `sys.path.insert` · `TypeError: 'NoneType' object is not subscriptable` = ยังไม่มีแถวใน state.db (ทำขั้นที่ 8)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab32\convert.py → docker compose (CLI) → Docker Engine (WSL2) → python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db → convert_messages_to_anthropic()
   - ① **CMD (cmd.exe) → lab32\convert.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab32\convert.py
   - ② **lab32\convert.py → docker compose (CLI)** (compose รับ stdin): lab32\convert.py → docker compose (CLI)
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (exec เป็น user hermes): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ④ **Docker Engine (WSL2) → python3 ใน container (user hermes)** (python3 อ่านโปรแกรมจาก stdin): Docker Engine (WSL2) → python3 ใน container (user hermes)
   - ⑤ **python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db** (อ่าน 3 แถวแรกของ session): python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → convert_messages_to_anthropic()** (เรียก convert_messages_to_anthropic()): ตัวแปลงนี้คือหัวใจของบท: แปลงจากแบบที่เก็บไปเป็นแบบที่ Anthropic รับ โดยย้าย tool_calls เข้าไปเป็น block และเปลี่ยนแถว tool เป็น user ที่มี tool_result · *เปรียบเทียบ:* เหมือนล่ามที่ไม่ได้แปลแค่คำ แต่จัดรูปเอกสารใหม่ให้ตรงแบบฟอร์มของอีกฝ่าย
   - ⑦ **convert_messages_to_anthropic() → CMD (cmd.exe)** (JSON กลับมาที่จอ): convert_messages_to_anthropic() → CMD (cmd.exe)

#### ขั้นที่ 16: ถอดแผ่นใส (ปิดสวิตช์ dump)

1. **ทำไปเพื่ออะไร:** ไม่ให้ Hermes เขียนไฟล์ dump ทุกคำขอไปเรื่อย ๆ (ไฟล์ละ ~55 KB)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** ไม่มี `-f compose.dump.yaml` = ใช้ compose.yaml v4 อย่างเดียว env ต่างจากตัวที่รัน compose จึง Recreate อีกครั้ง · เปลี่ยนอะไร: container ใหม่ที่ไม่มีตัวแปร (ไฟล์ compose.dump.yaml ยังอยู่ ใช้ซ้ำได้)
5. **ผลที่ควรเห็น:** รอราว 30 วินาที
   ```text
    Container hermes-learn-hermes-1 Recreate
    Container hermes-learn-hermes-1 Recreated
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** `Running` (ไม่ Recreate) = ขั้นที่ 6 ไม่ได้เปิดจริง ไม่เป็นไร
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.yaml (v4) → Docker Engine (WSL2) → gateway process (user hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up ไฟล์เดียว): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes-docker\compose.yaml (v4)** (อ่านแค่ compose.yaml): docker compose (CLI) → hermes-docker\compose.yaml (v4)
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (env ต่าง → Recreate): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ④ **Docker Engine (WSL2) → gateway process (user hermes)** (gateway เริ่มใหม่ไม่มีสวิตช์): Docker Engine (WSL2) → gateway process (user hermes)

#### ขั้นที่ 17: เช็กว่าสวิตช์ปิดแล้ว

1. **ทำไปเพื่ออะไร:** ตัวแปรต้องหายไปจาก container
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes printenv HERMES_DUMP_REQUESTS
   ```
4. **อธิบาย:** เหมือนขั้นที่ 7 · ตัวแปรที่ไม่มี `printenv` ไม่พิมพ์อะไรและจบด้วย exit code 1 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ไม่มีข้อความ (บรรทัดว่างแล้วกลับมาที่ prompt)
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** ยังขึ้น `1` = ทำขั้นที่ 16 ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → printenv → env ของ container
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` → project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → printenv** (เริ่ม process เป็น root): ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim (บท 22)
   - ④ **printenv → env ของ container** (อ่านตัวแปร): ไม่มีตัวแปรนี้
   - ⑤ **env ของ container → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 18: ดู exit code ของคำสั่งก่อนหน้า 📋

1. **ทำไปเพื่ออะไร:** ยืนยันด้วยตัวเลขว่าไม่มีตัวแปร (ไม่ใช่ว่าคำสั่งพัง)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   echo %ERRORLEVEL%
   ```
4. **อธิบาย:** `%ERRORLEVEL%` = exit code ของคำสั่งล่าสุดใน CMD (บท 31) · `docker compose exec` ส่ง exit code ของ `printenv` กลับมา: 1 = ไม่มีตัวแปร · ใน PowerShell จะเป็น `$LASTEXITCODE` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   1
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `0` = ยังมีตัวแปร ทำขั้นที่ 16 ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (อ่าน ERRORLEVEL): CMD (cmd.exe) → CMD (cmd.exe)

#### ขั้นที่ 19: ลบไฟล์ dump

1. **ทำไปเพื่ออะไร:** ไฟล์ dump มี system prompt และข้อความที่คุยทั้งหมด ไม่ควรเก็บไว้เกินจำเป็น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   del D:\hermes-learn\hermes-data\sessions\request_dump_*.json
   ```
4. **อธิบาย:** `del` = ลบไฟล์ (ไม่ผ่านถังขยะ) · `*` = ทุกไฟล์ที่ชื่อขึ้นต้นแบบนี้ · ลบหลังแปะผลขั้นที่ 7-15 แล้วเท่านั้น · key ใน dump ถูกปิดแล้ว (`sk-ant-a...xxxx` จาก `_mask_api_key_for_logs()` `agent/agent_runtime_helpers.py:1092` และ `redact_structured()` `:1108` ล้าง secret อื่นอีกรอบ) แต่ข้อความที่คุยไม่ถูกปิด · เปลี่ยนอะไร: ไฟล์ dump หาย (session ใน state.db ยังอยู่)
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `Could Not Find` = ลบไปแล้ว · `Access is denied` = ปิดไฟล์ใน VS Code ก่อน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-data\sessions\request_dump_*.json
   - ① **CMD (cmd.exe) → hermes-data\sessions\request_dump_*.json** (ลบไฟล์): CMD (cmd.exe) → hermes-data\sessions\request_dump_*.json

#### ขั้นที่ 20: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```
4. **อธิบาย:** เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-anatomy>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ clone (บท 08)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน** · **ลำดับ merge:** PR #67 (บท 30) และ PR #68 (บท 31) merge แล้ว → PR นี้ (บท 32) → PR #72 (บท 33)

#### ขั้นที่ 21: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 32 ที่ยังอยู่ใน PR #71
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 71
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-w5993o` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 32 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-w5993o'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 22: เปิดเว็บบทเรียนดูบท 32

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/32-message-json.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-anatomy-web-1 Started
   ```
6. **ถ้า error:** port ชน: `set WEB_PORT=8081` แล้วรันใหม่ (บท 09) · undo: `docker compose down`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → container hermes-anatomy-web-1 → hermes-anatomy (bind mount /repo)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (อ่าน compose.yaml ของ repo): project `hermes-anatomy` service `web` (บท 09) คนละ project กับ `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (สร้าง + เริ่ม container): image `node:22-alpine` ที่ล็อก digest · publish `127.0.0.1:8080`
   - ③ **Docker Engine (WSL2) → container hermes-anatomy-web-1** (รัน node scripts/serve.mjs): server อ่านไฟล์เว็บจาก `/repo/site`
   - ④ **container hermes-anatomy-web-1 → hermes-anatomy (bind mount /repo)** (อ่านไฟล์บทนี้): bind mount `.:/repo:ro` อ่านอย่างเดียว

#### ขั้นที่ 23: ดึง commit ที่แก้ตามผลจริงของคุณ

1. **ทำไปเพื่ออะไร:** หลัง Claude อัปเดต PR ตามผลที่คุณแปะ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** บน branch ของ PR `git pull` ดึง commit ใหม่ของ branch นั้น · เปลี่ยนอะไร: ไฟล์ในเครื่อง · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) ถ้ายังไม่มีอะไรใหม่ขึ้น `Already up to date.`
   ```text
   Updating ...
   Fast-forward
   ```
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 71` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 24: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 71
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 25: merge บท 32

1. **ทำไปเพื่ออะไร:** รวมบท 32 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 71 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 32 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#71 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 26: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 32 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 27: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 32 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #71 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Updating ...
   Fast-forward
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ดึง merge commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): main ในเครื่องตรงกับ GitHub

#### ขั้นที่ 28: ให้ submodule ตรงหมุด

1. **ทำไปเพื่ออะไร:** hermes-agent ตรงกับ commit ที่ปักหมุดของ main
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git submodule update --init
   ```
4. **อธิบาย:** หมุดไม่เปลี่ยนในบทนี้ จึงไม่มี output · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** `fatal: ...` = แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): upstream/hermes-agent อยู่ที่ a6d60eda

#### ขั้นที่ 29: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #71 ...`
6. **ถ้า error:** ไม่เห็น #71 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 30: ติด tag lesson-32

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-32 --target main --title "Lesson 32" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-32` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-32
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-32 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-32 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 31: build เว็บและ /v/32/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/32/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/32/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #69
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 32: ปิดเว็บบทเรียน

1. **ทำไปเพื่ออะไร:** ปิด container ของเว็บเมื่อดูเสร็จ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose down
   ```
4. **อธิบาย:** project `hermes-anatomy` (ที่ root) หยุดและลบ container `web` + network · เปลี่ยนอะไร: container หายจาก Docker Desktop
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-anatomy-web-1 Removed
    Network hermes-anatomy_default Removed
   ```
6. **ถ้า error:** `error during connect` = Docker Desktop ปิดอยู่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → container hermes-anatomy-web-1
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งปิด project): ที่ root ของ repo (ไม่ใช่ hermes-docker)
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (หยุด + ลบ container และ network): ไฟล์ใน repo ไม่หาย (bind mount) · Hermes ของ project `hermes-learn` ไม่ถูกแตะ
   - ③ **Docker Engine (WSL2) → container hermes-anatomy-web-1** (container หาย): เว็บที่ 127.0.0.1:8080 ปิด

## 8. ใช้ต่อยอดตอนออกแบบระบบยังไง

**(1) รูปแบบกลางแบบเดียว:** ระบบที่ให้ Hermes หลายตัวคุยกันควรส่ง "ข้อความ" ระหว่างกันในรูปแบบกลาง (role + content) แล้วให้แต่ละตัวแปลงเป็นของ provider ตัวเอง แบบที่ Hermes ทำกับ transport · **(2) ประวัติคือสิ่งที่ส่งทุกรอบ:** model ไม่จำอะไร ทุกรอบส่ง system + tools + ประวัติทั้งหมด ห้องคุยที่ยาวขึ้นจึงแพงขึ้นเรื่อย ๆ ต้องคิดเรื่องตัดหรือย่อประวัติ (บท 38 context compression) และ prompt caching · **(3) จับคู่ด้วย id:** `tool_call_id` ↔ `tool_use_id` ใช้จับคู่คำขอกับผล ระบบ agent หลายตัวควรมี id จับคู่คำขอ-คำตอบแบบเดียวกัน · **(4) hook เห็นแบบไหน:** plugin ที่ดัก `pre_api_request` (บท 54) ได้ `api_kwargs` แบบที่ส่ง ส่วน memory/session เห็นแบบภายใน

## 9. Quiz

ใน state.db ผลของ tool เก็บเป็น role อะไร และตอนส่งไป Anthropic กลายเป็นอะไร
   - role assistant → block text
   - **role tool → block `tool_result` ใน message ของ user**
   - role system → parameter system
   - ไม่ถูกส่ง
   (rows.py เห็น `role=tool` · wire.py คำขอที่ 2 เห็น `[user] tool_result` (`agent/anthropic_message_convert.py:465`))
`function.arguments` ใน `tool_calls` ของ state.db เป็นอะไร
   - object
   - list
   - **ข้อความ JSON (ต้อง parse ก่อนใช้)**
   - ตัวเลข
   (เห็น `\"command\"` ใน rows.py · ตัวแปลงเปลี่ยนเป็น `input` ที่เป็น object ด้วย `_parse_tool_args()`)
ถามหนึ่งคำถามที่ใช้ tool ครั้งเดียว Hermes ส่งคำขอไป model กี่ครั้ง
   - **2 ครั้ง: ครั้งแรกได้ tool_use ครั้งที่สองส่งผล tool กลับไปให้ตอบ**
   - 1 ครั้ง
   - 3 ครั้ง
   - ขึ้นกับจำนวน tool ที่มี
   (มี dump 2 ไฟล์ (ขั้นที่ 9) และคำขอที่ 2 มีประวัติทั้งหมด)
ข้อไหน**ไม่ตรง**กับสิ่งที่วิ่งบนสายจริง
   - body ใน dump
   - ชื่อ model ใน dump
   - messages ใน dump
   - **header `Authorization: Bearer` ใน dump (ของจริงใช้ `x-api-key`)**
   (dump เขียน header แบบเดียวเสมอ (`agent/agent_runtime_helpers.py:1092`) ส่วนของจริงขึ้นกับชนิดของ key (บท 33))
ทำไมรันสคริปต์ด้วย `-u hermes`
   - เร็วกว่า
   - **state.db เป็นของ user hermes ถ้า root ไปเปิด SQLite อาจสร้างไฟล์ที่ gateway เขียนไม่ได้**
   - Docker บังคับ
   - เพื่อเรียก Claude
   (หลักเดียวกับ shim บท 22 ที่สลับเป็น hermes ก่อนรันคำสั่ง hermes)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #71
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #71, tag `lesson-32`, `/v/32/` เปิดได้, ปิด issue #69

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋)
- Claude จริงจะส่ง block `thinking` มาในรอบแรกหรือไม่ และ wire.py จะเห็นกี่บรรทัด ยังไม่ยืนยัน (mock ไม่มี thinking)
- terminal tool ใน gateway ขออนุญาตก่อนรัน `date -u` หรือไม่บนเครื่องจริง ยังไม่ยืนยัน (cloud ไม่ถาม)

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| รูปแบบ message (OpenAI vs Anthropic) | Hermes ถือและเก็บประวัติแบบ OpenAI (`role` + `content`, คำขอใช้ tool อยู่ใน `tool_calls`, ผลของ tool เป็น role `tool`) แล้วแปลงเป็นแบบ Anthropic (content เป็น list ของ block) ทุกครั้งก่อนส่ง ด้วย `convert_messages_to_anthropic()` | เหมือนร้านที่จดบัญชีเป็นภาษาไทยเสมอ แล้วค่อยแปลเป็นภาษาของซัพพลายเออร์ตอนสั่งของ |
| content block (ก้อนเนื้อหา) | ใน Anthropic Messages API `content` ของ message เป็น list ของก้อน แต่ละก้อนมี `type` เช่น `text`, `tool_use`, `tool_result`, `thinking` ทำให้ message เดียวมีทั้งข้อความและคำขอใช้ tool ได้ | เหมือนจดหมายที่แนบเอกสารหลายแผ่น แต่ละแผ่นมีหัวบอกว่าเป็นเอกสารชนิดไหน |
| `tool_use` / `tool_result` | block ที่ model ขอใช้ tool (`tool_use`: `id`, `name`, `input`) และ block ที่ส่งผลกลับ (`tool_result`: `tool_use_id`, `content`) ผลจะอยู่ใน message ของ role `user` เสมอ และจับคู่กันด้วย id | เหมือนใบเบิกของที่มีเลขที่ กับใบส่งของที่อ้างเลขที่ใบเบิกเดียวกัน |
| `finish_reason` / `stop_reason` | เหตุผลที่ model หยุดตอบ Anthropic ใช้ `end_turn` (จบ), `tool_use` (ขอใช้ tool), `max_tokens` (ยาวเกิน) Hermes แปลงเป็นคำของ OpenAI (`stop`, `tool_calls`, `length`) แล้วใช้ตัดสินว่าจะวนรอบต่อหรือจบ turn | เหมือนป้ายท้ายข้อความว่า "จบ" หรือ "รอสักครู่ ขอไปเช็กก่อน" |
| request dump (`HERMES_DUMP_REQUESTS`) | สวิตช์ debug ของ Hermes: ตั้ง env `HERMES_DUMP_REQUESTS=1` แล้วก่อนส่งคำขอไป model ทุกครั้ง agent เขียนสำเนาคำขอเป็น `sessions/request_dump_<session>_<เวลา>.json` (key ถูกปิด แต่ข้อความที่คุยไม่ถูกปิด) ใช้ส่องแล้วปิด | เหมือนเครื่องถ่ายเอกสารที่ถ่ายใบสั่งทุกใบก่อนส่งแฟกซ์ |
| prompt caching (`cache_control`) | การให้ Anthropic จำส่วนต้นของคำขอที่ส่งซ้ำทุกรอบ (system prompt, tools, ประวัติ) เพื่อให้เร็วและถูกลง Hermes ใส่จุดคั่น `cache_control: {"type": "ephemeral"}` สูงสุด 4 จุดต่อคำขอ | เหมือนบอกคนรับแฟกซ์ว่าหน้า 1-10 เหมือนเมื่อกี้ ไม่ต้องอ่านใหม่ |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [agent loop (run_conversation())](27-prompt-journey.md) (บท 27) · [tool call (tool_use / tool_result)](24-read-logs.md) (บท 24) · [turn (หนึ่งรอบถาม-ตอบ)](27-prompt-journey.md) (บท 27) · [system prompt](27-prompt-journey.md) (บท 27) · [SQLite / state.db](21-first-boot.md) (บท 21) · [เปิดฐานข้อมูลแบบอ่านอย่างเดียว (mode=ro)](23-first-chat.md) (บท 23) · [model ไม่มีความจำ (ส่งประวัติทุกครั้ง)](23-first-chat.md) (บท 23) · [compose override (ไฟล์ compose ซ้อน)](31-cli-to-loop.md) (บท 31) · [provider](22-setup-wizard.md) (บท 22)
<!-- glossary:end -->
