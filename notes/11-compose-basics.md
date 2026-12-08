# บท 11: compose เบื้องต้น (up, down, ps, logs, restart, pull)

- Phase 1: พื้นฐาน Docker · anatomy: `docker` · shell: CMD · issue [#26](https://github.com/jjayna001z/hermes-anatomy/issues/26) · PR #27
- หน้าเว็บ: `site/lessons/11-compose-basics.html` (ล่าสุด) และ `/v/11/` (snapshot หลังติด tag `lesson-11`)
- ไฟล์ทดลอง: `labs/11-compose/compose.yaml`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

บท 09 ใช้ compose เปิดเว็บไปแล้ว บทนี้ฝึกคำสั่งหลัก 6 ตัวกับ project เล็ก ๆ ชื่อ `lesson11` ที่มี service เดียวคือ `ticker` (อาศัย `alpine:3.24.4` จากบท 10) ซึ่งพิมพ์ `boot #N` ตอนเริ่ม แล้วพิมพ์ `tick` ทุก 2 วินาที ตัวเลข `boot #N` ทำให้เห็นด้วยตาว่า container เป็น**ตัวเดิม**หรือ**ตัวใหม่**
ทั้งหมดนี้คือคำสั่งที่จะใช้กับ Hermes ตั้งแต่บท 20: เปิด (`up -d`), ดูสถานะ (`ps`), ดู log (`logs -f`), รีสตาร์ต (`restart`), อัปเดต (`pull` + `up -d`), ปิด (`down`)

> **ยืนยันบน Windows แล้วทุกขั้น** (ผู้เรียนรันผ่าน 2026-12-04) · output ที่แสดงเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux, 2026-12-04) บน Docker Desktop หน้าตาอาจต่างเล็กน้อย (เช่นมี ✔ และเวลา) · hostname ของ container สุ่มใหม่ทุกตัว
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก หรือพิมพ์ "ผ่าน" · เปิด Docker Desktop ให้ Engine running ก่อน
> **ปลอดภัยกับของเดิมในเครื่อง:** ทุกอย่างที่บทนี้สร้างชื่อขึ้นต้นด้วย `lesson11` และคำสั่ง `docker compose` ทำงานกับ project ของโฟลเดอร์ปัจจุบันเท่านั้น ไม่แตะ container อื่น (grafana, postgres, `hermes` ฯลฯ)

## 1. ภาพรวม

| คำสั่ง | ทำอะไร | image | container | network |
|---|---|---|---|---|
| `docker compose pull` | ดาวน์โหลด image ตามที่เขียนใน `image:` (มีแล้วและ tag ไม่ขยับ = ไม่โหลดซ้ำ) | ได้ใหม่ถ้ามีเวอร์ชันใหม่ | ไม่แตะ | ไม่แตะ |
| `docker compose up -d` | สร้างสิ่งที่ยังไม่มี แล้วเริ่ม · ตัวที่มีอยู่และไฟล์ไม่เปลี่ยน = ปล่อยไว้ (`Running`) · image หรือค่าใน compose เปลี่ยน = ลบแล้วสร้างใหม่ (recreate) | ใช้ (pull ให้ถ้าไม่มี) | สร้าง / เริ่ม / สร้างใหม่ | สร้าง `<project>_default` |
| `docker compose ps` | สถานะ container ของ project นี้ (`-a` = รวมตัวที่หยุด) | ไม่แตะ | ไม่แตะ | ไม่แตะ |
| `docker compose logs -f` | ดู output (stdout/stderr) ของ container `-f` = ตามดูสด · `Ctrl+C` = เลิกดู **ไม่ได้หยุด container** | ไม่แตะ | ไม่แตะ | ไม่แตะ |
| `docker compose restart` | หยุด (ส่ง SIGTERM) แล้วเริ่ม container **ตัวเดิม** ชั้นเขียนได้และ log เก่ายังอยู่ ไม่อ่าน compose.yaml ใหม่ | ไม่แตะ | ตัวเดิม | ไม่แตะ |
| `docker compose down` | หยุดแล้ว**ลบ** container และ network ของ project | **ยังอยู่** | ลบ (ไฟล์ในชั้นเขียนได้ + log หาย) | ลบ |

