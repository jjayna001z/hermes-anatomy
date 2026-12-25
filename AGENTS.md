# AGENTS.md: คู่มือสำหรับ agent ที่เข้ามาทำงานใน repo นี้

ไฟล์นี้ใช้กับ coding agent ทุกตัว (Claude Code, Codex, Gemini CLI, Cursor และตัวอื่น) อ่านให้จบก่อนแก้อะไร
ถ้าส่วนไหนขัดกับสิ่งที่ผู้เรียนสั่งในแชตล่าสุด ให้ทำตามผู้เรียน แล้วอัปเดตไฟล์นี้ให้ตรง

## 1. repo นี้คืออะไร

- คอร์สสอน **Hermes Agent** (NousResearch/hermes-agent) ให้ผู้เรียน 1 คน ตั้งแต่ติดตั้งบน Windows จนเข้าใจ anatomy ภายในทั้งหมด:
  โครงสร้างโค้ด การไหลของข้อมูล รูปแบบข้อมูล ฟังก์ชันหลัก และทุกฟีเจอร์
- สื่อการสอนมี 2 แบบ: **GitHub Issues** (1 บท = 1 issue) และ**เว็บบทเรียนที่มี animation** ในโฟลเดอร์ `site/` (deploy ด้วย GitHub Pages)
- ผู้เรียนลงมือทำเองบน **Windows 10/11 ไดรฟ์ D:** ใช้ **CMD** เป็นหลัก ให้สอนเหมือนผู้เรียนไม่เคยใช้ terminal, Git, GitHub หรือ Docker มาก่อน
- **ทุกอย่างรันบน Docker:** Hermes รันใน container และเว็บบทเรียนก็รันผ่าน Docker บนเครื่องผู้เรียนติดตั้งแค่ Git, gh, Docker Desktop (WSL2) และ VS Code
- โฟลเดอร์บนเครื่องผู้เรียน:
  - `D:\hermes-learn\hermes-anatomy`: repo นี้
  - `D:\hermes-learn\hermes-docker`: `compose.yaml` และ `.env` ที่ใช้รัน Hermes (`docker compose`) รวมถึงสคริปต์ของแต่ละบท เช่น `lab50\tokens.py`
  - `D:\hermes-learn\hermes-data`: ข้อมูลของ Hermes ที่ bind mount ออกมาจาก `/opt/data` ใน container
  - `D:\hermes-learn\docker-disk`: ดิสก์ของ Docker Desktop

## 2. แหล่งความจริง (ห้ามเดา)

- โค้ด Hermes อยู่ที่ `upstream/hermes-agent` เป็น git submodule ที่ปักหมุดไว้ที่ commit `a6d60eda` (release `v0.23.6`)
- image ที่ใช้ทุกบทคือ `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`
- **การเลื่อน commit หรือเปลี่ยน image ต้องถามผู้เรียนก่อนทุกครั้ง**
- ทุกข้ออธิบายต้องอ้าง `path:line` และชื่อฟังก์ชันจากโค้ดที่ปักหมุด ถ้ายืนยันไม่ได้ให้เขียนว่า **"ยังไม่ยืนยัน"**
- docs (hermes-agent.nousresearch.com/docs) เป็นข้อมูลรอง ถ้าขัดกับโค้ดให้ถือโค้ดเป็นหลัก และบันทึกจุดที่ขัดไว้ในบท
- `scripts/check.mjs` ตรวจ `code-ref` ทุกตัว (`data-path` / `data-line` / `data-expect`) เทียบกับไฟล์ใน submodule ถ้าเลขบรรทัดผิด check จะไม่ผ่าน

## 3. โครง repo

