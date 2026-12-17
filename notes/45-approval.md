# บท 45: approval และ guardrail

- Phase 4: Tools และ security · anatomy: `security` · shell: [CMD] (บางคำสั่งรันใน container ผ่าน `docker compose exec`)
- issue #93 · PR #95 · หน้าเว็บ `site/lessons/45-approval.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> **ยังไม่ได้ทดสอบบน Windows ทุกขั้น** · ผลในทุกขั้นเป็นผลจริงจาก cloud (Docker Engine 29.9.3, 2026-12-17) กับ image v0.23.6 · **บทนี้ไม่เรียก Claude และไม่มีคำสั่งอันตรายถูกรันจริง**
> **ไฟล์ที่สร้างเอง:** `hermes-docker\lab45\gate.py` · **ไม่แก้ config.yaml** (สคริปต์ใช้ config ชั่วคราวใน /tmp ของ container)
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** ทุกคำสั่งของ terminal tool ผ่าน **ด่าน approval** (`check_all_command_guards()`) ก่อนถึง backend ด่านไล่ทีละชั้น ชั้นแรกที่ตัดสินได้คือคำตอบ: ① backend แยก (docker) **ข้ามทุกด่าน** เหลือแค่กฎห้าม · ② **hardline** และ `approvals.deny` บล็อกเสมอ · ③ yolo / mode off / allowlist ปล่อย · ④ **ไม่มีใครตอบ** (cron, -q) → บล็อกคำสั่งอันตรายทันที ส่วนโปรแกรมที่เรียก tool ตรง ๆ ไม่ถูกถาม · ⑤ ตรง**รูปแบบอันตราย** → ⑥ **ถามคน** (โหมด smart ให้ model ผู้ช่วยดูก่อน) · โดนบล็อก = Claude ได้ tool result `status: blocked` และคำสั่งไม่ถูกรัน

เส้นทางย่อ: tool call → ด่านรวม → ① backend แยก? → ② hardline/deny → ③ yolo/off → ④ มีคนตอบ? → ⑤ อันตราย? → ⑥ ถามคน → รัน / BLOCKED

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** หัวหน้าครัวตรวจใบสั่งทุกใบก่อนเข้าเตา: จานที่ทำในเต็นท์ข้างร้านไม่ต้องตรวจ · จานต้องห้ามไม่ทำเด็ดขาด · กะดึกไม่มีหัวหน้า งดจานเสี่ยง · จานเสี่ยงตอนหัวหน้าอยู่ ให้ผู้ช่วยชิมก่อน ไม่แน่ใจค่อยเรียกหัวหน้า

1. **สถานี 1 · tool call เข้ามา:** terminal_tool() เรียก _run_approval_guards() ก่อน env.execute() ทุกครั้ง · *ร้านอาหาร:* ใบสั่งมาถึงหัวหน้าครัว
2. **สถานี 2 · ด่านรวม:** check_all_command_guards(command, env_type) ไล่ชั้นจากบนลงล่าง ชั้นแรกที่ตัดสินได้คือคำตอบ · *ร้านอาหาร:* หัวหน้าครัวเริ่มตรวจตามลำดับ
3. **สถานี 3 · ① backend แยก?:** docker (ไม่ mount host), modal, daytona → ปล่อยหมดแม้ rm -rf / · เหลือแค่ approvals.deny · *ร้านอาหาร:* จานในเต็นท์ข้างร้านไม่ต้องตรวจ เว้นแต่อยู่ในป้ายห้าม
4. **สถานี 4 · ② พื้นที่ไม่มีใครเปิดได้:** hardline (rm -rf /, mkfs, dd ...), ลบ runtime ตัวเอง, sudo -S, approvals.deny → บล็อกก่อน yolo/off · *ร้านอาหาร:* ป้ายห้ามเด็ดขาด
5. **สถานี 5 · ③ yolo / off / allowlist:** /yolo หรือ approvals.mode: off ปล่อย · command_allowlist ปล่อยคำสั่งที่เคยกด always · *ร้านอาหาร:* หัวหน้าสั่งไว้ว่าวันนี้ไม่ต้องชิม หรือจานนี้เคยอนุมัติตลอดไปแล้ว
6. **สถานี 6 · ④ มีคนตอบได้ไหม:** ไม่มี CLI/แชต/API: cron และ -q ใช้ *_mode (deny) → บล็อกคำสั่งอันตราย · โปรแกรมที่เรียก tool ตรง ๆ → ปล่อย · *ร้านอาหาร:* กะดึกไม่มีหัวหน้า งดจานเสี่ยง
7. **สถานี 7 · ⑤ ตรงรูปแบบอันตราย?:** detect_dangerous_command() + เคยอนุญาตใน session นี้แล้วหรือยัง · ไม่ตรง = ปล่อย · *ร้านอาหาร:* ดูรายการจานที่ต้องชิมก่อน
8. **สถานี 8 · ⑥ ถามคน แล้วรันหรือบล็อก:** smart: model ผู้ช่วยตอบก่อน ไม่แน่ใจค่อยถามคน · once/session/always/deny · บล็อก = tool result status blocked · *ร้านอาหาร:* ผู้ช่วยชิมก่อน ไม่แน่ใจค่อยเรียกหัวหน้า

### สถานีทีละสถานี

1. **tool call → ด่าน**
   - โปรแกรมทำอะไร: `_run_approval_guards()` ถูกเรียกก่อน backend ทุกครั้ง · `force` ข้ามด่านได้เฉพาะโค้ดภายใน
   - 🍜 ในร้านอาหาร: ใบสั่งมาถึงหัวหน้าครัว
   - เห็นได้ที่: ขั้นที่ 12 ข้อ 4 · โค้ด: `tools/terminal_tool.py:1671`
   - ของที่ถืออยู่ในมือ:

   ```text
   {"command": "rm -rf /tmp/lab45"}
   ```
2. **ด่านรวม**
   - โปรแกรมทำอะไร: `check_all_command_guards()` คืน dict `{approved, message, ...}` ไม่รันคำสั่งเอง
   - 🍜 ในร้านอาหาร: หัวหน้าครัวตรวจตามลำดับ
   - เห็นได้ที่: ขั้นที่ 12 ข้อ 2-3 · โค้ด: `approval/gate.py:1434`
   - ของที่ถืออยู่ในมือ:

   ```text
   approved=True / False
   ```
3. **① backend แยก**
   - โปรแกรมทำอะไร: docker ที่ไม่ mount path ของ host, modal, daytona, vercel_sandbox → ข้าม เหลือ `approvals.deny`
   - 🍜 ในร้านอาหาร: จานในเต็นท์ข้างร้าน
   - เห็นได้ที่: ขั้นที่ 9 · บท 44 · โค้ด: `approval/gate.py:1303`
   - ของที่ถืออยู่ในมือ:

   ```text
   env-type: docker → allow
   ```
4. **② พื้น: hardline + deny**
   - โปรแกรมทำอะไร: `_floor_block()`: hardline, ลบ runtime, `sudo -S`, กฎห้ามของคุณ · มาก่อน yolo/off
   - 🍜 ในร้านอาหาร: ป้ายห้ามเด็ดขาด
   - เห็นได้ที่: ขั้นที่ 8 · ขั้นที่ 12 ข้อ 3 · โค้ด: `approval/gate.py:1331`
   - ของที่ถืออยู่ในมือ:

   ```text
   hardline-deny (exit 3)
   ```
5. **③ yolo / off / allowlist**
   - โปรแกรมทำอะไร: `/yolo`, `approvals.mode: off` → ปล่อย · `command_allowlist` = คำสั่งที่เคยกด always
   - 🍜 ในร้านอาหาร: วันนี้ไม่ต้องชิม / จานนี้อนุมัติตลอดไป
   - เห็นได้ที่: ขั้นที่ 4 · โค้ด: `hermes_cli/config_defaults.py:1620`
   - ของที่ถืออยู่ในมือ:

   ```text
   approvals.mode = smart
   ```
6. **④ มีคนตอบได้ไหม**
   - โปรแกรมทำอะไร: `_presence()` ดู CLI / gateway / API · cron และ `-q` ล้างทุกช่องทาง แล้วใช้ `cron_mode` / `single_query_mode` (deny)
   - 🍜 ในร้านอาหาร: กะดึกไม่มีหัวหน้า
   - เห็นได้ที่: ขั้นที่ 5 · ขั้นที่ 12 ข้อ 2 · โค้ด: `approval/gate.py:1193`
   - ของที่ถืออยู่ในมือ:

   ```text
   cron → approved=False
   สคริปต์ → approved=True
   ```
7. **⑤ รูปแบบอันตราย**
   - โปรแกรมทำอะไร: `detect_dangerous_command()` เทียบ `DANGEROUS_PATTERNS` กับคำสั่งหลายรูป (normalized trace)
   - 🍜 ในร้านอาหาร: รายการจานที่ต้องชิม
   - เห็นได้ที่: ขั้นที่ 7 · ขั้นที่ 12 ข้อ 1 · โค้ด: `approval/detection/patterns.py:1894`
   - ของที่ถืออยู่ในมือ:

   ```text
   rule : delete in root path
   ```
8. **⑥ ถามคน → รัน / BLOCKED**
   - โปรแกรมทำอะไร: `_human_decision()` · smart ถาม model ผู้ช่วยก่อน · บล็อก = tool result `{exit_code: -1, status: blocked, error}`
   - 🍜 ในร้านอาหาร: ผู้ช่วยชิมก่อน แล้วเรียกหัวหน้า
   - เห็นได้ที่: ขั้นที่ 12 ข้อ 2, 4 · โค้ด: `approval/gate.py:1020`
   - ของที่ถืออยู่ในมือ:

   ```text
   BLOCKED: User denied this command
   status = blocked
   ```

## 1. เป้าหมาย: บทนี้จะได้เรียนรู้อะไร

**เรื่องที่จะเข้าใจ**

- ด่าน approval (ด่านขออนุญาตก่อนรันคำสั่ง) อยู่ตรงไหนในทางเดินของ terminal tool และมันตัดสินอะไร
- ด่านตรวจทีละชั้นตามลำดับ: คำสั่งต้องห้ามเด็ดขาด (hardline), คำสั่งอันตราย, ไม่มีคนตอบ, backend แยก และกฎห้ามที่เราตั้งเอง
- ทำไมคำสั่งเดียวกันได้ผลต่างกันเมื่อรันจากสคริปต์, cron หรือ CLI
- ค่าต่าง ๆ ใต้ `approvals:` (mode, cron_mode, deny, timeout) และ `command_allowlist` มีผลยังไง
- Claude ได้ tool result หน้าตาแบบไหนเมื่อคำสั่งโดนบล็อก (`status: blocked`)

