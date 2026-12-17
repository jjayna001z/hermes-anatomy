# บท 47: MCP

- Phase 4: Tools และ security · anatomy: `tools` · shell: [CMD] (คำสั่ง Hermes และสคริปต์รันใน container ผ่าน `docker compose exec`)
- issue #97 · PR #99 · หน้าเว็บ `site/lessons/47-mcp.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ผ่านบน Windows แล้วทุกขั้น (ผู้เรียนแจ้ง 2026-12-17)** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-17) กับ image v0.23.6 · **บทนี้ไม่เรียก Claude**
> **ไฟล์ที่สร้างเอง:** `hermes-data\mcp-lab\shop_server.py` (v1 → v2) และ `hermes-docker\lab47\mcp.py` · **config.yaml ถูกแก้ผ่าน `hermes mcp add` และ `hermes tools disable/enable`**
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** MCP คือปลั๊กมาตรฐานที่ให้โปรแกรมภายนอก (MCP server) เสนอ tool ให้ Hermes · คุณจด server ใน `mcp_servers:` → ตอนเริ่ม Hermes **เปิด server เป็นโปรแกรมลูก** (stdio) แล้วถาม `tools/list` ด้วย JSON-RPC → ลงสมุดเป็น **`mcp__shop__get_price`** ใน toolset `mcp-shop` (กรองด้วย include/exclude) → Claude หาเจอผ่านสะพาน `tool_search` แล้วเรียกผ่าน `tool_call` (บท 41) → handler ส่ง `tools/call` → ได้ `{"result"}` หรือ `{"error"}` · error ที่ไม่ใช่ `ToolError` ถูกซ่อน รายละเอียดอยู่ใน `logs\mcp-stderr.log`

เส้นทางย่อ: mcp_servers: → เปิด server → tools/list → ลงสมุด mcp__ → Claude หาเจอ → tools/call → tool result

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** ร้านเราสั่งของจากร้านค้าข้างนอกได้: สมุดรายชื่อร้านค้า (config) · เปิดร้านแล้วโทรถามว่ามีอะไรขาย (tools/list) · ใส่ในเมนูพร้อมป้ายชื่อร้าน (mcp__shop__) · ลูกค้าสั่ง พนักงานส่งใบสั่งไปที่ช่อง (tools/call) · เรื่องภายในของร้านค้าอยู่ในสมุดบ่น (log)

1. **สถานี 1 · จดไว้ใน config.yaml:** hermes mcp add เขียน mcp_servers.shop: command + args (path ฝั่ง container) + enabled · *ร้านอาหาร:* สมุดรายชื่อร้านค้า
2. **สถานี 2 · เปิด server ตอนเริ่ม:** gateway / session ใหม่ / /reload mcp เรียก discover_mcp_tools() แล้วเปิด python3 shop_server.py (env ถูกกรอง key) · *ร้านอาหาร:* เปิดร้านแล้วโทรหาร้านค้า
3. **สถานี 3 · ถามรายชื่อ tool:** JSON-RPC: initialize → tools/list ได้ชื่อ คำอธิบาย และ inputSchema · *ร้านอาหาร:* ถามว่ามีอะไรขาย
4. **สถานี 4 · ลงสมุดเป็น mcp__shop__*:** ชื่อใหม่ mcp__<server>__<tool> · toolset mcp-shop · include/exclude · +4 utility tool · *ร้านอาหาร:* ใส่ในเมนูพร้อมป้ายชื่อร้าน
5. **สถานี 5 · Claude หาเจอผ่านสะพาน tool_search:** tool ของ MCP ไม่อยู่ในรายการ tool ตรง ๆ แต่ซ่อนหลังสะพาน tool_search / tool_describe / tool_call (บท 41) · Claude ค้นเจอแล้วเรียกผ่าน tool_call ซึ่ง handle_function_call แกะเป็น tool จริง · *ร้านอาหาร:* ของร้านค้าข้างนอกอยู่ในเล่มเมนูเต็ม ลูกค้าขอดูแล้วสั่ง
6. **สถานี 6 · tool call เข้า handler:** _make_tool_handler(): trust gate, circuit breaker, หา server ที่ต่ออยู่ · *ร้านอาหาร:* พนักงานรับใบสั่ง
7. **สถานี 7 · tools/call ไปที่ server:** session.call_tool() ส่ง JSON-RPC · stderr ของ server ไปที่ logs/mcp-stderr.log · *ร้านอาหาร:* ส่งใบสั่งเข้าช่องของร้านค้า
8. **สถานี 8 · tool result กลับ:** isError → {"error"} · ปกติ → {"result"} · ValueError ถูกซ่อน ToolError ส่งข้อความครบ · *ร้านอาหาร:* ได้ของ หรือได้คำตอบว่าทำไม่ได้

### สถานีทีละสถานี

1. **mcp_servers:**
   - โปรแกรมทำอะไร: `command` + `args` (stdio) หรือ `url` (HTTP) · `tools.include/exclude`
   - 🍜 ในร้านอาหาร: สมุดรายชื่อร้านค้า
   - เห็นได้ที่: ขั้นที่ 6-7 · โค้ด: `tools/mcp/config.py:742`
   - ของที่ถืออยู่ในมือ:

   ```text
   shop: command python3
   ```
2. **เปิด server**
   - โปรแกรมทำอะไร: เปิดตอนเริ่ม ไม่ใช่ตอนเรียก · env กรอง key ออก
   - 🍜 ในร้านอาหาร: โทรหาร้านค้าตอนเปิดร้าน
   - เห็นได้ที่: ขั้นที่ 9 · 12 · โค้ด: `tools/mcp/transport.py:127`
   - ของที่ถืออยู่ในมือ:

   ```text
   python3 shop_server.py
   ```
3. **tools/list**
   - โปรแกรมทำอะไร: JSON-RPC `initialize` → `tools/list`
   - 🍜 ในร้านอาหาร: ถามว่ามีอะไรขาย
   - เห็นได้ที่: ขั้นที่ 9 · โค้ด: `tools/mcp/discovery.py:148`
   - ของที่ถืออยู่ในมือ:

   ```text
   [list_items, get_price]
   ```
4. **ลงสมุด**
   - โปรแกรมทำอะไร: `mcp__shop__get_price` ใน toolset `mcp-shop` · กรองด้วย include/exclude
   - 🍜 ในร้านอาหาร: ใส่ในเมนูพร้อมป้ายชื่อร้าน
   - เห็นได้ที่: ขั้นที่ 12 · 15 · โค้ด: `tools/mcp/registration.py:457`
   - ของที่ถืออยู่ในมือ:

   ```text
   6 tool (2 + utility 4)
   ```
5. **Claude หาเจอ**
   - โปรแกรมทำอะไร: schema แปลงจาก inputSchema · คำอธิบายถูกสแกนหา injection (แค่เตือน) · ซ่อนหลังสะพาน `tool_search` (`tools/deferral.py:453`)
   - 🍜 ในร้านอาหาร: ของอยู่ในเล่มเมนูเต็ม
   - เห็นได้ที่: ขั้นที่ 12 ข้อ 2 · โค้ด: `tools/mcp/schema.py:232`
   - ของที่ถืออยู่ในมือ:

   ```text
   "required": ["item"]
   ```
6. **tool call → handler**
   - โปรแกรมทำอะไร: trust gate · circuit breaker · หา server
   - 🍜 ในร้านอาหาร: พนักงานรับใบสั่ง
   - เห็นได้ที่: ขั้นที่ 12 ข้อ 3-5 · โค้ด: `tools/mcp/handlers.py:966`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"item": "pizza"}
   ```
7. **tools/call**
   - โปรแกรมทำอะไร: `session.call_tool()` · stderr ของ server → `logs/mcp-stderr.log`
   - 🍜 ในร้านอาหาร: ส่งใบสั่งเข้าช่อง
   - เห็นได้ที่: ขั้นที่ 13 · โค้ด: `tools/mcp/handlers.py:730`
   - ของที่ถืออยู่ในมือ:

   ```text
   ValueError: unknown item: pizza
   ```
8. **tool result**
   - โปรแกรมทำอะไร: `{"result"}` / `{"error"}` · ToolError ส่งข้อความครบ
   - 🍜 ในร้านอาหาร: ได้ของ หรือคำตอบว่าทำไม่ได้
   - เห็นได้ที่: ขั้นที่ 12 · 18 · โค้ด: `tools/mcp/handlers.py:895`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"result": "55"}
   ```

## 1. เป้าหมาย: บทนี้จะได้เรียนรู้อะไร

**เรื่องที่จะเข้าใจ**

- MCP (Model Context Protocol) คืออะไร และทำไมมันเป็นทางเพิ่ม tool ให้ Hermes โดยไม่แก้โค้ด Hermes
- Hermes เป็น MCP client: อ่าน `mcp_servers:` → เปิด server ตอนเริ่ม → ถามรายชื่อ tool ด้วย JSON-RPC → ลงสมุดเป็น `mcp__<server>__<tool>`
- tool call ของ MCP เดินทางยังไง และ tool result หน้าตาแบบไหน (`{result}` / `{error}`)
- ข้อมูลของ MCP อยู่ตรงไหนใน hermes-data: config, ไฟล์ server, `logs\mcp-stderr.log`
- ความปลอดภัยของ MCP: server รันด้วยสิทธิ์ของ Hermes, env ถูกกรอง key ออก, คำอธิบาย tool ถูกสแกนแต่ไม่บล็อก

**สิ่งที่จะลงมือทำเป็น**

- เขียน MCP server ด้วย Python เอง แล้วลงทะเบียนด้วย `hermes mcp add`
- ตรวจด้วย `hermes mcp list` / `hermes mcp test` / `hermes config get mcp_servers.shop`
- ส่อง MCP client ของ Hermes ด้วยสคริปต์ แล้วเรียก tool แทน Claude
- ลองอีกแบบ 2 แบบ: ปิด tool บางตัว (exclude) และเปลี่ยน error เป็น `ToolError` แล้วเทียบผล

**ผลที่คาดว่าจะได้รับ: ทดลองแล้วจะเห็นอะไร และเอาไปใช้จริงยังไง**

