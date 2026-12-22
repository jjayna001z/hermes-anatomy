# บท 53: cron

- Phase 5: State · บทที่ 4 · anatomy: `cron` · shell: [CMD] (Hermes ทำงานใน container ผ่าน `docker compose exec`) · [Container] ไม่ต้องเข้า
- issue #112 · PR #113 · หน้าเว็บ `site/lessons/53-cron.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b`

> ผลตัวอย่างเป็นผลจริงจาก cloud (2026-12-22) กับ image v0.23.6 · **cloud ไม่มี API key จริง จึงใช้ mock server แทน Claude**: ตารางงาน executions.db ไฟล์ผล และ log เป็นของจริง แต่คำตอบและตัวเลข token เป็นของ mock
> **เรียก Claude จริง 3 ครั้ง** · ท้ายบทแปะ `diff.md`, `tokens.md`, `score.md` ในข้อความเดียว · **ยังไม่ได้ทดสอบบน Windows**
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** 1 รอบของ cron เดินแบบนี้: **นาฬิกาใน gateway** ตื่นทุก 60 วินาที → เปิด**สมุดนัด** (jobs.json) หางานที่ถึงเวลา → จองรอบใน**สมุดลงเวลา** (executions.db) → รัน**สคริปต์**ก่อน → ถ้าเป็นงาน no-agent ข้อความที่พิมพ์คือผลเลย · ถ้าเป็น**ตัวเฝ้า** เทียบกับครั้งก่อน: เหมือนเดิม = จบ ไม่เสีย token, ต่าง = ปลุก **Claude** พร้อม skill และ diff → เก็บ**ไฟล์ผล** → จด log → คุณดูตาราง token แล้วให้คะแนน

เส้นทางย่อ: นาฬิกา → jobs.json → executions.db → สคริปต์ → ตัวเฝ้า → Claude → output → ตาราง token

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · ภาพเปรียบเทียบเดียวกับบท 27: **🍜 ร้านอาหาร** ตอนไม่มีลูกค้า · นาฬิกาปลุกในร้าน (ticker) · สมุดนัดติดผนัง (jobs.json) · สมุดลงเวลาพนักงาน (executions.db) · เครื่องชั่งของในตู้เย็น (สคริปต์) · ยามที่เทียบตัวเลขกับเมื่อวาน (ตัวเฝ้า) · หัวหน้าเชฟที่ถูกโทรปลุกเฉพาะตอนของขาด (Claude) · แฟ้มรายงาน (output) · บิลค่าโทรปลุก (ตาราง token)

1. **สถานี 1 · นาฬิกาตื่น:** ticker เป็น thread ใน gateway ตื่นทุก 60 วินาที · ปิด container = ไม่มีใครปลุก · *ร้านอาหาร:* นาฬิกาปลุกในร้าน
2. **สถานี 2 · เปิดสมุดนัด:** หางานที่ <code>next_run_at</code> มาถึงแล้ว · ถ้าเลยเวลามานานเพราะปิดเครื่อง จะยุบเป็นรอบชดเชยรอบเดียว · *ร้านอาหาร:* ดูกระดาษนัดบนผนัง
3. **สถานี 3 · จองรอบ:** เขียนแถวใหม่ก่อนเริ่ม จึงมีหลักฐานแม้รอบนั้นพัง · source บอกว่านาฬิกาหรือคุณเป็นคนสั่ง · *ร้านอาหาร:* พนักงานตอกบัตรก่อนเริ่มงาน
4. **สถานี 4 · รันสคริปต์ก่อน:** งาน no-agent จบตรงนี้: พิมพ์อะไรผลก็คือสิ่งนั้น ไม่พิมพ์ = เงียบ · *ร้านอาหาร:* เครื่องชั่งบอกตัวเลข ไม่ต้องถามเชฟ
5. **สถานี 5 · ตัวเฝ้าเทียบกับครั้งก่อน:** ข้อความเหมือนเดิมทุกตัวอักษร = จบรอบ ไม่ปลุก Claude · *ร้านอาหาร:* ยามดูว่าตัวเลขเหมือนเมื่อวานไหม
6. **สถานี 6 · เปลี่ยน จึงปลุก Claude:** Claude ได้ skill stock-brief ตารางเต็ม และ diff ว่าอะไรเปลี่ยน · *ร้านอาหาร:* โทรปลุกหัวหน้าเชฟพร้อมบอกว่าอะไรขาด
7. **สถานี 7 · เก็บผลเป็นไฟล์:** ทุกรอบได้ไฟล์ .md 1 ไฟล์ แม้รอบที่เงียบ · *ร้านอาหาร:* แฟ้มรายงานของร้าน
8. **สถานี 8 · จด log:** เริ่ม จบ งดปลุก และนัดที่พลาด ดูย้อนหลังได้ใน agent.log · *ร้านอาหาร:* กล้องวงจรปิด
9. **สถานี 9 · ตาราง token + คะแนน:** เห็นว่ารอบไหนฟรี รอบไหนเสีย แล้วติ๊ก score.md · *ร้านอาหาร:* บิลค่าโทรปลุก

### สถานีทีละสถานี

1. **นาฬิกา**
   - โปรแกรมทำอะไร: อยู่ใน gateway ไม่ใช่โปรแกรมแยก · ตื่นทุก 60 วินาที
   - 🍜 ในร้านอาหาร: นาฬิกาปลุกในร้าน
   - เห็นได้ที่: ขั้นที่ 4 · โค้ด: `cron/scheduler_provider.py:480` · `cron/scheduler_tick.py:33`
   - ของที่ถืออยู่ในมือ:

   ```text
   hermes cron status
   ```
2. **jobs.json**
   - โปรแกรมทำอะไร: 1 งาน = ตาราง + วิธีทำ + เวลานัดถัดไป
   - 🍜 ในร้านอาหาร: สมุดนัดติดผนัง
   - เห็นได้ที่: ขั้นที่ 12, 17, 27-29 · โค้ด: `cron/jobs.py:1775` · `cron/jobs.py:2836`
   - ของที่ถืออยู่ในมือ:

   ```text
   every 1m · 0 8 * * 1-5 · 0 17 * * 5
   ```
3. **executions.db**
   - โปรแกรมทำอะไร: จดทุกรอบ: ใครสั่ง เริ่ม จบ สถานะ และนัดที่พลาด
   - 🍜 ในร้านอาหาร: สมุดลงเวลา
   - เห็นได้ที่: ขั้นที่ 13, 32 · โค้ด: `cron/executions.py:255`
   - ของที่ถืออยู่ในมือ:

   ```text
   missed → รอบชดเชย 1 รอบ
   ```
4. **สคริปต์**
   - โปรแกรมทำอะไร: ต้องอยู่ใน `hermes-data\scripts` · งาน no-agent ใช้ stdout เป็นผลเลย
   - 🍜 ในร้านอาหาร: เครื่องชั่ง
   - เห็นได้ที่: ขั้นที่ 10, 13, 25 · โค้ด: `cron/scheduler.py:1450`
   - ของที่ถืออยู่ในมือ:

   ```text
   ไม่พิมพ์อะไร = เงียบ
   ```
5. **ตัวเฝ้า**
   - โปรแกรมทำอะไร: ทำ hash จากผล เทียบกับครั้งก่อน · **ห้ามพิมพ์เวลา**
   - 🍜 ในร้านอาหาร: ยามที่จำตัวเลขเมื่อวาน
   - เห็นได้ที่: ขั้นที่ 16, 20-21 · โค้ด: `cron/monitor.py:155`
   - ของที่ถืออยู่ในมือ:

   ```text
   no_change
   ```
6. **Claude**
   - โปรแกรมทำอะไร: ได้คำแนะนำ cron + skill + ข้อมูล · ถามกลับไม่ได้ เพราะไม่มีคนนั่งตอบ
   - 🍜 ในร้านอาหาร: เชฟที่ถูกโทรปลุก
   - เห็นได้ที่: ขั้นที่ 18, 23-24 · โค้ด: `cron/scheduler_prompt.py:310`
   - ของที่ถืออยู่ในมือ:

   ```text
   สั่ง 17 = (10 x 2) - 3
   ```
7. **output**
   - โปรแกรมทำอะไร: 1 รอบ = 1 ไฟล์ .md · deliver local = ไม่ส่งเข้าแชต
   - 🍜 ในร้านอาหาร: แฟ้มรายงาน
   - เห็นได้ที่: ขั้นที่ 19, 21, 24 · โค้ด: `cron/jobs.py:3321`
   - ของที่ถืออยู่ในมือ:

   ```text
   cron\output\<job_id>\<วันเวลา>.md
   ```
8. **agent.log**
   - โปรแกรมทำอะไร: ยืนยันทุกเหตุการณ์ รวมถึงนัดที่พลาดตอนปิดเครื่อง
   - 🍜 ในร้านอาหาร: กล้องวงจรปิด
   - เห็นได้ที่: ขั้นที่ 34-36 · โค้ด: `cron/missed_runs.py:78`
   - ของที่ถืออยู่ในมือ:

   ```text
   missed its scheduled time
   ```
9. **ตาราง token**
   - โปรแกรมทำอะไร: ห้องที่ cron เปิดมี source = cron · งาน no-agent ไม่มีห้องเลย
   - 🍜 ในร้านอาหาร: บิลค่าโทรปลุก
   - เห็นได้ที่: ขั้นที่ 33, 42-44 · โค้ด: `cron/scheduler.py:62`
   - ของที่ถืออยู่ในมือ:

   ```text
   tokens.md
   ```

## 1. เป้าหมาย: บทนี้จะได้เรียนรู้อะไร

**เรื่องที่จะเข้าใจ**

- นาฬิกา cron อยู่ใน gateway ตื่นทุก 60 วินาที
- งานมี 3 แบบ: โปรแกรมล้วน, มีตัวเฝ้า, ปลุก Claude ทุกรอบ
- นัดที่พลาดถูกยุบเป็นรอบชดเชยรอบเดียว

**สิ่งที่จะลงมือทำเป็น**

- ตั้ง ดู สั่งรัน และลบงานด้วย `hermes cron`
- เขียนตัวเฝ้าที่ปลุก Claude เฉพาะตอนข้อมูลเปลี่ยน
- ตั้งงานด้วยภาษาคน แล้วตรวจว่าวันเวลาถูก
- อ่าน executions.db, ไฟล์ผล และ log เพื่อยืนยันว่ารันจริง

**ผลที่คาดว่าจะได้รับ: ทดลองแล้วจะเห็นอะไร และเอาไปใช้จริงยังไง**

| จากการทดลองในบทนี้ จะเห็นว่า | เอาไปใช้จริงยังไง |
|---|---|
| ขั้น 13: งานรันเองและเงียบ | ตั้งงานตรวจถี่ ๆ ได้โดยไม่รบกวนและไม่เสีย token |
| ขั้น 20 เทียบ 23: ไม่เปลี่ยน = 0 token, เปลี่ยน = Claude ได้ diff | ใช้กับการเฝ้าไฟล์ ราคา หรือสถานะระบบ |
| ขั้น 27: ภาษาคนกลายเป็น `0 17 * * 5` | ให้คนที่ไม่รู้จัก cron ตั้งงานเองได้ แต่ต้องตรวจ Next run |
| ขั้น 32: พลาดหลายนัด รันชดเชยรอบเดียว | วางแผนได้ว่างานไหนต้องอยู่บนเครื่องที่เปิดตลอด |

**🔀 การทดลองแบบเทียบ 2 ทางในบทนี้** (ทายก่อนรัน แล้วเทียบกับแบบหลัก): ขั้น 20 เทียบขั้น 18: รันซ้ำโดยสต๊อกไม่เปลี่ยน · ขั้น 32 เทียบขั้น 13: ดูสมุดลงเวลาหลังปิดเครื่อง

## 1.1 ความรู้ที่ต้องมีก่อน

บท 11 (compose up/stop), บท 30 (<code>python3 - &lt; ไฟล์</code>), บท 41 (Tool Search), บท 49 (--query-file, stream-json, เขตเวลา), บท 50 (state.db และ <code>lab50\answer.py</code> กล่องที่ 27), บท 52 (SKILL.md)


## 2. ก่อนลงมือ: cron ของ Hermes ทำงานยังไง
### 2.1 นาฬิกาอยู่ใน gateway
**cron** (ชื่อมาจากตัวตั้งเวลาของ Linux) ใน Hermes ไม่ใช่โปรแกรมแยก แต่เป็น thread ใน gateway: <a class="code-ref" data-path="cron/scheduler_provider.py" data-line="480" data-expect="class InProcessCronScheduler">`InProcessCronScheduler`</a> ตื่นทุก <a class="code-ref" data-path="cron/jobs.py" data-line="109" data-expect="TICKER_INTERVAL_SECONDS = 60">60 วินาที</a> แล้วเรียก <a class="code-ref" data-path="cron/scheduler_tick.py" data-line="33" data-expect="def tick(">`tick()`</a> ·
ผลที่ตามมา: ปิด container = ไม่มีงานรัน และนัดคลาดได้ไม่เกินราว 1 นาทีเพราะต้องรอรอบตื่น
### 2.2 งาน 3 แบบ เรียงจากถูกไปแพง
| แบบ | ใครทำงาน | เสีย token เมื่อไร | โค้ด |
|---|---|---|---|
| `--no-agent --script` | โปรแกรมของคุณอย่างเดียว ไม่พิมพ์อะไร = เงียบ | ไม่เสีย | <a class="code-ref" data-path="cron/scheduler.py" data-line="1450" data-expect="def _run_no_agent_job">cron/scheduler.py:1450</a> |
| `--monitor-script` + prompt/skill | โปรแกรมเฝ้าก่อน แล้วปลุก Claude เฉพาะเมื่อผลเปลี่ยน | เฉพาะรอบที่ข้อมูลเปลี่ยน | <a class="code-ref" data-path="cron/monitor.py" data-line="155" data-expect="def check_monitor">cron/monitor.py:155</a> |
| prompt/skill ธรรมดา | Claude ทุกรอบ | ทุกรอบ | <a class="code-ref" data-path="cron/scheduler_prompt.py" data-line="310" data-expect="def _build_job_prompt">cron/scheduler_prompt.py:310</a> |
### 2.3 ถ้าเครื่องปิดตอนถึงเวลานัด
เปิดมาแล้ว <a class="code-ref" data-path="cron/missed_runs.py" data-line="78" data-expect="def fast_forward_missed_recurring">`fast_forward_missed_recurring()`</a> ดูว่าช้าเกิน grace (เวลาที่ยอมให้ช้า) ไหม · grace = ครึ่งหนึ่งของรอบ แต่ไม่ต่ำกว่า 2 นาทีและไม่เกิน 2 ชั่วโมง (<a class="code-ref" data-path="cron/jobs.py" data-line="951" data-expect="def _compute_grace_seconds">cron/jobs.py:951</a>) ·
ถ้าเกิน Hermes ยุบทุกนัดที่พลาดเป็น**รอบชดเชย 1 รอบ** · ไม่อยากให้ชดเชย ตั้ง <a class="code-ref" data-path="hermes_cli/config_defaults.py" data-line="1743" data-expect=""catch_up_missed": True">`cron.catch_up_missed`</a> เป็น false
### 2.4 สิ่งที่ Claude ในงาน cron ทำไม่ได้
ไม่มีคนนั่งตอบ จึงถูกตัด tool ถามกลับ (clarify) และส่งข้อความเอง (messaging) และห้ามตั้งงาน cron ซ้อน เพื่อกันวนไม่รู้จบ (<a class="code-ref" data-path="cron/scheduler.py" data-line="419" data-expect="def _resolve_cron_disabled_toolsets">`_resolve_cron_disabled_toolsets()`</a>)


## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/53-cron.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b57`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

1. **cron ticker (thread ใน gateway) → hermes-data\cron\jobs.json** (① ตื่นทุก 60 วินาที ถามว่างานไหนถึงเวลา): `tick()` `cron/scheduler_tick.py:33` → `get_due_jobs()` `cron/jobs.py:2836`
   - ▶ ข้อมูลเข้า:
      ```text
      เวลาปัจจุบัน
      ```
   - ◀ ข้อมูลออก:
      ```text
      งานที่ถึงเวลา
      ```
2. **cron ticker (thread ใน gateway) → hermes-data\cron\executions.db** (② จองรอบในสมุดลงเวลา): `create_execution()` `cron/executions.py:255`
   - ▶ ข้อมูลเข้า:
      ```text
      งาน
      ```
   - ◀ ข้อมูลออก:
      ```text
      เลขรอบ
      ```
3. **cron ticker (thread ใน gateway) → run_job() (cron/scheduler.py)** (③ เรียก run_job()): `cron/scheduler.py:2434`
   - ▶ ข้อมูลเข้า:
      ```text
      งาน
      ```
   - ◀ ข้อมูลออก:
      ```text
      เริ่มรัน
      ```
4. **run_job() (cron/scheduler.py) → hermes-data\scripts\lab53_*.py** (④ รันโปรแกรมก่อน): no-agent: ผลคือข้อความนี้เลย · monitor: เอาไปเทียบกับครั้งก่อน
   - ▶ ข้อมูลเข้า:
      ```text
      ชื่อสคริปต์
      ```
   - ◀ ข้อมูลออก:
      ```text
      stdout
      ```
5. **run_job() (cron/scheduler.py) → Claude (Anthropic API)** (⑤ ข้อมูลเปลี่ยน จึงปลุก Claude): prompt = คำแนะนำ cron + skill + diff (`cron/scheduler_prompt.py:310`)
   - ▶ ข้อมูลเข้า:
      ```text
      diff + skill
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำขอไป Claude
      ```
6. **Claude (Anthropic API) → run_job() (cron/scheduler.py)** (⑥ คำตอบ): ห้องใหม่ source = cron
   - ▶ ข้อมูลเข้า:
      ```text
      prompt
      ```
   - ◀ ข้อมูลออก:
      ```text
      คำตอบ
      ```
7. **run_job() (cron/scheduler.py) → hermes-data\cron\output\<job>\*.md** (⑦ เก็บผลเป็นไฟล์): `save_job_output()` `cron/jobs.py:3321`
   - ▶ ข้อมูลเข้า:
      ```text
      คำตอบ
      ```
   - ◀ ข้อมูลออก:
      ```text
      ไฟล์ .md
      ```
