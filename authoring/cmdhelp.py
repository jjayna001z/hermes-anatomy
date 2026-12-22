# cmdhelp.py: คำแปลง่าย ๆ ของคำสั่ง (ผู้เรียนขอ 2026-12-22) · gen.py ใส่ให้ทุกกล่องและทำตารางรวมต้น Hands-on เอง
# เพิ่มคำสั่งใหม่ = เพิ่ม 1 แถวใน HERMES · check ตอน gen: คำสั่ง hermes ที่ไม่มีคำแปลจะหยุดที่ assert
import re

# ชื่อ: (regex, แปลง่าย ๆ, แก้อะไรไหม, (ไฟล์, บรรทัด, ข้อความที่ต้องเจอ))
HERMES = {
    "config set": (r"hermes config set ", "ตั้งค่า: เขียนค่าที่คุณเลือกลง `config.yaml` ค่านี้จะใช้แทนค่าเริ่มต้น", "แก้ `config.yaml`", ("hermes_cli/config.py", 3142, "def set_config_value(")),
    "config unset": (r"hermes config unset ", "ยกเลิกค่าที่ตั้ง: ลบบรรทัดนั้นออกจาก `config.yaml` Hermes จึงกลับไปใช้ค่าเริ่มต้นของตัวเอง", "แก้ `config.yaml`", ("hermes_cli/config.py", 3315, "def unset_config_value(")),
    "config get": (r"hermes config get ", "ดูค่า: ถามว่าตอนนี้ Hermes ใช้ค่าอะไรอยู่", "ดูอย่างเดียว", ("hermes_cli/config.py", 3264, "def get_config_value(")),
    "chat": (r"hermes chat (?!-q \"/)", "ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต", "เปิดห้องใหม่ และ**เสีย token**", ("hermes_cli/stream_json.py", 87, "def emit_result")),
    "/skills pending": (r"/skills pending", "ดูกองคำขอแก้ skill ที่รอคุณตรวจ", "ดูอย่างเดียว ไม่เรียก Claude", ("hermes_cli/write_approval_commands.py", 35, "def handle_pending_subcommand(")),
    "/skills approve": (r"/skills approve", "กดอนุมัติ: ให้คำขอที่รออยู่มีผลจริง · `all` = ทุกใบ ถ้าจะอนุมัติใบเดียวให้ใส่ id แทน", "แก้ไฟล์ skill ไม่เรียก Claude", ("hermes_cli/write_approval_commands.py", 64, "def _approve(")),
    "prompt-size": (r"hermes prompt-size", "ชั่งน้ำหนักข้อความตั้งต้น (system prompt) ที่ส่งให้ Claude ทุกครั้ง ว่าส่วนไหนใหญ่เท่าไร", "ดูอย่างเดียว", ("hermes_cli/prompt_size.py", 233, "def cmd_prompt_size(")),
    "skills list": (r"hermes skills list", "ดูรายชื่อ skill ที่ติดตั้งอยู่", "ดูอย่างเดียว", ("hermes_cli/skills_hub.py", 1032, "def do_list(")),
    "curator status": (r"curator status", "ถามผู้ดูแลตู้ skill (curator) ว่าเปิดอยู่ไหม และดูแล skill กี่ตัว", "ดูอย่างเดียว", ("hermes_cli/curator.py", 104, "def _cmd_status(")),
    "curator run --dry-run": (r"curator run --dry-run", "ซ้อมเก็บกวาด: บอกว่าจะเก็บ skill ไหน แต่ยังไม่เก็บจริง", "skill ไม่เปลี่ยน", ("hermes_cli/curator.py", 148, "def _cmd_run(")),
    "curator run": (r"curator run(?! --dry-run)", "เก็บกวาดจริงเดี๋ยวนี้: skill ที่ไม่ได้ใช้นานถูกย้ายเข้ากรุ", "ย้ายโฟลเดอร์ skill ไป `.archive`", ("hermes_cli/curator.py", 148, "def _cmd_run(")),
    "curator adopt": (r"curator adopt", "ฝาก skill ให้ผู้ดูแลช่วยเก็บกวาด (ปกติ skill ที่คุณสร้างเองจะไม่ถูกแตะ)", "แก้ `.usage.json`", ("hermes_cli/curator.py", 293, "def _cmd_adopt(")),
    "curator ledger": (r"curator ledger", "เปิดสมุดจดว่า skill ถูกแก้เมื่อไร โดยใคร แต่ละครั้งมี id", "ดูอย่างเดียว", ("hermes_cli/curator.py", 422, "def _cmd_ledger(")),
    "curator rollback --list": (r"curator rollback --list", "ดูว่ามีสำเนาทั้งตู้ skill เก็บไว้ให้ย้อนกลับไหม", "ดูอย่างเดียว", ("hermes_cli/curator.py", 547, "def _cmd_rollback(")),
    "curator rollback <id>": (r"curator rollback (?!--list)", "ย้อนการแก้ 1 ครั้ง (เหมือนกด Ctrl+Z เฉพาะครั้งที่มี id นี้)", "แก้ไฟล์ skill กลับเป็นก่อนแก้", ("hermes_cli/curator.py", 547, "def _cmd_rollback(")),
    "curator restore": (r"curator restore", "เอา skill ที่ถูกเก็บเข้ากรุกลับมาใช้", "ย้ายโฟลเดอร์ออกจาก `.archive`", ("hermes_cli/curator.py", 344, "def _cmd_restore(")),
    "cron status": (r"cron status", "ถามว่านาฬิกาของงานตามเวลาเดินอยู่ไหม", "ดูอย่างเดียว", ("hermes_cli/cron.py", 520, "def cron_status(")),
    "cron create": (r"cron create", "ตั้งงานใหม่ลงสมุดนัด เหมือนตั้งนาฬิกาปลุก", "เพิ่มงานใน `jobs.json`", ("hermes_cli/cron.py", 812, "def cron_create(")),
    "cron edit": (r"cron edit", "แก้งานที่ตั้งไว้แล้ว เปลี่ยนเฉพาะช่องที่ระบุ", "แก้งานใน `jobs.json`", ("hermes_cli/cron.py", 839, "def cron_edit(")),
    "cron remove": (r"cron remove", "ลบงานออกจากสมุดนัด", "ลบงาน**และไฟล์ผลของงานนั้น**", ("cron/jobs.py", 2295, "shutil.rmtree(job_output_dir)")),
    "cron list": (r"cron list", "ดูงานทั้งหมดที่ตั้งไว้ และนัดครั้งถัดไป (มองไปข้างหน้า)", "ดูอย่างเดียว", ("hermes_cli/cron.py", 180, "def cron_list(")),
    "cron run": (r"cron run ", "สั่งให้งานทำเดี๋ยวนี้ ไม่ต้องรอเวลานัด", "งานทำงานจริง 1 รอบ", ("tools/cronjob_tools.py", 266, "def _execute_job_now(")),
    "cron runs": (r"cron runs", "ดูประวัติว่างานเคยทำรอบไหนบ้าง สำเร็จหรือพัง (มองย้อนหลัง)", "ดูอย่างเดียว", ("hermes_cli/cron.py", 345, "def cron_runs(")),
    "cron incidents": (r"cron incidents", "ดูรายการงานที่พัง พร้อมสาเหตุ", "ดูอย่างเดียว", ("hermes_cli/cron.py", 364, "def cron_incidents(")),
    "sessions list": (r"sessions list", "ดูรายชื่อห้องแชต พร้อม id ของแต่ละห้อง", "ดูอย่างเดียว", ("hermes_cli/sessions_cmd.py", 1491, "def cmd_sessions(")),
    "sessions export": (r"sessions export", "คัดลอกข้อความในห้องแชตออกมาเป็นไฟล์ให้เปิดอ่านได้", "สร้างไฟล์ใหม่ ห้องเดิมไม่เปลี่ยน", ("hermes_cli/sessions_cmd.py", 1491, "def cmd_sessions(")),
    "plugins validate": (r"plugins validate", "ตรวจว่าโฟลเดอร์ plugin เขียนถูกและโหลดได้ ก่อนเปิดใช้", "ดูอย่างเดียว", ("hermes_cli/plugins_cmd_catalog.py", 886, "def cmd_validate(")),
    "plugins list": (r"plugins list", "ดู plugin ที่มี และตัวไหนเปิดอยู่", "ดูอย่างเดียว", ("hermes_cli/plugins_cmd_listing.py", 40, "def cmd_list(")),
    "plugins enable": (r"plugins enable", "เปิดสวิตช์ plugin ให้ Hermes ใช้ได้", "แก้ `config.yaml`", ("hermes_cli/plugins_cmd.py", 744, "def cmd_enable(")),
    "plugins disable": (r"plugins disable", "ปิดสวิตช์ plugin ไฟล์ยังอยู่ครบ เปิดใหม่ได้", "แก้ `config.yaml`", ("hermes_cli/plugins_cmd.py", 801, "def cmd_disable(")),
    "hooks list": (r"hooks list", "ดูยาม (shell hook) ที่ตั้งไว้ และตัวไหนได้รับอนุญาตแล้ว", "ดูอย่างเดียว", ("hermes_cli/hooks.py", 28, "def _cmd_list(")),
    "hooks test": (r"hooks test", "ซ้อมยามด้วยข้อมูลปลอม ดูว่าจะห้ามหรือปล่อย", "ไม่เรียก Claude", ("hermes_cli/hooks.py", 189, "def _cmd_test(")),
    "hooks revoke": (r"hooks revoke", "ถอนใบอนุญาตของยาม ยามจะไม่ถูกเรียกอีก", "ลบแถวใน `shell-hooks-allowlist.json`", ("hermes_cli/hooks.py", 261, "def _cmd_revoke(")),
}
# คำสั่งดูไฟล์ทั่วไป (ไม่ใช่ของ Hermes) ที่ใช้คู่กัน
TOOLS = {
    "tail -n": (r"\btail (?:-v )?-n (\d+)", "ดูเฉพาะ {0} บรรทัดท้ายของไฟล์ (ของใหม่สุดมักอยู่ท้าย)"),
    "grep": (r"\bgrep ", "คัดเฉพาะบรรทัดที่มีคำที่หา (ฝั่ง container)"),
    "findstr": (r"\bfindstr ", "คัดเฉพาะบรรทัดที่มีคำที่หา (ฝั่ง Windows ทำงานแบบเดียวกับ grep)"),
}
# ค่าใน config.yaml: (คืออะไร, หลัง unset จะเป็นยังไง)
KEYS = {
    "skills.disabled": ("รายชื่อ skill ที่สั่งปิด · `[]` = ไม่ปิดตัวไหนเลย", "ไม่ปิดตัวไหน"),
    "skills.external_dirs": ("ตู้ skill เพิ่มเติมนอกโฟลเดอร์ปกติ เช่นตู้กลางของทีม", "ใช้แค่ตู้ปกติ"),
    "skills.auto_load": ("รายชื่อ skill ที่ให้ Claude อ่านเนื้อเต็มตั้งแต่เริ่มทุกห้อง", "ไม่โหลดล่วงหน้า"),
    "skills.write_approval": ("ด่านตรวจก่อนแก้ skill · `true` = Claude แก้แล้วต้องรอคุณอนุมัติ", "ไม่มีด่าน แก้แล้วมีผลทันที"),
    "cron.output_retention": ("จำนวนไฟล์ผลล่าสุดที่เก็บไว้ต่อ 1 งาน", "เก็บ 50 ไฟล์"),
    "hooks.pre_tool_call": ("รายชื่อยามที่ตรวจก่อน Claude ใช้ tool", "ไม่มียาม"),
}
# ไฟล์ของ Hermes ที่กล่องเปิดดู
FILES = {
    ".curator_ledger.jsonl": "สมุดจดการแก้ skill 1 บรรทัด = แก้ 1 ครั้ง",
    ".usage.json": "สมุดจดว่า skill แต่ละตัวถูกใช้กี่ครั้ง ครั้งล่าสุดเมื่อไร",
    "logs/agent.log": "สมุดบันทึกการทำงานของ Hermes",
    "logs/errors.log": "สมุดบันทึกเฉพาะคำเตือนและ error",
}
# คู่ที่ชวนสับสน: (ต้องมีคำสั่งใดคำสั่งหนึ่งในบท, หัวข้อ, คำอธิบาย)
PAIRS = [
    (("config set", "config unset"), "`set` กับ `unset`", "`set` = เขียนค่าของคุณทับค่าเริ่มต้น · `unset` = ลบค่าของคุณทิ้ง แล้วกลับไปใช้ค่าเริ่มต้น เหมือนตั้งแอร์ 20 องศา กับกดปุ่มคืนค่าโรงงาน"),
    (("config unset",), "`unset` กับ `set ... false` หรือ `set ... []`", "`set ... false` = คุณ**เลือกเอง**ว่าให้ปิด ค่ายังอยู่ใน `config.yaml` · `unset` = ไม่ออกความเห็น ให้ Hermes ใช้ค่าเริ่มต้น ผลจะเหมือนกันเฉพาะตอนที่ค่าเริ่มต้นเป็นปิดหรือว่างอยู่แล้ว"),
    (("curator rollback <id>", "curator restore"), "`rollback` กับ `restore`", "`rollback <id>` = ย้อน**เนื้อหา**ที่ถูกแก้ · `restore` = เอา skill ที่ถูก**เก็บเข้ากรุ**กลับมา"),
    (("curator run",), "`run` กับ `run --dry-run`", "`--dry-run` = ซ้อม บอกว่าจะทำอะไร · ไม่ใส่ = ทำจริง"),
    (("cron run", "cron runs"), "`cron run` กับ `cron runs`", "`run` = สั่งให้ทำเดี๋ยวนี้ · `runs` (มี s) = ดูประวัติที่ทำไปแล้ว ไม่สั่งงานอะไร"),
    (("cron list", "cron runs"), "`cron list` กับ `cron runs`", "`list` = งานที่ตั้งไว้และนัดถัดไป · `runs` = รอบที่ผ่านมาแล้ว"),
    (("plugins disable",), "`disable` กับลบโฟลเดอร์", "`disable` = ปิดสวิตช์ ไฟล์ยังอยู่ · ลบโฟลเดอร์ (`rmdir`) = ของหายจริง"),
    (("hooks revoke",), "`hooks revoke` กับ `config unset hooks...`", "`revoke` = ถอนใบอนุญาต แต่ชื่อยามยังอยู่ใน `config.yaml` · `config unset` = ลบยามออกจาก `config.yaml` จึงต้องทำทั้งสองอย่างถึงจะเกลี้ยง"),
]


