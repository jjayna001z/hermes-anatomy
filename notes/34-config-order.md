# บท 34: config.yaml และลำดับค่า

- Phase 3: Agent core · anatomy: `config` · shell: [CMD] (บางคำสั่งรันใน container ผ่าน `docker compose exec`)
- issue #73 · PR #75 · หน้าเว็บ `site/lessons/34-config-order.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-14) กับ image v0.23.6 · **ไม่มีขั้นไหนเรียก Claude**
> **ไฟล์ที่สร้างเอง:** `hermes-docker\lab34\layers.py`, `hermes-docker\compose.order.yaml` · **ไม่มีกล่องไหนพิมพ์ค่า key**
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** ค่าหนึ่งค่าของ Hermes มีได้หลายชั้น ตัวอย่าง `terminal.timeout`: ค่าตั้งต้นในโค้ด (180) → `environment:` ของ compose → `hermes-data\.env` (60) → `hermes-data\config.yaml` (180) · `load_hermes_dotenv()` ให้ .env **ทับ** environment แล้วให้**สะพาน terminal.*** ทำงานเป็นคนสุดท้าย: key ที่**เขียนไว้**ใน config.yaml ทับ env เสมอ terminal tool จึงใช้ 180 · ถ้า config.yaml ไม่เขียน key นั้น .env ชนะ · `hermes config get` เห็นแค่ config.yaml + ค่าตั้งต้น และ `config set terminal.*` เขียนสองไฟล์

เส้นทางย่อ: ค่าตั้งต้น 180 → compose env 111 → .env 60 ทับ → config.yaml 180 → สะพาน terminal.* ทับสุดท้าย → terminal tool = 180

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** คำสั่งเรื่องเดียวกัน (ต้มนานกี่นาที) มีได้หลายที่: สูตรมาตรฐานของสำนักงานใหญ่, โน้ตหน้าประตู, โน้ตในลิ้นชัก, กระดานของผู้จัดการ · พ่อครัวทำตามโน้ตใบสุดท้ายที่ผู้จัดการเขียนทับ

1. **สถานี 1 · เริ่ม process:** layers.py (หรือ gateway ตอนเริ่ม turn) ต้องรู้ว่า timeout เท่าไร · *ร้านอาหาร:* ลูกค้าสั่งต้มยำ พ่อครัวต้องรู้ว่าต้มนานกี่นาที
2. **สถานี 2 · ค่าตั้งต้นในโค้ด:** DEFAULT_CONFIG มี terminal.timeout = 180 เสมอ เป็นชั้นล่างสุด · *ร้านอาหาร:* สูตรมาตรฐานของสำนักงานใหญ่
3. **สถานี 3 · environment จาก compose:** แผ่นใส compose.order.yaml ใส่ TERMINAL_TIMEOUT=111 ให้ process ตั้งแต่เกิด · *ร้านอาหาร:* เจ้าของตึกแปะโน้ตไว้หน้าประตู
4. **สถานี 4 · .env ทับ environment:** load_hermes_dotenv() อ่าน .env แบบ override=True ค่า 60 ทับ 111 · *ร้านอาหาร:* โน้ตในลิ้นชักของร้านทับโน้ตหน้าประตู
5. **สถานี 5 · load_config รวมไฟล์:** สำเนา DEFAULT_CONFIG ทาบด้วย config.yaml ทีละ key · นี่คือสิ่งที่ hermes config get เห็น · *ร้านอาหาร:* สูตรมาตรฐานที่สาขาเขียนทับบางข้อ
6. **สถานี 6 · config.yaml เขียน timeout ไว้:** ไฟล์ของคุณมี terminal.timeout: 180 อยู่จริง (seed จาก cli-config.yaml.example) · *ร้านอาหาร:* กระดานของผู้จัดการเขียนไว้ชัด ๆ ว่า 180
7. **สถานี 7 · สะพานทับเป็นคนสุดท้าย:** key ที่เขียนใน config.yaml ทับ TERMINAL_TIMEOUT · ถ้าไม่เขียน ไม่ทับ (ขั้นที่ 14 ได้ 60) · *ร้านอาหาร:* ผู้จัดการเดินมาเขียนทับโน้ตตามกระดาน เฉพาะเรื่องที่กระดานเขียนไว้
8. **สถานี 8 · terminal tool ใช้ค่าสุดท้าย:** _get_env_config() อ่าน TERMINAL_TIMEOUT = 180 · *ร้านอาหาร:* พ่อครัวตั้งนาฬิกาตามโน้ตใบสุดท้าย
9. **สถานี 6 · config set เขียนสองไฟล์:** hermes config set terminal.timeout 240 เขียน config.yaml แล้ว sync .env ให้ตรงกัน · *ร้านอาหาร:* ผู้จัดการแก้กระดานพร้อมแก้โน้ตในลิ้นชักทีเดียว

### สถานีทีละสถานี

1. **คุณเริ่ม process (layers.py หรือ turn ของ gateway)**
   - โปรแกรมทำอะไร: ค่าไม่ได้ถูกอ่านครั้งเดียวตอนบูต: ทุก process ใหม่ (และ gateway ทุก turn) ไล่ชั้นใหม่ · บทนี้ใช้ `layers.py` เรียกโค้ดตัวจริงอ่านทุกชั้นแล้วพิมพ์ทีละบรรทัด
   - 🍜 ในร้านอาหาร: ทุกออร์เดอร์ พ่อครัวต้องเช็กว่าวันนี้สั่งให้ต้มนานกี่นาที
   - เห็นได้ที่: Hands-on ขั้นที่ 9, 12, 14, 20 · โค้ด: `hermes_cli/env_loader.py:986`
   - ของที่ถืออยู่ในมือ:

   ```text
   docker compose exec -T -u hermes hermes python3 - < lab34\layers.py
   ```
2. **ค่าตั้งต้นในโค้ด: ชั้นล่างสุด**
   - โปรแกรมทำอะไร: `DEFAULT_CONFIG` อยู่ใน image แก้ไม่ได้ · `load_config()` เริ่มจากสำเนาของมันเสมอ · สะพาน terminal.* ใช้ค่าตั้งต้นเติมให้**เฉพาะตอนที่ env ว่าง**
   - 🍜 ในร้านอาหาร: สูตรมาตรฐานจากสำนักงานใหญ่ ใช้เมื่อไม่มีใครสั่งอะไร
   - เห็นได้ที่: layers.py ชั้น 1 · โค้ด: `hermes_cli/config_defaults.py:302`
   - ของที่ถืออยู่ในมือ:

   ```text
   terminal:
     timeout: 180
   ```
3. **environment จาก compose: ชั้นนอกสุด**
   - โปรแกรมทำอะไร: `environment:` ใน compose.yaml หรือแผ่นใส ใส่ตัวแปรให้ทุก process ใน container ตั้งแต่เกิด · **แพ้ .env** ของ Hermes
   - 🍜 ในร้านอาหาร: โน้ตที่เจ้าของตึกแปะประตูไว้ก่อนร้านเปิด
   - เห็นได้ที่: Hands-on ขั้นที่ 10-12 · โค้ด: `hermes_cli/env_loader.py:993`
   - ของที่ถืออยู่ในมือ:

   ```text
   services:
     hermes:
       environment:
         TERMINAL_TIMEOUT: "111"
   ```
4. **.env ของ Hermes ทับ environment**
   - โปรแกรมทำอะไร: `load_hermes_dotenv()` อ่าน `hermes-data\.env` ด้วย `override=True` · .env ที่ seed มีบรรทัด `TERMINAL_TIMEOUT=60` มาตั้งแต่บูตครั้งแรก (`.env.example:248`)
   - 🍜 ในร้านอาหาร: โน้ตในลิ้นชักของร้านทับโน้ตหน้าประตู
   - เห็นได้ที่: Hands-on ขั้นที่ 6 · โค้ด: `hermes_cli/env_loader.py:1063`
   - ของที่ถืออยู่ในมือ:

   ```text
   248:TERMINAL_TIMEOUT=60
   ```
5. **load_config: สิ่งที่ config get เห็น**
   - โปรแกรมทำอะไร: สำเนา DEFAULT_CONFIG → ทาบ config.yaml (`_deep_merge`) → แทน `${VAR}` → managed · **ไม่ดู .env** จึงบอก 180 แม้ของจริงจะเป็น 60 (ขั้นที่ 14)
   - 🍜 ในร้านอาหาร: สูตรมาตรฐานที่สาขาเขียนทับ แต่ไม่ได้เปิดลิ้นชักดู
   - เห็นได้ที่: Hands-on ขั้นที่ 4, 14 · โค้ด: `hermes_cli/config.py:2150`
   - ของที่ถืออยู่ในมือ:

   ```text
   hermes config get (load_config)     : 180
   = terminal tool uses                : 60
   ```
6. **config.yaml: ที่เดียวที่ควรตั้ง**
   - โปรแกรมทำอะไร: `hermes-data\config.yaml` ของคุณ**เขียน** `timeout: 180` ไว้ใต้ `terminal:` (ไม่ใช่แค่ใช้ค่าตั้งต้น) · การบันทึกด้วย hermes เขียนไฟล์ใหม่ทั้งไฟล์ เลขบรรทัดจึงต่างกันได้
   - 🍜 ในร้านอาหาร: กระดานของผู้จัดการที่เขียนสั่งไว้ชัด ๆ
   - เห็นได้ที่: Hands-on ขั้นที่ 5 · โค้ด: `docker/stage2-hook.sh:426`
   - ของที่ถืออยู่ในมือ:

   ```text
   141:  timeout: 180
   ```
7. **สะพาน terminal.*: ทับเป็นคนสุดท้าย**
   - โปรแกรมทำอะไร: `apply_terminal_config_to_env()` คัดลอก `terminal.<key>` เป็น `TERMINAL_<KEY>` · key ที่เขียนใน config.yaml ทับ env เสมอ · ไม่เขียน = ไม่ทับ · ถูกเรียกหลังอ่าน .env ทุกครั้ง
   - 🍜 ในร้านอาหาร: ผู้จัดการเดินมาเป็นคนสุดท้าย เขียนทับโน้ตตามกระดาน แต่ไม่แตะเรื่องที่กระดานว่าง
   - เห็นได้ที่: layers.py ขั้นที่ 9 (180) เทียบขั้นที่ 14 (60) · โค้ด: `hermes_cli/config.py:1994` · `hermes_cli/env_loader.py:1127`
   - ของที่ถืออยู่ในมือ:

   ```text
   if (เขียนไว้ใน config.yaml) or (env ยังไม่มี):
       os.environ["TERMINAL_TIMEOUT"] = ค่าจาก config
   ```