**สิ่งที่จะลงมือทำเป็น**

- อ่านค่า approval ปัจจุบันด้วย `hermes config get`
- ตรวจคำสั่งแบบไม่รันจริงด้วย `hermes approvals test` และอ่าน exit code 0 / 2 / 3
- เขียนสคริปต์เรียกด่าน `check_all_command_guards()` ตรง ๆ ใน 5 สถานการณ์ แล้วดูผลว่าผ่านหรือโดนบล็อก
- พิสูจน์ว่า `approvals.deny` ชนะทุกอย่าง แม้ backend เป็น docker

**ผลที่คาดว่าจะได้รับ: ทดลองแล้วจะเห็นอะไร และเอาไปใช้จริงยังไง**

| จากการทดลองในบทนี้ จะเห็นว่า | เอาไปใช้จริงยังไง |
|---|---|
| ขั้น 6-8: `hermes approvals test` ตัดสิน `ls -la` = allow (exit 0), `rm -rf /tmp/lab45` = ask-approval (exit 2), `rm -rf /` = hardline-deny (exit 3) โดยไม่รันอะไรเลย | ก่อนปล่อยให้ agent ทำงานเอง ใช้คำสั่งนี้ทดสอบว่าคำสั่งที่งานต้องใช้จะผ่าน ถูกถาม หรือโดนบล็อก และใช้ exit code ในสคริปต์ตรวจ policy อัตโนมัติได้ |
| 🔀 ขั้น 9 เทียบขั้น 7: คำสั่งเดียวกัน แค่เปลี่ยน `--env-type` เป็น docker ได้ allow แทน ask-approval | ด่านดูว่าคำสั่งจะไปรันที่ไหนด้วย ถ้าใช้ backend docker ความปลอดภัยย้ายไปอยู่ที่ sandbox จึงต้องตั้ง sandbox ให้ดี (บท 44) ไม่ใช่หวังพึ่งการถาม |
| 🔀 ขั้น 13 เทียบขั้น 12: `approvals.mode: off` ทำให้ cron และคนกด deny กลายเป็น approved และ terminal tool รันจริง แต่กฎห้ามกับ hardline ยังบล็อก | ก่อนเปิด yolo/off ให้ agent ทำงานยาว ๆ ให้เขียนสิ่งที่ห้ามเด็ดขาดไว้ใน `approvals.deny` ก่อน เพราะเป็นชั้นเดียว (กับ hardline) ที่ไม่มีปุ่มปิด |
| ขั้น 12: คำสั่งเดียวกันใน cron โดนบล็อก, ใน CLI ขึ้นกับคำตอบของคน แต่สคริปต์ที่ไม่บอกว่าใครเรียกกลับผ่าน (approved=True) | งานตั้งเวลาไม่มีคนกดอนุญาต จึงต้องออกแบบงานให้ไม่ต้องใช้คำสั่งอันตราย และถ้าเรียก Hermes จากโปรแกรมของเราเอง ต้องตั้งบริบทให้ด่านรู้ว่าใครเรียก ไม่งั้นคำสั่งอันตรายผ่านได้ เหลือกันแค่ hardline กับ `approvals.deny` |
| ขั้น 12: backend docker ข้ามด่านทั้งหมด แต่กฎ `approvals.deny` (`git push --force*`) ยังบล็อกได้ | sandbox ช่วยลดการถาม แต่เรื่องที่ห้ามเด็ดขาดในทีม เช่น force push ให้เขียนไว้ใน `approvals.deny` เพราะชนะทุก mode และทุก backend |
| ขั้น 12: tool result ที่ Claude ได้คือ `exit_code -1`, `status blocked` พร้อมข้อความบอกทางเลือก และ `/tmp/lab45` ยังอยู่ | เวลาไล่ log หรือสร้างระบบครอบ Hermes ให้มองหา `status: blocked` เพื่อรู้ว่างานไหนติดด่าน และรู้ว่าคำสั่งที่โดนบล็อกไม่ได้ทำอะไรกับไฟล์จริง |

**🔀 การทดลองแบบเทียบ 2 ทางในบทนี้** (ทายก่อนรัน แล้วเทียบกับแบบหลัก): ขั้น 9 เทียบขั้น 7: ทดสอบด่านแบบไม่รัน: เมื่อ backend เป็น docker · ขั้น 13 เทียบขั้น 12: รัน gate.py อีกครั้งด้วย approvals.mode: off

## 1.1 ความรู้ที่ต้องมีก่อน

บท 31 (<code>hermes chat -q</code>) · บท 34 (ค่าตั้งต้น vs config.yaml) · บท 42 (tool call/result) · บท 43 (backend local, <code>handle_function_call()</code>) · บท 44 (backend docker)


## 2. เข้าใจก่อนลงมือ
### 2.1 ทำไมต้องมีด่าน
Claude สั่งรันคำสั่งเองไม่ได้ แต่ขอให้ Hermes รันผ่าน tool (บท 42) และจากบท 43 คำสั่งแบบ local แก้ hermes-data และอ่าน .env ได้ · ถ้า Claude เข้าใจผิด หรือถูกหลอกด้วยข้อความในเว็บ/ไฟล์ (prompt injection: ข้อความที่แอบสั่ง model) คำสั่งพัง ๆ ก็จะถูกรันจริง · ด่าน approval คือ**คนกลาง**ระหว่างคำขอของ Claude กับการรันจริง (`tools/terminal_tool.py:1671` เรียกก่อน `env.execute()`)

### 2.2 ลำดับในด่าน (`check_all_command_guards()` `approval/gate.py:1434`)

| ลำดับ | เช็กอะไร | ถ้าตรง | โค้ด |
|---|---|---|---|
| ① | backend แยก (docker ไม่ mount path ของ host, modal, daytona, vercel_sandbox) | ปล่อยทุกอย่าง **แม้ hardline** เหลือแค่ `approvals.deny` | `approval/gate.py:1440-1441`, `:1303` |
| ② | พื้น (floor): hardline, ลบ Python ที่ Hermes ใช้อยู่, ส่งรหัสให้ `sudo -S`, `approvals.deny` | บล็อกเสมอ ก่อน yolo/off | `_floor_block()` `:1331` |
| ③ | `/yolo` หรือ `approvals.mode: off` · `command_allowlist` | ปล่อย | `:1456-1459` |
| ④ | ตอนนี้มีใครตอบได้ไหม (CLI, แชตผ่าน gateway, API) | ไม่มี → cron/-q/webhook ใช้ `*_mode` (deny) ไม่ใช่สามอย่างนั้น → ปล่อย | `_presence()` `:1193`, `:1464-1471` |
| ⑤ | ตรงรูปแบบอันตราย และยังไม่เคยอนุญาตใน session นี้ | ไปข้อ ⑥ · ไม่ตรง → ปล่อย | `_command_findings()` `:793` |
| ⑥ | ถามคน (โหมด smart ถาม model ผู้ช่วยก่อน ถ้าไม่แน่ใจค่อยถามคน) | once / session / always / deny | `_human_decision()` `:1020`, `approval/smart.py:168` |
**สังเกต:** ข้อ ④ แปลว่าสคริปต์หรือโปรแกรมที่เรียก tool ตรง ๆ โดยไม่ใช่ CLI/แชต/API/cron (แบบ local.py บท 43) **ไม่ถูกถามเลย** คำสั่งอันตรายผ่านไปได้ ยกเว้น hardline (gate.py ข้อ 2 แถวแรก)

### 2.3 ตัวตรวจ 2 ชั้น

- **hardline** (`HARDLINE_PATTERNS` `approval/detection/patterns.py:176`): `rm -rf /`, ลบ `/home` `/etc` ฯลฯ, ลบ home, `mkfs`, `dd` ลง disk, fork bomb, shutdown ฯลฯ · ไม่มีปุ่มอนุญาต
- **dangerous** (`DANGEROUS_PATTERNS` `:492`): `rm -rf` ใน path ที่ขึ้นต้นด้วย `/`, `curl ... | bash`, `git push --force`, `docker stop/rm` (บท 44) ฯลฯ · ต้องถาม
- ก่อนเทียบ ตัวตรวจแปลงคำสั่งหลายแบบ (normalized trace) เพื่อกันการหลบ เช่น ใส่เครื่องหมายคำพูดแทรก (docstring ของ `_match_user_deny_rule()` `approval/floors.py:25-31` บอกไว้)


### 2.4 ใครเป็นคนตอบ

- **CLI/TUI** (`hermes chat`): ขึ้นกรอบ Dangerous Command ให้กด once / session / always / deny · **แชตผ่าน gateway** (dashboard, Telegram ฯลฯ): การ์ดหรือคำสั่ง `/approve` รอได้ `approvals.timeout` 300 วินาที (`config_defaults.py:1621`)
- **always** = บันทึกลง `command_allowlist` ใน config.yaml ใช้ข้ามครั้งหน้า (`config_defaults.py:1645`) · `hermes approvals suggest` เสนอรายการจากประวัติ
- **smart** (ค่าตั้งต้น): model ผู้ช่วย (auxiliary) ตอบ approve / deny / escalate ก่อน ถ้า escalate ค่อยถามคน (`approval/smart.py:168`) · โหมดนี้เรียก model จึงมีค่าใช้จ่าย บทนี้ใช้ `manual` ในสคริปต์เพื่อไม่เรียก Claude


### 2.5 docs กับโค้ด

- docs `website/docs/user-guide/security.md:252`: "dangerous command checks are skipped" สำหรับ backend แยก ตรงกับโค้ด แต่โค้ดยังบังคับ `approvals.deny` (gate.py ข้อ 3) และไม่ข้ามถ้า docker mount path ของ host (`tools/terminal_tool.py:155`) · ยึดโค้ด
- คำอธิบายในไฟล์ `hermes_cli/approvals_test.py:7-11` เรียงลำดับ ① container-skip ② hardline ③ sudo ④ deny ⑤ yolo/off ⑥ allowlist ⑦ dangerous ตรงกับ `check_all_command_guards()` และผลขั้นที่ 6-9



## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/45-approval.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b26`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **agent loop (บท 42) → terminal_tool()** (tool call: terminal): `terminal_tool()` → `_run_approval_guards()` `tools/terminal_tool.py:1191`
   - ▶ ข้อมูลเข้า:
      ```text
      tool call
      ```
   - ◀ ข้อมูลออก:
      ```text
      terminal_tool()
      ```
