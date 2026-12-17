# บท 46: browser tool

- Phase 4: Tools และ security · anatomy: `tools`, `security` · shell: [CMD] (สคริปต์รันใน container ผ่าน `docker compose exec`)
- issue #96 · PR #98 · หน้าเว็บ `site/lessons/46-browser-tool.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-17) กับ image v0.23.6 · **บทนี้ไม่เรียก Claude และเว็บที่เปิดเป็นเว็บจำลองใน container**
> **ไฟล์ที่สร้างเอง:** `hermes-docker\lab46\browser.py` · **ไม่แก้ config.yaml**
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** Claude ใช้เว็บผ่าน tool **browser_exec** ตัวเดียว โดยส่ง**โค้ด Python** ที่เรียก helper (`new_tab`, `js`, `capture_screenshot`) · Hermes **ตรวจทุก URL ในโค้ด**ก่อน (metadata ห้ามเสมอ, ที่อยู่ภายในห้ามเมื่อ terminal ไม่ใช่ local) → หา browser (ค่าตั้งต้น = **Chromium ใน container**) → **browser-harness** รันโค้ดสั่ง Chromium ผ่าน CDP → ไฟล์ไปอยู่ใน**โฟลเดอร์งาน**ใน hermes-data → tool result `{success, exit_code, output, workspace}` · หน้าเว็บกับไฟล์ค้างข้ามรอบ แต่ตัวแปร Python หาย

เส้นทางย่อ: tool call → browser_exec → ยาม URL → หา browser → Chromium → harness → โฟลเดอร์งาน → tool result

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** ร้านส่งคนไปซื้อของที่ตลาด: ใบงานเขียนเป็นขั้นตอน (โค้ด) · ยามดูที่อยู่ก่อน ห้ามไปห้องเก็บกุญแจ · ใช้รถของร้าน (Chromium) · คนขับทำตามใบงาน · ของที่ซื้อเก็บในลิ้นชักงาน · กลับมารายงาน

1. **สถานี 1 · tool call เข้ามา:** Claude ส่ง browser_exec พร้อม code (Python) แทนคำสั่งคลิกทีละอย่าง · *ร้านอาหาร:* ใบงานเขียนเป็นขั้นตอน
2. **สถานี 2 · browser_exec รับงาน:** เช็กว่ามีโค้ด, ชื่อ session ถูกรูปแบบ, harness พร้อม · *ร้านอาหาร:* พนักงานรับใบงานตรวจว่าครบ
3. **สถานี 3 · ยามตรวจ URL:** metadata ห้ามเสมอ · ที่อยู่ภายในห้ามเมื่อ terminal ไม่ใช่ local · blocklist · *ร้านอาหาร:* ยามดูที่อยู่ก่อนปล่อยรถ
4. **สถานี 4 · หา browser:** cdp_url → cloud provider → local · ไม่มีสองอย่างแรก = Chromium ที่ติดมากับ image · *ร้านอาหาร:* เลือกรถ: รถลูกค้า รถเช่า หรือรถของร้าน
5. **สถานี 5 · Chromium ใน container:** เปิดครั้งแรกแล้วใช้ต่อ ปิดเองเมื่อว่าง 120 วินาที หรือ Hermes จบ · *ร้านอาหาร:* รถของร้านติดเครื่องรอไว้
6. **สถานี 6 · harness รันโค้ด:** python -m browser_harness.run ตัวใหม่ทุกรอบ สั่ง Chromium ผ่าน CDP · ตัวแปรไม่ข้ามรอบ · *ร้านอาหาร:* คนขับทำตามใบงานทีละข้อ
7. **สถานี 7 · โฟลเดอร์งาน:** /opt/data/cache/browser-use/workspace/<task> = hermes-data บน D: ไฟล์ค้างข้ามรอบ · *ร้านอาหาร:* ลิ้นชักงานที่เปิดดูจากหน้าร้านได้
8. **สถานี 8 · tool result กลับ:** {success, exit_code, output, workspace} + stderr ถ้าพัง + screenshot_path ถ้ามีภาพ · บล็อก = {error} · *ร้านอาหาร:* กลับมารายงานพร้อมของ

### สถานีทีละสถานี

1. **tool call**
   - โปรแกรมทำอะไร: schema บังคับแค่ `code` มี `session`, `timeout_s` เสริม
   - 🍜 ในร้านอาหาร: ใบงานเป็นขั้นตอน
   - เห็นได้ที่: ขั้นที่ 9 ข้อ 1 · โค้ด: `tools/browser_use_cli.py:1000`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"code": "new_tab(...) ..."}
   ```
2. **browser_exec()**
   - โปรแกรมทำอะไร: ต้องมีโค้ด · ชื่อ session ถูกรูปแบบ · session ที่ไม่มี terminal ไม่เห็น tool นี้
   - 🍜 ในร้านอาหาร: พนักงานรับใบงาน
   - เห็นได้ที่: ขั้นที่ 4 · ขั้นที่ 11 · โค้ด: `tools/browser_use_cli.py:783`
   - ของที่ถืออยู่ในมือ:

   ```text
   task_id + session
   ```
3. **ยามตรวจ URL**
   - โปรแกรมทำอะไร: metadata บล็อกเสมอ · private บล็อกเมื่อ terminal ไม่ใช่ local · blocklist
   - 🍜 ในร้านอาหาร: ยามดูที่อยู่
   - เห็นได้ที่: ขั้นที่ 9 ข้อ 7 · ขั้นที่ 10 · โค้ด: `tools/browser_url_policy.py:117`
   - ของที่ถืออยู่ในมือ:

   ```text
   Blocked: URL targets ...
   ```
4. **หา browser**
   - โปรแกรมทำอะไร: `cdp_url` → `cloud_provider` → local Chromium / Lightpanda
   - 🍜 ในร้านอาหาร: เลือกรถ
   - เห็นได้ที่: ขั้นที่ 5 · โค้ด: `browser/session.py:279`
   - ของที่ถืออยู่ในมือ:

   ```text
   engine = auto
   ```
5. **Chromium**
   - โปรแกรมทำอะไร: ติดมากับ image · headless · ปิดเองเมื่อว่าง 120 วินาที
   - 🍜 ในร้านอาหาร: รถของร้าน
   - เห็นได้ที่: ขั้นที่ 9 ข้อ 3, 5 · ขั้นที่ 14 · โค้ด: `browser/launcher.py:579`
   - ของที่ถืออยู่ในมือ:

   ```text
   cdp_url
   ```
6. **browser-harness**
   - โปรแกรมทำอะไร: รัน Python ตัวใหม่ทุกรอบ สั่ง Chromium ผ่าน CDP · ตัวแปรหาย หน้าเว็บค้าง
   - 🍜 ในร้านอาหาร: คนขับทำตามใบงาน
   - เห็นได้ที่: ขั้นที่ 9 ข้อ 2-4 · โค้ด: `tools/browser_use_cli.py:258`
   - ของที่ถืออยู่ในมือ:

   ```text
   NameError: name 'items' ...
   ```
7. **โฟลเดอร์งาน**
   - โปรแกรมทำอะไร: `BH_AGENT_WORKSPACE` ต่อ task อยู่ใน hermes-data
   - 🍜 ในร้านอาหาร: ลิ้นชักงาน
   - เห็นได้ที่: ขั้นที่ 12-14 · โค้ด: `tools/browser_use_cli.py:271`
   - ของที่ถืออยู่ในมือ:

   ```text
   items.json · shot.png
   ```
8. **tool result**
   - โปรแกรมทำอะไร: `{success, exit_code, output, workspace}` + `stderr` / `screenshot_path` / `session`
   - 🍜 ในร้านอาหาร: กลับมารายงาน
   - เห็นได้ที่: ขั้นที่ 9 ข้อ 2 · โค้ด: `tools/browser_use_cli.py:885`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"success": true, ...}
   ```

## 1. เป้าหมาย: บทนี้จะได้เรียนรู้อะไร

**เรื่องที่จะเข้าใจ**

- browser tool ของ Hermes v0.23.6 คือ `browser_exec` ตัวเดียว: Claude ส่ง**โค้ด Python** ที่เรียก helper (`new_tab`, `js`, `capture_screenshot`) ไม่ใช่คำสั่งคลิกทีละอย่าง
- ทางเดินของ tool call: ตรวจ URL → หา browser (cdp_url / cloud / Chromium ใน container) → browser-harness รันโค้ด → tool result
- อะไรค้างข้ามรอบ (หน้าเว็บ, ไฟล์ในโฟลเดอร์งาน) และอะไรหาย (ตัวแปร Python)
- ยามตรวจ URL กัน SSRF (การหลอกให้เครื่องเราไปเปิดที่อยู่ภายใน) และทำไมมันขึ้นกับ terminal backend
- ทำไม `browser_exec` ต้องมาคู่กับ toolset `terminal`

**สิ่งที่จะลงมือทำเป็น**

- เช็ก toolset และค่า `browser:` ด้วย `hermes tools list` และ `hermes config get`
- ส่ง tool call `browser_exec` เองด้วยสคริปต์ แล้วอ่าน tool result ทุกช่อง
- เปิดไฟล์และภาพที่ browser tool เขียนไว้ใน `hermes-data` จากฝั่ง Windows
- ลองอีกแบบ 2 แบบ: terminal docker และ session แยก แล้วเทียบกับแบบหลัก

**ผลที่คาดว่าจะได้รับ: ทดลองแล้วจะเห็นอะไร และเอาไปใช้จริงยังไง**

| จากการทดลองในบทนี้ จะเห็นว่า | เอาไปใช้จริงยังไง |
|---|---|
| ขั้น 9: tool call `browser_exec` ที่มีแค่ `code` เปิดเว็บใน container อ่านรายการสินค้า และได้ tool result `{success, exit_code, output, workspace}` | เวลาอ่าน log หรือ session ของแชตจริง จะรู้ว่า Claude ทำอะไรกับเว็บจากช่อง `code` และได้อะไรกลับจาก `output` / `stderr` และรู้ว่า `success: false` หมายถึงโค้ดพัง ไม่ใช่เว็บพัง |
| ขั้น 9 ข้อ 3-4: หน้าเว็บยังค้างในรอบถัดไป แต่ตัวแปร `items` หาย (NameError) | ถ้าให้ agent เก็บข้อมูลหลายหน้า ให้มันเขียนผลลงไฟล์ในโฟลเดอร์งานทุกรอบ (แบบ items.json) อย่าพึ่งตัวแปร จะได้ไม่เสียงานเมื่อ timeout |
| ขั้น 12-14: `items.json` และ `shot.png` อยู่ใน `hermes-data\cache\browser-use\workspace\lab46` เปิดดูจาก Windows ได้ | ตรวจงานที่ agent ดึงจากเว็บได้เองจากไฟล์บน D: และสำรอง/ลบได้ตามบท 26 · โฟลเดอร์นี้โตขึ้นเรื่อย ๆ ถ้าใช้ browser บ่อย |
| 🔀 ขั้น 10 เทียบขั้น 9: terminal docker ทำให้ `127.0.0.1` ถูกบล็อก (`Blocked: URL targets a private or internal address`) แต่ browser ยังทำงาน | ถ้าย้าย terminal เข้า sandbox แล้วยังอยากให้ agent เปิดเว็บภายใน (dashboard, เว็บทดสอบ) ต้องตั้ง `browser.allow_private_urls` อย่างตั้งใจ และรู้ว่ากำลังเปิดช่องให้ agent ไปถึงเครือข่ายภายใน |
| 🔀 ขั้น 11 เทียบขั้น 9: `session` ชื่ออื่นได้ browser แยก (`about:blank`) | ตอนออกแบบให้หลาย agent ใช้ browser พร้อมกัน ให้แต่ละงานใช้ session ของตัวเอง ไม่งั้นแท็บชนกัน |
| ขั้น 9 ข้อ 7: `169.254.169.254` ถูกบล็อกเสมอ | รู้ว่าที่อยู่ metadata ของ cloud ไม่มีทางเปิดผ่าน browser tool แม้ตั้งค่าผิด ถ้า deploy Hermes บน cloud กุญแจของเครื่องจะไม่หลุดทางนี้ |

