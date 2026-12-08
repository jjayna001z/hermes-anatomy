# บท 18: อ่าน entrypoint, s6-overlay และ compose ของ hermes-agent

- Phase 1: พื้นฐาน Docker · anatomy: `docker` · shell: [CMD], [Container]
- issue #43 · PR #44 · หน้าเว็บ `site/lessons/18-read-entrypoint.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

> **ยืนยันบน Windows แล้วทุกขั้น** (ผู้เรียนรายงานว่าผ่าน 2026-12-08) · output ที่แสดงเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3 บน Linux, 2026-12-08) กับ image `nousresearch/hermes-agent:v0.23.6` (digest `0baca7f8`)
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก **แปะผลของทุก 📋 รวมในข้อความเดียว** หรือพิมพ์ "ผ่าน" · เปิด Docker Desktop ให้ Engine running ก่อน
> **ปลอดภัยกับของเดิมในเครื่อง:** ของที่สร้างชื่อขึ้นต้น `lesson18` (container `lesson18-boot-1`, volume `lesson18_data`, network `lesson18_default`) ลบด้วย `docker compose down -v` ใน `lab18` · ใช้ image ที่มีอยู่แล้ว (`pull_policy: never`) · ไม่แตะ container `hermes` เดิม · ไม่ใส่ API key · ไม่เปิด port · ไม่ mount docker socket · lab ใช้ named volume ไม่ใช่ `hermes-data` (stage2 สุ่ม `API_SERVER_KEY` ลง `.env`)
> **วิธีสอนแบบลงมือวางโค้ดเอง:** ขั้นที่ 3, 19, 26 ให้สร้าง/แก้ `compose.yaml` เองใน VS Code มีโค้ดตัวเต็ม + ส่วนที่เพิ่ม + คำอธิบายความต่าง และขั้นตรวจ (`docker compose config`) · ทุกขั้นมี diagram การทำงานของโปรแกรมในหน้าเว็บ (ข้อ 7 ของทุกขั้นใน notes นี้คือขั้นย่อยของ diagram: ใครเรียกใคร ทำอะไร และคำเปรียบเทียบ ร้านอาหาร = Docker, ไปรษณีย์ = GitHub)

## 1. เป้าหมาย

- อธิบายได้ว่าตอน container ของ Hermes เริ่ม ใครรันอะไร: `entrypoint-dispatch.sh` → s6-overlay `/init` → cont-init (`stage2-hook.sh`, `015-supervise-perms`, `02-reconcile-profiles`) → s6-rc service → `main-wrapper.sh` → `s6-setuidgid hermes`
- อ่านต้นไม้ process และสถานะ service ด้วย `ps` และ `s6-svstat` แล้วเห็นการเริ่มใหม่อัตโนมัติของ s6
- รู้ว่า `main-wrapper.sh` แยกทาง argument ยังไง และทำไมห้ามใช้ `--user` / ทับ entrypoint / `init: true`
- อ่าน `docker-compose.yml` กับ `docker-compose.windows.yml` ของ upstream และรู้ว่าอะไรใช้บน Windows ไม่ได้ (เตรียมบท 20)


## 2. ใครรันอะไร ตอน container เริ่ม
**entrypoint** (โปรแกรมแรกที่ Docker รันใน container) ของ Hermes ไม่ใช่ตัว Hermes เอง แต่เป็นสคริปต์เล็ก ๆ ที่ส่งต่อให้ **s6-overlay** (ชุดโปรแกรม init + supervisor: เป็น PID 1, รันสคริปต์เตรียมเครื่อง, เฝ้า service ให้เริ่มใหม่เมื่อล่ม) แล้วค่อยรันคำสั่งที่เราสั่งเป็นผู้ใช้ `hermes` บทนี้ส่องทั้งสายด้วย lab ที่**คุณเขียน compose.yaml เอง** 3 เวอร์ชัน
```text
docker compose up / run   (Windows CMD → Docker CLI → Docker Engine ใน WSL2)
    │  Path = entrypoint-dispatch.sh (Dockerfile:591)   Args = command ของ compose (แทน CMD [ ] :592)
    ▼
PID 1: entrypoint-dispatch.sh ── $$ = 1 ? ──ใช่ (ปกติ)──► exec /init main-wrapper.sh <args>      (:17, :26)
    │                          └──ไม่ใช่ (init: true, Fly, K8s)──► stage2-hook.sh แล้ว exec main-wrapper.sh (:29-33) ไม่มี s6
    ▼
/init (s6-overlay 3.2.3.0) ─ PID 1 กลายเป็น s6-svscan
    ├─ stage 2a  cont-init (root, เรียงชื่อ):  01-hermes-setup → stage2-hook.sh   (เขียน /opt/data)
    │                                          015-supervise-perms                  (สิทธิ์ของ supervise/)
    │                                          02-reconcile-profiles → hermes_cli.container_boot
    ├─ stage 2b  s6-rc longrun:  main-hermes (sleep infinity) · dashboard (ถ้า HERMES_DASHBOARD=1)
    │                            profile-gateways (s6-svscan เป็น hermes → gateway-)
    └─ stage 2c  main program:   main-wrapper.sh <args>  ──► ไม่มี args → hermes
                                                         ──► args[0] ขึ้นต้น "-" → hermes <args>
                                                         ──► args[0] เป็นโปรแกรมบน PATH → รันตรง ๆ
                                                         ──► อื่น ๆ → hermes <args>
                                    ทุกทางผ่าน drop() = s6-setuidgid hermes (UID 10000)
main program จบ → stage 3 ปิด service ทั้งหมด → container จบด้วย exit code ของโปรแกรม
```

| ไฟล์ใน upstream | อยู่ใน image ที่ | รันเมื่อ / โดย | รันเป็น | ทำอะไร |
|---|---|---|---|---|
| `docker/entrypoint-dispatch.sh` | `/opt/hermes/docker/` (`Dockerfile:528`) | ทุกครั้ง · Docker (ENTRYPOINT `:591`) | root | เช็ก PID 1 แล้วเลือกทาง s6 หรือ fallback |
| s6-overlay `/init` | `/init`, `/command/`, `/package/` (`:136-163`) | ทาง PID 1 · dispatch `exec` | root | stage 1-3: เตรียม `/run`, cont-init, s6-rc, main program, ปิดเครื่อง |
| `docker/stage2-hook.sh` | ผ่าน `/etc/cont-init.d/01-hermes-setup` (`:478-481`) | ทุกบูต · cont-init | root (ลดสิทธิ์บางคำสั่งด้วย `as_hermes`) | กัน `--user`, remap UID, docker socket, chown, seed ไฟล์, API_SERVER_KEY, migrate, skills |
| `docker/cont-init.d/015-supervise-perms` | `/etc/cont-init.d/` (`:482`) | ทุกบูต · cont-init | root | ให้กลุ่ม hermes อ่าน/สั่ง service ได้ |
| `docker/cont-init.d/02-reconcile-profiles` | `/etc/cont-init.d/` (`:483`) | ทุกบูต · cont-init | root → hermes (`s6-setuidgid` ที่ `:37`) | สร้างช่อง gateway ต่อ profile จาก `/opt/data/profiles` ลง `/run/hermes-service` |
| `docker/s6-rc.d/*` | `/etc/s6-overlay/s6-rc.d/` (`:468`) | หลัง cont-init · s6-rc | ตาม run script | 3 service แบบ longrun: `main-hermes`, `dashboard`, `profile-gateways` |
| `docker/main-wrapper.sh` | `/opt/hermes/docker/` | main program ของ `/init` หรือ fallback | root → hermes | แยกทาง argument แล้ว `s6-setuidgid hermes` |
| `docker/entrypoint.sh`, `docker/tini-shim.sh` | `/opt/hermes/docker/`, `/usr/bin/tini` (`:175`) | เฉพาะระบบเก่าที่ทับ entrypoint | root | ทางผ่านเพื่อเข้ากันได้ย้อนหลัง (deprecated) |
### main-wrapper.sh แยกทาง argument ยังไง

| สิ่งที่พิมพ์หลังชื่อ service / image | บรรทัด | ผลจริง | กล่องที่ลอง |
|---|---|---|---|
| (ไม่มี) | `main-wrapper.sh:79-81` | `hermes` (โหมดแชต) | ไม่ได้ลอง (ต้องมี API key บท 22) |
| ขึ้นต้นด้วย `-` เช่น `--version` | `:86-87`, `:97` | `hermes --version` | 6 |
| ชื่อโปรแกรมบน PATH เช่น `id`, `sleep`, `bash` | `:89-91` | รันโปรแกรมนั้นตรง ๆ | 5, 8 |
| คำอื่น เช่น `gateway run`, `chat -q "hi"` | `:97` | `hermes gateway run` | บท 21 |
ทุกทางผ่าน `drop()` (`:31`) = ถ้ายังเป็น root ให้ใส่ `s6-setuidgid hermes` ข้างหน้า → โปรแกรมของเรารันเป็น UID 10000 เสมอ (กล่อง 5) ต่างจาก `docker compose exec` ที่ได้ root เพราะไม่ผ่าน wrapper (บท 15)
### compose ของ upstream 2 ไฟล์ เทียบกับที่เราจะใช้

| หัวข้อ | `docker-compose.yml` (Linux/macOS) | `docker-compose.windows.yml` | บท 20 ของเรา (แผน) |
|---|---|---|---|
| image | `build: .` + `image: hermes-agent` (`:31-32`) | `nousresearch/hermes-agent:latest` (`:14`) | image ทางการที่ล็อก digest v0.23.6 (README) |
| network | `network_mode: host` (`:35`) | ไม่มี (Docker Desktop ไม่รองรับ `:5`) | bridge ปกติ + `ports:` เฉพาะ `127.0.0.1` (บท 14) |
| ข้อมูล | `~/.hermes:/opt/data` (`:37`) | `${USERPROFILE}/.hermes:/opt/data` (`:18`) | `D:\hermes-learn\hermes-data:/opt/data` |
| UID | `HERMES_UID=${HERMES_UID:-10000}` (`:39-40`) | `HERMES_UID=10000` (= ค่าเดิม ไม่มีผล) | ไม่ต้องตั้ง (Windows ไม่สนเจ้าของไฟล์แบบ Linux) |
| gateway | `command: ["gateway", "run"]` (`:61`) | เหมือนกัน | เหมือนกัน (บท 21) |
| dashboard | container แยก `--host 127.0.0.1` (`:76`) ใช้ได้เพราะ host network | `--host 0.0.0.0 --insecure` + `127.0.0.1:9119:9119` (`:36-38`) **ใช้ไม่ได้: exit 78** | บท 25 (ต้องมี auth provider) |
### จุดที่ docs/คอมเมนต์ขัดกับโค้ด (ถือโค้ดเป็นหลัก)

- `docker-compose.yml:18-20` คอมเมนต์บอก ENTRYPOINT คือ `["/init", "/opt/hermes/docker/main-wrapper.sh"]` แต่ `Dockerfile:591` คือ `entrypoint-dispatch.sh` (ซึ่งค่อย `exec /init main-wrapper.sh` ที่ `:26` เมื่อเป็น PID 1) = คอมเมนต์ตกรุ่น (กล่อง 32)
- `docker-compose.windows.yml:38` ใช้ `--insecure` แต่ `hermes_cli/subcommands/dashboard.py:20-25` บอก DEPRECATED / NO-OP และ `hermes_cli/web_server.py:1039-1047` ไม่ยกเว้น auth · **ผลจริงจาก cloud:** `Refusing to bind dashboard to 0.0.0.0 ...` exit 78 (กล่อง 33)
- docs `docker.md:78` บอกว่าเมื่อ CMD เป็น `gateway run` ตัว main program เป็นแค่ heartbeat ส่วน gateway จริงรันใต้ s6 · **ยังไม่ยืนยัน** (ยังไม่ได้รัน gateway เพราะต้องมี API key) จะยืนยันในบท 21/60

**Docker สองความหมาย:** บทนี้คือ (ก) Hermes รันอยู่ใน Docker · `stage2-hook.sh:118-172` มีโค้ดของ (ข) ด้วย: ถ้ามีคน mount `/var/run/docker.sock` เข้ามา stage2 จะเพิ่มผู้ใช้ hermes เข้ากลุ่มของ socket เพื่อให้ Hermes สั่ง Docker ของเครื่องได้ (ใช้ Docker เป็น terminal backend) · **ความเสี่ยง:** ใครสั่ง docker.sock ได้ = สั่ง Docker Engine ได้ทั้งหมด สร้าง container ที่ mount ดิสก์ทั้งเครื่องได้ เทียบเท่า root ของเครื่อง · บทนี้และบท 20 **ไม่ mount** socket · อธิบายเต็มในบท 44


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/18-read-entrypoint.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b46`) · แต่ละ node มี `role` (บทบาทในคำเปรียบเทียบ) แต่ละขั้นย่อยมี `label` (ทำอะไร), `simple` (ภาษาง่าย), `analogy` (คำเปรียบเทียบ), `explain` (รายละเอียดเทคนิค ถ้ามี) และ `payload` (ของจริงที่ส่งต่อ)

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| Path / Args | string / list | ENTRYPOINT + argument ที่ Engine รัน | Dockerfile:591-592 + command: | Docker Engine | PID 1 | ไม่มี |
| $$ | int | PID ของ dispatch (1 = ทาง s6) | kernel | entrypoint-dispatch.sh:17 | ไม่มี | ไม่มี |
| S6_LOGGING / S6_CMD_USE_TERMINAL | env | ถ้ามีจอ (-it) ส่ง log ของ service ไป /run/uncaught-logs | entrypoint-dispatch.sh:22-25 | s6-overlay | /run/uncaught-logs/current | ไม่มี |
| /etc/cont-init.d/* | สคริปต์ | เตรียมเครื่องตอนบูต เรียงชื่อ | Dockerfile:478-483 | /init | /etc/cont-init.d/ | ไม่มี (ใน image) |
| /etc/s6-overlay/s6-rc.d/<svc>/{type,run,finish} | สคริปต์ | นิยาม service ที่ s6 เฝ้า | Dockerfile:468 | s6-rc | /run/service/<svc> (ตอนรัน) | ไม่มี |
| supervise/status | binary | สถานะ up/down, pid, exit code | s6-supervise | s6-svstat | /run/service/<svc>/supervise/ | ไม่มี (tmpfs) |
| HERMES_DASHBOARD | env | 1/true/yes = เปิด dashboard | compose.yaml v2 | dashboard/run:9, finish:30 | env | compose.yaml ใน lab18 |
| HERMES_DASHBOARD_HOST / _PORT | env | ค่าเริ่มต้น 0.0.0.0 / 9119 | compose.yaml v2 | dashboard/run:28-29 | env | compose.yaml |
| HERMES_UID / HERMES_GID (PUID/PGID) | int 1-65534 | เปลี่ยน UID ของผู้ใช้ hermes | compose | stage2-hook.sh:104-116 | /etc/passwd | ไม่ต้องตั้งบน Windows |
| .env | KEY=VALUE (0600) | ความลับ รวม API_SERVER_KEY ที่สุ่มตอนบูตแรก | stage2-hook.sh:425, :478-510 | Hermes (override=True) | /opt/data/.env | บท 20: D:\hermes-learn\hermes-data\.env (ห้าม commit/แปะ) |
| config.yaml, SOUL.md | YAML / Markdown | ค่าตั้งและบุคลิกตั้งต้น | stage2-hook.sh:426-427 | Hermes | /opt/data/ | บท 20: hermes-data\ |
| skills/ | โฟลเดอร์ | 44 skill ที่มากับ image | stage2-hook.sh:775-778 | Hermes | /opt/data/skills/ | บท 52 |
| logs/container-boot.log | ข้อความ | profile=default prior_state=None action=registered ... ต่อบูต | 02-reconcile-profiles | ผู้เรียน | /opt/data/logs/ | บท 24 |
| logs/gateways/default/current | ข้อความ | log ของ gateway (s6-log หมุนไฟล์ 10×1MB) | s6-log ใต้ profile-gateways | ผู้เรียน | /opt/data/logs/gateways/default/ | บท 24 |
| /run/hermes-service/gateway-default | โฟลเดอร์ service | ช่อง gateway ของ profile default (down จนกว่าจะสั่ง) | 02-reconcile-profiles:31-37 | s6-svscan (hermes) | /run/hermes-service/ | ไม่มี (tmpfs) |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `Dockerfile:591-592` ENTRYPOINT/CMD · `:65-70` เลิก tini · `:136-163` ติดตั้ง s6-overlay 3.2.3.0 · `:175` tini shim · `:415` `USER root` + `:426-429` เหตุผลที่เริ่มเป็น root · `:468` s6-rc.d · `:478-483` cont-init.d · `:528`
- `docker/entrypoint-dispatch.sh:17`, `:22-25`, `:26`, `:29-33`
- `docker/main-wrapper.sh:23-28`, `:31` (`drop()`), `:40-59`, `:65`, `:79-81`, `:86-94`, `:97`
- `docker/stage2-hook.sh:24` (`as_hermes()`), `:49-74`, `:104-116`, `:147-172`, `:228-255`, `:350-364`, `:412-427` (`seed_one()`), `:454-510`, `:630-643`, `:775-778`, `:799`
- `docker/s6-rc.d/main-hermes/run:27` · `dashboard/run:9-20`, `:28-29`, `:53-54` · `dashboard/finish:25-28`, `:30-40` · `profile-gateways/run:18-22`
- `docker/cont-init.d/015-supervise-perms:75` · `02-reconcile-profiles:25`, `:36-37`
- `docker-compose.yml:18-20`, `:35`, `:37`, `:61`, `:76` · `docker-compose.windows.yml:18`, `:38`
- `hermes_cli/subcommands/dashboard.py:20-25` · `hermes_cli/web_server.py:1039-1047`
- docs `website/docs/user-guide/docker.md:445`, `:519`, `:532`, `:752-762`, `:786`, `:807`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้นยืนยันบน Windows แล้ว · CMD ธรรมดา (Win+R → `cmd`) · เปิด Docker Desktop ให้ Engine running ก่อน · ขั้นที่ 3-30 อยู่ที่ `D:\hermes-learn\hermes-docker\lab18` · ขั้นที่ 12-18 เป็น [Container] · ขั้นที่ 31 ย้ายไป `D:\hermes-learn\hermes-anatomy` แล้วขั้นที่ 32-46 อยู่ที่นั่น

#### ขั้นที่ 1: สร้างโฟลเดอร์ทดลอง

1. **ทำไปเพื่ออะไร:** มีที่วาง `compose.yaml` ของบทนี้ แยกจาก repo บทเรียนและจาก compose จริงที่จะเขียนในบท 20
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-docker\lab18
   ```