8. **terminal tool อ่าน env ตัวสุดท้าย**
   - โปรแกรมทำอะไร: `_get_env_config()` อ่านแค่ `TERMINAL_TIMEOUT` (ไม่มีใช้ 180) · `hermes config set terminal.*` จึงเขียน .env ให้ตรงด้วย ("Keep .env in sync")
   - 🍜 ในร้านอาหาร: พ่อครัวดูโน้ตใบสุดท้ายแล้วตั้งนาฬิกา
   - เห็นได้ที่: layers.py บรรทัดสุดท้าย · ขั้นที่ 16-17 · โค้ด: `tools/terminal_tool.py:930` · `hermes_cli/config.py:3244`
   - ของที่ถืออยู่ในมือ:

   ```text
   = terminal tool uses                : 180
   ```

## 1. เป้าหมาย

- รู้ว่าค่าหนึ่งค่าของ Hermes มีได้หลายชั้น: flag, `config.yaml`, `.env`, environment ของ compose, ค่าตั้งต้นในโค้ด (และ managed)
- อ่าน `load_config()` และ `load_hermes_dotenv()` แล้วบอกได้ว่าชั้นไหนทับชั้นไหน
- เข้าใจสะพาน `terminal.*` → `TERMINAL_*` และกฎ "key ที่เขียนไว้ใน config.yaml ชนะ"
- รู้ว่า `hermes config get` เห็นแค่ config.yaml + ค่าตั้งต้น และ `config set` ของ terminal.* เขียนสองไฟล์

## 1.1 ความรู้ที่ต้องมีก่อน

บท 13 (bind mount) · บท 20-22 (compose.yaml, .env สองไฟล์, wizard) · บท 24 (`findstr`) · บท 30-33 (`python3 - < ไฟล์`, `-u hermes`, แผ่นใส compose)


## 2. เข้าใจก่อนลงมือ
### 2.1 ค่าเดียวอยู่ได้ 5 ชั้น

| ชั้น | อยู่ที่ไหน (เครื่องคุณ) | ใครอ่าน | ตัวอย่าง timeout ในบทนี้ |
|---|---|---|---|
| flag ในคำสั่ง | `hermes chat --model ...`, `--provider ...` (บท 33) | คำสั่งนั้นครั้งเดียว | ไม่มี flag ของ timeout (ใช้ไม่ได้ในบทนี้) |
| `config.yaml` | `hermes-data\config.yaml` | `load_config()` `hermes_cli/config.py:1866` | `terminal.timeout: 180` |
| `.env` ของ Hermes | `hermes-data\.env` | `load_hermes_dotenv()` `hermes_cli/env_loader.py:986` | `TERMINAL_TIMEOUT=60` |
| environment ของ process | `environment:` ใน compose.yaml / แผ่นใส | มีอยู่ตั้งแต่ process เกิด (`os.environ`) | `TERMINAL_TIMEOUT: "111"` (ขั้นที่ 10) |
| ค่าตั้งต้นในโค้ด | ใน image: `DEFAULT_CONFIG` | `hermes_cli/config_defaults.py:22` | `180` (`:302`) |
อย่าสับสนกับ `hermes-docker\.env` (ของ compose บท 20): ไฟล์นั้นแค่แทน `${HERMES_IMAGE}`, `${HERMES_DATA}` ใน compose.yaml · Hermes ใน container มองไม่เห็น

### 2.2 load_config(): config.yaml ทาบบนค่าตั้งต้น
```text
load_config()                                       hermes_cli/config.py:1866
└ _load_config_impl()
  ├ config = copy.deepcopy(DEFAULT_CONFIG)            :2136   สำเนาค่าตั้งต้นทั้งหมด
  ├ config = _deep_merge(config, user_config)         :2150   ทับด้วย config.yaml ทีละ key (:1345)
  ├ _canonicalize_config()                            :2170   จัดรูปชื่อเก่า/ใหม่
  ├ _expand_env_vars()                                :2171   แทน ${VAR} ด้วยค่าใน environment (:1441)
  └ _merge_managed_overlay()                          :2171   ค่าที่ผู้ดูแลระบบปักไว้ใน /etc/hermes ชนะทุกอย่าง
```
`hermes config get` พิมพ์ผลของฟังก์ชันนี้ (`get_config_value()` `:3264`) จึง**ไม่ดู .env** · ส่วน `read_raw_config()` (`:1728`) คือไฟล์ดิบไม่รวมค่าตั้งต้น ใช้บอกว่า key ไหน "เขียนไว้จริง" · ใน container ของเราไม่มี `/etc/hermes` (`hermes_cli/managed_scope.py:31`) ชั้น managed จึงว่าง

### 2.3 load_hermes_dotenv(): environment → .env → สะพาน terminal.*
```text
load_hermes_dotenv()                                hermes_cli/env_loader.py:986
├ (มีอยู่ก่อน) os.environ จาก compose environment:
├ _load_user_dotenv(.env, override=True)            :1063   ค่าใน .env ทับ environment
├ _apply_managed_env()                              :1116   (ว่างในเครื่องเรา)
└ _reapply_terminal_config_bridge()                 :1127   ทำเป็นขั้นสุดท้าย
  └ apply_terminal_config_to_env()                  hermes_cli/config.py:1948
     for key in TERMINAL_CONFIG_ENV_MAP              :1902   timeout → TERMINAL_TIMEOUT, backend → TERMINAL_ENV ...
       if (เขียนไว้ใน config.yaml) or (env ยังไม่มี):  :1994
           os.environ[TERMINAL_...] = ค่าจาก config
```
docstring ของ `load_hermes_dotenv()` บอกเหตุผลเอง: "~/.hermes/.env overrides stale shell exports" และคอมเมนต์ที่ `:1118-1126` อธิบายว่าเคยมีบั๊ก `TERMINAL_ENV=docker` ค้างใน .env แล้วทับ config.yaml ทุกครั้งที่โหลดใหม่ จึงย้ายสะพานมาไว้หลังสุด · terminal tool อ่านแค่ตัวแปร `TERMINAL_*` (`tools/terminal_tool.py:889`) เพราะมันต้องทำงานใน process ลูกได้ด้วย

### 2.4 กฎจำง่าย (ขึ้นกับชนิดของค่า)

| ชนิดของค่า | ลำดับ (ชนะ → แพ้) | เห็นในบท |
|---|---|---|
| `terminal.*` | config.yaml ที่**เขียนไว้** → `.env` → compose environment → ค่าตั้งต้น | บทนี้ (ขั้นที่ 9, 12, 14) |
| key ลับ (`ANTHROPIC_API_KEY` ...) | `.env` → compose environment (ไม่มีใน config.yaml) | บท 22, 33 |
| `model.*` | flag `--model`/`--provider` → config.yaml → บันได provider (env/pool) | บท 33 |
| ค่าอื่นทั่วไป | config.yaml → ค่าตั้งต้น (โค้ดที่อ่านไม่ได้ดู env) | - |
docs `website/docs/user-guide/configuration.md:57-66` สรุปว่า "CLI arguments → config.yaml → .env → Built-in defaults" ตรงกับโค้ดสำหรับ terminal.* แต่ docs **ไม่ได้พูดถึง** environment ที่ส่งมาจากข้างนอก (compose) ซึ่งในโค้ดแพ้ .env และไม่ได้พูดถึงชั้น managed (`/etc/hermes`) ที่ชนะทุกชั้น · ไม่ขัดกัน แค่ docs ไม่ครบ

### 2.5 hermes config set เขียนสองไฟล์ และเขียน config.yaml ใหม่ทั้งไฟล์

- key ในหมวด `terminal.*`: `set_config_value()` เขียน config.yaml แล้ว "Keep .env in sync" (`hermes_cli/config.py:3244-3247`) · `unset` ก็ลบทั้งสองที่ (`:3361-3363`)
- ชื่อตัวใหญ่ล้วน (`TERMINAL_TIMEOUT`, `ANTHROPIC_API_KEY`) → เขียนแค่ .env · ชื่อมีจุด → config.yaml (docs `configuration.md:54`)
- การบันทึกแต่ละครั้งเขียน config.yaml ใหม่ทั้งไฟล์: ใน cloud ไฟล์ที่ seed ใหม่ยาว 2,463 บรรทัด (`timeout` อยู่บรรทัด 442) หลัง `config set` ครั้งแรกเหลือ 2,162 บรรทัด (`timeout` ย้ายไปบรรทัด 141) เพราะ comment ตัวอย่างบางส่วนถูกตัด · wizard บท 22 ก็บันทึกแบบนี้ เลขบรรทัดของคุณจึงอาจต่างจากบทเรียน



## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/34-config-order.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b33`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **DEFAULT_CONFIG (ค่าตั้งต้นในโค้ด) → load_config() (DEFAULT + config.yaml)** (ค่าตั้งต้นในโค้ด): `DEFAULT_CONFIG` `hermes_cli/config_defaults.py:22` (`terminal.timeout` `:302`)
   - ▶ ข้อมูลเข้า:
      ```text
      โค้ดใน image
      ```
   - ◀ ข้อมูลออก:
      ```text
      dict ค่าตั้งต้นทั้งหมด
      ```
2. **hermes-data\config.yaml (terminal.timeout) → load_config() (DEFAULT + config.yaml)** (ทาบด้วย config.yaml): load_config เริ่มจากสำเนาค่าตั้งต้นทั้งหมด แล้วทับด้วยสิ่งที่ config.yaml เขียน ทีละ key · *เปรียบเทียบ:* สูตรมาตรฐานของสำนักงานใหญ่ที่สาขาเขียนทับบางข้อ
   - ▶ ข้อมูลเข้า:
      ```text
      config.yaml
      ```
   - ◀ ข้อมูลออก:
      ```text
      dict ที่รวมแล้ว (load_config)
      ```
3. **environment ของ process (จาก compose) → load_hermes_dotenv()** (environment ที่มีอยู่ก่อน): ตัวแปรจาก `environment:` ของ compose (และ `docker compose exec -e`)
   - ▶ ข้อมูลเข้า:
      ```text
      compose environment:
      ```
   - ◀ ข้อมูลออก:
      ```text
      os.environ ตอนเริ่ม process
      ```
