# บท 30: แผนที่โค้ดทั้ง repo

- Phase 3: Agent core · anatomy: `cli`, `agent-loop`, `gateway`, `tools`, `sessions`, `plugins` · shell: [CMD], [Container] (ผ่าน `docker compose exec`)
- issue #65 · PR #67 · หน้าเว็บ `site/lessons/30-code-map.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลใน [Container] เป็นผลจริงจาก cloud (Docker Engine 29.9.3, Compose v5.7.1, 2026-12-14) กับ image v0.23.6 · ผลของ `dir`/`findstr`/`find` เป็นรูปแบบที่ควรเห็นจากไฟล์เดียวกัน · **ไม่เรียก Claude**
> **ไฟล์ที่สร้างเอง:** `D:\hermes-learn\hermes-docker\lab30\codemap.py`
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## 1. เป้าหมาย

- เห็น repo ของ Hermes เป็น 8 ชั้น และรู้ว่าแต่ละชั้นจะเรียนบทไหน
- หา path:line ของโค้ดเองได้ด้วย `findstr`, `git grep` และ AGENTS.md
- แยกโค้ดสองชุด (บน D: กับใน image) และพิสูจน์ว่าเป็น commit เดียวกัน
- รู้จัก entry point, facade และ .dockerignore

## 1.1 ความรู้ที่ต้องมีก่อน

บท 08 (submodule) · บท 15 (`exec`) · บท 17 (Dockerfile, build context) · บท 20 (`install-stamp.json`) · บท 23 (`python3 - < ไฟล์`) · บท 27 (ภาพรวม 1 prompt)


## 2. เข้าใจก่อนลงมือ
### 2.1 โค้ดของ Hermes มีสองชุดในเครื่องคุณ

|  | ชุดที่ 1: ต้นฉบับ | ชุดที่ 2: ใน image |
|---|---|---|
| อยู่ที่ | `D:\hermes-learn\hermes-anatomy\upstream\hermes-agent` (submodule บท 08) | `/opt/hermes` ใน container (ไม่อยู่บน D:) |
| ใช้ทำอะไร | อ่าน ค้น เปิดใน VS Code · ลิงก์ path:line ทุกอันในคอร์สชี้ชุดนี้ | Hermes **รันจริง**จากชุดนี้ |
| commit | `git submodule status` → `a6d60eda` | `install-stamp.json` → `a6d60eda` |
| ไม่มี | `.venv`, `bin/`, `node_modules` (สร้างตอน build) | `tests/`, `website/`, `nix/` (`.dockerignore:111`, `:114`, `:131`) |
| แก้ได้ไหม | ได้แต่**อย่าแก้** (ทำให้หมุดเพี้ยน) | แก้แล้วหายตอน Recreate (writable layer บท 10) |
### 2.2 แผนที่ 8 ชั้น (การแบ่งของคอร์ส อิงจาก routing table ใน AGENTS.md)
```text
คุณ (CMD) ──▶ ① ประตูเข้า ──▶ ③ gateway ──▶ ② แกน agent ──▶ Claude (provider)
          hermes_cli/     gateway/        agent/   ◀──┐
          cli.py          tui_gateway/    run_agent.py │ ④ tools และ sandbox
                                          │            └─ tools/ terminal_backends/
                                          ▼
                                   ⑤ state/config/log  ──▶ /opt/data (= hermes-data บน D:)
                                   persistence/ hermes_state.py hermes_constants.py
⑥ ต่อขยาย: plugins/ skills/ optional-skills/ cron/ (เสียบเข้า ②③④)
⑦ หน้าจอ: ui-tui/ web/ apps/ (TypeScript)       ⑧ สร้าง/ทดสอบ: docker/ scripts/ pm/ tests/
```

| ชั้น | โฟลเดอร์/ไฟล์หลัก | ทำอะไร | บท |
|---|---|---|---|
| 1 ประตูเข้า | `hermes_cli/` (`main.py`), `cli.py`, `acp_adapter/`, `batch_runner.py` | รับคำสั่ง `hermes ...` แยก subcommand แสดงผลในหน้าต่าง | 31, 64 |
| 2 แกน agent | `agent/`, `run_agent.py` (`AIAgent`), `model_tools.py`, `toolsets.py`, `providers/` | agent loop: ประกอบ prompt, เรียก model, วน tool, จบ turn | 32-36 |
| 3 gateway | `gateway/` (`GatewayRunner`), `tui_gateway/` (websocket, JSON-RPC), `bots/` | process ที่ s6 เปิดค้างไว้ รับงานจากทุกช่องทางแล้วส่งให้ agent | 60-62, 70 |
| 4 tools และ sandbox | `tools/` (`registry.py`), `terminal_backends/`, `browser/`, `approval/`, `speech/` | มือของ agent: terminal, file, web, browser และด่านอนุมัติ | 40-46 |
| 5 state/config/log | `persistence/`, `hermes_state*.py`, `hermes_constants.py`, `hermes_logging.py`, `session_*.py`, `storage_*.py` | อ่าน/เขียนทุกอย่างใน `/opt/data`: state.db, config, log | 34, 50, 51 |
| 6 ต่อขยาย | `plugins/`, `skills/`, `optional-skills/`, `plugin-catalog/`, `optional-mcps/`, `cron/` | ความสามารถที่เสียบเพิ่มโดยไม่แก้แกน (AGENTS.md: "capability lives at the edges") | 47, 52-54, 71 |
| 7 หน้าจอ | `ui-tui/`, `web/`, `apps/` | TUI, dashboard, desktop (ส่วนใหญ่เป็น TypeScript) | 63-64 |
| 8 สร้าง/ติดตั้ง/ทดสอบ | `docker/`, `Dockerfile`, `scripts/`, `pm/`, `evals/`, `tests/` | build image, s6, ตัวจัดการ package, ชุดทดสอบ | 17-18 |
**เฉลยไฟล์ที่ codemap.py ยังไม่จัดชั้น:** `process_identity.py`, `hermes_startup_watchdog.py`, `registration_lifecycle.py` → ชั้น 1/3 (ดูแล process) · `hermes_scope.py`, `hermes_dir_acl.py`, `lineage_adoption.py`, `hermes_constants_scratch*.py` → ชั้น 5 (ขอบเขต profile, สิทธิ์โฟลเดอร์, สายของ session, ที่พักไฟล์ชั่วคราว) · `setup.py` → ชั้น 8 (ยังไม่ยืนยันทุกไฟล์: เดาจากชื่อและ docstring บรรทัดแรก)
### 2.3 4 วิธีหาโค้ด

