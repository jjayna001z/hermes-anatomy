# data53.py: เนื้อหาบท 53 cron (phase 5 บทที่ 4)
# ทดสอบคำสั่งใน cloud 2026-12-22 (cloud-test/run53.sh) กับ image v0.23.6 + mock server แทน Claude (cloud ไม่มี API key จริง)
# token และคำตอบเป็นของ mock · ตารางงาน, executions.db, ไฟล์ผล และ log เป็นของจริง
import logtail
from labkit import *  # noqa
from sum53 import SUMMARY  # noqa

NN, SLUG, TITLE = "53", "53-cron", "cron"
PHASE_TXT = "Phase 5: State · บทที่ 4"
ANATOMY, ANATOMY_CURRENT = ["cron"], "cron"
SHELLS_MD = "[CMD] (Hermes ทำงานใน container ผ่าน `docker compose exec`) · [Container] ไม่ต้องเข้า"
ISN = PRN = BR = ""


def setup(isn, prn, br):
    global ISN, PRN, BR
    ISN, PRN, BR = isn, prn, br


K = Lab("53", "2026-12-22")
o, raw = K.out, K.raw
LOW_PY, STOCK_PY, SHOW_PY, SKILL_MD, CSV, P1, SCORE = (raw(f) for f in ("lab53_low.py", "lab53_stock.py", "cronshow.py", "SKILL.md", "stock.csv", "p1-friday.txt", "score.md"))
CSV2 = CSV.replace("นมข้นจืด,10,10", "นมข้นจืด,3,10")
SKD = DD + r"\skills\lab53\stock-brief"
SHOW = r"lab53\cronshow.py"
AG = o("53-ag.out", 230)
_ag = AG.split("\n")
MISSED = next(l for l in _ag if "missed its scheduled time" in l)
C1 = K.jsonl("53-c1.jsonl")

JOBS = n("jobs", r"hermes-data\cron\jobs.json", "volume", "สมุดนัดหมาย: 1 แถวต่อ 1 งาน มีเวลานัดครั้งถัดไป")
EXE = n("exe", r"hermes-data\cron\executions.db", "volume", "สมุดลงเวลา: จดทุกรอบที่รันจริงและรอบที่พลาด")
OUTD = n("outd", r"hermes-data\cron\output\<job>\*.md", "volume", "แฟ้มผลงานของแต่ละรอบ")
TICK = n("tick", "cron ticker (thread ใน gateway)", "container", "นาฬิกาปลุก: ตื่นทุก 60 วินาที มาดูสมุดนัดหมาย")
RUNJ = n("runj", "run_job() (cron/scheduler.py)", "container")
SCR = n("scr", r"hermes-data\scripts\lab53_*.py", "volume")
STK = n("stk", r"hermes-data\lab53\stock.csv", "volume")
CRD = n("crd", r"hermes-data\cron", "volume")
OK_RM = "undo: `docker compose exec -T hermes hermes cron remove <ชื่องาน>`"
SWN = "`not running` = container หยุดอยู่ รัน `docker compose up -d`"


def last_reads(job):
    return [(JOBS, "หา id ของงานจากชื่อ", "", job), (OUTD, "อ่านไฟล์ .md ล่าสุด", "<code>save_job_output()</code> <code>cron/jobs.py:3321</code> เขียนไว้ทุกรอบ", "output/<job_id>/<วันเวลา>.md")]


def run_box(title, purpose, f, runpay, tail, **kw):
    """cron run lab53-brief: รันทันทีโดยไม่รอนาฬิกา"""
    return K.hermes(title, purpose, "cron run lab53-brief", "สั่งงาน lab53-brief ให้รันเดี๋ยวนี้ ไม่ต้องรอ 08:00",
                    "`cron run <ชื่อหรือ id>` = รันทันทีแล้วรอจนจบ (`_execute_job_now()` `tools/cronjob_tools.py:266`) ตารางเดิมไม่เปลี่ยน" + kw.pop("ex", ""),
                    o(f), [SWN, "ค้างนาน = Claude กำลังทำงาน รอได้ถึง 1-2 นาที", "`Ran now: failed` = ดูสาเหตุด้วย `cron runs --limit 3` และ `errors.log`"], RUNJ, "เรียก run_job() ทันที", "<code>cron/scheduler.py:2434</code>",
                    extra=dict(nodes=[SCR] + tail[0], steps=[("runj", "scr", "รันตัวเฝ้า lab53_stock.py ก่อน", "<code>_apply_monitor_gate()</code> <code>cron/scheduler.py:1497</code>", "stdout ของตัวเฝ้า", runpay)] + tail[1]), **kw)


_ask = [("runj", "claude", "ส่ง prompt + skill + ตารางสต๊อกให้ Claude", "<code>_build_job_prompt()</code> <code>cron/scheduler_prompt.py:310</code>", "prompt (ย่อ)", "[คำแนะนำสำหรับงาน cron]\n[เนื้อ skill stock-brief]\n[ผลของตัวเฝ้า]"),
        ("claude", "runj", "คำตอบ", "", "ข้อความ (mock)", "ดูกล่องถัดไป"),
        ("runj", "outd", "เก็บคำตอบลงไฟล์", "deliver = local จึงไม่ส่งเข้าแชต", "ไฟล์", "output/<job_id>/<วันเวลา>.md")]
_R1, _R2, _R3 = "รันงานแบบมีตัวเฝ้า: รอบที่ 1", "รันซ้ำโดยสต๊อกไม่เปลี่ยน", "รันรอบที่ 3 หลังสต๊อกเปลี่ยน"
_STOP = ("Container hermes-learn-hermes-1 Stopped", "Container hermes-learn-hermes-1 Started")