4. **อธิบาย:** `mkdir` = make directory (สร้างโฟลเดอร์) · `D:\hermes-learn\hermes-docker` สร้างไว้แล้วในบท 02 · `lab18` = โฟลเดอร์ย่อยใหม่ · **ไม่สร้างใน repo** เพราะไฟล์นี้คุณพิมพ์เอง ถ้าอยู่ใน repo `git status` จะฟ้องว่ามีไฟล์แปลก · เปลี่ยนอะไร: มีโฟลเดอร์ว่างใหม่ 1 อัน
5. **ผลที่ควรเห็น:** ไม่มี output (CMD เงียบ = สำเร็จ) · เช็กด้วย `dir D:\hermes-learn\hermes-docker` ต้องเห็นบรรทัด `<DIR>          lab18`
6. **ถ้า error:** `A subdirectory or file D:\hermes-learn\hermes-docker\lab18 already exists.` = มีอยู่แล้ว ใช้ต่อได้เลย · `The system cannot find the path specified.` = ยังไม่มี `D:\hermes-learn\hermes-docker` ย้อนบท 02 · undo: `rmdir D:\hermes-learn\hermes-docker\lab18` (ลบได้เฉพาะตอนโฟลเดอร์ว่าง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe)** (CMD อ่านคำสั่ง): CMD อ่านบรรทัดที่คุณพิมพ์ แยกว่าเป็นคำสั่ง mkdir กับ path ปลายทาง · *เปรียบเทียบ:* พนักงานที่เคาน์เตอร์ฟังออร์เดอร์ แล้วจดว่า "ขอลิ้นชักใหม่ชื่อ lab18"
   - ② **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (Windows สร้างโฟลเดอร์บน D:): CMD ขอให้ Windows สร้างโฟลเดอร์ว่างบนไดรฟ์ D: (ยังไม่เกี่ยวกับ Docker) · *เปรียบเทียบ:* ช่างทำลิ้นชักใหม่ใส่ตู้เอกสารบนโต๊ะคุณ

#### ขั้นที่ 2: เข้าโฟลเดอร์ทดลอง

1. **ทำไปเพื่ออะไร:** `docker compose` อ่าน `compose.yaml` จากโฟลเดอร์ปัจจุบัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker\lab18
   ```
4. **อธิบาย:** `cd` = เปลี่ยนโฟลเดอร์ · `/d` = เปลี่ยนไดรฟ์ด้วย (ถ้าตอนนี้อยู่ C:) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่าง CMD นี้
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-docker\lab18>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ทำกล่อง 1
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker\lab18
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker\lab18** (CMD จำโฟลเดอร์ปัจจุบัน): CMD จำว่าตอนนี้อยู่โฟลเดอร์ lab18 คำสั่งต่อ ๆ ไปในหน้าต่างนี้จะเริ่มที่นี่ (compose จะหา compose.yaml ที่นี่) · *เปรียบเทียบ:* เหมือนเดินไปยืนหน้าลิ้นชัก lab18 ใครถามหาเอกสารก็หยิบจากลิ้นชักนี้ก่อน

#### ขั้นที่ 3: สร้าง compose.yaml (v1) ด้วย VS Code

1. **ทำไปเพื่ออะไร:** เขียนไฟล์ compose ที่รัน image ของ Hermes ด้วย ENTRYPOINT เดิม แต่สั่ง `sleep infinity` ให้ container ค้างไว้ส่องข้างใน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   code compose.yaml
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab18\compose.yaml` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```yaml
   # lab18: ดู Hermes บูตผ่าน entrypoint-dispatch.sh และ s6-overlay
   # ไฟล์ทดลองของบท 18 ไม่ใช่ compose ใช้งานจริง (บท 20 จะเขียนอันจริง)
   name: lesson18

   services:
     boot:
       image: nousresearch/hermes-agent:latest
       pull_policy: never
       command: ["sleep", "infinity"]
       volumes:
         - data:/opt/data

   volumes:
     data:
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# ...` | คอมเมนต์ (บรรทัดที่ขึ้นต้นด้วย `#` compose ไม่อ่าน) บอกว่าไฟล์นี้คืออะไร | ไม่มี |
   | 3 | `name: lesson18` | ชื่อ project ทุกอย่างที่สร้างขึ้นต้นด้วย `lesson18`: container `lesson18-boot-1`, volume `lesson18_data`, network `lesson18_default` ลบทีเดียวด้วย `down -v` โดยไม่แตะของอื่น | ไม่มี (ของ Docker) |
   | 5-6 | `services: / boot:` | มี service เดียวชื่อ `boot` ใช้ในคำสั่ง `run boot`, `exec boot`, `logs boot` | upstream ใช้ชื่อ `gateway` (`docker-compose.yml:30`) |
   | 7 | `image: nousresearch/hermes-agent:latest` | image ที่มีในเครื่องแล้ว (บท 17 กล่อง 18-19 เทียบ digest กับ v0.23.6) ไม่ได้ build เอง | ENTRYPOINT ของ image = `entrypoint-dispatch.sh` (`Dockerfile:591`) เราไม่ทับ |
   | 8 | `pull_policy: never` | ห้ามดาวน์โหลด ถ้าไม่มี image ในเครื่องจะ error ทันที (กัน 1.16 GB โดยไม่ตั้งใจ) | ไม่มี |
   | 9 | `command: ["sleep", "infinity"]` | ทับ `CMD [ ]` ของ image กลายเป็น argument ของ dispatch · `sleep infinity` = รอไปเรื่อย ๆ ทำให้ container ไม่จบ เราจึงเข้าไปส่องได้ | `main-wrapper.sh:89-91`: `sleep` เป็นโปรแกรมบน PATH → รันตรง ๆ เป็นผู้ใช้ `hermes` |
   | 10-11 | `volumes: / - data:/opt/data` | named volume ชื่อ `data` ไปวางที่ `/opt/data` ใน container | `/opt/data` = `HERMES_HOME` (`Dockerfile:503`, `VOLUME` `:557`) stage2 จะเขียนไฟล์ตั้งต้นลงที่นี่ |
   | 13-14 | `volumes: / data:` | ประกาศ named volume (compose เติมชื่อ project ให้เป็น `lesson18_data`) | ไม่มี |

4. **อธิบาย:** `code <ชื่อไฟล์>` = เปิดไฟล์ใน VS Code (บท 03) ไฟล์ยังไม่มี VS Code จะเปิดแท็บว่างชื่อ `compose.yaml` · **วางเนื้อไฟล์ด้านล่างทั้งหมด** (กดปุ่ม copy ทั้งไฟล์ หรือเลือกเองแล้ว Ctrl+C) แล้ว **Ctrl+S** เพื่อบันทึก · YAML ใช้ช่องว่างเยื้อง ห้ามใช้ Tab (VS Code ใส่ช่องว่างให้เอง) · ตารางใต้ไฟล์อธิบายทีละบรรทัด · เปลี่ยนอะไร: มีไฟล์ `D:\hermes-learn\hermes-docker\lab18\compose.yaml`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บ `compose.yaml` · หลัง Ctrl+S จุดกลมบนแท็บหายไป · ขั้นถัดไปตรวจว่าวางถูก
6. **ถ้า error:** `'code' is not recognized` = เปิดหน้าต่าง CMD ใหม่ หรือย้อนบท 03 · VS Code ถาม Trust this folder? = กด Yes (โฟลเดอร์ของคุณเอง) · เผลอบันทึกเป็น `compose.yaml.txt` = `dir` จะเห็นชื่อผิด ใช้ `ren compose.yaml.txt compose.yaml` · undo: `del compose.yaml`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab18\compose.yaml
   - ① **CMD (cmd.exe) → VS Code** (เปิด VS Code): CMD เรียกโปรแกรม VS Code พร้อมบอกชื่อไฟล์ compose.yaml ที่จะเปิด · *เปรียบเทียบ:* เหมือนบอกเลขาว่า "เปิดกระดาษเปล่าแผ่นชื่อ compose.yaml ให้หน่อย"
   - ② **VS Code → lab18\compose.yaml** (วางโค้ดแล้ว Ctrl+S): คุณวางโค้ดแล้วกด Ctrl+S VS Code เขียนไฟล์ลงดิสก์ D: · *เปรียบเทียบ:* เขียนใบสั่งงานเสร็จแล้วเก็บลงลิ้นชัก

#### ขั้นที่ 4: ตรวจว่าวางถูก

1. **ทำไปเพื่ออะไร:** ให้ compose อ่านไฟล์แล้วพิมพ์ฉบับเต็มกลับมา ถ้าวางผิด (เยื้องผิด, พิมพ์ผิด) จะ error ตรงนี้ก่อนสร้างอะไรจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose config
   ```
4. **อธิบาย:** `config` = อ่าน `compose.yaml` ตรวจรูปแบบ แล้วพิมพ์ฉบับที่ compose เข้าใจ (เรียงหัวข้อใหม่ เติมค่าที่ไม่ได้เขียน เช่น network `default`, ชื่อจริงของ volume `lesson18_data`) · **ยังไม่สร้างอะไรเลย** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud ต้องมี `name: lesson18`, `pull_policy: never`, `target: /opt/data` และ `name: lesson18_data`
   ```text
   name: lesson18
   services:
     boot:
       command:
         - sleep
         - infinity
       image: nousresearch/hermes-agent:latest
       networks:
         default: null
       pull_policy: never
       volumes:
         - type: volume
           source: data
           target: /opt/data
           volume: {}
   networks:
     default:
       name: lesson18_default
   volumes:
     data:
       name: lesson18_data
   ```
6. **ถ้า error:** `yaml: line N: ...` = เยื้องผิดที่บรรทัด N เทียบกับไฟล์ในกล่อง 3 (ต้องเว้น 2 ช่องต่อชั้น) · `no configuration file provided: not found` = อยู่ผิดโฟลเดอร์ หรือไฟล์ชื่อไม่ใช่ `compose.yaml` (ใช้ `dir` ดู) · `services.boot additional properties 'xxx' not allowed` = พิมพ์ชื่อหัวข้อผิด เช่น `comand`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → lab18\compose.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (เรียก docker compose): CMD เรียก docker.exe ซึ่งส่งงานต่อให้ส่วนเสริม compose · *เปรียบเทียบ:* ลูกค้าถามที่เคาน์เตอร์ว่า "ใบสั่งงานผมเขียนถูกไหม" แล้วเคาน์เตอร์ส่งต่อให้ผู้จัดการ
   - ② **docker compose (CLI) → lab18\compose.yaml** (อ่าน compose.yaml): compose เปิด compose.yaml ในโฟลเดอร์ปัจจุบัน แปลง YAML เป็นโครงข้อมูล และเติมค่า default · *เปรียบเทียบ:* ผู้จัดการอ่านใบสั่งงานทีละบรรทัด เติมช่องที่ลูกค้าไม่ได้กรอกด้วยค่ามาตรฐาน
   - ③ **docker compose (CLI) → CMD (cmd.exe)** (พิมพ์ฉบับเต็ม): compose พิมพ์ฉบับเต็มกลับมาที่ CMD โดยไม่คุยกับ Engine เลย (ไม่สร้างอะไร) · *เปรียบเทียบ:* ผู้จัดการคืนใบสั่งงานฉบับเรียบร้อยให้ดู ยังไม่ส่งเข้าครัว

#### ขั้นที่ 5: บูต Hermes ครั้งแรกแล้วถาม id 📋

1. **ทำไปเพื่ออะไร:** ดูการบูตเต็ม ๆ หนึ่งรอบ แล้วพิสูจน์ว่าคำสั่งที่ส่งไปรันเป็นผู้ใช้ `hermes` (UID 10000) ไม่ใช่ root
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose run --rm boot id
   ```
