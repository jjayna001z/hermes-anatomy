# บท 43: terminal backend แบบ local

- Phase 4: Tools และ security · anatomy: `terminal-backend` · shell: [CMD] (บางคำสั่งรันใน container ผ่าน `docker compose exec`)
- issue #89 · PR #91 · หน้าเว็บ `site/lessons/43-terminal-local.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-15) กับ image v0.23.6 · **บทนี้ไม่เรียก Claude และไม่ต่อเน็ต**
> **ไฟล์ที่สร้างเอง:** `hermes-docker\lab43\local.py` · **ไม่แก้ config.yaml** · ไฟล์ทดลอง `hermes-data\workspace\lab43.txt` สร้างขั้นที่ 7 ลบขั้นที่ 10
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** terminal tool ไม่ได้รันคำสั่งบน Windows: `terminal.backend: "local"` ใน config.yaml แปลว่า **รันในเครื่องเดียวกับ Hermes** ซึ่งในบทเรียนนี้คือ **container** · ค่าใน config.yaml ถูกคัดเป็นตัวแปร `TERMINAL_*` → `terminal_tool()` หา backend ของ task (สร้างครั้งแรกแล้วใช้ซ้ำ) → ผ่านด่านตรวจ → `LocalEnvironment` เปิด **bash ตัวใหม่ทุกคำสั่ง** แต่ส่ง cd/export ต่อด้วย **snapshot** · คำสั่งรันเป็น user hermes จึง**เห็นและแก้ hermes-data บน D: ได้ และอ่าน .env ได้** แม้ key จะถูกตัดออกจาก env · มองไม่เห็นไดรฟ์ C: · หมดเวลา = exit 124

เส้นทางย่อ: config.yaml → TERMINAL_* → tool call → terminal_tool + ด่านตรวจ → LocalEnvironment → bash ใหม่ + snapshot → /opt/data → D: บน Windows

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** ครัวแบบ local คือครัวในร้านเดียวกับพนักงาน · พ่อครัวกะสั้นคนใหม่มาทำทีละจาน แต่อ่านโน้ตส่งเวร (snapshot) ก่อนเริ่ม · เขาเข้าห้องเก็บของที่ร้านเช่า (hermes-data) ได้ทุกซอก รวมถึงตู้กุญแจ แต่เข้าบ้านเจ้าของร้าน (ไดรฟ์ C:) ไม่ได้

1. **สถานี 1 · config.yaml: terminal::** backend: "local" · cwd: "." · timeout: 180 (ค่าเดียวกับค่าตั้งต้นในโค้ด) · *ร้านอาหาร:* ใบตั้งค่าว่าใช้ครัวไหน เริ่มที่โต๊ะไหน จานละกี่วินาที
2. **สถานี 2 · คัดเป็นตัวแปร TERMINAL_*:** _ensure_terminal_env_bridged() คัดค่าเป็น env แล้วโค้ดของ terminal อ่านจาก env · *ร้านอาหาร:* คัดใบตั้งค่าไปแปะหน้าห้องครัว
3. **สถานี 3 · tool call เข้ามา:** agent loop (บท 42) หรือ local.py เรียก handle_function_call("terminal", {"command": ...}) · *ร้านอาหาร:* ใบสั่งงานจากพนักงานรับเรื่อง
4. **สถานี 4 · terminal_tool + ด่านตรวจ:** หา backend ของ task_id · ตรวจด้วย check_all_command_guards (บท 45) ก่อนรัน · *ร้านอาหาร:* หัวหน้าครัวตรวจใบสั่งว่าปลอดภัยไหม
5. **สถานี 5 · LocalEnvironment ของ task:** สร้างครั้งแรก: init_session ถ่าย snapshot ของ env · เก็บใน _active_environments ใช้ซ้ำทุกคำสั่งของ task เดิม · *ร้านอาหาร:* ครัวของโต๊ะนี้เปิดครั้งเดียว เขียนโน้ตส่งเวรใบแรก
6. **สถานี 6 · bash ใหม่ทุกคำสั่ง + snapshot:** pid ไม่ซ้ำ แต่ source snapshot → cd → รัน → dump env ใหม่ ทำให้ cd/export ติดข้ามคำสั่ง · หมดเวลา = exit 124 · *ร้านอาหาร:* พ่อครัวกะสั้นคนใหม่อ่านโน้ตส่งเวรแล้วทำต่อ
7. **สถานี 7 · เห็นอะไรได้บ้าง:** รันเป็น hermes (uid 10000) · /opt/data อ่าน/เขียนได้ · .env อ่านได้ · key ถูกตัดจาก env · /mnt/c ไม่มี · *ร้านอาหาร:* เข้าห้องเก็บของได้ทุกซอก รวมตู้กุญแจ แต่ไม่มีใครยื่นกุญแจให้
8. **สถานี 8 · ผลโผล่บน D::** ไฟล์ที่ bash เขียนใน /opt/data/workspace เปิดด้วย type บน Windows ได้ทันที · hostname = container ID · *ร้านอาหาร:* ของที่พ่อครัววางในห้องเก็บของ เจ้าของร้านเห็นจากบ้าน

### สถานีทีละสถานี

1. **config.yaml: terminal:**
   - โปรแกรมทำอะไร: `backend` เลือกที่รัน (local, docker, ssh, modal ...) · `cwd` โฟลเดอร์เริ่ม · `timeout` วินาทีต่อคำสั่ง
   - 🍜 ในร้านอาหาร: ใบตั้งค่าห้องครัว
   - เห็นได้ที่: Hands-on ขั้นที่ 4 · โค้ด: `hermes_cli/config_defaults.py:286`
   - ของที่ถืออยู่ในมือ:

   ```text
   backend: "local"  cwd: "."  timeout: 180
   ```
2. **TERMINAL_***
   - โปรแกรมทำอะไร: ค่าถูกคัดเป็นตัวแปรแวดล้อมก่อน แล้ว `_get_env_config()` อ่านจาก env
   - 🍜 ในร้านอาหาร: ใบตั้งค่าที่แปะหน้าครัว
   - เห็นได้ที่: ขั้นที่ 7 ข้อ 0 · โค้ด: `tools/terminal_tool.py:777`
   - ของที่ถืออยู่ในมือ:

   ```text
   TERMINAL_ENV = local
   ```