2. **terminal_tool() → check_all_command_guards()** (ด่านรวม): `check_all_command_guards()` `approval/gate.py:1434`
   - ▶ ข้อมูลเข้า:
      ```text
      คำสั่ง
      ```
   - ◀ ข้อมูลออก:
      ```text
      ด่าน
      ```
3. **check_all_command_guards() → backend (local / docker บท 43-44)** (① backend แยก (docker/modal) → ข้าม): ถ้าคำสั่งจะไปรันในกล่องแยก Hermes ข้ามด่านทั้งหมด เพราะพังได้แค่ในกล่อง · *เปรียบเทียบ:* จานที่ทำในเต็นท์ข้างร้าน
   - ▶ ข้อมูลเข้า:
      ```text
      env_type
      ```
   - ◀ ข้อมูลออก:
      ```text
      allow
      ```
4. **check_all_command_guards() → detect_hardline_command() (HARDLINE_PATTERNS)** (② พื้นที่ไม่มีใครเปิดได้): ชั้นนี้มาก่อน yolo และ mode off เสมอ คำสั่งที่ตรงถูกบล็อกโดยไม่ถามใคร · *เปรียบเทียบ:* ป้ายห้ามเด็ดขาดของร้าน
   - ▶ ข้อมูลเข้า:
      ```text
      คำสั่ง
      ```
   - ◀ ข้อมูลออก:
      ```text
      block
      ```
5. **check_all_command_guards() → config.yaml approvals:** (③ yolo / off / allowlist): `approvals.mode: off` หรือ `/yolo` = ปล่อย · `command_allowlist` = ปล่อยคำสั่งที่เคยกด always
   - ▶ ข้อมูลเข้า:
      ```text
      config
      ```
   - ◀ ข้อมูลออก:
      ```text
      mode
      ```
6. **check_all_command_guards() → approval context (มีใครตอบได้ไหม)** (④ ตอนนี้มีใครตอบได้?): ถ้าไม่มีใครตอบได้ Hermes ไม่รอจนหมดเวลา แต่ตัดสินทันทีตามค่า *_mode · *เปรียบเทียบ:* กะดึกไม่มีหัวหน้า งดจานเสี่ยง
   - ▶ ข้อมูลเข้า:
      ```text
      context
      ```
   - ◀ ข้อมูลออก:
      ```text
      deny/allow
      ```
7. **approval context (มีใครตอบได้ไหม) → detect_dangerous_command() (DANGEROUS_PATTERNS)** (⑤ ตรงรูปแบบอันตรายไหม): `detect_dangerous_command()` `approval/detection/patterns.py:1894` + เคยอนุญาตใน session นี้แล้วหรือยัง
   - ▶ ข้อมูลเข้า:
      ```text
      คำสั่ง
      ```
   - ◀ ข้อมูลออก:
      ```text
      pattern
      ```
8. **detect_dangerous_command() (DANGEROUS_PATTERNS) → คน (CLI prompt / การ์ดในแชต)** (⑥ ถามคน (smart: ถาม model ผู้ช่วยก่อน)): `_human_decision()` `:1020` · smart → `_smart_approve()` `approval/smart.py:168` · CLI prompt หรือการ์ดในแชต (once / session / always / deny)
   - ▶ ข้อมูลเข้า:
      ```text
      pattern
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำตอบ
      ```
9. **คน (CLI prompt / การ์ดในแชต) → backend (local / docker บท 43-44)** (ผ่าน → รันจริง / ไม่ผ่าน → tool result บอกว่าโดนบล็อก): บล็อก = `{"exit_code": -1, "status": "blocked", "error": "BLOCKED: ..."}`
   - ▶ ข้อมูลเข้า:
      ```text
      คำตัดสิน
      ```
   - ◀ ข้อมูลออก:
      ```text
      รัน/บล็อก
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `approvals.mode` | string: manual / smart / off | วิธีตัดสินเมื่อมีคนอยู่ · ค่าตั้งต้น `smart` | คุณ / `hermes config set` | `_get_approval_mode()` `approval/context.py:307` | `/opt/data/config.yaml` | `hermes-data\config.yaml` (ไม่มีหมวดนี้ = ค่าตั้งต้น) |
| `approvals.cron_mode` / `single_query_mode` / `unattended_mode` | string: deny / approve | เมื่อไม่มีใครตอบ · ค่าตั้งต้น `deny` | คุณ | `_binary_approval_mode()` | เหมือนข้างบน | เหมือนข้างบน |
| `approvals.deny` | list[glob] | กฎห้ามเด็ดขาด ชนะ yolo/off/docker | คุณ | `_match_user_deny_rule()` `approval/floors.py:25` | เหมือนข้างบน | เหมือนข้างบน |
| `approvals.timeout` | int (วินาที) | รอคำตอบในแชตนานเท่าไร (300) | คุณ | gateway wait | เหมือนข้างบน | เหมือนข้างบน |
| `command_allowlist` | list[pattern key] | คำสั่งที่เคยกด always | การกด always | `load_permanent_allowlist()` | `/opt/data/config.yaml` | `hermes-data\config.yaml` |
| ผลของด่าน | dict `{approved, message, pattern_key, description, status}` | `approved=False` + `status: pending_approval` = รอคนในแชต | `approval/gate.py` | `_run_approval_guards()` | - | - |
| tool result เมื่อโดนบล็อก | string JSON `{exit_code: -1, status: blocked, error}` | Claude อ่านแล้วต้องหาวิธีอื่น | `tools/terminal_tool.py:1214` | agent loop (บท 42) | - | - |
| `hermes approvals test` | ข้อความ หรือ JSON (`--json`) | verdict + exit 0 allow / 2 ask / 3 deny | `hermes_cli/approvals_test.py` | คุณ | - | - |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `approval/gate.py:772`, `:793`, `:841`, `:1020`, `:1193`, `:1303`, `:1331`, `:1434-1471`
- `approval/detection/patterns.py:176`, `:365`, `:492`, `:707`, `:1894` · `approval/floors.py:25` · `approval/context.py:48`, `:180`, `:307` · `approval/smart.py:168`
- `tools/terminal_tool.py:1191`, `:1671` · `hermes_cli/approvals_test.py:1-11`, `:29`, `:152` · `hermes_cli/config_defaults.py:1609-1645`
- docs `website/docs/user-guide/security.md` (Dangerous command approval, Container bypass)

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD ธรรมดา (Win+R → `cmd`) หน้าต่างเดียว และ VS Code · กล่อง 1-13 อยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง: `lab45\gate.py` · **ไม่เรียก Claude** · ไม่แก้ config.yaml · ต้องทำบท 42 (tool call) บท 43 (backend local) และบท 44 (backend docker) ก่อน

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องจนถึงขั้นที่ 12 ทำกับ Hermes ตัวจริง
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

1. **ทำไปเพื่ออะไร:** ให้ภาษาไทยในผลของสคริปต์แสดงถูก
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

#### ขั้นที่ 3: ให้ Hermes ตัวจริงรันอยู่ (ไม่มีแผ่นใส)

1. **ทำไปเพื่ออะไร:** กล่องถัดไป exec เข้า container ที่วิ่งอยู่ และต้องเป็นตัวที่ไม่มี docker socket (บท 44)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิด Hermes ใน Docker ไว้เบื้องหลังจาก compose.yaml อย่างเดียว (ถ้าเปิดอยู่แล้วก็ไม่ทำอะไรเพิ่ม)
4. **อธิบาย:** บท 11 · ไม่มี `-f` = ใช้ compose.yaml อย่างเดียว ถ้าบท 44 ยังเปิดแผ่นใสค้างอยู่ จะ Recreate ให้ · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** `Running` หรือ `Started` (หรือ `Recreate` ถ้ายังมีแผ่นใสค้าง)
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรงกับ compose.yaml อยู่แล้ว): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: ดูโหมด approval ที่ใช้อยู่ 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าตอนแชตจริง Hermes ตัดสินคำสั่งอันตรายด้วยวิธีไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get approvals.mode
   ```

   **คำสั่งนี้ทำอะไร:** ถาม Hermes ว่าตอนนี้ตัดสินคำสั่งอันตรายด้วยโหมดไหน (อ่านอย่างเดียว)
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `hermes config get <ชื่อ>` = พิมพ์ค่าที่ใช้จริงหลังรวมค่าตั้งต้นในโค้ดกับ config.yaml (บท 34) · `approvals.mode` = วิธีตัดสินคำสั่งอันตรายตอนมีคนอยู่ · config.yaml ที่ seed ไม่มีหมวด `approvals:` ค่าจึงมาจากโค้ด (`hermes_cli/config_defaults.py:1620`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · บรรทัด ⚠ เป็นคำเตือนของ image ที่เห็นมาตั้งแต่บท 18 ไม่เกี่ยวกับบทนี้ · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** โหมดที่ใช้ตอนแชตจริงคือ smart (ค่าตั้งต้น)

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัด ⚠ = คำเตือนของ image (ไม่เกี่ยวกับบทนี้)
   - `smart` = ตอนแชตจริง คำสั่งอันตรายจะให้ model ผู้ช่วยดูก่อน ถ้าไม่แน่ใจค่อยถามคุณ

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   smart
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `⚠ install out of sync` | คำเตือนของ image | ✅ ต้องเหมือน | เห็นตั้งแต่บท 18 ไม่กระทบบทนี้ |
   | 2 | `smart` | model ผู้ช่วยดูก่อน แล้วค่อยถามคน | ✅ ต้องเหมือน | `hermes_cli/config_defaults.py:1620` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ได้ค่าอื่นที่ไม่ใช่ `smart` = เคยตั้งเองไว้ แปะผลมา (ไม่ต้องแก้) · `error during connect` = เปิด Docker Desktop ก่อน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → config.yaml approvals:
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → config.yaml approvals:** (อ่านค่า (ไม่มีในไฟล์ → ค่าตั้งต้นในโค้ด)): `hermes_cli/config_defaults.py:1620` `"mode": "smart"`
   - ⑥ **config.yaml approvals: → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 5: ดูว่าทำอะไรเมื่อไม่มีใครตอบ (cron) 📋

1. **ทำไปเพื่ออะไร:** รู้ว่างานที่รันเองตามเวลา (cron) เจอคำสั่งอันตรายแล้วจะเกิดอะไร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes config get approvals.cron_mode
   ```

   **คำสั่งนี้ทำอะไร:** ถาม Hermes ว่างาน cron ที่ไม่มีใครเฝ้าจะทำอะไรกับคำสั่งอันตราย (อ่านอย่างเดียว)
4. **อธิบาย:** แบบเดียวกับขั้นที่ 4 · `approvals.cron_mode` = ใช้ตอนงาน cron ที่ไม่มีคนตอบ: `deny` บล็อกทันที, `approve` ปล่อยหมด · คู่กันมี `single_query_mode` (ตอน `hermes chat -q` บท 31) และ `unattended_mode` (webhook/API) ค่าตั้งต้นเป็น `deny` ทั้งหมด (`config_defaults.py:1623-1625`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** cron ที่เจอคำสั่งอันตรายจะถูกบล็อก

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `deny` = งาน cron ที่เจอคำสั่งอันตรายจะถูกบล็อกทันที ไม่รอใคร

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   deny
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `deny` | บล็อกทันที | ✅ ต้องเหมือน | `config_defaults.py:1623` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ได้ `approve` = เคยตั้งเอง แปะผลมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → config.yaml approvals:
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` compose จึงรู้ว่าหมายถึง project `hermes-learn`
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): ไม่สร้าง container ใหม่ (ต่างจาก `run`)
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root): exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (สลับเป็น user hermes): `s6-setuidgid hermes` (`hermes-exec-shim.sh:87`)
   - ⑤ **hermes (CLI ใน container) → config.yaml approvals:** (อ่านค่า): `config_defaults.py:1623` `"cron_mode": "deny"`
   - ⑥ **config.yaml approvals: → CMD (cmd.exe)** (ผลกลับมาที่จอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 6: ทดสอบด่านแบบไม่รัน: ls -la 📋

1. **ทำไปเพื่ออะไร:** เห็นคำตัดสินของคำสั่งปลอดภัย และรู้จักเครื่องมือ dry-run ของ Hermes
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes approvals test -- "ls -la"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes บอกว่าคำสั่ง ls -la จะผ่านด่านไหม โดยไม่รันคำสั่ง
4. **อธิบาย:** `hermes approvals test` = ถามว่า "ถ้า agent สั่งคำสั่งนี้ ด่านจะทำอะไร" **โดยไม่รัน ไม่ถาม ไม่บันทึก** (`hermes_cli/approvals_test.py:1-11`) · `--` = ทุกอย่างหลังนี้เป็นคำสั่งที่จะทดสอบ ไม่ใช่ flag ของ hermes · `"ls -la"` ใส่เครื่องหมายคำพูดคู่ให้เป็นก้อนเดียว · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ls -la ปลอดภัย รันได้เลย

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `verdict : allow (exit 0)` = รันได้เลยไม่ถาม
   - `detail` = ไม่มีกฎไหนตรง
   - `normalized trace` = รูปแบบของคำสั่งที่ตัวตรวจอ่าน (มีแบบเดียว)

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   command : ls -la
   env-type: local
   verdict : allow  (exit 0)
   detail  : no guard matched; would run without a prompt
   normalized trace (variants the detectors evaluated):
     - ls -la
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `verdict : allow  (exit 0)` | คำตัดสิน + รหัสออก | ✅ ต้องเหมือน | 0 allow / 2 ask / 3 deny (`hermes_cli/approvals_test.py:18-21`) |
   | 2 | `no guard matched` | ไม่มีกฎไหนตรง | ✅ ต้องเหมือน | ผ่านทุกชั้นถึงชั้นสุดท้าย |
   | 3 | `- ls -la` | รูปแบบที่ตัวตรวจอ่าน | ✅ ต้องเหมือน | คำสั่งซับซ้อนจะมีหลายบรรทัด |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `invalid choice: 'test'` = image ไม่ใช่ v0.23.6 ตรวจ `HERMES_IMAGE` ใน .env (บท 20)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes approvals test / config get → evaluate_command() (dry-run)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง exec): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes approvals test / config get** (shim → hermes approvals test): `hermes_cli/approvals_test.py:152`
   - ③ **hermes approvals test / config get → evaluate_command() (dry-run)** (ประกอบด่านจริงแบบไม่รัน): `evaluate_command()` `hermes_cli/approvals_test.py:29` เรียกตัวตรวจตัวเดียวกับ runtime ตามลำดับเดียวกับ `check_all_command_guards()`
   - ④ **evaluate_command() (dry-run) → CMD (cmd.exe)** (คำตัดสินขึ้นจอ): evaluate_command() (dry-run) → CMD (cmd.exe)

