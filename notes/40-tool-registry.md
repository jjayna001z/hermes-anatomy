# บท 40: tool registry และ schema

- Phase 4: Tools และ security · anatomy: `tools` · shell: [CMD] (บางคำสั่งรันใน container ผ่าน `docker compose exec`)
- issue #82 · PR #84 · หน้าเว็บ `site/lessons/40-tool-registry.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ผ่านบน Windows แล้วทุกขั้น (2026-12-15)** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-15) กับ image v0.23.6 · **บทนี้ไม่เรียก Claude และไม่ต่อเน็ต**
> **ไฟล์ที่สร้างเอง:** `hermes-docker\lab40\registry.py`, `schema.py`, `mytool.py` · บท 38-39 ไม่มีใน Timeline บทนี้ต่อจากบท 37
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** tool หนึ่งตัวมี 2 ซีก: **schema** (ชื่อ + คำอธิบาย + parameters แบบ JSON Schema) ที่ model อ่าน และ **handler** (ฟังก์ชัน Python) ที่ทำงานจริง · ตอน Hermes เริ่ม ไฟล์ tool แต่ละไฟล์ถูก import แล้วเรียก `registry.register()` ฝากทั้งสองซีกไว้ใน**สมุดรายชื่อ (registry)** เป็น `ToolEntry` · ก่อนส่งคำขอ `get_definitions()` คัดเฉพาะตัวที่ `check_fn` ผ่าน แปลงเป็นรูป OpenAI `{"type": "function", ...}` แล้ว adapter ของ Anthropic เปลี่ยน `parameters` เป็น `input_schema` · พอ Claude ขอใช้ tool `dispatch()` เปิดสมุดหาชื่อ เช็ก argument กับ schema แล้วเรียก handler ผลกลับเป็นข้อความ JSON เสมอ

เส้นทางย่อ: ไฟล์ tool → register() → สมุด ToolEntry → check_fn คัด → OpenAI → input_schema → Claude → dispatch → handler

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** พ่อครัวแต่ละคน (handler) เขียนการ์ดเมนูของตัวเอง (schema) แล้วลงชื่อในสมุดพนักงาน (registry) · เช้านี้ใครไม่มา (check_fn ไม่ผ่าน) เมนูนั้นไม่ถูกพิมพ์ · เมนูที่พิมพ์ถูกแปลเป็นภาษาที่ที่ปรึกษา (Claude) อ่าน · พอลูกค้าสั่ง ผู้จัดการเปิดสมุดส่งใบสั่งให้พ่อครัวคนนั้นถูกคน

1. **สถานี 1 · ไฟล์ tool ถูก import:** import tools.schemas ครั้งแรก = discover_builtin_tools() import ไฟล์ใน _TOOL_MODULES 38 ไฟล์ทีละไฟล์ · *ร้านอาหาร:* พ่อครัวทุกคนมาถึงร้านตอนเช้า
2. **สถานี 2 · register() ตอน import:** บรรทัดล่างสุดของไฟล์เรียก registry.register(name, toolset, schema, handler, check_fn, emoji) · schema ที่ไม่ใช่ dict ถูกปฏิเสธทันที · *ร้านอาหาร:* พ่อครัวลงชื่อในสมุด แนบการ์ดเมนูของตัวเอง
3. **สถานี 3 · สมุดมี 68 ToolEntry:** ToolEntry 1 แถว = name, toolset, schema, handler, check_fn, is_async, emoji, max_result_size_chars ... · ชื่อซ้ำข้าม toolset ถูกปฏิเสธ · *ร้านอาหาร:* สมุดพนักงาน 68 ชื่อ แบ่งเป็น 30 แผนก
4. **สถานี 4 · check_fn คัดตัวที่ไม่พร้อม:** ก่อนส่ง ทุกตัวที่มี check_fn ถูกถามว่าพร้อมไหม (จำคำตอบ 30 วินาที) · ตัวที่ไม่ผ่านหายจากรายการเงียบ ๆ · *ร้านอาหาร:* เช็กว่าพ่อครัวคนไหนมาทำงานวันนี้
5. **สถานี 5 · get_definitions: รูปกลาง OpenAI:** ห่อ schema เป็น {'type': 'function', 'function': {name, description, parameters}} ซึ่งเป็นรูปเดียวที่ Hermes ใช้ภายใน · *ร้านอาหาร:* พิมพ์เมนูของวันนี้แบบมาตรฐานของร้าน
6. **สถานี 6 · adapter แปลงเป็นของ Anthropic:** convert_tools_to_anthropic() ถอดเปลือก function และเปลี่ยนชื่อ parameters → input_schema (ตัด anyOf/oneOf ชั้นบนสุดที่ Anthropic ไม่รับ) · *ร้านอาหาร:* แปลเมนูเป็นภาษาที่ที่ปรึกษาอ่าน
7. **สถานี 7 · Claude อ่าน tools[]:** model เห็นแค่ชื่อ คำอธิบาย และ parameters ไม่เห็นโค้ด handler · เลือกเรียก tool โดยส่งชื่อ + input ที่ตรง schema (บท 32) · *ร้านอาหาร:* ที่ปรึกษาอ่านเมนู แล้วบอกว่าจะสั่งอะไร
8. **สถานี 8 · dispatch เปิดสมุดเรียก handler:** หาชื่อในสมุด → เช็ก argument (tool ในตัวขาด required = ไม่เรียก) → เรียก handler → ผลเป็น string JSON เสมอ ถ้าพังก็ห่อเป็น {'error': ...} · *ร้านอาหาร:* ผู้จัดการเปิดสมุดส่งใบสั่งให้พ่อครัวคนที่ถูก

### สถานีทีละสถานี

1. **ไฟล์ tool: 1 ไฟล์ มีได้หลาย tool**
   - โปรแกรมทำอะไร: แต่ละไฟล์ใน `tools/` ประกาศ schema (dict) + handler (ฟังก์ชัน) แล้วเรียก `registry.register()` ที่ระดับไฟล์ จึงทำงานทันทีตอน import · ไม่มีการสแกนโฟลเดอร์ ไฟล์ต้องอยู่ในรายชื่อ `_TOOL_MODULES`
   - 🍜 ในร้านอาหาร: พ่อครัวแต่ละคนมาพร้อมการ์ดเมนูที่เขียนเอง
   - เห็นได้ที่: Hands-on ขั้นที่ 4-5 · โค้ด: `tools/registry.py:129`
   - ของที่ถืออยู่ในมือ:

   ```text
   _TOOL_MODULES = 38 ชื่อ (todo_tool, terminal_tool, ...)
   ```
2. **register(): ฝากสองซีกไว้ในสมุด**
   - โปรแกรมทำอะไร: ตรวจว่า schema เป็น dict และ `parameters` เป็น object แล้วสร้าง `ToolEntry` · ชื่อที่มีอยู่แล้วในอีก toolset ถูกปฏิเสธ (ต้อง `override=True`)
   - 🍜 ในร้านอาหาร: ลงชื่อในสมุด ห้ามใช้ชื่อซ้ำกับพ่อครัวแผนกอื่น
   - เห็นได้ที่: grep ขั้นที่ 4, mytool.py ขั้นที่ 12 · โค้ด: `tools/registry.py:778`
   - ของที่ถืออยู่ในมือ:

   ```text
   registry.register(name="todo_list", toolset="todo", schema=TODO_SCHEMA, ...)
   ```
3. **ToolEntry: 1 แถวในสมุด**
   - โปรแกรมทำอะไร: name, toolset, schema, handler, check_fn, requires_env, is_async, description, emoji, max_result_size_chars ... · model เห็นแค่ schema ส่วนที่เหลือ Hermes ใช้เอง
   - 🍜 ในร้านอาหาร: แถวในสมุด: ชื่อ แผนก การ์ดเมนู ตัวพ่อครัว และเงื่อนไขว่าวันไหนทำงานได้
   - เห็นได้ที่: registry.py ขั้นที่ 8 · โค้ด: `tools/registry.py:152`
   - ของที่ถืออยู่ในมือ:

   ```text
   toolset: terminal · emoji: 💻 · handler: _handle_terminal
   max_result: 100,000 chars · required: ['command']
   ```
4. **check_fn: วันนี้พร้อมไหม**
   - โปรแกรมทำอะไร: ฟังก์ชันไม่มี argument ตอบ True/False เช่น มี key ไหม มีโปรแกรมไหม · ไม่ผ่านหรือ error = ตัดทิ้งเงียบ ๆ · คำตอบถูกจำไว้ 30 วินาที
   - 🍜 ในร้านอาหาร: ดูตารางเข้างาน พ่อครัวที่ไม่มา เมนูของเขาไม่ถูกพิมพ์
   - เห็นได้ที่: registry.py ขั้นที่ 8 · โค้ด: `tools/registry.py:954`
   - ของที่ถืออยู่ในมือ:

   ```text
   check_fn: 36 pass, 32 fail
   ```
5. **get_definitions: รูปกลางของ Hermes**
   - โปรแกรมทำอะไร: `_definition()` ห่อ schema เป็นรูป OpenAI `{"type": "function", "function": {...}}` · บางตัวปรับคำอธิบายตามค่าตั้ง (`dynamic_schema_overrides`)
   - 🍜 ในร้านอาหาร: เมนูมาตรฐานของร้าน พิมพ์ทุกเช้าจากการ์ดที่ผ่านการเช็ก
   - เห็นได้ที่: schema.py ขั้นที่ 10 · โค้ด: `tools/registry.py:978`
   - ของที่ถืออยู่ในมือ:

   ```text
   keys: ['type', 'function']
   ```