1. **project:** compose มองหนึ่งโฟลเดอร์ + `compose.yaml` เป็นหนึ่ง project ชื่อมาจาก `name:` ในไฟล์ (ไม่มี = ชื่อโฟลเดอร์) ชื่อ container = `<project>-<service>-<ลำดับ>` เช่น `lesson11-ticker-1` · ชื่อ network = `<project>_default` · compose ติดป้าย (label) `com.docker.compose.project=lesson11` ไว้ที่ container จึงรู้ว่าตัวไหนเป็นของตัวเอง
2. **service ≠ container:** ในคำสั่งใช้ชื่อ **service** (`ticker`) ไม่ใช่ชื่อ container (`lesson11-ticker-1`) · upstream ตั้ง `container_name: hermes` ให้ service `gateway` (`docker-compose.windows.yml:13`, `:15`) ชื่อ container จึงตายตัว
3. **restart (คำสั่ง) ≠ `restart:` (ค่าในไฟล์):** `docker compose restart` = สั่งรีสตาร์ตเดี๋ยวนี้ · `restart: unless-stopped` ใน `docker-compose.windows.yml:16` = นโยบาย (restart policy) ให้ Docker เปิด container ให้เองเมื่อมันตายหรือเมื่อ Docker Desktop เปิดใหม่ ยกเว้นเราสั่ง stop เอง · `lesson11` ไม่ใส่นโยบายนี้ จะได้ไม่เปิดเองค้างในเครื่อง
4. **restart ไม่อ่านไฟล์ใหม่:** ถ้าแก้ `compose.yaml` (เช่น environment) ต้อง `up -d` ให้ recreate docs ของ Hermes บอกตรง ๆ ว่า "a container's environment cannot change on restart" (`docker.md:300`) บท 12 ลองจริง
5. **อัปเดต Hermes = `pull` แล้ว `up -d`** (`docker.md:816`, `:835-836`): pull ได้ image ใหม่ → up -d เห็นว่า image เปลี่ยน → ลบ container เก่าสร้างใหม่ ข้อมูลไม่หายเพราะอยู่ใน `/opt/data` (bind mount) ไม่ได้อยู่ในชั้นเขียนได้ของ container (บท 10) · ส่วน `docker logs` หายเมื่อ container ถูกลบ (`docker.md:538`) Hermes จึงเขียน log ลงไฟล์ใน `/opt/data/logs` ด้วย

## 2. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `name:` | string | ชื่อ project (`lesson11`) นำหน้าชื่อ container และ network | ผู้เขียน `compose.yaml` | `docker compose` ทุกคำสั่ง | ไม่มี | `labs\11-compose\compose.yaml` |
| `services.ticker.image` | `ชื่อ:tag` | image ที่ใช้ (`alpine:3.24.4`) | ผู้เขียน `compose.yaml` | `pull`, `up` | ไม่มี | `labs\11-compose\compose.yaml` |
| `services.ticker.command` | list | คำสั่งแทน `CMD` ของ image (`sh -c "..."`) · `$$` = `$` หนึ่งตัว | ผู้เขียน `compose.yaml` | engine ตอนสร้าง container | ไม่มี | `labs\11-compose\compose.yaml` |
| NAME ของ `compose ps` | `<project>-<service>-<n>` | `lesson11-ticker-1` | compose | ผู้เรียน, `docker ps` | ไม่มี | ไม่มี |
| SERVICE | string | ชื่อ service ที่ใช้ในคำสั่ง (`ticker`) | `compose.yaml` | `logs`, `restart` | ไม่มี | ไม่มี |
| CREATED / STATUS | เวลา | CREATED = ตอนสร้าง container · STATUS `Up 3 seconds` = เริ่มล่าสุดเมื่อไร หลัง `restart` CREATED เดิม STATUS ใหม่ | engine | ผู้เรียน | ไม่มี | ไม่มี |
| บรรทัด log | `<service>-<n>  \| ข้อความ` | output ของโปรแกรมใน container | โปรแกรมใน container (stdout) | `docker compose logs` | ไม่มี (engine เก็บแยก) | ไม่มี (หายเมื่อ `down`) |
| `/boots.txt` | ไฟล์ข้อความ บรรทัดละ boot | นับว่า container ตัวนี้เริ่มกี่ครั้ง | สคริปต์ `ticker` | สคริปต์ `ticker` | `/boots.txt` (ชั้นเขียนได้) | ไม่มี (หายเมื่อ `down`) |
| label `com.docker.compose.project` | string | ป้ายที่ compose ใช้หา container ของ project | compose ตอน `up` | `ps`, `logs`, `down` | ไม่มี | ไม่มี |
| label `com.docker.compose.config-hash` | sha256 | ลายนิ้วมือของค่าตั้ง service ถ้าไฟล์เปลี่ยน hash เปลี่ยน → `up -d` recreate | compose ตอน `up` | `up` | ไม่มี | ไม่มี |
| network `lesson11_default` | bridge network | วงแลนเสมือนของ project (บท 14) | `up` | engine | ไม่มี | ไม่มี |

