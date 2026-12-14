# บท 35: การประกอบ prompt และ SOUL.md

- Phase 3: Agent core · anatomy: `prompt` · shell: [CMD] (บางคำสั่งรันใน container ผ่าน `docker compose exec`)
- issue #74 · PR #76 · หน้าเว็บ `site/lessons/35-prompt-soul.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-14) กับ image v0.23.6 ด้วย **key ปลอม** · **ขั้นที่ 16 เรียก Claude จริง 1 ครั้ง** (ใน cloud ตอบโดย mock server)
> **ไฟล์ที่สร้างเอง:** `hermes-docker\lab35\prompt.py`, `saved.py`, `hermes-data\workspace\lab35\AGENTS.md`, `.hermes.md` · **แก้แล้วคืน:** `hermes-data\SOUL.md`
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** ทุก session ใหม่ Hermes ประกอบ system prompt ใหม่จาก 3 ชั้น: **stable** (หน้าแรกคือ `hermes-data\SOUL.md` ต่อด้วยคำแนะนำในโค้ด) → **context** (ไฟล์กติกาของโปรเจกต์ใน cwd: `.hermes.md` → `AGENTS.md` → `CLAUDE.md` → `.cursorrules` ตัวแรกที่เจอชนะ) → **volatile** (skills, memory, เวลา, cwd) · `build_system_prompt_parts()` เย็บรวม แล้วเก็บสำเนาไว้ใน `state.db` ตาราง `system_prompts` · session ที่ resume ใช้สำเนาเดิม แก้ SOUL.md จึงมีผลกับ session ใหม่เท่านั้น

เส้นทางย่อ: SOUL.md → stable → AGENTS.md / .hermes.md → context → skills + เวลา → volatile → build_system_prompt → state.db → Claude

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** ทุกกะใหม่ ผู้จัดการเย็บแฟ้มบรีฟให้พนักงานเสิร์ฟ: หน้าแรกคือบรีฟนิสัยประจำตัว (SOUL.md) ตามด้วยระเบียบร้าน · กลางแฟ้มเป็นป้ายคำขอพิเศษของโต๊ะนี้ (ไฟล์กติกา) · ท้ายแฟ้มเป็นเมนูวันนี้และเวลา · เย็บเสร็จถ่ายสำเนาเก็บตู้ แล้วส่งให้พนักงาน

1. **สถานี 1 · เริ่ม session ใหม่:** hermes chat (หรือ prompt-size / prompt.py) สร้าง agent ที่ต้องมี system prompt · *ร้านอาหาร:* พนักงานเสิร์ฟเข้ากะใหม่ ผู้จัดการต้องเย็บแฟ้มบรีฟให้
2. **สถานี 2 · อ่าน SOUL.md:** load_soul_md() อ่าน /opt/data/SOUL.md สแกน injection แล้วใช้เป็นหน้าแรก · ถ้าไม่มีไฟล์ใช้ DEFAULT_AGENT_IDENTITY · *ร้านอาหาร:* หยิบบรีฟนิสัยประจำตัวมาเป็นหน้าแรก
3. **สถานี 3 · ชั้น stable:** SOUL.md + คำแนะนำในโค้ด (การทำงานให้จบ, tool calls) ไม่ค่อยเปลี่ยน จึงอยู่หน้าสุดให้ cache ได้ · *ร้านอาหาร:* หน้าแรกของแฟ้มเหมือนเดิมทุกวัน
4. **สถานี 4 · หาไฟล์กติกาใน cwd:** ตัวแรกที่เจอชนะ: .hermes.md → AGENTS.md → CLAUDE.md → .cursorrules · cwd มาจาก -w หรือ workspace · *ร้านอาหาร:* ดูป้ายคำขอพิเศษที่โต๊ะ ใช้ป้ายแรกที่เจอ
5. **สถานี 5 · ชั้น context และ volatile:** context = Project Context · volatile = skills, memory, Model:, เวลา, runtime env เปลี่ยนบ่อยจึงอยู่ท้าย · *ร้านอาหาร:* กลางแฟ้มคำขอของโต๊ะ ท้ายแฟ้มเมนูวันนี้
6. **สถานี 6 · เย็บรวม:** build_system_prompt_parts() คืน 3 ชั้น แล้ว build_system_prompt() ต่อเป็นข้อความเดียว · *ร้านอาหาร:* ผู้จัดการเย็บแฟ้มสามส่วนเป็นเล่มเดียว
7. **สถานี 7 · เก็บสำเนาใน state.db:** INSERT OR IGNORE ลงตาราง system_prompts ด้วย hash · session จำ hash ไว้ · resume ใช้สำเนาเดิม · *ร้านอาหาร:* ถ่ายสำเนาแฟ้มเก็บตู้ ติดเลขลายนิ้วมือ
8. **สถานี 8 · ส่งให้ Claude:** prompt ไปอยู่ในช่อง system ของคำขอ (บท 32) Claude จึงทำตามนิสัยใน SOUL.md · *ร้านอาหาร:* ส่งแฟ้มให้พนักงานเสิร์ฟอ่านก่อนเปิดร้าน

### สถานีทีละสถานี

1. **คุณเริ่ม session ใหม่**
   - โปรแกรมทำอะไร: prompt ถูกประกอบตอนสร้าง session ไม่ใช่ทุกข้อความ · `hermes prompt-size` สร้าง agent ตรวจสอบแบบ offline ให้ดูขนาดแต่ละชั้นโดยไม่เรียก model
   - 🍜 ในร้านอาหาร: พนักงานเสิร์ฟเข้ากะใหม่ = แฟ้มใหม่
   - เห็นได้ที่: Hands-on ขั้นที่ 5, 8 · โค้ด: `hermes_cli/prompt_size.py:48`
   - ของที่ถืออยู่ในมือ:

   ```text
   docker compose exec hermes hermes prompt-size
   ```
2. **SOUL.md: หน้าแรกของ prompt**
   - โปรแกรมทำอะไร: `load_soul_md()` อ่าน `hermes-data\SOUL.md` (seed ตอนบูตครั้งแรก บท 21) · ไม่มีไฟล์หรือว่าง ใช้ `DEFAULT_AGENT_IDENTITY` แทน · แก้แล้วมีผลกับ session ใหม่
   - 🍜 ในร้านอาหาร: บรีฟนิสัยประจำตัวของพนักงานเสิร์ฟ (สุภาพ พูดสั้น)
   - เห็นได้ที่: Hands-on ขั้นที่ 4, 9-10 · โค้ด: `agent/prompt_builder.py:1523`
   - ของที่ถืออยู่ในมือ:

   ```text
   SOUL.md: 704 chars, last line: End every reply with the tag [soul-35].
   ```
3. **ชั้น stable: ไม่ค่อยเปลี่ยน อยู่หน้าสุด**
   - โปรแกรมทำอะไร: SOUL.md ต่อด้วยคำแนะนำในโค้ด · วางหน้าสุดเพื่อให้ prefix ซ้ำเดิมทุก turn แล้ว prompt caching ใช้ได้ (บท 32)
   - 🍜 ในร้านอาหาร: หน้าแรกของแฟ้มเหมือนเดิมทุกกะ ถ่ายเอกสารไว้ล่วงหน้าได้
   - เห็นได้ที่: prompt.py ขั้นที่ 8, 10 · โค้ด: `agent/system_prompt.py:576`
   - ของที่ถืออยู่ในมือ:

   ```text
   [stable] 7,385 chars
   ```
4. **ไฟล์กติกา: ตัวแรกชนะ**
   - โปรแกรมทำอะไร: หาใน cwd ตามลำดับ `.hermes.md` → `AGENTS.md` → `CLAUDE.md` → `.cursorrules` ใช้ไฟล์เดียว · ถูกสแกน injection ก่อนใส่ · cwd = install tree ของ Hermes ไม่โหลด
   - 🍜 ในร้านอาหาร: ป้ายคำขอพิเศษที่โต๊ะลูกค้า ถ้ามีหลายป้ายใช้ป้ายแรกที่เจอ
   - เห็นได้ที่: Hands-on ขั้นที่ 12-15 · โค้ด: `agent/prompt_builder.py:1795-1796`
   - ของที่ถืออยู่ในมือ:

   ```text
   ## AGENTS.md  (ขั้นที่ 13)
   ## .hermes.md (ขั้นที่ 15 ชนะ AGENTS.md)
   ```
5. **ชั้น context และ volatile**
   - โปรแกรมทำอะไร: context = หัวข้อ `# Project Context` · volatile = `## Skills`, memory, `Model:`, เวลา, `# Hermes runtime environment` · ส่วนที่เปลี่ยนบ่อยอยู่ท้ายเพื่อไม่ทำลาย cache ของส่วนหน้า
   - 🍜 ในร้านอาหาร: กลางแฟ้มคำขอของโต๊ะ ท้ายแฟ้มเมนูวันนี้
   - เห็นได้ที่: prompt.py ขั้นที่ 13, 15 · โค้ด: `agent/system_prompt.py:751`
   - ของที่ถืออยู่ในมือ:

   ```text
   [context] 783 chars
   [volatile] 5,099 chars
   ```
