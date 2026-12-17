# บท 44: Docker เป็น terminal backend และความเสี่ยงของ docker socket

- Phase 4: Tools และ security · anatomy: `terminal-backend`, `security` · shell: [CMD] (บางคำสั่งรันใน container ผ่าน `docker compose exec`)
- issue #92 · PR #94 · หน้าเว็บ `site/lessons/44-docker-backend.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-17) กับ image v0.23.6 · **บทนี้ไม่เรียก Claude** · โหลด image sandbox ราว 1.2 GB
> **ไฟล์ที่สร้างเอง:** `hermes-docker\compose.sandbox.yaml`, `hermes-docker\lab44\sandbox.py` · **ไม่แก้ config.yaml และ compose.yaml** · socket เปิดขั้นที่ 5 ถอดขั้นที่ 13
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** backend `docker` ไม่รันคำสั่งของ agent ใน container Hermes แต่**สั่ง Docker Engine สร้าง container sandbox อีกตัวไว้ข้าง ๆ** แล้ว `docker exec` เข้าไปรันทีละคำสั่ง · sandbox **ไม่เห็น hermes-data ไม่มี key ถูกตัดสิทธิ์** (cap-drop ALL, no-new-privileges, pids/memory/cpu) และ**ถูกลบเมื่อจบ** · ด่าน approval ถูกข้ามเพราะถือว่ากล่องคือกำแพง · ราคาที่จ่าย: Hermes ที่อยู่ใน Docker ต้อง**ถือ docker socket** ซึ่งสั่ง Docker ได้ทุกอย่าง = **root ของเครื่องที่รัน Docker** · และ path ใน `-v` ถูกอ่านบนเครื่องของ Engine (skill 0 ตัว)

เส้นทางย่อ: tool call → terminal_tool (docker) → ข้ามด่าน → DockerEnvironment → docker.sock → Docker Engine → sandbox ข้าง ๆ → docker exec → ลบเมื่อจบ

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** แทนที่จะทำในครัวของร้าน (บท 43) ผู้จัดการโทรหาช่างของอาคารให้**กางเต็นท์ครัวชั่วคราวข้างร้าน** พ่อครัวในเต็นท์ไม่มีกุญแจห้องเก็บของ ทำเสร็จช่างก็รื้อเต็นท์ · แต่การโทรหาช่างได้ ร้านต้องถือ**รีโมตของช่างทั้งอาคาร** ซึ่งเปิดห้องเครื่องของอาคารได้ด้วย

1. **สถานี 1 · tool call เข้ามา:** agent loop (บท 42) หรือ sandbox.py เรียก handle_function_call("terminal", ...) ทางเดียวกับบท 43 · *ร้านอาหาร:* ใบสั่งงานเข้าร้าน
2. **สถานี 2 · terminal_tool เห็น docker:** TERMINAL_ENV=docker → _get_env_config() อ่านค่า docker ทั้งชุด · ด่าน approval ถูกข้าม (_should_skip_container_guards) ยกเว้นกฎ approvals.deny · *ร้านอาหาร:* หัวหน้าครัวเห็นว่าจานนี้ไปทำในเต็นท์ จึงไม่ต้องตรวจละเอียด
3. **สถานี 3 · DockerEnvironment ของ task:** _build_docker_env() → DockerEnvironment เช็ก docker version แล้วเตรียม flag ความปลอดภัย, mount และป้าย · *ร้านอาหาร:* ผู้จัดการเตรียมใบสั่งกางเต็นท์
4. **สถานี 4 · ส่งคำสั่งผ่าน docker.sock:** docker run -d --init --name hermes-xxxxxxxx ... sleep infinity ส่งเป็น API ผ่าน socket · ใครถือ socket สั่งแบบนี้ได้หมด · *ร้านอาหาร:* โทรหาช่างทางรีโมตของอาคาร
5. **สถานี 5 · Engine สร้าง container ข้าง ๆ:** Engine ตัวเดียวกับที่รัน Hermes สร้าง sandbox ไว้ข้างกัน (ไม่ใช่ซ้อนข้างใน) · path ใน -v ถูกแปลบนเครื่องของ Engine · *ร้านอาหาร:* ช่างกางเต็นท์ข้างร้าน ในลานของอาคาร
6. **สถานี 6 · ในกล่อง sandbox:** root ของ sandbox ที่เหลือสิทธิ์พิเศษ 5 ตัว · ไม่เห็น /opt/data · env ไม่มี key · ไม่มี socket · skill ที่ mount มา 0 ตัว · *ร้านอาหาร:* หัวหน้าเต็นท์ แต่ไม่มีกุญแจห้องเก็บของ
7. **สถานี 7 · docker exec ทุกคำสั่ง:** _run_bash() = docker exec -w / <id> bash ... · snapshot จำ cd/export แบบบท 43 · ผลกลับเป็น tool result · *ร้านอาหาร:* ส่งใบสั่งเข้าเต็นท์ทีละใบ
8. **สถานี 8 · ลบเมื่อจบ:** สคริปต์จบ → _atexit_cleanup() → cleanup() stop + rm · ไฟล์ใน /workspace (tmpfs) หายไปด้วย · ป้าย hermes-agent=1 ใช้ตามเก็บตัวที่ค้าง · *ร้านอาหาร:* รื้อเต็นท์ทันทีที่ทำเสร็จ

### สถานีทีละสถานี

