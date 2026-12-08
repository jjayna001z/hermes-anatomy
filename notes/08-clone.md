# บท 08: git clone --recurse-submodules และ submodule คืออะไร

- Phase 0: เตรียมเครื่อง · anatomy: `host` · shell: CMD · issue [#20](https://github.com/jjayna001z/hermes-anatomy/issues/20) · PR #21
- หน้าเว็บ: `site/lessons/08-clone.html` (ล่าสุด) และ `/v/08/` (snapshot หลังติด tag `lesson-08`)
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

บทนี้ clone repo บทเรียนลง `D:\hermes-learn\hermes-anatomy` (บท 02 ตั้งใจเว้นโฟลเดอร์นี้ไว้ให้ clone สร้างเอง)
พร้อมโค้ด hermes-agent ที่ปักหมุดไว้ในรูป **submodule** (repo หนึ่งที่ซ้อนอยู่ใน repo อีกตัว โดย repo แม่จำแค่ "commit ไหน")
ตั้งแต่บทนี้ไป ขั้นตอน GitHub ท้ายบทรันจากในโฟลเดอร์ repo ได้ ไม่ต้องใส่ `-R` อีก

> **ยืนยันบน Windows แล้ว:** ขั้นที่ 1, 3 (clone ผ่าน, submodule 1.50 GiB, path `D:/...`), 4, 6 (` a6d60eda... (v0.23.6)`), 8 (`HEAD detached at a6d60eda2a`), 9 (`w/lf` ทั้งคู่) ผลตรงกับ cloud · ขั้น GitHub ท้ายบท `gh pr checkout`, `git pull`, `git fetch --tags`, `git switch --detach` ผ่าน (บอกในบท 09)
> ขั้นอื่น **ยังไม่ได้ทดสอบบน Windows** output เป็น**ผลจริงจาก cloud** (clone จาก GitHub วันที่ 2026-12-03) ยกเว้นที่เขียนว่าตัวอย่าง
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก หรือพิมพ์ "ผ่าน" · ไม่ต้องใช้ Docker ในบทนี้

## 1. ภาพรวม

1. `git clone URL` = ดาวน์โหลด repo ทั้งก้อน (ไฟล์ + ประวัติทั้งหมดใน `.git`) และ checkout branch `main` ลงโฟลเดอร์ชื่อเดียวกับ repo
2. ใน tree ของ `main` ตำแหน่ง `upstream/hermes-agent` ไม่ใช่โฟลเดอร์ไฟล์ แต่เป็น **gitlink** (รายการชนิด `160000 commit <sha>`) = "ตรงนี้ให้ใส่ repo อื่นที่ commit นี้"
3. `.gitmodules` (ไฟล์ข้อความใน repo) บอกว่า repo นั้นอยู่ที่ URL ไหน: `https://github.com/NousResearch/hermes-agent.git`
4. `--recurse-submodules` = หลัง clone repo แม่แล้ว ให้ clone submodule ต่อ: เก็บประวัติไว้ที่ `.git\modules\upstream\hermes-agent` แล้ว checkout commit `a6d60eda` ลง `upstream\hermes-agent` แบบ **detached HEAD** (ไม่อยู่บน branch ใด)
5. ใน `upstream\hermes-agent` มีไฟล์ชื่อ `.git` (ไม่ใช่โฟลเดอร์) เนื้อหา `gitdir: ../../.git/modules/upstream/hermes-agent` ชี้กลับไปที่เก็บประวัติ Hermes อ่านรูปแบบนี้เองใน `_git_common_dir()`
6. ขนาดจริงจาก cloud: ทั้งหมด ~1.9 GB (`.git\modules` ~1.6 GB เพราะเก็บประวัติ 80,022 commit ของ hermes-agent, ไฟล์ upstream ~335 MB, ของบทเรียน < 1 MB) ใช้เวลา ~2 นาที 45 วินาทีใน cloud
7. path ยาวที่สุดใน upstream 154 ตัวอักษร รวม `D:\hermes-learn\hermes-anatomy\upstream\hermes-agent\` (53) = 207 ไม่เกินขีด 260 ของ Windows · ไม่มีชื่อไฟล์ต้องห้ามของ Windows (`:` `?` `CON` `AUX` ฯลฯ), ไม่มีชื่อซ้ำแบบต่างแค่ตัวพิมพ์เล็กใหญ่, ไม่มี symlink (เช็กใน cloud ด้วย `git ls-files`)
8. repo `jjayna001z/hermes-anatomy` เป็น public จึง clone ได้โดยไม่ต้อง login (บน Windows output ไม่มีขั้นขอ login)

ผลจริงจาก cloud:

```text
$ git clone --recurse-submodules https://github.com/jjayna001z/hermes-anatomy.git
Cloning into 'hermes-anatomy'...
Submodule 'upstream/hermes-agent' (https://github.com/NousResearch/hermes-agent.git) registered for path 'upstream/hermes-agent'
Cloning into '/tmp/c1/hermes-anatomy/upstream/hermes-agent'...
Submodule path 'upstream/hermes-agent': checked out 'a6d60eda2aa6d0bf59189a79647ca8e35600a141'
$ git ls-tree HEAD upstream/hermes-agent
160000 commit a6d60eda2aa6d0bf59189a79647ca8e35600a141	upstream/hermes-agent
$ cat upstream/hermes-agent/.git
gitdir: ../../.git/modules/upstream/hermes-agent
$ git clone https://github.com/jjayna001z/hermes-anatomy.git c3   # ไม่มี --recurse-submodules
$ git -C c3 submodule status
-a6d60eda2aa6d0bf59189a79647ca8e35600a141 upstream/hermes-agent
```

## 2. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `submodule.<name>.path` | string | โฟลเดอร์ที่ submodule อยู่ (`upstream/hermes-agent`) | ผู้ดูแล repo (`git submodule add`) | `git submodule ...` | ไม่มี | `D:\hermes-learn\hermes-anatomy\.gitmodules` |
| `submodule.<name>.url` | URL | ที่ clone submodule (`https://github.com/NousResearch/hermes-agent.git`) | ผู้ดูแล repo | `git clone --recurse-submodules`, `git submodule update --init` | ไม่มี | `.gitmodules` และสำเนาใน `.git\config` หลัง init |
| gitlink | `160000 commit <sha 40 ตัว>` | commit ที่ปักหมุด `a6d60eda...` | `git add upstream/hermes-agent` ตอนเลื่อนหมุด | `git submodule update` | ไม่มี | อยู่ใน tree ของ commit (ดูด้วย `git ls-tree`) |
| prefix ของ `git submodule status` | อักขระ 1 ตัว | ` ` = ตรงหมุด, `-` = ยังไม่ init, `+` = checkout commit อื่นอยู่, `U` = ชนกันตอน merge | git | ผู้เรียน | ไม่มี | ไม่มี |
| `.git` ของ submodule | ไฟล์ข้อความ `gitdir: <path>` | ชี้ไปที่เก็บประวัติจริง | `git clone --recurse-submodules` | git, `_git_common_dir()` ของ Hermes | ไม่มี | `upstream\hermes-agent\.git` → `.git\modules\upstream\hermes-agent` |
| `HEAD` ของ submodule | sha (detached) | อยู่ที่ commit ไม่ใช่ branch | `git submodule update` | `git -C upstream\hermes-agent status` | ไม่มี | `.git\modules\upstream\hermes-agent\HEAD` |
| `commit` ใน install-stamp | sha | commit ที่ image ถูก build (ควรตรงกับ gitlink) | CI ของ upstream (`scripts/write_install_stamp.py`) | `hermes_cli/version_info.py` | `/opt/hermes/install-stamp.json` | ไม่มี (อยู่ใน image ดูในบท 20) |

## 3. อ้างอิงโค้ด

- `.gitmodules` ของ repo นี้ (2 บรรทัด `path`, `url`) และ tree ของ `main`: `160000 commit a6d60eda...	upstream/hermes-agent`
- `hermes_cli/_early_recovery.py:220` คอมเมนต์ "a gitlink, 160000, is a submodule's own checkout" = Hermes เองก็แยก gitlink ออกจากไฟล์ปกติ (`100644`/`100755`) และ symlink (`120000`)
- `hermes_cli/update_lock.py:111-115` `_git_common_dir()` docstring: `.git` เป็นโฟลเดอร์ หรือไฟล์ `gitdir: <path>` (linked worktree, submodule) = รูปแบบเดียวกับขั้นที่ 7
- `.gitattributes:7-13` บังคับ `eol=lf` ให้ `*.sh`, `Dockerfile`, `docker/entrypoint.sh` (ขั้นที่ 9 ยืนยันว่า checkout บน Windows ได้ LF)
- `.dockerignore:1-4` ไม่ส่ง `.git`, `.gitignore`, `.gitmodules` เข้า image และ `Dockerfile:432-438` บอกว่า image จึงเก็บ commit ไว้ใน `/opt/hermes/install-stamp.json` แทน (อ่านโดย `hermes_cli/version_info.py`) = ทางเช็กว่า image ตรงกับหมุดของเรา (บท 20)

## 4. ขั้นตอนบนเครื่องผู้เรียน

ขั้นที่ไม่ได้เขียนว่ายืนยันแล้ว: **ยังไม่ได้ทดสอบบน Windows** · CMD ธรรมดา (Win+R → `cmd`)

#### ขั้นที่ 1: ไปที่ D:\hermes-learn (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** ให้ clone ลงในโฟลเดอร์โปรเจกต์
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn
   ```
4. **อธิบาย:** `cd` = เปลี่ยนโฟลเดอร์ · `/d` = เปลี่ยนไดรฟ์ด้วย (C: → D:) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ ทำบท 02 ขั้นที่ 1

#### ขั้นที่ 2: เช็กที่ว่างและชื่อโฟลเดอร์

1. **ทำไปเพื่ออะไร:** ยืนยันว่ายังไม่มี `hermes-anatomy` และ D: ว่างพอ (~2 GB)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn`
3. **คำสั่ง:**
   ```cmd
   dir
   ```
4. **อธิบาย:** แสดงโฟลเดอร์ในที่ปัจจุบัน บรรทัดสุดท้าย `bytes free` = ที่ว่างบน D: · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่าง จากบท 02):** `<DIR>` 3 แถว `docker-disk`, `hermes-data`, `hermes-docker` และ `bytes free` มากกว่า 3,000,000,000
6. **ถ้า error:** มี `hermes-anatomy` อยู่แล้ว = clone ไปแล้ว ข้ามไปขั้นที่ 4 (ถ้าเป็นโฟลเดอร์ว่างที่สร้างเอง ลบด้วย `rmdir hermes-anatomy` ก่อน) · ที่ว่างไม่พอ = ลบของไม่ใช้บน D: ก่อน

#### ขั้นที่ 3: clone พร้อม submodule 📋 (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** ดาวน์โหลด repo บทเรียนและโค้ด hermes-agent ที่ปักหมุดในคำสั่งเดียว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn`
3. **คำสั่ง:**
   ```cmd
   git clone --recurse-submodules https://github.com/jjayna001z/hermes-anatomy.git
   ```
4. **อธิบาย:** `git clone` = copy repo จาก GitHub ทั้งไฟล์และประวัติ · `--recurse-submodules` = clone submodule ทุกตัวต่อทันที (ไม่ใส่ = ได้ `upstream\hermes-agent` เป็นโฟลเดอร์ว่าง) · URL = repo บทเรียน (`.git` ท้าย = รูปแบบ URL สำหรับ git) · ไม่ใส่ชื่อโฟลเดอร์ปลายทาง git จึงใช้ชื่อ repo = `hermes-anatomy` · เปลี่ยนอะไร: บนเครื่องเกิด `D:\hermes-learn\hermes-anatomy` (~1.9 GB) · บน GitHub: ไม่เปลี่ยน · ใช้เวลาหลายนาที ห้ามปิดหน้าต่าง
5. **ผลที่ควรเห็น (ผลจริงจากเครื่องผู้เรียน ตัดบางบรรทัด · ส่วน `Receiving objects` ของ submodule ใหญ่สุด 1.5 GB):**
   ```text
   Cloning into 'hermes-anatomy'...
   Receiving objects: 100% (266/266), 274.16 KiB | 2.21 MiB/s, done.
   Submodule 'upstream/hermes-agent' (https://github.com/NousResearch/hermes-agent.git) registered for path 'upstream/hermes-agent'
   Cloning into 'D:/hermes-learn/hermes-anatomy/upstream/hermes-agent'...
   remote: Enumerating objects: 905846, done.
   Receiving objects: 100% (905846/905846), 1.50 GiB | 20.23 MiB/s, done.
   Resolving deltas: 100% (655058/655058), done.
   Submodule path 'upstream/hermes-agent': checked out 'a6d60eda2aa6d0bf59189a79647ca8e35600a141'
   ```
   บรรทัดสุดท้ายต้องเป็น `a6d60eda...` ตรงกับ README · บน Windows git พิมพ์ path ของ submodule ด้วย `/` (`D:/hermes-learn/...`)
6. **ถ้า error:** `fatal: destination path 'hermes-anatomy' already exists and is not an empty directory.` = มีโฟลเดอร์แล้ว ดูขั้นที่ 2 · `RPC failed` / `early EOF` / `unable to access ... Could not resolve host` = เน็ตหลุด ลบโฟลเดอร์ที่ค้าง (`rmdir /s hermes-anatomy` แล้วตอบ `Y`) แล้วรันใหม่ · `Filename too long` = ไม่ควรเกิด (path สูงสุด 207) ถ้าเกิดแปะข้อความ · ถ้าหน้าต่าง login เด้ง = ปิดได้ repo เป็น public (แปะบอกด้วย) · undo: `rmdir /s hermes-anatomy` (ถาม `Are you sure (Y/N)?` ตอบ `Y`) ที่ `D:\hermes-learn` (ลบทั้ง repo ในเครื่อง GitHub ไม่เปลี่ยน)

#### ขั้นที่ 4: เข้าโฟลเดอร์ repo (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** คำสั่ง git ต่อจากนี้ต้องรันในโฟลเดอร์ repo
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn`
3. **คำสั่ง:**
   ```cmd
   cd hermes-anatomy
   ```
4. **อธิบาย:** path แบบสัมพัทธ์ (ต่อจากที่อยู่ตอนนี้) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy>`
6. **ถ้า error:** `cannot find the path` = clone ยังไม่สำเร็จ กลับขั้นที่ 3

#### ขั้นที่ 5: สถานะและประวัติของ repo

1. **ทำไปเพื่ออะไร:** ยืนยันว่าอยู่บน `main` ไม่มีไฟล์เปลี่ยน และเห็น commit ล่าสุด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   git status
   ```
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `status` = branch ปัจจุบันและไฟล์ที่เปลี่ยน · `log` = ประวัติ, `--oneline` = commit ละบรรทัด (sha สั้น + ข้อความ), `-5` = 5 ตัวล่าสุด (ยาวเกินจอให้กด `q` ออก) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   On branch main
   Your branch is up to date with 'origin/main'.

   nothing to commit, working tree clean
   ```
   ```text
   b850434 Merge pull request #19 from jjayna001z/claude/project-thread-e8o7g3
   0a925ff บท 07: แก้ชื่อ flow ให้ตรงกับที่ไม่ได้ย้ายดิสก์
   ...
   ```
   บรรทัดบนสุดคือบทล่าสุดที่ merge แล้ว (บท 08 ยังไม่ merge จึงยังไม่อยู่ใน `main`)
6. **ถ้า error:** `not a git repository` = ไม่ได้อยู่ในโฟลเดอร์ repo (ขั้นที่ 4) · มีไฟล์ขึ้น `modified` ทั้งที่ไม่ได้แก้ = เรื่อง line ending แปะ `git status` และ `git config core.autocrlf` (ต้องได้ `input` ตามบท 04) · ภาษาไทยเป็นตัวแปลก = ดูบนเว็บแทนได้ ไม่กระทบไฟล์

#### ขั้นที่ 6: ดูหมุดของ submodule 📋 (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** ยืนยันว่า `upstream\hermes-agent` อยู่ที่ commit ที่ปักหมุด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   git submodule status
   ```
4. **อธิบาย:** แสดง submodule ทุกตัว: อักขระตัวแรก (` ` ตรงหมุด / `-` ยังไม่ init / `+` อยู่ commit อื่น) + sha + path + tag ที่ใกล้ที่สุดในวงเล็บ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    a6d60eda2aa6d0bf59189a79647ca8e35600a141 upstream/hermes-agent (v0.23.6)
   ```
   ขึ้นต้นด้วย**ช่องว่าง** = ตรงหมุด · `(v0.23.6)` = ตรงกับ image ที่จะใช้ในบท 20
6. **ถ้า error:** ขึ้นต้นด้วย `-` = ยังไม่ได้ clone submodule ทำขั้นที่ 10 · ขึ้นต้นด้วย `+` = มีคน checkout commit อื่นใน submodule รัน `git submodule update` ให้กลับมาที่หมุด

#### ขั้นที่ 7: ส่องสามชิ้นที่ทำให้ submodule ทำงาน

1. **ทำไปเพื่ออะไร:** เห็นด้วยตาว่า repo แม่เก็บอะไรไว้: URL, commit, และตัวชี้ไปที่เก็บประวัติ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   type .gitmodules
   ```
   ```cmd
   git ls-tree HEAD upstream/hermes-agent
   ```
   ```cmd
   type upstream\hermes-agent\.git
   ```
4. **อธิบาย:** `type` = พิมพ์ไฟล์ข้อความ (บท 04) · `.gitmodules` = path + URL (ไฟล์ที่ commit ใน repo) · `git ls-tree HEAD <path>` = ดูรายการใน tree ของ commit ปัจจุบัน (`HEAD`) ที่ path นั้น ใช้ `/` ได้เพราะเป็น path ของ git ไม่ใช่ของ Windows · `upstream\hermes-agent\.git` = ใช้ `\` เพราะเป็น path ของ Windows ให้ `type` · ไฟล์ที่ขึ้นต้นด้วย `.` ไม่ซ่อนใน CMD แต่โฟลเดอร์ `.git` ของ repo แม่ถูกตั้งเป็น hidden ต้อง `dir /a` ถึงเห็น · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   [submodule "upstream/hermes-agent"]
   	path = upstream/hermes-agent
   	url = https://github.com/NousResearch/hermes-agent.git
   ```
   ```text
   160000 commit a6d60eda2aa6d0bf59189a79647ca8e35600a141	upstream/hermes-agent
   ```
   ```text
   gitdir: ../../.git/modules/upstream/hermes-agent
   ```
   `160000` = ชนิด gitlink (ไฟล์ปกติเป็น `100644`) · repo แม่ไม่ได้เก็บไฟล์ของ hermes-agent เลย เก็บแค่ sha นี้
6. **ถ้า error:** `The system cannot find the file specified.` ที่ไฟล์ `.git` = submodule ยังไม่ init (ขั้นที่ 10) · `ls-tree` ไม่มี output = พิมพ์ path ผิด (ต้องเป็น `upstream/hermes-agent` ไม่มี `/` ท้าย)

#### ขั้นที่ 8: สถานะข้างใน submodule 📋 (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** เห็นว่า submodule เป็น repo ของตัวเอง และอยู่แบบ detached HEAD
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   git -C upstream\hermes-agent status
   ```
4. **อธิบาย:** `-C <โฟลเดอร์>` = รัน git เหมือน `cd` เข้าไปก่อน แต่หน้าต่างไม่ย้าย (ใส่ก่อนชื่อคำสั่งย่อย) · detached HEAD = ชี้ commit ตรง ๆ ไม่ได้อยู่บน branch ซึ่งเป็นปกติของ submodule · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   HEAD detached at a6d60eda2a
   nothing to commit, working tree clean
   ```
6. **ถ้า error:** `fatal: cannot change to 'upstream\hermes-agent'` = submodule ยังไม่ init · มีไฟล์ขึ้น modified = ห้ามแก้ไฟล์ใน upstream (เป็นของอ้างอิง) ล้างด้วย `git -C upstream\hermes-agent restore .` แล้วแปะสิ่งที่เห็น

#### ขั้นที่ 9: line ending ของไฟล์ที่จะรันใน container 📋 (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** ยืนยันว่า `entrypoint.sh` บน Windows เป็น LF (บท 04) container จึงรันได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   git -C upstream\hermes-agent ls-files --eol docker/entrypoint.sh Dockerfile
   ```
4. **อธิบาย:** `ls-files --eol` = แสดง line ending ของไฟล์: `i/` = ใน repo, `w/` = ในโฟลเดอร์บนเครื่อง, `attr/` = กฎจาก `.gitattributes` · ระบุ 2 ไฟล์ (path ของ git ใช้ `/`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   i/lf    w/lf    attr/text=auto eol=lf 	Dockerfile
   i/lf    w/lf    attr/text=auto eol=lf 	docker/entrypoint.sh
   ```
   ต้องเป็น `w/lf` ทั้งคู่ (กฎ `eol=lf` ใน `.gitattributes:7-13` ชนะ `core.autocrlf` ทุกค่า)
6. **ถ้า error:** ได้ `w/crlf` = แปะบรรทัดกลับมา (ไม่ควรเกิด) แก้ได้ด้วยการลบไฟล์นั้นแล้ว `git -C upstream\hermes-agent checkout -- docker/entrypoint.sh`

#### ขั้นที่ 10: (ถ้าขั้นที่ 6 ขึ้น `-`) clone submodule ภายหลัง

1. **ทำไปเพื่ออะไร:** แก้กรณีลืม `--recurse-submodules` หรือ clone submodule ไม่จบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   git submodule update --init
   ```
4. **อธิบาย:** `update` = checkout submodule ให้ตรง gitlink · `--init` = คัด URL จาก `.gitmodules` ลง `.git\config` ก่อน (ครั้งแรกต้องมี) · ใช้ทุกครั้งหลัง `git pull` ที่หมุดเปลี่ยน · เปลี่ยนอะไร: บนเครื่องดาวน์โหลด ~1.6 GB · บน GitHub: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   Submodule 'upstream/hermes-agent' (https://github.com/NousResearch/hermes-agent.git) registered for path 'upstream/hermes-agent'
   Cloning into '.../hermes-anatomy/upstream/hermes-agent'...
   Submodule path 'upstream/hermes-agent': checked out 'a6d60eda2aa6d0bf59189a79647ca8e35600a141'
   ```
   ถ้า init แล้วจะไม่มี output = ตรงหมุดอยู่แล้ว
6. **ถ้า error:** เน็ตหลุดกลางทาง = รันคำสั่งเดิมซ้ำ git ทำต่อให้ · `fatal: not a git repository` = ไม่ได้อยู่ในโฟลเดอร์ repo

#### ขั้นที่ 11: เปิด repo ใน VS Code

1. **ทำไปเพื่ออะไร:** เดินดูไฟล์ทั้ง repo และ upstream แบบมีต้นไม้โฟลเดอร์
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   code .
   ```
4. **อธิบาย:** `code` = VS Code (บท 03) · `.` = โฟลเดอร์ปัจจุบัน · ครั้งแรกอาจถาม "Do you trust the authors" ตอบ Yes ได้ (repo ของคุณเอง) · แถบ Source Control จะเห็น 2 repo (แม่ + submodule) · เปลี่ยนอะไร: ไม่เปลี่ยนไฟล์
5. **ผลที่ควรเห็น:** หน้าต่าง VS Code เปิดโฟลเดอร์ `HERMES-ANATOMY` เห็น `notes`, `site`, `upstream`
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่หลังติดตั้ง (บท 03) หรือเปิด VS Code แล้ว File → Open Folder

## 5. ขั้นตอน GitHub ท้ายบท

[CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ตั้งแต่บทนี้ไม่ต้องใส่ `-R` เพราะ gh อ่าน repo จาก `origin` ของโฟลเดอร์นี้ (ยกเว้นข้อ 13 ใส่ไว้ให้รันจากที่ไหนก็ได้) · ผลที่ควรเห็นและถ้า error ของแต่ละข้ออยู่ในหน้าเว็บ หัวข้อ 6 · ข้อ 3, 7, 11 (`git fetch --tags`), 12 (`git switch --detach`) ผ่านบน Windows แล้ว (บอกในบท 09) ข้ออื่นยังไม่ได้ทดสอบบน Windows

1. `gh pr list` = PR ที่เปิดอยู่ (เห็น #21) · บนเครื่อง/GitHub: ไม่เปลี่ยน
2. `gh pr view 21` อ่านสรุป (`--web` เปิดเบราว์เซอร์) · ไม่เปลี่ยน
3. `gh pr checkout 21` = ดึง branch ของ PR มาเป็น branch ในเครื่องแล้วสลับไป · บนเครื่อง: ไฟล์บท 08 ปรากฏ (`dir notes` เห็น `08-clone.md`) · GitHub: ไม่เปลี่ยน · บท 09 จะรันเว็บจาก branch นี้ดูก่อน merge
4. `git switch main` = กลับ `main` (ไฟล์บท 08 หายจากโฟลเดอร์ เพราะยังไม่ merge) · branch ของ PR ยังอยู่ในเครื่อง ลบได้หลัง merge ด้วย `git branch -D <ชื่อ>`
5. `gh pr checks 21` ต้องเห็น `build` `pass`
6. `gh pr merge 21 --merge` = merge บน GitHub (`--squash` รวมเป็น commit เดียว, `--rebase` ต่อท้ายทีละตัว) · บนเครื่อง: ยังไม่เปลี่ยน · ถ้าถามเรื่องลบ branch ตอบตามใจ (ยังไม่ยืนยันว่าจะถาม) · undo: ปุ่ม Revert ในหน้า PR
7. `git pull` = ดึง `main` ล่าสุดลงเครื่อง (ตอนนี้เห็นบท 08)
8. `git submodule update --init` = ให้ submodule ตรงหมุดของ `main` (บทนี้หมุดไม่เปลี่ยน จึงไม่มี output)
9. `git log --oneline -5` และ `git status` = บนสุดเป็น `Merge pull request #21`, working tree clean
10. `gh release create lesson-08 --target main --title "Lesson 08" --generate-notes` = tag `lesson-08` บน GitHub · undo: `gh release delete lesson-08 --cleanup-tag`
11. `git fetch --tags` แล้ว `git tag` = ดึง tag ลงเครื่อง เห็น `lesson-00` ... `lesson-08`
12. `git switch --detach lesson-07` = ย้อนไฟล์ทั้งโฟลเดอร์ไปตอนจบบท 07 (detached HEAD) แล้ว `git switch main` กลับ · ไม่เปลี่ยนอะไรบน GitHub
13. `gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main` = build เว็บ + `/v/08/` (รันหลัง tag) · แล้วบอก Claude ปิด issue #20

## 6. คำถามค้าง

- ยังไม่ยืนยัน: เวลา clone และขนาดบน D: ของผู้เรียน (cloud ~2:45 นาที, ~1.9 GB)
- ปิดแล้ว: clone บน Windows ผ่านโดย output ไม่มีขั้นขอ login · การ push ครั้งแรก (GCM) ยังไม่เกิดในบทนี้ เพราะผู้เรียนไม่ได้ push
- ปิดแล้ว: บน Windows git พิมพ์ `Cloning into 'D:/hermes-learn/hermes-anatomy/upstream/hermes-agent'...`
- ปิดแล้ว: `git submodule status`, detached HEAD และ `w/lf` บน Windows ตรงกับ cloud
- ยังไม่ยืนยัน: `gh pr merge` ใน repo ที่ clone แล้วจะถามลบ branch หรือไม่

## 7. Definition of Done

- [x] `notes/08-clone.md`, หน้า `lessons/08-clone.html`, flow `flows/08-clone.json`
- [x] check และ build ผ่าน (ทดสอบใน cloud)
- [x] ผู้เรียนรันขั้นที่ 3, 6, 8, 9 บน Windows
- [ ] ผู้เรียน merge PR, ติด tag `lesson-08`, `/v/08/` เปิดได้, ปิด issue #20

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 8. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| `git clone` | ดาวน์โหลด repo ทั้งก้อน (ไฟล์ + ประวัติทั้งหมดใน `.git`) ลงโฟลเดอร์ใหม่บนเครื่อง | เหมือนถ่ายสำเนาแฟ้มงานทั้งแฟ้มพร้อมสมุดบันทึกประวัติ มาไว้ที่โต๊ะเรา |
| remote (`origin`) | ชื่อเล่นของ repo ต้นทางบน GitHub ที่ clone มา `git pull` ดึงจากมัน `git push` ส่งไปหามัน | เหมือนเบอร์สำนักงานใหญ่ที่บันทึกไว้ว่า "บ้าน" จะรายงานหรือขอข้อมูลใหม่ก็โทรเบอร์นี้ |
| submodule | repo หนึ่งที่ฝังอยู่ใน repo อีกตัว repo แม่จำแค่ว่าใช้ commit ไหน เช่น `upstream/hermes-agent` ปักหมุดที่ `a6d60eda` | เหมือนหนังสือที่อ้างอิงอีกเล่มพร้อมระบุ "ฉบับพิมพ์ครั้งที่ 3" ไม่ได้คัดลอกเนื้อหามาทั้งเล่ม |
| gitlink / `.gitmodules` | gitlink คือรายการใน repo แม่ที่บอกว่า "ตรงนี้ใส่ repo อื่นที่ commit นี้" ส่วน `.gitmodules` บอกว่า repo นั้นอยู่ที่ URL ไหน | gitlink เหมือนป้าย "ที่นั่งนี้จองให้คุณ A" ส่วน `.gitmodules` คือสมุดที่จดเบอร์ติดต่อคุณ A |
| ปักหมุด commit (pin) | ล็อกให้ทุกคนใช้โค้ด upstream commit เดียวกันเสมอ ทุก path:line ในบทเรียนจึงตรงกับโค้ดที่ผู้เรียนเปิดดู | เหมือนนัดเจอกันที่ "เสาไฟต้นที่ 12" ทุกคนไปที่เดียวกันเป๊ะ ไม่ใช่ "แถว ๆ ตลาด" |
| detached HEAD | สถานะที่ Git ชี้ commit ตรง ๆ ไม่ได้อยู่บน branch ไหน submodule อยู่สถานะนี้เป็นปกติ และใช้ตอนย้อนดูเว็บเก่าด้วย `git switch --detach lesson-NN` | เหมือนเปิดอัลบั้มดูรูปเก่า ดูได้ แต่ไม่ได้ต่อเรื่องราวใหม่จากตรงนั้น |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [repository (repo)](00-lesson-site.md) (บท 00) · [commit](00-lesson-site.md) (บท 00)
<!-- glossary:end -->
