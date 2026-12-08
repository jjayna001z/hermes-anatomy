# บท 03: ติดตั้ง Git, gh และ VS Code ด้วย winget

- Phase 0: เตรียมเครื่อง · anatomy: `host` · shell: CMD · issue [#9](https://github.com/jjayna001z/hermes-anatomy/issues/9)
- หน้าเว็บ: `site/lessons/03-winget-tools.html` (ล่าสุด) และ `/v/03/` (snapshot หลังติด tag `lesson-03`)
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

บทสั้น: ติดตั้งเครื่องมือ 3 ตัวด้วย `winget` (Windows Package Manager = ตัวติดตั้งโปรแกรมด้วยคำสั่ง มากับ Windows 10/11)
แล้วเช็กว่าใช้ได้ ส่วนการตั้งค่า Git อยู่บท 04 และ login `gh` อยู่บท 05

> **ยืนยันบน Windows แล้ว:** ผู้เรียนรันขั้นที่ 1-7 ผ่าน (ไม่ได้แปะ output จึงยังใช้ output ตัวอย่าง)

## 1. ติดตั้งอะไร และใช้ทำอะไรต่อ

| โปรแกรม | winget id | ใช้ทำอะไรในโปรเจกต์นี้ | ใช้ครั้งแรกบท |
|---|---|---|---|
| Git | `Git.Git` | ดึง repo บทเรียน (`git clone`), สลับเวอร์ชันบท (`git switch`) | 04 (ตั้งค่า), 08 (clone) |
| GitHub CLI | `GitHub.cli` | ดู/ลอง/merge PR จาก CMD (`gh pr ...`) | 05 (login) |
| VS Code | `Microsoft.VisualStudioCode` | เปิดอ่าน `compose.yaml`, `.env`, ไฟล์ใน `hermes-data` | 09 เป็นต้นไป |

## 2. ทำไม Hermes ถึงเกี่ยวกับเรื่องนี้ (อ้างอิงโค้ด)

- `README.md:80` `winget install --id GitHub.cli` = upstream เองก็แนะนำให้ติดตั้ง `gh` บน Windows ด้วย winget id เดียวกับบทนี้
- `skills/software-development/github/references/auth.md:198` = บอกว่า `gh` ที่ติดตั้งด้วย winget อยู่ที่ `C:\Program Files\GitHub CLI`
  (ในไฟล์เขียนแบบ Git Bash ว่า `/c/Program Files/GitHub CLI`) ตรงกับที่ `where gh` ควรเห็นในขั้นที่ 7
- `Dockerfile:79-81` `apt-get ... install ... git openssh-client docker-cli ...` = image ของ Hermes มี `git` ของ Linux อยู่ข้างในแล้ว
  **คนละตัว** กับ Git for Windows ที่บทนี้ติดตั้ง: ตัวบน Windows ใช้จัดการ repo บทเรียน ตัวใน container ใช้ตอน Hermes รัน tool
- repo นี้: `.gitattributes:2` `* text=auto eol=lf` และ `.gitmodules` (submodule `upstream/hermes-agent`) = เหตุที่ต้องมี Git และต้องตั้ง line ending ในบท 04

## 3. ข้อมูลวิ่งยังไง

1. `winget install --id Git.Git -e --source winget` → winget หา manifest (ไฟล์ YAML บอกว่าโหลด installer จากไหน และ SHA256 เท่าไร) ใน source `winget`
2. winget ดาวน์โหลด installer แล้วเช็ก SHA256 (`Successfully verified installer hash`)
3. installer รัน (อาจมีหน้าต่าง UAC ถามสิทธิ์ admin) → ไฟล์ไปอยู่ `C:\Program Files\...` หรือ `%LOCALAPPDATA%\Programs\...`
4. installer เพิ่มโฟลเดอร์ของโปรแกรมเข้า `PATH` ใน registry
5. หน้าต่าง CMD ที่เปิดค้างไว้ **ยังใช้ PATH เก่า** (อ่านครั้งเดียวตอนเปิด) → ต้องเปิดหน้าต่างใหม่
6. หน้าต่างใหม่: พิมพ์ `git` → CMD ไล่หาใน `PATH` ทีละโฟลเดอร์ → เจอ `git.exe` → รัน

## 4. รูปแบบข้อมูล: โปรแกรมทั้ง 3 บนเครื่อง

| field (โปรแกรม) | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน Windows |
|---|---|---|---|---|---|---|
| `git` | `.exe` บน PATH | Git for Windows | installer ของ `Git.Git` | `.gitattributes`, `.gitmodules`, `.git\` ของ repo | `/usr/bin/git` ใน image Hermes เป็นคนละตัว (`Dockerfile:81`, path ยังไม่ยืนยัน) | `C:\Program Files\Git\cmd\git.exe` (ตัวอย่าง ยังไม่ยืนยัน) |
| `gh` | `.exe` บน PATH | GitHub CLI | installer ของ `GitHub.cli` | token จาก `gh auth login` (บท 05) | ไม่มี (ยังไม่ยืนยัน) | `C:\Program Files\GitHub CLI\gh.exe` (`auth.md:198`) |
| `code` | `.cmd` บน PATH | ตัวเปิด VS Code จาก CMD | installer ของ `Microsoft.VisualStudioCode` | ไฟล์ที่สั่งเปิด เช่น `code compose.yaml` | ไม่มี | `%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd` (ตัวอย่าง ยังไม่ยืนยัน) |
| `PATH` | ตัวแปรสภาพแวดล้อม | รายชื่อโฟลเดอร์ที่ CMD ใช้หาโปรแกรม | installer (เขียน registry) | CMD ตอนเปิดหน้าต่าง | container มี PATH ของตัวเอง | ดูด้วย `echo %PATH%` |

## 5. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้น: **ยืนยันบน Windows แล้ว** · ใช้ CMD ธรรมดา (Win+R → `cmd`) ไม่ต้อง Run as administrator (installer จะถามสิทธิ์เองถ้าต้องใช้)
ต้องต่อเน็ต · ทุกขั้นรันที่โฟลเดอร์ไหนก็ได้ เพราะ winget ไม่ได้ติดตั้งลงโฟลเดอร์ปัจจุบัน

#### ขั้นที่ 1: เช็กว่ามี winget

1. **ทำไปเพื่ออะไร:** ยืนยันว่าเครื่องมี winget ก่อนใช้ติดตั้ง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   winget --version
   ```
4. **อธิบาย:** `winget` = Windows Package Manager · `--version` = บอกเวอร์ชันแล้วจบ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดเดียว เช่น `v1.12.350` (เลขของคุณอาจต่าง)
6. **ถ้า error:**
   - `'winget' is not recognized as an internal or external command, operable program or batch file.` = ยังไม่มี App Installer
     เปิด Microsoft Store ค้นหา **App Installer** กด Update/Get แล้วเปิด CMD ใหม่
   - Windows 10 รุ่นเก่ามาก (ก่อน 1809) ใช้ winget ไม่ได้ หยุดแล้วบอก Claude

#### ขั้นที่ 2: ติดตั้ง Git

1. **ทำไปเพื่ออะไร:** ได้คำสั่ง `git` ไว้ clone และสลับเวอร์ชันบทเรียน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   winget install --id Git.Git -e --source winget
   ```
4. **อธิบาย:** `install` = ติดตั้ง · `--id Git.Git` = ระบุแพ็กเกจด้วย id ไม่ใช่ชื่อ · `-e` (`--exact`) = id ต้องตรงทุกตัวอักษร
   กันได้แพ็กเกจที่ชื่อคล้ายกัน · `--source winget` = หาจาก repo ชุมชนของ winget เท่านั้น ไม่ไปหาใน Microsoft Store ·
   เปลี่ยนอะไร: ติดตั้ง Git ลงเครื่อง (ไม่เปลี่ยนอะไรบน GitHub)
5. **ผลที่ควรเห็น:**
   ```text
   Found Git [Git.Git] Version 2.xx.x
   This application is licensed to you by its owner.
   Microsoft is not responsible for, nor does it grant any licenses to, third-party packages.
   Downloading https://github.com/git-for-windows/git/releases/download/...
     ██████████████████████████████  xx.x MB / xx.x MB
   Successfully verified installer hash
   Starting package install...
   Successfully installed
   ```
   ระหว่างนี้อาจมีหน้าต่าง UAC "Do you want to allow this app to make changes to your device?" กด **Yes**
6. **ถ้า error:**
   - `Do you agree to all the source agreements terms?` (ครั้งแรกที่ใช้ winget อาจไม่ขึ้นเพราะใส่ `--source winget`) = พิมพ์ `Y` แล้ว Enter
   - `Found an existing package already installed.` = มี Git อยู่แล้ว ข้ามไปขั้นถัดไปได้
   - `No package found matching input criteria.` = พิมพ์ id ผิด (ต้องเป็น `Git.Git` มีจุด)
   - กด **No** ที่ UAC = ได้ `Installer failed with exit code: ...` รันคำสั่งเดิมอีกรอบแล้วกด Yes
   - ค้างที่ Downloading นาน = เน็ตช้าหรือมี proxy รอได้ หรือกด Ctrl+C แล้วรันใหม่
   - ย้อนกลับ: `winget uninstall --id Git.Git -e`

#### ขั้นที่ 3: ติดตั้ง GitHub CLI

1. **ทำไปเพื่ออะไร:** ได้คำสั่ง `gh` ไว้จัดการ PR และ issue ของบทเรียนจาก CMD
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   winget install --id GitHub.cli -e --source winget
   ```
4. **อธิบาย:** id `GitHub.cli` เป็นตัวเดียวกับที่ upstream ใช้ใน `README.md:80` · flag ความหมายเดียวกับขั้นที่ 2 · เปลี่ยนอะไร: ติดตั้ง `gh` ลงเครื่อง ยังไม่ login
5. **ผลที่ควรเห็น:** `Found GitHub CLI [GitHub.cli] Version 2.xx.x` → `Successfully verified installer hash` → `Successfully installed`
6. **ถ้า error:** เหมือนขั้นที่ 2 · ย้อนกลับ: `winget uninstall --id GitHub.cli -e`

#### ขั้นที่ 4: ติดตั้ง VS Code

1. **ทำไปเพื่ออะไร:** ได้โปรแกรมแก้ไฟล์ และคำสั่ง `code` ไว้เปิดไฟล์จาก CMD
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   winget install --id Microsoft.VisualStudioCode -e --source winget
   ```
4. **อธิบาย:** `Microsoft.VisualStudioCode` = VS Code รุ่นปกติ (ไม่ใช่ `...Insiders` รุ่นทดลอง) · ติดตั้งแบบรายผู้ใช้ จึงมักไม่ถาม UAC · เปลี่ยนอะไร: ติดตั้ง VS Code ลงเครื่อง
5. **ผลที่ควรเห็น:** `Found Microsoft Visual Studio Code [Microsoft.VisualStudioCode] Version 1.xxx.x` → `Successfully installed`
   (VS Code อาจเปิดหน้าต่างขึ้นมาเองหลังติดตั้ง ปิดได้)
6. **ถ้า error:** เหมือนขั้นที่ 2 · ย้อนกลับ: `winget uninstall --id Microsoft.VisualStudioCode -e`

#### ขั้นที่ 5: ปิด CMD แล้วเปิดใหม่

1. **ทำไปเพื่ออะไร:** ให้หน้าต่างคำสั่งอ่าน `PATH` ใหม่ที่ installer เพิ่งแก้
2. **เปิดที่ไหน:** [CMD] หน้าต่างเดิม อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   exit
   ```
   แล้วเปิดใหม่ด้วย Win+R → `cmd` → Enter
4. **อธิบาย:** CMD อ่าน `PATH` ครั้งเดียวตอนเปิดหน้าต่าง หน้าต่างเก่าจึงยังไม่รู้จัก `git`, `gh`, `code` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** หน้าต่างใหม่ขึ้น `C:\Users\<ชื่อคุณ>>`
6. **ถ้า error:** ถ้าเปิด CMD จากใน VS Code หรือ Windows Terminal ให้ปิด **ทั้งโปรแกรม** แล้วเปิดใหม่ ไม่ใช่แค่แท็บ

#### ขั้นที่ 6: เช็กเวอร์ชันทั้ง 3 ตัว 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่าเรียกทั้ง 3 คำสั่งได้จริง
2. **เปิดที่ไหน:** [CMD] หน้าต่างใหม่ อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง (ทีละบรรทัด):**
   ```cmd
   git --version
   ```
   ```cmd
   gh --version
   ```
   ```cmd
   code --version
   ```
4. **อธิบาย:** `--version` = พิมพ์เวอร์ชันแล้วจบ ไม่เปลี่ยนอะไร
5. **ผลที่ควรเห็น (ตัวอย่าง เลขของคุณจะต่าง):**
   ```text
   git version 2.xx.x.windows.1
   ```
   ```text
   gh version 2.xx.x (20xx-xx-xx)
   https://github.com/cli/cli/releases/tag/v2.xx.x
   ```
   ```text
   1.xxx.x
   <commit hash 40 ตัวอักษร>
   x64
   ```
6. **ถ้า error:**
   - `'git' is not recognized ...` = ยังใช้หน้าต่างเก่า (ทำขั้นที่ 5) หรือติดตั้งไม่สำเร็จ (ดู `winget list --id Git.Git -e`)
   - `code --version` เปิดหน้าต่าง VS Code แทนการพิมพ์เวอร์ชัน = ไม่ควรเกิด (ยังไม่ยืนยัน) ดูเวอร์ชันที่ Help → About แทนได้ แล้วบอก Claude

#### ขั้นที่ 7: ดูว่าแต่ละคำสั่งอยู่ที่ไหน 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า CMD ไปเจอแต่ละโปรแกรมจากโฟลเดอร์ไหนใน `PATH`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   where git gh code
   ```
4. **อธิบาย:** `where` = หาไฟล์ที่ชื่อตรงในทุกโฟลเดอร์ของ `PATH` (เหมือนที่ CMD หาตอนคุณพิมพ์คำสั่ง) · ใส่หลายชื่อได้ คั่นด้วยช่องว่าง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่าง · ผ่านบน Windows แล้ว):**
   ```text
   C:\Program Files\Git\cmd\git.exe
   C:\Program Files\GitHub CLI\gh.exe
   C:\Users\<ชื่อคุณ>\AppData\Local\Programs\Microsoft VS Code\bin\code
   C:\Users\<ชื่อคุณ>\AppData\Local\Programs\Microsoft VS Code\bin\code.cmd
   ```
   `code` มี 2 บรรทัด: ไฟล์ไม่มีนามสกุลไว้ใช้กับ Git Bash ส่วน `code.cmd` คือตัวที่ CMD เรียก
6. **ถ้า error:** `INFO: Could not find files for the given pattern(s).` = ตัวนั้นไม่อยู่ใน PATH (ยังใช้หน้าต่างเก่า หรือติดตั้งไม่สำเร็จ) · ชื่อไหนไม่มีบรรทัดใน output ให้รัน `where <ชื่อ>` เดี่ยว ๆ ดู · ถ้า `git` มีหลายบรรทัด = มี Git ติดตั้งไว้หลายที่ CMD ใช้บรรทัดแรก บอก Claude ได้

## 6. ขั้นตอน GitHub ท้ายบท

`gh` ติดตั้งแล้วแต่ยังไม่ได้ login (บท 05) จึงยังทำใน **[เบราว์เซอร์]** เหมือนบท 02 · บนเครื่อง: ไม่เปลี่ยนทุกขั้น

1. **ตรวจ PR** [เบราว์เซอร์] `https://github.com/jjayna001z/hermes-anatomy/pull/10` → แท็บ **Files changed** → **Conversation** ดู ✓ **pages / build** · ✗ สีแดง = แปะบรรทัด `ผิด:` กลับมา ห้าม merge
2. **merge** [เบราว์เซอร์] หน้า PR → ▾ → **Create a merge commit** → **Merge pull request** → **Confirm merge** · บน GitHub: `main` ได้บทนี้ · undo: ปุ่ม **Revert**
3. **ติด tag `lesson-03`** [เบราว์เซอร์] `https://github.com/jjayna001z/hermes-anatomy/releases/new` → **Choose a tag** พิมพ์ `lesson-03` → **Create new tag: lesson-03 on publish** → **Target** = `main` → title `บท 03: ติดตั้ง Git, gh และ VS Code ด้วย winget` → **Publish release**
4. **build `/v/03/`** [เบราว์เซอร์] **หลังจาก tag มีแล้วเท่านั้น** `https://github.com/jjayna001z/hermes-anatomy/actions/workflows/pages.yml` → **Run workflow** → `main` · ผลที่ควรเห็น: `https://jjayna001z.github.io/hermes-anatomy/v/03/` เปิดได้ · 404 = workflow เริ่มก่อน tag มีอยู่ (รอบอัตโนมัติหลัง merge มักเป็นแบบนี้) ให้รันอีกรอบ

## 7. คำถามค้าง

- ปิดแล้ว: ผู้เรียนยืนยันว่าขั้นที่ 6-7 ผ่านบน Windows (บันทึกในบท 06) output ในบทยังเป็นตัวอย่าง
- (บท 02) ยังไม่ได้รับ output ของ `dir` ขั้นที่ 4 ป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 02 จึงยังอยู่

## 8. Definition of Done

- [x] `notes/03-winget-tools.md`, หน้า `lessons/03-winget-tools.html`, flow 1 ชุด
- [x] `docker compose run --rm check` ผ่าน (ทดสอบใน cloud)
- [x] ผู้เรียนรันขั้นที่ 1-7 บน Windows (ยืนยันว่าผ่าน)
- [x] ผู้เรียน merge PR, ติด tag `lesson-03`, `/v/03/` เปิดได้, ปิด issue #9

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 9. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| package manager (`winget`) | โปรแกรมที่ติดตั้ง อัปเดต และถอนโปรแกรมอื่นด้วยคำสั่งเดียว `winget` มากับ Windows 10/11 | เหมือนแอปส่งของที่สั่งด้วยชื่อสินค้า แล้วของมาส่งถึงบ้านพร้อมติดตั้ง ไม่ต้องไปหาซื้อเองทีละร้าน |
| package id | ชื่อเฉพาะของโปรแกรมใน winget เช่น `Git.Git`, `GitHub.cli` ใช้ระบุให้ตรงตัว ไม่ใช่โปรแกรมชื่อคล้ายกัน | เหมือนรหัสสินค้าบนบาร์โค้ด ชื่อคล้ายกันได้ แต่รหัสไม่ซ้ำ |
| `PATH` (ตัวแปรรายการโฟลเดอร์โปรแกรม) | environment variable ที่เก็บรายการโฟลเดอร์ที่ shell ไปหาโปรแกรม พิมพ์ `git` แล้ว shell ไล่หาใน `PATH` ตัวติดตั้งเพิ่มโฟลเดอร์ใหม่เข้าไป จึงต้องเปิดหน้าต่างคำสั่งใหม่ | เหมือนรายชื่อร้านที่ผู้ช่วยจะไปหาของให้ ร้านเปิดใหม่ต้องรอผู้ช่วยได้รายชื่อฉบับใหม่ (เปิดหน้าต่างใหม่) ก่อน |
| เช็กเวอร์ชัน (`--version`) | คำสั่งเช็กว่าโปรแกรมติดตั้งแล้วและเรียกได้จาก shell เช่น `git --version` ถ้าขึ้นเลขเวอร์ชัน = ใช้ได้ | เหมือนเรียกชื่อในห้องเรียน ถ้าขานรับแปลว่ามาแล้วและได้ยินเรา |
| VS Code (editor) | โปรแกรมแก้ไฟล์ข้อความและโค้ด ใช้เปิด `compose.yaml`, `.env` และไฟล์ใน `hermes-data` บอก line ending และ encoding ที่มุมขวาล่าง | เหมือนสมุดจดที่มีปากกาหลายสี ช่วยไฮไลต์คำสำคัญและบอกว่าบรรทัดไหนผิด |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [environment variable](01-open-cmd.md) (บท 01)
<!-- glossary:end -->
