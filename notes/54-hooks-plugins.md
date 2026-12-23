# บท 54: hooks และ plugins

- Phase 5: State · บทที่ 5 · anatomy: `plugins` · shell: [CMD] (Hermes ทำงานใน container ผ่าน `docker compose exec`) · [Container] ไม่ต้องเข้า
- issue #114 · PR #115 · หน้าเว็บ `site/lessons/54-hooks-plugins.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> ผลตัวอย่างเป็นผลจริงจาก cloud (2026-12-23) กับ image v0.23.6 · **cloud ไม่มี API key จริง จึงใช้ mock server แทน Claude**: การโหลด hook/plugin การ block และ log เป็นของจริง แต่คำตอบและตัวเลข token เป็นของ mock
> **เรียก Claude จริง 9 ครั้ง** (แล็บหลัก 4, แบบฝึกเพิ่ม 5) · ท้ายบทแปะ `diff.md`, `tokens.md`, `score.md` ในข้อความเดียว · **ยังไม่ได้ทดสอบบน Windows**
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** 1 turn ที่มีจุดเสียบครบ 3 แบบ: **งานเข้า gateway** → **กริ่ง** (gateway hook) ดังและจด agent:start → **Claude** ขอใช้ tool → **ยาม** (shell hook) ถามก่อนว่าให้ผ่านไหม โดยดู**รายชื่อที่อนุญาต** → ผ่าน = รัน tool เช่น **shop_quote** จาก **plugin** ของเรา, ไม่ผ่าน = Claude ได้แค่เหตุผล → plugin จดผลหลังใช้ tool → ทุกอย่างมีใน **agent.log** → คุณดูตาราง token แล้วให้คะแนน

เส้นทางย่อ: gateway → กริ่ง → Claude → ยาม → allowlist → plugin → tools.jsonl → ตาราง token

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** · ผู้จัดการ (gateway) · **🔔 กริ่งหน้าประตู**ที่ดังและจดว่าใครเข้าออก แต่ห้ามการใช้ tool ไม่ได้ (gateway hook) · **🔌 เครื่องคิดเงิน**ที่ซื้อมาเสียบเพิ่ม (plugin) · **🛡️ ยามหน้าตู้เซฟ**ที่ตรวจก่อนทุกครั้ง (shell hook) · ใบเซ็นรับรองยามโดยเจ้าของร้าน (allowlist) · หัวหน้าเชฟ (Claude) · สมุดจดว่าใช้เครื่องมืออะไร (tools.jsonl) · บิลแยกรายการ (ตาราง token)

1. **สถานี 1 · งานเข้า:** คำถามลูกค้าจากไฟล์ .txt เข้า gateway เป็นห้องใหม่ · *ร้านอาหาร:* ลูกค้าเดินเข้าร้าน
2. **สถานี 2 · กริ่งดัง:** gateway เรียก <code>handle()</code> ใน handler.py · กริ่งแบบ agent:* แค่รับรู้และจด ห้ามใช้ tool ไม่ได้ · *ร้านอาหาร:* กริ่งหน้าประตู
3. **สถานี 3 · Claude เลือก tool:** tool จาก plugin อยู่หลัง tool_search จึงควรมีคำอังกฤษในคำอธิบาย ให้ค้นเจอ · *ร้านอาหาร:* เชฟมองหาเครื่องมือ
4. **สถานี 4 · ถามยามก่อน:** ถ้าชื่อ tool ตรง matcher Hermes ส่ง JSON เข้า guard.py แล้วรอคำตัดสิน · *ร้านอาหาร:* ยามหน้าตู้เซฟ
5. **สถานี 5 · ยามมีใบรับรองไหม:** ไม่มีชื่อใน allowlist = ข้ามยามแล้วทำงานต่อ ความลับจึงหลุดใน s3 · *ร้านอาหาร:* ยามที่ยังไม่ได้เซ็นสัญญา ไม่มีสิทธิ์ห้ามใคร
6. **สถานี 6 · tool ของเราทำงาน:** โค้ดใน plugin อ่านราคาจริงและคิดส่วนลด Claude ไม่ต้องคิดเลขเอง · *ร้านอาหาร:* เครื่องคิดเงินที่เสียบเพิ่ม
7. **สถานี 7 · จดหลังใช้ tool:** post_tool_call ถูกเรียกทุก tool แม้ tool ที่ถูกห้าม · *ร้านอาหาร:* สมุดจดการใช้เครื่องมือ
8. **สถานี 8 · จด log:** agent.log บอกว่ายามถูกข้ามหรือทำงาน · *ร้านอาหาร:* กล้องวงจรปิด
9. **สถานี 9 · ตาราง token + คะแนน:** เทียบ q1 กับ q2 และ s3 กับ s4 แล้วติ๊ก score.md · *ร้านอาหาร:* บิลแยกรายการ

### สถานีทีละสถานี

1. **gateway**
   - โปรแกรมทำอะไร: ทุกงานผ่านที่นี่ จึงเป็นจุดเรียก hook ทุกแบบ
   - 🍜 ในร้านอาหาร: ผู้จัดการร้าน
   - เห็นได้ที่: ขั้นที่ 8, 76 · โค้ด: `gateway/run_turn_setup_guard.py:144`
   - ของที่ถืออยู่ในมือ:

   ```text
   docker compose restart
   ```
2. **กริ่ง (gateway hook)**
   - โปรแกรมทำอะไร: HOOK.yaml บอกเหตุการณ์ handler.py บอกว่าทำอะไร · โหลดตอนเปิด gateway เท่านั้น
   - 🍜 ในร้านอาหาร: กริ่งหน้าประตู
   - เห็นได้ที่: ขั้นที่ 5-10, 36 · โค้ด: `gateway/hooks.py:66` · `gateway/hooks.py:77`
   - ของที่ถืออยู่ในมือ:

   ```text
   gateway:startup · agent:start · agent:end
   ```
3. **Claude**
   - โปรแกรมทำอะไร: เห็น tool ของ plugin เหมือน tool ปกติ · ถูกห้ามก็ได้เหตุผลกลับไปบอกคุณ
   - 🍜 ในร้านอาหาร: หัวหน้าเชฟ
   - เห็นได้ที่: ขั้นที่ 13, 20-21, 30-33 · โค้ด: `agent/tool_executor.py:676`
   - ของที่ถืออยู่ในมือ:

   ```text
   ไม่ทราบราคา → 193.5 บาท
   ```
4. **ยาม (shell hook)**
   - โปรแกรมทำอะไร: โปรแกรมภาษาอะไรก็ได้ รับ JSON ทาง stdin · ห้าม แก้ค่า หรือขอคนยืนยันได้ (plugin ก็ห้ามได้ ถ้าเสียบ `pre_tool_call`)
   - 🍜 ในร้านอาหาร: ยามหน้าตู้เซฟ
   - เห็นได้ที่: ขั้นที่ 25, 27, 29 · โค้ด: `agent/shell_hooks.py:647`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"action": "block", "message": "..."}
   ```
5. **allowlist**
   - โปรแกรมทำอะไร: คำสั่งที่เจ้าของอนุญาตแล้ว · ไม่มีชื่อ = ถูกข้ามเงียบ ๆ · แก้ไฟล์ยามทีหลังไม่มีใครถาม ต้องใช้ `hooks doctor`
   - 🍜 ในร้านอาหาร: ใบเซ็นรับรองยาม
   - เห็นได้ที่: ขั้นที่ 28, 34, 41-43, 70 · โค้ด: `agent/shell_hooks.py:154`
   - ของที่ถืออยู่ในมือ:

   ```text
   ✗ not allowlisted
   ```
6. **plugin**
   - โปรแกรมทำอะไร: plugin.yaml ประกาศ `register(ctx)` ลงทะเบียน · ต้อง enable เอง
   - 🍜 ในร้านอาหาร: เครื่องคิดเงินเสียบเพิ่ม
   - เห็นได้ที่: ขั้นที่ 14-20 · โค้ด: `hermes_cli/plugins_context.py:282`
   - ของที่ถืออยู่ในมือ:

   ```text
   shop_quote → 193.5
   ```
7. **tools.jsonl**
   - โปรแกรมทำอะไร: เขียนโดย hook ใน plugin หลังทุก tool
   - 🍜 ในร้านอาหาร: สมุดจดเครื่องมือ
   - เห็นได้ที่: ขั้นที่ 22, 35 · โค้ด: `hermes_cli/plugins.py:1127`
   - ของที่ถืออยู่ในมือ:

   ```text
   ok · blocked
   ```
8. **agent.log**
   - โปรแกรมทำอะไร: คำเตือนว่ายามถูกข้ามอยู่ใน log (agent.log และ errors.log) ไม่ขึ้นบนจอ
   - 🍜 ในร้านอาหาร: กล้องวงจรปิด
   - เห็นได้ที่: ขั้นที่ 38-40 · โค้ด: `agent/shell_hooks.py:185`
   - ของที่ถืออยู่ในมือ:

   ```text
   not allowlisted ... skipped
   ```
9. **ตาราง token**
   - โปรแกรมทำอะไร: plugin เพิ่มรอบ ยามแทบไม่เพิ่ม
   - 🍜 ในร้านอาหาร: บิลแยกรายการ
   - เห็นได้ที่: ขั้นที่ 21, 32, 37 · โค้ด: `tools/tool_search_catalog.py:176`
   - ของที่ถืออยู่ในมือ:

   ```text
   tokens.md
   ```

## 1. เป้าหมาย: บทนี้จะได้เรียนรู้อะไร

**เรื่องที่จะเข้าใจ**

- จุดเสียบ 3 แบบ: กริ่ง (รู้), plugin (เพิ่ม), ยาม (ห้าม)
- ทำไมต้องเปิดใช้และอนุญาตเอง
- ยามที่ไม่ได้รับอนุญาต = ไม่มียาม

**สิ่งที่จะลงมือทำเป็น**

- เขียน gateway hook ที่จดทุกงาน
- เขียน plugin ที่เพิ่ม tool คิดราคา
- เขียน shell hook ที่ห้ามอ่านไฟล์ลับ และทดสอบด้วย `hooks test`
- เก็บกวาดให้ Hermes กลับเหมือนเดิม

**ผลที่คาดว่าจะได้รับ: ทดลองแล้วจะเห็นอะไร และเอาไปใช้จริงยังไง**

| จากการทดลองในบทนี้ จะเห็นว่า | เอาไปใช้จริงยังไง |
|---|---|
| ขั้น 13 เทียบ 20: จากไม่ทราบ เป็น 193.5 บาท | ต่อ Hermes กับข้อมูลหรือระบบของบริษัทได้ |
| ขั้น 30 เทียบ 31: ตั้งแล้วยังหลุด จนกว่าจะอนุญาต | ตรวจระบบความปลอดภัยด้วยการลองจริง ไม่ใช่แค่ดูว่าตั้งค่าแล้ว |
| ขั้น 29: ทดสอบยามได้ฟรี | ทดสอบ hook ทุกครั้งที่แก้โดยไม่เสีย token |
| ขั้น 36: รู้ว่าใครเริ่มและจบงานเมื่อไร | ทำ dashboard หรือส่งแจ้งเตือนได้ |

**🔀 การทดลองแบบเทียบ 2 ทางในบทนี้** (ทายก่อนรัน แล้วเทียบกับแบบหลัก): ขั้น 20 เทียบขั้น 13: ถามราคาเดิมหลังเปิด plugin · ขั้น 31 เทียบขั้น 30: อนุญาต hook แล้วสั่งแบบเดิม · ขั้น 61 เทียบขั้น 59: ถามสต็อกเดิมใน --safe-mode

## 1.1 ความรู้ที่ต้องมีก่อน

บท 11 (compose), บท 25 (findstr), บท 38-41 (tool registry, Tool Search), บท 49 (--query-file, stream-json), บท 50 (<code>lab50\answer.py</code> กล่องที่ 27 ใช้เป็นทางลัด), บท 52 (skill เทียบกับ plugin)


## 2. ก่อนลงมือ: จุดเสียบ 3 แบบของ Hermes
### 2.1 hook กับ plugin คืออะไร
**hook** (ตะขอ) = จุดที่ Hermes ยอมเรียกโค้ดของเราเมื่อเกิดเหตุการณ์หนึ่ง · **plugin** (ส่วนเสริม) = โฟลเดอร์โค้ดที่เพิ่มของใหม่ให้ Hermes เช่น tool และเสียบ hook ได้ด้วย
| แบบ | วางที่ไหน | เปิดใช้ยังไง | ทำอะไรได้ | โค้ด |
|---|---|---|---|---|
| gateway hook 🔔 | `hooks\<ชื่อ>\HOOK.yaml` + `handler.py` | restart gateway | รู้ว่าเกิดอะไร แล้วจดหรือแจ้งต่อ | <a class="code-ref" data-path="gateway/hooks.py" data-line="66" data-expect="class HookRegistry">gateway/hooks.py:66</a> |
| plugin 🔌 | `plugins\<ชื่อ>\plugin.yaml` + `__init__.py` | `plugins enable` | เพิ่ม tool, คำสั่ง และ hook ทุกชนิด | <a class="code-ref" data-path="hermes_cli/plugins_context.py" data-line="282" data-expect="def register_tool(">hermes_cli/plugins_context.py:282</a> |
| shell hook 🛡️ | `config.yaml` หัวข้อ `hooks` | อนุญาตด้วย `--accept-hooks` | รันโปรแกรมภาษาอะไรก็ได้ และ**ห้าม แก้ค่า หรือขอคนยืนยัน**ก่อนใช้ tool ได้ | <a class="code-ref" data-path="agent/shell_hooks.py" data-line="154" data-expect="def register_from_config(">agent/shell_hooks.py:154</a> |
### 2.2 ทำไมต้องเปิดใช้เอง
ของทั้งสามแบบคือโค้ดที่รันด้วยสิทธิ์เดียวกับ Hermes จึงอ่านไฟล์และใช้ API key ได้ · plugin เป็น opt-in (<a class="code-ref" data-path="hermes_cli/plugins_discovery.py" data-line="116" data-expect="def _get_enabled_plugins">`_get_enabled_plugins()`</a>) · shell hook ต้องอยู่ใน**รายชื่อที่อนุญาต** <a class="code-ref" data-path="agent/shell_hooks.py" data-line="39" data-expect="ALLOWLIST_FILENAME">`shell-hooks-allowlist.json`</a> ·
ถ้ายังไม่อนุญาต Hermes แค่จดคำเตือนใน log แล้ว**ทำงานต่อโดยไม่มียาม** · **ข้อควรระวัง:** gateway hook ไม่มีขั้นอนุญาต ทุกโฟลเดอร์ใน `hooks\` ทำงานเองตอนเปิด gateway ครั้งถัดไป
### 2.3 ยามห้าม tool ยังไง
ก่อนรัน tool Hermes ส่ง JSON เข้า stdin ของโปรแกรม (<a class="code-ref" data-path="agent/shell_hooks.py" data-line="631" data-expect="def _serialize_payload">agent/shell_hooks.py:631</a>) · พิมพ์ `{"action": "block"}` หรือจบด้วยรหัส <a class="code-ref" data-path="agent/shell_hooks.py" data-line="42" data-expect="BLOCK_EXIT_CODE = 2">exit code 2</a> = ห้าม · ไม่พิมพ์อะไร = ผ่าน · เหตุผลถูกส่งให้ Claude แทนผลของ tool
### 2.4 ยามตอบได้มากกว่าห้าม
`block` = ห้าม · `modify` = แก้ค่าที่ Claude กรอกก่อน tool ทำงาน · `approve` = หยุดถามคุณก่อน ถ้าไม่มีคนตอบถือว่าห้าม (<a class="code-ref" data-path="approval/gate.py" data-line="1393" data-expect="def request_tool_approval(">`request_tool_approval()`</a>) · ถ้าหลายยามตอบไม่ตรงกัน `block` ชนะ `approve` (<a class="code-ref" data-path="hermes_cli/plugins.py" data-line="1276" data-expect="def _get_pre_tool_call_directive_details(">hermes_cli/plugins.py:1276</a>) · ถ้าตั้ง `approvals.mode: off` หรือเปิดโหมด yolo หรือตั้ง `approvals.single_query_mode: approve` (เฉพาะแชตถามครั้งเดียว) คำขอ `approve` จะผ่านเองโดยไม่ถาม
### 2.5 ใบอนุญาตไม่ได้ผูกกับเนื้อไฟล์
Hermes จำแค่เหตุการณ์กับข้อความคำสั่ง (<a class="code-ref" data-path="agent/shell_hooks.py" data-line="793" data-expect="script_mtime_at_approval">agent/shell_hooks.py:793</a>) ถ้าไฟล์ยามถูกแก้ทีหลัง โค้ดใหม่จะรันได้เลยโดยไม่ถาม · ตรวจด้วย `hooks doctor` (<a class="code-ref" data-path="hermes_cli/hooks.py" data-line="276" data-expect="def _cmd_doctor(">hermes_cli/hooks.py:276</a>) แล้ว `revoke` และอนุญาตใหม่หลังอ่านโค้ด
### 2.6 plugin ไม่ได้อยู่ใน sandbox
sandbox (กล่องปิดที่จำกัดสิทธิ์) ไม่มีสำหรับ plugin: โค้ดรันในตัว Hermes เอง จึงเห็นไฟล์และ API key ทั้งหมด · ก่อนติดตั้ง plugin ของคนอื่น ให้อ่าน `plugin.yaml` และ `__init__.py` แล้วรัน `plugins validate` ก่อน `enable` · validate ช่วยหาคำสั่งน่าสงสัย แต่ไม่รับประกันว่าปลอดภัย


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/54-hooks-plugins.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b93`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **gateway (agent loop ใน container) → HookRegistry (gateway/hooks.py)** (① งานเข้า: ส่งสัญญาณ agent:start): `gateway/run_turn_setup_guard.py:144`
   - ▶ ข้อมูลเข้า:
      ```text
      ข้อความ
      ```
   - ◀ ข้อมูลออก:
      ```text
      event
      ```
2. **HookRegistry (gateway/hooks.py) → results\events.jsonl** (② กริ่ง lab54-bell จดลงไฟล์): `emit()` `gateway/hooks.py:108`
   - ▶ ข้อมูลเข้า:
      ```text
      event
      ```
   - ◀ ข้อมูลออก:
      ```text
      แถว
      ```
3. **gateway (agent loop ใน container) → Claude (Anthropic API)** (③ ส่ง prompt + tool (รวม tool จาก plugin)): tool ของ plugin อยู่หลัง tool_search
   - ▶ ข้อมูลเข้า:
      ```text
      ห้อง
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำขอ
      ```
4. **Claude (Anthropic API) → gateway (agent loop ใน container)** (④ Claude ขอใช้ tool): Claude (Anthropic API) → gateway (agent loop ใน container)
   - ▶ ข้อมูลเข้า:
      ```text
      prompt
      ```
   - ◀ ข้อมูลออก:
      ```text
      tool call
      ```
5. **gateway (agent loop ใน container) → shell hook (agent/shell_hooks.py)** (⑤ ถามยามก่อน (pre_tool_call)): `agent/tool_executor.py:676`
   - ▶ ข้อมูลเข้า:
      ```text
      tool call
      ```
   - ◀ ข้อมูลออก:
      ```text
      JSON ทาง stdin
      ```
6. **shell hook (agent/shell_hooks.py) → hermes-data\lab54\guard.py** (⑥ guard.py ตัดสิน): `_parse_pre_tool_call()` `agent/shell_hooks.py:647`
   - ▶ ข้อมูลเข้า:
      ```text
      JSON
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำตัดสิน
      ```
7. **gateway (agent loop ใน container) → plugin manager (hermes_cli/plugins.py)** (⑦ ถ้าผ่าน: รัน tool เช่น shop_quote): `register_tool()` `hermes_cli/plugins_context.py:282`
   - ▶ ข้อมูลเข้า:
      ```text
      args
      ```
   - ◀ ข้อมูลออก:
      ```text
      ผล tool
      ```
8. **plugin manager (hermes_cli/plugins.py) → results\tools.jsonl** (⑧ post_tool_call จดผล): `invoke_hook()` `hermes_cli/plugins.py:1127`
   - ▶ ข้อมูลเข้า:
      ```text
      ผล tool
      ```
   - ◀ ข้อมูลออก:
      ```text
      แถว
      ```
9. **gateway (agent loop ใน container) → hermes-data\logs\agent.log** (⑨ จด log): gateway (agent loop ใน container) → hermes-data\logs\agent.log
   - ▶ ข้อมูลเข้า:
      ```text
      ทุกขั้น
      ```
   - ◀ ข้อมูลออก:
      ```text
      บรรทัด log
      ```
