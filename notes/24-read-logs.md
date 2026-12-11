# บท 24: อ่าน log และระดับ debug

- Phase 2: ติดตั้ง Hermes ใน Docker · anatomy: `logs` · shell: [CMD], [Container]
- issue #54 · PR #56 · หน้าเว็บ `site/lessons/24-read-logs.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ผ่านบน Windows แล้ว (2026-12-11) ยกเว้นขั้นที่ 8, 15-17, 19** · ผลที่ควรเห็นใช้ผลจริงจาก Windows · ผลในทุกขั้นเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux ext4, 2026-12-10) กับ image v0.23.6 · **cloud ไม่มี API key จริง** จึงชี้ Hermes ไปที่ mock server เฉพาะตอนทดสอบ: ชื่อไฟล์ รูปแบบบรรทัด และลำดับ log เป็นของจริง แต่**คำตอบ ตัวเลข token และบรรทัดเตือนบางบรรทัดเกิดจาก mock**
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก **แปะผลของทุก 📋 รวมในข้อความเดียว** · **ห้ามแปะ API key, เนื้อ `hermes-data\.env` และบรรทัด `Request options` ของโหมด DEBUG** · เปิด Docker Desktop ให้ Engine running ก่อน
> **มีค่าใช้จ่าย:** ขั้นที่ 18 (2 API call) และ 25 · **ต้องทำบท 23 ก่อน** (ใช้ `lab23\peek_state.py` v2)
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## 1. เป้าหมาย

- บอกได้ว่าไฟล์ `agent.log`, `errors.log`, `gateway.log` รับอะไร ใครเขียน และอยู่ที่ไหนทั้งฝั่ง D: และฝั่ง container
- อ่านหนึ่งบรรทัด log ออก: เวลา, ระดับ, session tag, logger, ข้อความ
- ใช้ `hermes logs` กับ `-n`, `-f`, `--level`, `--session`, `--component`, `--since` และรู้ว่าต่างจาก `docker compose logs` ยังไง
- ไล่รอยของหนึ่ง turn ที่ใช้ tool ได้ตั้งแต่ `ws accepted` ถึง `ws closed` และเทียบกับแถว `tool` ใน state.db
- เปิด/ปิดระดับ `DEBUG` ด้วย `logging.level` + restart และรู้ความเสี่ยงด้านความเป็นส่วนตัว

## 1.1 ความรู้ที่ต้องมีก่อน

บท 11 (`docker compose logs -f`, `restart`) · บท 20 (bind mount) · บท 21 (gateway ใต้ s6) · บท 22 (`hermes config`, shim) · บท 23 (`hermes chat`, state.db, `lab23\peek_state.py` v2)


Hermes มี log **สองชั้น** ที่เก็บคนละที่:

| ชั้น | เก็บที่ | อ่านด้วย | มีอะไร | ใช้ตอนไหน |
|---|---|---|---|---|
| Docker (stdout/stderr ของ container) | ใน Docker Engine (WSL2) หายเมื่อ `down` | `docker compose logs` | s6, banner, WARNING บางส่วน | container บูตไม่ขึ้น / restart วน |
| ไฟล์ของ Hermes | `/opt/data/logs` = `D:\hermes-learn\hermes-data\logs` (อยู่ถาวร) | `hermes logs`, `type`, `findstr`, VS Code | ทุกขั้นของ gateway และ agent loop | อยากรู้ว่า agent ทำอะไร, ช้าตรงไหน, error อะไร |
### 2.1 ไฟล์ log หลัก 3 ไฟล์
สร้างโดย `setup_logging()` (`hermes_logging.py:381`) ตาม `handler_specs` (`:427-429`) ทุกไฟล์ผ่าน `RedactingFormatter` (`agent/redact.py:1949`) ที่ปิด secret ก่อนเขียน:

| ไฟล์ | ระดับ | รับ logger ไหน | หมุนไฟล์ | `hermes logs` |
|---|---|---|---|---|
| `agent.log` | ตาม `logging.level` (ค่าเริ่ม INFO) | ทุกตัว | `logging.max_size_mb` 5 MB × `backup_count` 3 | `hermes logs` (ค่าเริ่ม) |
| `errors.log` | WARNING ขึ้นไป (ตายตัว) | ทุกตัว | 2 MB × 2 | `hermes logs errors` |
| `gateway.log` | INFO (ตายตัว) | component gateway (`COMPONENT_PREFIXES` `:330`) เฉพาะ process ที่รันเป็น gateway | 5 MB × 3 | `hermes logs gateway` |
### 2.2 อ่านหนึ่งบรรทัด
```text
2026-12-10 04:15:09,666 INFO [local-dad6d020…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 ... in=1500 out=30
└── เวลา (UTC ใน container) ┘ └ระดับ┘ └─ session tag ─┘ └──── logger ────┘   └──────────── ข้อความ ────────────┘
```
รูปแบบคือ `_LOG_FORMAT = "%(asctime)s %(levelname)s%(session_tag)s %(name)s: %(message)s"` (`hermes_logging.py:107`) · `session_tag` มีเฉพาะบรรทัดที่เกิดในห้องแชต (`_install_session_record_factory()` `:263`) · ชื่อ logger = ชื่อโมดูล Python เช่น `agent.conversation_loop` = `agent/conversation_loop.py`
### 2.3 ระดับ log
`DEBUG` < `INFO` < `WARNING` < `ERROR` < `CRITICAL` (`_LEVEL_ORDER` `hermes_cli/logs.py:79`) · ตั้งระดับขั้นต่ำของ agent.log ด้วย `logging.level` ใน config.yaml (ค่าเริ่ม `hermes_cli/config_defaults.py:1974`) · ค่าถูกอ่านตอนโปรแกรมเริ่มเท่านั้น ต้อง restart หลังแก้
### 2.4 รอยของหนึ่ง turn ที่ใช้ tool
```text
tui_gateway.ws: ws accepted                          tui_gateway/ws.py:656
gateway.run: inbound message: platform=local ...      gateway/run_turn.py:172
agent.turn_context: conversation turn: ... history=0  agent/turn_context.py:1278
agent.conversation_loop: API call #1 ... out=30       agent/turn_usage.py:280      ← model ตอบ tool_use
tools.terminal_tool: Creating new local environment   tools/terminal_tool.py:1394
agent.tool_executor: tool terminal completed (0.16s, 73 chars)  agent/tool_executor.py:1134
agent.conversation_loop: API call #2 ...              agent/turn_usage.py:280      ← ส่ง tool_result กลับ
agent.conversation_loop: Turn ended ... api_calls=2/500 tool_turns=1   agent/turn_finalizer.py:384
gateway.run: response ready ...                       gateway/run_turn_persistence.py:164
tui_gateway.ws: ws closed ...                         tui_gateway/ws.py:768
```
**ทำไมถามครั้งเดียวแต่เรียก model 2 ครั้ง:** model ตอบกลับเป็น `tool_use` (ขอให้รัน `date`) Hermes รันให้ แล้วส่งประวัติ + `tool_use` + `tool_result` กลับไปถามใหม่ ใน state.db จึงมี 4 ข้อความ: user → assistant (ว่าง, มี `tool_calls`) → tool → assistant
**เจอจริงบน Windows (2026-12-11):** (1) ทุกครั้งที่ Hermes เปิดฐานข้อมูล SQLite บน bind mount จะเขียน `WARNING hermes_state: <db>: database directory is on a cross-VM filesystem (virtiofs/9p …) … journal_mode=DELETE is used instead` ครั้งเดียวต่อไฟล์ต่อ process (`sqlite_support.py:662`) ยืนยันเรื่อง WAL ของบท 20-21 และไม่ต้องแก้ · (2) บรรทัด `API call #1: ... in=16546 out=152 ... write=16542`: `in` = token ขาเข้าทั้งหมด, `write` = ส่วนที่เขียนลง prompt cache (`agent/turn_usage.py:273`) · ใน state.db คอลัมน์ `input_tokens` นับเฉพาะส่วนที่ไม่ได้มาจาก cache (Anthropic รายงานแยก `agent/usage_pricing.py:733`) จึงเห็นเลขเล็กอย่าง 6
**⚠ DEBUG กับความเป็นส่วนตัว:** ระดับ DEBUG จดบรรทัด `anthropic._base_client: Request options: {... 'json_data': ...}` ที่มี system prompt, tool schema และข้อความของคุณทั้งก้อน · cloud ค้นแล้วไม่พบ key ในไฟล์ แต่**อย่าแชร์ agent.log ที่เป็น DEBUG ทั้งไฟล์** และคืนค่าเป็น INFO หลังใช้เสร็จ
**Docker สองความหมาย:** tool `terminal` ในบทนี้รันใน container ของ Hermes เอง (backend `local` ดูจาก log `Creating new local environment`) นี่ยังเป็น (ก) Hermes รันใน Docker · การให้ tool ไปรันใน container แยก (ข) อยู่ใน phase tools/security


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/24-read-logs.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b48`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **gateway (python, user hermes) → setup_logging() + RedactingFormatter** (gateway เริ่ม → setup_logging()): ตอนเริ่ม Hermes ตั้งคนจดบันทึกไว้ 3 คน แต่ละคนรับคนละระดับ และทุกคนปิดรหัสลับก่อนจด · *เปรียบเทียบ:* เหมือนสมุดรายวัน สมุดเรื่องร้องเรียน และสมุดแผนกหน้าร้าน
   - ▶ ข้อมูลเข้า:
      ```text
      config.yaml:
      logging:
        level: INFO      (ค่าเริ่มต้น)
        max_size_mb: 5
        backup_count: 3
      ```
   - ◀ ข้อมูลออก:
      ```text
      เปิดไฟล์ 3 ตัว:
      agent.log   รับ INFO ขึ้นไป
      errors.log  รับ WARNING ขึ้นไป
      gateway.log รับเฉพาะ logger ของ gateway
      ```
2. **agent loop (ใน gateway) → setup_logging() + RedactingFormatter** (ทุกขั้นของ agent loop ส่งบรรทัด log): แต่ละบรรทัดมีเวลา ระดับ [session] logger ข้อความ (`_LOG_FORMAT` `:107`)
   - ▶ ข้อมูลเข้า:
      ```text
      agent loop แจ้งเหตุการณ์: "เรียก model ครั้งที่ 1 เสร็จ"
      logger=agent.conversation_loop  level=INFO  session=local-dad6d020…
      ```
   - ◀ ข้อมูลออก:
      ```text
      บรรทัดที่จัดรูปแบบแล้ว:
      2026-12-10 04:15:09,666 INFO [local-dad6d020…] agent.conversation_loop: API call #1: ... in=1500 out=30
      ```
3. **setup_logging() + RedactingFormatter → logs\agent.log (ทุกเรื่อง, ระดับตาม config)** (agent.log: ทุกอย่าง): setup_logging() + RedactingFormatter → logs\agent.log (ทุกเรื่อง, ระดับตาม config)
   - ▶ ข้อมูลเข้า:
      ```text
      บรรทัด INFO ข้างบน
      ```
   - ◀ ข้อมูลออก:
      ```text
      ต่อท้าย agent.log (INFO ≥ INFO ผ่าน)
      ```
4. **setup_logging() + RedactingFormatter → logs\errors.log (WARNING ขึ้นไป)** (errors.log: WARNING ขึ้นไป): setup_logging() + RedactingFormatter → logs\errors.log (WARNING ขึ้นไป)
   - ▶ ข้อมูลเข้า:
      ```text
      บรรทัด INFO ข้างบน และบรรทัด
      WARNING gateway.run: Shutdown context: signal=SIGTERM ...
      ```
   - ◀ ข้อมูลออก:
      ```text
      errors.log ได้เฉพาะบรรทัด WARNING
      บรรทัด INFO ถูกทิ้ง (ต่ำกว่า WARNING)
      ```
5. **setup_logging() + RedactingFormatter → logs\gateway.log (เฉพาะ gateway)** (gateway.log: เฉพาะ gateway): setup_logging() + RedactingFormatter → logs\gateway.log (เฉพาะ gateway)
   - ▶ ข้อมูลเข้า:
      ```text
      บรรทัดจาก gateway.platforms.api_server และจาก agent.conversation_loop
      ```
   - ◀ ข้อมูลออก:
      ```text
      gateway.log ได้เฉพาะบรรทัดที่ logger ขึ้นต้นด้วย gateway
      API server listening on http://127.0.0.1:8642
      ```
6. **gateway (python, user hermes) → stdout/stderr ของ container (docker compose logs)** (stdout/stderr → docker compose logs): s6, banner, WARNING บางส่วน
   - ▶ ข้อมูลเข้า:
      ```text
      gateway พิมพ์ banner และ WARNING ออก stdout/stderr
      ```
   - ◀ ข้อมูลออก:
      ```text
      docker compose logs แสดง:
      hermes-1  | ☤ Hermes Gateway Starting...
      (ไม่มีบรรทัด INFO ของ agent loop)
      ```
7. **CMD หน้าต่างที่ 2 (เฝ้า log) → hermes logs (ตัวอ่าน log)** (hermes logs -f เฝ้าท้ายไฟล์): `_follow_log()` `hermes_cli/logs.py:296`
   - ▶ ข้อมูลเข้า:
      ```text
      หน้าต่างที่ 2 พิมพ์:
      docker compose exec hermes hermes logs -f
      ```
   - ◀ ข้อมูลออก:
      ```text
      พิมพ์ 50 บรรทัดท้ายของ agent.log แล้วค้างรอ
      มีบรรทัดใหม่เมื่อไรก็พิมพ์ต่อทันที
      ```
8. **CMD (cmd.exe) → gateway (python, user hermes)** (ถามแบบใช้ tool): CMD (cmd.exe) → gateway (python, user hermes)
   - ▶ ข้อมูลเข้า:
      ```text
      หน้าต่างที่ 1 พิมพ์:
      hermes chat -q "Use the terminal tool to run the date command, then tell me the date." --oneshot
      ```
   - ◀ ข้อมูลออก:
      ```text
      gateway รับงาน: log
      inbound message: platform=local ... msg_len=69
      ```
9. **agent loop (ใน gateway) → Anthropic API** (API call #1 → tool_use): agent loop (ใน gateway) → Anthropic API
   - ▶ ข้อมูลเข้า:
      ```text
      POST /v1/messages
      "messages": [{"role": "user", "content": "Use the terminal tool to run the date command, then tell me the date."}]
      + tools 18 ตัว (มี terminal)
      ```
   - ◀ ข้อมูลออก:
      ```text
      model ยังไม่ตอบเป็นข้อความ แต่ขอใช้ tool:
      {"type": "tool_use", "name": "terminal", "input": {"command": "date"}}
      ```
10. **agent loop (ใน gateway) → tool terminal (backend local)** (รัน date): `agent/tool_executor.py:1134`
   - ▶ ข้อมูลเข้า:
      ```text
      tool terminal ได้คำสั่ง:
      {"command": "date"}
      ```
   - ◀ ข้อมูลออก:
      ```text
      {"output": "Thu Dec 10 04:15:09 UTC 2026", "exit_code": 0, "error": null}
      log: tool terminal completed (0.16s, 73 chars)
      ```
11. **agent loop (ใน gateway) → Anthropic API** (API call #2 + tool_result): agent loop (ใน gateway) → Anthropic API
   - ▶ ข้อมูลเข้า:
      ```text
      POST /v1/messages ครั้งที่ 2:
      [user คำถาม] + [assistant tool_use date] + [user tool_result "Thu Dec 10 04:15:09 UTC 2026"]
      ```
   - ◀ ข้อมูลออก:
      ```text
      model ตอบเป็นข้อความสุดท้าย (บอกวันที่)
      log: Turn ended ... api_calls=2/500 tool_turns=1
      ```
12. **logs\agent.log (ทุกเรื่อง, ระดับตาม config) → CMD หน้าต่างที่ 2 (เฝ้า log)** (บรรทัดใหม่ไหลขึ้นหน้าต่าง 2): logs\agent.log (ทุกเรื่อง, ระดับตาม config) → CMD หน้าต่างที่ 2 (เฝ้า log)
   - ▶ ข้อมูลเข้า:
      ```text
      บรรทัดใหม่ใน agent.log ระหว่าง turn
      ```
   - ◀ ข้อมูลออก:
      ```text
      หน้าต่างที่ 2 เห็นสด ๆ ตามลำดับ:
      ws accepted → inbound message → conversation turn → API call #1
      → tool terminal completed → API call #2 → Turn ended → response ready → ws closed
      ```
13. **CMD (cmd.exe) → hermes-data\config.yaml (logging.level)** (logging.level DEBUG + restart): ระดับ DEBUG ทำให้จดละเอียดถึงคำขอ HTTP แต่ไฟล์โตเร็วและมีบทสนทนาทั้งก้อน ใช้ตอนตามหาปัญหาแล้วคืนค่าเป็น INFO · *เปรียบเทียบ:* เหมือนเปิดเครื่องบันทึกเสียงทุกสายเฉพาะตอนสืบเรื่อง
   - ▶ ข้อมูลเข้า:
      ```text
      hermes config set logging.level DEBUG
      docker compose restart
      hermes chat -q "Debug test: reply with one word." --oneshot
      ```
   - ◀ ข้อมูลออก:
      ```text
      config.yaml: logging.level: DEBUG
      agent.log มีบรรทัด DEBUG 341 บรรทัด เช่น
      DEBUG anthropic._base_client: Sending HTTP Request: POST .../v1/messages
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| บรรทัด log | ข้อความ 1 บรรทัด | `เวลา ระดับ[ session] logger: ข้อความ` (`_LOG_FORMAT` `hermes_logging.py:107`) | ทุกส่วนของ Hermes ผ่าน `logging` | `hermes logs`, คุณ | `/opt/data/logs/*.log` | `hermes-data\logs\*.log` |
| ระดับ (levelname) | `DEBUG`/`INFO`/`WARNING`/`ERROR`/`CRITICAL` | ความสำคัญ ใช้กรองด้วย `--level` | ผู้เขียน log | `_LEVEL_ORDER` `hermes_cli/logs.py:79` | - | - |
| session tag | `[local-…]` หรือไม่มี | บรรทัดนี้เกิดในห้องไหน ใช้กรองด้วย `--session` | record factory `hermes_logging.py:263` | `hermes logs --session` | - | - |
| ชื่อ logger | string มีจุด | โมดูลที่เขียน · ใช้แยก component | Python `logging.getLogger(__name__)` | `--component` (`COMPONENT_PREFIXES` `:330`) | - | - |
| `agent.log` | ข้อความ | ทุก logger ตามระดับที่ตั้ง | `setup_logging()` `:427` | `hermes logs` | `/opt/data/logs/agent.log` | `hermes-data\logs\agent.log` |
| `errors.log` | ข้อความ | WARNING ขึ้นไป | `:428` | `hermes logs errors` | `/opt/data/logs/errors.log` | `hermes-data\logs\errors.log` |
| `gateway.log` | ข้อความ | เฉพาะ component gateway | `:429` (mode gateway) | `hermes logs gateway` | `/opt/data/logs/gateway.log` | `hermes-data\logs\gateway.log` |
| `agent.log.1` … `.3` | ข้อความ | ไฟล์เก่าที่หมุนออกเมื่อเกินขนาด | rotating handler | คุณ | `/opt/data/logs/` | `hermes-data\logs\` |
| `logging.level` / `max_size_mb` / `backup_count` | string / int / int | ระดับของ agent.log และการหมุนไฟล์ (INFO / 5 / 3) | `hermes config set` | `_read_logging_config()` `:1057` ตอนเริ่ม | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| `messages.role = tool` | แถวใน state.db | ผลของ tool เป็น JSON (`output`, `exit_code`, `error`) | agent loop หลังรัน tool | agent loop รอบถัดไป | `/opt/data/state.db` | `hermes-data\state.db` |
| `messages.tool_calls` | JSON | คำขอใช้ tool ของ assistant (content ว่าง) | agent loop | agent loop, export | state.db | state.db |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `hermes_logging.py:3` (docstring), `:107` (`_LOG_FORMAT`), `:263` (`_install_session_record_factory()`), `:330` (`COMPONENT_PREFIXES`), `:381` (`setup_logging()`), `:427-429` (handler_specs), `:1057` (`_read_logging_config()`)
- `hermes_cli/config_defaults.py:1974` (`logging` defaults) · `agent/redact.py:1949` (`RedactingFormatter`)
- `hermes_cli/subcommands/logs.py:9` (`build_logs_parser()`) · `hermes_cli/main.py:2486` (`cmd_logs()`) · `hermes_cli/logs.py:35` (`LOG_FILES`), `:79`, `:157` (`tail_log()`), `:296` (`_follow_log()`), `:330` (`list_logs()`)
- `tui_gateway/ws.py:656`, `:768` · `gateway/run_turn.py:172` · `agent/turn_context.py:1278` · `agent/turn_usage.py:280` · `tools/terminal_tool.py:1394` · `agent/tool_executor.py:1134` · `agent/turn_finalizer.py:384` · `gateway/run_turn_persistence.py:164`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) **สองหน้าต่าง**: หน้าต่างแรกตลอดบท และหน้าต่าง `hermes-logs` สำหรับกล่อง 16, 17, 19 (เปิดในกล่อง 15) · ทุกกล่องอยู่ที่ `D:\hermes-learn\hermes-docker` (กล่อง 31-32 อยู่ใน container) · บทนี้ไม่สร้างไฟล์ใหม่ ใช้ `lab23\peek_state.py` v2 ของบท 23 · **กล่อง 18 และ 25 เรียก Claude จริง (มีค่าใช้จ่าย)**

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกคำสั่ง `docker compose` ของบทนี้ต้องรันข้าง `compose.yaml` ของ Hermes
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยืนยันบน Windows แล้ว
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

1. **ทำไปเพื่ออะไร:** ให้สัญลักษณ์ใน log (เช่น `✓`, `—`, `☤`) ขึ้นจอถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```
4. **อธิบาย:** `chcp 65001` = ใช้ code page UTF-8 ในหน้าต่างนี้ (บท 23 ขั้นที่ 2) · เปลี่ยนอะไร: การแสดงผลของหน้าต่างนี้เท่านั้น
5. **ผลที่ควรเห็น:** 
   ```text
   Active code page: 65001
   ```
