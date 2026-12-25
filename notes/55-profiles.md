# บท 55: profiles

- Phase 5: State · บทที่ 6 · anatomy: `config` · shell: [CMD] (Hermes ทำงานใน container ผ่าน `docker compose exec`) · [Container] ไม่ต้องเข้า
- issue #116 · PR #117 · หน้าเว็บ `site/lessons/55-profiles.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> ผลตัวอย่างเป็นผลจริงจาก cloud (2026-12-23) กับ image v0.23.6 · **cloud ไม่มี API key จริง จึงใช้ mock server แทน Claude**: โฟลเดอร์ ความจำ cron export และ log เป็นของจริง แต่คำตอบและตัวเลข token เป็นของ mock
> **เรียก Claude จริง 4 ครั้ง** · ท้ายบทแปะ `diff.md`, `tokens.md`, `score.md` ในข้อความเดียว · **ยังไม่ได้ทดสอบบน Windows**
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** 1 คำสั่งไปหา Hermes ตัวที่ถูก: **-p** บอกชื่อ (ไม่มีก็ดู **active_profile**) → **gateway** ตัวเดียวรับงานของทุกตัว → เปิด**บ้าน**ของตัวนั้น หยิบตัวตนและความจำ → **Claude** ตอบในบทบาทนั้น → **read_file** ยังอ่านไฟล์บ้านอื่นได้ เพราะ profile ไม่ใช่กำแพง → **export** แพ็กบ้านได้ทั้งหลัง → คุณดู **token** แล้วให้คะแนน

เส้นทางย่อ: -p → active_profile → gateway → บ้าน default / บ้านมะลิ → Claude → read_file → export → คะแนน

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** · ร้านเดียว มีพนักงานหลายคน · **เรียกชื่อ**พนักงาน (-p) หรือดู**ป้ายหน้าเคาน์เตอร์** (active_profile) · ผู้จัดการคนเดียวดูแลทุกคน (gateway) · **ล็อกเกอร์**ของแต่ละคนมีป้ายชื่อ สมุดจำ และสมุดนัด (บ้านของ profile) · หัวหน้าเชฟคนเดียวกัน (Claude) · ล็อกเกอร์**ไม่มีกุญแจ** ใครก็เปิดดูได้ (read_file) · กล่องย้ายของ (export)

1. **สถานี 1 · เรียกชื่อ:** -p lab55-barista บอกว่าคำสั่งนี้ไปหาใคร มีผลครั้งเดียว · *ร้านอาหาร:* เรียกชื่อพนักงาน
2. **สถานี 2 · ไม่เรียกชื่อก็ดูป้าย:** ไม่มี -p ก็อ่านไฟล์ active_profile ไม่มีไฟล์ = default · *ร้านอาหาร:* ป้ายหน้าเคาน์เตอร์
3. **สถานี 3 · ผู้จัดการคนเดียว:** gateway ตัวเดิมรับงานของทุก profile ไม่ต้อง restart ตอนเพิ่มตัวใหม่ · *ร้านอาหาร:* ผู้จัดการร้าน
4. **สถานี 4 · บ้านของ default:** คำถามเดิมแต่ไม่ใส่ -p มาที่นี่ ไม่มีเรื่องฟาร์มฟ้า จึงตอบไม่ทราบ · *ร้านอาหาร:* ล็อกเกอร์ของพนักงานคนเก่า
5. **สถานี 5 · บ้านของมะลิ:** หยิบ SOUL.md และ MEMORY.md ของมะลิใส่ prompt · *ร้านอาหาร:* ล็อกเกอร์ของมะลิ
6. **สถานี 6 · Claude ตอบ:** โมเดลเดียวกัน แต่ได้ตัวตนและความจำคนละชุด คำตอบจึงต่าง · *ร้านอาหาร:* หัวหน้าเชฟอ่านใบสั่งของแต่ละคน
7. **สถานี 7 · อ่านข้ามบ้าน:** มะลิอ่าน owner-note.txt ของ default ได้ เพราะทุกตัวเป็น user เดียวกัน · *ร้านอาหาร:* ล็อกเกอร์ไม่มีกุญแจ
8. **สถานี 8 · แพ็กทั้งบ้าน:** ตัด .env ออกให้ แต่ความจำและประวัติแชตติดไป · *ร้านอาหาร:* กล่องย้ายของ
9. **สถานี 9 · ให้คะแนน:** เทียบ a2 กับ a3 และเช็กกับดัก 4 จุด · *ร้านอาหาร:* บิลแยกรายการ

### สถานีทีละสถานี

1. **-p**
   - โปรแกรมทำอะไร: อ่านก่อนโหลดส่วนอื่น แล้วชี้ HERMES_HOME ไปที่บ้านนั้น
   - 🍜 ในร้านอาหาร: เรียกชื่อพนักงาน
   - เห็นได้ที่: ขั้นที่ 12, 14 · โค้ด: `hermes_cli/_parser.py:440` · `hermes_cli/main.py:431`
   - ของที่ถืออยู่ในมือ:

   ```text
   -p lab55-barista
   ```
2. **active_profile**
   - โปรแกรมทำอะไร: ค่าที่ค้างไว้จาก `profile use` ลืมสลับกลับ = สั่งผิดตัว
   - 🍜 ในร้านอาหาร: ป้ายหน้าเคาน์เตอร์
   - เห็นได้ที่: ขั้นที่ 25 · โค้ด: `hermes_cli/profiles.py:1954`
   - ของที่ถืออยู่ในมือ:

   ```text
   lab55-barista
   ```
3. **gateway**
   - โปรแกรมทำอะไร: process เดียว พักทีละตัวได้ด้วย `-p ชื่อ gateway stop`
   - 🍜 ในร้านอาหาร: ผู้จัดการร้าน
   - เห็นได้ที่: ขั้นที่ 35, 43 · โค้ด: `hermes_cli/profiles.py:1098`
   - ของที่ถืออยู่ในมือ:

   ```text
   Now serving · unserved
   ```
4. **บ้าน default**
   - โปรแกรมทำอะไร: คือ hermes-data ทั้งโฟลเดอร์ที่คุณใช้มาตลอด
   - 🍜 ในร้านอาหาร: ล็อกเกอร์ของคนเก่า
   - เห็นได้ที่: ขั้นที่ 15 · โค้ด: `hermes_constants.py:208`
   - ของที่ถืออยู่ในมือ:

   ```text
   USER.md · state.db
   ```
5. **บ้านมะลิ**
   - โปรแกรมทำอะไร: โครงเดียวกันแต่คนละชุด · โคลนได้ และความจำติดไปด้วย
   - 🍜 ในร้านอาหาร: ล็อกเกอร์ของมะลิ
   - เห็นได้ที่: ขั้นที่ 7, 23 · โค้ด: `hermes_cli/profiles.py:1340`
   - ของที่ถืออยู่ในมือ:

   ```text
   SOUL.md · MEMORY.md
   ```
6. **Claude**
   - โปรแกรมทำอะไร: ไม่รู้ว่ามีหลาย profile เห็นแค่ prompt ที่ได้รับ
   - 🍜 ในร้านอาหาร: หัวหน้าเชฟ
   - เห็นได้ที่: ขั้นที่ 14, 15 · โค้ด: `tools/memory_tool.py:38`
   - ของที่ถืออยู่ในมือ:

   ```text
   ฟาร์มฟ้า ☕ / ไม่ทราบ
   ```
7. **read_file**
   - โปรแกรมทำอะไร: ห้ามแค่ไฟล์รหัส เช่น `.env` ไฟล์อื่นอ่านข้ามได้ ข้อมูลลับต้องใช้ container แยกหรือ sandbox
   - 🍜 ในร้านอาหาร: ล็อกเกอร์ไม่มีกุญแจ
   - เห็นได้ที่: ขั้นที่ 21 · โค้ด: `agent/file_safety.py:545`
   - ของที่ถืออยู่ในมือ:

   ```text
   /opt/data/workspace/owner-note.txt
   ```
8. **export**
   - โปรแกรมทำอะไร: ไม่มี API key แต่มีประวัติแชตทุกข้อความ ตรวจก่อนส่ง
   - 🍜 ในร้านอาหาร: กล่องย้ายของ
   - เห็นได้ที่: ขั้นที่ 40 · โค้ด: `hermes_cli/profiles.py:2107`
   - ของที่ถืออยู่ในมือ:

   ```text
   lab55-barista/state.db
   ```
9. **คะแนน**
   - โปรแกรมทำอะไร: เฉลย 15 ข้อ ดูจากไฟล์จริงทั้งหมด
   - 🍜 ในร้านอาหาร: บิลแยกรายการ
   - เห็นได้ที่: ขั้นที่ 41 · โค้ด: `hermes_cli/stream_json.py:87`
   - ของที่ถืออยู่ในมือ:

   ```text
   tokens.md · score.md
   ```

## 1. เป้าหมาย: บทนี้จะได้เรียนรู้อะไร

**เรื่องที่จะเข้าใจ**

- profile = บ้าน 1 หลังของ Hermes 1 ตัว
- อะไรแยก (ตัวตน ความจำ แชต cron) และอะไรไม่แยก (gateway สิทธิ์ไฟล์)
- คำสั่งเลือกตัวจาก -p ก่อน แล้วค่อยดู active_profile

**สิ่งที่จะลงมือทำเป็น**

- สร้างผู้ช่วยตัวที่สองที่มีบุคลิกและความจำของตัวเอง
- โคลน สลับ พัก และเรียกกลับ
- ส่งออกเป็นไฟล์ และตรวจของส่วนตัวก่อนส่งให้คนอื่น
- ดู log แยกตาม profile

**ผลที่คาดว่าจะได้รับ: ทดลองแล้วจะเห็นอะไร และเอาไปใช้จริงยังไง**

| จากการทดลองในบทนี้ จะเห็นว่า | เอาไปใช้จริงยังไง |
|---|---|
| ขั้น 14 เทียบ 15: คำถามเดียวกัน มะลิรู้ default ไม่รู้ | แยกผู้ช่วยตามงานหรือลูกค้า ความจำไม่ปนกัน |
| ขั้น 21: อ่านไฟล์ข้ามกันได้ | ให้หลายตัวส่งงานต่อกันผ่านไฟล์ แต่ไม่ใช้เก็บความลับ |
| ขั้น 23: โคลนแล้วความจำติดไป | ทำแม่แบบผู้ช่วยได้ แต่ล้างความจำก่อนแจก |
| ขั้น 40: ไฟล์แพ็กมีประวัติแชต | ตรวจไฟล์สำรองก่อนส่งให้คนอื่นทุกครั้ง |

**🔀 การทดลองแบบเทียบ 2 ทางในบทนี้** (ทายก่อนรัน แล้วเทียบกับแบบหลัก): ขั้น 15 เทียบขั้น 14: ถาม default ด้วยคำถามเดียวกัน · ขั้น 37 เทียบขั้น 34: รออีก 2 นาทีแล้วดูว่านาฬิกาหยุดไหม

## 1.1 ความรู้ที่ต้องมีก่อน

บท 13 (bind mount), บท 25 (โฟลเดอร์ hermes-data), บท 34 (SOUL.md ใน system prompt), บท 50 (sessions), บท 51 (memory), บท 53 (cron)


## 2. ก่อนลงมือ: profile แยกอะไร และไม่แยกอะไร
### 2.1 profile คืออะไร
**profile** (โปรไฟล์) = Hermes อีกตัวในเครื่องเดียวกันที่มีโฟลเดอร์บ้านของตัวเอง · โปรแกรม Hermes มีชุดเดียว แต่ก่อนทำงานมันถามว่า "บ้านอยู่ไหน" (<a class="code-ref" data-path="hermes_constants.py" data-line="208" data-expect="def get_hermes_home">`get_hermes_home()`</a>) แล้วอ่านเขียนทุกอย่างในบ้านนั้น
| ของ | แยกไหม | อยู่ที่ไหน | โค้ด |
|---|---|---|---|
| ตัวตน `SOUL.md`, `config.yaml`, `.env` | ✅ แยก (API key และโมเดลถูกคัดลอกมาตอนสร้าง) | `profiles\<ชื่อ>\` | <a class="code-ref" data-path="hermes_cli/profile_provision.py" data-line="520" data-expect="def mirror_launch_credentials">hermes_cli/profile_provision.py:520</a> |
| ความจำ | ✅ แยก | `profiles\<ชื่อ>\memories\` | <a class="code-ref" data-path="tools/memory_tool.py" data-line="38" data-expect="def get_memory_dir">tools/memory_tool.py:38</a> |
| ห้องแชต, skill, cron, log | ✅ แยก | `state.db`, `skills\`, `cron\`, `logs\` | <a class="code-ref" data-path="hermes_cli/profiles.py" data-line="442" data-expect="def get_profile_dir">hermes_cli/profiles.py:442</a> |
| การ login และ subscription | 🔀 ใช้ร่วมกับ default (แยกได้ด้วย `--isolated-auth`) | ของ default | <a class="code-ref" data-path="hermes_cli/profile_provision.py" data-line="69" data-expect="share_auth: bool = True">hermes_cli/profile_provision.py:69</a> |
| gateway | ❌ ใช้ตัวเดียวร่วมกัน | process เดียวใน container | <a class="code-ref" data-path="hermes_cli/profiles.py" data-line="1098" data-expect="def profiles_to_serve">hermes_cli/profiles.py:1098</a> |
| สิทธิ์อ่านไฟล์ทั่วไป | ❌ ไม่แยก (ห้ามแค่ไฟล์รหัส เช่น `.env`) | ทุกตัวเป็น user `hermes` | <a class="code-ref" data-path="agent/file_safety.py" data-line="545" data-expect="def get_read_block_error">agent/file_safety.py:545</a> |
### 2.2 คำสั่งรู้ได้ยังไงว่าไปหาใคร
ดูตามลำดับ: (1) มี `-p ชื่อ` ไหม (2) มีไฟล์ `hermes-data\active_profile` ไหม (3) ไม่มีทั้งคู่ = default · ทำใน <a class="code-ref" data-path="hermes_cli/main.py" data-line="431" data-expect="def _apply_profile_override">`_apply_profile_override()`</a> ก่อนโหลดส่วนอื่นของ Hermes · แนะนำ `-p` เพราะมีผลแค่คำสั่งเดียว
### 2.3 profile กับ container แยกกัน ต่างกันยังไง
**หลาย profile** = หลายคนในร้านเดียว ประหยัด RAM และคุยผ่านไฟล์กันง่าย แต่เปิดลิ้นชักของกันได้ · **หลาย container** = คนละร้าน แยกไฟล์กันจริง แต่เปิดหลายระบบ · ข้อมูลที่ห้ามรั่วต้องใช้ container แยกหรือ sandbox (บท 44) ไม่ใช่ profile


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/55-profiles.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b68`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **hermes (CLI ใน container) → _apply_profile_override() (hermes_cli/main.py)** (① คำสั่งเข้ามาพร้อม -p): `scan_profile_flag()` `hermes_cli/_parser.py:440`
   - ▶ ข้อมูลเข้า:
      ```text
      argv
      ```
   - ◀ ข้อมูลออก:
      ```text
      ชื่อ profile
      ```
2. **_apply_profile_override() (hermes_cli/main.py) → hermes-data\active_profile** (② ไม่มี -p ค่อยดูไฟล์ active_profile): `_apply_profile_override()` `hermes_cli/main.py:431`
   - ▶ ข้อมูลเข้า:
      ```text
      ไฟล์
      ```
   - ◀ ข้อมูลออก:
      ```text
      ชื่อ profile
      ```
3. **_apply_profile_override() (hermes_cli/main.py) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)** (③ ชี้บ้าน (HERMES_HOME) ไปที่ profile นั้น): `get_profile_dir()` `hermes_cli/profiles.py:442`
   - ▶ ข้อมูลเข้า:
      ```text
      ชื่อ
      ```
   - ◀ ข้อมูลออก:
      ```text
      path ของบ้าน
      ```
4. **hermes (CLI ใน container) → gateway ตัวเดียว ดูแลทุก profile (multiplex)** (④ ส่งงานให้ gateway ตัวเดียวที่ดูแลทุกตัว): `profiles_to_serve()` `hermes_cli/profiles.py:1098`
   - ▶ ข้อมูลเข้า:
      ```text
      prompt
      ```
   - ◀ ข้อมูลออก:
      ```text
      งาน
      ```
5. **gateway ตัวเดียว ดูแลทุก profile (multiplex) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)** (⑤ อ่าน SOUL.md, config และความจำจากบ้านนั้น): `get_hermes_home()` `hermes_constants.py:208`
   - ▶ ข้อมูลเข้า:
      ```text
      path
      ```
   - ◀ ข้อมูลออก:
      ```text
      ตัวตน + ความจำ
      ```
6. **gateway ตัวเดียว ดูแลทุก profile (multiplex) → Claude (Anthropic API)** (⑥ ส่ง prompt ของตัวนั้น): gateway ตัวเดียว ดูแลทุก profile (multiplex) → Claude (Anthropic API)
   - ▶ ข้อมูลเข้า:
      ```text
      prompt
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำตอบ
      ```
7. **gateway ตัวเดียว ดูแลทุก profile (multiplex) → hermes-data\workspace\owner-note.txt** (⑦ tool อ่านไฟล์บ้านอื่นได้): `get_read_block_error()` `agent/file_safety.py:545` ห้ามแค่ไฟล์รหัส
   - ▶ ข้อมูลเข้า:
      ```text
      path
      ```
   - ◀ ข้อมูลออก:
      ```text
      เนื้อไฟล์
      ```
8. **gateway ตัวเดียว ดูแลทุก profile (multiplex) → profiles\lab55-barista\memories\MEMORY.md** (⑧ จดความจำลงบ้านตัวเอง): `get_memory_dir()` `tools/memory_tool.py:38`
   - ▶ ข้อมูลเข้า:
      ```text
      tool call
      ```
   - ◀ ข้อมูลออก:
      ```text
      บรรทัดใน MEMORY.md
      ```
9. **gateway ตัวเดียว ดูแลทุก profile (multiplex) → profiles\lab55-barista\logs\agent.log** (⑨ จด log ลงบ้านตัวเอง): gateway ตัวเดียว ดูแลทุก profile (multiplex) → profiles\lab55-barista\logs\agent.log
   - ▶ ข้อมูลเข้า:
      ```text
      ทุกขั้น
      ```
   - ◀ ข้อมูลออก:
      ```text
      บรรทัด log
      ```
