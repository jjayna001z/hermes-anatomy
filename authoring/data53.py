# data53.py: เนื้อหาบท 53 cron (phase 5 บทที่ 4)
# ทดสอบคำสั่งใน cloud 2026-12-22 (cloud-test/run53.sh) กับ image v0.23.6 + mock server แทน Claude (cloud ไม่มี API key จริง)
# token และคำตอบเป็นของ mock · ตารางงาน, executions.db, ไฟล์ผล และ log เป็นของจริง
import re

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
LOW_PY, STOCK_PY, BROKEN_PY, SKILL_MD, CSV, P1, SCORE = (raw(f) for f in ("lab53_low.py", "lab53_stock.py", "lab53_broken.py", "SKILL.md", "stock.csv", "p1-friday.txt", "score.md"))
CSV2 = CSV.replace("นมข้นจืด,10,10", "นมข้นจืด,3,10")
SKD = DD + r"\skills\lab53\stock-brief"
AG = o("53-ag.out", 230)
_ag = AG.split("\n")
MISSED = next(l for l in _ag if "missed its scheduled time" in l)
C1 = K.jsonl("53-c1.jsonl")
_LOW, _SKIP, _ONCE = (o(f"53-create-{x}.out").split("\n")[0].split(": ")[1] for x in ("low", "skip", "once"))
BOTFAIL = next(l for l in raw("53-bot-chat.md").split("\n") if "failed: Script" in l)
API = o("53-api.out", 330)
_fu = o("53-full1.md").split("\n")
FULL1 = "\n".join(_fu[:9] + ["(เนื้อ skill stock-brief และคำแนะนำสำหรับงาน cron)", ""] + _fu[_fu.index("## Run Context"):])

JOBS = n("jobs", r"hermes-data\cron\jobs.json", "volume", "สมุดนัดหมาย: 1 แถวต่อ 1 งาน มีเวลานัดครั้งถัดไป")
EXE = n("exe", r"hermes-data\cron\executions.db", "volume", "สมุดลงเวลา: จดทุกรอบที่รันจริงและรอบที่พลาด")
OUTD = n("outd", r"hermes-data\cron\output\<job>\*.md", "volume", "แฟ้มผลงานของแต่ละรอบ")
TICK = n("tick", "cron ticker (thread ใน gateway)", "container", "นาฬิกาปลุก: ตื่นทุก 60 วินาที มาดูสมุดนัดหมาย")
RUNJ = n("runj", "run_job() (cron/scheduler.py)", "container")
SCR = n("scr", r"hermes-data\scripts\lab53_*.py", "volume")
STK = n("stk", r"hermes-data\lab53\stock.csv", "volume")
CRD = n("crd", r"hermes-data\cron", "volume")
OK_RM = "undo: `docker compose exec -T hermes hermes cron remove <ชื่องาน>` (ลบไฟล์ผลของงานนั้นด้วย)"
SWN = "`not running` = container หยุดอยู่ รัน `docker compose up -d`"


def set_id(title, var, f, job):
    """จำ id ของงานไว้ในตัวแปรของหน้าต่าง CMD: กล่องถัด ๆ ไปคัดลอกไปรันได้เลย"""
    jid = o(f).split("\n")[0].split(": ")[1]
    return K.box(title, "กล่องถัด ๆ ไปใช้ id นี้เปิดไฟล์ผลและค้นประวัติ จะได้ไม่ต้องพิมพ์ซ้ำ", f"set {var}=<id>", f"เก็บ id ของ {job} ไว้ในตัวแปรชื่อ {var} ของหน้าต่าง CMD นี้",
                 f"**แทน `<id>` ด้วยเลขหลัง `Created job:` ของคุณ** เช่น `set {var}={jid}` · **ห้ามเว้นวรรครอบ `=`** · ตัวแปรอยู่แค่ในหน้าต่างนี้ ปิดหน้าต่างแล้วต้องตั้งใหม่ (ดู id อีกครั้งได้จาก `docker compose exec -T hermes hermes cron list`) · เรียกใช้ด้วย `%{var}%` · เปลี่ยนอะไร: แค่หน้าต่างนี้",
                 f"ไม่มีข้อความ = สำเร็จ · ตรวจด้วย `echo %{var}%` ต้องขึ้น id ของคุณ · " + UNT, "(ไม่มีข้อความ)", ["`The syntax of the command is incorrect.` = ลืมแทน `<id>`", f"`echo` แล้วขึ้น `%{var}%` = ยังไม่ได้ตั้ง หรือเปิดหน้าต่างใหม่"],
                 [CMD, n("envv", f"ตัวแปร {var} (ในหน้าต่าง CMD)", "host")], [("cmd", "envv", "จำค่าไว้", "", "ตัวแปร", f"{var}={jid}")])


