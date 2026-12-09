# บท 22: setup wizard, API key และ .env สองไฟล์

- Phase 2: ติดตั้ง Hermes ใน Docker · anatomy: `config`, `providers` · shell: [CMD], [เบราว์เซอร์]
- issue #51 · PR #52 · หน้าเว็บ `site/lessons/22-setup-wizard.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux ext4, 2026-12-09) ด้วย **key ปลอม** 4 แบบ (Anthropic, OpenRouter, OpenAI API, Google AI Studio) · **บอก Claude ด้วยว่าเลือก provider ไหน** (wizard ไม่ตรวจ key จึงยังไม่ได้เรียก Anthropic จริง)
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก **แปะผลของทุก 📋 รวมในข้อความเดียว** · **ห้ามแปะ API key และเนื้อ `hermes-data\.env`** · เปิด Docker Desktop ให้ Engine running ก่อน
> **ปลอดภัยกับของเดิมในเครื่อง:** ใช้ container `hermes-learn-hermes-1` เดิม (start/restart/stop) · wizard แก้แค่ `hermes-data\.env` (+2 บรรทัด) และ `config.yaml` (สำรองไว้ก่อน) · ไม่แตะ `compose.yaml` / `hermes-docker\.env` · ไม่ดาวน์โหลดใหม่ · ไม่เปิด port · ไม่ mount docker socket
> **บทนี้ไม่มีไฟล์ให้สร้าง:** ไฟล์ที่เปลี่ยนให้ wizard เขียน อย่าแก้ `.env` ด้วยมือ
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## 1. เป้าหมาย

- ใส่ API key ของ provider ที่เลือก (Anthropic / OpenRouter / OpenAI / Google / เจ้าอื่นที่ใช้ API key) ด้วย `hermes setup model` และเลือก model ตั้งต้น
- รู้ว่าแต่ละ provider เขียนตัวแปรอะไรลง `.env` และค่าอะไรลง `config.yaml`
- อธิบายได้ว่า `.env` สองไฟล์ (`hermes-docker\.env` ของ compose กับ `hermes-data\.env` ของ Hermes) ใครอ่าน และอะไรเข้า container
- รู้ว่า wizard เขียนอะไรลง `.env` และ `config.yaml` และย้อนกลับจากสำเนาไหน
- รู้ลำดับความสำคัญ: `hermes-data\.env` ชนะ `-e`/`environment:` (docs ขัดกับโค้ด)
- เช็ก key แบบไม่ให้ค่าขึ้นจอ และปิดคำถาม `Exited (137)` จากบท 21

## 1.1 ความรู้ที่ต้องมีก่อน

บท 12 (`.env` ของ compose, `environment:`) · บท 15 (`exec`, shim) · บท 20 (compose.yaml v3) · บท 21 (บูตครั้งแรก, `hermes status`, `container-boot.log`)


## 2. ใครเก็บอะไร: .env สองไฟล์ + config.yaml
บท 21 Hermes บูตแล้วแต่ยังไม่มี provider (ผู้ให้บริการ model) บทนี้ใส่ API key ของ provider ที่คุณเลือกด้วย **setup wizard** (โปรแกรมถามตอบทีละข้อ) ของ Hermes เอง
  แล้วตามดูว่า wizard เขียนอะไรลงไฟล์ไหน · หัวใจของบทคือแยกให้ออกว่า **ไฟล์สามไฟล์นี้ใครอ่าน**:

| ไฟล์บน Windows | ใครอ่าน | เก็บอะไร | ลับไหม | เข้า container ไหม |
|---|---|---|---|---|
| `D:\hermes-learn\hermes-docker\.env` (ไฟล์ที่ 1) | **docker compose** บน Windows | `HERMES_IMAGE`, `HERMES_DATA` ไว้แทน `${...}` ใน compose.yaml | ไม่ลับ แปะได้ | **ไม่เข้า** (กล่อง 8-9 พิสูจน์) |
| `compose.yaml` → `environment:` | Docker Engine ส่งเข้า container | `HERMES_TIMEZONE` | ไม่ลับ | เข้า (กล่อง 10) |
| `D:\hermes-learn\hermes-data\.env` (ไฟล์ที่ 2) = `/opt/data/.env` | **Hermes** ทุกโปรแกรม (`load_hermes_dotenv()`) | `API_SERVER_KEY` (บท 21) + **API key ของ provider** เช่น `ANTHROPIC_API_KEY`, `OPENROUTER_API_KEY`, `OPENAI_API_KEY` (บทนี้) | **ลับ ห้ามแปะ** | อยู่ใน bind mount อยู่แล้ว |
| `D:\hermes-learn\hermes-data\config.yaml` | Hermes | `model.provider`, `model.default` (เลือกใช้อะไร) | ไม่ลับ | อยู่ใน bind mount |
```text
docker compose exec hermes hermes setup model          (CMD มี TTY)
└─ shim /opt/hermes/bin/hermes: root → user hermes       hermes-exec-shim.sh:54, :71
   └─ run_setup_wizard() → _run_setup_wizard_impl()      setup.py:602, :672
        ├─ backup_config(..., "pre-setup")                setup.py:683
        ├─ ไม่มี TTY? → Non-interactive mode แล้วจบ      setup.py:695
        └─ _run_setup_section("model")                    setup.py:612
             └─ setup_model_provider()                    setup.py:379
                  └─ select_provider_and_model()          main.py:1774
                       └─ _model_flow_anthropic()         model_setup_flows.py:846
                            ├─ _anthropic_authenticate()  :820  (1 OAuth / 2 API key)
                            │    └─ save_anthropic_api_key() → save_env_value()   config.py:2629, :2551
                            │         → /opt/data/.env  +ANTHROPIC_API_KEY  +ANTHROPIC_TOKEN=
                            └─ เลือก model → _finish_model() → config.yaml model.provider / model.default
```
### 2.1 เลือก provider: 4 แบบที่ทดสอบจริง + ทุกแบบที่ใช้ API key
wizard ใช้โค้ดชุดเดียวกับ `hermes model` (`select_provider_and_model()` `main.py:1774`) แล้วแยกไปตาม provider (`_PROVIDER_MODEL_FLOWS` `main.py:1665`):
  บางเจ้ามี flow เฉพาะ (Anthropic `model_setup_flows.py:846`, OpenRouter `:54`, Kimi `:483`, Vercel AI Gateway `:78`) ที่เหลือที่ใช้ API key ใช้ flow กลาง `_model_flow_api_key_provider()` (`model_setup_flows.py:744`) ซึ่งอ่านชื่อตัวแปรและ URL จาก `PROVIDER_REGISTRY` = ตาราง `_REGISTRY_ROWS` (`hermes_cli/auth.py:175`) รวมกับ plugin profiles ใต้ `plugins/model-providers/` (`auth.py:256`)
  · **เลือกเจ้าเดียวพอ** ทุกแบบเก็บ key ใน `hermes-data\.env` เหมือนกัน ต่างกันแค่ชื่อตัวแปรและค่าที่เขียนลง `config.yaml` · ทั้ง 4 แบบข้างล่างรันจริงใน cloud ด้วย key ปลอม

|  | A. Anthropic (โดยตรง) | B. OpenRouter | C. OpenAI (API) | D. Google AI Studio (แบบ API key ทั่วไป) |
|---|---|---|---|---|
| เหมาะกับ | ใช้ Claude อย่างเดียว | key เดียวเรียกได้หลายบริษัท (Claude, GPT, Gemini ...) | ใช้ GPT อย่างเดียว | ใช้ Gemini · เป็นตัวอย่างของเจ้าอื่นที่ใช้ flow กลาง |
| เมนู (เครื่องที่ยังไม่ตั้ง) | ลง 6 → `Anthropic` → พิมพ์ `2` | ลง 2 → `OpenRouter` | ลง 7 → `OpenAI ▸` → ลง 1 `OpenAI API` | ลง 14 → `Google AI Studio` |
| flow ในโค้ด | `_model_flow_anthropic()` `model_setup_flows.py:846` | `_model_flow_openrouter()` `:54` | flow กลาง `:744` (กลุ่ม OpenAI `models_catalog_static.py:510`) | flow กลาง `:744` |
| บรรทัดที่เพิ่มใน `.env` | `ANTHROPIC_API_KEY=` + `ANTHROPIC_TOKEN=` (ว่าง) | `OPENROUTER_API_KEY=` | `OPENAI_API_KEY=` | `GOOGLE_API_KEY=` |
| ถามเพิ่ม | วิธี auth 1/2/3 | - | `Base URL [https://api.openai.com/v1]` กด Enter | ตรวจ tier (cloud: `could not verify`) + `Base URL [...]` กด Enter |
| `model.provider` | `anthropic` | `openrouter` | `openai-api` | `gemini` |
| `model.base_url` | ลบทิ้ง | `https://openrouter.ai/api/v1` | `https://api.openai.com/v1` | `https://generativelanguage.googleapis.com/v1beta` |
| model ตัวอย่าง (ตัวแรกในรายการ) | `claude-fable-5-2` (บทนี้เลือก `claude-sonnet-5-5`) | `anthropic/claude-fable-5.2` (มี `/` ค้นหา เช่น `sonnet-5.5`) | `gpt-6.2-sol` (รายการ 24 ตัว) | `gemini-3.8-flash` (รายการ 10 ตัว) |
| `hermes status` | `Provider: Anthropic` | `Provider: custom` · `Providers: openrouter` (กล่อง 22) | `Provider: OpenAI API` | `Provider: Google AI Studio` |
| `hermes auth list` | `anthropic` · `env:ANTHROPIC_API_KEY` | `openrouter` · `env:OPENROUTER_API_KEY` | `openai-api` · `env:OPENAI_API_KEY` | `gemini` · `env:GOOGLE_API_KEY` |
**หน้าจอจริงของ B / C / D** (A อยู่ในกล่อง 15):
```text
B. OpenRouter
Get one at: https://openrouter.ai/keys
No OpenRouter API key configured.
OPENROUTER_API_KEY (or Enter to cancel): ****************************
API key saved.
Select default model:  ↑↓ navigate  ENTER/SPACE select  / search  ESC cancel  ← previous
→ (●) anthropic/claude-fable-5.2   (○) anthropic/claude-fable-5.1   ...   (○) openai/gpt-6.2-sol ...
Default model set to: anthropic/claude-fable-5.2 (via OpenRouter)
Reasoning effort set to: medium
✓ Model & Provider configuration complete!

C. OpenAI
Select OpenAI provider:  ↑↓ navigate  ENTER/SPACE select  ESC cancel  ← previous
 (●) ChatGPT or Codex Subscription
→ (○) OpenAI API                                  ← เลือกอันนี้ (อันบนคือ login แบบ subscription ไม่ใช้ key)
No OpenAI API API key configured.
OPENAI_API_KEY (or Enter to cancel): ****************************
API key saved.
Base URL [https://api.openai.com/v1]:              ← กด Enter เฉย ๆ
Showing 24 curated models — use "Enter custom model name" for others.
Select default model: → (●) gpt-6.2-sol  (○) gpt-6.2-astra ... (○) gpt-5.4-mini ... (○) gpt-4o-mini
Default model set to: gpt-6.2-sol (via OpenAI API)

D. Google AI Studio (provider อื่นที่ใช้ API key หน้าตาแบบนี้)
No Google AI Studio API key configured.
GOOGLE_API_KEY (or Enter to cancel): ****************************
API key saved.
Checking Gemini API tier...
Tier check: could not verify (proceeding anyway).
Base URL [https://generativelanguage.googleapis.com/v1beta]:   ← กด Enter เฉย ๆ
Showing 10 curated models — use "Enter custom model name" for others.
Default model set to: gemini-3.8-flash (via Google AI Studio)
```
**provider อื่นที่ใช้ API key** (ทำแบบ D: เลือกชื่อ → วาง key → Enter ที่ Base URL ถ้าถาม → เลือก model) ชื่อตัวแปรที่จะถูกเพิ่มใน `.env` (จาก `PROVIDER_REGISTRY`: `hermes_cli/auth.py:175` + plugin profiles `:256`):

