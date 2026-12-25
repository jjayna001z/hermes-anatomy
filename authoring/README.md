# authoring: ตัวสร้างบทเรียน (บท 50 ขึ้นไป)

โฟลเดอร์นี้ใช้สำหรับคนเขียนบทหรือ agent เท่านั้น ผู้เรียนไม่ต้องใช้ และไม่ถูก build ขึ้นเว็บ ดูกติกาทั้งหมดใน [../AGENTS.md](../AGENTS.md)

## ไฟล์

| ไฟล์ | หน้าที่ |
|---|---|
| `gen.py` | สร้าง `site/lessons/NN-slug.html`, `notes/NN-slug.md`, `site/flows/NN-slug.json` และ `/tmp/gen/issueNN.md` จาก data module |
| `common.py` | ตัวละคร (node) ใน diagram, helper ของกล่องคำสั่ง และกล่อง GitHub ท้ายบท (`gh_boxes`) |
| `summary.py` | สรุปภาพเดียวแบบบท 27 (แผนที่สถานี + การ์ด) |
| `labkit.py` | ตัวช่วยร่วมของบท 53 ขึ้นไป: กล่องที่ใช้ซ้ำ (hermes, สคริปต์, วางไฟล์, แชต, เปิดบท, ปิดบทด้วย score.md / diff.md) |
| `gdump.py`, `g_part_tpl.py` | ตัวช่วยเขียน glossary.json และ template บางส่วน |
| `dataNN.py` | เนื้อหาบท NN: กล่องคำสั่ง (`B`), diagram หลัก (`MAIN`), ตาราง data shape, quiz, ตารางปัญหา/token ฯลฯ · `TESTED` = ยืนยันบน Windows แล้ว |
| `sumNN.py` | ข้อมูลสรุปภาพเดียวของบท NN |
| `glossNN.py` | คำศัพท์ของบท NN → `site/data/glossary.json` |
| `labNN/` | ไฟล์ที่ผู้เรียนสร้าง (prompt, สคริปต์, score.md) และผลจริงที่แสดงในบท (`*.out`, `*.jsonl`) · `labNN/cloud/` = ผลจาก cloud ก่อนได้ผลจริงจาก Windows |
| `cloud-test/` | สคริปต์ทดลองใน cloud: `compose.yaml` (Hermes image ที่ปักหมุด), mock Anthropic server, สคริปต์รันทั้งบท |

## สร้างบท

```sh
cd authoring
python3 gen.py data52 .. 108 109 <branch>        # <issue> <pr> <branch ที่ใช้ทำลิงก์ notes>
python3 gloss52.py ../site/data/glossary.json
cd ..
docker compose run --rm glossary
docker compose run --rm check
docker compose run --rm build
```

`assert` ใน `gen.py` ที่ล้ม = ข้อความไฮไลต์ (`read`/`hl`) ไม่อยู่ในผลตัวอย่าง ให้แก้ needle ให้ตรงกับผลจริง

## ทดลองใน cloud (ไม่มี API key จริง)

1. รัน mock server: `python3 cloud-test/mock52.py` (ฟังที่ port 8765 และจด request ทุกตัวลง `/tmp/mock/requests.jsonl`)
   บท 53-55 ใช้ `cloud-test/mock5354.py` แทน และรันด้วย `run53.sh` / `run54.sh` / `run55.sh <โฟลเดอร์ทดลอง> <โฟลเดอร์ผล>` (แบบฝึกเพิ่มของบท 54 อยู่ใน `data54x.py` และใช้ `cloud-test/approve54.py` กดยืนยันในแชตโต้ตอบ ต้องมี `pexpect`, `pyte`)
2. สคริปต์ `run5051.sh` / `run52.sh` สร้าง hermes-data ใหม่ ตั้งค่า model ให้ชี้ไปที่ mock ด้วย key ปลอมที่สร้างตอนรัน แล้วรันทุกกล่องของบทและเก็บผล
3. path ในสคริปต์ (`/tmp/t50`, `/home/user/w/...`) เป็นของ cloud ที่ใช้เขียนบทครั้งแรก ให้ปรับก่อนใช้

ข้อจำกัด: คำตอบและ token ที่ได้มาจาก mock ไม่สะท้อน prompt cache ของ Claude จริง ให้ติดป้าย "ยังไม่ได้ทดสอบบน Windows" จนกว่าผู้เรียนจะแปะผลจริงกลับมา
**ห้าม commit API key จริงหรือ key ปลอมแบบเต็ม** (`scripts/check.mjs` สแกนอยู่)

generator ของบท 17-49 ไม่ได้อยู่ใน repo ถ้าต้องแก้บทเหล่านั้น ให้แก้ไฟล์ html และ notes ตรง ๆ