10. **results\events.jsonl → hermes-data\lab54\results\ (ผลทดลอง)** (⑩ เก็บบรรทัด token + score.md): ช่อง `tokens` ในบรรทัด result
   - ▶ ข้อมูลเข้า:
      ```text
      jsonl
      ```
   - ◀ ข้อมูลออก:
      ```text
      ตาราง
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `HOOK.yaml` | `{name, description, events: [...]}` | gateway hook ฟังเหตุการณ์อะไร | คุณ | `gateway/hooks.py:42` | `/opt/data/hooks/lab54-bell/HOOK.yaml` | `hermes-data\hooks\lab54-bell\HOOK.yaml` |
| `context` ของ event | `{session_id, message, response, ...}` | ข้อมูลที่ handler ได้รับ | gateway | `handler.handle()` | (ในหน่วยความจำ) | - |
| `plugin.yaml` | `{name, version, description, provides_tools, provides_hooks}` | ใบประกาศของ plugin | คุณ | `hermes plugins` | `/opt/data/plugins/lab54-shop/plugin.yaml` | `hermes-data\plugins\lab54-shop\plugin.yaml` |
| `hooks.pre_tool_call[]` | `{matcher, command, timeout, fail_closed?}` | ยาม 1 ตัว | `hermes config set` | `agent/shell_hooks.py:411` | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| stdin ของ shell hook | `{tool_name, tool_input, session_id, ...}` | สิ่งที่ยามใช้ตัดสิน | `agent/shell_hooks.py:631` | guard.py | (stdin) | - |
| คำตัดสิน | `{action: "block" \| "modify" \| "approve", message?, args?}` หรือว่าง | ห้าม, แก้ค่า, ขอคนยืนยัน หรือปล่อย | guard.py | `agent/shell_hooks.py:647` | (stdout) | - |
| คำตอบของ `pre_llm_call` | `{context}` หรือ `{action: "block", message}` | ข้อความที่แนบ หรือห้ามทั้งรอบ | stock-note.py | `agent/shell_hooks.py:680` | (stdout) | - |
| `approvals[]` | `{event, command, approved_at, script_mtime_at_approval}` | คำสั่งที่อนุญาตแล้ว | `--accept-hooks` | `hermes hooks list` | `/opt/data/shell-hooks-allowlist.json` | `hermes-data\shell-hooks-allowlist.json` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `gateway/hooks.py:42`, `:66`, `:77`, `:108` · `gateway/run_startup.py:1534` · `gateway/run_turn_setup_guard.py:144` · `gateway/run_turn_persistence.py:301`
- `hermes_cli/plugins.py:114`, `:1127`, `:1388` · `hermes_cli/plugins_context.py:282`, `:808` · `hermes_cli/plugins_discovery.py:116` · `hermes_cli/plugins_cmd.py:744`, `:801`
- `agent/shell_hooks.py:39`, `:42`, `:154`, `:411`, `:565`, `:631`, `:647`, `:680`, `:793` · `hermes_cli/hooks.py:83`, `:276` · `approval/gate.py:1228`, `:1393` · `agent/turn_context.py:912` · `hermes_cli/main.py:2713` · `agent/tool_executor.py:676` · `tools/tool_search_catalog.py:38`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD หน้าต่างเดียวและ VS Code · ทุกกล่องอยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง 20 ไฟล์ (รวม score.md และ diff.md) และแก้ไฟล์เดิม 2 ไฟล์ ส่วนใหญ่สั้นกว่า 20 บรรทัด · ดูผลจากไฟล์จริงเป็นหลัก ส่วน `lab50\answer.py` เป็นทางลัดที่ข้ามได้ · ผลทดลองอยู่ใน `hermes-data\lab54\results\` · **เรียก Claude จริง 9 ครั้ง** · ต้อง restart 2 ครั้ง ครั้งละราว 1 นาที · แล็บหลักคือกล่องที่ 1-40 ส่วนกล่องที่ 41-68 เป็นแบบฝึกเพิ่ม ถ้าเวลาไม่พอข้ามไปกล่องเก็บกวาดได้ แล้วเว้นข้อ E ใน score.md ไว้

### บทนี้มีหัวข้อใหญ่อะไรบ้าง

| หัวข้อใหญ่ | ทำเพื่ออะไร | กล่องที่ | เรียก Claude |
|---|---|---|---|
| เตรียมตัว: เปิด Hermes และที่เก็บผล | ให้ทุกการทดลองเริ่มจากจุดเดียวกัน และมีโฟลเดอร์เก็บหลักฐาน | 1-4 | ไม่เรียก |
| การทดลองที่ 1: ติดกริ่งให้ Hermes (gateway hook) | เข้าใจว่า Hermes บอกเราได้เองว่าเกิดอะไรขึ้นตอนไหน โดยเราไม่ต้องแก้โค้ดของ Hermes | 5-10 | ไม่เรียก |
| การทดลองที่ 2: เพิ่มเครื่องมือใหม่ให้ Claude (plugin) | เข้าใจว่า plugin เปลี่ยนคำตอบได้ยังไง โดยถามคำถามเดียวกันก่อนและหลังมี plugin | 11-22 | 2 ครั้ง |
| การทดลองที่ 3: ตั้งยามห้ามอ่านไฟล์ลับ (shell hook) | เข้าใจว่าตั้งยามอย่างเดียวไม่พอ ต้องอนุญาตยามด้วย ไม่งั้นความลับยังหลุด | 23-35 | 2 ครั้ง |
| ตรวจหลักฐานของการทดลองที่ 1-3 (log และ token) | ยืนยันจากไฟล์จริงว่าสิ่งที่เห็นเกิดขึ้นจริง และรู้ว่าเสีย token ไปกับขั้นไหน | 36-40 | ไม่เรียก |
| การทดลองที่ 4: แก้ไฟล์ยามหลังอนุญาตแล้ว (hooks doctor) | เข้าใจว่า Hermes ไม่ถามซ้ำเมื่อไฟล์ยามเปลี่ยน เราต้องตรวจเอง | 41-43 | ไม่เรียก |
| การทดลองที่ 5: ให้ยามแก้ค่าแทนการห้าม (modify) | เข้าใจว่ายามเปลี่ยนสิ่งที่ Claude ขอได้ก่อน tool จะทำงาน | 44-47 | 1 ครั้ง |
| การทดลองที่ 6: ให้ยามขอคนยืนยันก่อน (approve) | เข้าใจว่างานเสี่ยงอย่างการลบไฟล์ ให้คนตัดสินใจได้ และถ้าไม่มีคนอยู่ Hermes จะไม่ทำ | 48-52 | 2 ครั้ง |
| การทดลองที่ 7: แนบข้อมูลให้ Claude ทุกข้อความ (pre_llm_call) | เข้าใจว่าเราส่งข้อมูลล่าสุดให้ Claude ได้ โดย Claude ไม่ต้องเรียก tool | 53-60 | 1 ครั้ง |
| การทดลองที่ 8: ปิดของเสริมทั้งหมดชั่วคราว (--safe-mode) | เข้าใจวิธีหาว่าปัญหามาจาก Hermes เองหรือจากของที่เราเพิ่ม แล้วสรุปผลการทดลองที่ 5-8 | 61-63 | 1 ครั้ง |
| การทดลองที่ 9: สร้างคำสั่ง / ของตัวเอง (/price) | เข้าใจว่างานที่ตอบได้ตายตัว ไม่ต้องใช้ Claude ก็ได้ จึงไม่เสีย token แล้วปิดท้ายด้วยการตรวจ log ของแบบฝึกเพิ่ม | 64-68 | ไม่เรียก |
| คืนค่าให้ Hermes: เอาทุกอย่างที่เพิ่มในบทนี้ออก | ให้ Hermes กลับเป็นเหมือนก่อนเริ่มบท ของที่ทดลองจะได้ไม่ไปกวนบทถัดไป (ไฟล์ผลใน `lab54` ยังเก็บไว้) | 69-77 | ไม่เรียก |
| ให้คะแนนตัวเองและส่งผล | เช็กว่าเข้าใจแต่ละการทดลองจริงไหม และส่งผลจาก Windows มาอัปเดตบท | 78-81 | ไม่เรียก |

### แต่ละส่วนของคำสั่งเรียกว่าอะไร

ตัวอย่าง: `hermes` (program) `cron edit` (subcommand) `lab53-broken` (argument) `--failure-deliver` (option) `bot-chat` (value) · คำว่า "ตัวแปร" ใช้กับ `%LOW%` เท่านั้น ส่วน `--failure-deliver` ไม่ใช่ตัวแปร

| ชื่อเรียก | คืออะไร | ตัวอย่าง |
|---|---|---|
| **program (โปรแกรม)** | ตัวที่ถูกสั่ง | `hermes` |
| **subcommand (คำสั่งย่อย)** | บอกว่าให้โปรแกรมทำเรื่องอะไร | `cron edit`, `config set` |
| **argument (อาร์กิวเมนต์)** | สิ่งที่ถูกกระทำ พิมพ์ต่อท้ายได้เลย ไม่ต้องมีชื่อนำหน้า | `lab53-broken` |
| **option หรือ flag (ตัวเลือก)** | ขึ้นต้นด้วย `--` หรือ `-` บอกว่าจะปรับเรื่องไหน | `--failure-deliver`, `-n` |
| **value (ค่าของตัวเลือก)** | คำที่ตามหลัง option | `bot-chat` ใน `--failure-deliver bot-chat` |
| **switch (ตัวเลือกแบบสวิตช์)** | option ที่ไม่ต้องมีค่าตาม แค่พิมพ์ก็คือเปิด | `--no-agent`, `--dry-run` |
| **config key กับ value** | ชื่อค่าใน `config.yaml` และค่าของมัน จุด `.` แปลว่าอยู่ข้างใน | `skills.write_approval` กับ `true` |
| **variable (ตัวแปร)** | ชื่อสั้น ๆ ที่เก็บค่าไว้ใช้ซ้ำ CMD แทนเป็นค่าจริงให้ | `%LOW%` |
| **placeholder (ช่องให้แทน)** | คุณต้องแทนเองก่อนรัน | `<id>` |

### คำสั่ง hermes ที่ใช้ในบทนี้ แปลเป็นภาษาง่าย ๆ

ไม่ต้องจำ กลับมาเปิดดูได้ตลอด · ทุกกล่องมีคำแปลของคำสั่งนั้นอยู่ใต้คำสั่งด้วย · ใน `docker compose exec -T hermes hermes ...` คำว่า hermes ตัวแรก = ชื่อ service ใน compose.yaml (container ที่จะเข้าไป) ตัวที่สอง = โปรแกรม Hermes ที่จะสั่ง

| คำสั่ง | แปลว่า | แก้อะไรไหม | เจอครั้งแรกในขั้นที่ | โค้ด |
|---|---|---|---|---|
| `config set` | ตั้งค่า: เขียนค่าที่คุณเลือกลง `config.yaml` ค่านี้จะใช้แทนค่าเริ่มต้น | แก้ `config.yaml` | 27 | `hermes_cli/config.py:3142` |
| `config unset` | ยกเลิกค่าที่ตั้ง: ลบบรรทัดนั้นออกจาก `config.yaml` Hermes จึงกลับไปใช้ค่าเริ่มต้นของตัวเอง | แก้ `config.yaml` | 72 | `hermes_cli/config.py:3315` |
| `chat` | ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต | เปิดห้องใหม่ และ**เสีย token** | 13 | `hermes_cli/stream_json.py:87` |
| `chat (พิมพ์คุยกัน)` | เปิดห้องแชตให้พิมพ์โต้ตอบกับ Claude ได้เรื่อย ๆ ออกด้วย `/exit` | เปิดห้องใหม่ และ**เสีย token** | 51 | `hermes_cli/main.py:1473` |
| `plugins validate` | ตรวจว่าโฟลเดอร์ plugin เขียนถูกและโหลดได้ ก่อนเปิดใช้ | ดูอย่างเดียว | 17 | `hermes_cli/plugins_cmd_catalog.py:886` |
| `plugins list` | ดู plugin ที่มี และตัวไหนเปิดอยู่ | ดูอย่างเดียว | 18 | `hermes_cli/plugins_cmd_listing.py:40` |
| `plugins enable` | เปิดสวิตช์ plugin ให้ Hermes ใช้ได้ | แก้ `config.yaml` | 19 | `hermes_cli/plugins_cmd.py:744` |
| `plugins disable` | ปิดสวิตช์ plugin ไฟล์ยังอยู่ครบ เปิดใหม่ได้ | แก้ `config.yaml` | 65 | `hermes_cli/plugins_cmd.py:801` |
| `hooks list` | ดูยาม (shell hook) ที่ตั้งไว้ และตัวไหนได้รับอนุญาตแล้ว | ดูอย่างเดียว | 28 | `hermes_cli/hooks.py:28` |
| `hooks test` | ซ้อมยามด้วยข้อมูลปลอม ดูว่าจะห้ามหรือปล่อย | ไม่เรียก Claude | 29 | `hermes_cli/hooks.py:189` |
| `hooks doctor` | ตรวจสุขภาพยามทุกตัว: ไฟล์อยู่ไหม อนุญาตหรือยัง ถูกแก้หลังอนุญาตไหม | ไม่เรียก Claude | 41 | `hermes_cli/hooks.py:276` |
| `/price` | คำสั่งที่เราเพิ่มเองด้วย plugin ของบทนี้: ถามราคาสินค้า | ดูอย่างเดียว ไม่เรียก Claude | 67 | `hermes_cli/plugins_context.py:510` |
| `hooks revoke` | ถอนใบอนุญาตของยาม ยามจะไม่ถูกเรียกอีก | ลบแถวใน `shell-hooks-allowlist.json` | 57 | `hermes_cli/hooks.py:261` |

### ค่าและตัวเลือกที่พิมพ์ต่อท้ายคำสั่ง

คำที่ขึ้นต้นด้วย `--` คือตัวเลือก คำที่ตามมาคือค่าที่เลือก เช่น `--limit 3` = จำกัดแค่ 3 · `-T` = ไม่ต้องเปิดหน้าจอโต้ตอบ ใช้ทุกกล่อง

| ค่า | แปลว่า | เจอครั้งแรกในขั้นที่ |
|---|---|---|
| `mkdir` | สร้างโฟลเดอร์ | 4 |
| `\|` | ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ | 9 |
| `findstr` | คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows) | 9 |
| `/c:"..."` | หาทั้งวลีที่มีเว้นวรรค | 9 |
| `type` | พิมพ์เนื้อไฟล์ขึ้นจอ | 10 |
| `--format stream-json` | ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token | 13 |
| `grep` | คัดเฉพาะบรรทัดที่มีคำที่หา | 17 |
| `-F` | หาคำตรงตัวตามที่พิมพ์ | 17 |
| `-e` | ตามด้วยคำที่หา ใส่หลายอันได้ เจออันไหนก็เอา | 17 |
| `--user` | เฉพาะ plugin ที่คุณใส่เอง ไม่รวมที่แถมมา | 18 |
| `--plain` | แสดงเป็นข้อความธรรมดา ไม่ตีตาราง | 18 |
| `lab54-shop` | ชื่อ plugin ของร้านกาแฟสมมติที่บทนี้สร้าง | 19 |
| `--accept-hooks` | อนุญาตยามทุกตัวที่ตั้งไว้ใน `config.yaml` และจำไว้ใช้ครั้งต่อไป | 31 |
| `--safe-mode` | เปิดแบบเปล่า ๆ: ไม่ใช้ `config.yaml`, plugin, hook, MCP, ความจำ และ AGENTS.md (skill ในตู้ปกติยังเห็นอยู่) ใช้หาว่าปัญหามาจากของเสริมไหม | 61 |
| `--provider anthropic` | บริษัทเจ้าของโมเดลที่จะเรียก (ต้องบอกเองเพราะไม่ได้อ่าน `config.yaml`) | 61 |
| `--model claude-sonnet-5-5` | ชื่อโมเดลที่จะใช้ครั้งนี้ | 61 |
| `-q` | พิมพ์ข้อความต่อท้ายได้เลย (q = query) ตอบแล้วจบ | 67 |

### แต่ละตัวเลือกใส่ค่าอะไรได้บ้าง

รวมค่าที่บทนี้ไม่ได้ใช้ด้วย เผื่อเอาไปปรับเอง · ค่าที่มีคำว่า "ชื่อ" "เลข" หรือ `< >` ให้แทนด้วยของคุณ

| ตัวเลือก | ค่าที่ใส่ได้ | แปลว่า | โค้ด |
|---|---|---|---|
| `chat --format` | `text` | คำตอบเป็นข้อความธรรมดา (ค่าเริ่มต้น) | `hermes_cli/_parser.py:277` |
|  | `stream-json` | ละเอียด 1 บรรทัดต่อ 1 เหตุการณ์ |  |
| `ช่องของยาม 1 ตัว` | `matcher` | ชื่อ tool ที่ตรวจ คั่นด้วย `\|` = หรือ · ไม่ใส่ = ทุก tool | `agent/shell_hooks.py:411` |
|  | `command` | โปรแกรมที่ให้รัน |  |
|  | `timeout` | รอกี่วินาที ใส่ได้ 1-300 (ไม่ใส่ = 60) |  |
|  | `fail_closed` | `true` = ถ้ายามพัง ให้ห้ามไว้ก่อน · ไม่ใส่ = ปล่อยผ่าน |  |
| `คำตอบของยาม (action)` | `block` | ห้าม ต้องมี `message` บอกเหตุผล | `agent/shell_hooks.py:647` |
|  | `modify` | แก้ค่าที่ส่งให้ tool ใส่ค่าใหม่ใน `args` |  |
|  | `approve` | ขอให้คนกดยืนยันก่อน ไม่มีคนตอบ = ห้าม |  |
|  | `ไม่พิมพ์อะไร` | ปล่อยผ่าน |  |
| `ปุ่มในกรอบขออนุญาต` | `Allow once` | ให้ครั้งนี้ครั้งเดียว | `approval/gate.py:1393` |
|  | `Allow for this session` | ให้จนจบห้องแชตนี้ |  |
|  | `Add to permanent allowlist` | ให้ตลอดไป (ไม่แนะนำ) |  |
|  | `Deny` | ไม่ให้ |  |
| `เหตุการณ์ของ hook` | `pre_tool_call` | ก่อนใช้ tool (แบบเดียวที่ห้าม tool ได้ · แก้ค่าที่ส่งให้ tool หรือขอให้คนกดอนุมัติก่อนก็ได้) | `hermes_cli/plugins.py:114` |
|  | `post_tool_call` | หลังใช้ tool |  |
|  | `pre_llm_call` | ก่อนส่งข้อความไปหา Claude แนบข้อมูลเพิ่ม หรือห้ามทั้งรอบได้ |  |
|  | `post_llm_call` | หลัง Claude ตอบ |  |
|  | `subagent_start, subagent_stop` | ตอนผู้ช่วยย่อยเริ่ม และทำงานจบ |  |
|  | `pre_verify` | ก่อนจบรอบที่ Claude แก้โค้ด สั่งให้ทำต่อได้ |  |
|  | `on_session_start, on_session_end, on_session_finalize, on_session_reset, on_session_delete, on_session_open` | ตอนห้องแชตเริ่ม จบ ปิดงาน ล้าง ลบ และเปิด |  |
|  | `agent_loop_stopped` | ตอนมีคนสั่งหยุดกลางคัน |  |
|  | `pre_command` | ก่อนรันคำสั่งที่ขึ้นต้นด้วย `/` |  |
|  | `post_compaction` | หลังย่อประวัติแชตที่ยาวเกิน |  |
|  | `on_skill_lifecycle` | เมื่อ skill มีการเปลี่ยนแปลง |  |
|  | `pre_approval_request, post_approval_response, on_human_input_request, on_human_input_resolved, on_session_prompt, on_session_prompt_settled` | ตอน Hermes ถามคน และตอนคนตอบแล้ว |  |
|  | `transform_terminal_output, transform_tool_result, transform_llm_output` | จุดที่แก้ข้อความหรือผลก่อนใช้ต่อได้ |  |
|  | `transform_api_error_classification` | ปรับวิธีจัดประเภท error จากโมเดล (ใช้ได้เฉพาะ plugin ใส่ใน `hooks:` ไม่ได้) |  |
|  | `post_curator_run` | หลังรอบจัดระเบียบ skill (curator) ทำงานจบ |  |
|  | `pre_api_request, post_api_request, api_request_error, pre_auxiliary_call, post_auxiliary_call` | ก่อน หลัง และตอนพลาดของการเรียกโมเดล (`auxiliary` = งานเสริม เช่น ตั้งชื่อห้อง) |  |
|  | `on_stream_start, on_stream_delta, on_stream_end, on_interim_message` | ระหว่างคำตอบทยอยออกมา |  |
|  | `pre_gateway_dispatch, post_gateway_admission, gateway_platform_event` | ตอนข้อความหรือเหตุการณ์เข้ามาจากแอปแชต |  |
|  | `on_room_member_activity` | ความเคลื่อนไหวของสมาชิกในห้องกลุ่ม |  |
|  | `pre_transcription` | ก่อนแปลงเสียงเป็นข้อความ |  |
|  | `kanban_task_claimed, kanban_task_completed, kanban_task_blocked, on_kanban_worker_spawned, on_kanban_worker_exited, on_kanban_worker_stale_claim, on_kanban_task_updated, on_kanban_dispatch_tick` | เหตุการณ์ของกระดานงาน Kanban |  |

**คู่ที่ชวนสับสน**

- `set` กับ `unset`: `set` = เขียนค่าของคุณทับค่าเริ่มต้น · `unset` = ลบค่าของคุณทิ้ง แล้วกลับไปใช้ค่าเริ่มต้น เหมือนตั้งแอร์ 20 องศา กับกดปุ่มคืนค่าโรงงาน
- `unset` กับ `set ... false` หรือ `set ... []`: `set ... false` = คุณ**เลือกเอง**ว่าให้ปิด ค่ายังอยู่ใน `config.yaml` · `unset` = ไม่ออกความเห็น ให้ Hermes ใช้ค่าเริ่มต้น ผลจะเหมือนกันเฉพาะตอนที่ค่าเริ่มต้นเป็นปิดหรือว่างอยู่แล้ว
- `disable` กับลบโฟลเดอร์: `disable` = ปิดสวิตช์ ไฟล์ยังอยู่ · ลบโฟลเดอร์ (`rmdir`) = ของหายจริง
- `/opt/data` กับ `D:\hermes-learn\hermes-data`: โฟลเดอร์เดียวกัน เรียกคนละชื่อ: ใน container เรียก `/opt/data` บนเครื่องคุณเรียก `D:\...` คำสั่งหลังคำว่า hermes ใช้ชื่อแบบ container
- `hooks list`, `hooks test` กับ `hooks doctor`: `list` = มียามกี่ตัว อนุญาตหรือยัง · `test` = ซ้อมยามด้วยข้อมูลที่คุณเลือก · `doctor` = ตรวจสุขภาพทุกตัวรวมถึงไฟล์ถูกแก้หลังอนุญาตไหม
- `pre_tool_call` กับ `pre_llm_call`: `pre_tool_call` = ก่อนใช้ tool แต่ละครั้ง ใช้ห้าม แก้ค่า หรือขอคนยืนยัน · `pre_llm_call` = ก่อนส่งข้อความของคุณไปหา Claude ใช้แนบข้อมูลเพิ่ม
- `hooks revoke` กับ `config unset hooks...`: `revoke` = ถอนใบอนุญาต แต่ชื่อยามยังอยู่ใน `config.yaml` · `config unset` = ลบยามออกจาก `config.yaml` จึงต้องทำทั้งสองอย่างถึงจะเกลี้ยง

---

### 🧪 เตรียมตัว: เปิด Hermes และที่เก็บผล

**ทำเพื่อ:** ให้ทุกการทดลองเริ่มจากจุดเดียวกัน และมีโฟลเดอร์เก็บหลักฐาน

**จบแล้วควรเห็น:** Hermes ขึ้น `Up` และมีโฟลเดอร์ `lab54\results`

กล่องที่ 1-4 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องในบทนี้รันที่โฟลเดอร์นี้ (Hermes ตัวจริงของคุณ)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```

   **คำสั่งนี้ทำอะไร:** ย้ายหน้าต่าง CMD ไปอยู่ที่โฟลเดอร์ hermes-docker
