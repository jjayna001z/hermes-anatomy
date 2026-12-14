# บท 33: provider และ auth

- Phase 3: Agent core · anatomy: `providers`, `config` · shell: [CMD] (บางคำสั่งรันใน container ผ่าน `docker compose exec`)
- issue #70 · PR #72 · หน้าเว็บ `site/lessons/33-provider-auth.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-14) กับ image v0.23.6 ด้วย **key ปลอม** · ขั้นที่ 4-11 ใช้ hermes-data ทดลองที่ไม่มี `ANTHROPIC_BASE_URL` ให้เหมือนเครื่องผู้เรียน · **ขั้นที่ 12 เรียก Claude จริง 1 ครั้ง**
> **ไฟล์ที่สร้างเอง:** `hermes-docker\lab33\provider.py` · **ไม่มีกล่องไหนพิมพ์ค่า key**
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** ก่อนโทรหา Claude ทุก turn Hermes ไล่ **บันได provider** (`resolve_runtime_provider()`) โดยอ่าน `config.yaml` (ใช้ใคร) กับ `.env` (key) แล้วหยุดที่ขั้น **credential pool** ซึ่งจดแถวของ key ไว้ใน `auth.json` (ไม่มีตัว key) ได้ runtime dict ที่บอก provider / api_mode / base_url / key จากนั้น `_auth_style()` ดูชนิดของ key แล้วเลือก header: key จาก Console → `x-api-key` · ถ้าไม่มี key บันไดจะหยุดพร้อม error ก่อนออกเน็ต

เส้นทางย่อ: คุณ → config.yaml + .env → บันได provider → credential pool ⇄ auth.json → _auth_style → api.anthropic.com

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** ก่อนโทรหาที่ปรึกษา ร้านต้องรู้ว่าจะโทรหาบริษัทไหน (provider) กรอกแบบฟอร์มแบบไหน (api_mode) และแสดงบัตรสมาชิกใบไหนทางช่องไหน (key + header)

1. **สถานี 1 · คุณเริ่ม turn:** hermes chat (หรือ provider.py ของเรา) ต้องรู้ก่อนว่าจะคุยกับใครและใช้ key อะไร · *ร้านอาหาร:* ลูกค้าสั่งอาหาร ร้านต้องเลือกว่าจะโทรหาที่ปรึกษาเจ้าไหน
2. **สถานี 2 · อ่าน .env:** load_hermes_dotenv() อ่าน /opt/data/.env เข้า os.environ · key อยู่ที่นี่ที่เดียว · *ร้านอาหาร:* เปิดตู้เซฟหยิบบัตรสมาชิก
3. **สถานี 3 · อ่าน config.yaml:** model.provider บอกว่าขอใช้ provider ไหน · *ร้านอาหาร:* ดูกระดานเมนูว่าวันนี้ใช้ที่ปรึกษาเจ้าไหน
4. **สถานี 4 · ไล่บันได provider:** ขั้นแรกที่ตอบได้ชนะ · shortcut ✗ custom ✗ local ✗ explicit ✗ แล้วถึงขั้น pool · *ร้านอาหาร:* ผู้จัดการเช็กรายการทีละข้อจนเจอข้อที่ใช้ได้
5. **สถานี 5 · ขั้น credential pool:** load_pool() สร้างแถวจาก ANTHROPIC_API_KEY ใน env ให้เอง แล้วเลือกแถวนั้น · *ร้านอาหาร:* หยิบบัตรใบที่ลงทะเบียนไว้
6. **สถานี 6 · จดลง auth.json:** ทุกครั้งที่เลือก request_count +1 · ไฟล์มี secret_fingerprint ไม่มีตัว key · *ร้านอาหาร:* สมุดทะเบียนจดเลขท้ายบัตรและจำนวนครั้งที่หยิบ
7. **สถานี 7 · runtime dict → เลือก header:** ได้ provider / api_mode / base_url / key แล้ว _auth_style() ดูหัว key: sk-ant-api → x-api-key · *ร้านอาหาร:* บัตรสมาชิกแบบนี้ต้องแตะที่ช่องนี้
8. **สถานี 8 · ส่งคำขอของบท 32 ออกไป:** SDK ตัด /v1 ท้าย base_url แล้วต่อ /v1/messages พร้อม header ที่เลือก · *ร้านอาหาร:* โทรออกพร้อมแสดงบัตร
9. **สถานี 9 · ถ้าไม่มี key: หยุดก่อนออกเน็ต:** --provider deepseek แต่ไม่มี DEEPSEEK_API_KEY บันไดตกถึงขั้นท้ายแล้ว raise AuthError · *ร้านอาหาร:* ไม่มีบัตรของเจ้านี้ ก็ไม่โทร บอกลูกค้าว่าขาดอะไร

### สถานีทีละสถานี

1. **คุณเริ่ม turn (หรือรัน provider.py)**
   - โปรแกรมทำอะไร: ทุก turn ก่อนเรียก model agent ต้องได้ runtime (provider, api_mode, base_url, key) · บทนี้เรียกบันไดตัวเดียวกันตรง ๆ ด้วย `provider.py` โดยไม่ส่งอะไรออกเน็ต
   - 🍜 ในร้านอาหาร: ลูกค้าสั่งอาหาร ก่อนโทรหาที่ปรึกษาร้านต้องตอบ 3 ข้อ: โทรหาใคร กรอกแบบฟอร์มแบบไหน แสดงบัตรใบไหน
   - เห็นได้ที่: Hands-on ขั้นที่ 10 · โค้ด: `hermes_cli/runtime_provider.py:1268`
   - ของที่ถืออยู่ในมือ:

   ```text
   docker compose exec -T -u hermes hermes python3 - < lab33\provider.py
   ```
2. **.env: ที่เก็บ key ที่เดียว**
   - โปรแกรมทำอะไร: `load_hermes_dotenv()` อ่าน `/opt/data/.env` (= `hermes-data\.env`) เข้า environment · บทนี้ดูแค่ชื่อตัวแปรด้วย `grep -o` ไม่ให้ค่า key ขึ้นจอ
   - 🍜 ในร้านอาหาร: ตู้เซฟเก็บบัตรสมาชิกตัวจริง
   - เห็นได้ที่: Hands-on ขั้นที่ 5 · โค้ด: `hermes_cli/env_loader.py:986`
   - ของที่ถืออยู่ในมือ:

   ```text
   ANTHROPIC_API_KEY=
   ```
3. **config.yaml: ขอใช้ provider ไหน**
   - โปรแกรมทำอะไร: `model.provider` ใน `hermes-data\config.yaml` (ตั้งตอน wizard บท 22) คือ provider ที่ขอ · `--provider` ในคำสั่งทับค่านี้ได้เฉพาะครั้งนั้น
   - 🍜 ในร้านอาหาร: กระดานเมนูเขียนว่าวันนี้ใช้ที่ปรึกษาเจ้าไหน
   - เห็นได้ที่: Hands-on ขั้นที่ 4 · โค้ด: `hermes_cli/auth.py:1611`
   - ของที่ถืออยู่ในมือ:

   ```text
   default: claude-sonnet-5-5
   provider: anthropic
   ```
4. **บันได provider: ขั้นแรกที่ตอบได้ชนะ**
   - โปรแกรมทำอะไร: `_ladder_rungs()` ไล่ทีละขั้น: provider ที่ปิด → shortcut → custom → local endpoint → `--api-key` ที่ใส่ตรง → **credential pool** → env/OAuth → fallback · ขั้นไหนตอบได้ก็คืนผลทันที
   - 🍜 ในร้านอาหาร: ผู้จัดการเช็กรายการทีละข้อ ข้อแรกที่ใช้ได้คือคำตอบ
   - เห็นได้ที่: หัวข้อ 2.2 · โค้ด: `hermes_cli/runtime_provider.py:1335`
   - ของที่ถืออยู่ในมือ:

   ```text
   shortcut ✗ · custom ✗ · local ✗ · explicit ✗ · pool ✓
   ```
