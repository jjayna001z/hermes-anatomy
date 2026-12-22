# ให้คะแนนผลทดลองบท 54: hooks และ plugins

วันที่ทดลอง: ____ · โมเดล: ____ (ดูใน `hermes-data\config.yaml` หัวข้อ model)

## ก. เฉลยให้ติ๊ก (ติ๊ก [x] ข้อที่ผลของคุณตรง)

ส่วน gateway hook (ดูจาก events.jsonl)
- [ ] H1 หลัง restart มีบรรทัด `Loaded hook 'lab54-bell'` ใน log ของ container
- [ ] H2 events.jsonl มี `gateway:startup` 1 แถว และมี `agent:start` กับ `agent:end` อย่างละ 4 แถว (4 งานของบทนี้)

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

ส่วน token, log และเก็บกวาด
- [ ] T1 q2 ใช้ prompt รวม (ช่อง `tokens.input`) มากกว่า q1 · ส่วนต่าง ____ token
- [ ] L1 agent.log มีทั้ง `not allowlisted` (s3) และ `shell hook registered` (s4)
- [ ] L2 tools.jsonl มีแถว `read_file` ที่ status เป็น `ok` 1 แถว และ `blocked` 1 แถว
- [ ] Z1 เก็บกวาดแล้ว: `hooks list` ว่าง และไม่มีโฟลเดอร์ lab54-bell กับ lab54-shop

คะแนนเฉลย: ____ / 14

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