## 3. อ้างอิงโค้ด

repo นี้:
- `labs/11-compose/compose.yaml:12` `name: lesson11` · `:15-16` service `ticker` บน `alpine:3.24.4` · `:23-24` เขียน `/boots.txt` แล้วพิมพ์ `boot #N` · `:25` `trap ... TERM` = ตอบสัญญาณหยุด (SIGTERM) ทันที ไม่งั้น `restart` / `down` ต้องรอ 10 วินาทีแล้วโดนฆ่า (`Exited (137)` จากบท 10)

upstream (a6d60eda):
- `docker-compose.windows.yml:10` `docker compose -f docker-compose.windows.yml up -d` = `-f` เลือกไฟล์ที่ชื่อไม่ใช่ `compose.yaml` (ของเราใช้ชื่อมาตรฐานจึงไม่ต้องใส่)
- `docker-compose.windows.yml:13` service `gateway` · `:15` `container_name: hermes` · `:16` `restart: unless-stopped` · `:28-29` `depends_on: - gateway` = `up` เริ่ม gateway ก่อน dashboard
- `website/docs/user-guide/docker.md:588` "Start with `docker compose up -d` and view logs with `docker compose logs -f`."
- `website/docs/user-guide/docker.md:816` "Pull the latest image and recreate the container." · `:835-836` `docker compose pull` / `docker compose up -d`
- `website/docs/user-guide/docker.md:538` "`docker logs` only retains output from the current container's lifetime (and is wiped on `docker rm`)"
- `website/docs/user-guide/docker.md:300` "a container's environment cannot change on restart"
- `website/docs/user-guide/docker.md:343-344` `docker compose up -d --remove-orphans` / `docker compose restart gateway`
- `website/docs/user-guide/docker.md:78` "`docker stop` still shuts everything down cleanly" (s6-overlay รับ SIGTERM แล้วปิด gateway เรียบร้อย แบบเดียวกับ `trap` ของ `ticker`)
- `website/docs/user-guide/docker.md:809` `docker restart` และการ recreate ตอนอัปเดต (`docker compose up -d --force-recreate`) ไม่ทำให้ gateway หาย เพราะสถานะเก็บใน `gateway_state.json` ใต้ `$HERMES_HOME` (= `/opt/data`)

## 4. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้นยืนยันบน Windows แล้ว · CMD ธรรมดา (Win+R → `cmd`) · เปิด Docker Desktop ให้ Engine running ก่อน · ทำตามลำดับ

#### ขั้นที่ 1: ไปที่โฟลเดอร์ repo

1. **ทำไปเพื่ออะไร:** เริ่มจาก repo บทเรียน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```
4. **อธิบาย:** `cd` = เปลี่ยนโฟลเดอร์ · `/d` = เปลี่ยนไดรฟ์ด้วย · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่าง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ clone (บท 08)

#### ขั้นที่ 2: เอาไฟล์ทดลองจาก PR มา

1. **ทำไปเพื่ออะไร:** ได้โฟลเดอร์ `labs\11-compose` ที่ยังอยู่ใน PR #27 (หลัง merge ใช้ `git switch main` + `git pull` แทน)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 27
   ```
4. **อธิบาย:** `gh pr checkout 27` = ดึง branch ของ PR #27 แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 11 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่าง):**
   ```text
   Switched to a new branch 'claude/project-thread-uuijt8'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`

#### ขั้นที่ 3: เข้าโฟลเดอร์ทดลอง

1. **ทำไปเพื่ออะไร:** compose อ่าน `compose.yaml` ของ**โฟลเดอร์ปัจจุบัน** ต้องอยู่ในโฟลเดอร์ของ project `lesson11`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   cd labs\11-compose
   ```
4. **อธิบาย:** `labs\11-compose` = path แบบสัมพัทธ์ (ต่อจากโฟลเดอร์ปัจจุบัน) ใช้ `\` แบบ Windows · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy\labs\11-compose>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ทำขั้นที่ 2

#### ขั้นที่ 4: อ่าน compose.yaml

1. **ทำไปเพื่ออะไร:** รู้ว่า project นี้มีอะไร ก่อนสั่งรัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   type compose.yaml
   ```