6. **build_system_prompt: เย็บ 3 ชั้น**
   - โปรแกรมทำอะไร: `build_system_prompt_parts()` คืน dict 3 ชั้น · `build_system_prompt()` ต่อเป็นข้อความเดียว · prompt.py เรียกฟังก์ชันตัวแรกตรง ๆ เพื่อดูทีละชั้น
   - 🍜 ในร้านอาหาร: ผู้จัดการเย็บแฟ้มสามส่วน
   - เห็นได้ที่: prompt.py · โค้ด: `agent/system_prompt.py:772`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"stable": "...", "context": "...", "volatile": "..."}
   ```
7. **state.db: สำเนา prompt**
   - โปรแกรมทำอะไร: `INSERT OR IGNORE INTO system_prompts` ด้วย hash · `sessions.system_prompt_hash` ชี้ไปหา · session ที่ resume ใช้สำเนาเดิม (`_cached_system_prompt = stored_prompt`)
   - 🍜 ในร้านอาหาร: ตู้เก็บสำเนาแฟ้ม เปิดแฟ้มเก่าได้ตามเลข
   - เห็นได้ที่: Hands-on ขั้นที่ 17-18 · โค้ด: `persistence/sqlite/_holder.py:277` · `agent/conversation_loop.py:898`
   - ของที่ถืออยู่ในมือ:

   ```text
   hash   : a17105f3b6df4c15 …
   has [soul-35]     : True
   ```
8. **Claude อ่านในช่อง system**
   - โปรแกรมทำอะไร: prompt ทั้งก้อนไปในช่อง `system` ของคำขอ (บท 32) · ขั้นที่ 16 คำตอบควรลงท้าย `[soul-35]` ตามที่เขียนใน SOUL.md
   - 🍜 ในร้านอาหาร: พนักงานเสิร์ฟอ่านแฟ้มก่อนรับออร์เดอร์
   - เห็นได้ที่: Hands-on ขั้นที่ 16 · โค้ด: `agent/conversation_loop.py:822`
   - ของที่ถืออยู่ในมือ:

   ```text
   Hello! ... [soul-35]
   ```

## 1. เป้าหมาย

- รู้ว่า system prompt ถูกประกอบใหม่ทุก session จาก 3 ชั้น (stable / context / volatile) และทำไมเรียงแบบนี้
- รู้ว่า SOUL.md เป็นหน้าแรก แก้ยังไง มีผลเมื่อไร และค่าสำรองคืออะไร
- เข้าใจไฟล์กติกาของโปรเจกต์ (.hermes.md / AGENTS.md / CLAUDE.md / .cursorrules) ตัวแรกชนะ และขึ้นกับ cwd
- หา prompt ที่ใช้จริงใน state.db (`system_prompts`)

## 1.1 ความรู้ที่ต้องมีก่อน

บท 21 (SOUL.md ถูก seed) · บท 23 (state.db, `system_prompts`) · บท 30-31 (`python3 - < ไฟล์`, gateway) · บท 32 (ช่อง `system`, prompt caching) · บท 34 (`-u hermes`, ลำดับค่า)


## 2. เข้าใจก่อนลงมือ
### 2.1 system prompt = 3 ชั้น เรียงจากเปลี่ยนน้อยไปเปลี่ยนบ่อย
```text
build_system_prompt_parts(agent)                    agent/system_prompt.py:772
├ stable   (เปลี่ยนน้อย)
│  ├ _identity_parts()     SOUL.md หรือ DEFAULT_AGENT_IDENTITY     :576
│  ├ HERMES_AGENT_HELP_GUIDANCE / _guidance_parts()  คำแนะนำการทำงาน/ใช้ tool   :585
│  └ coding brief ("You are a coding agent ...")      _coding_parts()  :702
├ context  (ขึ้นกับโปรเจกต์/cwd)
│  ├ system_message (ถ้าผู้เรียกส่งมา)
│  ├ _context_files_part() → "# Project Context" + ไฟล์กติกา 1 ชนิด   :751
│  └ workspace snapshot + platform hint (ถ้ามี workspace)
└ volatile (เปลี่ยนบ่อย)
   ├ _skills_prompt()       "## Skills" + <available_skills>       :316
   ├ _memory_parts()        MEMORY.md / USER.md (บท 51)             :548
   ├ _active_profile_line() / _timestamp_line()  วันที่, Model:, Platform:
   └ "# Hermes runtime environment"  host, home, cwd
build_system_prompt() ต่อ stable → context → volatile ด้วยบรรทัดว่าง    :838
```
เหตุผลของการเรียง (docs `website/docs/developer-guide/prompt-assembly.md:29-35`): provider ทำ prompt caching ได้เฉพาะ**ส่วนต้นที่เหมือนเดิมทุกตัวอักษร** (บท 32) ส่วนที่เปลี่ยนบ่อยจึงไว้ท้าย · prompt ถูกประกอบ**ครั้งเดียวต่อ session** แล้วเก็บใน `agent._cached_system_prompt` (ประกอบใหม่เมื่อ compression บท 36) และเก็บสำเนาใน state.db ตาราง `system_prompts` session ที่ resume ใช้สำเนาเดิม (`agent/conversation_loop.py:898`) · **จุดที่ขัดกัน:** ป้ายของ `hermes prompt-size` (`hermes_cli/prompt_size.py:182`) เขียน "stable (identity/guidance/skills)" และ docs `prompt-assembly.md:38` เขียนว่า skills อยู่ชั้น stable · แต่โค้ดวาง skills index เป็นตัวแรกของชั้น **volatile** (`agent/system_prompt.py:821`) ตรงกับ docs `:33` และผล prompt.py ที่ volatile ขึ้นต้นด้วย `## Skills` · ยึดโค้ดเป็นหลัก

### 2.2 SOUL.md: หน้าแรกของ prompt

- อยู่ที่ `hermes-data\SOUL.md` ↔ `/opt/data/SOUL.md` · stage2 คัดลอกจาก `docker/SOUL.md` ตอนบูตครั้งแรกถ้ายังไม่มี (`docker/stage2-hook.sh:427`) แก้แล้วบูตใหม่ไม่ถูกทับ
- `load_soul_md()` (`agent/prompt_builder.py:1523`) อ่านไฟล์ ตัดช่องว่างหัวท้าย สแกน prompt injection แบบ "เตือนแล้วโหลดต่อ" (ไฟล์ของเราเอง) และตัดความยาวถ้ายาวเกิน · ไฟล์ไม่มีหรือว่าง → ใช้ `DEFAULT_AGENT_IDENTITY` (`:160`) ซึ่งข้อความตรงกับ SOUL.md ที่ seed มา
- subagent (delegation) ข้าม context files จึงไม่ได้ SOUL.md ของคุณ (`_identity_parts()` `agent/system_prompt.py:580`)


### 2.3 ไฟล์กติกาของโปรเจกต์: โหลดชนิดเดียว ตัวแรกชนะ

| ลำดับ | ไฟล์ | หาที่ไหน | ฟังก์ชัน |
|---|---|---|---|
| 1 | `.hermes.md`, `HERMES.md` | cwd ขึ้นไปจนถึง git root | `_load_hermes_md()` `agent/prompt_builder.py:1718` |
| 2 | `AGENTS.md` | git root → cwd | `_load_agents_md()` `:1726` |
| 3 | `CLAUDE.md` | cwd | `_load_claude_md()` `:1750` |
| 4 | `.cursorrules`, `.cursor/rules/*.mdc` | cwd | `_load_cursorrules()` `:1758` |
ไฟล์ของโปรเจกต์ที่มีรูปแบบ prompt injection (เช่น "ignore previous instructions") ถูกแทนด้วย `[BLOCKED: ...]` (`_scan_context_content()` `:84`, `:110`) · Hermes ไม่โหลด AGENTS.md ของโค้ดตัวเอง (`/opt/hermes`) เมื่อ cwd ตกไปที่ install tree (`_project_context_suppressed()` `:1708`) · **docs ไม่ตรงโค้ด:** ตารางใน `prompt-assembly.md:262` บอกว่า AGENTS.md หา "CWD only" ส่วนรายการที่ `:293` บอก "CWD at startup; subdirectories discovered progressively" (docs ขัดกันเอง) แต่ docstring ของ `build_context_files_prompt()` (`:1776-1777`) บอก "AGENTS.md chain (git root → cwd)" ถือโค้ด

### 2.4 อยากเปลี่ยนนิสัย Hermes แก้ที่ไหน