5. **credential pool: เครื่องคุณหยุดที่ขั้นนี้**
   - โปรแกรมทำอะไร: `load_pool()` สร้างแถวจาก `ANTHROPIC_API_KEY` ใน env ให้เอง (`_seed_from_env()`) แล้วเลือกแถวนั้น ช่อง `source` จึงเป็น `env:ANTHROPIC_API_KEY`
   - 🍜 ในร้านอาหาร: หยิบบัตรใบที่ลงทะเบียนไว้ในสมุด
   - เห็นได้ที่: Hands-on ขั้นที่ 6 (`hermes auth list`) · โค้ด: `hermes_cli/runtime_provider.py:814` · `agent/credential_pool.py:2686`
   - ของที่ถืออยู่ในมือ:

   ```text
   anthropic (1 credentials):
     #1  ANTHROPIC_API_KEY    api_key id=3b53f6 priority=0 env:ANTHROPIC_API_KEY ←
   ```
6. **auth.json: ทะเบียนบัตร ไม่ใช่ตัวบัตร**
   - โปรแกรมทำอะไร: `hermes-data\auth.json` ช่อง `credential_pool` จดที่มา, base_url, `secret_fingerprint` และ `request_count` ซึ่งนับ**การเลือก** ไม่ใช่จำนวนคำขอที่ส่ง (provider.py ไม่ส่งอะไรก็ +1)
   - 🍜 ในร้านอาหาร: สมุดทะเบียนจดเลขท้ายบัตรและจำนวนครั้งที่หยิบบัตร
   - เห็นได้ที่: Hands-on ขั้นที่ 7 และ 11 · โค้ด: `agent/credential_pool_selection.py:394`
   - ของที่ถืออยู่ในมือ:

   ```text
   8:        "label": "ANTHROPIC_API_KEY",
   11:        "source": "env:ANTHROPIC_API_KEY",
   18:        "base_url": "https://api.anthropic.com",
   19:        "request_count": 2,
   ```
7. **_auth_style: ชนิดของ key ตัดสิน header**
   - โปรแกรมทำอะไร: runtime dict มาถึง `build_anthropic_client()` · `_auth_style()` ดู key: `sk-ant-api…` → SDK `api_key=` → header `x-api-key` · OAuth `sk-ant-oat…` → `auth_token=` → `Authorization: Bearer`
   - 🍜 ในร้านอาหาร: บัตรสมาชิกแตะช่องหนึ่ง บัตรแขกแสดงอีกช่อง
   - เห็นได้ที่: ผล provider.py ขั้นที่ 10 · โค้ด: `agent/anthropic_adapter.py:510` · `agent/anthropic_adapter.py:553`
   - ของที่ถืออยู่ในมือ:

   ```text
   provider  : anthropic
   api_mode  : anthropic_messages
   base_url  : https://api.anthropic.com
   source    : env:ANTHROPIC_API_KEY
   api_key   : sk-ant-api…0000  (ยาว 60 ตัว)
   auth      : api_key  →  header x-api-key: <key>
   ```
8. **คำขอออกไป api.anthropic.com**
   - โปรแกรมทำอะไร: SDK ตัด `/v1` ท้าย base_url แล้วเติม `/v1/messages` · body คือคำขอของบท 32 · header มี key ตามที่เลือก
   - 🍜 ในร้านอาหาร: โทรออกพร้อมแสดงบัตรทางช่องที่ถูก
   - เห็นได้ที่: ผล provider.py ขั้นที่ 10 · ขั้นที่ 12 ถามจริง 1 ครั้ง · โค้ด: `agent/anthropic_adapter.py:429`
   - ของที่ถืออยู่ในมือ:

   ```text
   endpoint  : https://api.anthropic.com/v1/messages
   ```
9. **ไม่มี key: บันไดหยุดก่อนออกเน็ต**
   - โปรแกรมทำอะไร: `--provider deepseek` แต่ไม่มี `DEEPSEEK_API_KEY` · บันไดตกถึง `_api_key_provider_runtime()` แล้ว raise `AuthError` · ไม่มีคำขอไป DeepSeek
   - 🍜 ในร้านอาหาร: ไม่มีบัตรของเจ้านี้ ร้านก็ไม่โทร บอกลูกค้าตรง ๆ ว่าขาดบัตรอะไร
   - เห็นได้ที่: Hands-on ขั้นที่ 14 · โค้ด: `hermes_cli/runtime_provider.py:1131`
   - ของที่ถืออยู่ในมือ:

   ```text
   Query: hi
   No usable credentials found for provider 'deepseek'. Set DEEPSEEK_API_KEY.
   ```

## 1. เป้าหมาย

- รู้ว่า Hermes ตอบ "คุยกับใคร / ภาษาอะไร / แสดงบัตรยังไง" จาก `config.yaml`, `.env`, `auth.json`
- อ่านบันได `resolve_runtime_provider()` และรู้ว่าเครื่องตัวเองหยุดที่ขั้นไหน
- เข้าใจ credential pool ใน `auth.json` (ไม่มีค่า key ของแถวจาก env, `request_count` นับการเลือก)
- แยก API key (`x-api-key`) กับ OAuth token (`Authorization: Bearer`) และความเสี่ยงของ `base_url`

## 1.1 ความรู้ที่ต้องมีก่อน

บท 12 (.env ของ compose) · บท 22 (wizard, `hermes-data\.env`, `config.yaml` model.*) · บท 30-31 (`python3 - < ไฟล์`, agent อยู่ใน gateway) · บท 32 (`api_mode` = ตัวแปลง, `-u hermes`, request dump)


## 2. เข้าใจก่อนลงมือ
### 2.1 สามคำถามก่อนส่งคำขอ และไฟล์ที่ตอบ

| คำถาม | ช่องใน runtime dict | ได้จากไหน (เครื่องคุณ) | ลับไหม |
|---|---|---|---|
| คุยกับใคร | `provider`, `base_url` | `config.yaml` `model.provider: anthropic` · base_url ค่าตั้งต้นของแถว anthropic ใน `_REGISTRY_ROWS` (`hermes_cli/auth.py:210`) = `https://api.anthropic.com` | ไม่ลับ |
| พูดภาษาอะไร | `api_mode` | provider anthropic → `anthropic_messages` (ตัวแปลงของบท 32) · provider แบบ OpenAI → `chat_completions` | ไม่ลับ |
| แสดงบัตรยังไง | `api_key`, `source` | ค่า key: `.env` `ANTHROPIC_API_KEY` · ทะเบียน: `auth.json` `credential_pool.anthropic[]` · header: `_auth_style()` | **ลับ** (เฉพาะค่า key) |

### 2.2 บันได provider (resolve_runtime_provider)
docstring ของ `resolve_runtime_provider()` (`hermes_cli/runtime_provider.py:1268`) บอกลำดับขั้นไว้เอง ("order is behavior — each rung returns or raises, else falls to the next") ตัวที่ไล่จริงคือ generator `_ladder_rungs()` (`:1335`):
```text
resolve_runtime_provider()                         hermes_cli/runtime_provider.py:1268
├ resolve_requested_provider()   config.yaml model.provider (หรือ --provider)   :578
├ ขั้น 1  provider ที่ปิดไว้ (providers.<name>.enabled: false) → error   _raise_if_provider_disabled
├ ขั้น 2  shortcut (moa, anthropic@azure, vertex ...)     _resolve_requested_shortcuts  :1206
├ ขั้น 3  custom provider ที่ตั้งชื่อไว้                     _named_custom_rung            :1251
├ ขั้น 4  local endpoint (Ollama ฯลฯ ใน config base_url)   _local_endpoint_bypass        :1231
├ resolve_provider()  → "anthropic"                        hermes_cli/auth.py:1611
├ ขั้น 5  --api-key / --base-url ที่ใส่ตรง                  _resolve_explicit_runtime     :932
├ ขั้น 6  ★ credential pool                                _resolve_from_pool            :814   ← เครื่องคุณหยุดที่นี่
├ ขั้น 7  OAuth ของ provider อื่น (nous/codex/xai/qwen) → env ของ anthropic  _anthropic_env_runtime  :1091
│         (resolve_anthropic_token: ANTHROPIC_TOKEN → CLAUDE_CODE_OAUTH_TOKEN → ANTHROPIC_API_KEY → ...)
│                                                          agent/anthropic_credentials.py:703
├         provider แบบ api_key อื่น (deepseek ...)          _api_key_provider_runtime     :1110  → AuthError :1131
└ ขั้น 8  OpenRouter / custom fallback                     _openrouter_fallback          :1263
(ขั้น 9 ของ docstring = overlay `model.openai_runtime` สำหรับ openai/codex ไม่เกี่ยวกับเครื่องเรา)
```
เครื่องคุณหยุดที่ขั้น pool เพราะ Hermes สร้างแถว pool จาก `ANTHROPIC_API_KEY` ใน env ให้อัตโนมัติ (`_seed_from_env()` `agent/credential_pool.py:2686`) ช่อง `source` จึงเป็น `env:ANTHROPIC_API_KEY` · pool จะว่างเฉพาะเมื่อไม่มี key ใน env (`load_pool()` seed จาก `ANTHROPIC_TOKEN` / `CLAUDE_CODE_OAUTH_TOKEN` / `ANTHROPIC_API_KEY` ทุกครั้ง) กรณีนั้นขั้น 7 จะไปหา token ของ Claude Code แทน

