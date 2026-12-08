# บท 15: docker compose exec และ docker inspect

- Phase 1: พื้นฐาน Docker · anatomy: `docker` · shell: CMD, Container · issue [#37](https://github.com/jjayna001z/hermes-anatomy/issues/37) · PR #38
- หน้าเว็บ: `site/lessons/15-exec-inspect.html` (ล่าสุด) และ `/v/15/` (snapshot หลังติด tag `lesson-15`)
- ไฟล์ทดลอง: `labs/15-exec/compose.yaml`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

บทนี้มีเครื่องมือ 2 ตัวไว้ส่อง container ที่กำลังรันอยู่ ตัวแรกคือ **`docker compose exec`** ใช้รันคำสั่งเพิ่มใน container (เข้า shell หรือรันคำสั่งเดียวแล้วกลับมา) ตัวที่สองคือ **`docker inspect`** ใช้อ่าน "ใบประวัติ" ของ container เป็น JSON (ข้อมูลรูปแบบ `{"ชื่อ": ค่า}`) ซึ่งบอกว่ารันเป็นใคร อยู่โฟลเดอร์ไหน มี env อะไร mount อะไร และสถานะเป็นอย่างไร บทนี้ใช้ project `lesson15` ที่มี service เดียวคือ `app` (บน `alpine:3.24.4`) รันเป็นผู้ใช้ UID 10000 แบบเดียวกับโปรเซสของ Hermes แล้วโยงไปยังคำถามว่า `docker compose exec hermes ...` เข้าไปเป็นใคร และทำไม Hermes ต้องมี shim (ตัวคั่นกลาง) ที่ `/opt/hermes/bin/hermes`

> **ยืนยันบน Windows แล้วทุกขั้น** (ผู้เรียนรายงานว่าผ่าน 2026-12-04 ยังไม่ได้แปะค่าละเอียด จึงคงคำว่า "บน Windows คาดว่า" ไว้) · output ที่แสดงเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux, 2026-12-04) ขั้นที่ผลบน Windows น่าจะต่าง (path ใน label, ไฟล์ใน `%TEMP%`) เขียนไว้ว่า "บน Windows คาดว่า"
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก **แปะผลของทุก 📋 รวมในข้อความเดียว** หรือพิมพ์ "ผ่าน" · เปิด Docker Desktop ให้ Engine running ก่อน
> **ปลอดภัยกับของเดิมในเครื่อง:** ทุกอย่างที่บทนี้สร้างชื่อขึ้นต้นด้วย `lesson15` (container `lesson15-app-1`, network `lesson15_default`) และไฟล์ `%TEMP%\lesson15-inspect.json` · ไม่เปิด port · ไม่ดาวน์โหลด image ของ Hermes (ใหญ่ราว 4.6 GB กินดิสก์ C:) ผลของ Hermes ในบทนี้เป็นผลจริงจาก cloud · ขั้นลบใช้ `docker compose down` ในโฟลเดอร์ `labs\15-exec`

## 1. ภาพรวม: exec, run และ inspect

| คำสั่ง | ทำอะไร | container | ใช้เมื่อ |
|---|---|---|---|
| `docker compose exec app sh` | เปิด shell **ใน container ที่รันอยู่** ค้างไว้จนพิมพ์ `exit` | ตัวเดิม | ส่องไฟล์ โปรเซส env ทีละหลายคำสั่ง |
| `docker compose exec app id` | รันคำสั่งเดียวแล้วกลับมาที่ CMD | ตัวเดิม | เช็กเร็ว ๆ หรือสั่ง `hermes ...` |
| `docker compose run --rm app id` | สร้าง container **ตัวใหม่** จาก service เดียวกัน รันคำสั่ง แล้วลบ | ตัวใหม่ (`lesson15-app-run-...`) | งานครั้งเดียว เช่น setup wizard ตอน container หลักยังไม่รัน |
| `docker inspect lesson15-app-1` | พิมพ์ JSON ทุกอย่างที่ engine รู้เกี่ยวกับ container | ไม่แตะ | ดูค่าจริงที่ Docker ใช้ (หลังรวม image + compose แล้ว) |
| `docker image inspect alpine:3.24.4` | พิมพ์ JSON ของ image | ไม่แตะ | เทียบค่าเริ่มต้นใน image กับค่าที่ compose ทับ |

**exec ทำงานยังไง:** container มีโปรเซสหลักเป็น PID 1 (คำสั่งใน `command:`) `exec` เพิ่มโปรเซสใหม่เข้าไปใน namespace เดียวกัน จึงเห็นไฟล์ เครือข่าย และโปรเซสชุดเดียวกัน · โปรเซสใหม่ได้ **user, working directory และ env จาก config ของ container** เป็นค่าเริ่มต้น เปลี่ยนได้ด้วย `-u`, `-w`, `-e` · `exit` ออกจาก shell ปิดแค่โปรเซสของ exec ส่วน container ยังรันต่อ · ถ้า container หยุดอยู่จะ `exec` ไม่ได้ (ขั้นที่ 25)

**เข้าและออก:** prompt `D:\...>` = CMD บน Windows · prompt `/tmp $` = shell ใน container (`/tmp` = โฟลเดอร์ปัจจุบัน, `$` = ผู้ใช้ทั่วไป, `#` = root) · ออกด้วย `exit` หรือ Ctrl+D · ใน container ใช้คำสั่ง Linux (`ls`, `cat`, `$VAR`) ใน CMD ใช้คำสั่ง Windows (`dir`, `type`, `%VAR%`)

**อ่าน JSON ของ inspect:** ยาวราว 220 บรรทัด ส่วนที่ใช้บ่อย: `State` (สถานะ, PID, เวลาเริ่ม, exit code) · `Config` (User, WorkingDir, Env, Cmd, Entrypoint, Labels) · `HostConfig` (ค่าที่ engine ใช้ตอนสร้าง เช่น port, restart policy) · `Mounts` (บท 13) · `NetworkSettings` (IP, port: บท 14) · ใช้ `--format "{{.State.Status}}"` (Go template) เลือกเฉพาะบางช่อง ใน CMD ครอบด้วย `"` เสมอ

## 2. Hermes: exec เข้าไปเป็นใคร

ทดสอบจริงใน cloud กับ `nousresearch/hermes-agent:v0.23.6` (container ชั่วคราว `lesson15-hermes` + bind mount โฟลเดอร์ว่าง แล้วลบทิ้ง):

| สิ่งที่ดู | ผลจริงจาก cloud | อ้างอิงโค้ด |
|---|---|---|
| `docker image inspect` → `Config.User` | `root` | `Dockerfile:415` `USER root` (ไม่มี `USER` บรรทัดอื่นหลังจากนี้) |
| `Config.WorkingDir` | `/opt/hermes` | `Dockerfile:181` `WORKDIR /opt/hermes` |
| `Config.Entrypoint` / `Cmd` | `["/opt/hermes/docker/entrypoint-dispatch.sh"]` / `null` | `Dockerfile:591-592` |
| `Config.Volumes` | `{"/opt/data":{}}` | `Dockerfile:557` (บท 13) |
| `docker exec lesson15-hermes id` | `uid=0(root)` | exec ได้ user จาก config = root |
| `ps` ใน container | PID 1 = `s6-svscan` (root), คำสั่งหลัก `sleep infinity` รันเป็น `hermes` | `docker/entrypoint-dispatch.sh:17-26` exec `/init` เมื่อเป็น PID 1 · `docker/main-wrapper.sh:31` `drop()` ใช้ `s6-setuidgid hermes` |
| `command -v hermes` | `/opt/hermes/bin/hermes` (shim) | `Dockerfile:527` คัดลอก `docker/hermes-exec-shim.sh` · `:541` `ENV PATH="/opt/hermes/bin:..."` ให้ shim มาก่อน |
| `touch /opt/hermes/y` เป็น `hermes` | `Permission denied` · เป็น root เขียนได้ | docs `docker.md:398-400` `/opt/hermes` เป็นของ root อ่านอย่างเดียวสำหรับ `hermes` |

**สรุปสำหรับบท 20 เป็นต้นไป:**
- `docker compose exec hermes sh` = **root shell** แก้ได้ทุกอย่างรวม `/opt/hermes` ใช้ส่องดูเท่านั้น อย่าสร้างไฟล์ใน `/opt/data` ด้วย root เพราะ gateway (ผู้ใช้ `hermes`) อาจเปิดไม่ได้ (docs `docker.md:406`, `:769`)
- `docker compose exec hermes hermes <คำสั่ง>` ปลอดภัย: shim เห็นว่าเป็น root (`hermes-exec-shim.sh:54-56`) จึง `exec s6-setuidgid hermes` ไปหาโปรแกรมจริง (`:71`, `:85-87`) ไฟล์ที่เกิดเป็นของ UID 10000 · ถ้าตั้งใจใช้ root จริงต้องใส่ `-e HERMES_DOCKER_EXEC_AS_ROOT=1` (`:59-63`, docs `:796`)
- อยากเข้าเป็น `hermes` ตรง ๆ: `docker compose exec -u hermes hermes sh` (ได้ `uid=10000(hermes)` ผลจริงจาก cloud)
- **ห้ามใส่ `user:` ใน compose ของ Hermes** แบบที่ lab นี้ทำ: `docker/main-wrapper.sh:40-58` ปฏิเสธ UID ที่ไม่ใช่ root/hermes แล้วให้ใช้ `HERMES_UID`/`HERMES_GID` แทน
- ไฟล์ใน `/opt/hermes/docker` ของ image ตรงกับ `upstream\hermes-agent\docker` ทุกชื่อ (13 รายการ เทียบใน cloud) และ `/opt/hermes/install-stamp.json` บอก `"commit": "a6d60eda..."` ตรงกับ submodule

## 3. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `user: "10000:10000"` | string | UID:GID ของโปรเซสหลักและของ exec | `labs/15-exec/compose.yaml:16` | engine → `Config.User` | ไม่มี | `labs\15-exec\compose.yaml` |
| `working_dir: /tmp` | path | โฟลเดอร์เริ่มต้น | `compose.yaml:17` | engine → `Config.WorkingDir` | `/tmp` | ไม่มี |
| `State` | object | `Status` (`running`/`exited`), `Pid` (PID บน VM), `StartedAt`, `FinishedAt`, `ExitCode` | engine | `docker inspect` | ไม่มี | ไม่มี |
| `Config` | object | `User`, `WorkingDir`, `Env[]`, `Cmd[]`, `Entrypoint[]`, `Labels{}` = image + ค่าที่ compose ทับ | engine ตอน `up` | `docker inspect` | ไม่มี | ไม่มี |
| `Config.Labels` `com.docker.compose.*` | map | `project`, `service`, `config-hash`, `project.working_dir` (โฟลเดอร์ของ compose.yaml) | compose | compose ใช้หา container ของตัวเอง | ไม่มี | บน Windows คาดว่า `D:\hermes-learn\hermes-anatomy\labs\15-exec` |
| image `Config` | object | ค่าเริ่มต้นใน image (alpine: `Cmd ["/bin/sh"]`, `User ""`, `WorkingDir "/"`) | `docker pull` | `docker image inspect` | ไม่มี | ไม่มี |
| `%TEMP%\lesson15-inspect.json` | ไฟล์ JSON (list มี 1 object) | สำเนาผล `docker inspect` ไว้เปิดใน VS Code | ขั้นที่ 18 | VS Code | ไม่มี | `%TEMP%` = `C:\Users\<ชื่อคุณ>\AppData\Local\Temp` (ไม่ใช่ D:) |
| Hermes `Config.User` | string | `root` → exec ได้ root | `Dockerfile:415` | engine | ไม่มี | ไม่มี |
| `HERMES_DOCKER_EXEC_AS_ROOT` | env | `1` = ให้ shim ไม่ลดสิทธิ์ | `-e` ตอน exec | `docker/hermes-exec-shim.sh:59` | ไม่มี | ไม่มี |

