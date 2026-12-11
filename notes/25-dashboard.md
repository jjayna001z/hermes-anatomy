# บท 25: dashboard ที่ 127.0.0.1:9119 และ auth gate

- Phase 2: ติดตั้ง Hermes ใน Docker · anatomy: `dashboard` · shell: [CMD], [Container] (ผ่าน `docker compose exec`), [เบราว์เซอร์]
- issue #57 · PR #59 · หน้าเว็บ `site/lessons/25-dashboard.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux ext4, 2026-12-11) กับ image v0.23.6 ยกเว้นขั้นที่ 28 (`netstat`) ที่เป็นตัวอย่าง · บทนี้**ไม่เรียก model ไม่มีค่าใช้จ่าย**
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก **แปะผลของทุก 📋 รวมในข้อความเดียว** · **ห้ามแปะรหัสผ่าน, secret, เนื้อ `hermes-data\.env` และหน้า KEYS** · เปิด Docker Desktop ให้ Engine running ก่อน
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## 1. เป้าหมาย

- เปิด dashboard ใน container เดียวกับ gateway ด้วย `HERMES_DASHBOARD=1` และ publish port แบบ `127.0.0.1:9119:9119` พร้อมอธิบายได้ว่าทำไมข้างในต้องเป็น 0.0.0.0
- อธิบาย auth gate: เมื่อไรทำงาน, ไม่มี provider แล้วเกิดอะไร (exit 78, s6 จอดช่อง) และทำไม `--insecure` ไม่ช่วยแล้ว
- ตั้ง provider username/password ด้วย 3 ตัวแปรใน `hermes-data\.env` โดยไม่ให้รหัสไปอยู่ใน compose.yaml หรือแชต
- แยกได้ว่า endpoint ไหนเปิดให้ทุกคน (`/api/status`) และไหนต้อง login (`/api/sessions`) ด้วย `curl`
- อ่าน `dashboard-auth.log` และรู้ว่า dashboard อ่านไฟล์ชุดเดียวกับ hermes-data (state.db, logs, .env)

## 1.1 ความรู้ที่ต้องมีก่อน

บท 14 (port, localhost) · บท 18 (s6-overlay, dashboard ของ upstream exit 78) · บท 20 (compose.yaml v3) · บท 22 (`hermes config set`, `.env` สองไฟล์, shim) · บท 23-24 (state.db, logs)


## 2. เข้าใจก่อนลงมือ
### 2.1 dashboard คืออะไร อยู่ตรงไหน
dashboard คือ **process ที่สอง** ใน container เดียวกับ gateway: s6 มีช่อง (slot) ชื่อ `dashboard` ที่ image ประกาศไว้เสมอ (`docker/s6-rc.d/dashboard/run:3`) แต่จะเปิดก็ต่อเมื่อ `HERMES_DASHBOARD` เป็น 1/true/yes (`:9-20`) แล้วรัน `hermes dashboard --host 0.0.0.0 --port 9119 --no-open` เป็น user hermes (`:53-54`) · เป็นเว็บ Python (FastAPI + uvicorn) ที่อ่านไฟล์ชุดเดียวกับที่เราเปิดดูใน `hermes-data`: state.db, logs, config.yaml, .env
```text
container hermes-learn-hermes-1
├─ CMD gateway run → s6 ช่อง gateway-default (/run/hermes-service) → hermes gateway   (บท 21-24)
└─ s6 ช่อง dashboard     → hermes dashboard --host 0.0.0.0 --port 9119   ← บทนี้
    อ่าน/เขียน /opt/data = D:\hermes-learn\hermes-data
```
upstream มี `docker-compose.windows.yml` ที่แยก dashboard เป็น container ที่สองพร้อม `--insecure` (`:24-38`) บท 18 เจอว่าใช้ไม่ได้ (exit 78) บทนี้จึงใช้ช่อง dashboard ใน container เดิมตาม docs `docker.md:117-130` แทน
### 2.2 สอง bind: 0.0.0.0 ใน container กับ 127.0.0.1 บน Windows

| ฝั่ง | ใครฟัง | ที่อยู่ | ทำไม |
|---|---|---|---|
| Windows | Docker Desktop | `127.0.0.1:9119` (จาก `ports: "127.0.0.1:9119:9119"`) | รับเฉพาะโปรแกรมในเครื่องนี้ ไม่เปิดให้ LAN |
| container | `hermes dashboard` | `0.0.0.0:9119` (ค่าเริ่ม `HERMES_DASHBOARD_HOST` `run:28`) | คำขอที่ Docker ส่งต่อเข้ามาไม่ได้มาจาก 127.0.0.1 ของ container แต่มาจาก IP ของ Docker (เช่น `172.18.0.1`) ถ้า dashboard ฟังแค่ 127.0.0.1 จะรับไม่ได้ (docs `docker.md:141`) |
**⚠ อย่าเขียน `"9119:9119"`:** ไม่ใส่ IP = Docker เปิดที่ `0.0.0.0` ของ Windows ทุกเครื่องในวง Wi-Fi เดียวกันเปิด dashboard คุณได้ และ dashboard แก้ `.env`/`config.yaml`/MCP ได้ทั้งหมด docs เล่าว่าเดือน มิ.ย. 2026 มีการไล่สแกน dashboard ที่เปิดโดยไม่มีรหัสแล้วสั่ง agent ฝัง SSH key (`docker.md:176-178`)
### 2.3 auth gate: ไม่มียาม = ไม่เปิดร้าน
```text
cmd_dashboard()                       hermes_cli/main.py:2419
└ discover_plugins()                 :2374-2385   ← provider ลงทะเบียนตรงนี้
└ _start_dashboard_server()          hermes_cli/main_dashboard.py:782
└ start_server → _configure_auth_gate(host)   hermes_cli/web_server.py:1002
     should_require_auth(host)    web_server_boundary.py:137  = host ไม่ใช่ localhost/127.0.0.1/::1
     ไม่มี provider → DashboardAuthRefusal   web_server.py:1058
└ except → exit 78 (EX_CONFIG)    main_dashboard.py:792 · gateway/restart.py:17
finish script: 78 → exit 125 = จอด    docker/s6-rc.d/dashboard/finish:25-28
```
`--insecure` และ `HERMES_DASHBOARD_INSECURE` **ไม่ปิดยามแล้ว** (แค่เตือน `web_server.py:1041-1048`, `run:42-49`) · ทางออกมี 3 แบบ: username/password (บทนี้), OAuth Nous Portal, OIDC ของตัวเอง
**docs ขัดกับโค้ด:** docs `docker.md:143-146` เขียนว่า gate ทำงานเมื่อ "bind ไม่ใช่ loopback **และ** มี provider" แต่โค้ด `_configure_auth_gate()` เปิด gate ทุกครั้งที่ bind ไม่ใช่ loopback แล้ว**ปฏิเสธ**ถ้าไม่มี provider (ผลจริงกล่อง 11-12) · ถือโค้ดเป็นหลัก docs บรรทัด `:174` ตรงกับโค้ด
### 2.4 provider basic: รหัสผ่านอยู่ที่ไหน ทำงานยังไง

