# บท 23: คุยกับ Hermes ครั้งแรก แล้วเทียบ state.db ก่อน-หลัง

- Phase 2: ติดตั้ง Hermes ใน Docker · anatomy: `cli`, `sessions` · shell: [CMD], [Container]
- issue #53 · PR #55 · หน้าเว็บ `site/lessons/23-first-chat.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux ext4, 2026-12-10) กับ image v0.23.6 · **cloud ไม่มี API key จริง** จึงชี้ Hermes ไปที่ mock server เฉพาะตอนทดสอบ: โครงข้อมูล, log, คำขอที่ส่ง เป็นของจริง แต่**ข้อความคำตอบและตัวเลข token เป็นของ mock**
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก **แปะผลของทุก 📋 รวมในข้อความเดียว** · **ห้ามแปะ API key และเนื้อ `hermes-data\.env`** · เปิด Docker Desktop ให้ Engine running ก่อน
> **มีค่าใช้จ่าย:** ขั้นที่ 11, 17, 26 เรียก Claude จริง · **ไฟล์ที่สร้างเอง:** `D:\hermes-learn\hermes-docker\lab23\peek_state.py` (v1 ขั้นที่ 8, v2 ขั้นที่ 18)
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## 1. เป้าหมาย

- ส่งคำถามให้ Claude ผ่าน Hermes ได้ 3 แบบ: `--oneshot`, `--resume`, แบบโต้ตอบ (`/exit`)
- อธิบายได้ว่า `hermes chat` เป็น client ของ gateway (ticket ทาง `gateway.sock` + websocket) และ agent loop ที่เรียก Anthropic อยู่ใน gateway
- เขียนสคริปต์ Python ส่อง `state.db` แบบ read-only แล้วเทียบตาราง `sessions`, `messages`, `session_model_usage`, `system_prompts` ก่อน-หลัง
- รู้ว่า model ไม่มีความจำ: ทุก turn Hermes ส่งประวัติทั้งห้องจาก state.db ไปใหม่ (`history=N` ใน log)
- ส่งออกห้องเป็น JSONL และอ่าน field ของห้อง/ข้อความได้

## 1.1 ความรู้ที่ต้องมีก่อน

บท 15 (`exec`) · บท 20 (bind mount, 9p, WAL) · บท 21 (gateway ใต้ s6, `gateway.sock`) · บท 22 (API key, `hermes status`, shim)


## 2. ใครคุยกับ Claude และความจำอยู่ที่ไหน
บท 22 ใส่ key แล้ว บทนี้ใช้มันจริงครั้งแรก · สิ่งที่ต้องเข้าใจก่อนพิมพ์คือ **มีโปรแกรมสองตัว**: ตัวที่คุณพิมพ์ (`hermes chat`) กับตัวที่คุยกับ Claude จริง (gateway ที่ s6 เฝ้าอยู่ตั้งแต่บท 21)
  · และ**model ไม่มีความจำ** ทุกครั้งที่ถาม Hermes ดึงประวัติทั้งห้องจาก `state.db` ส่งไปใหม่
```text
CMD: docker compose exec hermes hermes chat -q "..." --oneshot
└─ shim → uid hermes → hermes chat  (client)                     hermes_cli/gateway_chat.py:1 "never AIAgent"
   ├─ launch_from_args() → run_gateway_chat()                   gateway_chat.py:364, :185
   ├─ _session_ticket(): verb "session-ticket" ทาง gateway.sock  gateway_client.py:288, :260
   ├─ connect_gateway(): websocket 127.0.0.1                    gateway_client.py:334
   ├─ RPC session.create {source: "oneshot"}                    gateway_chat.py:246
   └─ RPC prompt.submit {text}                                  gateway_chat_view.py:355
        └─ gateway (tui_gateway) @method("prompt.submit")       tui_gateway/methods_prompt.py:856
             └─ AIAgent.run_conversation()                      run_agent.py:216, agent/conversation_loop.py:1820
                  ├─ log "conversation turn ... history=N"      agent/turn_context.py:1278
                  ├─ convert_messages_to_anthropic() + build_anthropic_kwargs()
                  │     → POST https://api.anthropic.com/v1/messages     anthropic_message_convert.py:761, anthropic_adapter.py:718
                  ├─ log "API call #1 ... in= out="              agent/turn_usage.py:280
                  ├─ create_session() / append_message() → /opt/data/state.db   hermes_state.py:312, :420
                  └─ log "Turn ended" → gateway "response ready"  turn_finalizer.py:384, gateway/run_turn_persistence.py:164
```

| แบบ | คำสั่ง | source ใน state.db | ห้อง | `sessions list` เห็นไหม | ชื่อห้อง (title) |
|---|---|---|---|---|---|
| ถามครั้งเดียว | `hermes chat -q "..." --oneshot` | `oneshot` | ใหม่ทุกครั้ง | ไม่เห็น (ต้อง `--all`) `sessions_cmd.py:338` | ไม่มี |
| คุยต่อห้องเดิม | `hermes chat --resume latest -q "..." --oneshot` | คงของห้องเดิม | เดิม (+2 ข้อความ) | ตามห้องเดิม | ตามห้องเดิม |
| โต้ตอบ | `hermes chat` แล้ว `/exit` | `local` | ใหม่ | เห็น | มี (cloud = ข้อความแรก) |
### 2.1 ตารางใน state.db ที่บทนี้ดู
`state.db` เป็น **SQLite** มี 28 ตาราง (schema version 34 `persistence/sqlite/_schema_ddl.py:87`) ส่วนใหญ่เป็นของ gateway (routing, admission, heartbeat) บทนี้ดู 4 ตารางที่เก็บ "บทสนทนา":

