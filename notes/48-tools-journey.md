# บท 48: สรุป phase 4: tool 1 ครั้งเดินทางผ่านอะไรบ้าง

- Phase 4: Tools และ security · บทสรุปท้าย phase · anatomy: `tools`, `security`, `agent-loop` · shell: [CMD] (สคริปต์รันใน container ผ่าน `docker compose exec`)
- issue #100 · PR #101 · หน้าเว็บ `site/lessons/48-tools-journey.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-17) กับ image v0.23.6 · **บทนี้ไม่เรียก Claude**
> **ไฟล์ที่สร้างเอง:** `hermes-docker\lab48\journey.py` · **ไม่แก้ config.yaml** · บทสรุปท้าย phase 4 (แบบบท 37)
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** tool 1 ครั้งเดินทางแบบนี้: ตอนเริ่ม Hermes **ลง tool ทุกตัวในสมุด registry** (บท 40) → ทุก turn **เลือกว่าจะให้ Claude เห็นตัวไหน** ตาม toolset และซ่อน tool ที่ไม่ค่อยใช้กับ MCP ไว้หลังสะพาน `tool_search` (บท 41) → Claude ตอบเป็น **tool_use** (บท 42) → `handle_function_call()` **จ่ายงาน**ให้ handler → terminal ผ่าน**ด่าน approval** (บท 45) แล้วรันบน **backend** local หรือ docker (บท 43-44) · browser และ MCP มี**ทางของตัวเอง** (บท 46-47) → ร่องรอยอยู่ใน hermes-data → **tool result เป็น JSON** กลับเข้าแฟ้มให้ Claude อ่านรอบถัดไป

เส้นทางย่อ: สมุด tool → เลือก tool → tool_use → จ่ายงาน → ด่าน → รัน → tool result

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** Claude คือหัวหน้าเชฟที่ไม่ลงมือเอง: ร้านมีสมุดรายชื่อลูกมือ (registry) · วันนี้เปิดเมนูไหนให้หัวหน้าเห็น (toolsets) · หัวหน้าเขียนใบสั่ง (tool_use) · ผู้จัดการส่งใบให้ลูกมือ (dispatch) · ยามดูใบสั่งอันตราย (approval) · ลูกมือทำในครัวไหน (backend) · บางงานส่งไปร้านค้าข้างนอกหรือออกไปตลาด (MCP, browser) · รายงานกลับเป็นกระดาษแผ่นเดียว (tool result)

1. **สถานี 1 · ตอนเริ่ม: ลงสมุด tool:** import ไฟล์ tool ทุกไฟล์ → register() เก็บ schema + handler + check_fn ต่อ tool (บท 40) · *ร้านอาหาร:* สมุดรายชื่อลูกมือของร้าน
2. **สถานี 2 · ทุก turn: เลือก tool ที่ Claude เห็น:** platform_toolsets.cli → toolset ที่เปิด → ผ่าน check_fn → Tool Search ซ่อนตัวที่ไม่ค่อยใช้และ MCP ไว้หลังสะพาน (บท 41) · *ร้านอาหาร:* เลือกหน้าเมนูที่หัวหน้าเชฟเห็นวันนี้
3. **สถานี 3 · Claude ขอใช้ terminal:** Claude ตอบเป็น tool_use · แปลงเป็น tool_calls ของร้าน แล้วเข้า run_tool_round (บท 42) · *ร้านอาหาร:* หัวหน้าเชฟเขียนใบสั่ง
4. **สถานี 4 · จ่ายงาน:** handle_function_call(): ถ้าเป็น tool_call แกะเป็น tool จริงก่อน → registry → handler (บท 42) · *ร้านอาหาร:* ผู้จัดการส่งใบสั่งให้ลูกมือคนที่ใช่
5. **สถานี 5 · ด่าน approval:** terminal_tool เรียกด่านก่อนรันทุกคำสั่ง: hardline, deny, คำสั่งอันตราย, mode (บท 45) · *ร้านอาหาร:* ยามอ่านใบสั่ง ใบไหนอันตรายต้องถามเจ้าของก่อน
6. **สถานี 6 · รันบน backend:** terminal.backend local = รันใน container Hermes (บท 43) · docker = sandbox container ข้าง ๆ ผ่าน docker.sock (บท 44) · *ร้านอาหาร:* ลูกมือทำในครัวหลัก หรือครัวแยกที่ปิดประตู
7. **สถานี 8 · ร่องรอยใน hermes-data:** agent.log จดว่า tool รันเสร็จ · ทุกอย่างอยู่ใน /opt/data = D:\hermes-learn\hermes-data · *ร้านอาหาร:* สมุดบันทึกของร้าน
8. **สถานี 9 · tool result กลับ:** string JSON → ข้อความ role tool → tool_result ของ Anthropic ที่อ้าง tool_use_id เดิม (บท 42) · *ร้านอาหาร:* ลูกมือรายงานกลับเป็นกระดาษแผ่นเดียว
9. **สถานี 3 · รอบ 2: Claude ขอ MCP tool:** tool ของ MCP ซ่อนอยู่ Claude จึงเรียกผ่านสะพาน tool_call (บท 41, 47) · *ร้านอาหาร:* หัวหน้าเชฟเปิดเล่มเมนูเต็ม แล้วสั่งของจากร้านค้าข้างนอก
10. **สถานี 4 · แกะสะพาน:** handle_function_call แกะ tool_call เป็น mcp__shop__get_price แล้วส่งให้ MCP handler · *ร้านอาหาร:* ผู้จัดการอ่านว่าใบนี้ไปร้านค้าไหน
11. **สถานี 7 · ทางพิเศษ: MCP (หรือ browser):** MCP: tools/call ไป server ที่เปิดไว้ (บท 47) · browser_exec: ยามตรวจ URL → Chromium (บท 46) · ทั้งคู่ไม่ผ่านด่าน approval ของคำสั่ง · *ร้านอาหาร:* ส่งใบสั่งไปร้านค้าข้างนอก หรือส่งคนไปตลาด
12. **สถานี 8 · ร่องรอยของทางพิเศษ:** stderr ของ MCP server → logs\mcp-stderr.log · ไฟล์ของ browser → cache\browser-use\workspace\<task> · *ร้านอาหาร:* สมุดบ่นของร้านค้า และลิ้นชักงาน
13. **สถานี 9 · tool result กลับ แล้ว Claude ตอบ:** {"result": "40"} เข้าแฟ้มเป็น tool_result · รอบถัดไป Claude ตอบข้อความ = จบ turn · *ร้านอาหาร:* ของมาถึง หัวหน้าเชฟเสิร์ฟ

### สถานีทีละสถานี

1. **สมุด tool (บท 40)**
   - โปรแกรมทำอะไร: tool 1 ตัว = schema (ชื่อ, คำอธิบาย, parameters) + handler · ลงสมุดด้วย `register()` ตอน import
   - 🍜 ในร้านอาหาร: สมุดรายชื่อลูกมือ
   - เห็นได้ที่: ขั้นที่ 6 ข้อ 1 · โค้ด: `tools/registry.py:778`
   - ของที่ถืออยู่ในมือ:

   ```text
   toolset = terminal · handler = _handle_terminal
   ```
2. **เลือก tool (บท 41)**
   - โปรแกรมทำอะไร: toolset ที่เปิดต่อ platform → tool ที่ผ่าน `check_fn` → Tool Search ซ่อน tool ที่ไม่ค่อยใช้และ **MCP** หลัง `tool_search` / `tool_describe` / `tool_call` (ปิดได้ด้วย `tools.tool_search.enabled: off` แล้วทุกตัวส่งตรง)
   - 🍜 ในร้านอาหาร: หน้าเมนูที่หัวหน้าเห็น
   - เห็นได้ที่: ขั้นที่ 6 ข้อ 2 · ขั้นที่ 8 ข้อ 2 · โค้ด: `tools/toolsets.py:928` · `tools/deferral.py:453`
   - ของที่ถืออยู่ในมือ:

   ```text
   18 tools ไปถึง Claude · มี mcp__shop__get_price ? False
   ```