| อยากได้ | แก้ที่ | มีผลเมื่อ |
|---|---|---|
| นิสัย/วิธีพูดทุกงาน | `hermes-data\SOUL.md` | session ใหม่ |
| กติกาของโปรเจกต์หนึ่ง | `.hermes.md` / `AGENTS.md` ในโฟลเดอร์โปรเจกต์ (+ `terminal.cwd` ให้ gateway ทำงานที่นั่น) | session ใหม่ใน cwd นั้น |
| ขั้นตอนงานที่ใช้ซ้ำ | skills (บท 52) | index ประกอบใหม่ตอน session ใหม่ (หรือหลัง compression) |
| ข้อเท็จจริงข้าม session | memory (บท 51) | session ใหม่ |
| วิธีประกอบ prompt ของทุกคน | `agent/prompt_builder.py` (แก้โค้ด = fork) | - |
docs `prompt-assembly.md:324` แนะนำลำดับนี้ตรงกัน: "if you want a different assistant identity, edit SOUL.md"


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/35-prompt-soul.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b33`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **hermes-data\SOUL.md → build_system_prompt_parts()** (หน้าแรก: SOUL.md (หรือค่าสำรอง)): `_identity_parts()` `agent/system_prompt.py:576` · `load_soul_md()` `agent/prompt_builder.py:1523` · ค่าสำรอง `DEFAULT_AGENT_IDENTITY` `:160`
   - ▶ ข้อมูลเข้า:
      ```text
      SOUL.md
      ```
   - ◀ ข้อมูลออก:
      ```text
      ข้อความตัวตน
      ```
2. **build_system_prompt_parts() → ชั้น stable (SOUL + คำแนะนำ)** (stable: ตัวตน + คำแนะนำ): ชั้นแรกเปลี่ยนน้อยที่สุด จึงวางไว้ต้นสุด ให้ provider cache ส่วนต้นนี้ได้ทุก turn · *เปรียบเทียบ:* หน้าแรกของแฟ้มบรีฟที่ไม่ค่อยเปลี่ยน
   - ▶ ข้อมูลเข้า:
      ```text
      ตัวตน + คำแนะนำ
      ```
   - ◀ ข้อมูลออก:
      ```text
      ชั้น stable
      ```
3. **workspace\lab35\AGENTS.md / .hermes.md → build_system_prompt_parts()** (ไฟล์กติกาจาก cwd (ตัวแรกที่เจอ)): `_context_files_part()` `:751` → `build_context_files_prompt()` `agent/prompt_builder.py:1770`
   - ▶ ข้อมูลเข้า:
      ```text
      ไฟล์ใน cwd
      ```
   - ◀ ข้อมูลออก:
      ```text
      ไฟล์กติกา 1 ชนิด
      ```
4. **build_system_prompt_parts() → ชั้น context (Project Context)** (context: Project Context + workspace): `agent/system_prompt.py:806-814`
   - ▶ ข้อมูลเข้า:
      ```text
      ไฟล์กติกา
      ```
   - ◀ ข้อมูลออก:
      ```text
      ชั้น context
      ```
5. **build_system_prompt_parts() → ชั้น volatile (skills, เวลา, cwd)** (volatile: skills, memory, เวลา, cwd): ชั้นท้ายเปลี่ยนบ่อยที่สุด (เวลา, skill ใหม่, memory) วางไว้ท้ายให้ส่วนต้นยัง cache ได้ · *เปรียบเทียบ:* ข่าวประจำวันที่แนบท้ายแฟ้ม
   - ▶ ข้อมูลเข้า:
      ```text
      skill, memory, เวลา
      ```
   - ◀ ข้อมูลออก:
      ```text
      ชั้น volatile
      ```
6. **build_system_prompt_parts() → hermes-data\state.db (system_prompts)** (ต่อ 3 ชั้น แล้วเก็บสำเนาต่อ session): `build_system_prompt()` `:838` · `persistence/sqlite/_holder.py:277`
   - ▶ ข้อมูลเข้า:
      ```text
      3 ชั้น
      ```
   - ◀ ข้อมูลออก:
      ```text
      prompt เต็ม + hash
      ```
7. **hermes-data\state.db (system_prompts) → api.anthropic.com/v1/messages** (ส่งเป็นช่อง system ทุกคำขอ): บท 32 · session ที่ resume ใช้สำเนาเดิม (`agent/conversation_loop.py:898`)
   - ▶ ข้อมูลเข้า:
      ```text
      prompt เต็ม
      ```
   - ◀ ข้อมูลออก:
      ```text
      ช่อง system ของคำขอ
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `SOUL.md` | Markdown (UTF-8) | ตัวตน/นิสัย = หน้าแรกของ prompt | stage2 seed / คุณ | `load_soul_md()` | `/opt/data/SOUL.md` | `hermes-data\SOUL.md` |
| `.hermes.md` / `AGENTS.md` / `CLAUDE.md` | Markdown | กติกาของโปรเจกต์ (โหลดชนิดเดียว) | คุณ / ทีม | `build_context_files_prompt()` | cwd เช่น `/opt/data/workspace/lab35` | `hermes-data\workspace\lab35` |
| parts `stable`/`context`/`volatile` | dict[str, str] | 3 ชั้นของ prompt | `build_system_prompt_parts()` | `build_system_prompt()`, `hermes prompt-size` | หน่วยความจำ | - |
| `system_prompts.hash` / `prompt` | TEXT / TEXT | สำเนา prompt เก็บครั้งเดียวต่อข้อความ | `persistence/sqlite/_holder.py:277` | resume, saved.py | `/opt/data/state.db` | `hermes-data\state.db` |
| `sessions.system_prompt_hash` | TEXT | session นี้ใช้ prompt ตัวไหน | agent ตอนเริ่ม session | saved.py | `/opt/data/state.db` | `hermes-data\state.db` |
| ช่อง `system` ของคำขอ | list ของ text block | prompt ที่ส่งไป Anthropic (บท 32) | ตัวแปลง Anthropic | Claude | - | - |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `agent/system_prompt.py:576`, `:585`, `:751`, `:772`, `:838`
- `agent/prompt_builder.py:84`, `:160`, `:1523`, `:1708`, `:1718`, `:1726`, `:1750`, `:1758`, `:1770`, `:1795-1796`
- `hermes_cli/prompt_size.py:48`, `agent/runtime_cwd.py:112`, `agent/conversation_loop.py:822`, `:898`, `persistence/sqlite/_holder.py:277`
- `docker/stage2-hook.sh:427`, `docker/SOUL.md`
- docs `website/docs/developer-guide/prompt-assembly.md` (ตรงกับโค้ด ยกเว้นขอบเขตการหา AGENTS.md)

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · กล่อง 1-20 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `lab35\prompt.py`, `lab35\saved.py`, ไฟล์กติกาใน `hermes-data\workspace\lab35` · ไฟล์ที่แก้แล้วคืน: `hermes-data\SOUL.md` · **ขั้นที่ 16 เรียก Claude จริง 1 ครั้ง** · ต้องทำบท 23 (state.db), บท 32 (ช่อง system, prompt caching) และบท 34 ก่อน

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องจนถึงขั้นที่ 20 ทำกับ Hermes ตัวจริง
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

1. **ทำไปเพื่ออะไร:** ให้ภาษาไทยและ `—` ในผลแสดงถูก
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
4. **อธิบาย:** บท 11 · ถ้าบท 34 ค้างแผ่นใส `compose.order.yaml` คำสั่งนี้ถอดออกให้ · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** `Running` หรือ `Started`
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรงกับ compose.yaml อยู่แล้ว): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: อ่าน SOUL.md

1. **ทำไปเพื่ออะไร:** ดูหน้าแรกของ system prompt: ไฟล์ตัวตนของ Hermes
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\SOUL.md
   ```
4. **อธิบาย:** `type` = พิมพ์ไฟล์ข้อความ (บท 21) · ไฟล์นี้ stage2 คัดลอกจาก `docker/SOUL.md` ตอนบูตครั้งแรก (`docker/stage2-hook.sh:427`) · ข้อความตรงกับค่าสำรองในโค้ด `DEFAULT_AGENT_IDENTITY` (`agent/prompt_builder.py:160`) ที่ใช้เมื่อไม่มี SOUL.md · ไฟล์ยาว 663 ตัวอักษร (668 ไบต์ เพราะ `—` ใช้ 3 ไบต์) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ย่อหน้าเดียว (ถ้าเคยแก้ไฟล์นี้เองจะต่างไป)
   ```text
   You are Hermes Agent, built by Nous Research. Be direct: match the length of your reply to the weight of the ask — a one-line question gets a one-line answer, and finished work gets a short report of what changed, what's verified, and what's left, never a replay of the process. No filler ("Great question," "I'd be happy to"), no restating the request back, no re-summarizing what you already said, no narrating tool calls the user can see. Plain claims over adjectives; when unsure, say so plainly. Agree because it's right, not because the user said it. Depth is earned — give it when the user asks for detail, teaches, or the stakes demand it, not by default.
   ```
6. **ถ้า error:** `The system cannot find the file specified.` = path ผิด หรือเคยลบไฟล์ (Hermes จะใช้ค่าสำรองในโค้ดแทน)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → type (Windows) → hermes-data\SOUL.md
   - ① **CMD (cmd.exe) → type (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → type (Windows)
   - ② **type (Windows) → hermes-data\SOUL.md** (อ่านไฟล์ผ่าน bind mount): SOUL.md คือข้อความบอกนิสัยและวิธีพูดของ Hermes แก้ได้เอง และถูกวางเป็นส่วนแรกสุดของ system prompt ทุก session · *เปรียบเทียบ:* เหมือนบรีฟนิสัยตัวละครที่นักแสดงอ่านก่อนเข้าทุกฉาก
   - ③ **hermes-data\SOUL.md → CMD (cmd.exe)** (เนื้อไฟล์ขึ้นจอ): hermes-data\SOUL.md → CMD (cmd.exe)

#### ขั้นที่ 5: ชั่งขนาด system prompt 📋

1. **ทำไปเพื่ออะไร:** เห็นภาพรวมก่อน: prompt ยาวเท่าไร แบ่งเป็น 3 ชั้นอะไร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes prompt-size
   ```
