# บท 21: บูตครั้งแรก: ส่องไฟล์ใน hermes-data

- Phase 2: ติดตั้ง Hermes ใน Docker · anatomy: `config`, `logs` · shell: [CMD], [Container]
- issue #48 · PR #49 · หน้าเว็บ `site/lessons/21-first-boot.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยืนยันบน Windows แล้วทุกขั้น** (ผู้เรียนรายงานว่าผ่าน 2026-12-08, Compose v2.40.3-desktop.1) · ขั้นที่ 12-30 แสดงผลจริงจากเครื่องผู้เรียน · ขั้นที่ 1-11 แสดง**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux ext4)
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก **แปะผลของทุก 📋 รวมในข้อความเดียว** · **ห้ามแปะเนื้อ `hermes-data\.env`** · เปิด Docker Desktop ให้ Engine running ก่อน
> **ปลอดภัยกับของเดิมในเครื่อง:** สร้าง container `hermes-learn-hermes-1` + network `hermes-learn_default` และเขียนไฟล์ราว 6 MB ลง `hermes-data` (ตั้งใจ) · ไม่แตะ container `hermes` เดิม · ไม่ดาวน์โหลดใหม่ · ไม่เปิด port · ไม่ mount docker socket · จบด้วย `docker compose stop`
> **บทนี้ไม่มีไฟล์ให้สร้าง:** ใช้ `compose.yaml` v3 + `.env` จากบท 20 ตามเดิม
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## 1. เป้าหมาย

- บูต Hermes ตัวจริงครั้งแรกด้วย `docker compose up -d` และอ่าน log การบูตเป็น
- รู้ว่าไฟล์แต่ละตัวใน `D:\hermes-learn\hermes-data` ใครสร้าง (stage2, skills_sync, reconcile, gateway) และใช้ทำอะไร
- เห็นของจริงว่า `gateway run` ถูกส่งให้ s6 และ main program เป็น `sleep infinity` (คำถามค้างจากบท 18)
- ยืนยันพฤติกรรมเฉพาะ Windows: WAL ปิดบน 9p, socket สำรอง, สิทธิ์ไฟล์
- รู้ว่าบูตซ้ำไม่ทับไฟล์ของคุณ และ `stop` ต่างจาก `down` ยังไง

## 1.1 ความรู้ที่ต้องมีก่อน

บท 13 (bind mount) · บท 15 (`exec`, shim) · บท 18 (s6-overlay, stage2, cont-init) · บท 20 (compose.yaml v3, `.env` ของ compose, 9p, digest)


## 2. บูตครั้งแรกเกิดอะไรขึ้นบ้าง
บท 20 ทับ entrypoint ทุกครั้ง จึงไม่มีอะไรถูกเขียนลง `hermes-data` บทนี้ `docker compose up -d` ด้วยไฟล์ชุดเดิม **ไม่ทับอะไร**
  container จึงเริ่มที่ `/init` ของ s6 (บท 18) แล้วไหลตามลำดับนี้ และทุกขั้นทิ้งร่องรอยเป็นไฟล์ให้คุณเปิดดูได้
```text
docker compose up -d
└─ /init (s6-overlay, PID 1)
   ├─ cont-init 01-hermes-setup = docker/stage2-hook.sh (root)
   │    ├─ mkdir -p /opt/data + chown เฉพาะส่วนของ Hermes         :86, :228
   │    ├─ mkdir โฟลเดอร์ย่อย 14 ตัว (as hermes)                    :350
   │    ├─ seed .env / config.yaml / SOUL.md (เฉพาะที่ยังไม่มี)      :425-427
   │    ├─ สร้าง API_SERVER_KEY ต่อท้าย .env + chmod 600             :500, :591
   │    ├─ default plugins (อาจ Warning แล้วไปต่อ)                   :678
   │    └─ skills_sync.py → skills\ 44 ตัว                          :776
   ├─ cont-init 02-reconcile-profiles = hermes_cli/container_boot.py
   │    └─ ไม่มี gateway_state.json + CMD = gateway run → intent running   :175
   └─ s6-rc เริ่มบริการ
        ├─ main-hermes: main-wrapper.sh gateway run → ส่งให้ s6 → sleep infinity
        └─ profile-gateways → s6-supervise gateway-default → gateway (user hermes)
             └─ เขียน state.db, gateway_state.json, gateway.pid, logs\*.log
```
### อะไรอยู่ใน hermes-data หลังบูต (ใครสร้าง / ใช้ทำอะไร / เรียนลึกบทไหน)

| ไฟล์/โฟลเดอร์ใน `D:\hermes-learn\hermes-data` | ใครสร้าง | ใช้ทำอะไร | บท |
|---|---|---|---|
| `.env` | stage2 (`.env.example` + key) | ความลับของ Hermes: API key ของ provider (ยังว่าง), `API_SERVER_KEY` · **ห้ามแปะ** | 22 |
| `config.yaml` | stage2 (`cli-config.yaml.example`) แล้ว default plugins เขียนต่อ | ค่าตั้งทั้งหมด ~2,468 บรรทัด: model, terminal, memory, gateway ... + `_default_plugins_installed` (กล่อง 12) | 22, 30+ |
| `SOUL.md` | stage2 (`docker/SOUL.md`) | บุคลิก/ข้อความระบบของ agent | phase prompt |
| `skills\` + `.bundled_manifest` | `skills_sync.py` | 44 skill ที่มากับ image จด hash ไว้เพื่อไม่ทับของที่คุณแก้ | phase skills |
| `sessions\` `memories\` `cron\` `hooks\` `plans\` `workspace\` `home\` `skins\` `pairing\` `platforms\` `backups\` | stage2 (`:350`) | โฟลเดอร์ว่างเตรียมไว้ จะมีของเมื่อใช้ฟีเจอร์นั้น | 23+ |
| `plugins\` `plugin-data\` `backups\config\config.yaml.good.*` | default plugins (`stage2-hook.sh:678`), `config.py:2157` | plugin ตั้งต้น (`hermes-mobile-app-connector`) ที่ติดตั้งจาก catalog บนอินเทอร์เน็ต · สำเนา config ที่โหลดผ่าน | phase plugins |
| `models_dev_cache.json` (+ `.etag`) | `agent/models_dev.py` | รายชื่อ provider/model ที่ดาวน์โหลดมา (6.8 MB บนเครื่องผู้เรียน) | 22 |
| `gateway_state.json` | reconcile แล้ว gateway เขียนทับ | intent (`desired_state`) + สถานะ platform + commit | 21, 70 |
| `gateway.pid` `gateway.lock` | gateway | บอกว่า gateway ตัวไหนถือโฟลเดอร์นี้ (กันสองตัวชนกัน) · pid หายเมื่อ stop | 21 |
| `gateway.sock` (หรือ `gateway.sock.path`) | gateway | ช่องควบคุมให้คำสั่ง `hermes` คุยกับ gateway · บน Windows ได้ `gateway.sock` ตรง ๆ (กล่อง 19) | 21, 72 |
| `state.db` | gateway (SQLite) | sessions, messages, ... (27 ตาราง) ยังไม่มี session | 23 |
| `kanban.db` `response_store.db` `runs_idempotency.db` | gateway | งาน kanban, ผลของ API server, กันรันซ้ำ | phase 5-7 |
| `*.db-wal` `*.db-shm` | SQLite โหมด WAL | **ไม่มีบน Windows** (9p, ยืนยันแล้วกล่อง 18) มีใน cloud (ext4) | 21 |
| `logs\agent.log` `errors.log` `gateway.log` | `hermes_logging.py:427-429` | log ละเอียดของ Hermes ผ่านตัวปิดบังความลับ (agent = ทุกอย่างระดับ INFO ขึ้นไป, errors = WARNING ขึ้นไป, gateway = กลุ่ม logger ของ gateway `:335`) | 24 |
| `logs\container-boot.log` | `container_boot.py:435` | 1 บรรทัดต่อการบูต | 21 |
| `logs\gateways\default\current` | `s6-log` | stdout ของ gateway ใต้ s6 | 24 |
| `cache\` `installs\` `plugins\` `state\` `runtime\` `.local\` ... | gateway / plugin manager | ของภายใน ยังไม่ต้องสนใจ | phase 3+ |
### บูตครั้งที่สองต่างจากครั้งแรกยังไง

| บรรทัดใน log | บูต 1 | บูต 2 (restart) | เพราะ |
|---|---|---|---|
| `Fixing ownership` | มี | ไม่มี | `/opt/data` เป็นของ UID 10000 แล้ว (`stage2-hook.sh:228`) |
| `Generated API_SERVER_KEY` | มี | ไม่มี | `.env` มี key แล้ว ไม่สร้างทับ |
| `Done: ...` ของ skills | `44 new` | `0 new, 44 unchanged` | hash ตรงกับ `.bundled_manifest` |
| `reconcile: prior_state=` | `running` (จาก CMD) | `running` (จากไฟล์) | มี `gateway_state.json` แล้ว |
| `container-boot.log` | 1 บรรทัด `prior_exit=unknown` | 2 บรรทัด `prior_exit=clean` | ต่อท้ายทุกบูต |
**เครื่องที่ต่ออินเทอร์เน็ตได้ vs ไม่ได้ (default plugins):** stage2 ดึง catalog ของ plugin ล่าสุด (`stage2-hook.sh:678`) · cloud ต่อไม่ได้ → `[stage2] Warning: default plugins not settled; continuing` (`owed: live catalog`) และ `config.yaml` เหมือนต้นฉบับทุก byte · **เครื่องผู้เรียนต่อได้** → ติดตั้ง + เปิดใช้ `hermes-mobile-app-connector` แล้วจดใน `config.yaml` (`hermes_cli/default_plugins.py:51`, `:146`) ดูได้ในกล่อง 12
**คำเตือนที่จะเห็นแต่ไม่ทำให้บูตล้ม:**
  และ `⚠ install out of sync (pnpm: not installed or outdated)` ทุกครั้งที่เรียก `hermes` (`hermes_cli/venv_sync.py:66` ตรวจพบว่า image ไม่มี pnpm, gateway ยังขึ้นครบ ยังไม่ยืนยันว่ากระทบฟีเจอร์ไหน)
**เวลาใน log:** container ไม่ได้ตั้ง `TZ` เวลาใน log ทุกไฟล์จึงเป็น UTC (บวก 7 ชั่วโมงเป็นเวลาไทย) · `HERMES_TIMEZONE` ที่ตั้งในบท 20 ใช้กับเวลาที่ Hermes บอก agent (`hermes_time.py:87` `_env_timezone()`) ไม่ใช่เวลาใน log
**.env สองไฟล์ (ทวนบท 20):** `hermes-docker\.env` = ค่าของ compose ไม่ลับ · `hermes-data\.env` = ของ Hermes **มีความลับ** (ตอนนี้มี `API_SERVER_KEY`, บท 22 จะใส่ API key) · กล่อง 14 สอนเช็กว่ามี key โดยไม่พิมพ์ค่าออกมา
**เริ่มใหม่จากศูนย์ (ถ้าจำเป็น ไม่ใช่ขั้นของบท):** `docker compose down` แล้ว**เปลี่ยนชื่อ**โฟลเดอร์เก่าเก็บไว้แทนการลบ `ren D:\hermes-learn\hermes-data hermes-data.old` และ `mkdir D:\hermes-learn\hermes-data` แล้ว `up -d` ใหม่ · การลบ hermes-data = ลบ API key, ประวัติแชต และ memory ทั้งหมด ย้อนไม่ได้
**Docker สองความหมาย:** บทนี้คือ (ก) Hermes รันอยู่ใน Docker · ใน log ไม่มีบรรทัด `[stage2] ... Docker socket` เพราะ compose ของเราไม่ mount `/var/run/docker.sock` (stage2 ข้ามส่วนนั้นเมื่อไม่มี socket) · (ข) Hermes ใช้ Docker เป็น terminal backend และความเสี่ยงของ socket อยู่ในบท 44


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/21-first-boot.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b42`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **CMD (cmd.exe) → docker compose (CLI)** (docker compose up -d): ไฟล์ชุดเดิมจากบท 20 (compose.yaml v3 + .env) ไม่มี `--entrypoint` ครั้งนี้จึงบูตเต็ม
2. **docker compose (CLI) → Docker Engine (WSL2)** (สร้าง + เริ่ม container): `hermes-learn-hermes-1` bind `hermes-data` ↔ `/opt/data`
3. **Docker Engine (WSL2) → s6-overlay /init (PID 1)** (PID 1 = s6-overlay): ENTRYPOINT → `/init` (บท 18)
4. **s6-overlay /init (PID 1) → stage2-hook.sh (01-hermes-setup)** (cont-init 01: stage2): ก่อน Hermes ตัวจริงเริ่ม มีสคริปต์เตรียมบ้านให้ครั้งเดียว: สร้างโฟลเดอร์ คัดลอกไฟล์ตั้งต้น สร้างรหัสภายใน ครั้งต่อไปเห็นของครบแล้วก็ข้าม · *เปรียบเทียบ:* พนักงานเปิดร้านรอบเช้า จัดชั้นและเติมของที่ขาด ก่อนเปิดประตูให้ลูกค้า
5. **stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind)** (seed ไฟล์ตั้งต้น): เฉพาะไฟล์ที่ยังไม่มี (`stage2-hook.sh:425-427`)
6. **stage2-hook.sh (01-hermes-setup) → skills_sync.py** (sync skills): `tools/skills_sync.py`
7. **skills_sync.py → hermes-data ↔ /opt/data (bind)** (skills\ + .bundled_manifest): 44 skill ใน 12 หมวด
8. **s6-overlay /init (PID 1) → container_boot.py (02-reconcile-profiles)** (cont-init 02: reconcile): Hermes จดไว้ในไฟล์ว่า gateway ควรรันอยู่ไหม บูตครั้งหน้าจะทำตามที่จด ครั้งแรกยังไม่มีไฟล์จึงดูจาก compose.yaml · *เปรียบเทียบ:* สมุดสั่งงานกะ: เปิดดูว่าเมื่อวานสั่งให้ใครเข้างานต่อ
9. **container_boot.py (02-reconcile-profiles) → hermes-data ↔ /opt/data (bind)** (gateway_state.json): intent = running
10. **s6-overlay /init (PID 1) → main-wrapper.sh → hermes gateway run** (main program): `main-wrapper.sh:97` → `hermes gateway run` → ส่งให้ s6 (`gateway.py:4814`) → `sleep infinity` (`:4858`)
11. **s6-overlay /init (PID 1) → gateway (python, user hermes)** (s6 เริ่ม gateway-default): user hermes UID 10000 · API server 127.0.0.1:8642 ใน container
12. **gateway (python, user hermes) → hermes-data ↔ /opt/data (bind)** (state + log): SQLite (บน 9p ไม่ใช้ WAL), pid, lock, log 3 ไฟล์
13. **hermes-data ↔ /opt/data (bind) → CMD (cmd.exe)** (คุณเปิดดูจาก Windows): `dir`, `type`, `findstr`, VS Code อ่าน D: ตรง ๆ

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `.env` (Hermes) | dotenv `KEY=value` | ความลับของ Hermes · มี `API_SERVER_KEY` 64 hex | stage2 `:425`, `:500` | Hermes ทุกตัว (override) | `/opt/data/.env` | `hermes-data\.env` |
| `config.yaml` | YAML 2,463 บรรทัด | ค่าตั้ง (`_config_version: 56`, `model.default`, ...) | stage2 `:426` | Hermes ทุกตัว | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| `SOUL.md` | Markdown | บุคลิกของ agent | stage2 `:427` | agent (system prompt) | `/opt/data/SOUL.md` | `hermes-data\SOUL.md` |
| `.bundled_manifest` | ข้อความ `ชื่อ:md5` 44 บรรทัด | skill ไหนมาจาก image และ hash ตอนคัดลอก | `skills_sync.py` | `skills_sync.py` (บูตถัดไป) | `/opt/data/skills/.bundled_manifest` | `hermes-data\skills\.bundled_manifest` |
| `gateway_state` / `desired_state` | string (running/stopped) | สถานะจริง / ความตั้งใจ | `container_boot.py:175` แล้ว gateway | reconcile ตอนบูต, `hermes status` | `/opt/data/gateway_state.json` | `hermes-data\gateway_state.json` |
| `migrated_from` | string | `legacy-container-cmd` = seed จาก CMD `gateway run` | `container_boot.py:193` | คนอ่าน (ประวัติ) | ใน gateway_state.json | ใน gateway_state.json |
| `platforms.api_server.listener_base` | URL | API server ฟังที่ไหน | gateway | dashboard / client ใน container | `http://127.0.0.1:8642` (loopback ของ container) | เข้าไม่ได้จาก Windows (ไม่มี ports) |
| `gateway.pid` | JSON (pid, kind, argv, hermes_home) | gateway ตัวไหนรันอยู่ | gateway (`gateway/status.py:308`) | `hermes status`, gateway ตัวใหม่ | `/opt/data/gateway.pid` | `hermes-data\gateway.pid` (หายเมื่อ stop) |
| `container-boot.log` | ข้อความ 1 บรรทัด/บูต | `prior_state`, `action`, `prior_exit` | `container_boot.py:435` | คุณ | `/opt/data/logs/container-boot.log` | `hermes-data\logs\container-boot.log` |
| `gateway.log` | log `เวลา ระดับ logger: ข้อความ` (UTC) | ลำดับการเริ่มของ gateway | `hermes_logging.py:429` | คุณ (บท 24) | `/opt/data/logs/gateway.log` | `hermes-data\logs\gateway.log` |
| `_default_plugins_installed` | list ของชื่อ plugin | plugin ตั้งต้นที่ติดตั้งแล้ว (ไม่ติดตั้งซ้ำแม้ถอดออก) | `default_plugins.py:146` `_record()` | default plugins ตอนบูต/อัปเดต | ท้าย `/opt/data/config.yaml` | ท้าย `hermes-data\config.yaml` |
| journal mode | SQLite pragma | WAL (ext4) หรือ DELETE (9p, ยืนยันบน Windows) | `sqlite_support.py:423-431` | SQLite | `/opt/data/*.db` | `hermes-data\*.db` (ไม่มี -wal บน Windows) |
| `gateway.sock` / `gateway.sock.path` | unix socket / ข้อความ path | ช่องควบคุมของ gateway (หรือไฟล์ชี้ไป /tmp) | `gateway/control_socket.py:33-34` | คำสั่ง `hermes` | `/opt/data/gateway.sock` | `hermes-data\gateway.sock*` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `docker/stage2-hook.sh:86`, `:228`, `:350`, `:425-427` (`seed_one`), `:500`, `:591`, `:678`, `:776`, `:799`
- `tools/skills_sync.py:38` (`.bundled_manifest`)
- `hermes_cli/container_boot.py:89` (`reconcile_profile_gateways()`), `:120`, `:175` (`_maybe_migrate_legacy_gateway_run_state()`), `:193`, `:435`, `:467`
- `docker/main-wrapper.sh:97` · `hermes_cli/gateway.py:4814` (`_maybe_redirect_run_to_s6_supervision()`), `:4858`
- `gateway/status.py:40`, `:308` · `hermes_logging.py:427-429` · `hermes_cli/venv_sync.py:66`
- `gateway/control_socket.py:33-34`, `:41`, `:74` (`_fallback_socket_path()`), `:262-276`
- `sqlite_support.py:212`, `:262`, `:423-431` · `hermes_time.py:87` (`_env_timezone()`)
- docs `website/docs/user-guide/docker.md:411`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้นยืนยันบน Windows แล้ว · CMD ธรรมดา หน้าต่างเดียวตลอด · เปิด Docker Desktop ให้ Engine running ก่อน · ขั้นที่ 2-30 อยู่ที่ `D:\hermes-learn\hermes-docker` · ขั้นที่ 23-25 อยู่ใน container (หลังขั้นที่ 22)

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** `docker compose` อ่าน `compose.yaml` และ `.env` ที่คุณเขียนในบท 20 จากโฟลเดอร์ปัจจุบัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```
4. **อธิบาย:** `cd` = เปลี่ยนโฟลเดอร์ · `/d` = เปลี่ยนไดรฟ์ด้วยถ้าตอนนี้อยู่ C: · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่าง CMD นี้
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-docker>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ ย้อนบท 02 และบท 20
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (CMD จำโฟลเดอร์ปัจจุบัน): compose จะหา `compose.yaml` และ `.env` (v3 จากบท 20) ที่นี่

#### ขั้นที่ 2: เช็กว่าไม่มี Hermes ตัวอื่นรันอยู่ 📋

1. **ทำไปเพื่ออะไร:** กฎของ Hermes: ห้ามมี gateway สองตัวใช้โฟลเดอร์ข้อมูลเดียวกันพร้อมกัน จึงต้องเช็กก่อนบูต
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker ps -a --filter name=hermes
   ```