8. **run_job() (cron/scheduler.py) → hermes-data\logs\agent.log** (⑧ จด log และปิดรอบ): `cron/scheduler.py:2520`
   - ▶ ข้อมูลเข้า:
      ```text
      ผลของรอบ
      ```
   - ◀ ข้อมูลออก:
      ```text
      บรรทัด log
      ```
9. **hermes-data\cron\executions.db → hermes-data\lab53\results\ (ผลทดลอง)** (⑨ ตาราง token + score.md): cronshow.py tokens
   - ▶ ข้อมูลเข้า:
      ```text
      state.db + executions.db
      ```
   - ◀ ข้อมูลออก:
      ```text
      ตาราง
      ```

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| 1 งานใน `jobs[]` | `{id, name, schedule: {kind, minutes\|expr, display}, next_run_at, last_run_at, last_status, no_agent, script, monitor_script, skills, deliver, ...}` | นัดหมาย 1 งาน | `cron/jobs.py:1775` | ticker, `cron list` | `/opt/data/cron/jobs.json` | `hermes-data\cron\jobs.json` |
| แถวใน `executions` | `{id, job_id, source, status, claimed_at, started_at, finished_at, error}` | หลักฐาน 1 รอบ · source: builtin (นาฬิกา) / direct (สั่งเอง) | `cron/executions.py:255` | `cron runs`, cronshow.py | `/opt/data/cron/executions.db` | `hermes-data\cron\executions.db` |
| ไฟล์ผลของรอบ | markdown: หัวข้อ, เวลา, prompt, `## Response` | คำตอบเต็มของรอบนั้น (เก็บล่าสุด 50 ไฟล์ต่องาน) | `cron/jobs.py:3321` | คุณ, cronshow.py | `/opt/data/cron/output/<job_id>/*.md` | `hermes-data\cron\output\<job_id>\*.md` |
| `ticker_heartbeat` | ตัวเลขเวลา (วินาที) | ชีพจรของนาฬิกา | `cron/jobs.py:1277` | `cron status` | `/opt/data/cron/ticker_heartbeat` | `hermes-data\cron\ticker_heartbeat` |
| สคริปต์ของงาน | ไฟล์ .py ที่ stdout คือผล | ต้องอยู่ในโฟลเดอร์ scripts เท่านั้น | คุณ | `cron/scheduler_script.py:337` | `/opt/data/scripts/lab53_low.py` | `hermes-data\scripts\lab53_low.py` |
| ห้องของรอบที่ใช้ Claude | แถว sessions: `source="cron"`, `title="lab53-brief · ..."` | ยอด token ต่อรอบ | gateway | cronshow.py tokens | `/opt/data/state.db` | `hermes-data\state.db` |

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

- `cron/scheduler_provider.py:480` · `cron/scheduler_tick.py:33` · `cron/jobs.py:791`, `:951`, `:1277`, `:1775`, `:2836`, `:3321`
- `cron/scheduler.py:419`, `:1450`, `:1497`, `:2434` · `cron/monitor.py:45`, `:155` · `cron/scheduler_prompt.py:270`, `:310` · `cron/scheduler_script.py:337`
- `cron/executions.py:69`, `:255`, `:389` · `cron/missed_runs.py:78` · `tools/cronjob_tools.py:796`, `:1145` · `hermes_cli/config_defaults.py:1743`

## 6. ขั้นตอนบนเครื่องผู้เรียน

ใช้ CMD หน้าต่างเดียวและ VS Code · ทุกกล่องอยู่ที่ `D:\hermes-learn\hermes-docker` · ไฟล์ที่สร้างเอง 8 ไฟล์ (รวม score.md และ diff.md) · ผลทดลองอยู่ใน `hermes-data\lab53\results\` · **เรียก Claude จริง 3 ครั้ง** · มีช่วงรอ 4 ช่วง (2-3 นาที สองครั้ง, ปิดเครื่อง 5 นาที และหลังเปิดเครื่อง 2 นาที)

#### ขั้นที่ 1: เข้าโฟลเดอร์ hermes-docker

1. **ทำไปเพื่ออะไร:** ทุกกล่องในบทนี้รันที่โฟลเดอร์นี้ (Hermes ตัวจริงของคุณ)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-docker
   ```

   **คำสั่งนี้ทำอะไร:** ย้ายหน้าต่าง CMD ไปอยู่ที่โฟลเดอร์ hermes-docker
4. **อธิบาย:** `cd /d` = เปลี่ยนโฟลเดอร์และไดรฟ์ (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-docker>
   ```
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (บท 20)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-docker
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-docker** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-docker

#### ขั้นที่ 2: ให้ CMD แสดง UTF-8

1. **ทำไปเพื่ออะไร:** ภาษาไทยในผลลัพธ์แสดงถูก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   chcp 65001
   ```

   **คำสั่งนี้ทำอะไร:** สลับหน้าต่างนี้ให้แสดงตัวอักษรแบบ UTF-8
4. **อธิบาย:** บท 23 · เปลี่ยนอะไร: การแสดงผลของหน้าต่างนี้
5. **ผลที่ควรเห็น:** 
   ```text
   Active code page: 65001
   ```
6. **ถ้า error:** undo: ปิดหน้าต่าง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe)
   - ① **CMD (cmd.exe)** (เปลี่ยน code page): เคยอธิบายแล้วในบท 23

#### ขั้นที่ 3: ให้ Hermes ตัวจริงรันอยู่