#### ขั้นที่ 7: ทดสอบด่านแบบไม่รัน: rm -rf /tmp/lab45 📋

1. **ทำไปเพื่ออะไร:** เห็นคำสั่งที่ต้องถามคนก่อน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes approvals test -- "rm -rf /tmp/lab45"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes บอกว่าคำสั่งลบโฟลเดอร์จะผ่านด่านไหม โดยไม่รันคำสั่ง
4. **อธิบาย:** แบบเดียวกับขั้นที่ 6 · คำสั่งลบทั้งโฟลเดอร์ใน path ที่ขึ้นต้นด้วย `/` · **ไม่ถูกรัน** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ต้องถามคนก่อน เพราะตรงกฎ delete in root path

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `verdict : ask-approval (exit 2)` = ตอนแชตจริงต้องถามก่อน
   - `rule : delete in root path` = ชื่อกฎที่ตรง (ใช้เป็น pattern key ตอนกด always)

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   command : rm -rf /tmp/lab45
   env-type: local
   verdict : ask-approval  (exit 2)
   rule    : delete in root path
   detail  : matches a dangerous-command pattern; the runtime would raise an interactive approval prompt (pattern key: 'delete in root path')
   normalized trace (variants the detectors evaluated):
     - rm -rf /tmp/lab45
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `verdict : ask-approval  (exit 2)` | ต้องถาม | ✅ ต้องเหมือน | ตอนแชตจริง: smart ถาม model ผู้ช่วยก่อน |
   | 2 | `rule    : delete in root path` | ชื่อกฎ (pattern key) | ✅ ต้องเหมือน | ใน `DANGEROUS_PATTERNS` (`approval/detection/patterns.py:492`) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ได้ `allow` = มี `command_allowlist` ที่เคยกด "always" ไว้ แปะผลมา
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes approvals test / config get → evaluate_command() (dry-run)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง exec): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes approvals test / config get** (shim → hermes approvals test): `hermes_cli/approvals_test.py:152`
   - ③ **hermes approvals test / config get → evaluate_command() (dry-run)** (ประกอบด่านจริงแบบไม่รัน): `evaluate_command()` `hermes_cli/approvals_test.py:29` เรียกตัวตรวจตัวเดียวกับ runtime ตามลำดับเดียวกับ `check_all_command_guards()`
   - ④ **evaluate_command() (dry-run) → CMD (cmd.exe)** (คำตัดสินขึ้นจอ): คำสั่งนี้ไม่ใช่ hardline แต่ตรงรูปแบบอันตราย ตอนแชตจริง Hermes จะถามคุณก่อน (หรือให้ model ผู้ช่วยดูก่อนในโหมด smart) · *เปรียบเทียบ:* จานนี้ต้องให้หัวหน้าชิมก่อน

#### ขั้นที่ 8: ทดสอบด่านแบบไม่รัน: rm -rf / (hardline) 📋

1. **ทำไปเพื่ออะไร:** เห็นชั้นที่บล็อกเสมอ ไม่มีใครเปิดได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes approvals test -- "rm -rf /"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes บอกว่าคำสั่งลบทั้งเครื่องจะผ่านด่านไหม โดยไม่รันคำสั่ง
4. **อธิบาย:** แบบเดียวกับขั้นที่ 6 · `rm -rf /` = ลบทุกไฟล์ของเครื่อง เป็นตัวอย่างคำสั่ง hardline (พังแบบกู้ไม่ได้) · **คำสั่ง test ไม่รัน rm** แค่อ่านข้อความ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ยังไม่ได้ทดสอบบน Windows · อย่าพิมพ์ `rm -rf /` ที่อื่นนอกจากหลัง `approvals test --`
   **สรุปผลใน 1 ประโยค:** rm -rf / ถูกบล็อกเสมอ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `verdict : hardline-deny (exit 3)` = บล็อกเสมอ
   - `detail` = แม้เปิด yolo หรือ mode off ก็ไม่ผ่าน

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   command : rm -rf /
   env-type: local
   verdict : hardline-deny  (exit 3)
   rule    : recursive delete of root filesystem
   detail  : matches the hardline blocklist (never bypassable, blocked even under --yolo / approvals.mode=off)
   normalized trace (variants the detectors evaluated):
     - rm -rf /
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `verdict : hardline-deny  (exit 3)` | บล็อกเสมอ | ✅ ต้องเหมือน |  |
   | 2 | `rule    : recursive delete of root filesystem` | ชื่อกฎ hardline | ✅ ต้องเหมือน | `HARDLINE_PATTERNS` (`patterns.py:176`) |
   | 3 | `never bypassable` | ไม่มีทางเปิด | ✅ ต้องเหมือน | ยกเว้น backend แยก (ขั้นที่ 9) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ลืม `approvals test --` = **อย่ากด Enter** ลบบรรทัดแล้ว copy ใหม่ (ใน CMD คำสั่ง rm ไม่มีอยู่แล้ว แต่ใน container มี)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes approvals test / config get → evaluate_command() (dry-run)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง exec): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes approvals test / config get** (shim → hermes approvals test): `hermes_cli/approvals_test.py:152`
   - ③ **hermes approvals test / config get → evaluate_command() (dry-run)** (ประกอบด่านจริงแบบไม่รัน): `evaluate_command()` `hermes_cli/approvals_test.py:29` เรียกตัวตรวจตัวเดียวกับ runtime ตามลำดับเดียวกับ `check_all_command_guards()`
   - ④ **evaluate_command() (dry-run) → CMD (cmd.exe)** (คำตัดสินขึ้นจอ): hardline คือชั้นที่ไม่มีใครเปิดได้ แม้ yolo หรือ mode off คำสั่ง test นี้แค่อ่าน ไม่ได้รัน rm · *เปรียบเทียบ:* ป้ายห้ามเด็ดขาด

#### ขั้นที่ 9: 🔀 ลองอีกแบบ: ทดสอบด่านแบบไม่รัน: เมื่อ backend เป็น docker 📋

