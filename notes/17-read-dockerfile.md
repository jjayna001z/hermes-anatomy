# บท 17: อ่าน Dockerfile ของ hermes-agent ทีละ stage

- Phase 1: พื้นฐาน Docker · anatomy: `docker` · shell: CMD · issue [#41](https://github.com/jjayna001z/hermes-anatomy/issues/41) · PR #42
- หน้าเว็บ: `site/lessons/17-read-dockerfile.html` (ล่าสุด) และ `/v/17/` (snapshot หลังติด tag `lesson-17`)
- ไฟล์ทดลอง: `labs/17-multistage/Dockerfile`, `labs/17-multistage/compose.yaml`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

`Dockerfile` คือสูตรสร้าง image: อ่านจากบนลงล่าง ทุกบรรทัด `RUN` / `COPY` กลายเป็น layer (ชั้นไฟล์ที่ซ้อนกัน) ส่วน `ENV` / `USER` / `WORKDIR` / `VOLUME` / `ENTRYPOINT` / `CMD` กลายเป็นค่าตั้งต้นของ container (บท 15 เห็นเป็น `Config`) · Dockerfile ของ Hermes ยาว 592 บรรทัดและเป็นแบบ **multi-stage** (หลายช่วง: มี `FROM` 7 ครั้ง) บทนี้เริ่มจาก Dockerfile ย่อ 2 stage ใน `labs\17-multistage` ที่ build บนเครื่องได้ในไม่กี่วินาที แล้วอ่านของจริงด้วย `findstr`, VS Code และ `docker history` ของ image ที่มีอยู่ในเครื่องแล้ว **ไม่ build image ของ Hermes เอง** (comment ที่ `Dockerfile:133` บอกว่าใช้ 15-45 นาที)

> **ยืนยันบน Windows แล้วทุกขั้น** (ผู้เรียนรายงานว่าผ่าน 2026-12-08 ยังไม่ได้แปะค่าละเอียด จึงคงคำว่า "บน Windows คาดว่า" ไว้) · output ที่แสดงเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux, containerd image store, 2026-12-04) และ image `nousresearch/hermes-agent:v0.23.6` ขั้นที่ผลบน Windows น่าจะต่างเขียนไว้ว่า "บน Windows คาดว่า"
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก **แปะผลของทุก 📋 รวมในข้อความเดียว** หรือพิมพ์ "ผ่าน" · เปิด Docker Desktop ให้ Engine running ก่อน
> **ปลอดภัยกับของเดิมในเครื่อง:** ของที่บทนี้สร้างชื่อขึ้นต้นด้วย `lesson17` (image `lesson17-app`, network `lesson17_default`, container ชั่วคราว `lesson17-app-run-...` ที่ลบเอง) ลบด้วย `docker compose down --rmi local` ในโฟลเดอร์ `labs\17-multistage` · ขั้นที่ 18-23 ใช้ image `nousresearch/hermes-agent:latest` **ที่มีอยู่ในเครื่องแล้ว** แบบอ่านอย่างเดียว `docker run` ใส่ `--pull never` (ไม่ดาวน์โหลด) และ `--rm` (ลบเองเมื่อจบ) ไม่แตะ container `hermes` เดิม · ไม่มีคำสั่ง prune

## 1. ภาพรวม: Dockerfile → layer + Config

| คำสั่งใน Dockerfile | ทำอะไร | ได้ layer ไหม | เห็นตรงไหน |
|---|---|---|---|
| `FROM <image> AS <ชื่อ>` | เริ่ม stage ใหม่จาก image หรือ stage ก่อนหน้า | ได้ layer ของ base | `docker history` แถวล่างสุด |
| `RUN <คำสั่ง>` | รันคำสั่ง shell ตอน build | ได้ (ไฟล์ที่เปลี่ยน) | `history` แถว `RUN /bin/sh -c ...` |
| `COPY <ต้นทาง> <ปลายทาง>` | copy ไฟล์จาก build context (โฟลเดอร์ที่ build) | ได้ | `history` แถว `COPY ...` |
| `COPY --from=<stage>` | copy ไฟล์จาก stage อื่น | ได้ (เฉพาะไฟล์ที่หยิบ) | stage ต้นทาง**ไม่ติด**ไปใน image |
| `ARG` | ตัวแปรตอน build เท่านั้น | ไม่ได้ | `RUN |7 ...` = มี ARG 7 ตัวในขอบเขต |
| `ENV` | ตัวแปรตอน build **และ**ใน container | ไม่ได้ (0B) | `Config.Env` |
| `WORKDIR` | โฟลเดอร์เริ่มต้น | เล็กมาก | `Config.WorkingDir` |
| `USER` | ผู้ใช้ของคำสั่งถัดไปและของ container | ไม่ได้ | `Config.User` |
| `VOLUME` | จุดที่ Docker สร้าง anonymous volume ถ้าไม่ mount (บท 13, 16) | ไม่ได้ | `Config.Volumes` |
| `ENTRYPOINT` | โปรแกรมที่รันเสมอ | ไม่ได้ | `Config.Entrypoint` · ทับด้วย `--entrypoint` |
| `CMD` | argument เริ่มต้นของ ENTRYPOINT | ไม่ได้ | `Config.Cmd` · ทับด้วยคำที่พิมพ์ต่อท้ายตอน run |

**multi-stage ทำไปทำไม:** stage แรก ๆ ติดตั้งเครื่องมือหนัก (compiler, pnpm) เพื่อสร้างของ แล้ว stage สุดท้ายหยิบแค่ผลลัพธ์ด้วย `COPY --from=` เครื่องมือไม่ติดไปใน image · lab ของบทนี้พิสูจน์: stage `builder` สร้างไฟล์ 20 MB แต่ image ได้ 13MB เท่ากับ alpine (ขั้นที่ 6)

**cache:** Docker เก็บผลของแต่ละบรรทัดไว้ (build cache บท 16) ถ้าบรรทัดนั้นและทุกบรรทัดก่อนหน้าไม่เปลี่ยน จะใช้ของเดิม (`CACHED`) · Hermes จึง copy แค่ `pyproject.toml setup.py uv.lock` ก่อน (`Dockerfile:296`) แล้วติดตั้ง Python package (`:303`) ค่อย copy โค้ดทั้งหมดทีหลัง (`:406`) แก้โค้ดแล้วไม่ต้องติดตั้ง package ใหม่

## 2. Dockerfile ของ Hermes ทีละ stage