| จากการทดลองในบทนี้ จะเห็นว่า | เอาไปใช้จริงยังไง |
|---|---|
| ขั้น 6-9: `hermes mcp add` ลองต่อ server แล้วจด `command` + `args` ลง config.yaml และ `mcp test` เจอ tool 2 ตัว | เวลาติดตั้ง MCP server จริง (GitHub, Notion ฯลฯ) ใช้ลำดับเดียวกัน: add → test → ดู config · ถ้าต่อไม่ได้ ดู `logs\mcp-stderr.log` ก่อนเสมอ |
| ขั้น 12: tool ของ server กลายเป็น `mcp__shop__get_price` ใน toolset `mcp-shop` พร้อม tool ช่วยอีก 4 ตัว และเรียกได้ด้วย `handle_function_call()` ตัวเดียวกับ tool ในตัว | เวลาอ่าน log/session ของแชตจริง ชื่อที่ขึ้นต้น `mcp__` บอกทันทีว่า tool มาจาก server ไหน · ถ้า server มี tool เยอะ schema จะยาวและกิน token ทุกรอบ |
| ขั้น 13: Claude ได้แค่ `Error executing tool get_price` แต่สาเหตุ `ValueError: unknown item: pizza` อยู่ใน log | เมื่อ agent บอกว่า MCP tool พังโดยไม่มีเหตุผล ให้ไปดู `hermes-data\logs\mcp-stderr.log` ไม่ใช่ถาม agent |
| 🔀 ขั้น 15 เทียบขั้น 12: exclude `list_items` แล้ว tool หายจากสมุด เรียกได้ `Unknown tool` โดยไม่ต้องแก้ server | ให้แต่ละ agent เห็นเฉพาะ tool ที่ต้องใช้ด้วย `tools.include`/`exclude` โดยเฉพาะ tool ที่เขียน/ลบข้อมูลได้ ลดความเสี่ยงและลด token |
| 🔀 ขั้น 18 เทียบขั้น 12: server ที่โยน `ToolError` ส่งข้อความ `unknown item: pizza. Try one of: ...` ถึง Claude | ถ้าเขียน MCP server ให้ทีม ให้ error บอกเหตุผลและทางแก้ agent จะแก้ตัวเองในรอบถัดไปได้ ไม่ต้องให้คนมาดู log |

**🔀 การทดลองแบบเทียบ 2 ทางในบทนี้** (ทายก่อนรัน แล้วเทียบกับแบบหลัก): ขั้น 15 เทียบขั้น 12: รัน mcp.py อีกครั้งหลังปิด list_items · ขั้น 18 เทียบขั้น 12: รัน mcp.py อีกครั้งกับ server v2

## 1.1 ความรู้ที่ต้องมีก่อน

บท 13 (bind mount) · บท 32 (JSON-RPC / message JSON) · บท 34 (config.yaml, <code>hermes config get</code>) · บท 40-41 (registry, toolset) · บท 42 (tool call/result) · บท 43 (<code>handle_function_call()</code>) · บท 46 (browser tool)


## 2. เข้าใจก่อนลงมือ
### 2.1 MCP แก้ปัญหาอะไร
tool ในตัวของ Hermes (บท 40) เขียนเป็น Python ในโค้ดของ Hermes · ถ้าอยากให้ agent ใช้ GitHub, Notion, ฐานข้อมูลของบริษัท ฯลฯ ทุก agent ต้องเขียน tool เองซ้ำ ๆ · MCP คือ**ปลั๊กมาตรฐาน**: ใครเขียน MCP server ครั้งเดียว agent ทุกตัวที่เป็น MCP client (Hermes, Claude Code, Codex ฯลฯ) ใช้ได้ · Hermes เป็นฝั่ง **client** (`tools/mcp/client.py:1-9`)

### 2.2 ตัวละคร

| ตัวละคร | คือ | ในบทนี้ |
|---|---|---|
| MCP server | โปรแกรมที่ประกาศ tool (ชื่อ, คำอธิบาย, inputSchema) และรับการเรียก | `shop_server.py` (tool `list_items`, `get_price`) |
| transport | ทางคุย: **stdio** = Hermes เปิด server เป็น process ลูกแล้วคุยผ่าน stdin/stdout · **HTTP** = ต่อไปที่ `url` | stdio (`command: python3`) |
| ข้อความ | JSON-RPC 2.0 (บท 32): `initialize` → `tools/list` → `tools/call` | ส่งระหว่าง Hermes กับ server ในขั้นที่ 9, 12 |
| MCP client | ส่วนของ Hermes ที่ต่อ server และลงสมุด tool | `tools/mcp/` (discovery, registration, handlers) |

### 2.3 server ถูกเปิดเมื่อไหร่

- **ไม่ได้เปิดตอน Claude ขอ** แต่เปิดตอนเริ่ม: gateway (`gateway/run_bootstrap.py:800-807`), CLI session ใหม่, cron (`cron/scheduler.py:1774`) เรียก `discover_mcp_tools()` (`tools/mcp/discovery.py:619`) แล้วค้างไว้ตลอดอายุ process
- เพิ่ม server ใหม่แล้วต้องเริ่ม session ใหม่ หรือพิมพ์ `/reload mcp` ในแชต (ข้อความท้าย `hermes mcp add`) · gateway ที่รันอยู่ต้อง `docker compose restart`
- stderr ของทุก stdio server ไปที่ `logs/mcp-stderr.log` มีหัว `===== starting MCP server '...' =====` ทุกครั้งที่เปิด


### 2.4 ชื่อและสมุด

- ชื่อ tool = `mcp__` + server + `__` + tool (`mcp_prefixed_tool_name()` `tools/mcp/schema.py:176`) ตัวอักษรนอก `[A-Za-z0-9_]` กลายเป็น `_` และยาวเกิน 64 ตัวจะถูกตัดแล้วต่อ hash
- toolset = `mcp-<server>` (`tools/mcp/registration.py:390`) · ถ้าชื่อชน tool ในตัว Hermes **ไม่ลงทะเบียน** tool ของ MCP (รักษาของในตัวไว้ `:406-407`)
- ถ้า server บอกว่ามี resources/prompts Hermes เพิ่ม tool ช่วย 4 ตัว (`list_resources`, `read_resource`, `list_prompts`, `get_prompt`) ปิดได้ด้วย `tools.resources: false` / `tools.prompts: false` (`_select_utility_schemas()` `:210`)


### 2.5 ความปลอดภัย

- **MCP server คือโปรแกรมที่รันในเครื่องของ Hermes** (stdio) มีสิทธิ์เท่ากับ user hermes ใน container อ่าน hermes-data ได้ · ติดตั้งเฉพาะ server ที่เชื่อถือ
- Hermes ส่ง env ที่**กรอง API key ออก**ให้ server: เหลือแค่ค่าพื้นฐาน + ที่ใส่ใน `env:` ของ server (`_build_safe_env()` `tools/mcp/config.py:199`)
- คำอธิบาย tool ถูกสแกนหาข้อความแนว prompt injection เช่น "ignore previous instructions" แต่**แค่เตือนใน log ไม่บล็อก** (`_scan_mcp_description()` `tools/mcp/schema.py:15-16`, `:36`)
- tool ของ MCP **ไม่ผ่านด่าน approval ของบท 45** (ด่านนั้นอยู่ใน terminal tool) แต่มี trust gate ของ MCP เอง (`_trust_gate_check()` `tools/mcp/handlers.py:204`) ยังไม่ได้ลองในบทนี้


### 2.6 docs กับโค้ด

- docs `website/docs/user-guide/features/mcp.md` แนะนำ `/reload mcp` หลังแก้ config ตรงกับข้อความท้าย `hermes mcp add`
- ตัวอย่าง Python MCP server ในเว็บส่วนใหญ่ใช้ `from mcp.server.fastmcp import FastMCP` ซึ่ง**ใช้ไม่ได้กับ SDK รุ่น 2.3.0 ใน image** (ผลจริงใน cloud: `ModuleNotFoundError ... FastMCP was renamed to MCPServer`) บทนี้จึงใช้ `MCPServer`



## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/47-mcp.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b31`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **config.yaml mcp_servers: → discover_mcp_tools()** (① อ่าน mcp_servers:): MCP server ไม่ได้ถูกเปิดตอน Claude ขอ แต่ถูกเปิดตอน Hermes เริ่ม (gateway / CLI session ใหม่) จาก config.yaml แล้วค้างไว้ · *เปรียบเทียบ:* ฝ่ายจัดซื้อเปิดสมุดรายชื่อร้านค้าตอนเปิดร้าน
   - ▶ ข้อมูลเข้า:
      ```text
      config.yaml
      ```
   - ◀ ข้อมูลออก:
      ```text
      servers
      ```
2. **discover_mcp_tools() → shop_server.py (MCP server, process ลูก)** (② เปิด server + initialize + tools/list): `_connect_server()` `tools/mcp/discovery.py:148` → `_stdio_launch()` `tools/mcp/transport.py:127` · env กรอง key ออก `_build_safe_env()` `tools/mcp/config.py:199`
   - ▶ ข้อมูลเข้า:
      ```text
      command+args
      ```
   - ◀ ข้อมูลออก:
      ```text
      tools
      ```
3. **shop_server.py (MCP server, process ลูก) → tool registry (toolset mcp-shop)** (③ ลงสมุดเป็น mcp__shop__*): `_register_server_tools()` `tools/mcp/registration.py:457` · ชื่อ `mcp_prefixed_tool_name()` `tools/mcp/schema.py:176` · schema `_convert_mcp_schema()` `:232` · สแกนคำอธิบาย `_scan_mcp_description()` `:36`
   - ▶ ข้อมูลเข้า:
      ```text
      tools
      ```
   - ◀ ข้อมูลออก:
      ```text
      registry
      ```
4. **tool registry (toolset mcp-shop) → agent loop (บท 42)** (④ Claude หาเจอผ่านสะพาน tool_search): tool ของ MCP ถูกซ่อนหลังสะพาน tool_search / tool_describe / tool_call (บท 41) · `is_deferrable_tool_name()` `tools/deferral.py:453` · Claude เรียกผ่าน `tool_call` แล้ว `handle_function_call()` แกะเป็น tool จริง (`tools/calls.py:330-333`)
   - ▶ ข้อมูลเข้า:
      ```text
      registry
      ```
   - ◀ ข้อมูลออก:
      ```text
      schema
      ```
5. **agent loop (บท 42) → MCP handler (_make_tool_handler)** (⑤ tool call): `_make_tool_handler()` `tools/mcp/handlers.py:966`: trust gate, circuit breaker, หา server ที่ต่ออยู่
   - ▶ ข้อมูลเข้า:
      ```text
      tool call
      ```
   - ◀ ข้อมูลออก:
      ```text
      handler
      ```