### 2.3 key สองชนิด สอง header

|  | API key (Anthropic Console) | OAuth token (Claude subscription) |
|---|---|---|
| หน้าตา | `sk-ant-api03-…` | `sk-ant-oat01-…` (ได้จาก `hermes auth add anthropic` หรือ `claude setup-token`) |
| ตัวจำแนก | `_is_oauth_token()` `agent/anthropic_credentials.py:62`: `sk-ant-api*` / `sk-ant-usr*` / `sk-ant-svc*` / `sk-ant-admin*` = API key · `sk-ant-*` อื่น, `eyJ…` (JWT), `cc-…` = OAuth · อย่างอื่น = API key |
| ใส่ใน SDK | `api_key=` | `auth_token=` (`agent/anthropic_adapter.py:553`) |
| header บนสาย | `x-api-key: …` | `Authorization: Bearer …` + user-agent แบบ Claude Code |
| จ่ายเงิน | ตาม token ที่ใช้ | ตามแพ็กเกจ subscription |
ข้อสังเกตจากบท 32: ไฟล์ request dump เขียน header เป็น `Authorization: Bearer` เสมอ (`agent/agent_runtime_helpers.py:1092`) จึงใช้ดูชนิดของ header จริงไม่ได้ ต้องดูจาก `_auth_style()` แบบ provider.py

### 2.4 base_url คือที่ที่ key ของคุณถูกส่งไป
ถ้าตั้ง `ANTHROPIC_BASE_URL` ใน .env หรือ `model.base_url` ใน config.yaml ทุกคำขอ**พร้อม key** จะไปที่อยู่นั้นแทน `api.anthropic.com` · cloud ของคอร์สนี้ใช้ช่องนี้ชี้ไป mock server (key ปลอม) · Hermes กันไว้ชั้นหนึ่ง: `model.base_url` ที่ไม่ใช่โดเมนของ Anthropic/Claude/Azure และไม่ลงท้ายแบบ Anthropic-compatible จะถูกเมินสำหรับ provider anthropic (`_anthropic_base_url_override_ok()` `hermes_cli/runtime_provider.py:409`) · ข้อควรจำ: **อย่าใส่ base_url ที่ไม่รู้จัก**


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/33-provider-auth.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b27`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **hermes-data\config.yaml (model.*) → resolve_runtime_provider() (บันได provider)** (อ่าน model.provider / base_url): `_get_model_config()` `hermes_cli/runtime_provider.py:550`
   - ▶ ข้อมูลเข้า:
      ```text
      config.yaml
      ```
   - ◀ ข้อมูลออก:
      ```text
      provider ที่ขอ = anthropic
      ```
2. **hermes-data\.env ↔ /opt/data/.env → resolve_runtime_provider() (บันได provider)** (env หลัง load_hermes_dotenv()): `hermes_cli/env_loader.py:986`
   - ▶ ข้อมูลเข้า:
      ```text
      .env
      ```
   - ◀ ข้อมูลออก:
      ```text
      os.environ มี key
      ```
3. **resolve_runtime_provider() (บันได provider) → credential pool (load_pool / select)** (ไล่บันได ถึงขั้น pool): บันไดมีหลายขั้นเรียงตามความเฉพาะเจาะจง ขั้นแรกที่ให้คำตอบได้ชนะ · *เปรียบเทียบ:* ผู้จัดการจัดซื้อเช็กทีละข้อ
   - ▶ ข้อมูลเข้า:
      ```text
      requested = anthropic
      ```
   - ◀ ข้อมูลออก:
      ```text
      ถึงขั้น credential pool
      ```
4. **credential pool (load_pool / select) → hermes-data\auth.json (credential_pool)** (load_pool + seed จาก env + เลือก): `agent/credential_pool.py:2803`, `:2686` · นับ `agent/credential_pool_selection.py:394`
   - ▶ ข้อมูลเข้า:
      ```text
      auth.json + env
      ```
   - ◀ ข้อมูลออก:
      ```text
      แถวที่ถูกเลือก (request_count +1)
      ```
5. **credential pool (load_pool / select) → _auth_style() → header** (runtime dict): `_resolve_runtime_from_pool_entry()` `:671` → `_runtime()` `:362`
   - ▶ ข้อมูลเข้า:
      ```text
      แถวที่ถูกเลือก
      ```
   - ◀ ข้อมูลออก:
      ```text
      runtime dict
      ```
6. **_auth_style() → header → Anthropic SDK client** (เลือกวิธีแนบ key): ชนิดของ key ตัดสินว่า header ชื่ออะไร key จาก Console ใช้ x-api-key ส่วน token จาก subscription ใช้ Bearer · *เปรียบเทียบ:* บัตรพนักงานแตะช่องหนึ่ง บัตรแขกแสดงอีกช่อง
   - ▶ ข้อมูลเข้า:
      ```text
      api_key + base_url
      ```
   - ◀ ข้อมูลออก:
      ```text
      client ของ SDK พร้อม header
      ```
7. **Anthropic SDK client → api.anthropic.com/v1/messages** (POST /v1/messages): base_url ตัด `/v1` แล้ว SDK เติม `/v1/messages` (`agent/anthropic_adapter.py:429`)
   - ▶ ข้อมูลเข้า:
      ```text
      คำขอของบท 32
      ```
   - ◀ ข้อมูลออก:
      ```text
      HTTP request ที่มี x-api-key
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `model.provider` | string | provider ที่ขอ: `anthropic` / `auto` / ... | wizard บท 22 | `resolve_requested_provider()` | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| `model.base_url` | string (ไม่บังคับ) | ที่อยู่ API ที่ตั้งเอง (ถ้าไม่มีใช้ค่าตั้งต้นของ provider) | คุณ / wizard | `_anthropic_cfg_base_url()` `:420` | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| `ANTHROPIC_API_KEY` | string **ลับ** | key จาก Anthropic Console | wizard บท 22 | `load_hermes_dotenv()`, `_seed_from_env()` | `/opt/data/.env` | `hermes-data\.env` |
| `credential_pool.<provider>[]` | list ของ object | `id`, `label`, `auth_type`, `priority`, `source`, `last_status`/`last_error_*`, `base_url`, `request_count`, `secret_fingerprint` | credential pool (`agent/credential_pool.py`) | `hermes auth list`, บันไดขั้น 6 | `/opt/data/auth.json` | `hermes-data\auth.json` |
| `request_count` | int | ครั้งที่แถวนี้**ถูกเลือก** (ไม่ใช่จำนวน API call) ใช้กับกลยุทธ์ `least_used` | `agent/credential_pool_selection.py:394` | `_strategy_pick()` | `/opt/data/auth.json` | `hermes-data\auth.json` |
| runtime dict | dict ในหน่วยความจำ | `provider`, `api_mode`, `base_url`, `api_key`, `source`, `requested_provider` (+ `credential_pool`) | `_runtime()` `hermes_cli/runtime_provider.py:362` | agent (สร้าง client), provider.py | - | - |
| header `x-api-key` / `Authorization` | HTTP header | วิธีแนบ key ตามชนิด | Anthropic SDK (ตาม `_auth_style()`) | Anthropic API | - | - |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `hermes_cli/runtime_provider.py:1268`, `:1335`, `:814`, `:671`, `:362`, `:1091`, `:1131`, `:409`
- `hermes_cli/auth.py:175`, `:210`, `:1611`, `hermes_cli/env_loader.py:986`
- `agent/credential_pool.py:2686`, `:2803`, `agent/credential_pool_selection.py:394`
- `agent/anthropic_credentials.py:62`, `:703`
- `agent/anthropic_adapter.py:429`, `:510`, `:530`, `:553`
- docs `website/docs/user-guide/features/credential-pools.md:157` (ตรงกับโค้ด)

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว · กล่อง 1-14 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `lab33\provider.py` · **กล่อง 12 เรียก Claude จริง 1 ครั้ง** · ต้องทำบท 22 (wizard, .env) และบท 32 (api_mode, ตัวแปลง) ก่อน

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องจนถึงขั้นที่ 15 ทำกับ Hermes ตัวจริง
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

