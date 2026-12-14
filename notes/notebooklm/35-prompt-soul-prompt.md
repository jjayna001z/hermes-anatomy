# บท 35: prompt ทำคลิปสรุปด้วย NotebookLM

prompt นี้ทำเฉพาะสำหรับบท 35 (การประกอบ prompt และ SOUL.md) ใช้ตัวละคร ขั้นตอน คำสั่ง ไฟล์ log และ error ของบทนี้จริง

## วิธีใช้

1. เปิด NotebookLM แล้วสร้าง notebook ใหม่
2. เพิ่มแหล่งข้อมูลเป็นไฟล์ `D:\hermes-learn\hermes-anatomy\notes\35-prompt-soul.md` (อัปโหลดไฟล์) เพียงไฟล์เดียว ไฟล์นี้ไม่มี key หรือรหัสผ่านจริง
3. ใน Studio เลือก Video Overview → กดปุ่มปรับแต่ง แล้ววาง prompt ด้านล่างทั้งก้อน
4. ดูคลิปแล้วเช็กว่าไม่มีค่า key / รหัสผ่านขึ้นจอ ถ้ามีให้สร้างใหม่

prompt ยาว 5,103 ตัวอักษร ถ้าช่องปรับแต่งรับไม่หมด ให้ตัดหัวข้อ "คำศัพท์" และ "ปิดท้าย" ออกก่อน

## Prompt

```text
สร้าง Video Overview ภาษาไทย ยาว 10-15 นาที สำหรับผู้เริ่มต้นที่ไม่เคยใช้ terminal, Git หรือ Docker มาก่อน
สรุป "การประกอบ prompt และ SOUL.md" (บท 35 ของคอร์ส Hermes Anatomy) โดยใช้เฉพาะเนื้อหาในแหล่งข้อมูลที่แนบ ห้ามเติมข้อมูลจากที่อื่น
พากย์ภาษาไทย ศัพท์เทคนิค ชื่อไฟล์ และคำสั่ง อ่านเป็นภาษาอังกฤษ

## เรื่องเปรียบเทียบของบทนี้ (ใช้เรื่องเดียวตลอดคลิป)
ร้านอาหาร (ต่อจากบท 34): แฟ้มบรีฟพนักงานเสิร์ฟ: ทุกครั้งที่พนักงานเข้ากะใหม่ (session ใหม่) ผู้จัดการ (`build_system_prompt_parts`) เย็บแฟ้มใหม่ 3 ส่วน: หน้าแรกเป็นบรีฟนิสัยประจำตัว (`hermes-data\SOUL.md`) ต่อด้วยระเบียบบริษัท (stable) · กลางแฟ้มเป็นป้ายคำขอพิเศษของโต๊ะ (context: `.hermes.md` → `AGENTS.md` → `CLAUDE.md` → `.cursorrules` ป้ายแรกที่เจอชนะ) · ท้ายแฟ้มเป็นเมนูวันนี้ (volatile: skills, memory, เวลา, cwd) · เย็บเสร็จถ่ายสำเนาเก็บตู้ (`state.db` ตาราง `system_prompts`) ติดเลขลายนิ้วมือ (hash) แล้วส่งให้พนักงาน (ช่อง `system` ของคำขอ) · พนักงานที่กลับมาทำงานเดิม (resume) ใช้สำเนาเดิม

ตาราง "ในเรื่อง ↔ ของจริง" (แสดงเป็นภาพแรกหลังเปิดเรื่อง และแสดงซ้ำตอนสรุป):
- บรีฟนิสัย ↔ `hermes-data\SOUL.md` อ่านด้วย `load_soul_md()` (`agent/prompt_builder.py:1523`) ค่าสำรอง `DEFAULT_AGENT_IDENTITY` (`:160`)
- ผู้จัดการ ↔ `build_system_prompt_parts()` (`agent/system_prompt.py:772`) และ `build_system_prompt()` (`:838`)
- ป้ายคำขอพิเศษของโต๊ะ ↔ `build_context_files_prompt()` (`agent/prompt_builder.py:1770`) ตัวแรกชนะ `:1795-1796`
- เครื่องสแกนของแปลกปลอม ↔ `_scan_context_content()` (`agent/prompt_builder.py:84`)
- ห้องตัวอย่าง ↔ `hermes prompt-size` (`_build_inspection_agent`, `hermes_cli/prompt_size.py:49`)
- ตู้สำเนา ↔ `INSERT OR IGNORE INTO system_prompts` (`persistence/sqlite/_holder.py:277`), resume `agent/conversation_loop.py:898`

จุดที่เรื่องเปรียบเทียบไม่เหมือนของจริง (ต้องพูดในคลิป):
- ขั้นที่ 16 เรียก Claude จริง 1 ครั้ง (`hermes chat -q`)
- prompt ถูกประกอบต่อ session ไม่ใช่ต่อข้อความ
- ไฟล์กติกาใช้ไฟล์เดียว (ตัวแรกที่เจอ) ไม่ได้รวมทุกไฟล์

## ภาพรวมแบบชั้น (ฉากที่ 2)
วาดซ้อนกัน 4 ชั้น: Windows (CMD, เบราว์เซอร์, D:\hermes-learn) → Docker Desktop (WSL2) → container → โฟลเดอร์ D:\hermes-learn\hermes-data ที่ bind mount กับ /opt/data
ไฮไลต์: CMD → container → python3 (prompt.py) → `SOUL.md` + ไฟล์กติกาใน `workspace\lab35` → 3 ชั้น → `state.db` บน D: → Claude

## ลำดับฉากหลัก (เล่าตามลำดับนี้ ทุกข้อเป็นจอแบ่งครึ่ง)
1. เตรียม: `cd /d D:\hermes-learn\hermes-docker`, `chcp 65001`, `docker compose up -d`, `type ..\hermes-data\SOUL.md`
2. `hermes prompt-size`: stable 7.2 KB / context 0.6 KB / volatile 5.0 KB
3. เขียน `lab35\prompt.py` แล้วรัน: stable เริ่มด้วย SOUL.md
4. เพิ่มบรรทัด `End every reply with the tag [soul-35].` ใน SOUL.md → รัน: SOUL 704 ตัวอักษร
5. สร้าง `workspace\lab35\AGENTS.md` → รันด้วย `-w` → `## AGENTS.md` · เพิ่ม `.hermes.md` → `## .hermes.md` ชนะ
6. `hermes chat -q` → คำตอบลงท้าย `[soul-35]` · `saved.py` อ่าน prompt จาก state.db · คืน SOUL.md และลบ workspace\lab35