6. **ถ้า error:** undo: ปิดหน้าต่าง หรือ `chcp` กลับเป็นเลขเดิม
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (เปลี่ยน code page): เคยอธิบายแล้วในบท 23

#### ขั้นที่ 3: เริ่ม Hermes

1. **ทำไปเพื่ออะไร:** ปลุก container เดิมที่บท 23 stop ไว้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose start
   ```
4. **อธิบาย:** `start` = เริ่ม container ที่มีอยู่แล้ว (บท 22) · gateway ตอนเริ่มจะเรียก `setup_logging()` เปิดไฟล์ log ใหม่ (ต่อท้ายไฟล์เดิม) · เปลี่ยนอะไร: container กลับมาวิ่ง และ log ได้บรรทัดบูตเพิ่ม
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** `has no container to start` = ใช้ `docker compose up -d` · `error during connect` = เปิด Docker Desktop ก่อน · undo: `docker compose stop`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6-overlay /init (PID 1) → gateway (python, user hermes) → setup_logging() + RedactingFormatter → hermes-data\logs\ ↔ /opt/data/logs
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งเริ่ม): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (start container เดิม): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → s6-overlay /init (PID 1)** (/init เริ่มใหม่): บท 21
   - ④ **s6-overlay /init (PID 1) → gateway (python, user hermes)** (เริ่ม gateway): s6-overlay /init (PID 1) → gateway (python, user hermes)
   - ⑤ **gateway (python, user hermes) → setup_logging() + RedactingFormatter** (ตั้งระบบ log): Hermes จดบันทึกลงสมุดหลายเล่มพร้อมกัน แต่ละเล่มรับคนละระดับความสำคัญ เล่มใหญ่จดทุกอย่าง เล่ม errors จดเฉพาะเรื่องผิดปกติ เล่ม gateway จดเฉพาะงานของ gateway · *เปรียบเทียบ:* เหมือนร้านที่มีสมุดรายวัน สมุดเรื่องร้องเรียน และสมุดของแผนกหน้าร้านแยกกัน
   - ⑥ **setup_logging() + RedactingFormatter → hermes-data\logs\ ↔ /opt/data/logs** (เขียนต่อท้ายไฟล์): ไฟล์อยู่ใน `/opt/data/logs` = `hermes-data\logs`

#### ขั้นที่ 4: รอให้ขึ้น Up

1. **ทำไปเพื่ออะไร:** ยืนยันว่า container วิ่งอยู่ก่อนอ่าน log
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose ps
   ```
4. **อธิบาย:** รอราว 30 วินาทีหลัง start · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** STATUS ขึ้นต้นด้วย `Up`
   ```text
   NAME                    IMAGE                                          COMMAND                  SERVICE   CREATED        STATUS          PORTS
   hermes-learn-hermes-1   nousresearch/hermes-agent:v0.23.6@sha256:0b…   "/opt/hermes/docker/…"   hermes    xx hours ago   Up 30 seconds
   ```
6. **ถ้า error:** `Restarting` = แปะ `docker compose logs --tail 50` กลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอรายการ): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตอบสถานะ): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 5: ดูไฟล์ log จากฝั่ง Windows 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า Hermes เก็บ log เป็นไฟล์ธรรมดาใน `hermes-data\logs` ที่เปิดอ่านได้จาก Windows
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   dir D:\hermes-learn\hermes-data\logs
   ```
4. **อธิบาย:** `dir` = รายการไฟล์ · `logs` อยู่ใน `hermes-data` ที่ bind mount เป็น `/opt/data` (บท 20) · ไฟล์หลัก 3 ตัวมาจาก `setup_logging()` (`hermes_logging.py:427-429`): **`agent.log`** ทุกเรื่องตั้งแต่ระดับที่ตั้งไว้ (ค่าเริ่ม INFO), **`errors.log`** เฉพาะ WARNING ขึ้นไป, **`gateway.log`** เฉพาะบรรทัดของ component gateway · `container-boot.log` มาจาก boot hook (บท 21) · `gateway-*-diag.log` = บันทึกตอน gateway ปิด · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ขนาดไฟล์ต่างจากตัวอย่าง (ขึ้นกับว่ารันมากี่ครั้ง) · ถ้ามี `agent.log.1` = ไฟล์ถูกหมุน (rotate) แล้ว ดูหัวข้อ 4
   ```text
    Directory of D:\hermes-learn\hermes-data\logs
   
   12/11/26  09:29 AM           107,303 agent.log
   12/11/26  09:28 AM               700 container-boot.log
   12/08/26  01:42 PM    <DIR>          curator
   12/11/26  07:20 AM             4,635 default-plugins.log
   12/11/26  09:29 AM            17,075 errors.log
   12/11/26  09:28 AM             3,678 gateway-exit-diag.log
   12/11/26  07:32 AM             5,760 gateway-shutdown-diag.log
   12/11/26  09:29 AM            22,341 gateway.log
   12/08/26  01:42 PM    <DIR>          gateways
   12/08/26  01:42 PM                 0 gateway_faulthandler.log
   12/11/26  07:21 AM    <DIR>          update_receipts
                  8 File(s)        161,492 bytes
   ```
   - 1. 👀 สังเกต `107,303 agent.log`: จดขนาดไว้ เทียบกับขั้นที่ 33
   - 2. 👀 สังเกต `17,075 errors.log`: ไฟล์เฉพาะเรื่องผิดปกติ
   - 3. 👀 สังเกต `22,341 gateway.log`: ไฟล์เฉพาะงานของ gateway
   📋 แปะผลนี้
6. **ถ้า error:** `File Not Found` = path ผิด ลอง `dir D:\hermes-learn\hermes-data`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\logs\ ↔ /opt/data/logs
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (อ่านรายการไฟล์บน D:): ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\logs\ ↔ /opt/data/logs** (โฟลเดอร์เดียวกับ /opt/data/logs): log คือสมุดบันทึกที่โปรแกรมเขียนเองว่าทำอะไรไปเมื่อไร แต่ละบรรทัดมีเวลา ระดับความสำคัญ ชื่อส่วนของโปรแกรม และข้อความ เปิดอ่านด้วย Notepad หรือ VS Code ได้ เพราะเป็นข้อความธรรมดา · *เปรียบเทียบ:* เหมือนสมุดบันทึกเวรยามที่จดทุกเหตุการณ์พร้อมเวลา

#### ขั้นที่ 6: ให้ Hermes บอกรายการ log เอง 📋

1. **ทำไปเพื่ออะไร:** รู้จักคำสั่ง `hermes logs` ซึ่งจะใช้ตลอดบท
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes logs list
   ```