1. **ทำไปเพื่ออะไร:** ให้ `→`, `…`, `←` และภาษาไทยในผลแสดงถูก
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
4. **อธิบาย:** บท 11 · ถ้าบท 32 ยังค้างแผ่นใส `compose.dump.yaml` คำสั่งนี้ถอดออกให้ · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** `Running` หรือ `Started` (ถ้าบท 32 ค้างแผ่นใสจะเห็น `Recreated` ก่อน `Started` แล้วรอราว 30 วินาที)
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรงกับ compose.yaml อยู่แล้ว): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: ดูว่าตั้งไว้ใช้ provider อะไร 📋

1. **ทำไปเพื่ออะไร:** ข้อมูลชิ้นแรกที่บันได provider อ่าน: `model.provider` ใน config.yaml (ไม่ลับ)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get model
   ```
4. **อธิบาย:** `docker compose exec hermes hermes ...` = รันคำสั่ง hermes ใน container ที่วิ่งอยู่ ผ่าน shim ที่สลับเป็น user hermes (บท 22) · `config get model` = พิมพ์ทั้งหมวด `model:` ของ `/opt/data/config.yaml` · `provider: anthropic` มาจาก wizard บท 22 · ถ้ามี `base_url:` แปลว่าตั้งที่อยู่เองไว้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** อย่างน้อย 2 บรรทัดนี้ (อาจมีบรรทัดอื่นในหมวด model) (ผลจริงจาก cloud ด้วย hermes-data ทดลองที่ตั้งแค่ `ANTHROPIC_API_KEY` ปลอม ไม่มี `ANTHROPIC_BASE_URL` ให้เหมือนเครื่องคุณ · id, ตัวเลข และความยาว key ของคุณต่างไป)
   ```text
   default: claude-sonnet-5-5
   provider: anthropic
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `provider: auto` = ยังไม่ได้เลือกในบท 22 Hermes จะเดาเองจาก key ที่มี (บันไดขั้น 5)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes (CLI ใน container, user hermes) → hermes-data\config.yaml (model.*)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes (CLI ใน container, user hermes)** (shim สลับเป็น hermes): บท 22
   - ④ **hermes (CLI ใน container, user hermes) → hermes-data\config.yaml (model.*)** (อ่านหมวด model): hermes (CLI ใน container, user hermes) → hermes-data\config.yaml (model.*)
   - ⑤ **hermes-data\config.yaml (model.*) → CMD (cmd.exe)** (ผลกลับมาที่จอ): hermes-data\config.yaml (model.*) → CMD (cmd.exe)

#### ขั้นที่ 5: ดูว่า .env มี key ชื่ออะไรบ้าง (ไม่โชว์ค่า) 📋

1. **ทำไปเพื่ออะไร:** ข้อมูลชิ้นที่สอง: key อยู่ในตัวแปรชื่ออะไร โดยไม่ให้ค่า key ขึ้นจอ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes sh -c "grep -o '^ANTHROPIC_[A-Z_]*=' /opt/data/.env"
   ```
4. **อธิบาย:** `sh -c "..."` = ให้ shell ใน container รันข้อความในเครื่องหมายคำพูดคู่ (บท 31) · ข้างในใช้ `'...'` (คำพูดเดี่ยว) ได้ เพราะ CMD สนใจแค่ `"` · `grep -o` = พิมพ์**เฉพาะส่วนที่ตรง**รูปแบบ ไม่ใช่ทั้งบรรทัด · `^ANTHROPIC_[A-Z_]*=` = ขึ้นต้นบรรทัดด้วย `ANTHROPIC_` ตามด้วยตัวพิมพ์ใหญ่หรือ `_` แล้วจบที่ `=` → ได้แค่ชื่อตัวแปร ค่าหลัง `=` ไม่ถูกพิมพ์ · รันเป็น root (ไม่ใช่คำสั่ง hermes) แต่แค่อ่าน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** อย่างน้อย 1 บรรทัด **ห้ามแก้คำสั่งให้พิมพ์ทั้งบรรทัด** · ถ้ามี `ANTHROPIC_BASE_URL=` แปลว่า key ถูกส่งไปที่อื่นที่ไม่ใช่ api.anthropic.com (ดูหัวข้อ 2.4) (ผลจริงจาก cloud ด้วย hermes-data ทดลองที่ตั้งแค่ `ANTHROPIC_API_KEY` ปลอม ไม่มี `ANTHROPIC_BASE_URL` ให้เหมือนเครื่องคุณ · id, ตัวเลข และความยาว key ของคุณต่างไป)
   ```text
   ANTHROPIC_API_KEY=
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีอะไรขึ้น = ไม่มีตัวแปรชื่อขึ้นต้น `ANTHROPIC_` (ใช้ provider อื่น หรือยังไม่ทำบท 22) · ขึ้นค่า key ด้วย = ลืม `-o` **อย่าแปะ** ปิดหน้าต่างแล้วพิมพ์ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → sh -c grep -o → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` → project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → sh -c grep -o** (เริ่ม process เป็น root): ไม่ใช่คำสั่ง `hermes` จึงไม่ผ่าน shim (บท 22)
   - ④ **sh -c grep -o → hermes-data\.env ↔ /opt/data/.env** (หาเฉพาะชื่อตัวแปร): เราอยากรู้ว่า key ชื่ออะไร ไม่ใช่ค่าของมัน grep -o ตัดเอาแค่ส่วนชื่อมาให้ · *เปรียบเทียบ:* เหมือนอ่านป้ายชื่อบนซองโดยไม่เปิดซอง
   - ⑤ **hermes-data\.env ↔ /opt/data/.env → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 6: ดู credential pool ด้วยคำสั่ง hermes 📋