1. **tool call terminal**
   - โปรแกรมทำอะไร: ทางเดียวกับบท 42-43: `handle_function_call()` → registry → `terminal_tool()`
   - 🍜 ในร้านอาหาร: ใบสั่งงานเข้าร้าน
   - เห็นได้ที่: Hands-on ขั้นที่ 11 · โค้ด: `tools/terminal_tool.py:1570`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"command": "ls /opt/data"}
   ```
2. **terminal_tool (docker) + ข้ามด่าน**
   - โปรแกรมทำอะไร: `_get_env_config()` อ่าน `TERMINAL_ENV=docker` · ด่าน approval ถูกข้ามสำหรับ docker ที่ไม่ mount path ของ host
   - 🍜 ในร้านอาหาร: หัวหน้าครัวส่งจานไปเต็นท์โดยไม่ตรวจละเอียด
   - เห็นได้ที่: ขั้นที่ 11 ข้อ 0 · บท 45 · โค้ด: `approval/gate.py:1303`
   - ของที่ถืออยู่ในมือ:

   ```text
   env_type=docker → approved
   ```
3. **DockerEnvironment**
   - โปรแกรมทำอะไร: สร้างครั้งแรกต่อ task · เช็ก `docker version` · เตรียม flag ความปลอดภัย mount และป้าย `hermes-agent=1`
   - 🍜 ในร้านอาหาร: ผู้จัดการเตรียมใบสั่งกางเต็นท์
   - เห็นได้ที่: ขั้นที่ 11 · โค้ด: `terminal_backends/docker.py:640`
   - ของที่ถืออยู่ในมือ:

   ```text
   image=nousresearch/hermes-sandbox:desktop
   ```
4. **docker.sock**
   - โปรแกรมทำอะไร: ช่อง API ของ Docker Engine · Hermes ใน Docker ต้องได้ socket จากแผ่นใส · Engine ไม่ถามว่าใครสั่ง
   - 🍜 ในร้านอาหาร: รีโมตของช่างทั้งอาคาร
   - เห็นได้ที่: ขั้นที่ 5-8 · โค้ด: `approval/detection/patterns.py:707`
   - ของที่ถืออยู่ในมือ:

   ```text
   srw-rw---- 1 0 0 ... /var/run/docker.sock
   ```
5. **Docker Engine สร้างข้าง ๆ**
   - โปรแกรมทำอะไร: `docker run -d ... sleep infinity` ได้ container `hermes-xxxxxxxx` ข้าง container Hermes · `-v` ถูกแปลบนเครื่องของ Engine
   - 🍜 ในร้านอาหาร: ช่างกางเต็นท์ในลานของอาคาร
   - เห็นได้ที่: ขั้นที่ 11 ข้อ 8 · โค้ด: `terminal_backends/docker.py:1018`
   - ของที่ถืออยู่ในมือ:

   ```text
   hermes-5b370d22 | lab44
   ```
6. **ในกล่อง sandbox**
   - โปรแกรมทำอะไร: cap-drop ALL + คืน 5 ตัว · no-new-privileges · pids 2048 · memory 5120 MB · cpu 1 · ไม่เห็น hermes-data · ไม่มี key/socket
   - 🍜 ในร้านอาหาร: หัวหน้าเต็นท์ที่ไม่มีกุญแจห้องเก็บของ
   - เห็นได้ที่: ขั้นที่ 11 ข้อ 1-7, 9 · โค้ด: `terminal_backends/docker.py:324`
   - ของที่ถืออยู่ในมือ:

   ```text
   CapDrop=[ALL]
   PidsLimit=2048
   ls: cannot access '/opt/data'
   ```
7. **docker exec ทุกคำสั่ง**
   - โปรแกรมทำอะไร: `_run_bash()` เรียก `docker exec` เข้า sandbox แล้วรัน bash · snapshot แบบบท 43
   - 🍜 ในร้านอาหาร: ส่งใบสั่งเข้าเต็นท์ทีละใบ
   - เห็นได้ที่: ขั้นที่ 11 ข้อ 5 · โค้ด: `terminal_backends/docker.py:1096`
   - ของที่ถืออยู่ในมือ:

   ```text
   exit=0 output=lab44.txt
   ```
8. **ลบเมื่อจบ**
   - โปรแกรมทำอะไร: จบ process → `cleanup()` stop + rm · tmpfs หาย · ป้ายช่วยตามเก็บตัวค้าง
   - 🍜 ในร้านอาหาร: รื้อเต็นท์เมื่อเสร็จงาน
   - เห็นได้ที่: ขั้นที่ 12 · โค้ด: `terminal_backends/docker.py:1283`
   - ของที่ถืออยู่ในมือ:

   ```text
   (ไม่มี container ป้าย hermes-agent=1)
   ```

## 1. เป้าหมาย: บทนี้จะได้เรียนรู้อะไร

**เรื่องที่จะเข้าใจ**

- คำว่า "Docker" ใน Hermes มี 2 ความหมาย: (ก) Hermes รันอยู่ใน Docker ซึ่งเรียนมาแล้ว กับ (ข) Hermes ใช้ Docker เป็นที่รันคำสั่งของ tool ซึ่งเป็นเรื่องของบทนี้
- docker socket (`/var/run/docker.sock`) คือรีโมตของ Docker Engine และทำไมการ mount มันเข้า container จึงเท่ากับยกสิทธิ์ root ของเครื่อง Docker ให้
- ทางเดินในโค้ดตั้งแต่ `TERMINAL_ENV=docker` ไปจนถึง `docker run` และ `docker exec` ว่าผ่านฟังก์ชันไหนบ้าง
- sandbox (กล่องทรายแยกรันคำสั่ง) ที่ Hermes สร้างถูกจำกัดอะไรไว้บ้าง เช่น capability, จำนวน process, memory และ CPU
- sandbox เป็น container พี่น้อง (sibling) ไม่ใช่ container ซ้อนใน container จึงทำให้ path ใน `-v` หลงทางและเห็น skill 0 ตัว

**สิ่งที่จะลงมือทำเป็น**

- เปิดและปิดการส่ง docker socket ให้ Hermes ด้วยไฟล์แผ่นใส `compose.sandbox.yaml` โดยไม่แตะ compose.yaml หลัก
- ทดลองให้เห็นกับตาว่าคนที่ถือ socket ดู container ทุกตัวและอ่านไฟล์ของเครื่อง Docker ได้
- เขียนสคริปต์สั่ง terminal tool ให้รันใน sandbox แล้วส่องดูข้างในด้วย `docker ps` และ `docker inspect`
- ถอดแผ่นใสออกแล้วยืนยันว่าไม่มี socket เหลืออยู่ใน container Hermes

**ผลที่คาดว่าจะได้รับ: ทดลองแล้วจะเห็นอะไร และเอาไปใช้จริงยังไง**

| จากการทดลองในบทนี้ จะเห็นว่า | เอาไปใช้จริงยังไง |
|---|---|
| ขั้น 8: container ที่ถือ socket สั่งเปิด container ใหม่ที่ mount `/` ของเครื่อง Docker ได้ แล้วพิมพ์ `0` (root) กับบรรทัดแรกของ `/etc/os-release` ของเครื่องนั้น | ก่อนให้โปรแกรมหรือ agent ตัวไหนถือ docker socket ให้ถือว่ายกสิทธิ์ root ของเครื่อง Docker ให้เลย ให้เฉพาะตัวที่ไว้ใจ และเปิดเท่าที่จำเป็น |
| ขั้น 11: sandbox รันเป็น root แต่ `CapDrop=[ALL]` เหลือ capability 5 ตัว, `no-new-privileges`, process ไม่เกิน 2048, memory 5 GB, CPU 1 ตัว | เวลาให้ AI รันโค้ดที่ไม่แน่ใจ ให้รันในกล่องที่จำกัดสิทธิ์และทรัพยากรแบบนี้ และรู้ว่าปรับค่าได้จากไหน (`terminal.docker_*` ใน config) |
| ขั้น 11: ใน sandbox นับ API key ได้ `0` และไม่มี `/opt/data` | ออกแบบให้ key และข้อมูลส่วนตัวอยู่ฝั่งตัวควบคุม (Hermes) เท่านั้น ที่ที่รันคำสั่งไม่ต้องเห็น key เลย |
| ขั้น 11: skill ใน sandbox เป็น `0` ตัว เพราะ path ใน `-v` ถูกแปลที่ฝั่งเครื่อง Docker ไม่ใช่ใน container Hermes | ถ้าวันหนึ่งออกแบบระบบที่ container สั่งสร้าง container พี่น้อง ต้องส่ง path ของเครื่อง Docker ไม่ใช่ path ใน container ตัวเอง |
| 🔀 ขั้น 15 เทียบขั้น 7: คำสั่ง `docker ps` เดียวกันทุกตัวอักษร พอไม่มี socket ได้ `Cannot connect to the Docker daemon` | อำนาจคุม Docker อยู่ที่ไฟล์ socket ไฟล์เดียว เวลาตรวจระบบไหนว่าเสี่ยงไหม ให้หาว่ามี `docker.sock` ถูก mount อยู่หรือเปล่า ไม่ใช่ดูแค่ว่ามีโปรแกรม docker |
| 🔀 ขั้น 16 เทียบขั้น 11: container ธรรมดาจาก image เดียวกันได้ `CapEff a80425fb` (14 สิทธิ์) และ `NoNewPrivs 0` | ความปลอดภัยมาจาก flag ตอนเปิด container ไม่ได้มากับ image ถ้าเอา image ไปรันเองหรือออกแบบ sandbox เอง ต้องใส่ `--cap-drop ALL`, `no-new-privileges` และเพดานทรัพยากรเอง |
| ขั้น 12-14: ป้าย `hermes-agent=1` ทำให้หา container ที่ agent สร้างเจอ และหลังถอดแผ่นใส `docker.sock` หายไปจาก container Hermes | ใช้ label ติดตามและเก็บกวาดของที่ agent สร้าง และใช้แผ่นใส compose เปิดของเสี่ยงเฉพาะตอนทดลองแล้วปิดคืนได้ในคำสั่งเดียว |

**🔀 การทดลองแบบเทียบ 2 ทางในบทนี้** (ทายก่อนรัน แล้วเทียบกับแบบหลัก): ขั้น 15 เทียบขั้น 7: สั่ง docker ps จาก Hermes อีกครั้งหลังถอดแผ่นใส · ขั้น 16 เทียบขั้น 11: container ธรรมดาจาก image เดียวกัน ถูกจำกัดแค่ไหน

## 1.1 ความรู้ที่ต้องมีก่อน

บท 10 (image, pull) · บท 13 (bind mount) · บท 15 (exec, inspect) · บท 32 (แผ่นใส compose) · บท 43 (terminal backend local, <code>handle_function_call()</code>)


## 2. เข้าใจก่อนลงมือ
### 2.1 "Docker" 2 ความหมาย (บทนี้คือ ข)

|  | (ก) Hermes รันใน Docker (บท 20-43) | (ข) Hermes ใช้ Docker เป็น terminal backend (บทนี้) |
|---|---|---|
| คำสั่งของ agent รันที่ไหน | ใน container Hermes (`backend: local`) | ใน **container sandbox อีกตัว** ที่ Hermes สั่งสร้าง |
| ตั้งที่ไหน | `compose.yaml` ของคุณ | `terminal.backend: docker` ใน config.yaml (บทนี้ทับด้วยตัวแปรในสคริปต์แทน) |
| Hermes ต้องมีอะไร | ไม่ต้องมีอะไรเพิ่ม | โปรแกรม `docker` (image มีแล้ว `Dockerfile:81`) + **ช่องคุยกับ Docker Engine** = docker socket |
| เห็น hermes-data / .env | เห็นและแก้ได้ (บท 43) | ไม่เห็น (ขั้นที่ 11 ข้อ 2) |
| ด่าน approval (บท 45) | ทำงาน | **ข้าม** (ถือว่ากล่องคือกำแพง) ยกเว้น `approvals.deny` |
`hermes doctor` ก็บอกตรง ๆ ว่าใน container ของเขาไม่ได้ตั้ง docker-in-docker ไว้ จึงตั้งใจให้ใช้ local ยกเว้นตั้ง `TERMINAL_ENV=docker` พร้อม mount docker.sock (`hermes_cli/doctor_tools.py:319-320`)

### 2.2 docker socket คืออะไร และทำไมอันตราย

- **docker socket** (`/var/run/docker.sock`) = ไฟล์พิเศษที่โปรแกรม `docker` ใช้ส่งคำสั่ง (API) ให้ Docker Engine · ตอนคุณพิมพ์ `docker ps` ใน CMD ก็ส่งผ่านช่องแบบนี้
- Docker Engine **ไม่ถามว่าใครสั่ง** ใครเขียนเข้า socket ได้ = สั่งได้ทุกอย่าง: ดู/หยุด/ลบ container ทุกตัว (ขั้นที่ 7) และสร้าง container ที่เป็น root พร้อม mount ไฟล์ทั้งเครื่อง (ขั้นที่ 8) จึง**เท่ากับเป็น root ของเครื่องที่รัน Docker**
- บน Docker Desktop เครื่องนั้นคือ Linux ใน WSL2 ไม่ใช่ Windows ตรง ๆ แต่ Docker Desktop ก็แชร์ไดรฟ์ Windows ให้ Engine mount ได้ (แบบที่บท 13 mount D:) ผู้ถือ socket จึงไปถึงไฟล์บน Windows ได้ด้วย (ยังไม่ยืนยันว่าไดรฟ์ไหนเปิดให้บ้างบนเครื่องคุณ)
- ใน Hermes: ด่าน approval มีกฎถามก่อนสำหรับ `docker stop/kill/rm` และ `docker -H` โดยเขียนเหตุผลไว้ว่า "docker.sock mounts let the agent stop/kill containers" (`approval/detection/patterns.py:707`) และ tool เขียนไฟล์ห้ามเขียน `/var/run/docker.sock` (`tools/file_tools_write_guards.py:39`)


| ทางเลือก | ได้อะไร | เสียอะไร |
|---|---|---|
| `backend: local` (บท 43, ค่าตั้งต้น) | ไม่ต้องยื่น socket | คำสั่งของ agent แก้ hermes-data และอ่าน .env ได้ · ต้องพึ่งด่าน approval |
| `backend: docker` + socket (บทนี้) | คำสั่งของ agent อยู่ในกล่องแยก ไม่เห็นข้อมูลของ Hermes | **ตัว Hermes** (และใครก็ตามที่ยึด Hermes ได้) ถือสิทธิ์ root ของเครื่อง Docker · ด่าน approval ถูกข้าม |
| รัน Hermes บนเครื่องตรง ๆ + `backend: docker` | ไม่ต้องยื่น socket เข้า container | ผิดหลักของโปรเจกต์นี้ (ทุกอย่างรันบน Docker) · user ที่รัน Hermes ต้องอยู่กลุ่ม docker ซึ่งก็คือสิทธิ์ระดับ root อยู่ดี |

### 2.3 backend docker ทำงานยังไง

- `TERMINAL_ENV=docker` → `_get_env_config()` อ่านค่า docker ทั้งชุด (`tools/terminal_tool.py:889`) → ตาราง `_ENV_BUILDERS` เลือก `_build_docker_env()` (`terminal_backends/backends.py:281`, `:141`)
- `DockerEnvironment.__init__` (`terminal_backends/docker.py:652`) เช็ก `docker version` ก่อน (`_ensure_docker_available()` `:498`) แล้ว `docker run -d ... sleep infinity` (`_run_command()` `:1018`) ได้ container ชื่อ `hermes-` + 8 ตัวอักษร (`_docker_run()` `:1035`)
- ทุกคำสั่ง = `docker exec` เข้า sandbox แล้วรัน bash (`_run_bash()` `:1096`) · snapshot จำ cd/export แบบบท 43
- ค่าความปลอดภัยทุก sandbox: `--cap-drop ALL` แล้วคืนแค่ DAC_OVERRIDE/CHOWN/FOWNER (`_BASE_SECURITY_ARGS` `:324`) + SETUID/SETGID เมื่อเริ่มเป็น root (`_PRIVDROP_CAP_ARGS` `:386`) · `no-new-privileges` (`:396`) · `--pids-limit 2048` (`_DEFAULT_PIDS_LIMIT` `:339`) · memory 5120 MB, cpu 1 (`hermes_cli/config_defaults.py:349-350`)
- key ไม่ถูกส่งเข้า sandbox เว้นแต่ใส่ชื่อใน `docker_forward_env` เอง (`config_defaults.py:339`)


### 2.4 กับดัก path: `-v` ถูกอ่านบนเครื่องของ Engine
Hermes สั่ง mount skill และ cache แบบอ่านอย่างเดียว เช่น `-v /opt/data/skills:/root/.hermes/skills:ro` (`_readonly_skill_mount_args()` `terminal_backends/docker.py:548`) โดยใช้ path ที่ **Hermes เห็น** แต่ Docker Engine แปล path ฝั่งซ้ายเป็น path บน**เครื่องของ Engine** (บน Docker Desktop = Linux ใน WSL2) ซึ่งไม่มี `/opt/data` ของคุณ Engine จึงสร้างโฟลเดอร์ว่างให้ sandbox เห็น skill **0 ตัว** (ขั้นที่ 11 ข้อ 6) · นี่คือข้อต่างของ "container ข้าง ๆ" (sibling) กับ "container ซ้อนใน container" · ถ้าจะ mount ของจริงต้องใส่ path ที่ Engine รู้จัก (ยังไม่ยืนยันวิธีที่ docs แนะนำสำหรับ Hermes ใน Docker)

### 2.5 docs กับโค้ด

- docs `website/docs/user-guide/security.md:617-628` แสดง `_BASE_SECURITY_ARGS` ว่ามี `--pids-limit 256` แต่โค้ดย้าย pids ไปไว้ใน resource args และตั้ง `2048` (`terminal_backends/docker.py:339`) ผลจริงขั้นที่ 11 ได้ `PidsLimit=2048` · ยึดโค้ด
- docs `security.md:252` บอกว่า backend docker ข้ามด่านคำสั่งอันตรายทั้งหมด แต่โค้ดยังบังคับ `approvals.deny` และไม่ข้ามถ้า mount path ของ host (`approval/gate.py:1303-1307`, `tools/terminal_tool.py:155`) · ยึดโค้ด (บท 45)
- image ของ sandbox ใช้ tag `desktop` ที่เลื่อนได้ และไม่ได้ผูกกับ commit ที่ปักหมุด บทนี้ล็อก digest ที่ใช้ทดสอบ (2026-12-17) ไว้แทน



## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/44-docker-backend.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b29`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **agent loop (บท 42) → terminal_tool() (env_type = docker)** (tool call: terminal): บท 42 → `terminal_tool()` `tools/terminal_tool.py:1570`
   - ▶ ข้อมูลเข้า:
      ```text
      tool call
      ```
   - ◀ ข้อมูลออก:
      ```text
      terminal_tool()
      ```
2. **terminal_tool() (env_type = docker) → ด่าน approval (บท 45)** (backend docker → ข้ามด่าน): เพราะคำสั่งรันในกล่องแยก Hermes จึงไม่ถามคุณก่อนรันคำสั่งอันตราย ถือว่ากล่องคือกำแพง · *เปรียบเทียบ:* งานในเต็นท์ทำได้เลย ไม่ต้องขออนุญาตหัวหน้าร้าน
   - ▶ ข้อมูลเข้า:
      ```text
      env_type
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำตัดสิน
      ```
3. **terminal_tool() (env_type = docker) → DockerEnvironment (backend docker)** (หา/สร้าง backend ของ task): `_build_docker_env()` `terminal_backends/backends.py:141` → `DockerEnvironment` `terminal_backends/docker.py:640`
   - ▶ ข้อมูลเข้า:
      ```text
      task_id
      ```
   - ◀ ข้อมูลออก:
      ```text
      backend
      ```
4. **DockerEnvironment (backend docker) → /var/run/docker.sock (ใน container Hermes)** (docker run -d ผ่าน socket): Hermes ต้องมี socket จึงสร้าง sandbox ได้ ถ้า Hermes อยู่ใน Docker เอง ต้องยื่น socket เข้าไป ซึ่งให้อำนาจเท่า root ของเครื่อง Docker · *เปรียบเทียบ:* ผู้จัดการต้องถือรีโมตของช่างถึงจะกางเต็นท์ได้
   - ▶ ข้อมูลเข้า:
      ```text
      argv
      ```
   - ◀ ข้อมูลออก:
      ```text
      API
      ```