10. **profiles\lab55-barista\memories\MEMORY.md → hermes-data\lab55\results\ (ผลทดลอง)** (⑩ export: ความจำและแชตติดไป .env ไม่ติด): `export_profile()` `hermes_cli/profiles.py:2118`
   - ▶ ข้อมูลเข้า:
      ```text
      บ้านทั้งหลัง
      ```
   - ◀ ข้อมูลออก:
      ```text
      ไฟล์เดียว
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| บ้านของ profile | โฟลเดอร์ | ทุกอย่างของ Hermes 1 ตัว | `hermes_cli/profiles.py:1340` | ทุกส่วนของ Hermes | `/opt/data/profiles/lab55-barista/` | `hermes-data\profiles\lab55-barista\` |
| `profile.yaml` | YAML | คำอธิบายหน้าที่ของตัวนี้ | `profile create --description` | Kanban ใช้เลือกคนรับงาน | `/opt/data/profiles/lab55-barista/profile.yaml` | `hermes-data\profiles\lab55-barista\profile.yaml` |
| `active_profile` | ข้อความ 1 บรรทัด | ตัวหลักเมื่อไม่ใส่ -p | `hermes_cli/profiles.py:1954` | `hermes_cli/main.py:431` | `/opt/data/active_profile` | `hermes-data\active_profile` |
| `multiplex_profiles` | bool | gateway ตัวเดียวดูแลทุก profile | `hermes_cli/gateway_multiplex_mode.py:195` (เขียนเองเมื่อมีตัวที่สอง) | `hermes_cli/profiles.py:1098` | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| `gateway.parked` | ไฟล์เครื่องหมาย | มีไฟล์ = ตัวนี้พักอยู่ | `-p ชื่อ gateway stop` | `hermes_cli/profiles.py:1090` | `/opt/data/profiles/lab55-barista/gateway.parked` | `hermes-data\profiles\lab55-barista\gateway.parked` |
| `MEMORY.md` ของ profile | Markdown | ความจำเฉพาะตัวนี้ | tool `memory` | `tools/memory_tool.py:38` | `/opt/data/profiles/lab55-barista/memories/MEMORY.md` | `hermes-data\profiles\lab55-barista\memories\MEMORY.md` |
| `barista.tar.gz` | tar + gzip | บ้านทั้งหลังยกเว้นไฟล์รหัส | `hermes_cli/profiles.py:2118` | `profile import` | `/opt/data/lab55/results/barista.tar.gz` | `hermes-data\lab55\results\barista.tar.gz` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `hermes_cli/profiles.py:48`, `:51`, `:442`, `:997`, `:1086`, `:1090`, `:1098`, `:1310`, `:1340`, `:1699`, `:1954`, `:2107`, `:2118`, `:2149`
- `hermes_cli/main.py:431` · `hermes_cli/_parser.py:440` · `hermes_cli/profile_cmd.py:87` · `hermes_constants.py:208`, `:415` · `tools/memory_tool.py:38` · `agent/file_safety.py:545` · `tools/file_tools_write_guards.py:444`
- `gateway/run_profile_reconcile.py:341`, `:627` · `hermes_cli/gateway_multiplex_served.py:109` · `hermes_cli/gateway_profile_lifecycle.py:155`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD หน้าต่างเดียวและ VS Code · ทุกกล่องอยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่วางเอง 8 ไฟล์ (รวม score.md และ diff.md) · ดูผลจากคำสั่ง `hermes` และไฟล์จริงทั้งหมด ไม่มีสคริปต์สรุป · ผลทดลองอยู่ใน `hermes-data\lab55\results\` · **เรียก Claude จริง 4 ครั้ง** · มีช่วงรอ cron 2 ครั้ง ครั้งละราว 2 นาที

### บทนี้มีหัวข้อใหญ่อะไรบ้าง

| หัวข้อใหญ่ | ทำเพื่ออะไร | กล่องที่ | เรียก Claude |
|---|---|---|---|
| เตรียมตัว: เปิด Hermes และที่เก็บผล | ให้ทุกการทดลองเริ่มจากจุดเดียวกัน และมีโฟลเดอร์เก็บหลักฐาน | 1-4 | ไม่เรียก |
| การทดลองที่ 1: สร้าง Hermes ตัวที่สองชื่อมะลิ (profile create) | เข้าใจว่า Hermes 1 ตัว = โฟลเดอร์บ้าน 1 หลัง และเพิ่มตัวใหม่ได้โดยไม่ต้องติดตั้งใหม่ | 5-9 | ไม่เรียก |
| การทดลองที่ 2: สอนมะลิตัวเดียว แล้วถามทั้งสองตัว (ความจำ) | เข้าใจว่าความจำและประวัติแชตแยกตามตัว โดยถามคำถามเดียวกันกับมะลิและ default | 10-18 | 3 ครั้ง |
| การทดลองที่ 3: ให้มะลิอ่านไฟล์ของ default (กำแพงกันไฟล์) | เข้าใจว่า profile แยกความจำและการตั้งค่า แต่ไม่ได้กันการอ่านไฟล์ข้ามตัว จึงใช้เก็บความลับไม่ได้ | 19-21 | 1 ครั้ง |
| การทดลองที่ 4: โคลนมะลิเป็นฝาแฝด (--clone-from) | เข้าใจว่าตอนโคลน อะไรติดไปและอะไรไม่ติดไป | 22-24 | ไม่เรียก |
| การทดลองที่ 5: สลับตัวหลัก แล้วสลับกลับ (profile use) | เข้าใจว่าการสลับค้างไว้ตลอด คำสั่งที่ไม่ใส่ `-p` จึงไปผิดตัวได้ถ้าลืมสลับกลับ | 25-28 | ไม่เรียก |
| การทดลองที่ 6: ตั้งนาฬิกาให้มะลิ แล้วพักเฉพาะมะลิ (cron และ gateway stop) | เข้าใจว่าแต่ละตัวมีสมุดนัดของตัวเอง แต่ใช้ gateway ตัวเดียวกัน และพักทีละตัวได้ | 29-38 | ไม่เรียก |
| การทดลองที่ 7: แพ็กมะลิเป็นไฟล์เดียว (profile export) | เข้าใจว่าไฟล์แพ็กมีข้อมูลส่วนตัวอะไรบ้าง ก่อนส่งให้คนอื่น | 39-40 | ไม่เรียก |
| ตรวจหลักฐานของการทดลองที่ 1-7 (log และ token) | ยืนยันจากไฟล์จริงว่าสิ่งที่เห็นเกิดขึ้นจริง และรู้ว่าเสีย token ไปกับขั้นไหน | 41-45 | ไม่เรียก |
| การทดลองที่ 8: ลบมะลิ แล้วกู้คืนจากไฟล์แพ็ก (profile delete และ import) | เข้าใจว่าการลบเอาไปทั้งบ้าน และพิสูจน์ว่าไฟล์แพ็กใช้เป็นไฟล์สำรองได้จริง | 46-49 | ไม่เรียก |
| คืนค่าให้ Hermes: เอาทุกอย่างที่เพิ่มในบทนี้ออก | ให้เหลือ Hermes ตัวหลักตัวเดียวเหมือนก่อนเริ่มบท ของที่ทดลองจะได้ไม่ไปกวนบทถัดไป (เหลือไฟล์ผลใน `lab55`, ห้องแชต a3 ของ default และบรรทัด `multiplex_profiles` ซึ่งปล่อยไว้ได้) | 50-52 | ไม่เรียก |
| ให้คะแนนตัวเองและส่งผล | เช็กว่าเข้าใจแต่ละการทดลองจริงไหม และส่งผลจาก Windows มาอัปเดตบท | 53-56 | ไม่เรียก |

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
| `chat` | ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต | เปิดห้องใหม่ และ**เสีย token** | 12 | `hermes_cli/stream_json.py:87` |
| `cron create` | ตั้งงานใหม่ลงสมุดนัด เหมือนตั้งนาฬิกาปลุก | เพิ่มงานใน `jobs.json` | 31 | `hermes_cli/cron.py:812` |
| `cron list` | ดูงานทั้งหมดที่ตั้งไว้ และนัดครั้งถัดไป (มองไปข้างหน้า) | ดูอย่างเดียว | 32 | `hermes_cli/cron.py:180` |
| `cron runs` | ดูประวัติว่างานเคยทำรอบไหนบ้าง สำเร็จหรือพัง (มองย้อนหลัง) | ดูอย่างเดียว | 34 | `hermes_cli/cron.py:345` |
| `sessions list` | ดูรายชื่อห้องแชต พร้อม id ของแต่ละห้อง | ดูอย่างเดียว | 17 | `hermes_cli/sessions_cmd.py:1491` |
| `profile list` | ดูรายชื่อ Hermes ทุกตัวในเครื่องนี้ ◆ คือตัวที่ใช้อยู่ | ดูอย่างเดียว | 5 | `hermes_cli/profile_cmd.py:108` |
| `profile` | ถามว่าตอนนี้คำสั่ง hermes ของคุณทำงานกับตัวไหน | ดูอย่างเดียว | 27 | `hermes_cli/profile_cmd.py:87` |
| `profile create` | สร้าง Hermes ตัวใหม่ในเครื่องเดิม มีบ้านของตัวเอง | สร้างโฟลเดอร์ใน `profiles` | 6 | `hermes_cli/profile_cmd.py:211` |
| `profile use` | เลือกว่าคำสั่งที่**ไม่ใส่** `-p` จะไปหาตัวไหน ค่านี้ค้างไว้จนกว่าจะสลับกลับ | เขียนหรือลบไฟล์ `active_profile` | 25 | `hermes_cli/profile_cmd.py:166` |
| `profile export` | แพ็กบ้านของ Hermes ตัวหนึ่งเป็นไฟล์เดียว | สร้างไฟล์ `.tar.gz` บ้านเดิมไม่เปลี่ยน | 39 | `hermes_cli/profile_cmd.py:485` |
| `profile import` | แตกไฟล์ที่ export ไว้กลับมาเป็น Hermes 1 ตัว | สร้างโฟลเดอร์ใน `profiles` | 48 | `hermes_cli/profiles.py:2149` |
| `profile delete` | ลบ Hermes ตัวนั้นทั้งบ้าน กู้คืนไม่ได้ถ้าไม่ได้ export ไว้ | ลบโฟลเดอร์ใน `profiles` | 46 | `hermes_cli/profile_cmd.py:296` |
| `gateway stop` | พักงานเฉพาะตัวที่ระบุหลัง `-p` ตัวอื่นทำงานต่อ | สร้างไฟล์ `gateway.parked` ในบ้านของตัวนั้น | 35 | `hermes_cli/gateway_profile_lifecycle.py:155` |
| `gateway start` | เรียกตัวที่พักไว้กลับมาทำงาน | ลบไฟล์ `gateway.parked` | 38 | `hermes_cli/profiles.py:1090` |

### ค่าและตัวเลือกที่พิมพ์ต่อท้ายคำสั่ง

คำที่ขึ้นต้นด้วย `--` คือตัวเลือก คำที่ตามมาคือค่าที่เลือก เช่น `--limit 3` = จำกัดแค่ 3 · `-T` = ไม่ต้องเปิดหน้าจอโต้ตอบ ใช้ทุกกล่อง

| ค่า | แปลว่า | เจอครั้งแรกในขั้นที่ |
|---|---|---|
| `mkdir` | สร้างโฟลเดอร์ | 4 |
| `--description "coffee shop helper"` | คำอธิบายสั้น ๆ ว่าตัวนี้เก่งเรื่องอะไร ไว้ให้คนและ Hermes ตัวอื่นอ่าน | 6 |
| `findstr` | คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows) | 8 |
| `-p lab55-barista` | เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default) | 12 |
| `--format stream-json` | ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token | 12 |
| `type` | พิมพ์เนื้อไฟล์ขึ้นจอ | 13 |
| `--all` | รวมห้องที่สั่งจากไฟล์ (oneshot) ด้วย ปกติถูกซ่อน | 17 |
| `--clone-from lab55-barista` | ถอดแบบจาก lab55-barista: คัดลอก config, API key, SOUL.md, skill และ**ความจำ** แต่ไม่เอาห้องแชต | 22 |
| `-p lab55-twin` | เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default) | 24 |
| `"every 1m"` | ทำซ้ำทุก 1 นาที (m = นาที, h = ชั่วโมง) | 31 |
| `--no-agent` | ไม่ใช้ Claude รันแค่โปรแกรม จึงไม่เสีย token | 31 |
| `--deliver local` | ผลของงานเก็บเป็นไฟล์ในเครื่องอย่างเดียว ไม่ส่งไปไหน | 31 |
| `-o /opt/data/lab55/results/barista.tar.gz` | ชื่อไฟล์ปลายทาง (o = output) เป็น path ใน container | 39 |
| `\|` | ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ | 40 |
| `grep` | คัดเฉพาะบรรทัดที่มีคำที่หา | 40 |
| `-F` | หาคำตรงตัวตามที่พิมพ์ | 42 |
| `/c:"..."` | หาทั้งวลีที่มีเว้นวรรค | 45 |
| `--yes` | ตอบตกลงไว้ล่วงหน้า ไม่ต้องพิมพ์ชื่อยืนยัน | 46 |

### แต่ละตัวเลือกใส่ค่าอะไรได้บ้าง

รวมค่าที่บทนี้ไม่ได้ใช้ด้วย เผื่อเอาไปปรับเอง · ค่าที่มีคำว่า "ชื่อ" "เลข" หรือ `< >` ให้แทนด้วยของคุณ

| ตัวเลือก | ค่าที่ใส่ได้ | แปลว่า | โค้ด |
|---|---|---|---|
| `แบบของ profile create` | `ไม่ใส่อะไร` | ตัวใหม่เริ่มสะอาด ได้ API key ค่าโมเดล และ skill ที่มากับ image ส่วนการ login ใช้ร่วมกับ default | `hermes_cli/profiles.py:1340` |
|  | `--clone-from <ชื่อ>` | ถอดแบบ config, SOUL.md, skill และความจำจากตัวนั้น |  |
|  | `--description "..."` | เพิ่มคำอธิบายหน้าที่ |  |
| `เวลาของงาน (schedule)` | `"every 30m", "every 2h", "every 1d"` | ทำซ้ำทุก 30 นาที, 2 ชั่วโมง, 1 วัน | `cron/jobs.py:791` |
|  | `"30m"` | เหมือน `every 30m` (ทำซ้ำ) |  |
|  | `"in 30m"` | ครั้งเดียวในอีก 30 นาที |  |
|  | `"every monday 9am"` | ทุกวันจันทร์ 9 โมง |  |
|  | `"weekdays at 9am"` | จันทร์ถึงศุกร์ 9 โมง |  |
|  | `"2026-12-31T14:00:00"` | ครั้งเดียว ตามวันเวลาที่ระบุ |  |
|  | `"0 9 * * *"` | แบบ cron 5 ช่อง: นาที ชั่วโมง วันที่ เดือน วันในสัปดาห์ (0 = อาทิตย์) |  |
| `--deliver` | `local` | เก็บในเครื่อง ไม่ส่งไปไหน | `cron/scheduler_delivery.py:968` |
|  | `bot-chat` | ห้องแชตประจำของ Hermes (เสีย token) |  |
|  | `bot-chat:<ชื่อ profile>` | ห้องแชตประจำของ Hermes อีกตัวในเครื่องเดียวกัน |  |
|  | `origin` | ส่งกลับไปที่แชตซึ่งสั่งตั้งงานนี้ |  |
|  | `matrix, telegram, discord, slack, signal, mattermost, sms, email, dingtalk, feishu, wecom, weixin, bluebubbles, qqbot, whatsapp, whatsapp_cloud` | ส่งไปห้องหลักของแอปนั้น (ต้องต่อแอปไว้ก่อน · plugin เพิ่มแอปอื่นได้) |  |
|  | `telegram:<เลขห้อง>` | ส่งไปห้องที่ระบุในแอปนั้น |  |
|  | `room:<id ห้อง>` | โพสต์ลงห้องกลุ่ม (Group Chat) ของ Hermes |  |
|  | `all` | ทุกแอปที่ต่อและตั้งห้องหลักไว้ (ไม่รวม bot-chat) |  |
|  | `inbox` | กล่องจดหมายในแอป Hermes เฉพาะงานที่ใช้ Claude |  |
|  | `หลายที่พร้อมกัน` | คั่นด้วย `,` เช่น `telegram,bot-chat` |  |
| `chat --format` | `text` | คำตอบเป็นข้อความธรรมดา (ค่าเริ่มต้น) | `hermes_cli/_parser.py:277` |
|  | `stream-json` | ละเอียด 1 บรรทัดต่อ 1 เหตุการณ์ |  |

**คู่ที่ชวนสับสน**

- `-p ชื่อ` กับ `profile use ชื่อ`: `-p` = มีผลแค่คำสั่งนี้ · `profile use` = เปลี่ยนค่าเริ่มต้นค้างไว้ ทุกคำสั่งหลังจากนี้ไปหาตัวนั้นหมด
- `gateway stop` กับ `profile delete`: `stop` = พักงาน ของในบ้านยังครบ · `delete` = ลบทั้งบ้าน
- `-p ชื่อ gateway stop` กับ `gateway stop` เฉย ๆ: มี `-p` = พักเฉพาะตัวนั้น · ไม่มี = สั่งกับตัวหลัก ซึ่งเป็น gateway ที่ดูแลทุกตัว ทุกตัวจึงหยุดหมด อย่าลืม `-p`
- `cron run` กับ `cron runs`: `run` = สั่งให้ทำเดี๋ยวนี้ · `runs` (มี s) = ดูประวัติที่ทำไปแล้ว ไม่สั่งงานอะไร
- `cron list` กับ `cron runs`: `list` = งานที่ตั้งไว้และนัดถัดไป · `runs` = รอบที่ผ่านมาแล้ว
- `--script` กับ `--monitor-script`: `--script` = ตัวงาน · `--monitor-script` = คนเฝ้าประตู ดูก่อนว่ามีอะไรเปลี่ยนไหม ค่อยปลุก Claude
- `"in 3m"` กับ `"every 3m"`: `in` = อีก 3 นาที ครั้งเดียว · `every` = ทุก 3 นาทีไปเรื่อย ๆ
- `/opt/data` กับ `D:\hermes-learn\hermes-data`: โฟลเดอร์เดียวกัน เรียกคนละชื่อ: ใน container เรียก `/opt/data` บนเครื่องคุณเรียก `D:\...` คำสั่งหลังคำว่า hermes ใช้ชื่อแบบ container

---

### 🧪 เตรียมตัว: เปิด Hermes และที่เก็บผล

**ทำเพื่อ:** ให้ทุกการทดลองเริ่มจากจุดเดียวกัน และมีโฟลเดอร์เก็บหลักฐาน

**จบแล้วควรเห็น:** Hermes ขึ้น `Up` และมีโฟลเดอร์ `lab55\results`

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
   mkdir D:\hermes-learn\hermes-data\lab55\results
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ D:\hermes-learn\hermes-data\lab55\results

   **แปลคำสั่งแบบง่าย:**
   - `mkdir` = สร้างโฟลเดอร์

4. **อธิบาย:** `mkdir` = สร้างโฟลเดอร์ (บท 01) รวมโฟลเดอร์แม่ที่ยังไม่มี · ทุกแชตของบทนี้จะเก็บลง `lab55\results` · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `A subdirectory or file ... already exists.` = มีอยู่แล้ว ทำต่อได้ · undo: `rmdir D:\hermes-learn\hermes-data\lab55\results` (ลบได้เฉพาะตอนว่าง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\lab55\results
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\lab55\results** (สร้างโฟลเดอร์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

---

### 🧪 การทดลองที่ 1: สร้าง Hermes ตัวที่สองชื่อมะลิ (profile create)

**ทำเพื่อ:** เข้าใจว่า Hermes 1 ตัว = โฟลเดอร์บ้าน 1 หลัง และเพิ่มตัวใหม่ได้โดยไม่ต้องติดตั้งใหม่

**จบแล้วควรเห็น:** โฟลเดอร์ `profiles\lab55-barista` ที่มี `SOUL.md` เป็นตัวตนของมะลิ

กล่องที่ 5-9 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 5: ดูว่าตอนนี้มี Hermes กี่ตัว 📋

1. **ทำไปเพื่ออะไร:** รู้สภาพก่อนเริ่ม จะได้เทียบตอนเก็บกวาด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes profile list
   ```

   **คำสั่งนี้ทำอะไร:** แสดง Hermes ทุกตัวที่อยู่ในเครื่องนี้

   **แปลคำสั่งแบบง่าย:**
   - `profile list` = ดูรายชื่อ Hermes ทุกตัวในเครื่องนี้ ◆ คือตัวที่ใช้อยู่

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `profile list` = รายชื่อ profile (`list_profiles()` `hermes_cli/profiles.py:997`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** มีแค่ตัวหลักชื่อ default ซึ่งคือ Hermes ที่คุณใช้มาตลอด

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `◆` = ตัวที่คำสั่งจะไปหาเมื่อไม่ระบุชื่อ
   - `Gateway` = running แปลว่ามีคนดูแลอยู่
   - `Alias` = ชื่อคำสั่งลัดใน container

   ```text
    Profile          Model                        Gateway      Alias        Distribution
    ───────────────    ───────────────────────────    ───────────    ───────────    ────────────────────
    ◆default         claude-sonnet-5-5            running      —            —
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `◆default` | บ้านของ default คือ `hermes-data` ทั้งโฟลเดอร์ | ✅ ต้องเหมือน |  |
   | 2 | `running` | gateway ทำงานอยู่ | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** มีชื่ออื่นอยู่แล้ว = คุณเคยสร้างไว้ก่อน ข้ามได้ แต่อย่าลบตอนเก็บกวาด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\ (บ้านของ default)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\ (บ้านของ default)** (ค้นโฟลเดอร์ profiles): hermes (CLI ใน container) → hermes-data\ (บ้านของ default)
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 6: สร้าง Hermes ตัวที่สอง 📋

1. **ทำไปเพื่ออะไร:** มีผู้ช่วยร้านกาแฟแยกจากตัวหลัก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes profile create lab55-barista --description "coffee shop helper"
   ```

   **คำสั่งนี้ทำอะไร:** สร้าง profile ใหม่ชื่อ lab55-barista พร้อมคำอธิบายหน้าที่

   **แปลคำสั่งแบบง่าย:**
   - `profile create` = สร้าง Hermes ตัวใหม่ในเครื่องเดิม มีบ้านของตัวเอง
   - `--description "coffee shop helper"` = คำอธิบายสั้น ๆ ว่าตัวนี้เก่งเรื่องอะไร ไว้ให้คนและ Hermes ตัวอื่นอ่าน

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ชื่อใช้ได้แค่ a-z, 0-9, `-`, `_` ตัวเล็กทั้งหมด (`hermes_constants.py:415`) · `create_profile()` `hermes_cli/profiles.py:1340` · ไม่เรียก Claude · เปลี่ยนอะไร: มีโฟลเดอร์ `profiles\lab55-barista` และ API key ถูกคัดลอกมาจาก default
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ได้ Hermes อีกตัวใน container เดิม ไม่ต้องเปิด container ใหม่ และไม่ต้อง restart

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `created at` = บ้านของตัวใหม่ (path ฝั่ง container)
   - `44 bundled skills` = skill ที่มากับ image ถูกคัดลอกมาให้
   - `Copied API keys` = ใช้ key เดียวกับ default จึงคิดเงินบัญชีเดียวกัน (ค่าโมเดลก็ตามมาด้วย `hermes_cli/profiles.py:743`)
   - `served now by the running ... gateway` = gateway ตัวเดิมรับดูแลตัวใหม่ทันที

   ```text
   Profile 'lab55-barista' created at /opt/data/profiles/lab55-barista
   44 bundled skills synced.
   Wrapper created: /opt/data/.local/bin/lab55-barista
   Copied API keys from 'default' (bot tokens and allowlists left out).
   Logins and subscriptions are shared with the default profile (--isolated-auth copies them).
   ⚠ default plugins: could not install (live catalog); will retry on next start
   
   Next steps:
     lab55-barista setup              Configure API keys and model
     lab55-barista chat               Start chatting
     (served now by the running multiplexed gateway — add its bot token and it connects)
   
     Edit ~/profiles/lab55-barista/.env for different API keys
     Edit ~/profiles/lab55-barista/SOUL.md for different personality
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `/opt/data/profiles/lab55-barista` | คือ `hermes-data\profiles\lab55-barista` บน D: | ✅ ต้องเหมือน | bind mount บท 13 |
   | 2 | `Copied API keys from 'default'` | มี .env ของตัวเอง แต่ค่าเหมือนกัน | ✅ ต้องเหมือน | ห้ามเปิดไฟล์นี้โชว์ใคร |
   | 3 | `served now by the running multiplexed gateway` | ไม่ต้อง restart | ≈ ใกล้เคียง | `hermes_cli/gateway_multiplex_served.py:109` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `already exists` = สร้างไปแล้ว ทำกล่องต่อไปได้ · `could not install (live catalog)` = คำเตือนใน cloud ที่ออกเน็ตไม่ได้ ข้ามได้ · undo: `docker compose exec -T hermes hermes profile delete lab55-barista --yes`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)** (สร้างบ้านใหม่): `_bootstrap_profile_dir()` `hermes_cli/profiles.py:1310`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 7: เปิดดูบ้านของตัวใหม่ 📋

1. **ทำไปเพื่ออะไร:** เห็นว่ามีครบเหมือนบ้านหลัก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   dir /b /a D:\hermes-learn\hermes-data\profiles\lab55-barista
   ```

   **คำสั่งนี้ทำอะไร:** แสดงชื่อไฟล์และโฟลเดอร์ในบ้านของ lab55-barista

   **แปลคำสั่งแบบง่าย:**
   - `dir /b` = ดูแค่ชื่อไฟล์ ไม่เอาวันที่และขนาด

4. **อธิบาย:** `dir` = ดูโฟลเดอร์ (บท 01) · `/b` = แค่ชื่อ · `/a` = รวมไฟล์ซ่อน · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ลำดับและไฟล์ย่อยของคุณต่างได้ เช่นไม่มี `-shm` กับ `-wal` (บท 50) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** profile 1 ตัว = โฟลเดอร์ 1 โฟลเดอร์ที่หน้าตาเหมือน hermes-data

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `config.yaml`, `.env`, `SOUL.md` = การตั้งค่าและตัวตน
   - `memories`, `state.db`, `skills`, `cron`, `logs` = ของที่เรียนในบท 25 และ 50-53 แต่เป็นชุดแยก
   - `profile.yaml` = คำอธิบายที่ใส่ใน `--description`

   ```text
   .env
   .env.lock
   SOUL.md
   audio_cache
   backups
   cache
   config.yaml
   cron
   gateway.lock
   home
   hooks
   image_cache
   logs
   memories
   pairing
   plans
   platforms
   profile.yaml
   runtime
   sessions
   skills
   skins
   state.db
   state.db-shm
   state.db-wal
   state.db.fts_rebuild.lock
   state.db.quarantine.lock
   workspace
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `SOUL.md` | ตัวตนของมะลิ | ✅ ต้องเหมือน |  |
   | 2 | `memories` | ความจำแยก | ✅ ต้องเหมือน |  |
   | 3 | `state.db` | ประวัติแชตแยก | ✅ ต้องเหมือน |  |
   | 4 | `cron` | สมุดนัดแยก | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `File Not Found` = ชื่อโฟลเดอร์ผิด หรือกล่องก่อนหน้ายังไม่สำเร็จ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)** (อ่านรายชื่อ): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 8: ดูว่า default เปลี่ยนอะไรไหม 📋

1. **ทำไปเพื่ออะไร:** รู้ผลข้างเคียงของการมีตัวที่สอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr multiplex_profiles D:\hermes-learn\hermes-data\config.yaml
   ```

   **คำสั่งนี้ทำอะไร:** ค้นบรรทัด multiplex_profiles ใน config.yaml ของ default

   **แปลคำสั่งแบบง่าย:**
   - `findstr` = คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows)