4. **อธิบาย:** `ps -a` = container ทุกตัวรวมตัวที่หยุด · `--filter name=hermes` = เฉพาะชื่อที่มีคำว่า `hermes` · container `hermes` เดิมในเครื่องต้องเป็น `Exited` (ไม่ได้รัน) · ยังไม่ควรมี `hermes-learn-hermes-1` เพราะบท 20 ใช้แค่ `run --rm` · **ห้ามลบ container เดิม** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เครื่องคุณควรเห็นแค่แถว `hermes` ที่ STATUS ขึ้นต้นด้วย `Exited` (cloud ไม่มี container นี้) · 📋 แปะแถวที่เห็น
   ```text
   CONTAINER ID   IMAGE                       COMMAND                  CREATED       STATUS                   PORTS   NAMES
   xxxxxxxxxxxx   nousresearch/hermes-agent   "/opt/hermes/docker/…"   x weeks ago   Exited (0) x weeks ago           hermes
   ```
   📋 แปะผลนี้
6. **ถ้า error:** แถว `hermes` เป็น `Up` = Hermes ตัวเดิมรันอยู่ **หยุดก่อน** แปะผลกลับมาให้ Claude ดูว่ามัน mount โฟลเดอร์ไหน · เห็น `hermes-learn-hermes-1` อยู่แล้ว = เคยบูตมาก่อน แปะผลกลับมาก่อนทำต่อ (hermes-data อาจไม่ว่าง) · `error during connect` / `dockerDesktopLinuxEngine` = Docker Desktop ยังไม่เปิด รอ Engine running
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes-data ↔ /opt/data (bind)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง ps): `docker ps` เป็นคำสั่งของ Docker CLI ตรง ๆ ไม่ได้อ่าน compose.yaml
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ขอรายการ container): กรองเฉพาะชื่อที่มี `hermes`
   - ③ **Docker Engine (WSL2) → hermes-data ↔ /opt/data (bind)** (ใครถือ hermes-data อยู่ไหม): Hermes สองตัวเขียนไฟล์ชุดเดียวกันพร้อมกันได้ไม่ปลอดภัย ฐานข้อมูลและไฟล์ล็อกจะชนกัน · *เปรียบเทียบ:* เหมือนพนักงานสองคนใช้สมุดบัญชีเล่มเดียวกันพร้อมกัน ต่างคนต่างเขียนทับกัน
   - ④ **Docker Engine (WSL2) → CMD (cmd.exe)** (ตอบรายการ): container เดิมชื่อ `hermes` ไม่เกี่ยวกับ project `hermes-learn`

#### ขั้นที่ 3: ดู hermes-data ก่อนบูต (ก่อน) 📋

1. **ทำไปเพื่ออะไร:** จดสภาพ "ก่อน" ไว้เทียบ: ตอนนี้โฟลเดอร์ข้อมูลต้องว่าง (บท 20 กล่อง 28)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   dir /a /b D:\hermes-learn\hermes-data
   ```
4. **อธิบาย:** `dir` = รายการไฟล์ · `/a` = รวมไฟล์ทุกแบบ (ไฟล์ซ่อนด้วย) · `/b` = แสดงแค่ชื่อ บรรทัดละชื่อ (bare) อ่านง่ายและเทียบกับกล่อง 9 ได้ · path เต็มจึงรันจากโฟลเดอร์ไหนก็ได้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** โฟลเดอร์ว่าง = ไม่มีบรรทัดไหนเลย (หรือ `File Not Found`) · 📋 แปะผล
   ```text
   File Not Found
   ```
   📋 แปะผลนี้
6. **ถ้า error:** มีไฟล์อยู่แล้ว = เคยบูตมาก่อน หรือเหลือไฟล์ทดลอง แปะรายชื่อกลับมาก่อน (stage2 จะไม่ทับไฟล์ที่มีอยู่แล้ว ผลจะต่างจากบทเรียน) · `The system cannot find the file specified.` = ยังไม่มีโฟลเดอร์ ย้อนบท 02
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data ↔ /opt/data (bind)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (dir /a /b): Windows อ่านรายการในโฟลเดอร์ ยังไม่เกี่ยวกับ Docker
   - ② **Windows (dir / type / findstr) → hermes-data ↔ /opt/data (bind)** (อ่านโฟลเดอร์ข้อมูล): ยังไม่มีใครเขียนอะไร (บท 20 ทับ entrypoint ทุกครั้ง จึงไม่ผ่าน stage2)

#### ขั้นที่ 4: ดู source ของ bind mount ก่อนบูต 📋

1. **ทำไปเพื่ออะไร:** กฎจากบท 20: path ผิด = Docker Desktop สร้างโฟลเดอร์ว่างใหม่ให้เงียบ ๆ จึงต้องดูว่า `source:` ชี้ `hermes-data` จริงก่อน `up`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose config | findstr /c:"source:"
   ```