4. **อธิบาย:** `type` = แสดงเนื้อไฟล์ (เหมือน `cat` ของ Linux) · จุดที่ต้องดู: `name: lesson11` (ชื่อ project), `ticker:` (ชื่อ service), `image: alpine:3.24.4`, `command:` (สคริปต์ที่พิมพ์ `boot #N` แล้ว `tick`) · `$$` ในไฟล์ = `$` ตัวเดียวตอนรัน (compose ใช้ `$` ตัวเดียวแทนค่าตัวแปร บท 12) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เนื้อไฟล์ ขึ้นต้นด้วย `# labs/11-compose/compose.yaml` (ภาษาไทยในคอมเมนต์อาจเพี้ยนใน CMD ไม่เป็นไร เปิดด้วย `code compose.yaml` จะอ่านได้ชัด)
6. **ถ้า error:** `The system cannot find the file specified.` = อยู่ผิดโฟลเดอร์ ดูขั้นที่ 3

#### ขั้นที่ 5: pull image ของ project 📋

1. **ทำไปเพื่ออะไร:** ให้ compose ดาวน์โหลด image ที่ทุก service ต้องใช้ (แบบเดียวกับตอนอัปเดต Hermes)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   docker compose pull
   ```
4. **อธิบาย:** `docker compose` = ใช้ `compose.yaml` ของโฟลเดอร์นี้ · `pull` = ถาม registry ว่า tag ใน `image:` ตอนนี้ชี้ไป digest อะไร ถ้าเครื่องมีแล้วก็ไม่ดาวน์โหลดซ้ำ · `alpine:3.24.4` มีแล้วจากบท 10 จึงเร็ว · เปลี่ยนอะไร: image (ถ้ามีเวอร์ชันใหม่) · container ไม่แตะ
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตอน image มีแล้ว):**
   ```text
    Image alpine:3.24.4 Pulling
    Image alpine:3.24.4 Pulled
   ```
   ไม่มีบรรทัด `Downloading` = ไม่ได้โหลดอะไรใหม่ (ถ้าลบ alpine ไปแล้วจะเห็นบรรทัด layer แบบบท 10 ไม่เป็นไร ~4 MB)
6. **ถ้า error:** `no configuration file provided: not found` = ไม่ได้อยู่ในโฟลเดอร์ที่มี `compose.yaml` · `error during connect` = Docker Desktop ยังไม่เปิด · `i/o timeout` = เน็ตช้า รันใหม่

#### ขั้นที่ 6: เปิด project 📋

1. **ทำไปเพื่ออะไร:** สร้าง network + container ของ `ticker` แล้วรันเบื้องหลัง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** `up` = สร้างสิ่งที่ยังไม่มีแล้วเริ่ม · `-d` = detached รันเบื้องหลัง หน้าต่างกลับมาพิมพ์ต่อได้ (ไม่ใส่ `-d` log จะไหลเต็มจอ และ `Ctrl+C` จะหยุด container) · เปลี่ยนอะไร: มี network `lesson11_default` และ container `lesson11-ticker-1` (เห็นในแท็บ Containers ของ Docker Desktop เป็นกลุ่ม `lesson11`)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Network lesson11_default Creating
    Network lesson11_default Created
    Container lesson11-ticker-1 Creating
    Container lesson11-ticker-1 Created
    Container lesson11-ticker-1 Starting
    Container lesson11-ticker-1 Started
   ```
   📋 แปะแค่บรรทัด `Container lesson11-ticker-1 Started`
6. **ถ้า error:** `Conflict. The container name "/lesson11-ticker-1" is already in use` = มี container ชื่อนี้ที่ compose ไม่ได้สร้าง (`down` ลบให้ไม่ได้) ดูด้วย `docker ps -a --filter name=lesson11` แล้วลบเฉพาะตัวนั้น `docker rm -f lesson11-ticker-1` แล้วรันใหม่ · undo: `docker compose down` (ขั้นที่ 13)

#### ขั้นที่ 7: ดูสถานะ 📋

1. **ทำไปเพื่ออะไร:** เช็กว่า container ของ project นี้รันอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   docker compose ps
   ```
4. **อธิบาย:** `ps` = container ของ project **นี้** เท่านั้น (ต่างจาก `docker ps` ที่แสดงทุกตัวในเครื่อง) · `NAME` = `<project>-<service>-<ลำดับ>` · `SERVICE` = ชื่อที่ใช้ในคำสั่ง · `CREATED` = ตอนสร้าง · `STATUS` = ตอนเริ่มล่าสุด · `PORTS` ว่างเพราะ `ticker` ไม่เปิด port · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   NAME                IMAGE           COMMAND                  SERVICE   CREATED                  STATUS                  PORTS
   lesson11-ticker-1   alpine:3.24.4   "sh -c 'echo boot >>…"   ticker    Less than a second ago   Up Less than a second
   ```
   📋 แปะแค่คำในช่อง STATUS (ต้องขึ้นต้นด้วย `Up`)
