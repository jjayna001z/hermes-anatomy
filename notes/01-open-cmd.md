# บท 01: เปิด CMD และ PowerShell

- Phase 0: เตรียมเครื่อง · anatomy: `host` · shell: CMD, PowerShell · issue [#5](https://github.com/jjayna001z/hermes-anatomy/issues/5)
- หน้าเว็บ: `site/lessons/01-open-cmd.html` (ล่าสุด) และ `/v/01/` (snapshot หลังติด tag `lesson-01`)
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

บทนี้คือการจับ "พวงมาลัย" ครั้งแรก ทุกบทหลังจากนี้ (ติดตั้ง Git, Docker, รัน Hermes) สั่งงานผ่านหน้าต่างคำสั่ง
จบบทแล้วคุณจะเปิด CMD และ PowerShell ได้ อ่าน prompt ออก ย้ายโฟลเดอร์ ดูไฟล์ สร้างและลบโฟลเดอร์ฝึกหัดได้
และรู้ว่าสอง shell นี้ต่างกันตรงไหนบ้าง

> **ยืนยันบน Windows แล้ว:** ผู้เรียนรันทุกขั้นบนเครื่องจริงแล้ว output ตรงกับบท (บันทึกใน CHANGELOG หัวข้อ lesson-02)

## 1. ศัพท์ใหม่ในบทนี้

| คำ | ความหมายสั้น ๆ |
|---|---|
| terminal / หน้าต่างคำสั่ง | หน้าต่างที่พิมพ์คำสั่งเป็นตัวอักษรแทนการคลิก |
| shell | โปรแกรมที่อ่านคำสั่งที่พิมพ์ แล้วสั่งให้ Windows ทำ (CMD และ PowerShell คือ shell สองตัว) |
| CMD (`cmd.exe`) | Command Prompt, shell ดั้งเดิมของ Windows ที่บทเรียนนี้ใช้เป็นหลัก |
| PowerShell (`powershell.exe`) | shell รุ่นใหม่กว่าของ Windows คำสั่งและ syntax ต่างจาก CMD |
| prompt | ข้อความหน้าเคอร์เซอร์ที่บอกว่าตอนนี้อยู่โฟลเดอร์ไหน เช่น `C:\Users\student>` |
| current directory | โฟลเดอร์ที่ shell "ยืนอยู่" ตอนนี้ คำสั่งที่ไม่ระบุ path จะทำงานในโฟลเดอร์นี้ |
| drive (ไดรฟ์) | ดิสก์หรือพาร์ทิชันที่มีตัวอักษร เช่น `C:` `D:` |
| path | ที่อยู่ของไฟล์/โฟลเดอร์ เช่น `D:\practice-01\my folder` |
| flag / switch | ตัวเลือกที่ต่อท้ายคำสั่ง ใน CMD ขึ้นต้นด้วย `/` เช่น `/d` ใน PowerShell ขึ้นต้นด้วย `-` |
| environment variable | ค่าที่ Windows ฝากไว้ให้ทุกโปรแกรมอ่าน เช่น `USERPROFILE` = โฟลเดอร์ของผู้ใช้ |
| alias | ชื่อเล่นของคำสั่ง เช่นใน PowerShell `ls` และ `dir` คือชื่อเล่นของ `Get-ChildItem` |

## 2. บทนี้อยู่ตรงไหนบนแผนที่

ชิ้น **CMD / PowerShell** ในกรอบ **Windows host** (ซ้ายสุดของแผนที่) ทุกคำสั่งในบทนี้รันบน Windows ตรง ๆ
ยังไม่แตะ Docker Desktop, container หรือ bind mount เลย แต่ต่อไปทุกคำสั่ง `docker ...` ก็จะเริ่มจากหน้าต่างนี้

## 3. ทำไม Hermes ถึงเกี่ยวกับเรื่องนี้ (อ้างอิงโค้ด)

- `README.md:43` หัวข้อ `### Windows (native, PowerShell)` และ `README.md:50` คำสั่ง `iex (irm https://hermes-agent.nousresearch.com/install.ps1)`
  คือวิธีติดตั้ง Hermes ลง Windows ตรง ๆ ด้วย PowerShell **เราจะไม่ใช้วิธีนี้** เพราะโปรเจกต์นี้รัน Hermes ใน Docker
  (`irm` = ดาวน์โหลดสคริปต์, `iex` = รันสิ่งที่ดาวน์โหลดมาทันที) แต่ต้องอ่านออกว่าเป็นคำสั่ง PowerShell ไม่ใช่ CMD
- `README.md:61` เขียน path ว่า `%LOCALAPPDATA%\hermes` = รูปแบบตัวแปรแบบ CMD (`%ชื่อ%`)
- `docker-compose.windows.yml:18` `- ${USERPROFILE}/.hermes:/opt/data`
  = ไฟล์ compose ของ upstream อ่านตัวแปร `USERPROFILE` ของ Windows (รูปแบบ `${ชื่อ}` ของ compose)
  ตัวแปรเดียวกันนี้ใน CMD เขียน `%USERPROFILE%` ใน PowerShell เขียน `$env:USERPROFILE` (ขั้นที่ 8 และ 17)
  เราจะเขียน `compose.yaml` ของเราเองให้ชี้ `D:\hermes-learn\hermes-data` แทนในบท 20
- `skills/autonomous-ai-agents/hermes-agent/references/windows-quirks.md:3` ระบุว่า Hermes แบบ native ใช้ได้ใน
  PowerShell, cmd, Windows Terminal ฯลฯ (เป็นข้อมูลของการติดตั้งแบบ native ไม่ใช่แบบ Docker ที่เราใช้)

ทดสอบใน cloud ว่า compose แทนค่า `${USERPROFILE}` จริง (ผลจริงจาก `docker compose -f docker-compose.windows.yml config`):

```yaml
# USERPROFILE=C:\Users\student
      - type: bind
        source: C:\Users\student/.hermes
        target: /opt/data
```

```text
# ไม่มี USERPROFILE
level=warning msg="The \"USERPROFILE\" variable is not set. Defaulting to a blank string."
        source: /.hermes
```

## 4. ข้อมูลวิ่งยังไง

### 4.1 พิมพ์ `dir` แล้วเกิดอะไรขึ้น

1. คุณพิมพ์ `dir` แล้วกด Enter ในหน้าต่าง console
2. หน้าต่างส่งบรรทัดนั้นให้ `cmd.exe`
3. `cmd.exe` แทนค่าตัวแปร `%...%` (ถ้ามี) แยกคำด้วยช่องว่าง แล้วพบว่า `dir` เป็นคำสั่งในตัว (internal command)
4. `cmd.exe` ขอรายชื่อไฟล์ของ current directory (`D:\practice-01`) จากระบบไฟล์ของ Windows
5. ระบบไฟล์ตอบรายชื่อ วันที่ ขนาด กลับมา
6. `cmd.exe` จัดรูปแบบเป็นตาราง พิมพ์ลงหน้าต่าง ตั้ง `ERRORLEVEL` (0 = สำเร็จ) แล้วแสดง prompt ใหม่

### 4.2 `USERPROFILE` เดินทางไปถึง Docker ยังไง

1. ตอน login Windows ตั้ง environment variable ให้ผู้ใช้ เช่น `USERPROFILE=C:\Users\<ชื่อคุณ>`
2. ทุกหน้าต่างที่เปิดใหม่ได้ "สำเนา" ของตัวแปรชุดนี้
3. CMD อ่านด้วย `%USERPROFILE%` / PowerShell อ่านด้วย `$env:USERPROFILE` (`%USERPROFILE%` ใน PowerShell เป็นแค่ตัวอักษรธรรมดา)
4. ในอนาคต เมื่อรัน `docker compose` จากหน้าต่างนี้ compose ได้สำเนาตัวแปรไปด้วย แล้วแทน `${USERPROFILE}` ในไฟล์
5. ผลคือ bind mount `C:\Users\<ชื่อคุณ>/.hermes` ↔ `/opt/data` ใน container (payload จริงในข้อ 3)

## 5. รูปแบบข้อมูล: สถานะของหน้าต่างคำสั่ง

ทุกหน้าต่าง CMD / PowerShell ถือข้อมูลชุดหนึ่งไว้ในหน่วยความจำ ปิดหน้าต่างแล้วหายหมด (ไม่มีไฟล์บน D:)

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| current directory | path | โฟลเดอร์ที่ยืนอยู่ ดูด้วย `cd` (CMD) / `pwd` (PowerShell) CMD จำแยกไว้ทีละไดรฟ์ | `cd`, `cd /d`, `D:` | ทุกคำสั่งที่ไม่ระบุ path เต็ม | ไม่มี (อยู่บน Windows host) | ไม่มี (อยู่ในหน่วยความจำ) |
| `PROMPT` | string | รูปแบบ prompt ของ CMD ค่าเริ่มต้น `$P$G` = path + `>` | Windows / คำสั่ง `prompt` | `cmd.exe` | ไม่มี | ไม่มี |
| `USERPROFILE` | path | โฟลเดอร์ผู้ใช้ เช่น `C:\Users\student` | Windows ตั้งตอน login | CMD `%USERPROFILE%`, PowerShell `$env:USERPROFILE`, `docker-compose.windows.yml:18` `${USERPROFILE}` | ไม่มี จนกว่าจะส่งเข้าไปด้วย `environment:` (บท 12) | ไม่มี |
| `PATH` | รายการ path คั่นด้วย `;` | โฟลเดอร์ที่ shell ไปหาโปรแกรม เช่น `git.exe` (สำคัญในบท 03) | Windows / ตัวติดตั้งโปรแกรม | `cmd.exe`, `powershell.exe` | container มี `PATH` ของตัวเองแยกกัน | ไม่มี |
| `ERRORLEVEL` (CMD) / `$LASTEXITCODE` (PowerShell) | ตัวเลข | ผลของโปรแกรมล่าสุด 0 = สำเร็จ ไม่ใช่ 0 = ล้มเหลว | ทุกคำสั่ง | สคริปต์, คุณเอง (`echo %ERRORLEVEL%`) | ใน container ใช้ `$?` | ไม่มี |

หมายเหตุ: `$LASTEXITCODE` ของ PowerShell เก็บเฉพาะผลของโปรแกรมภายนอก (เช่น `git.exe`) ไม่ใช่ cmdlet

## 6. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้น: **ยืนยันบน Windows แล้ว** · ตัวอย่าง output ใช้ชื่อผู้ใช้ `student` ของคุณจะเป็นชื่อจริงของเครื่อง
· ถ้า Windows ตั้งภาษาไทย ข้อความบางส่วนอาจเป็นภาษาไทยและวันที่เป็น พ.ศ. ไม่เป็นไร ให้ดูโครงสร้างให้ตรงกัน

### ส่วน A: CMD

#### ขั้นที่ 1: เปิด CMD

1. **ทำไปเพื่ออะไร:** เปิดหน้าต่างคำสั่ง CMD ครั้งแรก
2. **เปิดที่ไหน:** [CMD] ยังไม่ต้องอยู่โฟลเดอร์ไหน เริ่มจากหน้า Desktop
3. **ทำ:** กดปุ่ม Windows ค้างไว้แล้วกด `R` (Win+R) → หน้าต่าง **Run** โผล่ → พิมพ์ `cmd` → กด Enter
4. **อธิบาย:** Win+R เปิดกล่อง Run ที่สั่งเปิดโปรแกรมด้วยชื่อ `cmd` = `cmd.exe` (Command Prompt)
   บน Windows 11 บางเครื่องจะเปิดใน **Windows Terminal** (หน้าต่างที่มีแท็บ) แท็บชื่อ **Command Prompt** ก็คือ CMD เหมือนกัน
   เปลี่ยนอะไร: ไม่เปลี่ยนอะไรบนเครื่อง แค่เปิดโปรแกรม
5. **ผลที่ควรเห็น:**
   ```text
   Microsoft Windows [Version 10.0.22631.4602]
   (c) Microsoft Corporation. All rights reserved.

   C:\Users\student>
   ```
6. **ถ้า error:** Win+R ไม่มีอะไรขึ้น = กดปุ่ม Start พิมพ์ `cmd` แล้วคลิก **Command Prompt** ·
   เปิดแล้วหัวหน้าต่างมีคำว่า **Administrator** = เปิดแบบสิทธิ์ผู้ดูแล บทนี้ไม่ต้องใช้ ให้ปิดแล้วเปิดใหม่ด้วย Win+R ·
   ย้อนกลับ: ปิดหน้าต่างหรือพิมพ์ `exit`

#### ขั้นที่ 2: เช็กเวอร์ชัน Windows 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าเครื่องเป็น Windows 10 หรือ 11 (บท 06-07 ต้องใช้)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `C:\Users\<ชื่อคุณ>` (ที่ไหนก็ได้)
3. **คำสั่ง:**
   ```cmd
   ver
   ```
4. **อธิบาย:** `ver` = version แสดงเวอร์ชัน Windows ไม่มี flag · ตัวเลขช่องที่ 3 คือ build: ต่ำกว่า 22000 = Windows 10, ตั้งแต่ 22000 = Windows 11 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดว่างหนึ่งบรรทัด แล้ว `Microsoft Windows [Version 10.0.22631.4602]` (เลขของคุณอาจต่าง)
6. **ถ้า error:** `ver : The term 'ver' is not recognized as the name of a cmdlet ...` = พิมพ์อยู่ใน PowerShell ไม่ใช่ CMD (prompt ขึ้นต้นด้วย `PS`) ให้เปิด CMD ตามขั้นที่ 1 · ไม่มีอะไรต้องย้อน

#### ขั้นที่ 3: อ่าน prompt และดูว่าอยู่โฟลเดอร์ไหน

1. **ทำไปเพื่ออะไร:** รู้ว่า shell ยืนอยู่ที่โฟลเดอร์ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `C:\Users\<ชื่อคุณ>`
3. **คำสั่ง:**
   ```cmd
   cd
   ```
4. **อธิบาย:** prompt `C:\Users\student>` อ่านว่า "อยู่ไดรฟ์ `C:` โฟลเดอร์ `\Users\student` และ `>` = พร้อมรับคำสั่ง" ·
   `cd` = change directory ถ้าไม่ใส่อะไรต่อท้าย CMD จะพิมพ์ current directory ออกมา · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** `C:\Users\student`
6. **ถ้า error:** ไม่น่ามี · ถ้าเห็น `C:\Windows\system32>` แปลว่าเปิดแบบ Administrator ดูขั้นที่ 1

#### ขั้นที่ 4: เช็กว่ามีไดรฟ์ D: และที่ว่างพอ 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่ามีไดรฟ์ `D:` เพราะทุกบทเก็บงานไว้ที่ `D:\hermes-learn` และดูที่ว่าง (Docker กินพื้นที่หลายสิบ GB)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `C:\Users\<ชื่อคุณ>` (ที่ไหนก็ได้)
3. **คำสั่ง:**
   ```cmd
   dir D:\
   ```
4. **อธิบาย:** `dir` = directory แสดงรายการไฟล์และโฟลเดอร์ · `D:\` = path ของรากไดรฟ์ D (`D:` = ไดรฟ์, `\` = ชั้นบนสุด) ·
   ใส่ path ให้ `dir` ได้โดยไม่ต้องย้ายไปที่นั่นก่อน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
    Volume in drive D is Data
    Volume Serial Number is 1A2B-3C4D

    Directory of D:\

   ...รายการไฟล์ที่มีอยู่แล้ว...
                  0 File(s)              0 bytes
                  3 Dir(s)  412,345,678,912 bytes free
   ```
   บรรทัดสุดท้าย `bytes free` = ที่ว่าง (412,345,678,912 bytes ≈ 384 GB ตามที่ File Explorer แสดง) ควรมีอย่างน้อย 60 GB สำหรับ Docker และ image ของ Hermes
   (Docker Desktop เก็บดิสก์ไว้ที่ C: เป็นค่าเริ่มต้น บท 07 จะย้ายมาที่ `D:\hermes-learn\docker-disk` อยากรู้ที่ว่างของ C: ด้วยให้รัน `dir C:\` ดูบรรทัดสุดท้ายเหมือนกัน)
6. **ถ้า error:** `The system cannot find the path specified.` หรือ `The device is not ready.` = ไม่มีไดรฟ์ D: (หรือ D: เป็นช่อง DVD)
   **หยุดแล้วบอก Claude** เพราะต้องปรับทุกบทให้ใช้ไดรฟ์อื่น · `Volume in drive D has no label.` = ไดรฟ์ไม่มีชื่อ ไม่ใช่ error · ไม่มีอะไรต้องย้อน

#### ขั้นที่ 5: ย้ายไปไดรฟ์ D: ด้วย `cd /d`

1. **ทำไปเพื่ออะไร:** ให้ shell ยืนอยู่ที่ `D:\` ก่อนสร้างโฟลเดอร์ฝึก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `C:\Users\<ชื่อคุณ>`
3. **คำสั่ง:**
   ```cmd
   cd /d D:\
   ```
4. **อธิบาย:** `cd` = เปลี่ยนโฟลเดอร์ · `/d` = drive เปลี่ยนไดรฟ์ไปพร้อมกันด้วย (ถ้าไม่ใส่ CMD จะไม่ย้ายข้ามไดรฟ์ ดูขั้นที่ 8-10) · `D:\` = ปลายทาง · เปลี่ยนอะไร: เฉพาะ current directory ของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น `D:\>`
6. **ถ้า error:** `The system cannot find the drive specified.` หรือ `The system cannot find the path specified.` = ไม่มีไดรฟ์ D: (ดูขั้นที่ 4) · ย้อนกลับ: `cd /d %USERPROFILE%`

#### ขั้นที่ 6: สร้างโฟลเดอร์ฝึก

1. **ทำไปเพื่ออะไร:** ลองสร้างโฟลเดอร์ด้วยคำสั่ง (โฟลเดอร์นี้จะลบทิ้งตอนจบบท ส่วนโครง `D:\hermes-learn` จริงทำในบท 02)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\`
3. **คำสั่ง:**
   ```cmd
   mkdir practice-01
   ```
4. **อธิบาย:** `mkdir` = make directory สร้างโฟลเดอร์ · `practice-01` = ชื่อโฟลเดอร์ เป็น path แบบสัมพัทธ์ (relative path) จึงสร้างใน current directory = `D:\practice-01` · เปลี่ยนอะไร: เกิดโฟลเดอร์ว่าง `D:\practice-01` บนดิสก์
5. **ผลที่ควรเห็น:** ไม่มีข้อความอะไรเลย แล้วขึ้น prompt `D:\>` ใหม่ = สำเร็จ (CMD เงียบเมื่อสำเร็จ)
6. **ถ้า error:** `A subdirectory or file practice-01 already exists.` = มีอยู่แล้ว ใช้ต่อได้เลย · `Access is denied.` = ไดรฟ์ห้ามเขียน · ย้อนกลับ: `rmdir practice-01` (ลบได้เฉพาะโฟลเดอร์ว่าง)

#### ขั้นที่ 7: ดูโฟลเดอร์ที่เพิ่งสร้าง

1. **ทำไปเพื่ออะไร:** ยืนยันว่า `practice-01` เกิดขึ้นจริง และหัดอ่าน output ของ `dir`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\`
3. **คำสั่ง:**
   ```cmd
   dir
   ```
4. **อธิบาย:** `dir` ไม่ใส่ path = ดู current directory · คอลัมน์: วันที่, เวลา, `<DIR>` = เป็นโฟลเดอร์ (ถ้าเป็นไฟล์จะเป็นขนาดเป็น bytes), ชื่อ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** มีบรรทัด `12/03/2026  10:15 AM    <DIR>          practice-01`
6. **ถ้า error:** ไม่เห็น `practice-01` = ขั้นที่ 6 ไม่สำเร็จ หรืออยู่ผิดโฟลเดอร์ (ดู prompt) · ไม่มีอะไรต้องย้อน

#### ขั้นที่ 8: กลับบ้าน (เตรียมทดลอง)

1. **ทำไปเพื่ออะไร:** กลับไปไดรฟ์ C: เพื่อทดลองว่าทำไม `cd` เฉย ๆ ข้ามไดรฟ์ไม่ได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\`
3. **คำสั่ง:**
   ```cmd
   cd /d %USERPROFILE%
   ```
4. **อธิบาย:** `%USERPROFILE%` = environment variable (CMD เขียนชื่อตัวแปรไว้ระหว่าง `%` สองตัว) CMD แทนค่าเป็น `C:\Users\student` ก่อนรัน `cd` · `/d` = เปลี่ยนไดรฟ์ด้วย · เปลี่ยนอะไร: current directory
5. **ผลที่ควรเห็น:** prompt `C:\Users\student>`
6. **ถ้า error:** prompt ไม่เปลี่ยนและไม่มีข้อความ = ลืม `/d` · ย้อนกลับ: `cd /d D:\`

#### ขั้นที่ 9: ลอง `cd` ข้ามไดรฟ์โดยไม่ใส่ `/d`

1. **ทำไปเพื่ออะไร:** เห็นกับตาว่า CMD จำ current directory แยกทีละไดรฟ์
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `C:\Users\<ชื่อคุณ>`
3. **คำสั่ง:**
   ```cmd
   cd D:\practice-01
   ```
4. **อธิบาย:** ไม่มี `/d` → CMD แค่จดว่า "ถ้ากลับไปไดรฟ์ D: ให้อยู่ที่ `D:\practice-01`" แต่ตัวเองยังยืนอยู่ C: เหมือนเดิม · เปลี่ยนอะไร: current directory ที่จำไว้ของไดรฟ์ D:
5. **ผลที่ควรเห็น:** ไม่มี error แต่ prompt ยังเป็น `C:\Users\student>` (นี่คือกับดักที่มือใหม่เจอบ่อย)
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มี `D:\practice-01` กลับไปทำขั้นที่ 6 · ไม่มีอะไรต้องย้อน

#### ขั้นที่ 10: สลับไดรฟ์ด้วยชื่อไดรฟ์

1. **ทำไปเพื่ออะไร:** ยืนยันว่า CMD จำโฟลเดอร์ของ D: ไว้จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `C:\Users\<ชื่อคุณ>`
3. **คำสั่ง:**
   ```cmd
   D:
   ```
4. **อธิบาย:** พิมพ์ตัวอักษรไดรฟ์ตามด้วย `:` = สลับไปไดรฟ์นั้น ไปโผล่ที่โฟลเดอร์ที่จำไว้ (จากขั้นที่ 9) · สรุป: ใช้ `cd /d <path>` ทีเดียวจบ ง่ายกว่า บทเรียนนี้จะใช้แบบนั้นเสมอ · เปลี่ยนอะไร: current directory
5. **ผลที่ควรเห็น:** prompt `D:\practice-01>`
6. **ถ้า error:** `The system cannot find the drive specified.` = ไม่มีไดรฟ์ D: · ย้อนกลับ: `C:`

#### ขั้นที่ 11: สร้างโฟลเดอร์ที่มีช่องว่างโดยลืมใส่เครื่องหมายคำพูด

1. **ทำไปเพื่ออะไร:** เห็นว่าช่องว่างแยกคำ ถ้าไม่ใส่ `"..."` จะได้ของผิด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\practice-01`
3. **คำสั่ง:**
   ```cmd
   mkdir my folder
   ```
4. **อธิบาย:** CMD แยกคำด้วยช่องว่าง `mkdir` จึงได้ชื่อมา 2 ตัวคือ `my` และ `folder` แล้วสร้างให้ทั้งสองโฟลเดอร์ · เปลี่ยนอะไร: เกิด `D:\practice-01\my` และ `D:\practice-01\folder`
5. **ผลที่ควรเห็น:** ไม่มีข้อความ แล้วถ้ารัน `dir` จะเห็น `<DIR> folder` และ `<DIR> my` สองบรรทัด
6. **ถ้า error:** `A subdirectory or file my already exists.` = เคยสร้างแล้ว · ย้อนกลับ: ขั้นที่ 12

#### ขั้นที่ 12: ลบสองโฟลเดอร์ที่สร้างผิด

1. **ทำไปเพื่ออะไร:** ย้อนผลของขั้นที่ 11
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\practice-01`
3. **คำสั่ง:**
   ```cmd
   rmdir my folder
   ```
4. **อธิบาย:** `rmdir` = remove directory ลบโฟลเดอร์ที่ **ว่าง** · ได้ 2 ชื่อเหมือนกัน (`my`, `folder`) จึงลบทั้งสอง · เปลี่ยนอะไร: สองโฟลเดอร์หายจากดิสก์ (ไม่ไปถังขยะ)
5. **ผลที่ควรเห็น:** ไม่มีข้อความ และ `dir` ไม่เห็น `my` กับ `folder` แล้ว
6. **ถ้า error:** `The directory is not empty.` = มีของข้างใน ตรวจด้วย `dir my` ก่อน · `The system cannot find the file specified.` = ไม่มีโฟลเดอร์ชื่อนั้น · undo: สร้างใหม่ด้วย `mkdir`

#### ขั้นที่ 13: สร้างโฟลเดอร์ที่มีช่องว่างแบบถูกต้อง

1. **ทำไปเพื่ออะไร:** ใช้เครื่องหมายคำพูดครอบ path ที่มีช่องว่าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\practice-01`
3. **คำสั่ง:**
   ```cmd
   mkdir "my folder"
   ```
4. **อธิบาย:** `"my folder"` = เครื่องหมายคำพูดบอกว่าทั้งก้อนเป็นชื่อเดียว · กฎนี้ใช้กับทุกคำสั่งทั้ง CMD และ PowerShell (เช่น `"C:\Program Files"`) · เปลี่ยนอะไร: เกิด `D:\practice-01\my folder`
5. **ผลที่ควรเห็น:** ไม่มีข้อความ, `dir` เห็น `<DIR>          my folder` บรรทัดเดียว
6. **ถ้า error:** `dir` เห็นสองโฟลเดอร์ชื่อแปลก `“my` และ `folder”` = ใช้เครื่องหมายคำพูดผิดแบบ (“ ” ที่ก๊อปจากโปรแกรมเอกสาร) Windows ไม่ถือว่าเป็นเครื่องหมายคำพูด ช่องว่างจึงยังแยกคำ ให้พิมพ์ `"` จากแป้นพิมพ์เอง (โฟลเดอร์แปลกสองตัวจะถูกลบไปพร้อมกันในขั้นที่ 21) · undo: `rmdir "my folder"`

#### ขั้นที่ 14: ล้างหน้าจอ

1. **ทำไปเพื่ออะไร:** เคลียร์ข้อความเก่าออกจากหน้าต่างให้อ่านง่าย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\practice-01`
3. **คำสั่ง:**
   ```cmd
   cls
   ```
4. **อธิบาย:** `cls` = clear screen ลบแค่ข้อความบนจอ ไม่ลบไฟล์ ไม่ย้ายโฟลเดอร์ · เปลี่ยนอะไร: ไม่เปลี่ยนบนดิสก์
5. **ผลที่ควรเห็น:** หน้าจอว่าง เหลือ `D:\practice-01>` บรรทัดบนสุด
6. **ถ้า error:** ไม่น่ามี · คำสั่งเก่ายังเรียกกลับได้ด้วยลูกศร ↑

**อย่าเพิ่งปิด CMD** ใช้ต่อในขั้นที่ 17 และ 18

### ส่วน B: PowerShell

ทำไมต้องใช้ PowerShell ในบทนี้: เพื่อรู้จักความต่าง เพราะ docs ของ Hermes (README.md:43-50) และคำสั่งของ Windows หลายตัวเขียนเป็น PowerShell
ถ้าเผลอพิมพ์คำสั่ง PowerShell ลง CMD (หรือกลับกัน) จะ error หรือได้ผลเพี้ยน บทเรียนต่อไปใช้ CMD เป็นหลัก และจะบอกเหตุผลทุกครั้งที่ต้องใช้ PowerShell

#### ขั้นที่ 15: เปิด PowerShell 📋

1. **ทำไปเพื่ออะไร:** เปิดหน้าต่าง PowerShell คู่กับ CMD ที่เปิดอยู่
2. **เปิดที่ไหน:** [PowerShell] เปิดใหม่จาก Win+R อยู่ที่: `C:\Users\<ชื่อคุณ>` (prompt `PS C:\Users\<ชื่อคุณ>>`)
3. **ทำ:** Win+R → พิมพ์ `powershell` → Enter แล้วพิมพ์คำสั่งข้างล่าง
   ```powershell
   $PSVersionTable.PSVersion
   ```
4. **อธิบาย:** prompt ของ PowerShell ขึ้นต้นด้วย `PS` เช่น `PS C:\Users\student>` (CMD ไม่มี `PS`) · `$PSVersionTable` = ตัวแปรในตัวที่เก็บข้อมูลเวอร์ชัน, `.PSVersion` = หยิบเฉพาะเลขเวอร์ชัน (`$` = ตัวแปรของ PowerShell) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
   Major  Minor  Build  Revision
   -----  -----  -----  --------
   5      1      22621  4391
   ```
   เลขของคุณอาจต่าง และ Build ไม่จำเป็นต้องตรงกับเลขใน `ver` (เช่น `ver` บอก 22631 แต่ PowerShell บอก 22621 เป็นเรื่องปกติ)
   5.1 = Windows PowerShell ที่มากับ Windows (ถ้าติดตั้ง PowerShell 7 แยกไว้ จะเรียกด้วย `pwsh` ไม่ใช่ `powershell`)
6. **ถ้า error:** พิมพ์ลง CMD โดยไม่ตั้งใจ → `'$PSVersionTable.PSVersion' is not recognized ...` ให้เช็กว่า prompt มี `PS` · ย้อนกลับ: `exit`

#### ขั้นที่ 16: ย้ายไปโฟลเดอร์ฝึกและดูไฟล์ใน PowerShell

1. **ทำไปเพื่ออะไร:** เห็นว่า PowerShell ข้ามไดรฟ์ได้โดยไม่ต้องมี `/d` และ `ls` ใช้ได้
2. **เปิดที่ไหน:** [PowerShell] อยู่ที่: `C:\Users\<ชื่อคุณ>`
3. **คำสั่ง:**
   ```powershell
   cd D:\practice-01
   ```
   ```powershell
   ls
   ```
4. **อธิบาย:** ใน PowerShell `cd` เป็น alias ของ `Set-Location` ซึ่งเปลี่ยนไดรฟ์ให้เองเลย (และไม่รู้จัก `/d` ถ้าพิมพ์จะ error) ·
   `ls` และ `dir` เป็น alias ของ `Get-ChildItem` ทั้งคู่ ส่วนใน CMD มีแค่ `dir` (`ls` ใน CMD = error) · เปลี่ยนอะไร: current directory ของหน้าต่าง PowerShell เท่านั้น (CMD ไม่เกี่ยว)
5. **ผลที่ควรเห็น:** prompt `PS D:\practice-01>` แล้ว
   ```text
       Directory: D:\practice-01

   Mode                 LastWriteTime         Length Name
   ----                 -------------         ------ ----
   d-----         12/3/2026  10:20 AM                my folder
   ```
   `d` ใน `Mode` = directory (หน้าตาต่างจาก `dir` ของ CMD แต่เป็นข้อมูลเดียวกัน)
6. **ถ้า error:** `cd /d D:\practice-01` → `Set-Location : A positional parameter cannot be found that accepts argument 'D:\practice-01'.` = ใช้ syntax ของ CMD ใน PowerShell ให้ตัด `/d` ออก · `Cannot find path ...` = ยังไม่มีโฟลเดอร์ · ย้อนกลับ: `cd $env:USERPROFILE`

#### ขั้นที่ 17: อ่าน environment variable สองแบบ 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าตัวแปรเดียวกันเขียนต่างกันใน CMD และ PowerShell
2. **เปิดที่ไหน:** [PowerShell] อยู่ที่: `D:\practice-01` แล้วสลับไปหน้าต่าง [CMD] (อยู่ที่ `D:\practice-01`)
3. **คำสั่ง:** ใน PowerShell
   ```powershell
   $env:USERPROFILE
   ```
   ```powershell
   echo %USERPROFILE%
   ```
   แล้วใน CMD
   ```cmd
   echo %USERPROFILE%
   ```
4. **อธิบาย:** PowerShell อ่านตัวแปรด้วย `$env:ชื่อ` (`env:` = กลุ่ม environment variable) · CMD อ่านด้วย `%ชื่อ%` แล้ว `echo` พิมพ์ค่านั้น ·
   `%USERPROFILE%` ใน PowerShell **ไม่ถูกแทนค่า** เพราะ PowerShell ไม่รู้จัก `%...%` · ไฟล์ compose ของ Hermes ใช้แบบที่สาม `${USERPROFILE}` (`docker-compose.windows.yml:18`) ซึ่ง `docker compose` แทนค่าเอง ไม่ว่าจะรันจาก shell ไหน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** PowerShell บรรทัดแรก `C:\Users\student`, บรรทัดที่สอง `%USERPROFILE%` (ตัวอักษรตรง ๆ), CMD `C:\Users\student`
6. **ถ้า error:** CMD ได้ `%USERPROFILE%` ออกมาตรง ๆ = พิมพ์ชื่อตัวแปรผิด (CMD พิมพ์ตรง ๆ ถ้าไม่มีตัวแปรชื่อนั้น) · ไม่มีอะไรต้องย้อน

#### ขั้นที่ 18: เขียนคำสั่งยาวหลายบรรทัด

1. **ทำไปเพื่ออะไร:** รู้จักเครื่องหมายต่อบรรทัด เพราะคำสั่งในเว็บอื่นมักใช้ (บทเรียนนี้เลี่ยง โดยเก็บค่ายาว ๆ ไว้ใน `compose.yaml` แทน)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\practice-01` แล้ว [PowerShell] อยู่ที่: `D:\practice-01`
3. **คำสั่ง:** ใน CMD พิมพ์บรรทัดแรก กด Enter แล้วพิมพ์บรรทัดที่สอง กด Enter
   ```cmd
   echo hello ^
   world
   ```
   ใน PowerShell (ตัวท้ายบรรทัดแรกคือ backtick `` ` `` ปุ่มซ้ายของเลข 1)
   ```powershell
   Write-Output hello `
   world
   ```
4. **อธิบาย:** CMD ใช้ `^` ท้ายบรรทัด, PowerShell ใช้ backtick `` ` `` ท้ายบรรทัด = "คำสั่งยังไม่จบ ต่อบรรทัดหน้า" · ต้องเป็นตัวสุดท้ายจริง ๆ ห้ามมีช่องว่างตามหลัง · `Write-Output` = cmdlet ของ PowerShell ที่พิมพ์ค่าออกมา (`echo` ของ PowerShell คือ alias ของมัน) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** CMD ขึ้น `More?` หลังบรรทัดแรก แล้วพิมพ์ `hello world` บรรทัดเดียว · PowerShell ขึ้น `>>` หลังบรรทัดแรก แล้วพิมพ์ `hello` และ `world` คนละบรรทัด (PowerShell ถือว่าเป็นค่า 2 ตัว)
6. **ถ้า error:** ใช้ `^` ใน PowerShell → ได้ `hello`, `^` แล้ว error ที่ `world` · ใช้ backtick ใน CMD → ได้ `` hello ` `` แล้ว `'world' is not recognized ...` · ค้างอยู่ที่ `More?` หรือ `>>` = กด Ctrl+C เพื่อยกเลิก

#### ขั้นที่ 19: ปิด PowerShell

1. **ทำไปเพื่ออะไร:** ปิด PowerShell ที่ยืนอยู่ใน `D:\practice-01` ไม่ให้ล็อกโฟลเดอร์ตอนลบ
2. **เปิดที่ไหน:** [PowerShell] อยู่ที่: `D:\practice-01`
3. **คำสั่ง:**
   ```powershell
   exit
   ```
4. **อธิบาย:** `exit` = ออกจาก shell หน้าต่างปิดเอง · ใช้ได้ทั้ง CMD และ PowerShell · เปลี่ยนอะไร: ไม่เปลี่ยนบนดิสก์
5. **ผลที่ควรเห็น:** หน้าต่าง PowerShell ปิด (ถ้าอยู่ใน Windows Terminal แท็บนั้นปิด)
6. **ถ้า error:** ไม่น่ามี · เปิดใหม่ได้ด้วย Win+R → `powershell`

### ส่วน C: เก็บกวาด

#### ขั้นที่ 20: ออกจากโฟลเดอร์ที่จะลบ

1. **ทำไปเพื่ออะไร:** Windows ไม่ยอมลบโฟลเดอร์ที่มี shell ยืนอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\practice-01`
3. **คำสั่ง:**
   ```cmd
   cd /d D:\
   ```
4. **อธิบาย:** เหมือนขั้นที่ 5 · `cd ..` ก็ได้ (`..` = โฟลเดอร์แม่ หนึ่งชั้นขึ้นไป) · เปลี่ยนอะไร: current directory
5. **ผลที่ควรเห็น:** prompt `D:\>`
6. **ถ้า error:** ดูขั้นที่ 5

#### ขั้นที่ 21: ลบโฟลเดอร์ฝึกทั้งก้อน

1. **ทำไปเพื่ออะไร:** คืนไดรฟ์ D: ให้สะอาดเหมือนก่อนเริ่มบท
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\`
3. **คำสั่ง:**
   ```cmd
   rmdir /s practice-01
   ```
4. **อธิบาย:** `rmdir` = ลบโฟลเดอร์ · `/s` = subdirectories ลบทุกอย่างข้างในด้วย (ไม่ไปถังขยะ กู้คืนไม่ได้) · **ไม่ใส่** `/q` (quiet) เพื่อให้ CMD ถามยืนยันก่อน ช่วยกันพิมพ์ชื่อผิด · `practice-01` = เป้าหมาย ต้องตรวจให้ดีทุกครั้งก่อนตอบ Y · เปลี่ยนอะไร: `D:\practice-01` และของข้างในหายจากดิสก์
5. **ผลที่ควรเห็น:** `practice-01, Are you sure (Y/N)?` พิมพ์ `Y` แล้ว Enter จากนั้น `dir` ไม่เห็น `practice-01` แล้ว
6. **ถ้า error:** `The process cannot access the file because it is being used by another process.` = มีหน้าต่างอื่น (PowerShell, File Explorer) เปิดอยู่ในโฟลเดอร์นั้น ให้ปิดก่อนแล้วรันใหม่ · `The system cannot find the file specified.` = ลบไปแล้วหรือพิมพ์ชื่อผิด · ตอบ `N` = ยกเลิก ไม่มีอะไรถูกลบ · undo: ไม่มี (ลบถาวร) จึงต้องอ่านชื่อก่อนตอบ Y

#### ขั้นที่ 22: ปิด CMD

1. **ทำไปเพื่ออะไร:** จบบท
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\`
3. **คำสั่ง:**
   ```cmd
   exit
   ```
4. **อธิบาย:** ดูขั้นที่ 19 · ข้อมูลในข้อ 5 (current directory ฯลฯ) หายไปพร้อมหน้าต่าง หน้าต่างใหม่ที่เปิดด้วย Win+R เริ่มที่ `C:\Users\<ชื่อคุณ>`
5. **ผลที่ควรเห็น:** หน้าต่างปิด
6. **ถ้า error:** ไม่น่ามี

## 7. ตารางเทียบ CMD กับ PowerShell

| เรื่อง | CMD | PowerShell |
|---|---|---|
| หน้าตา prompt | `C:\Users\student>` | `PS C:\Users\student>` |
| ดูโฟลเดอร์ปัจจุบัน | `cd` | `pwd` (หรือ `Get-Location`) |
| ย้ายข้ามไดรฟ์ | `cd /d D:\x` | `cd D:\x` |
| ดูไฟล์ | `dir` | `ls`, `dir` (`Get-ChildItem`) |
| สร้างโฟลเดอร์ | `mkdir x` (เงียบเมื่อสำเร็จ) | `mkdir x` (พิมพ์ตารางของโฟลเดอร์ใหม่ออกมา) |
| ล้างจอ | `cls` | `cls` (`Clear-Host`) |
| ตัวแปร | `%USERPROFILE%` | `$env:USERPROFILE` |
| ต่อบรรทัด | `^` | backtick `` ` `` |
| ผลคำสั่งล่าสุด | `%ERRORLEVEL%` | `$LASTEXITCODE` (โปรแกรมภายนอก), `$?` |
| ตัวเลือกของคำสั่ง | `/s`, `/d` | `-Recurse`, `-Force` |

## 8. ขั้นตอน GitHub ท้ายบท

ยังไม่มี `gh` บนเครื่อง (ติดตั้งในบท 03, login ในบท 05) บทนี้จึงทำใน **[เบราว์เซอร์]** เหมือนบท 00 · **ยืนยันแล้ว** (ผู้เรียน merge, ติด tag และรัน pages สำเร็จ)
ชุดคำสั่ง `gh pr list / view / checkout / merge`, `git switch main`, `git pull`, `git submodule update --init`, `git tag`,
`git switch --detach lesson-NN`, `git status`, `git log --oneline -5` อธิบายครบ 6 ส่วนใน `notes/00-lesson-site.md` ข้อ 8

### 8.1 ตรวจ PR ของบทนี้

1. **ทำไปเพื่ออะไร:** ดูว่าบทนี้เปลี่ยนไฟล์อะไร และ check `pages / build` ผ่าน
2. **เปิดที่ไหน:** [เบราว์เซอร์] `https://github.com/jjayna001z/hermes-anatomy/pulls`
3. **ทำ:** คลิก PR "บท 01: เปิด CMD และ PowerShell" → แท็บ **Files changed** → กลับแท็บ **Conversation** เลื่อนลงดู check
4. **อธิบาย:** ไม่เปลี่ยนอะไรทั้งบนเครื่องและบน GitHub
5. **ผลที่ควรเห็น:** ไฟล์ใหม่ `notes/01-open-cmd.md`, `site/lessons/01-open-cmd.html`, `site/flows/01-*.json` และ ✓ **pages / build**
6. **ถ้า error:** ✗ สีแดง = แปะบรรทัด `ผิด:` จาก Details กลับมา ห้าม merge · 404 = ยังไม่ login

### 8.2 merge PR

1. **ทำไปเพื่ออะไร:** รวมบท 01 เข้า `main`
2. **เปิดที่ไหน:** [เบราว์เซอร์] หน้า PR แท็บ **Conversation**
3. **ทำ:** ▾ ข้างปุ่มเขียว → **Create a merge commit** → **Merge pull request** → **Confirm merge** แล้วบอก Claude
4. **อธิบาย:** บน GitHub `main` ได้งานบทนี้ และ workflow `pages` deploy เว็บล่าสุดให้เอง · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ป้ายสีม่วง **Merged**
6. **ถ้า error:** conflict = ให้ Claude แก้ · undo = ปุ่ม **Revert**

### 8.3 ติด tag `lesson-01` ผ่านหน้า Releases

Claude สร้าง tag จาก cloud ไม่ได้ (GitHub ตอบ HTTP 403) ขั้นนี้จึงทำเองในเบราว์เซอร์

1. **ทำไปเพื่ออะไร:** ติดป้าย `lesson-01` ที่ commit ล่าสุดของ `main` เพื่อให้มีเว็บ snapshot `/v/01/`
2. **เปิดที่ไหน:** [เบราว์เซอร์] `https://github.com/jjayna001z/hermes-anatomy/releases/new`
3. **ทำ:** ช่อง **Choose a tag** พิมพ์ `lesson-01` → คลิก **Create new tag: lesson-01 on publish** → **Target** = `main` → ช่อง title พิมพ์ `บท 01: เปิด CMD และ PowerShell` → **Publish release**
4. **อธิบาย:** release = หน้าประกาศเวอร์ชันที่ผูกกับ tag การ publish จะสร้าง tag ให้ที่ commit ล่าสุดของ Target · บน GitHub: เกิด tag `lesson-01` และหน้า release · บนเครื่อง: ไม่เปลี่ยน (จะเห็นหลัง `git fetch --tags` ในอนาคต)
5. **ผลที่ควรเห็น:** หน้า release `lesson-01` และ `https://github.com/jjayna001z/hermes-anatomy/tags` มี `lesson-01`
6. **ถ้า error:** `Tag already exists` = มี tag แล้ว ไม่ต้องทำซ้ำ · ผิด commit = ลบ release และ tag ที่หน้า tags (⋯ → Delete) แล้วทำใหม่

### 8.4 build snapshot `/v/01/`

1. **ทำไปเพื่ออะไร:** ให้ GitHub Pages มีเว็บเวอร์ชันบท 01 เก็บไว้
2. **เปิดที่ไหน:** [เบราว์เซอร์] `https://github.com/jjayna001z/hermes-anatomy/actions/workflows/pages.yml`
3. **ทำ:** **Run workflow** → branch `main` → **Run workflow** แล้วบอก Claude ให้ปิด issue #5
4. **อธิบาย:** workflow `pages` สร้าง snapshot ของทุก tag `lesson-NN` (`scripts/build-pages.sh`) · บน GitHub: เว็บอัปเดต · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ✓ build และ deploy แล้ว `https://jjayna001z.github.io/hermes-anatomy/v/01/` เปิดได้
6. **ถ้า error:** deploy ล้มเรื่อง branch = รันจาก `main` · `/v/01/` 404 = tag ยังไม่มีตอนรัน ให้รันอีกรอบ

## 9. คำถามค้าง

- ปิดแล้ว: ผู้เรียนรันขั้นที่ 2, 4, 15, 17 บน Windows แล้ว ผลตรงกับบท
- ปิดแล้ว: ภาษาของ Windows และหน้าต่างที่ Win+R เปิด ไม่กระทบบทเรียน เพราะผลตรงกับบท

## 10. Definition of Done

- [x] `notes/01-open-cmd.md`, หน้า `lessons/01-open-cmd.html`, flows 2 ชุด
- [x] `docker compose run --rm check` ผ่าน (ทดสอบใน cloud)
- [x] ผู้เรียนรันครบ 22 ขั้นบน Windows ผลตรงกับบท
- [x] ผู้เรียน merge PR, ติด tag `lesson-01`, `/v/01/` เปิดได้, ปิด issue #5

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 11. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| terminal (หน้าต่างคำสั่ง) | หน้าต่างที่สั่งงานคอมพิวเตอร์ด้วยการพิมพ์ตัวอักษรแทนการคลิก | เหมือนสั่งอาหารด้วยการบอกพนักงานตรง ๆ แทนการชี้รูปในเมนู |
| shell | โปรแกรมที่อ่านคำสั่งที่พิมพ์ แปลความหมาย แล้วสั่งให้ระบบทำ CMD และ PowerShell คือ shell สองตัวบน Windows | เหมือนล่ามที่ฟังภาษาเรา แล้วไปบอกพ่อครัว (ระบบปฏิบัติการ) ให้ทำตาม |
| CMD (`cmd.exe`) | Command Prompt shell ดั้งเดิมของ Windows บทเรียนนี้ใช้เป็นหลัก ตัวแปรเขียน `%VAR%` ขึ้นบรรทัดใหม่ด้วย `^` | เหมือนรถเกียร์ธรรมดารุ่นเก่า ฟังก์ชันไม่เยอะแต่ทุกเครื่องมี ขับเป็นแล้วใช้ได้ทุกที่ |
| PowerShell | shell รุ่นใหม่ของ Windows ทำได้มากกว่า CMD แต่ syntax ต่างกัน เช่น ตัวแปร `$env:VAR` ขึ้นบรรทัดใหม่ด้วย backtick | เหมือนรถรุ่นใหม่มีปุ่มเยอะ ขับได้เหมือนกัน แต่ตำแหน่งปุ่มไม่เหมือนรถคันเก่า |
| prompt | ข้อความหน้าเคอร์เซอร์ที่บอกว่าตอนนี้อยู่โฟลเดอร์ไหนและพร้อมรับคำสั่ง เช่น `D:\hermes-learn>` | เหมือนป้าย "คุณอยู่ที่นี่" บนแผนที่ในห้าง |
| current directory (โฟลเดอร์ปัจจุบัน) | โฟลเดอร์ที่ shell ยืนอยู่ตอนนี้ คำสั่งที่ไม่ระบุ path จะทำงานกับโฟลเดอร์นี้ ย้ายด้วย `cd /d` | เหมือนห้องที่เรายืนอยู่ในบ้าน พูดว่า "เปิดไฟ" ก็หมายถึงไฟห้องนี้ |
| path | ที่อยู่ของไฟล์หรือโฟลเดอร์ บน Windows คั่นด้วย `\` และมีไดรฟ์ข้างหน้า เช่น `D:\hermes-learn\hermes-data` | เหมือนที่อยู่จดหมาย จังหวัด > อำเภอ > ถนน > บ้านเลขที่ |
| flag / switch | ตัวเลือกที่ต่อท้ายคำสั่งเพื่อเปลี่ยนพฤติกรรม CMD มักใช้ `/` (เช่น `/d`) โปรแกรมอื่นมักใช้ `-` หรือ `--` (เช่น `-d`, `--version`) | เหมือนสั่งกาแฟแล้วบอกเพิ่ม "หวานน้อย ไม่ใส่น้ำแข็ง" กาแฟแก้วเดิมแต่ปรับตามสั่ง |
| environment variable | ค่าคู่ `ชื่อ=ค่า` ที่ระบบฝากไว้ให้ทุกโปรแกรมอ่านได้ตอนรัน เช่น `USERPROFILE` = โฟลเดอร์ของผู้ใช้ | เหมือนกระดานหน้าห้องที่เขียนว่า "วันนี้วันที่... ห้องนี้ของ..." ใครเข้ามาก็อ่านได้ |
| alias | ชื่อเล่นของคำสั่ง เช่นใน PowerShell `ls` และ `dir` เป็นชื่อเล่นของ `Get-ChildItem` | เหมือนชื่อเล่นของคน เรียก "ต้น" หรือชื่อจริงก็หมายถึงคนเดียวกัน |
<!-- glossary:end -->
