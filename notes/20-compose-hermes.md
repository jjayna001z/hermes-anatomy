# บท 20: เขียน compose.yaml และ .env สำหรับ Hermes

- Phase 2: ติดตั้ง Hermes ใน Docker · anatomy: `docker`, `config` · shell: [CMD]
- issue #46 · PR #47 · หน้าเว็บ `site/lessons/20-compose-hermes.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยืนยันบน Windows แล้วทุกขั้น** (ผู้เรียนรายงานว่าผ่าน 2026-12-08, Compose v2.40.3-desktop.1) · ขั้นที่ 13 และ 16-28 แสดงผลจริงจากเครื่องผู้เรียน · output อื่นเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux, 2026-12-08) ยกเว้นที่เขียนว่า "คาดว่า"
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก **แปะผลของทุก 📋 รวมในข้อความเดียว** หรือพิมพ์ "ผ่าน" · เปิด Docker Desktop ให้ Engine running ก่อน
> **ปลอดภัยกับของเดิมในเครื่อง:** ของใน Docker ที่บทนี้สร้างชื่อขึ้นต้น `hermes-learn` ลบด้วย `docker compose down` (ขั้นที่ 27) · ไม่แตะ container `hermes` เดิม · ดาวน์โหลด image ราว 1.16 GB · **ยังไม่บูต Hermes** · ไม่มี API key · ไม่เปิด port · ไม่ mount docker socket
> **วิธีสอนแบบลงมือวางโค้ดเอง:** ขั้นที่ 4, 6, 7, 12, 14 สร้าง/แก้ไฟล์เองใน VS Code มีโค้ดตัวเต็ม + ตารางทีละบรรทัด + ส่วนที่เปลี่ยน + คำอธิบายความต่าง แล้วตรวจด้วย `docker compose config`
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · ตั้งแต่บทนี้คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## 1. เป้าหมาย

- เขียน `D:\hermes-learn\hermes-docker\compose.yaml` (v1 → v2 → v3) และ `.env` ของ compose เอง และอธิบายได้ทุกบรรทัด
- แยก `.env` ของ compose (ค่าที่ไม่ลับ) ออกจาก `hermes-data\.env` ของ Hermes (API key บท 22)
- ล็อก image ด้วย digest แล้วยืนยันว่าตรงกับ commit ที่ปักหมุด (`install-stamp.json`)
- พิสูจน์ bind mount `hermes-data` ↔ `/opt/data`, เห็นว่าเป็น `9p` และรู้ว่า Hermes เลี่ยง WAL เอง
- รู้ว่าทำไม compose ของเราต่างจาก `docker-compose.windows.yml` ของ upstream ทีละข้อ

## 1.1 ความรู้ที่ต้องมีก่อน

บท 12 (`.env`, `${VAR:?}`, ลำดับค่า) · บท 13 (bind mount) · บท 14 (port, loopback) · บท 15 (`run`/`exec`) · บท 16 (พื้นที่ดิสก์) · บท 17-18 (Dockerfile, entrypoint, s6, compose ของ upstream)


## 2. compose ของเราต่างจาก upstream ตรงไหน และทำไม
บท 18 อ่าน compose 2 ไฟล์ของ upstream แล้ว บทนี้**เขียนของเราเอง**ที่ `D:\hermes-learn\hermes-docker` ทีละเวอร์ชัน (v1 → v2 → v3) ตรวจด้วย `docker compose config` ทุกครั้ง
  แล้วพิสูจน์ด้วย container ชั่วคราวที่**ไม่บูต Hermes** (ทับ entrypoint) ว่า image ถูกตัว และ `hermes-data` จับคู่กับ `/opt/data` จริง · การบูตครั้งแรกอยู่ในบท 21
```text
Windows (D:)                                    Docker Desktop (WSL2)                 container hermes-learn-hermes-*
D:\hermes-learn\hermes-docker\
compose.yaml  ─┐  docker compose อ่าน
.env          ─┴─► แทน ${HERMES_IMAGE} ${HERMES_DATA} ─► Engine ─► image @sha256:0baca7f8… ─► PID 1 (บทนี้: cat/grep/ls)
D:\hermes-learn\hermes-data\  ◄═══════ 9p (drvfs) ═══════ bind mount ═══════════════════► /opt/data  (= HERMES_HOME)
(ว่าง: บท 21 stage2 จะเติม .env, config.yaml, SOUL.md, skills, logs, state.db)
```

| หัวข้อ | upstream `docker-compose.windows.yml` | ของเรา (v3) | เหตุผล |
|---|---|---|---|
| ชื่อ | `container_name: hermes` (`:15`) | `name: hermes-learn` ไม่ตั้ง container_name | เครื่องคุณมี container `hermes` อยู่แล้ว (กล่อง 3) ชื่อซ้ำ = `Conflict` |
| image | `nousresearch/hermes-agent:latest` (`:14`) | `v0.23.6@sha256:0baca7f8…` ผ่าน `.env` | ตรงกับ commit ที่ปักหมุด docs `docker.md:22` แนะนำ digest · `latest` เลื่อนเองได้ |
| ข้อมูล | `${USERPROFILE}/.hermes:/opt/data` (`:18`) อยู่บน C: | `${HERMES_DATA}:/opt/data` = `D:\hermes-learn\hermes-data` ผ่าน `.env` | เปิดไฟล์ดูได้, ไม่กิน C: · path ผิด = Docker Desktop สร้างโฟลเดอร์ว่างใหม่เงียบ ๆ (ผลจริงกล่อง 22-24) จึงต้องดู `source:` ใน `config` ก่อนบูต · `create_host_path: false` ใช้ไม่ได้กับ Compose v2.40.3-desktop.1 |
| UID | `HERMES_UID=10000`, `HERMES_GID=10000` (`:20-21`) | ไม่ตั้ง | เท่าค่าเริ่มต้นอยู่แล้ว และบน 9p ของ Windows เจ้าของไฟล์แบบ Linux ไม่มีผล (บท 13) |
| command / restart | `["gateway", "run"]`, `unless-stopped` (`:22`, `:16`) | เหมือนกัน | `gateway run` ใน container ถูกส่งไปให้ s6 เฝ้า (`hermes_cli/gateway.py:4814`) ตัวหลักเหลือ `sleep infinity` (`:4858`) ยืนยันคำถามค้างจากบท 18 ด้วยโค้ด จะเห็นจริงบท 21 |
| ports | เฉพาะ service dashboard `127.0.0.1:9119` (`:36-37`) | **ไม่มี** | dashboard ของ upstream ใช้ไม่ได้ (exit 78 บท 18) · API server ฟัง 127.0.0.1 ใน container (บท 14) · เพิ่ม port ในบท 25 พร้อม auth (เปลี่ยนจากแผนในบท 18 ที่ว่าจะใส่ ports ในบทนี้) |
| dashboard | container แยก `hermes-dashboard` (`:24-38`) | ไม่มี | docs `docker.md:180`: dashboard แยก container ต้องแชร์ PID/network กับ gateway ซึ่ง Windows ไม่มี host network |
| เพิ่มเอง | ไม่มี | `HERMES_TIMEZONE`, `logging` 3×10 MB | เวลาใน Hermes เป็นเวลาไทย (`hermes_time.py:95`) · log ของ container ไม่บวมกินดิสก์ (บท 16) |
### .env สองไฟล์ ไม่เกี่ยวกัน

| ไฟล์ | ใครอ่าน | อ่านตอนไหน | ใส่อะไร | บทที่ใช้ |
|---|---|---|---|---|
| `D:\hermes-learn\hermes-docker\.env` | `docker compose` บน Windows | ทุกคำสั่ง compose ก่อนคุยกับ Engine | ค่าที่ไม่ลับ: `HERMES_IMAGE`, `HERMES_DATA` · Hermes ใน container มองไม่เห็น | บทนี้ |
| `D:\hermes-learn\hermes-data\.env` = `/opt/data/.env` | Hermes ใน container (`load_hermes_dotenv()` แบบ override บท 12) | ทุกครั้งที่ Hermes เริ่ม | **API key** และความลับ · stage2 สร้างให้ตอนบูตแรก (บท 18) | บท 21-22 |
**ฐานข้อมูลบน bind mount ของ Windows:** docs `docker.md:387-394` เตือนว่า SQLite แบบ WAL พังเงียบบนระบบไฟล์ที่ข้าม VM เช่น 9p ของ Docker Desktop บน Windows
  โค้ดที่ปักหมุดตรวจเองจาก `/proc/self/mountinfo` (`sqlite_support.py:262` `_mountinfo_fstype()`, รายชื่อชนิดที่ `:212`) แล้วไม่เปิด WAL ให้ฐานข้อมูลใหม่ (`:423-431`) · กล่อง 18 ให้คุณดูบรรทัดเดียวกับที่ Hermes อ่าน
  · อีกกฎที่ต้องจำตั้งแต่บท 21: **ห้ามมี gateway สองตัวใช้โฟลเดอร์ข้อมูลเดียวกันพร้อมกัน** (`docker.md:411`)
