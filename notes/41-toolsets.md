# บท 41: toolsets

- Phase 4: Tools และ security · anatomy: `tools`, `config` · shell: [CMD] (บางคำสั่งรันใน container ผ่าน `docker compose exec`)
- issue #83 · PR #85 · หน้าเว็บ `site/lessons/41-toolsets.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-15) กับ image v0.23.6 · **บทนี้ไม่เรียก Claude และไม่ต่อเน็ต**
> **ไฟล์ที่สร้างเอง:** `hermes-docker\lab41\resolve.py`, `config.before.yaml` (ไฟล์สำรอง) · **แก้ config.yaml ในขั้นที่ 10 และคืนในขั้นที่ 13**
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** สมุด registry มี tool 68 ตัว (บท 40) แต่คำขอของคุณมีแค่ 18-19 ตัว เพราะผ่านตะแกรง 4 ชั้น: **(1) config.yaml** บอกว่า platform `cli` ใช้ `[hermes-cli]` → **(2) `_get_platform_tools()`** แปลงเป็นชื่อ toolset 17 กลุ่มที่เปิด (กลุ่มที่ปิดตั้งต้นเช่น kanban ไม่เอา) → **(3) `resolve_toolset()`** แตกแต่ละกลุ่มเป็นชื่อ tool 27 ชื่อ → **(4) `get_tool_definitions()`** ตัดตัวที่ check_fn ไม่ผ่าน (เหลือ 22) แล้วซ่อน tool ที่ไม่ค่อยใช้ 6 ตัวหลังสะพาน Tool Search 3 ตัว = 19 · `hermes chat -q` ตัด `clarify` อีก 1 จึงเหลือ 18 ตามที่เห็นในบท 36 · `hermes tools disable web` แก้ชั้นที่ 1 โดยเขียนรายการกลุ่มลง config.yaml ใหม่ทั้งไฟล์

เส้นทางย่อ: config.yaml → platform cli → toolset 17 กลุ่ม → tool 27 ชื่อ → check_fn + Tool Search → tools[] 18-19 ตัว → Claude

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** ร้านมีพ่อครัว 68 คน (registry) แต่สาขา CLI สั่งเปิดแค่บางแผนก (toolset) · แตกแผนกเป็นรายชื่อพ่อครัว · ตัดคนที่ไม่มาทำงาน (check_fn) · จานที่ไม่ค่อยสั่งย้ายไปเล่มเมนูเต็มที่ต้องขอดู (Tool Search) · เมนูหน้าแรกที่ที่ปรึกษาเห็นจึงสั้นลง

1. **สถานี 1 · คุณเลือกเปิด/ปิดกลุ่ม:** hermes tools disable web หรือแก้ config.yaml เอง · hermes tools list ดูว่ากลุ่มไหนเปิดอยู่ · *ร้านอาหาร:* เจ้าของร้านสั่งปิดแผนกของทอดที่สาขา CLI
2. **สถานี 2 · config.yaml: platform_toolsets:** ค่าตั้งต้น cli: [hermes-cli] = เมนูชุดใหญ่ · หลัง disable กลายเป็นรายการกลุ่ม 16 ชื่อ และไฟล์ถูกเขียนใหม่ทั้งไฟล์ · *ร้านอาหาร:* ใบสั่งของสาขาว่าเปิดแผนกไหน
3. **สถานี 3 · ทุก turn: gateway ถาม _get_platform_tools:** อ่าน config.yaml แล้วได้ชื่อ toolset ที่เปิดบน cli · hermes-cli ให้ 17 กลุ่ม (กลุ่มที่ปิดตั้งต้น เช่น kanban, video ไม่รวม) · *ร้านอาหาร:* ผู้จัดการอ่านใบสั่งสาขาทุกครั้งที่มีลูกค้า
4. **สถานี 4 · แตกกลุ่มเป็นชื่อ tool:** resolve_toolset แตก tools + includes ซ้อนลงไป เช่น web = web_extract + web_search รวมทุกกลุ่มได้ 27 ชื่อ · *ร้านอาหาร:* แตกแผนกเป็นรายชื่อพ่อครัว
5. **สถานี 5 · check_fn ตัดตัวที่ไม่พร้อม:** ใช้กลไกเดียวกับบท 40 · browser_cdp, computer_use, image_generate ฯลฯ ไม่ผ่านใน container นี้ เหลือ 22 · *ร้านอาหาร:* ตัดพ่อครัวที่ไม่มาทำงาน
6. **สถานี 6 · Tool Search ซ่อน tool ที่ไม่ค่อยใช้:** 6 ตัวในรายการ defer (todo_list, session_search ฯลฯ) ถูกซ่อนหลังสะพาน tool_search / tool_describe / tool_call ได้ 19 ตัว · hermes chat -q ตัด clarify อีก 1 = 18 · *ร้านอาหาร:* จานที่ไม่ค่อยสั่งย้ายไปเล่มเมนูเต็ม หน้าแรกมีแค่ปุ่มขอดูเล่ม
7. **สถานี 7 · Claude เห็น tools[] ที่สั้นลง:** tools[] สั้น = ส่วนต้นของคำขอเล็กลง (บท 36) และ model เลือกง่ายขึ้น · tool ที่ไม่อยู่ในรายการ model ไม่รู้ว่ามี · *ร้านอาหาร:* ที่ปรึกษาเห็นเมนูหน้าแรกที่สั้นและตรงกับสาขา

### สถานีทีละสถานี

1. **คุณ: เปิด/ปิดเป็นกลุ่ม**
   - โปรแกรมทำอะไร: `hermes tools list` ดูสถานะทีละกลุ่ม · `hermes tools disable/enable <กลุ่ม>` แก้ค่าตั้งของ platform (ค่าตั้งต้น `--platform cli`) · `hermes tools` เฉย ๆ เปิดหน้าเลือกแบบ interactive
   - 🍜 ในร้านอาหาร: เจ้าของร้านสั่งเปิดปิดแผนก ไม่ได้ไล่สั่งพ่อครัวทีละคน
   - เห็นได้ที่: Hands-on ขั้นที่ 5, 10 · โค้ด: `hermes_cli/tools_config_mcp.py:248`
   - ของที่ถืออยู่ในมือ:

   ```text
   ✓ enabled  web  🔍 Web Search & Scraping
   ✗ disabled  kanban  📌 Kanban
   ```
2. **config.yaml: platform_toolsets**
   - โปรแกรมทำอะไร: แต่ละ platform มีรายการของตัวเอง · ใส่ชุดใหญ่ (`hermes-cli`) หรือรายการกลุ่มก็ได้ · disable/enable บันทึกเป็นรายการกลุ่มเสมอ และ `enable` คืน `[hermes-cli]` ให้ไม่ได้ ต้องคืนจากไฟล์สำรอง
   - 🍜 ในร้านอาหาร: ใบสั่งของแต่ละสาขา
   - เห็นได้ที่: findstr ขั้นที่ 4, 11, 14 · โค้ด: `hermes_cli/tools_config.py:376`
   - ของที่ถืออยู่ในมือ:

   ```text
   1192:platform_toolsets:
   1193:  cli: [hermes-cli]
   ```
3. **_get_platform_tools: ชื่อกลุ่มที่เปิด**
   - โปรแกรมทำอะไร: แปลงค่าใน config.yaml เป็นชุดชื่อ toolset · ชุดใหญ่ถูกแตกเป็นกลุ่มที่ตั้งค่าได้ ยกเว้นกลุ่มที่ปิดตั้งต้น (`_DEFAULT_OFF_TOOLSETS`) · สุดท้ายลบ `agent.disabled_toolsets` ออก
   - 🍜 ในร้านอาหาร: ผู้จัดการอ่านใบสั่งแล้วรู้ว่าวันนี้เปิดแผนกไหน
   - เห็นได้ที่: resolve.py ขั้นที่ 9 · โค้ด: `tools/toolsets.py:928`
   - ของที่ถืออยู่ในมือ:

   ```text
   17 -> browser, clarify, ..., vision, web
   ```
4. **resolve_toolset: กลุ่ม → ชื่อ tool**
   - โปรแกรมทำอะไร: toolset มี `tools` ของตัวเอง และ `includes` = กลุ่มอื่นที่รวมเข้ามา (เช่น debugging = terminal, process_manage + web + file) แตกซ้อนลงไปจนสุด กันวนด้วย visited
   - 🍜 ในร้านอาหาร: แตกเมนูชุดออกเป็นรายการจาน
   - เห็นได้ที่: resolve.py ขั้นที่ 9 · โค้ด: `tools/toolsets.py:389`
   - ของที่ถืออยู่ในมือ:

   ```text
   debugging = ['web', 'file'] -> 8 tools
   hermes-cli = 41 tools
   ```