4. **อธิบาย:** `docker compose exec hermes hermes ...` = รันคำสั่ง hermes ใน container ที่วิ่งอยู่ ผ่าน shim ที่สลับเป็น user hermes (บท 22) · `prompt-size` = คำสั่งวินิจฉัยที่สร้าง agent ตัวจริงแบบไม่ต่อเน็ตแล้วชั่งขนาด (`hermes_cli/prompt_size.py:1-6`) · **อ่านผล:** prompt ราว 13 KB แบ่ง `stable` / `context` / `volatile` · `skills index` = รายชื่อ skill ในชั้น volatile · `Tool schemas` 32 KB = คำอธิบาย tool ที่ส่งแยกในช่อง `tools` (บท 32) ไม่ได้อยู่ใน system prompt · ต่อด้วยตาราง toolset และ skill (ตัดในตัวอย่าง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud · ตัวเลขขนาดของคุณอาจต่างเล็กน้อยตาม skill ที่ติดตั้ง วันที่ และ cwd)
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   Prompt-size breakdown (platform=cli, model=claude-sonnet-5-5)
   
     System prompt total :   13,141 B  (12.8 KB, 13,073 chars)
   
     Major blocks:
       skills index       :    3,174 B  (3.1 KB)
       memory             :        0 B  (0.0 KB)
       user profile       :        0 B  (0.0 KB)
   
     Prompt tiers:
       stable (identity/guidance/skills)   :    7,388 B  (7.2 KB)
       context (AGENTS.md/cwd files)       :      646 B  (0.6 KB)
       volatile (memory/profile/timestamp) :    5,103 B  (5.0 KB)
   
     Tool schemas         :   32,824 B  (32.1 KB, 19 tools)
   ...
   ```
   - 1. 👀 สังเกต `stable (identity/guidance/skills)`: ชั้นที่ 1
   - 2. 👀 สังเกต `context (AGENTS.md/cwd files)`: ชั้นที่ 2
   - 3. 👀 สังเกต `volatile (memory/profile/timestamp)`: ชั้นที่ 3
   📋 แปะผลนี้
6. **ถ้า error:** รอนาน ~10 วินาที = ปกติ (สร้าง agent จริง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes (CLI ใน container, user hermes) → agent ตรวจสอบ (_build_inspection_agent) → build_system_prompt_parts()
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes (CLI ใน container, user hermes)** (shim สลับเป็น hermes): Docker Engine (WSL2) → hermes (CLI ใน container, user hermes)
   - ④ **hermes (CLI ใน container, user hermes) → agent ตรวจสอบ (_build_inspection_agent)** (สร้าง agent ด้วย key ปลอม): `_build_inspection_agent()` `hermes_cli/prompt_size.py:48`
   - ⑤ **agent ตรวจสอบ (_build_inspection_agent) → build_system_prompt_parts()** (ประกอบแล้วชั่ง): system prompt ไม่ใช่ไฟล์เดียว แต่ถูกประกอบจากหลายส่วนทุกครั้งที่เริ่ม session และแบ่งเป็น 3 ชั้นตามโอกาสที่จะเปลี่ยน · *เปรียบเทียบ:* เหมือนแฟ้มบรีฟที่เย็บจากหลายแผ่น แยกเป็น 3 หมวด
   - ⑥ **build_system_prompt_parts() → CMD (cmd.exe)** (ผลกลับมาที่จอ): build_system_prompt_parts() → CMD (cmd.exe)

#### ขั้นที่ 6: สร้างโฟลเดอร์ lab35

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab35
   ```
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab35`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab35 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab35`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 7: เขียน prompt.py (ประกอบ prompt ด้วยโค้ดตัวจริง)

1. **ทำไปเพื่ออะไร:** เห็นโครงของ prompt ทีละชั้น และเช็กว่าหน้าแรกคือ SOUL.md
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab35\prompt.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab35\prompt.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # prompt.py: ประกอบ system prompt ด้วยโค้ดตัวจริงของ Hermes แล้วพิมพ์โครงทีละชั้น (บท 35)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab35\prompt.py
   # ไม่ส่งอะไรออกอินเทอร์เน็ต: ใช้ agent ตรวจสอบแบบเดียวกับคำสั่ง hermes prompt-size
   import os
   import sys

   sys.path.insert(0, "/opt/hermes")
   from hermes_cli.env_loader import load_hermes_dotenv
   from hermes_cli.prompt_size import _build_inspection_agent
   from agent.prompt_builder import load_soul_md
   from agent.system_prompt import build_system_prompt_parts

   load_hermes_dotenv()                          # อ่าน .env แบบ gateway
   agent = _build_inspection_agent("cli")        # AIAgent ตัวจริง แต่ไม่ต่อเน็ต
   parts = build_system_prompt_parts(agent)      # dict 3 ชั้น: stable / context / volatile
   soul = load_soul_md() or ""
   print("cwd:", os.getcwd())
   print(f"SOUL.md: {len(soul):,} chars, last line: {soul.splitlines()[-1][-60:] if soul else '(none)'}")
   print("stable starts with SOUL.md:", bool(soul) and parts["stable"].startswith(soul))
   for tier in ("stable", "context", "volatile"):
       text = parts[tier]
       print(f"\n[{tier}] {len(text):,} chars")
       print("  first line:", text.splitlines()[0][:70] if text else "(empty)")
       for line in text.splitlines():
           if line.startswith(("# ", "## ", "<available_skills>", "Model:")):
               print("  ", line[:70])
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# prompt.py ...` | คอมเมนต์: ทำอะไร รันยังไง และไม่ออกเน็ต | - |
   | 4-12 | `import ... / sys.path.insert / from ... import` | ดึงของจริง 4 ชิ้น | `load_hermes_dotenv()` (บท 34) · `_build_inspection_agent()` `hermes_cli/prompt_size.py:48` · `load_soul_md()` `agent/prompt_builder.py:1523` · `build_system_prompt_parts()` `agent/system_prompt.py:772` |
   | 14 | `load_hermes_dotenv()` | อ่าน .env แบบ gateway | บท 33-34 |
   | 15 | `agent = _build_inspection_agent("cli")` | สร้าง AIAgent ตัวจริงด้วย key และ base_url ปลอม ทำให้ไม่ต่อเน็ต | docstring `hermes_cli/prompt_size.py:1-6` |
   | 16 | `parts = build_system_prompt_parts(agent)` | ได้ dict 3 ชั้นที่ agent ใช้จริง | `build_system_prompt()` `agent/system_prompt.py:838` เอา 3 ชั้นมาต่อกันด้วยบรรทัดว่าง |
   | 17-20 | `soul = load_soul_md() ... print(...)` | พิมพ์ cwd, ความยาว SOUL.md และบรรทัดสุดท้าย และเช็กว่าชั้น stable **เริ่มด้วย** SOUL.md จริง | SOUL.md คือหน้าแรกของ prompt (`_identity_parts()` `:576`) |
   | 21-26 | `for tier in (...): ...` | ต่อชั้น: พิมพ์ความยาว บรรทัดแรก และหัวข้อที่ขึ้นต้นด้วย `#`/`##` เพื่อเห็นโครงโดยไม่พิมพ์ทั้ง 13,000 ตัวอักษร | - |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab35\prompt.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab35\prompt.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab35\prompt.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab35\prompt.py** (คุณวางโค้ดแล้ว Save): VS Code → lab35\prompt.py

#### ขั้นที่ 8: รัน prompt.py ครั้งแรก 📋

1. **ทำไปเพื่ออะไร:** เห็นโครง 3 ชั้น: stable เริ่มด้วย SOUL.md, context, volatile
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab35\prompt.py
   ```
4. **อธิบาย:** `-T` + `python3 -` + `<` (บท 30) · `-u hermes` = รันเป็น user hermes (บท 32) ให้อ่าน .env และไฟล์ใน hermes-data ได้ · **อ่านผล:** `stable starts with SOUL.md: True` = หน้าแรกคือไฟล์ของคุณ · ใต้ stable มีหัวข้อคำแนะนำของ Hermes (`# Finishing the job` ...) · `context` ตอนนี้เป็นภาพรวมของโฟลเดอร์ `/opt/hermes` (cwd ของ exec) ไม่มีไฟล์กติกาเพราะ Hermes ไม่โหลด AGENTS.md ของโค้ดตัวเอง (`_project_context_suppressed()` `agent/prompt_builder.py:1708`) · `volatile` = รายชื่อ skill, `Model:` และ `# Hermes runtime environment` (เวลา, cwd) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud · ตัวเลขขนาดของคุณอาจต่างเล็กน้อยตาม skill ที่ติดตั้ง วันที่ และ cwd)
   ```text
   cwd: /opt/hermes
   SOUL.md: 663 chars, last line: or detail, teaches, or the stakes demand it, not by default.
   stable starts with SOUL.md: True
   
   [stable] 7,344 chars
     first line: You are Hermes Agent, built by Nous Research. Be direct: match the len
      # Finishing the job
      # Parallel tool calls
      ## Mid-turn user steering
   
   [context] 704 chars
     first line: Workspace (snapshot at session start — re-check with `git` before acti
   
   [volatile] 5,085 chars
     first line: ## Skills
      ## Skills
      <available_skills>
      Model: claude-sonnet-5-5
      # Hermes runtime environment
   ```
   - 1. 👀 สังเกต `stable starts with SOUL.md: True`: หน้าแรก = SOUL.md
   📋 แปะผลนี้