4. **อธิบาย:** `docker compose config` = พิมพ์ compose ฉบับเต็มหลังแทนค่าจาก `.env` (ไม่สร้างอะไร) · `|` (pipe) = ส่ง output ของคำสั่งซ้ายไปเป็น input ของคำสั่งขวา · `findstr /c:"source:"` = เก็บเฉพาะบรรทัดที่มีคำว่า `source:` ทั้งก้อน (`/c:` = ทั้งข้อความรวมช่องว่าง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ต้องเป็น path นี้ตรงตัวอักษร · 📋 แปะผล
   ```text
           source: D:\hermes-learn\hermes-data
   ```
   📋 แปะผลนี้
6. **ถ้า error:** path ไม่ใช่ `D:\hermes-learn\hermes-data` = แก้ `HERMES_DATA` ใน `.env` (บท 20) **ก่อน** กล่องถัดไป · `required variable HERMES_DATA is missing a value` = ไม่มี `.env` หรืออยู่ผิดโฟลเดอร์ (`cd /d` กล่อง 1) · ไม่มี output = `config` error ให้รัน `docker compose config` เดี่ยว ๆ แล้วแปะ error
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → docker compose (CLI)** (config): compose อ่าน `compose.yaml` + `.env` แล้วแทน `${HERMES_DATA:?...}`
   - ② **docker compose (CLI) → D:\hermes-learn\hermes-docker** (อ่านสองไฟล์): `.env` บอกค่า `HERMES_DATA` (บท 20)
   - ③ **docker compose (CLI) → CMD (cmd.exe)** (pipe เข้า findstr): เครื่องหมาย | เอาผลของคำสั่งแรกไปให้คำสั่งที่สองกรองต่อ แทนที่จะพิมพ์ทั้งหมดออกจอ · *เปรียบเทียบ:* เหมือนเทน้ำผ่านกระชอน เหลือแค่สิ่งที่อยากเห็น

#### ขั้นที่ 5: บูต Hermes ครั้งแรก

1. **ทำไปเพื่ออะไร:** สร้างและเริ่ม container `hermes-learn-hermes-1` ครั้งแรก: ครั้งนี้ไม่ทับ entrypoint จึงผ่าน s6 + stage2 ซึ่งจะเติมไฟล์ลง `hermes-data`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** `up` = สร้าง network + container ตาม compose.yaml แล้วเริ่ม · `-d` = detached รันเบื้องหลัง หน้าต่างไม่ค้าง · ต่างจากบท 20: ไม่มี `--entrypoint` จึงเริ่มที่ `/init` ของ s6 (บท 18) → stage2 → reconcile → gateway · `restart: unless-stopped` ทำให้ Docker Desktop เปิดใหม่แล้ว Hermes ขึ้นเอง จนกว่าจะสั่ง `stop` (กล่อง 29) · เปลี่ยนอะไร: มี container + network ใน Docker และ**ไฟล์จำนวนมากใน hermes-data**
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (Compose v5.7.1) · บน Windows (Compose v2.40.3-desktop.1) หน้าตาเป็นแบบ `[+] Running 2/2` `✔ ... Started` ดูแค่ว่ามีคำว่า Started
   ```text
    Network hermes-learn_default Creating
    Network hermes-learn_default Created
    Container hermes-learn-hermes-1 Creating
    Container hermes-learn-hermes-1 Created
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   
   (หน้าตาแบบ Docker Desktop)
   [+] Running 2/2
    ✔ Network hermes-learn_default     Created
    ✔ Container hermes-learn-hermes-1  Started
   ```
6. **ถ้า error:** `Conflict. The container name "/hermes-learn-hermes-1" is already in use` = มีตัวเดิมค้าง แปะ `docker ps -a` กลับมา · `pull access denied` / ดาวน์โหลดใหม่ = image หายไป (`docker compose pull` บท 20) · `error during connect` = Docker Desktop ยังไม่เปิด · undo: `docker compose down` (ลบ container + network แต่**ไฟล์ใน hermes-data ยังอยู่** ถ้าอยากเริ่มบทใหม่จากศูนย์ ดูหัวข้อ "เริ่มใหม่จากศูนย์" ใน notes)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6-overlay /init (PID 1) → stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind) → container_boot.py (02-reconcile-profiles) → gateway (python, user hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (up -d): compose อ่าน compose.yaml v3 + .env ของบท 20
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (สร้าง network + container แล้ว start): ไม่มี `--entrypoint` ทับ ครั้งนี้จึงบูตเต็ม
   - ③ **Docker Engine (WSL2) → s6-overlay /init (PID 1)** (เริ่ม container → /init): ENTRYPOINT `entrypoint-dispatch.sh` (`Dockerfile:591`) ส่งต่อให้ `/init` ของ s6-overlay เป็น PID 1 (บท 18)
   - ④ **s6-overlay /init (PID 1) → stage2-hook.sh (01-hermes-setup)** (cont-init 01: stage2): รันเป็น root ก่อนบริการอื่น: สร้างโฟลเดอร์, ตั้งเจ้าของ, คัดลอกไฟล์ตั้งต้น, สร้าง API_SERVER_KEY, sync skills
   - ⑤ **stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind)** (เขียนไฟล์ตั้งต้นลง /opt/data): `seed_one` คัดลอกเฉพาะไฟล์ที่**ยังไม่มี** (`stage2-hook.sh:425-427`) · โฟลเดอร์ย่อย `:350`
   - ⑥ **s6-overlay /init (PID 1) → container_boot.py (02-reconcile-profiles)** (cont-init 02: reconcile): `container_boot.py` เห็นว่ายังไม่มี `gateway_state.json` แต่ CMD คือ `gateway run` จึงเขียน intent = running (`container_boot.py:175`)
   - ⑦ **s6-overlay /init (PID 1) → gateway (python, user hermes)** (s6 เริ่ม gateway-default): gateway รันเป็น user `hermes` (UID 10000) ใต้ `s6-supervise` ล้มแล้ว s6 เริ่มใหม่ให้
   - ⑧ **gateway (python, user hermes) → hermes-data ↔ /opt/data (bind)** (gateway เขียน state + log): state.db, gateway_state.json, gateway.pid, logs/gateway.log ...

#### ขั้นที่ 6: ดูสถานะ container 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า container ไม่ล้มวน (ถ้า stage2 พังจะเห็น `Restarting`)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose ps
   ```
4. **อธิบาย:** `ps` ของ compose = เฉพาะ container ของ project ในโฟลเดอร์นี้ (`hermes-learn`) · ดูคอลัมน์ STATUS · ไม่มี PORTS เพราะ compose ของเราไม่เปิด port (บท 25) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ย่อ IMAGE) · STATUS ต้องเป็น `Up ...` · 📋 แปะแถว hermes-learn-hermes-1
   ```text
   NAME                    IMAGE                                          COMMAND                  SERVICE   CREATED          STATUS          PORTS
   hermes-learn-hermes-1   nousresearch/hermes-agent:v0.23.6@sha256:0b…   "/opt/hermes/docker/…"   hermes    45 seconds ago   Up 45 seconds
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `Restarting (1)` หรือ `Exited (1)` = stage2 หรือ gateway ล้ม รัน `docker compose logs hermes` แล้วแปะ 40 บรรทัดสุดท้าย · ไม่มีแถวเลย = อยู่ผิดโฟลเดอร์ (`cd /d` กล่อง 1)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ps): กรองด้วย label `com.docker.compose.project=hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ถามสถานะ): Engine ตอบ State ของ container (บท 15)

#### ขั้นที่ 7: อ่าน log การบูต เฉพาะบรรทัดของ stage2 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าตอนบูตครั้งแรก stage2 ทำอะไรบ้าง โดยกรองเฉพาะบรรทัดสำคัญจาก log หลายร้อยบรรทัด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose logs hermes | findstr /l /i /c:"[stage2]" /c:"reconcile:" /c:"Done:"
   ```
4. **อธิบาย:** `docker compose logs hermes` = log ของ PID 1 (stdout/stderr) ตั้งแต่ container เริ่ม · `findstr /l` = ค้นแบบตัวอักษรตรงตัว (literal) จำเป็นเพราะ `[stage2]` มีวงเล็บเหลี่ยมซึ่งในโหมด regex แปลว่า "ตัวใดตัวหนึ่ง" · `/i` = ไม่สนตัวพิมพ์เล็กใหญ่ (กันบั๊กของ findstr ที่หาหลายคำแบบตรงตัวแล้วบางคำหลุด) · `/c:"..."` หลายตัว = บรรทัดที่มีคำใดคำหนึ่ง · ถ้าเพิ่งรัน `up` ให้รอ 1-2 นาที (บน Windows การคัดลอก skills ผ่าน 9p ช้ากว่า cloud) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · บรรทัดสำคัญ: `Fixing ownership`, `Generated API_SERVER_KEY`, `Done: 44 new`, `Setup complete`, `reconcile: ... action=started` · 📋 แปะผล
   ```text
   hermes-1  | [stage2] Fixing ownership of /opt/data (targeted) to hermes (10000)
   hermes-1  | [stage2] Generated API_SERVER_KEY for the loopback gateway api_server
   hermes-1  | [stage2] dependency environment: base
   hermes-1  | [stage2] collected 0 unused dependency generations
   hermes-1  | [stage2] Warning: default plugins not settled; continuing
   hermes-1  | Done: 44 new, 0 updated, 0 unchanged. 44 total bundled.
   hermes-1  | [stage2] Using pinned Chromium binary: /opt/hermes/tools/chromium-1254/chrome-linux64/chrome
   hermes-1  | [stage2] Setup complete; starting user services
   hermes-1  | reconcile: profile=default prior_state=running action=started
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีบรรทัด `Setup complete` = stage2 ยังไม่จบหรือล้ม รอ 1 นาทีแล้วรันใหม่ ถ้ายังไม่มีให้แปะ `docker compose logs --tail 40 hermes` · มี `[stage2] Warning: ...` เพิ่มจากตัวอย่าง = แปะกลับมา · บรรทัด `default plugins not settled` ขึ้นใน cloud เพราะ cloud ต่ออินเทอร์เน็ตไปหา catalog ของ plugin ไม่ได้ เครื่องที่ต่อได้ (เช่นเครื่องผู้เรียน) จะไม่มีบรรทัดนี้ และติดตั้ง plugin ตั้งต้นให้ (กล่อง 12) · `FINDSTR: Bad command line` = เครื่องหมายคำพูดไม่ครบ copy ด้วยปุ่ม copy
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → s6-overlay /init (PID 1) → stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind) → skills_sync.py → container_boot.py (02-reconcile-profiles)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (logs | findstr): compose ขอ log จาก Engine แล้ว `findstr` กรอง
   - ② **s6-overlay /init (PID 1) → stage2-hook.sh (01-hermes-setup)** (Fixing ownership): `/opt/data` ยังไม่ใช่ของ UID 10000 (`stage2-hook.sh:228` `needs_chown`) จึง chown เฉพาะตัวโฟลเดอร์ + โฟลเดอร์ย่อยของ Hermes ไม่ chown ทั้งต้น (กันไฟล์ของคุณเสีย)
   - ③ **stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind)** (Generated API_SERVER_KEY): Hermes สร้างรหัสผ่านให้ช่องทางควบคุมภายในของตัวเองอัตโนมัติ และเก็บในไฟล์ .env ของ Hermes ซึ่งเป็นความลับ · *เปรียบเทียบ:* เหมือนร้านทำกุญแจประตูหลังร้านดอกใหม่ในวันเปิดร้าน แล้วแขวนไว้ในตู้เซฟ ไม่ใช่ติดไว้หน้าร้าน
   - ④ **stage2-hook.sh (01-hermes-setup) → skills_sync.py** (sync skills): `tools/skills_sync.py` (`stage2-hook.sh:776`) คัดลอก skill ที่มากับ image ลง `/opt/data/skills` และจด hash ใน `.bundled_manifest`
   - ⑤ **stage2-hook.sh (01-hermes-setup) → s6-overlay /init (PID 1)** (Setup complete): stage2 จบ (`:799`) s6 จึงไปสคริปต์ cont-init ถัดไป
   - ⑥ **s6-overlay /init (PID 1) → container_boot.py (02-reconcile-profiles)** (reconcile): ตอนบูต Hermes ดูไฟล์บันทึกว่า gateway ควรรันอยู่ไหม ครั้งแรกยังไม่มีไฟล์ จึงดูจากคำสั่งใน compose.yaml แทน แล้วจดไว้ให้ครั้งหน้า · *เปรียบเทียบ:* เหมือนผู้จัดการกะเปิดสมุดดูว่าเมื่อวานสั่งให้แคชเชียร์เข้างานไหม สมุดยังว่างก็ดูจากใบสั่งงานหลักแทน แล้วจดลงสมุด

#### ขั้นที่ 8: ดู log สดแบบ follow

1. **ทำไปเพื่ออะไร:** เห็น log ใหม่ไหลเข้ามาเรื่อย ๆ แบบเรียลไทม์ (ใช้บ่อยตอนบท 23-24 คุยกับ Hermes)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose logs -f --tail 20 hermes
   ```
4. **อธิบาย:** `-f` = follow ค้างหน้าจอไว้แล้วพิมพ์บรรทัดใหม่ทันทีที่เกิด · `--tail 20` = เริ่มจาก 20 บรรทัดล่าสุด (ไม่ต้องย้อนทั้งหมด) · **ออกด้วย Ctrl+C** = หยุดดูเท่านั้น container ยังรันต่อ · log ชุดนี้คือ stdout ของ container (ข้อความต้อนรับ, s6) ส่วน log ละเอียดของ gateway อยู่ในไฟล์ `hermes-data\logs\` (กล่อง 17) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัดบางบรรทัด) · บรรทัด `⚠ install out of sync (pnpm ...)` ขึ้นทุกครั้งที่เรียก `hermes` ใน image นี้ ไม่ทำให้ gateway ล้ม (ดูหัวข้อ 2) · กด Ctrl+C แล้ว prompt กลับมา
   ```text
   hermes-1  | s6-rc: info: service legacy-services successfully started
   hermes-1  | ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   hermes-1  | → gateway is now running under s6 supervision (auto-restart on crash,
   hermes-1  |   dashboard supervised alongside if HERMES_DASHBOARD is set).
   hermes-1  |   This is the recommended setup for the s6 container image — the
   hermes-1  |   gateway will keep running even if it crashes.
   hermes-1  |   Use `--no-supervise` (or HERMES_GATEWAY_NO_SUPERVISE=1) to opt out
   hermes-1  |   and get the pre-s6 foreground behavior instead.
   hermes-1  | ┌─────────────────────────────────────────────────────────┐
   hermes-1  | │           ☤ Hermes Gateway Starting...                 │
   hermes-1  | └─────────────────────────────────────────────────────────┘
   ```
6. **ถ้า error:** กด Ctrl+C แล้ว prompt ไม่กลับ = กด Enter อีกครั้ง หรือปิดหน้าต่างแล้วเปิด CMD ใหม่ (container ยังรันอยู่) · ไม่มีอะไรขึ้นใหม่ = ปกติ gateway ว่าง ยังไม่มีใครคุยด้วย
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → main-wrapper.sh → hermes gateway run → gateway (python, user hermes) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (logs -f): เปิดสายค้างไว้กับ Engine
   - ② **main-wrapper.sh → hermes gateway run → gateway (python, user hermes)** (gateway run ถูกส่งให้ s6): คำสั่ง gateway run ใน compose ไม่ได้เป็นตัวทำงานเอง มันแค่ส่งงานให้ s6 ดูแล แล้วตัวเองนั่งรอเฉย ๆ · *เปรียบเทียบ:* เหมือนพนักงานที่ได้ใบสั่ง ส่งต่อให้หัวหน้ากะจัดคนทำ แล้วยืนเฝ้าประตูไว้เฉย ๆ ให้ร้านยังเปิดอยู่
   - ③ **main-wrapper.sh → hermes gateway run → Docker Engine (WSL2)** (ตัวหลักกลายเป็น sleep infinity): `gateway.py:4858` `os.execvp("sleep", ...)` ให้ main program ไม่จบ container จึงไม่ปิด (ยืนยันคำถามค้างบท 18 ด้วยของจริง กล่อง 20)
   - ④ **Docker Engine (WSL2) → CMD (cmd.exe)** (บรรทัดใหม่ไหลมาเรื่อย ๆ): Ctrl+C ตัดสายนี้ ไม่ได้หยุด container

#### ขั้นที่ 9: ดู hermes-data หลังบูต (หลัง) 📋

1. **ทำไปเพื่ออะไร:** เทียบกับกล่อง 3: เห็นไฟล์ทั้งหมดที่บูตครั้งแรกสร้าง (สื่อหลักของบทนี้)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   dir /a /b D:\hermes-learn\hermes-data
   ```
