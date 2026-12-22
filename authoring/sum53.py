# sum53.py: สรุปภาพเดียวของบท 53 (แบบบท 27) 1 รอบของ cron เดินจากนาฬิกาไปถึงไฟล์ผลยังไง และ token ไปตกที่ไหน
from summary import cr

SUMMARY = dict(
    answer=("1 รอบของ cron เดินแบบนี้: <b>นาฬิกาใน gateway</b> ตื่นทุก 60 วินาที → เปิด<b>สมุดนัด</b> (jobs.json) หางานที่ถึงเวลา → จองรอบใน<b>สมุดลงเวลา</b> (executions.db) → รัน<b>สคริปต์</b>ก่อน → "
            "ถ้าเป็นงาน no-agent ข้อความที่พิมพ์คือผลเลย · ถ้าเป็น<b>ตัวเฝ้า</b> เทียบกับครั้งก่อน: เหมือนเดิม = จบ ไม่เสีย token, ต่าง = ปลุก <b>Claude</b> พร้อม skill และ diff → เก็บ<b>ไฟล์ผล</b> → จด log → คุณดูตาราง token แล้วให้คะแนน"),
    chain=["นาฬิกา", "~→", "jobs.json", "~→", "executions.db", "~→", "สคริปต์", "~→", "ตัวเฝ้า", "~→", "Claude", "~→", "output", "~→", "!ตาราง token"],
    analogy=("ภาพเปรียบเทียบเดียวกับบท 27: <b>🍜 ร้านอาหาร</b> ตอนไม่มีลูกค้า · นาฬิกาปลุกในร้าน (ticker) · สมุดนัดติดผนัง (jobs.json) · สมุดลงเวลาพนักงาน (executions.db) · เครื่องชั่งของในตู้เย็น (สคริปต์) · "
             "ยามที่เทียบตัวเลขกับเมื่อวาน (ตัวเฝ้า) · หัวหน้าเชฟที่ถูกโทรปลุกเฉพาะตอนของขาด (Claude) · แฟ้มรายงาน (output) · บิลค่าโทรปลุก (ตาราง token)"),
    aria="แผนที่ 9 สถานีของ 1 รอบ cron: นาฬิกา, jobs.json, executions.db, สคริปต์, ตัวเฝ้า, Claude, output, agent.log และตาราง token กับคะแนน",
    zones=[
        ("net", 560, 20, 420, 92, 574, 40, "อินเทอร์เน็ต · Anthropic"),
        ("host", 10, 120, 980, 415, 24, 142, "Windows · เครื่องของคุณ (CMD, VS Code)"),
        ("vm", 40, 152, 930, 192, 54, 174, "Docker Desktop (WSL2)"),
        ("ct", 60, 184, 890, 152, 650, 326, "container · gateway → cron → agent"),
        ("vol", 60, 352, 890, 128, 610, 372, "hermes-data (D:) · cron\\ · scripts\\ · lab53\\"),
    ],
    roads=[("", "M170,265 L130,405"), ("", "M130,405 L290,405"), ("", "M290,405 L400,265"), ("", "M400,265 L610,265"), ("", "M610,265 L700,66"),
           ("loop", "M714,88 Q730,170 628,252"), ("", "M610,265 L500,405"), ("", "M500,405 L700,405"), ("", "M700,405 L780,505")],
    stations=[
        (1, 170, 265, "นาฬิกา", "ticker ทุก 60 วิ", "thread ใน gateway ที่ตื่นทุก 60 วินาที", "above"),
        (2, 130, 405, "jobs.json", "สมุดนัด", "งานทุกงานและเวลานัดถัดไป", "below"),
        (3, 290, 405, "executions.db", "สมุดลงเวลา", "ทุกรอบที่รันและที่พลาด", "below"),
        (4, 400, 265, "สคริปต์", "scripts\\lab53_*.py", "โปรแกรมที่รันก่อนทุกครั้ง", "above"),
        (5, 610, 265, "ตัวเฝ้า", "เหมือนเดิมไหม", "เทียบ hash กับครั้งก่อน", "right"),
        (6, 700, 66, "Claude", "เฉพาะตอนเปลี่ยน", "Claude ได้ skill และ diff", "right"),
        (7, 500, 405, "output", "ไฟล์ .md ต่อรอบ", "ผลของทุกรอบ", "below"),
        (8, 700, 405, "agent.log", "หลักฐาน", "บรรทัด log ของ cron", "right"),
        (9, 780, 505, "ตาราง token", "cronshow.py · score.md", "ตาราง token และคะแนน", "right"),
    ],
    steps=[
        dict(st=1, via=[], title="นาฬิกาตื่น", what="ticker เป็น thread ใน gateway ตื่นทุก 60 วินาที · ปิด container = ไม่มีใครปลุก", like="นาฬิกาปลุกในร้าน", carry="Ticker heartbeat: 2s ago"),
        dict(st=2, via=[], title="เปิดสมุดนัด", what="หางานที่ <code>next_run_at</code> มาถึงแล้ว · ถ้าเลยเวลามานานเพราะปิดเครื่อง จะยุบเป็นรอบชดเชยรอบเดียว", like="ดูกระดาษนัดบนผนัง", carry='"next_run_at": "2026-12-23T08:00:00+07:00"'),
        dict(st=3, via=[], title="จองรอบ", what="เขียนแถวใหม่ก่อนเริ่ม จึงมีหลักฐานแม้รอบนั้นพัง · source บอกว่านาฬิกาหรือคุณเป็นคนสั่ง", like="พนักงานตอกบัตรก่อนเริ่มงาน", carry="source=builtin status=completed"),
        dict(st=4, via=[], title="รันสคริปต์ก่อน", what="งาน no-agent จบตรงนี้: พิมพ์อะไรผลก็คือสิ่งนั้น ไม่พิมพ์ = เงียบ", like="เครื่องชั่งบอกตัวเลข ไม่ต้องถามเชฟ", carry="นมข้นจืด: เหลือ 3 (ขั้นต่ำ 10)"),
        dict(st=5, via=[], title="ตัวเฝ้าเทียบกับครั้งก่อน", what="ข้อความเหมือนเดิมทุกตัวอักษร = จบรอบ ไม่ปลุก Claude", like="ยามดูว่าตัวเลขเหมือนเมื่อวานไหม", carry="no_change (agent run suppressed)"),
        dict(st=6, via=[], title="เปลี่ยน จึงปลุก Claude", what="Claude ได้ skill stock-brief ตารางเต็ม และ diff ว่าอะไรเปลี่ยน", like="โทรปลุกหัวหน้าเชฟพร้อมบอกว่าอะไรขาด", carry="-นมข้นจืด | เหลือ 10\n+นมข้นจืด | เหลือ 3"),
        dict(st=7, via=[], title="เก็บผลเป็นไฟล์", what="ทุกรอบได้ไฟล์ .md 1 ไฟล์ แม้รอบที่เงียบ", like="แฟ้มรายงานของร้าน", carry="- นมข้นจืด: เหลือ 3 ขั้นต่ำ 10 → สั่ง 17"),
        dict(st=8, via=[], title="จด log", what="เริ่ม จบ งดปลุก และนัดที่พลาด ดูย้อนหลังได้ใน agent.log", like="กล้องวงจรปิด", carry="monitor output unchanged — suppressing agent run"),
        dict(st=9, via=[], title="ตาราง token + คะแนน", what="เห็นว่ารอบไหนฟรี รอบไหนเสีย แล้วติ๊ก score.md", like="บิลค่าโทรปลุก", carry="รอบที่ 1 เสีย · รอบที่ 2 = 0 · รอบที่ 3 เสีย"),
    ],
    cards=[
        dict(title="นาฬิกา", what="อยู่ใน gateway ไม่ใช่โปรแกรมแยก · ตื่นทุก 60 วินาที", like="นาฬิกาปลุกในร้าน", carry="hermes cron status", seen="ขั้นที่ 4", proof=cr("cron/scheduler_provider.py", "480", "class InProcessCronScheduler") + " · " + cr("cron/scheduler_tick.py", "33", "def tick(")),
        dict(title="jobs.json", what="1 งาน = ตาราง + วิธีทำ + เวลานัดถัดไป", like="สมุดนัดติดผนัง", carry="every 1m · 0 8 * * 1-5 · 0 17 * * 5", seen="ขั้นที่ 12, 17, 27-28", proof=cr("cron/jobs.py", "1775", "def create_job(") + " · " + cr("cron/jobs.py", "2836", "def get_due_jobs")),
        dict(title="executions.db", what="จดทุกรอบ: ใครสั่ง เริ่ม จบ สถานะ และนัดที่พลาด", like="สมุดลงเวลา", carry="missed → รอบชดเชย 1 รอบ", seen="ขั้นที่ 13, 31", proof=cr("cron/executions.py", "255", "def create_execution(")),
        dict(title="สคริปต์", what="ต้องอยู่ใน <code>hermes-data\\scripts</code> · งาน no-agent ใช้ stdout เป็นผลเลย", like="เครื่องชั่ง", carry="ไม่พิมพ์อะไร = เงียบ", seen="ขั้นที่ 10, 13, 25", proof=cr("cron/scheduler.py", "1450", "def _run_no_agent_job(")),
        dict(title="ตัวเฝ้า", what="ทำ hash จากผล เทียบกับครั้งก่อน · <b>ห้ามพิมพ์เวลา</b>", like="ยามที่จำตัวเลขเมื่อวาน", carry="no_change", seen="ขั้นที่ 16, 20-21", proof=cr("cron/monitor.py", "155", "def check_monitor")),
        dict(title="Claude", what="ได้คำแนะนำ cron + skill + ข้อมูล · ถามกลับไม่ได้ เพราะไม่มีคนนั่งตอบ", loopy=True, like="เชฟที่ถูกโทรปลุก", carry="สั่ง 17 = (10 x 2) - 3", seen="ขั้นที่ 18, 23-24", proof=cr("cron/scheduler_prompt.py", "310", "def _build_job_prompt(")),
        dict(title="output", what="1 รอบ = 1 ไฟล์ .md · deliver local = ไม่ส่งเข้าแชต", like="แฟ้มรายงาน", carry="cron\\output\\<job_id>\\<วันเวลา>.md", seen="ขั้นที่ 19, 21, 24", proof=cr("cron/jobs.py", "3321", "def save_job_output")),
        dict(title="agent.log", what="ยืนยันทุกเหตุการณ์ รวมถึงนัดที่พลาดตอนปิดเครื่อง", like="กล้องวงจรปิด", carry="missed its scheduled time", seen="ขั้นที่ 33-35", proof=cr("cron/missed_runs.py", "78", "def fast_forward_missed_recurring")),
        dict(title="ตาราง token", what="ห้องที่ cron เปิดมี source = cron · งาน no-agent ไม่มีห้องเลย", like="บิลค่าโทรปลุก", carry="tokens.md", seen="ขั้นที่ 32, 41-43", proof=cr("cron/scheduler.py", "62", "def _set_cron_session_title")),
    ],
)