5. **check_fn: ตะแกรงจากบท 40**
   - โปรแกรมทำอะไร: `get_tool_definitions()` → `_select_tool_names()` ได้ชุดชื่อ แล้ว `registry.get_definitions()` ตัดตัวที่ไม่พร้อม · `hermes tools list` ไม่ดู check_fn จึงเห็น browser เป็น enabled ทั้งที่บาง tool ใช้ไม่ได้
   - 🍜 ในร้านอาหาร: แผนกเปิดอยู่ แต่พ่อครัวบางคนไม่มา
   - เห็นได้ที่: resolve.py ขั้นที่ 9 · โค้ด: `tools/schemas.py:339`
   - ของที่ถืออยู่ในมือ:

   ```text
   27 asked -> 22 pass check_fn
   ```
6. **Tool Search: เมนูหน้าแรกกับเล่มเต็ม**
   - โปรแกรมทำอะไร: tool ใน `tools.tool_search.defer` (ค่าตั้งต้น 21 ชื่อ) และ tool ของ MCP/plugin ไม่ส่ง schema เต็ม แต่ซ่อนหลังสะพาน 3 ตัว model ค้นด้วย `tool_search` แล้วเรียกผ่าน `tool_call` (บท 42) · `hermes chat -q` ตัด `clarify`
   - 🍜 ในร้านอาหาร: จานที่ไม่ค่อยสั่งอยู่ในเล่มเต็ม ต้องขอดู
   - เห็นได้ที่: resolve.py ขั้นที่ 9 · โค้ด: `tools/deferral.py:647`
   - ของที่ถืออยู่ในมือ:

   ```text
   deferred: browser_vault, manage_connections, process_manage,
             session_search, text_to_speech, todo_list
   ```
7. **Claude: เห็นเฉพาะที่ผ่านตะแกรง**
   - โปรแกรมทำอะไร: tool ที่ปิดไป model ไม่รู้ว่ามี จึงขอใช้ไม่ได้เลย (ปลอดภัยกว่าการห้ามใน prompt) · รายการที่สั้นลงทำให้ส่วนต้นของคำขอสั้นลงด้วย
   - 🍜 ในร้านอาหาร: ที่ปรึกษาสั่งได้เฉพาะเมนูในมือ
   - เห็นได้ที่: resolve.py ขั้นที่ 12 · โค้ด: `gateway/run_turn.py:403`
   - ของที่ถืออยู่ในมือ:

   ```text
   web_search? : False
   ```

## 1. เป้าหมาย

- เข้าใจว่า toolset คือกลุ่มของ tool มีแบบธรรมดา, includes, ชุดของ platform และของ plugin/MCP
- รู้ว่า gateway เลือก tool ทุก turn จาก <code>platform_toolsets</code> ผ่าน <code>_get_platform_tools()</code> และ <code>resolve_toolset()</code>
- รู้ว่าหลังได้ชื่อ tool ยังมี check_fn, Tool Search และการตัดตามโหมด (oneshot) ก่อนเป็น tools[] จริง
- ใช้ <code>hermes tools list / disable</code> ได้ และรู้ว่ามันเขียน config.yaml ยังไง และคืนค่ายังไง

## 1.1 ความรู้ที่ต้องมีก่อน

บท 21 (config.yaml ที่ seed) · บท 22 (shim, TTY) · บท 34 (config.yaml ถูกเขียนใหม่ทั้งไฟล์, ลำดับค่า) · บท 36 (tools 18 ตัวในคำขอ, ส่วนต้นที่ cache) · บท 40 (registry, check_fn)


## 2. เข้าใจก่อนลงมือ
### 2.1 ทำไมต้องจัด tool เป็นกลุ่ม

- **ปลอดภัย:** ช่องทางที่คนแปลกหน้าคุยได้ (เช่น webhook) ไม่ควรมี terminal · tool ที่ไม่อยู่ในรายการ model ไม่รู้ด้วยซ้ำว่ามี
- **ประหยัด:** schema ทุกตัวอยู่ในส่วนต้นของทุกคำขอ (บท 36) tool น้อยลง = คำขอสั้นลง
- **เลือกง่าย:** model เลือก tool จากรายการ รายการสั้นและตรงงานทำให้เลือกถูกบ่อยขึ้น


### 2.2 ตะแกรง 4 ชั้น (ตัวเลขจากเครื่องใน cloud)

| ชั้น | ทำอะไร | เหลือ | โค้ด |
|---|---|---|---|
| 0 สมุด registry | tool ทั้งหมดที่ลงทะเบียน (บท 40) | 68 ตัว | `tools/registry.py:778` |
| 1 config.yaml → กลุ่ม | `platform_toolsets.cli` = `[hermes-cli]` แตกเป็นกลุ่มที่ตั้งค่าได้ ยกเว้นกลุ่มที่ปิดตั้งต้น · ลบ `agent.disabled_toolsets` ท้ายสุด | 17 กลุ่ม | `tools/toolsets.py:928` |
| 2 กลุ่ม → ชื่อ tool | แตก `tools` + `includes` | 27 ชื่อ | `resolve_toolset()` `:389` |
| 3 check_fn | ตัดตัวที่ไม่พร้อมในเครื่องนี้ | 22 ตัว | `tools/registry.py:954` |
| 4 Tool Search | ซ่อน 6 ตัวในรายการ defer + เพิ่มสะพาน 3 ตัว | 19 ตัว | `tools/deferral.py:647` |
| (oneshot) | `hermes chat -q` ไม่มีคนรอตอบ ตัด `clarify` | 18 ตัว (ตรงกับบท 36) | `agent/oneshot_footprint.py:30`, `tools/toolsets.py:481` |

### 2.3 toolset มีกี่แบบ

| แบบ | ตัวอย่าง | นิยาม |
|---|---|---|
| กลุ่มธรรมดา | `web` = web_search, web_extract | `tools/toolsets.py:92` |
| กลุ่มที่รวมกลุ่มอื่น (`includes`) | `debugging` = terminal, process_manage + web + file | `:187` |
| ชุดของ platform (bundle) | `hermes-cli`, `hermes-telegram` = tool หลัก 41 ชื่อ (`_HERMES_CORE_TOOLS` `:32`) | `:214`, `:219` |
| กลุ่มของ plugin / MCP | `a2a`, `mcp-<ชื่อ server>` | มาจาก registry ตอนลงทะเบียน (บท 40) |

### 2.4 เลือก tool ได้ 3 ที่

| ที่ | ผลกับใคร | ตัวอย่าง |
|---|---|---|
| `platform_toolsets.<platform>` | ทุก session บน platform นั้น | `hermes tools disable web` (ขั้นที่ 10) |
| `agent.disabled_toolsets` | ทุก platform (ลบท้ายสุดเสมอ) | ค่าตั้งต้น `[]` (`hermes_cli/config_defaults.py:267`) |
| flag `-t` / `--toolsets` | ครั้งเดียว (oneshot / TUI) | `hermes -z "..." -t terminal,file` (`hermes_cli/_parser.py:179`) · resolve.py ข้อ 5 จำลอง |

### 2.5 docs / คอมเมนต์ กับโค้ด

- คอมเมนต์ใน config.yaml ที่ seed ให้ใช้ `hermes chat --list-toolsets` แต่ใน v0.23.6 คำสั่งนี้ไม่มี (`hermes: error: unrecognized arguments: --list-toolsets` ทดสอบใน cloud) ใช้ `hermes tools list` แทน
- คอมเมนต์เดียวกันเรียก tool ด้วยชื่อเก่า (`todo`, `process`, `search`) ชื่อจริงคือ `todo_list`, `process_manage`, `search_files` (`tools/toolsets.py:32-57`)
- `website/docs/developer-guide/tools-runtime.md:107-117` อธิบายการเลือกตาม toolset ตรงกับโค้ด แต่ไม่พูดถึง Tool Search ที่ซ่อน tool ไปอีกชั้น (`tools/schemas.py:361-378`) · ยึดโค้ด



## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/41-toolsets.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b27`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **hermes-data\config.yaml (platform_toolsets) → gateway (ทุก turn)** (อ่านค่าตั้งของ platform): `_resolve_turn_toolsets()` `gateway/run_turn.py:403` · platform key `:805`
   - ▶ ข้อมูลเข้า:
      ```text
      config.yaml
      ```
   - ◀ ข้อมูลออก:
      ```text
      ค่าของ platform
      ```
2. **gateway (ทุก turn) → _get_platform_tools()** (ชื่อ toolset ที่เปิด): config.yaml เก็บชื่อกลุ่มของแต่ละช่องทาง gateway แปลงเป็นชุดกลุ่มที่เปิดทุก turn · *เปรียบเทียบ:* ผู้จัดการอ่านใบสั่งสาขา
   - ▶ ข้อมูลเข้า:
      ```text
      ค่าของ platform
      ```
   - ◀ ข้อมูลออก:
      ```text
      ชื่อ toolset
      ```
