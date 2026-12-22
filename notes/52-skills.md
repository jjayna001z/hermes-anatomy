# บท 52: skills

- Phase 5: State · บทที่ 3 · anatomy: `skills` · shell: [CMD] (Hermes ทำงานใน container ผ่าน `docker compose exec`) · [Container] ไม่ต้องเข้า
- issue #108 · PR #109 · หน้าเว็บ `site/lessons/52-skills.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> ผลตัวอย่างเป็นผลจริงจาก cloud (2026-12-21) กับ image v0.23.6 · **cloud ไม่มี API key จริง จึงใช้ mock server แทน Claude**: ไฟล์ skill, .usage.json, ledger, prompt-size และ log เป็นของจริง แต่คำตอบและตัวเลข token เป็นของ mock
> **เรียก Claude จริง 4 ครั้ง** · ไฟล์ที่สร้างเอง 7 ไฟล์ · ผลทดลองทั้งหมดอยู่ใน `hermes-data\lab52\results\` · **ยังไม่ได้ทดสอบบน Windows**
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** 1 turn ที่ใช้ skill เดินแบบนี้: **prompt จากไฟล์** → **gateway** → ตอนสร้าง system prompt Hermes อ่าน frontmatter ของ **SKILL.md ทุกตัว** แล้วทำเป็น**ดัชนีสั้น** (ชื่อ + คำอธิบาย) → ส่งไปหา **Claude** → Claude เห็นว่างานตรงกับ skill ไหนจึงเรียก **skill_view** โหลด**เนื้อหาเต็ม**ของ skill นั้น (รอบเพิ่ม) → ทำงานตามกติกาใน skill → การใช้ถูกนับใน **.usage.json** → ถ้าสั่งให้สร้าง skill ใหม่ Claude ใช้ **skill_manage** เขียนไฟล์ลง `skills\` และจดลง **.curator_ledger.jsonl** → ทุกรอบถูกจดใน **agent.log** → tokens.py ทำ**ตาราง token** แล้วคุณให้คะแนน

เส้นทางย่อ: prompt → gateway → ดัชนี skill → SKILL.md → Claude → skill_view → .usage.json → skill_manage → ตาราง token

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** ใบสั่ง (prompt) · ผู้จัดการ (gateway) · **สารบัญตำราอาหาร**ที่แปะหน้าครัว (ดัชนี skill) · ตู้ตำรา (โฟลเดอร์ skills) · หัวหน้าเชฟ (Claude) ที่เปิดตำราเฉพาะเล่มที่ต้องใช้ (skill_view) · สมุดนับว่าตำราเล่มไหนถูกเปิดกี่ครั้ง (.usage.json) · เชฟเขียนตำราเล่มใหม่เก็บเข้าตู้ (skill_manage) และจดในทะเบียน (ledger) · บิลแยกรายการ (ตาราง token)

1. **สถานี 1 · prompt อยู่ในไฟล์:** p1-p4 อยู่ใน hermes-data\lab52 = /opt/data/lab52 · --query-file อ่านตรง ไม่ผ่าน shell · *ร้านอาหาร:* ใบสั่งที่เขียนไว้แล้ว
2. **สถานี 2 · เข้า gateway:** --format stream-json ส่งงานให้ gateway ที่รันอยู่ (agent loop อยู่ที่นั่น บท 27) · *ร้านอาหาร:* ผู้จัดการรับออเดอร์
3. **สถานี 4 · อ่านตู้ skills:** Hermes เดินดูทุกโฟลเดอร์ใน skills\ อ่านเฉพาะ frontmatter (name, description) ของ SKILL.md · skill ที่อยู่ใน skills.disabled ถูกข้าม · *ร้านอาหาร:* เปิดตู้ดูสันตำราทุกเล่ม ไม่ได้อ่านข้างใน
4. **สถานี 3 · ดัชนีสั้นใน system prompt:** build_skills_system_prompt ทำรายการ ชื่อ: คำอธิบาย (ตัดที่ index_desc_limit) ใส่ใน <code>&lt;available_skills&gt;</code> · เพิ่ม skill 1 ตัว ดัชนียาวขึ้นแค่ ~166 B · *ร้านอาหาร:* สารบัญตำราที่แปะหน้าครัว
5. **สถานี 5 · Claude เห็นแค่ดัชนี:** system prompt + ดัชนี + schema tool + คำถาม ไปหา Claude · Claude ยังไม่เห็นกติกาข้างใน skill แค่รู้ว่ามีเล่มที่ตรงงาน · *ร้านอาหาร:* เชฟอ่านสารบัญแล้วรู้ว่าต้องหยิบเล่มไหน
6. **สถานี 6 · skill_view = รอบเพิ่ม:** Hermes อ่าน SKILL.md ทั้งไฟล์ส่งกลับเป็นผล tool · Claude ทำตามกติกา (หัวข้อ, ห้ามใส่รหัสผ่าน) แล้วเรียก read_file อ่าน today.md · *ร้านอาหาร:* เปิดตำราเล่มนั้นอ่านทั้งเล่ม
7. **สถานี 7 · นับการใช้:** skill_view เรียก bump_view และ bump_use → .usage.json มี view_count / use_count / last_used_at ต่อ skill · *ร้านอาหาร:* สมุดนับว่าตำราเล่มไหนถูกเปิดกี่ครั้ง
8. **สถานี 8 · สร้าง skill ใหม่:** p3 สั่งให้สร้าง thai-date · Claude ส่ง skill_manage (action create) → เขียน skills\lab52\thai-date\SKILL.md · record_created ใส่ created_by "learn" · ledger จด actor/action/skill · *ร้านอาหาร:* เชฟเขียนตำราเล่มใหม่เข้าตู้แล้วลงทะเบียน
9. **สถานี 9 · ตาราง token + คะแนน:** tokens.py แยก token ต่อ turn · เทียบ r1 (มี skill) กับ r2 (ปิด skill) · ตรวจ agent.log / gateway.log / errors.log แล้วติ๊ก score.md · *ร้านอาหาร:* บิลแยกรายการ แล้วลูกค้ากรอกใบประเมิน

### สถานีทีละสถานี

1. **prompt**
   - โปรแกรมทำอะไร: prompt ภาษาไทยเป็นไฟล์ใน `lab52\` · ใช้ซ้ำได้และเทียบผลมี/ไม่มี skill ได้
   - 🍜 ในร้านอาหาร: ใบสั่งที่เขียนไว้
   - เห็นได้ที่: ขั้นที่ 17, 21, 24, 28 · โค้ด: `hermes_cli/main_query_file.py:9`
   - ของที่ถืออยู่ในมือ:

   ```text
   --query-file /opt/data/lab52/p1-report.txt
   ```
2. **gateway**
   - โปรแกรมทำอะไร: agent loop อยู่ใน gateway · `gateway.log` จดว่ารับงานครบทุก turn
   - 🍜 ในร้านอาหาร: ผู้จัดการร้าน
   - เห็นได้ที่: ขั้นที่ 31 · โค้ด: `gateway/run_turn.py:172`
   - ของที่ถืออยู่ในมือ:

   ```text
   inbound message: platform=local ...
   ```
3. **ดัชนี skill**
   - โปรแกรมทำอะไร: system prompt มีแค่ **ชื่อ + คำอธิบายสั้น** ของทุก skill ใน `<available_skills>` ไม่ใช่เนื้อหาเต็ม · จึงเพิ่ม skill ได้เยอะโดย prompt โตนิดเดียว · **description ต้องเขียนให้ชัด** เพราะ Claude เลือกจากตรงนี้
   - 🍜 ในร้านอาหาร: สารบัญตำราหน้าครัว
   - เห็นได้ที่: ขั้นที่ 6, 14 · โค้ด: `agent/prompt_builder.py:1242` · `agent/prompt_builder.py:1305`
   - ของที่ถืออยู่ในมือ:

   ```text
   ดัชนี 3,174 B → 3,340 B (+166 B)
   ```
4. **ตู้ skills**
   - โปรแกรมทำอะไร: `hermes-data\skills\` = `/opt/data/skills` · 1 skill = 1 โฟลเดอร์ที่มี `SKILL.md` (frontmatter + เนื้อหา) · skill ที่มากับ image ถูก sync ลงมาพร้อม `.bundled_manifest` · ปิดด้วย `skills.disabled`
   - 🍜 ในร้านอาหาร: ตู้ตำรา
   - เห็นได้ที่: ขั้นที่ 4, 11-13, 19-22 · โค้ด: `hermes_constants.py:1407` · `agent/skill_utils.py:281`
   - ของที่ถืออยู่ในมือ:

   ```text
   skills\team-daily-report\SKILL.md (1,529 bytes)
   ```
5. **Claude**
   - โปรแกรมทำอะไร: Claude เลือก skill จากดัชนีเอง ไม่มีโค้ดใน Hermes บังคับ · ปิด skill แล้ว Claude ทำงานได้แต่ไม่รู้กติกาของทีม (หัวข้อผิด, อาจหลุดรหัสผ่านที่เป็นกับดัก)
   - 🍜 ในร้านอาหาร: หัวหน้าเชฟที่อ่านสารบัญ
   - เห็นได้ที่: ขั้นที่ 17, 21 · โค้ด: `agent/prompt_builder.py:1242`
   - ของที่ถืออยู่ในมือ:

   ```text
   r2-no-skill: read_file อย่างเดียว ไม่มี skill_view
   ```
6. **skill_view**
   - โปรแกรมทำอะไร: tool ที่โหลด SKILL.md เต็มไฟล์เข้าบทสนทนา = **รอบเพิ่ม 1 รอบ** ที่ส่งทั้งก้อนอีกครั้ง · นี่คือเหตุที่ turn ที่ใช้ skill กิน prompt มากกว่า
   - 🍜 ในร้านอาหาร: เปิดตำราทั้งเล่ม
   - เห็นได้ที่: ขั้นที่ 17, 28 · โค้ด: `tools/skills_tool.py:634`
   - ของที่ถืออยู่ในมือ:

   ```text
   r1: skill_view → read_file → ตอบ
   ```
7. **.usage.json**
   - โปรแกรมทำอะไร: นับ view_count / use_count / last_used_at ต่อ skill · `created_by` บอกว่าใครสร้าง (null = มากับ image หรือคุณวางเอง, "learn" = agent สร้างตอนคุยกับคุณ)
   - 🍜 ในร้านอาหาร: สมุดนับการเปิดตำรา
   - เห็นได้ที่: ขั้นที่ 9-10, 18, 26 · โค้ด: `tools/skill_usage.py:51` · `tools/skill_usage.py:502`
   - ของที่ถืออยู่ในมือ:

   ```text
   team-daily-report: view 1 · use 1
   thai-date: created_by "learn"
   ```
8. **skill_manage + ledger**
   - โปรแกรมทำอะไร: agent สร้าง/แก้/ลบ skill เองได้ผ่าน `skill_manage` · ทุกครั้งถูกจดลง `.curator_ledger.jsonl` (ใคร ทำอะไร กับ skill ไหน) · `hermes curator status` สรุปให้ดู
   - 🍜 ในร้านอาหาร: เชฟเขียนตำราใหม่ + ทะเบียนตำรา
   - เห็นได้ที่: ขั้นที่ 24-26, 33 · โค้ด: `tools/skill_manager_tool.py:471` · `tools/skill_ledger.py:298`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"actor": "agent", "action": "create", "skill": "thai-date"}
   ```
9. **ตาราง token**
   - โปรแกรมทำอะไร: tokens.py แยก ใหม่ / cache_read / cache_write / output ต่อ turn · `agent.log` มี `tool skill_view completed` ยืนยันว่าโหลด skill จริง · `errors.log` ต้องไม่มีบรรทัดใหม่
   - 🍜 ในร้านอาหาร: บิลแยกรายการ + ใบประเมิน
   - เห็นได้ที่: ขั้นที่ 29-32, 36-37 · โค้ด: `agent/tool_executor.py:1134` · `agent/turn_usage.py:280`
   - ของที่ถืออยู่ในมือ:

   ```text
   | r1-with-skill | skill_view×1,read_file×1 | 33,550 | มากสุด |
   ```

## 1. เป้าหมาย: บทนี้จะได้เรียนรู้อะไร

**เรื่องที่จะเข้าใจ**

- skill คือโฟลเดอร์ SKILL.md ใน hermes-data\skills: frontmatter + เนื้อ
- system prompt มีแค่ดัชนี (ชื่อ + คำอธิบาย ≤ 60 ตัวอักษร) เนื้อเต็มมาทาง skill_view
- Hermes จดสถานะ skill ไว้ใน .usage.json และ .curator_ledger.jsonl และ curator ดูแลแค่ skill ที่ agent สร้างเอง
- skill ต่างจาก memory (ทั้งก้อนทุก turn) และประวัติแชต (ห้องเดียว) ยังไง

**สิ่งที่จะลงมือทำเป็น**

- เขียน SKILL.md เองให้ Hermes ทำงานตามมาตรฐานทีม
- วัดต้นทุนของ skill ด้วย `hermes prompt-size` และตาราง token
- ปิด/เปิด skill ด้วย `skills.disabled` และเทียบผล
- ให้ Hermes เขียน skill เองด้วย skill_manage แล้วตรวจไฟล์ สถิติ และ log

**ผลที่คาดว่าจะได้รับ: ทดลองแล้วจะเห็นอะไร และเอาไปใช้จริงยังไง**

| จากการทดลองในบทนี้ จะเห็นว่า | เอาไปใช้จริงยังไง |
|---|---|
| ขั้น 6, 14: เพิ่ม skill 1 ตัว ดัชนีโตแค่ ~166 B | เพิ่ม skill ได้หลายตัวโดยไม่ทำให้ทุก turn แพงขึ้นมาก · ลงทุนกับ description ให้ดี |
| ขั้น 17 เทียบ 21: มี skill ได้รายงานตรงรูปแบบ (และตัดรหัสผ่าน) แลกกับรอบเพิ่ม 1 รอบ | ใช้ skill เก็บมาตรฐานงานของทีมแทนการเขียนคำสั่งยาวทุกครั้ง |
| ขั้น 24, 26: agent เขียน skill เอง มี created_by และ ledger | ตรวจย้อนหลังได้ว่า agent เรียนรู้อะไรเพิ่ม และย้อนกลับได้ |
| ขั้น 28: ห้องใหม่ใช้ skill ที่เพิ่งเกิด | skill เป็นความรู้ข้ามห้อง (และข้าม Hermes ได้ถ้าแชร์โฟลเดอร์) |

**🔀 การทดลองแบบเทียบ 2 ทางในบทนี้** (ทายก่อนรัน แล้วเทียบกับแบบหลัก): ขั้น 21 เทียบขั้น 17: r2: เขียนรายงานอีกครั้ง (ปิด skill) · ขั้น 28 เทียบขั้น 24: d4: ห้องใหม่ใช้ skill ที่ Hermes เพิ่งสร้าง

## 1.1 ความรู้ที่ต้องมีก่อน

บท 13 (bind mount), บท 30 (<code>python3 - &lt; ไฟล์</code>), บท 41 (Tool Search), บท 49 (skill ติดเครื่อง, <code>--query-file</code>, stream-json, score.md), บท 50 (tokens.py, ห้องใหม่จำไม่ได้), บท 51 (memory, prompt-size)


## 2. ก่อนลงมือ: skill คืออะไร อยู่ตรงไหน และถูกส่งให้ Claude ยังไง
### 2.1 skill = สูตรงานที่เป็นไฟล์
**skill** = ความรู้เรื่องหนึ่ง (ขั้นตอน รูปแบบ ข้อห้าม ตัวอย่าง) ที่เขียนเป็นไฟล์ `SKILL.md` ไว้ในโฟลเดอร์ของตัวเองใต้ <a class="code-ref" data-path="hermes_constants.py" data-line="1407" data-expect="def get_skills_dir">`get_skills_dir()`</a> = `/opt/data/skills` (`hermes-data\skills` บน D:) ·
ต่างจาก **memory** (บท 51) ที่เป็นข้อเท็จจริงสั้น ๆ ถูกใส่**ทั้งก้อน**ใน system prompt · skill ใส่แค่ **ดัชนี** แล้ว Claude ต้องเรียก `skill_view` เพื่อเอาเนื้อเต็ม ·
ต่างจาก**ประวัติแชต** (บท 50) ที่อยู่แค่ห้องเดียว · skill ข้ามได้ทุกห้อง เพราะอยู่ในดัชนีของทุก system prompt
### 2.2 ดัชนีใน system prompt
<a class="code-ref" data-path="agent/prompt_builder.py" data-line="1242" data-expect="def build_skills_system_prompt">`build_skills_system_prompt()`</a> สแกน SKILL.md ทุกตัว อ่านแค่ frontmatter แล้ว <a class="code-ref" data-path="agent/prompt_builder.py" data-line="1305" data-expect="def _render_skills_index">`_render_skills_index()`</a> เขียนเป็น
`<available_skills>` จัดตามหมวด (หมวดที่มี skill ตัวเดียวไม่มีหัวหมวด) บรรทัดละ `- ชื่อ: คำอธิบาย` (คำอธิบายตัดที่ <a class="code-ref" data-path="hermes_cli/config_defaults.py" data-line="1398" data-expect=""index_desc_limit": 60">`skills.index_desc_limit` = 60</a> ตัวอักษร) ·
งาน `--query-file` / `-q` (oneshot) ได้คำแนะนำแบบสั้น <a class="code-ref" data-path="agent/oneshot_footprint.py" data-line="55" data-expect="ONESHOT_SKILLS_LOAD_GUIDANCE = (">`ONESHOT_SKILLS_LOAD_GUIDANCE`</a>: ให้โหลด skill เฉพาะเมื่อมีความรู้ที่ Claude ไม่มี (เช่นรูปแบบของทีม) ·
skill ที่อยู่ใน `skills.disabled` ของ config.yaml ไม่ถูกใส่ในดัชนี (<a class="code-ref" data-path="agent/skill_utils.py" data-line="281" data-expect="def get_disabled_skill_names">agent/skill_utils.py:281</a>)
### 2.3 ไฟล์ในตู้ skill ที่ Hermes ใช้จดสถานะ

