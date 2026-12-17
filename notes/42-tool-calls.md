# บท 42: tool call/result ใน loop

- Phase 4: Tools และ security · anatomy: `tools`, `agent-loop` · shell: [CMD] (บางคำสั่งรันใน container ผ่าน `docker compose exec`)
- issue #88 · PR #90 · หน้าเว็บ `site/lessons/42-tool-calls.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-15) กับ image v0.23.6 · **cloud ไม่มี API key จริง** จึงชี้ Hermes ไปที่ mock server: รูป JSON เป็นของจริง แต่ข้อความคำตอบเป็นของ mock · **ขั้นที่ 6 เรียก Claude จริง 2 ครั้ง**
> **ไฟล์ที่สร้างเอง:** `hermes-docker\lab42\toolcall.py`, `dispatch.py` · **ไม่แก้ config.yaml** · เปิด dump ขั้นที่ 4 ปิดขั้นที่ 11
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** Claude ไม่ได้รันคำสั่งเอง มันตอบกลับมาเป็น **tool call** (`tool_use`: ขอให้เรียก tool ชื่อไหน argument อะไร พร้อม id) · agent loop เห็น `tool_calls` จึงเข้า `run_tool_round()`: **จดลง state.db ก่อน** → รันผ่าน `handle_function_call()` → `registry.dispatch()` → ได้ผลเป็น string JSON → ห่อเป็นข้อความ `role: tool` · แล้ว **วนกลับไปถาม Claude อีกรอบ** โดยแปลงผลเป็นก้อน `tool_result` ในข้อความ `user` ที่อ้าง id เดิม · Claude ตอบเป็นข้อความธรรมดา (`end_turn`) loop จึงจบ = 1 คำถามที่ใช้ tool 1 ครั้ง = 2 คำขอ

เส้นทางย่อ: คุณ → agent loop → Claude: tool_use → tool_calls → จด state.db → รัน tool → role tool → tool_result → Claude อีกรอบ → คำตอบ

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** พนักงานรับเรื่อง (agent loop) โทรถามที่ปรึกษา (Claude) ที่ลงมือเองไม่ได้ ที่ปรึกษาสั่งว่า "ช่วยดูในตู้ให้หน่อย" พร้อมเลขใบสั่ง · พนักงานจดใบสั่งลงสมุดก่อน แล้วให้พ่อครัว (handler) ทำ · ได้ผลก็โทรกลับไปเล่าทั้งหมดพร้อมเลขใบสั่งเดิม จนที่ปรึกษาตอบคำตอบสุดท้าย

1. **สถานี 1 · คุณถามแบบที่ต้องใช้ tool:** hermes chat -q "Use the terminal tool to run: echo hello-from-tool ..." เข้า gateway แล้วเข้า agent loop (บท 31) · *ร้านอาหาร:* ลูกค้าขอให้ร้านเช็กของในตู้
2. **สถานี 2 · รอบ 1: ส่งคำถาม + รายการ tool:** messages 1 ก้อน + tools 18 ตัว (บท 41) · while วนตราบที่ยังไม่ครบเพดาน (500 จาก config.yaml) · *ร้านอาหาร:* พนักงานโทรหาที่ปรึกษา บอกเรื่องและบอกว่าร้านทำอะไรได้บ้าง
3. **สถานี 3 · Claude ตอบว่าขอใช้ tool:** stop_reason = tool_use · ก้อน tool_use มี id, name, input · Claude ไม่ได้รันเอง · *ร้านอาหาร:* ที่ปรึกษาสั่ง "ช่วยเปิดตู้ดูให้หน่อย" พร้อมเลขใบสั่ง
4. **สถานี 4 · แปลงเป็น tool_calls แล้วแยกทาง:** normalize_response แปลงเป็น ToolCall (arguments เป็น string JSON) · มี tool_calls → run_tool_round ไม่มี → จบ · *ร้านอาหาร:* พนักงานแปลใบสั่งเป็นแบบฟอร์มของร้าน
5. **สถานี 5 · จดลงสมุดก่อนทำ:** แถว assistant + tool_calls ลง state.db ก่อนรัน ถ้าจดไม่ได้จะไม่รัน tool · *ร้านอาหาร:* จดใบสั่งลงสมุดก่อนเข้าครัว ไฟดับก็ยังรู้ว่าค้างอะไร
6. **สถานี 6 · รัน tool:** 1 ตัว = ทีละตัว · หลายตัว = แบ่งช่วง (อ่านอย่างเดียวรันพร้อมกัน terminal ทีละตัว) · handle_function_call → registry.dispatch → handler · *ร้านอาหาร:* พ่อครัวลงมือ จานเย็นทำพร้อมกันได้ จานที่ใช้เตาต้องรอคิว
7. **สถานี 7 · ห่อผลเป็น role tool:** make_tool_result_message ได้ role tool + tool_call_id · จดลง state.db ทันที · ถ้าพัง ผลก็ยังเป็น JSON ที่มี error · *ร้านอาหาร:* พ่อครัวเขียนผลลงกระดาษแนบเลขใบสั่ง
8. **สถานี 8 · รอบ 2: tool_result → คำตอบ:** ตัวแปลงเปลี่ยน role tool เป็น user + tool_result ที่อ้าง id เดิม · Claude ตอบ end_turn · loop ออก log Turn ended api_calls=2 · *ร้านอาหาร:* โทรกลับไปเล่าทั้งหมด ที่ปรึกษาตอบคำตอบสุดท้าย

### สถานีทีละสถานี

1. **คุณ: ถามให้ใช้ tool**
   - โปรแกรมทำอะไร: คำถามที่ต้องลงมือทำ (รันคำสั่ง อ่านไฟล์) ทำให้ Claude ตอบเป็น tool call แทนข้อความ · 1 tool ต่อ 1 รอบ = 2 คำขอ
   - 🍜 ในร้านอาหาร: ลูกค้าขอสิ่งที่ต้องเดินไปดูของจริง
   - เห็นได้ที่: Hands-on ขั้นที่ 6 · โค้ด: `agent/conversation_loop.py:1657`
   - ของที่ถืออยู่ในมือ:

   ```text
   Messages: 4 (1 user, 2 tool calls)
   ```
2. **agent loop: วนจนกว่าจะไม่มี tool**
   - โปรแกรมทำอะไร: while วนตราบที่ `api_call_count < max_iterations` · seed config ตั้ง `agent.max_turns: 500` (ค่าตั้งต้นในโค้ด = ไม่จำกัด)
   - 🍜 ในร้านอาหาร: พนักงานโทรหาที่ปรึกษาซ้ำได้ แต่มีเพดานจำนวนครั้ง
   - เห็นได้ที่: ขั้นที่ 8 (log) · โค้ด: `agent/conversation_loop.py:1762`
   - ของที่ถืออยู่ในมือ:

   ```text
   api_calls=2/500 tool_turns=1
   ```
3. **Claude: tool_use**
   - โปรแกรมทำอะไร: stop_reason `tool_use` + ก้อน `tool_use` (id, name, input) · Claude เลือก tool จาก tools[] ที่ส่งไปเท่านั้น
   - 🍜 ในร้านอาหาร: ที่ปรึกษาสั่งงานพร้อมเลขใบสั่ง
   - เห็นได้ที่: ขั้นที่ 8 (dump) · โค้ด: `agent/transports/anthropic.py:43`
   - ของที่ถืออยู่ในมือ:

   ```text
   [1] assistant tool_use id=toolu_01… name=terminal
   ```
4. **แปลงคำตอบ + ทางแยก**
   - โปรแกรมทำอะไร: `ToolCall(id, name, arguments=json.dumps(input))` · มี tool_calls → `run_tool_round` ไม่มี → `finish_text_response`
   - 🍜 ในร้านอาหาร: แปลใบสั่งแล้วตัดสินว่าต้องเข้าครัวไหม
   - เห็นได้ที่: ขั้นที่ 8 (state.db) · โค้ด: `agent/conversation_loop.py:1800`
   - ของที่ถืออยู่ในมือ:

   ```text
   finish_reason = tool_calls
   ```
5. **state.db: จดก่อนทำ**
   - โปรแกรมทำอะไร: แถว assistant (คอลัมน์ `tool_calls`) ถูก flush ก่อนรัน · ผลเป็นแถว `role=tool` (`tool_call_id`, `tool_name`)
   - 🍜 ในร้านอาหาร: สมุดใบสั่งของร้าน
   - เห็นได้ที่: ขั้นที่ 8 · โค้ด: `agent/turn_tool_round.py:136`
   - ของที่ถืออยู่ในมือ:

   ```text
   #2 assistant finish=tool_calls
   #3 tool tool_call_id=toolu_01…
   ```
6. **รัน tool: dispatch**
   - โปรแกรมทำอะไร: `handle_function_call()` → hook/middleware → `registry.dispatch()` (บท 40) · หลายตัวแบ่งช่วงด้วย `_plan_tool_batch_segments()`
   - 🍜 ในร้านอาหาร: พ่อครัวลงมือ
   - เห็นได้ที่: ขั้นที่ 10 · โค้ด: `tools/calls.py:295`
   - ของที่ถืออยู่ในมือ:

   ```text
   parallel   ['read_file', 'web_search']
   sequential ['terminal', 'read_file']
   ```
