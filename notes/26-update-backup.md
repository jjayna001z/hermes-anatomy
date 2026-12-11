# บท 26: อัปเดต/ย้อนเวอร์ชัน image และ backup hermes-data

- Phase 2: ติดตั้ง Hermes ใน Docker · anatomy: `docker` · shell: [CMD], [Container] (ผ่าน `docker compose exec`)
- issue #58 · PR #60 · หน้าเว็บ `site/lessons/26-update-backup.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux ext4, 2026-12-11) กับ image v0.23.5 และ v0.23.6 ยกเว้นขั้นที่ 12 (`tar`), 14-15 (`robocopy`) ที่เป็นตัวอย่างรูปแบบ · **ไม่เรียก model ไม่มีค่าใช้จ่าย** แต่ดาวน์โหลด image ราว 1.1 GB
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก **แปะผลของทุก 📋 รวมในข้อความเดียว** · **ห้ามแชร์ไฟล์ zip / โฟลเดอร์ backup และเนื้อ `hermes-data\.env`** · Hermes ตัวจริงไม่ถูกเปลี่ยนรุ่น การอัปเดต/ย้อนทำกับ project ทดลองใน `lab26`
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## 1. เป้าหมาย

- บอกได้ว่า Hermes ตัวจริงใช้รุ่นไหน ปักหมุดไว้ตรงไหน (`HERMES_IMAGE`) และทำไม `hermes update` ใช้ใน container ไม่ได้
- ทำ backup สองแบบ (`hermes backup` zip ขณะวิ่ง และ `robocopy /E` ตอนหยุด) เก็บไว้นอก `hermes-data` และตรวจว่าใช้ได้
- หา digest ของ tag ใด ๆ ด้วย `docker buildx imagetools inspect` แล้วอัปเดตด้วยการแก้ `.env` + `pull` + `up -d`
- อธิบาย config migration (`_config_version` 54 → 56) และสำเนา `*.pre-docker-migrate.*`
- ย้อนรุ่นให้ครบทั้งโปรแกรมและข้อมูล: วาง `.env` เก่า + `gateway stop` + `hermes import --force` + `restart` แล้วเก็บกวาด image

## 1.1 ความรู้ที่ต้องมีก่อน

บท 10 (image, layer) · บท 11 (`up -d`, `down`, Recreate) · บท 16 (`docker system df`, ลบ image) · บท 20 (`HERMES_IMAGE`, digest, `.env` ของ compose) · บท 21 (stage2, reconciler) · บท 22 (`hermes config`, `backups\config`) · บท 25 (compose.yaml v4)


## 2. เข้าใจก่อนลงมือ
### 2.1 Hermes ใน Docker มีสองชิ้นที่อายุต่างกัน

| ชิ้น | อยู่ที่ | เปลี่ยนเมื่อ | ย้อนด้วย |
|---|---|---|---|
| โปรแกรม (image) | Docker Desktop · อ้างด้วย `HERMES_IMAGE` ใน `hermes-docker\.env` | แก้บรรทัดนั้น + `pull` + `up -d` | วางบรรทัดเก่ากลับ + `up -d` (ต้องมี image เก่าหรือดึงใหม่ได้) |
| ข้อมูล (`/opt/data`) | `D:\hermes-learn\hermes-data` | ทุกครั้งที่ใช้งาน และตอนรุ่นใหม่บูตครั้งแรก (migrate) | backup เท่านั้น (`hermes import` หรือ robocopy กลับ) |
docs: "image เป็น stateless อัปเกรดได้ด้วยการ pull รุ่นใหม่โดยไม่เสีย config" (`docker.md:14`) และขั้นตอน Upgrading = `docker compose pull` + `docker compose up -d` (`:814-836`) · `hermes update` ใช้ใน container ไม่ได้ (`hermes_cli/config.py:346`, docs `:749-750`)
### 2.2 tag, digest และ :latest
Docker Hub มี `latest`/`stable` (รุ่นที่ผ่าน release gate), `main` (รุ่นพัฒนา) และ `vX.Y.Z` (docs `docker.md:18-22`) · คอร์สใช้ `v0.23.6@sha256:0baca7f8…` เพราะตรงกับ submodule ที่ปักหมุด · **ข้อสังเกต (2026-12-11):** `latest` ตอนนี้ชี้ไปที่ digest `46cb0bc7…` ซึ่งไม่ใช่ `v0.23.6` (ยังไม่ยืนยันว่าเป็นรุ่นอะไร) คำสั่ง `docker pull …:latest` ที่ `hermes update` แนะนำจึงอาจได้รุ่นที่ไม่ตรงกับบทเรียน
### 2.3 migration: ทำไมย้อน image อย่างเดียวไม่พอ
```text
v0.23.5 บูต        → config.yaml _config_version: 54
.env → v0.23.6     → stage2: docker_config_migrate.py  (docker/stage2-hook.sh:621-642)
                 สำรอง config.yaml / .env → backups/config/*.pre-docker-migrate.<เวลา>
                 แปลง 54 → 56   (เป้าหมาย "_config_version": 56  hermes_cli/config_defaults.py:2663)
.env → v0.23.5     → โปรแกรมเก่า + ข้อมูลแบบใหม่ (56)   ← ไม่มีอะไรแปลงกลับให้
hermes import zip  → ข้อมูลกลับเป็น 54 ตรงกับโปรแกรม
```
### 2.4 backup สองแบบ

|  | `hermes backup` (zip) | `robocopy /E` (ทั้งโฟลเดอร์) |
|---|---|---|
| ต้องหยุด Hermes | ไม่ต้อง (SQLite คัดลอกแบบปลอดภัย `_safe_copy_db()`) | ต้อง (Windows ไม่รู้จัก SQLite) |
| ข้าม | `backups/`, `installs/`, `cache/scratch/` และไฟล์ runtime (`_EXCLUDED_DIRS` `hermes_cli/backup.py:86-91`, `_EXCLUDED_ROOT_DIRS` `:108`, cache `:134`) | ไม่ข้ามอะไร |
| คืนค่า | `hermes gateway stop` → `hermes import <zip> --force` → restart | `docker compose stop` → robocopy กลับ → start |
| ข้อควรระวัง | ทั้งสองแบบมี `.env` (API key, รหัส dashboard บท 25) ห้ามแชร์ เก็บนอก `hermes-data` และนอก repo |
### 2.5 ขั้นตอนอัปเดต Hermes ตัวจริงในอนาคต (ยังไม่ทำในบทนี้)
คอร์สปักหมุด v0.23.6 การเปลี่ยนรุ่นของจริงต้อง**ถามผู้สอนก่อน** (ต้องเลื่อน submodule ให้ตรง) เมื่อถึงเวลาให้ทำตามลำดับเดียวกับที่ซ้อม: (1) `hermes backup` + robocopy ไป `D:\hermes-learn\backups` (2) จด `HERMES_IMAGE` บรรทัดเดิม (3) หา digest ใหม่ด้วย `docker buildx imagetools inspect` (4) แก้ `hermes-docker\.env` (5) `docker compose pull` (6) `docker compose up -d` (7) ตรวจ `--version`, `logs | findstr config-migrate`, dashboard (8) มีปัญหา = วางบรรทัดเดิม + `up -d` + `gateway stop` + `import` + `restart` (9) เก็บ image เก่าไว้สักพักแล้วค่อยลบ


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/26-update-backup.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b64`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **hermes backup (run_backup) → lab26\data ↔ /opt/data (ของทดลอง)** (backup ก่อนเปลี่ยนรุ่น): ก่อนเปลี่ยนอะไร ต้องมีจุดให้ถอยกลับ backup ที่ทำด้วยรุ่นเดิมคือจุดนั้น · *เปรียบเทียบ:* เหมือนถ่ายรูปห้องก่อนให้ช่างรีโนเวต
   - ▶ ข้อมูลเข้า:
      ```text
      /opt/data ทั้งหมด (ยกเว้น backups/, installs/, cache/scratch/)
      ```
   - ◀ ข้อมูลออก:
      ```text
      before-update.zip 349 ไฟล์ 1.1 MB · Restore with: hermes import before-update.zip
      ```
2. **robocopy (Windows) → D:\hermes-learn\backups** (สำเนาทั้งโฟลเดอร์ไว้นอก hermes-data): ต้องหยุด container ก่อน
   - ▶ ข้อมูลเข้า:
      ```text
      D:\hermes-learn\hermes-data (container หยุดแล้ว)
      ```
   - ◀ ข้อมูลออก:
      ```text
      D:\hermes-learn\backups\hermes-data-lesson26 ครบทุกไฟล์ · ERRORLEVEL 1 = สำเร็จ
      ```
3. **lab26\.env (HERMES_IMAGE) → docker compose (project hermes-trial)** (เปลี่ยนบรรทัด HERMES_IMAGE): tag + digest
   - ▶ ข้อมูลเข้า:
      ```text
      HERMES_IMAGE=…:v0.23.5@sha256:bc79…
      ```
   - ◀ ข้อมูลออก:
      ```text
      HERMES_IMAGE=…:v0.23.6@sha256:0baca7f8…
      ```
4. **docker compose (project hermes-trial) → Docker Hub (nousresearch/hermes-agent)** (docker compose pull): docker compose (project hermes-trial) → Docker Hub (nousresearch/hermes-agent)
   - ▶ ข้อมูลเข้า:
      ```text
      docker compose pull
      ```
   - ◀ ข้อมูลออก:
      ```text
      Image …v0.23.6@sha256:0baca7f8… Pulled
      ```
5. **Docker Hub (nousresearch/hermes-agent) → image ในเครื่อง (v0.23.5 / v0.23.6)** (เก็บ image ใหม่ในเครื่อง): Docker Hub (nousresearch/hermes-agent) → image ในเครื่อง (v0.23.5 / v0.23.6)
   - ▶ ข้อมูลเข้า:
      ```text
      layer ที่ยังไม่มี
      ```
   - ◀ ข้อมูลออก:
      ```text
      image 0baca7f8fc79 ในเครื่อง
      ```
6. **docker compose (project hermes-trial) → Docker Engine (WSL2)** (docker compose up -d → Recreate): ข้อมูลอยู่ใน bind mount ไม่หาย
   - ▶ ข้อมูลเข้า:
      ```text
      container เดิม (v0.23.5) + image ใหม่
      ```
   - ◀ ข้อมูลออก:
      ```text
      Recreate → container ใหม่ v0.23.6 บน lab26\data เดิม
      ```
7. **Docker Engine (WSL2) → stage2: docker_config_migrate.py** (stage2 ของรุ่นใหม่ migrate config): โปรแกรมใหม่แปลงไฟล์ตั้งค่าเป็นแบบฟอร์มของตัวเอง หลังจากถ่ายสำเนาไว้แล้ว · *เปรียบเทียบ:* ย้ายข้อมูลลงแบบฟอร์มใหม่
   - ▶ ข้อมูลเข้า:
      ```text
      config.yaml: _config_version: 54 · agent.max_turns: 77
      ```
   - ◀ ข้อมูลออก:
      ```text
      config.yaml: _config_version: 56 · agent.max_turns: 77 (ค่าของเรายังอยู่)
      ```
8. **stage2: docker_config_migrate.py → lab26\data ↔ /opt/data (ของทดลอง)** (เขียน config 56 + สำเนา pre-docker-migrate): stage2: docker_config_migrate.py → lab26\data ↔ /opt/data (ของทดลอง)
   - ▶ ข้อมูลเข้า:
      ```text
      config.yaml + .env ก่อนแปลง
      ```
   - ◀ ข้อมูลออก:
      ```text
      backups/config/config.yaml.pre-docker-migrate.20261211-033055
      backups/config/.env.pre-docker-migrate.20261211-033055
      ```
9. **lab26\.env (HERMES_IMAGE) → Docker Engine (WSL2)** (ย้อน image (วาง .env เก่า + up -d)): เปลี่ยน image กลับ = เปลี่ยนโปรแกรมกลับ แต่ไฟล์ที่ถูกแปลงไปแล้วยังเป็นแบบใหม่ · *เปรียบเทียบ:* ช่างเก่ากลับมา แต่บ้านยังเป็นแบบที่รีโนเวตแล้ว
   - ▶ ข้อมูลเข้า:
      ```text
      .env v3 (= v1) + up -d
      ```
   - ◀ ข้อมูลออก:
      ```text
      Hermes Agent v0.23.5 · _config_version 56 (ยังไม่ย้อน)
      ```
10. **hermes import (run_import) → lab26\data ↔ /opt/data (ของทดลอง)** (hermes gateway stop → import --force → restart): `run_import()` `hermes_cli/backup.py:641`
   - ▶ ข้อมูลเข้า:
      ```text
      before-update.zip + gateway หยุดแล้ว
      ```
   - ◀ ข้อมูลออก:
      ```text
      Import complete: 347 files restored · หลัง restart _config_version 54 · Gateway ✓ running
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `HERMES_IMAGE` | `repo:tag@sha256:digest` | รุ่นของโปรแกรม · เปลี่ยนบรรทัดนี้ = อัปเดต/ย้อน | คุณ (VS Code) | docker compose | - | `hermes-docker\.env` · `lab26\.env` |
| `_config_version` | int | รุ่นแบบฟอร์มของ config.yaml (0.23.5 = 54, 0.23.6 = 56) | stage2 migrate / บูตแรก | Hermes ทุกครั้งที่อ่าน config | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| `*.pre-docker-migrate.<เวลา>` | สำเนาไฟล์ | config.yaml / .env ก่อน migrate | `scripts/docker_config_migrate.py` | คุณ (ย้อนเฉพาะ config) | `/opt/data/backups/config/` | `hermes-data\backups\config\` |
| backup zip | zip | ทุกไฟล์ของ `/opt/data` ยกเว้นโฟลเดอร์ที่ข้าม · มี .env | `hermes backup -o` | `hermes import` | `/opt/data/backups/...zip` | `hermes-data\backups\...` → สำเนาที่ `D:\hermes-learn\backups` |
| สำเนาทั้งโฟลเดอร์ | โฟลเดอร์ | ทุกไฟล์ ณ ตอน stop | `robocopy /E` | คุณ (robocopy กลับ) | - | `D:\hermes-learn\backups\hermes-data-lesson26` |
| `image-provenance.json` | JSON | `revision` = commit, `manager` = docker | Dockerfile ตอน build | Hermes (ตัดสินว่า install แบบ image) | `/etc/hermes/image-provenance.json` | - (อยู่ใน image) |
| `gateway_state.json` | JSON | ตั้งใจให้ gateway วิ่งไหม · import ไม่เขียนทับ | gateway | reconciler ตอนบูต | `/opt/data/gateway_state.json` | `hermes-data\gateway_state.json` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `hermes_cli/config.py:346` (`_DOCKER_UPDATE_MESSAGE`), `:376` · `hermes_cli/main.py:2138` (`cmd_update()`) · `hermes_cli/_startup_fast.py:211`, `:224` · `Dockerfile:458` (image-provenance.json)
- `hermes_cli/backup.py:86` (`_EXCLUDED_DIRS`), `:164` (`_IMPORT_SKIP_NAMES`), `:497` (`run_backup()`), `:641` (`run_import()`), `:713` · `hermes_cli/backup_sqlite.py:158` · `hermes_cli/subcommands/backup.py:16` · `gateway/runtime_ownership.py:387`
- `docker/stage2-hook.sh:621-642` · `scripts/docker_config_migrate.py:81` · `hermes_cli/config_defaults.py:2663`
- docs `website/docs/user-guide/docker.md:14`, `:18-22`, `:745-750`, `:809`, `:814-838` · `backup-and-transfer.md:18`, `:40-46`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) · กล่อง 1-18 และ 50-51 อยู่ที่ `D:\hermes-learn\hermes-docker` (Hermes ตัวจริง) · **กล่อง 19-49 อยู่ที่ `D:\hermes-learn\hermes-docker\lab26` (project ทดลอง)** ดู prompt ก่อนพิมพ์ทุกครั้ง · ไฟล์ที่สร้าง: `lab26\.env` v1 → v2 → v3 และ `lab26\compose.yaml` · ต้องทำบท 25 ก่อน (port 9119) · ดิสก์ D: ว่างอย่างน้อย 6 GB

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ส่วนแรกของบททำกับ Hermes ตัวจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```
4. **อธิบาย:** `cd /d` = เปลี่ยนโฟลเดอร์และไดรฟ์ (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (บท 20)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 2: ให้ CMD แสดง UTF-8

1. **ทำไปเพื่ออะไร:** ให้ `✓`, `✗`, `—`, `•` ในข้อความของ Hermes ขึ้นจอถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```
4. **อธิบาย:** บท 23 · เปลี่ยนอะไร: การแสดงผลของหน้าต่างนี้
5. **ผลที่ควรเห็น:** 
   ```text
   Active code page: 65001
   ```
6. **ถ้า error:** undo: ปิดหน้าต่าง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (เปลี่ยน code page): เคยอธิบายแล้วในบท 23

#### ขั้นที่ 3: เริ่ม Hermes ตัวจริง

1. **ทำไปเพื่ออะไร:** ปลุก container ที่บท 25 stop ไว้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose start
   ```
4. **อธิบาย:** `start` = เริ่ม container เดิม (บท 22) · เปลี่ยนอะไร: container วิ่ง (รวม dashboard จากบท 25)
5. **ผลที่ควรเห็น:** รอราว 30 วินาที
   ```text
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** `has no container to start` = `docker compose up -d` · undo: `docker compose stop`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งเริ่ม): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (start container เดิม): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: ถาม Hermes ว่าตัวเองรุ่นไหน 📋

1. **ทำไปเพื่ออะไร:** จดเวอร์ชันและ commit ไว้ก่อนแตะอะไร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes --version
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันใน container ที่วิ่งอยู่ (บท 15) ผ่าน shim เป็น user hermes (บท 22) · `--version` พิมพ์รุ่น (`v0.23.6`), วันออก, commit ของโค้ด (`upstream a6d60eda` = commit ที่ submodule ของคอร์สปักหมุด) และ `Install method: docker` (`hermes_cli/_startup_fast.py:211`, `:224`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   Hermes Agent v0.23.6 (2026.9.24) · upstream a6d60eda
   Install directory: /opt/hermes
   Install method: docker
   Python: 3.14.9
   OpenAI SDK: 2.54.0
   ```
   - 1. 👀 สังเกต `v0.23.6`: รุ่นของโปรแกรม
   - 2. 👀 สังเกต `upstream a6d60eda`: commit เดียวกับ upstream/hermes-agent ใน repo บทเรียน
   - 3. 👀 สังเกต `Install method: docker`: Hermes รู้ว่าตัวเองรันจาก image
   📋 แปะผลนี้
6. **ถ้า error:** `service "hermes" is not running` = ทำขั้นที่ 3 ก่อน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลกลับมาที่จอ): `hermes_cli/_startup_fast.py:211` พิมพ์จากข้อมูลที่ฝังมากับ image