B = K.start() + [
    K.hermes("ดูว่านาฬิกา cron เดินอยู่ไหม", "เห็นว่า cron ของ Hermes อยู่ใน gateway ไม่ใช่โปรแกรมแยก", "cron status", "ถาม Hermes ว่าตัวตั้งเวลาทำงานอยู่หรือเปล่า",
             "`cron status` = ดูสุขภาพของตัวตั้งเวลา (`cron_status()` `hermes_cli/cron.py:520`) · " + NOCH, o("53-status.out"),
             [SWN, "`No scheduler is serving profile` = ไม่มี gateway รันงานให้ รัน `docker compose up -d` แล้วรอ 1 นาที", "`cron ticker looks STALLED` = นาฬิกาค้าง รัน `docker compose restart`"], CRD, "อ่านไฟล์ ticker_heartbeat", "<code>record_ticker_heartbeat()</code> <code>cron/jobs.py:1277</code> เขียนไฟล์นี้ทุกครั้งที่ตื่น",
             note="ของคุณอาจมีงานเก่าจากบท 49 แสดงอยู่ด้วย ไม่ต้องลบ",
             gist="gateway รันอยู่ นาฬิกาเพิ่งตื่นไม่กี่วินาทีก่อน และยังไม่มีงาน",
             out_plain=["**ticker** (ตัวเดินนาฬิกา) = thread (งานย่อยที่ทำขนานในโปรแกรมเดียว) ใน gateway ตื่นทุก 60 วินาที", "**heartbeat** (ชีพจร) = ครั้งล่าสุดที่มันตื่น ถ้าเกิน 60 วินาทีไปมากแปลว่าค้าง"],
             read=[("✓ Gateway is running", "มี gateway ที่จะรันงานให้", "ปิด gateway = ไม่มีใครรันงาน", "same"), ("Ticker heartbeat", "นาฬิกาตื่นล่าสุดเมื่อไร", "ไฟล์ `cron\\ticker_heartbeat` · ทุก 60 วินาที (`cron/jobs.py:109`)", "diff"),
                   ("No active jobs", "ยังไม่มีงานที่เปิดอยู่", "ของคุณอาจมีงานจากบทก่อน", "diff")]),
    K.win("ดูโฟลเดอร์ cron ก่อนเริ่ม", "รู้ว่า cron เก็บข้อมูลไว้ที่ไหน", rf"dir /a {DD}\cron", "ดูไฟล์ทั้งหมดในโฟลเดอร์ cron รวมไฟล์ซ่อน", "`/a` = แสดงทุกไฟล์รวมไฟล์ซ่อน (บท 18) · " + NOCH,
          ".jobs.lock\n.tick.lock\nexecutions.db\noutput\nticker_heartbeat\nticker_last_success", ["`File Not Found` = Hermes ยังไม่เคยเปิด รัน `docker compose up -d` แล้วรอ 1 นาที"], CRD, "แสดงรายชื่อไฟล์",
          note="ชื่อไฟล์คัดจาก cloud (ของคุณ `dir` มีวันที่และขนาดด้วย และมี `jobs.json` ถ้าเคยตั้งงาน) · `executions.db` = สมุดลงเวลา · `output` = ผลของแต่ละรอบ"),
    K.mkdir(K.res, "ที่เก็บผลทดลองของบทนี้", r"`lab53\results` จะเก็บ tokens.md, log และ score.md"),
    K.mkdir(DD + r"\scripts", "Hermes ยอมรันสคริปต์ของ cron จากโฟลเดอร์นี้เท่านั้น", "กันไม่ให้งานตามเวลาไปรันไฟล์ที่อื่น (`_resolve_script_path()` `cron/scheduler_script.py:337`)"),
    K.mkdir(H + r"\lab53", "ที่เก็บสคริปต์ส่องข้อมูลฝั่ง Windows", "อยู่คู่กับ `lab50`, `lab51` ของบทก่อน"),
    K.code("วางตารางสต๊อก stock.csv", K.dir + r"\stock.csv", CSV, "ข้อมูลร้านกาแฟสมมติที่ cron จะเฝ้า มีกับดัก 2 จุด", "เปิดไฟล์ใหม่ stock.csv เพื่อวางตารางสต๊อก",
           ["แถวแรกคือชื่อคอลัมน์ แถวถัดไปคือสินค้า 5 อย่าง คั่นด้วย `,`", "กับดักที่ 1: `นมข้นจืด` เหลือ 10 **เท่ากับ**ขั้นต่ำพอดี ยังไม่ต้องสั่ง", "กับดักที่ 2: `ไซรัปวานิลลา` เหลือ 0 แต่**เลิกขาย**แล้ว ห้ามสั่ง"], lang="csv"),
    K.code("วางสคริปต์ lab53_low.py (งานที่ไม่ใช้ Claude)", DD + r"\scripts\lab53_low.py", LOW_PY, "งานตามเวลาแบบแรก: โปรแกรมล้วน ไม่เสีย token", "เปิดไฟล์ใหม่ lab53_low.py เพื่อวางโปรแกรมเตือนของใกล้หมด",
           ["อ่าน stock.csv ทีละแถว", "เลือกเฉพาะที่ `ขายอยู่` และเหลือน้อยกว่าขั้นต่ำ", "มี = พิมพ์รายการ · ไม่มี = ไม่พิมพ์อะไร ซึ่งแปลว่า \"เงียบ\" สำหรับ cron"], lang="python",
           lines=[("5", "utf-8-sig", "อ่าน UTF-8 ได้ทั้งแบบมีและไม่มี BOM (รหัสหัวไฟล์ที่บางโปรแกรมใส่)", "กันพังเมื่อบันทึกจาก Excel"),
                  ("6", 'int(r["เหลือ"]) < int(r["ขั้นต่ำ"])', "น้อยกว่าเท่านั้น เท่ากันไม่นับ", "ตัวจับกับดักที่ 1"),
                  ("7", "if low:", "ไม่มีของขาดก็จบโดยไม่พิมพ์", "stdout ว่าง = silent run <code>cron/scheduler.py:1491</code>")]),
    K.code("วางสคริปต์ cronshow.py (ส่องข้อมูล cron)", H + r"\lab53\cronshow.py", SHOW_PY, "อ่านสมุดนัด สมุดลงเวลา และไฟล์ผลในคำสั่งเดียว", "เปิดไฟล์ใหม่ cronshow.py เพื่อวางโปรแกรมส่องข้อมูล (อ่านอย่างเดียว)",
           ["ไม่เติมคำ = พิมพ์ jobs.json, executions.db และรายชื่อไฟล์ผล ของงานชื่อขึ้นต้นด้วย lab53", "`last <ชื่องาน>` = พิมพ์ผลรอบล่าสุดของงานนั้น (ตัดส่วน prompt ยาว ๆ ทิ้ง)", "`tokens` = ตาราง token ต่อรอบจาก state.db แล้วเขียน `results/tokens.md`"], lang="python",
           lines=[("7", "mode=ro", "เปิด SQLite (ฐานข้อมูลไฟล์เดียว บท 50) แบบอ่านอย่างเดียว", "Hermes ใช้ฐานข้อมูลอยู่ จึงห้ามเขียน"),
                  ("9", 'startswith("lab53")', "ดูเฉพาะงานของบทนี้", "งานเก่าของคุณไม่ปนเข้ามา"),
                  ("34-35", "SELECT ... FROM executions", "อ่าน 8 รอบล่าสุด", "ตารางสร้างที่ <code>cron/executions.py:69</code>"),
                  ("52", 'src == "cron"', "ห้องที่ cron เปิดมี source = cron", "แยกจาก oneshot (บท 50)")]),
    K.hermes("ตั้งงานแรก: เตือนของใกล้หมด (ไม่ใช้ Claude)", "เห็นงานที่ cron รันเองโดยไม่เสีย token", "cron create \"every 1m\" --name lab53-low --script lab53_low.py --no-agent --deliver local", "ตั้งงานชื่อ lab53-low ให้รันโปรแกรมเตือนของทุก ๆ 1 นาที",
             "`\"every 1m\"` = ตาราง (มีช่องว่างจึงต้องมีคำพูด) แปลโดย `parse_schedule()` `cron/jobs.py:791` · `--name` = ชื่องาน · `--script` = ชื่อไฟล์ใน `hermes-data\\scripts` · `--no-agent` = ไม่เรียก Claude เอาข้อความที่โปรแกรมพิมพ์เป็นผลเลย · `--deliver local` = เก็บผลเป็นไฟล์ ไม่ส่งเข้าแชต · เปลี่ยนอะไร: เพิ่ม 1 งานใน `cron\\jobs.json`",
             o("53-create-low.out"), [r"`Script file not found` (ตอนตั้งงาน) หรือ `Script not found` (ตอนรัน) = ไฟล์ไม่อยู่ใน `hermes-data\scripts` หรือชื่อผิด", "รันซ้ำแล้วมีงานชื่อซ้ำ = ลบตัวเก่าด้วย id: `cron remove <id>`", "undo: `docker compose exec -T hermes hermes cron remove lab53-low`"],
             JOBS, "เพิ่มงานลงสมุดนัด", "<code>create_job()</code> <code>cron/jobs.py:1775</code>",
             gist="ได้เลขงาน และนัดครั้งแรกอีก 1 นาที", out_plain=["`Created job` = เลขประจำงาน (id) ใช้เป็นชื่อโฟลเดอร์ผลด้วย", "`Next run` = เวลานัด มีเขตเวลา `+07:00` (เวลาไทย)"],
             read=[("Created job:", "id ของงาน", "ของคุณเป็นเลขอื่น", "diff"), ("Mode: no-agent", "ไม่มี Claude เกี่ยวข้อง", "มาจาก `--no-agent`", "same"), ("Next run:", "นัดครั้งแรก", "ตอนนี้ + 1 นาที", "diff")]),
    K.script("รอ 2-3 นาที แล้วดูว่า cron รันเอง", "ยืนยันว่างานรันโดยไม่มีใครสั่ง", SHOW, "", "อ่านสมุดนัด สมุดลงเวลา และแฟ้มผลของงานบทนี้", "`python3 -` = อ่านโปรแกรมจาก stdin (บท 30) · " + NOCH, o("53-show-low.out"),
             ["ยังไม่มีแถวใน executions.db = ยังไม่ครบ 2 นาที รอแล้วรันซ้ำ", r"`The system cannot find the file` = ไม่ได้อยู่ที่ `D:\hermes-learn\hermes-docker`"],
             [(JOBS, "อ่านสมุดนัด", "", "jobs[] → id, schedule, next_run_at"), (EXE, "อ่านสมุดลงเวลา", "<code>create_execution()</code> <code>cron/executions.py:255</code>", "SELECT ... FROM executions"), (OUTD, "ดูรายชื่อไฟล์ผล", "", "output/<job_id>/*.md")],
             note="เวลาใน executions เป็นเวลาไทย · ของคุณจำนวนรอบอาจต่างไป",
             gist="cron รันงานเองแล้ว (builtin) และเงียบ เพราะยังไม่มีของต่ำกว่าขั้นต่ำ",
             out_plain=["`jobs.json` = นัดหมาย: `last_run_at` คือรอบล่าสุด `next_run_at` คือรอบหน้า", "`executions.db` = หลักฐานว่ารันจริง · `builtin` = นาฬิกาใน gateway เป็นคนสั่ง", "`silent (empty output)` = โปรแกรมไม่พิมพ์อะไร กับดักที่ 1 (เหลือ 10 เท่าขั้นต่ำ) ไม่ทำให้เตือนผิด"],
             read=[('"minutes": 1', "ตารางแบบเว้นช่วง 1 นาที", "`parse_schedule()` แปลจาก \"every 1m\"", "same"), ("next_run_at", "นัดครั้งถัดไป", "นับใหม่จากตอนที่รอบก่อน**จบ** จึงห่างกันจริงราว 2 นาที", "diff"),
                   ("builtin | completed", "นาฬิกาสั่ง และรันจบ", "`InProcessCronScheduler` `cron/scheduler_provider.py:480`", "same"), ("silent (empty output)", "ไม่มีอะไรต้องเตือน", "`cron/scheduler.py:1491`", "same")]),
    K.mkdir(SKD, "ที่เก็บ skill ที่จะแนบกับงาน cron", "หมวด `lab53` ชื่อ skill `stock-brief` (โครงแบบบท 52)"),
    K.code("วาง skill stock-brief", SKD + r"\SKILL.md", SKILL_MD, "กติกาสั่งของ ที่ cron จะแนบให้ Claude ทุกรอบ", "เปิดไฟล์ใหม่ SKILL.md เพื่อวางกติกาการสั่งซื้อ",
           ["ส่วนหัว (frontmatter) มีชื่อและคำอธิบาย เหมือนบท 52", "กติกา 1 กันกับดักทั้งสองข้อ: ต้องขายอยู่ และน้อยกว่าขั้นต่ำ", "กติกา 2 คือสูตรที่ตรวจคำตอบได้: (ขั้นต่ำ x 2) - เหลือ", "กติกา 5 ห้ามเรียก tool จึงจบใน 1 รอบ Claude ประหยัด token"], lang="markdown"),
    K.code("วางตัวเฝ้า lab53_stock.py (monitor script)", DD + r"\scripts\lab53_stock.py", STOCK_PY, "ปลุก Claude เฉพาะตอนที่ข้อมูลเปลี่ยน", "เปิดไฟล์ใหม่ lab53_stock.py เพื่อวางตัวเฝ้าสต๊อก",
           ["พิมพ์ทุกแถวของตารางในรูปเดิมเสมอ", "ห้ามพิมพ์เวลา เพราะจะทำให้ผลต่างทุกครั้ง และ Claude ถูกปลุกทุกรอบ"], lang="python",
           lines=[("5-6", "for r in csv.DictReader(...)", "1 สินค้า = 1 บรรทัด", "Hermes ทำ hash จาก stdout: <code>hash_monitor_output()</code> <code>cron/monitor.py:45</code>")]),
    K.hermes("ตั้งงานที่สอง: สรุปของที่ต้องสั่ง (ใช้ Claude + ตัวเฝ้า)", "รวม skill กับตัวเฝ้าไว้ในงานตามเวลาเดียว", "cron create \"0 8 * * 1-5\" --name lab53-brief --skill stock-brief --monitor-script lab53_stock.py --deliver local", "ตั้งงาน lab53-brief ทุกวันจันทร์ถึงศุกร์ 08:00 ให้ Claude สรุปเฉพาะเมื่อสต๊อกเปลี่ยน",
             "`\"0 8 * * 1-5\"` = cron expression (ตารางเวลา 5 ช่อง): นาที 0, ชั่วโมง 8, ทุกวันที่, ทุกเดือน, วันจันทร์-ศุกร์ · `--skill` = แนบ skill ให้ Claude ทุกรอบ · `--monitor-script` = โปรแกรมเฝ้าที่รันก่อน ผลเหมือนเดิมก็ไม่ปลุก Claude · เปลี่ยนอะไร: เพิ่ม 1 งานใน jobs.json",
             o("53-create-brief.out"), ["`Script file not found` = ไม่มี `lab53_stock.py` ใน `hermes-data\\scripts`", "พิมพ์ชื่อ skill ผิดจะไม่ error ตอนนี้ แต่คำตอบของรอบแรกจะขึ้นต้นด้วย `Skill(s) not found and skipped` ให้ตรวจ path ของ SKILL.md", "undo: `docker compose exec -T hermes hermes cron remove lab53-brief`"], JOBS, "เพิ่มงานลงสมุดนัด", "<code>create_job()</code> <code>cron/jobs.py:1775</code>",
             gist="งานถัดไปคือ 08:00 ของวันทำงานถัดไป และจะปลุก Claude เฉพาะตอนข้อมูลเปลี่ยน", out_plain=["`Skills` = ความรู้ที่แนบไปกับงาน", "`Monitor` = ตัวเฝ้า และย้ำว่า agent รันเฉพาะเมื่อผลเปลี่ยน"],
             read=[("Schedule: 0 8 * * 1-5", "08:00 จันทร์-ศุกร์", "CMD ส่ง `*` ไปตรง ๆ เพราะอยู่ในคำพูด", "same"), ("agent runs only on output change", "กติกาประหยัด token", "`check_monitor()` `cron/monitor.py:155`", "same"), ("Next run:", "08:00 เวลาไทย", "`+07:00` มาจากเขตเวลาของ container (บท 49)", "diff")]),
    run_box(_R1, "ให้ Claude ดูสต๊อกครั้งแรก (ค่าตั้งต้น)", "53-run1.out", "กาแฟคั่วกลาง 250g | เหลือ 24 | ...\nนมข้นจืด | เหลือ 10 | ...", ([CLAUDE, OUTD], _ask), ex=" · **เรียก Claude ครั้งที่ 1** · เปลี่ยนอะไร: มีไฟล์ผล 1 ไฟล์และห้องใหม่ 1 ห้อง",
            gist="รันสำเร็จ แต่บนจอไม่มีคำตอบ เพราะ deliver เป็น local", out_plain=["`Triggered job` = สั่งแล้ว", "`Ran now: succeeded.` = จบโดยไม่มี error ส่วนคำตอบอยู่ในไฟล์"],
            read=[("Next run:", "นัดเดิมไม่ขยับ", "สั่งรันเองไม่กระทบตาราง", "diff"), ("Ran now: succeeded.", "รันจบ", "`_action_run()` `tools/cronjob_tools.py:796`", "same")]),
    K.script("อ่านคำตอบของรอบที่ 1", "เห็นว่า Claude ไม่หลงกับดัก", SHOW, "last lab53-brief", "พิมพ์ผลรอบล่าสุดของ lab53-brief", "`last lab53-brief` = คำที่ส่งต่อให้โปรแกรม · " + NOCH, o("53-last1.out"), ["ไม่มีอะไรขึ้น = พิมพ์ชื่องานผิด"], last_reads("lab53-brief"),
             note="คำตอบเป็นของ mock", gist="ไม่มีของต้องสั่ง ถูกทั้งสองกับดัก", out_plain=["ชื่อไฟล์คือวันเวลาที่รัน", "ใต้ `## Response` คือคำตอบของ Claude"],
             read=[("## Response", "คำตอบเต็ม", "`save_job_output()` `cron/jobs.py:3321`", "same"), ("ไม่มีรายการที่ต้องสั่งซื้อ", "ใจความต้องเหมือนกัน", "นมข้นจืดเท่าขั้นต่ำ ไซรัปเลิกขาย", "near")]),
    run_box(_R2, "วัดว่าตัวเฝ้าประหยัด token ได้จริง", "53-run2.out", "(เหมือนรอบก่อนทุกตัวอักษร)", ([OUTD], [("runj", "outd", "hash ตรงกัน จึงจบโดยไม่เรียก Claude", "<code>cron/scheduler.py:1526</code>", "ไฟล์ผล", "**Status:** no_change (agent run suppressed)")]),
            ex=" · รอบนี้**ไม่เรียก Claude** · เปลี่ยนอะไร: มีไฟล์ผลเพิ่ม 1 ไฟล์",
            gist="หน้าจอเหมือนรอบที่ 1 ทุกบรรทัด ต้องเปิดไฟล์ผลจึงรู้ว่า Claude ไม่ได้ทำงาน", out_plain=["`succeeded` แปลว่ารันจบ ไม่ได้แปลว่า Claude ทำงาน"], read=[("Ran now: succeeded.", "จบแบบไม่มี error", "รอบเงียบก็นับว่าสำเร็จ", "same")],
            variant=dict(of=_R1, ask="ถ้าสต๊อกเหมือนเดิม cron ยังเสีย token ไหม", vs=[("ข้อมูลจากตัวเฝ้า", "ครั้งแรก (ยังไม่มีของเทียบ)", "เหมือนครั้งก่อน"), ("เรียก Claude", "1 รอบ", "0 รอบ"), ("ไฟล์ผล", "มีคำตอบ", "`no_change (agent run suppressed)`")],
                         take="ตัวเฝ้าทำให้ตั้งงานถี่ได้โดยไม่เสีย token ตอนที่ไม่มีอะไรเปลี่ยน")),
    K.script("ยืนยันว่ารอบที่ 2 ไม่ได้ปลุก Claude", "แยก \"รันสำเร็จ\" กับ \"Claude ทำงาน\" ให้ออก", SHOW, "last lab53-brief", "พิมพ์ผลรอบล่าสุดของ lab53-brief", NOCH, o("53-last2.out"), ["ถ้าขึ้นคำตอบของ Claude = คุณแก้ stock.csv ไประหว่างสองรอบ รันรอบที่ 2 ซ้ำ"], last_reads("lab53-brief"),
             gist="ไม่มีการเปลี่ยนแปลง จึงไม่ปลุก Claude", out_plain=["`(2 ไฟล์)` = เก็บผลไว้ทุกรอบ", "`agent run suppressed` = งดเรียก Claude"], read=[("no_change (agent run suppressed)", "ข้อมูลเหมือนเดิม", "`_apply_monitor_gate()` `cron/scheduler.py:1497`", "same")]),
    K.code("แก้สต๊อก: นมข้นจืดเหลือ 3", K.dir + r"\stock.csv", CSV2, "สร้างเหตุการณ์จริงให้ทั้งสองงานเห็น", "เปิด stock.csv เดิมเพื่อแก้ตัวเลขนมข้นจืดจาก 10 เป็น 3", ["มีแค่บรรทัดนมข้นจืดที่เปลี่ยน", "3 ต่ำกว่าขั้นต่ำ 10 จึงต้องสั่ง (10 x 2) - 3 = 17"], lang="csv", ver="v2",
           diff=[("same", "กาแฟคั่วกลาง 250g,24,10,ขายอยู่"), ("del", "นมข้นจืด,10,10,ขายอยู่"), ("add", "นมข้นจืด,3,10,ขายอยู่"), ("same", "แก้วกระดาษ 12oz,180,100,ขายอยู่")],
           diffnote="เปลี่ยนตัวเลขเดียว: เหลือ 10 → 3 · ผลคือ lab53-low จะเริ่มเตือน และตัวเฝ้าจะเห็นว่าข้อมูลเปลี่ยน"),
    run_box(_R3, "ให้ตัวเฝ้าเห็นการเปลี่ยนแปลงและปลุก Claude", "53-run3.out", "นมข้นจืด | เหลือ 3 | ขั้นต่ำ 10 | ขายอยู่", ([CLAUDE, OUTD], _ask), ex=" · **เรียก Claude ครั้งที่ 2** · เปลี่ยนอะไร: มีไฟล์ผลและห้องเพิ่มอย่างละ 1",
            gist="หน้าจอเหมือนเดิมอีกครั้ง แต่รอบนี้ Claude ทำงานจริง", out_plain=["ดูผลในกล่องถัดไป"], read=[("Ran now: succeeded.", "รันจบ", "ดูไฟล์ผลเพื่อรู้ว่าเกิดอะไร", "same")]),
    K.script("อ่าน diff และรายการที่ต้องสั่ง", "เห็นว่า Hermes บอก Claude ว่าอะไรเปลี่ยน", SHOW, "last lab53-brief", "พิมพ์ผลรอบล่าสุดของ lab53-brief", NOCH, o("53-last3.out"), ["ยังเป็น `no_change` = ยังไม่ได้กด Ctrl+S ที่ stock.csv แก้แล้วรันรอบที่ 3 ซ้ำ"], last_reads("lab53-brief"),
             note="คำตอบเป็นของ mock · Claude จริงใช้คำต่างได้ แต่ตัวเลข 17 ต้องตรง",
             gist="Hermes แนบ diff ให้ Claude แล้ว Claude สั่งนมข้นจืด 17", out_plain=["`MONITOR CHANGE DETECTED` = หัวข้อที่ Hermes ใส่ใน prompt เอง", "บรรทัด `-` คือของเก่า `+` คือของใหม่ เหมือน git diff", "ใต้ `## Response` คือรายการสั่งซื้อ"],
             read=[("MONITOR CHANGE DETECTED", "ตัวเฝ้าเห็นว่าผลต่าง", "`check_monitor()` `cron/monitor.py:155`", "same"), ("+นมข้นจืด | เหลือ 3", "บรรทัดที่เปลี่ยน", "มาจากการแก้ stock.csv", "same"), ("สั่ง 17", "คำตอบที่ถูก", "(10 x 2) - 3 ตาม skill", "same")]),
    K.script("รอ 2-3 นาที แล้วอ่านคำเตือนของ lab53-low", "เห็นว่างานที่ไม่ใช้ Claude เตือนได้เอง", SHOW, "last lab53-low", "พิมพ์ผลรอบล่าสุดของ lab53-low", NOCH, o("53-last-low.out"), ["ยัง `silent` = รอบใหม่ยังไม่มา งานนี้ห่างกันราว 2 นาที รอแล้วรันซ้ำ"], last_reads("lab53-low"),
             gist="โปรแกรมล้วนเตือนของขาดได้ โดยไม่มี token", out_plain=["ข้อความนี้คือสิ่งที่ lab53_low.py พิมพ์ออกมาตรง ๆ", "ไม่มีไซรัปวานิลลา เพราะเลิกขายแล้ว (กับดักที่ 2)"],
             read=[("- นมข้นจืด: เหลือ 3 (ขั้นต่ำ 10)", "ของที่ต้องเตือน", "`_run_no_agent_job()` `cron/scheduler.py:1450`", "same")]),
    K.code("วางคำสั่งภาษาคน p1-friday.txt", K.dir + r"\p1-friday.txt", P1, "ลองให้ Hermes ตั้งงานจากประโยคธรรมดา", "เปิดไฟล์ใหม่ p1-friday.txt เพื่อวางคำสั่ง", ["บอกวันเวลา ข้อความ ชื่องาน และที่เก็บผล", "สั่งชัดว่ายังไม่ต้องรัน และให้ตอบวันที่ครั้งถัดไป เพื่อตรวจได้"], lang="text"),
    K.chat("สั่งในแชตให้ Hermes ตั้งงานเอง", "เห็นว่า Claude แปลภาษาคนเป็นงาน cron ผ่าน tool", "p1-friday.txt", P1, "c1-friday.jsonl", "ส่งคำสั่งในไฟล์ให้ Claude แล้วเก็บบันทึกลง c1-friday.jsonl",
           "`chat --query-file` = คุยแบบถามครั้งเดียว (บท 49) · `--format stream-json` = 1 เหตุการณ์ต่อบรรทัด · **เรียก Claude ครั้งที่ 3** · เปลี่ยนอะไร: เพิ่มงาน lab53-friday และไฟล์ผล 1 ไฟล์",
           C1, ["ไฟล์ว่าง = ดูข้อความบนจอ มักเป็น API key (บท 21)", "Claude ถามกลับแทนที่จะตั้งงาน = จดลง diff.md แล้วสั่งซ้ำ", "undo: `docker compose exec -T hermes hermes cron remove lab53-friday`"],
           [(None, "claude", "gw", "เรียก tool_search หา tool ตั้งเวลา", "tool นี้ไม่ได้อยู่ในรายการแรก ต้องค้นก่อน (บท 41)", "tool call", 'tool_search {"queries": ["schedule cron job"]}'),
            (JOBS, "gw", "jobs", "cronjob_manage สร้างงาน", "schema: <code>tools/cronjob_tools.py:1145</code>", "tool call", '{"action": "create", "name": "lab53-friday", "schedule": "0 17 * * 5", "deliver": "local"}')],
           gist="Claude แปล \"ทุกวันศุกร์ 17:00\" เป็น `0 17 * * 5` แล้วตั้งงานเอง",
           out_plain=["`tool_search` = ค้นหา tool ที่ถูกซ่อนไว้ก่อน", "`cronjob_manage` = tool ตั้งเวลา `input` คือสิ่งที่ Claude กรอก", "บรรทัด `result` มีคำตอบและยอด token (mock)"],
           read=[('"name": "cronjob_manage"', "tool ที่สร้างงาน", "`CRONJOB_SCHEMA` `tools/cronjob_tools.py:1145`", "same"), ('"schedule": "0 17 * * 5"', "ศุกร์ 17:00", "ช่องสุดท้าย 5 = วันศุกร์", "same"), ('"type": "result"', "คำตอบและยอด token", "ตัวเลขเป็นของ mock", "diff")]),
    K.answers("อ่านคำตอบของ Claude แบบอ่านง่าย", "ตรวจคำตอบและวันที่ได้จากข้อความจริง ไม่ต้องไล่หาใน JSON", "", "c1-friday.jsonl", o("53-answers.out"),
              ["ตรวจ 2 อย่าง: ชื่องานเป็น `lab53-friday` และวันที่ในคำตอบเป็นวันศุกร์ เวลา 17:00", "คำตอบเป็นแค่คำพูดของ Claude หลักฐานว่าตั้งงานจริงคือกล่องถัดไป"],
              [("tool ที่ใช้: tool_search, cronjob_manage", "ใช้ tool ตั้งเวลาจริง", "ไม่มี `cronjob_manage` = Claude แค่พูดว่าตั้งแล้ว", "near"), ("lab53-friday", "ชื่องานที่สั่ง", "มาจาก p1-friday.txt", "near"), ("17:00", "เวลาที่ Claude บอก", "เทียบกับ Next run ในกล่องถัดไป", "near")],
              "Claude บอกว่าตั้งงานแล้ว พร้อมวันเวลาของรอบแรก"),
    K.short("ดูงานทั้งหมดที่ตั้งไว้", "เทียบ 3 งานในหน้าเดียว และจับผิดวันที่", "hermes cron list | grep -F -e 'Name:' -e 'Schedule:' -e 'Mode:' -e 'Changed:' -e 'Next run:'", "แสดงงานตามเวลาทุกงาน เฉพาะช่องที่ต้องตรวจ",
            "`hermes cron list` = อ่าน jobs.json มาจัดหน้า (ของเต็มมีงานละ 8-11 บรรทัด) · `grep -F -e '...'` = เก็บเฉพาะบรรทัดที่มีคำนั้น ใส่ได้หลายคำ · อยากดูครบทุกช่องให้รัน `docker compose exec -T hermes hermes cron list` · " + NOCH, o("53-list-short.out"),
            [SWN, "ไม่มี lab53-friday = Claude ยังไม่ได้ตั้ง ดูบรรทัด `tool ที่ใช้` ในกล่องก่อนหน้า"], JOBS, "อ่านสมุดนัด", "",
            gist="มี 3 งาน: ไม่ใช้ Claude, ใช้ Claude แบบมีตัวเฝ้า และงานที่ Claude ตั้งให้",
            out_plain=["`Name` ขึ้นงานใหม่ 1 งาน", "งานแรก `Mode: no-agent` = ไม่เสีย token", "งานที่สอง `Changed` = ครั้งล่าสุดที่ข้อมูลเปลี่ยน", "`⚠ install out of sync` อาจขึ้นมาด้วย ข้ามได้ (บท 18)"],
            read=[("Mode:      no-agent", "ไม่ปลุก Claude", "", "same"), ("Changed:", "ตัวเฝ้าเห็นการเปลี่ยนครั้งล่าสุด", "ตรงกับรอบที่ 3", "diff"), ("Schedule:  0 17 * * 5", "งานจากแชต", "ตรวจว่า Next run เป็นวันศุกร์จริง", "same")]),
    K.box("ปิด Hermes แล้วรอ 5 นาที", "จำลองคอมพิวเตอร์ที่ปิดอยู่ตอนถึงเวลานัด", "docker compose stop", "หยุด container โดยไม่ลบข้อมูล", "`stop` = หยุดเฉย ๆ (บท 11) · gateway หยุด นาฬิกา cron จึงหยุดด้วย · จับเวลา 5 นาทีแล้วค่อยไปกล่องถัดไป · เปลี่ยนอะไร: Hermes ปิดชั่วคราว",
          "`Stopped` · ชื่อ container ในตัวอย่างเขียนให้ตรงเครื่องคุณ · " + UNT, " " + _STOP[0], ["undo: `docker compose up -d`"], [CMD, CLI, ENG, TICK], [("cmd", "cli", "สั่ง stop", "", "คำสั่ง", "docker compose stop"), ("cli", "eng", "หยุด container", "", "API", "POST /containers/.../stop"), ("eng", "tick", "นาฬิกา cron หยุดตาม", "ticker เป็น thread ใน gateway ไม่มีใครเดินแทน", "ผล", "ไม่มีรอบใหม่ใน 5 นาที")]),
    K.box("เปิด Hermes กลับมา แล้วรออีก 2 นาที", "ให้ cron เจอว่าตัวเองพลาดนัด", "docker compose up -d", "เปิด container เดิมขึ้นมา", "บท 11 · รอ 2 นาทีให้ gateway บูตเสร็จและนาฬิกาตื่นรอบแรก · เปลี่ยนอะไร: Hermes กลับมาทำงาน",
          "`Started` · " + UNT, " " + _STOP[1], ["`error during connect` = เปิด Docker Desktop ก่อน"], [CMD, CLI, ENG, TICK, JOBS], [("cmd", "cli", "สั่ง up", "", "คำสั่ง", "docker compose up -d"), ("cli", "eng", "เริ่ม container เดิม", "", "API", "POST /containers/.../start"),
           ("tick", "jobs", "ตื่นมาเจอนัดที่เลยเวลา", "<code>get_due_jobs()</code> <code>cron/jobs.py:2836</code> → <code>fast_forward_missed_recurring()</code> <code>cron/missed_runs.py:78</code>", "agent.log", MISSED)]),
    K.hermes("ดูสมุดลงเวลาหลังปิดเครื่อง", "เห็นว่ารอบที่พลาดถูกยุบเป็นรอบเดียว", "cron runs --limit 6", "แสดง 6 รอบล่าสุดของทุกงาน ใหม่สุดอยู่บน", "`cron runs` = อ่าน `executions.db` (`cron_runs()` `hermes_cli/cron.py:345`) · `--limit 6` = 6 แถว · ถ้าจะดูงานเดียวต้องใส่ **id** ใส่ชื่อจะได้ `No cron execution attempts recorded.` · " + NOCH,
             o("53-runs.out"), ["ไม่มีแถว `missed` = ปิดไม่นานพอ (ต้องเกิน 2 นาที) ทำสองกล่องก่อนหน้าใหม่"], EXE, "อ่านสมุดลงเวลา", "<code>record_missed_occurrences()</code> <code>cron/executions.py:389</code>",
             gist="พลาดหลายนัด แต่รันชดเชยแค่ 1 รอบ", out_plain=["แถว `missed` = นัดที่พลาด พร้อมจำนวนและเหตุผล", "แถว `completed` ถัดขึ้นมา = รอบชดเชย 1 รอบ แล้วกลับสู่ปกติ", "`source=direct` = รอบที่คุณสั่งเองด้วย `cron run`"],
             read=[("missed", "นัดที่ไม่ได้รัน", "`cron/missed_runs.py:114`", "same"), ("collapsed into one catch-up run", "ยุบเป็นรอบเดียว", "กันงานรัวหลังเปิดเครื่อง ปิดได้ด้วย `cron.catch_up_missed` (`hermes_cli/config_defaults.py:1743`)", "same"), ("source=builtin", "นาฬิกาเป็นคนสั่ง", "ต่างจาก direct", "same")],
             variant=dict(of="รอ 2-3 นาที แล้วดูว่า cron รันเอง", ask="ถ้าเครื่องปิดอยู่ตอนถึงเวลานัด งานหายไหม", vs=[("gateway", "เปิดตลอด", "ปิด 5 นาที"), ("รอบที่ควรมี", "ตามตาราง", "พลาดหลายรอบ"), ("สิ่งที่ Hermes ทำ", "รันทีละรอบ", "จด `missed` แล้วรันชดเชย 1 รอบ")],
                          take="เปิดเครื่องมาแล้วได้ผลล่าสุด 1 ชุด ไม่ใช่กองงานค้าง")),
    K.script("ทำตาราง token", "เห็นว่ารอบไหนเสีย token รอบไหนฟรี", SHOW, "tokens", "รวม token ของทุกห้องในบทนี้ แล้วบันทึกเป็น tokens.md", "`tokens` = โหมดตาราง · ไม่เรียก Claude · เปลี่ยนอะไร: เขียน `lab53\\results\\tokens.md`", o("53-tokens.out"), [r"`No such file or directory ... results` = ยังไม่ได้สร้างโฟลเดอร์ results", "ต้องรันก่อนลบงาน เพราะใช้ชื่องานจาก jobs.json"],
             [(DB, "อ่านยอด token ของแต่ละห้อง", "ตาราง sessions (บท 50)", "source = cron, title = lab53-brief · ..."), (EXE, "นับจำนวนรอบ", "", "count(*) GROUP BY job_id"), (K.resn, "เขียน tokens.md", "", "results/tokens.md")],
             note="ตัวเลข token เป็นของ mock", gist="3 ห้องเสีย token 1 ห้องเป็น 0 และ lab53-low ไม่มีห้องเลย",
             out_plain=["แถวที่มี `cron` = ห้องที่งานตามเวลาเปิดเอง", "รอบที่ 2 เป็น 0 ทุกช่อง = ตัวเฝ้าหยุดไว้ก่อนถึง Claude", "ด้านล่างนับรอบทั้งหมด: lab53-low หลายรอบแต่ไม่มีในตาราง token"],
             read=[("| 0 | 0 | 0 | 0 | 0 |", "รอบที่ข้อมูลไม่เปลี่ยน", "มีห้องเปล่าถูกสร้าง แต่ไม่ได้เรียก Claude", "same"), ("c1-friday (สั่งในแชต)", "ห้องที่สั่งในแชต", "แพงสุดเพราะหลายรอบและมี tool", "diff"), ("- lab53-low:", "จำนวนรอบที่ไม่เสีย token", "ขึ้นกับเวลาที่คุณเปิดทิ้งไว้", "diff")]),
    K.win("ตรวจ agent.log: เรื่องที่ cron จดไว้", "ยืนยันทุกเหตุการณ์ในบทนี้จาก log จริง", rf'findstr /c:"cron.scheduler: Job" /c:"cron.scheduler: Running" /c:"cron.jobs: Job" {DD}\logs\agent.log', "ค้นบรรทัดของ cron ใน agent.log", NOCH, AG,
          ["ไม่มีบรรทัด = path ผิด หรือ log ถูกหมุนไปที่ `agent.log.1`"], AGLOG, "ค้นบรรทัดของ cron", "", note="บรรทัดจริงจาก cloud (ตัดบรรทัดยาว) · " + LOGNOTE, clip=True,
          gist="log เล่าเรื่องเดียวกับสมุดลงเวลา: ไม่เปลี่ยนก็งด, เปิดมาก็ชดเชย",
          out_plain=["`completed successfully` = รอบที่ปลุก Claude จบแล้ว 1 รอบ", "`monitor output unchanged` = สต๊อกไม่เปลี่ยน จึงไม่ปลุก Claude", "`missed its scheduled time` = เจอว่าพลาดนัดหลังเปิดเครื่อง"],
          read=[("monitor output unchanged", "รอบที่ 2 ถูกงด", "ตรงกับ `no_change` ในกล่องที่รันซ้ำ", "same"), ("missed its scheduled time", "พลาดนัด และกำลังรันชดเชย", "`cron/missed_runs.py:78` · grace=120s คือช้าได้ 2 นาที", "same"), ("completed successfully", "จบ 1 รอบ", "`cron/scheduler.py:2520`", "same")]),
    K.win("ตรวจ errors.log", "แน่ใจว่าไม่มีงานพังแบบเงียบ ๆ", rf'findstr /c:"ERROR" {DD}\logs\errors.log', "ค้นบรรทัด ERROR", "ไม่มีผล = ไม่มี ERROR · " + NOCH, "(ไม่มีบรรทัด = ไม่มี ERROR)", ["มีบรรทัดวันที่เก่า = มาจากบทก่อน ข้ามได้", "มี `cron` ในบรรทัดของวันนี้ = คัดลง diff.md"], ERRLOG, "ค้น ERROR", "",
          note="ใน cloud ไม่มี ERROR ระหว่างทดลอง · งานที่พังจะขึ้น `failed` ใน `cron runs` ด้วย"),
    K.win("เก็บ log เป็นไฟล์ผลทดลอง", "มีหลักฐานไว้เขียนบันทึกฝึกงาน", rf'findstr /c:"cron.scheduler: Job" /c:"cron.scheduler: Running" /c:"cron.jobs: Job" {DD}\logs\agent.log > {K.res}\agent-cron.log', "ค้นบรรทัดของบทนี้ทั้งไฟล์ แล้วเก็บลงไฟล์แทนการขึ้นจอ", "`findstr` = ค้นข้อความในไฟล์บน Windows (บท 25) · `/c:\"...\"` = ค้นทั้งวลี ใส่หลายอันได้ · ไฟล์นี้ยาวได้เพราะเก็บไว้เป็นหลักฐาน ไม่ต้องอ่านทั้งหมด · `>` = เขียนผลลงไฟล์แทนจอ · เปลี่ยนอะไร: มีไฟล์ `agent-cron.log`", "(ไม่มีข้อความ = สำเร็จ)", [r"`The system cannot find the path` = ยังไม่มีโฟลเดอร์ results"], K.resn, "เขียน agent-cron.log"),
    K.win("เก็บไฟล์ผลของทุกรอบ", "เก็บ output ไว้ก่อนลบงาน", rf"xcopy /s /i /y {DD}\cron\output {K.res}\output", "คัดลอกแฟ้มผลทุกงานไปไว้ใน results", "`xcopy` = คัดลอกทั้งโฟลเดอร์ (บท 23) · `/s` = รวมโฟลเดอร์ย่อย · `/i` = ปลายทางเป็นโฟลเดอร์ · `/y` = ทับโดยไม่ถาม · เปลี่ยนอะไร: มีสำเนาใน `results\\output`",
          "... File(s) copied", ["`0 File(s) copied` = path ต้นทางผิด"], K.resn, "คัดลอกไฟล์ .md ทุกรอบ", note="จำนวนไฟล์ขึ้นกับเวลาที่เปิดทิ้งไว้"),
    K.hermes("ลบงาน lab53-low", "หยุดงานที่รันทุกนาที", "cron remove lab53-low", "ลบงานเตือนของใกล้หมด", "`cron remove <ชื่อ>` · ไฟล์ผลและ skill ไม่ถูกลบ · ไม่เรียก Claude · เปลี่ยนอะไร: ลบ 1 งานจาก jobs.json", o("53-remove.out").split("\n")[0], ["`Failed to remove job: ... not found` = ลบไปแล้ว ดู `cron list`", "มีชื่อซ้ำหลายงาน = ลบด้วย id"], JOBS, "ลบแถวของงาน", "", clip=False),
    K.hermes("ลบงาน lab53-brief", "ไม่ให้ cron ปลุก Claude ในเช้าที่สต๊อกเปลี่ยน (มีค่าใช้จ่าย)", "cron remove lab53-brief", "ลบงานสรุปสต๊อก", "เหมือนกล่องก่อน · เปลี่ยนอะไร: ลบ 1 งาน", next(l for l in o("53-remove.out").split("\n") if "lab53-brief" in l), ["`Failed to remove job: ... not found` = ลบไปแล้ว"], JOBS, "ลบแถวของงาน", "", clip=False),
    K.hermes("ลบงาน lab53-friday", "งานนี้ไม่มีตัวเฝ้า ถ้าไม่ลบจะปลุก Claude และเสีย token ทุกวันศุกร์", "cron remove lab53-friday", "ลบงานเตือนวันศุกร์", "เหมือนกล่องก่อน · เปลี่ยนอะไร: ลบ 1 งาน", next(l for l in o("53-remove.out").split("\n") if "lab53-friday" in l), ["`Failed to remove job: ... not found` = ชื่องานที่ Claude ตั้งอาจต่างไป ดู `cron list`"], JOBS, "ลบแถวของงาน", "", clip=False),
    K.hermes("ยืนยันว่าไม่มีงานค้าง", "ปิดท้ายบทอย่างสะอาด", "cron list", "แสดงงานที่ยังเหลือ", NOCH, o("53-list-final.out"), ["ยังมีชื่อ lab53 = ลบซ้ำด้วย id"], JOBS, "อ่านสมุดนัด", "", note="ถ้าคุณมีงานจากบทก่อน จะยังแสดงอยู่ ถูกต้องแล้ว",
             gist="ไม่มีงาน lab53 เหลือ", out_plain=["ไม่มีงาน = cron ไม่ทำอะไรและไม่เสีย token"], read=[("No scheduled jobs", "ไม่มีงานเหลือ", "ของคุณอาจมีงานเก่าอยู่", "diff")]),
] + K.finish(SCORE, ["K = นาฬิกาและไฟล์, M = ตัวเฝ้า, C/D = แชตและปิดเครื่อง, T/L/Z = token, log, เก็บกวาด", "คำตอบทุกข้อหาได้จากผลของกล่องก่อนหน้า ไม่ต้องรันใหม่", "คำถามท้าย 3 ข้อใช้เขียนบันทึกฝึกงานได้"],
             [("K1 `hermes cron status`", "ข้อแรกของเฉลย", "ติ๊กตามผลจริง", "same")])


