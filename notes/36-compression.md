# บท 36: context compression และ caching

- Phase 3: Agent core · anatomy: `agent-loop` · shell: [CMD] (บางคำสั่งรันใน container ผ่าน `docker compose exec`)
- issue #78 · PR #80 · หน้าเว็บ `site/lessons/36-compression.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-14) กับ image v0.23.6 ด้วย **key ปลอม** · **ขั้นที่ 11 เรียก Claude จริง 2 ครั้ง และขั้นที่ 17 อีก 1 ครั้ง** (ใน cloud ตอบโดย mock server ตัวเลข cache จึงไม่ใช่ของ Anthropic)
> **ไฟล์ที่สร้างเอง:** `hermes-docker\lab36\budget.py`, `cache.py`, `markers.py`, `squeeze.py` · **ใช้ซ้ำ:** `hermes-docker\compose.dump.yaml` (บท 32)
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** ทุก turn Hermes ส่งทั้งแฟ้ม (tools + system prompt + ประวัติทั้งหมด) ไปใหม่ แฟ้มจึงหนาขึ้นเรื่อย ๆ · ก่อนส่ง **ContextCompressor** เช็กว่ายาวเกินเส้นไหม (ปกติ 50% ของหน้าต่าง แต่หน้าต่าง < 512K ใช้ 75%) ถ้าเกิน: กันหัวกับหางไว้ ให้ Claude เขียน**สรุปช่วงกลาง**แทน แล้วใช้ session เดิมต่อ · จากนั้นตัวแปะป้ายใส่ **`cache_control` ไม่เกิน 4 อัน** (system 2 ก้อน + 2 ข้อความท้าย) ให้ Anthropic จำส่วนต้นไว้ 5 นาทีหรือ 1 ชั่วโมง · คำขอถัดไปที่ส่วนต้นเหมือนเดิมจึงอ่านจาก cache (`cache=…(98%)` ใน agent.log) ถูกกว่าและเร็วกว่า

เส้นทางย่อ: คุณ → agent loop → เกินเส้น? → ย่อ → แปะป้าย cache → Claude → usage → state.db → คุณ

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** ทุกครั้งที่ลูกค้าสั่งเพิ่ม ร้านโทรหาที่ปรึกษา (Claude) แล้วอ่านแฟ้มลูกค้าให้ฟังตั้งแต่หน้าแรก · แฟ้มหนาเกินขีด ผู้ดูแลแฟ้มเขียนบันทึกสรุปแทนหน้ากลาง (compression) · และติดโพสต์อิท "หน้านี้เหมือนเมื่อกี้" ที่ปรึกษาจะข้ามไปฟังเฉพาะหน้าใหม่ (caching)

1. **สถานี 1 · คุณถามคำถามใหม่:** ทุกคำถามคือ turn ใหม่ และ Hermes จะส่งประวัติทั้งหมดไปด้วย (บท 27, 32) · *ร้านอาหาร:* ลูกค้าสั่งอาหารเพิ่ม
2. **สถานี 2 · agent loop รวมแฟ้ม:** tools + system prompt (บท 35) + ทุกข้อความของ session = แฟ้มที่หนาขึ้นทุก turn · *ร้านอาหาร:* หยิบแฟ้มลูกค้าที่หนาขึ้นเรื่อย ๆ
3. **สถานี 3 · ตัวย่อเช็กเส้น:** prompt_tokens ≥ threshold_tokens ? · model 1M → เส้น 500,000 · 200K → 150,000 · ส่วนใหญ่ยังไม่ถึง ก็ข้ามไปแปะป้ายเลย · *ร้านอาหาร:* ผู้ดูแลแฟ้มดูขีดบอกความหนาข้างแฟ้ม
4. **สถานี 4 · เกินเส้น: Claude เขียนสรุป:** กันหัว (system + 3 ข้อความแรก) และหาง (ล่าสุด) ส่งช่วงกลางให้ Claude สรุปในคำขอแยก แล้วประกอบใหม่ใน session เดิม · *ร้านอาหาร:* ให้คนเขียนบันทึกสรุปแทนหน้ากลางของแฟ้ม เก็บใบแรกกับใบล่าสุดไว้
5. **สถานี 5 · แปะป้าย cache_control:** system[0] (ชั้น stable) + system[1] + 2 ข้อความท้าย = 4 ป้าย · TTL 5m หรือ 1h ตามที่มา · *ร้านอาหาร:* ติดโพสต์อิท "หน้านี้เหมือนเมื่อกี้" 4 จุด
6. **สถานี 6 · Claude ตอบพร้อม usage:** รอบแรกเขียน cache · รอบถัดไปที่ส่วนต้นเหมือนเดิมอ่าน cache (ราคาราว 1 ใน 10) · *ร้านอาหาร:* ที่ปรึกษาจำหน้าที่เพิ่งฟังได้ ฟังแค่หน้าใหม่
7. **สถานี 7 · จดลง state.db + agent.log:** ตัวย่อจำ token ล่าสุด (ใช้เช็กเส้นรอบหน้า) · state.db จดรวมต่อ session · log มี write= / cache= · *ร้านอาหาร:* แคชเชียร์จดค่าโทรศัพท์ แยกส่วนที่ได้ส่วนลด
8. **สถานี 8 · คำตอบกลับถึงคุณ:** คำตอบเหมือนเดิม คุณไม่เห็นการย่อหรือ cache เลย นอกจากใน log และ state.db · *ร้านอาหาร:* ยกจานมาเสิร์ฟ ลูกค้าไม่รู้ว่าแฟ้มถูกย่อ

### สถานีทีละสถานี

1. **คุณถาม: turn ใหม่ = แฟ้มทั้งเล่ม**
   - โปรแกรมทำอะไร: model ไม่มีความจำ (บท 23) ทุก turn จึงส่งประวัติทั้งหมดไปใหม่ · คำถามที่ใช้ tool เรียก model 2 ครั้งใน turn เดียว
   - 🍜 ในร้านอาหาร: ทุกครั้งที่สั่งเพิ่ม ร้านอ่านแฟ้มให้ที่ปรึกษาฟังตั้งแต่หน้าแรก
   - เห็นได้ที่: Hands-on ขั้นที่ 11 · โค้ด: `hermes_cli/commands.py:118` (คำสั่ง `/compress` สำหรับย่อเอง)
   - ของที่ถืออยู่ในมือ:

   ```text
   hermes chat -q "What is today's date in UTC? ..."
   ```
2. **agent loop: แฟ้มหนาขึ้นทุก turn**
   - โปรแกรมทำอะไร: ก่อนส่งทุก turn `_preflight_compression()` ถามตัวย่อว่าต้องย่อไหม · ตัวเลข token มาจาก usage ของคำขอก่อน + ประมาณส่วนที่เพิ่ม
   - 🍜 ในร้านอาหาร: ผู้จัดการหยิบแฟ้มขึ้นมาก่อนโทร
   - เห็นได้ที่: แนวคิด 2.2 · โค้ด: `agent/turn_context_compaction.py:280`
   - ของที่ถืออยู่ในมือ:

   ```text
   prompt_tokens (จาก usage) + ประมาณข้อความใหม่ (ตัวอักษร ÷ 4)
   ```
3. **ตัวย่อ: ขีดบอกความหนา**
   - โปรแกรมทำอะไร: เส้น = หน้าต่าง × threshold (0.50) แต่หน้าต่าง < 512K ใช้อย่างน้อย 0.75 และไม่ต่ำกว่า 64,000 (หน้าต่างเล็กมากใช้ 85%) · หาง lean = 2.5% ของหน้าต่าง (10,000-25,000)
   - 🍜 ในร้านอาหาร: ขีดข้างแฟ้ม: เกินขีดเมื่อไรต้องย่อ
   - เห็นได้ที่: budget.py ขั้นที่ 7 · โค้ด: `agent/context_compressor.py:2641`
   - ของที่ถืออยู่ในมือ:

   ```text
   window 1,000,000 → compress at 500,000
   window   200,000 → compress at 150,000 (0.75)
   ```
4. **Claude เขียนสรุป (เฉพาะตอนเกินเส้น)**
   - โปรแกรมทำอะไร: หัว + หางเก็บไว้ ช่วงกลางส่งให้ Claude สรุปในคำขอแยก · สรุปขึ้นต้นด้วย `[CONTEXT COMPACTION — REFERENCE ONLY]` และมีข้อความผู้ใช้ทุกตัวอักษร · session id เดิม ข้อความเก่าติด `compacted=1`
   - 🍜 ในร้านอาหาร: คนเขียนบันทึกสรุปหน้ากลาง ใบสั่งจริงของลูกค้าแนบไว้ครบ
   - เห็นได้ที่: squeeze.py ขั้นที่ 17 · โค้ด: `agent/context_compressor.py:4953`
   - ของที่ถืออยู่ในมือ:

   ```text
   26 → 14 messages · has '333': True
   ```
5. **ตัวแปะป้าย: cache_control ≤ 4**
   - โปรแกรมทำอะไร: system[0] = ชั้น stable (บท 35) · system[1] = ที่เหลือของ system · อีก 2 ป้ายเลื่อนตามข้อความท้าย · TTL `auto`: คนพิมพ์ 1h (เริ่ม 5m ก่อน), งานอัตโนมัติ 5m
   - 🍜 ในร้านอาหาร: โพสต์อิท 4 แผ่นบอกว่าหน้าไหนเหมือนเมื่อกี้
   - เห็นได้ที่: cache.py ขั้นที่ 9, markers.py ขั้นที่ 13 · โค้ด: `agent/prompt_caching.py:469`
   - ของที่ถืออยู่ในมือ:

   ```text
   {'type': 'ephemeral'}            5 นาที
   {'type': 'ephemeral', 'ttl': '1h'}  1 ชั่วโมง
   ```
6. **Claude: เขียน cache แล้วอ่าน cache**
   - โปรแกรมทำอะไร: usage บอก `cache_creation_input_tokens` (เขียน) และ `cache_read_input_tokens` (อ่าน) · ส่วนต้นที่สั้นกว่าราว 1,024 token cache ไม่ได้
   - 🍜 ในร้านอาหาร: ที่ปรึกษาจำหน้าที่ฟังไปได้ 5 นาทีหรือ 1 ชั่วโมง
   - เห็นได้ที่: markers.py ขั้นที่ 13 · โค้ด: `agent/turn_usage.py:280`
   - ของที่ถืออยู่ในมือ:

   ```text
   รอบ 1 write=10211
   รอบ 2 cache=10211/10419 (98%)
   ```
7. **state.db + agent.log: หลักฐาน**
   - โปรแกรมทำอะไร: `session_model_usage` และ `sessions` เก็บ `cache_write_tokens` / `cache_read_tokens` · `input_tokens` ไม่รวมส่วนที่อ่านจาก cache
   - 🍜 ในร้านอาหาร: สมุดค่าโทรศัพท์แยกช่องส่วนลด
   - เห็นได้ที่: markers.py ขั้นที่ 13 · โค้ด: `persistence/sqlite/_schema_ddl.py:243`
   - ของที่ถืออยู่ในมือ:

   ```text
   calls=2 input=315 cache_write=10,211 cache_read=10,211
   ```
8. **คุณเห็นคำตอบ**
   - โปรแกรมทำอะไร: การย่อและ cache เกิดเงียบ ๆ ในเครื่อง · ถ้าอยากเห็น: `agent.log`, state.db หรือสั่ง `/compress --preview` ในหน้าแชต
   - 🍜 ในร้านอาหาร: ลูกค้าได้จานเดิม ไม่รู้ว่าแฟ้มถูกย่อ
   - เห็นได้ที่: Hands-on ขั้นที่ 11 · โค้ด: `agent/conversation_compression_manual.py:80`
   - ของที่ถืออยู่ในมือ:

   ```text
   Messages: 4 (1 user, 2 tool calls)
   ```

## 1. เป้าหมาย

- เข้าใจว่าทำไมต้องย่อบทสนทนา (context window) และทำไมต้อง cache (ส่งส่วนต้นซ้ำทุก turn)
- รู้ว่าเส้นเริ่มย่อคำนวณจาก threshold, ขนาดหน้าต่าง และพื้น 0.75 ยังไง และหางเก็บไว้เท่าไร
- รู้ขั้นตอนการย่อ: ตัด tool output เก่า → กันหัว/หาง → ให้ model เขียนสรุป → ประกอบใหม่ใน session เดิม
- รู้ว่าป้าย cache_control 4 อันอยู่ตรงไหน, TTL 5m/1h เลือกยังไง และอ่านตัวเลข cache ได้จาก log และ state.db