def last_box(title, purpose, var, lines, f, job, errors, look, read, gist, **kw):
    """เปิดท้ายไฟล์ผลล่าสุดของงานตรง ๆ (พิมพ์ชื่อไฟล์ให้เห็นที่มา)"""
    return K.short(title, purpose, f"ls -t /opt/data/cron/output/%{var}%/*.md | head -n 1 | xargs tail -v -n {lines}", f"แสดง {lines} บรรทัดท้ายของไฟล์ผลล่าสุดของ {job}",
                   f"`%{var}%` = id ที่ตั้งไว้ (CMD แทนค่าให้ก่อนส่ง) · `ls -t` = เรียงไฟล์จากใหม่ไปเก่า · `head -n 1` = เอาไฟล์แรก · `xargs tail` = ส่งชื่อไฟล์นั้นให้ `tail` · `-v` = พิมพ์ชื่อไฟล์ให้เห็น · `-n {lines}` = {lines} บรรทัดท้าย · " + NOCH,
                   o(f), [f"`No such file or directory` = ตัวแปร {var} ผิดหรือยังไม่ได้ตั้ง ลอง `echo %{var}%`"] + errors, OUTD, "อ่านท้ายไฟล์ .md ล่าสุด", "<code>save_job_output()</code> <code>cron/jobs.py:3321</code> เขียนไว้ทุกรอบ",
                   gist=gist, out_plain=["บรรทัด `==> ... <==` = ชื่อไฟล์จริง เปิดไฟล์เดียวกันได้ที่ `hermes-data\\cron\\output`"] + look, read=read, **kw)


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
    K.code("วางตารางสต๊อก stock.csv", K.dir + r"\stock.csv", CSV, "ข้อมูลร้านกาแฟสมมติที่ cron จะเฝ้า มีกับดัก 2 จุด", "เปิดไฟล์ใหม่ stock.csv เพื่อวางตารางสต๊อก",
           ["แถวแรกคือชื่อคอลัมน์ แถวถัดไปคือสินค้า 5 อย่าง คั่นด้วย `,`", "กับดักที่ 1: `นมข้นจืด` เหลือ 10 **เท่ากับ**ขั้นต่ำพอดี ยังไม่ต้องสั่ง", "กับดักที่ 2: `ไซรัปวานิลลา` เหลือ 0 แต่**เลิกขาย**แล้ว ห้ามสั่ง"], lang="csv"),
    K.code("วางสคริปต์ lab53_low.py (งานที่ไม่ใช้ Claude)", DD + r"\scripts\lab53_low.py", LOW_PY, "งานตามเวลาแบบแรก: โปรแกรมล้วน ไม่เสีย token", "เปิดไฟล์ใหม่ lab53_low.py เพื่อวางโปรแกรมเตือนของใกล้หมด",
           ["อ่าน stock.csv ทีละแถว", "เลือกเฉพาะที่ `ขายอยู่` และเหลือน้อยกว่าขั้นต่ำ", "มี = พิมพ์รายการ · ไม่มี = ไม่พิมพ์อะไร ซึ่งแปลว่า \"เงียบ\" สำหรับ cron"], lang="python",
           lines=[("5", "utf-8-sig", "อ่าน UTF-8 ได้ทั้งแบบมีและไม่มี BOM (รหัสหัวไฟล์ที่บางโปรแกรมใส่)", "กันพังเมื่อบันทึกจาก Excel"),
                  ("6", 'int(r["เหลือ"]) < int(r["ขั้นต่ำ"])', "น้อยกว่าเท่านั้น เท่ากันไม่นับ", "ตัวจับกับดักที่ 1"),
                  ("7", "if low:", "ไม่มีของขาดก็จบโดยไม่พิมพ์", "stdout ว่าง = silent run <code>cron/scheduler.py:1491</code>")]),
    K.hermes("ตั้งงานแรก: เตือนของใกล้หมด (ไม่ใช้ Claude)", "เห็นงานที่ cron รันเองโดยไม่เสีย token", "cron create \"every 1m\" --name lab53-low --script lab53_low.py --no-agent --deliver local", "ตั้งงานชื่อ lab53-low ให้รันโปรแกรมเตือนของทุก ๆ 1 นาที",
             "`\"every 1m\"` = ตาราง (มีช่องว่างจึงต้องมีคำพูด) แปลโดย `parse_schedule()` `cron/jobs.py:791` · `--name` = ชื่องาน · `--script` = ชื่อไฟล์ใน `hermes-data\\scripts` · `--no-agent` = ไม่เรียก Claude เอาข้อความที่โปรแกรมพิมพ์เป็นผลเลย · `--deliver local` = เก็บผลเป็นไฟล์ ไม่ส่งเข้าแชต · เปลี่ยนอะไร: เพิ่ม 1 งานใน `cron\\jobs.json`",
             o("53-create-low.out"), [r"`Script file not found` (ตอนตั้งงาน) หรือ `Script not found` (ตอนรัน) = ไฟล์ไม่อยู่ใน `hermes-data\scripts` หรือชื่อผิด", "รันซ้ำแล้วมีงานชื่อซ้ำ = ลบตัวเก่าด้วย id: `cron remove <id>`", "undo: `docker compose exec -T hermes hermes cron remove lab53-low` (ลบไฟล์ผลของงานนี้ด้วย)"],
             JOBS, "เพิ่มงานลงสมุดนัด", "<code>create_job()</code> <code>cron/jobs.py:1775</code>",
             gist="ได้เลขงาน และนัดครั้งแรกอีก 1 นาที", out_plain=["`Created job` = เลขประจำงาน (id) ใช้เป็นชื่อโฟลเดอร์ผลด้วย", "`Next run` = เวลานัด มีเขตเวลา `+07:00` (เวลาไทย)"],
             read=[("Created job:", "id ของงาน", "ของคุณเป็นเลขอื่น", "diff"), ("Mode: no-agent", "ไม่มี Claude เกี่ยวข้อง", "มาจาก `--no-agent`", "same"), ("Next run:", "นัดครั้งแรก", "ตอนนี้ + 1 นาที", "diff")]),
    set_id("จำ id ของ lab53-low ไว้ในตัวแปร LOW", "LOW", "53-create-low.out", "lab53-low"),
    K.hermes("รอ 3-4 นาที แล้วดูว่า cron รันเอง", "ยืนยันว่างานรันโดยไม่มีใครสั่ง", "cron runs %LOW% --limit 3", "แสดงรอบล่าสุดของ lab53-low ใหม่สุดอยู่บน", "`cron runs <id>` = อ่านสมุดลงเวลา `executions.db` (`cron_runs()` `hermes_cli/cron.py:345`) · `--limit 3` = ไม่เกิน 3 แถว · " + NOCH,
             o("53-runs-low.out"), ["`No cron execution attempts recorded.` = ยังไม่ถึงรอบแรก รอแล้วรันซ้ำ หรือตัวแปร LOW ผิด"], EXE, "อ่านแถวของงานนี้", "<code>create_execution()</code> <code>cron/executions.py:255</code> จดไว้",
             note="ของคุณอาจมี 1-3 แถว", gist="นาฬิกาสั่งรันเองแล้ว และจบปกติ", out_plain=["1 แถว = 1 รอบ: เลขรอบ, สถานะ, งานไหน, ใครสั่ง, เวลา (ไทย)"],
             read=[("completed", "รันจบ", "", "same"), ("source=builtin", "นาฬิกาใน gateway เป็นคนสั่ง", "`InProcessCronScheduler` `cron/scheduler_provider.py:480` · ถ้าคุณสั่งเองจะเป็น `direct`", "same")]),
    K.win("เปิดสมุดนัด jobs.json ตัวจริง", "เห็นว่านัดครั้งถัดไปเก็บอยู่ที่ไหน", rf'findstr "name next_run_at last_run_at last_status" {DD}\cron\jobs.json', "แสดงเฉพาะ 4 ช่องที่ต้องดูจากไฟล์ jobs.json", "`findstr` กับหลายคำที่เว้นวรรค = เอาบรรทัดที่มีคำใดคำหนึ่ง · อยากเห็นทั้งไฟล์: `code " + DD + "\\cron\\jobs.json` (**ดูอย่างเดียว อย่าแก้** ให้แก้ผ่าน `cron edit`) · " + NOCH, o("53-jobs-json.out"),
          ["`Cannot open` = path ผิด หรือยังไม่เคยตั้งงาน"], JOBS, "อ่าน jobs.json", "<code>create_job()</code> <code>cron/jobs.py:1775</code> เขียนไว้", note="ถ้ามีงานเก่าจะมีชุดของงานนั้นด้วย", clip=True, gist="นัดถัดไป = รอบล่าสุด + 1 นาที",
          out_plain=["`next_run_at` คือช่องที่นาฬิกาใช้ตัดสินว่าถึงเวลาหรือยัง", "`cron list` ก็อ่านช่องพวกนี้มาจัดหน้า"], read=[('"next_run_at"', "นัดครั้งถัดไป", "นับจากตอนที่รอบก่อน**จบ** แล้วต้องรอนาฬิกาตื่นอีก จึงห่างกันจริงราว 2 นาที", "diff"), ('"last_status": "ok"', "รอบล่าสุดไม่พัง", "", "same")]),
    K.win("เปิดไฟล์ผลของ lab53-low", "เห็นว่ารอบที่เงียบก็มีไฟล์ผล", rf"type {DD}\cron\output\%LOW%\*.md", "แสดงไฟล์ผลทุกไฟล์ของ lab53-low", "1 งาน = 1 โฟลเดอร์ชื่อเดียวกับ id · 1 รอบ = 1 ไฟล์ `.md` ชื่อเป็นวันเวลา · `type` กับ `*.md` = พิมพ์ทุกไฟล์พร้อมชื่อ · " + NOCH, o("53-type-low.out").strip(),
          ["`The system cannot find the file specified.` = ยังไม่มีรอบแรก หรือตัวแปร LOW ผิด"], OUTD, "อ่านไฟล์ .md", "<code>save_job_output()</code> <code>cron/jobs.py:3321</code>", note="ของคุณอาจมีหลายไฟล์หน้าตาเหมือนกัน", clip=True, gist="เงียบ เพราะยังไม่มีของต่ำกว่าขั้นต่ำ",
          out_plain=["บรรทัดแรกคือชื่อไฟล์ ที่เหลือคือเนื้อไฟล์ทั้งหมด", "กับดักที่ 1 (เหลือ 10 เท่าขั้นต่ำ) ไม่ทำให้เตือนผิด"], read=[("**Mode:** no_agent (script)", "ไม่ใช้ Claude", "", "same"), ("silent (empty output)", "โปรแกรมไม่พิมพ์อะไร", "`cron/scheduler.py:1491`", "same")]),
    K.hermes("ลองใส่ชื่องานแทน id", "รู้ว่าคำสั่งไหนรับชื่อ คำสั่งไหนรับแค่ id", "cron runs lab53-low", "ถามประวัติด้วยชื่องาน", "`cron run`, `cron edit`, `cron remove` แปลงชื่อเป็น id ให้ (`resolve_job_ref()` `cron/jobs.py:1936`) แต่ `cron runs` เอาคำที่ใส่ไปเทียบกับ id ตรง ๆ · " + NOCH, o("53-runs-name.out"), ["ไม่ใช่ error ให้เทียบกับกล่องที่ใช้ `%LOW%`"], EXE, "หา job_id = lab53-low", "<code>hermes_cli/cron.py:345</code>",
             gist="ไม่พบประวัติ ทั้งที่งานรันไปแล้ว", out_plain=["ข้อความนี้ชวนให้เข้าใจผิดว่างานไม่เคยรัน"], read=[("No cron execution attempts recorded.", "ไม่มีงานที่ id เป็นคำนี้", "ใช้ id หรือไม่ใส่อะไรเลยแล้วจำกัดด้วย `--limit`", "same")],
             variant=dict(of="รอ 3-4 นาที แล้วดูว่า cron รันเอง", ask="ถ้าใส่ชื่องานแทน id จะได้ประวัติเหมือนกันไหม", vs=[("คำที่ใส่", "id (`%LOW%`)", "ชื่อ (`lab53-low`)"), ("ผล", "เห็นรอบที่รัน", "ไม่พบประวัติ")], take="เห็นว่า \"ไม่พบ\" ให้เช็กก่อนว่าใส่ id แล้ว")),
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
    set_id("จำ id ของ lab53-brief ไว้ในตัวแปร BRIEF", "BRIEF", "53-create-brief.out", "lab53-brief"),
    run_box(_R1, "ให้ Claude ดูสต๊อกครั้งแรก (ค่าตั้งต้น)", "53-run1.out", "กาแฟคั่วกลาง 250g | เหลือ 24 | ...\nนมข้นจืด | เหลือ 10 | ...", ([CLAUDE, OUTD], _ask), ex=" · **เรียก Claude ครั้งที่ 1** · เปลี่ยนอะไร: มีไฟล์ผล 1 ไฟล์และห้องใหม่ 1 ห้อง",
            gist="รันสำเร็จ แต่บนจอไม่มีคำตอบ เพราะ deliver เป็น local", out_plain=["`Triggered job` = สั่งแล้ว", "`Ran now: succeeded.` = จบโดยไม่มี error ส่วนคำตอบอยู่ในไฟล์"],
            read=[("Next run:", "นัดเดิมไม่ขยับ", "สั่งรันเองไม่กระทบตาราง", "diff"), ("Ran now: succeeded.", "รันจบ", "`_action_run()` `tools/cronjob_tools.py:796`", "same")]),
    last_box("เปิดไฟล์ผลของรอบที่ 1", "เห็นว่า Claude ไม่หลงกับดัก", "BRIEF", 5, "53-last1.out", "lab53-brief", [], ["ใต้ `## Response` คือคำตอบของ Claude"], [("## Response", "คำตอบเต็ม", "`save_job_output()` `cron/jobs.py:3321`", "same"), ("ไม่มีรายการที่ต้องสั่งซื้อ", "ใจความต้องเหมือนกัน (ถ้อยคำเป็นของ mock)", "นมข้นจืดเท่าขั้นต่ำ ไซรัปเลิกขาย", "near")], "ไม่มีของต้องสั่ง ถูกทั้งสองกับดัก"),
    K.box("เปิดโฟลเดอร์ผลใน VS Code", "เห็น prompt เต็มที่ Hermes ส่งให้ Claude", rf"code {DD}\cron\output\%BRIEF%", "เปิดโฟลเดอร์ผลของ lab53-brief ใน VS Code", "คลิกไฟล์ `.md` แล้วอ่านจากบนลงล่าง: เวลาและตาราง → `## Prompt` (เนื้อ skill + คำแนะนำสำหรับงาน cron) → `## Run Context` (ผลของตัวเฝ้า) → `## Response` · **ดูอย่างเดียว** · " + NOCH,
          "โครงของไฟล์รอบที่ 1 (ตัดเนื้อยาวออก) · " + UNT, FULL1, ["VS Code เปิดโฟลเดอร์ว่าง = ตัวแปร BRIEF ผิด"], [CMD, CODE, OUTD], [("cmd", "code", "เปิดโฟลเดอร์", "", "คำสั่ง", r"code ...\cron\output\%BRIEF%"), ("code", "outd", "อ่านไฟล์ที่ Hermes เขียน", "", "ไฟล์", "2026-12-22_15-06-13.md\nmonitor_last_output.txt")]),
    run_box(_R2, "วัดว่าตัวเฝ้าประหยัด token ได้จริง", "53-run2.out", "(เหมือนรอบก่อนทุกตัวอักษร)", ([OUTD], [("runj", "outd", "hash ตรงกัน จึงจบโดยไม่เรียก Claude", "<code>cron/scheduler.py:1526</code>", "ไฟล์ผล", "**Status:** no_change (agent run suppressed)")]),
            ex=" · รอบนี้**ไม่เรียก Claude** · เปลี่ยนอะไร: มีไฟล์ผลเพิ่ม 1 ไฟล์",
            gist="หน้าจอเหมือนรอบที่ 1 ทุกบรรทัด ต้องเปิดไฟล์ผลจึงรู้ว่า Claude ไม่ได้ทำงาน", out_plain=["`succeeded` แปลว่ารันจบ ไม่ได้แปลว่า Claude ทำงาน"], read=[("Ran now: succeeded.", "จบแบบไม่มี error", "รอบเงียบก็นับว่าสำเร็จ", "same")],
            variant=dict(of=_R1, ask="ถ้าสต๊อกเหมือนเดิม cron ยังเสีย token ไหม", vs=[("ข้อมูลจากตัวเฝ้า", "ครั้งแรก (ยังไม่มีของเทียบ)", "เหมือนครั้งก่อน"), ("เรียก Claude", "1 รอบ", "0 รอบ"), ("ไฟล์ผล", "มีคำตอบ", "`no_change (agent run suppressed)`")],
                         take="ตัวเฝ้าทำให้ตั้งงานถี่ได้โดยไม่เสีย token ตอนที่ไม่มีอะไรเปลี่ยน")),
    last_box("ยืนยันว่ารอบที่ 2 ไม่ได้ปลุก Claude", "แยก \"รันสำเร็จ\" กับ \"Claude ทำงาน\" ให้ออก", "BRIEF", 5, "53-last2.out", "lab53-brief", ["ถ้าขึ้นคำตอบของ Claude = คุณแก้ stock.csv ไประหว่างสองรอบ รันรอบที่ 2 ซ้ำ"], ["`Status` บอกเหตุผลที่ไม่มีคำตอบ"], [("no_change (agent run suppressed)", "ข้อมูลเหมือนเดิม จึงงดเรียก Claude", "`_apply_monitor_gate()` `cron/scheduler.py:1497`", "same")], "ไม่มีการเปลี่ยนแปลง จึงไม่ปลุก Claude"),
    K.code("แก้สต๊อก: นมข้นจืดเหลือ 3", K.dir + r"\stock.csv", CSV2, "สร้างเหตุการณ์จริงให้ทั้งสองงานเห็น", "เปิด stock.csv เดิมเพื่อแก้ตัวเลขนมข้นจืดจาก 10 เป็น 3", ["มีแค่บรรทัดนมข้นจืดที่เปลี่ยน", "3 ต่ำกว่าขั้นต่ำ 10 จึงต้องสั่ง (10 x 2) - 3 = 17"], lang="csv", ver="v2",
           diff=[("same", "กาแฟคั่วกลาง 250g,24,10,ขายอยู่"), ("del", "นมข้นจืด,10,10,ขายอยู่"), ("add", "นมข้นจืด,3,10,ขายอยู่"), ("same", "แก้วกระดาษ 12oz,180,100,ขายอยู่")],
           diffnote="เปลี่ยนตัวเลขเดียว: เหลือ 10 → 3 · ผลคือ lab53-low จะเริ่มเตือน และตัวเฝ้าจะเห็นว่าข้อมูลเปลี่ยน"),
    run_box(_R3, "ให้ตัวเฝ้าเห็นการเปลี่ยนแปลงและปลุก Claude", "53-run3.out", "นมข้นจืด | เหลือ 3 | ขั้นต่ำ 10 | ขายอยู่", ([CLAUDE, OUTD], _ask), ex=" · **เรียก Claude ครั้งที่ 2** · เปลี่ยนอะไร: มีไฟล์ผลและห้องเพิ่มอย่างละ 1",
            gist="หน้าจอเหมือนเดิมอีกครั้ง แต่รอบนี้ Claude ทำงานจริง", out_plain=["ดูผลในกล่องถัดไป"], read=[("Ran now: succeeded.", "รันจบ", "ดูไฟล์ผลเพื่อรู้ว่าเกิดอะไร", "same")]),
    last_box("อ่าน diff และรายการที่ต้องสั่ง", "เห็นว่า Hermes บอก Claude ว่าอะไรเปลี่ยน", "BRIEF", 28, "53-last3.out", "lab53-brief", ["ยังเป็น `no_change` = ยังไม่ได้กด Ctrl+S ที่ stock.csv แก้แล้วรันรอบที่ 3 ซ้ำ"], ["บรรทัด `-` คือของเก่า `+` คือของใหม่ เหมือน git diff", "ดูแค่ 2 จุด: ก้อน diff ด้านบน และใต้ `## Response`"],
             [("+นมข้นจืด", "บรรทัดที่เปลี่ยน", "`check_monitor()` `cron/monitor.py:155` เทียบกับ `monitor_last_output.txt`", "same"), ("สั่ง 17", "คำตอบที่ถูก (ถ้อยคำเป็นของ mock แต่ตัวเลขต้องตรง)", "(10 x 2) - 3 ตาม skill", "same")], "Hermes แนบ diff ให้ Claude แล้ว Claude สั่งนมข้นจืด 17"),
    last_box("รอ 2-3 นาที แล้วอ่านคำเตือนของ lab53-low", "เห็นว่างานที่ไม่ใช้ Claude เตือนได้เอง", "LOW", 5, "53-last-low.out", "lab53-low", ["ยัง `silent` = รอบใหม่ยังไม่มา งานนี้ห่างกันราว 2 นาที รอแล้วรันซ้ำ"], ["ข้อความนี้คือสิ่งที่ lab53_low.py พิมพ์ออกมาตรง ๆ", "ไม่มีไซรัปวานิลลา เพราะเลิกขายแล้ว (กับดักที่ 2)"],
             [("- นมข้นจืด: เหลือ 3 (ขั้นต่ำ 10)", "ของที่ต้องเตือน", "`_run_no_agent_job()` `cron/scheduler.py:1450`", "same")], "โปรแกรมล้วนเตือนของขาดได้ โดยไม่มี token"),
    K.code("วางคำสั่งภาษาคน p1-friday.txt", K.dir + r"\p1-friday.txt", P1, "ลองให้ Hermes ตั้งงานจากประโยคธรรมดา", "เปิดไฟล์ใหม่ p1-friday.txt เพื่อวางคำสั่ง", ["บอกวันเวลา ข้อความ ชื่องาน และที่เก็บผล", "สั่งชัดว่ายังไม่ต้องรัน และให้ตอบวันที่ครั้งถัดไป เพื่อตรวจได้"], lang="text"),
    K.chat("สั่งในแชตให้ Hermes ตั้งงานเอง", "เห็นว่า Claude แปลภาษาคนเป็นงาน cron ผ่าน tool", "p1-friday.txt", P1, "c1-friday.jsonl", "ส่งคำสั่งในไฟล์ให้ Claude แล้วเก็บบันทึกลง c1-friday.jsonl",
           "`chat --query-file` = คุยแบบถามครั้งเดียว (บท 49) · `--format stream-json` = 1 เหตุการณ์ต่อบรรทัด · **เรียก Claude ครั้งที่ 3** · เปลี่ยนอะไร: เพิ่มงาน lab53-friday และไฟล์ผล 1 ไฟล์",
           C1, ["ไฟล์ว่าง = ดูข้อความบนจอ มักเป็น API key (บท 21)", "Claude ถามกลับแทนที่จะตั้งงาน = จดลง diff.md แล้วสั่งซ้ำ", "undo: `docker compose exec -T hermes hermes cron remove lab53-friday`"],
           [(None, "claude", "gw", "เรียก tool_search หา tool ตั้งเวลา", "tool นี้ไม่ได้อยู่ในรายการแรก ต้องค้นก่อน (บท 41)", "tool call", 'tool_search {"queries": ["schedule cron job"]}'),
            (JOBS, "gw", "jobs", "cronjob_manage สร้างงาน", "schema: <code>tools/cronjob_tools.py:1145</code>", "tool call", '{"action": "create", "name": "lab53-friday", "schedule": "0 17 * * 5", "deliver": "local"}')],
           gist="Claude แปล \"ทุกวันศุกร์ 17:00\" เป็น `0 17 * * 5` แล้วตั้งงานเอง",
           out_plain=["`tool_search` = ค้นหา tool ที่ถูกซ่อนไว้ก่อน", "`cronjob_manage` = tool ตั้งเวลา `input` คือสิ่งที่ Claude กรอก", "บรรทัด `result` มีคำตอบและยอด token (mock)"],
           read=[('"name": "cronjob_manage"', "tool ที่สร้างงาน", "`CRONJOB_SCHEMA` `tools/cronjob_tools.py:1145`", "same"), ('"schedule": "0 17 * * 5"', "ศุกร์ 17:00", "ช่องสุดท้าย 5 = วันศุกร์", "same"), ('"type": "result"', "คำตอบและยอด token", "ตัวเลขเป็นของ mock", "diff")]),
    K.win("อ่านคำตอบจากไฟล์ .jsonl ตรง ๆ", "รู้ว่าคำตอบเต็มอยู่บรรทัดไหน ช่องไหน", rf"findstr exit_code {K.res}\c1-friday.jsonl", "แสดงบรรทัดที่มีคำว่า exit_code ในใบบันทึก", "มีแค่บรรทัดสุดท้าย (`\"type\": \"result\"`) ที่มีช่อง `exit_code` · ช่อง `text` = คำตอบเต็ม · ช่อง `tokens` = ยอดของ turn · " + NOCH, C1.split("\n")[-1],
          ["ไม่มีบรรทัด = แชตหยุดกลางทาง ให้รันกล่องแชตใหม่"], n("jl", r"hermes-data\lab53\results\c1-friday.jsonl", "volume"), "อ่านบรรทัด result", "<code>emit_result()</code> <code>hermes_cli/stream_json.py:87</code> เขียนไว้", note="คำตอบและ token เป็นของ mock", clip=True, gist="คำตอบเต็มอยู่ในช่อง text ของบรรทัด result",
          out_plain=["ตรวจ 2 อย่างในช่อง `text`: ชื่องาน `lab53-friday` และวันที่เป็นวันศุกร์ 17:00"], read=[('"text"', "คำตอบเต็ม", "", "near"), ('"tokens"', "ยอดของ turn", "`cache_read` = ส่วนที่ใช้ซ้ำ ราคาถูกกว่า", "diff")]),
    K.answers("ทางลัด: อ่านคำตอบแบบอ่านง่าย (ข้ามได้)", "ข้อความเดียวกับช่อง text ในกล่องก่อนหน้า แค่จัดบรรทัดให้", "", "c1-friday.jsonl", o("53-answers.out"),
              ["ตรวจ 2 อย่าง: ชื่องานเป็น `lab53-friday` และวันที่ในคำตอบเป็นวันศุกร์ เวลา 17:00", "คำตอบเป็นแค่คำพูดของ Claude หลักฐานว่าตั้งงานจริงคือกล่องถัดไป"],
              [("tool ที่ใช้: tool_search, cronjob_manage", "ใช้ tool ตั้งเวลาจริง", "ไม่มี `cronjob_manage` = Claude แค่พูดว่าตั้งแล้ว", "near"), ("lab53-friday", "ชื่องานที่สั่ง", "มาจาก p1-friday.txt", "near"), ("17:00", "เวลาที่ Claude บอก", "เทียบกับ Next run ในกล่องถัดไป", "near")],
              "Claude บอกว่าตั้งงานแล้ว พร้อมวันเวลาของรอบแรก"),
    K.short("ดูงานทั้งหมดที่ตั้งไว้", "เทียบ 3 งานในหน้าเดียว และจับผิดวันที่", "hermes cron list | grep -F -e 'Name:' -e 'Schedule:' -e 'Mode:' -e 'Changed:' -e 'Next run:'", "แสดงงานตามเวลาทุกงาน เฉพาะช่องที่ต้องตรวจ",
            "`hermes cron list` = อ่าน jobs.json มาจัดหน้า (ของเต็มมีงานละ 8-11 บรรทัด) · `grep -F -e '...'` = เก็บเฉพาะบรรทัดที่มีคำนั้น ใส่ได้หลายคำ · อยากดูครบทุกช่องให้รัน `docker compose exec -T hermes hermes cron list` · " + NOCH, o("53-list-short.out"),
            [SWN, "ไม่มี lab53-friday = Claude ยังไม่ได้ตั้ง เปิด `results\\c1-friday.jsonl` ดูว่ามีบรรทัด `cronjob_manage` ไหม"], JOBS, "อ่านสมุดนัด", "",
            gist="มี 3 งาน: ไม่ใช้ Claude, ใช้ Claude แบบมีตัวเฝ้า และงานที่ Claude ตั้งให้",
            out_plain=["`Name` ขึ้นงานใหม่ 1 งาน", "งานแรก `Mode: no-agent` = ไม่เสีย token", "งานที่สอง `Changed` = ครั้งล่าสุดที่ข้อมูลเปลี่ยน", "`⚠ install out of sync` อาจขึ้นมาด้วย ข้ามได้ (บท 18)"],
            read=[("Mode:      no-agent", "ไม่ปลุก Claude", "", "same"), ("Changed:", "ตัวเฝ้าเห็นการเปลี่ยนครั้งล่าสุด", "ตรงกับรอบที่ 3", "diff"), ("Schedule:  0 17 * * 5", "งานจากแชต", "ตรวจว่า Next run เป็นวันศุกร์จริง", "same")]),
    # ---------- ปลายทางของผลและของข้อความแจ้งงานพัง
    K.code("วางสคริปต์ที่ตั้งใจให้พัง lab53_broken.py", DD + r"\scripts\lab53_broken.py", BROKEN_PY, "ใช้ดูว่าข้อความแจ้งงานพังไปที่ไหน", "เปิดไฟล์ใหม่ lab53_broken.py เพื่อวางโปรแกรมที่พังทุกครั้ง", ["พิมพ์ 1 บรรทัด แล้วจบด้วยรหัส 1 (รหัสที่ไม่ใช่ 0 = พัง)"], lang="python"),
    K.hermes("ตั้งงานที่พัง โดยแยกปลายทางตอนพัง", "ลอง --deliver คู่กับ --failure-deliver", 'cron create "0 8 * * *" --name lab53-broken --script lab53_broken.py --no-agent --deliver bot-chat --failure-deliver local', "ตั้งงานที่ผลปกติส่งเข้า Bot Chat แต่ตอนพังเก็บเป็นไฟล์อย่างเดียว",
             "`--deliver bot-chat` = ส่งผลเข้าห้องแชตประจำของ Hermes (Bot Chat) เหมือนมีคนพิมพ์ จึง**ปลุก Claude 1 รอบทุกครั้งที่ส่ง** · `--failure-deliver local` = ถ้างานพังไม่ส่งไปไหน · ไม่ใส่ = ใช้ปลายทางเดียวกับ `--deliver` · ไม่เรียก Claude · เปลี่ยนอะไร: เพิ่ม 1 งาน",
             o("53-create-broken.out"), ["`Script file not found` = ไฟล์ไม่อยู่ใน `hermes-data\\scripts`", "undo: `docker compose exec -T hermes hermes cron remove lab53-broken`"], JOBS, "เพิ่มงานลงสมุดนัด", "<code>_delivery_lane_value()</code> <code>cron/scheduler_delivery.py:942</code> เลือกปลายทางตอนส่ง", clip=False),
    K.hermes("สั่งรันงานที่พัง", "ให้เกิดการพังจริง 1 ครั้ง", "cron run lab53-broken", "รันงานที่พังเดี๋ยวนี้", "ไม่เรียก Claude เพราะตอนพังตั้งปลายทางเป็น local · เปลี่ยนอะไร: มีไฟล์ผลและแถวใน executions.db อย่างละ 1", o("53-broken1.out"), ["`succeeded` = วางสคริปต์ไม่ครบ ขาดบรรทัด `sys.exit(1)`"], RUNJ, "รันสคริปต์แล้วได้รหัส 1", "<code>_run_no_agent_job()</code> <code>cron/scheduler.py:1450</code>",
             gist="งานพังตามที่ตั้งใจ", out_plain=["`Ran now: failed.` = พัง ส่วนสาเหตุดูในกล่องถัดไป"], read=[("Ran now: failed.", "รอบนี้พัง", "", "same")]),
    K.hermes("ดูรายการงานที่พัง (incidents)", "หาสาเหตุได้แม้ไม่มีข้อความแจ้ง", "cron incidents", "แสดงรายการงานที่พัง", "**incident** (เหตุขัดข้อง) = 1 สาเหตุต่อ 1 รายการ พังซ้ำด้วยสาเหตุเดิมจะไม่เพิ่มแถว · " + NOCH, o("53-incidents.out"), ["ไม่มีรายการ = งานยังไม่เคยพัง"], EXE, "อ่านเหตุขัดข้อง", "<code>cron_incidents()</code> <code>hermes_cli/cron.py:364</code>",
             gist="ไม่มีข้อความแจ้งในแชต แต่หลักฐานอยู่ครบ", out_plain=["`Error` = สาเหตุ พร้อมข้อความที่สคริปต์พิมพ์", "`Output` = path ของไฟล์ผลใน container (บน D: เริ่มที่ `hermes-data\\cron\\output`)"], read=[("Script exited with code 1", "สาเหตุ", "จาก `sys.exit(1)`", "same"), ("detected", "ยังไม่มีคนรับทราบ", "ปิดรายการด้วย `cron incidents ack <id>`", "same")]),
    K.hermes("เปลี่ยนให้แจ้งเข้า Bot Chat ตอนพัง", "เทียบกับแบบเงียบ", "cron edit lab53-broken --failure-deliver bot-chat", "แก้ปลายทางตอนพังของงานเดิม", "`cron edit` = แก้เฉพาะช่องที่ใส่ · ไม่เรียก Claude · เปลี่ยนอะไร: ช่อง `failure_deliver` ใน jobs.json", o("53-edit-broken.out"), ["`not found` = ชื่องานผิด"], JOBS, "แก้ 1 ช่อง", "<code>cron_edit()</code> <code>hermes_cli/cron.py:839</code>", clip=False),
    K.hermes("สั่งรันงานที่พังอีกครั้ง (แจ้งเข้าแชต)", "ดูว่าการแจ้งมีราคา", "cron run lab53-broken", "รันงานเดิมหลังเปลี่ยนปลายทาง", "**เรียก Claude ครั้งที่ 4** เพราะ Bot Chat ตอบข้อความที่ได้รับ · เปลี่ยนอะไร: มีข้อความใหม่ใน Bot Chat", o("53-broken2.out"), ["ค้างนาน = รอ Claude ตอบ"], RUNJ, "รันแล้วพัง", "",
             extra=dict(nodes=[CLAUDE], steps=[("runj", "claude", "ส่งข้อความแจ้งเข้า Bot Chat แล้วบอทตอบ", "<code>_deliver_to_bot_chat()</code> <code>cron/scheduler_delivery.py:793</code>", "ข้อความ (ย่อ)", "lab53-broken: Script exited with code 1")]),
             gist="หน้าจอเหมือนเดิม ต่างกันที่มีห้อง Bot Chat ขยับ", out_plain=["ดูผลในกล่องถัดไป"], read=[("Ran now: failed.", "พังเหมือนเดิม", "", "same")],
             variant=dict(of="สั่งรันงานที่พัง", ask="ถ้าให้แจ้งเข้าแชตตอนพัง จะเสีย token ไหม", vs=[("--failure-deliver", "local", "bot-chat"), ("ข้อความแจ้ง", "ไม่มี", "เข้า Bot Chat"), ("เรียก Claude", "0 รอบ", "1 รอบ")], take="งานที่พังบ่อยและแจ้งเข้า bot-chat ทำให้เสีย token ทุกครั้งที่พัง")),
    K.hermes("ดูว่า Bot Chat ได้ข้อความ", "ยืนยันว่ามีการแจ้งจริง", "sessions list --limit 3", "แสดงห้องล่าสุด 3 ห้อง", "`sessions list` ซ่อนห้องของ cron และของคำสั่งครั้งเดียวไว้ (บท 50) · " + NOCH, o("53-sess-after.out"), ["`Last Active` ของ Bot Chat ไม่ใช่เมื่อกี้ = ข้อความยังรอคิว รอ 1 นาทีแล้วรันซ้ำ"], DB, "อ่านตาราง sessions", "",
             note="ของคุณมีห้องอื่นด้วย", gist="Bot Chat เพิ่งมีความเคลื่อนไหว", out_plain=["ก่อนหน้านี้ใน cloud คำสั่งเดียวกันได้ `No sessions found.`"], read=[("Bot Chat", "ห้องประจำของ Hermes", "ถ้ายังไม่มี Hermes สร้างให้", "same"), ("just now", "เพิ่งได้รับข้อความ", "", "near")]),
    K.hermes("ดึงข้อความใน Bot Chat ออกมาเป็นไฟล์", "อ่านข้อความแจ้งตัวจริง ไม่ใช่แค่รู้ว่ามีห้อง", "sessions export --session-id <id> --format md /opt/data/lab53/results/bot-chat", "ส่งออกห้อง Bot Chat เป็นไฟล์ .md", "**แทน `<id>` ด้วย id ของ Bot Chat** จากกล่องก่อนหน้า ใส่แค่ช่วงต้นก็พอ เช่น `local-12151cc8` · ข้อมูลห้องอยู่ใน `state.db` (ตาราง messages) ซึ่งเปิดด้วย `type` ไม่ได้ คำสั่งนี้อ่านออกมาให้ · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใหม่ใน `results\\bot-chat`", o("53-export-bot.out"),
             ["`No session '...'` = id ผิด คัดลอกใหม่จากกล่องก่อนหน้า", "`Export already exists` = เคยส่งออกแล้ว ใส่ `--force` ต่อท้ายเพื่อเขียนทับ", "`The syntax of the command is incorrect.` = ลืมแทน `<id>`"], DB, "อ่านข้อความของห้อง", "", clip=False),
    K.win("อ่านข้อความแจ้งงานพัง", "เห็นว่า Hermes บอกอะไรตอนงานพัง", rf"findstr failed {K.res}\bot-chat\*.md", "แสดงบรรทัดที่มีคำว่า failed ในไฟล์ที่ส่งออก", "ใช้ `*` จึงอาจเห็นชื่อไฟล์นำหน้าบรรทัด · อยากอ่านทั้งบทสนทนา: `code " + K.res + "\\bot-chat` · " + NOCH, BOTFAIL, ["ไม่มีบรรทัด = ส่งออกก่อนข้อความมาถึง ทำกล่องก่อนหน้าใหม่โดยใส่ `--force` ต่อท้าย"], n("bc", r"hermes-data\lab53\results\bot-chat\*.md", "volume"), "อ่านไฟล์", "", clip=True, gist="ข้อความแจ้งบอกสาเหตุ และคำสั่งที่ใช้ตามต่อ",
          out_plain=["ก่อนหน้าบรรทัดนี้ในไฟล์มีหมายเหตุว่า \"ไม่ใช่ข้อความจากผู้ใช้\" เพื่อไม่ให้บอทเข้าใจผิด", "บรรทัดถัดไปในไฟล์คือคำตอบของบอท ซึ่งเป็นรอบที่เสีย token"], read=[("Script exited with code 1", "สาเหตุเดียวกับใน cron incidents", "", "same"), ("hermes cron runs", "คำสั่งตามต่อ", "ใช้ id ไม่ใช่ชื่อ", "same")]),
    K.hermes("ส่งผลไปทุกช่องทาง (all) ทั้งที่ยังไม่มีช่องทาง", "เห็นความต่างของงานพังกับส่งไม่ถึง", "cron edit lab53-low --deliver all", "แก้ปลายทางของ lab53-low เป็นทุกช่องทาง", "`all` = ทุกแพลตฟอร์มที่ต่อไว้และตั้งห้องหลัก (home channel) แล้ว เช่น Telegram · **ไม่รวม bot-chat** (`cron/scheduler_delivery.py:887`) · ไม่เรียก Claude · เปลี่ยนอะไร: ช่อง `deliver` ใน jobs.json", o("53-edit-all.out"), ["`not found` = ชื่องานผิด"], JOBS, "แก้ 1 ช่อง", "", clip=False),
    K.hermes("รัน lab53-low ที่ตั้งปลายทางเป็น all", "ทำให้เกิดการส่งไม่ถึง", "cron run lab53-low", "รันงานเตือนของใกล้หมดเดี๋ยวนี้", "ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ผลเพิ่ม 1 ไฟล์", o("53-run-all.out"), ["`succeeded` = คุณต่อแพลตฟอร์มไว้แล้ว (บท 61) ข้อความถูกส่งไปที่นั่น"], RUNJ, "รันสำเร็จ แต่หาปลายทางไม่ได้", "", gist="ขึ้น failed ทั้งที่สคริปต์ไม่พัง", out_plain=["ดูสาเหตุในกล่องถัดไป"], read=[("Ran now: failed.", "ส่งผลไม่ถึง", "ไม่ใช่งานพัง", "near")]),
    K.short("ดูว่าพังที่งานหรือพังที่การส่ง", "อ่านสถานะ 2 ชั้นให้ออก", "hermes cron list | grep -A 12 lab53-low | grep -F -e Name: -e Deliver: -e Execution: -e delivered:", "แสดงสถานะของ lab53-low เฉพาะช่องที่เกี่ยว", "`grep -A 12` = เอา 12 บรรทัดหลังชื่องาน · `-e` = คำที่ต้องการ · " + NOCH, o("53-list-all.out"), ["ไม่มีบรรทัด `⚠` = คุณมีช่องทางที่ส่งได้จริง"], JOBS, "อ่าน last_delivery_error", "",
            gist="งานเสร็จ (completed) แต่ส่งไม่ถึง", out_plain=["`Execution: completed` = สคริปต์จบปกติ", "`⚠ ... not delivered` = ไม่มีปลายทาง ไฟล์ผลยังอยู่ครบ"], read=[("Execution: completed", "ชั้นที่ 1: ตัวงาน", "`executions.db`", "same"), ("no delivery target resolved", "ชั้นที่ 2: การส่ง", "ช่อง `last_delivery_error` ใน `jobs.json`", "near")]),
    K.hermes("ลองปลายทาง inbox กับงานที่ไม่ใช้ Claude", "รู้ข้อจำกัดของ inbox", "cron edit lab53-low --deliver inbox", "ลองแก้ปลายทางเป็น inbox", "`inbox` = กล่องจดหมายในแอป Desktop/Web เก็บ**ห้อง**ของรอบที่ Claude ทำ · งาน no-agent ไม่มีห้อง จึงใช้ไม่ได้ · " + NOCH, o("53-edit-inbox.out"), ["ข้อความนี้ถูกต้องแล้ว ไม่ต้องแก้"], JOBS, "ถูกปฏิเสธก่อนเขียน", "<code>script_job_error()</code> <code>cron/inbox.py:37</code>",
             gist="Hermes ไม่ยอมให้ตั้ง และบอกเหตุผล", out_plain=["งานเดิมไม่ถูกแก้"], read=[("needs an agent run", "ต้องเป็นงานที่ใช้ Claude", "", "same")]),
    K.hermes("คืนปลายทางของ lab53-low เป็น local", "กลับไปเก็บเป็นไฟล์อย่างเดียว", "cron edit lab53-low --deliver local", "แก้ปลายทางกลับ", "เปลี่ยนอะไร: ช่อง `deliver` ใน jobs.json", o("53-edit-local.out"), ["ลืมกล่องนี้ = ทุกรอบต่อจากนี้ขึ้นว่าส่งไม่ถึง"], JOBS, "แก้ 1 ช่อง", "", clip=False),
    # ---------- ปิดเครื่อง เทียบ 3 งาน
    K.hermes("ตั้งงานฝาแฝดที่ไม่ชดเชย lab53-skip", "เทียบกับ lab53-low ตอนเครื่องปิด", 'cron create "every 1m" --name lab53-skip --script lab53_low.py --no-agent --deliver local --catch-up off', "ตั้งงานเหมือน lab53-low ทุกอย่าง ต่างแค่ไม่ชดเชย",
             "`--catch-up off` = ถ้าพลาดนัดเพราะเครื่องปิด ให้ข้ามไปเลย (ช่อง `catch_up` ของงานนี้งานเดียว) · ถ้าอยากให้ทุกงานเป็นแบบนี้ ตั้ง `cron.catch_up_missed` เป็น `false` (`hermes_cli/config_defaults.py:1743`) · ไม่เรียก Claude · เปลี่ยนอะไร: เพิ่ม 1 งาน",
             o("53-create-skip.out"), [OK_RM.replace("<ชื่องาน>", "lab53-skip")], JOBS, "เพิ่มงานลงสมุดนัด", "<code>job_catches_up()</code> <code>cron/missed_runs.py:25</code> อ่านช่องนี้", gist="ได้งานใหม่ จด id ไว้แยกจาก lab53-low", out_plain=["จด id หลัง `Created job:` ไว้ ใช้อ่านผลหลังปิดเครื่อง"], read=[("Created job:", "id ของ lab53-skip", "ใช้แยกแถวใน cron runs", "diff")]),
    K.hermes("ตั้งงานครั้งเดียว lab53-once อีก 3 นาที", "ดูว่างานครั้งเดียวที่พลาดเป็นยังไง", 'cron create "in 3m" --name lab53-once --script lab53_low.py --no-agent --deliver local', "ตั้งงานที่รันครั้งเดียวในอีก 3 นาที", '`"in 3m"` = อีก 3 นาที ครั้งเดียว (one-shot) · **ระวัง:** `"3m"` ที่ไม่มี `in` แปลว่า**ทุก** 3 นาที · ไม่เรียก Claude · **พอรันกล่องนี้เสร็จให้ไปกล่องถัดไปทันที** ก่อนครบ 3 นาที · เปลี่ยนอะไร: เพิ่ม 1 งาน', o("53-create-once.out"), ["ช้าเกิน 3 นาทีจนงานรันไปแล้ว = สร้างใหม่ด้วยคำสั่งเดิม"], JOBS, "เพิ่มงานลงสมุดนัด", "<code>parse_schedule()</code> <code>cron/jobs.py:791</code>",
             gist="นัดไว้ครั้งเดียว อีก 3 นาที", out_plain=["จด id ไว้เหมือนกัน"], read=[("Schedule: once in 3m", "ครั้งเดียวจริง", "ถ้าขึ้น `every 3m` = ลืมคำว่า in", "same"), ("Next run:", "นัดเดียวของงานนี้", "ต้องตรงกับช่วงที่ปิดเครื่อง", "diff")]),
    K.box("ปิด Hermes แล้วรอ 6 นาที", "จำลองคอมพิวเตอร์ที่ปิดอยู่ตอนถึงเวลานัด", "docker compose stop", "หยุด container โดยไม่ลบข้อมูล", "`stop` = หยุดเฉย ๆ (บท 11) · gateway หยุด นาฬิกา cron จึงหยุดด้วย · จับเวลา 6 นาทีแล้วค่อยไปกล่องถัดไป (ทายไว้ก่อนว่า 3 งานจะต่างกันยังไง) · เปลี่ยนอะไร: Hermes ปิดชั่วคราว",
          "`Stopped` · ชื่อ container ในตัวอย่างเขียนให้ตรงเครื่องคุณ · " + UNT, " " + _STOP[0], ["undo: `docker compose up -d`"], [CMD, CLI, ENG, TICK], [("cmd", "cli", "สั่ง stop", "", "คำสั่ง", "docker compose stop"), ("cli", "eng", "หยุด container", "", "API", "POST /containers/.../stop"), ("eng", "tick", "นาฬิกา cron หยุดตาม", "ticker เป็น thread ใน gateway ไม่มีใครเดินแทน", "ผล", "ไม่มีรอบใหม่ใน 6 นาที")]),
    K.box("เปิด Hermes กลับมา แล้วรออีก 2 นาที", "ให้ cron เจอว่าตัวเองพลาดนัด", "docker compose up -d", "เปิด container เดิมขึ้นมา", "บท 11 · รอ 2 นาทีให้ gateway บูตเสร็จและนาฬิกาตื่นรอบแรก · เปลี่ยนอะไร: Hermes กลับมาทำงาน",
          "`Started` · " + UNT, " " + _STOP[1], ["`error during connect` = เปิด Docker Desktop ก่อน"], [CMD, CLI, ENG, TICK, JOBS], [("cmd", "cli", "สั่ง up", "", "คำสั่ง", "docker compose up -d"), ("cli", "eng", "เริ่ม container เดิม", "", "API", "POST /containers/.../start"),
           ("tick", "jobs", "ตื่นมาเจอนัดที่เลยเวลา", "<code>get_due_jobs()</code> <code>cron/jobs.py:2836</code> → <code>fast_forward_missed_recurring()</code> <code>cron/missed_runs.py:78</code>", "agent.log", MISSED)]),
    K.hermes("ดูสมุดลงเวลาหลังปิดเครื่อง", "เทียบ 3 งานที่พลาดนัดพร้อมกัน", "cron runs --limit 10", "แสดง 10 แถวล่าสุดของทุกงาน ใหม่สุดอยู่บน", "ไม่ใส่ id = ทุกงาน · เทียบช่อง `job=` กับ id ที่จดไว้ · " + NOCH,
             o("53-runs.out"), ["ไม่มีแถว `missed` = ปิดไม่นานพอ (ต้องเกิน 2 นาที) ทำสองกล่องก่อนหน้าใหม่", "มีแถวใหม่ดันลงไปแล้ว = เพิ่มเลขหลัง `--limit`"], EXE, "อ่านสมุดลงเวลา", "<code>record_missed_occurrences()</code> <code>cron/executions.py:389</code>",
             gist="lab53-low ชดเชย 1 รอบ, lab53-skip ข้ามไปนัดหน้า, lab53-once ไม่ได้รันเลย", out_plain=[f"`job={_LOW}` = lab53-low: แถว `missed` แล้วมี `completed` 1 แถว (รอบชดเชย)", f"`job={_SKIP}` = lab53-skip: มีแต่ `missed` พร้อมเวลานัดถัดไป", f"`job={_ONCE}` = lab53-once: `missed` แล้วจบ", "**ทุกแบบถูกจดไว้** ไม่มีนัดไหนหายเงียบ"],
             read=[("collapsed into one catch-up run", "ยุบเป็นรอบเดียว", "`fast_forward_missed_recurring()` `cron/missed_runs.py:78`", "same"), ("skipped, catch-up off", "ข้ามตามที่ตั้ง", "ช่อง `catch_up` ของงาน", "same"), ("one-shot past its grace window", "งานครั้งเดียวที่ช้าเกิน 2 นาที", "`retire_expired_oneshot()` `cron/missed_runs.py:118` · 120 วินาที `cron/jobs.py:124`", "same")],
             variant=dict(of="รอ 3-4 นาที แล้วดูว่า cron รันเอง", ask="เครื่องปิด 6 นาที งาน 3 แบบจะรันกี่รอบตอนเปิดกลับมา", vs=[("lab53-low (ค่าเริ่มต้น)", "รันตามนัด", "ชดเชย 1 รอบ"), ("lab53-skip (--catch-up off)", "-", "ไม่ชดเชย รอนัดหน้า"), ("lab53-once (ครั้งเดียว)", "-", "ไม่รัน และถูกเอาออก")],
                          take="งานที่ผลยังมีประโยชน์แม้มาช้า (เช่นสำรองข้อมูล) ให้ชดเชย ส่วนงานที่ผูกกับเวลา (เช่นเตือนประชุม) ให้ข้าม")),
    K.short("ดูว่างานครั้งเดียวไปไหน", "เห็นว่างานที่พลาดถูกเอาออกจากสมุดนัด", "hermes cron list | grep -F -e Name: -e Schedule:", "แสดงชื่อและตารางของงานที่เหลือ", NOCH, o("53-list-after.out"), ["ยังมี lab53-once = ยังอยู่ในช่วงผ่อนผัน 2 นาที หรือตอนสร้างพิมพ์ `3m` โดยลืม `in`"], JOBS, "อ่านสมุดนัด", "",
            gist="ไม่มี lab53-once แล้ว", out_plain=["งานวนซ้ำยังอยู่ครบ", "ถ้าอยากให้งานครั้งเดียวรันแม้มาช้า ตั้ง `--catch-up on` ตอนสร้าง"], read=[("lab53-skip", "ยังอยู่ รอนัดหน้า", "", "same")]),
    # ---------- token จากบันทึกจริง
    K.short("ดู token จาก agent.log ตัวจริง", "เห็นตัวเลขจากบรรทัดที่ Hermes จดเอง", "grep -F 'API call #' /opt/data/logs/agent.log | tail -n 6", "แสดง 6 รอบล่าสุดที่เรียก Claude", "1 บรรทัด = 1 รอบที่ส่งไปหา Claude · `[local-...]` = ห้อง · `in` = prompt ทั้งก้อน, `out` = คำตอบ, `cache` = ส่วนที่ใช้ซ้ำ (ราคาถูกกว่า), `write` = ส่วนที่จดเข้า cache · " + NOCH, API,
            ["รอบไม่เท่า 6 = Claude จริงใช้จำนวนรอบต่างจาก mock ให้เทียบเวลาหน้าบรรทัด (UTC)"], AGLOG, "อ่านบรรทัด API call", "<code>agent/turn_usage.py:280</code>",
            gist="6 รอบ: lab53-brief 2 รอบ, แชตตั้งงาน 3 รอบ, Bot Chat 1 รอบ", out_plain=["ห้องเดียวกันหลายบรรทัด = Claude เรียก tool แล้วกลับมาคิดต่อ", "**ไม่มีบรรทัดของรอบที่ 2 และของ lab53-low เลย** = ไม่เสีย token", "อยากรู้ว่าห้องไหนเป็นงานไหน ดูกล่องถัดไป"],
            read=[("API call #1", "รอบแรกของห้อง", "", "same"), ("in=", "prompt รวม", "ตัวเลขเป็นของ mock", "diff"), ("cache=", "ส่วนที่อ่านซ้ำจาก cache", "", "diff")]),
    K.hermes("จับคู่ห้องกับงาน", "รู้ว่า token บรรทัดไหนเป็นของงานไหน", "sessions list --source cron --limit 5", "แสดงห้องที่ cron เปิดเอง", "`--source cron` = เฉพาะห้องของงานตามเวลา · เทียบ id กับ `[local-...]` ใน log · " + NOCH, o("53-sess-cron.out"), ["ไม่มีห้อง = ยังไม่ได้รัน lab53-brief"], DB, "อ่านตาราง sessions", "",
             gist="lab53-brief มี 3 ห้อง แต่ใน log มีแค่ 2 ห้อง", out_plain=["ห้องที่ไม่มีใน log คือรอบที่ 2: Hermes เปิดห้องก่อนตรวจตัวเฝ้า (`gateway/session_cron.py:208`) จึงได้ห้องเปล่า 0 token", "lab53-low และ lab53-broken ไม่มีห้องเลย เพราะไม่ใช้ Claude"], read=[("lab53-brief", "ห้องของ 1 รอบ", "`_set_cron_session_title()` `cron/scheduler.py:62`", "same")]),
    K.box("เก็บบรรทัด token เป็นไฟล์ tokens.md", "มีตัวเลขดิบไว้ส่งกลับและเขียนบันทึก", "docker compose exec -T hermes sh -c \"grep -F 'API call #' /opt/data/logs/agent.log | tail -n 6\" > " + K.res + r"\tokens.md", "เก็บบรรทัดเดียวกับที่เห็นลงไฟล์", "`>` อยู่นอกคำพูด จึงเป็นของ CMD: เขียนไฟล์บน D: · ถ้าเปลี่ยนเลข `-n` ในกล่องก่อน ให้ใช้เลขเดียวกัน · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ `tokens.md`", UNT, "(ไม่มีข้อความ = สำเร็จ)",
          ["`The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ results"], [CMD, CLI, AGLOG, K.resn], [("cmd", "cli", "พิมพ์คำสั่ง", "", "คำสั่ง", "sh -c \"grep ... | tail -n 6\""), ("cli", "aglog", "อ่านบรรทัด API call", "", "log", API.split("\n")[0]), ("cmd", "resn", "เขียนลงไฟล์ (>)", "", "ไฟล์", "tokens.md")]),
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
    K.win("นับไฟล์ผลก่อนตั้งเพดาน", "มีตัวเลขไว้เทียบ", rf"dir /b {DD}\cron\output\%LOW%", "แสดงชื่อไฟล์ผลทั้งหมดของ lab53-low", "`/b` = แสดงแค่ชื่อ · " + NOCH, o("53-dir-low-before.out"), ["`File Not Found` = ตัวแปร LOW หาย (เปิดหน้าต่างใหม่) ตั้งใหม่ก่อน"], OUTD, "แสดงรายชื่อ", clip=True, note="จำนวนไฟล์ของคุณต่างได้", gist="มีหลายไฟล์ รอบละ 1 ไฟล์", out_plain=["ค่าเริ่มต้นเก็บล่าสุด 50 ไฟล์ต่องาน"], read=[(o("53-dir-low-before.out").split("\n")[0], "ไฟล์เก่าสุด", "จะหายไปในอีก 2 กล่อง", "diff")]),
    K.hermes("ตั้งเพดานไฟล์ผลเหลือ 3", "เห็นว่า Hermes ลบไฟล์เก่าเอง โดยไม่ต้องรอครบ 50 รอบ", "config set cron.output_retention 3", "ให้เก็บไฟล์ผลล่าสุดแค่ 3 ไฟล์ต่องาน", "ค่าเริ่มต้น 50 (`hermes_cli/config_defaults.py:1802`) · 0 หรือติดลบ = ไม่ลบเลย · **มีผลกับทุกงาน**ตอนที่งานนั้นเขียนไฟล์ครั้งถัดไป เราคัดลอกผลเก็บไว้แล้วในกล่องก่อนหน้า · เปลี่ยนอะไร: 1 คีย์ใน config.yaml", o("53-ret-set.out"), ["undo: `docker compose exec -T hermes hermes config unset cron.output_retention`"], n("conf", r"hermes-data\config.yaml", "volume"), "เขียน config.yaml", "", clip=False),
    K.hermes("รัน lab53-low 1 ครั้งให้เกิดการลบ", "การลบเกิดตอนเขียนไฟล์ใหม่", "cron run lab53-low", "รันงานเดี๋ยวนี้", "ไม่เรียก Claude · เปลี่ยนอะไร: เพิ่ม 1 ไฟล์ และลบไฟล์เก่าจนเหลือ 3", o("53-ret-run.out"), ["`Ran now: failed.` = ยังไม่ได้คืนปลายทางเป็น local"], OUTD, "เขียนไฟล์ใหม่แล้วลบไฟล์เก่า", "<code>_prune_job_output()</code> <code>cron/jobs.py:3299</code>", clip=False),
    K.win("นับไฟล์ผลอีกครั้ง", "เห็นว่าเหลือ 3 ไฟล์ล่าสุด", rf"dir /b {DD}\cron\output\%LOW%", "แสดงชื่อไฟล์ผลของ lab53-low", NOCH, o("53-dir-low-after.out"), ["มากกว่า 3 = ยังไม่มีรอบใหม่หลังตั้งค่า รันกล่องก่อนหน้าอีกครั้ง"], OUTD, "แสดงรายชื่อ", clip=True, gist="เหลือ 3 ไฟล์ล่าสุด", out_plain=["ไฟล์เก่าสุดหายไปแล้ว ถ้าต้องเก็บผลระยะยาวให้คัดลอกออกไปที่อื่น"], read=[(o("53-dir-low-after.out").split("\n")[-1], "ไฟล์จากรอบเมื่อกี้", "", "diff")]),
    K.hermes("คืนเพดานเป็นค่าเริ่มต้น", "กลับไปเก็บ 50 ไฟล์", "config unset cron.output_retention", "ลบค่าที่ตั้งไว้", "เปลี่ยนอะไร: 1 คีย์ใน config.yaml", o("53-ret-unset.out"), ["`Config key not set` = คืนค่าไปแล้ว ไม่ใช่ปัญหา"], n("conf", r"hermes-data\config.yaml", "volume"), "กลับเป็นค่าเริ่มต้น", "", clip=False),
    K.box("ลบงาน lab53 ทั้งหมด", "ไม่ให้ cron รันต่อ โดยเฉพาะ lab53-brief และ lab53-friday ที่ปลุก Claude ได้", "for %j in (lab53-low lab53-brief lab53-friday lab53-broken lab53-skip lab53-once) do docker compose exec -T hermes hermes cron remove %j", "รันคำสั่งลบซ้ำทีละชื่อ",
          "`for %j in (...) do ...` = ทำคำสั่งหลัง `do` ซ้ำ โดยแทน `%j` ด้วยชื่อทีละตัว (ลูปของ CMD) · **`cron remove` ลบโฟลเดอร์ผล `cron\\output\\<id>` ของงานนั้นด้วย** (`remove_job()` `cron/jobs.py:2294`) จึงต้องทำกล่อง \"เก็บไฟล์ผลของทุกรอบ\" ก่อน · สคริปต์และ skill ไม่ถูกลบ · ไม่เรียก Claude · เปลี่ยนอะไร: ลบงานออกจาก jobs.json และลบโฟลเดอร์ผล", f"{CLOUD} (ใน cloud สั่งทีละชื่อ ผลเหมือนกัน · CMD จะพิมพ์คำสั่งแต่ละรอบให้เห็นด้วย) · " + UNT, o("53-remove.out"),
          ["บรรทัด `not found` ของ lab53-once = ปกติ เพราะ Hermes เอาออกไปตอนพลาดนัดแล้ว", "ชื่ออื่น `not found` = ลบไปแล้ว หรือ Claude ตั้งชื่อต่างไป ดู `cron list`"], [CMD, CLI, HC, JOBS], [("cmd", "cli", "วนทีละชื่อ", "", "คำสั่ง", "cron remove lab53-low\ncron remove lab53-brief\n..."), ("cli", "hc", "exec เข้า container", "", "process", "hermes cron remove <ชื่อ>"), ("hc", "jobs", "ลบแถวของงาน", "<code>resolve_job_ref()</code> <code>cron/jobs.py:1936</code> แปลงชื่อเป็น id", "ผล", "Removed job: ...")]),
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
    ("aglog", "resn", "⑨ เก็บบรรทัด token + score.md", "บรรทัด <code>API call #</code> คือยอดของแต่ละรอบ", "results", "tokens.md · score.md · diff.md"),
], [("เวลาปัจจุบัน", "งานที่ถึงเวลา"), ("งาน", "เลขรอบ"), ("งาน", "เริ่มรัน"), ("ชื่อสคริปต์", "stdout"), ("diff + skill", "คำขอไป Claude"), ("prompt", "คำตอบ"), ("คำตอบ", "ไฟล์ .md"), ("ผลของรอบ", "บรรทัด log"), ("agent.log", "tokens.md")])
MAIN_TITLE = "① ticker → ② executions.db → ③ run_job → ④ สคริปต์ → ⑤ Claude → ⑥ คำตอบ → ⑦ output → ⑧ log → ⑨ tokens.md"
MAIN_INTRO = f"ผลจริงจาก cloud (2026-12-22) กับ image v0.23.6 และ mock server แทน Claude (คำตอบและ token เป็นของ mock) · {UNT}"
FLOW_INTRO = f"ทดสอบใน cloud 2026-12-22 (คำตอบและ token ของ Claude เป็น mock) · {UNT}"
LEAD = ("บทที่ 4 ของ phase 5 (State): <b>cron</b> (ตัวตั้งเวลา) ทำให้ Hermes ทำงานเองโดยไม่ต้องมีคนพิมพ์ · บทนี้ตั้งงานให้ร้านกาแฟสมมติ 3 แบบ: โปรแกรมล้วนที่ไม่เสีย token, งานที่ปลุก Claude เฉพาะตอนสต๊อกเปลี่ยน และงานที่สั่งเป็นภาษาคนในแชต "
        "· แล้วทดลองต่ออีก 3 เรื่อง: ส่งผลและข้อความแจ้งงานพังไปที่ไหน, ปิดเครื่อง 6 นาทีเทียบงานชดเชยกับไม่ชดเชย และเพดานจำนวนไฟล์ผล "
        "· <b>ทุกผลดูจากคำสั่ง hermes หรือไฟล์จริงบน D:</b> ไม่มีสคริปต์มาสรุปให้ · จบด้วยตัวเลข token จาก log และ score.md")