3. **_get_platform_tools() → resolve_toolset()** (แตกกลุ่มเป็นชื่อ tool): `resolve_toolset()` `:389`
   - ▶ ข้อมูลเข้า:
      ```text
      ชื่อ toolset
      ```
   - ◀ ข้อมูลออก:
      ```text
      ชื่อ tool
      ```
4. **resolve_toolset() → get_tool_definitions()** (check_fn + Tool Search): ตัดตัวที่ใช้ไม่ได้ และซ่อนตัวที่ไม่ค่อยใช้หลัง tool ค้นหา เพื่อให้คำขอสั้น · *เปรียบเทียบ:* พิมพ์เมนูหน้าแรก จานไม่ค่อยสั่งไปอยู่เล่มเต็ม
   - ▶ ข้อมูลเข้า:
      ```text
      ชื่อ tool
      ```
   - ◀ ข้อมูลออก:
      ```text
      รายการ schema
      ```
5. **get_tool_definitions() → api.anthropic.com (tools[] ในคำขอ)** (tools[] ไปกับคำขอ): แปลงเป็น input_schema (บท 40)
   - ▶ ข้อมูลเข้า:
      ```text
      รายการ schema
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำขอ
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `platform_toolsets.<platform>` | list ของชื่อ toolset | กลุ่มที่เปิดต่อ platform · ค่าตั้งต้น `[hermes-cli]` | seed (บท 21) / `hermes tools` | `_get_platform_tools()` | `/opt/data/config.yaml` | `hermes-data\config.yaml` บรรทัด 1193 |
| `known_builtin_toolsets.<platform>` | list | กลุ่มที่ผู้ใช้เคยเห็นตอนบันทึก (แยกกลุ่มใหม่ออกจากกลุ่มที่ผู้ใช้ปิด) | `_save_platform_tools()` | `_enable_recently_shipped_toolsets()` | `/opt/data/config.yaml` | `hermes-data\config.yaml` (หลังขั้นที่ 10) |
| `agent.disabled_toolsets` | list | กลุ่มที่ปิดทุก platform | คุณ | `_get_platform_tools()`, gateway | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| `tools.tool_search.defer` | list ของชื่อ tool | tool ที่ซ่อนหลังสะพาน (ค่าตั้งต้น 21 ชื่อ) | `DEFAULT_CONFIG` | `assemble_tool_defs()` | ค่าตั้งต้นในโค้ด | - |
| `TOOLSETS[name]` | dict `{description, tools, includes}` | นิยามของแต่ละกลุ่ม | `tools/toolsets.py:90` | `resolve_toolset()` | `/opt/hermes/tools/toolsets.py` (ใน image) | - |
| `agent.tools` | list ของ schema รูป OpenAI | รายการสุดท้ายของ session | `agent/agent_init.py:1000` | adapter → `tools[]` | หน่วยความจำของ gateway | - |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `tools/toolsets.py:32`, `:90`, `:92`, `:187`, `:214`, `:389`, `:481`, `:614`, `:650`, `:682`, `:928`
- `tools/schemas.py:102`, `:339`, `:361-378` · `tools/deferral.py:647` · `hermes_cli/config_defaults.py:267`, `:1960` · `agent/oneshot_footprint.py:30`
- `gateway/run_turn.py:385`, `:403`, `:805-806` · `hermes_cli/tools_config_mcp.py:157`, `:248` · `hermes_cli/tools_config.py:376` · `hermes_cli/_parser.py:179`
- docs `website/docs/developer-guide/tools-runtime.md:96-121` (Toolset resolution) และ `website/docs/user-guide/features/tools.md`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · กล่อง 1-14 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `lab41\resolve.py` · **ไม่เรียก Claude** · **แก้ config.yaml แล้วคืนในบทเดียว** · ต้องทำบท 34 (config.yaml) และบท 40 (registry, check_fn) ก่อน

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องจนถึงขั้นที่ 14 ทำกับ Hermes ตัวจริง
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

1. **ทำไปเพื่ออะไร:** ให้ emoji และเครื่องหมาย ✓ ✗ ในผลแสดงถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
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

#### ขั้นที่ 4: หา platform_toolsets ใน config.yaml 📋

1. **ทำไปเพื่ออะไร:** เห็นบรรทัดที่บอกว่า Hermes ใน CMD (platform cli) เปิด tool กลุ่มไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /n /b /l /i /c:"platform_toolsets:" /c:"  cli: [" D:\hermes-learn\hermes-data\config.yaml
   ```

   **คำสั่งนี้ทำอะไร:** ค้นไฟล์ config.yaml แล้วโชว์เฉพาะ 2 บรรทัดที่บอกว่า Hermes ใน CMD เปิด tool ชุดไหน (อ่านอย่างเดียว ไม่แก้ไฟล์)
4. **อธิบาย:** `findstr` (บท 22) · `/n` = เลขบรรทัด · `/b` = ต้องอยู่**ต้นบรรทัด** (ตัดบรรทัดตัวอย่างที่ขึ้นต้นด้วย `#` ออก) · `/l` = หาแบบตัวอักษรตรงตัว ไม่ใช่ regex (`[` จึงไม่มีความหมายพิเศษ) · `/i` = ไม่สนตัวพิมพ์เล็ก/ใหญ่ (กันบั๊กของ findstr ที่หาหลายคำแล้วพลาดบางบรรทัด บท 36) · `/c:"..."` 2 ตัว = เจอตัวไหนก็แสดง · ช่องว่าง 2 ตัวหน้า `cli:` = key ใต้หมวด · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · เลขบรรทัดของคุณอาจต่างถ้าไฟล์เคยถูกเขียนใหม่ (บท 34)
   **สรุปผลใน 1 ประโยค:** Hermes ใน CMD (platform cli) ใช้ชุด tool มาตรฐานชื่อ hermes-cli
   ```text
   1192:platform_toolsets:
   1193:  cli: [hermes-cli]
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `1192:platform_toolsets:` | หัวหมวด เริ่มที่บรรทัด 1192 | ≈ ใกล้เคียง | หมวดนี้กำหนด tool ต่อช่องทางคุย (cli, telegram, discord ...) · เลขบรรทัดต่างได้ |
   | 2 | `1193:  cli: [hermes-cli]` | platform `cli` ใช้ชุด `hermes-cli` | ✅ ต้องเหมือน | ชุดของ platform = tool หลัก 41 ชื่อ (`tools/toolsets.py:214`) · `[...]` = list แบบเขียนบรรทัดเดียวของ YAML |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีผลเลย = ลืม `/b` หรือช่องว่างหน้า `cli:` ไม่ครบ 2 ตัว · `FINDSTR: Cannot open` = path ผิด (บท 21) · ได้รายการยาวแทน `[hermes-cli]` = เคยรัน `hermes tools` แบบเลือกเองมาก่อน ใช้ต่อได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → findstr (Windows) → hermes-data\config.yaml (platform_toolsets)
   - ① **CMD (cmd.exe) → findstr (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → findstr (Windows)
   - ② **findstr (Windows) → hermes-data\config.yaml (platform_toolsets)** (อ่านไฟล์ผ่าน bind mount): config.yaml ไม่เก็บรายชื่อ tool ทีละตัว แต่เก็บชื่อกลุ่ม (toolset) ของแต่ละช่องทางคุย (platform) ค่าตั้งต้นของ cli คือชุดใหญ่ชื่อ hermes-cli · *เปรียบเทียบ:* เหมือนใบสั่งของสาขา ที่เขียนว่าเปิดเมนูชุดมาตรฐาน
   - ③ **hermes-data\config.yaml (platform_toolsets) → CMD (cmd.exe)** (บรรทัดที่เจอขึ้นจอ): hermes-data\config.yaml (platform_toolsets) → CMD (cmd.exe)

#### ขั้นที่ 5: ดูกลุ่มที่เปิดอยู่ด้วย hermes tools list 📋

1. **ทำไปเพื่ออะไร:** เห็นรายชื่อ toolset ทุกกลุ่มของ platform cli ว่าเปิดหรือปิด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes tools list
   ```

   **คำสั่งนี้ทำอะไร:** ถาม Hermes ใน container ว่า tool กลุ่มไหนเปิด กลุ่มไหนปิดอยู่ (อ่านอย่างเดียว)