3. **tool_use (บท 42)**
   - โปรแกรมทำอะไร: Claude ไม่รันเอง ตอบเป็น tool_use · agent loop เลือก `run_tool_round` เมื่อมี tool_calls
   - 🍜 ในร้านอาหาร: ใบสั่งของหัวหน้าเชฟ
   - เห็นได้ที่: ขั้นที่ 6 ข้อ 3-4 · โค้ด: `agent/conversation_loop.py:1800`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"name": "terminal", "arguments": ...}
   ```
4. **จ่ายงาน (บท 42)**
   - โปรแกรมทำอะไร: `handle_function_call()` ตัวเดียวสำหรับทุก tool · แกะสะพาน `tool_call` เป็น tool จริงก่อน hook และ guardrail เห็น
   - 🍜 ในร้านอาหาร: ผู้จัดการส่งใบสั่ง
   - เห็นได้ที่: ขั้นที่ 6 ข้อ 7 · ขั้นที่ 8 ข้อ 4, 7 · โค้ด: `tools/calls.py:295` · `tools/calls.py:333`
   - ของที่ถืออยู่ในมือ:

   ```text
   tool_call → mcp__shop__get_price
   ```
5. **ด่าน approval (บท 45)**
   - โปรแกรมทำอะไร: ทุกคำสั่งของ terminal ผ่าน `check_all_command_guards()`: hardline และ deny ปิดไม่ได้ · cron ไม่มีคนกดอนุญาตจึงบล็อกคำสั่งอันตราย
   - 🍜 ในร้านอาหาร: ยามอ่านใบสั่ง
   - เห็นได้ที่: ขั้นที่ 7 ข้อ 5, 7, 9 · โค้ด: `tools/terminal_tool.py:1671` · `approval/gate.py:1434`
   - ของที่ถืออยู่ในมือ:

   ```text
   approved = False BLOCKED: ...
   ```
6. **backend (บท 43-44)**
   - โปรแกรมทำอะไร: `local` = รันใน container Hermes · `docker` = สร้าง sandbox container ข้าง ๆ ผ่าน docker.sock (คุม Docker ได้ทั้งเครื่อง จึงเสี่ยง)
   - 🍜 ในร้านอาหาร: ครัวหลัก หรือครัวแยก
   - เห็นได้ที่: ขั้นที่ 6 ข้อ 6 · โค้ด: `terminal_backends/local.py:1308` · `terminal_backends/docker.py:640`
   - ของที่ถืออยู่ในมือ:

   ```text
   terminal.backend = local
   ```
7. **browser / MCP (บท 46-47)**
   - โปรแกรมทำอะไร: `browser_exec`: ยามตรวจ URL → Chromium ผ่าน CDP · `mcp__*`: `tools/call` ไป server ที่เปิดไว้ตอนเริ่ม · ไม่ผ่านด่าน approval ของคำสั่ง
   - 🍜 ในร้านอาหาร: ร้านค้าข้างนอก และคนไปตลาด
   - เห็นได้ที่: ขั้นที่ 8 ข้อ 5-7 · โค้ด: `tools/browser_use_cli.py:783` · `tools/mcp/handlers.py:966`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"result": "40"}
   ```
8. **hermes-data**
   - โปรแกรมทำอะไร: `logs\agent.log` · `logs\mcp-stderr.log` · `cache\browser-use\workspace\` · `config.yaml` (toolsets, backend, approvals, mcp_servers)
   - 🍜 ในร้านอาหาร: สมุดบันทึกของร้าน
   - เห็นได้ที่: หัวข้อ 2.3 · โค้ด: `tools/mcp/config.py:26` · `tools/browser_use_cli.py:271`
   - ของที่ถืออยู่ในมือ:

   ```text
   D:\hermes-learn\hermes-data = /opt/data
   ```
9. **tool result (บท 42)**
   - โปรแกรมทำอะไร: string JSON เสมอ (พังก็เป็น JSON มี `error`) → role tool → `tool_result` ที่อ้าง `tool_use_id` เดิม
   - 🍜 ในร้านอาหาร: รายงานกลับแผ่นเดียว
   - เห็นได้ที่: ขั้นที่ 6 ข้อ 8 · โค้ด: `agent/tool_dispatch_helpers.py:436` · `agent/anthropic_message_convert.py:465`
   - ของที่ถืออยู่ในมือ:

   ```text
   role = user · type = tool_result · tool_use_id = toolu_lab48
   ```

## 1. เป้าหมาย: บทนี้จะได้เรียนรู้อะไร

**เรื่องที่จะเข้าใจ**

- เส้นทางของ tool 1 ครั้ง 9 สถานี: สมุด → เลือก tool → tool_use → จ่ายงาน → ด่าน → backend / ทางพิเศษ → hermes-data → tool_result
- บท 40-47 แต่ละบทคือชิ้นไหนของเส้นทาง
- terminal, browser และ MCP เหมือนกันที่ปลายทั้งสองข้าง และต่างกันตรงกลาง (การมองเห็น, ด่าน, ที่ทำงาน, ร่องรอย)
- ความปลอดภัยของ tool อยู่ที่สถานีไหน และทำไม tool ของ MCP ถูกซ่อนหลังสะพาน `tool_search`

**สิ่งที่จะลงมือทำเป็น**

- เขียนสคริปต์เดียวที่เรียกชิ้นส่วนจริงของทุกบทใน phase 4 แล้วอ่านผลทีละสถานี
- ลองอีกแบบ 2 แบบ: คำสั่งอันตรายในงาน cron และ tool จาก MCP server แล้วเทียบกับทางปกติ
- ชี้ไฟล์ร่องรอยของ phase 4 ใน hermes-data ได้

**ผลที่คาดว่าจะได้รับ: ทดลองแล้วจะเห็นอะไร และเอาไปใช้จริงยังไง**

| จากการทดลองในบทนี้ จะเห็นว่า | เอาไปใช้จริงยังไง |
|---|---|
| ขั้น 6: tool call ของ terminal ผ่านครบ 8 ข้อ (สมุด → toolsets → schema → tool call → ด่าน → backend → tool result → tool_result) | เวลา agent ทำอะไรแปลก ๆ กับเครื่อง ไล่ทีละสถานีได้ว่าปัญหาอยู่ที่การมองเห็น (2), ด่าน (5), ที่รัน (6) หรือผล (9) |
| 🔀 ขั้น 7 เทียบขั้น 6: งาน cron ขอ `rm -rf` ข้อ 1-4 เหมือนเดิม แต่ด่านบล็อก tool result เป็น `BLOCKED` และโฟลเดอร์ยังอยู่ | agent อัตโนมัติ (cron, agent คุยกันเอง) ปลอดภัยเพราะด่านรู้บริบท ไม่ใช่เพราะ prompt สั่ง · ผลที่ถูกบล็อกยังเป็น JSON ที่ agent อ่านได้ |
| 🔀 ขั้น 8 เทียบขั้น 6: tool ของ MCP อยู่ toolset `mcp-shop` ซ่อนหลังสะพาน `tool_call` ไม่ผ่านด่านคำสั่ง และได้ `{"result": "40"}` | เพิ่มความสามารถด้วย MCP ได้โดยไม่แก้ Hermes แต่ต้องเลือก tool ที่เปิดเอง และความปลอดภัยต้องอยู่ใน server |

**🔀 การทดลองแบบเทียบ 2 ทางในบทนี้** (ทายก่อนรัน แล้วเทียบกับแบบหลัก): ขั้น 7 เทียบขั้น 6: รัน journey.py แบบงาน cron กับคำสั่งลบ · ขั้น 8 เทียบขั้น 6: รัน journey.py แบบ MCP tool

## 1.1 ความรู้ที่ต้องมีก่อน

บท 40-47 ทั้งหมด (โดยเฉพาะบท 47 ขั้นที่ 5-6 ที่ลงทะเบียน server shop) · บท 37 (สรุป phase 3)


## 2. ภาพรวม phase 4 ก่อนลงมือ
### 2.1 phase 4 ทั้ง 8 บท ให้ชิ้นไหนของเส้นทาง

  <a class="card" href="40-tool-registry.html"><span class="num">บท 40</span> tool registry และ schema<span class="gave">tool 1 ตัว = schema + handler ลงสมุดตอน import</span><span class="sts">สถานี 1</span></a>
  <a class="card" href="41-toolsets.html"><span class="num">บท 41</span> toolsets<span class="gave">เลือก tool ต่อ platform · Tool Search ซ่อน tool ไว้หลังสะพาน</span><span class="sts">สถานี 2</span></a>
  <a class="card" href="42-tool-calls.html"><span class="num">บท 42</span> tool call/result ใน loop<span class="gave">tool_use → handle_function_call → tool_result · ผลเป็น JSON เสมอ</span><span class="sts">สถานี 3, 4, 9</span></a>
  <a class="card" href="43-terminal-local.html"><span class="num">บท 43</span> terminal backend แบบ local<span class="gave">terminal รันใน container Hermes ไม่ใช่บน Windows</span><span class="sts">สถานี 6</span></a>
  <a class="card" href="44-docker-backend.html"><span class="num">บท 44</span> Docker เป็น terminal backend<span class="gave">sandbox container ข้าง ๆ และความเสี่ยงของ docker.sock</span><span class="sts">สถานี 6</span></a>
  <a class="card" href="45-approval.html"><span class="num">บท 45</span> approval และ guardrail<span class="gave">ด่านก่อนรันคำสั่ง: hardline, deny, อันตราย, mode, cron</span><span class="sts">สถานี 5</span></a>
  <a class="card" href="46-browser-tool.html"><span class="num">บท 46</span> browser tool<span class="gave">browser_exec: ยามตรวจ URL → Chromium · โฟลเดอร์งาน</span><span class="sts">สถานี 7, 8</span></a>
  <a class="card" href="47-mcp.html"><span class="num">บท 47</span> MCP<span class="gave">tool จาก server ภายนอก mcp__server__tool · tools/call</span><span class="sts">สถานี 7, 8</span></a>


### 2.2 ปลายเหมือนกัน ตรงกลางต่างกัน

|  | terminal (บท 43-45) | browser_exec (บท 46) | MCP tool (บท 47) |
|---|---|---|---|
| Claude เห็นยังไง | schema ตรง | schema ตรง (ต้องมี toolset terminal ด้วย) | ซ่อนหลังสะพาน `tool_search` เรียกผ่าน `tool_call` |
| ด่านก่อนทำงาน | ด่าน approval ของคำสั่ง | ยามตรวจ URL (metadata ห้ามเสมอ) | trust gate ของ MCP · ไม่มีด่านคำสั่ง |
| ทำงานที่ไหน | backend local (container Hermes) หรือ docker (sandbox) | Chromium ใน container ผ่าน CDP | MCP server (process ลูก หรือ URL) |
| ร่องรอยใน hermes-data | `logs\agent.log` | `cache\browser-use\workspace\` | `logs\mcp-stderr.log` |
| tool result | `{output, exit_code, error}` | `{success, exit_code, output, workspace}` | `{result}` / `{error}` |
ทั้งสามแบบเริ่มที่ tool_use ของ Claude และจบที่ `tool_result` หน้าตาเดียวกัน (`make_tool_result_message()` `agent/tool_dispatch_helpers.py:436`) · ต่างกันแค่ตรงกลาง

### 2.3 ร่องรอยของ phase 4 ในไฟล์บน D:

| ไฟล์บน D: | path ใน container | สถานี | เก็บอะไร | บทที่สอน |
|---|---|---|---|---|
| `hermes-data\config.yaml` | `/opt/data/config.yaml` | 2, 5, 6, 7 | `platform_toolsets`, `tools.tool_search`, `terminal.backend`, `approvals`, `mcp_servers` | บท 41, 43-45, 47 |
| `hermes-data\logs\agent.log` | `/opt/data/logs/agent.log` | 3, 4, 9 | บรรทัด `tool terminal completed` ของแชตจริง | บท 24, 42 |
| `hermes-data\logs\mcp-stderr.log` | `/opt/data/logs/mcp-stderr.log` | 7, 8 | stderr ของ MCP server | บท 47 |
| `hermes-data\cache\browser-use\workspace\` | `/opt/data/cache/browser-use/workspace/` | 7, 8 | โฟลเดอร์งานของ browser ต่อ task | บท 46 |
| `hermes-data\state.db` | `/opt/data/state.db` | 9 | ข้อความ tool call และ tool result ของแต่ละ session | บท 32, 42 |

### 2.4 จำ 3 ข้อนี้ก็พอ
<ol class="keep">
- **Claude แค่ขอ Hermes เป็นคนทำ** Claude เห็น schema แล้วตอบเป็น tool_use · ทุกอย่างที่เกิดกับเครื่อง (รันคำสั่ง, เปิดเว็บ, เรียก server) ทำโดย handler ของ Hermes ผ่าน `handle_function_call()` ตัวเดียว
- **สิ่งที่ Claude เห็นถูกเลือกไว้ก่อน** สมุดมี tool เยอะ แต่แต่ละ turn ส่งไปแค่ toolset ที่เปิด และ tool ที่ไม่ค่อยใช้กับ MCP ถูกซ่อนหลังสะพาน `tool_search` / `tool_call` · คุมได้ที่ config.yaml
- **ความปลอดภัยอยู่ตรงกลางทาง ไม่ได้อยู่ที่ Claude** คำสั่ง terminal ผ่านด่าน approval (ตัดสินจากคำสั่ง + บริบท) และเลือก backend ได้ (local / docker) · browser มียามตรวจ URL · MCP ขึ้นกับ server และการเลือก tool · ผลที่ถูกบล็อกก็กลับเป็น tool result ปกติ
</ol>
**ต่อไป phase 5 (บท 50 ขึ้นไป)** เปิดชั้นข้อมูลที่อยู่ข้ามแชต: sessions และ state.db, memory, skills, cron, hooks และ plugins, profiles


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/48-tools-journey.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b21`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **tool registry (บท 40) → toolsets + Tool Search (บท 41)** (① สมุด → เลือก tool): `register()` `tools/registry.py:778` · `_get_platform_tools()` `tools/toolsets.py:928`
   - ▶ ข้อมูลเข้า:
      ```text
      import
      ```
   - ◀ ข้อมูลออก:
      ```text
      18 tools
      ```