def explain(b):
    """[(ชื่อ, แปลง่าย ๆ)] ของกล่อง 1 กล่อง"""
    cmd = b["cmd"]
    hs = [(k, v[1]) for k, v in HERMES.items() if re.search(v[0], cmd)]
    if re.search(r"(?:hermes |\")hermes (?!sh |tail |ls |cat |python3 )", cmd):
        assert hs, ("คำสั่ง hermes ยังไม่มีคำแปลใน cmdhelp.HERMES", cmd)
    for k, (what, after) in KEYS.items():
        if re.search(r"config (set|unset|get) " + re.escape(k) + r"\b", cmd):
            hs.append((k, what + (f" · หลังกล่องนี้: {after} (ค่าเริ่มต้น)" if f"config unset {k}" in cmd else "")))
    if not re.search(r"docker compose exec|findstr", cmd):
        return hs
    ts = [(k, v) for k, v in FILES.items() if k in cmd or k.replace("/", "\\") in cmd]
    for k, (rx, txt) in TOOLS.items():
        m = re.search(rx, cmd)
        if m:
            ts.append((k + (" " + m.group(1) if m.groups() else ""), txt.format(*m.groups())))
    return hs + ts


def used(boxes):
    names = {k for b in boxes for k, _ in explain(b)}
    return [k for k in HERMES if k in names]


def pairs(names):
    return [(t, d) for need, t, d in PAIRS if any(x in names for x in need)]


def first_box(boxes, name):
    return next(i for i, b in enumerate(boxes, 1) if name in dict(explain(b)))