4. **อธิบาย:** `hermes tools list` = แสดง toolset ที่ตั้งค่าได้ทีละกลุ่ม (ค่าตั้งต้น `--platform cli`) · `hermes tools` เฉย ๆ เปิดหน้าเลือกแบบ interactive ต้องใช้หน้าต่างที่พิมพ์โต้ตอบได้ (TTY บท 22) · บรรทัด `⚠ install out of sync` เป็นคำเตือนของ image (บท 21) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6)
   **สรุปผลใน 1 ประโยค:** ชุด hermes-cli เปิด 17 กลุ่ม ส่วนกลุ่มที่ปิดตั้งต้น (video, x_search, kanban ...) ต้องเปิดเอง
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   Built-in toolsets (cli):
     ✓ enabled  web  🔍 Web Search & Scraping
     ✓ enabled  browser  🌐 Browser Automation
     ✓ enabled  terminal  💻 Terminal & Processes
     ✓ enabled  file  📁 File Operations
     ✓ enabled  code_execution  ⚡ Code Execution
     ✓ enabled  vision  👁️  Vision / Image Analysis
     ✗ disabled  video  🎬 Video Analysis
     ✓ enabled  image_gen  🎨 Image Generation
     ✗ disabled  video_gen  🎬 Video Generation
     ✗ disabled  x_search  🐦 X (Twitter) Search
     ✓ enabled  tts  🔊 Text-to-Speech
     ✗ disabled  stt  🎙️ Speech-to-Text
     ✓ enabled  skills  📚 Skills
     ✓ enabled  todo  📋 Task Planning
     ✗ disabled  kanban  📌 Kanban
     ✓ enabled  memory  💾 Memory
     ✗ disabled  context_engine  🧩 Context Engine
     ✓ enabled  session_search  🔎 Session Search
     ✓ enabled  connections  🔌 Connections
     ✓ enabled  clarify  ❓ Clarifying Questions
     ✓ enabled  delegation  👥 Task Delegation
     ✓ enabled  cronjob  ⏰ Cron Jobs
     ✓ enabled  computer_use  🖱️  Computer Use (macOS/Windows/Linux)
   
   Plugin toolsets (cli):
     ✗ disabled  a2a  🔌 A2A
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Built-in toolsets (cli):` | กลุ่มในตัวของ Hermes บน platform cli | ✅ ต้องเหมือน | รายชื่อมาจาก `CONFIGURABLE_TOOLSETS` (`tools/toolsets.py:650`) |
   | 2 | `✓ enabled  web` | กลุ่ม web เปิด | ✅ ต้องเหมือน | ขั้นที่ 10 จะปิดกลุ่มนี้ |
   | 3 | `✓ enabled  browser` | เปิดในค่าตั้ง แต่ tool บางตัวในกลุ่มใช้ไม่ได้จริง | ✅ ต้องเหมือน | คำสั่งนี้ไม่ดู check_fn (browser_cdp ไม่ผ่าน บท 40) · ดูของจริงใน resolve.py |
   | 4 | `✗ disabled  video` | กลุ่มที่ปิดตั้งต้น | ✅ ต้องเหมือน | `_DEFAULT_OFF_TOOLSETS` (`tools/toolsets.py:682`) |
   | 5 | `✗ disabled  kanban` | ปิดตั้งต้นเช่นกัน | ✅ ต้องเหมือน | kanban ใช้สำหรับงานหลาย agent (บทหลัง) |
   | 6 | `Plugin toolsets (cli):` | กลุ่มที่มาจาก plugin | ✅ ต้องเหมือน | a2a มากับ image แต่ปิดอยู่ (บท 73) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `Error: 'hermes tools' requires an interactive terminal` = พิมพ์ `list` หาย · `service "hermes" is not running` = รันขั้นที่ 3
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes tools (list / disable) → _get_platform_tools() → hermes-data\config.yaml (platform_toolsets)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes tools (list / disable)** (exec ผ่าน shim เป็น user hermes): บท 22
   - ③ **hermes tools (list / disable) → _get_platform_tools()** (ถามกลุ่มที่เปิดบน cli): `tools_disable_enable_command()` `hermes_cli/tools_config_mcp.py:248` → `_get_platform_tools()` `tools/toolsets.py:928`
   - ④ **_get_platform_tools() → hermes-data\config.yaml (platform_toolsets)** (อ่าน config.yaml): _get_platform_tools() → hermes-data\config.yaml (platform_toolsets)
   - ⑤ **_get_platform_tools() → CMD (cmd.exe)** (ตารางขึ้นจอ): ชุด hermes-cli ไม่ได้แปลว่าเปิดทุกอย่าง กลุ่มที่เพิ่งออกใหม่หรือมีค่าใช้จ่ายแฝงถูกตั้งให้ปิดไว้ก่อน ผู้ใช้ต้องเปิดเอง · *เปรียบเทียบ:* เหมือนเมนูชุดมาตรฐานที่ไม่รวมจานพิเศษ ต้องสั่งเพิ่มเอง

#### ขั้นที่ 6: สร้างโฟลเดอร์ lab41

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์และไฟล์สำรองของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab41
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ว่างชื่อ lab41 ไว้เก็บสคริปต์และไฟล์สำรองของบทนี้
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab41`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab41 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab41`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 7: สำรอง config.yaml ก่อนแก้

1. **ทำไปเพื่ออะไร:** ขั้นที่ 10 จะแก้ config.yaml และ `enable` คืนค่าเดิมเป๊ะไม่ได้ จึงสำรองไว้คืนในขั้นที่ 13
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   copy D:\hermes-learn\hermes-data\config.yaml lab41\config.before.yaml
   ```

   **คำสั่งนี้ทำอะไร:** ก๊อป config.yaml ไปเก็บสำรองไว้ใน lab41 เพื่อคืนค่าเดิมได้ในขั้นที่ 13
4. **อธิบาย:** `copy <ต้นทาง> <ปลายทาง>` = คัดลอกไฟล์ของ Windows · ต้นทางเป็น path เต็มของไฟล์ใน hermes-data (bind mount บท 13) · ปลายทาง `lab41\config.before.yaml` เป็น path แบบสัมพัทธ์ (นับจากโฟลเดอร์ปัจจุบัน hermes-docker) · ไม่มีช่องว่างใน path จึงไม่ต้องใส่เครื่องหมายคำพูด · เปลี่ยนอะไร: มีไฟล์สำรองใน `lab41` · config.yaml ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows (คำสั่ง Windows)
   ```text
           1 file(s) copied.
   ```
6. **ถ้า error:** `The system cannot find the file specified.` = path ของ config.yaml ผิด · `The system cannot find the path specified.` = ยังไม่ได้สร้าง `lab41` (ขั้นที่ 6) · undo: `del lab41\config.before.yaml`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-data\config.yaml (platform_toolsets) → lab41\config.before.yaml
   - ① **CMD (cmd.exe) → hermes-data\config.yaml (platform_toolsets)** (อ่านไฟล์ต้นทาง): CMD (cmd.exe) → hermes-data\config.yaml (platform_toolsets)
   - ② **hermes-data\config.yaml (platform_toolsets) → lab41\config.before.yaml** (เขียนสำเนา): hermes-data\config.yaml (platform_toolsets) → lab41\config.before.yaml

#### ขั้นที่ 8: เขียน resolve.py (ไล่ตะแกรงทีละชั้น)