4. **อธิบาย:** `run boot` = สร้าง container ใหม่จาก service `boot` · `id` (คำสั่ง Linux บอกว่าเราเป็นใคร) **แทนที่** `command` ในไฟล์ · ENTRYPOINT ยังเป็น `entrypoint-dispatch.sh` เหมือนเดิม · `--rm` = จบแล้วลบ container ทิ้ง · ครั้งแรกนี้ compose สร้าง volume `lesson18_data` และ network ให้ด้วย · ใช้เวลา 10-30 วินาทีเพราะบูต s6 ทั้งชุด · ลำดับที่เห็นใน output อธิบายในหัวข้อ 2 และ diagram ใต้กล่องนี้ · เปลี่ยนอะไร: มี volume `lesson18_data` (มีไฟล์ตั้งต้นของ Hermes) และ network `lesson18_default`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัดรายชื่อ skill 44 บรรทัด `+ ...` ออก) บรรทัดสำคัญคือบรรทัด `uid=` ท้ายสุดก่อน s6 เริ่มปิด
   ```text
    Volume lesson18_data Created
    Network lesson18_default Created
    Container lesson18-boot-run-de9d6d2517e2 Created
   /package/admin/s6-overlay/libexec/preinit: info: container permissions: uid=0 (root), euid=0, gid=0 (root), egid=0
   s6-rc: info: service s6rc-oneshot-runner: starting
   s6-rc: info: service fix-attrs: starting
   s6-rc: info: service legacy-cont-init: starting
   cont-init: info: running /etc/cont-init.d/01-hermes-setup
   [stage2] Generated API_SERVER_KEY for the loopback gateway api_server
   [stage2] dependency environment: base
   [stage2] collected 0 unused dependency generations
   {"state": "owed", "pending_before": [], "installed": [], "owed": ["live catalog"], "elapsed_ms": 3179}
   [stage2] Warning: default plugins not settled; continuing
   Syncing bundled skills into ~/.hermes/skills/ ...
   Done: 44 new, 0 updated, 0 unchanged. 44 total bundled.
   [stage2] Using pinned Chromium binary: /opt/hermes/tools/chromium-1254/chrome-linux64/chrome
   [stage2] Setup complete; starting user services
   cont-init: info: /etc/cont-init.d/01-hermes-setup exited 0
   cont-init: info: running /etc/cont-init.d/015-supervise-perms
   [supervise-perms] static s6-rc services: supervise/ readable/controllable by group hermes
   cont-init: info: /etc/cont-init.d/015-supervise-perms exited 0
   cont-init: info: running /etc/cont-init.d/02-reconcile-profiles
   reconcile: profile=default prior_state=None action=registered
   cont-init: info: /etc/cont-init.d/02-reconcile-profiles exited 0
   s6-rc: info: service legacy-cont-init successfully started
   s6-rc: info: service profile-gateways: starting
   s6-rc: info: service main-hermes: starting
   s6-rc: info: service dashboard: starting
   s6-rc: info: service dashboard successfully started
   s6-rc: info: service main-hermes successfully started
   s6-rc: info: service profile-gateways successfully started
   s6-rc: info: service legacy-services: starting
   s6-rc: info: service legacy-services successfully started
   uid=10000(hermes) gid=10000(hermes) groups=10000(hermes)
   s6-rc: info: service legacy-services: stopping
   ...
   s6-rc: warning: service s6rc-oneshot-runner is marked as essential, not stopping it
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `pull access denied` หรือ `No such image: nousresearch/hermes-agent:latest` = เครื่องไม่มี image นี้ (`pull_policy: never` ห้ามดาวน์โหลด) เช็ก `docker images nousresearch/hermes-agent` (บท 17 กล่อง 18) **อย่า pull เอง** (1.16 GB) บอก Claude ก่อน · `open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.` = Docker Desktop ยังไม่เปิด รอ Engine running แล้วเช็ก `docker version` ต้องเห็นทั้ง Client และ Server · ค้างเกิน 2 นาที = กด Ctrl+C แล้วแปะ 20 บรรทัดสุดท้าย · undo: `docker compose down -v` (ลบ volume `lesson18_data` และ network ของบทนี้เท่านั้น)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → entrypoint-dispatch.sh → /init (s6-overlay) → cont-init.d → stage2-hook.sh → volume lesson18_data (/opt/data) → s6-rc services → main-wrapper.sh → โปรแกรม (เป็น hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง run): CMD ส่งคำสั่งที่คุณพิมพ์ให้ docker compose ซึ่งเปิดอ่าน compose.yaml ว่าต้องใช้ image และ volume ไหน · *เปรียบเทียบ:* เหมือนลูกค้าสั่งที่เคาน์เตอร์ แล้วผู้จัดการเปิดใบสั่งงานดูว่าต้องเตรียมอะไร
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ขอสร้าง container): docker compose ส่งคำขอ "สร้าง container" ข้ามจาก Windows ไปหา Docker Engine ที่อยู่ใน WSL2 · *เปรียบเทียบ:* ผู้จัดการส่งใบออร์เดอร์เข้าครัวกลางที่อยู่อีกตึก
   - ③ **Docker Engine (WSL2) → entrypoint-dispatch.sh** (เริ่ม process แรก = PID 1): Engine เตรียม container เสร็จ แล้วปลุกโปรแกรมตัวแรก entrypoint-dispatch.sh ขึ้นมาเป็น PID 1 · *เปรียบเทียบ:* ครัวเปิดไฟร้าน แล้วเรียกพนักงานเปิดร้านคนแรกเข้างาน
   - ④ **entrypoint-dispatch.sh → /init (s6-overlay)** (exec /init): dispatch เห็นว่าตัวเองเป็น PID 1 จึงยกตำแหน่งให้ /init ของ s6-overlay (exec = กลายร่าง ไม่ได้สร้างโปรแกรมใหม่) · *เปรียบเทียบ:* พนักงานเปิดร้านส่งกุญแจให้หัวหน้ากะ แล้วหัวหน้ากะยืนที่เดิมแทนเลย
   - ⑤ **/init (s6-overlay) → cont-init.d → stage2-hook.sh** (รัน /etc/cont-init.d/* ตามลำดับชื่อ): /init รันสคริปต์เตรียมระบบใน /etc/cont-init.d ทีละไฟล์ตามลำดับชื่อ ตัวหลักคือ stage2-hook.sh (สิทธิ์ root) · *เปรียบเทียบ:* หัวหน้ากะเปิดแฟ้มขั้นตอนเตรียมร้าน แล้วให้ทีมจัดร้านทำทีละข้อ
   - ⑥ **cont-init.d → stage2-hook.sh → volume lesson18_data (/opt/data)** (เขียนไฟล์ตั้งต้นลง /opt/data): stage2 สร้างโฟลเดอร์และไฟล์ตั้งต้นใน /opt/data (config, SOUL.md, .env, skills) เฉพาะที่ยังไม่มี · *เปรียบเทียบ:* ทีมจัดร้านขนของเข้าโกดังครั้งแรก ถ้ามีของอยู่แล้วก็ไม่ทับ
   - ⑦ **cont-init.d → stage2-hook.sh → s6-rc services** (เริ่ม service ของ s6-rc): เตรียมเสร็จ /init ให้ s6-rc เปิด service ประจำทั้งหมด (gateway, main-hermes, dashboard) · *เปรียบเทียบ:* หัวหน้ากะติดป้ายตำแหน่งงานแล้วให้พนักงานประจำแต่ละจุดเข้าประจำที่
   - ⑧ **s6-rc services → main-wrapper.sh** (exec main program): s6 เรียก main-wrapper.sh พร้อมคำสั่งที่คุณพิมพ์ (ที่นี่คือ id) ในฐานะ "งานหลัก" ของ container · *เปรียบเทียบ:* หัวหน้ากะยื่นออร์เดอร์ของคุณให้พนักงานคัดแยก
   - ⑨ **main-wrapper.sh → โปรแกรม (เป็น hermes)** (แยกทาง: id เป็นโปรแกรม → ลดสิทธิ์): main-wrapper ดูว่า id เป็นโปรแกรมทั่วไป จึงลดสิทธิ์จาก root เป็นผู้ใช้ hermes แล้วรันมัน · *เปรียบเทียบ:* พนักงานคัดแยกถอดชุดผู้จัดการออก ใส่ป้ายชื่อพนักงานธรรมดา hermes ก่อนลงมือทำ
   - ⑩ **โปรแกรม (เป็น hermes) → CMD (cmd.exe)** (ผลกลับ แล้ว container จบ): โปรแกรมพิมพ์ผลกลับมาที่ CMD พอโปรแกรมหลักจบ s6 ปิดทุก service และ --rm ลบ container ทิ้ง (volume ยังอยู่) · *เปรียบเทียบ:* ส่งอาหารให้ลูกค้าแล้วปิดร้าน รื้อร้านทิ้ง แต่ของในโกดังยังอยู่ครบ

#### ขั้นที่ 6: ส่ง option ของ hermes ผ่าน run 📋

1. **ทำไปเพื่ออะไร:** ดูทางที่สองของ main-wrapper: คำที่ขึ้นต้นด้วย `-` ถูกส่งให้โปรแกรม `hermes` และเช็กว่า image ตรงกับ commit ที่ปักหมุด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose run --rm boot --version
   ```
4. **อธิบาย:** `--version` อยู่**หลัง**ชื่อ service จึงเป็นของ container ไม่ใช่ของ compose · main-wrapper เห็นว่าขึ้นต้นด้วย `-` (`main-wrapper.sh:86-87`) จึงไม่ถือเป็นชื่อโปรแกรม แล้วรัน `hermes --version` (`:97`) · บูตรอบสอง: stage2 **ไม่**สุ่ม API_SERVER_KEY ใหม่และ skill เป็น `0 new` เพราะไฟล์มีแล้ว (ทำเฉพาะบูตแรก) · เปลี่ยนอะไร: ไม่เปลี่ยน (container ลบเอง)
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัด log ของ s6 ออก) บรรทัดแรกต้องมี `v0.23.6` และ `upstream a6d60eda` = ตรงกับ submodule ที่ปักหมุด
   ```text
   Done: 0 new, 0 updated, 44 unchanged. 44 total bundled.
   ...
   Hermes Agent v0.23.6 (2026.9.24) · upstream a6d60eda
   Install directory: /opt/hermes
   Install method: docker
   Python: 3.14.9
   OpenAI SDK: 2.54.0
   ```
   📋 แปะผลนี้
6. **ถ้า error:** เห็นเวอร์ชันอื่น (ไม่ใช่ v0.23.6) = `latest` ในเครื่องเป็นคนละรุ่นกับที่ปักหมุด ทำต่อได้ แต่แปะบรรทัดนี้กลับมาให้ Claude · `unknown flag: --version` = พิมพ์ `--version` ไว้ก่อน `boot` (compose แย่งไป) ต้องอยู่หลังชื่อ service
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → /init (s6-overlay) → main-wrapper.sh → hermes (Python CLI)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง run พร้อม --version): CMD ส่งคำสั่ง run ให้ compose ซึ่งเก็บ --version (คำหลังชื่อ service) ไว้เป็น argument ของ container · *เปรียบเทียบ:* ลูกค้าสั่งเมนูพร้อมโน้ตแนบ "ขอดูเลขรุ่นของพ่อครัว"
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (สร้าง container): compose ขอ Engine สร้าง container ใหม่ ENTRYPOINT เดิม แต่ argument เป็น --version · *เปรียบเทียบ:* ผู้จัดการส่งออร์เดอร์เข้าครัวพร้อมโน้ตแนบเดิม
   - ③ **Docker Engine (WSL2) → /init (s6-overlay)** (dispatch → /init บูตเหมือนกล่อง 5): container บูตแบบเดียวกับขั้น 5: dispatch → /init → เตรียมร้าน (รอบนี้ไม่ทับไฟล์เดิม) · *เปรียบเทียบ:* ร้านเปิดตามขั้นตอนเดิม ของในโกดังมีแล้วจึงไม่ขนซ้ำ
   - ④ **/init (s6-overlay) → main-wrapper.sh** (main-wrapper.sh --version): s6 ส่ง --version ให้ main-wrapper ซึ่งเห็นว่าขึ้นต้นด้วย - จึงรู้ว่าเป็น option ของ hermes · *เปรียบเทียบ:* พนักงานคัดแยกอ่านโน้ตแล้วรู้ว่าเป็นคำถามถึงพ่อครัว Hermes
   - ⑤ **main-wrapper.sh → hermes (Python CLI)** (hermes --version (เป็น hermes)): main-wrapper ลดสิทธิ์เป็น hermes แล้วรัน hermes --version ซึ่งอ่าน install-stamp.json แล้วพิมพ์เวอร์ชัน · *เปรียบเทียบ:* พ่อครัว Hermes ดูใบรับรองติดผนังแล้วตอบเลขรุ่น
   - ⑥ **hermes (Python CLI) → CMD (cmd.exe)** (จบ → container ถูกลบ): hermes จบด้วย exit 0 = container จบ, s6 ปิดร้าน, --rm ลบ container และ CMD ได้คำตอบ · *เปรียบเทียบ:* ได้คำตอบแล้วปิดร้านทันที

#### ขั้นที่ 7: ลอง --user แล้วถูกปฏิเสธ (ตั้งใจให้ error) 📋

1. **ทำไปเพื่ออะไร:** เห็นด่านกันของ Hermes: ห้ามบังคับ UID ด้วย `--user` เพราะ bootstrap ต้องเริ่มเป็น root
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose run --rm --user 1000 boot id
   ```
4. **อธิบาย:** `--user 1000` = ให้ container เริ่มเป็น UID 1000 แทน root (วิธีเก่าที่คนใช้ให้ไฟล์เป็นของตัวเอง) · ด่านแรก `stage2-hook.sh:49-74` พิมพ์ `[stage2] ERROR` แล้ว exit 1 (s6 ไปต่อ) · ด่านสอง `main-wrapper.sh:40-59` ปฏิเสธอีกครั้งแล้ว exit 1 · วิธีที่ถูกคือ `HERMES_UID`/`HERMES_GID` (หรือ `PUID`/`PGID`) ที่ stage2 ใช้ `usermod` (`:104-116`) · **บน Windows ไม่ต้องตั้ง** เพราะ bind mount จาก D: ผ่าน Docker Desktop ไม่สนเจ้าของไฟล์แบบ Linux · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัดบางบรรทัด) · หลังจบพิมพ์ `echo %ERRORLEVEL%` ต้องได้ `1`
   ```text
   /package/admin/s6-overlay/libexec/preinit: info: container permissions: uid=1000 (), euid=0, gid=0 (root), egid=0
   ...
   cont-init: info: running /etc/cont-init.d/01-hermes-setup
   [stage2] ERROR: container started with --user 1000 (an arbitrary, non-hermes UID).
   ...
   cont-init: info: /etc/cont-init.d/01-hermes-setup exited 1
   ...
   cont-init: info: /etc/cont-init.d/02-reconcile-profiles exited 1
   s6-rc: info: service legacy-services successfully started
   [hermes] ERROR: container started with --user 1000 (an arbitrary, non-hermes UID) — not supported.
   
   To make container-written files match your HOST user, don't use --user.
   Start as root (the default) and pass your host UID/GID instead:
   
       docker run -e HERMES_UID=$(id -u) -e HERMES_GID=$(id -g) ...
   ...
   s6-rc: warning: service s6rc-oneshot-runner is marked as essential, not stopping it
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ได้ `uid=1000` แทน error = image ไม่ใช่รุ่น s6 (ไม่ใช่ v0.23.6) แปะผลกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → /init (s6-overlay) → cont-init.d → stage2-hook.sh → main-wrapper.sh
   - ① **CMD (cmd.exe) → docker compose (CLI)** (run พร้อม --user): CMD ส่งคำสั่งที่มี --user 1000 ให้ compose (อยู่ก่อนชื่อ service จึงเป็น option ของ compose) · *เปรียบเทียบ:* ลูกค้าขอว่า "ให้พนักงานบัตรเลข 1000 เปิดร้านแทนผู้จัดการ"
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (สร้าง container ที่ User=1000): compose ขอ Engine สร้าง container ที่เริ่มด้วยผู้ใช้ 1000 แทน root · *เปรียบเทียบ:* ครัวกลางส่งพนักงานบัตร 1000 ไปเปิดร้าน ไม่ให้กุญแจผู้จัดการ
   - ③ **Docker Engine (WSL2) → /init (s6-overlay)** (preinit เห็น uid=1000): /init ของ s6 บูตขึ้นมาแล้วรายงานว่าได้สิทธิ์ uid=1000 · *เปรียบเทียบ:* หัวหน้ากะเช็กบัตรแล้วจดว่า "วันนี้คนเปิดร้านถือบัตร 1000"
   - ④ **/init (s6-overlay) → cont-init.d → stage2-hook.sh** (stage2 ด่านแรกปฏิเสธ): stage2 ตรวจแล้วปฏิเสธ: ไม่ใช่ root และไม่ใช่ hermes จึงเตรียมร้านไม่ได้ (exit 1) · *เปรียบเทียบ:* ทีมจัดร้านบอกว่า "บัตรนี้เปิดโกดังไม่ได้" แล้ววางมือ
   - ⑤ **cont-init.d → stage2-hook.sh → main-wrapper.sh** (main-wrapper ด่านสองปฏิเสธ): main-wrapper ปฏิเสธซ้ำ พร้อมข้อความแนะนำให้ใช้ HERMES_UID / PUID แทน · *เปรียบเทียบ:* พนักงานคัดแยกก็ไม่รับออร์เดอร์ แล้วบอกวิธีที่ถูก
   - ⑥ **main-wrapper.sh → CMD (cmd.exe)** (exit 1): container จบด้วย exit 1 โดยไม่ได้รัน id เลย CMD เห็นข้อความ error · *เปรียบเทียบ:* ร้านไม่ได้เปิด ลูกค้าได้ใบแจ้งเหตุผลกลับไป

#### ขั้นที่ 8: เปิด container ค้างไว้

1. **ทำไปเพื่ออะไร:** รัน service `boot` เบื้องหลังด้วย `sleep infinity` เพื่อเข้าไปส่อง process และไฟล์
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** `up` = สร้างและเริ่ม container ตามไฟล์ · `-d` = เบื้องหลัง (บท 11) · ไม่มีคำต่อท้าย จึงใช้ `command: ["sleep", "infinity"]` จากไฟล์ · volume และ network มีแล้วจากกล่อง 5 · **อย่า `run` ซ้ำระหว่างที่ตัวนี้รัน** (docs `docker.md:519` เตือนว่า 2 container ไม่ควรใช้ข้อมูลชุดเดียวกันพร้อมกัน) · เปลี่ยนอะไร: มี container `lesson18-boot-1` สถานะ Up
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
    Container lesson18-boot-1 Creating
    Container lesson18-boot-1 Created
    Container lesson18-boot-1 Starting
    Container lesson18-boot-1 Started
   ```
6. **ถ้า error:** `Error ... port is already allocated` ไม่ควรเกิด (ไฟล์นี้ไม่มี `ports:`) · undo: `docker compose down` (กล่อง 30 ใช้ `-v` เพื่อลบ volume ด้วย)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → entrypoint-dispatch.sh → /init (s6-overlay) → main-wrapper.sh → โปรแกรม (เป็น hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (up -d): CMD ส่ง up -d ให้ compose ซึ่งอ่าน compose.yaml v1 · *เปรียบเทียบ:* ลูกค้าสั่งว่า "เปิดร้านทิ้งไว้เลย"
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (สร้าง + start): compose ขอ Engine สร้างและเริ่ม container โดยต่อ volume lesson18_data เดิม · *เปรียบเทียบ:* ครัวกลางเปิดร้านใหม่ แล้วต่อประตูเข้าโกดังเดิมที่มีของอยู่แล้ว
   - ③ **Docker Engine (WSL2) → entrypoint-dispatch.sh** (PID 1 = dispatch): Engine ปลุก entrypoint-dispatch.sh เป็น PID 1 เหมือนขั้น 5 · *เปรียบเทียบ:* พนักงานเปิดร้านคนแรกเข้างาน
   - ④ **entrypoint-dispatch.sh → /init (s6-overlay)** (exec /init): dispatch exec ไปเป็น /init ซึ่งเตรียมร้านและเปิด service ประจำ · *เปรียบเทียบ:* ส่งกุญแจให้หัวหน้ากะ หัวหน้ากะจัดร้านและเรียกพนักงานประจำจุด
   - ⑤ **/init (s6-overlay) → main-wrapper.sh** (main program): s6 ส่ง sleep infinity (command ในไฟล์) ให้ main-wrapper เป็นงานหลัก · *เปรียบเทียบ:* หัวหน้ากะยื่นงานหลักว่า "นั่งรอไปเรื่อย ๆ"
   - ⑥ **main-wrapper.sh → โปรแกรม (เป็น hermes)** (sleep infinity เป็น hermes): main-wrapper ลดสิทธิ์เป็น hermes แล้วรัน sleep infinity ซึ่งไม่จบ container จึงอยู่ต่อ · *เปรียบเทียบ:* มีพนักงานนั่งเฝ้าร้านตลอด ร้านจึงไม่ปิด เราเข้าไปส่องได้

#### ขั้นที่ 9: อ่าน log การบูต 📋

1. **ทำไปเพื่ออะไร:** เห็นลำดับการบูตของ s6-overlay ครบ: preinit → cont-init ทีละไฟล์ → service → main program
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose logs boot
   ```