6. **ถ้า error:** ตารางว่าง = ยังไม่ได้ `up -d` หรืออยู่ผิดโฟลเดอร์ · STATUS เป็น `Exited` = แปะ `docker compose logs ticker` กลับมา

#### ขั้นที่ 8: up -d ซ้ำ

1. **ทำไปเพื่ออะไร:** เห็นว่า `up -d` ไม่สร้างใหม่ถ้าไม่มีอะไรเปลี่ยน (สั่งซ้ำได้ปลอดภัย)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** compose เทียบ image และ `config-hash` (ลายนิ้วมือของค่าตั้ง service) กับ container ที่มี ตรงกัน = ปล่อยไว้ · ถ้า `pull` ได้ image ใหม่หรือแก้ `compose.yaml` จะลบแล้วสร้างใหม่ (recreate) นี่คือเหตุผลที่อัปเดต Hermes ใช้ `pull` แล้ว `up -d` (`docker.md:835-836`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson11-ticker-1 Running
   ```
6. **ถ้า error:** เห็น `Recreate` = มีอะไรเปลี่ยนในไฟล์ (เช่นเผลอแก้) ไม่เสียหาย ไปขั้นต่อไปได้

#### ขั้นที่ 9: ดู log สด แล้วเลิกดู

1. **ทำไปเพื่ออะไร:** เห็น output ของโปรแกรมใน container แบบสด และรู้ว่า Ctrl+C ไม่ได้หยุด container
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   docker compose logs -f ticker
   ```
   ดูสัก 5 วินาที แล้วกด `Ctrl+C`
4. **อธิบาย:** `logs` = output (stdout/stderr) ที่ engine เก็บไว้ · `-f` = follow ตามดูบรรทัดใหม่ไปเรื่อย ๆ · `ticker` = ชื่อ service (ไม่ใส่ = ทุก service ใน project) · `ticker-1  |` หน้าบรรทัด = มาจาก container ไหน · `Ctrl+C` = เลิกดูแล้วกลับ prompt **container ยังรันต่อ** (ลอง `docker compose ps` ดูได้) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   ticker-1  | boot #1 hostname=0165cc60d86b
   ticker-1  | tick 1
   ticker-1  | tick 2
   ticker-1  | tick 3
   ```
   `boot #1` = container ตัวนี้เพิ่งเริ่มครั้งแรก · hostname = CONTAINER ID ย่อ (บท 10) ของคุณจะต่าง
6. **ถ้า error:** กด Ctrl+C แล้ว log ยังไหล = กดอีกครั้ง (ไม่ได้หยุด container) · ไม่มี output = container ไม่ได้รัน ดูขั้นที่ 7

#### ขั้นที่ 10: restart container ตัวเดิม

1. **ทำไปเพื่ออะไร:** หยุดแล้วเริ่มโปรแกรมใหม่ใน container ตัวเดิม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   docker compose restart ticker
   ```
4. **อธิบาย:** `restart` = ส่ง SIGTERM (สัญญาณขอให้หยุด) รอโปรแกรมจบ (สูงสุด 10 วินาที ไม่จบก็ฆ่า) แล้วเริ่มใหม่ **container ตัวเดิม** · ไม่อ่าน `compose.yaml` ใหม่ (แก้ไฟล์แล้วต้อง `up -d`) · `ticker` = ชื่อ service (ไม่ใส่ = ทุก service) · เทียบ Hermes: `docker compose restart gateway` (`docker.md:344`) · เปลี่ยนอะไร: โปรแกรมเริ่มใหม่ ไฟล์ในชั้นเขียนได้ยังอยู่
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson11-ticker-1 Restarting
    Container lesson11-ticker-1 Started
   ```
   เสร็จในไม่ถึง 1 วินาที เพราะสคริปต์ `trap` SIGTERM แล้วออกเอง
6. **ถ้า error:** รอ ~10 วินาทีกว่าจะเสร็จ = โปรแกรมไม่ตอบ SIGTERM จนโดนฆ่า (เกิดได้ถ้าแก้สคริปต์) ไม่เสียหาย

#### ขั้นที่ 11: ดูว่าเป็น container ตัวเดิม 📋

1. **ทำไปเพื่ออะไร:** เทียบเวลาสร้างกับเวลาเริ่ม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   docker compose ps
   ```
4. **อธิบาย:** `CREATED` ยังเป็นเวลาเดิม (สร้างตั้งแต่ขั้นที่ 6) แต่ `STATUS` เป็น `Up` ไม่กี่วินาที = container ตัวเดิมที่เพิ่งเริ่มใหม่ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   NAME                IMAGE           COMMAND                  SERVICE   CREATED          STATUS         PORTS
   lesson11-ticker-1   alpine:3.24.4   "sh -c 'echo boot >>…"   ticker    19 seconds ago   Up 3 seconds
   ```
   📋 แปะช่อง CREATED กับ STATUS
6. **ถ้า error:** CREATED กับ STATUS ใกล้กันมาก = ทำขั้นที่ 6-10 เร็วเกินไป รอ 30 วินาทีแล้วทำขั้นที่ 10-11 ใหม่

#### ขั้นที่ 12: หลักฐานใน log 📋

1. **ทำไปเพื่ออะไร:** ดูเฉพาะบรรทัด boot และ SIGTERM ใน log ทั้งหมด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   docker compose logs ticker | findstr "boot SIGTERM"
   ```
4. **อธิบาย:** `logs ticker` (ไม่มี `-f`) = พิมพ์ log ทั้งหมดแล้วจบ · `|` (pipe) = ส่ง output ของคำสั่งซ้ายไปให้คำสั่งขวา · `findstr` = คำสั่งค้นข้อความของ CMD (คล้าย `grep`) · `"boot SIGTERM"` = หลายคำคั่นด้วยช่องว่าง = แสดงบรรทัดที่มี**คำใดคำหนึ่ง** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ใช้ `grep -E "boot|SIGTERM"` แทน findstr):**
   ```text
   ticker-1  | boot #1 hostname=0165cc60d86b
   ticker-1  | got SIGTERM, bye
   ticker-1  | boot #2 hostname=0165cc60d86b
   ```
   `boot #2` = ไฟล์ `/boots.txt` ในชั้นเขียนได้ยังอยู่ (นับต่อจากเดิม) · hostname เดิม = container ตัวเดิม · log ของรอบก่อนก็ยังอยู่ · 📋 แปะ 3 บรรทัดนี้
6. **ถ้า error:** ไม่มี output = พิมพ์คำในเครื่องหมายคำพูดผิด (ตัวพิมพ์ใหญ่เล็กต้องตรง) · `FINDSTR: Cannot open` = ลืมเครื่องหมายคำพูด

#### ขั้นที่ 13: down ปิดและลบ 📋

1. **ทำไปเพื่ออะไร:** ปิด project แล้วลบ container และ network ของมัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   docker compose down
   ```
4. **อธิบาย:** `down` = stop (ส่ง SIGTERM) + ลบ container + ลบ network ที่ `up` สร้าง · **ไม่ลบ image** (`alpine:3.24.4` ยังอยู่) และไม่ลบอะไรนอก project `lesson11` · เทียบบท 10: เหมือน `docker rm` ไฟล์ในชั้นเขียนได้ (`/boots.txt`) และ log หายไปด้วย (`docker.md:538`) · เปลี่ยนอะไร: กลุ่ม `lesson11` หายจากแท็บ Containers ของ Docker Desktop
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson11-ticker-1 Stopping
    Container lesson11-ticker-1 Stopped
    Container lesson11-ticker-1 Removing
    Container lesson11-ticker-1 Removed
    Network lesson11_default Removing
    Network lesson11_default Removed
   ```
   📋 แปะบรรทัด `Removed` สองบรรทัด
6. **ถ้า error:** ไม่มี output = ไม่มีอะไรให้ลบ (down ไปแล้ว) · อย่าใช้ `docker compose down -v` หรือ `--rmi` ในบทนี้ (ลบ volume / image)

#### ขั้นที่ 14: เช็กว่าไม่เหลือ

1. **ทำไปเพื่ออะไร:** ยืนยันว่า project ไม่มี container เหลือ แม้ตัวที่หยุดแล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   docker compose ps -a
   ```
4. **อธิบาย:** `-a` = รวมตัวที่หยุดแล้ว · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   NAME      IMAGE     COMMAND   SERVICE   CREATED   STATUS    PORTS
   ```
   มีแค่หัวตาราง
6. **ถ้า error:** ยังเห็น `lesson11-ticker-1` = รัน `docker compose down` อีกครั้ง

#### ขั้นที่ 15: up -d อีกรอบ

1. **ทำไปเพื่ออะไร:** สร้าง container ใหม่จาก image เดิม เพื่อเทียบกับ restart
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** เหมือนขั้นที่ 6 · network และ container ถูกสร้างใหม่ (ชั้นเขียนได้ใหม่เอี่ยม) · เปลี่ยนอะไร: มี `lesson11-ticker-1` ตัวใหม่
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):** เหมือนขั้นที่ 6 จบด้วย ` Container lesson11-ticker-1 Started`
6. **ถ้า error:** เหมือนขั้นที่ 6