| ตาราง | หนึ่งแถวคือ | คอลัมน์สำคัญ | สร้างที่ | หลังคำถามแรก |
|---|---|---|---|---|
| `sessions` | ห้องสนทนา 1 ห้อง | `id` (`local-`+hex 64 ตัว), `source`, `model`, `billing_provider`, `message_count`, `input_tokens`/`output_tokens`, `api_call_count`, `started_at`/`ended_at` (วินาทีแบบ Unix), `end_reason`, `title`, `system_prompt_hash` | `_schema_ddl.py:139` | 1 |
| `messages` | ข้อความ 1 ก้อน | `session_id`, `role` (`user`/`assistant`/`tool`), `content`, `timestamp`, `finish_reason`, `tool_calls`, `message_uid` | `:210` | 2 |
| `session_model_usage` | ยอดใช้ต่อ (ห้อง, model, provider) | `api_call_count`, token ทุกชนิด, `estimated_cost_usd`, `cost_status` | `:243` | 1 |
| `system_prompts` | ข้อความ system prompt 1 แบบ | `hash` (sha256), `prompt` (cloud: 11,381 และ 29,996 ตัวอักษร) | `:134` | 2 |
**รูปแบบข้อความใน state.db ไม่ใช่รูปแบบของ Anthropic:** Hermes เก็บแบบกลาง (role `user`/`assistant`/`tool` และ `tool_calls` แบบ function) ใช้ได้กับทุก provider แล้วค่อยแปลงตอนส่ง (`convert_messages_to_anthropic()` `agent/anthropic_message_convert.py:761`) · ใน `messages` ที่ส่งจริงทุกก้อนมี `cache_control: ephemeral` คือการขอให้ Anthropic จำส่วนต้นของคำขอไว้ชั่วคราว ครั้งถัดไปคิดเงินส่วนนั้นถูกลง (prompt caching `agent/prompt_caching.py:3`)
**WAL บน Windows:** cloud (ext4) มีไฟล์ `state.db-wal` และ `state.db-shm` ข้าง ๆ (โหมด WAL: เขียนต่อท้ายไฟล์แยกก่อนแล้วค่อยรวม) แต่ `D:\hermes-learn\hermes-data` เป็น 9p ข้าม VM Hermes จึงไม่เปิด WAL (`sqlite_support.py:423`) เห็นจริงในบท 21 · ผลคือบน Windows มีแค่ `state.db` ไฟล์เดียว
**ทำไมสคริปต์ต้องรันใน container:** Windows ไม่มี `sqlite3` และ image ก็ไม่มีโปรแกรม `sqlite3` แต่มี `python3` (`/opt/hermes/.venv/bin/python3`) · เราส่งไฟล์ `.py` บน Windows เข้า stdin ของ `python3 -` ด้วย `<` ของ CMD จึงไม่ต้อง copy ไฟล์เข้า container หรือ mount เพิ่ม · **อย่าเปิด state.db ด้วยโปรแกรมบน Windows ตอน Hermes รันอยู่** (ล็อกไฟล์ข้าม 9p ไม่น่าเชื่อถือ บท 20)
**Docker สองความหมาย:** บทนี้ยังเป็น (ก) Hermes รันใน Docker · ในคำขอมี tool `terminal` ซึ่งตอนนี้รันคำสั่งในตัว container เอง (backend `local`) การให้ tool ไปรันในอีก container (ข) อยู่บท 44 · คำถามในบทนี้ไม่สั่งให้ใช้ tool


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/23-first-chat.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b44`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **CMD (cmd.exe) → docker compose (CLI)** (docker compose exec hermes hermes chat -q ...): CMD มี TTY
   - ▶ ข้อมูลเข้า:
      ```text
      คุณพิมพ์ใน CMD:
      docker compose exec hermes hermes chat -q "Say hello and introduce yourself in one short sentence." --oneshot
      ```
   - ◀ ข้อมูลออก:
      ```text
      compose รู้ว่า service hermes อยู่ใน project hermes-learn
      แล้วขอให้ Engine รันคำสั่งนี้ใน container ที่วิ่งอยู่
      ```
2. **docker compose (CLI) → hermes shim (/opt/hermes/bin/hermes)** (exec เข้า container): root → shim → user hermes (บท 22)
   - ▶ ข้อมูลเข้า:
      ```text
      คำขอ exec: cmd=["hermes","chat","-q","Say hello and introduce yourself in one short sentence.","--oneshot"]  user=root  tty=true
      ```
   - ◀ ข้อมูลออก:
      ```text
      process ใน container: uid=10000 hermes chat -q "Say hello and introduce yourself in one short sentence." --oneshot
      (shim สลับจาก root เป็น user hermes ให้)
      ```
3. **hermes shim (/opt/hermes/bin/hermes) → hermes chat (ตัว client)** (hermes chat = client): โปรแกรมที่คุณพิมพ์เป็นแค่หน้าจอ ตัวที่คุยกับ Claude จริงคือ gateway ที่รันอยู่เบื้องหลังตลอด · *เปรียบเทียบ:* เหมือนพนักงานหน้าร้านที่รับออร์เดอร์ ส่วนเชฟอยู่ในครัว
   - ▶ ข้อมูลเข้า:
      ```text
      argv: -q "Say hello and introduce yourself in one short sentence." --oneshot
      ```
   - ◀ ข้อมูลออก:
      ```text
      งานที่ client เตรียมส่ง: text="Say hello and introduce yourself in one short sentence.", source="oneshot"
      (client ไม่เรียก model เอง)
      ```
4. **hermes chat (ตัว client) → gateway.sock + websocket 127.0.0.1** (ขอ ticket ทาง gateway.sock): `_session_ticket()` `gateway_client.py:288`
   - ▶ ข้อมูลเข้า:
      ```text
      ทาง gateway.sock:
      {"protocol": 1, "id": 1, "verb": "session-ticket", "params": {"purpose": "interactive", …}}
      ```
   - ◀ ข้อมูลออก:
      ```text
      ได้ ticket กลับมา แล้วใช้เปิด websocket ไปที่ 127.0.0.1 (ข้างใน container เท่านั้น)
      ```
5. **gateway.sock + websocket 127.0.0.1 → gateway (python, user hermes)** (websocket: session.create + prompt.submit): `tui_gateway/methods_prompt.py:856`
   - ▶ ข้อมูลเข้า:
      ```text
      RPC 1: session.create {"source": "oneshot"}
      RPC 2: prompt.submit {"text": "Say hello and introduce yourself in one short sentence."}
      ```
   - ◀ ข้อมูลออก:
      ```text
      gateway สร้างห้อง id = local-8d2f5bc9…
      แล้วรับข้อความเข้าคิวของห้องนั้น
      ```
6. **gateway (python, user hermes) → agent loop (AIAgent ใน gateway)** (AIAgent.run_conversation()): `run_agent.py:216`, `agent/conversation_loop.py:1820`
   - ▶ ข้อมูลเข้า:
      ```text
      ข้อความใหม่ 1 ก้อน + ประวัติของห้อง (ยังว่าง)
      history = []
      ```
   - ◀ ข้อมูลออก:
      ```text
      agent loop เริ่ม turn: log
      conversation turn: session=local-8d2f5bc9… ... history=0 msg='Say hello and introduce yourself in one short sentence.'
      ```
7. **agent loop (AIAgent ใน gateway) → Anthropic API (api.anthropic.com)** (POST /v1/messages): ทุกคำถาม Hermes ส่งกฎการทำงาน (system prompt) รายการเครื่องมือ และประวัติทั้งห้องไปให้ model ใหม่ทั้งหมด model ไม่จำอะไรข้ามครั้ง · *เปรียบเทียบ:* เหมือนส่งแฟ้มคดีทั้งแฟ้มให้ที่ปรึกษาอ่านทุกครั้งที่ถามคำถามใหม่
   - ▶ ข้อมูลเข้า:
      ```text
      POST /v1/messages
      {"model": "claude-sonnet-5-5", "system": [2 ก้อน], "tools": [18 ตัว],
       "messages": [{"role": "user", "content": "Say hello and introduce yourself in one short sentence."}], "stream": true}
      ```
   - ◀ ข้อมูลออก:
      ```text
      Anthropic ตอบกลับเป็น stream ทีละชิ้น (text delta) จนจบด้วย stop_reason = end_turn
      ```
8. **Anthropic API (api.anthropic.com) → agent loop (AIAgent ใน gateway)** (คำตอบ (stream)): Anthropic API (api.anthropic.com) → agent loop (AIAgent ใน gateway)
   - ▶ ข้อมูลเข้า:
      ```text
      ข้อความที่ stream กลับมา:
      สวัสดีครับ ผมคือ Hermes (คำตอบนี้มาจาก mock server ใน cloud) …
      ```
   - ◀ ข้อมูลออก:
      ```text
      log: API call #1: ... in=1500 out=42
      log: Turn ended: reason=text_response(finish_reason=stop) api_calls=1/500
      (ตัวเลขเป็นของ mock)
      ```
9. **agent loop (AIAgent ใน gateway) → hermes-data\state.db ↔ /opt/data/state.db** (sessions + messages + usage): ทุกห้องและทุกข้อความถูกจดลง state.db ทันที ครั้งหน้าที่คุยต่อ Hermes อ่านจากที่นี่ไปส่งให้ model · *เปรียบเทียบ:* เหมือนสมุดบันทึกการประชุม ครั้งหน้าเปิดอ่านต่อจากหน้าที่ค้างไว้
   - ▶ ข้อมูลเข้า:
      ```text
      ข้อความ 2 ก้อนของ turn นี้:
      user: "Say hello and introduce yourself in one short sentence."
      assistant: "สวัสดีครับ ผมคือ Hermes (คำตอบนี้มาจาก mock server ใน cloud) …"
      ```
   - ◀ ข้อมูลออก:
      ```text
      state.db: sessions +1 (source=oneshot) · messages +2 (#1 user, #2 assistant)
      session_model_usage +1 · system_prompts +2
      ```
10. **agent loop (AIAgent ใน gateway) → hermes-data\logs\agent.log** (log ของ turn): `agent/turn_context.py:1278`, `turn_usage.py:280`
   - ▶ ข้อมูลเข้า:
      ```text
      เหตุการณ์ของ turn: เริ่ม → เรียก model → จบ → ส่งคำตอบ
      ```
   - ◀ ข้อมูลออก:
      ```text
      agent.log +4 บรรทัด: conversation turn / API call #1 / Turn ended / response ready
      ```
11. **python3 ใน container (อ่านอย่างเดียว) → hermes-data\state.db ↔ /opt/data/state.db** (peek_state.py อ่านแบบ ro): สคริปต์ของคุณ
   - ▶ ข้อมูลเข้า:
      ```text
      สคริปต์ peek_state.py: SELECT COUNT(*) FROM sessions / messages / …
      (เปิดแบบ mode=ro)
      ```
   - ◀ ข้อมูลออก:
      ```text
      sessions             1
      messages             2
      session_model_usage  1
      system_prompts       2
      ```
12. **hermes-data\state.db ↔ /opt/data/state.db → hermes-data\exports\*.jsonl** (sessions export → JSONL): `sessions_cmd.py:415`
   - ▶ ข้อมูลเข้า:
      ```text
      hermes sessions export /opt/data/exports/ --source oneshot
      ```
   - ◀ ข้อมูลออก:
      ```text
      ไฟล์ hermes-data\exports\hermes_session_local-8d2f5bc9….jsonl
      1 บรรทัด = 1 ห้อง: {"id": "local-8d2f5bc9…", "source": "oneshot", "messages": [ … ]}
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `sessions.id` | string `local-`+64 hex | id ของห้อง ใช้กับ `--resume` | gateway (`session.create`) | `hermes sessions`, `--resume` | `/opt/data/state.db` | `hermes-data\state.db` |
| `sessions.source` | string | `oneshot` / `local` / `telegram` … ใช้กรอง list | `hermes chat` ส่งมาตอนสร้างห้อง | `sessions list` (`sessions_cmd.py:338`) | state.db | state.db |
| `sessions.message_count` / `api_call_count` / `input_tokens` / `output_tokens` | integer | ยอดรวมของห้อง | agent loop หลังแต่ละ turn | สถิติ, คิดเงิน | state.db | state.db |
| `sessions.end_reason` | string | `cli_close` = client ปิดห้องเอง | client ตอนจบ | - | state.db | state.db |
| `sessions.title` | string / null | ชื่อห้อง (ห้อง one-shot = null) | gateway (title generation) | `sessions list` | state.db | state.db |
| `messages.role` | `user` / `assistant` / `tool` | ใครพูด (รูปแบบกลาง ไม่ใช่ของ Anthropic) | `append_message()` `hermes_state.py:420` | agent loop ตอน resume | state.db | state.db |
| `messages.content` | text | ข้อความ | agent loop | agent loop, export | state.db | state.db |
| `messages.finish_reason` | string | `stop` = model ตอบจบเอง (`tool_calls` = ขอใช้ tool บท 24) | agent loop | - | state.db | state.db |
| `session_model_usage` | แถวต่อ (ห้อง, model, provider) | token และค่าใช้จ่ายประมาณ | agent loop | `hermes insights` (ยังไม่ได้ลอง) | state.db | state.db |
| `system_prompts.hash` / `prompt` | sha256 / text | system prompt เก็บครั้งเดียว อ้างด้วย hash | agent loop | agent loop | state.db | state.db |
| บรรทัด `conversation turn` / `API call #N` / `Turn ended` | log INFO | รอยของหนึ่ง turn พร้อม session id | `turn_context.py:1278`, `turn_usage.py:280`, `turn_finalizer.py:384` | คุณ (บท 24) | `/opt/data/logs/agent.log` | `hermes-data\logs\agent.log` |
| `hermes_session_<id>.jsonl` | JSONL (1 บรรทัด/ห้อง) | สำเนาห้องทุก field + `messages[]` + `timings` | `hermes sessions export` `sessions_cmd.py:415` | คุณ (VS Code) | `/opt/data/exports/` | `hermes-data\exports\` |
| `lab23\peek_state.py` | Python | สคริปต์ส่อง state.db แบบ read-only | คุณ (VS Code) | `python3 -` ใน container ผ่าน stdin | ไม่มี (ส่งทาง stdin) | `hermes-docker\lab23\peek_state.py` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `hermes_cli/_parser.py:235`, `:239`, `:250` · `cli.py:848` (`_should_seed_interactive()`)
- `hermes_cli/gateway_chat.py:1`, `:164` (`_resume_latest()`), `:185` (`run_gateway_chat()`), `:246`, `:364` (`launch_from_args()`)
- `hermes_cli/gateway_client.py:260` (`private_control_query()`), `:288` (`_session_ticket()`), `:334` (`connect_gateway()`) · `hermes_cli/gateway_chat_view.py:355` · `tui_gateway/methods_prompt.py:856`
- `run_agent.py:216` (`AIAgent`) · `agent/conversation_loop.py:1820` (`run_conversation()`) · `agent/turn_context.py:1278` · `agent/turn_usage.py:280` · `agent/turn_finalizer.py:384` · `gateway/run_turn_persistence.py:164`
- `agent/anthropic_message_convert.py:761` · `agent/anthropic_adapter.py:718` · `agent/prompt_caching.py:3`
- `hermes_state.py:312` (`create_session()`), `:420` (`append_message()`) · `gateway/session_identity.py:77` · `persistence/sqlite/_schema_ddl.py:87`, `:134`, `:139`, `:210`, `:243`
- `hermes_cli/sessions_cmd.py:338`, `:341`, `:415` · `sqlite_support.py:423` · `hermes_cli/observability/shared_metrics_consent.py:133`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) **หน้าต่างเดียวตลอดบท** ทำทีละกล่องตามลำดับ · กล่อง 2-31 อยู่ที่ `D:\hermes-learn\hermes-docker` (กล่อง 24-25 อยู่ใน container) · ไฟล์ที่คุณสร้างเอง: `lab23\peek_state.py` (v1 กล่อง 8 → v2 กล่อง 18) · **กล่อง 11, 17, 26 เรียก Claude จริง (มีค่าใช้จ่าย)**

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกคำสั่ง `docker compose` ของบทนี้ต้องรันข้าง `compose.yaml` ของ Hermes
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```
4. **อธิบาย:** `cd` = เปลี่ยนโฟลเดอร์ · `/d` = เปลี่ยนไดรฟ์ไป D: ด้วยในคำสั่งเดียว (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่าง CMD นี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (กลับไปบท 20 ขั้นที่ 1)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (เปลี่ยนโฟลเดอร์ปัจจุบัน): คำสั่งต่อไปจะหา `compose.yaml` และ `.env` ที่นี่

#### ขั้นที่ 2: ให้ CMD แสดง UTF-8 (ภาษาไทยและสัญลักษณ์)

1. **ทำไปเพื่ออะไร:** ให้คำตอบภาษาไทยและเครื่องหมาย ✓ ☤ ของ Hermes ขึ้นจอถูก (บท 21 เห็น ✓ กลายเป็น `Γ£ô`)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```
4. **อธิบาย:** `chcp` = เปลี่ยน code page (ตารางแปลงตัวเลขเป็นตัวอักษร) ของหน้าต่าง CMD นี้ · `65001` = UTF-8 ซึ่งเป็นแบบที่โปรแกรมใน container ส่งออกมา · ค่าเดิมของ Windows ภาษาไทยมักเป็น `874` หรือ `437` · มีผลเฉพาะหน้าต่างนี้ ปิดแล้วกลับเป็นค่าเดิม · PowerShell ใช้ `[Console]::OutputEncoding = [Text.Encoding]::UTF8` แทน (ไม่ใช้ในบทนี้) · เปลี่ยนอะไร: การแสดงผลของหน้าต่างนี้เท่านั้น
5. **ผลที่ควรเห็น:** 
   ```text
   Active code page: 65001
   ```
6. **ถ้า error:** ภาษาไทยยังเป็นสี่เหลี่ยม = ฟอนต์ของ CMD ไม่มีตัวไทย คลิกขวาแถบหัวหน้าต่าง → Properties → Font เลือก `Consolas` หรือใช้ Windows Terminal (ไม่กระทบผลของบท) · undo: `chcp 874` (หรือเลขเดิมที่จดไว้จาก `chcp` เปล่า ๆ) หรือปิดหน้าต่าง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (เปลี่ยน code page): โปรแกรมส่งตัวอักษรมาเป็นตัวเลข CMD ต้องรู้ว่าใช้ตารางไหนแปลงกลับ ถ้าใช้ผิดตาราง ภาษาไทยกับสัญลักษณ์จะเพี้ยน · *เปรียบเทียบ:* เหมือนอ่านจดหมายภาษาไทยด้วยพจนานุกรมภาษาอังกฤษ อ่านออกเป็นตัวประหลาด

#### ขั้นที่ 3: เริ่ม Hermes ที่บท 22 stop ไว้

1. **ทำไปเพื่ออะไร:** ปลุก container เดิมที่มี key ของบท 22 อยู่แล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose start
   ```
4. **อธิบาย:** `start` = เริ่ม container ที่มีอยู่แล้ว ไม่สร้างใหม่ (บท 22) · gateway จะโหลด `hermes-data\.env` (key) และ `config.yaml` (provider/model) ตอนเริ่ม · เปลี่ยนอะไร: container กลับมาวิ่ง
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
   - 1. 👀 สังเกต `Started`: container กลับมาวิ่งแล้ว (ไม่ได้สร้างใหม่)
6. **ถ้า error:** `has no container to start` = เคย `down` ไปแล้ว ใช้ `docker compose up -d` (ข้อมูลใน hermes-data ยังอยู่) · `error during connect` = เปิด Docker Desktop ให้ขึ้น Engine running ก่อน · undo: `docker compose stop`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6-overlay /init (PID 1) → gateway (python, user hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งเริ่ม): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (start container เดิม): ไม่ดึง image ใหม่
   - ③ **Docker Engine (WSL2) → s6-overlay /init (PID 1)** (/init เริ่มใหม่): ลำดับเดียวกับบท 21
   - ④ **s6-overlay /init (PID 1) → gateway (python, user hermes)** (เริ่ม gateway): gateway คือตัวที่จะคุยกับ Claude แทนคุณในบทนี้

#### ขั้นที่ 4: รอให้ขึ้น Up

1. **ทำไปเพื่ออะไร:** ยืนยันว่า container วิ่งอยู่ก่อนคุย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose ps
   ```
4. **อธิบาย:** แสดงเฉพาะ container ที่รันอยู่ · รอราว 30 วินาทีหลัง start ให้ gateway พร้อม · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** STATUS ขึ้นต้นด้วย `Up`
   ```text
   NAME                    IMAGE                                          COMMAND                  SERVICE   CREATED        STATUS          PORTS
   hermes-learn-hermes-1   nousresearch/hermes-agent:v0.23.6@sha256:0b…   "/opt/hermes/docker/…"   hermes    xx hours ago   Up 30 seconds
   ```
   - 1. 👀 สังเกต `Up 30 seconds`: ต้องขึ้นต้นด้วย `Up` ถึงจะคุยได้ ถ้าเป็น `Restarting` ให้ดู log ก่อน
6. **ถ้า error:** ไม่มีแถว / `Restarting` = ดู `docker compose logs --tail 50` แล้วแปะกลับมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอรายการ): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตอบสถานะ): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 5: เช็กว่ามี provider ก่อนคุย 📋

1. **ทำไปเพื่ออะไร:** ยืนยันผลของบท 22: provider เชื่อมแล้ว และ gateway วิ่งอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes status
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · บรรทัดที่ต้องดู: `Provider:` (ตัวที่ใช้จริง), `Providers:` (ตัวที่มี credential), `Gateway: ✓ running` (**สำคัญในบทนี้**: `hermes chat` ส่งงานให้ gateway ทำ ถ้า gateway ไม่วิ่งจะคุยไม่ได้) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ถ้าบท 22 เลือก provider อื่น `Provider:` จะเป็นชื่อนั้น (เช่น `custom` สำหรับ OpenRouter) ไม่เป็นไร
   ```text
     Model:        claude-sonnet-5-5
     Provider:     Anthropic
     Providers:    anthropic
     Gateway:      ✓ running
     Platforms:    api_server
     Jobs:         0
   ```
   - 1. 👀 สังเกต `Provider:     Anthropic`: provider ที่ตั้งไว้ในบท 22
   - 2. 👀 สังเกต `✓ running`: gateway ต้องวิ่งอยู่ เพราะ `hermes chat` ส่งงานให้ gateway ทำ
   📋 แปะผลนี้
6. **ถ้า error:** `Providers: none connected` = key ยังไม่เข้า กลับไปบท 22 กล่อง 15 · `Gateway: ✗` = แปะ `docker compose logs --tail 50`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (อ่านค่าตั้งและสถานะ): `config.yaml` model.* + `gateway_state.json`
   - ⑥ **hermes-data\config.yaml → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 6: ดูไฟล์ state.db ก่อนคุย 📋

1. **ทำไปเพื่ออะไร:** บันทึกภาพ "ก่อน": ขนาดและไฟล์ข้าง ๆ ของฐานข้อมูลการสนทนา
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   dir D:\hermes-learn\hermes-data\state.db*
   ```
4. **อธิบาย:** `dir` = แสดงรายการไฟล์ · `state.db*` = ทุกไฟล์ที่ขึ้นต้นด้วย `state.db` (`*` = อะไรก็ได้) · `state.db` คือ **SQLite** (ฐานข้อมูลที่อยู่ในไฟล์เดียว ไม่ต้องมี server) ที่เก็บทุกห้องแชต (session) และทุกข้อความ (path มาจาก `gateway/session_identity.py:77`) · บูตครั้งแรก (บท 21) สร้างไว้แล้ว ตอนนี้ยังว่าง · **บน Windows ไม่มี `state.db-wal`/`-shm`** เพราะ Hermes ไม่เปิดโหมด WAL บน 9p (`sqlite_support.py:423`, บท 20-21) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** cloud (ext4) มี `state.db-wal` และ `state.db-shm` เพิ่ม บน Windows ไม่ควรมี · จดขนาดของ `state.db` ไว้เทียบขั้นที่ 29
   ```text
    Directory of D:\hermes-learn\hermes-data
   
   xx/xx/2026  xx:xx           434,176 state.db
   xx/xx/2026  xx:xx                 0 state.db.fts_rebuild.lock
   xx/xx/2026  xx:xx                 0 state.db.quarantine.lock
   ```
   - 1. 👀 สังเกต `434,176 state.db`: จดขนาดนี้ไว้ เทียบกับขั้นที่ 29
   - 2. 👀 สังเกต `state.db.fts_rebuild.lock`: มีแค่ไฟล์ `.lock` ไม่มี `state.db-wal` เพราะ Windows ใช้ 9p
   📋 แปะผลนี้
6. **ถ้า error:** `File Not Found` = Hermes ยังไม่เคยบูต (บท 21) หรือ path ผิด ลอง `dir D:\hermes-learn\hermes-data` · เห็น `state.db-wal` บน Windows = แปะกลับมา (ไม่ตรงกับโค้ด)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (อ่านรายการไฟล์บน D:): ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\state.db ↔ /opt/data/state.db** (ไฟล์เดียวกับ /opt/data/state.db): state.db คือสมุดบันทึกการสนทนาทั้งหมดของ Hermes เป็นไฟล์ฐานข้อมูลไฟล์เดียว เปิดดูข้างในด้วย type ไม่ได้เพราะเป็นข้อมูลแบบไบนารี เราจึงต้องใช้โปรแกรมช่วยอ่าน (ขั้นที่ 9) · *เปรียบเทียบ:* เหมือนแฟ้มเอกสารที่ปิดผนึก ต้องใช้เจ้าหน้าที่เปิดอ่านให้ มองจากปกไม่เห็นเนื้อใน

#### ขั้นที่ 7: สร้างโฟลเดอร์ lab23

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ส่องฐานข้อมูลของบทนี้ (อยู่นอก hermes-data จึงไม่ปนกับข้อมูลของ Hermes)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab23
   ```
4. **อธิบาย:** `mkdir` = สร้างโฟลเดอร์ (บท 01) · ได้ `D:\hermes-learn\hermes-docker\lab23` · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่บน D:
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** `A subdirectory or file lab23 already exists.` = มีแล้ว ใช้ต่อได้ · undo: `rmdir /s lab23` (ลบทั้งโฟลเดอร์ ถามยืนยันก่อน)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): อยู่ข้าง compose.yaml ไม่ได้ mount เข้า container

#### ขั้นที่ 8: เขียน peek_state.py v1

1. **ทำไปเพื่ออะไร:** สคริปต์ Python สั้น ๆ นับแถวในตารางหลักของ state.db (เปิดแบบอ่านอย่างเดียว)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab23\peek_state.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab23\peek_state.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # peek_state.py v1 (บท 23): นับแถวในตารางหลักของ state.db แบบอ่านอย่างเดียว
   # รันจาก CMD: docker compose exec -T hermes python3 - < lab23\peek_state.py
   import sqlite3

   DB = "file:/opt/data/state.db?mode=ro"
   con = sqlite3.connect(DB, uri=True)

   for table in ["sessions", "messages", "session_model_usage", "system_prompts"]:
       count = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
       print(f"{table:20} {count}")

   con.close()
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# ...` | คอมเมนต์ บอกว่าเป็นไฟล์อะไรและรันยังไง | - |
   | 3 | `import sqlite3` | ใช้โมดูล SQLite ที่มากับ Python (ไม่ต้องติดตั้งเพิ่ม) | Hermes ใช้ SQLite ตัวเดียวกันเก็บ state.db |
   | 5 | `DB = "file:/opt/data/state.db?mode=ro"` | path **ฝั่ง container** ของ state.db · `?mode=ro` = read-only | `/opt/data` = `hermes-data` (bind mount) |
   | 6 | `con = sqlite3.connect(DB, uri=True)` | เปิดการเชื่อมต่อ · `uri=True` ให้อ่าน `?mode=ro` | ไม่เขียน ไม่แย่ง lock กับ gateway |
   | 8 | `for table in [...]` | วนตาราง 4 ตัวที่บทนี้สนใจ | สร้างใน `persistence/sqlite/_schema_ddl.py:134`, `:139`, `:210`, `:243` |
   | 9 | `SELECT COUNT(*) FROM {table}` | นับจำนวนแถว | - |
   | 10 | `print(f"{table:20} {count}")` | พิมพ์ชื่อตารางชิดซ้ายกว้าง 20 ตัว แล้วตามด้วยจำนวน | - |
   | 12 | `con.close()` | ปิดการเชื่อมต่อ | - |

4. **อธิบาย:** `code <ไฟล์>` = เปิด VS Code ที่ไฟล์นั้น (ยังไม่มี = เปิดไฟล์ใหม่) · วางโค้ดทั้งไฟล์แล้ว **Ctrl+S** · ทำไมต้องเขียนสคริปต์: Windows ไม่มีโปรแกรม `sqlite3` และ image ของ Hermes ก็ไม่มี (`which sqlite3` ไม่เจอ) แต่มี Python ที่มีโมดูล `sqlite3` อยู่แล้ว · ไฟล์อยู่บน Windows แต่จะรันใน container ด้วยการส่งเนื้อไฟล์ทาง stdin (ขั้นถัดไป) · เปลี่ยนอะไร: มีไฟล์ใหม่ 1 ไฟล์ใน `lab23`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บ `peek_state.py` · หลังวาง ตรวจด้วย `type lab23\peek_state.py` ต้องขึ้น 12 บรรทัด บรรทัดแรก `# peek_state.py v1 (บท 23)`
6. **ถ้า error:** `'code' is not recognized` = ติดตั้ง VS Code แล้วเปิด CMD ใหม่ (บท 03) · ภาษาไทยในคอมเมนต์เพี้ยน = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` (ค่าเริ่มต้น) · undo: `del lab23\peek_state.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab23\peek_state.py (บน D:)
   - ① **CMD (cmd.exe) → VS Code** (เปิด VS Code): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab23\peek_state.py (บน D:)** (คุณวางโค้ดแล้ว Ctrl+S): ไฟล์ UTF-8 บน Windows

#### ขั้นที่ 9: รันสคริปต์: นับแถวก่อนคุย 📋

1. **ทำไปเพื่ออะไร:** บันทึกภาพ "ก่อน" ของ state.db: ทุกตารางยังเป็น 0
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes python3 - < lab23\peek_state.py
   ```
4. **อธิบาย:** `exec -T` = รันใน container ที่วิ่งอยู่ **โดยไม่เปิด TTY** (ต้องใส่เมื่อป้อนข้อมูลจากไฟล์ ไม่งั้น compose จะเตือน `the input device is not a TTY`) · `hermes` = ชื่อ service · `python3 -` = ให้ Python อ่านโปรแกรมจาก stdin (`-`) · `< lab23\peek_state.py` = **CMD** เปิดไฟล์บน Windows แล้วป้อนเป็น stdin (ไฟล์ไม่ได้ถูก copy เข้า container) · รันเป็น root (ไม่ผ่าน shim เพราะไม่ใช่คำสั่ง `hermes`) แต่เปิดแบบ `mode=ro` จึงไม่เขียนอะไร · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 4 บรรทัด ทุกตัวเป็น 0
   ```text
   sessions             0
   messages             0
   session_model_usage  0
   system_prompts       0
   ```
   - 1. 👀 สังเกต `sessions             0`: ยังไม่มีห้องแชตเลย ทุกตารางเป็น 0
   📋 แปะผลนี้
6. **ถ้า error:** `The system cannot find the file specified.` = ไม่ได้อยู่ที่ `hermes-docker` หรือยังไม่ได้ Ctrl+S · `no such table: session_model_usage` = state.db ยังเป็น schema เก่า แปะกลับมา · `unable to open database file` = path ในบรรทัด 5 พิมพ์ผิด · `the input device is not a TTY` = ลืม `-T`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab23\peek_state.py (บน D:) → docker compose (CLI) → Docker Engine (WSL2) → python3 ใน container (อ่านอย่างเดียว) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → lab23\peek_state.py (บน D:)** (CMD เปิดไฟล์ส่งเข้า stdin): เครื่องหมาย < คือ "เอาเนื้อไฟล์นี้ป้อนเข้าไปแทนการพิมพ์" python3 ใน container จึงได้โค้ดทั้งไฟล์ทาง stdin ทั้งที่ไฟล์อยู่บน Windows · *เปรียบเทียบ:* เหมือนอ่านสูตรอาหารให้เชฟฟังทางโทรศัพท์ เชฟไม่ต้องมีสมุดสูตรเล่มนั้นในครัว
   - ② **lab23\peek_state.py (บน D:) → docker compose (CLI)** (docker compose exec -T): `-T` = ไม่เปิด TTY เพราะ stdin เป็นไฟล์ ไม่ใช่คีย์บอร์ด
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่ผ่าน shim เพราะไม่ใช่คำสั่ง `hermes` จึงรันเป็น root
   - ④ **Docker Engine (WSL2) → python3 ใน container (อ่านอย่างเดียว)** (python3 อ่านโค้ดจาก stdin): `-` = อ่านโปรแกรมจาก stdin
   - ⑤ **python3 ใน container (อ่านอย่างเดียว) → hermes-data\state.db ↔ /opt/data/state.db** (เปิด state.db แบบอ่านอย่างเดียว): SQLite ยอมให้หลายโปรแกรมอ่านพร้อมกัน แต่เขียนได้ทีละคน เราเปิดแบบอ่านอย่างเดียวจึงไม่ไปกวน gateway ที่กำลังเขียน · *เปรียบเทียบ:* เหมือนขอถ่ายเอกสารสมุดบัญชีแทนการยืมปากกาไปเขียนต่อ
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ python ไหลกลับมาที่ CMD

#### ขั้นที่ 10: ถาม Hermes เอง: มีกี่ห้องแชต 📋

1. **ทำไปเพื่ออะไร:** เทียบตัวเลขจากสคริปต์กับเครื่องมือในตัวของ Hermes
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes sessions stats
   ```
4. **อธิบาย:** `hermes sessions stats` = สรุปจำนวน session/ข้อความ และขนาดฐานข้อมูล (ผ่าน shim เป็น user hermes) · **session** = ห้องสนทนาหนึ่งห้อง มี id ของตัวเอง เก็บข้อความต่อกันเป็นสาย · `Database size` นับจากไฟล์ state.db · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   Total sessions: 0
   Total messages: 0
   Database size: 0.4 MB
   ```
   - 1. 👀 สังเกต `Total sessions: 0`: ตรงกับที่สคริปต์นับได้
   📋 แปะผลนี้
6. **ถ้า error:** ตัวเลขไม่เป็น 0 = เคยคุยมาก่อน ไม่เป็นไร จดตัวเลขไว้แล้วดูว่าเพิ่มเท่าไรหลังขั้นที่ 11
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (อ่าน state.db): COUNT sessions / messages
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 11: คุยครั้งแรก (one-shot) 📋

1. **ทำไปเพื่ออะไร:** ส่งคำถามเดียวให้ Claude ผ่าน Hermes แล้วจบ **(มีค่าใช้จ่ายจริงครั้งแรก ราวไม่กี่สตางค์ต่อคำถาม ยังไม่ยืนยันตัวเลข)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes chat -q "Say hello and introduce yourself in one short sentence." --oneshot
   ```
4. **อธิบาย:** `hermes chat` = คุยกับ agent (`_parser.py:235`) · `-q "..."` = คำถาม (`:239`) ใส่ในเครื่องหมายคำพูดเพราะมีช่องว่าง · `--oneshot` = ตอบแล้วจบ (`:250`) ถ้าไม่ใส่ บน TTY `-q` จะเปิดห้องคุยต่อให้ (`cli.py:848`) · **ใครคุยกับ Claude จริง:** ไม่ใช่โปรแกรม `hermes chat` ตัวนี้ แต่เป็น **gateway** ที่ s6 เฝ้าอยู่ (บท 21) `hermes chat` เป็นแค่ client ที่ต่อเข้า gateway ผ่าน `gateway.sock` + websocket (`hermes_cli/gateway_chat.py:1` เขียนว่า "through the canonical gateway, never AIAgent") · ใช้คำถามภาษาอังกฤษเพื่อตัดปัญหาการส่งภาษาไทยผ่าน CMD (ถ้าอยากลองไทยทำหลัง `chcp 65001` ได้ ยังไม่ได้ทดสอบ) · เปลี่ยนอะไร: state.db ได้ห้องใหม่ 1 ห้อง 2 ข้อความ, agent.log ได้บรรทัดใหม่, บัญชี Anthropic ถูกคิดเงิน
5. **ผลที่ควรเห็น:** รอ 3-10 วินาที · ต้องเห็นกรอบ `☤ Hermes` + คำตอบของ Claude และบรรทัด `Session: local-…` **จด id นี้ไว้** · คำตอบในตัวอย่างมาจาก **mock server ใน cloud** (ไม่มี key จริง) ของจริงจะเป็นคำตอบของ Claude
   ```text
   Query: Say hello and introduce yourself in one short sentence.
   
   ────────────────────────────────────────
   ☤ Hermes
   (คำตอบของ Claude 1 ประโยค · ใน cloud เป็นข้อความจาก mock server)
   ────────────────────────────────────────
   
   Resume this session with:
     hermes --resume local-8d2f5bc95b13da85ab711fac59596614124c072b1f8698a752ac261a3ae8181c
   
   Session:        local-8d2f5bc95b13da85ab711fac59596614124c072b1f8698a752ac261a3ae8181c
   Duration:       5s
   Messages:       2 (1 user, 0 tool calls)
   ```
   - 1. 👀 สังเกต `Session:        local-8d2f5bc95b13da85ab711fac59596614124c072b1f8698a752ac261a3ae8181c`: id ของห้อง ขึ้นต้นด้วย `local-` ใช้กับ `--resume`
   - 2. 👀 สังเกต `Messages:       2 (1 user, 0 tool calls)`: 1 คำถาม = 2 ข้อความ (ของคุณ + ของ Claude) และไม่ได้ใช้ tool
   📋 แปะผลนี้
6. **ถ้า error:** `401` / `authentication_error` / `invalid x-api-key` = key ผิดหรือถูกลบ ทำบท 22 กล่อง 14-15 ใหม่ (ห้ามแปะ key) · `credit balance is too low` / `billing` = เติมเครดิตที่ Console · `429` / `rate_limit` = เรียกถี่เกิน รอ 1 นาทีแล้วลองใหม่ · `Gateway ... unavailable` / ค้างนาน = gateway ไม่วิ่ง ดู `docker compose ps` แล้วแปะ `docker compose logs --tail 50` · undo: ลบห้องนี้ด้วย `hermes sessions delete <id>` (ยังไม่ได้ทดสอบ) ค่าใช้จ่ายย้อนไม่ได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes chat (ตัว client) → gateway.sock + websocket 127.0.0.1 → gateway (python, user hermes) → agent loop (AIAgent ใน gateway) → Anthropic API (api.anthropic.com) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD มี TTY compose จึงเปิด terminal ให้ (ไม่ต้องใส่ `-it`)
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): container เดิมที่ `start` ไว้
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): เจอ shim ก่อน (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes chat (ตัว client)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes chat (ตัว client) → gateway.sock + websocket 127.0.0.1** (ขอ ticket แล้วต่อ websocket): hermes chat ไม่ได้คิดคำตอบเอง มันเป็นแค่หน้าจอที่ต่อเข้า gateway ตัวที่ s6 เฝ้าอยู่ (บท 21) ก่อนต่อได้ต้องขอบัตรผ่านทาง socket ที่เปิดให้เฉพาะ user เดียวกัน · *เปรียบเทียบ:* เหมือนพนักงานหน้าร้านต้องรับบัตรคิวที่ช่องหลังร้านก่อนส่งออร์เดอร์เข้าครัว
   - ⑥ **gateway.sock + websocket 127.0.0.1 → gateway (python, user hermes)** (สร้างห้อง + ส่งคำถาม): RPC `session.create` (`gateway_chat.py:246`) แล้ว `prompt.submit` (`gateway_chat_view.py:355` → `tui_gateway/methods_prompt.py:856`)
   - ⑦ **gateway (python, user hermes) → agent loop (AIAgent ใน gateway)** (เริ่ม turn ใน gateway): `AIAgent` (`run_agent.py:216`) → `run_conversation()` (`agent/conversation_loop.py:1820`) log `conversation turn` (`agent/turn_context.py:1278`)
   - ⑧ **agent loop (AIAgent ใน gateway) → Anthropic API (api.anthropic.com)** (เรียก model): แปลงข้อความเป็นรูปแบบ Anthropic (`convert_messages_to_anthropic()` `agent/anthropic_message_convert.py:761`) แล้วสร้างคำขอ (`build_anthropic_kwargs()` `agent/anthropic_adapter.py:718`)
   - ⑨ **Anthropic API (api.anthropic.com) → agent loop (AIAgent ใน gateway)** (คำตอบไหลกลับ (stream)): log `API call #1` (`agent/turn_usage.py:280`) แล้ว `Turn ended` (`agent/turn_finalizer.py:384`)
   - ⑩ **agent loop (AIAgent ใน gateway) → hermes-data\state.db ↔ /opt/data/state.db** (บันทึกลง state.db): `create_session()` / `append_message()` (`hermes_state.py:312`, `:420`) source=`oneshot`
   - ⑪ **gateway (python, user hermes) → hermes chat (ตัว client)** (ส่งคำตอบกลับ client): log `response ready` (`gateway/run_turn_persistence.py:164`)

#### ขั้นที่ 12: นับอีกครั้งหลังคุย 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าคำถามเดียว = 1 session + 2 ข้อความ (คำถาม + คำตอบ)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes sessions stats
   ```
4. **อธิบาย:** คำสั่งเดียวกับขั้นที่ 10 · user 1 แถว + assistant 1 แถว = 2 ข้อความ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   Total sessions: 1
   Total messages: 2
   Database size: 0.4 MB
   ```
   - 1. 👀 สังเกต `Total sessions: 1`: คำถามเดียวสร้างห้องใหม่ 1 ห้อง
   - 2. 👀 สังเกต `Total messages: 2`: ข้อความ 2 ก้อนถูกจดลง state.db
   📋 แปะผลนี้
6. **ถ้า error:** ยังเป็น 0 = ขั้นที่ 11 ไม่สำเร็จ ดู error ของขั้นนั้น
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (อ่าน state.db): COUNT sessions / messages
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 13: รายการห้องแชต (ค่าเริ่มต้น)

1. **ทำไปเพื่ออะไร:** เห็นว่า `sessions list` ซ่อนห้องแบบ one-shot
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes sessions list
   ```
4. **อธิบาย:** `sessions list` แสดงเฉพาะห้องที่คน "คุยจริง" · ห้อง source `oneshot` (และ cron, webhook, kanban, tool, push) ถูกซ่อน (`_AUTOMATED_SOURCES` `hermes_cli/sessions_cmd.py:338`, ใช้ใน `_listing_scope()` `:341`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ทั้งที่ stats บอกว่ามี 1 ห้อง
   ```text
   No sessions found.
   ```
   - 1. 👀 สังเกต `No sessions found.`: ไม่ใช่ว่าหาย แต่ห้อง `oneshot` ถูกซ่อนไว้โดยค่าเริ่มต้น
6. **ถ้า error:** เห็นห้องแล้ว = ไม่ได้ใช้ `--oneshot` ในขั้นที่ 11 (ห้องเป็นแบบคุยต่อได้) ไม่เป็นไร
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (query แบบตัด source อัตโนมัติ): exclude_sources = cron, webhook, push, kanban, tool, oneshot
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 14: รายการห้องแชตทั้งหมด 📋

1. **ทำไปเพื่ออะไร:** ให้เห็นห้อง one-shot พร้อมคอลัมน์ `Src`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes sessions list --all
   ```
4. **อธิบาย:** `--all` = แสดงทุก source และห้องที่ยังไม่มีข้อความ · คอลัมน์ `Src` = ห้องนี้มาจากไหน (`oneshot`, `local` = CLI แบบคุยต่อ, `telegram` ฯลฯ) · `ID` ขึ้นต้น `local-` = ห้องที่สร้างจากเครื่องนี้ผ่าน gateway (ไม่ใช่จากแอปแชต) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 1 แถว Src = `oneshot` · ID ตรงกับขั้นที่ 11
   ```text
   Preview                                Workspace          Last Active   Src              ID
   ──────────────────────────────────────────────────────────────────────────────────────────────
   Say hello and introduce yourself in    hermes             just now      oneshot          local-8d2f5bc95b13da85ab711fac59596614124c072b1f8698a752ac261a3ae8181c
   ```
   - 1. 👀 สังเกต `oneshot`: คอลัมน์ `Src` บอกว่าห้องนี้มาจาก `--oneshot`
   📋 แปะผลนี้
6. **ถ้า error:** ตัวหนังสือในตารางเหลื่อม = หน้าต่าง CMD แคบ ขยายหน้าต่างแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (query ทุก source): sessions ORDER BY last active
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 15: รันสคริปต์อีกครั้ง: หลังคุย 📋

1. **ทำไปเพื่ออะไร:** เทียบกับขั้นที่ 9: ตารางไหนเพิ่มเท่าไร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes python3 - < lab23\peek_state.py
   ```
4. **อธิบาย:** `sessions` +1 (ห้อง) · `messages` +2 (คำถาม/คำตอบ) · `session_model_usage` +1 (ยอดใช้ token ต่อ model ของห้องนี้ ใช้คิดเงิน) · `system_prompts` +2 (Hermes เก็บข้อความ system prompt แยกตาราง อ้างด้วย hash แทนการเก็บซ้ำในทุกห้อง `persistence/sqlite/_schema_ddl.py:134`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** cloud: 1 / 2 / 1 / 2
   ```text
   sessions             1
   messages             2
   session_model_usage  1
   system_prompts       2
   ```
   - 1. 👀 สังเกต `messages             2`: ตรงกับ `Messages: 2` ในขั้นที่ 11
   - 2. 👀 สังเกต `system_prompts       2`: system prompt ถูกเก็บแยก ใช้ซ้ำด้วย hash
   📋 แปะผลนี้
6. **ถ้า error:** `database is locked` = gateway กำลังเขียนพอดี รอ 2 วินาทีแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab23\peek_state.py (บน D:) → docker compose (CLI) → Docker Engine (WSL2) → python3 ใน container (อ่านอย่างเดียว) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → lab23\peek_state.py (บน D:)** (CMD เปิดไฟล์ส่งเข้า stdin): เครื่องหมาย < คือ "เอาเนื้อไฟล์นี้ป้อนเข้าไปแทนการพิมพ์" python3 ใน container จึงได้โค้ดทั้งไฟล์ทาง stdin ทั้งที่ไฟล์อยู่บน Windows · *เปรียบเทียบ:* เหมือนอ่านสูตรอาหารให้เชฟฟังทางโทรศัพท์ เชฟไม่ต้องมีสมุดสูตรเล่มนั้นในครัว
   - ② **lab23\peek_state.py (บน D:) → docker compose (CLI)** (docker compose exec -T): `-T` = ไม่เปิด TTY เพราะ stdin เป็นไฟล์ ไม่ใช่คีย์บอร์ด
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่ผ่าน shim เพราะไม่ใช่คำสั่ง `hermes` จึงรันเป็น root
   - ④ **Docker Engine (WSL2) → python3 ใน container (อ่านอย่างเดียว)** (python3 อ่านโค้ดจาก stdin): `-` = อ่านโปรแกรมจาก stdin
   - ⑤ **python3 ใน container (อ่านอย่างเดียว) → hermes-data\state.db ↔ /opt/data/state.db** (เปิด state.db แบบอ่านอย่างเดียว): ตอนนี้ตารางมีแถวแล้ว: ห้อง 1 ห้อง ข้อความ 2 แถว และยอดใช้ token 1 แถว ตัวเลขพวกนี้คือสิ่งที่ Hermes ใช้คิดเงินและเปิดห้องเดิมต่อ · *เปรียบเทียบ:* เหมือนขอถ่ายเอกสารสมุดบัญชีแทนการยืมปากกาไปเขียนต่อ
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ python ไหลกลับมาที่ CMD

#### ขั้นที่ 16: ดูรอยการทำงานใน agent.log 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าใครคุยกับ Claude จริง: บรรทัด log มาจาก agent loop และ `gateway.run`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /c:"conversation turn" /c:"API call #" /c:"Turn ended" /c:"response ready" D:\hermes-learn\hermes-data\logs\agent.log
   ```
4. **อธิบาย:** `findstr` = ค้นข้อความในไฟล์ (บท 21) · `/c:"..."` = หาข้อความนี้ทั้งก้อน (มีช่องว่างได้) ใส่หลายตัว = บรรทัดที่ตรงตัวใดตัวหนึ่ง · 4 บรรทัดต่อหนึ่งคำถาม: `conversation turn` (เริ่ม turn, `history=0` = ยังไม่มีประวัติ) → `API call #1` (เรียก model 1 ครั้ง, `in`/`out` = token) → `Turn ended` → `response ready` ของ **`gateway.run`** · `[local-…]` หลังระดับ log = session id (`hermes_logging.py` ใส่ให้ทุกบรรทัดของ turn) · บท 24 เจาะ log เต็ม ๆ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 4 บรรทัด · ตัวเลข `in=` ของจริงจะหลักพัน-หมื่น (system prompt + tools 18 ตัว) ใน cloud เป็นเลขสมมติของ mock
   ```text
   2026-12-10 04:04:15,717 INFO [local-8d2f5bc9…] agent.turn_context: conversation turn: session=local-8d2f5bc9… model=claude-sonnet-5-5 provider=anthropic platform=cli history=0 msg='Say hello and introduce yourself in one short sentence.'
   2026-12-10 04:04:16,128 INFO [local-8d2f5bc9…] agent.conversation_loop: API call #1: model=claude-sonnet-5-5 provider=anthropic in=1500 out=42 total=1542 latency=0.3s id=msg_d…
   2026-12-10 04:04:16,156 INFO [local-8d2f5bc9…] agent.conversation_loop: Turn ended: reason=text_response(finish_reason=stop) model=claude-sonnet-5-5 api_calls=1/500 budget=1/500 tool_turns=0 ...
   2026-12-10 04:04:16,194 INFO gateway.run: response ready: platform=local chat=local-8d2f5bc9… session=agent:main:local:dm:local-8d2f5bc9… time=2.1s api_calls=1 response=... chars
   ```
   - 1. 👀 สังเกต `history=0`: turn แรก ยังไม่มีประวัติให้ส่ง
   - 2. 👀 สังเกต `in=1500 out=42`: token ขาเข้า/ขาออก ของจริงจะเป็นหลักพัน-หมื่น (ตัวเลขนี้ของ mock)
   - 3. 👀 สังเกต `gateway.run: response ready`: บรรทัดนี้มาจาก gateway ยืนยันว่า gateway เป็นคนคุยกับ Claude
   📋 แปะผลนี้
6. **ถ้า error:** ไม่เจออะไร = ขั้นที่ 11 ไม่สำเร็จ หรือพิมพ์ path ผิด · เจอแต่ `API call` ซ้ำหลายบรรทัด = Hermes retry หลัง error ดู `type D:\hermes-learn\hermes-data\logs\errors.log`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\logs\agent.log
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (ค้นใน log บน D:): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\logs\agent.log** (อ่าน agent.log): 4 บรรทัดนี้คือรอยเท้าของหนึ่งคำถาม: รับงาน → ถาม model → จบ turn → ส่งคำตอบกลับ ทั้งหมดเกิดใน gateway ไม่ใช่ในหน้าต่างที่คุณพิมพ์ · *เปรียบเทียบ:* เหมือนใบสั่งงานในครัวที่มีตราประทับทีละขั้น: รับออร์เดอร์ ทำอาหาร เสร็จ ส่งออก

#### ขั้นที่ 17: คุยต่อในห้องเดิม (resume) 📋

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่าความจำของบทสนทนาอยู่ใน state.db: Hermes ส่งประวัติทั้งห้องไปให้ Claude ใหม่ทุกครั้ง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes chat --resume latest -q "What did I ask you a moment ago?" --oneshot
   ```
4. **อธิบาย:** `--resume latest` = เปิดห้องล่าสุดต่อ (`_resume_latest()` `hermes_cli/gateway_chat.py:164`) ใส่ id เต็มแทน `latest` ก็ได้ · gateway โหลดข้อความเดิม 2 แถวจาก state.db แล้วส่งไปกับคำถามใหม่ (`history=2` ใน log) · **model ไม่ได้จำอะไรเอง** ทุกครั้งที่ถาม Hermes ส่งประวัติทั้งห้องไปใหม่ token ขาเข้าจึงเพิ่มขึ้นตามความยาวห้อง · เปลี่ยนอะไร: ห้องเดิม +2 ข้อความ, คิดเงินอีกครั้ง
5. **ผลที่ควรเห็น:** บรรทัด `↻ Resumed session … (1 user message, 2 total messages)` และ Claude ตอบได้ว่าคุณถามอะไร · คำตอบในตัวอย่างมาจาก **mock server ใน cloud** (ไม่มี key จริง) ของจริงจะเป็นคำตอบของ Claude
   ```text
   Query: What did I ask you a moment ago?
   ↻ Resumed session
   local-8d2f5bc95b13da85ab711fac59596614124c072b1f8698a752ac261a3ae8181c (1 user
   message, 2 total messages)
   
   ────────────────────────────────────────
   ☤ Hermes
   (Claude ตอบว่าคุณขอให้ทักทายและแนะนำตัว · ใน cloud เป็นข้อความจาก mock)
   ────────────────────────────────────────
   
   Session:        local-8d2f5bc95b13da85ab711fac59596614124c072b1f8698a752ac261a3ae8181c
   Duration:       2s
   Messages:       4 (2 user, 0 tool calls)
   ```
   - 1. 👀 สังเกต `↻ Resumed session`: กลับเข้าห้องเดิม ไม่ได้เปิดห้องใหม่
   - 2. 👀 สังเกต `Messages:       4 (2 user, 0 tool calls)`: ห้องเดิมโตจาก 2 เป็น 4 ข้อความ
   📋 แปะผลนี้
6. **ถ้า error:** `No session to resume` = ยังไม่มีห้อง (ขั้นที่ 11 ไม่สำเร็จ) · ได้ห้องผิด = ใส่ id จากขั้นที่ 11 แทน `latest`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes chat (ตัว client) → gateway.sock + websocket 127.0.0.1 → gateway (python, user hermes) → agent loop (AIAgent ใน gateway) → Anthropic API (api.anthropic.com) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD มี TTY compose จึงเปิด terminal ให้ (ไม่ต้องใส่ `-it`)
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container): container เดิมที่ `start` ไว้
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): เจอ shim ก่อน (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes chat (ตัว client)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes chat (ตัว client) → gateway.sock + websocket 127.0.0.1** (ขอ ticket แล้วต่อ websocket): hermes chat ไม่ได้คิดคำตอบเอง มันเป็นแค่หน้าจอที่ต่อเข้า gateway ตัวที่ s6 เฝ้าอยู่ (บท 21) ก่อนต่อได้ต้องขอบัตรผ่านทาง socket ที่เปิดให้เฉพาะ user เดียวกัน · *เปรียบเทียบ:* เหมือนพนักงานหน้าร้านต้องรับบัตรคิวที่ช่องหลังร้านก่อนส่งออร์เดอร์เข้าครัว
   - ⑥ **gateway.sock + websocket 127.0.0.1 → gateway (python, user hermes)** (หาห้องล่าสุด + ส่งคำถาม): `session.resume` แล้ว `prompt.submit` gateway โหลดข้อความเดิมจาก state.db
   - ⑦ **gateway (python, user hermes) → agent loop (AIAgent ใน gateway)** (เริ่ม turn ใน gateway): `AIAgent` (`run_agent.py:216`) → `run_conversation()` (`agent/conversation_loop.py:1820`) log `conversation turn` (`agent/turn_context.py:1278`)
   - ⑧ **agent loop (AIAgent ใน gateway) → Anthropic API (api.anthropic.com)** (เรียก model): แปลงข้อความเป็นรูปแบบ Anthropic (`convert_messages_to_anthropic()` `agent/anthropic_message_convert.py:761`) แล้วสร้างคำขอ (`build_anthropic_kwargs()` `agent/anthropic_adapter.py:718`)
   - ⑨ **Anthropic API (api.anthropic.com) → agent loop (AIAgent ใน gateway)** (คำตอบไหลกลับ (stream)): log `API call #1` (`agent/turn_usage.py:280`) แล้ว `Turn ended` (`agent/turn_finalizer.py:384`)
   - ⑩ **agent loop (AIAgent ใน gateway) → hermes-data\state.db ↔ /opt/data/state.db** (บันทึกลง state.db): `create_session()` / `append_message()` (`hermes_state.py:312`, `:420`) source=`oneshot`
   - ⑪ **gateway (python, user hermes) → hermes chat (ตัว client)** (ส่งคำตอบกลับ client): log `response ready` (`gateway/run_turn_persistence.py:164`)

#### ขั้นที่ 18: แก้ peek_state.py เป็น v2

1. **ทำไปเพื่ออะไร:** ให้สคริปต์พิมพ์ห้องล่าสุดและข้อความทุกแถวในห้อง (ไม่ใช่แค่นับ)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab23\peek_state.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab23\peek_state.py` (v2) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # peek_state.py v2 (บท 23): นับแถว + ดูห้องแชตล่าสุดและข้อความในห้อง แบบอ่านอย่างเดียว
   # รันจาก CMD: docker compose exec -T hermes python3 - < lab23\peek_state.py
   import sqlite3

   DB = "file:/opt/data/state.db?mode=ro"
   con = sqlite3.connect(DB, uri=True)

   for table in ["sessions", "messages", "session_model_usage", "system_prompts"]:
       count = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
       print(f"{table:20} {count}")

   row = con.execute(
       "SELECT id, source, model, billing_provider, message_count,"
       " input_tokens, output_tokens, api_call_count, end_reason, title"
       " FROM sessions ORDER BY started_at DESC LIMIT 1").fetchone()
   if row is None:
       print("(no session yet)")
   else:
       names = ["id", "source", "model", "provider", "message_count",
                "input_tokens", "output_tokens", "api_call_count", "end_reason", "title"]
       print("--- latest session ---")
       for name, value in zip(names, row):
           print(f"{name:15} {value}")
       print("--- messages ---")
       for msg_id, role, text in con.execute(
               "SELECT id, role, substr(content, 1, 60) FROM messages"
               " WHERE session_id = ? ORDER BY id", (row[0],)):
           print(f"#{msg_id} {role:9} {text}")

   con.close()
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 12-15 | `row = con.execute("SELECT ... LIMIT 1").fetchone()` | เอาห้องล่าสุด 1 แถว (`fetchone()` = แถวแรก หรือ `None`) | ตาราง `sessions` |
   | 16-17 | `if row is None: ...` | ยังไม่มีห้องก็บอกแล้วจบ | - |
   | 19-23 | `names = [...] / zip(names, row)` | จับคู่ชื่อคอลัมน์กับค่า แล้วพิมพ์ทีละบรรทัด | `source`, `end_reason`, token ฯลฯ |
   | 25-28 | `SELECT id, role, substr(content, 1, 60) ... WHERE session_id = ?` | ข้อความในห้องนั้นเรียงตาม id | ตาราง `messages` (`_schema_ddl.py:210`) |

   **ส่วนที่เปลี่ยน:**
   ```diff
   - # peek_state.py v1 (บท 23): นับแถวในตารางหลักของ state.db แบบอ่านอย่างเดียว
   + # peek_state.py v2 (บท 23): นับแถว + ดูห้องแชตล่าสุดและข้อความในห้อง แบบอ่านอย่างเดียว
     # รันจาก CMD: docker compose exec -T hermes python3 - < lab23\peek_state.py
     …
     
   + row = con.execute(
   +     "SELECT id, source, model, billing_provider, message_count,"
   +     " input_tokens, output_tokens, api_call_count, end_reason, title"
   +     " FROM sessions ORDER BY started_at DESC LIMIT 1").fetchone()
   + if row is None:
   +     print("(no session yet)")
   + else:
   +     names = ["id", "source", "model", "provider", "message_count",
   +              "input_tokens", "output_tokens", "api_call_count", "end_reason", "title"]
   +     print("--- latest session ---")
   +     for name, value in zip(names, row):
   +         print(f"{name:15} {value}")
   +     print("--- messages ---")
   +     for msg_id, role, text in con.execute(
   +             "SELECT id, role, substr(content, 1, 60) FROM messages"
   +             " WHERE session_id = ? ORDER BY id", (row[0],)):
   +         print(f"#{msg_id} {role:9} {text}")
   + 
     con.close()
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** v1 นับแถวอย่างเดียว · v2 เพิ่ม 2 ส่วน: (1) `SELECT ... FROM sessions ORDER BY started_at DESC LIMIT 1` = เอาห้องที่เริ่มล่าสุด 1 ห้อง แล้วพิมพ์ 10 คอลัมน์ที่อ่านง่าย (ตารางจริงมี 66 คอลัมน์ `persistence/sqlite/_schema_ddl.py:139` + คอลัมน์ที่ migration เพิ่ม) (2) `SELECT id, role, substr(content, 1, 60) FROM messages WHERE session_id = ?` = ข้อความทุกแถวของห้องนั้น ตัดเหลือ 60 ตัวอักษร · `?` = ช่องใส่ค่าที่ sqlite แทนให้อย่างปลอดภัย (ไม่เอา id ไปต่อ string เอง) · บรรทัดเดิมของ v1 ไม่เปลี่ยน

4. **อธิบาย:** เปิดไฟล์เดิม **ลบทั้งหมด** แล้ววางตัวเต็มด้านบน (ง่ายกว่าแก้ทีละบรรทัด) แล้ว Ctrl+S · เปลี่ยนอะไร: ไฟล์ `lab23\peek_state.py` เป็น v2
5. **ผลที่ควรเห็น:** ตรวจว่าวางถูก: `findstr /n "latest session" lab23\peek_state.py` ต้องได้ `21:    print("--- latest session ---")`
6. **ถ้า error:** `IndentationError` ตอนรัน = ย่อหน้าเพี้ยนตอนวาง ใช้ช่องว่าง 4 ตัว (VS Code: มุมขวาล่าง `Spaces: 4`) · undo: วาง v1 จากขั้นที่ 8 กลับ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab23\peek_state.py (บน D:)
   - ① **CMD (cmd.exe) → VS Code** (เปิดไฟล์เดิม): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab23\peek_state.py (บน D:)** (วางทับทั้งไฟล์ + Ctrl+S): v1 → v2 เพิ่ม query ห้องล่าสุดและข้อความ

#### ขั้นที่ 19: รัน v2: ดูข้างในห้อง 📋

1. **ทำไปเพื่ออะไร:** เห็นแถวจริงของห้องและข้อความ 4 แถวที่ Hermes จะส่งไปให้ Claude ครั้งถัดไป
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes python3 - < lab23\peek_state.py
   ```
4. **อธิบาย:** `source = oneshot` (ขั้นที่ 13 จึงซ่อน) · `message_count`, `api_call_count` นับรวมทั้งห้อง · `input_tokens` = token ขาเข้ารวมทุกครั้ง (ของจริงครั้งที่สองจะมากกว่าครั้งแรก เพราะส่งประวัติไปด้วย) · `end_reason = cli_close` = client ปิดเอง · `title` = None เพราะห้อง one-shot ไม่ตั้งชื่อ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** cloud ใช้ mock จึงมี token เท่ากันทุกครั้ง (1500 / 42) และข้อความ assistant เป็นข้อความของ mock
   ```text
   sessions             1
   messages             4
   session_model_usage  1
   system_prompts       2
   --- latest session ---
   id              local-8d2f5bc95b13da85ab711fac59596614124c072b1f8698a752ac261a3ae8181c
   source          oneshot
   model           claude-sonnet-5-5
   provider        anthropic
   message_count   4
   input_tokens    3000
   output_tokens   84
   api_call_count  2
   end_reason      cli_close
   title           None
   --- messages ---
   #1 user      Say hello and introduce yourself in one short sentence.
   #2 assistant (คำตอบแรก 60 ตัวอักษรแรก)
   #3 user      What did I ask you a moment ago?
   #4 assistant (คำตอบที่สอง 60 ตัวอักษรแรก)
   ```
   - 1. 👀 สังเกต `source          oneshot`: ห้องนี้มาจาก `--oneshot`
   - 2. 👀 สังเกต `api_call_count  2`: เรียก model 2 ครั้ง (ครั้งละคำถาม)
   - 3. 👀 สังเกต `title           None`: ห้อง one-shot ไม่มีชื่อ
   - 4. 👀 สังเกต `#3 user      What did I ask you a moment ago?`: คำถามที่สองต่อท้ายในห้องเดิม
   📋 แปะผลนี้
6. **ถ้า error:** `IndentationError` = แก้ย่อหน้าตามขั้นที่ 18 · `(no session yet)` = ไม่มีห้อง ดูขั้นที่ 11
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab23\peek_state.py (บน D:) → docker compose (CLI) → Docker Engine (WSL2) → python3 ใน container (อ่านอย่างเดียว) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → lab23\peek_state.py (บน D:)** (CMD เปิดไฟล์ส่งเข้า stdin): เครื่องหมาย < คือ "เอาเนื้อไฟล์นี้ป้อนเข้าไปแทนการพิมพ์" python3 ใน container จึงได้โค้ดทั้งไฟล์ทาง stdin ทั้งที่ไฟล์อยู่บน Windows · *เปรียบเทียบ:* เหมือนอ่านสูตรอาหารให้เชฟฟังทางโทรศัพท์ เชฟไม่ต้องมีสมุดสูตรเล่มนั้นในครัว
   - ② **lab23\peek_state.py (บน D:) → docker compose (CLI)** (docker compose exec -T): `-T` = ไม่เปิด TTY เพราะ stdin เป็นไฟล์ ไม่ใช่คีย์บอร์ด
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่ผ่าน shim เพราะไม่ใช่คำสั่ง `hermes` จึงรันเป็น root
   - ④ **Docker Engine (WSL2) → python3 ใน container (อ่านอย่างเดียว)** (python3 อ่านโค้ดจาก stdin): `-` = อ่านโปรแกรมจาก stdin
   - ⑤ **python3 ใน container (อ่านอย่างเดียว) → hermes-data\state.db ↔ /opt/data/state.db** (เปิด state.db แบบอ่านอย่างเดียว): v2 อ่านสองตาราง: แถวของห้องใน sessions แล้วใช้ id ของห้องไปหาข้อความใน messages นี่คือ 'ความจำ' ทั้งหมดของบทสนทนา · *เปรียบเทียบ:* เหมือนขอถ่ายเอกสารสมุดบัญชีแทนการยืมปากกาไปเขียนต่อ
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ python ไหลกลับมาที่ CMD

#### ขั้นที่ 20: ส่งออกห้องเป็นไฟล์ JSONL 📋

1. **ทำไปเพื่ออะไร:** ได้สำเนาที่เปิดอ่านบน Windows ได้ เห็นทุก field ของห้องและข้อความ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes sessions export /opt/data/exports/ --source oneshot
   ```
4. **อธิบาย:** `sessions export` = ส่งออกห้อง (`_cmd_export()` `hermes_cli/sessions_cmd.py:415`) · `/opt/data/exports/` = path **ฝั่ง container** ลงท้ายด้วย `/` = เป็นโฟลเดอร์ ให้ Hermes สร้างและตั้งชื่อไฟล์เอง (ไม่ลงท้าย `/` และโฟลเดอร์ยังไม่มี = `FileNotFoundError` เจอจริงใน cloud) · `--source oneshot` = เฉพาะห้อง one-shot (มีห้องเดียว) · รูปแบบเริ่มต้น **JSONL** = หนึ่งบรรทัดต่อหนึ่งห้อง แต่ละบรรทัดเป็น JSON ทั้งก้อน · เปลี่ยนอะไร: มีโฟลเดอร์ `hermes-data\exports` และไฟล์ราว 50 KB (ส่วนใหญ่คือ system prompt + tool schema ที่ export ใส่มาด้วย)
5. **ผลที่ควรเห็น:** 
   ```text
   Exported 1 sessions to /opt/data/exports/hermes_session_local-8d2f5bc95b13da85ab711fac59596614124c072b1f8698a752ac261a3ae8181c.jsonl
   ```
   - 1. 👀 สังเกต `hermes_session_`: ชื่อไฟล์มี id ของห้อง (ถ้ามีหลายห้องจะเป็น `hermes_sessions.jsonl`)
   📋 แปะผลนี้
6. **ถ้า error:** `FileNotFoundError: ... /opt/data/exports/...` = ลืม `/` ท้าย path · `Exported 0 sessions` = ไม่มีห้อง oneshot ลองไม่ใส่ `--source` · ได้ไฟล์ชื่อ `hermes_sessions.jsonl` แทน = มีห้อง oneshot มากกว่า 1 ห้อง (เช่นเคยลองมาก่อน) Hermes รวมทุกห้องไว้ไฟล์เดียว (`sessions_cmd.py:545`) ใช้ไฟล์นั้นต่อได้ · undo: `rmdir /s D:\hermes-learn\hermes-data\exports`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\exports\*.jsonl
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\exports\*.jsonl** (เขียนไฟล์ JSONL): หนึ่งบรรทัดต่อห้อง: คอลัมน์ของ sessions + messages[] + timings
   - ⑥ **hermes-data\exports\*.jsonl → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 21: ดูไฟล์ที่ได้จากฝั่ง Windows

1. **ทำไปเพื่ออะไร:** ยืนยันว่าไฟล์ที่ container เขียนโผล่บน D: ทันที (bind mount)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   dir D:\hermes-learn\hermes-data\exports
   ```
4. **อธิบาย:** ไฟล์ชื่อ `hermes_session_<id>.jsonl` · ขนาดราว 50 KB แม้มีแค่ 4 ข้อความ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
    Directory of D:\hermes-learn\hermes-data\exports
   
   xx/xx/2026  xx:xx            50,352 hermes_session_local-8d2f5bc95b13da85ab711fac59596614124c072b1f8698a752ac261a3ae8181c.jsonl
                  1 File(s)         50,352 bytes
   ```
6. **ถ้า error:** `File Not Found` = ขั้นที่ 20 ไม่สำเร็จ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\exports\*.jsonl
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (รายการไฟล์): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\exports\*.jsonl** (ไฟล์เดียวกับใน /opt/data/exports): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 22: เปิดไฟล์ export ใน VS Code 📋

1. **ทำไปเพื่ออะไร:** อ่านรูปแบบข้อมูลของห้องแชตแบบเต็ม (ทุก field)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\exports
   ```
4. **อธิบาย:** เปิดโฟลเดอร์ใน VS Code แล้วคลิกไฟล์ `.jsonl` ทางซ้าย · บรรทัดเดียวยาวมาก: กด **Alt+Z** ให้ตัดบรรทัด หรือ **Ctrl+Shift+P** → `Format Document` ไม่ได้ (JSONL ไม่ใช่ JSON ก้อนเดียว) · ให้หา (Ctrl+F) คำว่า `"messages"` จะเห็นรายการข้อความ 4 ก้อน แต่ละก้อนมี `role`, `content`, `timestamp`, `finish_reason`, `message_uid` · `"system_prompt"` ขึ้นต้นด้วย `You are Hermes Agent, built by Nous Research.` · `"tool_names"` = schema ของ tool ทุกตัวที่ส่งให้ model · **อย่าแก้ไฟล์นี้** (เป็นสำเนา แก้ไปไม่มีผลกับ state.db) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** แปะ 3 บรรทัด: ค่า `"source"`, `"end_reason"`, `"message_count"` ที่เห็นในไฟล์
   ```text
   "source": "oneshot"
   "end_reason": "cli_close"
   "message_count": 4
   ```
   📋 แปะผลนี้
6. **ถ้า error:** VS Code ถาม `Do you trust the authors` = เลือก Trust (โฟลเดอร์ของคุณเอง) หรือ Restricted ก็อ่านได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-data\exports\*.jsonl
   - ① **CMD (cmd.exe) → VS Code** (เปิดโฟลเดอร์): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-data\exports\*.jsonl** (อ่านไฟล์ JSONL): export คือการพิมพ์ข้อมูลในฐานข้อมูลออกมาเป็นข้อความที่คนอ่านได้ ใช้ดู สำรอง หรือย้ายไปเครื่องอื่น ไฟล์นี้ไม่ได้ผูกกับ state.db แก้แล้ว Hermes ไม่รู้ · *เปรียบเทียบ:* เหมือนถ่ายเอกสารหน้าสมุดบัญชีออกมาอ่าน ขีดเขียนบนสำเนาไม่ทำให้สมุดจริงเปลี่ยน

#### ขั้นที่ 23: เข้า shell ใน container

1. **ทำไปเพื่ออะไร:** ดูไฟล์ชุดเดียวกันจากฝั่ง Linux ใน container
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes sh
   ```
4. **อธิบาย:** `sh` = shell ของ Linux ใน container (รันเป็น root ไม่ผ่าน shim) · prompt เปลี่ยนเป็น `#` = ตอนนี้พิมพ์คำสั่ง Linux ไม่ใช่ CMD · **ออกด้วย `exit`** (ขั้นที่ 25) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** prompt ใหม่
   ```text
   #
   ```
6. **ถ้า error:** `service "hermes" is not running` = start ก่อน (ขั้นที่ 3)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → sh ใน container (root)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอ shell): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec แบบ TTY): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → sh ใน container (root)** (shell พร้อม): root, cwd = /opt/hermes