4. **อธิบาย:** `logs boot` = stdout/stderr ที่ process ใน container พิมพ์ (บท 11) · รอ ~30 วินาทีหลังกล่อง 8 ก่อนรัน · อ่านตามลำดับ: (1) `preinit` = s6 เช็กสิทธิ์ (2) `s6-rc ... legacy-cont-init` = เริ่มรันไฟล์ใน `/etc/cont-init.d/` ตามลำดับชื่อ `01-` `015-` `02-` (3) บรรทัด `[stage2]` มาจาก `stage2-hook.sh` (4) `reconcile:` มาจาก `hermes_cli.container_boot` (5) `profile-gateways`, `main-hermes`, `dashboard` = service ใน `/etc/s6-overlay/s6-rc.d/` (6) `legacy-services successfully started` = พร้อม แล้วจึงรัน main program · `dashboard successfully started` ไม่ได้แปลว่า dashboard ทำงาน (กล่อง 16) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ทุกบรรทัดขึ้นต้นด้วย `boot-1  | ` ตัดออกให้อ่านง่าย) · บูตรอบนี้ไม่มี `Generated API_SERVER_KEY` และ skill เป็น `0 new` เพราะ volume มีไฟล์แล้ว
   ```text
   /package/admin/s6-overlay/libexec/preinit: info: container permissions: uid=0 (root), euid=0, gid=0 (root), egid=0
   s6-rc: info: service s6rc-oneshot-runner: starting
   s6-rc: info: service fix-attrs: starting
   s6-rc: info: service legacy-cont-init: starting
   cont-init: info: running /etc/cont-init.d/01-hermes-setup
   [stage2] dependency environment: base
   [stage2] collected 0 unused dependency generations
   ...
   Done: 0 new, 0 updated, 44 unchanged. 44 total bundled.
   [stage2] Using pinned Chromium binary: /opt/hermes/tools/chromium-1254/chrome-linux64/chrome
   [stage2] Setup complete; starting user services
   cont-init: info: /etc/cont-init.d/01-hermes-setup exited 0
   cont-init: info: running /etc/cont-init.d/015-supervise-perms
   [supervise-perms] static s6-rc services: supervise/ readable/controllable by group hermes
   cont-init: info: /etc/cont-init.d/015-supervise-perms exited 0
   cont-init: info: running /etc/cont-init.d/02-reconcile-profiles
   reconcile: profile=default prior_state=None action=registered
   cont-init: info: /etc/cont-init.d/02-reconcile-profiles exited 0
   s6-rc: info: service legacy-cont-init successfully started
   s6-rc: info: service profile-gateways: starting
   s6-rc: info: service main-hermes: starting
   s6-rc: info: service dashboard: starting
   s6-rc: info: service dashboard successfully started
   s6-rc: info: service main-hermes successfully started
   s6-rc: info: service profile-gateways successfully started
   s6-rc: info: service legacy-services: starting
   s6-rc: info: service legacy-services successfully started
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มี log = container ไม่ได้รัน ดู `docker compose ps` · มีบรรทัด `Warning: default plugins not settled` = ปกติ (ไม่มี catalog ออนไลน์ให้ติดตั้ง) ไม่ใช่ error
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** process ทั้งต้นใน container → log ของ container → Docker Engine (WSL2) → CMD (cmd.exe) → docker compose (CLI)
   - ① **process ทั้งต้นใน container → log ของ container** (process พิมพ์ stdout/stderr): ทุก process ใน container พิมพ์ข้อความออก stdout ของ PID 1 (s6 รวบให้) · *เปรียบเทียบ:* พนักงานทุกคนเขียนรายงานใส่สมุดเล่มเดียวกัน
   - ② **log ของ container → Docker Engine (WSL2)** (Engine เก็บ log): Docker Engine เก็บข้อความเหล่านั้นไว้เป็น log ของ container (อยู่ในดิสก์ของ WSL2 ไม่ใช่ volume) · *เปรียบเทียบ:* ครัวกลางเก็บสมุดบันทึกของร้านไว้ที่สำนักงานใหญ่
   - ③ **CMD (cmd.exe) → docker compose (CLI)** (logs boot): CMD ส่ง logs boot ให้ compose เพื่อขอ log ของ service boot · *เปรียบเทียบ:* คุณขอที่เคาน์เตอร์ว่า "ขอดูสมุดบันทึกของร้าน boot"
   - ④ **Docker Engine (WSL2) → CMD (cmd.exe)** (ส่ง log กลับมาพิมพ์): Engine ส่ง log กลับมา compose เติม boot-1 | หน้าทุกบรรทัดแล้วพิมพ์ใน CMD · *เปรียบเทียบ:* สำนักงานใหญ่ถ่ายเอกสารสมุดส่งมา ประทับชื่อร้านทุกหน้า

#### ขั้นที่ 10: ดูต้นไม้ process 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าใครเป็น PID 1 ใครเฝ้าใคร และ process ไหนรันเป็น root / hermes
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose exec boot ps -eo pid,ppid,user,args
   ```
4. **อธิบาย:** `exec boot` = รันคำสั่งเพิ่มใน container ที่รันอยู่ (บท 15 ได้ root) · `ps` = แสดง process · `-e` = ทุกตัว · `-o pid,ppid,user,args` = เลือกคอลัมน์: หมายเลข, หมายเลขของพ่อ (ใครสร้าง), ผู้ใช้, คำสั่งเต็ม · อ่าน: PID 1 = `s6-svscan` (เกิดจาก `/init`) · `s6-supervise <ชื่อ>` = ตัวเฝ้าแต่ละ service · `main-hermes` มีลูก `sleep infinity` (root) ตาม `s6-rc.d/main-hermes/run:27` · `profile-gateways` มีลูก `s6-svscan /run/hermes-service` เป็น **hermes** (`profile-gateways/run:22`) ซึ่งเฝ้า `gateway-default` อีกชั้น · `dashboard` **ไม่มีลูก** = ไม่ได้รัน · PID 17 `rc.init ... main-wrapper.sh sleep infinity` = main program และลูกของมัน `sleep infinity` เป็น **hermes** = command ของเรา · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (เลข PID บนเครื่องคุณจะต่าง)
   ```text
       PID    PPID USER     COMMAND
         1       0 root     /package/admin/s6/command/s6-svscan -d4 -- /run/service
        17       1 root     /bin/sh -e /run/s6/basedir/scripts/rc.init top /opt/hermes/docker/main-wrapper.sh sleep infinity
        18       1 root     s6-supervise s6-linux-init-shutdownd
        19      18 root     /package/admin/s6-linux-init/command/s6-linux-init-shutdownd -d3 -c /run/s6/basedir -g 3000 -C -B
        28       1 root     s6-supervise main-hermes
        29       1 root     s6-supervise s6rc-oneshot-runner
        30       1 root     s6-supervise profile-gateways
        31       1 root     s6-supervise dashboard
        32       1 root     s6-supervise s6rc-fdholder
        38      29 root     /package/admin/s6/command/s6-ipcserverd -1 -- ... s6-rc-oneshot-run -l ../.. --
       147      28 root     sleep infinity
       148      30 hermes   s6-svscan /run/hermes-service
       156     148 hermes   s6-supervise gateway-default
       157     148 hermes   s6-supervise gateway-default/log
       158     157 hermes   s6-log 1 n10 s1000000 T /opt/data/logs/gateways/default
       180      17 hermes   sleep infinity
       184       0 root     ps -eo pid,ppid,user,args
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `service "boot" is not running` = ยังไม่ได้ทำกล่อง 8 · `ps: not found` ไม่ควรเกิดกับ image นี้ (มี `/usr/bin/ps`) แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → ps (root, exec) → /proc ของ container
   - ① **CMD (cmd.exe) → docker compose (CLI)** (exec ps): CMD ส่ง exec boot ps ... ให้ compose (คำหลัง boot คือคำสั่งที่จะรันใน container) · *เปรียบเทียบ:* คุณขอส่งผู้ตรวจไปนับพนักงานในร้านที่เปิดอยู่
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ขอ exec): compose ขอ Engine เปิด process ใหม่ใน container เดิม เป็น root ไม่ผ่าน ENTRYPOINT และ s6 · *เปรียบเทียบ:* ผู้ตรวจเข้าทางประตูหลัง ไม่ผ่านหัวหน้ากะ
   - ③ **Docker Engine (WSL2) → ps (root, exec)** (ps เกิดเป็น PPID 0): ps เกิดขึ้นใน container โดยมี PPID 0 (ไม่ใช่ลูกของ s6) · *เปรียบเทียบ:* ผู้ตรวจไม่อยู่ในผังพนักงาน เพราะมาจากข้างนอก
   - ④ **ps (root, exec) → /proc ของ container** (อ่าน /proc/*): ps อ่าน /proc เพื่อรู้ว่ามี process อะไรบ้าง ใครเป็นลูกใคร แล้วพิมพ์ต้นไม้กลับ CMD · *เปรียบเทียบ:* ผู้ตรวจอ่านบอร์ดรายชื่อหลังร้าน แล้วส่งผังว่าใครดูแลใครกลับมา

#### ขั้นที่ 11: เข้า shell ใน container

1. **ทำไปเพื่ออะไร:** ทำกล่อง 12-17 ข้างใน container ทีละคำสั่ง (เหมือนบท 15)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose exec boot sh
   ```
