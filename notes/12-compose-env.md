# บท 12: environment และ .env ของ compose

- Phase 1: พื้นฐาน Docker · anatomy: `docker`, `config` · shell: CMD · issue [#29](https://github.com/jjayna001z/hermes-anatomy/issues/29) · PR #30
- หน้าเว็บ: `site/lessons/12-compose-env.html` (ล่าสุด) และ `/v/12/` (snapshot หลังติด tag `lesson-12`)
- ไฟล์ทดลอง: `labs/12-env/compose.yaml`, `labs/12-env/.env.example` (ค่าปลอม), `labs/12-env/app.env`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

คำว่า "env" (environment variable = ตัวแปรสภาพแวดล้อม คู่ `ชื่อ=ค่า` ที่โปรแกรมอ่านได้ตอนรัน) ในงาน Docker มี 3 ที่ ซึ่งคนสับสนกันบ่อยที่สุด บทนี้แยกให้เห็นทีละที่ด้วย project เล็ก ๆ ชื่อ `lesson12` ที่มี service เดียวคือ `show` (บน `alpine:3.24.4`) ซึ่งพิมพ์ env ที่ตัวเองได้รับออกมาตอนเริ่ม แล้วโยงไปยังวิธีที่ Hermes อ่าน `/opt/data/.env`

> **ยืนยันบน Windows แล้วทุกขั้น** (ผู้เรียนรันผ่าน 2026-12-04) · output ที่แสดงเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux, 2026-12-04) บน Docker Desktop หน้าตาอาจต่างเล็กน้อย
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก หรือพิมพ์ "ผ่าน" · เปิด Docker Desktop ให้ Engine running ก่อน
> **ปลอดภัยกับของเดิมในเครื่อง:** ทุกอย่างที่บทนี้สร้างชื่อขึ้นต้นด้วย `lesson12` · ค่าใน `.env` ของบทนี้เป็นค่าปลอมทั้งหมด (`xxx-not-a-real-key`) ห้ามใส่ key จริงในโฟลเดอร์ `labs`

## 1. ภาพรวม: env 3 ที่

| ที่ | ใครอ่าน | อ่านตอนไหน | ทำอะไร | บทนี้ | Hermes (บท 20, 22) |
|---|---|---|---|---|---|
| ① `.env` ข้าง `compose.yaml` | `docker compose` บน Windows | ทุกคำสั่ง `docker compose` | **แทนค่า** (interpolation) `${ชื่อ}` ใน `compose.yaml` · ตัวที่ไม่ถูกอ้าง**ไม่เข้า container** | `labs\12-env\.env` | `D:\hermes-learn\hermes-docker\.env` (tag ของ image, path ไม่ลับ) |
| ② `environment:` / `env_file:` | Docker Engine | ตอนสร้าง container (`up`) | ตั้ง env **ใน container** · ชื่อซ้ำ `environment:` ชนะ | `GREETING`, `COLOR`, `FAKE_API_KEY` + `app.env` | `HERMES_UID`, `HERMES_DASHBOARD...` |
| ③ `/opt/data/.env` | Hermes เอง (`load_hermes_dotenv()`) | ตอนโปรแกรม Hermes เริ่ม | โหลดเข้า `os.environ` แบบ override=True = **ชนะ ②** | ไม่มี (ทดสอบใน cloud) | `D:\hermes-learn\hermes-data\.env` (API key) |

ลำดับความสำคัญตอน**แทนค่า** `${GREETING}`: ตัวแปรใน CMD (`set GREETING=...`) **>** ไฟล์ `.env` **>** ค่า default หลัง `:-`

ไวยากรณ์ที่ต้องรู้ใน `compose.yaml`:
- `${VAR}` = แทนด้วยค่าของ VAR (ไม่มี = ค่าว่าง + คำเตือน)
- `${VAR:-default}` = ไม่มีหรือว่าง ใช้ default (upstream: `${HERMES_UID:-10000}` ที่ `docker-compose.yml:39`)
- `${VAR:?ข้อความ}` = ไม่มีหรือว่าง **หยุดเลย** พร้อมข้อความ (กันลืมใส่ key)
- `$$` = `$` ตัวเดียว ส่งต่อให้ shell ใน container เป็นคนอ่าน (บท 11)
- upstream ใช้ `${USERPROFILE}` (`docker-compose.windows.yml:18`) = ตัวแปรของ Windows เอง (`C:\Users\<ชื่อ>`) ไม่ต้องมีใน `.env` เพราะ ① อ่านจาก shell ด้วย

กฎของไฟล์ `.env`: บรรทัดละ `ชื่อ=ค่า` ไม่เว้นวรรครอบ `=` · `#` ขึ้นต้นบรรทัด = คอมเมนต์ · CRLF (Notepad) หรือ LF ใช้ได้ทั้งคู่ (ทดสอบใน cloud) · `.gitignore` ของ repo กัน `.env` ไว้แล้ว แต่ปล่อย `.env.example` ขึ้น GitHub ได้