def k(title):
    return next(i for i, b in enumerate(B, 1) if b["title"].startswith(title))


MAIN = main_flow([TICK, JOBS, EXE, RUNJ, SCR, CLAUDE, OUTD, AGLOG, K.resn], [
    ("tick", "jobs", "① ตื่นทุก 60 วินาที ถามว่างานไหนถึงเวลา", "<code>tick()</code> <code>cron/scheduler_tick.py:33</code> → <code>get_due_jobs()</code> <code>cron/jobs.py:2836</code>", "jobs.json", '"next_run_at": "2026-12-23T08:00:00+07:00"'),
    ("tick", "exe", "② จองรอบในสมุดลงเวลา", "<code>create_execution()</code> <code>cron/executions.py:255</code>", "แถว", "job=... source=builtin status=claimed"),
    ("tick", "runj", "③ เรียก run_job()", "<code>cron/scheduler.py:2434</code>", "งาน", "lab53-brief"),
    ("runj", "scr", "④ รันโปรแกรมก่อน", "no-agent: ผลคือข้อความนี้เลย · monitor: เอาไปเทียบกับครั้งก่อน", "stdout", "นมข้นจืด | เหลือ 3 | ขั้นต่ำ 10 | ขายอยู่"),
    ("runj", "claude", "⑤ ข้อมูลเปลี่ยน จึงปลุก Claude", "prompt = คำแนะนำ cron + skill + diff (<code>cron/scheduler_prompt.py:310</code>)", "prompt (ย่อ)", "## MONITOR CHANGE DETECTED\n-นมข้นจืด | เหลือ 10\n+นมข้นจืด | เหลือ 3"),
    ("claude", "runj", "⑥ คำตอบ", "ห้องใหม่ source = cron", "ข้อความ (mock)", "- นมข้นจืด: เหลือ 3 ขั้นต่ำ 10 → สั่ง 17"),
    ("runj", "outd", "⑦ เก็บผลเป็นไฟล์", "<code>save_job_output()</code> <code>cron/jobs.py:3321</code>", "ไฟล์", "output/<job_id>/<วันเวลา>.md"),
    ("runj", "aglog", "⑧ จด log และปิดรอบ", "<code>cron/scheduler.py:2520</code>", "agent.log", "Job 'lab53-brief' completed successfully"),
    ("exe", "resn", "⑨ ตาราง token + score.md", "cronshow.py tokens", "results", "tokens.md · score.md · diff.md"),
], [("เวลาปัจจุบัน", "งานที่ถึงเวลา"), ("งาน", "เลขรอบ"), ("งาน", "เริ่มรัน"), ("ชื่อสคริปต์", "stdout"), ("diff + skill", "คำขอไป Claude"), ("prompt", "คำตอบ"), ("คำตอบ", "ไฟล์ .md"), ("ผลของรอบ", "บรรทัด log"), ("state.db + executions.db", "ตาราง")])
MAIN_TITLE = "① ticker → ② executions.db → ③ run_job → ④ สคริปต์ → ⑤ Claude → ⑥ คำตอบ → ⑦ output → ⑧ log → ⑨ ตาราง token"
MAIN_INTRO = f"ผลจริงจาก cloud (2026-12-22) กับ image v0.23.6 และ mock server แทน Claude (คำตอบและ token เป็นของ mock) · {UNT}"
FLOW_INTRO = f"ทดสอบใน cloud 2026-12-22 (คำตอบและ token ของ Claude เป็น mock) · {UNT}"
LEAD = ("บทที่ 4 ของ phase 5 (State): <b>cron</b> (ตัวตั้งเวลา) ทำให้ Hermes ทำงานเองโดยไม่ต้องมีคนพิมพ์ · บทนี้ตั้งงานให้ร้านกาแฟสมมติ 3 แบบ: โปรแกรมล้วนที่ไม่เสีย token, งานที่ปลุก Claude เฉพาะตอนสต๊อกเปลี่ยน และงานที่สั่งเป็นภาษาคนในแชต "
        "· แล้วลองปิดเครื่อง 5 นาทีเพื่อดูว่านัดที่พลาดเป็นยังไง · จบด้วยตาราง token, ตรวจ log และ score.md")