4. **อธิบาย:** `hermes logs` = ตัวอ่าน log ในตัว Hermes (parser `hermes_cli/subcommands/logs.py:9` `build_logs_parser()` → `cmd_logs()` `hermes_cli/main.py:2486` → `tail_log()` `hermes_cli/logs.py:157`) ทำงานเหมือน `type` + `findstr` แต่รู้จักรูปแบบบรรทัด log ของ Hermes จึงกรองตามระดับ, session, component และเวลาได้ · รันผ่าน shim เป็น user hermes (บท 22) · `list` = แสดงไฟล์ใน `logs/` พร้อมขนาดและเวลาที่แก้ล่าสุด (`list_logs()` `hermes_cli/logs.py:330`) · `~/.` ในหัวข้อ = `HERMES_HOME` คือ `/opt/data` (การแสดง path แบบย่อของ Hermes) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   Log files in ~/./logs/:
   
     agent.log                  105.0KB   just now
     container-boot.log            700B   2m ago
     default-plugins.log          4.5KB   2h ago
     errors.log                  16.7KB   1m ago
     gateway-exit-diag.log        3.6KB   2m ago
     gateway-shutdown-diag.log    5.6KB   1h ago
     gateway.log                 21.8KB   1m ago
     gateway_faulthandler.log        0B   2026-12-08
   ```
   - 1. 👀 สังเกต `⚠ install out of sync`: ขึ้นทุกครั้งที่สั่ง `hermes` ผ่าน exec ไม่ต้องแก้ (บท 22)
   - 2. 👀 สังเกต `~/./logs/`: `~/.` คือ HERMES_HOME = `/opt/data`
   📋 แปะผลนี้
6. **ถ้า error:** `service "hermes" is not running` = ทำขั้นที่ 3 ก่อน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log) → hermes-data\logs\ ↔ /opt/data/logs
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): เจอ shim ก่อน (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log)** (สลับเป็น user hermes): `s6-setuidgid hermes`
   - ⑤ **hermes logs (ตัวอ่าน log) → hermes-data\logs\ ↔ /opt/data/logs** (อ่านไฟล์แล้วกรอง): `list_logs()` `hermes_cli/logs.py:330` สแกนโฟลเดอร์
   - ⑥ **hermes-data\logs\ ↔ /opt/data/logs → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 7: อ่าน 15 บรรทัดท้ายของ agent.log

1. **ทำไปเพื่ออะไร:** อ่านรูปแบบของหนึ่งบรรทัด log ให้ออก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes logs -n 15
   ```
4. **อธิบาย:** `hermes logs` = ตัวอ่าน log ในตัว Hermes (parser `hermes_cli/subcommands/logs.py:9` `build_logs_parser()` → `cmd_logs()` `hermes_cli/main.py:2486` → `tail_log()` `hermes_cli/logs.py:157`) ทำงานเหมือน `type` + `findstr` แต่รู้จักรูปแบบบรรทัด log ของ Hermes จึงกรองตามระดับ, session, component และเวลาได้ · รันผ่าน shim เป็น user hermes (บท 22) · ไม่ระบุชื่อไฟล์ = `agent` (ค่าเริ่ม `hermes_cli/subcommands/logs.py:33-37`) · `-n 15` = 15 บรรทัดท้าย (ค่าเริ่ม 50) · **อ่านหนึ่งบรรทัด:** `2026-12-10 04:14:30,622` เวลา (UTC ใน container) · `INFO` ระดับ · `gateway.run` ชื่อ logger = ไฟล์ Python ที่เขียน (`gateway/run.py`) · หลัง `:` = ข้อความ · รูปแบบนี้คือ `_LOG_FORMAT` (`hermes_logging.py:107`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดแรกเป็น `⚠ install out of sync` ทุกครั้ง (บท 22) · บรรทัด `WARNING hermes_state: ... cross-VM filesystem (virtiofs/9p ...)` คือ Hermes บอกว่าไม่ใช้ WAL บน bind mount ของ Windows (`sqlite_support.py:662`) เป็นเรื่องปกติ
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   --- ~/./logs/agent.log (last 15) ---
   2026-12-11 02:29:07,652 INFO gateway.run: Cron scheduler will tick 1 profile(s): ['default']
   2026-12-11 02:29:07,683 INFO gateway.run: Gateway housekeeping started (interval=60s)
   2026-12-11 02:29:07,724 WARNING hermes_state: cron/executions.db: database directory is on a cross-VM filesystem (virtiofs/9p — typical for Docker Desktop / OrbStack / Podman host bind mounts). SQLite WAL shared-memory is not coherent across the VM boundary and can silently corrupt the database, so journal_mode=DELETE is used instead. …
   2026-12-11 02:29:09,942 WARNING hermes_state: kanban.db (kanban.db): database directory is on a cross-VM filesystem (virtiofs/9p — typical for Docker Desktop / OrbStack / Podman host bind mounts). SQLite WAL shared-memory is not coherent across the VM boundary and can silently corrupt the database, so journal_mode=DELETE is used instead. …
   2026-12-11 02:29:10,361 INFO hermes_cli.web_server: Mounted plugin API routes: /api/plugins/kanban/
   2026-12-11 02:30:08,113 INFO hermes_cli.mem_trim: memory trim: reason=messaging gateway housekeeping malloc_trim=1 ...
   (… ตัดเหลือ 6 จาก 15 บรรทัด)
   ```
   - 1. 👀 สังเกต `INFO gateway.run: Cron scheduler`: อ่านเป็น 4 ส่วน: เวลา · ระดับ · logger · ข้อความ
   - 2. 👀 สังเกต `WARNING hermes_state: cron/executions.db: database directory is on a cross-VM filesystem`: ยืนยันเรื่อง 9p จากบท 20-21: Hermes ไม่เปิด WAL บน bind mount ของ Windows ใช้ `journal_mode=DELETE` แทน เป็นคำเตือนปกติ
6. **ถ้า error:** บรรทัดไทย/สัญลักษณ์เพี้ยน = ทำขั้นที่ 2
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): เจอ shim ก่อน (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log)** (สลับเป็น user hermes): `s6-setuidgid hermes`
   - ⑤ **hermes logs (ตัวอ่าน log) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)** (อ่านไฟล์แล้วกรอง): หนึ่งบรรทัด log มี 4 ส่วนเสมอ: เวลา, ระดับ (DEBUG/INFO/WARNING/ERROR), ชื่อส่วนของโปรแกรมที่เขียน และข้อความ ถ้าบรรทัดนั้นเกิดระหว่างคุยในห้องไหน จะมี [id ห้อง] แทรกหลังระดับด้วย · *เปรียบเทียบ:* เหมือนบรรทัดในสมุดเวร: เวลา / ความด่วน / ใครจด / เกิดอะไร
   - ⑥ **logs\agent.log (ทุกเรื่อง, ระดับตาม config) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 8: อ่าน errors.log 📋

1. **ทำไปเพื่ออะไร:** ดูเฉพาะเรื่องที่ Hermes เห็นว่าผิดปกติ (WARNING ขึ้นไป)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes logs errors -n 20
   ```
4. **อธิบาย:** `hermes logs` = ตัวอ่าน log ในตัว Hermes (parser `hermes_cli/subcommands/logs.py:9` `build_logs_parser()` → `cmd_logs()` `hermes_cli/main.py:2486` → `tail_log()` `hermes_cli/logs.py:157`) ทำงานเหมือน `type` + `findstr` แต่รู้จักรูปแบบบรรทัด log ของ Hermes จึงกรองตามระดับ, session, component และเวลาได้ · รันผ่าน shim เป็น user hermes (บท 22) · `errors` = อ่าน `errors.log` (ชื่อย่อจาก `LOG_FILES` `hermes_cli/logs.py:35`) · ไฟล์นี้รับเฉพาะ WARNING/ERROR/CRITICAL (`hermes_logging.py:428`) · **WARNING ไม่ได้แปลว่าพัง** เช่น `Shutdown context: signal=SIGTERM ... parent_name=s6-supervise` = gateway ถูกสั่งปิดตามปกติตอน `stop` (บท 21) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ของจริงบน Windows ไม่ควรมีบรรทัด `refusing anthropic explicit base_url` (เกิดจาก mock ใน cloud) · `Title generation failed` ก็เกิดจาก mock เช่นกัน · ถ้าของคุณมี ERROR ให้แปะมาดูด้วยกัน
   ```text
   --- ~/./logs/errors.log (last 20) ---
   2026-12-10 04:03:18,567 WARNING gateway.run: Shutdown context: signal=SIGTERM under_systemd=no supervisor=none parent_pid=157 parent_name=s6-supervise loadavg_1m=0.38
   2026-12-10 04:04:59,449 WARNING agent.title_generator: Title generation failed: No LLM provider configured for task=title_generation provider=auto. Run: hermes setup
   2026-12-10 04:05:07,051 WARNING agent.prompt_refresh: Prompt refresh epoch read failed (session=local-03a987f7…); reusing the stored prompt.
   Traceback (most recent call last):
     File "/opt/hermes/agent/prompt_refresh.py", line 39, in requested_epoch
       epoch = reader(session_id)
     File "/opt/hermes/hermes_cli/gateway_session_store.py", line 133, in refused
       raise GatewayClientError(f"{name} is not on the gateway session yet; nothing was written")
   hermes_cli.gateway_client.GatewayClientError: prompt_refresh_epoch is not on the gateway session yet; nothing was written
   2026-12-10 04:05:16,101 WARNING gateway.run: Shutdown context: signal=SIGTERM under_systemd=no supervisor=none parent_pid=172 parent_name=s6-supervise loadavg_1m=0.62
   (cloud มีอีก 6 บรรทัด WARNING ของ agent.auxiliary_client ที่เกิดจาก mock: refusing anthropic explicit base_url … ของจริงไม่ควรมี)
   ```
   - 1. 👀 สังเกต `WARNING gateway.run: Shutdown context: signal=SIGTERM`: WARNING ไม่ได้แปลว่าพัง บรรทัดนี้คือการปิดตามปกติตอน `stop`
   - 2. 👀 สังเกต `Traceback (most recent call last):`: บรรทัด Traceback ไม่มีเวลา เป็นส่วนต่อของบรรทัด WARNING ด้านบน
   📋 แปะผลนี้
6. **ถ้า error:** ไฟล์ว่าง = ดี ยังไม่มีอะไรผิดปกติ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log) → logs\errors.log (WARNING ขึ้นไป)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): เจอ shim ก่อน (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log)** (สลับเป็น user hermes): `s6-setuidgid hermes`
   - ⑤ **hermes logs (ตัวอ่าน log) → logs\errors.log (WARNING ขึ้นไป)** (อ่านไฟล์แล้วกรอง): Hermes เขียนบรรทัดเดียวกันลงหลายไฟล์ได้: บรรทัด WARNING จะอยู่ทั้งใน agent.log และ errors.log ไฟล์ errors จึงเป็นทางลัดไว้ดูเฉพาะปัญหา ไม่ต้องไล่อ่านทั้งก้อน · *เปรียบเทียบ:* เหมือนถ่ายสำเนาใบแจ้งปัญหาไปเก็บในแฟ้มแยก
   - ⑥ **logs\errors.log (WARNING ขึ้นไป) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 9: อ่าน gateway.log 📋

1. **ทำไปเพื่ออะไร:** ดูเฉพาะงานของ gateway: เปิด platform, เตรียม model, เตรียม tool
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes logs gateway -n 15
   ```
4. **อธิบาย:** `hermes logs` = ตัวอ่าน log ในตัว Hermes (parser `hermes_cli/subcommands/logs.py:9` `build_logs_parser()` → `cmd_logs()` `hermes_cli/main.py:2486` → `tail_log()` `hermes_cli/logs.py:157`) ทำงานเหมือน `type` + `findstr` แต่รู้จักรูปแบบบรรทัด log ของ Hermes จึงกรองตามระดับ, session, component และเวลาได้ · รันผ่าน shim เป็น user hermes (บท 22) · `gateway` = อ่าน `gateway.log` · ไฟล์นี้เปิดเฉพาะเมื่อโปรแกรมรันเป็น gateway (`mode="gateway"`) และรับเฉพาะ logger ที่ขึ้นต้นด้วย `gateway`, `hermes_plugins`, `plugins.platforms` (`COMPONENT_PREFIXES` `hermes_logging.py:330`) · บรรทัดน่าสนใจ: `API server listening on http://127.0.0.1:8642` = platform `api_server` ฟังเฉพาะใน container (บท 72 จะใช้), `Turn machinery warmed ... 19 tool schema(s)` = เตรียม tool ไว้ก่อนมีคนคุย · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   --- ~/./logs/gateway.log (last 15) ---
   2026-12-11 02:29:01,106 INFO gateway.run: Secret redaction: ENABLED (tool output, logs, and chat responses are scrubbed before delivery)
   2026-12-11 02:29:01,690 INFO gateway.platforms.api_server: [Api_Server] API server listening on http://127.0.0.1:8642 (model: hermes-agent)
   2026-12-11 02:29:01,771 INFO gateway.run: ✓ api_server connected
   2026-12-11 02:29:02,337 INFO gateway.run: Gateway running with 1 platform(s)
   2026-12-11 02:29:04,414 INFO gateway.run: Model context warmed: claude-opus-5-5 -> 1000000 tokens (detected)
   2026-12-11 02:29:04,415 INFO gateway.run: Turn machinery warmed in 3.0s (19 tool schema(s) materialized)
   (… ตัดเหลือ 6 จาก 15 บรรทัด)
   ```
   - 1. 👀 สังเกต `API server listening on http://127.0.0.1:8642`: platform api_server ฟังเฉพาะใน container
   - 2. 👀 สังเกต `claude-opus-5-5`: model ที่คุณตั้งไว้
   - 3. 👀 สังเกต `19 tool schema(s) materialized`: เตรียม tool ไว้ก่อนมีคนคุย
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีไฟล์ = gateway ยังไม่เคยเริ่ม ดู `hermes status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log) → logs\gateway.log (เฉพาะ gateway)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): เจอ shim ก่อน (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log)** (สลับเป็น user hermes): `s6-setuidgid hermes`
   - ⑤ **hermes logs (ตัวอ่าน log) → logs\gateway.log (เฉพาะ gateway)** (อ่านไฟล์แล้วกรอง): `_ComponentFilter(COMPONENT_PREFIXES["gateway"])`
   - ⑥ **logs\gateway.log (เฉพาะ gateway) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 10: เทียบกับ docker compose logs 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า log ของ Docker (stdout ของ container) คนละอย่างกับไฟล์ log ของ Hermes
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose logs --tail 20 hermes
   ```
