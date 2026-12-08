# บท 13: volume กับ bind mount

- Phase 1: พื้นฐาน Docker · anatomy: `docker` · shell: CMD, Container · issue [#32](https://github.com/jjayna001z/hermes-anatomy/issues/32) · PR #33
- หน้าเว็บ: `site/lessons/13-volume-bind.html` (ล่าสุด) และ `/v/13/` (snapshot หลังติด tag `lesson-13`)
- ไฟล์ทดลอง: `labs/13-volume/compose.yaml`, `labs/13-volume/perf.sh`, `labs/13-volume/shared/` (มีแค่ `.gitignore`)
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

บท 10 เห็นแล้วว่าไฟล์ที่เขียนในชั้นเขียนได้ของ container หายไปพร้อม `docker rm` ถ้าอยากให้ข้อมูลอยู่รอด ต้องเก็บไว้ "นอก" container มี 2 แบบ: **named volume** (Docker เก็บให้ในดิสก์ของตัวเอง) และ **bind mount** (จับคู่โฟลเดอร์บน Windows เข้าไปใน container) บทนี้ใช้ project ชื่อ `lesson13` ที่มี service เดียวคือ `box` (บน `alpine:3.24.4`) ซึ่งมีทั้งสองแบบพร้อมกัน แล้วโยงไปยัง Hermes ที่เก็บข้อมูลทั้งหมดไว้ใน `/opt/data` และเราจะ bind mount `D:\hermes-learn\hermes-data` เข้าไปในบท 20

> **ยืนยันบน Windows แล้วทุกขั้น** (ผู้เรียนรายงานว่าผ่าน 2026-12-04 ยังไม่ได้แปะค่าละเอียดของขั้นที่ 10, 12, 13, 18, 19 จึงคงคำว่า "บน Windows คาดว่า" ไว้) · output ที่แสดงเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux, 2026-12-04) ซึ่ง bind mount เป็น `ext4` ไม่ใช่ `9p` แบบบน Windows ขั้นที่ผลบน Windows น่าจะต่าง (mountinfo, เจ้าของไฟล์, เวลา, inotify) เขียนไว้ว่า "บน Windows คาดว่า" และขอให้แปะผลจริง
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก หรือพิมพ์ "ผ่าน" · เปิด Docker Desktop ให้ Engine running ก่อน
> **ปลอดภัยกับของเดิมในเครื่อง:** ทุกอย่างที่บทนี้สร้างชื่อขึ้นต้นด้วย `lesson13` (container `lesson13-box-1`, network `lesson13_default`, volume `lesson13_notes`) · ขั้นลบใช้ `docker compose down -v` ในโฟลเดอร์ `labs\13-volume` ซึ่งลบเฉพาะ volume ที่ประกาศในไฟล์นี้ ห้ามใช้ `docker volume prune` หรือ `docker system prune` · named volume กินที่ดิสก์ของ Docker (ไดรฟ์ C: ของคุณ) บทนี้เขียนแค่ไฟล์เล็ก ๆ และลบทิ้งตอนจบ

## 1. ภาพรวม: ที่เก็บไฟล์ 3 แบบของ container

| แบบ | เขียนใน compose | ข้อมูลอยู่ที่ไหนจริง | เห็นใน File Explorer | อยู่รอด `down` | ลบด้วย |
|---|---|---|---|---|---|
| ชั้นเขียนได้ของ container (บท 10) | ไม่ต้องเขียน | ใน container | ไม่เห็น | **ไม่รอด** | `docker rm` / `down` |
| **named volume** (volume ที่มีชื่อ) | `notes:/data` + `volumes: notes:` | ดิสก์ของ Docker Desktop (VM ของ WSL2) `/var/lib/docker/volumes/lesson13_notes/_data` | ไม่เห็น | รอด | `down -v` หรือ `docker volume rm` |
| **bind mount** (ผูกโฟลเดอร์ของเครื่องเข้าไป) | `./shared:/shared` | โฟลเดอร์บน D: ของคุณเอง | **เห็น** แก้จากฝั่งไหนก็ได้ | รอด (Docker ไม่ลบไฟล์ของคุณ) | ลบไฟล์เองบน Windows |