5. **/var/run/docker.sock (ใน container Hermes) → Docker Engine (WSL2)** (Engine สร้าง container ข้าง ๆ): sibling container ไม่ใช่ container ซ้อนใน container
   - ▶ ข้อมูลเข้า:
      ```text
      API
      ```
   - ◀ ข้อมูลออก:
      ```text
      container
      ```
6. **Docker Engine (WSL2) → container sandbox hermes-xxxxxxxx** (docker exec bash ทุกคำสั่ง): `_run_bash()` `:1096`
   - ▶ ข้อมูลเข้า:
      ```text
      คำสั่ง
      ```
   - ◀ ข้อมูลออก:
      ```text
      process
      ```
7. **container sandbox hermes-xxxxxxxx → ไฟล์ของเครื่องที่ Docker Engine อยู่ (/)** (path ใน -v อ่านบนเครื่องของ Engine): `_readonly_skill_mount_args()` `:548` ส่ง `/opt/data/skills` ซึ่งไม่มีบนเครื่อง Engine
   - ▶ ข้อมูลเข้า:
      ```text
      -v
      ```
   - ◀ ข้อมูลออก:
      ```text
      ไฟล์
      ```
8. **container sandbox hermes-xxxxxxxx → agent loop (บท 42)** (ผลกลับเป็น tool result): บท 42 · จบ process → `cleanup()` `:1283` ลบ sandbox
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
| `terminal.backend` / `TERMINAL_ENV` | string | `docker` = รันคำสั่งใน sandbox · บทนี้ตั้งเป็นตัวแปรในสคริปต์ config.yaml ยังเป็น `local` | config.yaml / สคริปต์ | `_get_env_config()` | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| `terminal.docker_image` | string | image ของ sandbox · ค่าตั้งต้น `nousresearch/hermes-sandbox:desktop` | `config_defaults.py:14` | `DockerEnvironment` | - | - |
| `terminal.container_persistent` | bool | true = bind `/workspace`, `/root` จาก `sandboxes/docker/<task>` · false = tmpfs หายเมื่อลบ (บทนี้ false) | config | `_mount_args()` | `/opt/data/sandboxes/docker/...` (ฝั่ง Hermes) | ยังไม่ยืนยันว่าไปอยู่ไหนบน Docker Desktop (กับดัก path 2.4) |
| `terminal.docker_forward_env` | list[string] | ชื่อตัวแปรที่ยอมส่งเข้า sandbox · ว่าง = ไม่มี key | config | `_build_init_env_args()` | - | - |
| `terminal.container_cpu` / `container_memory` | float / int (MB) | เพดาน cpu 1, memory 5120 · เห็นใน `NanoCpus`, `Memory` (byte) | config | `_resource_args()` | - | - |
| ป้ายของ sandbox | label | `hermes-agent=1`, `hermes-task-id`, `hermes-profile` ใช้หา/ใช้ซ้ำ/เก็บกวาด | `terminal_backends/docker.py:750` | orphan reaper, `docker ps --filter` | - | - |
| `/var/run/docker.sock` | unix socket (srw-rw---- 0:0) | ช่อง API ของ Docker Engine · ใครเขียนได้ = คุม Engine | Docker Desktop | `docker` CLI | `/var/run/docker.sock` (เมื่อเปิดแผ่นใส) | ไม่ใช่ไฟล์บน D: |
| `compose.sandbox.yaml` | YAML (แผ่นใส) | เพิ่ม socket, group_add, LAB44_IMAGE ให้ service hermes | คุณ (ขั้นที่ 4) | docker compose | - | `hermes-docker\compose.sandbox.yaml` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `terminal_backends/docker.py:324`, `:339`, `:386`, `:396`, `:498`, `:548`, `:640`, `:652`, `:750-754`, `:846`, `:1018`, `:1035`, `:1096`, `:1283`
- `terminal_backends/backends.py:141`, `:281` · `tools/terminal_tool.py:155`, `:777`, `:889`, `:996`, `:1570`
- `approval/gate.py:1303-1307` · `approval/detection/patterns.py:707` · `tools/file_tools_write_guards.py:39` · `hermes_cli/doctor_tools.py:319-320` · `hermes_cli/config_defaults.py:14`, `:338-374` · `Dockerfile:81`
- docs `website/docs/user-guide/security.md` (Container Isolation, Container bypass)

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · กล่อง 1-16 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `compose.sandbox.yaml`, `lab44\sandbox.py` · **ไม่เรียก Claude** · ไม่แก้ config.yaml/compose.yaml · **ห้ามใช้ PowerShell ในขั้นที่ 8** (PowerShell แปล `$` เอง) · ต้องทำบท 32 (แผ่นใส) และบท 43 (backend local) ก่อน

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องจนถึงขั้นที่ 14 ทำกับ Hermes ตัวจริง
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

#### ขั้นที่ 3: โหลด image ของ sandbox (ราว 1.2 GB) 📋

1. **ทำไปเพื่ออะไร:** เตรียม image ที่ backend docker ใช้สร้าง sandbox ไว้ก่อน ไม่ให้ไปโหลดตอนสคริปต์รัน (Hermes รอ docker run แค่ 120 วินาที)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker pull nousresearch/hermes-sandbox:desktop@sha256:6bf0f0042d53e1af02185f47d84414afc1cc03f77a1a4d506a329d981a3fd4d4
   ```

   **คำสั่งนี้ทำอะไร:** โหลด image ที่ Hermes ใช้สร้างกล่อง sandbox มาเก็บไว้ในเครื่องก่อน (ใหญ่ราว 1.2 GB)
4. **อธิบาย:** `docker pull` (บท 10) · ชื่อ `nousresearch/hermes-sandbox:desktop` = **image ของ sandbox** ที่ Hermes ใช้เป็นค่าตั้งต้น (`hermes_cli/config_defaults.py:14` `DEFAULT_SANDBOX_IMAGE`) คนละ image กับตัว Hermes · `@sha256:6bf0...` = ล็อก digest เพราะ tag `desktop` เลื่อนได้ (บท 20) · เปลี่ยนอะไร: Docker Desktop มี image ใหม่ ~4.4 GB บนดิสก์ (ที่ `docker-disk` บน D: บท 07)
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows · ใช้เวลาตามความเร็วเน็ต · ใน cloud ใช้ราว 30 วินาที
   **สรุปผลใน 1 ประโยค:** โหลด image ของ sandbox ตาม digest ที่ล็อกไว้เสร็จ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัดแรก = เริ่มโหลด image ชื่อนี้จาก Docker Hub
   - บรรทัด `... Pull complete` = โหลดชั้น (layer) ของ image ทีละชั้นจนครบ
   - `Digest:` ต้องเป็น `sha256:6bf0f004...` ตรงกับที่ล็อกไว้
   - `Status: Downloaded newer image` = โหลดเสร็จ (ถ้าเคยโหลดแล้วจะเป็น `Image is up to date`)

   ```text
   docker.io/nousresearch/hermes-sandbox@sha256:6bf0f0042d53e1af02185f47d84414afc1cc03f77a1a4d506a329d981a3fd4d4: Pulling from nousresearch/hermes-sandbox
   133e21d3e00f: Pull complete
   7297c39191c6: Pull complete
   ... (อีกหลายบรรทัด ราว 1.2 GB)
   Digest: sha256:6bf0f0042d53e1af02185f47d84414afc1cc03f77a1a4d506a329d981a3fd4d4
   Status: Downloaded newer image for nousresearch/hermes-sandbox@sha256:6bf0f0042d53e1af02185f47d84414afc1cc03f77a1a4d506a329d981a3fd4d4
   docker.io/nousresearch/hermes-sandbox:desktop@sha256:6bf0f0042d53e1af02185f47d84414afc1cc03f77a1a4d506a329d981a3fd4d4
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Pulling from nousresearch/hermes-sandbox` | เริ่มโหลดจาก Docker Hub | ✅ ต้องเหมือน | repo คนละตัวกับ `nousresearch/hermes-agent` |
   | 2 | `133e21d3e00f: Pull complete` | ชั้นของ image โหลดเสร็จทีละชั้น | ≈ ใกล้เคียง | จำนวนบรรทัดและลำดับต่างได้ |
   | 3 | `Digest: sha256:6bf0f0042d53e1af02185f47d84414afc1cc03f77a1a4d506a329d981a3fd4d4` | ลายนิ้วมือของ image | ✅ ต้องเหมือน | ต้องตรงทุกตัว = ได้ของเดียวกับบทเรียน |
   | 4 | `Status: Downloaded newer image` | โหลดเสร็จ | ≈ ใกล้เคียง | ถ้าเคยโหลดแล้วจะเป็น `Image is up to date` ก็ใช้ได้ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `no space left on device` = ดิสก์ของ Docker เต็ม ดู `docker system df` (บท 16) · `manifest unknown` = พิมพ์ digest ผิด copy ใหม่ทั้งบรรทัด · undo: `docker rmi nousresearch/hermes-sandbox:desktop@sha256:6bf0f0042d53e1af02185f47d84414afc1cc03f77a1a4d506a329d981a3fd4d4` (ทำในขั้นที่ 14 ได้ถ้าไม่อยากเก็บ)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → Docker Hub (nousresearch/hermes-sandbox)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง pull): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ขอ image ตาม digest): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → Docker Hub (nousresearch/hermes-sandbox)** (โหลด layer ที่ยังไม่มี): image ของ sandbox เป็น Debian + Python + Node + ชุดหน้าจอ desktop สำหรับให้ agent ใช้ browser ในนั้นได้ จึงใหญ่ หลังโหลดเสร็จ Hermes สร้าง sandbox จาก image นี้ได้ทันที · *เปรียบเทียบ:* ซื้อเต็นท์ครัวสำเร็จรูปมาเก็บไว้ก่อน วันที่ต้องใช้จะได้กางได้เลย
   - ④ **Docker Hub (nousresearch/hermes-sandbox) → CMD (cmd.exe)** (ผลขึ้นจอ): Docker Hub (nousresearch/hermes-sandbox) → CMD (cmd.exe)

#### ขั้นที่ 4: เขียน compose.sandbox.yaml (แผ่นใสที่ยื่น socket ให้ Hermes)

1. **ทำไปเพื่ออะไร:** ให้ container Hermes สั่ง Docker Engine ได้ ซึ่ง backend docker ต้องใช้ โดยไม่แก้ compose.yaml หลัก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code compose.sandbox.yaml
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์แผ่นใส compose.sandbox.yaml แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\compose.sandbox.yaml` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. เป็น "แผ่นใส" ที่ทาบบน `compose.yaml` v4 ตอนสั่ง `-f compose.yaml -f compose.sandbox.yaml` ไฟล์หลักไม่ถูกแก้
   2. ยื่นไฟล์ `/var/run/docker.sock` (ช่องคุยกับ Docker Engine) เข้าไปใน container Hermes **นี่คือส่วนที่อันตราย**
   3. ให้ user hermes อยู่กลุ่มเดียวกับเจ้าของ socket จึงใช้ socket ได้
   4. ส่งชื่อ image ของ sandbox (ล็อก digest) เข้าไปเป็นตัวแปร `LAB44_IMAGE`

   ```yaml
   # compose.sandbox.yaml: แผ่นใสของบท 44 ใช้คู่กับ compose.yaml v4 (ไม่แก้ไฟล์หลัก)
   # เปิด: docker compose -f compose.yaml -f compose.sandbox.yaml up -d
   # ปิด: docker compose up -d   (กลับไปใช้ compose.yaml อย่างเดียว ไม่มี socket)
   services:
     hermes:
       volumes:
         # ⚠ ส่ง "รีโมตของ Docker Engine" ให้ container: ใครถือ socket นี้ สั่ง Docker ได้ทุกอย่าง
         - /var/run/docker.sock:/var/run/docker.sock
       group_add:
         # ให้ user hermes (uid 10000) อยู่กลุ่มเดียวกับเจ้าของ socket จึงเขียน socket ได้
         - "${DOCKER_SOCK_GID:-0}"
       environment:
         # image ของ sandbox ตามค่าตั้งต้นในโค้ด (config_defaults.py:14) ล็อก digest ไว้ให้ได้ของเดียวกับบทเรียน
         LAB44_IMAGE: nousresearch/hermes-sandbox:desktop@sha256:6bf0f0042d53e1af02185f47d84414afc1cc03f77a1a4d506a329d981a3fd4d4
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# compose.sandbox.yaml ...` | คอมเมนต์: วิธีเปิดและวิธีปิดแผ่นใส | แบบเดียวกับ `compose.dump.yaml` บท 32 |
   | 4-5 | `services: / hermes:` | ทาบทับ service `hermes` ของ `compose.yaml` v4 เพิ่มเฉพาะส่วนข้างล่าง ส่วนอื่นใช้ของไฟล์หลัก | compose merge หลายไฟล์ (บท 31) |
   | 6-8 | `volumes: - /var/run/docker.sock:/var/run/docker.sock` | bind mount **ไฟล์ socket** ของ Docker Engine เข้าไปไว้ path เดียวกันใน container · Docker Desktop รู้จัก path นี้เป็นพิเศษ (ไม่ใช่ไฟล์บน D:) | `docker` CLI ใน image (`Dockerfile:81` ติดตั้ง `docker-cli`) คุยกับ Engine ทางไฟล์นี้ |
   | 9-11 | `group_add: - "${DOCKER_SOCK_GID:-0}"` | เพิ่มกลุ่มให้ทุก process ใน container (รวม user hermes) · ค่าตั้งต้น 0 = กลุ่ม root ซึ่งเป็นเจ้าของ socket บน Docker Desktop (ขั้นที่ 6 เช็ก) · `${ชื่อ:-ค่า}` = ใช้ตัวแปรถ้ามี ไม่มีใช้ค่าหลัง `:-` | socket เป็น `srw-rw----` เขียนได้เฉพาะเจ้าของและกลุ่ม |
   | 12-14 | `environment: LAB44_IMAGE: ...` | ส่งชื่อ image ของ sandbox (ล็อก digest) เข้าไปเป็นตัวแปร ให้ขั้นที่ 8 และสคริปต์ขั้นที่ 11 ใช้ ไม่ต้องพิมพ์ยาว | ค่าตั้งต้นของ Hermes คือ `nousresearch/hermes-sandbox:desktop` (`hermes_cli/config_defaults.py:14`) |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · ไฟล์แผ่นใสแบบเดียวกับ `compose.dump.yaml` (บท 32) · เปลี่ยนอะไร: มีไฟล์ใหม่ `hermes-docker\compose.sandbox.yaml` (ยังไม่มีผลจนกว่าจะสั่งขั้นที่ 5)
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del compose.sandbox.yaml`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-docker\compose.sandbox.yaml (แผ่นใส)
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-docker\compose.sandbox.yaml (แผ่นใส)** (คุณวางโค้ดแล้ว Save): VS Code → hermes-docker\compose.sandbox.yaml (แผ่นใส)

#### ขั้นที่ 5: เปิด Hermes พร้อมแผ่นใส (ได้ socket) 📋

1. **ทำไปเพื่ออะไร:** สร้าง container Hermes ใหม่ที่มี docker socket อยู่ข้างใน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose -f compose.yaml -f compose.sandbox.yaml up -d
   ```

   **คำสั่งนี้ทำอะไร:** สร้าง container Hermes ใหม่ที่ได้ docker socket (รีโมตของ Docker) ไปด้วย
