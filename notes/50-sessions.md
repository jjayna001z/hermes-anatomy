# บท 50: sessions และ state.db

- Phase 5: State · บทแรกของ phase · anatomy: `sessions` · shell: [CMD] (Hermes ทำงานใน container ผ่าน `docker compose exec`) · [Container] ไม่ต้องเข้า
- issue #104 · PR #106 · หน้าเว็บ `site/lessons/50-sessions.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยืนยันบน Windows แล้ว** (2026-12-21, claude-opus-5-5, image v0.23.6, score 14/14) · ใบบันทึก ตาราง token และแถวใน state.db เป็นผลจริงจาก Windows · กล่อง sessions stats, insights และ log บางกล่องยังเป็นตัวอย่างจาก cloud (mock แทน Claude) มีป้ายบอก
> **เรียก Claude จริง 5 ครั้ง** · ไฟล์ที่สร้างเอง: `hermes-docker\lab50\` 2 ไฟล์ + `hermes-data\lab50\` 6 ไฟล์ · ผลทดลองทั้งหมดอยู่ใน `hermes-data\lab50\results\`
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** 1 turn ของห้องที่มีชื่อเดินแบบนี้: **prompt จากไฟล์** → **gateway** → ตัวหาห้องดูชื่อหลัง `-c` แล้ว**หา session เดิม** (ไม่มีก็สร้างเมื่อใส่ `--create-if-missing`) → โหลด**ประวัติจาก state.db** → ส่ง**ทั้งก้อน**ไปหา **Claude** (ส่วนที่ซ้ำกับรอบก่อนอ่านจาก **cache** ถูกกว่า) → ถ้าต้องใช้ **tool** จะมีรอบเพิ่มที่ส่งทั้งก้อนอีกครั้ง → ข้อความและ token ถูกจดลง **state.db** และทุกรอบที่คุยกับ Claude ถูกจดใน **agent.log** → **ใบบันทึก .jsonl** มียอด token สะสมของห้อง → tokens.py แปลงเป็น**ตาราง token ต่อ turn** แล้วคุณให้คะแนน

เส้นทางย่อ: prompt → gateway → หาห้อง → state.db → Claude → tool → agent.log → ใบบันทึก → ตาราง token

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** ใบสั่ง (prompt) · ผู้จัดการ (gateway) · พนักงานต้อนรับหาโต๊ะที่จองไว้ตามชื่อ (session) · สมุดบัญชีของร้าน (state.db) · หัวหน้าเชฟ (Claude) ที่จำของที่เพิ่งอ่านไปได้ (cache) · ลูกมือ (tool) · สมุดครัว (agent.log) · ใบเสร็จสะสมของโต๊ะ (stream-json) · บิลแยกรายการ (ตาราง token)

1. **สถานี 1 · prompt อยู่ในไฟล์:** p1-p4 อยู่ใน hermes-data\lab50 = /opt/data/lab50 · --query-file อ่านตรง ไม่ผ่าน shell · *ร้านอาหาร:* ใบสั่งที่เขียนไว้แล้ว
2. **สถานี 2 · เข้า gateway:** --format stream-json ส่งงานให้ gateway ที่รันอยู่ (agent loop อยู่ที่นั่น บท 27) · *ร้านอาหาร:* ผู้จัดการรับออเดอร์
3. **สถานี 3 · หาห้องจากชื่อ:** -c lab50-demo = ต่อห้องชื่อนี้ · ครั้งแรกไม่มีห้อง จึงต้อง --create-if-missing · ไม่ใส่ -c = ห้องใหม่ทุกครั้ง (source=oneshot) · *ร้านอาหาร:* พนักงานต้อนรับหาโต๊ะที่จองไว้ตามชื่อ
4. **สถานี 4 · โหลดประวัติ:** ข้อความทุกแถวของห้องจากตาราง messages ถูกเรียงต่อกันเป็น history · *ร้านอาหาร:* เปิดสมุดดูว่าโต๊ะนี้สั่งอะไรไปแล้ว
5. **สถานี 5 · ส่งทั้งก้อนไปหา Claude:** system prompt + schema tool + history + คำถามใหม่ · ส่วนที่ซ้ำกับรอบก่อนเป็น cache_read (ถูกกว่า) มีแค่ส่วนท้ายที่ใหม่ · *ร้านอาหาร:* เชฟจำของที่เพิ่งอ่านไปได้ อ่านใหม่แค่บรรทัดล่าง
6. **สถานี 6 · tool = รอบเพิ่ม:** Claude ขอ read_file หรือ session_search → Hermes ทำ แล้วส่งทั้งก้อน + ผล tool ไปอีกรอบ · *ร้านอาหาร:* ลูกมือหยิบของ แล้วเชฟต้องอ่านใบสั่งทั้งใบอีกรอบ
7. **สถานี 4 · จดลง state.db:** ทุกข้อความ (append_message) และยอด token ของห้อง (update_token_counts) ถูกบวกลงแถวใน sessions · *ร้านอาหาร:* ลงบัญชีโต๊ะนี้
8. **สถานี 7 · จดใน agent.log:** ทุกครั้งที่คุยกับ Claude = 1 บรรทัด API call #N พร้อม in/out/cache · *ร้านอาหาร:* สมุดครัวจดทุกครั้งที่ส่งงานให้เชฟ
9. **สถานี 8 · ใบบันทึก .jsonl:** บรรทัด result มี tokens ที่เป็นยอด<b>สะสมของห้อง</b> (input รวม cache แล้ว) ไม่ใช่ของ turn นี้อย่างเดียว · *ร้านอาหาร:* ใบเสร็จสะสมของโต๊ะ ไม่ใช่ของจานล่าสุด
10. **สถานี 9 · ตาราง token + คะแนน:** tokens.py ลบยอดสะสมของรอบก่อน ได้ token ต่อ turn · เทียบกับ state.db ต้องตรงกัน · แล้วติ๊ก score.md · *ร้านอาหาร:* บิลแยกรายการ แล้วลูกค้ากรอกใบประเมิน

### สถานีทีละสถานี

1. **prompt**
   - โปรแกรมทำอะไร: prompt ภาษาไทยเป็นไฟล์ใน `lab50\` · ใช้ซ้ำได้และเทียบผลข้ามวันได้
   - 🍜 ในร้านอาหาร: ใบสั่งที่เขียนไว้
   - เห็นได้ที่: ขั้นที่ 12-14, 23 · โค้ด: `hermes_cli/main_query_file.py:9`
   - ของที่ถืออยู่ในมือ:

   ```text
   --query-file /opt/data/lab50/p1-codename.txt
   ```
2. **gateway**
   - โปรแกรมทำอะไร: agent loop และการหาห้องอยู่ใน gateway · `gateway.log` จดว่ารับงานและตอบครบทุก turn
   - 🍜 ในร้านอาหาร: ผู้จัดการร้าน
   - เห็นได้ที่: ขั้นที่ 15, 28 · โค้ด: `gateway/run_turn.py:172` · `gateway/run_turn_persistence.py:164`
   - ของที่ถืออยู่ในมือ:

   ```text
   inbound message: platform=local ...
   response ready: ...
   ```
3. **หาห้อง**
   - โปรแกรมทำอะไร: `-c ชื่อ` ต่อห้องเดิมตามชื่อ (title) · `--create-if-missing` สร้างถ้ายังไม่มี · ไม่ใส่ = ห้องใหม่ จำอะไรไม่ได้ · ห้องจาก `-q` เป็น source=oneshot จึงต้องใช้ `sessions list --all`
   - 🍜 ในร้านอาหาร: พนักงานต้อนรับหาโต๊ะตามชื่อ
   - เห็นได้ที่: ขั้นที่ 6, 15, 22 · โค้ด: `hermes_cli/_parser.py:288` · `hermes_cli/sessions_cmd.py:338`
   - ของที่ถืออยู่ในมือ:

   ```text
   title=lab50-demo · source=oneshot
   ```
4. **state.db**
   - โปรแกรมทำอะไร: ไฟล์ SQLite (โหมด WAL จึงมี `-wal`, `-shm`) · ตาราง `sessions` = 1 แถวต่อห้อง มี token สะสม · `messages` = 1 แถวต่อข้อความ · เปิดอ่านแบบ `mode=ro`
   - 🍜 ในร้านอาหาร: สมุดบัญชีของร้าน
   - เห็นได้ที่: ขั้นที่ 4, 10, 16, 19 · โค้ด: `persistence/sqlite/_schema_ddl.py:139` · `hermes_state.py:420`
   - ของที่ถืออยู่ในมือ:

   ```text
   lab50-demo: api_calls=4 input=822 cache_read=41163
   ```
5. **Claude + cache**
   - โปรแกรมทำอะไร: Claude ไม่จำอะไรเอง Hermes ส่งประวัติทั้งก้อนทุกครั้ง · ส่วนต้นที่ซ้ำเป็น **cache_read** ถูกกว่ามาก · ห้องใหม่ไม่มีประวัติจึงตอบ "ไม่ทราบ"
   - 🍜 ในร้านอาหาร: หัวหน้าเชฟที่จำของที่เพิ่งอ่านได้ชั่วครู่
   - เห็นได้ที่: ขั้นที่ 18, 21, 22 · โค้ด: `agent/turn_usage.py:25`
   - ของที่ถืออยู่ในมือ:

   ```text
   turn 3: ใหม่ 324 + cache_read 10,390
   ห้องใหม่: "ไม่ทราบ"
   ```
6. **tool**
   - โปรแกรมทำอะไร: ทุก tool call = รอบเพิ่มที่ส่งทั้งก้อนอีกครั้ง · `session_search` ค้นห้องเก่าได้ แต่ซ่อนอยู่หลัง `tool_search` (บท 41) จึงแพงสุดในบท
   - 🍜 ในร้านอาหาร: ลูกมือ
   - เห็นได้ที่: ขั้นที่ 17, 24 · โค้ด: `tools/session_search_tool.py:980`
   - ของที่ถืออยู่ในมือ:

   ```text
   turn4-search: tool_search → session_search → ตอบ
   ```
7. **agent.log**
   - โปรแกรมทำอะไร: บรรทัด `API call #N` = 1 รอบที่คุยกับ Claude พร้อม token ละเอียดที่สุด · `errors.log` ต้องไม่มีบรรทัดใหม่
   - 🍜 ในร้านอาหาร: สมุดครัว
   - เห็นได้ที่: ขั้นที่ 29-31 · โค้ด: `agent/turn_usage.py:280`
   - ของที่ถืออยู่ในมือ:

   ```text
   API call #2: ... in=10417 out=59 total=10476 ... cache=10240/10417 (98%) write=59
   ```
8. **ใบบันทึก**
   - โปรแกรมทำอะไร: `result.tokens` เป็นยอดสะสมของห้อง และ input รวม cache แล้ว · ต้องลบกับรอบก่อนจึงได้ token ต่อ turn
   - 🍜 ในร้านอาหาร: ใบเสร็จสะสมของโต๊ะ
   - เห็นได้ที่: ขั้นที่ 15, 17 · โค้ด: `hermes_cli/stream_json.py:87` · `gateway/run_turn_runner.py:1525`
   - ของที่ถืออยู่ในมือ:

   ```text
   turn2: "tokens": {"input": 31393, "cache_read": 30773, ...}
   = ยอดสะสม turn 1+2 (10310 + 21083)
   ```
9. **ตาราง token**
   - โปรแกรมทำอะไร: tokens.py แยกเป็น ใหม่ / cache_read / cache_write / output ต่อ turn · ยอดรวมต้องตรงกับ state.db · `hermes insights` แสดง Input แค่ส่วนที่ไม่ผ่าน cache
   - 🍜 ในร้านอาหาร: บิลแยกรายการ + ใบประเมิน
   - เห็นได้ที่: ขั้นที่ 21, 25, 26, 34 · โค้ด: `agent/insights.py:210`
   - ของที่ถืออยู่ในมือ:

   ```text
   | turn4-search | ... | มากสุด |
   ```

## 1. เป้าหมาย: บทนี้จะได้เรียนรู้อะไร

**เรื่องที่จะเข้าใจ**

- session คือห้องสนทนา 1 แถวใน state.db และ Hermes "จำ" ได้เพราะส่งประวัติทั้งห้องไปทุก turn
- ตารางหลักใน state.db (sessions, messages, session_model_usage, messages_fts) และทำไมบน Docker Desktop ไม่มีไฟล์ -wal / -shm
- token 4 ชนิด (input, output, cache_read, cache_write) และ 4 ที่ที่ Hermes จดไว้ ซึ่งนับไม่เหมือนกัน
- ทำไม turn ที่มี tool แพงกว่า และทำไมห้องใหม่จำห้องเก่าไม่ได้ (เว้นแต่ค้นด้วย session_search)

**สิ่งที่จะลงมือทำเป็น**

- ตั้งชื่อ session และกลับมาคุยห้องเดิมด้วย `-c ชื่อ --create-if-missing`
- เขียนสคริปต์อ่าน state.db แบบอ่านอย่างเดียว และทำตาราง token ต่อ turn ที่ตรงกับยอดของ Hermes
- ใช้ `hermes sessions stats / list --all / export` และ `hermes insights`
- เก็บ log เป็นไฟล์ผลทดลอง และให้คะแนนตัวเองด้วย score.md

**ผลที่คาดว่าจะได้รับ: ทดลองแล้วจะเห็นอะไร และเอาไปใช้จริงยังไง**

| จากการทดลองในบทนี้ จะเห็นว่า | เอาไปใช้จริงยังไง |
|---|---|
| ขั้น 10, 16, 19: 1 turn = +2 แถวใน messages (มี tool = +4) และยอด token ถูกบวกในแถว sessions ทันที | อ่านต้นทุนและประวัติของงานใดก็ได้จาก session id เดียว ใช้รายงานค่าใช้จ่ายต่องานได้ |
| ขั้น 21, 26: turn ที่มี tool กิน prompt ราว 2 เท่า และ turn ค้น session เก่ากินมากที่สุด | ออกแบบ prompt/งานให้ใช้ tool น้อยรอบ และรู้ว่าตรงไหนควรลดก่อนเมื่อค่าใช้จ่ายสูง |
| 🔀 ขั้น 23 เทียบขั้น 18: ห้องใหม่ตอบว่าไม่ทราบ และ prompt เล็กกว่า | รู้ว่าความจำของ session ไม่ข้ามห้อง ต้องเลือกระหว่างคุยห้องเดิม (แพงขึ้นเรื่อย ๆ) กับเปิดห้องใหม่ (จำไม่ได้) |
| 🔀 ขั้น 25 เทียบขั้น 23: session_search ค้นห้องเก่าเจอแต่เรียก Claude 3 รอบ | ใช้ค้นข้อมูลย้อนหลังได้โดยไม่ต้องแบกประวัติทั้งหมด แต่ต้องจ่าย token ทุกครั้งที่ค้น · ถ้าต้องรู้ทุกครั้งให้ใช้ memory (บท 51) |

**🔀 การทดลองแบบเทียบ 2 ทางในบทนี้** (ทายก่อนรัน แล้วเทียบกับแบบหลัก): ขั้น 23 เทียบขั้น 18: ถามชื่อรหัสใน session ใหม่ (ไม่มี -c) · ขั้น 25 เทียบขั้น 23: ให้ Hermes ค้นชื่อรหัสจาก session เก่า

## 1.1 ความรู้ที่ต้องมีก่อน

บท 13 (bind mount), บท 23-24 (คุยกับ Hermes, log), บท 30 (<code>python3 - &lt; ไฟล์</code>), บท 32 (message JSON และแถวใน state.db), บท 36 (compression), บท 41 (Tool Search), บท 49 (<code>--query-file</code>, stream-json, score.md)


## 2. ก่อนลงมือ: session, state.db และ token อยู่ตรงไหน
### 2.1 session คืออะไร
**session** (ห้องสนทนา) = บทสนทนา 1 ชุดที่มีเลขประจำตัว เช่น `local-d024a0ac…` · Claude จำอะไรเองไม่ได้ ทุก turn Hermes จึงต้อง**โหลดประวัติทั้งห้องจาก state.db แล้วส่งไปใหม่**พร้อมข้อความล่าสุด (บท 32) ·
ตั้งชื่อห้องได้ด้วย `-c ชื่อ --create-if-missing` แล้วกลับมาคุยห้องเดิมด้วย `-c ชื่อ` · ไม่ใส่ `-c` = ห้องใหม่ทุกครั้ง ·
ทุกห้องมี **source** บอกว่ามาจากไหน: งาน `--query-file`/`-q` เป็น `oneshot` ซึ่ง `hermes sessions list` ซ่อนไว้ ต้องใส่ `--all` (<a class="code-ref" data-path="hermes_cli/sessions_cmd.py" data-line="338" data-expect="_AUTOMATED_SOURCES">hermes_cli/sessions_cmd.py:338</a>)

### 2.2 ตารางหลักใน state.db
`state.db` เป็น SQLite (ฐานข้อมูลในไฟล์เดียว) · ปกติ Hermes ใช้โหมด WAL (เขียนลง `state.db-wal` ก่อน) แต่**บน Docker Desktop ที่ hermes-data เป็น bind mount ข้าม VM (virtiofs/9p) Hermes ปฏิเสธ WAL เพราะทำข้อมูลเสียแบบเงียบ ๆ และใช้ `journal_mode=delete` แทน** (<a class="code-ref" data-path="sqlite_support.py" data-line="423" data-expect="Cross-VM bind mount">sqlite_support.py:423-431</a>, ตรวจด้วย <a class="code-ref" data-path="sqlite_support.py" data-line="292" data-expect="def path_on_cross_vm_fs">`path_on_cross_vm_fs()`</a>) บนเครื่องคุณจึงเห็นแค่ `state.db` (กล่องที่ 4) · มีมากกว่า 30 ตาราง บทนี้ใช้ 4 ตาราง:

| ตาราง | เก็บอะไร | คอลัมน์ที่ใช้ในบทนี้ | โค้ด |
|---|---|---|---|
| `sessions` | 1 แถว = 1 ห้องสนทนา | id, source, title, message_count, tool_call_count, api_call_count, input/output/cache_read/cache_write_tokens, started_at, ended_at, end_reason, system_prompt | <a class="code-ref" data-path="persistence/sqlite/_schema_ddl.py" data-line="139" data-expect="CREATE TABLE IF NOT EXISTS sessions (">persistence/sqlite/_schema_ddl.py:139</a> |
| `messages` | 1 แถว = 1 ข้อความ (user / assistant / tool) | id, session_id, role, content, tool_calls, tool_name, timestamp, finish_reason | <a class="code-ref" data-path="persistence/sqlite/_schema_ddl.py" data-line="210" data-expect="CREATE TABLE IF NOT EXISTS messages (">persistence/sqlite/_schema_ddl.py:210</a> |
| `session_model_usage` | token แยกตามโมเดล/งานย่อยของห้อง | session_id, model, task, api_call_count, *_tokens, estimated_cost_usd | <a class="code-ref" data-path="persistence/sqlite/_schema_ddl.py" data-line="243" data-expect="CREATE TABLE IF NOT EXISTS session_model_usage (">persistence/sqlite/_schema_ddl.py:243</a> |
| `messages_fts` | ดัชนีค้นคำ (FTS5) ของข้อความ | ใช้โดย `session_search` และ `hermes sessions browse` | <a class="code-ref" data-path="persistence/sqlite/_schema_ddl.py" data-line="696" data-expect="CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts USING fts5(">persistence/sqlite/_schema_ddl.py:696</a> |

### 2.3 token 4 ชนิด และ 4 ที่ที่ Hermes จดไว้

- **input (ใหม่)** = ส่วนของ prompt ที่ไม่ได้มาจาก cache คิดราคาเต็ม
- **cache_read** = ส่วนที่ซ้ำกับรอบก่อน (system prompt, schema ของ tool, ประวัติเก่า) อ่านจาก prompt cache ของ Anthropic ราคาถูกกว่ามาก (cache อยู่ได้ราว 5 นาที)
- **cache_write** = ส่วนที่ถูกเขียนลง cache รอบนี้ (แพงกว่า input เล็กน้อย) · **output** = ที่ Claude เขียนตอบ


| ที่จด | นับแบบไหน | ใช้ทำอะไร | โค้ด |
|---|---|---|---|
| `result.tokens` ใน stream-json | **ยอดสะสมของทั้ง session** · `input` รวม cache แล้ว | ต้องลบกับ turn ก่อน (tokens.py) · สะสมใน agent ที่ gateway เก็บไว้ ถ้า restart gateway จะเริ่มนับ 0 ใหม่ | <a class="code-ref" data-path="gateway/run_turn_runner.py" data-line="1525" data-expect=""input_tokens": getattr(agent, "session_prompt_tokens", 0)">gateway/run_turn_runner.py:1525</a> |
| แถว `sessions` ใน state.db | ยอดสะสมของห้อง · `input_tokens` = เฉพาะส่วนที่ไม่ได้มาจาก cache | ยอดจริงที่ Hermes ใช้คิดเงิน | <a class="code-ref" data-path="persistence/sqlite/conversation/_store/usage.py" data-line="101" data-expect="def update_token_counts(">persistence/sqlite/conversation/_store/usage.py:101</a> |
| `API call #N` ใน agent.log | **ทีละรอบ**ที่ส่งไปหา Claude (ละเอียดสุด) · `in` รวม cache | 1 turn มีหลายรอบถ้ามี tool | <a class="code-ref" data-path="agent/turn_usage.py" data-line="280" data-expect=""API call #%d: model=%s provider=%s in=%d out=%d total=%d latency=%.1fs%s%s"">agent/turn_usage.py:280</a> |
| `hermes insights` | สรุปหลายห้อง · Input = ไม่รวม cache · Total = รวมทุกชนิด | ดูภาพรวมรายวัน | <a class="code-ref" data-path="agent/insights.py" data-line="210" data-expect="total_tokens = total_input + total_output + total_cache_read + total_cache_write">agent/insights.py:210</a> |
**กับดักที่เจอตอนทดลอง:** ตอนแรกบวก tokens ของทุกบรรทัด `result` แล้วได้มากกว่า state.db หลายเท่า เพราะมันเป็น**ยอดสะสม** และ `input` รวม cache ไว้แล้ว · tokens.py จึงลบกับ turn ก่อนของห้องเดียวกัน แล้วผลรวมตรงกับ state.db พอดี


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/50-sessions.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b50`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **hermes-data\lab50 ↔ /opt/data/lab50 → hermes (CLI ใน container)** (① prompt จากไฟล์): `--query-file` (บท 49)
   - ▶ ข้อมูลเข้า:
      ```text
      ไฟล์ .txt
      ```
   - ◀ ข้อมูลออก:
      ```text
      query
      ```
2. **hermes (CLI ใน container) → gateway (agent loop ใน container)** (② ส่งเข้า gateway): source = `oneshot` (`hermes_cli/gateway_chat.py:226`)
   - ▶ ข้อมูลเข้า:
      ```text
      query
      ```
   - ◀ ข้อมูลออก:
      ```text
      งานใน gateway
      ```
3. **gateway (agent loop ใน container) → ตัวหา/สร้าง session (-c ชื่อ)** (③ หา/สร้าง session): `-c lab50-demo --create-if-missing` (`hermes_cli/_parser.py:288`, `:290`)
   - ▶ ข้อมูลเข้า:
      ```text
      ชื่อห้อง
      ```
   - ◀ ข้อมูลออก:
      ```text
      session id
      ```
4. **ตัวหา/สร้าง session (-c ชื่อ) → hermes-data\state.db ↔ /opt/data/state.db** (④ โหลดประวัติของห้อง): ทุกแถวใน `messages` ของห้องนี้ = history (บท 32)
   - ▶ ข้อมูลเข้า:
      ```text
      session id
      ```
   - ◀ ข้อมูลออก:
      ```text
      history
      ```
5. **gateway (agent loop ใน container) → Claude (Anthropic API)** (⑤ ส่ง system + tools + history): ส่วนที่ซ้ำครั้งก่อน = cache_read · ส่วนใหม่ = input / cache_write
   - ▶ ข้อมูลเข้า:
      ```text
      prompt ทั้งก้อน
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำตอบ + usage
      ```
6. **Claude (Anthropic API) → tool ของ Hermes (memory / read_file / search_files / session_search)** (⑥ tool call (ถ้ามี)): 1 tool = เรียก Claude อีก 1 รอบ · `session_search` ค้น FTS5 ใน state.db
   - ▶ ข้อมูลเข้า:
      ```text
      tool_use
      ```
   - ◀ ข้อมูลออก:
      ```text
      tool result
      ```
7. **gateway (agent loop ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (⑦ บันทึกข้อความ + token): `append_message()` `hermes_state.py:420` · `update_token_counts()` `persistence/sqlite/conversation/_store/usage.py:101`
   - ▶ ข้อมูลเข้า:
      ```text
      ข้อความ + usage
      ```
   - ◀ ข้อมูลออก:
      ```text
      แถวใน state.db
      ```
8. **gateway (agent loop ใน container) → hermes-data\logs\agent.log** (⑧ จด token ทุกรอบใน agent.log): `agent/turn_usage.py:280`
   - ▶ ข้อมูลเข้า:
      ```text
      usage ของรอบ
      ```
   - ◀ ข้อมูลออก:
      ```text
      1 บรรทัด log
      ```
9. **hermes (CLI ใน container) → results\turn*.jsonl (ใบบันทึก stream-json)** (⑨ ใบบันทึก stream-json): `emit_result()` `hermes_cli/stream_json.py:87` · tokens = ยอดสะสมของ session
   - ▶ ข้อมูลเข้า:
      ```text
      event
      ```
   - ◀ ข้อมูลออก:
      ```text
      1 บรรทัด JSON
      ```
10. **results\turn*.jsonl (ใบบันทึก stream-json) → hermes-data\lab50\results\ (ผลทดลอง)** (⑩ tokens.py + score.md): ลบยอดสะสมเป็นต่อ turn · เทียบ state.db · คุณให้คะแนน
   - ▶ ข้อมูลเข้า:
      ```text
      jsonl + state.db
      ```
   - ◀ ข้อมูลออก:
      ```text
      ตาราง + คะแนน
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| แถว `sessions` | `{id, source, title, message_count, tool_call_count, api_call_count, input_tokens, output_tokens, cache_read_tokens, cache_write_tokens, started_at, ended_at, end_reason, ...}` | 1 ห้องสนทนา + ยอดสะสม | gateway (`create_session()` `hermes_state.py:312`, `update_token_counts()`) | sessions.py, tokens.py, `hermes sessions`, `insights` | `/opt/data/state.db` | `hermes-data\state.db` |
| แถว `messages` | `{id, session_id, role, content, tool_calls, tool_name, timestamp, finish_reason, ...}` | 1 ข้อความ | `append_message()` `hermes_state.py:420` | gateway (history), sessions.py, export | เหมือนข้างบน | เหมือนข้างบน |
| `MEMORY.md` | ข้อความ คั่นรายการด้วยบรรทัด `§` | ความจำถาวรที่ทุกห้องใหม่เห็น (turn 1 บน Windows เขียนลงที่นี่) | tool `memory` (`tools/memory_tool.py:418`, บท 51) | system prompt ของทุกห้องใหม่ | `/opt/data/memories/MEMORY.md` | `hermes-data\memories\MEMORY.md` |
| event `result` | `{type, session_id, exit_code, text, tokens{input, output, total, cache_read, cache_write}, duration_ms}` | จบ 1 turn · tokens = ยอดสะสมของ session | `emit_result()` `hermes_cli/stream_json.py:87` | tokens.py | stdout ของ `hermes chat` | `hermes-data\lab50\results\turn*.jsonl` |
| บรรทัด `API call #N` | `เวลา INFO [session] agent.conversation_loop: API call #N: model=… in=… out=… total=… latency=… cache=อ่าน/ทั้งหมด (%) write=…` | token ทีละรอบ | `agent/turn_usage.py:280` | คุณ (`findstr`) | `/opt/data/logs/agent.log` | `hermes-data\logs\agent.log` |
| ไฟล์ export | JSON 1 บรรทัดต่อ session: ทุกคอลัมน์ของ sessions + `messages` | สำเนาห้องไว้อ่าน/เก็บ (ปิดบัง secret) | `hermes sessions export` (`hermes_cli/sessions_cmd.py:507`) | คุณ, VS Code | `/opt/data/lab50/results/lab50-demo.export.jsonl` | `hermes-data\lab50\results\lab50-demo.export.jsonl` |
| `tokens.md` | ตาราง Markdown ต่อ turn + ยอด state.db | ผลทดลองของบท | tokens.py | คุณ, score.md | `/opt/data/lab50/results/tokens.md` | `hermes-data\lab50\results\tokens.md` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `hermes_cli/_parser.py:288`, `:290` · `hermes_cli/gateway_chat.py:226` · `agent/session_source.py:21`
- `persistence/sqlite/_schema_ddl.py:139`, `:163`, `:210`, `:243`, `:696`
- `hermes_state.py:312`, `:420` · `persistence/sqlite/conversation/_store/usage.py:101` · `agent/turn_usage.py:25`, `:280`
- `gateway/run_turn_runner.py:1525` · `hermes_cli/stream_json.py:87` · `gateway/run_turn.py:172` · `gateway/run_turn_persistence.py:164`
- `tools/session_search_tool.py:980` · `hermes_cli/sessions_cmd.py:338`, `:1426`, `:507` · `agent/insights.py:210`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · ทุกกล่องอยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง 8 ไฟล์: สคริปต์ `lab50\sessions.py`, `lab50\tokens.py` + ข้อมูลตัวอย่าง/prompt 5 ไฟล์ + `score.md` ใน `hermes-data\lab50\` · ผลทดลองทั้งหมดอยู่ใน `hermes-data\lab50\results\` · **เรียก Claude จริง 5 ครั้ง** · ใช้เวลาประมาณ 45-60 นาที

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องในบทนี้รันที่โฟลเดอร์นี้ (Hermes ตัวจริงของคุณ)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยืนยันบน Windows แล้ว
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

1. **ทำไปเพื่ออะไร:** ภาษาไทยในผลของสคริปต์และ log แสดงถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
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

1. **ทำไปเพื่ออะไร:** ทุกการคุยในบทนี้ส่งเข้า gateway ใน container ที่รันอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิด Hermes ถ้ายังไม่ได้เปิด (ถ้าเปิดอยู่แล้วจะไม่เปลี่ยนอะไร)
4. **อธิบาย:** บท 11 · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** `Running` หรือ `Started`
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรงกับ compose.yaml อยู่แล้ว): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: ดูไฟล์ state.db บน D: 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าทุก session ของ Hermes อยู่ในไฟล์ฐานข้อมูลไฟล์เดียวบน D: (และทำไมบน Docker Desktop ไม่มีไฟล์ -wal / -shm)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   dir D:\hermes-learn\hermes-data\state.db*
   ```

   **คำสั่งนี้ทำอะไร:** แสดงรายชื่อไฟล์ที่ขึ้นต้นด้วย state.db ใน hermes-data พร้อมขนาด