BADGE = (f"<b>บทนี้เรียก Claude จริง 3 ครั้ง</b> (กล่องที่ {k(_R1)}, {k(_R3)}, {k('สั่งในแชต')}) · ผลตัวอย่างมาจาก cloud ที่ใช้ mock server แทน Claude: ตารางงาน ไฟล์ผล และ log เป็นของจริง "
         "แต่<b>คำตอบและตัวเลข token เป็นของ mock</b> · <b>ไม่ต้องแปะทีละกล่อง</b> ท้ายบทแปะ diff.md, tokens.md, score.md รวมในข้อความเดียว")
SAFE = ("<b>ปลอดภัย:</b> ข้อมูลร้านเป็นของสมมติ · cronshow.py อ่านอย่างเดียว · ไม่พิมพ์ .env หรือ key · <b>อย่าข้ามกล่องลบงาน 3 กล่อง</b> ไม่อย่างนั้น lab53-brief จะปลุก Claude ทุกเช้าที่สต๊อกเปลี่ยน · "
        f"ไฟล์ใหม่: <code>hermes-data\\lab53\\</code>, <code>hermes-data\\scripts\\lab53_*.py</code>, <code>hermes-data\\skills\\lab53\\</code>, <code>hermes-docker\\lab53\\</code> · ย้อนกลับ: <code>rmdir /s {DD}\\lab53</code>, <code>rmdir /s {DD}\\skills\\lab53</code>, <code>del {DD}\\scripts\\lab53_*.py</code>")
