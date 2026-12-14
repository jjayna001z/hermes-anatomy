# บท 34: prompt ทำคลิปสรุปด้วย NotebookLM

prompt นี้ทำเฉพาะสำหรับบท 34 (config.yaml และลำดับค่า) ใช้ตัวละคร ขั้นตอน คำสั่ง ไฟล์ log และ error ของบทนี้จริง

## วิธีใช้

1. เปิด NotebookLM แล้วสร้าง notebook ใหม่
2. เพิ่มแหล่งข้อมูลเป็นไฟล์ `D:\hermes-learn\hermes-anatomy\notes\34-config-order.md` (อัปโหลดไฟล์) เพียงไฟล์เดียว ไฟล์นี้ไม่มี key หรือรหัสผ่านจริง
3. ใน Studio เลือก Video Overview → กดปุ่มปรับแต่ง แล้ววาง prompt ด้านล่างทั้งก้อน
4. ดูคลิปแล้วเช็กว่าไม่มีค่า key / รหัสผ่านขึ้นจอ ถ้ามีให้สร้างใหม่

prompt ยาว 5,306 ตัวอักษร ถ้าช่องปรับแต่งรับไม่หมด ให้ตัดหัวข้อ "คำศัพท์" และ "ปิดท้าย" ออกก่อน

## Prompt