#### ขั้นที่ 24: ดู state.db และ exports จากใน container 📋

1. **ทำไปเพื่ออะไร:** เทียบกับ `dir` ฝั่ง Windows: ไฟล์เดียวกัน แต่เห็นเจ้าของและสิทธิ์แบบ Linux
2. **เปิดที่ไหน:** [Container] อยู่ที่: `ใน container (หลัง docker compose exec hermes sh)` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```sh
   ls -la /opt/data/state.db* /opt/data/exports
   ```
4. **อธิบาย:** `ls -la` = รายการไฟล์แบบละเอียด รวมไฟล์ซ่อน · `/opt/data/state.db*` = path ฝั่ง container ของ `D:\hermes-learn\hermes-data\state.db` · เจ้าของ `hermes hermes` สิทธิ์ `-rw-------` (600: อ่านเขียนได้เฉพาะ hermes เพราะมีบทสนทนาของคุณ) · บน 9p ของ Windows สิทธิ์เก็บได้เพราะ `metadata` (บท 21) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บน Windows ไม่ควรมี `state.db-wal` / `state.db-shm` (cloud ext4 มี)
   ```text
   -rw------- 1 hermes hermes 495616 Dec 10 04:04 /opt/data/state.db
   -rw-r--r-- 1 hermes hermes      0 Dec 10 04:02 /opt/data/state.db.fts_rebuild.lock
   -rw-r--r-- 1 hermes hermes      0 Dec 10 04:02 /opt/data/state.db.quarantine.lock
   
   /opt/data/exports:
   -rw-rw-rw- 1 hermes hermes 50352 Dec 10 04:04 hermes_session_local-8d2f5bc9….jsonl
   ```
   - 1. 👀 สังเกต `-rw-------`: อ่านเขียนได้เฉพาะ user hermes เพราะมีบทสนทนาของคุณ
   📋 แปะผลนี้