MAP = ("<b>Windows host</b> (CMD, VS Code) → <b>Docker Desktop (WSL2)</b> → <b>container</b>: gateway ที่มี cron ticker อยู่ข้างใน → <b>อินเทอร์เน็ต</b>: Claude (เฉพาะรอบที่ต้องใช้) · "
       "<b>hermes-data</b>: <code>cron\\jobs.json</code>, <code>cron\\executions.db</code>, <code>cron\\output\\</code>, <code>scripts\\</code>, <code>lab53\\</code> · บทนี้ไฮไลต์ cron")
CONCEPT = '''
    <h2 id="concept">2. ก่อนลงมือ: cron ของ Hermes ทำงานยังไง</h2>
    <h3 id="what">2.1 นาฬิกาอยู่ใน gateway</h3>
    <p><b>cron</b> (ชื่อมาจากตัวตั้งเวลาของ Linux) ใน Hermes ไม่ใช่โปรแกรมแยก แต่เป็น thread ใน gateway: ''' + cref("cron/scheduler_provider.py", 480, "class InProcessCronScheduler", "<code>InProcessCronScheduler</code>") + ''' ตื่นทุก ''' + cref("cron/jobs.py", 109, "TICKER_INTERVAL_SECONDS = 60", "60 วินาที") + ''' แล้วเรียก ''' + cref("cron/scheduler_tick.py", 33, "def tick(", "<code>tick()</code>") + ''' ·
    ผลที่ตามมา: ปิด container = ไม่มีงานรัน และนัดคลาดได้ไม่เกินราว 1 นาทีเพราะต้องรอรอบตื่น</p>
    <h3 id="kinds">2.2 งาน 3 แบบ เรียงจากถูกไปแพง</h3>
''' + table(("แบบ", "ใครทำงาน", "เสีย token เมื่อไร", "โค้ด"), [
    ("<code>--no-agent --script</code>", "โปรแกรมของคุณอย่างเดียว ไม่พิมพ์อะไร = เงียบ", "ไม่เสีย", cref("cron/scheduler.py", 1450, "def _run_no_agent_job")),
    ("<code>--monitor-script</code> + prompt/skill", "โปรแกรมเฝ้าก่อน แล้วปลุก Claude เฉพาะเมื่อผลเปลี่ยน", "เฉพาะรอบที่ข้อมูลเปลี่ยน", cref("cron/monitor.py", 155, "def check_monitor")),
    ("prompt/skill ธรรมดา", "Claude ทุกรอบ", "ทุกรอบ", cref("cron/scheduler_prompt.py", 310, "def _build_job_prompt"))]) + '''
    <h3 id="missed">2.3 ถ้าเครื่องปิดตอนถึงเวลานัด</h3>
    <p>เปิดมาแล้ว ''' + cref("cron/missed_runs.py", 78, "def fast_forward_missed_recurring", "<code>fast_forward_missed_recurring()</code>") + ''' ดูว่าช้าเกิน grace (เวลาที่ยอมให้ช้า) ไหม · grace = ครึ่งหนึ่งของรอบ แต่ไม่ต่ำกว่า 2 นาทีและไม่เกิน 2 ชั่วโมง (''' + cref("cron/jobs.py", 951, "def _compute_grace_seconds") + ''') ·
    ถ้าเกิน Hermes ยุบทุกนัดที่พลาดเป็น<b>รอบชดเชย 1 รอบ</b> · ไม่อยากให้ชดเชย ตั้ง ''' + cref("hermes_cli/config_defaults.py", 1743, '"catch_up_missed": True', "<code>cron.catch_up_missed</code>") + ''' เป็น false</p>
    <h3 id="limits">2.4 สิ่งที่ Claude ในงาน cron ทำไม่ได้</h3>
    <p>ไม่มีคนนั่งตอบ จึงถูกตัด tool ถามกลับ (clarify) และส่งข้อความเอง (messaging) และห้ามตั้งงาน cron ซ้อน เพื่อกันวนไม่รู้จบ (''' + cref("cron/scheduler.py", 419, "def _resolve_cron_disabled_toolsets", "<code>_resolve_cron_disabled_toolsets()</code>") + ''')</p>
'''
FLOW_P = "ภาพรวม 1 รอบของ lab53-brief ตอนที่สต๊อกเปลี่ยน: นาฬิกาตื่น → จองรอบ → รันตัวเฝ้า → ปลุก Claude → เก็บผล → จด log"
_P = lambda c, w: [f"<code>/opt/data/{c}</code>", f"<code>hermes-data\\{w}</code>"]
SHAPE_ROWS = [
    ["1 งานใน <code>jobs[]</code>", "<code>{id, name, schedule: {kind, minutes|expr, display}, next_run_at, last_run_at, last_status, no_agent, script, monitor_script, skills, deliver, ...}</code>", "นัดหมาย 1 งาน", "<code>cron/jobs.py:1775</code>", "ticker, <code>cron list</code>"] + _P("cron/jobs.json", "cron\\jobs.json"),
    ["แถวใน <code>executions</code>", "<code>{id, job_id, source, status, claimed_at, started_at, finished_at, error}</code>", "หลักฐาน 1 รอบ · source: builtin (นาฬิกา) / direct (สั่งเอง)", "<code>cron/executions.py:255</code>", "<code>cron runs</code>, cronshow.py"] + _P("cron/executions.db", "cron\\executions.db"),
    ["ไฟล์ผลของรอบ", "markdown: หัวข้อ, เวลา, prompt, <code>## Response</code>", "คำตอบเต็มของรอบนั้น (เก็บล่าสุด 50 ไฟล์ต่องาน)", "<code>cron/jobs.py:3321</code>", "คุณ, cronshow.py"] + _P("cron/output/&lt;job_id&gt;/*.md", "cron\\output\\&lt;job_id&gt;\\*.md"),
    ["<code>ticker_heartbeat</code>", "ตัวเลขเวลา (วินาที)", "ชีพจรของนาฬิกา", "<code>cron/jobs.py:1277</code>", "<code>cron status</code>"] + _P("cron/ticker_heartbeat", "cron\\ticker_heartbeat"),
    ["สคริปต์ของงาน", "ไฟล์ .py ที่ stdout คือผล", "ต้องอยู่ในโฟลเดอร์ scripts เท่านั้น", "คุณ", "<code>cron/scheduler_script.py:337</code>"] + _P("scripts/lab53_low.py", "scripts\\lab53_low.py"),
    ["ห้องของรอบที่ใช้ Claude", "แถว sessions: <code>source=\"cron\"</code>, <code>title=\"lab53-brief · ...\"</code>", "ยอด token ต่อรอบ", "gateway", "cronshow.py tokens"] + _P("state.db", "state.db"),
]
CODE_P = "เรียงตามเวลาจริงของ 1 รอบ: นาฬิกา → สมุดนัด → สมุดลงเวลา → สคริปต์/ตัวเฝ้า → prompt → ไฟล์ผล → นัดที่พลาด → tool ในแชต"
REFS = [
    [("cron/scheduler_provider.py", "480", "class InProcessCronScheduler", "<code>InProcessCronScheduler</code>"), ("cron/scheduler_tick.py", "33", "def tick(", "<code>tick()</code>"), ("cron/jobs.py", "1277", "def record_ticker_heartbeat", "<code>record_ticker_heartbeat()</code>")],
    [("cron/jobs.py", "791", "def parse_schedule", "<code>parse_schedule()</code>"), ("cron/jobs.py", "1775", "def create_job(", "<code>create_job()</code>"), ("cron/jobs.py", "2836", "def get_due_jobs", "<code>get_due_jobs()</code>")],
    [("cron/executions.py", "69", "def _initialize_schema", "ตาราง executions"), ("cron/executions.py", "255", "def create_execution(", "<code>create_execution()</code>")],
    [("cron/scheduler.py", "2434", "def run_job(", "<code>run_job()</code>"), ("cron/scheduler.py", "1450", "def _run_no_agent_job(", "<code>_run_no_agent_job()</code>"), ("cron/scheduler.py", "1497", "def _apply_monitor_gate(", "<code>_apply_monitor_gate()</code>"), ("cron/monitor.py", "45", "def hash_monitor_output", "<code>hash_monitor_output()</code>"), ("cron/scheduler_script.py", "337", "def _resolve_script_path", "<code>_resolve_script_path()</code>")],
    [("cron/scheduler_prompt.py", "270", "_CRON_HINT = (", "คำแนะนำ cron"), ("cron/scheduler_prompt.py", "310", "def _build_job_prompt(", "<code>_build_job_prompt()</code>"), ("cron/jobs.py", "3321", "def save_job_output", "<code>save_job_output()</code>")],
    [("cron/missed_runs.py", "78", "def fast_forward_missed_recurring", "<code>fast_forward_missed_recurring()</code>"), ("cron/executions.py", "389", "def record_missed_occurrences(", "<code>record_missed_occurrences()</code>")],
    [("tools/cronjob_tools.py", "1145", "CRONJOB_SCHEMA = {", "CRONJOB_SCHEMA"), ("tools/cronjob_tools.py", "796", "def _action_run", "<code>_action_run()</code>")],
]
HANDS_P = ("ใช้ CMD หน้าต่างเดียวและ VS Code · ทุกกล่องอยู่ที่ <code>D:\\hermes-learn\\hermes-docker</code> · ไฟล์ที่สร้างเอง 8 ไฟล์ (รวม score.md และ diff.md) · ผลทดลองอยู่ใน <code>hermes-data\\lab53\\results\\</code> · <b>เรียก Claude จริง 3 ครั้ง</b> · "
           "มีช่วงรอ 4 ช่วง (2-3 นาที สองครั้ง, ปิดเครื่อง 5 นาที และหลังเปิดเครื่อง 2 นาที)")