| ชื่อในเมนู | ตัวแปรใน .env | ชื่อในเมนู | ตัวแปรใน .env |
|---|---|---|---|
| Fireworks AI | `FIREWORKS_API_KEY` | DeepSeek | `DEEPSEEK_API_KEY` |
| NovitaAI | `NOVITA_API_KEY` | Z.AI / GLM | `GLM_API_KEY` |
| xAI Grok ▸ (Direct API) | `XAI_API_KEY` | Kimi / Moonshot ▸ | `KIMI_API_KEY` |
| Qwen ▸ (Qwen Cloud / DashScope) | `DASHSCOPE_API_KEY` | MiniMax ▸ (Global) | `MINIMAX_API_KEY` |
| Xiaomi MiMo | `XIAOMI_API_KEY` | Ollama Cloud | `OLLAMA_API_KEY` |
| NVIDIA NIM | `NVIDIA_API_KEY` | Arcee AI | `ARCEEAI_API_KEY` |
| Hugging Face Inference Providers | `HF_TOKEN` | Vercel AI Gateway | `AI_GATEWAY_API_KEY` |
| DeepInfra | `DEEPINFRA_API_KEY` | Nebius Token Factory | `NEBIUS_API_KEY` |
| Kilo Code | `KILOCODE_API_KEY` | Upstage (Solar API) | `UPSTAGE_API_KEY` |
**แบบที่ไม่ใช้ API key (ไม่สอนในบทนี้):** Nous Portal (login ผ่านเบราว์เซอร์, `hermes setup --portal`), Anthropic ตัวเลือก 1 Claude Pro/Max (OAuth, อธิบายแยกในหัวข้อ 2.2), OpenAI ChatGPT/Codex Subscription, xAI/Qwen/MiniMax แบบ OAuth, AWS Bedrock, Google Vertex AI และ model ในเครื่อง (LM Studio, Local models, Custom endpoint) · พวกนี้ไม่ได้เก็บแค่ key บรรทัดเดียวใน `.env` จึงแยกไว้บทหลัง ถ้าอยากใช้แบบไหนบอก Claude
**เปลี่ยน provider ทีหลัง:** รัน `hermes setup model` ใหม่ได้เลย key เก่า**ไม่ถูกลบ**จาก `.env` (ทดลองใน cloud: ตั้ง Google แล้วเปลี่ยนเป็น DeepSeek `auth list` เห็นทั้งสอง) ตัวที่ใช้จริงคือ `model.provider` ใน `config.yaml` · ลำดับในเมนูเปลี่ยนเมื่อเคยตั้ง provider แล้ว จึงต้องดูชื่อ ไม่ใช่นับจำนวนครั้งที่กดลง · key ที่ไม่ใช้แล้วลบด้วย `hermes config unset <ชื่อตัวแปร>` (ยังไม่ได้ทดสอบ)
### 2.2 ทางเลือก: Anthropic ข้อ 1 Claude Pro/Max subscription (OAuth)
**อ่านก่อนเลือกข้อนี้ (ค่าใช้จ่ายและเงื่อนไข):** docs ของ Hermes ที่ commit ที่ปักหมุดเขียนไว้ว่า
  (1) Claude Pro ใช้ข้อ 1 ไม่ได้ (2) Claude Max ใช้ได้เฉพาะเมื่อซื้อ extra usage ไว้ และ Hermes จะใช้เฉพาะเครดิตส่วนเพิ่ม ไม่ใช้โควตาที่มากับ Max
  (`website/docs/integrations/providers.md:140-141`, `:171-176`, `website/docs/reference/environment-variables.md:134`)
  · **docs ขัดกับโค้ดและผลจริงของผู้เรียน:** โค้ดไม่มีจุดไหนเช็กว่าเป็นแพ็กเกจอะไร ข้อความในโค้ดเองเขียนว่า "Claude Pro/Max" (`_anthropic_authenticate()` `hermes_cli/model_setup_flows.py:820`, `run_hermes_oauth_login_pure()` `agent/anthropic_credentials.py:786`) และผู้เรียนใช้ Pro อยู่จริง จึงถือว่า**ข้อ (1) ของ docs ไม่ตรง** · ข้อ (2) ผู้เรียนรายงานว่าการใช้ผ่าน token นี้**นับรวมกับโควตา Claude Code** ของบัญชีเดียวกัน (โค้ดยืนยันเรื่องนี้ไม่ได้ เพราะเป็นฝั่ง Anthropic) ดูได้ที่หน้า usage ของบัญชี
  · นอกจากนี้ Anthropic ประกาศ (ก.พ. 2026) ว่า OAuth ของ subscription ใช้กับ Claude Code / claude.ai เท่านั้น ไม่อนุญาตให้ใช้กับโปรแกรมภายนอก
  ([Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance), [The Register](https://www.theregister.com/2026/02/20/anthropic_clarifies_ban_third_party_claude_access/))
  · บทนี้สอนทั้งสองแบบ: ข้อ 2 (API key) ในขั้นที่ 14-15 และข้อ 1 ในกล่อง 15ก-15ค **เลือกแบบเดียว**
**ข้อ 1 ทำงานยังไง:** `_anthropic_authenticate()` (`hermes_cli/model_setup_flows.py:820`) เลือก `1` → `_run_anthropic_oauth_flow()` (`hermes_cli/main_provider_setup.py:793`)
  → `run_oauth_setup_token()` (`agent/anthropic_credentials.py:732`) พยายามรันโปรแกรม `claude setup-token` (`:740`)
  · **ใน image ของเราไม่มีโปรแกรม `claude`** จึงเกิด `FileNotFoundError` แล้ว wizard ขึ้นข้อความ `The 'claude' CLI is required for OAuth login.` และให้วาง token เอง (`main_provider_setup.py:841-849`)
  · token (setup-token, ขึ้นต้น `sk-ant-oat`) คือ "บัตรผ่าน" ที่ได้จากการ login บัญชี Claude ผ่านเบราว์เซอร์ ใช้แทน API key ได้แต่คิดเงินกับ subscription ของบัญชีนั้น
**วิธีทำ:** ทำกล่อง [15ก](#s15ก) (สร้าง setup-token ใน container ชั่วคราว ไม่ต้องติดตั้งอะไรลง Windows), [15ข](#s15ข) (วาง token ใน wizard) และ [15ค](#s15ค) (ตรวจ) **แทนขั้นที่ 14-15** แล้วทำขั้นที่ 16 เป็นต้นไปตามปกติ

| เทียบ | ข้อ 2 API key (บทนี้) | ข้อ 1 setup-token |
|---|---|---|
| บรรทัดใน `.env` (ทดสอบ cloud) | `ANTHROPIC_API_KEY=sk-ant-api...` + `ANTHROPIC_TOKEN=` (ว่าง) | `ANTHROPIC_TOKEN=sk-ant-oat...` + `ANTHROPIC_API_KEY=` (**ว่าง: key เดิมถูกล้าง**) `save_anthropic_oauth_token()` `config.py:2619` |
| `config.yaml` / `hermes status` | `provider: anthropic` / `Provider: Anthropic` | เหมือนกัน |
| ถ้ามีทั้งสองช่อง ใช้ตัวไหน | `ANTHROPIC_TOKEN` ก่อน แล้วค่อย `ANTHROPIC_API_KEY` (`resolve_anthropic_token()` `agent/anthropic_credentials.py:703`, `:709`, `:714`) |
| ส่งไป Anthropic แบบไหน | header `x-api-key` | `Authorization: Bearer` + ตัวตนแบบ Claude Code (`_auth_style()` `agent/anthropic_adapter.py:510`, `:525`, beta `claude-code-20250219`, `oauth-2025-04-20` `:240`) ดูว่าเป็น token แบบไหนจากคำขึ้นต้น (`_is_oauth_token()` `anthropic_credentials.py:62`) |
| คิดเงิน | จ่ายตาม token ที่ใช้ กับ organization ของ key | นับรวมกับโควตา Claude Code ของบัญชี Pro/Max (ผู้เรียนรายงาน · docs เขียนว่าเฉพาะ extra usage ของ Max) |
**กล่องตรวจที่ใช้ได้กับข้อ 1:** กล่อง 17 (`grep` หา `_API_KEY`/`_TOKEN`) เห็น `ANTHROPIC_TOKEN` · กล่อง 13/16 (`findstr`) จะตอบ `HAS KEY` แม้ `ANTHROPIC_API_KEY=` ว่าง เพราะดูแค่ชื่อ · เก็บ token แบบเดียวกับ key: อยู่ใน `hermes-data\.env` เท่านั้น ห้ามแปะ
### ลำดับความสำคัญของ environment variable ใน Hermes
`load_hermes_dotenv()` (`hermes_cli/env_loader.py:986`) โหลด `/opt/data/.env` แบบ **override** (`:1063`, `_load_user_dotenv()` `:966`) ค่าใน `hermes-data\.env` จึง**ชนะ**ค่าที่ส่งมาทาง `docker compose exec -e` หรือ `environment:` ใน compose.yaml (กล่อง 23 ทดลองจริง)
  · **docs ขัดกับโค้ด:** `website/docs/user-guide/docker.md:553` เขียนว่า "Direct `-e` flags override values from `.env`" แต่โค้ดที่ปักหมุดและผลทดลองใน cloud เป็นตรงข้าม บทเรียนถือโค้ดเป็นหลัก
**ทำไมใช้ wizard แทนพิมพ์ key เอง:** (1) ช่องใส่ key ซ่อนเป็น `*` ไม่ค้างในประวัติคำสั่ง (ต่างจาก `hermes config set ANTHROPIC_API_KEY ...` ที่ก็เขียนลง `.env` ได้ `config.py:3142` แต่ key จะอยู่บนจอและในประวัติ CMD)
  (2) เขียนไฟล์แบบปลอดภัย: ไฟล์ชั่วคราวแล้วสลับ คงสิทธิ์เดิมของไฟล์ (cloud = 600) (`_write_env_lines()` `config.py:2424`) (3) ตั้ง provider + model ใน `config.yaml` ให้พร้อมกัน (4) สำรอง `config.yaml` ก่อนแก้
**ทำไมเลือก `setup model` ไม่ใช่ `setup` เต็ม:** `hermes setup` เปล่า ๆ ครั้งแรกจะถาม "How do you want to power Hermes?" แล้วพาไปตั้ง terminal backend, messaging platforms, tools (คำถามอยู่ใน `_run_setup_wizard_impl()` `setup.py:672` แล้วต่อ `_run_full_setup()` `:627`) ซึ่งเป็นบทหลัง ๆ (terminal backend = ความหมาย (ข) ของ Docker อยู่ phase 4) · `setup model` ทำเฉพาะส่วนที่บทนี้ต้องใช้ (section ที่มี: `model|tts|terminal|gateway|tools|telemetry|agent` `hermes_cli/subcommands/setup.py:17`)
**gateway ไม่ต้อง restart เพื่อใช้ key ใหม่:** gateway โหลด `.env` ใหม่ทุกครั้งก่อนเริ่มงาน (`gateway/run.py:1446` `_reload_runtime_env_preserving_config_authority()`) และมี watcher เทียบลายนิ้วมือ .env/config (`gateway/run_platform_reconcile.py:5`, ส่วน .env `:210`) แล้ว restart platform ที่เกี่ยว (`:663`) · บทนี้ restart เพื่อให้เห็นบรรทัด `Model context warmed` (`gateway/run.py:982`) ที่เขียนเฉพาะตอนเริ่ม
**ปิดคำถามค้างบท 21 (`Exited (137)`):** กล่อง 5 ดู `prior_exit` ของบูตแรกหลัง stop · cloud ได้ `prior_exit=clean` และ `Exited (0)` · ถ้าเครื่องคุณได้ `clean` แต่ยัง 137 แปลว่า gateway ปิดเรียบร้อยแล้ว 137 มาจากขั้นปิดท้ายของ container (process ไหนโดน kill **ยังไม่ยืนยัน**)
**ความปลอดภัยของ key:** ห้ามแปะ `hermes-data\.env`, ห้ามใส่ key ใน `compose.yaml` / `hermes-docker\.env` / issue / PR / แชต · `hermes-data` ไม่ได้อยู่ใน git repo ใด (อยู่นอก `hermes-anatomy`) · ถ้า key หลุด: ลบ (revoke) ที่ Console แล้วสร้างใหม่ รัน `hermes setup model` อีกรอบ (wizard ถามว่าจะใช้ key เดิมหรือใส่ใหม่ `model_setup_flows.py:882`)
**Docker สองความหมาย:** บทนี้ยังเป็น (ก) Hermes รันอยู่ใน Docker · wizard ส่วน `terminal` ที่ข้ามไปคือที่ตั้ง (ข) Hermes ใช้ Docker เป็น terminal backend ซึ่งต้องคุยเรื่องความเสี่ยงของ docker socket ก่อน (บท 44)


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/22-setup-wizard.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b40`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **เบราว์เซอร์ → Anthropic Console (platform.claude.com)** (สร้าง API key): API key คือรหัสที่บอก provider ว่าใครเรียกใช้และเก็บเงินบัญชีไหน ใครถือก็ใช้เงินคุณได้ · *เปรียบเทียบ:* เหมือนบัตรเติมน้ำมันของบริษัท
2. **CMD (cmd.exe) → docker compose (CLI)** (docker compose exec hermes hermes setup model): TTY เปิดให้อัตโนมัติจาก CMD
3. **docker compose (CLI) → hermes-docker\.env (ของ compose)** (.env ไฟล์ที่ 1 (ของ compose)): compose ใช้ไฟล์นี้กรอกช่องว่างใน compose.yaml แล้วจบ ตัวไฟล์ไม่ได้ถูกส่งเข้า container · *เปรียบเทียบ:* เลขาใช้สมุดโน้ตของตัวเองกรอกใบสั่งงาน ช่างไม่เคยเห็นสมุด
4. **docker compose (CLI) → hermes shim (/opt/hermes/bin/hermes)** (exec เข้า container): เป็น root แล้ว shim สลับเป็น hermes (`hermes-exec-shim.sh:71`)
5. **hermes shim (/opt/hermes/bin/hermes) → hermes setup model (wizard)** (wizard ส่วน model): `_run_setup_section()` `setup.py:612` → `select_provider_and_model()` `main.py:1774` → `_model_flow_anthropic()`
6. **hermes setup model (wizard) → hermes-data\.env ↔ /opt/data/.env** (.env ไฟล์ที่ 2 (ของ Hermes)): `save_anthropic_api_key()` → `save_env_value()` ต่อท้าย 2 บรรทัด
7. **hermes setup model (wizard) → hermes-data\config.yaml** (config.yaml): `model.provider` / `model.default` (ไม่ลับ)
8. **load_hermes_dotenv() → hermes-data\.env ↔ /opt/data/.env** (ทุกโปรแกรม hermes โหลด .env ตอนเริ่ม): ทุกครั้งที่ Hermes เริ่ม มันอ่าน .env ของตัวเองแล้วทับตัวแปรชื่อซ้ำ ไฟล์นี้จึงเป็นคำตอบสุดท้าย · *เปรียบเทียบ:* พนักงานเชื่อสมุดคู่มือของร้านมากกว่าโน้ตที่แปะมาจากข้างนอก
9. **gateway (python, user hermes) → load_hermes_dotenv()** (gateway โหลดซ้ำทุกงาน): `gateway/run.py:1446` + watcher restart platform เมื่อ .env/config เปลี่ยน (`run_platform_reconcile.py:663`)
10. **gateway (python, user hermes) → CMD (cmd.exe)** (พร้อมคุยกับ Claude (บท 23)): `hermes status` = Provider Anthropic · ยังไม่ได้เรียก API จริง

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `ANTHROPIC_API_KEY` | string `sk-ant-api03-…` | API key แบบจ่ายตามใช้ของ Anthropic | wizard → `save_anthropic_api_key()` `config.py:2629` | `load_hermes_dotenv()` → credential pool | `/opt/data/.env` | `hermes-data\.env` (บรรทัด ~544) |
| `OPENROUTER_API_KEY` / `OPENAI_API_KEY` / `GOOGLE_API_KEY` / ... | string `sk-or-…` / `sk-proj-…` / `AIza…` | API key ของ provider อื่น (ตาราง 2.1) หนึ่งบรรทัดต่อ provider | wizard → `save_env_value()` `config.py:2551` | `load_hermes_dotenv()` → credential pool | `/opt/data/.env` | `hermes-data\.env` |
| `ANTHROPIC_TOKEN` | string (ว่าง) | ช่องของ OAuth (Claude Pro/Max) ถูกล้างเมื่อใช้ API key | `_write_anthropic_slots()` `config.py:2611` | Hermes (ถ้ามีค่า) | `/opt/data/.env` | `hermes-data\.env` |
| `model.provider` | string | `auto` → `anthropic` / `openrouter` / `openai-api` / `gemini` ... | wizard `_finish_model()` | Hermes ตอนเลือก provider | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| `model.default` | string | ชื่อ model ตั้งต้น `claude-sonnet-5-5` | wizard | agent, gateway (`Model context warmed`) | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| `model.base_url` | URL | Anthropic: ถูกลบ (ใช้ URL ในโค้ด) · OpenRouter / OpenAI / Google: ตั้งเป็น URL ของเจ้านั้น (2.1) | wizard `drop_base_url=True` `model_setup_flows.py:898` | - | - | - |
| `config.yaml.pre-setup.<เวลา>` | สำเนา YAML | config ก่อน wizard แก้ ใช้ย้อนกลับ | `backup_config()` `config_backups.py:44` | คุณ (copy กลับ) | `/opt/data/backups/config/` | `hermes-data\backups\config\` |
| credential pool (`auth list`) | รายการต่อ provider: ชื่อ, ชนิด, `id`, priority, ที่มา | credential ที่ Hermes รวมได้ `id` คำนวณจาก key ไม่โชว์ key | Hermes ตอนโหลด | `hermes auth list` | ในหน่วยความจำ | - |
| `HERMES_IMAGE` / `HERMES_DATA` | string | ค่าของ compose (ไฟล์ที่ 1) | คุณ (บท 20) | `docker compose` บน Windows เท่านั้น | ไม่มี (printenv ได้ exit 1) | `hermes-docker\.env` |
| `HERMES_TIMEZONE` | IANA tz | ส่งเข้า container ผ่าน `environment:` | `compose.yaml` v3 | Hermes (`hermes_time.py:87`) | env ของ container | `hermes-docker\compose.yaml` |
| `prior_exit` | `clean` / `unclean` / `unknown` | การปิดครั้งก่อนเรียบร้อยไหม | `container_boot.py:445` | คุณ | `/opt/data/logs/container-boot.log` | `hermes-data\logs\container-boot.log` |
| `Model context warmed` | log INFO | model ที่ gateway ใช้ + context length | `gateway/run.py:982` | คุณ | `/opt/data/logs/gateway.log` | `hermes-data\logs\gateway.log` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `hermes_cli/subcommands/setup.py:17` · `hermes_cli/setup.py:79` (`is_interactive_stdin()`), `:379` (`setup_model_provider()`), `:602` (`run_setup_wizard()`), `:612` (`_run_setup_section()`), `:627`, `:683`, `:695`
- `hermes_cli/main.py:1665` (`_PROVIDER_MODEL_FLOWS`), `:1676`, `:1774` (`select_provider_and_model()`) · `hermes_cli/auth.py:175` (`_REGISTRY_ROWS`) · `hermes_cli/status.py:82-91` · `hermes_cli/models_catalog_static.py:510`
- `hermes_cli/model_setup_flows.py:820` (`_anthropic_authenticate()`), `:832`, `:839`, `:846` (`_model_flow_anthropic()`), `:882`, `:898`, `:35` (`_prompt_base_url_override()`), `:54` (`_model_flow_openrouter()`), `:744` (`_model_flow_api_key_provider()`)
- `hermes_cli/config.py:467` (`get_env_path()`), `:2254` (`save_config()`), `:2424` (`_write_env_lines()`), `:2551` (`save_env_value()`), `:2611`, `:2629` (`save_anthropic_api_key()`), `:3142` (`set_config_value()`)
- `hermes_cli/env_loader.py:966` (`_load_user_dotenv()`), `:986` (`load_hermes_dotenv()`), `:1063` · `agent/credential_pool.py:2589` (`get_env_prefer_dotenv()`)
- `gateway/run.py:982`, `:1443`, `:1446` · `gateway/run_platform_reconcile.py:5`, `:210`, `:663`
- `docker/hermes-exec-shim.sh:54`, `:71` · `Dockerfile:527` · `hermes_cli/config_backups.py:44` · `hermes_cli/container_boot.py:435`
- docs `website/docs/user-guide/docker.md:553` (ขัดกับโค้ด), `:791`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ยังไม่ได้ทดสอบบน Windows · CMD ธรรมดา หน้าต่างเดียวตลอด · เปิด Docker Desktop ให้ Engine running ก่อน · ขั้นที่ 2-28 อยู่ที่ `D:\hermes-learn\hermes-docker` (ยกเว้นขั้นที่ 14 ในเบราว์เซอร์)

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
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD จำว่าอยู่ที่ไหน คำสั่งต่อไปจะหา `compose.yaml` และ `.env` ที่นี่

#### ขั้นที่ 2: ดูสถานะที่บท 21 ทิ้งไว้ 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า container ยังอยู่ (stop ไม่ใช่ down) และจำเลข Exited ไว้เทียบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose ps -a
   ```
4. **อธิบาย:** `ps` = รายการ container ของ project นี้ · `-a` = รวมตัวที่หยุดแล้ว · บท 21 จบด้วย `stop` จึงควรเห็น `Exited (137)` บนเครื่องคุณ (cloud ได้ `Exited (0)`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** แถวเดียว STATUS ขึ้นต้นด้วย `Exited` (ตัวเลขในวงเล็บแปะมาด้วย)
   ```text
   NAME                    IMAGE                                          COMMAND                  SERVICE   CREATED        STATUS                        PORTS
   hermes-learn-hermes-1   nousresearch/hermes-agent:v0.23.6@sha256:0b…   "/opt/hermes/docker/…"   hermes    xx hours ago   Exited (137) xx hours ago
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีแถวเลย = เคย `down` ไปแล้ว ไม่เป็นไร ใช้ `docker compose up -d` แทนขั้นถัดไป (ข้อมูลใน hermes-data ยังอยู่) · `error during connect` = เปิด Docker Desktop ให้ขึ้น Engine running ก่อน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอรายการ): compose อ่าน `compose.yaml` + `.env` เพื่อรู้ชื่อ project
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ถาม container ที่มี label ของ project): label `com.docker.compose.project=hermes-learn`

#### ขั้นที่ 3: เริ่ม container เดิม

1. **ทำไปเพื่ออะไร:** ปลุก Hermes ตัวเดิมขึ้นมา (ไม่สร้างใหม่) ข้อมูลทุกอย่างจากบท 21 ยังอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose start
   ```
4. **อธิบาย:** `start` = เริ่ม container ที่มีอยู่แล้ว (ต่างจาก `up -d` ที่สร้างใหม่ถ้าไม่มี) · บูตครั้งนี้ผ่าน s6 → stage2 → reconcile → gateway เหมือนบท 21 แต่ไม่ seed ทับไฟล์เดิม · เปลี่ยนอะไร: container กลับมาวิ่ง
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** `no container found` / `has no container to start` = เคย `down` ไปแล้ว ใช้ `docker compose up -d` · undo: `docker compose stop`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6-overlay /init (PID 1) → container_boot.py (02-reconcile-profiles) → hermes-data ↔ /opt/data (bind) → gateway (python, user hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่งเริ่ม): ไม่อ่าน image ใหม่ ไม่สร้าง container
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (start container เดิม): ชั้นเขียนได้ของ container เดิมยังอยู่
   - ③ **Docker Engine (WSL2) → s6-overlay /init (PID 1)** (/init เริ่มใหม่): ลำดับเดียวกับบท 21
   - ④ **s6-overlay /init (PID 1) → container_boot.py (02-reconcile-profiles)** (reconcile อ่าน intent): `gateway_state.json` ยังจำ `desired_state: running`
   - ⑤ **container_boot.py (02-reconcile-profiles) → hermes-data ↔ /opt/data (bind)** (จดบรรทัดบูตใหม่): ต่อท้าย `container-boot.log` พร้อม `prior_exit` (ขั้นที่ 5)
   - ⑥ **s6-overlay /init (PID 1) → gateway (python, user hermes)** (เริ่ม gateway): gateway โหลด `/opt/data/.env` ตอนเริ่ม (`gateway/run.py:1443`)

#### ขั้นที่ 4: เช็กว่า Hermes รันอยู่ 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า container ขึ้น Up ก่อนคุยกับมัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose ps
   ```
4. **อธิบาย:** ไม่มี `-a` = แสดงเฉพาะตัวที่รันอยู่ · รอราว 20 วินาทีหลัง start ให้ gateway ขึ้นครบ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** STATUS ขึ้นต้นด้วย `Up`
   ```text
   NAME                    IMAGE                                          COMMAND                  SERVICE   CREATED        STATUS          PORTS
   hermes-learn-hermes-1   nousresearch/hermes-agent:v0.23.6@sha256:0b…   "/opt/hermes/docker/…"   hermes    xx hours ago   Up 20 seconds
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีแถว = container ล้มทันที ดู `docker compose logs --tail 50` แล้วแปะกลับมา · STATUS `Restarting` = ล้มวน ดู log แบบเดียวกัน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอรายการตัวที่รัน): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตอบสถานะ): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 5: ปิดคำถามค้างบท 21: Exited (137) ทำข้อมูลเสียไหม 📋

1. **ทำไปเพื่ออะไร:** ดูว่า Hermes จดการปิดครั้งก่อนว่า clean หรือไม่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\logs\container-boot.log
   ```
4. **อธิบาย:** `type` = พิมพ์เนื้อไฟล์ข้อความออกจอ · ไฟล์นี้ `container_boot.py` เขียน 1 บรรทัดต่อการบูต (`hermes_cli/container_boot.py:445`) · `prior_exit=` บอกว่าการปิดครั้งก่อนเรียบร้อยไหม: `clean` = gateway ปิดตัวเองครบก่อนโดน kill · บรรทัดสุดท้ายคือบูตเมื่อกี้ (หลัง stop ของบท 21) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดสุดท้ายควรเป็น `prior_exit=clean` (ผลจาก cloud ด้านล่างเป็นบูต 1 + บูตหลัง stop) · ถ้าใช่ แปลว่า 137 บน Windows มาจากขั้นปิดของ container หลัง gateway ปิดเสร็จแล้ว ข้อมูลไม่เสีย (สาเหตุของ 137 ยังไม่ยืนยัน)
   ```text
   2026-12-09T02:53:07+0000 profile=default prior_state=running action=started prior_exit=unknown folded_into_root=False
   2026-12-09T02:53:56+0000 profile=default prior_state=running action=started prior_exit=clean folded_into_root=False
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `prior_exit=unclean` = gateway ไม่ได้ปิดเรียบร้อยครั้งก่อน แปะบรรทัดนั้นมา (Hermes ยังบูตต่อได้ ไม่ต้องแก้อะไร) · `The system cannot find the file specified.` = พิมพ์ path ผิด เช็ก `dir D:\hermes-learn\hermes-data\logs`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → logs\container-boot.log
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (อ่านไฟล์จากฝั่ง Windows): ไม่ต้องเข้า container เพราะ bind mount
   - ② **Windows (dir / type / findstr) → logs\container-boot.log** (เปิดไฟล์บน D:): ทุกครั้งที่ container บูต Hermes จดหนึ่งบรรทัดว่าครั้งก่อนปิดแบบเรียบร้อย (clean) หรือดับกลางคัน (unclean) จึงใช้ตอบได้ว่า 137 ทำของเสียไหม · *เปรียบเทียบ:* เหมือนสมุดส่งเวรที่เขียนว่า "กะที่แล้วปิดร้านเรียบร้อย" ก่อนกะใหม่เริ่ม

#### ขั้นที่ 6: ดูสถานะก่อนใส่ key 📋

1. **ทำไปเพื่ออะไร:** บันทึกภาพ "ก่อน": ยังไม่มี provider ไหนเชื่อมต่อ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes status
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `hermes status` = สรุปสถานะ (บท 21) · `Providers: none connected` = ยังไม่มี credential ของ provider ไหน · `Model` = ค่า `model.default` ตั้งต้นใน `config.yaml` (เขียนแบบ OpenRouter จึงยังใช้กับ Anthropic ไม่ได้) · บรรทัด `⚠ install out of sync (pnpm ...)` ขึ้นทุกครั้ง ไม่เป็นไร (บท 21) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
     Model:        anthropic/claude-opus-4.6
     Provider:     Auto
     Providers:    none connected
     Gateway:      ✓ running
     Platforms:    api_server
     Jobs:         0
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `service "hermes" is not running` = ยังไม่ได้ start (ขั้นที่ 3) · `Providers:` ไม่ใช่ none = มีคนใส่ key ไว้แล้ว แปะบรรทัดนั้นมา (ห้ามแปะ key)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (อ่านค่าตั้ง): `model.default`, `model.provider: auto`
   - ⑥ **hermes-data\config.yaml → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 7: ดู .env ของ compose (ไฟล์ที่ 1)

1. **ทำไปเพื่ออะไร:** ทวนว่าไฟล์นี้มีแค่ค่าที่ไม่ลับสำหรับ compose
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type .env
   ```
4. **อธิบาย:** `.env` ในโฟลเดอร์ปัจจุบัน = `D:\hermes-learn\hermes-docker\.env` ที่คุณเขียนในบท 20 · **compose** อ่านไฟล์นี้เพื่อแทน `${HERMES_IMAGE}` และ `${HERMES_DATA}` ใน `compose.yaml` แล้วก็จบหน้าที่ ค่าเหล่านี้ไม่ได้ถูกส่งเข้า container (พิสูจน์ในขั้นถัดไป) · ไฟล์นี้ปลอดภัยที่จะแปะ (ไม่มีความลับ) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 4 บรรทัดตามที่เขียนในบท 20
   ```text
   # .env ของ compose (บท 20): ค่าที่ compose เอาไปแทน ${...} ใน compose.yaml
   # ห้ามใส่ API key ที่นี่ (API key ของ Hermes อยู่ใน D:\hermes-learn\hermes-data\.env บท 22)
   HERMES_IMAGE=nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b
   HERMES_DATA=D:\hermes-learn\hermes-data
   ```
6. **ถ้า error:** ขึ้นเนื้อยาวหลายร้อยบรรทัด = อยู่ผิดโฟลเดอร์ (เปิด .env ของ Hermes) **หยุด อย่าแปะ** แล้ว `cd /d D:\hermes-learn\hermes-docker`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes-docker\.env (ของ compose)
   - ① **CMD (cmd.exe) → hermes-docker\.env (ของ compose)** (อ่านไฟล์): ไฟล์ของ compose ไม่ใช่ของ Hermes

#### ขั้นที่ 8: ถาม container: รู้จัก HERMES_IMAGE ไหม

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่า `.env` ของ compose ไม่ได้ไหลเข้า container
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes printenv HERMES_IMAGE
   ```
4. **อธิบาย:** `printenv <ชื่อ>` = พิมพ์ค่าของ environment variable ชื่อนั้นใน process ที่รัน (ไม่ผ่าน shim เพราะไม่ใช่คำสั่ง `hermes`) · ไม่มีตัวแปรนี้ = ไม่พิมพ์อะไรและจบด้วยรหัส 1 · เพราะ compose ใช้ `.env` แค่**แทนค่าในไฟล์ compose** (interpolation) ส่วนที่ส่งเข้า container มีแค่ที่เขียนใน `environment:` (บท 12) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ไม่มี output เลย (บรรทัดว่าง แล้วกลับมาที่ prompt)
6. **ถ้า error:** ได้ชื่อ image ออกมา = compose.yaml มี `env_file: .env` หรือ `environment: HERMES_IMAGE` แปะ `type compose.yaml` มา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\.env (ของ compose) → Docker Engine (WSL2) → printenv (root)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes-docker\.env (ของ compose)** (อ่าน .env ของ compose): ใช้แทน `${...}` ใน compose.yaml เท่านั้น
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (exec): env ของ container มาจาก image + `environment:` เท่านั้น
   - ④ **Docker Engine (WSL2) → printenv (root)** (หา HERMES_IMAGE): compose เอาค่าจาก .env ของมันไปเติมช่องว่างในไฟล์ compose.yaml เหมือนกรอกแบบฟอร์ม แล้วส่งแค่ฟอร์มที่กรอกเสร็จให้ Docker ตัว .env เองไม่ได้ถูกส่งเข้าไปใน container · *เปรียบเทียบ:* เหมือนเลขาที่ใช้สมุดโน้ตของตัวเองกรอกใบสั่งงาน แล้วส่งแค่ใบสั่งงานให้ช่าง ช่างไม่เคยเห็นสมุดโน้ตเล่มนั้น

#### ขั้นที่ 9: ดูรหัสจบของคำสั่งที่แล้ว 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า "ไม่มี output" แปลว่าไม่เจอตัวแปร ไม่ใช่คำสั่งพัง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   echo %ERRORLEVEL%
   ```
4. **อธิบาย:** `%ERRORLEVEL%` = ตัวแปรของ CMD ที่เก็บรหัสจบ (exit code) ของคำสั่งล่าสุด (PowerShell ใช้ `$LASTEXITCODE`) · `docker compose exec` ส่งรหัสจบของคำสั่งใน container กลับมาให้ · `0` = สำเร็จ, `1` = printenv ไม่เจอตัวแปร · ต้องรัน**ทันที**หลังขั้นที่ 8 (คำสั่งอื่นคั่นจะทับค่า) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   1
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ได้ `0` = มีคำสั่งอื่นคั่น ให้รันขั้นที่ 8 ใหม่แล้วตามด้วยขั้นนี้ทันที · ได้ `126` / `127` = พิมพ์ชื่อ printenv ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (แทนค่า %ERRORLEVEL%): CMD แทนค่าก่อนรัน echo

#### ขั้นที่ 10: ถาม container: รู้จัก HERMES_TIMEZONE ไหม

1. **ทำไปเพื่ออะไร:** เทียบกับตัวแปรที่ส่งเข้าไปจริงผ่าน `environment:`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes printenv HERMES_TIMEZONE
   ```
4. **อธิบาย:** `HERMES_TIMEZONE` อยู่ใน `environment:` ของ `compose.yaml` v3 (บท 20) จึงเข้า container จริง · สรุป: **ไฟล์ที่ 1** (`hermes-docker\.env`) = ของ compose ใช้แทนค่าในไฟล์ compose ไม่เข้า container · `environment:` = เข้า container · **ไฟล์ที่ 2** (`hermes-data\.env`) = Hermes อ่านเองจาก `/opt/data/.env` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   Asia/Bangkok
   ```
6. **ถ้า error:** ไม่มี output = `compose.yaml` ไม่มี `environment:` (ใช้ v3 ของบท 20)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → printenv (root)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → printenv (root)** (เจอ): exit 0

#### ขั้นที่ 11: ถาม Hermes: .env ของฉันอยู่ไหน (ไฟล์ที่ 2)

1. **ทำไปเพื่ออะไร:** ให้ Hermes บอกเองว่าอ่านความลับจากไฟล์ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config env-path
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `config env-path` = พิมพ์ path ของ `.env` ที่ Hermes ใช้ = `HERMES_HOME/.env` (`hermes_cli/config.py:467` `get_env_path()`) · `HERMES_HOME` ใน image คือ `/opt/data` ซึ่ง bind กับ `D:\hermes-learn\hermes-data` → บน Windows คือ `D:\hermes-learn\hermes-data\.env` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   /opt/data/.env
   ```
6. **ถ้า error:** `unrecognized arguments` = พิมพ์ `env-path` ผิด (มีขีดกลาง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลกลับมาที่จอ): get_hermes_home() / ".env"

#### ขั้นที่ 12: นับบรรทัด .env ของ Hermes (ก่อน) 📋

1. **ทำไปเพื่ออะไร:** ได้ตัวเลขไว้เทียบหลังใส่ key โดยไม่ต้องเปิดดูความลับ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   find /c /v "" D:\hermes-learn\hermes-data\.env
   ```
4. **อธิบาย:** `find` ของ CMD (ไม่ใช่ find ของ Linux) · `/c` = นับจำนวนบรรทัดที่ตรง · `/v ""` = บรรทัดที่**ไม่**ตรงกับข้อความว่าง = ทุกบรรทัด · ผลจึงเป็นจำนวนบรรทัดทั้งไฟล์ **ไม่พิมพ์เนื้อไฟล์** · บท 21 บอกว่า 543 บรรทัด (542 จาก `.env.example` + `API_SERVER_KEY`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ตัวเลขท้ายบรรทัด (cloud = 543)
   ```text
   ---------- D:\HERMES-LEARN\HERMES-DATA\.ENV: 543
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `FIND: Parameter format not correct` = ลืมเครื่องหมายคำพูดคู่ `""` · `File not found` = path ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (find.exe): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\.env ↔ /opt/data/.env** (นับบรรทัด): อ่านทั้งไฟล์แต่พิมพ์แค่ตัวเลข

#### ขั้นที่ 13: เช็กว่ามี API key ของ provider ไหนหรือยัง (ก่อน) 📋

1. **ทำไปเพื่ออะไร:** ตอบแค่ใช่/ไม่ใช่ โดยค่า key ไม่ขึ้นจอ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /r /b /c:"[A-Z_]*_API_KEY=" /c:"HF_TOKEN=" D:\hermes-learn\hermes-data\.env > nul && echo HAS KEY || echo NO KEY
   ```
4. **อธิบาย:** `findstr /r` = ใช้รูปแบบ (regular expression) · `/b` = ต้องอยู่ต้นบรรทัด · `/c:"[A-Z_]*_API_KEY="` = ชื่อตัวแปรอะไรก็ได้ (ตัวอักษรกับ `_`) ที่ลงท้ายด้วย `_API_KEY=` เช่น `ANTHROPIC_API_KEY=`, `OPENROUTER_API_KEY=`, `OPENAI_API_KEY=`, `GOOGLE_API_KEY=` (`API_SERVER_KEY` ของบท 21 ไม่เข้าเพราะไม่ได้ลงท้ายแบบนี้; ระวัง: `[A-Z]` ของ findstr จับตัวพิมพ์เล็กด้วย) · `/c:"HF_TOKEN="` = เงื่อนไขที่สอง สำหรับ Hugging Face ซึ่งใช้ชื่อ `HF_TOKEN` (มีหลาย `/c:` = เจออันไหนก็นับ) · `> nul` = ทิ้งบรรทัดที่เจอ (ซึ่งมี key) ไม่ให้ขึ้นจอ · `&&` = ทำต่อเมื่อเจอ · `||` = ทำต่อเมื่อไม่เจอ · ใช้ `&&`/`||` ต่อกันตรงนี้โดยตั้งใจเพื่อได้คำตอบบรรทัดเดียว · `.env.example` ของ v0.23.6 มีแต่บรรทัดที่ขึ้นต้นด้วย `#` จึงไม่นับ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   NO KEY
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `HAS KEY` = มี key อยู่แล้ว (เคยใส่เอง) ไม่เป็นไร ทำต่อได้ wizard จะถามว่าจะใช้ตัวเดิมหรือใส่ใหม่ · ขึ้นตัว key บนจอ = ลืม `> nul` **ห้ามแปะ** และควรเปลี่ยน key ใหม่ถ้าจอถูกแชร์ · `FINDSTR: Cannot open ...` แล้วตามด้วย `NO KEY` = path ผิด ผล NO KEY ใช้ไม่ได้ เช็ก path แล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (findstr): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\.env ↔ /opt/data/.env** (หาบรรทัด): ไม่เจอ → รหัส 1 → ทำฝั่ง `||`

#### ขั้นที่ 14: สร้าง API key ที่เว็บของ provider ที่เลือก

1. **ทำไปเพื่ออะไร:** ได้ key สำหรับให้ Hermes เรียก model (คิดเงินตามการใช้) เลือก provider ได้หนึ่งเจ้า · **ใช้ Claude Pro/Max (ข้อ 1) แทน key: ข้ามขั้นที่ 14-15 ไปทำ 15ก-15ค**
2. **เปิดที่ไหน:** [เบราว์เซอร์] อยู่ที่: `เว็บของ provider (ตามตารางข้างล่าง)` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```text
   Anthropic:        https://platform.claude.com/settings/keys
   OpenRouter:       https://openrouter.ai/keys
   OpenAI:           https://platform.openai.com/api-keys
   Google AI Studio: https://aistudio.google.com/app/apikey
   ```
4. **อธิบาย:** เปิดเฉพาะเว็บของ provider ที่คุณจะใช้ (เลือกเจ้าเดียวพอ ดูข้อเปรียบเทียบในหัวข้อ 2.1) · URL มาจากโค้ด: Anthropic `hermes_cli/model_setup_flows.py:832`, OpenRouter `:62`, Google `hermes_cli/config_defaults.py:2685`, OpenAI `https://platform.openai.com/api-keys` (URL เดียวกับที่ `hermes_cli/tools_config.py:156` ใช้ แต่บรรทัดนั้นเป็นของ voice tools ไม่ใช่ flow model) · ล็อกอิน → ปุ่มสร้าง key → ตั้งชื่อ เช่น `hermes-learn` → **คัดลอกทันที** (ส่วนใหญ่แสดง key เต็มครั้งเดียว) · **อย่าวางลง Notepad, แชต, issue หรือ PR** · แนะนำตั้งวงเงินใช้จ่าย (spend limit / credit limit) ก่อนใช้งาน · ชื่อปุ่ม/เมนูในหน้าเว็บ**ยังไม่ยืนยัน** (Claude เปิดหน้าเหล่านี้ไม่ได้) · หน้าตา key: Anthropic `sk-ant-...`, OpenRouter `sk-or-...`, OpenAI `sk-...` (มักเป็น `sk-proj-...`), Google `AIza...` · เปลี่ยนอะไร: บนบัญชีของ provider มี key ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ได้ key อยู่ใน clipboard · **ไม่ต้องแปะอะไรจากขั้นนี้** · บอก Claude แค่ว่าเลือก provider ไหน
6. **ถ้า error:** ต้องเติมเงิน/ผูกบัตรก่อนสร้าง key = ทำตามที่หน้าเว็บบอก · เผลอแปะ key ที่ไหน = กลับมาหน้านี้ลบ key ตัวนั้น (revoke) แล้วสร้างใหม่ ห้ามใช้ต่อ · undo: ลบ key ในหน้าเดียวกัน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** เบราว์เซอร์ → เว็บของ provider (Console / Dashboard)
   - ① **เบราว์เซอร์ → เว็บของ provider (Console / Dashboard)** (เปิดหน้า API keys): ล็อกอินบัญชีของคุณที่ provider ที่เลือก
   - ② **เว็บของ provider (Console / Dashboard) → เบราว์เซอร์** (สร้าง key): API key คือรหัสยาว ๆ ที่บอก provider ว่าใครเป็นคนเรียกใช้และจะเก็บเงินกับบัญชีไหน ใครถือรหัสนี้ก็ใช้เงินในบัญชีคุณได้ จึงต้องเก็บเป็นความลับ · *เปรียบเทียบ:* เหมือนบัตรเติมน้ำมันของบริษัท ใครถือบัตรก็เติมได้และบิลมาที่บริษัท

#### ขั้นที่ 15: รัน setup wizard ส่วน model (เลือก provider ของคุณ) 📋

1. **ทำไปเพื่ออะไร:** ให้ Hermes ถามทีละข้อ แล้วเขียน key ลง `.env` และ provider/model ลง `config.yaml` ให้เอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes setup model
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `docker compose exec` เปิด **TTY** (หน้าจอโต้ตอบ) ให้อัตโนมัติเมื่อรันจาก CMD จึงใช้ลูกศรเลือกเมนูได้ (wizard เช็ก `is_interactive_stdin()` `hermes_cli/setup.py:79`, ไม่มี TTY = ขึ้น `Non-interactive mode` แล้วจบ `:695`) · `setup model` = รันเฉพาะส่วน Model & Provider (`hermes_cli/subcommands/setup.py:17`, `_run_setup_section()` `setup.py:612`) ไม่ต้องผ่านส่วน terminal/gateway/tools ที่ยังไม่เรียน · **ทำตามแบบของ provider ที่เลือก (หน้าจอจริงของทุกแบบอยู่ในหัวข้อ 2.1):** เลื่อนลูกศรลงจนลูกศร `→` ชี้ชื่อ provider แล้ว Enter (เครื่องที่ยังไม่เคยตั้ง: OpenRouter = ลง 2, Anthropic = ลง 6, OpenAI = ลง 7, Google AI Studio = ลง 14 **ถ้าเคยตั้ง provider แล้ว ลำดับเมนูจะเปลี่ยน ให้ดูชื่อเป็นหลัก**) → (Anthropic: พิมพ์ `2` Enter · OpenAI: เลือก `OpenAI API` ไม่ใช่ ChatGPT Subscription) → **คลิกขวา**ในหน้าต่าง CMD เพื่อวาง key (จอขึ้นเป็น `*`) แล้ว Enter → (ถ้าถาม `Base URL [...]` เช่น OpenAI / Google ให้กด Enter เฉย ๆ) → เลือก model ด้วยลูกศร (กด `/` เพื่อพิมพ์ค้นหาได้) → Enter ที่ `medium` · ตัวอย่างข้างล่างคือ Anthropic เลือก `claude-sonnet-5-5` · เปลี่ยนอะไร: `hermes-data\.env` (+1 บรรทัด หรือ +2 สำหรับ Anthropic), `config.yaml` (provider/model/base_url), สำเนา `backups\config\config.yaml.pre-setup.*`
5. **ผลที่ควรเห็น:** หน้าจอจริงจาก cloud ของทางเลือก A (Anthropic) ด้วย key ปลอม (wizard ไม่ตรวจ key) · ทางเลือก B-D ดูหัวข้อ 2.1 · ลูกศร `←` คือคำอธิบายของบทเรียน ไม่ได้ขึ้นจริง · แปะได้ทั้งหน้าจอ (key ขึ้นเป็น `*`) หรือแค่บรรทัดที่ขึ้นต้นด้วย `✓` / `API key saved` / `Default model set to:`
   ```text
   ┌─────────────────────────────────────────────────────────┐
   │     ☤ Hermes Setup — Model & Provider                   │
   └─────────────────────────────────────────────────────────┘
   
   ◆ Inference Provider
     Choose how to connect to your main chat model.
        Guide: https://hermes-agent.nousresearch.com/docs/integrations/providers
   
   No provider is set up yet — pick one below. (Nous Portal works without an API key.)
   
     Current model:    anthropic/claude-opus-4.6
     Active provider:  none
   
   Select provider:  ↑↓ navigate  ENTER/SPACE select  ESC cancel
      (●) Nous Portal (Everything your agent needs, 300+ models with bundled tool use)
      (○) Fireworks AI (OpenAI-compatible direct model API)
      (○) OpenRouter (Pay-per-use API aggregator)
      (○) Mixture of Agents (named presets; aggregator acts after reference models)
      (○) NovitaAI (Cloud: Model API, Agent Sandbox, GPU Cloud)
      (○) LM Studio (Local desktop app with built-in model server)
    → (○) Anthropic (Claude models via API key or Claude Code)      ← ลูกศรลง 6 ครั้ง แล้ว Enter
      ... (อีกราว 35 รายการ)
   
     Choose authentication method:
   
       1. Claude Pro/Max subscription (OAuth login)
       2. Anthropic API key (pay-per-token)
       3. Cancel
   
     Choice [1/2/3]: 2
   
     Get an API key at: https://platform.claude.com/settings/keys
   
     API key (sk-ant-...): ****************************************      ← คลิกขวาเพื่อวาง แล้ว Enter
     ✓ API key saved.
   
   Select default model:  ↑↓ navigate  ENTER/SPACE select  / search  ESC cancel  ← previous
      (●) claude-fable-5-2
      (○) claude-fable-5-1
      (○) claude-fable-5
      (○) claude-opus-5-5
      (○) claude-opus-5
    → (○) claude-sonnet-5-5      ← ลูกศรลง 5 ครั้ง แล้ว Enter
      (○) claude-sonnet-5
      (○) claude-haiku-5-5
      ... (claude-opus-4-8 ถึง claude-haiku-4-5-20251001, Enter custom model name, Skip)
   Default model set to: claude-sonnet-5-5 (via Anthropic)
   
   Select reasoning effort:  ↑↓ navigate  ENTER/SPACE select  ESC cancel  ← previous
      (○) minimal
      (○) low
    → (●) medium  ← currently in use      ← Enter เลย
      (○) high
      ...
   Reasoning effort set to: medium
   
   ✓ Model & Provider configuration complete!
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `Non-interactive mode` = ไม่มี TTY: ห้ามใส่ `-T` และอย่ารันผ่าน pipe ให้รันใน CMD ตรง ๆ · บรรทัดแรก `⚠ install out of sync (pnpm: not installed or outdated)` = แค่คำเตือนตอนเริ่มโปรแกรม (`check_runtime()` `hermes_cli/venv_sync.py:52`) wizard ทำงานต่อได้ ไม่ต้องแก้ (ผลจริงบน Windows ของผู้เรียน และใน cloud ก็ขึ้นเหมือนกัน) · Anthropic แล้วเผลอกด `1` จนขึ้น `The 'claude' CLI is required for OAuth login.` และ `Setup-token (or Enter to cancel):` = กด Enter เฉย ๆ เพื่อยกเลิก แล้วรัน wizard ใหม่ เลือก `2` (ข้อ 1 อธิบายในหัวข้อ 2.2) · กดลูกศรแล้วขึ้น `^[[B` = terminal ไม่รองรับ ใช้ CMD หรือ Windows Terminal ธรรมดา · `WARNING: your terminal doesn't support cursor position requests (CPR).` ตอนถาม Base URL = ไม่เป็นไร กด Enter ต่อ · วาง key แล้วไม่ขึ้น `*` = ลองคลิกขวาอีกครั้ง (Ctrl+V ใช้ไม่ได้ใน CMD บางเครื่อง) · เผลอพิมพ์ URL ในช่อง Base URL = wizard เก็บลง `.env` เป็น `..._BASE_URL` รัน wizard ใหม่แล้วกด Enter ช่องนั้น หรือบอก Claude · เลือกผิด = กด Esc เพื่อยกเลิก แล้วรันใหม่ (ค่าที่บันทึกไปแล้ว wizard จะถามว่าใช้ต่อหรือใส่ใหม่) · undo: `copy` ไฟล์ `config.yaml.pre-setup.*` กลับ (ขั้นที่ 21) และลบบรรทัด key ด้วย `docker compose exec hermes hermes config unset <ชื่อตัวแปร>` เช่น `ANTHROPIC_API_KEY` (บรรทัด `ANTHROPIC_TOKEN=` ว่างเหลือไว้ได้) (ยังไม่ได้ทดสอบ)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes setup model (wizard) → backups\config\config.yaml.pre-setup.* → hermes-data\.env ↔ /opt/data/.env → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): TTY คือ "หน้าจอพิมพ์โต้ตอบ" ที่โปรแกรมรู้ว่ามีคนนั่งอยู่ กดลูกศรและเห็นเมนูได้ ถ้าไม่มี TTY (เช่นสั่งจากสคริปต์) wizard จะไม่ถามอะไรเลย · *เปรียบเทียบ:* เหมือนคุยโทรศัพท์สดกับพนักงาน เทียบกับส่งจดหมาย พนักงานถามกลับได้เฉพาะตอนคุยสด
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec แบบมี TTY): เทียบเท่า `docker exec -it`
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (root → hermes): `hermes-exec-shim.sh:71`
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes setup model (wizard)** (เริ่ม wizard): `run_setup_wizard()` `setup.py:602` → section `model`
   - ⑤ **hermes setup model (wizard) → backups\config\config.yaml.pre-setup.*** (สำรอง config ก่อน): ก่อนแก้อะไร wizard ถ่ายสำเนา config.yaml เก็บไว้ ถ้าตั้งค่าแล้วพัง คัดลอกสำเนากลับได้ · *เปรียบเทียบ:* เหมือนช่างถ่ายรูปสายไฟก่อนรื้อ จะได้ต่อกลับได้
   - ⑥ **hermes setup model (wizard) → CMD (cmd.exe)** (เมนู provider): `select_provider_and_model()` (`hermes_cli/main.py:1774`) → เลือก Anthropic → `_model_flow_anthropic()` (`model_setup_flows.py:846`)
   - ⑦ **CMD (cmd.exe) → hermes setup model (wizard)** (วาง key (ซ่อนเป็น *)): `_anthropic_authenticate()` `:820` ถามแบบ secret
   - ⑧ **hermes setup model (wizard) → hermes-data\.env ↔ /opt/data/.env** (เขียน key ลง .env): key ถูกเขียนลงไฟล์ .env ของ Hermes (ไฟล์ที่ 2) เป็นบรรทัดใหม่ท้ายไฟล์ ไม่ได้เขียนลง config.yaml และไม่ได้ส่งไปที่ไหน · *เปรียบเทียบ:* เหมือนจดรหัสลงสมุดรหัสส่วนตัวเล่มที่ล็อกไว้ ไม่ได้เขียนบนกระดานหน้าห้อง
   - ⑨ **hermes setup model (wizard) → hermes-data\config.yaml** (เขียน provider + model): `_finish_model()` ตั้ง `model.provider`, `model.default` และลบ `model.base_url` (ค่า OpenRouter เดิม)
   - ⑩ **hermes setup model (wizard) → CMD (cmd.exe)** (จบ): hermes setup model (wizard) → CMD (cmd.exe)

#### ขั้นที่ 15ก: (ทางเลือก ข้อ 1) สร้าง setup-token ของบัญชี Claude ใน container ชั่วคราว 📋

1. **ทำไปเพื่ออะไร:** ได้ setup-token (บัตรผ่านของบัญชี Claude Pro/Max) โดยไม่ต้องติดตั้ง Node หรือ Claude Code ลง Windows · **ทำ 15ก-15ค แทนขั้นที่ 14-15** ถ้าเลือกใช้ subscription
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker run --rm -it node:22-slim npx -y @anthropic-ai/claude-code setup-token
   ```
4. **อธิบาย:** `docker run` = สร้าง container ใหม่จาก image แล้วรันทันที (ต่างจาก `exec` ที่เข้า container ที่รันอยู่) · `--rm` = ลบ container ทิ้งเมื่อจบ token จึงไม่ค้างในเครื่อง · `-it` = เปิดหน้าจอโต้ตอบ (ต้องวางโค้ดจากเบราว์เซอร์กลับเข้าไป) · `node:22-slim` = image ทางการของ Node (Debian ตัวเล็ก) ดาวน์โหลดครั้งแรกราว 80 MB · `npx -y @anthropic-ai/claude-code` = ดาวน์โหลด Claude Code มารันครั้งเดียวไม่ติดตั้งถาวร (`-y` = ไม่ถามยืนยัน) · `setup-token` = login บัญชี Claude ผ่านเบราว์เซอร์ แล้วพิมพ์ token อายุยาวออกมา · คำสั่งนี้ไม่เกี่ยวกับ compose.yaml จะรันที่โฟลเดอร์ไหนก็ได้ · ทำไมต้องทำแยก: image ของ Hermes ไม่มีโปรแกรม `claude` (`run_oauth_setup_token()` `agent/anthropic_credentials.py:732` หาไม่เจอ → `FileNotFoundError` → ให้วาง token เอง `hermes_cli/main_provider_setup.py:841`) · ทำตามนี้: (1) รอดาวน์โหลด (2) ระบบขึ้นลิงก์ → ลากเมาส์เลือกลิงก์แล้วกด Enter เพื่อคัดลอก → วางในเบราว์เซอร์ (3) login บัญชี Claude ที่มี Pro/Max → กดอนุญาต (4) หน้าเว็บให้โค้ด → คัดลอก → คลิกขวาวางในหน้าต่าง CMD → Enter (5) จอแสดง token ที่ขึ้นต้น `sk-ant-oat01-` → ลากเลือก token ทั้งเส้นแล้วกด Enter เพื่อคัดลอก (**ยังไม่ต้องวางที่ไหน ห้ามวางลง Notepad/แชต**) · ข้อความบนจอและอายุ token **ยังไม่ยืนยัน** (cloud รันขั้นนี้ไม่ได้) · เปลี่ยนอะไร: บนเครื่องมี image `node:22-slim` เพิ่ม · บนบัญชี Claude มีการอนุญาตใหม่ 1 รายการ · ไม่แตะ hermes-data
5. **ผลที่ควรเห็น:** **ไม่ต้องแปะ token** · แปะแค่ว่าได้บรรทัดที่ขึ้นต้น `sk-ant-oat01-` หรือไม่ และข้อความภาษาอังกฤษรอบ ๆ (ลบตัว token ออกก่อน) · ถ้า error แปะข้อความ error · 📋 แปะผลนี้
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ให้ Engine running ก่อน · `npm ERR!` / `ETIMEDOUT` = ดาวน์โหลดไม่ได้ เช็กอินเทอร์เน็ต แล้วรันใหม่ · ลิงก์ยาวเกินบรรทัดแล้วคัดลอกไม่ครบ = ขยายหน้าต่าง CMD ให้กว้างขึ้น หรือใช้ Windows Terminal แล้วรันใหม่ · login แล้วบอกว่าบัญชีไม่มีสิทธิ์ = บัญชีไม่มี Pro/Max ใช้ขั้นที่ 14-15 (API key) แทน · เผลอแปะ token ที่ไหน = ถือว่าหลุด ไปยกเลิกการอนุญาตในหน้าตั้งค่าบัญชี Claude (ชื่อเมนู**ยังไม่ยืนยัน**) แล้วรันขั้นนี้ใหม่ · undo: ไม่มีอะไรค้างจาก `--rm` · ลบ image ได้ด้วย `docker image rm node:22-slim`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → container ชั่วคราว node:22-slim (claude setup-token) → npm registry (ดาวน์โหลด Claude Code) → เบราว์เซอร์ → claude.ai (หน้า login / อนุญาต)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `docker` (ไม่ใช่ `docker compose`) ไม่อ่าน compose.yaml
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (สร้าง container ชั่วคราว): `--rm -it` = ต่อหน้าจอโต้ตอบ จบแล้วลบ · ดึง image ถ้ายังไม่มี
   - ③ **Docker Engine (WSL2) → container ชั่วคราว node:22-slim (claude setup-token)** (เริ่ม container): รัน `npx` เป็นคำสั่งแรก
   - ④ **container ชั่วคราว node:22-slim (claude setup-token) → npm registry (ดาวน์โหลด Claude Code)** (npx ดาวน์โหลด Claude Code): npx คือตัวช่วยที่ดาวน์โหลดโปรแกรมของ Node มารันครั้งเดียว ไม่ติดตั้งถาวร · *เปรียบเทียบ:* เหมือนเช่าเครื่องมือมาใช้ครั้งเดียวแล้วคืน
   - ⑤ **container ชั่วคราว node:22-slim (claude setup-token) → CMD (cmd.exe)** (แสดงลิงก์ login): โปรแกรมใน container เปิดเบราว์เซอร์ของ Windows เองไม่ได้ จึงพิมพ์ลิงก์ให้คัดลอก
   - ⑥ **เบราว์เซอร์ → claude.ai (หน้า login / อนุญาต)** (login + อนุญาต): OAuth คือการให้โปรแกรมหนึ่งใช้บัญชีของเราได้โดยไม่ต้องบอกรหัสผ่าน เรา login ที่เว็บของเจ้าของบัญชีเอง แล้วเว็บออก "บัตรผ่าน" ให้โปรแกรมนั้น · *เปรียบเทียบ:* เหมือนฝากกุญแจสำรองที่เปิดได้แค่บางประตูให้แม่บ้าน แทนการให้กุญแจบ้านทั้งพวง
   - ⑦ **CMD (cmd.exe) → container ชั่วคราว node:22-slim (claude setup-token)** (วางโค้ดกลับ): คลิกขวาวางใน CMD แล้ว Enter
   - ⑧ **container ชั่วคราว node:22-slim (claude setup-token) → CMD (cmd.exe)** (ได้ token): คัดลอกเก็บไว้ (ห้ามแปะ) · container ถูกลบทันทีเมื่อจบ

#### ขั้นที่ 15ข: (ทางเลือก ข้อ 1) รัน wizard แล้ววาง setup-token 📋

1. **ทำไปเพื่ออะไร:** ให้ wizard เก็บ token ลง `hermes-data\.env` และตั้ง provider/model ใน `config.yaml`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes setup model
   ```
4. **อธิบาย:** คำสั่งเดียวกับขั้นที่ 15 ต่างกันแค่ตอบ `1` · ทำตามนี้: (1) ลูกศรลงจนลูกศรชี้ `Anthropic` แล้ว Enter (2) `Choice [1/2/3]:` พิมพ์ `1` Enter (3) ขึ้น `The 'claude' CLI is required for OAuth login.` = **ปกติ** ไม่ต้องติดตั้งอะไร (4) ที่ `Setup-token (or Enter to cancel):` คลิกขวาวาง token จากขั้น 15ก (จอขึ้นเป็น `*`) แล้ว Enter (5) เลือก model ด้วยลูกศร → Enter ที่ `medium` · wizard เก็บ token ด้วย `save_anthropic_oauth_token()` (`hermes_cli/config.py:2619`) ซึ่งเขียน `ANTHROPIC_TOKEN=token` และ**ล้าง** `ANTHROPIC_API_KEY=` ให้ว่าง (`_write_anthropic_slots()` `:2611`) · เปลี่ยนอะไร: `hermes-data\.env` (+2 บรรทัด), `config.yaml` (provider/model), สำเนา `backups\config\config.yaml.pre-setup.*`
5. **ผลที่ควรเห็น:** หน้าจอจริงจาก cloud (token ปลอม: wizard ไม่ตรวจ token ตอนนี้) · แปะได้ทั้งหน้าจอ (token ขึ้นเป็น `*`) หรือแค่บรรทัด `✓ Setup-token saved.` กับ `Default model set to:`
   ```text
     Choose authentication method:
   
       1. Claude Pro/Max subscription (OAuth login)
       2. Anthropic API key (pay-per-token)
       3. Cancel
   
     Choice [1/2/3]: 1
   
     Running 'claude setup-token' — follow the prompts below.
     A browser window will open for you to authorize access.
   
     The 'claude' CLI is required for OAuth login.
   
     To install and authenticate:
   
       1. Install Claude Code:  npm install -g @anthropic-ai/claude-code
       2. Run:                  claude setup-token
       3. Follow the browser prompts to authorize
       4. Re-run:               hermes model
   
     Or paste an existing setup-token now (sk-ant-oat-...):
   
     Setup-token (or Enter to cancel): *****************************
     ✓ Setup-token saved.
   
   Select default model:  ...  ← เลือกด้วยลูกศร
   Default model set to: claude-sonnet-5-5 (via Anthropic)
   Reasoning effort set to: medium
   ✓ Model & Provider configuration complete!
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `Cancelled — install Claude Code and try again.` = กด Enter ตอนช่อง token ว่าง วาง token ใหม่แล้วลองอีกครั้ง · วางแล้วไม่ขึ้น `*` = คลิกขวาอีกครั้ง · เคยใส่ API key ไว้แล้ว = wizard ถามว่าจะใช้ credential เดิมหรือใส่ใหม่ เลือกใส่ใหม่ (`model_setup_flows.py:882`) · key เดิมจะถูกล้างเป็นค่าว่าง · undo: รัน wizard ใหม่แล้วเลือก `2` ใส่ API key (token ถูกล้างให้ว่างเอง `config.py:2629`) หรือ `docker compose exec hermes hermes config unset ANTHROPIC_TOKEN` (ยังไม่ได้ทดสอบ)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes setup model (wizard) → hermes-data\.env ↔ /opt/data/.env → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): เหมือนขั้นที่ 15 (มี TTY)
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec แบบมี TTY): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (root → hermes): `hermes-exec-shim.sh:71`
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes setup model (wizard)** (เลือก Anthropic → 1): `_anthropic_authenticate()` `model_setup_flows.py:820` → `_run_anthropic_oauth_flow()` `main_provider_setup.py:793`
   - ⑤ **hermes setup model (wizard) → CMD (cmd.exe)** (หา claude ไม่เจอ → ขอ token): ข้อความนี้ดูเหมือน error แต่จริง ๆ คือทางที่สองที่โค้ดเตรียมไว้: ถ้าไม่มีโปรแกรม claude ในเครื่องนี้ ก็ให้วาง token ที่ได้จากที่อื่นแทน (เราได้มาจากขั้น 15ก)
   - ⑥ **CMD (cmd.exe) → hermes setup model (wizard)** (วาง token (ซ่อนเป็น *)): `_paste_token()` `main_provider_setup.py:811`
   - ⑦ **hermes setup model (wizard) → hermes-data\.env ↔ /opt/data/.env** (เขียน token ลง .env): `save_anthropic_oauth_token()` `config.py:2619` → ช่อง token ได้ค่า ช่อง key ถูกล้าง
   - ⑧ **hermes setup model (wizard) → hermes-data\config.yaml** (เขียน provider + model): `_finish_model()` เหมือนข้อ 2
   - ⑨ **hermes setup model (wizard) → CMD (cmd.exe)** (จบ): hermes setup model (wizard) → CMD (cmd.exe)

#### ขั้นที่ 15ค: (ทางเลือก ข้อ 1) ดูว่า .env มี ANTHROPIC_TOKEN (ไม่ดูค่า) 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่า token อยู่ในช่อง `ANTHROPIC_TOKEN` และรู้ว่า Hermes จะใช้ช่องนี้ก่อน key
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes sh -c "grep -n -E '^[A-Z_]+_(API_KEY|TOKEN)=' /opt/data/.env | cut -d= -f1"
   ```
4. **อธิบาย:** คำสั่งเดียวกับขั้นที่ 17 (อธิบายแต่ละท่อนไว้ที่นั่น) ค่าหลัง `=` ถูก `cut` ทิ้งใน container · ทั้งสองบรรทัดขึ้นเสมอ แต่ `ANTHROPIC_API_KEY` มีค่าว่าง · ตอนเรียก model Hermes เลือก `ANTHROPIC_TOKEN` ก่อน `ANTHROPIC_API_KEY` (`resolve_anthropic_token()` `agent/anthropic_credentials.py:703`, `:709`, `:714`) และเห็นว่าขึ้นต้น `sk-ant-oat` จึงส่งแบบ `Authorization: Bearer` พร้อมตัวตนแบบ Claude Code (`_is_oauth_token()` `:62`, `_auth_style()` `agent/anthropic_adapter.py:510`, `:525`) · **การหักโควตา:** ใช้งานผ่าน token นี้นับรวมกับการใช้ Claude Code ของบัญชีเดียวกัน (ผู้เรียนรายงาน · docs `providers.md:140` เขียนต่างออกไป ถือผลจริงเป็นหลัก) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เลขบรรทัดอาจต่าง ขอให้เห็นทั้งสองชื่อ · ขั้นที่ 16 จะนับได้ +2 เหมือน API key · ขั้นที่ 13 (`findstr`) จะตอบ `HAS KEY` เพราะดูแค่ชื่อ แม้ช่อง key ว่าง · ขั้นที่ 18 `auth list` ควรเห็น credential ของ anthropic (รูปแบบบรรทัด**ยังไม่ยืนยัน**)
   ```text
   544:ANTHROPIC_TOKEN
   545:ANTHROPIC_API_KEY
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มี `ANTHROPIC_TOKEN` = ขั้น 15ข ยังไม่ได้บันทึก รันใหม่ · ภายหลังคุยกับ Hermes แล้วได้ 401/403 หรือข้อความเรื่องสิทธิ์ของแพ็กเกจ = แปะข้อความ error กลับมา หรือกลับไปใช้ขั้นที่ 14-15 (API key)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → sh ใน container (root) → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec sh): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → sh ใน container (root)** (รันเป็น root): ไม่ใช่คำสั่ง hermes จึงไม่ผ่าน shim
   - ④ **sh ใน container (root) → hermes-data\.env ↔ /opt/data/.env** (grep แล้ว cut): เอาแต่ชื่อ
   - ⑤ **hermes-data\.env ↔ /opt/data/.env → CMD (cmd.exe)** (ลำดับที่ Hermes ใช้ภายหลัง): Hermes ดูช่อง token ก่อนเสมอ ถ้ามีค่าก็ใช้เลย และส่งไปแบบเดียวกับที่ Claude Code ส่ง จึงนับกับโควตาของ subscription

#### ขั้นที่ 16: นับบรรทัด .env ของ Hermes (หลัง) 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า wizard เพิ่มบรรทัดเข้าไปจริงโดยไม่เปิดดูค่า
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   find /c /v "" D:\hermes-learn\hermes-data\.env
   ```
4. **อธิบาย:** คำสั่งเดียวกับขั้นที่ 12 · **Anthropic เพิ่ม 2 บรรทัด:** `ANTHROPIC_API_KEY=...` และ `ANTHROPIC_TOKEN=` (ว่าง) `save_anthropic_api_key()` เขียนทั้งสองช่องเสมอ: ใส่ key ช่องหนึ่ง ล้างอีกช่อง (`hermes_cli/config.py:2611` `_write_anthropic_slots()`) เพื่อไม่ให้ token OAuth เก่าแย่งที่ · **provider อื่นเพิ่ม 1 บรรทัด** (เช่น `OPENROUTER_API_KEY=`, `OPENAI_API_KEY=`, `GOOGLE_API_KEY=`) ผ่าน `save_env_value()` (`config.py:2551`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** Anthropic = มากกว่าขั้นที่ 12 อยู่ 2 (545) · provider อื่น = มากกว่า 1 (544)
   ```text
   ---------- D:\HERMES-LEARN\HERMES-DATA\.ENV: 545
   ```
   📋 แปะผลนี้
6. **ถ้า error:** เท่าเดิม = wizard ไม่ได้บันทึก (กด Esc ก่อน `✓ API key saved.`) ทำขั้นที่ 15 ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (find.exe): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\.env ↔ /opt/data/.env** (นับบรรทัด): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 17: ดูชื่อตัวแปร key ที่เพิ่ม (ไม่ดูค่า) 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าเพิ่มบรรทัดไหน ชื่ออะไร โดยตัดค่าทิ้งก่อนขึ้นจอ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes sh -c "grep -n -E '^[A-Z_]+_(API_KEY|TOKEN)=' /opt/data/.env | cut -d= -f1"
   ```
4. **อธิบาย:** `sh -c "..."` = ให้ shell ใน container รันข้อความในเครื่องหมายคำพูดคู่ทั้งก้อน (ต้องมี sh เพราะมี `|`) · ข้างในใช้เครื่องหมายคำพูดเดี่ยว `'...'` ครอบรูปแบบของ grep (CMD ไม่ยุ่งกับของในเครื่องหมายคำพูดคู่ `^` `|` `(` จึงถึง sh ครบ) · `grep -n -E '^[A-Z_]+_(API_KEY|TOKEN)='` = หาบรรทัดที่ขึ้นต้นด้วยชื่อตัวพิมพ์ใหญ่ลงท้าย `_API_KEY=` หรือ `_TOKEN=` พร้อมเลขบรรทัด (`-E` = รูปแบบแบบขยาย ใช้ `+` `(|)` ได้) · `| cut -d= -f1` = ตัดที่ `=` เอาเฉพาะท่อนแรก **ค่า key ถูกตัดทิ้งก่อนออกจาก container** · คำสั่งนี้รันเป็น root (ไม่ผ่าน shim) อ่านไฟล์ 600 ได้ · ใช้ได้ทุก provider · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลของ Anthropic ด้านล่าง · OpenRouter: 544:OPENROUTER_API_KEY · OpenAI: 544:OPENAI_API_KEY · Google AI Studio: 544:GOOGLE_API_KEY · เลขบรรทัดอาจต่างถ้าไฟล์คุณไม่ใช่ 543 บรรทัด
   ```text
   544:ANTHROPIC_API_KEY
   545:ANTHROPIC_TOKEN
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ขึ้น `sk-ant-` บนจอ = พิมพ์ `cut` ไม่ครบ **ห้ามแปะ** · `sh: grep: not found` = แปะกลับมา (image v0.23.6 มี grep)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → sh ใน container (root) → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec sh): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → sh ใน container (root)** (รันเป็น root): ไม่ใช่คำสั่ง hermes จึงไม่ผ่าน shim
   - ④ **sh ใน container (root) → hermes-data\.env ↔ /opt/data/.env** (grep แล้ว cut): ค่าหลัง = ถูกตัดทิ้งใน container

#### ขั้นที่ 18: ถาม Hermes ว่าเห็น credential อะไร 📋

1. **ทำไปเพื่ออะไร:** ยืนยันจากมุมของ Hermes ว่าอ่าน key เจอ และมาจากไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes auth list
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `auth list` = รายการ credential ที่ Hermes รวบรวมได้ (credential pool) แยกตาม provider · `env:ANTHROPIC_API_KEY` = มาจากตัวแปรชื่อนี้ (โหลดจาก `.env`) · `id=` = รหัสย่อที่คำนวณจาก key ใช้อ้างถึง โดยไม่โชว์ key · `←` = ตัวที่จะใช้ก่อน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** id ของคุณจะต่างจากนี้ (คนละ key) · provider อื่นขึ้นชื่ออื่น เช่น `openrouter (1 credentials): #1 OPENROUTER_API_KEY ...`, `openai-api (1 credentials): #1 OPENAI_API_KEY ...`, `gemini (1 credentials): #1 GOOGLE_API_KEY ...`
   ```text
   anthropic (1 credentials):
     #1  ANTHROPIC_API_KEY    api_key id=25e682 priority=0 env:ANTHROPIC_API_KEY ←
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มี output = Hermes ไม่เห็น key: เช็กขั้นที่ 17 ว่ามีบรรทัด `ANTHROPIC_API_KEY`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\.env ↔ /opt/data/.env** (load_hermes_dotenv() อ่าน .env): `hermes_cli/env_loader.py:986`
   - ⑥ **hermes-data\.env ↔ /opt/data/.env → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 19: อ่าน model.provider จาก config

1. **ทำไปเพื่ออะไร:** เห็นว่า provider ถูกเก็บใน `config.yaml` ไม่ใช่ใน `.env`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get model.provider
   ```
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `config get <key>` = อ่านค่าเดียวจาก `config.yaml` แบบจุดคั่น (`model.provider` = หัวข้อ `model:` → `provider:`) · แบ่งหน้าที่: **config.yaml** = เลือกอะไร (provider, model) ไม่ลับ · **.env** = รหัสลับ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ค่าตาม provider: `anthropic` / `openrouter` / `openai-api` / `gemini`
   ```text
   anthropic
   ```
6. **ถ้า error:** `auto` = wizard ยังไม่ได้บันทึก ทำขั้นที่ 15 ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (อ่าน config.yaml): บรรทัด `provider: "anthropic"`
   - ⑥ **hermes-data\config.yaml → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 20: อ่าน model.default จาก config

1. **ทำไปเพื่ออะไร:** เห็นชื่อ model ที่ Hermes จะใช้ในบท 23
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get model.default
   ```
4. **อธิบาย:** เหมือนขั้นที่ก่อน · ชื่อ model เขียนตามแบบของ provider: Anthropic ใช้ขีด (`claude-sonnet-5-5`) ส่วน OpenRouter ขึ้นต้นด้วยชื่อบริษัทและใช้จุด (`anthropic/claude-opus-4.6` คือค่าตั้งต้นเดิม) · OpenRouter / OpenAI / Google ยังเก็บ `model.base_url` ด้วย (ดูได้ด้วย `config get model.base_url`) ส่วน Anthropic ลบทิ้ง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ชื่อที่คุณเลือกในขั้นที่ 15 · รูปแบบชื่อต่างกันตาม provider: Anthropic `claude-sonnet-5-5`, OpenRouter `anthropic/claude-sonnet-5.5` (มีชื่อบริษัทนำหน้า), OpenAI `gpt-...`, Google `gemini-...`
   ```text
   claude-sonnet-5-5
   ```
6. **ถ้า error:** `anthropic/claude-opus-4.6` = ยังเป็นค่าเดิม ทำขั้นที่ 15 ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (อ่าน config.yaml): บรรทัด `default: "claude-sonnet-5-5"`
   - ⑥ **hermes-data\config.yaml → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 21: ดูสำเนา config ที่ wizard ทำไว้ 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าย้อนกลับได้จากไฟล์ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   dir D:\hermes-learn\hermes-data\backups\config
   ```
4. **อธิบาย:** `config.yaml.pre-setup.<วันเวลา UTC>` = สำเนาที่ wizard ทำ**ก่อน**เขียน (`hermes_cli/setup.py:683`, `config_backups.py:44` `backup_config()` ข้ามถ้าเหมือนสำเนาล่าสุด) · `config.yaml.good.*` = สำเนาที่ Hermes ทำเมื่อโหลด config ผ่าน (บท 21) · ย้อนกลับ: หยุด Hermes แล้ว `copy` ไฟล์ pre-setup ทับ `config.yaml` · `config.yaml` ใหม่สั้นลงเพราะ wizard เขียนทั้งไฟล์ใหม่ (`save_config()` `config.py:2254`) คอมเมนต์บางส่วนหายไป · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** มีอย่างน้อย 1 ไฟล์ชื่อ `config.yaml.pre-setup.*` (ชื่อและจำนวนไฟล์ good ของคุณจะต่าง)
   ```text
    Directory of D:\hermes-learn\hermes-data\backups\config
   
   xx/xx/2026  xx:xx    <DIR>          .
   xx/xx/2026  xx:xx    <DIR>          ..
   xx/xx/2026  xx:xx           133,909 config.yaml.good.20261209-025308
   xx/xx/2026  xx:xx           134,999 config.yaml.good.20261209-025953
   xx/xx/2026  xx:xx           119,701 config.yaml.good.20261209-030002
   xx/xx/2026  xx:xx           133,909 config.yaml.pre-setup.20261209-025437
                  4 File(s)        522,518 bytes
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มี pre-setup = ยังไม่เคยรัน wizard หรือ config ว่าง/ไม่มี (ถ้าเนื้อเหมือนสำเนา pre-setup ล่าสุดจะข้าม ไม่สร้างซ้ำ) แปะ `dir` มา · เก็บไว้ 5 ไฟล์ล่าสุด ถ้ารัน wizard หลายรอบ ไฟล์ใหม่สุดอาจไม่ใช่ config ดั้งเดิม ให้ดูไฟล์ที่เก่าสุด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → backups\config\
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (dir): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → backups\config\** (รายการไฟล์): pre-setup = ก่อน wizard เขียน

#### ขั้นที่ 22: ดูสถานะหลังใส่ key 📋

1. **ทำไปเพื่ออะไร:** บันทึกภาพ "หลัง" เทียบกับขั้นที่ 6
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes status
   ```
4. **อธิบาย:** `Provider: Anthropic` และ `Providers: anthropic` = Hermes เห็น credential แล้ว · `Model` เปลี่ยนตามที่เลือก · **ยังไม่ได้เรียก Anthropic จริง** key ถูกต้องไหมรู้ในบท 23 ตอนคุยครั้งแรก (wizard ไม่ตรวจ key) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** `Provider:` ตาม provider: `Anthropic` / `OpenAI API` / `Google AI Studio` · **OpenRouter ขึ้น `Provider: custom`** แต่ `Providers: openrouter` ซึ่งไม่ผิด: `hermes status` เรียกว่า custom เมื่อ config มี `model.base_url` (`hermes_cli/status.py:82-91` `_effective_provider_label()`) ทั้งที่ `model.provider` ยังเป็น `openrouter`
   ```text
     Model:        claude-sonnet-5-5
     Provider:     Anthropic
     Providers:    anthropic
     Gateway:      ✓ running
     Platforms:    api_server
     Jobs:         0
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `Providers: none connected` = ไม่เห็น key: เช็กขั้นที่ 17-18
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:71`)
   - ⑤ **hermes (CLI ใน container) → hermes-data\config.yaml** (อ่านค่าตั้ง + credential): provider: anthropic · ANTHROPIC_API_KEY มีค่า
   - ⑥ **hermes-data\config.yaml → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 23: ทดลอง: ค่าจาก docker กับค่าใน .env ใครชนะ 📋

1. **ทำไปเพื่ออะไร:** รู้ลำดับความสำคัญ: ค่าใน `hermes-data\.env` ทับค่าที่ส่งมาทาง environment ของ container
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -e ANTHROPIC_API_KEY=from-docker-e hermes hermes auth list
   ```
4. **อธิบาย:** **ใช้ provider อื่น: เปลี่ยน `ANTHROPIC_API_KEY` ในคำสั่งเป็นชื่อตัวแปรของคุณ** (เช่น `OPENROUTER_API_KEY`) · `-e ชื่อ=ค่า` = ส่ง environment variable เพิ่มให้คำสั่ง exec นี้ครั้งเดียว (ใส่ก่อนชื่อ service) · เราส่ง key ปลอม `from-docker-e` เข้าไป แต่ผลคือ `id=` **เท่าเดิม**กับขั้นที่ 18 เพราะ `.env` ชนะสองชั้น: (1) ทุกโปรแกรม hermes โหลด `/opt/data/.env` แบบ **override** ทับ os.environ (`hermes_cli/env_loader.py:1063` `_load_user_dotenv(..., override=True)` `:966`) (2) credential pool ที่ `auth list` ใช้ อ่านไฟล์ `.env` ก่อน os.environ อยู่แล้ว (`agent/credential_pool.py:2589` `get_env_prefer_dotenv()`) กล่องนี้จึงยืนยันผลรวม (`.env` ชนะ) ไม่ได้แยกพิสูจน์ชั้น (1) · **docs ขัดกับโค้ด:** docs `docker.md:553` เขียนว่า `-e` ทับ `.env` แต่โค้ดและผลจริงเป็นตรงข้าม (ถือโค้ดเป็นหลัก) · ใช้ต่อ: ถ้าจะเปลี่ยน key ให้แก้ที่ `hermes-data\.env` (หรือรัน wizard) ไม่ใช่ใส่ใน `compose.yaml` · เปลี่ยนอะไร: ไม่เปลี่ยน (ค่า -e อยู่แค่ใน process นี้)
5. **ผลที่ควรเห็น:** `id=` ตรงกับขั้นที่ 18
   ```text
   anthropic (1 credentials):
     #1  ANTHROPIC_API_KEY    api_key id=25e682 priority=0 env:ANTHROPIC_API_KEY ←
   ```
   📋 แปะผลนี้
6. **ถ้า error:** `id=` เปลี่ยน = ผลต่างจาก cloud แปะทั้งสองบรรทัดมา (ห้ามแปะ key)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → load_hermes_dotenv() → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ส่ง -e): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec พร้อม env เพิ่ม): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (root → hermes): env ยังติดไปด้วย
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → load_hermes_dotenv()** (โหลด .env ก่อนทำงาน): `load_hermes_dotenv()` `env_loader.py:986`
   - ⑥ **load_hermes_dotenv() → hermes-data\.env ↔ /opt/data/.env** (อ่าน /opt/data/.env แบบ override): ทุกครั้งที่ Hermes เริ่ม มันอ่านไฟล์ .env ของตัวเองแล้วเขียนทับตัวแปรที่มีชื่อซ้ำ ไฟล์ .env จึงเป็นคำตอบสุดท้ายเสมอ ไม่ว่าข้างนอกจะส่งอะไรมา · *เปรียบเทียบ:* เหมือนพนักงานที่เชื่อสมุดคู่มือของร้านมากกว่าโน้ตที่ลูกค้าแปะมา ถ้าสองอย่างขัดกันจะทำตามสมุด
   - ⑦ **load_hermes_dotenv() → CMD (cmd.exe)** (ผลเหมือนเดิม): id เดิม = ใช้ key จาก .env

#### ขั้นที่ 24: ดูว่า gateway รู้ตัวเองว่า .env/config เปลี่ยน 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า gateway ที่รันอยู่ตรวจพบการเปลี่ยนแปลงเองโดยไม่ต้อง restart
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /c:"Platform reconcile" D:\hermes-learn\hermes-data\logs\gateway.log
   ```
4. **อธิบาย:** `findstr /c:"..."` = หาบรรทัดที่มีข้อความนี้ทั้งก้อน · gateway มีตัวเฝ้า (watcher) คอยเทียบลายนิ้วมือของ `.env` และ `config.yaml` (`gateway/run_platform_reconcile.py:5` คำอธิบาย `_profile_reconcile_watcher`, ส่วนของ `.env` คือ `:210` `_credential_print()`) พอเปลี่ยนก็ restart platform ที่เกี่ยว (`:663`) ที่นี่คือ `api_server` · และทุกครั้งที่จะเริ่มงาน gateway โหลด `.env` ใหม่ (`gateway/run.py:1446` `_reload_runtime_env_preserving_config_authority()`) จึงไม่ต้อง restart เพื่อใช้ key ใหม่ · เวลาใน log เป็น UTC · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** มีบรรทัด `(watcher)` ที่เวลาหลังจากรัน wizard ไม่กี่วินาที
   ```text
   2026-12-09 03:00:18,157 INFO gateway.run_platform_reconcile: Platform reconcile (watcher): start=[] restart=['api_server'] stop=[]
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีบรรทัด = watcher ยังไม่รอบ (รอ 1 นาทีแล้วรันใหม่) ถ้ายังไม่มี แปะ `findstr /c:"api_server" ...gateway.log` มา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** hermes setup model (wizard) → hermes-data\.env ↔ /opt/data/.env → hermes-data\config.yaml → gateway watcher (Platform reconcile) → gateway (python, user hermes) → logs\gateway.log → CMD (cmd.exe)
   - ① **hermes setup model (wizard) → hermes-data\.env ↔ /opt/data/.env** (ขั้นที่ 15 เขียน .env): hermes setup model (wizard) → hermes-data\.env ↔ /opt/data/.env
   - ② **hermes setup model (wizard) → hermes-data\config.yaml** (ขั้นที่ 15 เขียน config): hermes setup model (wizard) → hermes-data\config.yaml
   - ③ **gateway watcher (Platform reconcile) → hermes-data\config.yaml** (เทียบลายนิ้วมือ): gateway มีผู้ช่วยคอยดูทุกไม่กี่วินาทีว่าไฟล์ตั้งค่าหรือไฟล์รหัสเปลี่ยนไหม ถ้าเปลี่ยนก็ปิดเปิดเฉพาะส่วนที่เกี่ยว ไม่ต้องปิดทั้งร้าน · *เปรียบเทียบ:* เหมือนผู้จัดการที่เห็นเมนูใหม่ติดหน้าร้านแล้วบอกครัวให้เปลี่ยนเฉพาะจานที่เกี่ยว โดยไม่ต้องปิดร้าน
   - ④ **gateway watcher (Platform reconcile) → gateway (python, user hermes)** (restart api_server): `:663`
   - ⑤ **gateway (python, user hermes) → logs\gateway.log** (เขียน log): gateway (python, user hermes) → logs\gateway.log
   - ⑥ **CMD (cmd.exe) → logs\gateway.log** (findstr): CMD (cmd.exe) → logs\gateway.log

#### ขั้นที่ 25: restart เพื่อดู model ใหม่ใน log ตอนเริ่ม

1. **ทำไปเพื่ออะไร:** บูตใหม่ให้ gateway พิมพ์ชื่อ model ที่ใช้ตอนเริ่ม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose restart
   ```
4. **อธิบาย:** `restart` = stop แล้ว start container เดิม (ไม่อ่าน compose.yaml ใหม่ ไม่ลบอะไร) · ไม่จำเป็นต่อการใช้ key (ดูขั้นที่ก่อน) แต่บรรทัด `Model context warmed` เขียนเฉพาะตอน gateway เริ่ม (`gateway/run.py:982`) · รอราว 30 วินาทีก่อนขั้นถัดไป · เปลี่ยนอะไร: container บูตใหม่ (container-boot.log +1 บรรทัด)
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Restarting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** `error during connect` = Docker Desktop ปิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6-overlay /init (PID 1) → gateway (python, user hermes) → load_hermes_dotenv() → hermes-data\.env ↔ /opt/data/.env
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง restart): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (stop → start): SIGTERM ให้ s6 ปิดทุกบริการ แล้วเริ่มใหม่
   - ③ **Docker Engine (WSL2) → s6-overlay /init (PID 1)** (/init): Docker Engine (WSL2) → s6-overlay /init (PID 1)
   - ④ **s6-overlay /init (PID 1) → gateway (python, user hermes)** (เริ่ม gateway): s6-overlay /init (PID 1) → gateway (python, user hermes)
   - ⑤ **gateway (python, user hermes) → load_hermes_dotenv()** (โหลด .env ตอนเริ่ม): `gateway/run.py:1443`
   - ⑥ **load_hermes_dotenv() → hermes-data\.env ↔ /opt/data/.env** (ได้ key): load_hermes_dotenv() → hermes-data\.env ↔ /opt/data/.env

#### ขั้นที่ 26: เทียบ model ตอนเริ่มก่อน/หลัง 📋

1. **ทำไปเพื่ออะไร:** เห็นใน log ว่า gateway เปลี่ยนจาก model เดิมเป็นตัวที่เลือก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /c:"Model context warmed" D:\hermes-learn\hermes-data\logs\gateway.log
   ```
4. **อธิบาย:** ตอนเริ่ม gateway ถาม catalog ว่า model นี้รับข้อความได้ยาวแค่ไหน (context length) แล้วจด (`gateway/run.py:982`) · บรรทัดบน ๆ = บูตก่อนหน้า (`anthropic/claude-opus-4.6`) · บรรทัดสุดท้าย = หลัง restart (`claude-sonnet-5-5`) · `(detected)` = รู้จากข้อมูล catalog **ยังไม่ได้เรียก Anthropic** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดสุดท้ายเป็นชื่อ model ที่คุณเลือก (จำนวนบรรทัดด้านบนตามจำนวนบูต)
   ```text
   2026-12-09 02:54:05,422 INFO gateway.run: Model context warmed: anthropic/claude-opus-4.6 -> 1000000 tokens (detected)
   2026-12-09 03:00:54,976 INFO gateway.run: Model context warmed: claude-sonnet-5-5 -> 1000000 tokens (detected)
   ```
   📋 แปะผลนี้
6. **ถ้า error:** บรรทัดสุดท้ายยังเป็น model เดิม = gateway ยังเริ่มไม่เสร็จ รอ 30 วินาทีแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → logs\gateway.log
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (findstr): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → logs\gateway.log** (หาบรรทัด): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 27: หยุด Hermes

1. **ทำไปเพื่ออะไร:** ไม่ปล่อย Hermes ที่มี key รันทิ้งไว้ บท 23 จะเริ่มใหม่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose stop
   ```
4. **อธิบาย:** `stop` = หยุดแต่ไม่ลบ container (บท 21) · key อยู่ใน `hermes-data\.env` ไม่หายไปไหน · เปลี่ยนอะไร: container หยุด
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-learn-hermes-1 Stopping
    Container hermes-learn-hermes-1 Stopped
   ```
6. **ถ้า error:** ค้างนาน = รอได้ถึง 10 วินาทีก่อน Docker บังคับปิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → s6-overlay /init (PID 1) → gateway (python, user hermes)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง stop): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (SIGTERM): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → s6-overlay /init (PID 1)** (ปิดบริการ): Docker Engine (WSL2) → s6-overlay /init (PID 1)
   - ④ **s6-overlay /init (PID 1) → gateway (python, user hermes)** (gateway ปิด): s6-overlay /init (PID 1) → gateway (python, user hermes)

#### ขั้นที่ 28: ดูรหัสจบอีกครั้ง 📋

1. **ทำไปเพื่ออะไร:** เก็บข้อมูลเรื่อง 137 อีกหนึ่งครั้ง (เทียบกับขั้นที่ 2)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose ps -a
   ```
4. **อธิบาย:** เหมือนขั้นที่ 2 · cloud ได้ `Exited (0)` · ถ้า Windows ได้ `137` อีก แต่ขั้นที่ 5 ขึ้น `prior_exit=clean` ก็แปลว่า gateway ปิดเรียบร้อยก่อน และ 137 มาจากขั้นปิดท้ายของ container (ยังไม่ยืนยันว่า process ไหน) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** แปะคอลัมน์ STATUS
   ```text
   NAME                    IMAGE                                          COMMAND                  SERVICE   CREATED        STATUS                     PORTS
   hermes-learn-hermes-1   nousresearch/hermes-agent:v0.23.6@sha256:0b…   "/opt/hermes/docker/…"   hermes    xx hours ago   Exited (0) 2 seconds ago
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีแถว = ถูก `down` บท 23 ใช้ `up -d` ได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (ขอรายการ): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตอบ): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-21 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน**

#### ขั้นที่ 29: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 22 ที่ยังอยู่ใน PR #52
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 52
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-2982cq` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 22 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-2982cq'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 30: เปิดเว็บบทเรียนดูบท 22

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/22-setup-wizard.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
    Container hermes-anatomy-web-1 Started
   ```
6. **ถ้า error:** port ชน: `set WEB_PORT=8081` แล้วรันใหม่ (บท 09) · undo: `docker compose down`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → container hermes-anatomy-web-1 → hermes-anatomy (bind mount /repo)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (อ่าน compose.yaml ของ repo): project `hermes-anatomy` service `web` (บท 09) คนละ project กับ `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (สร้าง + เริ่ม container): image `node:22-alpine` ที่ล็อก digest · publish `127.0.0.1:8080`
   - ③ **Docker Engine (WSL2) → container hermes-anatomy-web-1** (รัน node scripts/serve.mjs): server อ่านไฟล์เว็บจาก `/repo/site`
   - ④ **container hermes-anatomy-web-1 → hermes-anatomy (bind mount /repo)** (อ่านไฟล์บท 22): bind mount `.:/repo:ro` อ่านอย่างเดียว

#### ขั้นที่ 31: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 52` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 32: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 52
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 33: merge บท 22

1. **ทำไปเพื่ออะไร:** รวมบท 22 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 52 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 22 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#52 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 34: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 22 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 35: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 22 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #52 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 36: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 37: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #52 ...`
6. **ถ้า error:** ไม่เห็น #52 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 38: ติด tag lesson-22

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-22 --target main --title "Lesson 22" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-22` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-22
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-22 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-22 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 39: build เว็บและ /v/22/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/22/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/22/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #51
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 40: ปิดเว็บบทเรียน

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

## 8. Quiz

1. `HERMES_IMAGE` ใน `hermes-docker\.env` ถึง Hermes ใน container ไหม
   - ถึง เพราะ compose ส่งทุกบรรทัดใน .env เข้า container
   - **ไม่ถึง compose ใช้แค่แทน `${...}` ใน compose.yaml ส่วนที่เข้า container คือ `environment:`**
   - ถึงเฉพาะตอน `up`
   - ถึงถ้ารันเป็น root
   (กล่อง 8-10)
2. wizard เก็บ API key ไว้ที่ไหน
   - `config.yaml` หัวข้อ `model.api_key`
   - `hermes-docker\.env`
   - **`hermes-data\.env` (`/opt/data/.env`) บรรทัด `ANTHROPIC_API_KEY=`**
   - ใน image
   (`save_env_value()` `config.py:2551` · กล่อง 16-17)
3. ส่ง `-e ANTHROPIC_API_KEY=xxx` ตอน exec แต่ใน `.env` มี key อื่น Hermes ใช้ตัวไหน
   - **ตัวใน `hermes-data\.env` เพราะ `load_hermes_dotenv()` โหลดแบบ override**
   - ตัวจาก `-e` ตามที่ docs เขียน
   - สุ่ม
   - error
   (`env_loader.py:1063` · กล่อง 23 · docs `docker.md:553` ขัดกับโค้ด)
4. ทำไม `docker compose exec hermes hermes setup model` ต้องรันใน CMD ตรง ๆ ไม่ใส่ `-T`
   - เพราะ -T ทำให้ช้า
   - เพราะ -T รันเป็น root
   - ไม่มีเหตุผล ใส่ได้
   - **wizard ต้องมี TTY (`is_interactive_stdin()`) ไม่งั้นขึ้น Non-interactive mode แล้วจบ**
   (`setup.py:79`, `:695`)
5. ใส่ key ใหม่แล้ว gateway ที่รันอยู่ต้อง restart ไหม
   - ต้อง ไม่งั้นใช้ key เดิมตลอด
   - **ไม่ต้อง gateway โหลด .env ใหม่ทุกงาน และ watcher restart platform ที่เกี่ยวเอง (restart ในบทนี้แค่เพื่อดู log ตอนเริ่ม)**
   - ต้อง down แล้ว up
   - ต้องลบ container
   (`gateway/run.py:1446`, `run_platform_reconcile.py:663` · กล่อง 24)

## 9. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #52
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #52, tag `lesson-22`, `/v/22/` เปิดได้, ปิด issue #51

## 10. คำถามค้าง

- ทุกขั้นยังไม่ได้ทดสอบบน Windows · ชื่อปุ่ม/เมนูในหน้าเว็บของ provider (ขั้นที่ 14) ยังไม่ยืนยัน · ทดสอบใน cloud แล้ว 4 แบบ (Anthropic, OpenRouter, OpenAI API, Google AI Studio) ส่วนเจ้าอื่นในตาราง 2.1 อ่านจากโค้ด ยังไม่ได้รัน
- key จริงใช้ได้ไหม (wizard ไม่ตรวจ) จะรู้ในบท 23 ตอนคุยครั้งแรก
- docs `docker.md:553` เขียนว่า `-e` ทับ `.env` แต่โค้ด (`env_loader.py:1063`) และผลจริงใน cloud เป็นตรงข้าม (ขั้นที่ 23)
- `Exited (137)` บน Windows (บท 21): รอผลขั้นที่ 5 (`prior_exit`) และขั้นที่ 28 · process ไหนโดน SIGKILL ยังไม่ยืนยัน
- `config.yaml` สั้นลงหลัง wizard (cloud 2,463 → 2,205 บรรทัด) เพราะ `save_config()` เขียนใหม่ทั้งไฟล์และคอมเมนต์บางช่วงหายไป · ค่าที่ไม่ได้แก้ไม่เปลี่ยนความหมาย (ยังไม่ได้ตรวจทุกหัวข้อ)

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 11. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| provider | บริษัทหรือบริการที่ให้ Hermes เรียกใช้ model (สมอง AI) เช่น Anthropic, OpenRouter, Nous Portal Hermes ไม่มี model ของตัวเอง ต้องเลือก provider แล้วใส่ credential ของ provider นั้น | เหมือนเลือกค่ายมือถือ เครื่องเดียวกันใส่ซิมค่ายไหนก็ได้ แต่ต้องมีซิมถึงจะโทรออก |
| API key | รหัสยาวที่บอก provider ว่าใครเป็นคนเรียกใช้และเก็บเงินกับบัญชีไหน ของ Anthropic ขึ้นต้นด้วย `sk-ant-` ใครถือก็ใช้เงินในบัญชีเราได้ จึงเก็บใน `hermes-data\.env` เท่านั้น | เหมือนบัตรเติมน้ำมันของบริษัท ใครถือบัตรก็เติมได้และบิลไปที่บริษัท |
| setup wizard (`hermes setup`) | โปรแกรมถามตอบทีละข้อของ Hermes ที่เลือก provider, รับ key แบบซ่อนตัวอักษร แล้วเขียนลง `.env` และ `config.yaml` ให้เอง `hermes setup model` ทำเฉพาะส่วน model | เหมือนพนักงานรับสมัครที่ถามทีละข้อแล้วกรอกแบบฟอร์มให้ เราไม่ต้องรู้ว่าช่องไหนอยู่หน้าไหน |
| TTY (หน้าจอโต้ตอบ) | หน้าจอที่มีคนนั่งพิมพ์อยู่จริง โปรแกรมเช็กได้ว่ามี TTY ไหม ถ้ามีจึงแสดงเมนูให้กดลูกศรได้ `docker compose exec` เปิด TTY ให้เองเมื่อรันจาก CMD (`-T` = ปิด) | เหมือนคุยโทรศัพท์สดกับส่งจดหมาย คุยสดถามกลับได้ทันที จดหมายถามกลับไม่ได้ |
| override (ค่าไหนชนะ) | เมื่อมีค่าชื่อเดียวกันหลายที่ ค่าที่โหลดทีหลังแบบ override จะทับค่าเดิม Hermes โหลด `hermes-data\.env` แบบ override จึงชนะค่าจาก `-e` หรือ `environment:` | เหมือนพนักงานที่เชื่อสมุดคู่มือของร้านมากกว่าโน้ตที่ลูกค้าแปะมา ถ้าขัดกันทำตามสมุด |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [.env สองไฟล์](20-compose-hermes.md) (บท 20) · [.env ของ compose](12-compose-env.md) (บท 12) · [environment: / env_file:](12-compose-env.md) (บท 12) · [secret](12-compose-env.md) (บท 12) · [config.yaml](21-first-boot.md) (บท 21) · [exit code / สถานะ Exited](10-image-container.md) (บท 10) · [Exited (137)](21-first-boot.md) (บท 21)
<!-- glossary:end -->