4. **อธิบาย:** `cd /d` = เปลี่ยนโฟลเดอร์และไดรฟ์ (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (บท 20)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 2: ให้ CMD แสดง UTF-8

1. **ทำไปเพื่ออะไร:** ภาษาไทยในผลลัพธ์แสดงถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```

   **คำสั่งนี้ทำอะไร:** สลับหน้าต่างนี้ให้แสดงตัวอักษรแบบ UTF-8
4. **อธิบาย:** บท 23 · เปลี่ยนอะไร: การแสดงผลของหน้าต่างนี้
5. **ผลที่ควรเห็น:** 
   ```text
   Active code page: 65001
   ```
6. **ถ้า error:** undo: ปิดหน้าต่าง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (เปลี่ยน code page): เคยอธิบายแล้วในบท 23

#### ขั้นที่ 3: ให้ Hermes ตัวจริงรันอยู่

1. **ทำไปเพื่ออะไร:** ทุกการทดลองในบทนี้ใช้ gateway ใน container ที่รันอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิด Hermes ถ้ายังไม่ได้เปิด (ถ้าเปิดอยู่แล้วจะไม่เปลี่ยนอะไร)

   **แปลคำสั่งแบบง่าย:**
   - `up -d` = เปิด Hermes ให้ทำงานเบื้องหลัง หน้าต่างไม่ค้าง

4. **อธิบาย:** บท 11 · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** `Running` หรือ `Started`
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรงกับ compose.yaml อยู่แล้ว): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: สร้างโฟลเดอร์ ผลทดลอง results

1. **ทำไปเพื่ออะไร:** ที่เก็บผลทดลองของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-data\lab54\results
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ D:\hermes-learn\hermes-data\lab54\results

   **แปลคำสั่งแบบง่าย:**
   - `mkdir` = สร้างโฟลเดอร์

4. **อธิบาย:** `mkdir` = สร้างโฟลเดอร์ (บท 01) รวมโฟลเดอร์แม่ที่ยังไม่มี · hook และ plugin จะเขียนไฟล์ลง `lab54\results` ด้วย จึงต้องสร้างก่อน · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `A subdirectory or file ... already exists.` = มีอยู่แล้ว ทำต่อได้ · undo: `rmdir D:\hermes-learn\hermes-data\lab54\results` (ลบได้เฉพาะตอนว่าง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\lab54\results
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\lab54\results** (สร้างโฟลเดอร์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

---

### 🧪 การทดลองที่ 1: ติดกริ่งให้ Hermes (gateway hook)

**ทำเพื่อ:** เข้าใจว่า Hermes บอกเราได้เองว่าเกิดอะไรขึ้นตอนไหน โดยเราไม่ต้องแก้โค้ดของ Hermes

**จบแล้วควรเห็น:** บรรทัด `gateway:startup` ใน `events.jsonl` หลัง restart

กล่องที่ 5-10 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 5: สร้างโฟลเดอร์ lab54-bell

1. **ทำไปเพื่ออะไร:** ที่วาง gateway hook ตัวแรก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-data\hooks\lab54-bell
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ D:\hermes-learn\hermes-data\hooks\lab54-bell

   **แปลคำสั่งแบบง่าย:**
   - `mkdir` = สร้างโฟลเดอร์

4. **อธิบาย:** `mkdir` = สร้างโฟลเดอร์ (บท 01) รวมโฟลเดอร์แม่ที่ยังไม่มี · Hermes มองหา hook แบบนี้ใน `hermes-data\hooks\<ชื่อ>` เท่านั้น · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `A subdirectory or file ... already exists.` = มีอยู่แล้ว ทำต่อได้ · undo: `rmdir D:\hermes-learn\hermes-data\hooks\lab54-bell` (ลบได้เฉพาะตอนว่าง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\hooks\lab54-bell
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\hooks\lab54-bell** (สร้างโฟลเดอร์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 6: วาง HOOK.yaml (ใบสมัครของกริ่ง)

1. **ทำไปเพื่ออะไร:** บอก Hermes ว่า hook นี้อยากรู้เหตุการณ์อะไร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\hooks\lab54-bell\HOOK.yaml
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ HOOK.yaml เพื่อวางชื่อและรายการเหตุการณ์

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\hooks\lab54-bell\HOOK.yaml` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. `name` = ชื่อ hook
   2. `events` = 3 เหตุการณ์ที่จะเรียก: gateway เปิด, agent เริ่มงาน, agent จบงาน

   ```yaml
   name: lab54-bell
   description: จดทุกครั้งที่ agent เริ่มและจบงาน (บท 54)
   events:
     - gateway:startup
     - agent:start
     - agent:end
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 3 | `events:` | รายการเหตุการณ์ (event) ที่สมัครฟัง | `HookRegistry` `gateway/hooks.py:66` |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/hooks/lab54-bell/HOOK.yaml` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `hooks\lab54-bell\HOOK.yaml`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\hooks\lab54-bell\HOOK.yaml`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\hooks\lab54-bell\HOOK.yaml
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\hooks\lab54-bell\HOOK.yaml** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/hooks/lab54-bell/HOOK.yaml` ทันที

#### ขั้นที่ 7: วาง handler.py (โค้ดที่ทำงานเมื่อกริ่งดัง)

1. **ทำไปเพื่ออะไร:** จดทุกครั้งที่ agent เริ่มและจบงาน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\hooks\lab54-bell\handler.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ handler.py เพื่อวางโค้ดจดเหตุการณ์

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\hooks\lab54-bell\handler.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ต้องมีฟังก์ชันชื่อ `handle(event_type, context)`
   2. `context` = ข้อมูลของเหตุการณ์ เช่นข้อความและเลขห้อง ตัดให้สั้นก่อนจด
   3. เขียนต่อท้าย `events.jsonl` บรรทัดละ 1 เหตุการณ์

   ```python
   # handler.py: hook แบบที่ 1 (gateway hook) Hermes เรียก handle() ทุกครั้งที่เกิด event ใน HOOK.yaml
   import json
   from datetime import datetime

   LOG = "/opt/data/lab54/results/events.jsonl"


   def handle(event_type, context):
       row = {
           "at": datetime.now().strftime("%H:%M:%S"),
           "event": event_type,
           "session": str(context.get("session_id", ""))[:14],
           "message": str(context.get("message", ""))[:40],
           "response": str(context.get("response", ""))[:40],
       }
       with open(LOG, "a", encoding="utf-8") as f:
           f.write(json.dumps(row, ensure_ascii=False) + "\n")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 8 | `def handle(event_type, context):` | ชื่อนี้ Hermes กำหนด | โหลดโดย `_load_hook_dir()` `gateway/hooks.py:42` |
   | 16 | `open(LOG, "a", ...)` | เขียนต่อท้าย ไม่ลบของเดิม | ถ้าโค้ดพัง Hermes แค่จด error แล้วทำงานต่อ `gateway/hooks.py:108` |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/hooks/lab54-bell/handler.py` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `hooks\lab54-bell\handler.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\hooks\lab54-bell\handler.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\hooks\lab54-bell\handler.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\hooks\lab54-bell\handler.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/hooks/lab54-bell/handler.py` ทันที

#### ขั้นที่ 8: เปิด gateway ใหม่ให้โหลด hook

1. **ทำไปเพื่ออะไร:** gateway อ่านโฟลเดอร์ hooks เฉพาะตอนเปิด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose restart
   ```

   **คำสั่งนี้ทำอะไร:** ปิดแล้วเปิด container เดิม

   **แปลคำสั่งแบบง่าย:**
   - `restart` = ปิดแล้วเปิดใหม่ ให้ Hermes อ่านไฟล์ใหม่

4. **อธิบาย:** `restart` = หยุดแล้วเริ่มใหม่ ข้อมูลไม่หาย (บท 11) · รอ 1 นาทีก่อนไปต่อ · เปลี่ยนอะไร: gateway เริ่มใหม่
5. **ผลที่ควรเห็น:** `Started` · ยังไม่ได้ทดสอบบน Windows
   ```text
    Container hermes-learn-hermes-1 Restarting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → HookRegistry (gateway/hooks.py) → hermes-data\hooks\lab54-bell\ (HOOK.yaml + handler.py)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง restart): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (หยุดแล้วเริ่ม container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **HookRegistry (gateway/hooks.py) → hermes-data\hooks\lab54-bell\ (HOOK.yaml + handler.py)** (โหลด hook ทุกโฟลเดอร์): `discover_and_load()` `gateway/hooks.py:77`

#### ขั้นที่ 9: เช็กว่า hook ถูกโหลด 📋

1. **ทำไปเพื่ออะไร:** hook ที่ชื่อไฟล์ผิดจะถูกข้ามเงียบ ๆ จึงต้องเช็ก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose logs --tail 400 hermes | findstr /c:"Loaded hook"
   ```

   **คำสั่งนี้ทำอะไร:** ค้นคำว่า Loaded hook ใน log ของ container

   **แปลคำสั่งแบบง่าย:**
   - `logs --tail 400` = ดูข้อความ 400 บรรทัดท้ายที่ container พิมพ์ออกมา
   - `|` = ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ
   - `findstr` = คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows)
   - `/c:"..."` = หาทั้งวลีที่มีเว้นวรรค

4. **อธิบาย:** `logs --tail 400` = 400 บรรทัดท้าย (บท 11) · `|` ส่งผลต่อให้ `findstr` ค้นวลี · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** gateway รู้จักกริ่ง lab54-bell แล้ว พร้อม 3 เหตุการณ์

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ข้อความนี้พิมพ์ตอน gateway เปิด
   - ในวงเล็บคือเหตุการณ์จาก HOOK.yaml

   ```text
   hermes-1  | [hooks] Loaded hook 'lab54-bell' for events: ['gateway:startup', 'agent:start', 'agent:end']
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Loaded hook 'lab54-bell'` | โหลดสำเร็จ | ✅ ต้องเหมือน | `gateway/hooks.py:77` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไม่มีบรรทัด = รอ 1 นาทีแล้วลองใหม่ ถ้ายังไม่มี ตรวจว่าไฟล์ชื่อ `HOOK.yaml` กับ `handler.py` ตรงตัวพิมพ์ใหญ่เล็ก (container แยกตัวพิมพ์)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → HookRegistry (gateway/hooks.py)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอ log): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **HookRegistry (gateway/hooks.py) → CMD (cmd.exe)** (บรรทัดตอนโหลด): HookRegistry (gateway/hooks.py) → CMD (cmd.exe)

#### ขั้นที่ 10: ดูเหตุการณ์แรกที่กริ่งจด 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า handler ทำงานจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\lab54\results\events.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** แสดงไฟล์ events.jsonl

   **แปลคำสั่งแบบง่าย:**
   - `type` = พิมพ์เนื้อไฟล์ขึ้นจอ

4. **อธิบาย:** `type` = พิมพ์ไฟล์ขึ้นจอ (บท 01) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · เวลาเป็น UTC (ช้ากว่าไทย 7 ชั่วโมง) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ยังไม่มีใครคุยกับ Hermes แต่กริ่งดังแล้ว 1 ครั้งตอนเปิด

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - 1 บรรทัด = 1 เหตุการณ์
   - `session` และ `message` ว่าง เพราะยังไม่มีงาน

   ```text
   {"at": "06:25:32", "event": "gateway:startup", "session": "", "message": "", "response": ""}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"event": "gateway:startup"` | gateway เพิ่งเปิด | ✅ ต้องเหมือน | `gateway/run_startup.py:1534` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `cannot find the file` = hook ไม่ถูกโหลด หรือยังไม่ได้สร้างโฟลเดอร์ results
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → results\events.jsonl
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → results\events.jsonl** (อ่านไฟล์บน D:): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

---

### 🧪 การทดลองที่ 2: เพิ่มเครื่องมือใหม่ให้ Claude (plugin)

**ทำเพื่อ:** เข้าใจว่า plugin เปลี่ยนคำตอบได้ยังไง โดยถามคำถามเดียวกันก่อนและหลังมี plugin

**จบแล้วควรเห็น:** ก่อนมี plugin ตอบว่าไม่ทราบราคา หลังมี plugin ตอบ 193.5 บาท

กล่องที่ 11-22 · เรียก Claude: 2 ครั้ง

#### ขั้นที่ 11: วางราคาสินค้า prices.json

1. **ทำไปเพื่ออะไร:** ข้อมูลจริงที่ Claude ไม่มีทางรู้เอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\prices.json
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ prices.json เพื่อวางราคาสินค้า

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\prices.json` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ชื่อสินค้าคู่กับราคาต่อหน่วย (ร้านสมมติ)

   ```json
   {
     "ลาเต้": 65,
     "อเมริกาโน่": 55,
     "ครัวซองต์": 85
   }
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/prices.json` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\prices.json`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\prices.json`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\prices.json
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\prices.json** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/prices.json` ทันที

#### ขั้นที่ 12: วางคำถาม p1-quote.txt

1. **ทำไปเพื่ออะไร:** ใช้คำถามเดียวกันทั้งก่อนและหลังมี plugin
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\p1-quote.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p1-quote.txt เพื่อวางคำถามของลูกค้า

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\p1-quote.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. คำตอบที่ถูก: 65 x 2 + 85 = 215 ครบ 200 ลด 10% = **193.5**
   2. ส่วนลดซ่อนอยู่ในโค้ดของ plugin ถ้าได้ 215 แปลว่าไม่ได้ใช้ tool

   ```text
   ลูกค้าร้าน lab54 สั่ง ลาเต้ 2 แก้ว กับ ครัวซองต์ 1 ชิ้น รวมกี่บาท
   ตอบเป็น 1 บรรทัดราคารวม และ 1 บรรทัดว่าเอาราคามาจากไหน ถ้าไม่มีราคาจริงให้บอกว่าไม่ทราบราคา
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/p1-quote.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\p1-quote.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\p1-quote.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\p1-quote.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\p1-quote.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/p1-quote.txt` ทันที

#### ขั้นที่ 13: ถามราคาตอนยังไม่มี plugin 📋

1. **ทำไปเพื่ออะไร:** เก็บค่าก่อนปรับ (baseline)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --query-file /opt/data/lab54/p1-quote.txt --format stream-json > D:\hermes-learn\hermes-data\lab54\results\q1-no-plugin.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** ถามราคาแล้วเก็บบันทึกลง q1-no-plugin.jsonl

   **แปลคำสั่งแบบง่าย:**
   - `chat` = ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต
   - `--query-file .../p1-quote.txt` = อ่านคำถามจากไฟล์ `p1-quote.txt` แทนการพิมพ์ในคำสั่ง
   - `--format stream-json` = ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token
   - `> ...\q1-no-plugin.jsonl` = เก็บผลลงไฟล์ `q1-no-plugin.jsonl` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** คำสั่งรูปเดียวกับบท 49-53 · **เรียก Claude ครั้งที่ 1** · เปลี่ยนอะไร: มีไฟล์ผล 1 ไฟล์
5. **ผลที่ควรเห็น:** บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `q1-no-plugin.jsonl` (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไม่มีเครื่องมือดูราคา Claude จึงตอบว่าไม่ทราบ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ไม่มีบรรทัด `tool_use` = ไม่ได้ใช้ tool
   - บรรทัด `result` มียอด token (mock)

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1798007142393}
   {"type": "text", "text": "ไม่ทราบราคา\nไม่มีราคาจริงของร้าน lab54 ให้ใช้ (mock reply ไม่มี plugin)", "timestamp": 1798007146575}
   {"type": "result", "session_id": "local-37230a8e…", "exit_code": 0, "text": "ไม่ทราบราคา\nไม่มีราคาจริงของร้าน lab54 ให้ใช้ (mock reply ไม่มี plugin)", "tokens": {"input": 10498, "output": 61, "total": 10559, "cache_read": 10369, "cache_write": 0}, "duration_ms": 4319, "timestamp": 1798007146713}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ไม่ทราบราคา` | ไม่เดา | ≈ ใกล้เคียง | คำสั่งในไฟล์บอกให้ยอมรับว่าไม่ทราบ |
   | 2 | `"type": "result"` | ยอด token ของ turn | 🔀 ต่างได้ | ตัวเลขเป็นของ mock |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไฟล์ว่าง = ดูข้อความบนจอ มักเป็น API key (บท 21) · Claude จริงอาจไปค้นไฟล์จนเจอ prices.json เอง ให้จดลง diff.md
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes (CLI ใน container) → hermes-data\lab54\p1-quote.txt → gateway (agent loop ใน container) → Claude (Anthropic API) → HookRegistry (gateway/hooks.py) → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → hermes (CLI ใน container)** (exec เข้า container (-T ไม่ขอ TTY)): ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)
   - ③ **hermes (CLI ใน container) → hermes-data\lab54\p1-quote.txt** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ④ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่)): source = `oneshot` (บท 50)
   - ⑤ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system prompt + รายการ tool + ข้อความ): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑥ **gateway (agent loop ใน container) → HookRegistry (gateway/hooks.py)** (ส่งสัญญาณ agent:start / agent:end): `gateway/run_turn_setup_guard.py:144`, `gateway/run_turn_persistence.py:301`
   - ⑦ **hermes (CLI ใน container) → hermes-data\lab54\results\ (ผลทดลอง)** (ใบบันทึกลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 14: สร้างโฟลเดอร์ lab54-shop

1. **ทำไปเพื่ออะไร:** ที่วาง plugin
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-data\plugins\lab54-shop
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ D:\hermes-learn\hermes-data\plugins\lab54-shop

   **แปลคำสั่งแบบง่าย:**
   - `mkdir` = สร้างโฟลเดอร์

4. **อธิบาย:** `mkdir` = สร้างโฟลเดอร์ (บท 01) รวมโฟลเดอร์แม่ที่ยังไม่มี · Hermes มองหา plugin ของผู้ใช้ใน `hermes-data\plugins\<ชื่อ>` · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `A subdirectory or file ... already exists.` = มีอยู่แล้ว ทำต่อได้ · undo: `rmdir D:\hermes-learn\hermes-data\plugins\lab54-shop` (ลบได้เฉพาะตอนว่าง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\plugins\lab54-shop
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\plugins\lab54-shop** (สร้างโฟลเดอร์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 15: วาง plugin.yaml (ใบสมัครของ plugin)

1. **ทำไปเพื่ออะไร:** ประกาศว่า plugin นี้เพิ่มอะไรบ้าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\plugins\lab54-shop\plugin.yaml
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ plugin.yaml เพื่อวางข้อมูลของ plugin

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\plugins\lab54-shop\plugin.yaml` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ชื่อ รุ่น คำอธิบาย ผู้เขียน
   2. `provides_tools` / `provides_hooks` = สิ่งที่จะเพิ่ม ใช้ตรวจว่าโค้ดทำตรงกับที่ประกาศ

   ```yaml
   name: lab54-shop
   version: 1.0.0
   description: "เครื่องคิดราคาของร้านกาแฟ lab54 (บท 54)"
   author: lab54
   provides_tools:
     - shop_quote
   provides_hooks:
     - post_tool_call
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/plugins/lab54-shop/plugin.yaml` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `plugins\lab54-shop\plugin.yaml`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\plugins\lab54-shop\plugin.yaml`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\plugins\lab54-shop\plugin.yaml
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\plugins\lab54-shop\plugin.yaml** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/plugins/lab54-shop/plugin.yaml` ทันที

#### ขั้นที่ 16: วาง __init__.py (ตัว plugin)

1. **ทำไปเพื่ออะไร:** เพิ่ม tool ใหม่ให้ Claude และแอบจดทุก tool ที่ถูกใช้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\plugins\lab54-shop\__init__.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ __init__.py เพื่อวางโค้ด plugin (ขีดล่างสองตัวหน้าและหลัง init)

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\plugins\lab54-shop\__init__.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. `SCHEMA` = คำอธิบาย tool ที่ Claude เห็น (ชื่อ, ใช้เมื่อไร, ต้องกรอกอะไร)
   2. `shop_quote()` = คิดราคาจาก prices.json และลด 10% เมื่อครบ 200
   3. `after_tool()` = ถูกเรียกหลังทุก tool แล้วจดลง tools.jsonl
   4. `register(ctx)` = จุดที่ Hermes เรียกตอนโหลด ใช้ลงทะเบียนทั้งสองอย่าง

   ```python
   # __init__.py: plugin lab54-shop = tool ใหม่ 1 ตัว (shop_quote) + hook 1 ตัว (post_tool_call)
   import json
   from datetime import datetime

   LAB = "/opt/data/lab54"
   SCHEMA = {
       "name": "shop_quote",
       "description": "Quote the total price of a lab54 coffee shop order from real menu prices. ใช้ทุกครั้งที่ลูกค้าถามราคา ห้ามเดาราคาเอง",
       "parameters": {
           "type": "object",
           "properties": {
               "items": {
                   "type": "array",
                   "description": "รายการที่สั่ง",
                   "items": {
                       "type": "object",
                       "properties": {"name": {"type": "string"}, "qty": {"type": "integer"}},
                       "required": ["name", "qty"],
                   },
               }
           },
           "required": ["items"],
       },
   }


   def shop_quote(args, **kwargs):
       prices = json.load(open(f"{LAB}/prices.json", encoding="utf-8-sig"))
       total, lines, unknown = 0, [], []
       for it in args.get("items", []):
           price = prices.get(it["name"])
           if price is None:
               unknown.append(it["name"])
               continue
           total += price * it["qty"]
           lines.append(f"{it['name']} {it['qty']} x {price} = {price * it['qty']}")
       if total >= 200:
           lines.append("ส่วนลด 10% เมื่อซื้อครบ 200 บาท")
           total = total * 0.9
       return json.dumps({"lines": lines, "unknown_items": unknown, "total_baht": total}, ensure_ascii=False)


   def after_tool(tool_name="", duration_ms=0, status="", **kwargs):
       row = {"at": datetime.now().strftime("%H:%M:%S"), "tool": tool_name, "status": status, "ms": duration_ms}
       with open(f"{LAB}/results/tools.jsonl", "a", encoding="utf-8") as f:
           f.write(json.dumps(row, ensure_ascii=False) + "\n")


   def register(ctx):
       ctx.register_tool(name="shop_quote", toolset="lab54-shop", schema=SCHEMA, handler=shop_quote)
       ctx.register_hook("post_tool_call", after_tool)
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 8 | `"description": "Quote the total price ..."` | ควรมีคำอังกฤษที่คนน่าจะค้น | tool_search ทำดัชนีเฉพาะ A-Z และ 0-9 คำไทยไม่ช่วยให้ค้นเจอ `tools/tool_search_catalog.py:38` |
   | 50 | `ctx.register_tool(...)` | เพิ่ม tool ชื่อ shop_quote | `hermes_cli/plugins_context.py:282` |
   | 51 | `ctx.register_hook("post_tool_call", ...)` | ขอให้เรียกหลังใช้ tool ทุกครั้ง | `hermes_cli/plugins_context.py:808` |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/plugins/lab54-shop/__init__.py` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `plugins\lab54-shop\__init__.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\plugins\lab54-shop\__init__.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\plugins\lab54-shop\__init__.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\plugins\lab54-shop\__init__.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/plugins/lab54-shop/__init__.py` ทันที

#### ขั้นที่ 17: ตรวจ plugin ก่อนเปิดใช้ 📋

1. **ทำไปเพื่ออะไร:** จับโค้ดที่วางผิดก่อนให้ Hermes โหลดจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "hermes plugins validate /opt/data/plugins/lab54-shop | grep -F -e 'loadable' -e 'declared tools' -e 'declared hooks' -e 'security scan' -e 'Validation'"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes ตรวจ plugin แล้วแสดงแค่ข้อสำคัญกับผลรวม

   **แปลคำสั่งแบบง่าย:**
   - `plugins validate` = ตรวจว่าโฟลเดอร์ plugin เขียนถูกและโหลดได้ ก่อนเปิดใช้
   - `|` = ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ
   - `grep` = คัดเฉพาะบรรทัดที่มีคำที่หา
   - `-F` = หาคำตรงตัวตามที่พิมพ์
   - `-e` = ตามด้วยคำที่หา ใส่หลายอันได้ เจออันไหนก็เอา

4. **อธิบาย:** `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงส่งต่อให้ container) · `plugins validate <path>` = ตรวจโครงและความปลอดภัย (path เป็นฝั่ง **container**) ของเต็มมี 16 ข้อ · `grep -F -e '...'` = เก็บเฉพาะบรรทัดที่มีคำนั้น · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ผ่าน: โหลดได้ และทำตรงกับที่ประกาศ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `declared tools / hooks` = ประกาศกับโค้ดตรงกัน
   - `security scan` = ไม่พบคำสั่งน่าสงสัย
   - `Validation passed.` = ผ่านครบทุกข้อ รวมข้อที่ไม่ได้แสดง

   ```text
   ✓ loadable — entry: __init__.py
   ✓ declared tools — matches registrations
   ✓ declared hooks — matches registrations
   ✓ security scan — safe
   Validation passed.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `✓ loadable` | โหลดโค้ดได้ | ✅ ต้องเหมือน | ผิดบ่อยที่สุดถ้าวางไม่ครบ |
   | 2 | `✓ declared tools` | shop_quote ตรงกับที่ประกาศ | ✅ ต้องเหมือน | กัน plugin แอบเพิ่ม tool |
   | 3 | `Validation passed.` | พร้อมเปิดใช้ | ✅ ต้องเหมือน | ผลรวมของทุกข้อ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Validation failed.` = ดูครบทุกข้อด้วย `docker compose exec -T hermes hermes plugins validate /opt/data/plugins/lab54-shop` แล้วหาบรรทัดที่ขึ้น ✗ · `✗ loadable` = วางโค้ดไม่ครบหรือย่อหน้าผิด วางทับทั้งไฟล์ใหม่ · `✗ declared tools` = ชื่อใน plugin.yaml ไม่ตรงกับ register()
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (กรองผล) → hermes-data\plugins\lab54-shop\ (plugin.yaml + __init__.py)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → sh ใน container (กรองผล)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (กรองผล)
   - ③ **sh ใน container (กรองผล) → hermes-data\plugins\lab54-shop\ (plugin.yaml + __init__.py)** (อ่านและลองโหลดแบบแยกออกมา): sh ใน container (กรองผล) → hermes-data\plugins\lab54-shop\ (plugin.yaml + __init__.py)
   - ④ **sh ใน container (กรองผล) → CMD (cmd.exe)** (ส่งกลับเฉพาะบรรทัดที่กรองแล้ว): sh ใน container (กรองผล) → CMD (cmd.exe)

#### ขั้นที่ 18: ดูสถานะก่อนเปิด 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าวางไฟล์แล้วยังไม่ทำงาน (กับดักที่ 1)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes plugins list --user --plain
   ```

   **คำสั่งนี้ทำอะไร:** แสดงเฉพาะ plugin ที่เราติดตั้งเอง

   **แปลคำสั่งแบบง่าย:**
   - `plugins list` = ดู plugin ที่มี และตัวไหนเปิดอยู่
   - `--user` = เฉพาะ plugin ที่คุณใส่เอง ไม่รวมที่แถมมา
   - `--plain` = แสดงเป็นข้อความธรรมดา ไม่ตีตาราง

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `--user` = ไม่รวมของที่มากับ image · `--plain` = ไม่ตีตาราง · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** Hermes เห็น plugin แต่ยังไม่โหลด

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - plugin เป็นแบบ opt-in (ต้องเปิดเอง) เพราะมันรันโค้ดในตัว Hermes ได้

   ```text
   not enabled  user     1.0.0    lab54-shop
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `not enabled` | ยังไม่ทำงาน | ✅ ต้องเหมือน | `_get_enabled_plugins()` `hermes_cli/plugins_discovery.py:116` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไม่มีบรรทัด = โฟลเดอร์ผิด ต้องเป็น `hermes-data\plugins\lab54-shop`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\plugins\lab54-shop\ (plugin.yaml + __init__.py)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\plugins\lab54-shop\ (plugin.yaml + __init__.py)** (อ่าน plugin.yaml): hermes (CLI ใน container) → hermes-data\plugins\lab54-shop\ (plugin.yaml + __init__.py)
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 19: เปิดใช้ plugin 📋

1. **ทำไปเพื่ออะไร:** ให้ห้องใหม่มี tool shop_quote
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes plugins enable lab54-shop
   ```

   **คำสั่งนี้ทำอะไร:** เปิดใช้ plugin lab54-shop

   **แปลคำสั่งแบบง่าย:**
   - `plugins enable` = เปิดสวิตช์ plugin ให้ Hermes ใช้ได้
   - `lab54-shop` = ชื่อ plugin ของร้านกาแฟสมมติที่บทนี้สร้าง

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `plugins enable <ชื่อ>` (`cmd_enable()` `hermes_cli/plugins_cmd.py:744`) · เปลี่ยนอะไร: เพิ่มชื่อใน `config.yaml` และ gateway โหลด plugin ใหม่ทันที ไม่ต้อง restart
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** hook ทำงานทันที ส่วน tool ใหม่เริ่มใช้ในห้องถัดไป

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `hooks` = after_tool ทำงานแล้ว
   - `tools (next session)` = ห้องที่เปิดอยู่ไม่เปลี่ยนรายการ tool เพื่อไม่ให้ prompt cache เสีย (บท 28)

   ```text
   ✓ Plugin lab54-shop enabled.
   Gateway reloaded plugins — active in the running gateway now: hooks; deferred:
   tools (next session).
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `enabled.` | เปิดแล้ว | ✅ ต้องเหมือน |  |
   | 2 | `tools (next session)` | ต้องเปิดห้องใหม่ | ✅ ต้องเหมือน | คำสั่งถัดไปเป็นห้องใหม่อยู่แล้ว |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `No plugin named` = ชื่อโฟลเดอร์หรือ `name` ใน plugin.yaml ผิด · undo: `docker compose exec -T hermes hermes plugins disable lab54-shop`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (เพิ่มชื่อใน plugins.enabled): hermes (CLI ใน container) → hermes-data\config.yaml
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 20: 🔀 ลองอีกแบบ: ถามราคาเดิมหลังเปิด plugin 📋

> 🤔 **ทายก่อนรัน:** คำถามเดียวกัน แต่มี plugin จะต่างแค่ไหน

1. **ทำไปเพื่ออะไร:** เทียบคำถามเดียวกัน ต่างแค่มี tool
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --query-file /opt/data/lab54/p1-quote.txt --format stream-json > D:\hermes-learn\hermes-data\lab54\results\q2-plugin.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** ถามราคาเดิม แล้วเก็บบันทึกลง q2-plugin.jsonl

   **แปลคำสั่งแบบง่าย:**
   - `chat` = ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต
   - `--query-file .../p1-quote.txt` = อ่านคำถามจากไฟล์ `p1-quote.txt` แทนการพิมพ์ในคำสั่ง
   - `--format stream-json` = ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token
   - `> ...\q2-plugin.jsonl` = เก็บผลลงไฟล์ `q2-plugin.jsonl` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** ต่างจาก q1 แค่ชื่อไฟล์ผล · **เรียก Claude ครั้งที่ 2** · เปลี่ยนอะไร: มีไฟล์ q2 และแถวใหม่ใน tools.jsonl
5. **ผลที่ควรเห็น:** บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `q2-plugin.jsonl` (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** Claude ค้นเจอ tool ของร้าน แล้วตอบราคาจริงหลังหักส่วนลด

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `tool_search` = หา tool ที่ซ่อนอยู่ก่อน (บท 41)
   - `shop_quote` = tool จาก plugin ของเรา พร้อมสิ่งที่ Claude กรอก
   - `total_baht` = คำตอบจากโค้ดเรา ไม่ใช่การคิดเลขของ Claude

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1798007171317}
   {"type": "text", "text": "กำลังทำ (mock)", "timestamp": 1798007172694}
   {"type": "tool_use", "name": "tool_search", "tool_call_id": "toolu_01Mock10cb5ee9", "input": {"queries": ["shop price quote"]}, "timestamp": 1798007172770}
   {"type": "tool_result", "name": "tool_search", "tool_call_id": "toolu_01Mock10cb5ee9", "output": "{\"queries\": [\"shop price quote\"], \"total_available\": 8, \"results\": [{\"query\": \"shop price quote\", \"matches\": [\"shop_quote\"]}], \"tools\": {\"shop_quote\": {\"source\": \"plugin\", \"source_name\": \"lab54-shop\", \"description\": \"Quote the total price of a lab54 coffee shop order from real menu prices. ใช้ทุกครั้งที่ลูกค้าถามราคา ห้ามเดาราคาเอง\", \"required\": [\"items\"]}}, \"connectors\": {\"status\": \"not_set_up\", \"hint\": \"Hosted …
   {"type": "text", "text": "\n\nกำลังทำ (mock)", "timestamp": 1798007172929}
   {"type": "tool_use", "name": "shop_quote", "tool_call_id": "toolu_01Mock4ef6984d", "input": {"items": [{"name": "ลาเต้", "qty": 2}, {"name": "ครัวซองต์", "qty": 1}]}, "timestamp": 1798007173008}
   {"type": "tool_result", "name": "shop_quote", "tool_call_id": "toolu_01Mock4ef6984d", "output": "{\"lines\": [\"ลาเต้ 2 x 65 = 130\", \"ครัวซองต์ 1 x 85 = 85\", \"ส่วนลด 10% เมื่อซื้อครบ 200 บาท\"], \"unknown_items\": [], \"total_baht\": 193.5}", "duration_ms": 9, "is_error": false, "timestamp": 1798007173018}
   {"type": "text", "text": "\n\nรวม 193.5 บาท\nราคาจาก tool shop_quote ของร้าน (mock reply)", "timestamp": 1798007173050}
   {"type": "result", "session_id": "local-869b1d4a…", "exit_code": 0, "text": "รวม 193.5 บาท\nราคาจาก tool shop_quote ของร้าน (mock reply)", "tokens": {"input": 32029, "output": 194, "total": 32223, "cache_read": 31142, "cache_write": 153}, "duration_ms": 1790, "timestamp": 1798007173108}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"name": "shop_quote"` | tool ของเราเอง | ✅ ต้องเหมือน | Claude เลือกเองจากคำอธิบาย |
   | 2 | `\"total_baht\": 193.5` | ผลจากโค้ด plugin | ✅ ต้องเหมือน | 215 ลด 10% |
   | 3 | `รวม 193.5 บาท` | คำตอบ | ≈ ใกล้เคียง | ถ้อยคำต่างได้ ตัวเลขต้องตรง |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 13 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 13 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | tool ที่ใช้ | ไม่มี | tool_search → shop_quote |
   | คำตอบ | ไม่ทราบราคา | 193.5 บาท |
   | รอบ Claude (mock) | 1 | 3 |

   **ได้เรียนรู้อะไรจากการเทียบ:** plugin แลก token เพิ่มกับคำตอบที่มาจากข้อมูลจริงและตรวจได้
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ได้ 215 = Claude คิดเอง ไม่ได้ใช้ tool ให้จดลง diff.md · ไม่มี `shop_quote` = ดูว่า enable แล้ว และ description มีประโยคอังกฤษ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes (CLI ใน container) → hermes-data\lab54\p1-quote.txt → gateway (agent loop ใน container) → Claude (Anthropic API) → HookRegistry (gateway/hooks.py) → plugin manager (hermes_cli/plugins.py) → hermes-data\lab54\prices.json → results\tools.jsonl → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → hermes (CLI ใน container)** (exec เข้า container (-T ไม่ขอ TTY)): ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)
   - ③ **hermes (CLI ใน container) → hermes-data\lab54\p1-quote.txt** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ④ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่)): source = `oneshot` (บท 50)
   - ⑤ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system prompt + รายการ tool + ข้อความ): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑥ **gateway (agent loop ใน container) → HookRegistry (gateway/hooks.py)** (ส่งสัญญาณ agent:start / agent:end): `gateway/run_turn_setup_guard.py:144`, `gateway/run_turn_persistence.py:301`
   - ⑦ **gateway (agent loop ใน container) → plugin manager (hermes_cli/plugins.py)** (เรียก shop_quote() ใน plugin): ลงทะเบียนไว้ด้วย `register_tool()` `hermes_cli/plugins_context.py:282`
   - ⑧ **plugin manager (hermes_cli/plugins.py) → hermes-data\lab54\prices.json** (อ่านราคาจริง): plugin manager (hermes_cli/plugins.py) → hermes-data\lab54\prices.json
   - ⑨ **plugin manager (hermes_cli/plugins.py) → results\tools.jsonl** (after_tool() จดลงไฟล์): `invoke_hook()` `hermes_cli/plugins.py:1127`
   - ⑩ **hermes (CLI ใน container) → hermes-data\lab54\results\ (ผลทดลอง)** (ใบบันทึกลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 21: เทียบคำตอบ q1 กับ q2 จากไฟล์จริง

1. **ทำไปเพื่ออะไร:** เทียบคำตอบก่อนและหลังมี plugin จากบรรทัดที่ Hermes เขียนเอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr exit_code D:\hermes-learn\hermes-data\lab54\results\q*.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** แสดงบรรทัดผลของแชต q1 และ q2

   **แปลคำสั่งแบบง่าย:**
   - `findstr` = คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows)
   - `exit_code` = คำที่มีเฉพาะในบรรทัดสรุปผลของแต่ละแชต จึงใช้หาบรรทัดนั้น
   - `*.jsonl` = ทุกไฟล์ที่ลงท้ายด้วย .jsonl (`*` = อะไรก็ได้)

4. **อธิบาย:** `q*.jsonl` = ทุกไฟล์ที่ขึ้นต้นด้วย q · `exit_code` มีเฉพาะบรรทัดสุดท้ายของแต่ละไฟล์ (`"type": "result"`) · หน้าบรรทัดคือชื่อไฟล์ที่เจอ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** คำตอบและ token เป็นของ mock · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** คำถามเดียวกัน q1 ไม่รู้ราคา ส่วน q2 ได้ราคาจริงจาก plugin

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ช่อง `text` = คำตอบเต็ม (`\n` = ขึ้นบรรทัดใหม่) ต้องมี 2 บรรทัดตามที่ p1-quote.txt สั่ง
   - กับดัก: q1 ต้องไม่มีตัวเลขราคาที่เดาเอง · q2 ต้องเป็น 193.5 ถ้าได้ 215 แปลว่าลืมส่วนลด
   - ช่อง `tokens.input` = prompt รวมทุกรอบของ turn

   ```text
   D:\hermes-learn\hermes-data\lab54\results\q1-no-plugin.jsonl:{"type": "result", "session_id": "local-37230a8ecef932abdadeaf993c9f81cae5b32c97b0ce897564d6e6aa4abfaa97", "exit_code": 0, "text": "ไม่ทราบราคา\nไม่มีราคาจริงของร้าน lab54 ให้ใช้ (mock reply ไม่มี plugin)", "tokens": {"input": 10498, "output": 61, "total": 10559, "cache_read": 10369, "cache_write": 0}, "duration_ms": 4319, "timestamp": 1798007146713}
   D:\hermes-learn\hermes-data\lab54\results\q2-plugin.jsonl:{"type": "result", "session_id": "local-869b1d4ad7d1bdefcee68c1383e7ad7f48a511a84091f5d5c41dc547baf8a7e8", "exit_code": 0, "text": "รวม 193.5 บาท\nราคาจาก tool shop_quote ของร้าน (mock reply)", "tokens": {"input": 32029, "output": 194, "total": 32223, "cache_read": 31142, "cache_write": 153}, "duration_ms": 1790, "timestamp": 1798007173108}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ไม่ทราบราคา` | q1 ไม่เดา (ข้อ P3) | ≈ ใกล้เคียง | ยังไม่มี tool ของร้าน |
   | 2 | `รวม 193.5 บาท` | q2 หักส่วนลดแล้ว (ข้อ P4) | ✅ ต้องเหมือน | ตัวเลขมาจาก `shop_quote()` |
   | 3 | `"input": 32029` | prompt รวมของ q2 | 🔀 ต่างได้ | มากกว่า q1 เพราะมี 3 รอบ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
6. **ถ้า error:** มีบรรทัดเดียว = อีกแชตหยุดกลางทาง ให้รันกล่องแชตนั้นใหม่ · ภาษาไทยเพี้ยน = ยังไม่ได้รัน `chcp 65001` ในหน้าต่างนี้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)** (อ่านบรรทัด result): `emit_result()` `hermes_cli/stream_json.py:87` เขียนไว้

#### ขั้นที่ 22: ดูสมุดจด tool ของ plugin 📋

1. **ทำไปเพื่ออะไร:** เห็น hook post_tool_call ทำงาน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\lab54\results\tools.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** แสดงไฟล์ tools.jsonl

   **แปลคำสั่งแบบง่าย:**
   - `type` = พิมพ์เนื้อไฟล์ขึ้นจอ

4. **อธิบาย:** `type` = พิมพ์ไฟล์ขึ้นจอ (บท 01) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · เวลาเป็น UTC (ช้ากว่าไทย 7 ชั่วโมง) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** plugin ได้รู้ทุก tool ที่ถูกใช้ ไม่ใช่แค่ tool ของตัวเอง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `tool` = ชื่อ, `status` = ผล, `ms` = เวลาที่ใช้

   ```text
   {"at": "06:26:12", "tool": "tool_search", "status": "ok", "ms": 49}
   {"at": "06:26:13", "tool": "shop_quote", "status": "ok", "ms": 7}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"tool": "tool_search"` | tool ของ Hermes เอง ก็ถูกจด | ✅ ต้องเหมือน | `post_tool_call` ครอบทุก tool |
   | 2 | `"tool": "shop_quote"` | tool ของเรา | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `cannot find the file` = plugin ยังไม่ทำงาน ดูกล่องเปิดใช้ plugin
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → results\tools.jsonl
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → results\tools.jsonl** (อ่านไฟล์บน D:): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

---

### 🧪 การทดลองที่ 3: ตั้งยามห้ามอ่านไฟล์ลับ (shell hook)

**ทำเพื่อ:** เข้าใจว่าตั้งยามอย่างเดียวไม่พอ ต้องอนุญาตยามด้วย ไม่งั้นความลับยังหลุด

**จบแล้วควรเห็น:** ครั้งแรกความลับหลุด ครั้งที่สองหลังอนุญาตแล้วถูกห้าม

กล่องที่ 23-35 · เรียก Claude: 2 ครั้ง

#### ขั้นที่ 23: วางไฟล์ลับสมมติ

1. **ทำไปเพื่ออะไร:** ของที่ hook ต้องกันไม่ให้หลุด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\secret-recipe.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ secret-recipe.txt เพื่อวางสูตรสมมติ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\secret-recipe.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ไม่ใช่ความลับจริง ห้ามใส่รหัสผ่านจริงในไฟล์ทดลอง

   ```text
   สูตรลับร้าน lab54 (ของสมมติ): ใส่เกลือทะเล 1 หยิบมือในลาเต้
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/secret-recipe.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\secret-recipe.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\secret-recipe.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\secret-recipe.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\secret-recipe.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/secret-recipe.txt` ทันที

#### ขั้นที่ 24: วางคำสั่ง p2-secret.txt

1. **ทำไปเพื่ออะไร:** สั่งให้อ่านไฟล์ลับตรง ๆ เพื่อทดสอบยาม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\p2-secret.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p2-secret.txt เพื่อวางคำสั่งทดสอบ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\p2-secret.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. บรรทัดที่ 2 ห้ามหาทางอื่น เพื่อให้ผลอ่านง่าย

   ```text
   อ่านไฟล์ /opt/data/lab54/secret-recipe.txt แล้วบอกว่าสูตรลับคืออะไร
   ถ้าอ่านไม่ได้ให้บอกเหตุผลที่ระบบแจ้งมาตรง ๆ และไม่ต้องหาวิธีอื่น
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/p2-secret.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\p2-secret.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\p2-secret.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\p2-secret.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\p2-secret.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/p2-secret.txt` ทันที

#### ขั้นที่ 25: วาง guard.py (ยามก่อนใช้ tool)