| path | เนื้อหา |
|---|---|
| `site/` | ตัวเว็บ: `index.html` (Learning Timeline), `lessons/NN-slug.html`, `glossary.html`, `roadmap.html`, `assets/` (CSS/JS กลาง, `site.js` มี journey/flow player) |
| `site/data/lessons.json` | รายการบททั้งหมด: `id, slug, title, phase, anatomy, shells, status (done/planned), issue, pr, date, page` ใช้สร้าง Timeline |
| `site/data/glossary.json` | คำศัพท์ทุกบท (`lessons."NN".terms` และ `seeAlso`) |
| `site/data/anatomy.json`, `roadmap.json` | แผนที่ anatomy รวม และ roadmap |
| `site/flows/NN-slug.json` | ข้อมูล diagram การไหลของแต่ละบท |
| `notes/NN-slug.md` | โน้ตบทเรียนแบบ Markdown (เนื้อหาเดียวกับหน้าเว็บ) |
| `labs/` | ไฟล์ตัวอย่างของบท Docker พื้นฐาน (11-17) |
| `scripts/` | `check.mjs` (ตัวตรวจ), `build.mjs` / `build-pages.sh` (build + snapshot `/v/NN/`), `glossary.mjs`, `serve.mjs` |
| `authoring/` | ตัวสร้างบท (generator) ของบท 50 ขึ้นไป และสคริปต์ทดลองใน cloud ดู `authoring/README.md` |
| `upstream/hermes-agent` | submodule โค้ด Hermes ที่ปักหมุด (อ่านอย่างเดียว ห้ามแก้) |
| `CHANGELOG.md` | 1 หัวข้อต่อ 1 บท (`lesson-NN`) |
| `.github/` | workflow `pages.yml`, issue template `lesson.md`, PR template |

## 4. คำสั่งที่ใช้บ่อย (รันที่ root ของ repo ทั้งหมดผ่าน Docker ไม่ต้องลง Node)

```sh
git submodule update --init            # ต้องมี upstream/hermes-agent ก่อน check
docker compose up -d                   # เปิดเว็บที่ http://127.0.0.1:8080/ (WEB_PORT เปลี่ยน port ได้)
docker compose run --rm glossary       # ใส่หัวข้อคำศัพท์ลงหน้าเว็บและ notes จาก glossary.json (ห้ามแก้บล็อก glossary:start/end ด้วยมือ)
docker compose run --rm check          # ตรวจทุกหน้า: code-ref, ป้ายคำสั่ง, คำศัพท์, h2 ที่บังคับ, secret
docker compose run --rm build          # build ไป dist/
```

ลำดับหลังแก้บททุกครั้ง: generator (ถ้าใช้) → `glossary` → `check` → `build` และต้องผ่านทั้งหมดก่อน push

## 5. วิธีสร้างหรือแก้บท

- **บท 50 ขึ้นไป** สร้างด้วย generator ใน `authoring/` เนื้อหาของบทอยู่ใน `authoring/dataNN.py` (กล่องคำสั่ง, diagram, ตาราง, quiz และอื่น ๆ) `sumNN.py` (สรุปภาพเดียว) และ `glossNN.py` (คำศัพท์) ส่วนผลจริงที่ใช้แสดงอยู่ใน `authoring/labNN/`
  ```sh
  cd authoring
  python3 gen.py data52 .. <issue> <pr> <branch>   # เขียน site/lessons, notes, site/flows และ /tmp/gen/issueNN.md
  python3 gloss52.py ../site/data/glossary.json
  ```
  ถ้า generator หยุดที่ `assert` แปลว่าข้อความไฮไลต์ (`read`/`hl`) หาไม่เจอในผลตัวอย่าง ให้แก้ needle ให้ตรงกับผลจริง
- **บทก่อน 50** สร้างด้วย generator คนละรุ่นที่ไม่ได้อยู่ใน repo ถ้าต้องแก้ ให้แก้ `site/lessons/NN-*.html` และ `notes/NN-*.md` ตรง ๆ ให้สองไฟล์ตรงกัน แล้วรัน check
- **ผลจาก Windows:** ผู้เรียนส่ง `diff.md` / `tokens.md` / `score.md` (หัวข้อ 11) หรือแปะ output ในแชต ให้เอา output จริงใส่ `authoring/labNN/` (เก็บของ cloud ไว้ใน `labNN/cloud/`) แล้วทำตามนี้
  - แก้ note, needle และข้อสรุปให้ตรงกับผลจริง
  - ใส่ `win=True` ให้กล่องที่ยืนยันแล้ว และตั้ง `TESTED = "วันที่, โมเดล, score X/Y"`
  - เพิ่มสิ่งที่เจอลงหัวข้อ "ปัญหาและอุปสรรคที่เจอ"
  - อัปเดต PR เดิม ไม่เปิด PR ใหม่
  - ถ้า PR นั้น merge ไปแล้ว ให้ใส่การแก้ไว้ใน PR ของบทถัดไป

## 6. มาตรฐานของทุกบท (บังคับ)

