# บท 26: prompt ทำคลิปสรุปด้วย NotebookLM

prompt นี้ทำเฉพาะสำหรับบท 26 (อัปเดต/ย้อนเวอร์ชัน image และ backup hermes-data) ใช้ตัวละคร ขั้นตอน คำสั่ง ไฟล์ log และ error ของบทนี้จริง

## วิธีใช้

1. เปิด NotebookLM แล้วสร้าง notebook ใหม่
2. เพิ่มแหล่งข้อมูลเป็นไฟล์ `D:\hermes-learn\hermes-anatomy\notes\26-update-backup.md` (อัปโหลดไฟล์) เพียงไฟล์เดียว ไฟล์นี้ไม่มี key หรือรหัสผ่านจริง
3. ใน Studio เลือก Video Overview → กดปุ่มปรับแต่ง แล้ววาง prompt ด้านล่างทั้งก้อน
4. ดูคลิปแล้วเช็กว่าไม่มีค่า key / รหัสผ่านขึ้นจอ ถ้ามีให้สร้างใหม่

prompt ยาว 6,775 ตัวอักษร ถ้าช่องปรับแต่งรับไม่หมด ให้ตัดหัวข้อ "คำศัพท์" และ "ปิดท้าย" ออกก่อน

## Prompt

```text
สร้าง Video Overview ภาษาไทย ยาว 10-15 นาที สำหรับผู้เริ่มต้นที่ไม่เคยใช้ terminal, Git หรือ Docker มาก่อน
สรุป "อัปเดต/ย้อนเวอร์ชัน image และ backup hermes-data" (บท 26 ของคอร์ส Hermes Anatomy) โดยใช้เฉพาะเนื้อหาในแหล่งข้อมูลที่แนบ ห้ามเติมข้อมูลจากที่อื่น
พากย์ภาษาไทย ศัพท์เทคนิค ชื่อไฟล์ และคำสั่ง อ่านเป็นภาษาอังกฤษ

## เรื่องเปรียบเทียบของบทนี้ (ใช้เรื่องเดียวตลอดคลิป)
ร้านที่จะเปลี่ยนเครื่องครัวรุ่นใหม่ (image v0.23.5 → v0.23.6): เครื่องครัวมาเป็นชุดสำเร็จจากโรงงาน (Docker Hub) เปลี่ยนชิ้นส่วนเองในร้านไม่ได้ (`hermes update` ถูกปฏิเสธ) ก่อนเปลี่ยนต้องถ่ายเอกสารสมุดบัญชีทั้งเล่มใส่แฟ้ม (backup zip) และเก็บสำเนาไว้นอกร้าน (D:\hermes-learn\backups) เครื่องรุ่นใหม่จะคัดลอกสมุดบัญชีลงแบบฟอร์มฉบับใหม่ให้เอง (migrate 54 → 56) แต่ถ้ายกเครื่องเก่ากลับมา สมุดยังเป็นแบบฟอร์มใหม่ ต้องเอาแฟ้มสำเนามาวางคืน (import) ตอนปิดร้าน (gateway stop)

ตาราง "ในเรื่อง ↔ ของจริง" (แสดงเป็นภาพแรกหลังเปิดเรื่อง และแสดงซ้ำตอนสรุป):
- โรงงาน ↔ Docker Hub `nousresearch/hermes-agent`
- รุ่นเครื่องครัว ↔ tag + digest ใน `HERMES_IMAGE` (เช่น `v0.23.5@sha256:bc79…`, `v0.23.6@sha256:0bac…`)
- ใบรับรองของเครื่อง ↔ `/etc/hermes/image-provenance.json`
- ช่างที่ไม่ยอมซ่อมในร้าน ↔ `hermes update` ใน container (ข้อความ `_DOCKER_UPDATE_MESSAGE`)
- แฟ้มสำเนาสมุดบัญชี ↔ zip จาก `hermes backup` (ข้าม `backups/`, `installs/`, `cache/scratch/`)
- ตู้เซฟนอกร้าน ↔ `D:\hermes-learn\backups` (+ สำเนาทั้งโฟลเดอร์ด้วย `robocopy /E`)
- แบบฟอร์มสมุด ↔ `_config_version` ใน config.yaml (54 ของ v0.23.5, 56 ของ v0.23.6)
- คนคัดลอกแบบฟอร์ม ↔ `docker_config_migrate.py` ใน stage2 ตอนบูต (เก็บสำเนา `pre-docker-migrate` ใน `backups\config`)
- ร้านทดลองข้างบ้าน ↔ project `hermes-trial` ในโฟลเดอร์ `lab26` (ข้อมูลที่ `lab26\data`) ไม่แตะ Hermes ตัวจริง

จุดที่เรื่องเปรียบเทียบไม่เหมือนของจริง (ต้องพูดในคลิป):
- เปลี่ยน image แล้วโปรแกรมเปลี่ยนทันที แต่ข้อมูลใน bind mount ไม่ย้อนตาม: rollback ต้องทำสองชั้น (image + import ข้อมูล)
- import ไม่ลบไฟล์ที่ไม่อยู่ใน zip และถูกปฏิเสธถ้า gateway ยังวิ่ง
- robocopy ใช้รหัสออก 0-7 = สำเร็จ ต่างจากโปรแกรมทั่วไป

## ภาพรวมแบบชั้น (ฉากที่ 2)
วาดซ้อนกัน 4 ชั้น: Windows (CMD, เบราว์เซอร์, D:\hermes-learn) → Docker Desktop (WSL2) → container → โฟลเดอร์ D:\hermes-learn\hermes-data ที่ bind mount กับ /opt/data
ไฮไลต์: image อยู่ในชั้น Docker Desktop (เปลี่ยนได้), ข้อมูลอยู่ใน hermes-data บน D: (อยู่ข้ามรุ่น) และตู้เซฟ D:\hermes-learn\backups อยู่นอก hermes-data

## ลำดับฉากหลัก (เล่าตามลำดับนี้ ทุกข้อเป็นจอแบ่งครึ่ง)
1. ของจริง (hermes-docker): `chcp 65001`, `start`, `hermes --version`, `type .env` (HERMES_IMAGE), `docker compose images`, `cat /etc/hermes/image-provenance.json`
2. `hermes update` ใน container ถูกปฏิเสธ พร้อมบอกวิธีที่ถูก (เปลี่ยน image)
3. backup ของจริง: `hermes backup -o /opt/data/backups/manual/lesson26-before.zip`, `mkdir D:\hermes-learn\backups`, `copy` ไปตู้เซฟ, `tar -tf ... | findstr /x` ตรวจไฟล์สำคัญ
4. สำเนาทั้งโฟลเดอร์: `docker compose stop`, `robocopy D:\hermes-learn\hermes-data ... /E /XF *.sock /R:1 /W:1` (อธิบายว่าทำไมต้องข้าม `gateway.sock`), `echo %ERRORLEVEL%` (1 = สำเร็จ), `start`
5. ร้านทดลอง: `mkdir lab26`, `cd lab26`, `docker buildx imagetools inspect ...:v0.23.5` หา digest, เขียน `.env` v1 และ `compose.yaml`, `docker compose config`, `up -d`, `--version`, `_config_version` = 54, `config set agent.max_turns 77`, `hermes backup -o /opt/data/backups/before-update.zip`
6. อัปเดต: `.env` v2 (v0.23.6), `docker compose pull`, `up -d` (Recreate), `--version`, `logs | findstr "config-migrate"` เห็น `Migrating config schema 54 -> 56`, `_config_version` = 56, `max_turns` ยัง 77, `dir data\backups\config`
7. ย้อนกลับ: `.env` v3 (= v1), `up -d`, `--version` เป็นรุ่นเก่าแล้วแต่ `_config_version` ยัง 56, `hermes gateway stop`, `hermes import /opt/data/backups/before-update.zip --force`, `restart`, `_config_version` = 54, `status | findstr Gateway`
8. เก็บกวาด: `down`, `docker image ls`, `docker image rm ...@sha256:bc79...`, `docker system df`, `cd ..`, `ps` ของจริงไม่ถูกแตะ, `stop`

## ไฟล์ที่ต้องโชว์ก่อน/หลัง
- `lab26\.env` v1 → v2 → v3: ไฮไลต์บรรทัด `HERMES_IMAGE` ที่เปลี่ยน tag + digest (v2 คือ diff จาก v1, v3 คือกลับเป็น v1)
- `lab26\compose.yaml`: แสดงเต็ม ชี้ `name: hermes-trial`, `image: ${HERMES_IMAGE}`, bind mount `./data:/opt/data`
- `config.yaml` ของ lab26: `_config_version` 54 → 56 → 54 และ `agent.max_turns: 77`

## บรรทัด log ที่ต้องขึ้นจอ (ไฮไลต์คำสำคัญ)
`[config-migrate] Migrating config schema 54 -> 56; backups: ...pre-docker-migrate...`, ตารางสรุปท้าย robocopy, `Import refused; no files restored: Exclusive maintenance refused ... Drain and stop the gateway`

## การ์ด error ของบทนี้
`ERROR 1920 ... gateway.sock` + `Waiting 30 seconds... Retrying...` (ลืม `/XF *.sock` กด Ctrl+C แล้วรันใหม่), `ERROR 32 ... being used by another process` (robocopy ขณะ Hermes วิ่ง), `%ERRORLEVEL%` 8 ขึ้นไป, `Import refused` (ลืม gateway stop), `not a valid backup` (ใช้ path ฝั่ง Windows แทน /opt/data), `image is being used by stopped container` (ยังไม่ `down`), migrate ไม่ทำงาน (ยัง 54)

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
- ฉากเปิด `.env` ของ lab26 แสดงได้แค่บรรทัด `HERMES_IMAGE=...` (ไม่มี key) ห้ามแสดง hermes-data\.env
- รายการไฟล์ใน zip แสดงชื่อ `.env` ได้แต่ห้ามแสดงเนื้อไฟล์

## คำศัพท์ (ช่วงท้าย อย่างน้อย 10 คำ ตามรายการนี้)
backup zip (`hermes backup`), restore (`hermes import`), config migration (`_config_version`), rollback, robocopy และรหัสออก, image tag, digest, recreate, bind mount, path สองฝั่ง, `docker system df`, exit code
แต่ละคำแสดง: คำอังกฤษ, คำอ่านภาษาไทย, ประโยคง่าย 1 ประโยค, ภาพเปรียบเทียบ, ความหมายจริงในบทนี้, ตัวอย่างจริงจากบท (คำสั่งหรือไฟล์), และคู่ที่มักสับสน

## ปิดท้าย
- checklist สิ่งที่ผู้เรียนทำได้หลังจบบท:
  - อัปเดต Hermes ใน Docker ด้วยการเปลี่ยน `HERMES_IMAGE` + pull + up -d
  - backup ด้วย `hermes backup` และ robocopy แล้วเก็บไว้นอก hermes-data
  - ย้อนกลับได้ครบสองชั้น (image + import ข้อมูล)
  - ลบ image เก่าอย่างปลอดภัย
- ภาพสุดท้าย: ภาพรวมชั้นจากฉากที่ 2 ซ้อนด้วยตัวละครจากเรื่องเปรียบเทียบ ทุกตัวมีป้ายชื่อจริง
```