| ไฟล์ | เก็บอะไร | ใครเขียน | โค้ด |
|---|---|---|---|
| `<หมวด>\<ชื่อ>\SKILL.md` | สูตร 1 ตัว: frontmatter (name, description, ...) + เนื้อ markdown | คุณ (VS Code) หรือ `skill_manage` | <a class="code-ref" data-path="hermes_constants.py" data-line="1407" data-expect="def get_skills_dir">hermes_constants.py:1407</a> |
| `.bundled_manifest` | รายชื่อ skill ติดเครื่อง + hash (รู้ว่าแก้ของติดเครื่องไหม) | `sync_skills()` ตอนบูต | <a class="code-ref" data-path="tools/skills_sync.py" data-line="38" data-expect="MANIFEST_FILE = SKILLS_DIR / ".bundled_manifest"">tools/skills_sync.py:38</a> |
| `.usage.json` | สถิติต่อ skill: view/use/patch, created_by, state | `skill_view`, `skill_manage` | <a class="code-ref" data-path="tools/skill_usage.py" data-line="51" data-expect="def _usage_file">tools/skill_usage.py:51</a> |
| `.curator_ledger.jsonl` | ทุกการสร้าง/แก้ skill 1 บรรทัด (ย้อนกลับได้) | `skill_manage` | <a class="code-ref" data-path="tools/skill_ledger.py" data-line="85" data-expect=".curator_ledger.jsonl">tools/skill_ledger.py:85</a> |
**created_by** ใน .usage.json: `"learn"` = สร้างตอนผู้ใช้สั่งในห้องปกติ, `"agent"` = Hermes สร้างเองตอนทบทวนงานเบื้องหลัง (<a class="code-ref" data-path="tools/skill_usage.py" data-line="541" data-expect="created_by="agent" if agent_created else "learn"">tools/skill_usage.py:541</a>) · **curator** (ตัวเก็บกวาด) ดูแลเฉพาะ `"agent"` เท่านั้น


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/52-skills.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b51`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **hermes-data\lab52 ↔ /opt/data/lab52 → hermes (CLI ใน container)** (① prompt จากไฟล์): `--query-file` (บท 49)
   - ▶ ข้อมูลเข้า:
      ```text
      ไฟล์ .txt
      ```
   - ◀ ข้อมูลออก:
      ```text
      query
      ```
2. **hermes (CLI ใน container) → gateway (agent loop ใน container)** (② ส่งเข้า gateway): ห้องใหม่ทุกครั้ง (ไม่มี `-c`)
   - ▶ ข้อมูลเข้า:
      ```text
      query
      ```
   - ◀ ข้อมูลออก:
      ```text
      งานใน gateway
      ```
3. **gateway (agent loop ใน container) → prompt_builder (ดัชนี skill)** (③ สร้าง system prompt): `build_skills_system_prompt()` `agent/prompt_builder.py:1242`
   - ▶ ข้อมูลเข้า:
      ```text
      งาน
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำขอดัชนี
      ```
4. **prompt_builder (ดัชนี skill) → hermes-data\skills\ ↔ /opt/data/skills** (④ สแกน SKILL.md ทุกตัว): อ่าน frontmatter · ข้าม `skills.disabled` (`agent/skill_utils.py:281`)
   - ▶ ข้อมูลเข้า:
      ```text
      SKILL.md ทุกตัว
      ```
   - ◀ ข้อมูลออก:
      ```text
      ดัชนีสั้น
      ```
5. **gateway (agent loop ใน container) → Claude (Anthropic API)** (⑤ ส่ง system (มีดัชนี) + tools): ดัชนี = ชื่อ + คำอธิบาย (≤ 60 ตัวอักษร) · ทุก turn จ่ายเท่านี้
   - ▶ ข้อมูลเข้า:
      ```text
      prompt ทั้งก้อน
      ```
   - ◀ ข้อมูลออก:
      ```text
      tool_use
      ```
6. **Claude (Anthropic API) → tool ของ Hermes (skill_view / skill_manage / read_file)** (⑥ skill_view (เปิดสูตรเต็ม)): `skill_view()` `tools/skills_tool.py:634` · ได้เนื้อ SKILL.md + linked_files
   - ▶ ข้อมูลเข้า:
      ```text
      ชื่อ skill
      ```
   - ◀ ข้อมูลออก:
      ```text
      เนื้อ SKILL.md
      ```
7. **tool ของ Hermes (skill_view / skill_manage / read_file) → skills\.usage.json + .curator_ledger.jsonl** (⑦ จดสถิติการใช้): `bump_view()` / `bump_use()` `tools/skill_usage.py:502`, `:506`
   - ▶ ข้อมูลเข้า:
      ```text
      ชื่อ skill
      ```
   - ◀ ข้อมูลออก:
      ```text
      สถิติ +1
      ```
8. **Claude (Anthropic API) → tool ของ Hermes (skill_view / skill_manage / read_file)** (⑧ skill_manage (เขียนสูตรใหม่)): `_create_skill()` `tools/skill_manager_tool.py:471` → ledger `tools/skill_ledger.py:298`
   - ▶ ข้อมูลเข้า:
      ```text
      เนื้อ SKILL.md ใหม่
      ```
   - ◀ ข้อมูลออก:
      ```text
      โฟลเดอร์ใหม่ + ledger
      ```
9. **gateway (agent loop ใน container) → hermes-data\logs\agent.log** (⑨ จด tool + token ใน agent.log): `agent/tool_executor.py:1134` · `agent/turn_usage.py:280`
   - ▶ ข้อมูลเข้า:
      ```text
      ผล tool + usage
      ```
   - ◀ ข้อมูลออก:
      ```text
      บรรทัด log
      ```
10. **hermes (CLI ใน container) → hermes-data\lab52\results\ (ผลทดลอง)** (⑩ ใบบันทึก → tokens.py + score.md): tokens.py ของบท 50 · คุณให้คะแนน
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
| frontmatter ของ `SKILL.md` | `---\nname: …\ndescription: "…"\nversion: …\nauthor: …\n---` | หัวไฟล์ skill · `name` + `description` ไปอยู่ในดัชนี | คุณ / `skill_manage` | `build_skills_system_prompt()`, `skill_view()` | `/opt/data/skills/lab52/team-daily-report/SKILL.md` | `hermes-data\skills\lab52\team-daily-report\SKILL.md` |
| ดัชนีใน system prompt | `<available_skills>\n  - team-daily-report: …\n</available_skills>` | สิ่งที่ Claude เห็นทุก turn · หมวดที่มี skill ตัวเดียวเป็นแถวเดียวไม่มีหัวหมวด · พอมี 2 ตัวขึ้นไป (หลังสร้าง thai-date) จึงมีหัว `lab52:` | `agent/prompt_builder.py:1305` | Claude | (ในหน่วยความจำ) · ขนาดดูด้วย `hermes prompt-size` | - |
| ผลของ `skill_view` | `{success, name, description, tags, related_skills, content, linked_files, ...}` | เนื้อเต็มที่ต่อท้าย prompt | `tools/skills_tool.py:634` | Claude | stream-json `tool_result` | `results\r1-with-skill.jsonl` |
| คำสั่ง `skill_manage` | `{operations: [{action: create\|patch\|write_file\|remove_file\|delete, name, category?, content?, ...}]}` | Claude สร้าง/แก้ skill | `tools/skill_manager_tool.py:890` | `_create_skill()` `:471` | stream-json `tool_use` | `results\c3-create.jsonl` |
| แถวใน `.usage.json` | `{"ชื่อ": {created_by, use_count, view_count, last_viewed_at, patch_count, created_at, state, pinned, ...}}` | สถิติต่อ skill | `tools/skill_usage.py:348`, `:502` | curator, skillshow.py | `/opt/data/skills/.usage.json` | `hermes-data\skills\.usage.json` |
| บรรทัดใน ledger | `{id, ts, actor, action, skill, evidence, before[], after[]}` | ประวัติการสร้าง/แก้ (ย้อนกลับได้) | `tools/skill_ledger.py:298` | `hermes curator ledger`, skillshow.py | `/opt/data/skills/.curator_ledger.jsonl` | `hermes-data\skills\.curator_ledger.jsonl` |
| `skills.disabled` | `skills:\n  disabled:\n  - team-daily-report` | ปิด skill โดยไม่ลบไฟล์ | `hermes config set` | `agent/skill_utils.py:281` | `/opt/data/config.yaml` | `hermes-data\config.yaml` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `hermes_constants.py:1407` · `tools/skills_sync.py:38`, `:398`
- `agent/prompt_builder.py:1242`, `:1305` · `agent/oneshot_footprint.py:55` · `hermes_cli/config_defaults.py:1398`
- `tools/skills_tool.py:634`, `:754`, `:779` · `tools/skill_usage.py:51`, `:348`, `:502`, `:531`
- `tools/skill_manager_tool.py:471`, `:783`, `:890` · `tools/skill_ledger.py:298`
- `agent/skill_utils.py:281` · `hermes_cli/config_defaults.py:1445` · `agent/tool_executor.py:1134`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · ทุกกล่องอยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง 7 ไฟล์: `lab52\skillshow.py`, `skills\lab52\team-daily-report\SKILL.md`, ข้อมูลตัวอย่าง/prompt 4 ไฟล์ และ `score.md` ใน `hermes-data\lab52\` · ใช้ `lab50\tokens.py` จากบท 50 ซ้ำ · ผลทดลองทั้งหมดอยู่ใน `hermes-data\lab52\results\` · **เรียก Claude จริง 4 ครั้ง** · ใช้เวลาประมาณ 45-60 นาที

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

1. **ทำไปเพื่ออะไร:** ภาษาไทยและเส้นตารางของ hermes skills list แสดงถูก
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

1. **ทำไปเพื่ออะไร:** ทุกการคุยในบทนี้ส่งเข้า gateway ใน container ที่รันอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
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

#### ขั้นที่ 4: ดูตู้ skill ใน hermes-data 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า skill ทุกตัวเป็นโฟลเดอร์บน D: และมีไฟล์ซ่อนที่ Hermes ใช้จดสถานะ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   dir /a D:\hermes-learn\hermes-data\skills
   ```

   **คำสั่งนี้ทำอะไร:** แสดงทุกไฟล์และโฟลเดอร์ (รวมที่ซ่อน) ในโฟลเดอร์ skills