| อยากรู้ | ดูที่ | ตัวอย่างในบทนี้ |
|---|---|---|
| คำสั่งเริ่มที่ไหน | `pyproject.toml` หมวด `[project.scripts]` | `hermes = "hermes_cli.main:main"` (`:607`) |
| ห้องไหนทำอะไร | `AGENTS.md` → Routing Table แล้วไปอ่าน AGENTS.md ของห้องนั้น | `agent/AGENTS.md`, `gateway/AGENTS.md` |
| ฟังก์ชันอยู่ไหน | `git grep -n "def ชื่อ"` หรือ VS Code Ctrl+Shift+F | `run_conversation` 3 ที่ |
| ภาพรวมระบบ | `website/docs/developer-guide/architecture.md` (docs เป็นข้อมูลรอง ถ้าขัดกับโค้ดให้ถือโค้ด) | System Overview, Data Flow |
**รูปแบบที่จะเจอบ่อย:** (1) **facade** = ไฟล์หน้าบ้านที่บางมาก แล้วส่งต่อให้ไฟล์ข้างใน เช่น `run_agent.py` มี `class AIAgent` (`:216`) แต่ loop จริงอยู่ที่ `agent/conversation_loop.py` (AGENTS.md หัวข้อ Packages and Python shape) (2) **ไฟล์พี่น้อง** `gateway/run.py` + `gateway/run_*.py`: ไฟล์ใหญ่ถูกแบ่งเป็นหลายไฟล์ชื่อขึ้นต้นเดียวกัน (3) **mixin**: `class HermesCLI` (`cli.py:883`) ประกอบจาก `hermes_cli/cli_*_mixin.py` หลายไฟล์ ฟังก์ชันของมันจึงไม่อยู่ใน `cli.py` ทั้งหมด
**ข้อที่ docs ไม่ตรงกับโค้ด (บันทึกไว้ ถือโค้ด):** `architecture.md` หัวข้อ Directory Structure เขียน `tools/environments/` เป็นที่อยู่ terminal backend แต่ที่ commit นี้ backend อยู่ที่ `terminal_backends/` ระดับบนสุด (AGENTS.md บรรทัด 100 ก็พูดถึง `terminal_backends/`) และ `tools/environments/` ยังมีอยู่ (มี `base.py`, `local.py` ยังไม่ยืนยันว่าเกี่ยวกันยังไง จะดูในบท 43)


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/30-code-map.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b30`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **hermes-anatomy\upstream\hermes-agent (โค้ดบน D:) → .dockerignore** (repo ต้นฉบับ (commit a6d60eda)): โค้ดชุดแรกอยู่บน D: ใน repo บทเรียน ไว้อ่านและค้น ไม่ได้รัน · *เปรียบเทียบ:* ห้องสมุดต้นฉบับ
   - ▶ ข้อมูลเข้า:
      ```text
      git checkout ของ submodule
      ```
   - ◀ ข้อมูลออก:
      ```text
      โฟลเดอร์ upstream\hermes-agent ที่ commit a6d60eda
      ```
2. **.dockerignore → CI ของ Nous: docker build (Dockerfile)** (.dockerignore ตัดของที่ไม่ส่งเข้า build): `.dockerignore:111` tests/, `:114` website/, `:131` nix/
   - ▶ ข้อมูลเข้า:
      ```text
      ทุกไฟล์ใน repo
      ```
   - ◀ ข้อมูลออก:
      ```text
      build context ที่ไม่มี tests/, website/, nix/
      ```
3. **CI ของ Nous: docker build (Dockerfile) → /opt/hermes (โค้ดใน image)** (Dockerfile COPY . . → /opt/hermes): โค้ดชุดที่สองถูกยกเข้า image ตอน build คือชุดที่ Hermes รันจริงใน container · *เปรียบเทียบ:* โรงพิมพ์ทำฉบับพกพา
   - ▶ ข้อมูลเข้า:
      ```text
      build context + Dockerfile
      ```
   - ◀ ข้อมูลออก:
      ```text
      image nousresearch/hermes-agent:v0.23.6 ที่มี /opt/hermes
      ```
4. **hermes-docker\lab30\codemap.py → python3 ใน container (root)** (codemap.py เข้า python3 ทาง stdin): `docker compose exec -T hermes python3 - < lab30\codemap.py`
   - ▶ ข้อมูลเข้า:
      ```text
      lab30\codemap.py บน Windows
      ```
   - ◀ ข้อมูลออก:
      ```text
      โปรแกรมใน stdin ของ python3 (ไม่มีไฟล์ใน container)
      ```
5. **python3 ใน container (root) → /opt/hermes (โค้ดใน image)** (นับ .py และบรรทัดทีละชั้น): อ่านอย่างเดียว
   - ▶ ข้อมูลเข้า:
      ```text
      /opt/hermes/**.py
      ```
   - ◀ ข้อมูลออก:
      ```text
      จำนวนไฟล์/บรรทัดต่อชั้น
      ```
6. **/opt/hermes (โค้ดใน image) → CMD (cmd.exe)** (แผนที่ 8 ชั้นกลับมาที่จอ): /opt/hermes (โค้ดใน image) → CMD (cmd.exe)
   - ▶ ข้อมูลเข้า:
      ```text
      ตัวเลขต่อชั้น
      ```
   - ◀ ข้อมูลออก:
      ```text
      ตารางในหน้าต่าง CMD
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `[project.scripts]` | TOML: ชื่อ = "module:ฟังก์ชัน" | entry point ของคำสั่ง `hermes`, `hermes-agent`, `hermes-acp` | ทีม Hermes | pip/uv ตอนติดตั้ง (สร้าง launcher) | `/opt/hermes/pyproject.toml` | `upstream\hermes-agent\pyproject.toml` |
| `.dockerignore` | ข้อความ หนึ่ง pattern ต่อบรรทัด | ไฟล์ที่ไม่ส่งเข้า build | ทีม Hermes | docker build | - (ไม่อยู่ใน image) | `upstream\hermes-agent\.dockerignore` |
| `install-stamp.json` | JSON | `commit`, `baseVersion`, `dirty` ของ image | Dockerfile ตอน build | Hermes (`--version`), คุณ | `/opt/hermes/install-stamp.json` | - |
| submodule pointer | commit hash | หมุดของโค้ดต้นฉบับ | คอร์ส (บท 08) | `git submodule` | - | `hermes-anatomy\upstream\hermes-agent` |
| ผลของ `codemap.py` | ข้อความ: จำนวน .py, บรรทัด, ชั้น | ขนาดของแต่ละชั้น | คุณ | คุณ | อ่าน `/opt/hermes` | `hermes-docker\lab30\codemap.py` (ตัวสคริปต์) |
| path:line | `path/ไฟล์.py:บรรทัด` | ที่อยู่ของโค้ดที่คอร์สอ้าง | คอร์ส | คุณ (VS Code, git grep) | `/opt/hermes/<path>` | `upstream\hermes-agent\<path>` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `pyproject.toml:606-609` ([project.scripts])
- `AGENTS.md` (Project Structure, Routing Table)
- `website/docs/developer-guide/architecture.md`
- `.dockerignore:111`, `:114`, `:131`
- `Dockerfile:406`
- `hermes_cli/main.py:3206`, `cli.py:883`, `run_agent.py:216`, `agent/conversation_loop.py:1820`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียวตลอดบท · กล่อง 1-8 อยู่ที่ `D:\hermes-learn\hermes-anatomy` · กล่อง 9-17 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `lab30\codemap.py` · ไม่ต้องใช้ `chcp 65001` ยกเว้นตัวอักษรไทยในผลขั้นที่ 16 เพี้ยน (ถ้าเพี้ยนให้รัน `chcp 65001` แล้วรันขั้นที่ 16 ใหม่)

#### ขั้นที่ 1: เข้าโฟลเดอร์ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ส่วนแรกของบทอ่านโค้ดต้นฉบับที่อยู่ใน repo บทเรียนบน D:
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```
4. **อธิบาย:** `cd /d` = เปลี่ยนโฟลเดอร์และไดรฟ์ (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-anatomy>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ clone (บท 08)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy

#### ขั้นที่ 2: ยืนยันว่าโค้ดต้นฉบับอยู่ที่ commit ที่ปักหมุด 📋

1. **ทำไปเพื่ออะไร:** ทุก path:line ในคอร์สอ้างจาก commit นี้ ถ้าไม่ตรงเลขบรรทัดจะคลาด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   git submodule status
   ```
4. **อธิบาย:** `git submodule status` = แสดง commit ของทุก submodule (บท 08) · ช่องว่างหน้าเลข = ตรงหมุดพอดี (ถ้าเป็น `+` = ไม่ตรงหมุด, `-` = ยังไม่ได้ดึง) · `(v0.23.6)` = ชื่อ tag ที่ commit นี้ตรงกับ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
    a6d60eda2aa6d0bf59189a79647ca8e35600a141 upstream/hermes-agent (v0.23.6)
   ```
   - 1. 👀 สังเกต `a6d60eda`: commit ที่ปักหมุด ตรงกับ image v0.23.6
   - 2. 👀 สังเกต `upstream/hermes-agent`: โฟลเดอร์ที่จะสำรวจทั้งบท
   📋 แปะผลนี้
6. **ถ้า error:** ขึ้นต้นด้วย `-` = รัน `git submodule update --init` · ขึ้นต้นด้วย `+` = รัน `git submodule update` ให้กลับมาตรงหมุด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git.exe (Windows) → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)
   - ① **CMD (cmd.exe) → git.exe (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → git.exe (Windows)
   - ② **git.exe (Windows) → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)** (อ่านหมุดของ submodule): เทียบ commit ที่ checkout อยู่กับหมุดใน repo บทเรียน
   - ③ **hermes-anatomy\upstream\hermes-agent (โค้ดบน D:) → CMD (cmd.exe)** (ผลกลับมาที่จอ): อ่านอย่างเดียว ไม่มีอะไรเปลี่ยน