1. **ทำไปเพื่ออะไร:** ให้โค้ดตัวจริงของ Hermes บอกว่าจาก config.yaml กลายเป็น tools[] กี่ตัวในแต่ละชั้น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab41\resolve.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์ resolve.py แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab41\resolve.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # resolve.py: ไล่ทางจาก platform_toolsets ใน config.yaml ไปจนเป็นรายชื่อ tool ที่ส่งให้ model (บท 41)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab41\resolve.py
   # ไม่ส่งอะไรออกอินเทอร์เน็ต ไม่แก้ไฟล์
   import sys

   sys.path.insert(0, "/opt/hermes")
   from hermes_cli.env_loader import load_hermes_dotenv

   load_hermes_dotenv()
   from hermes_cli.config import load_config
   from tools.registry import registry
   from tools.schemas import get_tool_definitions
   from tools.toolsets import TOOLSETS, _get_platform_tools, resolve_toolset

   cfg = load_config()
   print("1 config.yaml : platform_toolsets.cli =", cfg["platform_toolsets"]["cli"])

   enabled = sorted(_get_platform_tools(cfg, "cli"))           # ชื่อ toolset ที่เปิดบน cli
   print(f"2 toolsets   : {len(enabled)} -> {', '.join(enabled)}")

   print("3 resolve    : web =", resolve_toolset("web"))
   print("               debugging =", TOOLSETS["debugging"]["includes"], "->", resolve_toolset("debugging"))
   print(f"               hermes-cli = {len(resolve_toolset('hermes-cli'))} tools")

   asked = set()
   for ts in enabled:
       asked.update(resolve_toolset(ts))
   passed = {d["function"]["name"] for d in registry.get_definitions(asked, quiet=True)}
   defs = get_tool_definitions(enabled_toolsets=enabled, quiet_mode=True)
   sent = sorted(d["function"]["name"] for d in defs)
   print(f"4 tool names : {len(asked)} asked -> {len(passed)} pass check_fn -> {len(sent)} sent")
   print("  check_fn x  :", ", ".join(sorted(asked - passed)))
   print("  deferred    :", ", ".join(sorted(passed - set(sent))))
   print("  sent        :", ", ".join(sent))
   print("  web_search? :", "web_search" in sent)

   only = get_tool_definitions(enabled_toolsets=["terminal", "file"], quiet_mode=True)
   print("5 -t terminal,file ->", ", ".join(sorted(d["function"]["name"] for d in only)))
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# resolve.py ...` | คอมเมนต์: ไม่ต่อเน็ต ไม่แก้ไฟล์ | - |
   | 6-9 | `sys.path.insert / load_hermes_dotenv()` | หาโค้ดของ Hermes และโหลด .env (check_fn บางตัวดู key) | บท 40 |
   | 10-13 | `from ... import load_config, registry, get_tool_definitions, TOOLSETS, _get_platform_tools, resolve_toolset` | ของจริง 5 ชิ้นที่ gateway ใช้เลือก tool | `tools/toolsets.py`, `tools/schemas.py` |
   | 15-16 | `cfg = load_config()` | อ่าน config.yaml (ทาบบนค่าตั้งต้น บท 34) แล้วพิมพ์ `platform_toolsets.cli` | ค่าตั้งต้น `hermes-cli` |
   | 18-19 | `_get_platform_tools(cfg, "cli")` | แปลงเป็นชื่อ toolset ที่เปิดบน cli | `tools/toolsets.py:928` · gateway เรียกแบบเดียวกันทุก turn (`gateway/run_turn.py:401`) |
   | 21-23 | `resolve_toolset("web") / ("debugging") / ("hermes-cli")` | ตัวอย่างการแตกกลุ่ม: กลุ่มธรรมดา, กลุ่มที่มี includes, ชุดใหญ่ | `TOOLSETS` `tools/toolsets.py:90` |
   | 25-27 | `asked.update(resolve_toolset(ts))` | รวมชื่อ tool จากทุกกลุ่มที่เปิด | - |
   | 28-31 | `registry.get_definitions / get_tool_definitions` | นับ 2 ชั้น: หลัง check_fn และรายการสุดท้าย (หลัง Tool Search) | `tools/schemas.py:102` |
   | 32-36 | `print(...)` | พิมพ์จำนวนแต่ละชั้น ชื่อที่ถูกตัด ชื่อที่ถูกซ่อน และรายการสุดท้าย | - |
   | 37-38 | `get_tool_definitions(enabled_toolsets=["terminal", "file"])` | จำลอง `-t terminal,file` (เลือกกลุ่มเฉพาะครั้งนี้ ไม่แตะ config.yaml) | flag `-t` `hermes_cli/_parser.py:179` |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab41\resolve.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab41\resolve.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab41\resolve.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab41\resolve.py** (คุณวางโค้ดแล้ว Save): VS Code → lab41\resolve.py

#### ขั้นที่ 9: รัน resolve.py (ก่อนแก้) 📋