6. **MCP handler (_make_tool_handler) → shop_server.py (MCP server, process ลูก)** (⑥ tools/call): `session.call_tool()` `handlers.py:730`
   - ▶ ข้อมูลเข้า:
      ```text
      args
      ```
   - ◀ ข้อมูลออก:
      ```text
      JSON-RPC
      ```
7. **shop_server.py (MCP server, process ลูก) → hermes-data\logs\mcp-stderr.log** (⑦ stderr ของ server ลง log): `logs/mcp-stderr.log` (`tools/mcp/config.py:26`)
   - ▶ ข้อมูลเข้า:
      ```text
      traceback
      ```
   - ◀ ข้อมูลออก:
      ```text
      log
      ```
8. **shop_server.py (MCP server, process ลูก) → agent loop (บท 42)** (⑧ tool result กลับ): `_render_call_tool_result()` `handlers.py:895`: isError → `{"error"}` · ปกติ → `{"result"}`
   - ▶ ข้อมูลเข้า:
      ```text
      CallToolResult
      ```
   - ◀ ข้อมูลออก:
      ```text
      tool result
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `mcp_servers.<name>.command` / `args` | string / list[string] | โปรแกรมที่ Hermes เปิด (stdio) · path ฝั่ง container | `hermes mcp add` | `_stdio_launch()` `tools/mcp/transport.py:127` | `/opt/data/config.yaml` | `hermes-data\config.yaml` (ท้ายไฟล์) |
| `mcp_servers.<name>.url` | string | server แบบ HTTP (แทน command) | `hermes mcp add --url` | `_http_endpoint()` `:117` | เหมือนข้างบน | เหมือนข้างบน |
| `mcp_servers.<name>.enabled` / `env` | bool / dict | เปิดใช้ · env ที่ส่งให้ server (ที่เดียวที่ส่ง secret ได้) | คุณ | `_build_safe_env()` `tools/mcp/config.py:199` | เหมือนข้างบน | เหมือนข้างบน |
| `mcp_servers.<name>.tools.include` / `exclude` / `resources` / `prompts` | list[glob] / bool | เลือก tool · include ชนะ exclude | `hermes tools disable/enable` | `_make_tool_filter()` `tools/mcp/registration.py:272` | เหมือนข้างบน | เหมือนข้างบน |
| ชื่อ tool | `mcp__<server>__<tool>` (≤64) | ชื่อที่ Claude เห็น · toolset `mcp-<server>` | `mcp_prefixed_tool_name()` `tools/mcp/schema.py:176` | registry (บท 40) | - | - |
| schema | `{name, description, parameters}` | แปลงจาก inputSchema ของ server | `_convert_mcp_schema()` `:232` | agent loop | - | - |
| tool result | string JSON `{result}` / `{error}` (+ `structuredContent`, `_meta` ถ้ามี) | isError → error | `_render_call_tool_result()` `tools/mcp/handlers.py:895` | Claude | - | - |
| log ของ server | ข้อความ | stderr ของทุก stdio server + หัวบรรทัดตอนเปิด | `_get_mcp_stderr_log()` `tools/mcp/config.py:26` | คุณ | `/opt/data/logs/mcp-stderr.log` | `hermes-data\logs\mcp-stderr.log` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `tools/mcp/client.py:1-9` · `tools/mcp/discovery.py:148`, `:619` · `tools/mcp/config.py:26`, `:199`, `:742` · `tools/mcp/transport.py:127`
- `tools/mcp/registration.py:210`, `:272`, `:390-410`, `:457` · `tools/mcp/schema.py:15-41`, `:176`, `:232`
- `tools/mcp/handlers.py:204`, `:730`, `:895-910`, `:966` · `gateway/run_bootstrap.py:800-807`
- `hermes_cli/mcp_config.py:640`, `:866` · `hermes_cli/tools_config_mcp.py:248` · docs `website/docs/user-guide/features/mcp.md`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · กล่อง 1-18 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `hermes-data\mcp-lab\shop_server.py` (v1 → v2) และ `lab47\mcp.py` · **ไม่เรียก Claude** · config.yaml ถูกแก้ผ่านคำสั่ง Hermes เท่านั้น · ต้องทำบท 32 (JSON-RPC/message), บท 40-43 (registry, toolset, tool call, `handle_function_call()`) ก่อน

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** กล่อง 2-18 ทำกับ Hermes ตัวจริงที่โฟลเดอร์นี้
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

1. **ทำไปเพื่ออะไร:** ให้ภาษาไทยและเส้นตารางในผลแสดงถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```

   **คำสั่งนี้ทำอะไร:** สลับ CMD ให้อ่านตัวอักษรแบบ UTF-8 ภาษาไทยจะได้ไม่เพี้ยน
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

#### ขั้นที่ 4: สร้างโฟลเดอร์ mcp-lab ใน hermes-data

1. **ทำไปเพื่ออะไร:** ที่วางไฟล์ MCP server ให้ container มองเห็น (ผ่าน bind mount)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-data\mcp-lab
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ว่างใน hermes-data ไว้วางไฟล์ MCP server ที่ container มองเห็น
4. **อธิบาย:** ต่างจากบทก่อน ๆ ที่วางสคริปต์ไว้ใน hermes-docker: ไฟล์ server ต้องอยู่ที่ Hermes **เปิดเองได้ทุกเมื่อ** (ตอน gateway เริ่ม, ตอน `mcp test`) ไม่ใช่ส่งผ่าน stdin ครั้งเดียว จึงวางใน hermes-data ซึ่งคือ `/opt/data` ใน container (บท 13) · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `D:\hermes-learn\hermes-data\mcp-lab` = `/opt/data/mcp-lab` ใน container
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file ... already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s D:\hermes-learn\hermes-data\mcp-lab`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-data
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-data** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-data

#### ขั้นที่ 5: เขียน shop_server.py (MCP server ของเราเอง)

1. **ทำไปเพื่ออะไร:** มี MCP server ตัวเล็กที่อ่านได้ทุกบรรทัด ให้ Hermes ต่อเข้าไปใช้ tool ของมัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\mcp-lab\shop_server.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์ MCP server แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\mcp-lab\shop_server.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. สร้าง MCP server ชื่อ `shop` ด้วย MCP SDK ที่ติดมากับ image
   2. ประกาศ tool 2 ตัวด้วย `@mcp.tool()`: `list_items` (ไม่มี parameter) และ `get_price(item)` (ต้องส่งชื่อสินค้า)
   3. ชื่อฟังก์ชัน = ชื่อ tool · docstring = คำอธิบายที่ Claude จะเห็น · type hint = schema ของ parameter
   4. ของที่ไม่มีขายโยน `ValueError` (ขั้นที่ 18 จะเปลี่ยนเป็น `ToolError` แล้วเทียบ)
   5. `mcp.run()` = รอข้อความจาก stdin ตอบทาง stdout (stdio) ไม่เปิด port

   ```python
   # shop_server.py: MCP server ตัวเล็กของบท 47 (คุยกับ Hermes ผ่าน stdin/stdout)
   from mcp.server.mcpserver import MCPServer

   mcp = MCPServer("shop")
   PRICES = {"tea": 40, "coffee": 55, "cocoa": 60}


   @mcp.tool()
   def list_items() -> list[str]:
       """List every item the lab shop sells."""
       return sorted(PRICES)


   @mcp.tool()
   def get_price(item: str) -> int:
       """Return the price in baht of one item from the lab shop."""
       if item not in PRICES:
           raise ValueError(f"unknown item: {item}")
       return PRICES[item]


   if __name__ == "__main__":
       mcp.run()          # ค่าตั้งต้น = stdio: อ่าน JSON-RPC จาก stdin ตอบทาง stdout
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1 | `# shop_server.py: ...` | คอมเมนต์ | - |
   | 2 | `from mcp.server.mcpserver import MCPServer` | ใช้ MCP SDK สำหรับ Python ที่ติดมากับ image (รุ่น 2.3.0) · รุ่น 2 เปลี่ยนชื่อจาก `FastMCP` เป็น `MCPServer` | package `mcp` ใน `/opt/hermes/.venv` (ตัวเดียวกับที่ Hermes ใช้เป็น client) |
   | 4 | `mcp = MCPServer("shop")` | สร้าง server ชื่อ shop | - |
   | 5 | `PRICES = {...}` | ข้อมูลร้านค้า 3 อย่าง | - |
   | 8-11 | `@mcp.tool() def list_items() -> list[str]` | ประกาศ tool แรก: ชื่อ = ชื่อฟังก์ชัน, คำอธิบาย = docstring, ไม่มี parameter | กลายเป็น `mcp__shop__list_items` |
   | 14-19 | `@mcp.tool() def get_price(item: str) -> int` | tool ที่สอง: type hint `item: str` กลายเป็น inputSchema · ของไม่มีขายให้โยน error | Hermes เห็น `{"item": {"type": "string"}}` required |
   | 22-23 | `if __name__ == "__main__": mcp.run()` | เริ่ม server แบบ stdio: อ่าน JSON-RPC จาก stdin ตอบทาง stdout จนกว่า Hermes ปิดท่อ | Hermes เปิดด้วย `command` + `args` (`_stdio_launch()` `tools/mcp/transport.py:127`) |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `D:\hermes-learn\hermes-data\mcp-lab\shop_server.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del D:\hermes-learn\hermes-data\mcp-lab\shop_server.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-data\mcp-lab\shop_server.py ↔ /opt/data/mcp-lab
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-data\mcp-lab\shop_server.py ↔ /opt/data/mcp-lab** (คุณวางโค้ดแล้ว Save): VS Code → hermes-data\mcp-lab\shop_server.py ↔ /opt/data/mcp-lab

#### ขั้นที่ 6: ลงทะเบียน server shop ให้ Hermes (hermes mcp add) 📋

1. **ทำไปเพื่ออะไร:** ให้ Hermes ลองต่อ server แล้วจดลง config.yaml
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes mcp add shop --command python3 --args /opt/data/mcp-lab/shop_server.py
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes ลองเปิด server ที่เราเขียน ถามรายชื่อ tool แล้วจดลง config.yaml
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `hermes mcp add shop` = ชื่อ server (ใช้เป็นชื่อในสมุดและในชื่อ tool) · `--command python3` = โปรแกรมที่ Hermes จะเปิด · `--args /opt/data/mcp-lab/shop_server.py` = ส่วนต่อท้าย **ต้องเป็น path ฝั่ง container** ไม่ใช่ `D:\...` เพราะ python3 รันใน container (`--args` ต้องอยู่ท้ายสุด) · ระหว่างทาง Hermes ต่อจริงหนึ่งครั้งแล้วถาม `Enable all 2 tools? [Y/n/select]:` **กด Enter** (= Y) · โค้ด `cmd_mcp_add()` `hermes_cli/mcp_config.py:640` · เปลี่ยนอะไร: `hermes-data\config.yaml` มีหมวด `mcp_servers:` เพิ่มท้ายไฟล์ (ขั้นที่ 7)
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ตัวเลขเวลาไม่มีในผลนี้
   **สรุปผลใน 1 ประโยค:** Hermes ต่อ server ได้ เจอ 2 tool และจดลง config.yaml

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัด ⚠ = คำเตือนของ image (ไม่เกี่ยวกับบทนี้)
   - `Connected! Found 2 tool(s)` = Hermes เปิด server ได้จริงและได้รายชื่อ tool
   - `Enable all 2 tools?` = กด Enter
   - `Saved 'shop' to ~/./config.yaml` = จดลง hermes-data\config.yaml แล้ว (`~` = /opt/data)

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   
     Connecting to 'shop'...
   
     ✓ Connected! Found 2 tool(s) from 'shop':
   
       list_items                               List every item the lab shop sells.
       get_price                                Return the price in baht of one item from the lab shop.
   
     Enable all 2 tools? [Y/n/select]:
     ✓ Saved 'shop' to ~/./config.yaml (2/2 tools enabled)
     Start a new session to use these tools, or run /reload mcp to load them into open sessions.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `✓ Connected! Found 2 tool(s) from 'shop':` | ต่อได้และได้รายชื่อ tool | ✅ ต้องเหมือน | `cmd_mcp_add()` `hermes_cli/mcp_config.py:640` |
   | 2 | `Enable all 2 tools? [Y/n/select]:` | ถามว่าจะเปิด tool ไหน | ✅ ต้องเหมือน | `:601` กด Enter = Y |
   | 3 | `✓ Saved 'shop' to ~/./config.yaml (2/2 tools enabled)` | บันทึกแล้ว | ✅ ต้องเหมือน | `:745` |
   | 4 | `Start a new session to use these tools, or run /reload mcp` | gateway ที่รันอยู่ยังไม่เห็น | ✅ ต้องเหมือน | server ถูกเปิดตอนเริ่ม (หัวข้อ 2.3) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `✗ Failed to connect: Connection closed` แล้วถาม `Save config anyway?` = server พังตอนเริ่ม กด Enter (= N) แล้วดูสาเหตุใน `hermes-data\logs\mcp-stderr.log` (เช่นพิมพ์โค้ดผิด, ใช้ `FastMCP` ของรุ่นเก่า, path ผิด) · `Server 'shop' already exists` = เคย add แล้ว ใช้ต่อได้ หรือลบด้วย `docker compose exec hermes hermes mcp remove shop` (ถาม `[Y/n]` กด Enter) แล้ว add ใหม่ · undo: `docker compose exec hermes hermes mcp remove shop`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes mcp add / list / test → shop_server.py (MCP server, process ลูก) → config.yaml mcp_servers:
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes mcp add / list / test** (exec → shim → hermes mcp add): `cmd_mcp_add()` `hermes_cli/mcp_config.py:640`
   - ③ **hermes mcp add / list / test → shop_server.py (MCP server, process ลูก)** (ลองต่อ 1 ครั้ง): ก่อนจดลงสมุด Hermes ลองเปิด server จริงและถามรายชื่อ tool ถ้าเปิดไม่ได้จะถามก่อนว่าจะบันทึกไหม · *เปรียบเทียบ:* โทรลองร้านค้าก่อนจดเบอร์ลงสมุด
   - ④ **hermes mcp add / list / test → config.yaml mcp_servers:** (จดลง config.yaml): เขียน `mcp_servers.shop` (`:745`)
   - ⑤ **config.yaml mcp_servers: → CMD (cmd.exe)** (ผลขึ้นจอ): config.yaml mcp_servers: → CMD (cmd.exe)

#### ขั้นที่ 7: ดูสิ่งที่ถูกจดลง config.yaml 📋

1. **ทำไปเพื่ออะไร:** เห็นรูปแบบข้อมูลของ `mcp_servers:` ที่ Hermes อ่านทุกครั้งที่เริ่ม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get mcp_servers.shop
   ```

   **คำสั่งนี้ทำอะไร:** อ่านค่าของ server shop ที่ Hermes จดไว้ใน config.yaml (อ่านอย่างเดียว)