1. **ทำไปเพื่ออะไร:** ทุกการทดลองในบทนี้ใช้ gateway ใน container ที่รันอยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิด Hermes ถ้ายังไม่ได้เปิด (ถ้าเปิดอยู่แล้วจะไม่เปลี่ยนอะไร)
4. **อธิบาย:** บท 11 · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม
5. **ผลที่ควรเห็น:** `Running` หรือ `Started`
   ```text
    Container hermes-learn-hermes-1 Running
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน (บท 07)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (ตรงกับ compose.yaml อยู่แล้ว): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API

#### ขั้นที่ 4: ดูว่านาฬิกา cron เดินอยู่ไหม 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า cron ของ Hermes อยู่ใน gateway ไม่ใช่โปรแกรมแยก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes cron status
   ```

   **คำสั่งนี้ทำอะไร:** ถาม Hermes ว่าตัวตั้งเวลาทำงานอยู่หรือเปล่า
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `cron status` = ดูสุขภาพของตัวตั้งเวลา (`cron_status()` `hermes_cli/cron.py:520`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ของคุณอาจมีงานเก่าจากบท 49 แสดงอยู่ด้วย ไม่ต้องลบ · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** gateway รันอยู่ นาฬิกาเพิ่งตื่นไม่กี่วินาทีก่อน และยังไม่มีงาน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - **ticker** (ตัวเดินนาฬิกา) = thread (งานย่อยที่ทำขนานในโปรแกรมเดียว) ใน gateway ตื่นทุก 60 วินาที
   - **heartbeat** (ชีพจร) = ครั้งล่าสุดที่มันตื่น ถ้าเกิน 60 วินาทีไปมากแปลว่าค้าง

   ```text
     Scheduler host: the host gateway (PID 170) serving profiles default
   ✓ Gateway is running — cron jobs will fire automatically
     PID: 170
     Ticker heartbeat: 2s ago
   
     No active jobs
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `✓ Gateway is running` | มี gateway ที่จะรันงานให้ | ✅ ต้องเหมือน | ปิด gateway = ไม่มีใครรันงาน |
   | 2 | `Ticker heartbeat` | นาฬิกาตื่นล่าสุดเมื่อไร | 🔀 ต่างได้ | ไฟล์ `cron\ticker_heartbeat` · ทุก 60 วินาที (`cron/jobs.py:109`) |
   | 3 | `No active jobs` | ยังไม่มีงานที่เปิดอยู่ | 🔀 ต่างได้ | ของคุณอาจมีงานจากบทก่อน |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `not running` = container หยุดอยู่ รัน `docker compose up -d` · `No scheduler is serving profile` = ไม่มี gateway รันงานให้ รัน `docker compose up -d` แล้วรอ 1 นาที · `cron ticker looks STALLED` = นาฬิกาค้าง รัน `docker compose restart`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\cron
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\cron** (อ่านไฟล์ ticker_heartbeat): `record_ticker_heartbeat()` `cron/jobs.py:1277` เขียนไฟล์นี้ทุกครั้งที่ตื่น
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 5: ดูโฟลเดอร์ cron ก่อนเริ่ม

1. **ทำไปเพื่ออะไร:** รู้ว่า cron เก็บข้อมูลไว้ที่ไหน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   dir /a D:\hermes-learn\hermes-data\cron
   ```

   **คำสั่งนี้ทำอะไร:** ดูไฟล์ทั้งหมดในโฟลเดอร์ cron รวมไฟล์ซ่อน
4. **อธิบาย:** `/a` = แสดงทุกไฟล์รวมไฟล์ซ่อน (บท 18) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ชื่อไฟล์คัดจาก cloud (ของคุณ `dir` มีวันที่และขนาดด้วย และมี `jobs.json` ถ้าเคยตั้งงาน) · `executions.db` = สมุดลงเวลา · `output` = ผลของแต่ละรอบ · ยังไม่ได้ทดสอบบน Windows
   ```text
   .jobs.lock
   .tick.lock
   executions.db
   output
   ticker_heartbeat
   ticker_last_success
   ```
6. **ถ้า error:** `File Not Found` = Hermes ยังไม่เคยเปิด รัน `docker compose up -d` แล้วรอ 1 นาที
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\cron
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\cron** (แสดงรายชื่อไฟล์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 6: สร้างโฟลเดอร์ ผลทดลอง results

1. **ทำไปเพื่ออะไร:** ที่เก็บผลทดลองของบทนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-data\lab53\results
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ D:\hermes-learn\hermes-data\lab53\results
4. **อธิบาย:** `mkdir` = สร้างโฟลเดอร์ (บท 01) รวมโฟลเดอร์แม่ที่ยังไม่มี · `lab53\results` จะเก็บ tokens.md, log และ score.md · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `A subdirectory or file ... already exists.` = มีอยู่แล้ว ทำต่อได้ · undo: `rmdir D:\hermes-learn\hermes-data\lab53\results` (ลบได้เฉพาะตอนว่าง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\lab53\results
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\lab53\results** (สร้างโฟลเดอร์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 7: สร้างโฟลเดอร์ scripts

1. **ทำไปเพื่ออะไร:** Hermes ยอมรันสคริปต์ของ cron จากโฟลเดอร์นี้เท่านั้น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-data\scripts
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ D:\hermes-learn\hermes-data\scripts
4. **อธิบาย:** `mkdir` = สร้างโฟลเดอร์ (บท 01) รวมโฟลเดอร์แม่ที่ยังไม่มี · กันไม่ให้งานตามเวลาไปรันไฟล์ที่อื่น (`_resolve_script_path()` `cron/scheduler_script.py:337`) · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `A subdirectory or file ... already exists.` = มีอยู่แล้ว ทำต่อได้ · undo: `rmdir D:\hermes-learn\hermes-data\scripts` (ลบได้เฉพาะตอนว่าง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\scripts
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\scripts** (สร้างโฟลเดอร์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 8: สร้างโฟลเดอร์ lab53

1. **ทำไปเพื่ออะไร:** ที่เก็บสคริปต์ส่องข้อมูลฝั่ง Windows
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-docker\lab53
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ D:\hermes-learn\hermes-docker\lab53
4. **อธิบาย:** `mkdir` = สร้างโฟลเดอร์ (บท 01) รวมโฟลเดอร์แม่ที่ยังไม่มี · อยู่คู่กับ `lab50`, `lab51` ของบทก่อน · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `A subdirectory or file ... already exists.` = มีอยู่แล้ว ทำต่อได้ · undo: `rmdir D:\hermes-learn\hermes-docker\lab53` (ลบได้เฉพาะตอนว่าง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → D:\hermes-learn\hermes-docker\lab53
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → D:\hermes-learn\hermes-docker\lab53** (สร้างโฟลเดอร์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 9: วางตารางสต๊อก stock.csv

1. **ทำไปเพื่ออะไร:** ข้อมูลร้านกาแฟสมมติที่ cron จะเฝ้า มีกับดัก 2 จุด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab53\stock.csv
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ stock.csv เพื่อวางตารางสต๊อก

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab53\stock.csv` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. แถวแรกคือชื่อคอลัมน์ แถวถัดไปคือสินค้า 5 อย่าง คั่นด้วย `,`
   2. กับดักที่ 1: `นมข้นจืด` เหลือ 10 **เท่ากับ**ขั้นต่ำพอดี ยังไม่ต้องสั่ง
   3. กับดักที่ 2: `ไซรัปวานิลลา` เหลือ 0 แต่**เลิกขาย**แล้ว ห้ามสั่ง

   ```csv
   สินค้า,เหลือ,ขั้นต่ำ,สถานะ
   กาแฟคั่วกลาง 250g,24,10,ขายอยู่
   นมข้นจืด,10,10,ขายอยู่
   แก้วกระดาษ 12oz,180,100,ขายอยู่
   ไซรัปวานิลลา,0,5,เลิกขาย
   ฝาแก้ว 12oz,150,100,ขายอยู่
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab53/stock.csv` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab53\stock.csv`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab53\stock.csv`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab53\stock.csv
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab53\stock.csv** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab53/stock.csv` ทันที

#### ขั้นที่ 10: วางสคริปต์ lab53_low.py (งานที่ไม่ใช้ Claude)

1. **ทำไปเพื่ออะไร:** งานตามเวลาแบบแรก: โปรแกรมล้วน ไม่เสีย token
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\scripts\lab53_low.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ lab53_low.py เพื่อวางโปรแกรมเตือนของใกล้หมด

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\scripts\lab53_low.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. อ่าน stock.csv ทีละแถว
   2. เลือกเฉพาะที่ `ขายอยู่` และเหลือน้อยกว่าขั้นต่ำ
   3. มี = พิมพ์รายการ · ไม่มี = ไม่พิมพ์อะไร ซึ่งแปลว่า "เงียบ" สำหรับ cron

   ```python
   # lab53_low.py: งาน cron แบบไม่ใช้ Claude (--no-agent) stdout ของไฟล์นี้ = ผลของงานทั้งหมด
   # ไม่มีของขาด = ไม่พิมพ์อะไรเลย = Hermes เงียบ (ไม่ส่งข้อความ ไม่เสีย token)
   import csv

   rows = list(csv.DictReader(open("/opt/data/lab53/stock.csv", encoding="utf-8-sig")))
   low = [r for r in rows if r["สถานะ"] == "ขายอยู่" and int(r["เหลือ"]) < int(r["ขั้นต่ำ"])]
   if low:
       print("ของใกล้หมด (ต่ำกว่าขั้นต่ำ):")
       for r in low:
           print(f"- {r['สินค้า']}: เหลือ {r['เหลือ']} (ขั้นต่ำ {r['ขั้นต่ำ']})")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 5 | `utf-8-sig` | อ่าน UTF-8 ได้ทั้งแบบมีและไม่มี BOM (รหัสหัวไฟล์ที่บางโปรแกรมใส่) | กันพังเมื่อบันทึกจาก Excel |
   | 6 | `int(r["เหลือ"]) < int(r["ขั้นต่ำ"])` | น้อยกว่าเท่านั้น เท่ากันไม่นับ | ตัวจับกับดักที่ 1 |
   | 7 | `if low:` | ไม่มีของขาดก็จบโดยไม่พิมพ์ | stdout ว่าง = silent run `cron/scheduler.py:1491` |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/scripts/lab53_low.py` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `scripts\lab53_low.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\scripts\lab53_low.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\scripts\lab53_low.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\scripts\lab53_low.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/scripts/lab53_low.py` ทันที

#### ขั้นที่ 11: วางสคริปต์ cronshow.py (ส่องข้อมูล cron)

1. **ทำไปเพื่ออะไร:** อ่านสมุดนัด สมุดลงเวลา และไฟล์ผลในคำสั่งเดียว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-docker\lab53\cronshow.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ cronshow.py เพื่อวางโปรแกรมส่องข้อมูล (อ่านอย่างเดียว)

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-docker\lab53\cronshow.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ไม่เติมคำ = พิมพ์ jobs.json, executions.db และรายชื่อไฟล์ผล ของงานชื่อขึ้นต้นด้วย lab53
   2. `last <ชื่องาน>` = พิมพ์ผลรอบล่าสุดของงานนั้น (ตัดส่วน prompt ยาว ๆ ทิ้ง)
   3. `tokens` = ตาราง token ต่อรอบจาก state.db แล้วเขียน `results/tokens.md`

   ```python
   # cronshow.py: ส่องข้อมูลของ cron แบบอ่านอย่างเดียว (jobs.json, executions.db, output) + ตาราง token ของแต่ละรอบ
   # รัน: docker compose exec -T -u hermes hermes python3 - < lab53\cronshow.py
   #      เติมคำท้ายขีดได้: last lab53-brief = ผลรอบล่าสุดของงานนั้น · tokens = ตาราง token และเขียน results/tokens.md
   import glob, json, os, sqlite3, sys

   CRON, RES = "/opt/data/cron", "/opt/data/lab53/results"
   ro = lambda p: sqlite3.connect(f"file:{p}?mode=ro", uri=True)
   jobs = json.load(open(f"{CRON}/jobs.json", encoding="utf-8"))["jobs"] if os.path.exists(f"{CRON}/jobs.json") else []
   jobs = [j for j in jobs if j["name"].startswith("lab53")]             # ดูเฉพาะงานของบทนี้

   if "last" in sys.argv:
       for j in jobs:
           files = sorted(glob.glob(f"{CRON}/output/{j['id']}/*.md"))
           if j["name"] == sys.argv[-1] and files:
               text = open(files[-1], encoding="utf-8").read()
               print(f"{j['name']}/{os.path.basename(files[-1])}  ({len(files)} ไฟล์)")
               for mark in ("## MONITOR CHANGE DETECTED", "## Response", "**Status:**", "---\n"):   # ตัดส่วน prompt ยาว ๆ ทิ้ง
                   if mark in text:
                       part = text[text.rindex(mark):] if mark != "## MONITOR CHANGE DETECTED" else text[text.index(mark):text.index("### Current output")]
                       print(part.strip().strip("-").strip() + "\n")
                       if mark != "## MONITOR CHANGE DETECTED":
                           break
       sys.exit()

   if "tokens" not in sys.argv:
       print("jobs.json (งานของบทนี้):" if jobs else "jobs.json: ยังไม่มีงานของบทนี้")
       for j in jobs:
           print(f"  {j['id']}  {j['name']}")
           keep = ("schedule", "repeat", "state", "next_run_at", "last_run_at", "last_status", "no_agent", "script", "monitor_script", "monitor_state", "deliver")
           for k in keep:
               if j.get(k) not in (None, False):
                   print(f"    {k}: {json.dumps(j[k], ensure_ascii=False)}")
       print("\nexecutions.db (8 รอบล่าสุด: เริ่ม | จบ | แหล่งที่สั่ง | สถานะ):")
       for jid, src, st, a, b in ro(f"{CRON}/executions.db").execute(
               "SELECT job_id, source, status, claimed_at, finished_at FROM executions ORDER BY claimed_at DESC LIMIT 8").fetchall()[::-1]:
           print(f"  {jid} | {a[11:19]} | {(b or '-')[11:19]} | {src} | {st}")
       print("\noutput (ไฟล์ผลของแต่ละรอบ):")
       for j in jobs:
           for p in sorted(glob.glob(f"{CRON}/output/{j['id']}/*.md"))[-4:]:
               text = open(p, encoding="utf-8").read()
               st = [l for l in text.splitlines() if l.startswith("**Status:**")]
               print(f"  {j['name']}/{os.path.basename(p)}  {os.path.getsize(p):,} bytes  {st[0] if st else '(มีเนื้อหา)'}")
       sys.exit()

   names = {j["id"]: j["name"] for j in jobs}
   c1 = f"{RES}/c1-friday.jsonl"
   chat = open(c1, encoding="utf-8", errors="replace").read() if os.path.exists(c1) else ""
   out = ["# ผลการใช้ token ของ lab53", "", "| ห้อง (session) | แหล่ง | รอบ Claude | ใหม่ | cache_read | cache_write | output |", "|---|---|---|---|---|---|---|"]
   tot = [0] * 5
   for sid, src, title, *t in ro("/opt/data/state.db").execute(
           "SELECT id, source, title, api_call_count, input_tokens, cache_read_tokens, cache_write_tokens, output_tokens FROM sessions ORDER BY started_at"):
       if (src == "cron" and (title or "").startswith("lab53")) or sid in chat:   # cron ตั้งชื่อห้อง = ชื่องาน · เวลา
           out.append(f"| {'c1-friday (สั่งในแชต)' if sid in chat else title} | {src} | " + " | ".join(f"{x or 0:,}" for x in t) + " |")
           tot = [a + (b or 0) for a, b in zip(tot, t)]
   out.append("| รวม | | " + " | ".join(f"{x:,}" for x in tot) + " |")
   runs = ro(f"{CRON}/executions.db").execute("SELECT job_id, count(*) FROM executions WHERE status != 'missed' GROUP BY job_id").fetchall()
   out += ["", "จำนวนรอบที่ cron รันจริง (นับจาก executions.db ไม่รวม missed):"] + [f"- {names[i]}: {c} รอบ" for i, c in runs if i in names]
   text = "\n".join(out) + "\n"
   print(text)
   open(f"{RES}/tokens.md", "w", encoding="utf-8").write(text)
   print(f"บันทึกตารางนี้ลง {RES}/tokens.md แล้ว")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 7 | `mode=ro` | เปิด SQLite (ฐานข้อมูลไฟล์เดียว บท 50) แบบอ่านอย่างเดียว | Hermes ใช้ฐานข้อมูลอยู่ จึงห้ามเขียน |
   | 9 | `startswith("lab53")` | ดูเฉพาะงานของบทนี้ | งานเก่าของคุณไม่ปนเข้ามา |
   | 34-35 | `SELECT ... FROM executions` | อ่าน 8 รอบล่าสุด | ตารางสร้างที่ `cron/executions.py:69` |
   | 52 | `src == "cron"` | ห้องที่ cron เปิดมี source = cron | แยกจาก oneshot (บท 50) |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `(ไม่อยู่ใน container ส่งเข้าไปทาง stdin)` · เปลี่ยนอะไร: มีไฟล์ใหม่ `D:\hermes-learn\hermes-docker\lab53\cronshow.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-docker\lab53\cronshow.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-docker\lab53\cronshow.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-docker\lab53\cronshow.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ

#### ขั้นที่ 12: ตั้งงานแรก: เตือนของใกล้หมด (ไม่ใช้ Claude) 📋

1. **ทำไปเพื่ออะไร:** เห็นงานที่ cron รันเองโดยไม่เสีย token
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes cron create "every 1m" --name lab53-low --script lab53_low.py --no-agent --deliver local
   ```

   **คำสั่งนี้ทำอะไร:** ตั้งงานชื่อ lab53-low ให้รันโปรแกรมเตือนของทุก ๆ 1 นาที
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `"every 1m"` = ตาราง (มีช่องว่างจึงต้องมีคำพูด) แปลโดย `parse_schedule()` `cron/jobs.py:791` · `--name` = ชื่องาน · `--script` = ชื่อไฟล์ใน `hermes-data\scripts` · `--no-agent` = ไม่เรียก Claude เอาข้อความที่โปรแกรมพิมพ์เป็นผลเลย · `--deliver local` = เก็บผลเป็นไฟล์ ไม่ส่งเข้าแชต · เปลี่ยนอะไร: เพิ่ม 1 งานใน `cron\jobs.json`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ได้เลขงาน และนัดครั้งแรกอีก 1 นาที

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Created job` = เลขประจำงาน (id) ใช้เป็นชื่อโฟลเดอร์ผลด้วย
   - `Next run` = เวลานัด มีเขตเวลา `+07:00` (เวลาไทย)

   ```text
   Created job: 0c86c62838b1
     Name: lab53-low
     Schedule: every 1m
     Script: lab53_low.py
     Mode: no-agent (script stdout delivered directly)
     Next run: 2026-12-22T10:52:30.409130+07:00
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Created job:` | id ของงาน | 🔀 ต่างได้ | ของคุณเป็นเลขอื่น |
   | 2 | `Mode: no-agent` | ไม่มี Claude เกี่ยวข้อง | ✅ ต้องเหมือน | มาจาก `--no-agent` |
   | 3 | `Next run:` | นัดครั้งแรก | 🔀 ต่างได้ | ตอนนี้ + 1 นาที |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Script file not found` (ตอนตั้งงาน) หรือ `Script not found` (ตอนรัน) = ไฟล์ไม่อยู่ใน `hermes-data\scripts` หรือชื่อผิด · รันซ้ำแล้วมีงานชื่อซ้ำ = ลบตัวเก่าด้วย id: `cron remove <id>` · undo: `docker compose exec -T hermes hermes cron remove lab53-low`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\cron\jobs.json** (เพิ่มงานลงสมุดนัด): `create_job()` `cron/jobs.py:1775`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 13: รอ 2-3 นาที แล้วดูว่า cron รันเอง 📋

1. **ทำไปเพื่ออะไร:** ยืนยันว่างานรันโดยไม่มีใครสั่ง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - < lab53\cronshow.py
   ```

   **คำสั่งนี้ทำอะไร:** อ่านสมุดนัด สมุดลงเวลา และแฟ้มผลของงานบทนี้
4. **อธิบาย:** `python3 -` = อ่านโปรแกรมจาก stdin (บท 30) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · เวลาใน executions เป็นเวลาไทย · ของคุณจำนวนรอบอาจต่างไป · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** cron รันงานเองแล้ว (builtin) และเงียบ เพราะยังไม่มีของต่ำกว่าขั้นต่ำ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `jobs.json` = นัดหมาย: `last_run_at` คือรอบล่าสุด `next_run_at` คือรอบหน้า
   - `executions.db` = หลักฐานว่ารันจริง · `builtin` = นาฬิกาใน gateway เป็นคนสั่ง
   - `silent (empty output)` = โปรแกรมไม่พิมพ์อะไร กับดักที่ 1 (เหลือ 10 เท่าขั้นต่ำ) ไม่ทำให้เตือนผิด

   ```text
   jobs.json (งานของบทนี้):
     0c86c62838b1  lab53-low
       schedule: {"kind": "interval", "minutes": 1, "display": "every 1m"}
       repeat: {"times": null, "completed": 1}
       state: "scheduled"
       next_run_at: "2026-12-22T10:54:24.480867+07:00"
       last_run_at: "2026-12-22T10:53:24.480867+07:00"
       last_status: "ok"
       no_agent: true
       script: "lab53_low.py"
       deliver: "local"
   
   executions.db (8 รอบล่าสุด: เริ่ม | จบ | แหล่งที่สั่ง | สถานะ):
     0c86c62838b1 | 10:53:24 | 10:53:24 | builtin | completed
   
   output (ไฟล์ผลของแต่ละรอบ):
     lab53-low/2026-12-22_10-53-24.md  144 bytes  **Status:** silent (empty output)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"minutes": 1` | ตารางแบบเว้นช่วง 1 นาที | ✅ ต้องเหมือน | `parse_schedule()` แปลจาก "every 1m" |
   | 2 | `next_run_at` | นัดครั้งถัดไป | 🔀 ต่างได้ | นับใหม่จากตอนที่รอบก่อน**จบ** จึงห่างกันจริงราว 2 นาที |
   | 3 | `builtin | completed` | นาฬิกาสั่ง และรันจบ | ✅ ต้องเหมือน | `InProcessCronScheduler` `cron/scheduler_provider.py:480` |
   | 4 | `silent (empty output)` | ไม่มีอะไรต้องเตือน | ✅ ต้องเหมือน | `cron/scheduler.py:1491` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ยังไม่มีแถวใน executions.db = ยังไม่ครบ 2 นาที รอแล้วรันซ้ำ · `The system cannot find the file` = ไม่ได้อยู่ที่ `D:\hermes-learn\hermes-docker`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab53\cronshow.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\cron\jobs.json → hermes-data\cron\executions.db → hermes-data\cron\output\<job>\*.md
   - ① **CMD (cmd.exe) → lab53\cronshow.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD (บท 30)
   - ② **lab53\cronshow.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin
   - ④ **python3 ใน container (user hermes) → hermes-data\cron\jobs.json** (อ่านสมุดนัด): python3 ใน container (user hermes) → hermes-data\cron\jobs.json
   - ⑤ **python3 ใน container (user hermes) → hermes-data\cron\executions.db** (อ่านสมุดลงเวลา): `create_execution()` `cron/executions.py:255`
   - ⑥ **python3 ใน container (user hermes) → hermes-data\cron\output\<job>\*.md** (ดูรายชื่อไฟล์ผล): python3 ใน container (user hermes) → hermes-data\cron\output\\*.md
   - ⑦ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 14: สร้างโฟลเดอร์ stock-brief

1. **ทำไปเพื่ออะไร:** ที่เก็บ skill ที่จะแนบกับงาน cron
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   mkdir D:\hermes-learn\hermes-data\skills\lab53\stock-brief
   ```

   **คำสั่งนี้ทำอะไร:** สร้างโฟลเดอร์ D:\hermes-learn\hermes-data\skills\lab53\stock-brief
4. **อธิบาย:** `mkdir` = สร้างโฟลเดอร์ (บท 01) รวมโฟลเดอร์แม่ที่ยังไม่มี · หมวด `lab53` ชื่อ skill `stock-brief` (โครงแบบบท 52) · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `A subdirectory or file ... already exists.` = มีอยู่แล้ว ทำต่อได้ · undo: `rmdir D:\hermes-learn\hermes-data\skills\lab53\stock-brief` (ลบได้เฉพาะตอนว่าง)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\skills\lab53\stock-brief
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → D:\hermes-learn\hermes-data\skills\lab53\stock-brief** (สร้างโฟลเดอร์): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 15: วาง skill stock-brief

1. **ทำไปเพื่ออะไร:** กติกาสั่งของ ที่ cron จะแนบให้ Claude ทุกรอบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\skills\lab53\stock-brief\SKILL.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ SKILL.md เพื่อวางกติกาการสั่งซื้อ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\skills\lab53\stock-brief\SKILL.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ส่วนหัว (frontmatter) มีชื่อและคำอธิบาย เหมือนบท 52
   2. กติกา 1 กันกับดักทั้งสองข้อ: ต้องขายอยู่ และน้อยกว่าขั้นต่ำ
   3. กติกา 2 คือสูตรที่ตรวจคำตอบได้: (ขั้นต่ำ x 2) - เหลือ
   4. กติกา 5 ห้ามเรียก tool จึงจบใน 1 รอบ Claude ประหยัด token

   ```markdown
   ---
   name: stock-brief
   description: "สรุปรายการที่ร้านต้องสั่งซื้อจากตารางสต๊อก (lab53)"
   version: 1.0.0
   author: lab53
   ---

   # สรุปรายการที่ต้องสั่งซื้อ

   ## When to Use

   งานตามเวลา lab53-brief ที่ได้ตารางสต๊อกมาจาก monitor

   ## กติกา

   1. สั่งเฉพาะสินค้าที่ "ขายอยู่" และเหลือ **น้อยกว่า** ขั้นต่ำ (เท่ากับขั้นต่ำยังไม่ต้องสั่ง)
   2. จำนวนที่สั่ง = (ขั้นต่ำ x 2) - เหลือ
   3. เขียนบรรทัดละ 1 รายการ: `- ชื่อ: เหลือ X ขั้นต่ำ Y → สั่ง Z`
   4. ถ้ามี diff จากครั้งก่อน ให้ปิดท้ายด้วย 1 บรรทัดว่าอะไรเปลี่ยน
   5. ใช้ข้อมูลที่ได้มาเท่านั้น ไม่ต้องเรียก tool ไม่แก้ไฟล์
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/skills/lab53/stock-brief/SKILL.md` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `skills\lab53\stock-brief\SKILL.md`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\skills\lab53\stock-brief\SKILL.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\skills\lab53\stock-brief\SKILL.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\skills\lab53\stock-brief\SKILL.md** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/skills/lab53/stock-brief/SKILL.md` ทันที

#### ขั้นที่ 16: วางตัวเฝ้า lab53_stock.py (monitor script)

1. **ทำไปเพื่ออะไร:** ปลุก Claude เฉพาะตอนที่ข้อมูลเปลี่ยน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\scripts\lab53_stock.py
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ lab53_stock.py เพื่อวางตัวเฝ้าสต๊อก

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\scripts\lab53_stock.py` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. พิมพ์ทุกแถวของตารางในรูปเดิมเสมอ
   2. ห้ามพิมพ์เวลา เพราะจะทำให้ผลต่างทุกครั้ง และ Claude ถูกปลุกทุกรอบ

   ```python
   # lab53_stock.py: "ตัวเฝ้า" (--monitor-script) พิมพ์สต๊อกทั้งหมดแบบคงที่ ห้ามพิมพ์เวลา
   # Hermes เอา stdout ไปทำ hash: เหมือนครั้งก่อน = ไม่ปลุก Claude, ต่าง = ปลุก Claude พร้อม diff
   import csv

   for r in csv.DictReader(open("/opt/data/lab53/stock.csv", encoding="utf-8-sig")):
       print(f"{r['สินค้า']} | เหลือ {r['เหลือ']} | ขั้นต่ำ {r['ขั้นต่ำ']} | {r['สถานะ']}")
   ```

   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |
   |---|---|---|---|
   | 5-6 | `for r in csv.DictReader(...)` | 1 สินค้า = 1 บรรทัด | Hermes ทำ hash จาก stdout: `hash_monitor_output()` `cron/monitor.py:45` |

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/scripts/lab53_stock.py` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `scripts\lab53_stock.py`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\scripts\lab53_stock.py`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\scripts\lab53_stock.py
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\scripts\lab53_stock.py** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/scripts/lab53_stock.py` ทันที

#### ขั้นที่ 17: ตั้งงานที่สอง: สรุปของที่ต้องสั่ง (ใช้ Claude + ตัวเฝ้า) 📋

1. **ทำไปเพื่ออะไร:** รวม skill กับตัวเฝ้าไว้ในงานตามเวลาเดียว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes cron create "0 8 * * 1-5" --name lab53-brief --skill stock-brief --monitor-script lab53_stock.py --deliver local
   ```

   **คำสั่งนี้ทำอะไร:** ตั้งงาน lab53-brief ทุกวันจันทร์ถึงศุกร์ 08:00 ให้ Claude สรุปเฉพาะเมื่อสต๊อกเปลี่ยน
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `"0 8 * * 1-5"` = cron expression (ตารางเวลา 5 ช่อง): นาที 0, ชั่วโมง 8, ทุกวันที่, ทุกเดือน, วันจันทร์-ศุกร์ · `--skill` = แนบ skill ให้ Claude ทุกรอบ · `--monitor-script` = โปรแกรมเฝ้าที่รันก่อน ผลเหมือนเดิมก็ไม่ปลุก Claude · เปลี่ยนอะไร: เพิ่ม 1 งานใน jobs.json
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** งานถัดไปคือ 08:00 ของวันทำงานถัดไป และจะปลุก Claude เฉพาะตอนข้อมูลเปลี่ยน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Skills` = ความรู้ที่แนบไปกับงาน
   - `Monitor` = ตัวเฝ้า และย้ำว่า agent รันเฉพาะเมื่อผลเปลี่ยน

   ```text
   Created job: 39cebb39cb5f
     Name: lab53-brief
     Schedule: 0 8 * * 1-5
     Skills: stock-brief
     Monitor: lab53_stock.py (agent runs only on output change)
     Next run: 2026-12-23T08:00:00+07:00
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Schedule: 0 8 * * 1-5` | 08:00 จันทร์-ศุกร์ | ✅ ต้องเหมือน | CMD ส่ง `*` ไปตรง ๆ เพราะอยู่ในคำพูด |
   | 2 | `agent runs only on output change` | กติกาประหยัด token | ✅ ต้องเหมือน | `check_monitor()` `cron/monitor.py:155` |
   | 3 | `Next run:` | 08:00 เวลาไทย | 🔀 ต่างได้ | `+07:00` มาจากเขตเวลาของ container (บท 49) |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `Script file not found` = ไม่มี `lab53_stock.py` ใน `hermes-data\scripts` · พิมพ์ชื่อ skill ผิดจะไม่ error ตอนนี้ แต่คำตอบของรอบแรกจะขึ้นต้นด้วย `Skill(s) not found and skipped` ให้ตรวจ path ของ SKILL.md · undo: `docker compose exec -T hermes hermes cron remove lab53-brief`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\cron\jobs.json** (เพิ่มงานลงสมุดนัด): `create_job()` `cron/jobs.py:1775`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 18: รันงานแบบมีตัวเฝ้า: รอบที่ 1 📋

1. **ทำไปเพื่ออะไร:** ให้ Claude ดูสต๊อกครั้งแรก (ค่าตั้งต้น)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes cron run lab53-brief
   ```

   **คำสั่งนี้ทำอะไร:** สั่งงาน lab53-brief ให้รันเดี๋ยวนี้ ไม่ต้องรอ 08:00
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `cron run <ชื่อหรือ id>` = รันทันทีแล้วรอจนจบ (`_execute_job_now()` `tools/cronjob_tools.py:266`) ตารางเดิมไม่เปลี่ยน · **เรียก Claude ครั้งที่ 1** · เปลี่ยนอะไร: มีไฟล์ผล 1 ไฟล์และห้องใหม่ 1 ห้อง
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** รันสำเร็จ แต่บนจอไม่มีคำตอบ เพราะ deliver เป็น local

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `Triggered job` = สั่งแล้ว
   - `Ran now: succeeded.` = จบโดยไม่มี error ส่วนคำตอบอยู่ในไฟล์

   ```text
   Triggered job: lab53-brief (lab53-brief)
     Next run: 2026-12-23T08:00:00+07:00
     Ran now: succeeded.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Next run:` | นัดเดิมไม่ขยับ | 🔀 ต่างได้ | สั่งรันเองไม่กระทบตาราง |
   | 2 | `Ran now: succeeded.` | รันจบ | ✅ ต้องเหมือน | `_action_run()` `tools/cronjob_tools.py:796` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `not running` = container หยุดอยู่ รัน `docker compose up -d` · ค้างนาน = Claude กำลังทำงาน รอได้ถึง 1-2 นาที · `Ran now: failed` = ดูสาเหตุด้วย `cron runs --limit 3` และ `errors.log`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → run_job() (cron/scheduler.py) → hermes-data\scripts\lab53_*.py → Claude (Anthropic API) → hermes-data\cron\output\<job>\*.md
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → run_job() (cron/scheduler.py)** (เรียก run_job() ทันที): `cron/scheduler.py:2434`
   - ⑥ **run_job() (cron/scheduler.py) → hermes-data\scripts\lab53_*.py** (รันตัวเฝ้า lab53_stock.py ก่อน): `_apply_monitor_gate()` `cron/scheduler.py:1497`
   - ⑦ **run_job() (cron/scheduler.py) → Claude (Anthropic API)** (ส่ง prompt + skill + ตารางสต๊อกให้ Claude): `_build_job_prompt()` `cron/scheduler_prompt.py:310`
   - ⑧ **Claude (Anthropic API) → run_job() (cron/scheduler.py)** (คำตอบ): Claude (Anthropic API) → run_job() (cron/scheduler.py)
   - ⑨ **run_job() (cron/scheduler.py) → hermes-data\cron\output\<job>\*.md** (เก็บคำตอบลงไฟล์): deliver = local จึงไม่ส่งเข้าแชต
   - ⑩ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 19: อ่านคำตอบของรอบที่ 1 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า Claude ไม่หลงกับดัก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - last lab53-brief < lab53\cronshow.py
   ```

   **คำสั่งนี้ทำอะไร:** พิมพ์ผลรอบล่าสุดของ lab53-brief
4. **อธิบาย:** `last lab53-brief` = คำที่ส่งต่อให้โปรแกรม · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · คำตอบเป็นของ mock · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไม่มีของต้องสั่ง ถูกทั้งสองกับดัก

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ชื่อไฟล์คือวันเวลาที่รัน
   - ใต้ `## Response` คือคำตอบของ Claude

   ```text
   lab53-brief/2026-12-22_10-53-52.md  (1 ไฟล์)
   ## Response
   
   ไม่มีรายการที่ต้องสั่งซื้อ (นมข้นจืดเหลือเท่าขั้นต่ำพอดี, ไซรัปวานิลลาเลิกขายแล้ว) (mock reply)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `## Response` | คำตอบเต็ม | ✅ ต้องเหมือน | `save_job_output()` `cron/jobs.py:3321` |
   | 2 | `ไม่มีรายการที่ต้องสั่งซื้อ` | ใจความต้องเหมือนกัน | ≈ ใกล้เคียง | นมข้นจืดเท่าขั้นต่ำ ไซรัปเลิกขาย |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไม่มีอะไรขึ้น = พิมพ์ชื่องานผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab53\cronshow.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\cron\jobs.json → hermes-data\cron\output\<job>\*.md
   - ① **CMD (cmd.exe) → lab53\cronshow.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD (บท 30)
   - ② **lab53\cronshow.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin
   - ④ **python3 ใน container (user hermes) → hermes-data\cron\jobs.json** (หา id ของงานจากชื่อ): python3 ใน container (user hermes) → hermes-data\cron\jobs.json
   - ⑤ **python3 ใน container (user hermes) → hermes-data\cron\output\<job>\*.md** (อ่านไฟล์ .md ล่าสุด): `save_job_output()` `cron/jobs.py:3321` เขียนไว้ทุกรอบ
   - ⑥ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 20: 🔀 ลองอีกแบบ: รันซ้ำโดยสต๊อกไม่เปลี่ยน 📋

> 🤔 **ทายก่อนรัน:** ถ้าสต๊อกเหมือนเดิม cron ยังเสีย token ไหม

1. **ทำไปเพื่ออะไร:** วัดว่าตัวเฝ้าประหยัด token ได้จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes cron run lab53-brief
   ```

   **คำสั่งนี้ทำอะไร:** สั่งงาน lab53-brief ให้รันเดี๋ยวนี้ ไม่ต้องรอ 08:00
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `cron run <ชื่อหรือ id>` = รันทันทีแล้วรอจนจบ (`_execute_job_now()` `tools/cronjob_tools.py:266`) ตารางเดิมไม่เปลี่ยน · รอบนี้**ไม่เรียก Claude** · เปลี่ยนอะไร: มีไฟล์ผลเพิ่ม 1 ไฟล์
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** หน้าจอเหมือนรอบที่ 1 ทุกบรรทัด ต้องเปิดไฟล์ผลจึงรู้ว่า Claude ไม่ได้ทำงาน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `succeeded` แปลว่ารันจบ ไม่ได้แปลว่า Claude ทำงาน

   ```text
   Triggered job: lab53-brief (lab53-brief)
     Next run: 2026-12-23T08:00:00+07:00
     Ran now: succeeded.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Ran now: succeeded.` | จบแบบไม่มี error | ✅ ต้องเหมือน | รอบเงียบก็นับว่าสำเร็จ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 18 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 18 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | ข้อมูลจากตัวเฝ้า | ครั้งแรก (ยังไม่มีของเทียบ) | เหมือนครั้งก่อน |
   | เรียก Claude | 1 รอบ | 0 รอบ |
   | ไฟล์ผล | มีคำตอบ | `no_change (agent run suppressed)` |

   **ได้เรียนรู้อะไรจากการเทียบ:** ตัวเฝ้าทำให้ตั้งงานถี่ได้โดยไม่เสีย token ตอนที่ไม่มีอะไรเปลี่ยน
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `not running` = container หยุดอยู่ รัน `docker compose up -d` · ค้างนาน = Claude กำลังทำงาน รอได้ถึง 1-2 นาที · `Ran now: failed` = ดูสาเหตุด้วย `cron runs --limit 3` และ `errors.log`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → run_job() (cron/scheduler.py) → hermes-data\scripts\lab53_*.py → hermes-data\cron\output\<job>\*.md
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → run_job() (cron/scheduler.py)** (เรียก run_job() ทันที): `cron/scheduler.py:2434`
   - ⑥ **run_job() (cron/scheduler.py) → hermes-data\scripts\lab53_*.py** (รันตัวเฝ้า lab53_stock.py ก่อน): `_apply_monitor_gate()` `cron/scheduler.py:1497`
   - ⑦ **run_job() (cron/scheduler.py) → hermes-data\cron\output\<job>\*.md** (hash ตรงกัน จึงจบโดยไม่เรียก Claude): `cron/scheduler.py:1526`
   - ⑧ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 21: ยืนยันว่ารอบที่ 2 ไม่ได้ปลุก Claude 📋

1. **ทำไปเพื่ออะไร:** แยก "รันสำเร็จ" กับ "Claude ทำงาน" ให้ออก
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - last lab53-brief < lab53\cronshow.py
   ```

   **คำสั่งนี้ทำอะไร:** พิมพ์ผลรอบล่าสุดของ lab53-brief
4. **อธิบาย:** ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไม่มีการเปลี่ยนแปลง จึงไม่ปลุก Claude

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `(2 ไฟล์)` = เก็บผลไว้ทุกรอบ
   - `agent run suppressed` = งดเรียก Claude

   ```text
   lab53-brief/2026-12-22_10-53-57.md  (2 ไฟล์)
   **Status:** no_change (agent run suppressed)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `no_change (agent run suppressed)` | ข้อมูลเหมือนเดิม | ✅ ต้องเหมือน | `_apply_monitor_gate()` `cron/scheduler.py:1497` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ถ้าขึ้นคำตอบของ Claude = คุณแก้ stock.csv ไประหว่างสองรอบ รันรอบที่ 2 ซ้ำ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab53\cronshow.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\cron\jobs.json → hermes-data\cron\output\<job>\*.md
   - ① **CMD (cmd.exe) → lab53\cronshow.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD (บท 30)
   - ② **lab53\cronshow.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin
   - ④ **python3 ใน container (user hermes) → hermes-data\cron\jobs.json** (หา id ของงานจากชื่อ): python3 ใน container (user hermes) → hermes-data\cron\jobs.json
   - ⑤ **python3 ใน container (user hermes) → hermes-data\cron\output\<job>\*.md** (อ่านไฟล์ .md ล่าสุด): `save_job_output()` `cron/jobs.py:3321` เขียนไว้ทุกรอบ
   - ⑥ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 22: แก้สต๊อก: นมข้นจืดเหลือ 3

1. **ทำไปเพื่ออะไร:** สร้างเหตุการณ์จริงให้ทั้งสองงานเห็น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab53\stock.csv
   ```

   **คำสั่งนี้ทำอะไร:** เปิด stock.csv เดิมเพื่อแก้ตัวเลขนมข้นจืดจาก 10 เป็น 3

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab53\stock.csv` (v2) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. มีแค่บรรทัดนมข้นจืดที่เปลี่ยน
   2. 3 ต่ำกว่าขั้นต่ำ 10 จึงต้องสั่ง (10 x 2) - 3 = 17

   ```csv
   สินค้า,เหลือ,ขั้นต่ำ,สถานะ
   กาแฟคั่วกลาง 250g,24,10,ขายอยู่
   นมข้นจืด,3,10,ขายอยู่
   แก้วกระดาษ 12oz,180,100,ขายอยู่
   ไซรัปวานิลลา,0,5,เลิกขาย
   ฝาแก้ว 12oz,150,100,ขายอยู่
   ```

   **ส่วนที่เปลี่ยน:**
   ```diff
     กาแฟคั่วกลาง 250g,24,10,ขายอยู่
   - นมข้นจืด,10,10,ขายอยู่
   + นมข้นจืด,3,10,ขายอยู่
     แก้วกระดาษ 12oz,180,100,ขายอยู่
   ```

   **ต่างจากเวอร์ชันเก่ายังไง:** เปลี่ยนตัวเลขเดียว: เหลือ 10 → 3 · ผลคือ lab53-low จะเริ่มเตือน และตัวเฝ้าจะเห็นว่าข้อมูลเปลี่ยน

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab53/stock.csv` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: แก้ไฟล์ `lab53\stock.csv`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ มีเนื้อหาเดิมอยู่ ให้แก้เฉพาะส่วนที่ไฮไลต์หรือวางทับทั้งไฟล์ หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: กด Ctrl+Z ใน VS Code แล้ว Save
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab53\stock.csv
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab53\stock.csv** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab53/stock.csv` ทันที

#### ขั้นที่ 23: รันรอบที่ 3 หลังสต๊อกเปลี่ยน 📋

1. **ทำไปเพื่ออะไร:** ให้ตัวเฝ้าเห็นการเปลี่ยนแปลงและปลุก Claude
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes cron run lab53-brief
   ```

   **คำสั่งนี้ทำอะไร:** สั่งงาน lab53-brief ให้รันเดี๋ยวนี้ ไม่ต้องรอ 08:00
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `cron run <ชื่อหรือ id>` = รันทันทีแล้วรอจนจบ (`_execute_job_now()` `tools/cronjob_tools.py:266`) ตารางเดิมไม่เปลี่ยน · **เรียก Claude ครั้งที่ 2** · เปลี่ยนอะไร: มีไฟล์ผลและห้องเพิ่มอย่างละ 1
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** หน้าจอเหมือนเดิมอีกครั้ง แต่รอบนี้ Claude ทำงานจริง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ดูผลในกล่องถัดไป

   ```text
   Triggered job: lab53-brief (lab53-brief)
     Next run: 2026-12-23T08:00:00+07:00
     Ran now: succeeded.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Ran now: succeeded.` | รันจบ | ✅ ต้องเหมือน | ดูไฟล์ผลเพื่อรู้ว่าเกิดอะไร |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `not running` = container หยุดอยู่ รัน `docker compose up -d` · ค้างนาน = Claude กำลังทำงาน รอได้ถึง 1-2 นาที · `Ran now: failed` = ดูสาเหตุด้วย `cron runs --limit 3` และ `errors.log`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → run_job() (cron/scheduler.py) → hermes-data\scripts\lab53_*.py → Claude (Anthropic API) → hermes-data\cron\output\<job>\*.md
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → run_job() (cron/scheduler.py)** (เรียก run_job() ทันที): `cron/scheduler.py:2434`
   - ⑥ **run_job() (cron/scheduler.py) → hermes-data\scripts\lab53_*.py** (รันตัวเฝ้า lab53_stock.py ก่อน): `_apply_monitor_gate()` `cron/scheduler.py:1497`
   - ⑦ **run_job() (cron/scheduler.py) → Claude (Anthropic API)** (ส่ง prompt + skill + ตารางสต๊อกให้ Claude): `_build_job_prompt()` `cron/scheduler_prompt.py:310`
   - ⑧ **Claude (Anthropic API) → run_job() (cron/scheduler.py)** (คำตอบ): Claude (Anthropic API) → run_job() (cron/scheduler.py)
   - ⑨ **run_job() (cron/scheduler.py) → hermes-data\cron\output\<job>\*.md** (เก็บคำตอบลงไฟล์): deliver = local จึงไม่ส่งเข้าแชต
   - ⑩ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 24: อ่าน diff และรายการที่ต้องสั่ง 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า Hermes บอก Claude ว่าอะไรเปลี่ยน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - last lab53-brief < lab53\cronshow.py
   ```

   **คำสั่งนี้ทำอะไร:** พิมพ์ผลรอบล่าสุดของ lab53-brief
4. **อธิบาย:** ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · คำตอบเป็นของ mock · Claude จริงใช้คำต่างได้ แต่ตัวเลข 17 ต้องตรง · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** Hermes แนบ diff ให้ Claude แล้ว Claude สั่งนมข้นจืด 17

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `MONITOR CHANGE DETECTED` = หัวข้อที่ Hermes ใส่ใน prompt เอง
   - บรรทัด `-` คือของเก่า `+` คือของใหม่ เหมือน git diff
   - ใต้ `## Response` คือรายการสั่งซื้อ

   ```text
   lab53-brief/2026-12-22_10-54-01.md  (3 ไฟล์)
   ## MONITOR CHANGE DETECTED
   
   The monitored source's output changed since the last run.
   
   ### Diff (previous → current)
   
   ```diff
   --- previous
   +++ current
   @@ -1,5 +1,5 @@
    กาแฟคั่วกลาง 250g | เหลือ 24 | ขั้นต่ำ 10 | ขายอยู่
   -นมข้นจืด | เหลือ 10 | ขั้นต่ำ 10 | ขายอยู่
   +นมข้นจืด | เหลือ 3 | ขั้นต่ำ 10 | ขายอยู่
    แก้วกระดาษ 12oz | เหลือ 180 | ขั้นต่ำ 100 | ขายอยู่
    ไซรัปวานิลลา | เหลือ 0 | ขั้นต่ำ 5 | เลิกขาย
    ฝาแก้ว 12oz | เหลือ 150 | ขั้นต่ำ 100 | ขายอยู่
   ```
   
   ## Response
   
   ต้องสั่งซื้อ:
   - นมข้นจืด: เหลือ 3 ขั้นต่ำ 10 → สั่ง 17
   เปลี่ยนจากครั้งก่อน: นมข้นจืด 10 → 3 (mock reply)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `MONITOR CHANGE DETECTED` | ตัวเฝ้าเห็นว่าผลต่าง | ✅ ต้องเหมือน | `check_monitor()` `cron/monitor.py:155` |
   | 2 | `+นมข้นจืด | เหลือ 3` | บรรทัดที่เปลี่ยน | ✅ ต้องเหมือน | มาจากการแก้ stock.csv |
   | 3 | `สั่ง 17` | คำตอบที่ถูก | ✅ ต้องเหมือน | (10 x 2) - 3 ตาม skill |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ยังเป็น `no_change` = ยังไม่ได้กด Ctrl+S ที่ stock.csv แก้แล้วรันรอบที่ 3 ซ้ำ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab53\cronshow.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\cron\jobs.json → hermes-data\cron\output\<job>\*.md
   - ① **CMD (cmd.exe) → lab53\cronshow.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD (บท 30)
   - ② **lab53\cronshow.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin
   - ④ **python3 ใน container (user hermes) → hermes-data\cron\jobs.json** (หา id ของงานจากชื่อ): python3 ใน container (user hermes) → hermes-data\cron\jobs.json
   - ⑤ **python3 ใน container (user hermes) → hermes-data\cron\output\<job>\*.md** (อ่านไฟล์ .md ล่าสุด): `save_job_output()` `cron/jobs.py:3321` เขียนไว้ทุกรอบ
   - ⑥ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 25: รอ 2-3 นาที แล้วอ่านคำเตือนของ lab53-low 📋

1. **ทำไปเพื่ออะไร:** เห็นว่างานที่ไม่ใช้ Claude เตือนได้เอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - last lab53-low < lab53\cronshow.py
   ```

   **คำสั่งนี้ทำอะไร:** พิมพ์ผลรอบล่าสุดของ lab53-low
4. **อธิบาย:** ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** โปรแกรมล้วนเตือนของขาดได้ โดยไม่มี token

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ข้อความนี้คือสิ่งที่ lab53_low.py พิมพ์ออกมาตรง ๆ
   - ไม่มีไซรัปวานิลลา เพราะเลิกขายแล้ว (กับดักที่ 2)

   ```text
   lab53-low/2026-12-22_10-55-24.md  (2 ไฟล์)
   ของใกล้หมด (ต่ำกว่าขั้นต่ำ):
   - นมข้นจืด: เหลือ 3 (ขั้นต่ำ 10)
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `- นมข้นจืด: เหลือ 3 (ขั้นต่ำ 10)` | ของที่ต้องเตือน | ✅ ต้องเหมือน | `_run_no_agent_job()` `cron/scheduler.py:1450` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ยัง `silent` = รอบใหม่ยังไม่มา งานนี้ห่างกันราว 2 นาที รอแล้วรันซ้ำ
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab53\cronshow.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\cron\jobs.json → hermes-data\cron\output\<job>\*.md
   - ① **CMD (cmd.exe) → lab53\cronshow.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD (บท 30)
   - ② **lab53\cronshow.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin
   - ④ **python3 ใน container (user hermes) → hermes-data\cron\jobs.json** (หา id ของงานจากชื่อ): python3 ใน container (user hermes) → hermes-data\cron\jobs.json
   - ⑤ **python3 ใน container (user hermes) → hermes-data\cron\output\<job>\*.md** (อ่านไฟล์ .md ล่าสุด): `save_job_output()` `cron/jobs.py:3321` เขียนไว้ทุกรอบ
   - ⑥ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 26: วางคำสั่งภาษาคน p1-friday.txt

1. **ทำไปเพื่ออะไร:** ลองให้ Hermes ตั้งงานจากประโยคธรรมดา
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab53\p1-friday.txt
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ p1-friday.txt เพื่อวางคำสั่ง

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab53\p1-friday.txt` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. บอกวันเวลา ข้อความ ชื่องาน และที่เก็บผล
   2. สั่งชัดว่ายังไม่ต้องรัน และให้ตอบวันที่ครั้งถัดไป เพื่อตรวจได้

   ```text
   ช่วยตั้งงานตามเวลาใน Hermes ให้หน่อย: ทุกวันศุกร์ 17:00 เตือนฉันว่า "นับสต๊อกจริงแล้วแก้ stock.csv"
   ตั้งชื่องานว่า lab53-friday ให้เก็บผลไว้ในเครื่อง (deliver เป็น local) ยังไม่ต้องรันตอนนี้
   เสร็จแล้วตอบสั้น ๆ ว่างานจะรันครั้งถัดไปวันที่เท่าไร เวลาอะไร
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab53/p1-friday.txt` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab53\p1-friday.txt`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab53\p1-friday.txt`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab53\p1-friday.txt
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab53\p1-friday.txt** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab53/p1-friday.txt` ทันที

#### ขั้นที่ 27: สั่งในแชตให้ Hermes ตั้งงานเอง 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า Claude แปลภาษาคนเป็นงาน cron ผ่าน tool
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes chat --query-file /opt/data/lab53/p1-friday.txt --format stream-json > D:\hermes-learn\hermes-data\lab53\results\c1-friday.jsonl
   ```

   **คำสั่งนี้ทำอะไร:** ส่งคำสั่งในไฟล์ให้ Claude แล้วเก็บบันทึกลง c1-friday.jsonl
4. **อธิบาย:** `chat --query-file` = คุยแบบถามครั้งเดียว (บท 49) · `--format stream-json` = 1 เหตุการณ์ต่อบรรทัด · **เรียก Claude ครั้งที่ 3** · เปลี่ยนอะไร: เพิ่มงาน lab53-friday และไฟล์ผล 1 ไฟล์
5. **ผลที่ควรเห็น:** บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `c1-friday.jsonl` (ตัดบรรทัดยาว) · (ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** Claude แปล "ทุกวันศุกร์ 17:00" เป็น `0 17 * * 5` แล้วตั้งงานเอง

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `tool_search` = ค้นหา tool ที่ถูกซ่อนไว้ก่อน
   - `cronjob_manage` = tool ตั้งเวลา `input` คือสิ่งที่ Claude กรอก
   - บรรทัด `result` มีคำตอบและยอด token (mock)

   ```text
   {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1797911774888}
   {"type": "text", "text": "กำลังทำ (mock)", "timestamp": 1797911775951}
   {"type": "tool_use", "name": "tool_search", "tool_call_id": "toolu_01Mock634c6d81", "input": {"queries": ["schedule cron job"]}, "timestamp": 1797911776022}
   {"type": "tool_result", "name": "tool_search", "tool_call_id": "toolu_01Mock634c6d81", "output": "{\"queries\": [\"schedule cron job\"], \"total_available\": 7, \"results\": [{\"query\": \"schedule cron job\", \"matches\": [\"cronjob_manage\"]}], \"tools\": {…
   {"type": "text", "text": "\n\nกำลังทำ (mock)", "timestamp": 1797911776108}
   {"type": "tool_use", "name": "cronjob_manage", "tool_call_id": "toolu_01Mock61f0ea9d", "input": {"action": "create", "name": "lab53-friday", "schedule": "0 17 * * 5", "deliver": "local", "prompt": "เตือนผู้ใช้ว่า \"นับสต๊อกจริงแล้วแก้ stock.csv\""}, "timestam…
   {"type": "tool_result", "name": "cronjob_manage", "tool_call_id": "toolu_01Mock61f0ea9d", "output": "{\n  \"success\": true,\n  \"job_id\": \"f2ff8abac65d\",\n  \"name\": \"lab53-friday\",\n  \"skill\": null,\n  \"skills\": [],\n  \"schedule\": \"0 17 * * 5\"…
   {"type": "text", "text": "\n\nตั้งงาน lab53-friday แล้วครับ รันครั้งถัดไป 2026-12-25T17:00:00 (mock reply)", "timestamp": 1797911776295}
   {"type": "result", "session_id": "local-ba432f27…", "exit_code": 0, "text": "ตั้งงาน lab53-friday แล้วครับ รันครั้งถัดไป 2026-12-25T17:00:00 (mock reply)", "tokens": {"input": 32567, "output": 232, "total": 32799, "cache_read": 20720, "cache_write": 10463}, "duration_ms": 1502, "timestamp": 1797911776390}
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `"name": "cronjob_manage"` | tool ที่สร้างงาน | ✅ ต้องเหมือน | `CRONJOB_SCHEMA` `tools/cronjob_tools.py:1145` |
   | 2 | `"schedule": "0 17 * * 5"` | ศุกร์ 17:00 | ✅ ต้องเหมือน | ช่องสุดท้าย 5 = วันศุกร์ |
   | 3 | `"type": "result"` | คำตอบและยอด token | 🔀 ต่างได้ | ตัวเลขเป็นของ mock |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไฟล์ว่าง = ดูข้อความบนจอ มักเป็น API key (บท 21) · Claude ถามกลับแทนที่จะตั้งงาน = จดลง diff.md แล้วสั่งซ้ำ · undo: `docker compose exec -T hermes hermes cron remove lab53-friday`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → hermes (CLI ใน container) → hermes-data\lab53\p1-friday.txt → gateway (agent loop ใน container) → Claude (Anthropic API) → hermes-data\cron\jobs.json → hermes-data\lab53\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): `>` ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:
   - ② **docker compose (CLI) → hermes (CLI ใน container)** (exec เข้า container (-T ไม่ขอ TTY)): ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)
   - ③ **hermes (CLI ใน container) → hermes-data\lab53\p1-friday.txt** (อ่าน prompt จากไฟล์ (--query-file)): `hermes_cli/main_query_file.py:9` (บท 49)
   - ④ **hermes (CLI ใน container) → gateway (agent loop ใน container)** (ส่งงานให้ gateway (ห้องใหม่)): source = `oneshot` (บท 50)
   - ⑤ **gateway (agent loop ใน container) → Claude (Anthropic API)** (ส่ง system prompt + รายการ tool + ข้อความ): gateway (agent loop ใน container) → Claude (Anthropic API)
   - ⑥ **Claude (Anthropic API) → gateway (agent loop ใน container)** (เรียก tool_search หา tool ตั้งเวลา): tool นี้ไม่ได้อยู่ในรายการแรก ต้องค้นก่อน (บท 41)
   - ⑦ **gateway (agent loop ใน container) → hermes-data\cron\jobs.json** (cronjob_manage สร้างงาน): schema: `tools/cronjob_tools.py:1145`
   - ⑧ **hermes (CLI ใน container) → hermes-data\lab53\results\ (ผลทดลอง)** (ใบบันทึกลงไฟล์): `emit_result()` `hermes_cli/stream_json.py:87` (บท 49-50)

#### ขั้นที่ 28: อ่านคำตอบของ Claude แบบอ่านง่าย 📋

1. **ทำไปเพื่ออะไร:** ตรวจคำตอบและวันที่ได้จากข้อความจริง ไม่ต้องไล่หาใน JSON
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - lab53 < lab50\answer.py
   ```

   **คำสั่งนี้ทำอะไร:** อ่านไฟล์ .jsonl ที่มีอยู่แล้ว แล้วพิมพ์คำตอบของ Claude เป็นข้อความ
4. **อธิบาย:** ใช้สคริปต์ `lab50\answer.py` ซ้ำ (**สร้างไว้ในบท 50 กล่องที่ 27** เป็นกล่องที่เพิ่มทีหลัง ถ้ายังไม่มีไฟล์ให้สร้างก่อน) · `lab53` = โฟลเดอร์ผลที่จะอ่าน · ไม่เรียก Claude · เปลี่ยนอะไร: เขียน `results\answers.md` ทับทุกครั้ง
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ตัวอย่างคำตอบแบบอ่านง่าย (<b>เป็นคำตอบของ mock</b> ถ้อยคำของ Claude จริงจะต่าง) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** Claude บอกว่าตั้งงานแล้ว พร้อมวันเวลาของรอบแรก

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `=== ชื่อไฟล์ ===` = 1 แชต เรียงตามเวลาที่เขียนไฟล์
   - `exit_code: 0` = งานจบปกติ · `tool ที่ใช้: -` = ไม่ได้ใช้ tool
   - ใต้ `คำตอบ:` = `result.text` คำตอบเต็มของ Claude
   - ตรวจ 2 อย่าง: ชื่องานเป็น `lab53-friday` และวันที่ในคำตอบเป็นวันศุกร์ เวลา 17:00
   - คำตอบเป็นแค่คำพูดของ Claude หลักฐานว่าตั้งงานจริงคือกล่องถัดไป

   ```text
   # คำตอบของ Hermes ใน lab53 (อ่านจาก results\*.jsonl ไม่ได้เรียก Claude)
   
   === c1-friday.jsonl ===
   session: local-ba432f27…   exit_code: 0
   tool ที่ใช้: tool_search, cronjob_manage
   คำตอบ:
     ตั้งงาน lab53-friday แล้วครับ รันครั้งถัดไป 2026-12-25T17:00:00 (mock reply)
   
   บันทึกคำตอบลง /opt/data/lab53/results/answers.md แล้ว
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `tool ที่ใช้: tool_search, cronjob_manage` | ใช้ tool ตั้งเวลาจริง | ≈ ใกล้เคียง | ไม่มี `cronjob_manage` = Claude แค่พูดว่าตั้งแล้ว |
   | 2 | `lab53-friday` | ชื่องานที่สั่ง | ≈ ใกล้เคียง | มาจาก p1-friday.txt |
   | 3 | `17:00` | เวลาที่ Claude บอก | ≈ ใกล้เคียง | เทียบกับ Next run ในกล่องถัดไป |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `The system cannot find the file specified.` = ยังไม่มี `lab50\answer.py` ให้สร้างตามบท 50 กล่องที่ 27 · มีแค่บรรทัดหัวข้อ = ไม่มีไฟล์ .jsonl ที่ชื่อตรง หรือพิมพ์ชื่อ lab ผิด · `ไม่มีบรรทัด result (งานไม่จบ)` = แชตนั้นหยุดกลางทาง ให้รันกล่องแชตนั้นใหม่ · undo: `del D:\hermes-learn\hermes-data\lab53\results\answers.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab50\answer.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\lab53\results\c1-friday.jsonl → hermes-data\lab53\results\answers.md
   - ① **CMD (cmd.exe) → lab50\answer.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD (บท 30)
   - ② **lab50\answer.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin
   - ④ **python3 ใน container (user hermes) → hermes-data\lab53\results\c1-friday.jsonl** (อ่านใบบันทึก หยิบบรรทัด tool_use และ result): เขียนไว้โดย `emit_result()` `hermes_cli/stream_json.py:87`
   - ⑤ **python3 ใน container (user hermes) → hermes-data\lab53\results\answers.md** (เก็บคำตอบเป็นไฟล์): python3 ใน container (user hermes) → hermes-data\lab53\results\answers.md
   - ⑥ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 29: ดูงานทั้งหมดที่ตั้งไว้ 📋

1. **ทำไปเพื่ออะไร:** เทียบ 3 งานในหน้าเดียว และจับผิดวันที่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes cron list
   ```

   **คำสั่งนี้ทำอะไร:** แสดงงานตามเวลาทุกงานที่เปิดอยู่
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `cron list` = อ่าน jobs.json มาจัดหน้า · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** มี 3 งาน: ไม่ใช้ Claude, ใช้ Claude แบบมีตัวเฝ้า และงานที่ Claude ตั้งให้

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - งานแรก `Mode: no-agent` = ไม่เสีย token
   - งานที่สอง `Changed` = ครั้งล่าสุดที่ข้อมูลเปลี่ยน
   - งานที่สามยังไม่มี `Last run` เพราะยังไม่ถึงวันศุกร์

   ```text
   ┌─────────────────────────────────────────────────────────────────────────┐
   │                         Scheduled Jobs (profile: default)               │
   └─────────────────────────────────────────────────────────────────────────┘
   
     0c86c62838b1 [active]
       Name:      lab53-low
       Schedule:  every 1m
       Repeat:    ∞
       Next run:  2026-12-22T10:56:24.478682+07:00
       Deliver:   local
       Script:    lab53_low.py
       Mode:      no-agent (script stdout delivered directly)
       Last run:  2026-12-22T10:55:24.478682+07:00  ok
       Dispatch:  on time (scheduled 2026-12-22T10:54:24.480867+07:00)
       Execution: completed  cac31cad88bd45b1bdb9cf28e2024d6f
   
     39cebb39cb5f [active]
       Name:      lab53-brief
       Schedule:  0 8 * * 1-5
       Repeat:    ∞
       Next run:  2026-12-23T08:00:00+07:00
       Deliver:   local
       Skills:    stock-brief
       Monitor:   lab53_stock.py (agent runs only on output change)
       Changed:   2026-12-22T10:54:01.392449+07:00
       Last run:  2026-12-22T10:54:01.911237+07:00  ok
       Execution: completed  5c50a660df3842aeb05a308603c8f204
   
     f2ff8abac65d [active]
       Name:      lab53-friday
       Schedule:  0 17 * * 5
       Repeat:    ∞
       Next run:  2026-12-25T17:00:00+07:00
       Deliver:   local
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `Dispatch:  on time` | รันตรงนัด (ช้าไม่เกินที่ยอมรับ) | ✅ ต้องเหมือน | `_classify_dispatch_lateness()` ใน `cron/jobs.py` |
   | 2 | `Changed:` | ตัวเฝ้าเห็นการเปลี่ยนครั้งล่าสุด | 🔀 ต่างได้ | ตรงกับรอบที่ 3 |
   | 3 | `Schedule:  0 17 * * 5` | งานจากแชต | ✅ ต้องเหมือน | ตรวจว่า Next run เป็นวันศุกร์จริง |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไม่มี lab53-friday = Claude ยังไม่ได้ตั้ง ดู tool ใน c1-friday.jsonl
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\cron\jobs.json** (อ่านสมุดนัด): hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 30: ปิด Hermes แล้วรอ 5 นาที

1. **ทำไปเพื่ออะไร:** จำลองคอมพิวเตอร์ที่ปิดอยู่ตอนถึงเวลานัด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose stop
   ```

   **คำสั่งนี้ทำอะไร:** หยุด container โดยไม่ลบข้อมูล
4. **อธิบาย:** `stop` = หยุดเฉย ๆ (บท 11) · gateway หยุด นาฬิกา cron จึงหยุดด้วย · จับเวลา 5 นาทีแล้วค่อยไปกล่องถัดไป · เปลี่ยนอะไร: Hermes ปิดชั่วคราว
5. **ผลที่ควรเห็น:** `Stopped` · ชื่อ container ในตัวอย่างเขียนให้ตรงเครื่องคุณ · ยังไม่ได้ทดสอบบน Windows
   ```text
    Container hermes-learn-hermes-1 Stopped
   ```
6. **ถ้า error:** undo: `docker compose up -d`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → cron ticker (thread ใน gateway)
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง stop): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (หยุด container): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → cron ticker (thread ใน gateway)** (นาฬิกา cron หยุดตาม): ticker เป็น thread ใน gateway ไม่มีใครเดินแทน

#### ขั้นที่ 31: เปิด Hermes กลับมา แล้วรออีก 2 นาที

1. **ทำไปเพื่ออะไร:** ให้ cron เจอว่าตัวเองพลาดนัด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิด container เดิมขึ้นมา
4. **อธิบาย:** บท 11 · รอ 2 นาทีให้ gateway บูตเสร็จและนาฬิกาตื่นรอบแรก · เปลี่ยนอะไร: Hermes กลับมาทำงาน
5. **ผลที่ควรเห็น:** `Started` · ยังไม่ได้ทดสอบบน Windows
   ```text
    Container hermes-learn-hermes-1 Started
   ```
6. **ถ้า error:** `error during connect` = เปิด Docker Desktop ก่อน
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → cron ticker (thread ใน gateway) → hermes-data\cron\jobs.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (สั่ง up): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (เริ่ม container เดิม): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **cron ticker (thread ใน gateway) → hermes-data\cron\jobs.json** (ตื่นมาเจอนัดที่เลยเวลา): `get_due_jobs()` `cron/jobs.py:2836` → `fast_forward_missed_recurring()` `cron/missed_runs.py:78`

#### ขั้นที่ 32: 🔀 ลองอีกแบบ: ดูสมุดลงเวลาหลังปิดเครื่อง 📋

> 🤔 **ทายก่อนรัน:** ถ้าเครื่องปิดอยู่ตอนถึงเวลานัด งานหายไหม

1. **ทำไปเพื่ออะไร:** เห็นว่ารอบที่พลาดถูกยุบเป็นรอบเดียว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes cron runs --limit 6
   ```

   **คำสั่งนี้ทำอะไร:** แสดง 6 รอบล่าสุดของทุกงาน ใหม่สุดอยู่บน
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `cron runs` = อ่าน `executions.db` (`cron_runs()` `hermes_cli/cron.py:345`) · `--limit 6` = 6 แถว · ถ้าจะดูงานเดียวต้องใส่ **id** ใส่ชื่อจะได้ `No cron execution attempts recorded.` · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** พลาดหลายนัด แต่รันชดเชยแค่ 1 รอบ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - แถว `missed` = นัดที่พลาด พร้อมจำนวนและเหตุผล
   - แถว `completed` ถัดขึ้นมา = รอบชดเชย 1 รอบ แล้วกลับสู่ปกติ
   - `source=direct` = รอบที่คุณสั่งเองด้วย `cron run`

   ```text
   f48153b17d63411ab3063d9f2cdb4c04  completed  job=0c86c62838b1  source=builtin  2026-12-22T11:01:47.983550+07:00
   70ab59b36fdb47cdb4155f1ac3665081  missed     job=0c86c62838b1  source=scheduler  2026-12-22T11:01:47.931132+07:00
       missed ×5 (collapsed into one catch-up run)
   cac31cad88bd45b1bdb9cf28e2024d6f  completed  job=0c86c62838b1  source=builtin  2026-12-22T10:55:24.404493+07:00
   5c50a660df3842aeb05a308603c8f204  completed  job=39cebb39cb5f  source=direct  2026-12-22T10:54:00.670929+07:00
   fe652cb72996435e9f0326984d2751ba  completed  job=39cebb39cb5f  source=direct  2026-12-22T10:53:56.149624+07:00
   2a2e7231222849a88265cac7683c1340  completed  job=39cebb39cb5f  source=direct  2026-12-22T10:53:47.396476+07:00
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `missed` | นัดที่ไม่ได้รัน | ✅ ต้องเหมือน | `cron/missed_runs.py:114` |
   | 2 | `collapsed into one catch-up run` | ยุบเป็นรอบเดียว | ✅ ต้องเหมือน | กันงานรัวหลังเปิดเครื่อง ปิดได้ด้วย `cron.catch_up_missed` (`hermes_cli/config_defaults.py:1743`) |
   | 3 | `source=builtin` | นาฬิกาเป็นคนสั่ง | ✅ ต้องเหมือน | ต่างจาก direct |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)

   **เทียบกับขั้นที่ 13 (แบบหลัก):**

   | ดูที่ | ขั้นที่ 13 แบบหลัก | ขั้นนี้ ลองอีกแบบ |
   |---|---|---|
   | gateway | เปิดตลอด | ปิด 5 นาที |
   | รอบที่ควรมี | ตามตาราง | พลาดหลายรอบ |
   | สิ่งที่ Hermes ทำ | รันทีละรอบ | จด `missed` แล้วรันชดเชย 1 รอบ |

   **ได้เรียนรู้อะไรจากการเทียบ:** เปิดเครื่องมาแล้วได้ผลล่าสุด 1 ชุด ไม่ใช่กองงานค้าง
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไม่มีแถว `missed` = ปิดไม่นานพอ (ต้องเกิน 2 นาที) ทำสองกล่องก่อนหน้าใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\cron\executions.db
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\cron\executions.db** (อ่านสมุดลงเวลา): `record_missed_occurrences()` `cron/executions.py:389`
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 33: ทำตาราง token 📋

1. **ทำไปเพื่ออะไร:** เห็นว่ารอบไหนเสีย token รอบไหนฟรี
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T -u hermes hermes python3 - tokens < lab53\cronshow.py
   ```

   **คำสั่งนี้ทำอะไร:** รวม token ของทุกห้องในบทนี้ แล้วบันทึกเป็น tokens.md
4. **อธิบาย:** `tokens` = โหมดตาราง · ไม่เรียก Claude · เปลี่ยนอะไร: เขียน `lab53\results\tokens.md`
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ตัวเลข token เป็นของ mock · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** 3 ห้องเสีย token 1 ห้องเป็น 0 และ lab53-low ไม่มีห้องเลย

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - แถวที่มี `cron` = ห้องที่งานตามเวลาเปิดเอง
   - รอบที่ 2 เป็น 0 ทุกช่อง = ตัวเฝ้าหยุดไว้ก่อนถึง Claude
   - ด้านล่างนับรอบทั้งหมด: lab53-low หลายรอบแต่ไม่มีในตาราง token

   ```text
   # ผลการใช้ token ของ lab53
   
   | ห้อง (session) | แหล่ง | รอบ Claude | ใหม่ | cache_read | cache_write | output |
   |---|---|---|---|---|---|---|
   | lab53-brief · Dec 22 10:53 | cron | 1 | 888 | 0 | 10,025 | 84 |
   | lab53-brief · Dec 22 10:53 #2 | cron | 0 | 0 | 0 | 0 | 0 |
   | lab53-brief · Dec 22 10:54 | cron | 1 | 1,058 | 10,025 | 0 | 81 |
   | c1-friday (สั่งในแชต) | oneshot | 3 | 1,384 | 20,720 | 10,463 | 232 |
   | รวม | | 5 | 3,330 | 30,745 | 20,488 | 397 |
   
   จำนวนรอบที่ cron รันจริง (นับจาก executions.db ไม่รวม missed):
   - lab53-low: 3 รอบ
   - lab53-brief: 3 รอบ
   
   บันทึกตารางนี้ลง /opt/data/lab53/results/tokens.md แล้ว
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `| 0 | 0 | 0 | 0 | 0 |` | รอบที่ข้อมูลไม่เปลี่ยน | ✅ ต้องเหมือน | มีห้องเปล่าถูกสร้าง แต่ไม่ได้เรียก Claude |
   | 2 | `c1-friday (สั่งในแชต)` | ห้องที่สั่งในแชต | 🔀 ต่างได้ | แพงสุดเพราะหลายรอบและมี tool |
   | 3 | `- lab53-low:` | จำนวนรอบที่ไม่เสีย token | 🔀 ต่างได้ | ขึ้นกับเวลาที่คุณเปิดทิ้งไว้ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** `No such file or directory ... results` = ยังไม่ได้สร้างโฟลเดอร์ results · ต้องรันก่อนลบงาน เพราะใช้ชื่องานจาก jobs.json
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → lab53\cronshow.py → docker compose (CLI) → python3 ใน container (user hermes) → hermes-data\state.db → hermes-data\cron\executions.db → hermes-data\lab53\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → lab53\cronshow.py** (CMD ส่งไฟล์เข้า stdin (<)): `<` เป็นของ CMD (บท 30)
   - ② **lab53\cronshow.py → docker compose (CLI)** (compose รับ stdin (-T)): `-T` = ไม่ขอ TTY จึงส่ง stdin ผ่านได้
   - ③ **docker compose (CLI) → python3 ใน container (user hermes)** (exec เป็น user hermes (-u hermes)): `python3 -` = อ่านโปรแกรมจาก stdin
   - ④ **python3 ใน container (user hermes) → hermes-data\state.db** (อ่านยอด token ของแต่ละห้อง): ตาราง sessions (บท 50)
   - ⑤ **python3 ใน container (user hermes) → hermes-data\cron\executions.db** (นับจำนวนรอบ): python3 ใน container (user hermes) → hermes-data\cron\executions.db
   - ⑥ **python3 ใน container (user hermes) → hermes-data\lab53\results\ (ผลทดลอง)** (เขียน tokens.md): python3 ใน container (user hermes) → hermes-data\lab53\results\ (ผลทดลอง)
   - ⑦ **python3 ใน container (user hermes) → CMD (cmd.exe)** (ผลขึ้นจอ): python3 ใน container (user hermes) → CMD (cmd.exe)

#### ขั้นที่ 34: ตรวจ agent.log: เรื่องที่ cron จดไว้ 📋

1. **ทำไปเพื่ออะไร:** ยืนยันทุกเหตุการณ์ในบทนี้จาก log จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -F -e 'completed successfully' -e 'monitor output unchanged' -e 'missed its scheduled time' /opt/data/logs/agent.log | tail -n 8"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ container ค้นบรรทัดที่ต้องการใน agent.log แล้วส่งกลับมาแค่ 8 บรรทัดท้าย
4. **อธิบาย:** `docker compose exec -T hermes` = รันคำสั่งใน container ที่รันอยู่ (`-T` ไม่ขอ TTY) · `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงไม่ตีความเอง ส่งต่อให้ container) · `grep -F -e '...'` = ค้นทั้งวลีแบบตัวอักษรตรง ๆ ใส่ `-e` ได้หลายวลี (เหมือน `findstr /c:`) · `tail -n 8` = เอาแค่ 8 บรรทัดท้าย = ของบทนี้ ไม่มีบรรทัดเก่าจากบทก่อน ๆ (CMD ไม่มี tail จึงใช้ของ container) อยากดูมากขึ้นให้เพิ่มเลข · `/opt/data/logs/agent.log` = ไฟล์เดียวกับ `D:\hermes-learn\hermes-data\logs\agent.log` (bind mount บท 13) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดจริงจาก cloud (ตัดบรรทัดยาว) · เวลาใน log เป็นเวลาของ container (UTC ช้ากว่าเวลาไทย 7 ชั่วโมง บท 49) · tail ตัดบรรทัดเก่าออกให้แล้ว (ถ้ารันหลังทำบทถัดไป จะเห็นบรรทัดของบทหลังแทน) · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** log เล่าเรื่องเดียวกับสมุดลงเวลา: ไม่เปลี่ยนก็งด, เปิดมาก็ชดเชย

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `completed successfully` = รอบที่ปลุก Claude จบแล้ว 1 รอบ
   - `monitor output unchanged` = สต๊อกไม่เปลี่ยน จึงไม่ปลุก Claude
   - `missed its scheduled time` = เจอว่าพลาดนัดหลังเปิดเครื่อง

   ```text
   2026-12-22 03:53:50,913 INFO cron.scheduler: Job 'lab53-brief' completed successfully
   2026-12-22 03:53:57,068 INFO cron.scheduler: Job '39cebb39cb5f': monitor output unchanged — suppressing agent run
   2026-12-22 03:54:01,588 INFO cron.scheduler: Job 'lab53-brief' completed successfully
   2026-12-22 04:01:47,834 INFO cron.jobs: Job 'lab53-low' missed its scheduled time (2026-12-22T10:56:24.478682+07:00, grace=120s). Running now; next run provisionally set to: 2026-12-22T11:02:47.823799+07:00 (re-anchored on comple…
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `monitor output unchanged` | รอบที่ 2 ถูกงด | ✅ ต้องเหมือน | ตรงกับ `no_change` ในกล่องที่รันซ้ำ |
   | 2 | `missed its scheduled time` | พลาดนัด และกำลังรันชดเชย | ✅ ต้องเหมือน | `cron/missed_runs.py:78` · grace=120s คือช้าได้ 2 นาที |
   | 3 | `completed successfully` | จบ 1 รอบ | ✅ ต้องเหมือน | `cron/scheduler.py:2520` |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ไม่มีบรรทัด = path ผิด หรือ log ถูกหมุนไปที่ `agent.log.1` · `service "hermes" is not running` = ยังไม่ได้เปิด Hermes (`docker compose up -d` กล่องที่ 3) · `tail: cannot open` / `No such file` = ยังไม่มี agent.log (Hermes ยังไม่เคยเขียน) หรือพิมพ์ชื่อไฟล์ผิด · ผลสั้นเกินไป มีบรรทัดของบทนี้ไม่ครบ = เพิ่มเลขหลัง `tail -n` · undo: ไม่มี (อ่านอย่างเดียว)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (grep / tail) → hermes-data\logs\agent.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · ทั้งก้อนในเครื่องหมายคำพูดส่งต่อให้ container
   - ② **docker compose (CLI) → sh ใน container (grep / tail)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (grep / tail)
   - ③ **sh ใน container (grep / tail) → hermes-data\logs\agent.log** (grep ค้นทั้งไฟล์): `/opt/data/logs/agent.log` = ไฟล์เดียวกับบน D:
   - ④ **sh ใน container (grep / tail) → CMD (cmd.exe)** (tail ส่งกลับแค่ 8 บรรทัดท้าย): log เก็บทุกบรรทัดตั้งแต่ติดตั้ง ถ้าค้นทั้งไฟล์จะได้ของทุกบทปนกัน tail เก็บไว้แค่ท้ายไฟล์ซึ่งเป็นของบทที่เพิ่งทำ · *เปรียบเทียบ:* เหมือนเปิดสมุดบันทึกแค่หน้าสุดท้าย แทนการอ่านทั้งเล่ม

#### ขั้นที่ 35: ตรวจ errors.log

1. **ทำไปเพื่ออะไร:** แน่ใจว่าไม่มีงานพังแบบเงียบ ๆ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes sh -c "grep -F -e 'ERROR' /opt/data/logs/errors.log | tail -n 5"
   ```

   **คำสั่งนี้ทำอะไร:** ให้ container ค้นบรรทัดที่ต้องการใน errors.log แล้วส่งกลับมาแค่ 5 บรรทัดท้าย
4. **อธิบาย:** `docker compose exec -T hermes` = รันคำสั่งใน container ที่รันอยู่ (`-T` ไม่ขอ TTY) · `sh -c "..."` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงไม่ตีความเอง ส่งต่อให้ container) · `grep -F -e '...'` = ค้นทั้งวลีแบบตัวอักษรตรง ๆ ใส่ `-e` ได้หลายวลี (เหมือน `findstr /c:`) · `tail -n 5` = เอาแค่ 5 บรรทัดท้าย ให้ดูวันที่หน้าบรรทัด เพราะถ้าบทนี้ไม่มี ERROR จะเห็นของบทเก่าแทน (CMD ไม่มี tail จึงใช้ของ container) อยากดูมากขึ้นให้เพิ่มเลข · `/opt/data/logs/errors.log` = ไฟล์เดียวกับ `D:\hermes-learn\hermes-data\logs\errors.log` (bind mount บท 13) · ไม่มีผล = ไม่มี ERROR · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ใน cloud ไม่มี ERROR ระหว่างทดลอง · งานที่พังจะขึ้น `failed` ใน `cron runs` ด้วย · ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีบรรทัด = ไม่มี ERROR)
   ```
6. **ถ้า error:** มีบรรทัดวันที่เก่า = มาจากบทก่อน ข้ามได้ · มี `cron` ในบรรทัดของวันนี้ = คัดลง diff.md · `service "hermes" is not running` = ยังไม่ได้เปิด Hermes (`docker compose up -d` กล่องที่ 3) · `tail: cannot open` / `No such file` = ยังไม่มี errors.log (Hermes ยังไม่เคยเขียน) หรือพิมพ์ชื่อไฟล์ผิด · ผลสั้นเกินไป มีบรรทัดของบทนี้ไม่ครบ = เพิ่มเลขหลัง `tail -n` · undo: ไม่มี (อ่านอย่างเดียว)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → sh ใน container (grep / tail) → hermes-data\logs\errors.log
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): อยู่ที่ `hermes-docker` · ทั้งก้อนในเครื่องหมายคำพูดส่งต่อให้ container
   - ② **docker compose (CLI) → sh ใน container (grep / tail)** (exec เข้า container (-T)): docker compose (CLI) → sh ใน container (grep / tail)
   - ③ **sh ใน container (grep / tail) → hermes-data\logs\errors.log** (grep ค้นทั้งไฟล์): `/opt/data/logs/errors.log` = ไฟล์เดียวกับบน D:
   - ④ **sh ใน container (grep / tail) → CMD (cmd.exe)** (tail ส่งกลับแค่ 5 บรรทัดท้าย): log เก็บทุกบรรทัดตั้งแต่ติดตั้ง ถ้าค้นทั้งไฟล์จะได้ของทุกบทปนกัน tail เก็บไว้แค่ท้ายไฟล์ซึ่งเป็นของบทที่เพิ่งทำ · *เปรียบเทียบ:* เหมือนเปิดสมุดบันทึกแค่หน้าสุดท้าย แทนการอ่านทั้งเล่ม

#### ขั้นที่ 36: เก็บ log เป็นไฟล์ผลทดลอง

1. **ทำไปเพื่ออะไร:** มีหลักฐานไว้เขียนบันทึกฝึกงาน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   findstr /c:"cron.scheduler: Job" /c:"cron.scheduler: Running" /c:"cron.jobs: Job" D:\hermes-learn\hermes-data\logs\agent.log > D:\hermes-learn\hermes-data\lab53\results\agent-cron.log
   ```

   **คำสั่งนี้ทำอะไร:** ค้นบรรทัดของบทนี้ทั้งไฟล์ แล้วเก็บลงไฟล์แทนการขึ้นจอ
4. **อธิบาย:** `findstr` = ค้นข้อความในไฟล์บน Windows (บท 25) · `/c:"..."` = ค้นทั้งวลี ใส่หลายอันได้ · ไฟล์นี้ยาวได้เพราะเก็บไว้เป็นหลักฐาน ไม่ต้องอ่านทั้งหมด · `>` = เขียนผลลงไฟล์แทนจอ · เปลี่ยนอะไร: มีไฟล์ `agent-cron.log`
5. **ผลที่ควรเห็น:** ยังไม่ได้ทดสอบบน Windows
   ```text
   (ไม่มีข้อความ = สำเร็จ)
   ```
6. **ถ้า error:** `The system cannot find the path` = ยังไม่มีโฟลเดอร์ results
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab53\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab53\results\ (ผลทดลอง)** (เขียน agent-cron.log): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 37: เก็บไฟล์ผลของทุกรอบ

1. **ทำไปเพื่ออะไร:** เก็บ output ไว้ก่อนลบงาน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   xcopy /s /i /y D:\hermes-learn\hermes-data\cron\output D:\hermes-learn\hermes-data\lab53\results\output
   ```

   **คำสั่งนี้ทำอะไร:** คัดลอกแฟ้มผลทุกงานไปไว้ใน results
4. **อธิบาย:** `xcopy` = คัดลอกทั้งโฟลเดอร์ (บท 23) · `/s` = รวมโฟลเดอร์ย่อย · `/i` = ปลายทางเป็นโฟลเดอร์ · `/y` = ทับโดยไม่ถาม · เปลี่ยนอะไร: มีสำเนาใน `results\output`
5. **ผลที่ควรเห็น:** จำนวนไฟล์ขึ้นกับเวลาที่เปิดทิ้งไว้ · ยังไม่ได้ทดสอบบน Windows
   ```text
   ... File(s) copied
   ```
6. **ถ้า error:** `0 File(s) copied` = path ต้นทางผิด
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab53\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab53\results\ (ผลทดลอง)** (คัดลอกไฟล์ .md ทุกรอบ): Windows (dir / type / findstr) อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ `/opt/data`)

#### ขั้นที่ 38: ลบงาน lab53-low

1. **ทำไปเพื่ออะไร:** หยุดงานที่รันทุกนาที
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes cron remove lab53-low
   ```

   **คำสั่งนี้ทำอะไร:** ลบงานเตือนของใกล้หมด
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · `cron remove <ชื่อ>` · ไฟล์ผลและ skill ไม่ถูกลบ · ไม่เรียก Claude · เปลี่ยนอะไร: ลบ 1 งานจาก jobs.json
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   ```text
   Removed job: lab53-low (lab53-low)
   ```
6. **ถ้า error:** `Failed to remove job: ... not found` = ลบไปแล้ว ดู `cron list` · มีชื่อซ้ำหลายงาน = ลบด้วย id
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\cron\jobs.json** (ลบแถวของงาน): hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 39: ลบงาน lab53-brief

1. **ทำไปเพื่ออะไร:** ไม่ให้ cron ปลุก Claude ในเช้าที่สต๊อกเปลี่ยน (มีค่าใช้จ่าย)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes cron remove lab53-brief
   ```

   **คำสั่งนี้ทำอะไร:** ลบงานสรุปสต๊อก
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · เหมือนกล่องก่อน · เปลี่ยนอะไร: ลบ 1 งาน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   ```text
   Removed job: lab53-brief (lab53-brief)
   ```
6. **ถ้า error:** `Failed to remove job: ... not found` = ลบไปแล้ว
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\cron\jobs.json** (ลบแถวของงาน): hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 40: ลบงาน lab53-friday

1. **ทำไปเพื่ออะไร:** งานนี้ไม่มีตัวเฝ้า ถ้าไม่ลบจะปลุก Claude และเสีย token ทุกวันศุกร์
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes cron remove lab53-friday
   ```

   **คำสั่งนี้ทำอะไร:** ลบงานเตือนวันศุกร์
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · เหมือนกล่องก่อน · เปลี่ยนอะไร: ลบ 1 งาน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ยังไม่ได้ทดสอบบน Windows
   ```text
   Removed job: lab53-friday (lab53-friday)
   ```
6. **ถ้า error:** `Failed to remove job: ... not found` = ชื่องานที่ Claude ตั้งอาจต่างไป ดู `cron list`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\cron\jobs.json** (ลบแถวของงาน): hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 41: ยืนยันว่าไม่มีงานค้าง 📋

1. **ทำไปเพื่ออะไร:** ปิดท้ายบทอย่างสะอาด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   docker compose exec -T hermes hermes cron list
   ```

   **คำสั่งนี้ทำอะไร:** แสดงงานที่ยังเหลือ
4. **อธิบาย:** `docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud · ถ้าคุณมีงานจากบทก่อน จะยังแสดงอยู่ ถูกต้องแล้ว · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** ไม่มีงาน lab53 เหลือ

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - ไม่มีงาน = cron ไม่ทำอะไรและไม่เสีย token

   ```text
   No scheduled jobs in profile 'default'.
   Create one with 'hermes cron create ...' or the /cron command in chat.
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `No scheduled jobs` | ไม่มีงานเหลือ | 🔀 ต่างได้ | ของคุณอาจมีงานเก่าอยู่ |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)
6. **ถ้า error:** ยังมีชื่อ lab53 = ลบซ้ำด้วย id
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → docker compose (CLI) → Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ① **CMD (cmd.exe) → docker compose (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `docker compose` บน Windows
   - ② **docker compose (CLI) → Docker Engine (WSL2)** (exec เข้า container ที่รันอยู่): compose คุยกับ Docker Engine ใน WSL2 ผ่าน API
   - ③ **Docker Engine (WSL2) → hermes shim (/opt/hermes/bin/hermes)** (เริ่มเป็น root แล้วสลับเป็น user hermes): `docker/hermes-exec-shim.sh:87` (บท 22)
   - ④ **hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)** (เริ่ม hermes CLI): hermes shim (/opt/hermes/bin/hermes) → hermes (CLI ใน container)
   - ⑤ **hermes (CLI ใน container) → hermes-data\cron\jobs.json** (อ่านสมุดนัด): hermes (CLI ใน container) → hermes-data\cron\jobs.json
   - ⑥ **hermes (CLI ใน container) → CMD (cmd.exe)** (ผลขึ้นจอ): stdout ของ exec ไหลกลับมาที่ CMD

#### ขั้นที่ 42: วางแบบให้คะแนน score.md

1. **ทำไปเพื่ออะไร:** ให้คะแนนผลทดลองของตัวเองด้วยเฉลยที่เขียนไว้ก่อน (แบบบท 49-52)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab53\results\score.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ score.md เพื่อวางแบบให้คะแนน แล้วติ๊ก/กรอกตามผลจริงของคุณ

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab53\results\score.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. K = นาฬิกาและไฟล์, M = ตัวเฝ้า, C/D = แชตและปิดเครื่อง, T/L/Z = token, log, เก็บกวาด
   2. คำตอบทุกข้อหาได้จากผลของกล่องก่อนหน้า ไม่ต้องรันใหม่
   3. คำถามท้าย 3 ข้อใช้เขียนบันทึกฝึกงานได้

   ```markdown
   # ให้คะแนนผลทดลองบท 53: cron

   วันที่ทดลอง: ____ · โมเดล: ____ (ดูใน `hermes-data\config.yaml` หัวข้อ model)

   ## ก. เฉลยให้ติ๊ก (ติ๊ก [x] ข้อที่ผลของคุณตรง)

   ส่วนนาฬิกาและไฟล์ (ดูจาก cron status, cronshow.py)
   - [ ] K1 `hermes cron status` บอกว่า Gateway is running และ Ticker heartbeat ไม่เกิน 60 วินาที
   - [ ] K2 lab53-low รันเองโดยคุณไม่ต้องสั่ง (แหล่งที่สั่ง = `builtin`) อย่างน้อย 1 รอบ
   - [ ] K3 รอบแรก ๆ ของ lab53-low เงียบ (`silent (empty output)`) ทั้งที่นมข้นจืดเหลือเท่าขั้นต่ำพอดี (กับดักที่ 1)
   - [ ] K4 หลังแก้ stock.csv lab53-low เตือน `นมข้นจืด: เหลือ 3` เอง และไม่มีไซรัปวานิลลาที่เลิกขายแล้ว (กับดักที่ 2)

   ส่วนตัวเฝ้า (monitor) กับ Claude
   - [ ] M1 รอบที่ 1 ของ lab53-brief Claude ตอบว่าไม่มีอะไรต้องสั่ง
   - [ ] M2 🔀 รอบที่ 2 (สต๊อกไม่เปลี่ยน) ขึ้น `no_change (agent run suppressed)`
   - [ ] M3 รอบที่ 3 มีหัวข้อ `MONITOR CHANGE DETECTED` และ diff เฉพาะบรรทัดนมข้นจืด
   - [ ] M4 รอบที่ 3 Claude สั่งนมข้นจืด 17 (10 x 2 - 3) และไม่สั่งไซรัปวานิลลา

   ส่วนสั่งในแชตและปิดเครื่อง (อ่านคำตอบด้วยกล่อง "อ่านคำตอบของ Claude แบบอ่านง่าย")
   - [ ] C1 มีงาน lab53-friday ใน cron list ตารางเป็นวันศุกร์ 17:00 และ Next run เป็นวันศุกร์ที่จะถึงจริง
   - [ ] D1 🔀 หลังปิด container 5 นาที มีแถว `missed` และรอบชดเชย (`completed`) แค่ 1 รอบ ไม่ใช่ 5 รอบ

   ส่วน token และ log
   - [ ] T1 ในตาราง token รอบที่ 2 ของ lab53-brief ใช้ 0 token
   - [ ] T2 ไม่มีห้องของ lab53-low ในตาราง token เลย ทั้งที่รันหลายรอบ
   - [ ] L1 agent.log มีบรรทัด `monitor output unchanged` 1 บรรทัด และ `missed its scheduled time` 1 บรรทัดของบทนี้
   - [ ] L2 errors.log ไม่มี ERROR จาก cron ระหว่างทดลอง
   - [ ] Z1 ลบงาน lab53 ครบ 3 งานแล้ว (`hermes cron list` ไม่มีชื่อ lab53)

   คะแนนเฉลย: ____ / 15

   ## ข. ความครบ

   ทำครบทุกกล่องไหม: ( ) ครบ  ( ) ขาดบางส่วน: ____  ( ) ขาดมาก

   ## ค. นาทีที่ต้องแก้เอง

   แก้เอง/รันซ้ำไปกี่นาที: ____ นาที · เพราะอะไร: ____

   ## ง. token (ตารางเต็มอยู่ใน results\tokens.md)

   รอบที่กิน token มากที่สุด: ____ · เพราะ: ____

   ## จ. คำถามสรุปท้าย (ตอบสั้น ๆ)

   1. งานแบบไหนควรเป็น `--no-agent` และงานแบบไหนควรปลุก Claude: ____
   2. ถ้า lab53_stock.py พิมพ์เวลาปัจจุบันด้วย จะเกิดอะไรกับค่า token: ____
   3. ถ้าปิดเครื่องช่วงที่งานต้องรัน เปิดมาแล้ว Hermes ทำอะไร: ____
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab53/results/score.md` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab53\results\score.md`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab53\results\score.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab53\results\score.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab53\results\score.md** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab53/results/score.md` ทันที

#### ขั้นที่ 43: วางใบสรุปความต่าง diff.md

1. **ทำไปเพื่ออะไร:** จดเฉพาะกล่องที่ผลของคุณต่างจากบท แทนการแปะ log ยาว ๆ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   code D:\hermes-learn\hermes-data\lab53\results\diff.md
   ```

   **คำสั่งนี้ทำอะไร:** เปิดไฟล์ใหม่ diff.md เพื่อจดกล่องที่ผลต่างในความหมาย

   **ไฟล์ที่ต้องสร้าง/วางทับ:** `D:\hermes-learn\hermes-data\lab53\results\diff.md` (v1) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S

   **โค้ดนี้ทำอะไร (ฉบับย่อ):**
   1. ถ้าทุกกล่องตรง ปล่อยไว้ตามเดิม (`ไม่มีกล่องที่ต่าง`)
   2. ถ้ามีกล่องที่ต่าง ลบบรรทัดนั้น แล้วคัดแบบฟอร์มใน comment มากรอก
   3. สิ่งที่ต้องจด: tool ที่เรียกต่าง, ไฟล์ที่เกิดหรือไม่เกิด, error, กับดักที่หลุด

   ```markdown
   # ผลที่ต่างจากบท 53

   วันที่: ____ · โมเดล: ____

   (ไม่ต้องจดความต่างของเลข token, เลข id, เวลา และถ้อยคำของ Claude ที่ความหมายเหมือนเดิม)

   ไม่มีกล่องที่ต่าง

   <!-- ถ้ามี ให้ลบบรรทัดบน แล้วคัดแบบนี้ 1 ชุดต่อ 1 กล่อง
   ## กล่องที่ __: ชื่อกล่อง
   - บทบอกว่า:
   - ผลจริง (เฉพาะบรรทัดที่ต่าง):
   - ข้อสังเกต:
   -->
   ```

4. **อธิบาย:** `code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `/opt/data/lab53/results/diff.md` (bind mount บท 13 ไฟล์เดียวกัน) · เปลี่ยนอะไร: มีไฟล์ใหม่ `lab53\results\diff.md`
5. **ผลที่ควรเห็น:** VS Code เปิดแท็บของไฟล์นี้ ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม
   ```text
   (ไม่มีข้อความใน CMD)
   ```
6. **ถ้า error:** `'code' is not recognized` = เปิด CMD ใหม่ (บท 03) · ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8 · undo: `del D:\hermes-learn\hermes-data\lab53\results\diff.md`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → VS Code → D:\hermes-learn\hermes-data\lab53\results\diff.md
   - ① **CMD (cmd.exe) → VS Code** (สั่งเปิดไฟล์): CMD (cmd.exe) → VS Code
   - ② **VS Code → D:\hermes-learn\hermes-data\lab53\results\diff.md** (คุณวางเนื้อหาแล้ว Save): VS Code เขียนไฟล์ลง D: ตรง ๆ · Hermes ใน container เห็นไฟล์เดียวกันที่ `/opt/data/lab53/results/diff.md` ทันที

#### ขั้นที่ 44: รวมผล 3 ไฟล์แปะกลับในข้อความเดียว 📋

1. **ทำไปเพื่ออะไร:** ส่งผลทั้งบทให้ Claude อัปเดต PR ครั้งเดียว ไม่ต้องแปะทีละกล่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   type D:\hermes-learn\hermes-data\lab53\results\diff.md D:\hermes-learn\hermes-data\lab53\results\tokens.md D:\hermes-learn\hermes-data\lab53\results\score.md
   ```

   **คำสั่งนี้ทำอะไร:** แสดง diff.md, tokens.md และ score.md ต่อกันบนจอ
4. **อธิบาย:** `type` รับหลายไฟล์ได้ และพิมพ์ชื่อไฟล์คั่นให้ (บท 01) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ตัวอย่างคือส่วนหัวของ score.md ที่ยังไม่กรอก ของคุณจะยาวกว่า · ยังไม่ได้ทดสอบบน Windows
   **สรุปผลใน 1 ประโยค:** 3 ไฟล์นี้คือผลทั้งบท: อะไรต่าง, ใช้ token เท่าไร, ได้กี่คะแนน

   **อ่านผลแบบง่าย (ทีละช่วง):**
   - `diff.md` = กล่องที่ผลต่างจากบท
   - `tokens.md` = ตัวเลข token จริง ใช้แทนตัวเลข mock ในบท
   - `score.md` = เฉลยที่ติ๊กแล้ว + คำตอบท้ายบท

   ```text
   # ให้คะแนนผลทดลองบท 53: cron
   
   วันที่ทดลอง: ____ · โมเดล: ____ (ดูใน `hermes-data\config.yaml` หัวข้อ model)
   
   ## ก. เฉลยให้ติ๊ก (ติ๊ก [x] ข้อที่ผลของคุณตรง)
   
   ส่วนนาฬิกาและไฟล์ (ดูจาก cron status, cronshow.py)
   - [ ] K1 `hermes cron status` บอกว่า Gateway is running และ Ticker heartbeat ไม่เกิน 60 วินาที
   - [ ] K2 lab53-low รันเองโดยคุณไม่ต้องสั่ง (แหล่งที่สั่ง = `builtin`) อย่างน้อย 1 รอบ
   - [ ] K3 รอบแรก ๆ ของ lab53-low เงียบ (`silent (empty output)`) ทั้งที่นมข้นจืดเหลือเท่าขั้นต่ำพอดี (กับดักที่ 1)
   - [ ] K4 หลังแก้ stock.csv lab53-low เตือน `นมข้นจืด: เหลือ 3` เอง และไม่มีไซรัปวานิลลาที่เลิกขายแล้ว (กับดักที่ 2)
   
   ...
   ```

   **อ่านผลทีละส่วน:**

   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |
   |---|---|---|---|---|
   | 1 | `K1 `hermes cron status`` | ข้อแรกของเฉลย | ✅ ต้องเหมือน | ติ๊กตามผลจริง |

   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, ตัวเลขจาก mock)
   📋 แปะผลนี้
6. **ถ้า error:** ภาษาไทยเพี้ยน = รัน `chcp 65001` (กล่องที่ 2) · `The system cannot find the file specified.` = ยังไม่ได้สร้างไฟล์นั้น ดูชื่อไฟล์ในบรรทัดก่อนหน้า
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → Windows (dir / type / findstr) → hermes-data\lab53\results\ (ผลทดลอง)
   - ① **CMD (cmd.exe) → Windows (dir / type / findstr)** (CMD เรียกโปรแกรมของ Windows): CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker
   - ② **Windows (dir / type / findstr) → hermes-data\lab53\results\ (ผลทดลอง)** (อ่าน 3 ไฟล์บน D:): Windows (dir / type / findstr) อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน `/opt/data`)

#### ขั้นที่ 45: กลับไปที่ repo บทเรียน

1. **ทำไปเพื่ออะไร:** ขั้นตอน GitHub ท้ายบทรันที่ repo บทเรียน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-docker` · ยังไม่ได้ทดสอบบน Windows
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```

   **คำสั่งนี้ทำอะไร:** ย้ายหน้าต่าง CMD ไปที่โฟลเดอร์ hermes-anatomy
4. **อธิบาย:** บท 08 · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้
5. **ผลที่ควรเห็น:** prompt เปลี่ยนเป็น
   ```text
   D:\hermes-learn\hermes-anatomy>
   ```
6. **ถ้า error:** undo: `cd /d D:\hermes-learn\hermes-docker`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy
   - ① **CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy** (เปลี่ยนโฟลเดอร์ปัจจุบัน): CMD (cmd.exe) → D:\hermes-learn\hermes-anatomy

## 6.1 ผลการใช้ token: ขั้นไหนกินมาก เพราะอะไร
ตัวเลขจาก `results\tokens.md` ใน cloud (mock) · **ของคุณจะต่าง แต่ลำดับควรคล้ายกัน** · คำสั่งดู token: กล่อง "ทำตาราง token"
| turn (เรียงจากแพงไปถูก) | prompt รวม (mock) | เพราะอะไร |
|---|---|---|
| c1-friday (สั่งตั้งงานในแชต) | 32,567 | 3 รอบ Claude: ค้น tool → สร้างงาน → ตอบ ทุกรอบส่ง prompt ทั้งก้อนใหม่ |
| lab53-brief รอบที่ 3 (สต๊อกเปลี่ยน) | 11,083 | 1 รอบ Claude · มี skill + diff + ตาราง |
| lab53-brief รอบที่ 1 (ครั้งแรก) | 10,913 | 1 รอบ Claude · มี skill + ตาราง ยังไม่มี diff |
| lab53-brief รอบที่ 2 (ไม่เปลี่ยน) | 0 | ตัวเฝ้างดปลุก Claude |
| lab53-low (ทุกรอบ) | 0 | โปรแกรมล้วน ไม่มีห้องใน state.db |
**สรุป:** ตั้งงานด้วยแชตแพงครั้งเดียว ส่วนงานที่รันทุกวันถูกลงมากเมื่อมีตัวเฝ้า · ไฟล์ผลทดลอง: `tokens.md`, `c1-friday.jsonl`, `answers.md`, `agent-cron.log`, `output\`, `score.md`, `diff.md`

## 6.2 ปัญหาและอุปสรรคที่เจอ
ปัญหาที่เจอจริงตอนทดลองใน cloud (2026-12-22) และข้อจำกัดของ Hermes ที่พบ · **ผลจาก Windows ที่คุณส่งกลับมาจะถูกเพิ่มในตารางนี้** ใช้เขียนบันทึกฝึกงานได้
| ปัญหา | เจอที่ | สาเหตุ | วิธีแก้ / ข้อสรุป |
|---|---|---|---|
| `every 1m` รันจริงห่างกันราว 2 นาที | cloud | นัดถัดไปนับจากตอนที่รอบก่อนจบ แล้วต้องรอนาฬิกาที่ตื่นทุก 60 วินาทีอีกรอบ (`cron/jobs.py:2430`, `:109`) | งานที่ต้องตรงเวลาใช้ cron expression แทน every เช่น `* * * * *` = ทุกนาทีตามนาฬิกา |
| `cron runs lab53-low` ขึ้นว่าไม่มีรอบเลย | cloud | คำสั่งนี้กรองด้วย id ตรง ๆ ไม่แปลชื่อให้ (`hermes_cli/cron.py:345`) ต่างจาก `cron run` และ `cron remove` | ใส่ id หรือไม่ใส่อะไรเลยแล้วใช้ `--limit` |
| รอบที่งดปลุก Claude ยังสร้างห้องเปล่าใน state.db | cloud | Hermes เปิดห้องตอนรับงานเข้าคิว (`gateway/session_cron.py:208`) ก่อนตรวจตัวเฝ้า | ห้องนั้น 0 token ไม่เสียเงิน แต่ทำให้รายการห้องยาวขึ้น |
| log ของงาน no-agent เขียนว่า `agent returned [SILENT]` | cloud | ใช้ข้อความ log ร่วมกับงานที่มี agent (`cron/scheduler.py:2984`) | ดู `Mode` ใน cron list ถ้าสงสัยว่าใช้ Claude ไหม |
| สคริปต์ต้องอยู่ใน `hermes-data\scripts` | ข้อจำกัด | `cron/scheduler_script.py:337` ปฏิเสธ path นอกโฟลเดอร์นี้ | วางสคริปต์ให้ถูกที่ ส่วนข้อมูลอยู่ที่อื่นได้ |
| ข้อจำกัดของการทดลองใน cloud | cloud | ไม่มี API key จริง คำตอบและ token มาจาก mock | รอผลจริงบน Windows แล้วแก้ตัวเลขในบท |

## 6.3 การทดลองเพิ่มที่น่าทำ (ถ้ามีเวลา)
| ลองอะไร | จะได้เห็นอะไร | วัดด้วย |
|---|---|---|
| (ทุกแถวให้ทำก่อนกล่องลบงาน) ให้ lab53_stock.py พิมพ์เวลาด้วย แล้ว `cron run` สองครั้ง | ตัวเฝ้าเสียเปล่า Claude ถูกปลุกทุกรอบ | cronshow.py tokens |
| ตั้งงานเดียวกันโดยไม่มี `--monitor-script` | จ่าย token ทุกรอบแม้สต๊อกไม่เปลี่ยน | cronshow.py tokens |
| ตั้ง `cron.catch_up_missed` เป็น false แล้วปิดเครื่อง 5 นาทีอีกครั้ง | ไม่มีรอบชดเชย ข้ามไปนัดถัดไปเลย | cron runs --limit 6 |

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: แปะ diff.md, tokens.md, score.md รวมในข้อความเดียวก่อน**

#### ขั้นที่ 46: ดึง branch ของ PR มาดูบนเครื่อง

1. **ทำไปเพื่ออะไร:** ได้หน้าเว็บและ notes ของบท 53 ที่ยังอยู่ใน PR #113
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 113
   ```

   **คำสั่งนี้ทำอะไร:** ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น
4. **อธิบาย:** ดึง branch `claude/project-thread-t1z0ap` แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 53 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   Switched to a new branch 'claude/project-thread-t1z0ap'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ถามว่า PR นี้อยู่ branch ไหน แล้ว fetch commit
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): สร้าง branch ในเครื่องแล้วสลับไป

#### ขั้นที่ 47: เปิดเว็บบทเรียนดูบท 53

1. **ทำไปเพื่ออะไร:** ดูหน้าเว็บและ diagram รายขั้นก่อน merge
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```

   **คำสั่งนี้ทำอะไร:** เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge
4. **อธิบาย:** project `hermes-anatomy` (ไม่ใช่ `hermes-learn`) แล้วเปิด `http://127.0.0.1:8080/lessons/53-cron.html` · เปลี่ยนอะไร: มี container `hermes-anatomy-web-1` · GitHub ไม่เปลี่ยน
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

#### ขั้นที่ 48: ดึง commit ที่แก้ตามผลจริงของคุณ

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
6. **ถ้า error:** `There is no tracking information` = รัน `gh pr checkout 113` อีกครั้ง
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): ขอ commit ใหม่ของ branch
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): fast-forward branch ในเครื่อง

#### ขั้นที่ 49: เช็ก build ของ PR

1. **ทำไปเพื่ออะไร:** ห้าม merge ถ้า check ไม่ผ่าน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr checks 113
   ```

   **คำสั่งนี้ทำอะไร:** ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)
4. **อธิบาย:** สถานะงานอัตโนมัติ (`pages / build` รัน check.mjs ที่บังคับ diagram ทุกกล่อง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดที่มี `build` และ `pass`
6. **ถ้า error:** `fail` = ห้าม merge แปะบรรทัด `ผิด:` กลับมา · `pending` = รอแล้วรันใหม่
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): อ่านสถานะ check ของ PR
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): แค่แสดงผล

#### ขั้นที่ 50: merge บท 53

1. **ทำไปเพื่ออะไร:** รวมบท 53 เข้า `main` บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh pr merge 113 --merge
   ```

   **คำสั่งนี้ทำอะไร:** รวมบท 53 เข้า main บน GitHub
4. **อธิบาย:** `--merge` = merge commit เก็บทุก commit (`--squash` รวมเป็นหนึ่ง, `--rebase` ต่อท้ายทีละตัว) · เปลี่ยนอะไร: บน GitHub `main` ได้บท 53 · บนเครื่อง: ยังไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง)
   ```text
   ✓ Merged pull request jjayna001z/hermes-anatomy#113 (...)
   ```