`FROM` 7 ครั้ง (`findstr /n /b "FROM"` ขั้นที่ 13):

```text
sqlite_build (8) ─────────────── libsqlite3 ───────────────┐ COPY --from (107)
runtime_base (47) ─┬─ python_deps (237) ─┬─ icons (313) ───┤ COPY --from (342)
                   │                     └─ runtime (363) ◄┘  ← image สุดท้าย
                   ├─ frontend_build (319) ── typescript, tui, web ──► runtime (365, 386, 387)
                   └─ webapp_build (349) ──── dist-webapp ──────────► runtime (388)
```

| stage | บรรทัด | ต่อจาก | ทำอะไร | ติดไปใน image ไหม |
|---|---|---|---|---|
| `sqlite_build` | `Dockerfile:8` | `debian:trixie` (ล็อก digest) | compile SQLite ใหม่ (`:11-45`) เพราะของ Debian มีบั๊ก WAL (`:1-4`) | เฉพาะไฟล์ `libsqlite3.so` 1.74MB (`:107`) |
| `runtime_base` | `:47` | `debian:trixie` digest เดียวกัน | apt package (`:79`), SQLite ใหม่ (`:107-119`), s6-overlay (`:141`), ผู้ใช้ `hermes` UID 10000 (`:178`), `WORKDIR /opt/hermes` (`:181`), uv/chromium/npm/ffmpeg/ripgrep (`:215`) | ติด (เป็นฐานของ `python_deps` → `runtime`) |
| `python_deps` | `:237` | `runtime_base` | copy แค่ `pyproject.toml setup.py uv.lock` (`:296`) แล้วสร้าง venv `/opt/hermes/.venv` (`:303`) | ติด |
| `icons` | `:313` | `python_deps` | วาดไอคอน (`:316`) | เฉพาะ `/tmp/hermes-icons` → `frontend_build` (`:342`) |
| `frontend_build` | `:319` | `runtime_base` | build TUI และ web dashboard ด้วย Node (`:332`, `:343`) | typescript, tui, web (`:365`, `:386`, `:387`) |
| `webapp_build` | `:349` | `runtime_base` | build desktop webapp (`:359-361`) | `dist-webapp` (`:388`) |
| `runtime` | `:363` | `python_deps` | photon sidecar (`:381-383`), copy โค้ดทั้งหมด (`:406`), `USER root` (`:415`), shim (`:416-418`), s6 services (`:468`), ENV (`:486-541`), `VOLUME` (`:557`), `ENTRYPOINT`/`CMD` (`:591-592`) | **นี่คือ image** |

**layer ใหญ่ของ image (ผลจริงจาก cloud, `docker history` ของ v0.23.6 รวมราว 3.52 GB = `virtual` ในบท 16):**

| SIZE | แถวใน history | บรรทัด | คืออะไร |
|---|---|---|---|
| 1.47GB | `RUN |7 ...` | `Dockerfile:215` | `pm.ensure` ติดตั้ง uv, chromium, npm, ffmpeg, ripgrep (chromium ใหญ่สุด) |
| 865MB | `RUN /bin/sh -c apt-get ...` | `:79` | apt package ระบบ + library ของ Chromium |
| 629MB | `RUN |7 ...` | `:303` | Python venv ทุก extra (`--extra all ...`) |
| 204MB | `COPY --chmod=a+rX,go-w . .` | `:406` | โค้ดทั้ง repo (ยกเว้นที่ `.dockerignore` กันไว้) |
| 134MB | `# debian.sh ...` | `:47` (`FROM`) | Debian trixie ฐาน |
| 121MB | `RUN |7 ...` | `:381-383` | `npm ci` ของ photon sidecar |
| 47.4MB | `COPY /opt/hermes/apps/desktop/dist-webapp ...` | `:388` | จาก `webapp_build` |
| 24.8MB / 4.3MB / 2.88MB | `COPY /opt/products/...` | `:365`, `:386`, `:387` | จาก `frontend_build` |
| 4.37MB | `RUN |7 ...` | `:409` | `python -m docker.build_agent` |
| 6.83MB | `RUN |7 ...` | `:141` | ดาวน์โหลด+ติดตั้ง s6-overlay |
| 3.07MB | `RUN |7 ...` | `:229` | `stage_manager_runtime` เตรียม `/opt/hermes/pm-runtime` |
| 1.74MB | `COPY /opt/sqlite-fixed/lib/... ` | `:107` | sqlite จาก `sqlite_build` |
| 1.29MB | `COPY pyproject.toml ...` | `:296` | ไฟล์ lock ของ Python |
| 1.15MB | `COPY pm/ pm/` | `:206` | โค้ดตัวจัดการ package (`pm`) |

- history มี 63 แถว แต่ layer จริง 39 ชั้น (แถว 0B = ENV/ARG/USER/... ไม่มีไฟล์) · ไม่มีแถวของ `sqlite_build`, `icons`, `frontend_build`, `webapp_build` เลย มีแค่ไฟล์ที่ `COPY --from=` หยิบมา
- แถวที่เขียนว่า `5 weeks ago` แต่ image build `2 days ago` = layer ที่ CI ใช้ซ้ำจาก build cache (`.github/workflows/docker.yml:253-254` `cache-from`/`cache-to: type=gha`)
- `USER root` (`:415`) เป็น `USER` บรรทัดเดียวในไฟล์ จึงเป็นเหตุให้ exec ได้ root (บท 15) · ผู้ใช้ `hermes` มีอยู่แต่ s6 เป็นคนลดสิทธิ์ตอนรัน
- `HERMES_PYTHON` ตั้ง 2 ครั้ง (`:232` ชี้ python ระบบระหว่าง build, `:556` ชี้ venv) ค่าใน image = ค่าสุดท้าย (`/opt/hermes/.venv/bin/python` ผลจริงจาก cloud)
- `PATH` (`:541`) ให้ `/opt/hermes/bin` (shim) มาก่อน (บท 15)
- `VOLUME [ "/opt/data" ]` (`:557`) + `HERMES_HOME=/opt/data` (`:503`) = ข้อมูลทั้งหมดอยู่ที่เดียว ซึ่งบท 20 จะ bind mount ไปที่ `D:\hermes-learn\hermes-data`
- `ENTRYPOINT [ "/opt/hermes/docker/entrypoint-dispatch.sh" ]` + `CMD [ ]` → สิ่งที่พิมพ์ต่อท้าย `docker run <image>` (เช่น `gateway run`) ส่งให้ dispatch ตัดสินใจ (อ่านละเอียดบท 18)
- docs `website/docs/user-guide/docker.md:885` มีวิธี build เอง (`docker build -t my-hermes:latest .`) บทเรียนนี้ใช้ image ทางการที่ล็อก digest แทน (README)