1. **ทำไปเพื่ออะไร:** เห็นตะแกรง 4 ชั้น: config → 17 กลุ่ม → 27 ชื่อ → 22 ผ่าน check_fn → 19 ตัวในคำขอ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab41\resolve.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน resolve.py ใน container ให้ Hermes นับว่า tool เหลือกี่ตัวหลังผ่านตะแกรงแต่ละชั้น
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container ทาง stdin (บท 30) · `-u hermes` = รันเป็น user hermes ให้อ่าน .env และ config.yaml ได้ (บท 32) · **toolset** (ชื่อกลุ่มของ tool) นิยามใน `TOOLSETS` (`tools/toolsets.py:90`) แต่ละกลุ่มมี `tools` ของตัวเอง และ `includes` = กลุ่มอื่นที่รวมเข้ามา · **Tool Search** (การซ่อน tool ที่ไม่ค่อยใช้ไว้หลัง tool ค้นหา 3 ตัว เพื่อให้คำขอสั้น) ทำเป็นชั้นสุดท้าย (`tools/schemas.py:361-378`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่ต่อเน็ต
   **สรุปผลใน 1 ประโยค:** จากชุด hermes-cli ได้ 17 กลุ่ม แตกได้ 27 ชื่อ check_fn ตัดเหลือ 22 แล้ว Tool Search ซ่อน 6 ตัวและเพิ่มสะพาน 3 ตัว ได้ 19 ตัวที่ส่งให้ Claude
   ```text
   1 config.yaml : platform_toolsets.cli = ['hermes-cli']
   2 toolsets   : 17 -> browser, clarify, code_execution, computer_use, connections, cronjob, delegation, file, image_gen, memory, session_search, skills, terminal, todo, tts, vision, web
   3 resolve    : web = ['web_extract', 'web_search']
                  debugging = ['web', 'file'] -> ['patch', 'process_manage', 'read_file', 'search_files', 'terminal', 'web_extract', 'web_search', 'write_file']
                  hermes-cli = 41 tools
   4 tool names : 27 asked -> 22 pass check_fn -> 19 sent
     check_fn x  : browser_cdp, browser_dialog, computer_use, cronjob_manage, image_generate
     deferred    : browser_vault, manage_connections, process_manage, session_search, text_to_speech, todo_list
     sent        : browser_exec, clarify, delegate_task, execute_code, memory, patch, read_file, search_files, skill_manage, skill_view, skills_list, terminal, tool_call, tool_describe, tool_search, vision_analyze, web_extract, web_search, write_file
     web_search? : True
   5 -t terminal,file -> patch, read_file, search_files, terminal, tool_call, tool_describe, tool_search, write_file
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `1 config.yaml : platform_toolsets.cli = ['hermes-cli']` | ชั้น 1: ค่าใน config.yaml | ✅ ต้องเหมือน | เหมือนขั้นที่ 4 (YAML อ่านเป็น list ของ python) |
   | 2 | `2 toolsets   : 17` | ชั้น 1: แปลงเป็น 17 กลุ่มที่เปิด | ✅ ต้องเหมือน | `_get_platform_tools()` `tools/toolsets.py:928` · ตรงกับ ✓ 17 บรรทัดในขั้นที่ 5 |
   | 3 | `debugging = ['web', 'file']` | ตัวอย่าง includes | ✅ ต้องเหมือน | debugging มี terminal, process_manage ของตัวเอง + แตก web และ file = 8 ชื่อ |
   | 4 | `hermes-cli = 41 tools` | ชุดใหญ่มี 41 ชื่อ | ✅ ต้องเหมือน | แต่ไม่ได้ใช้ตรง ๆ: ถูกแตกเป็นกลุ่มก่อน กลุ่มที่ปิดตั้งต้นจึงหลุดไป |
   | 5 | `4 tool names : 27 asked -> 22 pass check_fn -> 19 sent` | ชั้น 2-4 ในบรรทัดเดียว | ≈ ใกล้เคียง | 27 ชื่อ → ตัด 5 → ซ่อน 6 เพิ่ม 3 = 19 |
   | 6 | `check_fn x  : browser_cdp` | ตัวที่ check_fn ไม่ผ่าน | ≈ ใกล้เคียง | ไม่มี browser / ไม่มี key ใน container (บท 40) |
   | 7 | `deferred    : browser_vault` | 6 ตัวที่ถูกซ่อน | ✅ ต้องเหมือน | อยู่ในรายการ `tools.tool_search.defer` (`hermes_cli/config_defaults.py:1960`) model เรียกผ่านสะพานได้ (บท 42) |
   | 8 | `tool_call, tool_describe, tool_search` | สะพาน 3 ตัวของ Tool Search | ✅ ต้องเหมือน | เพิ่มเข้ามาเมื่อมี tool ถูกซ่อน (`tools/deferral.py:647`) |
   | 9 | `web_search? : True` | web_search อยู่ในรายการ | ✅ ต้องเหมือน | หลังขั้นที่ 10 จะเป็น False |
   | 10 | `5 -t terminal,file ->` | จำลอง flag `-t terminal,file` | ✅ ต้องเหมือน | เลือกกลุ่มเฉพาะครั้งนั้น ไม่ผ่าน config.yaml · process_manage ถูกซ่อน จึงยังมีสะพาน 3 ตัว |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `ModuleNotFoundError` = ลืมบรรทัด `sys.path.insert` · `the input device is not a TTY` = ลืม `-T` · `KeyError: 'platform_toolsets'` = config.yaml ไม่มีหมวดนี้ (ไม่ควรเกิดกับไฟล์ที่ seed บท 21) · ตัวเลขชั้น check_fn ต่าง = ปกติถ้าคุณตั้ง key ของบริการอื่นไว้ (บท 40)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab41\resolve.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\config.yaml (platform_toolsets) → _get_platform_tools() → resolve_toolset() → get_tool_definitions()
   - ① **CMD (cmd.exe) → lab41\resolve.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab41\resolve.py
   - ② **lab41\resolve.py → docker compose (CLI)** (compose รับ stdin): lab41\resolve.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → hermes-data\config.yaml (platform_toolsets)** (load_config() อ่าน config.yaml): ผ่าน bind mount (บท 34)
   - ⑤ **python3 ใน container (user hermes) → _get_platform_tools()** (ชื่อ toolset ที่เปิดบน cli): config.yaml ไม่ได้เก็บรายชื่อ tool แต่เก็บชื่อกลุ่ม Hermes ต้องแปลงชื่อกลุ่มทุกครั้งที่สร้างรายการ tool ให้ model · *เปรียบเทียบ:* เหมือนผู้จัดการอ่านใบสั่งสาขาแล้วรู้ว่าวันนี้เปิดแผนกไหนบ้าง
   - ⑥ **_get_platform_tools() → resolve_toolset()** (แตกกลุ่มเป็นชื่อ tool): กลุ่มหนึ่งรวมกลุ่มอื่นได้ เช่น debugging รวม web กับ file ฟังก์ชันนี้แตกซ้อนลงไปจนได้ชื่อ tool จริง และกันวนไม่รู้จบด้วยการจำว่าเคยแตกกลุ่มไหนแล้ว · *เปรียบเทียบ:* เหมือนแตกเมนูชุดออกเป็นจาน ถ้าชุดมีชุดย่อยก็แตกต่อ
   - ⑦ **resolve_toolset() → get_tool_definitions()** (คัดด้วย check_fn + Tool Search): ชื่อที่ได้ยังไม่ใช่รายการสุดท้าย: ตัวที่ใช้ไม่ได้ในเครื่องนี้ถูกตัด และตัวที่ไม่ค่อยใช้ถูกซ่อนหลัง tool ค้นหา 3 ตัว เพื่อให้คำขอสั้นลง · *เปรียบเทียบ:* เหมือนพิมพ์เมนูหน้าแรก: ตัดจานที่วันนี้ทำไม่ได้ จานที่ไม่ค่อยสั่งย้ายไปเล่มเต็ม
   - ⑧ **get_tool_definitions() → CMD (cmd.exe)** (ผลกลับมาที่จอ): get_tool_definitions() → CMD (cmd.exe)

#### ขั้นที่ 10: ปิดกลุ่ม web ด้วย hermes tools disable 📋

1. **ทำไปเพื่ออะไร:** เปลี่ยนชั้นแรกของตะแกรง แล้วดูว่า Hermes เขียนอะไรลง config.yaml
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes tools disable web
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง Hermes ปิด tool กลุ่ม web (ค้นเว็บ) ซึ่ง Hermes จะเขียน config.yaml ใหม่
4. **อธิบาย:** `disable web` = ปิด toolset ชื่อ `web` บน platform cli (เปลี่ยน platform ด้วย `--platform telegram` ฯลฯ) · ชื่อที่ใช้ได้ = ชื่อในคอลัมน์ที่ 3 ของขั้นที่ 5 · Hermes อ่านกลุ่มที่เปิดอยู่ ลบ web ออก แล้วบันทึกเป็น**รายการกลุ่ม** แทน `hermes-cli` (`_apply_toolset_change()` `hermes_cli/tools_config_mcp.py:157` → `_save_platform_tools()` `hermes_cli/tools_config.py:376`) · บันทึกด้วยการเขียน config.yaml ใหม่ทั้งไฟล์ (บท 34) จึงมีค่าตั้งต้นอื่นเพิ่มเข้าไปด้วย · **เปลี่ยนอะไร: config.yaml ใน hermes-data** · คำขอใหม่ (session ใหม่) ไม่มี web_search / web_extract แล้ว
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6)
   **สรุปผลใน 1 ประโยค:** Hermes ปิดกลุ่ม web ของ platform cli และบันทึกลง config.yaml แล้ว
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   ✓ Disabled: web
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `⚠ install out of sync` | คำเตือนของ image | ✅ ต้องเหมือน | ไม่เกี่ยวกับบทนี้ (บท 21) |
   | 2 | `✓ Disabled: web` | ปิดสำเร็จ | ✅ ต้องเหมือน | `tools_disable_enable_command()` `hermes_cli/tools_config_mcp.py:248` · บันทึกแล้ว ดูในขั้นที่ 11 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `Unknown toolset 'webb'` = พิมพ์ชื่อผิด ดูชื่อจากขั้นที่ 5 · undo: ขั้นที่ 13 (คืนไฟล์สำรอง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes tools (list / disable) → _get_platform_tools() → hermes-data\config.yaml (platform_toolsets)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes tools (list / disable)** (exec ผ่าน shim เป็น user hermes): docker compose (CLI) → hermes tools (list / disable)
   - ③ **hermes tools (list / disable) → _get_platform_tools()** (อ่านกลุ่มที่เปิดอยู่ แล้วลบ web): `_apply_toolset_change()` `hermes_cli/tools_config_mcp.py:157`
   - ④ **_get_platform_tools() → hermes-data\config.yaml (platform_toolsets)** (เขียน config.yaml ใหม่ทั้งไฟล์): Hermes ไม่ได้เขียนว่า "ปิด web" ไว้ที่ไหน แต่เขียนรายการกลุ่มที่ยังเปิดทั้งหมดแทนชุดใหญ่ ค่า hermes-cli จึงหายไปจากไฟล์ · *เปรียบเทียบ:* เหมือนเปลี่ยนใบสั่งสาขาจาก "เมนูชุดมาตรฐาน" เป็นรายการแผนกที่เขียนทีละบรรทัด
   - ⑤ **hermes-data\config.yaml (platform_toolsets) → CMD (cmd.exe)** (ข้อความยืนยัน): hermes-data\config.yaml (platform_toolsets) → CMD (cmd.exe)

#### ขั้นที่ 11: ดู config.yaml หลังปิด web 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า `[hermes-cli]` ถูกแทนด้วยรายการกลุ่มที่ไม่มี web
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /n /b /l /i /c:"platform_toolsets:" /c:"  cli: [" D:\hermes-learn\hermes-data\config.yaml
   ```

   **คำสั่งนี้ทำอะไร:** ค้นไฟล์ config.yaml อีกรอบ ดูว่าบรรทัด cli เปลี่ยนไปยังไงหลังปิด web (อ่านอย่างเดียว)
4. **อธิบาย:** คำสั่งเดียวกับขั้นที่ 4 (กดลูกศรขึ้นหาได้) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6)
   **สรุปผลใน 1 ประโยค:** ค่า [hermes-cli] หายไป กลายเป็นรายการ 16 กลุ่มที่ไม่มี web และหมวดเลื่อนไปบรรทัด 1235 เพราะไฟล์ถูกเขียนใหม่ทั้งไฟล์
   ```text
   1235:platform_toolsets:
   1236:  cli: [browser, clarify, code_execution, computer_use, connections, cronjob, delegation, file, image_gen, memory, session_search, skills, terminal, todo, tts, vision]
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `1235:platform_toolsets:` | หมวดเดิม แต่เลื่อนจาก 1192 → 1235 | ≈ ใกล้เคียง | ไฟล์ถูกเขียนใหม่ทั้งไฟล์และเติมค่าตั้งต้นที่ยังไม่มีเข้าไป (บท 34) |
   | 2 | `cli: [browser, clarify, code_execution` | รายการกลุ่มเรียงตามตัวอักษร แทนชุด hermes-cli | ✅ ต้องเหมือน | `_save_platform_tools()` `hermes_cli/tools_config.py:376` |
   | 3 | `tts, vision]` | ท้ายรายการไม่มี web (ควรอยู่หลัง vision) | ✅ ต้องเหมือน | 16 กลุ่ม = 17 − web |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ยังเป็น `[hermes-cli]` = ขั้นที่ 10 ไม่สำเร็จ แปะผลขั้นที่ 10
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → findstr (Windows) → hermes-data\config.yaml (platform_toolsets)
   - ① **CMD (cmd.exe) → findstr (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → findstr (Windows)
   - ② **findstr (Windows) → hermes-data\config.yaml (platform_toolsets)** (อ่านไฟล์ผ่าน bind mount): findstr (Windows) → hermes-data\config.yaml (platform_toolsets)
   - ③ **hermes-data\config.yaml (platform_toolsets) → CMD (cmd.exe)** (บรรทัดที่เจอขึ้นจอ): hermes-data\config.yaml (platform_toolsets) → CMD (cmd.exe)

#### ขั้นที่ 12: รัน resolve.py อีกครั้ง (หลังปิด web) 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า web_search หายจากรายการที่จะส่งให้ Claude
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab41\resolve.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน resolve.py อีกรอบ ดูว่า tool ค้นเว็บหายไปจากรายการที่ส่งให้ Claude จริง
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container ทาง stdin (บท 30) · `-u hermes` = รันเป็น user hermes ให้อ่าน .env และ config.yaml ได้ (บท 32) · สคริปต์เดิม ไม่ต้องแก้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่ต่อเน็ต
   **สรุปผลใน 1 ประโยค:** ไม่มี web แล้ว: เหลือ 16 กลุ่ม 25 ชื่อ และส่งให้ Claude 17 ตัว web_search หายไป
   ```text
   1 config.yaml : platform_toolsets.cli = ['browser', 'clarify', 'code_execution', 'computer_use', 'connections', 'cronjob', 'delegation', 'file', 'image_gen', 'memory', 'session_search', 'skills', 'terminal', 'todo', 'tts', 'vision']
   2 toolsets   : 16 -> browser, clarify, code_execution, computer_use, connections, cronjob, delegation, file, image_gen, memory, session_search, skills, terminal, todo, tts, vision
   3 resolve    : web = ['web_extract', 'web_search']
                  debugging = ['web', 'file'] -> ['patch', 'process_manage', 'read_file', 'search_files', 'terminal', 'web_extract', 'web_search', 'write_file']
                  hermes-cli = 41 tools
   4 tool names : 25 asked -> 20 pass check_fn -> 17 sent
     check_fn x  : browser_cdp, browser_dialog, computer_use, cronjob_manage, image_generate
     deferred    : browser_vault, manage_connections, process_manage, session_search, text_to_speech, todo_list
     sent        : browser_exec, clarify, delegate_task, execute_code, memory, patch, read_file, search_files, skill_manage, skill_view, skills_list, terminal, tool_call, tool_describe, tool_search, vision_analyze, write_file
     web_search? : False
   5 -t terminal,file -> patch, read_file, search_files, terminal, tool_call, tool_describe, tool_search, write_file
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `2 toolsets   : 16` | เหลือ 16 กลุ่ม | ✅ ต้องเหมือน | ตรงกับรายการใน config.yaml ขั้นที่ 11 |
   | 2 | `4 tool names : 25 asked -> 20 pass check_fn -> 17 sent` | ทุกชั้นลดลง 2 (web_search, web_extract) | ≈ ใกล้เคียง | check_fn และ Tool Search ทำงานเหมือนเดิม |
   | 3 | `web_search? : False` | web_search ไม่อยู่ในรายการแล้ว | ✅ ต้องเหมือน | model ในแชตใหม่ไม่รู้ว่ามี tool ค้นเว็บ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `web_search? : True` = config.yaml ยังไม่ถูกแก้ ดูขั้นที่ 11
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab41\resolve.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\config.yaml (platform_toolsets) → _get_platform_tools() → resolve_toolset() → get_tool_definitions()
   - ① **CMD (cmd.exe) → lab41\resolve.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab41\resolve.py
   - ② **lab41\resolve.py → docker compose (CLI)** (compose รับ stdin): lab41\resolve.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → hermes-data\config.yaml (platform_toolsets)** (load_config() อ่าน config.yaml): ผ่าน bind mount (บท 34)
   - ⑤ **python3 ใน container (user hermes) → _get_platform_tools()** (ชื่อ toolset ที่เปิดบน cli): config.yaml ไม่ได้เก็บรายชื่อ tool แต่เก็บชื่อกลุ่ม Hermes ต้องแปลงชื่อกลุ่มทุกครั้งที่สร้างรายการ tool ให้ model · *เปรียบเทียบ:* เหมือนผู้จัดการอ่านใบสั่งสาขาแล้วรู้ว่าวันนี้เปิดแผนกไหนบ้าง
   - ⑥ **_get_platform_tools() → resolve_toolset()** (แตกกลุ่มเป็นชื่อ tool): กลุ่มหนึ่งรวมกลุ่มอื่นได้ เช่น debugging รวม web กับ file ฟังก์ชันนี้แตกซ้อนลงไปจนได้ชื่อ tool จริง และกันวนไม่รู้จบด้วยการจำว่าเคยแตกกลุ่มไหนแล้ว · *เปรียบเทียบ:* เหมือนแตกเมนูชุดออกเป็นจาน ถ้าชุดมีชุดย่อยก็แตกต่อ
   - ⑦ **resolve_toolset() → get_tool_definitions()** (คัดด้วย check_fn + Tool Search): ชื่อที่ได้ยังไม่ใช่รายการสุดท้าย: ตัวที่ใช้ไม่ได้ในเครื่องนี้ถูกตัด และตัวที่ไม่ค่อยใช้ถูกซ่อนหลัง tool ค้นหา 3 ตัว เพื่อให้คำขอสั้นลง · *เปรียบเทียบ:* เหมือนพิมพ์เมนูหน้าแรก: ตัดจานที่วันนี้ทำไม่ได้ จานที่ไม่ค่อยสั่งย้ายไปเล่มเต็ม
   - ⑧ **get_tool_definitions() → CMD (cmd.exe)** (ผลกลับมาที่จอ): get_tool_definitions() → CMD (cmd.exe)