#### ขั้นที่ 16: หลักฐานว่าเป็นตัวใหม่ 📋

1. **ทำไปเพื่ออะไร:** เทียบ boot และ hostname กับขั้นที่ 12
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   docker compose logs ticker | findstr "boot SIGTERM"
   ```
4. **อธิบาย:** เหมือนขั้นที่ 12 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   ticker-1  | boot #1 hostname=aa0e40356b2d
   ```
   กลับมาเป็น `boot #1` และ hostname เปลี่ยน = container ใหม่ `/boots.txt` ของตัวเก่าหายไปกับ `down` · log ของรอบก่อน (`boot #2`, `SIGTERM`) ก็หาย · ถ้า Hermes เก็บข้อมูลไว้ในชั้นเขียนได้ ทุกครั้งที่อัปเดตจะเสียแบบนี้ จึงต้องมี `/opt/data` (บท 13, 20) · 📋 แปะบรรทัดนี้
6. **ถ้า error:** เห็น `boot #2` = ขั้นที่ 13 ไม่ได้ลบ container ดูขั้นที่ 14

#### ขั้นที่ 17: ปิด project

1. **ทำไปเพื่ออะไร:** เก็บกวาด ไม่ให้ `ticker` รันค้างกินเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   docker compose down
   ```
4. **อธิบาย:** เหมือนขั้นที่ 13 · ไม่มี `restart:` policy จึงไม่กลับมาเองแม้เปิด Docker Desktop ใหม่ · เปลี่ยนอะไร: ลบ container + network ของ `lesson11` · image ยังอยู่
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):** เหมือนขั้นที่ 13
6. **ถ้า error:** เหมือนขั้นที่ 13

#### ขั้นที่ 18: กลับไปที่ root ของ repo

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทรันที่ root ของ repo (และ `git switch main` จะลบโฟลเดอร์ `labs\11-compose` จนกว่าจะ pull จึงไม่ควรยืนอยู่ในนั้น)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\11-compose`
3. **คำสั่ง:**
   ```cmd
   cd ..\..
   ```