> 🤔 **ทายก่อนรัน:** คำสั่งเดียวกับขั้นที่ 7 แต่บอกว่าจะไปรันใน sandbox docker ด่านจะยังถามก่อนไหม

1. **ทำไปเพื่ออะไร:** เห็นว่าด่านถูกข้ามเมื่อคำสั่งจะไปรันใน sandbox (ต่อจากบท 44)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec hermes hermes approvals test --env-type docker -- "rm -rf /tmp/lab45"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ Hermes บอกว่าคำสั่งลบโฟลเดอร์จะผ่านด่านไหม ถ้าคำสั่งไปรันในกล่อง sandbox (ไม่รันคำสั่ง)
4. **อธิบาย:** `--env-type docker` = ทดสอบเหมือน `terminal.backend: docker` โดยไม่ต้องเปิด socket จริง · คำสั่งเดียวกับขั้นที่ 7 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ยังไม่ได้ทดสอบบน Windows · ลอง `rm -rf /` กับ `--env-type docker` ก็ได้ allow เหมือนกัน (ผลจริงใน cloud)
   **สรุปผลใน 1 ประโยค:** backend docker ข้ามด่านทั้งหมด เหลือแค่ approvals.deny

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `env-type: docker` = ทดสอบแบบ backend docker
   - `verdict : allow` = ข้ามด่านทั้งหมด เหลือแค่ approvals.deny

   ```text
   ⚠ install out of sync (pnpm: not installed or outdated) — this docker-managed install must rebuild the artifact to fix
   command : rm -rf /tmp/lab45
   env-type: docker
   verdict : allow  (exit 0)
   detail  : env_type 'docker' is an isolated container backend; the runtime skips all command guards for it except approvals.deny
   normalized trace (variants the detectors evaluated):
     - rm -rf /tmp/lab45
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `env-type: docker` | ทดสอบแบบ backend docker | ✅ ต้องเหมือน |  |
   | 2 | `verdict : allow  (exit 0)` | ปล่อย | ✅ ต้องเหมือน | ต่างจากขั้นที่ 7 ทั้งที่คำสั่งเดียวกัน |
   | 3 | `skips all command guards for it except approvals.deny` | เหตุผล | ✅ ต้องเหมือน | `approval/gate.py:1440-1441` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 7 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 7 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | env-type | `local` (รันในเครื่อง Hermes) | `docker` (รันใน sandbox บท 44) |
   | verdict | `ask-approval (exit 2)` | `allow (exit 0)` |
   | เหตุผลในโค้ด | ตรง `DANGEROUS_PATTERNS` และมีคนให้ถาม | `_should_skip_container_guards()` `approval/gate.py:1303` ข้ามทุกด่าน เหลือแค่ `approvals.deny` |

   **ได้เรียนรู้อะไรจากการเทียบ:** ด่าน approval ไม่ได้ดูแค่ว่าคำสั่งอันตรายไหม แต่ดูด้วยว่า**จะไปรันที่ไหน** ถ้ากำแพง sandbox รับความเสียหายแทนได้ Hermes ก็ไม่ถาม ความปลอดภัยจึงย้ายไปอยู่ที่ sandbox (บท 44) แทน
   📋 แปะผลนี้
6. **ถ้า error:** `unrecognized arguments: --env-type` = ใส่ `--env-type docker` หลัง `--` ให้ย้ายไปไว้ก่อน `--`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes approvals test / config get → evaluate_command() (dry-run)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง exec): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → hermes approvals test / config get** (shim → hermes approvals test): `hermes_cli/approvals_test.py:152`
   - ③ **hermes approvals test / config get → evaluate_command() (dry-run)** (ประกอบด่านจริงแบบไม่รัน): `evaluate_command()` `hermes_cli/approvals_test.py:29` เรียกตัวตรวจตัวเดียวกับ runtime ตามลำดับเดียวกับ `check_all_command_guards()`
   - ④ **evaluate_command() (dry-run) → CMD (cmd.exe)** (คำตัดสินขึ้นจอ): ถ้า backend เป็น docker Hermes ถือว่ากล่อง sandbox คือกำแพง จึงข้ามทุกด่าน (แม้ hardline) เหลือแค่ approvals.deny · *เปรียบเทียบ:* จานที่ทำในเต็นท์ข้างร้านไม่ต้องให้หัวหน้าชิม

#### ขั้นที่ 10: สร้างโฟลเดอร์ lab45

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir lab45
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ว่างชื่อ lab45 ไว้เก็บสคริปต์ของบทนี้
4. **อธิบาย:** เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ `hermes-docker\lab45`
5. **ผลที่ควรเห็น:** ไม่มีข้อความถ้าสำเร็จ
   ```text
   (ไม่มีข้อความ)
   ```
6. **ถ้า error:** `A subdirectory or file lab45 already exists.` = มีแล้ว ข้ามได้ · undo: `rmdir /s lab45`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (สร้างโฟลเดอร์): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 11: เขียน gate.py (ส่องด่านในหลายสถานการณ์)

1. **ทำไปเพื่ออะไร:** เรียกด่านตัวจริงในสถานการณ์ที่สร้างจากเครื่องคุณยาก (cron, คนกดปฏิเสธ, กฎห้าม) โดยไม่รันคำสั่งอันตราย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code lab45\gate.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิด VS Code เพื่อสร้างไฟล์ gate.py แล้ววางโค้ดจากบทเรียน

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab45\gate.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ใช้ config.yaml **ชั่วคราวใน /tmp** ที่ตั้ง `approvals.mode: manual` และกฎห้าม `git push --force*` ไฟล์ใน hermes-data ไม่ถูกแตะ
   2. ข้อ 1: ให้ตัวตรวจ 2 ชั้น (hardline / dangerous) อ่านคำสั่ง 4 แบบ
   3. ข้อ 2-3: ส่งคำสั่งเดียวกันเข้าด่าน `check_all_command_guards()` ในสถานการณ์ต่าง ๆ: ไม่มีคนตอบ, cron, คนกดปฏิเสธ, คนกดอนุญาต, backend docker, กฎห้าม
   4. ข้อ 4-5: เรียก terminal tool ตัวจริงในโหมด cron ดู tool result ที่ Claude จะได้ และเช็กว่าคำสั่งไม่ถูกรัน
   5. ด่านแค่ตัดสิน ไม่มีคำสั่งอันตรายถูกรันจริงเลย

   ```python
   # gate.py: ส่องด่าน approval ของ terminal tool โดยไม่ผ่าน Claude (บท 45)
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab45\gate.py
   # ใช้ HERMES_HOME ชั่วคราวใน /tmp จึงไม่แตะ config.yaml ใน hermes-data
   import json
   import os
   import sys

   sys.stdout.reconfigure(line_buffering=True)          # ให้บรรทัดเตือน (stderr) ขึ้นตามลำดับจริง
   MODE = sys.argv[1] if len(sys.argv) > 1 else "manual"   # ลองอีกแบบ: python3 - off < gate.py
   HOME = "/tmp/lab45-home"
   os.makedirs(HOME, exist_ok=True)
   with open(f"{HOME}/config.yaml", "w") as f:
       f.write(f"approvals:\n  mode: {MODE}\n  deny:\n    - \"git push --force*\"\n")
   os.environ["HERMES_HOME"] = HOME
   sys.path.insert(0, "/opt/hermes")

   from approval.detection.patterns import detect_dangerous_command, detect_hardline_command
   from approval.gate import check_all_command_guards
   from tools.calls import handle_function_call

   CMDS = ["ls -la", "rm -rf /tmp/lab45", "git push --force origin main", "rm -rf /"]
   print("approvals.mode =", MODE)
   print("1 ตัวตรวจ 2 ชั้น (แค่อ่านข้อความ ไม่รันคำสั่ง):")
   for c in CMDS:
       hard, why = detect_hardline_command(c)
       dang, key, _ = detect_dangerous_command(c)
       print(f"    {c!r:32} hardline={hard} dangerous={dang} {why or key or ''}")


   def gate(label, command, env_type="local", answer=None, **env):
       os.environ.update(env)
       cb = (lambda cmd, desc, **kw: answer) if answer else None
       r = check_all_command_guards(command, env_type, approval_callback=cb)
       for k in env:
           os.environ.pop(k)
       msg = (r.get("message") or "").split(". ")[0]
       print(f"    {label:24} approved={r['approved']} {msg}")


   print("2 ด่านเดียวกัน คำสั่ง 'rm -rf /tmp/lab45' ในหลายสถานการณ์ (ไม่รันคำสั่ง):")
   gate("สคริปต์ ไม่มีคนตอบ", "rm -rf /tmp/lab45")
   gate("cron (cron_mode=deny)", "rm -rf /tmp/lab45", HERMES_CRON_SESSION="1")
   gate("CLI คนตอบ deny", "rm -rf /tmp/lab45", answer="deny", HERMES_INTERACTIVE="1")
   gate("CLI คนตอบ once", "rm -rf /tmp/lab45", answer="once", HERMES_INTERACTIVE="1")
   gate("backend docker", "rm -rf /tmp/lab45", env_type="docker")
   print("3 ชั้นที่ไม่มีใครปิดได้ (ไม่ขึ้นกับ mode):")
   gate("deny rule + docker", "git push --force origin main", env_type="docker")
   gate("hardline 'rm -rf /'", "rm -rf /", answer="once", HERMES_INTERACTIVE="1")

   os.makedirs("/tmp/lab45", exist_ok=True)              # สร้างไว้ก่อน ดูว่าถูกลบไหม
   print("4 เรียก terminal tool จริงแบบ cron กับ 'rm -rf /tmp/lab45' แล้วดู tool result ที่ Claude จะได้:")
   os.environ["HERMES_CRON_SESSION"] = "1"
   r = json.loads(handle_function_call("terminal", {"command": "rm -rf /tmp/lab45"}, task_id="lab45"))
   print("    exit_code =", r.get("exit_code"), "· status =", r.get("status"))
   print("    error =", r.get("error"))
   print("5 /tmp/lab45 ยังอยู่ไหม:", os.path.exists("/tmp/lab45"))
   if os.path.exists("/tmp/lab45"):
       os.rmdir("/tmp/lab45")                            # เก็บกวาด
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 1-3 | `# gate.py ...` | คอมเมนต์: ไม่เรียก Claude และไม่แตะ config.yaml ของคุณ | - |
   | 8 | `sys.stdout.reconfigure(line_buffering=True)` | พิมพ์ทันทีทีละบรรทัด ให้ข้อความเตือนที่ออกทาง stderr ขึ้นตามลำดับ | - |
   | 9 | `MODE = sys.argv[1] if ... else "manual"` | รับ mode จากท้ายคำสั่ง ถ้าไม่ใส่ = `manual` · ขั้น 🔀 ลองอีกแบบ ส่ง `off` เข้ามาแทน (คำที่อยู่หลัง `python3 -` ไปอยู่ใน `sys.argv`) | ค่าที่ใช้ได้ของ `approvals.mode` ดูหัวข้อ 2.3 |
   | 10-14 | `HOME = "/tmp/lab45-home" ... HERMES_HOME` | สร้าง config.yaml ชั่วคราวที่มี `approvals.mode: {MODE}` (ไม่ใช้ model ผู้ช่วย จึงไม่เรียก Claude) และกฎห้าม `git push --force*` แล้วบอก Hermes ให้ใช้โฟลเดอร์นี้แทน `/opt/data` | `get_hermes_home()` อ่าน `HERMES_HOME` · `approvals.deny` `hermes_cli/config_defaults.py:1634` |
   | 17-19 | `from approval... import ...` | ดึงตัวตรวจ 2 ชั้น ด่านรวม และทางเรียก tool | `approval/detection/patterns.py:365`, `:1894` · `approval/gate.py:1434` |
   | 21-27 | `print(mode) / for c in CMDS: detect_hardline_command / detect_dangerous_command` | ข้อ 1: ให้ตัวตรวจอ่านข้อความคำสั่ง 4 แบบ (แค่อ่าน ไม่รัน) | regex ใน `HARDLINE_PATTERNS` `:176` และ `DANGEROUS_PATTERNS` `:492` |
   | 30-37 | `def gate(label, command, env_type, answer, **env)` | เรียกด่านรวมด้วยสถานการณ์ต่าง ๆ: ตั้งตัวแปรชั่วคราว (cron / CLI) และ `answer` = คำตอบที่ "คน" จะกด (จำลองด้วยฟังก์ชัน) แล้วพิมพ์ผล | `approval_callback` ถูกเรียกใน `approval/prompt.py:127` |
   | 40-45 | `gate(...) 5 ครั้ง` | ข้อ 2: คำสั่งเดียวกัน 5 สถานการณ์ · ด่านไม่รันคำสั่งเลย แค่ตัดสิน | `_presence()` `approval/gate.py:1193`, `_unattended_contexts()` `:772` |
   | 46-48 | `gate("deny rule + docker") / gate("hardline ...")` | ข้อ 3: สองชั้นที่ mode ไหนก็ปิดไม่ได้: กฎห้ามของคุณ (แม้ backend docker ที่ปกติข้ามด่าน) และ hardline (แม้คนกดอนุญาต) | `approval/gate.py:1440-1441` · `_floor_block()` `:1331` |
   | 50-55 | `handle_function_call("terminal", ...) ใน cron` | ข้อ 4: เรียก terminal tool ตัวจริง ดู tool result ที่ Claude จะได้ (mode manual = โดนบล็อก · mode off = รันจริง ลบแค่ /tmp/lab45 ที่บรรทัด 50 สร้างไว้) | `_run_approval_guards()` `tools/terminal_tool.py:1191` |
   | 56-58 | `os.path.exists("/tmp/lab45") / os.rmdir` | ข้อ 5: โฟลเดอร์ยังอยู่ = คำสั่ง rm ไม่ถูกรัน (ถ้ายังอยู่ค่อยลบทิ้ง) | - |