GH_EXTRA = ""
DESIGN = ("<b>(1) ถามก่อนว่าต้องใช้ Claude ไหม:</b> งานตรวจตัวเลขใช้ --no-agent งานที่ต้องตัดสินใจค่อยปลุก Claude · <b>(2) ให้เหตุการณ์ปลุก ไม่ใช่เวลา:</b> ตัวเฝ้าทำให้ตรวจถี่ได้โดยไม่จ่าย token ตอนที่ไม่มีอะไรเปลี่ยน · "
          "<b>(3) มีหลักฐานทุกรอบ:</b> executions.db + output ใช้ตรวจย้อนหลังได้ · <b>(4) เผื่อเครื่องปิด:</b> งานควรรันซ้ำได้โดยไม่พัง เพราะรอบชดเชยมาช้ากว่านัด · <b>(5) เครื่องที่รัน cron ต้องเปิดตลอด</b> ระบบจริงจึงควรอยู่บน server")
CHECKLIST = ["เล่นภาพเดียวจบครบ และเล่าได้ว่านาฬิกาอยู่ที่ไหน", "ตั้งงาน no-agent แล้วเห็นรันเองใน executions.db", "เห็นรอบที่ตัวเฝ้างดปลุก Claude (no_change) และรอบที่ปลุก (diff)", "สั่งตั้งงานในแชต แล้วตรวจวันศุกร์ใน cron list", "ปิดเครื่อง 5 นาที แล้วเห็น missed + รอบชดเชย 1 รอบ", "ลบงาน lab53 ครบ 3 งาน", "กรอก score.md และแปะ 3 ไฟล์กลับ"]
GOALS = ["รู้ว่า cron ของ Hermes เป็นนาฬิกาใน gateway และเก็บข้อมูลไว้ที่ไหน", "เลือกแบบงานให้เหมาะ: โปรแกรมล้วน, มีตัวเฝ้า หรือปลุก Claude ทุกรอบ", "ตั้งงานได้ทั้งด้วยคำสั่งและด้วยภาษาคนในแชต", "อธิบายได้ว่าเกิดอะไรกับนัดที่พลาดตอนเครื่องปิด", "ตรวจผลจาก executions.db, output และ log แล้วให้คะแนนตัวเอง"]
PREREQ = "บท 11 (compose up/stop), บท 30 (<code>python3 - &lt; ไฟล์</code>), บท 41 (Tool Search), บท 49 (--query-file, stream-json, เขตเวลา), บท 50 (state.db และ <code>lab50\\answer.py</code> กล่องที่ 27), บท 52 (SKILL.md)"
FILES_MD = ["`cron/scheduler_provider.py:480` · `cron/scheduler_tick.py:33` · `cron/jobs.py:791`, `:951`, `:1277`, `:1775`, `:2836`, `:3321`",
            "`cron/scheduler.py:419`, `:1450`, `:1497`, `:2434` · `cron/monitor.py:45`, `:155` · `cron/scheduler_prompt.py:270`, `:310` · `cron/scheduler_script.py:337`",
            "`cron/executions.py:69`, `:255`, `:389` · `cron/missed_runs.py:78` · `tools/cronjob_tools.py:796`, `:1145` · `hermes_cli/config_defaults.py:1743`"]