#### ขั้นที่ 3: ดูโฟลเดอร์ระดับบนสุดทั้งหมด

1. **ทำไปเพื่ออะไร:** เห็นภาพแรกของ repo: มีกี่ห้องใหญ่ แต่ละห้องชื่ออะไร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   dir /b /ad upstream\hermes-agent
   ```
4. **อธิบาย:** `dir` = แสดงรายการไฟล์ (บท 01) · `/b` = แบบสั้น ชื่ออย่างเดียว (bare) · `/ad` = เอาเฉพาะโฟลเดอร์ (attribute **d**irectory) · `upstream\hermes-agent` = path แบบสัมพัทธ์จากโฟลเดอร์ปัจจุบัน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 38 บรรทัด เรียงตามตัวอักษร (ตัวอย่างจาก cloud ใช้ `ls`) · หัวข้อ 2.2 บอกว่าแต่ละโฟลเดอร์อยู่ชั้นไหน
   ```text
   .github
   acp_adapter
   agent
   approval
   apps
   assets
   bots
   browser
   contributors
   cron
   docker
   evals
   gateway
   hermes_agent
   hermes_cli
   hermes_platform
   locales
   nix
   optional-mcps
   optional-skills
   persistence
   plugin-catalog
   plugins
   pm
   providers
   scripts
   session_rules
   skills
   speech
   terminal_backends
   tests
   tests-js
   tools
   tui_gateway
   ui-tui
   utils
   web
   website
   ```
   - 1. 👀 สังเกต `agent`: แกน agent loop (ชั้น 2)
   - 2. 👀 สังเกต `gateway`: gateway (ชั้น 3)
   - 3. 👀 สังเกต `hermes_cli`: คำสั่ง hermes (ชั้น 1)
   - 4. 👀 สังเกต `tests`: ชุดทดสอบ: ไม่ถูกใส่ใน image (ขั้นที่ 12)
6. **ถ้า error:** `File Not Found` = พิมพ์ path ผิด หรือ submodule ว่าง (ทำขั้นที่ 2)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (พิมพ์คำสั่ง): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)** (อ่านรายการในโฟลเดอร์): repo ใหญ่มาก (เกือบ 4 หมื่นไฟล์) แต่ห้องใหญ่ระดับบนมีแค่ราว 40 ห้อง จำห้องให้ได้ก่อนแล้วค่อยเปิดลิ้นชัก · *เปรียบเทียบ:* เหมือนดูป้ายแผนกในห้างก่อนเดินหาของ
   - ③ **hermes-anatomy\upstream\hermes-agent (โค้ดบน D:) → CMD (cmd.exe)** (ผลกลับมาที่จอ): อ่านอย่างเดียว ไม่มีอะไรเปลี่ยน

#### ขั้นที่ 4: ดูไฟล์ .py ระดับบนสุด

1. **ทำไปเพื่ออะไร:** ไฟล์ที่วางไว้นอกโฟลเดอร์มักเป็นทางเข้าหรือของที่ทุกส่วนใช้ร่วม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   dir /b upstream\hermes-agent\*.py
   ```
4. **อธิบาย:** `*.py` = ทุกชื่อที่ลงท้าย `.py` (`*` = อะไรก็ได้) · ไฟล์สำคัญ: `cli.py` (หน้าจอแชตแบบคลาสสิก `HermesCLI`), `run_agent.py` (`AIAgent` ซึ่งเป็น facade ที่โค้ดจริงอยู่ใน `agent/`), `model_tools.py`/`toolsets.py` (รวม tool ให้ model), `hermes_state.py` (state.db), `hermes_constants.py` (`get_hermes_home()` = /opt/data), `hermes_logging.py` (บท 24) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ราว 34 ไฟล์ (ย่อในตัวอย่าง)
   ```text
   batch_runner.py
   cli.py
   hermes_bootstrap.py
   hermes_constants.py
   ...                     (ไฟล์ hermes_*.py อีก 13 ไฟล์)
   model_tools.py
   persistence_assembly.py
   process_identity.py
   registration_lifecycle.py
   run_agent.py
   session_keys.py
   ...
   toolsets.py
   toolset_distributions.py
   trajectory_compressor.py
   ```
   - 1. 👀 สังเกต `cli.py`: HermesCLI (บท 31)
   - 2. 👀 สังเกต `run_agent.py`: AIAgent (บท 31-32)
6. **ถ้า error:** `File Not Found` = path ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (พิมพ์คำสั่ง): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)** (อ่านรายการไฟล์): กรองด้วยรูปแบบชื่อ *.py
   - ③ **hermes-anatomy\upstream\hermes-agent (โค้ดบน D:) → CMD (cmd.exe)** (ผลกลับมาที่จอ): อ่านอย่างเดียว ไม่มีอะไรเปลี่ยน

#### ขั้นที่ 5: หาประตูเข้าของคำสั่ง hermes 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าเมื่อพิมพ์ `hermes` โปรแกรมเริ่มที่ฟังก์ชันไหน (จุดเริ่มของบท 31)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /n /l /c:"[project.scripts]" /c:"hermes = " /c:"hermes-agent = " /c:"hermes-acp = " upstream\hermes-agent\pyproject.toml
   ```
4. **อธิบาย:** `findstr` = ค้นข้อความในไฟล์ (บท 24) · `/n` = ใส่เลขบรรทัด · `/l` = ค้นตามตัวอักษรตรง ๆ (literal: `[` `]` `.` ไม่มีความหมายพิเศษ) · `/c:"..."` = ข้อความหนึ่งก้อนรวมช่องว่าง ใส่ได้หลายตัว (เจออันไหนก็แสดง) · `pyproject.toml` = ไฟล์ประจำ package ของ Python · หมวด `[project.scripts]` = **entry point** (ชื่อคำสั่ง = `module:ฟังก์ชัน`) · `hermes = "hermes_cli.main:main"` แปลว่าคำสั่ง `hermes` เริ่มที่ฟังก์ชัน `main()` ในไฟล์ `hermes_cli/main.py` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 4 บรรทัด
   ```text
   606:[project.scripts]
   607:hermes = "hermes_cli.main:main"
   608:hermes-agent = "agent.legacy_cli:main"
   609:hermes-acp = "acp_adapter.entry:main"
   ```
   - 1. 👀 สังเกต `hermes = "hermes_cli.main:main"`: ทางเข้าหลักที่บท 31 จะตามต่อ
   - 2. 👀 สังเกต `hermes-acp`: ทางเข้าสำหรับ editor (ACP) เป็นอีกประตูหนึ่ง
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีผล = ลืม `/l` หรือพิมพ์เครื่องหมายคำพูดไม่ครบ · `FINDSTR: Cannot open` = path ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (พิมพ์คำสั่ง): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)** (ค้นบรรทัด entry point): ไฟล์ pyproject.toml บอก Python ว่าคำสั่งแต่ละชื่อให้เริ่มที่ไหน เหมือนสารบัญที่ชี้หน้าแรกของแต่ละเรื่อง · *เปรียบเทียบ:* เหมือนป้ายหน้าตึกที่บอกว่าประตูไหนเข้าแผนกอะไร
   - ③ **hermes-anatomy\upstream\hermes-agent (โค้ดบน D:) → CMD (cmd.exe)** (ผลกลับมาที่จอ): อ่านอย่างเดียว ไม่มีอะไรเปลี่ยน

#### ขั้นที่ 6: นับไฟล์ .py ในห้อง agent 📋

1. **ทำไปเพื่ออะไร:** ฝึกต่อคำสั่งด้วย `|` และรู้ขนาดของแกน agent
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   dir /s /b upstream\hermes-agent\agent\*.py | find /c /v ""
   ```