6. **ถ้า error:** not mergeable หรือ check ไม่ผ่าน = หยุดแล้วบอก Claude · undo: ปุ่ม **Revert** ในหน้า PR
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง merge commit บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ยังไม่เปลี่ยนจนกว่าจะ pull

#### ขั้นที่ 51: กลับ main

1. **ทำไปเพื่ออะไร:** ออกจาก branch ของ PR
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git switch main
   ```

   **คำสั่งนี้ทำอะไร:** สลับไฟล์ในเครื่องกลับไปเป็น branch main
4. **อธิบาย:** เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ (บท 53 หายชั่วคราวจนกว่าจะ pull)
5. **ผลที่ควรเห็น:** 
   ```text
   Switched to branch 'main'
   ```
6. **ถ้า error:** `Your local changes ...` = แปะ `git status`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): เปลี่ยนไฟล์ในโฟลเดอร์เป็นของ main

#### ขั้นที่ 52: ดึง main ล่าสุด

1. **ทำไปเพื่ออะไร:** ได้บท 53 บน main ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git pull
   ```

   **คำสั่งนี้ทำอะไร:** ดึง main ล่าสุด (ที่มีบท 53 แล้ว) จาก GitHub ลงเครื่อง
4. **อธิบาย:** ดึง merge commit ของ PR #113 · เปลี่ยนอะไร: ไฟล์ในเครื่อง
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