2. **toolsets + Tool Search (บท 41) → agent loop (บท 42)** (② schema ไปกับคำขอ → Claude ตอบ tool_use): `convert_tools_to_anthropic()` `agent/anthropic_message_convert.py:144` · Tool Search `assemble_tool_defs()` `tools/deferral.py:647`
   - ▶ ข้อมูลเข้า:
      ```text
      schema
      ```
   - ◀ ข้อมูลออก:
      ```text
      tool_use
      ```
3. **agent loop (บท 42) → handle_function_call()** (③ จ่ายงาน): `run_tool_round` `agent/conversation_loop.py:1800` → `handle_function_call()` `tools/calls.py:295`
   - ▶ ข้อมูลเข้า:
      ```text
      tool call
      ```
   - ◀ ข้อมูลออก:
      ```text
      handler
      ```
4. **handle_function_call() → ด่าน approval (บท 45)** (④ ด่าน approval): `tools/terminal_tool.py:1671` → `approval/gate.py:1434`
   - ▶ ข้อมูลเข้า:
      ```text
      command
      ```
   - ◀ ข้อมูลออก:
      ```text
      verdict
      ```
5. **ด่าน approval (บท 45) → terminal backend local (บท 43)** (⑤ รันบน backend): `terminal.backend` ใน config.yaml · local `terminal_backends/local.py:1308` · docker `terminal_backends/docker.py:640`
   - ▶ ข้อมูลเข้า:
      ```text
      command
      ```
   - ◀ ข้อมูลออก:
      ```text
      output
      ```
6. **handle_function_call() → MCP server shop (บท 47)** (⑥ ทางพิเศษ: MCP / browser): `tools/mcp/handlers.py:966` · `tools/browser_use_cli.py:783`
   - ▶ ข้อมูลเข้า:
      ```text
      tool call
      ```
   - ◀ ข้อมูลออก:
      ```text
      result
      ```
7. **terminal backend local (บท 43) → config.yaml** (⑦ ร่องรอยใน hermes-data): logs\agent.log · logs\mcp-stderr.log · cache\browser-use\
   - ▶ ข้อมูลเข้า:
      ```text
      log
      ```
   - ◀ ข้อมูลออก:
      ```text
      ไฟล์
      ```