```text
สร้าง Video Overview ภาษาไทย ยาว 10-15 นาที สำหรับผู้เริ่มต้นที่ไม่เคยใช้ terminal, Git หรือ Docker มาก่อน
สรุป "config.yaml และลำดับค่า" (บท 34 ของคอร์ส Hermes Anatomy) โดยใช้เฉพาะเนื้อหาในแหล่งข้อมูลที่แนบ ห้ามเติมข้อมูลจากที่อื่น
พากย์ภาษาไทย ศัพท์เทคนิค ชื่อไฟล์ และคำสั่ง อ่านเป็นภาษาอังกฤษ

## เรื่องเปรียบเทียบของบทนี้ (ใช้เรื่องเดียวตลอดคลิป)
ร้านอาหาร (ต่อจากบท 33): คำสั่งเรื่องเดียว "ต้มนานกี่นาที" (`terminal.timeout`) เขียนไว้ได้หลายที่: สูตรมาตรฐานของสำนักงานใหญ่ (`DEFAULT_CONFIG` = 180), โน้ตที่เจ้าของตึกแปะหน้าประตู (environment ของ compose = 111), โน้ตในลิ้นชัก (`hermes-data\.env` = 60) และกระดานผู้จัดการ (`hermes-data\config.yaml` = 180) · ทุกเช้าคนเปิดลิ้นชัก (`load_hermes_dotenv`) เอาโน้ตในลิ้นชักทับโน้ตหน้าประตู แล้วผู้จัดการ (สะพาน terminal.*) เดินมาเป็นคนสุดท้าย เขียนทับตามกระดานเฉพาะเรื่องที่กระดานเขียนไว้ พ่อครัว (terminal tool) ทำตามโน้ตใบสุดท้าย · คนที่ถามแค่กระดาน (`hermes config get`) ไม่เห็นลิ้นชัก

ตาราง "ในเรื่อง ↔ ของจริง" (แสดงเป็นภาพแรกหลังเปิดเรื่อง และแสดงซ้ำตอนสรุป):
- สูตรสำนักงานใหญ่ ↔ `DEFAULT_CONFIG` (`hermes_cli/config_defaults.py:22`, timeout `:302`)
- โน้ตหน้าประตู ↔ `environment:` ใน `compose.order.yaml` (`TERMINAL_TIMEOUT: "111"`)
- โน้ตในลิ้นชัก ↔ `hermes-data\.env` บรรทัด `TERMINAL_TIMEOUT=60` (seed จาก `.env.example:248`)
- กระดานผู้จัดการ ↔ `hermes-data\config.yaml` `terminal:` → `timeout: 180`
- คนเปิดลิ้นชัก ↔ `load_hermes_dotenv()` (`hermes_cli/env_loader.py:986`, override `:1063`)
- ผู้จัดการคนสุดท้าย ↔ `apply_terminal_config_to_env()` (`hermes_cli/config.py:1994`) เรียกจาก `:1127`
- พ่อครัว ↔ `_get_env_config()` (`tools/terminal_tool.py:930`)

จุดที่เรื่องเปรียบเทียบไม่เหมือนของจริง (ต้องพูดในคลิป):
- ไม่มีขั้นไหนเรียก Claude ทั้งบทเป็นการอ่านค่า
- กฎ "config.yaml ชนะ" ในบทนี้เป็นของหมวด terminal.* (ผ่านสะพาน) ค่าลับอยู่ใน .env อย่างเดียว และ model.* ใช้บันไดของบท 33
- `hermes config set terminal.*` เขียนทั้ง config.yaml และ .env

## ภาพรวมแบบชั้น (ฉากที่ 2)
วาดซ้อนกัน 4 ชั้น: Windows (CMD, เบราว์เซอร์, D:\hermes-learn) → Docker Desktop (WSL2) → container → โฟลเดอร์ D:\hermes-learn\hermes-data ที่ bind mount กับ /opt/data
ไฮไลต์: CMD → `docker compose -f compose.yaml -f compose.order.yaml up -d` → container → python3 (layers.py) → environment → `.env` → `config.yaml` → สะพาน → terminal tool และสองไฟล์ใน hermes-data บน D:

## ลำดับฉากหลัก (เล่าตามลำดับนี้ ทุกข้อเป็นจอแบ่งครึ่ง)
1. เตรียม: `cd /d D:\hermes-learn\hermes-docker`, `chcp 65001`, `docker compose up -d`
2. สองไฟล์ไม่ตรงกัน: `hermes config get terminal.timeout` = 180, `findstr /n /b /c:"  timeout:" ...config.yaml` = `141:  timeout: 180`, `findstr /n "TERMINAL_TIMEOUT" ...\.env` = `248:TERMINAL_TIMEOUT=60`
3. เขียน `lab34\layers.py` แล้วรัน: ชั้น .env 60 แต่ `= terminal tool uses 180`
4. แผ่นใส `compose.order.yaml` (`TERMINAL_TIMEOUT: "111"`) + up -d (Recreate) → รันใหม่: ชั้น 2 = 111 ยัง 180
5. Ctrl+/ comment `timeout: 180` ใน config.yaml → รัน: ผล 60 แต่ config get ยังบอก 180 (กับดัก)
6. เอา comment ออก → `hermes config set terminal.timeout 240` → findstr สองไฟล์เห็น 240 ทั้งคู่ → คืนเป็น 180 → ถอดแผ่นใส → รันครั้งสุดท้าย

## ไฟล์ที่ต้องโชว์ก่อน/หลัง
- `lab34\layers.py`: แสดงเต็ม ไฮไลต์ `load_hermes_dotenv()` และ `_get_env_config()`
- `compose.order.yaml`: แสดงเต็ม 7 บรรทัด
- ตาราง 4 ครั้งที่รัน layers.py เรียงคู่กัน (180 / 180 / 60 / 180)

## บรรทัด log ที่ต้องขึ้นจอ (ไฮไลต์คำสำคัญ)
ผล layers.py: `3 hermes-data\.env : 60`, `4 hermes-data\config.yaml : -`, `hermes config get (load_config) : 180`, `= terminal tool uses : 60`

## การ์ด error ของบทนี้
`PermissionError` (ลืม `-u hermes`), `the input device is not a TTY` (ลืม `-T`), findstr ไม่เจอ (ช่องว่างหน้า timeout ไม่ครบ 2), ย่อหน้า YAML ผิดหลัง uncomment, ลืม `-f compose.order.yaml`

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
- ไม่มีขั้นไหนเรียก Claude
- อ่าน .env แค่บรรทัด `TERMINAL_TIMEOUT` ห้ามแสดงทั้งไฟล์

## คำศัพท์ (ช่วงท้าย อย่างน้อย 10 คำ ตามรายการนี้)
ชั้นของค่าตั้ง, `DEFAULT_CONFIG`, deep merge, สะพาน `terminal.*`, key ที่เขียนไว้ (explicit), `${VAR}`, `.env`, compose override, environment variable
แต่ละคำแสดง: คำอังกฤษ, คำอ่านภาษาไทย, ประโยคง่าย 1 ประโยค, ภาพเปรียบเทียบ, ความหมายจริงในบทนี้, ตัวอย่างจริงจากบท (คำสั่งหรือไฟล์), และคู่ที่มักสับสน

## ปิดท้าย
- checklist สิ่งที่ผู้เรียนทำได้หลังจบบท:
  - บอกได้ 5 ชั้นของค่า
  - อธิบายได้ว่าทำไม .env = 60 แต่ใช้ 180
  - อธิบายกับดักของ `config get`
  - รู้ว่า `config set terminal.*` เขียนสองไฟล์
- ภาพสุดท้าย: ภาพรวมชั้นจากฉากที่ 2 ซ้อนด้วยตัวละครจากเรื่องเปรียบเทียบ ทุกตัวมีป้ายชื่อจริง
```