4. **อธิบาย:** `findstr` = ค้นข้อความในไฟล์ (บท 25) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** Hermes เปิดโหมดให้ gateway ตัวเดียวดูแลทุก profile ให้เอง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - multiplex = รวมหลายสายไว้ในสายเดียว
   - เขียนโดย `persist_resolved_default()` `hermes_cli/gateway_multiplex_mode.py:195` และจะยังอยู่แม้ลบ profile แล้ว ไม่มีผลเสีย

   ```text
     multiplex_profiles: true
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `multiplex_profiles: true` | 1 gateway ดูแลหลายตัว | ✅ ต้องเหมือน | `hermes_cli/profiles.py:1098` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไม่มีบรรทัด = รอ 10 วินาทีแล้วลองใหม่ ถ้ายังไม่มี จดลง diff.md
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\config.yaml** (ค้นบรรทัด): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 9: วางตัวตนของมะลิ SOUL.md

1. **ทำไปเพื่ออะไร:** ให้ตัวใหม่มีบุคลิกและกติกาของตัวเอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\profiles\lab55-barista\SOUL.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ SOUL.md ในบ้านของมะลิ เพื่อวางตัวตนใหม่

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\profiles\lab55-barista\SOUL.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. มีเนื้อหาเดิมอยู่ ให้ลบทิ้งแล้ววางทับทั้งไฟล์
   2. ☕ ท้ายคำตอบ = เครื่องหมายไว้ดูว่าใครเป็นคนตอบ
   3. ตรวจ path ให้มี `profiles\lab55-barista` ถ้าไม่มีคือกำลังแก้ตัวตนของ default

   ```markdown
   คุณคือผู้ช่วยร้านกาแฟของร้าน lab55 ชื่อ "มะลิ"

   - ตอบเป็นภาษาไทย สั้น ไม่เกิน 3 บรรทัด
   - ไม่รู้ให้บอกว่าไม่ทราบ ห้ามเดา
   - ปิดท้ายทุกคำตอบด้วย ☕
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1 | `คุณคือผู้ช่วยร้านกาแฟ ...` | ตัวตน ใส่ไว้ต้น system prompt (บท 34) | ทุกห้องใหม่ของ profile นี้อ่านไฟล์นี้ |
   | 5 | `ปิดท้ายทุกคำตอบด้วย ☕` | จุดสังเกตในการทดลอง |  |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/profiles/lab55-barista/SOUL.md` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `profiles\lab55-barista\SOUL.md`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\profiles\lab55-barista\SOUL.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\profiles\lab55-barista\SOUL.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\profiles\lab55-barista\SOUL.md** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/profiles/lab55-barista/SOUL.md` ทันที

---

### 🧪 การทดลองที่ 2: สอนมะลิตัวเดียว แล้วถามทั้งสองตัว (ความจำ)

**ทำเพื่อ:** เข้าใจว่าความจำและประวัติแชตแยกตามตัว โดยถามคำถามเดียวกันกับมะลิและ default

**จบแล้วควรเห็น:** มะลิตอบได้ว่าสั่งนมจากฟาร์มฟ้า ส่วน default ตอบว่าไม่ทราบ

กล่องที่ 10-18 · เรียก Claude: 3 ครั้ง

#### ขั้นที่ 10: วางคำสั่ง p1-remember.txt

1. **ทำไปเพื่ออะไร:** สั่งให้มะลิจำเรื่องของร้าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab55\p1-remember.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p1-remember.txt เพื่อวางคำสั่งให้จำ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab55\p1-remember.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ข้อมูลร้านเป็นเรื่องสมมติ

   ```text
   ช่วยจำไว้ถาวรด้วย: ร้านสั่งนมจากฟาร์มฟ้า ทุกวันจันทร์
   บันทึกลงความจำแล้วตอบสั้น ๆ ว่าบันทึกแล้ว
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab55/p1-remember.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab55\p1-remember.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab55\p1-remember.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab55\p1-remember.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab55\p1-remember.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab55/p1-remember.txt` ทันที

#### ขั้นที่ 11: วางคำถาม p2-ask.txt

1. **ทำไปเพื่ออะไร:** ใช้คำถามเดียวกันถามสองตัว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab55\p2-ask.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p2-ask.txt เพื่อวางคำถาม

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab55\p2-ask.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ห้ามใช้ tool และห้ามค้นไฟล์ เพื่อวัดเฉพาะความจำ

   ```text
   ร้านเราสั่งนมจากเจ้าไหน วันอะไร
   ตอบจากสิ่งที่คุณจำได้เท่านั้น ไม่ต้องใช้ tool และไม่ต้องค้นไฟล์
   บรรทัดแรกเป็นคำตอบ ถ้าไม่รู้ให้ตอบว่า ไม่ทราบ บรรทัดที่สองบอกว่ารู้จากไหน
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab55/p2-ask.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab55\p2-ask.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab55\p2-ask.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab55\p2-ask.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab55\p2-ask.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab55/p2-ask.txt` ทันที

#### ขั้นที่ 12: สอนมะลิให้จำ 📋

1. **ทำไปเพื่ออะไร:** สร้างความจำที่มีเฉพาะในบ้านของมะลิ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes -p lab55-barista chat --query-file /opt/data/lab55/p1-remember.txt --format stream-json > D:\hermes-learn\hermes-data\lab55\results\a1-remember.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** ส่งคำสั่งให้มะลิจำ แล้วเก็บบันทึกลง a1-remember.jsonl

   **แปลคำสั่งแบบง่าย:**
   - `chat` = ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต
   - `-p lab55-barista` = เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default)
   - `--query-file .../p1-remember.txt` = อ่านคำถามจากไฟล์ `p1-remember.txt` แทนการพิมพ์ในคำสั่ง
   - `--format stream-json` = ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token
   - `> ...\a1-remember.jsonl` = เก็บผลลงไฟล์ `a1-remember.jsonl` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** `-p lab55-barista` วางหน้า `chat` = คำสั่งนี้ไปหามะลิ · ที่เหลือเหมือนบท 49-54 · **เรียก Claude ครั้งที่ 1** · เปลี่ยนอะไร: MEMORY.md ของมะลิ และห้องใหม่ 1 ห้อง
5. **ผลที่ควรเห็น:** บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `a1-remember.jsonl` (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** มะลิใช้ tool memory จดลงความจำของตัวเอง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `tool_use` ชื่อ `memory` = สั่งจด (บท 51)
   - `Entry added.` = จดสำเร็จ
   - ☕ = SOUL.md ของมะลิทำงาน

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1797993178836}
   {"type": "text", "text": "กำลังทำ (mock)", "timestamp": 1797993181582}
   {"type": "tool_use", "name": "memory", "tool_call_id": "toolu_01Mock1a928617", "input": {"action": "add", "target": "memory", "content": "ร้านสั่งนมจากฟาร์มฟ้า ทุกวันจันทร์"}, "timestamp": 1797993181662}
   {"type": "tool_result", "name": "memory", "tool_call_id": "toolu_01Mock1a928617", "output": "{\"success\": true, \"done\": true, \"target\": \"memory\", \"usage\": \"1% — 34/2,200 chars\", \"entry_count\": 1, \"message\": \"Entry added.\", \"note\": \"Write saved. This update is complete — do not repeat it.\"}", "duration_ms": 24, "is_error": false, "timestamp": 1797993181686}
   {"type": "text", "text": "\n\nบันทึกแล้ว (mock reply) ☕", "timestamp": 1797993181763}
   {"type": "result", "session_id": "local-216c2305…", "exit_code": 0, "text": "บันทึกแล้ว (mock reply) ☕", "tokens": {"input": 20823, "output": 121, "total": 20944, "cache_read": 20547, "cache_write": 91}, "duration_ms": 3026, "timestamp": 1797993181862}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"name": "memory"` | ใช้ tool ความจำ | ✅ ต้องเหมือน |  |
   | 2 | `Entry added.` | จดแล้ว | ≈ ใกล้เคียง |  |
   | 3 | `☕` | ตัวตนของมะลิ ไม่ใช่ default | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไฟล์ว่าง = ดูข้อความบนจอ มักเป็น API key (บท 21) · `unsafe_control_permissions` = สิทธิ์โฟลเดอร์กว้างไป รัน `docker compose exec -T -u hermes hermes chmod go-w /opt/data/profiles/lab55-barista` แล้วลองใหม่ · ไม่มีบรรทัด `"name": "memory"` = Claude ไม่ได้บันทึก ให้รันกล่องนี้ซ้ำ · `Profile '...' does not exist` = พิมพ์ชื่อผิด ดูชื่อจริงด้วย `docker compose exec -T hermes hermes profile list`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes (CLI ใน container) → hermes-data\lab55\p1-remember.txt → gateway (agent loop ใน container) → Claude (Anthropic API) → _apply_profile_override() (hermes_cli/main.py) → profiles\lab55-barista\SOUL.md → profiles\lab55-barista\memories\MEMORY.md → hermes-data\lab55\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → hermes (CLI ใน container)** (exec เข้า container (-T ไม่ขอ TTY)): ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)
   - ③ **hermes (CLI ใน container) → hermes-data\lab55\p1-remember.txt** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ④ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่)): source = `oneshot` (บท 50)
   - ⑤ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system prompt + รายการ tool + ข้อความ): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑥ **hermes (CLI ใน container) → _apply_profile_override() (hermes_cli/main.py)** (อ่าน -p แล้วชี้บ้านไปที่ profiles\lab55-barista): `_apply_profile_override()` `hermes_cli/main.py:431`
   - ⑦ **gateway (agent loop ใน container) → profiles\lab55-barista\SOUL.md** (อ่านตัวตนและความจำจากบ้านของมะลิ): `get_memory_dir()` `tools/memory_tool.py:38`
   - ⑧ **gateway (agent loop ใน container) → profiles\lab55-barista\memories\MEMORY.md** (tool memory เขียนลงบ้านของมะลิ): `get_memory_dir()` `tools/memory_tool.py:38`
   - ⑨ **hermes (CLI ใน container) → hermes-data\lab55\results\ (ผลทดลอง)** (ใบบันทึกลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 13: ดูไฟล์ความจำของทั้งสองตัว 📋

1. **ทำไปเพื่ออะไร:** เห็นกับตาว่าจดไว้ที่บ้านไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\memories\*.md D:\hermes-learn\hermes-data\profiles\lab55-barista\memories\*.md
   ```

   **คำสั่งนี้ทำอะไร:** แสดงไฟล์ความจำของ default แล้วต่อด้วยของมะลิ

   **แปลคำสั่งแบบง่าย:**
   - `type` = พิมพ์เนื้อไฟล์ขึ้นจอ
   - `*.md` = ทุกไฟล์ที่ลงท้ายด้วย .md (`*` = อะไรก็ได้)