## 3. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `FROM ... AS builder` | stage | stage สร้างของ (ไม่ติดไปใน image) | `labs/17-multistage/Dockerfile:5` | BuildKit | ไม่มี | `labs\17-multistage\Dockerfile` |
| `/build-tools.bin` | ไฟล์ 20 MB | "เครื่องมือ" ที่อยู่แค่ใน builder | `labs/17-multistage/Dockerfile:7` | ไม่มี | ไม่มีใน image | ไม่มี |
| `COPY --from=builder` | คำสั่ง | หยิบ `/out/message.txt` มา stage สุดท้าย | `labs/17-multistage/Dockerfile:17` | BuildKit | `/app/message.txt` | ไม่มี |
| `Config.User` | string | `app` (lab) / `root` (Hermes `:415`) | `USER` | engine ตอน run, exec | ไม่มี | ไม่มี |
| `Config.WorkingDir` | path | `/app` / `/opt/hermes` (`:181`) | `WORKDIR` | engine | ตามค่า | ไม่มี |
| `Config.Env` | list | `APP_HOME=/data` / 13 ตัวของ Hermes | `ENV` | engine → container | ไม่มี | ไม่มี |
| `Config.Volumes` | map | `{"/data":{}}` / `{"/opt/data":{}}` (`:557`) | `VOLUME` | engine (สร้าง anonymous volume) | `/data`, `/opt/data` | `hermes-data` เมื่อ bind mount (บท 20) |
| `Config.Entrypoint` / `Cmd` | list | `["cat"]` + `["/app/message.txt"]` / dispatch + `null` | `ENTRYPOINT`, `CMD` | engine ตอน run | ไม่มี | ไม่มี |
| history `SIZE` | ขนาด | ไฟล์ที่ layer นั้นเพิ่ม | BuildKit | `docker history` | ไม่มี | ไม่มี (อยู่ใน vhdx บน C:) |
| `/opt/hermes/install-stamp.json` | JSON | `commit`, `builtAt`, `baseVersion` ของ image | CI เขียนไฟล์ก่อน build (`.github/workflows/docker.yml:209`) · build เองได้ค่า fallback commit เป็นศูนย์ (`Dockerfile:440-455`) | ผู้เรียน, `hermes --version` | `/opt/hermes/install-stamp.json` | ไม่มี |
| `RepoDigests` | list | sha256 ของ image ที่ดาวน์โหลด | registry | `docker image inspect` | ไม่มี | ไม่มี |

## 4. อ้างอิงโค้ด

repo นี้:
- `labs/17-multistage/Dockerfile:5` `FROM alpine:3.24.4 AS builder` · `:7` ไฟล์ 20 MB · `:8` `/out/message.txt` · `:11` `FROM alpine:3.24.4 AS final` · `:12` `LABEL` · `:14` `adduser -u 10000` · `:15` `WORKDIR` · `:17` `COPY --from=builder` · `:18` `ENV` · `:19` `USER` · `:20` `VOLUME` · `:22-23` `ENTRYPOINT` / `CMD`
- `labs/17-multistage/compose.yaml:8` `name: lesson17` · `:12` `build: .`

upstream (a6d60eda) Hermes รันใน Docker (ความหมาย ก):
- `Dockerfile:1-4` เหตุผลของ `sqlite_build` · `:8` / `:47` / `:237` / `:313` / `:319` / `:349` / `:363` `FROM` ทั้ง 7 stage · `:79` apt · `:107` `COPY --from=sqlite_build` · `:133` build 15-45 นาที · `:141` s6-overlay · `:178` `useradd -u 10000 -m -d /opt/data hermes` · `:181` `WORKDIR` · `:215` `pm.ensure` · `:232` / `:556` `HERMES_PYTHON` · `:296` / `:303` copy lock แล้วสร้าง venv · `:342`, `:365`, `:386-388` `COPY --from` · `:381-383` `npm ci` · `:406` `COPY --link --chmod=a+rX,go-w . .` · `:415` `USER root` · `:503` `HERMES_HOME` · `:541` `PATH` · `:557` `VOLUME` · `:591-592` `ENTRYPOINT` / `CMD`
- `.dockerignore` (152 บรรทัด) กัน `.git`, `node_modules`, `.venv` ไม่ให้ติดไปกับ `COPY . .`
- docs `website/docs/user-guide/docker.md:885` build เอง

## 5. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้นยืนยันบน Windows แล้ว · CMD ธรรมดา (Win+R → `cmd`) · เปิด Docker Desktop ให้ Engine running ก่อน · ขั้นที่ 4-11 อยู่ที่ `D:\hermes-learn\hermes-anatomy\labs\17-multistage` ขั้นที่ 13-23 อยู่ที่ `D:\hermes-learn\hermes-anatomy` · ถ้าขั้นที่ 18 ไม่เห็น image ของ Hermes ให้ข้ามขั้นที่ 19-23 (**ไม่ต้อง pull**)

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

1. **ทำไปเพื่ออะไร:** ได้โฟลเดอร์ `labs\17-multistage` ที่ยังอยู่ใน PR #42
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 42
   ```
4. **อธิบาย:** ดึง branch ของ PR #42 แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 17 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) gh สร้าง branch ในเครื่องชื่อเดียวกับ branch ของ PR แล้วสลับไปให้
   ```text
   Switched to a new branch 'claude/lesson-17-1796372428'
   ```
6. **ถ้า error:** `fatal: Not possible to fast-forward` = branch เก่าของบท 16 ค้างอยู่ ใช้ `gh pr checkout 42 --force` · undo: `git switch main`

#### ขั้นที่ 3: เข้าโฟลเดอร์ทดลอง

1. **ทำไปเพื่ออะไร:** compose ใช้ `compose.yaml` ของโฟลเดอร์ปัจจุบัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   cd labs\17-multistage
   ```
4. **อธิบาย:** path สัมพัทธ์ต่อจากโฟลเดอร์ปัจจุบัน · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy\labs\17-multistage>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ทำขั้นที่ 2

#### ขั้นที่ 4: อ่าน Dockerfile ย่อ