7. **ห่อผล: role tool**
   - โปรแกรมทำอะไร: ผลเป็น string JSON เสมอ (สำเร็จหรือ error) · `make_tool_result_message()` ใส่ `tool_call_id` · error ไม่ทำให้ loop ล้ม
   - 🍜 ในร้านอาหาร: ใบผลงานที่แนบเลขใบสั่ง
   - เห็นได้ที่: ขั้นที่ 10 · โค้ด: `agent/tool_dispatch_helpers.py:436`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"error": "Unknown tool: fly_to_moon"}
   ```
8. **รอบ 2: tool_result → end_turn**
   - โปรแกรมทำอะไร: role tool → `user` + `tool_result` (`tool_use_id` = id เดิม) · Claude ตอบข้อความ loop จบ
   - 🍜 ในร้านอาหาร: โทรกลับไปเล่าผล ที่ปรึกษาสรุปให้ลูกค้า
   - เห็นได้ที่: ขั้นที่ 8 · โค้ด: `agent/anthropic_message_convert.py:465`
   - ของที่ถืออยู่ในมือ:

   ```text
   Turn ended: reason=text_response(finish_reason=stop)
   ```

## 1. เป้าหมาย

- เข้าใจว่า tool call คือคำตอบของ model ที่ขอให้โปรแกรมเรียก tool และ tool result คือผลที่ส่งกลับในคำขอรอบถัดไป
- ไล่ทางเดินใน agent loop ได้: ส่งคำขอ → แปลงคำตอบ → <code>run_tool_round()</code> → จด state.db → <code>handle_function_call()</code> → role tool → <code>tool_result</code>
- เห็นของชิ้นเดียวกัน 3 รูป: บนสาย (dump), รูปภายใน (OpenAI), state.db
- รู้ว่า loop จบเมื่อไร, เพดานรอบมาจากไหน, หลาย tool รันยังไง และ error ถูกส่งกลับยังไง

## 1.1 ความรู้ที่ต้องมีก่อน

บท 23 (แชตแรก) · บท 31 (hermes chat → gateway → agent loop) · บท 32 (compose.dump.yaml, message JSON, ตาราง messages) · บท 36 (2 คำขอต่อ 1 คำถามที่ใช้ tool) · บท 40-41 (registry, dispatch, tools[] 18 ตัว)


## 2. เข้าใจก่อนลงมือ
### 2.1 tool call ชิ้นเดียว มี 3 รูป
Claude สั่งรันคำสั่งเองไม่ได้ มันทำได้แค่ **ตอบกลับ** ว่าอยากให้ Hermes เรียก tool ไหน ด้วย argument อะไร (tool call) แล้ว Hermes เป็นคนรันและส่งผลกลับ (tool result) · ของชิ้นเดียวกันนี้มี 3 รูปตามที่อยู่:

| อยู่ที่ไหน | tool call (ขอใช้) | tool result (ผล) | โค้ดที่แปลง |
|---|---|---|---|
| บนสายกับ Anthropic | ก้อน `{"type": "tool_use", "id", "name", "input"}` ในข้อความ `assistant` | ก้อน `{"type": "tool_result", "tool_use_id", "content"}` ในข้อความ **`user`** | `agent/anthropic_message_convert.py:398`, `:465` |
| ในหน่วยความจำของ loop (รูปแบบ OpenAI) | `assistant.tool_calls = [{"id", "function": {"name", "arguments": "<string JSON>"}}]` | ข้อความ `{"role": "tool", "tool_call_id", "name", "content"}` | `agent/transports/anthropic.py:95-99`, `agent/tool_dispatch_helpers.py:436` |
| state.db ตาราง `messages` | แถว `assistant` คอลัมน์ `tool_calls` (JSON) `finish_reason=tool_calls` | แถว `tool` คอลัมน์ `tool_call_id`, `tool_name`, `content` | `persistence/sqlite/_schema_ddl.py:210-217` |
สิ่งที่ผูกทั้ง 3 รูปเข้าด้วยกันคือ **id** (`toolu_01…`): ผลต้องอ้าง id ของคำขอเสมอ ไม่งั้น Anthropic ปฏิเสธคำขอ

### 2.2 loop ตัดสินใจยังไงว่าจะวนต่อหรือจบ

- ทุกรอบ: ส่งคำขอ (`_run_api_retry_loop()` `agent/conversation_loop.py:1783`) → แปลงคำตอบ (`normalize_model_response` `:1794`) → **มี tool_calls ไหม** (`:1800`)
- มี → `run_tool_round()` (`agent/turn_tool_round.py:50`) รัน tool แล้ว `continue` = ส่งคำขอรอบใหม่ · ไม่มี → `finish_text_response` แล้วจบ turn
- Anthropic บอกด้วย `stop_reason`: `tool_use` → `tool_calls`, `end_turn` → `stop` (`agent/transports/anthropic.py:43`)
- เพดานรอบ: `while` วนตราบที่ `api_call_count < agent.max_iterations` (`:1762-1763`) · ค่าตั้งต้นในโค้ดคือไม่จำกัด (`agent.max_turns: None` `hermes_cli/config_defaults.py:67`) แต่ config.yaml ที่ seed ให้ตั้ง `max_turns: 500` (`cli-config.yaml.example:1241`) จึงเห็น `api_calls=2/500` ใน log


### 2.3 จดก่อนทำ (persist before execute)
`run_tool_round()` ต่อท้ายข้อความ assistant ที่มี tool_calls ในหน่วยความจำ (`agent/turn_tool_round.py:116`) แล้วเขียนลง state.db **ก่อน** รัน tool (`_flush_messages_to_session_db()` `:136`) ถ้าบันทึกไม่ได้ จะไม่รัน tool เลยและจบ turn (`session_persistence_failed`) · หลังรันแต่ละตัวก็บันทึกผลทันที (`agent/tool_executor.py:1196-1197`) · เหตุผลในคอมเมนต์: ถ้า tool ทำให้ Hermes restart ตอนกลับมายังรู้ว่าทำอะไรไปแล้ว

### 2.4 Claude ขอหลาย tool ในรอบเดียว

- 1 ตัว → รันทีละตัว (`run_agent.py:1376`)
- หลายตัว → `_plan_tool_batch_segments()` (`agent/tool_dispatch_helpers.py:215`) แบ่งเป็นช่วง: tool ที่แค่อ่าน (`_PARALLEL_SAFE_TOOLS` `:36`) รันพร้อมกัน · tool อื่น เช่น terminal เป็น **ด่านกั้น** รันทีละตัว และปิดช่วงพร้อมกัน · ช่วงที่เหลือแค่ 1 ตัวถูกลดเป็นทีละตัว แต่ถ้าหลังด่านมี tool อ่านอย่างเดียว 2 ตัวขึ้นไปติดกัน ก็รวมเป็นช่วงพร้อมกันใหม่ได้ · `clarify` ไม่รันพร้อมใครเลย (`:33`)
- ผลทุกตัวกลับเป็นข้อความ `role: tool` เรียงตามลำดับที่ Claude ขอ และตอนส่งรวมเป็นข้อความ `user` เดียวที่มีหลาย `tool_result` (`agent/anthropic_message_convert.py:474-476`)


### 2.5 เมื่อ tool พัง loop ไม่พัง

| เกิดอะไร | ผลที่ Claude ได้ | โค้ด |
|---|---|---|
| คำสั่งรันได้แต่ล้มเหลว | `{"output": "ls: cannot access ...", "exit_code": 2, "error": null}` | handler ของ terminal (บท 43) |
| argument ขาด | `{"error": "read_file is missing required argument(s): path. The tool was NOT invoked. ..."}` | `tools/arg_validation.py:119` |
| ไม่มี tool ชื่อนี้ | `{"error": "Unknown tool: fly_to_moon"}` · ใน loop จริงจะแนะนำชื่อที่ใกล้เคียง | `tools/registry.py:1022`, `agent/conversation_loop.py:1126` |
| handler โยน exception | `{"error": "Error executing ..."}` | `tools/calls.py:395-400` |

### 2.6 docs / คอมเมนต์ กับโค้ด

- `website/docs/developer-guide/agent-loop.md:132-134` บอกว่าหลาย tool call "executed concurrently" แต่โค้ดแบ่งช่วง: เฉพาะ tool ที่ปลอดภัยรันพร้อมกัน terminal รันทีละตัว (`agent/tool_dispatch_helpers.py:215`, ผลข้อ 7 ของขั้นที่ 10) · ยึดโค้ด
- `agent-loop.md:184` บอกว่า default 500 รอบ และ docstring `cli.py:1738` บอก 60 แต่ค่าตั้งต้นในโค้ดคือไม่จำกัด (`run_agent.py:243` `sys.maxsize`, `hermes_cli/config_defaults.py:67`) · 500 ที่เห็นมาจาก config.yaml ที่ seed



## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/42-tool-calls.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b24`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **คุณ (hermes chat) → agent loop (conversation_loop.py)** (ข้อความของคุณเข้า loop): `_run_conversation_turn()` `agent/conversation_loop.py:1657`
   - ▶ ข้อมูลเข้า:
      ```text
      ข้อความ
      ```
   - ◀ ข้อมูลออก:
      ```text
      messages
      ```
2. **agent loop (conversation_loop.py) → Claude (api.anthropic.com)** (รอบ 1): วน `while` ที่ `:1762` ตราบที่ยังไม่ครบ `max_iterations`
   - ▶ ข้อมูลเข้า:
      ```text
      messages
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำตอบรอบ 1
      ```
3. **Claude (api.anthropic.com) → normalize_response() (แปลงคำตอบ)** (stop_reason tool_use): model ตอบได้ 2 แบบ: ข้อความธรรมดา (จบ) หรือขอใช้ tool (วนต่อ) Hermes ดูจาก stop_reason และก้อน tool_use · *เปรียบเทียบ:* ที่ปรึกษาจะตอบเลย หรือสั่งให้ร้านไปทำอะไรก่อน
   - ▶ ข้อมูลเข้า:
      ```text
      คำตอบรอบ 1
      ```
   - ◀ ข้อมูลออก:
      ```text
      tool_calls
      ```
4. **normalize_response() (แปลงคำตอบ) → run_tool_round()** (มี tool_calls): `agent/conversation_loop.py:1800`
   - ▶ ข้อมูลเข้า:
      ```text
      tool_calls
      ```
   - ◀ ข้อมูลออก:
      ```text
      ทางแยก
      ```
5. **run_tool_round() → hermes-data\state.db (messages)** (จดก่อนทำ): ต่อท้ายในหน่วยความจำ `agent/turn_tool_round.py:116` → flush ลง state.db `:136`
   - ▶ ข้อมูลเข้า:
      ```text
      assistant
      ```
   - ◀ ข้อมูลออก:
      ```text
      แถว state.db
      ```
6. **run_tool_round() → _execute_tool_calls() → handle_function_call()** (รัน tool): `:174` → `run_agent.py:1365`
   - ▶ ข้อมูลเข้า:
      ```text
      tool_calls
      ```
   - ◀ ข้อมูลออก:
      ```text
      แผนการรัน
      ```