6. **ถ้า error:** `ModuleNotFoundError` = ลืม `sys.path.insert` · `the input device is not a TTY` = ลืม `-T` · `stable starts with SOUL.md: False` = SOUL.md ว่าง Hermes ใช้ค่าสำรองในโค้ด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab35\prompt.py → docker compose (CLI) → python3 ใน container (user hermes) → agent ตรวจสอบ (_build_inspection_agent) → build_system_prompt_parts() → hermes-data\SOUL.md
   - ① **CMD (cmd.exe) → lab35\prompt.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab35\prompt.py
   - ② **lab35\prompt.py → docker compose (CLI)** (compose รับ stdin): cwd = /opt/hermes (ค่าเริ่มของ exec)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → agent ตรวจสอบ (_build_inspection_agent)** (สร้าง AIAgent ตัวจริงแบบไม่ต่อเน็ต): `_build_inspection_agent()` `hermes_cli/prompt_size.py:48` (ตัวเดียวกับ `hermes prompt-size`)
   - ⑤ **agent ตรวจสอบ (_build_inspection_agent) → build_system_prompt_parts()** (ประกอบ 3 ชั้น): `build_system_prompt_parts()` `agent/system_prompt.py:772`
   - ⑥ **build_system_prompt_parts() → hermes-data\SOUL.md** (หน้าแรก: อ่าน SOUL.md): `_identity_parts()` `agent/system_prompt.py:576` → `load_soul_md()` `agent/prompt_builder.py:1523`
   - ⑦ **build_system_prompt_parts() → CMD (cmd.exe)** (พิมพ์โครงกลับมาที่จอ): build_system_prompt_parts() → CMD (cmd.exe)

#### ขั้นที่ 9: แก้ SOUL.md: เพิ่มกติกาหนึ่งบรรทัด

1. **ทำไปเพื่ออะไร:** เปลี่ยนนิสัยของ Hermes แบบที่เห็นผลชัด: ให้ลงท้ายทุกคำตอบด้วย `[soul-35]`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\SOUL.md
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\SOUL.md` (v2 (บท 35)) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```markdown
   You are Hermes Agent, built by Nous Research. Be direct: match the length of your reply to the weight of the ask — a one-line question gets a one-line answer, and finished work gets a short report of what changed, what's verified, and what's left, never a replay of the process. No filler ("Great question," "I'd be happy to"), no restating the request back, no re-summarizing what you already said, no narrating tool calls the user can see. Plain claims over adjectives; when unsure, say so plainly. Agree because it's right, not because the user said it. Depth is earned — give it when the user asks for detail, teaches, or the stakes demand it, not by default.

   End every reply with the tag [soul-35].
   ```

   **ส่วนที่เปลี่ยน:**
   ```diff
     ... not by default.
   + 
   + End every reply with the tag [soul-35].
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** เพิ่มบรรทัดว่าง 1 บรรทัดและกติกา 1 บรรทัดท้ายไฟล์ ย่อหน้าเดิมไม่แตะ · Hermes ตัดช่องว่างหัวท้ายไฟล์ (`.strip()` ใน `load_soul_md()`) แล้ววางทั้งก้อนเป็นหน้าแรกของ prompt

4. **อธิบาย:** Ctrl+A แล้ววางโค้ดตัวเต็มในกล่องไฟล์ของขั้นนี้ แล้ว Ctrl+S · เขียนภาษาอังกฤษเพื่อให้ตรวจผลง่าย (ภาษาไทยก็ได้) · แก้ผ่าน bind mount = แก้ `/opt/data/SOUL.md` ทันที · ไม่ต้อง restart: Hermes อ่าน SOUL.md ใหม่ทุกครั้งที่<b>ประกอบ prompt ของ session ใหม่</b> · เปลี่ยนอะไร: SOUL.md (ขั้นที่ 19 คืน)
5. **ผลที่ควรเห็น:** 
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** VS Code ถามเรื่อง encoding = เลือก UTF-8 · undo: ขั้นที่ 19
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-data\SOUL.md
   - ① **CMD (cmd.exe) → VS Code** (เปิด SOUL.md): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-data\SOUL.md** (วาง v2 แล้ว Save): VS Code → hermes-data\SOUL.md