4. **อธิบาย:** `docker compose logs` = อ่านสิ่งที่ process ใน container พิมพ์ออกหน้าจอ (stdout/stderr) ซึ่ง Docker เก็บไว้เอง (บท 11) · `--tail 20` = 20 บรรทัดท้าย · `hermes` = ชื่อ service · **ต่างจาก `hermes logs`:** ที่นี่เห็นแค่ข้อความของ s6, banner และบรรทัด WARNING บางส่วน ไม่เห็นบรรทัด INFO ของ agent loop เลย ส่วนไฟล์ใน `hermes-data\logs` มีครบ · ทำไม WARNING ออกจอด้วย: ยังไม่ยืนยันว่ามาจาก handler ตัวไหน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ไม่มีบรรทัด `conversation turn` / `API call` · บน Windows จะเห็นคำเตือน 9p ของฐานข้อมูลแต่ละไฟล์ · **ใช้ `docker compose logs` ตอน container บูตไม่ขึ้น ใช้ `hermes logs` ตอนอยากรู้ว่า agent ทำอะไร**
   ```text
   hermes-1  | → gateway is now running under s6 supervision (auto-restart on crash,
   hermes-1  | ┌─────────────────────────────────────────────────────────┐
   hermes-1  | │           ☤ Hermes Gateway Starting...                 │
   hermes-1  | └─────────────────────────────────────────────────────────┘
   hermes-1  | 2026-12-11 02:28:58,429 WARNING hermes_state: state.db: database directory is on a cross-VM filesystem (virtiofs/9p — typical for Docker Desktop / OrbStack / Podman host bind mounts). SQLite WAL shared-memory is not coherent across the VM boundary and can silently corrupt the database, so journal_mode=DELETE is used instead. …
   hermes-1  | 2026-12-11 02:29:01,599 WARNING hermes_state: response_store.db: database directory is on a cross-VM filesystem (virtiofs/9p — typical for Docker Desktop / OrbStack / Podman host bind mounts). SQLite WAL shared-memory is not coherent across the VM boundary and can silently corrupt the database, so journal_mode=DELETE is used instead. …
   hermes-1  | 2026-12-11 02:29:07,724 WARNING hermes_state: cron/executions.db: database directory is on a cross-VM filesystem (virtiofs/9p — typical for Docker Desktop / OrbStack / Podman host bind mounts). SQLite WAL shared-memory is not coherent across the VM boundary and can silently corrupt the database, so journal_mode=DELETE is used instead. …
   (… 20 บรรทัด · ไม่มีบรรทัด INFO ของ agent loop เลย)
   ```
   - 1. 👀 สังเกต `hermes-1  | → gateway`: นำหน้าด้วยชื่อ service = มาจาก stdout/stderr ของ container
   - 2. 👀 สังเกต `WARNING hermes_state: state.db`: WARNING ออกจอด้วย แต่ไม่มี INFO ของ agent loop
   📋 แปะผลนี้
6. **ถ้า error:** ว่าง = container เพิ่ง `down` แล้ว `up` ใหม่ (Docker ล้าง log ของ container เก่า)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → stdout/stderr ของ container (docker compose logs)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอ log ของ container): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (อ่าน log ที่ Docker เก็บ): Docker เก็บ stdout/stderr ของ PID 1 และลูก ๆ
   - ③ **Docker Engine (WSL2) → stdout/stderr ของ container (docker compose logs)** (stdout/stderr): มี log สองชั้น: ชั้น Docker เก็บเฉพาะที่โปรแกรมพิมพ์ออกจอ ส่วนชั้น Hermes เขียนลงไฟล์เองอย่างละเอียด สองชั้นนี้เก็บคนละที่และละเอียดไม่เท่ากัน · *เปรียบเทียบ:* เหมือนเสียงประกาศในร้าน (ได้ยินเฉพาะเรื่องใหญ่) กับสมุดบันทึกหลังร้าน (จดทุกอย่าง)

#### ขั้นที่ 11: กรองตามระดับ: --level WARNING

1. **ทำไปเพื่ออะไร:** ดูเฉพาะบรรทัดที่ระดับ WARNING ขึ้นไปจาก agent.log
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes logs --level WARNING -n 10
   ```
4. **อธิบาย:** `hermes logs` = ตัวอ่าน log ในตัว Hermes (parser `hermes_cli/subcommands/logs.py:9` `build_logs_parser()` → `cmd_logs()` `hermes_cli/main.py:2486` → `tail_log()` `hermes_cli/logs.py:157`) ทำงานเหมือน `type` + `findstr` แต่รู้จักรูปแบบบรรทัด log ของ Hermes จึงกรองตามระดับ, session, component และเวลาได้ · รันผ่าน shim เป็น user hermes (บท 22) · `--level WARNING` = แสดงเฉพาะระดับนี้ขึ้นไป (ลำดับ `DEBUG < INFO < WARNING < ERROR < CRITICAL` จาก `_LEVEL_ORDER` `hermes_cli/logs.py:79`) · บรรทัด Traceback ที่ไม่มีระดับจะติดมากับบรรทัดก่อนหน้า · ผลจึงคล้าย `errors.log` แต่กรองจาก `agent.log` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   --- ~/./logs/agent.log [level>=WARNING] (last 10) ---
   hermes_cli.gateway_client.GatewayClientError: prompt_refresh_epoch is not on the gateway session yet; nothing was written
   2026-12-11 00:32:44,504 WARNING gateway.run: Shutdown context: signal=SIGTERM under_systemd=no supervisor=none parent_pid=185 parent_name=s6-supervise loadavg_1m=0.87
   2026-12-11 02:28:58,429 WARNING hermes_state: state.db: database directory is on a cross-VM filesystem (virtiofs/9p — typical for Docker Desktop / OrbStack / Podman host bind mounts). SQLite WAL shared-memory is not coherent across the VM boundary and can silently corrupt the database, so journal_mode=DELETE is used instead. …
   (… อีก 4 บรรทัดแบบเดียวกันของ response_store.db, runs_idempotency.db, cron/executions.db, kanban.db)
   ```
   - 1. 👀 สังเกต `hermes_cli.gateway_client.GatewayClientError`: บรรทัดแรกเป็นท้าย Traceback ที่ติดมากับ WARNING ก่อนหน้า
   - 2. 👀 สังเกต `WARNING gateway.run: Shutdown context: signal=SIGTERM`: การปิดตามปกติตอน `stop`
6. **ถ้า error:** `Invalid --level` = พิมพ์ระดับผิด ใช้ตัวใหญ่ `DEBUG`/`INFO`/`WARNING`/`ERROR`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): เจอ shim ก่อน (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log)** (สลับเป็น user hermes): `s6-setuidgid hermes`
   - ⑤ **hermes logs (ตัวอ่าน log) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)** (อ่านไฟล์แล้วกรอง): `_matches_filters()` `hermes_cli/logs.py:116` เทียบระดับ
   - ⑥ **logs\agent.log (ทุกเรื่อง, ระดับตาม config) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 12: กรองตามห้อง: --session

1. **ทำไปเพื่ออะไร:** ดูเฉพาะบรรทัดที่เกี่ยวกับห้องแชต (บรรทัดที่มี id ห้อง)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes logs --session local- -n 12
   ```
4. **อธิบาย:** `hermes logs` = ตัวอ่าน log ในตัว Hermes (parser `hermes_cli/subcommands/logs.py:9` `build_logs_parser()` → `cmd_logs()` `hermes_cli/main.py:2486` → `tail_log()` `hermes_cli/logs.py:157`) ทำงานเหมือน `type` + `findstr` แต่รู้จักรูปแบบบรรทัด log ของ Hermes จึงกรองตามระดับ, session, component และเวลาได้ · รันผ่าน shim เป็น user hermes (บท 22) · `--session local-` = เอาเฉพาะบรรทัดที่มีข้อความ `local-` (หาแบบ substring) ทุกห้องที่ CLI สร้างขึ้นต้นด้วย `local-` (บท 23) จึงได้ทุกห้อง · ใส่ id เต็มจาก `Session:` เพื่อดูห้องเดียว · `[local-…]` หลังระดับคือ session tag ที่ Hermes แทรกเองระหว่างทำงานในห้องนั้น (`_install_session_record_factory()` `hermes_logging.py:263`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** `in=` = token ขาเข้าทั้งหมด, `write=` = token ที่เขียนลง prompt cache (`agent/turn_usage.py:273`) · คำถามแรกของห้องจะ write เกือบทั้งก้อน
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   --- ~/./logs/agent.log [session=local-] (last 12) ---
   2026-12-11 00:31:41,957 INFO [local-2437432b…] agent.conversation_loop: API call #1: model=claude-opus-5-5 provider=anthropic in=16546 out=152 total=16698 latency=2.8s write=16542 id=msg_011Chtzj…
   2026-12-11 00:31:42,120 INFO [local-2437432b…] agent.conversation_loop: Turn ended: reason=text_response(finish_reason=stop) model=claude-opus-5-5 api_calls=1/500 ...
   2026-12-11 00:31:42,275 INFO gateway.run: response ready: platform=local chat=local-2437432b… ... time=7.5s api_calls=1 response=365 chars
   2026-12-11 00:31:54,422 INFO cli: CLI cleanup calling memory shutdown for session local-2437432b… with 2 message(s)
   (… ตัดเหลือ 4 จาก 12 บรรทัด)
   ```
   - 1. 👀 สังเกต `in=16546 out=152`: token ขาเข้าทั้งหมด (รวม system prompt + tools) / ขาออก
   - 2. 👀 สังเกต `write=16542`: token ที่เขียนลง prompt cache ครั้งแรก (`agent/turn_usage.py:273`) ครั้งต่อไปจะอ่านจาก cache ถูกกว่า
6. **ถ้า error:** ไม่มีผล = ยังไม่เคยคุย (บท 23)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): เจอ shim ก่อน (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log)** (สลับเป็น user hermes): `s6-setuidgid hermes`
   - ⑤ **hermes logs (ตัวอ่าน log) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)** (อ่านไฟล์แล้วกรอง): หา substring ในบรรทัด
   - ⑥ **logs\agent.log (ทุกเรื่อง, ระดับตาม config) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 13: กรองตามส่วนของโปรแกรม: --component

1. **ทำไปเพื่ออะไร:** ดูเฉพาะบรรทัดของ agent (ไม่เอา gateway, plugin, cron)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes logs --component agent -n 10
   ```
4. **อธิบาย:** `hermes logs` = ตัวอ่าน log ในตัว Hermes (parser `hermes_cli/subcommands/logs.py:9` `build_logs_parser()` → `cmd_logs()` `hermes_cli/main.py:2486` → `tail_log()` `hermes_cli/logs.py:157`) ทำงานเหมือน `type` + `findstr` แต่รู้จักรูปแบบบรรทัด log ของ Hermes จึงกรองตามระดับ, session, component และเวลาได้ · รันผ่าน shim เป็น user hermes (บท 22) · `--component agent` = เฉพาะ logger ที่ขึ้นต้นด้วย `agent`, `run_agent`, `model_tools`, `batch_runner` · component ที่มี: `gateway`, `agent`, `tools`, `cli`, `cron`, `gui` (`COMPONENT_PREFIXES` `hermes_logging.py:330`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** cloud เห็น `at http://mock:8080` เพราะ mock ของจริงไม่มีบรรทัดนี้
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   --- ~/./logs/agent.log [component=agent] (last 10) ---
   2026-12-11 00:31:41,957 INFO [local-2437432b…] agent.conversation_loop: API call #1: ... in=16546 out=152 total=16698 latency=2.8s write=16542 ...
   2026-12-11 00:31:54,117 WARNING agent.prompt_refresh: Prompt refresh epoch read failed (session=local-2437432b…); reusing the stored prompt.
   2026-12-11 02:29:01,779 INFO run_agent: Loaded environment variables from /opt/data/.env
   (… ตัดเหลือ 3 จาก 10 บรรทัด)
   ```
   - 1. 👀 สังเกต `run_agent:`: logger `run_agent` นับเป็น component agent
6. **ถ้า error:** `Unknown component` = สะกดผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): เจอ shim ก่อน (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log)** (สลับเป็น user hermes): `s6-setuidgid hermes`
   - ⑤ **hermes logs (ตัวอ่าน log) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)** (อ่านไฟล์แล้วกรอง): `_line_matches_component()` `hermes_cli/logs.py:111`
   - ⑥ **logs\agent.log (ทุกเรื่อง, ระดับตาม config) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 14: กรองตามเวลา: --since

1. **ทำไปเพื่ออะไร:** ดูเฉพาะบรรทัดใน 10 นาทีล่าสุด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes logs --since 10m -n 10
   ```
4. **อธิบาย:** `hermes logs` = ตัวอ่าน log ในตัว Hermes (parser `hermes_cli/subcommands/logs.py:9` `build_logs_parser()` → `cmd_logs()` `hermes_cli/main.py:2486` → `tail_log()` `hermes_cli/logs.py:157`) ทำงานเหมือน `type` + `findstr` แต่รู้จักรูปแบบบรรทัด log ของ Hermes จึงกรองตามระดับ, session, component และเวลาได้ · รันผ่าน shim เป็น user hermes (บท 22) · `--since 10m` = ย้อนหลัง 10 นาที (`m` นาที, `h` ชั่วโมง, `d` วัน · `_parse_since()` `hermes_cli/logs.py:82`) · **เวลาใน log เป็นเวลาใน container (UTC)** ช้ากว่าเวลาไทย 7 ชั่วโมง แต่ `--since` เทียบกับนาฬิกาใน container จึงใช้ได้ถูก · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   --- ~/./logs/agent.log [since=10m] (last 10) ---
   2026-12-11 02:29:10,361 INFO hermes_cli.web_server: Mounted plugin API routes: /api/plugins/kanban/
   2026-12-11 02:30:08,113 INFO hermes_cli.mem_trim: memory trim: reason=messaging gateway housekeeping malloc_trim=1 ...
   2026-12-11 02:35:09,139 INFO hermes_cli.mem_trim: memory trim: reason=messaging gateway housekeeping malloc_trim=1 ...
   (… ตัดเหลือ 3 จาก 10 บรรทัด · mem_trim ขึ้นทุก 60 วินาที)
   ```
   - 1. 👀 สังเกต `02:35:09`: เวลาใน log เป็น UTC (ไทย = 09:35)
6. **ถ้า error:** ไม่มีผล = ไม่มีอะไรเกิดใน 10 นาที ลอง `--since 1h`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): เจอ shim ก่อน (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log)** (สลับเป็น user hermes): `s6-setuidgid hermes`
   - ⑤ **hermes logs (ตัวอ่าน log) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)** (อ่านไฟล์แล้วกรอง): เทียบเวลาหัวบรรทัด (`_parse_line_timestamp()` `:91`)
   - ⑥ **logs\agent.log (ทุกเรื่อง, ระดับตาม config) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 15: เปิดหน้าต่าง CMD ที่ 2

1. **ทำไปเพื่ออะไร:** ใช้หน้าต่างหนึ่งเฝ้า log สด อีกหน้าต่างพิมพ์คำถาม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   start "hermes-logs" cmd /k "cd /d D:\hermes-learn\hermes-docker"
   ```