1. **ทำไปเพื่ออะไร:** ข้อมูลชิ้นที่สาม: Hermes ลงทะเบียน key ไว้ในคลังกี่ตัว ตัวไหนถูกใช้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes auth list
   ```
4. **อธิบาย:** `docker compose exec hermes hermes ...` = รันคำสั่ง hermes ใน container ที่วิ่งอยู่ ผ่าน shim ที่สลับเป็น user hermes (บท 22) · `auth list` = แสดง credential pool ของทุก provider · `#1` = ลำดับ · `api_key` = ชนิด (อีกแบบคือ OAuth) · `priority=0` = ลองก่อน · `env:ANTHROPIC_API_KEY` = ที่มา: Hermes สร้างแถวนี้เองจากตัวแปรใน .env (`_seed_from_env()` `agent/credential_pool.py:2686`) · `←` = ตัวที่จะถูกเลือก · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud ด้วย hermes-data ทดลองที่ตั้งแค่ `ANTHROPIC_API_KEY` ปลอม ไม่มี `ANTHROPIC_BASE_URL` ให้เหมือนเครื่องคุณ · id, ตัวเลข และความยาว key ของคุณต่างไป)
   ```text
   anthropic (1 credentials):
     #1  ANTHROPIC_API_KEY    api_key id=3b53f6 priority=0 env:ANTHROPIC_API_KEY ←
   ```
   - 1. 👀 สังเกต `env:ANTHROPIC_API_KEY`: แถวนี้มาจาก .env
   - 2. 👀 สังเกต `←`: ตัวที่ถูกเลือก
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีบล็อก `anthropic (...)` เลย = ไม่มี key ใน .env (บท 22)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes (CLI ใน container, user hermes) → hermes-data\auth.json (credential_pool)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes (CLI ใน container, user hermes)** (shim สลับเป็น hermes): Docker Engine (WSL2) → hermes (CLI ใน container, user hermes)
   - ④ **hermes (CLI ใน container, user hermes) → hermes-data\auth.json (credential_pool)** (อ่าน credential_pool): credential pool คือรายชื่อ key ของแต่ละ provider ที่ Hermes เลือกใช้ได้ ใส่หลายตัวได้ ถ้าตัวหนึ่งโดน rate limit จะหมุนไปตัวถัดไป · *เปรียบเทียบ:* สมุดทะเบียนบัตรของร้าน
   - ⑤ **hermes-data\auth.json (credential_pool) → CMD (cmd.exe)** (ผลกลับมาที่จอ): hermes-data\auth.json (credential_pool) → CMD (cmd.exe)

#### ขั้นที่ 7: เปิดดู auth.json เฉพาะช่องที่ไม่ลับ 📋

1. **ทำไปเพื่ออะไร:** เห็นไฟล์จริงที่เก็บ pool ใน hermes-data บน D: และช่อง `request_count`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /n "label source base_url request_count" D:\hermes-learn\hermes-data\auth.json
   ```
4. **อธิบาย:** `findstr` = ค้นข้อความในไฟล์ของ Windows (บท 24) · คำในเครื่องหมายคำพูดคั่นด้วยช่องว่าง = **คำใดคำหนึ่ง** (OR) · `/n` = ใส่เลขบรรทัด · ไฟล์นี้ไม่มี key ของแถวที่มาจาก env (เก็บแค่ `secret_fingerprint` = ลายนิ้วมือของ key) แต่ถ้าเคย login OAuth จะมี token ในไฟล์ จึงเลือกแสดงแค่ 4 คำ · `request_count` = จำนวนครั้งที่ key นี้**ถูกเลือก** (`agent/credential_pool_selection.py:394`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** จดเลข `request_count` ไว้เทียบกับขั้นที่ 11 (ผลจริงจาก cloud ด้วย hermes-data ทดลองที่ตั้งแค่ `ANTHROPIC_API_KEY` ปลอม ไม่มี `ANTHROPIC_BASE_URL` ให้เหมือนเครื่องคุณ · id, ตัวเลข และความยาว key ของคุณต่างไป)
   ```text
   8:        "label": "ANTHROPIC_API_KEY",
   11:        "source": "env:ANTHROPIC_API_KEY",
   18:        "base_url": "https://api.anthropic.com",
   19:        "request_count": 1,
   ```
   📋 แปะผลนี้
6. **ถ้า error:** มีบรรทัดเกินมา เช่น `secret_source` หรือ `inference_base_url` = ปกติ (findstr จับคำที่อยู่ในคำอื่นด้วย) ไม่ลับ · `FINDSTR: Cannot open` = ยังไม่มี auth.json (Hermes สร้างตอนใช้ key ครั้งแรก) · เห็นบรรทัดที่มี token ยาว ๆ = **อย่าแปะ** บรรทัดนั้น
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → findstr (Windows) → hermes-data\auth.json (credential_pool)
   - ① **CMD (cmd.exe) → findstr (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → findstr (Windows)
   - ② **findstr (Windows) → hermes-data\auth.json (credential_pool)** (อ่านเฉพาะ 4 คำ): auth.json เก็บข้อมูลประกอบของ key (มาจากไหน ใช้ไปกี่ครั้ง error ล่าสุด) แต่ตัว key ของแถวที่มาจาก env ยังอยู่ใน .env · *เปรียบเทียบ:* สมุดทะเบียนจดเลขบัตรสี่ตัวท้าย ไม่ได้เก็บบัตร
   - ③ **hermes-data\auth.json (credential_pool) → CMD (cmd.exe)** (บรรทัดที่ตรงกลับมาที่จอ): อ่านอย่างเดียว ไม่มีอะไรเปลี่ยน

#### ขั้นที่ 8: สร้างโฟลเดอร์ lab33

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab33
   ```
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab33`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab33 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab33`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 9: เขียน provider.py (ถามบันได provider)

1. **ทำไปเพื่ออะไร:** เรียกฟังก์ชันตัวจริงที่ agent ใช้เลือก provider แล้วพิมพ์ผลแบบปิด key
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab33\provider.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab33\provider.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # provider.py: ถาม Hermes ว่า turn ถัดไปจะใช้ provider, api_mode, base_url, key และ header แบบไหน (บท 33)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab33\provider.py
   import sys

   sys.path.insert(0, "/opt/hermes")
   from hermes_cli.env_loader import load_hermes_dotenv
   from hermes_cli.runtime_provider import resolve_runtime_provider
   from agent.anthropic_adapter import _auth_style, _base_client_kwargs

   load_hermes_dotenv()                      # อ่าน /opt/data/.env เหมือนที่ gateway ทำตอนเริ่ม
   rt = resolve_runtime_provider()           # ไล่บันได provider แบบเดียวกับ agent
   for k in ("provider", "api_mode", "base_url", "source"):
       print(f"{k:10}: {rt.get(k)}")
   key = rt.get("api_key") or ""
   masked = f"{key[:10]}…{key[-4:]}" if len(key) > 24 else "(สั้นผิดปกติ ไม่แสดง)"
   print(f"{'api_key':10}: {masked}  (ยาว {len(key)} ตัว)")

   if rt.get("api_mode") == "anthropic_messages":
       norm = _base_client_kwargs(rt["base_url"], None)[0]   # ตัด /v1 ท้ายออกแบบเดียวกับ SDK client
       style = _auth_style(key, rt["base_url"], norm, rt["provider"])
       header = "Authorization: Bearer <key>" if style in ("bearer", "oauth") else "x-api-key: <key>"
       print(f"{'auth':10}: {style}  →  header {header}")
       print(f"{'endpoint':10}: {norm}/v1/messages")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# provider.py ...` | คอมเมนต์: ไฟล์นี้ทำอะไร รันยังไง | รันเป็น user hermes เหมือนบท 32 |
   | 3-8 | `import sys / sys.path.insert / from ... import` | ให้ import โค้ดของ Hermes ได้ แล้วดึง 4 ฟังก์ชันตัวจริงมาใช้ | `load_hermes_dotenv()` `hermes_cli/env_loader.py:986` · `resolve_runtime_provider()` `hermes_cli/runtime_provider.py:1268` · `_auth_style()` `agent/anthropic_adapter.py:510` · `_base_client_kwargs()` `:422` |
   | 10 | `load_hermes_dotenv()` | อ่าน `/opt/data/.env` เข้า `os.environ` ของ process นี้ | gateway ทำแบบเดียวกันตอนเริ่ม จึงต้อง restart เมื่อแก้ .env (บท 22) |
   | 11 | `rt = resolve_runtime_provider()` | ถามว่าถ้าเริ่ม turn ตอนนี้ จะใช้ provider อะไร · ไม่ส่งอะไรออกเน็ต | บันไดเดียวกับที่ agent ใช้ · **ผลข้างเคียง:** การเลือก key จาก credential pool บวก `request_count` ใน auth.json 1 ครั้ง (`agent/credential_pool_selection.py:394`) |
   | 12-13 | `for k in ("provider", ...)` | พิมพ์ 4 ช่องของผล: provider, api_mode, base_url, source (key มาจากไหน) | `_runtime()` `hermes_cli/runtime_provider.py:362` สร้าง dict นี้ |
   | 14-16 | `key = rt.get("api_key") ... / masked = ...` | พิมพ์ key แบบ**ปิดตรงกลาง** 10 ตัวแรก + 4 ตัวท้าย และความยาว · key ที่สั้นไม่เกิน 24 ตัวไม่แสดงเลย (ไม่งั้น 10+4 ตัวจะครบทั้ง key) | ห้ามพิมพ์ key เต็มในสคริปต์ใด ๆ |
   | 18-22 | `if rt.get("api_mode") == "anthropic_messages":` | ถ้าเป็น Anthropic ตัด `/v1` ท้าย base_url แบบเดียวกับ SDK (`norm`) แล้วถาม `_auth_style()` ว่าจะแนบ key แบบไหน แล้วแปลเป็นชื่อ header | `build_anthropic_client()` ใช้ผลเดียวกันที่ `agent/anthropic_adapter.py:553`: `bearer`/`oauth` → `auth_token` (Authorization: Bearer) · อื่น ๆ → `api_key` (x-api-key) |
   | 23 | `print(f"{'endpoint':10}: {norm}/v1/messages")` | ที่อยู่ที่ SDK จะ POST ไป: `norm` + `/v1/messages` | `_base_client_kwargs()` ตัด `/v1` ท้าย base_url ออกก่อน เพราะ SDK เติมเอง (`:429`) |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab33\provider.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab33\provider.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab33\provider.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab33\provider.py** (คุณวางโค้ดแล้ว Save): VS Code → lab33\provider.py

