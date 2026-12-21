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