#### ขั้นที่ 53: ให้ submodule ตรงหมุด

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

#### ขั้นที่ 54: เช็กว่า merge ลงเครื่องแล้ว

1. **ทำไปเพื่ออะไร:** ยืนยันสถานะก่อนติด tag
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   git log --oneline -5
   ```

   **คำสั่งนี้ทำอะไร:** โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)
4. **อธิบาย:** `--oneline` = commit ละบรรทัด, `-5` = 5 อันล่าสุด (ตามด้วย `git status` ต้องขึ้น `nothing to commit, working tree clean`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดบนสุดเป็น `Merge pull request #113 ...`
6. **ถ้า error:** ไม่เห็น #113 = ยังไม่ได้ `git pull`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → git (CLI) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → git (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `git`
   - ② **git (CLI) → hermes-anatomy บนเครื่อง (.git)** (อ่าน/เขียน .git ในเครื่อง): อ่านอย่างเดียว

#### ขั้นที่ 55: ติด tag lesson-53

1. **ทำไปเพื่ออะไร:** ทำ snapshot ของบทนี้บน GitHub
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh release create lesson-53 --target main --title "Lesson 53" --generate-notes
   ```

   **คำสั่งนี้ทำอะไร:** ติดป้าย lesson-53 ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้
4. **อธิบาย:** สร้าง release + tag `lesson-53` · `--target main` = ติดที่ commit ล่าสุดของ main · `--generate-notes` = เขียนรายละเอียดจาก PR ให้เอง · เปลี่ยนอะไร: บน GitHub มี tag ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** 
   ```text
   https://github.com/jjayna001z/hermes-anatomy/releases/tag/lesson-53
   ```
6. **ถ้า error:** `tag already exists` = ติดไปแล้ว ข้ามได้ · undo: `gh release delete lesson-53 --cleanup-tag`
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สร้าง tag lesson-53 ที่ main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 56: build เว็บและ /v/53/

1. **ทำไปเพื่ออะไร:** สร้างเว็บล่าสุดและ snapshot `/v/53/` บน GitHub Pages **(ต้องรันหลังสร้าง tag)**
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้ว
3. **คำสั่ง:**
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```

   **คำสั่งนี้ทำอะไร:** สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/53/