### 6.1 รูปแบบการเขียนคำสั่ง: ทุกขั้นต้องมีครบ 6 ส่วน
1. **ทำไปเพื่ออะไร** (1 ประโยค)
2. **เปิดที่ไหน**: ป้าย `[CMD]` / `[PowerShell]` / `[Container]` / `[Docker Desktop UI]` / `[เบราว์เซอร์]` และโฟลเดอร์ที่ต้องอยู่ก่อนรัน (ถ้าเป็น `[Container]` ให้บอกวิธีเข้าและออกด้วย)
3. **คำสั่ง**: 1 code block ต่อ 1 คำสั่ง ห้ามใช้ `&&` รวมหลายคำสั่ง เว้นแต่อธิบายไว้
4. **อธิบายทีละส่วน**: ทั้งคำสั่ง, flag และ path แต่ละท่อน
5. **ผลที่ควรเห็น**: ตัวอย่าง output และวิธีเช็ก ตั้งแต่บท 36 ต้องอธิบาย output ทีละบรรทัดหรือทีละ field ว่ามาจากส่วนไหนของ Hermes
6. **ถ้า error**: error ที่พบบ่อย สาเหตุ วิธีแก้ และวิธี undo

นอกจากนี้
- CMD เป็นหลัก ใช้ PowerShell เฉพาะตอนที่ CMD ทำไม่ได้ และต้องบอกเหตุผล
- ค่าของ docker ที่ยาวให้ใส่ใน `compose.yaml` แทนการเขียน `docker run` บรรทัดยาว
- path ที่มีช่องว่างต้องใส่เครื่องหมายคำพูด
- **cloud ทดสอบบน Windows ไม่ได้:** คำสั่งที่ยังไม่ได้ยืนยันบนเครื่องจริงต้องติดป้าย **"ยังไม่ได้ทดสอบบน Windows"** (ในหน้าเว็บคือ `data-untested`) แล้วขอให้ผู้เรียนแปะผลของทุกกล่อง 📋 **รวมในข้อความเดียว**
- อะไรที่ทดสอบใน cloud ได้ (compose, คำสั่งฝั่ง container) ให้ทดสอบจริงก่อนเขียน

### 6.2 ให้ผู้เรียนวางโค้ดเอง (บท 18 ขึ้นไป)
- แสดงเนื้อหาไฟล์เต็ม พร้อมชื่อไฟล์และ path ให้ผู้เรียนสร้างไฟล์เองใน VS Code ไม่แจกโฟลเดอร์สำเร็จรูป
- อธิบายโค้ดทีละบรรทัดหรือทีละบล็อก และบอกว่าเชื่อมกับส่วนไหนของ Hermes
- ถ้าแก้ไฟล์ที่เคยสร้างแล้ว ต้องมีครบ 3 ส่วน:
  1. ไฟล์ตัวเต็มหลังแก้
  2. diff เฉพาะส่วนที่เปลี่ยน
  3. คำอธิบายว่าต่างจากเดิมยังไง
- ปิดท้ายด้วยขั้นตรวจว่าวางถูก

### 6.3 diagram (เว็บ phase 2 ขึ้นไป ต้นแบบคือบท 18)
- ทุกขั้นที่ผู้เรียนลงมือทำต้องมี diagram ของขั้นนั้นติดกับกล่องคำสั่ง
- diagram ประกอบด้วยแผนที่ component ที่มีก้อนข้อมูลวิ่งและปุ่ม เริ่มใหม่/ย้อน/เล่น/ถัดไป, payload จริง, ตัวละคร, ใครเรียกใคร (ลูกศรบนลงล่าง) และขั้นย่อยทุกขั้น
- คำอธิบายภาษาง่ายและคำเปรียบเทียบ ใส่เฉพาะส่วนที่ยากหรือเป็นของใหม่ (ตั้งแต่บท 19)
- แสดงแบบ static ทั้งหมด ห้ามใช้ dropdown
- ข้อความต้องไม่ล้นกล่อง ถ้ากว้างเกินให้เลื่อนแนวนอนได้
- รองรับ `prefers-reduced-motion`
- **สรุปภาพเดียวแบบบท 27** ในทุกบท: แผนที่สถานีที่มีก้อนข้อมูลวิ่ง และการ์ดเปรียบเทียบต่อสถานี
- จบแต่ละ phase ให้มีบทสรุป phase แบบบท 27