#### ขั้นที่ 10: รัน provider.py 📋

1. **ทำไปเพื่ออะไร:** เห็นผลของบันได: provider, api_mode, base_url, ที่มาของ key และ header ที่จะใช้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab33\provider.py
   ```
4. **อธิบาย:** `-T` + `python3 -` + `<` (บท 30) · `-u hermes` = รันเป็น user hermes (บท 32) เพราะสคริปต์นี้**เขียน** auth.json (บวก request_count) ไฟล์ต้องยังเป็นของ hermes · **อ่านผล:** `source: env:ANTHROPIC_API_KEY` = key มาจาก pool แถวที่สร้างจาก .env · `api_mode: anthropic_messages` = ใช้ตัวแปลงของบท 32 · `auth: api_key` = key แบบ `sk-ant-api…` ส่งใน header `x-api-key` (ถ้าเป็น OAuth token จะเป็น `Authorization: Bearer`) · ไม่มีอะไรถูกส่งออกอินเทอร์เน็ต · เปลี่ยนอะไร: `request_count` ใน auth.json +1
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud ด้วย hermes-data ทดลองที่ตั้งแค่ `ANTHROPIC_API_KEY` ปลอม ไม่มี `ANTHROPIC_BASE_URL` ให้เหมือนเครื่องคุณ · id, ตัวเลข และความยาว key ของคุณต่างไป) · **แปะได้** เพราะ key ถูกปิดตรงกลางแล้ว
   ```text
   provider  : anthropic
   api_mode  : anthropic_messages
   base_url  : https://api.anthropic.com
   source    : env:ANTHROPIC_API_KEY
   api_key   : sk-ant-api…0000  (ยาว 60 ตัว)
   auth      : api_key  →  header x-api-key: <key>
   endpoint  : https://api.anthropic.com/v1/messages
   ```
   - 1. 👀 สังเกต `source    : env:ANTHROPIC_API_KEY`: ที่มาของ key
   - 2. 👀 สังเกต `header x-api-key: <key>`: วิธีแนบ key บนสาย
   📋 แปะผลนี้
6. **ถ้า error:** `AuthError: No Anthropic credentials found` = ไม่มี key ใน .env (บท 22) · `ModuleNotFoundError` = ลืมบรรทัด `sys.path.insert` · `the input device is not a TTY` = ลืม `-T`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab33\provider.py → docker compose (CLI) → Docker Engine (WSL2) → python3 ใน container (user hermes) → hermes-data\.env ↔ /opt/data/.env → resolve_runtime_provider() (บันได provider) → hermes-data\auth.json (credential_pool) → _auth_style() → header
   - ① **CMD (cmd.exe) → lab33\provider.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab33\provider.py
   - ② **lab33\provider.py → docker compose (CLI)** (compose รับ stdin): lab33\provider.py → docker compose (CLI)
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (exec เป็น user hermes): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ④ **Docker Engine (WSL2) → python3 ใน container (user hermes)** (python3 อ่านโปรแกรม): Docker Engine (WSL2) → python3 ใน container (user hermes)
   - ⑤ **python3 ใน container (user hermes) → hermes-data\.env ↔ /opt/data/.env** (load_hermes_dotenv()): `hermes_cli/env_loader.py:986`
   - ⑥ **python3 ใน container (user hermes) → resolve_runtime_provider() (บันได provider)** (resolve_runtime_provider()): Hermes ไม่ได้อ่านตัวแปรตัวเดียวแล้วจบ แต่ไล่บันไดหลายขั้นตามลำดับ ขั้นไหนให้คำตอบได้ก็หยุดที่ขั้นนั้น · *เปรียบเทียบ:* เหมือนผู้จัดการจัดซื้อที่เช็กทีละข้อ: มีสัญญาพิเศษไหม มีตลาดเฉพาะไหม ถ้าไม่มีค่อยใช้บัตรในสมุดทะเบียน
   - ⑦ **resolve_runtime_provider() (บันได provider) → hermes-data\auth.json (credential_pool)** (pool เลือก key (+1 request_count)): `_resolve_from_pool()` `:814` · `agent/credential_pool_selection.py:394`
   - ⑧ **resolve_runtime_provider() (บันได provider) → _auth_style() → header** (ถามวิธีแนบ key): `_auth_style()` `agent/anthropic_adapter.py:510` · `_is_oauth_token()` `agent/anthropic_credentials.py:62`
   - ⑨ **_auth_style() → header → CMD (cmd.exe)** (ผลกลับมาที่จอ): _auth_style() → header → CMD (cmd.exe)

#### ขั้นที่ 11: ดู request_count อีกครั้ง 📋

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่าแค่<b>เลือก</b> key (ยังไม่ได้เรียก API) ก็นับแล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /n "label source base_url request_count" D:\hermes-learn\hermes-data\auth.json
   ```
4. **อธิบาย:** คำสั่งเดิมของขั้นที่ 7 · docs `website/docs/user-guide/features/credential-pools.md:157` เขียนว่า "Every successful pool selection increments `request_count`" ตรงกับโค้ด · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** `request_count` มากกว่าขั้นที่ 7 อยู่ 1
   ```text
   8:        "label": "ANTHROPIC_API_KEY",
   11:        "source": "env:ANTHROPIC_API_KEY",
   18:        "base_url": "https://api.anthropic.com",
   19:        "request_count": 2,
   ```
   - 1. 👀 สังเกต `"request_count": 2,`: +1 จาก provider.py
   📋 แปะผลนี้