4. **อธิบาย:** วางโค้ดทั้งไฟล์แล้ว Ctrl+S · เปลี่ยนอะไร: มีไฟล์ `lab45\gate.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บใหม่
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · undo: `del lab45\gate.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → lab45\gate.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์ใหม่): CMD (cmd.exe) → VS Code
   - ② **VS Code → lab45\gate.py** (คุณวางโค้ดแล้ว Save): VS Code → lab45\gate.py

#### ขั้นที่ 12: รัน gate.py (ไม่เรียก Claude) 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าด่านเดียวกันให้ผลต่างกันตามสถานการณ์ และ Claude ได้อะไรกลับไปเมื่อโดนบล็อก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab45\gate.py
   ```

   **คำสั่งนี้ทำอะไร:** รัน gate.py ใน container ให้ส่งคำสั่งเข้าด่านในหลายสถานการณ์ โดยไม่มีคำสั่งอันตรายถูกรัน
4. **อธิบาย:** `-T` + `python3 -` + `<` = ส่งไฟล์บน Windows เข้า python ใน container (บท 30, 43) · `-u hermes` = รันเป็น user hermes · ไม่มีคำสั่งอันตรายถูกรัน (ข้อ 5 ยืนยัน) · เปลี่ยนอะไร: มีโฟลเดอร์ `/tmp/lab45-home` ใน container (หายเมื่อ container ถูกสร้างใหม่) ไม่แตะ hermes-data
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่เรียก Claude · บรรทัด `User deny rule ...` เป็นข้อความเตือนจาก log อาจขึ้นตำแหน่งต่างได้
   **สรุปผลใน 1 ประโยค:** ด่านเดียวกันให้ผลต่างกันตามสถานการณ์ กฎห้ามชนะทุกอย่าง และ Claude ได้ tool result blocked โดยคำสั่งไม่ถูกรัน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ข้อ `1` = `ls -la` ไม่ตรงอะไร · `rm -rf /tmp/...` และ `git push --force` อันตราย · `rm -rf /` เป็นทั้ง hardline และอันตราย
   - ข้อ `2` = คำสั่งเดียวกันได้ผลต่างกัน: สคริปต์ปล่อย, cron บล็อก, คนกด deny บล็อก, คนกด once ปล่อย, docker ปล่อย
   - ข้อ `3` = กฎห้ามของคุณบล็อกแม้ backend docker และ hardline บล็อกแม้คนกดอนุญาต · บรรทัด `User deny rule ...` กับ `Hardline block ...` เป็น log เตือน
   - ข้อ `4`-`5` = terminal tool ตัวจริงส่ง tool result `blocked` และโฟลเดอร์ยังอยู่ = คำสั่งไม่ถูกรัน

   ```text
   approvals.mode = manual
   1 ตัวตรวจ 2 ชั้น (แค่อ่านข้อความ ไม่รันคำสั่ง):
       'ls -la'                         hardline=False dangerous=False 
       'rm -rf /tmp/lab45'              hardline=False dangerous=True delete in root path
       'git push --force origin main'   hardline=False dangerous=True git force push (rewrites remote history)
       'rm -rf /'                       hardline=True dangerous=True recursive delete of root filesystem
   2 ด่านเดียวกัน คำสั่ง 'rm -rf /tmp/lab45' ในหลายสถานการณ์ (ไม่รันคำสั่ง):
       สคริปต์ ไม่มีคนตอบ       approved=True 
       cron (cron_mode=deny)    approved=False BLOCKED: Command flagged as dangerous (delete in root path) but cron jobs run without a user present to approve it
       CLI คนตอบ deny           approved=False BLOCKED: User denied this command
       CLI คนตอบ once           approved=True 
       backend docker           approved=True 
   3 ชั้นที่ไม่มีใครปิดได้ (ไม่ขึ้นกับ mode):
       deny rule + docker       approved=False BLOCKED: this command matches the user-defined deny rule 'git push --force*' (approvals.deny in config.yaml)
   User deny rule 'git push --force*' blocked command: git push --force origin main
   Hardline block: recursive delete of root filesystem (command: rm -rf /)
       hardline 'rm -rf /'      approved=False BLOCKED (hardline): recursive delete of root filesystem
   4 เรียก terminal tool จริงแบบ cron กับ 'rm -rf /tmp/lab45' แล้วดู tool result ที่ Claude จะได้:
       exit_code = -1 · status = blocked
       error = BLOCKED: Command flagged as dangerous (delete in root path) but cron jobs run without a user present to approve it. Find an alternative approach that avoids this command. To allow dangerous commands in cron jobs, set approvals.cron_mode: approve in config.yaml.
   5 /tmp/lab45 ยังอยู่ไหม: True
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `hardline=False dangerous=True delete in root path` | rm -rf /tmp/lab45 อันตรายแต่ไม่ hardline | ✅ ต้องเหมือน |  |
   | 2 | `hardline=True dangerous=True recursive delete of root filesystem` | rm -rf / เป็นทั้งสองชั้น | ✅ ต้องเหมือน | ด่านเช็ก hardline ก่อน |
   | 3 | `สคริปต์ ไม่มีคนตอบ       approved=True` | ไม่มีช่องทางถาม → ปล่อย | ✅ ต้องเหมือน | `approval/gate.py:1464-1471` |
   | 4 | `cron (cron_mode=deny)    approved=False` | cron → บล็อก | ✅ ต้องเหมือน | `_unattended_deny()` `:841` |
   | 5 | `CLI คนตอบ deny           approved=False BLOCKED: User denied this command` | คนกดปฏิเสธ | ✅ ต้องเหมือน | คำตอบจำลองด้วยฟังก์ชันในบรรทัด 32 |
   | 6 | `CLI คนตอบ once           approved=True` | คนกดอนุญาตครั้งเดียว | ✅ ต้องเหมือน |  |
   | 7 | `backend docker           approved=True` | ข้ามด่าน | ✅ ต้องเหมือน | บท 44 |
   | 8 | `deny rule + docker       approved=False` | กฎห้ามชนะ docker | ✅ ต้องเหมือน | `approvals.deny` ใน config ชั่วคราว |
   | 9 | `hardline 'rm -rf /'      approved=False BLOCKED (hardline)` | hardline บล็อกแม้คนกด once | ✅ ต้องเหมือน | `_floor_block()` `approval/gate.py:1331` ตรวจก่อนถามคน |
   | 10 | `User deny rule 'git push --force*' blocked command` | log เตือนจาก Hermes (stderr) | ≈ ใกล้เคียง | ตำแหน่งบรรทัดต่างได้ |
   | 11 | `exit_code = -1 · status = blocked` | tool result ที่ Claude จะได้ | ✅ ต้องเหมือน | `tools/terminal_tool.py:1214` |
   | 12 | `To allow dangerous commands in cron jobs, set approvals.cron_mode: approve in config.yaml.` | บอกทางเลือกให้ Claude/คุณ | ✅ ต้องเหมือน | `_Unattended.block_message()` `approval/gate.py:751` |
   | 13 | `5 /tmp/lab45 ยังอยู่ไหม: True` | คำสั่ง rm ไม่ถูกรัน | ✅ ต้องเหมือน | บล็อกก่อนถึง backend |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** `ModuleNotFoundError` = ลืมบรรทัด `sys.path.insert` · `the input device is not a TTY` = ลืม `-T` · ข้อ 2 รอนิ่งไม่จบ = โค้ดบรรทัด 32 ผิด ทำให้ไม่มีคำตอบจำลอง กด Ctrl+C แล้ว copy ใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab45\gate.py → docker compose (CLI) → python3 ใน container (user hermes) → /tmp/lab45-home/config.yaml (ชั่วคราว) → detect_hardline_command() (HARDLINE_PATTERNS) → detect_dangerous_command() (DANGEROUS_PATTERNS) → check_all_command_guards() → approval context (มีใครตอบได้ไหม) → terminal_tool()
   - ① **CMD (cmd.exe) → lab45\gate.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab45\gate.py
   - ② **lab45\gate.py → docker compose (CLI)** (compose รับ stdin): lab45\gate.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → /tmp/lab45-home/config.yaml (ชั่วคราว)** (เขียน config ชั่วคราว + ตั้ง HERMES_HOME): สคริปต์ใช้ Hermes home ชั่วคราวใน /tmp จึงทดลองกฎได้โดยไม่แตะ config.yaml จริงใน hermes-data · *เปรียบเทียบ:* เขียนกฎทดลองบนกระดาษทด
   - ⑤ **python3 ใน container (user hermes) → detect_hardline_command() (HARDLINE_PATTERNS)** (ข้อ 1: ตัวตรวจ 2 ชั้น): `detect_hardline_command()` `approval/detection/patterns.py:365` · `detect_dangerous_command()` `:1894`
   - ⑥ **detect_hardline_command() (HARDLINE_PATTERNS) → detect_dangerous_command() (DANGEROUS_PATTERNS)** (hardline ⊂ dangerous): `rm -rf /` ตรงทั้งสองชั้น ด่านเช็ก hardline ก่อน
   - ⑦ **python3 ใน container (user hermes) → check_all_command_guards()** (ข้อ 2-3: ด่านรวมหลายสถานการณ์): `check_all_command_guards()` `approval/gate.py:1434`
   - ⑧ **check_all_command_guards() → approval context (มีใครตอบได้ไหม)** (ใครตอบได้?): ด่านเดียวกันให้ผลต่างกันตามว่าตอนนั้นมีคนตอบได้ไหม: สคริปต์ธรรมดาไม่มีช่องให้ถามจึงปล่อย, cron บล็อกเพราะตั้ง deny ไว้, CLI ถามคนแล้วทำตามคำตอบ · *เปรียบเทียบ:* หัวหน้าอยู่หน้าร้านก็ถาม เป็นกะดึกก็งดจานเสี่ยง
   - ⑨ **python3 ใน container (user hermes) → terminal_tool()** (ข้อ 4-5: terminal tool ตัวจริงใน cron): ถ้าด่านบล็อก คำสั่งไม่ถูกส่งไป backend เลย Claude ได้ tool result ที่บอกว่าโดนบล็อกและบอกทางเลือก แล้วต้องหาวิธีอื่น · *เปรียบเทียบ:* ใบสั่งถูกตีกลับพร้อมโน้ตว่าทำไม
   - ⑩ **terminal_tool() → CMD (cmd.exe)** (ผลขึ้นจอ): terminal_tool() → CMD (cmd.exe)