4. **อธิบาย:** `sh` = shell ของ Linux · **เข้าแล้ว** prompt เปลี่ยนเป็น `# ` (`#` = root) และคำสั่งต่อจากนี้รันข้างใน container ป้ายกล่องเป็น [Container] · โฟลเดอร์เริ่มต้น = `/opt/hermes` (WORKDIR `Dockerfile:181`) · **ออก** ด้วย `exit` (กล่อง 18) หรือ Ctrl+D · ใน [Container] ใช้ `ls` ไม่ใช่ `dir`, path ใช้ `/` ไม่ใช่ `\` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** prompt เป็น `# ` (ไม่มีชื่อโฟลเดอร์ เพราะ sh ของ Debian เป็นแบบเรียบ)
6. **ถ้า error:** `service "boot" is not running` = ทำกล่อง 8 ก่อน · เผลอปิดหน้าต่าง = ไม่เป็นไร container ยังรัน เปิด CMD ใหม่แล้วทำกล่อง 2 + 11
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → sh ใน container (root)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (exec sh): CMD ส่ง exec boot sh ให้ compose เพื่อขอ shell แบบโต้ตอบ (-it อัตโนมัติ) · *เปรียบเทียบ:* คุณขอกุญแจประตูหลังเพื่อเดินเข้าครัวเอง
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ต่อ stdin/stdout): Engine ต่อท่อแป้นพิมพ์และหน้าจอของ CMD เข้ากับ container · *เปรียบเทียบ:* ครัวกลางต่อสายโทรศัพท์จากเคาน์เตอร์เข้าห้องครัวโดยตรง
   - ③ **Docker Engine (WSL2) → sh ใน container (root)** (sh รันเป็น root ที่ /opt/hermes): sh เริ่มทำงานใน container เป็น root ที่ /opt/hermes พร้อมรับคำสั่ง (prompt #) · *เปรียบเทียบ:* คุณยืนอยู่ในครัวแล้ว สั่งอะไรก็ทำทันที

#### ขั้นที่ 12: ดูไฟล์ cont-init

1. **ทำไปเพื่ออะไร:** เห็นไฟล์ที่ `/init` รันตอนบูต และลำดับที่มาจากชื่อไฟล์
2. **เปิดที่ไหน:** [Container] อยู่ที่: `container lesson18-boot-1 · /opt/hermes` (เข้าด้วยกล่อง 11 `docker compose exec boot sh` ออกด้วย `exit`)
3. **คำสั่ง:**
   ```sh
   ls /etc/cont-init.d
   ```
4. **อธิบาย:** `ls` = แสดงรายชื่อไฟล์ (เหมือน `dir`) · s6-overlay รันทุกไฟล์ในโฟลเดอร์นี้ **เรียงตามชื่อ** `01-` → `015-` → `02-` (ตัวอักษรต่อตัวอักษร `015` มาก่อน `02`) · `01-hermes-setup` Dockerfile สร้างเอง (`:478-481`) อีกสองไฟล์ copy มาจาก `docker/cont-init.d/` (`:482-483`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
   01-hermes-setup
   015-supervise-perms
   02-reconcile-profiles
   ```
6. **ถ้า error:** `ls: not found` = ยังอยู่ใน CMD (prompt ไม่ใช่ `#`) ทำกล่อง 11 ก่อน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** sh ใน container (root) → /etc/cont-init.d (ใน image)
   - ① **sh ใน container (root) → /etc/cont-init.d (ใน image)** (อ่านรายชื่อไฟล์): sh รัน ls อ่านรายชื่อไฟล์ใน /etc/cont-init.d ซึ่งมากับ image (ไม่ได้อยู่ใน volume) · *เปรียบเทียบ:* เปิดแฟ้มขั้นตอนเตรียมร้านดูสารบัญ
   - ② **/etc/cont-init.d (ใน image) → sh ใน container (root)** (ผล): ได้รายชื่อเรียงตามชื่อ ซึ่งก็คือลำดับที่ /init จะรันตอนบูต · *เปรียบเทียบ:* สารบัญเรียงข้อ 01, 015, 02 = ลำดับงานก่อนเปิดร้าน

#### ขั้นที่ 13: เปิดดู 01-hermes-setup

1. **ทำไปเพื่ออะไร:** เห็นว่าไฟล์แรกเป็นแค่ทางผ่านไปที่ `stage2-hook.sh`
2. **เปิดที่ไหน:** [Container] อยู่ที่: `container lesson18-boot-1 · /opt/hermes` (เข้าด้วยกล่อง 11 `docker compose exec boot sh` ออกด้วย `exit`)
3. **คำสั่ง:**
   ```sh
   cat /etc/cont-init.d/01-hermes-setup
   ```
4. **อธิบาย:** `cat` = แสดงเนื้อไฟล์ (เหมือน `type`) · บรรทัด 1 `#!/command/with-contenv sh` = รันด้วย sh โดยเติม env ของ container กลับมา (`/init` ล้าง env ก่อนรัน cont-init) · บรรทัด 2 `exec .../stage2-hook.sh` = เอา process นี้ไปรัน stage2 · ของจริงอยู่ใน `docker/stage2-hook.sh` 799 บรรทัด (อ่านในกล่อง 34) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
   #!/command/with-contenv sh
   exec /opt/hermes/docker/stage2-hook.sh
   ```
6. **ถ้า error:** `No such file or directory` = พิมพ์ path ผิด (ตัวพิมพ์เล็ก-ใหญ่มีผลใน Linux)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** sh ใน container (root) → /etc/cont-init.d/01-hermes-setup → /opt/hermes/docker/stage2-hook.sh
   - ① **sh ใน container (root) → /etc/cont-init.d/01-hermes-setup** (อ่านไฟล์): sh รัน cat อ่านไฟล์ 01-hermes-setup ที่มีแค่ 2 บรรทัด · *เปรียบเทียบ:* เปิดใบปะหน้าแฟ้ม เห็นแค่ประโยคเดียว
   - ② **/etc/cont-init.d/01-hermes-setup → /opt/hermes/docker/stage2-hook.sh** (ตอนบูต: exec ไปที่ stage2): ไฟล์นั้น exec ไป stage2-hook.sh ซึ่งเป็นที่อยู่ของงานเตรียมระบบจริงทั้งหมด · *เปรียบเทียบ:* ใบปะหน้าเขียนว่า "ไปทำตามคู่มือเล่มใหญ่" งานจริงอยู่ในคู่มือ

#### ขั้นที่ 14: ดูรายชื่อ service ของ s6-rc

1. **ทำไปเพื่ออะไร:** รู้ว่า s6 เฝ้า service อะไรบ้างที่ image ประกาศไว้
2. **เปิดที่ไหน:** [Container] อยู่ที่: `container lesson18-boot-1 · /opt/hermes` (เข้าด้วยกล่อง 11 `docker compose exec boot sh` ออกด้วย `exit`)
3. **คำสั่ง:**
   ```sh
   ls /etc/s6-overlay/s6-rc.d/user/contents.d
   ```
4. **อธิบาย:** `/etc/s6-overlay/s6-rc.d/` = copy มาจาก `docker/s6-rc.d/` (`Dockerfile:468`) · bundle ชื่อ `user` คือชุดที่ s6-overlay เริ่มเอง สมาชิกคือไฟล์ว่างใน `contents.d/` · แต่ละ service มีโฟลเดอร์ของตัวเองที่มี `type` (`longrun` = รันยาว เฝ้าไว้) และ `run` (สคริปต์เริ่ม) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
   dashboard
   main-hermes
   profile-gateways
   ```
6. **ถ้า error:** ไม่มี error ที่คาด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** sh ใน container (root) → /etc/s6-overlay/s6-rc.d → /run/service (ตอนรัน)
   - ① **sh ใน container (root) → /etc/s6-overlay/s6-rc.d** (อ่าน bundle user): sh รัน ls อ่าน contents.d ของ bundle user ใน /etc/s6-overlay/s6-rc.d (ชื่อไฟล์ว่าง = รายชื่อ service) · *เปรียบเทียบ:* เปิดผังตำแหน่งงานดูว่ามีตำแหน่งอะไรบ้าง
   - ② **/etc/s6-overlay/s6-rc.d → /run/service (ตอนรัน)** (ตอนบูต s6-rc คอมไพล์เป็นโฟลเดอร์ service): ตอนบูต s6-rc แปลงผังนี้เป็นโฟลเดอร์ service ใน /run/service แต่ละตัวมี s6-supervise คอยเฝ้า · *เปรียบเทียบ:* ผังบนกระดาษกลายเป็นป้ายตำแหน่งจริง แต่ละตำแหน่งมีพี่เลี้ยงหนึ่งคน

#### ขั้นที่ 15: สถานะ service main-hermes

1. **ทำไปเพื่ออะไร:** ดูว่า s6 รายงาน service ที่รันอยู่ยังไง
2. **เปิดที่ไหน:** [Container] อยู่ที่: `container lesson18-boot-1 · /opt/hermes` (เข้าด้วยกล่อง 11 `docker compose exec boot sh` ออกด้วย `exit`)
3. **คำสั่ง:**
   ```sh
   /command/s6-svstat /run/service/main-hermes
   ```
4. **อธิบาย:** `s6-svstat` = ถาม s6-supervise ว่า service นี้สถานะอะไร · ต้องพิมพ์ path เต็ม `/command/...` เพราะ `/command` อยู่บน PATH เฉพาะ process ที่ s6 สร้าง ไม่ใช่ของ `exec` (docs `docker.md:445`) · `up (pid N) X seconds` = รันอยู่ · `main-hermes` แค่ `exec sleep infinity` (`s6-rc.d/main-hermes/run:27`) มีไว้ให้ bundle ไม่ว่าง (`:16-21`) **ไม่ใช่** ตัวที่รัน command ของเรา · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (pid และวินาทีจะต่าง)
   ```text
   up (pid 147 pgid 147) 36 seconds
   ```
6. **ถ้า error:** `s6-svstat: not found` = ลืม `/command/` ข้างหน้า
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** sh ใน container (root) → s6-supervise main-hermes → sleep infinity (root)
   - ① **sh ใน container (root) → s6-supervise main-hermes** (อ่าน supervise/status): sh รัน s6-svstat อ่านไฟล์สถานะของ s6-supervise ที่เฝ้า main-hermes · *เปรียบเทียบ:* ถามพี่เลี้ยงตำแหน่งหลักว่า "ลูกน้องเป็นยังไงบ้าง"
   - ② **s6-supervise main-hermes → sleep infinity (root)** (ลูกที่เฝ้าอยู่): s6-supervise ดูแลลูกที่ชื่อ sleep infinity อยู่ · *เปรียบเทียบ:* พี่เลี้ยงชี้ไปที่พนักงานที่นั่งเฝ้าร้าน
   - ③ **s6-supervise main-hermes → sh ใน container (root)** (ผล): ได้คำตอบ up พร้อม pid และเวลาที่ทำงานมา · *เปรียบเทียบ:* พี่เลี้ยงตอบว่า "ยังทำงานอยู่ มาได้ 36 วินาทีแล้ว"

#### ขั้นที่ 16: สถานะ service dashboard 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า dashboard ถูกประกาศไว้แต่ไม่ได้รัน เพราะไม่ได้ตั้ง `HERMES_DASHBOARD`
2. **เปิดที่ไหน:** [Container] อยู่ที่: `container lesson18-boot-1 · /opt/hermes` (เข้าด้วยกล่อง 11 `docker compose exec boot sh` ออกด้วย `exit`)
3. **คำสั่ง:**
   ```sh
   /command/s6-svstat /run/service/dashboard
   ```
4. **อธิบาย:** `down (exitcode 0)` = run script จบเองด้วย 0 · `dashboard/run:9-19` เช็ก `HERMES_DASHBOARD` ถ้าไม่ใช่ `1/true/yes` ก็ `exit 0` · แล้ว `dashboard/finish:30-40` ตอบ `125` = บอก s6 ว่า "ล้มถาวร ไม่ต้องเริ่มใหม่" · `normally up` = ตั้งใจให้รัน แต่ตอนนี้ down · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
   down (exitcode 0) 36 seconds, normally up, ready 36 seconds
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ได้ `up` = มีคนตั้ง `HERMES_DASHBOARD` ไว้แล้ว เช็กไฟล์กับกล่อง 3
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** s6-supervise dashboard → dashboard/run → dashboard/finish → sh ใน container (root)
   - ① **s6-supervise dashboard → dashboard/run** (ตอนบูต: รัน run script): ตอนบูต s6-supervise รันสคริปต์ dashboard/run ซึ่งเห็นว่าไม่มี HERMES_DASHBOARD จึงจบทันที (exit 0) · *เปรียบเทียบ:* พี่เลี้ยงเรียกพนักงานหน้าร้าน แต่ใบงานเขียนว่า "วันนี้ไม่เปิดหน้าร้าน" เลยกลับบ้าน
   - ② **dashboard/run → dashboard/finish** (จบแล้วรัน finish): พอ run จบ s6 รัน dashboard/finish ซึ่งตอบ 125 = อย่าเริ่มใหม่ · *เปรียบเทียบ:* ใบรายงานหลังเลิกงานเขียนว่า "ไม่ต้องเรียกกลับมา"
   - ③ **sh ใน container (root) → s6-supervise dashboard** (ถามสถานะ): sh ถามสถานะด้วย s6-svstat ได้คำตอบ down (exitcode 0) · *เปรียบเทียบ:* ถามพี่เลี้ยงหน้าร้าน ได้คำตอบว่า "วันนี้ไม่มีคนประจำ ตั้งใจแบบนั้น"

#### ขั้นที่ 17: ดูไฟล์ที่ stage2 สร้างใน /opt/data 📋

1. **ทำไปเพื่ออะไร:** เห็นรูปแบบข้อมูลของ `HERMES_HOME` หลังบูตครั้งแรก และสิทธิ์ของไฟล์ลับ
2. **เปิดที่ไหน:** [Container] อยู่ที่: `container lesson18-boot-1 · /opt/hermes` (เข้าด้วยกล่อง 11 `docker compose exec boot sh` ออกด้วย `exit`)
3. **คำสั่ง:**
   ```sh
   ls -la /opt/data
   ```
4. **อธิบาย:** `-l` = แบบยาว (สิทธิ์, เจ้าของ, ขนาด, วันที่) · `-a` = รวมไฟล์ที่ขึ้นต้นด้วยจุด (ซ่อน) เช่น `.env` · `-rw-------` ของ `.env` = เจ้าของ (hermes) อ่าน/เขียนได้คนเดียว เพราะมี `API_SERVER_KEY` ที่สุ่มไว้ (`stage2-hook.sh:425`, `:489-499`) **ห้าม `cat .env` แล้วแปะ** · `config.yaml` และ `SOUL.md` copy จาก image (`:426-427`) · เจ้าของทุกอย่างเป็น `hermes` เพราะ stage2 สร้างผ่าน `as_hermes` (`:24`, `:350`) · ในบท 20 โฟลเดอร์นี้จะเป็น `D:\hermes-learn\hermes-data` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัดบางแถว วันที่จะต่าง) · 📋 แปะเฉพาะชื่อไฟล์ + คอลัมน์แรก (สิทธิ์) ห้ามแปะเนื้อ `.env`
   ```text
   drwx------ 16 hermes hermes   4096 Dec  8 02:47 .
   -rw-------  1 hermes hermes  27388 Dec  8 02:47 .env
   -rw-r--r--  1 hermes hermes    668 Dec  8 02:47 SOUL.md
   drwxr-xr-x  2 hermes hermes   4096 Dec  8 02:47 backups
   drwxr-xr-x  3 hermes hermes   4096 Dec  8 02:47 cache
   -rw-r--r--  1 hermes hermes 133909 Dec  8 02:47 config.yaml
   drwxr-xr-x  2 hermes hermes   4096 Dec  8 02:47 cron
   drwxr-xr-x  3 hermes hermes   4096 Dec  8 02:47 logs
   drwxr-xr-x  2 hermes hermes   4096 Dec  8 02:47 memories
   drwxr-xr-x  2 hermes hermes   4096 Dec  8 02:47 sessions
   drwxr-xr-x 14 hermes hermes   4096 Dec  8 02:47 skills
   ...
   ```
   📋 แปะผลนี้
6. **ถ้า error:** เห็นแค่ไม่กี่ไฟล์ = ดูผิดที่ (`/opt/hermes` แทน `/opt/data`)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** /opt/hermes (image อ่านอย่างเดียว) → volume lesson18_data (/opt/data) → sh ใน container (root)
   - ① **/opt/hermes (image อ่านอย่างเดียว) → volume lesson18_data (/opt/data)** (บูตแรก: seed_one copy ไฟล์ตัวอย่าง): ตอนบูตแรก stage2 copy ไฟล์ตัวอย่างจาก /opt/hermes ใน image ไปไว้ใน volume (/opt/data) เฉพาะที่ยังไม่มี · *เปรียบเทียบ:* ทีมจัดร้านหยิบของตัวอย่างจากชุดแฟรนไชส์ไปวางในโกดังของเรา
   - ② **sh ใน container (root) → volume lesson18_data (/opt/data)** (ls -la /opt/data): sh รัน ls -la /opt/data ดูไฟล์ทั้งหมด สิทธิ์ และเจ้าของ · *เปรียบเทียบ:* คุณเปิดโกดังนับของ ดูว่าอะไรล็อกไว้ใครเป็นเจ้าของ

#### ขั้นที่ 18: ออกจาก container

1. **ทำไปเพื่ออะไร:** กลับไปที่ CMD บน Windows
2. **เปิดที่ไหน:** [Container] อยู่ที่: `container lesson18-boot-1 · /opt/hermes` (เข้าด้วยกล่อง 11 `docker compose exec boot sh` ออกด้วย `exit`)
3. **คำสั่ง:**
   ```sh
   exit
   ```
4. **อธิบาย:** `exit` = จบ shell `sh` ที่เปิดในกล่อง 11 · container **ยังรันอยู่** (เราแค่ปิด process `sh` ที่ exec เข้าไป ไม่ใช่ PID 1) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** prompt กลับเป็น `D:\hermes-learn\hermes-docker\lab18>`
6. **ถ้า error:** หน้าต่างปิดไปเลย = พิมพ์ exit สองครั้ง (ครั้งที่สองปิด CMD) เปิดใหม่แล้วทำกล่อง 2
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** sh ใน container (root) → Docker Engine (WSL2) → CMD (cmd.exe)
   - ① **sh ใน container (root) → Docker Engine (WSL2)** (sh จบ): คุณพิมพ์ exit sh จบ แล้ว Engine ตัดท่อที่ต่อกับ CMD · *เปรียบเทียบ:* เดินออกจากครัวทางประตูหลัง วางสายโทรศัพท์
   - ② **Docker Engine (WSL2) → CMD (cmd.exe)** (กลับ CMD): CMD กลับมาเป็น prompt ของ Windows container ยังทำงานต่อ · *เปรียบเทียบ:* คุณกลับมายืนที่เคาน์เตอร์ ร้านยังเปิดอยู่

#### ขั้นที่ 19: แก้ compose.yaml เป็น v2: เปิด dashboard

1. **ทำไปเพื่ออะไร:** ใส่ environment ให้ service `dashboard` ของ s6 รันจริง เพื่อดูการเฝ้าและเริ่มใหม่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   code compose.yaml
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab18\compose.yaml` (v2) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```yaml
   # lab18: ดู Hermes บูตผ่าน entrypoint-dispatch.sh และ s6-overlay
   # ไฟล์ทดลองของบท 18 ไม่ใช่ compose ใช้งานจริง (บท 20 จะเขียนอันจริง)
   name: lesson18

   services:
     boot:
       image: nousresearch/hermes-agent:latest
       pull_policy: never
       command: ["sleep", "infinity"]
       environment:
         HERMES_DASHBOARD: "1"
         HERMES_DASHBOARD_HOST: "127.0.0.1"
       volumes:
         - data:/opt/data

   volumes:
     data:
   ```

   **ส่วนที่เพิ่ม:**
   ```diff
         command: ["sleep", "infinity"]
   +     environment:
   +       HERMES_DASHBOARD: "1"
   +       HERMES_DASHBOARD_HOST: "127.0.0.1"
         volumes:
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** ต่างจาก v1: เพิ่มบล็อก `environment:` 3 บรรทัด (บรรทัด 10-12) ที่เหลือเหมือนเดิม · `HERMES_DASHBOARD: "1"` = สวิตช์ที่ `s6-rc.d/dashboard/run:9-10` อ่าน (ใส่ `"..."` เพราะ YAML จะตีความ `1` เป็นตัวเลข แต่ environment ต้องเป็นข้อความ) · `HERMES_DASHBOARD_HOST: "127.0.0.1"` = ให้ dashboard ฟังเฉพาะใน container (`dashboard/run:28` ค่าเริ่มต้น `0.0.0.0`) เพราะ bind `0.0.0.0` ต้องมี auth provider ไม่งั้นถูกปฏิเสธ exit 78 (`dashboard/finish:25-27`, ทดสอบจริงในหัวข้อ 2) · **ไม่มี `ports:`** เราไม่เปิดให้ Windows เข้า (เรื่อง port และ auth ของ dashboard อยู่บท 25)

4. **อธิบาย:** เปิดไฟล์เดิม **ลบเนื้อเดิมทั้งหมด (Ctrl+A) แล้ววางโค้ดตัวเต็มด้านล่างทับ** แล้ว Ctrl+S · หรือพิมพ์เพิ่มเฉพาะ 3 บรรทัดสีเขียวในบล็อก diff ให้ตรงตำแหน่ง · เปลี่ยนอะไร: ไฟล์ `compose.yaml` (container ยังเป็นค่าเก่าจนกว่าจะ `up -d` ในกล่อง 21)
5. **ผลที่ควรเห็น:** แท็บไม่มีจุดกลม (บันทึกแล้ว) · ตรวจในกล่องถัดไป
6. **ถ้า error:** วางทับแล้วเหลือของเดิมค้าง = ลืม Ctrl+A ก่อนวาง · undo: วางโค้ด v1 จากกล่อง 3 กลับ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab18\compose.yaml
   - ① **CMD (cmd.exe) → VS Code** (เปิดไฟล์เดิม): CMD เรียก VS Code เปิด compose.yaml ไฟล์เดิม · *เปรียบเทียบ:* หยิบใบสั่งงานเดิมขึ้นมาแก้
   - ② **VS Code → lab18\compose.yaml** (บันทึก v2): คุณเพิ่ม environment 3 บรรทัดแล้ว Ctrl+S VS Code เขียนทับไฟล์บน D: · *เปรียบเทียบ:* เติมข้อความในใบสั่งงานว่า "วันนี้เปิดหน้าร้านด้วย" แล้วเก็บลงลิ้นชัก

#### ขั้นที่ 20: ตรวจ v2

1. **ทำไปเพื่ออะไร:** ยืนยันว่า compose อ่าน environment ใหม่ได้ก่อนสร้าง container ใหม่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose config
   ```
4. **อธิบาย:** เหมือนกล่อง 4 · ต้องเห็นหัวข้อ `environment:` ใต้ `boot` (compose เอา `"..."` รอบ `127.0.0.1` ออกเพราะเป็นข้อความอยู่แล้ว แต่ `"1"` ยังมีเพื่อไม่ให้กลายเป็นตัวเลข) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ส่วนบน)
   ```text
   name: lesson18
   services:
     boot:
       command:
         - sleep
         - infinity
       environment:
         HERMES_DASHBOARD: "1"
         HERMES_DASHBOARD_HOST: 127.0.0.1
       image: nousresearch/hermes-agent:latest
       networks:
         default: null
       pull_policy: never
       volumes:
         ...(เหมือนเดิม)
   ```
6. **ถ้า error:** `environment must be a mapping` หรือ `yaml: line 11` = เยื้อง `HERMES_...` ไม่ลึกกว่า `environment:` (ต้อง 6 ช่อง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** docker compose (CLI) → lab18\compose.yaml → CMD (cmd.exe)
   - ① **docker compose (CLI) → lab18\compose.yaml** (อ่าน v2): compose อ่าน compose.yaml v2 แล้วรวม environment ใหม่เข้าโครงข้อมูล · *เปรียบเทียบ:* ผู้จัดการอ่านใบสั่งงานฉบับแก้
   - ② **docker compose (CLI) → CMD (cmd.exe)** (พิมพ์ฉบับเต็ม): compose พิมพ์ฉบับเต็มกลับ CMD (ยังไม่แตะ container) · *เปรียบเทียบ:* ผู้จัดการคืนใบสั่งงานฉบับเรียบร้อยให้ตรวจ ยังไม่ส่งเข้าครัว

#### ขั้นที่ 21: สร้าง container ใหม่ตาม v2

1. **ทำไปเพื่ออะไร:** ให้ container ได้ environment ใหม่ (ค่า environment เปลี่ยนใน container ที่รันอยู่ไม่ได้ ต้องสร้างใหม่)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** compose เห็นว่า config ต่างจาก container เดิม จึง `Recreate` = หยุด (s6 ปิด service ทั้งหมด) → ลบ → สร้างใหม่ · volume `lesson18_data` เดิมยังอยู่ ข้อมูลไม่หาย · เปลี่ยนอะไร: container `lesson18-boot-1` ตัวใหม่ที่มี `HERMES_DASHBOARD=1`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · รอ ~30 วินาทีก่อนกล่องถัดไป (dashboard ต้องบูตเสร็จ)
   ```text
    Container lesson18-boot-1 Recreate
    Container lesson18-boot-1 Recreated
    Container lesson18-boot-1 Starting
    Container lesson18-boot-1 Started
   ```
6. **ถ้า error:** `Running` แทน `Recreate` = ยังไม่ได้บันทึกไฟล์ (Ctrl+S) ย้อนกล่อง 19
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → /init (s6-overlay) → s6-supervise dashboard
   - ① **CMD (cmd.exe) → docker compose (CLI)** (up -d): CMD ส่ง up -d ให้ compose ซึ่งเทียบ config ใหม่กับ container ที่รันอยู่ แล้วเจอว่าต่างกัน · *เปรียบเทียบ:* ผู้จัดการเทียบใบสั่งงานใหม่กับร้านที่เปิดอยู่ แล้วเห็นว่าต้องจัดร้านใหม่
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (Recreate): compose ขอ Engine หยุดตัวเก่า (s6 ปิดทุก service) แล้วสร้างตัวใหม่พร้อม env ใหม่ · *เปรียบเทียบ:* ปิดร้านเดิมอย่างเรียบร้อย แล้วเปิดร้านใหม่ตามใบสั่งงานล่าสุด
   - ③ **Docker Engine (WSL2) → /init (s6-overlay)** (บูตใหม่): container ใหม่บูต dispatch → /init → เตรียมร้าน (ไม่ทับไฟล์ใน volume) · *เปรียบเทียบ:* ร้านใหม่เปิดตามขั้นตอนเดิม ของในโกดังยังเหมือนเดิม
   - ④ **/init (s6-overlay) → s6-supervise dashboard** (service dashboard เริ่ม): s6 เริ่ม service dashboard รอบนี้ run script ผ่านเงื่อนไข HERMES_DASHBOARD · *เปรียบเทียบ:* พี่เลี้ยงหน้าร้านเห็นใบงาน "วันนี้เปิดหน้าร้าน" จึงเรียกพนักงานเข้าประจำ

#### ขั้นที่ 22: ดูว่า dashboard รันแล้ว 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า s6 เฝ้า dashboard อยู่และจด PID ไว้เทียบกับกล่อง 25
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose exec boot /command/s6-svstat /run/service/dashboard
   ```
4. **อธิบาย:** รันจาก CMD โดยตรงก็ได้ ไม่ต้องเข้า shell (`exec boot <คำสั่ง>`) · `up (pid N)` = มี process dashboard · **จดเลข pid ไว้** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (pid จะต่าง)
   ```text
   up (pid 146 pgid 146) 34 seconds
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `down (exitcode 78)` = dashboard ปฏิเสธ bind (ลืมบรรทัด `HERMES_DASHBOARD_HOST`) ดูกล่อง 19 · `down (exitcode 0)` = `HERMES_DASHBOARD` ไม่ใช่ `"1"` เช็กกล่อง 20
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Docker Engine (WSL2) → s6-supervise dashboard → hermes dashboard (เป็น hermes)
   - ① **CMD (cmd.exe) → Docker Engine (WSL2)** (exec s6-svstat): CMD ใช้ compose exec ส่งคำสั่ง s6-svstat เข้าไปรันใน container ผ่าน Engine · *เปรียบเทียบ:* คุณโทรเข้าร้านถามพี่เลี้ยงหน้าร้าน
   - ② **s6-supervise dashboard → hermes dashboard (เป็น hermes)** (run script รัน dashboard): s6-supervise รัน dashboard/run ซึ่งลดสิทธิ์เป็น hermes แล้ว exec hermes dashboard · *เปรียบเทียบ:* พี่เลี้ยงส่งพนักงานติดป้าย hermes ไปยืนหน้าร้าน
   - ③ **s6-supervise dashboard → CMD (cmd.exe)** (สถานะ): ได้สถานะ up พร้อม pid ของ dashboard กลับมาที่ CMD · *เปรียบเทียบ:* พี่เลี้ยงตอบว่า "พนักงานบัตรเลข 146 ยืนหน้าร้านอยู่"

#### ขั้นที่ 23: ดู log ของ dashboard

1. **ทำไปเพื่ออะไร:** เห็นว่า output ของ service ที่ s6 เฝ้าไหลเข้า `docker compose logs` ด้วย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose logs --tail 4 boot
   ```
4. **อธิบาย:** `--tail 4` = เอาแค่ 4 บรรทัดท้าย · `HERMES_DASHBOARD_READY port=9119` = dashboard พร้อมรับ request ที่ `127.0.0.1:9119` **ใน container** (จาก Windows เปิดไม่ได้ เพราะไม่มี `ports:` และฟังแค่ loopback ของ container บท 14) · บรรทัด `install out of sync (pnpm ...)` เป็นคำเตือนของ image ไม่กระทบบทนี้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัด `boot-1  | ` ออก)
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   → Using web dist from HERMES_WEB_DIST: /opt/hermes/hermes_cli/web_dist
   HERMES_DASHBOARD_READY port=9119
     Hermes Web UI → http://127.0.0.1:9119
   ```
6. **ถ้า error:** ไม่เห็น `HERMES_DASHBOARD_READY` = รออีก 30 วินาทีแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** hermes dashboard → s6-supervise dashboard → log ของ container → CMD (cmd.exe)
   - ① **hermes dashboard → s6-supervise dashboard** (พิมพ์ stdout): hermes dashboard พิมพ์ข้อความออก stdout ของตัวเอง · *เปรียบเทียบ:* พนักงานหน้าร้านเขียนรายงานว่าพร้อมรับลูกค้าที่ port 9119
   - ② **s6-supervise dashboard → log ของ container** (s6 ส่งต่อออก stdout ของ container): s6 ส่งต่อข้อความนั้นออก stdout ของ container จึงกลายเป็น log ของ Docker · *เปรียบเทียบ:* พี่เลี้ยงเอารายงานไปเขียนต่อในสมุดบันทึกของร้าน
   - ③ **log ของ container → CMD (cmd.exe)** (logs --tail 4): logs --tail 4 ดึงเฉพาะ 4 บรรทัดท้ายมาพิมพ์ใน CMD · *เปรียบเทียบ:* คุณขอดูแค่ 4 บรรทัดสุดท้ายของสมุด

#### ขั้นที่ 24: จำลอง dashboard ล่ม

1. **ทำไปเพื่ออะไร:** ฆ่า process dashboard เพื่อดูว่า s6-supervise เริ่มใหม่ให้เอง (หัวใจของ supervision)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose exec boot pkill -f "dashboard --host"
   ```