7. **_execute_tool_calls() → handle_function_call() → handler ของ terminal (registry.dispatch)** (dispatch): `tools/calls.py:295` → `registry.dispatch()`
   - ▶ ข้อมูลเข้า:
      ```text
      args
      ```
   - ◀ ข้อมูลออก:
      ```text
      string JSON
      ```
8. **_execute_tool_calls() → handle_function_call() → hermes-data\state.db (messages)** (ผลเป็น role tool): `agent/tool_dispatch_helpers.py:436`
   - ▶ ข้อมูลเข้า:
      ```text
      string JSON
      ```
   - ◀ ข้อมูลออก:
      ```text
      role tool
      ```
9. **agent loop (conversation_loop.py) → convert_messages_to_anthropic()** (แปลงก่อนส่งรอบ 2): Hermes เก็บรูปเดียว (แบบ OpenAI) แล้วแปลงเป็นรูปของแต่ละ provider ตอนส่ง · *เปรียบเทียบ:* สมุดร้านเล่มเดียว ล่ามแปลตามที่ปรึกษาแต่ละคน
   - ▶ ข้อมูลเข้า:
      ```text
      รูปภายใน
      ```
   - ◀ ข้อมูลออก:
      ```text
      รูปของ Anthropic
      ```
10. **convert_messages_to_anthropic() → Claude (api.anthropic.com)** (รอบ 2 → end_turn): loop ออกเพราะไม่มี tool_calls แล้ว
   - ▶ ข้อมูลเข้า:
      ```text
      คำขอรอบ 2
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำตอบสุดท้าย
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `content[].tool_use` | `{type, id, name, input}` | Claude ขอใช้ tool (input เป็น object) | Claude | `normalize_response()` `agent/transports/anthropic.py:71` | dump: `/opt/data/sessions/request_dump_*.json` (ในคำขอรอบ 2) | `hermes-data\sessions\request_dump_*.json` |
| `assistant.tool_calls[]` | `{id, type: function, function: {name, arguments: string}}` | รูปภายในของ Hermes (arguments เป็น string JSON) | `agent/transports/anthropic.py:99` | `run_tool_round()`, ตัวแปลง | หน่วยความจำของ gateway | - |
| `messages.tool_calls` | TEXT (JSON) | คอลัมน์ของแถว assistant · `finish_reason=tool_calls` | `_flush_messages_to_session_db()` | resume, `hermes sessions` | `/opt/data/state.db` | `hermes-data\state.db` |
| `{role: tool}` | `{role, name, tool_name, tool_call_id, content}` | ผลของ tool 1 ตัว (content = string JSON) | `make_tool_result_message()` `agent/tool_dispatch_helpers.py:436` | ตัวแปลง, state.db | หน่วยความจำ + แถว `role=tool` ใน state.db | `hermes-data\state.db` |
| `content[].tool_result` | `{type, tool_use_id, content}` | ผล tool บนสาย อยู่ในข้อความ `user` | `_convert_tool_message_to_result()` `agent/anthropic_message_convert.py:465` | Claude | dump (คำขอรอบ 2) | `hermes-data\sessions\request_dump_*.json` |
| ผลของ terminal | string JSON `{output, exit_code, error}` | สิ่งที่ handler คืน | `tools/terminal_tool.py` (บท 43) | Claude | - | - |
| `agent.max_turns` | int / null | เพดานจำนวนคำขอต่อ turn · seed = 500 | seed (บท 21) | gateway → `HERMES_MAX_ITERATIONS` | `/opt/data/config.yaml` | `hermes-data\config.yaml` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `agent/conversation_loop.py:1657`, `:1762-1763`, `:1783`, `:1794`, `:1800`, `:1126` · `agent/transports/anthropic.py:43`, `:71`, `:95-99`
- `agent/turn_tool_round.py:50`, `:116`, `:136`, `:174`, `:241` · `run_agent.py:243`, `:1365`, `:1376`
- `agent/tool_dispatch_helpers.py:33`, `:36`, `:215`, `:436` · `agent/tool_executor.py:1095`, `:1134`, `:1196` · `tools/calls.py:261`, `:295` · `tools/registry.py:1014` · `tools/arg_validation.py:119`
- `agent/anthropic_message_convert.py:398`, `:465`, `:761`, `:777` · `persistence/sqlite/_schema_ddl.py:210-217` · `agent/turn_finalizer.py:384` · `hermes_cli/config_defaults.py:67` · `cli-config.yaml.example:1241`
- docs `website/docs/developer-guide/agent-loop.md:126-161`, `:178-186`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · กล่อง 1-11 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `lab42\toolcall.py`, `lab42\dispatch.py` · **เรียก Claude 2 ครั้งในขั้นที่ 6** · ไม่แก้ config.yaml · ต้องทำบท 32 (compose.dump.yaml, ตาราง messages) และบท 40-41 (registry, tools[]) ก่อน

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องจนถึงขั้นที่ 11 ทำกับ Hermes ตัวจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```

   **คำสั่งนี้ทำอะไร:** ย้ายหน้าต่าง CMD ไปอยู่ในโฟลเดอร์ hermes-docker ที่มี compose.yaml ของ Hermes
4. **อธิบาย:** `cd /d` (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (บท 20)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 2: ให้ CMD แสดง UTF-8

1. **ทำไปเพื่ออะไร:** ให้ภาษาไทยในผลของสคริปต์และเส้น ─ ของ Hermes แสดงถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```

   **คำสั่งนี้ทำอะไร:** สลับ CMD ให้อ่านตัวอักษรแบบ UTF-8 ภาษาไทยและเส้นกรอบจะได้ไม่เพี้ยน
4. **อธิบาย:** บท 23 · เปลี่ยนอะไร: การแสดงผลของหน้าต่างนี้
5. **ผลที่ควรเห็น:** 
   ```text
   Active code page: 65001
   ```
6. **ถ้า error:** undo: ปิดหน้าต่าง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (เปลี่ยน code page): เคยอธิบายแล้วในบท 23

#### ขั้นที่ 3: สร้างโฟลเดอร์ lab42

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab42
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ว่างชื่อ lab42 ไว้เก็บสคริปต์ของบทนี้
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab42`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab42 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab42`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 4: เปิดสวิตช์ dump ด้วยแผ่นใสของบท 32

1. **ทำไปเพื่ออะไร:** ให้ Hermes เขียนสำเนาคำขอทุกรอบลง hermes-data เพื่อดูว่า tool call และผลของมันหน้าตาเป็นยังไงบนสาย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose -f compose.yaml -f compose.dump.yaml up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิด Hermes ใหม่พร้อมสวิตช์ที่ให้จดสำเนาทุกคำขอที่ส่งไปหา Claude ลงไฟล์

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\compose.dump.yaml` (v1 (บท 32, ไม่เปลี่ยน)) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. เป็น "แผ่นใส" ที่วางซ้อนบน `compose.yaml` เวลาสั่งด้วย `-f compose.yaml -f compose.dump.yaml` ไฟล์หลักไม่ถูกแก้
   2. เปิดสวิตช์ให้ Hermes จดทุกคำขอที่ส่งไป Claude ลงไฟล์ `request_dump_*.json` ใน hermes-data\sessions เราจะได้เปิดดูของที่ส่งจริง
   3. สั่ง `docker compose up -d` แบบไม่มีแผ่นใส = ถอดออก กลับเป็นปกติ (ไม่จดอีก)

   ```yaml
   # compose.dump.yaml: แผ่นใสของบท 32 ใช้คู่กับ compose.yaml v4 (ไม่แก้ไฟล์หลัก)
   # เปิด: docker compose -f compose.yaml -f compose.dump.yaml up -d
   # ปิด: docker compose up -d
   services:
     hermes:
       environment:
         HERMES_DUMP_REQUESTS: "1"
   ```

4. **อธิบาย:** `-f` สองไฟล์ = ใช้ compose.yaml v4 แล้วทาบด้วยแผ่นใส (บท 31-32, 36) · ไฟล์ `compose.dump.yaml` ทำไว้แล้วในบท 32 (ถ้าลบไปแล้ว ให้สร้างใหม่ด้วยเนื้อไฟล์ในกล่องนี้) · env เปลี่ยน compose จึง Recreate (รอราว 30 วินาที) · เปลี่ยนอะไร: container ใหม่ที่มี `HERMES_DUMP_REQUESTS=1` (ขั้นที่ 11 ปิด)
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Recreate
    Container hermes-learn-hermes-1 Recreated
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** `open compose.dump.yaml: The system cannot find the file specified.` = สร้างไฟล์ตามกล่องนี้ก่อน (`code compose.dump.yaml`) · `error during connect` = เปิด Docker Desktop ก่อน (บท 07) · undo: ขั้นที่ 11
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.dump.yaml → Docker Engine (WSL2) → agent loop (conversation_loop.py)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up 2 ไฟล์): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes-docker\compose.dump.yaml** (ทาบแผ่นใส): docker compose (CLI) → hermes-docker\compose.dump.yaml
   - ③ **hermes-docker\compose.dump.yaml → Docker Engine (WSL2)** (env ต่าง → Recreate): hermes-docker\compose.dump.yaml → Docker Engine (WSL2)
   - ④ **Docker Engine (WSL2) → agent loop (conversation_loop.py)** (gateway เริ่มใหม่พร้อมสวิตช์): เคยอธิบายแล้วในบท 32

#### ขั้นที่ 5: ลบ dump เก่าออกก่อน