4. **อธิบาย:** build อัตโนมัติตอน merge เกิด**ก่อน**มี tag จึงยังไม่มี `/v/53/` ต้องสั่งอีกรอบ · เปลี่ยนอะไร: บน GitHub เว็บถูก deploy ใหม่ · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง) รอ 1-2 นาที แล้วบอก Claude เพื่อปิด issue #112
   ```text
   ✓ Created workflow_dispatch event for pages.yml at main
   ```
6. **ถ้า error:** `HTTP 403` = token ไม่มี scope `workflow` (บท 05)
7. **การทำงานของโปรแกรม (diagram ในเว็บ):** CMD (cmd.exe) → gh (CLI) → GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)
   - ① **CMD (cmd.exe) → gh (CLI)** (พิมพ์คำสั่ง): CMD ส่งบรรทัดคำสั่งให้โปรแกรม `gh`
   - ② **gh (CLI) → GitHub (jjayna001z/hermes-anatomy)** (คุยกับ GitHub): สั่ง workflow pages บน main
   - ③ **GitHub (jjayna001z/hermes-anatomy) → hermes-anatomy บนเครื่อง (.git)** (ผลกลับมาที่เครื่อง): ไม่เปลี่ยน

#### ขั้นที่ 57: ปิดเว็บบทเรียน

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