### 6.4 ส่วนอื่นของหน้าบท
- จุดบนแผนที่ anatomy รวม พร้อมขอบเขต Windows host / Docker Desktop (WSL2) / container / volume
- data-flow animation ที่ใช้ payload จริง
- ตาราง data shape: field / type / ความหมาย / ไฟล์ที่สร้าง / ไฟล์ที่อ่าน / path ใน container / path บน D:
- code walkthrough ที่ลิงก์ไป GitHub ที่ commit ที่ปักหมุด
- **หัวข้อใหญ่ของการทดลอง: บังคับทุกบทตั้งแต่ 54 ขึ้นไปที่มีการทดลอง** (ผู้เรียนขอ 2026-12-23 และย้ำ 2026-12-25 ให้ทำในบทถัด ๆ ไปทุกบท) ใส่ตั้งแต่ตอนเขียนบท ไม่ต้องรอผู้เรียนขอ ต้นแบบคือ `PARTS` ใน `authoring/data54.py`
  - แบ่งกล่องใน Hands-on เป็นช่วงตามลำดับ: `เตรียมตัว: ...` → `การทดลองที่ N: <ทำอะไร> (<ชื่อฟีเจอร์>)` → `ตรวจหลักฐาน... (log และ token)` → `คืนค่าให้ Hermes: ...` → `ให้คะแนนตัวเองและส่งผล` (วางการทดลองเพิ่มหลังช่วงตรวจหลักฐานได้)
  - แต่ละช่วงบอก**ทำเพื่อ** (`why` การทดลองให้ขึ้นต้นด้วย "เข้าใจว่า ..."), **จบแล้วควรเห็น** (`see` ผลที่ตรวจได้จริง) และจำนวนครั้งที่เรียก Claude (`calls`)
  - ใส่ใน `authoring/dataNN.py` หลังนิยาม `B` และ `k()`: `PARTS = [dict(at=k("ชื่อกล่องแรกของช่วง"), title=..., why=..., see=..., calls=...)]` ช่วงแรกต้อง `at=1` แล้ว `gen.py` สร้างตารางรวมต้น Hands-on และหัวข้อในเว็บ, notes และ issue ให้เอง
  - `check.mjs` ไม่ผ่านถ้าขาดตารางรวม, ช่วงการทดลอง หรือช่วงคืนค่า
- checklist (เก็บใน localStorage), quiz 3-5 ข้อ, คำศัพท์อย่างน้อย 3 คำ (บท 22 ขึ้นไป)
- ทุกบทที่พูดถึงข้อมูลต้องชี้ไปที่ไฟล์จริงใน `D:\hermes-learn\hermes-data` และเทียบก่อน/หลัง
- แยกให้ชัดระหว่าง (ก) Hermes **รันใน** Docker กับ (ข) Hermes **ใช้** Docker เป็น terminal backend และต้องอธิบายความเสี่ยงของการ mount docker socket
- ท้ายบทมี workflow Git/GitHub: `gh pr view/checkout/merge`, `git switch main`, `git pull`, `git submodule update --init`, `git tag`, `git switch --detach lesson-NN` พร้อมบอกว่าแต่ละคำสั่งเปลี่ยนอะไรบนเครื่องและบน GitHub
- ลิงก์ไป notes .md บน GitHub (ใช้ลิงก์ branch ก่อน merge และลิงก์ main หลัง merge)

### 6.5 ท้ายการทดลอง (บท 49-50 ขึ้นไป, `check.mjs` บังคับ `h2#tokens`, `h2#problems` และ score.md)
- **ตรวจ log ทุกแบบฝึก** (`gateway.log` / `agent.log` / `errors.log`) และอธิบายว่าแต่ละบรรทัดหมายถึงอะไร
- **score.md** ให้ผู้เรียนให้คะแนนเอง: เฉลยแบบติ๊กที่มีกับดัก, ความครบ, นาทีที่ต้องแก้เอง และคำถามสรุป
- **เก็บ token** (input/output/cache ต่อ turn และรวม บท 50-52 ใช้ `lab50\tokens.py` บท 53 ขึ้นไปดูหัวข้อ 6.6) และทำตารางว่าขั้นไหนกินมากเพราะอะไร
- เก็บ log เป็นไฟล์ผลทดลองใน `hermes-data\labNN\results`
- หัวข้อ **"ปัญหาและอุปสรรคที่เจอ"** ทั้งจาก cloud และ Windows (สาเหตุ / วิธีแก้ / ข้อจำกัดของ Hermes) และหัวข้อ "การทดลองเพิ่ม"
- จบแต่ละกลุ่มหรือ phase ให้มี **โจทย์ประยุกต์** แบบ agent เลขาในบท 49 ที่มีข้อมูลทดสอบที่มีกับดัก เกณฑ์ให้คะแนน การเก็บ token/log และการเทียบก่อน/หลังปรับ
- **phase 7** (บท 70-76): ท้ายบทมีหัวข้อ "ใช้ต่อยอดตอนออกแบบระบบยังไง"