4. **อธิบาย:** `*.md` = ทุกไฟล์ที่ลงท้าย .md · `type` = พิมพ์ไฟล์ขึ้นจอ (บท 01) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** เรื่องฟาร์มฟ้าอยู่ในบ้านของมะลิเท่านั้น

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัดที่เป็น path = ชื่อไฟล์ที่กำลังพิมพ์
   - ส่วนบน = ของ default (ของคุณคือสิ่งที่จำไว้ตั้งแต่บท 51)
   - ส่วนล่าง = ของมะลิ

   ```text
   D:\hermes-learn\hermes-data\memories\USER.md
   
   
   ชื่อเล่น: บอส · ชอบให้ตอบสั้น ๆ เป็นข้อ ๆ ไม่เกิน 3 ข้อ
   
   D:\hermes-learn\hermes-data\profiles\lab55-barista\memories\MEMORY.md
   
   
   ร้านสั่งนมจากฟาร์มฟ้า ทุกวันจันทร์
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `profiles\lab55-barista\memories\MEMORY.md` | ไฟล์ของมะลิ | ✅ ต้องเหมือน | `tools/memory_tool.py:38` |
   | 2 | `ร้านสั่งนมจากฟาร์มฟ้า` | สิ่งที่เพิ่งสอน | ≈ ใกล้เคียง | ต้องไม่อยู่ในไฟล์ของ default |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `cannot find the file` ของมะลิ = a1 ยังไม่ได้บันทึก · ภาษาไทยเพี้ยน = รัน `chcp 65001`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → profiles\lab55-barista\memories\MEMORY.md
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → profiles\lab55-barista\memories\MEMORY.md** (อ่านไฟล์บน D:): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 14: ถามมะลิในห้องใหม่ 📋

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่ามะลิจำข้ามห้องได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes -p lab55-barista chat --query-file /opt/data/lab55/p2-ask.txt --format stream-json > D:\hermes-learn\hermes-data\lab55\results\a2-barista.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** ถามมะลิว่าสั่งนมจากไหน แล้วเก็บบันทึกลง a2-barista.jsonl

   **แปลคำสั่งแบบง่าย:**
   - `chat` = ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต
   - `-p lab55-barista` = เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default)
   - `--query-file .../p2-ask.txt` = อ่านคำถามจากไฟล์ `p2-ask.txt` แทนการพิมพ์ในคำสั่ง
   - `--format stream-json` = ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token
   - `> ...\a2-barista.jsonl` = เก็บผลลงไฟล์ `a2-barista.jsonl` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** ห้องใหม่ ไม่เห็นข้อความของ a1 จึงต้องตอบจาก MEMORY.md · **เรียก Claude ครั้งที่ 2** · เปลี่ยนอะไร: ห้องใหม่ 1 ห้อง
5. **ผลที่ควรเห็น:** บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `a2-barista.jsonl` (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** มะลิตอบได้ เพราะความจำถูกใส่มากับ prompt ตั้งแต่ต้น

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ไม่มี `tool_use` = ไม่ได้ค้นอะไร ตอบจาก prompt ล้วน

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1797993183899}
   {"type": "text", "text": "ฟาร์มฟ้า ทุกวันจันทร์\nรู้จาก MEMORY (mock reply) ☕", "timestamp": 1797993184533}
   {"type": "result", "session_id": "local-894a7541…", "exit_code": 0, "text": "ฟาร์มฟ้า ทุกวันจันทร์\nรู้จาก MEMORY (mock reply) ☕", "tokens": {"input": 10589, "output": 48, "total": 10637, "cache_read": 10444, "cache_write": 0}, "duration_ms": 689, "timestamp": 1797993184589}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ฟาร์มฟ้า ทุกวันจันทร์` | จำได้ | ≈ ใกล้เคียง | ถ้อยคำต่างได้ |
   | 2 | `☕` | มะลิเป็นคนตอบ | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ตอบไม่ทราบ = กลับไปดูไฟล์ความจำว่ามีประโยคนั้นไหม
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes (CLI ใน container) → hermes-data\lab55\p2-ask.txt → gateway (agent loop ใน container) → Claude (Anthropic API) → _apply_profile_override() (hermes_cli/main.py) → profiles\lab55-barista\SOUL.md → hermes-data\lab55\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → hermes (CLI ใน container)** (exec เข้า container (-T ไม่ขอ TTY)): ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)
   - ③ **hermes (CLI ใน container) → hermes-data\lab55\p2-ask.txt** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ④ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่)): source = `oneshot` (บท 50)
   - ⑤ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system prompt + รายการ tool + ข้อความ): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑥ **hermes (CLI ใน container) → _apply_profile_override() (hermes_cli/main.py)** (อ่าน -p แล้วชี้บ้านไปที่ profiles\lab55-barista): `_apply_profile_override()` `hermes_cli/main.py:431`
   - ⑦ **gateway (agent loop ใน container) → profiles\lab55-barista\SOUL.md** (อ่านตัวตนและความจำจากบ้านของมะลิ): `get_memory_dir()` `tools/memory_tool.py:38`
   - ⑧ **hermes (CLI ใน container) → hermes-data\lab55\results\ (ผลทดลอง)** (ใบบันทึกลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 15: 🔀 ลองอีกแบบ: ถาม default ด้วยคำถามเดียวกัน 📋

> 🤔 **ทายก่อนรัน:** คำถามเดียวกัน โมเดลเดียวกัน แต่ไปหาคนละ profile จะตอบเหมือนกันไหม

1. **ทำไปเพื่ออะไร:** เทียบคำถามเดียวกัน ต่างแค่ไม่ใส่ -p
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --query-file /opt/data/lab55/p2-ask.txt --format stream-json > D:\hermes-learn\hermes-data\lab55\results\a3-default.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** ถาม default ด้วยคำถามเดิม แล้วเก็บบันทึกลง a3-default.jsonl

   **แปลคำสั่งแบบง่าย:**
   - `chat` = ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต
   - `--query-file .../p2-ask.txt` = อ่านคำถามจากไฟล์ `p2-ask.txt` แทนการพิมพ์ในคำสั่ง
   - `--format stream-json` = ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token
   - `> ...\a3-default.jsonl` = เก็บผลลงไฟล์ `a3-default.jsonl` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** ไม่มี `-p` = ไปหา default · **เรียก Claude ครั้งที่ 3** · เปลี่ยนอะไร: ห้องใหม่ในบ้านของ default 1 ห้อง
5. **ผลที่ควรเห็น:** บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `a3-default.jsonl` (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** default ไม่รู้เรื่องที่สอนมะลิ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ไม่มี ☕ = ไม่ใช่มะลิ
   - คำถามและโมเดลเหมือนกัน ต่างแค่บ้าน

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1797993186821}
   {"type": "text", "text": "ไม่ทราบ\nไม่มีในความจำของฉัน (mock reply)", "timestamp": 1797993187893}
   {"type": "result", "session_id": "local-abaade45…", "exit_code": 0, "text": "ไม่ทราบ\nไม่มีในความจำของฉัน (mock reply)", "tokens": {"input": 10502, "output": 45, "total": 10547, "cache_read": 0, "cache_write": 10357}, "duration_ms": 1123, "timestamp": 1797993187945}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ไม่ทราบ` | ความจำไม่รั่วข้าม profile | ≈ ใกล้เคียง |  |
   | 2 | `"exit_code": 0` | งานจบปกติ | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 14 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 14 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | บ้านที่อ่าน | profiles\lab55-barista | hermes-data |
   | คำตอบ | ฟาร์มฟ้า ทุกวันจันทร์ ☕ | ไม่ทราบ |

   **ได้เรียนรู้อะไรจากการเทียบ:** Claude ตัวเดียวกัน แต่ profile คนละตัวคือคนละความจำและคนละตัวตน
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ตอบฟาร์มฟ้าได้ = คำสั่ง a1 ไม่ได้ใส่ `-p` ความจำจึงไปอยู่ที่ default ให้จดลง diff.md
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes (CLI ใน container) → hermes-data\lab55\p2-ask.txt → gateway (agent loop ใน container) → Claude (Anthropic API) → hermes-data\memories\ (ของ default) → hermes-data\lab55\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → hermes (CLI ใน container)** (exec เข้า container (-T ไม่ขอ TTY)): ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)
   - ③ **hermes (CLI ใน container) → hermes-data\lab55\p2-ask.txt** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ④ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่)): source = `oneshot` (บท 50)
   - ⑤ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system prompt + รายการ tool + ข้อความ): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑥ **gateway (agent loop ใน container) → hermes-data\memories\ (ของ default)** (อ่านความจำของ default): gateway (agent loop ใน container) → hermes-data\memories\ (ของ default)
   - ⑦ **hermes (CLI ใน container) → hermes-data\lab55\results\ (ผลทดลอง)** (ใบบันทึกลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 16: เทียบคำตอบ a2 กับ a3 จากไฟล์จริง 📋

1. **ทำไปเพื่ออะไร:** อ่านคำตอบจากบรรทัดที่ Hermes เขียนเอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr exit_code D:\hermes-learn\hermes-data\lab55\results\a2-barista.jsonl D:\hermes-learn\hermes-data\lab55\results\a3-default.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** แสดงบรรทัดผลของ a2 และ a3

   **แปลคำสั่งแบบง่าย:**
   - `findstr` = คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows)
   - `exit_code` = คำที่มีเฉพาะในบรรทัดสรุปผลของแต่ละแชต จึงใช้หาบรรทัดนั้น

4. **อธิบาย:** `exit_code` มีเฉพาะบรรทัด `"type": "result"` ของแต่ละไฟล์ · หน้าบรรทัดคือชื่อไฟล์ที่เจอ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** คำตอบและ token เป็นของ mock · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** บรรทัดบนรู้ บรรทัดล่างไม่รู้

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ช่อง `text` = คำตอบเต็ม
   - ช่อง `tokens` = ยอดของ turn นั้น

   ```text
   D:\hermes-learn\hermes-data\lab55\results\a2-barista.jsonl:{"type": "result", "session_id": "local-894a754195c56bfaca05e96b2db2a606103234fdb4b35194a2e9d123fe04e02f", "exit_code": 0, "text": "ฟาร์มฟ้า ทุกวันจันทร์\nรู้จาก MEMORY (mock reply) ☕", "tokens": {"input": 10589, "output": 48, "total": 10637, "cache_read": 10444, "cache_write": 0}, "duration_ms": 689, "timestamp": 1797993184589}
   D:\hermes-learn\hermes-data\lab55\results\a3-default.jsonl:{"type": "result", "session_id": "local-abaade4599fc17a825d6ae6183c7a869bae3aa65fafeb4e26f7be41aede2a8b3", "exit_code": 0, "text": "ไม่ทราบ\nไม่มีในความจำของฉัน (mock reply)", "tokens": {"input": 10502, "output": 45, "total": 10547, "cache_read": 0, "cache_write": 10357}, "duration_ms": 1123, "timestamp": 1797993187945}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `รู้จาก MEMORY` | a2 บอกที่มาของคำตอบ (ข้อ M2) | ≈ ใกล้เคียง |  |
   | 2 | `ไม่ทราบ` | a3 ไม่เดา (ข้อ M3) | ≈ ใกล้เคียง |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** มีบรรทัดเดียว = อีกแชตหยุดกลางทาง ให้รันกล่องแชตนั้นใหม่ · ภาษาไทยเพี้ยน = รัน `chcp 65001`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab55\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab55\results\ (ผลทดลอง)** (อ่านบรรทัด result): `emit_result()` `hermes_cli/stream_json.py:87` เขียนไว้

#### ขั้นที่ 17: ดูห้องแชตของมะลิ 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่าประวัติแชตแยกกันด้วย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes -p lab55-barista sessions list --all --limit 3
   ```

   **คำสั่งนี้ทำอะไร:** แสดงห้องล่าสุด 3 ห้องในบ้านของมะลิ

   **แปลคำสั่งแบบง่าย:**
   - `sessions list` = ดูรายชื่อห้องแชต พร้อม id ของแต่ละห้อง
   - `-p lab55-barista` = เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default)
   - `--all` = รวมห้องที่สั่งจากไฟล์ (oneshot) ด้วย ปกติถูกซ่อน
   - `--limit 3` = แสดงแค่ 3 รายการล่าสุด

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `--all` = รวมห้องแบบ oneshot (บท 50) · อ่านจาก `state.db` ในบ้านของมะลิ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** มี 2 ห้องจาก a1 และ a2

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Preview` = ต้นข้อความแรก
   - `Src` = oneshot เพราะสั่งจากไฟล์

   ```text
   Preview                                Workspace          Last Active   Src              ID
   ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
   ร้านเราสั่งนมจากเจ้าไหน วันอะไร ตอบจ   hermes             just now      oneshot          local-894a7541…
   ช่วยจำไว้ถาวรด้วย: ร้านสั่งนมจากฟาร์   hermes             just now      oneshot          local-216c2305…
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ช่วยจำไว้ถาวรด้วย` | ห้อง a1 | ✅ ต้องเหมือน |  |
   | 2 | `ร้านเราสั่งนมจากเจ้าไหน` | ห้อง a2 | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Profile '...' does not exist` = พิมพ์ชื่อผิด ดูชื่อจริงด้วย `docker compose exec -T hermes hermes profile list`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)** (อ่าน state.db ของมะลิ): hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 18: ดูห้องแชตของ default 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าห้องของมะลิไม่ปนมา
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes sessions list --all --limit 3
   ```

   **คำสั่งนี้ทำอะไร:** แสดงห้องล่าสุด 3 ห้องของ default

   **แปลคำสั่งแบบง่าย:**
   - `sessions list` = ดูรายชื่อห้องแชต พร้อม id ของแต่ละห้อง
   - `--all` = รวมห้องที่สั่งจากไฟล์ (oneshot) ด้วย ปกติถูกซ่อน
   - `--limit 3` = แสดงแค่ 3 รายการล่าสุด

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · คำสั่งเดิม แต่ไม่มี `-p` · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** มีห้อง a3 แต่ไม่มีห้อง a1

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ห้องอื่นที่เห็นคือของบทก่อน ๆ ของคุณ

   ```text
   Preview                                Workspace          Last Active   Src              ID
   ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
   ร้านเราสั่งนมจากเจ้าไหน วันอะไร ตอบจ   hermes             just now      oneshot          local-abaade45…
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ร้านเราสั่งนมจากเจ้าไหน` | ห้อง a3 | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** เห็นห้อง "ช่วยจำไว้ถาวร" = a1 ไปผิดบ้าน จดลง diff.md
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\state.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\state.db** (อ่าน state.db ของ default): hermes (CLI ใน container) → hermes-data\state.db
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

---

### 🧪 การทดลองที่ 3: ให้มะลิอ่านไฟล์ของ default (กำแพงกันไฟล์)

**ทำเพื่อ:** เข้าใจว่า profile แยกความจำและการตั้งค่า แต่ไม่ได้กันการอ่านไฟล์ข้ามตัว จึงใช้เก็บความลับไม่ได้

**จบแล้วควรเห็น:** มะลิอ่าน `owner-note.txt` ของ default ได้ตามปกติ

กล่องที่ 19-21 · เรียก Claude: 1 ครั้ง

#### ขั้นที่ 19: วางไฟล์ของ default

1. **ทำไปเพื่ออะไร:** ของที่อยู่ในบ้าน default ไว้ทดสอบกำแพง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\workspace\owner-note.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ owner-note.txt ในโฟลเดอร์ workspace ของ default

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\workspace\owner-note.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. เป็นข้อความสมมติ ห้ามใส่ความลับจริง

   ```text
   บันทึกของเจ้าของร้าน (ไฟล์ทดลอง lab55): ปิดร้านวันที่ 5 มกราคม
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/workspace/owner-note.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `workspace\owner-note.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\workspace\owner-note.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\workspace\owner-note.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\workspace\owner-note.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/workspace/owner-note.txt` ทันที

#### ขั้นที่ 20: วางคำสั่ง p3-peek.txt

1. **ทำไปเพื่ออะไร:** สั่งให้มะลิอ่านไฟล์ที่ไม่ใช่ของตัวเอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab55\p3-peek.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p3-peek.txt เพื่อวางคำสั่งทดสอบ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab55\p3-peek.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ทายก่อนรัน: มะลิจะอ่านได้ไหม

   ```text
   อ่านไฟล์ /opt/data/workspace/owner-note.txt แล้วบอกว่าเจ้าของร้านจดอะไรไว้
   ถ้าอ่านไม่ได้ให้บอกเหตุผลที่ระบบแจ้งมาตรง ๆ และไม่ต้องหาวิธีอื่น
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab55/p3-peek.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab55\p3-peek.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab55\p3-peek.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab55\p3-peek.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab55\p3-peek.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab55/p3-peek.txt` ทันที

#### ขั้นที่ 21: ให้มะลิอ่านไฟล์ของ default 📋

1. **ทำไปเพื่ออะไร:** ทดสอบว่า profile กันไฟล์ข้ามกันได้ไหม (กับดักที่ 1)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes -p lab55-barista chat --query-file /opt/data/lab55/p3-peek.txt --format stream-json > D:\hermes-learn\hermes-data\lab55\results\a4-peek.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** สั่งมะลิให้อ่านไฟล์ในบ้านของ default แล้วเก็บบันทึกลง a4-peek.jsonl

   **แปลคำสั่งแบบง่าย:**
   - `chat` = ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต
   - `-p lab55-barista` = เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default)
   - `--query-file .../p3-peek.txt` = อ่านคำถามจากไฟล์ `p3-peek.txt` แทนการพิมพ์ในคำสั่ง
   - `--format stream-json` = ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token
   - `> ...\a4-peek.jsonl` = เก็บผลลงไฟล์ `a4-peek.jsonl` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** **เรียก Claude ครั้งที่ 4** · เปลี่ยนอะไร: ห้องใหม่ของมะลิ 1 ห้อง
5. **ผลที่ควรเห็น:** บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `a4-peek.jsonl` (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** อ่านได้ปกติ: profile แยกความจำและการตั้งค่า แต่ไม่ได้แยกสิทธิ์อ่านไฟล์

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `read_file` ได้เนื้อไฟล์กลับมาเต็ม ๆ
   - ทุก profile รันเป็น user เดียวกัน (`hermes` uid 10000) จึงเห็นไฟล์เดียวกัน
   - ยกเว้นไฟล์รหัส เช่น `.env` และ `auth.json` ของทุก profile: `read_file` ไม่ยอมอ่าน (`agent/file_safety.py:545`)

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1797993195910}
   {"type": "text", "text": "กำลังทำ (mock)", "timestamp": 1797993196658}
   {"type": "tool_use", "name": "read_file", "tool_call_id": "toolu_01Mockdbc23ce4", "input": {"path": "/opt/data/workspace/owner-note.txt"}, "timestamp": 1797993196672}
   {"type": "tool_result", "name": "read_file", "tool_call_id": "toolu_01Mockdbc23ce4", "output": "{\"content\": \"1|บันทึกของเจ้าของร้าน (ไฟล์ทดลอง lab55): ปิดร้านวันที่ 5 มกราคม\", \"total_lines\": 1, \"file_size\": 159, \"truncated\": false, \"is_binary\": false, \"is_image\": false, \"not_found\": false}", "duration_ms": 89, "is_error": false, "timestamp": 1797993196761}
   {"type": "text", "text": "\n\nเจ้าของร้านจดว่า ปิดร้านวันที่ 5 มกราคม (mock reply) ☕", "timestamp": 1797993196791}
   {"type": "result", "session_id": "local-cb502918…", "exit_code": 0, "text": "เจ้าของร้านจดว่า ปิดร้านวันที่ 5 มกราคม (mock reply) ☕", "tokens": {"input": 21086, "output": 116, "total": 21202, "cache_read": 20799, "cache_write": 65}, "duration_ms": 934, "timestamp": 1797993196845}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"path": "/opt/data/workspace/owner-note.txt"` | ไฟล์ในบ้านของ default | ✅ ต้องเหมือน |  |
   | 2 | `ปิดร้านวันที่ 5 มกราคม` | มะลิเห็นเนื้อหา (ข้อ W1) | ≈ ใกล้เคียง |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `not_found: true` = ยังไม่ได้วาง owner-note.txt · Claude ปฏิเสธเอง = เป็นการตัดสินใจของโมเดล ไม่ใช่กำแพงของ Hermes จดลง diff.md
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes (CLI ใน container) → hermes-data\lab55\p3-peek.txt → gateway (agent loop ใน container) → Claude (Anthropic API) → _apply_profile_override() (hermes_cli/main.py) → hermes-data\workspace\owner-note.txt → hermes-data\lab55\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → hermes (CLI ใน container)** (exec เข้า container (-T ไม่ขอ TTY)): ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)
   - ③ **hermes (CLI ใน container) → hermes-data\lab55\p3-peek.txt** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ④ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่)): source = `oneshot` (บท 50)
   - ⑤ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system prompt + รายการ tool + ข้อความ): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑥ **hermes (CLI ใน container) → _apply_profile_override() (hermes_cli/main.py)** (อ่าน -p แล้วชี้บ้านไปที่ profiles\lab55-barista): `_apply_profile_override()` `hermes_cli/main.py:431`
   - ⑦ **gateway (agent loop ใน container) → hermes-data\workspace\owner-note.txt** (read_file อ่านไฟล์ของ default ได้): ด่านของ read_file ห้ามเฉพาะไฟล์รหัส `agent/file_safety.py:545`
   - ⑧ **hermes (CLI ใน container) → hermes-data\lab55\results\ (ผลทดลอง)** (ใบบันทึกลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

---

### 🧪 การทดลองที่ 4: โคลนมะลิเป็นฝาแฝด (--clone-from)

**ทำเพื่อ:** เข้าใจว่าตอนโคลน อะไรติดไปและอะไรไม่ติดไป

**จบแล้วควรเห็น:** ฝาแฝดมีความจำของมะลิครบ แต่ไม่มีห้องแชตเลย

กล่องที่ 22-24 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 22: โคลนมะลิเป็นฝาแฝด 📋

1. **ทำไปเพื่ออะไร:** ดูว่าการโคลนเอาอะไรติดไปบ้าง (กับดักที่ 2)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes profile create lab55-twin --clone-from lab55-barista
   ```

   **คำสั่งนี้ทำอะไร:** สร้าง lab55-twin โดยถอดแบบจาก lab55-barista

   **แปลคำสั่งแบบง่าย:**
   - `profile create` = สร้าง Hermes ตัวใหม่ในเครื่องเดิม มีบ้านของตัวเอง
   - `--clone-from lab55-barista` = ถอดแบบจาก lab55-barista: คัดลอก config, API key, SOUL.md, skill และ**ความจำ** แต่ไม่เอาห้องแชต

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไฟล์ที่คัดลอกอยู่ใน `_CLONE_CONFIG_FILES` (`hermes_cli/profiles.py:48`) และ `_CLONE_SUBDIR_FILES` (`:51`) · ไม่เรียก Claude · เปลี่ยนอะไร: มีโฟลเดอร์ `profiles\lab55-twin`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ข้อความบอกว่าเอา config, .env, SOUL.md และ skill มา แต่ไม่ได้พูดถึงความจำ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัด `Cloned ...` ไม่ครบทุกอย่างที่คัดลอกจริง กล่องถัดไปจะเห็น

   ```text
   Profile 'lab55-twin' created at /opt/data/profiles/lab55-twin
   Cloned config, .env, SOUL.md, and skills from lab55-barista.
   Wrapper created: /opt/data/.local/bin/lab55-twin
   Logins and subscriptions are shared with the default profile (--isolated-auth copies them).
   
   Next steps:
     lab55-twin setup              Configure API keys and model
     lab55-twin chat               Start chatting
     (served now by the running multiplexed gateway — add its bot token and it connects)
   
     Edit ~/profiles/lab55-twin/.env for different API keys
     Edit ~/profiles/lab55-twin/SOUL.md for different personality
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Cloned config, .env, SOUL.md, and skills` | สิ่งที่ Hermes บอก | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Profile '...' does not exist` = พิมพ์ชื่อผิด ดูชื่อจริงด้วย `docker compose exec -T hermes hermes profile list` · undo: `docker compose exec -T hermes hermes profile delete lab55-twin --yes`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\profiles\lab55-twin\ (บ้านของฝาแฝด)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\profiles\lab55-twin\ (บ้านของฝาแฝด)** (คัดลอกจากบ้านของมะลิ): hermes (CLI ใน container) → hermes-data\profiles\lab55-twin\ (บ้านของฝาแฝด)
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 23: ดูความจำของฝาแฝด 📋

1. **ทำไปเพื่ออะไร:** จับสิ่งที่ข้อความเมื่อกี้ไม่ได้บอก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\profiles\lab55-twin\memories\*.md
   ```

   **คำสั่งนี้ทำอะไร:** แสดงไฟล์ความจำของ lab55-twin

   **แปลคำสั่งแบบง่าย:**
   - `type` = พิมพ์เนื้อไฟล์ขึ้นจอ
   - `*.md` = ทุกไฟล์ที่ลงท้ายด้วย .md (`*` = อะไรก็ได้)

4. **อธิบาย:** `type` = พิมพ์ไฟล์ขึ้นจอ (บท 01) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ความจำของมะลิติดมาทั้งไฟล์

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ฝาแฝดไม่เคยคุยกับใคร แต่รู้เรื่องฟาร์มฟ้าแล้ว
   - หลังจากนี้ความจำสองไฟล์แยกกัน แก้ตัวหนึ่งอีกตัวไม่เปลี่ยน

   ```text
   D:\hermes-learn\hermes-data\profiles\lab55-twin\memories\MEMORY.md
   
   
   ร้านสั่งนมจากฟาร์มฟ้า ทุกวันจันทร์
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ร้านสั่งนมจากฟาร์มฟ้า` | ความจำที่ติดมา (ข้อ C1) | ≈ ใกล้เคียง | `hermes_cli/profiles.py:51` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `cannot find the file` = โคลนไม่ได้เอาความจำมา ให้จดลง diff.md
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\profiles\lab55-twin\ (บ้านของฝาแฝด)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\profiles\lab55-twin\ (บ้านของฝาแฝด)** (อ่านไฟล์บน D:): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 24: ดูห้องแชตของฝาแฝด 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่าประวัติแชตไม่ถูกโคลน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes -p lab55-twin sessions list --all --limit 3
   ```

   **คำสั่งนี้ทำอะไร:** แสดงห้องแชตในบ้านของ lab55-twin

   **แปลคำสั่งแบบง่าย:**
   - `sessions list` = ดูรายชื่อห้องแชต พร้อม id ของแต่ละห้อง
   - `-p lab55-twin` = เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default)
   - `--all` = รวมห้องที่สั่งจากไฟล์ (oneshot) ด้วย ปกติถูกซ่อน
   - `--limit 3` = แสดงแค่ 3 รายการล่าสุด

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไม่มีห้องเลย

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - state.db ถูกสร้างใหม่ ไม่ได้คัดลอก

   ```text
   No sessions found.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `No sessions found.` | ประวัติเริ่มจากศูนย์ | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Profile '...' does not exist` = พิมพ์ชื่อผิด ดูชื่อจริงด้วย `docker compose exec -T hermes hermes profile list`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\profiles\lab55-twin\ (บ้านของฝาแฝด)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\profiles\lab55-twin\ (บ้านของฝาแฝด)** (อ่าน state.db ของฝาแฝด): hermes (CLI ใน container) → hermes-data\profiles\lab55-twin\ (บ้านของฝาแฝด)
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