**อ่านบรรทัด `volumes:` ยังไง:** `ต้นทาง:ปลายทาง[:ro]`
- **ซ้าย** = ต้นทาง ถ้าขึ้นต้นด้วย `.` `/` `~` หรือไดรฟ์ (`D:\`) = **bind mount** (path บน Windows) ถ้าเป็นชื่อเฉย ๆ เช่น `notes` = **named volume**
- **ขวา** = path **ใน container** (Linux ใช้ `/` ไม่มีไดรฟ์)
- `:ro` = read-only อ่านได้อย่างเดียว container แก้ไม่ได้
- `./shared` = path สัมพัทธ์จาก**โฟลเดอร์ของ `compose.yaml`** ไม่ใช่โฟลเดอร์ที่คุณยืนอยู่ ในบทนี้ = `D:\hermes-learn\hermes-anatomy\labs\13-volume\shared`
- named volume ต้องประกาศใต้ `volumes:` ระดับบนสุดด้วย compose ตั้งชื่อจริงเป็น `<project>_<ชื่อ>` = `lesson13_notes`

**path สองฝั่ง:** ไฟล์เดียวกันมีสองชื่อ `D:\hermes-learn\hermes-anatomy\labs\13-volume\shared\note.txt` (ฝั่ง Windows ใช้ `\` และมีไดรฟ์) = `/shared/note.txt` (ฝั่ง container ใช้ `/`) bind mount คือการบอก Docker ว่าสองชื่อนี้เป็นที่เดียวกัน สำหรับ Hermes ในบท 20: `D:\hermes-learn\hermes-data` ↔ `/opt/data` (upstream ใช้ `${USERPROFILE}/.hermes:/opt/data` ที่ `docker-compose.windows.yml:18`) path ที่มีช่องว่างต้องใส่เครื่องหมายคำพูดใน CMD และควรใส่ใน YAML ด้วยเพื่อให้อ่านชัด

**anonymous volume (volume ไม่มีชื่อ):** `Dockerfile:557` ของ Hermes มี `VOLUME [ "/opt/data" ]` ถ้าลืม mount อะไรไว้ที่ `/opt/data` Docker จะสร้าง volume ชื่อเป็นเลขฐาน 16 ยาว 64 ตัวให้เอง ข้อมูลไปอยู่ในดิสก์ของ Docker (C:) และหายาก ทดสอบใน cloud ด้วย image เล็กที่มีบรรทัด `VOLUME` เดียวกัน:

```text
$ docker run -d --name lesson13-anon lesson13-anon sleep 60
$ docker volume ls
DRIVER    VOLUME NAME
local     47587673ce8fbf5a652c41d92fda72d50fdb398fcd9e649cebdf4cade16770cf
$ docker inspect -f '{{range .Mounts}}{{.Type}} {{.Name}} -> {{.Destination}}{{end}}' lesson13-anon
volume 47587673ce8f...16770cf -> /opt/data
```

## 2. bind mount จาก D: บน Docker Desktop: 9p (drvfs)

container รันใน VM ของ WSL2 ส่วนไฟล์อยู่บน NTFS ของ Windows ไฟล์จึงต้องวิ่งข้าม VM ผ่านระบบไฟล์ชื่อ **9p** (โปรโตคอลแชร์ไฟล์ข้ามเครื่อง) ที่ WSL เรียกว่า **drvfs** ส่วน named volume อยู่บน `ext4` ในดิสก์ของ VM เอง ผลที่ตามมา:

| เรื่อง | named volume (`ext4` ใน VM) | bind mount จาก D: (`9p` / drvfs) | ผลกับ Hermes | ขั้นที่ลอง |
|---|---|---|---|---|
| ความเร็ว | เร็ว | ช้ากว่า โดยเฉพาะไฟล์เล็กจำนวนมาก (ทุกครั้งที่เปิด/เขียนไฟล์ต้องข้าม VM) | skills, sessions, logs เป็นไฟล์เล็กจำนวนมาก ช้ากว่าแต่ใช้งานได้ | 13 |
| สิทธิ์และเจ้าของไฟล์ | `chown` / `chmod` ได้จริงแบบ Linux | บน Windows คาดว่าเห็นเจ้าของเป็น `0` (root) และ `chown` ไม่มีผล (**ยังไม่ยืนยัน** ขอผลจริง) | `stage2-hook.sh:175-252` พยายาม `chown` `/opt/data` ให้ UID 10000 ถ้าทำไม่ได้แค่เตือนแล้วไปต่อ (`:219-220`, `:244-245`) | 11-12 |
| เฝ้าไฟล์ (inotify = กลไกที่ Linux แจ้งโปรแกรมเมื่อไฟล์เปลี่ยน) | ได้ | การเขียนจาก**ใน container** แจ้งได้ แต่การแก้จาก **Windows** คาดว่าไม่แจ้ง (**ยังไม่ยืนยัน**) | Hermes เช็กการเปลี่ยนของ `config.yaml` จาก `mtime`/ขนาดไฟล์ (`hermes_cli/config.py:173-178`) ไม่ใช้ inotify (grep ไม่พบ `inotify`/`watchdog` ในโค้ดที่รันจริง) แก้ไฟล์จาก VS Code บน Windows แล้ว Hermes เห็นได้ | 17-19 |
| SQLite WAL | ใช้ได้ปกติ | shared memory (`state.db-shm`) ข้าม VM ไม่ตรงกัน WAL พังเงียบได้ | `sqlite_support.py:212` `_CROSS_VM_FSTYPES` มี `9p` · `:262-289` อ่าน `/proc/self/mountinfo` → `state.db` ใหม่ใช้โหมด `DELETE` แทน WAL (docs `docker.md:387-394`) | 10 |
| ตัวจบบรรทัด | - | ไฟล์ที่ Windows เขียน (CMD, Notepad) เป็น CRLF ไฟล์จาก Linux เป็น LF | `.gitattributes` ของ repo นี้บังคับ LF (บท 04) | 18 |
| เปิดดูจาก Windows | ไม่ได้ (ต้อง `exec` เข้าไป) | **ได้** ด้วย File Explorer, `type`, VS Code | เหตุผลหลักที่โปรเจกต์นี้เลือก bind mount | 16 |
| พื้นที่ดิสก์ | กินดิสก์ของ Docker (C:) | อยู่บน D: | data ของ Hermes โตขึ้นเรื่อย ๆ (docs `docker.md:678`) | 20 |

**การตัดสินใจของโปรเจกต์:** ใช้ bind mount `D:\hermes-learn\hermes-data` ↔ `/opt/data` ตามที่ตั้งไว้ เพราะเปิดไฟล์จริงดูได้และไม่กิน C: ยอมแลกกับความเร็ว และพึ่งโค้ดของ Hermes ที่เลี่ยง WAL บน 9p เอง docs เสนอ named volume (`-v hermes-data:/opt/data`, `docker.md:394`) เป็นอีกทางแก้ของ WAL ถ้าวันหลังเจอปัญหา · กฎสำคัญ: **ห้ามให้ container 2 ตัวใช้โฟลเดอร์ data เดียวกันพร้อมกัน** (`docker.md:519`)

## 3. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `notes` → `lesson13_notes` | named volume | ที่เก็บของ Docker ชื่อ = project + ชื่อใน compose | `docker compose up` | engine | `/data` | ไม่มี (อยู่ใน VM `/var/lib/docker/volumes/lesson13_notes/_data`) |
| `/data/note.txt` | ไฟล์ข้อความ | ข้อมูลที่รอด `down` แต่หายเมื่อ `down -v` | ขั้นที่ 8 | ขั้นที่ 24 | `/data/note.txt` | ไม่มี |
| `./shared` | bind mount | โฟลเดอร์ของคุณที่ container เห็น | git (มี `.gitignore`) | engine | `/shared` | `labs\13-volume\shared` |
| `/shared/note.txt` | ไฟล์ข้อความ | เขียนได้ทั้งสองฝั่ง (LF จาก container, CRLF จาก CMD) | ขั้นที่ 9, 17 | ขั้นที่ 16, 18 | `/shared/note.txt` | `labs\13-volume\shared\note.txt` |
| `./perf.sh` | bind mount ไฟล์เดียว `:ro` | สคริปต์จับเวลา container แก้ไม่ได้ | git | `sh` ใน container | `/lab/perf.sh` | `labs\13-volume\perf.sh` |
| `Mounts[]` | list | สิ่งที่ mount ของ container: `Type` (`volume`/`bind`), `Source`, `Destination`, `RW` | engine ตอน `up` | `docker inspect` (บท 15) | ไม่มี | ไม่มี |
| `/proc/self/mountinfo` | ข้อความ บรรทัดละ mount | หลัง ` - ` คือชนิดระบบไฟล์ (`ext4`, `9p`) | kernel | `grep` (ขั้นที่ 10), `_mountinfo_fstype()` ของ Hermes | `/proc/self/mountinfo` | ไม่มี |
| `HERMES_HOME` | path | `/opt/data` บ้านของ Hermes ที่จะ bind mount | `Dockerfile:503` | `get_process_hermes_home()` | `/opt/data` | `D:\hermes-learn\hermes-data` (บท 20) |
| `VOLUME /opt/data` | คำสั่งใน image | ถ้าไม่ mount เอง Docker สร้าง anonymous volume | `Dockerfile:557` | engine ตอนสร้าง container | `/opt/data` | ไม่มี (ถ้าลืม mount) |

## 4. อ้างอิงโค้ด

repo นี้:
- `labs/13-volume/compose.yaml:12` `name: lesson13` · `:18` `- notes:/data` (named volume) · `:19` `- ./shared:/shared` (bind mount) · `:20` `- ./perf.sh:/lab/perf.sh:ro` (ไฟล์เดียว อ่านอย่างเดียว) · `:28` `inotifyd - /data:wcdn /shared:wcdn &` (พิมพ์ event: `n` สร้าง, `c` แก้, `w` เขียนเสร็จ, `d` ลบ) · `:33-34` ประกาศ `volumes: notes:`
- `labs/13-volume/perf.sh:8` เขียน 1000 ไฟล์แล้ว `time` จับเวลา · `:9` ลบไฟล์ทดสอบ
- `labs/13-volume/shared/.gitignore` กันไฟล์ที่ container เขียนไม่ให้ขึ้น Git

upstream (a6d60eda) Hermes รันใน Docker (ความหมาย ก):
- `Dockerfile:503` `ENV HERMES_HOME=/opt/data` · `:557` `VOLUME [ "/opt/data" ]`
- `docker-compose.windows.yml:17-18` `volumes: - ${USERPROFILE}/.hermes:/opt/data` (bind mount) · `:30-31` service `dashboard` mount ที่เดียวกัน (2 service คนละโปรแกรมใน data เดียว ไม่ใช่ 2 gateway)
- `docker-compose.yml:36-37` `- ~/.hermes:/opt/data` (Linux)
- `docker/main-wrapper.sh:65` `export HOME=/opt/data`
- `docker/stage2-hook.sh:175-252` เช็กและ `chown` `/opt/data` ให้ผู้ใช้ `hermes` · `:219-220`, `:244-245` ถ้า `chown` ไม่ได้ แค่เตือน "continuing"
- `sqlite_support.py:205-212` `_CROSS_VM_FSTYPES = frozenset({"virtiofs", "fuse.virtiofs", "9p", ...})` · `:262-282` `_mountinfo_fstype()` อ่าน `/proc/self/mountinfo` หา mount ที่ยาวที่สุดที่ครอบ path · `:285-289` `_detect_cross_vm_fs()`
- `hermes_cli/config.py:173-178` cache ของ config ผูกกับ `mtime_ns` และขนาดไฟล์ (ไม่ใช้ inotify)
- docs `website/docs/user-guide/docker.md:14` image ไม่เก็บสถานะ ข้อมูลอยู่ใน `/opt/data` · `:367-383` ตารางของใน `/opt/data` · `:387-394` WAL บน 9p/virtiofs และทางแก้ · `:519` ห้ามสอง container ใช้ data เดียวกัน · `:678` ขนาด data volume

## 5. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้นยืนยันบน Windows แล้ว · CMD ธรรมดา (Win+R → `cmd`) · เปิด Docker Desktop ให้ Engine running ก่อน · ขั้นที่ 8-15 อยู่**ใน container** (prompt `/ #`) เข้าด้วยขั้นที่ 7 ออกด้วยขั้นที่ 15

#### ขั้นที่ 1: ไปที่โฟลเดอร์ repo

1. **ทำไปเพื่ออะไร:** เริ่มจาก repo บทเรียน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```
4. **อธิบาย:** `cd` = เปลี่ยนโฟลเดอร์ · `/d` = เปลี่ยนไดรฟ์ด้วย · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ clone (บท 08)

#### ขั้นที่ 2: เอาไฟล์ทดลองจาก PR มา

1. **ทำไปเพื่ออะไร:** ได้โฟลเดอร์ `labs\13-volume` ที่ยังอยู่ใน PR #33
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 33
   ```
4. **อธิบาย:** ดึง branch ของ PR #33 แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 13 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่าง):**
   ```text
   Switched to a new branch 'claude/project-thread-ig2pia'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`

#### ขั้นที่ 3: เข้าโฟลเดอร์ทดลอง

1. **ทำไปเพื่ออะไร:** compose ใช้ `compose.yaml` ของโฟลเดอร์ปัจจุบัน และ `./shared` นับจากโฟลเดอร์นี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   cd labs\13-volume
   ```
4. **อธิบาย:** path สัมพัทธ์ต่อจากโฟลเดอร์ปัจจุบัน · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy\labs\13-volume>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ทำขั้นที่ 2

#### ขั้นที่ 4: อ่าน compose.yaml

1. **ทำไปเพื่ออะไร:** หาบรรทัด `volumes:` ทั้ง 3 แบบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   type compose.yaml
   ```
4. **อธิบาย:** `type` = แสดงเนื้อไฟล์ · จุดที่ต้องดู: `- notes:/data`, `- ./shared:/shared`, `- ./perf.sh:/lab/perf.sh:ro` และ `volumes: notes:` ท้ายไฟล์ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เนื้อไฟล์ ขึ้นต้นด้วย `# labs/13-volume/compose.yaml` (ภาษาไทยในคอมเมนต์อาจเพี้ยนใน CMD เปิด `code compose.yaml` จะอ่านชัด)
6. **ถ้า error:** `The system cannot find the file specified.` = อยู่ผิดโฟลเดอร์ ดูขั้นที่ 3

#### ขั้นที่ 5: เปิด project

1. **ทำไปเพื่ออะไร:** สร้าง volume `lesson13_notes` และ container `lesson13-box-1`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** แบบบท 11 แต่ตอนนี้มีบรรทัด `Volume ... Created` เพิ่ม · `alpine:3.24.4` มีจากบท 10 ไม่ต้องดาวน์โหลด · Docker Desktop อาจถามสิทธิ์แชร์โฟลเดอร์ D: (กด Allow/Share) · เปลี่ยนอะไร: มี network `lesson13_default`, volume `lesson13_notes`, container `lesson13-box-1`
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Volume lesson13_notes Created
    Network lesson13_default Created
    Container lesson13-box-1 Created
    Container lesson13-box-1 Started
   ```
6. **ถ้า error:** `Conflict. The container name "/lesson13-box-1" is already in use` = `docker rm -f lesson13-box-1` แล้วรันใหม่ · `mounts denied` / `file sharing` = เปิด Docker Desktop → Settings → Resources → File sharing ให้ D: (ถ้ามีหน้านี้) · undo: `docker compose down -v` (ขั้นที่ 25)

#### ขั้นที่ 6: ดู volume ของบทนี้ 📋

1. **ทำไปเพื่ออะไร:** เห็น named volume ที่ compose สร้าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   docker volume ls --filter name=lesson13
   ```
4. **อธิบาย:** `docker volume ls` = รายการ volume ทั้งเครื่อง (ของเดิมของคุณก็จะขึ้นด้วย ดูอย่างเดียวไม่เป็นไร) · `--filter name=lesson13` = เอาเฉพาะชื่อที่มีคำว่า `lesson13` · `DRIVER local` = เก็บในดิสก์ของ Docker เอง · bind mount **ไม่ขึ้น**ในรายการนี้ เพราะไม่ใช่ของที่ Docker ดูแล · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   DRIVER    VOLUME NAME
   local     lesson13_notes
   ```
   📋 แปะบรรทัด `local     lesson13_notes` หรือ "ผ่าน"
6. **ถ้า error:** ว่าง = ขั้นที่ 5 ไม่สำเร็จ ดู `docker compose ps`

> **ก่อนขั้นที่ 7:** ขั้นที่ 7 พาเข้า shell ใน container prompt จะเปลี่ยนจาก `D:\...>` เป็น `/ #` ตั้งแต่ตรงนั้นคุณอยู่ใน Linux: ใช้ `ls`, `cat`, path ขึ้นต้นด้วย `/` ไม่มีไดรฟ์ จนกว่าจะพิมพ์ `exit` (ขั้นที่ 15) container **ไม่ถูกลบ**ตอน exit เพราะคำสั่งหลักของมันยังวิ่งอยู่ (ต่างจาก `docker run -it --rm` ในบท 10)

#### ขั้นที่ 7: เข้า container

1. **ทำไปเพื่ออะไร:** เปิด shell ข้างใน `lesson13-box-1`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   docker compose exec box sh
   ```
4. **อธิบาย:** `exec` = รันคำสั่งเพิ่มใน container ที่วิ่งอยู่ (รายละเอียดบท 15) · `box` = ชื่อ service · `sh` = shell ของ Alpine · เปลี่ยนอะไร: มีโปรเซส `sh` เพิ่มใน container
5. **ผลที่ควรเห็น:** prompt เป็น `/ #`
6. **ถ้า error:** `service "box" is not running` = ทำขั้นที่ 5 ก่อน · `exec: "bash": not found` = พิมพ์ `bash` แทน `sh` (Alpine มีแค่ `sh`)

#### ขั้นที่ 8: เขียนไฟล์ลง named volume

1. **ทำไปเพื่ออะไร:** มีไฟล์ใน `/data` ไว้พิสูจน์ว่ารอด `down`
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson13-box-1` (prompt `/ #`)
3. **คำสั่ง:**
   ```sh
   echo from-container > /data/note.txt
   ```
4. **อธิบาย:** `echo ข้อความ > ไฟล์` = เขียนข้อความทับลงไฟล์ (สร้างใหม่ถ้าไม่มี) · `/data` = จุดที่ named volume `lesson13_notes` ต่ออยู่ · เปลี่ยนอะไร: มีไฟล์ใหม่ใน volume
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** `can't create /data/note.txt: nonexistent directory` = ไม่ได้อยู่ใน container ของบทนี้ (prompt ต้องเป็น `/ #`)

#### ขั้นที่ 9: เขียนไฟล์ลง bind mount

1. **ทำไปเพื่ออะไร:** ไฟล์นี้จะโผล่บน D: ทันที
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson13-box-1` (prompt `/ #`)
3. **คำสั่ง:**
   ```sh
   echo from-container > /shared/note.txt
   ```
4. **อธิบาย:** `/shared` = `labs\13-volume\shared` บน D: · ลองเปิด File Explorer ไปที่โฟลเดอร์นั้นจะเห็น `note.txt` · เปลี่ยนอะไร: มีไฟล์ใหม่บน D: (Git ไม่เห็นเพราะ `shared\.gitignore`)
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** `Permission denied` = แปะกลับมา (บน Windows ยังไม่ยืนยันเรื่องสิทธิ์)

#### ขั้นที่ 10: ดูชนิดระบบไฟล์ของแต่ละ mount 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า `/data` เป็น `ext4` และ `/shared` เป็น `9p` (วิธีเดียวกับที่ Hermes ใช้ตรวจ)
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson13-box-1` (prompt `/ #`)
3. **คำสั่ง:**
   ```sh
   grep -E ' /(data|shared) ' /proc/self/mountinfo
   ```
4. **อธิบาย:** `/proc/self/mountinfo` = ตารางที่ kernel บอกว่ามีอะไร mount อยู่ที่ไหน (บรรทัดละ mount) · `grep -E` = กรองบรรทัดด้วย pattern · `' /(data|shared) '` = บรรทัดที่มีคำว่า ` /data ` หรือ ` /shared ` · อ่านคำแรก**หลัง ` - `** = ชนิดระบบไฟล์ · Hermes อ่านไฟล์เดียวกันนี้ใน `_mountinfo_fstype()` (`sqlite_support.py:262`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตัดท้าย):**
   ```text
   110 92 254:0 /var/lib/docker/volumes/lesson13_notes/_data /data rw,relatime master:1 - ext4 /dev/vda rw,...
   111 92 254:0 /home/user/hermes-anatomy/labs/13-volume/shared /shared rw,relatime - ext4 /dev/vda rw,...
   ```
   บน Windows คาดว่าบรรทัด `/shared` เป็น `- 9p ...` และมีคำว่า `aname=drvfs` · `/data` ยังเป็น `ext4`
   📋 แปะคำหลัง ` - ` ของแต่ละบรรทัด เช่น `/data ext4, /shared 9p`
6. **ถ้า error:** ไม่มี output = พิมพ์ช่องว่างในเครื่องหมายคำพูดไม่ครบ ลอง `cat /proc/self/mountinfo` แล้วหาบรรทัดเอง

#### ขั้นที่ 11: ลองเปลี่ยนเจ้าของไฟล์ให้ UID 10000

1. **ทำไปเพื่ออะไร:** ทำแบบที่ `stage2-hook.sh` ของ Hermes ทำกับ `/opt/data` (เจ้าของ = ผู้ใช้ `hermes` UID 10000)
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson13-box-1` (prompt `/ #`)
3. **คำสั่ง:**
   ```sh
   chown 10000:10000 /shared/note.txt /data/note.txt
   ```
4. **อธิบาย:** `chown UID:GID ไฟล์...` = เปลี่ยนเจ้าของไฟล์ (UID = เลขผู้ใช้, GID = เลขกลุ่ม) · ใน container เราเป็น `root` จึงทำได้ · เปลี่ยนอะไร: เจ้าของไฟล์ (ถ้าระบบไฟล์ยอม)
5. **ผลที่ควรเห็น:** ไม่มี output (บน 9p อาจไม่มี error แต่ไม่มีผลจริง ดูขั้นที่ 12)
6. **ถ้า error:** `Operation not permitted` = ระบบไฟล์ไม่ยอมเปลี่ยนเจ้าของ แปะกลับมา ไม่เสียหาย (Hermes เจอแบบนี้แล้วแค่เตือน `stage2-hook.sh:219-220`)

#### ขั้นที่ 12: ดูเจ้าของและสิทธิ์ 📋

1. **ทำไปเพื่ออะไร:** เทียบผลของ `chown` บนสองระบบไฟล์
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson13-box-1` (prompt `/ #`)
3. **คำสั่ง:**
   ```sh
   ls -ln /data /shared
   ```
4. **อธิบาย:** `ls` = รายการไฟล์ · `-l` = แบบยาว (สิทธิ์, เจ้าของ, ขนาด, เวลา) · `-n` = แสดงเจ้าของเป็นตัวเลข · คอลัมน์ที่ 3-4 = UID GID · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   /data:
   total 4
   -rw-rw-rw-    1 10000    10000           15 Dec  4 04:22 note.txt

   /shared:
   total 4
   -rw-rw-rw-    1 10000    10000           15 Dec  4 04:22 note.txt
   ```
   บน Windows คาดว่า `/data` เป็น `10000 10000` แต่ `/shared` ยังเป็น `0 0` และสิทธิ์อาจเป็น `-rwxrwxrwx` (**ยังไม่ยืนยัน**) · โหมด `-rw-rw-rw-` ใน cloud มาจาก umask `0000` ของ cloud บน Docker Desktop คาดว่า `/data/note.txt` เป็น `-rw-r--r--` · `.gitignore` ไม่ขึ้นเพราะ `ls` ไม่แสดงไฟล์ขึ้นต้นด้วย `.` (ใช้ `ls -lan` ถ้าอยากเห็น)
   📋 แปะบรรทัด `note.txt` ทั้งสองบรรทัด
6. **ถ้า error:** `No such file or directory` = ยังไม่ได้ทำขั้นที่ 8-9

> **ก่อนขั้นที่ 13:** `perf.sh` (ต่อเข้ามาที่ `/lab/perf.sh` แบบ `:ro`) เขียนไฟล์เล็ก 1000 ไฟล์ลง `/data/perf` แล้วลง `/shared/perf` จับเวลาด้วย `time` แล้วลบทิ้ง ใช้เวลาไม่กี่วินาที

#### ขั้นที่ 13: จับเวลาเขียนไฟล์เล็ก 1000 ไฟล์ 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า bind mount จาก D: ช้ากว่า named volume เท่าไร
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson13-box-1` (prompt `/ #`)
3. **คำสั่ง:**
   ```sh
   sh /lab/perf.sh
   ```
4. **อธิบาย:** `sh ไฟล์` = รันสคริปต์ · `real` = เวลาจริงที่ผ่านไป · ระหว่างรันอาจเห็นโฟลเดอร์ `perf` โผล่แล้วหายใน File Explorer · เปลี่ยนอะไร: ไม่เหลืออะไร (สคริปต์ลบเอง)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   == /data: write 1000 small files ==
   real	0m 0.05s
   user	0m 0.00s
   sys	0m 0.05s
   == /shared: write 1000 small files ==
   real	0m 0.04s
   user	0m 0.00s
   sys	0m 0.04s
   ```
   ใน cloud ทั้งคู่เป็น `ext4` จึงเร็วเท่ากัน บน Windows คาดว่า `/shared` ช้ากว่าหลายเท่า (**ยังไม่ยืนยัน** ตัวเลขขึ้นกับเครื่อง)
   📋 แปะ 2 บรรทัด `real`
6. **ถ้า error:** `sh: syntax error` หรือเห็น `\r` = ไฟล์ `perf.sh` ถูกบันทึกเป็น CRLF (เช่นเปิดแก้ใน Notepad) ใช้ `git checkout -- perf.sh` ใน CMD (หลัง exit ขั้นที่ 15) เพื่อคืนไฟล์ · `can't open '/lab/perf.sh'` = ไม่ได้ `up -d` จากโฟลเดอร์ `labs\13-volume`

#### ขั้นที่ 14: ลองเขียนทับไฟล์ที่ mount แบบ :ro (ตั้งใจให้ error)

1. **ทำไปเพื่ออะไร:** เห็นว่า `:ro` กัน container ไม่ให้แก้ไฟล์ของเครื่อง
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson13-box-1` (prompt `/ #`)
3. **คำสั่ง:**
   ```sh
   echo x >> /lab/perf.sh
   ```
4. **อธิบาย:** `>>` = ต่อท้ายไฟล์ · `/lab/perf.sh` ถูก mount เป็น `:ro` (`compose.yaml:20`) · ใช้กับไฟล์ที่ container ควรอ่านอย่างเดียว เช่น config ที่ไม่อยากให้ถูกแก้ · เปลี่ยนอะไร: ไม่เปลี่ยน (ถูกปฏิเสธ)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   sh: can't create /lab/perf.sh: Read-only file system
   ```
6. **ถ้า error:** ไม่มี error = ไฟล์ถูกแก้ (ไม่ควรเกิด) ใน CMD (หลัง exit ขั้นที่ 15) ใช้ `git checkout -- perf.sh` คืนไฟล์ แล้วแปะกลับมา

#### ขั้นที่ 15: ออกจาก container

1. **ทำไปเพื่ออะไร:** กลับไปที่ CMD
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson13-box-1` (prompt `/ #`)
3. **คำสั่ง:**
   ```sh
   exit
   ```
4. **อธิบาย:** ปิด `sh` ที่ `exec` เปิดไว้ · container ยังวิ่งต่อ (ดูด้วย `docker compose ps`) · เปลี่ยนอะไร: โปรเซส `sh` หายไป
5. **ผลที่ควรเห็น:** prompt กลับเป็น `D:\hermes-learn\hermes-anatomy\labs\13-volume>`
6. **ถ้า error:** ยังเป็น `/ #` = พิมพ์ `exit` อีกครั้ง หรือกด Ctrl+D

#### ขั้นที่ 16: อ่านไฟล์ที่ container เขียนจากฝั่ง Windows

1. **ทำไปเพื่ออะไร:** ยืนยันว่า `/shared/note.txt` คือ `shared\note.txt` บน D:
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   type shared\note.txt
   ```
4. **อธิบาย:** path ฝั่ง Windows ใช้ `\` · ไฟล์ใน `/data` ทำแบบนี้ไม่ได้ เพราะ named volume ไม่อยู่บน D: · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
   from-container
   ```
6. **ถ้า error:** `The system cannot find the file specified.` = ขั้นที่ 9 ไม่สำเร็จ หรือ `up -d` จากโฟลเดอร์อื่น (`./shared` นับจากโฟลเดอร์ของ `compose.yaml`)

#### ขั้นที่ 17: เขียนต่อท้ายจากฝั่ง Windows

1. **ทำไปเพื่ออะไร:** แก้ไฟล์จาก Windows แล้วดูว่า container เห็นไหม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   echo from-windows>> shared\note.txt
   ```
4. **อธิบาย:** `>>` = ต่อท้ายไฟล์ (CMD) · **ไม่เว้นวรรคก่อน `>>`** ไม่งั้น CMD เก็บช่องว่างท้ายข้อความด้วย · CMD เขียนตัวจบบรรทัดเป็น CRLF · เปลี่ยนอะไร: ไฟล์บน D: มี 2 บรรทัด
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** `Access is denied.` = ไฟล์ถูกล็อก ปิดโปรแกรมที่เปิดไฟล์อยู่แล้วลองใหม่ · undo: ไม่ต้อง (ลบทั้งไฟล์ในขั้นที่ 26)

#### ขั้นที่ 18: container เห็นค่าที่ Windows เขียน 📋

1. **ทำไปเพื่ออะไร:** เห็นทั้งสองบรรทัด และเห็นตัวจบบรรทัดที่ต่างกัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   docker compose exec box cat -A /shared/note.txt
   ```
4. **อธิบาย:** `exec box คำสั่ง` = รันคำสั่งเดียวใน container แล้วกลับมา CMD ทันที (ไม่ต้องเข้า shell) · `cat -A` = แสดงอักขระที่มองไม่เห็น: `$` = ท้ายบรรทัด (LF), `^M` = CR · บรรทัดจาก Linux จบด้วย `$` บรรทัดจาก CMD จบด้วย `^M$` (CRLF บท 04) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (คาดการณ์บน Windows):**
   ```text
   from-container$
   from-windows^M$
   ```
   (ใน cloud เขียนด้วย bash ได้ `from-windows$` ไม่มี `^M`)
   📋 แปะ 2 บรรทัดนี้
6. **ถ้า error:** เห็นบรรทัดเดียว = ขั้นที่ 17 เขียนไปที่อื่น ดู `type shared\note.txt`

#### ขั้นที่ 19: container รู้ตัวไหมว่าไฟล์ถูกแก้ 📋

1. **ทำไปเพื่ออะไร:** ดู event ของ `inotifyd` ว่าการแก้จาก Windows ถูกแจ้งไหม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   docker compose logs --tail 4 box
   ```
4. **อธิบาย:** `--tail 4` = 4 บรรทัดสุดท้าย · ตัวอักษรหน้าบรรทัด `n` สร้าง, `c` แก้, `w` เขียนเสร็จ, `d` ลบ · `inotifyd` เฝ้าแค่ระดับโฟลเดอร์ (ไม่ลงไปใน `perf/`) · ถ้า 2 บรรทัดท้ายเป็น `c`/`w` ของ `/shared note.txt` = แจ้ง · ถ้าท้ายสุดยังเป็น `d /shared perf` (จากขั้นที่ 13) = การแก้จาก Windows **ไม่ถูกแจ้ง** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ซึ่งแจ้ง เพราะไม่มี 9p):**
   ```text
   box-1  | n	/shared	perf
   box-1  | d	/shared	perf
   box-1  | c	/shared	note.txt
   box-1  | w	/shared	note.txt
   ```
   บน Windows คาดว่า 2 บรรทัดท้ายเป็น `n /shared perf` และ `d /shared perf` (ไม่แจ้ง **ยังไม่ยืนยัน**)
   📋 แปะ 4 บรรทัด
6. **ถ้า error:** ไม่มี event เลยแม้แต่ของขั้นที่ 8-9 = แปะ `docker compose logs box` ทั้งหมดกลับมา

#### ขั้นที่ 20: named volume อยู่ที่ไหน

1. **ทำไปเพื่ออะไร:** เห็นว่า volume อยู่ในดิสก์ของ Docker ไม่ใช่บน D:
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   docker volume inspect lesson13_notes
   ```
4. **อธิบาย:** `inspect` = รายละเอียดเป็น JSON · `Mountpoint` = path **ใน VM ของ Docker Desktop** (ไม่ใช่ path บน Windows เปิดจาก File Explorer ไม่ได้) · `Labels` `com.docker.compose.project: lesson13` = compose เป็นเจ้าของ `down -v` จึงลบได้ถูกตัว · ดิสก์ของ Docker บนเครื่องคุณอยู่ที่ C: volume จึงกิน C: · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตัดบางส่วน):**
   ```text
   [
       {
           "Driver": "local",
           "Labels": {
               "com.docker.compose.project": "lesson13",
               "com.docker.compose.volume": "notes"
           },
           "Mountpoint": "/var/lib/docker/volumes/lesson13_notes/_data",
           "Name": "lesson13_notes",
           "Scope": "local"
       }
   ]
   ```
