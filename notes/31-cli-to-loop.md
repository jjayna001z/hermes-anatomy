# บท 31: เส้นทางจากคำสั่ง hermes ถึง agent loop

- Phase 3: Agent core · anatomy: `cli`, `gateway`, `agent-loop` · shell: [CMD], [Container] (ผ่าน `docker compose exec`)
- issue #66 · PR #68 · หน้าเว็บ `site/lessons/31-cli-to-loop.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, Compose v5.7.1, 2026-12-14) กับ image v0.23.6 · **cloud ไม่มี API key จริง** จึงชี้ Hermes ไปที่ mock server: ลำดับ log และ call stack เป็นของจริง แต่ข้อความคำตอบเป็นของ mock · **ขั้นที่ 17 เรียก Claude จริง 1 ครั้ง**
> **ไฟล์ที่สร้างเอง:** `hermes-docker\compose.trace.yaml`, `hermes-docker\lab31\whereis.py`, `lab31\stacks.py`, `lab31\trace\zz_trace_hook.py`, `lab31\trace\zz_trace.pth`
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## 1. เป้าหมาย

- ตามเส้นทางจากคำสั่ง `hermes chat` ถึง `AIAgent.run_conversation()` ได้ทุกจุดพร้อม path:line
- แยก process ของ client กับ gateway และรู้ว่า agent loop รันใน thread ของ gateway
- ปิดคำถามค้างบท 27: ใครเขียน `inbound message` / `response ready`
- ใช้ compose override และไฟล์ .pth ส่องโค้ดโดยไม่แก้ image

## 1.1 ความรู้ที่ต้องมีก่อน

บท 18 (s6, shim) · บท 22 (shim สลับ user) · บท 23 (`hermes chat --oneshot`, `python3 - < ไฟล์`) · บท 24 (logger, บรรทัด log) · บท 27 (ภาพรวม 9 สถานี) · บท 30 (entry point, path:line)


## 2. เข้าใจก่อนลงมือ
### 2.1 คำสั่งเดียว แต่ทำงานใน 2 process

|  | process ที่ 1: `hermes chat` (client) | process ที่ 2: gateway |
|---|---|---|
| ใครเริ่ม | คุณ ผ่าน `docker compose exec` (เกิดแล้วจบ) | s6 ตอนบูต (บท 18, 21) อยู่ตลอด |
| โค้ดหลัก | `cli.py` `HermesCLI` + `hermes_cli/gateway_agent.py` `GatewayAgent` | `gateway/` (`GatewayRunner`, `SessionAuthority`) + `agent/` (`AIAgent`) |
| เรียก model ไหม | **ไม่** (docstring บรรทัด 5: "The CLI process never builds an agent, never runs a tool and never writes state.db") | ใช่ ใน thread `hermes-gateway_1` |
| เขียน log | `cli: CLI cleanup ...` | `tui_gateway.ws`, `gateway.run`, `agent.*` (ทุกบรรทัดที่บท 24 ตามรอย) |
| หลักฐานในบทนี้ | คอลัมน์ `client` ของ whereis.py | `pid=` ใน trace-stacks.txt = เลขของ `pgrep` |
**มี `run_conversation` สองตัวที่ชื่อเหมือนกันตั้งใจ:** `GatewayAgent.run_conversation()` (`hermes_cli/gateway_agent.py:763`) ทำหน้าตาเหมือน `AIAgent` เพื่อให้ `HermesCLI` ใช้ได้โดยไม่ต้องแก้ แต่ข้างในแค่ส่ง `prompt.submit` แล้วรอ event (docstring `:1-9`) ส่วนตัวจริงคือ `AIAgent.run_conversation()` → `agent/conversation_loop.py:1820`
### 2.2 เส้นทางเต็มจาก call stack จริง
```text
[client: process ของ hermes chat]
/opt/hermes/bin/hermes (shim)            docker/hermes-exec-shim.sh:87   s6-setuidgid hermes
└ /opt/hermes/.venv/bin/hermes (bash)    scripts/build/launchers.py:87   python -P -c "... main()"
└ main()                               hermes_cli/main.py:3206
└ _try_fast_chat_launch()            hermes_cli/main.py:2844  (ไม่สร้าง parser ทั้ง 40 ตัว)
  └ cmd_chat()                       hermes_cli/main.py:1473
    └ cli.main()                     cli.py:1691 → _run_single_query_mode  cli_single_query.py:473
      └ HermesCLI.chat()             hermes_cli/cli_chat_turn_mixin.py:210
        └ _init_agent() → GatewayAgent   cli_agent_setup_mixin.py:641
        └ GatewayAgent.run_conversation  gateway_agent.py:763 → connection.call("prompt.submit") :794
             │ websocket 127.0.0.1 (ticket จาก gateway.sock บท 27)
[gateway process, MainThread]            ▼
tui_gateway/ws.py:439 handle_ws → :408 authority_connection.dispatch
gateway/session_controls.py:847 AuthorityConnection.submit
gateway/session_authority.py:737 SessionAuthority.submit      → receipt (รับเข้าคิว)
SessionAuthority._drain :1413 → _execute_claimed :1373
session_finite.py:71 execute_finite_admission → session_ingress.py:299 execute_admission
run_inbound.py:1354 _handle_message
  run_turn.py:167 _handle_message_with_agent      ★ log "inbound message" (:171)
[gateway process, thread hermes-gateway_1]
turn_executor.py:133 _work → run_turn_runner.py:1328 run_sync
session_cli_turn.py:232 run_classic_cli_turn
run_turn_runner.py:1087 _run_conversation_with_approval
  agent/turn_facade.py:41 AIAgent.run_conversation
    agent/conversation_loop.py:1820 run_conversation   ★ agent loop (บท 32 ขึ้นไป)
[กลับ MainThread]
run_turn_persistence.py:163                               ★ log "response ready"
session_settlement_recovery.py:95 _publish_completion → session_events.py:75 publish("message.complete")
```
### 2.3 แก้ข้อสังเกตของบท 27
บท 27 เขียนว่า `prompt.submit` วิ่ง `tui_gateway/methods_prompt.py:856` → `tui_gateway/prompt_turn.py` → `run_conversation()` และยังไม่ยืนยันว่าใครเขียน `inbound message` · **ผลจากบทนี้:** ใน container ของเรา websocket มี **session authority** (`_authority_connection()` `tui_gateway/ws.py:384` คืนค่าไม่ใช่ None) คำขอจึงไปที่ `authority_connection.dispatch()` (`:408`) แล้วเข้าทางเดียวกับข้อความจาก messaging platform (`GatewayRunner._handle_message`) ส่วน `methods_prompt.py` / `prompt_turn.py` เป็นทางของ `server.dispatch` ที่ใช้เมื่อไม่มี authority (`:406-407`) และไม่ปรากฏใน stack (ขั้นที่ 21-22) · docs `website/docs/developer-guide/gateway-local-sessions.md` บรรทัด 8-10 ก็บอกตรงกันว่า gateway สร้าง session แบบ local โดย "without starting tui_gateway's separate agent runtime" · หน้าเว็บและ notes ของบท 27 ถูกแก้ให้ชี้มาที่บทนี้แล้ว
**ทำไม `platform=local` แต่ `platform=cli`:** log `inbound message` บอก platform ของ**ทางเข้า** (`Platform.LOCAL` = client ในเครื่อง) ส่วน `conversation turn` บอก platform ของ**นโยบาย session**: `source=oneshot` ถูกแปลงเป็น `cli` (docs `gateway-local-sessions.md` หัวข้อ Deliberately limited compatibility)
### 2.4 เครื่องมือใหม่: compose override และไฟล์ .pth
**compose override**: `docker compose -f compose.yaml -f compose.trace.yaml ...` รวมสองไฟล์ ค่าเดี่ยวไฟล์หลังชนะ รายการ (เช่น `volumes`) ต่อท้าย ใช้เพิ่มของชั่วคราวโดยไม่แตะไฟล์หลัก · **.pth**: ไฟล์ใน site-packages ที่ `site.addsitedir()` อ่าน บรรทัด `import ...` จะถูกรัน launcher ของ Hermes เรียก `addsitedir` ทุกครั้ง (`scripts/build/launchers.py:87`) ตัวจับจึงเข้าไปอยู่ในทุก process Python ของ Hermes · **monkeypatch**: สลับ `logging.Logger.handle` เป็นฟังก์ชันของเราแล้วเรียกตัวเดิมต่อ (Hermes ทำงานเหมือนเดิม)


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/31-cli-to-loop.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b39`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **CMD (cmd.exe) → shim /opt/hermes/bin/hermes (sh)** (docker compose exec → shim): `Dockerfile:541` PATH · `docker/hermes-exec-shim.sh:87`
   - ▶ ข้อมูลเข้า:
      ```text
      docker compose exec hermes hermes chat -q "..." --oneshot
      ```
   - ◀ ข้อมูลออก:
      ```text
      shim รันเป็น user hermes
      ```
2. **shim /opt/hermes/bin/hermes (sh) → launcher /opt/hermes/.venv/bin/hermes (bash)** (exec launcher): `scripts/build/launchers.py:25-87`
   - ▶ ข้อมูลเข้า:
      ```text
      shim exec ไฟล์ /opt/hermes/.venv/bin/hermes
      ```
   - ◀ ข้อมูลออก:
      ```text
      python -P -c '... from hermes_cli.main import main; main()'
      ```
3. **launcher /opt/hermes/.venv/bin/hermes (bash) → hermes chat (HermesCLI + GatewayAgent)** (Python → main() → cmd_chat → HermesCLI): process ของ hermes chat เป็นแค่ client: สร้างหน้าจอ แล้วส่งงานให้ gateway ผ่าน websocket · *เปรียบเทียบ:* พนักงานรับออเดอร์
   - ▶ ข้อมูลเข้า:
      ```text
      argv: chat -q "..." --oneshot
      ```
   - ◀ ข้อมูลออก:
      ```text
      HermesCLI ที่มี GatewayAgent (ไม่มี AIAgent ใน process นี้)
      ```
4. **hermes chat (HermesCLI + GatewayAgent) → tui_gateway/ws.py handle_ws (websocket)** (JSON-RPC: session.create + prompt.submit): `hermes_cli/gateway_agent.py:794`, `hermes_cli/gateway_client.py:230`
   - ▶ ข้อมูลเข้า:
      ```text
      ข้อความของคุณ
      ```
   - ◀ ข้อมูลออก:
      ```text
      frame JSON-RPC prompt.submit บน websocket 127.0.0.1
      ```
5. **tui_gateway/ws.py handle_ws (websocket) → SessionAuthority (คิวรับงาน)** (authority รับเข้าคิว (receipt)): ตอบรับก่อน ทำทีหลัง: ถ้า client หลุด งานยังเดินต่อ · *เปรียบเทียบ:* บัตรคิว
   - ▶ ข้อมูลเข้า:
      ```text
      prompt.submit
      ```
   - ◀ ข้อมูลออก:
      ```text
      receipt + งานในคิวของ session
      ```
6. **SessionAuthority (คิวรับงาน) → GatewayRunner._handle_message_with_agent** (drain → _handle_message_with_agent): `gateway/run_turn.py:171`
   - ▶ ข้อมูลเข้า:
      ```text
      งานในคิว
      ```
   - ◀ ข้อมูลออก:
      ```text
      log inbound message (gateway.run)
      ```
7. **GatewayRunner._handle_message_with_agent → thread hermes-gateway_1** (ส่งเข้า thread hermes-gateway_1): `gateway/turn_executor.py:139`, `gateway/session_cli_turn.py:244`
   - ▶ ข้อมูลเข้า:
      ```text
      MessageEvent
      ```
   - ◀ ข้อมูลออก:
      ```text
      งานใน thread hermes-gateway_1
      ```
8. **thread hermes-gateway_1 → AIAgent.run_conversation (agent loop)** (AIAgent.run_conversation): `agent/conversation_loop.py:1820`
   - ▶ ข้อมูลเข้า:
      ```text
      ประวัติ 0 + ข้อความ
      ```
   - ◀ ข้อมูลออก:
      ```text
      log conversation turn (platform=cli)
      ```
9. **AIAgent.run_conversation (agent loop) → Anthropic API (/v1/messages)** (POST /v1/messages): บท 23-24
   - ▶ ข้อมูลเข้า:
      ```text
      system + tools + messages
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำตอบของ model
      ```
10. **Anthropic API (/v1/messages) → hermes chat (HermesCLI + GatewayAgent)** (response ready → message.complete กลับทาง ws): `gateway/run_turn_persistence.py:163`, `gateway/session_events.py:75`
   - ▶ ข้อมูลเข้า:
      ```text
      ผลของ turn
      ```
   - ◀ ข้อมูลออก:
      ```text
      log response ready → event message.complete → คำตอบในจอ CMD
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `session.create` | JSON-RPC request | สร้างห้อง: `source` (`oneshot`), `cwd`, `request_id` | client (`gateway_chat.py:246`) | SessionAuthority | websocket 127.0.0.1 | - |
| `prompt.submit` | JSON-RPC request | `session_id`, `submission_id`, `text`, `finite` | client (`gateway_agent.py:794`) | `AuthorityConnection.submit` | websocket | - |
| receipt | JSON-RPC result | `admission_id` = รับเข้าคิวแล้ว (ยังไม่ใช่คำตอบ) | SessionAuthority | client | websocket | - |
| event | JSON-RPC notification `method: event` | `type` (`message.start`, `message.delta`, `message.complete` ...), `session_id`, `payload` | gateway (`session_events.py:75`) | GatewayAgent (`_dispatch`) | websocket | - |
| log `inbound message` | บรรทัด log | platform, user/chat แบบ hash, `msg_len` | `gateway/run_turn.py:171` | คุณ (`hermes logs`) | `/opt/data/logs/agent.log` | `hermes-data\logs\agent.log` |
| `trace-stacks.txt` | ข้อความ: หัว `=====` + traceback | pid, thread, logger, stack | `zz_trace_hook.py` | `stacks.py`, findstr | `/opt/data/trace-stacks.txt` | `hermes-data\trace-stacks.txt` (ลบขั้นที่ 25) |
| `compose.trace.yaml` | YAML (compose override) | mount สองไฟล์เข้า site-packages แบบ `:ro` | คุณ | docker compose (`-f`) | - | `hermes-docker\compose.trace.yaml` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `docker/hermes-exec-shim.sh:87`, `scripts/build/launchers.py:25-87`
- `hermes_cli/main.py:3206`, `:2844`, `:1473`, `cli.py:1691`, `hermes_cli/cli_chat_turn_mixin.py:210`
- `hermes_cli/gateway_agent.py:5`, `:763`, `:794`, `hermes_cli/gateway_chat.py:246`, `hermes_cli/gateway_client.py:230`
- `tui_gateway/ws.py:384`, `:406-408`, `gateway/session_controls.py:847`, `gateway/session_authority.py:737`, `:1413`
- `gateway/run_inbound.py:1354`, `gateway/run_turn.py:171`, `gateway/session_cli_turn.py:232`, `gateway/run_turn_persistence.py:163`
- `agent/turn_facade.py:41`, `agent/conversation_loop.py:1820`
- docs `website/docs/developer-guide/gateway-local-sessions.md`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว · กล่อง 1-25 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `lab31\whereis.py`, `lab31\trace\zz_trace_hook.py`, `lab31\trace\zz_trace.pth`, `compose.trace.yaml`, `lab31\stacks.py` · **กล่อง 17 เรียก Claude จริง 1 ครั้ง** · ต้องทำบท 30 ก่อน (รู้จัก entry point และ path:line)

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทั้งบทเกือบทุกกล่องทำกับ Hermes ตัวจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```
4. **อธิบาย:** `cd /d` = เปลี่ยนโฟลเดอร์และไดรฟ์ (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (บท 20)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 2: ให้ CMD แสดง UTF-8

1. **ทำไปเพื่ออะไร:** ให้ `☤`, `─`, `⚠` และภาษาไทยในผลแสดงถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```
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
4. **อธิบาย:** บท 11 · ถ้าวิ่งอยู่แล้วไม่ทำอะไร · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** `Running` หรือ `Started` (ถ้า Started รอราว 30 วินาที)
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรงกับ compose.yaml อยู่แล้ว): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: คำว่า hermes ใน container คือไฟล์ไหน 📋