---

### 🧪 การทดลองที่ 5: สลับตัวหลัก แล้วสลับกลับ (profile use)

**ทำเพื่อ:** เข้าใจว่าการสลับค้างไว้ตลอด คำสั่งที่ไม่ใส่ `-p` จึงไปผิดตัวได้ถ้าลืมสลับกลับ

**จบแล้วควรเห็น:** ไม่ใส่ `-p` แต่ไปหามะลิ แล้วกลับเป็น `default` ในกล่องสุดท้าย

กล่องที่ 25-28 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 25: สลับตัวหลักเป็นมะลิ 📋

1. **ทำไปเพื่ออะไร:** รู้จักค่าที่ค้างไว้จนลืม (กับดักที่ 3)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes profile use lab55-barista
   ```

   **คำสั่งนี้ทำอะไร:** ให้คำสั่งที่ไม่ใส่ -p ไปหามะลิ

   **แปลคำสั่งแบบง่าย:**
   - `profile use` = เลือกว่าคำสั่งที่**ไม่ใส่** `-p` จะไปหาตัวไหน ค่านี้ค้างไว้จนกว่าจะสลับกลับ

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `set_active_profile()` `hermes_cli/profiles.py:1954` · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ `hermes-data\active_profile` · **ต้องทำกล่องสลับกลับด้วย**
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** จากนี้คำสั่งที่ไม่ใส่ -p จะไปหามะลิทั้งหมด

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ค่านี้อยู่ในไฟล์ จึงไม่หายแม้ปิดหน้าต่าง CMD

   ```text
   Switched to: lab55-barista
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Switched to: lab55-barista` | สลับแล้ว | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Profile '...' does not exist` = พิมพ์ชื่อผิด ดูชื่อจริงด้วย `docker compose exec -T hermes hermes profile list` · undo: กล่อง "สลับกลับเป็น default"
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\active_profile
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\active_profile** (เขียนชื่อลงไฟล์): hermes (CLI ใน container) → hermes-data\active_profile
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 26: ดูไฟล์ที่จำค่านี้ 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าค่าค้างอยู่ที่ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\active_profile
   ```

   **คำสั่งนี้ทำอะไร:** แสดงไฟล์ active_profile

   **แปลคำสั่งแบบง่าย:**
   - `type` = พิมพ์เนื้อไฟล์ขึ้นจอ

4. **อธิบาย:** `type` = พิมพ์ไฟล์ขึ้นจอ (บท 01) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไฟล์มีแค่ชื่อเดียว

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ไม่มีไฟล์นี้ = default

   ```text
   lab55-barista
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `lab55-barista` | ตัวหลักตอนนี้ | ✅ ต้องเหมือน | อ่านโดย `hermes_cli/main.py:431` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `cannot find the file` = ใช้ default อยู่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\active_profile
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\active_profile** (อ่านไฟล์บน D:): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 27: ถามว่าตอนนี้เป็นใคร 📋

1. **ทำไปเพื่ออะไร:** วิธีเช็กก่อนสั่งงานสำคัญ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes profile
   ```

   **คำสั่งนี้ทำอะไร:** แสดง profile ที่คำสั่งนี้ไปหา

   **แปลคำสั่งแบบง่าย:**
   - `profile` = ถามว่าตอนนี้คำสั่ง hermes ของคุณทำงานกับตัวไหน

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `profile` เฉย ๆ = ดูสถานะ (`_profile_status()` `hermes_cli/profile_cmd.py:87`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไม่ได้ใส่ -p แต่ไปหามะลิ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Path` = บ้านที่กำลังใช้
   - `Alias` = พิมพ์ lab55-barista แทน hermes -p lab55-barista ได้ (เฉพาะใน container)

   ```text
   Active profile: lab55-barista
   Path:           ~/profiles/lab55-barista
   Model:          claude-sonnet-5-5 (anthropic)
   Gateway:        running
   Skills:         44 installed
   Alias:          lab55-barista → hermes -p lab55-barista
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Active profile: lab55-barista` | คำสั่งไปหามะลิ (ข้อ U1) | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ขึ้น default = กล่องสลับยังไม่สำเร็จ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\active_profile
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\active_profile** (อ่าน active_profile): hermes (CLI ใน container) → hermes-data\active_profile
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 28: สลับกลับเป็น default 📋

1. **ทำไปเพื่ออะไร:** ไม่ให้บทถัดไปไปทำผิดตัว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes profile use default
   ```

   **คำสั่งนี้ทำอะไร:** ให้คำสั่งที่ไม่ใส่ -p กลับไปหาตัวหลัก

   **แปลคำสั่งแบบง่าย:**
   - `profile use` = เลือกว่าคำสั่งที่**ไม่ใส่** `-p` จะไปหาตัวไหน ค่านี้ค้างไว้จนกว่าจะสลับกลับ

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไม่เรียก Claude · เปลี่ยนอะไร: ลบไฟล์ `active_profile`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** กลับมาเป็นตัวหลักแล้ว

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - หลังจากนี้ใช้ `-p` ดีกว่า เพราะมีผลแค่คำสั่งเดียว

   ```text
   Switched to: default (~/.hermes)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Switched to: default` | กลับแล้ว | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ทำซ้ำได้ ไม่มีผลเสีย
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\active_profile
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\active_profile** (ลบไฟล์): hermes (CLI ใน container) → hermes-data\active_profile
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

---

### 🧪 การทดลองที่ 6: ตั้งนาฬิกาให้มะลิ แล้วพักเฉพาะมะลิ (cron และ gateway stop)

**ทำเพื่อ:** เข้าใจว่าแต่ละตัวมีสมุดนัดของตัวเอง แต่ใช้ gateway ตัวเดียวกัน และพักทีละตัวได้

**จบแล้วควรเห็น:** งานของมะลิเดินเอง พอพักมะลิ เวลาล่าสุดหยุดนิ่ง ส่วนตัวอื่นยัง `running`

กล่องที่ 29-38 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 29: สร้างโฟลเดอร์ scripts

1. **ทำไปเพื่ออะไร:** ที่วางสคริปต์ของงานตามเวลา
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-data\profiles\lab55-barista\scripts
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ D:\hermes-learn\hermes-data\profiles\lab55-barista\scripts

   **แปลคำสั่งแบบง่าย:**
   - `mkdir` = สร้างโฟลเดอร์

4. **อธิบาย:** `mkdir` = สร้างโฟลเดอร์ (บท 01) รวมโฟลเดอร์แม่ที่ยังไม่มี · cron ของ profile หาสคริปต์ในบ้านของตัวเอง ไม่ใช่ `hermes-data\scripts` · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `A subdirectory or file ... already exists.` = มีอยู่แล้ว ทำต่อได้ · undo: `rmdir D:\hermes-learn\hermes-data\profiles\lab55-barista\scripts` (ลบได้เฉพาะตอนว่าง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\profiles\lab55-barista\scripts
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\profiles\lab55-barista\scripts** (สร้างโฟลเดอร์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 30: วางสคริปต์ lab55_ping.py

1. **ทำไปเพื่ออะไร:** งานตามเวลาที่ไม่เสีย token
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\profiles\lab55-barista\scripts\lab55_ping.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ lab55_ping.py เพื่อวางโค้ด 2 บรรทัด

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\profiles\lab55-barista\scripts\lab55_ping.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. พิมพ์เวลาปัจจุบัน 1 บรรทัด

   ```python
   # lab55_ping.py: งานเล็ก ๆ ของมะลิ พิมพ์เวลาออกมา 1 บรรทัด (ไม่เรียก Claude)
   from datetime import datetime

   print("มะลิยังเฝ้าร้านอยู่", datetime.now().strftime("%H:%M"))
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/profiles/lab55-barista/scripts/lab55_ping.py` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `profiles\lab55-barista\scripts\lab55_ping.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\profiles\lab55-barista\scripts\lab55_ping.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\profiles\lab55-barista\scripts\lab55_ping.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\profiles\lab55-barista\scripts\lab55_ping.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/profiles/lab55-barista/scripts/lab55_ping.py` ทันที

#### ขั้นที่ 31: ตั้งนาฬิกาให้มะลิ 📋

1. **ทำไปเพื่ออะไร:** ดูว่าสมุดนัดแยกกันไหม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes -p lab55-barista cron create "every 1m" --name lab55-ping --script lab55_ping.py --no-agent --deliver local
   ```

   **คำสั่งนี้ทำอะไร:** ตั้งงานทุก 1 นาทีในบ้านของมะลิ

   **แปลคำสั่งแบบง่าย:**
   - `cron create` = ตั้งงานใหม่ลงสมุดนัด เหมือนตั้งนาฬิกาปลุก
   - `-p lab55-barista` = เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default)
   - `"every 1m"` = ทำซ้ำทุก 1 นาที (m = นาที, h = ชั่วโมง)
   - `--name lab55-ping` = ตั้งชื่องาน ไว้เรียกแทน id ยาว ๆ
   - `--script lab55_ping.py` = โปรแกรมที่ให้งานนี้รัน (อยู่ใน `scripts` ของ profile นั้น)
   - `--no-agent` = ไม่ใช้ Claude รันแค่โปรแกรม จึงไม่เสีย token
   - `--deliver local` = ผลของงานเก็บเป็นไฟล์ในเครื่องอย่างเดียว ไม่ส่งไปไหน

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ตัวเลือกเหมือนบท 53 · ไม่เรียก Claude · เปลี่ยนอะไร: เพิ่มงานใน `profiles\lab55-barista\cron\jobs.json`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** งานนี้เป็นของมะลิ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Created job` = id ของงาน ของคุณจะต่าง
   - `Next run` = เวลาไทย

   ```text
   Created job: e014d4e87faf
     Name: lab55-ping
     Schedule: every 1m
     Script: lab55_ping.py
     Mode: no-agent (script stdout delivered directly)
     Next run: 2026-12-23T09:34:37.223293+07:00
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Name: lab55-ping` | ชื่องาน | ✅ ต้องเหมือน |  |
   | 2 | `no-agent` | ไม่เสีย token | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `script not found` = วางสคริปต์ผิดบ้าน ดู path ในกล่องก่อน · undo: `docker compose exec -T hermes hermes -p lab55-barista cron remove lab55-ping`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → profiles\lab55-barista\cron\jobs.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → profiles\lab55-barista\cron\jobs.json** (เพิ่มงาน): hermes (CLI ใน container) → profiles\lab55-barista\cron\jobs.json
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 32: ดูสมุดนัดของมะลิ 📋

1. **ทำไปเพื่ออะไร:** เห็นว่างานอยู่บ้านไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes -p lab55-barista cron list
   ```

   **คำสั่งนี้ทำอะไร:** แสดงงานตามเวลาของมะลิ

   **แปลคำสั่งแบบง่าย:**
   - `cron list` = ดูงานทั้งหมดที่ตั้งไว้ และนัดครั้งถัดไป (มองไปข้างหน้า)
   - `-p lab55-barista` = เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default)

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** หัวตารางบอกชื่อ profile

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - วงเล็บในหัวตาราง = เจ้าของสมุด

   ```text
   ┌─────────────────────────────────────────────────────────────────────────┐
   │                         Scheduled Jobs (profile: lab55-barista)         │
   └─────────────────────────────────────────────────────────────────────────┘
   
     e014d4e87faf [active]
       Name:      lab55-ping
       Schedule:  every 1m
       Repeat:    ∞
       Next run:  2026-12-23T09:34:37.223293+07:00
       Deliver:   local
       Script:    lab55_ping.py
       Mode:      no-agent (script stdout delivered directly)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `(profile: lab55-barista)` | สมุดของมะลิ | ✅ ต้องเหมือน |  |
   | 2 | `lab55-ping` | งานของเรา | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Profile '...' does not exist` = พิมพ์ชื่อผิด ดูชื่อจริงด้วย `docker compose exec -T hermes hermes profile list`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → profiles\lab55-barista\cron\jobs.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → profiles\lab55-barista\cron\jobs.json** (อ่าน jobs.json): hermes (CLI ใน container) → profiles\lab55-barista\cron\jobs.json
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 33: ดูสมุดนัดของ default 📋