1. **ทำไปเพื่ออะไร:** เห็นโครง 2 stage ก่อนไปอ่านของจริง 592 บรรทัด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\17-multistage`
3. **คำสั่ง:**
   ```cmd
   type Dockerfile
   ```
4. **อธิบาย:** `type` = แสดงเนื้อไฟล์ · จุดที่ต้องดู: `FROM ... AS builder` / `FROM ... AS final` (2 stage), `COPY --from=builder`, `USER`, `WORKDIR`, `ENV`, `VOLUME`, `ENTRYPOINT`, `CMD` · เปิด `code Dockerfile` จะอ่านภาษาไทยในคอมเมนต์ชัดกว่า · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เนื้อไฟล์ ขึ้นต้นด้วย `# labs/17-multistage/Dockerfile`
6. **ถ้า error:** `The system cannot find the file specified.` = อยู่ผิดโฟลเดอร์ ดูขั้นที่ 3

#### ขั้นที่ 5: build image แบบหลาย stage 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า build ทำทั้ง 2 stage แต่ได้ image เดียว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\17-multistage`
3. **คำสั่ง:**
   ```cmd
   docker compose build
   ```
4. **อธิบาย:** `compose build` = build ตาม `build: .` ใน `compose.yaml` ได้ image ชื่อ `lesson17-app` (project + service) · ชื่อในวงเล็บ `[builder 2/3]` = stage ไหน ขั้นที่เท่าไร · stage ที่ไม่ขึ้นกันรันพร้อมกันได้ · ใช้ `alpine:3.24.4` ที่มีแล้ว · เปลี่ยนอะไร: มี image ใหม่ ~13 MB และ build cache
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัดบางบรรทัด) บน Windows หน้าจอจะเป็นแถบความคืบหน้าแทน
   ```text
   #6 [builder 2/3] RUN dd if=/dev/zero of=/build-tools.bin bs=1M count=20
   #7 [final 2/4] RUN adduser -D -u 10000 -h /data app
   #8 [final 3/4] WORKDIR /app
   #9 [builder 3/3] RUN mkdir /out && echo "hello from stage builder" > /out/message.txt
   #10 [final 4/4] COPY --from=builder /out/message.txt /app/message.txt
    Image lesson17-app Built
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `alpine:3.24.4: not found` = พิมพ์ผิดหรือไม่มีเน็ต ลอง `docker pull alpine:3.24.4` (บท 10) · `open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.` = Docker Desktop ยังไม่เปิด (CMD คุยกับ Docker Engine ผ่านท่อชื่อนี้ ไม่มีท่อ = ไม่มี Engine) เปิด Docker Desktop จากเมนู Start รอจนขึ้น **Engine running** แล้วเช็ก `docker version` ต้องเห็นทั้ง `Client:` และ `Server: Docker Desktop ...` (มีแค่ Client = ยังไม่พร้อม) แล้วรันขั้นนี้ใหม่ (พบจริงบนเครื่องผู้เรียน) · undo: `docker compose down --rmi local` (ขั้นที่ 11)

#### ขั้นที่ 6: ขนาด image ที่ได้ 📋

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่าไฟล์ 20 MB ของ stage builder ไม่ติดมาใน image
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\17-multistage`
3. **คำสั่ง:**
   ```cmd
   docker images lesson17-app
   ```
4. **อธิบาย:** `docker images <ชื่อ>` = เฉพาะ image ชื่อนี้ · alpine อย่างเดียว 13MB · ถ้า 20 MB ของ builder ติดมาจะได้ ~34MB · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ID ของคุณจะต่าง)
   ```text
   IMAGE                 ID             DISK USAGE   CONTENT SIZE   EXTRA
   lesson17-app:latest   edc893f36d95         13MB         3.86MB
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีแถว = ขั้นที่ 5 ไม่สำเร็จ

#### ขั้นที่ 7: รัน ENTRYPOINT + CMD เริ่มต้น 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า image รัน `cat /app/message.txt` เองเมื่อไม่ใส่คำสั่ง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\17-multistage`
3. **คำสั่ง:**
   ```cmd
   docker compose run --rm app
   ```
4. **อธิบาย:** `run --rm app` = สร้าง container ใหม่จาก service `app` รันจบแล้วลบ (บท 15) · ENTRYPOINT `["cat"]` + CMD `["/app/message.txt"]` = `cat /app/message.txt` · ไฟล์นี้ถูก copy มาจาก stage builder · `--rm` ลบ anonymous volume ของ `VOLUME [ "/data" ]` ให้ด้วย · เปลี่ยนอะไร: มี network `lesson17_default` (ลบในขั้นที่ 11)
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (ตัดบางบรรทัด เช่น Network ... Created)
   ```text
    Container lesson17-app-run-1d319a6c563a Created
   hello from stage builder
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `no such service: app` = อยู่ผิดโฟลเดอร์

#### ขั้นที่ 8: ทับ CMD ตอนรัน 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าสิ่งที่พิมพ์ต่อท้ายชื่อ service ไปแทน CMD ส่วน ENTRYPOINT ยังอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\17-multistage`
3. **คำสั่ง:**
   ```cmd
   docker compose run --rm app /etc/alpine-release
   ```
4. **อธิบาย:** `/etc/alpine-release` แทน CMD → รัน `cat /etc/alpine-release` · Hermes ก็แบบนี้: `docker run <image> gateway run` = ส่ง `gateway run` ให้ `entrypoint-dispatch.sh` (`Dockerfile:591-592`) · เปลี่ยน ENTRYPOINT ต้องใช้ `--entrypoint` (ขั้นที่ 22) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
   3.24.4
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `cat: can't open ...` = พิมพ์ path ผิด

#### ขั้นที่ 9: ดู layer ของ image 📋