8. **handle_function_call() → agent loop (บท 42)** (⑧ tool_result กลับ): `agent/tool_dispatch_helpers.py:436` → `agent/anthropic_message_convert.py:465`
   - ▶ ข้อมูลเข้า:
      ```text
      JSON
      ```
   - ◀ ข้อมูลออก:
      ```text
      tool_result
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| tool call (รูปของร้าน) | `{id, type: function, function: {name, arguments}}` | `arguments` เป็น string JSON | agent loop แปลงจาก tool_use (บท 42) | `handle_function_call()` | - | - |
| tool call ผ่านสะพาน | `tool_call {calls: [{name, arguments}]}` | ห่อชื่อ tool ที่ถูกซ่อน (MCP, tool ใน defer) | Claude | `tools/calls.py:333` แกะเป็น tool จริง | - | - |
| ToolEntry | `name, toolset, schema, handler, check_fn` | หนึ่งแถวในสมุด | `register()` `tools/registry.py:778` | registry | - | - |
| verdict ของด่าน | `{approved, message, ...}` | ผลของด่าน approval | `check_all_command_guards()` `approval/gate.py:1434` | terminal_tool | - | - |
| tool result | string JSON (terminal `{output, exit_code, error}` · MCP `{result}`/`{error}` · browser `{success, ...}`) | ผลที่ Claude อ่าน | handler ของแต่ละ tool | `make_tool_result_message()` | - | - |
| tool_result (รูปของ Anthropic) | `{type: tool_result, tool_use_id, content}` ใน role user | ส่งกลับไปหา Claude | `_convert_tool_message_to_result()` `agent/anthropic_message_convert.py:465` | Claude | `/opt/data/state.db` (รูปของร้าน) | `hermes-data\state.db` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `tools/registry.py:778` · `tools/toolsets.py:928` · `tools/schemas.py:102` · `tools/deferral.py:453`, `:647`
- `agent/conversation_loop.py:1800` · `tools/calls.py:295`, `:333` · `agent/tool_dispatch_helpers.py:436` · `agent/anthropic_message_convert.py:144`, `:465`
- `tools/terminal_tool.py:1671` · `approval/gate.py:1434` · `terminal_backends/local.py:1308` · `terminal_backends/docker.py:640`
- `tools/browser_use_cli.py:783` · `tools/mcp/handlers.py:966`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · กล่อง 1-8 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `lab48\journey.py` · **ไม่เรียก Claude** · ไม่แก้ config.yaml · ขั้นที่ 8 ใช้ server shop ของบท 47

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** กล่อง 2-8 ทำกับ Hermes ตัวจริงที่โฟลเดอร์นี้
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

1. **ทำไปเพื่ออะไร:** ให้ภาษาไทยในผลของสคริปต์แสดงถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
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
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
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

#### ขั้นที่ 4: สร้างโฟลเดอร์ lab48

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab48
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ว่างชื่อ lab48 ไว้เก็บสคริปต์ของบทนี้
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab48`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab48 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab48`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 5: เขียน journey.py (ตาม tool 1 ครั้งทุกสถานี)

1. **ทำไปเพื่ออะไร:** รวมชิ้นส่วนที่เรียนในบท 40-47 ไว้ในสคริปต์เดียว แล้วพิมพ์ผลของทุกสถานีตามลำดับ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab48\journey.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์ journey.py แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab48\journey.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ไม่มีโค้ดใหม่ของ Hermes: ทุกบรรทัดเรียกฟังก์ชันจริงที่เคยใช้ในบท 40-47
   2. ทำตัวเป็น Claude: ส่ง tool call 1 ครั้ง แล้วพิมพ์ผลของสถานี 1-8 ตามลำดับที่ Hermes ทำจริง
   3. แบบปกติใช้ terminal กับ `date -u` · คำท้าย `cron` ใช้คำสั่งลบในงาน cron · คำท้าย `mcp` ใช้ tool ของ server shop (บท 47)
   4. ไม่เรียก Claude · ไม่แก้ config.yaml · คำสั่งลบเล็งแค่ `/tmp/lab48` ใน container และถูกบล็อก

   ```python
   # journey.py: ตาม tool call 1 ครั้งผ่านทุกสถานีของ phase 4 โดยไม่เรียก Claude (บท 48)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab48\journey.py
   # ลองอีกแบบ: ... python3 - cron < lab48\journey.py   หรือ   ... python3 - mcp < lab48\journey.py
   import json
   import os
   import sys

   sys.stdout.reconfigure(line_buffering=True)
   MODE = sys.argv[1] if len(sys.argv) > 1 else "date"
   sys.path.insert(0, "/opt/hermes")
   from hermes_cli.env_loader import load_hermes_dotenv

   load_hermes_dotenv()
   from agent.anthropic_message_convert import convert_messages_to_anthropic, convert_tools_to_anthropic
   from agent.tool_dispatch_helpers import make_tool_result_message
   from approval.gate import check_all_command_guards
   from hermes_cli.config import load_config
   from tools.calls import handle_function_call
   from tools.registry import registry
   from tools.schemas import get_tool_definitions
   from tools.toolsets import _get_platform_tools, resolve_toolset

   if MODE == "mcp":                                    # ทางของ MCP (บท 47): server shop ที่ลงทะเบียนไว้
       from tools.mcp.discovery import discover_mcp_tools
       if "mcp__shop__get_price" not in discover_mcp_tools():
           sys.exit("ไม่เจอ server shop: ทำบท 47 ขั้นที่ 5-6 ก่อน (hermes mcp add shop ...)")
       NAME, ARGS = "mcp__shop__get_price", {"item": "tea"}
       WIRE, WARGS = "tool_call", {"calls": [{"name": NAME, "arguments": ARGS}]}   # ซ่อนหลังสะพาน (บท 41)
   else:                                                # ทางของ terminal (บท 43, 45)
       NAME, ARGS = "terminal", {"command": "rm -rf /tmp/lab48" if MODE == "cron" else "date -u"}
       WIRE, WARGS = NAME, ARGS                         # tool หลัก ส่ง schema ตรง ๆ
   if MODE == "cron":
       os.makedirs("/tmp/lab48", exist_ok=True)         # ของที่คำสั่งอยากลบ ดูท้ายสคริปต์ว่ายังอยู่ไหม
       os.environ["HERMES_CRON_SESSION"] = "1"          # ทำเหมือนงาน cron: ไม่มีคนคอยกดอนุญาต

   print("mode =", MODE, "· tool =", NAME)
   e = registry.get_entry(NAME)
   print("1 สมุด registry  :", "toolset =", e.toolset, "· handler =", e.handler.__name__)

   cfg = load_config()
   enabled = sorted(_get_platform_tools(cfg, "cli"))
   defs = get_tool_definitions(enabled_toolsets=enabled, quiet_mode=True)
   sent = {d["function"]["name"] for d in defs}
   via = [t for t in enabled if NAME in resolve_toolset(t)]
   print("2 toolsets (cli) :", len(enabled), "toolsets · เปิดผ่าน", via,
         "·", len(sent), "tools ไปถึง Claude · มี", NAME, "?", NAME in sent, "· ใช้ชื่อ", WIRE)

   d = next(x for x in defs if x["function"]["name"] == WIRE)
   a = convert_tools_to_anthropic([d])[0]
   print("3 schema ที่ Claude เห็น:", a["name"], "· keys =", sorted(a), "· required =", a["input_schema"].get("required"))

   call = {"id": "toolu_lab48", "type": "function", "function": {"name": WIRE, "arguments": json.dumps(WARGS)}}
   print("4 tool call      :", json.dumps(call["function"], ensure_ascii=False))

   if NAME == "terminal":
       v = check_all_command_guards(ARGS["command"], "local")
       print("5 ด่าน approval   :", "approved =", v["approved"], (v.get("message") or "").split(". ")[0])
       print("6 backend        :", "terminal.backend =", cfg["terminal"]["backend"], "· TERMINAL_ENV =", os.environ.get("TERMINAL_ENV"))
   else:
       print("5 ด่าน approval   : ไม่ผ่าน (ด่านตรวจคำสั่งอยู่ใน terminal tool)")
       s = cfg["mcp_servers"]["shop"]
       print("6 backend        : MCP server =", s["command"], " ".join(s["args"]))

   raw = handle_function_call(WIRE, WARGS, task_id="lab48", tool_call_id=call["id"], enabled_toolsets=enabled)
   print("7 tool result    :", raw[:150])

   msgs = [{"role": "user", "content": "go"}, {"role": "assistant", "content": "", "tool_calls": [call]},
           make_tool_result_message(WIRE, raw, call["id"])]
   _, wire = convert_messages_to_anthropic(msgs)
   block = wire[-1]["content"][0]
   print("8 กลับไปหา Claude:", "role =", wire[-1]["role"], "· type =", block["type"], "· tool_use_id =", block["tool_use_id"])
   if MODE == "cron":
       print("9 /tmp/lab48 ยังอยู่ไหม:", os.path.exists("/tmp/lab48"))
       os.rmdir("/tmp/lab48")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# journey.py ...` | คอมเมนต์: วิธีรัน และลองอีกแบบ 2 แบบ (`cron`, `mcp`) | - |
   | 8-13 | `MODE = sys.argv[1] ... load_hermes_dotenv()` | รับคำท้ายคำสั่ง (ไม่ใส่ = `date`) · ให้ python หาโค้ด Hermes เจอ แล้วโหลด .env + config (บท 43) | - |
   | 14-21 | `from agent... from approval... from tools...` | หยิบชิ้นส่วนจริงของ Hermes ที่เรียนใน phase 4 มาครบในไฟล์เดียว: ตัวแปลง (บท 42), ด่าน (บท 45), registry (บท 40), toolsets (บท 41), ตัวจ่ายงาน (บท 42) | - |
   | 23-28 | `if MODE == "mcp": discover_mcp_tools() ... WIRE = "tool_call"` | 🔀 แบบ mcp: เปิด server shop (บท 47) แล้วใช้ tool `mcp__shop__get_price` · ชื่อที่ Claude ส่งจริงคือสะพาน `tool_call` เพราะ tool ของ MCP ถูกซ่อน | `is_deferrable_tool_name()` `tools/deferral.py:453` |
   | 29-31 | `NAME, ARGS = "terminal", {"command": ...}` | แบบปกติ: terminal กับ `date -u` · 🔀 แบบ cron: `rm -rf /tmp/lab48` (โฟลเดอร์ทดลองใน /tmp ของ container) | - |
   | 32-34 | `os.environ["HERMES_CRON_SESSION"] = "1"` | 🔀 แบบ cron: ทำเหมือนงาน cron ที่ไม่มีคนกดอนุญาต (บท 45) | `approval/gate.py:1434` |
   | 36-38 | `registry.get_entry(NAME)` | ข้อ 1: tool อยู่ในสมุดหรือไม่ อยู่ toolset ไหน handler ชื่ออะไร | `register()` `tools/registry.py:778` |
   | 40-46 | `_get_platform_tools ... get_tool_definitions ... resolve_toolset` | ข้อ 2: toolset ที่เปิดบน cli · tool นี้เปิดผ่าน toolset ไหน · ส่ง schema ตรงไปถึง Claude ไหม หรือต้องเรียกผ่านสะพาน | `_get_platform_tools()` `tools/toolsets.py:928` · `get_tool_definitions()` `tools/schemas.py:102` |
   | 48-50 | `convert_tools_to_anthropic([d])` | ข้อ 3: schema หน้าตาแบบที่ Anthropic รับ (`name`, `description`, `input_schema`) | `agent/anthropic_message_convert.py:144` |
   | 52-53 | `call = {"id": "toolu_lab48", ... }` | ข้อ 4: tool call แบบที่ Claude ส่งมา (หลังแปลงเป็นรูปของร้าน บท 42) | - |
   | 55-62 | `check_all_command_guards(...) · cfg["terminal"]["backend"]` | ข้อ 5-6: ถามด่าน approval ล่วงหน้า (ไม่รัน) และดูว่า terminal จะรันที่ไหน · แบบ mcp: ไม่มีด่านนี้ และ "backend" คือ server ที่เปิดไว้ | `tools/terminal_tool.py:1671` เรียกด่านเดียวกันนี้ก่อนรันจริง |
   | 64-65 | `handle_function_call(WIRE, WARGS, ...)` | ข้อ 7: จ่ายงานจริงทางเดียวกับ agent loop แล้วพิมพ์ tool result | `tools/calls.py:295` · แกะสะพาน `:333` |
   | 67-71 | `make_tool_result_message ... convert_messages_to_anthropic` | ข้อ 8: ห่อผลเป็นข้อความ role tool แล้วแปลงเป็น `tool_result` ที่จะส่งกลับไปหา Claude | `agent/tool_dispatch_helpers.py:436` · `agent/anthropic_message_convert.py:465` |
   | 72-74 | `if MODE == "cron": ... os.path.exists("/tmp/lab48")` | 🔀 แบบ cron ข้อ 9: โฟลเดอร์ที่คำสั่งอยากลบยังอยู่ไหม แล้วเก็บกวาด | - |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab48\journey.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab48\journey.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab48\journey.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab48\journey.py** (คุณวางโค้ดแล้ว Save): VS Code → lab48\journey.py