1. **ทำไปเพื่ออะไร:** ก้าวแรกของเส้นทาง: shell หาโปรแกรมจาก PATH
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes sh -c "command -v hermes"
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันใน container ที่วิ่งอยู่ (บท 15) · คำสั่งที่ไม่ใช่ `hermes` ไม่ผ่าน shim รันเป็น root แต่แค่อ่าน · `sh -c "..."` = ให้ shell ใน container รันข้อความในเครื่องหมายคำพูด · `command -v hermes` = ถามว่าคำว่า hermes จะรันไฟล์ไหน (หาตาม PATH) · `Dockerfile:541` ตั้ง `PATH=/opt/hermes/bin:/opt/hermes/.venv/bin:...` → `/opt/hermes/bin` มาก่อน จึงเจอ shim ก่อน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   /opt/hermes/bin/hermes
   ```
   - 1. 👀 สังเกต `/opt/hermes/bin/hermes`: shim ของบท 22 ไม่ใช่ Hermes ตัวจริง
   📋 แปะผลนี้
6. **ถ้า error:** ว่างเปล่า = พิมพ์ `"` ไม่ครบ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → sh -c → PATH = /opt/hermes/bin:/opt/hermes/.venv/bin:...
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` → project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → sh -c** (เริ่ม process เป็น root): ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim (บท 22)
   - ④ **sh -c → PATH = /opt/hermes/bin:/opt/hermes/.venv/bin:...** (ไล่หาตาม PATH ทีละโฟลเดอร์): Dockerfile:541
   - ⑤ **PATH = /opt/hermes/bin:/opt/hermes/.venv/bin:... → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 5: ชั้นที่ 1: shim

1. **ทำไปเพื่ออะไร:** ยืนยันว่าไฟล์แรกเป็น shell script ที่บท 22 อ่านแล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes head -n 3 /opt/hermes/bin/hermes
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันใน container ที่วิ่งอยู่ (บท 15) · คำสั่งที่ไม่ใช่ `hermes` ไม่ผ่าน shim รันเป็น root แต่แค่อ่าน · `head -n 3` = แสดง 3 บรรทัดแรก · `#!/bin/sh` = ไฟล์นี้ให้ `sh` รัน (ไม่ใช่ Python) · ถ้าคนเรียกเป็น root shim สลับเป็น user hermes ด้วย `s6-setuidgid` แล้ว `exec` ไฟล์ถัดไป `/opt/hermes/.venv/bin/hermes` (`docker/hermes-exec-shim.sh:43`, `:87`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   #!/bin/sh
   # shellcheck shell=sh
   # /opt/hermes/bin/hermes — `docker exec` privilege-drop shim.
   ```
6. **ถ้า error:** `No such file` = แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → head -n 3 → shim /opt/hermes/bin/hermes (sh)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` → project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → head -n 3** (เริ่ม process เป็น root): ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim (บท 22)
   - ④ **head -n 3 → shim /opt/hermes/bin/hermes (sh)** (อ่าน 3 บรรทัดแรก): docker/hermes-exec-shim.sh (COPY ไปเป็น /opt/hermes/bin/hermes ที่ Dockerfile:527)
   - ⑤ **shim /opt/hermes/bin/hermes (sh) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 6: ชั้นที่ 2: launcher ที่เรียก Python 📋