4. **อธิบาย:** `hermes config get <ชื่อ.ชื่อ>` (บท 34) อ่านค่าย่อยใน config.yaml · ค่านี้อยู่ท้ายไฟล์ `D:\hermes-learn\hermes-data\config.yaml` เปิดดูด้วย VS Code ได้ (ค้นคำว่า `mcp_servers`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6)
   **สรุปผลใน 1 ประโยค:** mcp_servers.shop มี command, args, enabled

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - 4 ค่าที่ Hermes ใช้เปิด server: โปรแกรม, path, เปิดใช้

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   command: python3
   args:
     - /opt/data/mcp-lab/shop_server.py
   enabled: true
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `command: python3` | โปรแกรมที่ Hermes เปิด | ✅ ต้องเหมือน |  |
   | 2 | `- /opt/data/mcp-lab/shop_server.py` | path ฝั่ง container | ✅ ต้องเหมือน | = `hermes-data\mcp-lab\shop_server.py` |
   | 3 | `enabled: true` | เปิดใช้ | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `None` หรือว่าง = ขั้นที่ 6 ไม่ได้บันทึก (กด n ไป) ทำขั้นที่ 6 ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → config.yaml mcp_servers:
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → config.yaml mcp_servers:** (อ่าน mcp_servers.shop): `_load_mcp_config()` `tools/mcp/config.py:742` อ่านหมวดเดียวกันนี้
   - ⑥ **config.yaml mcp_servers: → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 8: ดูรายการ MCP server 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า Hermes รู้จัก server กี่ตัว ใช้ทางไหนคุย และเปิด tool ไหนบ้าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes mcp list
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes แสดงตาราง MCP server ทั้งหมดที่รู้จัก (อ่านอย่างเดียว)
4. **อธิบาย:** แบบเดียวกับขั้นที่ 7 · `Transport` = วิธีคุย (stdio = เปิดเป็นโปรแกรมลูก) · `Tools all` = ไม่ได้กรอง tool · **ไม่ได้ต่อ server** แค่อ่าน config · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6)
   **สรุปผลใน 1 ประโยค:** มี server shop แบบ stdio เปิดใช้อยู่

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - server เดียวชื่อ shop · คุยแบบ stdio ด้วย python3 · รับทุก tool · เปิดใช้

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   
     MCP Servers:
   
     Name             Transport                      Tools        Status
     ──────────────── ────────────────────────────── ──────────── ──────────
     shop             python3 /opt/data/mcp-lab...   all          ✓ enabled
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `shop             python3 /opt/data/mcp-lab...   all          ✓ enabled` | ชื่อ / transport / tools / สถานะ | ✅ ต้องเหมือน | อ่านจาก config ไม่ได้ต่อ server |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ตารางว่าง = ขั้นที่ 6 ไม่ได้บันทึก
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → config.yaml mcp_servers:
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → config.yaml mcp_servers:** (อ่าน mcp_servers): ตาราง name / transport / tools / status
   - ⑥ **config.yaml mcp_servers: → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 9: ทดสอบการต่อ (hermes mcp test) 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า Hermes เปิด server แล้วได้รายชื่อ tool จริง ก่อนให้ Claude ใช้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes mcp test shop
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes เปิด server จริงหนึ่งครั้ง ถามรายชื่อ tool แล้วปิด
4. **อธิบาย:** ต่างจากขั้นที่ 8: คำสั่งนี้**เปิด server จริง** คุย initialize + tools/list แล้วปิด · `Connected (ms)` = เวลาเปิด python + import SDK · โค้ด `cmd_mcp_test()` `hermes_cli/mcp_config.py:866` · เปลี่ยนอะไร: มีบรรทัด `===== starting MCP server 'shop' =====` เพิ่มใน `logs\mcp-stderr.log`
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ตัวเลข ms ต่างได้
   **สรุปผลใน 1 ประโยค:** เปิด server จริงได้ และได้ tool 2 ตัว

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Transport: stdio → python3` = เปิดเป็น process ลูก
   - `Connected (2777ms)` = ใช้เวลาเปิดราว 3 วินาที (ของคุณต่างได้)
   - `Tools discovered: 2` = tool 2 ตัวที่เราเขียน

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   
     Testing 'shop'...
     Transport: stdio → python3
     Auth: none
     ✓ Connected (2777ms)
     ✓ Tools discovered: 2
   
       list_items                           List every item the lab shop sells.
       get_price                            Return the price in baht of one item from the lab shop.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Transport: stdio → python3` | คุยผ่าน stdin/stdout | ✅ ต้องเหมือน |  |
   | 2 | `✓ Connected (2777ms)` | เวลาเปิด | 🔀 ต่างได้ | ตัวเลขต่างได้ |
   | 3 | `✓ Tools discovered: 2` | จำนวน tool | ✅ ต้องเหมือน | `:906` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `✗ Connection closed` = server พัง ดู `hermes-data\logs\mcp-stderr.log`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes mcp add / list / test → shop_server.py (MCP server, process ลูก) → hermes-data\logs\mcp-stderr.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes mcp add / list / test** (hermes mcp test): `hermes_cli/mcp_config.py:866`
   - ③ **hermes mcp add / list / test → shop_server.py (MCP server, process ลูก)** (เปิด + initialize + tools/list): stdio
   - ④ **shop_server.py (MCP server, process ลูก) → hermes-data\logs\mcp-stderr.log** (stderr ของ server ลง log): ทุกครั้งที่ Hermes เปิด server มันเขียนบรรทัดหัวลง mcp-stderr.log แล้วเก็บทุกอย่างที่ server พิมพ์ทาง stderr ไว้ตรงนั้น · *เปรียบเทียบ:* สมุดบ่นของร้านค้า
   - ⑤ **hermes mcp add / list / test → CMD (cmd.exe)** (ผลขึ้นจอ): hermes mcp add / list / test → CMD (cmd.exe)

#### ขั้นที่ 10: สร้างโฟลเดอร์ lab47

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ส่อง MCP client ของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   mkdir lab47
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ว่างชื่อ lab47 ไว้เก็บสคริปต์ของบทนี้
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab47`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab47 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab47`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 11: เขียน mcp.py (ส่อง MCP client ของ Hermes)