3. **tool call terminal**
   - โปรแกรมทำอะไร: ทางเดียวกับบท 42: `handle_function_call()` → registry → `terminal_tool()`
   - 🍜 ในร้านอาหาร: ใบสั่งงานเข้าครัว
   - เห็นได้ที่: ขั้นที่ 7 · โค้ด: `tools/terminal_tool.py:1570`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"command": "echo pid=$$"}
   ```
4. **terminal_tool + ด่านตรวจ**
   - โปรแกรมทำอะไร: `_acquire_env()` หา backend ของ task · `_run_approval_guards()` ตรวจคำสั่งก่อนรัน (บท 45)
   - 🍜 ในร้านอาหาร: หัวหน้าครัวตรวจใบสั่ง
   - เห็นได้ที่: ขั้นที่ 7 · โค้ด: `tools/terminal_tool.py:1671`
   - ของที่ถืออยู่ในมือ:

   ```text
   approved
   ```
5. **LocalEnvironment**
   - โปรแกรมทำอะไร: สร้างครั้งแรกแล้วเก็บใช้ซ้ำต่อ task · ตอนสร้างถ่าย snapshot ของ env ด้วย `bash -l` ครั้งเดียว
   - 🍜 ในร้านอาหาร: ครัวของโต๊ะนี้
   - เห็นได้ที่: ขั้นที่ 7 ข้อ 1 · โค้ด: `terminal_backends/local.py:1308`
   - ของที่ถืออยู่ในมือ:

   ```text
   cwd=/opt/hermes timeout=180
   ```
6. **bash ใหม่ + snapshot**
   - โปรแกรมทำอะไร: ทุก `execute()` เปิด bash ใหม่ · `_wrap_command()` source snapshot → cd → รัน → dump env → cwd marker
   - 🍜 ในร้านอาหาร: พ่อครัวกะสั้นที่อ่านโน้ตส่งเวร
   - เห็นได้ที่: ขั้นที่ 7 ข้อ 2-5 · โค้ด: `terminal_backends/environment.py:532`
   - ของที่ถืออยู่ในมือ:

   ```text
   pid=872 / pid=884
   /tmp | LAB43=hello
   ```
7. **/opt/data: เข้าถึงได้แค่ไหน**
   - โปรแกรมทำอะไร: รันเป็น user hermes · อ่าน/เขียน hermes-data และอ่าน .env ได้ · key ถูกกรองออกจาก env ของคำสั่ง (`_make_run_env()`)
   - 🍜 ในร้านอาหาร: ห้องเก็บของและตู้กุญแจของร้าน
   - เห็นได้ที่: ขั้นที่ 7 ข้อ 6-10 · โค้ด: `terminal_backends/local.py:915`
   - ของที่ถืออยู่ในมือ:

   ```text
   can-read-env · grep -c → 0
   ```
8. **D: บน Windows**
   - โปรแกรมทำอะไร: bind mount ทำให้ไฟล์ที่คำสั่งเขียนอยู่บน D: จริง · hostname = container ID ยืนยันว่า local = container
   - 🍜 ในร้านอาหาร: เจ้าของร้านเปิดห้องเก็บของจากบ้าน
   - เห็นได้ที่: ขั้นที่ 8-9 · โค้ด: `Dockerfile:181`
   - ของที่ถืออยู่ในมือ:

   ```text
   written-by-terminal
   ```

## 1. เป้าหมาย

- เข้าใจว่า terminal backend คือที่ที่คำสั่งของ terminal tool ถูกรันจริง และค่าตั้งต้นคือ local
- แยกได้ว่า local ในบทเรียนนี้ = ใน container (ความหมาย ก) ไม่ใช่ Windows และไม่ใช่ sandbox แยก (ความหมาย ข บท 44)
- ไล่ทางเดิน: config.yaml → <code>TERMINAL_*</code> → <code>terminal_tool()</code> → <code>LocalEnvironment</code> → <code>bash -c</code> + snapshot
- รู้ขอบเขตการเข้าถึงของ backend local: hermes-data, .env, key ใน env, timeout

## 1.1 ความรู้ที่ต้องมีก่อน

บท 13 (bind mount) · บท 21 (config.yaml ที่ seed) · บท 22 (user hermes, shim) · บท 34 (ค่าตั้ง → env) · บท 42 (tool call, <code>handle_function_call()</code>)


## 2. เข้าใจก่อนลงมือ
### 2.1 "Docker" 2 ความหมาย (ทวน)

|  | (ก) Hermes รันใน Docker | (ข) Hermes ใช้ Docker เป็น terminal backend |
|---|---|---|
| อะไรอยู่ใน container | Hermes ทั้งตัว (gateway, agent loop) + คำสั่งของ terminal ที่รันแบบ local | Hermes สั่งสร้าง container **อีกตัว** ไว้รันคำสั่งของ agent แยกจากตัวเอง |
| ตั้งที่ไหน | `compose.yaml` ของคุณ (บท 20) | `terminal.backend: docker` ใน config.yaml |
| บทนี้ | ✅ ใช้แบบนี้ + `backend: local` | บท 44 (พร้อมความเสี่ยงของ docker socket) |
เพราะ (ก) คำว่า **local** ในบทนี้จึงแปลว่า "ใน container เดียวกับ Hermes" ไม่ใช่ "บน Windows ของคุณ"

### 2.2 ค่าในหมวด `terminal:` ไปถึงโค้ดยังไง

- ค่าตั้งต้นในโค้ด: `backend: "local"`, `cwd: "."`, `timeout: 180` (`hermes_cli/config_defaults.py:286`, `:292`, `:302`) และ config.yaml ที่ seed ก็เขียนค่าเดียวกัน
- `_ensure_terminal_env_bridged()` (`tools/terminal_tool.py:777`) คัดลอกเป็นตัวแปร `TERMINAL_ENV`, `TERMINAL_CWD`, `TERMINAL_TIMEOUT` แล้ว `_get_env_config()` (`:889`) อ่านจากตัวแปรเหล่านี้
- `cwd: "."` กับ local = โฟลเดอร์ปัจจุบันของ process (`_backend_default_cwd()` `:829-831`, `_resolve_local_initial_cwd()` `terminal_backends/local.py:159`) ใน image คือ `/opt/hermes` (`WORKDIR` `Dockerfile:181`) จึงเห็น `pwd` = `/opt/hermes`


### 2.3 bash ใหม่ทุกคำสั่ง แต่จำ cd/export ได้

- docstring ของ `LocalEnvironment` (`terminal_backends/local.py:1309-1311`): ทุก `execute()` เปิด bash ตัวใหม่ · snapshot เก็บตัวแปรที่ export ข้ามคำสั่ง · cwd ติดไปผ่าน marker ใน stdout
- ตอนสร้าง backend ครั้งแรก `init_session()` (`terminal_backends/environment.py:466`) เปิด `bash -l` หนึ่งครั้งเพื่อจด env ลงไฟล์ snapshot
- ทุกคำสั่งถูกห่อด้วย `_wrap_command()` (`:532`): source snapshot → `cd` → รันคำสั่ง → dump env ใหม่ → พิมพ์ cwd marker ที่ถูกตัดออกจาก output ก่อนถึง Claude (`_parse_cwd_marker()` `:703`)
- backend ถูกเก็บไว้ใช้ซ้ำต่อ task ใน `_active_environments` (`tools/terminal_tool.py:1407`)


### 2.4 คำสั่งของ agent เข้าถึงอะไรได้บ้าง (ผลจากขั้นที่ 7)

| อะไร | ได้ไหม | เพราะ |
|---|---|---|
| ไฟล์ใน image (`/opt/hermes`) | อ่านได้ | เป็น user hermes ใน container เดียวกัน |
| `hermes-data` บน D: | **อ่านและเขียนได้** | bind mount `/opt/data` (บท 13) |
| `hermes-data\.env` | **อ่านได้** | เจ้าของไฟล์คือ hermes คนเดียวกัน |
| key ในตัวแปรแวดล้อม | ไม่เห็น | `_make_run_env()` → `_scrubbed_env()` (`terminal_backends/local.py:915-922`, `_filter_secret_env()` `:310`) |
| ไดรฟ์ C:, ไฟล์อื่นบน Windows | ไม่เห็น | ไม่ได้ mount เข้า container |
ก่อนรันทุกคำสั่งผ่านด่าน `check_all_command_guards()` (`approval/gate.py:1434`) ซึ่งถามคุณเมื่อเจอคำสั่งอันตรายตอนแชตจริง · สคริปต์ในบทนี้ไม่มีคนรอตอบจึงผ่าน · รายละเอียดเรียนบท 45

### 2.5 docs / คอมเมนต์ กับโค้ด

- คอมเมนต์ใน config.yaml ที่ seed บอกว่า local "Commands run directly on your machine" ซึ่งถูกเมื่อรัน Hermes บนเครื่องตรง ๆ แต่ในบทเรียนนี้ "your machine" คือ container (ผลขั้นที่ 7-8)
- ชื่อไฟล์ `tools/environments/local.py` ในเอกสารเก่าเป็นแค่ทางผ่าน (shim) โค้ดจริงย้ายไป `terminal_backends/local.py` แล้ว · ยึดโค้ด



## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/43-terminal-local.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b23`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **hermes-data\config.yaml (terminal:) → _ensure_terminal_env_bridged() → TERMINAL_*** (terminal: → TERMINAL_*): `tools/terminal_tool.py:777`
   - ▶ ข้อมูลเข้า:
      ```text
      config.yaml
      ```
   - ◀ ข้อมูลออก:
      ```text
      TERMINAL_*
      ```