OPEN_Q = ["คำตอบและ token เป็นของ mock: รอผลจริงบน Windows ว่า Claude จริงคิด 17 ถูก และเลือก cronjob_manage เองไหม", "ถ้าคอมพิวเตอร์ sleep (ไม่ใช่ปิด container) นัดที่พลาดจะถูกชดเชยแบบเดียวกันไหม: ยังไม่ยืนยัน"]
NOTES_TOP = ("> ผลตัวอย่างเป็นผลจริงจาก cloud (2026-12-22) กับ image v0.23.6 · **cloud ไม่มี API key จริง จึงใช้ mock server แทน Claude**: ตารางงาน executions.db ไฟล์ผล และ log เป็นของจริง แต่คำตอบและตัวเลข token เป็นของ mock\n"
             "> **เรียก Claude จริง 3 ครั้ง** · ท้ายบทแปะ `diff.md`, `tokens.md`, `score.md` ในข้อความเดียว · **ยังไม่ได้ทดสอบบน Windows**")
MERMAID = """flowchart TD
  T[cron ticker ใน gateway ทุก 60 วินาที] --> J[(cron/jobs.json)]
  J -->|ถึงเวลา| E[(cron/executions.db)]
  E --> R[run_job]
  R -->|no-agent| S[สคริปต์ lab53_low.py]
  R -->|monitor| M[สคริปต์ lab53_stock.py]
  M -->|ผลเหมือนเดิม| N[no_change ไม่ปลุก Claude]
  M -->|ผลเปลี่ยน + diff| A[Claude + skill stock-brief]
  S --> O[(cron/output)]
  N --> O
  A --> O
  C[แชต: cronjob_manage] --> J
  O --> K[cronshow.py tokens / score.md]"""