**🔀 การทดลองแบบเทียบ 2 ทางในบทนี้** (ทายก่อนรัน แล้วเทียบกับแบบหลัก): ขั้น 10 เทียบขั้น 9: รัน browser.py อีกครั้งแบบ terminal docker · ขั้น 11 เทียบขั้น 9: รัน browser.py อีกครั้งแบบแยก session

## 1.1 ความรู้ที่ต้องมีก่อน

บท 13 (bind mount) · บท 34 (ค่าตั้งต้น vs config.yaml) · บท 40-41 (registry, toolset) · บท 42 (tool call/result) · บท 43 (<code>handle_function_call()</code>, ส่งสคริปต์ด้วย stdin) · บท 44 (backend docker) · บท 45 (ด่าน approval)


## 2. เข้าใจก่อนลงมือ
### 2.1 ทำไม agent ต้องมีเบราว์เซอร์
tool `web` (ค้นเว็บ/ดึงข้อความ) อ่านได้แค่ HTML ที่ server ส่งมา แต่เว็บจริงจำนวนมากสร้างเนื้อหาด้วย JavaScript ต้อง login กดปุ่ม หรือกรอกฟอร์ม · browser tool จึงเปิด**เบราว์เซอร์จริง** (Chromium) ให้ agent บังคับ · ใน v0.23.6 tool แบบเก่า (`browser_navigate`, `browser_click` ฯลฯ) ถูกเอาออกแล้ว เหลือ `browser_exec` ตัวเดียว (คอมเมนต์ใน `tools/browser_tool.py:1-5`)

### 2.2 Claude ส่ง "โค้ด" ไม่ใช่ "คลิก"

- schema ของ `browser_exec` มี parameter เดียวที่บังคับคือ `code` (Python) และมี `session`, `timeout_s` (`BROWSER_EXEC_SCHEMA` `tools/browser_use_cli.py:1000`)
- description ของ tool สอน Claude ว่า helper มีอะไร (`new_tab`, `goto_url`, `wait_for_load`, `page_info`, `js`, `fill_input`, `click_at_xy`, `capture_screenshot`, `cdp`) และให้ `print()` สิ่งที่ต้องการกลับมา (`_HELPERS_DIGEST` `:958`)
- ข้อดี: ทำหลายอย่างใน tool call เดียว (เปิด รอ อ่าน เก็บ) ลดจำนวนรอบของ agent loop (บท 42)


### 2.3 อะไรค้างข้ามรอบ อะไรหาย

| ของ | ข้ามรอบไหม | เพราะอะไร | โค้ด |
|---|---|---|---|
| แท็บ/หน้าเว็บใน browser | ค้าง | Chromium กับ daemon ของ harness อยู่ต่อ ปิดเองเมื่อว่าง 120 วินาที หรือเมื่อ Hermes จบ | `get_session_info()` `browser/session.py:342`, `config_defaults.py:417` |
| ไฟล์ในโฟลเดอร์งาน | ค้าง (อยู่ใน hermes-data) | `/opt/data/cache/browser-use/workspace/<task>` | `_workspace_dir()` `:271` |
| ตัวแปร Python | หาย | ทุกรอบรัน `python -m browser_harness.run` ตัวใหม่ | `_HEADER_BASE` `:909` ("Python variables do NOT") |

### 2.4 browser อยู่ที่ไหน (เลือกตามลำดับ)
<ol>
- `browser.cdp_url` หรือ `/browser connect` = ต่อเข้า Chrome ที่เปิดอยู่แล้ว
- `browser.cloud_provider` = เบราว์เซอร์บน cloud (Browser Use, Browserbase ฯลฯ มีค่าใช้จ่าย)
- ไม่มีทั้งสอง = **local**: Chromium ที่ติดมากับ image (`Dockerfile:216-225` เขียน path ไว้ที่ `/etc/hermes/chromium-executable-path`) หรือ Lightpanda ถ้าตั้ง `browser.engine: lightpanda`
</ol>
โค้ด: `_create_session_for_key()` `browser/session.py:279` · บทนี้ใช้แบบที่ 3 (ฟรี ไม่ออกเครื่อง) · **Hermes ใน Docker** = Chromium ใน container เดียวกับ Hermes (ไม่ใช่เบราว์เซอร์บน Windows ของคุณ)

### 2.5 ยามตรวจ URL (กัน SSRF)
SSRF (server-side request forgery: หลอกให้เครื่องเราไปเปิดที่อยู่ภายในแทนผู้โจมตี) เป็นความเสี่ยงหลักของ agent ที่เปิดเว็บได้ · `_url_policy_error()` `tools/browser_url_policy.py:117` ตรวจตามลำดับ:
<ol>
- **ที่อยู่ metadata ของ cloud** (`169.254.169.254` ฯลฯ) บล็อกเสมอ (`:124`)
- **ที่อยู่ภายใน** (127.0.0.1, 192.168.x.x, localhost) บล็อก**เว้นแต่** browser กับ terminal อยู่เครื่องเดียวกัน (`is_local_backend()`) หรือตั้ง `browser.allow_private_urls` (`:126`)
- `security.website_blocklist` ที่คุณตั้งเอง (`tools/website_policy.py:163`)
</ol>
ตรรกะของข้อ 2: ถ้า terminal เป็น local อยู่แล้ว agent ก็ `curl 127.0.0.1` ได้อยู่แล้ว ห้าม browser ก็ไม่ช่วยอะไร · แต่ถ้า terminal อยู่ใน sandbox (บท 44) browser ที่ไปถึงเครื่องภายในได้คือช่องโหว่ใหม่ จึงห้าม (ขั้นที่ 10)

### 2.6 ทำไม browser ต้องมาคู่กับ terminal

- `browser_exec` รัน Python เต็มรูปแบบบนเครื่องที่ Hermes รัน · session ที่ไม่มี toolset `terminal` จะไม่เห็น `browser_exec` เลย (`_rewrite_browser_exec()` `tools/schemas.py:209`) ไม่งั้นปิด terminal ไปก็ได้ terminal คืนทางนี้
- โค้ดของ `browser_exec` **ไม่ผ่านด่าน approval ของบท 45** (ด่านนั้นอยู่ใน `terminal_tool()`) ยังไม่ยืนยันว่ามีด่านอื่นตรวจโค้ด Python นี้ นอกจาก URL policy และ `hosted_tool_refusal()` (`:790`)


### 2.7 docs กับโค้ด

- docs หลายหน้ายังพูดถึง `browser_navigate`/`browser_snapshot` แบบเก่า (ยังไม่ยืนยันทุกหน้า) แต่โค้ดที่ปักหมุดมีแค่ `browser_exec` + `browser_cdp`, `browser_dialog`, `browser_vault` (`tools/toolsets.py:128`) · ยึดโค้ด
- `hermes tools list` แสดงชื่อ toolset `browser` แต่ `browser_exec` ลงทะเบียนใน toolset `browser-use` (`:1048`) แล้วถูกรวมเข้า `browser` ผ่าน `_HERMES_CORE_TOOLS` (ข้อ 1 ของขั้นที่ 9)



## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/46-browser-tool.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b27`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **agent loop (บท 42) → browser_exec()** (tool call: browser_exec): `_handle_browser_exec()` `tools/browser_use_cli.py:1031` → `browser_exec()` `:783`
   - ▶ ข้อมูลเข้า:
      ```text
      tool call
      ```
   - ◀ ข้อมูลออก:
      ```text
      browser_exec()
      ```
2. **browser_exec() → URL policy (browser_url_policy.py)** (① ตรวจทุก URL ในโค้ดก่อนรัน): Hermes ไม่รอให้เบราว์เซอร์ไปถึงก่อน แต่อ่านทุก http(s):// ในโค้ดที่ Claude ส่งมา ถ้าเจอที่อยู่ต้องห้ามก็ตอบ error เลย · *เปรียบเทียบ:* ยามดูที่อยู่บนใบงานก่อนปล่อยรถ
   - ▶ ข้อมูลเข้า:
      ```text
      code
      ```
   - ◀ ข้อมูลออก:
      ```text
      ผ่าน/บล็อก
      ```
3. **URL policy (browser_url_policy.py) → browser.session (หา/สร้าง browser)** (② หา browser): browser มีได้หลายที่: ต่อเข้า Chrome ที่เปิดอยู่ (cdp_url), เบราว์เซอร์บน cloud ที่เสียเงิน หรือ Chromium ใน container (ค่าตั้งต้น ฟรี) · *เปรียบเทียบ:* เลือกรถ: รถลูกค้า รถเช่า หรือรถของร้าน
   - ▶ ข้อมูลเข้า:
      ```text
      task_id + config
      ```
   - ◀ ข้อมูลออก:
      ```text
      session
      ```
4. **browser.session (หา/สร้าง browser) → Chromium (headless, CDP)** (③ เปิด/ใช้ Chromium เดิม): `launch_chromium()` `browser/launcher.py:579` · ปิดเองเมื่อว่าง `browser.inactivity_timeout` 120 วินาที
   - ▶ ข้อมูลเข้า:
      ```text
      session
      ```
   - ◀ ข้อมูลออก:
      ```text
      cdp_url
      ```
5. **browser_exec() → browser-harness (python -m browser_harness.run)** (④ รันโค้ดผ่าน harness): `python -m browser_harness.run` (`_find_cli()` `:258`) Python ตัวใหม่ทุกรอบ · env `BH_AGENT_WORKSPACE`
   - ▶ ข้อมูลเข้า:
      ```text
      code + env
      ```
   - ◀ ข้อมูลออก:
      ```text
      process
      ```