6. **ถ้า error:** `no such volume` = ชื่อผิด ดูขั้นที่ 6

#### ขั้นที่ 21: ลบ container (volume ยังอยู่)

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่า `down` ไม่ลบ named volume
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   docker compose down
   ```
4. **อธิบาย:** ลบ container + network (บท 11) แต่**ไม่มีบรรทัด Volume** · เปลี่ยนอะไร: container หาย ชั้นเขียนได้หาย volume และไฟล์บน D: อยู่
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson13-box-1 Removed
    Network lesson13_default Removed
   ```
6. **ถ้า error:** `error during connect` = Docker Desktop ปิดอยู่

#### ขั้นที่ 22: volume ยังอยู่ 📋

1. **ทำไปเพื่ออะไร:** เห็นด้วยตาว่า volume ยังอยู่หลัง `down`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   docker volume ls --filter name=lesson13
   ```
4. **อธิบาย:** เหมือนขั้นที่ 6 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   DRIVER    VOLUME NAME
   local     lesson13_notes
   ```
   📋 "ผ่าน" ถ้ายังเห็น `lesson13_notes`
6. **ถ้า error:** ว่าง = เผลอใช้ `down -v` ไปแล้ว ไปขั้นที่ 26 ได้เลย

#### ขั้นที่ 23: สร้าง container ใหม่