4. **อธิบาย:** `-f` สองไฟล์ = ใช้ compose.yaml v4 แล้วทาบด้วยแผ่นใส (บท 31-32) · volumes/group_add/environment เปลี่ยน compose จึง **Recreate** (ลบตัวเก่า สร้างตัวใหม่ ข้อมูลใน hermes-data อยู่ครบ) รอราว 30 วินาที · เปลี่ยนอะไร: container Hermes ตัวใหม่ที่ **ถือรีโมตของ Docker Engine** (ขั้นที่ 13 เอาออก)
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** container Hermes ถูกสร้างใหม่พร้อม socket

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Recreate` / `Recreated` = ค่าเปลี่ยน compose จึงลบตัวเก่าแล้วสร้างใหม่
   - `Starting` / `Started` = container ตัวใหม่ (ที่มี socket) เริ่มแล้ว

   ```text
    Container hermes-learn-hermes-1 Recreate
    Container hermes-learn-hermes-1 Recreated
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Recreate` | ค่าเปลี่ยน ต้องสร้างใหม่ | ✅ ต้องเหมือน | volumes/group_add/environment ต่างจากตัวที่รันอยู่ |
   | 2 | `Started` | ตัวใหม่เริ่มแล้ว | ✅ ต้องเหมือน | รอราว 30 วินาทีก่อนทำขั้นถัดไป |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `invalid mount config` / `no such file` ที่ docker.sock = Docker Desktop ปิดการ mount socket ไว้: เช็ก Settings → Advanced → "Allow the default Docker socket to be used" (ยังไม่ยืนยันชื่อเมนูบนเครื่องคุณ แปะ error มา) · `error during connect` = เปิด Docker Desktop ก่อน (บท 07) · undo: `docker compose up -d` (ขั้นที่ 13)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.sandbox.yaml (แผ่นใส) → Docker Engine (WSL2) → /var/run/docker.sock (ใน container Hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up ด้วย 2 ไฟล์): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes-docker\compose.sandbox.yaml (แผ่นใส)** (อ่านแผ่นใสแล้วรวมกับไฟล์หลัก): compose รวม list `volumes` ของทั้งสองไฟล์ต่อกัน
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (ค่าเปลี่ยน → Recreate): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ④ **Docker Engine (WSL2) → /var/run/docker.sock (ใน container Hermes)** (mount socket เข้า container): socket คือช่องที่โปรแกรม docker ใช้ส่งคำสั่งให้ Docker Engine เมื่อยื่นเข้าไปใน container โปรแกรมใน container ก็สั่ง Engine ตัวเดียวกับที่คุณใช้จาก CMD ได้ทุกอย่าง · *เปรียบเทียบ:* ยื่นรีโมตของช่างทั้งอาคารเข้าไปในร้าน

#### ขั้นที่ 6: เช็กว่า user hermes ใช้ socket ได้ 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า socket อยู่ใน container และ user hermes อยู่กลุ่มเจ้าของ socket
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -u hermes hermes sh -c "id; ls -ln /var/run/docker.sock"
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่า user hermes ใน container อยู่กลุ่มไหน และไฟล์ socket เป็นของใคร (อ่านอย่างเดียว)
4. **อธิบาย:** `exec -u hermes` = เข้าเป็น user hermes (uid 10000) แบบเดียวกับ gateway · `sh -c "..."` = ให้ sh ใน container รัน 2 คำสั่งที่คั่นด้วย `;` (CMD ไม่แตะ `;` ที่อยู่ในเครื่องหมายคำพูด) · `id` = ดูว่าเป็นใคร อยู่กลุ่มไหน · `ls -ln` = แสดงไฟล์แบบยาวด้วยเลข uid/gid แทนชื่อ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ใน cloud ตั้ง socket เป็น root:root 660 ให้เหมือน Docker Desktop · ยังไม่ได้ทดสอบบน Windows · วันที่/เวลาของคุณต่าง
   **สรุปผลใน 1 ประโยค:** user hermes อยู่กลุ่ม 0 และ socket เป็นของ 0:0 ที่กลุ่มเขียนได้ จึงใช้ socket ได้

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัด 1 = คุณเป็น user `hermes` และอยู่กลุ่ม `0(root)` เพิ่มมาจาก group_add
   - บรรทัด 2 = มีไฟล์ socket อยู่จริง เจ้าของ uid 0 กลุ่ม 0 และกลุ่มเขียนได้ (`rw-` ตัวที่สอง)

   ```text
   uid=10000(hermes) gid=10000(hermes) groups=10000(hermes),0(root)
   srw-rw---- 1 0 0 0 Dec 17 02:28 /var/run/docker.sock
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `uid=10000(hermes)` | เป็น user hermes | ✅ ต้องเหมือน | user เดียวกับ gateway |
   | 2 | `0(root)` | กลุ่มที่ group_add เพิ่ม | ✅ ต้องเหมือน | `${DOCKER_SOCK_GID:-0}` ในแผ่นใส |
   | 3 | `srw-rw----` | s = socket · เจ้าของและกลุ่มอ่านเขียนได้ คนอื่นไม่ได้ | ✅ ต้องเหมือน | สิทธิ์ของ socket ที่ Docker Desktop ให้ (ใน cloud ตั้งให้เหมือน) |
   | 4 | `1 0 0` | จำนวน link · uid เจ้าของ · gid กลุ่ม | ≈ ใกล้เคียง | ถ้าเลขตัวที่ 3 ไม่ใช่ 0 ให้ตั้ง `DOCKER_SOCK_GID` |
   | 5 | `Dec 17 02:28` | เวลาที่ socket ถูกสร้าง | 🔀 ต่างได้ | ของคุณต่าง |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มี `0(root)` ใน groups = ขั้นที่ 5 ไม่ได้ใส่ `-f compose.sandbox.yaml` ทำขั้นที่ 5 ใหม่ · gid ของ socket ไม่ใช่ `0` (เลขตัวที่ 4 ใน `ls -ln`) = เพิ่มบรรทัด `DOCKER_SOCK_GID=<เลขนั้น>` ใน `hermes-docker\.env` แล้วทำขั้นที่ 5 ใหม่ แปะผลมาด้วย · `No such file or directory` = socket ไม่ถูก mount ดู error ของขั้นที่ 5
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose exec (CLI) → python3 ใน container Hermes (user hermes) → /var/run/docker.sock (ใน container Hermes)
   - ① **CMD (cmd.exe) → docker compose exec (CLI)** (สั่ง exec เป็น hermes): CMD (cmd.exe) → docker compose exec (CLI)
   - ② **docker compose exec (CLI) → python3 ใน container Hermes (user hermes)** (sh รัน id; ls -ln): docker compose exec (CLI) → python3 ใน container Hermes (user hermes)
   - ③ **python3 ใน container Hermes (user hermes) → /var/run/docker.sock (ใน container Hermes)** (ดูเจ้าของ socket): socket เขียนได้เฉพาะเจ้าของ (uid 0) และกลุ่ม (gid 0) เพราะ group_add ทำให้ user hermes อยู่กลุ่ม 0 ด้วย จึงใช้ socket ได้ · *เปรียบเทียบ:* รีโมตถูกเก็บในตู้ของหัวหน้า และเราเพิ่งให้พนักงานเป็นลูกทีมหัวหน้า

#### ขั้นที่ 7: ความเสี่ยง 1: Hermes เห็นและสั่ง container ทุกตัวได้ 📋