6. **ถ้า error:** `ls: cannot access` = ยังไม่ได้ export (ขั้นที่ 20)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** sh ใน container (root) → hermes-data ↔ /opt/data (bind)
   - ① **sh ใน container (root) → hermes-data ↔ /opt/data (bind)** (อ่าน /opt/data): bind mount = D:\hermes-learn\hermes-data

#### ขั้นที่ 25: ออกจาก container

1. **ทำไปเพื่ออะไร:** กลับมาที่ CMD
2. **เปิดที่ไหน:** [Container] อยู่ที่: `ใน container (หลัง docker compose exec hermes sh)` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```sh
   exit
   ```
4. **อธิบาย:** `exit` = ปิด shell ใน container · container ยังวิ่งต่อ (exec ไม่ใช่ตัวหลัก) · prompt กลับเป็น `D:\hermes-learn\hermes-docker>` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** ยังเห็น `#` = พิมพ์ `exit` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** sh ใน container (root) → CMD (cmd.exe)
   - ① **sh ใน container (root) → CMD (cmd.exe)** (จบ shell): process sh จบ container ไม่หยุด

#### ขั้นที่ 26: คุยแบบโต้ตอบ (interactive) 📋

1. **ทำไปเพื่ออะไร:** ลองหน้าจอคุยเต็มของ Hermes แล้วดูว่าห้องแบบนี้ต่างจาก one-shot ยังไง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes chat
   ```
4. **อธิบาย:** ไม่มี `-q` = เปิดห้องใหม่แบบคุยต่อเนื่อง · **ครั้งแรกจะถาม `Help improve Hermes?`** (ส่งสถิติการใช้งานให้ Nous ไหม `hermes_cli/observability/shared_metrics_consent.py:133`) ตัวเลือก `No thanks` ถูกเลือกไว้แล้ว กด **Enter** ได้เลย (เปลี่ยนทีหลังด้วย `hermes setup telemetry`) · จากนั้นเห็นกรอบ banner (tools/skills ที่มี) และ prompt `❯` · พิมพ์ `Tell me one fun fact about the Greek god Hermes.` แล้ว Enter รอคำตอบ · พิมพ์ `/exit` แล้ว Enter เพื่อออก (`Ctrl+C` สองครั้งก็ออกได้) · ระหว่างคุย คำสั่งที่ขึ้นต้นด้วย `/` คือคำสั่งของ Hermes (`/help` ดูทั้งหมด) · เปลี่ยนอะไร: ห้องใหม่ 1 ห้อง, `config.yaml` จดคำตอบเรื่อง telemetry, คิดเงิน 1 ครั้ง (+ อาจมีอีก 1 ครั้งสำหรับตั้งชื่อห้อง ยังไม่ยืนยัน)
5. **ผลที่ควรเห็น:** บรรทัดท้ายหลัง `/exit` มี `Title:` (ห้องแบบโต้ตอบมีชื่อ) · cloud ได้ชื่อ = ข้อความแรก เพราะ mock ตั้งชื่อให้ไม่ได้ (errors.log มี `Title generation failed`) ของจริงอาจเป็นชื่อสั้นที่ Claude ตั้ง (ยังไม่ยืนยัน) · แปะเฉพาะช่วง `Resume this session with:` ถึง `Messages:`
   ```text
   Help improve Hermes?
   Shared metrics are bounded counters: activity, outcomes, error classes ...
     ↑↓ navigate  ENTER/SPACE select  ESC cancel
      (○) Share with Nous
    → (●) No thanks
   ✓ Shared metrics off. Change it any time with `hermes setup telemetry`.
   
   ╭──── Hermes Agent v0.23.6 (2026.9.24) · upstream a6d60eda ────╮
   │  claude-sonnet-5-5 · Nous Research    19 tools · 40 skills  │
   ╰──────────────────────────────────────────────────────────────╯
   Welcome to Hermes Agent! Type your message or /help for commands.
   ❯ Tell me one fun fact about the Greek god Hermes.
   ☤ Hermes
   (คำตอบของ Claude)
   ❯ /exit
   Shutting down… (finalizing session)
   Resume this session with:
     hermes --resume local-03a987f73b2e6ace67c799e62b27c31325e303d49f5d951f937093876e2c0c08
     hermes -c "Tell me one fun fact about the Greek god Hermes."
   Session:        local-03a987f73b2e6ace67c799e62b27c31325e303d49f5d951f937093876e2c0c08
   Title:          Tell me one fun fact about the Greek god Hermes.
   Duration:       13s
   Messages:       2 (1 user, 0 tool calls)
   ```
   - 1. ✋ ต้องทำ `→ (●) No thanks`: กด **Enter** เพื่อเลือก No thanks (ค่าเริ่มต้น ไม่ส่งสถิติ)
   - 2. 👀 สังเกต `19 tools · 40 skills`: จำนวน tool และ skill ที่ agent ใช้ได้
   - 3. ✋ ต้องทำ `❯ Tell me one fun fact about the Greek god Hermes.`: พิมพ์คำถามนี้หลัง `❯` แล้วกด Enter
   - 4. ✋ ต้องทำ `❯ /exit`: พิมพ์ `/exit` แล้วกด Enter เพื่อปิดห้อง
   - 5. 👀 สังเกต `Title:          Tell me one fun fact about the Greek god Hermes.`: ห้องแบบโต้ตอบมีชื่อ (ห้อง one-shot ไม่มี)
   📋 แปะผลนี้
6. **ถ้า error:** พิมพ์แล้วไม่มีอะไรขึ้น = ยังอยู่ที่คำถาม telemetry กด Enter ก่อน · ตัวอักษร/กรอบเพี้ยน = ทำขั้นที่ 2 (`chcp 65001`) หรือใช้ Windows Terminal · ค้างตอนออก = รอ `Shutting down… (finalizing session)` จบ (ไม่กี่วินาที)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes chat (ตัว client) → คำถาม Help improve Hermes? → gateway.sock + websocket 127.0.0.1 → gateway (python, user hermes) → agent loop (AIAgent ใน gateway) → Anthropic API (api.anthropic.com) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec แบบ TTY): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (root → shim): Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes chat (ตัว client)** (สลับเป็น hermes): hermes shim (/opt/hermes/bin/hermes) → hermes chat (ตัว client)
   - ⑤ **hermes chat (ตัว client) → คำถาม Help improve Hermes?** (ถามเรื่อง telemetry ครั้งแรก): Hermes ขออนุญาตก่อนส่งสถิติการใช้งาน (ไม่รวมข้อความแชต) ไปให้ทีมพัฒนา ค่าเริ่มต้นคือไม่ส่ง · *เปรียบเทียบ:* เหมือนแบบสอบถามความพึงพอใจตอนเข้าร้าน จะตอบหรือข้ามก็ได้
   - ⑥ **hermes chat (ตัว client) → gateway.sock + websocket 127.0.0.1** (ต่อ gateway): เหมือนขั้นที่ 11
   - ⑦ **gateway.sock + websocket 127.0.0.1 → gateway (python, user hermes)** (session.create (source local)): ห้องแบบโต้ตอบ source = `local`
   - ⑧ **gateway (python, user hermes) → agent loop (AIAgent ใน gateway)** (prompt.submit ทุกครั้งที่กด Enter): หนึ่งข้อความ = หนึ่ง turn
   - ⑨ **agent loop (AIAgent ใน gateway) → Anthropic API (api.anthropic.com)** (เรียก model): agent loop (AIAgent ใน gateway) → Anthropic API (api.anthropic.com)
   - ⑩ **agent loop (AIAgent ใน gateway) → hermes-data\state.db ↔ /opt/data/state.db** (บันทึก + ตั้งชื่อห้อง): `title` ของห้องแบบโต้ตอบ
   - ⑪ **gateway (python, user hermes) → hermes chat (ตัว client)** (/exit → ปิดห้อง): end_reason = cli_close

#### ขั้นที่ 27: รายการห้องแชต (ค่าเริ่มต้น) อีกครั้ง 📋

1. **ทำไปเพื่ออะไร:** ห้องแบบโต้ตอบโผล่ใน list โดยไม่ต้องใส่ `--all`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes sessions list
   ```