4. **อธิบาย:** คำสั่งเดียวกับกล่อง 3 · ตอนนี้มีราว 50 รายการ · ตารางในหัวข้อ 4 บอกว่าแต่ละไฟล์ใครสร้างและใช้ทำอะไร · ชื่อที่ขึ้นต้นด้วยจุด (`.env`, `.local`) ไม่ใช่ไฟล์ซ่อนบน Windows แต่ใส่ `/a` ไว้กันพลาด · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน (รายชื่อจาก `ls -la` กล่อง 23 ตอน 06:49 UTC) · ต่างจาก cloud: **ไม่มีไฟล์ `-wal` / `-shm`** (9p, กล่อง 18), มี `plugins\` ที่ติดตั้ง plugin ตั้งต้นแล้ว + `plugin-data\` และ `models_dev_cache.json` (6.8 MB รายชื่อ model ที่ดาวน์โหลดมา, `agent/models_dev.py`) เพราะเครื่องต่ออินเทอร์เน็ตได้ · 📋 แปะรายชื่อทั้งหมด
   ```text
   .env
   .local
   SOUL.md
   audio_cache
   auth.lock
   backups
   cache
   channel_directory.json
   config.yaml
   cron
   gateway-starts.log
   gateway.lock
   gateway.pid
   gateway.sock
   gateway_state.json
   home
   hooks
   image_cache
   installs
   kanban
   kanban.db
   kanban.db.dispatch.lock
   kanban.db.init.lock
   logs
   memories
   models_dev_cache.etag
   models_dev_cache.json
   pairing
   pending_messages
   plans
   platforms
   plugin-data
   plugin-update-checks
   plugins
   response_store.db
   runs_idempotency.db
   runtime
   sessions
   skills
   skins
   state
   state.db
   state.db.fts_rebuild.lock
   state.db.quarantine.lock
   workspace
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ยังว่าง = container ยังบูตไม่เสร็จหรือ bind ผิดที่ (ย้อนกล่อง 4 และ 7) · มีแค่ไม่กี่ไฟล์ = stage2 ล้มกลางทาง แปะ `docker compose logs --tail 40 hermes`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind) → gateway (python, user hermes)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (dir /a /b): Windows อ่านโฟลเดอร์ผ่าน NTFS ตรง ๆ ไม่ผ่าน Docker
   - ② **stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind)** (ไฟล์จาก stage2): ไฟล์ตั้งต้น + โฟลเดอร์ว่าง
   - ③ **gateway (python, user hermes) → hermes-data ↔ /opt/data (bind)** (ไฟล์จาก gateway): ฐานข้อมูล SQLite, ไฟล์สถานะ, ไฟล์ล็อก
   - ④ **hermes-data ↔ /opt/data (bind) → Windows (dir / type / findstr)** (Windows เห็นไฟล์ที่ container เขียน): bind mount = ไฟล์ชุดเดียวกันสองชื่อ (บท 13, 20)

#### ขั้นที่ 10: เปิด hermes-data ใน VS Code

1. **ทำไปเพื่ออะไร:** ใช้ Explorer ด้านซ้ายของ VS Code ไล่ดูต้นไม้โฟลเดอร์ และเปิดไฟล์อ่านในกล่องต่อ ๆ ไป
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data
   ```
4. **อธิบาย:** `code <โฟลเดอร์>` = เปิดโฟลเดอร์ทั้งก้อนเป็น workspace · ถ้า VS Code ถามว่า **Do you trust the authors** ตอบ Yes ได้ (เป็นไฟล์ของคุณเอง) · **กติกาของบทนี้: อ่านอย่างเดียว ห้ามแก้หรือบันทึกไฟล์** ขณะ Hermes รันอยู่ (แก้ config จริงในบท 22) · **ห้ามแปะเนื้อ `.env` ให้ใคร** มี API_SERVER_KEY · เปลี่ยนอะไร: ไม่เปลี่ยน (ถ้าไม่กดบันทึก)
5. **ผลที่ควรเห็น:** หน้าต่าง VS Code ใหม่ เห็นโฟลเดอร์ `skills`, `logs`, `sessions` ... และไฟล์ `config.yaml`, `SOUL.md`
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ หรือย้อนบท 03 · เผลอแก้ไฟล์ = กด Ctrl+Z จนกลับ แล้วปิดแท็บเลือก **Don't Save**
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-data ↔ /opt/data (bind)
   - ① **CMD (cmd.exe) → VS Code** (เปิดโฟลเดอร์): VS Code อ่านจาก NTFS ตรง ๆ เหมือน `dir`
   - ② **VS Code → hermes-data ↔ /opt/data (bind)** (อ่านอย่างเดียว): ไฟล์เดียวกับที่ gateway กำลังใช้ แก้ตอนนี้อาจชนกับ Hermes

#### ขั้นที่ 11: อ่าน SOUL.md

1. **ทำไปเพื่ออะไร:** ไฟล์ "ตัวตน" ของ agent ที่ stage2 คัดลอกมาให้ เป็นข้อความระบบที่ Hermes ใช้กำหนดนิสัยการตอบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\SOUL.md
   ```
4. **อธิบาย:** `type` = พิมพ์เนื้อไฟล์ข้อความออกจอ (CMD) · ไฟล์นี้คัดลอกจาก `docker/SOUL.md` ใน image (`stage2-hook.sh:427`) เพราะยังไม่มี · แก้ไฟล์นี้ได้ในภายหลังเพื่อเปลี่ยนบุคลิก (บทใน phase prompt) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ภาษาอังกฤษ 1 ย่อหน้ายาว 668 byte ตัดท้าย)
   ```text
   You are Hermes Agent, built by Nous Research. Be direct: match the length of your reply to the weight of the ask — a one-line question gets a one-line answer, and finished work gets a short report of what changed, what's verified, and what's left, never a replay of the process. No filler ("Great question," "I'd be happy to"), no restating the request back, ...
   ```
6. **ถ้า error:** `The system cannot find the file specified.` = stage2 ยังไม่ถึงขั้น seed (กล่อง 7) · ตัวอักษรแปลก ๆ เช่น `â€”` = CMD แสดง UTF-8 ไม่ได้ ไม่ใช่ไฟล์เสีย เปิดใน VS Code แทน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind) → CMD (cmd.exe) → Windows (dir / type / findstr)
   - ① **stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind)** (seed_one SOUL.md): คัดลอกเฉพาะเมื่อยังไม่มีไฟล์ (`[ ! -f ]`) แก้แล้วบูตใหม่ ของคุณไม่ถูกทับ
   - ② **CMD (cmd.exe) → Windows (dir / type / findstr)** (type): อ่านไฟล์ผ่าน NTFS

#### ขั้นที่ 12: เทียบ config.yaml กับตัวอย่างใน image

1. **ทำไปเพื่ออะไร:** ดูว่า stage2 คัดลอก `cli-config.yaml.example` มาเป็น `config.yaml` แล้ว**มีอะไรมาแก้ต่อ**ตอนบูต
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes diff /opt/hermes/cli-config.yaml.example /opt/data/config.yaml
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ที่รันอยู่ (บท 15) · `diff A B` (GNU diff 3.10 ใน image) = พิมพ์ทุกจุดที่ต่าง: `<` = บรรทัดจากไฟล์ A (ต้นฉบับใน image `/opt/hermes` อ่านอย่างเดียว), `>` = บรรทัดจากไฟล์ B (ใน hermes-data), `77a78,80` = หลังบรรทัด 77 ของ A **เพิ่ม** (a = add) บรรทัด 78-80 ของ B, `82c85` = บรรทัด 82 **เปลี่ยน** (c = change) เป็น 85 · ไม่เทียบด้วย `fc` บน Windows เพราะ Git บน Windows อาจแปลงบรรทัดใน submodule เป็น CRLF (บท 04) · **สิ่งที่เห็น:** stage2 seed ไฟล์ (`stage2-hook.sh:426`) แล้วขั้น default plugins (`:678`) ดึงรายชื่อ plugin ล่าสุดจากอินเทอร์เน็ต ติดตั้ง `hermes-mobile-app-connector` และเปิดใช้ใต้ `plugins:` จากนั้นจดชื่อไว้ท้ายไฟล์ที่ `_default_plugins_installed` (`hermes_cli/default_plugins.py:51`, `_record()` `:146`) เพื่อไม่ติดตั้งซ้ำแม้คุณถอดออกภายหลัง · การเขียน YAML ใหม่ตัดช่องว่างท้ายบรรทัดและเขียน `null` เป็นค่าว่าง (ความหมายเท่าเดิม) · ทุกครั้งที่ไฟล์เปลี่ยนแล้วโหลดผ่าน Hermes เก็บสำเนา `backups\config\config.yaml.good.<เวลา>` (`hermes_cli/config.py:2157`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน (ต่ออินเทอร์เน็ตได้) · ใน cloud ที่ต่อ catalog ไม่ได้ ไม่มีอะไรต่างเลย (`diff` เงียบ) · ดูสำเนาได้ด้วย `dir /b D:\hermes-learn\hermes-data\backups\config` (เครื่องผู้เรียนมี 3 ไฟล์ `config.yaml.good.20261208-0642xx`)
   ```text
   77a78,80
   >   enabled:
   >     - hermes-mobile-app-connector
   >   disabled: []
   82c85
   <   
   ---
   > 
   114c117
   <   
   ---
   > 
   722c725
   <   
   ---
   > 
   798c801
   <   codex_responses_compact_threshold: null
   ---
   >   codex_responses_compact_threshold:
   1043c1046
   <   
   ---
   > 
   1050c1053
   <   
   ---
   > 
   1072c1075
   < max_concurrent_sessions: null
   ---
   > max_concurrent_sessions:
   1382c1385
   <   
   ---
   > 
   2463a2467,2468
   > _default_plugins_installed:
   >   - hermes-mobile-app-connector
   ```
6. **ถ้า error:** ไม่มี output เลย = ไฟล์เหมือนต้นฉบับทุก byte (ต่อ catalog ไม่ได้ เหมือน cloud) ไม่ใช่ error · เห็นบรรทัดอื่นนอกจากตัวอย่าง = แปะกลับมา (อาจเผลอแก้ไฟล์ใน VS Code) · `service "hermes" is not running` = container หยุดอยู่ (กล่อง 6)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (exec diff): exec เข้า container ที่รันอยู่
   - ② **stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind)** (seed_one config.yaml): `stage2-hook.sh:426` คัดลอกครั้งเดียวตอนยังไม่มีไฟล์ ตอนนี้ยังเหมือนต้นฉบับ
   - ③ **stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind)** (default plugins เขียน config): Hermes ไม่ได้แค่คัดลอกไฟล์ตั้งค่า แต่ยังเขียนต่อเองตอนบูตเพื่อจำว่าติดตั้ง plugin ตั้งต้นไปแล้ว ไฟล์ config จึงเป็นของที่ทั้งคุณและ Hermes เขียน · *เปรียบเทียบ:* เหมือนใบตั้งค่าที่ร้านแจกให้ แล้วพนักงานเขียนโน้ตเพิ่มท้ายใบว่า 'ติดตั้งเครื่องรับบัตรให้แล้ว' จะได้ไม่ติดซ้ำ
   - ④ **Docker Engine (WSL2) → CMD (cmd.exe)** (diff พิมพ์จุดที่ต่าง):  = hermes-data

#### ขั้นที่ 13: ดูหัวข้อหลักใน config.yaml