1. **ทำไปเพื่ออะไร:** container ตัวใหม่ต่อเข้ากับ volume เดิม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** ไม่มีบรรทัด `Volume ... Created` เพราะมีอยู่แล้ว · เปลี่ยนอะไร: container ใหม่ (hostname ใหม่)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Network lesson13_default Created
    Container lesson13-box-1 Created
    Container lesson13-box-1 Started
   ```
6. **ถ้า error:** แบบเดียวกับขั้นที่ 5

#### ขั้นที่ 24: ไฟล์ใน volume รอด 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า `/data/note.txt` ข้ามมาถึง container ตัวใหม่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   docker compose exec box cat /data/note.txt
   ```
4. **อธิบาย:** ไฟล์นี้เขียนใน container ตัวก่อน (ขั้นที่ 8) · นี่คือเหตุผลที่ Hermes เก็บทุกอย่างใน `/opt/data` (docs `docker.md:14`): อัปเดต image ลบ container ได้ ข้อมูลไม่หาย · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   from-container
   ```
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `No such file or directory` = volume ถูกลบไปแล้ว (ใช้ `down -v` ในขั้นที่ 21)

#### ขั้นที่ 25: ลบทั้งหมดรวม volume ของบทนี้

1. **ทำไปเพื่ออะไร:** เก็บกวาดของ `lesson13` ทั้งหมด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   docker compose down -v
   ```