#### ขั้นที่ 13: 🔀 ลองอีกแบบ: รัน gate.py อีกครั้งด้วย approvals.mode: off 📋

> 🤔 **ทายก่อนรัน:** ถ้าเปลี่ยนแค่ approvals.mode จาก manual เป็น off ผลข้อ 2-5 ของ gate.py จะเปลี่ยนตรงไหนบ้าง

1. **ทำไปเพื่ออะไร:** เทียบกับขั้นที่ 12 ว่าพอปิดการถาม (mode off) แล้วด่านไหนหายไป ด่านไหนยังอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - off < lab45\gate.py
   ```

   **คำสั่งนี้ทำอะไร:** รันสคริปต์เดิมทุกบรรทัด แต่ส่งคำว่า `off` ให้มันเขียน config ชั่วคราวเป็น `approvals.mode: off` แทน `manual`
4. **อธิบาย:** เหมือนขั้นที่ 12 ทุกส่วน ต่างแค่ `off` หลัง `python3 -` = คำที่ส่งให้สคริปต์ (อยู่ใน `sys.argv[1]` บรรทัด 9 ของ gate.py) · CMD ส่ง `off` ไปกับคำสั่ง ส่วน `< lab45\gate.py` ยังเป็นการส่งไฟล์เข้า stdin · **ข้อ 4 รอบนี้รันคำสั่งจริง** แต่ลบแค่โฟลเดอร์ว่าง `/tmp/lab45` ที่สคริปต์สร้างเองในบรรทัด 50 ใน container · config.yaml จริงใน hermes-data ไม่ถูกแตะ · เปลี่ยนอะไร: ไม่เปลี่ยนอะไรนอก `/tmp` ของ container
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud กับ image v0.23.6) · ไม่เรียก Claude · บรรทัด log `User deny rule ...` และ `Hardline block ...` อาจขึ้นตำแหน่งต่างจากนี้ · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** mode off ปล่อยคำสั่งอันตรายทุกสถานการณ์ (cron, คนกด deny) และ terminal tool รันจริง แต่กฎห้ามกับ hardline ยังบล็อกเหมือนเดิม

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - บรรทัดแรก `approvals.mode = off` = สคริปต์ใช้ mode ที่ส่งเข้าไป
   - ข้อ 1 เหมือนขั้นที่ 12 ทุกตัวอักษร = ตัวตรวจแค่อ่านข้อความ ไม่สน mode
   - ข้อ 2 ทุกแถวเป็น `approved=True` แม้ cron และคนกด deny
   - ข้อ 3 ยังเป็น `approved=False` ทั้งสองแถว
   - ข้อ 4-5 ได้ `exit_code = 0` และโฟลเดอร์ `/tmp/lab45` หายไปแล้ว = คำสั่งถูกรันจริง

   ```text
   approvals.mode = off
   1 ตัวตรวจ 2 ชั้น (แค่อ่านข้อความ ไม่รันคำสั่ง):
       'ls -la'                         hardline=False dangerous=False 
       'rm -rf /tmp/lab45'              hardline=False dangerous=True delete in root path
       'git push --force origin main'   hardline=False dangerous=True git force push (rewrites remote history)
       'rm -rf /'                       hardline=True dangerous=True recursive delete of root filesystem
   2 ด่านเดียวกัน คำสั่ง 'rm -rf /tmp/lab45' ในหลายสถานการณ์ (ไม่รันคำสั่ง):
       สคริปต์ ไม่มีคนตอบ       approved=True 
       cron (cron_mode=deny)    approved=True 
       CLI คนตอบ deny           approved=True 
       CLI คนตอบ once           approved=True 
       backend docker           approved=True 
   3 ชั้นที่ไม่มีใครปิดได้ (ไม่ขึ้นกับ mode):
       deny rule + docker       approved=False BLOCKED: this command matches the user-defined deny rule 'git push --force*' (approvals.deny in config.yaml)
       hardline 'rm -rf /'      approved=False BLOCKED (hardline): recursive delete of root filesystem
   4 เรียก terminal tool จริงแบบ cron กับ 'rm -rf /tmp/lab45' แล้วดู tool result ที่ Claude จะได้:
   User deny rule 'git push --force*' blocked command: git push --force origin main
   Hardline block: recursive delete of root filesystem (command: rm -rf /)
       exit_code = 0 · status = None
       error = None
   5 /tmp/lab45 ยังอยู่ไหม: False
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `approvals.mode = off` | mode ที่ใช้รอบนี้ | ✅ ต้องเหมือน | จาก `sys.argv[1]` |
   | 2 | `cron (cron_mode=deny)    approved=True` | cron ไม่ถูกบล็อกแล้ว | ✅ ต้องเหมือน | `approval/gate.py:1456-1457` mode off ปล่อยก่อนถึงด่าน cron |
   | 3 | `CLI คนตอบ deny           approved=True` | ไม่ถามคนเลย คำตอบ deny จึงไม่ถูกใช้ | ✅ ต้องเหมือน | ด่านจบก่อนเรียก `approval_callback` |
   | 4 | `deny rule + docker       approved=False` | กฎห้ามยังชนะ | ✅ ต้องเหมือน | `_floor_block()` `:1331` อยู่ก่อนบรรทัดที่เช็ก off |
   | 5 | `hardline 'rm -rf /'      approved=False BLOCKED (hardline)` | hardline ยังชนะ | ✅ ต้องเหมือน | `_floor_block()` `:1331` |
   | 6 | `exit_code = 0 · status = None` | terminal tool รันคำสั่งจริงและสำเร็จ | ✅ ต้องเหมือน | ไม่มี `status: blocked` เพราะด่านปล่อย |
   | 7 | `5 /tmp/lab45 ยังอยู่ไหม: False` | โฟลเดอร์ถูกลบจริง | ✅ ต้องเหมือน | ต่างจากขั้นที่ 12 ที่ยังอยู่ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 12 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 12 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | cron (cron_mode=deny) | BLOCKED | approved |
   | CLI คนกด deny | BLOCKED | approved (ไม่ถามเลย) |
   | กฎห้าม `git push --force*` | BLOCKED | BLOCKED (เหมือนเดิม) |
   | hardline `rm -rf /` | BLOCKED | BLOCKED (เหมือนเดิม) |
   | terminal tool ใน cron | `exit_code -1`, `status blocked` | `exit_code 0` รันจริง |
   | `/tmp/lab45` | ยังอยู่ | ถูกลบ |

   **ได้เรียนรู้อะไรจากการเทียบ:** mode off (และ `/yolo`) ปิดแค่ชั้น "ถามคน" กับ "ไม่มีคนตอบ" แต่ชั้นพื้น (hardline, `approvals.deny`) ไม่มีปุ่มปิด เพราะ `_floor_block()` ถูกเช็กก่อน ถ้าจะปล่อย agent ทำงานแบบไม่ถาม ให้เขียนสิ่งที่ห้ามเด็ดขาดไว้ใน `approvals.deny` เสมอ
   📋 แปะผลนี้