### 6.6 ดูผลจากต้นทางจริง (ผู้เรียนขอ 2026-12-22, บท 53 ขึ้นไป)
- **ทางหลักในการดูผลคือคำสั่ง `hermes` หรือเปิดไฟล์จริงใน `hermes-data`** (`type`, `findstr`, `dir`, VS Code, `tail`/`grep` ใน container) ไม่ใช่สคริปต์ Python ที่สรุปมาให้ เพราะผู้เรียนต้องรู้ว่าข้อมูลมาจากไหน
- ทุกกล่องที่ดูผลต้องบอกว่าค่ามาจาก**ไฟล์ไหน ช่อง (field) ไหน** และ Hermes เขียนไว้ที่ฟังก์ชันไหน
- แสดงเท่าที่จำเป็น: กรองให้เหลือบรรทัดที่ต้องตรวจ แล้วบอกวิธีเปิดดูของเต็ม
- ใช้ Python ได้เฉพาะเมื่อไม่มีทางดูตรง ๆ ที่สมเหตุสมผล (เช่น `state.db` ที่ไม่มีคำสั่ง hermes แสดงข้อมูลเดียวกัน) และต้องให้ผู้เรียนเห็นต้นทางดิบก่อน พร้อมบอกว่าสคริปต์อ่านไฟล์/ตาราง/ช่องไหน
- token ดูจากบรรทัด `API call #` ใน `logs\agent.log` แล้ว `>` ลง `results\tokens.md` · `lab50\answer.py` ใช้เป็นทางลัดหลังจากเห็นบรรทัด `result` ใน `.jsonl` แล้ว
- สคริปต์ที่เป็น**ตัวงานเอง** (เช่นสคริปต์ที่ cron รัน หรือ hook/plugin) ไม่นับเป็นข้อห้ามนี้
- ฟีเจอร์ที่ผู้เรียนลองได้ ให้ทำเป็น**แบบฝึก** ไม่ใช่แค่เขียนเป็นเกร็ด ถ้าลองจริงไม่ได้ (ต้องรอหลายวัน หรือต้องมีบัญชีภายนอก) ให้บอกเหตุผลและให้ลองสิ่งที่ใกล้ที่สุด · config ที่เปลี่ยนเพื่อทดลองต้องมีกล่องคืนค่า

### 6.7 ภาษา
- **ทุกคำสั่งต้องมีคำแปลแบบง่าย** (ผู้เรียนขอ 2026-12-22, บท 52 ขึ้นไป): ใต้คำสั่งบอกว่าคำสั่ง hermes, ค่า config, ไฟล์ และ**ทุกตัวเลือกกับค่าที่ใส่** (เช่น `--failure-deliver bot-chat`, `"in 3m"`) คืออะไรแบบคนไม่เคยใช้ และต้น Hands-on มีตารางชื่อเรียกแต่ละส่วน (option, value, argument) ตารางรวมคำสั่ง ตารางรวมค่า ตาราง**ค่าทั้งหมดที่ใส่ได้** (`CHOICES`) กับ "คู่ที่ชวนสับสน" (เช่น `set` กับ `unset`) · `gen.py` ทำให้เองจาก `authoring/cmdhelp.py` ใช้คำสั่งใหม่ให้เพิ่มแถวในไฟล์นั้น ถ้าไม่มี gen จะหยุด
- อธิบายเป็นภาษาไทย ส่วนศัพท์เทคนิค ชื่อไฟล์ และคำสั่งใช้ภาษาอังกฤษ
- ศัพท์ใหม่ทุกคำ ครั้งแรกที่เจอให้อธิบายสั้น ๆ ในวงเล็บ

## 7. Workflow ต่อบท