#### ขั้นที่ 5: ดูว่า compose ปักหมุด image ไว้ตรงไหน 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าการเปลี่ยนรุ่นคือการแก้บรรทัดเดียวในไฟล์นี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type .env
   ```
4. **อธิบาย:** `type .env` = พิมพ์ `.env` **ของ compose** (บท 20) ไม่ใช่ของ Hermes จึงไม่มี secret · `HERMES_IMAGE=ชื่อ:tag@sha256:digest` = tag `v0.23.6` อ่านง่าย ส่วน digest ล็อกเนื้อ image เป๊ะ (บท 20) · **อัปเดต/ย้อนรุ่น = เปลี่ยนบรรทัดนี้** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ต้องอยู่ที่ `hermes-docker` ห้ามพิมพ์ `type` กับ `hermes-data\.env` (มี key)
   ```text
   HERMES_IMAGE=nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b
   HERMES_DATA=D:\hermes-learn\hermes-data
   ```
   - 1. 👀 สังเกต `v0.23.6@sha256:0baca7f8`: tag + digest ที่ปักหมุด
   📋 แปะผลนี้
6. **ถ้า error:** เห็น `ANTHROPIC_API_KEY` = เปิดผิดไฟล์ หยุดและอย่าแปะ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-docker\.env (HERMES_IMAGE)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (type): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-docker\.env (HERMES_IMAGE)** (อ่าน .env ของ compose): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 6: ดู image ที่ container ใช้อยู่ 📋

1. **ทำไปเพื่ออะไร:** เห็น IMAGE ID และขนาด ไว้เทียบตอนเก็บกวาด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose images
   ```
4. **อธิบาย:** `images` = รายการ image ของ container ใน project นี้ · `TAG` เป็น `<none>` เพราะดึงด้วย digest (ชื่อ tag ไม่ถูกผูกในเครื่อง) · `IMAGE ID` 12 ตัวแรก = ต้น digest `0baca7f8fc79` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   CONTAINER               REPOSITORY                  TAG                 PLATFORM            IMAGE ID            SIZE                CREATED
   hermes-learn-hermes-1   nousresearch/hermes-agent   <none>              linux/amd64         0baca7f8fc79        4.67GB              8 days ago
   ```
   - 1. 👀 สังเกต `0baca7f8fc79`: ตรงกับ digest ใน .env
   📋 แปะผลนี้
6. **ถ้า error:** ตารางว่าง = container ไม่วิ่ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอรายการ): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ถาม image ของ container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)** (ข้อมูล image): Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)

#### ขั้นที่ 7: อ่านใบรับรองของ image 📋

1. **ทำไปเพื่ออะไร:** รู้ว่า image บอกที่มาของตัวเองไว้ในไฟล์
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes cat /etc/hermes/image-provenance.json
   ```