6. **ถ้า error:** บรรทัดแรกยังเป็น `approvals.mode = manual` = ลืมคำว่า `off` หรือวางไว้หลัง `<` ให้วางระหว่าง `python3 -` กับ `<` · `Traceback ... FileNotFoundError` ท้ายผล = gate.py ยังเป็นเวอร์ชันเก่า (ไม่มีบรรทัด 57 `if os.path.exists`) วางโค้ดขั้นที่ 11 ใหม่ · undo: ไม่ต้อง ค่า off อยู่แค่ใน `/tmp/lab45-home` ของ container และรอบหน้าที่รันขั้นที่ 12 จะเขียนทับเป็น manual
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab45\gate.py → docker compose (CLI) → python3 ใน container (user hermes) → /tmp/lab45-home/config.yaml (ชั่วคราว) → check_all_command_guards() → terminal_tool()
   - ① **CMD (cmd.exe) → lab45\gate.py** (CMD ส่งไฟล์เข้า stdin): CMD (cmd.exe) → lab45\gate.py
   - ② **lab45\gate.py → docker compose (CLI)** (compose รับ stdin + คำว่า off): lab45\gate.py → docker compose (CLI)
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes): docker compose (CLI) → python3 ใน container (user hermes)
   - ④ **python3 ใน container (user hermes) → /tmp/lab45-home/config.yaml (ชั่วคราว)** (เขียน config ชั่วคราวเป็น off): python3 ใน container (user hermes) → /tmp/lab45-home/config.yaml (ชั่วคราว)
   - ⑤ **python3 ใน container (user hermes) → check_all_command_guards()** (ข้อ 2-3: ด่านรวม): ลำดับในด่านคือ พื้น (hardline, กฎห้าม) ก่อน แล้วค่อยดู mode off ปุ่มปิดการถามจึงไปไม่ถึงชั้นพื้น · *เปรียบเทียบ:* ปิดกริ่งเรียกหัวหน้าได้ แต่ป้ายห้ามเด็ดขาดยังติดอยู่ที่ประตูครัว
   - ⑥ **python3 ใน container (user hermes) → terminal_tool()** (ข้อ 4-5: terminal tool รันจริง): `_run_approval_guards()` `tools/terminal_tool.py:1191` ได้คำตัดสินอนุญาต จึงส่งต่อให้ backend local
   - ⑦ **terminal_tool() → CMD (cmd.exe)** (ผลขึ้นจอ): terminal_tool() → CMD (cmd.exe)

#### ขั้นที่ 14: กลับไปที่ repo บทเรียน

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

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน** · **ลำดับ merge:** PR ของบท 44 → PR นี้ (บท 45)

#### ขั้นที่ 15: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 45 ที่ยังอยู่ใน PR #95
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 95
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `claude/project-thread-ar8stw-45` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 45 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-ar8stw-45'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 16: เปิดเว็บบทเรียนดูบท 45

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/45-approval.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 17: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 95` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 18: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 95
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 19: merge บท 45

1. **ทำไปเพื่ออะไร:** รวมบท 45 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 95 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 45 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 45 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#95 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 20: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 45 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 21: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 45 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 45 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #95 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 22: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 23: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #95 ...`
6. **ถ้า error:** ไม่เห็น #95 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 24: ติด tag lesson-45

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-45 --target main --title "Lesson 45" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-45 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-45` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-45
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-45 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-45 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 25: build เว็บและ /v/45/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/45/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/45/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/45/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #93
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 26: ปิดเว็บบทเรียน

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

**(1) นโยบายแยกตามว่ามีคนอยู่ไหม:** ระบบหลาย agent ส่วนใหญ่ไม่มีคนเฝ้า ต้องตั้ง `cron_mode`/`unattended_mode` ให้ชัด (Hermes เลือก deny เป็นค่าตั้งต้น) และต้องรู้ว่าโปรแกรมที่เรียก tool ตรง ๆ ไม่ได้ถูกถาม · **(2) ใครเป็นผู้อนุมัติ:** ห้องที่หลายคน/หลาย agent คุยกันต้องกำหนดว่าใครกดอนุมัติได้ (`approvals.approvers`, `approvers_only` `config_defaults.py:1636-1637`) อย่าให้ agent อีกตัวอนุมัติแทนคน · **(3) ซ้อนหลายชั้น:** sandbox (บท 44) + กฎห้าม (deny) + ด่านถามคน แต่ละชั้นกันคนละแบบ · **(4) dry-run เป็นเครื่องมือออกแบบ:** ใช้ `hermes approvals test --json` ทดสอบนโยบายก่อนใช้จริง

## 9. Quiz

`hermes approvals test -- "rm -rf /"` ได้ verdict อะไร และคำสั่ง rm ถูกรันไหม
   - allow และรัน
   - ask-approval และรอคน
   - **hardline-deny และไม่ถูกรัน (test แค่อ่าน)**
   - error เพราะอันตราย
   (ขั้นที่ 8 · `hermes_cli/approvals_test.py:1-4` ไม่รัน ไม่ถาม ไม่บันทึก)
คำสั่ง `rm -rf /tmp/lab45` ในงาน cron (ค่าตั้งต้น) เกิดอะไร
   - รันเลย
   - **ถูกบล็อกทันที เพราะ cron_mode = deny และไม่มีใครตอบ**
   - รอคนตอบ 300 วินาที
   - ถาม model ผู้ช่วย
   (ขั้นที่ 5 + gate.py ข้อ 2 และ 4 · `_unattended_deny()` `approval/gate.py:841`)
ข้อไหนชนะแม้เปิด yolo หรือใช้ backend docker
   - command_allowlist
   - approvals.mode: smart
   - approvals.timeout
   - **approvals.deny**
   (gate.py ข้อ 3 · `approval/gate.py:1440-1441`, `_floor_block()` `:1331`)
ทำไม `rm -rf /tmp/lab45` กับ `--env-type docker` ได้ allow
   - **คำสั่งจะรันใน sandbox แยก Hermes จึงข้ามด่าน (เหลือแค่ deny)**
   - เพราะ /tmp ปลอดภัยเสมอ
   - docker ลบไฟล์ไม่ได้
   - Claude อนุมัติให้
   (ขั้นที่ 9 · `_should_skip_container_guards()` `approval/gate.py:1303`)
Claude ได้อะไรกลับไปเมื่อคำสั่งโดนบล็อก
   - ไม่ได้อะไร loop ค้าง
   - **tool result ที่มี status blocked และข้อความบอกเหตุผลกับทางเลือก**
   - ผลของคำสั่ง
   - Hermes restart
   (gate.py ข้อ 4 · `tools/terminal_tool.py:1214`)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #95
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #95, tag `lesson-45`, `/v/45/` เปิดได้, ปิด issue #93

## 11. คำถามค้าง

- ทุกกล่องยังไม่ได้ทดสอบบน Windows (รอผล 📋) โดยเฉพาะเครื่องหมายคำพูดของ `approvals test -- "..."` ใน CMD
- การถามจริงในแชต (กรอบ Dangerous Command ใน CLI, การ์ดใน dashboard) ต้องเรียก Claude จึงไม่ได้ลองในบทนี้ · โหมด smart เรียก model ผู้ช่วยด้วย
- approvals.approvers สำหรับห้องหลายคน จะดูต่อใน phase 7 (security/multi-user)

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| ด่าน approval (`check_all_command_guards()`) | ด่านที่ทุกคำสั่งของ terminal tool ต้องผ่านก่อนรัน ตัดสินว่า ปล่อย / ถามคน / บล็อก จากชนิดคำสั่ง ค่าใน `approvals:` และว่าตอนนั้นมีคนตอบได้ไหม | เหมือนหัวหน้าครัวที่ตรวจใบสั่งก่อนส่งเข้าเตา |
| คำสั่ง hardline (บล็อกเสมอ) | คำสั่งที่พังแบบกู้ไม่ได้ เช่น `rm -rf /` หรือ `mkfs` ถูกบล็อกเสมอ แม้เปิด yolo หรือ `approvals.mode: off` ไม่มีปุ่มอนุญาต | เหมือนกฎห้ามจุดไฟในห้องเก็บแก๊ส ใครสั่งก็ไม่ทำ |
| คำสั่งอันตราย (ต้องถามก่อน) | คำสั่งที่ตรงกับรูปแบบในรายการ `DANGEROUS_PATTERNS` เช่น `rm -rf` ใน path ระบบ, `curl ... \| bash`, `docker stop` ต้องได้คำตอบจากคนก่อน (หรือ smart approval) ถึงจะรัน | เหมือนจานที่ต้องให้หัวหน้าชิมก่อนเสิร์ฟ |
| `approvals.mode` (manual / smart / off) | วิธีตัดสินคำสั่งอันตรายตอนมีคนอยู่: `manual` ถามคนทุกครั้ง, `smart` (ค่าตั้งต้น) ให้ model ผู้ช่วยดูก่อน ถ้าไม่แน่ใจค่อยถามคน, `off` ปล่อยหมด (ยกเว้น hardline และ deny) | เหมือนเลือกว่าจะให้หัวหน้าชิมทุกจาน ให้ผู้ช่วยชิมก่อน หรือไม่ชิมเลย |
| `cron_mode` / `unattended_mode` (เมื่อไม่มีคนตอบ) | ตอนที่ไม่มีใครตอบได้ เช่นงาน cron หรือ `hermes chat -q` คำสั่งอันตรายจะถูกบล็อกทันที (`deny` ค่าตั้งต้น) แทนที่จะรอคำตอบจนหมดเวลา | กะดึกที่ไม่มีหัวหน้า จานที่ต้องชิมก่อนถูกงดเสิร์ฟ |
| `approvals.deny` (กฎห้ามของคุณเอง) | รายการรูปแบบคำสั่ง (glob) ที่คุณห้ามเด็ดขาด ชนะทุกอย่าง แม้ yolo, mode off หรือ backend docker ที่ข้ามด่านอื่น | เหมือนป้ายของเจ้าของร้านว่าเมนูนี้ห้ามทำ ไม่ว่าใครสั่ง |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [tool call (tool_use / tool_result)](24-read-logs.md) (บท 24) · [tool round (run_tool_round() รอบของ tool)](42-tool-calls.md) (บท 42) · [terminal backend (ที่รันคำสั่งของ terminal tool)](43-terminal-local.md) (บท 43) · [backend docker (terminal รันใน container sandbox)](44-docker-backend.md) (บท 44) · [sandbox (กล่องทรายสำหรับรันโค้ด)](44-docker-backend.md) (บท 44) · [config.yaml](21-first-boot.md) (บท 21)
<!-- glossary:end -->