**แก้ env แล้วต้อง `up -d` ไม่ใช่ `restart`:** env ถูกฝังใน container ตอนสร้าง `restart` ใช้ container ตัวเดิม (บท 11) docs ของ Hermes: "a container's environment cannot change on restart" (`docker.md:300`) กล่อง 13-16 ลองจริง

**ข้อควรระวังเรื่อง secret:** ค่าที่ส่งผ่าน ② เห็นได้จาก `docker compose config` และ `docker inspect` (บท 15) จึงเป็นอีกเหตุผลที่ API key ของ Hermes ควรอยู่ใน ③ (`hermes-data\.env`) ไม่ใช่ใน `compose.yaml` หรือ ① และห้ามแปะ output ของ `config` ที่มี key จริง

## 2. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `ALPINE_TAG` | string | tag ของ image ใช้แทนค่าใน `image:` เท่านั้น **ไม่เข้า container** | ผู้เรียน (`copy`) | `docker compose` | ไม่มี | `labs\12-env\.env` |
| `GREETING` | string | ค่าที่ไหลผ่านทั้ง 3 ชั้น: CMD > `.env` > default `hello-from-default` | `.env` หรือ `set` | `docker compose` → engine | env ของ `show` | `labs\12-env\.env` |
| `FAKE_API_KEY` | string (ค่าปลอม) | จำลอง API key · `:?` บังคับให้มี | `.env` | `docker compose` → engine | env ของ `show` | `labs\12-env\.env` |
| `COLOR` | string | `environment:` = `blue` ชนะ `app.env` = `red` | `compose.yaml`, `app.env` | engine | env ของ `show` (`blue`) | `labs\12-env\compose.yaml`, `app.env` |
| `APP_MODE` | string | มาจาก `env_file:` อย่างเดียว | `app.env` | engine | env ของ `show` | `labs\12-env\app.env` |
| `Config.Env` | list ของ `ชื่อ=ค่า` | env ที่ engine เก็บไว้กับ container (ดูด้วย `docker inspect` บท 15) | engine ตอน `up` | engine ตอน start / restart | ไม่มี | ไม่มี |
| `HERMES_HOME` | path | บ้านของ Hermes = `/opt/data` (`ENV` ใน image) | `Dockerfile:503` | `get_process_hermes_home()` | env ของ Hermes | ไม่มี |
| `/opt/data/.env` | ไฟล์ `ชื่อ=ค่า` (สิทธิ์ 600) | API key ของ Hermes · บูตแรกคัดลอกจาก `.env.example` (542 บรรทัด คอมเมนต์เกือบทั้งหมด) | `stage2-hook.sh:425`, setup wizard | `load_hermes_dotenv()` | `/opt/data/.env` | `D:\hermes-learn\hermes-data\.env` (บท 20) |

## 3. อ้างอิงโค้ด

repo นี้:
- `labs/12-env/compose.yaml:14` `name: lesson12` · `:19` `image: alpine:${ALPINE_TAG:-3.24.4}` · `:20-21` `env_file: - app.env` · `:22-26` `environment:` (`GREETING` มี default, `COLOR: blue`, `FAKE_API_KEY` ใช้ `:?`) · `:32-33` พิมพ์ env ที่สนใจ (`$$` = shell ใน container อ่าน)
- `labs/12-env/app.env:3` `APP_MODE=lesson` · `:5` `COLOR=red` (แพ้ `environment:`)
- `labs/12-env/.env.example:5-7` `ALPINE_TAG`, `GREETING`, `FAKE_API_KEY` (ค่าปลอม)

upstream (a6d60eda) Hermes รันใน Docker (ความหมาย ก):
- `docker-compose.windows.yml:18` `${USERPROFILE}/.hermes:/opt/data` = แทนค่าจากตัวแปรของ Windows · `:19-21` `environment:` `HERMES_UID=10000`
- `docker-compose.yml:39-40` `HERMES_UID=${HERMES_UID:-10000}` = ไวยากรณ์ `:-` แบบเดียวกับ `GREETING` · `:44` (คอมเมนต์) `API_SERVER_KEY=${API_SERVER_KEY}`
- `Dockerfile:503` `ENV HERMES_HOME=/opt/data`
- `hermes_constants.py:257-266` `get_process_hermes_home()` อ่าน `os.environ["HERMES_HOME"]` ไม่มีค่อยใช้ default ของเครื่อง
- `hermes_cli/main.py:550` `load_hermes_dotenv(project_env=PROJECT_ROOT / ".env")` = จุดที่คำสั่ง `hermes` โหลด env ตอนเริ่ม (gateway: `gateway/run.py:1453`)
- `hermes_cli/env_loader.py:986-995` `load_hermes_dotenv()` docstring "`~/.hermes/.env` overrides stale shell exports" · `:1010` `home_path = ... get_process_hermes_home()` · `:1041` `user_env = home_path / ".env"` · `:1063` `_load_user_dotenv(user_env, ...)` · `:966` `_load_user_dotenv(..., override: bool = True)` · `:637-644` ข้อยกเว้น: key แบบ launch-only และ credential ที่ process แม่ส่งมา (`_SPAWN_CREDENTIAL_KEYS`) ไม่ถูกทับ
- `docker/stage2-hook.sh:425` `(umask 077 && seed_one ".env" ".env.example")` = บูตแรกสร้าง `/opt/data/.env` ให้เจ้าของอ่านได้คนเดียว · `:456` "the .env value wins at runtime (loaded with override=True)"
- docs `website/docs/user-guide/docker.md:543` "API keys are read from `/opt/data/.env` inside the container." · `:274` `.env` "overrides the container's environment" · `:577-579` ส่ง key ผ่าน `${ANTHROPIC_API_KEY}` แทนไฟล์ · `:300` env เปลี่ยนตอน restart ไม่ได้