1. **ทำไปเพื่ออะไร:** ให้สคริปต์ในขั้นที่ 8 หยิบ dump 2 ก้อนล่าสุดได้ตรงกับแชตของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   del D:\hermes-learn\hermes-data\sessions\request_dump_*.json
   ```

   **คำสั่งนี้ทำอะไร:** ลบสำเนาคำขอเก่า ๆ ทิ้ง จะได้เหลือเฉพาะของแชตบทนี้
4. **อธิบาย:** `del` = ลบไฟล์ของ Windows · `*` = ชื่ออะไรก็ได้ตรงนั้น (ลบทุกไฟล์ที่ขึ้นต้นด้วย `request_dump_`) · ไม่ต้องใส่เครื่องหมายคำพูดเพราะ path ไม่มีช่องว่าง · ลบแค่สำเนาคำขอเก่าของบท 32/36 ไม่แตะ session หรือ state.db · เปลี่ยนอะไร: ไฟล์ dump เก่าหาย
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าลบได้ · ยังไม่ได้ทดสอบบน Windows (คำสั่ง Windows)
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `Could Not Find ...request_dump_*.json` = ไม่มี dump เก่าอยู่แล้ว ข้ามได้ · undo: ไม่มี (สำเนาเก่าไม่จำเป็นต่อการใช้งาน Hermes)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → del (Windows) → hermes-data\sessions\request_dump_*.json
   - ① **CMD (cmd.exe) → del (Windows)** (สั่งลบไฟล์): CMD (cmd.exe) → del (Windows)
   - ② **del (Windows) → hermes-data\sessions\request_dump_*.json** (ลบผ่าน bind mount): del (Windows) → hermes-data\sessions\request_dump_*.json

#### ขั้นที่ 6: ถามคำถามที่ Claude ต้องใช้ tool (เรียก Claude จริง 2 ครั้ง) 📋

1. **ทำไปเพื่ออะไร:** ให้ agent loop วนครบ 1 รอบของ tool: ขอใช้ tool → Hermes รัน → ส่งผลกลับ → Claude ตอบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes chat -q "Use the terminal tool to run: echo hello-from-tool  Then reply with only its output."
   ```

   **คำสั่งนี้ทำอะไร:** ถาม Hermes ให้ใช้ tool รันคำสั่ง echo แล้วตอบผล (Claude ถูกเรียก 2 ครั้ง เสียค่าใช้จ่ายนิดเดียว)
4. **อธิบาย:** `hermes chat -q "..."` = ถามครั้งเดียวแล้วจบ (บท 23, 31) · คำถามสั่งชัดว่าให้ใช้ terminal tool รัน `echo hello-from-tool` ซึ่งเป็นคำสั่งที่ไม่แก้อะไรเลย แค่พิมพ์ข้อความกลับมา · ช่องว่าง 2 ตัวหลัง `hello-from-tool` ไม่มีผลกับ Claude (คั่นคำสั่งให้อ่านง่าย) · คำถามทั้งก้อนอยู่ในเครื่องหมายคำพูดคู่ `"` ของ CMD · **tool call** (การที่ model ขอให้โปรแกรมเรียก tool) และ **tool result** (ผลที่โปรแกรมส่งกลับ) คือหัวใจของบทนี้ · ค่าใช้จ่าย: 2 คำขอเล็ก ๆ · เปลี่ยนอะไร: session ใหม่ใน state.db (4 แถว), dump 2 ไฟล์ และบรรทัดใน agent.log
5. **ผลที่ควรเห็น:** บนเครื่องคุณ Claude ตัวจริงเป็นคนตอบ ข้อความอาจต่างไปเล็กน้อย · ใน cloud คำตอบมาจาก mock server (key ปลอม) · บรรทัด Resume และ Session ตัดออก
   **สรุปผลใน 1 ประโยค:** Claude ขอใช้ terminal 1 ครั้ง Hermes รัน echo ให้ แล้ว Claude ตอบผลที่ได้ = 1 turn ที่มี 2 คำขอ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัด `Query:` = คำถามที่คุณพิมพ์
   - กล่อง `☤ Hermes` กล่องแรก = Claude บอกว่าจะใช้ tool (คำตอบรอบที่ 1 ที่มีคำขอใช้ tool แนบมา · Claude ตัวจริงอาจพูดต่างหรือข้ามกล่องนี้ไปเลย)
   - บรรทัด `💻 $ echo hello-from-tool` = Hermes รันคำสั่งให้จริงในตอนนั้น (ไม่ใช่ Claude รันเอง)
   - กล่อง `☤ Hermes` กล่องที่สอง = Claude ได้ผลแล้วตอบ `hello-from-tool` (คำตอบรอบที่ 2)
   - ท้ายสุด `Session:` / `Messages: 4` = แชตนี้ถูกจดไว้ 4 ข้อความ (คำถาม, ขอใช้ tool, ผล tool, คำตอบ) ใช้ id นี้ในขั้นถัดไป

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   Query: Use the terminal tool to run: echo hello-from-tool  Then reply with only 
   its output.
   
   ────────────────────────────────────────
   ☤ Hermes
   I'll run that command with the terminal tool.
   ────────────────────────────────────────
   
   💻 $ echo hello-from-tool  0.1s
   
   ────────────────────────────────────────
   ☤ Hermes
   hello-from-tool
   ────────────────────────────────────────
   
   
   Duration:       2s
   Messages:       4 (1 user, 2 tool calls)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Query: Use the terminal tool` | คำถามของคุณ | ✅ ต้องเหมือน | เข้า agent loop ผ่าน gateway (บท 31) |
   | 2 | `I'll run that command with the terminal tool.` | ข้อความที่ Claude พูดก่อนขอ tool | 🔀 ต่างได้ | ก้อน text ที่มากับ tool_use ในคำตอบรอบ 1 · Claude ตัวจริงอาจพูดต่างหรือไม่พูดเลย |
   | 3 | `💻 $ echo hello-from-tool` | Hermes กำลังรัน tool terminal | ≈ ใกล้เคียง | บรรทัดแสดงความคืบหน้าของ tool · ตัวเลขท้ายคือเวลาที่ใช้ |
   | 4 | `hello-from-tool
────` | คำตอบสุดท้าย (รอบ 2) | ✅ ต้องเหมือน | Claude อ่าน tool_result แล้วตอบ · ตรงกับ output ของ echo |
   | 5 | `Messages:       4 (1 user, 2 tool calls)` | session นี้มี 4 ข้อความ | ✅ ต้องเหมือน | user + assistant(tool_calls) + tool + assistant (คำว่า 2 tool calls นับแถวที่เกี่ยวกับ tool 2 แถว) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `401` / `invalid x-api-key` = key ผิด (บท 22) · ไม่มีบรรทัด `💻 $ echo hello-from-tool` = Claude ไม่ได้ใช้ tool ครั้งนี้ ถามซ้ำอีกครั้ง (ขั้นที่ 8 ต้องมี 2 คำขอต่อ session) · ขึ้นถาม `Approve?` = ไม่ควรเกิดกับ echo ถ้าเกิดตอบ `n` แล้วแปะผลมา (approval เรียนบท 45)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → agent loop (conversation_loop.py) → Claude (api.anthropic.com) → normalize_response() (แปลงคำตอบ) → run_tool_round() → hermes-data\state.db (messages) → _execute_tool_calls() → handle_function_call() → handler ของ terminal (registry.dispatch) → convert_messages_to_anthropic()
   - ① **CMD (cmd.exe) → agent loop (conversation_loop.py)** (hermes chat → gateway → agent loop): บท 31
   - ② **agent loop (conversation_loop.py) → Claude (api.anthropic.com)** (รอบ 1: ส่ง messages 1 ก้อน + tools 18 ตัว): `_run_api_retry_loop()` `agent/conversation_loop.py:1783` · dump ก้อนที่ 1
   - ③ **Claude (api.anthropic.com) → normalize_response() (แปลงคำตอบ)** (Claude ตอบว่า "ขอใช้ tool"): Claude ไม่ได้รันคำสั่งเอง มันแค่ตอบกลับมาว่าอยากให้ Hermes เรียก tool ชื่อไหน ด้วย argument อะไร พร้อมเลข id ของคำขอนั้น · *เปรียบเทียบ:* เหมือนที่ปรึกษาบอกทางโทรศัพท์ว่า "ช่วยเปิดตู้เย็นดูให้หน่อย" เขาเปิดเองไม่ได้
   - ④ **normalize_response() (แปลงคำตอบ) → run_tool_round()** (มี tool_calls → run_tool_round): `agent/conversation_loop.py:1800`: `run_tool_round if s.assistant_message.tool_calls else finish_text_response`
   - ⑤ **run_tool_round() → hermes-data\state.db (messages)** (จดก่อนทำ): Hermes บันทึกคำขอใช้ tool ลง state.db ก่อนลงมือ ถ้า tool ทำให้ Hermes ล้มกลางทาง (เช่นสั่ง restart ตัวเอง) ตอนกลับมายังรู้ว่าสั่งอะไรไปแล้ว · *เปรียบเทียบ:* เหมือนจดใบสั่งลงสมุดก่อนเข้าครัว ไฟดับกลางทางก็ยังรู้ว่าสั่งอะไรค้างไว้
   - ⑥ **run_tool_round() → _execute_tool_calls() → handle_function_call()** (แจกงาน): `agent._execute_tool_calls()` `agent/turn_tool_round.py:174` → 1 ตัว = ทีละตัว (`run_agent.py:1376`)
   - ⑦ **_execute_tool_calls() → handle_function_call() → handler ของ terminal (registry.dispatch)** (handle_function_call → registry.dispatch): `tools/calls.py:295` → `:261` (บท 40)
   - ⑧ **handler ของ terminal (registry.dispatch) → _execute_tool_calls() → handle_function_call()** (ผลเป็น string JSON): handler ของ terminal (registry.dispatch) → _execute_tool_calls() → handle_function_call()
   - ⑨ **_execute_tool_calls() → handle_function_call() → hermes-data\state.db (messages)** (ห่อเป็น role tool แล้วจด): `make_tool_result_message()` `agent/tool_dispatch_helpers.py:436` · `messages.append()` `agent/tool_executor.py:1196`
   - ⑩ **agent loop (conversation_loop.py) → convert_messages_to_anthropic()** (รอบ 2: แปลงก่อนส่ง): Anthropic ไม่มี role ชื่อ tool ผลของ tool จึงถูกส่งเป็นข้อความของฝั่ง user ที่มีก้อน tool_result และต้องอ้าง id เดียวกับ tool_use · *เปรียบเทียบ:* เหมือนล่ามแปลสมุดของร้านกลับเป็นภาษาของที่ปรึกษา และแนบเลขใบสั่งไปด้วย
   - ⑪ **convert_messages_to_anthropic() → Claude (api.anthropic.com)** (POST รอบ 2): dump ก้อนที่ 2
   - ⑫ **Claude (api.anthropic.com) → agent loop (conversation_loop.py)** (end_turn → จบ): `finish_text_response` · log `Turn ended` (`agent/turn_finalizer.py:384`)
   - ⑬ **agent loop (conversation_loop.py) → CMD (cmd.exe)** (คำตอบขึ้นจอ): agent loop (conversation_loop.py) → CMD (cmd.exe)