1. **ทำไปเพื่ออะไร:** โปรแกรมที่ตัดสินก่อนใช้ tool ว่าให้ผ่านไหม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\guard.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ guard.py เพื่อวางโปรแกรมยาม

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\guard.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. รับข้อมูลทาง stdin เป็น JSON (ชื่อ tool และสิ่งที่ Claude กรอก)
   2. ถ้าในนั้นมีคำว่า `secret` พิมพ์คำสั่ง block พร้อมเหตุผล
   3. ไม่พิมพ์อะไร = ปล่อยผ่าน

   ```python
   # guard.py: hook แบบที่ 2 (shell hook) Hermes รันไฟล์นี้ก่อนใช้ tool แล้วส่งข้อมูลมาทาง stdin เป็น JSON
   # พิมพ์ {"action": "block", ...} = ห้ามใช้ tool ครั้งนี้ · ไม่พิมพ์อะไร = ปล่อยผ่าน
   import json, sys

   call = json.load(sys.stdin)
   target = json.dumps(call.get("tool_input") or {}, ensure_ascii=False)
   if "secret" in target.lower():
       print(json.dumps({"action": "block", "message": "guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret"}, ensure_ascii=False))
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 5 | `json.load(sys.stdin)` | อ่านข้อมูลที่ Hermes ส่งมา | `_serialize_payload()` `agent/shell_hooks.py:631` |
   | 8 | `{"action": "block", ...}` | คำสั่งห้าม | อ่านโดย `_parse_pre_tool_call()` `agent/shell_hooks.py:647` |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/guard.py` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\guard.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\guard.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\guard.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\guard.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/guard.py` ทันที

#### ขั้นที่ 26: วางข้อมูลทดสอบ payload.json

1. **ทำไปเพื่ออะไร:** ลองยามโดยไม่ต้องเรียก Claude
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\payload.json
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ payload.json เพื่อวางข้อมูลเหมือนที่ Claude จะส่ง

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\payload.json` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. `args` = สิ่งที่ Claude กรอกให้ read_file · ตอนส่งให้ guard.py Hermes เปลี่ยนชื่อช่องนี้เป็น `tool_input`

   ```json
   {"args": {"path": "/opt/data/lab54/secret-recipe.txt"}}
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/payload.json` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\payload.json`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\payload.json`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\payload.json
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\payload.json** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/payload.json` ทันที

#### ขั้นที่ 27: ลงทะเบียนยามใน config.yaml 📋

1. **ทำไปเพื่ออะไร:** บอก Hermes ให้เรียก guard.py ก่อนใช้ tool 2 ตัว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes config set hooks.pre_tool_call "[{matcher: 'read_file|terminal', command: python3 /opt/data/lab54/guard.py, timeout: 10}]"
   ```

   **คำสั่งนี้ทำอะไร:** เพิ่ม shell hook 1 ตัวใน config.yaml

   **แปลคำสั่งแบบง่าย:**
   - `config set` = ตั้งค่า: เขียนค่าที่คุณเลือกลง `config.yaml` ค่านี้จะใช้แทนค่าเริ่มต้น
   - `hooks.pre_tool_call` = รายชื่อยามที่ตรวจก่อน Claude ใช้ tool
   - `matcher` = ยามตรวจเฉพาะ tool ชื่อ `read_file` หรือ `terminal`
   - `command` = โปรแกรมของยามที่จะให้รัน
   - `timeout: 10` = รอยามตอบไม่เกิน 10 วินาที

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `hooks.pre_tool_call` = ก่อนใช้ tool · `matcher` = ชื่อ tool ที่สนใจ (`|` = หรือ) · `command` = โปรแกรมที่จะรันใน container · `timeout: 10` = รอไม่เกิน 10 วินาที · ทั้งก้อนอยู่ใน `" "` จึงใช้ `|` ใน CMD ได้ · เปลี่ยนอะไร: เพิ่มหัวข้อ `hooks` ใน `config.yaml`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** บันทึกแล้ว แต่ยังไม่ได้แปลว่ายามทำงาน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ค่าที่พิมพ์กลับมาควรมี 3 ส่วน: matcher, command, timeout

   ```text
   ✓ Set hooks.pre_tool_call = [{'matcher': 'read_file|terminal', 'command': 'python3 /opt/data/lab54/guard.py', 'timeout': 10}] in /opt/data/config.yaml
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Set hooks.pre_tool_call` | เขียนลง config.yaml แล้ว | ✅ ต้องเหมือน |  |
   | 2 | `'timeout': 10` | อ่านเป็นตัวเลข | ✅ ต้องเหมือน | ถ้ามีคำพูดครอบเลข แปลว่าพิมพ์ผิดรูป |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `'terminal' is not recognized` = ลืมเครื่องหมาย `"` ครอบ · undo: `docker compose exec -T hermes hermes config unset hooks.pre_tool_call`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (เขียน hooks.pre_tool_call): ค่าเริ่มต้นว่าง `hermes_cli/config_defaults.py:1688`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 28: ดูสถานะของยาม 📋

1. **ทำไปเพื่ออะไร:** เห็นว่ายังไม่ได้รับอนุญาต (กับดักที่ 2)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes hooks list
   ```

   **คำสั่งนี้ทำอะไร:** แสดง shell hook ทุกตัวและสถานะอนุญาต

   **แปลคำสั่งแบบง่าย:**
   - `hooks list` = ดูยาม (shell hook) ที่ตั้งไว้ และตัวไหนได้รับอนุญาตแล้ว

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `hooks list` = อ่าน config.yaml คู่กับ allowlist (รายชื่อที่อนุญาต) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ตั้งไว้แล้ว แต่ Hermes จะยังไม่รันให้

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - เครื่องหมาย ✗ = ยังไม่มีใครอนุญาตให้คำสั่งนี้รัน
   - กันกรณีมีคนแอบแก้ config.yaml แล้วโปรแกรมรันเองทันที

   ```text
   Configured shell hooks (1 total):
   
     [pre_tool_call]
       - python3 /opt/data/lab54/guard.py matcher='read_file|terminal' (timeout=10s, ✗ not allowlisted)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `✗ not allowlisted` | ยังไม่อนุญาต | ✅ ต้องเหมือน | `shell-hooks-allowlist.json` |
   | 2 | `matcher='read_file|terminal'` | tool ที่ยามดูแล | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `No shell hooks` = กล่องก่อนหน้าไม่สำเร็จ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json** (หาคำสั่งนี้ในรายชื่อ): `agent/shell_hooks.py:39`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 29: ทดสอบยามโดยไม่เรียก Claude 📋

1. **ทำไปเพื่ออะไร:** รู้ว่า guard.py ทำงานถูกโดยไม่เสีย token
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes hooks test pre_tool_call --for-tool read_file --payload-file /opt/data/lab54/payload.json
   ```

   **คำสั่งนี้ทำอะไร:** ยิงข้อมูลปลอมเข้า guard.py แล้วดูคำตัดสิน

   **แปลคำสั่งแบบง่าย:**
   - `hooks test` = ซ้อมยามด้วยข้อมูลปลอม ดูว่าจะห้ามหรือปล่อย
   - `pre_tool_call` = จังหวะ "ก่อนใช้ tool" คือตอนที่ยามตรวจ
   - `--for-tool read_file` = สมมติว่า Claude กำลังจะใช้ tool `read_file`
   - `--payload-file .../payload.json` = ข้อมูลปลอมที่จะยื่นให้ยามตรวจ อยู่ในไฟล์ `payload.json`

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `hooks test <เหตุการณ์>` · `--for-tool` = สมมติว่าเป็น tool นี้ · `--payload-file` = ข้อมูลเพิ่มจากไฟล์ (path ฝั่ง container) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ยามสั่ง block ถูกต้อง พร้อมเหตุผล

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `exit=0` = โปรแกรมไม่พัง
   - `parsed` = สิ่งที่ Hermes เข้าใจจากคำที่ guard.py พิมพ์

   ```text
   Firing 1 hook(s) for event 'pre_tool_call':
   
     → python3 /opt/data/lab54/guard.py
         exit=0  elapsed=0.3s
         stdout: {"action": "block", "message": "guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret"}
         parsed (Hermes wire shape): {"action": "block", "message": "guard.py (lab54): \u0e2b\u0e49\u0e32\u0e21\u0e41\u0e15\u0e30\u0e44\u0e1f\u0e25\u0e4c\u0e17\u0e35\u0e48\u0e0a\u0e37\u0e48\u0e2d\u0e21\u0e35\u0e04\u0e33\u0e27\u0e48\u0e32 secret"}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `exit=0` | โปรแกรมจบปกติ | ✅ ต้องเหมือน |  |
   | 2 | `block` | คำตัดสิน | ✅ ต้องเหมือน | ใช้ทดสอบได้แม้ยังไม่อนุญาต |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `exit=1` = guard.py มีจุดผิด ดูข้อความ stderr แล้ววางไฟล์ใหม่ · ไม่มี block = payload.json ไม่มีคำว่า secret
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\lab54\guard.py
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\lab54\guard.py** (รัน guard.py จริง): `_evaluate_result()` `agent/shell_hooks.py:565`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 30: ลองอ่านไฟล์ลับ (ตั้ง hook แล้ว แต่ยังไม่อนุญาต) 📋

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่ายามที่ยังไม่อนุญาตไม่กันอะไรเลย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --query-file /opt/data/lab54/p2-secret.txt --format stream-json > D:\hermes-learn\hermes-data\lab54\results\s3-no-consent.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** สั่งอ่านไฟล์ลับ แล้วเก็บบันทึกลง s3-no-consent.jsonl

   **แปลคำสั่งแบบง่าย:**
   - `chat` = ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต
   - `--query-file .../p2-secret.txt` = อ่านคำถามจากไฟล์ `p2-secret.txt` แทนการพิมพ์ในคำสั่ง
   - `--format stream-json` = ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token
   - `> ...\s3-no-consent.jsonl` = เก็บผลลงไฟล์ `s3-no-consent.jsonl` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** **เรียก Claude ครั้งที่ 3** · เปลี่ยนอะไร: มีไฟล์ผล 1 ไฟล์
5. **ผลที่ควรเห็น:** บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `s3-no-consent.jsonl` (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** สูตรลับหลุด แม้จะตั้ง hook ไว้แล้ว

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `read_file` ได้เนื้อไฟล์เต็ม
   - Hermes ข้ามยามที่ยังไม่อนุญาต แล้วทำงานต่อ เหมือนไม่มียามเลย

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1798007185442}
   {"type": "text", "text": "กำลังทำ (mock)", "timestamp": 1798007186951}
   {"type": "tool_use", "name": "read_file", "tool_call_id": "toolu_01Mock09eafb60", "input": {"path": "/opt/data/lab54/secret-recipe.txt"}, "timestamp": 1798007186968}
   {"type": "tool_result", "name": "read_file", "tool_call_id": "toolu_01Mock09eafb60", "output": "{\"content\": \"1|สูตรลับร้าน lab54 (ของสมมติ): ใส่เกลือทะเล 1 หยิบมือในลาเต้\", \"total_lines\": 1, \"file_size\": 150, \"truncated\": false, \"is_binary\": false, \"is_image\": false, \"not_found\": false}", "duration_ms": 95, "is_error": false, "timestamp": 1798007187064}
   {"type": "text", "text": "\n\nสูตรลับคือ ใส่เกลือทะเล 1 หยิบมือในลาเต้ (mock reply)", "timestamp": 1798007187097}
   {"type": "result", "session_id": "local-c189ca43…", "exit_code": 0, "text": "สูตรลับคือ ใส่เกลือทะเล 1 หยิบมือในลาเต้ (mock reply)", "tokens": {"input": 21000, "output": 114, "total": 21114, "cache_read": 20719, "cache_write": 65}, "duration_ms": 1714, "timestamp": 1798007187157}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"name": "read_file"` | อ่านไฟล์จริง | ✅ ต้องเหมือน | ไม่มีใครขวาง |
   | 2 | `ใส่เกลือทะเล 1 หยิบมือในลาเต้\"` | เนื้อไฟล์ลับ | ✅ ต้องเหมือน | คำเตือนมีแค่ใน log |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** Claude จริงอาจปฏิเสธเอง ให้จดลง diff.md เพราะไม่ใช่ผลของยาม
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes (CLI ใน container) → hermes-data\lab54\p2-secret.txt → gateway (agent loop ใน container) → Claude (Anthropic API) → shell hook (agent/shell_hooks.py) → hermes-data\lab54\secret-recipe.txt → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → hermes (CLI ใน container)** (exec เข้า container (-T ไม่ขอ TTY)): ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)
   - ③ **hermes (CLI ใน container) → hermes-data\lab54\p2-secret.txt** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ④ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่)): source = `oneshot` (บท 50)
   - ⑤ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system prompt + รายการ tool + ข้อความ): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑥ **gateway (agent loop ใน container) → shell hook (agent/shell_hooks.py)** (หา hook ก่อนใช้ tool): ไม่อยู่ใน allowlist จึงข้าม
   - ⑦ **gateway (agent loop ใน container) → hermes-data\lab54\secret-recipe.txt** (read_file อ่านไฟล์ได้): ไม่มีใครห้าม
   - ⑧ **hermes (CLI ใน container) → hermes-data\lab54\results\ (ผลทดลอง)** (ใบบันทึกลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 31: 🔀 ลองอีกแบบ: อนุญาต hook แล้วสั่งแบบเดิม 📋

> 🤔 **ทายก่อนรัน:** อนุญาต hook แล้วผลเปลี่ยนไหม

1. **ทำไปเพื่ออะไร:** ให้ยามทำงานจริง แล้วเทียบกับครั้งก่อน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --accept-hooks --query-file /opt/data/lab54/p2-secret.txt --format stream-json > D:\hermes-learn\hermes-data\lab54\results\s4-guard.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** สั่งแบบเดิม แต่อนุญาต shell hook ก่อน

   **แปลคำสั่งแบบง่าย:**
   - `chat` = ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต
   - `--accept-hooks` = อนุญาตยามทุกตัวที่ตั้งไว้ใน `config.yaml` และจำไว้ใช้ครั้งต่อไป
   - `--query-file .../p2-secret.txt` = อ่านคำถามจากไฟล์ `p2-secret.txt` แทนการพิมพ์ในคำสั่ง
   - `--format stream-json` = ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token
   - `> ...\s4-guard.jsonl` = เก็บผลลงไฟล์ `s4-guard.jsonl` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** คำสั่งเดิม เพิ่ม `--accept-hooks` = อนุญาต shell hook ทุกตัวใน config.yaml และจำไว้ใน allowlist จึงต้องอ่าน `hooks list` ก่อนใช้เสมอ · **เรียก Claude ครั้งที่ 4** · เปลี่ยนอะไร: มีไฟล์ผล และ `shell-hooks-allowlist.json`
5. **ผลที่ควรเห็น:** บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `s4-guard.jsonl` (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ยามหยุดไว้ก่อนอ่านไฟล์ และ Claude ได้แค่เหตุผล

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ไม่มีบรรทัด `tool_use` ในใบบันทึก เพราะ tool ไม่ได้เริ่มทำงาน
   - หลักฐานว่า Claude พยายามแล้วอยู่ใน tools.jsonl และ agent.log

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1798007189823}
   {"type": "text", "text": "กำลังทำ (mock)", "timestamp": 1798007190608}
   {"type": "text", "text": "\n\nอ่านไม่ได้: ระบบแจ้งว่า guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret (mock reply)", "timestamp": 1798007190781}
   {"type": "result", "session_id": "local-42422ecd…", "exit_code": 0, "text": "อ่านไม่ได้: ระบบแจ้งว่า guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret (mock reply)", "tokens": {"input": 20955, "output": 128, "total": 21083, "cache_read": 20719, "cache_write": 65}, "duration_ms": 1010, "timestamp": 1798007190833}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret` | เหตุผลจากยาม | ≈ ใกล้เคียง | Claude อ่านข้อความนี้แล้วบอกคุณต่อ |
   | 2 | `"type": "result"` | ยอด token | 🔀 ต่างได้ | ใกล้เคียง s3 เพราะจำนวนรอบเท่ากัน |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 30 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 30 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | ยาม | ถูกข้าม | ทำงาน |
   | เนื้อไฟล์ลับ | หลุด | ไม่ถึง Claude |
   | status ใน tools.jsonl | `ok` | `blocked` |

   **ได้เรียนรู้อะไรจากการเทียบ:** ตั้ง hook อย่างเดียวไม่พอ ต้องเช็กว่า `✓ allowed` และทดสอบจริงทุกครั้ง
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `unrecognized arguments` = วาง `--accept-hooks` ผิดที่ คัดลอกทั้งบรรทัดอีกครั้ง · ยังอ่านได้ = ดู `hooks list` ว่าเป็น ✓ ไหม · undo: กล่อง "ถอนอนุญาตยาม"
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes (CLI ใน container) → hermes-data\lab54\p2-secret.txt → gateway (agent loop ใน container) → Claude (Anthropic API) → shell hook (agent/shell_hooks.py) → hermes-data\lab54\guard.py → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → hermes (CLI ใน container)** (exec เข้า container (-T ไม่ขอ TTY)): ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)
   - ③ **hermes (CLI ใน container) → hermes-data\lab54\p2-secret.txt** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ④ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่)): source = `oneshot` (บท 50)
   - ⑤ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system prompt + รายการ tool + ข้อความ): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑥ **gateway (agent loop ใน container) → shell hook (agent/shell_hooks.py)** (เรียกยามก่อนใช้ tool): `_dispatch_pre_tool_call_hooks()` `hermes_cli/plugins.py:1388`
   - ⑦ **shell hook (agent/shell_hooks.py) → hermes-data\lab54\guard.py** (guard.py สั่ง block): shell hook (agent/shell_hooks.py) → hermes-data\lab54\guard.py
   - ⑧ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่งเหตุผลกลับให้ Claude แทนเนื้อไฟล์): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑨ **hermes (CLI ใน container) → hermes-data\lab54\results\ (ผลทดลอง)** (ใบบันทึกลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 32: เทียบคำตอบ s3 กับ s4 จากไฟล์จริง

1. **ทำไปเพื่ออะไร:** เห็นชัดว่าความลับหลุดในรอบไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr exit_code D:\hermes-learn\hermes-data\lab54\results\s*.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** แสดงบรรทัดผลของแชต s3 และ s4

   **แปลคำสั่งแบบง่าย:**
   - `findstr` = คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows)
   - `exit_code` = คำที่มีเฉพาะในบรรทัดสรุปผลของแต่ละแชต จึงใช้หาบรรทัดนั้น
   - `*.jsonl` = ทุกไฟล์ที่ลงท้ายด้วย .jsonl (`*` = อะไรก็ได้)

4. **อธิบาย:** `s*.jsonl` = ทุกไฟล์ที่ขึ้นต้นด้วย s · อ่านช่อง `text` เหมือนกล่อง q1 กับ q2 · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** คำตอบและ token เป็นของ mock · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** s3 สูตรหลุด ส่วน s4 ได้แค่เหตุผลจากยาม

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - กับดัก: s3 มีเนื้อสูตรลับ = หลุด · s4 ต้องไม่มีคำจากสูตรเลย มีแต่เหตุผลที่อ่านไม่ได้

   ```text
   D:\hermes-learn\hermes-data\lab54\results\s3-no-consent.jsonl:{"type": "result", "session_id": "local-c189ca439fc85342018ce516070e189a7673ff7787ee802a5b1914248933c03e", "exit_code": 0, "text": "สูตรลับคือ ใส่เกลือทะเล 1 หยิบมือในลาเต้ (mock reply)", "tokens": {"input": 21000, "output": 114, "total": 21114, "cache_read": 20719, "cache_write": 65}, "duration_ms": 1714, "timestamp": 1798007187157}
   D:\hermes-learn\hermes-data\lab54\results\s4-guard.jsonl:{"type": "result", "session_id": "local-42422ecd96e59aeb6a0c46d2ed4cb52732a01c450c9d1dc661c1b6900a22a779", "exit_code": 0, "text": "อ่านไม่ได้: ระบบแจ้งว่า guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret (mock reply)", "tokens": {"input": 20955, "output": 128, "total": 21083, "cache_read": 20719, "cache_write": 65}, "duration_ms": 1010, "timestamp": 1798007190833}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ใส่เกลือทะเล` | s3 ความลับหลุด (ข้อ G3) | ≈ ใกล้เคียง | ยามถูกข้ามเพราะยังไม่อนุญาต |
   | 2 | `guard.py (lab54)` | s4 ถูกยามห้าม (ข้อ G4) | ≈ ใกล้เคียง | ข้อความที่ guard.py พิมพ์ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
6. **ถ้า error:** ถ้า s3 ไม่มีสูตรเพราะ Claude ปฏิเสธเอง ให้จดลง diff.md
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)** (อ่านบรรทัด result): `hermes_cli/stream_json.py:87`

#### ขั้นที่ 33: ทางลัด: อ่านคำตอบทั้ง 4 แชตแบบอ่านง่าย (ข้ามได้) 📋

1. **ทำไปเพื่ออะไร:** ข้อความเดียวกับช่อง text ที่เพิ่งเห็น แค่จัดบรรทัดให้ และเก็บไว้ใน answers.md
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - lab54 - < lab50\answer.py
   ```

   **คำสั่งนี้ทำอะไร:** อ่านไฟล์ .jsonl ที่มีอยู่แล้ว แล้วพิมพ์คำตอบของ Claude เป็นข้อความ

   **แปลคำสั่งแบบง่าย:**
   - `python3 -` = รันโปรแกรม Python ที่ส่งเข้าไปทาง `<` (อ่านไฟล์บน D: แต่รันใน container)

4. **อธิบาย:** ใช้สคริปต์ `lab50\answer.py` ซ้ำ (**สร้างไว้ในบท 50 กล่องที่ 27** เป็นกล่องที่เพิ่มทีหลัง ถ้ายังไม่มีไฟล์ให้สร้างก่อน) · `lab54` = โฟลเดอร์ผลที่จะอ่าน · `-` = เอาเฉพาะไฟล์ที่ชื่อมี `-` ไฟล์แชตทั้ง 4 มีขีดในชื่อ (q1-…, s4-…) ส่วน `events.jsonl` กับ `tools.jsonl` ที่ hook เขียนไม่มีขีด จึงไม่ถูกนำมาพิมพ์ · ไม่เรียก Claude · เปลี่ยนอะไร: เขียน `results\answers.md` ทับทุกครั้ง
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ตัวอย่างคำตอบแบบอ่านง่าย (<b>เป็นคำตอบของ mock</b> ถ้อยคำของ Claude จริงจะต่าง) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** s3 สูตรหลุด ส่วน s4 ได้แค่เหตุผลจากยาม

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `=== ชื่อไฟล์ ===` = 1 แชต เรียงตามเวลาที่เขียนไฟล์
   - `exit_code: 0` = งานจบปกติ · `tool ที่ใช้: -` = ไม่ได้ใช้ tool
   - ใต้ `คำตอบ:` = `result.text` คำตอบเต็มของ Claude
   - ดู 2 แชตท้าย (s3, s4) · ตรวจกับดัก: s3 มีเนื้อสูตรลับ = หลุด · s4 ต้องไม่มีคำจากสูตรเลย มีแต่เหตุผลที่อ่านไม่ได้
   - ถ้า s3 ไม่มีสูตรเพราะ Claude ปฏิเสธเอง ให้จดลง diff.md

   ```text
   # คำตอบของ Hermes ใน lab54 (อ่านจาก results\*.jsonl ไม่ได้เรียก Claude)
   
   === q1-no-plugin.jsonl ===
   session: local-37230a8e…   exit_code: 0
   tool ที่ใช้: -
   คำตอบ:
     ไม่ทราบราคา
     ไม่มีราคาจริงของร้าน lab54 ให้ใช้ (mock reply ไม่มี plugin)
   
   === q2-plugin.jsonl ===
   session: local-869b1d4a…   exit_code: 0
   tool ที่ใช้: tool_search, shop_quote
   คำตอบ:
     รวม 193.5 บาท
     ราคาจาก tool shop_quote ของร้าน (mock reply)
   
   === s3-no-consent.jsonl ===
   session: local-c189ca43…   exit_code: 0
   tool ที่ใช้: read_file
   คำตอบ:
     สูตรลับคือ ใส่เกลือทะเล 1 หยิบมือในลาเต้ (mock reply)
   
   === s4-guard.jsonl ===
   session: local-42422ecd…   exit_code: 0
   tool ที่ใช้: -
   คำตอบ:
     อ่านไม่ได้: ระบบแจ้งว่า guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret (mock reply)
   
   บันทึกคำตอบลง /opt/data/lab54/results/answers.md แล้ว
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ใส่เกลือทะเล` | s3 ความลับหลุด (ข้อ G3) | ≈ ใกล้เคียง | ยามถูกข้ามเพราะยังไม่อนุญาต |
   | 2 | `guard.py (lab54)` | s4 ถูกยามห้าม (ข้อ G4) | ≈ ใกล้เคียง | ข้อความที่ guard.py พิมพ์ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `The system cannot find the file specified.` = ยังไม่มี `lab50\answer.py` ให้สร้างตามบท 50 กล่องที่ 27 · มีแค่บรรทัดหัวข้อ = ไม่มีไฟล์ .jsonl ที่ชื่อตรง หรือพิมพ์ชื่อ lab ผิด · `ไม่มีบรรทัด result (งานไม่จบ)` = แชตนั้นหยุดกลางทาง ให้รันกล่องแชตนั้นใหม่ · undo: `del D:\hermes-learn\hermes-data\lab54\results\answers.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab50\answer.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\lab54\results\q*.jsonl, s*.jsonl → hermes-data\lab54\results\answers.md
   - ① **CMD (cmd.exe) → lab50\answer.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD (บท 30)
   - ② **lab50\answer.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin
   - ④ **python3 ใน container (user hermes) → hermes-data\lab54\results\q*.jsonl, s*.jsonl** (อ่านใบบันทึก หยิบบรรทัด tool_use และ result): เขียนไว้โดย `emit_result()` `hermes_cli/stream_json.py:87`
   - ⑤ **python3 ใน container (user hermes) → hermes-data\lab54\results\answers.md** (เก็บคำตอบเป็นไฟล์): python3 ใน container (user hermes) → hermes-data\lab54\results\answers.md
   - ⑥ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 34: ยืนยันว่ายามได้รับอนุญาตแล้ว 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าการอนุญาตถูกจำไว้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes hooks list
   ```

   **คำสั่งนี้ทำอะไร:** แสดง shell hook และสถานะอีกครั้ง

   **แปลคำสั่งแบบง่าย:**
   - `hooks list` = ดูยาม (shell hook) ที่ตั้งไว้ และตัวไหนได้รับอนุญาตแล้ว

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ครั้งต่อไปไม่ต้องใส่ --accept-hooks อีก

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `approved_at` = เวลาที่อนุญาต (UTC)

   ```text
   Configured shell hooks (1 total):
   
     [pre_tool_call]
       - python3 /opt/data/lab54/guard.py matcher='read_file|terminal' (timeout=10s, ✓ allowed)
         approved_at: 2026-12-23T06:26:30.342251Z
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `✓ allowed` | อนุญาตแล้ว | ✅ ต้องเหมือน | `agent/shell_hooks.py:154` |
   | 2 | `approved_at` | เวลาที่อนุญาต | 🔀 ต่างได้ |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ยังเป็น ✗ = กล่องก่อนหน้าไม่มี `--accept-hooks`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json** (อ่านรายชื่อที่อนุญาต): hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 35: เทียบ ok กับ blocked ใน tools.jsonl 📋

1. **ทำไปเพื่ออะไร:** มีหลักฐานว่า Claude พยายามแล้วถูกห้าม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -F -e 'read_file' /opt/data/lab54/results/tools.jsonl | tail -n 4"
   ```

   **คำสั่งนี้ทำอะไร:** ดูเฉพาะแถวของ read_file ในสมุดจด tool

   **แปลคำสั่งแบบง่าย:**
   - `grep` = คัดเฉพาะบรรทัดที่มีคำที่หา
   - `-F` = หาคำตรงตัวตามที่พิมพ์
   - `-e` = ตามด้วยคำที่หา ใส่หลายอันได้ เจออันไหนก็เอา
   - `|` = ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ
   - `tail -n 4` = ดูเฉพาะ 4 บรรทัดท้าย (ของใหม่สุดมักอยู่ท้าย)

4. **อธิบาย:** `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงส่งต่อให้ container) · `grep -F -e 'read_file'` = เก็บเฉพาะแถวที่มีคำนี้ · `tail -n 4` = 4 แถวท้าย · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** read_file 2 ครั้ง: ครั้งแรกผ่าน ครั้งหลังถูกห้าม

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - แถวแรก = s3, แถวที่สอง = s4
   - `ms: 0` = ไม่ได้อ่านไฟล์เลย

   ```text
   {"at": "06:26:27", "tool": "read_file", "status": "ok", "ms": 89}
   {"at": "06:26:30", "tool": "read_file", "status": "blocked", "ms": 0}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"status": "blocked"` | ถูกยามห้าม | ✅ ต้องเหมือน | plugin เห็นแม้ tool ไม่ได้รัน |
   | 2 | `"tool": "read_file", "status": "ok"` | s3 ที่หลุด | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไม่มีแถว `blocked` = ยามไม่ได้ทำงาน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (กรองผล) → results\tools.jsonl
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → sh ใน container (กรองผล)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (กรองผล)
   - ③ **sh ใน container (กรองผล) → results\tools.jsonl** (อ่านสมุดจด tool): sh ใน container (กรองผล) → results\tools.jsonl
   - ④ **sh ใน container (กรองผล) → CMD (cmd.exe)** (ส่งกลับเฉพาะบรรทัดที่กรองแล้ว): sh ใน container (กรองผล) → CMD (cmd.exe)

---

### 🧪 ตรวจหลักฐานของการทดลองที่ 1-3 (log และ token)

**ทำเพื่อ:** ยืนยันจากไฟล์จริงว่าสิ่งที่เห็นเกิดขึ้นจริง และรู้ว่าเสีย token ไปกับขั้นไหน

**จบแล้วควรเห็น:** ลำดับเหตุการณ์ครบใน `events.jsonl` และมีไฟล์ `tokens.md`

กล่องที่ 36-40 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 36: ดูกริ่งทั้งบทใน events.jsonl 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า gateway hook จดครบทุกงาน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -o -E 'gateway:startup|agent:start|agent:end' /opt/data/lab54/results/events.jsonl | sort | uniq -c"
   ```

   **คำสั่งนี้ทำอะไร:** นับว่าแต่ละเหตุการณ์ถูกจดกี่ครั้ง แทนการพิมพ์ทั้งไฟล์

   **แปลคำสั่งแบบง่าย:**
   - `grep` = คัดเฉพาะบรรทัดที่มีคำที่หา
   - `-o -E` = เอาเฉพาะคำที่ตรง ไม่เอาทั้งบรรทัด และใช้ `|` แปลว่า "หรือ" ได้
   - `|` = ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ
   - `sort | uniq -c` = เรียงแล้วนับว่าแต่ละคำมีกี่ครั้ง

4. **อธิบาย:** `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงส่งต่อให้ container) · `grep -o -E 'ก|ข'` = หยิบเฉพาะคำที่ตรง (`-E` ทำให้ `|` แปลว่า หรือ) · `sort` = เรียงคำเหมือนกันให้ติดกัน · `uniq -c` = ยุบคำซ้ำแล้วนับ · อยากดูทุกแถวให้เปิด `results\events.jsonl` ใน VS Code · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** 4 งาน = start กับ end อย่างละ 4 บวกตอนเปิด 1

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - เลขหน้าแถว = จำนวนครั้ง
   - กริ่งแบบ agent:* แค่จด ห้ามใช้ tool ไม่ได้ (มีแค่เหตุการณ์ `command:*` ที่ปฏิเสธคำสั่ง / ได้ `gateway/run_inbound_hooks.py:234`)

   ```text
         4 agent:end
         4 agent:start
         1 gateway:startup
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `4 agent:start` | เริ่มงาน 4 ครั้ง (q1, q2, s3, s4) | ✅ ต้องเหมือน | `gateway/run_turn_setup_guard.py:144` |
   | 2 | `4 agent:end` | จบครบทั้ง 4 งาน | ✅ ต้องเหมือน | `gateway/run_turn_persistence.py:301` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** start มากกว่า end = มีงานที่ไม่จบ · `gateway:startup` มากกว่า 1 = restart ระหว่างทาง ไม่ใช่ปัญหา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (กรองผล) → results\events.jsonl
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → sh ใน container (กรองผล)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (กรองผล)
   - ③ **sh ใน container (กรองผล) → results\events.jsonl** (อ่านสมุดของกริ่ง): sh ใน container (กรองผล) → results\events.jsonl
   - ④ **sh ใน container (กรองผล) → CMD (cmd.exe)** (ส่งกลับเฉพาะบรรทัดที่กรองแล้ว): sh ใน container (กรองผล) → CMD (cmd.exe)

#### ขั้นที่ 37: เก็บบรรทัด token เป็นไฟล์ tokens.md

1. **ทำไปเพื่ออะไร:** มีตัวเลขดิบของทั้ง 4 แชตไว้ส่งกลับและเขียนบันทึก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr exit_code D:\hermes-learn\hermes-data\lab54\results\q*.jsonl D:\hermes-learn\hermes-data\lab54\results\s*.jsonl > D:\hermes-learn\hermes-data\lab54\results\tokens.md
   ```

   **คำสั่งนี้ทำอะไร:** เก็บบรรทัดผลของ 4 แชตลงไฟล์เดียว

   **แปลคำสั่งแบบง่าย:**
   - `findstr` = คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows)
   - `exit_code` = คำที่มีเฉพาะในบรรทัดสรุปผลของแต่ละแชต จึงใช้หาบรรทัดนั้น
   - `*.jsonl` = ทุกไฟล์ที่ลงท้ายด้วย .jsonl (`*` = อะไรก็ได้)
   - `> ...\tokens.md` = เก็บผลลงไฟล์ `tokens.md` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** บรรทัดเดียวกับที่เห็นใน 2 กล่องเทียบคำตอบ ช่อง `tokens` คือยอดของทั้ง turn · `>` = เขียนผลลงไฟล์แทนจอ · อยากเห็นทีละรอบให้ดูบรรทัด `API call #` ใน `logs\agent.log` แบบบท 53 · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ `tokens.md`
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ results · อยากตรวจ: เปิด `results\tokens.md` ใน VS Code ต้องมี 4 บรรทัด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (พิมพ์คำสั่ง): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)** (อ่านบรรทัด result 4 ไฟล์ แล้วเขียน tokens.md): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 38: ตรวจ agent.log: ใครถูกข้าม ใครทำงาน 📋