4. **อธิบาย:** `-v` = ลบ volume ที่ประกาศใน `compose.yaml` นี้ด้วย (`lesson13_notes` เท่านั้น ไม่แตะ volume อื่นในเครื่อง) · **ไม่ลบไฟล์บน D:** (bind mount ไม่ใช่ของ Docker) · **อย่าใช้ `down -v` กับ Hermes** ถ้าวันหลังย้ายไปใช้ named volume เพราะข้อมูลจะหายหมด · เปลี่ยนอะไร: container, network, volume หาย
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson13-box-1 Removed
    Volume lesson13_notes Removed
    Network lesson13_default Removed
   ```
   เช็กซ้ำได้ด้วย `docker volume ls --filter name=lesson13` ต้องว่าง
6. **ถ้า error:** `volume is in use` = ยังมี container อื่นใช้ (ไม่ควรเกิด) แปะ `docker ps -a --filter name=lesson13` กลับมา

#### ขั้นที่ 26: ลบไฟล์ทดลองบน D:

1. **ทำไปเพื่ออะไร:** เก็บกวาดฝั่ง bind mount ที่ Docker ไม่ลบให้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   del shared\note.txt
   ```
4. **อธิบาย:** `del` = ลบไฟล์ (ไม่ลงถังขยะ) · เหลือแค่ `shared\.gitignore` ที่มากับ repo · เปลี่ยนอะไร: ไฟล์บน D: หาย · Git ไม่เห็นความต่าง
5. **ผลที่ควรเห็น:** ไม่มี output · `git status` ต้อง clean
6. **ถ้า error:** `Could Not Find` = ลบไปแล้ว ข้ามได้