1. **ทำไปเพื่ออะไร:** ทำสิ่งที่ gateway ทำตอนเริ่ม (ค้นหา MCP tool) แล้วเรียก tool เองแทน Claude
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code lab47\mcp.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์ mcp.py แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab47\mcp.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. เรียก `discover_mcp_tools()` = อ่าน `mcp_servers:` เปิด shop_server.py แล้วลงทะเบียน tool
   2. ข้อ 1-2: ดูชื่อ tool ที่ได้ และ schema ที่ Claude จะเห็น
   3. ข้อ 3-5: ส่ง tool call 3 ครั้ง: list_items, get_price ของที่มี, get_price ของที่ไม่มี
   4. ไม่เรียก Claude · ไม่แก้ config.yaml

   ```python
   # mcp.py: ส่อง MCP client ของ Hermes โดยไม่ผ่าน Claude (บท 47)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab47\mcp.py
   import json
   import sys

   sys.stdout.reconfigure(line_buffering=True)
   sys.path.insert(0, "/opt/hermes")
   from hermes_cli.env_loader import load_hermes_dotenv

   load_hermes_dotenv()
   from tools.calls import handle_function_call
   from tools.mcp.discovery import discover_mcp_tools
   from tools.registry import registry

   names = discover_mcp_tools()                     # อ่าน mcp_servers: ใน config.yaml → เปิด server → ขอรายชื่อ tool
   shop = sorted(n for n in names if n.startswith("mcp__shop__"))
   print("1 tool จาก server shop:", shop)
   e = registry.get_entry("mcp__shop__get_price")
   if e:
       print("2 toolset:", e.toolset)
       print("    schema:", json.dumps(e.schema, ensure_ascii=False))


   def call(n, name, args):
       raw = handle_function_call(name, args, task_id="lab47")
       print(f"{n} {name} {json.dumps(args)}")
       print("    tool result:", raw[:160])


   call("3", "mcp__shop__list_items", {})
   call("4", "mcp__shop__get_price", {"item": "coffee"})
   call("5", "mcp__shop__get_price", {"item": "pizza"})
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# mcp.py ...` | คอมเมนต์: วิธีรัน | - |
   | 6-10 | `sys.stdout.reconfigure ... load_hermes_dotenv()` | พิมพ์ทันที · ให้ python หาโค้ด Hermes เจอ · โหลด .env + config (บท 43) | - |
   | 11-13 | `from tools.calls ... discover_mcp_tools ... registry` | ทางเรียก tool เดียวกับ agent loop, ตัวค้นหา MCP และสมุด tool | `tools/mcp/discovery.py:619` |
   | 15 | `names = discover_mcp_tools()` | อ่าน `mcp_servers:` → เปิด shop_server.py เป็น process ลูก → ขอรายชื่อ tool → ลงสมุด แล้วคืนชื่อ tool ที่ได้ | สิ่งที่ gateway ทำตอนเริ่ม (`gateway/run_bootstrap.py:800-807`) |
   | 16-17 | `shop = sorted(... startswith("mcp__shop__"))` | ข้อ 1: เลือกเฉพาะ tool ของ server shop | ชื่อ `mcp__<server>__<tool>` `tools/mcp/schema.py:176` |
   | 18-21 | `e = registry.get_entry("mcp__shop__get_price") ...` | ข้อ 2: ดู toolset และ schema ที่ Claude จะเห็น (แปลงจาก inputSchema ของ server) | `_convert_mcp_schema()` `:232` |
   | 24-27 | `def call(n, name, args): handle_function_call(...)` | ส่ง tool call แบบเดียวกับ Claude แล้วพิมพ์ tool result (ตัดที่ 160 ตัวอักษร) | `tools/calls.py:295` → `_make_tool_handler()` `tools/mcp/handlers.py:966` |
   | 30-32 | `call("3"...) call("4"...) call("5"...)` | ข้อ 3-5: เรียก `list_items`, `get_price` ของที่มี และของที่ไม่มี (pizza) | `session.call_tool()` `handlers.py:730` |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab47\mcp.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: `del lab47\mcp.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab47\mcp.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab47\mcp.py** (คุณวางโค้ดแล้ว Save): VS Code → lab47\mcp.py

#### ขั้นที่ 12: รัน mcp.py (ไม่เรียก Claude) 📋

1. **ทำไปเพื่ออะไร:** เห็นชื่อ tool, schema และ tool result ของ MCP tool จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab47\mcp.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน mcp.py ใน container ให้ Hermes ค้นหา tool จาก server แล้วเรียก tool 3 ครั้งแทน Claude
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container (บท 43) · server ถูกเปิดเป็น process ลูกของสคริปต์นี้ และถูกปิดเมื่อสคริปต์จบ · เปลี่ยนอะไร: `logs\mcp-stderr.log` มีบรรทัดเพิ่ม (ขั้นที่ 13)
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่เรียก Claude
   **สรุปผลใน 1 ประโยค:** MCP tool ถูกลงสมุดเป็น mcp__shop__* และเรียกได้เหมือน tool ในตัว แต่ error ของ ValueError ไม่บอกเหตุผล

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ข้อ `1` = tool 6 ตัว: 2 ตัวที่เราเขียน + 4 ตัวช่วยที่ Hermes เพิ่ม (resources/prompts)
   - ข้อ `2` = toolset `mcp-shop` และ schema ที่แปลงจาก type hint `item: str`
   - ข้อ `3`-`4` = tool result แบบ `{"result": ...}` (ตัวเลข/รายการเป็นข้อความ)
   - ข้อ `5` = ของไม่มีขาย ได้ `{"error": ...}` แต่ไม่บอกเหตุผล

   ```text
   1 tool จาก server shop: ['mcp__shop__get_price', 'mcp__shop__get_prompt', 'mcp__shop__list_items', 'mcp__shop__list_prompts', 'mcp__shop__list_resources', 'mcp__shop__read_resource']
   2 toolset: mcp-shop
       schema: {"name": "mcp__shop__get_price", "description": "Return the price in baht of one item from the lab shop.", "parameters": {"properties": {"item": {"title": "Item", "type": "string"}}, "required": ["item"], "type": "object", "title": "get_priceArguments"}}
   3 mcp__shop__list_items {}
       tool result: {"result": "[\"cocoa\", \"coffee\", \"tea\"]"}
   4 mcp__shop__get_price {"item": "coffee"}
       tool result: {"result": "55"}
   5 mcp__shop__get_price {"item": "pizza"}
       tool result: {"error": "Error executing tool get_price"}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `'mcp__shop__get_price', 'mcp__shop__get_prompt', 'mcp__shop__list_items'` | ชื่อ tool แบบ mcp__server__tool | ✅ ต้องเหมือน | `tools/mcp/schema.py:176` |
   | 2 | `2 toolset: mcp-shop` | toolset ของ server | ✅ ต้องเหมือน | `tools/mcp/registration.py:390` |
   | 3 | `"parameters": {"properties": {"item": {"title": "Item", "type": "string"}}, "required": ["item"]` | schema จาก type hint | ✅ ต้องเหมือน | `_convert_mcp_schema()` `:232` |
   | 4 | `tool result: {"result": "[\"cocoa\", \"coffee\", \"tea\"]"}` | list_items | ✅ ต้องเหมือน | `{"result": ...}` |
   | 5 | `tool result: {"result": "55"}` | get_price coffee | ✅ ต้องเหมือน |  |
   | 6 | `tool result: {"error": "Error executing tool get_price"}` | ValueError ถูกซ่อนรายละเอียด | ✅ ต้องเหมือน | ขั้นที่ 13 และ 18 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `1 tool จาก server shop: []` = ไม่เจอ server ตรวจขั้นที่ 7 และ 9 · `ModuleNotFoundError` = ลืมบรรทัด `sys.path.insert` · `the input device is not a TTY` = ลืม `-T`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab47\mcp.py → docker compose (CLI) → python3 ใน container (user hermes) → discover_mcp_tools() → shop_server.py (MCP server, process ลูก) → tool registry (toolset mcp-shop) → MCP handler (_make_tool_handler)
   - ① **CMD (cmd.exe) → lab47\mcp.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab47\mcp.py
   - ② **lab47\mcp.py → docker compose (CLI)** (compose รับ stdin): lab47\mcp.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → discover_mcp_tools()** (discover_mcp_tools()): `tools/mcp/discovery.py:619` → `_load_mcp_config()` `tools/mcp/config.py:742`
   - ⑤ **discover_mcp_tools() → shop_server.py (MCP server, process ลูก)** (เปิด server เป็น process ลูก + initialize + tools/list): Hermes เปิด shop_server.py แบบเดียวกับพิมพ์ python3 แล้วคุยผ่าน stdin/stdout เป็นข้อความ JSON-RPC ถามก่อนว่ามี tool อะไร โดยไม่ส่ง API key ใน .env ให้ server · *เปรียบเทียบ:* ฝ่ายจัดซื้อโทรถามร้านค้าว่ามีอะไรขาย
   - ⑥ **shop_server.py (MCP server, process ลูก) → tool registry (toolset mcp-shop)** (ลงสมุดเป็น mcp__shop__*): ทุก tool ของ server ได้ชื่อใหม่ขึ้นต้นด้วย mcp__shop__ และอยู่ใน toolset mcp-shop และ Hermes เพิ่ม tool ช่วยอีก 4 ตัวสำหรับ resources/prompts เพราะ server บอกว่ามีความสามารถนี้ · *เปรียบเทียบ:* เอาของร้านค้ามาใส่เมนูพร้อมป้ายชื่อร้าน
   - ⑦ **python3 ใน container (user hermes) → MCP handler (_make_tool_handler)** (ข้อ 3-5: tool call): `handle_function_call()` → handler ของ MCP `tools/mcp/handlers.py:966`
   - ⑧ **MCP handler (_make_tool_handler) → shop_server.py (MCP server, process ลูก)** (tools/call): `session.call_tool()` `handlers.py:730`
   - ⑨ **shop_server.py (MCP server, process ลูก) → MCP handler (_make_tool_handler)** (ผลกลับ (isError ถ้าพัง)): `_render_call_tool_result()` `handlers.py:895` แปลงเป็น `{"result": ...}` หรือ `{"error": ...}`
   - ⑩ **MCP handler (_make_tool_handler) → CMD (cmd.exe)** (ผลขึ้นจอ): MCP handler (_make_tool_handler) → CMD (cmd.exe)