**Docker สองความหมาย:** บทนี้คือ (ก) Hermes รันอยู่ใน Docker · compose ของเรา**ไม่ mount** `/var/run/docker.sock` ซึ่งเป็นทางของ (ข) Hermes ใช้ Docker เป็น terminal backend · ความเสี่ยงของ socket (ใครสั่งได้ = root ของเครื่อง) อธิบายเต็มในบท 44


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/20-compose-hermes.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b40`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **CMD (cmd.exe) → VS Code** (คุณเขียนไฟล์เองใน VS Code): กล่อง 4, 6, 7, 12, 14
2. **VS Code → hermes-docker\compose.yaml** (compose.yaml = ใบสั่งงาน): บอกว่า service `hermes` ใช้ image อะไร คำสั่งอะไร mount อะไร
3. **VS Code → hermes-docker\.env** (.env = ค่าที่ใบสั่งงานเว้นไว้): compose.yaml เว้นช่อง ${...} ไว้ ส่วนค่าจริงอยู่ใน .env ข้าง ๆ กัน ย้าย path หรือเปลี่ยนเวอร์ชันแก้ที่ .env บรรทัดเดียว · *เปรียบเทียบ:* เหมือนแบบฟอร์มสั่งงานที่พิมพ์ไว้ถาวร กับใบกรอกค่าที่แนบมาด้วย
4. **CMD (cmd.exe) → docker compose (CLI)** (docker compose config / pull / run): ทุกคำสั่งของ compose เริ่มจากอ่านสองไฟล์นี้
5. **docker compose (CLI) → hermes-docker\.env** (แทนค่า ${...}): ลำดับ: ตัวแปรของ CMD → `.env` · `:?` = ไม่มีค่าให้หยุด
6. **docker compose (CLI) → Docker Engine (WSL2)** (ส่งงานให้ Engine): compose แปลงไฟล์เป็นคำขอ API ของ Docker
7. **Docker Engine (WSL2) → Docker Hub (registry)** (ดึง image ด้วย digest): ได้ของชิ้นเดียวกับที่บทเรียนทดสอบเสมอ
8. **Docker Engine (WSL2) → container ชั่วคราว (run --rm)** (สร้าง container ชั่วคราว): บทนี้ทับ entrypoint ทุกครั้ง จึงไม่บูต Hermes (บูตจริงบท 21)
9. **container ชั่วคราว (run --rm) → hermes-data ↔ /opt/data (bind)** (/opt/data = D:\hermes-learn\hermes-data): ไฟล์เดียวกันมีสองชื่อ ฝั่ง Windows กับฝั่ง container เขียนฝั่งหนึ่ง อีกฝั่งเห็นทันที · *เปรียบเทียบ:* ตู้ที่มีสองประตู ประตูหน้าอยู่ในบ้านคุณ ประตูหลังเปิดเข้าครัวของ container

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `name` | string | ชื่อ project = คำนำหน้าของ container/network | compose.yaml v1 | docker compose | label `com.docker.compose.project` | `hermes-docker\compose.yaml` |
| `HERMES_IMAGE` | string (repo:tag@sha256:…) | image ที่ล็อก digest | `.env` (กล่อง 6) | compose (interpolation) | ไม่มี (compose ใช้เอง) | `hermes-docker\.env` |
| `HERMES_DATA` | path Windows | ต้นทางของ bind mount | `.env` | compose → Engine | ไม่มี | `hermes-docker\.env` |
| `${VAR:?msg}` | ไวยากรณ์ compose | ไม่มีค่า = หยุดพร้อม msg | compose.yaml v2 | compose | ไม่มี | ไม่มี |
| `volumes[0]` | bind (short syntax) | `source` ↔ `target` · ต้นทางไม่มี = Docker Desktop สร้างให้ | compose.yaml v2/v3 | Engine | `/opt/data` | `D:\hermes-learn\hermes-data` |
| `HERMES_HOME` | env ของ image | บ้านของ Hermes | `Dockerfile:503` | Hermes ทุกตัว | `/opt/data` | `hermes-data` |
| `HERMES_TIMEZONE` | IANA tz | เขตเวลาที่ Hermes ใช้ | compose.yaml v3 `environment:` | `hermes_time.py:95` | env ของ container | ไม่มี (อยู่ใน compose.yaml) |
| `logging.options` | max-size / max-file | หมุน log ของ `docker compose logs` | compose.yaml v3 | Docker Engine | `/var/lib/docker/containers/<id>/*-json.log` (ใน VM) | ใน `docker-disk` |
| `install-stamp.json` | JSON | commit/เวอร์ชันที่ build image | Dockerfile ตอน build (บท 17) | คุณ (กล่อง 17) | `/opt/hermes/install-stamp.json` | ไม่มี (ใน image) |
| mountinfo fstype | string | ชนิดระบบไฟล์ของ `/opt/data` (`9p` บน Windows) | kernel | `sqlite_support.py:262` | `/proc/self/mountinfo` | ไม่มี |
| `.gitignore` | รายชื่อไฟล์ | กัน `.env` ขึ้น Git | กล่อง 14 | git | ไม่มี | `hermes-docker\.gitignore` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `Dockerfile:503` (`HERMES_HOME`), `:557` (`VOLUME`), `:591` (ENTRYPOINT)
- `docker-compose.windows.yml:14`, `:15`, `:16`, `:18`, `:20-21`, `:22`, `:24-38`
- `docker/main-wrapper.sh:97` · `hermes_cli/gateway.py:4814` (`_maybe_redirect_run_to_s6_supervision()`), `:4858`
- `sqlite_support.py:212` (`_CROSS_VM_FSTYPES`), `:262` (`_mountinfo_fstype()`), `:285` (`_detect_cross_vm_fs()`), `:423-431`
- `hermes_time.py:95` (`_env_timezone()`) · `gateway/run.py:1938-1939`
- docs `website/docs/user-guide/docker.md:22`, `:180`, `:387-394`, `:411`, `:543`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้นยืนยันบน Windows แล้ว · CMD ธรรมดา หน้าต่างเดียวตลอด · เปิด Docker Desktop ให้ Engine running ก่อน · ขั้นที่ 2-28 อยู่ที่ `D:\hermes-learn\hermes-docker` · ขั้นที่ 10 ตั้งใจให้ error · ขั้นที่ 22-26 ทดลองพิมพ์ path ผิด

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ไฟล์ของบทนี้ทั้งหมดอยู่ที่ `D:\hermes-learn\hermes-docker` (สร้างไว้แล้วในบท 02) และ `docker compose` อ่านไฟล์จากโฟลเดอร์ปัจจุบัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```
4. **อธิบาย:** `cd` = เปลี่ยนโฟลเดอร์ · `/d` = เปลี่ยนไดรฟ์ด้วย ถ้าตอนนี้อยู่ C: · ครั้งนี้เขียนไฟล์ที่ **ตัวโฟลเดอร์ `hermes-docker` เอง** ไม่ใช่ในโฟลเดอร์ย่อย `lab18` เพราะเป็น compose ใช้งานจริง · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่าง CMD นี้
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-docker>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ ย้อนบท 02 (`mkdir D:\hermes-learn\hermes-docker`)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (CMD จำโฟลเดอร์ปัจจุบัน): ทุกคำสั่งต่อจากนี้ในหน้าต่างนี้เริ่มที่โฟลเดอร์นี้ compose จะหา `compose.yaml` และ `.env` ที่นี่

#### ขั้นที่ 2: ดูว่าในโฟลเดอร์มีอะไรอยู่แล้ว

1. **ทำไปเพื่ออะไร:** ก่อนสร้างไฟล์ เช็กว่ายังไม่มี `compose.yaml` หรือ `.env` เก่าอยู่ (จะได้ไม่วางทับของที่ไม่รู้ที่มา)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   dir
   ```
4. **อธิบาย:** `dir` = แสดงรายการไฟล์ในโฟลเดอร์ปัจจุบัน · `<DIR>` = โฟลเดอร์ · ควรเห็นแค่ `lab18` จากบท 18 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) วันที่และเวลาจะต่างไป
   ```text
    Directory of D:\hermes-learn\hermes-docker
   
   12/08/26  10:05 AM    <DIR>          .
   12/08/26  10:05 AM    <DIR>          ..
   12/08/26  10:05 AM    <DIR>          lab18
                  0 File(s)              0 bytes
   ```
6. **ถ้า error:** เห็น `compose.yaml` หรือ `.env` อยู่แล้ว = **หยุด** ดูเนื้อไฟล์ด้วย `type compose.yaml` แล้วบอก Claude ก่อนวางทับ · ไม่เห็น `lab18` = ไม่เป็นไร (อาจลบไปแล้ว) ทำต่อได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (อ่านรายการไฟล์): Windows อ่านรายการในโฟลเดอร์ ยังไม่เกี่ยวกับ Docker

#### ขั้นที่ 3: เช็กชื่อ container ที่มีคำว่า hermes อยู่แล้ว 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่าชื่อ project `hermes-learn` จะไม่ชนกับ container `hermes` เดิมในเครื่อง (ที่บท 11 เจอ)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker ps -a --filter name=hermes
   ```
4. **อธิบาย:** `ps -a` = แสดง container ทุกตัวรวมตัวที่หยุด · `--filter name=hermes` = เฉพาะตัวที่ชื่อ**มีคำว่า** `hermes` · ถ้าใช้ `container_name: hermes` แบบ upstream (`docker-compose.windows.yml:15`) Docker จะตอบ `Conflict` เพราะชื่อซ้ำ บทนี้จึงไม่ตั้ง `container_name` ให้ compose ตั้งเองเป็น `hermes-learn-hermes-1` · **ห้ามลบ container เดิม** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เครื่องคุณน่าจะเห็นแถว `hermes` ที่ STATUS เป็น `Exited` (cloud ไม่มี container นี้ จึงไม่มีผลจริงให้เทียบ) · 📋 แปะแถวที่เห็น
   ```text
   CONTAINER ID   IMAGE                       COMMAND                  CREATED       STATUS                   PORTS   NAMES
   xxxxxxxxxxxx   nousresearch/hermes-agent   "/opt/hermes/docker/…"   x weeks ago   Exited (0) x weeks ago           hermes
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `error during connect` / `dockerDesktopLinuxEngine` = Docker Desktop ยังไม่เปิด รอ Engine running · เห็น `hermes-learn-hermes-1` อยู่แล้ว = เคยลองมาก่อน แปะกลับมาก่อนทำต่อ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง ps): `docker ps` เป็นคำสั่งของ Docker CLI ตรง ๆ ไม่ได้อ่าน compose.yaml
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ขอรายการ container): CLI ถาม Engine ใน WSL2 ผ่านท่อ `dockerDesktopLinuxEngine` ให้กรองเฉพาะชื่อที่มี `hermes`
   - ③ **Docker Engine (WSL2) → CMD (cmd.exe)** (ตอบรายการ): ชื่อ container ต้องไม่ซ้ำกันทั้งเครื่อง ชื่อที่ compose ตั้งให้ = `<project>-<service>-<เลข>`

#### ขั้นที่ 4: สร้าง compose.yaml (v1) ด้วย VS Code

1. **ทำไปเพื่ออะไร:** เขียน compose ของ Hermes ตัวจริงเวอร์ชันเล็กที่สุด: image ที่ล็อก digest + คำสั่ง gateway + bind mount `hermes-data`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code compose.yaml
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\compose.yaml` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```yaml
   # compose.yaml ของ Hermes ตัวจริง (บท 20)
   # อยู่ที่ D:\hermes-learn\hermes-docker\compose.yaml
   name: hermes-learn

   services:
     hermes:
       image: nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b
       command: ["gateway", "run"]
       volumes:
         - D:\hermes-learn\hermes-data:/opt/data
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# ...` | คอมเมนต์ บอกว่าไฟล์นี้คืออะไรและอยู่ที่ไหน | ไม่มี |
   | 3 | `name: hermes-learn` | ชื่อ project ของ compose ทุกอย่างที่สร้างขึ้นต้นด้วยชื่อนี้: container `hermes-learn-hermes-1`, network `hermes-learn_default` · **ไม่ใช้ชื่อ `hermes`** เพราะเครื่องคุณมี container ชื่อ `hermes` อยู่แล้ว (กล่อง 3) | upstream ตั้ง `container_name: hermes` (`docker-compose.windows.yml:15`) เราไม่ตั้ง จึงไม่ชน |
   | 5-6 | `services: / hermes:` | service เดียวชื่อ `hermes` ใช้ในคำสั่ง `run hermes`, `exec hermes`, `logs hermes` | upstream ใช้ชื่อ `gateway` (`docker-compose.windows.yml:13`) เราใช้ `hermes` ให้ตรงกับบท 15 (`docker compose exec hermes hermes ...`) |
   | 7 | `image: nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8...` | image ทางการ **ล็อกด้วย digest** (ลายนิ้วมือของ image) ได้ของเดียวกับที่บทเรียนทดสอบเป๊ะ ไม่ว่า tag จะถูกย้ายไปไหน | commit `a6d60eda` ใน README · docs `docker.md:22` แนะนำ digest สำหรับปักหมุด · upstream ใช้ `:latest` (`docker-compose.windows.yml:14`) ซึ่งเลื่อนเองได้ |
   | 8 | `command: ["gateway", "run"]` | argument ที่ส่งต่อท้าย ENTRYPOINT · เหมือน upstream | `main-wrapper.sh:97` แปลงเป็น `hermes gateway run` แล้ว `hermes_cli/gateway.py:4814` `_maybe_redirect_run_to_s6_supervision()` ส่ง gateway ไปให้ s6 เฝ้า ตัวหลักเหลือแค่ `sleep infinity` (`:4858`) · ได้เห็นจริงในบท 21 |
   | 9-10 | `volumes: / - D:\hermes-learn\hermes-data:/opt/data` | bind mount: ซ้าย = โฟลเดอร์บน Windows, ขวา = path ใน container คั่นด้วย `:` ตัวสุดท้าย (compose รู้ว่า `D:` คือไดรฟ์ ไม่ใช่ตัวคั่น) | `/opt/data` = `HERMES_HOME` (`Dockerfile:503`, `VOLUME` `:557`) ทุก state ของ Hermes อยู่ที่นี่ |

4. **อธิบาย:** `code <ชื่อไฟล์>` = เปิดไฟล์ใน VS Code ไฟล์ยังไม่มีจึงได้แท็บว่าง · **วางเนื้อไฟล์ด้านล่างทั้งหมด** (ปุ่ม copy ทั้งไฟล์) แล้ว **Ctrl+S** · YAML เยื้องด้วยช่องว่าง 2 ช่องต่อชั้น ห้าม Tab · ตารางใต้ไฟล์อธิบายทีละบรรทัด · ยังไม่ใช้ `.env` (v2 จะย้ายค่าออก) · เปลี่ยนอะไร: มีไฟล์ `D:\hermes-learn\hermes-docker\compose.yaml`
5. **ผลที่ควรเห็น:** หลัง Ctrl+S จุดกลมบนแท็บหายไป · กล่องถัดไปตรวจว่าวางถูก
6. **ถ้า error:** `'code' is not recognized` = เปิดหน้าต่าง CMD ใหม่ หรือย้อนบท 03 · เผลอบันทึกเป็น `compose.yaml.txt` = `ren compose.yaml.txt compose.yaml` · undo: `del compose.yaml`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-docker\compose.yaml
   - ① **CMD (cmd.exe) → VS Code** (เปิด VS Code): CMD เรียก `code` (บท 03) พร้อมชื่อไฟล์
   - ② **VS Code → hermes-docker\compose.yaml** (วางโค้ดแล้ว Ctrl+S): VS Code เขียนไฟล์ UTF-8 ลง D: ยังไม่มี Docker เกี่ยว

#### ขั้นที่ 5: ตรวจ v1 ด้วย docker compose config

1. **ทำไปเพื่ออะไร:** ให้ compose อ่านไฟล์แล้วพิมพ์ฉบับที่มันเข้าใจ ถ้าวางผิดจะ error ตรงนี้ก่อนสร้างอะไรจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose config
   ```
4. **อธิบาย:** `config` = ตรวจ + พิมพ์ฉบับเต็ม (เรียงหัวข้อใหม่, เติม network `default`) **ไม่สร้างอะไรเลย** · สังเกตบรรทัด volume: compose แปลง `D:\...:/opt/data` แบบสั้นเป็น `type: bind` + `source` + `target` = รู้ว่าเป็น bind mount เพราะขึ้นต้นด้วยไดรฟ์ (บท 13) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud ต้องมี `name: hermes-learn`, `type: bind`, `source: D:\hermes-learn\hermes-data`, `target: /opt/data`
   ```text
   name: hermes-learn
   services:
     hermes:
       command:
         - gateway
         - run
       image: nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b
       networks:
         default: null
       volumes:
         - type: bind
           source: D:\hermes-learn\hermes-data
           target: /opt/data
           bind: {}
   networks:
     default:
       name: hermes-learn_default
   ```
6. **ถ้า error:** `yaml: line N: ...` = เยื้องผิดที่บรรทัด N เทียบกับกล่อง 4 · `no configuration file provided: not found` = อยู่ผิดโฟลเดอร์ หรือชื่อไฟล์ผิด (`dir` ดู) · `services.hermes additional properties 'xxx' not allowed` = พิมพ์ชื่อหัวข้อผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (เรียก docker compose): `docker.exe` ส่งงานให้ plugin `compose`
   - ② **docker compose (CLI) → hermes-docker\compose.yaml** (อ่าน compose.yaml): หาไฟล์ `compose.yaml` ในโฟลเดอร์ปัจจุบัน แล้วแปลง YAML เป็นโครงข้อมูล
   - ③ **docker compose (CLI) → CMD (cmd.exe)** (พิมพ์ฉบับเต็ม): **ไม่คุยกับ Docker Engine** ไม่สร้างอะไร แค่ตรวจและพิมพ์

#### ขั้นที่ 6: สร้าง .env ของ compose

1. **ทำไปเพื่ออะไร:** ย้ายค่าที่ยาวและอาจเปลี่ยน (image, path ข้อมูล) ออกจาก compose.yaml ไปไว้ในไฟล์ค่าแยก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code .env
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\.env` (ใหม่) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```ini
   # .env ของ compose (บท 20): ค่าที่ compose เอาไปแทน ${...} ใน compose.yaml
   # ห้ามใส่ API key ที่นี่ (API key ของ Hermes อยู่ใน D:\hermes-learn\hermes-data\.env บท 22)
   HERMES_IMAGE=nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b
   HERMES_DATA=D:\hermes-learn\hermes-data
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# ...` | คอมเมนต์ (บรรทัดที่ขึ้นต้นด้วย `#` compose ข้าม) | เตือนว่า API key อยู่อีกไฟล์ (บท 22) |
   | 3 | `HERMES_IMAGE=nousresearch/...@sha256:...` | `ชื่อ=ค่า` ไม่มีช่องว่างรอบ `=` ไม่ต้องใส่เครื่องหมายคำพูด | compose เอาไปแทน `${HERMES_IMAGE...}` · Hermes ใน container **ไม่เห็น**ตัวแปรนี้ (ไม่ได้อยู่ใน `environment:`) |
   | 4 | `HERMES_DATA=D:\hermes-learn\hermes-data` | path บน Windows ใช้ `\` ได้ตรง ๆ (ค่าที่ไม่ใส่เครื่องหมายคำพูด compose ไม่แปลง `\`) ถ้า path มีช่องว่างให้ครอบด้วย `"..."` | อยากย้ายข้อมูลไปที่อื่นแก้บรรทัดเดียว ไม่ต้องแตะ compose.yaml |

4. **อธิบาย:** ไฟล์ชื่อ `.env` (ขึ้นต้นด้วยจุด ไม่มีนามสกุล) ข้าง `compose.yaml` compose อ่านเองอัตโนมัติ (บท 12) · **ไฟล์นี้ไม่มี API key** มีแค่ค่าที่ไม่ลับ · Hermes มี `.env` ของตัวเองอีกไฟล์ที่ `hermes-data\.env` (บท 22) สองไฟล์นี้ไม่เกี่ยวกัน · วางเนื้อด้านล่างแล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `D:\hermes-learn\hermes-docker\.env`
5. **ผลที่ควรเห็น:** แท็บ `.env` ใน VS Code · ไฟล์ขึ้นต้นด้วยจุด `dir` ก็เห็นตามปกติ
6. **ถ้า error:** VS Code บันทึกเป็น `.env.txt` = `ren .env.txt .env` · undo: `del .env`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-docker\.env
   - ① **CMD (cmd.exe) → VS Code** (เปิด VS Code): CMD เรียก `code` (บท 03) พร้อมชื่อไฟล์
   - ② **VS Code → hermes-docker\.env** (วางโค้ดแล้ว Ctrl+S): VS Code เขียนไฟล์ UTF-8 ลง D: ยังไม่มี Docker เกี่ยว

#### ขั้นที่ 7: แก้ compose.yaml เป็น v2 ให้ใช้ค่าจาก .env

1. **ทำไปเพื่ออะไร:** ให้ compose.yaml อ้างชื่อตัวแปรแทนค่าจริง และฟ้องทันทีถ้าไม่มีค่า
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code compose.yaml
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\compose.yaml` (v2) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```yaml
   # compose.yaml ของ Hermes ตัวจริง (บท 20)
   # อยู่ที่ D:\hermes-learn\hermes-docker\compose.yaml
   name: hermes-learn

   services:
     hermes:
       image: ${HERMES_IMAGE:?set HERMES_IMAGE in .env}
       command: ["gateway", "run"]
       volumes:
         - ${HERMES_DATA:?set HERMES_DATA in .env}:/opt/data
   ```

   **ส่วนที่เปลี่ยน:**
   ```diff
   -     image: nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b
   +     image: ${HERMES_IMAGE:?set HERMES_IMAGE in .env}
         command: ["gateway", "run"]
         volumes:
   -       - D:\hermes-learn\hermes-data:/opt/data
   +       - ${HERMES_DATA:?set HERMES_DATA in .env}:/opt/data
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** บรรทัด `image:` และบรรทัด volume เปลี่ยนจากค่าจริงเป็น `${HERMES_IMAGE:?...}` / `${HERMES_DATA:?...}` (สีแดง = บรรทัดเดิมที่ถูกแทน) ผลที่ compose เข้าใจ**เท่าเดิมทุกตัวอักษร** (กล่อง 8) แต่ตอนนี้แก้ path หรืออัปเดต image ได้ที่ `.env` บรรทัดเดียว

4. **อธิบาย:** เปิดไฟล์เดิม **ลบเนื้อเก่าทั้งหมด (Ctrl+A) แล้ววางโค้ดตัวเต็มด้านล่าง** แล้ว Ctrl+S · `${ชื่อ}` = ให้ compose เติมค่าจากตัวแปร · `:?ข้อความ` = ถ้าไม่มีค่าหรือค่าว่าง ให้หยุดพร้อมข้อความนี้ (ต่างจาก `:-ค่าเริ่มต้น` ที่ใช้ค่าสำรองแทน บท 12) · ข้อความเป็นภาษาอังกฤษเพราะ CMD แสดงภาษาไทยเพี้ยนได้ · เปลี่ยนอะไร: `compose.yaml` (2 บรรทัด)
5. **ผลที่ควรเห็น:** กล่องถัดไปตรวจ
6. **ถ้า error:** undo: วาง v1 จากกล่อง 4 กลับ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-docker\compose.yaml
   - ① **CMD (cmd.exe) → VS Code** (เปิด VS Code): CMD เรียก `code` (บท 03) พร้อมชื่อไฟล์
   - ② **VS Code → hermes-docker\compose.yaml** (วางโค้ดแล้ว Ctrl+S): VS Code เขียนไฟล์ UTF-8 ลง D: ยังไม่มี Docker เกี่ยว

#### ขั้นที่ 8: ตรวจ v2: ค่าจาก .env ถูกเติมครบ 📋

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่า compose อ่าน `.env` แล้วได้ผลเหมือน v1 เป๊ะ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose config
   ```
4. **อธิบาย:** ผลต้อง**เหมือนกล่อง 5 ทุกบรรทัด** ถ้าเหมือน = แทนค่าถูก · ข้อควรรู้: `config` พิมพ์ค่าที่แทนแล้วออกจอ ถ้าวันหนึ่งใส่ความลับใน `.env` ของ compose มันจะโผล่ตรงนี้และใน `docker inspect` ด้วย นี่คือเหตุผลที่ API key ไปอยู่ใน `hermes-data\.env` แทน (บท 12, 22) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (เหมือนกล่อง 5) · 📋 แปะบรรทัด `image:` และ `source:`
   ```text
   name: hermes-learn
   services:
     hermes:
       command:
         - gateway
         - run
       image: nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b
       networks:
         default: null
       volumes:
         - type: bind
           source: D:\hermes-learn\hermes-data
           target: /opt/data
           bind: {}
   networks:
     default:
       name: hermes-learn_default
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `required variable HERMES_IMAGE is missing a value` = ไม่มี `.env` หรือชื่อตัวแปรใน `.env` สะกดต่างจาก compose.yaml · `source:` เป็น path แปลก ๆ = ใน `.env` มีช่องว่างหรือเครื่องหมายคำพูดเกิน · มีบรรทัด `WARN[0000] The "xxx" variable is not set` = มี `${xxx}` ที่ไม่มี `:?` และไม่มีค่า เทียบไฟล์กับกล่อง 7
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.yaml → hermes-docker\.env
   - ① **CMD (cmd.exe) → docker compose (CLI)** (เรียก docker compose): `docker.exe` ส่งงานให้ plugin `compose`
   - ② **docker compose (CLI) → hermes-docker\compose.yaml** (อ่าน compose.yaml): หาไฟล์ `compose.yaml` ในโฟลเดอร์ปัจจุบัน แล้วแปลง YAML เป็นโครงข้อมูล
   - ③ **docker compose (CLI) → hermes-docker\.env** (อ่าน .env แล้วแทนค่า ${...}): compose เปิด .env อ่านทีละบรรทัด แล้วเติมค่าลงในช่อง ${...} ของ compose.yaml ก่อนทำอย่างอื่น ถ้าในหน้าต่าง CMD มีตัวแปรชื่อเดียวกันตั้งไว้ด้วย set ค่าใน CMD ชนะ · *เปรียบเทียบ:* เหมือนแบบฟอร์มที่เว้นช่องไว้ แล้วมีใบกรอกค่าแนบมา ผู้จัดการเอาค่าจากใบกรอกไปเติมก่อนอ่านทั้งใบ
   - ④ **docker compose (CLI) → CMD (cmd.exe)** (พิมพ์ฉบับเต็ม): **ไม่คุยกับ Docker Engine** ไม่สร้างอะไร แค่ตรวจและพิมพ์

#### ขั้นที่ 9: ลองซ่อน .env ชั่วคราว

1. **ทำไปเพื่ออะไร:** ดูว่าถ้าลืม `.env` (เช่น copy โฟลเดอร์ไปเครื่องอื่น) compose จะฟ้องยังไง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   ren .env env.bak
   ```
4. **อธิบาย:** `ren` = rename เปลี่ยนชื่อไฟล์ · compose หาเฉพาะชื่อ `.env` เป๊ะ ๆ ชื่ออื่นมันไม่อ่าน · เปลี่ยนอะไร: ชื่อไฟล์ (เนื้อไฟล์ไม่เปลี่ยน กล่อง 11 เปลี่ยนกลับ)
5. **ผลที่ควรเห็น:** ไม่มี output · `dir` จะเห็น `env.bak` แทน `.env`
6. **ถ้า error:** `A duplicate file name exists` = มี `env.bak` อยู่แล้ว ลบด้วย `del env.bak` ก่อน (ดูให้แน่ใจว่าไม่ใช่ไฟล์เดียวที่มีค่า)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-docker\.env
   - ① **CMD (cmd.exe) → hermes-docker\.env** (เปลี่ยนชื่อไฟล์): Windows เปลี่ยนชื่ออย่างเดียว ยังไม่เกี่ยวกับ Docker

#### ขั้นที่ 10: ตรวจอีกรอบตอนไม่มี .env (ตั้งใจให้ error) 📋

1. **ทำไปเพื่ออะไร:** เห็นข้อความของ `${...:?...}` ทำงานจริง ก่อนจะเจอตอนใช้งาน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose config
   ```
4. **อธิบาย:** ไม่มี `.env` = ไม่มีค่า → compose หยุดทันทีพร้อมข้อความที่เราเขียนไว้ และบอกตำแหน่งในไฟล์ (`services.hermes.image`) · ถ้าใช้ `${HERMES_DATA}` เฉย ๆ (ไม่มี `:?`) compose แค่เตือนแล้วใช้ค่าว่าง ได้ volume ผิดแบบเงียบ ๆ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · exit code 1 · 📋 แปะ 2 บรรทัดนี้
   ```text
   error while interpolating services.hermes.image: required variable HERMES_IMAGE is missing a value: set HERMES_IMAGE in .env
   error while interpolating services.hermes.volumes.[]: required variable HERMES_DATA is missing a value: set HERMES_DATA in .env
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่ error และพิมพ์ config ออกมา = ใน CMD นี้เคย `set HERMES_IMAGE=...` ไว้ ค่าจาก CMD ใช้แทน `.env` ได้ (บท 12) เปิดหน้าต่าง CMD ใหม่แล้วลอง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.yaml → hermes-docker\.env
   - ① **CMD (cmd.exe) → docker compose (CLI)** (เรียก config): หลังเปลี่ยนชื่อ `.env` เป็น `env.bak` แล้ว
   - ② **docker compose (CLI) → hermes-docker\compose.yaml** (อ่าน compose.yaml เจอ ${...:?...}): compose หาค่าจาก 2 ที่ตามลำดับ: ตัวแปรของหน้าต่าง CMD ก่อน แล้วค่อย `.env`
   - ③ **docker compose (CLI) → hermes-docker\.env** (หา .env ไม่เจอ): ไฟล์ถูกเปลี่ยนชื่อเป็น `env.bak` compose ไม่รู้จัก
   - ④ **docker compose (CLI) → CMD (cmd.exe)** (หยุดพร้อมข้อความของเรา): ตัวแปรที่ใส่ :? ไว้ ถ้าหาค่าไม่ได้ compose จะหยุดทั้งหมดและพิมพ์ข้อความที่เราเขียนไว้ แทนที่จะทำต่อด้วยค่าว่าง · *เปรียบเทียบ:* เหมือนแบบฟอร์มที่ช่องบังคับกรอกเว้นว่าง เจ้าหน้าที่ไม่รับเรื่องและบอกว่าช่องไหนขาด

#### ขั้นที่ 11: คืนชื่อ .env

1. **ทำไปเพื่ออะไร:** กลับสู่สภาพปกติ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   ren env.bak .env
   ```
4. **อธิบาย:** เปลี่ยนชื่อกลับ · ถ้าอยากเช็ก รัน `docker compose config` ต้องได้ผลเหมือนกล่อง 8 · เปลี่ยนอะไร: ชื่อไฟล์
5. **ผลที่ควรเห็น:** ไม่มี output · `dir` เห็น `.env` อีกครั้ง
6. **ถ้า error:** `The system cannot find the file specified.` = ไม่ได้ทำกล่อง 9 หรือพิมพ์ชื่อผิด ใช้ `dir` ดู
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-docker\.env
   - ① **CMD (cmd.exe) → hermes-docker\.env** (เปลี่ยนชื่อกลับ): compose จะเห็น `.env` อีกครั้ง

#### ขั้นที่ 12: แก้ compose.yaml เป็น v3 (ตัวจริงที่จะใช้ต่อ)

1. **ทำไปเพื่ออะไร:** เพิ่มสิ่งที่ compose ใช้งานจริงควรมี: เริ่มเองเมื่อล่ม, เขตเวลา, จำกัดขนาด log
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code compose.yaml
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\compose.yaml` (v3) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```yaml
   # compose.yaml ของ Hermes ตัวจริง (บท 20)
   # อยู่ที่ D:\hermes-learn\hermes-docker\compose.yaml
   name: hermes-learn

   services:
     hermes:
       image: ${HERMES_IMAGE:?set HERMES_IMAGE in .env}
       command: ["gateway", "run"]
       restart: unless-stopped
       volumes:
         - ${HERMES_DATA:?set HERMES_DATA in .env}:/opt/data
       environment:
         HERMES_TIMEZONE: Asia/Bangkok
       logging:
         driver: json-file
         options:
           max-size: "10m"
           max-file: "3"
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 9 | `restart: unless-stopped` | ถ้า container ล่มหรือ Docker Desktop เปิดใหม่ ให้เริ่มเองอีก ยกเว้นคุณสั่งหยุดเอง (`docker compose stop`) | เหมือน upstream (`docker-compose.windows.yml:16`) · ข้างใน s6 เฝ้า gateway ซ้ำอีกชั้น (บท 18) |
   | 10-11 | `volumes: / - ${HERMES_DATA:?...}:/opt/data` | เหมือน v2 · **ข้อควรระวัง**: ถ้าค่าใน `HERMES_DATA` ชี้ไปโฟลเดอร์ที่ไม่มี Docker Desktop จะ**สร้างโฟลเดอร์ว่างให้เงียบ ๆ** (ผลจริงบน Windows กล่อง 22-24) จึงต้องดู `source:` ใน `docker compose config` ทุกครั้งก่อนบูต | compose spec มี `bind.create_host_path: false` ไว้กันเรื่องนี้ ใช้ได้ใน cloud (Compose v5.7.1) แต่ **Compose v2.40.3-desktop.1 บน Windows ไม่สนค่านี้** (ผลจริง: `config` เหลือแค่ `bind: {}` และโฟลเดอร์ถูกสร้าง) บทนี้จึงไม่ใช้ |
   | 12-13 | `environment: / HERMES_TIMEZONE: Asia/Bangkok` | ตัวแปรที่**ส่งเข้าไปใน container** (ต่างจาก `.env` ของ compose ที่ใช้แค่แทนค่า) · ไม่ลับ จึงเขียนในไฟล์ได้ | `hermes_time.py:95` อ่าน `HERMES_TIMEZONE` ก่อน `timezone` ใน config.yaml · gateway เขียนทับด้วยค่าใน config.yaml ถ้ามี (`gateway/run.py:1938-1939`) |
   | 14-18 | `logging: json-file / max-size 10m / max-file 3` | จำกัด log ของ container (`docker compose logs`) ไว้ไม่เกิน 3 ไฟล์ × 10 MB ไม่ให้กินดิสก์ของ Docker (บท 16) | log ของ gateway ตัวจริงยังอยู่ใน `hermes-data\logs\` แยกต่างหาก (บท 24) |

   **ส่วนที่เปลี่ยน:**
   ```diff
         command: ["gateway", "run"]
   +     restart: unless-stopped
         volumes:
           - ${HERMES_DATA:?set HERMES_DATA in .env}:/opt/data
   +     environment:
   +       HERMES_TIMEZONE: Asia/Bangkok
   +     logging:
   +       driver: json-file
   +       options:
   +         max-size: "10m"
   +         max-file: "3"
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** เพิ่ม `restart`, `environment`, `logging` · `image`, `command` และ volume เหมือน v2 · ทดสอบใน cloud แล้วว่าไฟล์ชุดนี้บูต Hermes ได้จริง (container `Up`, `HERMES_TIMEZONE=Asia/Bangkok`, LogConfig `max-size 10m / max-file 3`) แต่บทนี้ยังไม่บูต รอบท 21

4. **อธิบาย:** Ctrl+A แล้ววางโค้ดตัวเต็มด้านล่าง แล้ว Ctrl+S · ตารางใต้ไฟล์อธิบายเฉพาะบรรทัดใหม่ (บรรทัดที่เหลือเหมือน v2) · **ไม่มี `ports:`** เพราะยังไม่มีอะไรให้ Windows ต่อเข้าไป: API server ของ gateway ฟังแค่ `127.0.0.1` ใน container (บท 14) และ dashboard ต้องมี auth ก่อน จะเพิ่มในบท 25 · **ไม่ mount docker socket** (บท 44) · เปลี่ยนอะไร: `compose.yaml`
5. **ผลที่ควรเห็น:** กล่องถัดไปตรวจ
6. **ถ้า error:** undo: วาง v2 จากกล่อง 7 กลับ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-docker\compose.yaml
   - ① **CMD (cmd.exe) → VS Code** (เปิด VS Code): CMD เรียก `code` (บท 03) พร้อมชื่อไฟล์
   - ② **VS Code → hermes-docker\compose.yaml** (วางโค้ดแล้ว Ctrl+S): VS Code เขียนไฟล์ UTF-8 ลง D: ยังไม่มี Docker เกี่ยว

#### ขั้นที่ 13: ตรวจ v3

1. **ทำไปเพื่ออะไร:** ยืนยันว่า compose เข้าใจหัวข้อใหม่ทั้งหมด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose config
   ```
4. **อธิบาย:** มองหา `restart: unless-stopped`, `HERMES_TIMEZONE: Asia/Bangkok`, `max-size: 10m` และ `source: D:\hermes-learn\hermes-data` · compose เรียงหัวข้อใหม่เอง ลำดับจึงไม่ตรงกับไฟล์ ไม่เป็นไร · **บรรทัด `source:` คือสิ่งที่ต้องดูทุกครั้งก่อนบูต** เพราะถ้าชี้ผิด Docker Desktop จะสร้างโฟลเดอร์ใหม่ให้เงียบ ๆ (กล่อง 22-24) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน (Windows, Compose v2.40.3-desktop.1)
   ```text
   name: hermes-learn
   services:
     hermes:
       command:
         - gateway
         - run
       environment:
         HERMES_TIMEZONE: Asia/Bangkok
       image: nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b
       logging:
         driver: json-file
         options:
           max-file: "3"
           max-size: 10m
       networks:
         default: null
       restart: unless-stopped
       volumes:
         - type: bind
           source: D:\hermes-learn\hermes-data
           target: /opt/data
           bind: {}
   networks:
     default:
       name: hermes-learn_default
   ```
6. **ถ้า error:** `yaml: line N: did not find expected key` = เยื้องผิด เทียบกับกล่อง 12
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.yaml → hermes-docker\.env
   - ① **CMD (cmd.exe) → docker compose (CLI)** (เรียก docker compose): `docker.exe` ส่งงานให้ plugin `compose`
   - ② **docker compose (CLI) → hermes-docker\compose.yaml** (อ่าน compose.yaml): หาไฟล์ `compose.yaml` ในโฟลเดอร์ปัจจุบัน แล้วแปลง YAML เป็นโครงข้อมูล
   - ③ **docker compose (CLI) → hermes-docker\.env** (อ่าน .env แล้วแทนค่า ${...}): compose เปิด .env อ่านทีละบรรทัด แล้วเติมค่าลงในช่อง ${...} ของ compose.yaml ก่อนทำอย่างอื่น ถ้าในหน้าต่าง CMD มีตัวแปรชื่อเดียวกันตั้งไว้ด้วย set ค่าใน CMD ชนะ · *เปรียบเทียบ:* เหมือนแบบฟอร์มที่เว้นช่องไว้ แล้วมีใบกรอกค่าแนบมา ผู้จัดการเอาค่าจากใบกรอกไปเติมก่อนอ่านทั้งใบ
   - ④ **docker compose (CLI) → CMD (cmd.exe)** (พิมพ์ฉบับเต็ม): **ไม่คุยกับ Docker Engine** ไม่สร้างอะไร แค่ตรวจและพิมพ์

#### ขั้นที่ 14: สร้าง .gitignore กัน .env

1. **ทำไปเพื่ออะไร:** ถ้าวันหลังเก็บโฟลเดอร์นี้เป็น Git repo (เช่น สำรอง compose ขึ้น GitHub) `.env` จะไม่ติดไปด้วย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code .gitignore
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\.gitignore` (ใหม่) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```text
   # กันไฟล์ลับไม่ให้ขึ้น Git ถ้าวันหลังเก็บโฟลเดอร์นี้เป็น repo
   # .env ของโฟลเดอร์นี้ไม่มี API key แต่ตั้งนิสัยไว้ก่อน
   .env
   *.bak
   env.bak
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# ...` | คอมเมนต์ | ไม่มี |
   | 3 | `.env` | Git จะไม่สนไฟล์ชื่อ `.env` ในโฟลเดอร์นี้ | repo บทเรียนก็กัน `.env` และ `hermes-data/` แบบเดียวกัน (`.gitignore` ของ repo) |
   | 4-5 | `*.bak / env.bak` | ไฟล์สำรองที่กล่อง 9 สร้างชั่วคราว | ไม่มี |

4. **อธิบาย:** `.gitignore` = รายชื่อไฟล์ที่ Git ต้องไม่สนใจ (บท 00) · ตอนนี้โฟลเดอร์นี้ยังไม่ใช่ repo ไฟล์นี้จึงยังไม่ทำอะไร เป็นการตั้งนิสัย · `hermes-data` อยู่นอกโฟลเดอร์นี้จึงไม่ต้องใส่ · วางแล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `.gitignore`
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** undo: `del .gitignore`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-docker\.gitignore
   - ① **CMD (cmd.exe) → VS Code** (เปิด VS Code): CMD เรียก `code` (บท 03) พร้อมชื่อไฟล์
   - ② **VS Code → hermes-docker\.gitignore** (วางโค้ดแล้ว Ctrl+S): VS Code เขียนไฟล์ UTF-8 ลง D: ยังไม่มี Docker เกี่ยว

#### ขั้นที่ 15: ดาวน์โหลด image ที่ล็อก digest 📋

1. **ทำไปเพื่ออะไร:** ได้ image v0.23.6 ตัวเดียวกับที่บทเรียนทดสอบไว้ในเครื่อง (ของเดิมในเครื่องคุณเป็น `latest` คนละตัว บท 10)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose pull
   ```
4. **อธิบาย:** `pull` = ดาวน์โหลด image ของทุก service ตาม `image:` · **ขนาดดาวน์โหลดราว 1.16 GB, กินดิสก์ราว 4.67 GB** (บท 16) ใช้เวลาตามเน็ต layer ที่ซ้ำกับ `latest` เดิมไม่ต้องโหลดซ้ำ · digest ทำให้ Docker Hub ส่ง**ของชิ้นนี้เท่านั้น** ถ้าใครย้าย tag `v0.23.6` ไปที่อื่น เราก็ยังได้ของเดิม · ดิสก์ของ Docker อยู่ที่ `D:\hermes-learn\docker-disk` (บท 07) ไม่กิน C: · เปลี่ยนอะไร: มี image ใหม่ในเครื่อง
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัดแถบความคืบหน้าของแต่ละ layer) บรรทัดสุดท้ายต้องเป็น `Pulled` · 📋 แปะบรรทัดสุดท้าย
   ```text
    Image nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b Pulling
    ...
    Image nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b Pulled
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `manifest unknown` หรือ `not found` = พิมพ์ digest ใน `.env` ผิด เทียบทีละตัวอักษรกับกล่อง 6 · `toomanyrequests` = Docker Hub จำกัดจำนวนครั้ง รอแล้วลองใหม่ (หรือ login Docker Desktop) · `no space left on device` = ดิสก์ D: ไม่พอ ดู `docker system df` (บท 16) ห้ามใช้ prune แบบเหวี่ยงแห · เน็ตหลุดกลางทาง = รันใหม่ ต่อจาก layer ที่โหลดแล้ว · undo: `docker rmi nousresearch/hermes-agent@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\.env → Docker Engine (WSL2) → Docker Hub (registry) → image store ในเครื่อง
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง pull): compose ดึง image ของทุก service ที่มี `image:`
   - ② **docker compose (CLI) → hermes-docker\.env** (ได้ชื่อ image จาก .env): ชื่อเต็มมี 2 ส่วน: tag `v0.23.6` (ชื่อเรียก) และ digest `@sha256:...` (ลายนิ้วมือ)
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (สั่ง Engine ดาวน์โหลด): เมื่อมี digest Engine ถามด้วย digest เท่านั้น tag มีไว้ให้คนอ่าน
   - ④ **Docker Engine (WSL2) → Docker Hub (registry)** (ขอ manifest ด้วย digest): Engine ส่งรหัส sha256 ไปถาม Docker Hub ว่าขอ image ที่มีลายนิ้วมือนี้ Docker Hub ส่งรายการชิ้นส่วน (layer) กลับมา แล้ว Engine โหลดเฉพาะชิ้นที่ยังไม่มีในเครื่อง · *เปรียบเทียบ:* เหมือนสั่งของด้วยรหัสสินค้า ไม่ใช่ชื่อสินค้า ต่อให้ร้านเปลี่ยนป้ายชื่อ ของที่ได้ก็ยังเป็นชิ้นเดิม
   - ⑤ **Docker Hub (registry) → image store ในเครื่อง** (เก็บ layer ลงเครื่อง): Engine ตรวจ sha256 ของทุก layer ก่อนเก็บ ถ้าไม่ตรง = ทิ้ง
   - ⑥ **image store ในเครื่อง → CMD (cmd.exe)** (รายงานผล): image พร้อมใช้ ยังไม่มี container ถูกสร้าง

#### ขั้นที่ 16: ดู digest ของ image ในเครื่อง 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่าในเครื่องมี image ที่ digest ตรงกับ README (`0baca7f8...`)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker images --digests nousresearch/hermes-agent
   ```
4. **อธิบาย:** `images` = รายการ image · `--digests` = เพิ่มคอลัมน์ DIGEST · ชื่อหลังสุด = กรองเฉพาะ repository นี้ · ดึงด้วย digest แล้ว TAG ขึ้น `<none>` เป็นเรื่องปกติ: image ถูกเก็บด้วยลายนิ้วมือ ไม่ได้ติดป้าย `v0.23.6` ในเครื่อง (compose ใช้ digest หาเจอเสมอ) · แถว `latest` เดิมของคุณจะอยู่ด้วย คนละ IMAGE ID · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน: แถว `<none>` คือตัวที่ล็อก digest แถว `latest`/`stable` คือ image เดิม (คนละ ID ใช้ร่วมกันบาง layer)
   ```text
   REPOSITORY                  TAG       DIGEST                                                                    IMAGE ID       CREATED       SIZE
   nousresearch/hermes-agent   <none>    sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b   0baca7f8fc79   6 days ago    4.67GB
   nousresearch/hermes-agent   latest    sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854   bc79a80fc9cb   10 days ago   4.66GB
   nousresearch/hermes-agent   stable    sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854   bc79a80fc9cb   10 days ago   4.66GB
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีแถว `0baca7f8...` = กล่อง 15 ยังไม่สำเร็จ · Docker Desktop บางเวอร์ชันแสดงหัวตารางอีกแบบ (บท 10) ให้ดูคอลัมน์ DIGEST/ID ที่ขึ้นต้น `0baca7f8`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → image store ในเครื่อง
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง images): `docker images` ไม่อ่าน compose.yaml
   - ② **docker compose (CLI) → image store ในเครื่อง** (อ่านรายการ image): Engine อ่านรายการจาก image store ใน WSL2
   - ③ **image store ในเครื่อง → CMD (cmd.exe)** (แสดง): IMAGE ID `0baca7f8fc79` = 12 ตัวแรกของ digest

#### ขั้นที่ 17: อ่าน install-stamp.json โดยไม่บูต Hermes 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า image ที่ compose ใช้สร้างจาก commit `a6d60eda` ตรงกับ submodule ที่บทเรียนอ้างอิง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose run --rm --entrypoint cat hermes /opt/hermes/install-stamp.json
   ```
4. **อธิบาย:** `run` = สร้าง container ชั่วคราวจาก service `hermes` · `--rm` = จบแล้วลบ · `--entrypoint cat` = ทับ ENTRYPOINT (`Dockerfile:591`) ให้เป็นโปรแกรม `cat` แทน = **ไม่บูต s6/stage2 ไม่มีอะไรถูกเขียนลง `hermes-data`** · `hermes` = ชื่อ service · `/opt/hermes/install-stamp.json` = argument ของ `cat` (ไฟล์ที่ Dockerfile เขียนตอน build บท 17) · เปลี่ยนอะไร: มี network `hermes-learn_default` (ลบในกล่อง 27)
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน · ดู `"commit": "a6d60eda..."` และ `"displayVersion": "0.23.6"` · บรรทัด `[+] Creating` ขึ้นเฉพาะครั้งแรกที่ยังไม่มี network
   ```text
   [+] Creating 1/1
    ✔ Network hermes-learn_default  Created
   {"schemaVersion": 2, "commit": "a6d60eda2aa6d0bf59189a79647ca8e35600a141", "commitDate": 1796185231, "branch": "main", "builtAt": "2026-12-02T04:26:29.064616+00:00", "dirty": false, "source": "ci", "distribution": "docker", "updateMechanism": "external", "baseVersion": "0.23.6", "displayVersion": "0.23.6", "distance": 0, "payload": "bootstrap", "tag": null, "pmRuntime": "/opt/hermes/pm-runtime"}
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `No such file or directory` = image ไม่ใช่ของทางการหรือเก่ามาก เช็ก `image:` ในกล่อง 13 และ `.env` · `bind source path does not exist` = ไม่มีโฟลเดอร์ `D:\hermes-learn\hermes-data` สร้างด้วย `mkdir D:\hermes-learn\hermes-data` (บท 02) · ถ้า Docker Desktop ถามสิทธิ์แชร์ไดรฟ์ D: = กดอนุญาต
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.yaml → Docker Engine (WSL2) → container ชั่วคราว (run --rm)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง run): `--entrypoint` ทับ ENTRYPOINT ของ image (`Dockerfile:591`) จึง**ไม่ผ่าน s6 และ stage2** ไม่มีอะไรถูกเขียนลง hermes-data
   - ② **docker compose (CLI) → hermes-docker\compose.yaml** (อ่าน compose.yaml + .env): ได้ image ที่ล็อก digest และ bind mount `hermes-data` ↔ `/opt/data`
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (ขอสร้าง container ชั่วคราว): สร้าง network `hermes-learn_default` (ถ้ายังไม่มี) แล้ว container `hermes-learn-hermes-run-xxxx`
   - ④ **Docker Engine (WSL2) → container ชั่วคราว (run --rm)** (รัน cat แทน entrypoint): PID 1 ของ container เป็น `cat` ตรง ๆ ไม่มี dispatch, `/init`, stage2 (เทียบบท 18)
   - ⑤ **container ชั่วคราว (run --rm) → CMD (cmd.exe)** (พิมพ์ผล แล้ว --rm ลบ container): โปรแกรมจบ = container จบ แล้วถูกลบ · network ยังอยู่จนกว่าจะ `down` (กล่อง 27)

#### ขั้นที่ 18: ดูชนิดระบบไฟล์ของ /opt/data 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า `hermes-data` ข้ามจาก Windows เข้า VM ผ่านระบบไฟล์ `9p` ซึ่ง Hermes ตรวจแล้วเลี่ยงโหมด WAL ของฐานข้อมูลเอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose run --rm --entrypoint grep hermes /opt/data /proc/self/mountinfo
   ```
4. **อธิบาย:** `--entrypoint grep` = โปรแกรมค้นข้อความ · `hermes` = ชื่อ service (ไม่ใช่คำที่ค้น) · `/opt/data` = คำที่ค้น · `/proc/self/mountinfo` = ตาราง mount ที่ Linux ทำให้ทุก process อ่านได้ · ข้อความหลัง ` - ` คือชนิดระบบไฟล์: บน Windows เป็น `9p` + `aname=drvfs` (ผลจริง ตรงกับบท 07) · Hermes อ่านไฟล์เดียวกันนี้ใน `_mountinfo_fstype()` (`sqlite_support.py:262`) ถ้าเป็น `9p` จะไม่เปิดโหมด WAL ให้ `state.db` (`:423-431`) เพราะ WAL พังเงียบบนระบบไฟล์ข้าม VM (docs `docker.md:387-394`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน: ` - 9p` + `aname=drvfs` (cloud ที่ไม่มี Windows ได้ `ext4`)
   ```text
   990 981 0:68 /hermes-learn/hermes-data /opt/data rw,noatime - 9p D:\134 rw,aname=drvfs;path=D:\;uid=0;gid=0;metadata;symlinkroot=/mnt/host/,cache=5,access=client,msize=65536,trans=fd,rfd=5,wfd=5
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มี output (exit 1) = grep ไม่เจอ `/opt/data` = ไม่ได้ mount (เช็กกล่อง 13) · เห็น `ext4` บน Windows = ไม่ใช่ bind จาก D: (อาจเป็น volume) เช็ก `source:` ในกล่อง 13
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.yaml → Docker Engine (WSL2) → container ชั่วคราว (run --rm)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง run): `--entrypoint` ทับ ENTRYPOINT ของ image (`Dockerfile:591`) จึง**ไม่ผ่าน s6 และ stage2** ไม่มีอะไรถูกเขียนลง hermes-data
   - ② **docker compose (CLI) → hermes-docker\compose.yaml** (อ่าน compose.yaml + .env): ได้ image ที่ล็อก digest และ bind mount `hermes-data` ↔ `/opt/data`
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (ขอสร้าง container ชั่วคราว): สร้าง network `hermes-learn_default` (ถ้ายังไม่มี) แล้ว container `hermes-learn-hermes-run-xxxx`
   - ④ **Docker Engine (WSL2) → container ชั่วคราว (run --rm)** (grep อ่านตาราง mount): ไฟล์บนไดรฟ์ D: ไม่ได้อยู่ใน VM จริง ๆ Docker Desktop ส่งต่อการอ่านเขียนข้ามจาก Windows เข้า VM ผ่านโปรโตคอลชื่อ 9p ทุกครั้งที่ container แตะไฟล์ ตารางนี้บอกว่า /opt/data มาทางนี้ · *เปรียบเทียบ:* เหมือนตู้ที่ตั้งอยู่ในบ้านคุณ แต่ครัวในอีกตึกหยิบของผ่านช่องส่งของ ทุกครั้งต้องส่งผ่านช่องนี้ จึงช้ากว่าและล็อกพร้อมกันหลายคนไม่ได้ Hermes รู้แล้วเลยเลือกวิธีบันทึกที่ปลอดภัยกว่า
   - ⑤ **container ชั่วคราว (run --rm) → CMD (cmd.exe)** (พิมพ์ผล แล้ว --rm ลบ container): โปรแกรมจบ = container จบ แล้วถูกลบ · network ยังอยู่จนกว่าจะ `down` (กล่อง 27)

#### ขั้นที่ 19: เขียนไฟล์จากฝั่ง Windows ลง hermes-data

1. **ทำไปเพื่ออะไร:** เตรียมพิสูจน์ว่า `D:\hermes-learn\hermes-data` กับ `/opt/data` คือที่เดียวกัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   echo hello from windows> D:\hermes-learn\hermes-data\from-windows.txt
   ```
4. **อธิบาย:** `echo ข้อความ` = พิมพ์ข้อความ · `>` = เขียนผลลงไฟล์แทนการพิมพ์ออกจอ (ไม่มีช่องว่างก่อน `>` เพื่อไม่ให้ช่องว่างติดไปในไฟล์) · path เต็มเพราะเราอยู่ที่ `hermes-docker` ไม่ใช่ `hermes-data` · เปลี่ยนอะไร: มีไฟล์ใหม่ 1 ไฟล์ใน `hermes-data` (ลบในกล่อง 21 ก่อนบูต Hermes จริง)
5. **ผลที่ควรเห็น:** ไม่มี output · เช็กด้วย `type D:\hermes-learn\hermes-data\from-windows.txt` ได้ `hello from windows`
6. **ถ้า error:** `The system cannot find the path specified.` = ไม่มีโฟลเดอร์ `hermes-data` (บท 02)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-data
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-data** (Windows เขียนไฟล์): ยังไม่มี Docker เกี่ยว เป็นไฟล์ธรรมดาบน NTFS

#### ขั้นที่ 20: มองไฟล์เดียวกันจากใน container 📋

1. **ทำไปเพื่ออะไร:** เห็นไฟล์ที่เพิ่งเขียนบน Windows โผล่ใน `/opt/data` ทันที โดยไม่ต้อง copy
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose run --rm --entrypoint ls hermes -la /opt/data
   ```
4. **อธิบาย:** `--entrypoint ls` = รายการไฟล์ · `-la` = แบบยาว + รวมไฟล์ที่ขึ้นต้นด้วยจุด · โฟลเดอร์ยังว่างนอกจากไฟล์ของเรา เพราะ Hermes **ยังไม่เคยบูต** (stage2 จะเติมไฟล์ตั้งต้นในบท 21) · เจ้าของไฟล์บน 9p ของ Windows ขึ้น `root` (uid 0) และสิทธิ์ `rwxrwxrwx` เพราะ Windows ไม่มีเจ้าของไฟล์แบบ Linux (บท 13, ผลจริง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน: ขนาด 20 byte เพราะ `echo` ใส่ CRLF ท้ายบรรทัด · สิทธิ์ขึ้น `rwxrwxrwx` และเจ้าของ `root` เพราะ 9p ของ Windows ไม่มีเจ้าของ/สิทธิ์แบบ Linux จริง
   ```text
   total 4
   drwxrwxrwx 1 root root 4096 Dec  8 04:44 .
   drwxr-xr-x 1 root root 4096 Oct 29 02:35 ..
   -rwxrwxrwx 1 root root   20 Dec  8 04:44 from-windows.txt
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่เห็น `from-windows.txt` = `source:` ชี้ผิดที่ เช็กกล่อง 13 และ `.env` · เห็นไฟล์อื่นเยอะ (`config.yaml`, `skills` ฯลฯ) = `hermes-data` เคยถูก Hermes ใช้แล้ว แปะกลับมาก่อนทำต่อ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.yaml → Docker Engine (WSL2) → container ชั่วคราว (run --rm)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง run): `--entrypoint` ทับ ENTRYPOINT ของ image (`Dockerfile:591`) จึง**ไม่ผ่าน s6 และ stage2** ไม่มีอะไรถูกเขียนลง hermes-data
   - ② **docker compose (CLI) → hermes-docker\compose.yaml** (อ่าน compose.yaml + .env): ได้ image ที่ล็อก digest และ bind mount `hermes-data` ↔ `/opt/data`
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (ขอสร้าง container ชั่วคราว): สร้าง network `hermes-learn_default` (ถ้ายังไม่มี) แล้ว container `hermes-learn-hermes-run-xxxx`
   - ④ **Docker Engine (WSL2) → container ชั่วคราว (run --rm)** (ls อ่าน /opt/data): ทุกการอ่านใน `/opt/data` วิ่งผ่าน bind mount ไปที่ `D:\hermes-learn\hermes-data` จริง
   - ⑤ **container ชั่วคราว (run --rm) → CMD (cmd.exe)** (พิมพ์ผล แล้ว --rm ลบ container): โปรแกรมจบ = container จบ แล้วถูกลบ · network ยังอยู่จนกว่าจะ `down` (กล่อง 27)

#### ขั้นที่ 21: ลบไฟล์ทดลอง

1. **ทำไปเพื่ออะไร:** คืน `hermes-data` ให้ว่าง ก่อนให้ Hermes บูตครั้งแรกในบท 21
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   del D:\hermes-learn\hermes-data\from-windows.txt
   ```
4. **อธิบาย:** `del` = ลบไฟล์ (ไม่ผ่านถังขยะ) · ลบที่ฝั่ง Windows = หายจาก `/opt/data` ด้วย · เปลี่ยนอะไร: ไฟล์หาย
5. **ผลที่ควรเห็น:** ไม่มี output · `dir D:\hermes-learn\hermes-data` เห็นแค่ `.` และ `..` (กล่อง 28)
6. **ถ้า error:** `Could Not Find ...` = ลบไปแล้วหรือพิมพ์ชื่อผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-data
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-data** (Windows ลบไฟล์): container ไม่ได้รันอยู่ แต่ถ้ารันอยู่ก็จะเห็นไฟล์หายทันทีเหมือนกัน

#### ขั้นที่ 22: ตั้ง HERMES_DATA ผิดโดยตั้งใจ

1. **ทำไปเพื่ออะไร:** จำลองการพิมพ์ path ผิด เพื่อเห็นว่า Docker Desktop ทำอะไรกับ path ที่ไม่มีอยู่จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   set HERMES_DATA=D:\hermes-learn\hermes-dta
   ```
4. **อธิบาย:** `set ชื่อ=ค่า` = ตั้งตัวแปรเฉพาะหน้าต่าง CMD นี้ (บท 12) · ค่าในหน้าต่าง CMD **ชนะค่าใน `.env`** จึงใช้ทดลองได้โดยไม่ต้องแก้ไฟล์ · `hermes-dta` = สะกดผิดโดยตั้งใจ · **ระวังช่องว่างท้ายบรรทัด** CMD เก็บไว้เป็นส่วนของค่าด้วย · เปลี่ยนอะไร: ตัวแปรของหน้าต่างนี้ (หายเมื่อปิดหน้าต่าง หรือกล่อง 26)
5. **ผลที่ควรเห็น:** ไม่มี output · เช็กด้วย `echo %HERMES_DATA%`
6. **ถ้า error:** อย่าใส่ช่องว่างรอบ `=` (CMD จะถือว่าช่องว่างเป็นส่วนของชื่อ/ค่า)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (จำตัวแปรไว้ในหน้าต่างนี้): โปรแกรมที่เปิดจากหน้าต่างนี้ (รวม docker compose) จะได้ตัวแปรนี้ติดไปด้วย

#### ขั้นที่ 23: ลอง run ตอน path ผิด

1. **ทำไปเพื่ออะไร:** เห็นว่า path ผิด**ไม่ error** แต่ได้โฟลเดอร์ว่างแทน ซึ่งอันตรายกว่า error
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose run --rm --entrypoint ls hermes /opt/data
   ```
4. **อธิบาย:** compose ใช้ `HERMES_DATA` จากหน้าต่าง CMD (ผิด) · bind mount ไปที่ `D:\hermes-learn\hermes-dta` ซึ่งไม่มีอยู่ → Docker Desktop **สร้างโฟลเดอร์ว่างให้** แล้ว `ls` เห็นโฟลเดอร์ว่างจึงไม่พิมพ์อะไร · ถ้าเป็นการบูตจริง Hermes จะคิดว่าเป็นเครื่องใหม่ สร้าง config ใหม่ลงโฟลเดอร์ผิด โดยไม่มีอะไรเตือน · ทางกัน: ดู `source:` ใน `docker compose config` ก่อน `up` ทุกครั้ง (กล่อง 13) · compose spec มี `create_host_path: false` แต่ Compose v2.40.3-desktop.1 บน Windows ไม่สนค่านี้ (ผลจริง) · เปลี่ยนอะไร: **มีโฟลเดอร์ใหม่ `D:\hermes-learn\hermes-dta`** (ลบในกล่อง 25) และ network
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน: ไม่มี output เลย (โฟลเดอร์ว่าง) ไม่มี error
6. **ถ้า error:** เห็นไฟล์ของ Hermes = ไม่ได้ทำกล่อง 22 ในหน้าต่างเดียวกัน (ใช้ `hermes-data` จริง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.yaml → Docker Engine (WSL2) → D:\hermes-learn\hermes-dta (ใหม่) → container ชั่วคราว (run --rm)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง run): หน้าต่างนี้มี `HERMES_DATA` ที่ตั้งผิดไว้
   - ② **docker compose (CLI) → hermes-docker\compose.yaml** (แทนค่า: CMD ชนะ .env): ลำดับความสำคัญ: ตัวแปรของ shell → `.env` → ค่าเริ่มต้นใน `${...:-}`
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (ขอสร้าง container พร้อม bind): ต้นทางไม่มีอยู่จริง
   - ④ **Docker Engine (WSL2) → D:\hermes-learn\hermes-dta (ใหม่)** (สร้างโฟลเดอร์ว่างให้เอง): พอโฟลเดอร์ต้นทางไม่มี Docker Desktop ไม่ถามและไม่เตือน มันสร้างโฟลเดอร์ใหม่ชื่อตามที่พิมพ์ผิดให้เลย แล้ว container ก็ใช้โฟลเดอร์ว่างนั้นต่อ · *เปรียบเทียบ:* เหมือนสั่งช่างให้ไปหยิบของจากตู้หมายเลขที่จำผิด ช่างหาไม่เจอเลยซื้อตู้เปล่ามาวางแทนแล้วทำงานต่อ โดยไม่บอกใคร
   - ⑤ **Docker Engine (WSL2) → container ชั่วคราว (run --rm)** (ls เห็นโฟลเดอร์ว่าง): ไม่มี output = ไม่มีไฟล์ · ไม่มี error

#### ขั้นที่ 24: ดูว่ามีโฟลเดอร์ใหม่เกิดขึ้น

1. **ทำไปเพื่ออะไร:** เห็นหลักฐานว่า path ผิดสร้างโฟลเดอร์ใหม่บน D: จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   dir D:\hermes-learn
   ```
4. **อธิบาย:** รายการโฟลเดอร์ใน `D:\hermes-learn` · ต้องเห็น `hermes-dta` เพิ่มมาข้าง `hermes-data` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน
   ```text
    Directory of D:\hermes-learn
   
   12/08/26  11:46 AM    <DIR>          .
   12/03/26  11:38 AM    <DIR>          docker-disk
   12/08/26  11:08 AM    <DIR>          hermes-anatomy
   12/08/26  11:44 AM    <DIR>          hermes-data
   12/08/26  11:41 AM    <DIR>          hermes-docker
   12/08/26  11:46 AM    <DIR>          hermes-dta
                  0 File(s)              0 bytes
   ```
6. **ถ้า error:** ไม่เห็น `hermes-dta` = กล่อง 23 ใช้ `hermes-data` จริง (ไม่ได้ทำกล่อง 22 ในหน้าต่างเดียวกัน) ข้ามกล่อง 25 ได้ · ถ้าตอน `set` มีช่องว่างติดท้าย ชื่อโฟลเดอร์อาจมีช่องว่างต่อท้ายด้วย แปะกลับมาก่อนลบ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn
   - ① **CMD (cmd.exe) → D:\hermes-learn** (อ่านรายการโฟลเดอร์): Windows อ่านรายการ ยังไม่เกี่ยวกับ Docker

#### ขั้นที่ 25: ลบโฟลเดอร์ที่เกิดจาก path ผิด

1. **ทำไปเพื่ออะไร:** เก็บกวาดผลของการทดลอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   rmdir D:\hermes-learn\hermes-dta
   ```
4. **อธิบาย:** `rmdir` = ลบโฟลเดอร์ **ได้เฉพาะโฟลเดอร์ว่าง** ถ้ามีไฟล์ข้างในจะ error และไม่ลบอะไร จึงปลอดภัย · เปลี่ยนอะไร: โฟลเดอร์ `hermes-dta` หาย
5. **ผลที่ควรเห็น:** ไม่มี output (ผลจริงจากเครื่องผู้เรียน) · `dir D:\hermes-learn` ไม่เห็น `hermes-dta` แล้ว
6. **ถ้า error:** `The directory is not empty.` = มีไฟล์อยู่ข้างใน หยุดแล้วแปะ `dir D:\hermes-learn\hermes-dta` กลับมา · `The system cannot find the file specified.` = ไม่มีโฟลเดอร์นี้ (ข้ามได้)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn
   - ① **CMD (cmd.exe) → D:\hermes-learn** (ลบโฟลเดอร์ว่าง): rmdir ไม่ลบไฟล์ เป็นการลบที่ปลอดภัย

#### ขั้นที่ 26: ล้างตัวแปรที่ตั้งผิด

1. **ทำไปเพื่ออะไร:** ให้ compose กลับไปใช้ค่าจาก `.env`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   set HERMES_DATA=
   ```
4. **อธิบาย:** `set ชื่อ=` (ไม่มีค่า) = ลบตัวแปรออกจากหน้าต่างนี้ · เช็กอีกชั้นด้วย `docker compose config` ต้องเห็น `source: D:\hermes-learn\hermes-data` · เปลี่ยนอะไร: ตัวแปรของหน้าต่างนี้
5. **ผลที่ควรเห็น:** ไม่มี output · `echo %HERMES_DATA%` จะพิมพ์ `%HERMES_DATA%` ออกมาตรง ๆ = ไม่มีตัวแปรแล้ว
6. **ถ้า error:** ปิดหน้าต่าง CMD แล้วเปิดใหม่ก็ได้ผลเหมือนกัน (อย่าลืม `cd /d` กลับมา)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (ลบตัวแปร): ครั้งหน้า compose จะหา `HERMES_DATA` ใน `.env` อีกครั้ง

#### ขั้นที่ 27: เก็บกวาด network ที่ run สร้างไว้

1. **ทำไปเพื่ออะไร:** ลบของที่บทนี้สร้างใน Docker ให้หมด ก่อนบูตจริงในบท 21
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose down
   ```
4. **อธิบาย:** `down` = หยุดและลบ container + network ของ project `hermes-learn` · บทนี้ไม่มี container ค้าง (ทุกตัว `--rm`) เหลือแค่ network · **ไม่ลบ image** และ**ไม่แตะ `hermes-data`** (bind mount ไม่ใช่ของ compose) · ไม่ใส่ `-v` ก็ได้เพราะไม่มี named volume · เปลี่ยนอะไร: network `hermes-learn_default` หาย
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน
   ```text
   [+] Running 1/1
    ✔ Network hermes-learn_default  Removed
   ```
6. **ถ้า error:** ไม่มี output เลย = ไม่มีอะไรค้าง (ปกติ)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง down): compose หาของที่มี label `com.docker.compose.project=hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ลบ network): image และ hermes-data ไม่ถูกแตะ

#### ขั้นที่ 28: เช็กว่า hermes-data ว่างพร้อมบูตจริง 📋

1. **ทำไปเพื่ออะไร:** ยืนยันสภาพเริ่มต้นของบท 21: โฟลเดอร์ข้อมูลว่าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   dir D:\hermes-learn\hermes-data
   ```
4. **อธิบาย:** ต้องเห็นแค่ `.` และ `..` และ `0 File(s)` · บท 21 จะ `docker compose up -d` ครั้งแรก แล้วดู stage2 เติมไฟล์ลงที่นี่ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน
   ```text
    Directory of D:\hermes-learn\hermes-data
   
   12/08/26  11:44 AM    <DIR>          .
   12/08/26  11:46 AM    <DIR>          ..
                  0 File(s)              0 bytes
                  2 Dir(s)  408,097,116,160 bytes free
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ยังเห็น `from-windows.txt` = ทำกล่อง 21 อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-data
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-data** (อ่านรายการไฟล์): พร้อมสำหรับบูตครั้งแรก

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-18 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน**

#### ขั้นที่ 29: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 20 ที่ยังอยู่ใน PR #47
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 47
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-p68gox` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 20 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-p68gox'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 30: เปิดเว็บบทเรียนดูบท 20

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/20-compose-hermes.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-anatomy-web-1 Started
   ```
6. **ถ้า error:** port ชน: `set WEB_PORT=8081` แล้วรันใหม่ (บท 09) · undo: `docker compose down`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → container hermes-anatomy-web-1 → hermes-anatomy (bind mount /repo)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (อ่าน compose.yaml ของ repo): project `hermes-anatomy` service `web` (บท 09)
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (สร้าง + เริ่ม container): image `node:22-alpine` ที่ล็อก digest · publish `127.0.0.1:8080`
   - ③ **Docker Engine (WSL2) → container hermes-anatomy-web-1** (รัน node scripts/serve.mjs): server อ่านไฟล์เว็บจาก `/repo/site`
   - ④ **container hermes-anatomy-web-1 → hermes-anatomy (bind mount /repo)** (อ่านไฟล์บท 20): bind mount `.:/repo:ro` อ่านอย่างเดียว

#### ขั้นที่ 31: ดึง commit ที่แก้ตามผลจริงของคุณ

1. **ทำไปเพื่ออะไร:** หลัง Claude อัปเดต PR ตามผลที่คุณแปะ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** บน branch ของ PR `git pull` ดึง commit ใหม่ของ branch นั้น · เปลี่ยนอะไร: ไฟล์ในเครื่อง · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) ถ้ายังไม่มีอะไรใหม่ขึ้น `Already up to date.`
   ```text
   Updating ...
   Fast-forward
   ```
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 47` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 32: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 47
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 33: merge บท 20

1. **ทำไปเพื่ออะไร:** รวมบท 20 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 47 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 20 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#47 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 34: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 20 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 35: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 20 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #47 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Updating ...
   Fast-forward
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ดึง merge commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): main ในเครื่องตรงกับ GitHub

#### ขั้นที่ 36: ให้ submodule ตรงหมุด

1. **ทำไปเพื่ออะไร:** hermes-agent ตรงกับ commit ที่ปักหมุดของ main
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git submodule update --init
   ```
4. **อธิบาย:** หมุดไม่เปลี่ยนในบทนี้ จึงไม่มี output · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** `fatal: ...` = แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): upstream/hermes-agent อยู่ที่ a6d60eda

#### ขั้นที่ 37: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #47 ...`
6. **ถ้า error:** ไม่เห็น #47 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 38: ติด tag lesson-20

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-20 --target main --title "Lesson 20" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-20` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-20
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-20 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-20 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 39: build เว็บและ /v/20/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/20/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/20/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #46
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 40: ปิดเว็บบทเรียน

1. **ทำไปเพื่ออะไร:** ปิด container ของเว็บเมื่อดูเสร็จ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose down
   ```
4. **อธิบาย:** project `hermes-anatomy` (ที่ root) หยุดและลบ container `web` + network · เปลี่ยนอะไร: container หายจาก Docker Desktop
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-anatomy-web-1 Removed
    Network hermes-anatomy_default Removed
   ```
6. **ถ้า error:** `error during connect` = Docker Desktop ปิดอยู่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → container hermes-anatomy-web-1
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งปิด project): ที่ root ของ repo
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (หยุด + ลบ container และ network): ไฟล์ใน repo ไม่หาย (bind mount)
   - ③ **Docker Engine (WSL2) → container hermes-anatomy-web-1** (container หาย): เว็บที่ 127.0.0.1:8080 ปิด

## 8. Quiz

1. ทำไมบทนี้ใส่ `@sha256:…` ต่อท้าย `v0.23.6`
   - ให้ดาวน์โหลดเร็วขึ้น
   - Docker บังคับ
   - **ให้ได้ image ชิ้นเดียวกับที่บทเรียนทดสอบเสมอ แม้ tag ถูกย้าย**
   - ให้ได้เวอร์ชันล่าสุดเสมอ
   (docs `docker.md:22` · กล่อง 15-16)
2. ไฟล์ `hermes-docker\.env` ของบทนี้ ใครอ่าน
   - Hermes ใน container
   - **`docker compose` บน Windows ตอนแทนค่า `${...}`**
   - ทั้งคู่
   - Docker Hub
   (API key ของ Hermes อยู่อีกไฟล์ `hermes-data\.env` (บท 22))
3. ถ้าพิมพ์ `HERMES_DATA` ผิดบน Docker Desktop จะเป็นยังไง
   - compose error ทันที
   - **Docker Desktop สร้างโฟลเดอร์ว่างใหม่ให้เงียบ ๆ แล้ว container ใช้โฟลเดอร์นั้น**
   - ใช้ named volume แทน
   - ใช้ C: แทน
   (ผลจริงกล่อง 22-24 · ป้องกันด้วยการดู `source:` ใน `docker compose config` ก่อน `up`)
4. `docker compose run --rm --entrypoint cat hermes …` เขียนอะไรลง `hermes-data` บ้าง
   - config.yaml
   - .env ที่มี API_SERVER_KEY
   - skills 44 ตัว
   - **ไม่เขียนอะไรเลย เพราะทับ entrypoint จึงไม่ผ่าน s6/stage2**
   (stage2 ทำงานเฉพาะตอนบูตผ่าน `/init` (บท 18) · บูตจริงบท 21)
5. ทำไม Hermes ไม่ใช้ WAL กับ `state.db` ใน `hermes-data` บน Windows
   - Windows ไม่รองรับ SQLite
   - **Hermes อ่าน mountinfo เห็น `9p` ซึ่งอยู่ใน `_CROSS_VM_FSTYPES` และ WAL พังเงียบบนระบบไฟล์ข้าม VM**
   - เพราะ `create_host_path: false`
   - เพราะไม่มี ports
   (`sqlite_support.py:212`, `:262`, `:423-431` · กล่อง 18)

## 9. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมด (หรือ "ผ่าน") แล้ว Claude แก้บทตามผลจริงใน PR #47
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #47, tag `lesson-20`, `/v/20/` เปิดได้, ปิด issue #46

## 10. คำถามค้าง

- ผลจริงบน Windows (2026-12-08, Docker Desktop + Compose v2.40.3-desktop.1) ของขั้นที่ 13, 16-28: digest `0baca7f8`, commit `a6d60eda`, `/opt/data` เป็น `9p` (`aname=drvfs`), ไฟล์ 20 byte สิทธิ์ `rwxrwxrwx` เจ้าของ root, `hermes-data` ว่างหลังจบ
- **แก้ตามผลจริง:** เดิม v3 ใช้ bind แบบยาว + `create_host_path: false` ให้ path ผิด error (ผ่านใน cloud Compose v5.7.1) แต่บน Windows `config` เหลือแค่ `bind: {}` และ Docker Desktop สร้าง `hermes-dta` ให้เงียบ ๆ จึงเปลี่ยน v3 กลับเป็นแบบสั้น และเปลี่ยนขั้นที่ 22-26 เป็นการดูผลจริงนี้ + ลบโฟลเดอร์ + ย้ำให้ดู `source:` ก่อนบูต
- ขั้นที่ 1-12, 14, 15 ผู้เรียนรายงานว่าผ่าน (ไม่ได้แปะ output) · Docker Desktop ไม่ได้ถามสิทธิ์แชร์ไดรฟ์ D:
- เปลี่ยนจากแผนในบท 18: ไม่ใส่ `ports:` ในบทนี้ ย้ายไปบท 25 (dashboard + auth)
- คำถามค้างจากบท 18 (docs `docker.md:78` main program ของ `gateway run` เป็น heartbeat): **ยืนยันด้วยโค้ดแล้ว** `hermes_cli/gateway.py:4814` ส่ง gateway ไปให้ s6 แล้ว `:4858` `os.execvp("sleep", ["sleep", "infinity"])` · ทดสอบใน cloud: v3 บูตได้ log ขึ้น `→ gateway is now running under s6 supervision` จะให้ดูจริงในบท 21

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 11. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| `HERMES_HOME` (`/opt/data`) | โฟลเดอร์ที่ Hermes เก็บทุกอย่างของตัวเอง (config, sessions, memory, skills, logs) ใน container คือ `/opt/data` ซึ่งเรา bind mount ไปที่ `D:\hermes-learn\hermes-data` | เหมือนกระเป๋าเป้ประจำตัวของ Hermes ย้ายไปไหนก็สะพายใบเดิม และเราเปิดดูของในกระเป๋าได้ |
| `.env` สองไฟล์ | `hermes-docker\.env` = ค่าที่ไม่ลับสำหรับ compose (image, path) ส่วน `hermes-data\.env` = ค่าที่ Hermes อ่านเอง รวม API key (บท 22) ห้ามสลับกัน | เหมือนใบสั่งงานช่าง กับสมุดรหัสส่วนตัวของเจ้าของบ้าน หน้าตาคล้ายกันแต่คนละเรื่อง |
| `install-stamp.json` | ไฟล์ใน image (`/opt/hermes/install-stamp.json`) ที่บอกว่า image นี้ build จาก commit ไหน ใช้ยืนยันว่าตรงกับ commit ที่ปักหมุด | เหมือนสติกเกอร์วันผลิตและเลขล็อตใต้กล่องสินค้า |
| ทับ entrypoint (container ชั่วคราว) | ใช้ `--entrypoint` หรือ `entrypoint:` สั่งให้ container รันคำสั่งเราแทนการบูต Hermes เช่น `cat`, `ls` เพื่อส่องของโดยไม่ผ่าน s6 และ stage2 จึงไม่มีอะไรถูกเขียนลง `hermes-data` | เหมือนเข้าไปดูในร้านตอนร้านยังไม่เปิด ดูของได้ แต่ไม่มีพนักงานเริ่มงาน |
| `name:` และชื่อ container ชน | ชื่อ container ห้ามซ้ำในเครื่อง upstream ตั้ง `container_name: hermes` ซึ่งชนกับของเดิม เราจึงใช้ `name: hermes-learn` ให้ compose ตั้งชื่อเองแทน | เหมือนจองห้องประชุมชื่อเดียวกับที่มีคนจองไว้แล้ว ระบบไม่ยอม ต้องใช้ชื่อห้องใหม่ |
| upstream | โปรเจกต์ต้นทางที่เราอ้างอิง ในที่นี้คือ `NousResearch/hermes-agent` (อยู่ที่ `upstream/hermes-agent`) เราอ่านแต่ไม่แก้ไฟล์ในนั้น | เหมือนต้นน้ำของแม่น้ำ เราตักน้ำปลายทางไปใช้ แต่ไม่ได้ไปเปลี่ยนต้นน้ำ |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [bind mount](13-volume-bind.md) (บท 13) · [digest (@sha256:...)](09-run-site.md) (บท 09) · [9p (drvfs)](07-docker-desktop.md) (บท 07) · [interpolation (${VAR})](12-compose-env.md) (บท 12) · [${VAR:?ข้อความ}](12-compose-env.md) (บท 12)
<!-- glossary:end -->