4. **อธิบาย:** `start` = เปิดโปรแกรมในหน้าต่างใหม่ · `"hermes-logs"` = **ชื่อหัวหน้าต่าง** (`start` ถือว่าข้อความในเครื่องหมายคำพูดตัวแรกคือชื่อเสมอ ถ้าไม่ใส่ คำสั่งจะผิด) · `cmd /k "..."` = เปิด CMD ใหม่ รันคำสั่งในวงเล็บแล้ว**ค้างหน้าต่างไว้** (`/k` = keep ถ้าใช้ `/c` จะปิดทันที) · `cd /d ...` = ให้หน้าต่างใหม่เริ่มที่ `hermes-docker` · เปลี่ยนอะไร: มีหน้าต่าง CMD เพิ่ม 1 บาน
5. **ผลที่ควรเห็น:** จัดสองหน้าต่างไว้ข้างกัน (Win+← / Win+→) · **กล่อง 16, 17, 19 พิมพ์ในหน้าต่างที่ 2** (หัวหน้าต่าง `hermes-logs`) กล่องอื่นใช้หน้าต่างเดิม
   ```text
   (หน้าต่าง CMD ใหม่เปิดขึ้น หัวหน้าต่างเขียนว่า hermes-logs)
   D:\hermes-learn\hermes-docker>
   ```
   - 1. ✋ ต้องทำ `หัวหน้าต่างเขียนว่า hermes-logs`: จัดสองหน้าต่างไว้ข้างกัน (Win+← / Win+→) แล้วพิมพ์กล่อง 16, 17, 19 ในหน้าต่างนี้
6. **ถ้า error:** หน้าต่างใหม่เปิดแล้วปิดทันที = ใช้ `/c` แทน `/k` · หน้าต่างใหม่อยู่ที่ `C:\...` = เครื่องหมายคำพูดไม่ครบ · undo: ปิดหน้าต่าง หรือพิมพ์ `exit`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → CMD หน้าต่างที่ 2 (เฝ้า log)
   - ① **CMD (cmd.exe) → CMD หน้าต่างที่ 2 (เฝ้า log)** (เปิดหน้าต่างใหม่): สองหน้าต่างทำงานพร้อมกันได้ อันหนึ่งเฝ้าดู log ที่ไหลมาเรื่อย ๆ อีกอันส่งงานให้ Hermes เราจะเห็นผลของงานในหน้าต่างแรกทันที · *เปรียบเทียบ:* เหมือนเปิดกล้องวงจรปิดดูครัวไว้จอหนึ่ง แล้วไปสั่งอาหารที่หน้าร้าน

#### ขั้นที่ 16: [หน้าต่าง 2] ตั้ง UTF-8

1. **ทำไปเพื่ออะไร:** หน้าต่างใหม่ยังเป็น code page เดิม ต้องตั้งอีกครั้ง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker (หน้าต่าง hermes-logs)` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```
4. **อธิบาย:** code page เป็นค่าของแต่ละหน้าต่าง หน้าต่างใหม่จึงต้องตั้งใหม่ · เปลี่ยนอะไร: เฉพาะหน้าต่างที่ 2
5. **ผลที่ควรเห็น:** 
   ```text
   Active code page: 65001
   ```
6. **ถ้า error:** พิมพ์ผิดหน้าต่าง = ไม่เป็นไร ทั้งสองหน้าต่างควรเป็น 65001
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD หน้าต่างที่ 2 (เฝ้า log)
   - ① **CMD หน้าต่างที่ 2 (เฝ้า log)** (เปลี่ยน code page): CMD หน้าต่างที่ 2 (เฝ้า log) → CMD หน้าต่างที่ 2 (เฝ้า log)

#### ขั้นที่ 17: [หน้าต่าง 2] เฝ้า agent.log สด

1. **ทำไปเพื่ออะไร:** ให้บรรทัด log ใหม่ไหลขึ้นจอทันทีที่ Hermes เขียน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker (หน้าต่าง hermes-logs)` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes logs -f
   ```
4. **อธิบาย:** `hermes logs` = ตัวอ่าน log ในตัว Hermes (parser `hermes_cli/subcommands/logs.py:9` `build_logs_parser()` → `cmd_logs()` `hermes_cli/main.py:2486` → `tail_log()` `hermes_cli/logs.py:157`) ทำงานเหมือน `type` + `findstr` แต่รู้จักรูปแบบบรรทัด log ของ Hermes จึงกรองตามระดับ, session, component และเวลาได้ · รันผ่าน shim เป็น user hermes (บท 22) · `-f` = follow (`_follow_log()` `hermes_cli/logs.py:296` ไปท้ายไฟล์แล้วเช็กทุก 0.3 วินาที) พิมพ์บรรทัดท้ายก่อน แล้วรอบรรทัดใหม่ **หน้าต่างนี้จะค้างเป็นปกติ** · หยุดด้วยการกดปุ่ม **Ctrl+C** (กล่อง 19) · เทียบ `docker compose logs -f` (บท 11) ที่ตามได้เฉพาะ stdout · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ปล่อยหน้าต่างนี้ไว้ แล้วกลับไปหน้าต่างแรก
   ```text
   --- ~/./logs/agent.log (Ctrl+C to stop) ---
   2026-12-10 04:14:31,345 INFO gateway.run: Gateway running with 1 platform(s)
   2026-12-10 04:14:32,507 INFO gateway.run: Turn machinery warmed in 1.8s (19 tool schema(s) materialized)
   (… พิมพ์ 50 บรรทัดท้ายก่อน แล้วหยุดรอ บรรทัดใหม่จะต่อท้ายเอง)
   ```
   - 1. 👀 สังเกต `(Ctrl+C to stop)`: คำสั่งจะค้างรอบรรทัดใหม่เป็นปกติ
   - 2. ✋ ต้องทำ `พิมพ์ 50 บรรทัดท้ายก่อน แล้วหยุดรอ`: ปล่อยหน้าต่างนี้ไว้ แล้วกลับไปหน้าต่างแรกทำกล่อง 18
6. **ถ้า error:** `the input device is not a TTY` = ไม่ควรเกิดบน CMD ถ้าเกิดใส่ `-T` ไม่ได้ (ต้องมี TTY ถึงจะกด Ctrl+C ได้) แปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): เจอ shim ก่อน (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes logs (ตัวอ่าน log)** (สลับเป็น user hermes): `s6-setuidgid hermes`
   - ⑤ **hermes logs (ตัวอ่าน log) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)** (อ่านไฟล์แล้วกรอง): -f ทำให้คำสั่งไม่จบเอง มันคอยดูท้ายไฟล์ไปเรื่อย ๆ พอมีบรรทัดใหม่ก็พิมพ์ทันที เหมาะกับการดูว่าตอนนี้โปรแกรมกำลังทำอะไร · *เปรียบเทียบ:* เหมือนนั่งเฝ้าจอกล้องวงจรปิดแทนการเปิดดูเทปย้อนหลัง
   - ⑥ **logs\agent.log (ทุกเรื่อง, ระดับตาม config) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 18: [หน้าต่าง 1] ถามแบบที่ต้องใช้ tool 📋

1. **ทำไปเพื่ออะไร:** เห็น agent loop เต็มรูป: model ขอใช้ tool → Hermes รันคำสั่ง → ส่งผลกลับ → model ตอบ **(มีค่าใช้จ่าย: 2 API call)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes chat -q "Use the terminal tool to run the date command, then tell me the date." --oneshot
   ```
4. **อธิบาย:** `hermes chat -q "..." --oneshot` = ถามครั้งเดียวแล้วจบ (บท 23) · คำถามนี้บอก model ให้ใช้ tool `terminal` · บรรทัด `💻 $ date  0.2s` = Hermes รันคำสั่ง `date` ให้ model จริง ใน container นี้เอง (backend `local` · การให้ tool ไปรันใน container แยกคือ "Docker ความหมาย (ข)" ซึ่งอยู่บทหลัง) · `Messages: 4 (1 user, 2 tool calls)` = ข้อความ 4 ก้อนในห้อง · **ดูหน้าต่างที่ 2 ระหว่างรอ** · เปลี่ยนอะไร: state.db +1 ห้อง +4 ข้อความ, agent.log ได้บรรทัดเพิ่ม
5. **ผลที่ควรเห็น:** Claude ตัวจริงอาจตอบโดยไม่ใช้ tool ได้ (ถ้าเห็นวันที่ใน system prompt อยู่แล้ว) ถ้าไม่มีบรรทัด `💻 $ date` ให้ถามอีกครั้งด้วยคำว่า `You must use the terminal tool` และบอกในผลที่แปะ · ข้อความคำตอบและตัวเลข token ใน cloud มาจาก mock server ของจริงจะต่างไป
   ```text
   Query: Use the terminal tool to run the date command, then tell me the date.
   💻 $ date  0.2s
   
   ────────────────────────────────────────
   ☤ Hermes
   (Claude บอกวันที่ · ใน cloud เป็นข้อความจาก mock)
   ────────────────────────────────────────
   
   Resume this session with:
     hermes --resume local-dad6d020aa1874addd836ff70c04559807cc1d501afe888057eb2ba4b6de9b77
   
   Session:        local-dad6d020aa1874addd836ff70c04559807cc1d501afe888057eb2ba4b6de9b77
   Duration:       7s
   Messages:       4 (1 user, 2 tool calls)
   ```
   - 1. 👀 สังเกต `💻 $ date  0.2s`: Hermes รันคำสั่ง `date` ให้ model จริงใน container
   - 2. 👀 สังเกต `Messages:       4 (1 user, 2 tool calls)`: คำถามเดียวแต่มี 4 ข้อความ เพราะมีการเรียก tool
   📋 แปะผลนี้
6. **ถ้า error:** `Gateway: not running` / ค้าง = ดู `hermes logs errors -n 20` · ภาษาไทยเพี้ยน = ขั้นที่ 2
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes shim (/opt/hermes/bin/hermes) → gateway (python, user hermes) → agent loop (ใน gateway) → Anthropic API → tool terminal (backend local) → hermes-data\state.db → logs\agent.log (ทุกเรื่อง, ระดับตาม config)
   - ① **CMD (cmd.exe) → hermes shim (/opt/hermes/bin/hermes)** (พิมพ์คำถาม): ผ่าน exec + shim เหมือนบท 23
   - ② **hermes shim (/opt/hermes/bin/hermes) → gateway (python, user hermes)** (hermes chat ส่งงานให้ gateway): websocket + ticket (บท 23) · log `ws accepted` (`tui_gateway/ws.py:656`) และ `inbound message` (`gateway/run_turn.py:172`)
   - ③ **gateway (python, user hermes) → agent loop (ใน gateway)** (เริ่ม turn): `agent/turn_context.py:1278`
   - ④ **agent loop (ใน gateway) → Anthropic API** (API call #1): ส่งคำถาม + รายการ tool
   - ⑤ **Anthropic API → agent loop (ใน gateway)** (model ตอบว่า "ขอใช้ tool"): model ไม่ได้รันคำสั่งเอง มันแค่ตอบกลับมาว่า "ช่วยรัน date ให้หน่อย" แล้ว Hermes เป็นคนรันจริงแล้วส่งผลกลับไปถามรอบใหม่ หนึ่งคำถามจึงเรียก model 2 ครั้ง · *เปรียบเทียบ:* เหมือนเชฟโทรถามซัพพลายเออร์ ซัพพลายเออร์บอกว่า "ช่วยชั่งของในครัวให้ก่อน" เชฟชั่งเสร็จแล้วโทรกลับไปบอกผล
   - ⑥ **agent loop (ใน gateway) → tool terminal (backend local)** (รัน tool terminal): log `Creating new local environment` (`tools/terminal_tool.py:1394`) · `tool terminal completed` (`agent/tool_executor.py:1134`)
   - ⑦ **agent loop (ใน gateway) → Anthropic API** (API call #2 พร้อมผลของ tool): ส่งประวัติ + tool_use + tool_result
   - ⑧ **Anthropic API → agent loop (ใน gateway)** (คำตอบสุดท้าย): log `Turn ended ... api_calls=2/500 tool_turns=1` (`agent/turn_finalizer.py:384`)
   - ⑨ **agent loop (ใน gateway) → hermes-data\state.db** (บันทึก 4 ข้อความ): user → assistant (tool_calls) → tool → assistant
   - ⑩ **agent loop (ใน gateway) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)** (ทุกขั้นลง log): หน้าต่างที่ 2 เห็นบรรทัดเหล่านี้สด ๆ
   - ⑪ **gateway (python, user hermes) → CMD (cmd.exe)** (คำตอบกลับหน้าจอ): `gateway/run_turn_persistence.py:164` response ready

#### ขั้นที่ 19: [หน้าต่าง 2] หยุดเฝ้า แล้วดึงรอยของ turn นี้ 📋

1. **ทำไปเพื่ออะไร:** อ่านบรรทัดที่เพิ่งไหลขึ้นในหน้าต่างที่ 2 แล้วหยุดการเฝ้า และดึงเฉพาะบรรทัดสำคัญมาแปะ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker (หน้าต่าง hermes-logs)` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /c:"ws accepted" /c:"inbound message" /c:"conversation turn" /c:"API call #" /c:"tool terminal completed" /c:"Turn ended" /c:"response ready" /c:"ws closed" D:\hermes-learn\hermes-data\logs\agent.log
   ```
4. **อธิบาย:** **ก่อนพิมพ์คำสั่งนี้:** อ่านบรรทัดใหม่ในหน้าต่างที่ 2 แล้วกดปุ่ม **Ctrl+C** (กดปุ่ม ไม่ใช่พิมพ์) เพื่อหยุด `-f` ให้กลับมาที่ prompt · จากนั้นพิมพ์คำสั่งนี้ · `findstr` หลาย `/c:` = เอาบรรทัดที่ตรงข้อความใดข้อความหนึ่ง (บท 23) อ่านจากไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker · ลำดับที่ควรเห็นในท้ายผล: `ws accepted` (client ต่อเข้า) → `inbound message` (gateway รับงาน) → `conversation turn` → `API call #1` → `tool terminal completed (0.16s, 73 chars)` → `API call #2` → `Turn ended ... api_calls=2/500 tool_turns=1` → `response ready` → `ws closed` · บรรทัดเก่าของบท 23 จะอยู่ด้านบน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ดูช่วงท้ายสุด (turn ล่าสุด) · copy ช่วง `ws accepted` ถึง `ws closed` สุดท้ายมาแปะ (ลากเมาส์เลือกแล้ว Enter = copy ใน CMD) · `in=`/`out=` ของจริงจะต่างจาก cloud
   ```text
   2026-12-10 04:15:04,159 INFO tui_gateway.ws: ws accepted peer=127.0.0.1:48438
   2026-12-10 04:15:06,244 INFO gateway.run: inbound message: platform=local user=h:5fb0fde2e4 chat=h:f1ae98e0a5 msg_len=69 reply_to_id=None
   2026-12-10 04:15:09,469 INFO [local-dad6d020…] agent.turn_context: conversation turn: session=local-dad6d020… model=claude-sonnet-5-5 provider=anthropic platform=cli history=0 msg='Use the terminal tool to run the dat…'
   2026-12-10 04:15:09,666 INFO [local-dad6d020…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=1500 out=30 total=1530 latency=0.1s id=msg_9802…
   2026-12-10 04:15:09,866 INFO [local-dad6d020…] agent.tool_executor: tool terminal completed (0.16s, 73 chars)
   2026-12-10 04:15:10,100 INFO [local-dad6d020…] agent.conversation_loop: API call #2: model=claude-sonnet-5-5 provider=anthropic in=1500 out=42 total=1542 latency=0.2s id=msg_88b1…
   2026-12-10 04:15:10,111 INFO [local-dad6d020…] agent.conversation_loop: Turn ended: reason=text_response(finish_reason=stop) model=claude-sonnet-5-5 api_calls=2/500 budget=2/500 tool_turns=1 ...
   2026-12-10 04:15:10,151 INFO gateway.run: response ready: platform=local chat=local-dad6d020… ... time=3.9s api_calls=2 response=73 chars
   2026-12-10 04:15:11,374 INFO tui_gateway.ws: ws closed peer=127.0.0.1:48438 reason=client_disconnect(code=1005,reason=) messages=8 ...
   ```
   - 1. 👀 สังเกต `ws accepted`: `hermes chat` ต่อเข้า gateway
   - 2. 👀 สังเกต `API call #1`: เรียก model ครั้งแรก model ตอบว่าขอใช้ tool
   - 3. 👀 สังเกต `tool terminal completed (0.16s, 73 chars)`: Hermes รัน tool เสร็จ ใช้เวลา 0.16 วินาที
   - 4. 👀 สังเกต `API call #2`: ส่งผลของ tool กลับไปให้ model
   - 5. 👀 สังเกต `tool_turns=1`: turn นี้ใช้ tool 1 รอบ
   - 6. 👀 สังเกต `ws closed`: client ปิดการเชื่อมต่อ
   📋 แปะผลนี้