#### ขั้นที่ 7: เขียน toolcall.py (ดู tool call 3 ที่)

1. **ทำไปเพื่ออะไร:** ดูของชิ้นเดียวกันในอีก 3 รูป: คำขอที่ส่ง Claude, แถวใน state.db และบรรทัดใน log
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab42\toolcall.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์ toolcall.py แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab42\toolcall.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. เปิดไฟล์ dump 2 ไฟล์ล่าสุด (คำขอที่ส่งไป Claude) แล้วพิมพ์ทีละข้อความ ว่าเป็นข้อความธรรมดา, `tool_use` (Claude ขอใช้ tool) หรือ `tool_result` (ผลที่ส่งกลับไป)
   2. เปิด state.db แบบอ่านอย่างเดียว แล้วพิมพ์แถวของแชตเดียวกัน ให้เห็นว่า Hermes จดคำขอใช้ tool และผลของมันไว้ยังไง
   3. ค้น agent.log หาบรรทัดของแชตเดียวกัน (ส่งคำขอครั้งที่เท่าไร, tool ทำเสร็จ, จบรอบ)
   4. สรุป: ดูเหตุการณ์เดียวกันจาก 3 มุม (บนสาย / ในสมุด / ในบันทึก) อ่านอย่างเดียว ไม่แก้ไฟล์และไม่เรียก Claude

   ```python
   # toolcall.py: ดู tool call / tool result ของแชตล่าสุด จาก 3 ที่ (บท 42)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab42\toolcall.py
   import glob
   import json
   import re
   import sqlite3

   cut = lambda s, n=70: (s if len(s) <= n else s[:n] + "…")
   J = lambda v: json.dumps(v, ensure_ascii=False)

   # --- 1) คำขอที่ส่งไป Claude (request dump จาก compose.dump.yaml) ---
   dumps = sorted(glob.glob("/opt/data/sessions/request_dump_*.json"))[-2:]
   for n, path in enumerate(dumps, 1):
       body = json.load(open(path, encoding="utf-8"))["request"]["body"]
       print(f"คำขอที่ {n}: messages={len(body['messages'])} tools={len(body['tools'])}")
       for i, m in enumerate(body["messages"]):
           c = m["content"]
           for b in (c if isinstance(c, list) else [{"type": "text", "text": c}]):
               if b["type"] == "tool_use":
                   print(f"  [{i}] {m['role']:<9} tool_use    id={b['id']} name={b['name']} input={J(b['input'])}")
               elif b["type"] == "tool_result":
                   print(f"  [{i}] {m['role']:<9} tool_result tool_use_id={b['tool_use_id']}")
                   print(f"      content={b['content']}")
               else:
                   print(f"  [{i}] {m['role']:<9} text        {cut(J(b.get('text', '')))}")

   # --- 2) แถวที่ Hermes เก็บใน state.db (รูปภายใน: role tool + tool_call_id) ---
   sid = json.load(open(dumps[-1], encoding="utf-8"))["session_id"]
   db = sqlite3.connect("file:/opt/data/state.db?mode=ro", uri=True)
   print(f"\nstate.db session={sid[:14]}…")
   rows = db.execute("SELECT role, content, tool_calls, tool_call_id, tool_name, finish_reason"
                     " FROM messages WHERE session_id = ? ORDER BY id", (sid,))
   for k, (role, content, calls, call_id, name, fin) in enumerate(rows, 1):
       if calls:
           tc = json.loads(calls)[0]
           print(f"  #{k} {role:<9} {cut(J(content or ''), 50)} finish={fin}")
           print(f"      tool_calls=[{tc['function']['name']} {tc['function']['arguments']}] id={tc['id']}")
       elif role == "tool":
           print(f"  #{k} {role:<9} tool_call_id={call_id} tool_name={name}")
           print(f"      content={content}")
       else:
           print(f"  #{k} {role:<9} {cut(J(content or ''))} finish={fin}")

   # --- 3) บรรทัดใน agent.log ของ session นี้ ---
   print()
   for line in open("/opt/data/logs/agent.log", encoding="utf-8", errors="replace"):
       if sid in line and ("API call #" in line or "tool " in line and "completed" in line or "Turn ended" in line):
           msg = line.split("] ", 1)[1].split(": ", 1)[1].split(" id=")[0].strip()
           if msg.startswith("Turn ended"):
               msg = " ".join(w for w in msg.split() if w.startswith(("reason=", "api_calls=", "tool_turns=")))
               msg = "Turn ended: " + msg
           print(line[11:19], re.sub(r" model=\S+ provider=\S+", "", msg))
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# toolcall.py ...` | คอมเมนต์: อ่านอย่างเดียว ไม่เรียก Claude | - |
   | 8-9 | `cut / J` | ตัวช่วยตัดข้อความยาว และแปลง Python เป็น JSON | - |
   | 12 | `glob("/opt/data/sessions/request_dump_*.json")[-2:]` | หยิบ dump 2 ไฟล์ล่าสุด = คำขอรอบ 1 และรอบ 2 ของแชตเมื่อกี้ | dump เขียนโดย `agent/turn_api_request.py` (บท 32) |
   | 13-24 | `for n, path in enumerate(dumps, 1): ...` | ไล่ทุกข้อความใน `messages` แล้วพิมพ์ทีละก้อน (block): text / tool_use / tool_result | รูปของ Anthropic ที่ `convert_messages_to_anthropic()` สร้าง |
   | 27-30 | `sid = ... sqlite3.connect("file:...?mode=ro")` | เอา session id จาก dump แล้วเปิด state.db แบบอ่านอย่างเดียว | บท 32 |
   | 31-41 | `SELECT role, content, tool_calls, tool_call_id, tool_name, finish_reason` | พิมพ์แถวของ session นี้ในตาราง `messages` = รูปภายในของ Hermes | `persistence/sqlite/_schema_ddl.py:210` |
   | 44-52 | `for line in open("/opt/data/logs/agent.log" ...)` | หาบรรทัด log ของ session นี้: API call, tool completed, Turn ended | บท 24, 36 |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab42\toolcall.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab42\toolcall.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab42\toolcall.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab42\toolcall.py** (คุณวางโค้ดแล้ว Save): VS Code → lab42\toolcall.py