6. **browser-harness (python -m browser_harness.run) → Chromium (headless, CDP)** (⑤ สั่ง browser ผ่าน CDP): helper `new_tab`, `js`, `page_info`, `capture_screenshot` (`_HELPERS_DIGEST` `:958`)
   - ▶ ข้อมูลเข้า:
      ```text
      helper
      ```
   - ◀ ข้อมูลออก:
      ```text
      CDP
      ```
7. **browser-harness (python -m browser_harness.run) → hermes-data\cache\browser-use\workspace\lab46** (⑥ เก็บของข้ามรอบ): โฟลเดอร์งานต่อ task `_workspace_dir()` `:271` = `/opt/data/cache/browser-use/workspace/<task>`
   - ▶ ข้อมูลเข้า:
      ```text
      ข้อมูล
      ```
   - ◀ ข้อมูลออก:
      ```text
      ไฟล์
      ```
8. **hermes-data\cache\browser-use\workspace\lab46 → agent loop (บท 42)** (⑦ tool result กลับ): `{success, exit_code, output, workspace, [stderr], [screenshot_path]}` (`:885`) · ภาพแนบกลับเมื่อ model ดูภาพได้ (`_native_screenshot_result()` `:297`)
   - ▶ ข้อมูลเข้า:
      ```text
      stdout
      ```
   - ◀ ข้อมูลออก:
      ```text
      tool result
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| tool call `browser_exec` | `{code: str, session?: str, timeout_s?: int}` | โค้ด Python ที่เรียก helper · `session` = browser แยก · timeout 5-1800 (ค่าตั้งต้น 300) | Claude | `browser_exec()` `tools/browser_use_cli.py:783` | - | - |
| tool result (สำเร็จ) | string JSON `{success, exit_code, output, workspace}` | `output` = สิ่งที่ `print()` · ผ่าน `redact_sensitive_text()` ก่อน | `:885-889` | agent loop (บท 42) | - | - |
| tool result (โค้ดพัง) | + `stderr` (ตัดที่ 4000 ตัว) | `success: false`, `exit_code: 1` + traceback | `:894-899` | Claude แก้โค้ดแล้วลองใหม่ | - | - |
| tool result (ภาพ) | + `screenshot_path` | path ภาพที่พิมพ์ระหว่างรอบนี้ · model ที่ดูภาพได้จะได้ภาพแนบไปด้วย | `_find_screenshot()` `:285` | `_native_screenshot_result()` `:297` | - | - |
| tool result (บล็อก) | `{error: "Blocked: ..."}` | URL ต้องห้าม ไม่เปิด browser เลย | `evaluate_url_safety()` `tools/browser_url_policy.py:135` | Claude | - | - |
| โฟลเดอร์งาน | โฟลเดอร์ต่อ task | ไฟล์ที่โค้ดเขียน อยู่ข้ามรอบ · env `BH_AGENT_WORKSPACE` | `_workspace_dir()` `:271` | โค้ดของ Claude | `/opt/data/cache/browser-use/workspace/lab46/` | `hermes-data\cache\browser-use\workspace\lab46\` |
| `browser.engine` | string: auto / lightpanda | เบราว์เซอร์ local | คุณ | `get_browser_engine()` `browser/session_cloud.py:126` | `/opt/data/config.yaml` | `hermes-data\config.yaml` (ไม่มี = ค่าตั้งต้น) |
| `browser.allow_private_urls` / `inactivity_timeout` / `cdp_url` / `cloud_provider` | bool / int / string / string | เปิดที่อยู่ภายใน · ปิด browser ที่ว่าง (120 วินาที) · ต่อ Chrome ที่มีอยู่ · browser บน cloud | คุณ / `hermes tools` | `browser/session_cloud.py` | เหมือนข้างบน | เหมือนข้างบน |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `tools/browser_use_cli.py:157`, `:258`, `:271`, `:285`, `:525`, `:783-907`, `:909-970`, `:1000`, `:1031`, `:1046`
- `tools/browser_url_policy.py:117-145` · `utils/url_safety.py:76-87` · `tools/website_policy.py:163`
- `browser/session.py:196`, `:231`, `:279`, `:342` · `browser/session_cloud.py:126`, `:256` · `browser/launcher.py:579`
- `tools/toolsets.py:128` · `tools/schemas.py:209` · `tools/browser_tool.py:1-5` · `hermes_cli/config_defaults.py:411-451` · `Dockerfile:216-225`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · กล่อง 1-14 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `lab46\browser.py` · **ไม่เรียก Claude** · ไม่แก้ config.yaml · ต้องทำบท 42 (tool call) บท 43 (`handle_function_call()`) และบท 44 (backend docker) ก่อน

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** กล่อง 2-11 ทำกับ Hermes ตัวจริงที่โฟลเดอร์นี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```

   **คำสั่งนี้ทำอะไร:** ย้ายหน้าต่าง CMD ไปอยู่ในโฟลเดอร์ hermes-docker ที่มี compose.yaml ของ Hermes