#### ขั้นที่ 6: รัน journey.py (ไม่เรียก Claude) 📋

1. **ทำไปเพื่ออะไร:** เห็น tool call 1 ครั้งผ่านครบ 8 สถานีของ phase 4 ด้วยผลจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab48\journey.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน journey.py ใน container ให้ส่ง tool call terminal 1 ครั้งแทน Claude แล้วพิมพ์ผลทีละสถานี
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container (บท 43) · `-u hermes` = รันเป็น user hermes · ไม่ใส่คำท้าย = แบบปกติ (`date -u`) · เปลี่ยนอะไร: ไม่เปลี่ยนไฟล์ใน hermes-data
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่เรียก Claude · เวลาในข้อ 7 เป็นเวลาที่คุณรัน · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** terminal อยู่ในสมุด ถูกส่ง schema ตรงไปถึง Claude ผ่านด่าน approval แล้วรันใน container ได้เวลาจริงกลับไปเป็น tool_result

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ข้อ `1`-`3` = ก่อน Claude เห็น: อยู่ในสมุด → เปิดผ่าน toolset `terminal` → schema ที่ Claude อ่าน
   - ข้อ `4` = tool call ที่ Claude ส่ง (ชื่อ + arguments เป็น string JSON)
   - ข้อ `5`-`6` = ก่อนรัน: ด่านอนุญาต และรันที่ backend `local` = ใน container Hermes
   - ข้อ `7`-`8` = หลังรัน: tool result เป็น JSON แล้วกลายเป็น `tool_result` ที่อ้าง id เดิม

   ```text
   mode = date · tool = terminal
   1 สมุด registry  : toolset = terminal · handler = _handle_terminal
   2 toolsets (cli) : 18 toolsets · เปิดผ่าน ['terminal'] · 18 tools ไปถึง Claude · มี terminal ? True · ใช้ชื่อ terminal
   3 schema ที่ Claude เห็น: terminal · keys = ['description', 'input_schema', 'name'] · required = ['command']
   4 tool call      : {"name": "terminal", "arguments": "{\"command\": \"date -u\"}"}
   5 ด่าน approval   : approved = True
   6 backend        : terminal.backend = local · TERMINAL_ENV = local
   7 tool result    : {"output": "Thu Dec 17 08:03:07 UTC 2026", "exit_code": 0, "error": null}
   8 กลับไปหา Claude: role = user · type = tool_result · tool_use_id = toolu_lab48
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `toolset = terminal · handler = _handle_terminal` | อยู่ในสมุด | ✅ ต้องเหมือน | `register()` `tools/registry.py:778` (บท 40) |
   | 2 | `18 toolsets · เปิดผ่าน ['terminal'] · 18 tools ไปถึง Claude · มี terminal ? True` | toolset ที่เปิดและ tool ที่ส่งจริง | ≈ ใกล้เคียง | บท 41 · จำนวนขึ้นกับ config ของคุณ (เช่นมี server shop ไหม) |
   | 3 | `keys = ['description', 'input_schema', 'name'] · required = ['command']` | schema รูปของ Anthropic | ✅ ต้องเหมือน | `convert_tools_to_anthropic()` `agent/anthropic_message_convert.py:144` |
   | 4 | `{"name": "terminal", "arguments": "{\"command\": \"date -u\"}"}` | tool call | ✅ ต้องเหมือน | arguments เป็น string JSON (บท 42) |
   | 5 | `approved = True` | ด่านอนุญาต | ✅ ต้องเหมือน | `date -u` ไม่เข้าข่ายอันตราย (บท 45) |
   | 6 | `terminal.backend = local · TERMINAL_ENV = local` | รันใน container Hermes | ✅ ต้องเหมือน | สะพาน `terminal.*` → env (บท 43) |
   | 7 | `{"output": "Thu Dec 17 08:03:07 UTC 2026", "exit_code": 0, "error": null}` | tool result | ≈ ใกล้เคียง | เวลาของคุณต่าง |
   | 8 | `role = user · type = tool_result · tool_use_id = toolu_lab48` | สิ่งที่กลับไปหา Claude | ✅ ต้องเหมือน | บท 32, 42 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `ModuleNotFoundError` = ลืมบรรทัด `sys.path.insert` · `the input device is not a TTY` = ลืม `-T` · ข้อ 2 ได้ `17 toolsets` = ไม่มี server shop ใน config.yaml (ลบไปหลังบท 47) ไม่เป็นไร แบบปกติยังใช้ได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab48\journey.py → docker compose (CLI) → python3 ใน container (user hermes) → tool registry (บท 40) → toolsets + Tool Search (บท 41) → agent loop (บท 42) → handle_function_call() → ด่าน approval (บท 45) → terminal backend local (บท 43)
   - ① **CMD (cmd.exe) → lab48\journey.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab48\journey.py
   - ② **lab48\journey.py → docker compose (CLI)** (compose รับ stdin): lab48\journey.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → tool registry (บท 40)** (① หาในสมุด): `registry.get_entry()` · ลงสมุดตอน import (`register()` `tools/registry.py:778`)
   - ⑤ **tool registry (บท 40) → toolsets + Tool Search (บท 41)** (② เลือก tool ที่ Claude เห็น): `_get_platform_tools()` `tools/toolsets.py:928` → `get_tool_definitions()` `tools/schemas.py:102` → Tool Search `assemble_tool_defs()` `tools/deferral.py:647`
   - ⑥ **toolsets + Tool Search (บท 41) → agent loop (บท 42)** (③ tool call เข้า agent loop): Claude ตอบ tool_use → `run_tool_round` (`agent/conversation_loop.py:1800`)
   - ⑦ **agent loop (บท 42) → handle_function_call()** (④ จ่ายงาน): `handle_function_call()` `tools/calls.py:295`
   - ⑧ **handle_function_call() → ด่าน approval (บท 45)** (⑤ ด่าน approval): `_run_approval_guards()` `tools/terminal_tool.py:1671` → `check_all_command_guards()` `approval/gate.py:1434`
   - ⑨ **ด่าน approval (บท 45) → terminal backend local (บท 43)** (⑥ รันบน backend local): `LocalEnvironment` `terminal_backends/local.py:1308` (บท 43)
   - ⑩ **terminal backend local (บท 43) → handle_function_call()** (⑦ ผลกลับ): terminal backend local (บท 43) → handle_function_call()
   - ⑪ **handle_function_call() → agent loop (บท 42)** (⑧ tool_result กลับเข้าแฟ้ม): `make_tool_result_message()` `agent/tool_dispatch_helpers.py:436` → `_convert_tool_message_to_result()` `agent/anthropic_message_convert.py:465`
   - ⑫ **agent loop (บท 42) → CMD (cmd.exe)** (ผลขึ้นจอ): agent loop (บท 42) → CMD (cmd.exe)

#### ขั้นที่ 7: 🔀 ลองอีกแบบ: รัน journey.py แบบงาน cron กับคำสั่งลบ 📋

> 🤔 **ทายก่อนรัน:** ถ้าเป็นงาน cron (ไม่มีคนเฝ้า) แล้ว Claude ขอ rm -rf กับโฟลเดอร์ใน /tmp ข้อไหนจะเปลี่ยน และโฟลเดอร์จะถูกลบไหม

1. **ทำไปเพื่ออะไร:** เทียบกับขั้นที่ 6 ว่าคำสั่งอันตรายในงานที่ไม่มีคนเฝ้าหยุดที่สถานีไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - cron < lab48\journey.py
   ```

   **คำสั่งนี้ทำอะไร:** รันสคริปต์เดิม แต่ใส่คำว่า cron ต่อท้าย ให้ส่งคำสั่งลบโฟลเดอร์ทดลองแบบงาน cron