| ตัวแปรใน `hermes-data\.env` | หน้าที่ | โค้ด |
|---|---|---|
| `HERMES_DASHBOARD_BASIC_AUTH_USERNAME` | ชื่อ login · ไม่มี = provider ไม่ลงทะเบียน | `basic/__init__.py:341`, `:346` |
| `HERMES_DASHBOARD_BASIC_AUTH_PASSWORD` | รหัสผ่าน · hash ด้วย scrypt ในหน่วยความจำทุกครั้งที่เริ่ม | `:343`, `:364-366` |
| `HERMES_DASHBOARD_BASIC_AUTH_SECRET` | กุญแจเซ็น cookie · ไม่มี = สุ่มใหม่ทุกครั้ง ต้อง login ใหม่หลัง restart | `_resolve_secret()` `:295` |
ทำไมเก็บใน `.env` ของ Hermes ไม่ใช่ `compose.yaml`: กติกาของคอร์สคือ secret อยู่ใน `.env` เท่านั้น และ `.env` ของ compose ไม่ถูกส่งเข้า container (บท 22) · `hermes config set` เขียนตัวแปรแบบนี้ลง `/opt/data/.env` และ dashboard โหลดไฟล์นี้ตอนเริ่ม · อีกทางที่ข้อความ error แนะนำคือ `dashboard.basic_auth.username` + `password_hash` ใน config.yaml (ค่าใน env ชนะ `:357-363`)
### 2.5 endpoint ที่เปิดให้ทุกคน
`PUBLIC_API_PATHS` (`hermes_cli/dashboard_auth/public_paths.py:9`) มี `/api/health`, `/api/status`, `/api/config/defaults`, `/api/config/schema`, `/api/model/info`, `/api/dashboard/themes`, `/api/dashboard/plugins`, `/api/cron/fire` · ที่เหลือ (sessions, env, config, logs) ต้องมี cookie


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/25-dashboard.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b44`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **s6 slot dashboard (run + finish) → hermes dashboard (uvicorn 0.0.0.0:9119)** (s6 เริ่ม hermes dashboard): dashboard คือโปรแกรมตัวที่สองใน container เดียวกับ gateway เป็นหน้าเว็บสำหรับดูและแก้ Hermes · *เปรียบเทียบ:* เหมือนเคาน์เตอร์บริการที่ตั้งอยู่ในร้านเดียวกับครัว
   - ▶ ข้อมูลเข้า:
      ```text
      compose.yaml v4: HERMES_DASHBOARD: "1"
      ```
   - ◀ ข้อมูลออก:
      ```text
      process hermes dashboard ฟัง 0.0.0.0:9119 ใน container
      ```
2. **hermes dashboard (uvicorn 0.0.0.0:9119) → auth gate (_configure_auth_gate)** (ก่อนเปิด port ถามยาม): เปิดที่ 0.0.0.0 = รับจากทุกทาง Hermes จึงบังคับต้องมีระบบ login ไม่มี = ไม่เปิด (exit 78) · *เปรียบเทียบ:* ประตูออกถนนต้องมียาม
   - ▶ ข้อมูลเข้า:
      ```text
      host=0.0.0.0 · providers=[] (ยังไม่ตั้งรหัส)
      ```
   - ◀ ข้อมูลออก:
      ```text
      Refusing to bind dashboard to 0.0.0.0 ... → exit 78 → s6 จอดช่อง (down, exitcode 78)
      ```
3. **hermes-data\.env ↔ /opt/data/.env → dashboard_auth/basic (username/password)** (provider basic อ่าน username/password/secret): `_settings()` `plugins/dashboard_auth/basic/__init__.py:334`
   - ▶ ข้อมูลเข้า:
      ```text
      hermes-data\.env 3 บรรทัด (USERNAME, PASSWORD, SECRET)
      ```
   - ◀ ข้อมูลออก:
      ```text
      provider basic: username=learner, hash scrypt ของรหัส (ในหน่วยความจำ), กุญแจเซ็น cookie
      ```
4. **dashboard_auth/basic (username/password) → auth gate (_configure_auth_gate)** (ลงทะเบียน provider → gate เปิด): dashboard_auth/basic (username/password) → auth gate (_configure_auth_gate)
   - ▶ ข้อมูลเข้า:
      ```text
      providers=[basic]
      ```
   - ◀ ข้อมูลออก:
      ```text
      Dashboard binding to 0.0.0.0 with auth gate enabled. Providers: basic
      ```
5. **เบราว์เซอร์ (Edge/Chrome) → Docker Desktop port forward 127.0.0.1:9119** (เบราว์เซอร์เปิด 127.0.0.1:9119): Docker Desktop ฟังที่ 127.0.0.1 ของ Windows เท่านั้น
   - ▶ ข้อมูลเข้า:
      ```text
      พิมพ์ http://127.0.0.1:9119 ในเบราว์เซอร์
      ```
   - ◀ ข้อมูลออก:
      ```text
      TCP ถึง Docker Desktop ที่ 127.0.0.1:9119 (เครื่องอื่นเข้าไม่ได้)
      ```
6. **Docker Desktop port forward 127.0.0.1:9119 → hermes dashboard (uvicorn 0.0.0.0:9119)** (ส่งต่อเข้า container): คำขอมาจาก IP ของ Docker (172.x)
   - ▶ ข้อมูลเข้า:
      ```text
      การเชื่อมต่อจาก Windows
      ```
   - ◀ ข้อมูลออก:
      ```text
      dashboard ใน container เห็นคำขอจาก 172.18.0.1
      ```
7. **hermes dashboard (uvicorn 0.0.0.0:9119) → เบราว์เซอร์ (Edge/Chrome)** (ไม่มี cookie → 302 /login): hermes dashboard (uvicorn 0.0.0.0:9119) → เบราว์เซอร์ (Edge/Chrome)
   - ▶ ข้อมูลเข้า:
      ```text
      GET / ไม่มี cookie
      ```
   - ◀ ข้อมูลออก:
      ```text
      302 Found · location: /login?next=%2F
      ```
8. **เบราว์เซอร์ (Edge/Chrome) → dashboard_auth/basic (username/password)** (POST /auth/password-login): `hermes_cli/dashboard_auth/routes.py:568`
   - ▶ ข้อมูลเข้า:
      ```text
      {"provider":"basic","username":"learner","password":"••••"}
      ```
   - ◀ ข้อมูลออก:
      ```text
      รหัสถูก → Session(user_id=learner) · รหัสผิด → 401 Invalid credentials
      ```
9. **dashboard_auth/basic (username/password) → เบราว์เซอร์ (Edge/Chrome)** (ออก cookie ที่เซ็นด้วย secret): dashboard_auth/basic (username/password) → เบราว์เซอร์ (Edge/Chrome)
   - ▶ ข้อมูลเข้า:
      ```text
      Session ของ learner
      ```
   - ◀ ข้อมูลออก:
      ```text
      Set-Cookie: hermes_session_at (12 ชม.), hermes_session_rt (30 วัน), hermes_session_provider=basic
      ```
10. **dashboard_auth/basic (username/password) → logs\dashboard-auth.log** (จดลงสมุด): dashboard_auth/basic (username/password) → logs\dashboard-auth.log
   - ▶ ข้อมูลเข้า:
      ```text
      ผล login
      ```
   - ◀ ข้อมูลออก:
      ```text
      {"ts":"...","event":"login_success","provider":"basic","user_id":"learner","ip":"172.18.0.1"}
      ```
11. **hermes dashboard (uvicorn 0.0.0.0:9119) → hermes-data\state.db + logs + config** (หน้าเว็บอ่านไฟล์ชุดเดียวกับ hermes-data): hermes dashboard (uvicorn 0.0.0.0:9119) → hermes-data\state.db + logs + config
   - ▶ ข้อมูลเข้า:
      ```text
      GET /api/sessions + cookie
      ```
   - ◀ ข้อมูลออก:
      ```text
      รายการ session จาก state.db · หน้า LOGS อ่าน agent.log · หน้า KEYS แสดง «redacted:a1b2...e1f2»
      ```
12. **curl.exe (Windows) → hermes dashboard (uvicorn 0.0.0.0:9119)** (curl ไม่มี cookie): `/api/status` เปิดให้ทุกคน · `/api/sessions` = 401
   - ▶ ข้อมูลเข้า:
      ```text
      curl ไม่มี cookie
      ```
   - ◀ ข้อมูลออก:
      ```text
      /api/status → 200 {"version":"0.23.6","auth_required":true,...}
      /api/sessions → 401 {"reason":"no_cookie"}
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `HERMES_DASHBOARD` | string `"1"` | เปิดช่อง dashboard ของ s6 | `compose.yaml` v4 `environment:` | `docker/s6-rc.d/dashboard/run:9` | env ของ container | `hermes-docker\compose.yaml` |
| `ports[0]` | `IP:port:port` | `127.0.0.1:9119` บน Windows → `9119` ใน container | `compose.yaml` v4 | Docker Engine | `0.0.0.0:9119` | `hermes-docker\compose.yaml` |
| `HERMES_DASHBOARD_BASIC_AUTH_USERNAME` | string | ชื่อ login | `hermes config set` | `_settings()` `basic/__init__.py:334` | `/opt/data/.env` | `hermes-data\.env` |
| `HERMES_DASHBOARD_BASIC_AUTH_PASSWORD` | string (ลับ) | รหัสผ่าน (hash ในหน่วยความจำ) | `hermes config set` | `_settings()` | `/opt/data/.env` | `hermes-data\.env` |
| `HERMES_DASHBOARD_BASIC_AUTH_SECRET` | hex 64 ตัว (ลับ) | กุญแจเซ็น cookie | `sh -c` + `hermes config set` | `_resolve_secret()` `:295` | `/opt/data/.env` | `hermes-data\.env` |
| cookie `hermes_session_at` / `_rt` | `base64(JSON).ลายเซ็น` | บัตรผ่าน 12 ชม. / บัตรต่ออายุ 30 วัน (`sub`, `sid`, `kind`, `exp`) | `_mint_session()` | gate middleware | - | เก็บในเบราว์เซอร์ |
| บรรทัด audit | JSON ต่อบรรทัด | `ts`, `event`, `provider`, `reason`, `user_id`, `ip` | `hermes_cli/dashboard_auth/audit.py` | คุณ | `/opt/data/logs/dashboard-auth.log` | `hermes-data\logs\dashboard-auth.log` |
| รหัสออกของช่อง dashboard | int | 0 = ไม่ได้สั่งเปิด · 78 = ปฏิเสธเพราะการตั้งค่า (จอด) · 1 = plugin โหลดไม่ขึ้น (ลองใหม่) | `main_dashboard.py:792` | `finish` script, `s6-svstat` | `/run/service/dashboard` | - |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `docker/s6-rc.d/dashboard/run:3`, `:9-20`, `:28-29`, `:42-49`, `:53-54` · `docker/s6-rc.d/dashboard/finish:25-28`, `:30-40`
- `hermes_cli/main.py:2419` (`cmd_dashboard()`), `:2374-2385` · `hermes_cli/main_dashboard.py:782-793` (`_start_dashboard_server()`) · `gateway/restart.py:17`
- `hermes_cli/web_server.py:889` (`_no_auth_provider_message()`), `:1002` (`_configure_auth_gate()`), `:1041-1048`, `:1058`, `:1059-1063`, `:457` (`_dashboard_auth_gate`) · `hermes_cli/web_server_boundary.py:18`, `:137` (`should_require_auth()`)
- `plugins/dashboard_auth/basic/__init__.py:39-40`, `:60`, `:123`, `:191`, `:295`, `:334-363`, `:390` · `hermes_cli/dashboard_auth/routes.py:568` · `public_paths.py:9` · `audit.py:63`
- docs `website/docs/user-guide/docker.md:117-178` (Running the dashboard), `:268`, `:812` · `docker-compose.windows.yml:24-38`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) ทุกกล่องอยู่ที่ `D:\hermes-learn\hermes-docker` ยกเว้นกล่อง 25-26 ที่ทำในเบราว์เซอร์ · ต้องทำบท 24 จบก่อน (container ถูก `stop` ไว้) · **ไฟล์ที่แก้: `compose.yaml` v3 → v4** (กล่อง 7) · `hermes-data\.env` ให้ `hermes config set` เขียน (กล่อง 15-17) · ไม่มีค่าใช้จ่าย

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกคำสั่ง `docker compose` ของบทนี้ต้องรันข้าง `compose.yaml` ของ Hermes
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```
4. **อธิบาย:** `cd` = เปลี่ยนโฟลเดอร์ · `/d` = เปลี่ยนไดรฟ์ไป D: ด้วย (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (บท 20 ขั้นที่ 1)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 2: ให้ CMD แสดง UTF-8

1. **ทำไปเพื่ออะไร:** ให้สัญลักษณ์ `✓`, `—`, `•` ในข้อความของ Hermes ขึ้นจอถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```
4. **อธิบาย:** `chcp 65001` = ใช้ code page UTF-8 ในหน้าต่างนี้ (บท 23) · เปลี่ยนอะไร: การแสดงผลของหน้าต่างนี้เท่านั้น
5. **ผลที่ควรเห็น:** 
   ```text
   Active code page: 65001
   ```
6. **ถ้า error:** undo: ปิดหน้าต่าง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (เปลี่ยน code page): เคยอธิบายแล้วในบท 23

#### ขั้นที่ 3: เริ่ม Hermes

1. **ทำไปเพื่ออะไร:** ปลุก container เดิมที่บท 24 stop ไว้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose start
   ```
4. **อธิบาย:** `start` = เริ่ม container ที่มีอยู่แล้ว ไม่สร้างใหม่ (บท 22) · เปลี่ยนอะไร: container กลับมาวิ่ง
5. **ผลที่ควรเห็น:** รอราว 30 วินาทีก่อนทำกล่องถัดไป
   ```text
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** `has no container to start` = ใช้ `docker compose up -d` · `error during connect` = เปิด Docker Desktop ก่อน · undo: `docker compose stop`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6-overlay /init (PID 1)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งเริ่ม): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (start container เดิม): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → s6-overlay /init (PID 1)** (/init เริ่มใหม่): s6 เปิดช่อง (slot) ของ `main-hermes` และ `dashboard` ทุกครั้ง (บท 18)

#### ขั้นที่ 4: ดู PORTS ก่อนแก้

1. **ทำไปเพื่ออะไร:** เห็นว่าตอนนี้ container ยังไม่เปิด port ให้ Windows
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose ps
   ```
4. **อธิบาย:** คอลัมน์ `PORTS` ว่าง เพราะ compose.yaml v3 (บท 20) ไม่มี `ports:` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** STATUS ขึ้นต้นด้วย `Up` และ PORTS ว่าง
   ```text
   NAME                    IMAGE                                          COMMAND                  SERVICE   CREATED       STATUS          PORTS
   hermes-learn-hermes-1   nousresearch/hermes-agent:v0.23.6@sha256:0b…   "/opt/hermes/docker/…"   hermes    xx days ago   Up 35 seconds
   ```
   - 1. 👀 สังเกต `Up 35 seconds`: container วิ่งอยู่ และท้ายบรรทัด (คอลัมน์ PORTS) ว่าง = ยังไม่ publish port
6. **ถ้า error:** `Restarting` = แปะ `docker compose logs --tail 50` กลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอรายการ): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตอบสถานะ): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 5: ลองเคาะ port 9119 จาก Windows (ก่อนเปิด) 📋

1. **ทำไปเพื่ออะไร:** รู้ผลแบบ "ไม่มีใครฟังอยู่เลย" ไว้เทียบกับกล่อง 13 และ 22
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   curl -sS -m 5 http://127.0.0.1:9119/api/status
   ```
4. **อธิบาย:** `curl` = โปรแกรมส่งคำขอ HTTP จาก command line · `-s` = เงียบ ไม่แสดงแถบความคืบหน้า · `-S` = แต่ถ้า error ให้แสดง · `-m 5` = รอไม่เกิน 5 วินาที · `http://127.0.0.1:9119` = เครื่องตัวเอง (localhost บท 14) port 9119 · `/api/status` = endpoint สถานะของ dashboard · **ใน PowerShell คำว่า `curl` เป็นชื่อแฝงของ `Invoke-WebRequest` ไม่ใช่โปรแกรมเดียวกัน** บทนี้ใช้ CMD จึงได้ curl.exe ตัวจริง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** error 7 = ไม่มีโปรแกรมไหนบน Windows รับ port 9119 · บน Windows ตัวเลข `after ... ms` อาจเป็นราว 2000
   ```text
   curl: (7) Failed to connect to 127.0.0.1 port 9119 after 0 ms: Couldn't connect to server
   ```
   - 1. 👀 สังเกต `(7)`: รหัส 7 ของ curl = ต่อไม่ติดเลย
   📋 แปะผลนี้