6. **ถ้า error:** Ctrl+C แล้วไม่หยุด = กดอีกครั้ง หรือปิดหน้าต่าง (container ไม่กระทบ) แล้วเปิดใหม่ด้วยกล่อง 15 · หน้าต่างค้างที่โหมดเลือกข้อความ (หัวหน้าต่างขึ้น Select) = กด Esc · ไม่มีผล = path ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** logs\agent.log (ทุกเรื่อง, ระดับตาม config) → CMD หน้าต่างที่ 2 (เฝ้า log) → Windows (dir / type / findstr)
   - ① **logs\agent.log (ทุกเรื่อง, ระดับตาม config) → CMD หน้าต่างที่ 2 (เฝ้า log)** (บรรทัดใหม่ไหลเข้าหน้าต่างที่ 2): รอยในสมุดบอกเรื่องเดียวกับคำตอบบนจอ แต่ละเอียดกว่า: เห็นว่ามีการเรียก model 2 รอบ และระหว่างกลางมีการรันคำสั่งใน container ใช้เวลาเท่าไร · *เปรียบเทียบ:* เหมือนดูเทปกล้องวงจรปิดของครัวระหว่างที่คุณรออาหาร
   - ② **CMD หน้าต่างที่ 2 (เฝ้า log)** (กด Ctrl+C): ส่งสัญญาณหยุดให้ `hermes logs` ใน container ผ่าน TTY
   - ③ **CMD หน้าต่างที่ 2 (เฝ้า log) → Windows (dir / type / findstr)** (ดึงบรรทัดสำคัญ): CMD หน้าต่างที่ 2 (เฝ้า log) → Windows (dir / type / findstr)
   - ④ **Windows (dir / type / findstr) → CMD หน้าต่างที่ 2 (เฝ้า log)** (ผลกลับมาที่จอ): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 20: ดูแถวของ tool ใน state.db 📋

1. **ทำไปเพื่ออะไร:** เทียบ log กับข้อมูลที่ถูกเก็บ: ข้อความ role `tool` และ assistant ที่ว่างเปล่า
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes python3 - < lab23\peek_state.py
   ```
4. **อธิบาย:** ใช้สคริปต์ v2 ของบท 23 (ไม่ต้องแก้ไฟล์) · ห้องล่าสุดมี 4 ข้อความ: `#7 user` คำถาม · `#8 assistant` **ว่าง** เพราะ turn นั้น model ตอบเป็นคำขอใช้ tool (เก็บในคอลัมน์ `tool_calls` ไม่ใช่ `content`) · `#9 tool` ผลของคำสั่ง `date` เป็น JSON (`output`, `exit_code`) · `#10 assistant` คำตอบสุดท้าย · `api_call_count 2` ตรงกับ `API call #1`, `#2` ใน log · **วันที่ใน `#9` เป็น UTC** เพราะคำสั่งรันใน container · เปลี่ยนอะไร: ไม่เปลี่ยน (อ่านแบบ `mode=ro`)
5. **ผลที่ควรเห็น:** `input_tokens` ใน state.db นับเฉพาะส่วนที่ไม่ได้มาจาก prompt cache (Anthropic รายงานแยก `agent/usage_pricing.py:733`) จึงเป็นเลขเล็ก ส่วน `in=` ใน log เป็นยอดรวม · เลข `#` ต่อจากของบท 23 (ถ้าบท 23 ทำครบจะเริ่มที่ #7)
   ```text
   sessions             3
   messages             10
   session_model_usage  3
   system_prompts       4
   --- latest session ---
   id              local-2d746ef243e62201b94d11822d2d70174fde6b13a837f81c9f59a944d64dffa3
   source          oneshot
   model           claude-opus-5-5
   provider        anthropic
   message_count   4
   input_tokens    6
   output_tokens   81
   api_call_count  2
   end_reason      cli_close
   title           None
   --- messages ---
   #7 user      Use the terminal tool to run the date command, then tell me 
   #8 assistant 
   #9 tool      {"output": "Fri Dec 11 02:37:49 UTC 2026", "exit_code": 0, "
   #10 assistant The date command returned Friday, December 11, 2026 (02:37:4
   ```
   - 1. 👀 สังเกต `input_tokens    6`: นับเฉพาะ token ที่ไม่ได้มาจาก cache (`agent/usage_pricing.py:733`) ส่วนที่เหลืออยู่ใน cache จึงน้อยมาก
   - 2. 👀 สังเกต `#8 assistant`: ว่างเพราะ turn นี้ model ส่งคำขอใช้ tool
   - 3. 👀 สังเกต `#9 tool`: ผลของคำสั่ง `date` (เวลา UTC)
   - 4. 👀 สังเกต `api_call_count  2`: ตรงกับ API call #1, #2
   📋 แปะผลนี้
6. **ถ้า error:** `The system cannot find the file specified.` = ไม่มี `lab23\peek_state.py` (ทำบท 23 ขั้นที่ 8, 18 ก่อน)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab23\peek_state.py (v2) → python3 ใน container (อ่านอย่างเดียว) → hermes-data\state.db
   - ① **CMD (cmd.exe) → lab23\peek_state.py (v2)** (ส่งสคริปต์ทาง stdin): เหมือนบท 23
   - ② **lab23\peek_state.py (v2) → python3 ใน container (อ่านอย่างเดียว)** (python3 - อ่านโค้ด): lab23\peek_state.py (v2) → python3 ใน container (อ่านอย่างเดียว)
   - ③ **python3 ใน container (อ่านอย่างเดียว) → hermes-data\state.db** (SELECT ห้องล่าสุด + ข้อความ): ข้อความ role tool คือผลที่ Hermes ได้จากการรันเครื่องมือ ถูกเก็บเป็นข้อความหนึ่งก้อนในห้อง เพื่อให้ครั้งหน้าส่งกลับไปให้ model เห็นว่าเคยได้ผลอะไร · *เปรียบเทียบ:* เหมือนแนบใบเสร็จการชั่งของไว้ในแฟ้มออร์เดอร์

#### ขั้นที่ 21: ดูระดับ log ปัจจุบัน 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าตอนนี้ agent.log จดละเอียดระดับไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get logging.level
   ```
4. **อธิบาย:** `hermes config get <key>` = อ่านค่าหนึ่งตัวจาก `config.yaml` (บท 22) · `logging.level` = ระดับขั้นต่ำของ `agent.log` ค่าเริ่ม `INFO` (`hermes_cli/config_defaults.py:1974`) · มีคู่กันคือ `logging.max_size_mb` (5) และ `logging.backup_count` (3) สำหรับหมุนไฟล์ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   INFO
   ```
   - 1. 👀 สังเกต `INFO`: ค่าเริ่มต้น
   📋 แปะผลนี้
6. **ถ้า error:** ว่างเปล่า = ยังไม่มีใน config.yaml ใช้ค่าเริ่ม INFO
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml (logging.level)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml (logging.level)** (อ่านค่า): `logging.level` ใน config.yaml
   - ⑥ **hermes-data\config.yaml (logging.level) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 22: เปลี่ยนเป็น DEBUG 📋

1. **ทำไปเพื่ออะไร:** ให้ agent.log จดละเอียดที่สุด เพื่อดูการคุยกับ API ระดับ HTTP
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config set logging.level DEBUG
   ```
4. **อธิบาย:** `hermes config set <key> <value>` = เขียนค่าลง `/opt/data/config.yaml` (= `hermes-data\config.yaml`) · `DEBUG` = ระดับต่ำสุด จดทุกอย่างรวมถึงข้อความของไลบรารีภายนอก (เช่น `anthropic._base_client`) · **ยังไม่มีผลทันที:** `setup_logging()` อ่านค่านี้ตอนโปรแกรมเริ่ม และเรียกครั้งที่สองจะไม่ตั้งใหม่ (`hermes_logging.py:381` docstring) gateway ที่รันอยู่จึงยังเป็น INFO จนกว่าจะ restart (กล่องถัดไป) · เปลี่ยนอะไร: `config.yaml` 1 ค่า
5. **ผลที่ควรเห็น:** 
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   ✓ Set logging.level = DEBUG in /opt/data/config.yaml
   ```
   - 1. 👀 สังเกต `logging.level = DEBUG`: เขียนลง config.yaml แล้ว แต่ยังไม่มีผลจนกว่าจะ restart
   📋 แปะผลนี้
6. **ถ้า error:** `Unknown key` = สะกดผิด · undo: `docker compose exec hermes hermes config set logging.level INFO` (กล่อง 28)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml (logging.level)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml (logging.level)** (เขียนค่า): `logging:\n  level: DEBUG`
   - ⑥ **hermes-data\config.yaml (logging.level) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 23: ตรวจว่า config.yaml ถูกแก้ 📋

1. **ทำไปเพื่ออะไร:** ยืนยันจากไฟล์จริงบน Windows ว่าค่าถูกเขียนลงไป
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   findstr /n /c:"  level: DEBUG" D:\hermes-learn\hermes-data\config.yaml
   ```
4. **อธิบาย:** `findstr` = ค้นข้อความ · `/n` = ใส่เลขบรรทัดหน้าผล · `/c:"  level: DEBUG"` = หาข้อความนี้ทั้งก้อน (มี 2 ช่องว่างหน้า เพราะใน YAML `level` เยื้องอยู่ใต้ `logging:`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เลขบรรทัดของคุณอาจต่างจาก 2165 (ขึ้นกับ config ของคุณ) · บรรทัดเหนือขึ้นไปคือ `logging:`
   ```text
   2213:  level: DEBUG
   ```
   - 1. 👀 สังเกต `2213:  level: DEBUG`: เลขบรรทัดขึ้นกับ config ของแต่ละเครื่อง
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีผล = กล่องก่อนหน้าไม่สำเร็จ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\config.yaml (logging.level)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (ค้นในไฟล์บน D:): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\config.yaml (logging.level)** (อ่าน config.yaml): ไฟล์เดียวกับ /opt/data/config.yaml

#### ขั้นที่ 24: restart ให้ค่าใหม่มีผล

1. **ทำไปเพื่ออะไร:** ให้ gateway เริ่มใหม่และอ่าน `logging.level: DEBUG`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose restart
   ```
4. **อธิบาย:** `restart` = stop แล้ว start container เดิม (บท 11) · gateway ตัวใหม่เรียก `setup_logging()` อ่าน DEBUG แล้วตั้ง handler ของ agent.log เป็น DEBUG · errors.log และ gateway.log ไม่เปลี่ยน (ระดับตายตัวใน `handler_specs`) · เปลี่ยนอะไร: process ใน container เริ่มใหม่ (ไม่สร้าง container ใหม่)
5. **ผลที่ควรเห็น:** รอราว 30 วินาที แล้วค่อยทำกล่องถัดไป
   ```text
   [+] Restarting 1/1
    ✔ Container hermes-learn-hermes-1  Started                1.5s
   ```
   - 1. ✋ ต้องทำ `Started`: รอราว 30 วินาทีก่อนทำกล่องถัดไป
6. **ถ้า error:** ค้างนาน = ดู `docker compose ps`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → gateway (python, user hermes) → setup_logging() + RedactingFormatter → logs\agent.log (ทุกเรื่อง, ระดับตาม config)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง restart): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (stop + start): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → gateway (python, user hermes)** (gateway เริ่มใหม่): Docker Engine (WSL2) → gateway (python, user hermes)
   - ④ **gateway (python, user hermes) → setup_logging() + RedactingFormatter** (อ่าน logging.level = DEBUG): ค่าระดับ log ถูกอ่านแค่ตอนโปรแกรมเริ่ม การแก้ config ระหว่างรันจึงยังไม่มีผล ต้องเริ่มโปรแกรมใหม่ · *เปรียบเทียบ:* เหมือนบอกคนจดบันทึกให้จดละเอียดขึ้น ต้องรอเปลี่ยนกะคนใหม่ถึงจะได้รับคำสั่ง
   - ⑤ **setup_logging() + RedactingFormatter → logs\agent.log (ทุกเรื่อง, ระดับตาม config)** (เริ่มจด DEBUG): setup_logging() + RedactingFormatter → logs\agent.log (ทุกเรื่อง, ระดับตาม config)