#### ขั้นที่ 8: รัน toolcall.py 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า tool_use ในคำขอรอบ 2, แถว tool_calls ใน state.db และบรรทัด tool completed ใน log คือเหตุการณ์เดียวกัน (id เดียวกัน)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab42\toolcall.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน toolcall.py ใน container เพื่อดูคำขอ, แถวใน state.db และ log ของแชตเมื่อกี้ (อ่านอย่างเดียว)
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container ทาง stdin (บท 30) · `-u hermes` = รันเป็น user hermes ให้อ่าน state.db, .env และ log ได้ (บท 32) · เปลี่ยนอะไร: ไม่เปลี่ยน (อ่านอย่างเดียว)
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · id, เวลา และตัวเลข token ของคุณต่าง
   **สรุปผลใน 1 ประโยค:** tool_use ในคำขอรอบ 2, แถว tool_calls/tool ใน state.db และ tool completed ใน log คือเหตุการณ์เดียวกัน ผูกด้วย id เดียวกัน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ช่วงบน `คำขอที่ 1` / `คำขอที่ 2` = ของที่ส่งไป Claude 2 ครั้ง ครั้งที่ 2 มี `tool_use` (Claude ขอ) กับ `tool_result` (ผลที่ส่งคืน) เพิ่มเข้าไป
   - ช่วงกลาง `state.db` = สมุดของ Hermes จดแชตเดียวกัน 4 แถว แถว `#3 tool` คือผลของ tool
   - ช่วงล่าง (มีเวลานำหน้า) = บันทึกใน agent.log: ส่งคำขอ #1 → รัน tool เสร็จ → ส่งคำขอ #2 → จบรอบ
   - จุดที่ต้องดู: id ที่ขึ้นต้น `toolu_` เหมือนกันทั้งสามช่วง แปลว่าเป็นเหตุการณ์เดียวกัน

   ```text
   คำขอที่ 1: messages=1 tools=18
     [0] user      text        "Use the terminal tool to run: echo hello-from-tool  Then reply with o…
   คำขอที่ 2: messages=3 tools=18
     [0] user      text        "Use the terminal tool to run: echo hello-from-tool  Then reply with o…
     [1] assistant text        "I'll run that command with the terminal tool."
     [1] assistant tool_use    id=toolu_01Mock88f332ba477a name=terminal input={"command": "echo hello-from-tool"}
     [2] user      tool_result tool_use_id=toolu_01Mock88f332ba477a
         content={"output": "hello-from-tool", "exit_code": 0, "error": null}
   
   state.db session=local-9505b460…
     #1 user      "Use the terminal tool to run: echo hello-from-tool  Then reply with o… finish=None
     #2 assistant "I'll run that command with the terminal tool." finish=tool_calls
         tool_calls=[terminal {"command": "echo hello-from-tool"}] id=toolu_01Mock88f332ba477a
     #3 tool      tool_call_id=toolu_01Mock88f332ba477a tool_name=terminal
         content={"output": "hello-from-tool", "exit_code": 0, "error": null}
     #4 assistant "hello-from-tool" finish=stop
   
   03:16:13 API call #1: in=1234 out=20 total=1254 latency=0.1s
   03:16:13 tool terminal completed (0.13s, 60 chars)
   03:16:13 API call #2: in=1234 out=20 total=1254 latency=0.1s
   03:16:13 Turn ended: reason=text_response(finish_reason=stop) api_calls=2/500 tool_turns=1
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `คำขอที่ 1: messages=1 tools=18` | รอบ 1 มีแค่คำถาม | ✅ ต้องเหมือน | tools 18 ตัว = รายการจากบท 41 (oneshot ตัด clarify) |
   | 2 | `คำขอที่ 2: messages=3 tools=18` | รอบ 2 มี 3 ข้อความ | ✅ ต้องเหมือน | คำถาม + คำตอบรอบ 1 + ผล tool · Claude ไม่จำ จึงส่งทั้งหมดใหม่ |
   | 3 | `[1] assistant tool_use    id=toolu_01Mock88f332ba477a` | คำขอใช้ tool ของ Claude | 🔀 ต่างได้ | `id` ของคุณต่าง (ขึ้นต้น `toolu_`) · `input` เป็น object |
   | 4 | `[2] user      tool_result tool_use_id=toolu_01Mock88f332ba477a` | ผล tool อยู่ในข้อความ user | ✅ ต้องเหมือน | `tool_use_id` ต้องเท่ากับ id บรรทัดบน (`agent/anthropic_message_convert.py:469`) |
   | 5 | `content={"output": "hello-from-tool", "exit_code": 0, "error": null}` | ผลของ terminal เป็น string JSON | ✅ ต้องเหมือน | 3 field: output, exit_code (0 = สำเร็จ), error |
   | 6 | `#2 assistant` | แถว assistant ใน state.db | ✅ ต้องเหมือน | `finish=tool_calls` และคอลัมน์ tool_calls เก็บชื่อ + arguments (string JSON) |
   | 7 | `#3 tool      tool_call_id=toolu_01Mock88f332ba477a tool_name=terminal` | แถวผลของ tool | ✅ ต้องเหมือน | รูปภายในของ Hermes: role tool (แบบ OpenAI) ไม่ใช่ user |
   | 8 | `tool terminal completed (0.13s, 60 chars)` | log ตอนรันเสร็จ | ≈ ใกล้เคียง | `agent/tool_executor.py:1134` · 60 chars = ความยาว string JSON ของผล |
   | 9 | `Turn ended: reason=text_response(finish_reason=stop) api_calls=2/500 tool_turns=1` | turn จบเพราะได้ข้อความธรรมดา | ✅ ต้องเหมือน | 2 คำขอ จากเพดาน 500 (config.yaml ที่ seed) · tool_turns=1 = วน tool 1 รอบ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `IndexError` = ไม่มี dump (ลืมขั้นที่ 4 หรือ 5 เกิดหลังแชต) · มีคำขอแค่ 1 ก้อน หรือ 2 ก้อนคนละ session = Claude ไม่ได้ใช้ tool ถามซ้ำในขั้นที่ 6 · `unable to open database file` = ลืม `-u hermes` · `the input device is not a TTY` = ลืม `-T`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab42\toolcall.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\sessions\request_dump_*.json → hermes-data\state.db (messages) → hermes-data\logs\agent.log
   - ① **CMD (cmd.exe) → lab42\toolcall.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab42\toolcall.py
   - ② **lab42\toolcall.py → docker compose (CLI)** (compose รับ stdin): lab42\toolcall.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → hermes-data\sessions\request_dump_*.json** (อ่าน dump 2 ก้อน (รูปของ Anthropic)): คำขอรอบ 2 มีข้อความเพิ่ม 2 ก้อน: คำตอบรอบแรกของ Claude (มี tool_use) และผล tool (tool_result) ที่อ้าง id เดียวกัน Claude ไม่มีความจำระหว่างคำขอ จึงต้องส่งทั้งหมดไปใหม่ทุกรอบ · *เปรียบเทียบ:* เหมือนโทรหาที่ปรึกษาครั้งที่สอง ต้องเล่าใหม่ว่าเมื่อกี้เขาสั่งอะไร และร้านได้ผลอะไร
   - ⑤ **python3 ใน container (user hermes) → hermes-data\state.db (messages)** (อ่านแถวใน state.db (รูปภายในของ Hermes)): Hermes เก็บแบบ OpenAI: คำขอใช้ tool อยู่ในคอลัมน์ tool_calls ของแถว assistant และผลเป็นแถวแยก role tool ที่มี tool_call_id ชี้กลับ · *เปรียบเทียบ:* สมุดของร้านเขียนแบบของร้านเอง ไม่ได้เขียนแบบที่ที่ปรึกษาใช้
   - ⑥ **python3 ใน container (user hermes) → hermes-data\logs\agent.log** (อ่าน agent.log): `agent/tool_executor.py:1134` (tool completed) · `agent/turn_finalizer.py:384` (Turn ended)
   - ⑦ **hermes-data\logs\agent.log → CMD (cmd.exe)** (ผลขึ้นจอ): hermes-data\logs\agent.log → CMD (cmd.exe)

#### ขั้นที่ 9: เขียน dispatch.py (รัน tool เองแบบที่ loop ทำ)