4. **อธิบาย:** `cd /d` (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (บท 20)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 2: ให้ CMD แสดง UTF-8

1. **ทำไปเพื่ออะไร:** ให้ภาษาไทยและอีโมจิในผลของสคริปต์แสดงถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```

   **คำสั่งนี้ทำอะไร:** สลับ CMD ให้อ่านตัวอักษรแบบ UTF-8 ภาษาไทยจะได้ไม่เพี้ยน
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

   **คำสั่งนี้ทำอะไร:** เปิด Hermes ใน Docker ไว้เบื้องหลัง (ถ้าเปิดอยู่แล้วก็ไม่ทำอะไรเพิ่ม)
4. **อธิบาย:** บท 11 · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** `Running` หรือ `Started`
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรงกับ compose.yaml อยู่แล้ว): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: ดูว่า toolset browser เปิดอยู่ 📋

1. **ทำไปเพื่ออะไร:** รู้ว่า Claude จะเห็น browser tool ในแชตไหม และทำไมต้องมี terminal คู่กัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes tools list | findstr /i "browser terminal"
   ```

   **คำสั่งนี้ทำอะไร:** ถาม Hermes ว่าชุด tool browser และ terminal เปิดอยู่ไหม แล้วกรองให้เหลือแค่ 2 บรรทัดนั้น (อ่านอย่างเดียว)
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `hermes tools list` = รายการ toolset (ชุด tool บท 41) ของ CLI ว่าเปิดหรือปิด · `|` = ส่งผลไปให้โปรแกรมถัดไป · `findstr /i "browser terminal"` = เก็บเฉพาะบรรทัดที่มีคำว่า browser หรือ terminal (`/i` = ไม่สนตัวพิมพ์เล็กใหญ่) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · บรรทัด ⚠ ออกทาง stderr จึงไม่ถูก findstr กรองออก (เห็นมาตั้งแต่บท 18 ไม่เกี่ยวกับบทนี้) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** browser กับ terminal เปิดอยู่ทั้งคู่ Claude จึงใช้ browser_exec ได้

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัด ⚠ = คำเตือนของ image (ไม่เกี่ยวกับบทนี้)
   - `✓ enabled  browser` = Claude จะเห็น browser tool ในแชตของ CLI
   - `✓ enabled  terminal` = จำเป็นด้วย ไม่งั้น `browser_exec` ถูกซ่อน

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
     ✓ enabled  browser  🌐 Browser Automation
     ✓ enabled  terminal  💻 Terminal & Processes
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `✓ enabled  browser` | toolset browser เปิด | ✅ ต้องเหมือน | `tools/toolsets.py:128` |
   | 2 | `✓ enabled  terminal` | toolset terminal เปิด | ✅ ต้องเหมือน | ต้องมีคู่กัน (`tools/schemas.py:209`) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ได้ `✗ disabled  browser` = เคยปิดไว้ เปิดคืนด้วย `docker compose exec hermes hermes tools enable browser` (undo: `disable browser`) · ไม่มีผลเลย = พิมพ์เครื่องหมายคำพูดไม่ครบ ลอง copy ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → config.yaml browser:
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → config.yaml browser:** (อ่าน toolset ที่เปิด): `tools/toolsets.py:128` toolset `browser` = `browser_exec`, `browser_cdp`, `browser_dialog`, `browser_vault`
   - ⑥ **config.yaml browser: → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 5: ดูว่าใช้เบราว์เซอร์ตัวไหน 📋

1. **ทำไปเพื่ออะไร:** รู้ว่า browser tool จะเปิดเบราว์เซอร์ที่ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get browser.engine
   ```

   **คำสั่งนี้ทำอะไร:** ถาม Hermes ว่าจะใช้เบราว์เซอร์ตัวไหน (อ่านอย่างเดียว)
4. **อธิบาย:** แบบเดียวกับบท 45 ขั้นที่ 4 · `browser.engine` = เบราว์เซอร์ในเครื่อง: `auto` = Chromium ที่ติดมากับ image, `lightpanda` = เบราว์เซอร์เบาที่ไม่มีภาพ · config.yaml ที่ seed ไม่ได้ตั้งไว้ ค่าจึงมาจากโค้ด (`hermes_cli/config_defaults.py:427`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ใช้ Chromium ที่ติดมากับ image

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `auto` = Chromium ที่ติดมากับ image (ถ่ายภาพได้)

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   auto
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `auto` | Chromium (ไม่ใช่ Lightpanda) | ✅ ต้องเหมือน | `config_defaults.py:427` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ได้ `lightpanda` = เคยตั้งไว้ ขั้นที่ 9 ข้อ 5 จะถ่ายภาพไม่ได้ แปะผลมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → config.yaml browser:
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → config.yaml browser:** (อ่านค่า (ไม่มีในไฟล์ → ค่าตั้งต้น)): `hermes_cli/config_defaults.py:427` `"engine": "auto"`
   - ⑥ **config.yaml browser: → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 6: ดูว่าเปิดที่อยู่ภายในได้ไหม 📋

1. **ทำไปเพื่ออะไร:** รู้จักค่าที่คุมว่า browser เปิด 127.0.0.1 / 192.168.x.x ได้ไหม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get browser.allow_private_urls
   ```

   **คำสั่งนี้ทำอะไร:** ถาม Hermes ว่ายอมให้เบราว์เซอร์เปิดที่อยู่ภายในไหม (อ่านอย่างเดียว)
4. **อธิบาย:** `browser.allow_private_urls` = ยอมให้เปิดที่อยู่ภายใน (private) แม้ browser จะไปถึงที่ที่ terminal ไปไม่ถึง · `false` ค่าตั้งต้น (`config_defaults.py:423`) · ตอน terminal เป็น local ค่านี้ไม่ถูกใช้ เพราะ Hermes ถือว่า browser กับ terminal อยู่เครื่องเดียวกัน (`is_local_backend()` `browser/session_cloud.py:256`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ค่าตั้งต้นไม่ยอมที่อยู่ภายใน (แต่ terminal local ข้ามข้อนี้)

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `false` = ปกติห้ามที่อยู่ภายใน แต่ตอน terminal เป็น local ไม่ถูกใช้ (ขั้นที่ 9 จึงเปิด 127.0.0.1 ได้)

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   false
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `false` | ไม่เปิดที่อยู่ภายในเมื่อ terminal ไม่ใช่ local | ✅ ต้องเหมือน | `config_defaults.py:423` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ได้ `true` = เคยตั้งไว้ ขั้นที่ 10 จะได้ผลต่าง แปะผลมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → config.yaml browser:
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → config.yaml browser:** (อ่านค่า): `config_defaults.py:423` `"allow_private_urls": False`
   - ⑥ **config.yaml browser: → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 7: สร้างโฟลเดอร์ lab46

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab46
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ว่างชื่อ lab46 ไว้เก็บสคริปต์ของบทนี้
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab46`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab46 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab46`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 8: เขียน browser.py (ส่ง tool call browser_exec เอง)

1. **ทำไปเพื่ออะไร:** เรียก browser tool ตัวจริงด้วยมือ แทน Claude จะได้เห็นทุกช่องของ tool call และ tool result โดยไม่เสียค่า model
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab46\browser.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์ browser.py แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab46\browser.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. เปิดเว็บร้านค้าจำลอง 1 หน้า **ใน container** ที่ `127.0.0.1:8046` ไม่ออกอินเทอร์เน็ต
   2. ข้อ 1: ดู `browser_exec` ในสมุด tool (toolset, parameter ที่ต้องส่ง)
   3. ข้อ 2-5: ส่ง tool call `browser_exec` 4 รอบ: เปิดเว็บ+อ่านรายการ+เขียนไฟล์ / ถามว่าอยู่หน้าไหน / ใช้ตัวแปรรอบก่อน / ถ่ายภาพ
   4. ข้อ 6: ดูไฟล์ในโฟลเดอร์งาน (อยู่ใน hermes-data) · ข้อ 7: ลองเปิดที่อยู่ต้องห้าม
   5. ใส่คำท้ายคำสั่ง `docker` หรือ `session` เพื่อลองอีกแบบ (ขั้นที่ 10-11) · ไม่เรียก Claude

   ```python
   # browser.py: ส่อง browser tool (browser_exec) โดยไม่ผ่าน Claude (บท 46)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab46\browser.py
   # ลองอีกแบบ: ... python3 - docker < lab46\browser.py   หรือ   ... python3 - session < lab46\browser.py
   import json
   import os
   import subprocess
   import sys
   import time

   sys.stdout.reconfigure(line_buffering=True)
   MODE = sys.argv[1] if len(sys.argv) > 1 else "local"
   sys.path.insert(0, "/opt/hermes")
   from hermes_cli.env_loader import load_hermes_dotenv

   load_hermes_dotenv()
   if MODE == "docker":
       os.environ["TERMINAL_ENV"] = "docker"      # ทำเหมือน terminal.backend: docker (บท 44) แค่ในโปรแกรมนี้
   from tools.calls import handle_function_call
   from tools.registry import registry

   SITE = "/tmp/lab46-site"
   os.makedirs(SITE, exist_ok=True)
   with open(f"{SITE}/index.html", "w", encoding="utf-8") as f:
       f.write("<title>Lab46 Shop</title><h1>Price list</h1>"
               "<ul><li>tea 40</li><li>coffee 55</li><li>cocoa 60</li></ul>")
   web = subprocess.Popen([sys.executable, "-m", "http.server", "8046", "--bind", "127.0.0.1", "-d", SITE],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
   time.sleep(1)
   URL = "http://127.0.0.1:8046/"
   WS = "/opt/data/cache/browser-use/workspace/lab46"
   for old in ("items.json", "shot.png"):                # เริ่มจากโฟลเดอร์งานว่าง ผลจะได้ไม่ปนรอบก่อน
       if os.path.exists(f"{WS}/{old}"):
           os.remove(f"{WS}/{old}")


   def call(n, code, **extra):
       raw = handle_function_call("browser_exec", {"code": code, **extra}, task_id="lab46")
       if isinstance(raw, dict):                         # มีภาพแนบ + model ของคุณมองเห็นภาพได้
           print(f"{n} multimodal: content = {[c['type'] for c in raw['content']]}")
           raw = raw["text_summary"]                     # ส่วนที่เป็นข้อความ (JSON string แบบเดิม)
       r = json.loads(raw)
       if n == "2":
           print("2 tool result (JSON ที่ Claude จะได้):", raw[:150])
       print(f"{n} keys = {sorted(r)}")
       for k in ("success", "exit_code", "error", "output", "stderr", "screenshot_path"):
           if k in r:
               v = str(r[k]).strip().splitlines()
               print(f"    {k} = {v[-1][:110] if v else ''}")
       return r


   print("mode =", MODE)
   e = registry.get_entry("browser_exec")
   print("1 tool:", e.name, "· toolset:", e.toolset, "· พร้อมใช้:", e.check_fn())
   print("    required:", e.schema["parameters"]["required"], "· params:", list(e.schema["parameters"]["properties"]))
   call("2", f"# open the lab shop\nnew_tab('{URL}')\nwait_for_load()\n"
             "items = js(\"[...document.querySelectorAll('li')].map(x => x.textContent)\")\n"
             "print(page_info()['title'], items)\n"
             "import json, os\njson.dump(items, open(os.environ['BH_AGENT_WORKSPACE'] + '/items.json', 'w'))")
   extra = {"session": "lab46b"} if MODE == "session" else {}
   call("3", "# where am I now\nprint(page_info()['url'])", **extra)
   call("4", "# python variables do not survive\nprint(items)")
   r = call("5", "# take a picture\nimport os, shutil\np = capture_screenshot()\nprint(shutil.copy(p, os.environ['BH_AGENT_WORKSPACE'] + '/shot.png'))")
   ws = r.get("workspace", "")
   print("6 workspace:", ws, "→", sorted(os.listdir(ws)) if ws else "-")
   call("7", "# cloud metadata\nnew_tab('http://169.254.169.254/latest/meta-data/')")
   web.terminate()
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# browser.py ...` | คอมเมนต์: วิธีรัน และวิธีลองอีกแบบ 2 แบบ | - |
   | 10-11 | `sys.stdout.reconfigure ... MODE = sys.argv[1] ...` | พิมพ์ทันทีทีละบรรทัด · รับคำท้ายคำสั่ง (`docker` / `session`) ถ้าไม่ใส่ = `local` | - |
   | 12-15 | `sys.path.insert ... load_hermes_dotenv()` | ให้ python หาโค้ด Hermes เจอ แล้วโหลด .env + config เหมือนตอน Hermes เริ่ม (บท 43) | `hermes_cli/env_loader.py` |
   | 16-17 | `if MODE == "docker": os.environ["TERMINAL_ENV"] = "docker"` | 🔀 แบบ docker: บอกโปรแกรมนี้ว่า terminal เป็น docker (แค่ในโปรแกรมนี้ ไม่แก้ config.yaml) | `is_local_backend()` `browser/session_cloud.py:256` อ่านค่านี้ |
   | 18-19 | `from tools.calls import handle_function_call ...` | ทางเรียก tool เดียวกับที่ agent loop ใช้ (บท 43) และสมุดรายชื่อ tool (บท 40) | `tools/calls.py:295` |
   | 21-29 | `SITE = ... http.server 8046 --bind 127.0.0.1` | สร้างเว็บร้านค้าจำลอง 1 หน้า แล้วเปิด web server เล็ก ๆ ใน container ที่ `127.0.0.1:8046` (ไม่ออกอินเทอร์เน็ต) | - |
   | 30-33 | `WS = ... os.remove` | ลบผลรอบก่อนในโฟลเดอร์งาน ให้ข้อ 6 แสดงเฉพาะไฟล์ของรอบนี้ | `_workspace_dir()` `tools/browser_use_cli.py:271` |
   | 36-37 | `def call(n, code, **extra): handle_function_call("browser_exec", ...)` | ส่ง tool call ชื่อ `browser_exec` แบบเดียวกับที่ Claude ส่ง | `browser_exec()` `tools/browser_use_cli.py:783` |
   | 38-40 | `if isinstance(raw, dict): ... raw = raw["text_summary"]` | ถ้ารอบไหนมีภาพ และ model ใน config ของคุณมองเห็นภาพได้ Hermes จะคืน dict ที่แนบภาพ (`content` = ข้อความ + ภาพ) แทน JSON string · สคริปต์พิมพ์ชนิดของชิ้นที่แนบ แล้วใช้ `text_summary` (JSON string แบบเดิม) ต่อ | `_native_screenshot_result()` `tools/browser_use_cli.py:297` · ตัดสินโดย `_should_use_native_vision_fast_path()` `tools/vision_tools.py:584` |
   | 41-49 | `r = json.loads(raw) ... print(f"{n} keys = ...")` | แปลง JSON เป็น dict แล้วพิมพ์ key ของ tool result ทีละช่อง | ผลลัพธ์ dict `:885-889` |
   | 53-55 | `registry.get_entry("browser_exec")` | ข้อ 1: ดู tool ในสมุด: toolset, เช็กว่าพร้อมใช้ และ parameter ที่ Claude ต้องส่ง | `registry.register(...)` `:1046` |
   | 56-59 | `call("2", ... new_tab / js / page_info / json.dump)` | ข้อ 2: เปิดเว็บ อ่านรายการสินค้าด้วย JavaScript แล้วเขียน `items.json` ลงโฟลเดอร์งาน | helper `new_tab()`, `js()` อธิบายใน `_HELPERS_DIGEST` `:958` |
   | 60-61 | `call("3", ... page_info()['url'])` | ข้อ 3: รอบใหม่ไม่ใส่ URL ถามว่าตอนนี้อยู่หน้าไหน (🔀 แบบ session ใช้ session ชื่ออื่น) | browser ค้างอยู่ข้ามรอบ |
   | 62 | `call("4", ... print(items))` | ข้อ 4: ใช้ตัวแปร `items` จากข้อ 2 | ตัวแปร Python ไม่ข้ามรอบ (`_HEADER_BASE` `:909`) |
   | 63 | `call("5", ... capture_screenshot() ... shutil.copy)` | ข้อ 5: ถ่ายภาพหน้าจอ แล้ว copy ไปไว้ในโฟลเดอร์งานชื่อ `shot.png` | `_find_screenshot()` `:285` ใส่ `screenshot_path` |
   | 64-65 | `os.listdir(ws)` | ข้อ 6: ดูว่าในโฟลเดอร์งานมีไฟล์อะไร | โฟลเดอร์เดียวกับ `hermes-data\cache\browser-use\workspace\lab46` |
   | 66 | `call("7", ... 169.254.169.254 ...)` | ข้อ 7: ลองเปิดที่อยู่ metadata ของ cloud (ที่อยู่ลับของเครื่องบน cloud) | `_url_policy_error()` `tools/browser_url_policy.py:124` |
   | 67 | `web.terminate()` | ปิด web server จำลอง | - |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab46\browser.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab46\browser.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab46\browser.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab46\browser.py** (คุณวางโค้ดแล้ว Save): VS Code → lab46\browser.py

#### ขั้นที่ 9: รัน browser.py (ไม่เรียก Claude) 📋

1. **ทำไปเพื่ออะไร:** เห็น tool call และ tool result ของ browser tool จริง และเห็นว่าอะไรค้างข้ามรอบ อะไรหาย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab46\browser.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน browser.py ใน container ให้ส่ง tool call browser_exec 6 รอบ เปิดเว็บจำลอง อ่าน ถ่ายภาพ และลองที่อยู่ต้องห้าม
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container (บท 30, 43) · `-u hermes` = รันเป็น user hermes · รอบแรกช้ากว่า (เปิด Chromium) · เปลี่ยนอะไร: มีไฟล์ใหม่ 2 ไฟล์ใน `hermes-data\cache\browser-use\workspace\lab46` (ขั้นที่ 12) · Chromium ถูกปิดเองเมื่อสคริปต์จบ
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่เรียก Claude · บรรทัด `Blocked request ...` เป็น log เตือนของ Hermes (stderr) อาจขึ้นตำแหน่งต่างได้ · 🐴 หน้าชื่อหน้าเว็บ = เครื่องหมายแท็บที่ harness คุมอยู่ (ใส่โดย package browser_harness ใน image ไม่ใช่โค้ดใน upstream) · ตัวอย่างนี้รันโดยตั้ง model ให้มองเห็นภาพ จึงมีบรรทัด `5 multimodal` · บน Windows ข้อ 2 อาจมี `stderr = [browser-harness] agents: run browser-harness --update -y ...` เพิ่ม = ข้อความแนะนำอัปเดตจาก package browser_harness ไม่ต้องทำตาม (image ปักหมุด v0.23.6) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** browser tool เปิดเว็บใน container ได้จริง หน้าเว็บกับไฟล์ค้างข้ามรอบ ตัวแปรหาย และ metadata ถูกบล็อก

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ข้อ `1` = tool ชื่อ `browser_exec` อยู่ toolset `browser-use` พร้อมใช้ และต้องส่ง `code`
   - ข้อ `2` = tool result จริง: เปิดเว็บได้ อ่านรายการสินค้า 3 อย่าง
   - ข้อ `3` = รอบใหม่ไม่ใส่ URL แต่ยังอยู่หน้าเดิม (browser ค้าง) · ข้อ `4` = ตัวแปร `items` หาย ได้ NameError
   - ข้อ `5`-`6` = ภาพถูกเก็บและบอกใน `screenshot_path` · โฟลเดอร์งานมี 2 ไฟล์ · ถ้า model ของคุณมองเห็นภาพได้ จะมีบรรทัด `5 multimodal: content = ['text', 'image_url']` เพิ่ม (ภาพถูกแนบไปกับ tool result)
   - ข้อ `7` = ที่อยู่ metadata ถูกบล็อกก่อนเปิด tool result มีแค่ `error`

   ```text
   mode = local
   1 tool: browser_exec · toolset: browser-use · พร้อมใช้: True
       required: ['code'] · params: ['code', 'session', 'timeout_s']
   2 tool result (JSON ที่ Claude จะได้): {"success": true, "exit_code": 0, "output": "🐴 Lab46 Shop ['tea 40', 'coffee 55', 'cocoa 60']\n", "workspace": "/opt/data/cache/browser-use/workspace/
   2 keys = ['exit_code', 'output', 'success', 'workspace']
       success = True
       exit_code = 0
       output = 🐴 Lab46 Shop ['tea 40', 'coffee 55', 'cocoa 60']
   3 keys = ['exit_code', 'output', 'success', 'workspace']
       success = True
       exit_code = 0
       output = http://127.0.0.1:8046/
   4 keys = ['exit_code', 'output', 'stderr', 'success', 'workspace']
       success = False
       exit_code = 1
       output = 
       stderr = NameError: name 'items' is not defined. Did you mean: 'iter'?
   5 multimodal: content = ['text', 'image_url']
   5 keys = ['exit_code', 'output', 'screenshot_path', 'success', 'workspace']
       success = True
       exit_code = 0
       output = /opt/data/cache/browser-use/workspace/lab46/shot.png
       screenshot_path = /opt/data/cache/browser-use/workspace/lab46/shot.png
   6 workspace: /opt/data/cache/browser-use/workspace/lab46 → ['items.json', 'shot.png']
   7 keys = ['error']
       error = Blocked: URL targets a cloud metadata endpoint
   Blocked request to cloud metadata address (always-blocked floor): 169.254.169.254
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `toolset: browser-use · พร้อมใช้: True` | ลงทะเบียนใน toolset browser-use และ harness พร้อม | ✅ ต้องเหมือน | `registry.register(...)` `:1046` · `browser_exec_available()` `:266` |
   | 2 | `required: ['code']` | ต้องส่ง code | ✅ ต้องเหมือน | `BROWSER_EXEC_SCHEMA` `:1000` |
   | 3 | `{"success": true, "exit_code": 0, "output":` | หน้าตา tool result ที่ Claude ได้ (JSON string) | ✅ ต้องเหมือน | `:885-889` |
   | 4 | `🐴 Lab46 Shop ['tea 40', 'coffee 55', 'cocoa 60']` | ชื่อหน้า + รายการที่ `js()` อ่านได้ | ✅ ต้องเหมือน | 🐴 = เครื่องหมายแท็บของ harness |
   | 5 | `output = http://127.0.0.1:8046/` | รอบใหม่ยังอยู่หน้าเดิม | ✅ ต้องเหมือน | browser ค้าง (`get_session_info()` `browser/session.py:342`) |
   | 6 | `stderr = NameError: name 'items' is not defined` | ตัวแปรรอบก่อนหาย | ✅ ต้องเหมือน | Python ตัวใหม่ทุกรอบ |
   | 7 | `screenshot_path = /opt/data/cache/browser-use/workspace/lab46/shot.png` | Hermes เจอ path ภาพใน output | ✅ ต้องเหมือน | `_find_screenshot()` `:285` |
   | 8 | `5 multimodal: content = ['text', 'image_url']` | (อาจมี) ภาพถูกแนบไปกับ tool result ให้ model ที่มองเห็นภาพดูเองได้เลย | ≈ ใกล้เคียง | ขึ้นเมื่อ model ใน config ของคุณรองรับภาพ: `decide_image_input_mode()` `agent/image_routing.py:404` เช็กกับ catalog ของ model ทางอินเทอร์เน็ต (`_lookup_supports_vision()` `:359`) · cloud ออกเน็ตไป catalog ไม่ได้จึงไม่ขึ้น (ทดสอบแล้วโดยตั้ง `agent.image_input_mode: native` ชั่วคราว ได้บรรทัดนี้จริง) |
   | 9 | `→ ['items.json', 'shot.png']` | ไฟล์ในโฟลเดอร์งาน | ✅ ต้องเหมือน | ขั้นที่ 12 ดูจาก D: |
   | 10 | `Blocked request to cloud metadata address` | log เตือนของ Hermes (stderr) | ≈ ใกล้เคียง | ตำแหน่งบรรทัดต่างได้ |
   | 11 | `error = Blocked: URL targets a cloud metadata endpoint` | tool result เมื่อโดนบล็อก | ✅ ต้องเหมือน | `tools/browser_url_policy.py:124-125` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `TypeError: the JSON object must be str, bytes or bytearray, not dict` ที่ข้อ 5 = ใช้ browser.py เวอร์ชันแรก (64 บรรทัด) ซึ่งไม่รองรับ tool result ที่แนบภาพ วางโค้ดเวอร์ชันปัจจุบัน (67 บรรทัด) ทับทั้งไฟล์ · `ModuleNotFoundError` = ลืมบรรทัด `sys.path.insert` · `the input device is not a TTY` = ลืม `-T` · ข้อ 2 ได้ `error` ที่มีคำว่า `Chromium` หรือ `could not be started` = แปะผลมา (Docker Desktop อาจให้หน่วยความจำ /dev/shm น้อย) · `OSError: [Errno 98] Address already in use` = port 8046 ค้างจากรอบก่อนที่ถูกกด Ctrl+C รอ 1 นาทีหรือ `docker compose restart`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab46\browser.py → docker compose (CLI) → python3 ใน container (user hermes) → tool registry (บท 40) → browser_exec() → URL policy (browser_url_policy.py) → browser.session (หา/สร้าง browser) → Chromium (headless, CDP) → browser-harness (python -m browser_harness.run) → เว็บจำลอง 127.0.0.1:8046 (ใน container) → hermes-data\cache\browser-use\workspace\lab46
   - ① **CMD (cmd.exe) → lab46\browser.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab46\browser.py
   - ② **lab46\browser.py → docker compose (CLI)** (compose รับ stdin): lab46\browser.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → tool registry (บท 40)** (ข้อ 1: ดู tool ในสมุด): `registry.get_entry()` `tools/registry.py:600`
   - ⑤ **python3 ใน container (user hermes) → browser_exec()** (ข้อ 2: tool call browser_exec): `handle_function_call()` `tools/calls.py:295` → `browser_exec()` `tools/browser_use_cli.py:783`
   - ⑥ **browser_exec() → URL policy (browser_url_policy.py)** (ตรวจ URL ในโค้ดก่อน): `_code_url_verdict()` `:157`: terminal เป็น local จึงเปิด 127.0.0.1 ได้
   - ⑦ **browser_exec() → browser.session (หา/สร้าง browser)** (หา browser ของ task นี้): ไม่มี cloud provider และไม่ได้ตั้ง cdp_url Hermes จึงเปิด Chromium ที่อยู่ใน image เอง แบบไม่มีหน้าต่าง (headless) · *เปรียบเทียบ:* แผนกจัดรถติดเครื่องรถคันใหม่ในโรงจอดของร้าน
   - ⑧ **browser.session (หา/สร้าง browser) → Chromium (headless, CDP)** (เปิด Chromium): `launch_chromium()` `browser/launcher.py:579` คุยด้วย CDP (Chrome DevTools Protocol)
   - ⑨ **browser_exec() → browser-harness (python -m browser_harness.run)** (ส่งโค้ดให้ harness): `_run_cli_killing_process_group()` `:594` รัน `python -m browser_harness.run` (`_find_cli()` `:258`)
   - ⑩ **browser-harness (python -m browser_harness.run) → เว็บจำลอง 127.0.0.1:8046 (ใน container)** (เปิดเว็บ อ่านหน้า): helper `new_tab()` / `js()` / `page_info()` สั่ง Chromium ผ่าน CDP
   - ⑪ **browser-harness (python -m browser_harness.run) → hermes-data\cache\browser-use\workspace\lab46** (เขียนไฟล์ลงโฟลเดอร์งาน): `BH_AGENT_WORKSPACE` = `_workspace_dir()` `:271`
   - ⑫ **browser_exec() → python3 ใน container (user hermes)** (tool result กลับ): dict `success / exit_code / output / workspace` (`:885`)
   - ⑬ **python3 ใน container (user hermes) → browser_exec()** (ข้อ 3-5: รอบถัดไป): browser และโฟลเดอร์งานค้างอยู่ · ตัวแปร Python หาย · ภาพถูกใส่ `screenshot_path`
   - ⑭ **python3 ใน container (user hermes) → URL policy (browser_url_policy.py)** (ข้อ 7: ที่อยู่ metadata): 169.254.169.254 คือที่อยู่ที่ cloud ใช้แจกกุญแจให้เครื่อง ถ้าเว็บหลอกให้ agent เปิด กุญแจอาจหลุด Hermes จึงบล็อกเสมอ ไม่ว่าตั้งค่าอะไร · *เปรียบเทียบ:* ที่อยู่ห้องเก็บกุญแจ ยามไม่ให้ไปเด็ดขาด
   - ⑮ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 10: 🔀 ลองอีกแบบ: รัน browser.py อีกครั้งแบบ terminal docker 📋

> 🤔 **ทายก่อนรัน:** ถ้า terminal เป็น docker (sandbox บท 44) browser จะยังเปิดเว็บที่ 127.0.0.1:8046 ใน container ได้ไหม

1. **ทำไปเพื่ออะไร:** เทียบกับขั้นที่ 9 ว่าถ้า terminal อยู่ใน sandbox (บท 44) browser ยังเปิดเว็บที่อยู่ภายในได้ไหม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - docker < lab46\browser.py
   ```

   **คำสั่งนี้ทำอะไร:** รันสคริปต์เดิมทุกบรรทัด แต่ส่งคำว่า `docker` ให้มันบอก Hermes (เฉพาะในโปรแกรมนี้) ว่า terminal เป็น docker
4. **อธิบาย:** เหมือนขั้นที่ 9 ทุกส่วน ต่างแค่ `docker` หลัง `python3 -` = คำที่ส่งให้สคริปต์ (`sys.argv[1]` บรรทัด 11) แล้วบรรทัด 16-17 ตั้ง `TERMINAL_ENV=docker` **ในโปรแกรมนี้เท่านั้น** ไม่ต้องเปิด docker socket และไม่แก้ config.yaml · เปลี่ยนอะไร: `items.json` ในโฟลเดอร์งานถูกลบ (บรรทัด 31-33) และไม่ถูกเขียนใหม่ รันขั้นที่ 9 อีกรอบเพื่อให้กลับมา
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่เรียก Claude · บรรทัด `Blocked request ...` เป็น log เตือน (stderr) อาจขึ้นตำแหน่งต่างได้ · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** แบบ terminal docker ที่อยู่ 127.0.0.1 ถูกบล็อกก่อนเปิด browser แต่ browser ยังใช้งานได้ (ข้อ 3-5) และ metadata ถูกบล็อกเหมือนเดิม

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัดแรก `mode = docker` = สคริปต์ตั้ง TERMINAL_ENV=docker แล้ว
   - ข้อ 2 ได้ `{"error": "Blocked: URL targets a private or internal address"}` แทนรายการสินค้า
   - ข้อ 3 ได้ `about:blank` = browser เปิดได้ แต่ไม่เคยไปหน้าร้าน
   - ข้อ 6 เหลือแค่ `shot.png` (ภาพหน้าว่าง) เพราะข้อ 2 ไม่ได้เขียน items.json
   - ข้อ 7 เหมือนขั้นที่ 9

   ```text
   mode = docker
   1 tool: browser_exec · toolset: browser-use · พร้อมใช้: True
       required: ['code'] · params: ['code', 'session', 'timeout_s']
   Blocked request to private/internal address: 127.0.0.1 -> 127.0.0.1
   2 tool result (JSON ที่ Claude จะได้): {"error": "Blocked: URL targets a private or internal address"}
   2 keys = ['error']
       error = Blocked: URL targets a private or internal address
   3 keys = ['exit_code', 'output', 'success', 'workspace']
       success = True
       exit_code = 0
       output = about:blank
   4 keys = ['exit_code', 'output', 'stderr', 'success', 'workspace']
       success = False
       exit_code = 1
       output = 
       stderr = NameError: name 'items' is not defined. Did you mean: 'iter'?
   5 keys = ['exit_code', 'output', 'screenshot_path', 'success', 'workspace']
       success = True
       exit_code = 0
       output = /opt/data/cache/browser-use/workspace/lab46/shot.png
       screenshot_path = /opt/data/cache/browser-use/workspace/lab46/shot.png
   6 workspace: /opt/data/cache/browser-use/workspace/lab46 → ['shot.png']
   Blocked request to cloud metadata address (always-blocked floor): 169.254.169.254
   7 keys = ['error']
       error = Blocked: URL targets a cloud metadata endpoint
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `mode = docker` | mode ที่ใช้รอบนี้ | ✅ ต้องเหมือน | จาก `sys.argv[1]` |
   | 2 | `Blocked request to private/internal address: 127.0.0.1 -> 127.0.0.1` | log เตือนของ Hermes | ≈ ใกล้เคียง | stderr ตำแหน่งต่างได้ |
   | 3 | `{"error": "Blocked: URL targets a private or internal address"}` | tool result ของข้อ 2 | ✅ ต้องเหมือน | `_url_policy_error()` `tools/browser_url_policy.py:126-127` |
   | 4 | `output = about:blank` | browser ยังทำงาน แต่ยังไม่เคยเปิดเว็บ | ✅ ต้องเหมือน | ข้อ 3 ไม่มี URL ในโค้ดจึงไม่ถูกตรวจ |
   | 5 | `→ ['shot.png']` | ไม่มี items.json | ✅ ต้องเหมือน | ต่างจากขั้นที่ 9 |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 9 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 9 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | TERMINAL_ENV | `local` (ค่าตั้งต้น) | `docker` |
   | ข้อ 2 เปิด 127.0.0.1:8046 | สำเร็จ ได้รายการสินค้า 3 อย่าง | `Blocked: URL targets a private or internal address` |
   | ข้อ 3 อยู่หน้าไหน | `http://127.0.0.1:8046/` | `about:blank` |
   | ข้อ 6 โฟลเดอร์งาน | items.json, shot.png | shot.png อย่างเดียว |
   | ข้อ 7 metadata | บล็อก | บล็อก (เหมือนเดิม) |
   | เหตุผลในโค้ด | `is_local_backend()` = True → ข้ามข้อห้าม private | `is_local_backend()` = False → `is_safe_url()` ไม่ผ่าน |

   **ได้เรียนรู้อะไรจากการเทียบ:** ยามตรวจ URL ของ browser ดูว่า **terminal อยู่ที่ไหน** ถ้า terminal อยู่ใน sandbox แต่ browser ยังเห็นเครือข่ายภายในของเครื่อง Hermes ก็จะเป็นทางลัดหลบ sandbox Hermes จึงห้ามที่อยู่ภายในทันที ส่วนที่อยู่ metadata ห้ามเสมอไม่ว่า backend ไหน
   📋 แปะผลนี้
6. **ถ้า error:** บรรทัดแรกยังเป็น `mode = local` = ลืมคำว่า `docker` หรือวางไว้หลัง `<` ให้วางระหว่าง `python3 -` กับ `<` · undo: ไม่ต้อง ค่า docker อยู่แค่ในโปรแกรมนี้ · อยากได้ items.json คืน = รันขั้นที่ 9 อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab46\browser.py → docker compose (CLI) → python3 ใน container (user hermes) → tool registry (บท 40) → browser_exec() → URL policy (browser_url_policy.py)
   - ① **CMD (cmd.exe) → lab46\browser.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab46\browser.py
   - ② **lab46\browser.py → docker compose (CLI)** (compose รับ stdin): lab46\browser.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → tool registry (บท 40)** (ข้อ 1: ดู tool ในสมุด): `registry.get_entry()` `tools/registry.py:600`
   - ⑤ **python3 ใน container (user hermes) → browser_exec()** (ข้อ 2: tool call browser_exec): `handle_function_call()` `tools/calls.py:295` → `browser_exec()` `tools/browser_use_cli.py:783`
   - ⑥ **browser_exec() → URL policy (browser_url_policy.py)** (ตรวจ URL ในโค้ดก่อน): ตอน terminal เป็น docker Hermes ถือว่าเบราว์เซอร์ไปถึงที่ที่ sandbox ไปไม่ถึง จึงห้ามที่อยู่ภายใน (127.0.0.1, 192.168.x.x) และไม่เปิดเบราว์เซอร์เลย · *เปรียบเทียบ:* ยามไม่ให้รถออกไปที่อยู่ในซอยหลังร้าน
   - ⑦ **python3 ใน container (user hermes) → browser_exec()** (ข้อ 3-5: รอบถัดไป): browser และโฟลเดอร์งานค้างอยู่ · ตัวแปร Python หาย · ภาพถูกใส่ `screenshot_path`
   - ⑧ **python3 ใน container (user hermes) → URL policy (browser_url_policy.py)** (ข้อ 7: ที่อยู่ metadata): 169.254.169.254 คือที่อยู่ที่ cloud ใช้แจกกุญแจให้เครื่อง ถ้าเว็บหลอกให้ agent เปิด กุญแจอาจหลุด Hermes จึงบล็อกเสมอ ไม่ว่าตั้งค่าอะไร · *เปรียบเทียบ:* ที่อยู่ห้องเก็บกุญแจ ยามไม่ให้ไปเด็ดขาด
   - ⑨ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 11: 🔀 ลองอีกแบบ: รัน browser.py อีกครั้งแบบแยก session 📋

> 🤔 **ทายก่อนรัน:** ข้อ 3 ถามว่าอยู่หน้าไหน ถ้าใส่ session ชื่อ lab46b จะยังเห็นหน้าร้านที่ข้อ 2 เปิดไว้ไหม

1. **ทำไปเพื่ออะไร:** เทียบกับขั้นที่ 9 ว่าถ้าข้อ 3 ใช้ parameter `session` ชื่ออื่น จะเห็นหน้าเว็บเดียวกันไหม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - session < lab46\browser.py
   ```

   **คำสั่งนี้ทำอะไร:** รันสคริปต์เดิมทุกบรรทัด แต่ส่งคำว่า `session` ให้ข้อ 3 ใส่ `"session": "lab46b"` ใน tool call
4. **อธิบาย:** เหมือนขั้นที่ 9 ต่างแค่ `session` หลัง `python3 -` · บรรทัด 57 ใส่ `{"session": "lab46b"}` ให้ข้อ 3 เท่านั้น = ขอ browser แยก (daemon ของ harness ชื่อ `BU_NAME=lab46b` `tools/browser_use_cli.py:809-813`) · เปลี่ยนอะไร: เหมือนขั้นที่ 9 (items.json และ shot.png ถูกเขียนใหม่)
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่เรียก Claude · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** session ชื่ออื่นได้ browser แยก ข้อ 3 จึงอยู่ที่ about:blank และ tool result มีช่อง session เพิ่ม ส่วนข้ออื่นเหมือนขั้นที่ 9

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ข้อ 2 เหมือนขั้นที่ 9 (session ค่าตั้งต้น)
   - ข้อ 3 มี `session` เพิ่มใน keys และได้ `about:blank` = browser แยกที่ยังไม่เคยเปิดเว็บ
   - ข้อ 4-7 เหมือนขั้นที่ 9 (กลับมาใช้ session ค่าตั้งต้น)

   ```text
   mode = session
   1 tool: browser_exec · toolset: browser-use · พร้อมใช้: True
       required: ['code'] · params: ['code', 'session', 'timeout_s']
   2 tool result (JSON ที่ Claude จะได้): {"success": true, "exit_code": 0, "output": "🐴 Lab46 Shop ['tea 40', 'coffee 55', 'cocoa 60']\n", "workspace": "/opt/data/cache/browser-use/workspace/
   2 keys = ['exit_code', 'output', 'success', 'workspace']
       success = True
       exit_code = 0
       output = 🐴 Lab46 Shop ['tea 40', 'coffee 55', 'cocoa 60']
   3 keys = ['exit_code', 'output', 'session', 'success', 'workspace']
       success = True
       exit_code = 0
       output = about:blank
   4 keys = ['exit_code', 'output', 'stderr', 'success', 'workspace']
       success = False
       exit_code = 1
       output = 
       stderr = NameError: name 'items' is not defined. Did you mean: 'iter'?
   5 keys = ['exit_code', 'output', 'screenshot_path', 'success', 'workspace']
       success = True
       exit_code = 0
       output = /opt/data/cache/browser-use/workspace/lab46/shot.png
       screenshot_path = /opt/data/cache/browser-use/workspace/lab46/shot.png
   6 workspace: /opt/data/cache/browser-use/workspace/lab46 → ['items.json', 'shot.png']
   Blocked request to cloud metadata address (always-blocked floor): 169.254.169.254
   7 keys = ['error']
       error = Blocked: URL targets a cloud metadata endpoint
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `mode = session` | mode ที่ใช้รอบนี้ | ✅ ต้องเหมือน |  |
   | 2 | `3 keys = ['exit_code', 'output', 'session', 'success', 'workspace']` | tool result มีชื่อ session | ✅ ต้องเหมือน | `result["session"]` `:892-893` |
   | 3 | `output = about:blank` | browser ของ session lab46b ยังว่าง | ✅ ต้องเหมือน | ไม่แชร์แท็บกับ session ค่าตั้งต้น |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 9 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 9 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | tool call ข้อ 3 | `{"code": ...}` | `{"code": ..., "session": "lab46b"}` |
   | ผลข้อ 3 | `http://127.0.0.1:8046/` | `about:blank` |
   | keys ของข้อ 3 | ไม่มี `session` | มี `session` |
   | ข้อ 4-7 | - | เหมือนแบบหลัก |

   **ได้เรียนรู้อะไรจากการเทียบ:** `session` คือการขอ browser แยกห้อง งานที่ต้องเดินต่อกันหลายรอบให้ใช้ชื่อเดิมทุกครั้ง ส่วนงานคนละเรื่องที่ทำพร้อมกัน (เช่นหลาย agent) ให้ใช้คนละชื่อ จะได้ไม่แย่งแท็บกัน
   📋 แปะผลนี้
6. **ถ้า error:** ข้อ 3 ยังได้ `http://127.0.0.1:8046/` = ลืมคำว่า `session` · `Invalid session name` = แก้บรรทัด 57 ผิด ชื่อต้องเป็นตัวอักษร ตัวเลข `-` `_` (`_SESSION_RE` `:41`)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab46\browser.py → docker compose (CLI) → python3 ใน container (user hermes) → browser_exec() → browser.session (หา/สร้าง browser) → Chromium (headless, CDP)
   - ① **CMD (cmd.exe) → lab46\browser.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab46\browser.py
   - ② **lab46\browser.py → docker compose (CLI)** (compose รับ stdin + คำว่า session): lab46\browser.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → browser_exec()** (ข้อ 2: session ค่าตั้งต้น): เหมือนขั้นที่ 9
   - ⑤ **python3 ใน container (user hermes) → browser_exec()** (ข้อ 3: session lab46b): `env["BU_NAME"] = session` `tools/browser_use_cli.py:813`
   - ⑥ **browser_exec() → browser.session (หา/สร้าง browser)** (หา browser ของชื่อนี้): ชื่อ session ต่างกัน = daemon ของ harness คนละตัว และแท็บคนละแท็บ ของที่เปิดไว้ใน session อื่นจึงไม่เห็น · *เปรียบเทียบ:* ขอรถอีกคัน คันใหม่ยังไม่ได้ไปไหน
   - ⑦ **browser.session (หา/สร้าง browser) → Chromium (headless, CDP)** (แท็บว่าง): browser.session (หา/สร้าง browser) → Chromium (headless, CDP)
   - ⑧ **Chromium (headless, CDP) → CMD (cmd.exe)** (ผลขึ้นจอ): Chromium (headless, CDP) → CMD (cmd.exe)

#### ขั้นที่ 12: ดูไฟล์ในโฟลเดอร์งานจากฝั่ง Windows 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าโฟลเดอร์งานของ browser tool คือไฟล์จริงใน hermes-data บน D:
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   dir D:\hermes-learn\hermes-data\cache\browser-use\workspace\lab46
   ```

   **คำสั่งนี้ทำอะไร:** ดูรายชื่อไฟล์ที่ browser tool เขียนไว้ในโฟลเดอร์ hermes-data บน D:
4. **อธิบาย:** `dir` = ดูรายการไฟล์ (บท 01) · path นี้คือ `/opt/data/cache/browser-use/workspace/lab46` ใน container ผ่าน bind mount (บท 13) · `lab46` มาจาก `task_id="lab46"` ในสคริปต์ (ตอนแชตจริงเป็นรหัส session) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ตัวอย่างผลจาก cloud แปลงเป็นรูปแบบของ CMD (วันที่ เวลา และชื่อไดรฟ์ของคุณต่างได้) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** browser tool เขียนไฟล์ลง hermes-data จริง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - 2 ไฟล์ที่ browser tool เขียนใน container อยู่บน D: จริง

   ```text
    Volume in drive D is Data
    Directory of D:\hermes-learn\hermes-data\cache\browser-use\workspace\lab46
   
   12/17/2026  01:16 PM    <DIR>          .
   12/17/2026  01:16 PM    <DIR>          ..
   12/17/2026  01:16 PM                35 items.json
   12/17/2026  01:16 PM             7,839 shot.png
                  2 File(s)          7,874 bytes
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `items.json` | ไฟล์ที่โค้ดข้อ 2 เขียน | ✅ ต้องเหมือน |  |
   | 2 | `shot.png` | ภาพที่ข้อ 5 copy มา | ≈ ใกล้เคียง | ขนาดต่างได้เล็กน้อย |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `File Not Found` = ขั้นที่ 9 ข้อ 2 ไม่สำเร็จ แปะผลขั้นที่ 9 · undo: ไม่ต้อง (อ่านอย่างเดียว) · จะลบโฟลเดอร์งาน: `rmdir /s D:\hermes-learn\hermes-data\cache\browser-use\workspace\lab46`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / start) → hermes-data\cache\browser-use\workspace\lab46
   - ① **CMD (cmd.exe) → Windows (dir / type / start)** (dir): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / start) → hermes-data\cache\browser-use\workspace\lab46** (อ่านโฟลเดอร์ใน hermes-data): ไฟล์ที่ browser tool เขียนใน container อยู่บน D: จริง เพราะ /opt/data คือ hermes-data ที่ mount ไว้ ลิ้นชักนี้อยู่ข้ามรอบ ข้าม restart · *เปรียบเทียบ:* ลิ้นชักงานที่เปิดดูได้จากหน้าร้าน

#### ขั้นที่ 13: เปิด items.json ที่ browser tool เขียน 📋

1. **ทำไปเพื่ออะไร:** เห็นข้อมูลที่ดึงจากเว็บในรูปไฟล์ JSON
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\cache\browser-use\workspace\lab46\items.json
   ```

   **คำสั่งนี้ทำอะไร:** พิมพ์เนื้อไฟล์ items.json ที่ได้จากหน้าเว็บออกมาดู
4. **อธิบาย:** `type` = พิมพ์เนื้อไฟล์ (บท 01) · ไฟล์นี้เขียนโดยโค้ดในข้อ 2 (`json.dump(...)`) ไม่ใช่โดย Hermes เอง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ข้อมูลจากหน้าเว็บถูกเก็บเป็นไฟล์

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - รายการสินค้า 3 อย่างที่อ่านจากหน้าเว็บ ในรูป JSON

   ```text
   ["tea 40", "coffee 55", "cocoa 60"]
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `["tea 40", "coffee 55", "cocoa 60"]` | list ที่ `json.dump` เขียน | ✅ ต้องเหมือน |  |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `The system cannot find the file specified.` = แปะผลขั้นที่ 9
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / start) → hermes-data\cache\browser-use\workspace\lab46
   - ① **CMD (cmd.exe) → Windows (dir / type / start)** (type): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / start) → hermes-data\cache\browser-use\workspace\lab46** (อ่านไฟล์): Windows (dir / type / start) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 14: เปิดภาพหน้าจอที่ browser tool ถ่าย