1. **ทำไปเพื่ออะไร:** ไฟล์ยาว 2,463 บรรทัด ดูแค่หัวข้อชั้นบนสุดที่จะใช้บ่อยก่อน (model, terminal, memory)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   findstr /n /b /l /i "_config_version: model: terminal: memory:" D:\hermes-learn\hermes-data\config.yaml
   ```
4. **อธิบาย:** `findstr` ไม่มี `/c:` และคั่นคำด้วยช่องว่าง = หา**คำใดคำหนึ่ง**ในสี่คำ · `/n` = ใส่เลขบรรทัด · `/b` = ต้องอยู่ต้นบรรทัด (หัวข้อชั้นบนสุดใน YAML ไม่เยื้อง) · `/l` = ค้นแบบตรงตัว · `/i` = ไม่สนตัวพิมพ์เล็กใหญ่ (ใส่กันบั๊กของ findstr ที่หาหลายคำแบบตรงตัวแล้วบางคำหลุด) · ค้นไฟล์เดียวจึงไม่มีชื่อไฟล์นำหน้า มีแค่ `เลขบรรทัด:` · `_config_version: 56` = เวอร์ชันโครง config ที่ stage2 ใช้ migrate ตอนอัปเดต image (`stage2-hook.sh` ส่วน docker_config_migrate) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน · บน cloud (ยังไม่มี plugin) ได้ 10 / 78 / 437 / 1040 เพราะเครื่องผู้เรียนมี 3 บรรทัด `plugins.enabled` แทรกก่อน `model:` (กล่อง 12) · เปิดบรรทัด 84 ใน VS Code (Ctrl+G) จะเห็น `default: "anthropic/claude-opus-4.6"` = model ตั้งต้น (ยังไม่มี API key จึงยังใช้ไม่ได้ บท 22)
   ```text
   10:_config_version: 56
   81:model:
   440:terminal:
   1043:memory:
   ```
6. **ถ้า error:** ได้มากกว่า 4 บรรทัด = แปะกลับมา (ไฟล์อาจถูกแก้) · ไม่มี output = path ผิด หรือไฟล์ยังไม่ถูกสร้าง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data ↔ /opt/data (bind)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (findstr): ค้นในไฟล์ข้อความบน Windows ตรง ๆ
   - ② **Windows (dir / type / findstr) → hermes-data ↔ /opt/data (bind)** (อ่าน config.yaml): หัวข้อชั้นบนสุดมีราว 30 หัวข้อ (`cli-config.yaml.example`)

#### ขั้นที่ 14: เช็กว่ามี API_SERVER_KEY โดยไม่พิมพ์ค่าออกมา 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า stage2 สร้าง key แล้ว โดยไม่ทำให้ความลับโผล่บนจอหรือในแชต
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   findstr /b /c:"API_SERVER_KEY=" D:\hermes-learn\hermes-data\.env > nul && echo has API_SERVER_KEY
   ```
4. **อธิบาย:** `findstr /b /c:"API_SERVER_KEY="` = หาบรรทัดที่ขึ้นต้นด้วย `API_SERVER_KEY=` · `> nul` = ทิ้ง output ลงถังขยะของ Windows **ค่า key จึงไม่ขึ้นจอ** · `&& echo ...` = พิมพ์ข้อความเฉพาะตอนหาเจอ (findstr เจอ = รหัส 0) · ไฟล์นี้คือ `.env` ของ **Hermes** (คนละไฟล์กับ `hermes-docker\.env` ของ compose) ยาว 543 บรรทัด ส่วนใหญ่เป็นคอมเมนต์จาก `.env.example` บท 22 จะใส่ API key ของ provider ที่นี่ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน · ถ้าไม่มี key จะไม่มี output เลย · 📋 แปะผล (ปลอดภัย ไม่มีค่า key)
   ```text
   has API_SERVER_KEY
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มี output = ไม่มี key แปะ log บรรทัด `[stage2]` (กล่อง 7) กลับมา · **อย่ารัน** `type ...\.env` หรือ `findstr` แบบไม่มี `> nul` แล้วแปะ เพราะจะเห็นค่า key · ถ้าเผลอแปะไปแล้ว: หยุด container ลบบรรทัด `API_SERVER_KEY=...` ใน `hermes-data\.env` แล้วบูตใหม่ stage2 จะสร้างใหม่ให้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind) → CMD (cmd.exe) → Windows (dir / type / findstr)
   - ① **stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind)** (สร้าง .env + key): `(umask 077 && seed_one .env .env.example)` (`stage2-hook.sh:425`) แล้วต่อท้าย key ที่สุ่ม (`:500`) และ `chmod 600` (`:591`)
   - ② **CMD (cmd.exe) → Windows (dir / type / findstr)** (findstr > nul): เราถามแค่ว่ามีไหม ไม่ขอดูค่า ผลค้นหาถูกโยนทิ้ง เหลือแค่คำตอบใช่/ไม่ใช่ · *เปรียบเทียบ:* เหมือนถามพนักงานว่ามีกุญแจในตู้เซฟไหม โดยไม่ให้หยิบกุญแจออกมาโชว์

#### ขั้นที่ 15: อ่าน gateway_state.json 📋

1. **ทำไปเพื่ออะไร:** ไฟล์สถานะที่ gateway เขียนเรื่อย ๆ: อยากให้รันไหม, รันอยู่ไหม, platform ไหนต่ออยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\gateway_state.json
   ```