4. **อธิบาย:** `pkill` = ส่งสัญญาณหยุด (SIGTERM) ให้ process ที่ชื่อตรง · `-f` = เทียบกับคำสั่งเต็ม (ชื่อจริงของ process คือ `python ...` ต้องดูทั้งบรรทัด) · `"dashboard --host"` = ข้อความที่มีเฉพาะใน process dashboard (ใส่เครื่องหมายคำพูดเพราะมีช่องว่าง) · ไม่ฆ่า PID 1 container จึงไม่ดับ · เปลี่ยนอะไร: dashboard ตัวเดิมหาย
5. **ผลที่ควรเห็น:** ไม่มี output (`pkill` เงียบเมื่อสำเร็จ)
6. **ถ้า error:** ไม่มีผลอะไร และกล่องถัดไปเห็น pid เดิม = ไม่เจอ process (พิมพ์ผิด) ลองใหม่ · เผลอพิมพ์ `pkill -f dashboard` (ไม่มี `--host`) = อาจโดน `s6-supervise dashboard` ด้วย ถ้าแปลก ๆ ให้ `docker compose restart boot`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Docker Engine (WSL2) → pkill (root) → hermes dashboard pid 146 → s6-supervise dashboard
   - ① **CMD (cmd.exe) → Docker Engine (WSL2)** (exec pkill): CMD ใช้ compose exec ส่ง pkill เข้าไปรันใน container เป็น root · *เปรียบเทียบ:* คุณส่งคนเข้าไปในร้าน
   - ② **Docker Engine (WSL2) → pkill (root)** (pkill หา process): pkill ไล่ดูทุก process หาตัวที่บรรทัดคำสั่งตรงกับ hermes dashboard · *เปรียบเทียบ:* คนนั้นเดินหาพนักงานที่ติดป้าย "หน้าร้าน"
   - ③ **pkill (root) → hermes dashboard pid 146** (ส่ง SIGTERM): pkill ส่งสัญญาณ SIGTERM ให้ dashboard จบการทำงาน · *เปรียบเทียบ:* สะกิดบอกให้เลิกงานเดี๋ยวนี้
   - ④ **hermes dashboard pid 146 → s6-supervise dashboard** (s6-supervise เห็นลูกตาย): s6-supervise เห็นลูกตาย รัน finish ซึ่งตอบ 0 (ไม่ใช่ 125) จึงเตรียมเริ่ม run ใหม่ · *เปรียบเทียบ:* พี่เลี้ยงเห็นตำแหน่งว่าง ดูใบรายงานแล้ว "ยังต้องมีคนประจำ" จึงเรียกคนใหม่

#### ขั้นที่ 25: ดูว่า s6 เริ่ม dashboard ใหม่แล้ว 📋

1. **ทำไปเพื่ออะไร:** เทียบ pid กับกล่อง 22: เลขใหม่และวินาทีน้อย = ถูกเริ่มใหม่อัตโนมัติ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose exec boot /command/s6-svstat /run/service/dashboard
   ```
4. **อธิบาย:** คำสั่งเดียวกับกล่อง 22 · pid เปลี่ยน + `1 seconds` = s6-supervise เริ่ม run script ใหม่ภายในราว 1 วินาที (docs `docker.md:807`) · นี่คือเหตุผลที่ Hermes ใช้ s6 แทน tini (`Dockerfile:65-70`): เฝ้า dashboard และ gateway ต่อ profile ในตัว container โดยไม่ต้องให้ Docker restart ทั้ง container · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (เดิม pid 146 → ใหม่ 253)
   ```text
   up (pid 253 pgid 253) 1 seconds
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `down` นาน ๆ = ดู `docker compose logs --tail 20 boot` แล้วแปะ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** s6-supervise dashboard → hermes dashboard pid 253 → CMD (cmd.exe)
   - ① **s6-supervise dashboard → hermes dashboard pid 253** (รัน dashboard/run ใหม่): s6-supervise รัน dashboard/run อีกรอบ ได้ dashboard ตัวใหม่ pid ใหม่ (เป็น hermes) · *เปรียบเทียบ:* พนักงานหน้าร้านคนใหม่ (บัตรเลข 253) มายืนแทนโดยไม่มีใครต้องสั่ง
   - ② **s6-supervise dashboard → CMD (cmd.exe)** (สถานะใหม่): s6-svstat ตอบสถานะ up พร้อม pid ใหม่และเวลาที่เพิ่งเริ่ม · *เปรียบเทียบ:* พี่เลี้ยงรายงานว่า "มีคนประจำแล้ว เพิ่งเข้างานไม่กี่วินาที"

#### ขั้นที่ 26: แก้ compose.yaml เป็น v3: init: true

1. **ทำไปเพื่ออะไร:** ให้ Docker ใส่ init ของตัวเองเป็น PID 1 เพื่อดูทางสำรองของ `entrypoint-dispatch.sh`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   code compose.yaml
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab18\compose.yaml` (v3) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```yaml
   # lab18: ดู Hermes บูตผ่าน entrypoint-dispatch.sh และ s6-overlay
   # ไฟล์ทดลองของบท 18 ไม่ใช่ compose ใช้งานจริง (บท 20 จะเขียนอันจริง)
   name: lesson18

   services:
     boot:
       image: nousresearch/hermes-agent:latest
       pull_policy: never
       init: true
       command: ["sleep", "infinity"]
       environment:
         HERMES_DASHBOARD: "1"
         HERMES_DASHBOARD_HOST: "127.0.0.1"
       volumes:
         - data:/opt/data

   volumes:
     data:
   ```

   **ส่วนที่เพิ่ม:**
   ```diff
         pull_policy: never
   +     init: true
         command: ["sleep", "infinity"]
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** ต่างจาก v2: เพิ่มบรรทัดเดียว `init: true` (บรรทัด 9) · ความหมาย: Docker ใส่โปรแกรม `docker-init` (tini ตัวเล็ก) เป็น PID 1 แล้วค่อยรัน ENTRYPOINT เป็นลูก (เท่ากับ `docker run --init`) · ผลกับ Hermes: `entrypoint-dispatch.sh:17` เห็นว่าตัวเอง**ไม่ใช่** PID 1 จึงข้าม `/init` ไปทาง fallback (`:29-33`) = รัน stage2 ตรง ๆ แล้ว exec main-wrapper **ไม่มี s6** → dashboard ไม่ถูกเฝ้า ไม่รัน แม้ `HERMES_DASHBOARD=1` ยังอยู่ · ทางนี้มีไว้ให้แพลตฟอร์มที่บังคับ init เอง (Fly Machines, Kubernetes บางแบบ) **ใช้งานจริงห้ามใส่** (docs `docker.md:752`, `:786`)

4. **อธิบาย:** Ctrl+A แล้ววางโค้ดตัวเต็มด้านล่างทับ แล้ว Ctrl+S (หรือพิมพ์เพิ่มบรรทัดสีเขียวบรรทัดเดียว) · ตรวจด้วย `docker compose config` ได้แบบกล่อง 20 (ต้องเห็น `init: true`) · เปลี่ยนอะไร: ไฟล์ `compose.yaml`
5. **ผลที่ควรเห็น:** แท็บไม่มีจุดกลม
6. **ถ้า error:** undo: วางโค้ด v2 จากกล่อง 19 กลับ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** VS Code → lab18\compose.yaml
   - ① **VS Code → lab18\compose.yaml** (บันทึก v3): คุณเพิ่ม init: true ใน compose.yaml แล้วบันทึก · *เปรียบเทียบ:* แก้ใบสั่งงานว่า "ให้ครัวกลางส่งยามของตัวเองมายืนหน้าประตูด้วย"

#### ขั้นที่ 27: สร้าง container ใหม่ตาม v3