#### ขั้นที่ 25: ถามหนึ่งคำถามในโหมด DEBUG

1. **ทำไปเพื่ออะไร:** สร้าง turn สั้น ๆ ให้มีบรรทัด DEBUG ให้ดู **(มีค่าใช้จ่าย: 1 API call)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes chat -q "Debug test: reply with one word." --oneshot
   ```
4. **อธิบาย:** เหมือนบท 23 แต่ตอนนี้ agent.log อยู่ระดับ DEBUG · คำตอบบนจอไม่ต่างจากเดิม สิ่งที่ต่างอยู่ในไฟล์ log · เปลี่ยนอะไร: state.db +1 ห้อง, agent.log โตเร็วขึ้นมาก
5. **ผลที่ควรเห็น:** ข้อความคำตอบและตัวเลข token ใน cloud มาจาก mock server ของจริงจะต่างไป
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   Query: Debug test: reply with one word.
   
   ────────────────────────────────────────
   ☤ Hermes
   OK
   ────────────────────────────────────────
   
   Resume this session with:
     hermes --resume local-48323aeb64f841ab51549f349cbba41b25e424b75bf0b80e7de63655c40b57e1
   
   Session:        local-48323aeb64f841ab51549f349cbba41b25e424b75bf0b80e7de63655c40b57e1
   Duration:       35s
   Messages:       2 (1 user, 0 tool calls)
   ```
   - 1. 👀 สังเกต `Duration:       35s`: ช้ากว่าปกติเพราะ gateway เพิ่ง restart และโหมด DEBUG จดเยอะ
6. **ถ้า error:** ค้าง = gateway ยังเริ่มไม่เสร็จ รอแล้วลองใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gateway (python, user hermes) → agent loop (ใน gateway) → Anthropic API → logs\agent.log (ทุกเรื่อง, ระดับตาม config)
   - ① **CMD (cmd.exe) → gateway (python, user hermes)** (ส่งคำถาม): CMD (cmd.exe) → gateway (python, user hermes)
   - ② **gateway (python, user hermes) → agent loop (ใน gateway)** (turn ใหม่): gateway (python, user hermes) → agent loop (ใน gateway)
   - ③ **agent loop (ใน gateway) → Anthropic API** (POST /v1/messages): ไลบรารี `anthropic` จด DEBUG ของตัวเองด้วย
   - ④ **agent loop (ใน gateway) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)** (จดละเอียดทุกขั้น): agent loop (ใน gateway) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)

#### ขั้นที่ 26: นับบรรทัด DEBUG 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า DEBUG เพิ่มปริมาณ log มากแค่ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   find /c " DEBUG " D:\hermes-learn\hermes-data\logs\agent.log
   ```
4. **อธิบาย:** `find` = คำสั่งค้นข้อความแบบง่ายของ Windows · `/c` = **นับ**จำนวนบรรทัดที่เจอแทนการแสดง · `" DEBUG "` = มีช่องว่างหน้า-หลัง เพื่อจับเฉพาะคอลัมน์ระดับ (ไม่จับคำว่า debug ในข้อความ) · ผลขึ้นต้นด้วยขีดและชื่อไฟล์ตัวใหญ่เป็นรูปแบบปกติของ `find` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** cloud ได้ 341 บรรทัดจากคำถามเดียว (+ ช่วง restart) ของจริงอาจมากกว่า
   ```text
   
   ---------- D:\HERMES-LEARN\HERMES-DATA\LOGS\AGENT.LOG: 421
   ```
   - 1. 👀 สังเกต `421`: จำนวนบรรทัด DEBUG จากคำถามเดียว (+ ช่วง restart)
   📋 แปะผลนี้
6. **ถ้า error:** `File not found` = path ผิด · ได้ 0 = restart ยังไม่เสร็จก่อนถาม หรือ config ไม่ได้เป็น DEBUG (ดูกล่อง 23)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (นับบรรทัด): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)** (อ่าน agent.log): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 27: ดูคำขอ HTTP ไป Anthropic 📋

1. **ทำไปเพื่ออะไร:** เห็นจังหวะที่ Hermes ส่งคำขอไป API และได้ `200 OK` กลับ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   findstr /c:"Sending HTTP Request" /c:"HTTP Response" D:\hermes-learn\hermes-data\logs\agent.log
   ```
4. **อธิบาย:** `findstr /c:"..." /c:"..."` = เอาบรรทัดที่ตรงข้อความใดข้อความหนึ่ง (บท 23) · สองบรรทัดนี้มาจากไลบรารี `anthropic` (logger `anthropic._base_client`) ซึ่งจดเฉพาะระดับ DEBUG · `"200 OK"` = API ตอบสำเร็จ (ถ้า `401` = key ผิด, `429` = ใช้เกินโควตา) · **⚠ ความเป็นส่วนตัว:** โหมด DEBUG มีบรรทัด `Request options: {... 'json_data': ...}` ที่มี system prompt และข้อความของคุณทั้งก้อน **ห้ามแปะบรรทัดนั้น** · key ไม่อยู่ในบรรทัดนั้น (cloud ค้นแล้วไม่เจอ และ `RedactingFormatter` `agent/redact.py:1949` กรอง secret ก่อนเขียน) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** แปะเฉพาะ 2 บรรทัดนี้ และ**ตัด `Headers({...})` ท้ายออก** เพราะมี id ขององค์กรและ workspace ใน Anthropic (ไม่ใช่ key แต่ไม่จำเป็นต้องแชร์)
   ```text
   2026-12-11 02:40:46,732 DEBUG anthropic._base_client: Sending HTTP Request: POST https://api.anthropic.com/v1/messages
   2026-12-11 02:40:47,585 DEBUG anthropic._base_client: HTTP Response: POST https://api.anthropic.com/v1/messages "200 OK" Headers({'date': ..., 'content-type': 'text/event-stream; charset=utf-8', 'anthropic-ratelimit-unified-status': 'allowed', 'anthropic-ratelimit-unified-5h-utilization': '0.18', 'request-id': 'req_…', ... (ตัดท้าย)})
   ```
   - 1. 👀 สังเกต `Sending HTTP Request: POST https://api.anthropic.com/v1/messages`: จังหวะที่ส่งคำขอไป Anthropic
   - 2. 👀 สังเกต `"200 OK"`: API ตอบสำเร็จ (401 = key ผิด, 429 = เกินโควตา)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีผล = ยังไม่ได้ DEBUG ตอนถาม · เห็น `401` = key ผิด กลับไปบท 22
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (ค้นบรรทัด HTTP): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)** (อ่าน agent.log): DEBUG ให้เห็นถึงระดับคำขอ HTTP ที่วิ่งออกไปอินเทอร์เน็ต ซึ่ง INFO ไม่แสดง แต่แลกกับไฟล์ที่ใหญ่ขึ้นมากและมีข้อความส่วนตัวอยู่ในไฟล์ · *เปรียบเทียบ:* เหมือนติดเครื่องบันทึกเสียงโทรศัพท์ทุกสาย ได้รายละเอียดครบแต่เทปเต็มเร็วและมีเรื่องส่วนตัวอยู่ในนั้น

#### ขั้นที่ 28: คืนค่าเป็น INFO

1. **ทำไปเพื่ออะไร:** ไม่ปล่อย DEBUG ทิ้งไว้: ไฟล์โตเร็วและเก็บบทสนทนาทั้งก้อน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config set logging.level INFO
   ```
4. **อธิบาย:** เขียน `logging.level: INFO` ทับ · ยังต้อง restart (กล่องถัดไป) · เปลี่ยนอะไร: `config.yaml` 1 ค่า
5. **ผลที่ควรเห็น:** 
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   ✓ Set logging.level = INFO in /opt/data/config.yaml
   ```
6. **ถ้า error:** undo (ถ้าต้องการ DEBUG อีก) = กล่อง 22
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml (logging.level)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml (logging.level)** (เขียนค่า): `logging.level: INFO`
   - ⑥ **hermes-data\config.yaml (logging.level) → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 29: restart อีกครั้ง

1. **ทำไปเพื่ออะไร:** ให้ gateway กลับไปจดระดับ INFO
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose restart
   ```
4. **อธิบาย:** เหมือนกล่อง 24 · เปลี่ยนอะไร: process ใน container เริ่มใหม่
5. **ผลที่ควรเห็น:** 
   ```text
   [+] Restarting 1/1
    ✔ Container hermes-learn-hermes-1  Started                1.5s
   ```
6. **ถ้า error:** ค้างนาน = ดู `docker compose ps`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → gateway (python, user hermes) → setup_logging() + RedactingFormatter
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง restart): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (stop + start): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → gateway (python, user hermes)** (gateway เริ่มใหม่): Docker Engine (WSL2) → gateway (python, user hermes)
   - ④ **gateway (python, user hermes) → setup_logging() + RedactingFormatter** (อ่าน INFO): gateway (python, user hermes) → setup_logging() + RedactingFormatter

#### ขั้นที่ 30: เข้า shell ใน container

1. **ทำไปเพื่ออะไร:** ดูโฟลเดอร์ log เดียวกันจากฝั่ง Linux
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes sh
   ```
4. **อธิบาย:** `sh` = shell ของ Linux ใน container (root, ไม่ผ่าน shim) · prompt เปลี่ยนเป็น `#` · **ออกด้วย `exit`** (กล่อง 32) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** prompt ใหม่
   ```text
   #
   ```
6. **ถ้า error:** `service "hermes" is not running` = รอ restart เสร็จ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → sh ใน container (root)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอ shell): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec แบบ TTY): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → sh ใน container (root)** (shell พร้อม): root

#### ขั้นที่ 31: ดูไฟล์ log จากใน container 📋

1. **ทำไปเพื่ออะไร:** เทียบกับ `dir` กล่อง 5: ไฟล์เดียวกัน ขนาดโตขึ้นหลัง DEBUG
2. **เปิดที่ไหน:** [Container] อยู่ที่: `ใน container (หลัง docker compose exec hermes sh)` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```sh
   ls -la /opt/data/logs
   ```
4. **อธิบาย:** `ls -la` = รายการไฟล์แบบละเอียด · `/opt/data/logs` = path ฝั่ง container ของ `D:\hermes-learn\hermes-data\logs` · เจ้าของ `hermes` เพราะ gateway รันเป็น user hermes · `gateway-shutdown-diag.log` เป็น `-rw-------` (อ่านได้เฉพาะ hermes) · **agent.log โตจาก ~45 KB เป็น ~170 KB** หลังคำถามเดียวในโหมด DEBUG · ถ้าไฟล์เกิน 5 MB จะถูกหมุนเป็น `agent.log.1`, `.2`, `.3` (เก็บ 3 ชุด) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บน Windows (9p) เจ้าของ/สิทธิ์อาจแสดงต่างจาก cloud
   ```text
   total 328
   drwxr-xr-x 1 hermes hermes   4096 Dec  8 06:49 .
   drwx------ 1 hermes hermes   4096 Dec 11 02:43 ..
   -rw-r--r-- 1 hermes hermes 242250 Dec 11 02:43 agent.log
   -rw-r--r-- 1 hermes hermes    932 Dec 11 02:42 container-boot.log
   drwxr-xr-x 1 hermes hermes   4096 Dec  8 06:42 curator
   -rw-r--r-- 1 hermes hermes   4635 Dec 11 00:20 default-plugins.log
   -rw-r--r-- 1 hermes hermes  20993 Dec 11 02:42 errors.log
   -rw-r--r-- 1 hermes hermes   4546 Dec 11 02:42 gateway-exit-diag.log
   -rw------- 1 hermes hermes   8533 Dec 11 02:42 gateway-shutdown-diag.log
   -rw-r--r-- 1 hermes hermes  29300 Dec 11 02:42 gateway.log
   -rw-r--r-- 1 hermes hermes      0 Dec  8 06:42 gateway_faulthandler.log
   drwxr-xr-x 1 hermes hermes   4096 Dec  8 06:42 gateways
   drwxr-xr-x 1 hermes hermes   4096 Dec 11 00:21 update_receipts
   ```
   - 1. 👀 สังเกต `242250 Dec 11 02:43 agent.log`: โตจาก ~107 KB เป็น ~242 KB หลังเปิด DEBUG
   📋 แปะผลนี้
6. **ถ้า error:** `No such file or directory` = พิมพ์ path ผิด (ตัวพิมพ์เล็ก-ใหญ่มีผลใน Linux)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** sh ใน container (root) → hermes-data\logs\ ↔ /opt/data/logs
   - ① **sh ใน container (root) → hermes-data\logs\ ↔ /opt/data/logs** (อ่าน /opt/data/logs): bind mount = hermes-data\logs

#### ขั้นที่ 32: ออกจาก container