#### ขั้นที่ 13: ดูรายละเอียด error ที่ Claude ไม่เห็น 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าข้อความ error จริงของ server ไปอยู่ที่ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   findstr /c:"ValueError" D:\hermes-learn\hermes-data\logs\mcp-stderr.log
   ```

   **คำสั่งนี้ทำอะไร:** ค้นหาบรรทัด ValueError ในไฟล์ log ของ MCP บน D:
4. **อธิบาย:** `findstr /c:"ValueError"` = หาบรรทัดที่มีคำนี้ (`/c:` = ทั้งวลี) ในไฟล์ log ของ MCP บน D: · server ของ SDK รุ่น 2 พิมพ์ traceback ทาง stderr และ Hermes เก็บ stderr ของทุก stdio server ไว้ที่ไฟล์นี้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ตัวอย่างจาก cloud (เวลาของคุณต่างได้ และเวลาใน log เป็นเวลาไทยตาม `HERMES_TIMEZONE`) · บรรทัดอาจมีช่องว่างยาวเพราะ log จัดเป็นกรอบ · ถ้ารันขั้นที่ 12 หลายครั้งจะเห็นหลายบรรทัด
   **สรุปผลใน 1 ประโยค:** รายละเอียดอยู่ใน log ของ server

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - เหตุผลจริง `ValueError: unknown item: pizza` อยู่ใน log ของ server

   ```text
   2026-12-17 13:36:57,331   ValueError: unknown item: pizza
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ValueError: unknown item: pizza` | สาเหตุจริง | ✅ ต้องเหมือน | SDK log traceback ไว้ทาง stderr |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `FINDSTR: Cannot open` = path ผิด หรือยังไม่เคยรัน server เลย
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\logs\mcp-stderr.log
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (findstr): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\logs\mcp-stderr.log** (อ่าน log บน D:): Claude ได้แค่ Error executing tool get_price แต่สาเหตุจริง (ValueError: unknown item: pizza) อยู่ใน log ของ server เท่านั้น · *เปรียบเทียบ:* เรื่องภายในอยู่ในสมุดบ่นของร้านค้า ไม่ได้บอกลูกค้า

#### ขั้นที่ 14: ปิด tool list_items ของ server shop 📋

1. **ทำไปเพื่ออะไร:** เตรียมลองอีกแบบในขั้นที่ 15: ให้ Hermes ไม่รับ tool บางตัวจาก server
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes tools disable shop:list_items
   ```

   **คำสั่งนี้ทำอะไร:** บอก Hermes ให้ไม่รับ tool list_items จาก server shop (จดลง config.yaml)
4. **อธิบาย:** `hermes tools disable <server>:<tool>` = ปิด tool ตัวเดียวของ MCP server (คำอธิบายใน `hermes tools --help`) โค้ด `tools_disable_enable_command()` `hermes_cli/tools_config_mcp.py:248` · เปลี่ยนอะไร: config.yaml ได้ `tools: exclude: [list_items]` ใต้ `mcp_servers.shop` (ดูด้วยขั้นที่ 7 ได้) · server ไม่ได้ถูกแก้
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6)
   **สรุปผลใน 1 ประโยค:** ปิด list_items แล้ว

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - Hermes เขียน `exclude: [list_items]` ลง config.yaml

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   ✓ Disabled: shop:list_items
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `✓ Disabled: shop:list_items` | สำเร็จ | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** undo: ขั้นที่ 16
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes tools disable/enable → config.yaml mcp_servers:
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes tools disable/enable** (hermes tools disable): `hermes_cli/tools_config_mcp.py:248`
   - ③ **hermes tools disable/enable → config.yaml mcp_servers:** (เขียน exclude): hermes tools disable/enable → config.yaml mcp_servers:
   - ④ **config.yaml mcp_servers: → CMD (cmd.exe)** (ผลขึ้นจอ): config.yaml mcp_servers: → CMD (cmd.exe)

#### ขั้นที่ 15: 🔀 ลองอีกแบบ: รัน mcp.py อีกครั้งหลังปิด list_items 📋

> 🤔 **ทายก่อนรัน:** ถ้าตั้ง exclude list_items แล้ว Hermes ยังเห็น list_items ไหม ถ้าส่ง tool call ไปจะเกิดอะไร

1. **ทำไปเพื่ออะไร:** เทียบกับขั้นที่ 12 ว่า tool ที่ถูก exclude หายไปจากไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab47\mcp.py
   ```

   **คำสั่งนี้ทำอะไร:** รันสคริปต์เดิมโดยไม่แก้อะไร แต่ตอนนี้ config.yaml บอกให้ไม่รับ list_items
4. **อธิบาย:** คำสั่งเดียวกับขั้นที่ 12 ทุกตัวอักษร · ต่างแค่ config.yaml ที่ขั้นที่ 14 เขียน · เปลี่ยนอะไร: เหมือนขั้นที่ 12
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่เรียก Claude
   **สรุปผลใน 1 ประโยค:** list_items ไม่ถูกลงสมุด Claude จึงไม่เห็นและเรียกไม่ได้ (Unknown tool) ส่วน tool อื่นใช้ได้เหมือนเดิม

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ข้อ 1 ไม่มี `mcp__shop__list_items` (เหลือ 5 ตัว)
   - ข้อ 3 ได้ `Unknown tool` = ไม่อยู่ในสมุด
   - ข้อ 4-5 เหมือนขั้นที่ 12

   ```text
   1 tool จาก server shop: ['mcp__shop__get_price', 'mcp__shop__get_prompt', 'mcp__shop__list_prompts', 'mcp__shop__list_resources', 'mcp__shop__read_resource']
   2 toolset: mcp-shop
       schema: {"name": "mcp__shop__get_price", "description": "Return the price in baht of one item from the lab shop.", "parameters": {"properties": {"item": {"title": "Item", "type": "string"}}, "required": ["item"], "type": "object", "title": "get_priceArguments"}}
   3 mcp__shop__list_items {}
       tool result: {"error": "Unknown tool: mcp__shop__list_items"}
   4 mcp__shop__get_price {"item": "coffee"}
       tool result: {"result": "55"}
   5 mcp__shop__get_price {"item": "pizza"}
       tool result: {"error": "Error executing tool get_price"}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `'mcp__shop__get_price', 'mcp__shop__get_prompt', 'mcp__shop__list_prompts'` | list_items หายจากรายชื่อ | ✅ ต้องเหมือน | `_make_tool_filter()` `tools/mcp/registration.py:272` |
   | 2 | `{"error": "Unknown tool: mcp__shop__list_items"}` | เรียกไม่ได้ | ✅ ต้องเหมือน | server ยังมี tool นี้ แต่ Hermes ไม่ลงสมุด |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 12 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 12 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | `mcp_servers.shop.tools` | ไม่มี | `exclude: [list_items]` |
   | ข้อ 1 จำนวน tool | 6 ตัว | 5 ตัว (ไม่มี list_items) |
   | ข้อ 3 list_items | `{"result": "[\"cocoa\", ...]"}` | `{"error": "Unknown tool: mcp__shop__list_items"}` |
   | server shop_server.py | ไม่แก้ | ไม่แก้ (ยังมี list_items) |

   **ได้เรียนรู้อะไรจากการเทียบ:** การเลือก tool ของ MCP ทำฝั่ง Hermes ตอนลงสมุด ไม่ต้องแก้ server · ใช้ `tools.include` / `tools.exclude` เพื่อให้ Claude เห็นเฉพาะ tool ที่ต้องใช้ ลดความเสี่ยงและลดขนาด schema ที่ส่งทุกรอบ
   📋 แปะผลนี้
6. **ถ้า error:** ยังเห็น `mcp__shop__list_items` ในข้อ 1 = ขั้นที่ 14 ไม่สำเร็จ ดูด้วยขั้นที่ 7
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab47\mcp.py → docker compose (CLI) → python3 ใน container (user hermes) → discover_mcp_tools() → shop_server.py (MCP server, process ลูก) → tool registry (toolset mcp-shop) → MCP handler (_make_tool_handler)
   - ① **CMD (cmd.exe) → lab47\mcp.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab47\mcp.py
   - ② **lab47\mcp.py → docker compose (CLI)** (compose รับ stdin): lab47\mcp.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → discover_mcp_tools()** (discover_mcp_tools()): `tools/mcp/discovery.py:619` → `_load_mcp_config()` `tools/mcp/config.py:742`
   - ⑤ **discover_mcp_tools() → shop_server.py (MCP server, process ลูก)** (เปิด server เป็น process ลูก + initialize + tools/list): Hermes เปิด shop_server.py แบบเดียวกับพิมพ์ python3 แล้วคุยผ่าน stdin/stdout เป็นข้อความ JSON-RPC ถามก่อนว่ามี tool อะไร โดยไม่ส่ง API key ใน .env ให้ server · *เปรียบเทียบ:* ฝ่ายจัดซื้อโทรถามร้านค้าว่ามีอะไรขาย
   - ⑥ **shop_server.py (MCP server, process ลูก) → tool registry (toolset mcp-shop)** (ลงสมุดเป็น mcp__shop__*): ทุก tool ของ server ได้ชื่อใหม่ขึ้นต้นด้วย mcp__shop__ และอยู่ใน toolset mcp-shop และ Hermes เพิ่ม tool ช่วยอีก 4 ตัวสำหรับ resources/prompts เพราะ server บอกว่ามีความสามารถนี้ · *เปรียบเทียบ:* เอาของร้านค้ามาใส่เมนูพร้อมป้ายชื่อร้าน
   - ⑦ **python3 ใน container (user hermes) → MCP handler (_make_tool_handler)** (ข้อ 3-5: tool call): `handle_function_call()` → handler ของ MCP `tools/mcp/handlers.py:966`
   - ⑧ **MCP handler (_make_tool_handler) → shop_server.py (MCP server, process ลูก)** (tools/call): `session.call_tool()` `handlers.py:730`
   - ⑨ **shop_server.py (MCP server, process ลูก) → MCP handler (_make_tool_handler)** (ผลกลับ (isError ถ้าพัง)): `_render_call_tool_result()` `handlers.py:895` แปลงเป็น `{"result": ...}` หรือ `{"error": ...}`
   - ⑩ **MCP handler (_make_tool_handler) → CMD (cmd.exe)** (ผลขึ้นจอ): MCP handler (_make_tool_handler) → CMD (cmd.exe)

#### ขั้นที่ 16: เปิด tool list_items คืน 📋