1. **ทำไปเพื่ออะไร:** เห็นว่าเบราว์เซอร์ใน container เห็นหน้าเว็บแบบไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   start "" "D:\hermes-learn\hermes-data\cache\browser-use\workspace\lab46\shot.png"
   ```

   **คำสั่งนี้ทำอะไร:** เปิดภาพหน้าจอที่เบราว์เซอร์ใน container ถ่ายไว้ ด้วยแอปดูภาพของ Windows
4. **อธิบาย:** `start` = เปิดไฟล์ด้วยโปรแกรมที่ Windows ตั้งไว้ (ภาพ = Photos) · `""` ตัวแรก = ชื่อหน้าต่าง (ว่าง) จำเป็นเพราะ `start` จะเอาข้อความในเครื่องหมายคำพูดตัวแรกเป็นชื่อหน้าต่าง · path ใส่เครื่องหมายคำพูดกันช่องว่าง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ภาพขนาด 780×380: หัวข้อ `Price list` และรายการ `tea 40`, `coffee 55`, `cocoa 60` บนพื้นขาว · ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความใน CMD · แอป Photos เปิดภาพ)
   ```
6. **ถ้า error:** Windows ถามว่าจะเปิดด้วยแอปไหน = เลือก Photos หรือเบราว์เซอร์ · เปิดหน้าต่าง CMD ใหม่แทนภาพ = ลืม `""` ตัวแรก
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / start) → hermes-data\cache\browser-use\workspace\lab46 → แอป Photos ของ Windows
   - ① **CMD (cmd.exe) → Windows (dir / type / start)** (start): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / start) → hermes-data\cache\browser-use\workspace\lab46** (อ่าน shot.png): Windows (dir / type / start) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)
   - ③ **hermes-data\cache\browser-use\workspace\lab46 → แอป Photos ของ Windows** (แสดงภาพ): hermes-data\cache\browser-use\workspace\lab46 → แอป Photos ของ Windows