1. **ทำไปเพื่ออะไร:** แยกครึ่งล่างของ loop ออกมาลองเอง: รัน tool, ห่อผล, แปลงเป็นรูปของ Claude, เจอ error และหลาย tool ในรอบเดียว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab42\dispatch.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์ dispatch.py แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab42\dispatch.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. สร้าง tool call ตัวอย่าง 1 อัน หน้าตาเหมือนที่ Claude ส่งมา (สั่ง terminal ให้รัน `echo hello-from-tool`)
   2. ส่งเข้า `handle_function_call()` ทางเดียวกับที่ agent loop ใช้ รัน tool จริงแล้วพิมพ์ผล
   3. ห่อผลเป็นข้อความ `role: tool` แล้วแปลงเป็นก้อน `tool_result` แบบที่จะส่งให้ Claude
   4. ลองทำพัง 3 แบบ (คำสั่งผิด, ขาด argument, ชื่อ tool ไม่มีจริง) ให้เห็นว่าได้ error เป็น JSON กลับมา โปรแกรมไม่ล้ม
   5. ให้ตัววางแผนบอกว่า tool 4 ตัวที่ขอพร้อมกัน ตัวไหนรันพร้อมกันได้ ตัวไหนต้องรอคิว · ทั้งไฟล์ไม่เรียก Claude ไม่เสียค่า API

   ```python
   # dispatch.py: เรียกทางเดียวกับที่ agent loop ใช้รัน tool แต่ไม่เรียก Claude (บท 42)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab42\dispatch.py
   import json
   import sys
   from types import SimpleNamespace

   sys.path.insert(0, "/opt/hermes")
   from hermes_cli.env_loader import load_hermes_dotenv

   load_hermes_dotenv()
   from tools.calls import handle_function_call
   from agent.tool_dispatch_helpers import _plan_tool_batch_segments, make_tool_result_message
   from agent.anthropic_message_convert import convert_messages_to_anthropic

   # 1) tool call ที่ Claude ส่งมา = ชื่อ + arguments (string JSON) + id
   call = {"id": "toolu_lab42", "type": "function",
           "function": {"name": "terminal", "arguments": json.dumps({"command": "echo hello-from-tool"})}}
   args = json.loads(call["function"]["arguments"])

   # 2) รัน tool จริง (handler ของ terminal ผ่าน registry) ได้ผลเป็น string JSON
   result = handle_function_call("terminal", args, task_id="lab42", tool_call_id=call["id"])
   print("1 result      :", result)

   # 3) ห่อผลเป็นข้อความ role=tool (รูปภายในของ Hermes)
   tool_msg = make_tool_result_message("terminal", result, call["id"])
   print("2 tool msg    :", {k: tool_msg[k] for k in ("role", "tool_call_id", "name")})

   # 4) แปลงเป็นรูปของ Anthropic ก่อนส่ง (role tool → user + tool_result)
   msgs = [{"role": "user", "content": "run it"},
           {"role": "assistant", "content": "", "tool_calls": [call]}, tool_msg]
   _, wire = convert_messages_to_anthropic(msgs)
   print("3 to Claude   :", json.dumps(wire[1:], ensure_ascii=False))

   # 5) ผลเมื่อ tool พัง: ไม่ล้ม loop แต่คืน error เป็น JSON ให้ model อ่าน
   print("4 bad command :", handle_function_call("terminal", {"command": "ls /nope"}, task_id="lab42"))
   print("5 no required :", handle_function_call("read_file", {}, task_id="lab42"))
   print("6 unknown tool:", handle_function_call("fly_to_moon", {}, task_id="lab42"))

   # 6) หลาย tool ในรอบเดียว: แผนว่าตัวไหนรันพร้อมกันได้
   def tc(name, **a):  # ใน loop จริง tool call เป็น object ที่มี .id และ .function.name
       return SimpleNamespace(id=name, function=SimpleNamespace(name=name, arguments=json.dumps(a)))

   batch = [tc("read_file", path="/opt/data/SOUL.md"), tc("web_search", query="hermes"),
            tc("terminal", command="date -u"), tc("read_file", path="/opt/data/config.yaml")]
   for kind, calls in _plan_tool_batch_segments(batch):
       print(f"7 plan        : {kind:<10} {[c.function.name for c in calls]}")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# dispatch.py ...` | คอมเมนต์: ไม่เรียก Claude แต่รันคำสั่งจริงใน container | - |
   | 7-11 | `load_hermes_dotenv() / import handle_function_call ...` | เตรียมของจริง 4 ชิ้นที่ loop ใช้ | `tools/calls.py`, `agent/tool_dispatch_helpers.py`, `agent/anthropic_message_convert.py` |
   | 16-18 | `call = {"id": ..., "function": {"name": "terminal", "arguments": ...}}` | tool call รูปภายในของ Hermes: `arguments` เป็น **string** JSON ต้อง `json.loads` ก่อน | `agent/transports/anthropic.py:99` สร้างแบบนี้ |
   | 21-22 | `handle_function_call("terminal", args, ...)` | ทางเดียวกับที่ loop เรียก: hook → registry.dispatch → handler | `tools/calls.py:295` |
   | 25-26 | `make_tool_result_message("terminal", result, call["id"])` | ห่อผลเป็นข้อความ `role: tool` ที่มี `tool_call_id` | `agent/tool_dispatch_helpers.py:436` |
   | 29-32 | `convert_messages_to_anthropic(msgs)` | แปลงเป็นรูปที่ส่งให้ Claude: `tool_use` ↔ `tool_result` | `agent/anthropic_message_convert.py:761` |
   | 35-37 | `"ls /nope" / read_file {} / fly_to_moon` | 3 แบบของความผิดพลาด: คำสั่งพัง, argument ขาด, ไม่มี tool นี้ | คำสั่งพัง = handler ของ terminal · argument ขาด `tools/arg_validation.py:119` · ไม่มี tool `tools/registry.py:1022` |
   | 40-46 | `_plan_tool_batch_segments(batch)` | ถ้า Claude ขอหลาย tool ในรอบเดียว ตัวไหนรันพร้อมกันได้ | `agent/tool_dispatch_helpers.py:215` |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab42\dispatch.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: `del lab42\dispatch.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab42\dispatch.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab42\dispatch.py** (คุณวางโค้ดแล้ว Save): VS Code → lab42\dispatch.py

#### ขั้นที่ 10: รัน dispatch.py (ไม่เรียก Claude) 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าผลของ tool เป็น string JSON เสมอ แม้ตอนพัง และเห็นแผนรันพร้อมกัน/ทีละตัว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab42\dispatch.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน dispatch.py ใน container ให้ Hermes รัน tool เองโดยไม่ถาม Claude แล้วดูผลทั้งแบบสำเร็จและแบบพัง
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container ทาง stdin (บท 30) · `-u hermes` = รันเป็น user hermes ให้อ่าน state.db, .env และ log ได้ (บท 32) · สคริปต์รัน `echo` และ `ls /nope` จริงใน container (ไม่แก้ไฟล์) · `read_file` กับ `fly_to_moon` ไม่ถูกรันเพราะไม่ผ่านการเช็ก · ข้อ 7 แค่วางแผน ไม่ได้รัน 4 tool นั้นจริง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่ต่อเน็ต
   **สรุปผลใน 1 ประโยค:** tool คืน string JSON เสมอ แม้ตอนพัง Hermes ห่อเป็น role tool แล้วแปลงเป็น tool_use/tool_result และวางแผนให้ tool ที่อ่านอย่างเดียวรันพร้อมกัน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัด `1` = ผลของ tool เป็นข้อความ JSON สั้น ๆ: output, exit_code, error
   - บรรทัด `2` = Hermes ห่อผลนั้นเป็นข้อความ `role: tool` ติดเลข id ไว้
   - บรรทัด `3` = หน้าตาที่ส่งให้ Claude จริง: ฝั่ง assistant มี `tool_use` ฝั่ง user มี `tool_result` เลข id เดียวกัน
   - บรรทัด `4`-`6` = ทำพัง 3 แบบ ทุกแบบได้ JSON กลับมา ไม่มี error สีแดงเด้ง Claude จึงอ่านแล้วแก้ตัวได้
   - บรรทัด `7` = แผนรัน: 2 ตัวที่แค่อ่านรันพร้อมกัน ส่วน terminal กับตัวที่ตามหลังรันทีละตัว

   ```text
   1 result      : {"output": "hello-from-tool", "exit_code": 0, "error": null}
   2 tool msg    : {'role': 'tool', 'tool_call_id': 'toolu_lab42', 'name': 'terminal'}
   3 to Claude   : [{"role": "assistant", "content": [{"type": "tool_use", "id": "toolu_lab42", "name": "terminal", "input": {"command": "echo hello-from-tool"}}]}, {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_lab42", "content": "{\"output\": \"hello-from-tool\", \"exit_code\": 0, \"error\": null}"}]}]
   4 bad command : {"output": "ls: cannot access '/nope': No such file or directory", "exit_code": 2, "error": null}
   5 no required : {"error": "read_file is missing required argument(s): path. The tool was NOT invoked. Valid parameters: path, offset, limit."}
   6 unknown tool: {"error": "Unknown tool: fly_to_moon"}
   7 plan        : parallel   ['read_file', 'web_search']
   7 plan        : sequential ['terminal', 'read_file']
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `1 result      : {"output": "hello-from-tool", "exit_code": 0, "error": null}` | ผลจาก handler ตัวจริง | ✅ ต้องเหมือน | เหมือน content ในขั้นที่ 8 ทุกตัวอักษร |
   | 2 | `2 tool msg    : {'role': 'tool', 'tool_call_id': 'toolu_lab42', 'name': 'terminal'}` | ห่อเป็นข้อความ role tool | ✅ ต้องเหมือน | `make_tool_result_message()` (`agent/tool_dispatch_helpers.py:436`) |
   | 3 | `"type": "tool_result", "tool_use_id": "toolu_lab42"` | หลังแปลง: ผลไปอยู่ใน user + tool_result | ✅ ต้องเหมือน | id เดียวกับ tool_use ข้างหน้า |
   | 4 | `"exit_code": 2, "error": null}` | คำสั่งพัง แต่ tool ไม่พัง | ✅ ต้องเหมือน | exit_code ≠ 0 บอก Claude ว่าคำสั่งล้มเหลว |
   | 5 | `The tool was NOT invoked.` | argument ขาด = ไม่รันเลย | ✅ ต้องเหมือน | `tools/arg_validation.py:119` บอกชื่อ argument ที่ถูกให้ Claude แก้ |
   | 6 | `{"error": "Unknown tool: fly_to_moon"}` | ไม่มี tool ชื่อนี้ | ✅ ต้องเหมือน | `tools/registry.py:1022` |
   | 7 | `7 plan        : parallel   ['read_file', 'web_search']` | 2 ตัวแรกรันพร้อมกันได้ | ✅ ต้องเหมือน | อยู่ใน `_PARALLEL_SAFE_TOOLS` (`agent/tool_dispatch_helpers.py:36`) |
   | 8 | `7 plan        : sequential ['terminal', 'read_file']` | terminal เป็นด่านกั้น | ✅ ต้องเหมือน | terminal ปิดช่วงพร้อมกัน · read_file ที่เหลือตัวเดียวหลังมันถูกลดเป็นทีละตัว (ช่วงที่มีไม่ถึง 2 ตัว) ถ้ามี 2 ตัวขึ้นไปจะรวมกันรันพร้อมกันได้ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `ModuleNotFoundError` = ลืมบรรทัด `sys.path.insert` · `the input device is not a TTY` = ลืม `-T` · `AttributeError: 'dict' object has no attribute 'function'` = บรรทัด `def tc` ไม่ใช้ `SimpleNamespace`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab42\dispatch.py → docker compose (CLI) → python3 ใน container (user hermes) → _execute_tool_calls() → handle_function_call() → handler ของ terminal (registry.dispatch) → convert_messages_to_anthropic()
   - ① **CMD (cmd.exe) → lab42\dispatch.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab42\dispatch.py
   - ② **lab42\dispatch.py → docker compose (CLI)** (compose รับ stdin): lab42\dispatch.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → _execute_tool_calls() → handle_function_call()** (handle_function_call("terminal", args)): `tools/calls.py:295`
   - ⑤ **_execute_tool_calls() → handle_function_call() → handler ของ terminal (registry.dispatch)** (registry.dispatch → handler): `tools/calls.py:261`
   - ⑥ **python3 ใน container (user hermes) → convert_messages_to_anthropic()** (ห่อ + แปลงเป็นรูปของ Claude): `make_tool_result_message()` → `convert_messages_to_anthropic()`
   - ⑦ **python3 ใน container (user hermes) → _execute_tool_calls() → handle_function_call()** (ลอง 3 แบบที่พัง): tool ไม่โยน error ใส่ loop แต่คืน JSON ที่มีคำว่า error กลับไปเป็นผลปกติ Claude อ่านแล้วแก้คำขอเองได้ในรอบถัดไป loop ไม่ล้ม · *เปรียบเทียบ:* เหมือนพ่อครัวเขียนโน้ตกลับว่า "ไม่มีวัตถุดิบนี้" แทนการเดินออกจากครัว
   - ⑧ **python3 ใน container (user hermes) → _execute_tool_calls() → handle_function_call()** (วางแผนหลาย tool ในรอบเดียว): tool ที่แค่อ่าน (read_file, web_search) รันพร้อมกันได้ แต่ terminal อาจแก้ไฟล์ จึงเป็นด่านกั้นที่ต้องรอให้ตัวก่อนหน้าเสร็จ ตัวที่เหลือตัวเดียวหลังมันก็รันทีละตัว ลำดับผลยังตรงกับลำดับที่ Claude ขอ · *เปรียบเทียบ:* จานเย็นหลายจานจัดพร้อมกันได้ แต่จานที่ต้องใช้เตาเดียวกันต้องรอคิว
   - ⑨ **_execute_tool_calls() → handle_function_call() → CMD (cmd.exe)** (ผลขึ้นจอ): _execute_tool_calls() → handle_function_call() → CMD (cmd.exe)

#### ขั้นที่ 11: ปิดสวิตช์ dump

1. **ทำไปเพื่ออะไร:** กลับไปใช้ compose.yaml v4 อย่างเดียว (dump เขียนไฟล์ทุกคำขอ ไม่ควรเปิดค้าง)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิด Hermes ใหม่แบบปกติ ปิดการจดสำเนาคำขอ
4. **อธิบาย:** ไม่มี `-f compose.dump.yaml` = env กลับเป็นแบบเดิม compose จึง Recreate อีกครั้ง · ไฟล์ dump 2 ไฟล์ยังอยู่ใน `hermes-data\sessions` (ลบด้วยคำสั่งขั้นที่ 5 ได้) · เปลี่ยนอะไร: container ใหม่ที่ไม่มี `HERMES_DUMP_REQUESTS`
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Recreate
    Container hermes-learn-hermes-1 Recreated
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** ยังเห็น dump ใหม่ในแชตถัดไป = ยังไม่ได้รันกล่องนี้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → agent loop (conversation_loop.py)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up ไฟล์เดียว): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (env ต่าง → Recreate): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → agent loop (conversation_loop.py)** (gateway เริ่มใหม่ไม่มีสวิตช์): Docker Engine (WSL2) → agent loop (conversation_loop.py)

#### ขั้นที่ 12: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```

   **คำสั่งนี้ทำอะไร:** ย้ายหน้าต่าง CMD กลับไปที่ repo บทเรียน เพื่อทำขั้น GitHub ท้ายบท