#### ขั้นที่ 13: คืน config.yaml จากไฟล์สำรอง

1. **ทำไปเพื่ออะไร:** กลับไปใช้ `[hermes-cli]` แบบเดิม (enable web ได้รายการกลุ่ม ไม่ได้ชุดใหญ่คืน)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   copy /y lab41\config.before.yaml D:\hermes-learn\hermes-data\config.yaml
   ```

   **คำสั่งนี้ทำอะไร:** ก๊อปไฟล์สำรองกลับไปทับ config.yaml ให้กลับเป็นแบบเดิม
4. **อธิบาย:** `copy /y` = คัดลอกทับไฟล์เดิมโดยไม่ถาม (y = yes) · ทิศกลับกับขั้นที่ 7 · ทำไมไม่ใช้ `hermes tools enable web`: ใน cloud ลองแล้วได้ `cli: [browser, ..., vision, web]` ซึ่งใช้งานได้เหมือนกันแต่ไม่ใช่ `[hermes-cli]` (กลุ่มที่ออกใหม่ในอนาคตจะไม่ถูกเพิ่มให้อัตโนมัติแบบเดียวกัน) · gateway อ่าน config.yaml ใหม่ทุก turn ไม่ต้อง restart · **เปลี่ยนอะไร: config.yaml กลับเป็นไฟล์ก่อนขั้นที่ 10**
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows (คำสั่ง Windows)
   ```text
           1 file(s) copied.
   ```
6. **ถ้า error:** `Access is denied.` = ไฟล์ถูกเปิดค้างในโปรแกรมอื่น ปิดแล้วลองใหม่ · `The system cannot find the file specified.` = ไม่มีไฟล์สำรอง (ข้ามขั้นที่ 7) ให้ใช้ `docker compose exec hermes hermes tools enable web` แทน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab41\config.before.yaml → hermes-data\config.yaml (platform_toolsets)
   - ① **CMD (cmd.exe) → lab41\config.before.yaml** (อ่านไฟล์สำรอง): CMD (cmd.exe) → lab41\config.before.yaml
   - ② **lab41\config.before.yaml → hermes-data\config.yaml (platform_toolsets)** (เขียนทับ config.yaml): ผ่าน bind mount container เห็นไฟล์ใหม่ทันที

#### ขั้นที่ 14: ยืนยันว่าคืนค่าแล้ว 📋

1. **ทำไปเพื่ออะไร:** เช็กว่า config.yaml กลับเป็นแบบเดิมจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /n /b /l /i /c:"platform_toolsets:" /c:"  cli: [" D:\hermes-learn\hermes-data\config.yaml
   ```

   **คำสั่งนี้ทำอะไร:** ค้นไฟล์ config.yaml อีกรอบ เช็กว่ากลับเป็น [hermes-cli] เหมือนเดิมแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** คำสั่งเดียวกับขั้นที่ 4 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6)
   **สรุปผลใน 1 ประโยค:** config.yaml กลับเป็น [hermes-cli] ที่บรรทัดเดิม เหมือนขั้นที่ 4
   ```text
   1192:platform_toolsets:
   1193:  cli: [hermes-cli]
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `1192:platform_toolsets:` | เลขบรรทัดกลับเป็นแบบเดิม | ≈ ใกล้เคียง | เพราะทั้งไฟล์คือไฟล์สำรองจากขั้นที่ 7 |
   | 2 | `1193:  cli: [hermes-cli]` | กลับเป็นชุดมาตรฐาน | ✅ ต้องเหมือน | ค่าตั้งต้นที่ขั้นที่ 10 เติมเข้าไปก็หายไปด้วย (ไม่มีผล เพราะเป็นค่าเดียวกับค่าตั้งต้นในโค้ด บท 34) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ยังเป็นรายการยาว = ขั้นที่ 13 ไม่สำเร็จ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → findstr (Windows) → hermes-data\config.yaml (platform_toolsets)
   - ① **CMD (cmd.exe) → findstr (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → findstr (Windows)
   - ② **findstr (Windows) → hermes-data\config.yaml (platform_toolsets)** (อ่านไฟล์ผ่าน bind mount): findstr (Windows) → hermes-data\config.yaml (platform_toolsets)
   - ③ **hermes-data\config.yaml (platform_toolsets) → CMD (cmd.exe)** (บรรทัดที่เจอขึ้นจอ): hermes-data\config.yaml (platform_toolsets) → CMD (cmd.exe)

#### ขั้นที่ 15: กลับไปที่ repo บทเรียน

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

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน** · **ลำดับ merge:** PR #84 (บท 40) → PR นี้ (บท 41) เพราะต่อ branch กัน

#### ขั้นที่ 16: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 41 ที่ยังอยู่ใน PR #85
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 85
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `claude/project-thread-v5sn7e-41` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 41 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-v5sn7e-41'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 17: เปิดเว็บบทเรียนดูบท 41

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/41-toolsets.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 18: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 85` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 19: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 85
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 20: merge บท 41