#### ขั้นที่ 10: รัน prompt.py หลังแก้ SOUL.md 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่ากติกาใหม่เข้าไปอยู่ในชั้น stable
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab35\prompt.py
   ```
4. **อธิบาย:** **อ่านผล:** SOUL.md ยาวขึ้น 41 ตัวอักษร (663 → 704) บรรทัดสุดท้ายคือกติกาใหม่ · ชั้น stable ยาวขึ้น 41 เท่ากัน (7,344 → 7,385) · ชั้นอื่นไม่เปลี่ยน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud · ตัวเลขขนาดของคุณอาจต่างเล็กน้อยตาม skill ที่ติดตั้ง วันที่ และ cwd)
   ```text
   cwd: /opt/hermes
   SOUL.md: 704 chars, last line: End every reply with the tag [soul-35].
   stable starts with SOUL.md: True
   
   [stable] 7,385 chars
     first line: You are Hermes Agent, built by Nous Research. Be direct: match the len
      # Finishing the job
      # Parallel tool calls
      ## Mid-turn user steering
   
   [context] 704 chars
     first line: Workspace (snapshot at session start — re-check with `git` before acti
   
   [volatile] 5,085 chars
     first line: ## Skills
      ## Skills
      <available_skills>
      Model: claude-sonnet-5-5
      # Hermes runtime environment
   ```
   - 1. 👀 สังเกต `last line: End every reply with the tag [soul-35].`: กติกาใหม่
   - 2. 👀 สังเกต `[stable] 7,385 chars`: +41
   📋 แปะผลนี้
6. **ถ้า error:** ยัง 663 = ยังไม่ได้ Save
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab35\prompt.py → docker compose (CLI) → python3 ใน container (user hermes) → agent ตรวจสอบ (_build_inspection_agent) → build_system_prompt_parts() → hermes-data\SOUL.md
   - ① **CMD (cmd.exe) → lab35\prompt.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab35\prompt.py
   - ② **lab35\prompt.py → docker compose (CLI)** (compose รับ stdin): lab35\prompt.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → agent ตรวจสอบ (_build_inspection_agent)** (สร้าง AIAgent ตัวจริงแบบไม่ต่อเน็ต): `_build_inspection_agent()` `hermes_cli/prompt_size.py:48` (ตัวเดียวกับ `hermes prompt-size`)
   - ⑤ **agent ตรวจสอบ (_build_inspection_agent) → build_system_prompt_parts()** (ประกอบ 3 ชั้น): `build_system_prompt_parts()` `agent/system_prompt.py:772`
   - ⑥ **build_system_prompt_parts() → hermes-data\SOUL.md** (หน้าแรก: อ่าน SOUL.md): `_identity_parts()` `agent/system_prompt.py:576` → `load_soul_md()` `agent/prompt_builder.py:1523`
   - ⑦ **build_system_prompt_parts() → CMD (cmd.exe)** (พิมพ์โครงกลับมาที่จอ): build_system_prompt_parts() → CMD (cmd.exe)

#### ขั้นที่ 11: สร้างโฟลเดอร์โปรเจกต์ทดลองใน hermes-data

1. **ทำไปเพื่ออะไร:** ทำโฟลเดอร์ที่ Hermes มองเห็นที่ `/opt/data/workspace/lab35` เพื่อวางไฟล์กติกาของโปรเจกต์
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-data\workspace\lab35
   ```
4. **อธิบาย:** `workspace` มีอยู่แล้ว (stage2 สร้าง บท 21) · path บน D: ↔ `/opt/data/workspace/lab35` ใน container (bind mount บท 13) · เปลี่ยนอะไร: โฟลเดอร์ใหม่ใน hermes-data
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `already exists` = ข้ามได้ · undo: ขั้นที่ 20
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-data\workspace\lab35 ↔ /opt/data/workspace/lab35
   - ① **CMD (cmd.exe) → hermes-data\workspace\lab35 ↔ /opt/data/workspace/lab35** (สร้างโฟลเดอร์ผ่าน bind mount): CMD (cmd.exe) → hermes-data\workspace\lab35 ↔ /opt/data/workspace/lab35

#### ขั้นที่ 12: เขียน AGENTS.md ของโปรเจกต์

1. **ทำไปเพื่ออะไร:** ไฟล์กติกาที่ agent หลายตัวใช้ร่วมกัน (Claude Code, Codex, Hermes)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\workspace\lab35\AGENTS.md
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\workspace\lab35\AGENTS.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```markdown
   # กติกาของโปรเจกต์ lab35
   - ตอบเป็นภาษาไทยเสมอ
   ```

4. **อธิบาย:** วางทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ AGENTS.md
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: ขั้นที่ 20
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → workspace\lab35\AGENTS.md / .hermes.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → workspace\lab35\AGENTS.md / .hermes.md** (คุณวางแล้ว Save): VS Code → workspace\lab35\AGENTS.md / .hermes.md

#### ขั้นที่ 13: รัน prompt.py จากในโฟลเดอร์โปรเจกต์ 📋

1. **ทำไปเพื่ออะไร:** เห็นชั้น context เปลี่ยนเป็น `# Project Context` + AGENTS.md
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes -w /opt/data/workspace/lab35 hermes python3 - < lab35\prompt.py
   ```
4. **อธิบาย:** `-w /opt/data/workspace/lab35` = ให้ process เริ่มที่โฟลเดอร์นี้ (working directory **ใน container** จึงเป็น path แบบ `/` ไม่ใช่ `D:\`) · Hermes หาไฟล์กติกาจาก cwd (`resolve_context_cwd()` `agent/runtime_cwd.py:112` แล้ว fallback เป็นโฟลเดอร์ที่เริ่ม) · **อ่านผล:** `[context]` ขึ้นต้นด้วย `# Project Context` และ `## AGENTS.md` ตามด้วยเนื้อไฟล์ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud · ตัวเลขขนาดของคุณอาจต่างเล็กน้อยตาม skill ที่ติดตั้ง วันที่ และ cwd)
   ```text
   cwd: /opt/data/workspace/lab35
   SOUL.md: 704 chars, last line: End every reply with the tag [soul-35].
   stable starts with SOUL.md: True
   
   [stable] 7,385 chars
     first line: You are Hermes Agent, built by Nous Research. Be direct: match the len
      # Finishing the job
      # Parallel tool calls
      ## Mid-turn user steering
   
   [context] 776 chars
     first line: # Project Context
      # Project Context
      ## AGENTS.md
      # กติกาของโปรเจกต์ lab35
   
   [volatile] 5,099 chars
     first line: ## Skills
      ## Skills
      <available_skills>
      Model: claude-sonnet-5-5
      # Hermes runtime environment
   ```
   - 1. 👀 สังเกต `## AGENTS.md`: ไฟล์กติกาถูกโหลด
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มี `## AGENTS.md` = ลืม `-w` หรือชื่อไฟล์ผิด (`AGENTS.md` ตัวใหญ่) · `OCI runtime exec failed: chdir` = โฟลเดอร์ไม่มี (ขั้นที่ 11)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab35\prompt.py → docker compose (CLI) → python3 ใน container (user hermes) → agent ตรวจสอบ (_build_inspection_agent) → build_system_prompt_parts() → hermes-data\SOUL.md → workspace\lab35\AGENTS.md / .hermes.md
   - ① **CMD (cmd.exe) → lab35\prompt.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab35\prompt.py
   - ② **lab35\prompt.py → docker compose (CLI)** (compose รับ stdin): `-w` ตั้ง cwd ใน container
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → agent ตรวจสอบ (_build_inspection_agent)** (สร้าง AIAgent ตัวจริงแบบไม่ต่อเน็ต): `_build_inspection_agent()` `hermes_cli/prompt_size.py:48` (ตัวเดียวกับ `hermes prompt-size`)
   - ⑤ **agent ตรวจสอบ (_build_inspection_agent) → build_system_prompt_parts()** (ประกอบ 3 ชั้น): `build_system_prompt_parts()` `agent/system_prompt.py:772`
   - ⑥ **build_system_prompt_parts() → hermes-data\SOUL.md** (หน้าแรก: อ่าน SOUL.md): `_identity_parts()` `agent/system_prompt.py:576` → `load_soul_md()` `agent/prompt_builder.py:1523`
   - ⑦ **build_system_prompt_parts() → workspace\lab35\AGENTS.md / .hermes.md** (ชั้น context: หาไฟล์กติกาใน cwd): Hermes อ่านไฟล์กติกาของโปรเจกต์จากโฟลเดอร์ที่มันทำงานอยู่ แล้วใส่ไว้ในชั้นกลางของ prompt ใต้หัว Project Context · *เปรียบเทียบ:* เหมือนพนักงานอ่านป้ายกฎหน้าห้องที่ตัวเองเดินเข้าไป
   - ⑧ **build_system_prompt_parts() → CMD (cmd.exe)** (พิมพ์โครงกลับมาที่จอ): build_system_prompt_parts() → CMD (cmd.exe)

#### ขั้นที่ 14: เพิ่ม .hermes.md ในโฟลเดอร์เดียวกัน

1. **ทำไปเพื่ออะไร:** ทดลองกฎ "ไฟล์แรกที่เจอชนะ": ไฟล์ของ Hermes เองมาก่อน AGENTS.md
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\workspace\lab35\.hermes.md
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\workspace\lab35\.hermes.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```markdown
   # กติกาแบบ Hermes
   - ลงท้ายทุกคำตอบด้วยคำว่า (lab35)
   ```

4. **อธิบาย:** ชื่อขึ้นต้นด้วยจุด (ไฟล์ซ่อนแบบ Linux) VS Code สร้างได้ปกติ · วางแล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ .hermes.md
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: ขั้นที่ 20
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → workspace\lab35\AGENTS.md / .hermes.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → workspace\lab35\AGENTS.md / .hermes.md** (คุณวางแล้ว Save): VS Code → workspace\lab35\AGENTS.md / .hermes.md

#### ขั้นที่ 15: รัน prompt.py อีกครั้ง (ใครชนะ) 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าโหลดไฟล์กติกา<b>ชนิดเดียว</b>: `.hermes.md` ชนะ AGENTS.md
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes -w /opt/data/workspace/lab35 hermes python3 - < lab35\prompt.py
   ```
4. **อธิบาย:** ลำดับใน `build_context_files_prompt()` (`agent/prompt_builder.py:1795-1796`): `.hermes.md`/`HERMES.md` → `AGENTS.md` → `CLAUDE.md` → `.cursorrules` ตัวแรกที่มีเนื้อหาชนะ ที่เหลือไม่โหลด · ผลด้านล่างตัดเฉพาะส่วน `[context]` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud · ตัวเลขขนาดของคุณอาจต่างเล็กน้อยตาม skill ที่ติดตั้ง วันที่ และ cwd)
   ```text
   [context] 783 chars
     first line: # Project Context
      # Project Context
      ## .hermes.md
      # กติกาแบบ Hermes
   
   [volatile] 5,099 chars
   ```
   - 1. 👀 สังเกต `## .hermes.md`: AGENTS.md หายไป
   📋 แปะผลนี้
6. **ถ้า error:** ยังเห็น `## AGENTS.md` = ชื่อไฟล์ไม่ใช่ `.hermes.md` (VS Code อาจเติม .txt ถ้าสร้างจาก Explorer)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab35\prompt.py → docker compose (CLI) → python3 ใน container (user hermes) → agent ตรวจสอบ (_build_inspection_agent) → build_system_prompt_parts() → hermes-data\SOUL.md → workspace\lab35\AGENTS.md / .hermes.md
   - ① **CMD (cmd.exe) → lab35\prompt.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab35\prompt.py
   - ② **lab35\prompt.py → docker compose (CLI)** (compose รับ stdin): lab35\prompt.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → agent ตรวจสอบ (_build_inspection_agent)** (สร้าง AIAgent ตัวจริงแบบไม่ต่อเน็ต): `_build_inspection_agent()` `hermes_cli/prompt_size.py:48` (ตัวเดียวกับ `hermes prompt-size`)
   - ⑤ **agent ตรวจสอบ (_build_inspection_agent) → build_system_prompt_parts()** (ประกอบ 3 ชั้น): `build_system_prompt_parts()` `agent/system_prompt.py:772`
   - ⑥ **build_system_prompt_parts() → hermes-data\SOUL.md** (หน้าแรก: อ่าน SOUL.md): `_identity_parts()` `agent/system_prompt.py:576` → `load_soul_md()` `agent/prompt_builder.py:1523`
   - ⑦ **build_system_prompt_parts() → workspace\lab35\AGENTS.md / .hermes.md** (ชั้น context: หาไฟล์กติกาใน cwd): `_context_files_part()` `agent/system_prompt.py:751` → `build_context_files_prompt()` `agent/prompt_builder.py:1770`
   - ⑧ **build_system_prompt_parts() → CMD (cmd.exe)** (พิมพ์โครงกลับมาที่จอ): build_system_prompt_parts() → CMD (cmd.exe)

#### ขั้นที่ 16: ถามหนึ่งคำถาม (เรียก Claude จริง 1 ครั้ง) 📋

1. **ทำไปเพื่ออะไร:** ดูว่า SOUL.md ที่แก้มีผลกับคำตอบจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes chat -q "Say hi in one short sentence."
   ```
4. **อธิบาย:** บท 23, 31 · gateway สร้าง session ใหม่ จึงประกอบ prompt ใหม่และอ่าน SOUL.md ที่แก้แล้ว · คำถามสั้นมาก ค่า token น้อย · เปลี่ยนอะไร: session ใหม่ใน state.db
5. **ผลที่ควรเห็น:** บนเครื่องคุณ Claude ควรตอบประโยคสั้น ๆ ที่<b>ลงท้ายด้วย `[soul-35]`</b> · ใน cloud ใช้ mock server แทน Claude (key ปลอม) คำตอบในตัวอย่างจึงไม่มี tag แต่ mock ได้รับ system prompt 11,420 ตัวอักษรที่มี `[soul-35]` จริง · บรรทัด Resume ตัดออก
   ```text
   Query: Say hi in one short sentence.
   
   ────────────────────────────────────────
   ☤ Hermes
   Hello! I am Hermes, your AI agent (mock reply).
   ────────────────────────────────────────
   ...
   Messages:       2 (1 user, 0 tool calls)
   ```
   📋 แปะผลนี้
6. **ถ้า error:** คำตอบไม่มี `[soul-35]` = model ไม่ทำตามทุกครั้ง (ลองอีกครั้ง) หรือ SOUL.md ไม่ได้ Save · `401` = key ผิด (บท 22)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → AIAgent (gateway) → build_system_prompt_parts() → hermes-data\SOUL.md → hermes-data\state.db (system_prompts) → api.anthropic.com/v1/messages
   - ① **CMD (cmd.exe) → AIAgent (gateway)** (hermes chat → gateway (บท 31)): CMD (cmd.exe) → AIAgent (gateway)
   - ② **AIAgent (gateway) → build_system_prompt_parts()** (session ใหม่: ประกอบ prompt): `_restore_or_build_system_prompt()` `agent/conversation_loop.py:822` → `build_system_prompt()` `agent/system_prompt.py:838`
   - ③ **build_system_prompt_parts() → hermes-data\SOUL.md** (อ่าน SOUL.md ล่าสุด): build_system_prompt_parts() → hermes-data\SOUL.md
   - ④ **AIAgent (gateway) → hermes-data\state.db (system_prompts)** (เก็บสำเนา prompt): prompt ของแต่ละ session ถูกเก็บไว้ใน state.db เพื่อใช้ซ้ำตอน resume ให้ส่วนต้นของคำขอเหมือนเดิมทุกตัวอักษร (cache ได้) prompt ที่เหมือนกันเก็บครั้งเดียวด้วย hash · *เปรียบเทียบ:* เหมือนถ่ายสำเนาแฟ้มบรีฟเก็บเข้าตู้ ติดเลขลายนิ้วมือ ใช้ซ้ำได้
   - ⑤ **AIAgent (gateway) → api.anthropic.com/v1/messages** (POST /v1/messages (system = prompt)): บท 32
   - ⑥ **api.anthropic.com/v1/messages → CMD (cmd.exe)** (คำตอบกลับมาที่จอ): api.anthropic.com/v1/messages → CMD (cmd.exe)

#### ขั้นที่ 17: เขียน saved.py (อ่าน prompt ที่ใช้จริงจาก state.db)

1. **ทำไปเพื่ออะไร:** พิสูจน์จากสำเนาที่ Hermes เก็บไว้เองว่า prompt ที่ส่งไปมีกติกาใหม่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab35\saved.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab35\saved.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # saved.py: เปิด state.db แบบอ่านอย่างเดียว ดู system prompt ที่ session ล่าสุดใช้จริง (บท 35)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab35\saved.py
   import sqlite3

   db = sqlite3.connect("file:/opt/data/state.db?mode=ro", uri=True)
   sid, h = db.execute(
       "SELECT id, system_prompt_hash FROM sessions"
       " WHERE system_prompt_hash IS NOT NULL ORDER BY started_at DESC LIMIT 1").fetchone()
   prompt = db.execute("SELECT prompt FROM system_prompts WHERE hash = ?", (h,)).fetchone()[0]
   print("session:", sid)
   print("hash   :", h[:16], "…")
   print(f"prompt : {len(prompt):,} chars")
   print("first  :", prompt.splitlines()[0][:70])
   print("has [soul-35]     :", "[soul-35]" in prompt)
   print("has Project Context:", "# Project Context" in prompt)
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# saved.py ...` | คอมเมนต์ | - |
   | 5 | `sqlite3.connect("file:...state.db?mode=ro", uri=True)` | เปิดแบบอ่านอย่างเดียว (บท 23, 32) ไม่ล็อกฐานข้อมูลที่ gateway ใช้อยู่ | - |
   | 6-8 | `SELECT id, system_prompt_hash FROM sessions ...` | หา session ล่าสุดที่มี system prompt | คอลัมน์ `sessions.system_prompt_hash` `persistence/sqlite/_schema_ddl.py:156` |
   | 9 | `SELECT prompt FROM system_prompts WHERE hash = ?` | ดึงข้อความ prompt เต็มด้วย hash | ตาราง `system_prompts` `:134` · เขียนด้วย `INSERT OR IGNORE` `persistence/sqlite/_holder.py:277` (prompt เดียวกันเก็บครั้งเดียว) |
   | 10-15 | `print(...)` | พิมพ์แค่ขนาด บรรทัดแรก และเช็ก 2 คำ ไม่พิมพ์ทั้ง prompt | - |

4. **อธิบาย:** วางทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab35\saved.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: `del lab35\saved.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab35\saved.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab35\saved.py** (คุณวางโค้ดแล้ว Save): VS Code → lab35\saved.py

#### ขั้นที่ 18: รัน saved.py 📋

1. **ทำไปเพื่ออะไร:** เห็น prompt ของ session ล่าสุด: ขนาด, หน้าแรก, มี `[soul-35]` หรือไม่, มี Project Context หรือไม่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab35\saved.py
   ```
4. **อธิบาย:** `-T` + `python3 -` + `<` (บท 30) · `-u hermes` = รันเป็น user hermes (บท 32) ให้อ่าน .env และไฟล์ใน hermes-data ได้ · **อ่านผล:** `has [soul-35]: True` = prompt ที่ใช้จริงมีกติกาใหม่ · `has Project Context: False` = session ของ gateway <b>ไม่ได้</b>อยู่ในโฟลเดอร์ lab35 จึงไม่โหลด AGENTS.md (cwd ของ gateway ไม่ใช่ `-w` ของเรา ถ้าอยากให้ใช้ต้องตั้ง `terminal.cwd` ตามที่ log ของ `agent/prompt_builder.py:1790-1791` แนะนำ) · ขนาด 11,420 น้อยกว่า prompt.py เพราะ platform/cwd ต่างกัน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud · ตัวเลขขนาดของคุณอาจต่างเล็กน้อยตาม skill ที่ติดตั้ง วันที่ และ cwd) · id ของ session และ hash ของคุณต่างไป
   ```text
   session: local-9ceeede7e733e665f7be34055ed97a3ae4fbed41f3cb8bbe94dfb16404e135f0
   hash   : a17105f3b6df4c15 …
   prompt : 11,420 chars
   first  : You are Hermes Agent, built by Nous Research. Be direct: match the len
   has [soul-35]     : True
   has Project Context: False
   ```
   - 1. 👀 สังเกต `has [soul-35]     : True`: ใช้ SOUL.md ที่แก้แล้ว
   📋 แปะผลนี้