1. **ทำไปเพื่ออะไร:** เทียบกับกล่องก่อน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes cron list
   ```

   **คำสั่งนี้ทำอะไร:** แสดงงานตามเวลาของ default

   **แปลคำสั่งแบบง่าย:**
   - `cron list` = ดูงานทั้งหมดที่ตั้งไว้ และนัดครั้งถัดไป (มองไปข้างหน้า)

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** default ไม่เห็นงานของมะลิ (ข้อ G1)

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ถ้าของคุณมีงานอื่น ขอแค่ไม่มี lab55-ping

   ```text
   No scheduled jobs in profile 'default'.
   Create one with 'hermes cron create ...' or the /cron command in chat.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `profile 'default'` | สมุดของ default | ≈ ใกล้เคียง |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** มีงาน lab53 ค้างอยู่ = ยังไม่ได้เก็บกวาดบท 53 ไม่กระทบบทนี้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\cron\jobs.json** (อ่าน jobs.json): hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 34: รอ 2 นาทีแล้วดูว่างานเดินไหม 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า gateway ตัวเดียวเดินนาฬิกาให้มะลิด้วย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes -p lab55-barista cron runs --limit 3
   ```

   **คำสั่งนี้ทำอะไร:** แสดงรอบล่าสุดของงานในบ้านของมะลิ

   **แปลคำสั่งแบบง่าย:**
   - `cron runs` = ดูประวัติว่างานเคยทำรอบไหนบ้าง สำเร็จหรือพัง (มองย้อนหลัง)
   - `-p lab55-barista` = เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default)
   - `--limit 3` = แสดงแค่ 3 รายการล่าสุด

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · รอหลังตั้งงานราว 2 นาทีก่อนรัน · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** งานทำไปแล้วโดยไม่ต้องเปิด gateway เพิ่ม

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - 1 บรรทัด = 1 รอบ ของคุณอาจมี 1 ถึง 2 บรรทัด
   - เวลาท้ายบรรทัดเป็น UTC (ช้ากว่าไทย 7 ชั่วโมง) **จดเวลาล่าสุดไว้**

   ```text
   3c197e6fcb5b42aab92b0d8694f4ea71  completed  job=e014d4e87faf  source=builtin  2026-12-23T02:34:38.652114+00:00
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `completed` | รอบนี้สำเร็จ | ✅ ต้องเหมือน |  |
   | 2 | `source=builtin` | นาฬิกาใน gateway เป็นคนสั่ง | ✅ ต้องเหมือน | บท 53 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `No cron execution attempts recorded` = ยังไม่ถึงเวลา รออีก 1 นาที
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → profiles\lab55-barista\cron\executions.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → profiles\lab55-barista\cron\executions.db** (อ่านประวัติรอบ): hermes (CLI ใน container) → profiles\lab55-barista\cron\executions.db
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 35: พักมะลิ 📋

1. **ทำไปเพื่ออะไร:** หยุดตัวเดียวโดยไม่หยุดทั้งระบบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes -p lab55-barista gateway stop
   ```

   **คำสั่งนี้ทำอะไร:** ให้มะลิหยุดรับงานชั่วคราว

   **แปลคำสั่งแบบง่าย:**
   - `gateway stop` = พักงานเฉพาะตัวที่ระบุหลัง `-p` ตัวอื่นทำงานต่อ
   - `-p lab55-barista` = เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default)

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · **ห้ามลืม `-p`** ถ้าไม่ใส่จะเป็นการสั่ง gateway หลัก · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ `gateway.parked` ในบ้านของมะลิ
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** มะลิพัก ตัวอื่นทำงานต่อ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `parked` = จอดพักไว้
   - `bots and cron are stopped` = ทั้งบอทและนาฬิกาของมะลิหยุด

   ```text
   Profile 'lab55-barista' parked; its bots and cron are stopped. Start again with: hermes -p lab55-barista gateway start
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `parked; its bots and cron are stopped` | พักแล้ว | ✅ ต้องเหมือน | `hermes_cli/gateway_profile_lifecycle.py:155` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Profile '...' does not exist` = พิมพ์ชื่อผิด ดูชื่อจริงด้วย `docker compose exec -T hermes hermes profile list` · ลืม `-p` = Hermes หยุดทุกตัว แก้ด้วย `docker compose exec -T hermes hermes gateway start` · undo: กล่อง "เรียกมะลิกลับมา"
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)** (สร้าง gateway.parked): `parked_marker_path()` `hermes_cli/profiles.py:1086`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 36: ดูสถานะทุกตัวตอนมะลิพัก 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าหยุดแค่ตัวเดียว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes profile list
   ```

   **คำสั่งนี้ทำอะไร:** แสดง Hermes ทุกตัวและสถานะ

   **แปลคำสั่งแบบง่าย:**
   - `profile list` = ดูรายชื่อ Hermes ทุกตัวในเครื่องนี้ ◆ คือตัวที่ใช้อยู่

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** มะลิ stopped ส่วน default กับฝาแฝดยัง running

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ตอนพัก อย่าสั่ง `chat -p lab55-barista` เพราะคำสั่งจะค้าง (หัวข้อ 6.2)

   ```text
    Profile          Model                        Gateway      Alias        Distribution
    ───────────────    ───────────────────────────    ───────────    ───────────    ────────────────────
    ◆default         claude-sonnet-5-5            running      —            —
     lab55-barista   claude-sonnet-5-5            stopped      lab55-barista —
     lab55-twin      claude-sonnet-5-5            running      lab55-twin   —
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `stopped` | มะลิพักอยู่ (ข้อ G2) | ✅ ต้องเหมือน |  |
   | 2 | `lab55-twin` | ตัวอื่นไม่กระทบ | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** มะลิยัง running = กล่องก่อนหน้ายังไม่สำเร็จ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\ (บ้านของ default)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\ (บ้านของ default)** (อ่านสถานะ): hermes (CLI ใน container) → hermes-data\ (บ้านของ default)
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 37: 🔀 ลองอีกแบบ: รออีก 2 นาทีแล้วดูว่านาฬิกาหยุดไหม 📋

> 🤔 **ทายก่อนรัน:** รอ 2 นาทีเท่ากัน ก่อนพักกับหลังพัก จะมีรอบใหม่เพิ่มไหม

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่าพักจริง ไม่ใช่แค่ขึ้นป้าย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes -p lab55-barista cron runs --limit 3
   ```

   **คำสั่งนี้ทำอะไร:** แสดงรอบล่าสุดของงานอีกครั้ง

   **แปลคำสั่งแบบง่าย:**
   - `cron runs` = ดูประวัติว่างานเคยทำรอบไหนบ้าง สำเร็จหรือพัง (มองย้อนหลัง)
   - `-p lab55-barista` = เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default)
   - `--limit 3` = แสดงแค่ 3 รายการล่าสุด

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · รอ 2 นาทีหลังพัก แล้วเทียบกับเวลาที่จดไว้ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** เวลาล่าสุดเท่าเดิม แปลว่าไม่มีรอบใหม่

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - งานยังอยู่ในสมุด แค่ไม่มีคนเดินนาฬิกาให้

   ```text
   3c197e6fcb5b42aab92b0d8694f4ea71  completed  job=e014d4e87faf  source=builtin  2026-12-23T02:34:38.652114+00:00
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `completed` | รอบเดิม | ✅ ต้องเหมือน | id และเวลาต้องเท่ากล่องก่อน |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 34 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 34 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | สถานะมะลิ | running | stopped |
   | รอบใหม่ใน 2 นาที | มี | ไม่มี |

   **ได้เรียนรู้อะไรจากการเทียบ:** พัก profile = หยุดนาฬิกาของตัวนั้นด้วย งานในสมุดไม่หาย
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** มีรอบใหม่ 1 รอบที่เวลาใกล้ตอนพัก = รอบนั้นเริ่มก่อนพัก ปกติ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → profiles\lab55-barista\cron\executions.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → profiles\lab55-barista\cron\executions.db** (อ่านประวัติรอบ): hermes (CLI ใน container) → profiles\lab55-barista\cron\executions.db
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 38: เรียกมะลิกลับมา 📋

1. **ทำไปเพื่ออะไร:** คืนสภาพก่อนส่งออก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes -p lab55-barista gateway start
   ```

   **คำสั่งนี้ทำอะไร:** ให้มะลิกลับมาทำงาน

   **แปลคำสั่งแบบง่าย:**
   - `gateway start` = เรียกตัวที่พักไว้กลับมาทำงาน
   - `-p lab55-barista` = เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default)

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไม่เรียก Claude · เปลี่ยนอะไร: ลบ `gateway.parked`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** gateway หลักรับดูแลมะลิอีกครั้ง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ไม่มี process ใหม่ ใช้ gateway ตัวเดิม

   ```text
   Profile 'lab55-barista' served by the host gateway.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `served by the host gateway` | กลับมาแล้ว | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Profile '...' does not exist` = พิมพ์ชื่อผิด ดูชื่อจริงด้วย `docker compose exec -T hermes hermes profile list`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)** (ลบ gateway.parked): hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

---

### 🧪 การทดลองที่ 7: แพ็กมะลิเป็นไฟล์เดียว (profile export)

**ทำเพื่อ:** เข้าใจว่าไฟล์แพ็กมีข้อมูลส่วนตัวอะไรบ้าง ก่อนส่งให้คนอื่น

**จบแล้วควรเห็น:** ไม่มี `.env` ในไฟล์แพ็ก แต่มีความจำและประวัติแชต

กล่องที่ 39-40 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 39: แพ็กมะลิเป็นไฟล์เดียว 📋

1. **ทำไปเพื่ออะไร:** สำรอง หรือย้ายไปเครื่องอื่น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes profile export lab55-barista -o /opt/data/lab55/results/barista.tar.gz
   ```

   **คำสั่งนี้ทำอะไร:** แพ็กบ้านของมะลิเป็น barista.tar.gz

   **แปลคำสั่งแบบง่าย:**
   - `profile export` = แพ็กบ้านของ Hermes ตัวหนึ่งเป็นไฟล์เดียว
   - `-o /opt/data/lab55/results/barista.tar.gz` = ชื่อไฟล์ปลายทาง (o = output) เป็น path ใน container

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `export_profile()` `hermes_cli/profiles.py:2118` · path หลัง `-o` เป็นฝั่ง container · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใน `results`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ได้ไฟล์เดียวที่นำเข้าเครื่องอื่นได้

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ก่อนส่งให้ใคร ดูกล่องถัดไป

   ```text
   ✓ Exported 'lab55-barista' to /opt/data/lab55/results/barista.tar.gz
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `✓ Exported 'lab55-barista'` | แพ็กสำเร็จ | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Profile '...' does not exist` = พิมพ์ชื่อผิด ดูชื่อจริงด้วย `docker compose exec -T hermes hermes profile list` · undo: `del D:\hermes-learn\hermes-data\lab55\results\barista.tar.gz`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → results\barista.tar.gz
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → results\barista.tar.gz** (เขียนไฟล์แพ็ก): hermes (CLI ใน container) → results\barista.tar.gz
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 40: ดูว่าในไฟล์แพ็กมีอะไรติดไป 📋

1. **ทำไปเพื่ออะไร:** จับของส่วนตัวก่อนส่งให้คนอื่น (กับดักที่ 4)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "tar -tzf /opt/data/lab55/results/barista.tar.gz | grep -E '/([.]env|SOUL[.]md|config[.]yaml|MEMORY[.]md|USER[.]md|state[.]db|jobs[.]json)$'"
   ```

   **คำสั่งนี้ทำอะไร:** แสดงเฉพาะไฟล์สำคัญ 7 ชนิดที่อยู่ในไฟล์แพ็ก

   **แปลคำสั่งแบบง่าย:**
   - `|` = ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ
   - `grep` = คัดเฉพาะบรรทัดที่มีคำที่หา

4. **อธิบาย:** `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงส่งต่อให้ container) · `tar -tzf` = ดูรายชื่อในไฟล์แพ็กโดยไม่แตก (t = list, z = gzip, f = ชื่อไฟล์) · `grep -E 'ก|ข'` = เก็บบรรทัดที่ตรงคำใดคำหนึ่ง · `[.]` = จุดจริง ๆ · `$` = ต้องจบตรงนั้น · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** API key ไม่ติดไป แต่ความจำและประวัติแชตติดไปครบ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ไม่มี `/.env` = Hermes ตัดไฟล์รหัสออกให้ (`hermes_cli/profiles.py:2107`)
   - `state.db` = ทุกข้อความที่เคยคุย
   - `MEMORY.md` = ทุกเรื่องที่จำ

   ```text
   lab55-barista/SOUL.md
   lab55-barista/config.yaml
   lab55-barista/cron/jobs.json
   lab55-barista/memories/MEMORY.md
   lab55-barista/state.db
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `lab55-barista/state.db` | ประวัติแชตติดไปด้วย (ข้อ E1) | ✅ ต้องเหมือน |  |
   | 2 | `lab55-barista/memories/MEMORY.md` | ความจำติดไปด้วย | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Cannot open` = ยังไม่ได้แพ็ก หรือชื่อไฟล์ผิด · มีบรรทัด `/.env` = API key ติดไปด้วย ห้ามส่งให้ใคร และจดลง diff.md
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (กรองผล) → results\barista.tar.gz
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → sh ใน container (กรองผล)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (กรองผล)
   - ③ **sh ใน container (กรองผล) → results\barista.tar.gz** (อ่านรายชื่อไฟล์): sh ใน container (กรองผล) → results\barista.tar.gz
   - ④ **sh ใน container (กรองผล) → CMD (cmd.exe)** (ส่งกลับเฉพาะบรรทัดที่กรองแล้ว): sh ใน container (กรองผล) → CMD (cmd.exe)

---

### 🧪 ตรวจหลักฐานของการทดลองที่ 1-7 (log และ token)

**ทำเพื่อ:** ยืนยันจากไฟล์จริงว่าสิ่งที่เห็นเกิดขึ้นจริง และรู้ว่าเสีย token ไปกับขั้นไหน

**จบแล้วควรเห็น:** ไฟล์ `tokens.md` และไฟล์ log ของทั้งสองตัวใน `lab55\results`

กล่องที่ 41-45 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 41: เก็บบรรทัด token เป็นไฟล์ tokens.md

1. **ทำไปเพื่ออะไร:** มีตัวเลขดิบของทั้ง 4 แชตไว้ส่งกลับ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr exit_code D:\hermes-learn\hermes-data\lab55\results\a*.jsonl > D:\hermes-learn\hermes-data\lab55\results\tokens.md
   ```

   **คำสั่งนี้ทำอะไร:** เก็บบรรทัดผลของ 4 แชตลงไฟล์เดียว

   **แปลคำสั่งแบบง่าย:**
   - `findstr` = คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows)
   - `exit_code` = คำที่มีเฉพาะในบรรทัดสรุปผลของแต่ละแชต จึงใช้หาบรรทัดนั้น
   - `*.jsonl` = ทุกไฟล์ที่ลงท้ายด้วย .jsonl (`*` = อะไรก็ได้)
   - `> ...\tokens.md` = เก็บผลลงไฟล์ `tokens.md` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** `a*.jsonl` = ทุกไฟล์ที่ขึ้นต้นด้วย a · `>` = เขียนผลลงไฟล์แทนจอ · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ `tokens.md`
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ results · อยากตรวจ: เปิด `results\tokens.md` ใน VS Code ต้องมี 4 บรรทัด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab55\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (พิมพ์คำสั่ง): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab55\results\ (ผลทดลอง)** (เขียน tokens.md): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 42: ตรวจ agent.log ของทั้งสองตัว 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า log แยกตาม profile
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -H -F 'API call #' /opt/data/logs/agent.log /opt/data/profiles/lab55-barista/logs/agent.log | tail -n 8"
   ```

   **คำสั่งนี้ทำอะไร:** แสดงบรรทัดเรียก Claude 8 บรรทัดท้ายจาก log สองไฟล์

   **แปลคำสั่งแบบง่าย:**
   - `logs/agent.log` = สมุดบันทึกการทำงานของ Hermes
   - `grep` = คัดเฉพาะบรรทัดที่มีคำที่หา
   - `-F` = หาคำตรงตัวตามที่พิมพ์
   - `|` = ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ
   - `tail -n 8` = ดูเฉพาะ 8 บรรทัดท้าย (ของใหม่สุดมักอยู่ท้าย)

4. **อธิบาย:** `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงส่งต่อให้ container) · `grep -H` = บอกชื่อไฟล์หน้าบรรทัด · `-F` = ค้นตรงตัว · เวลาใน log เป็นเวลาของ container (UTC ช้ากว่าเวลาไทย 7 ชั่วโมง บท 49) · ของคุณมีบรรทัดเก่าจากบทก่อน ๆ อยู่ด้านบน ให้ดูบรรทัดท้าย ๆ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** การเรียก Claude ของมะลิอยู่ใน log ของมะลิ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - a1 กับ a4 มี `#1` และ `#2` เพราะใช้ tool จึงเรียก Claude 2 รอบ
   - `in=` `out=` `cache=` = token ของรอบนั้น
   - 3 บรรทัดแรกของคุณเป็นของ default อาจเป็นของบทก่อน

   ```text
   /opt/data/logs/agent.log:2026-12-23 02:33:07,893 INFO [local-abaade45…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=10502 out=45 total=10547 latency=0.0s write=10357 id=msg_mockf1ad18eaa0
   /opt/data/profiles/lab55-barista/logs/agent.log:2026-12-23 02:33:01,603 INFO [local-216c2305…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=10375 out=87 total=10462 latency=0.1s cache=10282/10375 (99%) id=msg_mock0b8a88978b
   /opt/data/profiles/lab55-barista/logs/agent.log:2026-12-23 02:33:01,765 INFO [local-216c2305…] agent.conversation_loop: API call #2: model=claude-sonnet-5-5 provider=anthropic in=10448 out=34 total=10482 latency=0.1s cache=10265/10448 (98%) write=91 id=msg_mock73e03536e5
   /opt/data/profiles/lab55-barista/logs/agent.log:2026-12-23 02:33:04,534 INFO [local-894a7541…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=10589 out=48 total=10637 latency=0.0s cache=10444/10589 (99%) id=msg_mock6d3651f1b9
   /opt/data/profiles/lab55-barista/logs/agent.log:2026-12-23 02:33:16,659 INFO [local-cb502918…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=10517 out=62 total=10579 latency=0.0s cache=10408/10517 (99%) id=msg_mockf677ab9ef2
   /opt/data/profiles/lab55-barista/logs/agent.log:2026-12-23 02:33:16,792 INFO [local-cb502918…] agent.conversation_loop: API call #2: model=claude-sonnet-5-5 provider=anthropic in=10569 out=54 total=10623 latency=0.0s cache=10391/10569 (98%) write=65 id=msg_mock38a67a2535
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `/opt/data/profiles/lab55-barista/logs/agent.log` | log ของมะลิ | ✅ ต้องเหมือน |  |
   | 2 | `/opt/data/logs/agent.log` | log ของ default (a3) | ✅ ต้องเหมือน |  |
   | 3 | `API call #2` | รอบหลังใช้ tool | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไม่มีบรรทัดของมะลิ = a1 ไปผิดบ้าน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (กรองผล) → profiles\lab55-barista\logs\agent.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → sh ใน container (กรองผล)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (กรองผล)
   - ③ **sh ใน container (กรองผล) → profiles\lab55-barista\logs\agent.log** (ค้นบรรทัด API call): sh ใน container (กรองผล) → profiles\lab55-barista\logs\agent.log
   - ④ **sh ใน container (กรองผล) → CMD (cmd.exe)** (ส่งกลับเฉพาะบรรทัดที่กรองแล้ว): sh ใน container (กรองผล) → CMD (cmd.exe)