4. **อธิบาย:** JSON บรรทัดเดียว · `desired_state` = ความตั้งใจ (running/stopped) ที่ reconcile อ่านตอนบูตครั้งหน้า · `migrated_from: legacy-container-cmd` = ไฟล์นี้ถูกสร้างครั้งแรกโดย `_maybe_migrate_legacy_gateway_run_state()` (`container_boot.py:175`) เพราะ CMD ของเราคือ `gateway run` · `api_server` ฟัง `127.0.0.1:8642` = ใน container เท่านั้น (บท 14, ไม่มี ports) · `code_sha` = commit ที่ปักหมุด · gateway เขียนทับไฟล์นี้ (`gateway/status.py:40`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน (ตัด `...`) · เปิดใน VS Code แล้วกด Shift+Alt+F จัดรูป JSON ให้อ่านง่าย (อย่าบันทึก) · 📋 แปะเฉพาะ `"gateway_state":...` ถึง `"migrated_from":...`
   ```text
   {"gateway_state":"running","desired_state":"running","timestamp":1796712154,"migrated_from":"legacy-container-cmd","updated_at":"2026-12-08T06:47:19.379829+00:00","platforms":{"api_server":{"state":"connected", ... "listener_base":"http://127.0.0.1:8642", ...}},"kind":"hermes-gateway","pid":201,"argv":["hermes","gateway","run","--replace"], ... "code_sha":"a6d60eda2aa6d0bf59189a79647ca8e35600a141","code_version":"0.23.6","multiplex_standalone_reason":"only one profile exists (nothing to multiplex)", ...}
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีไฟล์ = reconcile ไม่ได้ seed และ gateway ยังไม่ขึ้น แปะ `docker compose logs --tail 40 hermes` · `"state":"fatal"` ที่ api_server = แปะ `logs\errors.log` กลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** container_boot.py (02-reconcile-profiles) → hermes-data ↔ /opt/data (bind) → gateway (python, user hermes) → CMD (cmd.exe) → Windows (dir / type / findstr)
   - ① **container_boot.py (02-reconcile-profiles) → hermes-data ↔ /opt/data (bind)** (seed intent ครั้งแรก): ยังไม่มีไฟล์ + CMD = gateway run → เขียน running (`container_boot.py:189-195`)
   - ② **gateway (python, user hermes) → hermes-data ↔ /opt/data (bind)** (gateway เติมรายละเอียด): pid, platform, metrics, commit (`gateway/status.py:40` `_RUNTIME_STATUS_FILE`)
   - ③ **CMD (cmd.exe) → Windows (dir / type / findstr)** (type): อ่านผ่าน NTFS

#### ขั้นที่ 16: อ่าน container-boot.log 📋

1. **ทำไปเพื่ออะไร:** log หนึ่งบรรทัดต่อการบูตหนึ่งครั้ง: ใช้นับว่า container บูตมากี่ครั้งและแต่ละครั้งตัดสินใจอะไร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\logs\container-boot.log
   ```
4. **อธิบาย:** เขียนโดย `container_boot.py:435` · `prior_state=running` = intent ที่อ่านได้ · `action=started` = สั่ง s6 เริ่ม gateway-default · `prior_exit=unknown` = ครั้งแรกยังไม่มีประวัติการปิด (กล่อง 28 จะเห็น `clean`) · เวลาเป็น UTC (`+0000`) บวก 7 ชั่วโมงเป็นเวลาไทย · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน · ตอนนี้ต้องมี 1 บรรทัด · 📋 แปะผล
   ```text
   2026-12-08T06:42:34+0000 profile=default prior_state=running action=started prior_exit=unknown folded_into_root=False
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ logs (บูตยังไม่เสร็จ)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** container_boot.py (02-reconcile-profiles) → hermes-data ↔ /opt/data (bind) → CMD (cmd.exe) → Windows (dir / type / findstr)
   - ① **container_boot.py (02-reconcile-profiles) → hermes-data ↔ /opt/data (bind)** (เขียน 1 บรรทัด/บูต): เกินขนาดจะหมุนเป็น `container-boot.log.1` (`container_boot.py:423-438`)
   - ② **CMD (cmd.exe) → Windows (dir / type / findstr)** (type): อ่านผ่าน NTFS

#### ขั้นที่ 17: อ่าน logs\gateway.log 📋

1. **ทำไปเพื่ออะไร:** log ของ gateway ตัวจริง (ละเอียดกว่า `docker compose logs`) เห็นลำดับการเริ่มของ gateway
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\logs\gateway.log
   ```
4. **อธิบาย:** Hermes มี log 3 ไฟล์ตั้งต้น (`hermes_logging.py:427-429`): `agent.log` (ทุกอย่างตั้งแต่ระดับที่ตั้งไว้ ค่าเริ่มต้น INFO), `errors.log` (เฉพาะ WARNING ขึ้นไป), `gateway.log` (เฉพาะ logger กลุ่ม gateway: `gateway`, `hermes_plugins`, `plugins.platforms` ... `hermes_logging.py:335` และเฉพาะตอนรันเป็น gateway) · ทุกไฟล์ผ่าน `RedactingFormatter` ปิดบังความลับก่อนเขียน (บรรทัด `Secret redaction: ENABLED`) · เวลาใน log เป็นเวลาของ container ซึ่งเป็น UTC (`HERMES_TIMEZONE` ใช้กับเวลาที่ Hermes บอก agent ไม่ใช่เวลาใน log) · ลงลึกบท 24 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน (ตัดบางบรรทัด) · `Γ£ô` คือเครื่องหมาย ✓ ที่ CMD แสดงผิดเพราะ codepage ของ CMD ไม่ใช่ UTF-8 (ไฟล์ไม่เสีย เปิดใน VS Code จะเห็น ✓) · บรรทัดที่ควรเห็น: `control socket listening at /opt/data/gateway.sock`, `API server listening on http://127.0.0.1:8642`, `Gateway running with 1 platform(s)` · 📋 แปะ 5 บรรทัดแรก
   ```text
   2026-12-08 06:42:49,099 INFO gateway.control_socket: Gateway control socket listening at /opt/data/gateway.sock
   2026-12-08 06:42:49,936 INFO gateway.run: Starting Hermes Gateway...
   2026-12-08 06:42:49,958 INFO gateway.run: Session storage: /opt/data/sessions
   2026-12-08 06:42:49,969 INFO gateway.run: Secret redaction: ENABLED (tool output, logs, and chat responses are scrubbed before delivery)
   2026-12-08 06:42:50,633 INFO gateway.platforms.api_server: [Api_Server] API server listening on http://127.0.0.1:8642 (model: hermes-agent)
   2026-12-08 06:42:50,704 INFO gateway.run: Γ£ô api_server connected
   2026-12-08 06:42:51,094 INFO gateway.run: Gateway running with 1 platform(s)
   2026-12-08 06:42:52,851 INFO gateway.run: Model context warmed: anthropic/claude-opus-4.6 -> 1000000 tokens (detected)
   2026-12-08 06:42:55,709 INFO gateway.run: Cron scheduler will tick 1 profile(s): ['default']
   2026-12-08 06:42:55,729 INFO gateway.run: Gateway housekeeping started (interval=60s)
   ```
   📋 แปะผลนี้
6. **ถ้า error:** มีคำว่า `ERROR` หรือ `Traceback` = แปะ 20 บรรทัดรอบ ๆ กลับมา · เห็น WARNING `Control socket cannot be used in /opt/data ... private temp directory` ก่อนบรรทัด `listening at` = ทางสำรองของ Docker Desktop ไม่ใช่ error ดูกล่อง 19
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** gateway (python, user hermes) → hermes-data ↔ /opt/data (bind) → CMD (cmd.exe) → Windows (dir / type / findstr)
   - ① **gateway (python, user hermes) → hermes-data ↔ /opt/data (bind)** (logging → 3 ไฟล์): `hermes_logging.py:427-429` หมุนไฟล์ที่ 5 MB × 3 สำหรับ gateway.log
   - ② **CMD (cmd.exe) → Windows (dir / type / findstr)** (type): อ่านผ่าน NTFS

#### ขั้นที่ 18: ดูไฟล์ฐานข้อมูล (WAL หรือไม่) 📋

1. **ทำไปเพื่ออะไร:** พิสูจน์สิ่งที่บท 20 อ่านจากโค้ด: บน bind mount แบบ 9p ของ Windows Hermes ไม่เปิด WAL จึงไม่ควรมีไฟล์ `-wal` / `-shm`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   dir /b D:\hermes-learn\hermes-data\*.db*
   ```
4. **อธิบาย:** `*.db*` = wildcard ชื่ออะไรก็ได้ที่มี `.db` ตามด้วยอะไรก็ได้ · SQLite โหมด WAL จะมีไฟล์คู่ `ชื่อ.db-wal` และ `ชื่อ.db-shm` · Hermes อ่าน `/proc/self/mountinfo` เห็น `9p` (บท 20 กล่อง 18) ซึ่งอยู่ใน `_CROSS_VM_FSTYPES` (`sqlite_support.py:212`) จึงตั้ง journal เป็น DELETE แทน (`:423-431`) · ใน cloud ระบบไฟล์เป็น ext4 จึงยังใช้ WAL · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน: **ไม่มี `-wal` / `-shm` ตรงตามโค้ด** · cloud (ext4) มี WAL ให้เทียบด้านล่าง · 📋 แปะผล
   ```text
   kanban.db
   kanban.db.dispatch.lock
   kanban.db.init.lock
   response_store.db
   runs_idempotency.db
   state.db
   state.db.fts_rebuild.lock
   state.db.quarantine.lock
   
   (ผลจริงจาก cloud, ext4: มี WAL)
   kanban.db
   kanban.db-shm
   kanban.db-wal
   kanban.db.dispatch.lock
   kanban.db.init.lock
   response_store.db
   response_store.db-shm
   response_store.db-wal
   runs_idempotency.db
   runs_idempotency.db-shm
   runs_idempotency.db-wal
   state.db
   state.db-shm
   state.db-wal
   state.db.fts_rebuild.lock
   state.db.quarantine.lock
   ```
   📋 แปะผลนี้
6. **ถ้า error:** บน Windows เห็น `state.db-wal` = ผลต่างจากโค้ดที่อ่าน แปะกลับมา (ข้อมูลอาจเสียได้ จะหาทางแก้ร่วมกัน) · เห็น `state.db-journal` ชั่วคราว = ปกติของโหมด DELETE (ไฟล์ชั่วคราวระหว่างเขียน)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** gateway (python, user hermes) → hermes-data ↔ /opt/data (bind) → CMD (cmd.exe) → Windows (dir / type / findstr)
   - ① **gateway (python, user hermes) → hermes-data ↔ /opt/data (bind)** (เปิด SQLite): `_mountinfo_fstype()` (`sqlite_support.py:262`) อ่านชนิดระบบไฟล์ของโฟลเดอร์ฐานข้อมูล
   - ② **gateway (python, user hermes) → hermes-data ↔ /opt/data (bind)** (เลือก journal mode): WAL เป็นโหมดเร็วของ SQLite ที่ต้องใช้หน่วยความจำร่วมกัน ข้ามจาก Linux VM ไป Windows แล้วใช้ไม่ได้จริง Hermes เลยเลือกโหมดธรรมดาที่ช้ากว่าแต่ปลอดภัย · *เปรียบเทียบ:* เหมือนจดบัญชีด้วยกระดาษทดก่อนค่อยลอกลงสมุด ถ้ากระดาษทดอยู่คนละห้องกับสมุดจะลอกผิด เลยเขียนลงสมุดตรง ๆ แทน
   - ③ **CMD (cmd.exe) → Windows (dir / type / findstr)** (dir *.db*): นับไฟล์คู่ -wal / -shm

#### ขั้นที่ 19: ดู control socket ของ gateway 📋

1. **ทำไปเพื่ออะไร:** gateway เปิดช่องควบคุม (unix socket) ไว้ให้คำสั่ง `hermes` คุยด้วย บน Docker Desktop อาจสร้างใน hermes-data ไม่ได้ จึงมีทางสำรอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   dir /b D:\hermes-learn\hermes-data\gateway.sock*
   ```
4. **อธิบาย:** unix socket = ไฟล์พิเศษที่โปรแกรมใช้คุยกันในเครื่องเดียวกัน · Hermes พยายามสร้างที่ `/opt/data/gateway.sock` ก่อน ถ้าระบบไฟล์ไม่ยอม (คอมเมนต์ในโค้ดบอกว่า bind mount ของ Docker Desktop ปฏิเสธได้ `gateway/control_socket.py:41-46`) `_start_posix` จับ error นั้น (`:262-276`) เขียน WARNING `Control socket cannot be used in /opt/data ...; listening in a private temp directory` แล้วไปสร้างในโฟลเดอร์ชั่วคราวส่วนตัว (`$XDG_RUNTIME_DIR` ก่อน ไม่มีค่อย `/tmp` ตาม `_fallback_socket_path()` `:74`) และเขียนไฟล์ชี้ทาง `gateway.sock.path` (`:33-34`) · เปลี่ยนอะไร: ไม่เปลี่ยน · **ผลจริงบน Windows:** bind 9p ของ Docker Desktop (Compose v2.40.3-desktop.1) ยอมให้สร้าง socket ตรง ๆ จึงได้ `gateway.sock` เหมือน cloud ไม่ต้องใช้ทางสำรอง (log บรรทัดแรกของกล่อง 17 ยืนยัน)
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน = `gateway.sock` (ทางปกติ) · `ls -la` ในกล่อง 23 เห็นเป็น `srw-------` (s = socket) · 📋 แปะผล
   ```text
   gateway.sock
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `File Not Found` = gateway ยังไม่ขึ้น หรือ socket อยู่ในโฟลเดอร์ชั่วคราวโดยไม่มีไฟล์ชี้ แปะ `findstr /i socket D:\hermes-learn\hermes-data\logs\gateway.log` กลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** gateway (python, user hermes) → hermes-data ↔ /opt/data (bind) → CMD (cmd.exe) → Windows (dir / type / findstr)
   - ① **gateway (python, user hermes) → hermes-data ↔ /opt/data (bind)** (bind socket): socket คือประตูหลังให้คำสั่ง hermes คุยกับ gateway ที่รันอยู่ ถ้าสร้างในโฟลเดอร์ที่แชร์กับ Windows ไม่ได้ ก็ไปสร้างข้างในแล้วทิ้งโน้ตบอกทางไว้ · *เปรียบเทียบ:* เหมือนติดกริ่งที่ประตูหลังไม่ได้ ก็ไปติดที่ประตูข้าง แล้วแปะป้ายบอกทางไว้ที่ประตูหลัง
   - ② **CMD (cmd.exe) → Windows (dir / type / findstr)** (dir gateway.sock*): ดูว่าได้ทางไหน

#### ขั้นที่ 20: ดูต้นไม้ process ใน container 📋

1. **ทำไปเพื่ออะไร:** เห็นของจริงว่า gateway รันเป็น user hermes ใต้ s6 และ main program เป็น `sleep infinity` (คำถามค้างบท 18)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes ps -eo pid,user,args --forest
   ```
4. **อธิบาย:** `ps -eo pid,user,args` = ทุก process แสดงเลข, เจ้าของ, คำสั่ง · `--forest` = วาดต้นไม้ใครเป็นลูกใคร (`\_`) · ตัวสำคัญ: PID 1 = `s6-svscan` · `rc.init ... main-wrapper.sh gateway run` → `sleep infinity` (main program) · `s6-supervise gateway-default` → python ของ gateway เป็น user `hermes` · `s6-log` เขียน `logs\gateways\default\current` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน (ตัดบางแถว เลข PID ต่างได้) · 📋 แปะแถวที่มี `gateway-default`, `sleep infinity` และ `python`
   ```text
       PID USER     COMMAND
         1 root     /package/admin/s6/command/s6-svscan -d4 -- /run/service
        17 root     /bin/sh -e /run/s6/basedir/scripts/rc.init top /opt/hermes/docker/main-wrapper.sh gateway run
       216 hermes    \_ sleep infinity
        28 root     s6-supervise profile-gateways
       179 hermes    \_ s6-svscan /run/hermes-service
       197 hermes        \_ s6-supervise gateway-default
       201 hermes        |   \_ /opt/hermes/.venv/bin/python -P -c import os, site, sys; sys.argv[0]='hermes'; ...
       199 hermes        \_ s6-supervise gateway-default/log
       202 hermes            \_ s6-log 1 n10 s1000000 T /opt/data/logs/gateways/default
        30 root     s6-supervise dashboard
        31 root     s6-supervise main-hermes
       183 root      \_ sleep infinity
   (ตัดแถวของ s6 ที่เหลือออก)
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีแถว `s6-supervise gateway-default` = gateway ไม่ถูกเริ่ม ดู `container-boot.log` (กล่อง 16) · บรรทัดยาวถูกตัด = ปกติ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → s6-overlay /init (PID 1) → main-wrapper.sh → hermes gateway run → gateway (python, user hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (exec ps): รันในเครื่อง Linux ของ container
   - ② **s6-overlay /init (PID 1) → main-wrapper.sh → hermes gateway run** (main program): `rc.init top` รัน CMD ของเรา → `hermes gateway run` → ส่งให้ s6 แล้ว exec เป็น sleep (`gateway.py:4858`)
   - ③ **s6-overlay /init (PID 1) → gateway (python, user hermes)** (slot gateway-default): s6-svscan ของ user hermes (`/run/hermes-service` สร้างใน `02-reconcile-profiles`) เฝ้า gateway

#### ขั้นที่ 21: ถาม Hermes ว่าสถานะเป็นยังไง 📋

1. **ทำไปเพื่ออะไร:** คำสั่งแรกที่คุยกับ Hermes จริง: สรุปสถานะ และเห็นว่ายังไม่มี provider (ต้องใส่ API key บท 22)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes status
   ```
4. **อธิบาย:** `exec hermes` ตัวแรก = ชื่อ service · `hermes status` = คำสั่งของ Hermes · `hermes` ใน PATH คือ shim ที่ลดสิทธิ์เป็น user hermes ให้เอง (บท 15) · `Providers: none connected` = ยังไม่มี API key · `Gateway: ✓ running` อ่านจาก `gateway.pid` / `gateway_state.json` · บรรทัด `⚠ install out of sync (pnpm ...)` มาจาก `hermes_cli/venv_sync.py:66` ตรวจพบว่า image ไม่มี pnpm ไม่กระทบ gateway (ยังไม่ยืนยันว่ากระทบฟีเจอร์ไหน) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน (เหมือน cloud ทุกบรรทัด) · 📋 แปะผล
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   
   ┌─────────────────────────────────────────────────────────┐
   │                 ☤ Hermes Agent Status                  │
   └─────────────────────────────────────────────────────────┘
   
     Model:        anthropic/claude-opus-4.6
     Provider:     Auto
     Providers:    none connected
     Gateway:      ✓ running
     Platforms:    api_server
     Jobs:         0
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `Gateway: ✗ stopped` = แปะ `gateway_state.json` (กล่อง 15) และ `container-boot.log` · `service "hermes" is not running` = container หยุด (กล่อง 6)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (root) → hermes-data ↔ /opt/data (bind)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (exec hermes status): shim `/opt/hermes/bin/hermes` ลดสิทธิ์เป็น hermes (บท 15)
   - ② **sh ใน container (root) → hermes-data ↔ /opt/data (bind)** (อ่าน config + .env + state): model จาก config.yaml, provider จาก .env, gateway จาก gateway.pid
   - ③ **sh ใน container (root) → CMD (cmd.exe)** (สรุป): provider ยังว่าง = บท 22

#### ขั้นที่ 22: เข้า shell ใน container

1. **ทำไปเพื่ออะไร:** ดูไฟล์ในมุมของ Linux ใน container (เจ้าของ, สิทธิ์) ซึ่ง Windows มองไม่เห็น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes sh
   ```
4. **อธิบาย:** `sh` = shell ของ Linux · เข้าเป็น root (บท 15) · prompt เปลี่ยนเป็น `#` = **ตอนนี้พิมพ์คำสั่ง Linux ไม่ใช่ CMD** (`ls` แทน `dir`, `/` แทน `\`) · **ออกด้วย `exit`** (กล่อง 25) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น `#` (ผลจริงจากเครื่องผู้เรียน) · กล่อง 23-24 ใช้ path เต็ม จึงไม่ต้องสนว่าตอนนี้อยู่โฟลเดอร์ไหนใน container
   ```text
   # 
   ```
6. **ถ้า error:** `service "hermes" is not running` = container หยุด (กล่อง 6) · ติดอยู่ใน shell = พิมพ์ `exit` Enter
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → sh ใน container (root)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (exec sh): เปิด shell แบบโต้ตอบ (-it อัตโนมัติ)
   - ② **Docker Engine (WSL2) → sh ใน container (root)** (process ใหม่ใน container): ลูกของ container ที่รันอยู่ ปิด shell แล้ว container ไม่ปิด

#### ขั้นที่ 23: [Container] เข้า /opt/data แล้วดูเจ้าของไฟล์ 📋

1. **ทำไปเพื่ออะไร:** เทียบมุมมอง Linux กับ `dir` ของ Windows: ไฟล์เดียวกัน แต่ Linux มีเจ้าของและสิทธิ์
2. **เปิดที่ไหน:** [Container] อยู่ที่: `ใน container (หลัง docker compose exec hermes sh)` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```sh
   ls -la /opt/data
   ```
4. **อธิบาย:** `ls` = รายการไฟล์ของ Linux · `-l` = แบบยาว (สิทธิ์, เจ้าของ, ขนาด, เวลา) · `-a` = รวมไฟล์ขึ้นต้นด้วยจุด · `/opt/data` = path ฝั่ง container ของ `D:\hermes-learn\hermes-data` · คอลัมน์แรก เช่น `-rw-------` = เจ้าของอ่าน/เขียนได้คนเดียว · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน (11 บรรทัดแรก) · **bind 9p ของ Docker Desktop เก็บเจ้าของ/สิทธิ์แบบ Linux ได้** (option `metadata` ที่เห็นในบท 20) จึงเห็น `hermes hermes` และ `-rw-------` เหมือน cloud · ต่างแค่ตัวโฟลเดอร์ `.` เป็น `drwxrwxrwx` (สร้างจากฝั่ง Windows ในบท 02) · 📋 แปะ 11 บรรทัดแรก
   ```text
   total 7528
   drwxrwxrwx 1 hermes hermes    4096 Dec  8 06:49 .
   drwxr-xr-x 1 root   root      4096 Oct 29 02:35 ..
   -rw------- 1 hermes hermes   27388 Dec  8 06:42 .env
   drwxr-xr-x 1 hermes hermes    4096 Dec  8 06:42 .local
   -rw-r--r-- 1 hermes hermes     668 Dec  8 06:42 SOUL.md
   drwxr-xr-x 1 hermes hermes    4096 Dec  8 06:42 audio_cache
   -rw-r--r-- 1 hermes hermes       0 Dec  8 06:42 auth.lock
   drwxr-xr-x 1 hermes hermes    4096 Dec  8 06:42 backups
   drwxr-xr-x 1 hermes hermes    4096 Dec  8 06:43 cache
   -rw-r--r-- 1 hermes hermes      67 Dec  8 06:46 channel_directory.json
   -rw------- 1 hermes hermes  134007 Dec  8 06:42 config.yaml
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `ls: can't open '/opt/data'` = พิมพ์ผิด ตัวพิมพ์เล็กใหญ่มีผลใน Linux · พิมพ์ `dir` แล้ว `not found` = ตอนนี้อยู่ใน Linux ใช้ `ls`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** sh ใน container (root) → hermes-data ↔ /opt/data (bind)
   - ① **sh ใน container (root) → hermes-data ↔ /opt/data (bind)** (ls -la): kernel ของ Linux VM อ่านผ่าน bind mount (9p บน Windows)

#### ขั้นที่ 24: [Container] ดูสิทธิ์ของไฟล์ลับ 📋

1. **ทำไปเพื่ออะไร:** เช็กว่า `chmod 600` ของ stage2 มีผลจริงบน hermes-data ของ Windows ไหม (ถ้าไม่มีผล การป้องกัน `.env` อยู่ที่บัญชี Windows ของคุณ)
2. **เปิดที่ไหน:** [Container] อยู่ที่: `ใน container (หลัง docker compose exec hermes sh)` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```sh
   stat -c "%U:%G %a %n" /opt/data/.env /opt/data/config.yaml /opt/data/state.db /opt/data/SOUL.md
   ```
4. **อธิบาย:** `stat` = ข้อมูลของไฟล์ · `-c "..."` = กำหนดรูปแบบเอง: `%U:%G` เจ้าของ:กลุ่ม, `%a` สิทธิ์เป็นตัวเลข (600 = เจ้าของอ่าน/เขียน คนอื่นไม่ได้, 640 = กลุ่มอ่านได้, 644 = ทุกคนอ่านได้), `%n` ชื่อไฟล์ · stage2 สั่ง `chmod 600 .env` ทุกบูต (`stage2-hook.sh:591`) และ `chmod 640 config.yaml` (`:334-339`) ซึ่งทำ**ก่อน** seed (`:426`) จึงมีผลตั้งแต่บูตครั้งที่สอง · เปลี่ยนอะไร: ไม่เปลี่ยน · **ผลจริงบน Windows:** `config.yaml` เป็น `600` ไม่ใช่ `640` เพราะดูหลังบูตแรกที่ default plugins เขียน config ใหม่ (กล่อง 12) และไฟล์ที่เขียนใหม่ได้สิทธิ์ 600 (ยังไม่ยืนยันบรรทัดในโค้ดที่ตั้ง 600) ส่วน `chmod 640` ของ stage2 จะตั้งกลับในบูตถัดไป
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน: สิทธิ์ Linux **มีผลจริง**บน hermes-data ของ Windows (9p + metadata) · 📋 แปะผล
   ```text
   hermes:hermes 600 /opt/data/.env
   hermes:hermes 600 /opt/data/config.yaml
   hermes:hermes 600 /opt/data/state.db
   hermes:hermes 644 /opt/data/SOUL.md
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `stat: can't stat` = พิมพ์ path ผิด · ได้ `root:root 777` ทั้งหมด = Docker Desktop ของคุณ mount โดยไม่มี metadata แปะกลับมา · ไม่ว่าแบบไหน `.env` บน D: ยังเปิดได้ด้วยบัญชี Windows ของคุณ อย่าแชร์โฟลเดอร์นี้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind) → sh ใน container (root)
   - ① **stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind)** (chown + chmod): ทุกบูต: `.env` → 600 (`stage2-hook.sh:591`) · `config.yaml` → 640 (`:334-339` ทำก่อน seed จึงมีผลตั้งแต่บูตที่สอง) · บน 9p อาจไม่มีผล
   - ② **sh ใน container (root) → hermes-data ↔ /opt/data (bind)** (stat): Linux มีระบบเจ้าของไฟล์ของตัวเอง แต่โฟลเดอร์นี้จริง ๆ อยู่บน Windows บนเครื่องผู้เรียนสะพาน 9p จดสิทธิ์แบบ Linux ไว้ให้ได้ (metadata) สิทธิ์ 600 ของ .env จึงมีผลใน container · *เปรียบเทียบ:* เหมือนตู้ที่แปะป้ายภาษาไทยไว้ด้วยสติกเกอร์พิเศษ คนใน container อ่านป้ายออก ส่วนฝั่ง Windows ใช้กุญแจของตัวเอง