## 4. อ้างอิงโค้ด

repo นี้:
- `labs/15-exec/compose.yaml:11` `name: lesson15` · `:16` `user: "10000:10000"` · `:17` `working_dir: /tmp` · `:18-19` `APP_MODE: lab` · `:21-27` คำสั่งหลัก (พิมพ์ uid แล้วรอ `trap` SIGTERM แบบบท 11)

upstream (a6d60eda) Hermes รันใน Docker (ความหมาย ก):
- `Dockerfile:181` `WORKDIR /opt/hermes` · `:415` `USER root` · `:416-418` และ `:527` วาง shim ที่ `/opt/hermes/bin/hermes` · `:541` `ENV PATH="/opt/hermes/bin:/opt/hermes/.venv/bin:..."` · `:591` `ENTRYPOINT [ "/opt/hermes/docker/entrypoint-dispatch.sh" ]` · `:592` `CMD [ ]`
- `docker/entrypoint-dispatch.sh:17-26` ถ้าเป็น PID 1 ให้ `exec /init /opt/hermes/docker/main-wrapper.sh "$@"` (s6-overlay)
- `docker/main-wrapper.sh:31` `drop()` · `:40-58` ปฏิเสธ `--user` ที่ไม่ใช่ root/hermes · `:79-80` ไม่มีคำสั่ง = รัน `hermes`
- `docker/hermes-exec-shim.sh:43` `REAL=/opt/hermes/.venv/bin/hermes` · `:54-56` ไม่ใช่ root = รันตรง · `:59-63` `HERMES_DOCKER_EXEC_AS_ROOT` · `:71` `S6_SUID=/command/s6-setuidgid` · `:85-87` `export HOME=/opt/data` แล้ว `exec "$S6_SUID" hermes "$REAL" "$@"`
- docs `website/docs/user-guide/docker.md:398-400` `/opt/hermes` immutable · `:406` root shell ใช้อย่างตั้งใจ · `:769` gateway เป็น root ถูกปฏิเสธ · `:789-796` exec ลดสิทธิ์อัตโนมัติ

## 5. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้นยืนยันบน Windows แล้ว · CMD ธรรมดา (Win+R → `cmd`) · เปิด Docker Desktop ให้ Engine running ก่อน · ขั้นที่ 4-30 เริ่มที่ `D:\hermes-learn\hermes-anatomy\labs\15-exec` · **ขั้นที่ 7-12 อยู่ใน container** (prompt `/tmp $`) เข้าด้วยขั้นที่ 6 ออกด้วยขั้นที่ 13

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

1. **ทำไปเพื่ออะไร:** ได้โฟลเดอร์ `labs\15-exec` ที่ยังอยู่ใน PR #38
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 38
   ```
4. **อธิบาย:** ดึง branch ของ PR #38 แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 15 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่าง):**
   ```text
   Switched to a new branch 'claude/project-thread-ykln6n'
   ```
   ถ้าเคย checkout PR #36 ไว้ (ชื่อ branch เดียวกัน) อาจเห็น `Switched to branch ...` และ `Your branch is behind` แทน แล้ว gh จะดึงของใหม่ให้เอง
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · `fatal: Not possible to fast-forward` = branch เก่าของบท 14 ค้างอยู่ ใช้ `gh pr checkout 38 --force` · undo: `git switch main`

#### ขั้นที่ 3: เข้าโฟลเดอร์ทดลอง

1. **ทำไปเพื่ออะไร:** compose ใช้ `compose.yaml` ของโฟลเดอร์ปัจจุบัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   cd labs\15-exec
   ```
4. **อธิบาย:** path สัมพัทธ์ต่อจากโฟลเดอร์ปัจจุบัน · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy\labs\15-exec>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ทำขั้นที่ 2

#### ขั้นที่ 4: อ่าน compose.yaml

1. **ทำไปเพื่ออะไร:** หาบรรทัด `user:`, `working_dir:` และ `environment:` ที่จะไปโผล่ใน exec และ inspect
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   type compose.yaml
   ```
4. **อธิบาย:** `type` = แสดงเนื้อไฟล์ · จุดที่ต้องดู: `user: "10000:10000"`, `working_dir: /tmp`, `APP_MODE: lab` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เนื้อไฟล์ ขึ้นต้นด้วย `# labs/15-exec/compose.yaml` (ภาษาไทยในคอมเมนต์อาจเพี้ยนใน CMD เปิด `code compose.yaml` จะอ่านชัด)
6. **ถ้า error:** `The system cannot find the file specified.` = อยู่ผิดโฟลเดอร์ ดูขั้นที่ 3

#### ขั้นที่ 5: เปิด project

1. **ทำไปเพื่ออะไร:** สร้าง container `lesson15-app-1`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** แบบบท 11 · `alpine:3.24.4` มีจากบท 10 · เปลี่ยนอะไร: มี network `lesson15_default` และ container `lesson15-app-1`
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Network lesson15_default Created
    Container lesson15-app-1 Created
    Container lesson15-app-1 Started
   ```
6. **ถ้า error:** `Conflict. The container name "/lesson15-app-1" is already in use` = `docker rm -f lesson15-app-1` แล้วรันใหม่ · undo: `docker compose down` (ขั้นที่ 28)

> **ก่อนขั้นที่ 6:** ขั้นที่ 6 พาเข้า shell ใน container prompt จะเปลี่ยนจาก `D:\...>` เป็น `/tmp $` ตั้งแต่ตรงนั้นคุณอยู่ใน Linux จนกว่าจะพิมพ์ `exit` (ขั้นที่ 13)

#### ขั้นที่ 6: เข้า container

1. **ทำไปเพื่ออะไร:** เปิด shell ข้างใน `lesson15-app-1`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose exec app sh
   ```
4. **อธิบาย:** `docker compose exec` = รันคำสั่งเพิ่มใน container ที่รันอยู่ · `app` = ชื่อ **service** ในไฟล์ (ไม่ใช่ชื่อ container) · `sh` = shell ของ Alpine · compose ต่อ keyboard และหน้าจอให้เอง (เทียบได้กับ `docker exec -it lesson15-app-1 sh`) · เปลี่ยนอะไร: มีโปรเซส `sh` เพิ่มใน container
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):** prompt เป็น
   ```text
   /tmp $
   ```
   `/tmp` มาจาก `working_dir:` และ `$` เพราะไม่ใช่ root
6. **ถ้า error:** `service "app" is not running` = ทำขั้นที่ 5 ก่อน · `exec: "bash": executable file not found` = พิมพ์ `sh` (Alpine ไม่มี `bash`)

#### ขั้นที่ 7: เป็นใครอยู่ 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า exec ได้ผู้ใช้จาก `user:` ของ compose
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   id
   ```
4. **อธิบาย:** `id` = บอก UID (เลขผู้ใช้), GID (เลขกลุ่ม) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   uid=10000 gid=10000 groups=10000
   ```
   ไม่มีชื่อในวงเล็บเพราะ Alpine ไม่มีผู้ใช้ UID 10000 ใน `/etc/passwd` (ใน image ของ Hermes จะเห็น `uid=10000(hermes)`)
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `uid=0(root)` = compose.yaml ไม่ใช่ของบทนี้ แปะ `type compose.yaml` กลับมา

#### ขั้นที่ 8: ผู้ใช้ไม่มีชื่อ

1. **ทำไปเพื่ออะไร:** เห็นว่า UID ทำงานได้แม้ไม่มีชื่อ ชื่อเป็นแค่ป้ายใน `/etc/passwd`
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   whoami
   ```
4. **อธิบาย:** `whoami` = แปลง UID เป็นชื่อ หาไม่เจอจึง error · Hermes สร้างผู้ใช้ `hermes` UID 10000 ไว้ใน image (`docker exec -u hermes` จึงใช้ชื่อได้) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   whoami: unknown uid 10000
   ```
6. **ถ้า error:** ไม่มี (error นี้คือผลที่ถูก)

#### ขั้นที่ 9: โปรเซสใน container 📋

1. **ทำไปเพื่ออะไร:** เห็นโปรเซสหลัก (PID 1) กับโปรเซสที่ exec เพิ่มเข้ามา
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   ps
   ```
4. **อธิบาย:** `ps` = รายการโปรเซส · PID 1 = `command:` ใน compose.yaml ถ้ามันจบ container ก็หยุด · `sh` และ `ps` = ของ exec · container เห็นแค่โปรเซสของตัวเอง ไม่เห็นของ Windows หรือ container อื่น · ใน Hermes PID 1 คือ `s6-svscan` (หัวข้อ 2) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud เลข PID อาจต่าง):**
   ```text
   PID   USER     TIME  COMMAND
       1 10000     0:00 sh -c echo "app started as uid $(id -u) in $(pwd)" trap 'e
       9 10000     0:00 sleep 3600
      16 10000     0:00 sh
      22 10000     0:00 ps
   ```
   บรรทัดยาวถูกตัดตามความกว้างหน้าต่าง
   📋 แปะบรรทัด PID 1 (ตัดท้ายได้)
6. **ถ้า error:** ไม่มี

#### ขั้นที่ 10: โฟลเดอร์ปัจจุบันและ HOME

1. **ทำไปเพื่ออะไร:** เห็นว่า `working_dir:` เป็นจุดเริ่มของ exec
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   pwd
   ```
4. **อธิบาย:** `pwd` = print working directory · ได้ `/tmp` ตาม `working_dir:` (ของ Hermes คือ `/opt/hermes` ตาม `Dockerfile:181`) · ลอง `echo $HOME` จะได้ `/` เพราะผู้ใช้ไม่มีบ้าน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   /tmp
   ```
6. **ถ้า error:** ไม่มี

#### ขั้นที่ 11: env จาก compose

1. **ทำไปเพื่ออะไร:** อ่าน env ใน shell ของ Linux (ใช้ `$` ไม่ใช่ `%` แบบ CMD)
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   echo $APP_MODE
   ```
4. **อธิบาย:** `$APP_MODE` = ค่าของตัวแปร (ใน CMD จะเขียน `%APP_MODE%`) · ค่ามาจาก `environment:` (บท 12) · `env` จะแสดงทั้งหมด · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   lab
   ```
6. **ถ้า error:** บรรทัดว่าง = พิมพ์ชื่อตัวแปรผิด (ตัวพิมพ์ใหญ่-เล็กต่างกันใน Linux)

#### ขั้นที่ 12: ผู้ใช้ทั่วไปเขียนที่ของ root ไม่ได้ (ตั้งใจให้ error)

1. **ทำไปเพื่ออะไร:** เห็นผลของการไม่ใช่ root แบบเดียวกับที่ผู้ใช้ `hermes` แก้ `/opt/hermes` ไม่ได้
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   touch /root/x
   ```