6. **ถ้า error:** `'curl' is not recognized` = Windows เก่ากว่า 10 (1803) ข้ามกล่อง curl ทั้งบทแล้วใช้เบราว์เซอร์แทน · ได้ JSON กลับมา = มีอะไรใช้ port 9119 อยู่แล้ว แปะผลกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → curl.exe (Windows) → Docker Desktop port forward 127.0.0.1:9119
   - ① **CMD (cmd.exe) → curl.exe (Windows)** (พิมพ์คำสั่ง): ใน CMD คำว่า `curl` = `C:\Windows\System32\curl.exe` (มีมากับ Windows 10/11)
   - ② **curl.exe (Windows) → Docker Desktop port forward 127.0.0.1:9119** (ต่อ 127.0.0.1:9119): port คือหมายเลขห้องของโปรแกรมบนเครื่อง ถ้าไม่มีโปรแกรมไหนนั่งรอที่ห้อง 9119 การเคาะจะถูกปฏิเสธทันที · *เปรียบเทียบ:* เหมือนกดกริ่งห้องที่ไม่มีคนเช่า
   - ③ **Docker Desktop port forward 127.0.0.1:9119 → CMD (cmd.exe)** (ผลกลับมาที่จอ): Docker Desktop port forward 127.0.0.1:9119 → CMD (cmd.exe)

#### ขั้นที่ 6: ดูช่อง dashboard ของ s6 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า image มีช่องสำหรับ dashboard อยู่แล้ว แต่ปิดเพราะยังไม่ได้สั่งเปิด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes /command/s6-svstat /run/service/dashboard
   ```
4. **อธิบาย:** `/command/s6-svstat` = เครื่องมือของ s6-overlay (บท 18) บอกสถานะ service · ต้องพิมพ์ path เต็มเพราะ `/command` ไม่อยู่ใน PATH ของ `exec` (docs `docker.md:811`) · `/run/service/dashboard` = ช่องของ dashboard ที่ image ประกาศไว้เสมอ (`docker/s6-rc.d/dashboard/run:3`) · สคริปต์ `run` เช็ก `HERMES_DASHBOARD` ก่อน (`:9-20`) ถ้าไม่ได้ตั้ง = exit 0 ทันที แล้ว `finish` ตอบ 125 = "อย่าปลุกซ้ำ" (`docker/s6-rc.d/dashboard/finish:30-40`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   down (exitcode 0) 30 seconds, normally up, ready 30 seconds
   ```
   - 1. 👀 สังเกต `down (exitcode 0)`: ปิดอยู่ และครั้งล่าสุดจบด้วย 0 = ปิดเองเพราะไม่ได้สั่งเปิด
   - 2. 👀 สังเกต `normally up`: s6 ตั้งใจให้ช่องนี้เปิด แต่สคริปต์ขอไม่เปิดเอง
   📋 แปะผลนี้
6. **ถ้า error:** `No such file or directory` = พิมพ์ path ผิด ต้องเป็น `/command/s6-svstat` และ `/run/service/dashboard`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6 slot dashboard (run + finish)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → s6 slot dashboard (run + finish)** (อ่านสถานะช่อง dashboard ของ s6): ใน container มีช่องรอ dashboard อยู่แล้ว เหมือนโต๊ะที่จัดไว้ แต่สคริปต์เปิดร้านเห็นว่าไม่มีคำสั่งให้เปิด จึงลุกออกทันทีและบอกหัวหน้ากะว่าไม่ต้องเรียกซ้ำ · *เปรียบเทียบ:* เหมือนโต๊ะหน้าเคาน์เตอร์ที่ว่าง เพราะยังไม่มีใครได้รับมอบหมายให้นั่ง
   - ④ **s6 slot dashboard (run + finish) → CMD (cmd.exe)** (ผลกลับมาที่จอ): s6 slot dashboard (run + finish) → CMD (cmd.exe)

#### ขั้นที่ 7: เขียน compose.yaml v4: เปิด dashboard และ port

1. **ทำไปเพื่ออะไร:** สั่งให้ s6 เปิด dashboard และให้ Docker Desktop ต่อ port 9119 ของ Windows เข้า container
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code compose.yaml
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\compose.yaml` (v4) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```yaml
   # compose.yaml ของ Hermes ตัวจริง (บท 20, เพิ่ม dashboard บท 25)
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
         HERMES_DASHBOARD: "1"
       ports:
         - "127.0.0.1:9119:9119"
       logging:
         driver: json-file
         options:
           max-size: "10m"
           max-file: "3"
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1 | `# ... (บท 20, เพิ่ม dashboard บท 25)` | comment บอกว่าไฟล์นี้แก้ในบทไหน | ไม่มีผลกับ Docker |
   | 14 | `HERMES_DASHBOARD: "1"` | ส่งตัวแปรนี้เข้า container (ต้องใส่ `"1"` เป็นข้อความ) | `docker/s6-rc.d/dashboard/run:9-10` ยอมเปิดเมื่อค่าเป็น 1/true/yes · ไม่ตั้ง `HERMES_DASHBOARD_HOST` จึงใช้ค่าเริ่ม `0.0.0.0` และ port `9119` (`:28-29`) |
   | 15-16 | `ports: / - "127.0.0.1:9119:9119"` | รูปแบบ `IP บน Windows:port บน Windows:port ใน container` · เปิดให้**เฉพาะเครื่องนี้** (127.0.0.1) ไม่ใช่ทุกเครื่องในวง LAN | dashboard ใน container ฟังที่ `0.0.0.0:9119` · Docker Desktop รับที่ Windows แล้วส่งต่อเข้า container (บท 14) |

   **ส่วนที่เปลี่ยน:**
   ```diff
   - # compose.yaml ของ Hermes ตัวจริง (บท 20)
   + # compose.yaml ของ Hermes ตัวจริง (บท 20, เพิ่ม dashboard บท 25)
         environment:
           HERMES_TIMEZONE: Asia/Bangkok
   +       HERMES_DASHBOARD: "1"
   +     ports:
   +       - "127.0.0.1:9119:9119"
         logging:
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** เพิ่ม 3 บรรทัด: `HERMES_DASHBOARD: "1"` ใต้ `environment:` และบล็อก `ports:` · บรรทัด comment บนสุดเปลี่ยนให้รู้ว่าแก้ในบท 25 · ส่วนอื่นเหมือน v3 · **ห้ามเขียน `"9119:9119"` เฉย ๆ** เพราะจะเปิด port ที่ `0.0.0.0` ของ Windows = เครื่องอื่นในวง Wi-Fi เดียวกันเข้าได้ · ยังไม่ใส่รหัสผ่านใน compose.yaml (รหัสอยู่ใน `.env` ของ Hermes เท่านั้น กล่อง 15-17)

4. **อธิบาย:** `code compose.yaml` = เปิดไฟล์ใน VS Code (บท 03) · Ctrl+A แล้ววางโค้ดตัวเต็ม แล้ว Ctrl+S · เปลี่ยนอะไร: `compose.yaml` (ยังไม่มีผลกับ container จนกว่าจะ `up -d`)
5. **ผลที่ควรเห็น:** กล่องถัดไปตรวจ
6. **ถ้า error:** VS Code ไม่เปิด = เปิด VS Code เอง แล้ว File → Open File · undo: วาง v3 (บท 20 ขั้นที่ 12) กลับแล้ว `docker compose up -d`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-docker\compose.yaml (v4)
   - ① **CMD (cmd.exe) → VS Code** (เปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-docker\compose.yaml (v4)** (วาง v4 แล้วบันทึก): เราเพิ่มสองอย่าง: บอก Hermes ให้เปิดหน้าเว็บจัดการ และบอก Docker ให้เจาะช่องจาก Windows เข้าไปถึงหน้าเว็บนั้น โดยช่องนี้รับเฉพาะคนในเครื่องเราเอง · *เปรียบเทียบ:* เหมือนเปิดเคาน์เตอร์บริการในร้าน แล้วติดประตูที่เปิดได้จากในบ้านเท่านั้น

#### ขั้นที่ 8: ตรวจว่า compose อ่าน v4 ถูก 📋

1. **ทำไปเพื่ออะไร:** เช็กก่อนสร้าง container ใหม่ว่า port ผูกกับ 127.0.0.1 จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose config
   ```
4. **อธิบาย:** `config` = แสดงไฟล์หลังแทนค่าตัวแปรแล้ว (บท 12) · ดูบล็อก `ports:` แบบยาว: `host_ip` = IP บน Windows, `published` = port บน Windows, `target` = port ใน container · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ลำดับ key ถูกเรียงตามตัวอักษร
   ```text
   name: hermes-learn
   services:
     hermes:
       ...
       environment:
         HERMES_DASHBOARD: "1"
         HERMES_TIMEZONE: Asia/Bangkok
       ...
       ports:
         - mode: ingress
           host_ip: 127.0.0.1
           target: 9119
           published: "9119"
           protocol: tcp
       restart: unless-stopped
       volumes:
         - type: bind
           source: D:\hermes-learn\hermes-data
           target: /opt/data
   (ตัดเหลือส่วนที่เกี่ยว)
   ```
   - 1. 👀 สังเกต `HERMES_DASHBOARD: "1"`: ตัวแปรที่จะเข้า container
   - 2. 👀 สังเกต `host_ip: 127.0.0.1`: เปิดเฉพาะเครื่องนี้
   - 3. 👀 สังเกต `target: 9119`: port ใน container ที่ dashboard ฟัง
   📋 แปะผลนี้
6. **ถ้า error:** `yaml: line N: ...` = ย่อหน้าผิด ต้องใช้ space ไม่ใช่ Tab และ `ports:` ต้องตรงกับ `environment:` · ไม่มี `host_ip: 127.0.0.1` = ลืมใส่ `127.0.0.1:` หน้า port แก้ก่อนไปต่อ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.yaml (v4) → hermes-docker\.env (ของ compose)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอดูไฟล์หลังแทนค่า): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes-docker\compose.yaml (v4)** (อ่าน compose.yaml v4): docker compose (CLI) → hermes-docker\compose.yaml (v4)
   - ③ **docker compose (CLI) → hermes-docker\.env (ของ compose)** (อ่าน .env ของ compose): แทน `${HERMES_IMAGE}` และ `${HERMES_DATA}` (บท 20)
   - ④ **hermes-docker\.env (ของ compose) → CMD (cmd.exe)** (แสดงผล): hermes-docker\.env (ของ compose) → CMD (cmd.exe)

#### ขั้นที่ 9: สร้าง container ใหม่ตาม v4

1. **ทำไปเพื่ออะไร:** ค่า environment และ ports เปลี่ยนได้ด้วยการสร้าง container ใหม่เท่านั้น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** compose เห็นว่า config เปลี่ยน จึง `Recreate` = ลบ container เก่าแล้วสร้างใหม่จาก image เดิม (บท 11) · ข้อมูลไม่หายเพราะอยู่ใน `hermes-data` (bind mount) · เปลี่ยนอะไร: container ใหม่ที่มี `HERMES_DASHBOARD=1` และ port 9119
5. **ผลที่ควรเห็น:** รอราว 45 วินาทีก่อนทำกล่องถัดไป
   ```text
    Container hermes-learn-hermes-1 Recreate
    Container hermes-learn-hermes-1 Recreated
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
   - 1. 👀 สังเกต `Recreate`: สร้างใหม่ ไม่ใช่แค่ restart
6. **ถ้า error:** `Bind for 127.0.0.1:9119 failed: port is already allocated` = มีโปรแกรมอื่นใช้ 9119 อยู่ ดูด้วย `netstat -ano | findstr :9119` แล้วแปะกลับมา · undo: วาง v3 กลับแล้ว `docker compose up -d`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6-overlay /init (PID 1) → s6 slot dashboard (run + finish)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ลบ container เก่า สร้างใหม่): env ใหม่ + port binding ใหม่
   - ③ **Docker Engine (WSL2) → s6-overlay /init (PID 1)** (/init บูต): Docker Engine (WSL2) → s6-overlay /init (PID 1)
   - ④ **s6-overlay /init (PID 1) → s6 slot dashboard (run + finish)** (เริ่ม service dashboard): คราวนี้ `HERMES_DASHBOARD=1` สคริปต์ run จึงไปต่อ (`docker/s6-rc.d/dashboard/run:53-54`)

#### ขั้นที่ 10: ดู PORTS หลังแก้

1. **ทำไปเพื่ออะไร:** ยืนยันว่า Docker Desktop publish port แล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose ps
   ```