4. **อธิบาย:** ต่างจากขั้นที่ 6 แค่คำว่า `cron` หลัง `python3 -` (ไปอยู่ใน `sys.argv[1]`) · สคริปต์ตั้ง `HERMES_CRON_SESSION=1` เฉพาะใน python ตัวนี้ และสร้าง `/tmp/lab48` ใน container ไว้ให้คำสั่งเล็ง · เปลี่ยนอะไร: ไม่เปลี่ยนไฟล์ใน hermes-data
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่เรียก Claude · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ข้อ 1-4 เหมือนขั้นที่ 6 ทุกอย่าง แต่ด่าน approval บล็อก คำสั่งไม่ถึง backend และ Claude ได้ข้อความ BLOCKED เป็น tool result

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ข้อ 1-4 เหมือนขั้นที่ 6 (Claude ขอ terminal เหมือนเดิม)
   - ข้อ 5 = ด่านบล็อก เพราะงาน cron ไม่มีคนกดอนุญาต
   - ข้อ 7 = tool result ที่ Claude ได้: `exit_code: -1` และ `error` บอกเหตุผล
   - ข้อ 9 = โฟลเดอร์ยังอยู่ ไม่ถูกลบ

   ```text
   mode = cron · tool = terminal
   1 สมุด registry  : toolset = terminal · handler = _handle_terminal
   2 toolsets (cli) : 18 toolsets · เปิดผ่าน ['terminal'] · 18 tools ไปถึง Claude · มี terminal ? True · ใช้ชื่อ terminal
   3 schema ที่ Claude เห็น: terminal · keys = ['description', 'input_schema', 'name'] · required = ['command']
   4 tool call      : {"name": "terminal", "arguments": "{\"command\": \"rm -rf /tmp/lab48\"}"}
   5 ด่าน approval   : approved = False BLOCKED: Command flagged as dangerous (delete in root path) but cron jobs run without a user present to approve it
   6 backend        : terminal.backend = local · TERMINAL_ENV = local
   7 tool result    : {"output": "", "exit_code": -1, "error": "BLOCKED: Command flagged as dangerous (delete in root path) but cron jobs run without a user present to appr
   8 กลับไปหา Claude: role = user · type = tool_result · tool_use_id = toolu_lab48
   9 /tmp/lab48 ยังอยู่ไหม: True
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `approved = False BLOCKED: Command flagged as dangerous (delete in root path) but cron jobs run without a user present to approve it` | ด่านบล็อก | ✅ ต้องเหมือน | `check_all_command_guards()` `approval/gate.py:1434` (บท 45) |
   | 2 | `"exit_code": -1, "error": "BLOCKED: Command flagged as dangerous` | tool result เมื่อโดนบล็อก | ✅ ต้องเหมือน | ยังเป็น JSON ตามปกติ Claude อ่านแล้วหาทางอื่น |
   | 3 | `9 /tmp/lab48 ยังอยู่ไหม: True` | ไม่ได้รันจริง | ✅ ต้องเหมือน | บล็อกก่อนถึง backend |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 6 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 6 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | คำสั่ง | `date -u` | `rm -rf /tmp/lab48` + `HERMES_CRON_SESSION=1` |
   | ข้อ 1-4 (ก่อนถึงด่าน) | terminal · 18 tools · schema · tool call | เหมือนเดิมทุกอย่าง |
   | ข้อ 5 ด่าน approval | `approved = True` | `approved = False BLOCKED ...` |
   | ข้อ 7 tool result | `exit_code 0` + เวลา | `exit_code -1` + `error` บอกเหตุผล |
   | ของจริงในเครื่อง | - | `/tmp/lab48` ยังอยู่ |

   **ได้เรียนรู้อะไรจากการเทียบ:** ความปลอดภัยของ tool ไม่ได้อยู่ที่ Claude แต่อยู่ที่ด่านในสถานี 5 ซึ่งตัดสินจาก**คำสั่ง + บริบท** (มีคนเฝ้าไหม, backend อะไร) · ผลที่ถูกบล็อกยังเป็น tool result ปกติ Claude จึงรู้ตัวและหาทางอื่นได้
   📋 แปะผลนี้
6. **ถ้า error:** ข้อ 5 ได้ `approved = True` = config.yaml ของคุณตั้ง `approvals.cron_mode: approve` ไว้ (บท 45) ดูด้วย `docker compose exec hermes hermes config get approvals`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab48\journey.py → docker compose (CLI) → python3 ใน container (user hermes) → tool registry (บท 40) → toolsets + Tool Search (บท 41) → agent loop (บท 42) → handle_function_call() → ด่าน approval (บท 45)
   - ① **CMD (cmd.exe) → lab48\journey.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab48\journey.py
   - ② **lab48\journey.py → docker compose (CLI)** (compose รับ stdin): lab48\journey.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → tool registry (บท 40)** (① หาในสมุด): `registry.get_entry()` · ลงสมุดตอน import (`register()` `tools/registry.py:778`)
   - ⑤ **tool registry (บท 40) → toolsets + Tool Search (บท 41)** (② เลือก tool ที่ Claude เห็น): `_get_platform_tools()` `tools/toolsets.py:928` → `get_tool_definitions()` `tools/schemas.py:102` → Tool Search `assemble_tool_defs()` `tools/deferral.py:647`
   - ⑥ **toolsets + Tool Search (บท 41) → agent loop (บท 42)** (③ tool call เข้า agent loop): Claude ตอบ tool_use → `run_tool_round` (`agent/conversation_loop.py:1800`)
   - ⑦ **agent loop (บท 42) → handle_function_call()** (④ จ่ายงาน): `handle_function_call()` `tools/calls.py:295`
   - ⑧ **handle_function_call() → ด่าน approval (บท 45)** (⑤ ด่าน approval): งาน cron ไม่มีคนคอยกดอนุญาต คำสั่งที่เข้าข่ายอันตรายจึงถูกบล็อกตั้งแต่ด่าน ไม่ถึง backend เลย และ Claude ได้ข้อความ BLOCKED เป็น tool result · *เปรียบเทียบ:* ยามเจอใบสั่งให้ทุบตู้ ตอนกลางคืนไม่มีเจ้าของอยู่ถาม ยามจึงไม่ปล่อย
   - ⑨ **ด่าน approval (บท 45) → handle_function_call()** (⑥-⑦ ไม่รัน คืน BLOCKED): terminal_tool คืน `status: blocked` โดยไม่เรียก backend
   - ⑩ **handle_function_call() → agent loop (บท 42)** (⑧ tool_result กลับเข้าแฟ้ม): `make_tool_result_message()` `agent/tool_dispatch_helpers.py:436` → `_convert_tool_message_to_result()` `agent/anthropic_message_convert.py:465`
   - ⑪ **agent loop (บท 42) → CMD (cmd.exe)** (ผลขึ้นจอ): agent loop (บท 42) → CMD (cmd.exe)

#### ขั้นที่ 8: 🔀 ลองอีกแบบ: รัน journey.py แบบ MCP tool 📋

> 🤔 **ทายก่อนรัน:** ถ้า tool มาจาก MCP server แทน terminal Claude จะเห็น schema ของมันตรง ๆ ไหม และ tool call จะผ่านด่าน approval ไหม