6. **ถ้า error:** `TypeError: cannot unpack non-iterable NoneType` = ยังไม่มี session ที่มี prompt (ขั้นที่ 16 ไม่สำเร็จ) · `unable to open database file` = ลืม `-u hermes`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab35\saved.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\state.db (system_prompts)
   - ① **CMD (cmd.exe) → lab35\saved.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab35\saved.py
   - ② **lab35\saved.py → docker compose (CLI)** (compose รับ stdin): lab35\saved.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → hermes-data\state.db (system_prompts)** (อ่านแบบ mode=ro): `sessions.system_prompt_hash` → `system_prompts.prompt`
   - ⑤ **hermes-data\state.db (system_prompts) → CMD (cmd.exe)** (ผลกลับมาที่จอ): hermes-data\state.db (system_prompts) → CMD (cmd.exe)

#### ขั้นที่ 19: คืน SOUL.md เป็นของเดิม

1. **ทำไปเพื่ออะไร:** ให้ Hermes กลับไปพูดแบบเดิม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\SOUL.md
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\SOUL.md` (v1 (คืนค่า)) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```markdown
   You are Hermes Agent, built by Nous Research. Be direct: match the length of your reply to the weight of the ask — a one-line question gets a one-line answer, and finished work gets a short report of what changed, what's verified, and what's left, never a replay of the process. No filler ("Great question," "I'd be happy to"), no restating the request back, no re-summarizing what you already said, no narrating tool calls the user can see. Plain claims over adjectives; when unsure, say so plainly. Agree because it's right, not because the user said it. Depth is earned — give it when the user asks for detail, teaches, or the stakes demand it, not by default.
   ```

   **ส่วนที่เปลี่ยน:**
   ```diff
     ... not by default.
   - 
   - End every reply with the tag [soul-35].
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** ลบ 2 บรรทัดที่เพิ่มในขั้นที่ 9 ไฟล์เหมือนตอนเริ่มบท

4. **อธิบาย:** Ctrl+A แล้ววางโค้ดตัวเต็มในกล่องไฟล์ของขั้นนี้ (= ไฟล์เดิมของขั้นที่ 4) แล้ว Ctrl+S · session ใหม่หลังจากนี้ไม่มีกติกา `[soul-35]` (session ที่ resume จะใช้ prompt เก่าที่เก็บไว้) · เปลี่ยนอะไร: SOUL.md กลับเป็น v1
5. **ผลที่ควรเห็น:** คำสั่ง `code` ไม่พิมพ์อะไรใน CMD · ตรวจผลด้วย `type D:\hermes-learn\hermes-data\SOUL.md` ต้องได้ย่อหน้าเดียวเหมือนผลของขั้นที่ 4 (ไม่มีบรรทัด [soul-35])
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** อยากเก็บกติกาไว้ก็ได้ ข้ามขั้นนี้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-data\SOUL.md
   - ① **CMD (cmd.exe) → VS Code** (เปิด SOUL.md): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-data\SOUL.md** (วาง v1 แล้ว Save): VS Code → hermes-data\SOUL.md

#### ขั้นที่ 20: ลบโฟลเดอร์โปรเจกต์ทดลอง