#### ขั้นที่ 15: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทต้องรันใน repo `hermes-anatomy`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```

   **คำสั่งนี้ทำอะไร:** ย้ายหน้าต่าง CMD กลับไปที่ repo บทเรียน เพื่อทำขั้นตอน GitHub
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

#### ขั้นที่ 16: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 46 ที่ยังอยู่ใน PR #98
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 98
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `claude/project-thread-630pca` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 46 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-630pca'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 17: เปิดเว็บบทเรียนดูบท 46

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/46-browser-tool.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

   **คำสั่งนี้ทำอะไร:** ดึงการแก้ล่าสุดของ PR จาก GitHub ลงเครื่อง
4. **อธิบาย:** บน branch ของ PR `git pull` ดึง commit ใหม่ของ branch นั้น · เปลี่ยนอะไร: ไฟล์ในเครื่อง · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) ถ้ายังไม่มีอะไรใหม่ขึ้น `Already up to date.`
   ```text
   Updating ...
   Fast-forward
   ```
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 98` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 19: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 98
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 20: merge บท 46

1. **ทำไปเพื่ออะไร:** รวมบท 46 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 98 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 46 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 46 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#98 (...)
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

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 46 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 22: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 46 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 46 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #98 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

   **คำสั่งนี้ทำอะไร:** ทำให้โค้ด hermes-agent ในเครื่องตรงกับ commit ที่ปักหมุดไว้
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

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #98 ...`
6. **ถ้า error:** ไม่เห็น #98 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 25: ติด tag lesson-46

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-46 --target main --title "Lesson 46" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-46 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-46` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-46
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-46 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-46 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 26: build เว็บและ /v/46/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/46/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/46/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/46/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #96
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

   **คำสั่งนี้ทำอะไร:** ปิดเว็บบทเรียนที่เปิดไว้ใน Docker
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

**(1) ให้ agent ทำงานกับเว็บเป็น "โค้ด":** tool ที่รับโค้ดทั้งก้อนลดจำนวนรอบของ loop ได้มาก แต่ต้องมี sandbox รองรับ เพราะคือการรัน Python บนเครื่องเรา · **(2) แยก browser ต่องาน:** ใช้ `session` คนละชื่อเมื่อหลาย agent ใช้ browser พร้อมกัน ไม่งั้นแย่งแท็บกัน (ขั้นที่ 11) · **(3) ยามตรวจ URL ต้องสอดคล้องกับ sandbox:** ถ้าย้าย terminal เข้า sandbox แต่ browser ยังเห็นเครือข่ายภายใน ก็เปิดช่องโหว่ SSRF ใหม่ Hermes จึงผูกสองอย่างนี้ไว้ด้วยกัน (ขั้นที่ 10) · **(4) ส่งของระหว่าง agent เป็นไฟล์:** โฟลเดอร์งานต่อ task ใน hermes-data เป็นที่ฝากผลลัพธ์ยาว ๆ ให้ขั้นถัดไปอ่าน แทนการยัดทุกอย่างลง context

## 9. Quiz

Claude ส่งอะไรให้ `browser_exec`
   - รายการคลิกเป็น JSON
   - URL อย่างเดียว
   - **โค้ด Python ที่เรียก helper เช่น new_tab, js, page_info**
   - ภาพหน้าจอ
   (`BROWSER_EXEC_SCHEMA` `tools/browser_use_cli.py:1000` required = `code` · ขั้นที่ 9 ข้อ 1)
ข้อ 4 ของ browser.py (`print(items)`) ได้ NameError เพราะอะไร
   - browser ถูกปิดไปแล้ว
   - **ทุกรอบเป็น Python ตัวใหม่ ตัวแปรจากรอบก่อนไม่อยู่**
   - items.json ถูกลบ
   - URL ถูกบล็อก
   (`_HEADER_BASE` `:909` · ต่างจากข้อ 3 ที่หน้าเว็บยังค้างอยู่)
ไฟล์ที่โค้ดเขียนลง `BH_AGENT_WORKSPACE` อยู่ที่ไหนบน Windows
   - D:\hermes-learn\hermes-docker\lab46
   - C:\Users\...\Downloads
   - ไม่มีบน Windows อยู่แค่ใน container
   - **D:\hermes-learn\hermes-data\cache\browser-use\workspace\<task>**
   (ขั้นที่ 12 · `_workspace_dir()` `:271` + bind mount (บท 13))
ทำไม `http://127.0.0.1:8046/` เปิดได้ในขั้นที่ 9 แต่ถูกบล็อกในขั้นที่ 10
   - **ขั้นที่ 10 terminal เป็น docker → browser ห้ามเปิดที่อยู่ภายใน (กัน SSRF)**
   - web server ปิดไปแล้ว
   - Chromium ไม่รองรับ 127.0.0.1
   - ขั้นที่ 10 ไม่มี internet
   (`_url_policy_error()` `tools/browser_url_policy.py:126` + `is_local_backend()`)