1. **ทำไปเพื่ออะไร:** จับคู่แต่ละแถวของ history กับบรรทัดใน Dockerfile
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\17-multistage`
3. **คำสั่ง:**
   ```cmd
   docker history lesson17-app
   ```
4. **อธิบาย:** `history` = รายการ layer จากบนสุด (ล่าสุด) ลงล่าง (base) · `CREATED BY` = คำสั่งใน Dockerfile · `SIZE` 0B = แค่ตั้งค่า (ENV, USER, VOLUME, ENTRYPOINT, CMD) ไม่มีไฟล์ · `<missing>` = layer ไม่มี image ID แยกของตัวเอง (ปกติของ BuildKit ไม่ใช่ error) · **ไม่มีแถวของ stage builder เลย** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
   IMAGE          CREATED        CREATED BY                                      SIZE      COMMENT
   edc893f36d95   1 second ago   CMD ["/app/message.txt"]                        0B        buildkit.dockerfile.v0
   <missing>      1 second ago   ENTRYPOINT ["cat"]                              0B        buildkit.dockerfile.v0
   <missing>      1 second ago   VOLUME [/data]                                  0B        buildkit.dockerfile.v0
   <missing>      1 second ago   USER app                                        0B        buildkit.dockerfile.v0
   <missing>      1 second ago   ENV APP_HOME=/data                              0B        buildkit.dockerfile.v0
   <missing>      1 second ago   COPY /out/message.txt /app/message.txt # bui…   12.3kB    buildkit.dockerfile.v0
   <missing>      1 second ago   WORKDIR /app                                    8.19kB    buildkit.dockerfile.v0
   <missing>      1 second ago   RUN /bin/sh -c adduser -D -u 10000 -h /data …   36.9kB    buildkit.dockerfile.v0
   <missing>      1 second ago   LABEL lesson=17                                 0B        buildkit.dockerfile.v0
   <missing>      4 weeks ago    CMD ["/bin/sh"]                                 0B        buildkit.dockerfile.v0
   <missing>      4 weeks ago    ADD alpine-minirootfs-3.24.4-x86_64.tar.gz /…   9.09MB    buildkit.dockerfile.v0
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `No such image` = ขั้นที่ 5 ไม่สำเร็จ

#### ขั้นที่ 10: ค่าที่ Dockerfile ฝังไว้ใน image 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า USER, WORKDIR, ENTRYPOINT, CMD, VOLUME กลายเป็น `Config` ของ image
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\17-multistage`
3. **คำสั่ง:**
   ```cmd
   docker image inspect lesson17-app --format "user={{.Config.User}} wd={{.Config.WorkingDir}} ep={{json .Config.Entrypoint}} cmd={{json .Config.Cmd}} vol={{json .Config.Volumes}}"
   ```
4. **อธิบาย:** `--format` = Go template เลือกช่อง (บท 15) · `{{json ...}}` = พิมพ์เป็น JSON · ใน CMD ครอบทั้งก้อนด้วย `"` เดียว ข้างในใช้ `"` ไม่ได้ จึงไม่มีเครื่องหมายคำพูดข้างใน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
   user=app wd=/app ep=["cat"] cmd=["/app/message.txt"] vol={"/data":{}}
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `Template parsing error` = วงเล็บปีกกาไม่ครบ ก๊อปใหม่ทั้งบรรทัด

#### ขั้นที่ 11: ลบของบทนี้

1. **ทำไปเพื่ออะไร:** ลบ image และ network ของ `lesson17` (ไม่แตะ alpine)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\17-multistage`
3. **คำสั่ง:**
   ```cmd
   docker compose down --rmi local
   ```
4. **อธิบาย:** `--rmi local` = ลบ image ที่ compose build และไม่มี `image:` ตั้งชื่อเอง (= `lesson17-app`) (บท 16) · ไม่มี volume ค้างเพราะ `run --rm` ลบให้แล้ว · เปลี่ยนอะไร: image และ network หาย build cache ยังอยู่
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
    Image lesson17-app:latest Removed
    Network lesson17_default Removed
   ```
6. **ถ้า error:** อยากเช็กก่อน: ใส่ `--dry-run` ต่อท้าย (บท 16) · undo: build ใหม่ด้วยขั้นที่ 5

#### ขั้นที่ 12: กลับไปที่ root ของ repo

1. **ทำไปเพื่ออะไร:** ใช้ path ของ upstream
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\17-multistage`
3. **คำสั่ง:**
   ```cmd
   cd ..\..
   ```
4. **อธิบาย:** `..` = ขึ้นไปหนึ่งชั้น สองครั้ง · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy>`
6. **ถ้า error:** ไม่มี error ที่คาด

#### ขั้นที่ 13: หา stage ทั้งหมดของ Hermes 📋

1. **ทำไปเพื่ออะไร:** เห็น 7 stage และ stage ไหนต่อจาก stage ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /b "FROM" upstream\hermes-agent\Dockerfile
   ```
4. **อธิบาย:** `findstr` = หาข้อความ · `/n` = เลขบรรทัด · `/b` = ต้องอยู่ต้นบรรทัด (กันคำว่า FROM ในคอมเมนต์) · `FROM <ของเดิม> AS <ชื่อ>` = เริ่ม stage ใหม่ · stage สุดท้าย (`runtime`) คือ image ที่ได้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (digest ยาวตัดเป็น `4c25…`)
   ```text
   8:FROM debian:trixie-20261020@sha256:4c25… AS sqlite_build
   47:FROM debian:trixie-20261020@sha256:4c25… AS runtime_base
   237:FROM runtime_base AS python_deps
   313:FROM python_deps AS icons
   319:FROM runtime_base AS frontend_build
   349:FROM runtime_base AS webapp_build
   363:FROM python_deps AS runtime
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `FINDSTR: Cannot open ...` = submodule ยังไม่มา `git submodule update --init` (บท 08)

#### ขั้นที่ 14: หาของที่หยิบข้าม stage

1. **ทำไปเพื่ออะไร:** เห็นว่า stage สร้างของ ส่งอะไรให้ stage สุดท้ายบ้าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /b /c:"COPY --from" upstream\hermes-agent\Dockerfile
   ```
4. **อธิบาย:** `/c:"..."` = หาทั้งวลี (มีช่องว่าง) · `COPY --from=<stage> <ต้นทาง> <ปลายทาง>` = copy ไฟล์จาก stage อื่น · stage ต้นทางไม่ติดไปใน image (เหมือนขั้นที่ 6) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
   107:COPY --from=sqlite_build /opt/sqlite-fixed/lib/libsqlite3.so.3.53.4 /usr/local/lib/
   342:COPY --from=icons /tmp/hermes-icons /tmp/hermes-icons
   365:COPY --from=frontend_build /opt/products/typescript /opt/hermes/node_modules/typescript
   386:COPY --from=frontend_build /opt/products/tui /opt/hermes/ui-tui
   387:COPY --from=frontend_build /opt/products/web /opt/hermes/hermes_cli/web_dist
   388:COPY --from=webapp_build /opt/hermes/apps/desktop/dist-webapp /opt/hermes/apps/desktop/dist-webapp
   ```
6. **ถ้า error:** ไม่มีผล = พิมพ์ `/c:` ผิด (ต้องติดกับ `"`)