#### ขั้นที่ 25: [Container] ออกจาก shell

1. **ทำไปเพื่ออะไร:** กลับมาที่ CMD ของ Windows ก่อนกล่องถัดไป
2. **เปิดที่ไหน:** [Container] อยู่ที่: `ใน container` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```sh
   exit
   ```
4. **อธิบาย:** จบ process `sh` ที่ exec สร้าง · container และ gateway **ยังรันต่อ** · prompt กลับเป็น `D:\hermes-learn\hermes-docker>` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** prompt กลับเป็นของ CMD (ผลจริงจากเครื่องผู้เรียน)
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** พิมพ์ `exit` ใน CMD โดยไม่ได้อยู่ใน container = หน้าต่าง CMD ปิด เปิดใหม่แล้ว `cd /d` (กล่อง 1)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** sh ใน container (root) → CMD (cmd.exe)
   - ① **sh ใน container (root) → CMD (cmd.exe)** (จบ sh): เหลือ container ตัวเดิมรันต่อ

#### ขั้นที่ 26: บูตครั้งที่สอง (restart)

1. **ทำไปเพื่ออะไร:** ดูว่าบูตครั้งต่อไปต่างจากครั้งแรกยังไง: stage2 ต้อง**ไม่ทับ**ไฟล์ที่มีอยู่แล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose restart
   ```
4. **อธิบาย:** `restart` = หยุดแล้วเริ่ม container **ตัวเดิม** (ไม่สร้างใหม่ ไม่อ่าน compose.yaml ใหม่) · ตอนหยุด s6 ส่ง SIGTERM ให้ gateway ปิดอย่างเรียบร้อย · ตอนเริ่ม stage2 + reconcile รันอีกรอบ · ต่างจาก `up -d` ที่สร้าง container ใหม่ถ้า compose.yaml เปลี่ยน · เปลี่ยนอะไร: process ใน container เริ่มใหม่ · ไฟล์ใน hermes-data อยู่ครบ
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน (Docker Desktop) · รอ 1 นาทีก่อนกล่องถัดไป
   ```text
   [+] Restarting 1/1
    ✔ Container hermes-learn-hermes-1  Started   1.4s
   ```
6. **ถ้า error:** ค้างนานเกิน 30 วินาทีตอน Stopping = s6 รอ process ปิด (ปกติไม่เกิน 10 วินาที) ถ้าค้างนานแปะ `docker compose logs --tail 30 hermes`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6-overlay /init (PID 1) → stage2-hook.sh (01-hermes-setup)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (restart): container เดิม
   - ② **Docker Engine (WSL2) → s6-overlay /init (PID 1)** (SIGTERM → s6 ปิดบริการ): gateway ได้ SIGTERM แล้วปิดสะอาด
   - ③ **s6-overlay /init (PID 1) → stage2-hook.sh (01-hermes-setup)** (stage2 อีกรอบ): ทุกขั้นของการเปิดร้านเช็กก่อนว่ามีของแล้วหรือยัง มีแล้วข้าม ทำซ้ำกี่รอบผลก็เหมือนเดิม (idempotent) · *เปรียบเทียบ:* เหมือนพนักงานเปิดร้านรอบเช้าที่เดินดูชั้น ถ้าของเต็มแล้วก็ไม่เติมซ้ำ ไม่โยนของเก่าทิ้ง

#### ขั้นที่ 27: เทียบ log บูตครั้งที่สอง 📋

1. **ทำไปเพื่ออะไร:** หาบรรทัดที่**หายไป**เมื่อเทียบกับกล่อง 7: ยืนยันว่าไฟล์ของคุณไม่ถูกทับ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose logs --since 2m hermes | findstr /l /i /c:"[stage2]" /c:"reconcile:" /c:"Done:"
   ```
4. **อธิบาย:** เหมือนกล่อง 7 แต่ `--since 2m` = เฉพาะ log 2 นาทีล่าสุด (รอบ restart) · บรรทัดที่**ไม่มี**แล้ว: `Fixing ownership` (โฟลเดอร์เป็นของ hermes แล้ว), `Generated API_SERVER_KEY` (มี key แล้ว) · `Done: 0 new, 0 updated, 44 unchanged` = skills ไม่ถูกคัดลอกซ้ำ · `reconcile: prior_state=running` ครั้งนี้อ่านจาก `gateway_state.json` จริง · เปลี่ยนอะไร: ไม่เปลี่ยน · บนเครื่องผู้เรียนไม่มีบรรทัด `default plugins not settled` (ต่อ catalog ได้)
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน · 📋 แปะผล
   ```text
   hermes-1  | [stage2] dependency environment: base
   hermes-1  | [stage2] collected 0 unused dependency generations
   hermes-1  | Done: 0 new, 0 updated, 44 unchanged. 44 total bundled.
   hermes-1  | [stage2] Using pinned Chromium binary: /opt/hermes/tools/chromium-1254/chrome-linux64/chrome
   hermes-1  | [stage2] Setup complete; starting user services
   hermes-1  | reconcile: profile=default prior_state=running action=started
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ยังเห็น `Generated API_SERVER_KEY` = key หายจาก `.env` (เผลอแก้?) แปะกลับมา · ไม่มี output = เกิน 2 นาทีแล้ว เปลี่ยนเป็น `--since 10m`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind) → skills_sync.py → container_boot.py (02-reconcile-profiles)
   - ① **stage2-hook.sh (01-hermes-setup) → hermes-data ↔ /opt/data (bind)** (เช็กก่อนทำ): `needs_chown=false` · `seed_one` เห็นไฟล์แล้วข้าม · มี key แล้วข้าม (`stage2-hook.sh:228`, `:425-427`, `:500`)
   - ② **skills_sync.py → hermes-data ↔ /opt/data (bind)** (.bundled_manifest): เทียบ hash ใน manifest แล้วไม่คัดลอกซ้ำ (`tools/skills_sync.py`)
   - ③ **container_boot.py (02-reconcile-profiles) → hermes-data ↔ /opt/data (bind)** (อ่าน intent จากไฟล์): ครั้งนี้มี `gateway_state.json` แล้ว จึงไม่ migrate แต่อ่าน `desired_state`

#### ขั้นที่ 28: container-boot.log มี 2 บรรทัด 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่าไฟล์ใน hermes-data เก็บประวัติข้ามการบูต (state อยู่บนดิสก์ของคุณ ไม่ได้อยู่ใน container)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\logs\container-boot.log
   ```
4. **อธิบาย:** คำสั่งเดียวกับกล่อง 16 · บรรทัดที่ 2 มี `prior_exit=clean` = ครั้งก่อนปิดเรียบร้อย (SIGTERM จาก restart) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน · 📋 แปะผล
   ```text
   2026-12-08T06:42:34+0000 profile=default prior_state=running action=started prior_exit=unknown folded_into_root=False
   2026-12-08T06:49:44+0000 profile=default prior_state=running action=started prior_exit=clean folded_into_root=False
   ```
   📋 แปะผลนี้
6. **ถ้า error:** มีบรรทัดเดียว = restart ยังไม่จบ รอแล้วรันใหม่ · `prior_exit=` เป็นค่าอื่น เช่น `crash` = แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** container_boot.py (02-reconcile-profiles) → hermes-data ↔ /opt/data (bind) → CMD (cmd.exe) → Windows (dir / type / findstr)
   - ① **container_boot.py (02-reconcile-profiles) → hermes-data ↔ /opt/data (bind)** (ต่อท้ายบรรทัดใหม่): ไฟล์อยู่บน D: จึงไม่หายตอน container เริ่มใหม่
   - ② **CMD (cmd.exe) → Windows (dir / type / findstr)** (type): อ่านผ่าน NTFS

#### ขั้นที่ 29: หยุด Hermes เมื่อจบบท

1. **ทำไปเพื่ออะไร:** ไม่ปล่อย Hermes รันทิ้งไว้ (ยังไม่มี API key ใช้งานไม่ได้) แต่เก็บ container + ข้อมูลไว้ให้บท 22
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose stop
   ```
4. **อธิบาย:** `stop` = หยุด container แต่**ไม่ลบ** (ต่างจาก `down` ที่ลบ container + network) · หลัง `stop` นโยบาย `unless-stopped` จะ**ไม่**ปลุก Hermes ตอนเปิด Docker Desktop ครั้งหน้า · gateway ลบ `gateway.pid` และ `gateway.sock` ตอนปิด แต่ `gateway_state.json` ยังจำ `desired_state: running` ไว้ บูตครั้งหน้าจึงเริ่ม gateway ให้เอง · บท 22 เริ่มด้วย `docker compose start` · เปลี่ยนอะไร: container หยุด · ไฟล์ใน hermes-data อยู่ครบ
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน (Docker Desktop)
   ```text
   [+] Stopping 1/1
    ✔ Container hermes-learn-hermes-1  Stopped   1.2s
   ```
6. **ถ้า error:** ค้างที่ Stopping นาน = รอได้ถึง 10 วินาทีแล้ว Docker ส่ง SIGKILL เอง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → gateway (python, user hermes) → hermes-data ↔ /opt/data (bind)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (stop): ไม่ลบอะไร
   - ② **Docker Engine (WSL2) → gateway (python, user hermes)** (SIGTERM): gateway ปิดสะอาด ลบไฟล์ runtime ของตัวเอง
   - ③ **gateway (python, user hermes) → hermes-data ↔ /opt/data (bind)** (ไฟล์ที่ยังอยู่): หยุดคือปิดไฟร้านแต่ของทุกอย่างยังอยู่ ลบ (down) คือรื้อร้านแต่โกดังข้อมูลบน D: ยังอยู่ ทั้งสองแบบไม่แตะ hermes-data · *เปรียบเทียบ:* stop = ปิดร้านตอนเย็น, down = รื้อร้านทิ้งแต่โกดังสินค้าไม่ถูกแตะ

#### ขั้นที่ 30: ยืนยันว่าหยุดแล้วแต่ยังอยู่ 📋

1. **ทำไปเพื่ออะไร:** ดูสภาพสุดท้ายของบทนี้: container `Exited (0)` และไม่ถูกลบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose ps -a
   ```
