# บท 04: ตั้งค่า Git ครั้งแรกและ line ending

- Phase 0: เตรียมเครื่อง · anatomy: `host` · shell: CMD · issue [#11](https://github.com/jjayna001z/hermes-anatomy/issues/11)
- หน้าเว็บ: `site/lessons/04-git-config.html` (ล่าสุด) และ `/v/04/` (snapshot หลังติด tag `lesson-04`)
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

บทสั้น: บอก Git ว่าเราคือใคร (ชื่อและอีเมลที่ติดไปกับทุก commit) และตั้งเรื่อง line ending
(ตัวจบบรรทัด = อักขระที่มองไม่เห็นท้ายทุกบรรทัดของไฟล์ข้อความ) ให้ไฟล์ที่ส่งเข้า container เป็นแบบ Linux เสมอ
ทำครั้งเดียวต่อเครื่อง ยังไม่ต้องมี repo

> ขั้นที่ 1-4 **ยืนยันบน Windows แล้ว** (ผู้เรียนแปะ output ขั้นที่ 4 และยืนยัน `git config core.autocrlf` → `input`) · ขั้นที่ 5 ยังไม่ได้ทดสอบบน Windows
> ส่วนผลของ `git ls-files --eol` ในหัวข้อ 2 เป็นผลจริงที่รันใน cloud (Linux, git 2.43.0)

## 1. line ending คืออะไร

| ชื่อ | อักขระ | ใครใช้ | เห็นใน VS Code มุมขวาล่างเป็น |
|---|---|---|---|
| LF (line feed) | `\n` (1 ไบต์) | Linux, macOS, ทุกอย่างใน container | `LF` |
| CRLF (carriage return + line feed) | `\r\n` (2 ไบต์) | Windows (Notepad, `.cmd`, `.bat`) | `CRLF` |

ปัญหา: shell ใน container อ่านบรรทัด `#!/bin/sh` + CR เป็นชื่อโปรแกรม `/bin/sh\r` ซึ่งไม่มีอยู่จริง จึงพังด้วยข้อความที่ชวนงง
ทดลองใน cloud: ไฟล์ `s.sh` ที่บรรทัดแรกเป็น `#!/bin/sh` แบบ CRLF รันแล้วได้

```text
/bin/bash: line 3: ./s.sh: cannot execute: required file not found
exit=127
```

ทั้งที่ `/bin/sh` มีอยู่จริง upstream เจอปัญหาเดียวกันและเขียนไว้ใน `.gitattributes:7-9`

`core.autocrlf` (ค่าตั้งของ Git ว่าจะแปลงตัวจบบรรทัดตอนไหน) มี 3 ค่า:

| ค่า | ตอน `git add` / commit (เข้า repo) | ตอน checkout (ออกมาเป็นไฟล์บนเครื่อง) | เหมาะกับ |
|---|---|---|---|
| `true` | CRLF → LF | LF → CRLF | งานที่ใช้แต่เครื่องมือ Windows |
| `input` | CRLF → LF | ไม่แปลง (ได้ LF) | **บทเรียนนี้**: ไฟล์ต้องเข้า container |
| `false` | ไม่แปลง | ไม่แปลง | ถ้าทุก repo มี `.gitattributes` ครบ |

**กฎ `eol=` ใน `.gitattributes` ของ repo ชนะ `core.autocrlf`** สำหรับไฟล์ที่มันระบุ
repo นี้ (`.gitattributes:2` `* text=auto eol=lf`) และ upstream (`.gitattributes:10-13` + `:25-42`) ระบุไว้แล้ว
(ส่วน `* text=auto` เปล่า ๆ ที่ upstream `:16` บังคับแค่ตอนเก็บเข้า repo เป็น LF ตอน checkout ยังขึ้นกับ `core.autocrlf` อีกเหตุผลที่ต้องตั้ง `input`)
`core.autocrlf input` จึงเป็นตาข่ายกันพลาดสำหรับไฟล์ที่ไม่มีใครระบุ เช่น `compose.yaml` และ `.env` ใน `hermes-docker` ถ้าวันหลังทำเป็น repo

## 2. ทำไม Hermes ถึงเกี่ยวกับเรื่องนี้ (อ้างอิงโค้ด)

- `.gitattributes:7-13` = บังคับ `*.sh`, `Dockerfile`, `*.dockerfile`, `docker/entrypoint.sh` เป็น LF
  คอมเมนต์บอกตรง ๆ ว่า "Windows checkout converts to CRLF and breaks `exec` in the container entrypoint with 'no such file or directory'"
- `docker/entrypoint.sh:1` `#!/bin/sh` = บรรทัดที่พังถ้าไฟล์เป็น CRLF
- `.gitattributes:16` `* text=auto` = ทุกไฟล์ที่ Git เดาว่าเป็นข้อความ เก็บใน repo เป็น LF (ไม่มี `eol=` จึงไม่คุมตอน checkout)
- `.gitattributes:18-24` = เหตุผล: ถ้าไม่บังคับ แก้ไฟล์จาก Windows ทีเดียวจะกลายเป็น "phantom diff" (ทุกบรรทัดดูเหมือนถูกแก้ เพราะตัวจบบรรทัดเปลี่ยน)
- `.gitattributes:42` `*.ps1 text eol=crlf` = ข้อยกเว้นเดียว ไฟล์ PowerShell ต้องเป็น CRLF
- `skills/autonomous-ai-agents/hermes-agent/references/windows-quirks.md:58-60` = Git อาจเตือน `LF will be replaced by CRLF` ซึ่ง "Cosmetic" (ไม่อันตราย) เพราะ `.gitattributes` คุมไว้แล้ว และห้ามให้ editor แปลงไฟล์เป็น CRLF เอง
- `skills/software-development/github/references/auth.md:83-84` = skill GitHub ของ Hermes เองก็สั่ง `git config --global user.name` / `user.email` แบบเดียวกับบทนี้
- repo นี้: `.gitattributes:2` `* text=auto eol=lf`, `.gitattributes:3-4` `.cmd`/`.bat` เป็น CRLF

ผลจริงใน cloud: clone repo นี้ด้วย `core.autocrlf=true` (ค่าที่แย่ที่สุดสำหรับ container) ไฟล์ยังออกมาเป็น LF เพราะ `.gitattributes` ชนะ

```text
i/lf    w/lf    attr/text=auto eol=lf 	README.md
i/lf    w/lf    attr/text=auto eol=lf 	compose.yaml
i/lf    w/lf    attr/text=auto eol=lf 	scripts/build-pages.sh
```

`i/` = ในที่เก็บของ Git (index), `w/` = ไฟล์บนเครื่อง (working tree), `attr/` = กฎจาก `.gitattributes`
ส่วน repo ทดลองที่ **ไม่มี** `.gitattributes` ผลขึ้นกับ `core.autocrlf` ล้วน ๆ:

```text
# autocrlf=input, git add ไฟล์ CRLF
warning: in the working copy of 'crlf.txt', CRLF will be replaced by LF the next time Git touches it
i/lf    w/crlf  attr/                 	crlf.txt
# checkout ใหม่ด้วย autocrlf=true
i/lf    w/crlf  attr/                 	lf.txt
# checkout ใหม่ด้วย autocrlf=false (input ก็ได้ผลเดียวกัน)
i/lf    w/lf    attr/                 	lf.txt
```

คำสั่ง `git ls-files --eol` จะใช้จริงบนเครื่องในบท 08 หลัง clone

## 3. ข้อมูลวิ่งยังไง

1. `git config --global user.name "..."` → Git เขียนลงไฟล์ `%USERPROFILE%\.gitconfig` (ไฟล์ข้อความธรรมดา สร้างให้ถ้ายังไม่มี)
2. Git อ่านค่าจาก 3 ระดับ ซ้อนกันตามลำดับ: **system** (`C:\Program Files\Git\etc\gitconfig` ทั้งเครื่อง)
   → **global** (`%USERPROFILE%\.gitconfig` ของผู้ใช้) → **local** (`.git\config` ของแต่ละ repo) ตัวหลังทับตัวหน้า
3. ตอน `git commit` Git เอา `user.name` + `user.email` ไปเขียนเป็นบรรทัด `author` และ `committer` ใน commit
4. ตอน `git add` Git ดู `.gitattributes` ก่อน ถ้าไม่มีกฎค่อยใช้ `core.autocrlf` แปลง CRLF → LF
5. ตอน checkout / clone Git ดูกฎเดียวกันว่าจะเขียนไฟล์ลง D: เป็น LF หรือ CRLF
6. บท 09 ขึ้นไป: ไฟล์บน D: ถูก bind mount เข้า container แบบไบต์ต่อไบต์ ไม่มีการแปลงใด ๆ ระหว่างทาง

## 4. รูปแบบข้อมูล: ค่าที่ตั้งในบทนี้

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน Windows |
|---|---|---|---|---|---|---|
| `user.name` | string | ชื่อที่ติดใน commit (คนเห็นบน GitHub) | `git config --global` | `git commit` | Hermes มี git config ของตัวเอง (ยังไม่ยืนยัน path) | `%USERPROFILE%\.gitconfig` ส่วน `[user]` |
| `user.email` | string | อีเมลใน commit ใช้ noreply กันอีเมลจริงหลุด | `git config --global` | `git commit`, GitHub ใช้จับคู่ commit กับบัญชี | ไม่เกี่ยว | `%USERPROFILE%\.gitconfig` ส่วน `[user]` |
| `core.autocrlf` | `true` / `input` / `false` | แปลงตัวจบบรรทัดตอน add / checkout | `git config --global` (และ installer เขียนในไฟล์ system) | `git add`, `git checkout`, `git clone` | ไม่เกี่ยว (container ใช้ไฟล์ตามที่อยู่บน D:) | global: `%USERPROFILE%\.gitconfig` · system: `C:\Program Files\Git\etc\gitconfig` (ยืนยันแล้ว มี `core.autocrlf=true`) |
| `.gitattributes` | ไฟล์ข้อความใน repo | กฎ line ending ต่อชนิดไฟล์ ชนะ `core.autocrlf` | คนเขียน repo | `git add`, `git checkout` | `/repo/.gitattributes` (บท 09) | `D:\hermes-learn\hermes-anatomy\.gitattributes` (บท 08) |

รูปร่างไฟล์ `.gitconfig` หลังจบบท (ผลจริงจาก cloud ด้วยชื่อสมมติ ของคุณจะเป็นชื่อจริง):

```ini
[user]
	name = Somchai Learner
	email = 12345678+somchai@users.noreply.github.com
[core]
	autocrlf = input
```

## 5. ขั้นตอนบนเครื่องผู้เรียน

ขั้นที่ 1-4: **ยืนยันบน Windows แล้ว** · ขั้นที่ 5: ยังไม่ได้ทดสอบบน Windows · ใช้ CMD ธรรมดา (Win+R → `cmd`) · รันที่โฟลเดอร์ไหนก็ได้ เพราะ `--global` เขียนลงไฟล์ในโฟลเดอร์ผู้ใช้เสมอ
ต้องทำบท 03 แล้ว (`git --version` ใช้ได้)

#### ขั้นที่ 1: ตั้งชื่อ

1. **ทำไปเพื่ออะไร:** ให้ทุก commit ที่ทำจากเครื่องนี้มีชื่อคุณ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   git config --global user.name "Your Name"
   ```
4. **อธิบาย:** `git config` = อ่าน/เขียนค่าตั้งของ Git · `--global` = เขียนระดับผู้ใช้ (`%USERPROFILE%\.gitconfig`) ใช้กับทุก repo ·
   `user.name` = ชื่อ key (ส่วน `[user]` ช่อง `name`) · `"Your Name"` = แทนด้วยชื่อคุณ **ต้องใส่ `"..."` เพราะมีช่องว่าง**
   (CMD ไม่รู้จัก `'...'` แบบ PowerShell) แนะนำชื่อภาษาอังกฤษ เพราะ CMD บางเครื่องแสดงภาษาไทยเพี้ยน ·
   เปลี่ยนอะไร: สร้าง/แก้ไฟล์ `.gitconfig` บนเครื่อง ไม่เปลี่ยนอะไรบน GitHub
5. **ผลที่ควรเห็น:** ไม่มีข้อความ ขึ้น prompt ใหม่ (Git เงียบเมื่อสำเร็จ)
6. **ถ้า error:**
   - `'git' is not recognized ...` = ยังไม่ได้ทำบท 03 หรือใช้หน้าต่างเก่า
   - ลืม `"..."` แล้วชื่อมีช่องว่าง = **ไม่มี error** แต่ได้ชื่อแค่คำแรก (ทดลองใน cloud: `user.name Your Name` ได้ `name = Your`) เช็กในขั้นที่ 4 แล้วรันใหม่แบบมี `"..."`
   - พิมพ์ชื่อผิด = รันคำสั่งเดิมด้วยชื่อที่ถูก ค่าใหม่ทับค่าเก่า
   - ย้อนกลับ: `git config --global --unset user.name`

#### ขั้นที่ 2: ตั้งอีเมล (แบบ noreply)

1. **ทำไปเพื่ออะไร:** ให้ GitHub จับคู่ commit กับบัญชีคุณ โดยไม่เปิดเผยอีเมลจริง
2. **เปิดที่ไหน:** [เบราว์เซอร์] แล้ว [CMD] อยู่ที่: ที่ไหนก็ได้
   - เปิด `https://github.com/settings/emails` หาบรรทัด "Keep my email addresses private" จะมีอีเมลรูปแบบ
     `ตัวเลข+ชื่อบัญชี@users.noreply.github.com` คัดลอกมา
3. **คำสั่ง:**
   ```cmd
   git config --global user.email "12345678+yourlogin@users.noreply.github.com"
   ```
4. **อธิบาย:** `user.email` = อีเมลที่ติดในทุก commit ซึ่ง **ใครเห็น commit ก็เห็นอีเมลนี้** จึงใช้แบบ noreply ·
   ตัวเลขหน้า `+` คือ id บัญชี GitHub ทำให้จับคู่ได้แม้เปลี่ยนชื่อบัญชี · แทนทั้งก้อนด้วยของคุณที่คัดลอกมา ·
   เปลี่ยนอะไร: แก้ `.gitconfig` บนเครื่อง ไม่เปลี่ยนอะไรบน GitHub
5. **ผลที่ควรเห็น:** ไม่มีข้อความ
6. **ถ้า error:**
   - ใช้อีเมลจริงไปแล้วและยังไม่ได้ commit = รันคำสั่งเดิมด้วย noreply ทับได้เลย
   - ติ๊ก "Block command line pushes that expose my email" ไว้ แล้วใช้อีเมลจริง = push ไม่ผ่าน (`GH007: Your push would publish a private email address`) แก้ให้เป็น noreply
   - ย้อนกลับ: `git config --global --unset user.email`

#### ขั้นที่ 3: ตั้ง line ending

1. **ทำไปเพื่ออะไร:** ไม่ให้ Git สร้างไฟล์ CRLF ที่ไปพังใน container
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   git config --global core.autocrlf input
   ```
4. **อธิบาย:** `core.autocrlf` = key ส่วน `[core]` · `input` = ตอน commit แปลง CRLF → LF ตอน checkout ไม่แปลง (ดูตารางหัวข้อ 1) ·
   ค่านี้ในระดับ global ทับค่า `true` ที่ installer ของ Git for Windows ตั้งไว้ในระดับ system (ยืนยันบนเครื่องผู้เรียนแล้ว ดูในขั้นที่ 4) ·
   เปลี่ยนอะไร: แก้ `.gitconfig` บนเครื่อง มีผลกับ clone / checkout ครั้งต่อไป ไฟล์ที่ checkout ไว้แล้วไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ไม่มีข้อความ แล้ว `git config core.autocrlf` ต้องได้ `input` (ยืนยันบนเครื่องผู้เรียนแล้ว)
6. **ถ้า error:**
   - พิมพ์ผิด เช่น `inputs` = ตอนตั้ง **ไม่มี error** แต่คำสั่ง git ถัดไปใน repo จะพังด้วย `fatal: bad boolean config value 'inputs' for 'core.autocrlf'` (ผลจริงใน cloud) รันคำสั่งนี้ใหม่ให้ถูก
   - ย้อนกลับ: `git config --global --unset core.autocrlf` (กลับไปใช้ค่าจากระดับ system)

#### ขั้นที่ 4: ดูค่าทั้งหมดและที่มา 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า Git อ่านค่าจากไฟล์ไหนบ้าง และค่าไหนทับค่าไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   git config --list --show-origin
   ```
4. **อธิบาย:** `--list` = แสดงทุกค่าจากทุกระดับ (ไม่ใส่ `--global` จึงเห็นครบ) · `--show-origin` = บอกไฟล์ต้นทางหน้าทุกบรรทัด ·
   key เดียวกันโผล่หลายบรรทัดได้ **บรรทัดล่างสุดคือค่าที่ใช้จริง** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
   file:C:/Program Files/Git/etc/gitconfig diff.astextplain.textconv=astextplain
   file:C:/Program Files/Git/etc/gitconfig filter.lfs.clean=git-lfs clean -- %f
   file:C:/Program Files/Git/etc/gitconfig filter.lfs.smudge=git-lfs smudge -- %f
   file:C:/Program Files/Git/etc/gitconfig filter.lfs.process=git-lfs filter-process
   file:C:/Program Files/Git/etc/gitconfig filter.lfs.required=true
   file:C:/Program Files/Git/etc/gitconfig http.sslbackend=openssl
   file:C:/Program Files/Git/etc/gitconfig http.sslcainfo=C:/Program Files/Git/mingw64/etc/ssl/certs/ca-bundle.crt
   file:C:/Program Files/Git/etc/gitconfig core.autocrlf=true
   file:C:/Program Files/Git/etc/gitconfig core.fscache=true
   file:C:/Program Files/Git/etc/gitconfig core.symlinks=false
   file:C:/Program Files/Git/etc/gitconfig pull.rebase=false
   file:C:/Program Files/Git/etc/gitconfig credential.helper=manager
   file:C:/Program Files/Git/etc/gitconfig credential.https://dev.azure.com.usehttppath=true
   file:C:/Program Files/Git/etc/gitconfig init.defaultbranch=main
   file:C:/Users/<ชื่อคุณ>/.gitconfig  core.editor="C:\Users\<ชื่อคุณ>\AppData\Local\Programs\Microsoft VS Code\bin\code" --wait
   file:C:/Users/<ชื่อคุณ>/.gitconfig  user.name=Your Name
   file:C:/Users/<ชื่อคุณ>/.gitconfig  user.email=12345678+yourlogin@users.noreply.github.com
   file:C:/Users/<ชื่อคุณ>/.gitconfig  filter.lfs.clean=git-lfs clean -- %f
   file:C:/Users/<ชื่อคุณ>/.gitconfig  filter.lfs.smudge=git-lfs smudge -- %f
   file:C:/Users/<ชื่อคุณ>/.gitconfig  filter.lfs.process=git-lfs filter-process
   file:C:/Users/<ชื่อคุณ>/.gitconfig  filter.lfs.required=true
   file:C:/Users/<ชื่อคุณ>/.gitconfig  core.autocrlf=input
   ```
   ผลจริงจากเครื่องผู้เรียน (ชื่อผู้ใช้และอีเมลแทนด้วยข้อความตัวอย่าง) บรรทัดสุดท้าย `core.autocrlf=input` จะโผล่หลังทำขั้นที่ 3
   ตอนที่ผู้เรียนรันครั้งแรกยังไม่มีบรรทัดนี้ Git จึงใช้ `true` จากไฟล์ system
   · ยืนยันแล้ว: installer ของ Git for Windows ตั้ง `core.autocrlf=true` ไว้ใน `C:/Program Files/Git/etc/gitconfig` และตั้ง `init.defaultbranch=main`, `credential.helper=manager` ด้วย
   · บรรทัด `core.editor` และ `filter.lfs.*` ใน `.gitconfig` อาจมีหรือไม่มีก็ได้ (ผู้เรียนมีอยู่ก่อนแล้ว บทนี้ไม่ได้สั่งตั้ง)
   Git แสดง path ด้วย `/` แม้อยู่บน Windows · ค่า `input` จาก `.gitconfig` อยู่ล่างกว่า `true` จาก system จึงชนะ
   เช็กค่าที่ใช้จริงด้วย `git config core.autocrlf` ต้องได้ `input` (ถ้าได้ `true` = ยังไม่ได้ทำขั้นที่ 3)
6. **ถ้า error:**
   - output ยาวเกินจอแล้วขึ้น `:` ด้านล่าง = Git เปิดตัวแบ่งหน้า (pager) กด `q` เพื่อออก
   - ไม่เห็นบรรทัด `.gitconfig` = ขั้นที่ 1-3 ไม่สำเร็จ หรือรันโดยไม่มี `--global`
   - เห็นบรรทัด `file:.git/config` = ตอนนี้อยู่ใน repo ใดสักอันโดยบังเอิญ ไม่ผิด แค่ย้ายไป `cd /d D:\hermes-learn` แล้วรันใหม่จะอ่านง่ายกว่า

#### ขั้นที่ 5: เปิดดูไฟล์จริง 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าค่าตั้งของ Git เป็นแค่ไฟล์ข้อความธรรมดา (แบบเดียวกับ config ของ Hermes ในบทหลัง)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   type "%USERPROFILE%\.gitconfig"
   ```
   แล้วลองเปิดด้วย VS Code:
   ```cmd
   code "%USERPROFILE%\.gitconfig"
   ```
4. **อธิบาย:** `type` = พิมพ์เนื้อไฟล์ออกจอ · `%USERPROFILE%` = โฟลเดอร์ผู้ใช้ เช่น `C:\Users\<ชื่อคุณ>` (CMD แทนค่าให้แม้อยู่ใน `"..."`) ·
   `.gitconfig` = ชื่อไฟล์ขึ้นต้นด้วยจุด · ใส่ `"..."` กันชื่อผู้ใช้ที่มีช่องว่าง · `code` = เปิดใน VS Code ดูมุมขวาล่างว่าไฟล์นี้เป็น `LF` หรือ `CRLF` ·
   เปลี่ยนอะไร: ไม่เปลี่ยน (อย่ากด Save ถ้าไม่ได้ตั้งใจแก้)
5. **ผลที่ควรเห็น:**
   ```text
   [user]
   	name = Your Name
   	email = 12345678+yourlogin@users.noreply.github.com
   [core]
   	autocrlf = input
   ```
6. **ถ้า error:**
   - `The system cannot find the file specified.` = ยังไม่มีไฟล์ (ขั้นที่ 1-3 ไม่สำเร็จ) หรือพิมพ์ชื่อไฟล์ผิด (ต้องมีจุดนำหน้า)
   - เผลอแก้ไฟล์จนพัง Git จะขึ้น `fatal: bad config line N in file C:/Users/.../.gitconfig` เปิดด้วย VS Code แล้วแก้บรรทัดนั้น หรือลบไฟล์แล้วทำขั้นที่ 1-3 ใหม่

## 6. ขั้นตอน GitHub ท้ายบท

`gh` ยังไม่ได้ login (บท 05) จึงทำใน **[เบราว์เซอร์]** เหมือนบท 03 · บนเครื่อง: ไม่เปลี่ยนทุกขั้น

1. **ตรวจ PR** [เบราว์เซอร์] `https://github.com/jjayna001z/hermes-anatomy/pull/12` → แท็บ **Files changed** → **Conversation** ดู ✓ **pages / build** · ✗ สีแดง = แปะบรรทัด `ผิด:` กลับมา ห้าม merge
2. **merge** [เบราว์เซอร์] หน้า PR → ▾ → **Create a merge commit** → **Merge pull request** → **Confirm merge** · บน GitHub: `main` ได้บทนี้ · undo: ปุ่ม **Revert**
3. **ติด tag `lesson-04`** [เบราว์เซอร์] `https://github.com/jjayna001z/hermes-anatomy/releases/new` → **Choose a tag** พิมพ์ `lesson-04` → **Create new tag: lesson-04 on publish** → **Target** = `main` → title `บท 04: ตั้งค่า Git ครั้งแรกและ line ending` → **Publish release**
4. **build `/v/04/`** [เบราว์เซอร์] **หลังจาก tag มีแล้วเท่านั้น** `https://github.com/jjayna001z/hermes-anatomy/actions/workflows/pages.yml` → **Run workflow** → `main` · ผลที่ควรเห็น: `https://jjayna001z.github.io/hermes-anatomy/v/04/` เปิดได้ · 404 = workflow เริ่มก่อน tag มีอยู่ ให้รันอีกรอบ

## 7. คำถามค้าง

- ปิดแล้ว: output ขั้นที่ 4 จากเครื่องผู้เรียนยืนยันว่า installer ตั้ง `core.autocrlf=true` ใน `C:/Program Files/Git/etc/gitconfig` และ `.gitconfig` อยู่ที่ `C:/Users/<ชื่อคุณ>/.gitconfig`
- ปิดแล้ว: ผู้เรียนยืนยันว่า `git config core.autocrlf` ได้ `input` หลังทำขั้นที่ 3 (ก่อนหน้านั้นได้ `true` จากไฟล์ system)
- ผลตอนลืม `"..."` และตอนพิมพ์ค่า autocrlf ผิด ยืนยันใน cloud (Linux) แล้ว บน Windows ยังไม่ยืนยัน
- (บท 03) ยังรอ output ขั้นที่ 6-7 ป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 03 จึงยังอยู่

## 8. Definition of Done

- [x] `notes/04-git-config.md`, หน้า `lessons/04-git-config.html`, flow 1 ชุด
- [x] check ผ่าน (ทดสอบใน cloud)
- [ ] ผู้เรียนรันขั้นที่ 1-5 บน Windows และแปะ output ขั้นที่ 4-5
- [ ] ผู้เรียน merge PR, ติด tag `lesson-04`, `/v/04/` เปิดได้, ปิด issue #11

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 9. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| Git | โปรแกรมจดประวัติไฟล์ (version control) ที่สร้าง commit, branch, tag ทำงานบนเครื่องเราได้แม้ไม่ต่อเน็ต | เหมือนสมุดบันทึกประจำตัวที่จดทุกการแก้งาน พร้อมวันที่และชื่อคนแก้ |
| `git config --global` | ตั้งค่า Git ระดับผู้ใช้ เก็บในไฟล์ `.gitconfig` ในโฟลเดอร์ผู้ใช้ มีผลกับทุก repo บนเครื่อง | เหมือนตั้งลายเซ็นท้ายอีเมลครั้งเดียว แล้วติดไปกับทุกฉบับที่ส่ง |
| `user.name` / `user.email` | ชื่อและอีเมลที่ Git เขียนลงทุก commit ว่าใครเป็นคนทำ ไม่ใช่รหัสผ่านและไม่ใช่การ login | เหมือนชื่อผู้ส่งหลังซองจดหมาย บอกว่าใครส่ง แต่ไม่ใช่กุญแจตู้ไปรษณีย์ |
| line ending (LF / CRLF) | อักขระที่มองไม่เห็นท้ายทุกบรรทัด Linux และ container ใช้ `LF` (`\n`) Windows ใช้ `CRLF` (`\r\n`) สคริปต์ที่เป็น CRLF มักพังเมื่อรันใน container | เหมือนการเว้นวรรคท้ายประโยคของสองภาษา คนอ่านภาษาหนึ่งเจออีกแบบก็สะดุด |
| `core.autocrlf` | ค่าที่บอก Git ว่าจะแปลง line ending ตอนเก็บและตอนดึงไฟล์ไหม บทนี้ตั้ง `input` = เก็บเป็น LF เสมอ ไม่แปลงเป็น CRLF ตอนดึง | เหมือนพนักงานแปลงหน่วยที่ประตูโกดัง ของเข้าโกดังต้องเป็นหน่วยมาตรฐานเดียวกันเสมอ |
| `.gitattributes` | ไฟล์ใน repo ที่กำหนด line ending ต่อชนิดไฟล์ มีผลกับทุกคนที่ clone และชนะค่า `core.autocrlf` ของแต่ละเครื่อง | เหมือนกฎของบ้านที่ติดไว้หน้าประตู ใครเข้ามาก็ต้องทำตาม ไม่ขึ้นกับนิสัยส่วนตัว |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [commit](00-lesson-site.md) (บท 00)
<!-- glossary:end -->