## 1.1 ความรู้ที่ต้องมีก่อน

บท 23 (state.db) · บท 24 (agent.log) · บท 27 (ส่งทั้งแฟ้มทุกครั้ง) · บท 30-31 (`python3 - < ไฟล์`, gateway) · บท 32 (dump, ช่อง system) · บท 34 (`DEFAULT_CONFIG`) · บท 35 (ชั้น stable)


## 2. เข้าใจก่อนลงมือ
### 2.1 ทำไมต้องย่อ และทำไมต้อง cache
model ไม่มีความจำ (บท 23) ทุก turn Hermes ส่ง **ทั้งแฟ้ม** = tools + system prompt + ประวัติทุกข้อความ (บท 32) แฟ้มจึงหนาขึ้นทุก turn · ปัญหา 2 ข้อ:

| ปัญหา | กลไกที่แก้ | ทำงานเมื่อไร | โค้ดหลัก |
|---|---|---|---|
| แฟ้มยาวจนเกินหน้าต่างของ model (context window) ส่งไม่ได้ | **context compression**: ย่อช่วงกลางเป็นสรุป 1 ข้อความ | เมื่อ token ของคำขอ ≥ เส้น `threshold_tokens` (นาน ๆ ครั้ง) | `ContextCompressor` `agent/context_compressor.py:2047` |
| ส่งส่วนต้นเดิมซ้ำทุก turn เสียเงินและเวลา | **prompt caching**: แปะป้าย `cache_control` ให้ provider จำส่วนต้น | ทุกคำขอที่ไปหา Anthropic (หรือ route ที่รองรับป้าย) | `apply_anthropic_cache_control()` `agent/prompt_caching.py:503` |
ทั้งสองอย่างดึงกันเอง: การย่อ**เปลี่ยน**ข้อความในแฟ้ม ส่วนต้นที่ cache ไว้ (หลังจุดที่เปลี่ยน) จึงใช้ไม่ได้ ต้องเขียน cache ใหม่ · Hermes จึงย่อ "นาน ๆ ครั้งแต่ก้อนใหญ่" และปิด micro-compaction (ย่อเล็ก ๆ ทุก turn) ไว้เป็นค่าตั้งต้น เพราะ "breaks the prompt-cache prefix EVERY turn" (`hermes_cli/config_defaults.py:609-613`)

### 2.2 เส้นเริ่มย่อ คำนวณยังไง
```text
ContextCompressor(model, threshold_percent=compression.threshold)       agent/context_compressor.py:2675
├ context_length      = หน้าต่างของ model (claude-sonnet-5-5 = 1,000,000)
├ threshold_percent   = threshold (0.50) แต่ถ้า window < 512K → อย่างน้อย 0.75     :2627, :1078-1079
├ threshold_tokens    = window × % แต่ไม่ต่ำกว่า 64,000                          :2641
│                       (ถ้าพื้น 64,000 สูงเกิน 85% ของ window ใช้ 85% แทน)
│                       (window = context_length − max_tokens ถ้าตั้ง max_tokens)
├ tail_token_budget   = lean: 2.5% ของ window ใน [10,000, 25,000]                 context_compressor_tail.py:26
│                       ไม่เกินครึ่งของ threshold_tokens (:23) และไม่เกิน 20% ของ window
└ max_summary_tokens  = 5% ของ window ไม่เกิน 10,000                              :2146
should_compress(prompt_tokens) = prompt_tokens ≥ threshold_tokens (และไม่ติด cooldown)  :2867, :2871
```
ตัวเลข `prompt_tokens` มาจาก `usage` ที่ Anthropic ส่งกลับในคำขอก่อนหน้า (`update_from_response()` `agent/turn_usage.py:203`) และก่อนส่ง turn ใหม่ Hermes ประมาณเพิ่มเอง (ตัวอักษร ÷ 4) ใน `_preflight_compression()` (`agent/turn_context_compaction.py:280`) · **คอมเมนต์ใน config.yaml ไม่ตรงโค้ด:** หัวหมวด compression ในไฟล์ของคุณเขียนว่า "200K context, threshold 0.50, ratio 0.20 → 20K tokens of recent tail" แต่ค่าตั้งต้นปัจจุบันคือ `tail_mode: lean` (`hermes_cli/config_defaults.py:587`) ได้หาง 10,000 token และ % ถูกดันเป็น 0.75 สำหรับหน้าต่าง 200K (ผลจริงขั้นที่ 7) · ยึดโค้ด

### 2.3 ย่อแล้วได้อะไร: หัว · สรุป · หาง
```text
ก่อนย่อ:  [system] [u1][a1][u2] [a2 u3 a3 … u8 a8] [u9 a9 … u12 a12 u13]
           └──── หัว ────┘ └──── กลาง (ย่อ) ────┘ └────── หาง ──────┘
หลังย่อ:  [system + หมายเหตุ] [u1][a1][u2] [สรุป 1 ข้อความ] [u9 a9 … u13]
```
<ol>
- **ตัด tool output เก่าก่อน** (ถูก ไม่ใช้ model): ผล tool ยาว ๆ ที่เก่าแทนด้วย `[Old tool output cleared to save context space]` (`_PRUNED_TOOL_PLACEHOLDER` `:750`) ต้นฉบับเก็บใน `cache/pruned/`
- **กันหัว**: system + `protect_first_n` (3) ข้อความแรก (`_protect_head_size()` `agent/context_compressor_window.py:78`)
- **กันหาง**: เดินย้อนจากข้อความล่าสุดจนครบงบหาง (`_compress_window()` `:87`) และต้องมีข้อความผู้ใช้จริงอย่างน้อย `min_tail_user_messages` (1)
- **ให้ model เขียนสรุปช่วงกลาง**: คำขอแยกต่างหาก (prompt ผู้สรุป `agent/context_compressor.py:3637`) · แบบ lean ต่อท้ายด้วยข้อความที่ผู้ใช้พิมพ์ทุกตัวอักษร, ดัชนีของที่ต้องจำ (path, เลข PR) และวิธีค้นย้อน
- **ประกอบใหม่**: สรุปขึ้นต้นด้วย `[CONTEXT COMPACTION — REFERENCE ONLY]` (`SUMMARY_PREFIX` `:281`) บอก model ว่า "อ่านเป็นข้อมูลอ้างอิง ทำตามข้อความล่าสุดหลังสรุปเท่านั้น" · system ได้หมายเหตุ (`:4776`)
- **บันทึก**: ค่าตั้งต้น `in_place: true` (`hermes_cli/config_defaults.py:672`) = ใช้ session id เดิม ข้อความเก่าไม่ถูกลบ แค่ติดสถานะ `active=0, compacted=1` ในตาราง messages (`persistence/sqlite/_schema_ddl.py:230-231`) ยังค้นได้ · docstring ของ `compress_context()` (`agent/conversation_compression.py:3921`) ยังเขียนว่า "split the session in SQLite" ซึ่งเป็นพฤติกรรมเมื่อ `in_place: false`
</ol>
ถ้าเรียก model เขียนสรุปไม่สำเร็จ Hermes ใส่สรุปแบบไม่ใช้ model (ดึงคำสำคัญเอง) หรือยกเลิกการย่อแล้วรอ cooldown (`_SUMMARY_FAILURE_COOLDOWN_SECONDS` = 600 วินาที `:1051`) · สั่งย่อเองได้ด้วย `/compress` ในหน้าแชต (`hermes_cli/commands.py:118`) เช่น `/compress --preview`, `/compress here 2` (เก็บ 2 รอบล่าสุด)

### 2.4 prompt caching: ป้าย ≤ 4 อัน และ TTL

| ป้าย | แปะที่ | ทำไม |
|---|---|---|
| 1 | `system[0]` = ชั้น stable ของบท 35 (`agent/system_prompt.py:843`) | แทบไม่เปลี่ยนตลอด session · Anthropic เรียงส่วนต้นเป็น tools → system → messages ป้ายนี้จึงครอบ tools ทั้งหมดด้วย |
| 2 | ท้าย `system[1]` (ชั้น context + volatile) | เปลี่ยนน้อยภายใน session |
| 3-4 | 2 ข้อความท้าย (ที่จบเป็นรอบแล้ว) | ป้ายเลื่อนตาม turn: รอบหน้าอ่าน cache ถึงจุดนี้ แล้วเขียนเพิ่มเฉพาะส่วนใหม่ |
ถ้าไม่มีชั้น stable แยก (เช่นคำขอทดลองใน cache.py) ใช้แบบเดิม system 1 + 3 ข้อความท้าย (`apply_anthropic_cache_control()` `:503`) · TTL: `{"type": "ephemeral"}` = 5 นาที, เติม `"ttl": "1h"` = 1 ชั่วโมง (`_build_marker()` `:119`) · `prompt_caching.cache_ttl: auto` (`hermes_cli/config_defaults.py:689`) เลือกตามที่มา: คนพิมพ์ (cli, tui, telegram, ...) = 1h, งานอัตโนมัติ (`MACHINE_PACED_SOURCES` `agent/prompt_caching.py:159`: subagent, cron, oneshot, api_server, ...) = 5m · **รายละเอียดที่ควรรู้:** แชตที่ได้ 1h เริ่มจริงที่ 5m ก่อน แล้วค่อยเลื่อนเป็น 1h เมื่อพบว่าคนเว้นช่วงนาน (`adaptive_start_tier()` `agent/prompt_cache_lifecycle/tier.py:40`) เพราะการเขียน cache แบบ 1h แพงกว่า (2 เท่าของราคา input เทียบกับ 1.25 เท่าของแบบ 5m ตามคอมเมนต์ `agent/prompt_caching.py:148-151`)
**docs ไม่ตรงโค้ด:** `website/docs/developer-guide/context-compression-and-caching.md:803-812` อธิบายแบบ "system_and_3" (system 1 ป้าย + ข้อความ 3 ป้าย) แต่คำขอจริงในขั้นที่ 13 มี system 2 ป้าย + ข้อความ 2 ป้าย ตรงกับ docstring ในโค้ด (`agent/prompt_caching.py:1-5`) · ยึดโค้ด

### 2.5 อ่านตัวเลข cache ที่ไหน