1. **ทำไปเพื่ออะไร:** เห็นกับตาว่าใครถือ socket ก็คุม Docker Engine ทั้งเครื่อง รวมถึง container Hermes เอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -u hermes hermes docker ps --format "{{.Names}}"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes ใช้ socket ดูรายการ container ทั้งเครื่อง เพื่อเห็นว่ามันคุม Docker ได้ (อ่านอย่างเดียว)
4. **อธิบาย:** `docker ps` ใน container = โปรแกรม docker ที่อยู่ใน image (`Dockerfile:81` ลง `docker-cli`) คุยกับ Engine ผ่าน socket · `--format "{{.Names}}"` = แสดงแค่ชื่อ (บท 43) · ผลคือรายการเดียวกับที่ `docker ps` จาก CMD เห็น · เปลี่ยนอะไร: ไม่เปลี่ยน (อ่านอย่างเดียว)
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ถ้าคุณเปิดเว็บบทเรียนไว้จะเห็น `hermes-anatomy-web-1` ด้วย · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** user hermes ใน container เห็น container ทั้ง Docker Desktop ผ่าน socket

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - รายชื่อ container ของทั้ง Docker Desktop ที่ user hermes ใน container มองเห็นผ่าน socket (รวมตัวมันเอง)

   ```text
   hermes-learn-hermes-1
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `hermes-learn-hermes-1` | container Hermes เอง | ≈ ใกล้เคียง | ถ้าเปิดเว็บบทเรียนไว้ จะเห็น `hermes-anatomy-web-1` ด้วย = เห็นทุก project |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `permission denied while trying to connect to the Docker daemon socket` = กลุ่มไม่ตรง ดูขั้นที่ 6 · `Cannot connect to the Docker daemon` = ไม่มี socket ดูขั้นที่ 5
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose exec (CLI) → python3 ใน container Hermes (user hermes) → /var/run/docker.sock (ใน container Hermes) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose exec (CLI)** (สั่ง docker ps ใน container): CMD (cmd.exe) → docker compose exec (CLI)
   - ② **docker compose exec (CLI) → python3 ใน container Hermes (user hermes)** (docker CLI ใน container): docker compose exec (CLI) → python3 ใน container Hermes (user hermes)
   - ③ **python3 ใน container Hermes (user hermes) → /var/run/docker.sock (ใน container Hermes)** (ส่ง API ผ่าน socket): python3 ใน container Hermes (user hermes) → /var/run/docker.sock (ใน container Hermes)
   - ④ **/var/run/docker.sock (ใน container Hermes) → Docker Engine (WSL2)** (Engine ตอบรายการทั้งเครื่อง): คำสั่งนี้รันโดย user hermes ใน container แต่ได้รายการ container ของทั้ง Docker Desktop ถ้าเปลี่ยนเป็น docker stop หรือ docker rm ก็หยุดหรือลบ container ไหนก็ได้ รวมถึงตัว Hermes เอง Hermes จึงมีกฎถามก่อนสำหรับคำสั่งเหล่านี้ (approval/detection/patterns.py:707 บท 45) · *เปรียบเทียบ:* พนักงานในร้านกดรีโมตแล้วเห็นทุกร้านในอาคาร และปิดร้านไหนก็ได้

#### ขั้นที่ 8: ความเสี่ยง 2: socket = root ของเครื่องที่รัน Docker 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า user ธรรมดาที่ถือ socket สั่งสร้าง container ใหม่ที่เป็น root และ mount ไฟล์ทั้งเครื่องของ Engine เข้ามาอ่านได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -u hermes hermes sh -c "docker run --rm -v /:/host $LAB44_IMAGE sh -c 'id -u; head -n 1 /host/etc/os-release'"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes ใช้ socket สร้าง container ชั่วคราวที่เป็น root แล้วอ่านไฟล์ระบบของเครื่อง Docker บรรทัดเดียว (ไม่แก้อะไร)
4. **อธิบาย:** `sh -c "..."` ข้างนอก = ให้ sh ใน container Hermes รัน (CMD ส่งข้อความในเครื่องหมายคำพูดคู่ไปทั้งก้อน และไม่แปล `$`) · `$LAB44_IMAGE` = sh ใน container แทนด้วยชื่อ image จากแผ่นใส · `docker run --rm` = สร้าง container ชั่วคราว ลบเมื่อจบ · `-v /:/host` = mount **ราก `/` ของเครื่องที่ Docker Engine อยู่** (บน Docker Desktop คือ Linux ใน WSL2 ไม่ใช่ D:) ไปไว้ที่ `/host` · `sh -c '...'` ข้างใน (เครื่องหมายคำพูดเดี่ยว) = คำสั่งที่รันใน container ใหม่: `id -u` บอก uid, `head -n 1` อ่านบรรทัดแรกของไฟล์ระบบของเครื่องนั้น · **อ่านอย่างเดียว ไม่แก้อะไร** · เปลี่ยนอะไร: ไม่เปลี่ยน (container ชั่วคราวถูกลบ)
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · บน Docker Desktop บรรทัดที่ 2 จะเป็นชื่อ Linux ของ Docker Desktop ไม่ใช่ Ubuntu (ยังไม่ยืนยัน แปะผลมา) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** user hermes สั่งสร้าง container ที่เป็น root และอ่านไฟล์ระบบของเครื่อง Engine ได้

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัด `0` = container ใหม่ที่ user hermes สั่งสร้าง เป็น root
   - บรรทัด `PRETTY_NAME=...` = อ่านไฟล์ระบบของเครื่องที่ Docker Engine อยู่ได้ (บน Docker Desktop จะเป็นชื่อ Linux ของ Docker Desktop)

   ```text
   0
   PRETTY_NAME="Ubuntu 24.04.5 LTS"
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `0` | uid ใน container ใหม่ = root | ✅ ต้องเหมือน | Engine ไม่ถามว่าใครสั่ง |
   | 2 | `PRETTY_NAME="Ubuntu 24.04.5 LTS"` | ชื่อระบบของเครื่องที่ Docker Engine อยู่ | 🔀 ต่างได้ | cloud = Ubuntu · Docker Desktop = Linux ของ Docker Desktop (ยังไม่ยืนยันข้อความ) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `Unable to find image 'sh:latest'` = `$LAB44_IMAGE` ว่าง: ขั้นที่ 5 ไม่ได้ใช้แผ่นใส หรือพิมพ์ใน PowerShell (PowerShell แปล `$` เอง) ให้ใช้ CMD · `docker: invalid reference format` = เครื่องหมายคำพูดไม่ครบ copy ใหม่ทั้งบรรทัด · `permission denied ... docker.sock` = ดูขั้นที่ 6
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose exec (CLI) → python3 ใน container Hermes (user hermes) → /var/run/docker.sock (ใน container Hermes) → Docker Engine (WSL2) → container ชั่วคราว (root, -v /:/host) → ไฟล์ของเครื่องที่ Docker Engine อยู่ (/)
   - ① **CMD (cmd.exe) → docker compose exec (CLI)** (ส่งคำสั่งทั้งก้อน): CMD (cmd.exe) → docker compose exec (CLI)
   - ② **docker compose exec (CLI) → python3 ใน container Hermes (user hermes)** (sh แทน $LAB44_IMAGE): docker compose exec (CLI) → python3 ใน container Hermes (user hermes)
   - ③ **python3 ใน container Hermes (user hermes) → /var/run/docker.sock (ใน container Hermes)** (ขอสร้าง container ใหม่): python3 ใน container Hermes (user hermes) → /var/run/docker.sock (ใน container Hermes)
   - ④ **/var/run/docker.sock (ใน container Hermes) → Docker Engine (WSL2)** (Engine ทำตามโดยไม่ถามว่าใครสั่ง): Docker Engine ไม่รู้ว่าคำสั่งมาจาก user hermes มันรู้แค่ว่ามีคนถือ socket คนที่ถือ socket จึงสร้าง container ที่เป็น root และ mount ไฟล์ทั้งเครื่องได้ เท่ากับเป็น root ของเครื่องที่รัน Docker · *เปรียบเทียบ:* ใครถือรีโมตของช่าง ก็สั่งช่างเปิดห้องเครื่องของอาคารได้ ช่างไม่ถามบัตร
   - ⑤ **Docker Engine (WSL2) → container ชั่วคราว (root, -v /:/host)** (เริ่ม container ชั่วคราว): Docker Engine (WSL2) → container ชั่วคราว (root, -v /:/host)
   - ⑥ **container ชั่วคราว (root, -v /:/host) → ไฟล์ของเครื่องที่ Docker Engine อยู่ (/)** (อ่านไฟล์ระบบของเครื่อง Engine): container ชั่วคราว (root, -v /:/host) → ไฟล์ของเครื่องที่ Docker Engine อยู่ (/)
   - ⑦ **container ชั่วคราว (root, -v /:/host) → CMD (cmd.exe)** (ผลขึ้นจอ แล้ว container ถูกลบ (--rm)): container ชั่วคราว (root, -v /:/host) → CMD (cmd.exe)

#### ขั้นที่ 9: สร้างโฟลเดอร์ lab44

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab44
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ว่างชื่อ lab44 ไว้เก็บสคริปต์ของบทนี้
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab44`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab44 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab44`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 10: เขียน sandbox.py (ลอง terminal tool แบบ docker)

1. **ทำไปเพื่ออะไร:** เรียก terminal tool ตัวจริงด้วย backend docker เฉพาะในสคริปต์นี้ แล้วเทียบกับ local ของบท 43
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab44\sandbox.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์ sandbox.py แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab44\sandbox.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. โหลดค่าของ Hermes แบบเดียวกับบท 43 แล้ว**สลับ terminal เป็น backend docker เฉพาะในสคริปต์นี้** (config.yaml ยังเป็น local)
   2. ส่งคำสั่งสั้น ๆ 7 ข้อเข้า tool `terminal` (Hermes จะสร้าง container sandbox ใหม่ให้ตอนข้อแรก) แล้วพิมพ์ exit code กับ output
   3. แต่ละข้อทดสอบเรื่องเดียว: รันเป็นใคร/ที่ไหน, เห็น hermes-data ไหม, เห็น key ไหม, สิทธิ์พิเศษเหลือเท่าไร, เขียนไฟล์ได้ไหม, skill ที่ mount มาเห็นกี่ตัว, ได้ socket ไหม
   4. ข้อ 8-9 ใช้ socket ถาม Docker Engine ว่ามี container อะไร และ sandbox ถูกตั้งค่าความปลอดภัยยังไง
   5. สคริปต์จบแล้ว Hermes ลบ sandbox ให้เอง

   ```python
   # sandbox.py: ลอง terminal tool แบบ backend docker โดยไม่ผ่าน Claude (บท 44)
   # รัน (หลังเปิดแผ่นใส compose.sandbox.yaml): docker compose exec -T -u hermes hermes python3 - < lab44\sandbox.py
   import json
   import os
   import subprocess
   import sys

   sys.path.insert(0, "/opt/hermes")
   from hermes_cli.env_loader import load_hermes_dotenv

   load_hermes_dotenv()
   from tools.terminal_tool import _ensure_terminal_env_bridged
   from tools.calls import handle_function_call

   _ensure_terminal_env_bridged()                  # อ่าน terminal: ใน config.yaml (local) ครั้งเดียว
   os.environ["TERMINAL_ENV"] = "docker"           # สลับเป็น docker เฉพาะ process นี้ ไม่แก้ config.yaml
   os.environ["TERMINAL_DOCKER_IMAGE"] = os.environ["LAB44_IMAGE"]   # image ที่โหลดไว้ในขั้นที่ 3
   os.environ["TERMINAL_CONTAINER_PERSISTENT"] = "false"             # ไฟล์ใน sandbox อยู่ใน RAM หายเมื่อปิด
   os.environ["TERMINAL_DOCKER_PERSIST_ACROSS_PROCESSES"] = "false"  # สคริปต์จบ = ลบ container


   def run(n, command):
       r = json.loads(handle_function_call("terminal", {"command": command}, task_id="lab44"))
       out = (r.get("output") or r.get("error") or "").replace("\n", " | ")
       print(f"{n} $ {command}")
       print(f"    exit={r.get('exit_code')} output={out}")


   print("0 TERMINAL_ENV =", os.environ["TERMINAL_ENV"])
   run(1, "whoami; id -u; hostname; pwd")
   run(2, "ls /opt/data")
   run(3, "env | grep -c -E 'ANTHROPIC|API_KEY'")
   run(4, "grep CapEff /proc/self/status")
   run(5, "echo written-in-sandbox > /workspace/lab44.txt && ls /workspace")
   run(6, "ls /root/.hermes/skills | wc -l")
   run(7, "ls -l /var/run/docker.sock")
   print("8 container ที่ Docker Engine เห็นตอนนี้ (ชื่อ | ป้าย hermes-task-id):")
   ps = subprocess.run(["docker", "ps", "--format", "{{.Names}} | {{.Label \"hermes-task-id\"}}"],
                       capture_output=True, text=True)
   print("    " + ps.stdout.strip().replace("\n", "\n    "))
   fmt = ("    CapDrop={{.HostConfig.CapDrop}}\n    CapAdd={{.HostConfig.CapAdd}}\n    SecurityOpt={{.HostConfig.SecurityOpt}}\n"
          "    PidsLimit={{.HostConfig.PidsLimit}}\n    Memory={{.HostConfig.Memory}}\n    NanoCpus={{.HostConfig.NanoCpus}}\n"
          "    Binds={{len .HostConfig.Binds}} ตัว เช่น {{index .HostConfig.Binds 0}}")
   cid = subprocess.run(["docker", "ps", "-q", "--filter", "label=hermes-task-id=lab44"], capture_output=True, text=True).stdout.split()
   print("9 ค่าความปลอดภัยของ sandbox (docker inspect):")
   print(subprocess.run(["docker", "inspect", "--format", fmt, cid[0]], capture_output=True, text=True).stdout.rstrip())
   print("10 สคริปต์จบ: Hermes จะ stop + rm container ของ lab44 ให้เอง")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# sandbox.py ...` | คอมเมนต์: ไม่เรียก Claude และวิธีรัน | - |
   | 8-13 | `load_hermes_dotenv() / import ...` | โหลด .env แล้วเตรียมทางเรียก tool ทางเดียวกับ loop (บท 42-43) | `tools/calls.py` |
   | 15 | `_ensure_terminal_env_bridged()` | ให้ Hermes คัด `terminal:` ใน config.yaml เป็น `TERMINAL_*` ก่อน (ได้ local) ฟังก์ชันนี้ทำครั้งเดียวต่อ process | `tools/terminal_tool.py:777` |
   | 16-19 | `os.environ["TERMINAL_ENV"] = "docker" ...` | ทับค่าใน process นี้เท่านั้น: ใช้ backend docker, image จากขั้นที่ 3, ไฟล์ของ sandbox อยู่ใน RAM, ลบ container เมื่อสคริปต์จบ · **config.yaml และ gateway ไม่เปลี่ยน** | `_get_env_config()` `tools/terminal_tool.py:889` อ่านตัวแปรเหล่านี้ |
   | 22-26 | `def run(n, command)` | เรียก tool `terminal` ด้วย `task_id="lab44"` เดิมทุกครั้ง = ใช้ sandbox ตัวเดียวกันตลอด แล้วพิมพ์ exit_code กับ output | `tools/terminal_tool.py:1570` |
   | 30-32 | `whoami ... / ls /opt/data / env | grep -c` | ข้อ 1-3: รันเป็นใคร ที่ไหน · เห็น hermes-data ไหม · key อยู่ใน env ไหม (นับอย่างเดียว) | เทียบกับข้อเดียวกันในบท 43 |
   | 33 | `grep CapEff /proc/self/status` | ข้อ 4: สิทธิ์พิเศษของ Linux (capabilities) ที่ process ถืออยู่ เป็นเลขฐาน 16 | `_BASE_SECURITY_ARGS` `terminal_backends/docker.py:324` |
   | 34-36 | `/workspace / ls /root/.hermes/skills / ls docker.sock` | ข้อ 5-7: เขียนไฟล์ใน sandbox · skill ที่ mount มาเห็นกี่ตัว · sandbox ได้ socket ไหม | `_mount_args()` `:846`, `_readonly_skill_mount_args()` `:548` |
   | 37-40 | `docker ps --format ...` | ข้อ 8: ใช้ socket จาก container Hermes ถาม Engine ว่าตอนนี้มี container อะไรบ้าง | ป้าย `hermes-task-id` `terminal_backends/docker.py:752` |
   | 41-46 | `docker inspect --format ...` | ข้อ 9: อ่านค่าความปลอดภัยที่ Hermes ใส่ให้ sandbox ตอน `docker run` | `_run_command()` `:1018` |
   | 47 | `print("10 ...")` | สคริปต์จบ → Hermes ลบ sandbox ให้เอง (ขั้นที่ 12 เช็ก) | `_atexit_cleanup()` `tools/terminal_tool.py:996` |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab44\sandbox.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab44\sandbox.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab44\sandbox.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab44\sandbox.py** (คุณวางโค้ดแล้ว Save): VS Code → lab44\sandbox.py