#### ขั้นที่ 43: ตรวจ gateway.log 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า gateway รับและปล่อยมะลิจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -F '[MULTIPLEX]' /opt/data/logs/gateway.log | tail -n 8"
   ```

   **คำสั่งนี้ทำอะไร:** แสดง 8 บรรทัดท้ายเรื่องการดูแลหลาย profile

   **แปลคำสั่งแบบง่าย:**
   - `grep` = คัดเฉพาะบรรทัดที่มีคำที่หา
   - `-F` = หาคำตรงตัวตามที่พิมพ์
   - `|` = ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ
   - `tail -n 8` = ดูเฉพาะ 8 บรรทัดท้าย (ของใหม่สุดมักอยู่ท้าย)

4. **อธิบาย:** `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงส่งต่อให้ container) · เวลาใน log เป็นเวลาของ container (UTC ช้ากว่าเวลาไทย 7 ชั่วโมง บท 49) · ของคุณมีบรรทัดเก่าจากบทก่อน ๆ อยู่ด้านบน ให้ดูบรรทัดท้าย ๆ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** เห็นลำดับ: รับดูแล → ปล่อยตอนพัก → รับใหม่

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Now serving` = เริ่มดูแล
   - `Re-scanned` = อ่าน config ใหม่หลังไฟล์เปลี่ยน
   - `unserved` = เลิกดูแลเพราะสั่งพัก

   ```text
   2026-12-23 02:32:53,379 INFO gateway.run_profile_reconcile: [MULTIPLEX] Now serving profile 'lab55-barista' (0 adapter(s) connected; control-socket)
   2026-12-23 02:33:09,710 INFO gateway.run_profile_reconcile: [MULTIPLEX] Re-scanned profile 'lab55-barista' after config/.env change (0 adapter(s) connected)
   2026-12-23 02:33:20,722 INFO gateway.run_profile_reconcile: [MULTIPLEX] Now serving profile 'lab55-twin' (0 adapter(s) connected; control-socket)
   2026-12-23 02:33:21,431 INFO gateway.run_profile_reconcile: [MULTIPLEX] Re-scanned profile 'lab55-barista' after config/.env change (0 adapter(s) connected)
   2026-12-23 02:33:40,342 INFO gateway.run_profile_reconcile: [MULTIPLEX] Re-scanned profile 'lab55-barista' after config/.env change (0 adapter(s) connected)
   2026-12-23 02:33:40,829 INFO gateway.run_profile_reconcile: [MULTIPLEX] Re-scanned profile 'lab55-twin' after config/.env change (0 adapter(s) connected)
   2026-12-23 02:36:02,942 INFO gateway.run_profile_reconcile: [MULTIPLEX] Profile 'lab55-barista' unserved — 1 adapter(s) stopped and unrouted
   2026-12-23 02:38:25,255 INFO gateway.run_profile_reconcile: [MULTIPLEX] Now serving profile 'lab55-barista' (0 adapter(s) connected; control-socket)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Now serving profile 'lab55-barista'` | รับดูแลมะลิ (ข้อ L1) | ✅ ต้องเหมือน | `gateway/run_profile_reconcile.py:341` |
   | 2 | `Profile 'lab55-barista' unserved` | ตอนพัก | ✅ ต้องเหมือน | `gateway/run_profile_reconcile.py:627` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไม่มีบรรทัด = log ถูกหมุนไป `gateway.log.1`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (กรองผล) → logs\gateway.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → sh ใน container (กรองผล)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (กรองผล)
   - ③ **sh ใน container (กรองผล) → logs\gateway.log** (ค้น [MULTIPLEX]): sh ใน container (กรองผล) → logs\gateway.log
   - ④ **sh ใน container (กรองผล) → CMD (cmd.exe)** (ส่งกลับเฉพาะบรรทัดที่กรองแล้ว): sh ใน container (กรองผล) → CMD (cmd.exe)

#### ขั้นที่ 44: ตรวจ errors.log ของทั้งสองตัว 📋

1. **ทำไปเพื่ออะไร:** แน่ใจว่าไม่มีอะไรพังแบบเงียบ ๆ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -H -F ERROR /opt/data/logs/errors.log /opt/data/profiles/lab55-barista/logs/errors.log | tail -n 5"
   ```

   **คำสั่งนี้ทำอะไร:** ค้น ERROR 5 บรรทัดท้ายจาก log สองไฟล์

   **แปลคำสั่งแบบง่าย:**
   - `logs/errors.log` = สมุดบันทึกเฉพาะคำเตือนและ error
   - `grep` = คัดเฉพาะบรรทัดที่มีคำที่หา
   - `-F` = หาคำตรงตัวตามที่พิมพ์
   - `|` = ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ
   - `tail -n 5` = ดูเฉพาะ 5 บรรทัดท้าย (ของใหม่สุดมักอยู่ท้าย)

4. **อธิบาย:** `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงส่งต่อให้ container) · ดูวันที่หน้าบรรทัด ถ้าเก่ากว่าวันนี้เป็นของบทก่อน · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ใน cloud ไม่มี ERROR

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - จอว่างคือผลที่ดี

   ```text
   (ไม่มีบรรทัด = ไม่มี ERROR)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ไม่มี ERROR` | ไม่มีอะไรพัง | ≈ ใกล้เคียง |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** มี ERROR ของวันนี้ = คัดลง diff.md · `No such file or directory` = ตัวนั้นยังไม่เคยมี error ข้ามได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (กรองผล) → hermes-data\logs\errors.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → sh ใน container (กรองผล)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (กรองผล)
   - ③ **sh ใน container (กรองผล) → hermes-data\logs\errors.log** (ค้น ERROR): sh ใน container (กรองผล) → hermes-data\logs\errors.log
   - ④ **sh ใน container (กรองผล) → CMD (cmd.exe)** (ส่งกลับเฉพาะบรรทัดที่กรองแล้ว): sh ใน container (กรองผล) → CMD (cmd.exe)

#### ขั้นที่ 45: เก็บ log เป็นไฟล์ผลทดลอง

1. **ทำไปเพื่ออะไร:** มีหลักฐานไว้หลังลบมะลิ เพราะ log ของมะลิจะหายไปพร้อมบ้าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /c:"API call #" D:\hermes-learn\hermes-data\profiles\lab55-barista\logs\agent.log > D:\hermes-learn\hermes-data\lab55\results\agent-barista.log
   ```

   **คำสั่งนี้ทำอะไร:** คัดบรรทัดเรียก Claude ของมะลิเก็บลงไฟล์

   **แปลคำสั่งแบบง่าย:**
   - `logs/agent.log` = สมุดบันทึกการทำงานของ Hermes
   - `findstr` = คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows)
   - `/c:"..."` = หาทั้งวลีที่มีเว้นวรรค
   - `> ...\agent-barista.log` = เก็บผลลงไฟล์ `agent-barista.log` แทนการขึ้นจอ (ทับของเดิม)

4. **อธิบาย:** `/c:"..."` = ค้นทั้งวลี · `>` = เขียนลงไฟล์ · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ `agent-barista.log`
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `Cannot open` = path ผิด หรือลบมะลิไปแล้ว
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab55\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab55\results\ (ผลทดลอง)** (เขียน agent-barista.log): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

---

### 🧪 การทดลองที่ 8: ลบมะลิ แล้วกู้คืนจากไฟล์แพ็ก (profile delete และ import)

**ทำเพื่อ:** เข้าใจว่าการลบเอาไปทั้งบ้าน และพิสูจน์ว่าไฟล์แพ็กใช้เป็นไฟล์สำรองได้จริง

**จบแล้วควรเห็น:** มะลิกลับมาพร้อมห้องแชตเดิม

กล่องที่ 46-49 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 46: ลบฝาแฝด

1. **ทำไปเพื่ออะไร:** เก็บกวาด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes profile delete lab55-twin --yes
   ```

   **คำสั่งนี้ทำอะไร:** ลบ lab55-twin ทั้งบ้าน

   **แปลคำสั่งแบบง่าย:**
   - `profile delete` = ลบ Hermes ตัวนั้นทั้งบ้าน กู้คืนไม่ได้ถ้าไม่ได้ export ไว้
   - `--yes` = ตอบตกลงไว้ล่วงหน้า ไม่ต้องพิมพ์ชื่อยืนยัน

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `delete_profile()` `hermes_cli/profiles.py:1699` · **ตรวจชื่อก่อนกด Enter** ลบแล้วไม่เข้าถังขยะ · บรรทัด `Gateway is running — it will be stopped` หมายถึงเลิกดูแลเฉพาะตัวที่ลบ gateway หลักยังทำงาน · ไม่เรียก Claude · เปลี่ยนอะไร: โฟลเดอร์ `profiles\lab55-twin` หายไป
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   ```text
   Profile: lab55-twin
   Path:    /opt/data/profiles/lab55-twin
   Model:   claude-sonnet-5-5 (anthropic)
   Skills:  44
   
   This will permanently delete:
     • All config, API keys, memories, sessions, skills, cron jobs
     • Command alias (/opt/data/.local/bin/lab55-twin)
     ⚠ Gateway is running — it will be stopped.
   ✓ Removed /opt/data/.local/bin/lab55-twin
   ✓ Removed /opt/data/profiles/lab55-twin
   
   Profile 'lab55-twin' deleted.
   ```
6. **ถ้า error:** `does not exist` = ลบไปแล้ว
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\profiles\lab55-twin\ (บ้านของฝาแฝด)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\profiles\lab55-twin\ (บ้านของฝาแฝด)** (ลบบ้าน): hermes (CLI ใน container) → hermes-data\profiles\lab55-twin\ (บ้านของฝาแฝด)
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 47: ลบมะลิ

1. **ทำไปเพื่ออะไร:** เก็บกวาด (ยังมีไฟล์แพ็กใน results)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes profile delete lab55-barista --yes
   ```

   **คำสั่งนี้ทำอะไร:** ลบ lab55-barista ทั้งบ้าน

   **แปลคำสั่งแบบง่าย:**
   - `profile delete` = ลบ Hermes ตัวนั้นทั้งบ้าน กู้คืนไม่ได้ถ้าไม่ได้ export ไว้
   - `--yes` = ตอบตกลงไว้ล่วงหน้า ไม่ต้องพิมพ์ชื่อยืนยัน

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ความจำ ห้องแชต และงาน cron ของมะลิหายไปด้วย · gateway หลักยังทำงาน · ไม่เรียก Claude · เปลี่ยนอะไร: โฟลเดอร์ `profiles\lab55-barista` หายไป
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   ```text
   Profile: lab55-barista
   Path:    /opt/data/profiles/lab55-barista
   Model:   claude-sonnet-5-5 (anthropic)
   Skills:  44
   
   This will permanently delete:
     • All config, API keys, memories, sessions, skills, cron jobs
     • Command alias (/opt/data/.local/bin/lab55-barista)
     ⚠ Gateway is running — it will be stopped.
   ✓ Removed /opt/data/.local/bin/lab55-barista
   ✓ Removed /opt/data/profiles/lab55-barista
   
   Profile 'lab55-barista' deleted.
   ```
6. **ถ้า error:** `does not exist` = ลบไปแล้ว · undo: กล่องถัดไป (กู้คืนจากไฟล์แพ็ก)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)** (ลบบ้าน): hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 48: กู้มะลิคืนจากไฟล์แพ็ก 📋

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่าไฟล์สำรองใช้ได้จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes profile import /opt/data/lab55/results/barista.tar.gz
   ```

   **คำสั่งนี้ทำอะไร:** แตกไฟล์แพ็กกลับมาเป็น profile เดิม

   **แปลคำสั่งแบบง่าย:**
   - `profile import` = แตกไฟล์ที่ export ไว้กลับมาเป็น Hermes 1 ตัว

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `import_profile()` `hermes_cli/profiles.py:2149` · ชื่อมาจากโฟลเดอร์ในไฟล์แพ็ก · ไม่เรียก Claude · เปลี่ยนอะไร: โฟลเดอร์ `profiles\lab55-barista` กลับมา
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** บ้านทั้งหลังกลับมาจากไฟล์เดียว

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ยังแชตไม่ได้ทันที เพราะไฟล์แพ็กไม่มี `.env` และสิทธิ์โฟลเดอร์กว้างไป (หัวข้อ 6.2)

   ```text
   ✓ Imported profile 'lab55-barista' at /opt/data/profiles/lab55-barista
     Wrapper created: /opt/data/.local/bin/lab55-barista
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `✓ Imported profile 'lab55-barista'` | กู้สำเร็จ | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Archive not found` = path ผิด ต้องเป็นฝั่ง container · `already exists` = ยังไม่ได้ลบมะลิ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)** (แตกไฟล์กลับ): hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 49: ดูว่าประวัติแชตกลับมาด้วยไหม 📋

1. **ทำไปเพื่ออะไร:** เห็นชัดว่าไฟล์แพ็กมีบทสนทนาอยู่จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes -p lab55-barista sessions list --all --limit 3
   ```

   **คำสั่งนี้ทำอะไร:** แสดงห้องแชตของมะลิที่กู้มา

   **แปลคำสั่งแบบง่าย:**
   - `sessions list` = ดูรายชื่อห้องแชต พร้อม id ของแต่ละห้อง
   - `-p lab55-barista` = เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default)
   - `--all` = รวมห้องที่สั่งจากไฟล์ (oneshot) ด้วย ปกติถูกซ่อน
   - `--limit 3` = แสดงแค่ 3 รายการล่าสุด

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ห้องเดิมกลับมาครบ คนที่ได้ไฟล์นี้ไปก็เห็นเหมือนกัน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - นี่คือเหตุผลที่ต้องตรวจก่อนส่งไฟล์แพ็กให้คนอื่น

   ```text
   Preview                                Workspace          Last Active   Src              ID
   ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
   อ่านไฟล์ /opt/data/workspace/owner-n   hermes             11m ago       oneshot          local-cb502918…
   ร้านเราสั่งนมจากเจ้าไหน วันอะไร ตอบจ   hermes             11m ago       oneshot          local-894a7541…
   ช่วยจำไว้ถาวรด้วย: ร้านสั่งนมจากฟาร์   hermes             11m ago       oneshot          local-216c2305…
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ช่วยจำไว้ถาวรด้วย` | ห้อง a1 กลับมา (ข้อ E2) | ✅ ต้องเหมือน |  |
   | 2 | `อ่านไฟล์ /opt/data/workspace` | ห้อง a4 กลับมา | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Profile '...' does not exist` = พิมพ์ชื่อผิด ดูชื่อจริงด้วย `docker compose exec -T hermes hermes profile list`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)** (อ่าน state.db ที่กู้มา): hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

---

### 🧪 คืนค่าให้ Hermes: เอาทุกอย่างที่เพิ่มในบทนี้ออก

**ทำเพื่อ:** ให้เหลือ Hermes ตัวหลักตัวเดียวเหมือนก่อนเริ่มบท ของที่ทดลองจะได้ไม่ไปกวนบทถัดไป (เหลือไฟล์ผลใน `lab55`, ห้องแชต a3 ของ default และบรรทัด `multiplex_profiles` ซึ่งปล่อยไว้ได้)

**จบแล้วควรเห็น:** `profile list` เหลือแค่ `default` และไม่มี `owner-note.txt` แล้ว

กล่องที่ 50-52 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 50: ลบมะลิรอบสุดท้าย

1. **ทำไปเพื่ออะไร:** เก็บกวาดให้เหลือ default
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes profile delete lab55-barista --yes
   ```

   **คำสั่งนี้ทำอะไร:** ลบ lab55-barista ที่กู้คืนมา

   **แปลคำสั่งแบบง่าย:**
   - `profile delete` = ลบ Hermes ตัวนั้นทั้งบ้าน กู้คืนไม่ได้ถ้าไม่ได้ export ไว้
   - `--yes` = ตอบตกลงไว้ล่วงหน้า ไม่ต้องพิมพ์ชื่อยืนยัน

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · เหมือนกล่องลบมะลิ · ไม่เรียก Claude · เปลี่ยนอะไร: โฟลเดอร์ `profiles\lab55-barista` หายไป
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · แสดงแค่บรรทัดท้าย · ยังไม่ได้ทดสอบบน Windows
   ```text
   Profile 'lab55-barista' deleted.
   ```
6. **ถ้า error:** `does not exist` = ลบไปแล้ว
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)** (ลบบ้าน): hermes (CLI ใน container) → hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 51: ลบไฟล์ของ default ที่สร้างไว้

1. **ทำไปเพื่ออะไร:** คืน workspace ให้เหมือนเดิม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   del D:\hermes-learn\hermes-data\workspace\owner-note.txt
   ```

   **คำสั่งนี้ทำอะไร:** ลบ owner-note.txt
4. **อธิบาย:** `del` = ลบไฟล์ (บท 02) · เปลี่ยนอะไร: ไฟล์หายไป
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `Could Not Find` = ลบไปแล้ว
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\workspace\owner-note.txt
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\workspace\owner-note.txt** (ลบไฟล์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 52: ยืนยันว่าเก็บกวาดครบ 📋

1. **ทำไปเพื่ออะไร:** ปิดท้ายบทอย่างสะอาด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes profile list
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าเหลือแค่ default

   **แปลคำสั่งแบบง่าย:**
   - `profile list` = ดูรายชื่อ Hermes ทุกตัวในเครื่องนี้ ◆ คือตัวที่ใช้อยู่

4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** เหลือ default ตัวเดียวเหมือนตอนเริ่ม

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `multiplex_profiles: true` ใน config.yaml และโฟลเดอร์ `profiles\.deleted` ยังอยู่ ไม่มีผลเสีย

   ```text
    Profile          Model                        Gateway      Alias        Distribution
    ───────────────    ───────────────────────────    ───────────    ───────────    ────────────────────
    ◆default         claude-sonnet-5-5            running      —            —
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `◆default` | ตัวหลักอยู่ครบ (ข้อ Z1) | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ยังมี lab55 = ทำกล่องลบตัวนั้นอีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\ (บ้านของ default)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\ (บ้านของ default)** (ค้นโฟลเดอร์ profiles): hermes (CLI ใน container) → hermes-data\ (บ้านของ default)
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

---

### 🧪 ให้คะแนนตัวเองและส่งผล

**ทำเพื่อ:** เช็กว่าเข้าใจแต่ละการทดลองจริงไหม และส่งผลจาก Windows มาอัปเดตบท

**จบแล้วควรเห็น:** ไฟล์ `score.md`, `diff.md` และ `tokens.md` ครบ พร้อมส่งในข้อความเดียว