6. **adapter: parameters → input_schema**
   - โปรแกรมทำอะไร: provider แต่ละเจ้ารับรูปต่างกัน · ของ Anthropic ใช้ `name`, `description`, `input_schema` · ตัดชื่อซ้ำทิ้ง (Anthropic ตอบ 400 ถ้าชื่อซ้ำ)
   - 🍜 ในร้านอาหาร: แปลเมนูเป็นภาษาของที่ปรึกษา เนื้อหาเดิม แค่หัวข้อต่าง
   - เห็นได้ที่: schema.py ขั้นที่ 10 · โค้ด: `agent/anthropic_message_convert.py:144`
   - ของที่ถืออยู่ในมือ:

   ```text
   ['type', 'function'] -> ['name', 'description', 'input_schema']
   ```
7. **Claude: เห็นแค่การ์ดเมนู**
   - โปรแกรมทำอะไร: description คือสิ่งเดียวที่สอนว่าใช้ tool เมื่อไร · parameters บอกว่าต้องส่งอะไร · Claude ไม่เห็น handler และไม่รู้ว่ามี tool ที่ถูกตัดออก
   - 🍜 ในร้านอาหาร: ที่ปรึกษาสั่งได้เฉพาะเมนูที่อยู่ในมือ
   - เห็นได้ที่: บท 32 (dump) และบท 36 · โค้ด: `agent/anthropic_adapter.py:735`
   - ของที่ถืออยู่ในมือ:

   ```text
   tool_use: {"name": "terminal", "input": {"command": "date -u"}}
   ```
8. **dispatch: ส่งใบสั่งเข้าครัว**
   - โปรแกรมทำอะไร: ไม่มีชื่อ = `Unknown tool` · tool ในตัวขาด required = ไม่เรียก · tool ภายนอกที่ปิด schema (`additionalProperties: false`) แต่ส่งชื่อแปลก = ไม่เรียก · handler พัง = ห่อเป็น error JSON
   - 🍜 ในร้านอาหาร: ผู้จัดการเช็กใบสั่งก่อนส่งเข้าครัว ใบสั่งผิดตีกลับพร้อมบอกเหตุผล
   - เห็นได้ที่: mytool.py ขั้นที่ 12 · โค้ด: `tools/registry.py:1014`
   - ของที่ถืออยู่ในมือ:

   ```text
   terminal is missing required argument(s): command. The tool was NOT invoked.
   ```

## 1. เป้าหมาย

- เข้าใจว่า tool = schema (ที่ model อ่าน) + handler (ที่ Hermes รัน) และ description สำคัญยังไง
- รู้ว่า tool เข้าสมุด registry ตอน import ผ่าน <code>registry.register()</code> และ ToolEntry เก็บอะไร
- รู้ว่าก่อนส่ง check_fn คัด tool ที่ไม่พร้อมออก แล้ว schema ถูกห่อเป็นรูป OpenAI และแปลงเป็น <code>input_schema</code> ของ Anthropic
- รู้ว่า dispatch เช็ก argument ต่างกันระหว่าง tool ในตัวกับ tool ภายนอก และคืน error เป็น JSON เสมอ

## 1.1 ความรู้ที่ต้องมีก่อน

บท 17 (ไฟล์ใน image อยู่ที่ /opt/hermes) · บท 30-31 (`python3 - < ไฟล์`, แผนที่โค้ด) · บท 32 (รูป tools[] ในคำขอ, tool_use) · บท 36 (tools 18 ตัวในคำขอจริง) · บท 38-39 ไม่มีใน Timeline ไม่ต้องทำ


## 2. เข้าใจก่อนลงมือ
### 2.1 tool หนึ่งตัวมี 2 ซีก
model ทำอะไรในเครื่องเองไม่ได้ มันทำได้แค่ **ขอ** ให้ Hermes ทำ (บท 23, 32) · ของที่ทำให้ขอได้คือ **tool** ซึ่งมี 2 ซีกที่อยู่คนละที่:

| ซีก | คืออะไร | ใครเห็น | ตัวอย่าง (todo_list) |
|---|---|---|---|
| **schema** | dict ที่มี `name`, `description`, `parameters` (JSON Schema) | model (ส่งไปใน `tools[]` ทุกคำขอ) | `TODO_SCHEMA` `tools/todo_tool.py:241` |
| **handler** | ฟังก์ชัน Python รับ `args` (dict) คืน string JSON | Hermes เท่านั้น model ไม่เห็นโค้ด | `lambda args, **kw: todo_tool(...)` `tools/todo_tool.py:346` |
**description** คือคำสั่งสอนเดียวที่ model มีว่าใช้ tool นี้เมื่อไรและยังไง · docs ยืนยันว่า model เห็นค่าใน `schema["description"]` ไม่ใช่ argument `description=` ของ `register()` (`website/docs/developer-guide/tools-runtime.md:46`)

### 2.2 ชีวิตของ tool ตั้งแต่ import ถึงถูกเรียก

| ลำดับ | เกิดอะไร | โค้ด | เห็นในขั้นที่ |
|---|---|---|---|
| 1 | import `tools.schemas` ครั้งแรก → import ไฟล์ใน `_TOOL_MODULES` (38 ไฟล์) ทีละไฟล์ ไฟล์ไหน import ไม่ได้ ข้ามไปแล้วจด warning | `tools/schemas.py:31`, `tools/registry.py:87`, `:129` | 5, 8 |
| 2 | ไฟล์ tool เรียก `registry.register()` ที่ระดับไฟล์ → สร้าง `ToolEntry` · plugin ลงทะเบียนเพิ่มด้วยวิธีเดียวกัน (`discover_plugins()` `tools/schemas.py:45`) | `tools/registry.py:778` | 4, 12 |
| 3 | ตอนสร้าง agent: เลือกชื่อ tool ตาม toolset (บท 41) แล้ว `get_definitions()` ถาม `check_fn` และห่อเป็นรูป OpenAI | `agent/agent_init.py:1000`, `tools/registry.py:954`, `:978` | 8, 10 |
| 4 | ตอนประกอบคำขอ: adapter แปลงเป็นรูปของ provider (Anthropic = `input_schema`) | `agent/anthropic_adapter.py:735` → `agent/anthropic_message_convert.py:144` | 10 |
| 5 | Claude ตอบ `tool_use` → `dispatch()` เปิดสมุด เช็ก argument เรียก handler (ทั้ง loop เรียนในบท 42) | `tools/registry.py:1014` | 12 |

### 2.3 ToolEntry: 1 แถวในสมุด

| field | ความหมาย | ใครใช้ |
|---|---|---|
| `name`, `toolset` | ชื่อที่ model เรียก และกลุ่มที่สังกัด (บท 41) | ทุกส่วน · ชื่อซ้ำข้าม toolset ถูกปฏิเสธ (`tools/registry.py:822-844`) |
| `schema` | การ์ดที่ส่งให้ model | `get_definitions()` |
| `handler`, `is_async` | ฟังก์ชันที่ทำงานจริง และเป็น async ไหม | `dispatch()` |
| `check_fn`, `requires_env` | เช็กความพร้อม (ไม่ผ่าน = ไม่ส่งให้ model) และชื่อตัวแปรที่ต้องมี (ใช้แสดงผล) | `get_definitions()`, `hermes tools` |
| `emoji` | ไอคอนตอนแสดงว่ากำลังใช้ tool เช่น `💻 $ date -u` ในบท 36 | หน้าจอ CLI |
| `max_result_size_chars` | ผลยาวได้สูงสุดเท่าไรก่อนถูกตัด (terminal = 100,000) | `tools/results.py:116` |
| `dynamic_schema_overrides` | ฟังก์ชันที่ปรับ schema ตามค่าตั้งทุกครั้งที่สร้างรายการ | `_definition()` `tools/registry.py:978` |

### 2.4 อ่าน JSON Schema ใน parameters
```json
{"type": "object",
 "properties": {"text":  {"type": "string", "description": "Text to shout"},
                "times": {"type": "integer", "minimum": 1, "default": 1}},
 "required": ["text"],
 "additionalProperties": false}
```

- `type: object` = argument ทั้งหมดเป็นก้อน {...} หนึ่งก้อน
- `properties` = ชื่อ argument แต่ละตัว + ชนิด (`string`, `integer`, `boolean`, `array`, `object`) + คำอธิบาย
- `enum` = ค่าที่อนุญาต เช่น status ของ todo: `pending`, `in_progress`, `completed`, `cancelled`
- `required` = ต้องส่ง · `default` = ค่าที่ใช้ถ้าไม่ส่ง (handler ต้องใส่เอง schema แค่บอก model)
- `additionalProperties: false` = ห้ามส่งชื่ออื่นนอกจากที่ประกาศ


### 2.5 dispatch เช็กอะไรบ้าง

| กรณี | tool ในตัวของ Hermes | tool ภายนอก (plugin, MCP, สคริปต์) |
|---|---|---|
| ไม่มีชื่อในสมุด | `{"error": "Unknown tool: ..."}` |
| ขาด argument ที่ required | ไม่เรียก handler บอกชื่อที่ขาด | ไม่เช็ก ส่งให้ handler ตัดสินเอง |
| มีชื่อที่ schema ไม่ประกาศ | เรียก handler แล้วแนบ `_warning` ในผล | schema ปิด (`additionalProperties: false`) = ไม่เรียก · schema เปิด = ไม่เช็ก |
| handler พัง | ห่อเป็น `{"error": "Tool execution failed: ..."}` model ได้ข้อความเสมอ |
ที่มา: docstring `tools/arg_validation.py:1-9`, `check_tool_args()` `:100`, `flag_unknown_args()` `:125` · "tool ในตัว" ตัดสินจาก `is_builtin()` `tools/registry.py:702`

### 2.6 docs กับโค้ด