4. **hermes-data\.env (TERMINAL_TIMEOUT) → load_hermes_dotenv()** (.env ทับ (override=True)): .env ของ Hermes ชนะตัวแปรที่ส่งมาจากข้างนอก เพราะ Hermes ถือว่าไฟล์ใน hermes-data คือความตั้งใจล่าสุดของเจ้าของ · *เปรียบเทียบ:* โน้ตในลิ้นชักของร้านทับโน้ตหน้าประตู
   - ▶ ข้อมูลเข้า:
      ```text
      hermes-data\.env
      ```
   - ◀ ข้อมูลออก:
      ```text
      os.environ หลังทับ
      ```
5. **load_hermes_dotenv() → apply_terminal_config_to_env() (สะพาน terminal.*)** (สะพาน terminal.* ทำงานเป็นขั้นสุดท้าย): `_reapply_terminal_config_bridge()` `hermes_cli/env_loader.py:1127`
   - ▶ ข้อมูลเข้า:
      ```text
      os.environ
      ```
   - ◀ ข้อมูลออก:
      ```text
      สั่งสะพาน
      ```
6. **load_config() (DEFAULT + config.yaml) → apply_terminal_config_to_env() (สะพาน terminal.*)** (key ที่เขียนใน config.yaml ทับ env): ถ้า config.yaml เขียน key นั้นไว้ชัด ๆ จะทับ env เสมอ ถ้าไม่เขียน ค่าตั้งต้นจะเติมให้เฉพาะตอน env ว่าง · *เปรียบเทียบ:* ผู้จัดการเขียนทับโน้ตด้วยสิ่งที่อยู่บนกระดาน แต่ไม่แตะเรื่องที่กระดานว่าง
   - ▶ ข้อมูลเข้า:
      ```text
      config.yaml ดิบ + dict รวม
      ```
   - ◀ ข้อมูลออก:
      ```text
      os.environ สุดท้าย
      ```
7. **apply_terminal_config_to_env() (สะพาน terminal.*) → terminal tool (_get_env_config)** (terminal tool อ่าน env): `_get_env_config()` `tools/terminal_tool.py:889` · `:930`
   - ▶ ข้อมูลเข้า:
      ```text
      os.environ สุดท้าย
      ```
   - ◀ ข้อมูลออก:
      ```text
      timeout ของคำสั่ง terminal
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `terminal.timeout` | int (วินาที) | เวลารอสูงสุดต่อคำสั่งของ tool terminal | seed (`cli-config.yaml.example:442`) / `hermes config set` | `load_config()`, สะพาน terminal.* | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| `TERMINAL_TIMEOUT` | string (ตัวเลข) | ตัวแปรที่ terminal tool อ่านจริง | seed (`.env.example:248`) / `config set` (sync) | `load_hermes_dotenv()` → `_get_env_config()` | `/opt/data/.env` | `hermes-data\.env` |
| `environment:` `TERMINAL_TIMEOUT` | string | ชั้นนอกสุด ใส่ตอนสร้าง container | คุณ (`compose.order.yaml`) | `os.environ` ของทุก process | - | `hermes-docker\compose.order.yaml` |
| `DEFAULT_CONFIG` | dict ใน Python | ค่าตั้งต้นของทุก key | โค้ดใน image (`hermes_cli/config_defaults.py:22`) | `load_config()`, สะพาน (เติมเมื่อ env ว่าง) | `/opt/hermes/hermes_cli/config_defaults.py` | - (อยู่ใน image) |
| `TERMINAL_CONFIG_ENV_MAP` | dict | คู่ชื่อ `terminal.<key>` ↔ `TERMINAL_<KEY>` (`backend` ↔ `TERMINAL_ENV`) | `hermes_cli/config.py:1902` | สะพาน, `config set/unset` | - | - |
| `${VAR}` ใน config.yaml | string | อ้างตัวแปร environment แทนการเขียนค่า (เช่น key) | คุณ / `hermes config set` ของ key ลับ | `_expand_env_vars()` `:1441` | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| `_config_version` | int | รุ่นของรูปแบบไฟล์ (56) Hermes จัดการเอง ห้ามแก้ | seed | `hermes update` (migration) | `/opt/data/config.yaml` | `hermes-data\config.yaml` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `hermes_cli/config.py:1866`, `:2136`, `:2150`, `:2171`, `:1345`, `:1441`, `:2058`, `:1728`
- `hermes_cli/env_loader.py:986`, `:966`, `:1063`, `:1127`
- `hermes_cli/config.py:1902`, `:1948`, `:1994`, `tools/terminal_tool.py:889`, `:930`
- `hermes_cli/config.py:3142`, `:3244`, `:3264`, `:3361`
- `hermes_cli/config_defaults.py:22`, `:302`, `docker/stage2-hook.sh:425-426`, `.env.example:248`
- docs `website/docs/user-guide/configuration.md:57-66` (ตรงกับโค้ดสำหรับ terminal.* แต่ไม่พูดถึง environment ของ compose และ managed)

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · กล่อง 1-20 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `lab34\layers.py`, `compose.order.yaml` · **ไม่มีกล่องไหนเรียก Claude** · ต้องทำบท 22 (.env สองไฟล์), บท 32 (แผ่นใส compose, `-u hermes`) และบท 33 ก่อน

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องจนถึงขั้นที่ 20 ทำกับ Hermes ตัวจริง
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

1. **ทำไปเพื่ออะไร:** ให้ `✓`, `⚠` และภาษาไทยในผลแสดงถูก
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
4. **อธิบาย:** บท 11 · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** `Running` หรือ `Started`
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรงกับ compose.yaml อยู่แล้ว): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: ถาม Hermes ว่า terminal.timeout เป็นเท่าไร 📋

1. **ทำไปเพื่ออะไร:** ค่าที่เราจะไล่ทั้งบท: เวลาสูงสุด (วินาที) ที่ tool `terminal` รอคำสั่งหนึ่งคำสั่ง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get terminal.timeout
   ```
4. **อธิบาย:** `docker compose exec hermes hermes ...` = รันคำสั่ง hermes ใน container ที่วิ่งอยู่ ผ่าน shim ที่สลับเป็น user hermes (บท 22) · `config get <key>` = พิมพ์ค่าที่ Hermes อ่านได้จาก `config.yaml` รวมกับค่าตั้งต้นในโค้ด (`get_config_value()` `hermes_cli/config.py:3264`) · `terminal.timeout` = key ชื่อ `timeout` ใต้หมวด `terminal:` (จุด = ลงไปหนึ่งชั้น) · บรรทัด `⚠ install out of sync` เป็นคำเตือนของ image (บท 21) ไม่เกี่ยวกับบทนี้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดสุดท้ายเป็น `180` (ผลจริงจาก cloud ด้วย hermes-data ที่เพิ่ง seed แล้วตั้ง model ด้วย `hermes config set` · <b>เลขบรรทัดของคุณอาจต่าง</b> เพราะ wizard บท 22 เขียนไฟล์ใหม่ทั้งไฟล์ ให้ใช้เลขที่เครื่องคุณแสดง)
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   180
   ```
   - 1. 👀 สังเกต `180`: ค่าที่ config get เห็น จำไว้เทียบกับขั้นที่ 14
   📋 แปะผลนี้
6. **ถ้า error:** `Config key not set` = พิมพ์ชื่อ key ผิด (ต้องเป็น `terminal.timeout`)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes (CLI ใน container, user hermes) → DEFAULT_CONFIG (ค่าตั้งต้นในโค้ด) → hermes-data\config.yaml (terminal.timeout)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes (CLI ใน container, user hermes)** (shim สลับเป็น hermes): บท 22
   - ④ **hermes (CLI ใน container, user hermes) → DEFAULT_CONFIG (ค่าตั้งต้นในโค้ด)** (เริ่มจากค่าตั้งต้นในโค้ด): Hermes มีค่าตั้งต้นของทุก key อยู่ในโค้ด แล้วค่อยเอาไฟล์ของเรามาทาบทับ · *เปรียบเทียบ:* เหมือนสูตรมาตรฐานจากสำนักงานใหญ่ ที่สาขาแก้ทับได้บางข้อ
   - ⑤ **DEFAULT_CONFIG (ค่าตั้งต้นในโค้ด) → hermes-data\config.yaml (terminal.timeout)** (ทาบด้วย config.yaml): `_deep_merge()` `:1345` ทับทีละ key (key ที่ไฟล์ไม่เขียน ค่าตั้งต้นยังอยู่)
   - ⑥ **hermes-data\config.yaml (terminal.timeout) → CMD (cmd.exe)** (ผลกลับมาที่จอ): hermes-data\config.yaml (terminal.timeout) → CMD (cmd.exe)

#### ขั้นที่ 5: หาบรรทัด timeout ใน config.yaml 📋

1. **ทำไปเพื่ออะไร:** ดูว่าค่านี้<b>เขียนไว้ในไฟล์ของเราจริง</b> หรือเป็นแค่ค่าตั้งต้นในโค้ด และจดเลขบรรทัดไว้ใช้ขั้นที่ 13
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /n /b /c:"  timeout:" D:\hermes-learn\hermes-data\config.yaml
   ```