1. **ทำไปเพื่ออะไร:** เห็นบรรทัดที่เปลี่ยนจาก shell เป็น Python และชี้ไปที่ `main()`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes tail -n 1 /opt/hermes/.venv/bin/hermes
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันใน container ที่วิ่งอยู่ (บท 15) · คำสั่งที่ไม่ใช่ `hermes` ไม่ผ่าน shim รันเป็น root แต่แค่อ่าน · `tail -n 1` = บรรทัดสุดท้าย · ไฟล์นี้เป็น **bash** ที่ build สร้างจาก `scripts/build/launchers.py` (ไม่ใช่ตัวที่ pip สร้างตามปกติ) · ก่อนบรรทัดนี้มันล้าง `PYTHONPATH` แล้วตั้งใหม่เป็น `/opt/hermes:<site-packages>` · `exec "$PYTHON" -P -c '...'` = แทนตัวเองด้วย Python แล้วรันโค้ดสั้น ๆ: `site.addsitedir(...)` (โหลดไฟล์ `.pth` ใน site-packages: ขั้นที่ 12 ใช้ช่องนี้) → `from hermes_cli.main import main` → `main()` = ตรงกับ entry point ในบท 30 (`pyproject.toml:607`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดเดียวยาว เครื่องหมาย `'"'"'` คือการใส่ `'` ใน bash
   ```text
   exec "$PYTHON" -P -c 'import os, site, sys; sys.argv[0]='"'"'hermes'"'"'; site.addsitedir(os.environ['"'"'HERMES_SITE'"'"']); from hermes_cli.main import main; sys.exit(main())' "$@"
   ```
   - 1. 👀 สังเกต `site.addsitedir`: โหลดไฟล์ .pth ใน site-packages ทุกครั้งที่เริ่ม
   - 2. 👀 สังเกต `from hermes_cli.main import main`: ปลายทางของชั้นนี้ = main()
   📋 แปะผลนี้
6. **ถ้า error:** `No such file` = แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → tail -n 1 → launcher /opt/hermes/.venv/bin/hermes (bash)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` → project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → tail -n 1** (เริ่ม process เป็น root): ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim (บท 22)
   - ④ **tail -n 1 → launcher /opt/hermes/.venv/bin/hermes (bash)** (อ่านบรรทัดสุดท้าย): คำว่า hermes ผ่าน 3 ชั้นก่อนถึงโค้ด: shim (สลับ user) → launcher (เตรียม Python) → main() ใน hermes_cli/main.py · *เปรียบเทียบ:* เหมือนเข้าตึกที่มียามหน้าตึก พนักงานต้อนรับ แล้วค่อยถึงห้องประชุม
   - ⑤ **launcher /opt/hermes/.venv/bin/hermes (bash) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 7: หา process ของ gateway 📋

1. **ทำไปเพื่ออะไร:** จดเลข process ที่รัน agent loop จริง ไว้เทียบกับ call stack
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes pgrep -u hermes -f "gateway run"
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันใน container ที่วิ่งอยู่ (บท 15) · คำสั่งที่ไม่ใช่ `hermes` ไม่ผ่าน shim รันเป็น root แต่แค่อ่าน · `pgrep` = หาเลข process (PID) · `-u hermes` = เฉพาะของ user hermes · `-f "gateway run"` = เทียบกับบรรทัดคำสั่งทั้งบรรทัด (process นี้รันผ่าน launcher จึงขึ้นต้นด้วย `/opt/hermes/.venv/bin/python -P -c ...` และลงท้าย `gateway run`) · s6 เปิดไว้ตั้งแต่บูต (บท 18, 21) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ตัวเลขหนึ่งตัว ของคุณอาจต่างจากตัวอย่าง
   ```text
   176
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ว่างเปล่า + exit 1 = gateway ไม่รัน ดู `docker compose logs --tail 30 hermes`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → pgrep → gateway process (pid 173, user hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` → project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → pgrep** (เริ่ม process เป็น root): ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim (บท 22)
   - ④ **pgrep → gateway process (pid 173, user hermes)** (หา process ที่บรรทัดคำสั่งมี gateway run): user hermes, เริ่มโดย s6 ตอนบูต
   - ⑤ **gateway process (pid 173, user hermes) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 8: สร้างโฟลเดอร์ lab31\trace

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ของบทนี้ (trace = ตัวจับ stack)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab31\trace
   ```
4. **อธิบาย:** `mkdir` สร้างโฟลเดอร์ซ้อนได้ในครั้งเดียว (`lab31` และ `lab31\trace`) · เปลี่ยนอะไร: มีสองโฟลเดอร์ใหม่ใน `hermes-docker`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab31\trace already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab31`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 9: เขียน whereis.py

1. **ทำไปเพื่ออะไร:** สคริปต์ที่ถาม Python เองว่า 16 ฟังก์ชันบนเส้นทางอยู่ไฟล์ไหน บรรทัดไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab31\whereis.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab31\whereis.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # whereis.py: หาว่าฟังก์ชันบนเส้นทาง "hermes chat" อยู่ไฟล์ไหน บรรทัดไหน ใน container (บท 31)
   # รันจาก CMD: docker compose exec -T hermes python3 - < lab31\whereis.py
   import importlib, inspect, sys

   sys.path.insert(0, "/opt/hermes")  # โค้ดของ Hermes ใน image (= upstream ที่ปักหมุด)

   PATH = [
       # (ใครรัน, "module:ชื่อ")
       ("client", "hermes_cli.main:main"),
       ("client", "hermes_cli.main:_try_fast_chat_launch"),
       ("client", "hermes_cli.main:cmd_chat"),
       ("client", "cli:main"),
       ("client", "hermes_cli.cli_single_query:_run_single_query_mode"),
       ("client", "hermes_cli.cli_chat_turn_mixin:CLIChatTurnMixin.chat"),
       ("client", "hermes_cli.gateway_agent:GatewayAgent.run_conversation"),
       ("client", "hermes_cli.gateway_client:GatewayClient.rpc"),
       ("gateway", "tui_gateway.ws:handle_ws"),
       ("gateway", "gateway.session_controls:AuthorityConnection.submit"),
       ("gateway", "gateway.session_authority:SessionAuthority.submit"),
       ("gateway", "gateway.run_inbound:GatewayInboundMixin._handle_message"),
       ("gateway", "gateway.run_turn:GatewayTurnMixin._handle_message_with_agent"),
       ("gateway", "gateway.session_cli_turn:run_classic_cli_turn"),
       ("agent", "run_agent:AIAgent"),
       ("agent", "agent.conversation_loop:run_conversation"),
   ]

   for who, ref in PATH:
       mod_name, _, attr = ref.partition(":")
       try:
           obj = importlib.import_module(mod_name)
           for part in attr.split("."):
               obj = getattr(obj, part)
           obj = inspect.unwrap(obj)
           path = inspect.getsourcefile(obj).replace("/opt/hermes/", "")
           line = inspect.getsourcelines(obj)[1]
           print(f"{who:8} {ref:62} {path}:{line}")
       except Exception as e:  # ชื่อผิดหรือ import ไม่ได้: บอกแล้วไปต่อ
           print(f"{who:8} {ref:62} ?? {type(e).__name__}: {e}")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# whereis.py ...` | คอมเมนต์: ไฟล์นี้ทำอะไร รันยังไง | รูปแบบเดียวกับ codemap.py บท 30 |
   | 3 | `import importlib, inspect, sys` | `importlib` = โหลด module จากชื่อที่เป็นข้อความ · `inspect` = ถาม Python ว่าฟังก์ชันนี้อยู่ไฟล์ไหน บรรทัดไหน | ใช้ Python ของ image |
   | 5 | `sys.path.insert(0, "/opt/hermes")` | ให้ Python หา module ของ Hermes ใน `/opt/hermes` ก่อนที่อื่น | launcher ของ Hermes ก็ตั้ง `PYTHONPATH=/opt/hermes:...` แบบเดียวกัน (ขั้นที่ 6) |
   | 7-25 | `PATH = [ ... ]` | รายชื่อ 16 จุดบนเส้นทาง เรียงตามลำดับที่ข้อความวิ่ง: client → gateway → agent | ทุกชื่อมาจาก call stack จริง (หัวข้อ 2.2) |
   | 27-36 | `for who, ref in PATH:` | แยก `module:ชื่อ` → import module → ไล่ `getattr` ทีละท่อน (เช่น class แล้ว method) → `getsourcefile` + `getsourcelines` ได้ path และบรรทัดแรกของ def | import = โหลดโค้ดเข้าหน่วยความจำเฉย ๆ ไม่ได้เริ่ม Hermes ตัวใหม่ |
   | 37-38 | `except Exception as e:` | ถ้าชื่อผิดหรือ import ไม่ได้ พิมพ์ `??` พร้อมเหตุผล แล้วไปบรรทัดต่อไป | ใช้ตรวจว่าพิมพ์ชื่อถูกไหม |

4. **อธิบาย:** วางโค้ดด้านล่างทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab31\whereis.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab31\whereis.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab31\whereis.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab31\whereis.py** (คุณวางโค้ดแล้ว Save): VS Code → lab31\whereis.py

#### ขั้นที่ 10: รัน whereis.py 📋

1. **ทำไปเพื่ออะไร:** ได้แผนที่ 16 จุดของเส้นทาง พร้อม path:line จากโค้ดที่รันอยู่จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes python3 - < lab31\whereis.py
   ```
4. **อธิบาย:** เหมือน codemap.py ในบท 30 (`-T` + `python3 -` + `<`) · คอลัมน์แรกบอกว่าจุดนั้นรันใน process ไหน: `client` = process ของ `hermes chat` ที่คุณพิมพ์ (เกิดแล้วจบ) · `gateway` / `agent` = ใน process ของ gateway (ขั้นที่ 7) · เลขบรรทัดคือบรรทัด `def`/`class` · เปลี่ยนอะไร: ไม่เปลี่ยน (import อย่างเดียว ไม่เริ่ม Hermes ใหม่)
5. **ผลที่ควรเห็น:** 16 บรรทัด ไม่มี `??` · ใช้เวลาราว 5 วินาที (import module ใหญ่)
   ```text
   client   hermes_cli.main:main                                           hermes_cli/main.py:3206
   client   hermes_cli.main:_try_fast_chat_launch                          hermes_cli/main.py:2844
   client   hermes_cli.main:cmd_chat                                       hermes_cli/main.py:1473
   client   cli:main                                                       cli.py:1691
   client   hermes_cli.cli_single_query:_run_single_query_mode             hermes_cli/cli_single_query.py:473
   client   hermes_cli.cli_chat_turn_mixin:CLIChatTurnMixin.chat           hermes_cli/cli_chat_turn_mixin.py:210
   client   hermes_cli.gateway_agent:GatewayAgent.run_conversation         hermes_cli/gateway_agent.py:763
   client   hermes_cli.gateway_client:GatewayClient.rpc                    hermes_cli/gateway_client.py:230
   gateway  tui_gateway.ws:handle_ws                                       tui_gateway/ws.py:439
   gateway  gateway.session_controls:AuthorityConnection.submit            gateway/session_controls.py:847
   gateway  gateway.session_authority:SessionAuthority.submit              gateway/session_authority.py:737
   gateway  gateway.run_inbound:GatewayInboundMixin._handle_message        gateway/run_inbound.py:1354
   gateway  gateway.run_turn:GatewayTurnMixin._handle_message_with_agent   gateway/run_turn.py:167
   gateway  gateway.session_cli_turn:run_classic_cli_turn                  gateway/session_cli_turn.py:232
   agent    run_agent:AIAgent                                              run_agent.py:216
   agent    agent.conversation_loop:run_conversation                       agent/conversation_loop.py:1820
   ```
   - 1. 👀 สังเกต `hermes_cli/gateway_agent.py:763`: run_conversation ของ client: ไม่เรียก model
   - 2. 👀 สังเกต `gateway/run_turn.py:167`: ฟังก์ชันที่เขียน log inbound message
   - 3. 👀 สังเกต `agent/conversation_loop.py:1820`: agent loop ตัวจริง
   📋 แปะผลนี้
6. **ถ้า error:** มี `??` = พิมพ์ชื่อใน PATH ผิด เทียบกับขั้นที่ 9 · `the input device is not a TTY` = ลืม `-T`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab31\whereis.py → docker compose (CLI) → Docker Engine (WSL2) → python3 ใน container (root) → /opt/hermes (โค้ดใน image)
   - ① **CMD (cmd.exe) → lab31\whereis.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab31\whereis.py
   - ② **lab31\whereis.py → docker compose (CLI)** (compose รับ stdin): lab31\whereis.py → docker compose (CLI)
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (exec ไม่มี TTY): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ④ **Docker Engine (WSL2) → python3 ใน container (root)** (python3 อ่านโปรแกรมจาก stdin): Docker Engine (WSL2) → python3 ใน container (root)
   - ⑤ **python3 ใน container (root) → /opt/hermes (โค้ดใน image)** (import แล้วถามตำแหน่ง): Python รู้อยู่แล้วว่าทุกฟังก์ชันมาจากไฟล์ไหนบรรทัดไหน เราแค่ถามมัน แทนที่จะค้นด้วยตา · *เปรียบเทียบ:* เหมือนถามบรรณารักษ์ว่าหนังสือเล่มนี้อยู่ชั้นไหน
   - ⑥ **/opt/hermes (โค้ดใน image) → CMD (cmd.exe)** (ตาราง 16 จุดกลับมาที่จอ): /opt/hermes (โค้ดใน image) → CMD (cmd.exe)

#### ขั้นที่ 11: เขียนตัวจับ call stack

1. **ทำไปเพื่ออะไร:** โค้ดที่บันทึกว่า "ใครเรียกใคร" ตอน Hermes เขียน log บรรทัดสำคัญ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab31\trace\zz_trace_hook.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab31\trace\zz_trace_hook.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # zz_trace_hook.py: จับ call stack ตอน Hermes เขียน log บรรทัดที่เราสนใจ (บท 31)
   # ถูกโหลดโดย zz_trace.pth ทุกครั้งที่ Python ของ Hermes เริ่ม (เฉพาะตอนใช้ compose.trace.yaml)
   # เขียนผลที่ /opt/data/trace-stacks.txt = D:\hermes-learn\hermes-data\trace-stacks.txt
   import logging
   import os
   import threading
   import traceback

   KEYS = (
       "ws accepted",         # hermes chat ต่อสายเข้า gateway (tui_gateway.ws)
       "inbound message",     # gateway รับงาน (gateway.run)
       "conversation turn",   # agent loop เริ่ม turn (agent.turn_context)
       "API call #",          # เรียก model แต่ละรอบ (agent.conversation_loop)
       "Turn ended",          # agent loop จบ turn
       "response ready",      # gateway ได้คำตอบ (gateway.run)
       "Sending response",    # ส่งคำตอบกลับทาง platform Local
   )
   OUT = "/opt/data/trace-stacks.txt"
   _original_handle = logging.Logger.handle


   def _handle(self, record):
       try:
           message = record.getMessage()
           if any(key in message for key in KEYS):
               stack = "".join(traceback.format_stack()[:-1])
               with open(OUT, "a", encoding="utf-8") as f:
                   f.write(f"===== pid={os.getpid()} thread={threading.current_thread().name} "
                           f"logger={record.name} msg={message[:100]}\n{stack}")
       except Exception:
           pass  # ตัวจับ stack ต้องไม่ทำให้ Hermes ล้ม
       return _original_handle(self, record)


   logging.Logger.handle = _handle
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# zz_trace_hook.py ...` | คอมเมนต์: ใครโหลด และเขียนผลไปที่ไหน | `/opt/data` = `hermes-data` บน D: |
   | 4-7 | `import logging / os / threading / traceback` | `logging` = ระบบ log ที่ Hermes ใช้ (บท 24) · `traceback` = อ่าน call stack ปัจจุบัน · `os.getpid()` = เลข process · `threading` = ชื่อ thread | Python มาตรฐาน |
   | 9-17 | `KEYS = ( ... )` | ข้อความ 7 แบบที่เราสนใจ ตรงกับบรรทัด log ของบท 24 | `inbound message` = `gateway/run_turn.py:171`, `response ready` = `gateway/run_turn_persistence.py:163` |
   | 19 | `_original_handle = logging.Logger.handle` | เก็บฟังก์ชันเดิมของ logging ไว้ก่อน | ต้องเรียกตัวเดิมต่อ ไม่งั้น log หาย |
   | 22-32 | `def _handle(self, record):` | ทุกครั้งที่มีใครเขียน log: ถ้าข้อความมีคำใน KEYS ให้เขียนหัว `=====` (pid, thread, ชื่อ logger, ข้อความ 100 ตัวแรก) + stack ทั้งก้อนต่อท้ายไฟล์ แล้วส่งต่อให้ตัวเดิม | อ่านอย่างเดียวต่อ Hermes: ไม่แก้ข้อความ ไม่เปลี่ยนการทำงาน · `except: pass` กันไม่ให้ตัวจับทำ Hermes ล้ม |
   | 35 | `logging.Logger.handle = _handle` | สลับฟังก์ชันของ logging เป็นตัวของเรา (monkeypatch) | มีผลกับทุก logger ใน process นั้น |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · ชื่อขึ้นต้น `zz_` เพื่อให้ไม่ชนชื่อ module อื่น · เปลี่ยนอะไร: มีไฟล์ใหม่ (ยังไม่มีผลกับ Hermes จนกว่าขั้นที่ 15)
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: `del lab31\trace\zz_trace_hook.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab31\trace\zz_trace_hook.py + zz_trace.pth
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab31\trace\zz_trace_hook.py + zz_trace.pth** (คุณวางโค้ดแล้ว Save): call stack = รายชื่อฟังก์ชันที่ซ้อนกันอยู่ ณ วินาทีนั้น จากตัวนอกสุดถึงตัวในสุด ทำให้เห็นเส้นทางจริงโดยไม่ต้องเดา · *เปรียบเทียบ:* เหมือนรายชื่อคนที่ส่งต่อพัสดุกันมาจนถึงมือคุณ

#### ขั้นที่ 12: เขียนไฟล์ .pth ที่สั่งให้โหลดตัวจับ

1. **ทำไปเพื่ออะไร:** ไฟล์หนึ่งบรรทัดที่ทำให้ Python ของ Hermes import ตัวจับทุกครั้งที่เริ่ม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab31\trace\zz_trace.pth
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab31\trace\zz_trace.pth` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```text
   import zz_trace_hook
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1 | `import zz_trace_hook` | ให้ Python โหลดไฟล์ `zz_trace_hook.py` ที่อยู่ในโฟลเดอร์เดียวกัน | ช่องนี้มีเพราะ launcher เรียก `site.addsitedir()` (`scripts/build/launchers.py:87`) |

4. **อธิบาย:** วาง 1 บรรทัดแล้ว Ctrl+S · ไฟล์ `.pth` ใน site-packages: บรรทัดที่ขึ้นต้นด้วย `import` จะถูกรันตอน `site.addsitedir()` (ขั้นที่ 6) จึงมีผลกับ**ทุก** process Python ของ Hermes รวม gateway · เปลี่ยนอะไร: มีไฟล์ใหม่
5. **ผลที่ควรเห็น:** 
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** VS Code เติมบรรทัดว่างท้ายไฟล์ = ไม่เป็นไร · undo: `del lab31\trace\zz_trace.pth`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab31\trace\zz_trace_hook.py + zz_trace.pth
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab31\trace\zz_trace_hook.py + zz_trace.pth** (คุณวาง 1 บรรทัดแล้ว Save): VS Code → lab31\trace\zz_trace_hook.py + zz_trace.pth

#### ขั้นที่ 13: เขียน compose.trace.yaml (แผ่นใสทับ compose.yaml)

1. **ทำไปเพื่ออะไร:** เอาสองไฟล์เข้า container ชั่วคราว โดยไม่แก้ compose.yaml v4
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code compose.trace.yaml
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\compose.trace.yaml` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```yaml
   # compose.trace.yaml: ส่วนเสริมชั่วคราวสำหรับบท 31 (ใช้คู่กับ compose.yaml)
   # เปิด:  docker compose -f compose.yaml -f compose.trace.yaml up -d
   # ปิด:  docker compose up -d   (ไม่มีไฟล์นี้ = Recreate กลับเป็นแบบเดิม)
   services:
     hermes:
       volumes:
         - ./lab31/trace/zz_trace_hook.py:/opt/hermes/.venv/lib/python3.14/site-packages/zz_trace_hook.py:ro
         - ./lab31/trace/zz_trace.pth:/opt/hermes/.venv/lib/python3.14/site-packages/zz_trace.pth:ro
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# compose.trace.yaml ...` | คอมเมนต์: ใช้คู่กับ compose.yaml วิธีเปิดและปิด | ไม่แก้ compose.yaml v4 |
   | 4-5 | `services: / hermes:` | เพิ่มของให้ service ชื่อเดียวกับใน compose.yaml | compose รวมสองไฟล์เป็นแบบเดียว (merge) |
   | 6 | `volumes:` | รายการ mount ของไฟล์นี้ถูก**ต่อท้าย**รายการเดิม (bind ของ hermes-data ยังอยู่) | ตรวจด้วย `config` ขั้นที่ 14 |
   | 7-8 | `- ./lab31/trace/...:/opt/hermes/.venv/lib/python3.14/site-packages/...:ro` | bind mount ทีละไฟล์ จาก `hermes-docker\lab31\trace` ไปวางใน site-packages ของ Python ใน container · `:ro` = container แก้ไฟล์ไม่ได้ | launcher เรียก `site.addsitedir(HERMES_SITE)` ซึ่งรันไฟล์ `.pth` ทุกไฟล์ในโฟลเดอร์นี้ตอนเริ่ม (`scripts/build/launchers.py:87`) |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · ไฟล์อยู่ข้าง `compose.yaml` (ไม่ใช่ใน lab31) · **compose override** = ไฟล์ที่สองที่ compose เอามารวมกับไฟล์แรกเมื่อใส่ `-f` สองตัว · เปลี่ยนอะไร: มีไฟล์ใหม่ (ไม่มีผลจนกว่าจะใช้ `-f`)
5. **ผลที่ควรเห็น:** 
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** ย่อหน้าเป็น tab = YAML พัง ใช้ช่องว่างเท่านั้น (บท 11) · undo: `del compose.trace.yaml`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-docker\compose.trace.yaml
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-docker\compose.trace.yaml** (คุณวางโค้ดแล้ว Save): ไม่แตะ compose.yaml ตัวจริงเลย ใช้ไฟล์ที่สองวางทับตอนสั่งเท่านั้น เลิกใช้ = ไม่ใส่ -f ตัวที่สอง · *เปรียบเทียบ:* เหมือนแผ่นใสวางทับแบบแปลน ยกออกเมื่อไรแบบเดิมก็กลับมา

#### ขั้นที่ 14: ดูผลการรวมสองไฟล์ก่อนใช้จริง 📋

1. **ทำไปเพื่ออะไร:** ตรวจว่า volumes ใหม่ต่อท้ายของเดิม และ bind ของ hermes-data ยังอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose -f compose.yaml -f compose.trace.yaml config
   ```
4. **อธิบาย:** `-f` = เลือกไฟล์ compose เอง (ใส่หลายตัวได้ ตัวหลังทับ/ต่อท้ายตัวแรก) · `config` = พิมพ์แบบที่รวมแล้ว แทนค่า `${...}` จาก `.env` แล้ว **ไม่สร้างอะไร** · รายการ `volumes` ต้องมี 3 อัน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ยาวราว 40 บรรทัด (ย่อในตัวอย่าง) · path ฝั่ง Windows เป็นรูปแบบที่ควรเห็น (cloud เป็น path ของ Linux) · ไม่มี key ในผลนี้ แต่ถ้าเห็นค่าที่ดูเหมือน key ให้ตัดออกก่อนแปะ
   ```text
   name: hermes-learn
   services:
     hermes:
       ...
       volumes:
         - type: bind
           source: D:\hermes-learn\hermes-data
           target: /opt/data
           bind: {}
         - type: bind
           source: D:\hermes-learn\hermes-docker\lab31\trace\zz_trace_hook.py
           target: /opt/hermes/.venv/lib/python3.14/site-packages/zz_trace_hook.py
           read_only: true
           bind: {}
         - type: bind
           source: D:\hermes-learn\hermes-docker\lab31\trace\zz_trace.pth
           target: /opt/hermes/.venv/lib/python3.14/site-packages/zz_trace.pth
           read_only: true
           bind: {}
       ports:
         ...
           published: "9119"
   ...
   ```
   - 1. 👀 สังเกต `source: D:\hermes-learn\hermes-data`: ของเดิมยังอยู่
   - 2. 👀 สังเกต `read_only: true`: container แก้ไฟล์ของคุณไม่ได้
   📋 แปะผลนี้
6. **ถ้า error:** `yaml: line N` = ย่อหน้าผิดใน compose.trace.yaml · มี volumes แค่อันเดียว = ลืม `-f compose.trace.yaml`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.yaml (v4) → hermes-docker\compose.trace.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes-docker\compose.yaml (v4)** (อ่านไฟล์แรก (v4)): docker compose (CLI) → hermes-docker\compose.yaml (v4)
   - ③ **docker compose (CLI) → hermes-docker\compose.trace.yaml** (อ่านไฟล์ที่สองแล้ว merge): compose รวมไฟล์ตามลำดับ -f ค่าเดี่ยวตัวหลังชนะ ส่วนรายการอย่าง volumes ต่อกัน · *เปรียบเทียบ:* เหมือนวางแผ่นใสสองแผ่นซ้อนกันแล้วมองทะลุ
   - ④ **hermes-docker\compose.trace.yaml → CMD (cmd.exe)** (พิมพ์แบบรวมแล้ว): ไม่ส่งอะไรให้ Docker Engine

#### ขั้นที่ 15: เปิด Hermes พร้อมตัวจับ 📋

1. **ทำไปเพื่ออะไร:** สร้าง container ใหม่ที่มีสองไฟล์อยู่ใน site-packages
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose -f compose.yaml -f compose.trace.yaml up -d
   ```
4. **อธิบาย:** config เปลี่ยน (volumes เพิ่ม) compose จึง **Recreate** (บท 11) · ข้อมูลใน hermes-data ไม่หาย · gateway เริ่มใหม่และโหลด `zz_trace.pth` ตอนเริ่ม · เปลี่ยนอะไร: container ใหม่, dashboard เริ่มใหม่ด้วย
5. **ผลที่ควรเห็น:** รอราว 30 วินาทีก่อนขั้นถัดไป
   ```text
    Container hermes-learn-hermes-1 Recreate
    Container hermes-learn-hermes-1 Recreated
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `invalid mount config` / `not a directory` = path ใน compose.trace.yaml ผิด หรือยังไม่ได้สร้างไฟล์ขั้นที่ 11-12 · undo: `docker compose up -d` (ขั้นที่ 23)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → site-packages ใน container → gateway process (pid 173, user hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (up -d สองไฟล์): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (Recreate เพราะ volumes เปลี่ยน): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → site-packages ใน container** (bind สองไฟล์เข้า site-packages): :ro
   - ④ **site-packages ใน container → gateway process (pid 173, user hermes)** (gateway เริ่ม → addsitedir → import zz_trace_hook): ตัวจับถูกเสียบตอน Python เริ่ม ก่อน Hermes เขียน log บรรทัดแรก · *เปรียบเทียบ:* เหมือนติดกล้องก่อนเปิดร้าน

#### ขั้นที่ 16: ตรวจว่าไฟล์อยู่ใน container

1. **ทำไปเพื่ออะไร:** ยืนยันว่า mount สำเร็จ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes ls /opt/hermes/.venv/lib/python3.14/site-packages/zz_trace.pth
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันใน container ที่วิ่งอยู่ (บท 15) · คำสั่งที่ไม่ใช่ `hermes` ไม่ผ่าน shim รันเป็น root แต่แค่อ่าน · ถ้ามีไฟล์ `ls` พิมพ์ path กลับมา · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   /opt/hermes/.venv/lib/python3.14/site-packages/zz_trace.pth
   ```
6. **ถ้า error:** `No such file or directory` = ยังไม่ได้ทำขั้นที่ 15 หรือใช้ `up -d` โดยไม่มี `-f`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → ls → site-packages ใน container
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` → project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → ls** (เริ่ม process เป็น root): ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim (บท 22)
   - ④ **ls → site-packages ใน container** (เช็กว่ามีไฟล์): /opt/hermes/.venv/lib/python3.14/site-packages
   - ⑤ **site-packages ใน container → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 17: จดเลข process ของ gateway ตัวใหม่ 📋

1. **ทำไปเพื่ออะไร:** Recreate = gateway ตัวใหม่ เลขจะเปลี่ยน ใช้เทียบกับ pid ใน stack
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes pgrep -u hermes -f "gateway run"
   ```
4. **อธิบาย:** เหมือนขั้นที่ 7 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** จดเลขไว้ (ตัวอย่าง: 173)
   ```text
   173
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ว่างเปล่า = gateway ยังไม่ขึ้น รอ 30 วินาทีแล้วลองใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → pgrep → gateway process (pid 173, user hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` → project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → pgrep** (เริ่ม process เป็น root): ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim (บท 22)
   - ④ **pgrep → gateway process (pid 173, user hermes)** (หา process gateway ตัวใหม่): เริ่มหลัง Recreate
   - ⑤ **gateway process (pid 173, user hermes) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 18: ถาม Hermes หนึ่งคำถาม (เรียก Claude จริง) 📋

1. **ทำไปเพื่ออะไร:** ทำให้ข้อความวิ่งครบเส้นทาง แล้วตัวจับบันทึก stack ทุกจุด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes chat -q "Say hello and introduce yourself in one short sentence." --oneshot
   ```
4. **อธิบาย:** คำถามเดียวกับบท 23 (เรียก Claude 1 ครั้ง ค่าใช้จ่ายน้อยมาก) · `hermes` ตัวที่สองคือคำสั่งใน container: shim → launcher → `main()` → `_try_fast_chat_launch()` → `cmd_chat()` → `cli.main()` → `HermesCLI.chat()` → `GatewayAgent.run_conversation()` ส่ง `prompt.submit` ทาง websocket ไปที่ gateway (ขั้นที่ 10 เห็นทุกจุด) · เปลี่ยนอะไร: state.db +1 ห้อง +2 ข้อความ, agent.log, และไฟล์ใหม่ `hermes-data\trace-stacks.txt`
5. **ผลที่ควรเห็น:** (คำตอบใน cloud มาจาก mock server ของจริงเป็นคำตอบของ Claude และเลข session ต่างไป)
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   Query: Say hello and introduce yourself in one short sentence.
   
   ────────────────────────────────────────
   ☤ Hermes
   Hello! I am Hermes, your AI agent (mock reply).
   ────────────────────────────────────────
   
   Resume this session with:
     hermes --resume local-16c11e0c57d709f89692c148fe1293f2393f4c022ecea1e79149b945a99c541b
   
   Session:        local-16c11e0c57d709f89692c148fe1293f2393f4c022ecea1e79149b945a99c541b
   Duration:       5s
   Messages:       2 (1 user, 0 tool calls)
   ```
   - 1. 👀 สังเกต `Messages:       2 (1 user, 0 tool calls)`: ถามธรรมดา ไม่ใช้ tool = เรียก model 1 รอบ
   📋 แปะผลนี้
6. **ถ้า error:** `401` / `invalid x-api-key` = key มีปัญหา (บท 22) · ค้างเกิน 1 นาที = ดู `docker compose logs --tail 30 hermes`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → shim /opt/hermes/bin/hermes (sh) → launcher /opt/hermes/.venv/bin/hermes (bash) → hermes chat (HermesCLI + GatewayAgent) → tui_gateway/ws.py handle_ws (websocket) → SessionAuthority (คิวรับงาน) → GatewayRunner._handle_message_with_agent → thread hermes-gateway_1 → AIAgent.run_conversation (agent loop) → Anthropic API (/v1/messages) → hermes-data\trace-stacks.txt
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → shim /opt/hermes/bin/hermes (sh)** (shim สลับ root → hermes): `docker/hermes-exec-shim.sh:87`
   - ④ **shim /opt/hermes/bin/hermes (sh) → launcher /opt/hermes/.venv/bin/hermes (bash)** (launcher ตั้ง PYTHONPATH แล้ว exec Python): `scripts/build/launchers.py:87`
   - ⑤ **launcher /opt/hermes/.venv/bin/hermes (bash) → hermes chat (HermesCLI + GatewayAgent)** (main() → fast chat → cmd_chat → cli.main → HermesCLI.chat): client สร้าง HermesCLI แบบเดิม แต่ข้างในใส่ GatewayAgent แทน AIAgent: หน้าตาเหมือนกัน แต่ไม่คิดเอง · *เปรียบเทียบ:* เหมือนพนักงานรับออเดอร์ที่ใส่ชุดเชฟ
   - ⑥ **hermes chat (HermesCLI + GatewayAgent) → tui_gateway/ws.py handle_ws (websocket)** (session.create (source=oneshot) แล้ว prompt.submit): `hermes_cli/gateway_chat.py:246`, `hermes_cli/gateway_agent.py:794` → `hermes_cli/gateway_client.py:248` ส่ง JSON-RPC
   - ⑦ **tui_gateway/ws.py handle_ws (websocket) → SessionAuthority (คิวรับงาน)** (ws ส่งคำขอให้ session authority): gateway ตอบ client ทันทีว่ารับเรื่องแล้ว (receipt) งานจริงทำทีหลังตามคิว · *เปรียบเทียบ:* เหมือนได้บัตรคิวก่อนได้อาหาร
   - ⑧ **SessionAuthority (คิวรับงาน) → GatewayRunner._handle_message_with_agent** (drain คิว → _handle_message → เขียน log inbound message): `session_authority.py:1449` → `session_finite.py:81` → `session_ingress.py:377` → `run_inbound.py:1442` → `run_turn.py:171`
   - ⑨ **GatewayRunner._handle_message_with_agent → thread hermes-gateway_1** (ส่งงานเข้า thread ของ turn): `gateway/turn_executor.py:139` → `run_turn_runner.py:1348` → `session_cli_turn.py:244`
   - ⑩ **thread hermes-gateway_1 → AIAgent.run_conversation (agent loop)** (AIAgent.run_conversation()): `agent/turn_facade.py:174` → `agent/conversation_loop.py:1858`
   - ⑪ **AIAgent.run_conversation (agent loop) → Anthropic API (/v1/messages)** (เรียก model): บท 23-24
   - ⑫ **Anthropic API (/v1/messages) → GatewayRunner._handle_message_with_agent** (Turn ended → กลับ MainThread → response ready): `gateway/run_turn_persistence.py:163`
   - ⑬ **GatewayRunner._handle_message_with_agent → hermes chat (HermesCLI + GatewayAgent)** (message.complete ทาง websocket เดิม): `gateway/session_settlement_recovery.py:108` → `gateway/session_events.py:75`
   - ⑭ **hermes chat (HermesCLI + GatewayAgent) → hermes-data\trace-stacks.txt** (ตัวจับเขียน 7 จุดลงไฟล์ (ขนานกับทั้งหมดข้างบน)): `zz_trace_hook.py` ใน process ของ gateway

#### ขั้นที่ 19: ดูหัวของทุกก้อนที่จับได้ 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า 7 จุดเกิดใน process ไหน thread ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /c:"=====" D:\hermes-learn\hermes-data\trace-stacks.txt
   ```
4. **อธิบาย:** `findstr /c:"====="` = เฉพาะบรรทัดหัวของแต่ละก้อน · อ่านทีละช่อง: `pid` = เลข process (เทียบขั้นที่ 16: **ตรงกัน** = ทั้ง 7 จุดเกิดใน gateway ไม่ใช่ใน `hermes chat`) · `thread` = MainThread (รับ/ส่งงาน) หรือ `hermes-gateway_1` (thread ที่รัน agent loop) · `logger` = ชื่อ logger (บท 24) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 7 บรรทัด (บรรทัดยาว ตัวอย่างตัดท้าย) · `pid=` ต้องเท่ากับเลขขั้นที่ 16
   ```text
   ===== pid=173 thread=MainThread logger=tui_gateway.ws msg=ws accepted peer=127.0.0.1:56802
   ===== pid=173 thread=MainThread logger=gateway.run msg=inbound message: platform=local user=h:14a31b9dcb chat=h:bd2f665ff6 msg_len=55 reply_to_id=None
   ===== pid=173 thread=hermes-gateway_1 logger=agent.turn_context msg=conversation turn: session=local-16c11e0c57d709f89692c148fe1293f2393f4c022ecea1e79149b945a99c541b mo
   ===== pid=173 thread=hermes-gateway_1 logger=agent.conversation_loop msg=API call #1: model=claude-sonnet-5-5 provider=anthropic in=1500 out=42 total=1542 latency=0.1s id=ms
   ===== pid=173 thread=hermes-gateway_1 logger=agent.conversation_loop msg=Turn ended: reason=text_response(finish_reason=stop) model=claude-sonnet-5-5 api_calls=1/500 budget=
   ===== pid=173 thread=MainThread logger=gateway.run msg=response ready: platform=local chat=local-16c11e0c57d709f89692c148fe1293f2393f4c022ecea1e79149b945a9
   ===== pid=173 thread=MainThread logger=gateway.platforms.base msg=[Local] Sending response (47 chars) to local-16c11e0c57d709f89692c148fe1293f2393f4c022ecea1e79149b94
   ```
   - 1. 👀 สังเกต `pid=173`: เลขเดียวกับ gateway ขั้นที่ 16
   - 2. 👀 สังเกต `logger=gateway.run msg=inbound message`: บรรทัดที่บท 27 ยังไม่ยืนยัน
   - 3. 👀 สังเกต `thread=hermes-gateway_1`: agent loop รันใน thread แยก
   📋 แปะผลนี้
6. **ถ้า error:** `FINDSTR: Cannot open` = ยังไม่มีไฟล์: ทำขั้นที่ 15 แล้วถามใหม่ (ขั้นที่ 17)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\trace-stacks.txt
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (พิมพ์คำสั่ง): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\trace-stacks.txt** (ค้นบรรทัด =====): ไฟล์เดียวกับ /opt/data/trace-stacks.txt
   - ③ **hermes-data\trace-stacks.txt → CMD (cmd.exe)** (ผลกลับมาที่จอ): อ่านอย่างเดียว ไม่มีอะไรเปลี่ยน

#### ขั้นที่ 20: เขียน stacks.py

1. **ทำไปเพื่ออะไร:** ไฟล์ดิบยาวหลายร้อยบรรทัด สคริปต์นี้ตัดเหลือเฉพาะโค้ดของ Hermes
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab31\stacks.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab31\stacks.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # stacks.py: ย่อ trace-stacks.txt ให้เหลือเฉพาะโค้ดของ Hermes (บท 31)
   # รันจาก CMD: docker compose exec -T hermes python3 - < lab31\stacks.py
   import re

   SKIP = ("/.venv/", "/tools/python-", "<frozen")  # ไลบรารีภายนอก + Python เอง ไม่ใช่โค้ดของ Hermes
   text = open("/opt/data/trace-stacks.txt", encoding="utf-8").read()
   for block in text.split("===== ")[1:]:
       head, *lines = block.split("\n")
       print("=====", head[:110])
       for line in lines:
           m = re.match(r'\s+File "([^"]+)", line (\d+), in (\S+)', line)
           if m and not any(s in m.group(1) for s in SKIP):
               print(f"   {m.group(1).replace('/opt/hermes/', '')}:{m.group(2)}  {m.group(3)}")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# stacks.py ...` | คอมเมนต์ |  |
   | 5 | `SKIP = (...)` | ข้ามบรรทัดที่มาจาก library ภายนอก (`.venv`) และตัว Python เอง | เหลือแต่ไฟล์ของ Hermes |
   | 6 | `text = open(...)` | อ่าน `/opt/data/trace-stacks.txt` ทั้งไฟล์ | อ่านอย่างเดียว |
   | 7-9 | `for block in text.split("===== ")[1:]:` | แบ่งเป็นก้อนตามหัว `=====` แล้วพิมพ์หัว |  |
   | 10-13 | `m = re.match(...File...line...in...)` | จับบรรทัดรูปแบบ `File "...", line N, in ชื่อ` ของ traceback แล้วพิมพ์เป็น `path:บรรทัด ชื่อ` | รูปแบบ path:line เดียวกับที่คอร์สใช้ |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab31\stacks.py`
5. **ผลที่ควรเห็น:** 
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: `del lab31\stacks.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab31\stacks.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab31\stacks.py** (คุณวางโค้ดแล้ว Save): VS Code → lab31\stacks.py

#### ขั้นที่ 21: อ่าน call stack ทั้ง 7 จุด 📋

1. **ทำไปเพื่ออะไร:** หลักฐานว่าข้อความวิ่งผ่านฟังก์ชันไหนบ้าง และใครเขียน `inbound message` / `response ready`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes python3 - < lab31\stacks.py
   ```
4. **อธิบาย:** อ่านแต่ละก้อนจาก**บนลงล่าง** = จากตัวนอกสุด (`main()` ของ gateway ที่ s6 เริ่มไว้) ไปตัวในสุด (ฟังก์ชันที่เขียน log) · ก้อน `inbound message` จบที่ `gateway/run_turn.py:171 _handle_message_with_agent` · ก้อน `response ready` จบที่ `gateway/run_turn_persistence.py:163` · ก้อนใน thread `hermes-gateway_1` เริ่มที่ `turn_executor.py` (thread ไม่มีต้นทางเป็น main) แล้วเข้า `agent/conversation_loop.py` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ราว 96 บรรทัด · เลขบรรทัดคือบรรทัดที่**กำลังเรียก**ฟังก์ชันถัดไป (ไม่ใช่บรรทัด def)
   ```text
   ===== pid=173 thread=MainThread logger=tui_gateway.ws msg=ws accepted peer=127.0.0.1:56802
      <string>:1  <module>
      hermes_cli/main.py:3314  main
      hermes_cli/main.py:1586  cmd_gateway
      hermes_cli/gateway.py:4793  gateway_command
      hermes_cli/gateway.py:5572  _gateway_command_inner
      hermes_cli/gateway.py:4949  _cmd_run
      hermes_cli/gateway.py:4525  run_gateway
      gateway/run_api.py:474  __call__
      gateway/run_api.py:598  _serve
      tui_gateway/ws.py:656  handle_ws
   ===== pid=173 thread=MainThread logger=gateway.run msg=inbound message: platform=local user=h:14a31b9dcb chat=h:bd2f
      <string>:1  <module>
      hermes_cli/main.py:3314  main
      hermes_cli/main.py:1586  cmd_gateway
      hermes_cli/gateway.py:4793  gateway_command
      hermes_cli/gateway.py:5572  _gateway_command_inner
      hermes_cli/gateway.py:4949  _cmd_run
      hermes_cli/gateway.py:4525  run_gateway
      gateway/session_authority.py:1449  _drain
      gateway/session_authority.py:1390  _execute_claimed
      gateway/session_finite.py:81  execute_finite_admission
      gateway/session_ingress.py:377  execute_admission
      gateway/run_inbound.py:1442  _handle_message
      gateway/run_turn.py:171  _handle_message_with_agent
   ===== pid=173 thread=hermes-gateway_1 logger=agent.turn_context msg=conversation turn: session=local-16c11e0c57d709f
      gateway/turn_executor.py:139  _work
      gateway/run_turn.py:1293  _run_sync_with_timeout_lifecycle
      gateway/run_turn_runner.py:1348  run_sync
      gateway/run_turn_runner.py:1497  _run_sync_scoped
      gateway/session_cli_turn.py:244  run_classic_cli_turn
      gateway/run_turn_runner.py:1497  <lambda>
      gateway/run_turn_runner.py:1151  _run_conversation_with_approval
      agent/turn_facade.py:174  run_conversation
      agent/conversation_loop.py:1858  run_conversation
      agent/conversation_loop.py:1710  _run_conversation_turn
      agent/turn_context.py:1290  build_turn_context
   ===== pid=173 thread=hermes-gateway_1 logger=agent.conversation_loop msg=API call #1: model=claude-sonnet-5-5 provid
      gateway/turn_executor.py:139  _work
      gateway/run_turn.py:1293  _run_sync_with_timeout_lifecycle
      gateway/run_turn_runner.py:1348  run_sync
      gateway/run_turn_runner.py:1497  _run_sync_scoped
      gateway/session_cli_turn.py:244  run_classic_cli_turn
      gateway/run_turn_runner.py:1497  <lambda>
      gateway/run_turn_runner.py:1151  _run_conversation_with_approval
      agent/turn_facade.py:174  run_conversation
      agent/conversation_loop.py:1858  run_conversation
      agent/conversation_loop.py:1783  _run_conversation_turn
      agent/conversation_loop.py:1603  _run_api_retry_loop
      agent/conversation_loop.py:1575  _run_phase
      agent/turn_response_check.py:203  check_api_response
      agent/turn_usage.py:279  record_response_usage
   ===== pid=173 thread=hermes-gateway_1 logger=agent.conversation_loop msg=Turn ended: reason=text_response(finish_rea
      gateway/turn_executor.py:139  _work
      gateway/run_turn.py:1293  _run_sync_with_timeout_lifecycle
      gateway/run_turn_runner.py:1348  run_sync
      gateway/run_turn_runner.py:1497  _run_sync_scoped
      gateway/session_cli_turn.py:244  run_classic_cli_turn
      gateway/run_turn_runner.py:1497  <lambda>
      gateway/run_turn_runner.py:1151  _run_conversation_with_approval
      agent/turn_facade.py:174  run_conversation
      agent/conversation_loop.py:1858  run_conversation
      agent/conversation_loop.py:1812  _run_conversation_turn
      agent/conversation_loop.py:1622  _finalize_from_state
      agent/turn_finalizer.py:776  finalize_turn
      agent/turn_finalizer.py:403  _log_turn_exit
   ===== pid=173 thread=MainThread logger=gateway.run msg=response ready: platform=local chat=local-16c11e0c57d709f8969
      <string>:1  <module>
      hermes_cli/main.py:3314  main
      hermes_cli/main.py:1586  cmd_gateway
      hermes_cli/gateway.py:4793  gateway_command
      hermes_cli/gateway.py:5572  _gateway_command_inner
      hermes_cli/gateway.py:4949  _cmd_run
      hermes_cli/gateway.py:4525  run_gateway
      gateway/session_authority.py:1449  _drain
      gateway/session_authority.py:1390  _execute_claimed
      gateway/session_finite.py:81  execute_finite_admission
      gateway/session_ingress.py:377  execute_admission
      gateway/run_inbound.py:1442  _handle_message
      gateway/run_turn.py:234  _handle_message_with_agent
      gateway/run_turn_persistence.py:163  _hmwa_shape_agent_response
   ===== pid=173 thread=MainThread logger=gateway.platforms.base msg=[Local] Sending response (47 chars) to local-16c11
      <string>:1  <module>
      hermes_cli/main.py:3314  main
      hermes_cli/main.py:1586  cmd_gateway
      hermes_cli/gateway.py:4793  gateway_command
      hermes_cli/gateway.py:5572  _gateway_command_inner
      hermes_cli/gateway.py:4949  _cmd_run
      hermes_cli/gateway.py:4525  run_gateway
      gateway/session_settlement_recovery.py:312  settle_and_deliver
      gateway/session_ingress.py:498  deliver_settled
      gateway/session_ingress.py:521  deliver_response
      gateway/platforms/base.py:4187  _send_final_text
      gateway/platforms/base.py:4164  send_final_ledgered
      gateway/platforms/base_delivery_ledger.py:23  ledger_bracket
      gateway/platforms/base.py:4156  _send
   ```
   - 1. 👀 สังเกต `gateway/run_turn.py:171  _handle_message_with_agent`: ที่มาของ inbound message
   - 2. 👀 สังเกต `gateway/session_cli_turn.py:244  run_classic_cli_turn`: turn แบบ CLI คลาสสิก
   - 3. 👀 สังเกต `gateway/run_turn_persistence.py:163  _hmwa_shape_agent_response`: ที่มาของ response ready
   📋 แปะผลนี้
6. **ถ้า error:** `FileNotFoundError` = ยังไม่มี trace-stacks.txt (ทำขั้นที่ 17) · `the input device is not a TTY` = ลืม `-T`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab31\stacks.py → docker compose (CLI) → Docker Engine (WSL2) → python3 ใน container (root) → hermes-data\trace-stacks.txt
   - ① **CMD (cmd.exe) → lab31\stacks.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab31\stacks.py
   - ② **lab31\stacks.py → docker compose (CLI)** (compose รับ stdin): lab31\stacks.py → docker compose (CLI)
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (exec ไม่มี TTY): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ④ **Docker Engine (WSL2) → python3 ใน container (root)** (python3 อ่านโปรแกรม): Docker Engine (WSL2) → python3 ใน container (root)
   - ⑤ **python3 ใน container (root) → hermes-data\trace-stacks.txt** (อ่านและย่อ trace-stacks.txt): python3 ใน container (root) → hermes-data\trace-stacks.txt
   - ⑥ **hermes-data\trace-stacks.txt → CMD (cmd.exe)** (stack แบบย่อกลับมาที่จอ): hermes-data\trace-stacks.txt → CMD (cmd.exe)

#### ขั้นที่ 22: หาทางเก่าที่บท 27 เคยเขียนไว้

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่า `tui_gateway/prompt_turn.py` ไม่อยู่บนเส้นทางนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /c:"prompt_turn" D:\hermes-learn\hermes-data\trace-stacks.txt
   ```
4. **อธิบาย:** บท 27 เขียนว่า `prompt.submit` วิ่ง `tui_gateway/prompt_turn.py` → `run_conversation()` · ถ้าจริง ชื่อไฟล์นี้ต้องอยู่ใน stack · **ไม่มีผลเลย** = ไม่ผ่าน (ทางนั้นใช้เมื่อ websocket ไม่มี session authority: `tui_gateway/ws.py:406-407` เรียก `server.dispatch` แทน) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ไม่มีข้อความเลย (ถูกต้อง) ขั้นถัดไปเช็กรหัสออก
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** มีบรรทัดขึ้นมา = แปะกลับมา (แปลว่าเครื่องคุณเดินอีกทาง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\trace-stacks.txt
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (พิมพ์คำสั่ง): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\trace-stacks.txt** (ค้นคำว่า prompt_turn): ไม่พบ
   - ③ **hermes-data\trace-stacks.txt → CMD (cmd.exe)** (ผลกลับมาที่จอ): อ่านอย่างเดียว ไม่มีอะไรเปลี่ยน

#### ขั้นที่ 23: อ่านรหัสออกของ findstr 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า "ไม่มีผล" แปลว่าไม่พบ ไม่ใช่คำสั่งพัง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   echo %ERRORLEVEL%
   ```
4. **อธิบาย:** `%ERRORLEVEL%` = รหัสออกของคำสั่งล่าสุด (บท 22) · findstr: `0` = พบ, `1` = ไม่พบ, `2` = เปิดไฟล์ไม่ได้ · ต้องรันทันทีหลังขั้นที่ 21 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   1
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `2` = path ผิด · `0` = พบ แปะผลขั้นที่ 21 กลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (พิมพ์ค่าในตัวแปร): CMD แทน %ERRORLEVEL% ก่อนรัน echo

#### ขั้นที่ 24: ถอดตัวจับออก (กลับเป็น compose.yaml อย่างเดียว) 📋

1. **ทำไปเพื่ออะไร:** ตัวจับเขียนไฟล์ทุก turn ไม่ควรเปิดค้าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** ไม่ใส่ `-f compose.trace.yaml` → compose ใช้ compose.yaml อย่างเดียว เห็นว่า volumes ไม่ตรงกับ container ที่รันอยู่จึง Recreate · ไฟล์ทั้งสองยังอยู่บน D: ใช้ซ้ำได้ในบทหลัง · เปลี่ยนอะไร: container ใหม่ไม่มีตัวจับ
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Recreate
    Container hermes-learn-hermes-1 Recreated
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
   📋 แปะผลนี้
6. **ถ้า error:** เห็น `Running` แทน Recreate = ยังเปิดตัวจับไม่สำเร็จตั้งแต่ขั้นที่ 15
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.yaml (v4) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (up -d ไฟล์เดียว): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes-docker\compose.yaml (v4)** (อ่าน compose.yaml v4): docker compose (CLI) → hermes-docker\compose.yaml (v4)
   - ③ **hermes-docker\compose.yaml (v4) → Docker Engine (WSL2)** (Recreate): hermes-docker\compose.yaml (v4) → Docker Engine (WSL2)

#### ขั้นที่ 25: ตรวจว่าตัวจับหายแล้ว 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า Hermes กลับเป็นแบบเดิม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes ls /opt/hermes/.venv/lib/python3.14/site-packages/zz_trace.pth
   ```
4. **อธิบาย:** เหมือนขั้นที่ 16 แต่ครั้งนี้ต้องไม่พบ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   ls: cannot access '/opt/hermes/.venv/lib/python3.14/site-packages/zz_trace.pth': No such file or directory
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ยังพบไฟล์ = ทำขั้นที่ 23 ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → ls → site-packages ใน container
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` → project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → ls** (เริ่ม process เป็น root): ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim (บท 22)
   - ④ **ls → site-packages ใน container** (เช็กว่ามีไฟล์): /opt/hermes/.venv/lib/python3.14/site-packages
   - ⑤ **site-packages ใน container → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 26: ลบไฟล์ผลของตัวจับ

1. **ทำไปเพื่ออะไร:** ไม่ทิ้งไฟล์ทดลองไว้ใน hermes-data (มีเลข session)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   del D:\hermes-learn\hermes-data\trace-stacks.txt
   ```
4. **อธิบาย:** `del` = ลบไฟล์ (ไม่ผ่านถังขยะ) · ลบหลังแปะผลขั้นที่ 18-22 แล้วเท่านั้น · เปลี่ยนอะไร: ไฟล์หายจาก hermes-data
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `Could Not Find` = ลบไปแล้ว · `Access is denied` = ปิดไฟล์ใน VS Code ก่อน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-data\trace-stacks.txt
   - ① **CMD (cmd.exe) → hermes-data\trace-stacks.txt** (ลบไฟล์): CMD (cmd.exe) → hermes-data\trace-stacks.txt

#### ขั้นที่ 27: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```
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

#### ขั้นที่ 28: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 31 ที่ยังอยู่ใน PR #68
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 68
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-0e1w6z-31` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 31 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-0e1w6z-31'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 29: เปิดเว็บบทเรียนดูบท 31

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/31-cli-to-loop.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 30: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 68` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 31: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 68
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 32: merge บท 31

1. **ทำไปเพื่ออะไร:** รวมบท 31 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 68 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 31 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#68 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 33: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 31 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 34: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 31 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #68 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 35: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 36: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #68 ...`
6. **ถ้า error:** ไม่เห็น #68 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 37: ติด tag lesson-31

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-31 --target main --title "Lesson 31" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-31` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-31
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-31 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-31 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 38: build เว็บและ /v/31/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/31/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/31/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #66
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 39: ปิดเว็บบทเรียน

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

**(1) ข้อความจากทุกช่องทางมาบรรจบที่เดียว:** ทั้ง `hermes chat` และ messaging platform เข้า `GatewayRunner._handle_message` เหมือนกัน ระบบที่ให้ Hermes หลายตัวคุยกันจึงควรส่งข้อความเข้าทาง gateway (บท 70, 73) ไม่ใช่เรียก `AIAgent` ตรง **(2) admission ก่อน execution:** gateway ตอบ receipt ก่อนแล้วค่อยทำงานตามคิว client หลุดงานก็ยังเดิน ถ้าออกแบบห้องคุยของหลาย agent ให้แยก "รับเรื่อง" กับ "ทำเสร็จ" แบบนี้ **(3) เทคนิคส่อง:** compose override + .pth hook ใช้ส่องจุดเสียบของ plugin ในบท 54, 71 ได้แบบเดียวกันโดยไม่แก้ image

## 9. Quiz

บรรทัด log `inbound message` ตอนใช้ `hermes chat` ถูกเขียนจากที่ไหน
   - process ของ hermes chat ใน `cli.py`
   - `tui_gateway/prompt_turn.py`
   - **gateway process ที่ `gateway/run_turn.py:171`**
   - Docker Desktop
   (stack ขั้นที่ 20 จบที่ `_handle_message_with_agent` และ pid ตรงกับ gateway (ขั้นที่ 16))
`GatewayAgent.run_conversation()` ทำอะไร
   - เรียก Claude เอง
   - **ส่ง `prompt.submit` ให้ gateway แล้วรอ event คำตอบ**
   - เขียน state.db
   - รัน tool
   (docstring `hermes_cli/gateway_agent.py:1-9`: client ไม่สร้าง agent ไม่รัน tool ไม่เขียน state.db)
ทำไมต้องใช้ `compose.trace.yaml` แทนการแก้ compose.yaml
   - **เพิ่มของชั่วคราวได้ ถอดออกแค่ไม่ใส่ `-f` ไฟล์หลักไม่ถูกแตะ**
   - compose.yaml แก้ไม่ได้
   - override เร็วกว่า
   - Windows บังคับ
   (compose รวมไฟล์ตามลำดับ `-f` และ `up -d` แบบไม่มี override ทำ Recreate กลับเป็นแบบเดิม (ขั้นที่ 23))
agent loop รันที่ไหน
   - process ของ hermes chat
   - MainThread ของ gateway
   - Docker Engine
   - **thread `hermes-gateway_1` ใน gateway process**
   (หัวของก้อน `conversation turn` / `API call` / `Turn ended` เป็น thread=hermes-gateway_1 ส่วนรับ/ส่งงานอยู่ MainThread)
ไฟล์ `.pth` ทำให้ตัวจับทำงานได้เพราะอะไร
   - Docker โหลดให้
   - **launcher เรียก `site.addsitedir()` ซึ่งรันบรรทัด import ในไฟล์ .pth ทุกครั้งที่ Python ของ Hermes เริ่ม**
   - s6 อ่านไฟล์ .pth
   - Hermes มีระบบ plugin โหลดให้
   (`scripts/build/launchers.py:87` (ขั้นที่ 6 เห็นบรรทัดจริง))

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #68
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #68, tag `lesson-31`, `/v/31/` เปิดได้, ปิด issue #66

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋)
- single-file bind mount ไปทับใน site-packages บน Docker Desktop (Windows) ยังไม่ยืนยัน (cloud ใช้ Linux)
- เมื่อไรที่ `tui_gateway/prompt_turn.py` ถูกใช้จริง (เช่น `hermes --tui` แบบไม่มี authority) ยังไม่ยืนยัน จะดูในบท 64

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| launcher (สคริปต์เปิดโปรแกรม) | ไฟล์ bash `/opt/hermes/.venv/bin/hermes` ที่ build ของ Hermes สร้างจาก `scripts/build/launchers.py` หน้าที่คือตั้ง `PYTHONPATH` แล้ว `exec` Python ให้รัน `hermes_cli.main:main()` เป็นชั้นที่ 2 ต่อจาก shim | เหมือนพนักงานเปิดประตูที่เตรียมห้องให้พร้อมแล้วเชิญเจ้าของงานเข้าไป |
| compose override (ไฟล์ compose ซ้อน) | ใส่ `-f` หลายครั้ง เช่น `docker compose -f compose.yaml -f compose.trace.yaml up -d` แล้ว compose รวมไฟล์หลังทับไฟล์แรก ใช้เพิ่มของชั่วคราวโดยไม่แก้ `compose.yaml` ตัวจริง พอรัน `docker compose up -d` ธรรมดาอีกครั้ง ของที่เพิ่มก็หายไป | เหมือนแผ่นใสที่วางทับแผนที่ เขียนเพิ่มบนแผ่นใสได้ แล้วยกออกเมื่อเลิกใช้ |
| ไฟล์ `.pth` | ไฟล์ข้อความใน `site-packages` ที่ Python อ่านตอนเริ่ม บรรทัดที่ขึ้นต้นด้วย `import` จะถูกรันทันที บท 31 ใช้ช่องนี้โหลดตัวดัก log ของเราเข้าไปในทุก process ของ Hermes โดยไม่แก้โค้ด Hermes | เหมือนโน้ตที่แปะไว้หน้าประตู ทุกคนที่เดินเข้าห้องต้องอ่านก่อน |
| monkeypatch (สลับฟังก์ชันตอนรัน) | การเอาฟังก์ชันของเราไปแทนฟังก์ชันเดิมของ library ขณะโปรแกรมรันอยู่ เช่น `logging.Logger.handle = _handle` ทำให้ทุกบรรทัด log ผ่านโค้ดของเราก่อน ใช้เพื่อส่องดูเท่านั้น ไม่ใช้ในของจริง | เหมือนต่อสายดักฟังเข้ากับสายโทรศัพท์ที่มีอยู่แล้ว |
| call stack (ลำดับการเรียกฟังก์ชัน) | รายการว่าตอนนี้อยู่ในฟังก์ชันไหน และฟังก์ชันไหนเรียกมันมา ย้อนขึ้นไปจนถึงจุดเริ่ม Python พิมพ์เป็น `File "path", line N, in ชื่อฟังก์ชัน` บรรทัดบนสุดคือจุดเริ่ม บรรทัดล่างสุดคือจุดที่อยู่ตอนนี้ | เหมือนกองจานที่ซ้อนกัน จานล่างสุดวางก่อน จานบนสุดวางล่าสุด |
| JSON-RPC | รูปแบบข้อความ JSON สำหรับสั่งให้อีกโปรแกรมรันฟังก์ชัน มี `method` (ชื่องาน), `params` (ข้อมูล) และ `id` (เลขจับคู่คำตอบ) client ของ `hermes chat` ส่ง `session.create` และ `prompt.submit` แบบนี้ไปที่ gateway ผ่าน websocket | เหมือนใบสั่งงานที่มีชื่องาน รายละเอียด และเลขที่ใบ เพื่อให้คำตอบกลับมาจับคู่ได้ |
| thread (เส้นงานใน process) | ทางเดินของงานหลายเส้นที่วิ่งพร้อมกันใน process เดียว log ของ gateway บอกชื่อ thread เช่น `MainThread` รับข้อความ ส่วน `hermes-gateway_1` รัน agent loop จริง | เหมือนพนักงานหลายคนในร้านเดียวกัน คนหนึ่งรับออร์เดอร์ อีกคนทำอาหาร |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [shim (hermes-exec-shim.sh)](15-exec-inspect.md) (บท 15) · [entry point (ประตูเข้าของคำสั่ง)](30-code-map.md) (บท 30) · [gateway](21-first-boot.md) (บท 21) · [websocket](27-prompt-journey.md) (บท 27) · [client กับ gateway](23-first-chat.md) (บท 23) · [ชื่อ logger / component](24-read-logs.md) (บท 24) · [agent loop (run_conversation())](27-prompt-journey.md) (บท 27) · [docker compose exec](15-exec-inspect.md) (บท 15) · [compose.yaml (YAML)](09-run-site.md) (บท 09) · [recreate (pull + up -d)](11-compose-basics.md) (บท 11)
<!-- glossary:end -->