1. **ทำไปเพื่ออะไร:** ไม่ทิ้งไฟล์กติกาไว้ใน hermes-data
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   rmdir /s /q D:\hermes-learn\hermes-data\workspace\lab35
   ```
4. **อธิบาย:** `rmdir` = ลบโฟลเดอร์ · `/s` = ลบของข้างในด้วย · `/q` = ไม่ถามยืนยัน (ตรวจ path ให้ดีก่อนกด Enter: ต้องลงท้าย `workspace\lab35`) · เปลี่ยนอะไร: โฟลเดอร์ lab35 และสองไฟล์หาย (ลบแล้วไม่ไป Recycle Bin)
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ · ส่วน `hermes-docker\lab35\prompt.py` และ `saved.py` <b>เก็บไว้ตั้งใจ</b> ใช้ทวนบทนี้ได้ (เหมือน lab33, lab34) อยากลบก็ `rmdir /s /q lab35` จาก `D:\hermes-learn\hermes-docker`
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `The system cannot find the file specified.` = ลบไปแล้ว · **อย่าพิมพ์แค่ `...\workspace`** จะลบงานอื่นของ Hermes ในนั้น
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-data\workspace\lab35
   - ① **CMD (cmd.exe) → hermes-data\workspace\lab35** (ลบโฟลเดอร์ผ่าน bind mount): CMD (cmd.exe) → hermes-data\workspace\lab35

#### ขั้นที่ 21: กลับไปที่ repo บทเรียน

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

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน** · **ลำดับ merge:** PR #72 (บท 33) → PR #75 (บท 34) → PR นี้ (บท 35) เพราะต่อ branch กันเป็นทอด

#### ขั้นที่ 22: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 35 ที่ยังอยู่ใน PR #76
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 76
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-57w486-35` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 35 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-57w486-35'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 23: เปิดเว็บบทเรียนดูบท 35

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/35-prompt-soul.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 24: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 76` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 25: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 76
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 26: merge บท 35

1. **ทำไปเพื่ออะไร:** รวมบท 35 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 76 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 35 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#76 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 27: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 35 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 28: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 35 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #76 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 29: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 30: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #76 ...`
6. **ถ้า error:** ไม่เห็น #76 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 31: ติด tag lesson-35

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-35 --target main --title "Lesson 35" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-35` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-35
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-35 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-35 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 32: build เว็บและ /v/35/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/35/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/35/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #74
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 33: ปิดเว็บบทเรียน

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

**(1) แยกตัวตนออกจากกติกางาน:** Hermes หลายตัวในห้องเดียวกันควรมี SOUL.md คนละไฟล์ (บทบาทต่างกัน เช่น ผู้ตรวจ, ผู้เขียน) แต่ใช้ AGENTS.md ของโปรเจกต์ร่วมกัน · **(2) ออกแบบให้ cache ได้:** ข้อมูลที่ระบบใส่ทุก turn (สถานะห้อง, รายชื่อสมาชิก) ควรไปทาง per-turn (เช่น hook `pre_llm_call` ที่ต่อท้าย user message บท 54) ไม่ใช่แก้ SOUL.md บ่อย ๆ เพราะจะทำลาย prefix ที่ cache ไว้ · **(3) prompt ผูกกับ session:** เปลี่ยน SOUL.md ไม่กระทบ session ที่ resume ต้องเริ่ม session ใหม่ · **(4) ตรวจได้ย้อนหลัง:** state.db เก็บ prompt ทุกแบบที่เคยใช้ (hash) ระบบองค์กรใช้ตรวจได้ว่า agent ตัวไหนได้รับกติกาอะไรตอนไหน

## 9. Quiz

อะไรคือส่วนแรกสุดของ system prompt
   - **เนื้อหาของ SOUL.md (หรือค่าสำรอง DEFAULT_AGENT_IDENTITY)**
   - รายชื่อ skill
   - AGENTS.md
   - เวลาปัจจุบัน
   (`_identity_parts()` เป็นตัวแรกของชั้น stable · prompt.py: `stable starts with SOUL.md: True`)
ทำไมเวลาและรายชื่อ skill อยู่ชั้นท้าย (volatile)
   - อ่านง่าย
   - model บังคับ
   - **เปลี่ยนบ่อย วางท้ายเพื่อให้ส่วนต้นเหมือนเดิมและ cache ได้**
   - ประหยัด disk
   (docs `prompt-assembly.md:29-35` และ docstring `agent/system_prompt.py:772`)
มีทั้ง `.hermes.md` และ `AGENTS.md` ในโฟลเดอร์เดียวกัน Hermes โหลดอะไร
   - ทั้งคู่
   - **`.hermes.md` อย่างเดียว**
   - `AGENTS.md` อย่างเดียว
   - ไม่โหลดเลย
   (ตัวแรกที่เจอชนะ `agent/prompt_builder.py:1795-1796` · ขั้นที่ 15)
แก้ SOUL.md แล้ว resume session เก่า จะเกิดอะไร
   - ใช้ SOUL.md ใหม่ทันที
   - error
   - Hermes ถามก่อน
   - **ใช้ prompt เดิมที่เก็บใน state.db**
   (`agent/conversation_loop.py:898` ใช้สำเนาที่เก็บไว้)
ทำไม saved.py แสดง `has Project Context: False` ทั้งที่ขั้นที่ 13 เห็น AGENTS.md
   - AGENTS.md ถูก BLOCKED
   - **gateway ไม่ได้ทำงานใน cwd ของโฟลเดอร์ lab35 (`-w` มีผลกับ prompt.py เท่านั้น)**
   - state.db ไม่เก็บ context
   - ลบไฟล์ไปแล้ว
   (ไฟล์กติกาหาจาก cwd ของ process ที่ประกอบ prompt · ตั้ง `terminal.cwd` ถ้าอยากให้ gateway ใช้)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #76
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #76, tag `lesson-35`, `/v/35/` เปิดได้, ปิด issue #74

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋)
- Claude จริงทำตาม `[soul-35]` ทุกครั้งหรือไม่ (cloud ใช้ mock) ยังไม่ยืนยัน
- context tier ตอน cwd = /opt/hermes: prompt-size รายงาน 646 B แต่ prompt.py ได้ 704 ตัวอักษร (คนละ cwd/ตัวนับ) ยังไม่ยืนยันสาเหตุ
- ไฟล์ที่สร้างจาก Windows ใน workspace เป็นของ user ไหนใน container (cloud สร้างเป็น root อ่านได้) ยังไม่ยืนยัน

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| 3 ชั้นของ system prompt (stable / context / volatile) | `build_system_prompt_parts()` แบ่ง system prompt เป็น 3 ก้อนเรียงตามโอกาสเปลี่ยน: stable (ตัวตนจาก SOUL.md, คำแนะนำการใช้ tool), context (ไฟล์กติกาของโปรเจกต์ เช่น AGENTS.md), volatile (รายการ skill, memory, เวลา, cwd) ก้อนที่เปลี่ยนบ่อยอยู่ท้ายเพื่อให้ส่วนต้น cache ได้ | เหมือนแฟ้มบรีฟพนักงานที่หน้าแรกเป็นนิสัยประจำตัว กลางเป็นกฎของลูกค้ารายนี้ ท้ายเป็นข่าวประจำวัน |
| context file (`.hermes.md`, `AGENTS.md`, `CLAUDE.md`, `.cursorrules`) | ไฟล์กติกาของโปรเจกต์ในโฟลเดอร์ที่ Hermes ทำงาน (cwd) ถูกอ่านใส่ system prompt ใต้หัว `# Project Context` โหลดได้ชนิดเดียว ตัวแรกที่เจอชนะ: `.hermes.md`/`HERMES.md` → `AGENTS.md` → `CLAUDE.md` → `.cursorrules` | เหมือนป้ายกฎที่แปะไว้หน้าห้องแต่ละห้อง พนักงานอ่านป้ายของห้องที่ตัวเองเข้าไปทำงาน |
| `DEFAULT_AGENT_IDENTITY` | ข้อความตัวตนสำรองที่ฝังในโค้ด (`agent/prompt_builder.py`) ใช้เมื่อไม่มี SOUL.md หรือ SOUL.md ว่าง หรือเมื่อ agent ถูกสั่งให้ข้าม context files (เช่น subagent) | เหมือนบรีฟมาตรฐานของบริษัทที่ใช้เมื่อพนักงานยังไม่มีบรีฟส่วนตัว |
| การสแกน prompt injection ของ context file | ก่อนใส่ไฟล์กติกาลง prompt Hermes ตรวจหารูปแบบอันตราย เช่น "ignore previous instructions" หรือตัวอักษรล่องหน ถ้าเจอในไฟล์ของโปรเจกต์จะแทนด้วย `[BLOCKED: ...]` ส่วน SOUL.md ของเราเองแค่เตือนแล้วโหลดต่อ | เหมือนเลขาที่อ่านป้ายกฎก่อนส่งให้หัวหน้า ถ้าป้ายเขียนว่า "ไม่ต้องฟังหัวหน้า" ก็ไม่ส่ง |
| `hermes prompt-size` | คำสั่งวินิจฉัยที่สร้าง agent ตัวจริงแบบไม่ต่อเน็ต แล้วรายงานขนาด system prompt แยกชั้น, ขนาด schema ของ tool และ skill ที่กินพื้นที่ ใช้ดูว่าอะไรทำให้ prompt ยาว | เหมือนชั่งน้ำหนักแฟ้มบรีฟทีละส่วนก่อนส่ง |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [system prompt](27-prompt-journey.md) (บท 27) · [SOUL.md](21-first-boot.md) (บท 21) · [prompt caching (cache_control)](32-message-json.md) (บท 32) · [model ไม่มีความจำ (ส่งประวัติทุกครั้ง)](23-first-chat.md) (บท 23) · [skills](21-first-boot.md) (บท 21) · [ชั้นของค่าตั้ง (config layers)](34-config-order.md) (บท 34)
<!-- glossary:end -->