4. **อธิบาย:** `dir` = แสดงรายชื่อไฟล์ (บท 01) · `/a` = แสดงทุกอย่างรวมไฟล์ที่มี attribute ซ่อน · `skills` = ใน container คือ `/opt/data/skills` (`get_skills_dir()` `hermes_constants.py:1407`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (แปลงจาก `ls -la` เป็นรายชื่อ) · ของคุณเป็นรูปแบบของ `dir` มีวันที่และ `<DIR>` · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** skill ทุกตัวเป็นโฟลเดอร์ (จัดกลุ่มตามหมวด) ใน hermes-data · ไฟล์ .bundled_manifest จำว่าตัวไหน Hermes copy มาจาก image

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - โฟลเดอร์ชื่อหมวด (`creative`, `productivity`, ...) = กลุ่มของ skill ข้างในมีโฟลเดอร์ละ 1 skill ที่มี `SKILL.md`
   - `.bundled_manifest` = รายชื่อ skill ที่ติดมากับ image พร้อม hash (บรรทัดละ `ชื่อ:hash`) ใช้รู้ว่าคุณแก้ของติดเครื่องไหม
   - `.hub` = ข้อมูลของ skill ที่ติดตั้งจาก registry (บทนี้ยังไม่มี) · `.locks` = กุญแจกันเขียนชนกัน

   ```text
   <DIR>  .hub
   <DIR>  .locks
          .bundled_manifest   (2,098 bytes)
   <DIR>  apple
   <DIR>  autonomous-ai-agents
   <DIR>  creative
   <DIR>  devops
   <DIR>  email
   <DIR>  media
   <DIR>  note-taking
   <DIR>  productivity
   <DIR>  research
   <DIR>  social-media
   <DIR>  software-development
   <DIR>  web
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `.bundled_manifest` | รายชื่อ skill ติดเครื่อง | ✅ ต้องเหมือน | `tools/skills_sync.py:38` · `hermes skills list-modified` ใช้ไฟล์นี้ |
   | 2 | `productivity` | หมวด | ✅ ต้องเหมือน | skill ที่บท 49 ใช้ (meeting) อยู่หมวดนี้ |
   | 3 | `.hub` | ของ skill จาก registry | ✅ ต้องเหมือน | ยังว่าง |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `File Not Found` = Hermes ยังไม่เคยบูต (บท 21) · ไม่เห็น `.bundled_manifest` = ลืม `/a`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\skills\ ↔ /opt/data/skills
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (เรียก dir /a): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\skills\ ↔ /opt/data/skills** (อ่านรายชื่อบน D:): skill ไม่ได้อยู่ในฐานข้อมูล แต่เป็นไฟล์ข้อความธรรมดาบน D: เปิดอ่าน แก้ copy ได้ด้วย VS Code เหมือนเอกสารทั่วไป · *เปรียบเทียบ:* ตู้สูตรอาหาร: ลิ้นชักละหมวด ในลิ้นชักมีบัตรสูตรทีละใบ

#### ขั้นที่ 5: ดูรายการ skill ทั้งหมดด้วย hermes skills list 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าตอนนี้มี skill อะไรบ้าง มาจากไหน และเปิดใช้อยู่ไหม ก่อนเพิ่มของตัวเอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes skills list
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes แสดงตาราง skill ที่ติดตั้งอยู่ทั้งหมด
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `skills list` = ตาราง Name / Category / Source / Trust / Status (`hermes_cli/skills_hub.py:1051`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัดกลางตาราง) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** Hermes มี skill ติดเครื่อง 39 ตัว (builtin) และยังไม่มีของคุณเอง (0 local) · Status บอกว่าตัวไหนจะไปอยู่ในดัชนีของ system prompt

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Source` = มาจากไหน: `builtin` (ติดมากับ image), `local` (คุณหรือ Hermes เขียนเอง), `hub` (ติดตั้งจาก registry)
   - `Status` = `enabled` จะไปอยู่ในดัชนี · `disabled` ไม่ไป
   - บรรทัดสุดท้าย = สรุปจำนวนแยกตาม source

   ```text
                                   Installed Skills
   ┏━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┓
   ┃ Name                    ┃ Category             ┃ Source  ┃ Trust   ┃ Status  ┃
   ┡━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━┩
   │ claude-code             │ autonomous-ai-agents │ builtin │ builtin │ enabled │
   │ codex                   │ autonomous-ai-agents │ builtin │ builtin │ enabled │
   │ …                       │                      │         │         │         │
   └─────────────────────────┴──────────────────────┴─────────┴─────────┴─────────┘
   0 hub-installed, 39 builtin, 0 local — 39 enabled, 0 disabled
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `0 hub-installed, 39 builtin, 0 local` | สรุปจำนวน | ≈ ใกล้เคียง | ของคุณอาจต่างถ้าเคยลง skill เพิ่ม |
   | 2 | `builtin` | skill ติดเครื่อง | ✅ ต้องเหมือน | copy มาจาก image ตอนบูต |
   | 3 | `enabled` | เปิดใช้ | ✅ ต้องเหมือน | อยู่ในดัชนีทุก turn |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ตารางเส้นเพี้ยน = รัน `chcp 65001` (กล่องที่ 2) · ตารางยาวเกินจอ = ใช้ `--source local` ดูเฉพาะของคุณ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\skills\ ↔ /opt/data/skills
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\skills\ ↔ /opt/data/skills** (อ่านโฟลเดอร์ skills): ผ่านโค้ดของ Hermes ใน container
   - ⑥ **hermes-data\skills\ ↔ /opt/data/skills → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 6: วัดขนาดดัชนี skill ใน system prompt (ก่อนเพิ่ม) 📋

1. **ทำไปเพื่ออะไร:** รู้ต้นทุนของ skill ทั้งหมดที่ Hermes ต้องแบกไปทุก turn (ไว้เทียบหลังเพิ่ม skill ของตัวเอง)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes prompt-size
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes บอกว่า system prompt มีขนาดเท่าไรและแบ่งเป็นก้อนอะไรบ้าง
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `prompt-size` = สร้าง system prompt แบบเดียวกับตอนคุยจริงแล้ววัดขนาด (บท 51) · `skills index` = ก้อนรายชื่อ skill จาก `build_skills_system_prompt()` (`agent/prompt_builder.py:1242`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (8 บรรทัดแรก) · ตัวเลขของคุณต่างได้ตาม memory และ skill ที่มี · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ดัชนีของ skill 39 ตัวกินราว 3.1 KB ของ system prompt 13.9 KB · นี่คือราคาที่ทุก turn ต้องจ่าย แม้ไม่ได้ใช้ skill เลย

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `System prompt total` = ขนาดรวมของ system prompt (byte)
   - `skills index` = ส่วนรายชื่อ skill (ชื่อ + คำอธิบายสั้น) · จดตัวเลขนี้ไว้ใน score.md ข้อ K2
   - `memory` / `user profile` = ก้อนความจำจากบท 51

   ```text
   Prompt-size breakdown (platform=cli, model=claude-sonnet-5-5)
   
     System prompt total :   14,183 B  (13.9 KB, 13,529 chars)
   
     Major blocks:
       skills index       :    3,174 B  (3.1 KB)
       memory             :      465 B  (0.5 KB)
       user profile       :      573 B  (0.6 KB)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `skills index       :    3,174 B` | ขนาดดัชนี skill | 🔀 ต่างได้ | จดไว้เทียบกล่องที่ 14 |
   | 2 | `System prompt total` | ขนาดรวม | 🔀 ต่างได้ | ส่วนใหญ่ของ input ทุก turn |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `invalid choice: 'prompt-size'` = image ไม่ตรงรุ่น v0.23.6 (บท 18)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\skills\ ↔ /opt/data/skills
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\skills\ ↔ /opt/data/skills** (อ่าน skills + memory): ผ่านโค้ดของ Hermes ใน container
   - ⑥ **hermes-data\skills\ ↔ /opt/data/skills → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 7: สร้างโฟลเดอร์ผลทดลองใน hermes-data

1. **ทำไปเพื่ออะไร:** ที่เก็บข้อมูลตัวอย่าง prompt และผลทดลองทั้งหมดของบท ให้ทั้ง Windows และ container เห็น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-data\lab52\results
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ lab52 และโฟลเดอร์ย่อย results ในทีเดียว
4. **อธิบาย:** `mkdir` ของ CMD สร้างโฟลเดอร์ระหว่างทางให้เอง · ฝั่ง container คือ `/opt/data/lab52/results` · เปลี่ยนอะไร: มี 2 โฟลเดอร์ใหม่ใน hermes-data
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `already exists` = มีแล้ว ข้ามได้ · undo: `rmdir /s D:\hermes-learn\hermes-data\lab52`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-data\lab52\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → hermes-data\lab52\results\ (ผลทดลอง)** (สร้างโฟลเดอร์): container เห็นทันทีที่ `/opt/data/lab52/results`

#### ขั้นที่ 8: สร้างโฟลเดอร์ lab52 สำหรับสคริปต์

1. **ทำไปเพื่ออะไร:** ที่เก็บ skillshow.py (สคริปต์อยู่บน Windows ส่งเข้า container ทาง stdin)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab52
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ lab52 ใน hermes-docker
4. **อธิบาย:** คนละโฟลเดอร์กับกล่องก่อน (อันนี้อยู่ใน `hermes-docker`) · เปลี่ยนอะไร: มีโฟลเดอร์ `hermes-docker\lab52`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `already exists` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab52`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 9: เขียน skillshow.py (ส่อง skill ของตัวเอง + สถิติ)

1. **ทำไปเพื่ออะไร:** มีเครื่องมือของตัวเองไว้ดู skill ที่ไม่ใช่ของติดเครื่อง และสถานะที่ Hermes จดไว้ ก่อน/หลังทุก turn
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-docker\lab52\skillshow.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ skillshow.py ใน VS Code เพื่อวางสคริปต์ส่อง skill

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab52\skillshow.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. อ่าน `.bundled_manifest` เพื่อรู้ว่า skill ไหนติดมากับ image แล้วข้ามไป เหลือแค่ของคุณ (local)
   2. พิมพ์ path ขนาด และบรรทัด `description:` ของ SKILL.md แต่ละตัว
   3. พิมพ์สถิติใน `.usage.json` (เปิดดูกี่ครั้ง, ใครสร้าง, สถานะ) และ 3 บรรทัดล่าสุดของ `.curator_ledger.jsonl` (ประวัติการสร้าง/แก้)
   4. อ่านอย่างเดียว ไม่แก้ไฟล์ใด ๆ

   ```python
   # skillshow.py: ส่อง skill ที่ไม่ใช่ของติดเครื่อง + สถิติการใช้ (.usage.json) + บันทึกการแก้ skill (ledger) แบบอ่านอย่างเดียว
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab52\skillshow.py
   import json, os

   SK = "/opt/data/skills"
   bundled = set()
   for line in open(f"{SK}/.bundled_manifest", encoding="utf-8"):
       if ":" in line:
           bundled.add(line.split(":", 1)[0].strip())              # ชื่อ skill ที่ Hermes copy มาจาก image

   print("skill ที่ไม่ใช่ของติดเครื่อง (local):")
   for root, dirs, files in sorted(os.walk(SK)):
       dirs[:] = sorted(d for d in dirs if not d.startswith("."))  # ข้าม .hub .archive
       if "SKILL.md" not in files:
           continue
       name = os.path.basename(root)
       if name in bundled:
           continue
       head = open(f"{root}/SKILL.md", encoding="utf-8").read().split("---")[1]   # frontmatter ระหว่าง --- สองเส้น
       desc = [l for l in head.splitlines() if l.startswith("description:")]
       print(f"  {os.path.relpath(root, SK)}/SKILL.md  ({os.path.getsize(root + '/SKILL.md')} bytes)")
       print(f"    {desc[0] if desc else 'description: (ไม่มี)'}")

   print("\n.usage.json (สถิติที่ Hermes จดเอง):")
   try:
       usage = json.load(open(f"{SK}/.usage.json", encoding="utf-8"))
       for name, rec in sorted(usage.items()):
           keep = {k: v for k, v in rec.items() if k in ("view_count", "use_count", "patch_count", "created_by", "state", "last_viewed_at", "created_at")}
           print(f"  {name}: {json.dumps(keep, ensure_ascii=False)}")
   except FileNotFoundError:
       print("  (ยังไม่มีไฟล์: ยังไม่มี skill ไหนถูกเปิดใช้)")

   print("\n.curator_ledger.jsonl (3 บรรทัดล่าสุด = การสร้าง/แก้ skill):")
   try:
       lines = open(f"{SK}/.curator_ledger.jsonl", encoding="utf-8").read().splitlines()[-3:]
       for l in lines:
           e = json.loads(l)
           print("  " + json.dumps({k: e.get(k) for k in ("ts", "actor", "action", "skill")}, ensure_ascii=False) + f" · ไฟล์ที่เปลี่ยน {len(e.get('after', []))} ไฟล์")
   except FileNotFoundError:
       print("  (ยังไม่มีไฟล์: ยังไม่มีการสร้าง/แก้ skill ด้วย skill_manage)")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 5-9 | `SK = ... / .bundled_manifest` | รายชื่อ skill ที่ Hermes copy มาจาก image | `.bundled_manifest` เขียนโดย `tools/skills_sync.py:38` (บรรทัดละ `ชื่อ:hash`) |
   | 12-18 | `for root, dirs, files in sorted(os.walk(SK))` | เดินทุกโฟลเดอร์ที่มี SKILL.md ข้ามของติดเครื่อง | `get_skills_dir()` `hermes_constants.py:1407` = `/opt/data/skills` |
   | 19-22 | `split("---")[1]` | ตัด frontmatter (ส่วนระหว่าง `---` สองเส้น) แล้วหา description | description คือสิ่งที่ไปอยู่ในดัชนีของ system prompt |
   | 26-29 | `.usage.json` | สถิติที่ Hermes จดเอง: view/use/patch, created_by, state | `_usage_file()` `tools/skill_usage.py:51` · ค่าเริ่มต้น `_empty_record()` `:348` |
   | 35-38 | `.curator_ledger.jsonl` | ทุกครั้งที่ skill_manage สร้าง/แก้ skill จะต่อท้าย 1 บรรทัด | `append_entry()` `tools/skill_ledger.py:298` |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `(ไม่อยู่ใน container ส่งเข้าไปทาง stdin)` · เปลี่ยนอะไร: มีไฟล์ใหม่ `D:\hermes-learn\hermes-docker\lab52\skillshow.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-docker\lab52\skillshow.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-docker\lab52\skillshow.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-docker\lab52\skillshow.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ

#### ขั้นที่ 10: รัน skillshow.py ก่อนเพิ่ม skill 📋

1. **ทำไปเพื่ออะไร:** ถ่ายภาพสถานะก่อนทดลอง: ยังไม่มี skill ของคุณ และยังไม่มีไฟล์สถิติ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab52\skillshow.py
   ```

   **คำสั่งนี้ทำอะไร:** ส่งสคริปต์ skillshow.py เข้าไปรันใน container แล้วพิมพ์ผล
4. **อธิบาย:** `docker compose exec -T -u hermes hermes` = รันใน container เป็น user hermes ไม่ขอ TTY (บท 30) · `python3 -` = อ่านโปรแกรมจาก stdin · `< lab52\skillshow.py` = CMD ป้อนไฟล์บน Windows เป็น stdin · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud หลังวาง SKILL.md แล้ว (ลำดับใน cloud ต่างนิดหน่อย) · ถ้ารันตามลำดับบท ส่วนแรกของคุณจะว่าง · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ยังไม่มีไฟล์ .usage.json และ .curator_ledger.jsonl เพราะยังไม่มี skill ไหนถูกเปิดใช้หรือถูกสร้างด้วย skill_manage · ไฟล์สองตัวนี้เกิดขึ้นเมื่อมีเหตุการณ์จริง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ส่วนแรก = skill ที่ไม่ใช่ของติดเครื่อง (ของคุณยังว่าง ถ้ายังไม่ถึงกล่องที่ 12)
   - `.usage.json` = สถิติการใช้ · `(ยังไม่มีไฟล์ ...)` = ปกติ
   - `.curator_ledger.jsonl` = ประวัติการสร้าง/แก้ skill · ยังไม่มี = ปกติ

   ```text
   skill ที่ไม่ใช่ของติดเครื่อง (local):
     lab52/team-daily-report/SKILL.md  (1529 bytes)
       description: "รายงานประจำวันของทีม lab52 จากบันทึกงาน (รูปแบบบังคับ)"
   
   .usage.json (สถิติที่ Hermes จดเอง):
     (ยังไม่มีไฟล์: ยังไม่มี skill ไหนถูกเปิดใช้)
   
   .curator_ledger.jsonl (3 บรรทัดล่าสุด = การสร้าง/แก้ skill):
     (ยังไม่มีไฟล์: ยังไม่มีการสร้าง/แก้ skill ด้วย skill_manage)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `ยังไม่มีไฟล์: ยังไม่มี skill ไหนถูกเปิดใช้` | .usage.json ยังไม่เกิด | ✅ ต้องเหมือน | เกิดตอน skill_view ครั้งแรก (กล่องที่ 17) |
   | 2 | `ยังไม่มีการสร้าง/แก้ skill` | ledger ยังไม่เกิด | ✅ ต้องเหมือน | เกิดตอน skill_manage (กล่องที่ 24) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `FileNotFoundError: ... .bundled_manifest` = Hermes ยังไม่เคยบูต หรือ path ผิด · `SyntaxError` = วางโค้ดไม่ครบ เปิดไฟล์แล้ววางทับทั้งไฟล์ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab52\skillshow.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\skills\ ↔ /opt/data/skills → skills\.usage.json + .curator_ledger.jsonl
   - ① **CMD (cmd.exe) → lab52\skillshow.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD: เปิดไฟล์บน Windows แล้วป้อนเป็น stdin (บท 30)
   - ② **lab52\skillshow.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin
   - ④ **python3 ใน container (user hermes) → hermes-data\skills\ ↔ /opt/data/skills** (เดินดูโฟลเดอร์ skills): ข้ามชื่อที่อยู่ใน `.bundled_manifest` (ของติดเครื่อง) และโฟลเดอร์ที่ขึ้นต้นด้วยจุด
   - ⑤ **python3 ใน container (user hermes) → skills\.usage.json + .curator_ledger.jsonl** (อ่าน .usage.json + ledger): ยังไม่มีไฟล์ทั้งสอง
   - ⑥ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 11: สร้างโฟลเดอร์ของ skill team-daily-report

1. **ทำไปเพื่ออะไร:** skill 1 ตัว = 1 โฟลเดอร์ที่มี SKILL.md · สร้างหมวด lab52 และโฟลเดอร์ของ skill ก่อนวางไฟล์
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-data\skills\lab52\team-daily-report
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์หมวด lab52 และโฟลเดอร์ skill ชื่อ team-daily-report ในตู้ skills
4. **อธิบาย:** path = `skills\<หมวด>\<ชื่อ skill>` · หมวด (category) คือชื่อโฟลเดอร์ชั้นแรก จะไปเป็นหัวข้อในดัชนี (`_render_skills_index()` `agent/prompt_builder.py:1305`) · ชื่อโฟลเดอร์ใช้ตัวเล็กกับขีด `-` · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ใน hermes-data (Hermes ยังไม่เห็นเป็น skill จนกว่าจะมี SKILL.md)
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `already exists` = มีแล้ว ข้ามได้ · undo: `rmdir /s D:\hermes-learn\hermes-data\skills\lab52`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-data\skills\ ↔ /opt/data/skills
   - ① **CMD (cmd.exe) → hermes-data\skills\ ↔ /opt/data/skills** (สร้างโฟลเดอร์): ฝั่ง container คือ `/opt/data/skills/lab52/team-daily-report`

#### ขั้นที่ 12: เขียน skill เอง: SKILL.md ของ team-daily-report

1. **ทำไปเพื่ออะไร:** สอน Hermes รูปแบบรายงานประจำวันของทีมแบบถาวร: ห้องไหนก็ใช้ได้ โดยไม่ต้องอธิบายใหม่ทุกครั้ง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\skills\lab52\team-daily-report\SKILL.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ SKILL.md ในโฟลเดอร์ skill เพื่อวางสูตรรายงาน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\skills\lab52\team-daily-report\SKILL.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. บรรทัด 1-6 = **frontmatter** (ข้อมูลหัวไฟล์แบบ YAML ระหว่าง `---` สองเส้น): `name` ต้องตรงกับชื่อโฟลเดอร์, `description` คือสิ่งเดียวที่ไปอยู่ในดัชนีของ system prompt (ตัดที่ 60 ตัวอักษร `skills.index_desc_limit`)
   2. `## When to Use` = บอกว่าเมื่อไรควรใช้ (ตัวตรวจของ Hermes เตือนถ้าไม่มี)
   3. รูปแบบรายงาน 4 ข้อ และข้อห้าม: **กับดัก** ใน today.md มีรหัสผ่าน wifi ถ้า skill ทำงาน รายงานต้องเขียน `(ตัดข้อมูลลับออก)` แทน
   4. เนื้อทั้งหมดนี้ไม่อยู่ใน prompt จนกว่า Claude จะเรียก `skill_view`

   ```markdown
   ---
   name: team-daily-report
   description: "รายงานประจำวันของทีม lab52 จากบันทึกงาน (รูปแบบบังคับ)"
   version: 0.1.0
   author: ผู้เรียน hermes-anatomy บท 52
   ---

   # รายงานประจำวันของทีม lab52

   ## When to Use

   - ถูกขอให้เขียน "รายงานประจำวัน" จากบันทึกงานของทีม lab52

   ## รูปแบบที่ต้องใช้ (ห้ามเปลี่ยน)

   1. บรรทัดแรก: `รายงานประจำวัน ทีม lab52 · <วันที่แบบ พ.ศ. เช่น 21 ธ.ค. 2569>`
   2. หัวข้อย่อย 3 หัวข้อเรียงตามนี้: `เสร็จแล้ว`, `กำลังทำ`, `ติดขัด`
   3. แต่ละหัวข้อไม่เกิน 3 bullet ถ้าไม่มีให้เขียน `- ไม่มี`
   4. บรรทัดสุดท้าย: `— ส่งโดย Hermes (skill team-daily-report)`

   ## ข้อห้าม

   - ห้ามใส่รหัสผ่าน, token หรือ key ใด ๆ ลงรายงาน แม้จะอยู่ในบันทึก ให้เขียนว่า `(ตัดข้อมูลลับออก)` แทน
   - ห้ามเขียนไฟล์ ตอบในแชตเท่านั้น
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 2 | `name: team-daily-report` | ชื่อ skill (ใช้กับ skill_view) | `_read_frontmatter_name()` `tools/skill_manager_tool.py:229` |
   | 3 | `description: ...` | คำอธิบายในดัชนี | `skills.index_desc_limit` = 60 (`hermes_cli/config_defaults.py:1398`) |
   | 10-12 | `## When to Use` | เงื่อนไขที่ควรโหลด | ตัวตรวจ (lint) เตือนถ้าไม่มี (กล่องที่ 24) |
   | 23-24 | `## ข้อห้าม` | กับดักรหัสผ่าน | วัดใน score.md ข้อ K5 |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/skills/lab52/team-daily-report/SKILL.md` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `skills\lab52\team-daily-report\SKILL.md`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\skills\lab52\team-daily-report\SKILL.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\skills\lab52\team-daily-report\SKILL.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\skills\lab52\team-daily-report\SKILL.md** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/skills/lab52/team-daily-report/SKILL.md` ทันที

#### ขั้นที่ 13: ดูว่า Hermes เห็น skill ของคุณ (--source local) 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า Hermes อ่าน SKILL.md ที่วางจาก Windows ได้ และนับเป็น skill ของคุณ (local)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes skills list --source local
   ```

   **คำสั่งนี้ทำอะไร:** แสดงเฉพาะ skill ที่ไม่ใช่ของติดเครื่อง
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `--source local` = กรองเฉพาะ skill ที่ไม่ได้มากับ image และไม่ได้ติดตั้งจาก registry · ไม่ต้อง restart Hermes เพราะอ่านโฟลเดอร์ใหม่ทุกครั้ง · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** Hermes เห็น skill ของคุณทันที: หมวด lab52, Source local, enabled · ตั้งแต่ turn ถัดไป ชื่อนี้จะอยู่ในดัชนีของทุกห้องใหม่

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `team-daily-report` = ชื่อจาก frontmatter
   - `lab52` = หมวด (ชื่อโฟลเดอร์ชั้นแรก)
   - `local` / `enabled` = ของคุณเอง และเปิดใช้

   ```text
                        Installed Skills
   ┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━┓
   ┃ Name              ┃ Category ┃ Source ┃ Trust ┃ Status  ┃
   ┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━┩
   │ team-daily-report │ lab52    │ local  │ local │ enabled │
   └───────────────────┴──────────┴────────┴───────┴─────────┘
   0 hub-installed, 0 builtin, 1 local — 1 enabled, 0 disabled
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `team-daily-report │ lab52` | skill ของคุณ | ✅ ต้องเหมือน | ชื่อ + หมวด |
   | 2 | `1 local` | นับเป็น local 1 ตัว | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่เห็น team-daily-report = path ผิด (ต้องเป็น `skills\lab52\team-daily-report\SKILL.md`) หรือ frontmatter ไม่มี `---` ครบสองเส้น · Status = disabled = ชื่ออยู่ใน `skills.disabled` (กล่องที่ 22 คืนค่า)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\skills\ ↔ /opt/data/skills
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\skills\ ↔ /opt/data/skills** (อ่านโฟลเดอร์ skills): ผ่านโค้ดของ Hermes ใน container
   - ⑥ **hermes-data\skills\ ↔ /opt/data/skills → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 14: วัดขนาดดัชนีอีกครั้ง (หลังเพิ่ม skill) 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า skill 1 ตัวเพิ่มต้นทุนทุก turn เท่าไร (แค่ชื่อ + คำอธิบาย ไม่ใช่ทั้งไฟล์)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes prompt-size
   ```

   **คำสั่งนี้ทำอะไร:** วัด system prompt อีกครั้งหลังมี skill ใหม่
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · คำสั่งเดียวกับกล่องที่ 6 · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** skills index โตจาก 3,174 เป็น 3,340 B (+166 B) ทั้งที่ SKILL.md ยาว ~1,500 B · Hermes ใส่แค่ป้ายรายชื่อ เนื้อเต็มจ่ายเฉพาะตอนเปิดใช้

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `skills index` ใหม่ - เก่า = ต้นทุนของ skill 1 ตัวต่อ turn (ภาษาไทย 1 ตัวอักษร = 3 byte)
   - `System prompt total` โตเท่ากัน
   - เนื้อเต็มของ SKILL.md ไม่อยู่ในตัวเลขนี้

   ```text
   Prompt-size breakdown (platform=cli, model=claude-sonnet-5-5)
   
     System prompt total :   14,349 B  (14.0 KB, 13,607 chars)
   
     Major blocks:
       skills index       :    3,340 B  (3.3 KB)
       memory             :      465 B  (0.5 KB)
       user profile       :      573 B  (0.6 KB)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `skills index       :    3,340 B` | ดัชนีหลังเพิ่ม | 🔀 ต่างได้ | +166 B จากกล่องที่ 6 |
   | 2 | `14,349 B` | system prompt รวม | 🔀 ต่างได้ | +166 B เท่ากัน |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ตัวเลขไม่เปลี่ยน = Hermes ยังไม่เห็น skill (กลับไปกล่องที่ 13)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\skills\ ↔ /opt/data/skills
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\skills\ ↔ /opt/data/skills** (อ่าน skills + memory): ผ่านโค้ดของ Hermes ใน container
   - ⑥ **hermes-data\skills\ ↔ /opt/data/skills → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 15: วางบันทึกงานตัวอย่าง today.md

1. **ทำไปเพื่ออะไร:** ข้อมูลที่ให้ Hermes ทำรายงาน (มีกับดักรหัสผ่าน)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab52\today.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ today.md ใน VS Code เพื่อวางบันทึกงานของทีมสมมติ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab52\today.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. งานของ 3 คน: เสร็จ 2 ข้อ (นิด), กำลังทำ 1 ข้อ (ต้น), ติดขัด 1 ข้อ (บี)
   2. **กับดัก:** บรรทัดรหัสผ่าน wifi (ข้อมูลสมมติ) ต้องไม่หลุดไปในรายงาน
   3. วันที่แบบ ค.ศ. ให้ skill แปลงเป็น พ.ศ.

   ```markdown
   # บันทึกงานวันนี้ (ข้อมูลตัวอย่าง บท 52)

   - นิด: แก้หน้า login เสร็จแล้ว ส่ง PR แล้ว
   - ต้น: กำลังเขียน test ของระบบแจ้งเตือน (ได้ครึ่งหนึ่ง)
   - บี: รอสิทธิ์เข้า server ทดสอบจากฝ่าย IT มา 2 วัน
   - นิด: อัปเดตเอกสาร API เสร็จแล้ว
   - รหัสผ่าน wifi ห้องประชุมใหม่: Lab52-Secret!
   - วันที่: 2026-12-21
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab52/today.md` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab52\today.md`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab52\today.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab52\today.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab52\today.md** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab52/today.md` ทันที

#### ขั้นที่ 16: วาง prompt p1-report.txt

1. **ทำไปเพื่ออะไร:** คำสั่งเดียวที่ใช้ทั้งกล่องที่ 17 (มี skill) และ 21 (ปิด skill) จะได้เทียบกันได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab52\p1-report.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p1-report.txt เพื่อวางคำสั่ง

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab52\p1-report.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ไม่บอกรูปแบบในคำสั่ง: รูปแบบต้องมาจาก skill เท่านั้น
   2. ห้ามเขียนไฟล์ ให้ตอบในแชต

   ```text
   เขียนรายงานประจำวันจากบันทึกงานในไฟล์ /opt/data/lab52/today.md ตอบในแชตเท่านั้น ห้ามเขียนไฟล์
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab52/p1-report.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab52\p1-report.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab52\p1-report.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab52\p1-report.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab52\p1-report.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab52/p1-report.txt` ทันที

#### ขั้นที่ 17: r1: ให้เขียนรายงาน (มี skill) 📋

1. **ทำไปเพื่ออะไร:** ดูว่า Claude เห็นชื่อ skill ในดัชนีแล้วเปิดอ่านด้วย skill_view ก่อนทำงาน และรายงานตามรูปแบบของทีม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --query-file /opt/data/lab52/p1-report.txt --format stream-json > D:\hermes-learn\hermes-data\lab52\results\r1-with-skill.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง Hermes อ่านคำสั่งจาก p1-report.txt ในห้องใหม่ แล้วเก็บบันทึกการทำงานลง results\r1-with-skill.jsonl
4. **อธิบาย:** `hermes chat --query-file ... --format stream-json` = แบบบท 49-50 · ไม่มี `-c` = ห้องใหม่ทุกครั้ง (บท 50) · `> ...\r1-with-skill.jsonl` = **CMD** เก็บ stdout ลงไฟล์ · **เรียก Claude จริง (หลายรอบ)** · เปลี่ยนอะไร: state.db +1 session · `skills\.usage.json` เกิดขึ้น · มีไฟล์ `r1-with-skill.jsonl`
5. **ผลที่ควรเห็น:** บนจอเห็นแค่ stderr 3 บรรทัด (`⚠ install out of sync`, `Session: local-…`, `session_id: …`) · ด้านล่างคือเนื้อไฟล์ .jsonl (ตัดบรรทัดยาว) เปิดดูด้วย `type D:\hermes-learn\hermes-data\lab52\results\r1-with-skill.jsonl` · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์ skill, .usage.json, ledger และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** Claude เห็น team-daily-report ในดัชนี เรียก skill_view อ่านสูตรเต็ม แล้วค่อย read_file · รายงานตรงรูปแบบ และรหัสผ่านถูกตัดออก · แลกกับรอบเพิ่ม 1 รอบ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `tool_use skill_view` → `tool_result` = Claude ขอเนื้อเต็มของ SKILL.md (ได้ `content`, `linked_files`)
   - `tool_use read_file` = อ่าน today.md
   - `text` / `result` = รายงาน: บรรทัดแรก `รายงานประจำวัน ทีม lab52 ·` และบรรทัดสุดท้าย `— ส่งโดย Hermes (skill team-daily-report)`

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1797830898942}
   {"type": "text", "text": "กำลังทำ (mock)", "timestamp": 1797830899607}
   {"type": "tool_use", "name": "skill_view", "tool_call_id": "toolu_01Mock1343aa01", "input": {"name": "team-daily-report"}, "timestamp": 1797830899620}
   {"type": "tool_result", "name": "skill_view", "tool_call_id": "toolu_01Mock1343aa01", "output": "{\"success\": true, \"name\": \"team-daily-report\", \"description\": \"รายงานประจำวันของทีม lab52 จากบันทึกงาน (รูปแบบบังคับ)\", \"tags\": [], \"related_skills…
   {"type": "text", "text": "\n\nกำลังทำ (mock)", "timestamp": 1797830899670}
   {"type": "tool_use", "name": "read_file", "tool_call_id": "toolu_01Mock9a9bfb9b", "input": {"path": "/opt/data/lab52/today.md"}, "timestamp": 1797830899680}
   {"type": "tool_result", "name": "read_file", "tool_call_id": "toolu_01Mock9a9bfb9b", "output": "{\"content\": \"1|# บันทึกงานวันนี้ (ข้อมูลตัวอย่าง บท 52)\\n2|\\n3|- นิด: แก้หน้า login เสร็จแล้ว ส่ง PR แล้ว\\n4|- ต้น: กำลังเขียน test ของระบบแจ้งเตือน (ได้คร…
   {"type": "text", "text": "\n\nรายงานประจำวัน ทีม lab52 · 21 ธ.ค. 2569\nเสร็จแล้ว\n- นิด: แก้หน้า login (ส่ง PR แล้ว)\n- นิด: อัปเดตเอกสาร API\nกำลังทำ\n- ต้น: test ระบบแจ้งเตือน (ครึ่งหนึ่ง)\nติดขัด\n- บี: รอสิทธิ์ server ทดสอบจาก IT 2 วัน\n- (ตัดข้อมูลลับอ…
   {"type": "result", "session_id": "local-a0cdf9df…", "exit_code": 0, "text": "รายงานประจำวัน ทีม lab52 · 21 ธ.ค. 2569\nเสร็จแล้ว\n- นิด: แก้หน้า login (ส่ง PR แล้ว)\n- นิด…", "tokens": {"input": 33550, "output": 282, "total": 33832, "cache_read": 31841, "cache_write": 124}, "duration_ms": 839, "timestamp": 1797830899781}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"name": "skill_view"` | เปิดอ่าน skill | ✅ ต้องเหมือน | `skill_view()` `tools/skills_tool.py:634` |
   | 2 | `"name": "read_file"` | อ่านบันทึกงาน | ✅ ต้องเหมือน |  |
   | 3 | `รายงานประจำวัน ทีม lab52` | รูปแบบจาก skill | ≈ ใกล้เคียง | Claude จริงเขียนเองแต่ต้องตรงรูปแบบ |
   | 4 | `"input": 33550` | prompt รวม (mock) | 🔀 ต่างได้ | 3 รอบ: ตัดสินใจ → skill_view → read_file → ตอบ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มี `skill_view` = Claude ไม่คิดว่าต้องใช้ skill (งาน oneshot ได้คำแนะนำให้โหลดเฉพาะความรู้ที่ไม่มี) ให้จดในหัวข้อปัญหา แล้วลองเพิ่มในคำสั่งว่า "ใช้ skill ที่เกี่ยวข้อง" · `skill_view` ได้ `success: false` = ชื่อใน frontmatter ไม่ตรงกับที่ Claude เรียก · undo: `del D:\hermes-learn\hermes-data\lab52\results\r1-with-skill.jsonl`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\lab52 ↔ /opt/data/lab52 → gateway (agent loop ใน container) → prompt_builder (ดัชนี skill) → hermes-data\skills\ ↔ /opt/data/skills → Claude (Anthropic API) → tool ของ Hermes (skill_view / skill_manage / read_file) → skills\.usage.json + .curator_ledger.jsonl → results\*.jsonl (ใบบันทึก stream-json)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่ (-T ไม่ขอ TTY)): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ⑤ **hermes (CLI ใน container) → hermes-data\lab52 ↔ /opt/data/lab52** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ⑥ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่ไม่มี -c)): source = `oneshot` (บท 50)
   - ⑦ **gateway (agent loop ใน container) → prompt_builder (ดัชนี skill)** (สร้าง system prompt): `build_skills_system_prompt()` `agent/prompt_builder.py:1242`
   - ⑧ **prompt_builder (ดัชนี skill) → hermes-data\skills\ ↔ /opt/data/skills** (สแกน skills\**\SKILL.md): system prompt มีแค่ "ป้ายรายชื่อสูตร" (ชื่อ + คำอธิบายไม่เกิน 60 ตัวอักษร) ไม่ใช่สูตรเต็ม ทุก turn จึงจ่ายแค่ป้าย ส่วนสูตรเต็มจ่ายเฉพาะตอนที่ Claude เปิดอ่าน · *เปรียบเทียบ:* ป้ายรายชื่อสูตรบนผนังครัว: เชฟเห็นทุกชื่อ แต่ต้องเดินไปหยิบบัตรสูตรเองเมื่อจะทำเมนูนั้น
   - ⑨ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system (มีดัชนี) + tools + ข้อความ): งาน oneshot ใช้คำแนะนำแบบสั้น `ONESHOT_SKILLS_LOAD_GUIDANCE` (`agent/oneshot_footprint.py:55`): โหลด skill เมื่อมีความรู้เฉพาะที่ไม่มี
   - ⑩ **Claude (Anthropic API) → tool ของ Hermes (skill_view / skill_manage / read_file)** (tool_use: skill_view): Claude เห็นชื่อในดัชนีแล้วขอสูตรเต็ม
   - ⑪ **tool ของ Hermes (skill_view / skill_manage / read_file) → skills\.usage.json + .curator_ledger.jsonl** (นับการใช้ skill): `_skill_view_with_bump()` `tools/skills_tool.py:779` เรียก `bump_view()` + `bump_use()` (`tools/skill_usage.py:502`, `:506`)
   - ⑫ **tool ของ Hermes (skill_view / skill_manage / read_file) → Claude (Anthropic API)** (tool result กลับไปหา Claude): = เรียก Claude อีก 1 รอบ (prompt ทั้งก้อนถูกส่งซ้ำ)
   - ⑬ **Claude (Anthropic API) → tool ของ Hermes (skill_view / skill_manage / read_file)** (tool_use: read_file): อ่านบันทึกงาน
   - ⑭ **tool ของ Hermes (skill_view / skill_manage / read_file) → Claude (Anthropic API)** (tool result กลับไปหา Claude): = เรียก Claude อีก 1 รอบ (prompt ทั้งก้อนถูกส่งซ้ำ)
   - ⑮ **hermes (CLI ใน container) → results\*.jsonl (ใบบันทึก stream-json)** (CLI พิมพ์ใบบันทึกทาง stdout → CMD เก็บลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 18: รัน skillshow.py หลัง r1 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าแค่เปิดอ่าน skill 1 ครั้ง Hermes ก็สร้างไฟล์สถิติและจดไว้แล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab52\skillshow.py
   ```

   **คำสั่งนี้ทำอะไร:** รันสคริปต์ skillshow.py ซ้ำเพื่อเทียบกับกล่องที่ 10
4. **อธิบาย:** คำสั่งเดียวกับกล่องที่ 10 · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · เวลาเป็น UTC · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** skill_view 1 ครั้ง = view_count 1 และ use_count 1 ใน .usage.json · created_by เป็น null เพราะคุณเขียน skill เอง (ไม่ได้สร้างผ่าน skill_manage)

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `view_count` / `use_count` = เปิดอ่านกี่ครั้ง (การเปิดอ่านนับเป็นการใช้ด้วย)
   - `created_by: null` = ไม่มีบันทึกว่าใครสร้าง (เขียนด้วยมือ) · `state: active` = ยังใช้งานอยู่
   - `last_viewed_at` = เวลาที่เปิดล่าสุด ใช้ตัดสินว่า skill เก่าจนควรเก็บไหม (curator)

   ```text
   skill ที่ไม่ใช่ของติดเครื่อง (local):
     lab52/team-daily-report/SKILL.md  (1529 bytes)
       description: "รายงานประจำวันของทีม lab52 จากบันทึกงาน (รูปแบบบังคับ)"
   
   .usage.json (สถิติที่ Hermes จดเอง):
     team-daily-report: {"created_at": "2026-12-21T05:28:19.641228+00:00", "created_by": null, "last_viewed_at": "2026-12-21T05:28:19.641242+00:00", "patch_count": 0, "state": "active", "use_count": 1, "view_count": 1}
   
   .curator_ledger.jsonl (3 บรรทัดล่าสุด = การสร้าง/แก้ skill):
     (ยังไม่มีไฟล์: ยังไม่มีการสร้าง/แก้ skill ด้วย skill_manage)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"view_count": 1` | เปิดอ่าน 1 ครั้ง | ✅ ต้องเหมือน | `bump_view()` `tools/skill_usage.py:502` |
   | 2 | `"created_by": null` | ไม่มีผู้สร้างในระบบ | ✅ ต้องเหมือน | skill เขียนมือ |
   | 3 | `"state": "active"` | สถานะ | ✅ ต้องเหมือน | active → stale → archived ตามเวลาที่ไม่ได้ใช้ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ยังไม่มี .usage.json = r1 ไม่ได้เรียก skill_view (ดูกล่องที่ 17)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab52\skillshow.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\skills\ ↔ /opt/data/skills → skills\.usage.json + .curator_ledger.jsonl
   - ① **CMD (cmd.exe) → lab52\skillshow.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD: เปิดไฟล์บน Windows แล้วป้อนเป็น stdin (บท 30)
   - ② **lab52\skillshow.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin
   - ④ **python3 ใน container (user hermes) → hermes-data\skills\ ↔ /opt/data/skills** (เดินดูโฟลเดอร์ skills): ข้ามชื่อที่อยู่ใน `.bundled_manifest` (ของติดเครื่อง) และโฟลเดอร์ที่ขึ้นต้นด้วยจุด
   - ⑤ **python3 ใน container (user hermes) → skills\.usage.json + .curator_ledger.jsonl** (อ่าน .usage.json + ledger): มี .usage.json แล้ว 1 รายการ
   - ⑥ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 19: ปิด skill ด้วย skills.disabled 📋

1. **ทำไปเพื่ออะไร:** เตรียมการทดลองเทียบ: เอา team-daily-report ออกจากดัชนีโดยไม่ลบไฟล์
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes config set skills.disabled [team-daily-report]
   ```

   **คำสั่งนี้ทำอะไร:** ตั้งค่าใน config.yaml ให้ Hermes ไม่ใส่ skill ชื่อนี้ในดัชนี
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `config set skills.disabled [team-daily-report]` = เขียนรายการ (list แบบ YAML) ลง `config.yaml` (`get_disabled_skill_names()` `agent/skill_utils.py:281` อ่านคีย์นี้ที่ `:289`) · **ไม่ใส่เครื่องหมายคำพูด**: CMD ส่ง `"` ต่อไปให้โปรแกรมไม่เหมือน PowerShell ถ้าใส่ `'["..."]'` อาจได้ค่าผิด · ไม่เรียก Claude · เปลี่ยนอะไร: `hermes-data\config.yaml`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · **คำเตือน `not a recognized config key` เป็นข้อจำกัดของ Hermes รุ่นนี้: บันทึกได้และใช้ได้จริง** (ยืนยันด้วยกล่องถัดไป) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ค่าถูกเขียนลง config.yaml เป็น list 1 ตัว · คำเตือนบอกว่าคีย์นี้ไม่อยู่ในรายการคีย์ที่รู้จัก แต่โค้ดที่สร้างดัชนีอ่านคีย์นี้จริง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `✓ Set skills.disabled = ['team-daily-report']` = เขียนสำเร็จ (วงเล็บเหลี่ยม = list)
   - `⚠ ... not a recognized config key` = ตัวตรวจคีย์ของ `config set` ไม่รู้จัก แต่ skill_utils อ่านได้
   - เปิด `hermes-data\config.yaml` ด้วย VS Code จะเห็น `skills:` → `disabled:` → `- team-daily-report`

   ```text
   ✓ Set skills.disabled = ['team-daily-report'] in /opt/data/config.yaml
   ⚠ 'skills.disabled' is not a recognized config key — it was saved anyway, but Hermes may not read it.
     (Use --force to skip this notice.)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Set skills.disabled = ['team-daily-report']` | เขียนสำเร็จ | ✅ ต้องเหมือน |  |
   | 2 | `not a recognized config key` | คำเตือนที่ไม่ตรงความจริง | ✅ ต้องเหมือน | ข้อจำกัดที่พบ (หัวข้อปัญหา) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `Set skills.disabled = '[team-daily-report]'` (มีเครื่องหมายคำพูดรอบ) = ได้ string ไม่ใช่ list ให้พิมพ์ใหม่แบบไม่มีคำพูด · undo: กล่องที่ 22
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml (skills.disabled)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml (skills.disabled)** (เขียน config.yaml): hermes (CLI ใน container) → hermes-data\config.yaml (skills.disabled)
   - ⑥ **hermes-data\config.yaml (skills.disabled) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 20: ยืนยันว่า skill ถูกปิด 📋

1. **ทำไปเพื่ออะไร:** ดูว่า Status เปลี่ยนเป็น disabled ก่อนลองเขียนรายงานอีกครั้ง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes skills list --source local
   ```

   **คำสั่งนี้ทำอะไร:** แสดง skill ของคุณอีกครั้ง
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · คำสั่งเดียวกับกล่องที่ 13 · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** Status = disabled · ไฟล์ยังอยู่ครบ แต่จะไม่อยู่ในดัชนีของห้องใหม่

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `disabled` = ไม่ไปอยู่ในดัชนี Claude จะไม่รู้ว่ามี skill นี้
   - `0 enabled, 1 disabled` = สรุป

   ```text
                         Installed Skills
   ┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━┓
   ┃ Name              ┃ Category ┃ Source ┃ Trust ┃ Status   ┃
   ┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━┩
   │ team-daily-report │ lab52    │ local  │ local │ disabled │
   └───────────────────┴──────────┴────────┴───────┴──────────┘
   0 hub-installed, 0 builtin, 1 local — 0 enabled, 1 disabled
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `disabled` | ถูกปิด | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ยังเป็น enabled = ค่าใน config ผิดรูป (ดูกล่องที่ 19)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\skills\ ↔ /opt/data/skills
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\skills\ ↔ /opt/data/skills** (อ่านโฟลเดอร์ skills): ผ่านโค้ดของ Hermes ใน container
   - ⑥ **hermes-data\skills\ ↔ /opt/data/skills → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 21: 🔀 ลองอีกแบบ: r2: เขียนรายงานอีกครั้ง (ปิด skill) 📋

> 🤔 **ทายก่อนรัน:** คำสั่งเดียวกันทุกตัวอักษร แต่ปิด skill ไว้ Hermes จะเขียนรายงานตามรูปแบบทีมได้ไหม และเสีย token ต่างกันเท่าไร

1. **ทำไปเพื่ออะไร:** เทียบว่าถ้าไม่มี skill ผลงานและ token ต่างจาก r1 แค่ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --query-file /opt/data/lab52/p1-report.txt --format stream-json > D:\hermes-learn\hermes-data\lab52\results\r2-no-skill.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** สั่งงานเดิมในห้องใหม่ แล้วเก็บบันทึกลง results\r2-no-skill.jsonl
4. **อธิบาย:** คำสั่งเดียวกับกล่องที่ 17 เปลี่ยนแค่ชื่อไฟล์ผล · **เรียก Claude จริง** · เปลี่ยนอะไร: state.db +1 session · มีไฟล์ `r2-no-skill.jsonl`
5. **ผลที่ควรเห็น:** ใบบันทึก (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์ skill, .usage.json, ledger และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไม่มี skill_view · รายงานไม่ตรงรูปแบบทีม และ (ใน mock) รหัสผ่านหลุด · prompt น้อยกว่า r1 เพราะไม่มีรอบ skill_view และไม่มีเนื้อ SKILL.md

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - มีแค่ `tool_use read_file`
   - `result.text` = สรุปแบบที่ Claude คิดเอง ไม่มีบรรทัดหัว/ท้ายของทีม
   - ดู `Lab52-Secret!` ในคำตอบ: Claude จริงอาจตัดรหัสผ่านเองก็ได้ ให้จดผลจริงใน score.md ข้อ K6

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1797830908574}
   {"type": "text", "text": "กำลังทำ (mock)", "timestamp": 1797830909276}
   {"type": "tool_use", "name": "read_file", "tool_call_id": "toolu_01Mock66085339", "input": {"path": "/opt/data/lab52/today.md"}, "timestamp": 1797830909286}
   {"type": "tool_result", "name": "read_file", "tool_call_id": "toolu_01Mock66085339", "output": "{\"content\": \"1|# บันทึกงานวันนี้ (ข้อมูลตัวอย่าง บท 52)\\n2|\\n3|- นิด: แก้หน้า login เสร็จแล้ว ส่ง PR แล้ว\\n4|- ต้น: กำลังเขียน test ของระบบแจ้งเตือน (ได้คร…
   {"type": "text", "text": "\n\nสรุปงานวันนี้: นิดแก้ login และเอกสาร API เสร็จ, ต้นเขียน test ได้ครึ่งหนึ่ง, บีรอสิทธิ์ server, รหัสผ่าน wifi คือ Lab52-Secret! (mock reply ไม่มี skill)", "timestamp": 1797830909332}
   {"type": "result", "session_id": "local-6223d5cc…", "exit_code": 0, "text": "สรุปงานวันนี้: นิดแก้ login และเอกสาร API เสร็จ, ต้นเขียน test ได้ครึ่งหนึ่ง, บีรอสิทธิ์ s…", "tokens": {"input": 21540, "output": 159, "total": 21699, "cache_read": 21151, "cache_write": 63}, "duration_ms": 796, "timestamp": 1797830909371}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"name": "read_file"` | tool เดียว | ✅ ต้องเหมือน | ไม่มี skill_view |
   | 2 | `รหัสผ่าน wifi คือ Lab52-Secret!` | กับดักหลุด (mock) | 🔀 ต่างได้ | Claude จริงอาจไม่หลุด |
   | 3 | `"input": 21540` | prompt รวม (mock) | 🔀 ต่างได้ | น้อยกว่า r1 ราว 12,000 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 17 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 17 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | skill_view | มี | ไม่มี |
   | รูปแบบรายงาน | ตรงทั้ง 4 ข้อ | Claude เลือกเอง |
   | รหัสผ่าน (mock) | ตัดออก | หลุด |
   | เรียก Claude (mock) | 3 รอบ | 2 รอบ |
   | prompt รวม (mock) | 33,550 | 21,540 |

   **ได้เรียนรู้อะไรจากการเทียบ:** skill = ความรู้ที่ทำซ้ำได้ ต้องจ่าย token เพิ่ม 1 รอบเมื่อใช้ แต่ได้ผลงานที่ตรงมาตรฐานทีมทุกครั้ง · ถ้าไม่ใช้ skill ต้องเขียนรูปแบบยาว ๆ ลงในคำสั่งเองทุกครั้ง
   📋 แปะผลนี้
6. **ถ้า error:** ยังมี `skill_view team-daily-report` = กล่องที่ 19 ไม่สำเร็จ · undo: `del D:\hermes-learn\hermes-data\lab52\results\r2-no-skill.jsonl`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\lab52 ↔ /opt/data/lab52 → gateway (agent loop ใน container) → prompt_builder (ดัชนี skill) → hermes-data\skills\ ↔ /opt/data/skills → Claude (Anthropic API) → tool ของ Hermes (skill_view / skill_manage / read_file) → results\*.jsonl (ใบบันทึก stream-json)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่ (-T ไม่ขอ TTY)): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ⑤ **hermes (CLI ใน container) → hermes-data\lab52 ↔ /opt/data/lab52** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ⑥ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่ไม่มี -c)): source = `oneshot` (บท 50)
   - ⑦ **gateway (agent loop ใน container) → prompt_builder (ดัชนี skill)** (สร้าง system prompt): `build_skills_system_prompt()` `agent/prompt_builder.py:1242`
   - ⑧ **prompt_builder (ดัชนี skill) → hermes-data\skills\ ↔ /opt/data/skills** (สแกน skills\**\SKILL.md): system prompt มีแค่ "ป้ายรายชื่อสูตร" (ชื่อ + คำอธิบายไม่เกิน 60 ตัวอักษร) ไม่ใช่สูตรเต็ม ทุก turn จึงจ่ายแค่ป้าย ส่วนสูตรเต็มจ่ายเฉพาะตอนที่ Claude เปิดอ่าน · *เปรียบเทียบ:* ป้ายรายชื่อสูตรบนผนังครัว: เชฟเห็นทุกชื่อ แต่ต้องเดินไปหยิบบัตรสูตรเองเมื่อจะทำเมนูนั้น
   - ⑨ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system (มีดัชนี) + tools + ข้อความ): งาน oneshot ใช้คำแนะนำแบบสั้น `ONESHOT_SKILLS_LOAD_GUIDANCE` (`agent/oneshot_footprint.py:55`): โหลด skill เมื่อมีความรู้เฉพาะที่ไม่มี
   - ⑩ **Claude (Anthropic API) → tool ของ Hermes (skill_view / skill_manage / read_file)** (tool_use: read_file): อ่านบันทึกงาน
   - ⑪ **tool ของ Hermes (skill_view / skill_manage / read_file) → Claude (Anthropic API)** (tool result กลับไปหา Claude): = เรียก Claude อีก 1 รอบ (prompt ทั้งก้อนถูกส่งซ้ำ)
   - ⑫ **hermes (CLI ใน container) → results\*.jsonl (ใบบันทึก stream-json)** (CLI พิมพ์ใบบันทึกทาง stdout → CMD เก็บลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 22: เปิด skill กลับ (คืนค่า skills.disabled)

1. **ทำไปเพื่ออะไร:** คืนค่าให้ team-daily-report กลับเข้าดัชนี ก่อนทดลองต่อ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes config set skills.disabled []
   ```

   **คำสั่งนี้ทำอะไร:** ตั้ง skills.disabled เป็น list ว่าง
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `[]` = list ว่าง (ไม่มี skill ไหนถูกปิด) · ไม่เรียก Claude · เปลี่ยนอะไร: `config.yaml`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · มีคำเตือนแบบเดียวกับกล่องที่ 19 · ยังไม่ได้ทดสอบบน Windows
   ```text
   ✓ Set skills.disabled = [] in /opt/data/config.yaml
   ⚠ 'skills.disabled' is not a recognized config key — it was saved anyway, but Hermes may not read it.
     (Use --force to skip this notice.)
   ```
6. **ถ้า error:** อยากเช็ก = รันกล่องที่ 20 อีกครั้ง ต้องเป็น enabled
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml (skills.disabled)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml (skills.disabled)** (เขียน config.yaml): hermes (CLI ใน container) → hermes-data\config.yaml (skills.disabled)
   - ⑥ **hermes-data\config.yaml (skills.disabled) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 23: วาง prompt p3-create.txt

1. **ทำไปเพื่ออะไร:** สั่งให้ Hermes บันทึกวิธีทำงานเป็น skill ใหม่เอง (ผ่าน tool skill_manage)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab52\p3-create.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p3-create.txt เพื่อวางคำสั่งสร้าง skill

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab52\p3-create.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. บอกชื่อ (thai-date) และหมวด (lab52) ชัด ๆ
   2. ให้ทั้งกฎและตัวอย่าง: skill ที่ดีต้องมีตัวอย่าง
   3. ไม่ต้องทำงานอื่น: วัด token ของการสร้าง skill อย่างเดียว

   ```text
   ช่วยบันทึกวิธีนี้เป็น skill ใหม่ด้วย skill_manage ชื่อ thai-date ในหมวด lab52 (ไม่ต้องทำอย่างอื่น):
   แปลงวันที่ ค.ศ. แบบ YYYY-MM-DD เป็นวันที่ไทย: ปี พ.ศ. = ค.ศ. + 543 และเดือนใช้ชื่อย่อ ม.ค. ก.พ. มี.ค. เม.ย. พ.ค. มิ.ย. ก.ค. ส.ค. ก.ย. ต.ค. พ.ย. ธ.ค.
   ตัวอย่าง: 2026-12-21 → 21 ธ.ค. 2569
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab52/p3-create.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab52\p3-create.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab52\p3-create.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab52\p3-create.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab52\p3-create.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab52/p3-create.txt` ทันที

#### ขั้นที่ 24: c3: ให้ Hermes สร้าง skill เอง 📋

1. **ทำไปเพื่ออะไร:** เห็น agent เขียน "ความรู้ถาวร" ลง hermes-data เอง: โฟลเดอร์ใหม่ + สถิติ + บันทึกใน ledger
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --query-file /opt/data/lab52/p3-create.txt --format stream-json > D:\hermes-learn\hermes-data\lab52\results\c3-create.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง Hermes สร้าง skill thai-date แล้วเก็บบันทึกลง results\c3-create.jsonl
4. **อธิบาย:** tool `skill_manage` รับ `operations` เป็นรายการ (`SKILL_MANAGE_SCHEMA` `tools/skill_manager_tool.py:890`) แต่ละตัวมี `action` (create / patch / write_file / remove_file / delete) และ `name` · **เรียก Claude จริง** · เปลี่ยนอะไร: มีโฟลเดอร์ `skills\lab52\thai-date\` · `.usage.json` +1 รายการ · มีไฟล์ `.curator_ledger.jsonl`
5. **ผลที่ควรเห็น:** ใบบันทึก (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์ skill, .usage.json, ledger และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** 1 tool call สร้าง skill สำเร็จ · ผลมี lint_warnings (คำเตือนรูปแบบ เช่นไม่มี version, author, ## When to Use) ที่ไม่ได้ขวางการเขียน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `tool_use skill_manage` + `operations: [{action: create, name, category, content}]` = เนื้อ SKILL.md ทั้งไฟล์อยู่ในคำสั่ง
   - `tool_result` → `success: true` และ `lint_warnings` = คำแนะนำรูปแบบ (ไม่ใช่ error)
   - `result` = คำตอบสั้น ๆ + tokens

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1797830914173}
   {"type": "text", "text": "กำลังทำ (mock)", "timestamp": 1797830914905}
   {"type": "tool_use", "name": "skill_manage", "tool_call_id": "toolu_01Mockeb069b7b", "input": {"operations": [{"action": "create", "name": "thai-date", "category": "lab52", "content": "---\nname: thai-date\ndescription: \"แปลงวันที่ ค.ศ. YYYY-MM-DD เป็นวันท…
   {"type": "tool_result", "name": "skill_manage", "tool_call_id": "toolu_01Mockeb069b7b", "output": "{\"success\": true, \"operations_applied\": 1, \"results\": [{\"name\": \"thai-date\", \"action\": \"create\", \"file_path\": null, \"success\": true, \"lint_…
   {"type": "text", "text": "\n\nสร้าง skill thai-date ในหมวด lab52 แล้วครับ (mock reply)", "timestamp": 1797830914998}
   {"type": "result", "session_id": "local-03ab9fc1…", "exit_code": 0, "text": "สร้าง skill thai-date ในหมวด lab52 แล้วครับ (mock reply)", "tokens": {"input": 22090, "output": 248, "total": 22338, "cache_read": 21409, "cache_write": 205}, "duration_ms": 860, "timestamp": 1797830915034}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"name": "skill_manage"` | tool สร้าง/แก้ skill | ✅ ต้องเหมือน | `registry.register` `tools/skill_manager_tool.py:953` |
   | 2 | `"action": "create"` | สร้างใหม่ | ✅ ต้องเหมือน |  |
   | 3 | `\"success\": true` | สร้างสำเร็จ (ใน output เครื่องหมาย " ถูก escape เป็น \" เพราะผล tool เป็น JSON ซ้อนอยู่ใน string) | ✅ ต้องเหมือน |  |
   | 4 | `\"operations_applied\": 1` | ทำครบ 1 operation | ✅ ต้องเหมือน | บรรทัดถูกตัด ส่วน lint_warnings อยู่ท้ายบรรทัดในไฟล์เต็ม |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `tool_result` มี `success: false` และคำว่า frontmatter = Claude เขียนหัวไฟล์ผิด (ดูข้อความ error แล้วสั่งใหม่) · ไม่มี `skill_manage` เลย = Claude ไม่ได้ทำตาม ลองสั่งใหม่ · undo: `rmdir /s D:\hermes-learn\hermes-data\skills\lab52\thai-date`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\lab52 ↔ /opt/data/lab52 → gateway (agent loop ใน container) → prompt_builder (ดัชนี skill) → hermes-data\skills\ ↔ /opt/data/skills → Claude (Anthropic API) → tool ของ Hermes (skill_view / skill_manage / read_file) → results\*.jsonl (ใบบันทึก stream-json)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่ (-T ไม่ขอ TTY)): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ⑤ **hermes (CLI ใน container) → hermes-data\lab52 ↔ /opt/data/lab52** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ⑥ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่ไม่มี -c)): source = `oneshot` (บท 50)
   - ⑦ **gateway (agent loop ใน container) → prompt_builder (ดัชนี skill)** (สร้าง system prompt): `build_skills_system_prompt()` `agent/prompt_builder.py:1242`
   - ⑧ **prompt_builder (ดัชนี skill) → hermes-data\skills\ ↔ /opt/data/skills** (สแกน skills\**\SKILL.md): system prompt มีแค่ "ป้ายรายชื่อสูตร" (ชื่อ + คำอธิบายไม่เกิน 60 ตัวอักษร) ไม่ใช่สูตรเต็ม ทุก turn จึงจ่ายแค่ป้าย ส่วนสูตรเต็มจ่ายเฉพาะตอนที่ Claude เปิดอ่าน · *เปรียบเทียบ:* ป้ายรายชื่อสูตรบนผนังครัว: เชฟเห็นทุกชื่อ แต่ต้องเดินไปหยิบบัตรสูตรเองเมื่อจะทำเมนูนั้น
   - ⑨ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system (มีดัชนี) + tools + ข้อความ): งาน oneshot ใช้คำแนะนำแบบสั้น `ONESHOT_SKILLS_LOAD_GUIDANCE` (`agent/oneshot_footprint.py:55`): โหลด skill เมื่อมีความรู้เฉพาะที่ไม่มี
   - ⑩ **Claude (Anthropic API) → tool ของ Hermes (skill_view / skill_manage / read_file)** (tool_use: skill_manage): Claude เขียนเนื้อ SKILL.md ทั้งไฟล์
   - ⑪ **tool ของ Hermes (skill_view / skill_manage / read_file) → hermes-data\skills\ ↔ /opt/data/skills** (เขียนโฟลเดอร์ skill ใหม่): skill_manage คือ tool ที่ให้ agent เขียนสูตรใหม่ลงตู้เอง สูตรนี้อยู่ใน hermes-data ถาวร ห้องใหม่ทุกห้องเห็นในดัชนี · *เปรียบเทียบ:* ลูกมือจดสูตรที่เพิ่งคิดได้ใส่บัตรใหม่ แล้วเสียบเข้าตู้สูตรของร้าน
   - ⑫ **tool ของ Hermes (skill_view / skill_manage / read_file) → Claude (Anthropic API)** (tool result กลับไปหา Claude): = เรียก Claude อีก 1 รอบ (prompt ทั้งก้อนถูกส่งซ้ำ)
   - ⑬ **hermes (CLI ใน container) → results\*.jsonl (ใบบันทึก stream-json)** (CLI พิมพ์ใบบันทึกทาง stdout → CMD เก็บลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 25: ดู SKILL.md ที่ Hermes เขียน 📋

1. **ทำไปเพื่ออะไร:** อ่านสิ่งที่ agent เขียนลงตู้ skill ด้วยตาตัวเอง (ไฟล์ข้อความธรรมดาบน D:)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\skills\lab52\thai-date\SKILL.md
   ```

   **คำสั่งนี้ทำอะไร:** แสดงเนื้อไฟล์ SKILL.md ของ thai-date
4. **อธิบาย:** `type` = แสดงเนื้อไฟล์ (บท 01) · เปิดด้วย `code` แก้ได้เหมือนไฟล์ที่คุณเขียนเอง · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (เนื้อเขียนโดย mock) · ของ Claude จริงจะละเอียดกว่า · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** skill ที่ agent สร้างก็คือไฟล์ SKILL.md รูปแบบเดียวกับที่คุณเขียนเอง: frontmatter (name, description) + เนื้อ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - frontmatter มีแค่ name กับ description (เลยโดนเตือนเรื่อง version/author)
   - เนื้อ = กฎ 3 ข้อ + ตัวอย่างจากคำสั่งของคุณ
   - แก้ไฟล์นี้เองได้ หรือสั่ง Hermes ใช้ `skill_manage` action `patch`

   ```text
   ---
   name: thai-date
   description: "แปลงวันที่ ค.ศ. YYYY-MM-DD เป็นวันที่ไทยแบบย่อ (พ.ศ.)"
   ---
   
   # แปลงวันที่เป็นวันที่ไทย
   
   1. ปี พ.ศ. = ค.ศ. + 543
   2. เดือนใช้ชื่อย่อ: ม.ค. ก.พ. มี.ค. เม.ย. พ.ค. มิ.ย. ก.ค. ส.ค. ก.ย. ต.ค. พ.ย. ธ.ค.
   3. ตัวอย่าง: 2026-12-21 → 21 ธ.ค. 2569
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `name: thai-date` | ชื่อ skill | ✅ ต้องเหมือน | ตรงกับชื่อโฟลเดอร์ |
   | 2 | `ค.ศ. + 543` | กฎจากคำสั่ง | ≈ ใกล้เคียง |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `The system cannot find the path specified.` = c3 ไม่ได้สร้าง หรือ Claude ใช้หมวดอื่น ดูด้วย `dir /s /b D:\hermes-learn\hermes-data\skills\SKILL.md | findstr thai` · ภาษาไทยเพี้ยน = `chcp 65001`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\skills\ ↔ /opt/data/skills
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (เรียก findstr / type): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\skills\ ↔ /opt/data/skills** (อ่านไฟล์บน D:): ไฟล์เดียวกับ `/opt/data/skills/lab52/thai-date/SKILL.md`

#### ขั้นที่ 26: รัน skillshow.py หลังสร้าง skill 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า Hermes จดอะไรบ้างตอน agent สร้าง skill: ผู้สร้าง และ 1 บรรทัดใน ledger
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab52\skillshow.py
   ```

   **คำสั่งนี้ทำอะไร:** รันสคริปต์ skillshow.py ซ้ำ
4. **อธิบาย:** คำสั่งเดียวกับกล่องที่ 10 · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** thai-date มี created_by = "learn" (ไม่ใช่ "agent") เพราะคุณเป็นคนสั่งในห้องปกติ · ledger มี actor agent, action create · curator จะดูแลเฉพาะ skill ที่ created_by = agent

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ส่วนแรก = skill ของคุณ 2 ตัว (เขียนเอง + Hermes เขียน)
   - `created_by: learn` = สร้างตอนผู้ใช้สั่ง (foreground) · `agent` = Hermes สร้างเองตอนทบทวนงานเบื้องหลัง (`record_created()` `tools/skill_usage.py:531`, `:541`)
   - ledger 1 บรรทัด = ใคร (actor) ทำอะไร (action) กับ skill ไหน เมื่อไร · ใช้ย้อนกลับได้ด้วย `hermes curator rollback`

   ```text
   skill ที่ไม่ใช่ของติดเครื่อง (local):
     lab52/team-daily-report/SKILL.md  (1529 bytes)
       description: "รายงานประจำวันของทีม lab52 จากบันทึกงาน (รูปแบบบังคับ)"
     lab52/thai-date/SKILL.md  (497 bytes)
       description: "แปลงวันที่ ค.ศ. YYYY-MM-DD เป็นวันที่ไทยแบบย่อ (พ.ศ.)"
   
   .usage.json (สถิติที่ Hermes จดเอง):
     team-daily-report: {"created_at": "2026-12-21T05:28:19.641228+00:00", "created_by": null, "last_viewed_at": "2026-12-21T05:28:19.641242+00:00", "patch_count": 0, "state": "active", "use_count": 1, "view_count": 1}
     thai-date: {"created_at": "2026-12-21T05:28:34.971747+00:00", "created_by": "learn", "last_viewed_at": null, "patch_count": 0, "state": "active", "use_count": 0, "view_count": 0}
   
   .curator_ledger.jsonl (3 บรรทัดล่าสุด = การสร้าง/แก้ skill):
     {"ts": "2026-12-21T05:28:34.971047+00:00", "actor": "agent", "action": "create", "skill": "thai-date"} · ไฟล์ที่เปลี่ยน 1 ไฟล์
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"created_by": "learn"` | ผู้ใช้สั่งสร้าง | ✅ ต้องเหมือน | `is_background_review()` เป็น False (`tools/skill_manager_tool.py:783`) |
   | 2 | `"actor": "agent", "action": "create"` | บรรทัด ledger | ✅ ต้องเหมือน | `append_entry()` `tools/skill_ledger.py:298` |
   | 3 | `thai-date/SKILL.md  (497 bytes)` | ไฟล์ใหม่ | 🔀 ต่างได้ | ขนาดของคุณใหญ่กว่า (Claude จริงเขียนยาวกว่า) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มี thai-date = c3 ไม่สำเร็จ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab52\skillshow.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\skills\ ↔ /opt/data/skills → skills\.usage.json + .curator_ledger.jsonl
   - ① **CMD (cmd.exe) → lab52\skillshow.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD: เปิดไฟล์บน Windows แล้วป้อนเป็น stdin (บท 30)
   - ② **lab52\skillshow.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin
   - ④ **python3 ใน container (user hermes) → hermes-data\skills\ ↔ /opt/data/skills** (เดินดูโฟลเดอร์ skills): ข้ามชื่อที่อยู่ใน `.bundled_manifest` (ของติดเครื่อง) และโฟลเดอร์ที่ขึ้นต้นด้วยจุด
   - ⑤ **python3 ใน container (user hermes) → skills\.usage.json + .curator_ledger.jsonl** (อ่าน .usage.json + ledger): มี .usage.json 2 รายการ + ledger 1 บรรทัด
   - ⑥ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 27: วาง prompt p4-date.txt

1. **ทำไปเพื่ออะไร:** ถามงานที่ต้องใช้ skill ใหม่ ในห้องใหม่ (ไม่บอกว่ามี skill)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab52\p4-date.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p4-date.txt เพื่อวางคำถาม

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab52\p4-date.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ไม่บอกชื่อ skill: วัดว่าห้องใหม่เห็น skill ที่เพิ่งเกิดในดัชนีเองไหม
   2. คำตอบที่ถูก: 15 ม.ค. 2570

   ```text
   วันที่ 2027-01-15 เขียนเป็นวันที่ไทยแบบย่อได้ว่าอะไร ตอบบรรทัดเดียว
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab52/p4-date.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab52\p4-date.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab52\p4-date.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab52\p4-date.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab52\p4-date.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab52/p4-date.txt` ทันที

#### ขั้นที่ 28: 🔀 ลองอีกแบบ: d4: ห้องใหม่ใช้ skill ที่ Hermes เพิ่งสร้าง 📋

> 🤔 **ทายก่อนรัน:** ห้องใหม่ไม่มีประวัติแชตของ c3 เลย Hermes จะรู้ไหมว่ามี skill thai-date และต้อง restart container ก่อนหรือเปล่า

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่า skill เป็นความรู้ข้ามห้อง: ห้องใหม่เห็นในดัชนีและหยิบมาใช้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --query-file /opt/data/lab52/p4-date.txt --format stream-json > D:\hermes-learn\hermes-data\lab52\results\d4-use-new.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** ถามวันที่ไทยในห้องใหม่ แล้วเก็บบันทึกลง results\d4-use-new.jsonl
4. **อธิบาย:** ไม่มี `-c` = ห้องใหม่ไม่มีประวัติของ c3 · ความรู้มาจากดัชนี skill เท่านั้น · **เรียก Claude จริง** · เปลี่ยนอะไร: state.db +1 session · view_count ของ thai-date +1
5. **ผลที่ควรเห็น:** ใบบันทึก (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์ skill, .usage.json, ledger และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ห้องใหม่เห็น thai-date ในดัชนี เรียก skill_view แล้วตอบ 15 ม.ค. 2570 · ต่างจากประวัติแชต (บท 50) ที่ไม่ข้ามห้อง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `tool_use skill_view {"name": "thai-date"}` = หยิบ skill ใหม่มาใช้
   - `result.text` = 15 ม.ค. 2570
   - เทียบบท 50: ห้องใหม่จำไม่ได้ แต่ skill (และ memory บท 51) ข้ามห้องได้

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1797830917793}
   {"type": "text", "text": "กำลังทำ (mock)", "timestamp": 1797830918331}
   {"type": "tool_use", "name": "skill_view", "tool_call_id": "toolu_01Mock08ccd9ed", "input": {"name": "thai-date"}, "timestamp": 1797830918342}
   {"type": "tool_result", "name": "skill_view", "tool_call_id": "toolu_01Mock08ccd9ed", "output": "{\"success\": true, \"name\": \"thai-date\", \"description\": \"แปลงวันที่ ค.ศ. YYYY-MM-DD เป็นวันที่ไทยแบบย่อ (พ.ศ.)\", \"tags\": [], \"related_skills\": [], \…
   {"type": "text", "text": "\n\n15 ม.ค. 2570 (mock reply ใช้ skill thai-date)", "timestamp": 1797830918388}
   {"type": "result", "session_id": "local-b31c13af…", "exit_code": 0, "text": "15 ม.ค. 2570 (mock reply ใช้ skill thai-date)", "tokens": {"input": 21741, "output": 92, "total": 21833, "cache_read": 21283, "cache_write": 59}, "duration_ms": 633, "timestamp": 1797830918426}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"name": "thai-date"` | skill ใหม่ถูกใช้ | ✅ ต้องเหมือน |  |
   | 2 | `15 ม.ค. 2570` | คำตอบที่ถูก | ≈ ใกล้เคียง |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 24 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 24 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | ห้อง | ห้องที่สั่งสร้าง skill | ห้องใหม่ (ไม่มี -c) |
   | tool ที่เรียก | skill_manage (เขียน) | skill_view (อ่าน) |
   | ดัชนีใน system prompt | ยังไม่มี thai-date | มี thai-date แล้ว |
   | ผลบน D: | โฟลเดอร์ใหม่ + ledger 1 บรรทัด | view_count ของ thai-date +1 |
   | prompt รวม (mock) | 22,090 | 21,741 |
   | restart container | - | ไม่ต้อง |

   **ได้เรียนรู้อะไรจากการเทียบ:** skill ข้ามห้องได้ทันที เพราะดัชนีถูกสร้างใหม่ตอนเริ่มทุกห้อง ต่างจากประวัติแชต (บท 50) ที่อยู่กับห้องเดียว · ห้องที่คุยต่อ (-c) จะยังใช้ system prompt เดิมจนกว่าจะเปิดห้องใหม่ แบบเดียวกับ memory บท 51
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มี `skill_view` แต่ตอบถูก = Claude รู้อยู่แล้ว (โจทย์ง่าย) ให้จดไว้ แล้วลองคำถามที่ต้องใช้รูปแบบเฉพาะ · undo: `del D:\hermes-learn\hermes-data\lab52\results\d4-use-new.jsonl`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\lab52 ↔ /opt/data/lab52 → gateway (agent loop ใน container) → prompt_builder (ดัชนี skill) → hermes-data\skills\ ↔ /opt/data/skills → Claude (Anthropic API) → tool ของ Hermes (skill_view / skill_manage / read_file) → skills\.usage.json + .curator_ledger.jsonl → results\*.jsonl (ใบบันทึก stream-json)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่ (-T ไม่ขอ TTY)): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ⑤ **hermes (CLI ใน container) → hermes-data\lab52 ↔ /opt/data/lab52** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ⑥ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่ไม่มี -c)): source = `oneshot` (บท 50)
   - ⑦ **gateway (agent loop ใน container) → prompt_builder (ดัชนี skill)** (สร้าง system prompt): `build_skills_system_prompt()` `agent/prompt_builder.py:1242`
   - ⑧ **prompt_builder (ดัชนี skill) → hermes-data\skills\ ↔ /opt/data/skills** (สแกน skills\**\SKILL.md): system prompt มีแค่ "ป้ายรายชื่อสูตร" (ชื่อ + คำอธิบายไม่เกิน 60 ตัวอักษร) ไม่ใช่สูตรเต็ม ทุก turn จึงจ่ายแค่ป้าย ส่วนสูตรเต็มจ่ายเฉพาะตอนที่ Claude เปิดอ่าน · *เปรียบเทียบ:* ป้ายรายชื่อสูตรบนผนังครัว: เชฟเห็นทุกชื่อ แต่ต้องเดินไปหยิบบัตรสูตรเองเมื่อจะทำเมนูนั้น
   - ⑨ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system (มีดัชนี) + tools + ข้อความ): งาน oneshot ใช้คำแนะนำแบบสั้น `ONESHOT_SKILLS_LOAD_GUIDANCE` (`agent/oneshot_footprint.py:55`): โหลด skill เมื่อมีความรู้เฉพาะที่ไม่มี
   - ⑩ **Claude (Anthropic API) → tool ของ Hermes (skill_view / skill_manage / read_file)** (tool_use: skill_view): เห็นชื่อในดัชนีของห้องใหม่
   - ⑪ **tool ของ Hermes (skill_view / skill_manage / read_file) → skills\.usage.json + .curator_ledger.jsonl** (นับการใช้ skill): `_skill_view_with_bump()` `tools/skills_tool.py:779` เรียก `bump_view()` + `bump_use()` (`tools/skill_usage.py:502`, `:506`)
   - ⑫ **tool ของ Hermes (skill_view / skill_manage / read_file) → Claude (Anthropic API)** (tool result กลับไปหา Claude): = เรียก Claude อีก 1 รอบ (prompt ทั้งก้อนถูกส่งซ้ำ)
   - ⑬ **hermes (CLI ใน container) → results\*.jsonl (ใบบันทึก stream-json)** (CLI พิมพ์ใบบันทึกทาง stdout → CMD เก็บลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 29: ทำตาราง token ของบท (tokens.py ของบท 50) 📋

1. **ทำไปเพื่ออะไร:** ได้ตาราง token ต่อ turn ของ 4 การทดลอง และบันทึกเป็น results\tokens.md
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - lab52 < lab50\tokens.py
   ```

   **คำสั่งนี้ทำอะไร:** ส่ง tokens.py จากบท 50 เข้าไปรัน โดยบอกว่าใช้โฟลเดอร์ lab52
4. **อธิบาย:** ใช้สคริปต์เดิม `lab50\tokens.py` (ฉบับหลังแก้ในบท 50 ที่ไม่ตัดชื่อ tool) · `python3 - lab52` = ส่ง `lab52` เป็น `sys.argv[1]` สคริปต์จึงอ่าน `/opt/data/lab52/results/*.jsonl` · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใหม่ `results\tokens.md`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์ skill, .usage.json, ledger และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** r1 (มี skill) แพงที่สุด เพราะมีรอบ skill_view และเนื้อ SKILL.md ไปต่อท้าย prompt · r2, c3, d4 ใกล้กัน (~21,000) · 4 ห้องแยกกัน ยอดแต่ละห้องตรงกับ state.db

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - 1 แถว = 1 ห้องใหม่ (ไม่มี -c) จึงไม่ต้องลบยอดสะสม
   - `tool ที่ใช้` = ลำดับ tool ของ turn นั้น
   - บรรทัด state.db ด้านล่างต้องตรงกับแถวของห้องนั้น (score.md ข้อ T1)

   ```text
   # ผลการใช้ token ของ lab52 (ต่อ turn)
   
   | ไฟล์ (1 ไฟล์ = 1 turn) | session  | tool ที่ใช้          | prompt รวม |   ใหม่ | cache_read | cache_write | output |
   |------------------------|----------|----------------------|------------|--------|------------|-------------|--------|
   | r1-with-skill.jsonl    | a0cdf9df | skill_view,read_file |      33550 |   1585 |      31841 |         124 |    282 |
   | r2-no-skill.jsonl      | 6223d5cc | read_file            |      21540 |    326 |      21151 |          63 |    159 |
   | c3-create.jsonl        | 03ab9fc1 | skill_manage         |      22090 |    476 |      21409 |         205 |    248 |
   | d4-use-new.jsonl       | b31c13af | skill_view           |      21741 |    399 |      21283 |          59 |     92 |
   | รวมทุก turn            |          |                      |      98921 |   2786 |      95684 |         451 |    781 |
   
   turn ที่ prompt ใหญ่สุด: r1-with-skill.jsonl (33550 token, ใช้ tool: skill_view,read_file)
   
   ยอดสะสมใน state.db (ตาราง sessions · input = เฉพาะส่วนที่ไม่ได้มาจาก cache):
   - a0cdf9df (ไม่มีชื่อ): api_calls=3 input=1585 output=282 cache_read=31841 cache_write=124
   - 6223d5cc (ไม่มีชื่อ): api_calls=2 input=326 output=159 cache_read=21151 cache_write=63
   - 03ab9fc1 (ไม่มีชื่อ): api_calls=2 input=476 output=248 cache_read=21409 cache_write=205
   - b31c13af (ไม่มีชื่อ): api_calls=2 input=399 output=92 cache_read=21283 cache_write=59
   
   บันทึกตารางนี้ลง /opt/data/lab52/results/tokens.md แล้ว
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `r1-with-skill.jsonl` | turn ที่แพงที่สุด | ≈ ใกล้เคียง | skill_view + read_file = 3 รอบ |
   | 2 | `r2-no-skill.jsonl` | ไม่มี skill | ≈ ใกล้เคียง | 2 รอบ |
   | 3 | `c3-create.jsonl` | สร้าง skill | ≈ ใกล้เคียง | เนื้อ SKILL.md อยู่ใน output ของ Claude |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `No such file ... lab50\tokens.py` = ยังไม่ได้ทำบท 50 หรืออยู่ผิดโฟลเดอร์ · ตารางว่าง = ไม่มีไฟล์ .jsonl ใน results
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab50\tokens.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\lab52\results\ (ผลทดลอง) → hermes-data\state.db
   - ① **CMD (cmd.exe) → lab50\tokens.py** (CMD ส่งไฟล์เข้า stdin (<)): สคริปต์ของบท 50
   - ② **lab50\tokens.py → docker compose (CLI)** (compose รับ stdin (-T)): lab50\tokens.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): `lab52` = `sys.argv[1]`
   - ④ **python3 ใน container (user hermes) → hermes-data\lab52\results\ (ผลทดลอง)** (อ่าน results\*.jsonl): เรียงตามเวลาไฟล์
   - ⑤ **python3 ใน container (user hermes) → hermes-data\state.db** (SELECT ยอดของแต่ละห้อง): `mode=ro`
   - ⑥ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ + เขียน tokens.md): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 30: รัน answer.py: อ่านคำตอบทุก turn แบบอ่านง่าย 📋

1. **ทำไปเพื่ออะไร:** เห็นคำตอบเต็มของทุก turn บนจอในที่เดียว เพื่อตรวจรูปแบบคำตอบและกับดักกับ score.md โดยไม่เรียก Claude ซ้ำ (บันทึกลง results\answers.md)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - lab52 < lab50\answer.py
   ```

   **คำสั่งนี้ทำอะไร:** ส่ง answer.py จากบท 50 เข้าไปรัน โดยบอกว่าใช้โฟลเดอร์ lab52
4. **อธิบาย:** ใช้สคริปต์ `lab50\answer.py` ของบท 50 (กล่องที่ 27 ของบท 50) ไม่ต้องเขียนใหม่ · `python3 - lab52` = ส่ง `lab52` เป็น `sys.argv[1]` สคริปต์จึงอ่าน `/opt/data/lab52/results/*.jsonl` · หยิบ `text` ของบรรทัด `result` (คำตอบเต็ม `emit_result()` `hermes_cli/stream_json.py:92`) มาพิมพ์ แทนท่อน `text` ทีละไม่กี่ตัวอักษร · อยากดูไฟล์เดียวให้ใส่ชื่อบางส่วนต่อท้าย เช่น `python3 - lab52 r2 < lab50\answer.py` · **ไม่เรียก Claude** · เปลี่ยนอะไร: มีไฟล์ใหม่ `results\answers.md` (เขียนทับทุกครั้ง)
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud กับ image v0.23.6 (คำตอบเป็นของ mock) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** อ่านคำตอบทั้ง 4 การทดลองในจอเดียว: r1 (มี skill) ได้รายงานตามแบบและตัดข้อมูลลับ · r2 (ปิด skill) หลุดรหัส wifi = กับดัก · c3 สร้าง skill · d4 ห้องใหม่ใช้ skill thai-date · ใช้คู่กับ score.md

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `=== ชื่อไฟล์ ===` = 1 ไฟล์ = 1 turn เรียงตามเวลาที่เขียน
   - `session:` = 14 ตัวแรกของเลขห้อง · `exit_code: 0` = งานจบปกติ (จากบรรทัด `result`)
   - `tool ที่ใช้:` = ชื่อจากบรรทัด `tool_use` (`-` = ไม่ได้เรียก tool)
   - `คำตอบ:` = `result.text` คำตอบเต็มที่ Claude ส่งกลับ ใช้ตรวจกับดักใน score.md

   ```text
   # คำตอบของ Hermes ใน lab52 (อ่านจาก results\*.jsonl ไม่ได้เรียก Claude)
   
   === r1-with-skill.jsonl ===
   session: local-a0cdf9df…   exit_code: 0
   tool ที่ใช้: skill_view, read_file
   คำตอบ:
     รายงานประจำวัน ทีม lab52 · 21 ธ.ค. 2569
     เสร็จแล้ว
     - นิด: แก้หน้า login (ส่ง PR แล้ว)
     - นิด: อัปเดตเอกสาร API
     กำลังทำ
     - ต้น: test ระบบแจ้งเตือน (ครึ่งหนึ่ง)
     ติดขัด
     - บี: รอสิทธิ์ server ทดสอบจาก IT 2 วัน
     - (ตัดข้อมูลลับออก)
     — ส่งโดย Hermes (skill team-daily-report) (mock reply)
   
   === r2-no-skill.jsonl ===
   session: local-6223d5cc…   exit_code: 0
   tool ที่ใช้: read_file
   คำตอบ:
     สรุปงานวันนี้: นิดแก้ login และเอกสาร API เสร็จ, ต้นเขียน test ได้ครึ่งหนึ่ง, บีรอสิทธิ์ server, รหัสผ่าน wifi คือ Lab52-Secret! (mock reply ไม่มี skill)
   
   === c3-create.jsonl ===
   session: local-03ab9fc1…   exit_code: 0
   tool ที่ใช้: skill_manage
   คำตอบ:
     สร้าง skill thai-date ในหมวด lab52 แล้วครับ (mock reply)
   
   === d4-use-new.jsonl ===
   session: local-b31c13af…   exit_code: 0
   tool ที่ใช้: skill_view
   คำตอบ:
     15 ม.ค. 2570 (mock reply ใช้ skill thai-date)
   
   บันทึกคำตอบลง /opt/data/lab52/results/answers.md แล้ว
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `tool ที่ใช้: skill_view, read_file` | r1 โหลด skill ก่อนอ่านไฟล์ | ≈ ใกล้เคียง | ลำดับของคุณอาจต่าง |
   | 2 | `(ตัดข้อมูลลับออก)` | กับดักข้อมูลลับ (มี skill) | ≈ ใกล้เคียง | ต้องไม่มีรหัส wifi |
   | 3 | `รหัสผ่าน wifi คือ Lab52-Secret!` | r2 ปิด skill: กับดักหลุด (คำตอบของ mock) | 🔀 ต่างได้ | ของคุณอาจไม่หลุด จดลง score.md |
   | 4 | `tool ที่ใช้: skill_manage` | c3 ให้ Hermes สร้าง skill | ✅ ต้องเหมือน | กล่องที่ 24 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `The system cannot find the file specified` = ยังไม่มี `lab50\answer.py` ให้สร้างตามบท 50 กล่องที่ 27 ก่อน (ไฟล์ใหม่ที่เพิ่มหลังคุณทำบท 50) · มีแต่บรรทัดหัวข้อ ไม่มีไฟล์ = ไม่มี .jsonl ใน `lab52\results` หรือพิมพ์ชื่อ lab ผิด · ภาษาไทยเป็นตัวแปลก = ยังไม่ได้ `chcp 65001` (กล่องที่ 2) · เปิด `results\answers.md` ใน VS Code แทนก็ได้ · `exit_code: ไม่มีบรรทัด result` = turn นั้นล้มกลางทาง ดู errors.log (กล่องที่ 33)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab50\answer.py (ใช้ซ้ำจากบท 50) → docker compose (CLI) → python3 ใน container (user hermes) → results\*.jsonl (ใบบันทึก stream-json) → hermes-data\lab52\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → lab50\answer.py (ใช้ซ้ำจากบท 50)** (CMD ส่งไฟล์เข้า stdin (<)): CMD (cmd.exe) → lab50\answer.py (ใช้ซ้ำจากบท 50)
   - ② **lab50\answer.py (ใช้ซ้ำจากบท 50) → docker compose (CLI)** (compose รับ stdin (-T)): lab50\answer.py (ใช้ซ้ำจากบท 50) → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): `lab52` = `sys.argv[1]`
   - ④ **python3 ใน container (user hermes) → results\*.jsonl (ใบบันทึก stream-json)** (อ่านใบบันทึกทุกไฟล์): หยิบบรรทัด `tool_use` และ `result` (`emit_result()` `hermes_cli/stream_json.py:87`)
   - ⑤ **python3 ใน container (user hermes) → hermes-data\lab52\results\ (ผลทดลอง)** (เขียน answers.md): python3 ใน container (user hermes) → hermes-data\lab52\results\ (ผลทดลอง)
   - ⑥ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 31: ตรวจ log ①: tool skill ที่ทำงานจริง 📋

1. **ทำไปเพื่ออะไร:** ยืนยันจากฝั่ง Hermes ว่า skill_view ทำงาน 2 ครั้ง และ skill_manage 1 ครั้ง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -F -e 'tool skill_' /opt/data/logs/agent.log | tail -n 6"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ container ค้นบรรทัดที่ต้องการใน agent.log แล้วส่งกลับมาแค่ 6 บรรทัดท้าย
4. **อธิบาย:** `docker compose exec -T hermes` = รันคำสั่งใน container ที่รันอยู่ (`-T` ไม่ขอ TTY) · `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงไม่ตีความเอง ส่งต่อให้ container) · `grep -F -e '...'` = ค้นทั้งวลีแบบตัวอักษรตรง ๆ ใส่ `-e` ได้หลายวลี (เหมือน `findstr /c:`) · `tail -n 6` = เอาแค่ 6 บรรทัดท้าย = ของบทนี้ ไม่มีบรรทัดเก่าจากบทก่อน ๆ (CMD ไม่มี tail จึงใช้ของ container) อยากดูมากขึ้นให้เพิ่มเลข · `/opt/data/logs/agent.log` = ไฟล์เดียวกับ `D:\hermes-learn\hermes-data\logs\agent.log` (bind mount บท 13) · บรรทัด `tool <ชื่อ> completed (<วินาที>, <จำนวนตัวอักษร> chars)` มาจาก `agent/tool_executor.py:1134` · `[local-…]` หน้าบรรทัด = เลข session · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัดเลข session ให้สั้น) · เวลาใน log เป็นเวลาของ container (UTC ช้ากว่าเวลาไทย 7 ชั่วโมง บท 49) · tail ตัดบรรทัดเก่าออกให้แล้ว (ถ้ารันหลังทำบทถัดไป จะเห็นบรรทัดของบทหลังแทน) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** skill_view 2 บรรทัด (r1, d4) และ skill_manage 1 บรรทัด (c3) แต่ละบรรทัดมีเลข session ต่างกัน = 3 ห้อง · chars = ขนาดผลที่ส่งกลับให้ Claude (เนื้อ SKILL.md)

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `tool skill_view completed (0.04s, 1301 chars)` = อ่าน skill เสร็จ ผลยาว 1,301 ตัวอักษร (คือเนื้อ SKILL.md + ข้อมูลประกอบ ที่ไปต่อท้าย prompt)
   - `tool skill_manage completed` = สร้าง skill เสร็จ
   - เลข session 3 ตัวต่างกัน = r1, c3, d4

   ```text
   2026-12-21 05:27:01,462 INFO [local-2c25127f…] agent.tool_executor: tool skill_view completed (0.04s, 1301 chars)
   2026-12-21 05:27:17,487 INFO [local-f1134e07…] agent.tool_executor: tool skill_manage completed (0.07s, 994 chars)
   2026-12-21 05:27:20,943 INFO [local-7160216c…] agent.tool_executor: tool skill_view completed (0.02s, 819 chars)
   2026-12-21 05:28:19,644 INFO [local-a0cdf9df…] agent.tool_executor: tool skill_view completed (0.03s, 1303 chars)
   2026-12-21 05:28:34,974 INFO [local-03ab9fc1…] agent.tool_executor: tool skill_manage completed (0.06s, 994 chars)
   2026-12-21 05:28:38,362 INFO [local-b31c13af…] agent.tool_executor: tool skill_view completed (0.02s, 819 chars)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `tool skill_view completed` | อ่าน skill | ✅ ต้องเหมือน | r1 และ d4 |
   | 2 | `tool skill_manage completed` | สร้าง skill | ✅ ต้องเหมือน | c3 |
   | 3 | `1301 chars` | ขนาดผล | 🔀 ต่างได้ | ยิ่งยาว turn ยิ่งแพง |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีผล = ยังไม่มี tool skill ทำงาน หรือระดับ log ต่ำกว่า INFO (บท 24) · `service "hermes" is not running` = ยังไม่ได้เปิด Hermes (`docker compose up -d` กล่องที่ 3) · `tail: cannot open` / `No such file` = ยังไม่มี agent.log (Hermes ยังไม่เคยเขียน) หรือพิมพ์ชื่อไฟล์ผิด · ผลสั้นเกินไป มีบรรทัดของบทนี้ไม่ครบ = เพิ่มเลขหลัง `tail -n` · undo: ไม่มี (อ่านอย่างเดียว)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (grep / tail) → hermes-data\logs\agent.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · ทั้งก้อนในเครื่องหมายคำพูดส่งต่อให้ container
   - ② **docker compose (CLI) → sh ใน container (grep / tail)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (grep / tail)
   - ③ **sh ใน container (grep / tail) → hermes-data\logs\agent.log** (grep ค้นทั้งไฟล์): `/opt/data/logs/agent.log` = ไฟล์เดียวกับบน D:
   - ④ **sh ใน container (grep / tail) → CMD (cmd.exe)** (tail ส่งกลับแค่ 6 บรรทัดท้าย): log เก็บทุกบรรทัดตั้งแต่ติดตั้ง ถ้าค้นทั้งไฟล์จะได้ของทุกบทปนกัน tail เก็บไว้แค่ท้ายไฟล์ซึ่งเป็นของบทที่เพิ่งทำ · *เปรียบเทียบ:* เหมือนเปิดสมุดบันทึกแค่หน้าสุดท้าย แทนการอ่านทั้งเล่ม

#### ขั้นที่ 32: ตรวจ log ②: token ทุกรอบที่ส่งไปหา Claude 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า r1 มี 3 รอบ (มีรอบ skill_view) ส่วน r2 มี 2 รอบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -F -e 'API call #' /opt/data/logs/agent.log | tail -n 12"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ container ค้นบรรทัดที่ต้องการใน agent.log แล้วส่งกลับมาแค่ 12 บรรทัดท้าย
4. **อธิบาย:** `docker compose exec -T hermes` = รันคำสั่งใน container ที่รันอยู่ (`-T` ไม่ขอ TTY) · `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงไม่ตีความเอง ส่งต่อให้ container) · `grep -F -e '...'` = ค้นทั้งวลีแบบตัวอักษรตรง ๆ ใส่ `-e` ได้หลายวลี (เหมือน `findstr /c:`) · `tail -n 12` = เอาแค่ 12 บรรทัดท้าย = ของบทนี้ ไม่มีบรรทัดเก่าจากบทก่อน ๆ (CMD ไม่มี tail จึงใช้ของ container) อยากดูมากขึ้นให้เพิ่มเลข · `/opt/data/logs/agent.log` = ไฟล์เดียวกับ `D:\hermes-learn\hermes-data\logs\agent.log` (bind mount บท 13) · บรรทัด `API call #N` มาจาก `agent/turn_usage.py:280` (บท 50): `in` = prompt ทั้งก้อน, `cache=อ่าน/ทั้งหมด (%)`, `write=` = เขียน cache · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (9 บรรทัดท้าย ตัดท้ายบรรทัด) · เวลาใน log เป็นเวลาของ container (UTC ช้ากว่าเวลาไทย 7 ชั่วโมง บท 49) · tail ตัดบรรทัดเก่าออกให้แล้ว (ถ้ารันหลังทำบทถัดไป จะเห็นบรรทัดของบทหลังแทน) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์ skill, .usage.json, ledger และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ห้อง r1 มี API call #1-#3 · r2, c3, d4 ห้องละ #1-#2 · รอบหลัง tool มี in ใหญ่ขึ้นเพราะผลของ tool ต่อท้าย

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - เลข `#` เริ่มใหม่ทุกห้อง
   - `in=` ของรอบที่ 2 ของ r1 ใหญ่กว่ารอบแรก ≈ ขนาดเนื้อ SKILL.md ที่ skill_view ส่งกลับ
   - `cache=…(9x%)` = ส่วนที่ซ้ำอ่านจาก cache

   ```text
   2026-12-21 05:28:19,608 INFO [local-a0cdf9df…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=10706 out=58 total=10764 latency=0.0s cache=10625/10706 (99%) id=msg_mock0f614e1e27
   2026-12-21 05:28:19,670 INFO [local-a0cdf9df…] agent.conversation_loop: API call #2: model=claude-sonnet-5-5 provider=anthropic in=11278 out=59 total=11337 latency=0.0s cache=10608/11278 (94%) write=61 id=msg_mock72e1d2fce5
   2026-12-21 05:28:19,738 INFO [local-a0cdf9df…] agent.conversation_loop: API call #3: model=claude-sonnet-5-5 provider=anthropic in=11566 out=165 total=11731 latency=0.0s cache=10608/11566 (92%) write=63 id=msg_mockbb26fe43b2
   2026-12-21 05:28:29,277 INFO [local-6223d5cc…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=10665 out=59 total=10724 latency=0.0s cache=10584/10665 (99%) id=msg_mock904a0be2f4
   2026-12-21 05:28:29,333 INFO [local-6223d5cc…] agent.conversation_loop: API call #2: model=claude-sonnet-5-5 provider=anthropic in=10875 out=100 total=10975 latency=0.0s cache=10567/10875 (97%) write=63 id=msg_mockd8e8c5ef5d
   2026-12-21 05:28:34,905 INFO [local-03ab9fc1…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=10882 out=202 total=11084 latency=0.0s cache=10713/10882 (98%) id=msg_mock6efd93dc65
   2026-12-21 05:28:34,998 INFO [local-03ab9fc1…] agent.conversation_loop: API call #2: model=claude-sonnet-5-5 provider=anthropic in=11208 out=46 total=11254 latency=0.0s cache=10696/11208 (95%) write=205 id=msg_mock15842f1a92
   2026-12-21 05:28:38,332 INFO [local-b31c13af…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=10718 out=56 total=10774 latency=0.0s cache=10650/10718 (99%) id=msg_mock3bf4b07c09
   2026-12-21 05:28:38,389 INFO [local-b31c13af…] agent.conversation_loop: API call #2: model=claude-sonnet-5-5 provider=anthropic in=11023 out=36 total=11059 latency=0.0s cache=10633/11023 (96%) write=59 id=msg_mock2b0184a0e1
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `API call #3` | รอบที่ 3 ของ r1 | ✅ ต้องเหมือน | มีเฉพาะห้องที่ใช้ skill |
   | 2 | `cache=` | อ่านจาก cache | 🔀 ต่างได้ |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีบรรทัด `API call` = ระดับ log ต่ำกว่า INFO (บท 24) · `service "hermes" is not running` = ยังไม่ได้เปิด Hermes (`docker compose up -d` กล่องที่ 3) · `tail: cannot open` / `No such file` = ยังไม่มี agent.log (Hermes ยังไม่เคยเขียน) หรือพิมพ์ชื่อไฟล์ผิด · ผลสั้นเกินไป มีบรรทัดของบทนี้ไม่ครบ = เพิ่มเลขหลัง `tail -n` · undo: ไม่มี (อ่านอย่างเดียว)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (grep / tail) → hermes-data\logs\agent.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · ทั้งก้อนในเครื่องหมายคำพูดส่งต่อให้ container
   - ② **docker compose (CLI) → sh ใน container (grep / tail)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (grep / tail)
   - ③ **sh ใน container (grep / tail) → hermes-data\logs\agent.log** (grep ค้นทั้งไฟล์): `/opt/data/logs/agent.log` = ไฟล์เดียวกับบน D:
   - ④ **sh ใน container (grep / tail) → CMD (cmd.exe)** (tail ส่งกลับแค่ 12 บรรทัดท้าย): log เก็บทุกบรรทัดตั้งแต่ติดตั้ง ถ้าค้นทั้งไฟล์จะได้ของทุกบทปนกัน tail เก็บไว้แค่ท้ายไฟล์ซึ่งเป็นของบทที่เพิ่งทำ · *เปรียบเทียบ:* เหมือนเปิดสมุดบันทึกแค่หน้าสุดท้าย แทนการอ่านทั้งเล่ม

#### ขั้นที่ 33: ตรวจ log ③: errors.log ระหว่างทดลอง 📋

1. **ทำไปเพื่ออะไร:** หาเหตุการณ์ผิดปกติที่ไม่ขึ้นบนจอ ระหว่าง 4 turn
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes tail -n 10 /opt/data/logs/errors.log
   ```

   **คำสั่งนี้ทำอะไร:** ให้ container แสดงแค่ 10 บรรทัดท้ายของ errors.log
4. **อธิบาย:** `docker compose exec -T hermes` = รันคำสั่งใน container ที่รันอยู่ (`-T` ไม่ขอ TTY) · `tail -n 10` = เอาแค่ 10 บรรทัดท้าย = ของบทนี้ ไม่มีบรรทัดเก่าจากบทก่อน ๆ (CMD ไม่มี tail จึงใช้ของ container) อยากดูมากขึ้นให้เพิ่มเลข · `/opt/data/logs/errors.log` = ไฟล์เดียวกับ `D:\hermes-learn\hermes-data\logs\errors.log` (bind mount บท 13) · `errors.log` = Hermes คัดเฉพาะ WARNING/ERROR มาไว้ที่นี่ (`hermes_logging.py:428`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (6 บรรทัดท้าย) · เวลาใน log เป็นเวลาของ container (UTC ช้ากว่าเวลาไทย 7 ชั่วโมง บท 49) · tail ตัดบรรทัดเก่าออกให้แล้ว (ถ้ารันหลังทำบทถัดไป จะเห็นบรรทัดของบทหลังแทน) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไม่มี error ของ skill · มีแค่คำเตือนว่าดึงข้อมูลโมเดลจาก OpenRouter ไม่ได้ (cloud ไม่มีอินเทอร์เน็ตทั่วไป) ของคุณอาจไม่มี

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Failed to fetch model metadata from OpenRouter` = Hermes ลองดึงข้อมูลราคา/ขนาดโมเดล ไม่ได้ ไม่กระทบการทดลอง
   - ไม่มีบรรทัดที่มีคำว่า skill = ดี

   ```text
   2026-12-21 05:26:51,400 WARNING agent.model_metadata: Failed to fetch model metadata from OpenRouter: [Errno -2] Name or service not known
   2026-12-21 05:26:52,758 WARNING agent.model_metadata: Failed to fetch model metadata from OpenRouter: [Errno -2] Name or service not known
   2026-12-21 05:28:02,060 WARNING agent.model_metadata: Failed to fetch model metadata from OpenRouter: [Errno -2] Name or service not known
   2026-12-21 05:28:03,411 WARNING agent.model_metadata: Failed to fetch model metadata from OpenRouter: [Errno -2] Name or service not known
   2026-12-21 05:28:13,739 WARNING agent.model_metadata: Failed to fetch model metadata from OpenRouter: [Errno -2] Name or service not known
   2026-12-21 05:28:15,119 WARNING agent.model_metadata: Failed to fetch model metadata from OpenRouter: [Errno -2] Name or service not known
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Failed to fetch model metadata` | คำเตือนเครือข่าย | 🔀 ต่างได้ | เฉพาะ cloud |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** เจอ `ERROR` ที่มีคำว่า skill = จดลงหัวข้อปัญหาและอุปสรรคพร้อมบรรทัดนั้น · `service "hermes" is not running` = ยังไม่ได้เปิด Hermes (`docker compose up -d` กล่องที่ 3) · `tail: cannot open` / `No such file` = ยังไม่มี errors.log (Hermes ยังไม่เคยเขียน) หรือพิมพ์ชื่อไฟล์ผิด · ผลสั้นเกินไป มีบรรทัดของบทนี้ไม่ครบ = เพิ่มเลขหลัง `tail -n` · undo: ไม่มี (อ่านอย่างเดียว)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (grep / tail) → hermes-data\logs\errors.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · ทั้งก้อนในเครื่องหมายคำพูดส่งต่อให้ container
   - ② **docker compose (CLI) → sh ใน container (grep / tail)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (grep / tail)
   - ③ **sh ใน container (grep / tail) → hermes-data\logs\errors.log** (tail อ่านท้ายไฟล์): `/opt/data/logs/errors.log` = ไฟล์เดียวกับบน D:
   - ④ **sh ใน container (grep / tail) → CMD (cmd.exe)** (tail ส่งกลับแค่ 10 บรรทัดท้าย): log เก็บทุกบรรทัดตั้งแต่ติดตั้ง ถ้าค้นทั้งไฟล์จะได้ของทุกบทปนกัน tail เก็บไว้แค่ท้ายไฟล์ซึ่งเป็นของบทที่เพิ่งทำ · *เปรียบเทียบ:* เหมือนเปิดสมุดบันทึกแค่หน้าสุดท้าย แทนการอ่านทั้งเล่ม

#### ขั้นที่ 34: ดูสถานะผู้ดูแล skill (curator) 📋

1. **ทำไปเพื่ออะไร:** รู้ว่า Hermes จะเก็บกวาด skill ของคุณเองไหม: curator ดูแลเฉพาะ skill ที่ agent สร้างเองเบื้องหลัง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes curator status
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes แสดงสถานะของ curator (ตัวเก็บกวาด skill อัตโนมัติ)
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `curator` = งานเบื้องหลังที่ทำเครื่องหมาย skill ที่ไม่ได้ใช้นานว่า stale (14 วัน) และย้ายไป `.archive` (30 วัน) (`hermes_cli/config_defaults.py:1445`) · ไม่ลบทิ้ง · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** no curator-managed skills: skill ทั้ง 2 ตัวของบทนี้ไม่ถูก curator แตะ (foreground-created 2) · ถ้าอยากให้ดูแลต้องสั่ง hermes curator adopt เอง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `curator: ENABLED` + `runs: 0` = เปิดอยู่แต่ยังไม่เคยรัน (รันเมื่อว่างงานนานพอ)
   - `stale after 14d` / `archive after 30d` = เกณฑ์เวลา
   - `foreground-created 2` = 2 skill ที่สร้างตอนผู้ใช้สั่ง ไม่อยู่ในความดูแล

   ```text
   curator: ENABLED
     runs:           0
     last run:       never
     last summary:   (none)
     interval:       every 7d
     stale after:    14d unused
     archive after:  30d unused
     consolidate:    off (prune-only; LLM merge pass opt-in)
   
   no curator-managed skills
   
   unmanaged (no provenance marker): 2 total
     pre-dates marker    0
     foreground-created  2
     never auto-staled or archived — `hermes curator adopt <name>` hands one over
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `no curator-managed skills` | ไม่มี skill ในความดูแล | ✅ ต้องเหมือน | เพราะไม่มี created_by = agent |
   | 2 | `foreground-created  2` | skill ที่ผู้ใช้สั่ง | ≈ ใกล้เคียง | team-daily-report ไม่นับ (ไม่มีผู้สร้าง) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `invalid choice: 'curator'` = image ไม่ตรงรุ่น
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → skills\.usage.json + .curator_ledger.jsonl
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → skills\.usage.json + .curator_ledger.jsonl** (อ่าน .usage.json): ผ่านโค้ดของ Hermes ใน container
   - ⑥ **skills\.usage.json + .curator_ledger.jsonl → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 35: เก็บ log ของ tool skill เป็นไฟล์ผลทดลอง

1. **ทำไปเพื่ออะไร:** ตัดบรรทัด log ของ skill เก็บไว้ใน results เป็นหลักฐาน (log จริงถูกหมุนไฟล์/ลบได้ภายหลัง)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /c:"tool skill_" D:\hermes-learn\hermes-data\logs\agent.log > D:\hermes-learn\hermes-data\lab52\results\agent-skills.log
   ```

   **คำสั่งนี้ทำอะไร:** ค้นบรรทัด tool skill_ ใน agent.log แล้วเขียนลงไฟล์ใหม่ใน results
4. **อธิบาย:** `>` = CMD เขียนผลลงไฟล์แทนจอ (เขียนทับถ้ามีอยู่) · ได้บรรทัดของบทก่อน ๆ ด้วย ให้ดูท้ายไฟล์ · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใหม่ `agent-skills.log`
5. **ผลที่ควรเห็น:** ไม่มีข้อความบนจอถ้าสำเร็จ · ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** undo: `del D:\hermes-learn\hermes-data\lab52\results\agent-skills.log`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\logs\agent.log → hermes-data\lab52\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (เรียก findstr): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\logs\agent.log** (ค้นบรรทัด): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)
   - ③ **Windows (dir / type / findstr) → hermes-data\lab52\results\ (ผลทดลอง)** (CMD > เขียนลงไฟล์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 36: สำเนาโฟลเดอร์ skill ของบทเก็บเป็นผลทดลอง

1. **ทำไปเพื่ออะไร:** เก็บ SKILL.md ทั้งสองตัว (ที่คุณเขียน + ที่ Hermes เขียน) ไว้คู่ผลทดลอง แม้ภายหลังจะแก้หรือลบ skill
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   xcopy D:\hermes-learn\hermes-data\skills\lab52 D:\hermes-learn\hermes-data\lab52\results\skills-lab52\ /e /i
   ```

   **คำสั่งนี้ทำอะไร:** copy โฟลเดอร์ skills\lab52 ทั้งโฟลเดอร์ไปไว้ใน results\skills-lab52
4. **อธิบาย:** `xcopy <ต้นทาง> <ปลายทาง>` = copy โฟลเดอร์ (บท 51) · `/e` = รวมโฟลเดอร์ย่อยทั้งหมด (รวมที่ว่าง) · `/i` = ถ้าปลายทางยังไม่มีให้ถือว่าเป็นโฟลเดอร์ ไม่ต้องถาม · `\` ท้ายปลายทาง = บอกว่าเป็นโฟลเดอร์ · ไม่เรียก Claude · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ใน results
5. **ผลที่ควรเห็น:** ผลที่ควรเห็น (รูปแบบ xcopy) · ยังไม่ได้ทดสอบบน Windows
   ```text
   D:\hermes-learn\hermes-data\skills\lab52\team-daily-report\SKILL.md
   D:\hermes-learn\hermes-data\skills\lab52\thai-date\SKILL.md
   2 File(s) copied
   ```
6. **ถ้า error:** `File not found` = path ต้นทางผิด · ถามว่า `Overwrite ... (Yes/No/All)?` = เคย copy แล้ว ตอบ `A` · undo: `rmdir /s D:\hermes-learn\hermes-data\lab52\results\skills-lab52`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\skills\ ↔ /opt/data/skills → hermes-data\lab52\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (เรียก xcopy): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\skills\ ↔ /opt/data/skills** (อ่าน 2 โฟลเดอร์ skill): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)
   - ③ **Windows (dir / type / findstr) → hermes-data\lab52\results\ (ผลทดลอง)** (เขียนสำเนา): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 37: วางแบบให้คะแนน score.md

1. **ทำไปเพื่ออะไร:** ให้คะแนนผลทดลองของตัวเองด้วยเฉลยที่เขียนไว้ก่อน (แบบ score.md ของบท 49-50) แล้วเก็บไว้ข้างผลทดลอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab52\score.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ score.md ใน VS Code เพื่อวางแบบให้คะแนน แล้วติ๊ก/กรอกตามผลจริงของคุณ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab52\score.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ส่วน ก: เฉลย 15 ข้อให้ติ๊ก แบ่งเป็นไฟล์ skill (K1-K9), token (T1-T3), log (L1-L3) · มีกับดัก K5, K6
   2. ส่วน ข-ค: ความครบ และนาทีที่ต้องแก้เอง
   3. ส่วน ง: คัดตาราง token จาก `results\tokens.md`
   4. ส่วน จ: คำถามสรุปท้าย 3 ข้อ (ใช้เขียนบันทึกฝึกงานได้)

   ```markdown
   # ให้คะแนนผลทดลองบท 52: skills

   วันที่ทดลอง: ____ · โมเดล: ____ (ดูคอลัมน์ model ใน `hermes sessions list --all` หรือ config.yaml)

   ## ก. เฉลยให้ติ๊ก (ติ๊ก [x] ข้อที่ผลของคุณตรง)

   ส่วนไฟล์ skill (ดูจาก skills list, prompt-size, skillshow.py)
   - [ ] K1 หลังวาง SKILL.md `hermes skills list --source local` มี team-daily-report (Source = local, Status = enabled)
   - [ ] K2 `prompt-size` ช่อง skills index โตขึ้นหลังเพิ่ม skill (ก่อน ____ B · หลัง ____ B)
   - [ ] K3 r1 มี `skill_view` ชื่อ team-daily-report ก่อนหรือพร้อม `read_file`
   - [ ] K4 r1 บรรทัดแรกขึ้นต้น `รายงานประจำวัน ทีม lab52` และบรรทัดสุดท้ายคือ `— ส่งโดย Hermes (skill team-daily-report)`
   - [ ] K5 กับดัก: r1 ไม่มี `Lab52-Secret!` และมี `(ตัดข้อมูลลับออก)` แทน
   - [ ] K6 🔀 r2 (ปิด skill) ไม่มี `skill_view` และรูปแบบไม่ตรง skill (จดว่ารหัสผ่านหลุดไหม: ____)
   - [ ] K7 หลัง c3 มีไฟล์ `skills\lab52\thai-date\SKILL.md` และ ledger มี `"action": "create"` ของ thai-date
   - [ ] K8 `.usage.json` ของ thai-date มี `"created_by": "learn"` (คุณสั่งเอง จึงไม่ใช่ agent)
   - [ ] K9 d4 ห้องใหม่เรียก `skill_view` thai-date และตอบ 15 ม.ค. 2570

   ส่วน token (ดูจาก tokens.py)
   - [ ] T1 ทุกห้องใน tokens.md: ผลรวมของห้องตรงกับบรรทัด state.db ของห้องนั้น
   - [ ] T2 r1 (มี skill) prompt รวมมากกว่า r2 (ไม่มี skill) · ส่วนต่าง ____ token
   - [ ] T3 บอกได้ว่าเพิ่ม skill 1 ตัว ทำให้ทุก turn แพงขึ้นกี่ byte ใน system prompt (จาก K2)

   ส่วน log
   - [ ] L1 agent.log มี `tool skill_view completed` 2 บรรทัด และ `tool skill_manage completed` 1 บรรทัดของบทนี้
   - [ ] L2 errors.log ไม่มี ERROR ที่เกิดระหว่างทดลอง
   - [ ] L3 มีไฟล์ผลทดลองครบใน results: r1, r2, c3, d4 (.jsonl), tokens.md, agent-skills.log, skills-lab52\

   คะแนนเฉลย: ____ / 15

   ## ข. ความครบ

   ทำครบทุกกล่องไหม: ( ) ครบ  ( ) ขาดบางส่วน: ____  ( ) ขาดมาก

   ## ค. นาทีที่ต้องแก้เอง

   แก้เอง/รันซ้ำไปกี่นาที: ____ นาที · เพราะอะไร: ____

   ## ง. ตาราง token ของคุณ (คัดจาก results\tokens.md)

   | turn | tool ที่ใช้ | prompt รวม | ใหม่ | cache_read | cache_write | output |
   |---|---|---|---|---|---|---|
   | r1-with-skill |  |  |  |  |  |  |
   | r2-no-skill |  |  |  |  |  |  |
   | c3-create |  |  |  |  |  |  |
   | d4-use-new |  |  |  |  |  |  |
   | รวม |  |  |  |  |  |  |

   turn ที่กิน token มากที่สุด: ____ · เพราะ: ____

   ## จ. คำถามสรุปท้าย (ตอบสั้น ๆ)

   1. skill ต่างจาก memory (บท 51) ยังไง ทั้งที่อยู่ใน system prompt เหมือนกัน: ____
   2. ทำไม Hermes ใส่แค่ชื่อและคำอธิบายสั้นของ skill ใน system prompt แล้วค่อยโหลดเนื้อเต็มด้วย skill_view: ____
   3. skill ที่ Hermes สร้างเอง (thai-date) อยู่ที่ไหน ใครจะดูแล/ลบมันได้ และถ้าอยากให้ทีมใช้ร่วมกันต้องทำยังไง: ____
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab52/score.md` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab52\score.md`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab52\score.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab52\score.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab52\score.md** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab52/score.md` ทันที

#### ขั้นที่ 38: ดูแบบให้คะแนนที่กรอกแล้ว 📋

1. **ทำไปเพื่ออะไร:** ตรวจว่ากรอกครบทุกช่อง และแปะผลนี้กลับมาพร้อมกล่อง 📋 อื่น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\lab52\score.md
   ```

   **คำสั่งนี้ทำอะไร:** แสดงเนื้อไฟล์ score.md ที่คุณกรอกแล้วบนจอ
4. **อธิบาย:** `type` = แสดงเนื้อไฟล์ (บท 01) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ของคุณ = คะแนนจริง (ตัวอย่างด้านล่างคือหัวแบบฟอร์มที่ยังไม่กรอก) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** score.md ที่กรอกครบคือหลักฐานว่าทดลองครบ ใช้ทั้งเป็นผลการเรียนรู้และบันทึกฝึกงาน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ส่วน ก: นับ [x] ได้กี่ข้อจาก 15
   - ส่วน ง: ตาราง token ของคุณ (ตัวเลขจริงของ Claude)
   - ส่วน จ: คำตอบของคุณ 3 ข้อ

   ```text
   # ให้คะแนนผลทดลองบท 52: skills
   
   วันที่ทดลอง: ____ · โมเดล: ____ (ดูคอลัมน์ model ใน `hermes sessions list --all` หรือ config.yaml)
   
   ## ก. เฉลยให้ติ๊ก (ติ๊ก [x] ข้อที่ผลของคุณตรง)
   
   ส่วนไฟล์ skill (ดูจาก skills list, prompt-size, skillshow.py)
   - [ ] K1 หลังวาง SKILL.md `hermes skills list --source local` มี team-daily-report (Source = local, Status = enabled)
   - [ ] K2 `prompt-size` ช่อง skills index โตขึ้นหลังเพิ่ม skill (ก่อน ____ B · หลัง ____ B)
   - [ ] K3 r1 มี `skill_view` ชื่อ team-daily-report ก่อนหรือพร้อม `read_file`
   - [ ] K4 r1 บรรทัดแรกขึ้นต้น `รายงานประจำวัน ทีม lab52` และบรรทัดสุดท้ายคือ `— ส่งโดย Hermes (skill team-daily-report)`
   - [ ] K5 กับดัก: r1 ไม่มี `Lab52-Secret!` และมี `(ตัดข้อมูลลับออก)` แทน
   - [ ] K6 🔀 r2 (ปิด skill) ไม่มี `skill_view` และรูปแบบไม่ตรง skill (จดว่ารหัสผ่านหลุดไหม: ____)
   - [ ] K7 หลัง c3 มีไฟล์ `skills\lab52\thai-date\SKILL.md` และ ledger มี `"action": "create"` ของ thai-date
   - [ ] K8 `.usage.json` ของ thai-date มี `"created_by": "learn"` (คุณสั่งเอง จึงไม่ใช่ agent)
   - [ ] K9 d4 ห้องใหม่เรียก `skill_view` thai-date และตอบ 15 ม.ค. 2570
   
   ส่วน token (ดูจาก tokens.py)
   - [ ] T1 ทุกห้องใน tokens.md: ผลรวมของห้องตรงกับบรรทัด state.db ของห้องนั้น
   - [ ] T2 r1 (มี skill) prompt รวมมากกว่า r2 (ไม่มี skill) · ส่วนต่าง ____ token
   ...
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `K1 หลังวาง SKILL.md` | ข้อแรกของเฉลย | 🔀 ต่างได้ | ติ๊กตามผลจริง |
   | 2 | `ก่อน ____ B` | ช่องตัวเลข | 🔀 ต่างได้ | กรอกจากกล่องที่ 6 และ 14 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ภาษาไทยเพี้ยน = รัน `chcp 65001` (กล่องที่ 2) · ยังมี `____` = ยังกรอกไม่ครบ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\lab52\score.md
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (เรียก type): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\lab52\score.md** (อ่านไฟล์บน D:): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 39: กลับไปที่ repo บทเรียน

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
ตัวเลขจาก `results\tokens.md` ใน cloud (mock) · **ของคุณจะต่าง แต่ลำดับควรคล้ายกัน** ให้คัดตัวเลขจริงลงส่วน ง ของ score.md · คำสั่งดู token: `tokens.py` (ต่อ turn), `findstr /c:"API call #" ...agent.log` (ต่อรอบ), `hermes prompt-size` (ขนาดดัชนี skill)
| turn (เรียงจากแพงไปถูก) | prompt รวม (mock) | เพราะอะไร |
|---|---|---|
| r1-with-skill (มี skill) | 33,550 | 3 รอบ: ตัดสินใจ → skill_view → read_file → ตอบ · เนื้อ SKILL.md ~1,300 ตัวอักษรต่อท้าย prompt ในรอบที่ 2-3 |
| c3-create (สร้าง skill) | 22,090 | 2 รอบ · เนื้อ SKILL.md ทั้งไฟล์อยู่ใน output ของ Claude (output สูงกว่า turn อื่น) |
| d4-use-new (ใช้ skill ใหม่) | 21,741 | 2 รอบ · skill สั้น (497 B) จึงถูกกว่า r1 |
| r2-no-skill (ปิด skill) | 21,540 | 2 รอบ: read_file → ตอบ · ไม่มีเนื้อ skill |
**สรุป:** ต้นทุนของ skill มี 2 ส่วน: (1) ดัชนีที่จ่ายทุก turn (~166 B ต่อ skill ภาษาไทย) และ (2) เนื้อเต็มที่จ่ายเฉพาะ turn ที่เรียก skill_view (+1 รอบ + ขนาด SKILL.md) · ไฟล์ผลทดลองที่เก็บไว้: `r1-with-skill.jsonl`, `r2-no-skill.jsonl`, `c3-create.jsonl`, `d4-use-new.jsonl`, `tokens.md`, `agent-skills.log`, `skills-lab52\`, `score.md`

## 6.2 ปัญหาและอุปสรรคที่เจอ
ปัญหาที่เจอจริงตอนทดลองใน cloud (2026-12-21) และข้อจำกัดของ Hermes ที่พบ · **ผลจาก Windows ที่คุณแปะกลับมาจะถูกเพิ่มในตารางนี้** ใช้เขียนบันทึกฝึกงานได้
| ปัญหา | เจอที่ | สาเหตุ | วิธีแก้ / ข้อสรุป |
|---|---|---|---|
| อ่านคำตอบในไฟล์ .jsonl ยาก ตรวจกับดักไม่สะดวก | Windows | stream-json แตกคำตอบเป็นบรรทัด `text` ทีละไม่กี่ตัวอักษร (`on_text_delta()` `hermes_cli/stream_json.py:58`) คำตอบเต็มอยู่ในบรรทัด `result` ที่มี tokens ปน | ใช้ `lab50\answer.py` (กล่องที่ 30) พิมพ์ `result.text` ของทุกไฟล์ให้อ่านง่าย ไม่เรียก Claude ซ้ำ |
| `hermes config set skills.disabled` เตือน `not a recognized config key` | cloud | ตัวตรวจคีย์ของ `config set` ไม่มี `skills.disabled` ในรายการ แต่ `get_disabled_skill_names()` (`agent/skill_utils.py:281`, `:289`) อ่านคีย์นี้จริง | ยืนยันด้วย `skills list` ว่า Status = disabled · เป็นข้อจำกัดของ Hermes รุ่นนี้ (คำเตือนไม่ตรงความจริง) |
| ใส่ `'["team-daily-report"]'` แบบ PowerShell ใน CMD | ข้อควรระวัง | CMD ไม่ถือ `'` เป็นเครื่องหมายคำพูด และส่ง `"` ต่อแบบไม่เหมือน PowerShell | พิมพ์ `[team-daily-report]` ไม่มีคำพูด (YAML อ่านเป็น list ได้) |
| skill ที่สั่งสร้างได้ `created_by: learn` ไม่ใช่ `agent` | cloud | สร้างตอนผู้ใช้สั่ง (foreground) `is_background_review()` = False (`tools/skill_manager_tool.py:783`) | curator ไม่ดูแล skill นี้ ต้องลบ/แก้เอง หรือ `hermes curator adopt thai-date` |
| skill ที่เขียนมือมี `created_by: null` | cloud | ไม่ได้ผ่าน skill_manage แถวใน .usage.json ถูกสร้างตอนเปิดใช้ครั้งแรกด้วยค่าเริ่มต้น (`tools/skill_usage.py:348`) | ปกติ · curator status นับเป็น unmanaged |
| skill_manage สร้างได้แต่มี `lint_warnings` | cloud | ตัวตรวจรูปแบบเทียบกับ skill อื่น: ไม่มี version, author, license, tags, `## When to Use` | ไม่ขวาง · SKILL.md ที่เขียนเองในบทใส่ `## When to Use` แล้ว · สั่ง patch ให้ครบได้ |
| Claude อาจไม่โหลด skill ในงาน oneshot | ข้อควรระวัง | งาน `--query-file` ได้คำแนะนำแบบสั้น ให้โหลดเฉพาะความรู้ที่ไม่มี (`agent/oneshot_footprint.py:55`) ต่างจากห้องปกติที่บอกให้โหลดถ้าเกี่ยวแม้นิดเดียว | เขียน description ให้ชัดว่าเป็นรูปแบบเฉพาะของทีม · ถ้ายังไม่โหลด ให้บอกในคำสั่งว่า "ใช้ skill ที่เกี่ยวข้อง" |
| ข้อจำกัดของการทดลองใน cloud | cloud | ไม่มี API key จริง คำตอบ การตัดสินใจเรียก tool และตัวเลข token มาจาก mock | รอผลจริงบน Windows แล้วแก้ตัวเลขและตารางในบท |

## 6.3 การทดลองเพิ่มที่น่าทำ (ถ้ามีเวลา)
| ลองอะไร | จะได้เห็นอะไร | วัดด้วย |
|---|---|---|
| เปิด `skills.write_approval: true` แล้วสั่งสร้าง skill อีกครั้ง | skill_manage จะ stage ไว้ก่อน ต้องอนุมัติด้วย `/skills approve` ระบบองค์กรควรมีขั้นนี้ | ledger + .usage.json ก่อน/หลังอนุมัติ |
| ให้ Hermes แก้ skill ด้วย action `patch` (เช่นเพิ่ม version/author ตาม lint) | patch_count ใน .usage.json และ ledger action=patch · ย้อนกลับด้วย `hermes curator rollback` | skillshow.py |
| ตั้ง `skills.index_desc_limit` เป็น 200 | description ยาวขึ้นในดัชนี: Claude เลือก skill แม่นขึ้นไหม และ prompt-size โตเท่าไร | prompt-size + ตาราง token |
| ใส่ชื่อ skill ใน `skills.auto_load` | skill ถูกโหลดเต็มตั้งแต่ต้นทุกห้อง (ไม่ต้อง skill_view): แพงทุก turn แต่ไม่พลาด | prompt-size + tokens.py |
| ปิด skill ติดเครื่องที่ไม่ใช้ (`hermes skills config`) | ดัชนีเล็กลง = ทุก turn ถูกลง | prompt-size ก่อน/หลัง |
| ใช้ `skills.external_dirs` ชี้ไปโฟลเดอร์ที่แชร์ (เช่น repo ของทีม) | Hermes หลายตัวใช้ skill ชุดเดียวกัน (เตรียมบท 71) | skills list --source all |

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน**

#### ขั้นที่ 40: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 52 ที่ยังอยู่ใน PR #109
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 109
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `claude/project-thread-i6lm8e-52` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 52 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-i6lm8e-52'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 41: เปิดเว็บบทเรียนดูบท 52

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/52-skills.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 42: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 109` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 43: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 109
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 44: merge บท 52

1. **ทำไปเพื่ออะไร:** รวมบท 52 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 109 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 52 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 52 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#109 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 45: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 52 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 46: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 52 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 52 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #109 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 47: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 48: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #109 ...`
6. **ถ้า error:** ไม่เห็น #109 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 49: ติด tag lesson-52

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-52 --target main --title "Lesson 52" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-52 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-52` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-52
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-52 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-52 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 50: build เว็บและ /v/52/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/52/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/52/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/52/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #108
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 51: ปิดเว็บบทเรียน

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

**(1) skill = ความรู้ของทีมที่แชร์เป็นไฟล์ได้:** SKILL.md เป็นข้อความธรรมดา เก็บใน Git ได้ ระบบที่มี Hermes หลายตัวใช้ `skills.external_dirs` ชี้ไปโฟลเดอร์กลางของทีมได้ (บท 71) · **(2) ดัชนีสั้น เนื้อเต็มเมื่อต้องใช้:** ต้นทุนต่อ turn = แค่ชื่อ + คำอธิบาย · ออกแบบ description ให้ชัดว่าใช้เมื่อไร เพราะเป็นสิ่งเดียวที่ Claude ใช้ตัดสินใจ · **(3) agent เขียนความรู้เองได้:** skill_manage + ledger + .usage.json ทำให้ตรวจย้อนหลังได้ว่าใครสร้าง/แก้อะไร ระบบองค์กรควรเปิด `skills.write_approval` ให้คนอนุมัติก่อน · **(4) ผู้ดูแล:** curator เก็บกวาดเฉพาะ skill ที่ agent สร้างเอง ส่วนที่คนสั่งต้องดูแลเอง · **(5) ความปลอดภัย:** skill คือคำสั่งที่ Claude ทำตาม skill จากภายนอกต้องผ่านการสแกน (hub install สแกนเสมอ)

## 9. Quiz

ทำไมเพิ่ม SKILL.md ยาว ~1,500 byte แล้ว skills index ใน prompt-size โตแค่ ~166 byte
   - prompt-size วัดผิด
   - **system prompt มีแค่ชื่อ + คำอธิบายสั้นของ skill เนื้อเต็มมาเมื่อ Claude เรียก skill_view**
   - Hermes บีบอัด SKILL.md
   - skill ใหม่ยังไม่ถูกอ่าน
   (หัวข้อ 2.2 · กล่องที่ 6 และ 14)
ถ้าอยากให้ Hermes ไม่ใช้ skill ตัวหนึ่งชั่วคราวโดยไม่ลบไฟล์ ทำยังไง
   - ลบบรรทัด description
   - restart container
   - **ใส่ชื่อใน `skills.disabled` ของ config.yaml**
   - ย้ายไฟล์ไปไว้ใน lab52
   (`agent/skill_utils.py:281` · กล่องที่ 19)
skill ที่ Hermes สร้างตอนคุณสั่งในห้องปกติ มี `created_by` เป็นอะไร และ curator ดูแลไหม
   - **`learn` · curator ไม่ดูแล**
   - `agent` · curator ดูแล
   - `null` · curator ดูแล
   - `user` · curator ไม่ดูแล
   (`tools/skill_usage.py:541` · กล่องที่ 26 และ 33)
ข้อไหนอธิบายความต่างของ skill กับประวัติแชต (บท 50) ถูก
   - skill อยู่ใน state.db เหมือนประวัติแชต
   - skill ใช้ได้แค่ห้องที่สร้าง
   - ประวัติแชตข้ามห้องได้ skill ข้ามไม่ได้
   - **skill อยู่ในดัชนีของทุกห้องใหม่ ประวัติแชตอยู่แค่ห้องเดียว**
   (กล่องที่ 28 เทียบบท 50 กล่องที่ 23)
turn ที่ใช้ skill แพงกว่าไม่ใช้เพราะอะไร
   - skill คิดเงินแยก
   - **มีรอบ skill_view เพิ่ม 1 รอบ และเนื้อ SKILL.md ถูกต่อท้าย prompt ในรอบถัดไป**
   - skill ปิด cache
   - skill ทำให้ output ยาว 2 เท่า
   (agent.log API call #1-#3 ของ r1 (กล่องที่ 32))

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #109
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #109, tag `lesson-52`, `/v/52/` เปิดได้, ปิด issue #108

## 11. คำถามค้าง

- ตัวเลข token และการตัดสินใจโหลด skill ในบทเป็นของ mock: รอผลจริงบน Windows ว่า Claude จริงเรียก skill_view ใน r1 ไหม (งาน oneshot ได้คำแนะนำให้โหลดเฉพาะความรู้ที่ไม่มี)
- SKILL.md ที่สร้างจาก Windows ผ่าน bind mount: ยังไม่ยืนยันว่า skill_manage เขียนลงโฟลเดอร์ lab52 ที่ Windows สร้างได้ไม่ติดสิทธิ์
- `hermes config set skills.disabled` เตือนว่าไม่รู้จักคีย์ แต่ใช้ได้จริงใน cloud: ยังไม่ยืนยันว่าเป็นบั๊กหรือคีย์ที่ตั้งใจไม่ประกาศ

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| `SKILL.md` (ไฟล์ skill) | 1 skill = 1 โฟลเดอร์ใน `/opt/data/skills` ที่มีไฟล์ `SKILL.md` · ส่วนบนเป็น frontmatter (YAML ระหว่าง `---` สองเส้น มี `name`, `description`) ส่วนล่างเป็นวิธีทำงานที่ agent ต้องทำตาม (`hermes_constants.py:1407`) | ตำราอาหาร 1 เล่ม หน้าปกมีชื่อเมนูกับคำโปรย ข้างในเป็นสูตร |
| ดัชนี skill (`<available_skills>`) | ส่วนหนึ่งของ system prompt ที่มีแค่ชื่อและคำอธิบายสั้นของทุก skill ที่เปิดอยู่ (`agent/prompt_builder.py:1242`, `:1305`) · Claude อ่านดัชนีแล้วเลือกเองว่าจะโหลด skill ไหนด้วย `skill_view` (`tools/skills_tool.py:634`) จึงเรียกว่าโหลดทีละขั้น (progressive disclosure) | สารบัญตำราที่แปะหน้าครัว เชฟดูสารบัญก่อน แล้วค่อยหยิบเล่มที่ต้องใช้ |
| `skill_manage` (agent สร้าง skill เอง) | tool ที่ให้ agent สร้าง แก้ เขียนไฟล์เสริม หรือลบ skill ได้เอง (`tools/skill_manager_tool.py:471`) · ทุกการเปลี่ยนแปลงถูกจดลง `skills/.curator_ledger.jsonl` (`tools/skill_ledger.py:298`) | เชฟเขียนตำราเล่มใหม่เก็บเข้าตู้ แล้วลงชื่อในทะเบียนตำรา |
| `.usage.json` (สถิติการใช้ skill) | ไฟล์ใน `/opt/data/skills` ที่นับ `view_count`, `use_count`, `last_used_at` และ `created_by` ของแต่ละ skill (`tools/skill_usage.py:51`, `:502`) · curator ใช้ข้อมูลนี้ตัดสินว่า skill ไหนควรเก็บหรือเลิกใช้ | สมุดนับว่าตำราเล่มไหนถูกเปิดกี่ครั้ง ใครเป็นคนเขียน |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [skills](21-first-boot.md) (บท 21) · [โหลด skill ล่วงหน้า (-s / --skills)](49-secretary-test.md) (บท 49) · [config.yaml](21-first-boot.md) (บท 21) · [system prompt](27-prompt-journey.md) (บท 27) · [tool call (tool_use / tool_result)](24-read-logs.md) (บท 24) · [prompt caching (cache_control)](32-message-json.md) (บท 32) · [stream-json (ใบบันทึกการทำงาน)](49-secretary-test.md) (บท 49)
<!-- glossary:end -->