1. **ทำไปเพื่ออะไร:** บูต Hermes แบบที่ dispatch ไม่ได้เป็น PID 1
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** `Recreate` เหมือนกล่อง 21 · รอ ~20 วินาที · เปลี่ยนอะไร: container ใหม่ที่ PID 1 เป็น `docker-init`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
    Container lesson18-boot-1 Recreate
    Container lesson18-boot-1 Recreated
    Container lesson18-boot-1 Starting
    Container lesson18-boot-1 Started
   ```
6. **ถ้า error:** `Running` = ยังไม่บันทึกไฟล์
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** docker compose (CLI) → Docker Engine (WSL2) → docker-init (PID 1) → entrypoint-dispatch.sh
   - ① **docker compose (CLI) → Docker Engine (WSL2)** (Recreate พร้อม Init=true): compose เห็น config เปลี่ยน ขอ Engine สร้าง container ใหม่ที่เปิด Init=true · *เปรียบเทียบ:* ผู้จัดการปิดร้านเดิมแล้วสั่งเปิดร้านใหม่ตามใบสั่งงานที่มีเรื่องยาม
   - ② **Docker Engine (WSL2) → docker-init (PID 1)** (PID 1 = docker-init): Engine ใส่ docker-init ของตัวเองเป็น PID 1 · *เปรียบเทียบ:* ยามของครัวกลางยืนประจำประตูเป็นคนแรก
   - ③ **docker-init (PID 1) → entrypoint-dispatch.sh** (dispatch เป็นลูก): docker-init รัน entrypoint-dispatch.sh เป็นลูก dispatch จึงไม่ใช่ PID 1 อีกต่อไป · *เปรียบเทียบ:* พนักงานเปิดร้านเข้ามาทีหลังยาม เลยไม่ได้เป็นคนแรกของร้าน

#### ขั้นที่ 28: อ่านคำเตือน fallback 📋

1. **ทำไปเพื่ออะไร:** เห็นข้อความจาก `entrypoint-dispatch.sh:29` และว่าไม่มี s6-rc เลย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose logs boot
   ```
4. **อธิบาย:** บรรทัดแรกต้องเป็น `[hermes] WARNING: container entrypoint is not PID 1 ...` · **ไม่มี** บรรทัด `s6-rc:` หรือ `cont-init:` เลย เพราะไม่ผ่าน `/init` · stage2 ยังรัน (`:32`) จึงยังเห็น `[stage2] ...` · ไม่มี `dashboard` แม้ตั้ง env ไว้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัด `boot-1  | `)
   ```text
   [hermes] WARNING: container entrypoint is not PID 1; skipping s6-overlay /init and falling back to direct bootstrap. Supervised services are unavailable in this runtime, but the requested command will still run.
   [stage2] dependency environment: base
   [stage2] collected 0 unused dependency generations
   ...
   [stage2] Setup complete; starting user services
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ยังเห็น `s6-rc:` = log ปนของ container เก่า? ไม่ควร (Recreate = container ใหม่) แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** entrypoint-dispatch.sh → log ของ container → stage2-hook.sh (เรียกตรงจาก dispatch:32) → main-wrapper.sh
   - ① **entrypoint-dispatch.sh → log ของ container** (พิมพ์คำเตือน): dispatch เห็นว่าตัวเองไม่ใช่ PID 1 จึงพิมพ์คำเตือนลง log · *เปรียบเทียบ:* พนักงานเปิดร้านเขียนโน้ตว่า "วันนี้ไม่มีหัวหน้ากะ ทำแบบฉุกเฉิน"
   - ② **entrypoint-dispatch.sh → stage2-hook.sh (เรียกตรงจาก dispatch:32)** (รัน stage2 ตรง ๆ): dispatch ข้าม /init แล้วรัน stage2-hook.sh ตรง ๆ เอง · *เปรียบเทียบ:* พนักงานเปิดร้านจัดร้านเองตามคู่มือ ไม่ผ่านหัวหน้ากะ
   - ③ **stage2-hook.sh (เรียกตรงจาก dispatch:32) → main-wrapper.sh** (exec main-wrapper): stage2 เสร็จแล้ว exec ไป main-wrapper โดยไม่มี cont-init ข้ออื่นและไม่มี service ประจำ · *เปรียบเทียบ:* ร้านเปิดได้ แต่ไม่มีพี่เลี้ยงประจำตำแหน่งใดเลย ล้มแล้วไม่มีใครปลุก

#### ขั้นที่ 29: ดูต้นไม้ process แบบไม่มี s6 📋

1. **ทำไปเพื่ออะไร:** เทียบกับกล่อง 10: เหลือ process แค่ 2 ตัว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose exec boot ps -eo pid,ppid,user,args
   ```
4. **อธิบาย:** PID 1 = `docker-init` · PID 7 = `sleep infinity` เป็น hermes (main-wrapper ยังลดสิทธิ์ให้ ผ่าน `s6-setuidgid` ที่มีใน image) · ไม่มี `s6-svscan`, `s6-supervise`, ไม่มี dashboard · `docker-init` ช่วยเก็บ zombie (process ลูกที่ตายแล้วค้าง) ได้ แต่ไม่เฝ้า/เริ่ม service ใหม่ (docs `docker.md:786`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
       PID    PPID USER     COMMAND
         1       0 root     /sbin/docker-init -- /opt/hermes/docker/entrypoint-dispatch.sh sleep infinity
         7       1 hermes   sleep infinity
        57       0 root     ps -eo pid,ppid,user,args
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มี error ที่คาด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Docker Engine (WSL2) → /proc ของ container
   - ① **CMD (cmd.exe) → Docker Engine (WSL2)** (exec ps): CMD ใช้ compose exec ส่ง ps เข้าไปรันใน container · *เปรียบเทียบ:* ส่งผู้ตรวจเข้าไปนับพนักงานอีกรอบ
   - ② **Docker Engine (WSL2) → /proc ของ container** (อ่าน process): ps อ่าน /proc แล้วพิมพ์ต้นไม้ที่ไม่มี s6 เลย PID 1 คือ docker-init · *เปรียบเทียบ:* ผู้ตรวจรายงานว่า "มียามกับพนักงานไม่กี่คน ไม่มีหัวหน้ากะ"

#### ขั้นที่ 30: ลบของบทนี้ทั้งหมด

1. **ทำไปเพื่ออะไร:** ลบ container, network และ volume `lesson18_data` (มี `.env` ที่สุ่ม key ไว้) ไม่ให้ค้างในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   docker compose down -v
   ```
4. **อธิบาย:** `down` = หยุดและลบ container + network ของ project `lesson18` · `-v` = ลบ named volume ที่ประกาศใน `compose.yaml` นี้ด้วย = `lesson18_data` **เท่านั้น** (ไม่แตะ volume ของ project อื่น บท 16) · ไฟล์ `compose.yaml` บน D: ยังอยู่ · เปลี่ยนอะไร: ของที่ชื่อขึ้นต้น `lesson18` หายหมด · ไม่มี undo (ข้อมูลใน volume เป็นของทดลอง ไม่ต้องเก็บ)
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · เช็กต่อด้วย `docker volume ls` ต้องไม่มี `lesson18_data`
   ```text
    Container lesson18-boot-1 Stopping
    Container lesson18-boot-1 Stopped
    Container lesson18-boot-1 Removing
    Container lesson18-boot-1 Removed
    Network lesson18_default Removing
    Volume lesson18_data Removing
    Volume lesson18_data Removed
    Network lesson18_default Removed
   ```
6. **ถ้า error:** `no configuration file provided` = อยู่ผิดโฟลเดอร์ (ต้องเป็น `lab18`) · `volume is in use` = ยังมี container จาก `run` ค้าง ดู `docker ps -a --filter name=lesson18` แล้วแปะ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → volume lesson18_data (/opt/data)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (down -v): CMD ส่ง down -v ให้ compose · *เปรียบเทียบ:* สั่งปิดร้านและเคลียร์โกดังของบทนี้ทิ้ง
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (หยุด → ลบ container, network): compose ขอ Engine หยุดและลบ container กับ network ของ project lesson18 · *เปรียบเทียบ:* ครัวกลางรื้อร้านและทางเดินของร้านนี้ออก
   - ③ **Docker Engine (WSL2) → volume lesson18_data (/opt/data)** (ลบ volume ของ project): -v ทำให้ลบ volume lesson18_data ด้วย ไฟล์ทั้งหมด (รวม .env) หายไป · *เปรียบเทียบ:* เทของในโกดังทิ้งหมด เริ่มใหม่ได้สะอาด

#### ขั้นที่ 31: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** อ่านไฟล์ compose ของ upstream ที่อยู่ใน submodule
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker\lab18`
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```
4. **อธิบาย:** `/d` เผื่ออยู่คนละไดรฟ์ (ที่นี่ D: เหมือนกัน ใส่ไว้ไม่เสียหาย) · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ clone (บท 08)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy** (เปลี่ยนโฟลเดอร์): CMD ย้ายโฟลเดอร์ปัจจุบันไปที่ repo บทเรียน · *เปรียบเทียบ:* เดินจากลิ้นชัก lab18 ไปยืนหน้าตู้เอกสารบทเรียน

#### ขั้นที่ 32: หาคำว่า /init ใน compose ของ upstream 📋

1. **ทำไปเพื่ออะไร:** เจอคอมเมนต์ที่บอก ENTRYPOINT ไม่ตรงกับ Dockerfile จริง (โค้ดชนะคอมเมนต์)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /c:"/init" upstream\hermes-agent\docker-compose.yml
   ```
4. **อธิบาย:** `/n` = เลขบรรทัด · `/c:"/init"` = หาข้อความนี้ตรง ๆ (ต้องใช้ `/c:` เพราะคำค้นขึ้นต้นด้วย `/` ถ้าใส่เปล่า ๆ findstr จะคิดว่าเป็น option) · บรรทัด 20 บอกว่า ENTRYPOINT คือ `["/init", ".../main-wrapper.sh"]` แต่ `Dockerfile:591` จริงคือ `entrypoint-dispatch.sh` (ซึ่งค่อย `exec /init main-wrapper.sh` ที่ `:26`) = คอมเมนต์ตกรุ่น ผลลัพธ์บน PID 1 เท่ากัน แต่ถ้าทับ entrypoint ตามคอมเมนต์จะเสียทาง fallback · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (`grep -n` ให้ผลเดียวกัน)
   ```text
   18:#   - If you override entrypoint, keep `/init` as the first command in
   20:#     which is `["/init", "/opt/hermes/docker/main-wrapper.sh"]`).
   21:#     `/init` is s6-overlay's PID 1 — it runs the cont-init.d scripts
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `FINDSTR: Cannot open ...` = submodule ยังไม่มา `git submodule update --init` (บท 08)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → findstr.exe → upstream\hermes-agent\docker-compose.yml
   - ① **CMD (cmd.exe) → findstr.exe** (findstr): CMD เรียก findstr พร้อมคำที่จะหาและชื่อไฟล์ · *เปรียบเทียบ:* ยื่นเอกสารให้คนช่วยหา พร้อมบอกคำที่ต้องการ
   - ② **findstr.exe → upstream\hermes-agent\docker-compose.yml** (อ่านไฟล์ทีละบรรทัด): findstr อ่านไฟล์ compose ของ upstream (บน D: ใน submodule) ทีละบรรทัด · *เปรียบเทียบ:* คนช่วยหาไล่อ่านใบสั่งงานต้นตำรับทีละบรรทัด
   - ③ **upstream\hermes-agent\docker-compose.yml → CMD (cmd.exe)** (เทียบกับ Dockerfile:591): พิมพ์บรรทัดที่เจอพร้อมเลขบรรทัดกลับ CMD ให้เทียบกับ Dockerfile:591 · *เปรียบเทียบ:* ส่งบรรทัดที่ไฮไลต์กลับมา ให้คุณเทียบกับคู่มือฉบับจริง

#### ขั้นที่ 33: เทียบ compose สองไฟล์ของ upstream 📋

1. **ทำไปเพื่ออะไร:** เห็นทีละบรรทัดว่าไฟล์สำหรับ Windows ต่างจากไฟล์หลักตรงไหน ก่อนเขียนของเราเองในบท 20
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   code --diff upstream\hermes-agent\docker-compose.yml upstream\hermes-agent\docker-compose.windows.yml
   ```
4. **อธิบาย:** `--diff <ซ้าย> <ขวา>` = VS Code เปิดหน้าเทียบสองไฟล์ แดง = มีแค่ซ้าย เขียว = มีแค่ขวา · จุดที่ต้องดู (ตารางหัวข้อ 2): `build: .`/`image: hermes-agent` ↔ `image: nousresearch/hermes-agent:latest` · `network_mode: host` หายไป (Docker Desktop ไม่รองรับ) · `~/.hermes` ↔ `${USERPROFILE}/.hermes` · dashboard ฝั่ง Windows มี `ports: 127.0.0.1:9119:9119` + `--host 0.0.0.0 --insecure` ซึ่ง**ใช้ไม่ได้แล้ว** (`--insecure` ไม่มีผล ทดสอบจริงได้ exit 78) · **อย่าแก้ไฟล์ใน upstream** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บ `docker-compose.yml ↔ docker-compose.windows.yml` 📋 พิมพ์มา 1 บรรทัดว่าเห็นเส้น `network_mode: host` เป็นสีแดงไหม · 📋 แปะผลนี้
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ หรือบท 03 · เผลอแก้: ปิดโดยไม่ save หรือ `git -C upstream\hermes-agent checkout -- .`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code (diff) → docker-compose.yml → docker-compose.windows.yml
   - ① **CMD (cmd.exe) → VS Code (diff)** (code --diff): CMD เรียก VS Code แบบ --diff พร้อมไฟล์สองไฟล์ · *เปรียบเทียบ:* ขอให้เลขาวางกระดาษสองแผ่นเทียบกันบนโต๊ะ
   - ② **VS Code (diff) → docker-compose.yml** (อ่านไฟล์หลัก (Linux/macOS)): VS Code อ่านไฟล์หลัก (Linux/macOS) วางด้านซ้าย · *เปรียบเทียบ:* วางใบสั่งงานต้นตำรับฉบับหลักไว้ซ้าย
   - ③ **VS Code (diff) → docker-compose.windows.yml** (อ่านไฟล์ Windows): VS Code อ่านไฟล์ฉบับ Windows วางด้านขวา แล้วไฮไลต์บรรทัดที่ต่าง · *เปรียบเทียบ:* วางฉบับ Windows ไว้ขวา ระบายสีจุดที่ต่างกัน
   - ④ **docker-compose.windows.yml → CMD (cmd.exe)** (ผลทดสอบ dashboard ของไฟล์ Windows (cloud)): ผลที่ทดสอบใน cloud: dashboard ตามไฟล์ Windows ถูกปฏิเสธ (exit 78) เพราะ --insecure ไม่มีผลแล้ว · *เปรียบเทียบ:* ลองทำตามใบฉบับ Windows แล้วร้านไม่ยอมเปิดหน้าร้าน เพราะใบสั่งงานเก่าเกินไป

#### ขั้นที่ 34: เปิด stage2-hook.sh อ่านเอง

1. **ทำไปเพื่ออะไร:** อ่านคอมเมนต์ของผู้เขียนรอบบรรทัดที่บทนี้อ้าง (ทำไมทำแบบนั้น)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   code upstream\hermes-agent\docker\stage2-hook.sh
   ```
4. **อธิบาย:** กด **Ctrl+G** แล้วพิมพ์เลขบรรทัดเพื่อกระโดด: `49` (กัน --user), `104` (HERMES_UID/PUID), `147` (docker socket = ความหมาย ข ของบท 44), `228` (chown เฉพาะโฟลเดอร์ของ hermes), `350` (สร้างโฟลเดอร์), `425` (seed ไฟล์), `454` (API_SERVER_KEY), `630` (migrate config), `775` (skills), `799` (จบ) · **อย่าแก้** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** VS Code เปิดไฟล์ 799 บรรทัด
6. **ถ้า error:** เผลอแก้: `git -C upstream\hermes-agent checkout -- docker/stage2-hook.sh`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → upstream\hermes-agent\docker\stage2-hook.sh
   - ① **CMD (cmd.exe) → VS Code** (เปิดไฟล์): CMD เรียก VS Code เปิด stage2-hook.sh · *เปรียบเทียบ:* หยิบคู่มือเตรียมร้านเล่มจริงขึ้นมาอ่าน
   - ② **VS Code → upstream\hermes-agent\docker\stage2-hook.sh** (อ่าน (ไม่แก้)): VS Code อ่านไฟล์จาก submodule บน D: (ไฟล์เดียวกับที่อยู่ใน image) เปิดดูอย่างเดียว ไม่แก้ · *เปรียบเทียบ:* อ่านสำเนาคู่มือบนโต๊ะคุณ ฉบับเดียวกับที่ร้านใช้ แต่ไม่ขีดเขียน

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-17 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน Claude อัปเดต PR เดิม แล้วค่อย merge** · PR นี้มีการเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 17 ออกด้วย

#### ขั้นที่ 35: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 18 ที่ยังอยู่ใน PR #44
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 44
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-qe8trh` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 18 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-qe8trh'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม gh ทำงาน · *เปรียบเทียบ:* เหมือนยื่นจดหมายให้บุรุษไปรษณีย์
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): gh ต่อเน็ตไปคุยกับ GitHub: ถามว่า PR นี้อยู่ branch ไหน แล้วดาวน์โหลด commit · *เปรียบเทียบ:* บุรุษไปรษณีย์วิ่งไปที่ทำการไปรษณีย์กลาง
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ผลกลับมาที่ repo บนเครื่อง: สร้าง branch ในเครื่องแล้วสลับไป · *เปรียบเทียบ:* บุรุษไปรษณีย์กลับมาพร้อมของ แล้วจัดลงตู้เอกสารบนโต๊ะคุณ