#### ขั้นที่ 15: หาคำสั่งที่ตั้งค่าตอนรัน 📋

1. **ทำไปเพื่ออะไร:** หา USER, WORKDIR, VOLUME, ENTRYPOINT, CMD ของ Hermes
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /b "USER WORKDIR VOLUME ENTRYPOINT CMD" upstream\hermes-agent\Dockerfile
   ```
4. **อธิบาย:** ไม่มี `/c:` → ช่องว่างแปลว่า "หรือ" (หาคำไหนก็ได้ใน 5 คำ) · ตรงข้ามกับขั้นที่ 14 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
   181:WORKDIR /opt/hermes
   415:USER root
   557:VOLUME [ "/opt/data" ]
   591:ENTRYPOINT [ "/opt/hermes/docker/entrypoint-dispatch.sh" ]
   592:CMD [ ]
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ได้บรรทัดเกิน = ลืม `/b`

#### ขั้นที่ 16: หา ENV ทั้งหมด

1. **ทำไปเพื่ออะไร:** เห็นตัวแปรที่ image ตั้งไว้ และตัวที่ตั้งซ้ำ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /b "ENV" upstream\hermes-agent\Dockerfile
   ```
4. **อธิบาย:** `ENV` ตั้งตัวแปรให้ทุกขั้นหลังจากนั้นและให้ container · `HERMES_PYTHON` ตั้ง 2 ครั้ง (`:232` และ `:556`) ค่าหลังชนะ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (13 บรรทัด)
   ```text
   52:ENV PYTHONUNBUFFERED=1
   ...
   232:ENV HERMES_PYTHON=/usr/local/bin/python3
   ...
   503:ENV HERMES_HOME=/opt/data
   504:ENV HERMES_WRITE_SAFE_ROOT=/opt/data
   514:ENV XDG_RUNTIME_DIR=/tmp/hermes-runtime
   541:ENV PATH="/opt/hermes/bin:/opt/hermes/.venv/bin:/opt/data/.local/bin:${PATH}"
   556:ENV HERMES_PYTHON=/opt/hermes/.venv/bin/python
   ```
6. **ถ้า error:** ไม่มีผล = อยู่ผิดโฟลเดอร์ ดูขั้นที่ 12

#### ขั้นที่ 17: เปิด Dockerfile ของ Hermes ใน VS Code

1. **ทำไปเพื่ออะไร:** อ่านคอมเมนต์รอบบรรทัดสำคัญ (เหตุผลที่ผู้เขียนทำแบบนั้น)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   code upstream\hermes-agent\Dockerfile
   ```
4. **อธิบาย:** `code <ไฟล์>` = เปิดใน VS Code (บท 03) · กด Ctrl+G แล้วพิมพ์เลขบรรทัดเพื่อกระโดด: `8`, `47`, `178`, `237`, `363`, `406`, `415`, `557`, `591` (ดูตารางหัวข้อ 2) · **อย่าแก้ไฟล์ใน upstream** ถ้าเผลอแก้ ปิดโดยไม่ save · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** VS Code เปิดไฟล์ `Dockerfile` 592 บรรทัด
6. **ถ้า error:** `'code' is not recognized` = เปิดหน้าต่าง CMD ใหม่ หรือย้อนบท 03 · เผลอแก้: `git -C upstream\hermes-agent checkout -- Dockerfile`

#### ขั้นที่ 18: ดู image ของ Hermes ที่มีในเครื่อง (ดูอย่างเดียว) 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าเครื่องคุณมี image ของ Hermes ชื่ออะไร ใหญ่เท่าไร (ไม่ดาวน์โหลดเพิ่ม)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   docker images nousresearch/hermes-agent
   ```
4. **อธิบาย:** แสดงเฉพาะ repository `nousresearch/hermes-agent` · ขั้นที่ 19-23 ใช้ image ที่มีอยู่แล้วเท่านั้น · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (v0.23.6 · อาจมีแถว `nousresearch/hermes-agent@sha256:0baca7f8…` เพิ่มอีกแถว = image เดียวกัน ID เดียวกัน)
   ```text
   IMAGE                              ID             DISK USAGE   CONTENT SIZE   EXTRA
   nousresearch/hermes-agent:latest   0baca7f8fc79       4.67GB         1.16GB
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีแถว = เครื่องไม่มี image นี้ **ข้ามขั้นที่ 19-23** (ไม่ต้อง pull ใช้ผลจาก cloud แทน)

#### ขั้นที่ 19: image ในเครื่องเป็นเวอร์ชันที่ปักหมุดไหม 📋

1. **ทำไปเพื่ออะไร:** เทียบ digest กับ `v0.23.6` ที่ README ปักไว้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   docker image inspect nousresearch/hermes-agent:latest --format "{{json .RepoDigests}}"
   ```
4. **อธิบาย:** `RepoDigests` = ลายนิ้วมือ sha256 ของ image ตอนดาวน์โหลด · ถ้าขึ้นต้น `sha256:0baca7f8fc79` = ตรงกับที่ปักหมุด (README) · ถ้าต่าง = `latest` ของคุณเป็นคนละรุ่น ขนาด layer ในขั้นที่ 20 อาจต่าง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
   ["nousresearch/hermes-agent@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b"]
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `No such image` = ไม่มี tag `latest` ใช้ชื่อที่เห็นในขั้นที่ 18 แทน

#### ขั้นที่ 20: layer ใหญ่ ๆ ของ Hermes 📋