4. **อธิบาย:** `cat` = พิมพ์ไฟล์ (คำสั่ง Linux ใน container) · ไฟล์นี้ Dockerfile เขียนตอน build (`Dockerfile:458`) อยู่นอก `/opt/data` จึงเปลี่ยนตาม image เสมอ · `revision` = commit เต็ม · `version` เป็น `0.0.0` ตามที่ build เขียน ให้ดูรุ่นจาก `--version` แทน · Hermes ใช้ไฟล์นี้ตัดสินว่าเป็น install แบบ image (docs `docker.md:745-750`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   {"deployment_kind":"image","image":"nousresearch/hermes-agent","manager":"docker","revision":"a6d60eda2aa6d0bf59189a79647ca8e35600a141","schema":1,"version":"0.0.0"}
   ```
   - 1. 👀 สังเกต `a6d60eda2aa6d0bf59189a79647ca8e35600a141`: commit เต็ม
   - 2. 👀 สังเกต `"manager":"docker"`: ผู้จัดการ install คือ Docker
   📋 แปะผลนี้
6. **ถ้า error:** `No such file` = แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → /etc/hermes/image-provenance.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → /etc/hermes/image-provenance.json** (อ่านไฟล์ใน image): /etc/hermes/image-provenance.json (เขียนตอน build, read-only 444)
   - ⑥ **/etc/hermes/image-provenance.json → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 8: ลอง hermes update ใน container 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าใน Docker อัปเดตด้วยคำสั่งของ Hermes ไม่ได้ ต้องเปลี่ยน image
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes update
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันใน container ที่วิ่งอยู่ (บท 15) ผ่าน shim เป็น user hermes (บท 22) · ข้อความนี้คือ `_DOCKER_UPDATE_MESSAGE` (`hermes_cli/config.py:346`) · โค้ดของ Hermes อยู่ใน image (`/opt/hermes`) ไม่ใช่ git ที่ดึงของใหม่ได้ ถึงแก้ใน container ได้ก็หายตอนสร้าง container ใหม่ · **คำแนะนำ `:latest` ไม่ใช้กับคอร์สนี้** เพราะเราปักหมุด tag+digest (ข้อสังเกตแรกใน Notes ก็บอกเรื่องนี้) · ไม่แตะอะไร (รหัสออก 2) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   ✗ ``hermes update`` doesn't apply inside the Docker container.
   
   Hermes Agent runs as a published image (nousresearch/hermes-agent), not a
   git checkout — the container has no working tree to pull into.  Update by
   pulling a fresh image and restarting your container instead:
   
     docker pull nousresearch/hermes-agent:latest
     # then restart whatever started the container, e.g.:
     docker compose up -d --force-recreate hermes-agent
     ...
   Notes:
     • If you pinned a specific tag (e.g. ``:v0.14.0``) the ``:latest`` tag
       won't move your container — pull the newer tag you actually want, ...
     • Your config and session history live under ``$HERMES_HOME`` (``/opt/data``
       in the container, typically bind-mounted from the host) and persist
       across image upgrades — re-pulling doesn't lose any state.
   ```
   - 1. 👀 สังเกต `doesn't apply inside the Docker container`: ปฏิเสธ
   - 2. 👀 สังเกต `persist
    across image upgrades`: ข้อมูลใน /opt/data อยู่รอดเมื่อเปลี่ยน image
   📋 แปะผลนี้
6. **ถ้า error:** ถ้าเริ่มดาวน์โหลดอะไร = กด Ctrl+C แล้วแปะผลกลับมา (ไม่ควรเกิด)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes update
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes update** (เช็กว่า install แบบไหน): method = docker → format_docker_update_message() (hermes_cli/config.py:376)
   - ⑥ **hermes update → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 9: backup แบบ zip ด้วย hermes backup 📋

1. **ทำไปเพื่ออะไร:** ได้ไฟล์ zip ของข้อมูล Hermes ทั้งหมด ทำได้ขณะ Hermes วิ่งอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes backup -o /opt/data/backups/manual/lesson26-before.zip
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันใน container ที่วิ่งอยู่ (บท 15) ผ่าน shim เป็น user hermes (บท 22) · `backup` = `run_backup()` (`hermes_cli/backup.py:497`) · `-o` = ที่เก็บ zip **path ฝั่ง container** (`/opt/data/backups/...` = `hermes-data\backups\...` บน D:) ไม่ใส่ = `~/hermes-backup-<เวลา>.zip` · เก็บใต้ `backups/` เพราะโฟลเดอร์นี้ถูกข้ามตอน backup ครั้งต่อไป (ไม่ซ้อน zip ใน zip: `_EXCLUDED_DIRS` `:86-91`) · `installs/` (`_EXCLUDED_ROOT_DIRS` `:108`) และ `cache/scratch/` (กติกา cache `:134`) ถูกข้ามเพราะดาวน์โหลดใหม่ได้ · `logs/` ไม่ถูกข้าม · ไฟล์ SQLite (state.db) ถูกคัดลอกแบบปลอดภัยแม้ gateway กำลังเขียน (`_safe_copy_db()` `hermes_cli/backup_sqlite.py:158`) · **zip นี้มี `.env` (API key) อยู่ด้วย ห้ามแชร์หรืออัปโหลด** (docs `backup-and-transfer.md:18`) · เปลี่ยนอะไร: ไฟล์ zip ใหม่ใน `hermes-data\backups\manual\`
5. **ผลที่ควรเห็น:** จำนวนไฟล์และขนาดของคุณจะมากกว่า (มี session จากบท 23-24)
   ```text
   Scanning ~/. ...
   Backing up 362 files ...
   
   Backup complete: /opt/data/backups/manual/lesson26-before.zip
     Files:       362
     Original:    3.6 MB
     Compressed:  1.1 MB
     Time:        0.6s
   
     Excluded directories:
       backups/
       cache/scratch/
       installs/
   
   Restore with: hermes import lesson26-before.zip
   ```
   - 1. 👀 สังเกต `Backup complete: /opt/data/backups/manual/lesson26-before.zip`: path ฝั่ง container
   - 2. 👀 สังเกต `backups/`: โฟลเดอร์ที่ไม่ถูกเก็บ
   - 3. 👀 สังเกต `Restore with: hermes import lesson26-before.zip`: วิธีคืนค่า (ทำในส่วนทดลอง)
   📋 แปะผลนี้
6. **ถ้า error:** `Error: ... backup in progress` = มี backup อื่นวิ่งอยู่ รอแล้วรันใหม่ · `Backup incomplete` = แปะบรรทัด `could not be added` กลับมา · undo: ลบไฟล์ zip
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\backups\...zip
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\backups\...zip** (เขียน zip): สแกน /opt/data (ข้าม backups/, installs/, cache/scratch/) → state.db คัดลอกแบบ SQLite backup → zip
   - ⑥ **hermes-data\backups\...zip → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 10: สร้างตู้เซฟนอก hermes-data

1. **ทำไปเพื่ออะไร:** backup ที่อยู่ในโฟลเดอร์เดียวกับข้อมูล หายพร้อมกันได้ จึงต้องมีที่เก็บแยก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\backups
   ```
4. **อธิบาย:** `mkdir` = สร้างโฟลเดอร์ (บท 02) · `D:\hermes-learn\backups` เป็นโฟลเดอร์ใหม่ของคอร์ส อยู่นอก repo จึงไม่ขึ้น GitHub · ของจริงควรเก็บอีกชุดนอกเครื่องด้วย (USB/คลาวด์ส่วนตัวที่เข้ารหัส) เพราะมี key · เปลี่ยนอะไร: โฟลเดอร์ใหม่
5. **ผลที่ควรเห็น:** 
   ```text
   (ไม่มีข้อความ ถ้าสำเร็จ)
   ```
6. **ถ้า error:** `A subdirectory or file ... already exists.` = มีแล้ว ไปต่อได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\backups
   - ① **CMD (cmd.exe) → D:\hermes-learn\backups** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\backups

#### ขั้นที่ 11: คัดลอก zip ไปตู้เซฟ

1. **ทำไปเพื่ออะไร:** มี backup อยู่นอก hermes-data
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   copy D:\hermes-learn\hermes-data\backups\manual\lesson26-before.zip D:\hermes-learn\backups\
   ```
4. **อธิบาย:** `copy ต้นทาง ปลายทาง\` = คัดลอกไฟล์ (คำสั่ง CMD) · ปลายทางลงท้าย `\` = ใส่ในโฟลเดอร์นั้นด้วยชื่อเดิม · ไฟล์บน D: คือไฟล์เดียวกับที่ container เขียน (bind mount) จึงคัดลอกจาก Windows ได้เลย · เปลี่ยนอะไร: `backups\lesson26-before.zip`
5. **ผลที่ควรเห็น:** 
   ```text
           1 file(s) copied.
   ```
6. **ถ้า error:** `The system cannot find the file specified.` = ขั้นที่ 9 ไม่สำเร็จ หรือพิมพ์ชื่อผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\backups\...zip → D:\hermes-learn\backups
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (copy): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\backups\...zip** (อ่าน zip ผ่าน bind mount): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)
   - ③ **hermes-data\backups\...zip → D:\hermes-learn\backups** (เขียนสำเนา): hermes-data\backups\...zip → D:\hermes-learn\backups

#### ขั้นที่ 12: ส่องใน zip ว่ามีไฟล์สำคัญครบ 📋

1. **ทำไปเพื่ออะไร:** backup ที่ไม่เคยเปิดตรวจ = ยังไม่รู้ว่าใช้ได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   tar -tf D:\hermes-learn\backups\lesson26-before.zip | findstr /x "state.db config.yaml .env SOUL.md"
   ```
4. **อธิบาย:** `tar` = โปรแกรมจัดการไฟล์รวม มีมากับ Windows 10/11 อ่าน zip ได้ · `-t` = แสดงรายชื่อข้างใน (ไม่แตก) · `-f <ไฟล์>` = ไฟล์ที่จะอ่าน · `| findstr /x "a b c"` = เอาเฉพาะบรรทัดที่**ตรงทั้งบรรทัด**กับคำใดคำหนึ่ง (ช่องว่างในเครื่องหมายคำพูด = หรือ) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 4 บรรทัด ลำดับอาจต่าง
   ```text
   SOUL.md
   .env
   state.db
   config.yaml
   (cloud ใช้ unzip -l ได้ 4 ชื่อเดียวกัน · ลำดับของ tar อาจต่าง)
   ```
   - 1. 👀 สังเกต `state.db`: ประวัติแชต (บท 23)
   - 2. 👀 สังเกต `.env`: มี key อยู่ในนี้ด้วย
   📋 แปะผลนี้
6. **ถ้า error:** `'tar' is not recognized` = Windows เก่า ใช้ File Explorer ดับเบิลคลิก zip ดูแทน · ไม่มี `state.db` = backup ไม่สมบูรณ์ แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → tar.exe (Windows) → D:\hermes-learn\backups
   - ① **CMD (cmd.exe) → tar.exe (Windows)** (tar -tf | findstr): CMD (cmd.exe) → tar.exe (Windows)
   - ② **tar.exe (Windows) → D:\hermes-learn\backups** (อ่านสารบัญของ zip): tar.exe (Windows) → D:\hermes-learn\backups

#### ขั้นที่ 13: หยุด Hermes ก่อนคัดลอกทั้งโฟลเดอร์

1. **ทำไปเพื่ออะไร:** คัดลอกไฟล์ฐานข้อมูลขณะโปรแกรมเขียนอยู่อาจได้ไฟล์เพี้ยน ต้องหยุดก่อน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose stop
   ```
4. **อธิบาย:** ต่างจาก `hermes backup` ที่คัดลอก SQLite อย่างระวังได้ขณะวิ่ง การคัดลอกด้วยเครื่องมือของ Windows ไม่รู้จัก SQLite จึงต้องหยุด (state.db มีไฟล์คู่ `-wal`/`-shm` ที่ต้องตรงกัน) · เปลี่ยนอะไร: container หยุด, dashboard ปิด
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Stopping
    Container hermes-learn-hermes-1 Stopped
   ```
6. **ถ้า error:** undo: `docker compose start`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งหยุด): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (SIGTERM → ปิดไฟล์ทั้งหมด): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 14: คัดลอกทั้ง hermes-data ด้วย robocopy 📋

1. **ทำไปเพื่ออะไร:** ได้สำเนาครบทุกไฟล์ (รวม `installs/` ที่ zip ข้าม) ไว้ย้อนทั้งโฟลเดอร์ได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   robocopy D:\hermes-learn\hermes-data D:\hermes-learn\backups\hermes-data-lesson26 /E /XF *.sock /R:1 /W:1
   ```
4. **อธิบาย:** `robocopy ต้นทาง ปลายทาง` = เครื่องมือคัดลอกโฟลเดอร์ของ Windows (ทนกว่า `copy`/`xcopy`) · `/E` = รวมโฟลเดอร์ย่อยทุกชั้น แม้ว่าง · `/XF *.sock` = ข้ามไฟล์ที่ลงท้าย `.sock` (`gateway.sock` คือ unix socket ที่ gateway เปิดไว้ตอนวิ่ง ค้างอยู่หลัง stop Windows อ่านมันไม่ได้ และ gateway สร้างใหม่ทุกครั้งที่เริ่ม จึงไม่ต้อง backup) · `/R:1 /W:1` = ถ้าไฟล์ไหนคัดลอกไม่ได้ ลองซ้ำ 1 ครั้งหลังรอ 1 วินาที (ค่าเริ่มต้นลองซ้ำ 1,000,000 ครั้ง ครั้งละ 30 วินาที หน้าต่างจะดูเหมือนค้าง) · ปลายทางยังไม่มี robocopy สร้างให้ · ตารางท้ายบอกจำนวนที่คัดลอก ต้องดูคอลัมน์ `FAILED` = 0 · เปลี่ยนอะไร: โฟลเดอร์ใหม่ใน `backups`
5. **ผลที่ควรเห็น:** ตัวเลขของคุณจะต่าง · ถ้ามี path ยาวมากใน `installs\` robocopy จัดการได้ (ต่างจาก `copy`)
   ```text
   -------------------------------------------------------------------------------
      ROBOCOPY     ::     Robust File Copy for Windows
   -------------------------------------------------------------------------------
     Source : D:\hermes-learn\hermes-data\
       Dest : D:\hermes-learn\backups\hermes-data-lesson26\
      Files : *.*
    Options : *.* /S /E /DCOPY:DA /COPY:DAT /R:1 /W:1
   
     Exc Files : *.sock
   (… รายชื่อไฟล์ …)
   ------------------------------------------------------------------------------
                  Total    Copied   Skipped  Mismatch    FAILED    Extras
       Dirs :       133       132         1         0         0         0
      Files :       377       377         0         0         0         0
      Bytes :     6.5 m     6.5 m         0         0         0         0
   (ตัวอย่างรูปแบบ robocopy · ตัวเลขมาจาก cloud ที่ใช้ cp -a: 133 โฟลเดอร์, 377 ไฟล์, 6.5 MB)
   ```
   - 1. 👀 สังเกต `Files :       377       377`: Total = Copied
   - 2. 👀 สังเกต `FAILED`: คอลัมน์นี้ต้องเป็น 0
   📋 แปะผลนี้
6. **ถ้า error:** `ERROR 1920 (0x00000780) ... gateway.sock The file cannot be accessed by the system.` ตามด้วย `Waiting 30 seconds... Retrying...` = ลืม `/XF *.sock` (เจอจริงบน Windows 2026-12-11) กด Ctrl+C แล้วรันคำสั่งเต็มใหม่ ไฟล์ที่คัดลอกแล้วจะถูกข้าม · `ERROR 32 ... being used by another process` = Hermes ยังวิ่ง ทำขั้นที่ 13 ก่อน · `FAILED` ไม่ใช่ 0 = แปะตารางท้ายกลับมา · undo: `rmdir /s /q D:\hermes-learn\backups\hermes-data-lesson26` (ลบสำเนาเท่านั้น ระวังพิมพ์ path ให้ถูก)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → robocopy (Windows) → hermes-data ↔ /opt/data (bind) → D:\hermes-learn\backups
   - ① **CMD (cmd.exe) → robocopy (Windows)** (robocopy /E): CMD (cmd.exe) → robocopy (Windows)
   - ② **robocopy (Windows) → hermes-data ↔ /opt/data (bind)** (อ่านทุกไฟล์บน D:): container หยุดแล้ว ไม่มีใครเขียน
   - ③ **robocopy (Windows) → D:\hermes-learn\backups** (เขียนสำเนาทั้งโฟลเดอร์): backup มีสองแบบ: zip ของ Hermes (เล็ก ทำขณะวิ่งได้ ข้ามของที่โหลดใหม่ได้) กับสำเนาทั้งโฟลเดอร์ (ครบทุกไฟล์ แต่ต้องหยุดก่อน) ใช้คู่กันดีที่สุด · *เปรียบเทียบ:* เหมือนถ่ายรูปเอกสารสำคัญเก็บในมือถือ (zip) กับยกตู้เอกสารทั้งตู้ไปเก็บอีกห้อง (robocopy)

#### ขั้นที่ 15: อ่านรหัสออกของ robocopy 📋

1. **ทำไปเพื่ออะไร:** robocopy ใช้รหัสออกต่างจากโปรแกรมทั่วไป ต้องอ่านให้เป็น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   echo %ERRORLEVEL%
   ```