4. **อธิบาย:** เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-anatomy>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ clone (บท 08)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน** · **PR นี้รวมการเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากบท 41 ไว้ด้วย** (บท 41 ผ่านบน Windows แล้ว)

#### ขั้นที่ 13: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 42 ที่ยังอยู่ใน PR #90
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 90
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `claude/project-thread-5iwb49` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 42 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-5iwb49'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 14: เปิดเว็บบทเรียนดูบท 42

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/42-tool-calls.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 15: ดึง commit ที่แก้ตามผลจริงของคุณ

1. **ทำไปเพื่ออะไร:** หลัง Claude อัปเดต PR ตามผลที่คุณแปะ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึงการแก้ล่าสุดของ PR จาก GitHub ลงเครื่อง
4. **อธิบาย:** บน branch ของ PR `git pull` ดึง commit ใหม่ของ branch นั้น · เปลี่ยนอะไร: ไฟล์ในเครื่อง · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) ถ้ายังไม่มีอะไรใหม่ขึ้น `Already up to date.`
   ```text
   Updating ...
   Fast-forward
   ```
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 90` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 16: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 90
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 17: merge บท 42

1. **ทำไปเพื่ออะไร:** รวมบท 42 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 90 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 42 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 42 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#90 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 18: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 42 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 19: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 42 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 42 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #90 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 20: ให้ submodule ตรงหมุด

1. **ทำไปเพื่ออะไร:** hermes-agent ตรงกับ commit ที่ปักหมุดของ main
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git submodule update --init
   ```

   **คำสั่งนี้ทำอะไร:** ทำให้โค้ด hermes-agent ในเครื่องตรงกับ commit ที่ปักหมุดไว้
4. **อธิบาย:** หมุดไม่เปลี่ยนในบทนี้ จึงไม่มี output · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** `fatal: ...` = แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): upstream/hermes-agent อยู่ที่ a6d60eda

#### ขั้นที่ 21: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #90 ...`
6. **ถ้า error:** ไม่เห็น #90 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 22: ติด tag lesson-42

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-42 --target main --title "Lesson 42" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-42 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-42` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-42
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-42 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-42 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 23: build เว็บและ /v/42/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/42/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/42/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/42/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #88
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 24: ปิดเว็บบทเรียน

1. **ทำไปเพื่ออะไร:** ปิด container ของเว็บเมื่อดูเสร็จ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose down
   ```

   **คำสั่งนี้ทำอะไร:** ปิดเว็บบทเรียนที่เปิดไว้ใน Docker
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

**(1) model ไม่ได้ลงมือเอง:** ทุกการกระทำของ agent ผ่านจุดเดียวคือ loop ที่รับ tool call แล้วรันเอง ระบบหลาย agent ควรมีจุดนี้จุดเดียวต่อ agent เพื่อใส่สิทธิ์ log และ approval (บท 45) · **(2) id ผูกคำขอกับผล:** ห้องที่ Hermes หลายตัวคุยกัน ควรให้ทุกงานมี id แบบ `tool_call_id` เพื่อจับคู่คำขอ ผล และ log ได้ · **(3) จดก่อนทำ:** งานที่มีผลข้างเคียง (deploy, แก้ไฟล์) ให้บันทึกเจตนาก่อนลงมือ กลับมาหลังล้มจะได้รู้ว่าทำค้างอะไร · **(4) error เป็นข้อมูล:** คืน error เป็นผลให้ agent อ่าน แทนการล้มทั้งระบบ · **(5) รูปภายในรูปเดียว:** Hermes เก็บแบบ OpenAI แล้วแปลงตอนส่ง ทำให้เปลี่ยน provider ได้ ระบบของคุณก็ควรมี format กลางของข้อความระหว่าง agent

## 9. Quiz

ใครเป็นคนรันคำสั่ง `echo hello-from-tool` จริง ๆ
   - Claude บนเซิร์ฟเวอร์ของ Anthropic
   - **Hermes ใน container หลังได้ tool call จาก Claude**
   - Windows CMD
   - Docker Desktop
   (Claude ตอบเป็น `tool_use` แล้ว `run_tool_round()` → `handle_function_call()` รันใน container)
ในคำขอรอบ 2 ผลของ tool อยู่ในข้อความ role อะไร
   - tool
   - assistant
   - **user (ก้อน tool_result)**
   - system
   (Anthropic ไม่มี role tool · `agent/anthropic_message_convert.py:465` ใส่ใน `user`)
อะไรทำให้ loop รู้ว่าต้องส่งคำขอรอบใหม่
   - **คำตอบมี tool_calls (stop_reason tool_use)**
   - ครบ 2 รอบเสมอ
   - ผู้ใช้กด Enter
   - log เขียนเสร็จ
   (`agent/conversation_loop.py:1800`)
ทำไม Hermes จดแถว assistant ที่มี tool_calls ลง state.db ก่อนรัน tool
   - ให้เร็วขึ้น
   - Anthropic บังคับ
   - เพื่อประหยัด token
   - **ถ้า tool ทำให้ Hermes ล้ม/restart ตอนกลับมายังรู้ว่าสั่งอะไรไปแล้ว**
   (`agent/turn_tool_round.py:116-136` และ docstring `:55-58`)
Claude ขอ read_file 2 ตัวกับ terminal 1 ตัวในรอบเดียว Hermes ทำยังไง
   - รันพร้อมกันทั้ง 3
   - **read_file ที่ติดกันรันพร้อมกันได้ terminal เป็นด่านกั้นรันทีละตัว และผลเรียงตามลำดับที่ขอ**
   - ปฏิเสธทั้งหมด
   - รันแค่ตัวแรก
   (`_plan_tool_batch_segments()` `agent/tool_dispatch_helpers.py:215` · ผลข้อ 7 ขั้นที่ 10)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #90
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #90, tag `lesson-42`, `/v/42/` เปิดได้, ปิด issue #88

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋) โดยเฉพาะ `del ...request_dump_*.json` และคำตอบของ Claude ตัวจริง
- ใน cloud Claude เป็น mock จึงไม่เห็นกรณี Claude ขอหลาย tool ในรอบเดียวจริง (ขั้นที่ 10 จำลองแผนให้ดูแทน)
- tool ที่ loop จัดการเอง (เช่น memory, todo, delegate_task) ไม่ผ่าน `handle_function_call()` เรียนในบทที่เกี่ยวข้อง (บท 51, phase 7)

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| `stop_reason` (เหตุที่ model หยุดตอบ) | field ในคำตอบของ Anthropic ที่บอกว่าทำไมคำตอบจบ: `tool_use` = ขอใช้ tool (loop ต้องวนต่อ), `end_turn` = ตอบเสร็จแล้ว (loop จบ) · Hermes แปลงเป็น `finish_reason` แบบ OpenAI (`tool_calls` / `stop`) | เหมือนที่ปรึกษาวางสายแล้วบอกว่า "รอผลจากร้านก่อน" หรือ "จบแล้ว" |
| tool round (`run_tool_round()` รอบของ tool) | ช่วงใน agent loop หลัง Claude ขอใช้ tool: จดคำขอลง state.db → รัน tool ทุกตัวที่ขอ → ต่อท้ายผลเป็นข้อความ role tool → ส่งคำขอรอบใหม่ · 1 คำถามที่ใช้ tool 1 ครั้ง = 2 คำขอ | เหมือนรอบที่พนักงานวางสายไปทำงานตามใบสั่ง แล้วโทรกลับไปเล่าผล |
| `tool_call_id` / `tool_use_id` (เลขใบสั่งของ tool) | id ที่ Claude ใส่ในก้อน `tool_use` (ขึ้นต้น `toolu_`) ผลของ tool ต้องอ้าง id เดียวกันเสมอ ใน state.db อยู่คอลัมน์ `tool_call_id` และบนสายอยู่ใน `tool_use_id` ของก้อน `tool_result` | เหมือนเลขใบสั่งที่แนบไปกับจานทุกจาน ร้านจะได้รู้ว่าจานไหนของใบสั่งไหน |
| ข้อความ `role: tool` (ผล tool แบบภายในของ Hermes) | Hermes เก็บผลของ tool เป็นข้อความ `{role: tool, tool_call_id, name, content}` แบบ OpenAI ตอนส่งไป Anthropic ตัวแปลงเปลี่ยนเป็นข้อความ `user` ที่มีก้อน `tool_result` เพราะ Anthropic ไม่มี role tool | เหมือนสมุดร้านที่จดแบบของร้านเอง แล้วล่ามแปลเป็นภาษาของที่ปรึกษาตอนโทร |
| จดก่อนทำ (persist before execute) | กติกาของ `run_tool_round()`: บันทึกแถว assistant ที่มี tool_calls ลง state.db ก่อนรัน tool ถ้าบันทึกไม่ได้จะไม่รันเลย เพื่อให้ Hermes ที่ล้มหรือ restart กลางทางรู้ว่าสั่งอะไรไปแล้ว | เหมือนจดใบสั่งลงสมุดก่อนเข้าครัว ไฟดับก็ยังรู้ว่าค้างอะไรอยู่ |
| แผนรัน tool หลายตัว (parallel / sequential) | ถ้า Claude ขอหลาย tool ในรอบเดียว `_plan_tool_batch_segments()` แบ่งเป็นช่วง: tool ที่แค่อ่าน (read_file, web_search) รันพร้อมกัน ส่วน tool ที่อาจแก้ของ เช่น terminal เป็นด่านกั้นรันทีละตัว ผลเรียงตามลำดับที่ขอ | จานเย็นหลายจานทำพร้อมกันได้ จานที่ใช้เตาเดียวกันต้องรอคิว |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [tool call (tool_use / tool_result)](24-read-logs.md) (บท 24) · [tool_use / tool_result](32-message-json.md) (บท 32) · [agent loop (run_conversation())](27-prompt-journey.md) (บท 27) · [dispatch (ส่งงานให้ handler ตามชื่อ tool)](40-tool-registry.md) (บท 40) · [tool registry / ToolEntry (สมุดรายชื่อ tool)](40-tool-registry.md) (บท 40) · [request dump (HERMES_DUMP_REQUESTS)](32-message-json.md) (บท 32)
<!-- glossary:end -->
