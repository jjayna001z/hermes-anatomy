# บท 37: สรุป phase 3: ข้างใน agent core 1 คำขอผ่านอะไรบ้าง

> Phase 3 · สรุปท้าย phase · [issue #79](https://github.com/jjayna001z/hermes-anatomy/issues/79) · [PR #81](https://github.com/jjayna001z/hermes-anatomy/pull/81) · หน้าเว็บ `site/lessons/37-agent-core-journey.html`
> หน้านี้ไม่มีคำสั่งให้รัน ใช้ผลจริงจาก lab ของบท 30-36 · ทุกโค้ดอ้างที่ commit `a6d60eda` ของ `upstream/hermes-agent`

## คำตอบสั้นที่สุด

บท 27 เห็นว่าคำถามเดินทางจาก CMD ไปถึง agent loop · phase 3 เปิดฝาดูข้างใน: ทุก turn gateway อ่านค่าตั้งใหม่ หา provider และดึงประวัติ แล้วจึงปลุก agent loop ซึ่งประกอบ system prompt (ครั้งเดียวต่อ session) เช็กว่าแฟ้มหนาเกินไหม และทุกครั้งที่เรียก Claude จะแปลงแฟ้มเป็นแบบของ Anthropic แล้วแปะป้าย cache จากนั้นจดผลทุกอย่างลง `hermes-data` บนไดรฟ์ D:

ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** คุณคือลูกค้า, Hermes คือร้าน, Claude คือที่ปรึกษาทางโทรศัพท์ · หน้านี้ส่องเข้าไปใน "ครัว" · ตัวอย่างคือคำถามของบท 32 และ 36: `What is today's date in UTC? Run date -u with the terminal tool, then answer in one line.`

## 1. ภาพเดียวจบ

```text
[Windows] ① คุณ: hermes chat -q "..."  (client ใน container ไม่คิดเอง)
      │  prompt.submit
      ▼
[container · process ของ gateway · thread hermes-gateway_1]
  ทุก turn ก่อนเข้า agent loop:
      ② ค่าตั้ง ◀┈┈ config.yaml · .env
      ③ provider ◀┈┈ auth.json
      ④ ประวัติ ◀┈┈ state.db (messages)
      ⑤ agent loop: AIAgent.run_conversation()
      ⑥ prompt (ครั้งเดียวต่อ session) ◀┈┈ SOUL.md · เก็บสำเนาใน state.db
      ⑦ ตัวย่อ: เกินเส้นไหม
      ⑧ แปลง + แปะป้าย cache  ──────────▶  [อินเทอร์เน็ต] ⑨ Claude
           ▲                                         │
           └── tool รันใน container ◀── tool_use ────┘  (วนได้หลายรอบ)
      ⑩ จดลง state.db + logs\agent.log  ──▶  [D:\hermes-learn\hermes-data ↔ /opt/data]
      └─▶ คำตอบกลับไปหา ① ทาง websocket เส้นเดิม
```

ลำดับ 13 ขั้นในภาพเคลื่อนไหว: 1 คุณพิมพ์คำถาม → 2 gateway อ่านค่าตั้งใหม่ → 3 ไล่บันได provider → 4 ดึงประวัติของห้อง → 5 ปลุก agent loop → 6 ประกอบ system prompt → 7 เช็กเส้นย่อ → 8 แปลง + แปะป้าย (รอบ 1) → 9 Claude รอบ 1: ขอใช้ tool → 8 tool รัน แล้วแปลงใหม่ (รอบ 2) → 9 Claude รอบ 2: ตอบจริง → 10 จดลง state.db + agent.log → 1 คำตอบกลับถึงคุณ

## 2. 10 สถานี ทีละสถานี

### สถานี 1: คุณพิมพ์คำถาม hermes chat ส่งต่อให้ gateway (บท 31)

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| `hermes chat -q` ใน container เป็นแค่ client: โค้ดเขียนไว้ว่า CLI process ไม่สร้าง agent ไม่รัน tool และไม่เขียน `state.db` · `GatewayAgent.run_conversation()` ชื่อเหมือนของจริงแต่แค่ส่ง `prompt.submit` ให้ gateway แล้วรอฟังผล · ตั้งแต่สถานี 2 ทุกอย่างเกิดใน process ของ gateway (thread `hermes-gateway_1`) | ลูกค้าบอกพนักงานหน้าร้าน พนักงานไม่ได้ทำอาหาร แค่ส่งใบสั่งเข้าครัว |

ของที่ถืออยู่ในมือ (ผลจริงจาก lab ของบทนั้น):
```text
docker compose exec hermes hermes chat -q "What is today's date in UTC? Run date -u with the terminal tool, then answer in one line."
→ RPC prompt.submit {session_id, text}
```
- **เห็นได้ที่:** บท 31: คอลัมน์ `client` ของ whereis.py และ trace-stacks.txt
- **โค้ด:** `hermes_cli/gateway_chat.py:1` · `hermes_cli/gateway_agent.py:5` · `hermes_cli/gateway_agent.py:763`

### สถานี 2: gateway อ่านค่าตั้งใหม่ ชั้นบนทับชั้นล่าง (บท 34)

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| ทุก turn gateway โหลด `.env` และสะพาน terminal.* ใหม่ก่อนเริ่มงาน · ค่าหนึ่งค่ามีได้หลายชั้น: ค่าตั้งต้นในโค้ด → `environment:` ของ compose → `hermes-data\.env` → `hermes-data\config.yaml` · `load_hermes_dotenv()` ให้ .env ทับ environment แล้ว**สะพาน terminal.*** ทำงานคนสุดท้าย key ที่เขียนไว้ใน config.yaml จึงชนะ | ก่อนรับแต่ละออเดอร์ ผู้จัดการอ่านกระดานใหม่: สูตรกลางของสำนักงานใหญ่ ถูกทับด้วยโน้ตสาขา และกระดานของผู้จัดการ |

ของที่ถืออยู่ในมือ (ผลจริงจาก lab ของบทนั้น):
```text
terminal.timeout:
  ค่าตั้งต้น 180 → compose 111 → .env 60 → config.yaml 180
  → สะพาน terminal.* ทับสุดท้าย → terminal tool ใช้ 180
```
- **เห็นได้ที่:** บท 34: `layers.py` และ `hermes config get terminal.timeout`
- **โค้ด:** `gateway/run_turn_runner.py:1401` · `hermes_cli/env_loader.py:986` · `hermes_cli/env_loader.py:1127` · `hermes_cli/config.py:1866`

### สถานี 3: ไล่บันได provider หาว่าจะโทรหาใคร ด้วยบัตรใบไหน (บท 33)

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| ทุก turn gateway หา runtime ของห้องนี้ ซึ่งไล่บันได `resolve_runtime_provider()`: อ่าน `config.yaml` (ใช้ใคร) กับ `.env` (key) แล้วหยุดที่ credential pool ซึ่งจดแถวของ key ไว้ใน `auth.json` ได้ runtime dict · ตอนสร้าง client `_auth_style()` ดูหัวของ key แล้วเลือก header: key จาก Console → `x-api-key` | ก่อนโทรหาที่ปรึกษา ร้านต้องรู้ว่าบริษัทไหน กรอกแบบฟอร์มแบบไหน และแตะบัตรสมาชิกที่ช่องไหน |

ของที่ถืออยู่ในมือ (ผลจริงจาก lab ของบทนั้น):
```text
provider  : anthropic
api_mode  : anthropic_messages
base_url  : https://api.anthropic.com
source    : env:ANTHROPIC_API_KEY
header    : x-api-key (ตัว key ไม่แสดง)
```
- **เห็นได้ที่:** บท 33: `provider.py` และ `auth.json` ช่อง `request_count`
- **โค้ด:** `gateway/run_turn_runner.py:1411` · `hermes_cli/runtime_provider.py:1268` · `agent/credential_pool_selection.py:394` · `agent/anthropic_adapter.py:510`

### สถานี 4: ดึงประวัติของห้องเป็น message แบบของร้าน (บท 32)

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| gateway โหลดประวัติของห้องจาก `state.db` · ข้างใน Hermes แฟ้มเป็น list ของ dict แบบ OpenAI (`role` user / assistant / tool + `content` และ `tool_calls`) ทุกส่วนข้างในเห็นแบบนี้แบบเดียว · ห้องใหม่จึงมีแค่คำถามของคุณ (log `history=0`) | หยิบใบสั่งเก่าทุกใบของโต๊ะนี้ ที่เขียนด้วยแบบฟอร์มของร้านเอง |

ของที่ถืออยู่ในมือ (ผลจริงจาก lab ของบทนั้น):
```text
[{"role": "user",
  "content": "What is today's date in UTC? Run date -u with the terminal tool, then answer in one line."}]
(JSON จาก lab บท 32 · ห้องใหม่ไม่มีข้อความเก่า)
```
- **เห็นได้ที่:** บท 32: `rows.py` (ขั้นที่ 13) อ่านตาราง `messages` · บรรทัด log `conversation turn ... history=0` (บท 24)
- **โค้ด:** `gateway/run_turn_runner.py:1489` · `agent/turn_context.py:1278` · `persistence/sqlite/_schema_ddl.py:210`

### สถานี 5: gateway ปลุก agent loop ตัวจริง (บท 31)

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| เตรียมของครบแล้ว gateway จึงเรียก `run_classic_cli_turn()` → `AIAgent.run_conversation()` ตัวจริงใน `agent/conversation_loop.py` · สถานี 6-9 ทั้งหมดเกิดข้างใน agent loop นี้ | ผู้จัดการยื่นแฟ้มให้เชฟตัวจริงในครัว |

ของที่ถืออยู่ในมือ (ผลจริงจาก lab ของบทนั้น):
```text
thread hermes-gateway_1
  gateway/turn_executor.py:139
  gateway/run_turn_runner.py:1497  run_classic_cli_turn(...)
  gateway/session_cli_turn.py:244  run()
  agent/turn_facade.py:174         run_conversation(...)
  agent/conversation_loop.py:1820  def run_conversation(
```
- **เห็นได้ที่:** บท 31: `pid=` ใน trace-stacks.txt ตรงกับ `pgrep` ของ gateway
- **โค้ด:** `gateway/run_turn_runner.py:1497` · `gateway/session_cli_turn.py:244` · `agent/turn_facade.py:174` · `agent/conversation_loop.py:1820`

### สถานี 6: ประกอบ system prompt (ครั้งเดียวต่อ session) (บท 35)

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| ถ้า agent ยังไม่มี system prompt: session ใหม่ `build_system_prompt_parts()` เย็บ 3 ชั้น **stable** (`SOUL.md` เป็นหน้าแรก + คำแนะนำในโค้ด) → **context** (`.hermes.md` / `AGENTS.md` ใน cwd) → **volatile** (skills, เวลา, cwd) แล้วเก็บสำเนาไว้ในตาราง `system_prompts` · session เดิมใช้สำเนาเดิม แก้ SOUL.md จึงมีผลกับ session ใหม่ | แฟ้มบรีฟพนักงาน: หน้าแรกคือตัวตนของร้าน ต่อด้วยกติกาของงานนี้ และโน้ตประจำวัน · ทำครั้งเดียวต่อลูกค้าหนึ่งโต๊ะ |

ของที่ถืออยู่ในมือ (ผลจริงจาก lab ของบทนั้น):
```text
[stable]   7,385 chars  ← SOUL.md อยู่หน้าแรก
[context]    783 chars
[volatile] 5,099 chars
(ตัวเลขจาก lab บท 35 ที่มี AGENTS.md ใน cwd)
```
- **เห็นได้ที่:** บท 35: `prompt.py` และ `saved.py`
- **โค้ด:** `agent/turn_context.py:1330` · `agent/conversation_loop.py:822` · `agent/system_prompt.py:772` · `agent/prompt_builder.py:1523` · `persistence/sqlite/_schema_ddl.py:134`

### สถานี 7: ตัวย่อเช็กว่าแฟ้มหนาเกินเส้นไหม (บท 36)

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| ก่อนเรียก Claude `ContextCompressor` เทียบขนาดแฟ้มกับเส้นเริ่มย่อ (หน้าต่าง × threshold: ค่าตั้งต้น 0.50 แต่หน้าต่าง < 512K ใช้อย่างน้อย 0.75) · ไม่เกิน = ผ่าน · เกิน = กันหัวกับหางไว้ ให้ Claude เขียนสรุปช่วงกลางแทน แล้วใช้ session เดิมต่อ | แฟ้มหนาเกินจะยัดซอง ผู้ช่วยย่อหน้ากลางให้เหลือหน้าเดียว แต่เก็บหน้าแรกและหน้าล่าสุดไว้ครบ |

ของที่ถืออยู่ในมือ (ผลจริงจาก lab ของบทนั้น):
```text
claude-sonnet-5-5: หน้าต่าง 1,000,000 × 0.50 = เส้น 500,000 token
แฟ้มนี้ ~10,300 token (ตัวนับของ mock server ใน cloud,
 ของจริงราว 9,000-12,000) → ไม่ต้องย่อ
```
- **เห็นได้ที่:** บท 36: `budget.py` (เส้น) และ `squeeze.py` (ย่อจริง 26 → 14 ข้อความ)
- **โค้ด:** `agent/turn_context_compaction.py:280` · `agent/context_compressor.py:2867`

### สถานี 8: แปลงเป็นแบบของ Anthropic และแปะป้าย cache (ทุกครั้งที่เรียก Claude) (บท 32, 36)

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| ทุกครั้งที่จะเรียก Claude ตัวแปะป้ายใส่ `cache_control` ไม่เกิน 4 อัน (เมื่อมีชั้น stable: system 2 ก้อน + 2 ข้อความท้าย · ถ้าไม่มี: system 1 + 3 ข้อความท้าย) แล้ว `convert_messages_to_anthropic()` แปลงทั้งแฟ้ม: system แยกเป็นช่องของตัวเอง, `tool_calls` → block `tool_use`, role `tool` → block `tool_result` · ส่วนต้นที่เหมือนเดิม Anthropic อ่านจาก cache ได้ | พนักงานคัดลอกแฟ้มลงแบบฟอร์มของบริษัทที่ปรึกษา แล้วติดกระดาษโน้ตว่า "หน้าเหล่านี้เหมือนครั้งก่อน" |

ของที่ถืออยู่ในมือ (ผลจริงจาก lab ของบทนั้น):
```text
system[0]  6,571 chars  {'type': 'ephemeral'}
system[1]  4,808 chars  {'type': 'ephemeral'}
messages[0] user  มีป้าย
tools: 18 ตัว (ไม่มีป้าย แต่อยู่ในส่วนต้น)
(ตัวเลขจาก lab บท 36 ต่าง lab กับสถานี 6 จึงไม่เท่ากัน)
```
- **เห็นได้ที่:** บท 32: dump คำขอ (`compose.dump.yaml`) · บท 36: `markers.py`
- **โค้ด:** `agent/prompt_caching.py:503` · `agent/anthropic_adapter.py:718` · `agent/anthropic_message_convert.py:761`

### สถานี 9: Claude อ่านทั้งแฟ้ม ขอ tool หรือตอบ (บท 32, 33)

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| คำขอวิ่งไป `api.anthropic.com` พร้อม header ที่เลือกในสถานี 3 · ขากลับ `normalize_response()` แปลงคำตอบกลับเป็นแบบของร้าน (`tool_use` → `tool_calls` ที่ `arguments` เป็น string) · มี `tool_calls` → `run_tool_round()` รัน tool ใน container ได้ข้อความ role `tool` (`make_tool_result_message()`) แล้ววนกลับไปสถานี 8 · ไม่มี → จบ | ที่ปรึกษาตอบว่า "ไปดูนาฬิกาก่อน" ลูกมือไปดูแล้วรายงาน เชฟแนบรายงานแล้วโทรอีกรอบ |

ของที่ถืออยู่ในมือ (ผลจริงจาก lab ของบทนั้น):
```text
รอบ 1: {"type": "tool_use", "name": "terminal", "input": {"command": "date -u"}}
       → tool terminal รัน date -u ใน container → tool_result
รอบ 2: ข้อความคำตอบ (finish_reason = stop)
```
- **เห็นได้ที่:** บท 32: dump รอบ 1 และรอบ 2 · log `API call #1` / `#2`
- **โค้ด:** `agent/transports/anthropic.py:71` · `agent/conversation_loop.py:1800` · `agent/turn_tool_round.py:50` · `agent/tool_dispatch_helpers.py:436`

### สถานี 10: จดทุกอย่างลง state.db และ agent.log (บท 32, 35, 36)

| โปรแกรมทำอะไร | 🍜 ในร้านอาหาร |
|---|---|
| ทุกข้อความของ turn ถูกเขียนลงตาราง `messages` · ตัวเลข token และ cache รวมต่อ session ลง `session_model_usage` · ทุกการเรียก Claude มีบรรทัด `API call #` ใน `logs\agent.log` พร้อม `write=` (เขียน cache) หรือ `cache=` (อ่าน cache) · ทั้งหมดอยู่ใน `/opt/data` = `D:\hermes-learn\hermes-data` | แคชเชียร์จดสมุดบัญชีของโต๊ะ แยกบรรทัดค่าโทรที่ได้ส่วนลด |

ของที่ถืออยู่ในมือ (ผลจริงจาก lab ของบทนั้น):
```text
API call #1: ... in=10318 out=20 ... write=10211
API call #2: ... in=10419 out=20 ... cache=10211/10419 (98%)
session_model_usage: calls=2 input=315 cache_write=10,211 cache_read=10,211
```
- **เห็นได้ที่:** บท 36: `markers.py` (ตัวเลขจาก cloud กับ mock server)
- **โค้ด:** `hermes_state.py:420` · `persistence/sqlite/_schema_ddl.py:243` · `agent/turn_usage.py:280`

## 3. หัวใจของเรื่อง: แฟ้ม 1 คำขอหน้าตาเป็นยังไง

สถานี 2-8 ทำงานเพื่อสร้างของชิ้นเดียว คือ "แฟ้ม" ที่ส่งไป Claude เรียงจากบนลงล่าง (`agent/prompt_caching.py:1-5`):

| ชั้น | มีอะไร | บท | ป้าย cache |
|---|---|---|---|
| `tools` | 18 ตัว (schema ของ tool) | phase 4 |  |
| `system[0]` | ชั้น stable: SOUL.md + คำแนะนำในโค้ด | บท 35 | 🏷 `cache_control` |
| `system[1]` | ชั้น context + volatile | บท 35 | 🏷 `cache_control` |
| `messages (หัว)` | ข้อความแรก ๆ ของห้อง | บท 32 |  |
| `messages (กลาง)` | ถ้าเกินเส้น → แทนด้วยข้อความสรุป | บท 36 |  |
| `2 ข้อความท้าย` | รวมคำถามใหม่ หรือ tool_result ล่าสุด | บท 32 | 🏷 `cache_control` |

ป้ายรวมไม่เกิน 4 อัน (เมื่อมีชั้น stable · ถ้าไม่มี: system 1 + 3 ข้อความท้าย) · ส่วนต้นที่เหมือนรอบก่อนจนถึงป้ายถูกอ่านจาก cache

| | turn แรกของห้องใหม่ | turn ถัดไปในห้องเดิม |
|---|---|---|
| system prompt | ประกอบใหม่ แล้วเก็บสำเนาลง `system_prompts` | ใช้สำเนาเดิม (`agent/conversation_loop.py:898`) |
| ประวัติ | `history=0` | `history=N` |
| ตัวย่อ | แฟ้มบาง ไม่ถึงเส้น | ถ้าเกินเส้น แทนช่วงกลางด้วยสรุป |
| cache | เขียน (`write=`) | อ่าน (`cache=`) ถ้าส่วนต้นเหมือนเดิมและยังไม่หมดอายุ |
| 🍜 | ลูกค้าใหม่ เย็บแฟ้มบรีฟใหม่ทั้งเล่ม | ลูกค้าประจำ หยิบแฟ้มเดิมมาต่อหน้าใหม่ |

## 4. หลักฐาน: ตามรอยใน agent.log และไฟล์บน D:

ผลจริงจาก lab ของบท 24 และ 36 ซึ่งเป็นคนละ session คนละคำถาม เอามาเรียงให้เห็นลำดับสถานี (รันใน cloud กับ mock server ตัวเลข token จึงไม่ใช่ของ Claude จริง)

| สถานี | บรรทัด log | ความหมาย |
|---|---|---|
| 5 | `agent.turn_context: conversation turn: session=local-… model=claude-sonnet-5-5 provider=anthropic platform=cli history=0 msg='Use the terminal tool to run the dat…'` | agent loop เริ่ม turn ห้องใหม่ ประวัติ 0 (บท 24, session local-dad6d020) |
| 9 | `API call #1: model=claude-sonnet-5-5 provider=anthropic in=10318 out=20 total=10338 latency=0.2s write=10211` | รอบ 1 ส่วนต้นถูกเขียนลง cache (บท 36, session local-363b2c5a) |
| 9 | `agent.tool_executor: tool terminal completed (0.16s, 73 chars)` | tool รันใน container เสร็จ (บท 24) |
| 9 | `API call #2: model=claude-sonnet-5-5 provider=anthropic in=10419 out=20 total=10439 latency=0.2s cache=10211/10419 (98%)` | รอบ 2 อ่านส่วนต้นจาก cache 98% (บท 36) |
| 10 | `Turn ended: reason=text_response(finish_reason=stop) ... api_calls=2/500 ... tool_turns=1` | จบ turn แล้วจดลง state.db (บท 24) |

| ไฟล์บน D: | path ใน container | สถานีที่ใช้ | เก็บอะไร | บทที่สอน |
|---|---|---|---|---|
| `hermes-data\config.yaml` | `/opt/data/config.yaml` | 2, 3, 7 | ค่าตั้งทั้งหมด: model, provider, compression, prompt_caching | บท 34, 36 |
| `hermes-data\.env` | `/opt/data/.env` | 2, 3 | API key และค่า env · ห้ามแชร์ | บท 33, 34 |
| `hermes-data\auth.json` | `/opt/data/auth.json` | 3 | แถวของ credential pool (แถวจาก .env ไม่มีตัว key · ถ้าเคย login แบบ OAuth จะมี token ห้ามแชร์) | บท 33 |
| `hermes-data\SOUL.md` | `/opt/data/SOUL.md` | 6 | ตัวตนของ Hermes หน้าแรกของ system prompt | บท 35 |
| `hermes-data\state.db` | `/opt/data/state.db` | อ่าน 4, 6 · เขียน 6, 10 | system_prompts, messages, session_model_usage | บท 32, 35, 36 |
| `hermes-data\logs\agent.log` | `/opt/data/logs/agent.log` | 5-10 | บรรทัด conversation turn, API call #, Turn ended | บท 24, 36 |
| `hermes-data\sessions\request_dump_*.json` | `/opt/data/sessions/` | 8 (เฉพาะตอนเปิด dump) | สำเนาคำขอทั้งก้อน (key ถูกปิด) | บท 32, 36 |

## 5. phase 3 ทั้ง 7 บท ให้ชิ้นไหนของเส้นทาง

| บท | เรื่อง | ให้อะไร | สถานี |
|---|---|---|---|
| 30 | แผนที่โค้ดทั้ง repo | แผนที่ 8 ชั้น: ทุกสถานีในหน้านี้อยู่ในชั้นไหนของ repo และหา path:line เองได้ | ทุกสถานี |
| 31 | จากคำสั่ง hermes ถึง agent loop | client กับ gateway คนละ process และเส้นทางถึง run_conversation() | สถานี 1, 5 |
| 32 | รูปแบบ message JSON | แบบของร้าน (OpenAI) กับแบบของ Anthropic และตัวแปลงไป-กลับ | สถานี 4, 8, 9 |
| 33 | provider และ auth | บันได provider, credential pool, auth.json และ header | สถานี 3, 9 |
| 34 | config.yaml และลำดับค่า | ชั้นค่า 4 ชั้นและสะพาน terminal.* | สถานี 2 |
| 35 | การประกอบ prompt และ SOUL.md | system prompt 3 ชั้นและสำเนาใน state.db | สถานี 6 |
| 36 | context compression และ caching | เส้นย่อ, สรุปช่วงกลาง และป้าย cache 4 อัน | สถานี 7, 8, 10 |

## 6. จำ 3 ข้อนี้ก็พอ

1. **คำขอหนึ่งข้อ = แฟ้มที่ประกอบใหม่ทั้งก้อน** จากค่าตั้ง (บท 34) + provider (บท 33) + ประวัติ (บท 32) + system prompt (บท 35) ทุกชิ้นอ่านจากไฟล์ใน `hermes-data` บนไดรฟ์ D: ของคุณ
2. **ข้างในพูดภาษาเดียว ขาออกค่อยแปล** แฟ้มอยู่ในแบบ OpenAI ตลอด แปลงเป็นแบบของ Anthropic ทุกรอบก่อนส่ง และแปลงกลับทันทีที่คำตอบมาถึง
3. **แฟ้มหนาขึ้นทุก turn จึงมีสองตัวช่วย** ตัวย่อ (ย่อช่วงกลางเมื่อเกินเส้น) กับป้าย cache (ส่วนต้นที่เหมือนเดิมอ่านถูกกว่า) ดูผลได้ใน `agent.log`

ต่อไป phase 4 (บท 40 ขึ้นไป) จะเปิดชั้น tools: tool registry และ schema ที่อยู่บนสุดของแฟ้ม, การรัน tool ในสถานี 9 และ sandbox

## 7. เช็กความเข้าใจ

- [ ] เล่นภาพเดียวจบจนครบ 13 ขั้น และเล่า 10 สถานีด้วยคำพูดตัวเองได้
- [ ] วาดแฟ้ม 1 คำขอได้ว่ามีชั้นอะไรบ้าง และป้าย cache อยู่ตรงไหน
- [ ] บอกได้ว่าสถานีไหนอ่านไฟล์ไหนใน hermes-data
- [ ] อธิบายได้ว่า turn แรกกับ turn ถัดไปในห้องเดิมต่างกันยังไง

### Quiz

1. process ไหนเรียก Claude และเขียน `state.db`
   - ◻️ `hermes chat` ที่คุณพิมพ์
   - ✅ gateway (ใน thread ของมัน)
   - ◻️ Docker Desktop
   - ◻️ VS Code
   - เฉลย: สถานี 1 และ 5 · `hermes_cli/gateway_agent.py:5` เขียนว่า CLI process never builds an agent และ never writes state.db (บท 31)

2. ใส่ `terminal.timeout` ทั้งใน `.env` (60) และ `config.yaml` (180) terminal tool ใช้ค่าไหน
   - ◻️ 60 เพราะ .env มาทีหลัง
   - ✅ 180 เพราะสะพาน terminal.* ทำงานคนสุดท้าย
   - ◻️ 111 จาก compose
   - ◻️ ค่าตั้งต้นในโค้ดเสมอ
   - เฉลย: สถานี 2 · `_reapply_terminal_config_bridge()` ถูกเรียกท้าย `load_hermes_dotenv()` (บท 34)

3. แก้ `SOUL.md` แล้วถามต่อในห้องเดิม ทำไมยังไม่เห็นผล
   - ◻️ ต้อง restart Docker Desktop
   - ✅ ห้องเดิมใช้สำเนา system prompt ที่เก็บไว้ใน state.db
   - ◻️ SOUL.md ถูก cache ที่ Anthropic ตลอดไป
   - ◻️ ต้องแก้ใน config.yaml
   - เฉลย: สถานี 6 · `_restore_or_build_system_prompt()` ใช้สำเนาเดิมของ session (บท 35)

4. ข้อมูลในแฟ้มเป็นรูปแบบไหนตอนอยู่ข้างใน Hermes และตอนส่งไป Claude
   - ◻️ Anthropic ทั้งสองที่
   - ✅ แบบ OpenAI ข้างใน แปลงเป็น Anthropic ทุกรอบก่อนส่ง
   - ◻️ แบบ OpenAI ทั้งสองที่
   - ◻️ YAML
   - เฉลย: สถานี 4 และ 8 · `convert_messages_to_anthropic()` แปลงทั้งแฟ้มใหม่ทุกรอบ (บท 32)

5. `cache=10211/10419 (98%)` ใน log รอบ 2 หมายความว่าอะไร
   - ◻️ แฟ้มถูกย่อไป 98%
   - ✅ ส่วนต้นของคำขอ 10,211 จาก 10,419 token อ่านจาก cache
   - ◻️ Claude ตอบ 98% ถูก
   - ◻️ ใช้ key ไปแล้ว 98%
   - เฉลย: สถานี 10 · `agent/turn_usage.py:280` ต่อท้าย `cache=อ่าน/ทั้งหมด` (บท 36) · การย่อเป็นอีกเรื่องที่สถานี 7

## ขั้นตอน GitHub ท้ายบท

เหมือนทุกบท (บท 09): `gh pr view <เลข>` → `gh pr checkout <เลข>` → เปิดเว็บใน Docker ที่ http://127.0.0.1:8080/lessons/37-agent-core-journey.html → `gh pr merge <เลข>` → `git switch main` → `git pull` → `git submodule update --init` → ติด tag `lesson-37`

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 8. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| agent core (แกนของ agent) | ส่วนที่ทำงานหนึ่ง turn: gateway (`gateway/`, `hermes_cli/`) อ่านค่าตั้ง หา provider ดึงประวัติ แล้ว agent loop (`agent/`) ประกอบ system prompt ย่อแฟ้มถ้ายาวเกิน แปลงคำขอ เรียก model และจดผล ทั้งหมดรันใน process ของ gateway ไม่ใช่ใน `hermes chat` | เหมือนครัวหลังร้าน ลูกค้าไม่เห็น แต่ทุกจานผ่านมือเชฟในครัวนี้ |
| การประกอบคำขอ (request assembly) | การเอา tools + system prompt + ประวัติ + คำถามใหม่มาเรียงเป็นคำขอหนึ่งก้อนแล้วแปลงเป็นรูปแบบของ provider ทำใหม่ทั้งก้อนทุกครั้งที่เรียก model เพราะ model จำอะไรไม่ได้ | เหมือนเย็บแฟ้มใหม่ทั้งเล่มทุกครั้งก่อนโทรหาที่ปรึกษา เพราะที่ปรึกษาไม่เก็บแฟ้มเก่าไว้ |
| ส่วนต้นของคำขอ (prompt prefix) | ช่วงตั้งแต่ต้นคำขอ (tools → system → ข้อความเก่า) จนถึงป้าย `cache_control` ถ้าช่วงนี้เหมือนคำขอก่อนหน้าทุกตัวอักษรและยังไม่หมดอายุ Anthropic อ่านจาก cache ได้ แก้ตัวอักษรเดียวในช่วงนี้ cache ก็ใช้ไม่ได้ | เหมือนหน้าแรก ๆ ของแฟ้มที่ถ่ายเอกสารเหมือนเดิมทุกครั้ง ที่ปรึกษาจำได้ว่าเคยอ่านแล้ว อ่านแค่หน้าใหม่ |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [agent loop (run_conversation())](27-prompt-journey.md) (บท 27) · [turn (หนึ่งรอบถาม-ตอบ)](27-prompt-journey.md) (บท 27) · [client กับ gateway](23-first-chat.md) (บท 23) · [ชั้นของค่าตั้ง (config layers)](34-config-order.md) (บท 34) · [runtime provider (provider ที่ใช้จริงตอนรัน)](33-provider-auth.md) (บท 33) · [3 ชั้นของ system prompt (stable / context / volatile)](35-prompt-soul.md) (บท 35) · [รูปแบบ message (OpenAI vs Anthropic)](32-message-json.md) (บท 32) · [context compression (การย่อบทสนทนา)](36-compression.md) (บท 36) · [ป้าย cache_control (cache breakpoint) และ TTL 5m / 1h](36-compression.md) (บท 36) · [cache write / cache read (ใน usage)](36-compression.md) (บท 36)
<!-- glossary:end -->