4. **อธิบาย:** `%ERRORLEVEL%` = รหัสออกของคำสั่งก่อนหน้า (บท 22) · **robocopy: 0 = ไม่มีอะไรต้องคัดลอก, 1 = คัดลอกสำเร็จ, 2-7 = สำเร็จแต่มีไฟล์เกิน/ต่าง, 8 ขึ้นไป = มีไฟล์ล้มเหลว** (ต่างจากโปรแกรมทั่วไปที่ 0 = สำเร็จ) · ต้องรันทันทีหลังขั้นที่ 14 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** รันครั้งแรกควรได้ 1 (ถ้ารันซ้ำโดยไม่มีอะไรเปลี่ยนจะได้ 0)
   ```text
   1
   ```
   📋 แปะผลนี้
6. **ถ้า error:** 8 ขึ้นไป = แปะตารางของขั้นที่ 14 กลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (อ่านตัวแปร ERRORLEVEL): CMD จำรหัสออกของคำสั่งล่าสุด

#### ขั้นที่ 16: เริ่ม Hermes ตัวจริงกลับมา

1. **ทำไปเพื่ออะไร:** backup เสร็จแล้ว ให้ Hermes กลับมาทำงาน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose start
   ```
4. **อธิบาย:** เหมือนขั้นที่ 3 · เปลี่ยนอะไร: container วิ่ง
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** undo: `docker compose stop`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งเริ่ม): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (start): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 17: สร้างโฟลเดอร์ project ทดลอง

1. **ทำไปเพื่ออะไร:** ซ้อมอัปเดต/ย้อนรุ่นกับ Hermes ตัวที่สองที่ทิ้งได้ ไม่แตะของจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab26
   ```
4. **อธิบาย:** `mkdir lab26` = สร้าง `D:\hermes-learn\hermes-docker\lab26` (path สัมพัทธ์ บท 02) · ทำไมไม่ซ้อมกับของจริง: (1) คอร์สปักหมุด v0.23.6 ซึ่งเป็นรุ่นล่าสุดที่มี tag อยู่แล้ว (2) การเปลี่ยนรุ่นของจริงต้องถามก่อนตามกติกาคอร์ส (3) ย้อนรุ่นกับข้อมูลจริงเสี่ยง · เปลี่ยนอะไร: โฟลเดอร์ใหม่
5. **ผลที่ควรเห็น:** 
   ```text
   (ไม่มีข้อความ ถ้าสำเร็จ)
   ```
6. **ถ้า error:** `already exists` = มีแล้ว ไปต่อได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-docker\lab26
   - ① **CMD (cmd.exe) → hermes-docker\lab26** (สร้างโฟลเดอร์): CMD (cmd.exe) → hermes-docker\lab26

#### ขั้นที่ 18: เข้าโฟลเดอร์ lab26

1. **ทำไปเพื่ออะไร:** ต่อจากนี้ `docker compose` จะหมายถึง project ทดลอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd lab26
   ```
4. **อธิบาย:** `cd lab26` = เข้าโฟลเดอร์ย่อย (ไดรฟ์เดิม ไม่ต้อง `/d`) · **สำคัญ:** compose หา `compose.yaml` ในโฟลเดอร์ปัจจุบัน อยู่ที่นี่ = project `hermes-trial` อยู่ที่ `hermes-docker` = Hermes ตัวจริง ดู prompt ทุกครั้งก่อนพิมพ์ · เปลี่ยนอะไร: ตำแหน่งของหน้าต่าง
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-docker\lab26>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ทำขั้นที่ 17 ก่อน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-docker\lab26
   - ① **CMD (cmd.exe) → hermes-docker\lab26** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → hermes-docker\lab26

#### ขั้นที่ 19: หา digest ของรุ่นเก่า v0.23.5 📋

1. **ทำไปเพื่ออะไร:** รู้วิธีหา digest ของ tag ใด ๆ ก่อนเขียนลง .env (ไม่ต้องเดา)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker buildx imagetools inspect nousresearch/hermes-agent:v0.23.5
   ```
4. **อธิบาย:** `docker buildx imagetools inspect <image:tag>` = ถาม Docker Hub ว่า tag นี้ชี้ไปที่ digest ไหน โดยไม่ดาวน์โหลด image (buildx มากับ Docker Desktop) · บรรทัด `Digest:` บนสุดคือ digest ของ**รายการหลาย platform** (manifest list) ใช้ค่านี้ใน `.env` · ใต้ `Manifests:` เป็น digest แยกต่อ platform ไม่ต้องใช้ · เปลี่ยนอะไร: ไม่เปลี่ยน (อ่านอย่างเดียว)
5. **ผลที่ควรเห็น:** 
   ```text
   Name:      docker.io/nousresearch/hermes-agent:v0.23.5
   MediaType: application/vnd.docker.distribution.manifest.list.v2+json
   Digest:    sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854
   
   Manifests:
     Name:      docker.io/nousresearch/hermes-agent:v0.23.5@sha256:e02c561e…
     Platform:  linux/amd64
     ...
   (ตัด)
   ```
   - 1. 👀 สังเกต `Digest:    sha256:bc79a80f`: ค่าที่ใส่ใน .env
   📋 แปะผลนี้
6. **ถ้า error:** `not found` = tag ไม่มี พิมพ์ผิด · `docker: 'buildx' is not a docker command` = แปะกลับมา ใช้ digest ในขั้นถัดไปได้เลย
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker buildx imagetools → Docker Hub (nousresearch/hermes-agent)
   - ① **CMD (cmd.exe) → docker buildx imagetools** (inspect): CMD (cmd.exe) → docker buildx imagetools
   - ② **docker buildx imagetools → Docker Hub (nousresearch/hermes-agent)** (ถามว่า tag ชี้ไปไหน): tag เป็นป้ายที่ย้ายได้ digest เป็นลายนิ้วมือของเนื้อ image การจดทั้งคู่ทำให้รู้ว่าใช้รุ่นไหนและได้ของเดิมเป๊ะทุกครั้ง · *เปรียบเทียบ:* เหมือนป้ายชื่อรุ่นบนกล่อง กับเลขซีเรียลที่สลักในเครื่อง
   - ③ **Docker Hub (nousresearch/hermes-agent) → CMD (cmd.exe)** (ตอบ digest): Docker Hub (nousresearch/hermes-agent) → CMD (cmd.exe)

#### ขั้นที่ 20: เขียน lab26\.env (v1: รุ่นเก่า)

1. **ทำไปเพื่ออะไร:** บอก project ทดลองให้เริ่มที่รุ่นเก่ากว่าของจริงหนึ่งรุ่น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code .env
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab26\.env` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```ini
   # .env ของ project ทดลอง (บท 26) อยู่ที่ D:\hermes-learn\hermes-docker\lab26\.env
   # รุ่นเก่ากว่าของจริงหนึ่งรุ่น เพื่อซ้อมอัปเดต
   HERMES_IMAGE=nousresearch/hermes-agent:v0.23.5@sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# ...` | comment | - |
   | 3 | `HERMES_IMAGE=...:v0.23.5@sha256:bc79...` | image ที่จะใช้: tag + digest จากขั้นที่ 19 | compose แทนค่า `${HERMES_IMAGE}` ใน compose.yaml ทดลอง · ไม่มี `HERMES_DATA` เพราะใช้ path สัมพัทธ์ `./data` |