| ที่ | หน้าตา | ความหมาย |
|---|---|---|
| `hermes-data\logs\agent.log` | `API call #1: ... in=10318 ... write=10211`<br>`API call #2: ... cache=10211/10419 (98%)` | `write` = token ที่เขียน cache · `cache=อ่าน/ทั้งหมด` = สัดส่วนที่อ่านจาก cache (`agent/turn_usage.py:265-280`) |
| `state.db` ตาราง `session_model_usage` และ `sessions` | `input_tokens`, `cache_write_tokens`, `cache_read_tokens` | รวมต่อ session (`persistence/sqlite/_schema_ddl.py:165-166`, `:243`) · `input_tokens` ไม่รวมส่วนที่อ่านจาก cache |


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/36-compression.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b30`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **AIAgent (gateway) → ContextCompressor** (ก่อนส่งทุก turn: ยาวเกินเส้นไหม): `_preflight_compression()` `agent/turn_context_compaction.py:280` → `should_compress()` `:361` · เส้น = `threshold_tokens` `agent/context_compressor.py:2116`
   - ▶ ข้อมูลเข้า:
      ```text
      ข้อความทั้งหมด + token ล่าสุด
      ```
   - ◀ ข้อมูลออก:
      ```text
      ต้องย่อ / ไม่ต้อง
      ```
2. **ContextCompressor → Claude (เขียนสรุป)** (เกินเส้น: ส่งช่วงกลางให้ model เขียนสรุป): บทสนทนายาวขึ้นทุก turn เพราะ Hermes ส่งประวัติทั้งหมดไปทุกครั้ง พอใกล้เต็มหน้าต่าง Hermes ให้ model เขียนสรุปช่วงกลาง แล้วใช้สรุปนั้นแทน · *เปรียบเทียบ:* แฟ้มลูกค้าหนาเกินขีด ผู้ดูแลแฟ้มให้คนเขียนบันทึกสรุปหน้ากลาง
   - ▶ ข้อมูลเข้า:
      ```text
      ช่วงกลาง
      ```
   - ◀ ข้อมูลออก:
      ```text
      สรุป 1 ข้อความ
      ```
3. **Claude (เขียนสรุป) → AIAgent (gateway)** (ได้ข้อความชุดใหม่ที่สั้นลง (session เดิม)): `compress_context()` `agent/conversation_compression.py:3921` · `in_place: true` `hermes_cli/config_defaults.py:672` = id ของ session ไม่เปลี่ยน
   - ▶ ข้อมูลเข้า:
      ```text
      หัว + สรุป + หาง
      ```
   - ◀ ข้อมูลออก:
      ```text
      ข้อความชุดใหม่
      ```
4. **AIAgent (gateway) → apply_anthropic_cache_control()** (แปะป้าย cache ≤ 4 อัน): ส่วนต้นของคำขอซ้ำเดิมทุกรอบ Hermes จึงแปะป้ายให้ Anthropic จำไว้ 5 นาทีหรือ 1 ชั่วโมง · *เปรียบเทียบ:* แปะโพสต์อิท "หน้านี้เหมือนเมื่อกี้"
   - ▶ ข้อมูลเข้า:
      ```text
      คำขอที่ประกอบแล้ว
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำขอ + ป้าย cache_control
      ```
5. **apply_anthropic_cache_control() → api.anthropic.com/v1/messages** (POST /v1/messages): บท 32
   - ▶ ข้อมูลเข้า:
      ```text
      คำขอ + ป้าย
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำตอบ + usage
      ```
6. **api.anthropic.com/v1/messages → AIAgent (gateway)** (usage กลับมา: อัปเดตตัวนับ): `compressor.update_from_response()` `agent/turn_usage.py:203` · log `:280`
   - ▶ ข้อมูลเข้า:
      ```text
      usage
      ```
   - ◀ ข้อมูลออก:
      ```text
      ตัวนับของตัวย่อ
      ```
7. **AIAgent (gateway) → hermes-data\state.db (session_model_usage)** (จด token ลง state.db): `sessions.cache_read_tokens` `persistence/sqlite/_schema_ddl.py:165` · `session_model_usage` `:243`
   - ▶ ข้อมูลเข้า:
      ```text
      usage
      ```
   - ◀ ข้อมูลออก:
      ```text
      แถวใน state.db
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `compression.threshold` | float | สัดส่วนของหน้าต่างที่เริ่มย่อ (ถูกดันเป็น ≥ 0.75 ถ้าหน้าต่าง < 512K) | seed / คุณ | `ContextCompressor.__init__` | `/opt/data/config.yaml` | `hermes-data\config.yaml` บรรทัด 426 |
| `compression.tail_mode`, `protect_first_n`, `protect_last_n` | str / int | รูปแบบหาง (lean/legacy) และจำนวนข้อความที่กัน | `DEFAULT_CONFIG` / คุณ | `_compress_window()` | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| `prompt_caching.cache_ttl` | "auto" / "5m" / "1h" / "off" | อายุของ cache | `DEFAULT_CONFIG` (ในไฟล์เป็นคอมเมนต์) | `auto_cache_ttl_for_source()` | `/opt/data/config.yaml` | `hermes-data\config.yaml` บรรทัด 589 |
| `cache_control` | object `{"type": "ephemeral"[, "ttl": "1h"]}` | ป้ายในคำขอ ≤ 4 อัน | `build_prompt_cache_plan()` | Anthropic API | body ของ dump | `hermes-data\sessions\request_dump_*.json` |
| `usage.cache_creation_input_tokens` / `cache_read_input_tokens` | int | token ที่เขียน / อ่าน cache ในคำขอนั้น | Anthropic API | `agent/turn_usage.py` | - | - |
| `session_model_usage.cache_write_tokens` / `cache_read_tokens` | INTEGER | รวมต่อ session ต่อ model | agent loop | markers.py, `hermes insights` | `/opt/data/state.db` | `hermes-data\state.db` |
| ข้อความสรุป | message (role user หรือ assistant) | `[CONTEXT COMPACTION — REFERENCE ONLY]` + สรุป + ข้อความผู้ใช้ทุกตัวอักษร | `compress()` | model ใน turn ถัดไป | messages ใน state.db | `hermes-data\state.db` |
| `messages.active` / `compacted` | INTEGER 0/1 | ข้อความที่ถูกย่อแล้ว: `active=0, compacted=1` (ยังค้นได้) | compress_context (in_place) | session_search, resume | `/opt/data/state.db` | `hermes-data\state.db` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `agent/context_compressor.py:281`, `:750`, `:1078-1079`, `:2047`, `:2116`, `:2129`, `:2146`, `:2627`, `:2641`, `:2675`, `:2871`, `:3637`, `:4776`, `:4953`, `:5069`
- `agent/context_compressor_window.py:78`, `:87` · `agent/context_compressor_tail.py:26` · `agent/turn_context_compaction.py:280`, `:361` · `agent/conversation_compression.py:3921`
- `agent/prompt_caching.py:1-5`, `:119`, `:159`, `:314`, `:469`, `:503` · `agent/turn_request_assembly.py:108` · `agent/system_prompt.py:843` · `agent/prompt_cache_lifecycle/tier.py:40`
- `agent/turn_usage.py:203`, `:265-280` · `persistence/sqlite/_schema_ddl.py:165-166`, `:230-231`, `:243` · `hermes_cli/config_defaults.py:564`, `:587`, `:609-613`, `:672`, `:689` · `hermes_cli/commands.py:118`
- docs `website/docs/developer-guide/context-compression-and-caching.md` (ตรงกับโค้ดเรื่อง threshold, lean tail, in_place แต่หัวข้อ caching `:803-812` ยังเป็นแบบ system_and_3)

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · กล่อง 1-17 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `lab36\budget.py`, `cache.py`, `markers.py`, `squeeze.py` · ใช้แผ่นใส `compose.dump.yaml` ของบท 32 ซ้ำ · **ขั้นที่ 11 เรียก Claude จริง 2 ครั้ง และขั้นที่ 17 อีก 1 ครั้ง** · ต้องทำบท 32 (dump, ช่อง system), บท 34 (ค่าตั้งต้น) และบท 35 (3 ชั้นของ prompt) ก่อน

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องจนถึงขั้นที่ 17 ทำกับ Hermes ตัวจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```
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
4. **อธิบาย:** บท 11 · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** `Running` หรือ `Started`
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรงกับ compose.yaml อยู่แล้ว): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: หาค่าตั้งของการย่อใน config.yaml 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าการย่อบทสนทนาและ caching ตั้งไว้ที่ไหนในไฟล์ของคุณ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /n /i /c:"  threshold:" /c:"  target_ratio:" /c:"  protect_last_n:" /c:"  protect_first_n:" /c:"cache_ttl:" D:\hermes-learn\hermes-data\config.yaml
   ```