- `website/docs/developer-guide/tools-runtime.md:22-63` อธิบาย register / discover ตรงกับโค้ด
- docs `:92` บอกว่าผล check_fn "cached per-call" แต่โค้ดจำคำตอบข้ามการเรียกไว้ 30 วินาทีด้วย (`_CHECK_FN_TTL_SECONDS` `tools/registry.py:208`, docstring `:955-956`) · ยึดโค้ด
- docs `:107-117` เล่าขั้นสร้างรายการ tool ถึงขั้น dynamic schema แต่ไม่พูดถึง schema sanitizer และ Tool Search (`tools/schemas.py:355-382`) ซึ่งบท 41 จะเห็นผล



## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/40-tool-registry.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b25`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **/opt/hermes/tools/todo_tool.py → ToolRegistry (registry)** (import → register()): ทุกไฟล์ tool ถูก import ตอน Hermes เริ่ม แล้วฝาก schema กับ handler ไว้ในสมุดกลางตัวเดียว · *เปรียบเทียบ:* พ่อครัวลงชื่อในสมุดพร้อมการ์ดเมนู
   - ▶ ข้อมูลเข้า:
      ```text
      ไฟล์ tool (schema + handler)
      ```
   - ◀ ข้อมูลออก:
      ```text
      ToolEntry ในสมุด
      ```
2. **ToolRegistry (registry) → check_fn ของแต่ละ tool** (ก่อนส่ง: check_fn ผ่านไหม): `get_definitions()` `:954` · จำคำตอบ 30 วินาที
   - ▶ ข้อมูลเข้า:
      ```text
      ToolEntry ทั้งหมด
      ```
   - ◀ ข้อมูลออก:
      ```text
      ตัวที่พร้อม
      ```
3. **check_fn ของแต่ละ tool → convert_tools_to_anthropic()** (รูป OpenAI → input_schema): ข้างใน Hermes ใช้รูป OpenAI เป็นรูปกลาง แล้วแปลเป็นรูปของ provider ตอนประกอบคำขอ · *เปรียบเทียบ:* ล่ามแปลเมนูเป็นภาษาของที่ปรึกษา
   - ▶ ข้อมูลเข้า:
      ```text
      schema ที่พร้อม
      ```
   - ◀ ข้อมูลออก:
      ```text
      tools[] รูป Anthropic
      ```
4. **convert_tools_to_anthropic() → api.anthropic.com (tools[] ในคำขอ)** (tools[] ไปกับคำขอ): บท 32 · ส่วนต้นของคำขอ (cache ได้ บท 36)
   - ▶ ข้อมูลเข้า:
      ```text
      tools[]
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำขอ
      ```
5. **api.anthropic.com (tools[] ในคำขอ) → registry.dispatch()** (Claude ขอใช้ tool): บท 32 · `tool_use` block (บท 42 เรียนทั้ง loop)
   - ▶ ข้อมูลเข้า:
      ```text
      คำตอบของ Claude
      ```
   - ◀ ข้อมูลออก:
      ```text
      ชื่อ tool + input
      ```
6. **registry.dispatch() → handler (ฟังก์ชันของ tool)** (หาชื่อ → เช็ก argument → เรียก handler): `dispatch()` `tools/registry.py:1014` · `check_tool_args()` `tools/arg_validation.py:100`
   - ▶ ข้อมูลเข้า:
      ```text
      ชื่อ + input
      ```
   - ◀ ข้อมูลออก:
      ```text
      string JSON
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `schema` | dict `{name, description, parameters}` | การ์ดของ tool ที่ model อ่าน | ไฟล์ tool (เช่น `TODO_SCHEMA`) | `get_definitions()` | `/opt/hermes/tools/todo_tool.py` (ใน image) | ไม่มี (อยู่ใน image) |
| `parameters` | JSON Schema (object) | argument ที่รับ: properties / required / enum / default | ไฟล์ tool | model, `check_tool_args()` | ใน image | - |
| `ToolEntry` | dataclass | 1 แถวในสมุด: schema + handler + check_fn + emoji + ... | `register()` | `dispatch()`, `get_definitions()` | หน่วยความจำของ python | - |
| รูป OpenAI | `{"type": "function", "function": {...}}` | รูปกลางของ Hermes (`agent.tools`) | `_definition()` | adapter ของ provider | หน่วยความจำ | - |
| `tools[]` ของ Anthropic | list ของ `{name, description, input_schema}` | รูปที่อยู่ในคำขอจริง | `convert_tools_to_anthropic()` | Claude | body ของ dump (บท 32) | `hermes-data\sessions\request_dump_*.json` (ถ้าเปิด dump) |
| ผลของ tool | string JSON (หรือ envelope มีรูปภาพ) | สิ่งที่ handler คืน · error = `{"error": "..."}` | handler / `tool_error()` | agent loop (บท 42) | ข้อความ role tool ใน state.db | `hermes-data\state.db` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `tools/registry.py:87`, `:129`, `:152`, `:208`, `:531`, `:702`, `:778`, `:954`, `:978`, `:997`, `:1014`, `:1155`, `:1162`, `:1168`
- `tools/schemas.py:31`, `:45`, `:102`, `:339` · `tools/arg_validation.py:1-9`, `:67`, `:100`, `:125`
- `tools/todo_tool.py:241`, `:344` · `tools/terminal_tool.py:1708`, `:1723`, `:1879`
- `agent/anthropic_message_convert.py:124`, `:144` · `agent/anthropic_adapter.py:735` · `agent/agent_init.py:1000`
- docs `website/docs/developer-guide/tools-runtime.md` (ตรงกับโค้ดเรื่อง register/discover · เรื่อง cache ของ check_fn `:92` ไม่ครบ) และ `adding-tools.md`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · กล่อง 1-12 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `lab40\registry.py`, `schema.py`, `mytool.py` · **ไม่เรียก Claude** · ต้องทำบท 30-32 (`python3 - < ไฟล์`, รูป tools[] ในคำขอ) ก่อน · บท 38-39 ไม่มีใน Timeline บทนี้ต่อจากบท 37 ได้เลย

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องจนถึงขั้นที่ 12 ทำกับ Hermes ตัวจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยืนยันบน Windows แล้ว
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

1. **ทำไปเพื่ออะไร:** ให้ emoji และภาษาไทยในผลแสดงถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```

   **คำสั่งนี้ทำอะไร:** สลับ CMD ให้อ่านตัวอักษรแบบ UTF-8 ภาษาไทย emoji และ ✓ ✗ จะได้ไม่เพี้ยน
4. **อธิบาย:** บท 23 · เปลี่ยนอะไร: การแสดงผลของหน้าต่างนี้
5. **ผลที่ควรเห็น:** 
   ```text
   Active code page: 65001
   ```
6. **ถ้า error:** undo: ปิดหน้าต่าง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (เปลี่ยน code page): เคยอธิบายแล้วในบท 23

#### ขั้นที่ 3: ให้ Hermes ตัวจริงรันอยู่

1. **ทำไปเพื่ออะไร:** กล่องถัดไป exec เข้า container ที่วิ่งอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิด Hermes ใน Docker ไว้เบื้องหลัง (ถ้าเปิดอยู่แล้วก็ไม่ทำอะไรเพิ่ม)
4. **อธิบาย:** บท 11 · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** `Running` หรือ `Started`
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรงกับ compose.yaml อยู่แล้ว): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: ดูไฟล์ tool ลงทะเบียนตัวเอง (todo_tool.py) 📋