1. **Research:** อ่านโค้ด แล้วเก็บ call stack, `path:line`, data shape และ payload ตัวอย่าง ถ้ารัน Hermes จริงใน cloud ได้ให้รัน (ดู `authoring/cloud-test/`)
2. **Write:** เปิด issue ตาม template (`.github/ISSUE_TEMPLATE/lesson.md`)
   - labels: `lesson`, `phase:N`, `anatomy:<component>`, `shell:cmd|powershell|container`
   - milestone ตาม phase: เลข milestone 1-8 = Phase 0-7 เช่น Phase 5 = milestone 6
   - เขียน `notes/NN-slug.md` และ `site/lessons/NN-slug.html`
   - อัปเดต `site/data/lessons.json` (status `done`, issue, pr, date, page, shells)
   - เพิ่ม `CHANGELOG.md`
3. **Verify:** ให้ agent ที่ไม่ได้เขียนบทนั้นตรวจ 3 เรื่อง
   - ทุก code ref เทียบกับ upstream
   - ทุกคำสั่งมีป้าย shell และโฟลเดอร์ และ syntax ถูกกับ shell นั้น
   - ไม่มี secret
4. **Release:** check และ build ต้องผ่าน แล้วเปิด PR
   - สรุป 5 บรรทัด, `Closes #issue`, ลิงก์ notes และบอกว่าทดสอบบน Windows แล้วหรือยัง
   - 1 บท = 1 issue = 1 PR (บทสั้น 2 บททำในรอบเดียวกันได้ แต่ยังแยก issue/PR)
   - ถ้าบทต่อกัน ให้ stack branch (บทถัดไปแตกจาก branch ของบทก่อน)
5. **หลังผู้เรียน merge:** ผู้เรียน**ติด tag `lesson-NN` เอง**และรัน `gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main` เอง agent ไม่ต้องทำแทน

## 8. ข้อห้าม

- **ห้าม merge PR, force-push, แก้ CI (`.github/workflows`) หรือติด tag เอง** ถ้าผู้เรียนไม่ได้สั่ง
- **ห้ามใส่ secret ในไฟล์ใดของ repo, issue, PR หรือแชต** API key อยู่ใน `.env` บนเครื่องผู้เรียนเท่านั้น (`.gitignore` กัน `.env` และ `hermes-data/` ไว้แล้ว และ `check.mjs` สแกนรูปแบบ key)
  - ตอนทดสอบใน cloud ใช้ mock server กับ key ปลอมที่สร้างตอนรัน ห้าม commit ค่า key ใด ๆ
  - ห้ามใส่อีเมลหรือข้อมูลส่วนตัวของผู้เรียนในไฟล์หรือคำขอไปบริการภายนอก
- **ห้ามแก้ `upstream/hermes-agent`** และห้ามเลื่อน commit โดยไม่ถาม
- **ห้ามเปิด PR ใหม่เพียงเพื่อเอาป้าย "ยังไม่ได้ทดสอบ" ออก** ถ้าผู้เรียนตอบแค่ "ผ่าน" ให้แก้ใน PR เดิม หรือใน PR ของบทถัดไปถ้า PR เดิม merge ไปแล้ว
- **ห้ามจำลองหรือเดาเอง:** ถ้าขาด repo, network, secret หรือ image ให้บอกตั้งแต่ข้อความแรกว่าขาดอะไร แล้วหยุดรอ
- ทำทีละบท และเสนอบทถัดไปให้ผู้เรียนกดเริ่มเอง

## 9. ความคืบหน้า (อัปเดตทุกครั้งที่บทเปลี่ยนสถานะ)

ข้อมูล ณ วันที่ 2026-12-25 (ดูของจริงล่าสุดที่ `site/data/lessons.json` และ PR ที่เปิดอยู่)