4. **อธิบาย:** source `local` ไม่อยู่ในรายการที่ถูกซ่อน · คอลัมน์ `Title` แทน `Preview` เพราะห้องมีชื่อ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 1 แถว (ห้องจากขั้นที่ 26) ห้อง one-shot ยังถูกซ่อน
   ```text
   Title                        Workspace          Last Active   ID
   ──────────────────────────────────────────────────────────────────────────────
   Tell me one fun fact about   hermes             just now      local-03a987f73b2e6ace67c799e62b27c31325e303d49f5d951f937093876e2c0c08
   ```
   - 1. 👀 สังเกต `Tell me one fun fact about`: ห้องแบบโต้ตอบขึ้นใน `sessions list` โดยไม่ต้องใส่ `--all`
   📋 แปะผลนี้
6. **ถ้า error:** ยัง `No sessions found.` = ขั้นที่ 26 ยังไม่ได้พิมพ์คำถาม (ห้องว่างถูกซ่อน)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\state.db ↔ /opt/data/state.db** (query): ไม่ตัด source local
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 28: รัน v2 อีกครั้ง: เทียบสองแบบ 📋

1. **ทำไปเพื่ออะไร:** เห็น `source = local` และ `title` ของห้องแบบโต้ตอบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes python3 - < lab23\peek_state.py
   ```
4. **อธิบาย:** ห้องล่าสุดตอนนี้คือห้องแบบโต้ตอบ · `messages` id ต่อจากห้องเดิม (#5, #6) เพราะทุกห้องอยู่ในตารางเดียวกัน แยกกันด้วย `session_id` · `system_prompts` +2 อีก (hash ต่างจากห้อง one-shot ยังไม่ยืนยันว่าต่างกันตรงไหน) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   sessions             2
   messages             6
   session_model_usage  2
   system_prompts       4
   --- latest session ---
   id              local-03a987f73b2e6ace67c799e62b27c31325e303d49f5d951f937093876e2c0c08
   source          local
   model           claude-sonnet-5-5
   provider        anthropic
   message_count   2
   input_tokens    1500
   output_tokens   42
   api_call_count  1
   end_reason      cli_close
   title           Tell me one fun fact about the Greek god Hermes.
   --- messages ---
   #5 user      Tell me one fun fact about the Greek god Hermes.
   #6 assistant (คำตอบ 60 ตัวอักษรแรก)
   ```
   - 1. 👀 สังเกต `source          local`: ห้องแบบโต้ตอบมี source = `local`
   - 2. 👀 สังเกต `title           Tell me one fun fact about the Greek god Hermes.`: มีชื่อห้อง
   - 3. 👀 สังเกต `#5 user`: เลขข้อความต่อจากห้องก่อน (ทุกห้องอยู่ตารางเดียวกัน)
   📋 แปะผลนี้