1. **ทำไปเพื่ออะไร:** เห็นของจริงว่า tool หนึ่งตัวประกาศตัวกับ Hermes ด้วยบรรทัดไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes grep -n -A4 "^registry.register(" /opt/hermes/tools/todo_tool.py
   ```

   **คำสั่งนี้ทำอะไร:** ค้นในไฟล์ todo_tool.py ใน container แล้วโชว์ท่อนที่ tool todo ลงชื่อตัวเองในสมุดรายชื่อ tool (อ่านอย่างเดียว)
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ที่วิ่งอยู่ (บท 15) ครั้งนี้เป็น `grep` ของ Linux ไม่ใช่ `hermes` จึงไม่มีบรรทัด `install out of sync` · `grep` = หาข้อความในไฟล์ (คล้าย `findstr` ของ Windows) · `-n` = แสดงเลขบรรทัด · `-A4` = แสดงต่ออีก 4 บรรทัดหลังบรรทัดที่เจอ (A = after) · `"^registry.register("` = บรรทัดที่**ขึ้นต้น**ด้วย `registry.register(` (`^` = ต้นบรรทัด) · `/opt/hermes/tools/todo_tool.py` = path **ใน container** ของไฟล์ tool ที่ทำรายการงาน (todo list) ไม่มีบน D: เพราะอยู่ใน image ไม่ใช่ bind mount (บท 17) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · เลขบรรทัดตรงกับ upstream ที่ปักหมุด
   **สรุปผลใน 1 ประโยค:** ไฟล์ todo_tool.py ลงทะเบียน tool ชื่อ todo_list ด้วยการเรียก registry.register() ครั้งเดียวที่บรรทัด 344
   ```text
   344:registry.register(
   345-    name="todo_list", toolset="todo", schema=TODO_SCHEMA, check_fn=check_todo_requirements,
   346-    handler=lambda args, **kw: todo_tool(
   347-        todos=args.get("todos"), merge=args.get("merge", False), store=kw.get("store")),
   348-    emoji="📋")
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `344:registry.register(` | บรรทัด 344 เรียก `register()` (มี `:` = บรรทัดที่ตรงคำค้น) | ✅ ต้องเหมือน | อยู่ระดับไฟล์ ไม่อยู่ในฟังก์ชัน จึงทำงานทันทีตอนไฟล์ถูก import (`tools/registry.py:129`) |
   | 2 | `name="todo_list"` | ชื่อที่ model ใช้เรียก | ✅ ต้องเหมือน | ชื่อนี้อยู่ใน `tools[]` ของคำขอ และเป็น key ในสมุด |
   | 3 | `toolset="todo"` | กลุ่มที่ tool นี้สังกัด | ✅ ต้องเหมือน | ใช้เปิด/ปิดเป็นกลุ่ม (บท 41) · บรรทัดที่มี `-` = บรรทัดที่แสดงเพิ่มจาก `-A4` |
   | 4 | `schema=TODO_SCHEMA` | การ์ดที่ model อ่าน | ✅ ต้องเหมือน | ประกาศไว้ข้างบนที่บรรทัด 241 (ขั้นที่ 10 จะเห็นเนื้อ) |
   | 5 | `check_fn=check_todo_requirements` | ฟังก์ชันเช็กความพร้อม | ✅ ต้องเหมือน | todo ไม่ต้องใช้อะไรเพิ่ม จึงพร้อมเสมอ |
   | 6 | `handler=lambda args, **kw: todo_tool(` | handler: แปลง `args` จาก model เป็นการเรียก `todo_tool()` | ✅ ต้องเหมือน | `lambda` = ฟังก์ชันสั้นไม่มีชื่อ · `**kw` = ค่าเสริมที่ Hermes ส่งมา เช่น store ของรายการงาน |
   | 7 | `emoji="📋"` | ไอคอนตอนแสดงว่ากำลังใช้ tool | ✅ ต้องเหมือน | แบบเดียวกับ `💻` ของ terminal ในบท 36 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีผลเลย = พิมพ์ `^` หรือวงเล็บหาย หรือ path ผิด (ตัวพิมพ์เล็ก/ใหญ่มีผลใน Linux) · `service "hermes" is not running` = รันขั้นที่ 3 ก่อน · `grep: ...: No such file or directory` = image ไม่ใช่ v0.23.6 (บท 20)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → grep ใน container → /opt/hermes/tools/todo_tool.py
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec grep ใน container): ไม่ผ่าน shim ของ hermes (บท 22) เพราะไม่ได้เรียกคำสั่ง `hermes`
   - ③ **Docker Engine (WSL2) → grep ใน container** (grep เริ่มใน container): Docker Engine (WSL2) → grep ใน container
   - ④ **grep ใน container → /opt/hermes/tools/todo_tool.py** (อ่านไฟล์ใน image): ไฟล์ tool ทุกไฟล์มีโครงเดียวกัน: ข้างบนเขียนการ์ดเมนู (schema) กับฟังก์ชันที่ทำงานจริง (handler) แล้วบรรทัดล่างสุดเรียก registry.register() เอาทั้งสองอย่างไปฝากไว้ในสมุดกลาง · *เปรียบเทียบ:* เหมือนพ่อครัวที่มาถึงร้านแล้วลงชื่อในสมุดพนักงาน พร้อมแนบการ์ดเมนูของตัวเอง
   - ⑤ **/opt/hermes/tools/todo_tool.py → CMD (cmd.exe)** (บรรทัดที่เจอขึ้นจอ): /opt/hermes/tools/todo_tool.py → CMD (cmd.exe)

#### ขั้นที่ 5: นับว่ามีกี่ไฟล์ที่ลงทะเบียน tool