#### ขั้นที่ 27: กลับไปที่ root ของ repo

1. **ทำไปเพื่ออะไร:** เตรียมดูไฟล์ของ upstream และขั้นตอน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\13-volume`
3. **คำสั่ง:**
   ```cmd
   cd ..\..
   ```
4. **อธิบาย:** `..` = ถอยขึ้นหนึ่งชั้น สองครั้ง · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy>`
6. **ถ้า error:** prompt ไม่ตรง = ใช้ `cd /d D:\hermes-learn\hermes-anatomy`

#### ขั้นที่ 28: หา VOLUME ใน Dockerfile ของ Hermes 📋

1. **ทำไปเพื่ออะไร:** เห็นด้วยตาว่า image ของ Hermes ประกาศ `/opt/data` เป็น volume
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /c:"VOLUME" upstream\hermes-agent\Dockerfile
   ```
4. **อธิบาย:** `findstr` = หาข้อความในไฟล์ · `/n` = แสดงเลขบรรทัด · `/c:"..."` = หาทั้งวลี · ถ้าไม่ mount อะไรที่ `/opt/data` Docker จะสร้าง anonymous volume ให้ (หัวข้อ 1) บท 20 เราจะ bind mount `D:\hermes-learn\hermes-data` ไว้ตรงนี้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
   557:VOLUME [ "/opt/data" ]
   ```
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `FINDSTR: Cannot open` = submodule ว่าง รัน `git submodule update --init`