**จุดที่ docs ขัดกับโค้ด:** `docker.md:553` "Direct `-e` flags override values from `.env`." แต่โค้ด (`env_loader.py:966`, `:1063`) และ `stage2-hook.sh:456` บอกว่า `/opt/data/.env` ชนะ ทดสอบจริงใน cloud กับ `nousresearch/hermes-agent:v0.23.6` (digest `sha256:0baca7f8fc79...`): ใส่ `OPENROUTER_API_KEY` ทั้งใน `-e` และใน `/opt/data/.env` แล้วเรียก `load_hermes_dotenv()`

```text
HERMES_HOME = /opt/data
before load_hermes_dotenv: xxx-from-compose-environment
loaded: ['/opt/data/.env']
after  load_hermes_dotenv: xxx-from-dotenv-file
GREETING: only-in-env
```

ถือโค้ดเป็นหลัก: `-e` / `environment:` ใช้ได้เฉพาะ key ที่**ไม่มี**ใน `/opt/data/.env` (`GREETING` รอดเพราะไม่มีในไฟล์)

## 4. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้นยืนยันบน Windows แล้ว · CMD ธรรมดา (Win+R → `cmd`) · เปิด Docker Desktop ให้ Engine running ก่อน · ทำตามลำดับ **ในหน้าต่างเดียวกันตลอด** (กล่อง 11 ตั้งตัวแปรที่อยู่แค่ในหน้าต่างนี้)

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

1. **ทำไปเพื่ออะไร:** ได้โฟลเดอร์ `labs\12-env` ที่ยังอยู่ใน PR #30 (หลัง merge ใช้ `git switch main` + `git pull` แทน)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 30
   ```
4. **อธิบาย:** ดึง branch ของ PR #30 แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 12 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่าง):**
   ```text
   Switched to a new branch 'claude/project-thread-hi2rhg'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`

#### ขั้นที่ 3: เข้าโฟลเดอร์ทดลอง

1. **ทำไปเพื่ออะไร:** compose อ่าน `compose.yaml` **และ `.env`** ของโฟลเดอร์ปัจจุบัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   cd labs\12-env
   ```
4. **อธิบาย:** path สัมพัทธ์ต่อจากโฟลเดอร์ปัจจุบัน · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy\labs\12-env>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ทำขั้นที่ 2

#### ขั้นที่ 4: ดูว่ามีไฟล์อะไร

1. **ทำไปเพื่ออะไร:** เห็นว่ามี `.env.example` แต่ยัง**ไม่มี** `.env`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   dir
   ```
4. **อธิบาย:** `dir` = รายการไฟล์ (PowerShell ใช้ `ls` ได้) · ไฟล์ที่ชื่อขึ้นต้นด้วย `.` บน Windows ไม่ถูกซ่อน จึงเห็นใน `dir` ปกติ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 3 ไฟล์ `.env.example`, `app.env`, `compose.yaml`
6. **ถ้า error:** เห็น `.env` อยู่แล้ว = เคยสร้างไว้ ลบด้วย `del .env` ก่อน (ไฟล์นี้ไม่ได้อยู่ใน Git)

#### ขั้นที่ 5: อ่าน compose.yaml

1. **ทำไปเพื่ออะไร:** หาจุดที่ใช้ `${...}`, `environment:` และ `env_file:`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   type compose.yaml
   ```
4. **อธิบาย:** `type` = แสดงเนื้อไฟล์ · จุดที่ต้องดู: `image: alpine:${ALPINE_TAG:-3.24.4}`, `env_file: - app.env`, `GREETING: ${GREETING:-hello-from-default}`, `COLOR: blue`, `FAKE_API_KEY: ${FAKE_API_KEY:?...}` และสคริปต์ที่พิมพ์ env ด้วย `$$` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เนื้อไฟล์ ขึ้นต้นด้วย `# labs/12-env/compose.yaml` (ภาษาไทยในคอมเมนต์อาจเพี้ยนใน CMD เปิด `code compose.yaml` จะอ่านชัด)
6. **ถ้า error:** `The system cannot find the file specified.` = อยู่ผิดโฟลเดอร์ ดูขั้นที่ 3