6. **ถ้า error:** ห้องล่าสุดยังเป็น oneshot = ขั้นที่ 26 ไม่ได้ส่งข้อความ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab23\peek_state.py (บน D:) → docker compose (CLI) → Docker Engine (WSL2) → python3 ใน container (อ่านอย่างเดียว) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → lab23\peek_state.py (บน D:)** (CMD เปิดไฟล์ส่งเข้า stdin): เครื่องหมาย < คือ "เอาเนื้อไฟล์นี้ป้อนเข้าไปแทนการพิมพ์" python3 ใน container จึงได้โค้ดทั้งไฟล์ทาง stdin ทั้งที่ไฟล์อยู่บน Windows · *เปรียบเทียบ:* เหมือนอ่านสูตรอาหารให้เชฟฟังทางโทรศัพท์ เชฟไม่ต้องมีสมุดสูตรเล่มนั้นในครัว
   - ② **lab23\peek_state.py (บน D:) → docker compose (CLI)** (docker compose exec -T): `-T` = ไม่เปิด TTY เพราะ stdin เป็นไฟล์ ไม่ใช่คีย์บอร์ด
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่ผ่าน shim เพราะไม่ใช่คำสั่ง `hermes` จึงรันเป็น root
   - ④ **Docker Engine (WSL2) → python3 ใน container (อ่านอย่างเดียว)** (python3 อ่านโค้ดจาก stdin): `-` = อ่านโปรแกรมจาก stdin
   - ⑤ **python3 ใน container (อ่านอย่างเดียว) → hermes-data\state.db ↔ /opt/data/state.db** (เปิด state.db แบบอ่านอย่างเดียว): ข้อความทุกห้องอยู่ในตาราง messages ตารางเดียว แยกห้องกันด้วย session_id เลข id ของข้อความจึงนับต่อกันข้ามห้อง · *เปรียบเทียบ:* เหมือนขอถ่ายเอกสารสมุดบัญชีแทนการยืมปากกาไปเขียนต่อ
   - ⑥ **hermes-data\state.db ↔ /opt/data/state.db → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ python ไหลกลับมาที่ CMD