4. **อธิบาย:** `code .env` = สร้าง/เปิดไฟล์ใน VS Code (ถ้า VS Code ถามว่าสร้างไฟล์ใหม่ไหม ตอบ Yes) วางทั้งไฟล์ แล้ว Ctrl+S · ไฟล์นี้ไม่มี secret · เปลี่ยนอะไร: `lab26\.env` ใหม่
5. **ผลที่ควรเห็น:** กล่อง 22 ตรวจ
6. **ถ้า error:** VS Code บันทึกเป็น `.env.txt` = เปลี่ยนชื่อใน File Explorer (เปิดแสดงนามสกุลไฟล์ก่อน)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab26\.env (HERMES_IMAGE)
   - ① **CMD (cmd.exe) → VS Code** (เปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab26\.env (HERMES_IMAGE)** (วาง v1 แล้วบันทึก): VS Code → lab26\.env (HERMES_IMAGE)

#### ขั้นที่ 21: เขียน lab26\compose.yaml

1. **ทำไปเพื่ออะไร:** สร้าง Hermes ตัวที่สองที่ชื่อ project และโฟลเดอร์ข้อมูลไม่ชนกับของจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code compose.yaml
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab26\compose.yaml` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```yaml
   # compose.yaml ของ project ทดลอง (บท 26)
   # อยู่ที่ D:\hermes-learn\hermes-docker\lab26\compose.yaml
   name: hermes-trial

   services:
     hermes:
       image: ${HERMES_IMAGE:?set HERMES_IMAGE in .env}
       command: ["gateway", "run"]
       volumes:
         - ./data:/opt/data
       environment:
         HERMES_TIMEZONE: Asia/Bangkok
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 3 | `name: hermes-trial` | ชื่อ project ใหม่ = container ชื่อ `hermes-trial-hermes-1` network แยก | ไม่ชนกับ `hermes-learn` ของจริง (บท 20) |
   | 7 | `image: ${HERMES_IMAGE:?...}` | เอา image จาก `lab26\.env` | เปลี่ยนรุ่น = แก้ .env บรรทัดเดียว |
   | 8 | `command: ["gateway", "run"]` | เหมือนของจริง | บท 20 |
   | 9-10 | `volumes: - ./data:/opt/data` | `./data` = `lab26\data` (path สัมพัทธ์จากโฟลเดอร์ของ compose.yaml) ยังไม่มี Docker สร้างให้ | ข้อมูลทดลองแยกจาก `hermes-data` ตัวจริงโดยสิ้นเชิง |
   | 11-12 | `environment: HERMES_TIMEZONE` | เหมือนของจริง | บท 20 |

4. **อธิบาย:** ไม่มี `restart:` (ไม่ให้เปิดเองหลังรีบูต), ไม่มี `ports:` (ไม่เปิด dashboard), ไม่มี `logging:` (ทิ้งได้) · ไม่ตั้ง provider/key จึงไม่มีค่าใช้จ่าย · เปลี่ยนอะไร: `lab26\compose.yaml` ใหม่
5. **ผลที่ควรเห็น:** กล่องถัดไปตรวจ
6. **ถ้า error:** undo: ลบโฟลเดอร์ lab26 ทั้งโฟลเดอร์ตอนท้าย
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab26\compose.yaml
   - ① **CMD (cmd.exe) → VS Code** (เปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab26\compose.yaml** (วางแล้วบันทึก): VS Code → lab26\compose.yaml

#### ขั้นที่ 22: ตรวจ project ทดลอง 📋

1. **ทำไปเพื่ออะไร:** เช็กชื่อ project, image และ path ข้อมูลก่อนบูต
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose config
   ```
4. **อธิบาย:** บท 12 · ดู 3 จุด: `name: hermes-trial`, `image: ...v0.23.5@sha256:bc79...`, `source: D:\hermes-learn\hermes-docker\lab26\data` (ไม่ใช่ `hermes-data`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** cloud แสดง path Linux ของ Windows จะเป็น `D:\...\lab26\data`
   ```text
   name: hermes-trial
   services:
     hermes:
       command:
         - gateway
         - run
       environment:
         HERMES_TIMEZONE: Asia/Bangkok
       image: nousresearch/hermes-agent:v0.23.5@sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854
       networks:
         default: null
       volumes:
         - type: bind
           source: D:\hermes-learn\hermes-docker\lab26\data
           target: /opt/data
           bind: {}
   networks:
     default:
       name: hermes-trial_default
   ```
   - 1. 👀 สังเกต `name: hermes-trial`: project ทดลอง
   - 2. 👀 สังเกต `v0.23.5@sha256:bc79`: รุ่นเก่า
   - 3. 👀 สังเกต `lab26\data`: ข้อมูลทดลอง ไม่ใช่ hermes-data
   📋 แปะผลนี้
6. **ถ้า error:** `name: hermes-learn` = อยู่ผิดโฟลเดอร์ `cd lab26` ก่อน · `set HERMES_IMAGE in .env` = .env ไม่ถูกอ่าน (ชื่อไฟล์ผิด)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → lab26\compose.yaml → lab26\.env (HERMES_IMAGE)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (config): CMD (cmd.exe) → docker compose (project hermes-trial)
   - ② **docker compose (project hermes-trial) → lab26\compose.yaml** (อ่าน compose.yaml): docker compose (project hermes-trial) → lab26\compose.yaml
   - ③ **docker compose (project hermes-trial) → lab26\.env (HERMES_IMAGE)** (แทนค่า HERMES_IMAGE): docker compose (project hermes-trial) → lab26\.env (HERMES_IMAGE)
   - ④ **lab26\.env (HERMES_IMAGE) → CMD (cmd.exe)** (แสดงผล): lab26\.env (HERMES_IMAGE) → CMD (cmd.exe)

#### ขั้นที่ 23: บูต Hermes ทดลอง (v0.23.5)

1. **ทำไปเพื่ออะไร:** ดาวน์โหลดรุ่นเก่าแล้วบูตบนโฟลเดอร์ข้อมูลว่าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** image ยังไม่มีในเครื่อง compose จึงดึงก่อน (เหมือน `pull`) · layer ที่ซ้ำกับ v0.23.6 ขึ้น `Already exists` ไม่ต้องโหลดซ้ำ (บท 10) · ดาวน์โหลดราว 1.1 GB และกินดิสก์อีกราว 4.6 GB จนกว่าจะลบในขั้นที่ 47 · บูตแรกสร้าง `lab26\data` และ `config.yaml` แบบรุ่น 0.23.5 (บท 21) · เปลี่ยนอะไร: image ใหม่, container + network `hermes-trial`, โฟลเดอร์ `lab26\data`
5. **ผลที่ควรเห็น:** รอจน `Started` แล้วอีกราว 45 วินาที
   ```text
    Image nousresearch/hermes-agent:v0.23.5@sha256:bc79a80f… Pulling
    d27d22031241 Pulling fs layer
    ...
    e401380cfa10 Already exists
    ... (39 layer: 9 ตัว Already exists เพราะซ้ำกับ v0.23.6, ที่เหลือดาวน์โหลด ~1.15 GB)
    Image nousresearch/hermes-agent:v0.23.5@sha256:bc79a80f… Pulled
    Network hermes-trial_default Created
    Container hermes-trial-hermes-1 Created
    Container hermes-trial-hermes-1 Started
   ```
   - 1. 👀 สังเกต `Already exists`: layer ที่ใช้ร่วมกับ v0.23.6
6. **ถ้า error:** `no space left on device` = ดิสก์ D: ไม่พอ (บท 16 `docker system df`) · undo: `docker compose down`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → Docker Hub (nousresearch/hermes-agent) → image ในเครื่อง (v0.23.5 / v0.23.6) → lab26\data ↔ /opt/data (ของทดลอง)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (up -d): CMD (cmd.exe) → docker compose (project hermes-trial)
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (ขอ image ที่ยังไม่มี): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → Docker Hub (nousresearch/hermes-agent)** (ดึง layer ที่ขาด): 9 จาก 39 layer มีแล้ว
   - ④ **Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)** (เก็บ image v0.23.5): Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)
   - ⑤ **Docker Engine (WSL2) → lab26\data ↔ /opt/data (ของทดลอง)** (สร้าง container บูตบน lab26\data): stage2 สร้างไฟล์เริ่มต้น (บท 21)

#### ขั้นที่ 24: ยืนยันรุ่นของ Hermes ทดลอง 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าเป็นคนละรุ่นกับของจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes --version
   ```
4. **อธิบาย:** อยู่ใน `lab26` จึงหมายถึง container `hermes-trial-hermes-1` ไม่ใช่ Hermes ตัวจริง · `a428f534` = commit ของ v0.23.5 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   Hermes Agent v0.23.5 (2026.9.24) · upstream a428f534
   Install directory: /opt/hermes
   Install method: docker
   Python: 3.14.9
   OpenAI SDK: 2.54.0
   ```
   - 1. 👀 สังเกต `v0.23.5`: รุ่นเก่า
   - 2. 👀 สังเกต `upstream a428f534`: คนละ commit กับของจริง
   📋 แปะผลนี้
6. **ถ้า error:** `service "hermes" is not running` = รอแล้วลองใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (พิมพ์คำสั่ง): อยู่ที่ `lab26` → project `hermes-trial`
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (exec เข้า container ทดลอง): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลกลับมาที่จอ): พิมพ์รุ่นจาก image v0.23.5

#### ขั้นที่ 25: อ่านเลขรุ่นของแบบฟอร์ม config 📋

1. **ทำไปเพื่ออะไร:** รู้จัก `_config_version` ตัวเลขที่บอกว่า config.yaml เป็นแบบฟอร์มรุ่นไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get _config_version
   ```
4. **อธิบาย:** อยู่ใน `lab26` จึงหมายถึง container `hermes-trial-hermes-1` ไม่ใช่ Hermes ตัวจริง · `_config_version` = เลขรุ่นของโครง config.yaml (schema) อยู่บรรทัดบน ๆ ของไฟล์ · รุ่นโปรแกรม 0.23.5 ใช้ 54 ส่วน 0.23.6 ใช้ 56 (`"_config_version": 56` `hermes_cli/config_defaults.py:2663`) · ตัวเลขนี้คือสิ่งที่ทำให้อัปเดตต้องมี migration · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   54
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ได้ค่าอื่น = แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → lab26\data ↔ /opt/data (ของทดลอง)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (พิมพ์คำสั่ง): อยู่ที่ `lab26` → project `hermes-trial`
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (exec เข้า container ทดลอง): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → lab26\data ↔ /opt/data (ของทดลอง)** (อ่าน config.yaml): โปรแกรมกับไฟล์ตั้งค่ามีเลขรุ่นแยกกัน เมื่อโปรแกรมรุ่นใหม่ต้องการช่องใหม่ในแบบฟอร์ม มันจะเพิ่มเลขรุ่นของแบบฟอร์ม แล้วแปลงไฟล์เก่าให้ตอนเริ่ม · *เปรียบเทียบ:* เหมือนแบบฟอร์มราชการที่มีเลขแก้ไขมุมกระดาษ
   - ⑥ **lab26\data ↔ /opt/data (ของทดลอง) → CMD (cmd.exe)** (ผลกลับมาที่จอ): lab26\data ↔ /opt/data (ของทดลอง) → CMD (cmd.exe)

#### ขั้นที่ 26: ทำเครื่องหมายไว้ในข้อมูล

1. **ทำไปเพื่ออะไร:** มีค่าที่เราตั้งเองไว้ตรวจว่าข้อมูลรอดการอัปเดตและการคืนค่า
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config set agent.max_turns 77
   ```
4. **อธิบาย:** อยู่ใน `lab26` จึงหมายถึง container `hermes-trial-hermes-1` ไม่ใช่ Hermes ตัวจริง · `agent.max_turns` = เพดานรอบของ agent (บท 24 เห็นเป็น `api_calls=…/500`) ตั้งเป็น 77 ให้จำง่าย · ไม่มีผลอะไรเพราะ Hermes ทดลองไม่มี model · เปลี่ยนอะไร: `lab26\data\config.yaml`
5. **ผลที่ควรเห็น:** 
   ```text
   ✓ Set agent.max_turns = 77 in /opt/data/config.yaml
   ```
6. **ถ้า error:** undo: ไม่ต้อง (ข้อมูลทดลอง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → lab26\data ↔ /opt/data (ของทดลอง)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (พิมพ์คำสั่ง): อยู่ที่ `lab26` → project `hermes-trial`
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (exec เข้า container ทดลอง): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → lab26\data ↔ /opt/data (ของทดลอง)** (เขียน config.yaml): agent:
  max_turns: 77
   - ⑥ **lab26\data ↔ /opt/data (ของทดลอง) → CMD (cmd.exe)** (ผลกลับมาที่จอ): lab26\data ↔ /opt/data (ของทดลอง) → CMD (cmd.exe)

#### ขั้นที่ 27: backup ก่อนอัปเดต (จุดย้อนกลับ)

1. **ทำไปเพื่ออะไร:** ก่อนเปลี่ยนรุ่นทุกครั้งต้องมี backup ที่ทำด้วยรุ่นเดิม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes backup -o /opt/data/backups/before-update.zip
   ```
4. **อธิบาย:** อยู่ใน `lab26` จึงหมายถึง container `hermes-trial-hermes-1` ไม่ใช่ Hermes ตัวจริง · เหมือนขั้นที่ 9 · zip นี้เก็บ config.yaml ที่ยังเป็นแบบฟอร์ม 54 + max_turns 77 · เปลี่ยนอะไร: `lab26\data\backups\before-update.zip`
5. **ผลที่ควรเห็น:** 
   ```text
   Scanning ~/. ...
   Backing up 349 files ...
   
   Backup complete: /opt/data/backups/before-update.zip
     Files:       349
     Original:    3.3 MB
     Compressed:  1.1 MB
     Time:        0.6s
     ...
   Restore with: hermes import before-update.zip
   ```
6. **ถ้า error:** undo: ลบไฟล์ zip
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes backup (run_backup)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (พิมพ์คำสั่ง): อยู่ที่ `lab26` → project `hermes-trial`
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (exec เข้า container ทดลอง): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes backup (run_backup)** (zip ทั้ง /opt/data): config.yaml (_config_version 54, max_turns 77), state.db, .env, ... → before-update.zip
   - ⑥ **hermes backup (run_backup) → CMD (cmd.exe)** (ผลกลับมาที่จอ): hermes backup (run_backup) → CMD (cmd.exe)

#### ขั้นที่ 28: แก้ lab26\.env (v2: อัปเดตเป็น v0.23.6)

1. **ทำไปเพื่ออะไร:** อัปเดต = เปลี่ยน tag และ digest ในบรรทัดเดียว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code .env
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab26\.env` (v2) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```ini
   # .env ของ project ทดลอง (บท 26) อยู่ที่ D:\hermes-learn\hermes-docker\lab26\.env
   # อัปเดตเป็นรุ่นที่คอร์สปักหมุด
   HERMES_IMAGE=nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 2 | `# อัปเดตเป็นรุ่นที่คอร์สปักหมุด` | comment ใหม่ | - |
   | 3 | `HERMES_IMAGE=...:v0.23.6@sha256:0baca7f8...` | รุ่นใหม่: tag + digest เดียวกับ `hermes-docker\.env` | หา digest ด้วยวิธีขั้นที่ 19 |

   **ส่วนที่เปลี่ยน:**
   ```diff
     # .env ของ project ทดลอง (บท 26) อยู่ที่ D:\hermes-learn\hermes-docker\lab26\.env
   - # รุ่นเก่ากว่าของจริงหนึ่งรุ่น เพื่อซ้อมอัปเดต
   + # อัปเดตเป็นรุ่นที่คอร์สปักหมุด
   - HERMES_IMAGE=nousresearch/hermes-agent:v0.23.5@sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854
   + HERMES_IMAGE=nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** เปลี่ยน 2 บรรทัด: comment และ `HERMES_IMAGE` (tag `v0.23.5` → `v0.23.6`, digest `bc79a80f…` → `0baca7f8…`) · ต้องเปลี่ยน**ทั้ง tag และ digest** ถ้าเปลี่ยนแค่ tag Docker ยังใช้ digest เดิม (digest ชนะ)

4. **อธิบาย:** Ctrl+A วางทั้งไฟล์ Ctrl+S · เปลี่ยนอะไร: `lab26\.env` (ยังไม่มีผลจนกว่าจะ `up -d`)
5. **ผลที่ควรเห็น:** 
6. **ถ้า error:** undo: วาง v1 กลับ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab26\.env (HERMES_IMAGE)
   - ① **CMD (cmd.exe) → VS Code** (เปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab26\.env (HERMES_IMAGE)** (วาง v2 แล้วบันทึก): VS Code → lab26\.env (HERMES_IMAGE)

#### ขั้นที่ 29: ดึง image รุ่นใหม่ก่อน

1. **ทำไปเพื่ออะไร:** ดาวน์โหลดก่อนสร้าง container ใหม่ ช่วงที่ Hermes หยุดจะสั้นลง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose pull
   ```
4. **อธิบาย:** `pull` = ดึง image ตาม compose.yaml + .env ปัจจุบัน (บท 11) · v0.23.6 มีในเครื่องแล้ว (ของจริงใช้อยู่) จึงเสร็จทันที · ถ้าเป็นรุ่นใหม่จริงจะเห็นการดาวน์โหลด layer · container เดิมยังวิ่งรุ่นเก่าอยู่ · เปลี่ยนอะไร: image ในเครื่อง (ถ้ายังไม่มี)
5. **ผลที่ควรเห็น:** 
   ```text
    Image nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8… Pulling
    Image nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8… Pulled
   ```
6. **ถ้า error:** `manifest unknown` = tag หรือ digest พิมพ์ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (pull): CMD (cmd.exe) → docker compose (project hermes-trial)
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (ขอ image ตาม .env v2): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)** (มีแล้ว): Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)

#### ขั้นที่ 30: สร้าง container ใหม่ด้วยรุ่นใหม่ 📋

1. **ทำไปเพื่ออะไร:** ขั้นที่เปลี่ยนรุ่นจริง: ลบ container เก่า สร้างใหม่จาก image ใหม่ บนข้อมูลเดิม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** compose เห็นว่า image เปลี่ยน จึง `Recreate` (docs `docker.md:833-836`) · โฟลเดอร์ `lab26\data` ไม่ถูกแตะโดย Docker (bind mount) · ตอนบูต stage2 ของรุ่นใหม่จะ migrate config ให้ (ขั้นที่ 32) · เปลี่ยนอะไร: container ใหม่ (รุ่น 0.23.6)
5. **ผลที่ควรเห็น:** รอราว 45 วินาที
   ```text
    Container hermes-trial-hermes-1 Recreate
    Container hermes-trial-hermes-1 Recreated
    Container hermes-trial-hermes-1 Starting
    Container hermes-trial-hermes-1 Started
   ```
   - 1. 👀 สังเกต `Recreate`: image เปลี่ยน = สร้างใหม่
   📋 แปะผลนี้