#### ขั้นที่ 6: config ตอนยังไม่มี .env (ตั้งใจให้ error) 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า `${FAKE_API_KEY:?...}` หยุดทุกคำสั่งถ้ายังไม่ได้ใส่ค่า
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   docker compose config
   ```
4. **อธิบาย:** `config` = อ่าน `compose.yaml` + `.env` + ตัวแปรใน CMD แล้วพิมพ์ไฟล์หลังแทนค่า **ไม่สร้างอะไร** · ตอนนี้ไม่มี `FAKE_API_KEY` ที่ไหนเลย `:?` จึงหยุด (`up` ก็จะหยุดแบบเดียวกัน) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   error while interpolating services.show.environment.FAKE_API_KEY: required variable FAKE_API_KEY is missing a value: FAKE_API_KEY is missing - run copy .env.example .env
   ```
   📋 แปะคำว่า `required variable FAKE_API_KEY is missing a value` หรือ "ผ่าน"
6. **ถ้า error:** ไม่ error แต่พิมพ์ไฟล์ออกมา = มี `.env` อยู่แล้ว หรือเคย `set FAKE_API_KEY=...` ในหน้าต่างนี้ (เช็ก `echo %FAKE_API_KEY%`) ไม่เสียหาย ไปขั้นต่อไปได้

#### ขั้นที่ 7: สร้าง .env จากต้นแบบ

1. **ทำไปเพื่ออะไร:** ให้ compose มีค่าสำหรับแทน `${...}` (ค่าปลอมทั้งหมด)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   copy .env.example .env
   ```
4. **อธิบาย:** `copy ต้นทาง ปลายทาง` = คัดลอกไฟล์ (PowerShell: `Copy-Item`) · ได้ `.env` 3 ค่า: `ALPINE_TAG=3.24.4`, `GREETING=hello-from-dotenv`, `FAKE_API_KEY=xxx-not-a-real-key` (ดูด้วย `type .env`) · แบบเดียวกับที่ Hermes คัดลอก `.env.example` ไปเป็น `/opt/data/.env` ตอนบูตแรก (`stage2-hook.sh:425`) · `.gitignore` กัน `.env` ไว้ `git status` จะไม่เห็นไฟล์นี้ · เปลี่ยนอะไร: มีไฟล์ใหม่ `.env` บนเครื่อง · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
           1 file(s) copied.
   ```
6. **ถ้า error:** `The system cannot find the file specified.` = อยู่ผิดโฟลเดอร์ · `Overwrite .env? (Yes/No/All):` = มีอยู่แล้ว ตอบ `Yes` · undo: `del .env` (ขั้นที่ 19)

#### ขั้นที่ 8: config หลังมี .env 📋

1. **ทำไปเพื่ออะไร:** เห็นไฟล์หลังแทนค่า และเห็นว่า `env_file:` ถูกรวมเข้า `environment:`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   docker compose config
   ```
4. **อธิบาย:** เหมือนขั้นที่ 6 แต่ตอนนี้มี `.env` · ดู 4 จุด: `image: alpine:3.24.4` (แทนจาก `ALPINE_TAG`) · `GREETING: hello-from-dotenv` (จาก `.env` ไม่ใช่ default) · `APP_MODE: lesson` (จาก `app.env`) · `COLOR: blue` (`environment:` ชนะ `red` ใน `app.env`) · `$$` ยังเป็น `$$` เพราะ config พิมพ์ในรูปที่ compose อ่านซ้ำได้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตัดส่วน command):**
   ```text
   name: lesson12
   services:
     show:
       command:
         ...
       environment:
         APP_MODE: lesson
         COLOR: blue
         FAKE_API_KEY: xxx-not-a-real-key
         GREETING: hello-from-dotenv
       image: alpine:3.24.4
   ```
   📋 แปะบรรทัด `GREETING:` และ `image:`
6. **ถ้า error:** ยัง error `required variable` = `.env` ไม่ได้อยู่ในโฟลเดอร์นี้ ดู `dir` · `GREETING: hello-from-default` = ใน `.env` ไม่มีบรรทัด `GREETING=` หรือมีเว้นวรรครอบ `=`

#### ขั้นที่ 9: เปิด project

1. **ทำไปเพื่ออะไร:** สร้าง container `lesson12-show-1` ด้วย env ชุดนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** แบบบท 11 · env ถูกฝังใน container ตอนสร้าง (`Config.Env`) · `alpine:3.24.4` มีจากบท 10 ไม่ต้องดาวน์โหลด · เปลี่ยนอะไร: มี network `lesson12_default` และ container `lesson12-show-1`
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Network lesson12_default Created
    Container lesson12-show-1 Created
    Container lesson12-show-1 Started
   ```