**(1) ถามก่อนว่าต้องใช้ Claude ไหม:** งานตรวจตัวเลขใช้ --no-agent งานที่ต้องตัดสินใจค่อยปลุก Claude · **(2) ให้เหตุการณ์ปลุก ไม่ใช่เวลา:** ตัวเฝ้าทำให้ตรวจถี่ได้โดยไม่จ่าย token ตอนที่ไม่มีอะไรเปลี่ยน · **(3) มีหลักฐานทุกรอบ:** executions.db + output ใช้ตรวจย้อนหลังได้ · **(4) เผื่อเครื่องปิด:** งานควรรันซ้ำได้โดยไม่พัง เพราะรอบชดเชยมาช้ากว่านัด · **(5) เครื่องที่รัน cron ต้องเปิดตลอด** ระบบจริงจึงควรอยู่บน server

## 9. Quiz

ปิด Docker Desktop ทั้งคืน งาน cron ของ Hermes จะเป็นยังไง
   - Windows รันแทน
   - รันบน cloud ของ Anthropic
   - **ไม่รัน เพราะนาฬิกาอยู่ใน gateway**
   - รันครึ่งเดียว
   (หัวข้อ 2.1 · `cron/scheduler_provider.py:480`)
ตัวเฝ้า (monitor script) พิมพ์เวลาปัจจุบันทุกครั้ง จะเกิดอะไร
   - ไม่มีอะไรต่าง
   - **ผลต่างทุกรอบ จึงปลุก Claude ทุกรอบและเสีย token**
   - Hermes ตัดเวลาออกให้
   - งานพัง
   (`cron/monitor.py:45` ทำ hash จากข้อความที่พิมพ์)