4. **อธิบาย:** คอลัมน์ `PORTS` = `127.0.0.1:9119->9119/tcp` อ่านว่า Windows ที่ 127.0.0.1 port 9119 → ส่งเข้า port 9119 ใน container · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   NAME                    IMAGE                                          COMMAND                  SERVICE   CREATED          STATUS          PORTS
   hermes-learn-hermes-1   nousresearch/hermes-agent:v0.23.6@sha256:0b…   "/opt/hermes/docker/…"   hermes    49 seconds ago   Up 45 seconds   127.0.0.1:9119->9119/tcp
   ```
   - 1. 👀 สังเกต `127.0.0.1:9119->9119/tcp`: Windows (เฉพาะเครื่องนี้) → container
6. **ถ้า error:** PORTS เป็น `0.0.0.0:9119->9119/tcp` = ลืม `127.0.0.1:` ใน compose.yaml แก้ทันที
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → Docker Desktop port forward 127.0.0.1:9119
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอรายการ): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ถามสถานะ): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → Docker Desktop port forward 127.0.0.1:9119** (port binding ของ container): Docker Engine (WSL2) → Docker Desktop port forward 127.0.0.1:9119

#### ขั้นที่ 11: อ่านคำปฏิเสธของ dashboard 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า dashboard ไม่ยอมเปิดเพราะยังไม่มีระบบ login
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose logs --tail 25
   ```
4. **อธิบาย:** `logs --tail 25` = 25 บรรทัดท้ายของ stdout/stderr ของ container (บท 24) · dashboard พิมพ์ข้อความปฏิเสธออก stderr ซึ่ง s6 ส่งต่อมาที่ `docker compose logs` (docs `docker.md:132`) · ข้อความมาจาก `_no_auth_provider_message()` (`hermes_cli/web_server.py:889`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ถ้า 25 บรรทัดยังไม่เห็น `Refusing` ให้ลอง `docker compose logs --tail 60`
   ```text
   hermes-1  | s6-rc: info: service dashboard: starting
   hermes-1  | s6-rc: info: service dashboard successfully started
   (… banner ของ gateway …)
   hermes-1  | Refusing to bind dashboard to 0.0.0.0 — the auth gate engages on non-loopback binds (0.0.0.0), but no auth providers are registered.
   hermes-1  |
   hermes-1  | Configure an auth provider before exposing the dashboard:
   hermes-1  |   • Password: set dashboard.basic_auth.username + password_hash in config.yaml
   hermes-1  |     (hash with: python -c "from plugins.dashboard_auth.basic import hash_password; print(hash_password('your-password'))")
   hermes-1  |   • OAuth: run `hermes dashboard register` (Nous Portal) or install a DashboardAuthProvider plugin.
   hermes-1  |   • Deployment token: provision HERMES_DASHBOARD_SESSION_TOKEN (...)
   hermes-1  | There is no unauthenticated public-dashboard option. For local-only use, bind 127.0.0.1 and leave dashboard.public_url unset; ...
   ```
   - 1. 👀 สังเกต `Refusing to bind dashboard to 0.0.0.0`: ปฏิเสธการเปิดที่ 0.0.0.0
   - 2. 👀 สังเกต `no auth providers are registered`: เหตุผล: ไม่มีระบบ login สักตัว
   - 3. 👀 สังเกต `There is no unauthenticated public-dashboard option.`: ไม่มีทางเปิดแบบไม่มีรหัสบน 0.0.0.0
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีบรรทัด `Refusing` และกล่อง 12 เป็น `up` = เคยตั้ง username/password ไว้แล้ว ข้ามไปกล่อง 18 ได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes dashboard (uvicorn 0.0.0.0:9119) → auth gate (_configure_auth_gate)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอ log ของ container): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (อ่าน stdout/stderr ที่ Engine เก็บ): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **hermes dashboard (uvicorn 0.0.0.0:9119) → auth gate (_configure_auth_gate)** (ก่อนเปิด port ถามยาม): dashboard จะเปิดที่ 0.0.0.0 ซึ่งแปลว่ารับจากทุกทาง ไม่ใช่แค่ในเครื่อง Hermes จึงบังคับว่าต้องมีระบบ login ก่อน ถ้าไม่มีก็ไม่เปิดเลย (fail closed) · *เปรียบเทียบ:* เหมือนร้านที่ตั้งกฎว่าถ้าประตูเปิดออกถนน ต้องมียามตรวจบัตร ไม่มียามวันไหน = วันนั้นไม่เปิดร้าน
   - ④ **auth gate (_configure_auth_gate) → Docker Engine (WSL2)** (ไม่มี provider → พิมพ์เหตุผลออก stderr): `should_require_auth()` `hermes_cli/web_server_boundary.py:137` = host ไม่ใช่ `localhost`/`127.0.0.1`/`::1` (`:18`) · `list_providers()` ว่าง → `DashboardAuthRefusal` (`web_server.py:1058`)
   - ⑤ **Docker Engine (WSL2) → CMD (cmd.exe)** (ผลกลับมาที่จอ): Docker Engine (WSL2) → CMD (cmd.exe)

#### ขั้นที่ 12: ดูรหัสออก 78 ของช่อง dashboard 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า s6 จอดช่องนี้ไว้ ไม่ปลุกซ้ำวนไปเรื่อย ๆ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes /command/s6-svstat /run/service/dashboard
   ```
4. **อธิบาย:** `exitcode 78` = EX_CONFIG "ตั้งค่าผิด รันซ้ำก็ไม่หาย" (`GATEWAY_FATAL_CONFIG_EXIT_CODE = 78` `gateway/restart.py:17`) · `_start_dashboard_server()` แปลงคำปฏิเสธเป็นรหัสนี้ (`hermes_cli/main_dashboard.py:782-793`) · สคริปต์ `finish` เห็น 78 จึงตอบ 125 = จอดไว้ (`docker/s6-rc.d/dashboard/finish:25-28`) · **จอดแล้วจะอยู่อย่างนั้นจนกว่า container จะ restart** (docs `docker.md:132`) · นี่คืออาการเดียวกับ dashboard ใน `docker-compose.windows.yml` ของ upstream ที่บท 18 เจอ (ใช้ `--insecure` ซึ่งไม่มีผลแล้ว) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   down (exitcode 78) 34 seconds, normally up, ready 34 seconds
   ```
   - 1. 👀 สังเกต `exitcode 78`: ปฏิเสธเพราะการตั้งค่า
   - 2. 👀 สังเกต `down`: จอดไว้ ไม่ restart วน
   📋 แปะผลนี้
6. **ถ้า error:** เป็น `up` = มีระบบ login อยู่แล้ว ข้ามไปกล่อง 18
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6 slot dashboard (run + finish)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → s6 slot dashboard (run + finish)** (อ่านสถานะช่อง dashboard ของ s6): รหัสออก 78 คือรหัสตกลงกันว่า "ปัญหาอยู่ที่การตั้งค่า เปิดใหม่กี่รอบก็พังแบบเดิม" ผู้ดูแล (s6) จึงหยุดปลุก ไม่วนเปิดปิดเป็นพันรอบ · *เปรียบเทียบ:* เหมือนพนักงานบอกหัวหน้ากะว่า "กุญแจตู้หาย เรียกผมกี่รอบก็เปิดไม่ได้" หัวหน้าเลยไม่เรียกซ้ำจนกว่าจะเปลี่ยนกะ
   - ④ **s6 slot dashboard (run + finish) → CMD (cmd.exe)** (ผลกลับมาที่จอ): s6 slot dashboard (run + finish) → CMD (cmd.exe)

#### ขั้นที่ 13: ลองเคาะ port 9119 อีกครั้ง 📋

1. **ทำไปเพื่ออะไร:** เทียบกับกล่อง 5: ตอนนี้ประตู Windows เปิดแล้ว แต่ข้างในไม่มีใครรับ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   curl -sS -m 5 http://127.0.0.1:9119/api/status
   ```
4. **อธิบาย:** คำสั่งเดียวกับกล่อง 5 · คราวนี้ Docker Desktop รับการเชื่อมต่อที่ 127.0.0.1:9119 แล้วส่งต่อเข้า container แต่ใน container ไม่มี process ฟัง 9119 จึงถูกตัดสาย · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บน Windows ข้อความอาจเป็น `(52) Empty reply from server` หรือ `(56) Recv failure: Connection was reset` · สำคัญคือ**ไม่ใช่ (7)** แบบกล่อง 5
   ```text
   curl: (56) Recv failure: Connection reset by peer
   ```
   - 1. 👀 สังเกต `(56)`: ต่อติดแล้วแต่ถูกตัดสาย ต่างจาก (7) ในกล่อง 5
   📋 แปะผลนี้
6. **ถ้า error:** ยังเป็น (7) = port ยังไม่ publish กลับไปดูกล่อง 10
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → curl.exe (Windows) → Docker Desktop port forward 127.0.0.1:9119 → hermes dashboard (uvicorn 0.0.0.0:9119)
   - ① **CMD (cmd.exe) → curl.exe (Windows)** (พิมพ์คำสั่ง): ใน CMD คำว่า `curl` = `C:\Windows\System32\curl.exe` (มีมากับ Windows 10/11)
   - ② **curl.exe (Windows) → Docker Desktop port forward 127.0.0.1:9119** (ต่อ 127.0.0.1:9119 ได้): Docker Desktop รับไว้
   - ③ **Docker Desktop port forward 127.0.0.1:9119 → hermes dashboard (uvicorn 0.0.0.0:9119)** (ส่งต่อเข้า container :9119): ประตูฝั่ง Windows เปิดแล้ว แต่ทางเดินไปจบที่ห้องว่าง Docker เลยต้องวางสาย · *เปรียบเทียบ:* เหมือนพนักงานต้อนรับรับสายแล้วโอนไปโต๊ะที่ไม่มีคนนั่ง
   - ④ **hermes dashboard (uvicorn 0.0.0.0:9119) → CMD (cmd.exe)** (ผลกลับมาที่จอ): hermes dashboard (uvicorn 0.0.0.0:9119) → CMD (cmd.exe)

#### ขั้นที่ 14: สุ่มรหัสผ่านให้ dashboard

1. **ทำไปเพื่ออะไร:** ได้รหัสผ่านยาวและเดายาก โดยใช้ Python ที่อยู่ใน container
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes python3 -c "import secrets; print(secrets.token_hex(12))"
   ```
4. **อธิบาย:** `python3 -c "..."` = รันโค้ด Python บรรทัดเดียว · `secrets.token_hex(12)` = สุ่ม 12 byte แบบปลอดภัย แสดงเป็นเลขฐาน 16 ยาว 24 ตัว (มีแค่ 0-9 a-f จึงพิมพ์ใน CMD ได้ไม่ต้องกลัวอักขระพิเศษ และไม่ขึ้นต้นด้วย `-`) · **จดรหัสที่ได้ไว้ใน Notepad หรือ password manager ห้ามแปะในแชต/issue** · เปลี่ยนอะไร: ไม่เปลี่ยน (แค่พิมพ์ออกจอ)
5. **ผลที่ควรเห็น:** ของคุณจะได้คนละค่า (ค่าข้างล่างเป็นตัวอย่างแต่งขึ้น **ห้ามใช้ค่านี้** ใช้ค่าที่เครื่องคุณสุ่มได้)
   ```text
   a1b2c3d4e5f6a7b8c9d0e1f2
   ```
   - 1. ✋ ต้องทำ `a1b2c3d4e5f6a7b8c9d0e1f2`: ค่าตัวอย่าง: จดค่าที่เครื่องคุณสุ่มได้แทน ใช้ในกล่อง 16 และตอน login (กล่อง 26)
6. **ถ้า error:** `python3: not found` = แปะผลกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → python3 ใน container
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → python3 ใน container** (สุ่มด้วย secrets): ไม่ผ่าน shim (ไม่ใช่คำสั่ง hermes)
   - ④ **python3 ใน container → CMD (cmd.exe)** (พิมพ์ออกจอ): python3 ใน container → CMD (cmd.exe)

#### ขั้นที่ 15: ตั้ง username ของ dashboard