## 6. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-12 · รายละเอียด 6 ส่วนครบในหน้าเว็บหัวข้อ 7 · **ยังไม่ต้อง merge: ทำหลังแปะผลจริงและ Claude อัปเดต PR แล้วเท่านั้น**

1. **ดูเว็บบท 13 ก่อน merge:** `docker compose up -d` แล้วเปิด `http://127.0.0.1:8080/lessons/13-volume-bind.html` · บนเครื่อง: มี container `hermes-anatomy-web-1` · GitHub: ไม่เปลี่ยน
2. **ดึงการแก้ล่าสุดของ PR:** `git pull` (บน branch ของ PR) · บนเครื่อง: ได้ commit ผลจริงจาก Windows
3. **เช็ก build ของ PR:** `gh pr checks 33` ต้องเห็น `build` `pass`
4. **merge:** `gh pr merge 33 --merge` · GitHub: `main` ได้บท 13 · undo: ปุ่ม Revert ในหน้า PR
5. **กลับ main:** `git switch main`
6. **ดึงของล่าสุด:** `git pull`
7. **submodule:** `git submodule update --init` (หมุดไม่เปลี่ยน ไม่มี output)
8. **เช็ก:** `git log --oneline -5` บนสุดเป็น `Merge pull request #33 ...` และ `git status` = clean
9. **ติด tag:** `gh release create lesson-13 --target main --title "Lesson 13" --generate-notes` · undo: `gh release delete lesson-13 --cleanup-tag`
10. **สร้าง /v/13/ (หลังติด tag):** `gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main`
11. **ปิดเว็บ:** `docker compose down`