6. **ถ้า error:** `Conflict. The container name "/lesson12-show-1" is already in use` = `docker rm -f lesson12-show-1` แล้วรันใหม่ · undo: `docker compose down` (ขั้นที่ 18)

#### ขั้นที่ 10: ดู env ที่ container ได้จริง 📋

1. **ทำไปเพื่ออะไร:** เทียบ env ใน container กับ `.env` ว่าอะไรเข้าไป อะไรไม่เข้า
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   docker compose logs show
   ```
4. **อธิบาย:** `logs show` = output ของ service `show` (ไม่มี `-f` = พิมพ์แล้วจบ) · สคริปต์ใน container พิมพ์ env 5 ชื่อที่สนใจ · **`ALPINE_TAG` ไม่อยู่ใน container** แม้อยู่ใน `.env` เพราะ `.env` ของ compose ใช้แทนค่า `${...}` เท่านั้น ไม่ได้ส่งเข้า container ทั้งไฟล์ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   show-1  | --- env in container ---
   show-1  | APP_MODE=lesson
   show-1  | COLOR=blue
   show-1  | FAKE_API_KEY=xxx-not-a-real-key
   show-1  | GREETING=hello-from-dotenv
   show-1  | ALPINE_TAG in container? no
   ```
   📋 แปะบรรทัด `COLOR=` และ `ALPINE_TAG in container?`
6. **ถ้า error:** ไม่มี output = container ยังไม่เริ่ม รอ 2 วินาทีแล้วรันใหม่ · `no such service: show` = อยู่ผิดโฟลเดอร์

#### ขั้นที่ 11: ตั้งตัวแปรใน CMD

1. **ทำไปเพื่ออะไร:** ใส่ค่า `GREETING` ที่สำคัญกว่า `.env`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   set GREETING=hello-from-cmd
   ```
4. **อธิบาย:** `set ชื่อ=ค่า` = ตั้ง env ของ**หน้าต่าง CMD นี้เท่านั้น** ปิดหน้าต่างแล้วหาย · ไม่ใส่เครื่องหมายคำพูดและ**ห้ามเว้นวรรค**รอบ `=` (CMD เก็บช่องว่างเป็นส่วนหนึ่งของชื่อ/ค่า) · PowerShell ใช้ `$env:GREETING="hello-from-cmd"` แทน · `docker compose` ที่รันจากหน้าต่างนี้จะเห็นค่านี้และให้มันชนะ `.env` · เปลี่ยนอะไร: เฉพาะหน้าต่างนี้ ไม่แตะไฟล์ใด
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** ไม่มี error ที่พบบ่อย · undo: `set GREETING=` (ขั้นที่ 17) หรือปิดหน้าต่าง

#### ขั้นที่ 12: เช็กตัวแปร

1. **ทำไปเพื่ออะไร:** ยืนยันว่าหน้าต่างนี้มี `GREETING` แล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   echo %GREETING%
   ```