1. **ทำไปเพื่ออะไร:** ระบบ login แบบรหัสผ่านต้องมี username ก่อน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config set HERMES_DASHBOARD_BASIC_AUTH_USERNAME learner
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันใน container ที่วิ่งอยู่ (บท 15) · คำสั่ง `hermes` ผ่าน shim แล้วสลับเป็น user hermes (บท 22) · `config set` กับชื่อที่เป็นตัวแปรแบบ `ตัวใหญ่_ขีดล่าง` จะเขียนลง `/opt/data/.env` (= `hermes-data\.env`) ไม่ใช่ config.yaml (เหมือนบท 22) · `learner` = ชื่อที่ใช้ login เปลี่ยนเป็นชื่ออื่นได้ (ภาษาอังกฤษ ไม่มีช่องว่าง) · ตัวแปรนี้ provider `basic` อ่านใน `_settings()` (`plugins/dashboard_auth/basic/__init__.py:341`) · เปลี่ยนอะไร: `hermes-data\.env` +1 บรรทัด
5. **ผลที่ควรเห็น:** 
   ```text
   ✓ Set HERMES_DASHBOARD_BASIC_AUTH_USERNAME in /opt/data/.env
   ```
6. **ถ้า error:** `service "hermes" is not running` = ทำกล่อง 9 ก่อน · undo: `docker compose exec hermes hermes config set HERMES_DASHBOARD_BASIC_AUTH_USERNAME ""` หรือลบบรรทัดใน .env ด้วย VS Code
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\.env ↔ /opt/data/.env** (เขียนต่อท้าย .env): HERMES_DASHBOARD_BASIC_AUTH_USERNAME=learner
   - ⑥ **hermes-data\.env ↔ /opt/data/.env → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 16: ตั้งรหัสผ่านของ dashboard

1. **ทำไปเพื่ออะไร:** เก็บรหัสผ่านไว้ใน `.env` ของ Hermes ที่เดียว (ไม่อยู่ใน compose.yaml)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config set HERMES_DASHBOARD_BASIC_AUTH_PASSWORD <รหัสจากกล่อง 14>
   ```
4. **อธิบาย:** **แทน `<รหัสจากกล่อง 14>` ด้วยรหัสของคุณ** (ไม่ต้องมี `<` `>`) · ตอน dashboard เริ่ม provider `basic` จะ hash รหัสนี้ด้วย scrypt ในหน่วยความจำ (`_settings()` `plugins/dashboard_auth/basic/__init__.py:364-366`, `hash_password()` `:60`) แล้วเทียบตอน login (`complete_password_login()` `:191`) · ข้อความ `✓ Set` ไม่พิมพ์ค่าออกจอ · รหัสจะค้างในประวัติของหน้าต่าง CMD นี้ (ปุ่มลูกศรขึ้น) ปิดหน้าต่างเมื่อจบบท · เปลี่ยนอะไร: `hermes-data\.env` +1 บรรทัด
5. **ผลที่ควรเห็น:** 
   ```text
   ✓ Set HERMES_DASHBOARD_BASIC_AUTH_PASSWORD in /opt/data/.env
   ```
6. **ถ้า error:** `unrecognized arguments` = รหัสมีช่องว่าง ใช้รหัสจากกล่อง 14 ตรง ๆ · undo: ตั้งค่าใหม่ทับด้วยคำสั่งเดิม
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\.env ↔ /opt/data/.env** (เขียนต่อท้าย .env): HERMES_DASHBOARD_BASIC_AUTH_PASSWORD=•••• (ไม่แสดง)
   - ⑥ **hermes-data\.env ↔ /opt/data/.env → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 17: ตั้งกุญแจเซ็นบัตรผ่าน (secret)

1. **ทำไปเพื่ออะไร:** ให้บัตรผ่าน (cookie) ที่ได้ตอน login ยังใช้ได้หลัง restart
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes sh -c "hermes config set HERMES_DASHBOARD_BASIC_AUTH_SECRET $(python3 -c 'import secrets; print(secrets.token_hex(32))')"
   ```
4. **อธิบาย:** `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด · `$(...)` = sh รันคำสั่งในวงเล็บก่อนแล้วเอาผลมาแทนที่ (CMD ไม่แปลง `$` จึงส่งผ่านไปถึง sh ตรง ๆ) · `token_hex(32)` = 64 ตัวอักษรสุ่ม · **ค่า secret ไม่ขึ้นจอเลย** · ถ้าไม่ตั้ง Hermes สุ่มกุญแจใหม่ทุกครั้งที่ dashboard เริ่ม ทำให้ต้อง login ใหม่ทุก restart (`_resolve_secret()` `plugins/dashboard_auth/basic/__init__.py:295`) · ห้ามใส่ข้อความ `$(openssl rand ...)` ลงไฟล์ตรง ๆ Hermes จะไม่ใช้ (`:308`) · เปลี่ยนอะไร: `hermes-data\.env` +1 บรรทัด
5. **ผลที่ควรเห็น:** 
   ```text
   ✓ Set HERMES_DASHBOARD_BASIC_AUTH_SECRET in /opt/data/.env
   ```
6. **ถ้า error:** `sh: syntax error` = เครื่องหมายคำพูดหาย: ข้างนอกใช้ `"` ข้างในใช้ `'` · undo: ตั้งค่าใหม่ทับ (บัตรผ่านเก่าทั้งหมดจะใช้ไม่ได้)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → sh ใน container (root) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec sh): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → sh ใน container (root)** (sh แทนค่า $(...)): เครื่องหมาย $( ) คือให้ shell ทำงานย่อยก่อน แล้วเอาผลมาเติมในช่องว่าง ค่าสุ่มจึงไปถึงไฟล์โดยไม่ผ่านตาเรา · *เปรียบเทียบ:* เหมือนให้เครื่องพิมพ์บัตรพิมพ์รหัสใส่ซองปิดผนึกส่งตรงถึงตู้ ไม่ผ่านมือคนกลาง
   - ④ **sh ใน container (root) → hermes shim (/opt/hermes/bin/hermes)** (เรียก hermes): shim สลับเป็น user hermes (บท 22)
   - ⑤ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (config set): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑥ **hermes (CLI ใน container) → hermes-data\.env ↔ /opt/data/.env** (เขียนต่อท้าย .env): hermes (CLI ใน container) → hermes-data\.env ↔ /opt/data/.env
   - ⑦ **hermes-data\.env ↔ /opt/data/.env → CMD (cmd.exe)** (ผลกลับมาที่จอ): hermes-data\.env ↔ /opt/data/.env → CMD (cmd.exe)

#### ขั้นที่ 18: เช็กชื่อตัวแปรที่เพิ่ม (ไม่เอาค่า) 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า `.env` มีครบ 3 บรรทัด โดยไม่เปิดเผยรหัส
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes sh -c "grep -n ^HERMES_DASHBOARD /opt/data/.env | cut -d= -f1"
   ```
4. **อธิบาย:** `grep -n ^HERMES_DASHBOARD` = หาบรรทัดที่**ขึ้นต้น**ด้วยคำนี้ พร้อมเลขบรรทัด · `| cut -d= -f1` = ตัดเอาเฉพาะส่วนก่อน `=` (ชื่อตัวแปร) ทิ้งค่าไป (เทคนิคเดียวกับบท 22) · `|` อยู่ในเครื่องหมายคำพูดจึงทำงานใน sh ของ container ไม่ใช่ใน CMD · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เลขบรรทัดของคุณอาจต่าง (ไฟล์ของคุณมี key ของ provider จากบท 22 ด้วย)
   ```text
   544:HERMES_DASHBOARD_BASIC_AUTH_USERNAME
   545:HERMES_DASHBOARD_BASIC_AUTH_PASSWORD
   546:HERMES_DASHBOARD_BASIC_AUTH_SECRET
   ```
   📋 แปะผลนี้
6. **ถ้า error:** มีไม่ครบ 3 บรรทัด = ทำกล่องที่ขาดซ้ำ · เห็นค่าหลัง `=` = ลืม `| cut -d= -f1` อย่าแปะผลนั้น
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → sh ใน container (root) → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec sh): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → sh ใน container (root)** (grep | cut): Docker Engine (WSL2) → sh ใน container (root)
   - ④ **sh ใน container (root) → hermes-data\.env ↔ /opt/data/.env** (อ่าน .env): sh ใน container (root) → hermes-data\.env ↔ /opt/data/.env
   - ⑤ **hermes-data\.env ↔ /opt/data/.env → CMD (cmd.exe)** (เฉพาะชื่อ): hermes-data\.env ↔ /opt/data/.env → CMD (cmd.exe)

#### ขั้นที่ 19: restart เพื่อปลุก dashboard ที่ถูกจอด

1. **ทำไปเพื่ออะไร:** ช่องที่จอดด้วย 78 จะเปิดใหม่ก็ต่อเมื่อ container restart
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose restart
   ```
4. **อธิบาย:** `restart` = stop แล้ว start container เดิม (ไม่สร้างใหม่ เพราะ compose.yaml ไม่ได้เปลี่ยน) · s6 เริ่มช่อง dashboard ใหม่ คราวนี้ `.env` มีรหัสแล้ว · เปลี่ยนอะไร: process ใน container เริ่มใหม่
5. **ผลที่ควรเห็น:** รอราว 45 วินาที
   ```text
    Container hermes-learn-hermes-1 Restarting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** undo: ไม่ต้อง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6 slot dashboard (run + finish) → hermes dashboard (uvicorn 0.0.0.0:9119) → load_hermes_dotenv() → hermes-data\.env ↔ /opt/data/.env → dashboard_auth/basic (username/password)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง restart): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (stop + start): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → s6 slot dashboard (run + finish)** (s6 เริ่มช่อง dashboard): Docker Engine (WSL2) → s6 slot dashboard (run + finish)
   - ④ **s6 slot dashboard (run + finish) → hermes dashboard (uvicorn 0.0.0.0:9119)** (เริ่ม hermes dashboard): s6 slot dashboard (run + finish) → hermes dashboard (uvicorn 0.0.0.0:9119)
   - ⑤ **hermes dashboard (uvicorn 0.0.0.0:9119) → load_hermes_dotenv()** (โหลด .env): เหมือนทุกคำสั่ง hermes (บท 22)
   - ⑥ **load_hermes_dotenv() → hermes-data\.env ↔ /opt/data/.env** (อ่าน 3 ตัวแปรใหม่): load_hermes_dotenv() → hermes-data\.env ↔ /opt/data/.env
   - ⑦ **hermes dashboard (uvicorn 0.0.0.0:9119) → dashboard_auth/basic (username/password)** (discover_plugins() → register()): ระบบ login เป็น plugin ที่มากับ Hermes จะลงทะเบียนตัวเองก็ต่อเมื่อเจอ username และรหัสผ่าน พอลงทะเบียนแล้ว ยามหน้าประตูจึงมีวิธีตรวจบัตร · *เปรียบเทียบ:* เหมือนบริษัท รปภ. ส่งยามมาประจำเมื่อได้รับรายชื่อพนักงานแล้ว

#### ขั้นที่ 20: ดูช่อง dashboard อีกครั้ง 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า dashboard วิ่งแล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes /command/s6-svstat /run/service/dashboard
   ```