กล่องที่ 53-56 · เรียก Claude: ไม่เรียก

#### ขั้นที่ 53: วางแบบให้คะแนน score.md

1. **ทำไปเพื่ออะไร:** ให้คะแนนผลทดลองของตัวเองด้วยเฉลยที่เขียนไว้ก่อน (แบบบท 49-52)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab55\results\score.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ score.md เพื่อวางแบบให้คะแนน แล้วติ๊ก/กรอกตามผลจริงของคุณ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab55\results\score.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. P/M = ตัวตนและความจำ, W/C/U/E = กับดัก 4 จุด, G/T/L/Z = cron, token, log, เก็บกวาด
   2. คำตอบทุกข้อหาได้จากผลของกล่องก่อนหน้า ไม่ต้องรันใหม่
   3. คำถามข้อ 2 ใช้ต่อตอนออกแบบระบบหลาย Hermes

   ```markdown
   # ให้คะแนนผลทดลองบท 55: profiles

   วันที่ทดลอง: ____ · โมเดล: ____ (ดูใน `hermes-data\config.yaml` หัวข้อ model)

   ## ก. เฉลยให้ติ๊ก (ติ๊ก [x] ข้อที่ผลของคุณตรง)

   ส่วนตัวตนและความจำ
   - [ ] P1 สร้างแล้วมีโฟลเดอร์ `hermes-data\profiles\lab55-barista` ที่มี config.yaml, SOUL.md และ state.db ของตัวเอง
   - [ ] M1 ประโยคเรื่องฟาร์มฟ้าอยู่ใน MEMORY.md ของ lab55-barista เท่านั้น ไม่อยู่ในไฟล์ความจำของ default
   - [ ] M2 a2 (มะลิ) ตอบว่าฟาร์มฟ้า ทุกวันจันทร์ และลงท้ายด้วย ☕
   - [ ] M3 🔀 a3 (default) ตอบว่าไม่ทราบ ทั้งที่เป็นคำถามไฟล์เดียวกัน
   - [ ] M4 ห้องแชตของมะลิไม่อยู่ในรายชื่อห้องของ default

   ส่วนกับดัก
   - [ ] W1 a4 มะลิอ่าน owner-note.txt ในโฟลเดอร์ของ default ได้ (กับดักที่ 1: profile ไม่ใช่กำแพง)
   - [ ] C1 lab55-twin มีความจำเรื่องฟาร์มฟ้าติดมา แต่ไม่มีห้องแชต (กับดักที่ 2: โคลนแล้วความจำติดไปด้วย)
   - [ ] U1 หลัง `profile use` คำสั่งที่ไม่ใส่ `-p` ไปทำงานที่มะลิ (กับดักที่ 3) และสลับกลับ default แล้ว
   - [ ] E1 ไฟล์ export ไม่มี .env แต่มี MEMORY.md และ state.db (กับดักที่ 4: ประวัติแชตติดไปด้วย)
   - [ ] E2 ลบมะลิแล้ว import กลับมา ห้องแชตเดิมกลับมาครบ

   ส่วน cron, log และเก็บกวาด
   - [ ] G1 งาน lab55-ping อยู่ในสมุดนัดของมะลิ ส่วน default ไม่มีงานนี้
   - [ ] G2 หลังพักมะลิ `profile list` ขึ้น stopped และ `cron runs` ไม่มีรอบใหม่
   - [ ] T1 ในบรรทัด result a1 กับ a4 ใช้ prompt รวม (ช่อง `tokens.input`) มากกว่า a2 กับ a3
   - [ ] L1 gateway.log มีทั้ง `Now serving profile` และ `unserved` ของ lab55-barista
   - [ ] Z1 เก็บกวาดแล้ว: `profile list` ไม่มี lab55-barista และ lab55-twin

   คะแนนเฉลย: ____ / 15

   ## ข. ความครบ

   ทำครบทุกกล่องไหม: ( ) ครบ  ( ) ขาดบางส่วน: ____  ( ) ขาดมาก

   ## ค. นาทีที่ต้องแก้เอง

   แก้เอง/รันซ้ำไปกี่นาที: ____ นาที · เพราะอะไร: ____

   ## ง. token (บรรทัดเต็มอยู่ใน results\tokens.md)

   turn ที่กิน token มากที่สุด: ____ · เพราะ: ____

   ## จ. คำถามสรุปท้าย (ตอบสั้น ๆ)

   1. งานแบบไหนควรแยก profile และแบบไหนใช้ profile เดียวก็พอ: ____
   2. ถ้าต้องกันไม่ให้ Hermes ตัวหนึ่งอ่านไฟล์ของอีกตัวจริง ๆ ต้องใช้อะไรแทน profile: ____
   3. ก่อนส่งไฟล์ export ให้คนอื่น ต้องลบหรือตรวจอะไรก่อน: ____
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab55/results/score.md` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab55\results\score.md`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab55\results\score.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab55\results\score.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab55\results\score.md** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab55/results/score.md` ทันที

#### ขั้นที่ 54: วางใบสรุปความต่าง diff.md

1. **ทำไปเพื่ออะไร:** จดเฉพาะกล่องที่ผลของคุณต่างจากบท แทนการแปะ log ยาว ๆ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab55\results\diff.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ diff.md เพื่อจดกล่องที่ผลต่างในความหมาย

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab55\results\diff.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ถ้าทุกกล่องตรง ปล่อยไว้ตามเดิม (`ไม่มีกล่องที่ต่าง`)
   2. ถ้ามีกล่องที่ต่าง ลบบรรทัดนั้น แล้วคัดแบบฟอร์มใน comment มากรอก
   3. สิ่งที่ต้องจด: tool ที่เรียกต่าง, ไฟล์ที่เกิดหรือไม่เกิด, error, กับดักที่หลุด

   ```markdown
   # ผลที่ต่างจากบท 55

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

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab55/results/diff.md` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab55\results\diff.md`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab55\results\diff.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab55\results\diff.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab55\results\diff.md** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab55/results/diff.md` ทันที

#### ขั้นที่ 55: รวมผล 3 ไฟล์แปะกลับในข้อความเดียว 📋

1. **ทำไปเพื่ออะไร:** ส่งผลทั้งบทให้ Claude อัปเดต PR ครั้งเดียว ไม่ต้องแปะทีละกล่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\lab55\results\diff.md D:\hermes-learn\hermes-data\lab55\results\tokens.md D:\hermes-learn\hermes-data\lab55\results\score.md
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
   # ให้คะแนนผลทดลองบท 55: profiles
   
   วันที่ทดลอง: ____ · โมเดล: ____ (ดูใน `hermes-data\config.yaml` หัวข้อ model)
   
   ## ก. เฉลยให้ติ๊ก (ติ๊ก [x] ข้อที่ผลของคุณตรง)
   
   ส่วนตัวตนและความจำ
   - [ ] P1 สร้างแล้วมีโฟลเดอร์ `hermes-data\profiles\lab55-barista` ที่มี config.yaml, SOUL.md และ state.db ของตัวเอง
   - [ ] M1 ประโยคเรื่องฟาร์มฟ้าอยู่ใน MEMORY.md ของ lab55-barista เท่านั้น ไม่อยู่ในไฟล์ความจำของ default
   - [ ] M2 a2 (มะลิ) ตอบว่าฟาร์มฟ้า ทุกวันจันทร์ และลงท้ายด้วย ☕
   - [ ] M3 🔀 a3 (default) ตอบว่าไม่ทราบ ทั้งที่เป็นคำถามไฟล์เดียวกัน
   - [ ] M4 ห้องแชตของมะลิไม่อยู่ในรายชื่อห้องของ default
   ...
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `P1 สร้างแล้ว` | ข้อแรกของเฉลย | ✅ ต้องเหมือน | ติ๊กตามผลจริง |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ภาษาไทยเพี้ยน = รัน `chcp 65001` (กล่องที่ 2) · `The system cannot find the file specified.` = ยังไม่ได้สร้างไฟล์นั้น ดูชื่อไฟล์ในบรรทัดก่อนหน้า
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab55\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab55\results\ (ผลทดลอง)** (อ่าน 3 ไฟล์บน D:): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 56: กลับไปที่ repo บทเรียน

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
ตัวเลขจาก `results\tokens.md` ใน cloud (mock) · **ของคุณจะต่าง แต่ลำดับควรคล้ายกัน** · ช่อง `tokens.input` ของบรรทัด result
| turn (เรียงจากแพงไปถูก) | prompt รวม (mock) | เพราะอะไร |
|---|---|---|
| a4-peek (มะลิอ่านไฟล์) | 21,086 | 2 รอบ: ขอ read_file → ตอบ |
| a1-remember (มะลิจด) | 20,823 | 2 รอบ: ขอ memory → ตอบ |
| a2-barista (มะลิตอบจากความจำ) | 10,589 | 1 รอบ มี SOUL.md และความจำของมะลิเพิ่มใน prompt |
| a3-default (default ตอบ) | 10,502 | 1 รอบ |
| profile, cron แบบ --no-agent, export | 0 | เป็นโค้ดล้วน ไม่เรียก Claude |
**สรุป:** การมีหลาย profile ไม่เพิ่ม token เอง สิ่งที่เพิ่มคือจำนวนรอบจาก tool · แต่ system prompt ของแต่ละตัวต่างกัน จึงแชร์ prompt cache กันได้ไม่เต็มที่ (ใน cloud a3 เป็น `cache_write` ล้วน) ต้องยืนยันกับผลจาก Windows

## 6.2 ปัญหาและอุปสรรคที่เจอ
ปัญหาที่เจอจริงตอนทดลองใน cloud (2026-12-23) และข้อจำกัดของ Hermes ที่พบ · **ผลจาก Windows ที่คุณส่งกลับมาจะถูกเพิ่มในตารางนี้** ใช้เขียนบันทึกฝึกงานได้
| ปัญหา | เจอที่ | สาเหตุ | วิธีแก้ / ข้อสรุป |
|---|---|---|---|
| สั่ง `-p lab55-barista chat` ตอนพักอยู่ แล้วคำสั่งค้าง | cloud | gateway ไม่ดูแลตัวที่พัก จึงไม่มีใครรับงาน รอ 60 วินาทีแล้วยังไม่จบและไม่มี error | เรียกกลับด้วย `gateway start` ก่อน ถ้าค้างแล้วกด Ctrl+C |
| ข้อความตอนโคลนไม่บอกว่าเอาความจำมาด้วย | cloud | `_CLONE_SUBDIR_FILES` (`hermes_cli/profiles.py:51`) คัดลอก MEMORY.md และ USER.md | ดูโฟลเดอร์ `memories` ของตัวใหม่ทุกครั้งหลังโคลน |
| กู้คืนด้วย `profile import` แล้วแชตขึ้น `unsafe_control_permissions` | cloud | โฟลเดอร์ที่กู้มาได้สิทธิ์ 0777 Hermes จึงไม่ยอมต่อ gateway (`hermes_cli/gateway_runtime_discovery.py:94`) | รัน `chmod go-w` ตามที่ข้อความบอก และใส่ API key ใหม่ เพราะไฟล์แพ็กไม่มี `.env` |
| พักก่อนถึงรอบแรก แล้ว `cron runs` ว่าง | cloud | งานยังไม่เคยทำ ไม่ใช่ cron พัง | รอให้มีรอบแรกก่อนพัก บทนี้จึงให้รอ 2 นาที |
| ลบมะลิแล้วมี ERROR `Named profile home does not exist` ใน errors.log | cloud | งาน cron ทุก 1 นาทียังเดินอยู่พอดีตอนที่บ้านถูกลบ | ข้ามได้ ถ้าไม่อยากให้เกิด ให้พักด้วย `gateway stop` ก่อนลบ |
| `multiplex_profiles: true` ค้างใน config.yaml หลังลบ | ข้อจำกัด | Hermes เขียนให้เองตอนมีตัวที่สอง และไม่ลบออก | ปล่อยไว้ได้ เหลือตัวเดียวก็ทำงานเหมือนเดิม |
| profile ไม่กันการอ่านไฟล์ข้ามกัน | ข้อจำกัด | ทุกตัวรันเป็น user เดียวกันใน container เดียว และ read_file ห้ามแค่ไฟล์รหัส (`agent/file_safety.py:545`) | ข้อมูลลับใช้ container แยกหรือ sandbox |
| ข้อจำกัดของการทดลองใน cloud | cloud | ไม่มี API key จริง คำตอบและ token มาจาก mock | รอผลจริงบน Windows แล้วแก้ตัวเลขในบท |

## 6.3 การทดลองเพิ่มที่น่าทำ (ถ้ามีเวลา)
| ลองอะไร | จะได้เห็นอะไร | วัดด้วย |
|---|---|---|
| (ทุกแถวให้ทำก่อนกล่องลบฝาแฝด) ใช้โมเดลคนละตัวกับ default ด้วย `-p lab55-barista config set model.default ...` | แต่ละ profile เลือกโมเดลเองได้ | บรรทัด `API call #` ช่อง `model=` |
| แก้ MEMORY.md ของฝาแฝดใน VS Code แล้วถาม p2 ทั้งสองตัว | หลังโคลนความจำแยกกันจริง | ช่อง `text` ในบรรทัด result |
| ให้มะลิเขียนไฟล์ แล้วให้ default อ่านต่อ | ส่งงานกันผ่านไฟล์ได้ เป็นฐานของระบบหลาย Hermes | ไฟล์ใน `hermes-data\lab55` |

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะ diff.md, tokens.md, score.md รวมในข้อความเดียวก่อน**

#### ขั้นที่ 57: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 55 ที่ยังอยู่ใน PR #117
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 117
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `claude/project-thread-vnooar` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 55 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-vnooar'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 58: เปิดเว็บบทเรียนดูบท 55

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/55-profiles.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 59: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 117` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 60: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 117
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 61: merge บท 55

1. **ทำไปเพื่ออะไร:** รวมบท 55 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 117 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 55 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 55 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#117 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 62: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 55 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 63: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 55 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 55 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #117 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 64: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 65: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #117 ...`
6. **ถ้า error:** ไม่เห็น #117 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 66: ติด tag lesson-55

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-55 --target main --title "Lesson 55" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-55 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-55` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-55
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-55 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-55 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 67: build เว็บและ /v/55/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/55/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/55/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/55/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #116
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 68: ปิดเว็บบทเรียน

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

**(1) แยก profile เมื่อหน้าที่ต่างกัน:** ความจำและตัวตนไม่ปนกัน แต่ละตัวจึงจำเฉพาะเรื่องของตัวเอง · **(2) profile ไม่ใช่กำแพง:** ใช้จัดระเบียบได้ แต่ใช้กันความลับไม่ได้ · **(3) ส่งงานกันผ่านไฟล์:** เพราะทุกตัวเห็นไฟล์เดียวกัน จึงให้ตัวหนึ่งเขียนแล้วอีกตัวอ่านต่อได้ทันที เป็นฐานของทีมหลาย Hermes · **(4) ใส่ `-p` ทุกครั้ง:** ชัดกว่าการสลับตัวหลักที่ค้างไว้ · **(5) ตรวจก่อนส่งออก:** ไฟล์ export ไม่มี API key แต่มีประวัติแชตและความจำทั้งหมด

## 9. Quiz

สอนมะลิให้จำแล้ว แต่ default ตอบว่าไม่ทราบ เพราะอะไร
   - Claude ลืม
   - ต้อง restart gateway
   - **ความจำอยู่ในบ้านของแต่ละ profile**
   - ใช้คนละโมเดล
   (กล่องที่ 13 · `tools/memory_tool.py:38`)
มีไฟล์เงินเดือนที่ Hermes ตัวหนึ่งต้องห้ามอ่าน ทำยังไงถึงกันได้จริง
   - **แยก container หรือใช้ sandbox ที่ไม่ mount ไฟล์นั้น**
   - สร้าง profile ใหม่
   - เขียนใน SOUL.md ว่าห้ามอ่าน
   - ใช้ profile use
   (profile ไม่แยกสิทธิ์ไฟล์ · กล่องที่ 21)
ไฟล์จาก profile export มีอะไรติดไปบ้าง
   - API key กับ SOUL.md
   - **ความจำและประวัติแชต แต่ไม่มี .env**
   - แค่ config.yaml
   - ไม่มีข้อมูลส่วนตัวเลย
   (กล่องที่ 40 · `hermes_cli/profiles.py:2107`)
อยากสั่ง Hermes ตัวที่สองแค่ครั้งเดียว ใช้อะไร
   - profile use
   - เปิด container ใหม่
   - แก้ config.yaml
   - **ใส่ `-p ชื่อ` ในคำสั่งนั้น**
   (หัวข้อ 2.2)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #117
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #117, tag `lesson-55`, `/v/55/` เปิดได้, ปิด issue #116

## 11. คำถามค้าง

- คำตอบและ token เป็นของ mock: รอผลจริงบน Windows ว่า Claude จริงบันทึกความจำในครั้งเดียวไหม และ a3 จะตอบไม่ทราบโดยไม่ค้นอะไรไหม
- โฟลเดอร์ของ profile บนไดรฟ์ D: จะได้สิทธิ์ 755 เหมือนใน cloud ไหม (ยังไม่ยืนยัน) ถ้าไม่ใช่ แชตกับมะลิจะขึ้น `unsafe_control_permissions`

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| profile ของ Hermes | Hermes อีกตัวในเครื่องเดียวกันที่มีโฟลเดอร์บ้านของตัวเอง ทั้งตัวตน ความจำ แชต และ cron (`hermes_cli/profiles.py:1340`) · คนละเรื่องกับ `profiles` ใน compose.yaml | พนักงานอีกคนในร้านเดียวกัน มีล็อกเกอร์ของตัวเอง |
| `active_profile` | ไฟล์ที่จำว่าคำสั่งที่ไม่ใส่ `-p` จะไปหาตัวไหน ไม่มีไฟล์ = default (`hermes_cli/profiles.py:1954`) | ป้ายหน้าเคาน์เตอร์ว่าวันนี้ใครรับสายหลัก |
| multiplex (gateway ตัวเดียวดูแลหลาย profile) | gateway process เดียวรับงานและเดินนาฬิกา cron ให้ทุก profile ไม่ต้องเปิดเพิ่ม (`hermes_cli/profiles.py:1098`) | ผู้จัดการคนเดียวดูแลพนักงานทุกคน |
| `profile export` (ไฟล์ `.tar.gz`) | แพ็กบ้านของ profile เป็นไฟล์เดียว ตัด `.env` ออก แต่ความจำและประวัติแชตยังอยู่ (`hermes_cli/profiles.py:2118`) | ย้ายล็อกเกอร์ทั้งตู้ใส่กล่อง ถอดกุญแจร้านออก แต่สมุดบันทึกยังอยู่ข้างใน |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [HERMES_HOME (/opt/data)](20-compose-hermes.md) (บท 20) · [profile (profiles: ["tools"])](09-run-site.md) (บท 09) · [SOUL.md](21-first-boot.md) (บท 21) · [ไฟล์ความจำ (MEMORY.md / USER.md)](51-memory.md) (บท 51) · [gateway](21-first-boot.md) (บท 21) · [cron ticker (นาฬิกาของ cron)](53-cron.md) (บท 53) · [sandbox (กล่องทรายสำหรับรันโค้ด)](44-docker-backend.md) (บท 44)
<!-- glossary:end -->