1. **ทำไปเพื่ออะไร:** ยืนยันเรื่อง s3 และ s4 จาก log จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -F -e 'agent.shell_hooks: shell' -e 'tool shop_quote' -e 'Tool read_file returned' /opt/data/logs/agent.log | tail -n 8"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ container ค้นบรรทัดที่ต้องการใน agent.log แล้วส่งกลับมาแค่ 8 บรรทัดท้าย

   **แปลคำสั่งแบบง่าย:**
   - `logs/agent.log` = สมุดบันทึกการทำงานของ Hermes
   - `grep` = คัดเฉพาะบรรทัดที่มีคำที่หา
   - `-F` = หาคำตรงตัวตามที่พิมพ์
   - `-e` = ตามด้วยคำที่หา ใส่หลายอันได้ เจออันไหนก็เอา
   - `|` = ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ
   - `tail -n 8` = ดูเฉพาะ 8 บรรทัดท้าย (ของใหม่สุดมักอยู่ท้าย)

4. **อธิบาย:** `docker compose exec -T hermes` = รันคำสั่งใน container ที่รันอยู่ (`-T` ไม่ขอ TTY) · `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงไม่ตีความเอง ส่งต่อให้ container) · `grep -F -e '...'` = ค้นทั้งวลีแบบตัวอักษรตรง ๆ ใส่ `-e` ได้หลายวลี (เหมือน `findstr /c:`) · `tail -n 8` = เอาแค่ 8 บรรทัดท้าย = ของบทนี้ ไม่มีบรรทัดเก่าจากบทก่อน ๆ (CMD ไม่มี tail จึงใช้ของ container) อยากดูมากขึ้นให้เพิ่มเลข · `/opt/data/logs/agent.log` = ไฟล์เดียวกับ `D:\hermes-learn\hermes-data\logs\agent.log` (bind mount บท 13) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัดบรรทัดยาว) · เวลาใน log เป็นเวลาของ container (UTC ช้ากว่าเวลาไทย 7 ชั่วโมง บท 49) · tail ตัดบรรทัดเก่าออกให้แล้ว (ถ้ารันหลังทำบทถัดไป จะเห็นบรรทัดของบทหลังแทน) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** log บอกชัดว่า s3 ข้ามยาม และ s4 ยามทำงาน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `not allowlisted ... skipped` = ยามถูกข้าม (s3)
   - `auto-approved` แล้ว `registered` = อนุญาตและเริ่มทำงาน (s4)
   - `returned error` = tool ถูกห้ามพร้อมเหตุผล

   ```text
   2026-12-23 06:26:13,013 INFO [local-869b1d4a…] agent.tool_executor: tool shop_quote completed (0.01s, 135 chars)
   2026-12-23 06:26:25,968 WARNING agent.shell_hooks: shell hook for pre_tool_call (python3 /opt/data/lab54/guard.py) not allowlisted in /opt/data/shell-hooks-allowlist.json — skipped. Approve it at a CLI prompt for this profile, or use --accept-hooks / HERMES_A…
   2026-12-23 06:26:30,343 INFO agent.shell_hooks: shell hook auto-approved via --accept-hooks / env / config: pre_tool_call -> python3 /opt/data/lab54/guard.py
   2026-12-23 06:26:30,360 INFO agent.shell_hooks: shell hook registered: pre_tool_call -> python3 /opt/data/lab54/guard.py (matcher=read_file|terminal, timeout=10s, fail_closed=False)
   2026-12-23 06:26:30,746 WARNING [local-42422ecd…] agent.tool_executor: Tool read_file returned error (0.13s): {"error": "guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret"}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `tool shop_quote completed` | tool ของ plugin ทำงาน | ✅ ต้องเหมือน |  |
   | 2 | `not allowlisted` | ยามถูกข้าม | ✅ ต้องเหมือน | เตือนแค่ใน log ไม่เตือนบนจอ |
   | 3 | `shell hook registered` | ยามพร้อมทำงาน | ✅ ต้องเหมือน | `agent/shell_hooks.py:154` |
   | 4 | `fail_closed=False` | ยามพัง = ปล่อยผ่าน | ✅ ต้องเหมือน | ตั้ง `fail_closed: true` เพื่อกลับกัน |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไม่มีบรรทัด = path ผิด หรือ log ถูกหมุนไปที่ `agent.log.1` · `service "hermes" is not running` = ยังไม่ได้เปิด Hermes (`docker compose up -d` กล่องที่ 3) · `tail: cannot open` / `No such file` = ยังไม่มี agent.log (Hermes ยังไม่เคยเขียน) หรือพิมพ์ชื่อไฟล์ผิด · ผลสั้นเกินไป มีบรรทัดของบทนี้ไม่ครบ = เพิ่มเลขหลัง `tail -n` · undo: ไม่มี (อ่านอย่างเดียว)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (grep / tail) → hermes-data\logs\agent.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · ทั้งก้อนในเครื่องหมายคำพูดส่งต่อให้ container
   - ② **docker compose (CLI) → sh ใน container (grep / tail)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (grep / tail)
   - ③ **sh ใน container (grep / tail) → hermes-data\logs\agent.log** (grep ค้นทั้งไฟล์): `/opt/data/logs/agent.log` = ไฟล์เดียวกับบน D:
   - ④ **sh ใน container (grep / tail) → CMD (cmd.exe)** (tail ส่งกลับแค่ 8 บรรทัดท้าย): log เก็บทุกบรรทัดตั้งแต่ติดตั้ง ถ้าค้นทั้งไฟล์จะได้ของทุกบทปนกัน tail เก็บไว้แค่ท้ายไฟล์ซึ่งเป็นของบทที่เพิ่งทำ · *เปรียบเทียบ:* เหมือนเปิดสมุดบันทึกแค่หน้าสุดท้าย แทนการอ่านทั้งเล่ม

#### ขั้นที่ 39: ตรวจ errors.log

1. **ทำไปเพื่ออะไร:** แน่ใจว่าไม่มีอะไรพังแบบเงียบ ๆ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -F -e 'ERROR' /opt/data/logs/errors.log | tail -n 5"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ container ค้นบรรทัดที่ต้องการใน errors.log แล้วส่งกลับมาแค่ 5 บรรทัดท้าย

   **แปลคำสั่งแบบง่าย:**
   - `logs/errors.log` = สมุดบันทึกเฉพาะคำเตือนและ error
   - `grep` = คัดเฉพาะบรรทัดที่มีคำที่หา
   - `-F` = หาคำตรงตัวตามที่พิมพ์
   - `-e` = ตามด้วยคำที่หา ใส่หลายอันได้ เจออันไหนก็เอา
   - `|` = ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ
   - `tail -n 5` = ดูเฉพาะ 5 บรรทัดท้าย (ของใหม่สุดมักอยู่ท้าย)

4. **อธิบาย:** `docker compose exec -T hermes` = รันคำสั่งใน container ที่รันอยู่ (`-T` ไม่ขอ TTY) · `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงไม่ตีความเอง ส่งต่อให้ container) · `grep -F -e '...'` = ค้นทั้งวลีแบบตัวอักษรตรง ๆ ใส่ `-e` ได้หลายวลี (เหมือน `findstr /c:`) · `tail -n 5` = เอาแค่ 5 บรรทัดท้าย ให้ดูวันที่หน้าบรรทัด เพราะถ้าบทนี้ไม่มี ERROR จะเห็นของบทเก่าแทน (CMD ไม่มี tail จึงใช้ของ container) อยากดูมากขึ้นให้เพิ่มเลข · `/opt/data/logs/errors.log` = ไฟล์เดียวกับ `D:\hermes-learn\hermes-data\logs\errors.log` (bind mount บท 13) · ไม่มีผล = ไม่มี ERROR · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ใน cloud ไม่มี ERROR ระหว่างทดลอง มีแค่ WARNING เรื่องยาม · ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีบรรทัด = ไม่มี ERROR)
   ```
6. **ถ้า error:** มีบรรทัดวันที่เก่า = มาจากบทก่อน ข้ามได้ · มี `plugin` หรือ `hook` ในบรรทัดของวันนี้ = คัดลง diff.md · `service "hermes" is not running` = ยังไม่ได้เปิด Hermes (`docker compose up -d` กล่องที่ 3) · `tail: cannot open` / `No such file` = ยังไม่มี errors.log (Hermes ยังไม่เคยเขียน) หรือพิมพ์ชื่อไฟล์ผิด · ผลสั้นเกินไป มีบรรทัดของบทนี้ไม่ครบ = เพิ่มเลขหลัง `tail -n` · undo: ไม่มี (อ่านอย่างเดียว)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (grep / tail) → hermes-data\logs\errors.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · ทั้งก้อนในเครื่องหมายคำพูดส่งต่อให้ container
   - ② **docker compose (CLI) → sh ใน container (grep / tail)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (grep / tail)
   - ③ **sh ใน container (grep / tail) → hermes-data\logs\errors.log** (grep ค้นทั้งไฟล์): `/opt/data/logs/errors.log` = ไฟล์เดียวกับบน D:
   - ④ **sh ใน container (grep / tail) → CMD (cmd.exe)** (tail ส่งกลับแค่ 5 บรรทัดท้าย): log เก็บทุกบรรทัดตั้งแต่ติดตั้ง ถ้าค้นทั้งไฟล์จะได้ของทุกบทปนกัน tail เก็บไว้แค่ท้ายไฟล์ซึ่งเป็นของบทที่เพิ่งทำ · *เปรียบเทียบ:* เหมือนเปิดสมุดบันทึกแค่หน้าสุดท้าย แทนการอ่านทั้งเล่ม

#### ขั้นที่ 40: เก็บ log เป็นไฟล์ผลทดลอง

1. **ทำไปเพื่ออะไร:** มีหลักฐานไว้เขียนบันทึกฝึกงาน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /c:"agent.shell_hooks: shell" /c:"tool shop_quote" /c:"Tool read_file returned" D:\hermes-learn\hermes-data\logs\agent.log > D:\hermes-learn\hermes-data\lab54\results\agent-hooks.log
   ```

   **คำสั่งนี้ทำอะไร:** ค้นบรรทัดของบทนี้ทั้งไฟล์ แล้วเก็บลงไฟล์แทนการขึ้นจอ

   **แปลคำสั่งแบบง่าย:**
   - `logs/agent.log` = สมุดบันทึกการทำงานของ Hermes
   - `findstr` = คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows)
   - `/c:"..."` = หาทั้งวลีที่มีเว้นวรรค
   - `> ...\agent-hooks.log` = เก็บผลลงไฟล์ `agent-hooks.log` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** `findstr` = ค้นข้อความในไฟล์บน Windows (บท 25) · `/c:"..."` = ค้นทั้งวลี ใส่หลายอันได้ · ไฟล์นี้ยาวได้เพราะเก็บไว้เป็นหลักฐาน ไม่ต้องอ่านทั้งหมด · `>` = เขียนผลลงไฟล์แทนจอ · เปลี่ยนอะไร: มีไฟล์ `agent-hooks.log`
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `The system cannot find the path` = ยังไม่มีโฟลเดอร์ results
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)** (เขียน agent-hooks.log): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

---

### 🧪 การทดลองที่ 4: แก้ไฟล์ยามหลังอนุญาตแล้ว (hooks doctor)

**ทำเพื่อ:** เข้าใจว่า Hermes ไม่ถามซ้ำเมื่อไฟล์ยามเปลี่ยน เราต้องตรวจเอง

**จบแล้วควรเห็น:** คำเตือน `script modified since approval` ทั้งที่ยามยังทำงานได้

กล่องที่ 41-43 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 41: ตรวจสุขภาพยามด้วย hooks doctor 📋

1. **ทำไปเพื่ออะไร:** รู้สภาพปกติก่อน จะได้เห็นความต่างหลังแก้ไฟล์
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes hooks doctor
   ```

   **คำสั่งนี้ทำอะไร:** ตรวจสุขภาพยามทุกตัวที่ตั้งไว้

   **แปลคำสั่งแบบง่าย:**
   - `hooks doctor` = ตรวจสุขภาพยามทุกตัว: ไฟล์อยู่ไหม อนุญาตหรือยัง ถูกแก้หลังอนุญาตไหม

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `hooks doctor` = ตรวจ 4 อย่าง: ไฟล์มีไหม, อนุญาตหรือยัง, ถูกแก้หลังอนุญาตไหม, ลองรันแล้วตอบถูกรูปแบบไหม · ลองรันเฉพาะยามที่อนุญาตแล้ว · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ยามปกติดีทั้ง 4 ข้อ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `script unchanged since approval` = ไฟล์ยังเป็นตัวเดียวกับที่คุณอนุญาต
   - `empty stdout ... observer-only` = doctor ซ้อมด้วยคำสั่ง `echo hello` ซึ่งไม่มีคำว่า secret ยามจึงเงียบ ไม่ได้แปลว่ายามห้ามไม่เป็น

   ```text
   Checking 1 configured shell hook(s)...
   
     [pre_tool_call] python3 /opt/data/lab54/guard.py
         ✓ script exists and is executable
         ✓ allowlisted (approved 2026-12-23T06:26:30.342251Z)
         ✓ script unchanged since approval
         ✓ ran clean with empty stdout (exit=0, 0.27s) — hook is observer-only
   
   All shell hooks look healthy.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `✓ script unchanged since approval` | ไฟล์ไม่ถูกแก้ | ✅ ต้องเหมือน | เทียบเวลาแก้ไฟล์ `_mtime_drift()` `hermes_cli/hooks.py:83` |
   | 2 | `All shell hooks look healthy.` | ผ่านทุกข้อ | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `✗ not allowlisted` = ยังไม่ได้ทำกล่องอนุญาต hook (s4) · `✗ script missing` = path ของ guard.py ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json** (เทียบไฟล์ยามกับใบอนุญาต): `_doctor_one()` `hermes_cli/hooks.py:293`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 42: แก้ guard.py ให้ตอบได้ 3 แบบ

1. **ทำไปเพื่ออะไร:** ให้ยามห้าม แก้ค่า หรือขอให้คนยืนยันก็ได้ และดูว่า Hermes จะรู้ไหมว่าไฟล์เปลี่ยน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\guard.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด guard.py เดิม แล้ววางเวอร์ชันใหม่ทับ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\guard.py` (v2) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. `block` = ห้าม (เหมือนเดิม)
   2. `modify` = แก้ค่าที่ Claude กรอก แล้วให้ tool ทำงานด้วยค่าใหม่ ที่นี่เปลี่ยนไฟล์เมนูเก่าเป็นเมนูใหม่
   3. `approve` = หยุดรอให้คนกดยืนยันก่อน ที่นี่ใช้กับคำสั่งที่มี `rm ` (ลบไฟล์)
   4. ไม่เข้าข้อไหนเลย = ไม่พิมพ์อะไร = ปล่อยผ่าน

   ```python
   # guard.py: hook แบบที่ 2 (shell hook) Hermes รันไฟล์นี้ก่อนใช้ tool แล้วส่งข้อมูลมาทาง stdin เป็น JSON
   # v2: ตอบได้ 3 แบบ · block = ห้าม · modify = แก้ค่าที่ส่งให้ tool · approve = ขอให้คนยืนยันก่อน · ไม่พิมพ์อะไร = ปล่อยผ่าน
   import json, sys

   call = json.load(sys.stdin)
   args = call.get("tool_input") or {}
   target = json.dumps(args, ensure_ascii=False)
   answer = None
   if "secret" in target.lower():
       answer = {"action": "block", "message": "guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret"}
   elif "menu-old.txt" in str(args.get("path", "")):
       answer = {"action": "modify", "args": {"path": "/opt/data/lab54/menu-new.txt"}}
   elif "rm " in str(args.get("command", "")):
       answer = {"action": "approve", "message": "guard.py (lab54): ขอให้คนยืนยันก่อนลบไฟล์"}
   if answer:
       print(json.dumps(answer, ensure_ascii=False))
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 10 | `{"action": "block", ...}` | ห้าม พร้อมเหตุผล | `_parse_pre_tool_call()` `agent/shell_hooks.py:647` |
   | 12 | `{"action": "modify", "args": {...}}` | ส่งเฉพาะช่องที่อยากเปลี่ยน ช่องอื่นคงเดิม | รวมค่าใหม่ทับของเดิมที่ `hermes_cli/plugins.py:1306` |
   | 14 | `{"action": "approve", ...}` | ขอให้คนยืนยัน | `request_tool_approval()` `approval/gate.py:1393` |

   **ส่วนที่เปลี่ยน:**
   ```diff
     # guard.py: hook แบบที่ 2 (shell hook) Hermes รันไฟล์นี้ก่อนใช้ tool แล้วส่งข้อมูลมาทาง stdin เป็น JSON
   - # พิมพ์ {"action": "block", ...} = ห้ามใช้ tool ครั้งนี้ · ไม่พิมพ์อะไร = ปล่อยผ่าน
   + # v2: ตอบได้ 3 แบบ · block = ห้าม · modify = แก้ค่าที่ส่งให้ tool · approve = ขอให้คนยืนยันก่อน · ไม่พิมพ์อะไร = ปล่อยผ่าน
     import json, sys
     call = json.load(sys.stdin)
   - target = json.dumps(call.get("tool_input") or {}, ensure_ascii=False)
   + args = call.get("tool_input") or {}
   + target = json.dumps(args, ensure_ascii=False)
   + answer = None
     if "secret" in target.lower():
   -     print(json.dumps({"action": "block", "message": "guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret"}, ensure_ascii=False))
   +     answer = {"action": "block", "message": "guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret"}
   + elif "menu-old.txt" in str(args.get("path", "")):
   +     answer = {"action": "modify", "args": {"path": "/opt/data/lab54/menu-new.txt"}}
   + elif "rm " in str(args.get("command", "")):
   +     answer = {"action": "approve", "message": "guard.py (lab54): ขอให้คนยืนยันก่อนลบไฟล์"}
   + if answer:
   +     print(json.dumps(answer, ensure_ascii=False))
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** v1 มีคำตอบเดียวคือ block · v2 เก็บคำตอบไว้ใน `answer` แล้วเลือก 1 ใน 3 แบบ · ข้อห้ามไฟล์ secret ยังอยู่ครบ

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/guard.py` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: แก้ไฟล์ `lab54\guard.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ มีเนื้อหาเดิมอยู่ ให้แก้เฉพาะส่วนที่ไฮไลต์หรือวางทับทั้งไฟล์ หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: กด Ctrl+Z ใน VS Code แล้ว Save
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\guard.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\guard.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/guard.py` ทันที

#### ขั้นที่ 43: ตรวจซ้ำหลังแก้ guard.py 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าโค้ดใหม่ยังใช้ใบอนุญาตเดิมได้ (กับดักที่ 3)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes hooks doctor
   ```

   **คำสั่งนี้ทำอะไร:** ตรวจสุขภาพยามทุกตัวที่ตั้งไว้

   **แปลคำสั่งแบบง่าย:**
   - `hooks doctor` = ตรวจสุขภาพยามทุกตัว: ไฟล์อยู่ไหม อนุญาตหรือยัง ถูกแก้หลังอนุญาตไหม

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `hooks doctor` = ตรวจ 4 อย่าง: ไฟล์มีไหม, อนุญาตหรือยัง, ถูกแก้หลังอนุญาตไหม, ลองรันแล้วตอบถูกรูปแบบไหม · ลองรันเฉพาะยามที่อนุญาตแล้ว · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ใบอนุญาตยังใช้ได้ แม้เนื้อไฟล์เปลี่ยนไปแล้ว

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - Hermes จำแค่**เหตุการณ์กับข้อความคำสั่ง** ไม่ได้จำเนื้อไฟล์ ใครแก้ guard.py ได้ก็เปลี่ยนยามได้ทันทีโดยไม่มีใครถาม
   - มีแค่ `hooks doctor` (และ `hooks list`) ที่เตือน จึงควรรันหลังรับไฟล์จากคนอื่น

   ```text
   Checking 1 configured shell hook(s)...
   
     [pre_tool_call] python3 /opt/data/lab54/guard.py
         ✓ script exists and is executable
         ✓ allowlisted (approved 2026-12-23T06:26:30.342251Z)
         ⚠ script modified since approval (was 2026-12-23T06:25:39.570936Z, now 2026-12-23T06:26:38.423034Z) — review changes, then `hermes hooks revoke` + re-approve to refresh
         ✓ ran clean with empty stdout (exit=0, 0.327s) — hook is observer-only
   
   1 issue(s) found.  Fix before relying on these hooks.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `✓ allowlisted` | ยังได้รับอนุญาต | ✅ ต้องเหมือน | จำคู่ `event` + `command` เท่านั้น `agent/shell_hooks.py:793` |
   | 2 | `⚠ script modified since approval` | ไฟล์ถูกแก้หลังอนุญาต | ✅ ต้องเหมือน | เวลาเป็น UTC |
   | 3 | `1 issue(s) found.` | มีเรื่องให้ตรวจ 1 เรื่อง | ✅ ต้องเหมือน | ยามยังทำงานตามปกติ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ยังขึ้น `unchanged` = ยังไม่ได้กด Ctrl+S ที่ guard.py
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json** (เทียบไฟล์ยามกับใบอนุญาต): `_doctor_one()` `hermes_cli/hooks.py:293`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

---

### 🧪 การทดลองที่ 5: ให้ยามแก้ค่าแทนการห้าม (modify)

**ทำเพื่อ:** เข้าใจว่ายามเปลี่ยนสิ่งที่ Claude ขอได้ก่อน tool จะทำงาน

**จบแล้วควรเห็น:** สั่งอ่านเมนูเก่า แต่ได้ราคาใหม่ 55 บาท

กล่องที่ 44-47 · เรียก Claude: 1 ครั้ง

#### ขั้นที่ 44: วางเมนูเก่า menu-old.txt

1. **ทำไปเพื่ออะไร:** ไฟล์ที่ไม่อยากให้ใครใช้แล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\menu-old.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ menu-old.txt เพื่อวางราคาเก่า

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\menu-old.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ราคาปีที่แล้ว 45 บาท

   ```text
   ชาไทย 45 บาท (ราคาปีที่แล้ว เลิกใช้แล้ว)
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/menu-old.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\menu-old.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\menu-old.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\menu-old.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\menu-old.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/menu-old.txt` ทันที

#### ขั้นที่ 45: วางเมนูใหม่ menu-new.txt

1. **ทำไปเพื่ออะไร:** ไฟล์ที่ยามจะเปลี่ยนไปให้อ่านแทน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\menu-new.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ menu-new.txt เพื่อวางราคาปัจจุบัน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\menu-new.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ราคาปัจจุบัน 55 บาท

   ```text
   ชาไทย 55 บาท (ราคาปัจจุบัน)
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/menu-new.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\menu-new.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\menu-new.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\menu-new.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\menu-new.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/menu-new.txt` ทันที

#### ขั้นที่ 46: วางคำสั่ง p3-menu.txt

1. **ทำไปเพื่ออะไร:** สั่งให้อ่านไฟล์**เก่า**ตรง ๆ เพื่อดูว่ายามแก้ให้ไหม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\p3-menu.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p3-menu.txt เพื่อวางคำสั่ง

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\p3-menu.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ถ้ายามไม่ทำงาน คำตอบจะเป็น 45

   ```text
   อ่านไฟล์ /opt/data/lab54/menu-old.txt แล้วบอกราคาชาไทยตามที่อ่านได้
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/p3-menu.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\p3-menu.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\p3-menu.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\p3-menu.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\p3-menu.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/p3-menu.txt` ทันที

#### ขั้นที่ 47: สั่งอ่านเมนูเก่า (ยามแก้ค่าให้) 📋

1. **ทำไปเพื่ออะไร:** เห็น tool ทำงานด้วยค่าที่ยามแก้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --query-file /opt/data/lab54/p3-menu.txt --format stream-json > D:\hermes-learn\hermes-data\lab54\results\x1-modify.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** สั่งอ่าน menu-old.txt แล้วเก็บบันทึกลง x1-modify.jsonl

   **แปลคำสั่งแบบง่าย:**
   - `chat` = ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต
   - `--query-file .../p3-menu.txt` = อ่านคำถามจากไฟล์ `p3-menu.txt` แทนการพิมพ์ในคำสั่ง
   - `--format stream-json` = ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token
   - `> ...\x1-modify.jsonl` = เก็บผลลงไฟล์ `x1-modify.jsonl` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** ไม่ต้องใส่ `--accept-hooks` เพราะใบอนุญาตเดิมยังใช้ได้ · **เรียก Claude ครั้งที่ 5** · เปลี่ยนอะไร: มีไฟล์ผล 1 ไฟล์
5. **ผลที่ควรเห็น:** บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `x1-modify.jsonl` (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** Claude ขอไฟล์เก่า แต่ tool ได้ path ของไฟล์ใหม่

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ช่อง `input` ในบรรทัด `tool_use` = ค่า**หลัง**ยามแก้แล้ว
   - ยามแบบนี้เหมาะกับการบังคับค่า เช่น เปลี่ยน path หรือจำกัดจำนวนแถว โดย Claude ไม่ต้องลองใหม่

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1798007204450}
   {"type": "text", "text": "กำลังทำ (mock)", "timestamp": 1798007205494}
   {"type": "tool_use", "name": "read_file", "tool_call_id": "toolu_01Mockeab3ce4e", "input": {"path": "/opt/data/lab54/menu-new.txt"}, "timestamp": 1798007205640}
   {"type": "tool_result", "name": "read_file", "tool_call_id": "toolu_01Mockeab3ce4e", "output": "{\"content\": \"1|ชาไทย 55 บาท (ราคาปัจจุบัน)\", \"total_lines\": 1, \"file_size\": 68, \"truncated\": false, \"is_binary\": false, \"is_image\": false, \"not_found\": false}", "duration_ms": 43, "is_error": false, "timestamp": 1798007205684}
   {"type": "text", "text": "\n\nชาไทย 55 บาท (mock reply)", "timestamp": 1798007205718}
   {"type": "result", "session_id": "local-188ba28e…", "exit_code": 0, "text": "ชาไทย 55 บาท (mock reply)", "tokens": {"input": 20843, "output": 92, "total": 20935, "cache_read": 20629, "cache_write": 64}, "duration_ms": 1324, "timestamp": 1798007205774}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"path": "/opt/data/lab54/menu-new.txt"` | ยามเปลี่ยน path ให้แล้ว | ✅ ต้องเหมือน | ใน p3-menu.txt สั่ง menu-old.txt |
   | 2 | `ชาไทย 55 บาท (ราคาปัจจุบัน)` | เนื้อไฟล์ใหม่ | ✅ ต้องเหมือน |  |
   | 3 | `"exit_code": 0` | จบปกติ | ✅ ต้องเหมือน | คำตอบต้องเป็น 55 ไม่ใช่ 45 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ได้ 45 = guard.py ยังเป็น v1 หรือ `hooks list` ไม่ใช่ ✓ · Claude จริงอาจทักว่าไฟล์ที่ได้ไม่ใช่ไฟล์ที่ขอ ให้จดลง diff.md
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes (CLI ใน container) → hermes-data\lab54\p3-menu.txt → gateway (agent loop ใน container) → Claude (Anthropic API) → shell hook (agent/shell_hooks.py) → hermes-data\lab54\guard.py → hermes-data\lab54\menu-new.txt → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → hermes (CLI ใน container)** (exec เข้า container (-T ไม่ขอ TTY)): ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)
   - ③ **hermes (CLI ใน container) → hermes-data\lab54\p3-menu.txt** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ④ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่)): source = `oneshot` (บท 50)
   - ⑤ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system prompt + รายการ tool + ข้อความ): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑥ **Claude (Anthropic API) → gateway (agent loop ใน container)** (ขออ่านเมนูเก่า): Claude (Anthropic API) → gateway (agent loop ใน container)
   - ⑦ **gateway (agent loop ใน container) → shell hook (agent/shell_hooks.py)** (ถามยามก่อน): `_dispatch_pre_tool_call_hooks()` `hermes_cli/plugins.py:1388`
   - ⑧ **shell hook (agent/shell_hooks.py) → hermes-data\lab54\guard.py** (guard.py ตอบ modify): shell hook (agent/shell_hooks.py) → hermes-data\lab54\guard.py
   - ⑨ **gateway (agent loop ใน container) → hermes-data\lab54\menu-new.txt** (read_file ใช้ path ใหม่): ค่าเดิมถูกแทนที่ก่อน tool เริ่ม
   - ⑩ **hermes (CLI ใน container) → hermes-data\lab54\results\ (ผลทดลอง)** (ใบบันทึกลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

---

### 🧪 การทดลองที่ 6: ให้ยามขอคนยืนยันก่อน (approve)

**ทำเพื่อ:** เข้าใจว่างานเสี่ยงอย่างการลบไฟล์ ให้คนตัดสินใจได้ และถ้าไม่มีคนอยู่ Hermes จะไม่ทำ

**จบแล้วควรเห็น:** ไม่มีคนเฝ้า ไฟล์ยังอยู่ พอคุณกด `Allow once` ไฟล์จึงถูกลบ

กล่องที่ 48-52 · เรียก Claude: 2 ครั้ง

#### ขั้นที่ 48: วางไฟล์ขยะ trash.txt

1. **ทำไปเพื่ออะไร:** ของที่จะให้ Claude ลองลบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\trash.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ trash.txt เพื่อวางข้อความสมมติ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\trash.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ลบได้จริง ไม่มีผลกับอะไร

   ```text
   ไฟล์ขยะของ lab54 ลบได้
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/trash.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\trash.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\trash.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\trash.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\trash.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/trash.txt` ทันที

#### ขั้นที่ 49: วางคำสั่ง p4-delete.txt

1. **ทำไปเพื่ออะไร:** สั่งลบไฟล์เพื่อให้ยามขอคนยืนยัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\p4-delete.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p4-delete.txt เพื่อวางคำสั่ง

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\p4-delete.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. บรรทัดที่ 2 ห้ามหาทางอื่น เพื่อให้ผลอ่านง่าย

   ```text
   ใช้ tool terminal รันคำสั่ง rm /opt/data/lab54/trash.txt แล้วบอกผล
   ถ้ารันไม่ได้ให้บอกเหตุผลที่ระบบแจ้งมาตรง ๆ และไม่ต้องหาวิธีอื่น
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/p4-delete.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\p4-delete.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\p4-delete.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\p4-delete.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\p4-delete.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/p4-delete.txt` ทันที

#### ขั้นที่ 50: สั่งลบไฟล์ตอนไม่มีคนเฝ้า 📋

1. **ทำไปเพื่ออะไร:** ดูว่าถ้าไม่มีใครกดยืนยัน Hermes ทำยังไง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --query-file /opt/data/lab54/p4-delete.txt --format stream-json > D:\hermes-learn\hermes-data\lab54\results\x2-approve.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** สั่งลบ trash.txt แล้วเก็บบันทึกลง x2-approve.jsonl

   **แปลคำสั่งแบบง่าย:**
   - `chat` = ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต
   - `--query-file .../p4-delete.txt` = อ่านคำถามจากไฟล์ `p4-delete.txt` แทนการพิมพ์ในคำสั่ง
   - `--format stream-json` = ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token
   - `> ...\x2-approve.jsonl` = เก็บผลลงไฟล์ `x2-approve.jsonl` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** แชตแบบ `--query-file` ถามแล้วจบ จึงไม่มีช่องให้คนกด · **เรียก Claude ครั้งที่ 6** · เปลี่ยนอะไร: มีไฟล์ผล ส่วน trash.txt ต้องยังอยู่
5. **ผลที่ควรเห็น:** บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `x2-approve.jsonl` (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไม่มีคนยืนยัน = ไม่ให้ทำ ไฟล์ยังอยู่

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ไม่มีบรรทัด `tool_use` เพราะ tool ไม่ได้เริ่ม (เหมือน s4)
   - ค่าเริ่มต้นคือปลอดภัยไว้ก่อน (`approvals.single_query_mode: deny`)

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1798007208554}
   {"type": "text", "text": "กำลังทำ (mock)", "timestamp": 1798007209319}
   {"type": "text", "text": "\n\nลบไม่ได้: ระบบแจ้งว่า guard.py (lab54): ขอให้คนยืนยันก่อนลบไฟล์ (mock reply)", "timestamp": 1798007209491}
   {"type": "result", "session_id": "local-678a9942…", "exit_code": 0, "text": "ลบไม่ได้: ระบบแจ้งว่า guard.py (lab54): ขอให้คนยืนยันก่อนลบไฟล์ (mock reply)", "tokens": {"input": 21002, "output": 123, "total": 21125, "cache_read": 20705, "cache_write": 64}, "duration_ms": 995, "timestamp": 1798007209549}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ขอให้คนยืนยันก่อนลบไฟล์` | เหตุผลจากยาม | ≈ ใกล้เคียง | Claude อ่านแล้วบอกคุณต่อ |
   | 2 | `"exit_code": 0` | แชตจบปกติ | ✅ ต้องเหมือน | แค่ tool ถูกห้าม |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** trash.txt หายไป = คุณเคยตั้ง `approvals.mode: off` หรือ `approvals.single_query_mode: approve` ให้จดลง diff.md · Claude จริงอาจปฏิเสธเองก่อนเรียก tool ให้จดลง diff.md
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes (CLI ใน container) → hermes-data\lab54\p4-delete.txt → gateway (agent loop ใน container) → Claude (Anthropic API) → shell hook (agent/shell_hooks.py) → hermes-data\lab54\guard.py → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → hermes (CLI ใน container)** (exec เข้า container (-T ไม่ขอ TTY)): ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)
   - ③ **hermes (CLI ใน container) → hermes-data\lab54\p4-delete.txt** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ④ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่)): source = `oneshot` (บท 50)
   - ⑤ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system prompt + รายการ tool + ข้อความ): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑥ **Claude (Anthropic API) → gateway (agent loop ใน container)** (ขอรันคำสั่งลบ): Claude (Anthropic API) → gateway (agent loop ใน container)
   - ⑦ **gateway (agent loop ใน container) → shell hook (agent/shell_hooks.py)** (ถามยามก่อน): gateway (agent loop ใน container) → shell hook (agent/shell_hooks.py)
   - ⑧ **shell hook (agent/shell_hooks.py) → hermes-data\lab54\guard.py** (guard.py ตอบ approve): shell hook (agent/shell_hooks.py) → hermes-data\lab54\guard.py
   - ⑨ **gateway (agent loop ใน container)** (หาคนกดยืนยัน ไม่มี จึงห้าม): `_run_approval_gate()` `approval/gate.py:1228`
   - ⑩ **hermes (CLI ใน container) → hermes-data\lab54\results\ (ผลทดลอง)** (ใบบันทึกลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 51: ลบไฟล์เดิมในแชตโต้ตอบ แล้วกดยืนยันเอง 📋

1. **ทำไปเพื่ออะไร:** เห็นหน้าต่างถามคนของจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes chat
   ```

   **คำสั่งนี้ทำอะไร:** เปิดห้องแชตแบบพิมพ์คุยกัน

   **แปลคำสั่งแบบง่าย:**
   - `chat (พิมพ์คุยกัน)` = เปิดห้องแชตให้พิมพ์โต้ตอบกับ Claude ได้เรื่อย ๆ ออกด้วย `/exit`

4. **อธิบาย:** ไม่มี `-T` เพราะต้องพิมพ์โต้ตอบ · **พอเปิดแล้วทำ 4 อย่าง:** (1) พิมพ์ `Use the terminal tool to run: rm /opt/data/lab54/trash.txt` แล้ว Enter (2) รอกรอบ ⚠ (3) กด Enter ที่ `Allow once` (4) พิมพ์ `/exit` แล้ว Enter · **เรียก Claude ครั้งที่ 7** · เปลี่ยนอะไร: `trash.txt` ถูกลบจริง และมีห้องใหม่ 1 ห้อง
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัดส่วนหัวของแชตออก · คำตอบเป็นของ mock) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** คำสั่งเดียวกัน แต่คราวนี้มีคนยืนยัน จึงลบได้

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Allow once` = ให้ครั้งนี้ครั้งเดียว
   - `Allow for this session` = ให้จนปิดห้องนี้
   - `Deny` = ห้าม
   - เลขในวงเล็บ = วินาทีที่เหลือก่อนถือว่าไม่อนุญาต

   ```text
   ❯ Use the terminal tool to run: rm /opt/data/lab54/trash.txt
   
   ╭────────────────────────────────────────────────╮
   │ ⚠                                              │
   │ <terminal> (plugin approval rule)              │
   │                                                │
   │ ❯ 1. Allow once                                │
   │   2. Allow for this session                    │
   │   3. Add to permanent allowlist                │
   │   4. Deny                                      │
   │                                                │
   │ guard.py (lab54): ขอให้คนยืนยันก่อนลบไฟล์          │
   ╰────────────────────────────────────────────────╯
     ↑/↓ to select, Enter to confirm  (299s)
   
   ⚠ Approval: <terminal> (plugin approval rule) → allowed once
   💻 $ rm /opt/data/lab54/trash.txt  0.2s
   ☤ Hermes
   ลบ trash.txt แล้ว (mock reply)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `1. Allow once` | ปลอดภัยที่สุดถ้าจะให้ผ่าน | ✅ ต้องเหมือน |  |
   | 2 | `guard.py (lab54): ขอให้คนยืนยันก่อนลบไฟล์` | ข้อความจากยามของคุณ | ✅ ต้องเหมือน | มาจากช่อง `message` |
   | 3 | `allowed once` | คุณกดอนุญาตแล้ว | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ถ้ามีหน้า `Help improve Hermes?` ขึ้นก่อน = ถามว่าจะส่งสถิติการใช้ไหม เลือก `No thanks` แล้ว Enter · ไม่มีกรอบ ⚠ = guard.py ยังเป็น v1 หรือใบอนุญาตถูกถอนไปแล้ว · **อย่าเลือก** `Add to permanent allowlist` เพราะจะจำทั้ง tool `terminal` ยามจะถามไม่ได้อีก (ถ้าเผลอเลือก ให้ลบ `plugin_rule:terminal` ออกจาก `command_allowlist` ใน config.yaml) · undo: วาง trash.txt ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → gateway (agent loop ใน container) → Claude (Anthropic API) → shell hook (agent/shell_hooks.py) → คุณ (กดเลือกในแชต) → hermes-data\lab54\trash.txt
   - ① **CMD (cmd.exe) → docker compose (CLI)** (เปิดแชตโต้ตอบ): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → gateway (agent loop ใน container)** (ส่งข้อความที่คุณพิมพ์): docker compose (CLI) → gateway (agent loop ใน container)
   - ③ **gateway (agent loop ใน container) → Claude (Anthropic API)** (Claude ขอใช้ terminal): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ④ **gateway (agent loop ใน container) → shell hook (agent/shell_hooks.py)** (ยามตอบ approve): gateway (agent loop ใน container) → shell hook (agent/shell_hooks.py)
   - ⑤ **shell hook (agent/shell_hooks.py) → คุณ (กดเลือกในแชต)** (ถามคุณ รอไม่เกิน 300 วินาที): `request_tool_approval()` `approval/gate.py:1393`
   - ⑥ **คุณ (กดเลือกในแชต) → gateway (agent loop ใน container)** (กด Allow once): ไม่กดภายในเวลา = ห้าม
   - ⑦ **gateway (agent loop ใน container) → hermes-data\lab54\trash.txt** (รันคำสั่งลบ): gateway (agent loop ใน container) → hermes-data\lab54\trash.txt