1. **ทำไปเพื่ออะไร:** กลับมาที่ CMD
2. **เปิดที่ไหน:** [Container] อยู่ที่: `ใน container (หลัง docker compose exec hermes sh)` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```sh
   exit
   ```
4. **อธิบาย:** `exit` = ปิด shell · container ยังวิ่งต่อ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** ยังเห็น `#` = พิมพ์ `exit` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** sh ใน container (root) → CMD (cmd.exe)
   - ① **sh ใน container (root) → CMD (cmd.exe)** (จบ shell): sh ใน container (root) → CMD (cmd.exe)

#### ขั้นที่ 33: ดูขนาด agent.log จากฝั่ง Windows 📋

1. **ทำไปเพื่ออะไร:** ภาพ "หลัง" เทียบกับกล่อง 5
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   dir D:\hermes-learn\hermes-data\logs\agent.log
   ```
4. **อธิบาย:** `dir <ไฟล์>` = ดูไฟล์เดียว · เปิดอ่านทั้งไฟล์ได้ด้วย `code D:\hermes-learn\hermes-data\logs\agent.log` (VS Code จะอ่านอย่างเดียวได้ ห้ามแก้แล้ว save ขณะ Hermes รัน) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
    Directory of D:\hermes-learn\hermes-data\logs
   
   12/11/26  09:43 AM           248,188 agent.log
                  1 File(s)        248,188 bytes
   ```
   - 1. 👀 สังเกต `248,188 agent.log`: ใหญ่กว่าขั้นที่ 31 เล็กน้อย เพราะ gateway เขียนต่อระหว่างนั้น
   📋 แปะผลนี้
6. **ถ้า error:** `File Not Found` = path ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (ดูไฟล์): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → logs\agent.log (ทุกเรื่อง, ระดับตาม config)** (agent.log โตขึ้น): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 34: หยุด Hermes

1. **ทำไปเพื่ออะไร:** ปิดให้เรียบร้อยก่อนบทถัดไป (ไม่ลบอะไร)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose stop
   ```
4. **อธิบาย:** `stop` = หยุด container ไว้ ไม่ลบ (บท 11) · ข้อมูลและ log ใน hermes-data อยู่ครบ · ปิดหน้าต่างที่ 2 ได้ (`exit`) · เปลี่ยนอะไร: container หยุด
5. **ผลที่ควรเห็น:** 
   ```text
   [+] Stopping 1/1
    ✔ Container hermes-learn-hermes-1  Stopped                1.2s
   ```
6. **ถ้า error:** undo: `docker compose start`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งหยุด): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (SIGTERM → รอ → หยุด): gateway จด `Shutdown context: signal=SIGTERM` ลง errors.log (กล่อง 8)

#### ขั้นที่ 35: ยืนยันว่าหยุดแล้ว 📋

1. **ทำไปเพื่ออะไร:** เห็น STATUS Exited
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose ps -a
   ```
4. **อธิบาย:** `-a` = รวม container ที่หยุดแล้ว · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บน Windows ได้ `Exited (137)` ทุกครั้งตั้งแต่บท 21 แม้ `stop` จะเสร็จใน 1.2 วินาที (ยังไม่ยืนยันสาเหตุ) ข้อมูลใน hermes-data ไม่เสียหาย
   ```text
   NAME                    IMAGE                                          COMMAND                  SERVICE   CREATED      STATUS                       PORTS
   hermes-learn-hermes-1   nousresearch/hermes-agent:v0.23.6@sha256:0b…   "/opt/hermes/docker/…"   hermes    2 days ago   Exited (137) 8 seconds ago
   ```
   - 1. 👀 สังเกต `Exited (137)`: บน Windows ได้ 137 ทุกครั้ง แม้ stop จะเสร็จใน 1.2 วินาที (คำถามค้าง)
   📋 แปะผลนี้
6. **ถ้า error:** ยัง `Up` = รัน `docker compose stop` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอรายการทั้งหมด): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตอบสถานะ): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 36: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy` ไม่ใช่ข้าง compose.yaml ของ Hermes
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```
4. **อธิบาย:** `cd /d` = เปลี่ยนโฟลเดอร์ (และไดรฟ์) · ต่อจากนี้ `gh` และ `git` จะทำงานกับ repo บทเรียน และ `docker compose` จะหมายถึงเว็บบทเรียน (project `hermes-anatomy`) ไม่ใช่ Hermes · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-anatomy>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ clone (บท 08)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy** (เปลี่ยนโฟลเดอร์ปัจจุบัน): คำสั่ง gh/git/compose ต่อไปทำงานกับ repo บทเรียน

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน**

#### ขั้นที่ 37: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 24 ที่ยังอยู่ใน PR #56
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 56
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-3ifo87` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 24 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-3ifo87'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 38: เปิดเว็บบทเรียนดูบท 24

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/24-read-logs.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 39: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 56` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 40: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 56
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 41: merge บท 24

1. **ทำไปเพื่ออะไร:** รวมบท 24 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 56 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 24 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#56 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 42: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 24 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 43: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 24 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #56 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 44: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 45: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #56 ...`
6. **ถ้า error:** ไม่เห็น #56 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 46: ติด tag lesson-24

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-24 --target main --title "Lesson 24" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-24` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-24
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-24 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-24 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 47: build เว็บและ /v/24/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/24/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/24/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #54
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 48: ปิดเว็บบทเรียน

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

**(1) log คือเส้นทางตรวจย้อน (audit trail):** บรรทัดที่มี `[session]` ร้อยทุกขั้นของ turn ไว้ด้วยกัน ถ้าระบบมี Hermes หลายตัวคุยกัน ต้องมี id ร่วม (เช่น id งานหรือห้องกลาง) ที่ทุกตัวใส่ใน log เพื่อไล่เรื่องข้ามตัวได้ **(2) log ผูกกับ instance:** แต่ละ Hermes เขียน `/opt/data/logs` ของตัวเอง ระบบหลายตัวต้องคิดเรื่องรวม log ไว้ที่เดียว (บท 73 เรื่อง state) **(3) DEBUG มีข้อมูลส่วนตัว:** ในแอปหลายผู้ใช้ ต้องกำหนดว่าใครอ่าน log ได้ และห้ามเปิด DEBUG ค้างใน production (บท 74) **(4) วัดต้นทุนจาก log:** `API call #N ... in= out=` และ `api_calls=2/500` บอกจำนวนรอบและ token ต่อ turn ใช้ตั้งงบและเพดานของ agent ที่ทำงานต่อกันหลายตัว

## 9. Quiz

1. อยากรู้ว่า agent เรียก model กี่ครั้งในคำถามล่าสุด ควรดูที่ไหน
   - `docker compose logs`
   - `errors.log`
   - **`agent.log` บรรทัด `API call #N` / `Turn ended ... api_calls=`**
   - `container-boot.log`
   (กล่อง 19 · `agent/turn_usage.py:280`)
2. ทำไมถามครั้งเดียวในกล่อง 18 แต่เห็น `API call #1` และ `#2`
   - Hermes retry เพราะ error
   - **model ตอบเป็น `tool_use` ก่อน Hermes รัน tool แล้วส่ง `tool_result` กลับไปถามใหม่**
   - Hermes ถามสองโมเดลพร้อมกัน
   - หน้าต่างที่ 2 ส่งคำถามซ้ำ
   (กล่อง 18-19 · หัวข้อ 2.4)
3. แก้ `logging.level` เป็น DEBUG แล้ว แต่ไม่เห็นบรรทัด DEBUG เพราะอะไร
   - ต้องลบ agent.log ก่อน
   - DEBUG ใช้ไม่ได้ใน Docker
   - ต้องใส่ใน compose.yaml
   - **ยังไม่ได้ restart: `setup_logging()` อ่านค่าตอนโปรแกรมเริ่มเท่านั้น**
   (กล่อง 22-24 · `hermes_logging.py:381`)
4. ทำไมไม่ควรเปิด DEBUG ทิ้งไว้
   - **ไฟล์โตเร็วและมีบทสนทนา/system prompt ทั้งก้อนในบรรทัด `Request options`**
   - ทำให้ Claude ตอบช้าลง
   - ทำให้ API key หาย
   - Docker จะหยุด container
   (กล่อง 25-28)
5. `docker compose logs` ต่างจาก `hermes logs` ยังไง
   - เหมือนกันทุกอย่าง
   - **`docker compose logs` เห็นแค่ stdout/stderr ของ container ส่วน `hermes logs` อ่านไฟล์ละเอียดใน `hermes-data\logs`**
   - `hermes logs` อ่านได้เฉพาะ errors
   - `docker compose logs` อ่านจาก state.db
   (กล่อง 10 · หัวข้อ 2)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #56
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #56, tag `lesson-24`, `/v/24/` เปิดได้, ปิด issue #54

## 11. คำถามค้าง

- ขั้นที่ 8 (`hermes logs errors`) และ 15-17, 19 (หน้าต่างที่ 2 + `hermes logs -f` + รอยของ turn) ยังไม่ได้รับผลจาก Windows (ขั้นที่ 18 ทำแล้ว เห็นจากแถว #7-#10 ใน state.db)
- `Exited (137)` ตอน `stop` บน Windows ได้ทุกครั้ง แม้ stop จะเสร็จใน 1.2 วินาที (ไม่ใช่ timeout 10 วินาที) สาเหตุยังไม่ยืนยัน
- บรรทัด WARNING ที่ออกทาง `docker compose logs` มาจาก handler ตัวไหน (ยังไม่ยืนยัน)
- การหมุนไฟล์ (rotation) บน 9p ของ Windows ทำงานปกติไหม (agent.log ยังไม่ถึง 5 MB)

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| log (ไฟล์บันทึกการทำงาน) | ไฟล์ข้อความที่โปรแกรมเขียนเองว่าทำอะไรไปเมื่อไร หนึ่งบรรทัดต่อหนึ่งเหตุการณ์ Hermes เก็บไว้ใน `hermes-data\logs` (`agent.log`, `errors.log`, `gateway.log`) เปิดอ่านด้วย `hermes logs`, `type` หรือ VS Code ได้ | เหมือนสมุดบันทึกเวรยามที่จดทุกเหตุการณ์พร้อมเวลา |
| ระดับ log (DEBUG / INFO / WARNING / ERROR) | ป้ายความสำคัญของแต่ละบรรทัด เรียงจากละเอียดสุด DEBUG ไปถึงร้ายแรงสุด CRITICAL ตั้งระดับขั้นต่ำของ agent.log ด้วย `logging.level` ใน config.yaml (ค่าเริ่ม INFO) และต้อง restart ถึงจะมีผล | เหมือนแยกจดหมายเป็น ทั่วไป / ด่วน / ด่วนมาก แล้วเลือกว่าจะอ่านตั้งแต่ระดับไหน |
| ชื่อ logger / component | ชื่อส่วนของโปรแกรมที่เขียนบรรทัดนั้น เช่น `agent.conversation_loop` = ไฟล์ `agent/conversation_loop.py` Hermes จัดกลุ่มเป็น component (`gateway`, `agent`, `tools`, `cli`, `cron`, `gui`) ใช้กรองด้วย `hermes logs --component` | เหมือนลายเซ็นท้ายบันทึกที่บอกว่าแผนกไหนเป็นคนจด |
| session tag (`[local-…]` ใน log) | id ห้องแชตที่ Hermes แทรกในบรรทัด log ที่เกิดระหว่างทำงานในห้องนั้น ใช้ร้อยทุกขั้นของ turn เข้าด้วยกัน และกรองด้วย `hermes logs --session <id>` | เหมือนเลขออร์เดอร์ที่เขียนกำกับทุกใบงานในครัว ไล่ดูได้ว่าใบไหนเป็นของโต๊ะเดียวกัน |
| `hermes logs -f` | เฝ้าท้ายไฟล์ log แล้วพิมพ์บรรทัดใหม่ทันทีที่ถูกเขียน (หยุดด้วย Ctrl+C) ต่างจาก `docker compose logs -f` ที่เห็นแค่ stdout/stderr ของ container | เหมือนนั่งเฝ้าจอกล้องวงจรปิดแทนการเปิดดูเทปย้อนหลัง |
| log rotation (หมุนไฟล์ log) | เมื่อไฟล์ log ใหญ่เกินกำหนด (agent.log 5 MB) โปรแกรมจะย้ายไฟล์เดิมเป็น `agent.log.1` แล้วเริ่มไฟล์ใหม่ เก็บไว้จำนวนจำกัด (3 ชุด) ไฟล์เก่าที่สุดถูกลบ กันดิสก์เต็ม | เหมือนสมุดบันทึกที่พอเต็มเล่มก็เก็บเข้าตู้ แล้วทิ้งเล่มที่เก่าที่สุด |
| tool call (tool_use / tool_result) | model ไม่รันคำสั่งเอง มันตอบกลับเป็นคำขอใช้ tool (`tool_use`) Hermes รัน tool นั้นจริงแล้วส่งผล (`tool_result`) กลับไปให้ model ในคำขอรอบถัดไป หนึ่งคำถามจึงเรียก model ได้หลายครั้ง ใน state.db ผลของ tool เก็บเป็นข้อความ role `tool` | เหมือนเชฟโทรถามซัพพลายเออร์ แล้วซัพพลายเออร์ขอให้ชั่งของในครัวก่อน เชฟชั่งเสร็จแล้วโทรกลับไปบอกผล |
| DEBUG กับข้อมูลส่วนตัว | ระดับ DEBUG จดคำขอที่ส่งไป API ทั้งก้อน (system prompt และข้อความของคุณ) ไฟล์จึงโตเร็วและมีข้อมูลส่วนตัว ใช้เฉพาะตอนตามหาปัญหา แล้วคืนค่าเป็น INFO และอย่าแชร์ไฟล์นั้น | เหมือนติดเครื่องอัดเสียงทุกสายโทรศัพท์ ได้รายละเอียดครบแต่เทปมีเรื่องส่วนตัวอยู่ด้วย |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [logs / -f (follow)](11-compose-basics.md) (บท 11) · [config.yaml](21-first-boot.md) (บท 21) · [gateway](21-first-boot.md) (บท 21) · [session (ห้องสนทนา)](23-first-chat.md) (บท 23) · [token ของ model (in / out)](23-first-chat.md) (บท 23) · [bind mount](13-volume-bind.md) (บท 13) · [stdin และ < ใน CMD](23-first-chat.md) (บท 23) · [code page (chcp)](23-first-chat.md) (บท 23)
<!-- glossary:end -->