1. **ทำไปเพื่ออะไร:** รวมบท 41 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 85 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 41 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 41 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#85 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 21: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 41 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 22: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 41 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 41 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #85 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 23: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 24: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #85 ...`
6. **ถ้า error:** ไม่เห็น #85 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 25: ติด tag lesson-41

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-41 --target main --title "Lesson 41" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-41 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-41` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-41
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-41 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-41 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 26: build เว็บและ /v/41/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/41/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/41/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/41/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #83
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 27: ปิดเว็บบทเรียน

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

**(1) สิทธิ์ตามช่องทาง:** ห้องที่ Hermes หลายตัวคุยกัน หรือ endpoint ที่คนนอกเรียกได้ ควรมี toolset ของตัวเอง (แบบ `platform_toolsets`) เปิดเฉพาะที่จำเป็น เพราะ tool ที่ไม่ส่งให้ model คือ tool ที่ model ใช้ไม่ได้แน่นอน · **(2) ตั้งชื่อกลุ่มตามบทบาท:** ใน AI software factory agent แต่ละบทบาท (reviewer, coder, ops) = 1 ชุด toolset แบบ `debugging` ที่รวมกลุ่มย่อย · **(3) รายการสั้น = ถูกและแม่น:** tool ที่มีมาก (MCP หลายร้อยตัว) ใช้แนวคิด Tool Search ซ่อนไว้หลังตัวค้นหา · **(4) ค่าตั้งเป็นรายการชัดเจน:** Hermes บันทึกรายการกลุ่มแทนชุดใหญ่ และจำว่าผู้ใช้เคยเห็นกลุ่มไหน (`known_builtin_toolsets`) เพื่อแยกกลุ่มใหม่ออกจากกลุ่มที่ผู้ใช้ตั้งใจปิด

## 9. Quiz

ค่าตั้งต้น `platform_toolsets.cli` ใน config.yaml คืออะไร
   - รายชื่อ tool 68 ตัว
   - ว่าง
   - **`[hermes-cli]` (ชุดของ platform)**
   - `[web, terminal]`
   (findstr ขั้นที่ 4 · ชุด `hermes-cli` `tools/toolsets.py:214`)
`resolve_toolset("debugging")` ได้ web_search มาด้วยเพราะอะไร
   - บังเอิญ
   - **debugging มี `includes=["web", "file"]` จึงแตกกลุ่ม web เข้ามา**
   - web เปิดตลอด
   - check_fn
   (`tools/toolsets.py:187`, `:389`)
ทำไม todo_list ไม่อยู่ใน `sent` ของ resolve.py ทั้งที่ check_fn ผ่าน
   - กลุ่ม todo ปิดอยู่
   - ชื่อซ้ำ
   - Anthropic ไม่รับ
   - **อยู่ในรายการ defer จึงถูกซ่อนหลัง tool_search / tool_call**
   (`hermes_cli/config_defaults.py:1960`, `tools/deferral.py:647`)
หลัง `hermes tools disable web` config.yaml เปลี่ยนยังไง
   - **`[hermes-cli]` ถูกแทนด้วยรายการกลุ่มที่ยังเปิด (ไม่มี web) และไฟล์ถูกเขียนใหม่ทั้งไฟล์**
   - เพิ่มบรรทัด `web: off`
   - ลบไฟล์
   - ไม่เปลี่ยน แค่จำในหน่วยความจำ
   (`_save_platform_tools()` `hermes_cli/tools_config.py:376` · ขั้นที่ 11)
ทำไมคำขอจาก `hermes chat -q` ในบท 36 มี 18 ตัว แต่ resolve.py นับได้ 19
   - mock server ตัด
   - นับผิด
   - **oneshot ไม่มีคนรอตอบ จึงตัด clarify ออก**
   - Tool Search ปิดใน oneshot
   (`ONESHOT_DISABLED_TOOLSETS` `agent/oneshot_footprint.py:30`)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #85
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #85, tag `lesson-41`, `/v/41/` เปิดได้, ปิด issue #83

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋) โดยเฉพาะ `copy` และ `findstr /b /l`
- session ที่เปิดค้างอยู่ก่อน disable จะเห็นรายการ tool ใหม่เมื่อไร (tools[] freeze ใน `agent/tool_snapshot.py`) ยังไม่ยืนยัน · บทนี้ยืนยันเฉพาะคำขอใหม่
- การเรียก tool ที่ถูกซ่อนผ่าน `tool_search` / `tool_call` เรียนในบท 42

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| toolset (กลุ่มของ tool) | ชื่อกลุ่มที่รวม tool หลายตัวไว้ด้วยกัน เช่น `web` = web_search + web_extract ใช้เปิด/ปิดทีละกลุ่ม นิยามอยู่ใน `TOOLSETS` (`tools/toolsets.py`) และกลุ่มหนึ่งรวมกลุ่มอื่นได้ด้วย `includes` | เหมือนแผนกในครัว เปิดแผนกของทอด ก็ได้พ่อครัวของทอดทุกคน |
| platform bundle (`hermes-cli`, `hermes-telegram`) | toolset ชุดใหญ่ที่ตั้งไว้ให้แต่ละช่องทางคุย (platform) เช่น `hermes-cli` = tool หลักทั้งหมด 41 ชื่อ เป็นค่าตั้งต้นใน `platform_toolsets` ของ config.yaml | เหมือนเมนูชุดสำเร็จที่ร้านจัดไว้ให้แต่ละสาขา |
| `platform_toolsets` (ค่าตั้งใน config.yaml) | หมวดใน config.yaml ที่บอกว่า platform ไหนเปิด toolset อะไร เช่น `cli: [hermes-cli]` · `hermes tools disable/enable` เขียนหมวดนี้ใหม่เป็นรายการแยกทีละกลุ่ม | เหมือนใบสั่งของแต่ละสาขาว่าเปิดแผนกไหนบ้าง |
| resolve toolset (แตกกลุ่มเป็นชื่อ tool) | `resolve_toolset(name)` แตก toolset และ `includes` ซ้อน ๆ ลงไปจนเหลือรายชื่อ tool จริง แล้ว `_get_platform_tools()` รวมทุกกลุ่มที่เปิดบน platform ก่อนส่งให้ `get_tool_definitions()` | เหมือนแตกเมนูชุดออกเป็นรายการอาหารทีละจาน |
| Tool Search / deferred tool (tool ที่เลื่อนไว้) | tool ที่ไม่ค่อยใช้ (เช่น todo_list, session_search) ไม่ส่ง schema เต็มทุกคำขอ แต่ซ่อนหลัง 3 tool สะพาน `tool_search`, `tool_describe`, `tool_call` model ค้นแล้วค่อยเรียกผ่านสะพาน ประหยัด token ในส่วนต้นของคำขอ | เหมือนเมนูหน้าหลักมีแค่จานขายดี จานอื่นต้องถามพนักงานให้เปิดเล่มเต็ม |
| tool ที่ถูกตัดตามโหมด (`clarify` ใน oneshot) | บาง toolset ถูกตัดทิ้งตามสถานการณ์ เช่น `hermes chat -q` (oneshot) ไม่มีคนรอตอบ จึงตัด `clarify` (tool ถามกลับผู้ใช้) ออก (`ONESHOT_DISABLED_TOOLSETS`) ทำให้คำขอในบท 36 มี 18 ตัว ไม่ใช่ 19 | เหมือนสั่งกลับบ้าน พนักงานไม่ถามซ้ำเพราะลูกค้าไม่ได้รออยู่ที่โต๊ะ |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [tool registry / ToolEntry (สมุดรายชื่อ tool)](40-tool-registry.md) (บท 40) · [check_fn (เช็กความพร้อมของ tool)](40-tool-registry.md) (บท 40) · [tool schema (การ์ดของ tool)](40-tool-registry.md) (บท 40) · [config.yaml](21-first-boot.md) (บท 21) · [ชั้นของค่าตั้ง (config layers)](34-config-order.md) (บท 34) · [one-shot (--oneshot)](23-first-chat.md) (บท 23)
<!-- glossary:end -->