4. **อธิบาย:** `findstr` = หาข้อความในไฟล์ (บท 22) · `/n` = แสดงเลขบรรทัด · `/i` = ไม่สนตัวพิมพ์เล็ก/ใหญ่ (กันบั๊กของ findstr ที่หาหลายคำแล้วพลาดบางบรรทัด) · `/c:"..."` = หาข้อความนี้ทั้งก้อน (รวมช่องว่าง) ใส่ได้หลายตัว เจอตัวไหนก็แสดง · ช่องว่าง 2 ตัวหน้า `threshold:` ทำให้ได้เฉพาะ key ใต้หมวด `compression:` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 5 บรรทัด (เลขบรรทัดของคุณอาจต่างเล็กน้อยถ้าเคยแก้ไฟล์)
   **สรุปผลใน 1 ประโยค:** ไฟล์ config.yaml ของคุณตั้งตัวย่อไว้ 4 ค่า ส่วน cache ยังใช้ค่าตั้งต้น (บรรทัดยังเป็นคอมเมนต์)
   ```text
   426:  threshold: 0.50
   452:  target_ratio: 0.20
   457:  protect_last_n: 20
   509:  protect_first_n: 3
   589:#   cache_ttl: "auto"   # or pin "5m" / "1h" for every session, or "off"
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `426:` | เลขบรรทัดในไฟล์ (ได้จาก `/n`) | 🔀 ต่างได้ | ใช้กระโดดไปบรรทัดนั้นใน VS Code ด้วย Ctrl+G |
   | 2 | `threshold: 0.50` | เริ่มย่อเมื่อแฟ้มยาวถึง 50% ของหน้าต่าง model | ✅ ต้องเหมือน | ค่าในไฟล์ · หน้าต่างเล็กกว่า 512K จะถูกดันขึ้นเป็นอย่างน้อย 0.75 (ขั้นที่ 7) |
   | 3 | `target_ratio: 0.20` | ขนาดหางแบบเก่า = 20% ของเส้นเริ่มย่อ | ✅ ต้องเหมือน | ใช้เฉพาะ `tail_mode: legacy` · ค่าตั้งต้นคือ `lean` จึงไม่ได้ใช้ (`agent/context_compressor.py:2131-2135`) |
   | 4 | `protect_last_n: 20` | จำนวนข้อความล่าสุดขั้นต่ำที่ไม่ย่อ | ✅ ต้องเหมือน | หางจริงคุมด้วยจำนวน token เป็นหลัก (คอมเมนต์ `hermes_cli/config_defaults.py:588-589`) |
   | 5 | `protect_first_n: 3` | หัว: 3 ข้อความแรกต่อจาก system ไม่ถูกย่อ | ✅ ต้องเหมือน | ขั้นที่ 17 จะเห็นเป็นแถว `[1]-[3]` |
   | 6 | `#   cache_ttl` | ขึ้นต้นด้วย `#` = คอมเมนต์ Hermes ไม่อ่าน | ✅ ต้องเหมือน | จึงใช้ค่าตั้งต้น `auto` (5m หรือ 1h ตามที่มาของงาน ขั้นที่ 9) · ไม่มีบรรทัด `tail_mode` = ใช้ค่าตั้งต้น `lean` (บท 34) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีผลเลย = path ผิด หรือพิมพ์ช่องว่างหน้า `threshold:` ไม่ครบ 2 ตัว · `FINDSTR: Cannot open` = ไฟล์ไม่มี (บท 21)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → findstr (Windows) → hermes-data\config.yaml (compression:)
   - ① **CMD (cmd.exe) → findstr (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → findstr (Windows)
   - ② **findstr (Windows) → hermes-data\config.yaml (compression:)** (อ่านไฟล์ผ่าน bind mount): หมวด compression ใน config.yaml บอกว่าเมื่อไรให้ย่อบทสนทนาและเก็บข้อความล่าสุดไว้เท่าไร ส่วน prompt_caching บอกว่าให้ Claude จำส่วนต้นของคำขอไว้นานแค่ไหน · *เปรียบเทียบ:* เหมือนป้ายกฎในตู้เก็บแฟ้ม: แฟ้มหนาถึงไหนต้องย่อ
   - ③ **hermes-data\config.yaml (compression:) → CMD (cmd.exe)** (บรรทัดที่เจอขึ้นจอ): hermes-data\config.yaml (compression:) → CMD (cmd.exe)

#### ขั้นที่ 5: สร้างโฟลเดอร์ lab36

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab36
   ```
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab36`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab36 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab36`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 6: เขียน budget.py (คำนวณเส้นเริ่มย่อ)

1. **ทำไปเพื่ออะไร:** ให้โค้ดตัวจริงของ Hermes บอกว่าจะเริ่มย่อที่กี่ token
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab36\budget.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab36\budget.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # budget.py: คำนวณจุดที่ Hermes เริ่มย่อบทสนทนา ด้วยโค้ดตัวจริง (บท 36)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab36\budget.py
   # ไม่ส่งอะไรออกอินเทอร์เน็ต: แค่สร้าง ContextCompressor แล้วอ่านตัวเลข
   import sys

   sys.path.insert(0, "/opt/hermes")
   from hermes_cli.env_loader import load_hermes_dotenv
   from hermes_cli.config import load_config
   from agent.context_compressor import ContextCompressor

   load_hermes_dotenv()
   cfg = load_config()                           # config.yaml ทาบบน DEFAULT_CONFIG (บท 34)
   comp = cfg["compression"]
   model = cfg["model"]["default"]
   print("model:", model, "| provider:", cfg["model"].get("provider"))
   print("compression:", "enabled" if comp["enabled"] else "OFF", "| threshold:", comp["threshold"],
         "| tail_mode:", comp["tail_mode"], "| protect_first_n:", comp["protect_first_n"])
   print("prompt_caching:", cfg["prompt_caching"])
   for window in (None, 200_000, 64_000):        # None = ขนาดจริงของ model
       cc = ContextCompressor(model, threshold_percent=comp["threshold"], provider="anthropic",
                              quiet_mode=True, config_context_length=window)
       label = f"(ของ {model})" if window is None else "(สมมติ)"
       print(f"\nwindow {cc.context_length:>9,} tokens {label}")
       print(f"  threshold %   : {cc.threshold_percent:.2f}")
       print(f"  compress at   : {cc.threshold_tokens:>9,} tokens")
       print(f"  keep tail     : {cc.tail_token_budget:>9,} tokens")
       print(f"  summary max   : {cc.max_summary_tokens:>9,} tokens")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# budget.py ...` | คอมเมนต์: ทำอะไร รันยังไง และไม่ออกเน็ต | - |
   | 6-9 | `sys.path.insert / from ... import` | ดึงของจริง 3 ชิ้น | `load_hermes_dotenv()` (บท 33-34) · `load_config()` (บท 34) · `ContextCompressor` `agent/context_compressor.py:2047` |
   | 11-14 | `cfg = load_config() / comp = cfg["compression"]` | อ่านค่าตั้งหมวด `compression` ที่ใช้จริง (config.yaml ทาบบนค่าตั้งต้น) และชื่อ model | ค่าตั้งต้น `hermes_cli/config_defaults.py:564` · key ที่ไม่มีในไฟล์ เช่น `tail_mode` ได้จากที่นี่ |
   | 15-18 | `print(...)` | พิมพ์ค่าที่อ่านได้: เปิดอยู่ไหม, threshold, tail_mode, protect_first_n และหมวด `prompt_caching` | `hermes_cli/config_defaults.py:689` |
   | 19-21 | `for window in (None, 200_000, 64_000): cc = ContextCompressor(...)` | สร้างตัวย่อ 3 ตัว: ขนาดหน้าต่างจริงของ model และอีก 2 ขนาดสมมติ (`config_context_length` = บังคับขนาดหน้าต่าง) | `__init__` `:2675` ไม่เรียก model ไม่ต่อเน็ต |
   | 22-27 | `cc.threshold_percent / threshold_tokens / tail_token_budget / max_summary_tokens` | พิมพ์ 4 ตัวเลขที่ Hermes คำนวณ: % ที่ใช้จริง, จุดเริ่มย่อ, ขนาดหางที่เก็บไว้, ความยาวสรุปสูงสุด | `:2627`, `:2116`, `:2129`, `:2146` |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab36\budget.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab36\budget.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab36\budget.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab36\budget.py** (คุณวางโค้ดแล้ว Save): VS Code → lab36\budget.py

#### ขั้นที่ 7: รัน budget.py 📋

1. **ทำไปเพื่ออะไร:** เห็นตัวเลข 4 ตัวที่คุมการย่อ และเห็นว่า model หน้าต่างเล็กโดนปรับ % ขึ้นเป็น 0.75
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab36\budget.py
   ```
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container ทาง stdin (บท 30) · `-u hermes` = รันเป็น user hermes ให้อ่าน .env, state.db และไฟล์ใน hermes-data ได้ (บท 32) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6)
   **สรุปผลใน 1 ประโยค:** model ของคุณจะเริ่มย่อเมื่อแฟ้มยาวถึง 500,000 token ซึ่งไกลมาก ส่วน model หน้าต่างเล็กจะเริ่มย่อเร็วกว่าเป็นสัดส่วน
   ```text
   model: claude-sonnet-5-5 | provider: anthropic
   compression: enabled | threshold: 0.5 | tail_mode: lean | protect_first_n: 3
   prompt_caching: {'cache_ttl': 'auto', 'route_ttl_ceilings': {}}
   
   window 1,000,000 tokens (ของ claude-sonnet-5-5)
     threshold %   : 0.50
     compress at   :   500,000 tokens
     keep tail     :    25,000 tokens
     summary max   :    10,000 tokens
   
   window   200,000 tokens (สมมติ)
     threshold %   : 0.75
     compress at   :   150,000 tokens
     keep tail     :    10,000 tokens
     summary max   :    10,000 tokens
   
   window    64,000 tokens (สมมติ)
     threshold %   : 0.75
     compress at   :    54,400 tokens
     keep tail     :    10,000 tokens
     summary max   :     3,200 tokens
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `model: claude-sonnet-5-5 | provider: anthropic` | model และ provider ที่อ่านจาก config.yaml ของคุณ | ✅ ต้องเหมือน | เปลี่ยน model แล้วตัวเลขข้างล่างทั้งหมดเปลี่ยนตาม |
   | 2 | `tail_mode: lean` | หางแบบ lean (ค่าตั้งต้น) | ✅ ต้องเหมือน | ไม่ได้เขียนใน config.yaml จึงได้จาก `DEFAULT_CONFIG` (บท 34) |
   | 3 | `window 1,000,000 tokens` | หน้าต่าง = token สูงสุดที่ส่งได้ในคำขอเดียว | ✅ ต้องเหมือน | Hermes รู้จากตารางในโค้ด (`agent/model_metadata.py`) |
   | 4 | `compress at   :   500,000 tokens` | เส้นเริ่มย่อ = 1,000,000 × 0.50 | ✅ ต้องเหมือน | แฟ้มทั่วไปราว 10,000 token (ขั้นที่ 13) จึงยังห่างเส้นมาก |
   | 5 | `keep tail     :    25,000 tokens` | หาง: token ล่าสุดที่เก็บไว้ทุกตัวอักษรตอนย่อ | ✅ ต้องเหมือน | lean = 2.5% ของหน้าต่าง แล้วบีบให้อยู่ระหว่าง 10,000-25,000 |
   | 6 | `summary max   :    10,000 tokens` | สรุปยาวได้ไม่เกินเท่านี้ | ✅ ต้องเหมือน | 5% ของหน้าต่าง แต่ไม่เกิน 10,000 |
   | 7 | `threshold %   : 0.75` | หน้าต่าง 200K ถูกดัน % ขึ้นเป็น 0.75 | ✅ ต้องเหมือน | หน้าต่างเล็กกว่า 512K ใช้อย่างน้อย 0.75 (`agent/context_compressor.py:2627`) |
   | 8 | `compress at   :    54,400 tokens` | หน้าต่าง 64K: 0.75 × 64,000 = 48,000 ต่ำกว่าพื้น 64,000 จึงใช้ 85% = 54,400 | ✅ ต้องเหมือน | กันไม่ให้ model เล็กย่อถี่เกินไป (`:2641`) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `ModuleNotFoundError` = ลืมบรรทัด `sys.path.insert` · `the input device is not a TTY` = ลืม `-T` · `KeyError: 'default'` = config.yaml ไม่มี `model.default` (บท 22) · model ของคุณไม่ใช่ claude-sonnet-5-5 = ตัวเลขแถวแรกจะต่างไปตามหน้าต่างของ model นั้น
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab36\budget.py → docker compose (CLI) → python3 ใน container (user hermes) → ContextCompressor
   - ① **CMD (cmd.exe) → lab36\budget.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab36\budget.py
   - ② **lab36\budget.py → docker compose (CLI)** (compose รับ stdin): lab36\budget.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → ContextCompressor** (สร้างตัวย่อ 3 ขนาด): `ContextCompressor.__init__` `agent/context_compressor.py:2675`
   - ⑤ **ContextCompressor** (คำนวณเส้นและหาง): Hermes ไม่รอให้บทสนทนาเต็มหน้าต่าง มันขีดเส้นไว้ก่อน (ปกติครึ่งหนึ่ง) พอคำขอยาวเกินเส้นก็ย่อ และกันข้อความล่าสุดจำนวนหนึ่งไว้ไม่แตะ · *เปรียบเทียบ:* เหมือนแฟ้มลูกค้าที่มีขีดบอกความหนา พอเกินขีดก็ย่อหน้ากลางเป็นบันทึกสรุป เก็บหน้าล่าสุดไว้ตามเดิม
   - ⑥ **ContextCompressor → CMD (cmd.exe)** (ผลกลับมาที่จอ): ContextCompressor → CMD (cmd.exe)

#### ขั้นที่ 8: เขียน cache.py (ดูว่าป้าย cache ไปแปะตรงไหน)

1. **ทำไปเพื่ออะไร:** เรียกตัวแปะป้าย cache ของ Hermes กับบทสนทนาสมมติ โดยไม่ต้องเรียก Claude
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab36\cache.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab36\cache.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # cache.py: ดูว่า Hermes แปะป้าย cache_control ตรงไหนของบทสนทนา (บท 36)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab36\cache.py
   # ไม่ส่งอะไรออกอินเทอร์เน็ต: เรียกฟังก์ชันแปะป้ายกับบทสนทนาสมมติ
   import json
   import sys

   sys.path.insert(0, "/opt/hermes")
   from agent.prompt_caching import apply_anthropic_cache_control, auto_cache_ttl_for_source

   convo = [
       {"role": "system", "content": "You are Hermes ... (system prompt)"},
       {"role": "user", "content": "สวัสดี"},
       {"role": "assistant", "content": "สวัสดีครับ"},
       {"role": "user", "content": "วันนี้วันที่เท่าไร"},
       {"role": "assistant", "content": "วันที่ 14 ครับ"},
       {"role": "user", "content": "ขอบคุณ"},
   ]
   for ttl in ("5m", "1h"):
       sent = apply_anthropic_cache_control(convo, cache_ttl=ttl, native_anthropic=True)
       print(f"\ncache_ttl={ttl}")
       for i, m in enumerate(sent):
           c = m["content"]
           mark = c[-1].get("cache_control") if isinstance(c, list) else m.get("cache_control")
           text = c[-1]["text"] if isinstance(c, list) else c
           print(f"  [{i}] {m['role']:<9} {text[:22]:<22} {json.dumps(mark) if mark else '-'}")
   print("\ncache_ttl: auto → แต่ละที่มา (source)")
   for src in ("cli", "telegram", "oneshot", "cron", "subagent"):
       print(f"  {src:<9} {auto_cache_ttl_for_source(src)}")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# cache.py ...` | คอมเมนต์ | - |
   | 8 | `from agent.prompt_caching import ...` | ดึงฟังก์ชันแปะป้ายและตัวเลือก TTL ตัวจริง | `agent/prompt_caching.py:503`, `:164` |
   | 10-17 | `convo = [...]` | บทสนทนาสมมติ: system 1 + ข้อความ 5 (รูปแบบภายในแบบ OpenAI บท 32) | - |
   | 18-19 | `apply_anthropic_cache_control(convo, cache_ttl=ttl, native_anthropic=True)` | แปะป้ายแบบที่ใช้กับ Anthropic ตรง ลองทั้ง 5m และ 1h · ฟังก์ชันคืนสำเนา ไม่แก้ `convo` เดิม | docstring `:503-514` |
   | 21-25 | `for i, m in enumerate(sent): ...` | พิมพ์ทีละข้อความว่ามีป้าย `cache_control` ไหม (ข้อความ string ถูกแปลงเป็น list ของ text block ที่มีป้ายที่ block สุดท้าย) | `_apply_cache_marker()` `:59` |
   | 26-28 | `auto_cache_ttl_for_source(src)` | ถ้าตั้ง `cache_ttl: auto` แต่ละที่มา (source) ได้ TTL อะไร | `MACHINE_PACED_SOURCES` `:159` |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab36\cache.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: `del lab36\cache.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab36\cache.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab36\cache.py** (คุณวางโค้ดแล้ว Save): VS Code → lab36\cache.py

#### ขั้นที่ 9: รัน cache.py 📋

1. **ทำไปเพื่ออะไร:** เห็นกติกา "ป้ายไม่เกิน 4 อัน" และ TTL 5m / 1h
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab36\cache.py
   ```
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container ทาง stdin (บท 30) · `-u hermes` = รันเป็น user hermes ให้อ่าน .env, state.db และไฟล์ใน hermes-data ได้ (บท 32) · **prompt caching** (การให้ provider จำส่วนต้นของคำขอที่เหมือนเดิม แล้วคิดราคาถูกลงมากเมื่อส่งซ้ำ) ของ Anthropic ทำงานเมื่อคำขอมีป้าย `cache_control` · ป้ายหนึ่งอัน = "จำทุกอย่างตั้งแต่ต้นจนถึงตรงนี้" · ใส่ได้ไม่เกิน 4 อัน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่ต่อเน็ต
   **สรุปผลใน 1 ประโยค:** ป้าย cache ไปอยู่ที่ system 1 อัน + 3 ข้อความท้าย (รวม 4) และจะจำ 5 นาทีหรือ 1 ชั่วโมงขึ้นกับว่าใครสั่งงาน
   ```text
   
   cache_ttl=5m
     [0] system    You are Hermes ... (sy {"type": "ephemeral"}
     [1] user      สวัสดี                 -
     [2] assistant สวัสดีครับ             -
     [3] user      วันนี้วันที่เท่าไร     {"type": "ephemeral"}
     [4] assistant วันที่ 14 ครับ         {"type": "ephemeral"}
     [5] user      ขอบคุณ                 {"type": "ephemeral"}
   
   cache_ttl=1h
     [0] system    You are Hermes ... (sy {"type": "ephemeral", "ttl": "1h"}
     [1] user      สวัสดี                 -
     [2] assistant สวัสดีครับ             -
     [3] user      วันนี้วันที่เท่าไร     {"type": "ephemeral", "ttl": "1h"}
     [4] assistant วันที่ 14 ครับ         {"type": "ephemeral", "ttl": "1h"}
     [5] user      ขอบคุณ                 {"type": "ephemeral", "ttl": "1h"}
   
   cache_ttl: auto → แต่ละที่มา (source)
     cli       1h
     telegram  1h
     oneshot   5m
     cron      5m
     subagent  5m
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `cache_ttl=5m` | ชุดแรกสั่งให้จำ 5 นาที | ✅ ต้องเหมือน | ค่าที่ส่งให้ `apply_anthropic_cache_control()` ตรง ๆ |
   | 2 | `[0] system` | ป้ายที่ 1 อยู่ที่ system | ✅ ต้องเหมือน | บทสนทนาสมมติไม่มีชั้น stable จึงเป็นแบบ system 1 + 3 ข้อความท้าย (ของจริงในขั้นที่ 13 เป็น system 2 + 2) |
   | 3 | `[1] user` | `-` = ไม่มีป้าย | ✅ ต้องเหมือน | ข้อความเก่าไม่ต้องมีป้าย เพราะป้ายที่อยู่หลังกว่าครอบส่วนต้นทั้งหมดอยู่แล้ว |
   | 4 | `[3] user` | ป้ายที่ 2-4 อยู่ที่ 3 ข้อความท้าย | ✅ ต้องเหมือน | มีข้อความใหม่ทุก turn ป้ายจึงเลื่อนตามท้ายแฟ้มเสมอ |
   | 5 | `{"type": "ephemeral", "ttl": "1h"}` | ป้ายแบบจำ 1 ชั่วโมง (เติม `ttl`) | ✅ ต้องเหมือน | `_build_marker()` `agent/prompt_caching.py:119` · 5m ไม่ต้องเขียน ttl เพราะเป็นค่าตั้งต้นของ Anthropic |
   | 6 | `cli       1h` | คนพิมพ์คุยเองได้ 1h | ✅ ต้องเหมือน | คนพิมพ์ช้า ถ้าจำแค่ 5 นาทีอาจหมดอายุก่อนถามข้อถัดไป |
   | 7 | `oneshot   5m` | `hermes chat -q` ได้ 5m | ✅ ต้องเหมือน | งานอัตโนมัติยิงคำขอติด ๆ กัน 5m พอและถูกกว่า (`MACHINE_PACED_SOURCES` `:159`) · ขั้นที่ 11 ใช้ที่มานี้ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `ImportError` = พิมพ์ชื่อฟังก์ชันผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab36\cache.py → docker compose (CLI) → python3 ใน container (user hermes) → apply_anthropic_cache_control()
   - ① **CMD (cmd.exe) → lab36\cache.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab36\cache.py
   - ② **lab36\cache.py → docker compose (CLI)** (compose รับ stdin): lab36\cache.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → apply_anthropic_cache_control()** (แปะป้ายให้บทสนทนา): `apply_anthropic_cache_control()` `agent/prompt_caching.py:503`
   - ⑤ **apply_anthropic_cache_control()** (เลือกที่แปะ ≤ 4 ป้าย): ทุกครั้งที่ถาม Hermes ส่งทั้งแฟ้มไปใหม่ (บท 27) ส่วนต้นของแฟ้มเหมือนเดิมเกือบทั้งหมด จึงแปะป้ายบอก Claude ว่าจำส่วนนี้ไว้ ครั้งหน้าไม่ต้องอ่านใหม่ คิดเงินส่วนที่จำได้ถูกกว่ามาก · *เปรียบเทียบ:* เหมือนแปะโพสต์อิทที่หน้าแฟ้มว่า "หน้า 1-40 เหมือนเมื่อกี้" ที่ปรึกษาจะข้ามไปอ่านเฉพาะหน้าใหม่
   - ⑥ **apply_anthropic_cache_control() → CMD (cmd.exe)** (ผลกลับมาที่จอ): apply_anthropic_cache_control() → CMD (cmd.exe)

#### ขั้นที่ 10: เปิดสวิตช์ dump ด้วยแผ่นใสของบท 32

1. **ทำไปเพื่ออะไร:** ให้ Hermes เขียนสำเนาคำขอจริงลง hermes-data เพื่อดูว่าป้ายไปอยู่ตรงไหนจริง ๆ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose -f compose.yaml -f compose.dump.yaml up -d
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\compose.dump.yaml` (v1 (บท 32, ไม่เปลี่ยน)) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```yaml
   # compose.dump.yaml: แผ่นใสของบท 32 ใช้คู่กับ compose.yaml v4 (ไม่แก้ไฟล์หลัก)
   # เปิด: docker compose -f compose.yaml -f compose.dump.yaml up -d
   # ปิด: docker compose up -d
   services:
     hermes:
       environment:
         HERMES_DUMP_REQUESTS: "1"
   ```

4. **อธิบาย:** `-f` สองไฟล์ = ใช้ compose.yaml v4 แล้วทาบด้วยแผ่นใส (บท 31-32) · ไฟล์ `compose.dump.yaml` ทำไว้แล้วในบท 32 (ถ้าลบไปแล้ว ให้สร้างใหม่ด้วยเนื้อไฟล์ในกล่องนี้) · env เปลี่ยน compose จึง Recreate (รอราว 30 วินาที) · เปลี่ยนอะไร: container ใหม่ที่มี `HERMES_DUMP_REQUESTS=1` (ขั้นที่ 14 ปิด)
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Recreate
    Container hermes-learn-hermes-1 Recreated
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** `open compose.dump.yaml: The system cannot find the file specified.` = สร้างไฟล์ตามกล่องนี้ก่อน (`code compose.dump.yaml`) · undo: ขั้นที่ 14
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.dump.yaml → Docker Engine (WSL2) → AIAgent (gateway)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up 2 ไฟล์): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes-docker\compose.dump.yaml** (ทาบแผ่นใส): docker compose (CLI) → hermes-docker\compose.dump.yaml
   - ③ **hermes-docker\compose.dump.yaml → Docker Engine (WSL2)** (env ต่าง → Recreate): hermes-docker\compose.dump.yaml → Docker Engine (WSL2)
   - ④ **Docker Engine (WSL2) → AIAgent (gateway)** (gateway เริ่มใหม่พร้อมสวิตช์): `agent/turn_api_request.py:212-213`