1. **ทำไปเพื่ออะไร:** ย้อนขั้นที่ 14 ให้ server กลับมาครบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes tools enable shop:list_items
   ```

   **คำสั่งนี้ทำอะไร:** บอก Hermes ให้รับ tool list_items คืน
4. **อธิบาย:** คู่กับขั้นที่ 14 · เปลี่ยนอะไร: `exclude:` ใน config.yaml กลายเป็นรายการว่าง `[]` (ไม่ได้ลบหมวดทิ้ง)
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6)
   **สรุปผลใน 1 ประโยค:** เปิด list_items คืนแล้ว

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `exclude:` กลายเป็นรายการว่าง

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   ✓ Enabled: shop:list_items
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `✓ Enabled: shop:list_items` | สำเร็จ | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** undo: ขั้นที่ 14
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes tools disable/enable → config.yaml mcp_servers:
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes tools disable/enable** (hermes tools enable): docker compose (CLI) → hermes tools disable/enable
   - ③ **hermes tools disable/enable → config.yaml mcp_servers:** (ล้าง exclude): hermes tools disable/enable → config.yaml mcp_servers:
   - ④ **config.yaml mcp_servers: → CMD (cmd.exe)** (ผลขึ้นจอ): config.yaml mcp_servers: → CMD (cmd.exe)

#### ขั้นที่ 17: แก้ shop_server.py เป็น v2 (ใช้ ToolError)

1. **ทำไปเพื่ออะไร:** ให้ Claude ได้ข้อความ error ที่มีประโยชน์ เมื่อขอของที่ไม่มี
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\mcp-lab\shop_server.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ server เดิมใน VS Code แล้ววางโค้ด v2 ทับ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\mcp-lab\shop_server.py` (v2) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. เหมือน v1 ทุกอย่าง ยกเว้นตอนขอของที่ไม่มี
   2. บรรทัด 3 เพิ่ม: import `ToolError` ของ SDK
   3. บรรทัด 19 เปลี่ยน: โยน `ToolError` พร้อมบอกของที่มีขาย แทน `ValueError`

   ```python
   # shop_server.py: MCP server ตัวเล็กของบท 47 (คุยกับ Hermes ผ่าน stdin/stdout)
   from mcp.server.mcpserver import MCPServer
   from mcp.server.mcpserver.exceptions import ToolError

   mcp = MCPServer("shop")
   PRICES = {"tea": 40, "coffee": 55, "cocoa": 60}


   @mcp.tool()
   def list_items() -> list[str]:
       """List every item the lab shop sells."""
       return sorted(PRICES)


   @mcp.tool()
   def get_price(item: str) -> int:
       """Return the price in baht of one item from the lab shop."""
       if item not in PRICES:
           raise ToolError(f"unknown item: {item}. Try one of: {', '.join(sorted(PRICES))}")
       return PRICES[item]


   if __name__ == "__main__":
       mcp.run()          # ค่าตั้งต้น = stdio: อ่าน JSON-RPC จาก stdin ตอบทาง stdout
   ```

   **ส่วนที่เปลี่ยน:**
   ```diff
     from mcp.server.mcpserver import MCPServer
   + from mcp.server.mcpserver.exceptions import ToolError
     ...
   -         raise ValueError(f"unknown item: {item}")
   +         raise ToolError(f"unknown item: {item}. Try one of: {', '.join(sorted(PRICES))}")
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** v1 โยน `ValueError` = SDK ถือว่า tool **พังแบบไม่คาดคิด** จึงส่งให้ Hermes แค่ `Error executing tool get_price` แล้วเก็บรายละเอียดไว้ใน log (ขั้นที่ 13) · v2 โยน `ToolError` = **ความผิดพลาดที่ตั้งใจบอก** SDK ส่งข้อความเราไปถึง Hermes และ Claude ครบ (คำอธิบายใน docstring ของ `ToolError` ใน SDK `mcp/server/mcpserver/exceptions.py`)

4. **อธิบาย:** เปิดไฟล์เดิม Ctrl+A แล้ววางโค้ดตัวเต็มด้านล่าง แล้ว Ctrl+S · ไม่ต้องสั่ง Hermes ใหม่ เพราะ server ถูกเปิดใหม่ทุกครั้งที่มีคนต่อ (gateway ที่รันอยู่ยังใช้ตัวเก่าจนกว่า restart หรือ `/reload mcp`) · เปลี่ยนอะไร: `shop_server.py` (2 บรรทัด)
5. **ผลที่ควรเห็น:** VS Code เปิดไฟล์เดิม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: วางโค้ด v1 จากขั้นที่ 5 กลับ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-data\mcp-lab\shop_server.py ↔ /opt/data/mcp-lab
   - ① **CMD (cmd.exe) → VS Code** (เปิดไฟล์เดิม): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-data\mcp-lab\shop_server.py ↔ /opt/data/mcp-lab** (วาง v2 แล้ว Save): VS Code → hermes-data\mcp-lab\shop_server.py ↔ /opt/data/mcp-lab

#### ขั้นที่ 18: 🔀 ลองอีกแบบ: รัน mcp.py อีกครั้งกับ server v2 📋

> 🤔 **ทายก่อนรัน:** ถ้า server โยน ToolError แทน ValueError Claude จะเห็นข้อความอะไรเมื่อขอ pizza

1. **ทำไปเพื่ออะไร:** เทียบกับขั้นที่ 12 ว่า Claude ได้ข้อความ error ต่างกันยังไง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab47\mcp.py
   ```

   **คำสั่งนี้ทำอะไร:** รันสคริปต์เดิมโดยไม่แก้อะไร แต่ server ที่ถูกเปิดตอนนี้เป็น v2
4. **อธิบาย:** คำสั่งเดียวกับขั้นที่ 12 · Hermes เปิด shop_server.py ใหม่ทุกครั้งที่สคริปต์เริ่ม จึงได้ v2 ทันที · เปลี่ยนอะไร: เหมือนขั้นที่ 12
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่เรียก Claude
   **สรุปผลใน 1 ประโยค:** v2 ทำให้ tool result ของ pizza มีสาเหตุและของที่มีขาย ส่วนข้อ 1-4 เหมือนเดิม

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ข้อ 1-4 เหมือนขั้นที่ 12
   - ข้อ 5 = `Error executing tool get_price: unknown item: pizza. Try one of: cocoa, coffee, tea`

   ```text
   1 tool จาก server shop: ['mcp__shop__get_price', 'mcp__shop__get_prompt', 'mcp__shop__list_items', 'mcp__shop__list_prompts', 'mcp__shop__list_resources', 'mcp__shop__read_resource']
   2 toolset: mcp-shop
       schema: {"name": "mcp__shop__get_price", "description": "Return the price in baht of one item from the lab shop.", "parameters": {"properties": {"item": {"title": "Item", "type": "string"}}, "required": ["item"], "type": "object", "title": "get_priceArguments"}}
   3 mcp__shop__list_items {}
       tool result: {"result": "[\"cocoa\", \"coffee\", \"tea\"]"}
   4 mcp__shop__get_price {"item": "coffee"}
       tool result: {"result": "55"}
   5 mcp__shop__get_price {"item": "pizza"}
       tool result: {"error": "Error executing tool get_price: unknown item: pizza. Try one of: cocoa, coffee, tea"}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Error executing tool get_price: unknown item: pizza. Try one of: cocoa, coffee, tea` | ข้อความจาก ToolError ถึง Claude ครบ | ✅ ต้องเหมือน | SDK เติม `Error executing tool <ชื่อ>:` ข้างหน้า · Hermes ส่งต่อเป็น `{"error": ...}` (`_render_call_tool_result()` `tools/mcp/handlers.py:908-909`) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 12 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 12 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | server | v1 `raise ValueError(...)` | v2 `raise ToolError(...)` |
   | ข้อ 5 tool result | `{"error": "Error executing tool get_price"}` | `{"error": "Error executing tool get_price: unknown item: pizza. Try one of: cocoa, coffee, tea"}` |
   | รายละเอียดจริง | อยู่แค่ใน `logs\mcp-stderr.log` | ถึง Claude |
   | ข้อ 1-4 | - | เหมือนเดิม |

   **ได้เรียนรู้อะไรจากการเทียบ:** ข้อความ error ของ MCP tool คือสิ่งที่ Claude ใช้ตัดสินใจรอบถัดไป ถ้าเขียน server เอง ให้โยน `ToolError` พร้อมคำแนะนำ (เช่นของที่มี) Claude จะแก้ตัวเองได้ ส่วน error อื่นถูกซ่อนเพื่อไม่ให้รายละเอียดภายในหลุด
   📋 แปะผลนี้
6. **ถ้า error:** ข้อ 5 ยังเป็น `Error executing tool get_price` เฉย ๆ = ยังไม่ได้ Save v2 · `1 tool จาก server shop: []` = v2 พิมพ์ผิด ดู `logs\mcp-stderr.log` ท้ายไฟล์
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab47\mcp.py → docker compose (CLI) → python3 ใน container (user hermes) → discover_mcp_tools() → shop_server.py (MCP server, process ลูก) → tool registry (toolset mcp-shop) → MCP handler (_make_tool_handler)
   - ① **CMD (cmd.exe) → lab47\mcp.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab47\mcp.py
   - ② **lab47\mcp.py → docker compose (CLI)** (compose รับ stdin): lab47\mcp.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → discover_mcp_tools()** (discover_mcp_tools()): `tools/mcp/discovery.py:619` → `_load_mcp_config()` `tools/mcp/config.py:742`
   - ⑤ **discover_mcp_tools() → shop_server.py (MCP server, process ลูก)** (เปิด server เป็น process ลูก + initialize + tools/list): Hermes เปิด shop_server.py แบบเดียวกับพิมพ์ python3 แล้วคุยผ่าน stdin/stdout เป็นข้อความ JSON-RPC ถามก่อนว่ามี tool อะไร โดยไม่ส่ง API key ใน .env ให้ server · *เปรียบเทียบ:* ฝ่ายจัดซื้อโทรถามร้านค้าว่ามีอะไรขาย
   - ⑥ **shop_server.py (MCP server, process ลูก) → tool registry (toolset mcp-shop)** (ลงสมุดเป็น mcp__shop__*): ทุก tool ของ server ได้ชื่อใหม่ขึ้นต้นด้วย mcp__shop__ และอยู่ใน toolset mcp-shop และ Hermes เพิ่ม tool ช่วยอีก 4 ตัวสำหรับ resources/prompts เพราะ server บอกว่ามีความสามารถนี้ · *เปรียบเทียบ:* เอาของร้านค้ามาใส่เมนูพร้อมป้ายชื่อร้าน
   - ⑦ **python3 ใน container (user hermes) → MCP handler (_make_tool_handler)** (ข้อ 3-5: tool call): `handle_function_call()` → handler ของ MCP `tools/mcp/handlers.py:966`
   - ⑧ **MCP handler (_make_tool_handler) → shop_server.py (MCP server, process ลูก)** (tools/call): `session.call_tool()` `handlers.py:730`
   - ⑨ **shop_server.py (MCP server, process ลูก) → MCP handler (_make_tool_handler)** (ผลกลับ (isError ถ้าพัง)): v2 โยน ToolError ข้อความจึงถึง Hermes ครบ ต่างจาก ValueError ที่ SDK ซ่อนไว้ · *เปรียบเทียบ:* ร้านค้าบอกเหตุผลที่ตั้งใจบอกลูกค้า
   - ⑩ **MCP handler (_make_tool_handler) → CMD (cmd.exe)** (ผลขึ้นจอ): MCP handler (_make_tool_handler) → CMD (cmd.exe)

