---
name: บทเรียน (lesson)
about: หนึ่งบทเรียน = หนึ่ง issue = หนึ่ง PR
title: "บท NN: <ชื่อบท>"
labels: ["lesson"]
---

<!--
ติด label เพิ่ม: phase:N, anatomy:<component>, shell:cmd / shell:powershell / shell:container
เลือก Milestone ตาม phase
ถ้าหัวข้อใหญ่ ให้แตกเป็น sub-issue ห้ามรวบหลายเรื่องไว้ใน issue เดียว
ห้ามใส่ API key หรือ secret ใด ๆ ใน issue นี้
-->

## เป้าหมาย
<!-- จบบทนี้แล้วผู้เรียนทำอะไรได้ / เข้าใจอะไร (2-4 ข้อ) -->

## ความรู้ที่ต้องมีก่อน
<!-- ลิงก์ไปบทก่อนหน้า เช่น #NN -->

## ไฟล์ที่ต้องอ่าน
<!-- path:line ที่ commit ที่ปักหมุด a6d60eda พร้อมชื่อฟังก์ชัน ถ้ายืนยันไม่ได้ให้เขียน "ยังไม่ยืนยัน" -->

## ขั้นตอนบนเครื่องผู้เรียน
<!--
ทุกขั้นต้องมีครบ 6 ส่วน:
1. ทำไปเพื่ออะไร (หนึ่งประโยค)
2. เปิดที่ไหน: [CMD] / [PowerShell] / [Container] / [Docker Desktop UI] / [เบราว์เซอร์] + โฟลเดอร์ที่ต้องอยู่
3. คำสั่ง: code block ทีละคำสั่ง
4. อธิบายทีละส่วน: คำสั่งหลัก, flag, path
5. ผลที่ควรเห็น
6. ถ้า error: สาเหตุ วิธีแก้ และวิธีย้อนกลับ (undo)
คำสั่งที่ยังไม่ได้รันบนเครื่องจริงให้ติดป้าย "ยังไม่ได้ทดสอบบน Windows"
-->

### ขั้นที่ 1: <ชื่อขั้น>
**ทำไปเพื่ออะไร:**

**เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn`

**คำสั่ง:**
```cmd
```

**อธิบายทีละส่วน:**

**ผลที่ควรเห็น:**

**ถ้า error:**

## Checklist ย่อย
- [ ]

## แผนภาพ
```mermaid
flowchart LR
```

## ขั้นตอน GitHub ท้ายบท
<!-- gh pr list / gh pr view / gh pr checkout / gh pr merge / git switch main / git pull / git submodule update --init / git tag / git status -->

## คำศัพท์ที่ควรรู้
<!--
คำที่ใหม่หรือสำคัญในบทนี้ (อย่างน้อย 3 คำ) แต่ละคำมี: ความหมายแบบภาษาง่าย + ภาพเปรียบเทียบในชีวิตประจำวัน
คำที่บทก่อนอธิบายแล้วไม่ต้องเขียนซ้ำ ให้อ้างกลับบทเดิม
ใส่ใน site/data/glossary.json แล้วรัน docker compose run --rm glossary
-->
| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
|  |  |  |

คำที่เคยอธิบายแล้ว:

## คำถามค้าง

## Definition of Done
- [ ] notes/NN-slug.md เขียนครบตามรูปแบบ 6 ส่วน
- [ ] หน้าเว็บ site/lessons/NN-slug.html มีแผนที่ anatomy, data-flow animation, ตาราง data shape, code walkthrough, hands-on, checklist, quiz
- [ ] หัวข้อ "คำศัพท์ที่ควรรู้" ท้ายบท (glossary.json + `docker compose run --rm glossary`) ทั้งหน้าเว็บและ notes
- [ ] ทุกข้อความที่อ้างโค้ดมี path:line ที่ commit ที่ปักหมุด
- [ ] subagent ตรวจ (ก) อ้างอิงโค้ด (ข) คำสั่ง/shell (ค) ไม่มี secret
- [ ] `docker compose run --rm build` ผ่าน
- [ ] CHANGELOG.md และ site/data/lessons.json อัปเดต
- [ ] PR เปิดแล้ว ผู้เรียน merge แล้ว ติด tag lesson-NN และ /v/NN/ เปิดได้