6. **ถ้า error:** `Restarting` วน = แปะ `docker compose logs --tail 50` · undo: ย้อนกลับในขั้นที่ 36-44
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → stage2: docker_config_migrate.py → lab26\data ↔ /opt/data (ของทดลอง)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (up -d): CMD (cmd.exe) → docker compose (project hermes-trial)
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (image ต่างจาก container ปัจจุบัน → Recreate): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → stage2: docker_config_migrate.py** (stage2 ของรุ่นใหม่ทำงาน): โปรแกรมรุ่นใหม่เห็นว่าไฟล์ตั้งค่าเป็นแบบฟอร์มเก่า จึงถ่ายสำเนาก่อน แล้วแปลงเป็นแบบฟอร์มใหม่ ของที่เราตั้งเองยังอยู่ · *เปรียบเทียบ:* เหมือนย้ายข้อมูลจากแบบฟอร์มเก่าลงแบบฟอร์มใหม่ โดยถ่ายเอกสารฉบับเก่าเก็บไว้ก่อน
   - ④ **stage2: docker_config_migrate.py → lab26\data ↔ /opt/data (ของทดลอง)** (สำรอง + แปลง 54 → 56): stage2: docker_config_migrate.py → lab26\data ↔ /opt/data (ของทดลอง)

#### ขั้นที่ 31: ยืนยันว่าเป็นรุ่นใหม่ 📋

1. **ทำไปเพื่ออะไร:** ตรวจผลอัปเดต
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes --version
   ```
4. **อธิบาย:** อยู่ใน `lab26` จึงหมายถึง container `hermes-trial-hermes-1` ไม่ใช่ Hermes ตัวจริง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   Hermes Agent v0.23.6 (2026.9.24) · upstream a6d60eda
   Install directory: /opt/hermes
   Install method: docker
   Python: 3.14.9
   OpenAI SDK: 2.54.0
   ```
   - 1. 👀 สังเกต `v0.23.6`: อัปเดตแล้ว
   - 2. 👀 สังเกต `upstream a6d60eda`: commit เดียวกับของจริง
   📋 แปะผลนี้
6. **ถ้า error:** ยังเป็น 0.23.5 = .env ไม่ถูกบันทึก หรืออยู่ผิดโฟลเดอร์
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (พิมพ์คำสั่ง): อยู่ที่ `lab26` → project `hermes-trial`
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (exec เข้า container ทดลอง): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลกลับมาที่จอ): image v0.23.6

#### ขั้นที่ 32: หาบรรทัด migrate ใน log ของ container 📋

1. **ทำไปเพื่ออะไร:** เห็นหลักฐานว่าตอนอัปเดต config ถูกแปลงแบบฟอร์ม และถูกสำรองไว้ที่ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose logs | findstr "config-migrate"
   ```
4. **อธิบาย:** `docker compose logs` = stdout ของ container (บท 24) · `| findstr "config-migrate"` = เอาเฉพาะบรรทัดที่มีคำนี้ · บรรทัดนี้มาจาก `scripts/docker_config_migrate.py:81` · ข้อความบอก 54 → 56 และ path ของสำเนา 2 ไฟล์ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เวลาในชื่อไฟล์ของคุณจะต่าง
   ```text
   hermes-1  | [config-migrate] Migrating config schema 54 -> 56; backups: /opt/data/backups/config/config.yaml.pre-docker-migrate.20261211-033055, /opt/data/backups/config/.env.pre-docker-migrate.20261211-033055
   ```
   - 1. 👀 สังเกต `Migrating config schema 54 -> 56`: แปลงแบบฟอร์ม
   - 2. 👀 สังเกต `config.yaml.pre-docker-migrate`: สำเนาก่อนแปลง
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีบรรทัด = ยังบูตไม่เสร็จ รอแล้วลองใหม่ หรือ `docker compose logs --tail 80` แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → stage2: docker_config_migrate.py
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (logs | findstr): CMD (cmd.exe) → docker compose (project hermes-trial)
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (อ่าน stdout): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **stage2: docker_config_migrate.py → CMD (cmd.exe)** (บรรทัดที่ตรง): stage2: docker_config_migrate.py → CMD (cmd.exe)

#### ขั้นที่ 33: เลขแบบฟอร์มหลังอัปเดต 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า config.yaml เป็นรุ่น 56 แล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get _config_version
   ```
4. **อธิบาย:** อยู่ใน `lab26` จึงหมายถึง container `hermes-trial-hermes-1` ไม่ใช่ Hermes ตัวจริง · เทียบกับขั้นที่ 25 (54) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   56
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ยัง 54 = migrate ไม่ทำงาน แปะขั้นที่ 32 กลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → lab26\data ↔ /opt/data (ของทดลอง)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (พิมพ์คำสั่ง): อยู่ที่ `lab26` → project `hermes-trial`
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (exec เข้า container ทดลอง): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → lab26\data ↔ /opt/data (ของทดลอง)** (อ่าน config.yaml): _config_version: 56
   - ⑥ **lab26\data ↔ /opt/data (ของทดลอง) → CMD (cmd.exe)** (ผลกลับมาที่จอ): lab26\data ↔ /opt/data (ของทดลอง) → CMD (cmd.exe)

#### ขั้นที่ 34: เครื่องหมายของเรายังอยู่ไหม 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่าอัปเดตไม่ทำข้อมูลที่เราตั้งเองหาย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get agent.max_turns
   ```
4. **อธิบาย:** อยู่ใน `lab26` จึงหมายถึง container `hermes-trial-hermes-1` ไม่ใช่ Hermes ตัวจริง · migration เพิ่ม/ย้ายช่องใหม่ แต่ค่าที่เราตั้งไว้ยังอยู่ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   77
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่ใช่ 77 = แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → lab26\data ↔ /opt/data (ของทดลอง)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (พิมพ์คำสั่ง): อยู่ที่ `lab26` → project `hermes-trial`
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (exec เข้า container ทดลอง): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → lab26\data ↔ /opt/data (ของทดลอง)** (อ่าน config.yaml): agent.max_turns: 77
   - ⑥ **lab26\data ↔ /opt/data (ของทดลอง) → CMD (cmd.exe)** (ผลกลับมาที่จอ): lab26\data ↔ /opt/data (ของทดลอง) → CMD (cmd.exe)

#### ขั้นที่ 35: ดูสำเนา config ที่ migration ทำไว้ 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าถ้าต้องย้อนเฉพาะ config มีไฟล์ไหนให้ใช้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   dir data\backups\config
   ```
4. **อธิบาย:** `dir` = รายการไฟล์ (path สัมพัทธ์จาก `lab26`) · `*.pre-docker-migrate.<เวลา UTC>` = สำเนาก่อนแปลง ทั้ง config.yaml และ .env (`_backup_existing()` ใน `scripts/docker_config_migrate.py`) · `config.yaml.good.*` = สำเนาที่ Hermes เก็บทุกครั้งที่เขียน config สำเร็จ (บท 22) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
    Directory of D:\hermes-learn\hermes-docker\lab26\data\backups\config
   
   xx/xx/2026  10:29            27,388 .env.pre-docker-migrate.20261211-033055
   xx/xx/2026  10:29           134,003 config.yaml.good.20261211-032957
   xx/xx/2026  10:30           133,980 config.yaml.good.20261211-033043
   xx/xx/2026  10:30           133,954 config.yaml.good.20261211-033101
   xx/xx/2026  10:30           133,980 config.yaml.pre-docker-migrate.20261211-033055
   (cloud ใช้ ls -la · เวลาแสดงตามเขตเวลาของ Windows ส่วนชื่อไฟล์เป็นเวลา UTC)
   ```
   - 1. 👀 สังเกต `.env.pre-docker-migrate`: สำเนา .env ก่อน migrate (มี key ถ้าตั้งไว้)
   - 2. 👀 สังเกต `config.yaml.pre-docker-migrate`: สำเนา config ก่อน migrate
   📋 แปะผลนี้
6. **ถ้า error:** `File Not Found` = อยู่ผิดโฟลเดอร์
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → lab26\data ↔ /opt/data (ของทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (dir): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → lab26\data ↔ /opt/data (ของทดลอง)** (อ่านโฟลเดอร์): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 36: แก้ lab26\.env (v3: ย้อนกลับเป็น v0.23.5)

1. **ทำไปเพื่ออะไร:** สมมติว่ารุ่นใหม่มีปัญหา ย้อน image กลับ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code .env
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab26\.env` (v3 (= v1)) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```ini
   # .env ของ project ทดลอง (บท 26) อยู่ที่ D:\hermes-learn\hermes-docker\lab26\.env
   # รุ่นเก่ากว่าของจริงหนึ่งรุ่น เพื่อซ้อมอัปเดต
   HERMES_IMAGE=nousresearch/hermes-agent:v0.23.5@sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 3 | `HERMES_IMAGE=...:v0.23.5@sha256:bc79...` | กลับไปรุ่นเก่า | แค่เปลี่ยน image ข้อมูลไม่ถูกย้อนตาม (ขั้นที่ 39) |

   **ส่วนที่เปลี่ยน:**
   ```diff
     # .env ของ project ทดลอง (บท 26) อยู่ที่ D:\hermes-learn\hermes-docker\lab26\.env
   - # อัปเดตเป็นรุ่นที่คอร์สปักหมุด
   + # รุ่นเก่ากว่าของจริงหนึ่งรุ่น เพื่อซ้อมอัปเดต
   - HERMES_IMAGE=nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b
   + HERMES_IMAGE=nousresearch/hermes-agent:v0.23.5@sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** กลับเป็นเนื้อเดียวกับ v1 ทุกตัวอักษร (ย้อน = วางของเก่ากลับ) · นี่คือเหตุผลที่ควรเก็บบรรทัด `HERMES_IMAGE` เก่าไว้ก่อนอัปเดต

4. **อธิบาย:** Ctrl+A วาง v1 ทั้งไฟล์ Ctrl+S · เปลี่ยนอะไร: `lab26\.env`
5. **ผลที่ควรเห็น:** 
6. **ถ้า error:** undo: วาง v2
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab26\.env (HERMES_IMAGE)
   - ① **CMD (cmd.exe) → VS Code** (เปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab26\.env (HERMES_IMAGE)** (วาง v1 กลับ): VS Code → lab26\.env (HERMES_IMAGE)

#### ขั้นที่ 37: สร้าง container ด้วยรุ่นเก่า

1. **ทำไปเพื่ออะไร:** ย้อน image
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** `Recreate` อีกครั้ง · image v0.23.5 ยังอยู่ในเครื่องจึงไม่ต้องโหลด · เปลี่ยนอะไร: container ใหม่ (รุ่น 0.23.5)
5. **ผลที่ควรเห็น:** รอราว 45 วินาที
   ```text
    Container hermes-trial-hermes-1 Recreate
    Container hermes-trial-hermes-1 Recreated
    Container hermes-trial-hermes-1 Starting
    Container hermes-trial-hermes-1 Started
   ```
6. **ถ้า error:** undo: วาง v2 แล้ว `up -d`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (up -d): CMD (cmd.exe) → docker compose (project hermes-trial)
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (Recreate): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)** (ใช้ image เก่าที่ยังเก็บไว้): Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)

#### ขั้นที่ 38: โปรแกรมกลับเป็นรุ่นเก่าแล้ว

1. **ทำไปเพื่ออะไร:** ตรวจผลการย้อน image
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes --version
   ```
4. **อธิบาย:** อยู่ใน `lab26` จึงหมายถึง container `hermes-trial-hermes-1` ไม่ใช่ Hermes ตัวจริง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   Hermes Agent v0.23.5 (2026.9.24) · upstream a428f534
   Install directory: /opt/hermes
   Install method: docker
   Python: 3.14.9
   OpenAI SDK: 2.54.0
   ```
6. **ถ้า error:** ยังเป็น 0.23.6 = .env ไม่ถูกบันทึก
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (พิมพ์คำสั่ง): อยู่ที่ `lab26` → project `hermes-trial`
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (exec เข้า container ทดลอง): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลกลับมาที่จอ): image v0.23.5

#### ขั้นที่ 39: แต่ข้อมูลยังเป็นแบบฟอร์มใหม่ 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าย้อน image ไม่ได้ย้อนข้อมูล
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get _config_version
   ```
4. **อธิบาย:** อยู่ใน `lab26` จึงหมายถึง container `hermes-trial-hermes-1` ไม่ใช่ Hermes ตัวจริง · ได้ 56 ทั้งที่โปรแกรมรุ่น 0.23.5 ใช้ 54 = **โปรแกรมเก่ากำลังอ่านไฟล์แบบฟอร์มใหม่** · ครั้งนี้ใน cloud Hermes ยังบูตได้ แต่ไม่มีอะไรรับประกัน (โปรแกรมเก่าไม่รู้จักช่องใหม่ และถ้า state.db เปลี่ยนโครงอาจเปิดไม่ได้) · ย้อนให้ครบต้องคืนข้อมูลจาก backup ที่ทำก่อนอัปเดต · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   56
   ```
   - 1. 👀 สังเกต `56`: ยังเป็นของรุ่นใหม่
   📋 แปะผลนี้