BADGE = (f"<b>บทนี้เรียก Claude จริง 4 ครั้ง</b> (กล่องที่ {k(_R1)}, {k(_R3)}, {k('สั่งในแชต')}, {k('สั่งรันงานที่พังอีกครั้ง')}) · ผลตัวอย่างมาจาก cloud ที่ใช้ mock server แทน Claude: ตารางงาน ไฟล์ผล และ log เป็นของจริง "
         "แต่<b>คำตอบและตัวเลข token เป็นของ mock</b> · <b>ไม่ต้องแปะทีละกล่อง</b> ท้ายบทแปะ diff.md, tokens.md, score.md รวมในข้อความเดียว")
SAFE = ("<b>ปลอดภัย:</b> ข้อมูลร้านเป็นของสมมติ · ไม่พิมพ์ .env หรือ key · <b>อย่าข้ามกล่องลบงาน</b> ไม่อย่างนั้น lab53-brief, lab53-friday และ lab53-broken จะปลุก Claude ได้ · config ที่แก้มีคีย์เดียว (<code>cron.output_retention</code>) และมีกล่องคืนค่า · "
        f"ไฟล์ใหม่: <code>hermes-data\\lab53\\</code>, <code>hermes-data\\scripts\\lab53_*.py</code>, <code>hermes-data\\skills\\lab53\\</code> · ย้อนกลับ: <code>rmdir /s {DD}\\lab53</code>, <code>rmdir /s {DD}\\skills\\lab53</code>, <code>del {DD}\\scripts\\lab53_*.py</code>")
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
    ["1 งานใน <code>jobs[]</code>", "<code>{id, name, schedule: {kind, minutes|expr, display}, next_run_at, last_run_at, last_status, no_agent, script, monitor_script, skills, deliver, failure_deliver, catch_up, last_delivery_error, ...}</code>", "นัดหมาย 1 งาน", "<code>cron/jobs.py:1775</code>", "ticker, <code>cron list</code>"] + _P("cron/jobs.json", "cron\\jobs.json"),
    ["แถวใน <code>executions</code>", "<code>{id, job_id, source, status, claimed_at, started_at, finished_at, error}</code>", "หลักฐาน 1 รอบ · source: builtin (นาฬิกา) / direct (สั่งเอง)", "<code>cron/executions.py:255</code>", "<code>cron runs</code>, <code>cron incidents</code>"] + _P("cron/executions.db", "cron\\executions.db"),
    ["ไฟล์ผลของรอบ", "markdown: หัวข้อ, เวลา, prompt, <code>## Response</code>", "คำตอบเต็มของรอบนั้น (เก็บล่าสุด 50 ไฟล์ต่องาน ปรับได้ด้วย <code>cron.output_retention</code>)", "<code>cron/jobs.py:3321</code>", "คุณ (<code>type</code>, VS Code)"] + _P("cron/output/&lt;job_id&gt;/*.md", "cron\\output\\&lt;job_id&gt;\\*.md"),
    ["<code>ticker_heartbeat</code>", "ตัวเลขเวลา (วินาที)", "ชีพจรของนาฬิกา", "<code>cron/jobs.py:1277</code>", "<code>cron status</code>"] + _P("cron/ticker_heartbeat", "cron\\ticker_heartbeat"),
    ["สคริปต์ของงาน", "ไฟล์ .py ที่ stdout คือผล", "ต้องอยู่ในโฟลเดอร์ scripts เท่านั้น", "คุณ", "<code>cron/scheduler_script.py:337</code>"] + _P("scripts/lab53_low.py", "scripts\\lab53_low.py"),
    ["ห้องของรอบที่ใช้ Claude", "แถว sessions: <code>source=\"cron\"</code>, <code>title=\"lab53-brief · ...\"</code>", "ยอด token ต่อรอบ", "gateway", "<code>sessions list --source cron</code>"] + _P("state.db", "state.db"),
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
HANDS_P = ("ใช้ CMD หน้าต่างเดียวและ VS Code · ทุกกล่องอยู่ที่ <code>D:\\hermes-learn\\hermes-docker</code> · ไฟล์ที่สร้างเอง 8 ไฟล์ (รวม score.md และ diff.md) · ใช้หน้าต่าง CMD เดิมตลอดบท เพราะจำ id ไว้ในตัวแปร · ผลทดลองอยู่ใน <code>hermes-data\\lab53\\results\\</code> · <b>เรียก Claude จริง 4 ครั้ง</b> · "
           "มีช่วงรอ 4 ช่วง (3-4 นาที, 2-3 นาที, ปิดเครื่อง 6 นาที และหลังเปิดเครื่อง 2 นาที)")