1. **ทำไปเพื่ออะไร:** จับคู่ layer ที่กินที่ที่สุดกับบรรทัดใน Dockerfile
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   docker history nousresearch/hermes-agent:latest | findstr "MB GB"
   ```
4. **อธิบาย:** `|` = ส่ง output ต่อ (บท 16) · `findstr "MB GB"` = เก็บบรรทัดที่มี MB หรือ GB (ช่องว่าง = หรือ) · `RUN |7 ...` = RUN ที่มี build arg 7 ตัวในขอบเขต · ข้อความถูกตัดด้วย `…` ใช้ตารางหัวข้อ 2 จับคู่ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (v0.23.6 ครบ 16 แถว ตัดคอลัมน์ IMAGE/COMMENT)
   ```text
   2 days ago    RUN |7 HERMES_BOT_DESKTOP=0 TARGETARCH=amd64…   4.37MB
   2 days ago    COPY --chmod=a+rX,go-w . . # buildkit           204MB
   2 days ago    COPY /opt/hermes/apps/desktop/dist-webapp /o…   47.4MB
   2 days ago    COPY /opt/products/web /opt/hermes/hermes_cl…   2.88MB
   2 days ago    COPY /opt/products/tui /opt/hermes/ui-tui # …   4.3MB
   2 days ago    RUN |7 HERMES_BOT_DESKTOP=0 TARGETARCH=amd64…   121MB
   2 days ago    COPY /opt/products/typescript /opt/hermes/no…   24.8MB
   2 days ago    RUN |7 HERMES_BOT_DESKTOP=0 TARGETARCH=amd64…   629MB
   2 days ago    COPY pyproject.toml setup.py uv.lock ./ # bu…   1.29MB
   2 days ago    RUN |7 HERMES_BOT_DESKTOP=0 TARGETARCH=amd64…   3.07MB
   2 days ago    RUN |7 HERMES_BOT_DESKTOP=0 TARGETARCH=amd64…   1.47GB
   2 days ago    COPY pm/ pm/ # buildkit                         1.15MB
   5 weeks ago   RUN |7 HERMES_BOT_DESKTOP=0 TARGETARCH=amd64…   6.83MB
   5 weeks ago   COPY /opt/sqlite-fixed/lib/libsqlite3.so.3.5…   1.74MB
   5 weeks ago   RUN /bin/sh -c apt-get -o Acquire::Retries=3…   865MB
   6 weeks ago   # debian.sh --arch 'amd64' out/ 'trixie' '@1…   134MB
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีผล = ไม่มี image ดูขั้นที่ 18

#### ขั้นที่ 21: ค่าตอนรันของ image Hermes 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า Dockerfile บรรทัด 181, 415, 557, 591-592 กลายเป็น Config
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   docker image inspect nousresearch/hermes-agent:latest --format "user={{.Config.User}} wd={{.Config.WorkingDir}} ep={{json .Config.Entrypoint}} cmd={{json .Config.Cmd}} vol={{json .Config.Volumes}}"
   ```
4. **อธิบาย:** แบบเดียวกับขั้นที่ 10 · `cmd=null` = `CMD [ ]` (ว่าง) เพราะ `entrypoint-dispatch.sh` เลือกเองว่าจะรันอะไร (บท 15, 18) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
   user=root wd=/opt/hermes ep=["/opt/hermes/docker/entrypoint-dispatch.sh"] cmd=null vol={"/opt/data":{}}
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `Template parsing error` = ก๊อปใหม่ทั้งบรรทัด

#### ขั้นที่ 22: อ่านใบรับรองการ build ใน image 📋

1. **ทำไปเพื่ออะไร:** รู้ว่า image สร้างจาก commit ไหน เวอร์ชันอะไร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   docker run --rm --pull never --entrypoint cat nousresearch/hermes-agent:latest /opt/hermes/install-stamp.json
   ```
4. **อธิบาย:** `--rm` = ลบ container (และ anonymous volume ของ `/opt/data`) เมื่อจบ · `--pull never` = **ห้ามดาวน์โหลด** ถ้าไม่มี image ให้ error แทน (กันดิสก์ C: โดนกิน 4.67 GB) · `--entrypoint cat` = ข้าม `entrypoint-dispatch.sh` ไม่บูต s6 ไม่แตะข้อมูลใด · container ได้ชื่อสุ่ม ไม่ชนกับ container `hermes` เดิม · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud (v0.23.6)
   ```text
   {"schemaVersion": 2, "commit": "a6d60eda2aa6d0bf59189a79647ca8e35600a141", ..., "builtAt": "2026-12-02T04:26:29.064616+00:00", ..., "baseVersion": "0.23.6", "displayVersion": "0.23.6", ...}
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `No such image` = ไม่มี image ในเครื่อง ไม่ได้ดาวน์โหลด (ถูกต้อง) ข้ามได้ · ไม่มี `install-stamp.json` = image รุ่นเก่ากว่ามาก แปะ error กลับมา

#### ขั้นที่ 23: ผู้ใช้ hermes มาจากบรรทัดไหน 📋

1. **ทำไปเพื่ออะไร:** เห็นผลของ `Dockerfile:178` `useradd -u 10000`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   docker run --rm --pull never --entrypoint id nousresearch/hermes-agent:latest hermes
   ```
4. **อธิบาย:** `id hermes` = ถามข้อมูลผู้ใช้ชื่อ `hermes` · ได้ UID 10000 จาก `RUN useradd -u 10000 -m -d /opt/data hermes` (home = `/opt/data`) · ตอนรันจริง s6 ลดสิทธิ์จาก root มาเป็นผู้ใช้นี้ (บท 15) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud
   ```text
   uid=10000(hermes) gid=10000(hermes) groups=10000(hermes)
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `No such image` = ข้ามได้

## 6. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-16 · รายละเอียด 6 ส่วนครบในหน้าเว็บหัวข้อ 7 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน Claude อัปเดต PR เดิม แล้วค่อย merge** · PR นี้มีการเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 16 ออกด้วย

1. **ดูเว็บบท 17 ก่อน merge:** `docker compose up -d` แล้วเปิด `http://127.0.0.1:8080/lessons/17-read-dockerfile.html` · บนเครื่อง: มี container `hermes-anatomy-web-1` · GitHub: ไม่เปลี่ยน
2. **ดึงการแก้ล่าสุดของ PR:** `git pull` (บน branch ของ PR)
3. **เช็ก build ของ PR:** `gh pr checks 42` ต้องเห็น `build` `pass`
4. **merge:** `gh pr merge 42 --merge` · GitHub: `main` ได้บท 17 · undo: ปุ่ม Revert ในหน้า PR
5. **กลับ main:** `git switch main`
6. **ดึงของล่าสุด:** `git pull`
7. **submodule:** `git submodule update --init` (หมุดไม่เปลี่ยน ไม่มี output)
8. **เช็ก:** `git log --oneline -5` บนสุดเป็น `Merge pull request #42 ...` และ `git status` = clean
9. **ติด tag:** `gh release create lesson-17 --target main --title "Lesson 17" --generate-notes` · undo: `gh release delete lesson-17 --cleanup-tag`
10. **สร้าง /v/17/ (หลังติด tag):** `gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main`
11. **ปิดเว็บ:** `docker compose down`

## 7. Checklist