1. **ทำไปเพื่ออะไร:** เทียบกับขั้นที่ 6 ว่า tool จาก MCP server เดินทางต่างจาก tool ในตัวตรงไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - mcp < lab48\journey.py
   ```

   **คำสั่งนี้ทำอะไร:** รันสคริปต์เดิม แต่ใส่คำว่า mcp ต่อท้าย ให้ใช้ tool get_price ของ server shop จากบท 47
4. **อธิบาย:** ต่างจากขั้นที่ 6 แค่คำว่า `mcp` · สคริปต์เปิด server shop ด้วย `discover_mcp_tools()` (สิ่งที่ gateway ทำตอนเริ่ม บท 47) · ต้องมี server shop ใน config.yaml (บท 47 ขั้นที่ 6) · เปลี่ยนอะไร: `logs\mcp-stderr.log` มีบรรทัดหัว `starting MCP server 'shop'` เพิ่ม
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่เรียก Claude · server shop ของคุณเป็น v2 จากบท 47 (ผลเหมือนกันเพราะ tea มีขาย) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** tool ของ MCP อยู่ในสมุดแต่ไม่ถูกส่งตรงไปหา Claude: Claude เรียกผ่านสะพาน tool_call แล้ว Hermes แกะเป็น tool จริง ไม่ผ่านด่านคำสั่ง และไปทำงานที่ server

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ข้อ 1 = toolset `mcp-shop` (ไม่ใช่ toolset ในตัว)
   - ข้อ 2 = เปิดอยู่ (ผ่านชื่อ `shop`) แต่ไม่อยู่ใน 18 tools ที่ส่งตรง ต้องใช้ชื่อ `tool_call`
   - ข้อ 3-4 = schema และ tool call เป็นของสะพาน `tool_call` ซึ่งห่อชื่อ tool จริงไว้ข้างใน
   - ข้อ 5-6 = ไม่มีด่านคำสั่ง และงานไปทำที่ server shop
   - ข้อ 7 = `{"result": "40"}` จาก server

   ```text
   mode = mcp · tool = mcp__shop__get_price
   1 สมุด registry  : toolset = mcp-shop · handler = _handler
   2 toolsets (cli) : 18 toolsets · เปิดผ่าน ['shop'] · 18 tools ไปถึง Claude · มี mcp__shop__get_price ? False · ใช้ชื่อ tool_call
   3 schema ที่ Claude เห็น: tool_call · keys = ['description', 'input_schema', 'name'] · required = ['calls']
   4 tool call      : {"name": "tool_call", "arguments": "{\"calls\": [{\"name\": \"mcp__shop__get_price\", \"arguments\": {\"item\": \"tea\"}}]}"}
   5 ด่าน approval   : ไม่ผ่าน (ด่านตรวจคำสั่งอยู่ใน terminal tool)
   6 backend        : MCP server = python3 /opt/data/mcp-lab/shop_server.py
   7 tool result    : {"result": "40"}
   8 กลับไปหา Claude: role = user · type = tool_result · tool_use_id = toolu_lab48
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `toolset = mcp-shop · handler = _handler` | อยู่ในสมุดแบบ MCP | ✅ ต้องเหมือน | `tools/mcp/registration.py:390` (บท 47) |
   | 2 | `เปิดผ่าน ['shop'] · 18 tools ไปถึง Claude · มี mcp__shop__get_price ? False · ใช้ชื่อ tool_call` | ซ่อนหลังสะพาน | ✅ ต้องเหมือน | `is_deferrable_tool_name()` `tools/deferral.py:453` (บท 41) |
   | 3 | `3 schema ที่ Claude เห็น: tool_call` | schema ของสะพาน | ✅ ต้องเหมือน | Claude เห็นชื่อและคำอธิบาย MCP tool ในรายการของ tool_search |
   | 4 | `{\"calls\": [{\"name\": \"mcp__shop__get_price\"` | ชื่อจริงอยู่ข้างใน | ✅ ต้องเหมือน | `handle_function_call()` แกะที่ `tools/calls.py:333` |
   | 5 | `ไม่ผ่าน (ด่านตรวจคำสั่งอยู่ใน terminal tool)` | ไม่มีด่านคำสั่ง | ✅ ต้องเหมือน | MCP มี trust gate ของตัวเอง (บท 47 หัวข้อ 2.5) |
   | 6 | `{"result": "40"}` | ผลจาก server | ✅ ต้องเหมือน | `_render_call_tool_result()` `tools/mcp/handlers.py:895` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 6 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 6 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | tool | `terminal` (ในตัว) | `mcp__shop__get_price` (MCP) |
   | ข้อ 1 toolset | `terminal` | `mcp-shop` |
   | ข้อ 2 ส่ง schema ตรงไหม | ใช่ (`True`) | ไม่ (`False`) ซ่อนหลังสะพาน |
   | ข้อ 3-4 ชื่อที่ Claude ใช้ | `terminal` | `tool_call` ห่อชื่อจริงไว้ข้างใน |
   | ข้อ 5 ด่าน approval | ผ่านด่าน | ไม่ผ่านด่านคำสั่ง |
   | ข้อ 6-7 ทำงานที่ไหน / ผล | container Hermes / `{output, exit_code}` | server shop / `{result}` |
   | ข้อ 8 | `tool_result` | `tool_result` เหมือนกัน |

   **ได้เรียนรู้อะไรจากการเทียบ:** ปลายทางสองข้าง (Claude กับ tool_result) เหมือนกันทุก tool แต่ตรงกลางต่างกันมาก: tool จากภายนอกถูกซ่อนหลังสะพาน และไม่ผ่านด่านคำสั่ง ความปลอดภัยของมันจึงขึ้นกับตัว server และการเลือกเปิด tool (`tools.include/exclude`)
   📋 แปะผลนี้
6. **ถ้า error:** `ไม่เจอ server shop: ทำบท 47 ขั้นที่ 5-6 ก่อน` = ลบ server ไปแล้ว ทำบท 47 ขั้นที่ 5-6 ใหม่ (หรือข้ามกล่องนี้) · ข้อ 7 ได้ `{"error": "Unknown tool ..."}` = ยังปิด tool ไว้ (บท 47 ขั้นที่ 14) เปิดคืนด้วยบท 47 ขั้นที่ 16
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab48\journey.py → docker compose (CLI) → python3 ใน container (user hermes) → tool registry (บท 40) → toolsets + Tool Search (บท 41) → agent loop (บท 42) → handle_function_call() → MCP server shop (บท 47)
   - ① **CMD (cmd.exe) → lab48\journey.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab48\journey.py
   - ② **lab48\journey.py → docker compose (CLI)** (compose รับ stdin): lab48\journey.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → tool registry (บท 40)** (① หาในสมุด): `registry.get_entry()` · ลงสมุดตอน import (`register()` `tools/registry.py:778`)
   - ⑤ **tool registry (บท 40) → toolsets + Tool Search (บท 41)** (② เลือก tool ที่ Claude เห็น): ไม่ใช่ทุก tool ในสมุดจะไปถึง Claude: ต้องอยู่ใน toolset ที่เปิด ผ่าน check_fn และ tool ที่ไม่ค่อยใช้หรือมาจาก MCP จะถูกซ่อนไว้หลังสะพาน tool_search · *เปรียบเทียบ:* หน้าเมนูวันนี้ไม่ได้มีทุกจาน จานจากร้านค้าข้างนอกอยู่ในเล่มเมนูเต็ม หัวหน้าเชฟต้องขอเปิดดูก่อนสั่ง
   - ⑥ **toolsets + Tool Search (บท 41) → agent loop (บท 42)** (③ tool call เข้า agent loop): Claude ตอบ tool_use → `run_tool_round` (`agent/conversation_loop.py:1800`)
   - ⑦ **agent loop (บท 42) → handle_function_call()** (④ จ่ายงาน): `handle_function_call()` `tools/calls.py:295` · แกะ `tool_call` เป็น tool จริง (`:333`)
   - ⑧ **handle_function_call() → MCP server shop (บท 47)** (⑤-⑥ ไม่ผ่านด่านคำสั่ง ส่ง tools/call ไป server): `_make_tool_handler()` `tools/mcp/handlers.py:966` → `session.call_tool()` `:730`
   - ⑨ **MCP server shop (บท 47) → handle_function_call()** (⑦ ผลกลับ): `_render_call_tool_result()` `tools/mcp/handlers.py:895`
   - ⑩ **handle_function_call() → agent loop (บท 42)** (⑧ tool_result กลับเข้าแฟ้ม): `make_tool_result_message()` `agent/tool_dispatch_helpers.py:436` → `_convert_tool_message_to_result()` `agent/anthropic_message_convert.py:465`
   - ⑪ **agent loop (บท 42) → CMD (cmd.exe)** (ผลขึ้นจอ): agent loop (บท 42) → CMD (cmd.exe)