GH_EXTRA = ""
DESIGN = ("<b>(1) ถามก่อนว่าต้องใช้ Claude ไหม:</b> งานตรวจตัวเลขใช้ --no-agent งานที่ต้องตัดสินใจค่อยปลุก Claude · <b>(2) ให้เหตุการณ์ปลุก ไม่ใช่เวลา:</b> ตัวเฝ้าทำให้ตรวจถี่ได้โดยไม่จ่าย token ตอนที่ไม่มีอะไรเปลี่ยน · "
          "<b>(3) มีหลักฐานทุกรอบ:</b> executions.db + output ใช้ตรวจย้อนหลังได้ · <b>(4) เผื่อเครื่องปิด:</b> งานควรรันซ้ำได้โดยไม่พัง เพราะรอบชดเชยมาช้ากว่านัด · <b>(5) เครื่องที่รัน cron ต้องเปิดตลอด</b> ระบบจริงจึงควรอยู่บน server")
CHECKLIST = ["เล่นภาพเดียวจบครบ และเล่าได้ว่านาฬิกาอยู่ที่ไหน", "ตั้งงาน no-agent แล้วเห็นรันเองใน executions.db", "เห็นรอบที่ตัวเฝ้างดปลุก Claude (no_change) และรอบที่ปลุก (diff)", "สั่งตั้งงานในแชต แล้วตรวจวันศุกร์ใน cron list", "เห็นความต่างของงานพัง กับงานสำเร็จแต่ส่งไม่ถึง", "ปิดเครื่อง 6 นาที แล้วบอกได้ว่างานไหนชดเชย งานไหนข้าม", "หาบรรทัด token ของแต่ละห้องใน agent.log ได้เอง", "ลบงาน lab53 ครบ และคืนค่า cron.output_retention", "กรอก score.md และแปะ 3 ไฟล์กลับ"]
GOALS = ["รู้ว่า cron ของ Hermes เป็นนาฬิกาใน gateway และเก็บข้อมูลไว้ที่ไหน", "เลือกแบบงานให้เหมาะ: โปรแกรมล้วน, มีตัวเฝ้า หรือปลุก Claude ทุกรอบ", "ตั้งงานได้ทั้งด้วยคำสั่งและด้วยภาษาคนในแชต", "อธิบายได้ว่าเกิดอะไรกับนัดที่พลาดตอนเครื่องปิด", "เลือกปลายทางของผลและของข้อความแจ้งงานพังได้", "หาหลักฐานเองจากคำสั่ง hermes, ไฟล์ใน hermes-data\\cron และ log แล้วให้คะแนนตัวเอง"]
PREREQ = "บท 11 (compose up/stop), บท 41 (Tool Search), บท 49 (--query-file, stream-json, เขตเวลา), บท 50 (sessions และ <code>lab50\\answer.py</code> กล่องที่ 27 ใช้แค่กล่องทางลัด), บท 52 (SKILL.md)"
FILES_MD = ["`cron/scheduler_provider.py:480` · `cron/scheduler_tick.py:33` · `cron/jobs.py:791`, `:951`, `:1277`, `:1775`, `:2836`, `:3321`",
            "`cron/scheduler.py:419`, `:1450`, `:1497`, `:2434` · `cron/monitor.py:45`, `:155` · `cron/scheduler_prompt.py:270`, `:310` · `cron/scheduler_script.py:337`",
            "`cron/executions.py:69`, `:255`, `:389` · `cron/missed_runs.py:78` · `tools/cronjob_tools.py:796`, `:1145` · `hermes_cli/config_defaults.py:1743`"]