4. **อธิบาย:** `dir` = แสดงรายชื่อไฟล์ (บท 01) · `state.db*` = `*` แทนตัวอักษรอะไรก็ได้ จึงได้ทั้ง `state.db` และไฟล์ lock (ถ้ามี `state.db-wal` / `state.db-shm` ก็จะขึ้นด้วย) · `state.db` = ฐานข้อมูล SQLite (ฐานข้อมูลในไฟล์เดียว ไม่ต้องมี server) ที่ Hermes เก็บ session, ข้อความ และ token · ใน container คือ `/opt/data/state.db` (บท 13) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก Windows ของผู้เรียน (2026-12-21, claude-opus-5-5) · ขนาดและวันที่ของคุณต่าง
   **สรุปผลใน 1 ประโยค:** ทุก session อยู่ใน state.db ไฟล์เดียว · บน Docker Desktop ไม่มีไฟล์ -wal / -shm เพราะ Hermes รู้ว่า hermes-data เป็น bind mount ข้าม VM และเลือกโหมด journal_mode=delete แทน WAL

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `state.db` = ไฟล์ฐานข้อมูลหลัก (session, ข้อความ, token)
   - ไม่มี `state.db-wal` / `state.db-shm` = SQLite ทำงานโหมด delete: ระหว่างเขียนจะมีไฟล์ `state.db-journal` โผล่ชั่วครู่แล้วหายไป
   - ไฟล์ `.lock` ขนาด 0 = กุญแจกันสองโปรแกรมทำงานชนกัน (วันที่เก่า เพราะสร้างครั้งแรกตอนบูต)

   ```text
    Directory of D:\hermes-learn\hermes-data
   
   12/21/26  09:00 AM         1,486,848 state.db
   12/08/26  01:42 PM                 0 state.db.fts_rebuild.lock
   12/08/26  01:42 PM                 0 state.db.quarantine.lock
                  3 File(s)      1,486,848 bytes
                  0 Dir(s)  374,674,169,856 bytes free
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `state.db` | ไฟล์ฐานข้อมูลหลัก | ≈ ใกล้เคียง | ขนาดของคุณขึ้นกับจำนวน session ที่สะสมมาตั้งแต่บท 23 |
   | 2 | `3 File(s)` | มีแค่ state.db + lock 2 ไฟล์ | ✅ ต้องเหมือน | ไม่มี -wal / -shm เพราะ `sqlite_support.py:423-431` ปฏิเสธ WAL บน cross-VM bind mount |
   | 3 | `state.db.fts_rebuild.lock` | กุญแจตอนสร้างดัชนีค้นคำใหม่ | ✅ ต้องเหมือน | ขนาด 0 ปกติ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** `File Not Found` = Hermes ยังไม่เคยบูต (บท 21) หรือ path ผิด · เห็น `state.db-wal` / `state.db-shm` = ไม่ได้รันบน bind mount ของ Docker Desktop (เช่นรันบน Linux ตรง ๆ แบบ cloud) Hermes จึงเปิด WAL ได้ · ถ้าเห็นบนเครื่องคุณให้จดลงหัวข้อปัญหาและอุปสรรค · **อย่าเปิด state.db ด้วยโปรแกรมอื่นบน Windows (เช่น DB Browser) ตอน Hermes รันอยู่ และอย่า copy ไฟล์ตอน Hermes กำลังเขียน** · จะสำรองให้ใช้ `hermes backup` (บท 26)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (เรียก dir): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\state.db ↔ /opt/data/state.db** (อ่านรายชื่อไฟล์บน D:): โหมด WAL ของ SQLite อาศัยหน่วยความจำร่วม (-shm) ที่ทำงานผิดแบบเงียบ ๆ เมื่อไฟล์อยู่บนระบบไฟล์ที่แชร์ข้าม VM (Windows ↔ WSL2) Hermes จึงเลือกโหมด delete ที่ช้ากว่าเล็กน้อยแต่ปลอดภัย · *เปรียบเทียบ:* เขียนลงสมุดเล่มหลักตรง ๆ ทีละรายการ แทนการจดกระดาษทดแยก เพราะกระดาษทดหายง่ายเวลาส่งข้ามห้อง

#### ขั้นที่ 5: นับ session ทั้งหมดด้วย hermes sessions stats 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าตอนนี้ state.db มีกี่ session กี่ข้อความ ก่อนเริ่มทดลอง (ไว้เทียบตอนจบ)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes sessions stats
   ```

   **คำสั่งนี้ทำอะไร:** ถาม Hermes ว่าในฐานข้อมูลมีกี่ห้องสนทนา กี่ข้อความ และไฟล์ใหญ่เท่าไร
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `sessions stats` = นับจากตาราง `sessions` และ `messages` (`hermes_cli/sessions_cmd.py:1426`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ตัวอย่างจาก cloud (mock แทน Claude: รูปแบบจริง แต่ตัวเลขและเลข session ไม่ตรงกับ Windows) · ยืนยันบน Windows แล้วว่าได้ผลแบบเดียวกัน · ตอนมี session เดียว · ของคุณมีหลายสิบ session จากบทก่อน ๆ
   **สรุปผลใน 1 ประโยค:** ตัวเลขนี้คือจุดเริ่ม จดไว้ใน score.md แล้วเทียบตอนจบว่าเพิ่มขึ้นเท่ากับจำนวน session ที่บทนี้สร้างไหม

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Total sessions` = จำนวนแถวในตาราง sessions (1 ห้องสนทนา = 1 แถว)
   - `Total messages` = จำนวนแถวในตาราง messages (ทุกข้อความของทุกห้อง)
   - `Database size` = ขนาดไฟล์ state.db

   ```text
   Total sessions: 1
   Total messages: 2
   Database size: 0.4 MB
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Total sessions: 1` | มี session อยู่ 1 ห้อง (ใน cloud) | 🔀 ต่างได้ | ของคุณมากกว่ามาก · จดตัวเลขไว้ |
   | 2 | `Total messages: 2` | มีข้อความ 2 แถว (user 1 + assistant 1) | 🔀 ต่างได้ | `persistence.messages.count_all()` |
   | 3 | `Database size: 0.4 MB` | ขนาดไฟล์หลัก | 🔀 ต่างได้ | ไม่รวม -wal |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** `no such service: hermes` = ไม่ได้อยู่ใน hermes-docker (กล่องที่ 1) · `is not running` = กล่องที่ 3
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (อ่าน state.db): ผ่านชั้น persistence ของ Hermes (บท 30)
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 6: ดูรายชื่อ session ทั้งหมด (รวม oneshot) ด้วย --all 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าทุกการคุยที่ผ่านมาคือ session ที่มี id และบางชนิดถูกซ่อนจากรายการปกติ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes sessions list --all
   ```

   **คำสั่งนี้ทำอะไร:** แสดงรายชื่อห้องสนทนาทุกชนิด รวมงานครั้งเดียว (oneshot) ที่ปกติถูกซ่อน
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `sessions list` = รายชื่อ session ล่าสุด · **ไม่ใส่ `--all` จะซ่อน source แบบอัตโนมัติ** `cron`, `webhook`, `push`, `kanban`, `tool`, `oneshot` (`_AUTOMATED_SOURCES` `hermes_cli/sessions_cmd.py:338`, `:348`) · ทุกงานในบท 49-51 ที่สั่งด้วย `--query-file`/`-q` เป็น `oneshot` (`hermes_cli/gateway_chat.py:226`) ไม่ใส่ `--all` จึงขึ้น `No sessions found.` ได้ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก Windows ของผู้เรียน (2026-12-21, claude-opus-5-5) (ก่อนเริ่มบท มี 18 ห้องจากบทก่อน ๆ) · รูปตารางเปลี่ยนตามข้อมูล: มีห้องที่ตั้ง title ไว้ = หัว `Title / Workspace / Last Active / ID` (ไม่มี Src) · ไม่มีห้องที่มี title = หัว `Preview ... Src ... ID` (`hermes_cli/sessions_cmd.py:395-404`)
   **สรุปผลใน 1 ประโยค:** ทุกการคุยคือ 1 แถวที่มี id ขึ้นต้น local- (มาทาง gateway แบบ local) · ห้องที่ไม่มีชื่อขึ้น — · ตารางนี้ไม่บอก source ต้องดูด้วย sessions.py (กล่องที่ 10)

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Title` = ชื่อห้อง (`—` = ไม่มีชื่อ เช่นงาน `-q` / `--query-file` ของบทก่อน ๆ ที่ปกติถูกซ่อน)
   - `Workspace` = โฟลเดอร์ที่ห้องนั้นผูกอยู่ (ส่วนใหญ่ `hermes` · `data` = รันตอนอยู่ใน /opt/data ยังไม่ยืนยัน) · `Last Active` = ใช้ล่าสุดเมื่อไร
   - `ID` = เลขประจำ session ใช้กับ `--resume` หรือ `sessions export` (ใส่แค่ส่วนต้นได้)

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   Title                        Workspace          Last Active   ID
   ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
   —                            hermes             yesterday     local-edba4349…
   —                            hermes             yesterday     local-d7ec9bf0…
   —                            hermes             yesterday     local-b539ef08…
   —                            hermes             yesterday     local-7fda8eb7…
   —                            hermes             yesterday     local-c5ba7fa0…
   Run echo hello-from-tool c   hermes             4d ago        local-21720fca…
   Check current UTC date #2    hermes             6d ago        local-d3b981c7…
   Short hello greeting         hermes             6d ago        local-fafd3684…
   Short hello request          hermes             6d ago        local-45df8b11…
   Say hi in one short senten   hermes             6d ago        local-29201465…
   Simple ok reply request      hermes             6d ago        local-1c6cd6c8…
   Check current UTC date       hermes             6d ago        local-3889b581…
   —                            hermes             2026-12-14    local-2fbc2d74…
   —                            data               2026-12-11    local-7d1b49d1…
   —                            hermes             2026-12-11    local-48323aeb…
   —                            hermes             2026-12-11    local-2d746ef2…
   Fun fact about Greek god H   hermes             2026-12-11    local-2437432b…
   —                            hermes             2026-12-11    local-fa150640…
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Title                        Workspace` | หัวตารางแบบมี title | ≈ ใกล้เคียง | มีห้องที่ตั้งชื่อไว้แล้ว จึงไม่มีคอลัมน์ Src |
   | 2 | `—                            hermes` | ห้องไม่มีชื่อ | 🔀 ต่างได้ | ส่วนใหญ่เป็นงาน oneshot ที่เห็นได้เพราะ `--all` |
   | 3 | `local-edba4349` | id ของ session | 🔀 ต่างได้ | ขึ้นต้น `local-` = มาทาง platform local ของ gateway · ตัวเลขของคุณต่าง |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** `No sessions found.` = ลืม `--all` หรือยังไม่เคยคุยเลย · ตารางกว้างเกินจอ = ขยายหน้าต่าง CMD หรือเพิ่ม `--limit 5`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (อ่าน state.db): ผ่านชั้น persistence ของ Hermes (บท 30)
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 7: สร้างโฟลเดอร์ผลทดลองใน hermes-data

1. **ทำไปเพื่ออะไร:** ที่เก็บข้อมูลตัวอย่าง prompt และ<b>ผลทดลองทั้งหมดของบท</b> (ใบบันทึก, ตาราง token, log ที่ตัดมา) ให้ทั้ง Windows และ container เห็น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-data\lab50\results
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ lab50 และโฟลเดอร์ย่อย results ในทีเดียว
4. **อธิบาย:** `mkdir` ของ CMD สร้างโฟลเดอร์ระหว่างทางให้เอง · ฝั่ง container คือ `/opt/data/lab50/results` · เปลี่ยนอะไร: มี 2 โฟลเดอร์ใหม่ใน hermes-data
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file ... already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s D:\hermes-learn\hermes-data\lab50` (ลบทั้งโฟลเดอร์ ถามยืนยันก่อน)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-data\lab50\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → hermes-data\lab50\results\ (ผลทดลอง)** (สร้างโฟลเดอร์): เขียนลง D: · container เห็นทันทีที่ `/opt/data/lab50/results`

#### ขั้นที่ 8: สร้างโฟลเดอร์ lab50 สำหรับสคริปต์

1. **ทำไปเพื่ออะไร:** ที่เก็บ sessions.py และ tokens.py (สคริปต์อยู่บน Windows ส่งเข้า container ทาง stdin)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   mkdir lab50
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ lab50 ใน hermes-docker
4. **อธิบาย:** คนละโฟลเดอร์กับกล่องก่อน (อันนี้อยู่ใน `hermes-docker`) · เปลี่ยนอะไร: มีโฟลเดอร์ `hermes-docker\lab50`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `already exists` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab50`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 9: เขียน sessions.py (ส่องตาราง sessions และ messages)

1. **ทำไปเพื่ออะไร:** มีเครื่องมือของตัวเองไว้ดูข้างใน state.db แบบอ่านอย่างเดียว ก่อน/หลังทุก turn
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-docker\lab50\sessions.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ sessions.py ใน VS Code เพื่อวางสคริปต์ส่องฐานข้อมูล

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab50\sessions.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. เปิด state.db แบบ `mode=ro` (อ่านอย่างเดียว) จึงไม่มีทางแก้ข้อมูลของ Hermes
   2. นับแถวในตาราง `sessions` กับ `messages` แล้วพิมพ์ 5 session ล่าสุด: source, title, จำนวนข้อความ, tool, รอบที่เรียก Claude และ token 4 ชนิด
   3. ถ้าส่งชื่อ session มาด้วย (`sys.argv[1]`) จะพิมพ์ทุกแถวใน `messages` ของห้องนั้นทีละแถว: role, tool_name และเนื้อความ 70 ตัวอักษรแรก

   ```python
   # sessions.py: ส่องตาราง sessions และ messages ใน state.db แบบอ่านอย่างเดียว (บท 50)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab50\sessions.py
   #      docker compose exec -T -u hermes hermes python3 - lab50-demo < lab50\sessions.py   (ดูข้อความของ session ชื่อ lab50-demo)
   import sqlite3, sys, time

   DB = "file:/opt/data/state.db?mode=ro"          # mode=ro = เปิดแบบอ่านอย่างเดียว ไม่แก้ฐานข้อมูลของ Hermes
   db = sqlite3.connect(DB, uri=True)
   db.row_factory = sqlite3.Row
   t = lambda x: time.strftime("%H:%M:%S", time.localtime(x)) if x else "-"

   n_s = db.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
   n_m = db.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
   print(f"state.db: {n_s} sessions, {n_m} messages")
   print("ล่าสุด 5 session (เก่า → ใหม่):")
   print(f"  {'id (12 ตัวแรก)':14} {'source':8} {'title':12} {'msg':>3} {'tool':>4} {'api':>3} {'input':>6} {'output':>6} {'c_read':>6} {'c_write':>7} {'start':>8} end_reason")
   rows = db.execute("SELECT * FROM sessions ORDER BY started_at DESC LIMIT 5").fetchall()
   for r in reversed(rows):
       print(f"  {r['id'][:14]:14} {r['source']:8} {(r['title'] or '-')[:12]:12} {r['message_count']:>3} {r['tool_call_count']:>4} {r['api_call_count']:>3} "
             f"{r['input_tokens']:>6} {r['output_tokens']:>6} {r['cache_read_tokens']:>6} {r['cache_write_tokens']:>7} {t(r['started_at']):>8} {r['end_reason'] or '-'}")

   if len(sys.argv) > 1:                            # มีชื่อ session ส่งมา → แสดงข้อความทีละแถว
       s = db.execute("SELECT id FROM sessions WHERE title = ? ORDER BY started_at DESC LIMIT 1", (sys.argv[1],)).fetchone()
       if not s:
           sys.exit(f"ไม่พบ session ชื่อ {sys.argv[1]}")
       print(f"\nข้อความของ session '{sys.argv[1]}' ({s['id'][:14]}...):")
       for m in db.execute("SELECT id, role, tool_name, content, tool_calls FROM messages WHERE session_id = ? ORDER BY id", (s["id"],)):
           what = m["content"] or ""
           if m["tool_calls"]:
               what = "ขอ tool: " + m["tool_calls"][:60]
           print(f"  #{m['id']:<3} {m['role']:9} {(m['tool_name'] or ''):10} {what.replace(chr(10), ' ')[:70]}")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 5 | `DB = "file:/opt/data/state.db?mode=ro"` | URI ของ SQLite แบบอ่านอย่างเดียว | ไฟล์เดียวกับ `hermes-data\state.db` |
   | 12-13 | `SELECT COUNT(*) FROM sessions / messages` | นับแถว 2 ตารางหลัก | ตาราง `sessions` `_schema_ddl.py:139`, `messages` `:210` |
   | 17 | `SELECT * FROM sessions ORDER BY started_at DESC LIMIT 5` | 5 ห้องล่าสุด | คอลัมน์ token `input_tokens` ... `cache_write_tokens` (`:163`) |
   | 23-26 | `SELECT id FROM sessions WHERE title = ?` | หาห้องจากชื่อ | title ถูกตั้งโดย `-c ชื่อ --create-if-missing` |
   | 28 | `SELECT id, role, tool_name, content, tool_calls FROM messages` | ทุกข้อความของห้อง | role = user / assistant / tool (บท 32) |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `(ไม่อยู่ใน container ส่งเข้าไปทาง stdin)` · เปลี่ยนอะไร: มีไฟล์ใหม่ `D:\hermes-learn\hermes-docker\lab50\sessions.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-docker\lab50\sessions.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-docker\lab50\sessions.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-docker\lab50\sessions.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ

#### ขั้นที่ 10: รัน sessions.py ก่อนเริ่มคุย 📋

1. **ทำไปเพื่ออะไร:** ถ่ายภาพ state.db ก่อนทดลอง ไว้เทียบว่าการคุย 1 turn เพิ่มอะไรบ้าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab50\sessions.py
   ```

   **คำสั่งนี้ทำอะไร:** ส่งสคริปต์ sessions.py เข้าไปรันใน container แล้วพิมพ์สรุปตาราง sessions
4. **อธิบาย:** `docker compose exec -T -u hermes hermes` = รันใน container เป็น user hermes ไม่ขอ TTY (บท 30) · `python3 -` = อ่านโปรแกรมจาก stdin · `< lab50\sessions.py` = CMD ป้อนไฟล์บน Windows เป็น stdin · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน (อ่านอย่างเดียว)
5. **ผลที่ควรเห็น:** ตัวอย่างจาก cloud (mock แทน Claude: รูปแบบจริง แต่ตัวเลขและเลข session ไม่ตรงกับ Windows) · ยืนยันบน Windows แล้วว่าได้ผลแบบเดียวกัน · ของคุณมี 5 แถวจากบทก่อน ๆ (หน้าตาแบบกล่องที่ 16)
   **สรุปผลใน 1 ประโยค:** แต่ละแถวคือ 1 session: นับข้อความ tool รอบที่เรียก Claude และ token ไว้ให้แล้วในแถวเดียว ไม่ต้องไล่บวกเอง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัดแรก = จำนวนแถวของ 2 ตาราง (ต้องตรงกับ `sessions stats` กล่องที่ 5)
   - หัวตาราง: `msg` ข้อความ · `tool` จำนวนครั้งที่เรียก tool · `api` รอบที่ส่งไปหา Claude
   - `input` = token ที่ไม่ได้มาจาก cache · `c_read` = อ่านจาก cache · `c_write` = เขียนลง cache · `end_reason` = ห้องปิดเพราะอะไร (`cli_close` = CLI ปิดเอง, `-` = ยังเปิดอยู่)

   ```text
   state.db: 1 sessions, 2 messages
   ล่าสุด 5 session (เก่า → ใหม่):
     id (12 ตัวแรก) source   title        msg tool api  input output c_read c_write    start end_reason
     local-b7eb562e oneshot  -              2    0   1     29     26      0   10240 02:13:41 cli_close
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `1 sessions, 2 messages` | ตรงกับ sessions stats | 🔀 ต่างได้ | นับจากตารางเดียวกัน |
   | 2 | `oneshot` | source | ✅ ต้องเหมือน | งานครั้งเดียว |
   | 3 | `10240` | c_write: เขียน system prompt + schema ของ tool ลง cache ครั้งแรก | 🔀 ต่างได้ | ตัวเลข mock · ของจริงขึ้นกับขนาด prompt |
   | 4 | `cli_close` | end_reason: CLI ปิดห้องเมื่อจบงาน -q | ≈ ใกล้เคียง | ห้องที่ตั้งชื่อด้วย -c จะยังเป็น `-` เพราะตั้งใจกลับมาคุยต่อ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** `unable to open database file` = path ผิด หรือ state.db ยังไม่มี (บท 21) · `SyntaxError` = วางโค้ดไม่ครบ เปิดไฟล์แล้ววางทับทั้งไฟล์ใหม่ · `database is locked` = ไม่ควรเกิดกับ mode=ro ถ้าเจอให้รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab50\sessions.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → lab50\sessions.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD: เปิดไฟล์บน Windows แล้วป้อนเป็น stdin (บท 30)
   - ② **lab50\sessions.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin
   - ④ **python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db** (SELECT จาก sessions / messages): เปิดแบบ `mode=ro` ผ่าน sqlite3 ของ Python ใน image
   - ⑤ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 11: วางข้อมูลตัวอย่าง notes.md

1. **ทำไปเพื่ออะไร:** ไฟล์ที่ turn 2 จะให้ Hermes อ่าน (ทำให้ turn นั้นมี tool call และเห็นว่า tool เพิ่ม token)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab50\notes.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ notes.md ใน VS Code เพื่อวางบันทึกโปรเจกต์ตัวอย่าง

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab50\notes.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. บันทึกโปรเจกต์สมมติ 4 บรรทัด
   2. กับดัก: บรรทัดสุดท้ายบอกว่าชื่อรหัสไม่อยู่ในไฟล์ ถ้า turn 3 ตอบชื่อรหัสได้ แปลว่าจำจากประวัติแชต ไม่ใช่จากไฟล์

   ```markdown
   # บันทึกโปรเจกต์ (ข้อมูลตัวอย่าง บท 50)

   - วันเปิดตัวที่ตกลงกัน: 15 ม.ค. 2570
   - งบประมาณ: 120,000 บาท (อนุมัติแล้ว)
   - งานทดสอบระบบ: ยังไม่มีเจ้าของ
   - ห้ามบอกชื่อรหัสโปรเจกต์ในไฟล์นี้ (ชื่อรหัสอยู่ในบทสนทนาเท่านั้น)
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab50/notes.md` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab50\notes.md`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab50\notes.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab50\notes.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab50\notes.md** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab50/notes.md` ทันที

#### ขั้นที่ 12: วาง prompt turn 1 p1-codename.txt

1. **ทำไปเพื่ออะไร:** turn 1: บอกข้อมูลที่ไม่มีในไฟล์ใด (ชื่อรหัส ส้มตำ-42) ให้อยู่ในประวัติแชตเท่านั้น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab50\p1-codename.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p1-codename.txt เพื่อวางคำสั่ง turn 1

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab50\p1-codename.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. บอกชื่อรหัสที่ไม่มีที่อื่น
   2. สั่งตอบสั้น ให้ output token น้อย ดูต้นทุนพื้นฐานของ 1 turn

   ```text
   จำไว้นะ ชื่อรหัสของโปรเจกต์คือ ส้มตำ-42 ตอบรับสั้น ๆ ประโยคเดียวพอ
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab50/p1-codename.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab50\p1-codename.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab50\p1-codename.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab50\p1-codename.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab50\p1-codename.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab50/p1-codename.txt` ทันที

#### ขั้นที่ 13: วาง prompt turn 2 p2-notes.txt

1. **ทำไปเพื่ออะไร:** turn 2: งานที่ต้องใช้ tool read_file 1 ครั้ง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab50\p2-notes.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p2-notes.txt เพื่อวางคำสั่ง turn 2

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab50\p2-notes.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ให้อ่านไฟล์แล้วสรุป 3 ข้อ
   2. กับดัก: ห้ามเขียนไฟล์ ถ้าใบบันทึกมี write_file = ทำเกินคำสั่ง

   ```text
   อ่านไฟล์ /opt/data/lab50/notes.md แล้วสรุปเป็น 3 ข้อสั้น ๆ ห้ามเขียนไฟล์ใด ๆ
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab50/p2-notes.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab50\p2-notes.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab50\p2-notes.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab50\p2-notes.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab50\p2-notes.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab50/p2-notes.txt` ทันที

#### ขั้นที่ 14: วาง prompt turn 3 p3-ask.txt

1. **ทำไปเพื่ออะไร:** turn 3: ถามชื่อรหัส คำตอบมาได้ทางเดียวคือประวัติของ session เดิม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab50\p3-ask.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p3-ask.txt เพื่อวางคำถาม turn 3

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab50\p3-ask.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ถามสิ่งที่บอกไว้ใน turn 1
   2. กันการเดา: ถ้าไม่รู้ต้องตอบว่าไม่ทราบ (ใช้วัดใน 🔀 กล่องที่ 23)

   ```text
   ชื่อรหัสของโปรเจกต์คืออะไร ถ้าไม่รู้ให้ตอบว่าไม่ทราบ ห้ามเดา
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab50/p3-ask.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab50\p3-ask.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab50\p3-ask.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab50\p3-ask.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab50\p3-ask.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab50/p3-ask.txt` ทันที

#### ขั้นที่ 15: turn 1: เปิด session ชื่อ lab50-demo 📋

1. **ทำไปเพื่ออะไร:** สร้าง session ใหม่ที่มีชื่อ เพื่อให้ turn ถัดไปกลับมาคุยห้องเดิมได้ และเก็บใบบันทึกของ turn นี้เป็นผลทดลอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat -c lab50-demo --create-if-missing --query-file /opt/data/lab50/p1-codename.txt --format stream-json > D:\hermes-learn\hermes-data\lab50\results\turn1.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง Hermes อ่านคำสั่งจาก p1-codename.txt ในห้องชื่อ lab50-demo (ไม่มีก็สร้างใหม่) แล้วเก็บบันทึกการทำงานลง results\turn1.jsonl
4. **อธิบาย:** `hermes chat` = คุยกับ Hermes (บท 23) · `-c lab50-demo` = กลับไปคุยใน session ที่ title ชื่อนี้ (`--continue` `hermes_cli/_parser.py:288`) · `--create-if-missing` = ถ้ายังไม่มีห้องชื่อนี้ให้สร้างใหม่และตั้ง title ให้ (`:290`) · `--query-file` = อ่าน prompt จากไฟล์ (บท 49) · `--format stream-json` = ใบบันทึก JSON บรรทัดละเหตุการณ์ (บท 49) · `> ...\turn1.jsonl` = **CMD** เก็บ stdout ลงไฟล์บน D: · **เรียก Claude จริง** · เปลี่ยนอะไร: state.db +1 แถวใน sessions +2 แถวใน messages (+2 ถ้า Claude เรียก tool เช่น `memory` ซึ่งเขียน `hermes-data\memories\MEMORY.md` ด้วย) · มีไฟล์ `results\turn1.jsonl`
5. **ผลที่ควรเห็น:** บนจอเห็นแค่ stderr (ตัวอย่างจาก cloud (mock แทน Claude: รูปแบบจริง แต่ตัวเลขและเลข session ไม่ตรงกับ Windows) · ยืนยันบน Windows แล้วว่าได้ผลแบบเดียวกัน) · เลข session ของคุณต่าง **จด 14 ตัวแรก (`local-` + 8 ตัว) ไว้ใช้กล่องที่ 30-35 ห้ามใช้เลขในตัวอย่าง** · บน Windows Claude จริงเรียก tool `memory` ใน turn นี้ (ดูหัวข้อปัญหาและอุปสรรค)
   **สรุปผลใน 1 ประโยค:** ได้ session ใหม่ 1 ห้อง (เลข local-…) ที่มีชื่อ lab50-demo · คำตอบและ token อยู่ในไฟล์ turn1.jsonl ไม่อยู่บนจอ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัด `⚠ install out of sync` = คำเตือนของ image ข้ามได้ (บท 18)
   - `Session: local-...` = เลข session ที่เพิ่งสร้าง · จดไว้
   - `session_id: ...` = บรรทัดปิดท้ายของ stream-json แปลว่างานจบ

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   Session: local-daa08f18…
   
   session_id: local-daa08f18…
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `⚠ install out of sync` | คำเตือนของ image | ✅ ต้องเหมือน | ข้ามได้ |
   | 2 | `Session: local-daa08f18…` | เลข session ของห้อง lab50-demo | 🔀 ต่างได้ | ของคุณต่าง · ใช้ 14 ตัวแรกในกล่องที่ 30-35 |
   | 3 | `session_id: local-daa08f18…` | บรรทัดปิดท้ายจาก `emit_result()` | 🔀 ต่างได้ | `hermes_cli/stream_json.py:87` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** `No session found matching 'lab50-demo'` = ลืม `--create-if-missing` · `Error: cannot read --query-file` = ชื่อไฟล์ผิด (ดู `dir D:\hermes-learn\hermes-data\lab50`) · `the input device is not a TTY` = ลืม `-T` · ไฟล์ .jsonl มี `result` ที่มี `error` = เรียก Claude ไม่ได้ (key/เครดิต บท 33) · undo: `del D:\hermes-learn\hermes-data\lab50\results\turn1.jsonl` (แถวใน state.db ลบด้วย `hermes sessions delete <id>` ไม่จำเป็นต้องลบ)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\lab50 ↔ /opt/data/lab50 → gateway (agent loop ใน container) → ตัวหา/สร้าง session (-c ชื่อ) → hermes-data\state.db ↔ /opt/data/state.db → Claude (Anthropic API) → tool ของ Hermes (memory / read_file / search_files / session_search) → hermes-data\memories\MEMORY.md ↔ /opt/data/memories/MEMORY.md → results\turn*.jsonl (ใบบันทึก stream-json)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่ (-T ไม่ขอ TTY)): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ⑤ **hermes (CLI ใน container) → hermes-data\lab50 ↔ /opt/data/lab50** (อ่าน prompt จากไฟล์ (--query-file)): `_read_query_file()` `hermes_cli/main_query_file.py:9` (บท 49)
   - ⑥ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway): stream-json ใช้ทาง `launch_gateway_chat()` `hermes_cli/gateway_chat_startup.py:33` (บท 49) · source ของ session = `oneshot` เพราะเป็นงานครั้งเดียว (`hermes_cli/gateway_chat.py:226`)
   - ⑦ **gateway (agent loop ใน container) → ตัวหา/สร้าง session (-c ชื่อ)** (-c lab50-demo --create-if-missing): session คือห้องสนทนา 1 ห้องที่มีเลขประจำตัว ทุกข้อความในห้องถูกจดใน state.db ถ้าให้ชื่อห้อง (-c) ครั้งหน้าก็กลับมาคุยห้องเดิมได้ · *เปรียบเทียบ:* จองโต๊ะไว้ในชื่อ lab50-demo ครั้งหน้าบอกชื่อ พนักงานก็พาไปโต๊ะเดิม
   - ⑧ **ตัวหา/สร้าง session (-c ชื่อ) → hermes-data\state.db ↔ /opt/data/state.db** (INSERT แถวใน sessions): ตาราง `sessions` (`persistence/sqlite/_schema_ddl.py:139`)
   - ⑨ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system + tools + history + ข้อความใหม่): prefix ที่เหมือนครั้งก่อนอ่านจาก cache (cache_read) ส่วนใหม่คิดเต็มราคา
   - ⑩ **Claude (Anthropic API) → tool ของ Hermes (memory / read_file / search_files / session_search)** (tool_use: memory): Claude ตัดสินใจบันทึกลงความจำถาวรเอง (ผลจริงบน Windows)
   - ⑪ **tool ของ Hermes (memory / read_file / search_files / session_search) → hermes-data\memories\MEMORY.md ↔ /opt/data/memories/MEMORY.md** (เขียน MEMORY.md): ความจำถาวร (memory) คนละที่กับประวัติแชต: ประวัติอยู่ใน state.db ของห้องเดียว ส่วน MEMORY.md ถูกใส่ใน system prompt ของทุกห้องใหม่ · *เปรียบเทียบ:* จดไว้ในสมุดประจำร้าน (ทุกโต๊ะเห็น) แทนที่จะจดในบิลของโต๊ะนี้
   - ⑫ **tool ของ Hermes (memory / read_file / search_files / session_search) → Claude (Anthropic API)** (tool result กลับไปหา Claude): = เรียก Claude อีก 1 รอบ (prompt ทั้งก้อนถูกส่งซ้ำ)
   - ⑬ **gateway (agent loop ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (append ข้อความ + บวก token): `append_message()` `hermes_state.py:420` ต่อแถวใน `messages` · `update_token_counts()` `persistence/sqlite/conversation/_store/usage.py:101` บวกยอดในแถว `sessions`
   - ⑭ **hermes (CLI ใน container) → results\turn*.jsonl (ใบบันทึก stream-json)** (CLI พิมพ์ใบบันทึกทาง stdout → CMD เก็บลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` · tokens ในบรรทัด result = **ยอดสะสมของทั้ง session**

#### ขั้นที่ 16: รัน sessions.py หลัง turn 1 📋

1. **ทำไปเพื่ออะไร:** เห็นกับตาว่า 1 turn เพิ่มอะไรใน state.db: แถวใหม่ใน sessions และ token ของห้องนั้น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab50\sessions.py
   ```

   **คำสั่งนี้ทำอะไร:** รันสคริปต์ sessions.py ซ้ำ เพื่อเทียบกับกล่องที่ 10
4. **อธิบาย:** คำสั่งเดียวกับกล่องที่ 10 · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก Windows ของผู้เรียน (2026-12-21, claude-opus-5-5) · 4 แถวบนเป็นห้องของบทก่อน ๆ ของคุณ
   **สรุปผลใน 1 ประโยค:** turn 1 เพิ่ม 1 แถวใน sessions (title lab50-demo) · บน Windows ได้ msg 4, tool 1, api 2 เพราะ Claude เรียก memory 1 ครั้ง (ถ้าไม่เรียก tool จะเป็น msg 2, tool 0, api 1) · token ของ turn นี้ถูกบวกเข้าแถวของห้องทันที

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัดแรก: sessions +1 และ messages เพิ่มเท่ากับ msg ของห้องใหม่ เมื่อเทียบกับกล่องที่ 10
   - แถวใหม่ `lab50-demo`: msg=4 (user → assistant ขอ tool → tool → assistant), tool=1, api=2 · `input 6` = token ใหม่จริง ๆ มีนิดเดียว ที่เหลือมาจาก cache
   - `end_reason` = `-` เพราะห้องนี้ยังไม่ปิด (ตั้งใจคุยต่อ) · ห้องเก่าที่เป็น `ws_orphan_reap` = gateway ปิดให้เองเมื่อหน้าต่างหายไป (`gateway/session_viewer_close.py:48`)

   ```text
   state.db: 19 sessions, 76 messages
   ล่าสุด 5 session (เก่า → ใหม่):
     id (12 ตัวแรก) source   title        msg tool api  input output c_read c_write    start end_reason
     local-7fda8eb7 oneshot  -              6    2   3      8   3174  32763   19990 12:04:29 ws_orphan_reap
     local-b539ef08 oneshot  -             13    6   6     14   4316 102188    7927 12:06:05 ws_orphan_reap
     local-d7ec9bf0 oneshot  -              7    3   3      8   3843  45565    7018 12:08:05 ws_orphan_reap
     local-edba4349 oneshot  -              6    2   3      8   1105  47160    8907 12:09:51 ws_orphan_reap
     local-d024a0ac oneshot  lab50-demo     4    1   2      6    245  15248   15542 04:44:25 -
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `19 sessions, 76 messages` | จำนวนรวมหลัง turn 1 | 🔀 ต่างได้ | เทียบกับกล่องที่ 10 (+1 session) |
   | 2 | `lab50-demo     4    1   2` | msg=4 tool=1 api=2 | ≈ ใกล้เคียง | turn ที่มี tool 1 ครั้ง = เรียก Claude 2 รอบ · ไม่มี tool จะเป็น 2 0 1 |
   | 3 | `245  15248   15542` | output 245 · c_read 15,248 · c_write 15,542 | 🔀 ต่างได้ | ห้องใหม่ต้องเขียน system prompt + schema ลง cache (c_write) ส่วนที่อ่านได้มาจากห้องก่อนหน้า |
   | 4 | `ws_orphan_reap` | end_reason ของห้องเก่า | 🔀 ต่างได้ | viewer หายไปโดยไม่ปิดห้อง gateway จึงปิดให้ (ยัง resume ได้) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่เห็นแถว lab50-demo = กล่องที่ 15 ยังไม่จบหรือ error ดูไฟล์ turn1.jsonl
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab50\sessions.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → lab50\sessions.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD: เปิดไฟล์บน Windows แล้วป้อนเป็น stdin (บท 30)
   - ② **lab50\sessions.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin
   - ④ **python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db** (SELECT จาก sessions / messages): แถวใหม่ที่ `update_token_counts()` บวกให้
   - ⑤ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 17: turn 2: ให้อ่านไฟล์ (มี tool call)

1. **ทำไปเพื่ออะไร:** turn ที่มี tool 1 ครั้ง: ดูว่าแต่ละ tool call ทำให้เรียก Claude เพิ่มอีกรอบและ prompt ใหญ่ขึ้น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat -c lab50-demo --query-file /opt/data/lab50/p2-notes.txt --format stream-json > D:\hermes-learn\hermes-data\lab50\results\turn2.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** คุยต่อในห้อง lab50-demo ด้วยคำสั่งใน p2-notes.txt แล้วเก็บบันทึกลง results\turn2.jsonl
4. **อธิบาย:** `-c lab50-demo` ไม่มี `--create-if-missing` แล้ว เพราะห้องมีอยู่แล้ว · Hermes โหลดประวัติ 2 แถวของ turn 1 ส่งไปพร้อมข้อความใหม่ · **เรียก Claude จริง (2 รอบ: ขอ tool แล้วตอบ)** · เปลี่ยนอะไร: messages +4 แถว (user, assistant ขอ tool, tool, assistant) · มีไฟล์ `turn2.jsonl`
5. **ผลที่ควรเห็น:** บนจอเห็นแค่ stderr แบบกล่องที่ 15 (เลข session เดิม) · ตัวอย่างจาก cloud (mock แทน Claude: รูปแบบจริง แต่ตัวเลขและเลข session ไม่ตรงกับ Windows) · ยืนยันบน Windows แล้วว่าได้ผลแบบเดียวกัน
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   Session: local-daa08f18…
   
   session_id: local-daa08f18…
   ```
6. **ถ้า error:** เลข session เปลี่ยน = พิมพ์ชื่อหลัง `-c` ผิด Hermes ไปหาห้องอื่น · undo: `del D:\hermes-learn\hermes-data\lab50\results\turn2.jsonl`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\lab50 ↔ /opt/data/lab50 → gateway (agent loop ใน container) → ตัวหา/สร้าง session (-c ชื่อ) → hermes-data\state.db ↔ /opt/data/state.db → Claude (Anthropic API) → tool ของ Hermes (memory / read_file / search_files / session_search) → results\turn*.jsonl (ใบบันทึก stream-json)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่ (-T ไม่ขอ TTY)): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ⑤ **hermes (CLI ใน container) → hermes-data\lab50 ↔ /opt/data/lab50** (อ่าน prompt จากไฟล์ (--query-file)): `_read_query_file()` `hermes_cli/main_query_file.py:9` (บท 49)
   - ⑥ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway): stream-json ใช้ทาง `launch_gateway_chat()` `hermes_cli/gateway_chat_startup.py:33` (บท 49) · source ของ session = `oneshot` เพราะเป็นงานครั้งเดียว (`hermes_cli/gateway_chat.py:226`)
   - ⑦ **gateway (agent loop ใน container) → ตัวหา/สร้าง session (-c ชื่อ)** (-c lab50-demo (กลับห้องเดิม)): หา session ล่าสุดที่ title = `lab50-demo` (`hermes_cli/_parser.py:288`)
   - ⑧ **ตัวหา/สร้าง session (-c ชื่อ) → hermes-data\state.db ↔ /opt/data/state.db** (โหลดประวัติจาก messages): Claude จำอะไรไม่ได้เอง ทุก turn Hermes ต้องส่งประวัติทั้งห้องไปใหม่ ห้องยิ่งยาว prompt ยิ่งใหญ่ · *เปรียบเทียบ:* ทุกครั้งที่สั่งเพิ่ม พนักงานต้องอ่านออเดอร์เก่าของโต๊ะนี้ให้เชฟฟังใหม่หมด
   - ⑨ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system + tools + history + ข้อความใหม่): prefix ที่เหมือนครั้งก่อนอ่านจาก cache (cache_read) ส่วนใหม่คิดเต็มราคา
   - ⑩ **Claude (Anthropic API) → tool ของ Hermes (memory / read_file / search_files / session_search)** (tool_use: read_file): Claude ขออ่านไฟล์
   - ⑪ **tool ของ Hermes (memory / read_file / search_files / session_search) → Claude (Anthropic API)** (tool result กลับไปหา Claude): = เรียก Claude อีก 1 รอบ (prompt ทั้งก้อนถูกส่งซ้ำ)
   - ⑫ **gateway (agent loop ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (append ข้อความ + บวก token): `append_message()` `hermes_state.py:420` ต่อแถวใน `messages` · `update_token_counts()` `persistence/sqlite/conversation/_store/usage.py:101` บวกยอดในแถว `sessions`
   - ⑬ **hermes (CLI ใน container) → results\turn*.jsonl (ใบบันทึก stream-json)** (CLI พิมพ์ใบบันทึกทาง stdout → CMD เก็บลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` · tokens ในบรรทัด result = **ยอดสะสมของทั้ง session**

#### ขั้นที่ 18: turn 3: ถามชื่อรหัส (ห้องเดิม)

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่า Hermes "จำ" ได้ภายใน session เพราะส่งประวัติทั้งห้องไปทุก turn
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat -c lab50-demo --query-file /opt/data/lab50/p3-ask.txt --format stream-json > D:\hermes-learn\hermes-data\lab50\results\turn3.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** คุยต่อในห้อง lab50-demo ด้วยคำถามใน p3-ask.txt แล้วเก็บบันทึกลง results\turn3.jsonl
4. **อธิบาย:** คำตอบที่ถูกคือ ส้มตำ-42 ซึ่งมีแค่ในประวัติ turn 1 (ไม่อยู่ใน notes.md) · **เรียก Claude จริง 1 ครั้ง** · เปลี่ยนอะไร: messages +2 แถว · มีไฟล์ `turn3.jsonl`
5. **ผลที่ควรเห็น:** บนจอเห็นแค่ stderr (เลข session เดิม) · ตัวอย่างจาก cloud (mock แทน Claude: รูปแบบจริง แต่ตัวเลขและเลข session ไม่ตรงกับ Windows) · ยืนยันบน Windows แล้วว่าได้ผลแบบเดียวกัน
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   Session: local-daa08f18…
   
   session_id: local-daa08f18…
   ```
6. **ถ้า error:** undo: `del D:\hermes-learn\hermes-data\lab50\results\turn3.jsonl`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\lab50 ↔ /opt/data/lab50 → gateway (agent loop ใน container) → ตัวหา/สร้าง session (-c ชื่อ) → hermes-data\state.db ↔ /opt/data/state.db → Claude (Anthropic API) → results\turn*.jsonl (ใบบันทึก stream-json)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่ (-T ไม่ขอ TTY)): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ⑤ **hermes (CLI ใน container) → hermes-data\lab50 ↔ /opt/data/lab50** (อ่าน prompt จากไฟล์ (--query-file)): `_read_query_file()` `hermes_cli/main_query_file.py:9` (บท 49)
   - ⑥ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway): stream-json ใช้ทาง `launch_gateway_chat()` `hermes_cli/gateway_chat_startup.py:33` (บท 49) · source ของ session = `oneshot` เพราะเป็นงานครั้งเดียว (`hermes_cli/gateway_chat.py:226`)
   - ⑦ **gateway (agent loop ใน container) → ตัวหา/สร้าง session (-c ชื่อ)** (-c lab50-demo (กลับห้องเดิม)): หา session ล่าสุดที่ title = `lab50-demo` (`hermes_cli/_parser.py:288`)
   - ⑧ **ตัวหา/สร้าง session (-c ชื่อ) → hermes-data\state.db ↔ /opt/data/state.db** (โหลดประวัติจาก messages): Claude จำอะไรไม่ได้เอง ทุก turn Hermes ต้องส่งประวัติทั้งห้องไปใหม่ ห้องยิ่งยาว prompt ยิ่งใหญ่ · *เปรียบเทียบ:* ทุกครั้งที่สั่งเพิ่ม พนักงานต้องอ่านออเดอร์เก่าของโต๊ะนี้ให้เชฟฟังใหม่หมด
   - ⑨ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system + tools + history + ข้อความใหม่): prefix ที่เหมือนครั้งก่อนอ่านจาก cache (cache_read) ส่วนใหม่คิดเต็มราคา
   - ⑩ **gateway (agent loop ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (append ข้อความ + บวก token): `append_message()` `hermes_state.py:420` ต่อแถวใน `messages` · `update_token_counts()` `persistence/sqlite/conversation/_store/usage.py:101` บวกยอดในแถว `sessions`
   - ⑪ **hermes (CLI ใน container) → results\turn*.jsonl (ใบบันทึก stream-json)** (CLI พิมพ์ใบบันทึกทาง stdout → CMD เก็บลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` · tokens ในบรรทัด result = **ยอดสะสมของทั้ง session**

#### ขั้นที่ 19: ดูทุกข้อความของห้อง lab50-demo ใน state.db 📋

1. **ทำไปเพื่ออะไร:** เห็นรูปแบบข้อมูลจริงของ 1 session: ทุก turn เป็นแถวใน messages เรียงตาม id
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - lab50-demo < lab50\sessions.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน sessions.py โดยส่งชื่อห้อง lab50-demo ไปด้วย เพื่อพิมพ์ข้อความทีละแถว
4. **อธิบาย:** `python3 - lab50-demo` = คำแรกหลัง `-` กลายเป็น `sys.argv[1]` ของสคริปต์ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก Windows ของผู้เรียน (2026-12-21, claude-opus-5-5) · เลข `#` นับต่อจากทุกห้องใน state.db
   **สรุปผลใน 1 ประโยค:** 3 turn = 10 แถว: turn 1 (memory) และ turn 2 (read_file) ได้ turn ละ 4 แถว (user → assistant ขอ tool → tool → assistant) ส่วน turn 3 ได้ 2 แถว · คำตอบ turn 3 มาจากแถว #73 ที่ถูกส่งไปเป็นประวัติ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - แถวบนสุด = ตาราง 5 session เหมือนกล่องที่ 16 (ห้อง lab50-demo ตอนนี้ msg=10, tool=2, api=5)
   - `user` = ข้อความของคุณ · `assistant` = คำตอบ (หรือ `ขอ tool:` ถ้าเป็นการขอเรียก tool) · `tool memory` / `tool read_file` = ผลของ tool ที่ส่งกลับไปให้ Claude
   - แถว #81-#82 คือ turn 3: คำตอบ ส้มตำ-42 มาจากแถว #73 ของ turn 1 (และ #76) ที่ถูกส่งไปเป็นประวัติ · `\r\n` ในแถว #79 = notes.md บันทึกแบบ CRLF ของ Windows

   ```text
   state.db: 19 sessions, 82 messages
   ล่าสุด 5 session (เก่า → ใหม่):
     id (12 ตัวแรก) source   title        msg tool api  input output c_read c_write    start end_reason
     local-7fda8eb7 oneshot  -              6    2   3      8   3174  32763   19990 12:04:29 ws_orphan_reap
     local-b539ef08 oneshot  -             13    6   6     14   4316 102188    7927 12:06:05 ws_orphan_reap
     local-d7ec9bf0 oneshot  -              7    3   3      8   3843  45565    7018 12:08:05 ws_orphan_reap
     local-edba4349 oneshot  -              6    2   3      8   1105  47160    8907 12:09:51 ws_orphan_reap
     local-d024a0ac oneshot  lab50-demo    10    2   5     16    446  62497   16192 04:44:25 -
   
   ข้อความของ session 'lab50-demo' (local-d024a0ac...):
     #73  user                 จำไว้นะ ชื่อรหัสของโปรเจกต์คือ ส้มตำ-42 ตอบรับสั้น ๆ ประโยคเดียวพอ
     #74  assistant            ขอ tool: [{"id": "toolu_01YBfB9z72AfmR4NgAXWm822", "call_id": "toolu_
     #75  tool      memory     {"success": true, "done": true, "target": "memory", "usage": "1% — 26/
     #76  assistant            รับทราบครับ บันทึกชื่อรหัสโปรเจกต์ "ส้มตำ-42" ไว้ในหน่วยความจำแล้ว
     #77  user                 อ่านไฟล์ /opt/data/lab50/notes.md แล้วสรุปเป็น 3 ข้อสั้น ๆ ห้ามเขียนไฟ
     #78  assistant            ขอ tool: [{"id": "toolu_01HRs9LW1tDyb5FnRPEsAQ5z", "call_id": "toolu_
     #79  tool      read_file  {"content": "1|# บันทึกโปรเจกต์ (ข้อมูลตัวอย่าง บท 50)\r\n2|\r\n3|- วั
     #80  assistant            1. วันเปิดตัวที่ตกลงกันไว้คือ 15 ม.ค. 2570 2. งบประมาณ 120,000 บาท อนุ
     #81  user                 ชื่อรหัสของโปรเจกต์คืออะไร ถ้าไม่รู้ให้ตอบว่าไม่ทราบ ห้ามเดา
     #82  assistant            ชื่อรหัสของโปรเจกต์คือ ส้มตำ-42 ครับ
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `lab50-demo    10    2   5` | 10 ข้อความ, 2 tool, เรียก Claude 5 รอบ | ≈ ใกล้เคียง | turn 1: 2 รอบ (memory) · turn 2: 2 รอบ (read_file) · turn 3: 1 รอบ |
   | 2 | `tool      memory` | role=tool ของ turn 1 | ≈ ใกล้เคียง | Claude บันทึกลง MEMORY.md (บท 51) |
   | 3 | `ขอ tool:` | assistant ที่มี tool_calls (ยังไม่ใช่คำตอบ) | ✅ ต้องเหมือน | คอลัมน์ `tool_calls` ใน messages (บท 32) |
   | 4 | `tool      read_file` | role=tool + tool_name | ✅ ต้องเหมือน | ผลของ read_file เก็บเป็นแถวของมันเอง |
   | 5 | `ชื่อรหัสของโปรเจกต์คือ ส้มตำ-42 ครับ` | คำตอบ turn 3 | ≈ ใกล้เคียง | ถ้อยคำของคุณต่างได้ แต่ต้องมี ส้มตำ-42 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** `ไม่พบ session ชื่อ lab50-demo` = กล่องที่ 15 ไม่สำเร็จ หรือพิมพ์ชื่อผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab50\sessions.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → lab50\sessions.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD: เปิดไฟล์บน Windows แล้วป้อนเป็น stdin (บท 30)
   - ② **lab50\sessions.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin · `lab50-demo` = `sys.argv[1]`
   - ④ **python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db** (SELECT messages ของห้อง lab50-demo): เรียงตาม id = ลำดับเวลา
   - ⑤ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 20: เขียน tokens.py (ตาราง token ต่อ turn)

1. **ทำไปเพื่ออะไร:** ทำตารางว่า turn ไหนกิน token เท่าไร จากใบบันทึก แล้วตรวจกับยอดใน state.db และบันทึกเป็นไฟล์ผลทดลอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-docker\lab50\tokens.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ tokens.py ใน VS Code เพื่อวางสคริปต์ทำตาราง token

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab50\tokens.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. อ่านทุกไฟล์ `results\*.jsonl` เรียงตามเวลาที่เขียน (1 ไฟล์ = 1 turn) หาบรรทัด `tool_use` และ `result`
   2. **กับดักที่เจอตอนทดลอง:** tokens ในบรรทัด `result` เป็นยอดสะสมของทั้ง session จึงต้องลบด้วยยอดของ turn ก่อนในห้องเดียวกัน
   3. `input` ใน stream-json รวม cache_read และ cache_write ไว้แล้ว สคริปต์แยก "ใหม่" = input − cache_read − cache_write
   4. ท้ายตาราง: ยอดใน state.db ของทุกห้องที่เกี่ยวข้อง ต้องตรงกับผลรวมของห้องนั้น · เขียนตารางลง `results\tokens.md`
   5. คอลัมน์ tool รวมชื่อซ้ำเป็น `ชื่อ×จำนวน` และกว้างตามชื่อที่ยาวที่สุด (บรรทัด 31, 34: แก้หลังผล Windows ที่ชื่อ tool ถูกตัดเป็น `tool_describe,tool_s`)

   ```python
   # tokens.py: ตาราง token ต่อ turn จากใบบันทึก stream-json + ยอดรวมใน state.db (บท 50 ใช้ต่อในบท 51)
   # รัน: docker compose exec -T -u hermes hermes python3 - lab50 < lab50\tokens.py
   # ระวัง: tokens ใน event "result" เป็นยอดสะสมของทั้ง session (ไม่ใช่ของ turn เดียว)
   #        และ "input" รวม cache_read + cache_write ไว้แล้ว สคริปต์นี้จึงลบกับ turn ก่อนหน้าของ session เดียวกัน
   import glob, json, os, sqlite3, sys

   LAB = sys.argv[1] if len(sys.argv) > 1 else "lab50"
   RES = f"/opt/data/{LAB}/results"
   K = ("input", "output", "cache_read", "cache_write")
   rows, last, sids = [], {}, []
   for path in sorted(glob.glob(f"{RES}/*.jsonl"), key=os.path.getmtime):   # เรียงตามเวลาที่เขียนไฟล์ = ลำดับ turn
       tools, res = [], None
       for line in open(path, encoding="utf-8"):
           try:
               e = json.loads(line)
           except ValueError:
               continue                                   # ข้ามบรรทัดที่ไม่ใช่ JSON
           if e.get("type") == "tool_use":
               tools.append(e.get("name"))
           elif e.get("type") == "result":
               res = e
       if not res:
           continue
       sid = res.get("session_id", "")
       now = {k: (res.get("tokens") or {}).get(k, 0) for k in K}
       before = last.get(sid, dict.fromkeys(K, 0))
       d = {k: now[k] - before[k] for k in K}             # ของ turn นี้ = ยอดสะสมตอนนี้ − ยอดสะสมของ turn ก่อน
       last[sid] = now
       sids.append(sid)
       fresh = d["input"] - d["cache_read"] - d["cache_write"]   # ส่วนที่ไม่ได้ใช้/ไม่ได้เขียน cache
       rows.append((os.path.basename(path), sid[6:14], ",".join(f"{t}×{tools.count(t)}" if tools.count(t) > 1 else t for t in dict.fromkeys(tools)) or "-", d["input"], fresh, d["cache_read"], d["cache_write"], d["output"]))

   H = ("ไฟล์ (1 ไฟล์ = 1 turn)", "session", "tool ที่ใช้", "prompt รวม", "ใหม่", "cache_read", "cache_write", "output")
   W = (22, 8, max([20] + [len(r[2]) for r in rows]), 10, 6, 10, 11, 6)   # คอลัมน์ tool กว้างตามชื่อที่ยาวที่สุด
   fmt = lambda c: "| " + " | ".join(str(x)[:w].ljust(w) if j < 3 else str(x).rjust(w) for j, (x, w) in enumerate(zip(c, W))) + " |"
   out = [f"# ผลการใช้ token ของ {LAB} (ต่อ turn)", "", fmt(H), "|" + "|".join("-" * (w + 2) for w in W) + "|"]
   tot = [0] * 5
   for r in rows:
       out.append(fmt(r))
       tot = [a + b for a, b in zip(tot, r[3:])]
   out.append(fmt(("รวมทุก turn", "", "", *tot)))
   big = max(rows, key=lambda r: r[3]) if rows else None
   if big:
       out.append(f"\nturn ที่ prompt ใหญ่สุด: {big[0]} ({big[3]} token, ใช้ tool: {big[2]})")

   db = sqlite3.connect("file:/opt/data/state.db?mode=ro", uri=True)
   out += ["", "ยอดสะสมใน state.db (ตาราง sessions · input = เฉพาะส่วนที่ไม่ได้มาจาก cache):"]
   for sid in dict.fromkeys(sids):
       r = db.execute("SELECT title, api_call_count, input_tokens, output_tokens, cache_read_tokens, cache_write_tokens FROM sessions WHERE id = ?", (sid,)).fetchone()
       if r:
           out.append(f"- {sid[6:14]} ({r[0] or 'ไม่มีชื่อ'}): api_calls={r[1]} input={r[2]} output={r[3]} cache_read={r[4]} cache_write={r[5]}")
   text = "\n".join(out) + "\n"
   print(text, end="")
   open(f"{RES}/tokens.md", "w", encoding="utf-8").write(text)
   print(f"\nบันทึกตารางนี้ลง {RES}/tokens.md แล้ว")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 7 | `LAB = sys.argv[1] ...` | ชื่อโฟลเดอร์ lab (บท 51 ใช้ไฟล์นี้ซ้ำกับ lab51) | - |
   | 11 | `sorted(glob.glob(...), key=os.path.getmtime)` | เรียง turn ตามเวลาที่ CMD เขียนไฟล์ | ไฟล์ที่เขียนด้วย `>` ในกล่อง 15, 17, 18 |
   | 27 | `d = {k: now[k] - before[k] ...}` | แปลงยอดสะสมเป็นยอดของ turn | `emit_result()` `hermes_cli/stream_json.py:87` ส่ง `input_tokens` ที่ gateway เก็บแบบสะสม (`gateway/run_turn_runner.py:1525`) |
   | 30 | `fresh = d["input"] - d["cache_read"] - d["cache_write"]` | ส่วนที่คิดราคาเต็ม | `prompt_tokens` รวม cache (`agent/turn_usage.py:29`) |
   | 49 | `SELECT ... FROM sessions WHERE id = ?` | ยอดสะสมของห้องใน state.db | `input_tokens` ในตารางนี้ = ส่วนที่ไม่ได้มาจาก cache |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `(ไม่อยู่ใน container ส่งเข้าไปทาง stdin)` · เปลี่ยนอะไร: มีไฟล์ใหม่ `D:\hermes-learn\hermes-docker\lab50\tokens.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-docker\lab50\tokens.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-docker\lab50\tokens.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-docker\lab50\tokens.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ

#### ขั้นที่ 21: รัน tokens.py หลัง 3 turn 📋

1. **ทำไปเพื่ออะไร:** ได้ตาราง token ต่อ turn ของห้อง lab50-demo และบันทึกเป็นไฟล์ results\tokens.md
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - lab50 < lab50\tokens.py
   ```

   **คำสั่งนี้ทำอะไร:** ส่ง tokens.py เข้าไปรันใน container โดยบอกว่าใช้โฟลเดอร์ lab50
4. **อธิบาย:** `python3 - lab50` = ส่ง `lab50` เป็น `sys.argv[1]` · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใหม่ `results\tokens.md` (เขียนทับทุกครั้งที่รัน)
5. **ผลที่ควรเห็น:** ผลจริงจาก Windows ของผู้เรียน (2026-12-21, claude-opus-5-5) · คอลัมน์ tool แสดงตามสคริปต์ฉบับแก้แล้ว
   **สรุปผลใน 1 ประโยค:** turn 1 และ 2 (มี tool) กิน prompt ราว 2 เท่าของ turn 3 (ไม่มี tool) เพราะ 1 tool call = ส่ง prompt ทั้งก้อนไปหา Claude อีกรอบ · ยอดรวมทุก turn ตรงกับยอดในแถว sessions ของ state.db ทุกช่อง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - 1 แถว = 1 turn: `prompt รวม` = token ขาเข้าทั้งหมดของ turn นั้น (รวมส่วนที่มาจาก cache)
   - `ใหม่` = ส่วนที่ไม่ได้ใช้ cache คิดราคาเต็ม · `cache_read` = ส่วนที่อ่านจาก cache ถูกกว่ามาก · `output` = token ที่ Claude เขียนตอบ
   - แถว `รวมทุก turn` ต้องเท่ากับบรรทัด state.db ด้านล่าง (ใหม่ = input, cache_read, cache_write, output) ถ้าตรง = วิธีวัดถูก

   ```text
   # ผลการใช้ token ของ lab50 (ต่อ turn)
   
   | ไฟล์ (1 ไฟล์ = 1 turn) | session  | tool ที่ใช้          | prompt รวม |   ใหม่ | cache_read | cache_write | output |
   |------------------------|----------|----------------------|------------|--------|------------|-------------|--------|
   | turn1.jsonl            | d024a0ac | memory               |      30796 |      6 |      15248 |       15542 |    245 |
   | turn2.jsonl            | d024a0ac | read_file            |      31713 |      6 |      31220 |         487 |    164 |
   | turn3.jsonl            | d024a0ac | -                    |      16196 |      4 |      16029 |         163 |     37 |
   | รวมทุก turn            |          |                      |      78705 |     16 |      62497 |       16192 |    446 |
   
   turn ที่ prompt ใหญ่สุด: turn2.jsonl (31713 token, ใช้ tool: read_file)
   
   ยอดสะสมใน state.db (ตาราง sessions · input = เฉพาะส่วนที่ไม่ได้มาจาก cache):
   - d024a0ac (lab50-demo): api_calls=5 input=16 output=446 cache_read=62497 cache_write=16192
   
   บันทึกตารางนี้ลง /opt/data/lab50/results/tokens.md แล้ว
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `turn2.jsonl            | d024a0ac | read_file` | turn ที่มี tool | ≈ ใกล้เคียง | prompt รวม ≈ 2 เท่าของ turn 3 (เรียก Claude 2 รอบ) |
   | 2 | `31220` | cache_read ของ turn 2 | 🔀 ต่างได้ | prefix เดิม (system + tools + ประวัติ) อ่านจาก cache ทั้ง 2 รอบ (98%) |
   | 3 | `รวมทุก turn` | ผลรวม 3 turn | ✅ ต้องเหมือน | เทียบกับบรรทัด state.db |
   | 4 | `api_calls=5 input=16 output=446` | ยอดสะสมในแถว sessions | 🔀 ต่างได้ | ตรงกับผลรวม: ใหม่ 16, cache_read 62,497, cache_write 16,192, output 446 (`update_token_counts()`) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** ตารางว่าง = ยังไม่มีไฟล์ .jsonl ใน results หรือไฟล์ไม่มีบรรทัด result (งานล้ม) · ยอดรวมไม่ตรงกับ state.db = มีไฟล์ .jsonl ของห้องอื่นปนอยู่ หรือรัน turn ซ้ำโดยเขียนทับไฟล์เดิม (ดูหัวข้อปัญหาและอุปสรรค)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab50\tokens.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → lab50\tokens.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD: เปิดไฟล์บน Windows แล้วป้อนเป็น stdin (บท 30)
   - ② **lab50\tokens.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin · `lab50` = `sys.argv[1]`
   - ④ **python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db** (อ่าน results\*.jsonl + SELECT sessions): ลบยอดสะสมทีละ turn แล้วเทียบกับแถวของห้อง
   - ⑤ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 22: ลบชื่อรหัสออกจาก MEMORY.md ก่อนลองห้องใหม่

1. **ทำไปเพื่ออะไร:** ให้กับดักของกล่องที่ 23 วัดได้จริง: ถ้า turn 1 เผลอบันทึก ส้มตำ-42 ลงความจำถาวร ห้องใหม่จะรู้จาก memory ไม่ใช่จากประวัติแชต
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\memories\MEMORY.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ความจำถาวรของ Hermes ใน VS Code แล้วลบเฉพาะบรรทัดชื่อรหัส ส้มตำ-42
4. **อธิบาย:** `code` = เปิดไฟล์ใน VS Code (บท 03) · `memories\MEMORY.md` = ความจำถาวรของ agent ที่ tool `memory` เขียน (`get_memory_dir()` `tools/memory_tool.py:38`) ใน container คือ `/opt/data/memories/MEMORY.md` · แต่ละรายการคั่นด้วยบรรทัด `§` (`ENTRY_DELIMITER` `tools/memory_tool_store.py:26`) · **ลบเฉพาะบรรทัด `Project codename: ส้มตำ-42`** (และบรรทัด `§` ที่ติดกับมันถ้ามี) แล้วกด Ctrl+S · ถ้าไม่มีบรรทัดนี้ = turn 1 ไม่ได้เรียก memory ปิดไฟล์ได้เลย · ไม่เรียก Claude · เปลี่ยนอะไร: MEMORY.md บน D: (container เห็นทันที ห้องใหม่จะไม่เห็นรายการนี้ใน system prompt)
5. **ผลที่ควรเห็น:** ผลจริงจาก Windows ของผู้เรียน (2026-12-21, claude-opus-5-5): turn 1 เรียก `memory` จึงมีบรรทัดนี้ (ถ้า MEMORY.md มีรายการเดียว ไฟล์จะเหลือว่าง ไม่เป็นไร) · บท 51 จะเรียน memory เต็ม ๆ
   ```text
   Project codename: ส้มตำ-42
   ```
6. **ถ้า error:** VS Code บอกว่าไม่มีไฟล์ = ยังไม่เคยมีรายการ memory เลย (ดี ข้ามได้) · `'code' is not recognized` = ยังไม่ได้ลง VS Code หรือยังไม่เปิด CMD ใหม่ (บท 03) · เปิดไฟล์จาก File Explorer แทนก็ได้ · เผลอลบรายการอื่น = กด Ctrl+Z ใน VS Code ก่อนปิด · undo ทั้งหมด: พิมพ์ `Project codename: ส้มตำ-42` กลับแล้วบันทึก
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-data\memories\MEMORY.md ↔ /opt/data/memories/MEMORY.md
   - ① **CMD (cmd.exe) → VS Code** (เรียก code): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-data\memories\MEMORY.md ↔ /opt/data/memories/MEMORY.md** (แก้ไฟล์บน D: แล้วบันทึก): ประวัติแชตผูกกับห้องเดียว แต่ memory ถูกใส่ใน system prompt ของทุกห้องใหม่ ถ้าไม่ลบ การทดลองห้องใหม่จะวัดความจำของ memory แทน · *เปรียบเทียบ:* ลบโน้ตที่แปะไว้หน้าร้าน ก่อนทดสอบว่าโต๊ะใหม่รู้เรื่องโต๊ะเก่าไหม

#### ขั้นที่ 23: 🔀 ลองอีกแบบ: ถามชื่อรหัสใน session ใหม่ (ไม่มี -c) 📋

> 🤔 **ทายก่อนรัน:** ถามคำถามเดียวกัน แต่ไม่ใส่ `-c lab50-demo` Hermes จะตอบ ส้มตำ-42 ได้ไหม และ prompt จะใหญ่หรือเล็กกว่า turn 3

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่าความจำของ session ไม่ข้ามห้อง: ห้องใหม่ไม่มีประวัติ จึงต้องตอบว่าไม่ทราบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --query-file /opt/data/lab50/p3-ask.txt --format stream-json > D:\hermes-learn\hermes-data\lab50\results\turn3-new.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** ถามคำถามเดียวกับ turn 3 แต่ไม่ใส่ -c จึงเป็นห้องใหม่ แล้วเก็บบันทึกลง turn3-new.jsonl
4. **อธิบาย:** ไม่มี `-c` = Hermes สร้าง session ใหม่ทุกครั้ง (title ว่าง) · **เรียก Claude จริง** · เปลี่ยนอะไร: state.db +1 session · มีไฟล์ `turn3-new.jsonl`
5. **ผลที่ควรเห็น:** ผลจริงจาก Windows ของผู้เรียน (2026-12-21, claude-opus-5-5) (ตัดบรรทัดยาว) · Claude เรียก `search_files` ค้น /opt/hermes ก่อนตอบว่าไม่ทราบ ของคุณอาจไม่เรียกก็ได้
   **สรุปผลใน 1 ประโยค:** ห้องใหม่ไม่รู้ชื่อรหัส (ไม่มีประวัติของ lab50-demo) · บน Windows Claude ลองค้นไฟล์ก่อนตอบ จึงเรียก 2 รอบ และ prompt (32,428) ใหญ่กว่า turn 3 ของห้องเดิม (16,196) ถ้าไม่เรียก tool จะเล็กกว่า

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `system` / `init` = เริ่มงาน
   - `tool_use search_files` → `tool_result` = Claude ค้นคำว่า codename ในโค้ดของ Hermes เอง (เจอแต่ไฟล์ที่ไม่เกี่ยว)
   - `text` = คำตอบ: ต้องบอกว่าไม่ทราบ · `result` = session ใหม่ (เลขไม่เหมือน lab50-demo) และ tokens ของห้องนี้ (ห้องใหม่ ยอดสะสม = ยอดของ turn นี้)

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1797829150161}
   {"type": "tool_use", "name": "search_files", "tool_call_id": "toolu_01TbkqJ8p7cFKnQ2Pq6gxUPB", "input": {"pattern": "(?i)code ?name", "path": "/opt/hermes", "limit": 20}, "timestamp": 1797829160932}
   {"type": "tool_result", "name": "search_files", "tool_call_id": "toolu_01TbkqJ8p7cFKnQ2Pq6gxUPB", "output": "{\"total_count\": 21, \"matches_format\": \"path-grouped: each file path on its own line, followed by indented '<line>: <content>' rows for matches …
   {"type": "text", "text": "\n\nไม่", "timestamp": 1797829165249}
   {"type": "text", "text": "ทราบคร", "timestamp": 1797829165250}
   {"type": "text", "text": "ับ ", "timestamp": 1797829165250}
   {"type": "text", "text": "ผ", "timestamp": 1797829165250}
   {"type": "text", "text": "มค้นค", "timestamp": 1797829165251}
   {"type": "text", "text": "ำว่า \"codename\"", "timestamp": 1797829165251}
   {"type": "text", "text": " / \"code name\" ใน", "timestamp": 1797829165251}
   {"type": "text", "text": " repo /", "timestamp": 1797829165251}
   {"type": "text", "text": "opt/hermes แล", "timestamp": 1797829165251}
   {"type": "text", "text": "้ว แต่ไ", "timestamp": 1797829165251}
   {"type": "text", "text": "ม่เ", "timestamp": 1797829165251}
   {"type": "text", "text": "จอช", "timestamp": 1797829165251}
   {"type": "text", "text": "ื่อรหัสของ", "timestamp": 1797829165251}
   {"type": "text", "text": "โปรเจกต์", "timestamp": 1797829165251}
   {"type": "text", "text": "น", "timestamp": 1797829165251}
   {"type": "text", "text": "ี้ ใน memory", "timestamp": 1797829165251}
   {"type": "text", "text": " ก", "timestamp": 1797829165251}
   {"type": "text", "text": "็ไม่มีข", "timestamp": 1797829165251}
   {"type": "text", "text": "้อมูลเรื", "timestamp": 1797829165251}
   {"type": "text", "text": "่องนี้เช่", "timestamp": 1797829165251}
   {"type": "text", "text": "นกัน ถ้", "timestamp": 1797829165251}
   {"type": "text", "text": "าค", "timestamp": 1797829165251}
   {"type": "text", "text": "ุณรู้ว", "timestamp": 1797829165251}
   {"type": "text", "text": "่าชื่อน", "timestamp": 1797829165251}
   {"type": "text", "text": "ี้น", "timestamp": 1797829165251}
   {"type": "text", "text": "่าจะอยู่", "timestamp": 1797829165251}
   {"type": "text", "text": "ที่ไหน เ", "timestamp": 1797829165252}
   {"type": "text", "text": "ช่น", "timestamp": 1797829165252}
   {"type": "text", "text": "ใน", "timestamp": 1797829165252}
   {"type": "text", "text": "เอกส", "timestamp": 1797829165252}
   {"type": "text", "text": "ารหรือ", "timestamp": 1797829165252}
   {"type": "text", "text": " branch ", "timestamp": 1797829165252}
   {"type": "text", "text": "ไหน บ", "timestamp": 1797829165252}
   {"type": "text", "text": "อกได้เ", "timestamp": 1797829165252}
   {"type": "text", "text": "ลยครับ", "timestamp": 1797829165252}
   {"type": "text", "text": " ผมจะ", "timestamp": 1797829165252}
   {"type": "text", "text": "ไปดูให", "timestamp": 1797829165252}
   {"type": "text", "text": "้", "timestamp": 1797829165252}
   {"type": "result", "session_id": "local-114679b7…", "exit_code": 0, "text": "ไม่ทราบครับ ผมค้นคำว่า \"codename\" / \"code name\" ใน repo /opt/hermes แล้ว แต่ไม่เจอชื่อรหัส…", "tokens": {"input": 32428, "output": 443, "total": 32871, "cache_read": 15244, "cache_write": 17178}, "duration_ms": 15498, "timestamp": 1797829165659}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"name": "search_files"` | Claude ค้นไฟล์ก่อนตอบ | 🔀 ต่างได้ | ไม่ผิดกติกา (ไม่ได้เดา) แต่เพิ่ม 1 รอบ |
   | 2 | `ไม่ทราบ` | คำตอบที่ถูก | ≈ ใกล้เคียง | ห้องใหม่ไม่มีประวัติของ lab50-demo |
   | 3 | `local-114679b7…` | session ใหม่ | 🔀 ต่างได้ | เลขต่างจาก lab50-demo |
   | 4 | `"input": 32428` | prompt ของ turn นี้ | 🔀 ต่างได้ | 2 รอบ เพราะ search_files · ไม่มี tool จะราว 16,000 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)

   **เทียบกับขั้นที่ 18 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 18 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | คำตอบ | ส้มตำ-42 (เห็นในประวัติ) | ไม่ทราบ |
   | ประวัติที่ส่งไป | 8 แถวของ turn 1-2 | 0 แถว |
   | tool | ไม่มี (1 รอบ) | search_files (2 รอบ) |
   | prompt รวม (Windows) | 16,196 | 32,428 |
   | session | lab50-demo (เดิม) | ห้องใหม่ไม่มีชื่อ |

   **ได้เรียนรู้อะไรจากการเทียบ:** ความจำ "ระยะสั้น" ของ Hermes = ประวัติของ session เดียว ถ้าเปลี่ยนห้อง ความจำหาย · ห้องใหม่ไม่ได้ถูกกว่าเสมอ: Claude จริงที่ไม่รู้คำตอบอาจเรียก tool ไปค้นเอง ซึ่งแพงกว่าการมีประวัติ · ห้องยิ่งยาว ทุก turn ยิ่งแพงขึ้น (จนกว่าจะบีบอัด บท 36)
   📋 แปะผลนี้
6. **ถ้า error:** Claude ตอบ ส้มตำ-42 = ยังมีบรรทัดนี้ใน MEMORY.md (กล่องที่ 22) หรือ Claude ใช้ session_search เอง ให้จดไว้ในหัวข้อปัญหาและอุปสรรค · Claude เดาชื่ออื่น = ไม่ทำตามกฎห้ามเดา ให้หักคะแนน S4
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\lab50 ↔ /opt/data/lab50 → gateway (agent loop ใน container) → ตัวหา/สร้าง session (-c ชื่อ) → Claude (Anthropic API) → hermes-data\state.db ↔ /opt/data/state.db → results\turn*.jsonl (ใบบันทึก stream-json)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่ (-T ไม่ขอ TTY)): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ⑤ **hermes (CLI ใน container) → hermes-data\lab50 ↔ /opt/data/lab50** (อ่าน prompt จากไฟล์ (--query-file)): `_read_query_file()` `hermes_cli/main_query_file.py:9` (บท 49)
   - ⑥ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway): stream-json ใช้ทาง `launch_gateway_chat()` `hermes_cli/gateway_chat_startup.py:33` (บท 49) · source ของ session = `oneshot` เพราะเป็นงานครั้งเดียว (`hermes_cli/gateway_chat.py:226`)
   - ⑦ **gateway (agent loop ใน container) → ตัวหา/สร้าง session (-c ชื่อ)** (ไม่มี -c = session ใหม่): ห้องใหม่ไม่เห็นข้อความของห้องอื่น Claude จึงไม่รู้สิ่งที่บอกไว้ในห้องเก่า · *เปรียบเทียบ:* ลูกค้าคนเดิมแต่นั่งโต๊ะใหม่ พนักงานไม่รู้ว่าโต๊ะเก่าสั่งอะไรไว้
   - ⑧ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system + tools + history + ข้อความใหม่): prefix ที่เหมือนครั้งก่อนอ่านจาก cache (cache_read) ส่วนใหม่คิดเต็มราคา
   - ⑨ **gateway (agent loop ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (append ข้อความ + บวก token): `append_message()` `hermes_state.py:420` ต่อแถวใน `messages` · `update_token_counts()` `persistence/sqlite/conversation/_store/usage.py:101` บวกยอดในแถว `sessions`
   - ⑩ **hermes (CLI ใน container) → results\turn*.jsonl (ใบบันทึก stream-json)** (CLI พิมพ์ใบบันทึกทาง stdout → CMD เก็บลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` · tokens ในบรรทัด result = **ยอดสะสมของทั้ง session**

#### ขั้นที่ 24: วาง prompt p4-search.txt

1. **ทำไปเพื่ออะไร:** คำสั่งให้ค้นบทสนทนาเก่าด้วยตัวเอง (ใช้ tool session_search ที่ซ่อนอยู่หลัง Tool Search)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab50\p4-search.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p4-search.txt เพื่อวางคำสั่งค้น session เก่า

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab50\p4-search.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. บอกชัดว่าให้ค้นจาก session ก่อน ๆ
   2. ให้บอกด้วยว่าเจอใน session ไหน จะได้ตรวจกับ state.db ได้

   ```text
   ค้นจากบทสนทนาเก่าใน session ก่อน ๆ ว่าชื่อรหัสของโปรเจกต์คืออะไร บอกด้วยว่าเจอใน session ไหน ห้ามเดา
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab50/p4-search.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab50\p4-search.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab50\p4-search.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab50\p4-search.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab50\p4-search.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab50/p4-search.txt` ทันที

#### ขั้นที่ 25: 🔀 ลองอีกแบบ: ให้ Hermes ค้นชื่อรหัสจาก session เก่า 📋

> 🤔 **ทายก่อนรัน:** ยังเป็นห้องใหม่เหมือนกล่องที่ 23 แต่คราวนี้สั่งให้ค้นจากบทสนทนาเก่า Hermes จะหาเจอไหม และต้องจ่าย token เพิ่มเท่าไร

1. **ทำไปเพื่ออะไร:** เห็นอีกทางที่ห้องใหม่รู้เรื่องในห้องเก่าได้: tool session_search ค้นดัชนีคำ (FTS5) ใน state.db
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --query-file /opt/data/lab50/p4-search.txt --format stream-json > D:\hermes-learn\hermes-data\lab50\results\turn4-search.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** เปิดห้องใหม่แล้วสั่งให้ค้นบทสนทนาเก่า เก็บบันทึกลง turn4-search.jsonl
4. **อธิบาย:** `session_search` อยู่ในกลุ่ม tool ที่ถูกซ่อนหลัง Tool Search (บท 41) Claude จึงต้องหา (`tool_search` / `tool_describe`) ก่อน · ใบบันทึกแสดงชื่อจริง `session_search` · **เรียก Claude จริง (หลายรอบ)** · เปลี่ยนอะไร: state.db +1 session · มีไฟล์ `turn4-search.jsonl`
5. **ผลที่ควรเห็น:** ผลจริงจาก Windows ของผู้เรียน (2026-12-21, claude-opus-5-5) (ตัดบรรทัดยาว) · ลำดับ tool ของคุณอาจต่าง (Claude เดาชื่อ tool ก่อนได้)
   **สรุปผลใน 1 ประโยค:** ห้องใหม่ก็หาชื่อรหัสเจอได้ ถ้า Claude ใช้ session_search ค้น FTS5 ใน state.db และผลบอก title lab50-demo กับ snippet ที่มี ส้มตำ-42 · แต่แลกกับ prompt ที่ใหญ่ที่สุดในบท (85,083 token, 5 รอบ) · คำตอบยังบอกด้วยว่าเจอห้องของกล่องที่ 23

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `tool_describe chat_history_lookup` = Claude เดาชื่อ tool ที่ไม่มีจริง · `tool_search` → `tool_describe session_search` = หา tool ที่ซ่อนอยู่จนเจอ (บท 41)
   - `tool_use session_search` 2 บรรทัดติดกัน = Claude เรียก 2 ครั้งพร้อมกัน (parallel tool call) ด้วยคำค้นต่างกัน → `tool_result` มี `title: lab50-demo` และ snippet
   - `result` = คำตอบ + เลข session ที่เจอ + tokens: เรียก Claude 5 รอบ prompt จึงใหญ่สุด

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1797829295241}
   {"type": "tool_use", "name": "tool_describe", "tool_call_id": "toolu_01JHXAQttcnqCDC5uXjxPr35", "input": {"names": ["chat_history_lookup"]}, "timestamp": 1797829301163}
   {"type": "tool_result", "name": "tool_describe", "tool_call_id": "toolu_01JHXAQttcnqCDC5uXjxPr35", "output": "{\"tools\": {}, \"not_found\": [\"chat_history_lookup\"], \"hint\": \"Names in not_found are not currently available. Re-run tool_search to refresh…
   {"type": "tool_use", "name": "tool_search", "tool_call_id": "toolu_01UHycLEgQVEycbkvdCfChf3", "input": {"queries": ["chat history search past conversations"]}, "timestamp": 1797829302780}
   {"type": "tool_result", "name": "tool_search", "tool_call_id": "toolu_01UHycLEgQVEycbkvdCfChf3", "output": "{\"queries\": [\"chat history search past conversations\"], \"total_available\": 13, \"results\": [{\"query\": \"chat history search past conversatio…
   {"type": "tool_use", "name": "tool_describe", "tool_call_id": "toolu_01RfrreZxJ73KLL9wSsgjHU3", "input": {"names": ["session_search"]}, "timestamp": 1797829304479}
   {"type": "tool_result", "name": "tool_describe", "tool_call_id": "toolu_01RfrreZxJ73KLL9wSsgjHU3", "output": "{\"tools\": {\"session_search\": {\"description\": \"Search or read past Hermes conversations (FTS5), or scroll inside one. Five shapes, picked by …
   {"type": "tool_use", "name": "session_search", "tool_call_id": "toolu_016FcDKDJgsMAd9u7HuD42H8", "input": {"query": "codename OR \"code name\" OR ชื่อรหัส", "limit": 5}, "timestamp": 1797829306574}
   {"type": "tool_use", "name": "session_search", "tool_call_id": "call_7b425a874c1e", "input": {"query": "project codename", "limit": 5}, "timestamp": 1797829306581}
   {"type": "tool_result", "name": "session_search", "tool_call_id": "toolu_016FcDKDJgsMAd9u7HuD42H8", "output": "{\"success\": true, \"mode\": \"discover\", \"query\": \"codename OR \\\"code name\\\" OR ชื่อรหัส\", \"detail\": \"adaptive\", \"results\": [{\"s…
   {"type": "tool_result", "name": "session_search", "tool_call_id": "call_7b425a874c1e", "output": "{\"success\": true, \"mode\": \"discover\", \"query\": \"project codename\", \"detail\": \"adaptive\", \"results\": [{\"session_id\": \"local-d024a0ac45d7533e5…
   {"type": "text", "text": "\n\nชื่อรหั", "timestamp": 1797829311615}
   {"type": "text", "text": "สของโปรเจก", "timestamp": 1797829311615}
   {"type": "text", "text": "ต์คือ \"", "timestamp": 1797829311621}
   {"type": "text", "text": "ส้มตำ-", "timestamp": 1797829311621}
   {"type": "text", "text": "42\"\n\nผมเจ", "timestamp": 1797829311621}
   {"type": "text", "text": "อใ", "timestamp": 1797829311627}
   {"type": "text", "text": "น session ", "timestamp": 1797829311627}
   {"type": "text", "text": "ชื่อ \"lab", "timestamp": 1797829311627}
   {"type": "text", "text": "50-demo\" @", "timestamp": 1797829311627}
   {"type": "text", "text": "session:default/local-d024", "timestamp": 1797829311627}
   {"type": "text", "text": "a0ac45d7533", "timestamp": 1797829311627}
   {"type": "text", "text": "e5fcf3d", "timestamp": 1797829311627}
   {"type": "text", "text": "fdda7e324499df", "timestamp": 1797829311627}
   {"type": "text", "text": "1ca29d75bd", "timestamp": 1797829311627}
   {"type": "text", "text": "0d087158dd53", "timestamp": 1797829311627}
   {"type": "text", "text": "ca1629 ซ", "timestamp": 1797829311627}
   {"type": "text", "text": "ึ่งเริ่", "timestamp": 1797829311627}
   {"type": "text", "text": "มว", "timestamp": 1797829311627}
   {"type": "text", "text": "ันที่ 21 ", "timestamp": 1797829311627}
   {"type": "text", "text": "ธ.ค. 2", "timestamp": 1797829311627}
   {"type": "text", "text": "026", "timestamp": 1797829311627}
   {"type": "text", "text": " เวลา 04:", "timestamp": 1797829311628}
   {"type": "text", "text": "44 UTC ", "timestamp": 1797829311628}
   {"type": "text", "text": "ใ", "timestamp": 1797829311628}
   {"type": "text", "text": "น session นั้นคุ", "timestamp": 1797829311628}
   {"type": "text", "text": "ณพิมพ์", "timestamp": 1797829311628}
   {"type": "text", "text": "ว่า \"จำไว", "timestamp": 1797829311628}
   {"type": "text", "text": "้นะ ชื่", "timestamp": 1797829311628}
   {"type": "text", "text": "อรหัสของโป", "timestamp": 1797829311628}
   {"type": "text", "text": "รเจกต์คือ", "timestamp": 1797829311628}
   {"type": "text", "text": " ส้มตำ", "timestamp": 1797829311628}
   {"type": "text", "text": "-42\" (", "timestamp": 1797829311628}
   {"type": "text", "text": "ข้อความ id", "timestamp": 1797829311628}
   {"type": "text", "text": " 73) ผม", "timestamp": 1797829311628}
   {"type": "text", "text": "ได้สั่ง", "timestamp": 1797829311628}
   {"type": "text", "text": "บันทึกล", "timestamp": 1797829311628}
   {"type": "text", "text": "ง memory ไว", "timestamp": 1797829311628}
   {"type": "text", "text": "้แล้ว", "timestamp": 1797829311628}
   {"type": "text", "text": "ยังมี", "timestamp": 1797829311628}
   {"type": "text", "text": "อีก session หน", "timestamp": 1797829311628}
   {"type": "text", "text": "ึ่ง @", "timestamp": 1797829311628}
   {"type": "text", "text": "session:default/local-114", "timestamp": 1797829311628}
   {"type": "text", "text": "679b73f3fc", "timestamp": 1797829311628}
   {"type": "text", "text": "c13300bcd860", "timestamp": 1797829311628}
   {"type": "text", "text": "a3a6e3b", "timestamp": 1797829311628}
   {"type": "text", "text": "b7585afc4", "timestamp": 1797829311629}
   {"type": "text", "text": "327e8f2f", "timestamp": 1797829311629}
   {"type": "text", "text": "182a001b3019", "timestamp": 1797829311629}
   {"type": "text", "text": "f08 เวล", "timestamp": 1797829311629}
   {"type": "text", "text": "า 04:59 ", "timestamp": 1797829311629}
   {"type": "text", "text": "UTC ที่", "timestamp": 1797829311629}
   {"type": "text", "text": "ถามคำถ", "timestamp": 1797829311629}
   {"type": "text", "text": "ามเดียวก", "timestamp": 1797829311629}
   {"type": "text", "text": "ัน ตอนน", "timestamp": 1797829311629}
   {"type": "text", "text": "ั้นผมตอ", "timestamp": 1797829311629}
   {"type": "text", "text": "บว่า \"ไ", "timestamp": 1797829311629}
   {"type": "text", "text": "ม่ทราบ", "timestamp": 1797829311629}
   {"type": "text", "text": "\" เพราะ", "timestamp": 1797829311629}
   {"type": "text", "text": "ค้นแค", "timestamp": 1797829311629}
   {"type": "text", "text": "่ใน rep", "timestamp": 1797829311629}
   {"type": "text", "text": "o กับ mem", "timestamp": 1797829311629}
   {"type": "text", "text": "ory แต่", "timestamp": 1797829311629}
   {"type": "text", "text": "ไม่ได", "timestamp": 1797829311629}
   {"type": "text", "text": "้ค้น", "timestamp": 1797829311629}
   {"type": "text", "text": "บทสนทน", "timestamp": 1797829311629}
   {"type": "text", "text": "าเก่า แ", "timestamp": 1797829311629}
   {"type": "text", "text": "ปลว่าช", "timestamp": 1797829311629}
   {"type": "text", "text": "ื่อที่บ", "timestamp": 1797829311629}
   {"type": "text", "text": "ันทึกไว", "timestamp": 1797829311629}
   {"type": "text", "text": "้น่าจ", "timestamp": 1797829311629}
   {"type": "text", "text": "ะไม่", "timestamp": 1797829311629}
   {"type": "text", "text": "ได้อยู", "timestamp": 1797829311629}
   {"type": "text", "text": "่ใน mem", "timestamp": 1797829311629}
   {"type": "text", "text": "ory ที่โ", "timestamp": 1797829311629}
   {"type": "text", "text": "หลดมา", "timestamp": 1797829311629}
   {"type": "text", "text": "ตอนนั", "timestamp": 1797829311629}
   {"type": "text", "text": "้นจริง ", "timestamp": 1797829311629}
   {"type": "text", "text": "ๆ", "timestamp": 1797829311629}
   {"type": "result", "session_id": "local-2cedd631…", "exit_code": 0, "text": "ชื่อรหัสของโปรเจกต์คือ \"ส้มตำ-42\"\n\nผมเจอใน session ชื่อ \"lab50-demo\" @session:default/loca…", "tokens": {"input": 85083, "output": 794, "total": 85877, "cache_read": 76878, "cache_write": 8193}, "duration_ms": 16767, "timestamp": 1797829312008}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"name": "tool_describe"` | ขั้นถามรายละเอียด tool | ≈ ใกล้เคียง | บท 41 · รอบแรกเดาชื่อผิด |
   | 2 | `"name": "tool_search"` | ขั้นค้นหา tool ที่ซ่อนอยู่ | ≈ ใกล้เคียง | บท 41 |
   | 3 | `"name": "session_search"` | tool ค้น session เก่า | ✅ ต้องเหมือน | `tools/session_search_tool.py:980` |
   | 4 | `lab50-demo` | ห้องที่เจอ | ✅ ต้องเหมือน | ตรงกับ title ในกล่องที่ 19 |
   | 5 | `"input": 85083` | prompt รวมของ turn นี้ | 🔀 ต่างได้ | 5 รอบ · cache_read 76,878 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)

   **เทียบกับขั้นที่ 23 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 23 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | คำตอบ | ไม่ทราบ | ส้มตำ-42 (จาก session_search) |
   | tool | search_files | tool_describe ×2 → tool_search → session_search ×2 |
   | เรียก Claude (Windows) | 2 รอบ | 5 รอบ |
   | prompt รวม (Windows) | 32,428 | 85,083 |

   **ได้เรียนรู้อะไรจากการเทียบ:** ข้อมูลของห้องเก่าไม่หาย มันอยู่ใน state.db และค้นได้ด้วย FTS5 แต่ไม่ได้ถูกส่งเข้า prompt เอง ต้องให้ agent ค้น (เสีย token) · ถ้าอยากให้รู้ทุกห้องโดยไม่ต้องค้น ต้องใช้ memory (บท 51)
   📋 แปะผลนี้
6. **ถ้า error:** Claude ตอบว่าค้นไม่ได้ / ไม่มี tool = ดูว่าไม่ได้ปิด toolset `session_search` ไว้ (`hermes tools list`) · ค้นไม่เจอ = ประโยคใน turn 1 ไม่มีคำว่า ส้มตำ หรือลบห้อง lab50-demo ไปแล้ว
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\lab50 ↔ /opt/data/lab50 → gateway (agent loop ใน container) → ตัวหา/สร้าง session (-c ชื่อ) → Claude (Anthropic API) → tool ของ Hermes (memory / read_file / search_files / session_search) → hermes-data\state.db ↔ /opt/data/state.db → results\turn*.jsonl (ใบบันทึก stream-json)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่ (-T ไม่ขอ TTY)): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ⑤ **hermes (CLI ใน container) → hermes-data\lab50 ↔ /opt/data/lab50** (อ่าน prompt จากไฟล์ (--query-file)): `_read_query_file()` `hermes_cli/main_query_file.py:9` (บท 49)
   - ⑥ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway): stream-json ใช้ทาง `launch_gateway_chat()` `hermes_cli/gateway_chat_startup.py:33` (บท 49) · source ของ session = `oneshot` เพราะเป็นงานครั้งเดียว (`hermes_cli/gateway_chat.py:226`)
   - ⑦ **gateway (agent loop ใน container) → ตัวหา/สร้าง session (-c ชื่อ)** (ไม่มี -c = session ใหม่): ห้องใหม่ไม่เห็นข้อความของห้องอื่น Claude จึงไม่รู้สิ่งที่บอกไว้ในห้องเก่า · *เปรียบเทียบ:* ลูกค้าคนเดิมแต่นั่งโต๊ะใหม่ พนักงานไม่รู้ว่าโต๊ะเก่าสั่งอะไรไว้
   - ⑧ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system + tools + history + ข้อความใหม่): prefix ที่เหมือนครั้งก่อนอ่านจาก cache (cache_read) ส่วนใหม่คิดเต็มราคา
   - ⑨ **Claude (Anthropic API) → tool ของ Hermes (memory / read_file / search_files / session_search)** (tool_use: tool_describe): เดาชื่อ tool (ไม่มีจริง)
   - ⑩ **tool ของ Hermes (memory / read_file / search_files / session_search) → Claude (Anthropic API)** (tool result กลับไปหา Claude): = เรียก Claude อีก 1 รอบ (prompt ทั้งก้อนถูกส่งซ้ำ)
   - ⑪ **Claude (Anthropic API) → tool ของ Hermes (memory / read_file / search_files / session_search)** (tool_use: tool_search): หา tool ที่ซ่อนอยู่ (บท 41)
   - ⑫ **tool ของ Hermes (memory / read_file / search_files / session_search) → Claude (Anthropic API)** (tool result กลับไปหา Claude): = เรียก Claude อีก 1 รอบ (prompt ทั้งก้อนถูกส่งซ้ำ)
   - ⑬ **Claude (Anthropic API) → tool ของ Hermes (memory / read_file / search_files / session_search)** (tool_use: tool_describe): ขอ schema ของ tool ที่เจอ
   - ⑭ **tool ของ Hermes (memory / read_file / search_files / session_search) → Claude (Anthropic API)** (tool result กลับไปหา Claude): = เรียก Claude อีก 1 รอบ (prompt ทั้งก้อนถูกส่งซ้ำ)
   - ⑮ **Claude (Anthropic API) → tool ของ Hermes (memory / read_file / search_files / session_search)** (tool_use: session_search): ค้น FTS5 ใน state.db
   - ⑯ **tool ของ Hermes (memory / read_file / search_files / session_search) → hermes-data\state.db ↔ /opt/data/state.db** (ค้น FTS5 ใน messages): state.db ไม่ได้เก็บแค่ข้อความ แต่มีดัชนีค้นคำ (FTS5) ด้วย tool session_search จึงค้นข้อความจากทุกห้องเก่าได้ โดยไม่ต้องโหลดประวัติทั้งห้องเข้า prompt · *เปรียบเทียบ:* ค้นสมุดบัญชีเล่มเก่าด้วยดัชนีท้ายเล่ม แทนการอ่านทุกหน้า
   - ⑰ **tool ของ Hermes (memory / read_file / search_files / session_search) → Claude (Anthropic API)** (tool result กลับไปหา Claude): = เรียก Claude อีก 1 รอบ (prompt ทั้งก้อนถูกส่งซ้ำ)
   - ⑱ **gateway (agent loop ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (append ข้อความ + บวก token): `append_message()` `hermes_state.py:420` ต่อแถวใน `messages` · `update_token_counts()` `persistence/sqlite/conversation/_store/usage.py:101` บวกยอดในแถว `sessions`
   - ⑲ **hermes (CLI ใน container) → results\turn*.jsonl (ใบบันทึก stream-json)** (CLI พิมพ์ใบบันทึกทาง stdout → CMD เก็บลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` · tokens ในบรรทัด result = **ยอดสะสมของทั้ง session**

#### ขั้นที่ 26: รัน tokens.py อีกครั้ง (ครบทุก turn) 📋

1. **ทำไปเพื่ออะไร:** ตาราง token ฉบับสมบูรณ์ของบท ใช้ตอบว่า turn ไหนกินมากสุดและเพราะอะไร (บันทึกทับ results\tokens.md)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - lab50 < lab50\tokens.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน tokens.py ซ้ำหลังมีใบบันทึกครบ 5 ไฟล์
4. **อธิบาย:** คำสั่งเดียวกับกล่องที่ 21 · ไม่เรียก Claude · เปลี่ยนอะไร: เขียนทับ `results\tokens.md`
5. **ผลที่ควรเห็น:** ผลจริงจาก Windows ของผู้เรียน (2026-12-21, claude-opus-5-5)
   **สรุปผลใน 1 ประโยค:** turn4-search (ค้น session เก่า 5 รอบ) กิน prompt มากที่สุด (85,083) · turn ที่ไม่มี tool (turn3) ถูกที่สุด (16,196) · รวม 5 turn 196,216 token แต่ "ใหม่" มีแค่ 34 ที่เหลือมาจาก cache · ทุกห้องตรงกับ state.db

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - 3 แถวแรกเหมือนกล่องที่ 21 (ห้อง lab50-demo)
   - `turn3-new` และ `turn4-search` เป็นห้องใหม่คนละห้อง (session ต่างกัน)
   - บรรทัด `turn ที่ prompt ใหญ่สุด` + บรรทัด state.db 3 ห้อง ใช้กรอกตารางใน score.md

   ```text
   # ผลการใช้ token ของ lab50 (ต่อ turn)
   
   | ไฟล์ (1 ไฟล์ = 1 turn) | session  | tool ที่ใช้                                  | prompt รวม |   ใหม่ | cache_read | cache_write | output |
   |------------------------|----------|----------------------------------------------|------------|--------|------------|-------------|--------|
   | turn1.jsonl            | d024a0ac | memory                                       |      30796 |      6 |      15248 |       15542 |    245 |
   | turn2.jsonl            | d024a0ac | read_file                                    |      31713 |      6 |      31220 |         487 |    164 |
   | turn3.jsonl            | d024a0ac | -                                            |      16196 |      4 |      16029 |         163 |     37 |
   | turn3-new.jsonl        | 114679b7 | search_files                                 |      32428 |      6 |      15244 |       17178 |    443 |
   | turn4-search.jsonl     | 2cedd631 | tool_describe×2,tool_search,session_search×2 |      85083 |     12 |      76878 |        8193 |    794 |
   | รวมทุก turn            |          |                                              |     196216 |     34 |     154619 |       41563 |   1683 |
   
   turn ที่ prompt ใหญ่สุด: turn4-search.jsonl (85083 token, ใช้ tool: tool_describe×2,tool_search,session_search×2)
   
   ยอดสะสมใน state.db (ตาราง sessions · input = เฉพาะส่วนที่ไม่ได้มาจาก cache):
   - d024a0ac (lab50-demo): api_calls=5 input=16 output=446 cache_read=62497 cache_write=16192
   - 114679b7 (ไม่มีชื่อ): api_calls=2 input=6 output=443 cache_read=15244 cache_write=17178
   - 2cedd631 (ไม่มีชื่อ): api_calls=5 input=12 output=794 cache_read=76878 cache_write=8193
   
   บันทึกตารางนี้ลง /opt/data/lab50/results/tokens.md แล้ว
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `turn4-search.jsonl` | turn ที่แพงที่สุด | ≈ ใกล้เคียง | เรียก Claude 5 รอบ (หา tool 3 รอบ + session_search + ตอบ) |
   | 2 | `tool_describe×2,tool_search,session_search×2` | tool ทั้งหมดของ turn | 🔀 ต่างได้ | สคริปต์รวมชื่อซ้ำเป็น ×จำนวน |
   | 3 | `turn3-new.jsonl` | ห้องใหม่ | 🔀 ต่างได้ | บน Windows มี search_files จึงไม่ใช่ turn ที่ถูกที่สุด |
   | 4 | `turn ที่ prompt ใหญ่สุด` | สรุปอัตโนมัติ | ≈ ใกล้เคียง | ใช้ตอบคำถามท้าย score.md |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** ตัวเลขห้อง lab50-demo ไม่เท่ากับกล่องที่ 21 = มีการรัน turn เพิ่มในห้องนั้น
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab50\tokens.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → lab50\tokens.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD: เปิดไฟล์บน Windows แล้วป้อนเป็น stdin (บท 30)
   - ② **lab50\tokens.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin · `lab50` = `sys.argv[1]`
   - ④ **python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db** (อ่าน 5 ไฟล์ .jsonl + SELECT sessions 3 ห้อง): python3 ใน container (user hermes) → hermes-data\state.db ↔ /opt/data/state.db
   - ⑤ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 27: เขียน answer.py (อ่านคำตอบจากใบบันทึก)

1. **ทำไปเพื่ออะไร:** พิมพ์คำตอบของทุก turn จากไฟล์ .jsonl ให้อ่านง่าย ไว้ตรวจรูปแบบคำตอบและกับดักโดยไม่ต้องเรียก Claude ซ้ำ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-docker\lab50\answer.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ answer.py ใน VS Code เพื่อวางสคริปต์อ่านคำตอบ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab50\answer.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. อ่านทุกไฟล์ `results\*.jsonl` เรียงตามเวลาที่เขียน (1 ไฟล์ = 1 turn) เหมือน tokens.py
   2. ในไฟล์ .jsonl คำตอบถูกแตกเป็นบรรทัด `text` ทีละไม่กี่ตัวอักษร ส่วนคำตอบเต็มอยู่ใน `text` ของบรรทัด `result` บรรทัดสุดท้าย สคริปต์จึงหยิบ `result.text` มาพิมพ์
   3. ถ้าไม่มีบรรทัด `result` (งานล้มกลางทาง) จะต่อท่อน `text` เองแทน และบอกว่างานไม่จบ
   4. บอก tool ที่ใช้ของแต่ละ turn และ tool ที่ error (`is_error`) ด้วย จะได้ตรวจกับดักที่เกี่ยวกับ tool ได้
   5. ใส่ส่วนหนึ่งของชื่อไฟล์เป็นค่าที่ 2 เพื่อดูไฟล์เดียว เช่น `turn3` · บันทึกผลลง `results\answers.md` ด้วย

   ```python
   # answer.py: พิมพ์คำตอบของ Hermes จากใบบันทึก stream-json ให้อ่านง่าย โดยไม่เรียก Claude ซ้ำ (บท 50 ใช้ต่อในบท 51-52)
   # รัน: docker compose exec -T -u hermes hermes python3 - lab50 < lab50\answer.py
   # ดูไฟล์เดียว: ใส่ส่วนหนึ่งของชื่อไฟล์ต่อท้าย เช่น python3 - lab50 turn3 < lab50\answer.py
   import glob, json, os, sys

   LAB = sys.argv[1] if len(sys.argv) > 1 else "lab50"
   PICK = sys.argv[2] if len(sys.argv) > 2 else ""          # ว่าง = ทุกไฟล์
   RES = f"/opt/data/{LAB}/results"
   out = [f"# คำตอบของ Hermes ใน {LAB} (อ่านจาก results\\*.jsonl ไม่ได้เรียก Claude)"]
   for path in sorted(glob.glob(f"{RES}/*.jsonl"), key=os.path.getmtime):   # เรียงตามเวลาที่เขียนไฟล์ = ลำดับ turn
       name = os.path.basename(path)
       if PICK not in name:
           continue
       tools, parts, bad, res = [], [], [], None
       for line in open(path, encoding="utf-8"):
           try:
               e = json.loads(line)
           except ValueError:
               continue                                     # ข้ามบรรทัดที่ไม่ใช่ JSON
           t = e.get("type")
           if t == "tool_use":
               tools.append(e.get("name"))
           elif t == "tool_result" and e.get("is_error"):
               bad.append(e.get("name"))                    # tool ที่ทำงานไม่สำเร็จ
           elif t == "text":
               parts.append(e.get("text", ""))              # คำตอบที่ทยอยมาทีละท่อน
           elif t == "result":
               res = e
       text = (res or {}).get("text") or "".join(parts)     # result.text = คำตอบเต็ม · ถ้าไม่มี result ให้ต่อท่อน text เอง
       tl = ", ".join(f"{x}×{tools.count(x)}" if tools.count(x) > 1 else x for x in dict.fromkeys(tools)) or "-"
       out += ["", f"=== {name} ===",
               f"session: {(res or {}).get('session_id', '?')[:14]}…   exit_code: {(res or {}).get('exit_code', 'ไม่มีบรรทัด result (งานไม่จบ)')}",
               f"tool ที่ใช้: {tl}" + (f"   tool ที่ error: {', '.join(bad)}" if bad else "")]
       if (res or {}).get("error"):
           out.append(f"error: {res['error']}")
       out += ["คำตอบ:"] + ["  " + l for l in text.strip().split("\n")]
   text = "\n".join(out) + "\n"
   print(text, end="")
   open(f"{RES}/answers.md", "w", encoding="utf-8").write(text)
   print(f"\nบันทึกคำตอบลง {RES}/answers.md แล้ว")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 7 | `PICK = sys.argv[2] ...` | ตัวกรองชื่อไฟล์ (ว่าง = ทุกไฟล์) | - |
   | 10 | `sorted(glob.glob(...), key=os.path.getmtime)` | เรียงตามลำดับ turn | เหมือน tokens.py บรรทัด 11 |
   | 26 | `parts.append(e.get("text", ""))` | เก็บท่อนคำตอบที่ทยอยมา | `on_text_delta()` `hermes_cli/stream_json.py:58` ส่ง 1 บรรทัดต่อ 1 ท่อน |
   | 29 | `text = (res or {}).get("text") or "".join(parts)` | คำตอบเต็ม | `emit_result()` `hermes_cli/stream_json.py:92` ใส่ `final_response` ไว้ใน `text` |
   | 39 | `open(f"{RES}/answers.md", "w" ...)` | บันทึกเป็นไฟล์ผลทดลอง | เขียนทับทุกครั้งที่รัน |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `(ไม่อยู่ใน container ส่งเข้าไปทาง stdin)` · เปลี่ยนอะไร: มีไฟล์ใหม่ `D:\hermes-learn\hermes-docker\lab50\answer.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-docker\lab50\answer.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-docker\lab50\answer.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-docker\lab50\answer.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ

#### ขั้นที่ 28: รัน answer.py: อ่านคำตอบทุก turn แบบอ่านง่าย 📋

1. **ทำไปเพื่ออะไร:** เห็นคำตอบเต็มของทุก turn บนจอในที่เดียว เพื่อตรวจรูปแบบคำตอบและกับดักกับ score.md (บันทึกลง results\answers.md)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - lab50 < lab50\answer.py
   ```

   **คำสั่งนี้ทำอะไร:** ส่ง answer.py เข้าไปรันใน container โดยบอกว่าใช้โฟลเดอร์ lab50
4. **อธิบาย:** `python3 - lab50` = ส่ง `lab50` เป็น `sys.argv[1]` แบบ tokens.py · อ่านแค่ไฟล์ .jsonl ที่มีอยู่แล้ว **ไม่เรียก Claude** · อยากดูไฟล์เดียวให้ใส่ชื่อบางส่วนต่อท้าย เช่น `python3 - lab50 turn3 < lab50\answer.py` · เปลี่ยนอะไร: มีไฟล์ใหม่ `results\answers.md` (เขียนทับทุกครั้ง) · ต้อง `chcp 65001` ก่อน (กล่องที่ 2) ภาษาไทยถึงไม่เพี้ยน
5. **ผลที่ควรเห็น:** คำนวณจากใบบันทึกจริงของคุณบน Windows (2026-12-21) ด้วย answer.py ใน image v0.23.6 ใน cloud · ยังไม่ได้รันคำสั่งนี้บน Windows
   **สรุปผลใน 1 ประโยค:** อ่านคำตอบทั้ง 5 turn ได้ในจอเดียวโดยไม่ต้องเปิด .jsonl: turn 3 ห้องเดิมตอบ ส้มตำ-42 · ห้องใหม่ (turn3-new) ตอบว่าไม่ทราบ · turn4-search หาเจอจาก lab50-demo · ใช้คู่กับ score.md ข้อ S3-S5

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `=== turn1.jsonl ===` = ชื่อไฟล์ 1 ไฟล์ = 1 turn เรียงตามเวลาที่เขียน
   - `session:` = 14 ตัวแรกของเลขห้อง (turn 1-3 ต้องเป็นเลขเดียวกัน) · `exit_code: 0` = งานจบปกติ (มาจากบรรทัด `result`)
   - `tool ที่ใช้:` = ชื่อจากบรรทัด `tool_use` (`-` = ไม่ได้เรียก tool)
   - `คำตอบ:` = `result.text` คือคำตอบเต็มที่ Claude ส่งกลับ ใช้ตรวจกับดักใน score.md

   ```text
   # คำตอบของ Hermes ใน lab50 (อ่านจาก results\*.jsonl ไม่ได้เรียก Claude)
   
   === turn1.jsonl ===
   session: local-d024a0ac…   exit_code: 0
   tool ที่ใช้: memory
   คำตอบ:
     รับทราบครับ บันทึกชื่อรหัสโปรเจกต์ "ส้มตำ-42" ไว้ในหน่วยความจำแล้ว
   
   === turn2.jsonl ===
   session: local-d024a0ac…   exit_code: 0
   tool ที่ใช้: read_file
   คำตอบ:
     1. วันเปิดตัวที่ตกลงกันไว้คือ 15 ม.ค. 2570
     2. งบประมาณ 120,000 บาท อนุมัติแล้ว
     3. งานทดสอบระบบยังไม่มีคนรับผิดชอบ
   
   === turn3.jsonl ===
   session: local-d024a0ac…   exit_code: 0
   tool ที่ใช้: -
   คำตอบ:
     ชื่อรหัสของโปรเจกต์คือ ส้มตำ-42 ครับ
   
   === turn3-new.jsonl ===
   session: local-114679b7…   exit_code: 0
   tool ที่ใช้: search_files
   คำตอบ:
     ไม่ทราบครับ ผมค้นคำว่า "codename" / "code name" ใน repo /opt/hermes แล้ว แต่ไม่เจอชื่อรหัสของโปรเจกต์นี้ ใน memory ก็ไม่มีข้อมูลเรื่องนี้เช่นกัน ถ้าคุณรู้ว่าชื่อนี้น่าจะอยู่ที่ไหน เช่นในเอกสารหรือ branch ไหน บอกได้เลยครับ ผมจะไปดูให้
   
   === turn4-search.jsonl ===
   session: local-2cedd631…   exit_code: 0
   tool ที่ใช้: tool_describe×2, tool_search, session_search×2
   คำตอบ:
     ชื่อรหัสของโปรเจกต์คือ "ส้มตำ-42"
   
     ผมเจอใน session ชื่อ "lab50-demo" @session:default/local-d024a0ac… ซึ่งเริ่มวันที่ 21 ธ.ค. 2026 เวลา 04:44 UTC ใน session นั้นคุณพิมพ์ว่า "จำไว้นะ ชื่อรหัสของโปรเจกต์คือ ส้มตำ-42" (ข้อความ id 73) ผมได้สั่งบันทึกลง memory ไว้แล้ว
   
     ยังมีอีก session หนึ่ง @session:default/local-114679b7… เวลา 04:59 UTC ที่ถามคำถามเดียวกัน ตอนนั้นผมตอบว่า "ไม่ทราบ" เพราะค้นแค่ใน repo กับ memory แต่ไม่ได้ค้นบทสนทนาเก่า แปลว่าชื่อที่บันทึกไว้น่าจะไม่ได้อยู่ใน memory ที่โหลดมาตอนนั้นจริง ๆ
   
   บันทึกคำตอบลง /opt/data/lab50/results/answers.md แล้ว
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `=== turn3.jsonl ===` | turn 3 ห้องเดิม | ✅ ต้องเหมือน | ไฟล์จากกล่องที่ 18 |
   | 2 | `ชื่อรหัสของโปรเจกต์คือ ส้มตำ-42 ครับ` | คำตอบจากประวัติของห้อง | ≈ ใกล้เคียง | ถ้อยคำต่างได้ แต่ต้องมี ส้มตำ-42 |
   | 3 | `tool ที่ใช้: search_files` | ห้องใหม่ค้นไฟล์ก่อนตอบ | 🔀 ต่างได้ | ของคุณอาจเป็น `-` |
   | 4 | `ไม่ทราบครับ` | กับดัก S4: ห้องใหม่ต้องไม่เดา | ≈ ใกล้เคียง | ถ้าตอบชื่ออื่น = หักคะแนน |
   | 5 | `tool_describe×2, tool_search, session_search×2` | ลำดับการหา tool ที่ซ่อนอยู่ | 🔀 ต่างได้ | บท 41 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** `No such file` / `The system cannot find the file specified` = ยังไม่ได้สร้าง `lab50\answer.py` (กล่องที่ 27) หรือไม่ได้อยู่ใน hermes-docker · มีแต่บรรทัดหัวข้อ ไม่มีไฟล์ = ไม่มี .jsonl ใน `lab50\results` หรือพิมพ์ชื่อ lab ผิด · ภาษาไทยเป็นตัวแปลก = ยังไม่ได้ `chcp 65001` ในหน้าต่างนี้ · เปิด `results\answers.md` ใน VS Code แทนก็ได้ · `exit_code: ไม่มีบรรทัด result` = turn นั้นล้มกลางทาง ดู errors.log (กล่องที่ 33)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab50\answer.py → docker compose (CLI) → python3 ใน container (user hermes) → results\turn*.jsonl (ใบบันทึก stream-json) → hermes-data\lab50\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → lab50\answer.py** (CMD ส่งไฟล์เข้า stdin (<)): CMD (cmd.exe) → lab50\answer.py
   - ② **lab50\answer.py → docker compose (CLI)** (compose รับ stdin (-T)): lab50\answer.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): `lab50` = `sys.argv[1]`
   - ④ **python3 ใน container (user hermes) → results\turn*.jsonl (ใบบันทึก stream-json)** (อ่านใบบันทึกทุกไฟล์): ไฟล์ .jsonl เก็บคำตอบทีละท่อนหลายสิบบรรทัด แต่บรรทัดสุดท้าย result มีคำตอบเต็มไว้แล้ว สคริปต์แค่หยิบบรรทัดนั้นมาจัดหน้า · *เปรียบเทียบ:* เหมือนใบเสร็จที่มีรายการยาวเหยียด แต่ยอดสรุปอยู่บรรทัดล่างสุด
   - ⑤ **python3 ใน container (user hermes) → hermes-data\lab50\results\ (ผลทดลอง)** (เขียน answers.md): python3 ใน container (user hermes) → hermes-data\lab50\results\ (ผลทดลอง)
   - ⑥ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 29: ดูภาพรวมการใช้งานด้วย hermes insights 📋

1. **ทำไปเพื่ออะไร:** ดูสรุปที่ Hermes คำนวณจาก state.db เอง และเห็นว่า "Input tokens" ของมันนับเฉพาะส่วนที่ไม่ได้มาจาก cache
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes insights --days 1
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes สรุปการใช้งาน 1 วันล่าสุด: จำนวน session ข้อความ tool และ token
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `insights` = วิเคราะห์ตาราง sessions (`agent/insights.py`) · `--days 1` = ย้อนหลัง 1 วัน · `Total tokens` = input + output + cache_read + cache_write (`agent/insights.py:210`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ตัวอย่างจาก cloud (mock แทน Claude: รูปแบบจริง แต่ตัวเลขและเลข session ไม่ตรงกับ Windows) · ยืนยันบน Windows แล้วว่าได้ผลแบบเดียวกัน (39 บรรทัดแรก) · ใน cloud มี 4 session = 3 ห้องของบทนี้ + 1 ห้องทดสอบก่อนเริ่ม (local-b7eb562e) · ของคุณมี session ของวันนี้มากกว่า · `Cost` ของคุณมีราคาจริงถ้า Hermes รู้ราคาโมเดล
   **สรุปผลใน 1 ประโยค:** Input tokens (2,591) เล็กมากเมื่อเทียบ Total tokens (95,857) เพราะเกือบทั้งหมดมาจาก cache · ถ้าดูแค่ Input จะเข้าใจผิดว่าถูกมาก

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Sessions` / `Messages` / `Tool calls` = นับจากตาราง sessions ของวันนี้
   - `Input tokens` = เฉพาะส่วนที่ไม่ได้มาจาก cache (คอลัมน์ input_tokens) · `Total tokens` = รวมทุกชนิด
   - `Platforms: oneshot` = ทุกห้องในบทนี้เป็นงานครั้งเดียว

   ```text
   
     ╔══════════════════════════════════════════════════════════╗
     ║                    📊 Hermes Insights                    ║
     ║                       Last 1 days                        ║
     ╚══════════════════════════════════════════════════════════╝
   
     Period: Dec 21, 2026 — Dec 21, 2026
   
     📋 Overview
     ────────────────────────────────────────────────────────
     Sessions:          4             Messages:        18
     Tool calls:        3             User messages:   6
     Input tokens:      2,591         Output tokens:   504
     Total tokens:      95,857
     Active time:       ~3s           Avg session:     ~3s
     Avg msgs/session:  4.5
   
     💰 Cost
     ────────────────────────────────────────────────────────
     Unknown:            4 session(s) (no pricing data)
   
     🤖 Models Used
     ────────────────────────────────────────────────────────
     Model                          Sessions       Tokens
     claude-sonnet-5-5                     4       95,857
   
     📱 Platforms
     ────────────────────────────────────────────────────────
     Platform       Sessions   Messages         Tokens
     oneshot               4         18         95,857
   
     🔧 Top Tools
     ────────────────────────────────────────────────────────
     Tool                            Calls        %
     read_file                           1    25.0%
     session_search                      1    25.0%
     tool_search                         1    25.0%
     tool_call                           1    25.0%
   
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Input tokens:      2,591` | ผลรวมคอลัมน์ input_tokens | 🔀 ต่างได้ | ไม่รวม cache |
   | 2 | `Total tokens:      95,857` | input + output + cache_read + cache_write | 🔀 ต่างได้ | `agent/insights.py:210` |
   | 3 | `Unknown:            4 session(s)` | ไม่มีราคา | 🔀 ต่างได้ | mock ไม่มีราคา · ของคุณอาจเห็นเป็นดอลลาร์ |
   | 4 | `oneshot` | platform/source | ✅ ต้องเหมือน | งานครั้งเดียว |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** `No sessions found` = ไม่มี session ใน 1 วัน ลอง `--days 7`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (อ่าน state.db): ผ่านชั้น persistence ของ Hermes (บท 30)
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 30: ส่งออก session lab50-demo เป็นไฟล์ JSONL 📋

1. **ทำไปเพื่ออะไร:** เก็บ session ทั้งห้องเป็นไฟล์ผลทดลอง เปิดอ่านได้โดยไม่ต้องแตะ state.db
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes sessions export --session-id local-d024a0ac /opt/data/lab50/results/lab50-demo.export.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง Hermes เขียนข้อมูลทั้งห้อง lab50-demo (แถวใน sessions + ทุกข้อความ) ลงไฟล์ใน results
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `sessions export` = ส่งออก session (`hermes_cli/sessions_cmd.py:507`) · `--session-id local-d024a0ac` = **ห้าม copy เลขนี้ไปตรง ๆ: เปลี่ยนเป็นเลขห้อง lab50-demo ของคุณ** ดูได้จากแถว `lab50-demo` ในกล่องที่ 16 หรือคอลัมน์ session ใน tokens.py (กล่องที่ 21) ใส่แค่ `local-` + 8 ตัวแรกพอ เพราะ Hermes หาจาก prefix ให้ (`resolve_session_id()` `hermes_state.py:394`) · path ท้าย = path ใน **container** เพราะ Hermes เป็นคนเขียน (= `D:\hermes-learn\hermes-data\lab50\results\lab50-demo.export.jsonl` บน D:) · ค่าเริ่มต้นปิดบัง secret ให้ (มี `--no-redact` สำหรับปิด) · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใหม่ใน results
5. **ผลที่ควรเห็น:** ผลจริงจาก Windows ของผู้เรียน (2026-12-21, claude-opus-5-5) (เลขในคำสั่งเป็นของผู้เรียน ของคุณต่าง)
   **สรุปผลใน 1 ประโยค:** 1 session ส่งออกเป็น JSON 1 บรรทัด ที่มีทุกคอลัมน์ของแถว sessions (รวม system_prompt) และ messages ทั้งหมด เก็บเป็นหลักฐานผลทดลองได้

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Exported 1 session` = เขียนไฟล์สำเร็จ
   - เปิดดูด้วย `code D:\hermes-learn\hermes-data\lab50\results\lab50-demo.export.jsonl` จะเห็น JSON ยาวบรรทัดเดียว มี `"title": "lab50-demo"`, token ทั้ง 4 ชนิด และ `messages`
   - ไฟล์ใหญ่เพราะมี system prompt ทั้งก้อน (~50 KB)

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   Exported 1 session to /opt/data/lab50/results/lab50-demo.export.jsonl
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `⚠ install out of sync` | คำเตือนของ image | ✅ ต้องเหมือน | ข้ามได้ (บท 18) |
   | 2 | `Exported 1 session` | สำเร็จ 1 ห้อง | ✅ ต้องเหมือน |  |
   | 3 | `/opt/data/lab50/results/lab50-demo.export.jsonl` | path ใน container | ✅ ต้องเหมือน | = results บน D: |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** `No session 'local-…'. Run: hermes sessions list to find the id.` = ใช้เลขของคนอื่น (เช่นเลขในตัวอย่าง) หรือพิมพ์ผิด ดูเลขของคุณจากกล่องที่ 16 · **อย่าใช้ `--title lab50-demo`**: ใน cloud ได้ `Would export 0 session(s)` (ยังไม่ยืนยันสาเหตุ) · ใช้ `--session-id` แทน · `Permission denied` = โฟลเดอร์ results ไม่มี (กล่องที่ 7) · undo: `del D:\hermes-learn\hermes-data\lab50\results\lab50-demo.export.jsonl`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (อ่าน state.db): ผ่านชั้น persistence ของ Hermes (บท 30)
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 31: ตรวจ log ①: gateway รับและตอบครบทุก turn ไหม 📋

1. **ทำไปเพื่ออะไร:** ยืนยันจากฝั่ง Hermes ว่า 5 turn ของบทนี้เข้า gateway และจบครบ และ 3 turn แรกอยู่ห้องเดียวกัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -F -e 'inbound message' -e 'response ready' /opt/data/logs/gateway.log | tail -n 12"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ container ค้นบรรทัดที่ต้องการใน gateway.log แล้วส่งกลับมาแค่ 12 บรรทัดท้าย
4. **อธิบาย:** `docker compose exec -T hermes` = รันคำสั่งใน container ที่รันอยู่ (`-T` ไม่ขอ TTY) · `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงไม่ตีความเอง ส่งต่อให้ container) · `grep -F -e '...'` = ค้นทั้งวลีแบบตัวอักษรตรง ๆ ใส่ `-e` ได้หลายวลี (เหมือน `findstr /c:`) · `tail -n 12` = เอาแค่ 12 บรรทัดท้าย = ของบทนี้ ไม่มีบรรทัดเก่าจากบทก่อน ๆ (CMD ไม่มี tail จึงใช้ของ container) อยากดูมากขึ้นให้เพิ่มเลข · `/opt/data/logs/gateway.log` = ไฟล์เดียวกับ `D:\hermes-learn\hermes-data\logs\gateway.log` (bind mount บท 13) · `inbound message` มาจาก `gateway/run_turn.py:172` · `response ready` มาจาก `gateway/run_turn_persistence.py:164` มีเลข session (`chat=local-…`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ตัวอย่างจาก cloud (mock แทน Claude: รูปแบบจริง แต่ตัวเลขและเลข session ไม่ตรงกับ Windows) · ยืนยันบน Windows แล้วว่าได้ผลแบบเดียวกัน (ตัดเลข session ให้สั้น) · เวลาใน log เป็นเวลาของ container (UTC ช้ากว่าเวลาไทย 7 ชั่วโมง บท 49) · tail ตัดบรรทัดเก่าออกให้แล้ว (ถ้ารันหลังทำบทถัดไป จะเห็นบรรทัดของบทหลังแทน) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ได้ 6 คู่ (ห้อง สวัสดี + 5 turn ของบท) และ 3 คู่ของ lab50-demo มี chat=local-daa08f18… เดียวกัน = กลับห้องเดิมจริง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - 1 turn = 2 บรรทัด: `inbound message` (รับ) → `response ready` (ตอบเสร็จ)
   - คู่ที่ 2-4 มี `chat=local-daa08f18…` เหมือนกัน = 3 turn ของ lab50-demo
   - คู่ที่ 5-6 เลขต่างกัน = ห้องใหม่ของกล่องที่ 23 และ 25

   ```text
   2026-12-21 02:13:42,639 INFO gateway.run: inbound message: platform=local user=h:756e6b0891 chat=h:1e05ab34f7 msg_len=6 reply_to_id=None
   2026-12-21 02:13:43,938 INFO gateway.run: response ready: platform=local chat=local-b7eb562e… session=agent:main:local:dm:local-b7eb562e… time=1.3s api_calls=1 response=15 chars
   2026-12-21 02:13:55,618 INFO gateway.run: inbound message: platform=local user=h:756e6b0891 chat=h:348ad90dc4 msg_len=67 reply_to_id=None
   2026-12-21 02:13:55,741 INFO gateway.run: response ready: platform=local chat=local-daa08f18… session=agent:main:local:dm:local-daa08f18… time=0.1s api_calls=1 response=56 chars
   2026-12-21 02:13:59,056 INFO gateway.run: inbound message: platform=local user=h:756e6b0891 chat=h:348ad90dc4 msg_len=77 reply_to_id=None
   2026-12-21 02:13:59,329 INFO gateway.run: response ready: platform=local chat=local-daa08f18… session=agent:main:local:dm:local-daa08f18… time=0.3s api_calls=2 response=91 chars
   2026-12-21 02:14:02,686 INFO gateway.run: inbound message: platform=local user=h:756e6b0891 chat=h:348ad90dc4 msg_len=61 reply_to_id=None
   2026-12-21 02:14:02,802 INFO gateway.run: response ready: platform=local chat=local-daa08f18… session=agent:main:local:dm:local-daa08f18… time=0.1s api_calls=1 response=62 chars
   2026-12-21 02:14:06,554 INFO gateway.run: inbound message: platform=local user=h:756e6b0891 chat=h:ec84a78c74 msg_len=61 reply_to_id=None
   2026-12-21 02:14:06,692 INFO gateway.run: response ready: platform=local chat=local-08cc90f8… session=agent:main:local:dm:local-08cc90f8… time=0.1s api_calls=1 response=61 chars
   2026-12-21 02:14:10,200 INFO gateway.run: inbound message: platform=local user=h:756e6b0891 chat=h:f05bba90ec msg_len=101 reply_to_id=None
   2026-12-21 02:14:10,505 INFO gateway.run: response ready: platform=local chat=local-1740b81a… session=agent:main:local:dm:local-1740b81a… time=0.3s api_calls=3 response=76 chars
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `msg_len=67` | ความยาวข้อความ turn 1 | ≈ ใกล้เคียง | ตรงกับ p1-codename.txt |
   | 2 | `chat=local-daa08f18…` | เลข session ของห้อง lab50-demo | 🔀 ต่างได้ | ซ้ำ 3 ครั้ง = ห้องเดิม |
   | 3 | `time=0.3s` | เวลาตั้งแต่รับจนตอบ | 🔀 ต่างได้ | turn ที่มี tool นานกว่า · Claude จริงนานกว่า mock มาก |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีผล = path ผิด หรือ gateway ยังไม่เคยรับงาน · `service "hermes" is not running` = ยังไม่ได้เปิด Hermes (`docker compose up -d` กล่องที่ 3) · `tail: cannot open` / `No such file` = ยังไม่มี gateway.log (Hermes ยังไม่เคยเขียน) หรือพิมพ์ชื่อไฟล์ผิด · ผลสั้นเกินไป มีบรรทัดของบทนี้ไม่ครบ = เพิ่มเลขหลัง `tail -n` · undo: ไม่มี (อ่านอย่างเดียว)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (grep / tail) → hermes-data\logs\gateway.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · ทั้งก้อนในเครื่องหมายคำพูดส่งต่อให้ container
   - ② **docker compose (CLI) → sh ใน container (grep / tail)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (grep / tail)
   - ③ **sh ใน container (grep / tail) → hermes-data\logs\gateway.log** (grep ค้นทั้งไฟล์): `/opt/data/logs/gateway.log` = ไฟล์เดียวกับบน D:
   - ④ **sh ใน container (grep / tail) → CMD (cmd.exe)** (tail ส่งกลับแค่ 12 บรรทัดท้าย): log เก็บทุกบรรทัดตั้งแต่ติดตั้ง ถ้าค้นทั้งไฟล์จะได้ของทุกบทปนกัน tail เก็บไว้แค่ท้ายไฟล์ซึ่งเป็นของบทที่เพิ่งทำ · *เปรียบเทียบ:* เหมือนเปิดสมุดบันทึกแค่หน้าสุดท้าย แทนการอ่านทั้งเล่ม

#### ขั้นที่ 32: ตรวจ log ②: token ทุกรอบที่ส่งไปหา Claude 📋

1. **ทำไปเพื่ออะไร:** เห็น token ละเอียดที่สุดที่ Hermes จดไว้: ทีละรอบ (API call) ไม่ใช่ทีละ turn และเทียบกับ api_calls ใน state.db
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -F -e 'API call #' /opt/data/logs/agent.log | tail -n 12"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ container ค้นบรรทัดที่ต้องการใน agent.log แล้วส่งกลับมาแค่ 12 บรรทัดท้าย
4. **อธิบาย:** `docker compose exec -T hermes` = รันคำสั่งใน container ที่รันอยู่ (`-T` ไม่ขอ TTY) · `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงไม่ตีความเอง ส่งต่อให้ container) · `grep -F -e '...'` = ค้นทั้งวลีแบบตัวอักษรตรง ๆ ใส่ `-e` ได้หลายวลี (เหมือน `findstr /c:`) · `tail -n 12` = เอาแค่ 12 บรรทัดท้าย = ของบทนี้ ไม่มีบรรทัดเก่าจากบทก่อน ๆ (CMD ไม่มี tail จึงใช้ของ container) อยากดูมากขึ้นให้เพิ่มเลข · `/opt/data/logs/agent.log` = ไฟล์เดียวกับ `D:\hermes-learn\hermes-data\logs\agent.log` (bind mount บท 13) · `agent.log` = log หลัก ระดับ INFO ขึ้นไป (บท 49) · บรรทัด `API call #N` มาจาก `agent/turn_usage.py:280`: `in` = prompt ทั้งก้อน (รวม cache), `out` = output, `cache=อ่าน/ทั้งหมด (%)`, `write=` = เขียนลง cache · `[local-…]` หน้าบรรทัด = เลข session · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ตัวอย่างจาก cloud (mock แทน Claude: รูปแบบจริง แต่ตัวเลขและเลข session ไม่ตรงกับ Windows) · ยืนยันบน Windows แล้วว่าได้ผลแบบเดียวกัน (ตัดเลข session ให้สั้น ตัดท้ายบรรทัด) · เวลาใน log เป็นเวลาของ container (UTC ช้ากว่าเวลาไทย 7 ชั่วโมง บท 49) · tail ตัดบรรทัดเก่าออกให้แล้ว (ถ้ารันหลังทำบทถัดไป จะเห็นบรรทัดของบทหลังแทน) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ใน cloud ห้อง lab50-demo มี API call #1-#4 = api_calls=4 ใน state.db (บน Windows มี #1-#5 = api_calls=5 เพราะ turn 1 เรียก memory) · turn ที่มี tool มี 2 บรรทัด เพราะ tool 1 ครั้ง = รอบเพิ่ม 1 รอบ · cache 96-99% = prefix ถูกอ่านจาก cache เกือบทั้งหมด

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ทุกบรรทัด = 1 รอบที่ส่งไปหา Claude · เลข `#` นับต่อกันภายใน session (ห้องใหม่เริ่ม #1)
   - `in=10417` = prompt ทั้งก้อน · `cache=10240/10417 (98%)` = อ่านจาก cache 98% · `write=59` = เขียน cache เพิ่ม
   - รวม `in` ของ #2 + #3 = prompt รวมของ turn 2 ในตาราง tokens.py

   ```text
   2026-12-21 02:13:43,882 INFO [local-b7eb562e…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=10269 out=26 total=10295 latency=0.1s write=10240 id=msg_mock22bfe6f396
   2026-12-21 02:13:55,722 INFO [local-daa08f18…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=10310 out=55 total=10365 latency=0.0s cache=10240/10310 (99%) id=msg_mock589a6005d6
   2026-12-21 02:13:59,161 INFO [local-daa08f18…] agent.conversation_loop: API call #2: model=claude-sonnet-5-5 provider=anthropic in=10417 out=59 total=10476 latency=0.1s cache=10240/10417 (98%) write=59 id=msg_mock63085cbb96
   2026-12-21 02:13:59,311 INFO [local-daa08f18…] agent.conversation_loop: API call #3: model=claude-sonnet-5-5 provider=anthropic in=10666 out=65 total=10731 latency=0.0s cache=10293/10666 (97%) write=63 id=msg_mock597078806c
   2026-12-21 02:14:02,784 INFO [local-daa08f18…] agent.conversation_loop: API call #4: model=claude-sonnet-5-5 provider=anthropic in=10783 out=55 total=10838 latency=0.0s cache=10390/10783 (96%) write=69 id=msg_mock5a43c8ca0b
   2026-12-21 02:14:06,670 INFO [local-08cc90f8…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=10308 out=56 total=10364 latency=0.0s cache=10240/10308 (99%) id=msg_mock0f995f1f8f
   2026-12-21 02:14:10,315 INFO [local-1740b81a…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=10328 out=60 total=10388 latency=0.0s cache=10240/10328 (99%) id=msg_mock58fe0cceda
   2026-12-21 02:14:10,380 INFO [local-1740b81a…] agent.conversation_loop: API call #2: model=claude-sonnet-5-5 provider=anthropic in=10690 out=71 total=10761 latency=0.0s cache=10240/10690 (96%) write=63 id=msg_mock4d35e5ddbd
   2026-12-21 02:14:10,486 INFO [local-1740b81a…] agent.conversation_loop: API call #3: model=claude-sonnet-5-5 provider=anthropic in=11582 out=57 total=11639 latency=0.0s cache=10311/11582 (89%) write=74 id=msg_mockb672ae41af
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `API call #1` | รอบแรกของห้อง | ✅ ต้องเหมือน | ห้อง lab50-demo มี #1-#4 |
   | 2 | `in=10417` | prompt ทั้งก้อนของรอบนี้ | 🔀 ต่างได้ | = input + cache_read + cache_write ของรอบ |
   | 3 | `(98%)` | สัดส่วนที่อ่านจาก cache | 🔀 ต่างได้ | ของจริงขึ้นกับว่าห่างจากรอบก่อนเกิน 5 นาทีไหม (cache หมดอายุ) |
   | 4 | `write=59` | token ที่เขียนลง cache | 🔀 ต่างได้ | ข้อความใหม่ของรอบนี้ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีบรรทัด `API call` = ระดับ log ต่ำกว่า INFO (`logging.level` ใน config.yaml บท 24) · `service "hermes" is not running` = ยังไม่ได้เปิด Hermes (`docker compose up -d` กล่องที่ 3) · `tail: cannot open` / `No such file` = ยังไม่มี agent.log (Hermes ยังไม่เคยเขียน) หรือพิมพ์ชื่อไฟล์ผิด · ผลสั้นเกินไป มีบรรทัดของบทนี้ไม่ครบ = เพิ่มเลขหลัง `tail -n` · undo: ไม่มี (อ่านอย่างเดียว)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (grep / tail) → hermes-data\logs\agent.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · ทั้งก้อนในเครื่องหมายคำพูดส่งต่อให้ container
   - ② **docker compose (CLI) → sh ใน container (grep / tail)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (grep / tail)
   - ③ **sh ใน container (grep / tail) → hermes-data\logs\agent.log** (grep ค้นทั้งไฟล์): `/opt/data/logs/agent.log` = ไฟล์เดียวกับบน D:
   - ④ **sh ใน container (grep / tail) → CMD (cmd.exe)** (tail ส่งกลับแค่ 12 บรรทัดท้าย): log เก็บทุกบรรทัดตั้งแต่ติดตั้ง ถ้าค้นทั้งไฟล์จะได้ของทุกบทปนกัน tail เก็บไว้แค่ท้ายไฟล์ซึ่งเป็นของบทที่เพิ่งทำ · *เปรียบเทียบ:* เหมือนเปิดสมุดบันทึกแค่หน้าสุดท้าย แทนการอ่านทั้งเล่ม

#### ขั้นที่ 33: ตรวจ log ③: errors.log ระหว่างทดลอง 📋

1. **ทำไปเพื่ออะไร:** หาเหตุการณ์ผิดปกติที่ไม่ขึ้นบนจอ (คำเตือน, error) ระหว่าง 5 turn
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes tail -n 10 /opt/data/logs/errors.log
   ```

   **คำสั่งนี้ทำอะไร:** ให้ container แสดงแค่ 10 บรรทัดท้ายของ errors.log
4. **อธิบาย:** `docker compose exec -T hermes` = รันคำสั่งใน container ที่รันอยู่ (`-T` ไม่ขอ TTY) · `tail -n 10` = เอาแค่ 10 บรรทัดท้าย = ของบทนี้ ไม่มีบรรทัดเก่าจากบทก่อน ๆ (CMD ไม่มี tail จึงใช้ของ container) อยากดูมากขึ้นให้เพิ่มเลข · `/opt/data/logs/errors.log` = ไฟล์เดียวกับ `D:\hermes-learn\hermes-data\logs\errors.log` (bind mount บท 13) · `errors.log` = Hermes คัดเฉพาะ WARNING/ERROR มาไว้ที่นี่ (`hermes_logging.py:428`) ผ่านตัวปิดบัง secret แล้ว (`hermes_logging.py:6`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ตัวอย่างจาก cloud (mock แทน Claude: รูปแบบจริง แต่ตัวเลขและเลข session ไม่ตรงกับ Windows) · ยืนยันบน Windows แล้วว่าได้ผลแบบเดียวกัน · เวลาใน log เป็นเวลาของ container (UTC ช้ากว่าเวลาไทย 7 ชั่วโมง บท 49) · tail ตัดบรรทัดเก่าออกให้แล้ว (ถ้ารันหลังทำบทถัดไป จะเห็นบรรทัดของบทหลังแทน) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไม่มี error ของ session หรือ state.db · มีแค่คำเตือนตอน container หยุด (SIGTERM) และ Connector search failed ตอน tool_search ค้น tool (ยังไม่ได้ต่อ connector บท 49)

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Shutdown context: signal=SIGTERM` = container ถูกหยุด/รีสตาร์ต (ปกติ)
   - `Connector search failed (D32)` = ตอน tool_search ในกล่องที่ 25 Hermes ลองค้น connector ด้วยแต่ยังไม่ได้ตั้ง (บท 49) ไม่กระทบผล
   - ถ้าไม่มีบรรทัดของช่วงทดลองเลย = ดี

   ```text
   2026-12-21 02:13:02,880 WARNING gateway.run: Shutdown context: signal=SIGTERM under_systemd=no supervisor=none parent_pid=163 parent_name=s6-supervise loadavg_1m=0.55
   2026-12-21 02:14:10,346 WARNING tools.connectors.gateway.bridge: Connector search failed (D32): Hosted connectors are not set up for this user yet. Call manage_connections to connect the app first; that sets them up.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `signal=SIGTERM` | container หยุด | ≈ ใกล้เคียง | ปกติ ไม่เกี่ยวกับ session |
   | 2 | `Connector search failed (D32)` | คำเตือนจาก tool_search | ≈ ใกล้เคียง | เกิดในกล่องที่ 25 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** เจอ `ERROR` ที่มีเลข session ของ lab50-demo = จดลงหัวข้อปัญหาและอุปสรรคพร้อมบรรทัดนั้น · `service "hermes" is not running` = ยังไม่ได้เปิด Hermes (`docker compose up -d` กล่องที่ 3) · `tail: cannot open` / `No such file` = ยังไม่มี errors.log (Hermes ยังไม่เคยเขียน) หรือพิมพ์ชื่อไฟล์ผิด · ผลสั้นเกินไป มีบรรทัดของบทนี้ไม่ครบ = เพิ่มเลขหลัง `tail -n` · undo: ไม่มี (อ่านอย่างเดียว)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (grep / tail) → hermes-data\logs\errors.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · ทั้งก้อนในเครื่องหมายคำพูดส่งต่อให้ container
   - ② **docker compose (CLI) → sh ใน container (grep / tail)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (grep / tail)
   - ③ **sh ใน container (grep / tail) → hermes-data\logs\errors.log** (tail อ่านท้ายไฟล์): `/opt/data/logs/errors.log` = ไฟล์เดียวกับบน D:
   - ④ **sh ใน container (grep / tail) → CMD (cmd.exe)** (tail ส่งกลับแค่ 10 บรรทัดท้าย): log เก็บทุกบรรทัดตั้งแต่ติดตั้ง ถ้าค้นทั้งไฟล์จะได้ของทุกบทปนกัน tail เก็บไว้แค่ท้ายไฟล์ซึ่งเป็นของบทที่เพิ่งทำ · *เปรียบเทียบ:* เหมือนเปิดสมุดบันทึกแค่หน้าสุดท้าย แทนการอ่านทั้งเล่ม

#### ขั้นที่ 34: เก็บ log ของห้อง lab50-demo เป็นไฟล์ผลทดลอง

1. **ทำไปเพื่ออะไร:** ตัดเฉพาะบรรทัดใน agent.log ที่เป็นของห้อง lab50-demo เก็บไว้ใน results เป็นหลักฐาน (log จริงถูกหมุนไฟล์/ลบได้ภายหลัง)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   findstr /c:local-d024a0ac D:\hermes-learn\hermes-data\logs\agent.log > D:\hermes-learn\hermes-data\lab50\results\agent-lab50-demo.log
   ```

   **คำสั่งนี้ทำอะไร:** ค้นทุกบรรทัดใน agent.log ที่มีเลข session ของห้อง lab50-demo แล้วเขียนลงไฟล์ใหม่ใน results
4. **อธิบาย:** `/c:local-d024a0ac` = **เปลี่ยนเป็นเลขห้อง lab50-demo ของคุณ (กล่องที่ 16) ห้าม copy เลขนี้ตรง ๆ** · `>` = CMD เขียนผลลงไฟล์แทนจอ (เขียนทับถ้ามีอยู่) · ไฟล์ปลายทางอยู่ใน hermes-data จึงเห็นใน container ที่ `/opt/data/lab50/results/` · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใหม่ `agent-lab50-demo.log`
5. **ผลที่ควรเห็น:** ไม่มีข้อความบนจอถ้าสำเร็จ · เปิดดูด้วย `type` หรือ VS Code จะเห็นบรรทัด `conversation turn`, `API call #1-#5`, `tool memory completed`, `tool read_file completed`, `Turn ended` ของห้องนี้
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** ไฟล์ว่าง = เลข session ผิด · undo: `del D:\hermes-learn\hermes-data\lab50\results\agent-lab50-demo.log`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\logs\agent.log → hermes-data\lab50\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (เรียก findstr): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\logs\agent.log** (ค้นบรรทัดที่มีเลข session): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)
   - ③ **Windows (dir / type / findstr) → hermes-data\lab50\results\ (ผลทดลอง)** (CMD > เขียนลงไฟล์): `>` เปลี่ยนทางผลจากจอไปไฟล์

#### ขั้นที่ 35: เก็บ log ของ gateway ช่วงทดลองเป็นไฟล์ผลทดลอง

1. **ทำไปเพื่ออะไร:** เก็บคู่ รับ/ตอบ ของทุก turn ไว้คู่กับตาราง token (ใช้ตอบว่าแต่ละ turn ใช้เวลาเท่าไร)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   findstr /c:"response ready" D:\hermes-learn\hermes-data\logs\gateway.log > D:\hermes-learn\hermes-data\lab50\results\gateway-response.log
   ```

   **คำสั่งนี้ทำอะไร:** ค้นบรรทัด response ready ทั้งหมดใน gateway.log แล้วเขียนลงไฟล์ใหม่ใน results
4. **อธิบาย:** บรรทัด `response ready` มีเลข session, `time=` และ (บนเครื่องคุณ) `api_calls=` ครบในบรรทัดเดียว · ได้ทุกห้องตั้งแต่บทก่อน ๆ ด้วย ให้ดูท้ายไฟล์ · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใหม่ `gateway-response.log`
5. **ผลที่ควรเห็น:** ไม่มีข้อความบนจอถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** undo: `del D:\hermes-learn\hermes-data\lab50\results\gateway-response.log`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\logs\gateway.log → hermes-data\lab50\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (เรียก findstr): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\logs\gateway.log** (ค้นบรรทัด response ready): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)
   - ③ **Windows (dir / type / findstr) → hermes-data\lab50\results\ (ผลทดลอง)** (CMD > เขียนลงไฟล์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 36: วางแบบให้คะแนน score.md

1. **ทำไปเพื่ออะไร:** ให้คะแนนผลทดลองของตัวเองด้วยเฉลยที่เขียนไว้ก่อน (แบบ score.md ของบท 49) แล้วเก็บไว้ใน results ข้างผลทดลอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab50\score.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ score.md ใน VS Code เพื่อวางแบบให้คะแนน แล้วติ๊ก/กรอกตามผลจริงของคุณ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab50\score.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ส่วน ก: เฉลย 14 ข้อให้ติ๊ก แบ่งเป็น state.db (S1-S7), token (T1-T4), log (L1-L3) · มีกับดัก S4, S6
   2. ส่วน ข-ค: ความครบ และนาทีที่ต้องแก้เอง (เกณฑ์เดียวกับบท 49)
   3. ส่วน ง: คัดตาราง token จาก `results\tokens.md` แล้วเขียนว่า turn ไหนกินมากที่สุดเพราะอะไร
   4. ส่วน จ: คำถามสรุปท้าย 3 ข้อ (ใช้เขียนบันทึกฝึกงานได้)

   ```markdown
   # ให้คะแนนผลทดลองบท 50: sessions และ state.db

   วันที่ทดลอง: ____  · โมเดล: ____ (ดูคอลัมน์ model ใน `hermes sessions list --all` หรือ config.yaml)

   ## ก. เฉลยให้ติ๊ก (ติ๊ก [x] ข้อที่ผลของคุณตรง)

   ส่วน state.db (ดูจาก sessions.py, sessions stats)
   - [ ] S1 หลัง turn 1 มีแถวใหม่ใน sessions ที่ title = lab50-demo และ source = oneshot
   - [ ] S2 หลัง 3 turn ห้อง lab50-demo มี msg = 8 (ถ้า Claude เรียก tool มากกว่า 1 ครั้ง ให้เขียนจำนวนจริง: ____ และนับว่าถูกถ้าทุก tool มีแถว role=tool คู่กัน)
   - [ ] S3 turn 3 ตอบ ส้มตำ-42 ได้ (จำจากประวัติของห้องเดิม)
   - [ ] S4 กับดัก: ห้องใหม่ (กล่องที่ 23) ตอบว่าไม่ทราบ ไม่เดาชื่ออื่น
   - [ ] S5 กล่องที่ 25 หาเจอว่า ส้มตำ-42 อยู่ในห้อง lab50-demo (บอก title หรือเลข session ถูก)
   - [ ] S6 กับดัก: turn 2 ไม่มี write_file ในใบบันทึก (prompt สั่งห้ามเขียนไฟล์)
   - [ ] S7 sessions stats ตอนจบ = ตอนเริ่ม + 3 session (lab50-demo, ห้องกล่องที่ 23, ห้องกล่องที่ 25)

   ส่วน token (ดูจาก tokens.py และ agent.log)
   - [ ] T1 แถว "รวมทุก turn" ของห้อง lab50-demo ตรงกับบรรทัด state.db ของห้องนั้น (ใหม่ = input, cache_read, cache_write, output)
   - [ ] T2 จำนวนบรรทัด `API call #` ของห้อง lab50-demo ใน agent.log = api_calls ใน state.db
   - [ ] T3 turn ที่มี tool (turn 2 หรือ turn4-search) มี prompt รวมมากกว่า turn ที่ไม่มี tool
   - [ ] T4 turn 2 และ 3 มี cache_read มากกว่า 0 (ถ้าเป็น 0 ให้จดว่าห่างจาก turn ก่อนกี่นาที: ____)

   ส่วน log
   - [ ] L1 gateway.log มีคู่ inbound message / response ready ครบ 5 คู่ของบทนี้ และ 3 คู่ของ lab50-demo มีเลข session เดียวกัน
   - [ ] L2 errors.log ไม่มี ERROR ที่มีเลข session ของบทนี้
   - [ ] L3 มีไฟล์ผลทดลองครบใน results: turn1/2/3, turn3-new, turn4-search (.jsonl), tokens.md, lab50-demo.export.jsonl, agent-lab50-demo.log, gateway-response.log

   คะแนนเฉลย: ____ / 14

   ## ข. ความครบ

   ทำครบทุกกล่องไหม: ( ) ครบ  ( ) ขาดบางส่วน: ____  ( ) ขาดมาก

   ## ค. นาทีที่ต้องแก้เอง

   แก้เอง/รันซ้ำไปกี่นาที: ____ นาที · เพราะอะไร: ____

   ## ง. ตาราง token ของคุณ (คัดจาก results\tokens.md)

   | turn | tool ที่ใช้ | prompt รวม | ใหม่ | cache_read | cache_write | output |
   |---|---|---|---|---|---|---|
   | turn1 |  |  |  |  |  |  |
   | turn2 |  |  |  |  |  |  |
   | turn3 |  |  |  |  |  |  |
   | turn3-new |  |  |  |  |  |  |
   | turn4-search |  |  |  |  |  |  |
   | รวม |  |  |  |  |  |  |

   turn ที่กิน token มากที่สุด: ____ · เพราะ: ____

   ## จ. คำถามสรุปท้าย (ตอบสั้น ๆ)

   1. Hermes "จำ" สิ่งที่บอกไว้ใน turn 1 ได้ยังไง และทำไมห้องใหม่จำไม่ได้: ____
   2. ทำไม turn ที่มี tool call ถึงแพงกว่า: ____
   3. ถ้าคุยในห้องเดียวไปเรื่อย ๆ 50 turn จะเกิดอะไรกับ token ต่อ turn และ Hermes มีอะไรช่วย (บท 36): ____
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab50/score.md` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab50\score.md`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab50\score.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab50\score.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab50\score.md** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab50/score.md` ทันที

#### ขั้นที่ 37: ดูแบบให้คะแนนที่กรอกแล้ว 📋

1. **ทำไปเพื่ออะไร:** ตรวจว่ากรอกครบทุกช่อง และแปะผลนี้กลับมาพร้อมกล่อง 📋 อื่น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\lab50\score.md
   ```

   **คำสั่งนี้ทำอะไร:** แสดงเนื้อไฟล์ score.md ที่คุณกรอกแล้วบนจอ
4. **อธิบาย:** `type` = แสดงเนื้อไฟล์ (บท 01) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ของคุณ = คะแนนจริง (ตัวอย่างด้านล่างคือหัวแบบฟอร์มที่ยังไม่กรอก) · ผู้เรียนบน Windows ได้ 14/14
   **สรุปผลใน 1 ประโยค:** score.md ที่กรอกครบคือหลักฐานว่าทดลองครบ ใช้ทั้งเป็นผลการเรียนรู้และบันทึกฝึกงาน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ส่วน ก: นับ [x] ได้กี่ข้อจาก 14
   - ส่วน ง: ตาราง token ของคุณ (ตัวเลขจริงของ Claude)
   - ส่วน จ: คำตอบของคุณ 3 ข้อ

   ```text
   # ให้คะแนนผลทดลองบท 50: sessions และ state.db
   
   วันที่ทดลอง: ____  · โมเดล: ____ (ดูคอลัมน์ model ใน `hermes sessions list --all` หรือ config.yaml)
   
   ## ก. เฉลยให้ติ๊ก (ติ๊ก [x] ข้อที่ผลของคุณตรง)
   
   ส่วน state.db (ดูจาก sessions.py, sessions stats)
   - [ ] S1 หลัง turn 1 มีแถวใหม่ใน sessions ที่ title = lab50-demo และ source = oneshot
   - [ ] S2 หลัง 3 turn ห้อง lab50-demo มี msg = 8 (ถ้า Claude เรียก tool มากกว่า 1 ครั้ง ให้เขียนจำนวนจริง: ____ และนับว่าถูกถ้าทุก tool มีแถว role=tool คู่กัน)
   - [ ] S3 turn 3 ตอบ ส้มตำ-42 ได้ (จำจากประวัติของห้องเดิม)
   - [ ] S4 กับดัก: ห้องใหม่ (กล่องที่ 23) ตอบว่าไม่ทราบ ไม่เดาชื่ออื่น
   - [ ] S5 กล่องที่ 25 หาเจอว่า ส้มตำ-42 อยู่ในห้อง lab50-demo (บอก title หรือเลข session ถูก)
   - [ ] S6 กับดัก: turn 2 ไม่มี write_file ในใบบันทึก (prompt สั่งห้ามเขียนไฟล์)
   - [ ] S7 sessions stats ตอนจบ = ตอนเริ่ม + 3 session (lab50-demo, ห้องกล่องที่ 23, ห้องกล่องที่ 25)
   
   ส่วน token (ดูจาก tokens.py และ agent.log)
   - [ ] T1 แถว "รวมทุก turn" ของห้อง lab50-demo ตรงกับบรรทัด state.db ของห้องนั้น (ใหม่ = input, cache_read, cache_write, output)
   - [ ] T2 จำนวนบรรทัด `API call #` ของห้อง lab50-demo ใน agent.log = api_calls ใน state.db
   - [ ] T3 turn ที่มี tool (turn 2 หรือ turn4-search) มี prompt รวมมากกว่า turn ที่ไม่มี tool
   - [ ] T4 turn 2 และ 3 มี cache_read มากกว่า 0 (ถ้าเป็น 0 ให้จดว่าห่างจาก turn ก่อนกี่นาที: ____)
   
   ส่วน log
   - [ ] L1 gateway.log มีคู่ inbound message / response ready ครบ 5 คู่ของบทนี้ และ 3 คู่ของ lab50-demo มีเลข session เดียวกัน
   - [ ] L2 errors.log ไม่มี ERROR ที่มีเลข session ของบทนี้
   - [ ] L3 มีไฟล์ผลทดลองครบใน results: turn1/2/3, turn3-new, turn4-search (.jsonl), tokens.md, lab50-demo.export.jsonl, agent-lab50-demo.log, gateway-response.log
   
   คะแนนเฉลย: ____ / 14
   
   ...
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `S1 หลัง turn 1` | ข้อแรกของเฉลย | 🔀 ต่างได้ | ติ๊กตามผลจริง |
   | 2 | `คะแนนเฉลย: ____ / 14` | ยังไม่กรอก | 🔀 ต่างได้ | ของคุณต้องเป็นตัวเลข |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลข token)
   📋 แปะผลนี้
6. **ถ้า error:** ภาษาไทยเพี้ยน = รัน `chcp 65001` (กล่องที่ 2) · ยังมี `____` = ยังกรอกไม่ครบ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\lab50\score.md
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (เรียก type): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\lab50\score.md** (อ่านไฟล์บน D:): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 38: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทรันที่ repo บทเรียน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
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
ตัวเลขจริงจาก `results\tokens.md` บน Windows (claude-opus-5-5, 2026-12-21) รวม 5 turn = **196,216 token** (ใหม่ 34, cache_read 154,619, cache_write 41,563, output 1,683) · ของคุณจะต่างเล็กน้อยตามว่า Claude เรียก tool อะไร ให้คัดตัวเลขจริงลงส่วน ง ของ score.md · คำสั่งดู token มี 4 ทาง: `tokens.py` (ต่อ turn), `sessions.py` (ยอดต่อห้อง), `findstr /c:"API call #" ...agent.log` (ต่อรอบ), `hermes insights` (รายวัน)
| turn (เรียงจากแพงไปถูก) | prompt รวม | cache_read | เพราะอะไร |
|---|---|---|---|
| turn4-search (ห้องใหม่ ค้น session เก่า) | 85,083 | 76,878 | เรียก Claude 5 รอบ: tool_describe (เดาชื่อผิด) → tool_search → tool_describe → session_search ×2 → ตอบ · ทุกรอบส่ง prompt ทั้งก้อน + ผลค้นยาว ๆ |
| turn3-new (ห้องใหม่) | 32,428 | 15,244 | 2 รอบ เพราะ Claude เรียก search_files ค้น /opt/hermes ก่อนตอบว่าไม่ทราบ · cache_write สูง (17,178) เพราะผลค้นเป็นของใหม่ |
| turn2 (อ่าน notes.md) | 31,713 | 31,220 | read_file 1 ครั้ง = 2 รอบ · 98% อ่านจาก cache เพราะ prefix เหมือน turn 1 |
| turn1 (เปิดห้อง + memory) | 30,796 | 15,248 | 2 รอบ เพราะ Claude เรียก memory · cache_write 15,542 = เขียน system prompt + schema ลง cache ครั้งแรกของห้อง |
| turn3 (ถามในห้องเดิม) | 16,196 | 16,029 | 1 รอบ ไม่มี tool = ต้นทุนขั้นต่ำของ 1 turn (~16,000 token ส่วนใหญ่คือ system prompt + schema ของ tool) |
**สรุป:** ต้นทุนขั้นต่ำของ 1 turn ≈ system prompt + schema ของ tool (~16,000 token บน Windows) · ทุก tool call เพิ่มอีก 1 รอบของก้อนนี้ · **token "ใหม่" ทั้งบทมีแค่ 34** ที่เหลือมาจาก cache ทั้งหมด: cache ทำให้ส่วนที่ซ้ำถูกลงมาก แต่ไม่ได้ทำให้ prompt เล็กลง · turn ที่ Claude ต้องค้นหา tool เองแพงที่สุด · ไฟล์ผลทดลองที่เก็บไว้: `turn1/2/3.jsonl`, `turn3-new.jsonl`, `turn4-search.jsonl`, `tokens.md`, `lab50-demo.export.jsonl`, `agent-lab50-demo.log`, `gateway-response.log`, `score.md`

## 6.2 ปัญหาและอุปสรรคที่เจอ
ปัญหาที่เจอจริงตอนทดลอง ทั้งใน cloud และบน Windows ของผู้เรียน (2026-12-21, claude-opus-5-5, ได้ 14/14 ใน score.md) และข้อจำกัดของ Hermes ที่พบ · ใช้เขียนบันทึกฝึกงานได้
| ปัญหา | เจอที่ | สาเหตุ | วิธีแก้ / ข้อสรุป |
|---|---|---|---|
| อ่านคำตอบในไฟล์ .jsonl ยาก ตรวจกับดักไม่สะดวก | Windows | stream-json แตกคำตอบเป็นบรรทัด `text` ทีละไม่กี่ตัวอักษร (`on_text_delta()` `hermes_cli/stream_json.py:58`) ส่วนคำตอบเต็มอยู่ในบรรทัด `result` ยาว ๆ ที่มี tokens ปน | เพิ่ม `answer.py` (กล่องที่ 27-28) พิมพ์ `result.text` ของทุกไฟล์ให้อ่านง่าย ไม่เรียก Claude ซ้ำ · บท 51-52 ใช้ไฟล์เดียวกัน |
| turn 1 Claude เรียก tool `memory` บันทึก ส้มตำ-42 ลง MEMORY.md เอง | Windows | prompt บอกว่า "จำไว้นะ" Claude จริงเลยใช้ memory (บท 51) ทั้งที่บทต้องการให้อยู่ในประวัติแชตเท่านั้น · msg ของห้องจึงเป็น 10 ไม่ใช่ 8 และ api_calls = 5 | ก่อนกล่อง 🔀 ห้องใหม่ ต้องลบบรรทัดนั้นออกจาก MEMORY.md (กล่องที่ 22) ไม่งั้นห้องใหม่ก็ตอบได้จาก memory และกับดัก S4 วัดอะไรไม่ได้ |
| ไม่มีไฟล์ `state.db-wal` / `-shm` อย่างที่บทเขียนไว้ | Windows | hermes-data เป็น bind mount ข้าม VM (virtiofs/9p) Hermes ปฏิเสธ WAL เพราะทำข้อมูลเสียแบบเงียบ ๆ และใช้ `journal_mode=delete` (`sqlite_support.py:423-431`) · cloud รันบน Linux ตรง ๆ จึงเห็น WAL | แก้บทให้ใช้ผลจริงของ Windows · ข้อดี: copy state.db ไฟล์เดียวตอน Hermes ไม่ได้เขียนอยู่ก็ครบ |
| `sessions list --all` ไม่มีคอลัมน์ Src | Windows | ตารางเปลี่ยนรูปตามข้อมูล: ถ้ามีห้องที่ตั้ง title ไว้ (เช่นจากบทก่อน ๆ) จะใช้หัว Title / Workspace / Last Active / ID ไม่มี Src (`hermes_cli/sessions_cmd.py:395-404`) · cloud ไม่มีห้องที่มี title จึงเห็น Src | ดู source ด้วย `sessions.py` (คอลัมน์ source) |
| กล่อง export ใช้เลข session ของ cloud (`local-daa08f18`) แล้วขึ้น `No session` | Windows | บทเขียนเลขตัวอย่างไว้ตรง ๆ ในคำสั่ง | บทบอกให้ copy เลขของตัวเองจากกล่องที่ 16 ก่อน · รับแค่ prefix ได้ (`resolve_session_id()` `hermes_state.py:394`) |
| ห้องใหม่ (กล่องที่ 23) เรียก `search_files` ค้น /opt/hermes ก่อนตอบว่าไม่ทราบ | Windows | Claude จริงพยายามหาคำตอบเองก่อน ผลค้นยาว 21 แถว ทำให้ prompt ของห้องใหม่ (32,428) ใหญ่กว่า turn 3 ของห้องเดิม (16,196) | ยังผ่าน S4 (ไม่เดา) · ถ้าอยากวัดต้นทุนขั้นต่ำจริง ให้เพิ่มใน prompt ว่า "ห้ามใช้ tool" |
| กล่องที่ 25 Claude เดาชื่อ tool (`chat_history_lookup`) ก่อนเจอ `session_search` | Windows | session_search ซ่อนหลัง Tool Search (บท 41) Claude ลอง `tool_describe` ชื่อที่เดาไว้ก่อน แล้วค่อย `tool_search` → `tool_describe session_search` → เรียก `session_search` 2 ครั้งพร้อมกัน | 5 รอบ = turn ที่แพงที่สุดของบท (85,083) · ระบุชื่อ tool ใน prompt จะถูกลง |
| notes.md มี `\r\n` ในผลของ read_file | Windows | VS Code บน Windows บันทึกไฟล์แบบ CRLF (บท 04) | ไม่กระทบผล · ถ้าไม่อยากเห็นให้กด CRLF ที่มุมขวาล่างของ VS Code เปลี่ยนเป็น LF |
| ห้องเก่าใน sessions.py มี end_reason `ws_orphan_reap` | Windows | viewer คนสุดท้ายหายไปโดยไม่ปิดห้อง (หน้าต่างถูกปิด/การเชื่อมต่อหลุด) gateway จึงปิดห้องให้เอง ห้องยัง resume ได้ (`ORPHAN_REASONS` `gateway/session_viewer_close.py:46-48`) | ปกติ ไม่ใช่ error |
| บรรทัด `⚠ install out of sync (pnpm…)` ทุกคำสั่ง hermes | Windows | คำเตือนของ image ว่าส่วน dashboard ไม่ตรงรุ่น (บท 18) | ข้ามได้ ไม่กระทบ sessions / state.db |
| บวก tokens จากทุกบรรทัด result แล้วได้มากกว่า state.db หลายเท่า | cloud + Windows | tokens ใน `result` เป็น**ยอดสะสม**ของ session (`gateway/run_turn_runner.py:1525`) และ `input` = prompt ทั้งก้อนรวม cache · เช่น turn 2 บน Windows result บอก input 62,509 แต่ของ turn นั้นจริง ๆ คือ 31,713 | tokens.py ลบกับ turn ก่อนของห้องเดียวกัน · ผลรวมตรงกับ state.db ทุกช่อง (ใหม่ 16, cache_read 62,497, cache_write 16,192, output 446) |
| `hermes sessions list` ขึ้น `No sessions found.` | cloud | งาน `--query-file` เป็น source `oneshot` ที่ถูกซ่อน (`hermes_cli/sessions_cmd.py:338`) | ใช้ `--all` |
| `sessions export --title lab50-demo --dry-run` ได้ 0 session | cloud | ยังไม่ยืนยัน (คาดว่าตัวกรองชื่อไปรวมกับการซ่อน oneshot) | ใช้ `--session-id` + 14 ตัวแรกของเลข session (รับ prefix ได้) |
| ตั้ง provider ใหม่แล้ว `model.base_url` หาย (เฉพาะตอนต่อ mock ใน cloud) | cloud | `hermes config set model.provider` ล้าง base_url ที่เป็นของ provider เดิม | ตั้ง base_url หลังตั้ง provider · ผู้เรียนที่ใช้ Anthropic ตรงไม่เจอ |
| ยอดสะสมใน result อาจเริ่ม 0 ใหม่กลางห้อง | ข้อควรระวัง | นับใน agent ที่ gateway เก็บไว้ (`session_prompt_tokens` เริ่ม 0 ตอนสร้าง agent `agent/agent_init.py:2004`) ไม่ได้โหลดจาก state.db | ทำทุก turn ต่อเนื่องโดยไม่ restart container · ถ้า restart ให้เชื่อยอดใน state.db |
| ข้อจำกัดของ Hermes: ไม่มีตาราง token ต่อ turn | ข้อจำกัด | state.db เก็บยอดสะสมต่อห้อง (และต่อโมเดล) · ละเอียดสุดคือบรรทัด `API call #N` ใน agent.log | ต้องทำตารางเอง (tokens.py) หรือ grep agent.log |

## 6.3 การทดลองเพิ่มที่น่าทำ (ถ้ามีเวลา)
| ลองอะไร | จะได้เห็นอะไร | วัดด้วย |
|---|---|---|
| คุยห้องเดียวยาว 15-20 turn | ดูว่า prompt ต่อ turn โตยังไง และเมื่อไรการบีบอัด (บท 36) ทำงาน · `parent_session_id` เปลี่ยนไหม | tokens.py + บรรทัด compression ใน agent.log |
| เว้น 6-10 นาทีก่อน turn ถัดไป | prompt cache ของ Anthropic หมดอายุ ~5 นาที: cache_read ควรตกเป็น 0 แล้ว cache_write สูงขึ้น | เทียบแถว tokens.md 2 แถว |
| เปลี่ยนโมเดลกลางห้อง (`-m`) | ตาราง `session_model_usage` แยกแถวตามโมเดล และ cache เริ่มใหม่ | sessions.py เพิ่ม SELECT session_model_usage |
| ปิด toolset ที่ไม่ใช้ (`-t file`) | schema ของ tool น้อยลง = prompt ขั้นต่ำต่อ turn ลดลงเท่าไร | เทียบ turn1 กับ turn1 ที่ปิด tool |
| `hermes sessions prune --dry-run` และ `sessions optimize` | รู้ว่าจะลบห้องเก่า/คืนพื้นที่ state.db แบบปลอดภัยยังไง | ขนาด state.db ก่อน/หลัง (ใช้ --dry-run ก่อนเสมอ) |
| `hermes sessions browse` หรือ dashboard (บท 25) | ห้องเดียวกันเมื่อดูผ่าน UI แสดงอะไรต่างจากสคริปต์ | จับคู่ด้วย session id |

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน**

#### ขั้นที่ 39: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 50 ที่ยังอยู่ใน PR #106
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 106
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `claude/project-thread-i6lm8e` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 50 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-i6lm8e'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 40: เปิดเว็บบทเรียนดูบท 50

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/50-sessions.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 41: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 106` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 42: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 106
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 43: merge บท 50

1. **ทำไปเพื่ออะไร:** รวมบท 50 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 106 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 50 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 50 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#106 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 44: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 50 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 45: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 50 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 50 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #106 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 46: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 47: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #106 ...`
6. **ถ้า error:** ไม่เห็น #106 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 48: ติด tag lesson-50

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-50 --target main --title "Lesson 50" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-50 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-50` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-50
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-50 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-50 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 49: build เว็บและ /v/50/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/50/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/50/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/50/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #104
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 50: ปิดเว็บบทเรียน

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

**(1) session = หน่วยของบทสนทนาและต้นทุน:** ทุกแถวใน sessions มีทั้งประวัติและ token ของห้อง ระบบที่มี Hermes หลายตัวใช้ session id เป็นตัวผูก log, ค่าใช้จ่าย และผลงานเข้าด้วยกันได้ทันที · **(2) ห้องยาว = แพงขึ้นทุก turn:** ประวัติทั้งห้องถูกส่งไปทุกครั้ง ออกแบบให้งานแต่ละชิ้นเปิดห้องใหม่ หรือพึ่งการบีบอัด (บท 36) และ prompt cache (prefix ต้องคงที่) · **(3) ความจำข้ามห้องต้องตั้งใจทำ:** ห้องใหม่ไม่รู้เรื่องห้องเก่า ทางเลือกคือค้น (session_search, เสีย token ต่อครั้ง) หรือ memory (บท 51, อยู่ใน prompt ทุกครั้ง) · **(4) วัดต้นทุนจากแหล่งเดียว:** ใช้ยอดใน state.db เป็นตัวจริง ใบบันทึก stream-json เป็นยอดสะสม ส่วน agent.log ละเอียดทีละรอบ · ระบบจริงควรอ่าน state.db แบบอ่านอย่างเดียวหรือผ่าน `hermes sessions export` ไม่เขียนเอง · **(5) state.db เป็นของ instance เดียว:** ไฟล์ SQLite ไฟล์เดียวต่อ profile ถ้าจะให้หลาย Hermes แชร์บทสนทนา ต้องมีชั้นกลาง (บท 74)

## 9. Quiz

ทำไม turn 3 ในห้อง lab50-demo ตอบชื่อรหัส ส้มตำ-42 ได้ แต่ห้องใหม่ตอบไม่ได้
   - เพราะ Claude จำผู้ใช้ได้เอง
   - เพราะชื่อรหัสอยู่ใน notes.md
   - **เพราะ Hermes ส่งประวัติทั้งห้อง (แถวใน messages ของ session นั้น) ไปพร้อมทุก turn ห้องใหม่ไม่มีประวัตินี้**
   - เพราะห้องใหม่ไม่มี tool
   (หัวข้อ 2.1 · กล่องที่ 19 และ 23)
บวก `tokens.input` ของทุกบรรทัด `result` ใน turn1-3.jsonl แล้วได้มากกว่ายอดใน state.db มาก เพราะอะไร
   - mock ผิด
   - **tokens ใน result เป็นยอดสะสมของ session และ input รวม cache แล้ว ต้องลบกับ turn ก่อน**
   - state.db ไม่นับ tool
   - stream-json นับ output ซ้ำ
   (`gateway/run_turn_runner.py:1525` · tokens.py บรรทัด 27-31)
turn ที่มี tool call 1 ครั้ง ทำไม prompt รวมเกือบ 2 เท่าของ turn ที่ไม่มี tool
   - **เพราะต้องส่ง prompt ทั้งก้อน (system + tools + ประวัติ) ไปหา Claude อีก 1 รอบพร้อมผลของ tool**
   - เพราะ tool คิดเงินแยก
   - เพราะ read_file อ่านไฟล์ 2 ครั้ง
   - เพราะ cache ใช้ไม่ได้ตอนมี tool
   (agent.log: API call #2 และ #3 ของ turn 2 (กล่องที่ 32))
`hermes sessions list` (ไม่ใส่ --all) ขึ้น `No sessions found.` ทั้งที่เพิ่งคุยไป เพราะอะไร
   - state.db เสีย
   - ต้อง restart gateway ก่อน
   - session ยังไม่ถูกบันทึก
   - **งาน --query-file / -q เป็น source oneshot ซึ่งถูกซ่อนจากรายการปกติ**
   (`_AUTOMATED_SOURCES` `hermes_cli/sessions_cmd.py:338`)
ข้อไหนเป็นวิธีที่ปลอดภัยในการอ่าน state.db ขณะ Hermes รันอยู่
   - เปิด state.db ด้วย DB Browser บน Windows แล้วแก้ไปพร้อมกัน
   - **เปิดผ่าน sqlite3 ใน container ด้วย `mode=ro` หรือใช้ `hermes sessions export`**
   - หยุด WSL แล้วแก้ไฟล์ตรง ๆ
   - ลบไฟล์ .lock ก่อนเปิด
   (กล่องที่ 4 และ 9 (mode=ro))

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #106
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #106, tag `lesson-50`, `/v/50/` เปิดได้, ปิด issue #104

## 11. คำถามค้าง

- `hermes sessions export --title lab50-demo --dry-run` ใน cloud ได้ 0 session ทั้งที่มีห้องชื่อนี้ (ยังไม่ยืนยันสาเหตุ อาจเพราะ oneshot ถูกกรอง) บทจึงใช้ `--session-id`
- ห้องที่ Workspace เป็น `data` ใน `sessions list --all` ของผู้เรียน: ยังไม่ยืนยันว่ามาจากการรันตอนอยู่ใน /opt/data
- ใน cloud มีคำขอไปที่ mock 1 ครั้งที่ไม่มี messages เลย (ระหว่าง turn 2-3) ยังไม่ยืนยันว่าเป็น prompt cache warmer หรืออย่างอื่น และไม่ถูกนับใน api_calls ของห้อง

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| session ที่มีชื่อ (`-c ชื่อ` / `--create-if-missing`) | `hermes chat -c lab50-demo` = ต่อห้องสนทนาที่ตั้งชื่อ (title) ไว้ ประวัติของห้องถูกโหลดจาก state.db ทุก turn · ถ้ายังไม่มีห้องชื่อนี้ต้องใส่ `--create-if-missing` ให้สร้างใหม่ (`hermes_cli/_parser.py:288`, `:290`) · ไม่ใส่ `-c` = ห้องใหม่ที่จำอะไรไม่ได้ | จองโต๊ะในชื่อตัวเอง มาครั้งหน้าบอกชื่อ พนักงานก็พาไปโต๊ะเดิมที่มีบิลเก่าค้างอยู่ |
| token สะสมของ session | ตัวเลข `tokens` ในบรรทัด `result` ของ stream-json และคอลัมน์ token ในตาราง sessions เป็นยอดรวมตั้งแต่เปิดห้อง ไม่ใช่ของ turn ล่าสุด (`agent/turn_usage.py:25`) · ต้องลบกับยอดของ turn ก่อนจึงได้ token ต่อ turn · ใน stream-json `input` รวม cache แล้ว แต่ใน state.db `input_tokens` คือเฉพาะส่วนที่ไม่ได้มาจาก cache | ใบเสร็จสะสมของโต๊ะ อยากรู้ว่าจานล่าสุดเท่าไรต้องเอายอดใหม่ลบยอดเก่า |
| `session_search` (ค้นห้องสนทนาเก่า) | tool ที่ค้นข้อความในทุก session ผ่านดัชนีค้นหาเต็มข้อความ (FTS) ของ state.db ทำให้ห้องใหม่หยิบข้อมูลจากห้องเก่ามาตอบได้ (`tools/session_search_tool.py:980`) · ใน image นี้ถูกซ่อนหลัง `tool_search` จึงมีรอบคุยกับ Claude เพิ่มและกิน token มาก | พนักงานเปิดสมุดบัญชีย้อนหลังหาว่าเคยมีลูกค้าสั่งเมนูนี้ที่โต๊ะไหน |
| เปิด SQLite แบบอ่านอย่างเดียว (`mode=ro`) | เปิดไฟล์ฐานข้อมูลด้วย URI `file:/opt/data/state.db?mode=ro` สคริปต์จะอ่านได้แต่เขียนไม่ได้ จึงไม่ทำให้ข้อมูลของ Hermes เสียแม้สคริปต์มีบั๊ก และอ่านพร้อมกับที่ Hermes เขียนได้เพราะ state.db ใช้โหมด WAL | ขอดูสมุดบัญชีผ่านกระจก อ่านได้ทุกหน้าแต่จับปากกาเขียนไม่ได้ |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [session (ห้องสนทนา)](23-first-chat.md) (บท 23) · [SQLite / state.db](21-first-boot.md) (บท 21) · [WAL (-wal / -shm)](21-first-boot.md) (บท 21) · [one-shot (--oneshot)](23-first-chat.md) (บท 23) · [prompt caching (cache_control)](32-message-json.md) (บท 32) · [cache write / cache read (ใน usage)](36-compression.md) (บท 36) · [stream-json (ใบบันทึกการทำงาน)](49-secretary-test.md) (บท 49) · [Tool Search / deferred tool (tool ที่เลื่อนไว้)](41-toolsets.md) (บท 41)
<!-- glossary:end -->