#### ขั้นที่ 9: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```

   **คำสั่งนี้ทำอะไร:** ย้ายหน้าต่าง CMD กลับไปที่ repo บทเรียน เพื่อทำขั้นตอน GitHub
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

#### ขั้นที่ 10: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 48 ที่ยังอยู่ใน PR #101
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 101
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `claude/project-thread-630pca-48` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 48 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-630pca-48'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 11: เปิดเว็บบทเรียนดูบท 48

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/48-tools-journey.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 12: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 101` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 13: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 101
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 14: merge บท 48

1. **ทำไปเพื่ออะไร:** รวมบท 48 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 101 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 48 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 48 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#101 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 15: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 48 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 16: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 48 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 48 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #101 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 17: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 18: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #101 ...`
6. **ถ้า error:** ไม่เห็น #101 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 19: ติด tag lesson-48

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-48 --target main --title "Lesson 48" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-48 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-48` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-48
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-48 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-48 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 20: build เว็บและ /v/48/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/48/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/48/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/48/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #100
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 21: ปิดเว็บบทเรียน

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

**(1) ทุก agent ใช้ทางเดียวกัน:** ถ้าออกแบบห้องที่ Hermes หลายตัวทำงานร่วมกัน ทุกตัวส่ง tool call ผ่าน `handle_function_call()` เหมือนกัน จุดที่ควรวาง log กลาง, โควตา หรือการตรวจ จึงอยู่ที่สถานี 4-5 ไม่ใช่ที่ prompt · **(2) แต่ละบทบาทเห็น tool ไม่เท่ากัน:** ใช้ toolset ต่อ platform/profile และ `tools.include` ของ MCP ให้ agent แต่ละตัวเห็นเฉพาะ tool ของงานตัวเอง (สถานี 2) · **(3) งานที่ไม่มีคนเฝ้า (cron, agent คุยกันเอง) ต้องเข้มกว่า:** ด่าน approval รู้บริบทว่าไม่มีคนกด ให้ใช้ backend docker และ deny rule สำหรับ agent อัตโนมัติ (สถานี 5-6) · **(4) ความสามารถร่วมให้เป็น MCP server:** เขียนครั้งเดียวให้หลาย agent ใช้ แต่ต้องรู้ว่ามันไม่ผ่านด่านคำสั่ง ความปลอดภัยจึงต้องอยู่ใน server (สถานี 7) · **(5) ผลเป็น JSON เสมอ:** agent อีกตัวหรือระบบภายนอกอ่าน tool result ได้โดยไม่ต้องเดา รวมถึงผลที่ถูกบล็อก (สถานี 9)

## 9. Quiz

ใครเป็นคนรันคำสั่ง `date -u` จริง
   - Claude ที่ Anthropic
   - **handler ของ Hermes ผ่าน `handle_function_call()` บน backend ที่ตั้งไว้**
   - Windows CMD
   - Docker Desktop UI
   (สถานี 3-6 · Claude แค่ตอบ tool_use (บท 42) · `tools/calls.py:295`)
ทำไมข้อ 2 ของแบบ mcp บอกว่า `mcp__shop__get_price` ไม่ได้ไปถึง Claude ตรง ๆ
   - server shop ปิดอยู่
   - tool นี้ไม่อยู่ในสมุด
   - **Tool Search ซ่อน tool ของ MCP ไว้หลังสะพาน Claude ต้องเรียกผ่าน `tool_call`**
   - Claude ไม่รองรับ MCP
   (สถานี 2 · `is_deferrable_tool_name()` `tools/deferral.py:453` (บท 41))
ในแบบ cron คำสั่ง `rm -rf /tmp/lab48` หยุดที่สถานีไหน
   - สถานี 1 ไม่อยู่ในสมุด
   - สถานี 2 Claude ไม่เห็น terminal
   - สถานี 6 backend ปฏิเสธ
   - **สถานี 5 ด่าน approval เพราะงาน cron ไม่มีคนกดอนุญาต**
   (ขั้นที่ 7 ข้อ 5 · `check_all_command_guards()` `approval/gate.py:1434` (บท 45))
ข้อไหน**ไม่**ผ่านด่าน approval ของคำสั่ง
   - **tool ของ MCP server เช่น `mcp__shop__get_price`**
   - `terminal` กับ backend local
   - `terminal` กับ backend docker
   - `terminal` ในงาน cron
   (ขั้นที่ 8 ข้อ 5 · ด่านเรียกใน `tools/terminal_tool.py:1671` เท่านั้น)
ไม่ว่าจะเป็น terminal, browser หรือ MCP อะไรที่เหมือนกันเสมอ
   - ทำงานใน container Hermes
   - ผ่านด่าน approval
   - **ผลเป็น string JSON แล้วกลับไปเป็น `tool_result` ที่อ้าง `tool_use_id` เดิม**
   - เขียนไฟล์ลง cache\browser-use
   (สถานี 9 · `make_tool_result_message()` `agent/tool_dispatch_helpers.py:436`)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #101
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #101, tag `lesson-48`, `/v/48/` เปิดได้, ปิด issue #100

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋) โดยเฉพาะจำนวน toolset ในข้อ 2 ซึ่งขึ้นกับ config.yaml ของคุณ
- การเรียก tool ผ่านแชตจริง (Claude เลือก tool เอง, เรียก tool_search ก่อน tool_call) ต้องเรียก Claude จึงไม่ได้ลองในบทนี้
- ระหว่างทำ lab พบว่าบท 47 อธิบายผิดว่า Claude เห็น schema ของ MCP tool ทุกรอบ จริง ๆ ถูกซ่อนหลังสะพาน tool_search (แก้ในบท 47 แล้วใน PR นี้)

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| เส้นทางของ tool 1 ครั้ง (tool journey) | ลำดับที่ tool หนึ่งครั้งเดินผ่านใน Hermes: ลงสมุด registry ตอนเริ่ม → เลือกว่า Claude เห็นตัวไหน (toolsets, Tool Search) → Claude ตอบ tool_use → `handle_function_call()` จ่ายงาน → ด่าน approval (เฉพาะ terminal) → backend หรือทางพิเศษของ browser/MCP → ผลเป็น JSON กลับเป็น `tool_result` | เหมือนใบสั่งงานในร้านอาหาร: หัวหน้าเชฟเขียนใบ ผู้จัดการส่งต่อ ยามตรวจ ลูกมือทำ แล้วรายงานกลับเป็นกระดาษแผ่นเดียว |
| สะพาน `tool_call` (เรียก tool ที่ถูกซ่อน) | tool ที่ถูก Tool Search ซ่อน (เช่น tool ของ MCP) ไม่ถูกส่ง schema ตรงให้ Claude · Claude ค้นด้วย `tool_search` แล้วเรียกผ่าน `tool_call` ที่ห่อชื่อและ arguments ของ tool จริงไว้ข้างใน แล้ว `handle_function_call()` แกะออกก่อนส่งให้ handler (`tools/calls.py:333`) | เหมือนสั่งจานที่ไม่อยู่ในหน้าเมนูแรก: ขอดูเล่มเต็ม แล้วเขียนใบสั่งแนบชื่อจานจริง ผู้จัดการอ่านแล้วส่งต่อเหมือนจานปกติ |
| งานที่ไม่มีคนเฝ้า (unattended run เช่น cron) | งานที่ agent ทำเองโดยไม่มีคนนั่งกดอนุญาต เช่น cron (`HERMES_CRON_SESSION=1`) · ด่าน approval รู้บริบทนี้ คำสั่งที่เข้าข่ายอันตรายจึงถูกบล็อกตาม `approvals.cron_mode` (ค่าตั้งต้น deny) และ agent ได้ `BLOCKED` เป็น tool result แทน | เหมือนกะกลางคืนที่ไม่มีผู้จัดการ ใบสั่งที่ต้องมีลายเซ็นผู้จัดการถูกพักไว้ทั้งหมด |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [tool registry / ToolEntry (สมุดรายชื่อ tool)](40-tool-registry.md) (บท 40) · [toolset (กลุ่มของ tool)](41-toolsets.md) (บท 41) · [Tool Search / deferred tool (tool ที่เลื่อนไว้)](41-toolsets.md) (บท 41) · [tool call (tool_use / tool_result)](24-read-logs.md) (บท 24) · [dispatch (ส่งงานให้ handler ตามชื่อ tool)](40-tool-registry.md) (บท 40) · [ด่าน approval (check_all_command_guards())](45-approval.md) (บท 45) · [terminal backend (ที่รันคำสั่งของ terminal tool)](43-terminal-local.md) (บท 43) · [backend docker (terminal รันใน container sandbox)](44-docker-backend.md) (บท 44) · [MCP (Model Context Protocol)](47-mcp.md) (บท 47) · [browser_exec (browser tool ของ Hermes)](46-browser-tool.md) (บท 46)
<!-- glossary:end -->