#### ขั้นที่ 11: ถามคำถามที่ต้องใช้ tool (เรียก Claude จริง 2 ครั้ง) 📋

1. **ทำไปเพื่ออะไร:** ได้คำขอจริง 2 ก้อนต่อกัน: ก้อนแรกเขียน cache ก้อนที่สองอ่าน cache
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes chat -q "What is today's date in UTC? Run date -u with the terminal tool, then answer in one line."
   ```
4. **อธิบาย:** คำถามเดียวกับบท 32 · Claude ขอใช้ tool ก่อน (รอบ 1) แล้วตอบหลังได้ผล tool (รอบ 2) = 2 คำขอที่ส่วนต้นเหมือนกัน ห่างกันไม่กี่วินาที · `hermes chat -q` ที่ไม่มี TTY ถูกนับเป็นงานครั้งเดียว (source = `oneshot`, `hermes_cli/gateway_chat.py:192-194`, `:226`) ได้ TTL 5m · ถ้า CMD ของคุณให้ TTY กับ exec จะเป็น source `cli` ซึ่งได้ 1h แต่เริ่มที่ 5m ก่อน (`adaptive_start_tier()`) ป้ายในคำขอแรกจึงเป็น 5m เหมือนกัน · เปลี่ยนอะไร: session ใหม่ใน state.db และไฟล์ dump 2 ไฟล์ใน `hermes-data\sessions`
5. **ผลที่ควรเห็น:** บนเครื่องคุณ Claude ตอบวันที่จริง · ใน cloud คำตอบมาจาก mock server (key ปลอม) · บรรทัด Resume และ Session ตัดออก
   **สรุปผลใน 1 ประโยค:** Hermes ถาม Claude 2 รอบ: รอบแรก Claude ขอรัน date -u รอบสองตอบวันที่ และทั้งสองรอบมีส่วนต้นเหมือนกัน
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
   ...
   Messages:       4 (1 user, 2 tool calls)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `I will run date -u to check.` | ข้อความของ Claude รอบ 1 ก่อนขอใช้ tool | 🔀 ต่างได้ | ของคุณต่างได้ หรืออาจไม่มีบรรทัดนี้เลย |
   | 2 | `💻 $ date -u` | Hermes รัน tool terminal ตามที่ Claude ขอ | ✅ ต้องเหมือน | หลังบรรทัดนี้ Hermes ส่งคำขอรอบ 2 ซึ่งส่วนต้นเหมือนรอบ 1 = อ่านจาก cache ได้ (ขั้นที่ 13) |
   | 3 | `Today in UTC is the date printed by the terminal (mock reply).` | คำตอบสุดท้าย | 🔀 ต่างได้ | บนเครื่องคุณเป็นวันที่จริงจาก Claude · ใน cloud มาจาก mock server |
   | 4 | `Messages:       4 (1 user, 2 tool calls)` | session นี้มี 4 ข้อความ | ≈ ใกล้เคียง | user → assistant (ขอ tool) → tool (ผล) → assistant (คำตอบ) แบบเดียวกับบท 32 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `401` = key ผิด (บท 22) · ไม่มี `💻 $ date -u` = Claude ไม่ได้ใช้ tool ครั้งนี้ ถามซ้ำได้ (ขั้นที่ 13 จะเห็นคำขอแค่ 1 ก้อนต่อ session)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → AIAgent (gateway) → apply_anthropic_cache_control() → hermes-data\sessions\request_dump_*.json → api.anthropic.com/v1/messages → hermes-data\state.db (session_model_usage)
   - ① **CMD (cmd.exe) → AIAgent (gateway)** (hermes chat → gateway (บท 31)): CMD (cmd.exe) → AIAgent (gateway)
   - ② **AIAgent (gateway) → apply_anthropic_cache_control()** (รอบ 1: แปะป้ายก่อนส่ง): Hermes แบ่ง system prompt เป็น 2 ก้อนตามชั้นของบท 35: ก้อนแรกคือชั้น stable ที่แทบไม่เปลี่ยน แปะป้ายไว้ทั้งสองก้อน ถ้าวันหลังชั้นท้ายเปลี่ยน ก้อนแรกยังใช้ cache ได้ · *เปรียบเทียบ:* เหมือนแบ่งแฟ้มเป็นเล่มกฎร้านกับเล่มข่าววันนี้ ติดโพสต์อิทแยกกันทั้งสองเล่ม
   - ③ **apply_anthropic_cache_control() → hermes-data\sessions\request_dump_*.json** (dump คำขอรอบ 1): บท 32
   - ④ **AIAgent (gateway) → api.anthropic.com/v1/messages** (POST รอบ 1): AIAgent (gateway) → api.anthropic.com/v1/messages
   - ⑤ **AIAgent (gateway) → api.anthropic.com/v1/messages** (POST รอบ 2 (มี tool_result)): รอบสองส่งส่วนต้นเดิมเป๊ะ Claude จึงอ่านจาก cache แทนการอ่านใหม่ ส่วนที่อ่านจาก cache คิดเงินประมาณ 1 ใน 10 ของราคาปกติ
   - ⑥ **AIAgent (gateway) → hermes-data\state.db (session_model_usage)** (จด token ลง state.db): `agent/turn_usage.py:34` สะสม · ตาราง `session_model_usage`
   - ⑦ **AIAgent (gateway) → CMD (cmd.exe)** (คำตอบกลับมาที่จอ): AIAgent (gateway) → CMD (cmd.exe)

#### ขั้นที่ 12: เขียน markers.py (อ่านป้ายในคำขอจริง + ตัวเลข cache)

1. **ทำไปเพื่ออะไร:** รวม 3 หลักฐานไว้ในสคริปต์เดียว: ไฟล์ dump, state.db และ agent.log
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab36\markers.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab36\markers.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # markers.py: ดูป้าย cache_control ในคำขอจริง และ token ที่ cache ได้ (บท 36)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab36\markers.py
   import glob
   import json
   import sqlite3

   dumps = sorted(glob.glob("/opt/data/sessions/request_dump_*.json"))[-2:]
   for n, path in enumerate(dumps, 1):
       d = json.load(open(path, encoding="utf-8"))
       body = d["request"]["body"]
       hhmmss = path.split("_")[-2]
       print(f"\nคำขอที่ {n} (เวลา {hhmmss[:2]}:{hhmmss[2:4]}:{hhmmss[4:]}) session={d['session_id'][:14]}…")
       for i, part in enumerate(body["system"]):
           print(f"  system[{i}] {len(part['text']):>6,} chars  {part.get('cache_control', '-')}")
       for i, m in enumerate(body["messages"]):
           c = m["content"]
           blocks = c if isinstance(c, list) else [{"type": "text"}]
           marks = [f"{b['type']}:{'MARK' if 'cache_control' in b else '-'}" for b in blocks]
           print(f"  messages[{i}] {m['role']:<9} {' '.join(marks)}")
       print(f"  tools: {len(body['tools'])} ตัว, มีป้าย {sum('cache_control' in t for t in body['tools'])}")

   sid = json.load(open(dumps[-1], encoding="utf-8"))["session_id"]
   db = sqlite3.connect("file:/opt/data/state.db?mode=ro", uri=True)
   src, = db.execute("SELECT source FROM sessions WHERE id = ?", (sid,)).fetchone()
   print(f"\nsession source = {src}")
   for row in db.execute("SELECT api_call_count, input_tokens, cache_write_tokens, cache_read_tokens"
                         " FROM session_model_usage WHERE session_id = ?", (sid,)):
       print("calls={} input={:,} cache_write={:,} cache_read={:,}".format(*row))

   for line in open("/opt/data/logs/agent.log", encoding="utf-8", errors="replace"):
       if sid in line and "API call #" in line:
           print(line[11:19], line[line.index("API call #"):].split(" id=")[0].strip())
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# markers.py ...` | คอมเมนต์ | - |
   | 7 | `sorted(glob.glob(".../request_dump_*.json"))[-2:]` | หยิบไฟล์ dump 2 ไฟล์ล่าสุด (ชื่อไฟล์มีวันเวลา เรียงตามชื่อ = เรียงตามเวลา) | dump เขียนโดย `agent/turn_api_request.py:212-213` (บท 32) |
   | 8-12 | `for n, path in enumerate(dumps, 1): ...` | เปิดทีละไฟล์ อ่าน body ของคำขอ และพิมพ์เวลาจากชื่อไฟล์ | - |
   | 13-14 | `for i, part in enumerate(body["system"])` | ช่อง system ถูกแบ่งเป็นกี่ก้อน แต่ละก้อนยาวเท่าไรและมีป้ายไหม | `_apply_system_cache_markers()` `agent/prompt_caching.py:314` |
   | 15-19 | `for i, m in enumerate(body["messages"]) ...` | ทุก message: แต่ละ block (text, tool_use, tool_result) มีป้าย (MARK) หรือไม่ | - |
   | 20 | `sum('cache_control' in t for t in body['tools'])` | นับว่า tool มีป้ายไหม | `strip_anthropic_tool_cache_control()` `:417` |
   | 22-28 | `SELECT ... FROM session_model_usage WHERE session_id = ?` | อ่านแบบ mode=ro: session นี้มาจากไหน และรวม token ที่เขียน/อ่าน cache | ตาราง `persistence/sqlite/_schema_ddl.py:243` |
   | 30-32 | `for line in open(".../agent.log") ...` | หาบรรทัด `API call #` ของ session นี้ใน log ตัดเหลือเวลาและตัวเลข | `agent/turn_usage.py:280` ต่อท้ายด้วย `write=` / `cache=` (`:265-273`) |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab36\markers.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: `del lab36\markers.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab36\markers.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab36\markers.py** (คุณวางโค้ดแล้ว Save): VS Code → lab36\markers.py

#### ขั้นที่ 13: รัน markers.py 📋

1. **ทำไปเพื่ออะไร:** ยืนยันจากของจริงว่า: ป้ายอยู่ตรงไหน, รอบ 1 เขียน cache, รอบ 2 อ่าน cache
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab36\markers.py
   ```
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container ทาง stdin (บท 30) · `-u hermes` = รันเป็น user hermes ให้อ่าน .env, state.db และไฟล์ใน hermes-data ได้ (บท 32) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · **ตัวเลข token ใน cloud มาจาก mock server** บนเครื่องคุณเป็นตัวเลขจริงจาก Anthropic (ส่วนต้นจะราว 9,000-12,000 token) · ถ้ารันขั้นที่ 11 ซ้ำภายใน 5 นาที รอบ 1 จะเป็น `cache=` แทน `write=` เพราะยังจำอยู่
   **สรุปผลใน 1 ประโยค:** รอบ 1 Hermes เขียนส่วนต้นของคำขอลง cache แล้วรอบ 2 ส่วนต้นเดิมจึงอ่านจาก cache ได้ 98%
   ```text
   คำขอที่ 1 (เวลา 06:26:10) session=local-363b2c5a…
     system[0]  6,571 chars  {'type': 'ephemeral'}
     system[1]  4,808 chars  {'type': 'ephemeral'}
     messages[0] user      text:MARK
     tools: 18 ตัว, มีป้าย 0
   
   คำขอที่ 2 (เวลา 06:26:11) session=local-363b2c5a…
     system[0]  6,571 chars  {'type': 'ephemeral'}
     system[1]  4,808 chars  {'type': 'ephemeral'}
     messages[0] user      text:-
     messages[1] assistant text:MARK tool_use:-
     messages[2] user      tool_result:MARK
     tools: 18 ตัว, มีป้าย 0
   
   session source = oneshot
   calls=2 input=315 cache_write=10,211 cache_read=10,211
   06:26:10 API call #1: model=claude-sonnet-5-5 provider=anthropic in=10318 out=20 total=10338 latency=0.2s write=10211
   06:26:11 API call #2: model=claude-sonnet-5-5 provider=anthropic in=10419 out=20 total=10439 latency=0.2s cache=10211/10419 (98%)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `system[0]  6,571 chars  {'type': 'ephemeral'}` | ป้ายที่ 1: ชั้น stable ของ system prompt (บท 35) | ≈ ใกล้เคียง | ส่วนที่แทบไม่เปลี่ยน จึงคุ้มที่สุดที่จะ cache · จำนวนตัวอักษรของคุณต่างได้ |
   | 2 | `system[1]  4,808 chars` | ป้ายที่ 2: ชั้น context + volatile | ≈ ใกล้เคียง | ต่างได้ตาม SOUL.md, skills และ cwd ของคุณ |
   | 3 | `messages[0] user      text:MARK` | `MARK` = ข้อความนี้มีป้าย | ✅ ต้องเหมือน | รอบ 1 มีข้อความเดียว ป้ายรวมจึงเป็น 3 |
   | 4 | `tools: 18 ตัว, มีป้าย 0` | tool ไม่มีป้ายของตัวเอง | ≈ ใกล้เคียง | Anthropic เรียงส่วนต้นเป็น tools → system → messages ป้ายที่ system จึงครอบ tools ไปด้วย |
   | 5 | `messages[2] user      tool_result:MARK` | รอบ 2: ป้ายย้ายไป 2 ข้อความท้าย | ✅ ต้องเหมือน | ข้อความขอ tool กับผล tool ได้ป้าย ข้อความแรกไม่ต้องมีแล้ว (ป้ายรวม 4) |
   | 6 | `session source = oneshot` | ที่มาของ session | ✅ ต้องเหมือน | oneshot = จำ 5 นาที (ขั้นที่ 9) |
   | 7 | `calls=2 input=315 cache_write=10,211 cache_read=10,211` | ยอดรวมของ session ในตาราง `session_model_usage` | 🔀 ต่างได้ | `input` = เฉพาะ token ที่ไม่ได้มาจาก cache · ตัวเลขใน cloud มาจาก mock |
   | 8 | `write=10211` | รอบ 1 เขียนส่วนต้น 10,211 token ลง cache | 🔀 ต่างได้ | การเขียน cache แพงกว่าราคาปกติเล็กน้อย (5m = 1.25 เท่า, 1h = 2 เท่า ตามคอมเมนต์ `agent/prompt_caching.py:148-151`) |
   | 9 | `cache=10211/10419 (98%)` | รอบ 2 อ่านจาก cache 10,211 จาก 10,419 token | ≈ ใกล้เคียง | ส่วนที่อ่านจาก cache ถูกกว่าและเร็วกว่า · ตัวเลขของคุณต่าง แต่ % ควรสูง |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `IndexError: list index out of range` = ไม่มีไฟล์ dump (ขั้นที่ 10 ยังไม่เปิดสวิตช์) · `unable to open database file` = ลืม `-u hermes` · `cache_read=0` ทั้งที่มี 2 รอบ = ส่วนต้นสั้นกว่าขั้นต่ำที่ cache ได้ (Anthropic ราว 1,024 token) หรือ provider ไม่ใช่ Anthropic
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab36\markers.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\sessions\request_dump_*.json → hermes-data\state.db (session_model_usage) → hermes-data\logs\agent.log
   - ① **CMD (cmd.exe) → lab36\markers.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab36\markers.py
   - ② **lab36\markers.py → docker compose (CLI)** (compose รับ stdin): lab36\markers.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → hermes-data\sessions\request_dump_*.json** (อ่าน 2 ไฟล์ล่าสุด): python3 ใน container (user hermes) → hermes-data\sessions\request_dump_*.json
   - ⑤ **python3 ใน container (user hermes) → hermes-data\state.db (session_model_usage)** (อ่านแบบ mode=ro): `session_model_usage` `persistence/sqlite/_schema_ddl.py:243`
   - ⑥ **python3 ใน container (user hermes) → hermes-data\logs\agent.log** (หาบรรทัด API call ของ session นี้): `agent/turn_usage.py:280`
   - ⑦ **hermes-data\logs\agent.log → CMD (cmd.exe)** (ผลกลับมาที่จอ): hermes-data\logs\agent.log → CMD (cmd.exe)

#### ขั้นที่ 14: ปิดสวิตช์ dump (ถอดแผ่นใส)

1. **ทำไปเพื่ออะไร:** ไม่ให้ Hermes เขียนไฟล์ dump ทุกคำขอไปเรื่อย ๆ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** ไม่มี `-f compose.dump.yaml` = ใช้ compose.yaml v4 อย่างเดียว env ต่างจากตัวที่รัน จึง Recreate (บท 32 ขั้นที่ 16) · เปลี่ยนอะไร: container ใหม่ที่ไม่มีสวิตช์ (ไฟล์ compose.dump.yaml ยังอยู่)
5. **ผลที่ควรเห็น:** รอราว 30 วินาที
   ```text
    Container hermes-learn-hermes-1 Recreate
    Container hermes-learn-hermes-1 Recreated
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** ยังมีไฟล์ dump ใหม่เกิดขึ้นหลังจากนี้ = ยังใส่ `-f compose.dump.yaml` อยู่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up ไฟล์เดียว): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (env ต่าง → Recreate): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 15: ลบไฟล์ dump