4. **อธิบาย:** `%ชื่อ%` = อ่านค่าตัวแปรใน CMD (PowerShell: `$env:GREETING`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
   hello-from-cmd
   ```
6. **ถ้า error:** เห็น `%GREETING%` ตรง ๆ = ยังไม่ได้ตั้ง หรือเปิดหน้าต่างใหม่ ทำขั้นที่ 11 อีกครั้ง

#### ขั้นที่ 13: restart (ยังไม่ได้ค่าใหม่)

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่า `restart` ไม่อ่านค่าใหม่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   docker compose restart show
   ```
4. **อธิบาย:** หยุดแล้วเริ่ม container **ตัวเดิม** ที่ env ฝังไว้แล้วตั้งแต่ขั้นที่ 9 (บท 11) · เปลี่ยนอะไร: โปรแกรมเริ่มใหม่ พิมพ์ env อีกรอบ
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson12-show-1 Restarting
    Container lesson12-show-1 Started
   ```
6. **ถ้า error:** `no such service` = อยู่ผิดโฟลเดอร์

#### ขั้นที่ 14: ค่าหลัง restart 📋

1. **ทำไปเพื่ออะไร:** ดูเฉพาะบรรทัด `GREETING`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   docker compose logs show | findstr GREETING
   ```
4. **อธิบาย:** `|` = ส่ง output ไปให้ `findstr` กรองเฉพาะบรรทัดที่มีคำว่า `GREETING` (บท 11) · เห็น 2 บรรทัด = boot ครั้งแรก + หลัง restart · **ยังเป็น `hello-from-dotenv` ทั้งคู่** = restart ไม่ได้อ่านค่าใหม่ (`docker.md:300`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   show-1  | GREETING=hello-from-dotenv
   show-1  | GREETING=hello-from-dotenv
   ```
   📋 แปะ 2 บรรทัดนี้
6. **ถ้า error:** เห็นบรรทัดเดียว = restart ยังไม่เสร็จ รอ 2 วินาทีแล้วรันใหม่

#### ขั้นที่ 15: up -d (สร้างใหม่) 📋

1. **ทำไปเพื่ออะไร:** ให้ container ได้ค่าใหม่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env` (หน้าต่างเดิมที่ `set` ไว้)
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** compose แทนค่าใหม่ → `GREETING` เป็น `hello-from-cmd` → `config-hash` เปลี่ยน → ลบตัวเก่าสร้างใหม่ (recreate บท 11) · เปลี่ยนอะไร: container ตัวใหม่ (log เก่าหาย)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson12-show-1 Recreate
    Container lesson12-show-1 Recreated
    Container lesson12-show-1 Starting
    Container lesson12-show-1 Started
   ```
   📋 แปะบรรทัด `Recreated`
6. **ถ้า error:** ได้ `Running` แทน `Recreated` = compose ไม่เห็นค่าใหม่ (เปิดหน้าต่างใหม่หลัง `set`) ทำขั้นที่ 11-12 ในหน้าต่างนี้แล้วรันใหม่

#### ขั้นที่ 16: ค่าหลังสร้างใหม่ 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่าตัวแปรใน CMD ชนะ `.env`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   docker compose logs show | findstr GREETING
   ```
4. **อธิบาย:** เหมือนขั้นที่ 14 · container ใหม่จึงเหลือบรรทัดเดียว · ลำดับ: CMD > `.env` > default · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   show-1  | GREETING=hello-from-cmd
   ```
   📋 แปะบรรทัดนี้
6. **ถ้า error:** ยังเป็น `hello-from-dotenv` = ขั้นที่ 15 ได้ `Running` ดูขั้นที่ 15

#### ขั้นที่ 17: ลบตัวแปรใน CMD

1. **ทำไปเพื่ออะไร:** ไม่ให้ค่าค้างไปกวนคำสั่งอื่นในหน้าต่างนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   set GREETING=
   ```
4. **อธิบาย:** `set ชื่อ=` (ไม่มีค่าหลัง `=`) = ลบตัวแปรออกจากหน้าต่างนี้ (PowerShell: `Remove-Item Env:GREETING`) · เปลี่ยนอะไร: เฉพาะหน้าต่างนี้
5. **ผลที่ควรเห็น:** ไม่มี output · `echo %GREETING%` จะพิมพ์ `%GREETING%`
6. **ถ้า error:** ไม่มี error ที่พบบ่อย

#### ขั้นที่ 18: down

1. **ทำไปเพื่ออะไร:** ลบ container และ network ของ `lesson12`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   docker compose down
   ```
4. **อธิบาย:** แบบบท 11 · ต้องรันก่อนลบ `.env` เพราะ `down` ก็แทนค่า `${FAKE_API_KEY:?}` ด้วย (ไม่มี `.env` จะ error) · ไม่ลบ image · เปลี่ยนอะไร: กลุ่ม `lesson12` หายจาก Docker Desktop
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson12-show-1 Removed
    Network lesson12_default Removed
   ```
6. **ถ้า error:** `required variable FAKE_API_KEY is missing` = ลบ `.env` ไปก่อนแล้ว ทำขั้นที่ 7 ใหม่แล้ว `down` อีกครั้ง

#### ขั้นที่ 19: ลบ .env ของบทนี้

1. **ทำไปเพื่ออะไร:** เก็บกวาดไฟล์ที่บทนี้สร้าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   del .env
   ```
4. **อธิบาย:** `del` = ลบไฟล์ (ไม่ผ่าน Recycle Bin) · ลบเฉพาะ `.env` ในโฟลเดอร์นี้ `.env.example` ยังอยู่ · เปลี่ยนอะไร: ไฟล์ `.env` หาย · GitHub ไม่เปลี่ยน (ไม่เคยขึ้น)
5. **ผลที่ควรเห็น:** ไม่มี output · `dir` เหลือ 3 ไฟล์แบบขั้นที่ 4
6. **ถ้า error:** `Could Not Find ...\.env` = ไม่มีไฟล์แล้ว ไม่เป็นไร

#### ขั้นที่ 20: กลับไปที่ root ของ repo

1. **ทำไปเพื่ออะไร:** ขั้นต่อไปและขั้นตอน GitHub รันที่ root
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\12-env`
3. **คำสั่ง:**
   ```cmd
   cd ..\..
   ```
4. **อธิบาย:** `..` = โฟลเดอร์แม่ ขึ้นไปสองชั้น · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy>`
6. **ถ้า error:** ไปผิดที่ = `cd /d D:\hermes-learn\hermes-anatomy`

#### ขั้นที่ 21: หา HERMES_HOME ใน Dockerfile ของ Hermes 📋

1. **ทำไปเพื่ออะไร:** เห็นด้วยตาว่า image ของ Hermes ตั้ง env `HERMES_HOME=/opt/data` ไว้ ซึ่งบอก Hermes ว่าจะไปหา `.env` ที่ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /c:"ENV HERMES_HOME" upstream\hermes-agent\Dockerfile
   ```
4. **อธิบาย:** `findstr` = ค้นข้อความในไฟล์ · `/n` = แสดงเลขบรรทัด · `/c:"..."` = ค้นทั้งวลีรวมช่องว่าง (ไม่มี `/c:` findstr จะแยกเป็น 2 คำแบบ OR) · `upstream\hermes-agent\Dockerfile` = Dockerfile ใน submodule ที่ปักหมุด · `ENV` ใน Dockerfile = env ที่ฝังใน image ทุก container ได้ค่านี้ (ชั้นล่างสุดของ ②) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ด้วย `grep -n`):**
   ```text
   503:ENV HERMES_HOME=/opt/data
   ```
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `FINDSTR: Cannot open ...` = submodule ว่าง รัน `git submodule update --init` แล้วลองใหม่

#### ขั้นที่ 22: ดูต้นแบบ .env ของ Hermes

1. **ทำไปเพื่ออะไร:** เห็นว่า `.env.example` ของ Hermes เขียน key แบบเดียวกับ `.env.example` ของเรา (และปิดด้วย `#` ไว้)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /c:"OPENROUTER_API_KEY=" upstream\hermes-agent\.env.example
   ```
4. **อธิบาย:** ไฟล์นี้ (542 บรรทัด) คือที่ Hermes คัดลอกไปเป็น `/opt/data/.env` ตอนบูตแรก (`stage2-hook.sh:425`) · `#` ข้างหน้า = ยังไม่เปิดใช้ ในบท 22 จะใส่ key จริงที่ `D:\hermes-learn\hermes-data\.env` (ไม่ใช่ใน repo) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
   17:# OPENROUTER_API_KEY=
   ```
6. **ถ้า error:** เหมือนขั้นที่ 21

## 5. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11 · รายละเอียด 6 ส่วนครบในหน้าเว็บหัวข้อ 7 · **ทำหลังแปะผลจริงและ Claude อัปเดต PR แล้วเท่านั้น**

1. **ดูเว็บบท 12 ก่อน merge:** `docker compose up -d` แล้วเปิด `http://127.0.0.1:8080/lessons/12-compose-env.html` · บนเครื่อง: มี container `hermes-anatomy-web-1` · GitHub: ไม่เปลี่ยน
2. **ดึงการแก้ล่าสุดของ PR:** `git pull` (บน branch ของ PR) · บนเครื่อง: ได้ commit ผลจริงจาก Windows
3. **เช็ก build ของ PR:** `gh pr checks 30` ต้องเห็น `build` `pass`
4. **merge:** `gh pr merge 30 --merge` · GitHub: `main` ได้บท 12 · undo: ปุ่ม Revert ในหน้า PR
5. **กลับ main:** `git switch main`
6. **ดึงของล่าสุด:** `git pull`
7. **submodule:** `git submodule update --init` (หมุดไม่เปลี่ยน ไม่มี output)
8. **เช็ก:** `git log --oneline -5` บนสุดเป็น `Merge pull request #30 ...` และ `git status` = clean
9. **ติด tag:** `gh release create lesson-12 --target main --title "Lesson 12" --generate-notes` · undo: `gh release delete lesson-12 --cleanup-tag`
10. **สร้าง /v/12/ (หลังติด tag):** `gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main`
11. **ปิดเว็บ:** `docker compose down`

## 6. Checklist

- [ ] ไม่มี `.env` → `config` error `required variable FAKE_API_KEY` 📋
- [ ] มี `.env` → `config` เห็น `GREETING: hello-from-dotenv` และ `image: alpine:3.24.4` 📋
- [ ] log: `COLOR=blue` และ `ALPINE_TAG in container? no` 📋
- [ ] หลัง `restart` ยังเป็น `hello-from-dotenv` 📋 · หลัง `up -d` เป็น `hello-from-cmd` 📋
- [ ] `down` + `del .env` แล้วไม่เหลือของ `lesson12`
- [ ] เจอ `503:ENV HERMES_HOME=/opt/data` 📋
- [ ] ตอบ quiz ครบ
- [ ] แปะผลจริง → Claude อัปเดต PR → merge PR #30, ติด tag `lesson-12`, รัน `gh workflow run pages.yml`

## 7. Quiz

1. ใส่ `ALPINE_TAG=3.24.4` ใน `.env` ข้าง `compose.yaml` แล้ว container เห็น `ALPINE_TAG` ไหม → **ไม่เห็น** `.env` ของ compose ใช้แทนค่า `${...}` ในไฟล์เท่านั้น จะเข้า container ต้องอ้างใน `environment:`
2. `GREETING` มีทั้งใน `set` ของ CMD และใน `.env` ค่าไหนชนะ → **ค่าใน CMD** (shell > `.env` > default)
3. แก้ค่าใน `.env` แล้วอยากให้ container ได้ค่าใหม่ → **`docker compose up -d`** (recreate) ไม่ใช่ `restart` (`docker.md:300`)
4. ใส่ `OPENROUTER_API_KEY` ทั้งใน `environment:` ของ compose และใน `D:\hermes-learn\hermes-data\.env` Hermes ใช้ค่าไหน → **ค่าใน `hermes-data\.env`** (`/opt/data/.env`) เพราะ `load_hermes_dotenv()` โหลดแบบ override=True (`env_loader.py:966`, `:1063`) docs `docker.md:553` เขียนกลับกัน ถือโค้ดเป็นหลัก
5. ควรเก็บ API key ของ Hermes ไว้ที่ไหน → **`D:\hermes-learn\hermes-data\.env`** ไม่ใช่ใน `compose.yaml` (ขึ้น Git ได้ และเห็นใน `docker compose config` / `docker inspect`)

## 8. คำถามค้าง

- ปิดแล้ว: ผู้เรียนรันทุกขั้นบน Windows ผ่าน (Docker Desktop 4.55) รวม `set` + `up -d` (recreate), error ของ `${VAR:?}` และ `findstr GREETING`
- จุดที่ docs ขัดกับโค้ด: `docker.md:553` ("Direct `-e` flags override values from `.env`") ขัดกับ `env_loader.py:966`/`:1063`, `stage2-hook.sh:456` และ `docker.md:274` ทดสอบจริงกับ image v0.23.6 แล้ว `.env` ชนะ (หัวข้อ 3)
- สำหรับบท 20: `hermes-docker\.env` จะมีแค่ค่าที่ไม่ลับ (tag ของ image, ชื่อ container ที่ไม่ชนกับ `hermes` ที่มีอยู่แล้ว) ส่วน API key อยู่ที่ `hermes-data\.env` เท่านั้น

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 9. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| interpolation (`${VAR}`) | compose แทนค่า `${ชื่อ}` ใน `compose.yaml` ด้วยค่าจาก `.env` ข้างไฟล์หรือ environment ของ shell ก่อนส่งให้ Engine | เหมือนจดหมายเวียนที่เว้นช่อง "เรียน ____" แล้วเติมชื่อแต่ละคนตอนพิมพ์ |
| `.env` ของ compose | ไฟล์ข้าง `compose.yaml` ที่ `docker compose` อ่านเพื่อแทนค่า `${...}` ค่าที่ไม่ถูกอ้างในไฟล์จะไม่เข้า container | เหมือนกระดาษโน้ตที่ช่างใช้กรอกแบบ ไม่ได้ติดไปกับบ้านที่สร้างเสร็จ |
| `environment:` / `env_file:` | ค่าที่ส่งเข้าไปเป็น environment variable ใน container จริง โปรแกรมข้างในอ่านได้ ดูได้ด้วย `docker compose exec ... env` | เหมือนของที่ใส่ไว้ในห้องก่อนแขกเข้าพัก แขกในห้องหยิบใช้ได้ |
| `${VAR:?ข้อความ}` | บังคับว่าต้องมีค่านี้ ถ้าไม่มี compose หยุดพร้อมข้อความที่เขียนไว้ แทนการใช้ค่าว่างแบบเงียบ ๆ | เหมือนแบบฟอร์มที่ช่องสำคัญมีดอกจัน ไม่กรอกก็ส่งไม่ได้ |
| ลำดับค่า (precedence) | ถ้าตั้งชื่อเดียวกันหลายที่ ค่าจาก environment ของ shell ชนะ `.env` และ `environment:` ชนะ `env_file:` ต้องรู้ลำดับนี้เวลาค่าไม่เป็นอย่างที่คิด | เหมือนคำสั่งจากหัวหน้าใหญ่ชนะคำสั่งหัวหน้าทีม ถ้าสั่งเรื่องเดียวกันไม่ตรงกัน |
| secret | ค่าลับ เช่น API key หรือ token เก็บใน `.env` เท่านั้น ห้ามใส่ใน `compose.yaml`, issue, PR หรือแชต และต้องมี `.gitignore` กันไม่ให้ขึ้น GitHub | เหมือนรหัส ATM จดไว้ในที่ลับของตัวเอง ไม่เขียนไว้บนบัตร |
| `.gitignore` | ไฟล์ที่บอก Git ว่าไฟล์ไหนไม่ต้องติดตาม เช่น `.env` และ `hermes-data` จะได้ไม่เผลอ commit ขึ้น GitHub | เหมือนป้าย "ห้ามนำออก" ติดที่ลิ้นชัก คนเก็บของขนย้ายจะข้ามลิ้นชักนี้ |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [environment variable](01-open-cmd.md) (บท 01) · [compose.yaml (YAML)](09-run-site.md) (บท 09)
<!-- glossary:end -->