- [ ] build lab 2 stage แล้วเห็น `[builder ...]` กับ `[final ...]` 📋 และ image ได้ 13MB ไม่มีไฟล์ 20 MB 📋
- [ ] รัน ENTRYPOINT + CMD 📋 และทับ CMD 📋
- [ ] อ่าน `docker history` ของ lab 📋 และ `Config` 📋
- [ ] `down --rmi local` ไม่เหลือของ `lesson17`
- [ ] เจอ `FROM` 7 บรรทัด 📋 และ `USER/WORKDIR/VOLUME/ENTRYPOINT/CMD` 📋 ของ Hermes
- [ ] เทียบ digest ของ image ในเครื่อง 📋 · จับคู่ layer ใหญ่กับบรรทัด 📋 · `Config` 📋 · `install-stamp.json` 📋 · `id hermes` 📋
- [ ] ตอบ quiz ครบ
- [ ] แปะผล 📋 ทั้งหมดในข้อความเดียว → Claude อัปเดต PR → merge PR #42, ติด tag `lesson-17`, รัน `gh workflow run pages.yml`

## 8. Quiz

1. ทำไม image ของ lab ได้ 13MB ทั้งที่ stage builder สร้างไฟล์ 20 MB → **stage สุดท้ายเริ่มจาก `FROM alpine` ใหม่ และหยิบแค่ `message.txt` ด้วย `COPY --from=builder`** stage อื่นไม่ติดไปใน image
2. `docker compose run --rm app /etc/alpine-release` เปลี่ยนอะไร → **เปลี่ยน CMD เป็น `/etc/alpine-release` ส่วน ENTRYPOINT `cat` อยู่เหมือนเดิม** (เปลี่ยน ENTRYPOINT ต้องใช้ `--entrypoint`)
3. stage ไหนของ Hermes คือ image ที่เรา pull มา → **`runtime` (`Dockerfile:363` `FROM python_deps AS runtime`)** ซึ่งต่อจาก `python_deps` ← `runtime_base`
4. layer ไหนใหญ่ที่สุดใน image Hermes v0.23.6 → **`RUN` ที่ `Dockerfile:215` (`pm.ensure` ติดตั้ง uv, chromium, npm, ffmpeg, ripgrep) 1.47GB**
5. ทำไม Hermes copy `pyproject.toml setup.py uv.lock` (`:296`) ก่อน copy โค้ดทั้งหมด (`:406`) → **ให้ layer ติดตั้ง Python package (`:303`) ใช้ cache ได้ตราบที่ไฟล์ lock ไม่เปลี่ยน** แก้โค้ดแล้ว build ใหม่ไม่ต้องติดตั้ง package ใหม่

## 9. คำถามค้าง

- ผู้เรียนรันผ่านทุกขั้นแล้ว ยังไม่ได้แปะค่าละเอียดของ: digest ของ `nousresearch/hermes-agent:latest` ในเครื่อง (ตรงกับ v0.23.6 ไหม), หน้าจอ build ของ Docker Desktop, `install-stamp.json`
- บท 18: อ่าน `docker/entrypoint-dispatch.sh`, s6-overlay, `stage2-hook.sh` และไฟล์ compose ของ upstream ต่อจาก `ENTRYPOINT` ในบทนี้

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 10. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| Dockerfile | ไฟล์สูตรสร้าง image ทีละบรรทัด เช่น `FROM`, `RUN`, `COPY`, `ENV` อ่านจากบนลงล่าง แต่ละบรรทัดอาจได้ layer ใหม่ | เหมือนสูตรเค้กที่เขียนขั้นตอนเรียงข้อ ทำตามครบได้เค้ก (image) ก้อนเดิมทุกครั้ง |
| build | การทำตาม Dockerfile จนได้ image (`docker build`) บทเรียนนี้ไม่ build Hermes เอง ใช้ image ทางการที่ build จาก commit ที่ปักหมุด | เหมือนการอบเค้กตามสูตร ส่วนเราซื้อเค้กจากร้านที่ใช้สูตรเดียวกันมาเลย |
| base image (`FROM`) | image ตั้งต้นที่ stage หนึ่งเริ่มจาก ทุกอย่างใน Dockerfile ต่อยอดจากมัน | เหมือนแป้งเค้กสำเร็จรูปที่ใช้เป็นฐาน แล้วค่อยเติมหน้าเอง |
| multi-stage build / stage | Dockerfile ที่มีหลาย `FROM` stage แรก ๆ ใช้เครื่องมือหนักสร้างของ แล้ว stage สุดท้ายหยิบเฉพาะผลลัพธ์ (`COPY --from=`) image จริงจึงเล็กและไม่มีเครื่องมือเกินจำเป็น | เหมือนทำเฟอร์นิเจอร์ในโรงงาน แล้วส่งแค่ตู้สำเร็จมาบ้าน ไม่ได้ขนเลื่อยกับกาวมาด้วย |
| `ENTRYPOINT` กับ `CMD` | `ENTRYPOINT` = โปรแกรมที่รันเสมอเมื่อ container เริ่ม `CMD` = argument เริ่มต้นที่ส่งให้มัน คำที่พิมพ์ต่อท้ายตอน run หรือ `command:` ใน compose ทับ `CMD` | ENTRYPOINT เหมือนพนักงานประจำเคาน์เตอร์ CMD เหมือนคำสั่งมาตรฐานถ้าลูกค้าไม่ได้สั่งอะไรเพิ่ม |
| `ARG` กับ `ENV` | `ARG` คือตัวแปรที่ใช้ได้เฉพาะตอน build ส่วน `ENV` ใช้ได้ทั้งตอน build และติดไปใน container (`Config.Env`) | ARG เหมือนโน้ตในครัวระหว่างทำอาหาร ENV เหมือนป้ายที่ติดไปกับจานถึงโต๊ะลูกค้า |
| build context | โฟลเดอร์ที่ส่งให้ Docker ตอน build `COPY` หยิบไฟล์ได้เฉพาะจากในนี้ | เหมือนวัตถุดิบที่วางบนเคาน์เตอร์ครัว พ่อครัวหยิบได้แค่ของบนเคาน์เตอร์ |
| `docker history` | แสดง layer ของ image เรียงจากใหม่ไปเก่า พร้อมบรรทัด Dockerfile ที่สร้างและขนาด ใช้ดูว่า image ประกอบจากอะไร | เหมือนดูชั้นของเค้กที่ผ่าครึ่ง เห็นว่ามีกี่ชั้น แต่ละชั้นหนาเท่าไหร่ |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [layer](10-image-container.md) (บท 10) · [build cache](16-disk-cleanup.md) (บท 16)
<!-- glossary:end -->