4. **อธิบาย:** `/s` = ลงไปทุกโฟลเดอร์ย่อย · `/b` + `/s` = พิมพ์ path เต็มบรรทัดละไฟล์ · `|` (pipe) = ส่งผลของคำสั่งซ้ายเป็นข้อมูลเข้าของคำสั่งขวา (ไม่ใช่การรันสองคำสั่งต่อกันแบบ `&&`) · `find /c /v ""` = นับบรรทัดที่ไม่ตรงกับข้อความว่าง = นับทุกบรรทัด (บท 22) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ตัวเลขเดียว
   ```text
   520
   ```
   - 1. 👀 สังเกต `520`: 520 ไฟล์ในแกน agent (ตรงกับผลของ codemap.py ขั้นที่ 16)
   📋 แปะผลนี้
6. **ถ้า error:** `FIND: Parameter format not correct` = ลืม `""` · `0` = path ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:) → find.exe (นับบรรทัด)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (พิมพ์คำสั่ง): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)** (เดินทุกโฟลเดอร์ย่อยของ agent): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)
   - ③ **hermes-anatomy\upstream\hermes-agent (โค้ดบน D:) → find.exe (นับบรรทัด)** (ส่งรายชื่อทาง pipe): `|` ต่อท่อจากโปรแกรมหนึ่งไปอีกโปรแกรม ผลของ dir ไม่ขึ้นจอ แต่ไหลเข้า find แทน · *เปรียบเทียบ:* เหมือนสายพานส่งของจากเครื่องหนึ่งไปอีกเครื่อง
   - ④ **find.exe (นับบรรทัด) → CMD (cmd.exe)** (พิมพ์จำนวนบรรทัด): find.exe (นับบรรทัด) → CMD (cmd.exe)

#### ขั้นที่ 7: ค้นว่าฟังก์ชันอยู่ไฟล์ไหน บรรทัดไหน 📋

