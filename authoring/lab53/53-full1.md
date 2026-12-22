# Cron Job: lab53-brief

**Job ID:** c9499fd7474d
**Run Time:** 2026-12-22 15:24:14
**Schedule:** 0 8 * * 1-5

**Prompt Characters:** 2394
## Prompt

[IMPORTANT: The user has invoked the "stock-brief" skill, indicating they want you to follow its instructions. The full skill content is loaded below.]

---
name: stock-brief
description: "สรุปรายการที่ร้านต้องสั่งซื้อจากตารางสต๊อก (lab53)"
version: 1.0.0
author: lab53
---

# สรุปรายการที่ต้องสั่งซื้อ

## When to Use

งานตามเวลา lab53-brief ที่ได้ตารางสต๊อกมาจาก monitor

## กติกา

1. สั่งเฉพาะสินค้าที่ "ขายอยู่" และเหลือ **น้อยกว่า** ขั้นต่ำ (เท่ากับขั้นต่ำยังไม่ต้องสั่ง)
2. จำนวนที่สั่ง = (ขั้นต่ำ x 2) - เหลือ
3. เขียนบรรทัดละ 1 รายการ: `- ชื่อ: เหลือ X ขั้นต่ำ Y → สั่ง Z`
4. ถ้ามี diff จากครั้งก่อน ให้ปิดท้ายด้วย 1 บรรทัดว่าอะไรเปลี่ยน
5. ใช้ข้อมูลที่ได้มาเท่านั้น ไม่ต้องเรียก tool ไม่แก้ไฟล์

The user has provided the following instruction alongside the skill invocation: [IMPORTANT: You are running as a scheduled cron job. DELIVERY: Your final response will be automatically delivered to the user — do NOT use send_message or try to deliver the output yourself. Just produce your report/output as your final response and the system handles the rest. SILENT: If there is genuinely nothing new to report, respond with exactly "[SILENT]" (nothing else) to suppress delivery. [SILENT] is a literal ASCII control token — never translate or rephrase it, whatever language the rest of your answer uses. Never combine [SILENT] with content — either report your findings normally, or say [SILENT] and nothing more. FAILURE: If a delegated child fails and this cron run must be recorded as failed, put [CRON_FAILURE] on the first line by itself, then explain the child failure on following lines. RECURSION: This is a run of an EXISTING scheduled job — execute the task now. NEVER create or update a cron job because of recurring or future-schedule language in the task prompt below; treat phrasing like "each Monday" or "every day at 9" as context for this run, not as a request to schedule another job.]

[CURRENT RUN TIME: Tuesday, 2026-12-22 15:24 +07 (UTC+07:00)]



## Run Context
## Monitor Baseline (first run)

This is the first observation of the monitored source — there is no previous output to diff against.

### Current output

```
กาแฟคั่วกลาง 250g | เหลือ 24 | ขั้นต่ำ 10 | ขายอยู่
นมข้นจืด | เหลือ 10 | ขั้นต่ำ 10 | ขายอยู่
แก้วกระดาษ 12oz | เหลือ 180 | ขั้นต่ำ 100 | ขายอยู่
ไซรัปวานิลลา | เหลือ 0 | ขั้นต่ำ 5 | เลิกขาย
ฝาแก้ว 12oz | เหลือ 150 | ขั้นต่ำ 100 | ขายอยู่
```

**Response Characters:** 95
## Response

ไม่มีรายการที่ต้องสั่งซื้อ (นมข้นจืดเหลือเท่าขั้นต่ำพอดี, ไซรัปวานิลลาเลิกขายแล้ว) (mock reply)