6. **ถ้า error:** ได้ 54 = แปะกลับมา (ไม่ตรงกับ cloud)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → lab26\data ↔ /opt/data (ของทดลอง)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (พิมพ์คำสั่ง): อยู่ที่ `lab26` → project `hermes-trial`
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (exec เข้า container ทดลอง): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → lab26\data ↔ /opt/data (ของทดลอง)** (อ่าน config.yaml): image คือตัวโปรแกรม ส่วนข้อมูลอยู่ในโฟลเดอร์ที่ mount เปลี่ยน image กลับ โปรแกรมกลับ แต่ไฟล์ที่โปรแกรมใหม่แปลงไปแล้วไม่ถูกแปลงคืน · *เปรียบเทียบ:* เหมือนเปลี่ยนช่างกลับเป็นคนเดิม แต่บ้านที่ช่างใหม่รีโนเวตไปแล้วยังเป็นแบบใหม่
   - ⑥ **lab26\data ↔ /opt/data (ของทดลอง) → CMD (cmd.exe)** (ผลกลับมาที่จอ): lab26\data ↔ /opt/data (ของทดลอง) → CMD (cmd.exe)

#### ขั้นที่ 40: หยุด gateway ก่อนคืนข้อมูล

1. **ทำไปเพื่ออะไร:** `hermes import` ไม่ยอมเขียนทับข้อมูลขณะ gateway ถือ state อยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes gateway stop
   ```
4. **อธิบาย:** อยู่ใน `lab26` จึงหมายถึง container `hermes-trial-hermes-1` ไม่ใช่ Hermes ตัวจริง · ถ้าข้ามขั้นนี้ import จะปฏิเสธ: `Import refused; no files restored: Exclusive maintenance refused: Gateway runtime already owns profile /opt/data. Drain and stop the gateway, then retry.` (`gateway/runtime_ownership.py:387`, `hermes_cli/backup.py:713`) และไม่แตะไฟล์ใดเลย · container ยังวิ่ง (คำสั่ง hermes ใช้ได้) แค่ gateway หยุด · เปลี่ยนอะไร: process gateway ใน container หยุด
5. **ผลที่ควรเห็น:** ใน cloud ไม่พิมพ์อะไรออกมา
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** undo: `docker compose restart`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (พิมพ์คำสั่ง): อยู่ที่ `lab26` → project `hermes-trial`
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (exec เข้า container ทดลอง): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลกลับมาที่จอ): สั่ง s6 หยุด gateway ของ profile default

#### ขั้นที่ 41: คืนข้อมูลจาก backup ก่อนอัปเดต 📋

1. **ทำไปเพื่ออะไร:** ย้อนข้อมูลให้ตรงกับโปรแกรมรุ่นเก่า
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes import /opt/data/backups/before-update.zip --force
   ```
4. **อธิบาย:** อยู่ใน `lab26` จึงหมายถึง container `hermes-trial-hermes-1` ไม่ใช่ Hermes ตัวจริง · `import <zip>` = `run_import()` (`hermes_cli/backup.py:641`) ตรวจความสมบูรณ์ของ zip ก่อน แล้วเขียนทับไฟล์ใน `/opt/data` · `--force` = ไม่ถามยืนยันทีละไฟล์ · ไฟล์สถานะของเครื่อง (`gateway.lock`, `gateway_state.json`) ถูกเก็บของเดิมไว้ (`_IMPORT_SKIP_NAMES` `:164`) · import เขียนทับอย่างเดียว ไม่ลบไฟล์ที่ไม่มีใน zip · **กับของจริงต้องแน่ใจก่อนว่า zip ถูกตัว** เพราะเขียนทับ state.db ด้วย (แชตที่เกิดหลัง backup หาย) · เปลี่ยนอะไร: ไฟล์ใน `lab26\data` กลับเป็นเหมือนขั้นที่ 26
5. **ผลที่ควรเห็น:** 
   ```text
   Backup contains 349 files
   Target: ~/.
   
   Checking archive integrity ...
   
   Importing 349 files ...
   
   Import complete: 347 files restored in 0.8s
     Target: ~/.
   
     Preserved 2 runtime state file(s) (kept this machine's, not the backup's):
       gateway.lock
       gateway_state.json
   ...
   Done. Your Hermes configuration has been restored.
   ```
   - 1. 👀 สังเกต `Import complete: 347 files restored`: คืนค่าแล้ว
   - 2. 👀 สังเกต `gateway_state.json`: ไฟล์สถานะของเครื่องไม่ถูกทับ
   📋 แปะผลนี้
6. **ถ้า error:** `Import refused ... Drain and stop the gateway` = ทำขั้นที่ 40 ก่อน · `not a valid backup` = path ผิด (ใช้ path ฝั่ง container `/opt/data/...`)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes import (run_import)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (พิมพ์คำสั่ง): อยู่ที่ `lab26` → project `hermes-trial`
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (exec เข้า container ทดลอง): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes import (run_import)** (แตก zip ทับ /opt/data): การคืนข้อมูลต้องทำตอนไม่มีใครใช้ข้อมูลอยู่ Hermes จึงบังคับให้หยุด gateway ก่อน แล้วตรวจว่า zip ไม่เสียก่อนเริ่มเขียนทับ · *เปรียบเทียบ:* เหมือนปิดร้านก่อนเอาของจากลังคืนชั้น และเปิดดูว่าของในลังไม่แตกก่อนยกขึ้นชั้น
   - ⑥ **hermes import (run_import) → CMD (cmd.exe)** (ผลกลับมาที่จอ): hermes import (run_import) → CMD (cmd.exe)

#### ขั้นที่ 42: restart ให้ gateway กลับมา

1. **ทำไปเพื่ออะไร:** บูตใหม่บนข้อมูลที่คืนค่าแล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose restart
   ```
4. **อธิบาย:** บูตใหม่: คำสั่งหลักของ container (`gateway run`) ส่งต่อให้ s6 ด้วย `start` ทุกครั้งที่บูต (`hermes_cli/gateway.py:4814`) ซึ่งเขียน `desired_state` เป็น running (`hermes_cli/service_manager.py:617-619`) gateway จึงกลับมา แม้ `gateway stop` เพิ่งเขียน stopped (`:643-655`) · เปลี่ยนอะไร: process ใน container เริ่มใหม่
5. **ผลที่ควรเห็น:** รอราว 40 วินาที
   ```text
    Container hermes-trial-hermes-1 Restarting
    Container hermes-trial-hermes-1 Started
   ```
6. **ถ้า error:** undo: ไม่ต้อง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → container_boot.py (02-reconcile-profiles)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (restart): CMD (cmd.exe) → docker compose (project hermes-trial)
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (stop + start): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → container_boot.py (02-reconcile-profiles)** (reconcile profile): Docker Engine (WSL2) → container_boot.py (02-reconcile-profiles)

#### ขั้นที่ 43: ข้อมูลกลับเป็นแบบฟอร์ม 54 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่าย้อนครบทั้งโปรแกรมและข้อมูล
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get _config_version
   ```
4. **อธิบาย:** อยู่ใน `lab26` จึงหมายถึง container `hermes-trial-hermes-1` ไม่ใช่ Hermes ตัวจริง · โปรแกรม 0.23.5 + config 54 = ตรงกันแล้ว · max_turns ยังเป็น 77 เพราะอยู่ใน backup · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   54
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ยัง 56 = import ไม่สำเร็จ แปะขั้นที่ 41
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → lab26\data ↔ /opt/data (ของทดลอง)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (พิมพ์คำสั่ง): อยู่ที่ `lab26` → project `hermes-trial`
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (exec เข้า container ทดลอง): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → lab26\data ↔ /opt/data (ของทดลอง)** (อ่าน config.yaml): _config_version: 54
   - ⑥ **lab26\data ↔ /opt/data (ของทดลอง) → CMD (cmd.exe)** (ผลกลับมาที่จอ): lab26\data ↔ /opt/data (ของทดลอง) → CMD (cmd.exe)

#### ขั้นที่ 44: gateway วิ่งอยู่ไหม 📋

1. **ทำไปเพื่ออะไร:** ตรวจว่าระบบกลับมาใช้งานได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes status | findstr Gateway
   ```
4. **อธิบาย:** อยู่ใน `lab26` จึงหมายถึง container `hermes-trial-hermes-1` ไม่ใช่ Hermes ตัวจริง · `hermes status` (บท 22) แล้ว `| findstr Gateway` **ทำงานฝั่ง Windows** (อยู่นอกเครื่องหมายคำพูด) กรองเหลือบรรทัดเดียว · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
     Gateway:      ✓ running
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `✗ stopped` = รอ 30 วินาทีแล้วลองใหม่ หรือ `docker compose logs --tail 40` แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (พิมพ์คำสั่ง): อยู่ที่ `lab26` → project `hermes-trial`
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (exec เข้า container ทดลอง): docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลกลับมาที่จอ): หลายบรรทัด → findstr บน Windows เหลือบรรทัด Gateway

#### ขั้นที่ 45: ลบ container ทดลอง

1. **ทำไปเพื่ออะไร:** ซ้อมเสร็จแล้ว คืนทรัพยากร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose down
   ```
4. **อธิบาย:** `down` = หยุดและลบ container + network ของ project `hermes-trial` (บท 11) · `lab26\data` ยังอยู่ (bind mount) ลบทิ้งเองได้ด้วย File Explorer ถ้าไม่ใช้ · Hermes ตัวจริงไม่ถูกแตะ · เปลี่ยนอะไร: container/network ทดลองหาย
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-trial-hermes-1 Stopping
    Container hermes-trial-hermes-1 Stopped
    Container hermes-trial-hermes-1 Removing
    Container hermes-trial-hermes-1 Removed
    Network hermes-trial_default Removing
    Network hermes-trial_default Removed
   ```
   - 1. 👀 สังเกต `hermes-trial-hermes-1 Removed`: ต้องเป็น hermes-trial ไม่ใช่ hermes-learn
6. **ถ้า error:** `name: hermes-learn` ในผล = อยู่ผิดโฟลเดอร์! ถ้าเผลอลบของจริงไป `cd ..` แล้ว `docker compose up -d` (ข้อมูลอยู่ใน hermes-data ไม่หาย)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (project hermes-trial) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (project hermes-trial)** (down): CMD (cmd.exe) → docker compose (project hermes-trial)
   - ② **docker compose (project hermes-trial) → Docker Engine (WSL2)** (ลบ container + network): docker compose (project hermes-trial) → Docker Engine (WSL2)

#### ขั้นที่ 46: ดู image ทั้งสองรุ่นในเครื่อง 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า image รุ่นเก่ายังกินที่อยู่ แม้ไม่มี container ใช้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker image ls nousresearch/hermes-agent
   ```
4. **อธิบาย:** `docker image ls <ชื่อ>` = รายการ image เฉพาะชื่อนี้ (บท 10) · ตัวที่มี `U` (in use) คือที่ Hermes ตัวจริงใช้ · อีกตัวไม่มีใครใช้แล้ว · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   IMAGE                                                                                               ID             DISK USAGE   CONTENT SIZE   EXTRA
   nousresearch/hermes-agent@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b   0baca7f8fc79       4.67GB         1.16GB   U
   nousresearch/hermes-agent@sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854   bc79a80fc9cb       4.66GB         1.15GB
   (หน้าตาตาราง Docker Desktop อาจเป็นแบบเก่า REPOSITORY / TAG / IMAGE ID / CREATED / SIZE)
   ```
   - 1. 👀 สังเกต `bc79a80fc9cb`: v0.23.5 ไม่มีใครใช้
   📋 แปะผลนี้
6. **ถ้า error:** เห็นแค่ตัวเดียว = ไม่ได้ดึง v0.23.5 (ขั้นที่ 23 ไม่สำเร็จ)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker (CLI) → Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)
   - ① **CMD (cmd.exe) → docker (CLI)** (image ls): CMD (cmd.exe) → docker (CLI)
   - ② **docker (CLI) → Docker Engine (WSL2)** (ขอรายการ): docker (CLI) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)** (2 image): Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)

#### ขั้นที่ 47: ลบ image รุ่นเก่า

1. **ทำไปเพื่ออะไร:** คืนดิสก์ราว 4.6 GB
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker image rm nousresearch/hermes-agent@sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854
   ```
4. **อธิบาย:** `docker image rm <ชื่อ@digest>` = ลบ image (บท 16) ระบุด้วย digest ให้แน่ใจว่าลบถูกตัว · layer ที่ใช้ร่วมกับ v0.23.6 ไม่ถูกลบ · ถ้ามี container ใช้อยู่ Docker จะปฏิเสธ · **ของจริง: เก็บ image รุ่นก่อนไว้สักพักหลังอัปเดต เผื่อต้องย้อน** · เปลี่ยนอะไร: image v0.23.5 หาย
5. **ผลที่ควรเห็น:** 
   ```text
   Untagged: nousresearch/hermes-agent@sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854
   Deleted: sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854
   ```
6. **ถ้า error:** `image is being used by stopped container` = ยังไม่ได้ `down` (ขั้นที่ 45) · undo: `docker pull nousresearch/hermes-agent:v0.23.5@sha256:bc79a80fc9cb97521f4380c5d5b2ad88e2469e50fc1d5027339bbb42cc206854`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker (CLI) → Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)
   - ① **CMD (cmd.exe) → docker (CLI)** (image rm): CMD (cmd.exe) → docker (CLI)
   - ② **docker (CLI) → Docker Engine (WSL2)** (ลบ): docker (CLI) → Docker Engine (WSL2)
   - ③ **Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)** (เหลือรุ่นเดียว): Docker Engine (WSL2) → image ในเครื่อง (v0.23.5 / v0.23.6)