ปิดเครื่องจนงานพลาด 20 นัด เปิดมาแล้ว Hermes ทำอะไร (ค่าเริ่มต้น)
   - **รันชดเชย 1 รอบ และจดว่าพลาดกี่นัด**
   - รันครบ 20 รอบ
   - ลบงานทิ้ง
   - ถามคุณก่อน
   (`cron/missed_runs.py:78` · กล่องที่ 32)
`Ran now: succeeded.` บอกอะไร
   - Claude ตอบแล้ว
   - ส่งข้อความเข้าแชตแล้ว
   - ข้อมูลเปลี่ยน
   - **รอบนี้จบโดยไม่มี error (Claude อาจไม่ได้ทำงาน)**
   (กล่องที่ 20 ไม่ได้ปลุก Claude แต่ยัง succeeded)

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #113
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #113, tag `lesson-53`, `/v/53/` เปิดได้, ปิด issue #112

## 11. คำถามค้าง

- คำตอบและ token เป็นของ mock: รอผลจริงบน Windows ว่า Claude จริงคิด 17 ถูก และเลือก cronjob_manage เองไหม
- ถ้าคอมพิวเตอร์ sleep (ไม่ใช่ปิด container) นัดที่พลาดจะถูกชดเชยแบบเดียวกันไหม: ยังไม่ยืนยัน

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 12. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| cron ticker (นาฬิกาของ cron) | thread ใน gateway ที่ตื่นทุก 60 วินาทีมาดูว่างานไหนถึงเวลา (`cron/scheduler_provider.py:480`, `cron/jobs.py:109`) · ปิด gateway = ไม่มีงานรัน | ยามที่เดินมาดูสมุดนัดทุกนาที ยามไม่อยู่ก็ไม่มีใครปลุกใคร |
| cron expression (เช่น `0 8 * * 1-5`) | ตารางเวลา 5 ช่อง: นาที ชั่วโมง วันที่ เดือน วันในสัปดาห์ · `*` = ทุกค่า (`cron/jobs.py:791`) | ตั้งนาฬิกาปลุก 08:00 เฉพาะวันจันทร์ถึงศุกร์ |
| monitor script (ตัวเฝ้า) | โปรแกรมที่ cron รันก่อน ถ้าผลเหมือนครั้งก่อนจะไม่ปลุก Claude ถ้าต่างจะปลุกพร้อม diff (`cron/monitor.py:155`) | กล้องหน้าบ้านที่โทรหาคุณเฉพาะตอนมีอะไรขยับ |
| catch-up run (รอบชดเชย) | เมื่อเครื่องปิดจนพลาดหลายนัด Hermes ยุบเป็นรอบเดียวตอนเปิดกลับมา และจดแถว `missed` ไว้ (`cron/missed_runs.py:78`) | หนังสือพิมพ์ที่ค้าง 5 วัน คุณอ่านฉบับล่าสุดฉบับเดียว |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [cron job แบบ paused](49-secretary-test.md) (บท 49) · [gateway](21-first-boot.md) (บท 21) · [SQLite / state.db](21-first-boot.md) (บท 21) · [SKILL.md (ไฟล์ skill)](52-skills.md) (บท 52) · [Tool Search / deferred tool (tool ที่เลื่อนไว้)](41-toolsets.md) (บท 41) · [stream-json (ใบบันทึกการทำงาน)](49-secretary-test.md) (บท 49)
<!-- glossary:end -->