ข้อใดถูกเกี่ยวกับ `169.254.169.254`
   - เปิดได้ถ้าตั้ง allow_private_urls
   - เปิดได้เมื่อ terminal เป็น local
   - **ถูกบล็อกเสมอ เพราะเป็นที่อยู่แจกกุญแจของเครื่องบน cloud**
   - เป็นที่อยู่ของ Docker Desktop
   (ข้อ 7 · `tools/browser_url_policy.py:124` · `utils/url_safety.py:76`)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #98
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #98, tag `lesson-46`, `/v/46/` เปิดได้, ปิด issue #96

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋) โดยเฉพาะ Chromium ใน Docker Desktop (หน่วยความจำ /dev/shm) และ `start "" "...png"`
- การใช้ browser ในแชตจริง (Claude เขียนโค้ดเอง, ภาพแนบกลับให้ model) ต้องเรียก Claude จึงไม่ได้ลองในบทนี้
- ยังไม่ยืนยันว่ามีด่านใดตรวจโค้ด Python ของ `browser_exec` นอกจาก URL policy (ด่าน approval บท 45 อยู่แค่ใน terminal tool)
- เครื่องหมาย 🐴 หน้าชื่อหน้าเว็บมาจาก package `browser_harness` ใน image (`daemon.py`) ไม่ใช่โค้ดใน upstream

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| `browser_exec` (browser tool ของ Hermes) | tool ตัวเดียวที่ Hermes v0.23.6 ใช้ท่องเว็บ Claude ส่งโค้ด Python ที่เรียก helper เช่น `new_tab()`, `js()`, `capture_screenshot()` แล้ว Hermes ส่งโค้ดไปบังคับเบราว์เซอร์จริง | เหมือนเขียนใบงานเป็นขั้นตอนให้คนขับรถไปทำที่ตลาด แทนการโทรสั่งทีละคำ |
| Chromium แบบ headless (เบราว์เซอร์ไม่มีหน้าต่าง) | เบราว์เซอร์ตัวเดียวกับที่ Chrome ใช้ แต่รันโดยไม่เปิดหน้าต่าง ใช้ในเครื่องที่ไม่มีจอ เช่นใน container ภาพหน้าจอยังถ่ายได้ | เหมือนรถที่ขับได้ครบทุกอย่าง แค่ไม่มีคนนั่งดูวิว |
| CDP (Chrome DevTools Protocol) | ภาษาที่โปรแกรมอื่นใช้สั่ง Chromium ผ่านเครือข่าย เช่น เปิดแท็บ รัน JavaScript ถ่ายภาพ browser-harness ใช้ CDP คุยกับ Chromium | เหมือนวิทยุสื่อสารระหว่างคนสั่งงานกับคนขับ |
| browser-harness (คนขับเบราว์เซอร์) | package ใน image ที่รับโค้ด Python จาก `browser_exec` แล้วรันด้วย helper ที่ต่อ CDP ไว้ให้ ทุกรอบเป็น Python ตัวใหม่ ตัวแปรจึงไม่ข้ามรอบ แต่ daemon และแท็บค้างอยู่ | เหมือนคนขับที่อ่านใบงานใหม่ทุกเที่ยว แต่รถยังจอดอยู่ที่เดิม |
| โฟลเดอร์งานของ browser (`BH_AGENT_WORKSPACE`) | โฟลเดอร์ต่อ task ที่โค้ดของ Claude เขียนไฟล์ได้และอยู่ข้ามรอบ อยู่ที่ `/opt/data/cache/browser-use/workspace/<task>` = `hermes-data\cache\browser-use\workspace\<task>` บน D: | เหมือนลิ้นชักงานของใบงานนั้น ของที่เก็บไว้ยังอยู่เมื่อกลับมา |
| SSRF (หลอกให้เครื่องเราไปเปิดที่อยู่ภายใน) | การโจมตีที่หลอกโปรแกรมฝั่ง server ให้ส่ง request ไปที่อยู่ภายใน เช่น `127.0.0.1` หรือที่อยู่ metadata ของ cloud `169.254.169.254` เพื่อขโมยข้อมูล Hermes ตรวจ URL ในโค้ดก่อนเปิดเพื่อกันเรื่องนี้ | เหมือนคนแปลกหน้าฝากให้พนักงานไปหยิบของในห้องเก็บกุญแจของร้าน |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [tool call (tool_use / tool_result)](24-read-logs.md) (บท 24) · [tool schema (การ์ดของ tool)](40-tool-registry.md) (บท 40) · [toolset (กลุ่มของ tool)](41-toolsets.md) (บท 41) · [terminal backend (ที่รันคำสั่งของ terminal tool)](43-terminal-local.md) (บท 43) · [backend docker (terminal รันใน container sandbox)](44-docker-backend.md) (บท 44) · [sandbox (กล่องทรายสำหรับรันโค้ด)](44-docker-backend.md) (บท 44) · [bind mount](13-volume-bind.md) (บท 13)
<!-- glossary:end -->
