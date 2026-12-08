# บท 02: สร้างโครงโฟลเดอร์ D:\hermes-learn

- Phase 0: เตรียมเครื่อง · anatomy: `host` · shell: CMD · issue [#7](https://github.com/jjayna001z/hermes-anatomy/issues/7)
- หน้าเว็บ: `site/lessons/02-folders.html` (ล่าสุด) และ `/v/02/` (snapshot หลังติด tag `lesson-02`)
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

บทสั้น: สร้างโฟลเดอร์ 3 ตัวที่ทุกบทหลังจากนี้ใช้ แล้วรู้ว่าแต่ละตัวจะไปจับคู่กับอะไรใน Docker
ส่วน `hermes-anatomy` **ยังไม่สร้าง** เพราะ `git clone` ในบท 08 เป็นคนสร้างเอง

> **ยืนยันบน Windows แล้ว (ขั้นที่ 1-4):** ผู้เรียนรันบนเครื่องจริงแล้ว output ของขั้นที่ 4 ตรงกับบท (บันทึกใน CHANGELOG หัวข้อ lesson-04)

## 1. โครงที่ได้หลังจบบท

```text
D:\hermes-learn\
├── hermes-docker\    ← บทนี้สร้าง (ว่าง) · บท 20 ใส่ compose.yaml และ .env
├── hermes-data\      ← บทนี้สร้าง (ว่าง) · บท 21 Hermes เขียน config/sessions/logs ลงที่นี่
├── docker-disk\      ← บทนี้สร้าง (ว่าง) · บท 07 Docker Desktop ย้ายดิสก์มาที่นี่
└── hermes-anatomy\   ← ยังไม่มี · บท 08 git clone สร้างให้
```

## 2. ทำไม Hermes ถึงเกี่ยวกับเรื่องนี้ (อ้างอิงโค้ด)

- `Dockerfile:503` `ENV HERMES_HOME=/opt/data` = Hermes ใน container เก็บข้อมูลทั้งหมดไว้ที่ `/opt/data`
- `Dockerfile:557` `VOLUME [ "/opt/data" ]` = image ประกาศว่า `/opt/data` ควรถูก mount มาจากข้างนอก
- `docker-compose.yml:37` `- ~/.hermes:/opt/data` และ `docker-compose.windows.yml:18` `- ${USERPROFILE}/.hermes:/opt/data`
  = upstream เอาข้อมูลไว้ในโฟลเดอร์ผู้ใช้บนไดรฟ์ C: เราเปลี่ยนเป็น `D:\hermes-learn\hermes-data` ในบท 20
- `docker/stage2-hook.sh:350-364` คำสั่ง `as_hermes mkdir -p "$HERMES_HOME/backups" ... "$HERMES_HOME/platforms/pairing"`
  (`as_hermes` = ฟังก์ชันที่ `docker/stage2-hook.sh:24` รันคำสั่งเป็น user hermes)
  = ตอน container บูต Hermes สร้างโฟลเดอร์ย่อย 14 ตัว (`backups`, `cron`, `sessions`, `logs`, `logs/gateways`, `hooks`,
  `memories`, `skills`, `skins`, `plans`, `workspace`, `home`, `pairing`, `platforms/pairing`) ใน `/opt/data`
  ซึ่งจะไปโผล่ใน `D:\hermes-learn\hermes-data` (บท 21) บทนี้จึงสร้างแค่โฟลเดอร์ว่าง ไม่ต้องสร้างโฟลเดอร์ย่อยเอง
- repo นี้: `.gitignore:7-8` กัน `hermes-data/` ไม่ให้ขึ้น GitHub และ `compose.yaml:23` `./:/repo:ro`
  จับคู่ `D:\hermes-learn\hermes-anatomy` ↔ `/repo` ในบท 09

ทดสอบใน cloud ว่า compose อ่าน path แบบ `D:\...` เป็น bind mount (ผลจริงจาก `docker compose config`
ของไฟล์ทดลองที่มีบรรทัด `- D:\hermes-learn\hermes-data:/opt/data` ตัวอย่างล่วงหน้าของบท 20):

```yaml
    volumes:
      - type: bind
        source: D:\hermes-learn\hermes-data
        target: /opt/data
        bind: {}
```

## 3. ข้อมูลวิ่งยังไง

1. `mkdir hermes-docker hermes-data docker-disk` ใน CMD → `cmd.exe` แยกชื่อด้วยช่องว่าง ได้ 3 โฟลเดอร์
2. Windows สร้างโฟลเดอร์ว่าง 3 ตัวบนไดรฟ์ D: → `dir` / File Explorer เห็น
3. (บท 20) `compose.yaml` ใน `hermes-docker` เขียน `D:\hermes-learn\hermes-data:/opt/data`
4. (บท 21) Docker Engine จับคู่ `hermes-data` ↔ `/opt/data` ซึ่งคือ `HERMES_HOME` (`Dockerfile:503`)
5. (บท 21) `stage2-hook.sh:350` สร้าง `sessions`, `logs`, `memories`, `skills` ฯลฯ → โผล่ใน `D:\hermes-learn\hermes-data` ทันที

## 4. รูปแบบข้อมูล: โฟลเดอร์ทั้ง 4

| field (โฟลเดอร์) | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `hermes-docker` | โฟลเดอร์ (ไม่ mount) | ที่ตั้ง `compose.yaml` และ `.env` ของ Hermes | บทนี้ (`mkdir`), บท 20 ใส่ไฟล์ | `docker compose` บน Windows | ไม่มี (compose อ่านบน host แล้วส่งค่าเข้า container) | `D:\hermes-learn\hermes-docker` |
| `hermes-data` | bind mount | ข้อมูลทั้งหมดของ Hermes (config, sessions, memory, skills, logs) | บทนี้ (`mkdir`), Hermes (`stage2-hook.sh:350`) | Hermes (`HERMES_HOME`), คุณ (`type`, VS Code) | `/opt/data` | `D:\hermes-learn\hermes-data` |
| `docker-disk` | โฟลเดอร์ของ Docker Desktop | ดิสก์เสมือนของ WSL2 ที่เก็บ image, container, volume ทั้งหมด | บทนี้ (`mkdir`), Docker Desktop (บท 07) | Docker Desktop | ไม่มี (อยู่ใต้ทุก container) | `D:\hermes-learn\docker-disk` |
| `hermes-anatomy` | git repo | repo บทเรียนนี้ + `upstream/hermes-agent` | `git clone` (บท 08) | `compose.yaml` ของ repo (service `web`) | `/repo` (อ่านอย่างเดียว) | `D:\hermes-learn\hermes-anatomy` |

ชื่อไฟล์ดิสก์ที่ Docker Desktop สร้างใน `docker-disk`: ยังไม่ยืนยัน (จะดูของจริงในบท 07)

## 5. ขั้นตอนบนเครื่องผู้เรียน

ขั้นที่ 1-4: **ยืนยันบน Windows แล้ว** · ขั้นที่ 5-6: ยังไม่ได้ทดสอบบน Windows · ใช้ CMD (Win+R → `cmd`) ไม่ต้อง Run as administrator

#### ขั้นที่ 1: สร้าง `D:\hermes-learn`

1. **ทำไปเพื่ออะไร:** สร้างโฟลเดอร์แม่ของทุกอย่างในโปรเจกต์นี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ (เช่น `C:\Users\<ชื่อคุณ>`)
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn
   ```
4. **อธิบาย:** `mkdir` = สร้างโฟลเดอร์ · `D:\hermes-learn` = absolute path (path เต็มตั้งแต่ไดรฟ์) จึงไม่ต้อง `cd` ไปก่อน · เปลี่ยนอะไร: เกิดโฟลเดอร์ว่างบน D:
5. **ผลที่ควรเห็น:** ไม่มีข้อความ ขึ้น prompt ใหม่ = สำเร็จ
6. **ถ้า error:**
   - `A subdirectory or file D:\hermes-learn already exists.` = มีอยู่แล้ว ใช้ต่อได้ (ดูขั้นที่ 4 ว่ามีอะไรอยู่ข้างในบ้าง)
   - `The system cannot find the path specified.` = ไม่มีไดรฟ์ D: หยุดแล้วบอก Claude
   - `Access is denied.` = ไม่มีสิทธิ์เขียนที่ `D:\`
   - `The device is not ready.` = D: เป็นช่อง DVD หรือ card reader ที่ว่าง ไม่ใช่ดิสก์ หยุดแล้วบอก Claude
   - ย้อนกลับ: `rmdir D:\hermes-learn` (ลบได้เฉพาะตอนยังว่าง ถ้ามีของข้างในจะได้ `The directory is not empty.`)

#### ขั้นที่ 2: เข้าไปใน `D:\hermes-learn`

1. **ทำไปเพื่ออะไร:** ให้คำสั่งถัดไปสร้างโฟลเดอร์ข้างในนี้ด้วยชื่อสั้น ๆ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn
   ```
4. **อธิบาย:** `/d` = เปลี่ยนไดรฟ์ไปด้วย (ถ้าไม่ใส่ แล้วอยู่ C: prompt จะไม่ย้าย) · เปลี่ยนอะไร: แค่ current directory ของหน้าต่างนี้
5. **ผลที่ควรเห็น:** `D:\hermes-learn>`
6. **ถ้า error:** `The system cannot find the path specified.` = ขั้นที่ 1 ยังไม่สำเร็จ หรือพิมพ์ชื่อผิด · prompt ยังเป็น `C:\...>` = ลืม `/d`

#### ขั้นที่ 3: สร้างโฟลเดอร์ย่อย 3 ตัวในคำสั่งเดียว

1. **ทำไปเพื่ออะไร:** สร้างที่เก็บ compose, ข้อมูล Hermes และดิสก์ Docker
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn`
3. **คำสั่ง:**
   ```cmd
   mkdir hermes-docker hermes-data docker-disk
   ```
4. **อธิบาย:** CMD แยกคำด้วยช่องว่าง `mkdir` จึงได้ชื่อ 3 ตัวและสร้างทีละตัว (กับดักเดียวกับ `mkdir my folder` ในบท 01 แต่ครั้งนี้ตั้งใจ) · ชื่อเป็น relative path จึงอยู่ใต้ `D:\hermes-learn` · ใช้ `-` ไม่ใช้ช่องว่าง เพื่อไม่ต้องใส่ `"..."` ทุกครั้ง · เปลี่ยนอะไร: เกิดโฟลเดอร์ว่าง 3 ตัว
5. **ผลที่ควรเห็น:** ไม่มีข้อความ ขึ้น `D:\hermes-learn>` ใหม่
6. **ถ้า error:**
   - `A subdirectory or file hermes-data already exists.` = ตัวนั้นมีแล้ว ตัวอื่นยังถูกสร้างตามปกติ
   - เผลอรันใน PowerShell (prompt ขึ้นต้นด้วย `PS`) = `mkdir` ของ PowerShell รับหลายชื่อแบบนี้ไม่เหมือน CMD ผลอาจเป็น error หรือโฟลเดอร์ไม่ครบ ให้ดูด้วย `dir` ลบส่วนที่ผิด แล้วทำใหม่ใน CMD
   - พิมพ์ชื่อผิด เช่น `hermes_data` = เปลี่ยนชื่อด้วย `ren hermes_data hermes-data`
   - ย้อนกลับ: `rmdir hermes-docker`, `rmdir hermes-data`, `rmdir docker-disk` (ทีละคำสั่ง ลบได้เฉพาะโฟลเดอร์ว่าง)

#### ขั้นที่ 4: ตรวจโครง 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่ามี 3 โฟลเดอร์ชื่อถูกต้อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn`
3. **คำสั่ง:**
   ```cmd
   dir
   ```
4. **อธิบาย:** `dir` ไม่ใส่ path = ดู current directory · `<DIR>` = โฟลเดอร์ · `.` = โฟลเดอร์นี้, `..` = โฟลเดอร์แม่ (อาจไม่มีบางไดรฟ์ ดูข้างล่าง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจากเครื่องผู้เรียน):**
   ```text
    Volume in drive D is New Volume
    Volume Serial Number is 6C72-C1E2

    Directory of D:\hermes-learn

   12/03/26  11:38 AM    <DIR>          .
   12/03/26  11:38 AM    <DIR>          docker-disk
   12/03/26  11:38 AM    <DIR>          hermes-data
   12/03/26  11:38 AM    <DIR>          hermes-docker
                  0 File(s)              0 bytes
                  4 Dir(s)  305,603,203,072 bytes free
   ```
   ต้องเห็น `docker-disk`, `hermes-data`, `hermes-docker` ครบ ไม่มี `hermes-anatomy`
   ส่วนที่ต่างได้ตามเครื่อง: ชื่อไดรฟ์ (`New Volume`), serial, รูปแบบวันที่ (ปี 2 หลัก `12/03/26` หรือ 4 หลัก), ที่ว่าง
   ถ้าไดรฟ์ไม่มีชื่อ บรรทัดแรกจะเป็น `Volume in drive D has no label.`
   บนเครื่องผู้เรียน **ไม่มีแถว `..`** จึงนับได้ `4 Dir(s)` (`.` + 3 โฟลเดอร์) บางเครื่องจะมีแถว `..` และได้ `5 Dir(s)` ทั้งสองแบบถูก
   สาเหตุที่ไม่มี `..` ยังไม่ยืนยัน (อาจเกี่ยวกับชนิด filesystem ของไดรฟ์ เช่น exFAT)
6. **ถ้า error:** มีโฟลเดอร์เกินหรือชื่อผิด = แก้ตามขั้นที่ 3 · ถ้ามี `hermes-anatomy` อยู่แล้วและว่าง ลบด้วย `rmdir hermes-anatomy` ได้ (บท 08 จะ clone ลงโฟลเดอร์ที่มีไฟล์อยู่ไม่ได้)

#### ขั้นที่ 5: เปิดดูใน File Explorer

1. **ทำไปเพื่ออะไร:** เห็นโครงเดียวกันในหน้าต่างกราฟิก (ใช้เปิดไฟล์ใน `hermes-data` บ่อยในบทหลัง ๆ)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn`
3. **คำสั่ง:**
   ```cmd
   explorer .
   ```
4. **อธิบาย:** `explorer` = File Explorer · `.` = current directory (ต้องเว้นวรรคก่อน `.`) · เปลี่ยนอะไร: ไม่เปลี่ยน แค่เปิดหน้าต่าง
5. **ผลที่ควรเห็น:** หน้าต่าง File Explorer เปิดที่ `D:\hermes-learn` มี 3 โฟลเดอร์ แถบที่อยู่ด้านบนแสดง `This PC > New Volume (D:) > hermes-learn` (ชื่อไดรฟ์ตามเครื่องผู้เรียน ของคุณอาจต่าง)
6. **ถ้า error:** เปิดไปที่ Home หรือ Documents = ลืม `.` หรือไม่ได้เว้นวรรค · หน้าต่างไปโผล่ข้างหลัง = ดูที่ taskbar

#### ขั้นที่ 6 (ทางเลือก): ย้อนกลับทั้งหมด

1. **ทำไปเพื่ออะไร:** เริ่มใหม่ทั้งโครง ถ้าสร้างผิดจนงง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\` (ต้องออกจาก `D:\hermes-learn` ก่อน ด้วย `cd /d D:\`)
3. **คำสั่ง:**
   ```cmd
   rmdir /s D:\hermes-learn
   ```
4. **อธิบาย:** `/s` = ลบทั้งโฟลเดอร์และทุกอย่างข้างใน ถาวร ไม่ผ่านถังขยะ · ไม่ใส่ `/q` เพื่อให้ถามก่อน
5. **ผลที่ควรเห็น:** `D:\hermes-learn, Are you sure (Y/N)?` → พิมพ์ `Y` Enter
6. **ถ้า error:** `The process cannot access the file because it is being used by another process.` = มีหน้าต่าง CMD อื่นยืนอยู่ในโฟลเดอร์นั้น (หรือโปรแกรมเปิดไฟล์ข้างในค้างไว้) ไฟล์และโฟลเดอร์ย่อยที่ลบได้ถูกลบไปแล้ว ปิดหน้าต่างนั้นแล้วรันซ้ำ · **ห้ามใช้หลังบท 07** เพราะจะลบดิสก์ Docker, repo และข้อมูล Hermes ไปด้วย

## 6. ขั้นตอน GitHub ท้ายบท

ยังไม่มี `gh` (ติดตั้งบท 03, login บท 05) ทำใน **[เบราว์เซอร์]** เหมือนบท 01 · บนเครื่อง: ไม่เปลี่ยนทุกขั้น

1. **ตรวจ PR** [เบราว์เซอร์] `https://github.com/jjayna001z/hermes-anatomy/pull/8` → แท็บ **Files changed** → **Conversation** ดู ✓ **pages / build** · ✗ สีแดง = แปะบรรทัด `ผิด:` กลับมา ห้าม merge
2. **merge** [เบราว์เซอร์] หน้า PR → ▾ → **Create a merge commit** → **Merge pull request** → **Confirm merge** · บน GitHub: `main` ได้บทนี้ · ผลที่ควรเห็น: ป้าย **Merged** · undo: ปุ่ม **Revert**
3. **ติด tag `lesson-02`** [เบราว์เซอร์] `https://github.com/jjayna001z/hermes-anatomy/releases/new` → **Choose a tag** พิมพ์ `lesson-02` → **Create new tag: lesson-02 on publish** → **Target** = `main` → title `บท 02: สร้างโครงโฟลเดอร์ D:\hermes-learn` → **Publish release** · บน GitHub: เกิด tag · `Tag already exists` = มีแล้ว
4. **build `/v/02/`** [เบราว์เซอร์] `https://github.com/jjayna001z/hermes-anatomy/actions/workflows/pages.yml` → **Run workflow** → `main` · ผลที่ควรเห็น: `https://jjayna001z.github.io/hermes-anatomy/v/02/` เปิดได้ · 404 = รันก่อนมี tag ให้รันอีกรอบ

## 7. คำถามค้าง

- ปิดแล้ว: ผู้เรียนรันขั้นที่ 4 (`dir`) บน Windows แล้ว โครงถูกต้อง (ต่างแค่ชื่อไดรฟ์ รูปแบบวันที่ และไม่มีแถว `..`)
- เปิดใหม่: ทำไม `D:\hermes-learn` ไม่มีแถว `..` ยังไม่ยืนยัน (อาจเป็น filesystem ของไดรฟ์ D: จะเช็กก่อนบท 07)

## 8. Definition of Done

- [x] `notes/02-folders.md`, หน้า `lessons/02-folders.html`, flow 1 ชุด
- [x] `docker compose run --rm check` ผ่าน (ทดสอบใน cloud)
- [x] ผู้เรียนรันขั้นที่ 1-4 บน Windows และแปะ output ขั้นที่ 4
- [x] ผู้เรียน merge PR, ติด tag `lesson-02`

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 9. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| absolute path (path เต็ม) | path ที่เริ่มจากไดรฟ์ เช่น `D:\hermes-learn\hermes-docker` ยืนอยู่ที่ไหนก็ชี้ที่เดิม | เหมือนบอกที่อยู่ครบตั้งแต่จังหวัด ใครอยู่ที่ไหนก็หาเจอ |
| relative path (path สัมพัทธ์) | path ที่นับจากโฟลเดอร์ปัจจุบัน เช่น `hermes-data` หรือ `.\shared` ผลจึงขึ้นกับว่ายืนอยู่ที่ไหน | เหมือนบอกทางว่า "เดินไปอีกสองห้อง" ได้ผลต่างกันถ้าเริ่มจากคนละห้อง |
| เครื่องหมายคำพูดรอบ path | path ที่มีช่องว่างต้องครอบด้วย `"..."` ไม่อย่างนั้น shell จะตัดเป็นหลายคำ | เหมือนเขียนชื่อ "ร้าน ข้าวมันไก่ ป้าแดง" ในวงเล็บเดียว จะได้ไม่มีคนเข้าใจว่าเป็นสามร้าน |
| แยกโฟลเดอร์โปรแกรม / ตั้งค่า / ข้อมูล | โครง `D:\hermes-learn` แยก repo บทเรียน, ไฟล์สั่งรัน (`hermes-docker`) และข้อมูลของ Hermes (`hermes-data`) ออกจากกัน ลบหรืออัปเดตอย่างหนึ่งไม่กระทบอีกอย่าง | เหมือนแยกตู้ใส่เครื่องครัว ตู้ใส่สูตรอาหาร และตู้เย็นใส่วัตถุดิบ เปลี่ยนเครื่องครัวใหม่วัตถุดิบก็ไม่หาย |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [path](01-open-cmd.md) (บท 01) · [current directory (โฟลเดอร์ปัจจุบัน)](01-open-cmd.md) (บท 01)
<!-- glossary:end -->