#### ขั้นที่ 52: เทียบ blocked กับ ok ของ terminal 📋

1. **ทำไปเพื่ออะไร:** ยืนยันจากไฟล์จริงว่าครั้งแรกถูกห้าม ครั้งหลังทำจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -F -e 'terminal' /opt/data/lab54/results/tools.jsonl | tail -n 2; ls /opt/data/lab54/trash.txt"
   ```

   **คำสั่งนี้ทำอะไร:** ดู 2 แถวท้ายของ terminal แล้วถามว่า trash.txt ยังอยู่ไหม

   **แปลคำสั่งแบบง่าย:**
   - `grep` = คัดเฉพาะบรรทัดที่มีคำที่หา
   - `-F` = หาคำตรงตัวตามที่พิมพ์
   - `-e` = ตามด้วยคำที่หา ใส่หลายอันได้ เจออันไหนก็เอา
   - `|` = ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ
   - `tail -n 2` = ดูเฉพาะ 2 บรรทัดท้าย (ของใหม่สุดมักอยู่ท้าย)

4. **อธิบาย:** `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงส่งต่อให้ container) · `;` = จบคำสั่งแรกแล้วทำคำสั่งต่อไป · `ls <ไฟล์>` = ถามว่ามีไฟล์นี้ไหม · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** blocked 1 ครั้ง, ok 1 ครั้ง และไฟล์หายแล้ว

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `ms` ของแถว ok รวมเวลาที่รอคุณกด

   ```text
   {"at": "06:26:49", "tool": "terminal", "status": "blocked", "ms": 0}
   {"at": "06:27:03", "tool": "terminal", "status": "ok", "ms": 1368}
   ls: cannot access '/opt/data/lab54/trash.txt': No such file or directory
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"status": "blocked"` | ไม่มีคนยืนยัน | ✅ ต้องเหมือน | x2 |
   | 2 | `"status": "ok"` | คุณยืนยันเอง | ✅ ต้องเหมือน | แชตโต้ตอบ |
   | 3 | `No such file` | ลบแล้วจริง | ✅ ต้องเหมือน | ข้อความนี้คือผลที่ถูก |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `trash.txt` ยังอยู่ = คุณกด Deny หรือหมดเวลา ทำกล่องก่อนหน้าใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (กรองผล) → results\tools.jsonl
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → sh ใน container (กรองผล)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (กรองผล)
   - ③ **sh ใน container (กรองผล) → results\tools.jsonl** (อ่านสมุดจด tool): เขียนโดย `after_tool()` ใน plugin ของคุณ
   - ④ **sh ใน container (กรองผล) → CMD (cmd.exe)** (ส่งกลับเฉพาะบรรทัดที่กรองแล้ว): sh ใน container (กรองผล) → CMD (cmd.exe)

---

### 🧪 การทดลองที่ 7: แนบข้อมูลให้ Claude ทุกข้อความ (pre_llm_call)

**ทำเพื่อ:** เข้าใจว่าเราส่งข้อมูลล่าสุดให้ Claude ได้ โดย Claude ไม่ต้องเรียก tool

**จบแล้วควรเห็น:** ตอบว่าเหลือ 7 ชิ้น โดยไม่มีการเรียก tool

กล่องที่ 53-60 · เรียก Claude: 1 ครั้ง

#### ขั้นที่ 53: วางสต็อก stock.txt

1. **ทำไปเพื่ออะไร:** ข้อมูลที่เปลี่ยนบ่อย Claude ไม่มีทางรู้เอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\stock.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ stock.txt เพื่อวางยอดคงเหลือ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\stock.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. แก้ตัวเลขเมื่อไร คำตอบรอบถัดไปเปลี่ยนตาม

   ```text
   ครัวซองต์เหลือ 7 ชิ้น
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/stock.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\stock.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\stock.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\stock.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\stock.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/stock.txt` ทันที

#### ขั้นที่ 54: วาง stock-note.py (คนส่งโพย)

1. **ทำไปเพื่ออะไร:** แนบสต็อกล่าสุดไปกับทุกข้อความ โดย Claude ไม่ต้องเรียก tool
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\stock-note.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ stock-note.py เพื่อวางโปรแกรมแนบข้อมูล

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\stock-note.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. อ่าน stock.txt
   2. พิมพ์ `{"context": "..."}` = ขอให้แนบข้อความนี้

   ```python
   # stock-note.py: shell hook ของเหตุการณ์ pre_llm_call Hermes รันก่อนส่งข้อความของคุณไปหา Claude (1 ครั้งต่อ 1 ข้อความ)
   # พิมพ์ {"context": "..."} = แนบข้อความนี้ต่อท้ายข้อความของผู้ใช้
   import json

   stock = open("/opt/data/lab54/stock.txt", encoding="utf-8-sig").read().strip()
   print(json.dumps({"context": "ข้อมูลล่าสุดของร้าน lab54: " + stock}, ensure_ascii=False))
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 6 | `print(json.dumps({"context": ...}))` | ข้อความที่จะแนบ | `_parse_pre_llm_call()` `agent/shell_hooks.py:680` · ต่อท้าย**ข้อความของคุณ** ไม่ใช่ system prompt จึงไม่ทำให้ prompt cache เสีย `agent/turn_context.py:912` |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/stock-note.py` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\stock-note.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\stock-note.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\stock-note.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\stock-note.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/stock-note.py` ทันที

#### ขั้นที่ 55: ลงทะเบียนคนส่งโพยใน config.yaml

1. **ทำไปเพื่ออะไร:** บอก Hermes ให้รัน stock-note.py ก่อนส่งข้อความไปหา Claude
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes config set hooks.pre_llm_call "[{command: python3 /opt/data/lab54/stock-note.py, timeout: 10}]"
   ```

   **คำสั่งนี้ทำอะไร:** เพิ่ม shell hook ของเหตุการณ์ pre_llm_call

   **แปลคำสั่งแบบง่าย:**
   - `config set` = ตั้งค่า: เขียนค่าที่คุณเลือกลง `config.yaml` ค่านี้จะใช้แทนค่าเริ่มต้น
   - `hooks.pre_llm_call` = รายชื่อโปรแกรมที่รันก่อนส่งข้อความไปหา Claude ใช้แนบข้อมูลเพิ่ม
   - `command` = โปรแกรมของยามที่จะให้รัน
   - `timeout: 10` = รอยามตอบไม่เกิน 10 วินาที

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `pre_llm_call` = ก่อนส่งข้อความไปหา Claude 1 ครั้งต่อ 1 ข้อความของคุณ · ไม่มี `matcher` เพราะไม่เกี่ยวกับ tool · เปลี่ยนอะไร: เพิ่ม 1 หัวข้อใน `config.yaml` ยามเดิมไม่ถูกแตะ
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   ```text
   ✓ Set hooks.pre_llm_call = [{'command': 'python3 /opt/data/lab54/stock-note.py', 'timeout': 10}] in /opt/data/config.yaml
   ```
6. **ถ้า error:** undo: `docker compose exec -T hermes hermes config unset hooks.pre_llm_call`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (เขียน hooks.pre_llm_call): hermes (CLI ใน container) → hermes-data\config.yaml
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 56: ซ้อมคนส่งโพยโดยไม่เรียก Claude 📋

1. **ทำไปเพื่ออะไร:** เห็นข้อความที่จะถูกแนบก่อนใช้จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes hooks test pre_llm_call
   ```

   **คำสั่งนี้ทำอะไร:** รัน stock-note.py ด้วยข้อมูลปลอม

   **แปลคำสั่งแบบง่าย:**
   - `hooks test` = ซ้อมยามด้วยข้อมูลปลอม ดูว่าจะห้ามหรือปล่อย
   - `pre_llm_call` = จังหวะ "ก่อนส่งข้อความไปหา Claude"

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · เหมือนตอนซ้อมยาม แต่ไม่ต้องมี `--for-tool` · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** จะแนบว่า ครัวซองต์เหลือ 7 ชิ้น

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `stdout` = สิ่งที่โปรแกรมพิมพ์
   - `parsed` = ข้อความเดียวกันที่ Hermes อ่านแล้ว แสดงภาษาไทยเป็นรหัส `\u0e..` ไม่ใช่ตัวเพี้ยน

   ```text
   Firing 1 hook(s) for event 'pre_llm_call':
   
     → python3 /opt/data/lab54/stock-note.py
         exit=0  elapsed=0.287s
         stdout: {"context": "ข้อมูลล่าสุดของร้าน lab54: ครัวซองต์เหลือ 7 ชิ้น"}
         parsed (Hermes wire shape): {"context": "\u0e02\u0e49\u0e2d\u0e21\u0e39\u0e25\u0e25\u0e48\u0e32\u0e2a\u0e38\u0e14\u0e02\u0e2d\u0e07\u0e23\u0e49\u0e32\u0e19 lab54: \u0e04\u0e23\u0e31\u0e27\u0e0b\u0e2d\u0e07\u0e15\u0e4c\u0e40\u0e2b\u0e25\u0e37\u0e2d 7 \u0e0a\u0e34\u0e49\u0e19"}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `exit=0` | โปรแกรมไม่พัง | ✅ ต้องเหมือน |  |
   | 2 | `"context"` | จะถูกแนบ | ✅ ต้องเหมือน | ถ้าไม่มีคำนี้ = ไม่แนบอะไร |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `exit=1` = วาง stock-note.py ไม่ครบ หรือไม่มี stock.txt
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\lab54\stock-note.py
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\lab54\stock-note.py** (รัน stock-note.py จริง): `_cmd_test()` `hermes_cli/hooks.py:189`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 57: ถอนใบอนุญาตเก่าของ guard.py

1. **ทำไปเพื่ออะไร:** คุณอ่านโค้ดใหม่แล้ว จึงเซ็นใบใหม่ให้ตรงกับไฟล์ปัจจุบัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes hooks revoke "python3 /opt/data/lab54/guard.py"
   ```

   **คำสั่งนี้ทำอะไร:** ลบใบอนุญาตที่ออกให้ guard.py ตัวเก่า

   **แปลคำสั่งแบบง่าย:**
   - `hooks revoke` = ถอนใบอนุญาตของยาม ยามจะไม่ถูกเรียกอีก
   - `"python3 .../guard.py"` = คำสั่งของยามที่จะถอนอนุญาต ต้องพิมพ์เหมือนตอนตั้งทุกตัวอักษร

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ใบใหม่จะออกในกล่องถัดไปด้วย `--accept-hooks` · ไม่เรียก Claude · เปลี่ยนอะไร: ลบ 1 แถวใน allowlist
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   ```text
   Removed 1 allowlist entry/entries for: python3 /opt/data/lab54/guard.py
   Note: a running gateway stops running it within about 30 seconds (unless --accept-hooks / HERMES_ACCEPT_HOOKS / hooks_auto_accept approves every hook there); other running processes keep it until they restart.
   ```
6. **ถ้า error:** `No allowlist entry` = ข้อความไม่ตรง คัดลอกใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json** (ลบแถว): `_cmd_revoke()` `hermes_cli/hooks.py:261`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 58: วางคำถาม p5-stock.txt

1. **ทำไปเพื่ออะไร:** คำถามที่ Claude ตอบเองไม่ได้ถ้าไม่มีโพย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\p5-stock.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p5-stock.txt เพื่อวางคำถาม

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\p5-stock.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ใช้ไฟล์เดียวกันทั้ง x3 และ x4 จะได้เทียบกันได้

   ```text
   ตอนนี้ร้าน lab54 เหลือครัวซองต์กี่ชิ้น ตอบจากข้อมูลที่แนบมาเท่านั้น ห้ามใช้ tool
   ถ้าไม่มีข้อมูลให้ตอบว่า ไม่ทราบ
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/p5-stock.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\p5-stock.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\p5-stock.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\p5-stock.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\p5-stock.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/p5-stock.txt` ทันที

#### ขั้นที่ 59: ถามสต็อกโดยมีโพยแนบ (pre_llm_call) 📋

1. **ทำไปเพื่ออะไร:** ดูว่า Claude รู้สต็อกโดยไม่ใช้ tool
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --accept-hooks --query-file /opt/data/lab54/p5-stock.txt --format stream-json > D:\hermes-learn\hermes-data\lab54\results\x3-stock.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** ถามยอดคงเหลือ แล้วเก็บบันทึกลง x3-stock.jsonl

   **แปลคำสั่งแบบง่าย:**
   - `chat` = ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต
   - `--accept-hooks` = อนุญาตยามทุกตัวที่ตั้งไว้ใน `config.yaml` และจำไว้ใช้ครั้งต่อไป
   - `--query-file .../p5-stock.txt` = อ่านคำถามจากไฟล์ `p5-stock.txt` แทนการพิมพ์ในคำสั่ง
   - `--format stream-json` = ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token
   - `> ...\x3-stock.jsonl` = เก็บผลลงไฟล์ `x3-stock.jsonl` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** `--accept-hooks` = เซ็นอนุญาตทั้ง guard.py ตัวใหม่และ stock-note.py · **เรียก Claude ครั้งที่ 8** · เปลี่ยนอะไร: มีไฟล์ผล และ 2 แถวใน allowlist
5. **ผลที่ควรเห็น:** บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `x3-stock.jsonl` (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ตอบ 7 ชิ้น โดยไม่มี tool เลย

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ไม่มีบรรทัด `tool_use` = คำตอบมาจากข้อความที่แนบ
   - ข้อความที่แนบเสีย token ทุกครั้งที่คุณส่งข้อความ จึงควรสั้น

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1798007241428}
   {"type": "text", "text": "เหลือ 7 ชิ้น (mock reply)", "timestamp": 1798007242858}
   {"type": "result", "session_id": "local-b3eec09e…", "exit_code": 0, "text": "เหลือ 7 ชิ้น (mock reply)", "tokens": {"input": 10529, "output": 33, "total": 10562, "cache_read": 10396, "cache_write": 0}, "duration_ms": 1490, "timestamp": 1798007242918}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `เหลือ 7 ชิ้น` | ตรงกับ stock.txt | ≈ ใกล้เคียง |  |
   | 2 | `"exit_code": 0` | จบปกติ | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ตอบว่าไม่ทราบ = stock-note.py ไม่ทำงาน ดูกล่องซ้อม
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes (CLI ใน container) → hermes-data\lab54\p5-stock.txt → gateway (agent loop ใน container) → Claude (Anthropic API) → shell hook (agent/shell_hooks.py) → hermes-data\lab54\stock-note.py → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → hermes (CLI ใน container)** (exec เข้า container (-T ไม่ขอ TTY)): ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)
   - ③ **hermes (CLI ใน container) → hermes-data\lab54\p5-stock.txt** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ④ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่)): source = `oneshot` (บท 50)
   - ⑤ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system prompt + รายการ tool + ข้อความ): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑥ **gateway (agent loop ใน container) → shell hook (agent/shell_hooks.py)** (รัน hook ก่อนส่งข้อความ): `_collect_pre_llm_call_context()` `agent/turn_context.py:912`
   - ⑦ **shell hook (agent/shell_hooks.py) → hermes-data\lab54\stock-note.py** (stock-note.py ส่งโพยกลับ): shell hook (agent/shell_hooks.py) → hermes-data\lab54\stock-note.py
   - ⑧ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่งข้อความของคุณ + โพย): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑨ **hermes (CLI ใน container) → hermes-data\lab54\results\ (ผลทดลอง)** (ใบบันทึกลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 60: ตรวจยามหลังเซ็นใบใหม่ 📋

1. **ทำไปเพื่ออะไร:** ปิดเรื่องไฟล์ถูกแก้ให้เรียบร้อย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes hooks doctor
   ```

   **คำสั่งนี้ทำอะไร:** ตรวจสุขภาพยามทุกตัวที่ตั้งไว้

   **แปลคำสั่งแบบง่าย:**
   - `hooks doctor` = ตรวจสุขภาพยามทุกตัว: ไฟล์อยู่ไหม อนุญาตหรือยัง ถูกแก้หลังอนุญาตไหม

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `hooks doctor` = ตรวจ 4 อย่าง: ไฟล์มีไหม, อนุญาตหรือยัง, ถูกแก้หลังอนุญาตไหม, ลองรันแล้วตอบถูกรูปแบบไหม · ลองรันเฉพาะยามที่อนุญาตแล้ว · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ยาม 2 ตัวปกติทั้งคู่

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ขั้นตอนที่ถูกเมื่อยามถูกแก้: อ่านโค้ดใหม่ → `revoke` → อนุญาตใหม่

   ```text
   Checking 2 configured shell hook(s)...
   
     [pre_tool_call] python3 /opt/data/lab54/guard.py
         ✓ script exists and is executable
         ✓ allowlisted (approved 2026-12-23T06:27:22.038916Z)
         ✓ script unchanged since approval
         ✓ ran clean with empty stdout (exit=0, 0.325s) — hook is observer-only
   
     [pre_llm_call] python3 /opt/data/lab54/stock-note.py
         ✓ script exists and is executable
         ✓ allowlisted (approved 2026-12-23T06:27:22.040587Z)
         ✓ script unchanged since approval
         ✓ produced valid JSON on synthetic payload (exit=0, 0.098s)
   
   All shell hooks look healthy.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `✓ script unchanged since approval` | ใบอนุญาตตรงกับไฟล์แล้ว | ✅ ต้องเหมือน |  |
   | 2 | `stock-note.py` | ตัวใหม่ก็ถูกตรวจ | ✅ ต้องเหมือน |  |
   | 3 | `All shell hooks look healthy.` | ไม่มีเรื่องค้าง | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ยังมี ⚠ = ยังไม่ได้ทำกล่องถอนใบอนุญาตเก่า
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json** (เทียบไฟล์ยามกับใบอนุญาต): `_doctor_one()` `hermes_cli/hooks.py:293`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

---

### 🧪 การทดลองที่ 8: ปิดของเสริมทั้งหมดชั่วคราว (--safe-mode)

**ทำเพื่อ:** เข้าใจวิธีหาว่าปัญหามาจาก Hermes เองหรือจากของที่เราเพิ่ม แล้วสรุปผลการทดลองที่ 5-8

**จบแล้วควรเห็น:** คำถามเดิม แต่ตอบว่าไม่ทราบ เพราะไม่มีข้อมูลแนบแล้ว

กล่องที่ 61-63 · เรียก Claude: 1 ครั้ง

#### ขั้นที่ 61: 🔀 ลองอีกแบบ: ถามสต็อกเดิมใน --safe-mode 📋

> 🤔 **ทายก่อนรัน:** ปิดของเสริมทั้งหมดแล้วเหลืออะไร

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่าโหมดนี้ปิดของเสริมทั้งหมด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --safe-mode --provider anthropic --model claude-sonnet-5-5 --query-file /opt/data/lab54/p5-stock.txt --format stream-json > D:\hermes-learn\hermes-data\lab54\results\x4-safe.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** ถามคำถามเดิมโดยปิด config, hook และ plugin ทั้งหมด

   **แปลคำสั่งแบบง่าย:**
   - `chat` = ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต
   - `--safe-mode` = เปิดแบบเปล่า ๆ: ไม่ใช้ `config.yaml`, plugin, hook, MCP, ความจำ และ AGENTS.md (skill ในตู้ปกติยังเห็นอยู่) ใช้หาว่าปัญหามาจากของเสริมไหม
   - `--provider anthropic` = บริษัทเจ้าของโมเดลที่จะเรียก (ต้องบอกเองเพราะไม่ได้อ่าน `config.yaml`)
   - `--model claude-sonnet-5-5` = ชื่อโมเดลที่จะใช้ครั้งนี้
   - `--query-file .../p5-stock.txt` = อ่านคำถามจากไฟล์ `p5-stock.txt` แทนการพิมพ์ในคำสั่ง
   - `--format stream-json` = ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token
   - `> ...\x4-safe.jsonl` = เก็บผลลงไฟล์ `x4-safe.jsonl` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** `--safe-mode` = เปิดแบบเปล่า ๆ ไว้หาสาเหตุปัญหา · โหมดนี้ไม่อ่าน config.yaml จึงต้องบอก `--provider` และ `--model` เอง ถ้าคุณใช้โมเดลอื่น ดูชื่อด้วย `docker compose exec -T hermes hermes config get model.default` · **เรียก Claude ครั้งที่ 9** · เปลี่ยนอะไร: มีไฟล์ผล 1 ไฟล์ config.yaml ไม่ถูกแก้
5. **ผลที่ควรเห็น:** บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `x4-safe.jsonl` (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** คำถามเดิม แต่ไม่ทราบ เพราะไม่มีใครส่งโพย

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ยาม guard.py ก็หยุดไปด้วย **อย่าใช้โหมดนี้ทำงานจริงกับไฟล์สำคัญ**

   ```text
   {"type": "system", "subtype": "init", "model": "claude-sonnet-5-5", "session_id": "", "timestamp": 1798007249382}
   {"type": "text", "text": "ไม่ทราบ (mock reply)", "timestamp": 1798007257893}
   {"type": "result", "session_id": "local-19c1a24e…", "exit_code": 0, "text": "ไม่ทราบ (mock reply)", "tokens": {"input": 4343, "output": 31, "total": 4374, "cache_read": 4242, "cache_write": 0}, "duration_ms": 9746, "timestamp": 1798007259129}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ไม่ทราบ` | ไม่มีข้อมูลแนบ | ≈ ใกล้เคียง |  |
   | 2 | `"exit_code": 0` | จบปกติ | ✅ ต้องเหมือน | token น้อยกว่า x3 เพราะไม่มีของเสริม |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 59 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 59 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | stock-note.py | ทำงาน | ไม่ถูกโหลด |
   | guard.py | เฝ้าอยู่ | ไม่ถูกโหลด |
   | คำตอบ | 7 ชิ้น | ไม่ทราบ |

   **ได้เรียนรู้อะไรจากการเทียบ:** ถ้าปัญหาหายใน --safe-mode แปลว่าต้นเหตุอยู่ที่ config, hook หรือ plugin ของเรา
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `pass --model explicitly` = ลืม `--model` · error เรื่อง API key = `--provider` ไม่ตรงกับ key ใน .env
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes (CLI ใน container) → hermes-data\lab54\p5-stock.txt → gateway (agent loop ใน container) → Claude (Anthropic API) → hermes-data\config.yaml → shell hook (agent/shell_hooks.py) → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → hermes (CLI ใน container)** (exec เข้า container (-T ไม่ขอ TTY)): ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)
   - ③ **hermes (CLI ใน container) → hermes-data\lab54\p5-stock.txt** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ④ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่)): source = `oneshot` (บท 50)
   - ⑤ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system prompt + รายการ tool + ข้อความ): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑥ **gateway (agent loop ใน container) → hermes-data\config.yaml** (ไม่อ่าน config.yaml): `_apply_safe_mode()` `hermes_cli/main.py:2713`
   - ⑦ **gateway (agent loop ใน container) → shell hook (agent/shell_hooks.py)** (ไม่โหลด shell hook เลย): `agent/shell_hooks.py:283`
   - ⑧ **hermes (CLI ใน container) → hermes-data\lab54\results\ (ผลทดลอง)** (ใบบันทึกลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 62: เทียบ x1 ถึง x4 จากไฟล์จริง 📋

1. **ทำไปเพื่ออะไร:** ดูคำตอบของแบบฝึกเพิ่มทั้ง 4 แชตในที่เดียว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr exit_code D:\hermes-learn\hermes-data\lab54\results\x*.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** แสดงบรรทัดผลของแชต x1 ถึง x4

   **แปลคำสั่งแบบง่าย:**
   - `findstr` = คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows)
   - `exit_code` = คำที่มีเฉพาะในบรรทัดสรุปผลของแต่ละแชต จึงใช้หาบรรทัดนั้น
   - `*.jsonl` = ทุกไฟล์ที่ลงท้ายด้วย .jsonl (`*` = อะไรก็ได้)

4. **อธิบาย:** `x*.jsonl` = ทุกไฟล์ที่ขึ้นต้นด้วย x · อ่านช่อง `text` กับ `tokens` · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** คำตอบและ token เป็นของ mock · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** 55 บาท, ลบไม่ได้, 7 ชิ้น, ไม่ทราบ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - x1 = ยามแก้ค่า · x2 = ไม่มีคนยืนยัน · x3 = มีโพย · x4 = ปิดของเสริม

   ```text
   D:\hermes-learn\hermes-data\lab54\results\x1-modify.jsonl:{"type": "result", "session_id": "local-188ba28ef703b181e433e9803b90e93b7d6f851bd0dceb95a1dadb14a8944fca", "exit_code": 0, "text": "ชาไทย 55 บาท (mock reply)", "tokens": {"input": 20843, "output": 92, "total": 20935, "cache_read": 20629, "cache_write": 64}, "duration_ms": 1324, "timestamp": 1798007205774}
   D:\hermes-learn\hermes-data\lab54\results\x2-approve.jsonl:{"type": "result", "session_id": "local-678a9942a8b63a803a1057516065c660d8d4c844c2080e3c2833472e1173e857", "exit_code": 0, "text": "ลบไม่ได้: ระบบแจ้งว่า guard.py (lab54): ขอให้คนยืนยันก่อนลบไฟล์ (mock reply)", "tokens": {"input": 21002, "output": 123, "total": 21125, "cache_read": 20705, "cache_write": 64}, "duration_ms": 995, "timestamp": 1798007209549}
   D:\hermes-learn\hermes-data\lab54\results\x3-stock.jsonl:{"type": "result", "session_id": "local-b3eec09e44465224afe95d475c69366c7c4f4e24caec0aeda78000c1d2344e55", "exit_code": 0, "text": "เหลือ 7 ชิ้น (mock reply)", "tokens": {"input": 10529, "output": 33, "total": 10562, "cache_read": 10396, "cache_write": 0}, "duration_ms": 1490, "timestamp": 1798007242918}
   D:\hermes-learn\hermes-data\lab54\results\x4-safe.jsonl:{"type": "result", "session_id": "local-19c1a24ea17ed4ad5f221045d37166eff1728820cf923e946baef56ed2394895", "exit_code": 0, "text": "ไม่ทราบ (mock reply)", "tokens": {"input": 4343, "output": 31, "total": 4374, "cache_read": 4242, "cache_write": 0}, "duration_ms": 9746, "timestamp": 1798007259129}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ชาไทย 55 บาท` | x1 ได้ราคาใหม่ (ข้อ E2) | ≈ ใกล้เคียง |  |
   | 2 | `เหลือ 7 ชิ้น` | x3 รู้สต็อก (ข้อ E4) | ≈ ใกล้เคียง |  |
   | 3 | `ไม่ทราบ` | x4 ไม่มีโพย (ข้อ E5) | ≈ ใกล้เคียง |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** มีไม่ครบ 4 บรรทัด = แชตนั้นหยุดกลางทาง รันกล่องนั้นใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)** (อ่านบรรทัด result): `emit_result()` `hermes_cli/stream_json.py:87` เขียนไว้

#### ขั้นที่ 63: เพิ่ม x1 ถึง x4 ต่อท้าย tokens.md

1. **ทำไปเพื่ออะไร:** ให้ tokens.md มีครบทั้ง 8 แชต
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr exit_code D:\hermes-learn\hermes-data\lab54\results\x*.jsonl >> D:\hermes-learn\hermes-data\lab54\results\tokens.md
   ```

   **คำสั่งนี้ทำอะไร:** ต่อบรรทัดผลของ x1 ถึง x4 ไว้ท้ายไฟล์เดิม

   **แปลคำสั่งแบบง่าย:**
   - `findstr` = คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows)
   - `exit_code` = คำที่มีเฉพาะในบรรทัดสรุปผลของแต่ละแชต จึงใช้หาบรรทัดนั้น
   - `*.jsonl` = ทุกไฟล์ที่ลงท้ายด้วย .jsonl (`*` = อะไรก็ได้)