6. **ถ้า error:** เท่าเดิม = ขั้นที่ 10 ไม่ได้รันจริง หรือ error
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → findstr (Windows) → hermes-data\auth.json (credential_pool)
   - ① **CMD (cmd.exe) → findstr (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → findstr (Windows)
   - ② **findstr (Windows) → hermes-data\auth.json (credential_pool)** (อ่านเฉพาะ 4 คำ): อ่านไฟล์เดียวกับ `/opt/data/auth.json` ผ่าน bind mount · แสดงเฉพาะบรรทัดที่มีคำใดคำหนึ่ง
   - ③ **hermes-data\auth.json (credential_pool) → CMD (cmd.exe)** (บรรทัดที่ตรงกลับมาที่จอ): อ่านอย่างเดียว ไม่มีอะไรเปลี่ยน

#### ขั้นที่ 12: ถามหนึ่งคำถาม แล้วนับอีกครั้ง

1. **ทำไปเพื่ออะไร:** เทียบว่า turn จริงหนึ่ง turn เลือก key กี่ครั้ง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes chat -q "Reply with just: ok"
   ```
4. **อธิบาย:** บท 23, 31 · เรียก Claude จริง 1 ครั้ง (สั้นมาก) · gateway ใช้บันไดเดียวกับ provider.py ตอนสร้าง agent และงานเสริมอื่น (เช่นตั้งชื่อ session) ก็เลือก key ของตัวเอง · เปลี่ยนอะไร: session ใหม่ใน state.db, request_count เพิ่ม
5. **ผลที่ควรเห็น:** บนเครื่องคุณ Claude ตอบ `ok` · ขั้นที่ 12-13 ใน cloud รันกับ Hermes ตัวหลักของ cloud ที่ตั้ง `ANTHROPIC_BASE_URL` ชี้ไป mock server (key ปลอมจึงไม่ออกไป Anthropic) คำตอบในตัวอย่างจึงเป็นของ mock · บรรทัด `Resume this session ...` ตัดออกในตัวอย่าง
   ```text
   Query: Reply with just: ok
   
   ────────────────────────────────────────
   ☤ Hermes
   Hello! I am Hermes, your AI agent (mock reply).
   ────────────────────────────────────────
   ...
   Messages:       2 (1 user, 0 tool calls)
   ```
6. **ถ้า error:** `401` / `authentication_error` = key ผิดหรือถูกยกเลิก (บท 22) ห้ามแปะ key
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → AIAgent (gateway) → resolve_runtime_provider() (บันได provider) → hermes-data\auth.json (credential_pool) → Anthropic SDK client → api.anthropic.com/v1/messages
   - ① **CMD (cmd.exe) → AIAgent (gateway)** (hermes chat → gateway (บท 31)): CMD (cmd.exe) → AIAgent (gateway)
   - ② **AIAgent (gateway) → resolve_runtime_provider() (บันได provider)** (สร้าง agent: resolve_runtime_provider()): AIAgent (gateway) → resolve_runtime_provider() (บันได provider)
   - ③ **resolve_runtime_provider() (บันได provider) → hermes-data\auth.json (credential_pool)** (เลือก key จาก pool): resolve_runtime_provider() (บันได provider) → hermes-data\auth.json (credential_pool)
   - ④ **AIAgent (gateway) → Anthropic SDK client** (build_anthropic_client()): `agent/anthropic_adapter.py:530` · `:553` ใส่ key เป็น `api_key`
   - ⑤ **Anthropic SDK client → api.anthropic.com/v1/messages** (POST /v1/messages): header `x-api-key` + `anthropic-version` + `anthropic-beta` (เห็นจาก mock server ใน cloud)
   - ⑥ **api.anthropic.com/v1/messages → CMD (cmd.exe)** (คำตอบกลับมาที่จอ): api.anthropic.com/v1/messages → CMD (cmd.exe)

#### ขั้นที่ 13: นับ request_count หลังถาม 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า request_count ไม่เท่ากับจำนวน API call
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /n "label source base_url request_count" D:\hermes-learn\hermes-data\auth.json
   ```
4. **อธิบาย:** คำสั่งเดิม · ใน cloud หนึ่งคำถามเพิ่ม 6 ครั้ง ทั้งที่ API ถูกเรียก 1 ครั้ง เพราะนับทุกครั้งที่<b>เลือก</b> key (สร้าง agent, งานเสริม ฯลฯ) · ใช้ตัวเลขนี้เป็นตัวเปรียบเทียบระหว่าง key ในกลยุทธ์ `least_used` ไม่ใช่ตัวนับค่าใช้จ่าย · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เลขมากกว่าขั้นที่ 11 มากกว่า 1 · ตัวอย่างมาจาก Hermes ตัวหลักของ cloud (base_url ชี้ mock, เลขก่อนถาม 44 หลังถาม 50) ของคุณ base_url เป็น `https://api.anthropic.com` และเลขต่างไป (+6 พอดีหรือไม่ **ยังไม่ยืนยัน**บน Windows)
   ```text
   8:        "label": "ANTHROPIC_API_KEY",
   11:        "source": "env:ANTHROPIC_API_KEY",
   18:        "base_url": "http://host.docker.internal:8765",
   19:        "request_count": 50,
   ```
   📋 แปะผลนี้
6. **ถ้า error:** เท่าเดิม = ขั้นที่ 12 ไม่สำเร็จ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → findstr (Windows) → hermes-data\auth.json (credential_pool)
   - ① **CMD (cmd.exe) → findstr (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → findstr (Windows)
   - ② **findstr (Windows) → hermes-data\auth.json (credential_pool)** (อ่านเฉพาะ 4 คำ): อ่านไฟล์เดียวกับ `/opt/data/auth.json` ผ่าน bind mount · แสดงเฉพาะบรรทัดที่มีคำใดคำหนึ่ง
   - ③ **hermes-data\auth.json (credential_pool) → CMD (cmd.exe)** (บรรทัดที่ตรงกลับมาที่จอ): อ่านอย่างเดียว ไม่มีอะไรเปลี่ยน

#### ขั้นที่ 14: ลองเลือก provider ที่ไม่มี key 📋

1. **ทำไปเพื่ออะไร:** เห็นบันไดตกถึงขั้นสุดท้ายแล้วหยุดพร้อมบอกว่าขาดอะไร โดยไม่มีอะไรออกเน็ต
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes chat -q "hi" --provider deepseek
   ```
4. **อธิบาย:** `--provider deepseek` = บังคับ provider เฉพาะคำสั่งนี้ (ไม่แก้ config.yaml) · DeepSeek อยู่ในตาราง `_REGISTRY_ROWS` (`hermes_cli/auth.py:175`) ด้วย env `DEEPSEEK_API_KEY` ซึ่งเราไม่มี · บันไดผ่านทุกขั้นแล้วถึง `_api_key_provider_runtime()` ที่หา key ไม่เจอ จึง `raise AuthError("No usable credentials found for provider ...")` (`hermes_cli/runtime_provider.py:1131`) · ไม่มีคำขอไป DeepSeek · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   Query: hi
   No usable credentials found for provider 'deepseek'. Set DEEPSEEK_API_KEY.
   
   Goodbye! ☤
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ถ้าตอบได้ = คุณมี `DEEPSEEK_API_KEY` ใน .env อยู่แล้ว (บท 22 เปลี่ยน provider) ไม่เป็นไร
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → AIAgent (gateway) → resolve_runtime_provider() (บันได provider) → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → AIAgent (gateway)** (hermes chat --provider deepseek): CMD (cmd.exe) → AIAgent (gateway)
   - ② **AIAgent (gateway) → resolve_runtime_provider() (บันได provider)** (resolve_runtime_provider(requested="deepseek")): AIAgent (gateway) → resolve_runtime_provider() (บันได provider)
   - ③ **resolve_runtime_provider() (บันได provider) → hermes-data\.env ↔ /opt/data/.env** (หา DEEPSEEK_API_KEY): `PROVIDER_REGISTRY["deepseek"]` บอกชื่อตัวแปร
   - ④ **resolve_runtime_provider() (บันได provider) → CMD (cmd.exe)** (AuthError): `hermes_cli/runtime_provider.py:1131`

#### ขั้นที่ 15: กลับไปที่ repo บทเรียน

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

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน** · **ลำดับ merge:** PR #71 (บท 32) ก่อน แล้วค่อย PR นี้ (บท 33) เพราะ PR นี้ต่อจาก branch ของบท 32

#### ขั้นที่ 16: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 33 ที่ยังอยู่ใน PR #72
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 72
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-w5993o-33` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 33 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-w5993o-33'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 17: เปิดเว็บบทเรียนดูบท 33

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/33-provider-auth.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 18: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 72` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 19: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 72
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 20: merge บท 33

1. **ทำไปเพื่ออะไร:** รวมบท 33 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 72 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 33 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#72 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 21: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 33 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 22: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 33 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #72 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 23: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 24: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #72 ...`
6. **ถ้า error:** ไม่เห็น #72 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 25: ติด tag lesson-33

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-33 --target main --title "Lesson 33" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-33` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-33
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-33 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-33 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 26: build เว็บและ /v/33/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/33/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/33/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #70
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 27: ปิดเว็บบทเรียน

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

**(1) แยก "เลือก provider" ออกจาก "ใช้ provider":** ทุกส่วนของ Hermes (agent หลัก, งานเสริม, delegation) เรียกบันไดเดียวกัน ระบบที่มี Hermes หลายตัวควรมีจุดตัดสินใจ provider/key จุดเดียวแบบนี้ ไม่กระจาย key ไปทุกที่ · **(2) key ผูกกับ instance:** key อยู่ใน `.env` และ pool อยู่ใน `auth.json` ของแต่ละ hermes-data ถ้ารัน Hermes หลายตัว แต่ละตัวมี pool และตัวนับของตัวเอง (บท 72 memory/state) · **(3) pool = หมุนเวียนในเจ้าเดียว, fallback = ข้ามเจ้า:** ใช้กลไกสองชั้นนี้ออกแบบความทนทานเมื่อ rate limit · **(4) plugin เพิ่ม provider ได้:** profile ใต้ `plugins/model-providers/` ถูกรวมเข้า `PROVIDER_REGISTRY` (`hermes_cli/auth.py:256`) จะลงลึกในบท 54, 71

## 9. Quiz

บนเครื่องคุณ key ที่ Hermes ใช้ถูกเลือกที่ขั้นไหนของบันได provider
   - ขั้น shortcut
   - ขั้น local endpoint
   - **ขั้น credential pool (แถว `env:ANTHROPIC_API_KEY`)**
   - ขั้น OpenRouter fallback
   (provider.py แสดง `source: env:ANTHROPIC_API_KEY` ซึ่งเป็น source ของแถว pool (`_resolve_runtime_from_pool_entry()` `:671`))
`request_count` ใน auth.json นับอะไร
   - **จำนวนครั้งที่ key ถูกเลือกจาก pool**
   - จำนวน API call ที่สำเร็จ
   - จำนวน token ที่ใช้
   - จำนวน session
   (provider.py ไม่ได้เรียก API แต่ request_count +1 · docs `credential-pools.md:157`)
key แบบ `sk-ant-api03-…` ถูกแนบในคำขอแบบไหน
   - `Authorization: Bearer`
   - **header `x-api-key`**
   - ใน body
   - ใน URL
   (`_auth_style()` คืน `api_key` → SDK `api_key=` (`agent/anthropic_adapter.py:553`))
ทำไมขั้นที่ 5 ใช้ `grep -o`
   - เร็วกว่า
   - Windows บังคับ
   - เพื่อนับบรรทัด
   - **พิมพ์แค่ส่วนที่ตรงรูปแบบ (ชื่อตัวแปร) ค่า key จึงไม่ขึ้นจอ**
   (รูปแบบจบที่ `=` ส่วนหลัง `=` ไม่ถูกพิมพ์)
ถ้ามีคนแอบใส่ `ANTHROPIC_BASE_URL` ที่ไม่รู้จักใน .env จะเกิดอะไร
   - ไม่มีผล
   - Hermes ปฏิเสธทันที
   - **คำขอพร้อม key ของคุณถูกส่งไปที่อยู่นั้น**
   - แค่ช้าลง
   (pool บันทึก base_url ของแถวจาก env และ SDK ส่งไปที่นั่น (cloud ของคอร์สใช้ช่องนี้ชี้ไป mock server))

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #72
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #72, tag `lesson-33`, `/v/33/` เปิดได้, ปิด issue #70

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋)
- หนึ่งคำถามเพิ่ม `request_count` กี่ครั้งบนเครื่องจริง (cloud +6) และแต่ละครั้งมาจากส่วนไหน ยังไม่ยืนยัน
- ข้อความ `No usable credentials ...` ของขั้นที่ 14 ถูกสร้างใน process ของ client หรือ gateway ยังไม่ยืนยัน (รู้แค่บรรทัดที่ raise)

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| runtime provider (provider ที่ใช้จริงตอนรัน) | ผลของ `resolve_runtime_provider()`: dict ที่บอกว่า turn นี้ใช้ `provider`, `api_mode`, `base_url`, `api_key` ตัวไหน และได้มาจากไหน (`source`) Hermes ไล่หาตามลำดับขั้นบันไดจาก config.yaml, credential pool และ env | เหมือนใบสั่งงานที่บอกว่าวันนี้ส่งของด้วยบริษัทไหน ทางไหน และใช้บัตรใบไหน |
| `api_mode` (ภาษาของ API) | รูปแบบคำขอที่ provider รับ เช่น `anthropic_messages` (Anthropic Messages API), `chat_completions` (แบบ OpenAI) `api_mode` เลือกว่า Hermes จะใช้ transport และตัวแปลงตัวไหน (บท 32) | เหมือนเลือกแบบฟอร์มให้ตรงกับหน่วยงานที่จะยื่น |
| `base_url` | ที่อยู่ต้นทางของ API เช่น `https://api.anthropic.com` SDK ต่อท้ายด้วย `/v1/messages` เอง ถ้าเปลี่ยน base_url คำขอทั้งหมดจะไปที่อื่น (เช่น proxy หรือ server จำลอง) พร้อม key ของคุณ | เหมือนเบอร์โทรของร้าน ถ้าเบอร์ผิด ออร์เดอร์และเลขบัตรของคุณไปถึงคนอื่น |
| credential pool (คลัง key) | รายการ key/ token ของแต่ละ provider ใน `hermes-data\auth.json` ช่อง `credential_pool` เก็บที่มา (`source` เช่น `env:ANTHROPIC_API_KEY`), ลำดับ, สถานะ error และ `request_count` ส่วน key จริงของแถวที่มาจาก env อยู่ใน `.env` (ในไฟล์เก็บแค่ลายนิ้วมือ `secret_fingerprint`) | เหมือนสมุดทะเบียนบัตรของร้าน จดว่ามีบัตรใบไหน ใช้ไปกี่ครั้ง แต่ตัวบัตรอยู่ในตู้เซฟ |
| `x-api-key` vs `Authorization: Bearer` | สองวิธีแนบรหัสในคำขอ HTTP Anthropic API key (`sk-ant-api…`) ส่งใน header `x-api-key` ส่วน OAuth token (`sk-ant-oat…` จาก Claude subscription) ส่งเป็น `Authorization: Bearer` Hermes เลือกด้วย `_auth_style()` | เหมือนประตูที่รับทั้งบัตรพนักงาน (แตะช่องหนึ่ง) และบัตรแขก (แสดงอีกช่อง) |
| OAuth token | รหัสชั่วคราวที่ได้จากการ login ผ่านเบราว์เซอร์ (เช่น `hermes auth add anthropic`) แทนการใช้ API key ถาวร มีวันหมดอายุและ refresh ได้ Hermes เก็บไว้ในไฟล์ของ Hermes เช่น `.anthropic_oauth.json` หรือใน credential pool | เหมือนบัตรผ่านรายวันที่ต่ออายุได้ แทนกุญแจถาวร |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [provider](22-setup-wizard.md) (บท 22) · [API key](22-setup-wizard.md) (บท 22) · [.env สองไฟล์](20-compose-hermes.md) (บท 20) · [setup wizard (hermes setup)](22-setup-wizard.md) (บท 22) · [override (ค่าไหนชนะ)](22-setup-wizard.md) (บท 22) · [ลำดับค่า (precedence)](12-compose-env.md) (บท 12) · [secret](12-compose-env.md) (บท 12) · [request dump (HERMES_DUMP_REQUESTS)](32-message-json.md) (บท 32) · [รูปแบบ message (OpenAI vs Anthropic)](32-message-json.md) (บท 32)
<!-- glossary:end -->