4. **อธิบาย:** `..` = โฟลเดอร์แม่ · `..\..` = ขึ้นไปสองชั้น · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy>`
6. **ถ้า error:** ไปผิดที่ = `cd /d D:\hermes-learn\hermes-anatomy`

## 5. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ทุกขั้นผ่านบน Windows แล้ว · รายละเอียด 6 ส่วนครบในหน้าเว็บหัวข้อ 7

1. **ดูเว็บบท 11 ก่อน merge:** `docker compose up -d` แล้วเปิด `http://127.0.0.1:8080/lessons/11-compose-basics.html` · บนเครื่อง: มี container `hermes-anatomy-web-1` · GitHub: ไม่เปลี่ยน · (นี่คือ project `hermes-anatomy` ของ `compose.yaml` ที่ root ไม่ใช่ `lesson11`)
2. **เช็ก build ของ PR:** `gh pr checks 27` ต้องเห็น `build` `pass` · ไม่เปลี่ยนอะไร
3. **merge:** `gh pr merge 27 --merge` (`--merge` เก็บทุก commit, `--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · GitHub: `main` ได้บท 11 · บนเครื่อง: ยังไม่เปลี่ยน · undo: ปุ่ม Revert ในหน้า PR
4. **กลับ main:** `git switch main` · บนเครื่อง: ไฟล์บท 11 หายชั่วคราว
5. **ดึงของล่าสุด:** `git pull` · บนเครื่อง: ได้บท 11 จาก `main`
6. **submodule:** `git submodule update --init` · หมุดไม่เปลี่ยนในบทนี้ ไม่มี output
7. **เช็ก:** `git log --oneline -5` บรรทัดบนสุดเป็น `Merge pull request #27 ...` และ `git status` = `nothing to commit, working tree clean`
8. **ติด tag:** `gh release create lesson-11 --target main --title "Lesson 11" --generate-notes` · GitHub: มี tag + release `lesson-11` · บนเครื่อง: ไม่เปลี่ยน · undo: `gh release delete lesson-11 --cleanup-tag`
9. **สร้าง /v/11/ (หลังติด tag เท่านั้น):** `gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main` · GitHub: deploy เว็บใหม่
10. **ปิดเว็บ:** `docker compose down` (ที่ root = project `hermes-anatomy`)

## 6. Checklist

- [ ] `docker compose pull` / `up -d` / `ps` ผ่าน `lesson11-ticker-1` เป็น `Up` 📋
- [ ] `up -d` ซ้ำได้ `Running` (ไม่สร้างใหม่)
- [ ] `logs -f` แล้ว Ctrl+C container ยังรัน
- [ ] หลัง `restart` เห็น `boot #2` hostname เดิม และ CREATED เดิม 📋
- [ ] หลัง `down` + `up -d` เห็น `boot #1` hostname ใหม่ 📋
- [ ] `down` แล้วไม่เหลือ `lesson11` 📋
- [ ] ตอบ quiz ครบ
- [ ] merge PR #27, ติด tag `lesson-11`, รัน `gh workflow run pages.yml`

## 7. Quiz

1. กด `Ctrl+C` ตอน `docker compose logs -f ticker` แล้ว container เป็นยังไง → **ยังรันต่อ** `Ctrl+C` แค่เลิกดู log
2. หลัง `docker compose restart ticker` ทำไมขึ้น `boot #2` → **container ตัวเดิม** ชั้นเขียนได้ (`/boots.txt`) ยังอยู่
3. แก้ `compose.yaml` แล้วอยากให้มีผล ใช้คำสั่งไหน → **`docker compose up -d`** (recreate) ไม่ใช่ `restart` ที่ไม่อ่านไฟล์ใหม่ (`docker.md:300`)
4. อัปเดต Hermes เป็นเวอร์ชันใหม่ตาม docs ทำยังไง และทำไมข้อมูลไม่หาย → **`docker compose pull` แล้ว `docker compose up -d`** container ถูกสร้างใหม่ แต่ข้อมูลอยู่ใน `/opt/data` ที่ mount จากเครื่อง (`docker.md:816`, `:835-836`)

## 8. คำถามค้าง

- ปิดแล้ว: ผู้เรียนรันทุกขั้นบน Windows ผ่าน (Docker Desktop 4.55) รวม `findstr "boot SIGTERM"` ขั้นที่ 12 และ 16
- ข้อสังเกตสำหรับบท 20: เครื่องผู้เรียนมี container ชื่อ `hermes` อยู่แล้ว (ไม่ได้มาจากบทเรียน) ถ้าใช้ `container_name: hermes` แบบ `docker-compose.windows.yml:15` จะขึ้น `Conflict` บท 20 ต้องเลือกชื่ออื่น และห้ามลบตัวเดิม

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 9. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| compose project | กลุ่มของ container, network และ volume ที่มาจาก `compose.yaml` หนึ่งไฟล์ ชื่อมาจาก `name:` ในไฟล์ คำสั่ง compose ทำงานเฉพาะกับ project ของโฟลเดอร์นั้น | เหมือนทีมหนึ่งทีมในบริษัท สั่ง "ทีม A เลิกงาน" ทีมอื่นไม่เกี่ยว |
| detached (`-d`) | รัน container เบื้องหลังแล้วคืนหน้าต่างคำสั่งให้ทันที ไม่ค้างโชว์ log | เหมือนเปิดเครื่องซักผ้าแล้วเดินไปทำอย่างอื่น ไม่ต้องยืนดูจนเสร็จ |
| logs / `-f` (follow) | log คือข้อความที่โปรแกรมใน container พิมพ์ออกมา (stdout/stderr) `logs -f` ตามดูสด กด `Ctrl+C` เพื่อเลิกดู โดยไม่หยุด container | เหมือนเปิดกล้องวงจรปิดดูสด ปิดจอแล้วกล้องยังบันทึกต่อ |
| `down` กับ `stop` / `restart` | `stop`/`restart` แค่หยุดหรือเริ่มใหม่ container ตัวเดิม ส่วน `down` หยุดแล้วลบ container และ network ของ project (image และ volume ยังอยู่) | stop เหมือนปิดร้านตอนกลางคืน down เหมือนรื้อบูธออกจากงานแฟร์ แต่ของในโกดังยังอยู่ |
| recreate (`pull` + `up -d`) | เมื่อ image หรือค่าใน `compose.yaml` เปลี่ยน `up -d` จะลบ container เก่าแล้วสร้างใหม่ เป็นวิธีอัปเดต Hermes ส่วน `restart` ไม่อ่านไฟล์ใหม่ | เหมือนเปลี่ยนเครื่องปรับอากาศตัวใหม่ทั้งตัว แทนการกดปิดเปิดตัวเดิม |
| signal (SIGTERM) | ข้อความที่ระบบส่งถึงโปรแกรม `stop`/`restart` ส่ง SIGTERM เพื่อขอให้โปรแกรมปิดตัวเองอย่างเรียบร้อย | เหมือนประกาศ "ร้านจะปิดในอีก 10 นาที" ให้ลูกค้าเก็บของก่อน |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [Docker Compose (docker compose)](09-run-site.md) (บท 09) · [service](09-run-site.md) (บท 09)
<!-- glossary:end -->