4. **อธิบาย:** `findstr` (บท 24) · `/n` = ใส่เลขบรรทัด · `/b` = ต้องอยู่<b>ต้นบรรทัด</b> · `/c:"  timeout:"` = หาข้อความนี้ทั้งก้อนรวมช่องว่าง 2 ตัวข้างหน้า (ไม่มี `/c:` findstr จะแยกคำด้วยช่องว่าง) → ได้เฉพาะ key ชั้นที่สองที่ไม่ได้ถูก comment ไว้ · บรรทัด `141` อยู่ใต้หมวด `terminal:` (เริ่มบรรทัด 136) ส่วน `1598` อยู่ใต้ `code_execution:` คนละเรื่อง · ไฟล์นี้ stage2 คัดลอกจาก `cli-config.yaml.example` ตอนบูตครั้งแรก (`docker/stage2-hook.sh:426`, บท 21) แล้ว wizard เขียนใหม่ (บท 22) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** มีบรรทัด `timeout: 180` **จดเลขบรรทัดของคุณไว้** (ผลจริงจาก cloud ด้วย hermes-data ที่เพิ่ง seed แล้วตั้ง model ด้วย `hermes config set` · <b>เลขบรรทัดของคุณอาจต่าง</b> เพราะ wizard บท 22 เขียนไฟล์ใหม่ทั้งไฟล์ ให้ใช้เลขที่เครื่องคุณแสดง)
   ```text
   141:  timeout: 180
   1598:  timeout: 300         # Max seconds per script before kill (default: 300 = 5 min)
   ```
   - 1. ✋ ต้องทำ `141`: เลขบรรทัดที่ต้องจด (ของคุณอาจต่าง)
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีบรรทัดไหนเลย = ลืม `/c:` หรือพิมพ์ช่องว่างหน้า `timeout` ไม่ครบ 2 ตัว · `FINDSTR: Cannot open` = path ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → findstr (Windows) → hermes-data\config.yaml (terminal.timeout)
   - ① **CMD (cmd.exe) → findstr (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → findstr (Windows)
   - ② **findstr (Windows) → hermes-data\config.yaml (terminal.timeout)** (อ่านไฟล์ผ่าน bind mount): config.yaml ของเราเขียน timeout: 180 ไว้ชัด ๆ ไม่ใช่แค่ใช้ค่าตั้งต้น ข้อนี้สำคัญเพราะ Hermes ให้สิทธิ์ key ที่เขียนไว้มากกว่า key ที่ไม่ได้เขียน · *เปรียบเทียบ:* เหมือนกระดานที่เขียนสั่งไว้ชัด ๆ ต่างจากกระดานที่ว่าง
   - ③ **hermes-data\config.yaml (terminal.timeout) → CMD (cmd.exe)** (บรรทัดที่ตรงกลับมาที่จอ): อ่านอย่างเดียว

#### ขั้นที่ 6: หา TERMINAL_TIMEOUT ใน .env ของ Hermes 📋

1. **ทำไปเพื่ออะไร:** เจอค่าเดียวกันอีกที่: `.env` ของ Hermes มีตัวแปรของ timeout ด้วย และ<b>ค่าไม่ตรงกับ config.yaml</b>
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /n "TERMINAL_TIMEOUT" D:\hermes-learn\hermes-data\.env
   ```
4. **อธิบาย:** แสดงเฉพาะบรรทัดที่มีคำว่า `TERMINAL_TIMEOUT` บรรทัดเดียว ค่า key อื่นใน .env ไม่ขึ้นจอ · `.env` นี้ stage2 คัดลอกจาก `.env.example` (`docker/stage2-hook.sh:425`) ซึ่งมี `TERMINAL_TIMEOUT=60` อยู่ที่บรรทัด 248 (`.env.example:248`) · **ไม่ใช่** `hermes-docker\.env` ของ compose (บท 20, 22: .env สองไฟล์) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ค่าเป็น `60` ส่วน config.yaml เป็น `180` คำถามของบทนี้: Hermes เชื่อไฟล์ไหน (ผลจริงจาก cloud ด้วย hermes-data ที่เพิ่ง seed แล้วตั้ง model ด้วย `hermes config set` · <b>เลขบรรทัดของคุณอาจต่าง</b> เพราะ wizard บท 22 เขียนไฟล์ใหม่ทั้งไฟล์ ให้ใช้เลขที่เครื่องคุณแสดง)
   ```text
   248:TERMINAL_TIMEOUT=60
   ```
   - 1. 👀 สังเกต `60`: ไม่ตรงกับ 180 ใน config.yaml
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีอะไรขึ้น = .env ของคุณไม่มีบรรทัดนี้ (เคยลบเอง) ไม่เป็นไร ทำต่อได้ ชั้น 3 ในขั้นถัดไปจะเป็น `-` · **ห้ามเปลี่ยนคำค้นเป็นคำกว้าง ๆ** เช่น `KEY` เพราะจะเห็นค่า key
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → findstr (Windows) → hermes-data\.env (TERMINAL_TIMEOUT)
   - ① **CMD (cmd.exe) → findstr (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → findstr (Windows)
   - ② **findstr (Windows) → hermes-data\.env (TERMINAL_TIMEOUT)** (อ่านไฟล์ผ่าน bind mount): ค่าเดียวกันถูกเขียนไว้สองที่ และไม่ตรงกัน แปลว่าต้องมีกฎว่าใครชนะ · *เปรียบเทียบ:* เหมือนกระดานเขียน 180 แต่โน้ตในลิ้นชักเขียน 60
   - ③ **hermes-data\.env (TERMINAL_TIMEOUT) → CMD (cmd.exe)** (บรรทัดที่ตรงกลับมาที่จอ): hermes-data\.env (TERMINAL_TIMEOUT) → CMD (cmd.exe)

#### ขั้นที่ 7: สร้างโฟลเดอร์ lab34

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab34
   ```
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab34`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab34 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab34`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 8: เขียน layers.py (ไล่ดูทุกชั้นของค่าเดียว)

1. **ทำไปเพื่ออะไร:** ใช้โค้ดตัวจริงของ Hermes อ่านค่า timeout จากทุกชั้น แล้วบอกว่า terminal tool ใช้ค่าไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab34\layers.py
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab34\layers.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```python
   # layers.py: ไล่ดูว่าค่า terminal.timeout มาจากชั้นไหน แล้วชั้นไหนชนะ (บท 34)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab34\layers.py
   import os
   import sys

   sys.path.insert(0, "/opt/hermes")
   from dotenv import dotenv_values
   from hermes_cli.config import load_config, read_raw_config
   from hermes_cli.config_defaults import DEFAULT_CONFIG
   from hermes_cli.env_loader import load_hermes_dotenv

   KEY, ENV = "timeout", "TERMINAL_TIMEOUT"
   rows = [
       ("1 default in code (DEFAULT_CONFIG)", DEFAULT_CONFIG["terminal"][KEY]),
       ("2 compose environment:", os.environ.get(ENV)),
       ("3 hermes-data\\.env", dotenv_values("/opt/data/.env").get(ENV)),
       ("4 hermes-data\\config.yaml", (read_raw_config().get("terminal") or {}).get(KEY)),
   ]
   load_hermes_dotenv()                     # ทำแบบเดียวกับ gateway ตอนเริ่มทุก turn
   from tools.terminal_tool import _get_env_config

   for name, value in rows:
       print(f"{name:36}: {'-' if value is None else value}")
   print(f"{'hermes config get (load_config)':36}: {load_config()['terminal'][KEY]}")
   print(f"{'= terminal tool uses':36}: {_get_env_config()['timeout']}")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-2 | `# layers.py ...` | คอมเมนต์: ไฟล์นี้ทำอะไร รันยังไง | รันเป็น user hermes เหมือนบท 32-33 |
   | 3-10 | `import ... / sys.path.insert / from ... import` | ให้ import โค้ดของ Hermes ได้ แล้วดึงของจริง 4 ชิ้น | `DEFAULT_CONFIG` `hermes_cli/config_defaults.py:22` · `read_raw_config()` `hermes_cli/config.py:1728` · `load_config()` `:1866` · `load_hermes_dotenv()` `hermes_cli/env_loader.py:986` |
   | 12 | `KEY, ENV = "timeout", "TERMINAL_TIMEOUT"` | ค่าที่เราส่อง: `terminal.timeout` ใน config.yaml คู่กับตัวแปร `TERMINAL_TIMEOUT` | คู่ชื่อนี้มาจากตาราง `TERMINAL_CONFIG_ENV_MAP` `hermes_cli/config.py:1902` |
   | 13-18 | `rows = [ ... ]` | เก็บค่าของ 4 ชั้น**ก่อน**โหลด .env: ค่าตั้งต้นในโค้ด, environment ที่ compose ใส่, บรรทัดใน .env (อ่านด้วย `dotenv_values` แค่ชื่อเดียว ไม่แตะ key อื่น), ไฟล์ config.yaml ดิบ | ชั้น 2 ต้องอ่านก่อนบรรทัด 19 เพราะ `load_hermes_dotenv()` จะเขียนทับ |
   | 19 | `load_hermes_dotenv()` | ทำแบบเดียวกับ gateway ตอนเริ่มทุก turn: อ่าน .env ทับ environment แล้วให้สะพาน terminal.* ทำงานเป็นขั้นสุดท้าย | `hermes_cli/env_loader.py:1063` (override) → `:1127` (สะพาน) |
   | 20 | `from tools.terminal_tool import _get_env_config` | import หลังโหลด .env เพื่อให้เห็นค่าแบบที่ tool เห็น | `tools/terminal_tool.py:889` |
   | 22-23 | `for name, value in rows: print(...)` | พิมพ์ 4 ชั้น ช่องว่างพิมพ์เป็น `-` | - |
   | 24 | `print(... load_config() ...)` | สิ่งที่คำสั่ง `hermes config get` เห็น: DEFAULT_CONFIG + config.yaml (ไม่ดู .env) | `get_config_value()` `hermes_cli/config.py:3264` ใช้ `load_config()` |
   | 25 | `print(... _get_env_config()['timeout'])` | ค่าที่ terminal tool ใช้จริง = คำตอบของบทนี้ | `tools/terminal_tool.py:930` อ่าน `TERMINAL_TIMEOUT` (ไม่มีใช้ 180) |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab34\layers.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab34\layers.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab34\layers.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab34\layers.py** (คุณวางโค้ดแล้ว Save): VS Code → lab34\layers.py

#### ขั้นที่ 9: รัน layers.py ครั้งแรก 📋

1. **ทำไปเพื่ออะไร:** เห็นคำตอบแรก: .env เขียน 60 แต่ terminal tool ใช้ 180 ตาม config.yaml
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab34\layers.py
   ```
4. **อธิบาย:** `-T` + `python3 -` + `<` (บท 30) · `-u hermes` = รันเป็น user hermes (บท 32) เพราะ `.env` เปิดได้เฉพาะเจ้าของ (สิทธิ์ 600 บท 21) · **อ่านผล:** ชั้น 1 ค่าตั้งต้นในโค้ด `180` · ชั้น 2 compose ยังไม่ได้ใส่อะไร `-` · ชั้น 3 `.env` = `60` · ชั้น 4 config.yaml = `180` · บรรทัดสุดท้าย `= terminal tool uses 180` → **config.yaml ชนะ .env** เพราะ key นี้<b>เขียนไว้ใน</b> config.yaml และสะพาน terminal.* ทำงานหลังอ่าน .env (`hermes_cli/env_loader.py:1127`) · เปลี่ยนอะไร: ไม่เปลี่ยน (อ่านอย่างเดียว)
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud ด้วย hermes-data ที่เพิ่ง seed แล้วตั้ง model ด้วย `hermes config set` · <b>เลขบรรทัดของคุณอาจต่าง</b> เพราะ wizard บท 22 เขียนไฟล์ใหม่ทั้งไฟล์ ให้ใช้เลขที่เครื่องคุณแสดง)
   ```text
   1 default in code (DEFAULT_CONFIG)  : 180
   2 compose environment:              : -
   3 hermes-data\.env                  : 60
   4 hermes-data\config.yaml           : 180
   hermes config get (load_config)     : 180
   = terminal tool uses                : 180
   ```
   - 1. 👀 สังเกต `3 hermes-data\.env                  : 60`: ชั้น .env บอก 60
   - 2. 👀 สังเกต `= terminal tool uses                : 180`: แต่ของจริงใช้ 180
   📋 แปะผลนี้
6. **ถ้า error:** `ModuleNotFoundError` = ลืมบรรทัด `sys.path.insert` · `the input device is not a TTY` = ลืม `-T` · `PermissionError: ... /opt/data/.env` = ลืม `-u hermes` · ชั้น 3 เป็น `-` = ขั้นที่ 6 ไม่เจอบรรทัด ทำต่อได้
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab34\layers.py → docker compose (CLI) → python3 ใน container (user hermes) → environment ของ process (จาก compose) → hermes-data\.env (TERMINAL_TIMEOUT) → hermes-data\config.yaml (terminal.timeout) → apply_terminal_config_to_env() (สะพาน terminal.*) → terminal tool (_get_env_config)
   - ① **CMD (cmd.exe) → lab34\layers.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab34\layers.py
   - ② **lab34\layers.py → docker compose (CLI)** (compose รับ stdin): lab34\layers.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): process ใหม่ใน container เดิม ได้ environment ของ container ติดมาด้วย
   - ④ **python3 ใน container (user hermes) → environment ของ process (จาก compose)** (อ่านชั้น 2 ก่อนโหลดอะไร): `os.environ.get("TERMINAL_TIMEOUT")` = ค่าที่ compose ใส่ให้ตอนสร้าง container
   - ⑤ **python3 ใน container (user hermes) → hermes-data\.env (TERMINAL_TIMEOUT)** (load_hermes_dotenv(): อ่าน .env ทับ): `hermes_cli/env_loader.py:1063` โหลดด้วย `override=True` (`:966`) ค่าใน .env จึงทับ environment ของ process
   - ⑥ **python3 ใน container (user hermes) → hermes-data\config.yaml (terminal.timeout)** (อ่าน terminal.* ใน config.yaml): `read_raw_config()` `hermes_cli/config.py:1728` = ไฟล์ดิบไม่รวมค่าตั้งต้น
   - ⑦ **hermes-data\config.yaml (terminal.timeout) → apply_terminal_config_to_env() (สะพาน terminal.*)** (สะพานทำงานเป็นคนสุดท้าย): สะพานคือโค้ดที่คัดลอกค่า terminal.* จาก config.yaml ไปเป็นตัวแปร TERMINAL_* ให้ terminal tool อ่าน มันทำงานหลังอ่าน .env เสมอ ค่าที่เขียนไว้ในไฟล์จึงชนะ · *เปรียบเทียบ:* ผู้จัดการเดินมาเป็นคนสุดท้าย เขียนโน้ตใบใหม่บนเคาน์เตอร์ตามกระดาน โดยไม่แตะโน้ตในลิ้นชัก
   - ⑧ **apply_terminal_config_to_env() (สะพาน terminal.*) → terminal tool (_get_env_config)** (terminal tool อ่าน env ตัวสุดท้าย): `_get_env_config()` `tools/terminal_tool.py:930`

#### ขั้นที่ 10: เขียนแผ่นใส compose.order.yaml

1. **ทำไปเพื่ออะไร:** เพิ่มชั้นที่ 2: ใส่ `TERMINAL_TIMEOUT=111` ให้ container ผ่าน compose โดยไม่แก้ compose.yaml หลัก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code compose.order.yaml
   ```

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\compose.order.yaml` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S
   ```yaml
   # compose.order.yaml: แผ่นใสของบท 34 ใช้คู่กับ compose.yaml v4 (ไม่แก้ไฟล์หลัก)
   # เปิด: docker compose -f compose.yaml -f compose.order.yaml up -d
   # ปิด: docker compose up -d
   services:
     hermes:
       environment:
         TERMINAL_TIMEOUT: "111"
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# compose.order.yaml ...` | คอมเมนต์: แผ่นใสของบทนี้ เปิด/ปิดยังไง | แบบเดียวกับ `compose.dump.yaml` บท 32 |
   | 4-5 | `services: / hermes:` | ชี้ไปที่ service `hermes` ใน compose.yaml หลัก | compose รวมสองไฟล์: map รวมกัน ค่าที่ซ้ำ ไฟล์หลังชนะ |
   | 6-7 | `environment: / TERMINAL_TIMEOUT: "111"` | เพิ่มตัวแปร 1 ตัวให้ process ใน container (ต้องเป็นข้อความ จึงใส่ `"111"`) | ชั้น 2 ของบทนี้ · ตัวแปรเดิม `HERMES_TIMEZONE`, `HERMES_DASHBOARD` ยังอยู่ |

4. **อธิบาย:** วางทั้งไฟล์แล้ว Ctrl+S · ไฟล์เสริมแบบนี้เรียกว่าแผ่นใส (compose override บท 32) · เปลี่ยนอะไร: มีไฟล์ `compose.order.yaml` (ยังไม่มีผลกับ container จนกว่าจะ up)
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** undo: `del compose.order.yaml`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-docker\compose.order.yaml
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-docker\compose.order.yaml** (คุณวางโค้ดแล้ว Save): VS Code → hermes-docker\compose.order.yaml

#### ขั้นที่ 11: ใส่แผ่นใสแล้วสร้าง container ใหม่

1. **ทำไปเพื่ออะไร:** ให้ process ใน container มี `TERMINAL_TIMEOUT=111` ตั้งแต่เกิด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose -f compose.yaml -f compose.order.yaml up -d
   ```
4. **อธิบาย:** `-f` สองครั้ง = รวมสองไฟล์ ไฟล์หลังทับไฟล์แรก (บท 32) · environment เปลี่ยน container เดิมจึงถูก<b>สร้างใหม่</b> (Recreate) ข้อมูลใน hermes-data ไม่หาย (bind mount บท 13) · รอราว 30 วินาทีให้ gateway ขึ้น · เปลี่ยนอะไร: container ใหม่ที่มีตัวแปรเพิ่ม 1 ตัว
5. **ผลที่ควรเห็น:** 4 บรรทัด `Recreate` → `Started`
   ```text
    Container hermes-learn-hermes-1 Recreate
    Container hermes-learn-hermes-1 Recreated
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** `yaml: line ...` = ย่อหน้าใน compose.order.yaml ผิด (ใช้ space ไม่ใช่ tab) · undo: `docker compose up -d` (ขั้นที่ 19)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes-docker\compose.order.yaml → Docker Engine (WSL2) → environment ของ process (จาก compose)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up พร้อมสองไฟล์): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes-docker\compose.order.yaml** (รวม compose.yaml + แผ่นใส): docker compose (CLI) → hermes-docker\compose.order.yaml
   - ③ **docker compose (CLI) → Docker Engine (WSL2)** (config เปลี่ยน → สร้าง container ใหม่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ④ **Docker Engine (WSL2) → environment ของ process (จาก compose)** (ตัวแปรติดไปกับทุก process ใน container): environment ที่ compose ใส่ คือชั้นที่อยู่นอก Hermes ทั้งหมด Hermes เห็นมันตั้งแต่ process เกิด · *เปรียบเทียบ:* เหมือนโน้ตที่เจ้าของตึกแปะไว้หน้าประตูก่อนร้านเปิด

#### ขั้นที่ 12: รัน layers.py หลังใส่แผ่นใส 📋

1. **ทำไปเพื่ออะไร:** ดูว่า environment จาก compose ชนะใครได้บ้าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab34\layers.py
   ```
4. **อธิบาย:** **อ่านผล:** ชั้น 2 เป็น `111` แล้ว แต่ผลยังเป็น `180` · ลำดับจริงใน `load_hermes_dotenv()`: (1) environment จาก compose มีอยู่ก่อน → (2) อ่าน `.env` แบบ `override=True` ค่า `60` จึง<b>ทับ</b> `111` (`hermes_cli/env_loader.py:1063`, docstring `:993` "~/.hermes/.env overrides stale shell exports") → (3) สะพาน terminal.* เขียน `180` จาก config.yaml ทับอีกที · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud ด้วย hermes-data ที่เพิ่ง seed แล้วตั้ง model ด้วย `hermes config set` · <b>เลขบรรทัดของคุณอาจต่าง</b> เพราะ wizard บท 22 เขียนไฟล์ใหม่ทั้งไฟล์ ให้ใช้เลขที่เครื่องคุณแสดง)
   ```text
   1 default in code (DEFAULT_CONFIG)  : 180
   2 compose environment:              : 111
   3 hermes-data\.env                  : 60
   4 hermes-data\config.yaml           : 180
   hermes config get (load_config)     : 180
   = terminal tool uses                : 180
   ```
   - 1. 👀 สังเกต `2 compose environment:              : 111`: ชั้น compose มีค่าแล้ว
   - 2. 👀 สังเกต `= terminal tool uses                : 180`: แต่ยังแพ้
   📋 แปะผลนี้
6. **ถ้า error:** ชั้น 2 ยังเป็น `-` = ขั้นที่ 11 ลืม `-f compose.order.yaml` หรือยังไม่ได้ Save ไฟล์
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab34\layers.py → docker compose (CLI) → python3 ใน container (user hermes) → environment ของ process (จาก compose) → hermes-data\.env (TERMINAL_TIMEOUT) → hermes-data\config.yaml (terminal.timeout) → apply_terminal_config_to_env() (สะพาน terminal.*) → terminal tool (_get_env_config)
   - ① **CMD (cmd.exe) → lab34\layers.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab34\layers.py
   - ② **lab34\layers.py → docker compose (CLI)** (compose รับ stdin): lab34\layers.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): process ใหม่ใน container เดิม ได้ environment ของ container ติดมาด้วย
   - ④ **python3 ใน container (user hermes) → environment ของ process (จาก compose)** (อ่านชั้น 2 ก่อนโหลดอะไร): `os.environ.get("TERMINAL_TIMEOUT")` = ค่าที่ compose ใส่ให้ตอนสร้าง container
   - ⑤ **python3 ใน container (user hermes) → hermes-data\.env (TERMINAL_TIMEOUT)** (load_hermes_dotenv(): อ่าน .env ทับ): `hermes_cli/env_loader.py:1063` โหลดด้วย `override=True` (`:966`) ค่าใน .env จึงทับ environment ของ process
   - ⑥ **python3 ใน container (user hermes) → hermes-data\config.yaml (terminal.timeout)** (อ่าน terminal.* ใน config.yaml): `read_raw_config()` `hermes_cli/config.py:1728` = ไฟล์ดิบไม่รวมค่าตั้งต้น
   - ⑦ **hermes-data\config.yaml (terminal.timeout) → apply_terminal_config_to_env() (สะพาน terminal.*)** (สะพานทำงานเป็นคนสุดท้าย): `_reapply_terminal_config_bridge()` `hermes_cli/env_loader.py:1127` → `apply_terminal_config_to_env()` `hermes_cli/config.py:1994`: key ที่**เขียนไว้ในไฟล์**ทับ env · key ที่ไม่มีในไฟล์ใช้ค่าตั้งต้นได้แค่เมื่อ env ว่าง
   - ⑧ **apply_terminal_config_to_env() (สะพาน terminal.*) → terminal tool (_get_env_config)** (terminal tool อ่าน env ตัวสุดท้าย): `_get_env_config()` `tools/terminal_tool.py:930`

#### ขั้นที่ 13: ปิด key timeout ใน config.yaml ชั่วคราว

1. **ทำไปเพื่ออะไร:** ทดลองว่าถ้า config.yaml<b>ไม่เขียน</b> key นี้ ใครชนะ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\config.yaml
   ```
4. **อธิบาย:** ไฟล์ยาวราว 2,000 บรรทัด **ไม่ต้องวางทั้งไฟล์ แก้บรรทัดเดียว:** (1) กด **Ctrl+G** พิมพ์เลขบรรทัดที่จดจากขั้นที่ 5 แล้ว Enter (2) ดูให้แน่ว่าบรรทัดนั้นคือ `  timeout: 180` ใต้ `terminal:` (3) กด **Ctrl+/** VS Code ใส่ `# ` หน้า key = comment (YAML ไม่อ่านบรรทัดที่ขึ้นต้นด้วย `#`) (4) Ctrl+S · ทำแบบนี้แทน `hermes config unset` เพราะ unset จะลบบรรทัดใน .env ไปด้วย (`hermes_cli/config.py:3361`) และลบ comment ที่ติดอยู่ใต้ key · เปลี่ยนอะไร: config.yaml 1 บรรทัด (ขั้นที่ 15 เอากลับ)
5. **ผลที่ควรเห็น:** บรรทัดนั้นเปลี่ยนจากบนเป็นล่าง (ย่อหน้า 2 ช่องเท่าเดิม)
   ```text
     timeout: 180
     # timeout: 180
   ```
   - 1. ✋ ต้องทำ `# timeout: 180`: หลังกด Ctrl+/
6. **ถ้า error:** Ctrl+/ ไม่ทำงาน = พิมพ์ `#` และช่องว่างหน้า `timeout` เอง · เผลอแก้บรรทัดอื่น = Ctrl+Z ก่อน Save หรือปิดแท็บโดยไม่ Save · undo: ขั้นที่ 15
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → VS Code** (เปิด config.yaml): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-data\config.yaml** (Ctrl+G → Ctrl+/ → Ctrl+S): แก้ผ่าน bind mount = แก้ไฟล์ที่ `/opt/data/config.yaml` ทันที

#### ขั้นที่ 14: รัน layers.py หลังปิด key 📋

1. **ทำไปเพื่ออะไร:** เห็นกับดัก: `config get` ยังบอก 180 แต่ของจริงใช้ 60
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab34\layers.py
   ```
4. **อธิบาย:** **อ่านผล:** ชั้น 4 เป็น `-` (ไฟล์ไม่มี key นี้แล้ว) · สะพานเห็นว่าไม่มีใน config.yaml จึง<b>ไม่ทับ</b> env (ค่าตั้งต้น 180 ใช้ได้แค่เมื่อ env ว่าง `hermes_cli/config.py:1994`) → ค่าจาก `.env` `60` ชนะ `111` ของ compose · แต่ `hermes config get` ยังพิมพ์ `180` เพราะมันดูแค่ DEFAULT_CONFIG + config.yaml ไม่ดู .env · **บทเรียน:** อยากรู้ค่าที่ใช้จริงของ terminal.* ต้องดูทั้งสองไฟล์ · ไม่ต้อง restart: layers.py เป็น process ใหม่ทุกครั้ง (gateway เองอ่าน .env ใหม่ทุก turn ตาม docs `configuration.md:86` และ `load_config()` อ่านไฟล์ใหม่เมื่อไฟล์เปลี่ยน `_load_config_cache_sig()` `hermes_cli/config.py:1999`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud ด้วย hermes-data ที่เพิ่ง seed แล้วตั้ง model ด้วย `hermes config set` · <b>เลขบรรทัดของคุณอาจต่าง</b> เพราะ wizard บท 22 เขียนไฟล์ใหม่ทั้งไฟล์ ให้ใช้เลขที่เครื่องคุณแสดง)
   ```text
   1 default in code (DEFAULT_CONFIG)  : 180
   2 compose environment:              : 111
   3 hermes-data\.env                  : 60
   4 hermes-data\config.yaml           : -
   hermes config get (load_config)     : 180
   = terminal tool uses                : 60
   ```
   - 1. 👀 สังเกต `hermes config get (load_config)     : 180`: config get ยังบอก 180
   - 2. 👀 สังเกต `= terminal tool uses                : 60`: ของจริงใช้ 60 จาก .env
   📋 แปะผลนี้
6. **ถ้า error:** ชั้น 4 ยังเป็น `180` = ยังไม่ได้ Save ขั้นที่ 13 หรือ comment ผิดบรรทัด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab34\layers.py → docker compose (CLI) → python3 ใน container (user hermes) → environment ของ process (จาก compose) → hermes-data\.env (TERMINAL_TIMEOUT) → hermes-data\config.yaml (terminal.timeout) → apply_terminal_config_to_env() (สะพาน terminal.*) → terminal tool (_get_env_config)
   - ① **CMD (cmd.exe) → lab34\layers.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab34\layers.py
   - ② **lab34\layers.py → docker compose (CLI)** (compose รับ stdin): lab34\layers.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): process ใหม่ใน container เดิม ได้ environment ของ container ติดมาด้วย
   - ④ **python3 ใน container (user hermes) → environment ของ process (จาก compose)** (อ่านชั้น 2 ก่อนโหลดอะไร): `os.environ.get("TERMINAL_TIMEOUT")` = ค่าที่ compose ใส่ให้ตอนสร้าง container
   - ⑤ **python3 ใน container (user hermes) → hermes-data\.env (TERMINAL_TIMEOUT)** (load_hermes_dotenv(): อ่าน .env ทับ): `hermes_cli/env_loader.py:1063` โหลดด้วย `override=True` (`:966`) ค่าใน .env จึงทับ environment ของ process
   - ⑥ **python3 ใน container (user hermes) → hermes-data\config.yaml (terminal.timeout)** (อ่าน terminal.* ใน config.yaml): `read_raw_config()` `hermes_cli/config.py:1728` = ไฟล์ดิบไม่รวมค่าตั้งต้น
   - ⑦ **hermes-data\config.yaml (terminal.timeout) → apply_terminal_config_to_env() (สะพาน terminal.*)** (สะพานทำงานเป็นคนสุดท้าย): ถ้า config.yaml ไม่เขียน key นั้น สะพานจะไม่ทับ ตัวแปรที่มีอยู่แล้วจึงชนะ ค่าตั้งต้นในโค้ดใช้เฉพาะตอนไม่มีใครตั้งอะไรเลย · *เปรียบเทียบ:* กระดานว่างเรื่องนี้ ผู้จัดการจึงไม่เขียนทับ พ่อครัวทำตามโน้ตในลิ้นชัก
   - ⑧ **apply_terminal_config_to_env() (สะพาน terminal.*) → terminal tool (_get_env_config)** (terminal tool อ่าน env ตัวสุดท้าย): `_get_env_config()` `tools/terminal_tool.py:930`

#### ขั้นที่ 15: เอา key timeout กลับ

1. **ทำไปเพื่ออะไร:** คืน config.yaml เป็นเหมือนเดิมก่อนทดลองต่อ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\config.yaml
   ```
4. **อธิบาย:** Ctrl+G บรรทัดเดิม → **Ctrl+/** อีกครั้ง (เอา `# ` ออก) → Ctrl+S · ต้องเหลือย่อหน้า 2 ช่องหน้า `timeout` (YAML ใช้ย่อหน้าบอกว่าอยู่หมวดไหน) · เปลี่ยนอะไร: config.yaml กลับเหมือนขั้นที่ 5
5. **ผลที่ควรเห็น:** บรรทัดกลับเป็น
   ```text
     timeout: 180
   ```
6. **ถ้า error:** ย่อหน้าเหลือ 0 หรือ 4 ช่อง = YAML ผิดหมวด แก้ให้เป็น 2 ช่องพอดี แล้วรันขั้นที่ 5 ตรวจ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → hermes-data\config.yaml
   - ① **CMD (cmd.exe) → VS Code** (เปิด config.yaml): CMD (cmd.exe) → VS Code
   - ② **VS Code → hermes-data\config.yaml** (Ctrl+G → Ctrl+/ → Ctrl+S): VS Code → hermes-data\config.yaml

#### ขั้นที่ 16: ตั้ง terminal.timeout ด้วยคำสั่ง hermes

1. **ทำไปเพื่ออะไร:** ใช้ทางที่ Hermes แนะนำ แล้วดูว่ามันเขียนไฟล์ไหนบ้าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config set terminal.timeout 240
   ```
4. **อธิบาย:** `docker compose exec hermes hermes ...` = รันคำสั่ง hermes ใน container ที่วิ่งอยู่ ผ่าน shim ที่สลับเป็น user hermes (บท 22) · `config set <key> <ค่า>` = เขียนค่าลง config.yaml (`set_config_value()` `hermes_cli/config.py:3142`) · ชื่อมีจุดตัวเล็ก → config.yaml · ชื่อตัวใหญ่ล้วนอย่าง `ANTHROPIC_API_KEY` → .env (docs `configuration.md:54`) · ข้อความบอกแค่ config.yaml แต่ขั้นถัดไปจะเห็นว่ามันเขียน .env ด้วย · เปลี่ยนอะไร: config.yaml และ .env
5. **ผลที่ควรเห็น:** 
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   ✓ Set terminal.timeout = 240 in /opt/data/config.yaml
   ```
6. **ถ้า error:** `Unknown key` / did-you-mean = พิมพ์ชื่อ key ผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes (CLI ใน container, user hermes) → hermes-data\config.yaml (terminal.timeout) → hermes-data\.env (TERMINAL_TIMEOUT)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes (CLI ใน container, user hermes)** (shim สลับเป็น hermes): Docker Engine (WSL2) → hermes (CLI ใน container, user hermes)
   - ④ **hermes (CLI ใน container, user hermes) → hermes-data\config.yaml (terminal.timeout)** (เขียน config.yaml): `set_config_value()` `hermes_cli/config.py:3142`
   - ⑤ **hermes (CLI ใน container, user hermes) → hermes-data\.env (TERMINAL_TIMEOUT)** (เขียน .env ให้ตรงกันด้วย): คำสั่ง hermes config set กับ key ในหมวด terminal เขียนสองไฟล์พร้อมกัน เพื่อไม่ให้สองไฟล์ขัดกันแบบที่เราเห็นในขั้นที่ 5-6 · *เปรียบเทียบ:* ผู้จัดการแก้กระดานแล้วแก้โน้ตในลิ้นชักให้ตรงกันในทีเดียว
   - ⑥ **hermes-data\.env (TERMINAL_TIMEOUT) → CMD (cmd.exe)** (ผลกลับมาที่จอ): hermes-data\.env (TERMINAL_TIMEOUT) → CMD (cmd.exe)

#### ขั้นที่ 17: ดูสองไฟล์พร้อมกัน 📋

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่า `config set` เขียนทั้ง config.yaml และ .env
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /n /c:"  timeout: 240" /c:"TERMINAL_TIMEOUT" D:\hermes-learn\hermes-data\config.yaml D:\hermes-learn\hermes-data\.env
   ```
4. **อธิบาย:** `/c:"..."` สองครั้ง = หาข้อความ<b>ก้อนใดก้อนหนึ่ง</b> · ใส่ไฟล์สองไฟล์ findstr จึงพิมพ์ชื่อไฟล์หน้าเลขบรรทัด · ค้นแค่ `TERMINAL_TIMEOUT` ใน .env ค่า key อื่นไม่ขึ้นจอ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** สองบรรทัด ค่า `240` ทั้งคู่ (ผลจริงจาก cloud ด้วย hermes-data ที่เพิ่ง seed แล้วตั้ง model ด้วย `hermes config set` · <b>เลขบรรทัดของคุณอาจต่าง</b> เพราะ wizard บท 22 เขียนไฟล์ใหม่ทั้งไฟล์ ให้ใช้เลขที่เครื่องคุณแสดง)
   ```text
   D:\hermes-learn\hermes-data\config.yaml:141:  timeout: 240
   D:\hermes-learn\hermes-data\.env:248:TERMINAL_TIMEOUT=240
   ```
   - 1. 👀 สังเกต `TERMINAL_TIMEOUT=240`: .env ถูกเขียนด้วย
   📋 แปะผลนี้
6. **ถ้า error:** ไม่มีบรรทัด config.yaml = ย่อหน้าหน้า `timeout` ใน `/c:` ไม่ครบ 2 ช่อง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → findstr (Windows) → hermes-data\config.yaml (terminal.timeout) → hermes-data\.env (TERMINAL_TIMEOUT)
   - ① **CMD (cmd.exe) → findstr (Windows)** (พิมพ์คำสั่ง): CMD (cmd.exe) → findstr (Windows)
   - ② **findstr (Windows) → hermes-data\config.yaml (terminal.timeout)** (อ่าน config.yaml): findstr (Windows) → hermes-data\config.yaml (terminal.timeout)
   - ③ **findstr (Windows) → hermes-data\.env (TERMINAL_TIMEOUT)** (อ่าน .env (เฉพาะคำนี้)): findstr (Windows) → hermes-data\.env (TERMINAL_TIMEOUT)
   - ④ **hermes-data\.env (TERMINAL_TIMEOUT) → CMD (cmd.exe)** (ผลกลับมาที่จอ): hermes-data\.env (TERMINAL_TIMEOUT) → CMD (cmd.exe)

#### ขั้นที่ 18: คืนค่า timeout เป็น 180

1. **ทำไปเพื่ออะไร:** คืนค่าเดิมให้ Hermes ตัวจริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config set terminal.timeout 180
   ```
4. **อธิบาย:** คำสั่งเดิมของขั้นที่ 16 · หลังขั้นนี้ `.env` จะเป็น `TERMINAL_TIMEOUT=180` (ไม่ใช่ 60 แบบตอนเริ่ม) เพราะคำสั่งเขียนสองไฟล์ ไม่มีผลเสีย สองไฟล์ตรงกันแล้ว · เปลี่ยนอะไร: config.yaml และ .env
5. **ผลที่ควรเห็น:** 
   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   ✓ Set terminal.timeout = 180 in /opt/data/config.yaml
   ```
6. **ถ้า error:** อยากได้ 60 ใน .env กลับจริง ๆ: `docker compose exec hermes hermes config set TERMINAL_TIMEOUT 60` (ชื่อตัวใหญ่ → เขียนแค่ .env) ไม่จำเป็น
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → hermes (CLI ใน container, user hermes) → hermes-data\config.yaml (terminal.timeout) → hermes-data\.env (TERMINAL_TIMEOUT)
   - ① **CMD (cmd.exe) → hermes (CLI ใน container, user hermes)** (config set (ผ่าน exec + shim)): CMD (cmd.exe) → hermes (CLI ใน container, user hermes)
   - ② **hermes (CLI ใน container, user hermes) → hermes-data\config.yaml (terminal.timeout)** (เขียน config.yaml): hermes (CLI ใน container, user hermes) → hermes-data\config.yaml (terminal.timeout)
   - ③ **hermes (CLI ใน container, user hermes) → hermes-data\.env (TERMINAL_TIMEOUT)** (เขียน .env): hermes (CLI ใน container, user hermes) → hermes-data\.env (TERMINAL_TIMEOUT)
   - ④ **hermes-data\.env (TERMINAL_TIMEOUT) → CMD (cmd.exe)** (ผลกลับมาที่จอ): hermes-data\.env (TERMINAL_TIMEOUT) → CMD (cmd.exe)

#### ขั้นที่ 19: ถอดแผ่นใส

1. **ทำไปเพื่ออะไร:** กลับไปใช้ compose.yaml หลักอย่างเดียว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** ไม่ใส่ `-f` = ใช้ compose.yaml ไฟล์เดียว · environment ต่างจาก container ที่รันอยู่ จึงสร้างใหม่อีกครั้ง (บท 32) · ไฟล์ `compose.order.yaml` ยังอยู่ ไม่มีผลถ้าไม่ใส่ `-f` · เปลี่ยนอะไร: container ไม่มี `TERMINAL_TIMEOUT` แล้ว
5. **ผลที่ควรเห็น:** 4 บรรทัด `Recreate` → `Started`
   ```text
    Container hermes-learn-hermes-1 Recreate
    Container hermes-learn-hermes-1 Recreated
    Container hermes-learn-hermes-1 Starting
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** เห็น `Running` = ไม่ได้ใส่แผ่นใสตั้งแต่ขั้นที่ 11 ไม่เป็นไร
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → environment ของ process (จาก compose)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up ด้วยไฟล์หลัก): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (config เปลี่ยน → สร้างใหม่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → environment ของ process (จาก compose)** (environment ไม่มีตัวแปรนี้แล้ว): Docker Engine (WSL2) → environment ของ process (จาก compose)

#### ขั้นที่ 20: รัน layers.py ครั้งสุดท้าย 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่าทุกอย่างกลับเป็นปกติ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab34\layers.py
   ```
4. **อธิบาย:** ชั้น 2 กลับเป็น `-` · ชั้น 3 เป็น `180` (จากขั้นที่ 18) · ผล `180` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud ด้วย hermes-data ที่เพิ่ง seed แล้วตั้ง model ด้วย `hermes config set` · <b>เลขบรรทัดของคุณอาจต่าง</b> เพราะ wizard บท 22 เขียนไฟล์ใหม่ทั้งไฟล์ ให้ใช้เลขที่เครื่องคุณแสดง)
   ```text
   1 default in code (DEFAULT_CONFIG)  : 180
   2 compose environment:              : -
   3 hermes-data\.env                  : 180
   4 hermes-data\config.yaml           : 180
   hermes config get (load_config)     : 180
   = terminal tool uses                : 180
   ```
   📋 แปะผลนี้
6. **ถ้า error:** ชั้น 2 ยังเป็น `111` = ขั้นที่ 19 ยังไม่ได้รัน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab34\layers.py → docker compose (CLI) → python3 ใน container (user hermes) → environment ของ process (จาก compose) → hermes-data\.env (TERMINAL_TIMEOUT) → hermes-data\config.yaml (terminal.timeout) → apply_terminal_config_to_env() (สะพาน terminal.*) → terminal tool (_get_env_config)
   - ① **CMD (cmd.exe) → lab34\layers.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab34\layers.py
   - ② **lab34\layers.py → docker compose (CLI)** (compose รับ stdin): lab34\layers.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): process ใหม่ใน container เดิม ได้ environment ของ container ติดมาด้วย
   - ④ **python3 ใน container (user hermes) → environment ของ process (จาก compose)** (อ่านชั้น 2 ก่อนโหลดอะไร): `os.environ.get("TERMINAL_TIMEOUT")` = ค่าที่ compose ใส่ให้ตอนสร้าง container
   - ⑤ **python3 ใน container (user hermes) → hermes-data\.env (TERMINAL_TIMEOUT)** (load_hermes_dotenv(): อ่าน .env ทับ): `hermes_cli/env_loader.py:1063` โหลดด้วย `override=True` (`:966`) ค่าใน .env จึงทับ environment ของ process
   - ⑥ **python3 ใน container (user hermes) → hermes-data\config.yaml (terminal.timeout)** (อ่าน terminal.* ใน config.yaml): `read_raw_config()` `hermes_cli/config.py:1728` = ไฟล์ดิบไม่รวมค่าตั้งต้น
   - ⑦ **hermes-data\config.yaml (terminal.timeout) → apply_terminal_config_to_env() (สะพาน terminal.*)** (สะพานทำงานเป็นคนสุดท้าย): `_reapply_terminal_config_bridge()` `hermes_cli/env_loader.py:1127` → `apply_terminal_config_to_env()` `hermes_cli/config.py:1994`: key ที่**เขียนไว้ในไฟล์**ทับ env · key ที่ไม่มีในไฟล์ใช้ค่าตั้งต้นได้แค่เมื่อ env ว่าง
   - ⑧ **apply_terminal_config_to_env() (สะพาน terminal.*) → terminal tool (_get_env_config)** (terminal tool อ่าน env ตัวสุดท้าย): `_get_env_config()` `tools/terminal_tool.py:930`

#### ขั้นที่ 21: กลับไปที่ repo บทเรียน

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

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน** · **ลำดับ merge:** PR #72 (บท 33) ก่อน แล้วค่อย PR นี้ (บท 34) เพราะ PR นี้ต่อจาก branch ของบท 33 · PR ของบท 35 ต่อจาก PR นี้อีกที

#### ขั้นที่ 22: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 34 ที่ยังอยู่ใน PR #75
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 75
   ```
4. **อธิบาย:** ดึง branch `claude/project-thread-57w486` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 34 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-57w486'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 23: เปิดเว็บบทเรียนดูบท 34

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/34-config-order.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 24: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 75` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 25: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 75
   ```
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 26: merge บท 34

1. **ทำไปเพื่ออะไร:** รวมบท 34 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 75 --merge
   ```
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 34 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#75 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 27: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 34 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 28: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 34 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```
4. **อธิบาย:** ดึง merge commit ของ PR #75 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 29: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 30: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #75 ...`
6. **ถ้า error:** ไม่เห็น #75 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 31: ติด tag lesson-34

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-34 --target main --title "Lesson 34" --generate-notes
   ```
4. **อธิบาย:** สร้าง release + tag `lesson-34` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-34
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-34 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-34 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 32: build เว็บและ /v/34/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/34/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/34/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #73
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 33: ปิดเว็บบทเรียน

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

**(1) ตั้งค่าที่เดียวต่อหนึ่งเรื่อง:** ระบบที่มี Hermes หลายตัว ควรกำหนดว่าค่าไหนมาจากไฟล์ไหน (เช่น ทุกอย่างใน config.yaml, key ใน .env, ไม่ใส่ TERMINAL_* ใน compose) ไม่งั้นต้องไล่ 5 ชั้นทุกครั้งที่ผลไม่ตรง · **(2) ค่าที่ผู้ดูแลต้องบังคับ:** ใช้ชั้น managed (`/etc/hermes` หรือ `HERMES_MANAGED_DIR`) ที่ชนะทุกชั้น เหมาะกับแอปองค์กรที่ไม่อยากให้ผู้ใช้ปิด guardrail เอง (บท 75) · **(3) อย่าเชื่อคำสั่งอ่านค่าตัวเดียว:** `config get` ไม่เห็น .env · ตอนออกแบบ dashboard ของระบบ ให้แสดง "ค่าที่ใช้จริง" แบบ layers.py · **(4) gateway โหลดใหม่ทุก turn:** แก้ .env แล้ว turn ถัดไปเห็นเลย (docs `configuration.md:86`) และ config.yaml ถูกอ่านใหม่เมื่อไฟล์เปลี่ยน (`hermes_cli/config.py:1999`) ระบบที่สั่งเปลี่ยนค่ากลางทางจึงทำได้โดยไม่ restart แต่ต้องระวังผลกับงานที่กำลังรัน

## 9. Quiz

ทำไมขั้นที่ 9 terminal tool ใช้ 180 ทั้งที่ .env เขียน 60
   - .env เสีย
   - **config.yaml เขียน `terminal.timeout` ไว้ และสะพาน terminal.* ทำงานหลังอ่าน .env**
   - ค่าตั้งต้นชนะทุกอย่าง
   - compose ทับ
   (`_reapply_terminal_config_bridge()` `hermes_cli/env_loader.py:1127` + `hermes_cli/config.py:1994`)
environment จาก compose (`111`) กับ .env (`60`) ชนกัน ใครชนะ
   - compose
   - ค่าเฉลี่ย
   - **.env เพราะโหลดด้วย `override=True`**
   - ตัวที่ยาวกว่า
   (ขั้นที่ 14: ผล 60 · `hermes_cli/env_loader.py:1063`)
ขั้นที่ 14 `hermes config get terminal.timeout` บอกอะไร และทำไม
   - **180 เพราะมันดูแค่ DEFAULT_CONFIG + config.yaml ไม่ดู .env**
   - 60 เหมือนของจริง
   - 111
   - error
   (`get_config_value()` ใช้ `load_config()` (`hermes_cli/config.py:3264`))
`hermes config set terminal.timeout 240` เขียนไฟล์ไหน
   - config.yaml อย่างเดียว
   - .env อย่างเดียว
   - compose.yaml
   - **config.yaml และ .env**
   ("Keep .env in sync" `hermes_cli/config.py:3244` · ขั้นที่ 17)
ทำไมขั้นที่ 13 แก้ config.yaml ด้วย Ctrl+/ แทน `hermes config unset`
   - unset ไม่มีจริง
   - **unset ลบบรรทัดใน .env ไปด้วย การทดลองจะไม่เห็นชั้น .env**
   - Ctrl+/ เร็วกว่า
   - unset ต้อง restart
   (`unset_config_value()` ลบทั้งสองที่ `hermes_cli/config.py:3361-3363`)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #75
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #75, tag `lesson-34`, `/v/34/` เปิดได้, ปิด issue #73

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋)
- เลขบรรทัดของ `timeout` ใน config.yaml บนเครื่องจริง (cloud = 141 หลัง `config set`) ยังไม่ยืนยัน
- `findstr` ที่มี `/c:` สองครั้งกับสองไฟล์ (ขั้นที่ 17) แสดงชื่อไฟล์เต็มหน้าเลขบรรทัด ยังไม่ยืนยันบน Windows

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| ชั้นของค่าตั้ง (config layers) | ค่าหนึ่งค่าของ Hermes มีได้หลายที่พร้อมกัน: flag ในคำสั่ง, `config.yaml`, `.env` ของ Hermes, environment ที่ compose ใส่ และค่าตั้งต้นในโค้ด (`DEFAULT_CONFIG`) โค้ดแต่ละส่วนมีกฎว่าชั้นไหนทับชั้นไหน ต้องไล่ทุกชั้นจึงรู้ค่าที่ใช้จริง | เหมือนคำสั่งเรื่องเดียวกันที่เขียนไว้ทั้งในสูตรสำนักงานใหญ่ โน้ตหน้าประตู โน้ตในลิ้นชัก และกระดานผู้จัดการ |
| `DEFAULT_CONFIG` (ค่าตั้งต้นในโค้ด) | dict ใน `hermes_cli/config_defaults.py` ที่มีค่าตั้งต้นของทุก key `load_config()` เริ่มจากสำเนาของมันแล้วทาบด้วย `config.yaml` key ที่ไฟล์ไม่เขียนจึงยังมีค่า | เหมือนสูตรมาตรฐานจากสำนักงานใหญ่ ที่สาขาเขียนทับได้บางข้อ |
| deep merge (รวมแบบลงลึก) | การรวม dict สองชั้นโดยลงไปทีละหมวด: ถ้าทั้งสองฝั่งเป็น dict ให้รวมข้างในต่อ ถ้าไม่ใช่ ให้ค่าฝั่งหลังทับ ทำให้แก้ `terminal.timeout` ใน config.yaml แล้ว `terminal.backend` ค่าตั้งต้นยังอยู่ | เหมือนแก้เฉพาะบรรทัดที่ต้องการในแบบฟอร์ม บรรทัดอื่นยังเป็นของเดิม |
| สะพาน `terminal.*` → `TERMINAL_*` | โค้ด `apply_terminal_config_to_env()` ที่คัดลอกค่าในหมวด `terminal:` ของ config.yaml ไปเป็นตัวแปร `TERMINAL_*` ที่ terminal tool อ่าน key ที่เขียนไว้ในไฟล์ทับตัวแปรเดิมเสมอ key ที่ไม่ได้เขียนจะเติมเฉพาะตอนตัวแปรยังไม่มี และทำงานหลังอ่าน `.env` ทุกครั้ง | เหมือนผู้จัดการที่เดินมาเป็นคนสุดท้าย เขียนทับโน้ตตามกระดานเฉพาะเรื่องที่กระดานเขียนไว้ |
| key ที่เขียนไว้ (explicit) vs ค่าตั้งต้น | key ที่อยู่ในไฟล์ `config.yaml` จริง (อ่านด้วย `read_raw_config()`) มีสิทธิ์มากกว่า key ที่ได้มาจากค่าตั้งต้น ค่าเดียวกัน 180 จึงมีผลต่างกันได้ ขึ้นกับว่าเขียนไว้ในไฟล์หรือไม่ | เหมือนกระดานที่เขียนว่า 180 นาที ต่างจากกระดานว่างที่พ่อครัวต้องเดาเอาจากสูตรมาตรฐาน |
| `${VAR}` ใน config.yaml | การเขียนชื่อตัวแปร environment แทนค่าจริงใน config.yaml เช่น `${HERMES_MODEL_API_KEY}` ตอนโหลด `_expand_env_vars()` แทนที่ด้วยค่าของตัวแปร Hermes ใช้วิธีนี้เก็บ key ไว้ใน .env แล้วให้ config.yaml แค่อ้างชื่อ | เหมือนเขียนในใบสั่งว่า "ดูรหัสในตู้เซฟช่อง 3" แทนการเขียนรหัสลงไปตรง ๆ |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [ลำดับค่า (precedence)](12-compose-env.md) (บท 12) · [override (ค่าไหนชนะ)](22-setup-wizard.md) (บท 22) · [.env สองไฟล์](20-compose-hermes.md) (บท 20) · [config.yaml](21-first-boot.md) (บท 21) · [compose override (ไฟล์ compose ซ้อน)](31-cli-to-loop.md) (บท 31) · [environment: / env_file:](12-compose-env.md) (บท 12) · [seed (ไฟล์ตั้งต้น)](21-first-boot.md) (บท 21)
<!-- glossary:end -->