#### ขั้นที่ 29: ดูไฟล์ state.db หลังคุย 📋

1. **ทำไปเพื่ออะไร:** ภาพ "หลัง" เทียบกับขั้นที่ 6
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   dir D:\hermes-learn\hermes-data\state.db*
   ```
4. **อธิบาย:** บน Windows (ไม่มี WAL) ข้อมูลเขียนลง `state.db` ตรง ๆ ขนาดจึงโตขึ้นทันที · บน cloud (WAL) ข้อมูลใหม่อยู่ใน `state.db-wal` ก่อน แล้วค่อยรวมเข้า `state.db` ทีหลัง (checkpoint) · SQLite จองพื้นที่เป็นหน้าละ 4 KB ขนาดจึงขึ้นเป็นขั้น ๆ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** `state.db` ใหญ่ขึ้นจากขั้นที่ 6 (cloud: 434,176 → 495,616 byte) · ตัวเลขของคุณจะต่าง แปะทั้งสองบรรทัดของ `state.db`
   ```text
    Directory of D:\hermes-learn\hermes-data
   
   xx/xx/2026  xx:xx           495,616 state.db
   xx/xx/2026  xx:xx                 0 state.db.fts_rebuild.lock
   xx/xx/2026  xx:xx                 0 state.db.quarantine.lock
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ขนาดเท่าเดิม = ยังไม่ได้คุย หรือ Windows แสดงขนาดเก่า (กด F5 ใน Explorer) แปะมาได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\state.db ↔ /opt/data/state.db
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (อ่านรายการไฟล์): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\state.db ↔ /opt/data/state.db** (state.db โตขึ้น): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 30: หยุด Hermes