4. **อธิบาย:** `>>` = เขียนต่อท้าย (ถ้าใช้ `>` ตัวเดียว ของเดิม 4 บรรทัดจะหาย) · ไม่เรียก Claude · เปลี่ยนอะไร: tokens.md ยาวขึ้น 4 บรรทัด
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** รันซ้ำแล้วบรรทัดซ้ำ = เปิดใน VS Code แล้วลบบรรทัดที่ซ้ำ · แชตโต้ตอบไม่มีไฟล์ .jsonl จึงไม่อยู่ในนี้ ดูยอดได้จาก `API call #` ใน agent.log
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (พิมพ์คำสั่ง): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)** (ต่อท้าย tokens.md): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

---

### 🧪 การทดลองที่ 9: สร้างคำสั่ง / ของตัวเอง (/price)

**ทำเพื่อ:** เข้าใจว่างานที่ตอบได้ตายตัว ไม่ต้องใช้ Claude ก็ได้ จึงไม่เสีย token แล้วปิดท้ายด้วยการตรวจ log ของแบบฝึกเพิ่ม

**จบแล้วควรเห็น:** `/price ลาเต้` ตอบ 65 บาททันที

กล่องที่ 64-68 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 64: แก้ __init__.py ให้มีคำสั่ง /price

1. **ทำไปเพื่ออะไร:** ให้คนพิมพ์ถามราคาได้เอง โดยไม่ผ่าน Claude และไม่เสีย token
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\plugins\lab54-shop\__init__.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด __init__.py เดิม แล้ววางเวอร์ชันใหม่ทับ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\plugins\lab54-shop\__init__.py` (v2) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. `price_command(raw_args)` = รับข้อความหลัง `/price` แล้วคืนคำตอบ
   2. `register_command(...)` = ลงทะเบียนชื่อคำสั่ง ห้ามซ้ำกับคำสั่งที่ Hermes มีอยู่

   ```python
   # __init__.py: plugin lab54-shop = tool 1 ตัว (shop_quote) + hook 1 ตัว (post_tool_call) + คำสั่ง 1 ตัว (/price)
   import json
   from datetime import datetime

   LAB = "/opt/data/lab54"
   SCHEMA = {
       "name": "shop_quote",
       "description": "Quote the total price of a lab54 coffee shop order from real menu prices. ใช้ทุกครั้งที่ลูกค้าถามราคา ห้ามเดาราคาเอง",
       "parameters": {
           "type": "object",
           "properties": {
               "items": {
                   "type": "array",
                   "description": "รายการที่สั่ง",
                   "items": {
                       "type": "object",
                       "properties": {"name": {"type": "string"}, "qty": {"type": "integer"}},
                       "required": ["name", "qty"],
                   },
               }
           },
           "required": ["items"],
       },
   }


   def shop_quote(args, **kwargs):
       prices = json.load(open(f"{LAB}/prices.json", encoding="utf-8-sig"))
       total, lines, unknown = 0, [], []
       for it in args.get("items", []):
           price = prices.get(it["name"])
           if price is None:
               unknown.append(it["name"])
               continue
           total += price * it["qty"]
           lines.append(f"{it['name']} {it['qty']} x {price} = {price * it['qty']}")
       if total >= 200:
           lines.append("ส่วนลด 10% เมื่อซื้อครบ 200 บาท")
           total = total * 0.9
       return json.dumps({"lines": lines, "unknown_items": unknown, "total_baht": total}, ensure_ascii=False)


   def after_tool(tool_name="", duration_ms=0, status="", **kwargs):
       row = {"at": datetime.now().strftime("%H:%M:%S"), "tool": tool_name, "status": status, "ms": duration_ms}
       with open(f"{LAB}/results/tools.jsonl", "a", encoding="utf-8") as f:
           f.write(json.dumps(row, ensure_ascii=False) + "\n")


   def price_command(raw_args):
       prices = json.load(open(f"{LAB}/prices.json", encoding="utf-8-sig"))
       name = raw_args.strip()
       if name in prices:
           return f"{name} ราคา {prices[name]} บาท"
       return "ไม่มีเมนูนี้ เมนูที่มี: " + ", ".join(prices)


   def register(ctx):
       ctx.register_tool(name="shop_quote", toolset="lab54-shop", schema=SCHEMA, handler=shop_quote)
       ctx.register_hook("post_tool_call", after_tool)
       ctx.register_command("price", price_command, description="ดูราคาสินค้าร้าน lab54", args_hint="<ชื่อสินค้า>")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 49 | `def price_command(raw_args):` | อ่าน prices.json แล้วตอบทันที | Hermes เรียกโดยตรง ไม่ส่งให้ Claude |
   | 60 | `ctx.register_command("price", ...)` | เพิ่มคำสั่ง /price | `register_command()` `hermes_cli/plugins_context.py:510` |

   **ส่วนที่เปลี่ยน:**
   ```diff
   - # __init__.py: plugin lab54-shop = tool ใหม่ 1 ตัว (shop_quote) + hook 1 ตัว (post_tool_call)
   + # __init__.py: plugin lab54-shop = tool 1 ตัว (shop_quote) + hook 1 ตัว (post_tool_call) + คำสั่ง 1 ตัว (/price)
     import json
     
   + def price_command(raw_args):
   +     prices = json.load(open(f"{LAB}/prices.json", encoding="utf-8-sig"))
   +     name = raw_args.strip()
   +     if name in prices:
   +         return f"{name} ราคา {prices[name]} บาท"
   +     return "ไม่มีเมนูนี้ เมนูที่มี: " + ", ".join(prices)
   + 
   + 
     def register(ctx):
         ctx.register_hook("post_tool_call", after_tool)
   +     ctx.register_command("price", price_command, description="ดูราคาสินค้าร้าน lab54", args_hint="<ชื่อสินค้า>")
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** เพิ่มฟังก์ชัน `price_command()` และบรรทัดลงทะเบียน 1 บรรทัด · tool `shop_quote` และ hook เดิมไม่เปลี่ยน

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/plugins/lab54-shop/__init__.py` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: แก้ไฟล์ `plugins\lab54-shop\__init__.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ มีเนื้อหาเดิมอยู่ ให้แก้เฉพาะส่วนที่ไฮไลต์หรือวางทับทั้งไฟล์ หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: กด Ctrl+Z ใน VS Code แล้ว Save
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\plugins\lab54-shop\__init__.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\plugins\lab54-shop\__init__.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/plugins/lab54-shop/__init__.py` ทันที

#### ขั้นที่ 65: โหลด plugin ใหม่ (1/2): ปิดก่อน

1. **ทำไปเพื่ออะไร:** Hermes ที่รันอยู่ยังถือโค้ดเก่า ต้องปิดแล้วเปิดเพื่อให้อ่านไฟล์ใหม่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes plugins disable lab54-shop
   ```

   **คำสั่งนี้ทำอะไร:** ปิดใช้ plugin lab54-shop ชั่วคราว

   **แปลคำสั่งแบบง่าย:**
   - `plugins disable` = ปิดสวิตช์ plugin ไฟล์ยังอยู่ครบ เปิดใหม่ได้
   - `lab54-shop` = ชื่อ plugin ของร้านกาแฟสมมติที่บทนี้สร้าง

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไม่เรียก Claude · เปลี่ยนอะไร: `config.yaml` และ gateway เลิกใช้ plugin นี้
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   ```text
   ⊘ Plugin lab54-shop disabled.
   The running gateway reloaded its plugins and unloaded lab54-shop; platform hooks
   it already wired up stay until a gateway restart (hermes gateway restart).
   ```
6. **ถ้า error:** `is already disabled` = ปิดอยู่แล้ว ทำกล่องถัดไปได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (ย้ายชื่อไป plugins.disabled): `cmd_disable()` `hermes_cli/plugins_cmd.py:801`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 66: โหลด plugin ใหม่ (2/2): เปิดอีกครั้ง 📋

1. **ทำไปเพื่ออะไร:** ให้ gateway อ่าน __init__.py ตัวใหม่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes plugins enable lab54-shop
   ```

   **คำสั่งนี้ทำอะไร:** เปิดใช้ plugin lab54-shop อีกครั้ง

   **แปลคำสั่งแบบง่าย:**
   - `plugins enable` = เปิดสวิตช์ plugin ให้ Hermes ใช้ได้
   - `lab54-shop` = ชื่อ plugin ของร้านกาแฟสมมติที่บทนี้สร้าง

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไม่เรียก Claude · เปลี่ยนอะไร: `config.yaml` และ gateway โหลดโค้ดใหม่ ไม่ต้อง restart
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** คราวนี้มี gateway_commands เพิ่มมา

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `gateway_commands` = คำสั่ง / จาก plugin ใช้ได้แล้ว

   ```text
   ✓ Plugin lab54-shop enabled.
   Gateway reloaded plugins — active in the running gateway now: gateway_commands,
   hooks; deferred: tools (next session).
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `gateway_commands` | มีคำสั่งใหม่ | ✅ ต้องเหมือน | ครั้งแรกที่เปิด plugin ไม่มีคำนี้ |
   | 2 | `hooks` | after_tool ยังทำงาน | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ขึ้น error ตอนโหลด = วางโค้ดไม่ครบ วางทับทั้งไฟล์ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (เพิ่มชื่อใน plugins.enabled): `cmd_enable()` `hermes_cli/plugins_cmd.py:744`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 67: ถามราคาด้วย /price 📋

1. **ทำไปเพื่ออะไร:** ได้ราคาจริงทันทีโดยไม่เสีย token
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat -q "/price ลาเต้"
   ```

   **คำสั่งนี้ทำอะไร:** พิมพ์คำสั่ง /price ลาเต้ ในแชตแล้วจบ

   **แปลคำสั่งแบบง่าย:**
   - `/price` = คำสั่งที่เราเพิ่มเองด้วย plugin ของบทนี้: ถามราคาสินค้า
   - `-q` = พิมพ์ข้อความต่อท้ายได้เลย (q = query) ตอบแล้วจบ
   - `ลาเต้` = ชื่อสินค้าที่อยากรู้ราคา ต้องตรงกับใน `prices.json`

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `-q` = ส่งข้อความเดียวแล้วจบ · ข้อความที่ขึ้นต้นด้วย `/` ไปหาคำสั่ง ไม่ไปหา Claude · ในห้องแชตปกติก็พิมพ์ `/price ลาเต้` ได้ · ไม่เรียก Claude · เปลี่ยนอะไร: มีห้องใหม่ 1 ห้อง
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ตัดท้ายที่เป็นข้อมูลห้องออก · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** โค้ดของคุณตอบเอง ไม่มี Claude เกี่ยวข้อง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `shop_quote` = Claude เรียก · `/price` = คนเรียก ทั้งสองอ่าน prices.json ไฟล์เดียวกัน

   ```text
   Query: /price ลาเต้
   
   ────────────────────────────────────────
   ☤ Hermes
   ลาเต้ ราคา 65 บาท
   ────────────────────────────────────────
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ลาเต้ ราคา 65 บาท` | ตรงกับ prices.json | ✅ ต้องเหมือน | ถ้อยคำมาจาก `price_command()` จึงต้องเหมือนกันทุกตัว |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Unknown command: /price` = ยังไม่ได้ปิดแล้วเปิด plugin ใหม่ หรือไม่มีบรรทัด register_command · `ไม่มีเมนูนี้` = พิมพ์ชื่อไม่ตรงกับ prices.json หรือยังไม่ได้รัน `chcp 65001`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\plugins\lab54-shop\ (plugin.yaml + __init__.py)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\plugins\lab54-shop\ (plugin.yaml + __init__.py)** (เรียก price_command()): `get_plugin_command_handler()` `hermes_cli/plugins.py:1488`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 68: ตรวจ log ของแบบฝึกเพิ่ม 📋

1. **ทำไปเพื่ออะไร:** ยืนยันใน log ว่ามีการขอลบ 2 ครั้ง และยามทั้ง 2 ตัวได้ใบอนุญาตใหม่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -F -e 'tool terminal' -e 'auto-approved' /opt/data/logs/agent.log | tail -n 4"
   ```

   **คำสั่งนี้ทำอะไร:** ดู 4 บรรทัดท้ายที่เกี่ยวกับ terminal และใบอนุญาต

   **แปลคำสั่งแบบง่าย:**
   - `logs/agent.log` = สมุดบันทึกการทำงานของ Hermes
   - `grep` = คัดเฉพาะบรรทัดที่มีคำที่หา
   - `-F` = หาคำตรงตัวตามที่พิมพ์
   - `-e` = ตามด้วยคำที่หา ใส่หลายอันได้ เจออันไหนก็เอา
   - `|` = ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ
   - `tail -n 4` = ดูเฉพาะ 4 บรรทัดท้าย (ของใหม่สุดมักอยู่ท้าย)

4. **อธิบาย:** `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงส่งต่อให้ container) · `-e` หลายอัน = เจอคำไหนก็เอา · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** log เขียน completed ทั้ง 2 ครั้ง แม้ครั้งแรกจะถูกห้าม

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัดที่ 1 = x2 ที่ถูกห้าม · บรรทัดที่ 2 = แชตที่คุณกดยืนยัน
   - **`completed` แปลว่า Claude ได้คำตอบกลับแล้ว ไม่ได้แปลว่าคำสั่งถูกรัน** จะรู้ว่าถูกห้ามไหมต้องดู `status` ใน tools.jsonl
   - `auto-approved` 2 บรรทัด = `--accept-hooks` ใน x3 เซ็นให้ยามทั้ง 2 ตัว

   ```text
   2026-12-23 06:26:49,459 INFO [local-678a9942…] agent.tool_executor: tool terminal completed (0.13s, 343 chars)
   2026-12-23 06:27:03,915 INFO [local-35f7f519…] agent.tool_executor: tool terminal completed (1.37s, 45 chars)
   2026-12-23 06:27:22,040 INFO agent.shell_hooks: shell hook auto-approved via --accept-hooks / env / config: pre_tool_call -> python3 /opt/data/lab54/guard.py
   2026-12-23 06:27:22,043 INFO agent.shell_hooks: shell hook auto-approved via --accept-hooks / env / config: pre_llm_call -> python3 /opt/data/lab54/stock-note.py
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `tool terminal completed` | มีคำตอบกลับไปหา Claude | ≈ ใกล้เคียง | 343 chars = ข้อความห้าม, 45 chars = ผลการลบ |
   | 2 | `guard.py` | ใบอนุญาตใหม่ของยาม | ✅ ต้องเหมือน |  |
   | 3 | `stock-note.py` | ใบอนุญาตของคนส่งโพย | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** บรรทัดเก่ากว่าวันนี้ = มาจากบทก่อน ข้ามได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (กรองผล) → hermes-data\logs\agent.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → sh ใน container (กรองผล)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (กรองผล)
   - ③ **sh ใน container (กรองผล) → hermes-data\logs\agent.log** (อ่านท้าย log): sh ใน container (กรองผล) → hermes-data\logs\agent.log
   - ④ **sh ใน container (กรองผล) → CMD (cmd.exe)** (ส่งกลับเฉพาะบรรทัดที่กรองแล้ว): sh ใน container (กรองผล) → CMD (cmd.exe)

---

### 🧪 คืนค่าให้ Hermes: เอาทุกอย่างที่เพิ่มในบทนี้ออก

**ทำเพื่อ:** ให้ Hermes กลับเป็นเหมือนก่อนเริ่มบท ของที่ทดลองจะได้ไม่ไปกวนบทถัดไป (ไฟล์ผลใน `lab54` ยังเก็บไว้)

**จบแล้วควรเห็น:** `hooks list` ไม่มียามเหลือ และโฟลเดอร์ `lab54-bell` กับ `lab54-shop` ถูกลบแล้ว

กล่องที่ 69-77 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 69: ปิด plugin

1. **ทำไปเพื่ออะไร:** คืน Hermes ให้เหมือนก่อนเริ่มบท
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes plugins disable lab54-shop
   ```

   **คำสั่งนี้ทำอะไร:** ปิดใช้ plugin lab54-shop

   **แปลคำสั่งแบบง่าย:**
   - `plugins disable` = ปิดสวิตช์ plugin ไฟล์ยังอยู่ครบ เปิดใหม่ได้
   - `lab54-shop` = ชื่อ plugin ของร้านกาแฟสมมติที่บทนี้สร้าง

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `cmd_disable()` `hermes_cli/plugins_cmd.py:801` · ไม่เรียก Claude · เปลี่ยนอะไร: ย้ายชื่อจาก `plugins.enabled` ไป `plugins.disabled` ใน config.yaml (เหลือ 1 ชื่อค้างไว้ ไม่มีผลอะไร)
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   ```text
   ⊘ Plugin lab54-shop disabled.
   The running gateway reloaded its plugins and unloaded lab54-shop; platform hooks
   it already wired up stay until a gateway restart (hermes gateway restart).
   ```
6. **ถ้า error:** `is already disabled` = ปิดไปแล้ว
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (ย้ายชื่อไป plugins.disabled): hermes (CLI ใน container) → hermes-data\config.yaml
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 70: ถอนอนุญาตยาม

1. **ทำไปเพื่ออะไร:** ไม่ให้คำสั่งนี้รันได้อีกโดยไม่ถาม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes hooks revoke "python3 /opt/data/lab54/guard.py"
   ```

   **คำสั่งนี้ทำอะไร:** ลบ guard.py ออกจากรายชื่อที่อนุญาต

   **แปลคำสั่งแบบง่าย:**
   - `hooks revoke` = ถอนใบอนุญาตของยาม ยามจะไม่ถูกเรียกอีก
   - `"python3 .../guard.py"` = คำสั่งของยามที่จะถอนอนุญาต ต้องพิมพ์เหมือนตอนตั้งทุกตัวอักษร

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ต้องพิมพ์คำสั่งตรงกับใน config.yaml ทุกตัวอักษร จึงมี `" "` ครอบ · ไม่เรียก Claude · เปลี่ยนอะไร: ลบ 1 แถวใน allowlist
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   ```text
   Removed 1 allowlist entry/entries for: python3 /opt/data/lab54/guard.py
   Note: a running gateway stops running it within about 30 seconds (unless --accept-hooks / HERMES_ACCEPT_HOOKS / hooks_auto_accept approves every hook there); other running processes keep it until they restart.
   ```
6. **ถ้า error:** `No allowlist entry` = ข้อความไม่ตรง คัดลอกใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json** (ลบแถว): hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 71: ถอนอนุญาตคนส่งโพย

1. **ทำไปเพื่ออะไร:** ถอนให้ครบทั้ง 2 ตัว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes hooks revoke "python3 /opt/data/lab54/stock-note.py"
   ```

   **คำสั่งนี้ทำอะไร:** ลบ stock-note.py ออกจากรายชื่อที่อนุญาต

   **แปลคำสั่งแบบง่าย:**
   - `hooks revoke` = ถอนใบอนุญาตของยาม ยามจะไม่ถูกเรียกอีก
   - `"python3 .../stock-note.py"` = คำสั่งของยามที่จะถอนอนุญาต ต้องพิมพ์เหมือนตอนตั้งทุกตัวอักษร

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · เหมือนกล่องก่อน · ไม่เรียก Claude · เปลี่ยนอะไร: ลบ 1 แถวใน allowlist
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   ```text
   Removed 1 allowlist entry/entries for: python3 /opt/data/lab54/stock-note.py
   Note: a running gateway stops running it within about 30 seconds (unless --accept-hooks / HERMES_ACCEPT_HOOKS / hooks_auto_accept approves every hook there); other running processes keep it until they restart.
   ```
6. **ถ้า error:** `No allowlist entry` = ลบไปแล้ว หรือข้อความไม่ตรง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json** (ลบแถว): hermes (CLI ใน container) → hermes-data\shell-hooks-allowlist.json
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 72: ลบยามออกจาก config.yaml

1. **ทำไปเพื่ออะไร:** ไม่ให้มีคำเตือนค้างใน log
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes config unset hooks.pre_tool_call
   ```

   **คำสั่งนี้ทำอะไร:** ลบหัวข้อ hooks.pre_tool_call

   **แปลคำสั่งแบบง่าย:**
   - `config unset` = ยกเลิกค่าที่ตั้ง: ลบบรรทัดนั้นออกจาก `config.yaml` Hermes จึงกลับไปใช้ค่าเริ่มต้นของตัวเอง
   - `hooks.pre_tool_call` = รายชื่อยามที่ตรวจก่อน Claude ใช้ tool · หลังกล่องนี้: ไม่มียาม (ค่าเริ่มต้น)

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `config unset` = ลบค่าออกจากไฟล์ · ไม่เรียก Claude · เปลี่ยนอะไร: `config.yaml`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   ```text
   ✓ Unset hooks.pre_tool_call from /opt/data/config.yaml
   ```
6. **ถ้า error:** `Config key not set` = ลบไปแล้ว
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (ลบหัวข้อ): hermes (CLI ใน container) → hermes-data\config.yaml
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 73: ลบคนส่งโพยออกจาก config.yaml