#### ขั้นที่ 48: ดูดิสก์ของ Docker 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่าพื้นที่คืนมาแล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker system df
   ```
4. **อธิบาย:** บท 16 · แถว `Images` ควรลดลง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
   Images          1         1         4.674GB   0B (0%)
   Containers      1         1         712.7kB   0B (0%)
   Local Volumes   0         0         0B        0B
   Build Cache     0         0         0B        0B
   (ของคุณมี image อื่นด้วย เช่น node:22-alpine ของเว็บบทเรียน และ hello-world ตัวเลขจึงต่าง)
   ```
   📋 แปะผลนี้
6. **ถ้า error:** -
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker (CLI)** (system df): CMD (cmd.exe) → docker (CLI)
   - ② **docker (CLI) → Docker Engine (WSL2)** (สรุปดิสก์): docker (CLI) → Docker Engine (WSL2)

#### ขั้นที่ 49: กลับไปที่ Hermes ตัวจริง

1. **ทำไปเพื่ออะไร:** ออกจาก project ทดลอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab26` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd ..
   ```
4. **อธิบาย:** `..` = โฟลเดอร์แม่ (บท 02) · เปลี่ยนอะไร: ตำแหน่งของหน้าต่าง
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** -
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (เปลี่ยนโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 50: ยืนยันว่าของจริงไม่ถูกแตะ 📋

1. **ทำไปเพื่ออะไร:** Hermes ตัวจริงยังวิ่งด้วย v0.23.6 และ port 9119 ตามบท 25
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose ps
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   NAME                    IMAGE                                          COMMAND                  SERVICE   CREATED         STATUS         PORTS
   hermes-learn-hermes-1   nousresearch/hermes-agent:v0.23.6@sha256:0b…   "/opt/hermes/docker/…"   hermes    xx hours ago    Up 4 minutes   127.0.0.1:9119->9119/tcp
   ```
   - 1. 👀 สังเกต `v0.23.6@sha256:0b`: รุ่นเดิม
   - 2. 👀 สังเกต `127.0.0.1:9119->9119/tcp`: dashboard จากบท 25 ยังอยู่
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีแถว = ไปทำ `docker compose up -d`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ps): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (สถานะ project hermes-learn): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 51: หยุด Hermes ตัวจริง

1. **ทำไปเพื่ออะไร:** จบบท
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose stop
   ```
4. **อธิบาย:** เปลี่ยนอะไร: container หยุด
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Stopping
    Container hermes-learn-hermes-1 Stopped
   ```
6. **ถ้า error:** undo: `docker compose start`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (stop): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (SIGTERM): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 52: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```
4. **อธิบาย:** เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-anatomy>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ clone (บท 08)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน**

#### ขั้นที่ 53: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 26 ที่ยังอยู่ใน PR #60
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 60
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-uu8zyx` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 26 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-uu8zyx'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 54: เปิดเว็บบทเรียนดูบท 26

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/26-update-backup.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-anatomy-web-1 Started
   ```
6. **ถ้า error:** port ชน: `set WEB_PORT=8081` แล้วรันใหม่ (บท 09) · undo: `docker compose down`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → container hermes-anatomy-web-1 → hermes-anatomy (bind mount /repo)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (อ่าน compose.yaml ของ repo): project `hermes-anatomy` service `web` (บท 09) คนละ project กับ `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (สร้าง + เริ่ม container): image `node:22-alpine` ที่ล็อก digest · publish `127.0.0.1:8080`
   - ③ **Docker Engine (WSL2) → container hermes-anatomy-web-1** (รัน node scripts/serve.mjs): server อ่านไฟล์เว็บจาก `/repo/site`
   - ④ **container hermes-anatomy-web-1 → hermes-anatomy (bind mount /repo)** (อ่านไฟล์บทนี้): bind mount `.:/repo:ro` อ่านอย่างเดียว

#### ขั้นที่ 55: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 60` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 56: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 60
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 57: merge บท 26

1. **ทำไปเพื่ออะไร:** รวมบท 26 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 60 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 26 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#60 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 58: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 26 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 59: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 26 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #60 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 60: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 61: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #60 ...`
6. **ถ้า error:** ไม่เห็น #60 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 62: ติด tag lesson-26

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-26 --target main --title "Lesson 26" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-26` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-26
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-26 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-26 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 63: build เว็บและ /v/26/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/26/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/26/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #58
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 64: ปิดเว็บบทเรียน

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
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งปิด project): ที่ root ของ repo (ไม่ใช่ hermes-docker)
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (หยุด + ลบ container และ network): ไฟล์ใน repo ไม่หาย (bind mount) · Hermes ของ project `hermes-learn` ไม่ถูกแตะ
   - ③ **Docker Engine (WSL2) → container hermes-anatomy-web-1** (container หาย): เว็บที่ 127.0.0.1:8080 ปิด

## 8. ใช้ต่อยอดตอนออกแบบระบบยังไง

**(1) แยกโปรแกรมกับข้อมูล:** ระบบที่มี Hermes หลายตัวอัปเดตทีละตัวได้ (rolling) ก็ต่อเมื่อข้อมูลแต่ละตัวอยู่ใน volume ของตัวเองและ image ปักหมุดด้วย digest **(2) schema version เป็นสัญญา:** `_config_version` บอกว่าข้อมูลเข้ากับโปรแกรมรุ่นไหน ระบบกลางที่เก็บ state ร่วม (บท 73) ต้องมีเลขรุ่นแบบนี้และย้อนได้เฉพาะเมื่อมี backup **(3) ซ้อมกับ instance ทดลองก่อน:** แอปองค์กรควรมี staging ที่ restore backup จริงมาลองรุ่นใหม่ก่อนเปลี่ยน production **(4) backup มี secret:** ต้องวางแผนว่าใครเข้าถึง backup ได้และเข้ารหัสไว้ (บท 74)

## 9. Quiz

1. ใน container พิมพ์ `hermes update` แล้วได้อะไร
   - อัปเดตเป็นรุ่นล่าสุด
   - **ปฏิเสธ เพราะโค้ดอยู่ใน image ต้องเปลี่ยน image แทน**
   - ลบข้อมูลทั้งหมด
   - ดาวน์โหลด :latest ให้
   (กล่อง 8 · `hermes_cli/config.py:346`)
2. อัปเดต Hermes ใน Docker ของคอร์สนี้ทำยังไง
   - `docker pull :latest` อย่างเดียว
   - แก้ไฟล์ใน `/opt/hermes`
   - **แก้ `HERMES_IMAGE` (tag + digest) ใน .env → `docker compose pull` → `docker compose up -d`**
   - ลบ hermes-data แล้วบูตใหม่
   (กล่อง 28-30)
3. ย้อน image กลับเป็น v0.23.5 แล้ว ทำไม `_config_version` ยังเป็น 56
   - Docker แคชไว้
   - image เก่าเสีย
   - ต้องรอ 1 ชั่วโมง
   - **image เปลี่ยนเฉพาะโปรแกรม ข้อมูลใน bind mount ถูกรุ่นใหม่แปลงไปแล้วและไม่มีใครแปลงกลับ**
   (กล่อง 39 · หัวข้อ 2.3)
4. ทำไม `hermes import` ครั้งแรกถึงถูกปฏิเสธถ้าไม่ `gateway stop`
   - **gateway ถือ state ของ /opt/data อยู่ Hermes ไม่ยอมเขียนทับขณะมีคนใช้**
   - zip เสีย
   - ต้องเป็น root
   - import ใช้ได้แค่บน Windows
   (กล่อง 40-41 · `gateway/runtime_ownership.py:387`)
5. robocopy จบด้วย `%ERRORLEVEL%` = 1 หมายความว่าอะไร
   - ล้มเหลว
   - **คัดลอกสำเร็จ (robocopy ใช้ 8 ขึ้นไปสำหรับล้มเหลว)**
   - ไม่มีไฟล์
   - ต้องรันใหม่
   (กล่อง 15)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #60
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #60, tag `lesson-26`, `/v/26/` เปิดได้, ปิด issue #58

## 11. คำถามค้าง

- ทุกขั้นยังไม่ได้ทดสอบบน Windows · ผลของ `tar -tf` และ `robocopy` บน Windows ยังไม่ยืนยัน
- `latest` บน Docker Hub ชี้ digest `46cb0bc7…` ไม่ใช่ v0.23.6 (2026-12-11) ยังไม่ยืนยันว่าเป็นรุ่นไหน
- `hermes gateway stop` ใน container ไม่พิมพ์อะไรออกมา · โค้ดเขียน `desired_state` stopped (`hermes_cli/service_manager.py:643-655`) แต่ใน cloud ยังเห็น running ใน `gateway_state.json` หลังคำสั่ง ยังไม่ยืนยันว่าทำไม (ข้อเท็จจริงที่ยืนยันแล้ว: บูตถัดไปเขียน running ใหม่เสมอ `:617-619`)
- v0.23.5 อ่าน config แบบฟอร์ม 56 ได้โดยไม่เตือน (cloud) ไม่รับประกันว่ารุ่นอื่นจะเป็นแบบนี้

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| backup zip (`hermes backup`) | คำสั่งของ Hermes ที่รวบ `HERMES_HOME` (`/opt/data`) เป็น zip ไฟล์เดียว: config.yaml, .env, sessions, memory, skills และ state.db แบบคัดลอกอย่างปลอดภัย ข้ามโฟลเดอร์ใหญ่ที่สร้างใหม่ได้ เช่น backups และ logs | เหมือนถ่ายเอกสารสมุดบัญชีทั้งเล่มเย็บเป็นแฟ้มเดียว ก่อนให้ช่างมาปรับปรุงร้าน |
| restore (`hermes import`) | การคืนข้อมูลจาก zip ของ `hermes backup` กลับไปทับ `/opt/data` ต้องหยุด gateway ก่อน (ไม่งั้นถูกปฏิเสธ) และใช้ `--force` เมื่อมีข้อมูลเดิมอยู่แล้ว ไฟล์ที่ไม่อยู่ใน zip จะไม่ถูกลบ | เหมือนเอาแฟ้มสำเนาบัญชีมาวางคืนในลิ้นชัก ต้องปิดร้านก่อน ไม่งั้นพนักงานเขียนทับกันวุ่น |
| config migration (`_config_version`) | เลขรุ่นของแบบฟอร์ม config.yaml เมื่อ Hermes รุ่นใหม่ต้องการแบบฟอร์มใหม่ ตอนบูต container จะแปลงไฟล์ให้ (เช่น 54 → 56) และเก็บสำเนาเดิมไว้ใน `backups/config` แต่ไม่มีการแปลงย้อนกลับเมื่อลดรุ่น | เหมือนสำนักงานเปลี่ยนแบบฟอร์มคำร้องเป็นฉบับใหม่ เจ้าหน้าที่คัดลอกข้อมูลจากฉบับเก่าลงฉบับใหม่ให้ แต่ไม่มีใครคัดกลับเป็นฉบับเก่า |
| rollback (ย้อนกลับรุ่น) | การกลับไปใช้รุ่นก่อนหน้าเมื่อรุ่นใหม่มีปัญหา ใน Docker มีสองชั้นที่ต้องย้อน: โปรแกรม (เปลี่ยน `HERMES_IMAGE` แล้ว `up -d`) และข้อมูล (import จาก backup ที่ทำไว้ก่อนอัปเดต) ย้อนแค่ชั้นแรกข้อมูลยังเป็นของรุ่นใหม่ | เหมือนย้ายกลับบ้านหลังเก่า ต้องขนเฟอร์นิเจอร์ชุดเดิมกลับมาด้วย ไม่ใช่ย้ายแค่ตัวคน |
| robocopy และรหัสออก | คำสั่งคัดลอกทั้งโฟลเดอร์ของ Windows `/E` = รวมโฟลเดอร์ย่อยทั้งหมด รหัสออก (`%ERRORLEVEL%`) ต่างจากโปรแกรมทั่วไป: 0-7 = สำเร็จ (1 = คัดลอกไฟล์ใหม่) 8 ขึ้นไป = มีไฟล์ที่คัดลอกไม่ได้ | เหมือนใบส่งของที่ใช้รหัสบอกว่า "ส่งครบ มีของใหม่" ไม่ใช่ "มีปัญหา" ต้องอ่านคู่มือของบริษัทขนส่งเจ้านั้น |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [image tag (:3.24.4)](10-image-container.md) (บท 10) · [digest (@sha256:...)](09-run-site.md) (บท 09) · [recreate (pull + up -d)](11-compose-basics.md) (บท 11) · [bind mount](13-volume-bind.md) (บท 13) · [path ฝั่ง Windows กับฝั่ง container](13-volume-bind.md) (บท 13) · [config.yaml](21-first-boot.md) (บท 21) · [SQLite / state.db](21-first-boot.md) (บท 21) · [gateway](21-first-boot.md) (บท 21) · [docker system df](16-disk-cleanup.md) (บท 16) · [exit code / สถานะ Exited](10-image-container.md) (บท 10)
<!-- glossary:end -->