4. **อธิบาย:** เหมือนกล่อง 6 และ 12 · `up (pid ...)` = process ของ dashboard วิ่งอยู่ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   up (pid 164 pgid 164) 40 seconds
   ```
   - 1. 👀 สังเกต `up (pid 164`: dashboard วิ่งแล้ว
   📋 แปะผลนี้
6. **ถ้า error:** ยังเป็น `down (exitcode 78)` = provider ยังไม่ลงทะเบียน ดูกล่อง 18 แล้ว `docker compose logs --tail 40` แปะกลับมา · `down (exitcode 1)` วนไปมา = plugin โหลดไม่ขึ้น แปะ logs กลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6 slot dashboard (run + finish)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → s6 slot dashboard (run + finish)** (อ่านสถานะช่อง dashboard ของ s6): `s6-svstat` อ่านสถานะจาก `/run/service/dashboard` (ไม่ผ่าน shim เพราะไม่ใช่คำสั่ง hermes)
   - ④ **s6 slot dashboard (run + finish) → CMD (cmd.exe)** (ผลกลับมาที่จอ): s6 slot dashboard (run + finish) → CMD (cmd.exe)

#### ขั้นที่ 21: หาบรรทัดยืนยันใน agent.log 📋

1. **ทำไปเพื่ออะไร:** เห็นจาก log ว่าเปิดที่ 0.0.0.0 แบบมี auth gate และใช้ provider ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /c:"Dashboard binding" D:\hermes-learn\hermes-data\logs\agent.log
   ```
4. **อธิบาย:** `findstr /c:"..."` = หาบรรทัดที่มีข้อความนี้ทั้งก้อน (บท 24) · บรรทัดนี้เขียนใน `_configure_auth_gate()` หลังเช็กว่ามี provider (`hermes_cli/web_server.py:1059-1063`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** มี 1 บรรทัดต่อการเปิด dashboard หนึ่งครั้ง
   ```text
   2026-12-11 03:27:40,986 INFO hermes_cli.web_server: Dashboard binding to 0.0.0.0 with auth gate enabled. Providers: basic
   ```
   - 1. 👀 สังเกต `with auth gate enabled`: เปิดแบบมียาม
   - 2. 👀 สังเกต `Providers: basic`: ใช้ระบบ username/password
   📋 แปะผลนี้
6. **ถ้า error:** ไม่เจอเลย = dashboard ยังไม่ขึ้น กลับไปกล่อง 20
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → logs\agent.log
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (findstr): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → logs\agent.log** (อ่านไฟล์บน D:): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 22: เคาะหน้าแรกด้วย curl 📋

1. **ทำไปเพื่ออะไร:** เห็นว่ายามส่งคนที่ยังไม่ login ไปหน้า login
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   curl -si http://127.0.0.1:9119/
   ```
4. **อธิบาย:** `-i` = แสดง header ของคำตอบด้วย · `302 Found` + `location: /login?next=%2F` = "ไปที่หน้า login ก่อน แล้วค่อยกลับมาที่ `/`" (`%2F` คือ `/` แบบเข้ารหัส) · `server: uvicorn` = web server ของ Python ที่ dashboard ใช้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   HTTP/1.1 302 Found
   date: Fri, 11 Dec 2026 03:28:44 GMT
   server: uvicorn
   content-length: 0
   location: /login?next=%2F
   vary: Origin
   ```
   - 1. 👀 สังเกต `302 Found`: ให้ไปที่อื่น
   - 2. 👀 สังเกต `location: /login?next=%2F`: ไปหน้า login
   📋 แปะผลนี้
6. **ถ้า error:** `(56)` แบบกล่อง 13 = dashboard ยังไม่ขึ้น
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → curl.exe (Windows) → Docker Desktop port forward 127.0.0.1:9119 → hermes dashboard (uvicorn 0.0.0.0:9119) → auth gate (_configure_auth_gate)
   - ① **CMD (cmd.exe) → curl.exe (Windows)** (พิมพ์คำสั่ง): ใน CMD คำว่า `curl` = `C:\Windows\System32\curl.exe` (มีมากับ Windows 10/11)
   - ② **curl.exe (Windows) → Docker Desktop port forward 127.0.0.1:9119** (ต่อ 127.0.0.1:9119): curl.exe (Windows) → Docker Desktop port forward 127.0.0.1:9119
   - ③ **Docker Desktop port forward 127.0.0.1:9119 → hermes dashboard (uvicorn 0.0.0.0:9119)** (ส่งต่อเข้า container): dashboard เห็นคำขอมาจาก IP ของ Docker (172.x) ไม่ใช่ 127.0.0.1
   - ④ **hermes dashboard (uvicorn 0.0.0.0:9119) → auth gate (_configure_auth_gate)** (middleware ตรวจ cookie): ทุกคำขอต้องผ่านยามก่อน ยามดูว่ามีบัตรผ่าน (cookie) ไหม ไม่มีก็ชี้ไปที่โต๊ะลงทะเบียน · *เปรียบเทียบ:* เหมือนยามที่บอกว่า "แลกบัตรที่โต๊ะนั้นก่อนนะครับ"
   - ⑤ **auth gate (_configure_auth_gate) → CMD (cmd.exe)** (ผลกลับมาที่จอ): auth gate (_configure_auth_gate) → CMD (cmd.exe)

#### ขั้นที่ 23: ขอรายการ session โดยไม่ login 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าข้อมูลจริง (session ใน state.db) ถูกกันไว้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   curl -s http://127.0.0.1:9119/api/sessions
   ```
4. **อธิบาย:** `/api/sessions` = API ที่หน้า Sessions ใช้อ่าน state.db · ไม่มี cookie จึงได้ `401 Unauthorized` เป็น JSON (`reason: no_cookie`) · ทุกครั้งที่ถูกปฏิเสธ Hermes จดลง `dashboard-auth.log` (กล่อง 27) · เปลี่ยนอะไร: `logs\dashboard-auth.log` +1 บรรทัด
5. **ผลที่ควรเห็น:** 
   ```text
   {"error":"unauthenticated","detail":"Unauthorized","reason":"no_cookie","login_url":"/login"}
   ```
   - 1. 👀 สังเกต `"unauthenticated"`: ยังไม่ได้ยืนยันตัวตน
   - 2. 👀 สังเกต `"no_cookie"`: ไม่มีบัตรผ่าน
   📋 แปะผลนี้
6. **ถ้า error:** ได้รายการ session = gate ไม่ทำงาน หยุดแล้วแปะผลกลับมาทันที
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → curl.exe (Windows) → Docker Desktop port forward 127.0.0.1:9119 → hermes dashboard (uvicorn 0.0.0.0:9119) → auth gate (_configure_auth_gate) → logs\dashboard-auth.log
   - ① **CMD (cmd.exe) → curl.exe (Windows)** (พิมพ์คำสั่ง): ใน CMD คำว่า `curl` = `C:\Windows\System32\curl.exe` (มีมากับ Windows 10/11)
   - ② **curl.exe (Windows) → Docker Desktop port forward 127.0.0.1:9119** (GET /api/sessions): curl.exe (Windows) → Docker Desktop port forward 127.0.0.1:9119
   - ③ **Docker Desktop port forward 127.0.0.1:9119 → hermes dashboard (uvicorn 0.0.0.0:9119)** (ส่งต่อ): Docker Desktop port forward 127.0.0.1:9119 → hermes dashboard (uvicorn 0.0.0.0:9119)
   - ④ **hermes dashboard (uvicorn 0.0.0.0:9119) → auth gate (_configure_auth_gate)** (ตรวจ cookie): ไม่มี → 401 และจด audit
   - ⑤ **auth gate (_configure_auth_gate) → logs\dashboard-auth.log** (จดลงสมุด): `hermes_cli/dashboard_auth/audit.py:63`
   - ⑥ **logs\dashboard-auth.log → CMD (cmd.exe)** (ผลกลับมาที่จอ): logs\dashboard-auth.log → CMD (cmd.exe)

#### ขั้นที่ 24: ขอสถานะ (endpoint ที่เปิดให้ทุกคน) 📋

1. **ทำไปเพื่ออะไร:** รู้ว่ามี endpoint ที่ตั้งใจเปิดโดยไม่ต้อง login และมันเปิดเผยอะไร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   curl -s http://127.0.0.1:9119/api/status
   ```
4. **อธิบาย:** `/api/status` อยู่ในรายการ `PUBLIC_API_PATHS` (`hermes_cli/dashboard_auth/public_paths.py:9`, `:15`) เพื่อใช้ตรวจว่าระบบยังมีชีวิต · บอกเวอร์ชัน (`0.23.6`), สถานะ gateway, `auth_required: true`, `auth_providers: ["basic"]` · ไม่มี key หรือข้อความแชต แต่**ใครเข้าถึง port นี้ได้ก็รู้เวอร์ชันของคุณ** อีกเหตุผลที่ต้องผูก 127.0.0.1 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลเป็น JSON บรรทัดเดียวยาว ไม่ต้องแปะทั้งหมด
   ```text
   {"version":"0.23.6","release_date":"2026.9.24","import_keep_host":1,"config_version":56,"latest_config_version":56,"can_update_hermes":false,"gateway_running":true,"gateway_state":"running", ... ,"auth_required":true,"auth_providers":["basic"], ... ,"overall":"ok", ...}
   (จริงเป็นบรรทัดเดียวยาว ~1,600 ตัวอักษร)
   ```
   - 1. 👀 สังเกต `"version":"0.23.6"`: ตรงกับ image ที่ปักหมุด
   - 2. 👀 สังเกต `"auth_required":true`: gate เปิดอยู่
   - 3. 👀 สังเกต `"auth_providers":["basic"]`: ระบบ login ที่ลงทะเบียน
   📋 แปะผลนี้
6. **ถ้า error:** `(56)` = dashboard ยังไม่ขึ้น
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → curl.exe (Windows) → Docker Desktop port forward 127.0.0.1:9119 → hermes dashboard (uvicorn 0.0.0.0:9119) → auth gate (_configure_auth_gate)
   - ① **CMD (cmd.exe) → curl.exe (Windows)** (พิมพ์คำสั่ง): ใน CMD คำว่า `curl` = `C:\Windows\System32\curl.exe` (มีมากับ Windows 10/11)
   - ② **curl.exe (Windows) → Docker Desktop port forward 127.0.0.1:9119** (GET /api/status): curl.exe (Windows) → Docker Desktop port forward 127.0.0.1:9119
   - ③ **Docker Desktop port forward 127.0.0.1:9119 → hermes dashboard (uvicorn 0.0.0.0:9119)** (ส่งต่อ): Docker Desktop port forward 127.0.0.1:9119 → hermes dashboard (uvicorn 0.0.0.0:9119)
   - ④ **hermes dashboard (uvicorn 0.0.0.0:9119) → auth gate (_configure_auth_gate)** (เช็กรายการ public): path อยู่ใน `PUBLIC_API_PATHS` → ผ่านโดยไม่ต้องมี cookie
   - ⑤ **auth gate (_configure_auth_gate) → CMD (cmd.exe)** (ผลกลับมาที่จอ): auth gate (_configure_auth_gate) → CMD (cmd.exe)

#### ขั้นที่ 25: เปิด dashboard ในเบราว์เซอร์ แล้วลองรหัสผิด

1. **ทำไปเพื่ออะไร:** เห็นหน้า login จริง และเห็นว่ารหัสผิดเข้าไม่ได้
2. **เปิดที่ไหน:** [เบราว์เซอร์] อยู่ที่: `เบราว์เซอร์ (Edge หรือ Chrome)` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```text
   http://127.0.0.1:9119
   → กด SIGN IN WITH USERNAME & PASSWORD
   → USERNAME: learner  PASSWORD: wrong-password  → SIGN IN
   ```
4. **อธิบาย:** พิมพ์ URL ในช่องที่อยู่ของเบราว์เซอร์ (ใช้ `127.0.0.1` ไม่ใช่ IP เครื่อง) · ฟอร์มส่ง `POST /auth/password-login` (`hermes_cli/dashboard_auth/routes.py:568`) · รหัสผิดได้ 401 แบบกว้าง ๆ "Invalid username or password" ไม่บอกว่าผิดที่ชื่อหรือรหัส (`:568-575` docstring) · ลองผิดรัว ๆ จะโดนจำกัด 429 · เปลี่ยนอะไร: `dashboard-auth.log` +1 บรรทัด `login_failure`
5. **ผลที่ควรเห็น:** ผลจาก Chromium ใน cloud
   ```text
   หน้า Sign in (หัว NOUSRESEARCH · SIGN IN)
     ปุ่ม  SIGN IN WITH USERNAME & PASSWORD
     ช่อง USERNAME / PASSWORD
     ข้อความแดง: Invalid username or password.
     ท้ายหน้า: PUBLIC BIND · AUTH REQUIRED
   ```
   - 1. 👀 สังเกต `Invalid username or password.`: ไม่บอกว่าผิดที่ชื่อหรือรหัส
   - 2. 👀 สังเกต `PUBLIC BIND · AUTH REQUIRED`: dashboard รู้ตัวว่าเปิดที่ 0.0.0.0
6. **ถ้า error:** หน้าโหลดไม่ขึ้น = กลับไปกล่อง 20-22 · ขึ้นคำเตือน HTTPS = ปกติสำหรับ http บนเครื่องตัวเอง กดเข้าได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** เบราว์เซอร์ (Edge/Chrome) → Docker Desktop port forward 127.0.0.1:9119 → hermes dashboard (uvicorn 0.0.0.0:9119) → dashboard_auth/basic (username/password) → logs\dashboard-auth.log
   - ① **เบราว์เซอร์ (Edge/Chrome) → Docker Desktop port forward 127.0.0.1:9119** (GET / → 302 → /login): เบราว์เซอร์ (Edge/Chrome) → Docker Desktop port forward 127.0.0.1:9119
   - ② **เบราว์เซอร์ (Edge/Chrome) → hermes dashboard (uvicorn 0.0.0.0:9119)** (POST /auth/password-login): เบราว์เซอร์ (Edge/Chrome) → hermes dashboard (uvicorn 0.0.0.0:9119)
   - ③ **hermes dashboard (uvicorn 0.0.0.0:9119) → dashboard_auth/basic (username/password)** (complete_password_login()): Hermes ไม่ได้เก็บรหัสตรง ๆ ในหน่วยความจำ แต่เก็บผลแปลงทางเดียว (hash) แล้วแปลงรหัสที่พิมพ์มาด้วยวิธีเดียวกันมาเทียบ · *เปรียบเทียบ:* เหมือนเทียบลายนิ้วมือ ไม่ต้องเก็บนิ้วจริงไว้
   - ④ **dashboard_auth/basic (username/password) → logs\dashboard-auth.log** (จด login_failure): dashboard_auth/basic (username/password) → logs\dashboard-auth.log
   - ⑤ **hermes dashboard (uvicorn 0.0.0.0:9119) → เบราว์เซอร์ (Edge/Chrome)** (401): hermes dashboard (uvicorn 0.0.0.0:9119) → เบราว์เซอร์ (Edge/Chrome)

#### ขั้นที่ 26: login ด้วยรหัสจริง แล้วเดินดู 3 หน้า 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า dashboard อ่านไฟล์ชุดเดียวกับที่เราเปิดดูใน hermes-data
2. **เปิดที่ไหน:** [เบราว์เซอร์] อยู่ที่: `เบราว์เซอร์ (หน้า login ของ 127.0.0.1:9119)` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```text
   PASSWORD: <รหัสจากกล่อง 14> → SIGN IN
   → เมนู SESSIONS
   → เมนู LOGS
   → เมนู KEYS
   ```
4. **อธิบาย:** login สำเร็จ Hermes ส่ง cookie 3 ตัว: `hermes_session_at` (บัตรผ่าน 12 ชั่วโมง), `hermes_session_rt` (บัตรต่ออายุ 30 วัน), `hermes_session_provider` (`_DEFAULT_TTL_SECONDS` / `_REFRESH_TTL_SECONDS` `plugins/dashboard_auth/basic/__init__.py:39-40`) · cookie เป็นข้อมูล JSON (`sub`, `sid`, `kind`, `exp`) ที่เซ็นด้วย secret จากกล่อง 17 (`_sign()` `:123`) · **SESSIONS** อ่าน state.db (บท 23) · **LOGS** อ่าน agent.log/errors.log/gateway.log (บท 24) · **KEYS** อ่าน .env แต่แสดงแค่ 4 ตัวหน้า 4 ตัวหลัง · **อย่ากด CHAT** ในบทนี้: แชตจาก dashboard รัน agent ใน process ของ dashboard เอง (docs `docker.md:268`) และมีค่าใช้จ่าย · เปลี่ยนอะไร: `dashboard-auth.log` +1 บรรทัด `login_success` · cookie ในเบราว์เซอร์
5. **ผลที่ควรเห็น:** 📋 แปะแค่ 3 อย่าง: ชื่อที่มุมล่าง (`learner via basic v0.23.6`), จำนวน session ที่หน้า SESSIONS, และชื่อไฟล์ที่เลือกได้ในหน้า LOGS · **ห้ามแปะหน้า KEYS**
   ```text
   URL: http://127.0.0.1:9119/?profile=default
   (อาจมีกล่องถาม Help improve Hermes? → กด No thanks)
   เมนูซ้าย: CHAT · SESSIONS · FILES · MODELS · LOGS · CRON · SKILLS · PLUGINS · MCP · CHANNELS · WEBHOOKS · PAIRING · PROFILES · CONFIG · KEYS · SYSTEM ...
   หน้าแรก: Gateway Status: Running · Active Sessions: 0
   มุมล่าง: learner · via basic · v0.23.6
   
   SESSIONS: ห้องแชตจาก state.db (ของคุณควรเห็น session ของบท 23-24)
   LOGS: FILE = AGENT / ERRORS / GATEWAY · LEVEL · COMPONENT · LINES 50/100/200/500
         แสดง agent.log ตัวเดียวกับที่ใช้ hermes logs ในบท 24
   KEYS: HERMES_DASHBOARD_BASIC_AUTH_PASSWORD  «redacted:a1b2...e1f2»  (เห็นแค่ 4 ตัวหน้า 4 ตัวหลัง)
   ```
   - 1. ✋ ต้องทำ `No thanks`: คำถาม telemetry ตอบตามใจ (บท 23)
   - 2. 👀 สังเกต `learner`: ชื่อที่ login
   - 3. 👀 สังเกต `via basic`: provider ที่ใช้
   - 4. 👀 สังเกต `แสดง agent.log ตัวเดียวกับที่ใช้ hermes logs ในบท 24`: ไฟล์เดียวกัน คนละหน้าต่าง
   - 5. 👀 สังเกต `«redacted:a1b2...e1f2»`: ไม่แสดงค่าเต็ม
   📋 แปะผลนี้
6. **ถ้า error:** รหัสถูกแต่เข้าไม่ได้ = พิมพ์ช่องว่างเกิน ลองพิมพ์ใหม่ หรือทำกล่อง 16 ใหม่แล้ว `docker compose restart` · `Too many login attempts` = รอ 1-2 นาที
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** เบราว์เซอร์ (Edge/Chrome) → hermes dashboard (uvicorn 0.0.0.0:9119) → dashboard_auth/basic (username/password) → logs\dashboard-auth.log → hermes-data\state.db + logs + config
   - ① **เบราว์เซอร์ (Edge/Chrome) → hermes dashboard (uvicorn 0.0.0.0:9119)** (POST /auth/password-login (รหัสถูก)): เบราว์เซอร์ (Edge/Chrome) → hermes dashboard (uvicorn 0.0.0.0:9119)
   - ② **hermes dashboard (uvicorn 0.0.0.0:9119) → dashboard_auth/basic (username/password)** (ตรวจรหัส → ออกบัตร): บัตรผ่านคือข้อความที่บอกว่าเราเป็นใครและหมดอายุเมื่อไร แล้วเซ็นด้วยกุญแจลับ ถ้าใครแก้ข้อความ ลายเซ็นจะไม่ตรง Hermes จึงไม่ต้องจำบัตรไว้ในฐานข้อมูล · *เปรียบเทียบ:* เหมือนบัตรเข้างานที่มีตราประทับนูน ปลอมตัวหนังสือได้แต่ปลอมตราไม่ได้
   - ③ **dashboard_auth/basic (username/password) → logs\dashboard-auth.log** (จด login_success): dashboard_auth/basic (username/password) → logs\dashboard-auth.log
   - ④ **เบราว์เซอร์ (Edge/Chrome) → hermes dashboard (uvicorn 0.0.0.0:9119)** (GET /api/sessions (มี cookie)): เบราว์เซอร์ (Edge/Chrome) → hermes dashboard (uvicorn 0.0.0.0:9119)
   - ⑤ **hermes dashboard (uvicorn 0.0.0.0:9119) → hermes-data\state.db + logs + config** (อ่าน state.db / logs / .env): ไฟล์เดียวกับใน hermes-data

#### ขั้นที่ 27: อ่านสมุดลงชื่อของยาม 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าทุกการถูกปฏิเสธและทุก login ถูกจดไว้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\logs\dashboard-auth.log
   ```
4. **อธิบาย:** `type` = พิมพ์เนื้อไฟล์ (บท 21) · ไฟล์นี้เป็น JSON บรรทัดละเหตุการณ์ (`hermes_cli/dashboard_auth/audit.py:1`, path `:63`) · ไม่มีรหัสผ่านในไฟล์ · `ip` = ที่อยู่ที่ dashboard เห็น เป็น IP ของ Docker ไม่ใช่ 127.0.0.1: นี่คือเหตุที่ Hermes นับว่าการเปิด 0.0.0.0 "ไม่ใช่ loopback" แม้คุณเปิดจากเครื่องตัวเอง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** IP บน Windows อาจไม่ใช่ `172.18.0.1` (Docker Desktop ใช้วงอื่นได้)
   ```text
   {"ts":"2026-12-11T03:28:15.398391+00:00","event":"session_rejected","reason":"no_cookie","path":"/api/sessions","ip":"172.18.0.1"}
   {"ts":"2026-12-11T03:28:25.615750+00:00","event":"login_failure","provider":"basic","reason":"invalid_credentials","ip":"172.18.0.1"}
   {"ts":"2026-12-11T03:28:27.179669+00:00","event":"login_success","provider":"basic","user_id":"learner","email":"","org_id":"","ip":"172.18.0.1"}
   ```
   - 1. 👀 สังเกต `"session_rejected"`: กล่อง 23
   - 2. 👀 สังเกต `"login_failure"`: กล่อง 25
   - 3. 👀 สังเกต `"login_success"`: กล่อง 26
   - 4. 👀 สังเกต `"ip":"172.18.0.1"`: IP ที่ dashboard เห็น
   📋 แปะผลนี้
6. **ถ้า error:** `The system cannot find the file specified.` = ยังไม่มีเหตุการณ์ ทำกล่อง 23 และ 25 ก่อน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → logs\dashboard-auth.log
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (type): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → logs\dashboard-auth.log** (อ่านไฟล์บน D:): ระบบรักษาความปลอดภัยที่ดีต้องจดว่าใครพยายามเข้าเมื่อไร สำเร็จหรือไม่ ไฟล์นี้ทำหน้าที่นั้น และเขียนแบบ JSON ทีละบรรทัดให้โปรแกรมอื่นอ่านต่อได้ · *เปรียบเทียบ:* เหมือนสมุดลงชื่อเข้าออกที่ป้อมยาม

#### ขั้นที่ 28: เช็กว่า Windows เปิด 9119 แค่ที่ 127.0.0.1 📋

1. **ทำไปเพื่ออะไร:** ยืนยันจากฝั่ง Windows ว่าเครื่องอื่นในวง LAN เข้าไม่ได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   netstat -ano | findstr :9119
   ```
4. **อธิบาย:** `netstat -ano` = รายการการเชื่อมต่อและ port ที่เปิดฟัง (`-a` ทั้งหมด, `-n` แสดงเป็นตัวเลข, `-o` แสดง PID) · `| findstr :9119` = เอาเฉพาะบรรทัดที่มี `:9119` (`|` = ส่งผลของคำสั่งซ้ายให้คำสั่งขวา) · บรรทัด `LISTENING` ต้องเป็น `127.0.0.1:9119` ไม่ใช่ `0.0.0.0:9119` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** อาจมีบรรทัด `ESTABLISHED` เพิ่มถ้าเบราว์เซอร์ยังเปิดอยู่
   ```text
     TCP    127.0.0.1:9119         0.0.0.0:0              LISTENING       12345
   (ตัวอย่าง: cloud เป็น Linux ไม่มี netstat แบบ Windows · เลขท้าย = PID ของ Docker Desktop)
   ```
   - 1. 👀 สังเกต `127.0.0.1:9119`: ฟังเฉพาะในเครื่อง
   - 2. 👀 สังเกต `LISTENING`: รอรับการเชื่อมต่อ
   📋 แปะผลนี้
6. **ถ้า error:** เห็น `0.0.0.0:9119 ... LISTENING` = compose.yaml ไม่มี `127.0.0.1:` แก้แล้ว `docker compose up -d` ทันที · ไม่มีบรรทัดเลย = container ไม่วิ่ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → netstat (Windows) → Docker Desktop port forward 127.0.0.1:9119
   - ① **CMD (cmd.exe) → netstat (Windows)** (netstat | findstr): CMD (cmd.exe) → netstat (Windows)
   - ② **netstat (Windows) → Docker Desktop port forward 127.0.0.1:9119** (อ่านตาราง port ของ Windows): Docker Desktop เป็นคนฟัง port นี้แทน container

#### ขั้นที่ 29: ให้ compose บอกว่า 9119 ไปทางไหน

1. **ทำไปเพื่ออะไร:** รู้คำสั่งสั้น ๆ ที่ตอบว่า port ใน container ถูกเปิดที่ไหนบน Windows
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose port hermes 9119
   ```
4. **อธิบาย:** `port <service> <port ใน container>` = ถาม Engine ว่า port นี้ถูก publish ที่ IP:port ไหนของ host · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   127.0.0.1:9119
   ```
6. **ถ้า error:** `no port 9119/tcp for container` = ไม่มี `ports:` ใน compose.yaml
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ถาม): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (อ่าน port binding): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 30: หยุด Hermes

1. **ทำไปเพื่ออะไร:** ปิดทั้ง gateway และ dashboard เมื่อจบบท
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose stop
   ```
4. **อธิบาย:** `stop` = หยุดแต่ไม่ลบ container · dashboard ปิดตามเพราะอยู่ใน container เดียวกัน · cookie ในเบราว์เซอร์ยังใช้ได้หลัง start ใหม่ เพราะตั้ง secret ไว้ (ทดสอบใน cloud: restart แล้ว `/api/sessions` ยังได้ 200) · เปลี่ยนอะไร: container หยุด, `127.0.0.1:9119` ปิด
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Stopping
    Container hermes-learn-hermes-1 Stopped
   ```
6. **ถ้า error:** undo: `docker compose start`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6-overlay /init (PID 1)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งหยุด): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (SIGTERM): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → s6-overlay /init (PID 1)** (s6 ปิด gateway และ dashboard): Docker Engine (WSL2) → s6-overlay /init (PID 1)