QUIZ = [
    (2, "ปิด Docker Desktop ทั้งคืน งาน cron ของ Hermes จะเป็นยังไง", ["Windows รันแทน", "รันบน cloud ของ Anthropic", "ไม่รัน เพราะนาฬิกาอยู่ใน gateway", "รันครึ่งเดียว"], "หัวข้อ 2.1 · <code>cron/scheduler_provider.py:480</code>"),
    (1, "ตัวเฝ้า (monitor script) พิมพ์เวลาปัจจุบันทุกครั้ง จะเกิดอะไร", ["ไม่มีอะไรต่าง", "ผลต่างทุกรอบ จึงปลุก Claude ทุกรอบและเสีย token", "Hermes ตัดเวลาออกให้", "งานพัง"], "<code>cron/monitor.py:45</code> ทำ hash จากข้อความที่พิมพ์"),
    (0, "ปิดเครื่องจนงานพลาด 20 นัด เปิดมาแล้ว Hermes ทำอะไร (ค่าเริ่มต้น)", ["รันชดเชย 1 รอบ และจดว่าพลาดกี่นัด", "รันครบ 20 รอบ", "ลบงานทิ้ง", "ถามคุณก่อน"], f"<code>cron/missed_runs.py:78</code> · กล่องที่ {k('ดูสมุดลงเวลา')}"),
    (3, "<code>Ran now: succeeded.</code> บอกอะไร", ["Claude ตอบแล้ว", "ส่งข้อความเข้าแชตแล้ว", "ข้อมูลเปลี่ยน", "รอบนี้จบโดยไม่มี error (Claude อาจไม่ได้ทำงาน)"], f"กล่องที่ {k(_R2)} ไม่ได้ปลุก Claude แต่ยัง succeeded"),
]
LEARN = [("เรื่องที่จะเข้าใจ", ["นาฬิกา cron อยู่ใน gateway ตื่นทุก 60 วินาที", "งานมี 3 แบบ: โปรแกรมล้วน, มีตัวเฝ้า, ปลุก Claude ทุกรอบ", "นัดที่พลาดถูกยุบเป็นรอบชดเชยรอบเดียว"]),
         ("สิ่งที่จะลงมือทำเป็น", ["ตั้ง ดู สั่งรัน และลบงานด้วย <code>hermes cron</code>", "เขียนตัวเฝ้าที่ปลุก Claude เฉพาะตอนข้อมูลเปลี่ยน", "ตั้งงานด้วยภาษาคน แล้วตรวจว่าวันเวลาถูก", "อ่าน executions.db, ไฟล์ผล และ log เพื่อยืนยันว่ารันจริง"])]
OUTCOMES = [(f"ขั้น {k('รอ 2-3 นาที แล้วดูว่า')}: งานรันเองและเงียบ", "ตั้งงานตรวจถี่ ๆ ได้โดยไม่รบกวนและไม่เสีย token"),
            (f"ขั้น {k(_R2)} เทียบ {k(_R3)}: ไม่เปลี่ยน = 0 token, เปลี่ยน = Claude ได้ diff", "ใช้กับการเฝ้าไฟล์ ราคา หรือสถานะระบบ"),
            (f"ขั้น {k('สั่งในแชต')}: ภาษาคนกลายเป็น <code>0 17 * * 5</code>", "ให้คนที่ไม่รู้จัก cron ตั้งงานเองได้ แต่ต้องตรวจ Next run"),
            (f"ขั้น {k('ดูสมุดลงเวลา')}: พลาดหลายนัด รันชดเชยรอบเดียว", "วางแผนได้ว่างานไหนต้องอยู่บนเครื่องที่เปิดตลอด")]
_tk = [[c.strip() for c in l.strip("|").split("|")] for l in o("53-tokens.out").split("\n") if l.startswith("| lab53") or l.startswith("| c1")]
_num = lambda r: sum(int(r[i].replace(",", "")) for i in (3, 4, 5))
_c1 = next(r for r in _tk if r[0].startswith("c1"))
_br = [r for r in _tk if r[0].startswith("lab53-brief")]
assert len(_br) == 3, _tk
AFTER = K.after(
    "ตัวเลขจาก <code>results\\tokens.md</code> ใน cloud (mock) · <b>ของคุณจะต่าง แต่ลำดับควรคล้ายกัน</b> · คำสั่งดู token: กล่อง \"ทำตาราง token\"",
    [("c1-friday (สั่งตั้งงานในแชต)", f"{_num(_c1):,}", f"{_c1[2]} รอบ Claude: ค้น tool → สร้างงาน → ตอบ ทุกรอบส่ง prompt ทั้งก้อนใหม่"),
     ("lab53-brief รอบที่ 3 (สต๊อกเปลี่ยน)", f"{_num(_br[2]):,}", "1 รอบ Claude · มี skill + diff + ตาราง"),
     ("lab53-brief รอบที่ 1 (ครั้งแรก)", f"{_num(_br[0]):,}", "1 รอบ Claude · มี skill + ตาราง ยังไม่มี diff"),
     ("lab53-brief รอบที่ 2 (ไม่เปลี่ยน)", "0", "ตัวเฝ้างดปลุก Claude"),
     ("lab53-low (ทุกรอบ)", "0", "โปรแกรมล้วน ไม่มีห้องใน state.db")],
    "ตั้งงานด้วยแชตแพงครั้งเดียว ส่วนงานที่รันทุกวันถูกลงมากเมื่อมีตัวเฝ้า · ไฟล์ผลทดลอง: <code>tokens.md</code>, <code>c1-friday.jsonl</code>, <code>answers.md</code>, <code>agent-cron.log</code>, <code>output\\</code>, <code>score.md</code>, <code>diff.md</code>",
    [("<code>every 1m</code> รันจริงห่างกันราว 2 นาที", "cloud", "นัดถัดไปนับจากตอนที่รอบก่อนจบ แล้วต้องรอนาฬิกาที่ตื่นทุก 60 วินาทีอีกรอบ (<code>cron/jobs.py:2430</code>, <code>:109</code>)", "งานที่ต้องตรงเวลาใช้ cron expression แทน every เช่น <code>* * * * *</code> = ทุกนาทีตามนาฬิกา"),
     ("<code>cron runs lab53-low</code> ขึ้นว่าไม่มีรอบเลย", "cloud", "คำสั่งนี้กรองด้วย id ตรง ๆ ไม่แปลชื่อให้ (<code>hermes_cli/cron.py:345</code>) ต่างจาก <code>cron run</code> และ <code>cron remove</code>", "ใส่ id หรือไม่ใส่อะไรเลยแล้วใช้ <code>--limit</code>"),
     ("รอบที่งดปลุก Claude ยังสร้างห้องเปล่าใน state.db", "cloud", "Hermes เปิดห้องตอนรับงานเข้าคิว (<code>gateway/session_cron.py:208</code>) ก่อนตรวจตัวเฝ้า", "ห้องนั้น 0 token ไม่เสียเงิน แต่ทำให้รายการห้องยาวขึ้น"),
     ("log ของงาน no-agent เขียนว่า <code>agent returned [SILENT]</code>", "cloud", "ใช้ข้อความ log ร่วมกับงานที่มี agent (<code>cron/scheduler.py:2984</code>)", "ดู <code>Mode</code> ใน cron list ถ้าสงสัยว่าใช้ Claude ไหม"),
     ("สคริปต์ต้องอยู่ใน <code>hermes-data\\scripts</code>", "ข้อจำกัด", "<code>cron/scheduler_script.py:337</code> ปฏิเสธ path นอกโฟลเดอร์นี้", "วางสคริปต์ให้ถูกที่ ส่วนข้อมูลอยู่ที่อื่นได้"),
     ("ข้อจำกัดของการทดลองใน cloud", "cloud", "ไม่มี API key จริง คำตอบและ token มาจาก mock", "รอผลจริงบน Windows แล้วแก้ตัวเลขในบท")],
    [("(ทุกแถวให้ทำก่อนกล่องลบงาน) ให้ lab53_stock.py พิมพ์เวลาด้วย แล้ว <code>cron run</code> สองครั้ง", "ตัวเฝ้าเสียเปล่า Claude ถูกปลุกทุกรอบ", "cronshow.py tokens"),
     ("ตั้งงานเดียวกันโดยไม่มี <code>--monitor-script</code>", "จ่าย token ทุกรอบแม้สต๊อกไม่เปลี่ยน", "cronshow.py tokens"),
     ("ตั้ง <code>cron.catch_up_missed</code> เป็น false แล้วปิดเครื่อง 5 นาทีอีกครั้ง", "ไม่มีรอบชดเชย ข้ามไปนัดถัดไปเลย", "cron runs --limit 6")])
# กล่องตรวจ log: แสดงแค่บรรทัดท้ายของบทนี้ (รูปแบบเดียวกับบท 50-52)
logtail.apply(B, {"ตรวจ agent.log: เรื่องที่ cron จดไว้": (["completed successfully", "monitor output unchanged", "missed its scheduled time"], "agent.log", 8),
                  "ตรวจ errors.log": (["ERROR"], "errors.log", 5)}, CMD, CLI, F)
for _b in B:
    if _b["title"] == "ตรวจ errors.log":  # ERROR มีน้อย 5 บรรทัดท้ายจึงอาจเป็นของบทเก่า
        _b["explain"] = _b["explain"].replace("= ของบทนี้ ไม่มีบรรทัดเก่าจากบทก่อน ๆ", "ให้ดูวันที่หน้าบรรทัด เพราะถ้าบทนี้ไม่มี ERROR จะเห็นของบทเก่าแทน")
        assert "ให้ดูวันที่หน้าบรรทัด" in _b["explain"]
finalize(B)