2. **agent loop (บท 42) → terminal_tool()** (tool call: terminal): บท 42 → `terminal_tool()` `:1570`
   - ▶ ข้อมูลเข้า:
      ```text
      tool call
      ```
   - ◀ ข้อมูลออก:
      ```text
      terminal_tool()
      ```
3. **terminal_tool() → LocalEnvironment (backend local)** (หา/สร้าง backend ของ task): แต่ละ session ได้ backend ของตัวเองที่ถูกเก็บไว้ใช้ซ้ำ ไม่สร้างใหม่ทุกคำสั่ง · *เปรียบเทียบ:* ครัวของโต๊ะนี้เปิดครั้งเดียว
   - ▶ ข้อมูลเข้า:
      ```text
      task_id
      ```
   - ◀ ข้อมูลออก:
      ```text
      backend
      ```
4. **terminal_tool() → terminal_tool()** (ตรวจความปลอดภัย): `approval/gate.py:1434` (บท 45)
   - ▶ ข้อมูลเข้า:
      ```text
      คำสั่ง
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำตัดสิน
      ```
5. **LocalEnvironment (backend local) → bash -c (process ใหม่ทุกคำสั่ง)** (bash -c ใหม่): local แปลว่ารันในเครื่องเดียวกับ Hermes ในบทเรียนนี้คือใน container · *เปรียบเทียบ:* ครัวในร้านเดียวกัน
   - ▶ ข้อมูลเข้า:
      ```text
      คำสั่ง
      ```
   - ◀ ข้อมูลออก:
      ```text
      process
      ```
6. **bash -c (process ใหม่ทุกคำสั่ง) → snapshot (ไฟล์ env + cwd)** (source snapshot → cd → รัน → dump): `terminal_backends/environment.py:532`
   - ▶ ข้อมูลเข้า:
      ```text
      snapshot เก่า
      ```
   - ◀ ข้อมูลออก:
      ```text
      snapshot ใหม่
      ```
7. **bash -c (process ใหม่ทุกคำสั่ง) → hermes-data ↔ /opt/data** (เข้าถึง /opt/data): bind mount (บท 13)
   - ▶ ข้อมูลเข้า:
      ```text
      path
      ```
   - ◀ ข้อมูลออก:
      ```text
      ไฟล์
      ```
8. **bash -c (process ใหม่ทุกคำสั่ง) → agent loop (บท 42)** (ผลกลับไปเป็น tool result): บท 42
   - ▶ ข้อมูลเข้า:
      ```text
      output
      ```
   - ◀ ข้อมูลออก:
      ```text
      string JSON
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `terminal.backend` | string | ที่รันคำสั่ง: local, docker, ssh, modal ฯลฯ · ค่าตั้งต้น `local` | seed (บท 21) | `_get_env_config()` ผ่าน `TERMINAL_ENV` | `/opt/data/config.yaml` | `hermes-data\config.yaml` บรรทัด 138 |
| `terminal.cwd` | string | โฟลเดอร์เริ่มต้น · `.` = โฟลเดอร์ของ process (`/opt/hermes`) | seed | `_resolve_config_cwd()` | `/opt/data/config.yaml` | `hermes-data\config.yaml` บรรทัด 139 |
| `terminal.timeout` | int (วินาที) | เวลาสูงสุดต่อคำสั่ง (ค่าตั้งต้น 180) · model ขอ `timeout` เองต่อคำสั่งได้ | seed | `TERMINAL_TIMEOUT` | `/opt/data/config.yaml` | `hermes-data\config.yaml` บรรทัด 142 |
| ผลของ terminal | string JSON `{output, exit_code, error}` | exit 124 = หมดเวลา | `tools/terminal_tool.py` | agent loop (บท 42) | - | - |
| snapshot ของ shell | ไฟล์ข้อความ (bash) | env ที่ export ไว้ + cwd ล่าสุดของ task | `init_session()`, `_wrap_command()` | bash ตัวถัดไป | โฟลเดอร์ temp ของ terminal (ยังไม่ยืนยัน path แน่นอน) | - |
| `HOME` ของคำสั่ง | path | `home_mode: auto` ใน container = `/opt/data/home` | `_apply_profile_home()` | bash | `/opt/data/home` | `hermes-data\home` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `tools/terminal_tool.py:777`, `:829-831`, `:842`, `:889`, `:893`, `:1369`, `:1407`, `:1419`, `:1452`, `:1570`, `:1671`
- `terminal_backends/local.py:159`, `:310`, `:915-922`, `:1308-1311`, `:1339`, `:1429` · `terminal_backends/backends.py:137`
- `terminal_backends/environment.py:466`, `:481`, `:532`, `:703`, `:757` · `approval/gate.py:1434` · `hermes_cli/config_defaults.py:286`, `:292`, `:302` · `Dockerfile:181`
- docs `website/docs/user-guide/configuration.md` (หมวด terminal) และคอมเมนต์ OPTION 1-6 ใน config.yaml ที่ seed

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · กล่อง 1-10 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `lab43\local.py` · **ไม่เรียก Claude** · ไม่แก้ config.yaml · ต้องทำบท 13 (bind mount) และบท 42 (tool call, `handle_function_call()`) ก่อน

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องจนถึงขั้นที่ 10 ทำกับ Hermes ตัวจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```

   **คำสั่งนี้ทำอะไร:** ย้ายหน้าต่าง CMD ไปอยู่ในโฟลเดอร์ hermes-docker ที่มี compose.yaml ของ Hermes