#### ขั้นที่ 31: ยืนยันว่าหยุดเรียบร้อย 📋

1. **ทำไปเพื่ออะไร:** รหัสออกต้องเป็น 0
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose ps -a
   ```
4. **อธิบาย:** `-a` = รวม container ที่หยุดแล้ว · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   NAME                    IMAGE                                          COMMAND                  SERVICE   CREATED         STATUS                     PORTS
   hermes-learn-hermes-1   nousresearch/hermes-agent:v0.23.6@sha256:0b…   "/opt/hermes/docker/…"   hermes    2 minutes ago   Exited (0) 3 seconds ago
   ```
   - 1. 👀 สังเกต `Exited (0)`: ปิดเรียบร้อย
   📋 แปะผลนี้
6. **ถ้า error:** `Exited (137)` = ถูกฆ่าเพราะปิดช้า แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอรายการ): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตอบสถานะ): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 32: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```
4. **อธิบาย:** ต่อจากนี้ `gh`, `git` และ `docker compose` ทำงานกับ repo บทเรียน · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-anatomy>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ clone (บท 08)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน**

#### ขั้นที่ 33: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 25 ที่ยังอยู่ใน PR #59
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 59
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-uu8zyx` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 25 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-uu8zyx'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 34: เปิดเว็บบทเรียนดูบท 25

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/25-dashboard.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 35: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 59` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 36: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 59
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 37: merge บท 25

1. **ทำไปเพื่ออะไร:** รวมบท 25 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 59 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 25 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#59 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 38: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 25 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 39: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 25 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #59 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 40: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 41: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #59 ...`
6. **ถ้า error:** ไม่เห็น #59 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 42: ติด tag lesson-25

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-25 --target main --title "Lesson 25" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-25` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-25
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-25 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-25 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 43: build เว็บและ /v/25/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/25/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/25/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #57
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 44: ปิดเว็บบทเรียน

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

**(1) ทุกหน้าเว็บที่คุมระบบต้องมี gate แบบ fail closed:** ระบบห้องให้ Hermes หลายตัวคุยกัน หรือแอปองค์กร ควรตั้งกติกาแบบเดียวกัน คือถ้าไม่มีวิธียืนยันตัวตน ให้ไม่เปิดบริการเลย แทนที่จะเปิดแบบไม่มีรหัส **(2) แยก bind ภายในกับการเปิดออกภายนอก:** ใน container ฟัง 0.0.0.0 ได้ แต่ฝั่ง host ต้องเลือกว่าจะเปิดให้ใคร (127.0.0.1, VPN, reverse proxy) **(3) provider เป็น plugin:** ระบบองค์กรเสียบ OIDC/LDAP ของบริษัทได้โดยไม่แก้ core (`plugins/dashboard_auth/*`, plugin-catalog มี LDAP/Feishu) บท 71 จะดูจุดต่อขยายนี้ **(4) audit log เป็น JSON ต่อบรรทัด:** รวมจากหลาย instance เข้าระบบกลางได้ง่าย ใช้ตอบคำถาม "ใครเข้ามาแก้อะไรเมื่อไร" (บท 74)

## 9. Quiz

1. ทำไม dashboard ใน container ต้องฟังที่ `0.0.0.0` ไม่ใช่ `127.0.0.1`
   - เพราะเร็วกว่า
   - เพราะ Windows บังคับ
   - **คำขอที่ Docker ส่งต่อเข้ามามาจาก IP ของ Docker (เช่น 172.18.0.1) ไม่ใช่ 127.0.0.1 ของ container**
   - เพราะ 127.0.0.1 ใช้ไม่ได้ใน Linux
   (หัวข้อ 2.2 · กล่อง 27 (ip ในสมุด))
2. ไม่ได้ตั้งรหัสแล้วเปิด dashboard เกิดอะไรขึ้น
   - เปิดได้แบบไม่มีรหัส
   - **ปฏิเสธ (Refusing to bind ...) จบด้วยรหัส 78 แล้ว s6 จอดช่องไว้**
   - container ล่ม
   - Hermes สุ่มรหัสให้เอง
   (กล่อง 11-12 · `web_server.py:1058`)
3. ใส่รหัสใน `.env` แล้ว ทำไมต้อง `docker compose restart`
   - เพื่อดาวน์โหลด image ใหม่
   - เพื่อให้ compose อ่าน .env ของ compose
   - ไม่ต้องก็ได้
   - **ช่องที่จอดด้วย 78 จะเปิดใหม่เมื่อ container restart และ dashboard อ่าน .env ตอนเริ่ม**
   (กล่อง 19 · docs `docker.md:132`)
4. `ports: "9119:9119"` (ไม่มี 127.0.0.1) อันตรายยังไง
   - **เปิดที่ 0.0.0.0 ของ Windows เครื่องอื่นในวง Wi-Fi เข้า dashboard ได้ และ dashboard แก้ .env/config ได้**
   - ไม่อันตราย มีรหัสแล้ว
   - Docker จะไม่ยอม
   - ทำให้ gateway ช้า
   (หัวข้อ 2.2 · กล่อง 28)
5. ไม่ login แล้ว `curl` endpoint ไหนได้ข้อมูล
   - `/api/sessions`
   - **`/api/status` (อยู่ใน PUBLIC_API_PATHS)**
   - ทุก endpoint
   - ไม่มีเลย
   (กล่อง 23-24 · `public_paths.py:9`)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #59
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #59, tag `lesson-25`, `/v/25/` เปิดได้, ปิด issue #57

## 11. คำถามค้าง

- ทุกขั้นยังไม่ได้ทดสอบบน Windows · ข้อความ error ของ `curl.exe` (ขั้น 5, 13) และ `netstat` (ขั้น 28) บน Windows ยังไม่ยืนยัน
- IP ที่ dashboard เห็นบน Docker Desktop (cloud = `172.18.0.1`) ยังไม่ยืนยัน
- `hermes dashboard --status` ใน container ตอบ `No hermes dashboard or serve processes running.` ทั้งที่ช่อง s6 เป็น up (เห็นใน cloud) ยังไม่รู้สาเหตุ บทนี้จึงใช้ `s6-svstat` แทน

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| dashboard (หน้าเว็บจัดการ Hermes) | โปรแกรมเว็บตัวที่สองใน container เดียวกับ gateway เปิดเมื่อ `HERMES_DASHBOARD=1` ที่ port 9119 ใช้ดู session, log, config และ key ผ่านเบราว์เซอร์ อ่านไฟล์ชุดเดียวกับใน `hermes-data` | เหมือนเคาน์เตอร์บริการในร้าน ที่ลูกค้ามาดูสถานะออร์เดอร์และขอแก้รายการได้ โดยไม่ต้องเดินเข้าครัว |
| bind 0.0.0.0 กับ 127.0.0.1 | ที่อยู่ที่โปรแกรมนั่งรอรับการเชื่อมต่อ `127.0.0.1` = รับเฉพาะจากเครื่องตัวเอง `0.0.0.0` = รับจากทุกทาง ใน container dashboard ต้องฟัง 0.0.0.0 เพราะคำขอจาก Windows ถูก Docker ส่งต่อเข้ามาจาก IP อื่น แต่ฝั่ง Windows เราผูก port ไว้ที่ 127.0.0.1 | เหมือนเปิดประตูห้องในบ้านกว้าง ๆ ได้ ตราบใดที่ประตูรั้วหน้าบ้านเปิดให้เฉพาะคนในบ้าน |
| auth gate (ด่านตรวจตัวตน) | กติกาของ Hermes ว่าถ้า dashboard เปิดที่ที่อยู่ที่ไม่ใช่ loopback ต้องมีระบบ login (provider) อย่างน้อยหนึ่งตัว ถ้าไม่มีจะไม่เปิดเลย (fail closed) แล้วจบด้วยรหัส 78 | เหมือนร้านที่ตั้งกฎว่าวันไหนไม่มียามตรวจบัตร วันนั้นไม่เปิดประตูหน้าร้าน |
| auth provider (ระบบ login แบบ plugin) | plugin ที่บอก dashboard ว่าจะตรวจตัวตนยังไง บทนี้ใช้ `basic` (username/password จาก `HERMES_DASHBOARD_BASIC_AUTH_*` ใน `.env`) แบบอื่นคือ OAuth ของ Nous Portal และ OIDC | เหมือนบริษัท รปภ. ที่ร้านเลือกจ้าง จะตรวจบัตรพนักงานหรือสแกนหน้าก็ได้ แต่ต้องมีสักเจ้า |
| session cookie (บัตรผ่านในเบราว์เซอร์) | ข้อความเล็ก ๆ ที่ dashboard ฝากไว้ในเบราว์เซอร์หลัง login (`hermes_session_at`, `hermes_session_rt`) บอกว่าเป็นใครและหมดอายุเมื่อไร เซ็นด้วย secret เพื่อกันปลอม เบราว์เซอร์ส่งกลับทุกคำขอ จึงไม่ต้องพิมพ์รหัสซ้ำ | เหมือนสายรัดข้อมือที่ได้ตอนเข้างานคอนเสิร์ต แสดงที่ประตูแต่ละโซนแทนการโชว์ตั๋วใหม่ทุกครั้ง |
| audit log (`dashboard-auth.log`) | ไฟล์บันทึกเหตุการณ์ด้านความปลอดภัย บรรทัดละหนึ่ง JSON เช่น login สำเร็จ, รหัสผิด, คำขอที่ไม่มี cookie พร้อมเวลาและ IP ไม่มีรหัสผ่านในไฟล์ | เหมือนสมุดลงชื่อเข้าออกที่ป้อมยาม |
| exit 78 (EX_CONFIG) | รหัสออกที่แปลว่า "การตั้งค่าผิด เปิดใหม่กี่รอบก็ไม่หาย" dashboard ใช้ตอนถูก auth gate ปฏิเสธ แล้ว s6 เห็นรหัสนี้จึงจอดช่องไว้ ไม่ restart วน จนกว่า container จะ restart | เหมือนพนักงานบอกหัวหน้าว่ากุญแจตู้หาย เรียกกี่รอบก็เปิดไม่ได้ หัวหน้าเลยไม่เรียกซ้ำ |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [publish port (ports:)](14-port-network.md) (บท 14) · [localhost / 127.0.0.1](14-port-network.md) (บท 14) · [s6-overlay / init system](18-read-entrypoint.md) (บท 18) · [exit code / สถานะ Exited](10-image-container.md) (บท 10) · [secret](12-compose-env.md) (บท 12) · [.env สองไฟล์](20-compose-hermes.md) (บท 20) · [log (ไฟล์บันทึกการทำงาน)](24-read-logs.md) (บท 24)
<!-- glossary:end -->