4. **อธิบาย:** `-a` = รวม container ที่หยุดแล้ว (ไม่ใส่จะไม่เห็นอะไร) · `Exited (0)` = ปิดตามปกติ (cloud) · **บนเครื่องผู้เรียนได้ `Exited (137)`** (137 = 128 + 9 = process หลักจบด้วย SIGKILL) แม้ stop ใช้แค่ 1.2 วินาที · ข้อมูลใน hermes-data ไม่เสีย (`container-boot.log` บูตก่อนหน้าบันทึก `prior_exit=clean`) · สาเหตุที่ Windows ได้ 137 แต่ cloud ได้ 0 **ยังไม่ยืนยัน** (น่าจะเป็นขั้นปิดของ s6 ที่ kill process ที่เหลือ) จะเช็กอีกครั้งในบท 22 ตอนบูตจาก stop · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจากเครื่องผู้เรียน (ย่อ IMAGE) · cloud ได้ `Exited (0)` · 📋 แปะผล
   ```text
   NAME                    IMAGE                                          COMMAND                  SERVICE   CREATED         STATUS                       PORTS
   hermes-learn-hermes-1   nousresearch/hermes-agent:v0.23.6@sha256:0b…   "/opt/hermes/docker/…"   hermes    8 minutes ago   Exited (137) 3 seconds ago
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `Exited (137)` = ไม่อันตรายในบทนี้ (ดูคำอธิบาย) ถ้าบท 22 `container-boot.log` ขึ้น `prior_exit=` ที่ไม่ใช่ `clean` จะตามดูต่อ · ไม่มีแถว = ถูก `down` ไปแล้ว ไม่เป็นไร ข้อมูลยังอยู่ บท 22 ใช้ `up -d`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ps -a): รวมตัวที่หยุด
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (สถานะ): พร้อมสำหรับบท 22 (`docker compose start`)

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-20 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน**

#### ขั้นที่ 31: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 21 ที่ยังอยู่ใน PR #49
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 49
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-od4c6x` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 21 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-od4c6x'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 32: เปิดเว็บบทเรียนดูบท 21

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/21-first-boot.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-anatomy-web-1 Started
   ```
6. **ถ้า error:** port ชน: `set WEB_PORT=8081` แล้วรันใหม่ (บท 09) · undo: `docker compose down`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → container hermes-anatomy-web-1 → hermes-anatomy (bind mount /repo)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (อ่าน compose.yaml ของ repo): project `hermes-anatomy` service `web` (บท 09) คนละ project กับ `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (สร้าง + เริ่ม container): image `node:22-alpine` ที่ล็อก digest · publish `127.0.0.1:8080`
   - ③ **Docker Engine (WSL2) → container hermes-anatomy-web-1** (รัน node scripts/serve.mjs): server อ่านไฟล์เว็บจาก `/repo/site`
   - ④ **container hermes-anatomy-web-1 → hermes-anatomy (bind mount /repo)** (อ่านไฟล์บท 21): bind mount `.:/repo:ro` อ่านอย่างเดียว

#### ขั้นที่ 33: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 49` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 34: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 49
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 35: merge บท 21

1. **ทำไปเพื่ออะไร:** รวมบท 21 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 49 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 21 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#49 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 36: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 21 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 37: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 21 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #49 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 38: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 39: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #49 ...`
6. **ถ้า error:** ไม่เห็น #49 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 40: ติด tag lesson-21

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-21 --target main --title "Lesson 21" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-21` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-21
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-21 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-21 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 41: build เว็บและ /v/21/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/21/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/21/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #48
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 42: ปิดเว็บบทเรียน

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

## 8. Quiz

1. ทำไมบท 20 ไม่มีไฟล์อะไรใน `hermes-data` แต่บทนี้มีราว 50 รายการ
   - บท 20 ใช้ image คนละตัว
   - บทนี้ใส่ API key แล้ว
   - **บท 20 ทับ entrypoint ทุกครั้ง จึงไม่ผ่าน s6/stage2 · บทนี้บูตเต็ม stage2 จึง seed ไฟล์และ gateway เขียน state**
   - Docker Desktop คัดลอกไฟล์จาก C: มาให้
   (กล่อง 3 เทียบ 9 · `stage2-hook.sh:425-427`)
2. รีสตาร์ต container แล้ว `config.yaml` ที่คุณแก้ไว้จะเป็นยังไง
   - ถูกทับด้วยตัวอย่างใหม่ทุกครั้ง
   - **อยู่เหมือนเดิม เพราะ `seed_one` คัดลอกเฉพาะตอนยังไม่มีไฟล์**
   - หายไป
   - ถูกย้ายไป backups
   (`stage2-hook.sh` `seed_one()` เช็ก `[ ! -f ]` · กล่อง 26-27)
3. วิธีที่ปลอดภัยในการยืนยันว่ามี `API_SERVER_KEY` คือ
   - `type hermes-data\.env` แล้วแปะในแชต
   - ส่ง screenshot ของ .env
   - เปิด .env แล้ว copy ค่ามาเทียบ
   - **`findstr ... > nul && echo has ...` ให้ผลเป็นแค่ใช่/ไม่ใช่**
   (กล่อง 14)
4. ใครตัดสินว่าจะเริ่ม gateway ตอนบูต และอ่านจากไหน
   - Docker Engine อ่าน compose.yaml
   - **`container_boot.py` (cont-init 02) อ่าน `desired_state` ใน `gateway_state.json` (ครั้งแรกไม่มีไฟล์จึงดู CMD `gateway run`)**
   - คุณต้องพิมพ์ `hermes gateway start` เองทุกครั้ง
   - dashboard
   (`container_boot.py:175` · กล่อง 15-16)
5. บน Windows ทำไมไม่ควรเห็น `state.db-wal`
   - Windows ลบไฟล์ -wal ทิ้งเอง
   - Hermes ไม่ใช้ SQLite
   - **Hermes อ่าน mountinfo เห็น `9p` แล้วไม่เปิด WAL เพราะ WAL พังเงียบบนระบบไฟล์ข้าม VM**
   - เพราะยังไม่มี API key
   (`sqlite_support.py:212`, `:423-431` · กล่อง 18)

## 9. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว Claude แก้บทตามผลจริงใน PR #49
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #49, tag `lesson-21`, `/v/21/` เปิดได้, ปิด issue #48

## 10. คำถามค้าง

- **ผลจริงบน Windows (2026-12-08):** ไม่มี `-wal`/`-shm` บน 9p ตรงตามโค้ด (ขั้นที่ 18) · ได้ `gateway.sock` ตรง ๆ ไม่ใช้ทางสำรอง (ขั้นที่ 19) · 9p + `metadata` เก็บเจ้าของ `hermes` และสิทธิ์ 600 ได้ (ขั้นที่ 23-24) · ต่อ catalog ได้ จึงติดตั้ง `hermes-mobile-app-connector` และ `config.yaml` ต่างจากต้นฉบับ (ขั้นที่ 12 เปลี่ยนจาก `cmp` เป็น `diff`) · มี `models_dev_cache.json` 6.8 MB · บูตสองไม่มี `default plugins not settled`
- `docker compose stop` บน Windows ได้ `Exited (137)` (cloud ได้ `Exited (0)`) ยังไม่ยืนยันสาเหตุ จะเช็กในบท 22 · `config.yaml` เป็น 600 หลัง default plugins เขียนใหม่ (บรรทัดในโค้ดที่ตั้ง 600 ยังไม่ยืนยัน)
- ขั้นที่ 1-11 ผู้เรียนรายงานว่าผ่าน (ไม่ได้แปะ output)
- คำถามค้างจากบท 18 (main program ของ `gateway run` เป็น heartbeat): **เห็นของจริงแล้วใน cloud** (ขั้นที่ 8 และ 20: `rc.init ... main-wrapper.sh gateway run` → `sleep infinity`, gateway อยู่ใต้ `s6-supervise gateway-default`)
- `⚠ install out of sync (pnpm ...)` (`hermes_cli/venv_sync.py:66`) ขึ้นทุกครั้งที่เรียก `hermes` ใน image v0.23.6 · ยังไม่ยืนยันว่ากระทบฟีเจอร์ไหน

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 11. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| seed (ไฟล์ตั้งต้น) | ตอนบูต `stage2-hook.sh` คัดลอกไฟล์ตัวอย่าง (`.env`, `config.yaml`, `SOUL.md`) ลง `hermes-data` เฉพาะไฟล์ที่ยังไม่มี บูตซ้ำจึงไม่ทับไฟล์ที่เราแก้ | เหมือนเติมกระดาษทิชชูในห้องพักเฉพาะห้องที่หมด ห้องที่มีอยู่แล้วไม่เปลี่ยน |
| `config.yaml` | ไฟล์ตั้งค่าหลักของ Hermes ใน `hermes-data` (model, tools, gateway ฯลฯ) เป็น YAML และไม่ใช่ที่เก็บ API key | เหมือนหน้าตั้งค่าของมือถือ เลือกภาษา เสียง ธีม |
| `SOUL.md` | ไฟล์ Markdown ที่บอกบุคลิกและวิธีพูดของ Hermes ถูกนำไปประกอบเป็น prompt (บท 35 ลงรายละเอียด) | เหมือนบรีฟนิสัยตัวละครที่ส่งให้นักแสดงก่อนเข้าฉาก |
| skills | โฟลเดอร์ความรู้/วิธีทำงานสำเร็จรูปที่ Hermes เรียกใช้ได้ `skills_sync.py` คัดลอกชุดมาตรฐานลง `hermes-data\skills` ตอนบูต | เหมือนคู่มือทำงานในแฟ้มที่พนักงานหยิบมาอ่านเมื่อต้องทำงานเรื่องนั้น |
| gateway | process ของ Hermes ที่รันค้างไว้เพื่อรับข้อความจากภายนอก (API, แพลตฟอร์มแชต) แล้วส่งเข้า agent ใน container รันเป็น longrun service ของ s6 | เหมือนพนักงานต้อนรับที่นั่งประจำเคาน์เตอร์ รับเรื่องจากทุกช่องทางแล้วส่งต่อเข้าไปข้างใน |
| `gateway_state.json` / reconcile | ไฟล์จด `desired_state` ว่า gateway ควรรันอยู่ไหม ตอนบูต `container_boot.py` อ่านแล้วทำให้ของจริงตรงกับที่จดไว้ (reconcile) | เหมือนโน้ตที่เขียนว่า "พรุ่งนี้เปิดแอร์ห้องนี้" ผู้จัดการมาเช้าก็ทำตามโน้ต |
| SQLite / `state.db` | ฐานข้อมูลขนาดเล็กที่อยู่ในไฟล์เดียว Hermes เก็บ session และ state ไว้ใน `state.db` ใน `hermes-data` | เหมือนสมุดบัญชีเล่มเดียวที่มีตารางหลายหน้า ไม่ต้องมีสำนักงานบัญชีแยก |
| WAL (`-wal` / `-shm`) | โหมดของ SQLite ที่เขียนการเปลี่ยนแปลงลงไฟล์ `-wal` ก่อนแล้วค่อยรวม ทำงานพร้อมกันได้เร็ว แต่พังเงียบบนระบบไฟล์ข้าม VM อย่าง 9p Hermes จึงปิดเองเมื่อเห็น 9p | เหมือนจดลงกระดาษทดก่อนลอกลงสมุดจริง ได้ผลดีถ้าโต๊ะเดียวกัน แต่ถ้าส่งกระดาษข้ามแม่น้ำ (9p) อาจหล่นหายระหว่างทาง |
| unix socket (`gateway.sock`) | ไฟล์พิเศษที่เป็นช่องให้ process ในเครื่องเดียวกันคุยกัน คำสั่ง `hermes` ใช้ `gateway.sock` คุยกับ gateway ไม่ใช่ไฟล์ข้อความที่เปิดอ่านได้ | เหมือนท่อส่งเอกสารระหว่างห้องในตึก ดูเหมือนช่องในผนัง แต่ไว้ส่งของ ไม่ได้ไว้เก็บของ |
| สิทธิ์ไฟล์ (`chmod 600`) | ตัวกำหนดว่าใครอ่าน/เขียนไฟล์ได้ `600` = เจ้าของอ่านเขียนได้คนเดียว ใช้กับ `hermes-data\.env` ที่มี `API_SERVER_KEY` | เหมือนลิ้นชักล็อกกุญแจที่มีกุญแจดอกเดียว อยู่กับเจ้าของ |
| `Exited (137)` | 137 = 128 + 9 แปลว่า process ถูกบังคับปิดด้วย SIGKILL (signal หมายเลข 9) สาเหตุที่พบบ่อยคือไม่จบภายในเวลาที่ `stop` รอหลังส่ง SIGTERM · บนเครื่องผู้เรียนยังไม่ยืนยันสาเหตุ จะเช็กในบท 22 | เหมือนประกาศปิดร้านแล้วลูกค้าไม่ยอมออก สุดท้ายยามต้องเชิญออกเอง |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [HERMES_HOME (/opt/data)](20-compose-hermes.md) (บท 20) · [cont-init (stage 2a)](18-read-entrypoint.md) (บท 18) · [longrun service / supervisor](18-read-entrypoint.md) (บท 18) · [9p (drvfs)](07-docker-desktop.md) (บท 07) · [signal (SIGTERM)](11-compose-basics.md) (บท 11)
<!-- glossary:end -->