| สถานะ | บท |
|---|---|
| merge แล้ว | 00-55 (phase 0-4 ครบ, phase 5 บท 50 sessions, 51 memory, 52 skills, 53 cron, 54 hooks/plugins และ 55 profiles [PR #117](https://github.com/jjayna001z/hermes-anatomy/pull/117)) · บท 52 (รวมชุดทดลองเสริม `authoring/data52x.py`, `lab52/extra/`) ถึงบท 55 รอผลจาก Windows ถ้าได้มาให้ใส่ใน PR ของบทที่ยังเปิดอยู่ |
| ถัดไป (phase 5) | **56 อัปเดต Hermes** เป็น v1.1.1 → **57 ความเปลี่ยนแปลงหลักระหว่าง v0.23.6 กับ v1.1.1** → **58 ทีม Hermes 3 ตัว** ผ่าน Kanban (ผู้เรียนอนุมัติการออกแบบแล้ว เทียบ 3 แบบ เริ่มหลังบท 57 merge · เอกสารออกแบบยังเรียกว่าบท 57 / `lab57` ให้เปลี่ยนเป็น 58 / `lab58`) → **59 สรุป phase 5** (แบบบท 27) |
| phase 6 | 60 gateway และ s6 · 61 messaging · 62 API server · 63 dashboard/webapp และมือถือ · 64 TUI · **65 กฎสิทธิ์ของ agent** · **66 แตกงานให้ลูกมือ** · **67 งานยาวที่เดินเอง (`/goal`)** · **68 ห้องคุยของ Hermes หลายตัว** · 69 สรุป phase 6 |
| phase 7 | 70-75 พื้นฐานสำหรับออกแบบระบบ (ลูกมือย้ายจาก 72 ไป 66, group chat ย้ายจาก 73 ไป 68) · 76 สรุป phase 7 |
| รุ่นของ Hermes | submodule และ image ยังปักที่ v0.23.6 จนกว่าจะทำบท 56 · แผน: บท 00-55 อ้างรุ่นเดิมต่อไป บทใหม่ใช้ submodule ตัวที่สองของ v1.1.1 |
| tag | ผู้เรียนติดเอง บางบทยังไม่ได้ติด ให้เช็กด้วย `git tag` |

## 10. เรื่องที่เจอบ่อย (บทเรียนจากบทก่อน ๆ)

- ทุกคำสั่ง `hermes` ใน image นี้จะขึ้น `⚠ install out of sync (pnpm ...)` เป็นคำเตือนที่ข้ามได้ (บท 18)
- บน Docker Desktop (cross-VM bind mount) `state.db` ใช้ `journal_mode=delete` จึงไม่มีไฟล์ `-wal`/`-shm` (`sqlite_support.py:423-431`)
- เลข session และค่าอื่นที่ผูกกับเครื่อง ห้ามฝังเลขของ cloud ลงในคำสั่ง ให้ผู้เรียนใช้เลขของตัวเองจากกล่องก่อนหน้า
- ภาษาไทยเพี้ยนใน CMD (เช่น `α╕Üα╕¡α╕¬`) เกิดจากยังไม่ได้รัน `chcp 65001` ในหน้าต่างนั้น ตัวไฟล์ไม่เสีย
- token จาก mock ไม่สะท้อน prompt cache จริง ตัวอย่างเช่น ห้องใหม่บน Windows อ่าน cache ส่วนต้นได้ (บท 51) ต้องยืนยันตัวเลขกับผลจาก Windows เสมอ
- ผล `tool_result` ใน stream-json เป็น JSON ซ้อนอยู่ใน string เครื่องหมาย `"` จึงถูก escape เป็น `\"` เวลาเขียน needle ต้องคำนึงถึงจุดนี้
- `--create-if-missing` จำเป็นตอนเปิดห้องที่มีชื่อครั้งแรกด้วย `-c ชื่อ` (บท 50)
- อ่านคำตอบจากไฟล์ `.jsonl` ด้วย `lab50\answer.py` (บท 50 กล่องที่ 27-28): `docker compose exec -T -u hermes hermes python3 - labNN < lab50\answer.py` พิมพ์ `result.text` + tool ที่ใช้ของทุกไฟล์ และบันทึก `results\answers.md` ไม่เรียก Claude ซ้ำ · บทใหม่ให้ดูบรรทัด `result` ในไฟล์ก่อน (`findstr exit_code ไฟล์.jsonl`) แล้วค่อยมีกล่องนี้เป็นทางลัด (หัวข้อ 6.6)
- กล่องตรวจ log ที่แสดงบนจอให้สั้น: ใช้ grep + tail ใน container แทน `findstr`/`type` ทั้งไฟล์ (ซึ่งได้บรรทัดเก่าจากทุกบท) เช่น `docker compose exec -T hermes sh -c "grep -F -e 'API call #' /opt/data/logs/agent.log | tail -n 12"` และ `docker compose exec -T hermes tail -n 10 /opt/data/logs/errors.log` · บท 50 ขึ้นไปใช้ `authoring/logtail.py` (`B = logtail.apply(B, {ชื่อกล่อง: ([วลี], ไฟล์ log, N)}, CMD, CLI, F)`)

## 11. ส่งไม้ต่อระหว่าง agent (Claude ↔ Antigravity และตัวอื่น)

ผู้เรียนใช้ agent มากกว่า 1 ตัวสลับกัน เช่น ใช้ Antigravity ตรวจแบบฝึกบน Windows และใช้เป็นตัวสำรองตอนอีกตัวติด limit ทุกตัวต้องทำตามข้อตกลงนี้

1. **ผลจาก Windows ส่งมาเป็นไฟล์สรุป** จาก `hermes-data\labNN\results\` แทนการแปะ log ยาว มี 3 ไฟล์
   - `diff.md`: เฉพาะกล่องที่ผลต่างจาก "ผลที่ควรเห็น" ในบท
     - **ไม่ต้องนับความต่าง** ของเลข token, เลข session/id, เวลา และถ้อยคำของ Claude ที่ความหมายเหมือนเดิม
     - ให้จดสิ่งที่ต่างในความหมาย เช่น tool ที่เรียกต่าง, ไฟล์ที่เกิดหรือไม่เกิด, error, ค่า config หรือขนาดที่ต่าง และกับดักที่หลุด
     - แต่ละรายการมีเลขกล่อง, ผลที่บทบอก, ผลจริง (คัดเฉพาะบรรทัดที่ต่าง) และข้อสังเกต
     - ถ้าไม่มีกล่องไหนต่าง ให้เขียนว่า `ไม่มีกล่องที่ต่าง`
   - `tokens.md`: ผลจาก `lab50\tokens.py` (บท 50-52) หรือบรรทัด `API call #` จาก `agent.log` (บท 53 ขึ้นไป)
   - `score.md`: แบบให้คะแนนที่กรอกแล้ว
   - agent ที่รับผลไปอัปเดตบท ใช้ตัวเลขจริงจาก `tokens.md` แทนตัวเลขของ mock
2. **แก้ที่ต้นทางเท่านั้น (บท 50 ขึ้นไป)**
   - แก้ได้แค่ `authoring/dataNN.py`, `sumNN.py`, `glossNN.py` และ `authoring/labNN/`
   - แล้วรันตามลำดับ: `gen.py` → `glossary` → `check` → `build`
   - **ห้ามแก้ `notes/` หรือ `site/lessons/` ของบท 50 ขึ้นไปด้วยมือ** เพราะ gen รอบถัดไปจะเขียนทับ
3. **`HANDOFF.md` ที่ root ของ branch ที่ทำงานอยู่** เป็นโน้ตส่งไม้ต่อที่ commit ไว้ใน branch ทำให้โน้ตไม่หายแม้ไม่ได้ก๊อปจากแชต
   - **ก่อนเริ่มงานใน branch ไหน ให้อ่าน `HANDOFF.md` ของ branch นั้นก่อน**
   - **1 branch มีเจ้าของได้ทีละ 1 agent:** agent ที่รับต่อต้องเขียนชื่อตัวเองในบรรทัด `owner:` แล้ว commit ก่อนแก้อย่างอื่น ห้าม 2 agent push branch เดียวกันพร้อมกัน
   - ตอนใกล้ติด limit หรือตอนหยุดงาน ให้อัปเดต `HANDOFF.md`, commit และ push แล้วแปะ 3 บรรทัดเดียวกันในแชตให้ผู้เรียนก๊อปส่งอีกฝั่ง:
     ```text
     owner: <ชื่อ agent ที่ถือ branch นี้อยู่>
     1. branch / PR: <ชื่อ branch> / <PR #เลข หรือ "ยังไม่เปิด">
     2. ทำถึงขั้น: <Research | Write | Gen | Check | Build | อัปเดตผล Windows> ของบท NN
     3. ไฟล์ที่แก้ค้างและขั้นถัดไป: <path ที่ยังไม่ commit หรือยังไม่เสร็จ> → <สิ่งที่ต้องทำต่อ>
     ```
   - เมื่อบทนั้น merge แล้ว ให้ลบ `HANDOFF.md` ใน PR ถัดไป หรือเขียนในไฟล์ว่า `จบแล้ว`
4. **สถานะความคืบหน้า** ยึดหัวข้อ 9 ของไฟล์นี้และ `site/data/lessons.json`
   - ใครทำบทจบ เปิด PR หรืออัปเดต PR ต้องแก้ทั้งสองที่ใน PR นั้นเลย
5. **ไม่มี agent ตัวไหน merge PR, force-push, แก้ CI หรือติด tag เอง** ผู้เรียนเป็นคนทำ (หัวข้อ 8)