4. **อธิบาย:** `touch ไฟล์` = สร้างไฟล์ว่าง · `/root` เป็นของ root · ใน cloud ผู้ใช้ `hermes` ลอง `touch /opt/hermes/y` ก็ได้ `Permission denied` เหมือนกัน (docs `docker.md:400`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   touch: /root/x: Permission denied
   ```
6. **ถ้า error:** ถ้าสร้างได้ = กำลังเป็น root ดูขั้นที่ 7

#### ขั้นที่ 13: ออกจาก container

1. **ทำไปเพื่ออะไร:** กลับมาที่ CMD
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   exit
   ```
4. **อธิบาย:** ปิด `sh` ของ exec · container ยังรันต่อเพราะ PID 1 ยังอยู่ · Ctrl+D ได้ผลเหมือนกัน · เปลี่ยนอะไร: โปรเซส `sh` หาย
5. **ผลที่ควรเห็น:** prompt กลับเป็น `D:\hermes-learn\hermes-anatomy\labs\15-exec>`
6. **ถ้า error:** prompt ยังเป็น `/tmp $` = พิมพ์ `exit` อีกครั้ง

#### ขั้นที่ 14: exec คำสั่งเดียวจาก CMD

1. **ทำไปเพื่ออะไร:** รันคำสั่งใน container โดยไม่ต้องเข้า shell
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose exec app id
   ```
4. **อธิบาย:** ทุกอย่างหลังชื่อ service คือคำสั่งที่รันใน container · รันเสร็จกลับมาที่ CMD ทันที · แบบนี้คือวิธีที่จะใช้กับ Hermes: `docker compose exec hermes hermes config get ...` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   uid=10000 gid=10000 groups=10000
   ```
6. **ถ้า error:** `service "app" is not running` = ทำขั้นที่ 5

#### ขั้นที่ 15: exec เป็น root 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า `-u` ทับผู้ใช้ได้ (Hermes ได้ root เป็นค่าเริ่มต้นเพราะ `Dockerfile:415` `USER root`)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose exec -u root app id
   ```
4. **อธิบาย:** `-u root` (หรือ `--user`) = รันเป็นผู้ใช้นี้แทนค่าใน compose · ต้องวาง flag **ก่อน**ชื่อ service · กลับกันกับ Hermes ใช้ `-u hermes` เพื่อลดสิทธิ์ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตัดท้าย):**
   ```text
   uid=0(root) gid=0(root) groups=0(root),1(bin),2(daemon),...
   ```
   📋 แปะคำแรก `uid=...`
6. **ถ้า error:** `exec: "-u": executable file not found in $PATH` = วาง `-u` หลัง `app` (Docker คิดว่า `-u` คือคำสั่ง) ให้ย้ายมาก่อนชื่อ service

#### ขั้นที่ 16: exec ในโฟลเดอร์อื่น

1. **ทำไปเพื่ออะไร:** เห็นว่า `-w` ทับ `working_dir:`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose exec -w / app pwd
   ```
4. **อธิบาย:** `-w /` (หรือ `--workdir`) = เริ่มที่ `/` ของ container · `/` ตรงนี้เป็น path ฝั่ง Linux ไม่เกี่ยวกับ D: · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   /
   ```
6. **ถ้า error:** `no such file or directory` = path ไม่มีใน container

#### ขั้นที่ 17: exec พร้อม env เพิ่ม 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า `-e` เพิ่ม env ให้เฉพาะโปรเซสของ exec ครั้งนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose exec -e GREETING=hi app printenv GREETING APP_MODE
   ```
4. **อธิบาย:** `-e ชื่อ=ค่า` = env เพิ่มเฉพาะครั้งนี้ (PID 1 ไม่เห็น) · `printenv ชื่อ...` = พิมพ์ค่าของตัวแปรที่ระบุทีละบรรทัด · แบบเดียวกับ `docker exec -e HERMES_DOCKER_EXEC_AS_ROOT=1 hermes <cmd>` ของ Hermes (docs `docker.md:796`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   hi
   lab
   ```
   📋 แปะ 2 บรรทัดนี้
6. **ถ้า error:** `exec: "-e": executable file not found` = `-e` อยู่หลัง `app` ให้ย้ายมาก่อน · ได้แค่ `lab` = ลืม `-e GREETING=hi`

#### ขั้นที่ 18: เก็บผล inspect ลงไฟล์

1. **ทำไปเพื่ออะไร:** ได้ JSON ทั้งก้อนไว้เปิดอ่านใน VS Code (ยาวเกินจะอ่านใน CMD)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker inspect lesson15-app-1 > "%TEMP%\lesson15-inspect.json"
   ```
4. **อธิบาย:** `docker inspect` ใช้ชื่อ **container** (ไม่ใช่ชื่อ service) · `>` = ส่ง output ลงไฟล์แทนหน้าจอ (ทับถ้ามีอยู่แล้ว) · ใส่ `"..."` ครอบ path เผื่อชื่อผู้ใช้ Windows มีช่องว่าง · `%TEMP%` = ตัวแปรของ Windows ชี้ไปโฟลเดอร์ไฟล์ชั่วคราวของคุณ (ใช้ที่นี่เพื่อไม่ให้ไฟล์ไปอยู่ใน repo) · เปลี่ยนอะไร: มีไฟล์ใหม่ใน `%TEMP%` · ลบในขั้นที่ 29
5. **ผลที่ควรเห็น:** ไม่มี output · เช็กได้ด้วย `dir "%TEMP%\lesson15-inspect.json"` (ขนาดราว 8-10 KB)
6. **ถ้า error:** `Error: No such object: lesson15-app-1` = container ไม่ได้รัน ดูขั้นที่ 5

#### ขั้นที่ 19: เปิด JSON ใน VS Code

1. **ทำไปเพื่ออะไร:** อ่านโครงสร้างทั้งหมด พับ/กางหัวข้อ `State`, `Config`, `HostConfig`, `Mounts`, `NetworkSettings` ได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   code "%TEMP%\lesson15-inspect.json"
   ```
4. **อธิบาย:** `code` = เปิดไฟล์ใน VS Code (ติดตั้งในบท 03) · ไฟล์ขึ้นต้นด้วย `[` เพราะ inspect คืนค่าเป็น list (รับหลายชื่อได้) · ใช้ Ctrl+F หา `"User"`, `"WorkingDir"`, `"Env"`, `"com.docker.compose.project.working_dir"` · เปลี่ยนอะไร: ไม่เปลี่ยน (อย่ากดบันทึกถ้าแก้)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud 5 บรรทัดแรก):**
   ```text
   [
       {
           "Id": "406c8653010da09f81b872b2edb0de0135bd9392a4c57923dd2eef470c61e675",
           "Created": "2026-12-04T07:26:34.900018992Z",
           "Path": "sh",
   ```
   บน Windows คาดว่า label `com.docker.compose.project.working_dir` เป็น `D:\hermes-learn\hermes-anatomy\labs\15-exec`
6. **ถ้า error:** `'code' is not recognized` = เปิดหน้าต่าง CMD ใหม่ (บท 03) หรือใช้ `notepad "%TEMP%\lesson15-inspect.json"`

#### ขั้นที่ 20: สถานะของ container 📋

1. **ทำไปเพื่ออะไร:** เลือกอ่านเฉพาะ `State` ด้วย `--format`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker inspect lesson15-app-1 --format "{{.State.Status}} pid={{.State.Pid}} started={{.State.StartedAt}}"
   ```
4. **อธิบาย:** `--format "..."` = Go template (บท 14) · `.State.Status` = เดินเข้าไปในก้อน JSON ตามชื่อ (`State` → `Status`) · `Pid` = เลขโปรเซสของ PID 1 **บน VM** (ไม่ใช่ 1 เพราะมองจากนอก container) · เวลาเป็น UTC (ไทย = +7 ชั่วโมง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   running pid=1339 started=2026-12-04T07:26:34.915187755Z
   ```
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `Template parsing error` = เครื่องหมายคำพูดหรือ `{{ }}` ไม่ครบ copy ใหม่ทั้งบรรทัด

#### ขั้นที่ 21: config ของ container 📋

1. **ทำไปเพื่ออะไร:** เห็นค่าที่ compose ใส่ลงไปจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker inspect lesson15-app-1 --format "user={{.Config.User}} wd={{.Config.WorkingDir}} cmd={{json .Config.Cmd}}"
   ```
4. **อธิบาย:** `{{json ...}}` = พิมพ์ค่าเป็น JSON (list ของคำสั่ง) · `\n` ใน `cmd` คือขึ้นบรรทัดใหม่ของสคริปต์ใน compose.yaml · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตัดท้าย):**
   ```text
   user=10000:10000 wd=/tmp cmd=["sh","-c","echo \"app started as uid $(id -u) in $(pwd)\"\ntrap 'exit 0' TERM\n..."]
   ```
   📋 แปะส่วน `user=... wd=...`
6. **ถ้า error:** แบบขั้นที่ 20

#### ขั้นที่ 22: config ของ image เทียบกัน 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า container = ค่าใน image + ค่าที่ compose ทับ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker image inspect alpine:3.24.4 --format "user={{.Config.User}} wd={{.Config.WorkingDir}} cmd={{json .Config.Cmd}}"
   ```
4. **อธิบาย:** `docker image inspect` = inspect ของ image · alpine ไม่กำหนด user (= root), อยู่ที่ `/`, คำสั่ง `/bin/sh` · compose ทับทั้ง 3 ค่า · ของ Hermes image: `user=root wd=/opt/hermes cmd=null` และ `Entrypoint` เป็น `entrypoint-dispatch.sh` (ผลจริงจาก cloud) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   user= wd=/ cmd=["/bin/sh"]
   ```
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `No such image` = ลบ alpine ไปแล้ว รัน `docker pull alpine:3.24.4`

#### ขั้นที่ 23: label ที่ compose ติดไว้

1. **ทำไปเพื่ออะไร:** เห็นว่า compose จำ container ของตัวเองได้ยังไง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker inspect lesson15-app-1 --format "{{json .Config.Labels}}"
   ```
4. **อธิบาย:** label = ป้ายชื่อ-ค่าที่แปะกับ container · compose หา container ของ project จาก `com.docker.compose.project` + `service` (บท 11) · `project.working_dir` = โฟลเดอร์ของ compose.yaml · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตัดบางส่วน):**
   ```text
   {"com.docker.compose.config-hash":"78a82243...","com.docker.compose.container-number":"1","com.docker.compose.oneoff":"False","com.docker.compose.project":"lesson15","com.docker.compose.project.working_dir":"/home/user/hermes-anatomy/labs/15-exec","com.docker.compose.service":"app","com.docker.compose.version":"5.7.1"}
   ```
   บน Windows คาดว่า `working_dir` เป็น `D:\\hermes-learn\\hermes-anatomy\\labs\\15-exec` (`\\` = `\` ใน JSON)
6. **ถ้า error:** แบบขั้นที่ 20

#### ขั้นที่ 24: หยุด container

1. **ทำไปเพื่ออะไร:** เตรียมดูว่าเกิดอะไรเมื่อ exec ใส่ container ที่ไม่ได้รัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose stop
   ```
4. **อธิบาย:** `stop` = หยุด แต่ไม่ลบ container (ต่างจาก `down`) · เปลี่ยนอะไร: container เป็น `Exited` ยังเห็นใน `docker ps -a`
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson15-app-1 Stopped
   ```
6. **ถ้า error:** ถ้าค้างราว 10 วินาที = `trap` ไม่ทำงาน (จะเห็น `exit=137` ในขั้นที่ 26) แปะกลับมา

#### ขั้นที่ 25: exec ใส่ container ที่หยุด (ตั้งใจให้ error)

1. **ทำไปเพื่ออะไร:** เห็นว่า exec ต้องมีโปรเซสหลักรันอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose exec app id
   ```
4. **อธิบาย:** container หยุดแล้วไม่มี namespace ให้เข้า · ถ้า Hermes boot ไม่ขึ้น (container restart วน) ก็จะ exec ไม่ได้ ต้องดู `docker compose logs` แทน (บท 24) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   service "app" is not running
   ```
6. **ถ้า error:** ถ้าได้ `uid=10000` = ขั้นที่ 24 ยังไม่เสร็จ

#### ขั้นที่ 26: inspect ของ container ที่หยุด 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า inspect ยังอ่านได้แม้ container หยุด และบอก exit code
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker inspect lesson15-app-1 --format "{{.State.Status}} exit={{.State.ExitCode}} finished={{.State.FinishedAt}}"
   ```
4. **อธิบาย:** `exited` = หยุดแล้ว · `ExitCode` 0 = จบแบบปกติ (`trap 'exit 0' TERM`) ถ้าโปรแกรมพังจะเป็นเลขอื่น เช่น 1 หรือ 137 (ถูก kill) · ใช้ตรวจ Hermes ตอน boot ไม่ขึ้น · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   exited exit=0 finished=2026-12-04T07:26:51.504802272Z
   ```
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `exit=137` = หยุดไม่ทันใน 10 วินาทีเลยถูก kill แปะกลับมา

#### ขั้นที่ 27: run สร้าง container ใหม่

1. **ทำไปเพื่ออะไร:** เทียบ `run` กับ `exec`: run ไม่ต้องให้ container หลักรันอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose run --rm app id
   ```
4. **อธิบาย:** `run` = สร้าง container ใหม่จาก service `app` (ได้ `user:`, env เดียวกัน) แล้วรัน `id` แทน `command:` · `--rm` = ลบทิ้งเมื่อจบ · ชื่อเป็น `lesson15-app-run-<เลขสุ่ม>` · docs ของ Hermes ใช้หลักเดียวกันกับ setup wizard (`docker run -it --rm ... setup`, `docker.md:49-53`) ตอนยังไม่มี container หลัก · เปลี่ยนอะไร: ไม่เหลืออะไรหลังจบ
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson15-app-run-482b19354496 Created
   uid=10000 gid=10000 groups=10000
   ```
6. **ถ้า error:** เหลือ container `lesson15-app-run-...` ใน `docker ps -a` = ลืม `--rm` ลบด้วย `docker rm <ชื่อ>`

#### ขั้นที่ 28: ปิด project

1. **ทำไปเพื่ออะไร:** เก็บกวาดของ `lesson15`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose down
   ```
4. **อธิบาย:** ลบ container ที่หยุดอยู่และ network · เปลี่ยนอะไร: ไม่เหลือของ `lesson15` ใน Docker
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson15-app-1 Removed
    Network lesson15_default Removed
   ```
6. **ถ้า error:** แปะ `docker ps -a --filter name=lesson15` กลับมา

#### ขั้นที่ 29: ลบไฟล์ JSON ชั่วคราว

1. **ทำไปเพื่ออะไร:** เก็บกวาดไฟล์จากขั้นที่ 18
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   del "%TEMP%\lesson15-inspect.json"
   ```
4. **อธิบาย:** `del` = ลบไฟล์ (ไม่ลงถังขยะ) · ปิดแท็บใน VS Code ก่อน · เปลี่ยนอะไร: ไฟล์ใน `%TEMP%` หาย
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** `Could Not Find` = ลบไปแล้ว ข้ามได้ · `The process cannot access the file` = ปิดไฟล์ใน VS Code ก่อน

#### ขั้นที่ 30: กลับไปที่ root ของ repo

1. **ทำไปเพื่ออะไร:** เตรียมดูไฟล์ของ upstream
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   cd ..\..
   ```
4. **อธิบาย:** `..` = ถอยขึ้นหนึ่งชั้น สองครั้ง · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy>`
6. **ถ้า error:** prompt ไม่ตรง = ใช้ `cd /d D:\hermes-learn\hermes-anatomy`

#### ขั้นที่ 31: USER, WORKDIR, ENTRYPOINT ของ Hermes 📋

1. **ทำไปเพื่ออะไร:** เห็นบรรทัดใน Dockerfile ที่ทำให้ `exec` เข้าไปเป็น root ที่ `/opt/hermes`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /i /b /c:"USER" /c:"WORKDIR" /c:"ENTRYPOINT" upstream\hermes-agent\Dockerfile
   ```
4. **อธิบาย:** `findstr` = หาข้อความ · `/n` = เลขบรรทัด · `/i` = ไม่สนตัวพิมพ์ใหญ่-เล็ก (กัน bug ของ findstr ตอนใช้ `/c:` หลายตัว) · `/b` = เฉพาะที่อยู่ต้นบรรทัด · ใส่ `/c:"..."` หลายตัว = หาคำไหนก็ได้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
   181:WORKDIR /opt/hermes
   415:USER root
   591:ENTRYPOINT [ "/opt/hermes/docker/entrypoint-dispatch.sh" ]
   ```
   📋 แปะ 3 บรรทัดนี้
6. **ถ้า error:** `FINDSTR: Cannot open` = submodule ว่าง รัน `git submodule update --init`

#### ขั้นที่ 32: shim ที่ลดสิทธิ์ของ exec 📋

1. **ทำไปเพื่ออะไร:** เห็นบรรทัดที่ทำให้ `docker compose exec hermes hermes ...` รันเป็นผู้ใช้ `hermes` แม้ exec เข้าไปเป็น root
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /i /c:"exec \"$S6_SUID\"" /c:"id -u" upstream\hermes-agent\docker\hermes-exec-shim.sh
   ```
4. **อธิบาย:** `/i` = ไม่สนตัวพิมพ์ใหญ่-เล็ก · `\"` ใน `/c:"..."` = เครื่องหมายคำพูดที่เป็นส่วนของคำค้น (findstr รองรับ) · บรรทัด 54 = ถ้าไม่ใช่ root รันตรง · บรรทัด 87 = ถ้าเป็น root ส่งต่อผ่าน `s6-setuidgid hermes` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
   54:if [ "$(id -u)" != "0" ]; then
   87:exec "$S6_SUID" hermes "$REAL" "$@"
   ```
   📋 แปะ 2 บรรทัดนี้
6. **ถ้า error:** ไม่มี output = เครื่องหมายคำพูดเพี้ยนตอน copy ลอง `findstr /n /c:"S6_SUID" upstream\hermes-agent\docker\hermes-exec-shim.sh` (จะได้หลายบรรทัด รวม 71 และ 87)

## 6. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-14 · รายละเอียด 6 ส่วนครบในหน้าเว็บหัวข้อ 7 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน Claude อัปเดต PR เดิม แล้วค่อย merge** · PR นี้มีการเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 14 ออกด้วย

1. **ดูเว็บบท 15 ก่อน merge:** `docker compose up -d` แล้วเปิด `http://127.0.0.1:8080/lessons/15-exec-inspect.html` (ถ้าตั้ง `WEB_PORT` ไว้ ใช้เลขนั้น) · บนเครื่อง: มี container `hermes-anatomy-web-1` · GitHub: ไม่เปลี่ยน
2. **ดึงการแก้ล่าสุดของ PR:** `git pull` (บน branch ของ PR) · บนเครื่อง: ได้ commit ผลจริงจาก Windows
3. **เช็ก build ของ PR:** `gh pr checks 38` ต้องเห็น `build` `pass`
4. **merge:** `gh pr merge 38 --merge` · GitHub: `main` ได้บท 15 · undo: ปุ่ม Revert ในหน้า PR
5. **กลับ main:** `git switch main`
6. **ดึงของล่าสุด:** `git pull`
7. **submodule:** `git submodule update --init` (หมุดไม่เปลี่ยน ไม่มี output)
8. **เช็ก:** `git log --oneline -5` บนสุดเป็น `Merge pull request #38 ...` และ `git status` = clean
9. **ติด tag:** `gh release create lesson-15 --target main --title "Lesson 15" --generate-notes` · undo: `gh release delete lesson-15 --cleanup-tag`
10. **สร้าง /v/15/ (หลังติด tag):** `gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main`
11. **ปิดเว็บ:** `docker compose down`

## 7. Checklist

- [ ] เข้า container ด้วย `docker compose exec app sh` และออกด้วย `exit`
- [ ] `id` ใน container = `uid=10000` 📋 · `whoami` = `unknown uid`
- [ ] `ps` เห็น PID 1 = `command:` ของ compose 📋
- [ ] `exec -u root` ได้ `uid=0(root)` 📋 · `-w /` ได้ `/` · `-e GREETING=hi` ได้ `hi` + `lab` 📋
- [ ] เปิด `%TEMP%\lesson15-inspect.json` ใน VS Code
- [ ] `--format` อ่าน `State` 📋, `Config` 📋 และ image config 📋
- [ ] exec ใส่ container ที่หยุดไม่ได้ · inspect บอก `exited exit=0` 📋
- [ ] `run --rm` สร้าง container ใหม่แล้วลบเอง
- [ ] `down` + `del` แล้วไม่เหลือของ `lesson15`
- [ ] เจอ `415:USER root` และบรรทัด 54, 87 ของ shim 📋
- [ ] ตอบ quiz ครบ
- [ ] แปะผล 📋 ทั้งหมดในข้อความเดียว → Claude อัปเดต PR → merge PR #38, ติด tag `lesson-15`, รัน `gh workflow run pages.yml`

## 8. Quiz

1. `docker compose exec app sh` กับ `docker compose run --rm app sh` ต่างกันยังไง → **exec เข้า container ตัวที่รันอยู่ (ต้องรันอยู่)** run สร้าง container ตัวใหม่แล้วลบเมื่อจบ
2. พิมพ์ `exit` ใน shell ของ exec แล้ว container เป็นยังไง → **ยังรันต่อ** เพราะ exit ปิดแค่ `sh` ของ exec ส่วน PID 1 (`command:`) ยังอยู่
3. `docker compose exec hermes sh` จะได้ผู้ใช้อะไร และทำไม → **root** เพราะ `Dockerfile:415` `USER root` และ exec ได้ user จาก config ของ container
4. ทำไม `docker compose exec hermes hermes config set ...` จึงไม่สร้างไฟล์ของ root ใน `/opt/data` → **`hermes` บน PATH คือ shim** (`/opt/hermes/bin/hermes`) เห็นว่าเป็น root แล้วส่งต่อผ่าน `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
5. อยากรู้ว่า compose ใส่ env และ working directory อะไรให้ container จริง ๆ ใช้อะไร → **`docker inspect <container> --format "{{.Config.Env}} {{.Config.WorkingDir}}"`** ซึ่งเป็นค่าที่รวม image + compose แล้ว (ขั้นที่ 19 หา `"Env"`, ขั้นที่ 21-22)

## 9. คำถามค้าง

- ผู้เรียนรันผ่านทุกขั้นแล้ว ยังไม่ได้แปะค่าละเอียดของ: path ใน label `project.working_dir`, ไฟล์ `%TEMP%`, `code` เปิด JSON ได้
- `docker compose exec` บน Windows ต่อ TTY ให้ CMD ได้ปกติไหม (ใน cloud ทดสอบผ่าน `script` ได้ prompt `/tmp $`)
- บท 20-21: exec เข้า Hermes จริงด้วย `-u hermes` และดู `ps` ของ s6 บนเครื่อง Windows

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 10. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| `docker compose exec` | รันคำสั่งเพิ่มใน container ที่กำลังรันอยู่ เช่น `exec hermes sh` เข้าไปเปิด shell ข้างใน ออกด้วย `exit` | เหมือนเปิดประตูเข้าไปในห้องที่มีคนทำงานอยู่ ช่วยดูหรือทำงานเพิ่ม โดยไม่ต้องสร้างห้องใหม่ |
| `docker compose run --rm` | สร้าง container ตัวใหม่จาก service เดียวกัน รันคำสั่งเดียว แล้วลบทิ้งทันที (`--rm`) เหมาะกับงานครั้งเดียว | เหมือนจ้างแม่บ้านรายวัน มาทำงานชิ้นเดียวเสร็จแล้วกลับ ไม่ได้อยู่ประจำ |
| process / PID 1 | process คือโปรแกรมที่กำลังรัน มีเลข PID ใน container process แรก (PID 1) คือโปรแกรมหลัก ถ้า PID 1 จบ container ก็หยุด | เหมือนเจ้าของร้าน ถ้าเจ้าของปิดร้านกลับบ้าน ทั้งร้านก็ปิดตาม |
| root / user / UID | root (UID 0) คือผู้ใช้ที่ทำได้ทุกอย่าง prompt ลงท้าย `#` ผู้ใช้ทั่วไปลงท้าย `# บท 15: docker compose exec และ docker inspect

- Phase 1: พื้นฐาน Docker · anatomy: `docker` · shell: CMD, Container · issue [#37](https://github.com/jjayna001z/hermes-anatomy/issues/37) · PR #38
- หน้าเว็บ: `site/lessons/15-exec-inspect.html` (ล่าสุด) และ `/v/15/` (snapshot หลังติด tag `lesson-15`)
- ไฟล์ทดลอง: `labs/15-exec/compose.yaml`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

บทนี้มีเครื่องมือ 2 ตัวไว้ส่อง container ที่กำลังรันอยู่ ตัวแรกคือ **`docker compose exec`** ใช้รันคำสั่งเพิ่มใน container (เข้า shell หรือรันคำสั่งเดียวแล้วกลับมา) ตัวที่สองคือ **`docker inspect`** ใช้อ่าน "ใบประวัติ" ของ container เป็น JSON (ข้อมูลรูปแบบ `{"ชื่อ": ค่า}`) ซึ่งบอกว่ารันเป็นใคร อยู่โฟลเดอร์ไหน มี env อะไร mount อะไร และสถานะเป็นอย่างไร บทนี้ใช้ project `lesson15` ที่มี service เดียวคือ `app` (บน `alpine:3.24.4`) รันเป็นผู้ใช้ UID 10000 แบบเดียวกับโปรเซสของ Hermes แล้วโยงไปยังคำถามว่า `docker compose exec hermes ...` เข้าไปเป็นใคร และทำไม Hermes ต้องมี shim (ตัวคั่นกลาง) ที่ `/opt/hermes/bin/hermes`

> **ยืนยันบน Windows แล้วทุกขั้น** (ผู้เรียนรายงานว่าผ่าน 2026-12-04 ยังไม่ได้แปะค่าละเอียด จึงคงคำว่า "บน Windows คาดว่า" ไว้) · output ที่แสดงเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux, 2026-12-04) ขั้นที่ผลบน Windows น่าจะต่าง (path ใน label, ไฟล์ใน `%TEMP%`) เขียนไว้ว่า "บน Windows คาดว่า"
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก **แปะผลของทุก 📋 รวมในข้อความเดียว** หรือพิมพ์ "ผ่าน" · เปิด Docker Desktop ให้ Engine running ก่อน
> **ปลอดภัยกับของเดิมในเครื่อง:** ทุกอย่างที่บทนี้สร้างชื่อขึ้นต้นด้วย `lesson15` (container `lesson15-app-1`, network `lesson15_default`) และไฟล์ `%TEMP%\lesson15-inspect.json` · ไม่เปิด port · ไม่ดาวน์โหลด image ของ Hermes (ใหญ่ราว 4.6 GB กินดิสก์ C:) ผลของ Hermes ในบทนี้เป็นผลจริงจาก cloud · ขั้นลบใช้ `docker compose down` ในโฟลเดอร์ `labs\15-exec`

## 1. ภาพรวม: exec, run และ inspect

| คำสั่ง | ทำอะไร | container | ใช้เมื่อ |
|---|---|---|---|
| `docker compose exec app sh` | เปิด shell **ใน container ที่รันอยู่** ค้างไว้จนพิมพ์ `exit` | ตัวเดิม | ส่องไฟล์ โปรเซส env ทีละหลายคำสั่ง |
| `docker compose exec app id` | รันคำสั่งเดียวแล้วกลับมาที่ CMD | ตัวเดิม | เช็กเร็ว ๆ หรือสั่ง `hermes ...` |
| `docker compose run --rm app id` | สร้าง container **ตัวใหม่** จาก service เดียวกัน รันคำสั่ง แล้วลบ | ตัวใหม่ (`lesson15-app-run-...`) | งานครั้งเดียว เช่น setup wizard ตอน container หลักยังไม่รัน |
| `docker inspect lesson15-app-1` | พิมพ์ JSON ทุกอย่างที่ engine รู้เกี่ยวกับ container | ไม่แตะ | ดูค่าจริงที่ Docker ใช้ (หลังรวม image + compose แล้ว) |
| `docker image inspect alpine:3.24.4` | พิมพ์ JSON ของ image | ไม่แตะ | เทียบค่าเริ่มต้นใน image กับค่าที่ compose ทับ |

**exec ทำงานยังไง:** container มีโปรเซสหลักเป็น PID 1 (คำสั่งใน `command:`) `exec` เพิ่มโปรเซสใหม่เข้าไปใน namespace เดียวกัน จึงเห็นไฟล์ เครือข่าย และโปรเซสชุดเดียวกัน · โปรเซสใหม่ได้ **user, working directory และ env จาก config ของ container** เป็นค่าเริ่มต้น เปลี่ยนได้ด้วย `-u`, `-w`, `-e` · `exit` ออกจาก shell ปิดแค่โปรเซสของ exec ส่วน container ยังรันต่อ · ถ้า container หยุดอยู่จะ `exec` ไม่ได้ (ขั้นที่ 25)

**เข้าและออก:** prompt `D:\...>` = CMD บน Windows · prompt `/tmp $` = shell ใน container (`/tmp` = โฟลเดอร์ปัจจุบัน, `$` = ผู้ใช้ทั่วไป, `#` = root) · ออกด้วย `exit` หรือ Ctrl+D · ใน container ใช้คำสั่ง Linux (`ls`, `cat`, `$VAR`) ใน CMD ใช้คำสั่ง Windows (`dir`, `type`, `%VAR%`)

**อ่าน JSON ของ inspect:** ยาวราว 220 บรรทัด ส่วนที่ใช้บ่อย: `State` (สถานะ, PID, เวลาเริ่ม, exit code) · `Config` (User, WorkingDir, Env, Cmd, Entrypoint, Labels) · `HostConfig` (ค่าที่ engine ใช้ตอนสร้าง เช่น port, restart policy) · `Mounts` (บท 13) · `NetworkSettings` (IP, port: บท 14) · ใช้ `--format "{{.State.Status}}"` (Go template) เลือกเฉพาะบางช่อง ใน CMD ครอบด้วย `"` เสมอ

## 2. Hermes: exec เข้าไปเป็นใคร

ทดสอบจริงใน cloud กับ `nousresearch/hermes-agent:v0.23.6` (container ชั่วคราว `lesson15-hermes` + bind mount โฟลเดอร์ว่าง แล้วลบทิ้ง):

| สิ่งที่ดู | ผลจริงจาก cloud | อ้างอิงโค้ด |
|---|---|---|
| `docker image inspect` → `Config.User` | `root` | `Dockerfile:415` `USER root` (ไม่มี `USER` บรรทัดอื่นหลังจากนี้) |
| `Config.WorkingDir` | `/opt/hermes` | `Dockerfile:181` `WORKDIR /opt/hermes` |
| `Config.Entrypoint` / `Cmd` | `["/opt/hermes/docker/entrypoint-dispatch.sh"]` / `null` | `Dockerfile:591-592` |
| `Config.Volumes` | `{"/opt/data":{}}` | `Dockerfile:557` (บท 13) |
| `docker exec lesson15-hermes id` | `uid=0(root)` | exec ได้ user จาก config = root |
| `ps` ใน container | PID 1 = `s6-svscan` (root), คำสั่งหลัก `sleep infinity` รันเป็น `hermes` | `docker/entrypoint-dispatch.sh:17-26` exec `/init` เมื่อเป็น PID 1 · `docker/main-wrapper.sh:31` `drop()` ใช้ `s6-setuidgid hermes` |
| `command -v hermes` | `/opt/hermes/bin/hermes` (shim) | `Dockerfile:527` คัดลอก `docker/hermes-exec-shim.sh` · `:541` `ENV PATH="/opt/hermes/bin:..."` ให้ shim มาก่อน |
| `touch /opt/hermes/y` เป็น `hermes` | `Permission denied` · เป็น root เขียนได้ | docs `docker.md:398-400` `/opt/hermes` เป็นของ root อ่านอย่างเดียวสำหรับ `hermes` |

**สรุปสำหรับบท 20 เป็นต้นไป:**
- `docker compose exec hermes sh` = **root shell** แก้ได้ทุกอย่างรวม `/opt/hermes` ใช้ส่องดูเท่านั้น อย่าสร้างไฟล์ใน `/opt/data` ด้วย root เพราะ gateway (ผู้ใช้ `hermes`) อาจเปิดไม่ได้ (docs `docker.md:406`, `:769`)
- `docker compose exec hermes hermes <คำสั่ง>` ปลอดภัย: shim เห็นว่าเป็น root (`hermes-exec-shim.sh:54-56`) จึง `exec s6-setuidgid hermes` ไปหาโปรแกรมจริง (`:71`, `:85-87`) ไฟล์ที่เกิดเป็นของ UID 10000 · ถ้าตั้งใจใช้ root จริงต้องใส่ `-e HERMES_DOCKER_EXEC_AS_ROOT=1` (`:59-63`, docs `:796`)
- อยากเข้าเป็น `hermes` ตรง ๆ: `docker compose exec -u hermes hermes sh` (ได้ `uid=10000(hermes)` ผลจริงจาก cloud)
- **ห้ามใส่ `user:` ใน compose ของ Hermes** แบบที่ lab นี้ทำ: `docker/main-wrapper.sh:40-58` ปฏิเสธ UID ที่ไม่ใช่ root/hermes แล้วให้ใช้ `HERMES_UID`/`HERMES_GID` แทน
- ไฟล์ใน `/opt/hermes/docker` ของ image ตรงกับ `upstream\hermes-agent\docker` ทุกชื่อ (13 รายการ เทียบใน cloud) และ `/opt/hermes/install-stamp.json` บอก `"commit": "a6d60eda..."` ตรงกับ submodule

## 3. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `user: "10000:10000"` | string | UID:GID ของโปรเซสหลักและของ exec | `labs/15-exec/compose.yaml:16` | engine → `Config.User` | ไม่มี | `labs\15-exec\compose.yaml` |
| `working_dir: /tmp` | path | โฟลเดอร์เริ่มต้น | `compose.yaml:17` | engine → `Config.WorkingDir` | `/tmp` | ไม่มี |
| `State` | object | `Status` (`running`/`exited`), `Pid` (PID บน VM), `StartedAt`, `FinishedAt`, `ExitCode` | engine | `docker inspect` | ไม่มี | ไม่มี |
| `Config` | object | `User`, `WorkingDir`, `Env[]`, `Cmd[]`, `Entrypoint[]`, `Labels{}` = image + ค่าที่ compose ทับ | engine ตอน `up` | `docker inspect` | ไม่มี | ไม่มี |
| `Config.Labels` `com.docker.compose.*` | map | `project`, `service`, `config-hash`, `project.working_dir` (โฟลเดอร์ของ compose.yaml) | compose | compose ใช้หา container ของตัวเอง | ไม่มี | บน Windows คาดว่า `D:\hermes-learn\hermes-anatomy\labs\15-exec` |
| image `Config` | object | ค่าเริ่มต้นใน image (alpine: `Cmd ["/bin/sh"]`, `User ""`, `WorkingDir "/"`) | `docker pull` | `docker image inspect` | ไม่มี | ไม่มี |
| `%TEMP%\lesson15-inspect.json` | ไฟล์ JSON (list มี 1 object) | สำเนาผล `docker inspect` ไว้เปิดใน VS Code | ขั้นที่ 18 | VS Code | ไม่มี | `%TEMP%` = `C:\Users\<ชื่อคุณ>\AppData\Local\Temp` (ไม่ใช่ D:) |
| Hermes `Config.User` | string | `root` → exec ได้ root | `Dockerfile:415` | engine | ไม่มี | ไม่มี |
| `HERMES_DOCKER_EXEC_AS_ROOT` | env | `1` = ให้ shim ไม่ลดสิทธิ์ | `-e` ตอน exec | `docker/hermes-exec-shim.sh:59` | ไม่มี | ไม่มี |

## 4. อ้างอิงโค้ด

repo นี้:
- `labs/15-exec/compose.yaml:11` `name: lesson15` · `:16` `user: "10000:10000"` · `:17` `working_dir: /tmp` · `:18-19` `APP_MODE: lab` · `:21-27` คำสั่งหลัก (พิมพ์ uid แล้วรอ `trap` SIGTERM แบบบท 11)

upstream (a6d60eda) Hermes รันใน Docker (ความหมาย ก):
- `Dockerfile:181` `WORKDIR /opt/hermes` · `:415` `USER root` · `:416-418` และ `:527` วาง shim ที่ `/opt/hermes/bin/hermes` · `:541` `ENV PATH="/opt/hermes/bin:/opt/hermes/.venv/bin:..."` · `:591` `ENTRYPOINT [ "/opt/hermes/docker/entrypoint-dispatch.sh" ]` · `:592` `CMD [ ]`
- `docker/entrypoint-dispatch.sh:17-26` ถ้าเป็น PID 1 ให้ `exec /init /opt/hermes/docker/main-wrapper.sh "$@"` (s6-overlay)
- `docker/main-wrapper.sh:31` `drop()` · `:40-58` ปฏิเสธ `--user` ที่ไม่ใช่ root/hermes · `:79-80` ไม่มีคำสั่ง = รัน `hermes`
- `docker/hermes-exec-shim.sh:43` `REAL=/opt/hermes/.venv/bin/hermes` · `:54-56` ไม่ใช่ root = รันตรง · `:59-63` `HERMES_DOCKER_EXEC_AS_ROOT` · `:71` `S6_SUID=/command/s6-setuidgid` · `:85-87` `export HOME=/opt/data` แล้ว `exec "$S6_SUID" hermes "$REAL" "$@"`
- docs `website/docs/user-guide/docker.md:398-400` `/opt/hermes` immutable · `:406` root shell ใช้อย่างตั้งใจ · `:769` gateway เป็น root ถูกปฏิเสธ · `:789-796` exec ลดสิทธิ์อัตโนมัติ

## 5. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้นยืนยันบน Windows แล้ว · CMD ธรรมดา (Win+R → `cmd`) · เปิด Docker Desktop ให้ Engine running ก่อน · ขั้นที่ 4-30 เริ่มที่ `D:\hermes-learn\hermes-anatomy\labs\15-exec` · **ขั้นที่ 7-12 อยู่ใน container** (prompt `/tmp $`) เข้าด้วยขั้นที่ 6 ออกด้วยขั้นที่ 13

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

1. **ทำไปเพื่ออะไร:** ได้โฟลเดอร์ `labs\15-exec` ที่ยังอยู่ใน PR #38
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 38
   ```
4. **อธิบาย:** ดึง branch ของ PR #38 แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 15 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่าง):**
   ```text
   Switched to a new branch 'claude/project-thread-ykln6n'
   ```
   ถ้าเคย checkout PR #36 ไว้ (ชื่อ branch เดียวกัน) อาจเห็น `Switched to branch ...` และ `Your branch is behind` แทน แล้ว gh จะดึงของใหม่ให้เอง
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · `fatal: Not possible to fast-forward` = branch เก่าของบท 14 ค้างอยู่ ใช้ `gh pr checkout 38 --force` · undo: `git switch main`

#### ขั้นที่ 3: เข้าโฟลเดอร์ทดลอง

1. **ทำไปเพื่ออะไร:** compose ใช้ `compose.yaml` ของโฟลเดอร์ปัจจุบัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   cd labs\15-exec
   ```
4. **อธิบาย:** path สัมพัทธ์ต่อจากโฟลเดอร์ปัจจุบัน · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy\labs\15-exec>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ทำขั้นที่ 2

#### ขั้นที่ 4: อ่าน compose.yaml

1. **ทำไปเพื่ออะไร:** หาบรรทัด `user:`, `working_dir:` และ `environment:` ที่จะไปโผล่ใน exec และ inspect
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   type compose.yaml
   ```
4. **อธิบาย:** `type` = แสดงเนื้อไฟล์ · จุดที่ต้องดู: `user: "10000:10000"`, `working_dir: /tmp`, `APP_MODE: lab` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เนื้อไฟล์ ขึ้นต้นด้วย `# labs/15-exec/compose.yaml` (ภาษาไทยในคอมเมนต์อาจเพี้ยนใน CMD เปิด `code compose.yaml` จะอ่านชัด)
6. **ถ้า error:** `The system cannot find the file specified.` = อยู่ผิดโฟลเดอร์ ดูขั้นที่ 3

#### ขั้นที่ 5: เปิด project

1. **ทำไปเพื่ออะไร:** สร้าง container `lesson15-app-1`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** แบบบท 11 · `alpine:3.24.4` มีจากบท 10 · เปลี่ยนอะไร: มี network `lesson15_default` และ container `lesson15-app-1`
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Network lesson15_default Created
    Container lesson15-app-1 Created
    Container lesson15-app-1 Started
   ```
6. **ถ้า error:** `Conflict. The container name "/lesson15-app-1" is already in use` = `docker rm -f lesson15-app-1` แล้วรันใหม่ · undo: `docker compose down` (ขั้นที่ 28)

> **ก่อนขั้นที่ 6:** ขั้นที่ 6 พาเข้า shell ใน container prompt จะเปลี่ยนจาก `D:\...>` เป็น `/tmp $` ตั้งแต่ตรงนั้นคุณอยู่ใน Linux จนกว่าจะพิมพ์ `exit` (ขั้นที่ 13)

#### ขั้นที่ 6: เข้า container

1. **ทำไปเพื่ออะไร:** เปิด shell ข้างใน `lesson15-app-1`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose exec app sh
   ```
4. **อธิบาย:** `docker compose exec` = รันคำสั่งเพิ่มใน container ที่รันอยู่ · `app` = ชื่อ **service** ในไฟล์ (ไม่ใช่ชื่อ container) · `sh` = shell ของ Alpine · compose ต่อ keyboard และหน้าจอให้เอง (เทียบได้กับ `docker exec -it lesson15-app-1 sh`) · เปลี่ยนอะไร: มีโปรเซส `sh` เพิ่มใน container
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):** prompt เป็น
   ```text
   /tmp $
   ```
   `/tmp` มาจาก `working_dir:` และ `$` เพราะไม่ใช่ root
6. **ถ้า error:** `service "app" is not running` = ทำขั้นที่ 5 ก่อน · `exec: "bash": executable file not found` = พิมพ์ `sh` (Alpine ไม่มี `bash`)

#### ขั้นที่ 7: เป็นใครอยู่ 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า exec ได้ผู้ใช้จาก `user:` ของ compose
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   id
   ```
4. **อธิบาย:** `id` = บอก UID (เลขผู้ใช้), GID (เลขกลุ่ม) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   uid=10000 gid=10000 groups=10000
   ```
   ไม่มีชื่อในวงเล็บเพราะ Alpine ไม่มีผู้ใช้ UID 10000 ใน `/etc/passwd` (ใน image ของ Hermes จะเห็น `uid=10000(hermes)`)
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `uid=0(root)` = compose.yaml ไม่ใช่ของบทนี้ แปะ `type compose.yaml` กลับมา

#### ขั้นที่ 8: ผู้ใช้ไม่มีชื่อ

1. **ทำไปเพื่ออะไร:** เห็นว่า UID ทำงานได้แม้ไม่มีชื่อ ชื่อเป็นแค่ป้ายใน `/etc/passwd`
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   whoami
   ```
4. **อธิบาย:** `whoami` = แปลง UID เป็นชื่อ หาไม่เจอจึง error · Hermes สร้างผู้ใช้ `hermes` UID 10000 ไว้ใน image (`docker exec -u hermes` จึงใช้ชื่อได้) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   whoami: unknown uid 10000
   ```
6. **ถ้า error:** ไม่มี (error นี้คือผลที่ถูก)

#### ขั้นที่ 9: โปรเซสใน container 📋

1. **ทำไปเพื่ออะไร:** เห็นโปรเซสหลัก (PID 1) กับโปรเซสที่ exec เพิ่มเข้ามา
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   ps
   ```
4. **อธิบาย:** `ps` = รายการโปรเซส · PID 1 = `command:` ใน compose.yaml ถ้ามันจบ container ก็หยุด · `sh` และ `ps` = ของ exec · container เห็นแค่โปรเซสของตัวเอง ไม่เห็นของ Windows หรือ container อื่น · ใน Hermes PID 1 คือ `s6-svscan` (หัวข้อ 2) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud เลข PID อาจต่าง):**
   ```text
   PID   USER     TIME  COMMAND
       1 10000     0:00 sh -c echo "app started as uid $(id -u) in $(pwd)" trap 'e
       9 10000     0:00 sleep 3600
      16 10000     0:00 sh
      22 10000     0:00 ps
   ```
   บรรทัดยาวถูกตัดตามความกว้างหน้าต่าง
   📋 แปะบรรทัด PID 1 (ตัดท้ายได้)
6. **ถ้า error:** ไม่มี

#### ขั้นที่ 10: โฟลเดอร์ปัจจุบันและ HOME

1. **ทำไปเพื่ออะไร:** เห็นว่า `working_dir:` เป็นจุดเริ่มของ exec
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   pwd
   ```
4. **อธิบาย:** `pwd` = print working directory · ได้ `/tmp` ตาม `working_dir:` (ของ Hermes คือ `/opt/hermes` ตาม `Dockerfile:181`) · ลอง `echo $HOME` จะได้ `/` เพราะผู้ใช้ไม่มีบ้าน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   /tmp
   ```
6. **ถ้า error:** ไม่มี

#### ขั้นที่ 11: env จาก compose

1. **ทำไปเพื่ออะไร:** อ่าน env ใน shell ของ Linux (ใช้ `$` ไม่ใช่ `%` แบบ CMD)
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   echo $APP_MODE
   ```
4. **อธิบาย:** `$APP_MODE` = ค่าของตัวแปร (ใน CMD จะเขียน `%APP_MODE%`) · ค่ามาจาก `environment:` (บท 12) · `env` จะแสดงทั้งหมด · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   lab
   ```
6. **ถ้า error:** บรรทัดว่าง = พิมพ์ชื่อตัวแปรผิด (ตัวพิมพ์ใหญ่-เล็กต่างกันใน Linux)

#### ขั้นที่ 12: ผู้ใช้ทั่วไปเขียนที่ของ root ไม่ได้ (ตั้งใจให้ error)

1. **ทำไปเพื่ออะไร:** เห็นผลของการไม่ใช่ root แบบเดียวกับที่ผู้ใช้ `hermes` แก้ `/opt/hermes` ไม่ได้
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   touch /root/x
   ```
4. **อธิบาย:** `touch ไฟล์` = สร้างไฟล์ว่าง · `/root` เป็นของ root · ใน cloud ผู้ใช้ `hermes` ลอง `touch /opt/hermes/y` ก็ได้ `Permission denied` เหมือนกัน (docs `docker.md:400`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   touch: /root/x: Permission denied
   ```
6. **ถ้า error:** ถ้าสร้างได้ = กำลังเป็น root ดูขั้นที่ 7

#### ขั้นที่ 13: ออกจาก container

1. **ทำไปเพื่ออะไร:** กลับมาที่ CMD
2. **เปิดที่ไหน:** [Container] อยู่ที่: ใน `lesson15-app-1` (prompt `/tmp $`)
3. **คำสั่ง:**
   ```sh
   exit
   ```
4. **อธิบาย:** ปิด `sh` ของ exec · container ยังรันต่อเพราะ PID 1 ยังอยู่ · Ctrl+D ได้ผลเหมือนกัน · เปลี่ยนอะไร: โปรเซส `sh` หาย
5. **ผลที่ควรเห็น:** prompt กลับเป็น `D:\hermes-learn\hermes-anatomy\labs\15-exec>`
6. **ถ้า error:** prompt ยังเป็น `/tmp $` = พิมพ์ `exit` อีกครั้ง

#### ขั้นที่ 14: exec คำสั่งเดียวจาก CMD

1. **ทำไปเพื่ออะไร:** รันคำสั่งใน container โดยไม่ต้องเข้า shell
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose exec app id
   ```
4. **อธิบาย:** ทุกอย่างหลังชื่อ service คือคำสั่งที่รันใน container · รันเสร็จกลับมาที่ CMD ทันที · แบบนี้คือวิธีที่จะใช้กับ Hermes: `docker compose exec hermes hermes config get ...` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   uid=10000 gid=10000 groups=10000
   ```
6. **ถ้า error:** `service "app" is not running` = ทำขั้นที่ 5

#### ขั้นที่ 15: exec เป็น root 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า `-u` ทับผู้ใช้ได้ (Hermes ได้ root เป็นค่าเริ่มต้นเพราะ `Dockerfile:415` `USER root`)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose exec -u root app id
   ```
4. **อธิบาย:** `-u root` (หรือ `--user`) = รันเป็นผู้ใช้นี้แทนค่าใน compose · ต้องวาง flag **ก่อน**ชื่อ service · กลับกันกับ Hermes ใช้ `-u hermes` เพื่อลดสิทธิ์ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตัดท้าย):**
   ```text
   uid=0(root) gid=0(root) groups=0(root),1(bin),2(daemon),...
   ```
   📋 แปะคำแรก `uid=...`
6. **ถ้า error:** `exec: "-u": executable file not found in $PATH` = วาง `-u` หลัง `app` (Docker คิดว่า `-u` คือคำสั่ง) ให้ย้ายมาก่อนชื่อ service

#### ขั้นที่ 16: exec ในโฟลเดอร์อื่น

1. **ทำไปเพื่ออะไร:** เห็นว่า `-w` ทับ `working_dir:`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose exec -w / app pwd
   ```
4. **อธิบาย:** `-w /` (หรือ `--workdir`) = เริ่มที่ `/` ของ container · `/` ตรงนี้เป็น path ฝั่ง Linux ไม่เกี่ยวกับ D: · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   /
   ```
6. **ถ้า error:** `no such file or directory` = path ไม่มีใน container

#### ขั้นที่ 17: exec พร้อม env เพิ่ม 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า `-e` เพิ่ม env ให้เฉพาะโปรเซสของ exec ครั้งนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose exec -e GREETING=hi app printenv GREETING APP_MODE
   ```
4. **อธิบาย:** `-e ชื่อ=ค่า` = env เพิ่มเฉพาะครั้งนี้ (PID 1 ไม่เห็น) · `printenv ชื่อ...` = พิมพ์ค่าของตัวแปรที่ระบุทีละบรรทัด · แบบเดียวกับ `docker exec -e HERMES_DOCKER_EXEC_AS_ROOT=1 hermes <cmd>` ของ Hermes (docs `docker.md:796`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   hi
   lab
   ```
   📋 แปะ 2 บรรทัดนี้
6. **ถ้า error:** `exec: "-e": executable file not found` = `-e` อยู่หลัง `app` ให้ย้ายมาก่อน · ได้แค่ `lab` = ลืม `-e GREETING=hi`

#### ขั้นที่ 18: เก็บผล inspect ลงไฟล์

1. **ทำไปเพื่ออะไร:** ได้ JSON ทั้งก้อนไว้เปิดอ่านใน VS Code (ยาวเกินจะอ่านใน CMD)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker inspect lesson15-app-1 > "%TEMP%\lesson15-inspect.json"
   ```
4. **อธิบาย:** `docker inspect` ใช้ชื่อ **container** (ไม่ใช่ชื่อ service) · `>` = ส่ง output ลงไฟล์แทนหน้าจอ (ทับถ้ามีอยู่แล้ว) · ใส่ `"..."` ครอบ path เผื่อชื่อผู้ใช้ Windows มีช่องว่าง · `%TEMP%` = ตัวแปรของ Windows ชี้ไปโฟลเดอร์ไฟล์ชั่วคราวของคุณ (ใช้ที่นี่เพื่อไม่ให้ไฟล์ไปอยู่ใน repo) · เปลี่ยนอะไร: มีไฟล์ใหม่ใน `%TEMP%` · ลบในขั้นที่ 29
5. **ผลที่ควรเห็น:** ไม่มี output · เช็กได้ด้วย `dir "%TEMP%\lesson15-inspect.json"` (ขนาดราว 8-10 KB)
6. **ถ้า error:** `Error: No such object: lesson15-app-1` = container ไม่ได้รัน ดูขั้นที่ 5

#### ขั้นที่ 19: เปิด JSON ใน VS Code

1. **ทำไปเพื่ออะไร:** อ่านโครงสร้างทั้งหมด พับ/กางหัวข้อ `State`, `Config`, `HostConfig`, `Mounts`, `NetworkSettings` ได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   code "%TEMP%\lesson15-inspect.json"
   ```
4. **อธิบาย:** `code` = เปิดไฟล์ใน VS Code (ติดตั้งในบท 03) · ไฟล์ขึ้นต้นด้วย `[` เพราะ inspect คืนค่าเป็น list (รับหลายชื่อได้) · ใช้ Ctrl+F หา `"User"`, `"WorkingDir"`, `"Env"`, `"com.docker.compose.project.working_dir"` · เปลี่ยนอะไร: ไม่เปลี่ยน (อย่ากดบันทึกถ้าแก้)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud 5 บรรทัดแรก):**
   ```text
   [
       {
           "Id": "406c8653010da09f81b872b2edb0de0135bd9392a4c57923dd2eef470c61e675",
           "Created": "2026-12-04T07:26:34.900018992Z",
           "Path": "sh",
   ```
   บน Windows คาดว่า label `com.docker.compose.project.working_dir` เป็น `D:\hermes-learn\hermes-anatomy\labs\15-exec`
6. **ถ้า error:** `'code' is not recognized` = เปิดหน้าต่าง CMD ใหม่ (บท 03) หรือใช้ `notepad "%TEMP%\lesson15-inspect.json"`

#### ขั้นที่ 20: สถานะของ container 📋

1. **ทำไปเพื่ออะไร:** เลือกอ่านเฉพาะ `State` ด้วย `--format`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker inspect lesson15-app-1 --format "{{.State.Status}} pid={{.State.Pid}} started={{.State.StartedAt}}"
   ```
4. **อธิบาย:** `--format "..."` = Go template (บท 14) · `.State.Status` = เดินเข้าไปในก้อน JSON ตามชื่อ (`State` → `Status`) · `Pid` = เลขโปรเซสของ PID 1 **บน VM** (ไม่ใช่ 1 เพราะมองจากนอก container) · เวลาเป็น UTC (ไทย = +7 ชั่วโมง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   running pid=1339 started=2026-12-04T07:26:34.915187755Z
   ```
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `Template parsing error` = เครื่องหมายคำพูดหรือ `{{ }}` ไม่ครบ copy ใหม่ทั้งบรรทัด

#### ขั้นที่ 21: config ของ container 📋

1. **ทำไปเพื่ออะไร:** เห็นค่าที่ compose ใส่ลงไปจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker inspect lesson15-app-1 --format "user={{.Config.User}} wd={{.Config.WorkingDir}} cmd={{json .Config.Cmd}}"
   ```
4. **อธิบาย:** `{{json ...}}` = พิมพ์ค่าเป็น JSON (list ของคำสั่ง) · `\n` ใน `cmd` คือขึ้นบรรทัดใหม่ของสคริปต์ใน compose.yaml · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตัดท้าย):**
   ```text
   user=10000:10000 wd=/tmp cmd=["sh","-c","echo \"app started as uid $(id -u) in $(pwd)\"\ntrap 'exit 0' TERM\n..."]
   ```
   📋 แปะส่วน `user=... wd=...`
6. **ถ้า error:** แบบขั้นที่ 20

#### ขั้นที่ 22: config ของ image เทียบกัน 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า container = ค่าใน image + ค่าที่ compose ทับ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker image inspect alpine:3.24.4 --format "user={{.Config.User}} wd={{.Config.WorkingDir}} cmd={{json .Config.Cmd}}"
   ```
4. **อธิบาย:** `docker image inspect` = inspect ของ image · alpine ไม่กำหนด user (= root), อยู่ที่ `/`, คำสั่ง `/bin/sh` · compose ทับทั้ง 3 ค่า · ของ Hermes image: `user=root wd=/opt/hermes cmd=null` และ `Entrypoint` เป็น `entrypoint-dispatch.sh` (ผลจริงจาก cloud) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   user= wd=/ cmd=["/bin/sh"]
   ```
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `No such image` = ลบ alpine ไปแล้ว รัน `docker pull alpine:3.24.4`

#### ขั้นที่ 23: label ที่ compose ติดไว้

1. **ทำไปเพื่ออะไร:** เห็นว่า compose จำ container ของตัวเองได้ยังไง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker inspect lesson15-app-1 --format "{{json .Config.Labels}}"
   ```
4. **อธิบาย:** label = ป้ายชื่อ-ค่าที่แปะกับ container · compose หา container ของ project จาก `com.docker.compose.project` + `service` (บท 11) · `project.working_dir` = โฟลเดอร์ของ compose.yaml · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตัดบางส่วน):**
   ```text
   {"com.docker.compose.config-hash":"78a82243...","com.docker.compose.container-number":"1","com.docker.compose.oneoff":"False","com.docker.compose.project":"lesson15","com.docker.compose.project.working_dir":"/home/user/hermes-anatomy/labs/15-exec","com.docker.compose.service":"app","com.docker.compose.version":"5.7.1"}
   ```
   บน Windows คาดว่า `working_dir` เป็น `D:\\hermes-learn\\hermes-anatomy\\labs\\15-exec` (`\\` = `\` ใน JSON)
6. **ถ้า error:** แบบขั้นที่ 20

#### ขั้นที่ 24: หยุด container

1. **ทำไปเพื่ออะไร:** เตรียมดูว่าเกิดอะไรเมื่อ exec ใส่ container ที่ไม่ได้รัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose stop
   ```
4. **อธิบาย:** `stop` = หยุด แต่ไม่ลบ container (ต่างจาก `down`) · เปลี่ยนอะไร: container เป็น `Exited` ยังเห็นใน `docker ps -a`
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson15-app-1 Stopped
   ```
6. **ถ้า error:** ถ้าค้างราว 10 วินาที = `trap` ไม่ทำงาน (จะเห็น `exit=137` ในขั้นที่ 26) แปะกลับมา

#### ขั้นที่ 25: exec ใส่ container ที่หยุด (ตั้งใจให้ error)

1. **ทำไปเพื่ออะไร:** เห็นว่า exec ต้องมีโปรเซสหลักรันอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose exec app id
   ```
4. **อธิบาย:** container หยุดแล้วไม่มี namespace ให้เข้า · ถ้า Hermes boot ไม่ขึ้น (container restart วน) ก็จะ exec ไม่ได้ ต้องดู `docker compose logs` แทน (บท 24) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   service "app" is not running
   ```
6. **ถ้า error:** ถ้าได้ `uid=10000` = ขั้นที่ 24 ยังไม่เสร็จ

#### ขั้นที่ 26: inspect ของ container ที่หยุด 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า inspect ยังอ่านได้แม้ container หยุด และบอก exit code
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker inspect lesson15-app-1 --format "{{.State.Status}} exit={{.State.ExitCode}} finished={{.State.FinishedAt}}"
   ```
4. **อธิบาย:** `exited` = หยุดแล้ว · `ExitCode` 0 = จบแบบปกติ (`trap 'exit 0' TERM`) ถ้าโปรแกรมพังจะเป็นเลขอื่น เช่น 1 หรือ 137 (ถูก kill) · ใช้ตรวจ Hermes ตอน boot ไม่ขึ้น · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   exited exit=0 finished=2026-12-04T07:26:51.504802272Z
   ```
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `exit=137` = หยุดไม่ทันใน 10 วินาทีเลยถูก kill แปะกลับมา

#### ขั้นที่ 27: run สร้าง container ใหม่

1. **ทำไปเพื่ออะไร:** เทียบ `run` กับ `exec`: run ไม่ต้องให้ container หลักรันอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose run --rm app id
   ```
4. **อธิบาย:** `run` = สร้าง container ใหม่จาก service `app` (ได้ `user:`, env เดียวกัน) แล้วรัน `id` แทน `command:` · `--rm` = ลบทิ้งเมื่อจบ · ชื่อเป็น `lesson15-app-run-<เลขสุ่ม>` · docs ของ Hermes ใช้หลักเดียวกันกับ setup wizard (`docker run -it --rm ... setup`, `docker.md:49-53`) ตอนยังไม่มี container หลัก · เปลี่ยนอะไร: ไม่เหลืออะไรหลังจบ
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson15-app-run-482b19354496 Created
   uid=10000 gid=10000 groups=10000
   ```
6. **ถ้า error:** เหลือ container `lesson15-app-run-...` ใน `docker ps -a` = ลืม `--rm` ลบด้วย `docker rm <ชื่อ>`

#### ขั้นที่ 28: ปิด project

1. **ทำไปเพื่ออะไร:** เก็บกวาดของ `lesson15`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   docker compose down
   ```
4. **อธิบาย:** ลบ container ที่หยุดอยู่และ network · เปลี่ยนอะไร: ไม่เหลือของ `lesson15` ใน Docker
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson15-app-1 Removed
    Network lesson15_default Removed
   ```
6. **ถ้า error:** แปะ `docker ps -a --filter name=lesson15` กลับมา

#### ขั้นที่ 29: ลบไฟล์ JSON ชั่วคราว

1. **ทำไปเพื่ออะไร:** เก็บกวาดไฟล์จากขั้นที่ 18
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   del "%TEMP%\lesson15-inspect.json"
   ```
4. **อธิบาย:** `del` = ลบไฟล์ (ไม่ลงถังขยะ) · ปิดแท็บใน VS Code ก่อน · เปลี่ยนอะไร: ไฟล์ใน `%TEMP%` หาย
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** `Could Not Find` = ลบไปแล้ว ข้ามได้ · `The process cannot access the file` = ปิดไฟล์ใน VS Code ก่อน

#### ขั้นที่ 30: กลับไปที่ root ของ repo

1. **ทำไปเพื่ออะไร:** เตรียมดูไฟล์ของ upstream
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\15-exec`
3. **คำสั่ง:**
   ```cmd
   cd ..\..
   ```
4. **อธิบาย:** `..` = ถอยขึ้นหนึ่งชั้น สองครั้ง · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy>`
6. **ถ้า error:** prompt ไม่ตรง = ใช้ `cd /d D:\hermes-learn\hermes-anatomy`

#### ขั้นที่ 31: USER, WORKDIR, ENTRYPOINT ของ Hermes 📋

1. **ทำไปเพื่ออะไร:** เห็นบรรทัดใน Dockerfile ที่ทำให้ `exec` เข้าไปเป็น root ที่ `/opt/hermes`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /i /b /c:"USER" /c:"WORKDIR" /c:"ENTRYPOINT" upstream\hermes-agent\Dockerfile
   ```
4. **อธิบาย:** `findstr` = หาข้อความ · `/n` = เลขบรรทัด · `/i` = ไม่สนตัวพิมพ์ใหญ่-เล็ก (กัน bug ของ findstr ตอนใช้ `/c:` หลายตัว) · `/b` = เฉพาะที่อยู่ต้นบรรทัด · ใส่ `/c:"..."` หลายตัว = หาคำไหนก็ได้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
   181:WORKDIR /opt/hermes
   415:USER root
   591:ENTRYPOINT [ "/opt/hermes/docker/entrypoint-dispatch.sh" ]
   ```
   📋 แปะ 3 บรรทัดนี้
6. **ถ้า error:** `FINDSTR: Cannot open` = submodule ว่าง รัน `git submodule update --init`

#### ขั้นที่ 32: shim ที่ลดสิทธิ์ของ exec 📋

1. **ทำไปเพื่ออะไร:** เห็นบรรทัดที่ทำให้ `docker compose exec hermes hermes ...` รันเป็นผู้ใช้ `hermes` แม้ exec เข้าไปเป็น root
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /i /c:"exec \"$S6_SUID\"" /c:"id -u" upstream\hermes-agent\docker\hermes-exec-shim.sh
   ```
4. **อธิบาย:** `/i` = ไม่สนตัวพิมพ์ใหญ่-เล็ก · `\"` ใน `/c:"..."` = เครื่องหมายคำพูดที่เป็นส่วนของคำค้น (findstr รองรับ) · บรรทัด 54 = ถ้าไม่ใช่ root รันตรง · บรรทัด 87 = ถ้าเป็น root ส่งต่อผ่าน `s6-setuidgid hermes` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
   54:if [ "$(id -u)" != "0" ]; then
   87:exec "$S6_SUID" hermes "$REAL" "$@"
   ```
   📋 แปะ 2 บรรทัดนี้
6. **ถ้า error:** ไม่มี output = เครื่องหมายคำพูดเพี้ยนตอน copy ลอง `findstr /n /c:"S6_SUID" upstream\hermes-agent\docker\hermes-exec-shim.sh` (จะได้หลายบรรทัด รวม 71 และ 87)

## 6. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-14 · รายละเอียด 6 ส่วนครบในหน้าเว็บหัวข้อ 7 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน Claude อัปเดต PR เดิม แล้วค่อย merge** · PR นี้มีการเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 14 ออกด้วย

1. **ดูเว็บบท 15 ก่อน merge:** `docker compose up -d` แล้วเปิด `http://127.0.0.1:8080/lessons/15-exec-inspect.html` (ถ้าตั้ง `WEB_PORT` ไว้ ใช้เลขนั้น) · บนเครื่อง: มี container `hermes-anatomy-web-1` · GitHub: ไม่เปลี่ยน
2. **ดึงการแก้ล่าสุดของ PR:** `git pull` (บน branch ของ PR) · บนเครื่อง: ได้ commit ผลจริงจาก Windows
3. **เช็ก build ของ PR:** `gh pr checks 38` ต้องเห็น `build` `pass`
4. **merge:** `gh pr merge 38 --merge` · GitHub: `main` ได้บท 15 · undo: ปุ่ม Revert ในหน้า PR
5. **กลับ main:** `git switch main`
6. **ดึงของล่าสุด:** `git pull`
7. **submodule:** `git submodule update --init` (หมุดไม่เปลี่ยน ไม่มี output)
8. **เช็ก:** `git log --oneline -5` บนสุดเป็น `Merge pull request #38 ...` และ `git status` = clean
9. **ติด tag:** `gh release create lesson-15 --target main --title "Lesson 15" --generate-notes` · undo: `gh release delete lesson-15 --cleanup-tag`
10. **สร้าง /v/15/ (หลังติด tag):** `gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main`
11. **ปิดเว็บ:** `docker compose down`

## 7. Checklist

- [ ] เข้า container ด้วย `docker compose exec app sh` และออกด้วย `exit`
- [ ] `id` ใน container = `uid=10000` 📋 · `whoami` = `unknown uid`
- [ ] `ps` เห็น PID 1 = `command:` ของ compose 📋
- [ ] `exec -u root` ได้ `uid=0(root)` 📋 · `-w /` ได้ `/` · `-e GREETING=hi` ได้ `hi` + `lab` 📋
- [ ] เปิด `%TEMP%\lesson15-inspect.json` ใน VS Code
- [ ] `--format` อ่าน `State` 📋, `Config` 📋 และ image config 📋
- [ ] exec ใส่ container ที่หยุดไม่ได้ · inspect บอก `exited exit=0` 📋
- [ ] `run --rm` สร้าง container ใหม่แล้วลบเอง
- [ ] `down` + `del` แล้วไม่เหลือของ `lesson15`
- [ ] เจอ `415:USER root` และบรรทัด 54, 87 ของ shim 📋
- [ ] ตอบ quiz ครบ
- [ ] แปะผล 📋 ทั้งหมดในข้อความเดียว → Claude อัปเดต PR → merge PR #38, ติด tag `lesson-15`, รัน `gh workflow run pages.yml`

## 8. Quiz

1. `docker compose exec app sh` กับ `docker compose run --rm app sh` ต่างกันยังไง → **exec เข้า container ตัวที่รันอยู่ (ต้องรันอยู่)** run สร้าง container ตัวใหม่แล้วลบเมื่อจบ
2. พิมพ์ `exit` ใน shell ของ exec แล้ว container เป็นยังไง → **ยังรันต่อ** เพราะ exit ปิดแค่ `sh` ของ exec ส่วน PID 1 (`command:`) ยังอยู่
3. `docker compose exec hermes sh` จะได้ผู้ใช้อะไร และทำไม → **root** เพราะ `Dockerfile:415` `USER root` และ exec ได้ user จาก config ของ container
4. ทำไม `docker compose exec hermes hermes config set ...` จึงไม่สร้างไฟล์ของ root ใน `/opt/data` → **`hermes` บน PATH คือ shim** (`/opt/hermes/bin/hermes`) เห็นว่าเป็น root แล้วส่งต่อผ่าน `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
5. อยากรู้ว่า compose ใส่ env และ working directory อะไรให้ container จริง ๆ ใช้อะไร → **`docker inspect <container> --format "{{.Config.Env}} {{.Config.WorkingDir}}"`** ซึ่งเป็นค่าที่รวม image + compose แล้ว (ขั้นที่ 19 หา `"Env"`, ขั้นที่ 21-22)

## 9. คำถามค้าง

- ผู้เรียนรันผ่านทุกขั้นแล้ว ยังไม่ได้แปะค่าละเอียดของ: path ใน label `project.working_dir`, ไฟล์ `%TEMP%`, `code` เปิด JSON ได้
- `docker compose exec` บน Windows ต่อ TTY ให้ CMD ได้ปกติไหม (ใน cloud ทดสอบผ่าน `script` ได้ prompt `/tmp $`)
- บท 20-21: exec เข้า Hermes จริงด้วย `-u hermes` และดู `ps` ของ s6 บนเครื่อง Windows

 Hermes รันงานจริงเป็นผู้ใช้ `hermes` (UID 10000) ไม่ใช่ root | เหมือนผู้จัดการที่มีกุญแจทุกห้อง กับพนักงานที่มีกุญแจเฉพาะห้องตัวเอง |
| `docker inspect` | พิมพ์ JSON ทุกอย่างที่ Engine รู้เกี่ยวกับ container หรือ image เช่น `State`, `Config.User`, `Mounts` ใช้ดูค่าจริงหลังรวม image กับ compose | เหมือนขอดูทะเบียนประวัติฉบับเต็มของรถ ไม่ใช่แค่ดูจากภายนอก |
| JSON | รูปแบบข้อมูลแบบข้อความ ใช้ `{ }` เป็นกลุ่ม `[ ]` เป็นรายการ และ `"ชื่อ": ค่า` Docker และ Hermes ใช้เก็บและส่งข้อมูลจำนวนมาก | เหมือนแบบฟอร์มที่มีช่องชื่อกำกับ ทั้งคนและโปรแกรมอ่านได้ตรงกัน |
| shim (`hermes-exec-shim.sh`) | สคริปต์ตัวกลางที่ `/opt/hermes/bin/hermes` ถ้าเรียกเป็น root มันจะสลับเป็นผู้ใช้ `hermes` ก่อนเรียกโปรแกรมจริง `exec hermes hermes ...` จึงปลอดภัย | เหมือนพนักงานต้อนรับที่เปลี่ยนป้ายชื่อให้แขกก่อนพาเข้าห้อง ทุกคนเข้าไปในฐานะเดียวกัน |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [container](10-image-container.md) (บท 10) · [shell](01-open-cmd.md) (บท 01)
<!-- glossary:end -->