#### ขั้นที่ 11: รัน sandbox.py (ไม่เรียก Claude) 📋

1. **ทำไปเพื่ออะไร:** เห็น sandbox ที่ backend docker สร้าง: รันที่ไหน เห็นอะไร ถูกตัดสิทธิ์อะไร และหายไปเมื่อจบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab44\sandbox.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน sandbox.py ใน container ให้ terminal tool สร้างกล่อง sandbox แล้วลองคำสั่ง 7 ข้อในนั้น
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container ทาง stdin (บท 30, 43) · `-u hermes` = รันเป็น user hermes แบบเดียวกับ gateway · ข้อแรกช้าราว 5-20 วินาทีเพราะ Hermes สร้าง container sandbox ก่อน · คำสั่งทั้งหมดรันใน sandbox ไม่แตะ hermes-data · ข้อ 3 นับจำนวน ไม่พิมพ์ค่า · เปลี่ยนอะไร: ระหว่างรันมี container `hermes-xxxxxxxx` เพิ่ม 1 ตัว แล้วถูกลบเมื่อจบ
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่เรียก Claude · hostname, ชื่อ sandbox และ bind ตัวอย่างของคุณต่าง · บรรทัดเตือน disk quota ขึ้นตำแหน่งต่างได้
   **สรุปผลใน 1 ประโยค:** คำสั่งรันเป็น root ใน sandbox แยกที่ไม่เห็น hermes-data ไม่มี key ถูกตัดสิทธิ์ ไม่มี socket และถูกตั้งเพดาน cpu/memory/pids

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัด `0` = สคริปต์สลับเป็น backend docker แล้ว · บรรทัดเตือน disk quota = ตั้งเพดานดิสก์ไม่ได้บนเครื่องนี้ ไม่ใช่ error
   - ข้อ `1` = รันเป็น root ใน container ชื่อใหม่ (ไม่ใช่ container Hermes) ที่ `/root`
   - ข้อ `2`-`3` = มองไม่เห็น hermes-data และไม่มี key ใน env
   - ข้อ `4`-`7` = สิทธิ์พิเศษเหลือน้อย (`cb`), เขียน /workspace ได้, skill 0 ตัว (กับดัก path), ไม่มี socket ใน sandbox
   - ข้อ `8` = Engine มี 2 container: sandbox ป้าย `lab44` กับ Hermes · ข้อ `9` = ค่าความปลอดภัยที่ Hermes ใส่ให้ sandbox

   ```text
   0 TERMINAL_ENV = docker
   Docker storage driver does not support per-container disk limits (requires overlay2 on XFS with pquota). Container will run without disk quota.
   1 $ whoami; id -u; hostname; pwd
       exit=0 output=root | 0 | ae226411a1f0 | /root
   2 $ ls /opt/data
       exit=2 output=ls: cannot access '/opt/data': No such file or directory
   3 $ env | grep -c -E 'ANTHROPIC|API_KEY'
       exit=1 output=0
   4 $ grep CapEff /proc/self/status
       exit=0 output=CapEff:	00000000000000cb
   5 $ echo written-in-sandbox > /workspace/lab44.txt && ls /workspace
       exit=0 output=lab44.txt
   6 $ ls /root/.hermes/skills | wc -l
       exit=0 output=0
   7 $ ls -l /var/run/docker.sock
       exit=2 output=ls: cannot access '/var/run/docker.sock': No such file or directory
   8 container ที่ Docker Engine เห็นตอนนี้ (ชื่อ | ป้าย hermes-task-id):
       hermes-5b370d22 | lab44
       hermes-learn-hermes-1 |
   9 ค่าความปลอดภัยของ sandbox (docker inspect):
       CapDrop=[ALL]
       CapAdd=[DAC_OVERRIDE CHOWN FOWNER SETUID SETGID]
       SecurityOpt=[no-new-privileges]
       PidsLimit=2048
       Memory=5368709120
       NanoCpus=1000000000
       Binds=14 ตัว เช่น /opt/data/cache/web:/root/.hermes/cache/web:ro
   10 สคริปต์จบ: Hermes จะ stop + rm container ของ lab44 ให้เอง
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `0 TERMINAL_ENV = docker` | สลับเป็น backend docker ในสคริปต์ | ✅ ต้องเหมือน | config.yaml ยังเป็น local |
   | 2 | `Docker storage driver does not support per-container disk limits` | เตือนว่าตั้งเพดานดิสก์ไม่ได้ | ≈ ใกล้เคียง | `terminal_backends/docker.py:829` · ไม่ใช่ error ตำแหน่งบรรทัดต่างได้ |
   | 3 | `output=root | 0 | ae226411a1f0 | /root` | user / uid / hostname / โฟลเดอร์ | 🔀 ต่างได้ | hostname = รหัส container sandbox (ไม่ใช่ของ Hermes) · cwd ตั้งต้นของ docker = `/root` |
   | 4 | `cannot access '/opt/data'` | ไม่เห็น hermes-data | ✅ ต้องเหมือน | ไม่มี bind mount ของ hermes-data ใน sandbox (บท 43 เห็น) |
   | 5 | `exit=1 output=0` | env ไม่มี key | ✅ ต้องเหมือน | key ไม่ถูกส่งเข้า sandbox ถ้าไม่ใส่ `docker_forward_env` |
   | 6 | `CapEff:	00000000000000cb` | สิทธิ์พิเศษที่เหลือ | ✅ ต้องเหมือน | cb = CHOWN, DAC_OVERRIDE, FOWNER, SETGID, SETUID (container ปกติมีมากกว่านี้) |
   | 7 | `output=lab44.txt` | เขียนไฟล์ใน sandbox ได้ | ✅ ต้องเหมือน | /workspace เป็น tmpfs (RAM) หายเมื่อลบ sandbox |
   | 8 | `exit=0 output=0` | เห็น skill 0 ตัว | ✅ ต้องเหมือน | กับดัก path หัวข้อ 2.4 |
   | 9 | `cannot access '/var/run/docker.sock'` | sandbox ไม่ได้ socket | ✅ ต้องเหมือน | socket อยู่กับ Hermes เท่านั้น |
   | 10 | `hermes-5b370d22 | lab44` | sandbox ที่ Hermes สร้าง + ป้าย task | 🔀 ต่างได้ | ชื่อ 8 ตัวท้ายสุ่มใหม่ทุกครั้ง |
   | 11 | `hermes-learn-hermes-1 |` | container Hermes (ไม่มีป้าย) | ✅ ต้องเหมือน | 2 ตัวนี้อยู่ข้างกันบน Engine เดียวกัน |
   | 12 | `CapDrop=[ALL]` | ตัดสิทธิ์พิเศษทั้งหมดก่อน | ✅ ต้องเหมือน | `_BASE_SECURITY_ARGS` |
   | 13 | `CapAdd=[DAC_OVERRIDE CHOWN FOWNER SETUID SETGID]` | คืนให้ 5 ตัว | ✅ ต้องเหมือน | 3 ตัวแรกจาก base · SETUID/SETGID เพราะเริ่มเป็น root (`:386`) |
   | 14 | `SecurityOpt=[no-new-privileges]` | ห้ามยกระดับสิทธิ์ด้วย setuid | ✅ ต้องเหมือน | `:396` |
   | 15 | `PidsLimit=2048` | process ได้ไม่เกิน 2048 | ✅ ต้องเหมือน | docs เขียน 256 แต่โค้ด 2048 |
   | 16 | `Memory=5368709120` | memory 5120 MB เป็น byte | ✅ ต้องเหมือน | `container_memory: 5120` |
   | 17 | `NanoCpus=1000000000` | cpu 1 ตัว (หน่วยพันล้าน) | ✅ ต้องเหมือน | `container_cpu: 1` |
   | 18 | `Binds=14 ตัว` | mount แบบอ่านอย่างเดียว 14 จุด | ≈ ใกล้เคียง | ตัวอย่างที่แสดงต่างได้ ทุกตัวขึ้นต้น `/opt/data/` ซึ่งเป็น path ฝั่ง Hermes |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `KeyError: 'LAB44_IMAGE'` = container ไม่ได้สร้างจากแผ่นใส ทำขั้นที่ 5 · `Docker executable not found` หรือ `docker version failed` = socket ใช้ไม่ได้ ดูขั้นที่ 6-7 · `docker run failed` / timeout = ยังไม่ได้ pull image ขั้นที่ 3 · ข้อ 3 ได้ตัวเลขมากกว่า 0 = อย่าพิมพ์ env ออกมาดู แปะเฉพาะตัวเลขมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab44\sandbox.py → docker compose exec (CLI) → python3 ใน container Hermes (user hermes) → terminal_tool() (env_type = docker) → DockerEnvironment (backend docker) → /var/run/docker.sock (ใน container Hermes) → Docker Engine (WSL2) → container sandbox hermes-xxxxxxxx
   - ① **CMD (cmd.exe) → lab44\sandbox.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab44\sandbox.py
   - ② **lab44\sandbox.py → docker compose exec (CLI)** (compose รับ stdin): lab44\sandbox.py → docker compose exec (CLI)
   - ③ **docker compose exec (CLI) → python3 ใน container Hermes (user hermes)** (exec เป็น user hermes): container Hermes ตัวที่มี socket (ขั้นที่ 5)
   - ④ **python3 ใน container Hermes (user hermes) → terminal_tool() (env_type = docker)** (TERMINAL_ENV=docker → terminal_tool()): สคริปต์ทับค่าในตัวเอง ให้ terminal tool ของ process นี้ใช้ backend docker โดย config.yaml ยังเป็น local · *เปรียบเทียบ:* สั่งเฉพาะใบสั่งชุดนี้ให้ไปทำที่ครัวชั่วคราว ร้านยังใช้ครัวเดิม
   - ⑤ **terminal_tool() (env_type = docker) → DockerEnvironment (backend docker)** (_build_docker_env() → DockerEnvironment): ก่อนสร้าง sandbox Hermes เช็กว่ามีโปรแกรม docker และ docker version ตอบ ข้อความเตือนเรื่อง disk quota แปลว่าตั้งเพดานดิสก์ไม่ได้บนเครื่องนี้ ไม่ใช่ error
   - ⑥ **DockerEnvironment (backend docker) → /var/run/docker.sock (ใน container Hermes)** (docker run -d ... sleep infinity): Hermes ไม่ได้สร้าง container ข้างใน container ตัวเอง แต่ส่งคำสั่ง docker run ผ่าน socket ให้ Docker Engine ตัวเดียวกับที่รัน Hermes สร้าง container ใหม่ไว้ข้าง ๆ · *เปรียบเทียบ:* ผู้จัดการโทรหาช่างคนเดียวกับที่สร้างร้าน ให้กางเต็นท์ครัวข้างร้าน
   - ⑦ **/var/run/docker.sock (ใน container Hermes) → Docker Engine (WSL2)** (Engine รับคำสั่ง): /var/run/docker.sock (ใน container Hermes) → Docker Engine (WSL2)
   - ⑧ **Docker Engine (WSL2) → container sandbox hermes-xxxxxxxx** (เริ่ม sandbox แล้ว exec bash ทุกคำสั่ง): คำสั่งรันเป็น root แต่เป็น root ของ sandbox ที่ถูกตัดสิทธิ์ ไม่เห็น /opt/data และไม่มี key ใน env · *เปรียบเทียบ:* ในเต็นท์พ่อครัวเป็นหัวหน้าเต็นท์ แต่ไม่มีกุญแจห้องเก็บของของร้าน
   - ⑨ **container sandbox hermes-xxxxxxxx → python3 ใน container Hermes (user hermes)** (ผลข้อ 4-7): skill ที่ Hermes สั่ง mount มี 0 ตัว เพราะ path /opt/data/skills ใน -v ถูก Docker Engine อ่านเป็น path บนเครื่องของ Engine ไม่ใช่ใน container Hermes · *เปรียบเทียบ:* ช่างไปหาห้องเก็บของตามเลขห้องในอาคารของช่างเอง จึงเจอห้องว่าง
   - ⑩ **python3 ใน container Hermes (user hermes) → /var/run/docker.sock (ใน container Hermes)** (docker ps + docker inspect): สคริปต์ใช้ socket ถาม Engine ตรง ๆ
   - ⑪ **python3 ใน container Hermes (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ แล้ว Hermes ลบ sandbox): `_atexit_cleanup()` → `DockerEnvironment.cleanup()` `terminal_backends/docker.py:1283`

#### ขั้นที่ 12: เช็กว่า sandbox ถูกลบแล้ว 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า Hermes เก็บกวาด container ที่สร้างเอง ไม่ทิ้งค้าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker ps -a --filter "label=hermes-agent=1"
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่ามีกล่อง sandbox ของ Hermes ค้างอยู่ไหม (อ่านอย่างเดียว)
4. **อธิบาย:** `docker ps -a` = รายการ container ทั้งที่รันอยู่และหยุดแล้ว (บท 10) · `--filter "label=hermes-agent=1"` = เอาเฉพาะตัวที่มีป้าย `hermes-agent=1` ซึ่ง Hermes ติดให้ทุก sandbox (`terminal_backends/docker.py:751`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · มีแค่หัวตาราง = ไม่มี sandbox ค้าง · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไม่มี sandbox ของ Hermes ค้าง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - มีแค่หัวตาราง ไม่มีแถว = ไม่มี sandbox ของ Hermes ค้างอยู่

   ```text
   CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `CONTAINER ID   IMAGE` | หัวตารางอย่างเดียว | ✅ ต้องเหมือน | ไม่มีแถวต่อ = ลบแล้ว |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** มีแถว `hermes-xxxxxxxx` ค้าง = สคริปต์ถูกหยุดกลางทาง (Ctrl+C) ลบด้วย `docker rm -f <ชื่อ>` แล้วแปะผลมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอรายการที่มีป้าย hermes-agent): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ถาม Engine): ไม่มีแถวเลย แปลว่าตอนสคริปต์จบ Hermes สั่ง stop และ rm sandbox แล้ว ป้าย hermes-agent=1 ยังช่วยให้ Hermes ตามเก็บ sandbox ที่ค้างจากรอบก่อนได้ (orphan reaper) · *เปรียบเทียบ:* เก็บเต็นท์ครัวคืนทันทีที่ทำจานสุดท้ายเสร็จ