1. **ทำไปเพื่ออะไร:** เห็นว่า tool ในตัวของ Hermes มาจากหลายสิบไฟล์ และทุกไฟล์ใช้วิธีเดียวกัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes sh -c "grep -l 'registry.register(' /opt/hermes/tools/*.py | wc -l"
   ```

   **คำสั่งนี้ทำอะไร:** นับว่าในโฟลเดอร์ tools ของ Hermes มีกี่ไฟล์ที่ลงชื่อ tool ไว้ (อ่านอย่างเดียว)
4. **อธิบาย:** `sh -c "..."` = ให้ shell ของ Linux ใน container อ่านทั้งก้อน (จำเป็นเพราะมี `*` และ `|` ซึ่งต้องให้ Linux แปล ไม่ใช่ CMD) · ข้างในใช้ `'...'` (quote เดี่ยว) เพราะ quote คู่ถูกใช้ครอบก้อนแล้ว · `grep -l` = พิมพ์แค่**ชื่อไฟล์**ที่มีข้อความนี้ (l = list) · `/opt/hermes/tools/*.py` = ทุกไฟล์ .py ในโฟลเดอร์ tools · `| wc -l` = นับบรรทัด (wc = word count, `-l` = lines) · ผล 38 บังเอิญเท่ากับจำนวนในรายชื่อ `_TOOL_MODULES` (`tools/registry.py:87`) แต่ไม่ใช่ชุดเดียวกัน: grep นับ `tools/registry.py` ด้วย (มีแค่ในคอมเมนต์) และไม่เห็น `tools/connectors/tool.py` ที่อยู่ในโฟลเดอร์ย่อย · ตัวเลขนี้จึงใช้ดูภาพรวมว่า tool มาจากหลายสิบไฟล์ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6)
   ```text
   38
   ```
6. **ถ้า error:** `sh: 1: Syntax error` = quote ไม่ครบคู่ ลองพิมพ์ใหม่ทั้งบรรทัด · ได้ `0` = พิมพ์ `registry.register(` ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → sh ใน container (user root)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ไม่แปล `*` และ `|` ที่อยู่ในเครื่องหมายคำพูด จึงส่งไปทั้งก้อน
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec sh -c): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → sh ใน container (user root)** (sh แปล * และ |): `*` = ทุกไฟล์ · `|` = ส่งผลของ grep ให้ wc นับ
   - ④ **sh ใน container (user root) → CMD (cmd.exe)** (จำนวนขึ้นจอ): sh ใน container (user root) → CMD (cmd.exe)

#### ขั้นที่ 6: สร้างโฟลเดอร์ lab40

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   mkdir lab40
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ว่างชื่อ lab40 ไว้เก็บสคริปต์ของบทนี้
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab40`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab40 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab40`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 7: เขียน registry.py (เปิดสมุดรายชื่อ tool)

1. **ทำไปเพื่ออะไร:** ให้โค้ดตัวจริงของ Hermes บอกว่าในสมุดมี tool กี่ตัว และ 1 แถวในสมุดเก็บอะไร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code lab40\registry.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์ registry.py แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab40\registry.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # registry.py: ดูสมุดรายชื่อ tool (tool registry) ของ Hermes ด้วยโค้ดตัวจริง (บท 40)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab40\registry.py
   # ไม่ส่งอะไรออกอินเทอร์เน็ต: แค่ import ไฟล์ tool แล้วอ่านสมุด
   import sys

   sys.path.insert(0, "/opt/hermes")
   from hermes_cli.env_loader import load_hermes_dotenv

   load_hermes_dotenv()
   from tools.registry import registry
   import tools.schemas                          # import ครั้งแรก = โหลดไฟล์ tool ทุกไฟล์ → register()

   entries = registry.get_all_entries()
   groups = {}
   for e in entries:
       groups.setdefault(e.toolset, []).append(e.name)
   print(f"registered: {len(entries)} tools in {len(groups)} toolsets")
   for ts in ("terminal", "file", "todo", "web"):
       print(f"  {ts:<9}: {', '.join(sorted(groups.get(ts, [])))}")

   e = registry.get_entry("terminal")
   print("\nToolEntry('terminal')")
   print("  toolset     :", e.toolset)
   print("  emoji       :", e.emoji)
   print("  handler     :", e.handler.__name__)
   print("  check_fn    :", e.check_fn.__name__ if e.check_fn else None)
   print("  is_async    :", e.is_async)
   print("  max_result  :", f"{e.max_result_size_chars:,} chars")
   print("  schema keys :", list(e.schema))
   print("  required    :", e.schema["parameters"]["required"])
   print("  properties  :", ", ".join(e.schema["parameters"]["properties"]))

   names = {x.name for x in entries}
   passed = {d["function"]["name"] for d in registry.get_definitions(names, quiet=True)}
   dropped = sorted(names - passed)
   print(f"\ncheck_fn: {len(passed)} pass, {len(dropped)} fail")
   print("  fail e.g.:", ", ".join(dropped[:8]), "...")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# registry.py ...` | คอมเมนต์: ทำอะไร รันยังไง และไม่ออกเน็ต | - |
   | 6-9 | `sys.path.insert / load_hermes_dotenv()` | ให้ python หาโค้ดของ Hermes เจอ แล้วโหลด .env เหมือนตอน Hermes เริ่ม (บท 33-34) | check_fn บางตัวดู key ใน .env |
   | 10 | `from tools.registry import registry` | หยิบสมุดตัวเดียวของทั้งโปรแกรม (singleton = มีตัวเดียว ใครหยิบก็ได้ตัวเดียวกัน) | `registry = ToolRegistry()` `tools/registry.py:1155` |
   | 11 | `import tools.schemas` | import ครั้งแรก = import ไฟล์ tool ทุกไฟล์ → แต่ละไฟล์เรียก `register()` ใส่สมุด | `discover_builtin_tools()` `tools/schemas.py:31` → `tools/registry.py:129` |
   | 13-18 | `entries = registry.get_all_entries() ...` | นับ tool ทั้งหมด จัดกลุ่มตาม toolset แล้วพิมพ์ 4 กลุ่มตัวอย่าง | toolset = ชื่อกลุ่มที่ใส่ตอน register (บท 41 เรียนละเอียด) |
   | 21-31 | `e = registry.get_entry("terminal") ...` | เปิดแถวของ `terminal` ในสมุดแล้วพิมพ์ field ทีละตัว | `ToolEntry` `tools/registry.py:152` |
   | 33-37 | `registry.get_definitions(names, quiet=True)` | ขอรายการที่ส่งให้ model ได้ แล้วเทียบว่าตัวไหนถูก check_fn ตัดทิ้ง | `get_definitions()` `tools/registry.py:954` |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab40\registry.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab40\registry.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab40\registry.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab40\registry.py** (คุณวางโค้ดแล้ว Save): VS Code → lab40\registry.py

#### ขั้นที่ 8: รัน registry.py 📋

1. **ทำไปเพื่ออะไร:** เห็นสมุดของจริง: จำนวน tool, แถวของ terminal และตัวที่ check_fn ตัดออก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab40\registry.py
   ```

   **คำสั่งนี้ทำอะไร:** ส่ง registry.py เข้าไปให้ Python ใน container รัน แล้วพิมพ์ว่าสมุดรายชื่อ tool มีอะไรบ้าง
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container ทาง stdin (บท 30) · `-u hermes` = รันเป็น user hermes ให้อ่าน .env และไฟล์ใน hermes-data ได้ (บท 32) · **ToolEntry** (แถวหนึ่งในสมุด registry) เก็บทั้งซีกที่ model เห็น (`schema`) และซีกที่ Hermes ใช้เอง (`handler`, `check_fn`, `emoji`, `max_result_size_chars`) · **check_fn** (ฟังก์ชันเช็กความพร้อม ไม่มี argument ตอบ True/False เช่น มี key หรือมีโปรแกรมที่ต้องใช้ไหม) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่ต่อเน็ต
   **สรุปผลใน 1 ประโยค:** สมุดของ Hermes มี tool 68 ตัวใน 30 กลุ่ม แต่ตอนนี้ใช้ได้จริงแค่ 36 ตัว เพราะอีก 32 ตัวขาดของที่ต้องใช้
   ```text
   registered: 68 tools in 30 toolsets
     terminal : process_manage, terminal
     file     : patch, read_file, search_files, write_file
     todo     : todo_list
     web      : web_extract, web_search
   
   ToolEntry('terminal')
     toolset     : terminal
     emoji       : 💻
     handler     : _handle_terminal
     check_fn    : check_terminal_requirements
     is_async    : False
     max_result  : 100,000 chars
     schema keys : ['name', 'description', 'parameters']
     required    : ['command']
     properties  : command, background, timeout, workdir, pty, notify, heartbeat, persist_on_release
   
   check_fn: 36 pass, 32 fail
     fail e.g.: a2a_call, a2a_discover, a2a_history, a2a_list, a2a_orchestrate, browser_cdp, browser_dialog, computer_use ...
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `registered: 68 tools in 30 toolsets` | จำนวน ToolEntry ทั้งหมดในสมุด และจำนวนกลุ่ม | ✅ ต้องเหมือน | นับรวม tool ของ plugin ที่มากับ image (เช่น a2a) · ไม่ใช่ทุกตัวถูกส่งให้ model |
   | 2 | `terminal : process_manage, terminal` | กลุ่ม terminal มี 2 tool | ✅ ต้องเหมือน | toolset = ชื่อกลุ่มที่ใส่ตอน `register()` (บท 41) |
   | 3 | `handler     : _handle_terminal` | ฟังก์ชันที่ทำงานจริงเมื่อ model ขอใช้ terminal | ✅ ต้องเหมือน | `tools/terminal_tool.py` · model ไม่เห็นโค้ดนี้ |
   | 4 | `check_fn    : check_terminal_requirements` | เช็กว่า backend ของ terminal พร้อมไหม | ✅ ต้องเหมือน | `tools/terminal_tool.py:1708` (บท 34: terminal backend = local ใน container) |
   | 5 | `max_result  : 100,000 chars` | ผลยาวเกินนี้จะถูกตัด | ✅ ต้องเหมือน | กันผลของคำสั่งยาว ๆ ทำให้คำขอบวม (บท 36) |
   | 6 | `schema keys : ['name', 'description', 'parameters']` | schema มี 3 key | ✅ ต้องเหมือน | ทุก tool ใช้โครงนี้ |
   | 7 | `required    : ['command']` | argument ที่ต้องส่ง | ✅ ต้องเหมือน | ขั้นที่ 12 จะเห็นว่าขาดแล้วเกิดอะไร |
   | 8 | `check_fn: 36 pass, 32 fail` | ตัวที่พร้อม / ไม่พร้อม | ≈ ใกล้เคียง | ไม่พร้อม = ไม่ถูกส่งให้ model (`tools/registry.py:954`) · ของคุณอาจต่างถ้าตั้ง key บริการอื่นไว้ |
   | 9 | `browser_cdp` | ตัวอย่างที่ไม่ผ่าน | ≈ ใกล้เคียง | ต้องมี browser ที่ต่อได้ ใน container ไม่มี |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `ModuleNotFoundError: No module named 'tools'` = ลืมบรรทัด `sys.path.insert` · `the input device is not a TTY` = ลืม `-T` · `AttributeError: 'NoneType' object has no attribute 'toolset'` = พิมพ์ชื่อ `"terminal"` ผิด · ตัวเลข pass/fail ต่างจากนี้ = ปกติ ถ้าคุณตั้ง key ของบริการอื่นไว้ (check_fn ดูจาก .env)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab40\registry.py → docker compose (CLI) → python3 ใน container (user hermes) → ToolRegistry (registry) → check_fn ของแต่ละ tool
   - ① **CMD (cmd.exe) → lab40\registry.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab40\registry.py
   - ② **lab40\registry.py → docker compose (CLI)** (compose รับ stdin): lab40\registry.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → ToolRegistry (registry)** (import tools.schemas → ไฟล์ tool ลงทะเบียน): `discover_builtin_tools()` `tools/registry.py:129` import ไฟล์ใน `_TOOL_MODULES` (`:87`) ทีละไฟล์ แต่ละไฟล์เรียก `register()` `:778`
   - ⑤ **ToolRegistry (registry)** (get_entry("terminal")): สมุดเก็บของ 2 แบบ: การ์ดเมนู (schema) ที่จะส่งให้ model อ่าน กับข้อมูลที่ Hermes ใช้เอง เช่น ใครทำ (handler) ทำได้ไหมวันนี้ (check_fn) และผลยาวได้แค่ไหน · *เปรียบเทียบ:* เหมือนแถวในสมุดพนักงาน: ชื่อ แผนก การ์ดเมนู และเงื่อนไขการเข้างาน
   - ⑥ **ToolRegistry (registry) → check_fn ของแต่ละ tool** (get_definitions: ถาม check_fn ทุกตัว): tool บางตัวต้องมีของประกอบ เช่น key ของบริการ หรือโปรแกรม browser ถ้าไม่มี Hermes ไม่ส่ง tool นั้นให้ model เลย model จึงไม่พยายามเรียกสิ่งที่ใช้ไม่ได้ · *เปรียบเทียบ:* เหมือนดูตารางเข้างานก่อนพิมพ์เมนู พ่อครัวที่ไม่มา เมนูของเขาไม่ถูกพิมพ์
   - ⑦ **check_fn ของแต่ละ tool → CMD (cmd.exe)** (ผลกลับมาที่จอ): check_fn ของแต่ละ tool → CMD (cmd.exe)

#### ขั้นที่ 9: เขียน schema.py (schema ตัวเดียว 3 รูป)

1. **ทำไปเพื่ออะไร:** ดูว่าการ์ดเมนูของ tool เปลี่ยนรูปยังไงก่อนถึง Claude
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code lab40\schema.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์ schema.py แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab40\schema.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # schema.py: schema ของ tool ตัวเดียวกันใน 3 รูป (บท 40)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab40\schema.py
   # ไม่ส่งอะไรออกอินเทอร์เน็ต
   import json
   import sys

   sys.path.insert(0, "/opt/hermes")
   from hermes_cli.env_loader import load_hermes_dotenv

   load_hermes_dotenv()
   from tools.registry import registry
   import tools.schemas  # noqa: F401  โหลดไฟล์ tool ทุกไฟล์
   from agent.anthropic_message_convert import convert_tools_to_anthropic


   def show(title, obj):
       text = json.dumps(obj, ensure_ascii=False, indent=1)
       lines = text.splitlines()
       print(f"--- {title} ({len(text):,} chars) ---")
       print("\n".join(lines[:14]) + ("\n ..." if len(lines) > 14 else ""))


   raw = registry.get_entry("todo_list").schema                  # (1) ที่ไฟล์ tool ลงทะเบียนไว้
   show("1 registry (todo_tool.py)", raw)
   openai = registry.get_definitions({"todo_list"}, quiet=True)   # (2) รูปกลางของ Hermes
   show("2 get_definitions (OpenAI)", openai[0])
   anth = convert_tools_to_anthropic(openai)                      # (3) รูปที่ส่ง Anthropic
   show("3 Anthropic tools[]", anth[0])
   print("\nkeys:", list(raw), "->", list(openai[0]), "->", list(anth[0]))
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# schema.py ...` | คอมเมนต์ | - |
   | 12 | `from agent.anthropic_message_convert import convert_tools_to_anthropic` | ตัวแปลงที่ adapter ของ Anthropic ใช้จริง | `agent/anthropic_message_convert.py:144` เรียกจาก `agent/anthropic_adapter.py:735` |
   | 15-19 | `def show(title, obj)` | พิมพ์ JSON แค่ 14 บรรทัดแรก พร้อมความยาวทั้งหมด | - |
   | 22-23 | `registry.get_entry("todo_list").schema` | รูปที่ 1: schema ตามที่ไฟล์ tool เขียนไว้ | `TODO_SCHEMA` `tools/todo_tool.py:241` |
   | 24-25 | `registry.get_definitions({"todo_list"}, quiet=True)` | รูปที่ 2: รูปกลางของ Hermes (OpenAI) | `_definition()` `tools/registry.py:978` |
   | 26-27 | `convert_tools_to_anthropic(openai)` | รูปที่ 3: รูปที่อยู่ใน `tools[]` ของคำขอจริงไป Anthropic | บท 32 เห็นรูปนี้ในไฟล์ dump |
   | 28 | `print("\nkeys:", ...)` | สรุปว่า key ชั้นนอกสุดเปลี่ยนยังไงในแต่ละรูป | - |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab40\schema.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: `del lab40\schema.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab40\schema.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab40\schema.py** (คุณวางโค้ดแล้ว Save): VS Code → lab40\schema.py

#### ขั้นที่ 10: รัน schema.py 📋

1. **ทำไปเพื่ออะไร:** เห็น schema ของ todo_list ตอนลงทะเบียน → รูปกลาง OpenAI → รูปที่ส่ง Anthropic
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab40\schema.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน schema.py ใน container ให้เห็นการ์ดของ tool todo ตัวเดียวในทั้ง 3 รูปแบบ
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container ทาง stdin (บท 30) · `-u hermes` = รันเป็น user hermes ให้อ่าน .env และไฟล์ใน hermes-data ได้ (บท 32) · **JSON Schema** (ภาษามาตรฐานสำหรับบอกว่า JSON ก้อนหนึ่งต้องหน้าตาแบบไหน) อยู่ใน `parameters`: `type: object` = ก้อน {...}, `properties` = ชื่อ argument แต่ละตัวและชนิด, `items` = หน้าตาของสมาชิกใน array, `enum` = ค่าที่อนุญาต, `required` = ต้องส่ง · ผลยาว จึงพิมพ์แค่ 14 บรรทัดแรกของแต่ละรูป (`...` = ตัดไว้) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่ต่อเน็ต
   **สรุปผลใน 1 ประโยค:** schema ของ todo_list เนื้อเดียวกัน 3 รูป: ตอนลงทะเบียน → รูปกลาง OpenAI ที่มีเปลือก function → รูป Anthropic ที่เรียก parameters ว่า input_schema
   ```text
   --- 1 registry (todo_tool.py) (1,558 chars) ---
   {
    "name": "todo_list",
    "description": "Track a task list for multi-step work (3+ steps). Use for complex tasks with 3+ steps or when the user provides multiple tasks. For 'all N items' tasks, enumerate every instance as its own checklist item so none are silently dropped. Call with no parameters to read the current list.\nList order is priority. Only ONE item in_progress at a time. Break large phases into subtasks via parent. Mark an item completed only after the work is verified done, never based on intent. If something fails, cancel it and add a revised item. Always returns the full current list.",
    "parameters": {
     "type": "object",
     "properties": {
      "todos": {
       "type": "array",
       "description": "Task items to write.",
       "items": {
        "type": "object",
        "properties": {
         "id": {
          "type": "string"
    ...
   --- 2 get_definitions (OpenAI) (1,644 chars) ---
   {
    "type": "function",
    "function": {
     "name": "todo_list",
     "description": "Track a task list for multi-step work (3+ steps). Use for complex tasks with 3+ steps or when the user provides multiple tasks. For 'all N items' tasks, enumerate every instance as its own checklist item so none are silently dropped. Call with no parameters to read the current list.\nList order is priority. Only ONE item in_progress at a time. Break large phases into subtasks via parent. Mark an item completed only after the work is verified done, never based on intent. If something fails, cancel it and add a revised item. Always returns the full current list.",
     "parameters": {
      "type": "object",
      "properties": {
       "todos": {
        "type": "array",
        "description": "Task items to write.",
        "items": {
         "type": "object",
         "properties": {
    ...
   --- 3 Anthropic tools[] (1,560 chars) ---
   {
    "name": "todo_list",
    "description": "Track a task list for multi-step work (3+ steps). Use for complex tasks with 3+ steps or when the user provides multiple tasks. For 'all N items' tasks, enumerate every instance as its own checklist item so none are silently dropped. Call with no parameters to read the current list.\nList order is priority. Only ONE item in_progress at a time. Break large phases into subtasks via parent. Mark an item completed only after the work is verified done, never based on intent. If something fails, cancel it and add a revised item. Always returns the full current list.",
    "input_schema": {
     "type": "object",
     "properties": {
      "todos": {
       "type": "array",
       "description": "Task items to write.",
       "items": {
        "type": "object",
        "properties": {
         "id": {
          "type": "string"
    ...
   
   keys: ['name', 'description', 'parameters'] -> ['type', 'function'] -> ['name', 'description', 'input_schema']
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `--- 1 registry (todo_tool.py) (1,558 chars) ---` | รูปที่ 1: ตามที่ไฟล์ tool เขียน | ✅ ต้องเหมือน | ความยาว 1,558 ตัวอักษร · tools ทุกตัวรวมกันเป็นก้อนใหญ่ในส่วนต้นของคำขอ (บท 36) |
   | 2 | `"description": "Track a task list` | description = คำสอน model ว่าใช้ tool นี้เมื่อไร | ✅ ต้องเหมือน | บอกทั้งเมื่อไรควรใช้และกติกา (ทำทีละ 1 รายการ ฯลฯ) |
   | 3 | `"type": "array"` | argument `todos` เป็น list | ✅ ต้องเหมือน | `items` ข้างล่างบอกหน้าตาของสมาชิกแต่ละตัว |
   | 4 | `--- 2 get_definitions (OpenAI) (1,644 chars) ---` | รูปที่ 2: ยาวขึ้น 86 ตัวอักษร | ✅ ต้องเหมือน | เพราะเพิ่มเปลือก `{"type": "function", "function": ...}` |
   | 5 | `"type": "function"` | เปลือกของรูป OpenAI | ✅ ต้องเหมือน | `_definition()` `tools/registry.py:978` |
   | 6 | `--- 3 Anthropic tools[] (1,560 chars) ---` | รูปที่ 3: รูปที่อยู่ในคำขอจริง | ✅ ต้องเหมือน | ถอดเปลือกออก จึงสั้นลงเกือบเท่ารูปที่ 1 |
   | 7 | `"input_schema": {` | `parameters` ถูกเปลี่ยนชื่อเป็น `input_schema` | ✅ ต้องเหมือน | `convert_tools_to_anthropic()` `agent/anthropic_message_convert.py:144` · บท 32 เห็นรูปนี้ในไฟล์ dump |
   | 8 | `keys: ['name', 'description', 'parameters'] -> ['type', 'function'] -> ['name', 'description', 'input_schema']` | สรุป key ชั้นนอกของ 3 รูป | ✅ ต้องเหมือน | เนื้อใน parameters / input_schema เหมือนกัน |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `ImportError: cannot import name 'convert_tools_to_anthropic'` = พิมพ์ชื่อผิด · `TypeError: 'NoneType' object is not subscriptable` = พิมพ์ `"todo_list"` ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab40\schema.py → docker compose (CLI) → python3 ใน container (user hermes) → ToolRegistry (registry) → convert_tools_to_anthropic()
   - ① **CMD (cmd.exe) → lab40\schema.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab40\schema.py
   - ② **lab40\schema.py → docker compose (CLI)** (compose รับ stdin): lab40\schema.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → ToolRegistry (registry)** (ขอ schema ของ todo_list): `get_entry()` คืน `TODO_SCHEMA` (`tools/todo_tool.py:241`) ตามที่ไฟล์เขียน
   - ⑤ **ToolRegistry (registry)** (_definition(): ห่อเป็นรูป OpenAI): ข้างใน Hermes ใช้รูปเดียวกับ OpenAI เป็นรูปกลาง ไม่ว่าจะคุยกับ provider ไหน แล้วค่อยแปลตอนส่งออก ทำให้เพิ่ม provider ใหม่ได้โดยไม่ต้องแก้ไฟล์ tool ทุกไฟล์ · *เปรียบเทียบ:* เหมือนร้านที่เขียนเมนูต้นฉบับภาษาเดียว แล้วมีล่ามแปลให้ลูกค้าแต่ละชาติ
   - ⑥ **ToolRegistry (registry) → convert_tools_to_anthropic()** (ส่งต่อให้ตัวแปลงของ Anthropic): Anthropic ต้องการ tool แบบแบน ๆ และเรียก parameters ว่า input_schema ตัวแปลงจึงถอดเปลือก function ออก เปลี่ยนชื่อ key และตัดรูปแบบที่ Anthropic ไม่รับ (anyOf/oneOf ชั้นบนสุด, ชื่อซ้ำ)
   - ⑦ **convert_tools_to_anthropic() → CMD (cmd.exe)** (ผลกลับมาที่จอ): convert_tools_to_anthropic() → CMD (cmd.exe)

#### ขั้นที่ 11: เขียน mytool.py (tool ของเราเอง)

1. **ทำไปเพื่ออะไร:** ลองเป็นคนเขียน tool เอง: เขียน schema + handler แล้วลงทะเบียน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code lab40\mytool.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์ mytool.py (tool ที่เราเขียนเอง) แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab40\mytool.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # mytool.py: ลงทะเบียน tool ของเราเอง แล้วเรียกผ่าน registry (บท 40)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab40\mytool.py
   # tool นี้อยู่ในหน่วยความจำของ python ตัวนี้เท่านั้น จบสคริปต์ก็หาย ไม่แตะ Hermes ตัวจริง
   import json
   import sys

   sys.path.insert(0, "/opt/hermes")
   from tools.registry import registry, tool_error, tool_result
   import tools.schemas  # noqa: F401  โหลด tool ตัวจริงด้วย (ใช้ terminal ในข้อ 4)

   SCHEMA = {
       "name": "lab40_shout",
       "description": "Return the text in upper case, repeated `times` times.",
       "parameters": {
           "type": "object",
           "properties": {
               "text": {"type": "string", "description": "Text to shout"},
               "times": {"type": "integer", "minimum": 1, "default": 1},
           },
           "required": ["text"],
           "additionalProperties": False,
       },
   }


   def shout(args, **kw):
       if not args.get("text"):
           return tool_error("text is required")
       return tool_result(shout=" ".join([args["text"].upper()] * int(args.get("times", 1))))


   registry.register(name="lab40_shout", toolset="lab40", schema=SCHEMA, handler=shout, emoji="📣")
   print("toolset of lab40_shout:", registry.get_toolset_for_tool("lab40_shout"))
   print("built-in?:", registry.is_builtin(registry.get_entry("lab40_shout")),
         "| terminal built-in?:", registry.is_builtin(registry.get_entry("terminal")))

   calls = [("lab40_shout", {"text": "hello", "times": 2}),
            ("lab40_shout", {"text": "hi", "loud": True}),
            ("lab40_shout", {"times": 2}),
            ("terminal", {"timeout": 5}),
            ("lab40_whisper", {"text": "hi"})]
   for i, (name, args) in enumerate(calls, 1):
       out = registry.dispatch(name, args)
       print(f"\n{i}. dispatch({name}, {json.dumps(args)})\n   -> {out}")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# mytool.py ...` | คอมเมนต์: tool อยู่ในหน่วยความจำเท่านั้น | ไม่แก้ไฟล์ของ Hermes ไม่กระทบ gateway ที่รันอยู่ |
   | 8-9 | `from tools.registry import registry, tool_error, tool_result / import tools.schemas` | สมุดตัวจริง + ตัวช่วยทำผลเป็น JSON + โหลด tool ในตัว (ใช้ `terminal` ในข้อ 4) | `tool_error()` `tools/registry.py:1162`, `tool_result()` `:1168` |
   | 11-23 | `SCHEMA = {...}` | การ์ดเมนูของ tool ใหม่: ชื่อ คำอธิบาย และ parameters แบบ JSON Schema · `required` = ต้องส่ง · `additionalProperties: False` = ห้ามส่งชื่ออื่น | รูปแบบเดียวกับ `TODO_SCHEMA` |
   | 26-29 | `def shout(args, **kw)` | handler: รับ dict ของ argument แล้วคืน string JSON · tool ที่ไม่ใช่ของ Hermes ต้องเช็ก argument เอง | ผลต้องเป็น string (`_normalize_handler_result()` `tools/registry.py:997`) |
   | 32 | `registry.register(name="lab40_shout", toolset="lab40", ...)` | ลงทะเบียนแบบเดียวกับไฟล์ tool ของ Hermes | `register()` `tools/registry.py:778` |
   | 33-35 | `get_toolset_for_tool / is_builtin` | ถามสมุดว่า tool อยู่ toolset ไหน และเป็น tool ในตัวของ Hermes ไหม | `is_builtin()` `tools/registry.py:702` = handler อยู่ใน package `tools` |
   | 37-44 | `for ... registry.dispatch(name, args)` | เรียก 5 แบบ: ถูกต้อง / ชื่อเกิน / ขาด required / tool ในตัวขาด required / ไม่มีชื่อนี้ | `dispatch()` `tools/registry.py:1014` |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · tool `lab40_shout` อยู่แค่ในหน่วยความจำของ python ตัวที่รันสคริปต์ จบสคริปต์ก็หาย Hermes ตัวจริง (gateway) ไม่เห็น · เปลี่ยนอะไร: มีไฟล์ `lab40\mytool.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: `del lab40\mytool.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab40\mytool.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab40\mytool.py** (คุณวางโค้ดแล้ว Save): VS Code → lab40\mytool.py

#### ขั้นที่ 12: รัน mytool.py (ลงทะเบียน + เรียก 5 แบบ) 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า dispatch เปิดสมุด เช็ก argument กับ schema แล้วตอบกลับเป็น JSON ทุกกรณี
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab40\mytool.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน mytool.py ใน container: ลงชื่อ tool ของเราในสมุด แล้วลองเรียก 5 แบบ ดูว่า Hermes ตอบยังไง
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container ทาง stdin (บท 30) · `-u hermes` = รันเป็น user hermes ให้อ่าน .env และไฟล์ใน hermes-data ได้ (บท 32) · **dispatch** (การส่งงานไปยัง handler ที่ถูกตัว ตามชื่อ tool) ทำ 4 อย่างตามลำดับ: หาชื่อในสมุด → เช็ก argument → เรียก handler → ห่อผลเป็น string · กฎการเช็กต่างกันตามเจ้าของ tool: **tool ในตัว** ของ Hermes (handler อยู่ใน package `tools`) ขาด required = ไม่เรียก ส่วนชื่อเกินยังเรียกแต่แนบคำเตือน · **tool ภายนอก** (plugin, MCP, หรือของเราในสคริปต์นี้) ไม่ถูกเช็ก required เพราะ Hermes ไม่รู้ว่า handler รับอะไรจริง ยกเว้น schema ปิดด้วย `additionalProperties: false` จะปฏิเสธชื่อเกิน (`tools/arg_validation.py:1-9`) · เปลี่ยนอะไร: ไม่เปลี่ยน (ข้อ 4 ถูกปฏิเสธก่อนรันคำสั่ง จึงไม่มีอะไรถูกรันใน terminal)
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่ต่อเน็ต
   **สรุปผลใน 1 ประโยค:** tool ของเราเข้าสมุดได้ด้วย register() บรรทัดเดียว และ dispatch ตอบกลับเป็น JSON ทุกกรณี: สำเร็จ 1 ครั้ง ถูกปฏิเสธ/error 4 ครั้งด้วยเหตุผลต่างกัน
   ```text
   toolset of lab40_shout: lab40
   built-in?: False | terminal built-in?: True
   
   1. dispatch(lab40_shout, {"text": "hello", "times": 2})
      -> {"shout": "HELLO HELLO"}
   
   2. dispatch(lab40_shout, {"text": "hi", "loud": true})
      -> {"error": "loud: not a parameter of lab40_shout. The tool was NOT invoked. Valid parameters: text, times."}
   
   3. dispatch(lab40_shout, {"times": 2})
      -> {"error": "text is required"}
   
   4. dispatch(terminal, {"timeout": 5})
      -> {"error": "terminal is missing required argument(s): command. The tool was NOT invoked. Valid parameters: command, background, timeout, workdir, pty, notify, heartbeat, persist_on_release."}
   
   5. dispatch(lab40_whisper, {"text": "hi"})
      -> {"error": "Unknown tool: lab40_whisper"}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `toolset of lab40_shout: lab40` | สมุดรู้จัก tool ใหม่แล้ว | ✅ ต้องเหมือน | ลงทะเบียนสำเร็จ (`tools/registry.py:778`) |
   | 2 | `built-in?: False | terminal built-in?: True` | tool ของเราไม่ใช่ tool ในตัว ส่วน terminal ใช่ | ✅ ต้องเหมือน | handler ของเราไม่ได้อยู่ใน package `tools` (`is_builtin()` `:702`) กฎการเช็กจึงต่างกัน |
   | 3 | `-> {"shout": "HELLO HELLO"}` | 1. เรียกถูก: handler ทำงานและคืน JSON | ✅ ต้องเหมือน | `tool_result()` แปลง dict เป็น string |
   | 4 | `loud: not a parameter of lab40_shout. The tool was NOT invoked.` | 2. ส่งชื่อ `loud` ที่ไม่มีใน schema: ไม่เรียก handler | ✅ ต้องเหมือน | schema ปิดด้วย `additionalProperties: False` (`tools/arg_validation.py:67`) |
   | 5 | `-> {"error": "text is required"}` | 3. ขาด `text`: dispatch ไม่ได้เช็กให้ handler ของเราตอบเอง | ✅ ต้องเหมือน | tool ภายนอกไม่ถูกเช็ก required (`tools/arg_validation.py:1-9`) |
   | 6 | `terminal is missing required argument(s): command. The tool was NOT invoked.` | 4. terminal ขาด `command`: ไม่เรียก handler | ✅ ต้องเหมือน | tool ในตัวถูกเช็ก required (`:118-121`) จึงไม่มีคำสั่งไหนถูกรัน |
   | 7 | `-> {"error": "Unknown tool: lab40_whisper"}` | 5. ชื่อไม่มีในสมุด | ✅ ต้องเหมือน | `dispatch()` `tools/registry.py:1014` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `NameError: name 'tool_error' is not defined` = บรรทัด import ไม่ครบ · บรรทัดยาว `Tool lab40_shout dispatch error` + Traceback = handler พัง (เช่นลบบรรทัด `if not args.get("text")` ออก) dispatch ยังห่อเป็น `{"error": ...}` ให้ · ข้อ 2 ไม่ถูกปฏิเสธ = ลืม `"additionalProperties": False`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab40\mytool.py → docker compose (CLI) → python3 ใน container (user hermes) → ToolRegistry (registry) → registry.dispatch() → handler (ฟังก์ชันของ tool)
   - ① **CMD (cmd.exe) → lab40\mytool.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab40\mytool.py
   - ② **lab40\mytool.py → docker compose (CLI)** (compose รับ stdin): lab40\mytool.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → ToolRegistry (registry)** (register(lab40_shout)): `register()` `tools/registry.py:778` · handler ของเราไม่อยู่ใน package `tools` → `is_builtin()` = False (`:702`)
   - ⑤ **ToolRegistry (registry) → registry.dispatch()** (dispatch: หาชื่อในสมุด): `dispatch()` `tools/registry.py:1014` · ไม่เจอ = `Unknown tool` (ข้อ 5)
   - ⑥ **registry.dispatch()** (เช็ก argument กับ schema): model เขียน argument เองจากการ์ดเมนู บางครั้งเขียนผิด ถ้าส่งของผิดไปให้ handler อาจพังหรือทำงานผิด Hermes จึงเช็กก่อน แล้วตอบกลับเป็นข้อความที่บอกว่าผิดตรงไหน model อ่านแล้วแก้ใหม่ได้เอง · *เปรียบเทียบ:* เหมือนผู้จัดการตรวจใบสั่งก่อนส่งเข้าครัว ใบสั่งไม่ครบตีกลับพร้อมเขียนว่าขาดอะไร
   - ⑦ **registry.dispatch() → handler (ฟังก์ชันของ tool)** (เรียก handler): `entry.handler(args, **kwargs)` `:1035` · ผลที่ไม่ใช่ string ถูกเปลี่ยนเป็น error (`_normalize_handler_result()` `:997`)
   - ⑧ **handler (ฟังก์ชันของ tool) → registry.dispatch()** (ผลเป็น string JSON เสมอ): handler พัง (exception) ก็ถูกห่อเป็น `{"error": "Tool execution failed: ..."}` (`:1037-1048`) · model จึงได้คำตอบที่อ่านได้ทุกกรณี
   - ⑨ **registry.dispatch() → CMD (cmd.exe)** (ผลกลับมาที่จอ): registry.dispatch() → CMD (cmd.exe)

#### ขั้นที่ 13: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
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

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน**

#### ขั้นที่ 14: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 40 ที่ยังอยู่ใน PR #84
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 84
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `claude/project-thread-v5sn7e` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 40 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-v5sn7e'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 15: เปิดเว็บบทเรียนดูบท 40

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/40-tool-registry.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 16: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 84` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 17: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 84
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 18: merge บท 40

1. **ทำไปเพื่ออะไร:** รวมบท 40 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 84 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 40 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 40 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#84 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 19: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 40 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 20: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 40 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 40 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #84 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 21: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 22: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #84 ...`
6. **ถ้า error:** ไม่เห็น #84 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 23: ติด tag lesson-40

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-40 --target main --title "Lesson 40" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-40 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-40` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-40
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-40 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-40 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 24: build เว็บและ /v/40/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/40/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/40/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/40/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #82
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 25: ปิดเว็บบทเรียน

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

**(1) สมุดเดียว เสียบได้หลายทาง:** tool ในตัว, plugin และ MCP ลงสมุดเดียวกันด้วย `register()` ระบบที่ Hermes หลายตัวทำงานร่วมกันจึงเพิ่มความสามารถให้แต่ละตัวได้โดยไม่แก้ agent loop · **(2) schema คือสัญญา:** description สอน model ว่าเมื่อไรควรใช้ ส่วน parameters บอกว่าต้องส่งอะไร ถ้าออกแบบ tool สำหรับให้ agent ตัวอื่นเรียก (เช่น "ส่งงานให้ Hermes อีกตัว") ต้องเขียนสองส่วนนี้ให้ชัดก่อนเขียนโค้ด · **(3) ปิด schema เมื่อทำได้:** tool ภายนอกไม่ได้ถูกเช็ก required ใส่ `additionalProperties: false` และเช็ก argument ใน handler เอง · **(4) ผลเป็นข้อความเสมอ:** error ก็เป็น JSON ที่ model อ่านแล้วแก้ตัวได้ เป็นแบบที่ควรใช้กับ API ที่ agent เรียก

## 9. Quiz

model เห็นอะไรของ tool บ้าง
   - โค้ดของ handler
   - **name, description และ parameters (schema)**
   - check_fn และ emoji
   - ทุก field ของ ToolEntry
   (model ได้แค่ `tools[]` ในคำขอ ซึ่งสร้างจาก schema (`_definition()` `tools/registry.py:978`))
`registry.register()` ของ todo_list ถูกเรียกเมื่อไร
   - ทุกครั้งที่ Claude ขอใช้ tool
   - ตอนคุณพิมพ์ hermes tools
   - **ตอนไฟล์ `tools/todo_tool.py` ถูก import (ตอน import `tools.schemas` ครั้งแรก)**
   - ทุก 30 วินาที
   (`discover_builtin_tools()` `tools/registry.py:129` เรียกจาก `tools/schemas.py:31`)
ทำไม `browser_cdp` อยู่ในสมุดแต่ไม่ถูกส่งให้ model ในเครื่องของคุณ
   - **check_fn ของมันตอบ False (ไม่มีของที่ต้องใช้)**
   - schema ผิด
   - ชื่อซ้ำ
   - Anthropic ไม่รับ
   (`get_definitions()` ข้ามตัวที่ check_fn ไม่ผ่าน · registry.py ขั้นที่ 8)
schema ของ Anthropic ต่างจากรูปกลางของ Hermes ยังไง
   - ไม่ต่าง
   - ไม่มี description
   - ไม่มี required
   - **ไม่มีเปลือก function และเรียก parameters ว่า input_schema**
   (`convert_tools_to_anthropic()` `agent/anthropic_message_convert.py:144` · schema.py ขั้นที่ 10)
เรียก `terminal` โดยไม่ส่ง `command` จะเกิดอะไร
   - รันคำสั่งว่าง
   - **dispatch ไม่เรียก handler และตอบ error ว่าขาด command**
   - Hermes ล้ม
   - ใช้ค่า default
   (terminal เป็น tool ในตัว ขาด required = ปฏิเสธ (`tools/arg_validation.py:118-121`) · mytool.py ข้อ 4)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #84
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #84, tag `lesson-40`, `/v/40/` เปิดได้, ปิด issue #82

## 11. คำถามค้าง

- ทุกกล่องผ่านบน Windows แล้ว (2026-12-15)
- จำนวน check_fn ที่ผ่าน (36) อาจต่างบนเครื่องผู้เรียนถ้าตั้ง key ของบริการอื่นไว้ ยังไม่ยืนยัน
- plugin ที่ผู้เรียนติดตั้งเองลงทะเบียน tool ยังไง (scope ต่อ profile, override) ยังไม่ได้ลองในบทนี้

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| tool schema (การ์ดของ tool) | dict ที่มี `name`, `description` และ `parameters` ส่งไปให้ model ทุกคำขอใน `tools[]` model รู้จัก tool จากการ์ดนี้อย่างเดียว ไม่เห็นโค้ดที่ทำงานจริง | เหมือนการ์ดเมนูที่บอกชื่ออาหาร คำอธิบาย และสิ่งที่ลูกค้าต้องบอกตอนสั่ง |
| handler (ฟังก์ชันที่ทำงานจริงของ tool) | ฟังก์ชัน Python ที่ Hermes เรียกเมื่อ model ขอใช้ tool รับ `args` เป็น dict แล้วคืนผลเป็น string JSON เสมอ (error ก็เป็น `{"error": ...}`) | เหมือนพ่อครัวที่ลงมือทำอาหารตามใบสั่ง |
| tool registry / `ToolEntry` (สมุดรายชื่อ tool) | สมุดตัวเดียวของทั้งโปรแกรม (`registry` ใน `tools/registry.py`) ไฟล์ tool ทุกไฟล์เรียก `registry.register()` ตอนถูก import แต่ละแถวคือ `ToolEntry` ที่เก็บ schema, handler, check_fn, toolset, emoji ฯลฯ | เหมือนสมุดพนักงานของร้าน ชื่อพ่อครัวแต่ละคน แผนก และการ์ดเมนูที่เขาทำได้ |
| `check_fn` (เช็กความพร้อมของ tool) | ฟังก์ชันไม่มี argument ที่ตอบ True/False ว่า tool ใช้ได้ไหมตอนนี้ เช่น มี key หรือมีโปรแกรมที่ต้องใช้ ไม่ผ่านหรือ error = tool นั้นไม่ถูกส่งให้ model เลย Hermes จำคำตอบไว้ 30 วินาที | เหมือนดูตารางเข้างานตอนเช้า พ่อครัวที่ไม่มา เมนูของเขาไม่ถูกพิมพ์ |
| JSON Schema (`type`, `properties`, `required`, `enum`) | ภาษามาตรฐานสำหรับบอกว่า JSON ก้อนหนึ่งต้องหน้าตาแบบไหน ใช้ใน `parameters` ของ tool: `properties` = ชื่อและชนิดของแต่ละ argument, `required` = ต้องส่ง, `enum` = ค่าที่อนุญาต, `additionalProperties: false` = ห้ามส่งชื่ออื่น | เหมือนแบบฟอร์มสั่งอาหารที่บอกว่าช่องไหนต้องกรอก ช่องไหนเลือกได้จากตัวเลือกเท่านั้น |
| `input_schema` (รูป tool ของ Anthropic) | Hermes เก็บ tool เป็นรูปกลางแบบ OpenAI `{"type": "function", "function": {...parameters}}` แล้วตอนส่งไป Anthropic ตัวแปลง `convert_tools_to_anthropic()` ถอดเปลือกออกและเปลี่ยนชื่อ `parameters` เป็น `input_schema` | เหมือนเมนูต้นฉบับภาษาเดียว ที่ล่ามแปลหัวข้อให้ลูกค้าแต่ละชาติอ่าน เนื้อหาเดิม |
| dispatch (ส่งงานให้ handler ตามชื่อ tool) | `registry.dispatch(name, args)` หาชื่อในสมุด เช็ก argument กับ schema (tool ในตัว: ขาด required = ไม่เรียก) แล้วเรียก handler และห่อผลเป็น string · ไม่มีชื่อ = `Unknown tool` | เหมือนผู้จัดการรับใบสั่ง ตรวจว่ากรอกครบ แล้วส่งให้พ่อครัวที่ถูกคน |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [tool call (tool_use / tool_result)](24-read-logs.md) (บท 24) · [tool_use / tool_result](32-message-json.md) (บท 32) · [รูปแบบ message (OpenAI vs Anthropic)](32-message-json.md) (บท 32) · [request dump (HERMES_DUMP_REQUESTS)](32-message-json.md) (บท 32) · [ส่วนต้นของคำขอ (prompt prefix)](37-agent-core-journey.md) (บท 37) · [agent loop (run_conversation())](27-prompt-journey.md) (บท 27)
<!-- glossary:end -->