4. **อธิบาย:** `cd /d` (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (บท 20)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 2: ให้ CMD แสดง UTF-8

1. **ทำไปเพื่ออะไร:** ให้ภาษาไทยในผลของสคริปต์แสดงถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```

   **คำสั่งนี้ทำอะไร:** สลับ CMD ให้อ่านตัวอักษรแบบ UTF-8 ภาษาไทยจะได้ไม่เพี้ยน
4. **อธิบาย:** บท 23 · เปลี่ยนอะไร: การแสดงผลของหน้าต่างนี้
5. **ผลที่ควรเห็น:** 
   ```text
   Active code page: 65001
   ```
6. **ถ้า error:** undo: ปิดหน้าต่าง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (เปลี่ยน code page): เคยอธิบายแล้วในบท 23

#### ขั้นที่ 3: ให้ Hermes ตัวจริงรันอยู่

1. **ทำไปเพื่ออะไร:** กล่องถัดไป exec เข้า container ที่วิ่งอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิด Hermes ใน Docker ไว้เบื้องหลัง (ถ้าเปิดอยู่แล้วก็ไม่ทำอะไรเพิ่ม)
4. **อธิบาย:** บท 11 · ถ้าบท 42 ปิดสวิตช์ dump แล้ว จะไม่มีอะไรเปลี่ยน · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** `Running` หรือ `Started`
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรงกับ compose.yaml อยู่แล้ว): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: หาหมวด terminal ใน config.yaml 📋

1. **ทำไปเพื่ออะไร:** เห็นค่าที่บอกว่า terminal tool ใช้ backend ไหน เริ่มที่โฟลเดอร์ไหน และให้เวลากี่วินาที
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /n /b /l /i /c:"terminal:" /c:"  backend:" /c:"  cwd:" /c:"  timeout:" D:\hermes-learn\hermes-data\config.yaml
   ```

   **คำสั่งนี้ทำอะไร:** ค้นไฟล์ config.yaml แล้วโชว์เฉพาะบรรทัดที่ตั้งค่า terminal tool (อ่านอย่างเดียว ไม่แก้ไฟล์)
4. **อธิบาย:** `findstr` (บท 22, 41) · `/n` = เลขบรรทัด · `/b` = ต้องอยู่ต้นบรรทัด (ตัดบรรทัดคอมเมนต์ที่ขึ้นต้นด้วย `#`) · `/l` = หาตรงตัว · `/i` = ไม่สนตัวพิมพ์เล็ก/ใหญ่ (กันบั๊ก findstr หลายคำ บท 36) · `/c:"..."` 4 ตัว = เจอตัวไหนก็แสดง · ช่องว่าง 2 ตัวหน้า `backend:` = key ใต้หมวด · **terminal backend** (ที่ที่คำสั่งของ terminal tool ถูกรันจริง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ใน cloud จำลองด้วย `grep -n` บนไฟล์เดียวกัน (findstr รันบน Linux ไม่ได้) · ยังไม่ได้ทดสอบบน Windows · เลขบรรทัดของคุณอาจต่างถ้าไฟล์เคยถูกเขียนใหม่ (บท 34)
   **สรุปผลใน 1 ประโยค:** terminal tool ใช้ backend local เริ่มที่โฟลเดอร์ปัจจุบัน และให้เวลาคำสั่งละ 180 วินาที

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ตัวเลขหน้า `:` = เลขบรรทัดในไฟล์ config.yaml (findstr ใส่ให้เพราะ `/n`)
   - `terminal:` + 3 บรรทัดถัดมา = ค่าของ terminal tool: ใช้ `local`, เริ่มที่โฟลเดอร์ `.` และให้เวลา 180 วินาทีต่อคำสั่ง
   - บรรทัด `timeout: 300` เลขบรรทัดไกลมาก = เป็นของหมวดอื่นที่บังเอิญมีคำเดียวกัน ไม่เกี่ยวกับ terminal

   ```text
   137:terminal:
   138:  backend: "local"
   139:  cwd: "."  # For local backend: "." = current directory. Ignored for remote backends unless a backend documents otherwise.
   142:  timeout: 180
   1599:  timeout: 300         # Max seconds per script before kill (default: 300 = 5 min)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `137:terminal:` | หัวหมวด terminal | ≈ ใกล้เคียง | เลขบรรทัดต่างได้ |
   | 2 | `138:  backend: "local"` | รันในเครื่องเดียวกับ Hermes | ✅ ต้องเหมือน | = ใน container (ความหมาย ก) · ค่าตั้งต้น `hermes_cli/config_defaults.py:286` |
   | 3 | `139:  cwd: "."` | เริ่มที่โฟลเดอร์ปัจจุบันของ process | ✅ ต้องเหมือน | ใน image = `/opt/hermes` (ขั้นที่ 7 ข้อ 1) |
   | 4 | `142:  timeout: 180` | เวลาสูงสุดต่อคำสั่ง 180 วินาที | ✅ ต้องเหมือน | บรรทัด 140-141 เป็นคอมเมนต์จึงถูก `/b` ตัดออก |
   | 5 | `1599:  timeout: 300` | timeout ของหมวดอื่น | ≈ ใกล้เคียง | อยู่ใต้ `code_execution:` ไม่ใช่ terminal · YAML ดูว่าอยู่หมวดไหนจากการเยื้อง |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีผลเลย = ลืม `/b` หรือช่องว่างไม่ครบ 2 ตัว · `FINDSTR: Cannot open` = path ผิด (บท 21) · `backend:` ไม่ใช่ `"local"` = เคยเปลี่ยน backend ไว้ แปะผลมาก่อนทำต่อ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → findstr / type / del (Windows) → hermes-data\config.yaml (terminal:)
   - ① **CMD (cmd.exe) → findstr / type / del (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → findstr / type / del (Windows)
   - ② **findstr / type / del (Windows) → hermes-data\config.yaml (terminal:)** (อ่านไฟล์ผ่าน bind mount): หมวด terminal: เลือกว่าคำสั่งที่ Claude สั่งผ่าน terminal tool จะไปรันที่ไหน ค่าที่ seed มาคือ local = รันในเครื่องเดียวกับ Hermes · *เปรียบเทียบ:* ใบตั้งค่าว่าใช้ครัวไหน
   - ③ **hermes-data\config.yaml (terminal:) → CMD (cmd.exe)** (บรรทัดที่เจอขึ้นจอ): hermes-data\config.yaml (terminal:) → CMD (cmd.exe)

#### ขั้นที่ 5: สร้างโฟลเดอร์ lab43

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab43
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ว่างชื่อ lab43 ไว้เก็บสคริปต์ของบทนี้
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab43`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab43 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab43`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 6: เขียน local.py (ลอง terminal tool 11 แบบ)

1. **ทำไปเพื่ออะไร:** เรียก terminal tool ตัวจริงตรง ๆ หลายครั้งติดกัน เพื่อดูว่า backend local ทำงานยังไงและเห็นอะไรได้บ้าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab43\local.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์ local.py แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab43\local.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. โหลด `.env` และค่าหมวด `terminal:` ใน config.yaml แบบเดียวกับที่ Hermes ทำตอนเริ่ม
   2. ส่งคำสั่งสั้น ๆ 11 ข้อเข้า tool `terminal` ทีละข้อ (ผ่าน `handle_function_call()` โดยไม่ผ่าน Claude) แล้วพิมพ์ exit code กับ output
   3. แต่ละข้อทดสอบเรื่องเดียว: ใครรันและอยู่เครื่องไหน, เปิด bash ใหม่ทุกครั้ง, จำ cd/export ข้ามคำสั่ง, เห็นไฟล์ไหนบ้าง, เขียนไฟล์ลง workspace, key ถูกซ่อน, หมดเวลา (timeout)
   4. ไฟล์ที่ข้อ 7 เขียนจะไปโผล่ที่ `D:\hermes-learn\hermes-data\workspace\lab43.txt` บน Windows

   ```python
   # local.py: ลองรัน terminal tool แบบ local ตรง ๆ โดยไม่ผ่าน Claude (บท 43)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab43\local.py
   import json
   import os
   import sys

   sys.path.insert(0, "/opt/hermes")
   from hermes_cli.env_loader import load_hermes_dotenv

   load_hermes_dotenv()                      # อ่าน .env + เอา terminal: ใน config.yaml มาเป็น TERMINAL_*
   from tools.calls import handle_function_call


   def run(n, command, **extra):
       raw = handle_function_call("terminal", {"command": command, **extra}, task_id="lab43")
       r = json.loads(raw)
       out = (r.get("output") or "").replace("\n", " | ")
       print(f"{n} $ {command}")
       print(f"    exit={r.get('exit_code')} output={out}")


   print("0 TERMINAL_ENV =", os.getenv("TERMINAL_ENV"), "· TERMINAL_TIMEOUT =", os.getenv("TERMINAL_TIMEOUT"))
   run(1, "whoami; id -u; hostname; pwd")
   run(2, "echo pid=$$")
   run(3, "echo pid=$$")
   run(4, "cd /tmp && export LAB43=hello")
   run(5, "pwd; echo LAB43=$LAB43")
   run(6, "ls /opt/data | head -3; ls /mnt/c")
   run(7, "echo written-by-terminal > /opt/data/workspace/lab43.txt && echo saved")
   run(8, "test -r /opt/data/.env && echo can-read-env")
   print("9 key in Hermes process:", "ANTHROPIC_API_KEY" in os.environ)
   run(10, "env | grep -c -E 'ANTHROPIC|API_KEY'")
   run(11, "sleep 5; echo done", timeout=2)
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# local.py ...` | คอมเมนต์: ไม่เรียก Claude | - |
   | 7-11 | `load_hermes_dotenv() / import handle_function_call` | โหลด .env และแปลงหมวด `terminal:` ใน config.yaml เป็นตัวแปร `TERMINAL_*` แล้วเตรียมทางเรียก tool ทางเดียวกับ loop (บท 42) | `tools/terminal_tool.py:777` |
   | 14-19 | `def run(n, command, **extra)` | เรียก tool `terminal` ด้วย `task_id="lab43"` เดิมทุกครั้ง = ใช้ backend ตัวเดียวกันตลอดสคริปต์ แล้วพิมพ์ exit_code กับ output | `tools/calls.py:295` |
   | 22 | `print("0 TERMINAL_ENV =" ...)` | ดูว่าค่าใน config.yaml กลายเป็นตัวแปรอะไร | `tools/terminal_tool.py:893` |
   | 23 | `whoami; id -u; hostname; pwd` | คำสั่งรันในฐานะใคร ในเครื่องไหน โฟลเดอร์ไหน | - |
   | 24-25 | `echo pid=$$ (2 ครั้ง)` | `$$` = เลข process ของ bash · ต่างกัน = bash ตัวใหม่ทุกคำสั่ง | `terminal_backends/local.py:1309` |
   | 26-27 | `cd /tmp && export LAB43=hello → pwd; echo $LAB43` | ทั้งที่ bash ตัวใหม่ แต่โฟลเดอร์และตัวแปรยังอยู่ = snapshot | `terminal_backends/environment.py:532` |
   | 28 | `ls /opt/data | head -3; ls /mnt/c` | เห็น hermes-data แต่ไม่เห็นไดรฟ์ C: | bind mount (บท 13) |
   | 29 | `echo written-by-terminal > /opt/data/workspace/lab43.txt` | เขียนไฟล์ลง hermes-data (ขั้นที่ 9 จะเปิดจาก Windows) | - |
   | 30 | `test -r /opt/data/.env && echo can-read-env` | เช็กว่าอ่าน .env ได้ไหม **โดยไม่พิมพ์เนื้อไฟล์** | - |
   | 31-32 | `"ANTHROPIC_API_KEY" in os.environ / env | grep -c ...` | key อยู่ใน process ของ Hermes แต่ถูกตัดออกจาก env ของคำสั่ง (นับอย่างเดียว ไม่พิมพ์ค่า) | `terminal_backends/local.py:915-922` |
   | 33 | `run(11, "sleep 5; echo done", timeout=2)` | ให้เวลา 2 วินาทีกับคำสั่งที่ใช้ 5 วินาที | `timeout` ใน schema ของ terminal |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab43\local.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab43\local.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab43\local.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab43\local.py** (คุณวางโค้ดแล้ว Save): VS Code → lab43\local.py

#### ขั้นที่ 7: รัน local.py (ไม่เรียก Claude) 📋

1. **ทำไปเพื่ออะไร:** เห็น 5 เรื่องของ backend local: รันในฐานะใคร/ที่ไหน, bash ใหม่ทุกคำสั่ง, cd/export ติดข้ามคำสั่ง, มองเห็นไฟล์อะไร, key และ timeout
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab43\local.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน local.py ใน container ให้ Hermes รันคำสั่งทดลอง 11 แบบผ่าน terminal tool โดยไม่ถาม Claude
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container ทาง stdin (บท 30) · `-u hermes` = รันเป็น user hermes แบบเดียวกับ gateway (บท 32) · สคริปต์รันคำสั่งจริงใน container: อ่านอย่างเดียว ยกเว้นข้อ 7 ที่เขียนไฟล์ `lab43.txt` ลง `hermes-data\workspace` (ขั้นที่ 10 ลบ) · ข้อ 8 แค่เช็กว่าอ่าน .env ได้ไหม ไม่พิมพ์เนื้อไฟล์ · ข้อ 10 นับจำนวนบรรทัด ไม่พิมพ์ค่า · ข้อ 11 รอ 2 วินาที · เปลี่ยนอะไร: มีไฟล์ `hermes-data\workspace\lab43.txt`
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่ต่อเน็ต · hostname และ pid ของคุณต่าง
   **สรุปผลใน 1 ประโยค:** คำสั่งรันเป็น user hermes ใน container ด้วย bash ตัวใหม่ทุกครั้ง แต่จำ cd/export ได้ เห็นและเขียน hermes-data ได้ อ่าน .env ได้ แต่ key ไม่อยู่ใน env และหมดเวลาได้ exit 124

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัด `0` = ค่าจาก config.yaml ถูกแปลงเป็นตัวแปร `TERMINAL_*` แล้ว
   - ข้อ `1` = คำสั่งรันเป็น user `hermes` บนเครื่องชื่อแปลก ๆ (คือรหัส container) ที่ `/opt/hermes`
   - ข้อ `2`-`5` = เลข pid เปลี่ยนทุกครั้ง (bash ตัวใหม่) แต่ `cd` และ `export` ยังถูกจำไปคำสั่งถัดไป
   - ข้อ `6`-`8` = เห็นและเขียน hermes-data (`/opt/data`) ได้ แต่ไม่เห็นไดรฟ์ C: ของ Windows
   - ข้อ `9`-`10` = Hermes มี key แต่ env ของคำสั่งนับได้ `0` = key ถูกซ่อน · ข้อ `11` = คำสั่งที่นานเกินถูกตัดด้วย exit 124

   ```text
   0 TERMINAL_ENV = local · TERMINAL_TIMEOUT = 180
   1 $ whoami; id -u; hostname; pwd
       exit=0 output=hermes | 10000 | 7d42e4831d14 | /opt/hermes
   2 $ echo pid=$$
       exit=0 output=pid=872
   3 $ echo pid=$$
       exit=0 output=pid=884
   4 $ cd /tmp && export LAB43=hello
       exit=0 output=
   5 $ pwd; echo LAB43=$LAB43
       exit=0 output=/tmp | LAB43=hello
   6 $ ls /opt/data | head -3; ls /mnt/c
       exit=2 output=SOUL.md | audio_cache | auth.json | ls: cannot access '/mnt/c': No such file or directory
   7 $ echo written-by-terminal > /opt/data/workspace/lab43.txt && echo saved
       exit=0 output=saved
   8 $ test -r /opt/data/.env && echo can-read-env
       exit=0 output=can-read-env
   9 key in Hermes process: True
   10 $ env | grep -c -E 'ANTHROPIC|API_KEY'
       exit=1 output=0
   11 $ sleep 5; echo done
       exit=124 output=[Command timed out after 2s]
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `0 TERMINAL_ENV = local · TERMINAL_TIMEOUT = 180` | ค่าจาก config.yaml กลายเป็นตัวแปร | ✅ ต้องเหมือน | `_ensure_terminal_env_bridged()` (`tools/terminal_tool.py:777`) |
   | 2 | `output=hermes | 10000 | 7d42e4831d14 | /opt/hermes` | user / uid / hostname / โฟลเดอร์ | 🔀 ต่างได้ | hostname = container ID (ขั้นที่ 8) · `/opt/hermes` = WORKDIR ของ image |
   | 3 | `output=pid=872` | pid ครั้งแรก | 🔀 ต่างได้ | ตัวเลขของคุณต่าง |
   | 4 | `output=pid=884` | pid ครั้งที่สอง ไม่ซ้ำ | 🔀 ต่างได้ | bash ตัวใหม่ทุกคำสั่ง (`terminal_backends/local.py:1309`) |
   | 5 | `output=/tmp | LAB43=hello` | cd และ export จากคำสั่งก่อนยังอยู่ | ✅ ต้องเหมือน | snapshot + cwd marker (`terminal_backends/environment.py:532`) |
   | 6 | `ls: cannot access '/mnt/c'` | ไม่เห็นไดรฟ์ C: | ✅ ต้องเหมือน | ไม่มีอะไร mount ไว้ (บน Docker Desktop ไดรฟ์ Windows ไม่เข้ามาใน container เอง) |
   | 7 | `output=saved` | เขียนไฟล์ลง hermes-data ได้ | ✅ ต้องเหมือน | ขั้นที่ 9 เปิดดูจาก Windows |
   | 8 | `output=can-read-env` | อ่าน .env ได้ | ✅ ต้องเหมือน | เจ้าของไฟล์คือ hermes คนเดียวกัน · นี่คือเหตุผลที่ต้องมี approval (บท 45) และ sandbox (บท 44) |
   | 9 | `9 key in Hermes process: True` | key อยู่ใน process ของ Hermes | ✅ ต้องเหมือน | โหลดจาก .env ตอนเริ่ม (บท 33) |
   | 10 | `exit=1 output=0` | env ของคำสั่งไม่มี key เลย | ✅ ต้องเหมือน | `_make_run_env()` กรองออก · `grep -c` ได้ 0 จึง exit 1 |
   | 11 | `exit=124 output=[Command timed out after 2s]` | หมดเวลา | ✅ ต้องเหมือน | 124 = รหัสมาตรฐานของการหมดเวลา |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `ModuleNotFoundError` = ลืมบรรทัด `sys.path.insert` · `the input device is not a TTY` = ลืม `-T` · ข้อ 1 ได้ `root` = ลืม `-u hermes` · ข้อ 10 ได้ตัวเลขมากกว่า 0 = อย่าพิมพ์ env ออกมาดู แปะเฉพาะตัวเลขมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab43\local.py → docker compose (CLI) → python3 ใน container (user hermes) → _ensure_terminal_env_bridged() → TERMINAL_* → terminal_tool() → LocalEnvironment (backend local) → bash -c (process ใหม่ทุกคำสั่ง) → snapshot (ไฟล์ env + cwd) → hermes-data ↔ /opt/data
   - ① **CMD (cmd.exe) → lab43\local.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab43\local.py
   - ② **lab43\local.py → docker compose (CLI)** (compose รับ stdin): lab43\local.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → _ensure_terminal_env_bridged() → TERMINAL_*** (config.yaml → TERMINAL_*): ค่าในหมวด terminal: ของ config.yaml ไม่ได้ถูกอ่านตรง ๆ ทุกครั้ง แต่ถูกคัดลอกเป็นตัวแปรแวดล้อมชื่อ TERMINAL_* ก่อน แล้วโค้ดของ terminal อ่านจากตัวแปรเหล่านี้ · *เปรียบเทียบ:* เหมือนคัดลอกใบตั้งค่าครัวไปแปะไว้หน้าห้องครัว
   - ⑤ **_ensure_terminal_env_bridged() → TERMINAL_* → terminal_tool()** (terminal_tool(command, task_id)): `tools/terminal_tool.py:1570` → `_plan_execution()` → `_acquire_env()` `:1369`
   - ⑥ **terminal_tool() → LocalEnvironment (backend local)** (สร้างครั้งแรก แล้วเก็บไว้ใช้ซ้ำ): backend local ถูกสร้างครั้งเดียวต่อ task แล้วใช้ซ้ำ ตอนสร้างมันเปิด bash แบบ login ครั้งหนึ่งเพื่อจดตัวแปรแวดล้อมทั้งหมดลงไฟล์ snapshot · *เปรียบเทียบ:* เหมือนเปิดครัวครั้งแรกแล้วเขียนโน้ตส่งเวรใบแรก
   - ⑦ **terminal_tool() → LocalEnvironment (backend local)** (ตรวจก่อนรัน): `_run_approval_guards()` `:1671` → `check_all_command_guards()` `approval/gate.py:1434` (บท 45) · สคริปต์ไม่มีคนรอตอบ จึงผ่าน
   - ⑧ **LocalEnvironment (backend local) → bash -c (process ใหม่ทุกคำสั่ง)** (bash ตัวใหม่ทุกคำสั่ง): ทุกคำสั่งได้ bash process ใหม่ เลข pid จึงไม่ซ้ำ ไม่มี shell ที่เปิดค้างไว้ · *เปรียบเทียบ:* พ่อครัวกะสั้นคนใหม่ทุกจาน
   - ⑨ **bash -c (process ใหม่ทุกคำสั่ง) → snapshot (ไฟล์ env + cwd)** (อ่าน snapshot ก่อน + เขียนใหม่หลังรัน): ก่อนรันคำสั่ง bash ตัวใหม่อ่านโน้ตส่งเวร (ตัวแปรและโฟลเดอร์ล่าสุด) หลังรันก็จดโน้ตใหม่ cd และ export จึงติดไปคำสั่งถัดไปได้ ทั้งที่เป็นคนละ process · *เปรียบเทียบ:* พ่อครัวคนใหม่อ่านโน้ตว่าคนก่อนยืนตรงไหน ตั้งเตาไว้ยังไง แล้วทำต่อ
   - ⑩ **bash -c (process ใหม่ทุกคำสั่ง) → hermes-data ↔ /opt/data** (มองเห็นแค่ของใน container + bind mount): คำว่า local แปลว่าเครื่องเดียวกับ Hermes ซึ่งคือ container เห็นไฟล์ hermes-data เพราะ bind mount และเขียนได้ด้วย แต่ไม่เห็นไดรฟ์ C: ของ Windows · *เปรียบเทียบ:* ครัวอยู่ในร้าน เข้าห้องเก็บของที่ร้านเช่าไว้ได้ แต่เข้าบ้านเจ้าของร้านไม่ได้
   - ⑪ **bash -c (process ใหม่ทุกคำสั่ง) → python3 ใน container (user hermes)** (key ถูกตัด + timeout): key อยู่ใน process ของ Hermes แต่ไม่ถูกส่งต่อเป็นตัวแปรให้คำสั่ง (กันการพิมพ์ env แล้ว key หลุด) แต่ไฟล์ .env ยังอ่านได้ เพราะคำสั่งรันเป็น user hermes คนเดียวกับเจ้าของไฟล์ · *เปรียบเทียบ:* ไม่ยื่นกุญแจให้พ่อครัว แต่ตู้กุญแจก็ไม่ได้ล็อกจากพ่อครัว
   - ⑫ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 8: เทียบ hostname กับ container ID 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า local ในที่นี้คือ container hermes-learn-hermes-1 ไม่ใช่เครื่อง Windows
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose ps --format "{{.ID}} {{.Name}}"
   ```

   **คำสั่งนี้ทำอะไร:** ถาม Docker ว่า container ของ Hermes มีรหัสอะไร เพื่อเทียบกับ hostname เมื่อกี้ (อ่านอย่างเดียว)
4. **อธิบาย:** `docker compose ps` (บท 11) · `--format "..."` = เลือก field ที่จะแสดงด้วยแม่แบบ Go: `{{.ID}}` = รหัส container แบบสั้น 12 ตัว, `{{.Name}}` = ชื่อ · ใน CMD `{{ }}` ไม่มีความหมายพิเศษ ใส่ในเครื่องหมายคำพูดคู่ได้เลย · Docker ตั้ง hostname ของ container เป็นรหัสสั้นนี้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ใน cloud มี service อื่นอีก 1 ตัว (mock) ตัดออกแล้ว · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** รหัส container ตรงกับ hostname ในขั้นที่ 7 = คำสั่งของ agent รันใน container นี้

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - คอลัมน์แรก = รหัส container สั้น ๆ คอลัมน์สอง = ชื่อ container
   - รหัสนี้ต้องตรงกับชื่อเครื่องในข้อ 1 ของ local.py = คำสั่งของ agent รันใน container นี้จริง

   ```text
   7d42e4831d14 hermes-learn-hermes-1
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `7d42e4831d14` | รหัสสั้นของ container | 🔀 ต่างได้ | ต้องเท่ากับ hostname ข้อ 1 ของขั้นที่ 7 บนเครื่องคุณ (ค่าของคุณต่างจากตัวอย่าง) |
   | 2 | `hermes-learn-hermes-1` | ชื่อ container | ✅ ต้องเหมือน | project hermes-learn service hermes (บท 20) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `unknown flag: --format` = Docker เก่ามาก (บท 07) · ไม่มีบรรทัดเลย = container ไม่ได้รัน ทำขั้นที่ 3
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอรายการ container ของ project): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ถาม Docker Engine): ตัวเลขต้นบรรทัดคือรหัส container ซึ่งตรงกับ hostname ที่คำสั่ง terminal เห็นในขั้นที่ 7 แปลว่าคำสั่งทั้งหมดรันใน container นี้ · *เปรียบเทียบ:* เช็กว่าครัวที่พ่อครัวอยู่คือร้านสาขานี้จริง

#### ขั้นที่ 9: เปิดไฟล์ที่ terminal เขียน จากฝั่ง Windows 📋

1. **ทำไปเพื่ออะไร:** เห็นกับตาว่าคำสั่งที่ agent รันใน container แก้ไฟล์บนไดรฟ์ D: ของคุณได้ (ผ่าน bind mount)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\workspace\lab43.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดอ่านไฟล์ที่คำสั่งใน container เขียนไว้ จากฝั่ง Windows
4. **อธิบาย:** `type` = พิมพ์เนื้อไฟล์ข้อความของ Windows (บท 21) · `/opt/data/workspace/lab43.txt` ใน container = `D:\hermes-learn\hermes-data\workspace\lab43.txt` บน Windows เพราะ bind mount จับคู่ 2 path นี้ (บท 13) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows (คำสั่ง Windows)
   **สรุปผลใน 1 ประโยค:** ไฟล์ที่คำสั่งใน container เขียน โผล่บนไดรฟ์ D: ทันที

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - เห็นข้อความ `written-by-terminal` = ไฟล์ที่คำสั่งใน container เขียน ถูกเปิดได้จากไดรฟ์ D: ผ่าน bind mount ทันที

   ```text
   written-by-terminal
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `written-by-terminal` | เนื้อไฟล์ที่ข้อ 7 เขียน | ✅ ต้องเหมือน | `/opt/data/workspace` ↔ `hermes-data\workspace` (bind mount) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `The system cannot find the file specified.` = ข้อ 7 ของขั้นที่ 7 ไม่สำเร็จ แปะผลขั้นที่ 7 · `The system cannot find the path specified.` = ไม่มีโฟลเดอร์ workspace ใน hermes-data แปะ `dir D:\hermes-learn\hermes-data` มา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → findstr / type / del (Windows) → hermes-data ↔ /opt/data
   - ① **CMD (cmd.exe) → findstr / type / del (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → findstr / type / del (Windows)
   - ② **findstr / type / del (Windows) → hermes-data ↔ /opt/data** (อ่านไฟล์ผ่าน bind mount): ไฟล์ที่ bash ใน container เขียน คือไฟล์เดียวกับที่ Windows เห็น นี่คือเหตุผลที่ backend local ต้องระวัง: agent แก้ hermes-data ได้ทุกไฟล์ที่ user hermes แก้ได้ · *เปรียบเทียบ:* ของที่พ่อครัววางในห้องเก็บของ เจ้าของร้านเปิดดูจากบ้านได้ทันที
   - ③ **hermes-data ↔ /opt/data → CMD (cmd.exe)** (เนื้อไฟล์ขึ้นจอ): hermes-data ↔ /opt/data → CMD (cmd.exe)

#### ขั้นที่ 10: ลบไฟล์ทดลอง

1. **ทำไปเพื่ออะไร:** เก็บกวาด hermes-data ให้เหมือนก่อนเริ่มบท
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   del D:\hermes-learn\hermes-data\workspace\lab43.txt
   ```

   **คำสั่งนี้ทำอะไร:** ลบไฟล์ทดลองที่เขียนไว้ใน hermes-data ทิ้ง
4. **อธิบาย:** `del` = ลบไฟล์ของ Windows · ลบไฟล์เดียวที่สคริปต์สร้าง · เปลี่ยนอะไร: `lab43.txt` หาย
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าลบได้ · ยังไม่ได้ทดสอบบน Windows (คำสั่ง Windows)
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `Could Not Find ...` = ไม่มีไฟล์อยู่แล้ว ข้ามได้ · `Access is denied.` = ไฟล์ถูกเปิดค้างในโปรแกรมอื่น ปิดแล้วลองใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → del (Windows) → hermes-data ↔ /opt/data
   - ① **CMD (cmd.exe) → del (Windows)** (สั่งลบไฟล์): CMD (cmd.exe) → del (Windows)
   - ② **del (Windows) → hermes-data ↔ /opt/data** (ลบผ่าน bind mount): del (Windows) → hermes-data ↔ /opt/data

#### ขั้นที่ 11: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```

   **คำสั่งนี้ทำอะไร:** ย้ายหน้าต่าง CMD กลับไปที่ repo บทเรียน เพื่อทำขั้น GitHub ท้ายบท
4. **อธิบาย:** เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-anatomy>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ clone (บท 08)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน** · **ลำดับ merge:** PR ของบท 42 → PR นี้ (บท 43) เพราะต่อ branch กัน

#### ขั้นที่ 12: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 43 ที่ยังอยู่ใน PR #91
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 91
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `claude/project-thread-5iwb49-43` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 43 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-5iwb49-43'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 13: เปิดเว็บบทเรียนดูบท 43

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/43-terminal-local.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 14: ดึง commit ที่แก้ตามผลจริงของคุณ

1. **ทำไปเพื่ออะไร:** หลัง Claude อัปเดต PR ตามผลที่คุณแปะ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึงการแก้ล่าสุดของ PR จาก GitHub ลงเครื่อง
4. **อธิบาย:** บน branch ของ PR `git pull` ดึง commit ใหม่ของ branch นั้น · เปลี่ยนอะไร: ไฟล์ในเครื่อง · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) ถ้ายังไม่มีอะไรใหม่ขึ้น `Already up to date.`
   ```text
   Updating ...
   Fast-forward
   ```
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 91` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 15: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 91
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 16: merge บท 43

1. **ทำไปเพื่ออะไร:** รวมบท 43 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 91 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 43 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 43 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#91 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 17: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 43 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 18: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 43 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 43 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #91 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 19: ให้ submodule ตรงหมุด

1. **ทำไปเพื่ออะไร:** hermes-agent ตรงกับ commit ที่ปักหมุดของ main
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git submodule update --init
   ```

   **คำสั่งนี้ทำอะไร:** ทำให้โค้ด hermes-agent ในเครื่องตรงกับ commit ที่ปักหมุดไว้
4. **อธิบาย:** หมุดไม่เปลี่ยนในบทนี้ จึงไม่มี output · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** `fatal: ...` = แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): upstream/hermes-agent อยู่ที่ a6d60eda

#### ขั้นที่ 20: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #91 ...`
6. **ถ้า error:** ไม่เห็น #91 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 21: ติด tag lesson-43

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-43 --target main --title "Lesson 43" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-43 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-43` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-43
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-43 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-43 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 22: build เว็บและ /v/43/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/43/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/43/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/43/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #89
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 23: ปิดเว็บบทเรียน

1. **ทำไปเพื่ออะไร:** ปิด container ของเว็บเมื่อดูเสร็จ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose down
   ```

   **คำสั่งนี้ทำอะไร:** ปิดเว็บบทเรียนที่เปิดไว้ใน Docker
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

**(1) แยกที่คิดกับที่ลงมือ:** backend local ให้ agent ลงมือในบ้านเดียวกับตัวเอง (เห็น .env, แก้ข้อมูลของตัวเองได้) ระบบหลาย agent หรือ software factory ควรให้แต่ละ agent ลงมือใน sandbox แยก (บท 44) · **(2) state ของ shell ต่อ task:** Hermes เก็บ cwd/env แยกต่อ task_id ห้องที่หลาย agent ทำงานพร้อมกันจึงต้องให้แต่ละงานมี task_id ของตัวเอง ไม่งั้น cd ของคนหนึ่งจะไปโผล่ในงานของอีกคน · **(3) mount เท่าที่จำเป็น:** สิ่งที่คำสั่งเห็นได้ = สิ่งที่ mount ให้ container · **(4) timeout ทุกคำสั่ง:** งานอัตโนมัติต้องมีเพดานเวลาเสมอ (exit 124)

## 9. Quiz

`backend: "local"` ในบทเรียนนี้ คำสั่งของ agent รันที่ไหน
   - บน Windows ใน CMD
   - ใน WSL2 นอก container
   - **ใน container hermes-learn-hermes-1 เดียวกับ Hermes**
   - ใน container แยกที่ Hermes สร้างใหม่
   (hostname ขั้นที่ 7 = container ID ขั้นที่ 8 · container แยก = backend docker (บท 44))
ทำไม `echo pid=$$` 2 ครั้งได้เลขต่างกัน
   - Hermes restart
   - **ทุกคำสั่งได้ bash process ใหม่**
   - Claude แก้ตัวเลข
   - timeout
   (`terminal_backends/local.py:1309`)
ทำไม `cd /tmp` คำสั่งหนึ่ง แล้ว `pwd` คำสั่งถัดไปได้ `/tmp` ทั้งที่เป็นคนละ bash
   - bash ตัวเดิม
   - Docker จำให้
   - บังเอิญ
   - **snapshot + cwd marker ที่ `_wrap_command()` ส่งต่อให้ bash ตัวถัดไป**
   (`terminal_backends/environment.py:532`, `:703`)
ข้อไหนถูกเรื่องการเข้าถึงของ backend local
   - **แก้ไฟล์ใน hermes-data และอ่าน .env ได้ แต่ key ไม่อยู่ใน env ของคำสั่ง**
   - อ่านไดรฟ์ C: ได้
   - แตะไฟล์ใน hermes-data ไม่ได้
   - เห็น ANTHROPIC_API_KEY ด้วยคำสั่ง env
   (ขั้นที่ 7 ข้อ 6-10 และขั้นที่ 9)
คำสั่ง `sleep 5` ที่ให้ timeout 2 วินาที ได้ผลอะไร
   - รอจนเสร็จ
   - Hermes ล้ม
   - **exit 124 และข้อความ Command timed out**
   - Claude ถูกเรียก
   (ข้อ 11 ของขั้นที่ 7)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #91
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #91, tag `lesson-43`, `/v/43/` เปิดได้, ปิด issue #89

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋) โดยเฉพาะ `findstr` 4 คำ, `docker compose ps --format` และ `type`/`del` ใน hermes-data\workspace
- path ของไฟล์ snapshot ใน container ยังไม่ยืนยัน (บทนี้ยืนยันเฉพาะพฤติกรรม cd/export ข้ามคำสั่ง)
- การถาม approval ตอนแชตจริงกับคำสั่งอันตราย เรียนบท 45 · backend docker และ docker socket เรียนบท 44

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| terminal backend (ที่รันคำสั่งของ terminal tool) | ตัวที่ลงมือรันคำสั่งที่ Claude ขอผ่าน tool `terminal` เลือกด้วย `terminal.backend` ใน config.yaml: `local` (เครื่องเดียวกับ Hermes), `docker` (container แยก), `ssh`, `modal` ฯลฯ ค่าตั้งต้นคือ `local` | เหมือนเลือกว่าจะทำอาหารในครัวของร้านเอง หรือส่งไปครัวกลางที่แยกออกไป |
| backend `local` (ในบทเรียนนี้ = ใน container) | รันคำสั่งเป็น process ลูกของ Hermes ในเครื่องเดียวกัน เพราะ Hermes อยู่ใน Docker คำสั่งจึงรันใน container hermes-learn-hermes-1 เป็น user hermes เห็น hermes-data ผ่าน bind mount แต่ไม่เห็นไดรฟ์ C: | เหมือนครัวที่อยู่ในร้านเดียวกับพนักงาน ใช้ห้องเก็บของเดียวกัน |
| snapshot ของ shell (จำ cd/export ข้ามคำสั่ง) | backend local เปิด bash ตัวใหม่ทุกคำสั่ง แต่ก่อนรันจะอ่านไฟล์ snapshot (ตัวแปรที่ export และโฟลเดอร์ล่าสุด) และหลังรันจะเขียนใหม่ คำสั่ง `cd` หรือ `export` จึงมีผลกับคำสั่งถัดไป | เหมือนโน้ตส่งเวรที่พ่อครัวคนใหม่อ่านก่อนเริ่มงาน |
| `TERMINAL_*` (ค่าตั้งของ terminal ในรูปตัวแปร) | ค่าในหมวด `terminal:` ของ config.yaml ถูกคัดเป็นตัวแปรแวดล้อม เช่น `TERMINAL_ENV=local`, `TERMINAL_TIMEOUT=180` ก่อนที่โค้ดของ terminal จะอ่าน | เหมือนคัดใบตั้งค่าไปแปะไว้หน้าห้องครัว |
| การกรอง key ออกจาก env ของคำสั่ง | ก่อนเปิด bash Hermes ลบตัวแปรที่เป็นความลับ (เช่น `ANTHROPIC_API_KEY`) ออกจาก env ของคำสั่ง คำสั่ง `env` จึงไม่เห็น key แต่ไฟล์ `.env` ยังอ่านได้เพราะเป็นเจ้าของไฟล์คนเดียวกัน | ไม่ยื่นกุญแจให้พ่อครัว แต่ตู้กุญแจก็ไม่ได้ล็อก |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [bind mount](13-volume-bind.md) (บท 13) · [tool call (tool_use / tool_result)](24-read-logs.md) (บท 24) · [tool round (run_tool_round() รอบของ tool)](42-tool-calls.md) (บท 42) · [environment variable](01-open-cmd.md) (บท 01) · [shell](01-open-cmd.md) (บท 01) · [environment: / env_file:](12-compose-env.md) (บท 12)
<!-- glossary:end -->