#### ขั้นที่ 13: เอาแผ่นใสออก (ถอด socket) 📋

1. **ทำไปเพื่ออะไร:** กลับไปใช้ compose.yaml v4 อย่างเดียว ไม่ควรเปิด socket ค้างไว้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** สร้าง container Hermes ใหม่จาก compose.yaml อย่างเดียว เพื่อถอด socket ออก
4. **อธิบาย:** ไม่มี `-f` = ใช้ `compose.yaml` อย่างเดียว · ค่าที่แผ่นใสเพิ่มหายไป compose จึง Recreate อีกครั้ง · เปลี่ยนอะไร: container Hermes ตัวใหม่ที่ไม่มี socket, ไม่มีกลุ่ม 0 และไม่มี `LAB44_IMAGE` · ไฟล์ `compose.sandbox.yaml` ยังอยู่ (ไม่มีผลถ้าไม่ใส่ `-f`)
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** container Hermes ถูกสร้างใหม่โดยไม่มี socket

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Recreate` = กลับไปใช้ค่าจาก compose.yaml อย่างเดียว container ตัวใหม่ไม่มี socket
   - `Started` = Hermes กลับมาทำงานตามปกติ

   ```text
    Container hermes-learn-hermes-1 Recreate
    Container hermes-learn-hermes-1 Recreated
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Recreate` | ค่าเปลี่ยนกลับ | ✅ ต้องเหมือน | ไม่มีแผ่นใส |
   | 2 | `Started` | Hermes กลับมาทำงาน | ✅ ต้องเหมือน | gateway ใช้ backend local เหมือนเดิม |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ขึ้น `Running` ไม่ Recreate = container เดิมไม่ได้เปิดด้วยแผ่นใส (ขั้นที่ 5 ไม่สำเร็จ) ไม่เป็นไร · `error during connect` = เปิด Docker Desktop ก่อน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up ด้วยไฟล์หลักไฟล์เดียว): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ค่าไม่ตรง → Recreate): compose เทียบค่าของ container ที่รันอยู่ (มี socket) กับ compose.yaml (ไม่มี) เห็นว่าต่างจึงสร้างใหม่ เหมือนตอนปิด dump ในบท 42 · *เปรียบเทียบ:* เก็บรีโมตคืนจากร้าน

#### ขั้นที่ 14: ยืนยันว่า socket หายไปแล้ว 📋

1. **ทำไปเพื่ออะไร:** เช็กว่า container Hermes ตัวปัจจุบันไม่ถือรีโมตของ Docker แล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes ls -l /var/run/docker.sock
   ```

   **คำสั่งนี้ทำอะไร:** เช็กว่าใน container Hermes ไม่มีไฟล์ socket แล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `ls -l` ไฟล์เดียว · exec แบบไม่ใส่ `-u` = เริ่มเป็น root ของ container (บท 15) ซึ่งพอสำหรับดูไฟล์ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ข้อความ error นี้คือผลที่ต้องการ · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** container Hermes ไม่ถือ socket แล้ว

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `No such file or directory` = ไม่มีไฟล์ socket ใน container แล้ว นี่คือผลที่ต้องการ

   ```text
   ls: cannot access '/var/run/docker.sock': No such file or directory
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `No such file or directory` | ไม่มีไฟล์ socket | ✅ ต้องเหมือน | ผลที่ต้องการ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** เห็นบรรทัด `srw-rw----` = ยังถือ socket อยู่ ทำขั้นที่ 13 ใหม่ และอย่าใส่ `-f compose.sandbox.yaml`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose exec (CLI) → container Hermes (ไม่มี socket)
   - ① **CMD (cmd.exe) → docker compose exec (CLI)** (สั่ง ls ใน container): CMD (cmd.exe) → docker compose exec (CLI)
   - ② **docker compose exec (CLI) → container Hermes (ไม่มี socket)** (หาไฟล์ socket): docker compose exec (CLI) → container Hermes (ไม่มี socket)

#### ขั้นที่ 15: 🔀 ลองอีกแบบ: สั่ง docker ps จาก Hermes อีกครั้งหลังถอดแผ่นใส 📋

> 🤔 **ทายก่อนรัน:** คำสั่งเดียวกับขั้นที่ 7 แต่ไม่มี socket แล้ว จะยังเห็น container ไหม

1. **ทำไปเพื่ออะไร:** เทียบกับขั้นที่ 7 ว่าพอไม่มี socket แล้ว Hermes ยังคุม Docker ได้ไหม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -u hermes hermes docker ps --format "{{.Names}}"
   ```

   **คำสั่งนี้ทำอะไร:** คำสั่งเดียวกับขั้นที่ 7 ทุกตัวอักษร แต่ตอนนี้ container Hermes ไม่มีแผ่นใสแล้ว
4. **อธิบาย:** ส่วนประกอบเหมือนขั้นที่ 7 · โปรแกรม `docker` ยังอยู่ใน image (`Dockerfile:81`) แต่ไม่มีไฟล์ socket ให้ต่อ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · error นี้คือผลที่ต้องการ · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไม่มี socket = โปรแกรม docker ใน container ต่อ Engine ไม่ได้ จึงสั่งอะไรไม่ได้

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - มีบรรทัดเดียว เป็นข้อความ error ว่าต่อ Docker ไม่ได้
   - ไม่มีรายชื่อ container เลย ต่างจากขั้นที่ 7

   ```text
   Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Cannot connect to the Docker daemon` | ต่อ Docker Engine ไม่ได้ | ✅ ต้องเหมือน | โปรแกรม docker มีอยู่ แต่ไม่มีทางคุย |
   | 2 | `unix:///var/run/docker.sock` | ทางที่มันพยายามต่อ | ✅ ต้องเหมือน | ไฟล์เดียวกับที่แผ่นใส mount เข้ามา (ตอนนี้ไม่มี) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 7 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 7 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | ผล | `hermes-learn-hermes-1` (เห็นทั้ง Engine) | `Cannot connect to the Docker daemon` |
   | โปรแกรม docker ใน container | มี | มี (ไม่ได้ลบ) |
   | สิ่งที่ต่างกันจริง | มีไฟล์ `/var/run/docker.sock` จากแผ่นใส | ไม่มีไฟล์นั้น (ขั้นที่ 14) |

   **ได้เรียนรู้อะไรจากการเทียบ:** อำนาจคุม Docker อยู่ที่ไฟล์ socket ไฟล์เดียว ไม่ใช่ที่โปรแกรม docker การไม่ mount socket จึงเป็นการปิดความเสี่ยงที่ได้ผลที่สุด และ backend docker ของ Hermes ใช้ไม่ได้ถ้าไม่มีมัน
   📋 แปะผลนี้
6. **ถ้า error:** ได้รายชื่อ container = ยังถือ socket อยู่ ทำขั้นที่ 13 ใหม่โดยไม่ใส่ `-f compose.sandbox.yaml`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose exec (CLI) → python3 ใน container Hermes (user hermes) → container Hermes (ไม่มี socket)
   - ① **CMD (cmd.exe) → docker compose exec (CLI)** (สั่ง docker ps ใน container): CMD (cmd.exe) → docker compose exec (CLI)
   - ② **docker compose exec (CLI) → python3 ใน container Hermes (user hermes)** (docker CLI ใน container): docker compose exec (CLI) → python3 ใน container Hermes (user hermes)
   - ③ **python3 ใน container Hermes (user hermes) → container Hermes (ไม่มี socket)** (หา socket ไม่เจอ): ขั้นที่ 7 ทางเดินไปต่อถึง Engine แต่รอบนี้หยุดตั้งแต่หาไฟล์ socket เพราะ container ถูกสร้างใหม่จาก compose.yaml อย่างเดียว · *เปรียบเทียบ:* รีโมตถูกเก็บคืน กดปุ่มเท่าไรทีวีก็ไม่ติด

#### ขั้นที่ 16: 🔀 ลองอีกแบบ: container ธรรมดาจาก image เดียวกัน ถูกจำกัดแค่ไหน 📋

> 🤔 **ทายก่อนรัน:** ถ้าเปิด container จาก image เดียวกันเองโดยไม่ผ่าน Hermes ค่าสิทธิ์จะเหมือน sandbox ในขั้นที่ 11 ไหม