1. **ทำไปเพื่ออะไร:** ฝึกหา path:line เองแบบที่คอร์สอ้าง และเห็นว่าชื่อเดียวกันอยู่ได้หลายที่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   git -C upstream\hermes-agent grep -n "def run_conversation" -- agent hermes_cli
   ```
4. **อธิบาย:** `git -C <โฟลเดอร์>` = ให้ git ทำงานเหมือนอยู่ในโฟลเดอร์นั้น (ไม่ต้อง `cd`) · `grep` = ค้นข้อความในไฟล์ที่ git ดูแล (เร็วกว่า findstr มากใน repo ใหญ่) · `-n` = เลขบรรทัด · `--` = ต่อจากนี้คือโฟลเดอร์ที่จะค้น (`agent`, `hermes_cli`) · ผลเป็น `path:บรรทัด:ข้อความ` (ใช้ `/` แบบ Linux) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 3 บรรทัด
   ```text
   agent/conversation_loop.py:1820:def run_conversation(
   agent/turn_facade.py:41:    def run_conversation(
   hermes_cli/gateway_agent.py:763:    def run_conversation(self, user_message, conversation_history=None, stream_callback=None,
   ```
   - 1. 👀 สังเกต `agent/conversation_loop.py:1820`: agent loop ตัวจริง
   - 2. 👀 สังเกต `hermes_cli/gateway_agent.py:763`: ชื่อเดียวกัน แต่เป็นฝั่ง client ที่ไม่ได้คิดเอง (บท 31 จะตามดู)
   📋 แปะผลนี้
6. **ถ้า error:** `fatal: not a git repository` = path ผิด หรือ submodule ว่าง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git.exe (Windows) → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)
   - ① **CMD (cmd.exe) → git.exe (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → git.exe (Windows)
   - ② **git.exe (Windows) → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)** (ค้นข้อความใน commit ที่ checkout): ชื่อฟังก์ชันซ้ำกันได้ในคนละไฟล์ ต้องดูทั้ง path และเลขบรรทัดเสมอ ไม่ใช่ชื่ออย่างเดียว · *เปรียบเทียบ:* เหมือนคนชื่อสมชายมีหลายคน ต้องบอกบ้านเลขที่ด้วย
   - ③ **hermes-anatomy\upstream\hermes-agent (โค้ดบน D:) → CMD (cmd.exe)** (ผลกลับมาที่จอ): อ่านอย่างเดียว ไม่มีอะไรเปลี่ยน

#### ขั้นที่ 8: เปิด routing table ของ upstream

1. **ทำไปเพื่ออะไร:** ใช้แผนที่ที่ทีม Hermes เขียนเองเป็นคู่มือ (หัวข้อ Routing Table)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code upstream\hermes-agent\AGENTS.md
   ```
4. **อธิบาย:** `code` = เปิดไฟล์ใน VS Code (บท 03) · `AGENTS.md` = คู่มือนักพัฒนาของ Hermes ระดับ repo มีหัวข้อ **Project Structure** และ **Routing Table** (โฟลเดอร์ไหนทำอะไร ไปอ่าน AGENTS.md ของโฟลเดอร์ไหนต่อ) · ใน VS Code กด Ctrl+F พิมพ์ `Routing Table` · เปลี่ยนอะไร: ไม่เปลี่ยน (อย่ากด Save ถ้าเผลอพิมพ์)
5. **ผลที่ควรเห็น:** VS Code เปิดไฟล์ ไม่มีข้อความใน CMD · ตารางเริ่มที่บรรทัด 148
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่หลังติดตั้ง VS Code (บท 03) · เผลอแก้ไฟล์ = ปิดแท็บแล้วเลือก Don't Save · หรือ `git -C upstream\hermes-agent checkout -- AGENTS.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)** (อ่าน AGENTS.md): VS Code → hermes-anatomy\upstream\hermes-agent (โค้ดบน D:)

#### ขั้นที่ 9: ไปที่โฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ส่วนที่สองของบทสำรวจโค้ดชุดเดียวกันที่อยู่ใน container
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```
4. **อธิบาย:** เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (บท 20)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 10: ให้ Hermes ตัวจริงรันอยู่

1. **ทำไปเพื่ออะไร:** ขั้นต่อไปต้อง exec เข้า container ที่วิ่งอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** `up -d` = สร้าง/เริ่ม container ตาม compose.yaml (v4 จากบท 25) ถ้าวิ่งอยู่แล้วก็ไม่ทำอะไร (บท 11) · ไม่เรียก Claude ทั้งบท · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** ถ้าวิ่งอยู่แล้วเห็น `Running` · ถ้าหยุดอยู่เห็น `Started` แล้วรอราว 30 วินาที
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07) · undo: `docker compose stop`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรวจว่า container ตรงกับ compose.yaml): ตรงอยู่แล้ว = ไม่สร้างใหม่

#### ขั้นที่ 11: เทียบว่าห้องไหนมี/ไม่มีใน image 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าโค้ดใน container ไม่ใช่สำเนาทั้งหมดของ repo
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes ls -d /opt/hermes/agent /opt/hermes/tests /opt/hermes/website /opt/hermes/nix /opt/hermes/bin /opt/hermes/.venv /opt/hermes/node_modules
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ที่วิ่งอยู่ (บท 15) · คำสั่งที่ไม่ใช่ `hermes` (เช่น `ls`, `grep`, `cat`) ไม่ผ่าน shim จึงรันเป็น root แต่แค่อ่าน · `ls -d` = แสดงชื่อโฟลเดอร์เอง ไม่แสดงของข้างใน · path ที่มีจริงพิมพ์ชื่อ ส่วนที่ไม่มีขึ้น `No such file or directory` (ลำดับบรรทัด error อาจสลับกับบรรทัดปกติ) · `.venv` (Python + library), `bin` (shim ของบท 22), `node_modules` = ของที่ build **สร้างเพิ่ม** · `tests`, `website`, `nix` = ของที่ build **ไม่ใส่** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 4 บรรทัดมี + 3 บรรทัดไม่มี
   ```text
   /opt/hermes/.venv
   /opt/hermes/agent
   /opt/hermes/bin
   /opt/hermes/node_modules
   ls: cannot access '/opt/hermes/tests': No such file or directory
   ls: cannot access '/opt/hermes/website': No such file or directory
   ls: cannot access '/opt/hermes/nix': No such file or directory
   ```
   - 1. 👀 สังเกต `/opt/hermes/.venv`: สร้างตอน build (ไม่มีใน repo)
   - 2. 👀 สังเกต `'/opt/hermes/tests'`: มีใน repo แต่ไม่ถูกใส่ใน image
   📋 แปะผลนี้
6. **ถ้า error:** `service "hermes" is not running` = ทำขั้นที่ 10
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → ls -d /opt/hermes/... → /opt/hermes (โค้ดใน image)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` → project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → ls -d /opt/hermes/...** (เริ่ม process เป็น root): ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim (บท 22)
   - ④ **ls -d /opt/hermes/... → /opt/hermes (โค้ดใน image)** (ถามว่ามีโฟลเดอร์ไหม): image ไม่ได้ copy repo มาทั้งก้อน บางห้องถูกตัดออก บางห้องถูกสร้างเพิ่มตอน build · *เปรียบเทียบ:* เหมือนหนังสือฉบับพกพาที่ตัดภาคผนวกออก แต่แถมที่คั่นมาให้
   - ⑤ **/opt/hermes (โค้ดใน image) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 12: หาว่าใครสั่งตัดห้องพวกนั้นออก 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าไฟล์ `.dockerignore` คุมว่าอะไรไม่ถูกส่งเข้า build
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /n /b /c:"tests/" /c:"website/" /c:"nix/" ..\hermes-anatomy\upstream\hermes-agent\.dockerignore
   ```
4. **อธิบาย:** `/b` = ต้องอยู่ต้นบรรทัด (กันเจอ `tests/` ที่อยู่กลางบรรทัดอื่น) · ไม่ใช้ `/x` (ตรงทั้งบรรทัด) เพราะไฟล์นี้จบบรรทัดแบบ LF (เราตั้ง `core.autocrlf input` ในบท 04) และ `findstr /x` ของ Windows หาบรรทัดแบบ LF ไม่เจอเลย (ผลจริงบน Windows: ไม่มีผลลัพธ์) · `..\` = ขึ้นไปหนึ่งชั้น (จาก `hermes-docker` ไป `hermes-learn`) แล้วเข้า `hermes-anatomy\...` · `.dockerignore` = รายชื่อที่ไม่ส่งเข้า build context (บท 17) ส่วน `Dockerfile:406` `COPY --link --chmod=a+rX,go-w . .` copy ทุกอย่างที่เหลือไปที่ `/opt/hermes` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 3 บรรทัด
   ```text
   111:tests/
   114:website/
   131:nix/
   ```
   - 1. 👀 สังเกต `111:tests/`: ชุดทดสอบไม่ถูกใส่ใน image (คอมเมนต์ในไฟล์: not shipped in production images)
   📋 แปะผลนี้
6. **ถ้า error:** `FINDSTR: Cannot open` = path ผิด ดู prompt ว่าอยู่ hermes-docker · ไม่มีผลลัพธ์เลย (ไม่มี error) = ใช้ `/x` แทน `/b` อยู่: `findstr /x` ไม่เจอบรรทัดที่จบด้วย LF ให้ใช้คำสั่งในกล่องนี้ (`/b`)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → .dockerignore → CI ของ Nous: docker build (Dockerfile) → /opt/hermes (โค้ดใน image)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (พิมพ์คำสั่ง): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → .dockerignore** (ค้นบรรทัดที่ขึ้นต้นด้วยคำนี้): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)
   - ③ **.dockerignore → CI ของ Nous: docker build (Dockerfile)** ((ตอน build) docker อ่าน .dockerignore): ก่อน build docker รวบไฟล์ใน repo ส่งให้ตัว build รายการใน .dockerignore ไม่ถูกส่ง จึงไม่มีทางไปถึง image · *เปรียบเทียบ:* เหมือนรายการของที่ห้ามใส่กระเป๋าก่อนขึ้นเครื่อง
   - ④ **CI ของ Nous: docker build (Dockerfile) → /opt/hermes (โค้ดใน image)** (COPY . . ไปที่ /opt/hermes): `Dockerfile:406`

#### ขั้นที่ 13: ยืนยันว่า image สร้างจาก commit เดียวกัน 📋

1. **ทำไปเพื่ออะไร:** โค้ดสองชุด (บน D: กับใน container) ต้องเป็น commit เดียวกัน ถึงจะเทียบเลขบรรทัดได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes cat /opt/hermes/install-stamp.json
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ที่วิ่งอยู่ (บท 15) · คำสั่งที่ไม่ใช่ `hermes` (เช่น `ls`, `grep`, `cat`) ไม่ผ่าน shim จึงรันเป็น root แต่แค่อ่าน · `install-stamp.json` = ใบรับรองที่ build เขียนไว้ (บท 20) · `commit` ต้องตรงกับขั้นที่ 2 · `dirty: false` = build จากโค้ดที่ไม่มีการแก้ค้าง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดเดียวยาว (ย่อในตัวอย่าง)
   ```text
   {"schemaVersion": 2, "commit": "a6d60eda2aa6d0bf59189a79647ca8e35600a141", "commitDate": 1796185231, "branch": "main", "builtAt": "2026-12-02T04:26:29.064616+00:00", "dirty": false, "source": "ci", "distribution": "docker", ... "baseVersion": "0.23.6", "displayVersion": "0.23.6", ...}
   ```
   - 1. 👀 สังเกต `a6d60eda2aa6d0bf59189a79647ca8e35600a141`: ตรงกับ git submodule status ขั้นที่ 2
   📋 แปะผลนี้
6. **ถ้า error:** `No such file` = แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → cat → /opt/hermes (โค้ดใน image)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` → project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → cat** (เริ่ม process เป็น root): ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim (บท 22)
   - ④ **cat → /opt/hermes (โค้ดใน image)** (อ่านใบรับรอง): /opt/hermes/install-stamp.json
   - ⑤ **/opt/hermes (โค้ดใน image) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 14: สร้างโฟลเดอร์ lab30

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ของบทนี้ (อยู่นอก hermes-data และนอก repo)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab30
   ```
4. **อธิบาย:** `mkdir` = สร้างโฟลเดอร์ (บท 01) · เปลี่ยนอะไร: มีโฟลเดอร์ `hermes-docker\lab30`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab30 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir lab30`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 15: เขียน codemap.py

1. **ทำไปเพื่ออะไร:** สร้างสคริปต์ที่นับโค้ดใน container แล้วจัดเป็น 8 ชั้น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab30\codemap.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab30\codemap.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # codemap.py: แผนที่โค้ดของ Hermes ที่อยู่ใน container (บท 30)
   # รันจาก CMD: docker compose exec -T hermes python3 - < lab30\codemap.py
   # อ่านอย่างเดียว: นับไฟล์ .py และบรรทัดใน /opt/hermes แล้วจัดเป็น 8 ชั้น
   import os
   import re

   ROOT = "/opt/hermes"  # โค้ดของ Hermes ใน image (COPY มาจาก repo ตอน build)

   # ชั้น → (ชื่อชั้น, บทที่จะเรียน, โฟลเดอร์/ไฟล์ระดับบนสุด)
   LAYERS = [
       ("1 ประตูเข้า (คำสั่ง hermes)", "31, 64", ["hermes_cli", "cli.py", "hermes", "hermes_bootstrap.py", "acp_adapter", "batch_runner.py"]),
       ("2 แกน agent (agent loop)", "32-36", ["agent", "run_agent.py", "model_tools.py", "toolsets.py", "toolset_distributions.py", "providers", "trajectory_compressor.py"]),
       ("3 gateway (รับงาน/ส่งต่อ)", "60-62, 70", ["gateway", "tui_gateway", "bots"]),
       ("4 tools และ sandbox", "40-46", ["tools", "terminal_backends", "browser", "approval", "speech"]),
       ("5 state/config/log", "34, 50, 51", ["persistence", "persistence_assembly.py", "hermes_state.py", "hermes_state_common.py",
                                       "hermes_state_loop_guard.py", "hermes_state_registry.py", "hermes_constants.py",
                                       "hermes_logging.py", "session_rules", "session_keys.py", "session_rescue.py",
                                       "session_retention.py", "sqlite_support.py", "storage_errors.py", "storage_limits.py",
                                       "storage_user_copy.py", "hermes_yaml.py", "hermes_time.py"]),
       ("6 ต่อขยาย (plugin/skill/MCP/cron)", "47, 52-54, 71", ["plugins", "skills", "optional-skills", "plugin-catalog", "optional-mcps", "cron"]),
       ("7 หน้าจอ (TUI/web/desktop)", "63-64", ["ui-tui", "web", "apps"]),
       ("8 สร้าง/ติดตั้ง/ทดสอบ", "17-18", ["docker", "scripts", "pm", "evals", "tests-js", "utils", "hermes_platform", "hermes_agent"]),
   ]
   SKIP_DIRS = {"node_modules", "__pycache__"}  # ของที่ build ใส่มา ไม่ใช่โค้ดที่ทีม Hermes เขียน
   RUNTIME = re.compile(r"^[a-z]+-[0-9]")  # tools/python-3.14.9..., node-26..., ripgrep-15... = โปรแกรมที่ image โหลดมา


   def count(path):
       """คืน (จำนวนไฟล์ .py, จำนวนบรรทัดรวม) ของไฟล์หรือโฟลเดอร์"""
       if os.path.isfile(path):
           if not path.endswith(".py") and os.path.basename(path) != "hermes":
               return 0, 0
           with open(path, encoding="utf-8", errors="replace") as f:
               return 1, sum(1 for _ in f)
       files = lines = 0
       for folder, dirs, names in os.walk(path):
           dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not RUNTIME.match(d)]
           for name in names:
               if name.endswith(".py"):
                   with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as f:
                       files += 1
                       lines += sum(1 for _ in f)
       return files, lines


   placed = set()
   total_files = total_lines = 0
   print("   .py    บรรทัด  ชั้น (บทที่จะเรียน)")
   for name, lessons, members in LAYERS:
       rows = []
       for m in members:
           p = os.path.join(ROOT, m)
           if os.path.exists(p):
               placed.add(m)
               rows.append((m,) + count(p))
       files = sum(r[1] for r in rows)
       lines = sum(r[2] for r in rows)
       total_files += files
       total_lines += lines
       big = sorted(rows, key=lambda r: -r[2])[:3]
       print(f"{files:6} {lines:9,}  {name} (บท {lessons})")
       print("                  ใหญ่สุด: " + ", ".join(f"{r[0]} ({r[1]} ไฟล์)" for r in big))

   others = sorted(e for e in os.listdir(ROOT) if e not in placed and e.endswith(".py"))
   print(f"\nรวม {total_files:,} ไฟล์ .py, {total_lines:,} บรรทัด (ไม่นับ tests/ ซึ่งไม่อยู่ใน image)")
   print("ไฟล์ .py ระดับบนสุดที่ยังไม่จัดชั้น:", ", ".join(others) or "-")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# codemap.py ... รันจาก CMD ...` | คอมเมนต์: บอกว่าไฟล์นี้ทำอะไร และรันยังไง (บรรทัดที่ขึ้นต้นด้วย `#` Python ไม่รัน) | รูปแบบเดียวกับ `peek_state.py` บท 23 |
   | 4-5 | `import os / import re` | เรียกใช้เครื่องมือมาตรฐานของ Python: `os` เดินดูโฟลเดอร์, `re` จับรูปแบบชื่อ | ใช้ Python ที่มากับ image (`/opt/hermes/.venv/bin/python3`) ไม่ต้องติดตั้งอะไร |
   | 7 | `ROOT = "/opt/hermes"` | โฟลเดอร์ที่จะสำรวจ | path ฝั่ง container ที่ Dockerfile วางโค้ดไว้ (`Dockerfile:406` `COPY . .` ใน WORKDIR /opt/hermes) |
   | 9-23 | `LAYERS = [ ... ]` | ตาราง 8 ชั้น: ชื่อชั้น, บทที่จะเรียน, รายชื่อโฟลเดอร์/ไฟล์ระดับบนสุดในชั้นนั้น | จัดตาม routing table ใน `AGENTS.md` และภาพ System Overview ใน `website/docs/developer-guide/architecture.md` (การแบ่งชั้นเป็นของคอร์ส ไม่ใช่ของ upstream) |
   | 24-25 | `SKIP_DIRS / RUNTIME` | ข้ามโฟลเดอร์ที่ไม่ใช่โค้ดที่ทีม Hermes เขียน: `node_modules`, `__pycache__` และโปรแกรมที่ image โหลดมาใส่ใน `tools/` (เช่น `tools/python-3.14.9…`) | ถ้าไม่ข้าม ชั้น tools จะมี 1,342 ไฟล์ เพราะนับ Python ทั้งตัวที่ image โหลดมา (ผลจริงจาก cloud ตอนเขียนบท) |
   | 28-43 | `def count(path):` | นับไฟล์ .py และจำนวนบรรทัด: ถ้าเป็นไฟล์นับไฟล์เดียว ถ้าเป็นโฟลเดอร์เดินทุกชั้นด้วย `os.walk` | เปิดไฟล์แบบอ่านอย่างเดียว ไม่แก้อะไรใน container |
   | 46-62 | `for name, lessons, members in LAYERS:` | วนทีละชั้น รวมตัวเลข แล้วพิมพ์ 2 บรรทัด: ตัวเลข + ชื่อชั้น และ 3 โฟลเดอร์ที่ใหญ่สุด | ตัวเลขใช้เทียบขนาดว่าชั้นไหนใหญ่ ไม่ใช่ความสำคัญ |
   | 64-66 | `others = ...` | รายชื่อไฟล์ .py ระดับบนสุดที่ยังไม่อยู่ในชั้นไหน | แบบฝึก: ลองเดาว่าแต่ละไฟล์อยู่ชั้นไหน (คำตอบอยู่ในหัวข้อ 2.2) |

4. **อธิบาย:** เปิดไฟล์ใหม่ใน VS Code · วางโค้ดด้านล่างทั้งไฟล์ แล้ว Ctrl+S · ตารางใต้โค้ดอธิบายทีละบล็อก · เปลี่ยนอะไร: มีไฟล์ `lab30\codemap.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บ `codemap.py` (ว่าง) · หลังวางและ Save ขั้นถัดไปจะตรวจผล
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** ย่อหน้าเพี้ยนตอนวาง = ใช้ Ctrl+Shift+V หรือกด Ctrl+Z แล้ววางใหม่ · undo: `del lab30\codemap.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-docker\lab30\codemap.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-docker\lab30\codemap.py** (คุณวางโค้ดแล้ว Save): VS Code → hermes-docker\lab30\codemap.py

#### ขั้นที่ 16: รัน codemap.py ใน container 📋

1. **ทำไปเพื่ออะไร:** ได้แผนที่ 8 ชั้นของโค้ดจริงที่ Hermes ใช้อยู่ พร้อมขนาดแต่ละชั้น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes python3 - < lab30\codemap.py
   ```
4. **อธิบาย:** `exec -T` = ไม่เปิด TTY (ต้องใส่เมื่อป้อนข้อมูลจากไฟล์ บท 23) · `python3 -` = อ่านโปรแกรมจาก stdin · `< lab30\codemap.py` = CMD ส่งไฟล์บน Windows เข้า stdin (ไฟล์ไม่ถูก copy เข้า container) · สคริปต์อ่าน `/opt/hermes` อย่างเดียว · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ราว 1 วินาที · ชั้น 7 เล็กเพราะหน้าจอเขียนด้วย TypeScript ไม่ใช่ Python (นับแต่ .py)
   ```text
      .py    บรรทัด  ชั้น (บทที่จะเรียน)
      962   358,307  1 ประตูเข้า (คำสั่ง hermes) (บท 31, 64)
                     ใหญ่สุด: hermes_cli (936 ไฟล์), acp_adapter (22 ไฟล์), cli.py (1 ไฟล์)
      528   183,017  2 แกน agent (agent loop) (บท 32-36)
                     ใหญ่สุด: agent (520 ไฟล์), providers (3 ไฟล์), run_agent.py (1 ไฟล์)
      588   207,303  3 gateway (รับงาน/ส่งต่อ) (บท 60-62, 70)
                     ใหญ่สุด: gateway (437 ไฟล์), tui_gateway (131 ไฟล์), bots (20 ไฟล์)
      416   125,605  4 tools และ sandbox (บท 40-46)
                     ใหญ่สุด: tools (280 ไฟล์), terminal_backends (48 ไฟล์), speech (33 ไฟล์)
      204    65,524  5 state/config/log (บท 34, 50, 51)
                     ใหญ่สุด: persistence (170 ไฟล์), session_rules (18 ไฟล์), hermes_constants.py (1 ไฟล์)
      527   145,751  6 ต่อขยาย (plugin/skill/MCP/cron) (บท 47, 52-54, 71)
                     ใหญ่สุด: plugins (306 ไฟล์), optional-skills (101 ไฟล์), cron (69 ไฟล์)
       11     1,345  7 หน้าจอ (TUI/web/desktop) (บท 63-64)
                     ใหญ่สุด: ui-tui (6 ไฟล์), apps (5 ไฟล์), web (0 ไฟล์)
      462   105,220  8 สร้าง/ติดตั้ง/ทดสอบ (บท 17-18)
                     ใหญ่สุด: scripts (201 ไฟล์), evals (168 ไฟล์), pm (59 ไฟล์)
   
   รวม 3,698 ไฟล์ .py, 1,192,072 บรรทัด (ไม่นับ tests/ ซึ่งไม่อยู่ใน image)
   ไฟล์ .py ระดับบนสุดที่ยังไม่จัดชั้น: hermes_constants_scratch.py, hermes_constants_scratch_detach.py, hermes_constants_scratch_stuck.py, hermes_dir_acl.py, hermes_scope.py, hermes_startup_watchdog.py, lineage_adoption.py, process_identity.py, registration_lifecycle.py, setup.py
   ```
   - 1. 👀 สังเกต `agent (520 ไฟล์)`: ตรงกับที่นับบน Windows ขั้นที่ 6
   - 2. 👀 สังเกต `4 tools และ sandbox`: ใหญ่สุดเป็นอันดับต้น ๆ เพราะ tool มีหลายสิบตัว
   - 3. 👀 สังเกต `ไฟล์ .py ระดับบนสุดที่ยังไม่จัดชั้น`: แบบฝึก: เดาชั้นแล้วเทียบหัวข้อ 2.2
   📋 แปะผลนี้
6. **ถ้า error:** `the input device is not a TTY` = ลืม `-T` · `SyntaxError` / `IndentationError` = วางโค้ดไม่ครบ เปิดไฟล์เทียบกับขั้นที่ 15 · `can't open file` = ใช้ `<` ไม่ได้ใช้ชื่อไฟล์ตรง ๆ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-docker\lab30\codemap.py → docker compose (CLI) → Docker Engine (WSL2) → python3 ใน container (root) → /opt/hermes (โค้ดใน image)
   - ① **CMD (cmd.exe) → hermes-docker\lab30\codemap.py** (CMD เปิดไฟล์ส่งเข้า stdin): `<` เป็นของ CMD ไม่ใช่ของ docker
   - ② **hermes-docker\lab30\codemap.py → docker compose (CLI)** (compose รับ stdin): hermes-docker\lab30\codemap.py → docker compose (CLI)
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (exec แบบไม่มี TTY): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ④ **Docker Engine (WSL2) → python3 ใน container (root)** (python3 อ่านโปรแกรมจาก stdin): รันเป็น root ไม่ผ่าน shim
   - ⑤ **python3 ใน container (root) → /opt/hermes (โค้ดใน image)** (เดินทุกโฟลเดอร์ นับ .py และบรรทัด): Python ในตัว container อ่านโค้ดของ Hermes เองเหมือนอ่านไฟล์ข้อความธรรมดา ไม่ได้รัน Hermes · *เปรียบเทียบ:* เหมือนนับหน้าหนังสือในห้องสมุด ไม่ได้อ่านเนื้อเรื่อง
   - ⑥ **/opt/hermes (โค้ดใน image) → CMD (cmd.exe)** (ตาราง 8 ชั้นกลับมาที่จอ): /opt/hermes (โค้ดใน image) → CMD (cmd.exe)

#### ขั้นที่ 17: ค้นฟังก์ชันเดิมใน container 📋

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่าเลขบรรทัดใน container ตรงกับบน D: (ใช้ลิงก์ path:line ของคอร์สกับ container ได้)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes grep -rn "def run_conversation" /opt/hermes/agent /opt/hermes/hermes_cli
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ที่วิ่งอยู่ (บท 15) · คำสั่งที่ไม่ใช่ `hermes` (เช่น `ls`, `grep`, `cat`) ไม่ผ่าน shim จึงรันเป็น root แต่แค่อ่าน · `grep` = ค้นข้อความ (Linux) · `-r` = ทุกโฟลเดอร์ย่อย · `-n` = เลขบรรทัด · เทียบกับขั้นที่ 7: ต่างกันแค่ path ขึ้นต้น `/opt/hermes/` เลขบรรทัดเท่ากัน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 3 บรรทัด เลขบรรทัดเหมือนขั้นที่ 7
   ```text
   /opt/hermes/agent/conversation_loop.py:1820:def run_conversation(
   /opt/hermes/agent/turn_facade.py:41:    def run_conversation(
   /opt/hermes/hermes_cli/gateway_agent.py:763:    def run_conversation(self, user_message, conversation_history=None, stream_callback=None,
   ```
   - 1. 👀 สังเกต `conversation_loop.py:1820`: เลขเดียวกับบน D:
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีผล = พิมพ์ชื่อผิด (ตัวพิมพ์เล็ก/ใหญ่มีผลใน Linux)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → grep -rn → /opt/hermes (โค้ดใน image)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` → project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → grep -rn** (เริ่ม process เป็น root): ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim (บท 22)
   - ④ **grep -rn → /opt/hermes (โค้ดใน image)** (ค้นข้อความในโค้ดของ image): โค้ดสองชุดเป็น commit เดียวกัน เลขบรรทัดจึงเท่ากัน ลิงก์ในคอร์สใช้ได้กับของที่รันจริง · *เปรียบเทียบ:* เหมือนหนังสือพิมพ์ครั้งเดียวกัน หน้า 1820 เป็นข้อความเดียวกันทุกเล่ม
   - ⑤ **/opt/hermes (โค้ดใน image) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 18: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```
4. **อธิบาย:** เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้ · Hermes ยังรันอยู่ (บท 31 ใช้ต่อ)
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-anatomy>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ clone (บท 08)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน**

#### ขั้นที่ 19: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 30 ที่ยังอยู่ใน PR #67
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 67
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-0e1w6z` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 30 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-0e1w6z'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 20: เปิดเว็บบทเรียนดูบท 30

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/30-code-map.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 21: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 67` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 22: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 67
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 23: merge บท 30

1. **ทำไปเพื่ออะไร:** รวมบท 30 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 67 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 30 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#67 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 24: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 30 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 25: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 30 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #67 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 26: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 27: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #67 ...`
6. **ถ้า error:** ไม่เห็น #67 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 28: ติด tag lesson-30

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-30 --target main --title "Lesson 30" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-30` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-30
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-30 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-30 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 29: build เว็บและ /v/30/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/30/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/30/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #65
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 30: ปิดเว็บบทเรียน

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

**(1) รู้ว่าจะเสียบตรงไหน:** ระบบให้ Hermes หลายตัวคุยกันจะไปแตะชั้น 3 (gateway รับข้อความ) และชั้น 6 (plugin/skill/MCP) ไม่ใช่แก้ชั้น 2 (แกน agent) ตามหลัก "core is a narrow waist" ของ AGENTS.md **(2) อ้างโค้ดด้วย commit + path:line เสมอ:** เวลาออกแบบแล้วอ้างพฤติกรรมของ Hermes ให้ผูกกับ commit ที่ปักหมุด และพิสูจน์ใน container ได้ด้วย grep แบบขั้นที่ 17 **(3) image ≠ repo:** ของที่รันจริงคือ image ถ้าระบบของคุณต้องพึ่งไฟล์ใดใน repo ให้เช็กก่อนว่าไม่ถูก `.dockerignore` ตัดออก

## 9. Quiz

พิมพ์ `hermes` แล้วโปรแกรมเริ่มที่ไหน และรู้ได้จากไฟล์ไหน
   - `cli.py` เพราะชื่อคล้าย CLI
   - **`hermes_cli/main.py` ฟังก์ชัน `main()` ดูจาก `[project.scripts]` ใน `pyproject.toml`**
   - `run_agent.py` เพราะมี AIAgent
   - `Dockerfile` บรรทัด ENTRYPOINT
   (`pyproject.toml:607` `hermes = "hermes_cli.main:main"` = entry point ส่วน ENTRYPOINT ของ Dockerfile คือ s6 (บท 18) ไม่ใช่คำสั่งที่คุณพิมพ์)
ทำไม `/opt/hermes` ใน container ไม่มีโฟลเดอร์ `tests/`
   - ถูกลบตอน container บูต
   - Windows ซ่อนไว้
   - **`.dockerignore` ไม่ส่ง `tests/` เข้า build จึงไม่ถูก COPY เข้า image**
   - tests อยู่ใน hermes-data
   (`.dockerignore:111` ตัดออกก่อน `COPY . .` (`Dockerfile:406`) ของที่ไม่ส่งเข้า build ไปไม่ถึง image)
`git grep` เจอ `def run_conversation` 3 ที่ ข้อไหนถูก
   - **ชื่อเดียวกันอยู่ได้หลายไฟล์ ต้องดู path และเลขบรรทัดด้วย**
   - เป็นโค้ดซ้ำที่ลบได้
   - ทั้ง 3 ตัวเรียก Claude
   - git grep นับผิด
   (`agent/conversation_loop.py:1820` คือ agent loop จริง ส่วน `hermes_cli/gateway_agent.py:763` เป็นฝั่ง client (บท 31))
จะอ้างอิงว่า "ฟังก์ชันนี้อยู่บรรทัด 1820" ให้เชื่อถือได้ ต้องมีอะไรอีก
   - ชื่อผู้เขียน
   - วันที่
   - ขนาดไฟล์
   - **commit ที่ปักหมุด (a6d60eda) เพราะเลขบรรทัดเปลี่ยนได้ทุก commit**
   (คอร์สผูกทุก path:line กับ commit เดียว และพิสูจน์ใน container ได้ด้วย `install-stamp.json` + grep)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #67
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #67, tag `lesson-30`, `/v/30/` เปิดได้, ปิด issue #65

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋)
- `tools/environments/` ใน architecture.md ไม่ตรงกับ `terminal_backends/` ในโค้ด: ยังไม่ยืนยันว่า `tools/environments/` ยังใช้อยู่ไหม (ดูบท 43)

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| entry point (ประตูเข้าของคำสั่ง) | บรรทัดใน `pyproject.toml` หมวด `[project.scripts]` ที่บอกว่าคำสั่งชื่ออะไรให้เริ่มที่ฟังก์ชันไหน เช่น `hermes = "hermes_cli.main:main"` แปลว่าพิมพ์ `hermes` แล้วเริ่มที่ `main()` ในไฟล์ `hermes_cli/main.py` | เหมือนป้ายหน้าตึกที่บอกว่าประตูนี้เข้าแผนกไหน |
| `pyproject.toml` (ไฟล์ประจำ package ของ Python) | ไฟล์ที่บอกว่า package นี้ชื่ออะไร ต้องใช้ library อะไร และมีคำสั่งอะไรบ้าง ตัวติดตั้งอ่านไฟล์นี้แล้วสร้างคำสั่ง `hermes` ให้ | เหมือนบัตรประจำตัวสินค้าที่แปะข้างกล่อง บอกชื่อ ส่วนประกอบ และวิธีเปิดใช้ |
| facade (ไฟล์หน้าบ้าน) | ไฟล์หรือ class ที่บางมาก ให้คนอื่นเรียกง่าย แล้วส่งงานต่อให้โค้ดจริงที่อยู่ในโฟลเดอร์ข้างใน เช่น `run_agent.py` มี `AIAgent` แต่ agent loop จริงอยู่ใน `agent/conversation_loop.py` | เหมือนเคาน์เตอร์ต้อนรับที่รับเรื่องแล้วส่งต่อให้แผนกที่ทำงานจริงข้างหลัง |
| `.dockerignore` | รายชื่อไฟล์และโฟลเดอร์ที่ไม่ส่งเข้า build ของ Docker ของที่อยู่ในรายการนี้จึงไม่มีทางไปอยู่ใน image เช่น `tests/`, `website/` ของ Hermes | เหมือนรายการของที่ห้ามใส่กระเป๋าก่อนขึ้นเครื่อง |
| `git grep` (ค้นข้อความใน repo) | คำสั่งค้นข้อความในทุกไฟล์ที่ git ดูแล บอกผลเป็น `path:บรรทัด:ข้อความ` เร็วกว่า `findstr` มากใน repo ใหญ่ ใช้ `-C <โฟลเดอร์>` เพื่อค้นใน repo อื่นโดยไม่ต้อง `cd` | เหมือนดัชนีท้ายเล่มที่บอกว่าคำนี้อยู่หน้าไหน บรรทัดไหน |
| pipe (`\|`) | เครื่องหมายที่ส่งผลของคำสั่งซ้ายเข้าไปเป็นข้อมูลของคำสั่งขวา ผลของคำสั่งซ้ายจึงไม่ขึ้นจอ เช่น `dir /s /b ... \| find /c /v ""` ให้ find นับบรรทัดที่ dir พิมพ์ออกมา ต่างจาก `&&` ที่รันสองคำสั่งต่อกัน | เหมือนสายพานที่ส่งชิ้นงานจากเครื่องหนึ่งเข้าเครื่องถัดไปโดยตรง |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [submodule](08-clone.md) (บท 08) · [ปักหมุด commit (pin)](08-clone.md) (บท 08) · [build context](17-read-dockerfile.md) (บท 17) · [install-stamp.json](20-compose-hermes.md) (บท 20) · [stdin และ < ใน CMD](23-first-chat.md) (บท 23) · [docker compose exec](15-exec-inspect.md) (บท 15)
<!-- glossary:end -->