1. **ทำไปเพื่ออะไร:** ปิดให้เรียบร้อยก่อนบท 24 (ไม่ลบ container)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose stop
   ```
4. **อธิบาย:** `stop` = ส่งสัญญาณให้ปิด รอ แล้วค่อยบังคับ · container และข้อมูลยังอยู่ บท 24 เริ่มด้วย `start` · เปลี่ยนอะไร: container หยุด
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Stopping
    Container hermes-learn-hermes-1 Stopped
   ```
6. **ถ้า error:** undo: `docker compose start`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6-overlay /init (PID 1) → gateway (python, user hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งหยุด): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (SIGTERM → container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → s6-overlay /init (PID 1)** (s6 ปิดบริการตามลำดับ): Docker Engine (WSL2) → s6-overlay /init (PID 1)
   - ④ **s6-overlay /init (PID 1) → gateway (python, user hermes)** (gateway ปิดตัว): เขียน prior_exit=clean ตอนบูตครั้งหน้า (บท 22)

#### ขั้นที่ 31: ยืนยันว่าหยุดแล้ว 📋

1. **ทำไปเพื่ออะไร:** เห็น STATUS Exited และเลขรหัสจบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose ps -a
   ```
4. **อธิบาย:** `-a` = รวมตัวที่หยุด · cloud ได้ `Exited (0)` บท 21 บน Windows ได้ `Exited (137)` (บท 22 ยังไม่ปิดคำถามนี้) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** แปะเลขในวงเล็บ
   ```text
   NAME                    IMAGE                                          COMMAND                  SERVICE   CREATED        STATUS                     PORTS
   hermes-learn-hermes-1   nousresearch/hermes-agent:v0.23.6@sha256:0b…   "/opt/hermes/docker/…"   hermes    xx hours ago   Exited (0) 5 seconds ago
   ```
   - 1. 👀 สังเกต `Exited (0)`: 0 = ปิดเรียบร้อย ถ้าเป็น 137 แปะกลับมา
   📋 แปะผลนี้
6. **ถ้า error:** ยัง `Up` = รัน `docker compose stop` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอรายการรวมตัวที่หยุด): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตอบ): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 32: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy` ไม่ใช่ข้าง compose.yaml ของ Hermes
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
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

#### ขั้นที่ 33: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 23 ที่ยังอยู่ใน PR #55
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 55
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-3ifo87` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 23 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-3ifo87'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 34: เปิดเว็บบทเรียนดูบท 23

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/23-first-chat.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 35: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 55` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 36: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 55
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 37: merge บท 23

1. **ทำไปเพื่ออะไร:** รวมบท 23 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 55 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 23 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#55 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 38: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 23 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 39: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 23 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #55 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 40: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 41: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #55 ...`
6. **ถ้า error:** ไม่เห็น #55 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 42: ติด tag lesson-23

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-23 --target main --title "Lesson 23" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-23` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-23
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-23 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-23 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 43: build เว็บและ /v/23/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/23/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/23/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #53
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 44: ปิดเว็บบทเรียน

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

**(1) แยกหน้าจอกับตัวทำงาน:** `hermes chat` เป็นแค่ client ของ gateway ผ่าน websocket + ticket · ห้องแชตของระบบหลาย Hermes หรือแอปองค์กรก็ต่อแบบเดียวกันได้ (บท 72 ดู API ที่เปิดให้ภายนอก) **(2) ความจำ = state.db ต่อ instance:** ห้องและข้อความผูกกับ `/opt/data` ของ Hermes ตัวนั้น ถ้าจะให้ Hermes หลายตัวเห็นบทสนทนาเดียวกัน ต้องออกแบบที่เก็บร่วมหรือส่งข้อความระหว่างกันเอง (บท 73) **(3) ต้นทุนโตตามความยาวห้อง:** ทุก turn ส่งประวัติทั้งห้อง + system prompt + tools ห้องที่ยาวหรือ agent หลายตัวคุยกันจึงต้องคิดเรื่อง compression และ prompt caching ตั้งแต่ต้น **(4) `source` คือป้ายแยกช่องทาง:** ใช้กรองและแยกสิทธิ์ห้องที่มาจากคน, cron, webhook หรือ tool ได้

## 9. Quiz

1. ตอนรัน `hermes chat -q "..." --oneshot` โปรแกรมไหนส่งคำขอไปที่ Anthropic
   - โปรแกรม `hermes chat` ที่คุณเพิ่งรัน
   - Docker Desktop
   - **gateway ที่ s6 เฝ้าอยู่ (agent loop อยู่ในนั้น) `hermes chat` เป็นแค่ client**
   - CMD
   (`hermes_cli/gateway_chat.py:1` · log `gateway.run: response ready` (กล่อง 16))
2. ทำไม `hermes sessions list` ขึ้น `No sessions found.` ทั้งที่ stats บอกว่ามี 1 ห้อง
   - state.db เสีย
   - **ห้อง source `oneshot` ถูกซ่อนโดยค่าเริ่มต้น ต้องใส่ `--all`**
   - ต้อง restart ก่อน
   - ห้องถูกลบหลังตอบ
   (`_AUTOMATED_SOURCES` `sessions_cmd.py:338` · กล่อง 13-14)
3. ตอน `--resume` Claude รู้ได้ยังไงว่าเมื่อกี้คุณถามอะไร
   - **Hermes อ่านข้อความเดิมของห้องจาก state.db แล้วส่งไปพร้อมคำถามใหม่ทุกครั้ง**
   - Claude จำบัญชีของคุณได้เอง
   - อ่านจาก agent.log
   - อ่านจากไฟล์ export
   (log `history=2` · คำขอครั้งที่สองมี 3 messages (กล่อง 17))
4. สคริปต์ `peek_state.py` ปลอดภัยกับ gateway ที่กำลังรันเพราะอะไร
   - รันเป็น root
   - รันบน Windows
   - copy state.db ออกมาก่อน
   - **เปิดด้วย `file:...?mode=ro` = อ่านอย่างเดียว ไม่เขียนและไม่สร้างไฟล์**
   (บรรทัด 5-6 ของสคริปต์)
5. ทำไมบน Windows ไม่เห็น `state.db-wal` แต่ใน cloud เห็น
   - Windows ลบทิ้งเอง
   - **`hermes-data` เป็น 9p ข้าม VM Hermes จึงไม่เปิดโหมด WAL**
   - cloud ใช้ image คนละตัว
   - ต้องตั้งค่าใน config.yaml
   (`sqlite_support.py:423` · บท 20-21)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #55
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #55, tag `lesson-23`, `/v/23/` เปิดได้, ปิด issue #53

## 11. คำถามค้าง

- ทุกขั้นยังไม่ได้ทดสอบบน Windows · คำตอบ ตัวเลข token และ `in=` ใน log ของจริงยังไม่ทราบ (cloud ใช้ mock)
- ห้องแบบโต้ตอบ: ของจริงจะมีการเรียก model เพิ่มเพื่อตั้งชื่อห้อง (title generation) ไหม และชื่อเป็นอะไร (cloud ตั้งไม่ได้เพราะ mock: `Title generation failed` ใน errors.log)
- `chcp 65001` + ภาษาไทยใน `-q` ผ่าน `docker compose exec` บน CMD ยังไม่ได้ทดสอบ
- `system_prompts` เพิ่มทีละ 2 แถวต่อห้อง และห้องแบบโต้ตอบได้ hash ต่างจาก one-shot: ต่างกันตรงไหนยังไม่ยืนยัน
- `Exited (137)` ตอน `stop` บน Windows (บท 21-22) ยังรอผลขั้นที่ 31

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| session (ห้องสนทนา) | บทสนทนาหนึ่งสายที่มี id ของตัวเอง (`local-…`) เก็บเป็นหนึ่งแถวในตาราง `sessions` ส่วนข้อความทุกก้อนอยู่ในตาราง `messages` โยงกันด้วย `session_id` คุยต่อห้องเดิมได้ด้วย `--resume` | เหมือนห้องแชตกลุ่มหนึ่งห้องในแอปแชต เปิดกลับมาเมื่อไรก็เห็นข้อความเดิมต่อกัน |
| one-shot (`--oneshot`) | ถามคำถามเดียว ได้คำตอบแล้วโปรแกรมจบทันที ไม่เปิดหน้าจอคุยต่อ ห้องที่ได้มี source เป็น `oneshot` และ `sessions list` ซ่อนไว้โดยค่าเริ่มต้น | เหมือนส่ง SMS ถามคำถามเดียวแล้วรอคำตอบ ไม่ได้โทรคุยยาว |
| client กับ gateway | `hermes chat` เป็นแค่ client (หน้าจอรับ-ส่งข้อความ) ที่ต่อเข้า gateway ผ่าน `gateway.sock` + websocket ส่วนการเรียก model และการเขียน state.db เกิดใน gateway | เหมือนพนักงานหน้าร้านรับออร์เดอร์แล้วส่งเข้าครัว เชฟในครัวเป็นคนทำอาหารจริง |
| model ไม่มีความจำ (ส่งประวัติทุกครั้ง) | Claude ไม่จำบทสนทนาข้ามคำขอ ทุก turn Hermes ดึงข้อความเดิมทั้งห้องจาก state.db ส่งไปพร้อมคำถามใหม่ (`history=N` ใน log) token ขาเข้าจึงโตตามความยาวห้อง | เหมือนที่ปรึกษาที่ต้องอ่านแฟ้มคดีทั้งแฟ้มใหม่ทุกครั้งที่คุณโทรไปถาม |
| token ของ model (in / out) | หน่วยนับข้อความที่ model อ่านและเขียน (คนละอย่างกับ GitHub token ของบท 05 · คำหนึ่งคำอาจเป็นหลาย token) ใช้คิดเงิน: `in` = token ที่ส่งไป (system prompt + tools + ประวัติ + คำถาม), `out` = token ที่ model ตอบ | เหมือนมิเตอร์แท็กซี่ที่นับระยะทางทั้งขาไปและขากลับแล้วคิดเงินตามนั้น |
| stdin และ `<` ใน CMD | stdin คือช่องรับข้อมูลเข้าของโปรแกรม (ปกติคือคีย์บอร์ด) `คำสั่ง < ไฟล์` ให้ CMD เปิดไฟล์แล้วป้อนเนื้อไฟล์เข้าไปแทนการพิมพ์ ใช้ส่งสคริปต์บน Windows ให้ `python3 -` ใน container โดยไม่ต้อง copy ไฟล์ | เหมือนอ่านสูตรอาหารให้เชฟฟังทางโทรศัพท์ เชฟไม่ต้องมีสมุดสูตรเล่มนั้น |
| เปิดฐานข้อมูลแบบอ่านอย่างเดียว (`mode=ro`) | เปิด SQLite ด้วย `file:...?mode=ro` จะอ่านได้แต่เขียนไม่ได้และไม่สร้างไฟล์ใหม่ จึงไม่ไปแย่งหรือทำของ gateway ที่กำลังเขียนพัง | เหมือนขอถ่ายเอกสารสมุดบัญชี แทนการยืมสมุดไปเขียนต่อ |
| JSONL | ไฟล์ที่แต่ละบรรทัดเป็น JSON หนึ่งก้อน (`hermes sessions export` ให้หนึ่งบรรทัดต่อหนึ่งห้อง) อ่านทีละบรรทัดได้ แต่จัดรูปทั้งไฟล์เป็น JSON ก้อนเดียวไม่ได้ | เหมือนสมุดที่แต่ละหน้าเป็นแบบฟอร์มหนึ่งใบ ฉีกอ่านทีละหน้าได้ |
| code page (`chcp`) | ตารางที่ CMD ใช้แปลง byte เป็นตัวอักษร `chcp 65001` = UTF-8 ให้ภาษาไทยและสัญลักษณ์อย่าง ✓ ที่โปรแกรมใน container ส่งมาแสดงถูก มีผลเฉพาะหน้าต่างนั้น | เหมือนเลือกพจนานุกรมให้ตรงภาษาก่อนอ่านจดหมาย |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [SQLite / state.db](21-first-boot.md) (บท 21) · [WAL (-wal / -shm)](21-first-boot.md) (บท 21) · [gateway](21-first-boot.md) (บท 21) · [unix socket (gateway.sock)](21-first-boot.md) (บท 21) · [docker compose exec](15-exec-inspect.md) (บท 15) · [shim (hermes-exec-shim.sh)](15-exec-inspect.md) (บท 15) · [JSON](15-exec-inspect.md) (บท 15) · [TTY (หน้าจอโต้ตอบ)](22-setup-wizard.md) (บท 22)
<!-- glossary:end -->