1. **ทำไปเพื่ออะไร:** เทียบให้เห็นว่าค่าความปลอดภัยในขั้นที่ 11 มาจาก Hermes ไม่ได้มาจาก image
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker run --rm nousresearch/hermes-sandbox:desktop@sha256:6bf0f0042d53e1af02185f47d84414afc1cc03f77a1a4d506a329d981a3fd4d4 grep -E "CapEff|NoNewPrivs" /proc/self/status
   ```

   **คำสั่งนี้ทำอะไร:** เปิด container ชั่วคราวจาก image sandbox ตัวเดียวกัน **แบบที่คุณสั่งเองโดยไม่ผ่าน Hermes** แล้วอ่านบรรทัดสิทธิ์ 2 บรรทัดจากไฟล์สถานะของ process
4. **อธิบาย:** `docker run --rm` = สร้าง container ชั่วคราวแล้วลบเมื่อจบ (บท 10) รันจาก CMD ตรง ๆ ไม่ต้องใช้ socket ใน Hermes · ชื่อ image ยาวเพราะล็อก digest เดียวกับขั้นที่ 3 (CMD ไม่มีตัวแปร `$LAB44_IMAGE`) · `grep -E "CapEff|NoNewPrivs"` = เลือกบรรทัดที่มีคำใดคำหนึ่ง (`|` อยู่ในเครื่องหมายคำพูด CMD จึงไม่ตีความเป็น pipe) · `/proc/self/status` = ไฟล์ที่ Linux บอกสถานะของ process ตัวเอง · เปลี่ยนอะไร: ไม่เปลี่ยน (container ถูกลบ)
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** container ธรรมดามีสิทธิ์พิเศษมากกว่า sandbox ของ Hermes และยกระดับสิทธิ์ได้

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัด 1 `CapEff` = ชุดสิทธิ์พิเศษที่ process ใช้ได้ เลขยิ่งยาวยิ่งมีสิทธิ์มาก
   - บรรทัด 2 `NoNewPrivs` = 0 แปลว่าไม่ได้ล็อกการยกระดับสิทธิ์

   ```text
   CapEff:	00000000a80425fb
   NoNewPrivs:	0
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `00000000a80425fb` | สิทธิ์พิเศษที่ใช้ได้ (ฐาน 16) | ✅ ต้องเหมือน | ค่าตั้งต้นของ Docker = 14 ตัว เช่น NET_RAW, MKNOD, KILL, SYS_CHROOT |
   | 2 | `NoNewPrivs:	0` | 0 = ยกระดับสิทธิ์ผ่านโปรแกรม setuid ได้ | ✅ ต้องเหมือน | Docker ไม่ใส่ no-new-privileges ให้เอง |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 11 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 11 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | CapEff (สิทธิ์พิเศษ) | `00000000000000cb` = 5 ตัว | `00000000a80425fb` = 14 ตัว |
   | ยกระดับสิทธิ์ | ห้าม (`no-new-privileges`) | ได้ (`NoNewPrivs: 0`) |
   | ใครตั้งค่า | `_BASE_SECURITY_ARGS` `terminal_backends/docker.py:324` ใส่ให้ทุก sandbox | ไม่มีใครตั้ง ได้ค่าตั้งต้นของ Docker |

   **ได้เรียนรู้อะไรจากการเทียบ:** ความปลอดภัยของ sandbox มาจาก flag ที่ Hermes ใส่ตอน `docker run` ไม่ได้ติดมากับ image ถ้าเอา image นี้ไปใช้เอง ต้องใส่ `--cap-drop ALL` และ `--security-opt no-new-privileges` เอง
   📋 แปะผลนี้
6. **ถ้า error:** `Unable to find image` แล้วเริ่มโหลด = ยังไม่ได้ทำขั้นที่ 3 หรือพิมพ์ digest ผิด กด Ctrl+C แล้ว copy ใหม่ · `'NoNewPrivs' is not recognized` = เครื่องหมายคำพูดคู่หาย CMD เลยตัดที่ `|` copy ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Docker Engine (WSL2) → container ธรรมดา (docker run เอง ไม่ผ่าน Hermes)
   - ① **CMD (cmd.exe) → Docker Engine (WSL2)** (docker run จาก CMD): CMD (cmd.exe) → Docker Engine (WSL2)
   - ② **Docker Engine (WSL2) → container ธรรมดา (docker run เอง ไม่ผ่าน Hermes)** (สร้าง container ด้วยค่าตั้งต้นของ Docker): image เดียวกันแต่คนเปิดคนละคน ผลต่างกัน เพราะสิทธิ์ถูกกำหนดตอนเปิด container ไม่ได้อยู่ใน image · *เปรียบเทียบ:* เต็นท์แบบเดียวกัน แต่ร้านเรากางพร้อมกฎห้ามจับปลั๊ก ส่วนคนอื่นกางแบบไม่มีกฎ

#### ขั้นที่ 17: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```

   **คำสั่งนี้ทำอะไร:** ย้ายหน้าต่าง CMD กลับไปที่ repo บทเรียน เพื่อทำขั้นตอน GitHub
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

#### ขั้นที่ 18: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 44 ที่ยังอยู่ใน PR #94
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 94
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `claude/project-thread-ar8stw` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 44 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-ar8stw'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 19: เปิดเว็บบทเรียนดูบท 44

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/44-docker-backend.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 20: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 94` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 21: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 94
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 22: merge บท 44

1. **ทำไปเพื่ออะไร:** รวมบท 44 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 94 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 44 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 44 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#94 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 23: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 44 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 24: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 44 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 44 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #94 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 25: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 26: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #94 ...`
6. **ถ้า error:** ไม่เห็น #94 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 27: ติด tag lesson-44

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-44 --target main --title "Lesson 44" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-44 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-44` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-44
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-44 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-44 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 28: build เว็บและ /v/44/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/44/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/44/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/44/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #92
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 29: ปิดเว็บบทเรียน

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

**(1) sandbox ต่อ agent:** ระบบหลาย agent ควรให้แต่ละงานมี sandbox ของตัวเอง (Hermes แยกด้วย task_id และป้าย `hermes-task-id`) ไม่แชร์ไฟล์และ env กัน · **(2) อย่าแจก socket ให้ตัวที่คุยกับคนนอก:** ตัวที่ถือ docker socket คือตัวที่มีสิทธิ์สูงสุด ถ้า gateway ที่รับข้อความจากแชตถือ socket ใครหลอก agent ได้ก็ถึง root · ระบบจริงควรแยก "ตัวจัดการ sandbox" ที่ถือ socket ออกจากตัวที่คุยกับผู้ใช้ หรือใช้ backend ระยะไกล (modal, daytona, ssh) · **(3) mount = ประตู:** ทุก `-v` ที่ใส่ให้ sandbox คือรูบนกำแพง และ path ถูกแปลบนเครื่องของ Engine · **(4) เพดานทรัพยากร:** cpu/memory/pids กันงานหนึ่งกินทั้งเครื่อง

## 9. Quiz

backend docker ต่างจาก backend local (บท 43) ข้อไหน
   - รันบน Windows
   - **คำสั่งรันใน container sandbox แยกที่ Hermes สั่งสร้าง**
   - รันใน container Hermes แต่เป็น root
   - ส่งคำสั่งไปให้ Claude รัน
   (ขั้นที่ 11 ข้อ 1 + 8: hostname ใหม่และมี container `hermes-xxxxxxxx` ป้าย lab44)
ทำไม Hermes ที่อยู่ใน Docker ต้องได้ `/var/run/docker.sock` ถึงใช้ backend docker ได้
   - เพื่ออ่าน .env
   - เพื่อเปิด dashboard
   - เพื่อต่อเน็ต
   - **เพื่อส่งคำสั่ง docker run/exec ให้ Docker Engine**
   (`_run_command()` `terminal_backends/docker.py:1018` เรียกโปรแกรม docker ซึ่งคุยกับ Engine ทาง socket)
ข้อไหนอธิบายความเสี่ยงของการ mount docker socket ถูกที่สุด
   - **ผู้ถือ socket สร้าง container ที่เป็น root และ mount ไฟล์ทั้งเครื่องของ Engine ได้ = root ของเครื่อง Docker**
   - socket ทำให้ Hermes ช้าลง
   - socket ทำให้ key หลุดเข้า sandbox
   - socket เปิด port ให้คนนอก
   (ขั้นที่ 8: user hermes ได้ `id -u` = 0 และอ่าน `/host/etc/os-release`)
ทำไม sandbox เห็น skill 0 ตัว ทั้งที่ Hermes สั่ง `-v /opt/data/skills:...`
   - skill ถูกลบ
   - sandbox ไม่มีสิทธิ์อ่าน
   - **Engine แปล path ฝั่งซ้ายบนเครื่องของ Engine ซึ่งไม่มี /opt/data ของคุณ**
   - image ไม่มี ls
   (หัวข้อ 2.4 · `_readonly_skill_mount_args()` `terminal_backends/docker.py:548`)
เมื่อใช้ backend docker (ไม่มี mount path ของ host) ด่าน approval ทำอะไรกับ `rm -rf /tmp/x`
   - ถามคุณก่อนเสมอ
   - **ข้าม ไม่ถาม เพราะถือว่ากล่องคือกำแพง (ยกเว้นกฎ approvals.deny)**
   - บล็อกทุกครั้ง
   - ส่งให้ Claude ตัดสิน
   (`_should_skip_container_guards()` `approval/gate.py:1303` · บท 45 ลองด้วย `hermes approvals test --env-type docker`)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #94
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #94, tag `lesson-44`, `/v/44/` เปิดได้, ปิด issue #92

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋) โดยเฉพาะ: mount `/var/run/docker.sock` ใน Docker Desktop, gid ของ socket (คาดว่า 0), ผลขั้นที่ 8 บน Docker Desktop
- บน Docker Desktop โฟลเดอร์ว่างที่ Engine สร้างจาก `-v /opt/data/...` ไปอยู่ไหนใน WSL2 ยังไม่ยืนยัน (ไม่กระทบ D:)
- image ของ sandbox (`hermes-sandbox:desktop`) ไม่ได้ผูกกับ commit ที่ปักหมุด บทนี้ล็อก digest `6bf0f004` ที่ทดสอบ 2026-12-17

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| backend `docker` (terminal รันใน container sandbox) | ตั้ง `terminal.backend: docker` แล้ว Hermes จะสั่ง Docker Engine สร้าง container แยก (sandbox) ไว้รันคำสั่งของ agent ทุกคำสั่งเป็น `docker exec` เข้าไปในนั้น sandbox ไม่เห็น hermes-data และไม่มี key | เหมือนกางเต็นท์ครัวชั่วคราวข้างร้าน ทำอาหารในเต็นท์แทนครัวของร้าน |
| sandbox (กล่องทรายสำหรับรันโค้ด) | ที่รันโปรแกรมที่ถูกปิดล้อมไว้ เห็นไฟล์และสิทธิ์เท่าที่ให้ ทำพังข้างในก็ไม่กระทบข้างนอก ใน Hermes คือ container `hermes-xxxxxxxx` ที่ถูกตัดสิทธิ์และถูกลบเมื่อจบ | เหมือนกระบะทรายให้เด็กเล่น จะขุดจะเทยังไงก็อยู่ในกระบะ |
| docker socket (`/var/run/docker.sock`) | ช่องที่โปรแกรม `docker` ใช้ส่งคำสั่งให้ Docker Engine ใครเขียนเข้า socket ได้ก็สั่ง Engine ได้ทุกอย่าง รวมถึงสร้าง container ที่เป็น root และ mount ไฟล์ทั้งเครื่อง จึงเท่ากับเป็น root ของเครื่องที่รัน Docker | เหมือนรีโมตของช่างทั้งอาคาร ใครถือก็สั่งเปิดห้องไหนก็ได้ ช่างไม่ถามบัตร |
| capabilities (สิทธิ์พิเศษของ Linux แยกเป็นชิ้น) | Linux แบ่งอำนาจของ root เป็นชิ้น ๆ เช่น CHOWN (เปลี่ยนเจ้าของไฟล์) Hermes ตัดทุกชิ้นออกจาก sandbox (`--cap-drop ALL`) แล้วคืนให้แค่ 5 ชิ้นที่จำเป็น ดูได้จาก `CapEff` ใน `/proc/self/status` | เหมือนพวงกุญแจของหัวหน้า ที่ถอดออกจนเหลือแค่ดอกที่ต้องใช้จริง |
| container ข้าง ๆ (sibling) กับกับดัก path ของ `-v` | เมื่อโปรแกรมใน container สั่ง `docker run` ผ่าน socket container ใหม่จะเกิดข้าง ๆ บน Engine เดียวกัน ไม่ได้ซ้อนข้างใน path ฝั่งซ้ายของ `-v` จึงถูกอ่านบนเครื่องของ Engine ไม่ใช่ใน container ที่สั่ง | เหมือนสั่งช่างให้ยกของจาก "ห้อง 5" ช่างไปห้อง 5 ของอาคารช่าง ไม่ใช่ห้อง 5 ในร้านเรา |
| `group_add` (เพิ่มกลุ่มให้ user ใน container) | ค่าใน compose ที่ให้ทุก process ใน container อยู่ในกลุ่มเพิ่ม บทนี้ใช้ให้ user hermes อยู่กลุ่มเดียวกับเจ้าของ docker socket จึงเขียน socket ได้ | เหมือนเพิ่มชื่อพนักงานเข้าทีมที่มีสิทธิ์เปิดตู้รีโมต |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [terminal backend (ที่รันคำสั่งของ terminal tool)](43-terminal-local.md) (บท 43) · [backend local (ในบทเรียนนี้ = ใน container)](43-terminal-local.md) (บท 43) · [unix socket (gateway.sock)](21-first-boot.md) (บท 21) · [root / user / UID](15-exec-inspect.md) (บท 15) · [bind mount](13-volume-bind.md) (บท 13) · [compose override (ไฟล์ compose ซ้อน)](31-cli-to-loop.md) (บท 31) · [digest (@sha256:...)](09-run-site.md) (บท 09)
<!-- glossary:end -->