1. **ทำไปเพื่ออะไร:** ไฟล์ dump มี system prompt และข้อความที่คุยทั้งหมด ไม่ควรเก็บไว้เกินจำเป็น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   del D:\hermes-learn\hermes-data\sessions\request_dump_*.json
   ```
4. **อธิบาย:** `del` = ลบไฟล์ (ไม่ผ่านถังขยะ) · `*` = ทุกไฟล์ที่ชื่อขึ้นต้นแบบนี้ · ลบหลังแปะผลขั้นที่ 13 แล้วเท่านั้น · key ใน dump ถูกปิดไว้แล้ว (บท 32) แต่ข้อความที่คุยไม่ถูกปิด · เปลี่ยนอะไร: ไฟล์ dump หาย (session และตัวเลข cache ใน state.db ยังอยู่)
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `Could Not Find ...` = ไม่มีไฟล์ให้ลบ (ลบไปแล้ว)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-data\sessions\request_dump_*.json
   - ① **CMD (cmd.exe) → hermes-data\sessions\request_dump_*.json** (ลบผ่าน bind mount): CMD (cmd.exe) → hermes-data\sessions\request_dump_*.json

#### ขั้นที่ 16: เขียน squeeze.py (ย่อบทสนทนายาวด้วยตัวย่อตัวจริง)

1. **ทำไปเพื่ออะไร:** เห็นการย่อเกิดขึ้นจริงโดยไม่ต้องคุยกับ Hermes นานเป็นชั่วโมง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab36\squeeze.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab36\squeeze.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # squeeze.py: ย่อบทสนทนายาวด้วย ContextCompressor ตัวจริง (บท 36)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab36\squeeze.py
   # เรียก Claude จริง 1 ครั้ง (ให้เขียนสรุป) ใช้ input ราว 9,000 token
   import sys

   sys.path.insert(0, "/opt/hermes")
   from hermes_cli.env_loader import load_hermes_dotenv
   from agent.context_compressor import ContextCompressor
   from agent.model_metadata import estimate_messages_tokens_rough

   load_hermes_dotenv()
   filler = "รายละเอียดการทดลอง " * 100
   msgs = [{"role": "system", "content": "You are Hermes."}]
   for i in range(1, 13):                        # 12 รอบถาม-ตอบ คำตอบยาว
       msgs.append({"role": "user", "content": f"ข้อ {i}: จดรหัส {i * 111} แล้วเขียนรายงานยาว ๆ"})
       msgs.append({"role": "assistant", "content": f"จดรหัส {i * 111} แล้ว รายงาน: {filler}"})
   msgs.append({"role": "user", "content": "รหัสของข้อ 3 คืออะไร"})

   cc = ContextCompressor("claude-sonnet-5-5", provider="anthropic", quiet_mode=True,
                          config_context_length=32_000)   # สมมติ model เล็ก ให้เห็นผลเร็ว
   before = estimate_messages_tokens_rough(msgs)
   print(f"before: {len(msgs)} messages, ~{before:,} tokens "
         f"(compress at {cc.threshold_tokens:,}, keep tail {cc.tail_token_budget:,})")
   out = cc.compress(msgs, current_tokens=before, force=True)    # force = แบบ /compress
   after = estimate_messages_tokens_rough(out)
   print(f"after : {len(out)} messages, ~{after:,} tokens")
   for i, m in enumerate(out):
       print(f"  [{i:>2}] {m['role']:<9} {str(m['content'])[:44]!r}")
   summary = next(m["content"] for m in out if "[CONTEXT COMPACTION" in str(m["content"]))
   print(f"\nsummary message: {len(summary):,} chars")
   print(" ", summary[summary.index("[CONTEXT COMPACTION"):][:60], "...")
   print("  has '333':", "333" in summary)
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# squeeze.py ...` | คอมเมนต์: บอกไว้ก่อนว่าเรียก Claude 1 ครั้ง | - |
   | 6-9 | `from agent.context_compressor import ContextCompressor ...` | ตัวย่อตัวจริง + ตัวนับ token แบบประมาณ (ตัวอักษร ÷ 4) | `estimate_messages_tokens_rough()` `agent/model_metadata.py` |
   | 12-17 | `filler = ... / for i in range(1, 13): ...` | สร้างบทสนทนาปลอม 26 ข้อความ: ทุกข้อให้จดรหัส แล้ว assistant ตอบยาว · ข้อความสุดท้ายถามรหัสของข้อ 3 (ซึ่งจะถูกย่อ) | - |
   | 19-20 | `ContextCompressor(..., config_context_length=32_000)` | สมมติ model หน้าต่างเล็ก 32K เพื่อให้หางสั้นและเห็นการย่อด้วยข้อความไม่มาก | หาง = `lean_tail_budget()` `agent/context_compressor_tail.py:26` ไม่เกิน 20% ของหน้าต่าง |
   | 24 | `cc.compress(msgs, current_tokens=before, force=True)` | ย่อจริง: เลือกหัว/กลาง/หาง → ส่งช่วงกลางให้ Claude เขียนสรุป → ประกอบใหม่ · `force=True` = เหมือน `/compress` คือไม่รอถึงเส้น | `compress()` `agent/context_compressor.py:4953` |
   | 25-28 | `for i, m in enumerate(out): ...` | พิมพ์ข้อความหลังย่อทีละแถว 44 ตัวอักษรแรก | - |
   | 29-32 | `summary = next(...)` | หาข้อความที่มีสรุป แล้วเช็กว่าสรุปยังมีรหัส 333 ของข้อ 3 | หัวสรุป `SUMMARY_PREFIX` `:281` |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab36\squeeze.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: `del lab36\squeeze.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab36\squeeze.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab36\squeeze.py** (คุณวางโค้ดแล้ว Save): VS Code → lab36\squeeze.py

#### ขั้นที่ 17: รัน squeeze.py (เรียก Claude จริง 1 ครั้งเพื่อเขียนสรุป) 📋

1. **ทำไปเพื่ออะไร:** เห็นหัว / สรุป / หาง และเห็นว่าข้อมูลในช่วงที่ถูกย่อยังอยู่ในสรุป
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab36\squeeze.py
   ```
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container ทาง stdin (บท 30) · `-u hermes` = รันเป็น user hermes ให้อ่าน .env, state.db และไฟล์ใน hermes-data ได้ (บท 32) · รอราว 10-30 วินาที (Claude เขียนสรุป) · เปลี่ยนอะไร: ไม่เปลี่ยน (ย่อในหน่วยความจำ ไม่ได้บันทึกลง state.db)
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · **สรุปใน cloud เขียนโดย mock server** บนเครื่องคุณ Claude เขียนสรุปจริง ความยาว summary และ token หลังย่อจะต่างไป แต่จำนวนข้อความและแถว [0]-[3], [5]-[13] ควรเหมือนกัน
   **สรุปผลใน 1 ประโยค:** 26 ข้อความถูกย่อเหลือ 14: หัวกับหางเก็บไว้ตามเดิม ช่วงกลาง 13 ข้อความกลายเป็นสรุป 1 ข้อความ และรหัสที่ผู้ใช้พิมพ์ยังอยู่ในสรุป
   ```text
   before: 26 messages, ~17,197 tokens (compress at 27,200, keep tail 6,400)
   after : 14 messages, ~8,175 tokens
     [ 0] system    'You are Hermes.\n\n[Note: Some earlier convers'
     [ 1] user      'ข้อ 1: จดรหัส 111 แล้วเขียนรายงานยาว ๆ'
     [ 2] assistant 'จดรหัส 111 แล้ว รายงาน: รายละเอียดการทดลอง ร'
     [ 3] user      'ข้อ 2: จดรหัส 222 แล้วเขียนรายงานยาว ๆ'
     [ 4] assistant '[CONTEXT COMPACTION — REFERENCE ONLY] Earlie'
     [ 5] user      'ข้อ 9: จดรหัส 999 แล้วเขียนรายงานยาว ๆ'
     [ 6] assistant 'จดรหัส 999 แล้ว รายงาน: รายละเอียดการทดลอง ร'
     [ 7] user      'ข้อ 10: จดรหัส 1110 แล้วเขียนรายงานยาว ๆ'
     [ 8] assistant 'จดรหัส 1110 แล้ว รายงาน: รายละเอียดการทดลอง '
     [ 9] user      'ข้อ 11: จดรหัส 1221 แล้วเขียนรายงานยาว ๆ'
     [10] assistant 'จดรหัส 1221 แล้ว รายงาน: รายละเอียดการทดลอง '
     [11] user      'ข้อ 12: จดรหัส 1332 แล้วเขียนรายงานยาว ๆ'
     [12] assistant 'จดรหัส 1332 แล้ว รายงาน: รายละเอียดการทดลอง '
     [13] user      'รหัสของข้อ 3 คืออะไร'
   
   summary message: 2,720 chars
     [CONTEXT COMPACTION — REFERENCE ONLY] Earlier turns were com ...
     has '333': True
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `before: 26 messages, ~17,197 tokens` | ก่อนย่อ: system + 12 รอบถาม-ตอบ + คำถามสุดท้าย | ✅ ต้องเหมือน | `~` = ประมาณจากจำนวนตัวอักษร ไม่ใช่ตัวนับของ Anthropic |
   | 2 | `compress at 27,200, keep tail 6,400` | สมมติหน้าต่าง 32,000: เส้นย่อ 85% = 27,200 · หาง 6,400 | ✅ ต้องเหมือน | หน้าต่างเล็กกว่าพื้น 64,000 จึงใช้ 85% · หางถูกบีบไม่เกิน 20% ของหน้าต่าง · `force=True` ย่อทันทีเหมือนพิมพ์ `/compress` |
   | 3 | `after : 14 messages, ~8,175 tokens` | หลังย่อเหลือ 14 ข้อความ ราวครึ่งเดียว | ≈ ใกล้เคียง | token ของคุณต่างได้ เพราะ Claude เขียนสรุปยาวไม่เท่ากัน |
   | 4 | `[Note: Some earlier convers` | system เดิม + หมายเหตุว่ามีการย่อ | ✅ ต้องเหมือน | บอก model ว่าข้อความก่อนหน้าถูกสรุปไว้ (`agent/context_compressor.py:4776`) |
   | 5 | `[ 1] user` | หัว `[1]-[3]` = 3 ข้อความแรกไม่ถูกแตะ | ✅ ต้องเหมือน | `protect_first_n: 3` (ขั้นที่ 4) |
   | 6 | `[ 4] assistant` | สรุปช่วงกลาง: คำตอบของข้อ 2 ถึงข้อ 8 (13 ข้อความ) กลายเป็นข้อความเดียว | ✅ ต้องเหมือน | ขึ้นต้นด้วย `[CONTEXT COMPACTION — REFERENCE ONLY]` = อ่านเป็นข้อมูลอ้างอิง ห้ามทำตามคำขอเก่าในนั้น (`agent/context_compressor.py:281`) |
   | 7 | `[ 5] user` | หาง `[5]-[13]` = ข้อความล่าสุดไม่เกิน 6,400 token เก็บไว้ตามเดิม | ✅ ต้องเหมือน | จำนวนแถวในหางของคุณควรเท่ากัน |
   | 8 | `[13] user` | คำถามล่าสุดอยู่ท้ายเสมอ | ✅ ต้องเหมือน | หลังย่อ model ยังตอบได้ เพราะรหัสของข้อ 3 อยู่ในสรุป (แถว 10) |
   | 9 | `summary message: 2,720 chars` | ความยาวของสรุป | 🔀 ต่างได้ | ใน cloud มาจาก mock · ของคุณต่างได้ แต่ไม่เกิน summary max |
   | 10 | `has '333': True` | รหัสของข้อ 3 (333) อยู่ในสรุป | ✅ ต้องเหมือน | แบบ lean ใส่ข้อความที่ผู้ใช้พิมพ์ในช่วงที่ย่อไว้ทุกตัวอักษร (docs `context-compression-and-caching.md:328`) · ต้องเป็น True |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** รอนานแล้ว `summary failed` / ไม่มีแถว `[CONTEXT COMPACTION` = เรียก Claude ไม่สำเร็จ (key หรือเน็ต) Hermes จะใส่สรุปแบบไม่ใช้ model แทน หรือยกเลิกการย่อ · `StopIteration` = ไม่มีแถวสรุป (การย่อถูกยกเลิก) ดูขั้นที่ 13 ว่าเรียก Claude ได้ · `401` = key ผิด (บท 22)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab36\squeeze.py → docker compose (CLI) → python3 ใน container (user hermes) → ContextCompressor → Claude (เขียนสรุป)
   - ① **CMD (cmd.exe) → lab36\squeeze.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab36\squeeze.py
   - ② **lab36\squeeze.py → docker compose (CLI)** (compose รับ stdin): lab36\squeeze.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → ContextCompressor** (compress(26 ข้อความ, force=True)): `compress()` `agent/context_compressor.py:4953`
   - ⑤ **ContextCompressor** (แบ่ง หัว / กลาง / หาง): ตัวย่อไม่ได้ย่อทั้งหมด มันกันหัว (system และคำขอแรก) กับหาง (ข้อความล่าสุด) ไว้ แล้วย่อเฉพาะช่วงกลาง · *เปรียบเทียบ:* เหมือนย่อแฟ้มโดยเก็บใบสั่งแรกกับใบล่าสุดไว้ แล้วเขียนบันทึกสรุปแทนหน้ากลาง
   - ⑥ **ContextCompressor → Claude (เขียนสรุป)** (ขอให้ Claude เขียนสรุปช่วงกลาง): การเขียนสรุปคือการเรียก model อีกหนึ่งครั้งแยกจากบทสนทนาหลัก คนละคำขอกัน จึงมีค่าใช้จ่ายของมันเอง
   - ⑦ **Claude (เขียนสรุป) → ContextCompressor** (ได้สรุปกลับมา ประกอบใหม่): `_assemble_compressed()` `:5069`
   - ⑧ **ContextCompressor → CMD (cmd.exe)** (ผลกลับมาที่จอ): ContextCompressor → CMD (cmd.exe)

#### ขั้นที่ 18: กลับไปที่ repo บทเรียน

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

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน** · **ลำดับ merge:** PR #76 (บท 35) → PR นี้ (บท 36) → PR ของบท 37 เพราะต่อ branch กันเป็นทอด

#### ขั้นที่ 19: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 36 ที่ยังอยู่ใน PR #80
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 80
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-ndlf0g` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 36 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-ndlf0g'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 20: เปิดเว็บบทเรียนดูบท 36

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/36-compression.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 21: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 80` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 22: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 80
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 23: merge บท 36

1. **ทำไปเพื่ออะไร:** รวมบท 36 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 80 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 36 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#80 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 24: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 36 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 25: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 36 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #80 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 26: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 27: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #80 ...`
6. **ถ้า error:** ไม่เห็น #80 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 28: ติด tag lesson-36

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-36 --target main --title "Lesson 36" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-36` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-36
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-36 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-36 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 29: build เว็บและ /v/36/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/36/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/36/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #78
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 30: ปิดเว็บบทเรียน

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

**(1) งบ token เป็นของจริง:** ห้องที่ Hermes หลายตัวคุยกันจะยาวเร็วมาก ทุกตัวต้องมีเส้นย่อของตัวเอง และควรวางข้อมูลที่ระบบเติมทุก turn ไว้ท้ายคำขอ ไม่แทรกกลาง เพื่อไม่ทำลาย cache · **(2) สรุปคือการเรียก model เพิ่ม:** มีค่าใช้จ่ายและล้มได้ ระบบที่รันยาวต้องรับมือกรณีสรุปล้ม (Hermes มี fallback + cooldown) · **(3) ข้อความเก่าไม่หาย:** in_place เก็บของเก่าไว้ใน state.db (active=0) ระบบองค์กรใช้ตรวจย้อนหลังได้แม้ model จะเห็นแค่สรุป · **(4) TTL ตามจังหวะงาน:** agent ที่ทำงานอัตโนมัติถี่ ๆ ใช้ 5m ส่วนงานที่คนคุยเว้นช่วงใช้ 1h ตรงกับที่ `auto` ของ Hermes เลือก

## 9. Quiz

model ของคุณมีหน้าต่าง 1,000,000 token และ `threshold: 0.50` Hermes เริ่มย่อเมื่อคำขอยาวกี่ token
   - 64,000
   - 250,000
   - **500,000**
   - 750,000
   (1,000,000 × 0.50 = 500,000 (หน้าต่าง ≥ 512K จึงไม่โดนพื้น 0.75) · ผล budget.py ขั้นที่ 7)
model หน้าต่าง 200,000 ทำไมเริ่มย่อที่ 150,000 ทั้งที่ตั้ง threshold 0.50
   - config.yaml ผิด
   - **หน้าต่างเล็กกว่า 512K ถูกดัน % เป็นอย่างน้อย 0.75**
   - Anthropic บังคับ
   - tail_mode เป็น legacy
   (`_effective_threshold_percent()` `agent/context_compressor.py:2627`)
หลังย่อ ข้อความไหนที่**ไม่ถูกแตะ**
   - ข้อความช่วงกลาง
   - ผล tool เก่า ๆ
   - ทุกข้อความ
   - **system + 3 ข้อความแรก และข้อความล่าสุดในงบหาง**
   (หัว `protect_first_n` + หาง `tail_token_budget` · squeeze.py แถว [0]-[3] และ [5]-[13])
ใน log เห็น `API call #2: ... cache=10211/10419 (98%)` หมายความว่าอะไร
   - **คำขอนี้อ่านส่วนต้น 10,211 token จาก cache จากทั้งหมด 10,419**
   - Hermes ย่อบทสนทนาไป 98%
   - เขียน cache ใหม่ 10,211 token
   - ส่งไม่สำเร็จ 2%
   (`agent/turn_usage.py:265-267`)
ทำไม Hermes ปิด micro-compaction (ย่อเล็ก ๆ ทุก turn) เป็นค่าตั้งต้น
   - ใช้ RAM มาก
   - Anthropic ไม่รองรับ
   - **ทุกครั้งที่ย่อ ข้อความเปลี่ยน ส่วนต้นที่ cache ไว้ใช้ไม่ได้ ต้องเขียน cache ใหม่ทุก turn**
   - ทำให้ session id เปลี่ยน
   (`hermes_cli/config_defaults.py:609-613`)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #80
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #80, tag `lesson-36`, `/v/36/` เปิดได้, ปิด issue #78

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋)
- ตัวเลข cache จริงจาก Anthropic (cloud ใช้ mock) และขนาดสรุปจริงของ squeeze.py ยังไม่ยืนยัน
- learner ที่ login แบบ OAuth token (บท 22) ได้ป้าย cache และตัวเลขเหมือน API key หรือไม่ ยังไม่ยืนยัน
- ยังไม่ได้ทดลองให้ agent ย่อเองกลางแชตจริง (ต้องคุยยาวหลายแสน token หรือใช้ `/compress` ในหน้าแชตแบบ interactive) บทนี้เรียก `compress()` ตรงแทน

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| context window (หน้าต่างของ model) | จำนวน token สูงสุดที่ model รับได้ในคำขอเดียว รวม tools, system prompt, ประวัติ และคำตอบที่จองไว้ claude-sonnet-5-5 มี 1,000,000 token ถ้าคำขอยาวเกินจะส่งไม่สำเร็จ | เหมือนจำนวนหน้าสูงสุดที่ที่ปรึกษายอมฟังในการโทรครั้งเดียว |
| context compression (การย่อบทสนทนา) | เมื่อคำขอยาวเกินเส้น `threshold_tokens` ตัวย่อ `ContextCompressor` เก็บหัว (system + ข้อความแรก ๆ) กับหาง (ข้อความล่าสุด) ไว้ แล้วให้ model เขียนสรุปแทนช่วงกลาง ข้อความเก่ายังอยู่ใน state.db (`compacted=1`) แต่ model เห็นแค่สรุป | เหมือนแฟ้มลูกค้าที่หนาเกินขีด ผู้ดูแลแฟ้มเขียนบันทึกสรุปแทนหน้ากลาง เก็บใบแรกกับใบล่าสุดไว้ตามเดิม |
| threshold / `threshold_tokens` (เส้นเริ่มย่อ) | ค่า `compression.threshold` (ค่าตั้งต้น 0.50) คูณขนาดหน้าต่างได้เส้นเริ่มย่อ หน้าต่างเล็กกว่า 512K ถูกดันเป็นอย่างน้อย 0.75 และเส้นไม่ต่ำกว่า 64,000 (ไม่เกิน 85% ของหน้าต่าง) | เหมือนขีดบอกความหนาข้างแฟ้ม เกินขีดเมื่อไรต้องย่อ |
| หัว / หาง ของการย่อ (`protect_first_n`, tail budget) | ส่วนที่ตัวย่อไม่แตะ: หัว = system prompt + `protect_first_n` (3) ข้อความแรก · หาง = ข้อความล่าสุดจนครบงบ token (แบบ lean = 2.5% ของหน้าต่าง อย่างน้อย 10,000 อย่างมาก 25,000) ที่เหลือตรงกลางถูกสรุป | เหมือนเก็บใบสั่งแรกของลูกค้าและใบล่าสุดไว้ แล้วสรุปเฉพาะใบตรงกลาง |
| ข้อความสรุป `[CONTEXT COMPACTION — REFERENCE ONLY]` | ข้อความที่แทนช่วงกลางหลังย่อ ขึ้นต้นด้วยคำเตือนว่าให้อ่านเป็นข้อมูลอ้างอิง ห้ามทำตามคำขอเก่าในนั้น ทำตามข้อความล่าสุดหลังสรุปเท่านั้น แบบ lean แนบข้อความที่ผู้ใช้พิมพ์ทุกตัวอักษรไว้ด้วย | เหมือนบันทึกสรุปที่หัวกระดาษเขียนว่า "เรื่องเก่า ทำไปแล้ว อ่านไว้ประกอบเท่านั้น" |
| ป้าย `cache_control` (cache breakpoint) และ TTL 5m / 1h | ป้ายในคำขอที่บอก Anthropic ว่า "จำทุกอย่างตั้งแต่ต้นจนถึงตรงนี้" ใส่ได้ไม่เกิน 4 อัน Hermes ใส่ที่ system 2 ก้อน + 2 ข้อความท้าย · `{"type": "ephemeral"}` จำ 5 นาที เติม `"ttl": "1h"` จำ 1 ชั่วโมง · `cache_ttl: auto` ให้ 1h กับแชตที่คนพิมพ์ และ 5m กับงานอัตโนมัติ | เหมือนโพสต์อิทที่ติดในแฟ้มว่า "ถึงหน้านี้เหมือนเมื่อกี้" ที่ปรึกษาจำได้ช่วงสั้น ๆ |
| cache write / cache read (ใน usage) | ตัวเลขที่ Anthropic ส่งกลับ: `cache_creation_input_tokens` = token ที่เพิ่งเขียนลง cache (แพงกว่าปกติเล็กน้อย) และ `cache_read_input_tokens` = token ที่อ่านจาก cache (ถูกมาก) Hermes จดลง `state.db` และ log เป็น `write=` / `cache=อ่าน/ทั้งหมด (%)` | เหมือนใบเสร็จค่าโทรที่แยกบรรทัด "ฟังครั้งแรก" กับ "ส่วนที่ได้ส่วนลดเพราะจำได้" |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [token ของ model (in / out)](23-first-chat.md) (บท 23) · [model ไม่มีความจำ (ส่งประวัติทุกครั้ง)](23-first-chat.md) (บท 23) · [prompt caching (cache_control)](32-message-json.md) (บท 32) · [system prompt](27-prompt-journey.md) (บท 27) · [3 ชั้นของ system prompt (stable / context / volatile)](35-prompt-soul.md) (บท 35) · [DEFAULT_CONFIG (ค่าตั้งต้นในโค้ด)](34-config-order.md) (บท 34) · [request dump (HERMES_DUMP_REQUESTS)](32-message-json.md) (บท 32)
<!-- glossary:end -->