#### ขั้นที่ 36: เปิดเว็บบทเรียนดูบท 18

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `lesson18`) แล้วเปิด `http://127.0.0.1:8080/lessons/18-read-entrypoint.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-anatomy-web-1 Started
   ```
6. **ถ้า error:** port ชน: `set WEB_PORT=8081` แล้วรันใหม่ (บท 09) · undo: `docker compose down`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → container hermes-anatomy-web-1 → hermes-anatomy (bind mount /repo)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (อ่าน compose.yaml ของ repo): CMD ส่ง up -d ให้ compose ซึ่งอ่าน compose.yaml ของ repo (project hermes-anatomy, service web) · *เปรียบเทียบ:* สั่งผู้จัดการเปิดอีกร้านหนึ่ง คือร้านเว็บบทเรียน
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (สร้าง + เริ่ม container): compose ขอ Engine สร้างและเริ่ม container จาก image node ที่ล็อกไว้ เปิด port 127.0.0.1:8080 · *เปรียบเทียบ:* ครัวกลางเปิดร้านเว็บ แล้วเปิดหน้าต่างหน้าร้านให้เฉพาะเครื่องคุณ
   - ③ **Docker Engine (WSL2) → container hermes-anatomy-web-1** (รัน node scripts/serve.mjs): Engine รัน node scripts/serve.mjs ใน container เป็นเว็บเซิร์ฟเวอร์ · *เปรียบเทียบ:* พนักงานร้านเว็บเข้าประจำ รอคนมาขอหน้าเว็บ
   - ④ **container hermes-anatomy-web-1 → hermes-anatomy (bind mount /repo)** (อ่านไฟล์บท 18): เซิร์ฟเวอร์อ่านไฟล์เว็บจาก repo บน D: ผ่าน bind mount แบบอ่านอย่างเดียว · *เปรียบเทียบ:* พนักงานมองตู้เอกสารบนโต๊ะคุณผ่านกระจก หยิบอ่านได้แต่แก้ไม่ได้

#### ขั้นที่ 37: ดึง commit ที่แก้ตามผลจริงของคุณ

1. **ทำไปเพื่ออะไร:** หลัง Claude อัปเดต PR ตามผลที่คุณแปะ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 44` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม git ทำงาน · *เปรียบเทียบ:* เหมือนยื่นจดหมายให้บุรุษไปรษณีย์
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): git ต่อเน็ตไปคุยกับ GitHub: ขอ commit ใหม่ของ branch นี้ · *เปรียบเทียบ:* บุรุษไปรษณีย์วิ่งไปที่ทำการไปรษณีย์กลาง
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ผลกลับมาที่ repo บนเครื่อง: fast-forward branch ในเครื่องให้ทัน GitHub · *เปรียบเทียบ:* บุรุษไปรษณีย์กลับมาพร้อมของ แล้วจัดลงตู้เอกสารบนโต๊ะคุณ

#### ขั้นที่ 38: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh pr checks 44
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม gh ทำงาน · *เปรียบเทียบ:* เหมือนยื่นจดหมายให้บุรุษไปรษณีย์
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): gh ต่อเน็ตไปคุยกับ GitHub: อ่านสถานะ check ของ PR · *เปรียบเทียบ:* บุรุษไปรษณีย์วิ่งไปที่ทำการไปรษณีย์กลาง
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ผลกลับมาที่ repo บนเครื่อง: แค่แสดงผล ไฟล์ในเครื่องไม่เปลี่ยน · *เปรียบเทียบ:* บุรุษไปรษณีย์กลับมาพร้อมของ แล้วจัดลงตู้เอกสารบนโต๊ะคุณ

#### ขั้นที่ 39: merge บท 18

1. **ทำไปเพื่ออะไร:** รวมบท 18 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh pr merge 44 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 18 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#44 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม gh ทำงาน · *เปรียบเทียบ:* เหมือนยื่นจดหมายให้บุรุษไปรษณีย์
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): gh ต่อเน็ตไปคุยกับ GitHub: สร้าง merge commit บน main ของ GitHub · *เปรียบเทียบ:* บุรุษไปรษณีย์วิ่งไปที่ทำการไปรษณีย์กลาง
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ผลกลับมาที่ repo บนเครื่อง: ยังไม่เปลี่ยนจนกว่าจะ git pull · *เปรียบเทียบ:* บุรุษไปรษณีย์กลับมาพร้อมของ แล้วจัดลงตู้เอกสารบนโต๊ะคุณ

#### ขั้นที่ 40: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 18 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม git ทำงาน · *เปรียบเทียบ:* เหมือนยื่นงานให้เลขาที่ดูแลตู้เอกสาร
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): git อ่าน/เขียนข้อมูลในโฟลเดอร์ .git บนเครื่องอย่างเดียว ไม่ต่อเน็ต: เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main · *เปรียบเทียบ:* เลขาจัดตู้เอกสารบนโต๊ะคุณ ไม่ต้องออกไปไหน

#### ขั้นที่ 41: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 18 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #44 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Updating ...
   Fast-forward
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม git ทำงาน · *เปรียบเทียบ:* เหมือนยื่นจดหมายให้บุรุษไปรษณีย์
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): git ต่อเน็ตไปคุยกับ GitHub: ดาวน์โหลด merge commit ของ main · *เปรียบเทียบ:* บุรุษไปรษณีย์วิ่งไปที่ทำการไปรษณีย์กลาง
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ผลกลับมาที่ repo บนเครื่อง: main ในเครื่องตรงกับ GitHub · *เปรียบเทียบ:* บุรุษไปรษณีย์กลับมาพร้อมของ แล้วจัดลงตู้เอกสารบนโต๊ะคุณ

#### ขั้นที่ 42: ให้ submodule ตรงหมุด

1. **ทำไปเพื่ออะไร:** hermes-agent ตรงกับ commit ที่ปักหมุดของ main
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   git submodule update --init
   ```
4. **อธิบาย:** หมุดไม่เปลี่ยนในบทนี้ จึงไม่มี output · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** `fatal: ...` = แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม git ทำงาน · *เปรียบเทียบ:* เหมือนยื่นงานให้เลขาที่ดูแลตู้เอกสาร
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): git อ่าน/เขียนข้อมูลในโฟลเดอร์ .git บนเครื่องอย่างเดียว ไม่ต่อเน็ต: upstream/hermes-agent อยู่ที่ commit a6d60eda ตามหมุด · *เปรียบเทียบ:* เลขาจัดตู้เอกสารบนโต๊ะคุณ ไม่ต้องออกไปไหน

#### ขั้นที่ 43: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #44 ...`
6. **ถ้า error:** ไม่เห็น #44 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม git ทำงาน · *เปรียบเทียบ:* เหมือนยื่นงานให้เลขาที่ดูแลตู้เอกสาร
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): git อ่าน/เขียนข้อมูลในโฟลเดอร์ .git บนเครื่องอย่างเดียว ไม่ต่อเน็ต: อ่านอย่างเดียว แสดง 5 commit ล่าสุด · *เปรียบเทียบ:* เลขาจัดตู้เอกสารบนโต๊ะคุณ ไม่ต้องออกไปไหน

#### ขั้นที่ 44: ติด tag lesson-18

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-18 --target main --title "Lesson 18" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-18` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-18
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-18 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม gh ทำงาน · *เปรียบเทียบ:* เหมือนยื่นจดหมายให้บุรุษไปรษณีย์
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): gh ต่อเน็ตไปคุยกับ GitHub: สร้าง tag lesson-18 ที่ main · *เปรียบเทียบ:* บุรุษไปรษณีย์วิ่งไปที่ทำการไปรษณีย์กลาง
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ผลกลับมาที่ repo บนเครื่อง: ไฟล์ในเครื่องไม่เปลี่ยน · *เปรียบเทียบ:* บุรุษไปรษณีย์กลับมาพร้อมของ แล้วจัดลงตู้เอกสารบนโต๊ะคุณ

#### ขั้นที่ 45: build เว็บและ /v/18/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/18/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/18/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #43
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม gh ทำงาน · *เปรียบเทียบ:* เหมือนยื่นจดหมายให้บุรุษไปรษณีย์
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): gh ต่อเน็ตไปคุยกับ GitHub: สั่ง workflow pages ให้ build เว็บบน main · *เปรียบเทียบ:* บุรุษไปรษณีย์วิ่งไปที่ทำการไปรษณีย์กลาง
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ผลกลับมาที่ repo บนเครื่อง: ไฟล์ในเครื่องไม่เปลี่ยน · *เปรียบเทียบ:* บุรุษไปรษณีย์กลับมาพร้อมของ แล้วจัดลงตู้เอกสารบนโต๊ะคุณ

#### ขั้นที่ 46: ปิดเว็บบทเรียน

1. **ทำไปเพื่ออะไร:** ปิด container ของเว็บเมื่อดูเสร็จ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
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
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งปิด project): CMD ส่ง down ให้ compose ที่ root ของ repo · *เปรียบเทียบ:* สั่งปิดร้านเว็บบทเรียน
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (หยุด + ลบ container และ network): compose ขอ Engine หยุดและลบ container กับ network ของ hermes-anatomy (ไฟล์ใน repo ไม่หาย) · *เปรียบเทียบ:* ครัวกลางรื้อร้านเว็บ แต่ตู้เอกสารบนโต๊ะคุณยังอยู่ครบ
   - ③ **Docker Engine (WSL2) → container hermes-anatomy-web-1** (container หาย): container หายไป เว็บที่ 127.0.0.1:8080 ปิด · *เปรียบเทียบ:* หน้าต่างหน้าร้านปิด เปิดเบราว์เซอร์ไปก็ไม่เจอแล้ว

## 8. Quiz

1. ตอนรัน docker compose up -d แบบปกติ ใครเป็น PID 1 สุดท้าย
   - hermes
   - **s6-svscan (จาก /init ที่ dispatch exec ไป)**
   - sleep infinity
   - docker-init
   (กล่อง 10: PID 1 = /package/admin/s6/command/s6-svscan)
2. docker compose run --rm boot id ได้ UID อะไร
   - 0 (root) เพราะ Config.User = root
   - 1000
   - **10000 (hermes) เพราะ main-wrapper ใส่ s6-setuidgid hermes**
   - แล้วแต่ Windows
   (main-wrapper.sh:31 drop() · ต่างจาก exec ที่ได้ root)
3. ใส่ init: true แล้วเกิดอะไรขึ้น
   - **dispatch ไม่ใช่ PID 1 จึงข้าม /init ไม่มี s6 เฝ้า dashboard ไม่รัน**
   - Hermes ไม่บูตเลย
   - dashboard รันเร็วขึ้น
   - ไม่ต่าง
   (entrypoint-dispatch.sh:29-33 และกล่อง 28-29)
4. อยากให้ไฟล์ที่ Hermes เขียนเป็นของ UID ของเครื่อง Linux ควรทำอะไร
   - --user 1000
   - แก้ Dockerfile
   - chown -R ทั้ง /opt/data
   - **ตั้ง HERMES_UID/HERMES_GID (หรือ PUID/PGID)**
   (--user ถูกปฏิเสธ (กล่อง 7) · stage2 usermod ให้ (:104-116) · บน Windows ไม่ต้องตั้ง)
5. ถ้าใช้ docker-compose.windows.yml ของ upstream ตามที่เป็น dashboard จะเป็นยังไง
   - เปิดได้ที่ 127.0.0.1:9119
   - **ถูกปฏิเสธ bind 0.0.0.0 เพราะไม่มี auth provider (exit 78) --insecure ไม่มีผลแล้ว**
   - ขอรหัสผ่านตอนเปิด
   - ใช้ network_mode host
   (ผลจริงจาก cloud + web_server.py:1039-1047 · แก้ในบท 25)

## 9. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมด (หรือ "ผ่าน") แล้ว Claude แก้บทตามผลจริงใน PR #44
- [ ] `docker compose run --rm check` ผ่าน (รวมกติกา diagram ทุกกล่อง)
- [ ] merge PR #44, tag `lesson-18`, `/v/18/` เปิดได้, ปิด issue #43

## 10. คำถามค้าง

- ผู้เรียนรันผ่านทุกขั้นบน Windows แล้ว (2026-12-08) ยังไม่ได้แปะค่าละเอียดของ: บรรทัด `hermes --version`, ลำดับ log การบูต, ต้นไม้ process, เวลาบูตบน Docker Desktop
- docs `docker.md:78` (main program ของ `gateway run` เป็น heartbeat) ยังไม่ยืนยัน ต้องรัน gateway จริง (บท 21/60)
- บท 20: เขียน `D:\hermes-learn\hermes-docker\compose.yaml` + `.env` จริง โดยใช้ข้อสรุปจากตารางเทียบ compose ในหัวข้อ 2 (bind mount `hermes-data`, ไม่ใช้ `network_mode: host`, ไม่ใช้ `--insecure`)

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 11. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| entrypoint script (`entrypoint-dispatch.sh`) | โปรแกรมแรกที่ Docker รันใน container ของ Hermes เป็นสคริปต์สั้น ๆ ที่ดูว่าตัวเองเป็น PID 1 ไหม แล้วส่งต่อให้ s6-overlay `/init` | เหมือนพนักงานรับสายที่ฟังแล้วโอนสายไปแผนกที่ถูกต้อง ไม่ได้ทำงานเอง |
| s6-overlay / init system | ระบบดูแล process ที่รันเป็น PID 1 (`/init`) เตรียมเครื่องก่อน เริ่ม service หลายตัว ดูแลให้เริ่มใหม่เมื่อดับ และปิดทุกอย่างอย่างเป็นระเบียบ | เหมือนผู้จัดการร้านที่มาเปิดร้านก่อน เตรียมของ เรียกพนักงานเข้ากะ และตามคนแทนเมื่อมีคนลาป่วย |
| cont-init (stage 2a) | สคริปต์เตรียมเครื่องที่ s6 รันทีละตัวตามลำดับชื่อก่อนเริ่ม service เช่น `01-hermes-setup` (`stage2-hook.sh`), `02-reconcile-profiles` | เหมือนเช็กลิสต์เปิดร้านตอนเช้า เปิดไฟ เช็กตู้เย็น ตั้งโต๊ะ ทำตามลำดับก่อนรับลูกค้า |
| longrun service / supervisor | service ที่ต้องรันตลอด เช่น gateway, dashboard แต่ละตัวมี `s6-supervise` เฝ้า ถ้าดับจะเริ่มใหม่ให้เอง ดูสถานะด้วย `s6-svstat` | เหมือนยามเฝ้าเตาไฟ ไฟดับเมื่อไหร่ก็จุดใหม่ทันที |
| `main-wrapper.sh` (main program) | สคริปต์ที่ s6 รันเป็นโปรแกรมหลักของ container แยกทาง argument (ไม่มี = `hermes`, ขึ้นต้น `-` = `hermes <args>`) และสลับเป็นผู้ใช้ `hermes` ก่อนรัน | เหมือนหัวหน้ากะที่อ่านใบสั่งงานแล้วแจกงานให้คนที่ถูกตำแหน่ง |
| drop privileges (`s6-setuidgid`) | เปลี่ยนจาก root เป็นผู้ใช้ที่สิทธิ์น้อยกว่า (`hermes`, UID 10000) ก่อนรันงานจริง ถ้าโปรแกรมถูกหลอก ความเสียหายก็จำกัด | เหมือนช่างที่ได้กุญแจบ้านแค่ห้องที่ต้องซ่อม ไม่ใช่กุญแจทั้งบ้าน |
| ต้นไม้ process (`ps`) | รายการ process ที่บอกว่าใครเป็นแม่ใคร เช่น `s6-svscan` (PID 1) → `s6-supervise` → gateway ใช้ดูว่าอะไรรันอยู่จริงใน container | เหมือนผังองค์กร ดูว่าใครอยู่ใต้ใคร |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [process / PID 1](15-exec-inspect.md) (บท 15) · [ENTRYPOINT กับ CMD](17-read-dockerfile.md) (บท 17) · [root / user / UID](15-exec-inspect.md) (บท 15) · [signal (SIGTERM)](11-compose-basics.md) (บท 11)
<!-- glossary:end -->
