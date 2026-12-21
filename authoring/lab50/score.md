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