## ไฟล์ที่ต้องโชว์ก่อน/หลัง
- `lab35\prompt.py` และ `lab35\saved.py`: แสดงเต็ม
- SOUL.md ก่อน/หลัง (diff 1 บรรทัด)
- ผล prompt.py 3 ครั้งเรียงคู่ (ไม่มีไฟล์กติกา / AGENTS.md / .hermes.md)

## บรรทัด log ที่ต้องขึ้นจอ (ไฮไลต์คำสำคัญ)
ผล prompt.py: `[context] 776 chars` + `## AGENTS.md` แล้ว `[context] 783 chars` + `## .hermes.md` · saved.py: `has [soul-35] : True`

## การ์ด error ของบทนี้
`PermissionError` (ลืม `-u hermes`), `the input device is not a TTY` (ลืม `-T`), context ไม่เปลี่ยน (ลืม `-w`), SOUL.md แก้แล้วไม่มีผลกับ session ที่ resume

## วิธีเล่าทุกขั้น
- ทุกขั้นและทุกขั้นย่อยเป็นจอแบ่งครึ่ง: ซ้าย "ในเรื่อง" ขวา "เรื่องจริง" ปิดท้ายด้วยประโยค "ในเรื่อง X คือของจริง Y และมันทำ Z"
- ทุกคำสั่งแสดงเป็นการ์ด: ป้าย shell ([CMD] / [Container] / [เบราว์เซอร์]), โฟลเดอร์ที่ต้องอยู่, คำสั่งเต็ม, แยกความหมายทีละท่อน, ผลที่ควรเห็น, และ "เปลี่ยนอะไรบนเครื่อง"
- ไฟล์ที่ถูกแก้ แสดงเนื้อไฟล์และไฮไลต์บล็อกที่เปลี่ยน พร้อมฉากก่อน/หลัง
- ทุก error แสดงเป็นการ์ด: ข้อความ error, สาเหตุ, วิธีแก้, วิธีย้อนกลับ (undo)

## ข้อความบนจอ (บังคับ)
- ทุกภาพมีชื่อภาพ, ทุกตัวละครและกล่องมีป้ายทั้งชื่อในเรื่องและชื่อจริง, ทุกลูกศรมีป้ายว่าส่งอะไร
- คำบรรยายอยู่ใต้ภาพ, ห้ามมีภาพที่ไม่มีป้าย, ข้อความบนจอตรงกับเสียงพากย์
- ห้ามมีฉากที่เล่าแต่เรื่องเปรียบเทียบโดยไม่โยงกลับไปของจริง

## ความปลอดภัย (บังคับ)
- ห้ามแสดง API key, รหัสผ่าน, secret หรือค่าใด ๆ ในไฟล์ .env ถ้าต้องโชว์ให้แทนด้วย •••• (แสดงได้แค่ชื่อตัวแปร)
- ขั้นที่ 16 เรียก Claude จริง 1 ครั้ง (เสียเงินเล็กน้อย)
- ไฟล์กติกาถูกสแกน injection ก่อนใส่ prompt · อย่าเอาไฟล์จากคนอื่นมาวางใน workspace โดยไม่อ่าน
- คืน SOUL.md เป็นของเดิมท้ายบท

## คำศัพท์ (ช่วงท้าย อย่างน้อย 10 คำ ตามรายการนี้)
system prompt, ชั้น stable/context/volatile, `SOUL.md`, `DEFAULT_AGENT_IDENTITY`, context file, cwd, prompt injection, `system_prompts`, hash, prompt caching
แต่ละคำแสดง: คำอังกฤษ, คำอ่านภาษาไทย, ประโยคง่าย 1 ประโยค, ภาพเปรียบเทียบ, ความหมายจริงในบทนี้, ตัวอย่างจริงจากบท (คำสั่งหรือไฟล์), และคู่ที่มักสับสน

## ปิดท้าย
- checklist สิ่งที่ผู้เรียนทำได้หลังจบบท:
  - บอก 3 ชั้นได้
  - ชี้ได้ว่า SOUL.md เป็นหน้าแรก
  - อธิบาย "ไฟล์กติกาตัวแรกชนะ"
  - หา prompt จริงใน state.db
- ภาพสุดท้าย: ภาพรวมชั้นจากฉากที่ 2 ซ้อนด้วยตัวละครจากเรื่องเปรียบเทียบ ทุกตัวมีป้ายชื่อจริง
```