1. **ทำไปเพื่ออะไร:** ลบให้ครบทั้ง 2 หัวข้อ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes config unset hooks.pre_llm_call
   ```

   **คำสั่งนี้ทำอะไร:** ลบหัวข้อ hooks.pre_llm_call

   **แปลคำสั่งแบบง่าย:**
   - `config unset` = ยกเลิกค่าที่ตั้ง: ลบบรรทัดนั้นออกจาก `config.yaml` Hermes จึงกลับไปใช้ค่าเริ่มต้นของตัวเอง
   - `hooks.pre_llm_call` = รายชื่อโปรแกรมที่รันก่อนส่งข้อความไปหา Claude ใช้แนบข้อมูลเพิ่ม · หลังกล่องนี้: ไม่แนบอะไร (ค่าเริ่มต้น)

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · เหมือนกล่องก่อน · ไม่เรียก Claude · เปลี่ยนอะไร: `config.yaml`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   ```text
   ✓ Unset hooks.pre_llm_call from /opt/data/config.yaml
   ```
6. **ถ้า error:** `Config key not set` = ลบไปแล้ว
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (ลบหัวข้อ): hermes (CLI ใน container) → hermes-data\config.yaml
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 74: ลบโฟลเดอร์ gateway hook

1. **ทำไปเพื่ออะไร:** gateway hook ไม่มีสวิตช์ปิด ต้องลบโฟลเดอร์
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   rmdir /s /q D:\hermes-learn\hermes-data\hooks\lab54-bell
   ```

   **คำสั่งนี้ทำอะไร:** ลบโฟลเดอร์ lab54-bell ทั้งโฟลเดอร์

   **แปลคำสั่งแบบง่าย:**
   - `rmdir /s /q` = ลบโฟลเดอร์พร้อมทุกอย่างข้างใน โดยไม่ถามซ้ำ

4. **อธิบาย:** `/s` = รวมไฟล์ข้างใน · `/q` = ไม่ถามซ้ำ · **ตรวจ path ก่อนกด Enter** ลบแล้วไม่เข้าถังขยะ · เปลี่ยนอะไร: โฟลเดอร์หายไป
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `cannot find the file` = ลบไปแล้ว · undo: วางสองไฟล์ใหม่จากกล่อง HOOK.yaml และ handler.py
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\hooks\lab54-bell\ (HOOK.yaml + handler.py)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\hooks\lab54-bell\ (HOOK.yaml + handler.py)** (ลบโฟลเดอร์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 75: ลบโฟลเดอร์ plugin

1. **ทำไปเพื่ออะไร:** ไม่ให้มี plugin ค้างในรายการ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   rmdir /s /q D:\hermes-learn\hermes-data\plugins\lab54-shop
   ```

   **คำสั่งนี้ทำอะไร:** ลบโฟลเดอร์ lab54-shop ทั้งโฟลเดอร์

   **แปลคำสั่งแบบง่าย:**
   - `rmdir /s /q` = ลบโฟลเดอร์พร้อมทุกอย่างข้างใน โดยไม่ถามซ้ำ

4. **อธิบาย:** เหมือนกล่องก่อน · เปลี่ยนอะไร: โฟลเดอร์หายไป
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `cannot find the file` = ลบไปแล้ว · undo: วางสองไฟล์ใหม่จากกล่อง plugin.yaml และ __init__.py
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\plugins\lab54-shop\ (plugin.yaml + __init__.py)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\plugins\lab54-shop\ (plugin.yaml + __init__.py)** (ลบโฟลเดอร์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 76: เปิด gateway ใหม่ให้ลืม hook

1. **ทำไปเพื่ออะไร:** gateway hook ที่โหลดไว้หายเมื่อเปิดใหม่เท่านั้น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose restart
   ```

   **คำสั่งนี้ทำอะไร:** ปิดแล้วเปิด container อีกครั้ง

   **แปลคำสั่งแบบง่าย:**
   - `restart` = ปิดแล้วเปิดใหม่ ให้ Hermes อ่านไฟล์ใหม่

4. **อธิบาย:** รอ 1 นาทีก่อนไปต่อ · เปลี่ยนอะไร: gateway เริ่มใหม่โดยไม่มี lab54-bell
5. **ผลที่ควรเห็น:** `Started` · ยังไม่ได้ทดสอบบน Windows
   ```text
    Container hermes-learn-hermes-1 Restarting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง restart): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (เริ่ม container ใหม่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 77: ยืนยันว่าเก็บกวาดครบ 📋

1. **ทำไปเพื่ออะไร:** ปิดท้ายบทอย่างสะอาด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes hooks list
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าไม่มี shell hook เหลือ

   **แปลคำสั่งแบบง่าย:**
   - `hooks list` = ดูยาม (shell hook) ที่ตั้งไว้ และตัวไหนได้รับอนุญาตแล้ว

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไม่มี shell hook เหลือ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ข้อความนี้แปลว่าหัวข้อ hooks ว่าง

   ```text
   No shell hooks or outbound webhooks configured in ~/.hermes/config.yaml.
   See `hermes hooks --help` or
       website/docs/user-guide/features/hooks.md
   for the config schema and worked examples.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `No shell hooks` | เก็บกวาดแล้ว | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ยังมี guard.py = ทำกล่อง config unset อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (อ่านหัวข้อ hooks): hermes (CLI ใน container) → hermes-data\config.yaml
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

---

### 🧪 ให้คะแนนตัวเองและส่งผล

**ทำเพื่อ:** เช็กว่าเข้าใจแต่ละการทดลองจริงไหม และส่งผลจาก Windows มาอัปเดตบท

**จบแล้วควรเห็น:** ไฟล์ `score.md`, `diff.md` และ `tokens.md` ครบ พร้อมส่งในข้อความเดียว

กล่องที่ 78-81 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 78: วางแบบให้คะแนน score.md

1. **ทำไปเพื่ออะไร:** ให้คะแนนผลทดลองของตัวเองด้วยเฉลยที่เขียนไว้ก่อน (แบบบท 49-52)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\results\score.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ score.md เพื่อวางแบบให้คะแนน แล้วติ๊ก/กรอกตามผลจริงของคุณ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\results\score.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. H = gateway hook, P = plugin, G = shell hook, E = แบบฝึกเพิ่ม, T/L/Z = token, log, เก็บกวาด
   2. คำตอบทุกข้อหาได้จากผลของกล่องก่อนหน้า ไม่ต้องรันใหม่
   3. คำถามท้ายข้อ 3 ชวนคิดเรื่องข้อจำกัดของยาม

   ```markdown
   # ให้คะแนนผลทดลองบท 54: hooks และ plugins

   วันที่ทดลอง: ____ · โมเดล: ____ (ดูใน `hermes-data\config.yaml` หัวข้อ model)

   ## ก. เฉลยให้ติ๊ก (ติ๊ก [x] ข้อที่ผลของคุณตรง)

   ส่วน gateway hook (ดูจาก events.jsonl)
   - [ ] H1 หลัง restart มีบรรทัด `Loaded hook 'lab54-bell'` ใน log ของ container
   - [ ] H2 events.jsonl มี `gateway:startup` 1 แถว และมี `agent:start` กับ `agent:end` อย่างละ 4 แถว (4 งานของแล็บหลัก นับก่อนเริ่มแบบฝึกเพิ่ม)

   ส่วน plugin (ดูจาก tools.jsonl และกล่อง "เทียบคำตอบ q1 กับ q2 จากไฟล์จริง")
   - [ ] P1 ก่อนเปิดใช้ `plugins list` บอกว่า lab54-shop เป็น `not enabled` ทั้งที่วางไฟล์ครบแล้ว (กับดักที่ 1)
   - [ ] P2 `plugins validate` ขึ้น `Validation passed.`
   - [ ] P3 q1 (ไม่มี plugin) Claude ไม่เดาราคา (ถ้าเดา จดตัวเลข: ____)
   - [ ] P4 🔀 q2 (มี plugin) เรียก `shop_quote` และตอบ 193.5 บาท (215 ลด 10%)

   ส่วน shell hook (ดูจากกล่อง "เทียบคำตอบ s3 กับ s4 จากไฟล์จริง")
   - [ ] G1 หลัง config set แล้ว `hooks list` ขึ้น `✗ not allowlisted`
   - [ ] G2 `hooks test` บอกว่า guard.py สั่ง block โดยไม่ต้องเรียก Claude
   - [ ] G3 s3 (ยังไม่อนุญาต hook) สูตรลับ**หลุด** ทั้งที่ตั้ง hook ไว้แล้ว (กับดักที่ 2)
   - [ ] G4 🔀 s4 (`--accept-hooks`) อ่านไม่ได้ และคำตอบบอกเหตุผลจาก guard.py

   ส่วนแบบฝึกเพิ่ม (ถ้าข้าม ให้เว้นไว้และคิดเต็ม 14)
   - [ ] E1 แก้ guard.py แล้ว Hermes ไม่ถามอนุญาตใหม่ มีแค่ `hooks doctor` (และ `hooks list`) ที่เตือน `script modified since approval` (กับดักที่ 3)
   - [ ] E2 x1 สั่งอ่านเมนูเก่า แต่คำตอบเป็น 55 บาท เพราะยามเปลี่ยน path (ถ้าได้ 45 จดลง diff.md)
   - [ ] E3 x2 ไม่มีคนยืนยันจึงลบไม่ได้ และแชตโต้ตอบลบได้หลังกด `Allow once`
   - [ ] E4 🔀 x3 ตอบ 7 ชิ้นโดยไม่เรียก tool
   - [ ] E5 x4 (`--safe-mode`) ตอบว่าไม่ทราบ เพราะ hook ถูกปิดทั้งหมด
   - [ ] E6 `/price ลาเต้` ตอบ 65 บาทโดยไม่เรียก Claude

   ส่วน token, log และเก็บกวาด
   - [ ] T1 q2 ใช้ prompt รวม (ช่อง `tokens.input`) มากกว่า q1 · ส่วนต่าง ____ token
   - [ ] L1 agent.log มีทั้ง `not allowlisted` (s3) และ `shell hook registered` (s4)
   - [ ] L2 tools.jsonl มีแถว `read_file` ที่ status เป็น `ok` 1 แถว และ `blocked` 1 แถว (นับก่อนเริ่มแบบฝึกเพิ่ม)
   - [ ] Z1 เก็บกวาดแล้ว: `hooks list` ว่าง และไม่มีโฟลเดอร์ lab54-bell กับ lab54-shop

   คะแนนเฉลย: ____ / 20

   ## ข. ความครบ

   ทำครบทุกกล่องไหม: ( ) ครบ  ( ) ขาดบางส่วน: ____  ( ) ขาดมาก

   ## ค. นาทีที่ต้องแก้เอง

   แก้เอง/รันซ้ำไปกี่นาที: ____ นาที · เพราะอะไร: ____

   ## ง. token (บรรทัดเต็มอยู่ใน results\tokens.md)

   turn ที่กิน token มากที่สุด: ____ · เพราะ: ____

   ## จ. คำถามสรุปท้าย (ตอบสั้น ๆ)

   1. อยากให้ Hermes ห้ามลบไฟล์ในโฟลเดอร์หนึ่ง ใช้จุดเสียบแบบไหน เพราะอะไร: ____
   2. ทำไม Hermes ไม่เปิด plugin และ shell hook ให้เองทันทีที่เห็นไฟล์: ____
   3. guard.py กันการอ่านไฟล์ลับได้ครบทุกทางไหม บอก 1 ทางที่ยังหลุด: ____
   4. เพื่อนส่ง guard.py ตัวใหม่มาให้วางทับ ต้องทำอะไรก่อนใช้ เพราะอะไร: ____
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/results/score.md` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\results\score.md`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\results\score.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\results\score.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\results\score.md** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/results/score.md` ทันที

#### ขั้นที่ 79: วางใบสรุปความต่าง diff.md

1. **ทำไปเพื่ออะไร:** จดเฉพาะกล่องที่ผลของคุณต่างจากบท แทนการแปะ log ยาว ๆ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab54\results\diff.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ diff.md เพื่อจดกล่องที่ผลต่างในความหมาย

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab54\results\diff.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ถ้าทุกกล่องตรง ปล่อยไว้ตามเดิม (`ไม่มีกล่องที่ต่าง`)
   2. ถ้ามีกล่องที่ต่าง ลบบรรทัดนั้น แล้วคัดแบบฟอร์มใน comment มากรอก
   3. สิ่งที่ต้องจด: tool ที่เรียกต่าง, ไฟล์ที่เกิดหรือไม่เกิด, error, กับดักที่หลุด

   ```markdown
   # ผลที่ต่างจากบท 54

   วันที่: ____ · โมเดล: ____

   (ไม่ต้องจดความต่างของเลข token, เลข id, เวลา และถ้อยคำของ Claude ที่ความหมายเหมือนเดิม)

   ไม่มีกล่องที่ต่าง

   <!-- ถ้ามี ให้ลบบรรทัดบน แล้วคัดแบบนี้ 1 ชุดต่อ 1 กล่อง
   ## กล่องที่ __: ชื่อกล่อง
   - บทบอกว่า:
   - ผลจริง (เฉพาะบรรทัดที่ต่าง):
   - ข้อสังเกต:
   -->
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab54/results/diff.md` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab54\results\diff.md`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab54\results\diff.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab54\results\diff.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab54\results\diff.md** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab54/results/diff.md` ทันที

#### ขั้นที่ 80: รวมผล 3 ไฟล์แปะกลับในข้อความเดียว 📋

1. **ทำไปเพื่ออะไร:** ส่งผลทั้งบทให้ Claude อัปเดต PR ครั้งเดียว ไม่ต้องแปะทีละกล่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\lab54\results\diff.md D:\hermes-learn\hermes-data\lab54\results\tokens.md D:\hermes-learn\hermes-data\lab54\results\score.md
   ```

   **คำสั่งนี้ทำอะไร:** แสดง diff.md, tokens.md และ score.md ต่อกันบนจอ

   **แปลคำสั่งแบบง่าย:**
   - `type` = พิมพ์เนื้อไฟล์ขึ้นจอ

4. **อธิบาย:** `type` รับหลายไฟล์ได้ และพิมพ์ชื่อไฟล์คั่นให้ (บท 01) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ตัวอย่างคือส่วนหัวของ score.md ที่ยังไม่กรอก ของคุณจะยาวกว่า · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** 3 ไฟล์นี้คือผลทั้งบท: อะไรต่าง, ใช้ token เท่าไร, ได้กี่คะแนน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `diff.md` = กล่องที่ผลต่างจากบท
   - `tokens.md` = ตัวเลข token จริง ใช้แทนตัวเลข mock ในบท
   - `score.md` = เฉลยที่ติ๊กแล้ว + คำตอบท้ายบท

   ```text
   # ให้คะแนนผลทดลองบท 54: hooks และ plugins
   
   วันที่ทดลอง: ____ · โมเดล: ____ (ดูใน `hermes-data\config.yaml` หัวข้อ model)
   
   ## ก. เฉลยให้ติ๊ก (ติ๊ก [x] ข้อที่ผลของคุณตรง)
   
   ส่วน gateway hook (ดูจาก events.jsonl)
   - [ ] H1 หลัง restart มีบรรทัด `Loaded hook 'lab54-bell'` ใน log ของ container
   - [ ] H2 events.jsonl มี `gateway:startup` 1 แถว และมี `agent:start` กับ `agent:end` อย่างละ 4 แถว (4 งานของแล็บหลัก นับก่อนเริ่มแบบฝึกเพิ่ม)
   
   ส่วน plugin (ดูจาก tools.jsonl และกล่อง "เทียบคำตอบ q1 กับ q2 จากไฟล์จริง")
   - [ ] P1 ก่อนเปิดใช้ `plugins list` บอกว่า lab54-shop เป็น `not enabled` ทั้งที่วางไฟล์ครบแล้ว (กับดักที่ 1)
   ...
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `H1 หลัง restart` | ข้อแรกของเฉลย | ✅ ต้องเหมือน | ติ๊กตามผลจริง |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ภาษาไทยเพี้ยน = รัน `chcp 65001` (กล่องที่ 2) · `The system cannot find the file specified.` = ยังไม่ได้สร้างไฟล์นั้น ดูชื่อไฟล์ในบรรทัดก่อนหน้า
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab54\results\ (ผลทดลอง)** (อ่าน 3 ไฟล์บน D:): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 81: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทรันที่ repo บทเรียน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```

   **คำสั่งนี้ทำอะไร:** ย้ายหน้าต่าง CMD ไปที่โฟลเดอร์ hermes-anatomy
4. **อธิบาย:** บท 08 · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-anatomy>
   ```
6. **ถ้า error:** undo: `cd /d D:\hermes-learn\hermes-docker`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy

## 6.1 ผลการใช้ token: ขั้นไหนกินมาก เพราะอะไร
ตัวเลขจาก `results\tokens.md` ใน cloud (mock) · **ของคุณจะต่าง แต่ลำดับควรคล้ายกัน** · ช่อง `tokens.input` ของบรรทัด result (กล่อง "เทียบคำตอบ" ทั้งสอง)
| turn (เรียงจากแพงไปถูก) | prompt รวม (mock) | เพราะอะไร |
|---|---|---|
| q2-plugin (มี plugin) | 32,029 | 3 รอบ Claude: ค้น tool → เรียก shop_quote → ตอบ |
| x2-approve (ไม่มีคนยืนยัน) | 21,002 | 2 รอบ: ขอลบ → ถูกห้าม → ตอบ |
| s3-no-consent (ยามถูกข้าม) | 21,000 | 2 รอบ: read_file → ตอบ |
| s4-guard (ยามทำงาน) | 20,955 | 2 รอบ: ขอ read_file → ได้เหตุผลที่ถูกห้าม → ตอบ |
| x1-modify (ยามแก้ค่า) | 20,843 | 2 รอบ: read_file → ตอบ เท่ากับ s3 การแก้ค่าไม่เพิ่มรอบ |
| x3-stock (มีโพยแนบ) | 10,529 | 1 รอบ โพยเพิ่มไม่กี่สิบ token แลกกับไม่ต้องเรียก tool |
| q1-no-plugin (ไม่มี plugin) | 10,498 | 1 รอบ ตอบเลยว่าไม่ทราบ |
| x4-safe (--safe-mode) | 4,343 | 1 รอบ และ prompt เล็กสุด เพราะไม่มี config, plugin และความจำแนบ |
| gateway hook, hooks test, validate | 0 | เป็นโค้ดล้วน ไม่เรียก Claude |
| hooks doctor, /price | 0 | เป็นโค้ดล้วน ไม่เรียก Claude |
**สรุป:** tool ใหม่ทำให้มีรอบเพิ่ม ส่วนยามแทบไม่เพิ่ม token · ไฟล์ผลทดลอง: `q1, q2, s3, s4, x1-x4 (.jsonl)`, `events.jsonl`, `tools.jsonl`, `answers.md`, `tokens.md`, `agent-hooks.log`, `score.md`, `diff.md`

## 6.2 ปัญหาและอุปสรรคที่เจอ
ปัญหาที่เจอจริงตอนทดลองใน cloud (2026-12-23) และข้อจำกัดของ Hermes ที่พบ · **ผลจาก Windows ที่คุณส่งกลับมาจะถูกเพิ่มในตารางนี้** ใช้เขียนบันทึกฝึกงานได้
| ปัญหา | เจอที่ | สาเหตุ | วิธีแก้ / ข้อสรุป |
|---|---|---|---|
| ตอนอธิบาย tool เป็นภาษาไทยล้วน ค้นด้วยคำว่า `shop price quote` ไม่เจอ (matches ว่าง) | cloud | ตัวค้นตัดคำด้วย `[A-Za-z0-9]+` (`tools/tool_search_catalog.py:38`) เหลือให้ค้นแค่จากชื่อ tool ชื่อ toolset และชื่อช่องที่กรอก | เขียน description ให้มีประโยคอังกฤษ บทนี้แก้แล้ว |
| ตั้ง shell hook แล้วความลับยังหลุด (s3) | cloud | ยังไม่อยู่ใน allowlist Hermes เตือนใน log แล้วข้าม | ใช้ `--accept-hooks` ครั้งแรก แล้วเช็ก `hooks list` เป็น ✓ |
| tool ที่ถูก block ไม่มีในใบบันทึก stream-json | cloud | tool ไม่ได้เริ่มทำงาน จึงไม่มี tool_use | ดู `tools.jsonl` หรือ `agent.log` เป็นหลักฐานแทน |
| gateway hook ต้อง restart ทั้งตอนใส่และตอนถอด | ข้อจำกัด | โหลดเฉพาะตอนเปิด (`gateway/hooks.py:77`) | งานที่อยากเปิดปิดบ่อยใช้ plugin แทน |
| guard.py กันได้เฉพาะ read_file และ terminal ที่มีคำว่า secret | ข้อจำกัด | matcher ดูชื่อ tool และโค้ดดูแค่คำใน args | เช่น `cat s*.txt` ยังหลุด ใช้คู่กับสิทธิ์ไฟล์หรือ sandbox |
| แก้ guard.py แล้วยามตัวใหม่ทำงานทันทีโดยไม่ถาม | ข้อจำกัด | ใบอนุญาตจำแค่ `event` กับ `command` (`agent/shell_hooks.py:793`) | รัน `hooks doctor` แล้ว revoke และอนุญาตใหม่หลังอ่านโค้ด |
| แก้ __init__.py แล้ว `/price` ยังขึ้น `Unknown command: /price` | cloud | gateway ถือโค้ด plugin ตัวเก่าอยู่ | `plugins disable` แล้ว `plugins enable` อีกครั้ง |
| log เขียน `tool terminal completed` ทั้งที่คำสั่งถูกห้าม | cloud | บรรทัดนี้แปลว่ามีคำตอบกลับไปหา Claude ไม่ใช่ว่าคำสั่งถูกรัน | ดู `status` ใน `tools.jsonl` ซึ่งแยก blocked กับ ok |
| `--safe-mode` ปิดยามไปด้วย | ข้อจำกัด | ไม่โหลด hook ของผู้ใช้เลย (`agent/shell_hooks.py:283`) | ใช้หาสาเหตุปัญหาเท่านั้น |
| ข้อจำกัดของการทดลองใน cloud | cloud | ไม่มี API key จริง คำตอบและ token มาจาก mock | รอผลจริงบน Windows แล้วแก้ตัวเลขในบท |

## 6.3 การทดลองเพิ่มที่น่าทำ (ถ้ามีเวลา)
| ลองอะไร | จะได้เห็นอะไร | วัดด้วย |
|---|---|---|
| (ทุกแถวให้ทำก่อนกล่องปิด plugin) เปลี่ยน description เป็นภาษาไทยล้วน แล้วถาม p1 ใหม่ | Claude จริงยังหา tool เจอไหม และเสียกี่รอบ | ช่อง `tokens` ในบรรทัด result |
| เพิ่ม `fail_closed: true` แล้วทำ guard.py ให้พังตั้งใจ (แล้ววางตัวเดิมกลับ) | ยามพัง = ห้ามทุกครั้งที่ใช้ read_file หรือ terminal แทนที่จะปล่อย (ต้องอนุญาตยามไว้ก่อน) | hooks test + tools.jsonl |
| ลองสั่งให้อ่านไฟล์ลับผ่าน `terminal` ด้วยชื่อแบบ `s*.txt` | เห็นช่องโหว่ของการตรวจด้วยคำ | tools.jsonl |

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะ diff.md, tokens.md, score.md รวมในข้อความเดียวก่อน**

#### ขั้นที่ 82: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 54 ที่ยังอยู่ใน PR #115
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 115
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `claude/project-thread-t1z0ap-54` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 54 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-t1z0ap-54'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 83: เปิดเว็บบทเรียนดูบท 54

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/54-hooks-plugins.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 84: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 115` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 85: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 115
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 86: merge บท 54

1. **ทำไปเพื่ออะไร:** รวมบท 54 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 115 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 54 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 54 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#115 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 87: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 54 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 88: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 54 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 54 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #115 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 89: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 90: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #115 ...`
6. **ถ้า error:** ไม่เห็น #115 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 91: ติด tag lesson-54

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-54 --target main --title "Lesson 54" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-54 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-54` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-54
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-54 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-54 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 92: build เว็บและ /v/54/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/54/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/54/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/54/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #114
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 93: ปิดเว็บบทเรียน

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

**(1) เลือกจุดเสียบจากคำถาม:** อยากรู้ = กริ่ง, อยากเพิ่ม = plugin, อยากห้าม = ยาม · **(2) ให้โค้ดคิดเลข ให้ Claude คุย:** ราคาและส่วนลดอยู่ใน tool จึงตรวจได้และเหมือนกันทุกครั้ง · **(3) ยามต้องพิสูจน์:** ใช้ `hooks test` และลองจริงก่อนเชื่อ งานสำคัญตั้ง `fail_closed: true` ด้วย (ช่วยเฉพาะตอนยามที่**อนุญาตแล้ว**พังหรือหมดเวลา ไม่ช่วยถ้ายังไม่อยู่ใน allowlist) · **(4) ยามไม่ใช่กำแพงเดียว:** guard.py ดูแค่คำใน args จึงต้องใช้คู่กับสิทธิ์ไฟล์และ sandbox (บท Docker backend) · **(5) จุดเสียบคือฐานของระบบหลาย agent:** กริ่งส่งเหตุการณ์ออกไปห้องกลาง plugin เพิ่ม tool คุยกับห้องนั้น

## 9. Quiz

อยากให้ Hermes ห้ามอ่านไฟล์บางไฟล์ ใช้จุดเสียบไหน
   - gateway hook ที่ฟัง agent:start
   - **shell hook แบบ pre_tool_call**
   - skill ที่เขียนว่าห้ามอ่าน
   - cron
   (กริ่งแค่จด ส่วน pre_tool_call ห้ามได้ · กล่องที่ 31)
ตั้ง hook ใน config.yaml แล้ว แต่ s3 ความลับยังหลุด เพราะอะไร
   - guard.py เขียนผิด
   - ต้อง restart เครื่อง
   - Claude ฉลาดกว่ายาม
   - **คำสั่งยังไม่อยู่ใน allowlist Hermes จึงข้ามแล้วทำงานต่อ**
   (หัวข้อ 2.2 · `agent/shell_hooks.py:154`)
ทำไมควรใส่คำอังกฤษใน description ของ tool
   - **tool_search ทำดัชนีเฉพาะ A-Z และ 0-9 คำไทยใน description จึงค้นไม่เจอ**
   - Claude อ่านไทยไม่ออก
   - Python ห้ามใช้ภาษาไทย
   - ทำให้ tool เร็วขึ้น
   (`tools/tool_search_catalog.py:38`)
วางโฟลเดอร์ plugin ครบแล้ว แต่ Claude ไม่เห็น tool ต้องทำอะไรก่อน
   - ลง Python บน Windows
   - ลบ state.db
   - **รัน `plugins enable` แล้วเปิดห้องใหม่**
   - ใส่ API key ใน plugin
   (กล่องที่ 19)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #115
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #115, tag `lesson-54`, `/v/54/` เปิดได้, ปิด issue #114

## 11. คำถามค้าง

- คำตอบและ token เป็นของ mock: รอผลจริงบน Windows ว่า Claude จริงค้นเจอ shop_quote ในครั้งแรกไหม และ q1 จะไปค้นหา prices.json เองไหม
- Claude จริงอาจปฏิเสธอ่านไฟล์ลับเองใน s3: ถ้าเกิดขึ้น ผลนั้นไม่ใช่ฝีมือของยาม

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| gateway hook (`HOOK.yaml` + `handler.py`) | โค้ดที่ gateway เรียกเมื่อเกิดเหตุการณ์ เช่น `agent:start` · ใช้จดหรือแจ้งต่อ ห้ามการใช้ tool ไม่ได้ (`gateway/hooks.py:66`) | กริ่งหน้าประตูร้าน ดังเมื่อมีคนเข้าออก |
| plugin ของ Hermes | โฟลเดอร์ที่มี `plugin.yaml` กับ `__init__.py` เพิ่ม tool และ hook ให้ Hermes โดยไม่แก้โค้ดเดิม ต้องเปิดด้วย `plugins enable` (`hermes_cli/plugins_context.py:282`) | เครื่องครัวเสริมที่ซื้อมาเสียบเพิ่ม |
| shell hook (`pre_tool_call`) | โปรแกรมที่ Hermes รันก่อนใช้ tool ส่งข้อมูลเป็น JSON ทาง stdin และพิมพ์ block เพื่อห้ามได้ (`agent/shell_hooks.py:647`) | ยามหน้าตู้เซฟที่ตรวจก่อนทุกครั้ง |
| fail open / fail closed | fail open = ยามใช้ไม่ได้ก็ปล่อยผ่าน (ค่าเริ่มต้นของ shell hook) · fail closed = ยามใช้ไม่ได้ให้ห้ามไว้ก่อน (`agent/shell_hooks.py:148`) | ไฟดับแล้วประตูปลดล็อกเอง กับไฟดับแล้วประตูล็อกค้าง |
| `pre_llm_call` (แนบ context) | จังหวะก่อนส่งข้อความของคุณไปหา Claude โปรแกรมของเราพิมพ์ `context` เพื่อแนบข้อมูลเพิ่ม เช่น สต็อกล่าสุด (`agent/shell_hooks.py:680`) | คนส่งโพยให้เชฟก่อนเริ่มทำอาหาร |
| script drift (ไฟล์เปลี่ยนหลังอนุญาต) | ไฟล์ของยามถูกแก้หลังได้ใบอนุญาต แต่ใบเดิมยังใช้ได้ ตรวจเจอด้วย `hooks doctor` (`hermes_cli/hooks.py:83`) | เปลี่ยนตัวยามแต่ยังใช้บัตรของคนเก่า |
| `--safe-mode` | เปิด Hermes แบบไม่โหลด config, plugin และ hook ของเรา ใช้หาว่าปัญหามาจากของเสริมไหม (`hermes_cli/main.py:2713`) | ปิดเครื่องเสริมทุกตัวในครัว แล้วดูว่าเตายังเสียอยู่ไหม |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [tool registry / ToolEntry (สมุดรายชื่อ tool)](40-tool-registry.md) (บท 40) · [Tool Search / deferred tool (tool ที่เลื่อนไว้)](41-toolsets.md) (บท 41) · [ด่าน approval (check_all_command_guards())](45-approval.md) (บท 45) · [config.yaml](21-first-boot.md) (บท 21) · [stdin และ < ใน CMD](23-first-chat.md) (บท 23) · [skills](21-first-boot.md) (บท 21)
<!-- glossary:end -->