OPEN_Q = ["คำตอบและ token เป็นของ mock: รอผลจริงบน Windows ว่า Claude จริงคิด 17 ถูก และเลือก cronjob_manage เองไหม", "ถ้าคอมพิวเตอร์ sleep (ไม่ใช่ปิด container) นัดที่พลาดจะถูกชดเชยแบบเดียวกันไหม: ยังไม่ยืนยัน"]
NOTES_TOP = ("> ผลตัวอย่างเป็นผลจริงจาก cloud (2026-12-22) กับ image v0.23.6 · **cloud ไม่มี API key จริง จึงใช้ mock server แทน Claude**: ตารางงาน executions.db ไฟล์ผล และ log เป็นของจริง แต่คำตอบและตัวเลข token เป็นของ mock\n"
             "> **เรียก Claude จริง 4 ครั้ง** · ท้ายบทแปะ `diff.md`, `tokens.md`, `score.md` ในข้อความเดียว · **ยังไม่ได้ทดสอบบน Windows**")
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
  S -->|งานพัง| F[failure_deliver: local หรือ bot-chat]
  A --> L[(logs/agent.log: API call #)]
  L --> K[tokens.md / score.md]"""
QUIZ = [
    (2, "ปิด Docker Desktop ทั้งคืน งาน cron ของ Hermes จะเป็นยังไง", ["Windows รันแทน", "รันบน cloud ของ Anthropic", "ไม่รัน เพราะนาฬิกาอยู่ใน gateway", "รันครึ่งเดียว"], "หัวข้อ 2.1 · <code>cron/scheduler_provider.py:480</code>"),
    (1, "ตัวเฝ้า (monitor script) พิมพ์เวลาปัจจุบันทุกครั้ง จะเกิดอะไร", ["ไม่มีอะไรต่าง", "ผลต่างทุกรอบ จึงปลุก Claude ทุกรอบและเสีย token", "Hermes ตัดเวลาออกให้", "งานพัง"], "<code>cron/monitor.py:45</code> ทำ hash จากข้อความที่พิมพ์"),
    (0, "ปิดเครื่องจนงานพลาด 20 นัด เปิดมาแล้ว Hermes ทำอะไร (ค่าเริ่มต้น)", ["รันชดเชย 1 รอบ และจดว่าพลาดกี่นัด", "รันครบ 20 รอบ", "ลบงานทิ้ง", "ถามคุณก่อน"], f"<code>cron/missed_runs.py:78</code> · กล่องที่ {k('ดูสมุดลงเวลาหลัง')}"),
    (2, "<code>cron list</code> ขึ้น <code>Execution: completed</code> พร้อม <code>⚠ ... not delivered</code> แปลว่าอะไร", ["สคริปต์พัง", "Claude ไม่ตอบ", "งานเสร็จแล้ว แต่ไม่มีปลายทางให้ส่งผล", "เครื่องปิดอยู่"], f"กล่องที่ {k('ดูว่าพังที่งาน')} · ไฟล์ผลยังอยู่ใน <code>cron\\\\output</code>"),
    (3, "<code>Ran now: succeeded.</code> บอกอะไร", ["Claude ตอบแล้ว", "ส่งข้อความเข้าแชตแล้ว", "ข้อมูลเปลี่ยน", "รอบนี้จบโดยไม่มี error (Claude อาจไม่ได้ทำงาน)"], f"กล่องที่ {k(_R2)} ไม่ได้ปลุก Claude แต่ยัง succeeded"),
]
LEARN = [("เรื่องที่จะเข้าใจ", ["นาฬิกา cron อยู่ใน gateway ตื่นทุก 60 วินาที", "งานมี 3 แบบ: โปรแกรมล้วน, มีตัวเฝ้า, ปลุก Claude ทุกรอบ", "นัดที่พลาดถูกยุบเป็นรอบชดเชยรอบเดียว"]),
         ("สิ่งที่จะลงมือทำเป็น", ["ตั้ง ดู สั่งรัน และลบงานด้วย <code>hermes cron</code>", "เขียนตัวเฝ้าที่ปลุก Claude เฉพาะตอนข้อมูลเปลี่ยน", "ตั้งงานด้วยภาษาคน แล้วตรวจว่าวันเวลาถูก", "เลือกปลายทางของผล และปลายทางตอนงานพัง", "หาหลักฐานเองจาก cron runs, ไฟล์ผล และ log ว่ารันจริง"])]
OUTCOMES = [(f"ขั้น {k('รอ 3-4 นาที แล้วดูว่า')}: งานรันเองและเงียบ", "ตั้งงานตรวจถี่ ๆ ได้โดยไม่รบกวนและไม่เสีย token"),
            (f"ขั้น {k(_R2)} เทียบ {k(_R3)}: ไม่เปลี่ยน = 0 token, เปลี่ยน = Claude ได้ diff", "ใช้กับการเฝ้าไฟล์ ราคา หรือสถานะระบบ"),
            (f"ขั้น {k('สั่งในแชต')}: ภาษาคนกลายเป็น <code>0 17 * * 5</code>", "ให้คนที่ไม่รู้จัก cron ตั้งงานเองได้ แต่ต้องตรวจ Next run"),
            (f"ขั้น {k('สั่งรันงานที่พัง')}-{k('ดูว่าพังที่งาน')}: งานพัง กับส่งไม่ถึง เป็นคนละเรื่อง", "ตั้งการแจ้งเตือนให้ถึงคนที่ต้องรู้ โดยไม่กวนแชตหลักและไม่เสีย token เกินจำเป็น"),
            (f"ขั้น {k('ดูสมุดลงเวลาหลัง')}: พลาดหลายนัด รันชดเชยรอบเดียว หรือข้ามไปเลยตามที่ตั้ง", "วางแผนได้ว่างานไหนต้องอยู่บนเครื่องที่เปิดตลอด")]
_in = [int(re.search(r" in=(\d+)", l).group(1)) for l in API.split("\n")]
assert len(_in) == 6, API
AFTER = K.after(
    "ตัวเลขจากบรรทัด <code>API call #</code> ใน agent.log ของ cloud (mock) ช่อง <code>in=</code> บวกกันต่อห้อง · <b>ของคุณจะต่าง แต่ลำดับควรคล้ายกัน</b> · คำสั่งดู: กล่อง \"ดู token จาก agent.log ตัวจริง\"",
    [("c1-friday (สั่งตั้งงานในแชต)", f"{sum(_in[2:5]):,}", "3 รอบ Claude: ค้น tool → สร้างงาน → ตอบ ทุกรอบส่ง prompt ทั้งก้อนใหม่"),
     ("lab53-brief รอบที่ 3 (สต๊อกเปลี่ยน)", f"{_in[1]:,}", "1 รอบ Claude · มี skill + diff + ตาราง"),
     ("lab53-broken แจ้งเข้า Bot Chat", f"{_in[5]:,}", "1 รอบ Claude · บอทตอบข้อความแจ้งงานพัง ทั้งที่ตัวงานไม่ใช้ Claude"),
     ("lab53-brief รอบที่ 1 (ครั้งแรก)", f"{_in[0]:,}", "1 รอบ Claude · มี skill + ตาราง ยังไม่มี diff"),
     ("lab53-brief รอบที่ 2 (ไม่เปลี่ยน)", "0", "ตัวเฝ้างดปลุก Claude"),
     ("lab53-low, lab53-skip, lab53-once (ทุกรอบ)", "0", "โปรแกรมล้วน ไม่มีห้องและไม่มีบรรทัด API call")],
    "ตั้งงานด้วยแชตแพงครั้งเดียว ส่วนงานที่รันทุกวันถูกลงมากเมื่อมีตัวเฝ้า · ไฟล์ผลทดลอง: <code>tokens.md</code>, <code>c1-friday.jsonl</code>, <code>agent-cron.log</code>, <code>output\\</code>, <code>score.md</code>, <code>diff.md</code>",
    [("<code>every 1m</code> รันจริงห่างกันราว 2 นาที", "cloud", "นัดถัดไปนับจากตอนที่รอบก่อนจบ แล้วต้องรอนาฬิกาที่ตื่นทุก 60 วินาทีอีกรอบ (<code>cron/jobs.py:2430</code>, <code>:109</code>)", "งานที่ต้องตรงเวลาใช้ cron expression แทน every เช่น <code>* * * * *</code> = ทุกนาทีตามนาฬิกา"),
     ("<code>cron runs lab53-low</code> ขึ้นว่าไม่มีรอบเลย", "cloud", "คำสั่งนี้กรองด้วย id ตรง ๆ ไม่แปลชื่อให้ (<code>hermes_cli/cron.py:345</code>) ต่างจาก <code>cron run</code> และ <code>cron remove</code>", "ใส่ id หรือไม่ใส่อะไรเลยแล้วใช้ <code>--limit</code>"),
     ("รอบที่งดปลุก Claude ยังสร้างห้องเปล่าใน state.db", "cloud", "Hermes เปิดห้องตอนรับงานเข้าคิว (<code>gateway/session_cron.py:208</code>) ก่อนตรวจตัวเฝ้า", "ห้องนั้น 0 token ไม่เสียเงิน แต่ทำให้รายการห้องยาวขึ้น"),
     ("<code>Ran now: failed.</code> ทั้งที่สคริปต์ไม่พัง", "cloud", "ส่งผลไม่ถึงก็นับเป็น failed ในคำสั่ง <code>cron run</code> แต่ executions.db ยังเป็น completed", "ดูบรรทัด <code>Execution</code> กับ <code>⚠</code> ใน <code>cron list</code> คู่กัน"),
     ("ตั้ง <code>--deliver inbox</code> ให้งาน no-agent ไม่ได้", "ข้อจำกัด", "inbox เก็บห้องของรอบที่ Claude ทำ งาน no-agent ไม่มีห้อง (<code>cron/inbox.py:37</code>)", "ใช้ local, bot-chat หรือแพลตฟอร์มที่ต่อไว้"),
     ("log ของงาน no-agent เขียนว่า <code>agent returned [SILENT]</code>", "cloud", "ใช้ข้อความ log ร่วมกับงานที่มี agent (<code>cron/scheduler.py:2984</code>)", "ดู <code>Mode</code> ใน cron list ถ้าสงสัยว่าใช้ Claude ไหม"),
     ("ตั้งงานครั้งเดียวด้วย <code>\"3m\"</code> แล้วได้งานวนทุก 3 นาที", "cloud", "ระยะเวลาเปล่า ๆ แปลว่าวนซ้ำ งานครั้งเดียวต้องขึ้นต้นด้วย in (<code>parse_schedule()</code> <code>cron/jobs.py:791</code>)", "ใช้ <code>\"in 3m\"</code> และดูบรรทัด <code>Schedule</code> ว่าเป็น once"),
     ("สคริปต์ต้องอยู่ใน <code>hermes-data\\scripts</code>", "ข้อจำกัด", "<code>cron/scheduler_script.py:337</code> ปฏิเสธ path นอกโฟลเดอร์นี้", "วางสคริปต์ให้ถูกที่ ส่วนข้อมูลอยู่ที่อื่นได้"),
     ("ข้อจำกัดของการทดลองใน cloud", "cloud", "ไม่มี API key จริง คำตอบและ token มาจาก mock", "รอผลจริงบน Windows แล้วแก้ตัวเลขในบท")],
    [("(ทุกแถวให้ทำก่อนกล่องลบงาน) ให้ lab53_stock.py พิมพ์เวลาด้วย แล้ว <code>cron run</code> สองครั้ง", "ตัวเฝ้าเสียเปล่า Claude ถูกปลุกทุกรอบ", "บรรทัด API call # ใน agent.log"),
     ("ตั้งงานเดียวกันโดยไม่มี <code>--monitor-script</code>", "จ่าย token ทุกรอบแม้สต๊อกไม่เปลี่ยน", "บรรทัด API call # ใน agent.log"),
     ("ให้ <code>--deliver inbox</code> กับ lab53-brief แล้วเปิดแอป Desktop หรือ Web ของ Hermes", "ผลของรอบไปอยู่ในกล่องจดหมายของแอป (บท 63)", "กล่องจดหมายในแอป")])
AFTER += [("tips", "6.4 เกร็ดน่ารู้: 4 เรื่องที่ได้ลองในบทนี้",
    "    <p>ทุกข้อตรวจกับโค้ดที่ปักหมุดแล้ว · ช่อง \"ระวัง\" คือจุดที่โค้ดหรือผลจริงละเอียดกว่าที่คิดไว้ตอนแรก</p>\n" + table(("เรื่อง", "ทำอะไรได้", "ระวัง", "ลองที่กล่อง", "โค้ด"), [
        ("ชดเชยเมื่อปิดเครื่อง", "งานวนซ้ำ: ยุบเป็นรอบชดเชย 1 รอบ · งานครั้งเดียว: ข้ามเมื่อช้าเกิน 2 นาที · ปิดทั้งหมดด้วย <code>cron.catch_up_missed: false</code> หรือทีละงานด้วย <code>--catch-up off</code>", "นัดที่ข้ามยังถูกจดเป็น <code>missed</code> · งานครั้งเดียวชดเชยได้ถ้าตั้ง <code>--catch-up on</code> · งานที่ตั้ง <code>--grace-minutes</code> เองจะข้ามเมื่อเลยช่วงนั้น", f"{k('ตั้งงานฝาแฝด')}-{k('ดูสมุดลงเวลาหลัง')}", cref("cron/missed_runs.py", 25, "def job_catches_up")),
        ("<code>deliver</code> / <code>failure_deliver</code>", "แยกปลายทางของผลกับของข้อความแจ้งงานพัง", "<code>all</code> ไม่รวม bot-chat และต้องมี home channel · <code>inbox</code> ใช้กับงาน no-agent ไม่ได้ · <code>bot-chat</code> เสีย 1 รอบ Claude ต่อข้อความ · ไม่ตั้ง failure_deliver = ใช้ปลายทางเดียวกับ deliver", f"{k('ตั้งงานที่พัง')}-{k('คืนปลายทาง')}", cref("cron/scheduler_delivery.py", 942, "def _delivery_lane_value")),
        ("จำนวนไฟล์ผล", "เก็บล่าสุด 50 ไฟล์ต่องาน กันดิสก์เต็ม", "50 เป็น<b>ค่าเริ่มต้น</b> ปรับได้ด้วย <code>cron.output_retention</code> · 0 หรือติดลบ = ไม่ลบเลย", f"{k('นับไฟล์ผลก่อน')}-{k('คืนเพดาน')}", cref("cron/jobs.py", 3299, "def _prune_job_output")),
        ("ห้องเปล่า 0 token", "อธิบายได้ว่าทำไมมีห้องที่ไม่มีข้อความ: Hermes เปิดห้องก่อนตรวจตัวเฝ้า", "ไม่เสียเงิน แต่รายการห้องยาวขึ้น", f"{k('จับคู่ห้อง')}", "<code>gateway/session_cron.py:208</code>"),
        ("ชื่องานกับ id", "<code>cron run / edit / remove</code> ใส่ชื่อได้", "<code>cron runs</code> รับแค่ id ใส่ชื่อจะขึ้นว่าไม่พบประวัติ · ชื่อซ้ำกันหลายงานจะ error ให้ใช้ id", f"{k('ลองใส่ชื่องาน')}", cref("cron/jobs.py", 1936, "def resolve_job_ref")),
    ]) + "\n    <p><b>สิ่งที่ลองจริงไม่ได้ในบทนี้:</b> (1) ส่งเข้า Telegram หรือแพลตฟอร์มอื่น: ต้องมีบัญชีและ bot token (บท 61) จึงดูได้แค่ว่า <code>all</code> หาปลายทางไม่เจอ · (2) <code>inbox</code>: ผลไปแสดงในแอป Desktop/Web (บท 63) จึงดูได้แค่ข้อจำกัดกับงาน no-agent · "
    "(3) รอครบ 50 ไฟล์: ใช้เพดาน 3 แทน โค้ดที่ลบเป็นตัวเดียวกัน</p>")]
# กล่องตรวจ log: แสดงแค่บรรทัดท้ายของบทนี้ (รูปแบบเดียวกับบท 50-52)
logtail.apply(B, {"ตรวจ agent.log: เรื่องที่ cron จดไว้": (["completed successfully", "monitor output unchanged", "missed its scheduled time"], "agent.log", 10),
                  "ตรวจ errors.log": (["ERROR"], "errors.log", 5)}, CMD, CLI, F)
for _b in B:
    if _b["title"] == "ตรวจ errors.log":  # ERROR มีน้อย 5 บรรทัดท้ายจึงอาจเป็นของบทเก่า
        _b["explain"] = _b["explain"].replace("= ของบทนี้ ไม่มีบรรทัดเก่าจากบทก่อน ๆ", "ให้ดูวันที่หน้าบรรทัด เพราะถ้าบทนี้ไม่มี ERROR จะเห็นของบทเก่าแทน")
        assert "ให้ดูวันที่หน้าบรรทัด" in _b["explain"]
# เลขกล่องในการ์ดสรุปภาพเดียว คำนวณจากชื่อกล่อง จะได้ไม่เคลื่อนเมื่อเพิ่มกล่อง
_SEEN = {"นาฬิกา": "{ดูว่านาฬิกา}", "jobs.json": "{เปิดสมุดนัด}, {ดูงานทั้งหมด}", "executions.db": "{รอ 3-4 นาที}, {ดูสมุดลงเวลาหลัง}",
         "สคริปต์": "{วางสคริปต์ lab53_low.py}, {เปิดไฟล์ผลของ lab53-low}, {รอ 2-3 นาที}", "ตัวเฝ้า": "{วางตัวเฝ้า}, {รันซ้ำ}-{ยืนยันว่ารอบที่ 2}",
         "Claude": "{เปิดไฟล์ผลของรอบที่ 1}, {อ่าน diff}", "output": "{เปิดโฟลเดอร์ผล}, {นับไฟล์ผลก่อน}-{นับไฟล์ผลอีกครั้ง}",
         "agent.log": "{ตรวจ agent.log}-{เก็บ log เป็นไฟล์}", "ตาราง token": "{ดู token}-{เก็บบรรทัด token}"}
for _c in SUMMARY["cards"]:
    _c["seen"] = "ขั้นที่ " + re.sub(r"\{(.+?)\}", lambda m: str(k(m.group(1))), _SEEN[_c["title"]])
finalize(B)