## 7. Checklist

- [ ] `docker volume ls --filter name=lesson13` เห็น `lesson13_notes` 📋
- [ ] mountinfo: `/data` ชนิด `ext4`, `/shared` ชนิด `9p` 📋
- [ ] `ls -ln` หลัง `chown 10000:10000` 📋
- [ ] `perf.sh`: เวลา `real` ของ `/data` กับ `/shared` 📋
- [ ] `:ro` ขึ้น `Read-only file system`
- [ ] `type shared\note.txt` เห็น `from-container` · `cat -A` เห็นสองบรรทัด 📋
- [ ] `logs --tail 4 box`: การแก้จาก Windows ถูกแจ้งไหม 📋
- [ ] หลัง `down` + `up -d` ยังอ่าน `/data/note.txt` ได้ 📋
- [ ] `down -v` + `del shared\note.txt` แล้วไม่เหลือของ `lesson13`
- [ ] เจอ `557:VOLUME [ "/opt/data" ]` 📋
- [ ] ตอบ quiz ครบ
- [ ] แปะผลจริง → Claude อัปเดต PR → merge PR #33, ติด tag `lesson-13`, รัน `gh workflow run pages.yml`

## 8. Quiz

1. บรรทัด `- notes:/data` กับ `- ./shared:/shared` ต่างกันยังไง → **`notes` เป็นชื่อเฉย ๆ = named volume** (Docker เก็บในดิสก์ของตัวเอง) **`./shared` ขึ้นต้นด้วย `.` = bind mount** โฟลเดอร์บน D:
2. `docker compose down` (ไม่มี `-v`) แล้วไฟล์ใน named volume เป็นยังไง → **ยังอยู่** ลบเมื่อ `down -v` หรือ `docker volume rm` เท่านั้น ส่วนไฟล์ใน bind mount Docker ไม่ลบเลย
3. bind mount จาก D: ใน container เป็นระบบไฟล์อะไร และ Hermes ทำอะไรกับมัน → **`9p` (drvfs)** Hermes อ่าน `/proc/self/mountinfo` (`sqlite_support.py:262`) เจอ `9p` จึงสร้าง `state.db` ใหม่ในโหมด `DELETE` แทน WAL
4. ลืมใส่ `volumes:` ให้ Hermes แล้วรัน ข้อมูลใน `/opt/data` ไปอยู่ไหน → **anonymous volume** ชื่อเป็นเลขยาว ในดิสก์ของ Docker (C:) เพราะ `Dockerfile:557` `VOLUME [ "/opt/data" ]`
5. ทำไมโปรเจกต์นี้เลือก bind mount `D:\hermes-learn\hermes-data` แทน named volume → **เปิดไฟล์จริงดูได้จาก Windows และไม่กิน C:** แลกกับความเร็วที่ช้ากว่าและเรื่องสิทธิ์ไฟล์ ส่วนปัญหา WAL Hermes เลี่ยงให้เอง

## 9. คำถามค้าง

- ผู้เรียนรันผ่านทุกขั้นแล้ว ยังไม่ได้แปะค่าละเอียด: ชนิดระบบไฟล์ของ `/shared` (คาดว่า `9p`, `aname=drvfs`), ผล `chown` บน 9p, เวลา `perf.sh`, inotify ของการแก้จาก Windows, `cat -A` (คาดว่า `^M$`)
- ระบบไฟล์ของ `D:\hermes-learn` เอง (NTFS หรืออื่น) ยังไม่ยืนยัน ไม่กระทบบทนี้
- Docker Desktop บางเวอร์ชันอาจถามสิทธิ์แชร์ไดรฟ์ D: ตอน `up -d` ครั้งแรก ยังไม่ยืนยันกับ 4.55
- สำหรับบท 20-21: ใช้ bind mount `D:\hermes-learn\hermes-data:/opt/data` แล้วเช็ก fstype ของ `/opt/data` และ log คำเตือน WAL ตอนบูตแรก

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 10. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| bind mount | จับคู่โฟลเดอร์บนเครื่อง (เช่น `D:\hermes-learn\hermes-data`) กับ path ใน container (เช่น `/opt/data`) ให้เป็นโฟลเดอร์เดียวกัน แก้ฝั่งไหนอีกฝั่งก็เห็น | เหมือนหน้าต่างระหว่างสองห้อง วางของบนขอบหน้าต่าง คนทั้งสองห้องเห็นและหยิบของชิ้นเดียวกันได้ |
| named volume | ที่เก็บข้อมูลที่ Docker จัดการเองในดิสก์ของ Docker Desktop อยู่รอด `down` แต่ไม่เห็นใน File Explorer และถูกลบด้วย `down -v` | เหมือนตู้ฝากของของห้าง ของปลอดภัยแม้เราออกจากร้าน แต่ต้องไปเปิดที่ห้าง มองจากบ้านไม่เห็น |
| anonymous volume | volume ไม่มีชื่อ (ชื่อเป็นเลขยาว) ที่ Docker สร้างเองเมื่อ image ประกาศ `VOLUME` แต่เราไม่ได้ mount อะไรไว้ เช่น `/opt/data` ของ Hermes ถ้าลืม mount | เหมือนกล่องที่ไม่ได้เขียนชื่อในห้องเก็บของ มีของอยู่ แต่จำไม่ได้ว่าของใคร |
| `ต้นทาง:ปลายทาง[:ro]` | รูปแบบบรรทัดใน `volumes:` ซ้าย = path บนเครื่องหรือชื่อ volume ขวา = path ใน container `:ro` = container อ่านได้อย่างเดียว | เหมือนป้ายท่อ "จาก แท็งก์บนดาดฟ้า → ถึง ก๊อกในครัว" และ `:ro` คือก๊อกที่ใช้ดูอย่างเดียว ไขเติมกลับไม่ได้ |
| path ฝั่ง Windows กับฝั่ง container | ไฟล์เดียวกันมีสองชื่อ ฝั่ง Windows มีไดรฟ์และใช้ `\` (`D:\...\note.txt`) ฝั่ง container ใช้ `/` ไม่มีไดรฟ์ (`/shared/note.txt`) | เหมือนคนเดียวกันที่มีชื่อไทยและชื่อภาษาอังกฤษ เรียกชื่อไหนก็คนเดียวกัน แต่ต้องเรียกให้ถูกภาษา |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [disk image (.vhdx)](07-docker-desktop.md) (บท 07)
<!-- glossary:end -->