#### ขั้นที่ 19: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```

   **คำสั่งนี้ทำอะไร:** ย้ายหน้าต่าง CMD กลับไปที่ repo บทเรียน เพื่อทำขั้นตอน GitHub
4. **อธิบาย:** เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้ · server shop ยังอยู่ใน config.yaml: gateway จะเปิดมันทุกครั้งที่เริ่ม (ไม่เสียเงิน) ถ้าไม่อยากเก็บไว้ ลบด้วย `docker compose exec hermes hermes mcp remove shop` ที่ hermes-docker
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-anatomy>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ clone (บท 08)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน** · **ลำดับ merge:** PR ของบท 46 → PR นี้ (บท 47)

#### ขั้นที่ 20: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 47 ที่ยังอยู่ใน PR #99
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 99
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `main` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 47 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'main'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 21: เปิดเว็บบทเรียนดูบท 47

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/47-mcp.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 22: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 99` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 23: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 99
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 24: merge บท 47

1. **ทำไปเพื่ออะไร:** รวมบท 47 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 99 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 47 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 47 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#99 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 25: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 47 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 26: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 47 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 47 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #99 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 27: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 28: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #99 ...`
6. **ถ้า error:** ไม่เห็น #99 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 29: ติด tag lesson-47

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-47 --target main --title "Lesson 47" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-47 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-47` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-47
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-47 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-47 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 30: build เว็บและ /v/47/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/47/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/47/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/47/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #97
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 31: ปิดเว็บบทเรียน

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

**(1) MCP คือปลั๊กกลางของระบบหลาย agent:** ถ้าออกแบบห้องที่ Hermes หลายตัวทำงานร่วมกัน ความสามารถร่วม (ค้นเอกสารบริษัท, ระบบ ticket) ควรเป็น MCP server ตัวเดียวที่ทุก agent ต่อ ไม่ต้องเขียน tool ซ้ำในแต่ละ agent · **(2) server แบบ HTTP แยกจาก agent ได้:** stdio ผูก server กับ process ของ Hermes (หนึ่ง agent หนึ่งสำเนา) ส่วน HTTP ให้หลาย agent ใช้ server เดียว แต่ต้องคิดเรื่อง auth · **(3) จำกัด tool ต่อ agent:** ใช้ `tools.include` ให้แต่ละ agent เห็นเฉพาะ tool ตามบทบาท · **(4) ออกแบบข้อความ error ให้ agent:** ใช้ `ToolError` บอกเหตุผลและทางแก้ เพราะ agent อ่านข้อความนั้นแล้วตัดสินใจเอง · **(5) ความเชื่อใจ:** MCP server รันด้วยสิทธิ์ของ Hermes และคำอธิบาย tool ไปถึง model ตรง ๆ ทุก server จึงเป็นส่วนหนึ่งของพื้นที่โจมตี (บท 73 จะต่อเรื่อง A2A)

## 9. Quiz

MCP server แบบ stdio ถูกเปิดเมื่อไหร่
   - ทุกครั้งที่ Claude เรียก tool
   - **ตอน Hermes เริ่ม (gateway / session ใหม่ / /reload mcp) แล้วค้างไว้**
   - ตอนรัน hermes mcp list
   - ไม่ถูกเปิด Hermes อ่านไฟล์ Python เอง
   (`gateway/run_bootstrap.py:800-807` · `discover_mcp_tools()` `tools/mcp/discovery.py:619`)
ทำไม `--args` ในขั้นที่ 6 ใช้ `/opt/data/mcp-lab/shop_server.py`
   - เพราะ Windows ไม่มีไดรฟ์ D:
   - เพราะ MCP บังคับให้ขึ้นต้นด้วย /opt
   - เพราะ Hermes copy ไฟล์ไปเอง
   - **เพราะ python3 ที่เปิด server รันใน container ต้องใช้ path ฝั่ง container**
   (บท 13 · `_stdio_launch()` `tools/mcp/transport.py:127`)
Claude เห็น tool `get_price` ของ server shop ในชื่ออะไร
   - get_price
   - shop.get_price
   - **mcp__shop__get_price**
   - mcp-shop
   (`mcp_prefixed_tool_name()` `tools/mcp/schema.py:176` · ขั้นที่ 12 ข้อ 1)
หลัง `hermes tools disable shop:list_items` เรียก `mcp__shop__list_items` ได้ผลอะไร
   - **Unknown tool เพราะ Hermes ไม่ลงสมุด tool นี้**
   - server ลบ tool ทิ้ง
   - ได้ผลเหมือนเดิม
   - Hermes ถามคนก่อน
   (ขั้นที่ 15 · `_make_tool_filter()` `tools/mcp/registration.py:272`)
ทำไม v1 ได้แค่ `Error executing tool get_price`
   - Hermes ตัดข้อความทิ้ง
   - **SDK ถือว่า ValueError คือ tool พังแบบไม่คาดคิด จึงซ่อนรายละเอียด (อยู่ใน log) ต้องใช้ ToolError ถ้าอยากบอก**
   - pizza เป็นคำต้องห้าม
   - server ไม่ได้รัน
   (ขั้นที่ 13 และ 18 · docstring `ToolError` ใน SDK)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #99
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #99, tag `lesson-47`, `/v/47/` เปิดได้, ปิด issue #97

## 11. คำถามค้าง

- ผ่านบน Windows ทุกกล่องแล้ว (ผู้เรียนแจ้ง 2026-12-17) รวมถึงการกด Enter ที่ prompt ของ `hermes mcp add` ใน CMD และไฟล์ที่ VS Code บันทึกเป็น CRLF ใน hermes-data
- การให้ Claude เรียก MCP tool ในแชตจริงต้องเรียก Claude จึงไม่ได้ลองในบทนี้ (ต้อง restart gateway หรือ `/reload mcp` ก่อน)
- MCP server แบบ HTTP, OAuth และ trust gate (`_trust_gate_check()`) ยังไม่ได้ลอง
- server shop ยังอยู่ใน config.yaml หลังจบบท (gateway เปิดทุกครั้งที่เริ่ม) ลบได้ด้วย `hermes mcp remove shop`

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| MCP (Model Context Protocol) | มาตรฐานเปิดที่ให้โปรแกรมภายนอก (MCP server) บอก agent ว่ามี tool อะไร และรับการเรียก tool ผ่านข้อความ JSON-RPC Hermes เป็นฝั่ง client ต่อได้หลาย server | เหมือนปลั๊กไฟมาตรฐาน เครื่องใช้ยี่ห้อไหนก็เสียบร้านเราได้ |
| MCP server | โปรแกรมที่ให้ tool ผ่าน MCP เช่น `shop_server.py` ในบทนี้ หรือ server ของ GitHub, Notion รันได้ 2 แบบ: stdio (Hermes เปิดเป็น process ลูก) หรือ HTTP (ต่อไปที่ URL) | เหมือนร้านค้าข้างนอกที่ร้านเราสั่งของได้ตามรายการที่เขาประกาศ |
| stdio transport (คุยผ่าน stdin/stdout) | Hermes เปิด MCP server เป็น process ลูก แล้วส่ง JSON-RPC เข้า stdin และอ่านคำตอบจาก stdout ของมัน ข้อความ error ของ server (stderr) ไปอยู่ใน `logs\mcp-stderr.log` | เหมือนคุยกับพนักงานผ่านช่องส่งของ ส่งใบเข้าช่องหนึ่ง รับของจากอีกช่อง |
| `mcp_servers:` ใน config.yaml | หมวดที่บอก Hermes ว่าต่อ MCP server ตัวไหน (`command` + `args` หรือ `url`) และเลือก tool ด้วย `tools.include` / `tools.exclude` `hermes mcp add` และ `hermes tools disable` เขียนหมวดนี้ให้ | เหมือนสมุดรายชื่อร้านค้าที่ร้านเราสั่งของได้ |
| ชื่อ tool `mcp__<server>__<tool>` | Hermes ตั้งชื่อ tool จาก MCP เป็น `mcp__` + ชื่อ server + `__` + ชื่อ tool เช่น `mcp__shop__get_price` และใส่ไว้ใน toolset `mcp-<server>` จะได้ไม่ชนกับ tool ในตัว | เหมือนติดป้ายชื่อร้านค้าไว้หน้าชื่อสินค้า จะได้รู้ว่าสั่งจากร้านไหน |
| `ToolError` กับข้อความ error ที่ Claude เห็น | ใน MCP SDK 2.x ถ้า tool โยน `ToolError` ข้อความจะถึง Claude แต่ถ้าโยน error แบบอื่น (เช่น `ValueError`) Claude เห็นแค่ `Error executing tool <ชื่อ>` เพื่อไม่ให้รายละเอียดภายในหลุด | เหมือนร้านค้าที่บอกเหตุผลเฉพาะเรื่องที่ตั้งใจบอก ส่วนปัญหาภายในบอกแค่ว่าทำไม่ได้ |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [JSON-RPC](31-cli-to-loop.md) (บท 31) · [tool call (tool_use / tool_result)](24-read-logs.md) (บท 24) · [tool schema (การ์ดของ tool)](40-tool-registry.md) (บท 40) · [tool registry / ToolEntry (สมุดรายชื่อ tool)](40-tool-registry.md) (บท 40) · [toolset (กลุ่มของ tool)](41-toolsets.md) (บท 41) · [input_schema (รูป tool ของ Anthropic)](40-tool-registry.md) (บท 40) · [config.yaml](21-first-boot.md) (บท 21)
<!-- glossary:end -->
