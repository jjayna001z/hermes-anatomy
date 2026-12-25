# cmdhelp.py: คำแปลง่าย ๆ ของคำสั่ง (ผู้เรียนขอ 2026-12-22) · gen.py ใส่ให้ทุกกล่องและทำตารางรวมต้น Hands-on เอง
# เพิ่มคำสั่งใหม่ = เพิ่ม 1 แถวใน HERMES · check ตอน gen: คำสั่ง hermes ที่ไม่มีคำแปลจะหยุดที่ assert
import re

# ชื่อ: (regex, แปลง่าย ๆ, แก้อะไรไหม, (ไฟล์, บรรทัด, ข้อความที่ต้องเจอ))
HERMES = {
    "config set": (r"hermes config set ", "ตั้งค่า: เขียนค่าที่คุณเลือกลง `config.yaml` ค่านี้จะใช้แทนค่าเริ่มต้น", "แก้ `config.yaml`", ("hermes_cli/config.py", 3142, "def set_config_value(")),
    "config unset": (r"hermes config unset ", "ยกเลิกค่าที่ตั้ง: ลบบรรทัดนั้นออกจาก `config.yaml` Hermes จึงกลับไปใช้ค่าเริ่มต้นของตัวเอง", "แก้ `config.yaml`", ("hermes_cli/config.py", 3315, "def unset_config_value(")),
    "config get": (r"hermes config get ", "ดูค่า: ถามว่าตอนนี้ Hermes ใช้ค่าอะไรอยู่", "ดูอย่างเดียว", ("hermes_cli/config.py", 3264, "def get_config_value(")),
    "chat": (r"hermes (?:-p \S+ )?chat (?!-q \"/)", "ส่งข้อความไปหา Claude 1 ครั้ง เหมือนพิมพ์ในห้องแชต", "เปิดห้องใหม่ และ**เสีย token**", ("hermes_cli/stream_json.py", 87, "def emit_result")),
    "chat (พิมพ์คุยกัน)": (r"hermes hermes chat$", "เปิดห้องแชตให้พิมพ์โต้ตอบกับ Claude ได้เรื่อย ๆ ออกด้วย `/exit`", "เปิดห้องใหม่ และ**เสีย token**", ("hermes_cli/main.py", 1473, "def cmd_chat(")),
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
    "hooks doctor": (r"hooks doctor", "ตรวจสุขภาพยามทุกตัว: ไฟล์อยู่ไหม อนุญาตหรือยัง ถูกแก้หลังอนุญาตไหม", "ไม่เรียก Claude", ("hermes_cli/hooks.py", 276, "def _cmd_doctor(")),
    "/price": (r'"/price', "คำสั่งที่เราเพิ่มเองด้วย plugin ของบทนี้: ถามราคาสินค้า", "ดูอย่างเดียว ไม่เรียก Claude", ("hermes_cli/plugins_context.py", 510, "def register_command(")),
    "hooks revoke": (r"hooks revoke", "ถอนใบอนุญาตของยาม ยามจะไม่ถูกเรียกอีก", "ลบแถวใน `shell-hooks-allowlist.json`", ("hermes_cli/hooks.py", 261, "def _cmd_revoke(")),
    "profile list": (r"hermes profile list", "ดูรายชื่อ Hermes ทุกตัวในเครื่องนี้ ◆ คือตัวที่ใช้อยู่", "ดูอย่างเดียว", ("hermes_cli/profile_cmd.py", 108, "def _profile_list(")),
    "profile": (r"hermes profile$", "ถามว่าตอนนี้คำสั่ง hermes ของคุณทำงานกับตัวไหน", "ดูอย่างเดียว", ("hermes_cli/profile_cmd.py", 87, "def _profile_status(")),
    "profile create": (r"hermes profile create", "สร้าง Hermes ตัวใหม่ในเครื่องเดิม มีบ้านของตัวเอง", "สร้างโฟลเดอร์ใน `profiles`", ("hermes_cli/profile_cmd.py", 211, "def _profile_create(")),
    "profile use": (r"hermes profile use", "เลือกว่าคำสั่งที่**ไม่ใส่** `-p` จะไปหาตัวไหน ค่านี้ค้างไว้จนกว่าจะสลับกลับ", "เขียนหรือลบไฟล์ `active_profile`", ("hermes_cli/profile_cmd.py", 166, "def _profile_use(")),
    "profile export": (r"hermes profile export", "แพ็กบ้านของ Hermes ตัวหนึ่งเป็นไฟล์เดียว", "สร้างไฟล์ `.tar.gz` บ้านเดิมไม่เปลี่ยน", ("hermes_cli/profile_cmd.py", 485, "def _profile_export(")),
    "profile import": (r"hermes profile import", "แตกไฟล์ที่ export ไว้กลับมาเป็น Hermes 1 ตัว", "สร้างโฟลเดอร์ใน `profiles`", ("hermes_cli/profiles.py", 2149, "def import_profile(")),
    "profile delete": (r"hermes profile delete", "ลบ Hermes ตัวนั้นทั้งบ้าน กู้คืนไม่ได้ถ้าไม่ได้ export ไว้", "ลบโฟลเดอร์ใน `profiles`", ("hermes_cli/profile_cmd.py", 296, "def _profile_delete(")),
    "gateway stop": (r"hermes -p \S+ gateway stop", "พักงานเฉพาะตัวที่ระบุหลัง `-p` ตัวอื่นทำงานต่อ", "สร้างไฟล์ `gateway.parked` ในบ้านของตัวนั้น", ("hermes_cli/gateway_profile_lifecycle.py", 155, "parked; its bots and cron are stopped")),
    "gateway start": (r"hermes -p \S+ gateway start", "เรียกตัวที่พักไว้กลับมาทำงาน", "ลบไฟล์ `gateway.parked`", ("hermes_cli/profiles.py", 1090, "def profile_is_parked(")),
}
# ค่าและตัวเลือกที่พิมพ์ต่อท้ายคำสั่ง (ผู้เรียนขอ 2026-12-22): (regex, ชื่อที่แสดง, แปลง่าย ๆ, ขึ้นตารางรวมไหม) · {0} = กลุ่มแรกใน regex
# ตัวเลือก --xxx ของคำสั่ง hermes ที่ไม่มีในนี้จะหยุดที่ assert ตอน gen
_J = r"(?<=[ (]){}(?=[ )]|$)"
VALUES = [
    # ---------- hermes profiles (บท 55)
    (r"hermes -p (\S+)", "-p {0}", "เลือก Hermes ตัวที่จะสั่ง (p = profile) ใช้กับคำสั่งนี้ครั้งเดียว ไม่ใส่ = ตัวหลัก (default)", 1),
    (r'--description "([^"]+)"', '--description "{0}"', "คำอธิบายสั้น ๆ ว่าตัวนี้เก่งเรื่องอะไร ไว้ให้คนและ Hermes ตัวอื่นอ่าน", 1),
    (r"--clone-from (\S+)", "--clone-from {0}", "ถอดแบบจาก {0}: คัดลอก config, API key, SOUL.md, skill และ**ความจำ** แต่ไม่เอาห้องแชต", 1),
    (r"export \S+ -o (\S+)", "-o {0}", "ชื่อไฟล์ปลายทาง (o = output) เป็น path ใน container", 1),
    (r"profile delete \S+ (--yes)", "--yes", "ตอบตกลงไว้ล่วงหน้า ไม่ต้องพิมพ์ชื่อยืนยัน", 1),
    (r"sessions list (--all)", "--all", "รวมห้องที่สั่งจากไฟล์ (oneshot) ด้วย ปกติถูกซ่อน", 1),
    (r"--script (lab55\S+)", "--script {0}", "โปรแกรมที่ให้งานนี้รัน (อยู่ใน `scripts` ของ profile นั้น)", 0),
    # ---------- hermes cron
    (r'"every 1m"', '"every 1m"', "ทำซ้ำทุก 1 นาที (m = นาที, h = ชั่วโมง)", 1),
    (r'"in 3m"', '"in 3m"', "ทำครั้งเดียวในอีก 3 นาที (ไม่มีคำว่า in จะกลายเป็นทำซ้ำ)", 1),
    (r'"0 8 \* \* \*"', '"0 8 * * *"', "ทุกวัน 08:00 · อ่านจากซ้าย: นาที 0, ชั่วโมง 8, `*` = ทุกวันที่ ทุกเดือน ทุกวันในสัปดาห์", 1),
    (r'"0 8 \* \* 1-5"', '"0 8 * * 1-5"', "จันทร์ถึงศุกร์ 08:00 · ช่องสุดท้ายคือวันในสัปดาห์ 1 = จันทร์, 5 = ศุกร์", 1),
    (r"--name (\S+)", "--name {0}", "ตั้งชื่องาน ไว้เรียกแทน id ยาว ๆ", 0),
    (r"--script (?!lab55)(\S+)", "--script {0}", "โปรแกรมที่ให้งานนี้รัน (ไฟล์อยู่ใน `hermes-data\\scripts`)", 0),
    (r"--monitor-script (\S+)", "--monitor-script {0}", "โปรแกรมเฝ้าดูที่รันก่อน ถ้าผลเหมือนเดิมจะไม่ปลุก Claude", 0),
    (r"--skill (\S+)", "--skill {0}", "คู่มือ (skill) ที่ให้ Claude อ่านก่อนทำงานนี้", 0),
    (r"--no-agent", "--no-agent", "ไม่ใช้ Claude รันแค่โปรแกรม จึงไม่เสีย token", 1),
    (r"(?<!failure)(?<!-)--deliver local", "--deliver local", "ผลของงานเก็บเป็นไฟล์ในเครื่องอย่างเดียว ไม่ส่งไปไหน", 1),
    (r"--deliver bot-chat", "--deliver bot-chat", "ส่งผลเข้าห้องแชตประจำของ Hermes (Bot Chat) บอทจะอ่านแล้วตอบ จึง**เสีย token**", 1),
    (r"--deliver all", "--deliver all", "ส่งผลไปทุกแอปที่ต่อและตั้งห้องหลักไว้ เช่น Telegram (ไม่รวม Bot Chat)", 1),
    (r"--deliver inbox", "--deliver inbox", "ส่งผลเข้ากล่องจดหมายในแอป Hermes ใช้ได้เฉพาะงานที่ใช้ Claude", 1),
    (r"--failure-deliver local", "--failure-deliver local", "**ถ้างานพัง** ไม่ต้องแจ้งใคร แค่จดไว้ให้มาดูเอง", 1),
    (r"--failure-deliver bot-chat", "--failure-deliver bot-chat", "**ถ้างานพัง** ให้แจ้งเข้าห้อง Bot Chat บอทจะตอบ จึง**เสีย token** ทุกครั้งที่แจ้ง · งานที่สำเร็จยังส่งตาม `--deliver` เหมือนเดิม", 1),
    (r"--catch-up off", "--catch-up off", "ถ้าพลาดนัดเพราะเครื่องปิด ให้ข้ามไปเลย ไม่ต้องทำย้อนหลัง", 1),
    (r"--limit (\d+)", "--limit {0}", "แสดงแค่ {0} รายการล่าสุด", 0),
    # ---------- ชื่อที่บทตั้งเอง
    (_J.format("lab53-low"), "lab53-low", "ชื่องาน: เตือนของใกล้หมด (โปรแกรมล้วน)", 1),
    (_J.format("lab53-brief"), "lab53-brief", "ชื่องาน: ให้ Claude สรุปของที่ต้องสั่ง", 1),
    (_J.format("lab53-friday"), "lab53-friday", "ชื่องาน: งานวันศุกร์ที่สั่ง Claude ตั้งให้ในแชต", 1),
    (_J.format("lab53-broken"), "lab53-broken", "ชื่องาน: งานที่ตั้งใจเขียนให้พัง ไว้ดูการแจ้งเตือน", 1),
    (_J.format("lab53-skip"), "lab53-skip", "ชื่องาน: เหมือน lab53-low แต่ไม่ทำย้อนหลัง", 1),
    (_J.format("lab53-once"), "lab53-once", "ชื่องาน: งานที่ทำครั้งเดียว", 1),
    (_J.format("shop-note"), "shop-note", "ชื่อ skill ทดลองที่เก็บเบอร์โทรร้าน", 1),
    (_J.format("lab54-shop"), "lab54-shop", "ชื่อ plugin ของร้านกาแฟสมมติที่บทนี้สร้าง", 1),
    (r"\[closing-line\]", "[closing-line]", "รายชื่อที่มี 1 ชื่อ คือ skill closing-line · `[ ]` = รายการ ใส่หลายชื่อได้ คั่นด้วย `,`", 0),
    (r"\[team-daily-report\]", "[team-daily-report]", "รายชื่อที่มี 1 ชื่อ คือ skill team-daily-report · `[ ]` = รายการ", 0),
    (r"skills\.disabled \[\]", "[]", "รายการว่าง = ไม่มีชื่อไหนเลย", 0),
    (r"\[/opt/data/lab52/shared\]", "[/opt/data/lab52/shared]", "ที่อยู่ของตู้กลางใน container = `hermes-data\\lab52\\shared` บนเครื่องคุณ", 0),
    (r"write_approval true", "true", "เปิด (ตรงข้ามคือ `false` = ปิด)", 0),
    (r"output_retention 3", "3", "เก็บแค่ 3 ไฟล์ล่าสุด ไฟล์เก่ากว่านั้นถูกลบ", 0),
    (r"%LOW%", "%LOW%", "ตัวแปรของ CMD ที่คุณเก็บ id ของ lab53-low ไว้ CMD จะแทนเป็น id จริงให้", 1),
    (r"%BRIEF%", "%BRIEF%", "ตัวแปรของ CMD ที่คุณเก็บ id ของ lab53-brief ไว้", 1),
    (r"^set (\w+)=<id>", "set {0}=<id>", "เก็บ id ไว้ในชื่อสั้น ๆ `{0}` จะได้ไม่ต้องพิมพ์ยาว · อยู่จนปิดหน้าต่าง CMD นี้ · คนละตัวกับ `hermes config set`", 0),
    (r"<id>", "<id>", "ช่องให้คุณแทนด้วย id ของตัวเองจากกล่องก่อนหน้า (ลบเครื่องหมาย `< >` ออกด้วย)", 1),
    # ---------- hermes chat / sessions / skills / curator
    (r"--query-file (?:\S+/)?(\S+)", "--query-file .../{0}", "อ่านคำถามจากไฟล์ `{0}` แทนการพิมพ์ในคำสั่ง", 0),
    (r"chat -q ", "-q", "พิมพ์ข้อความต่อท้ายได้เลย (q = query) ตอบแล้วจบ", 1),
    (r"--format stream-json", "--format stream-json", "ขอผลแบบละเอียด: 1 บรรทัดต่อ 1 เหตุการณ์ เช่นเรียก tool, ตอบ, ยอด token", 1),
    (r"--accept-hooks", "--accept-hooks", "อนุญาตยามทุกตัวที่ตั้งไว้ใน `config.yaml` และจำไว้ใช้ครั้งต่อไป", 1),
    (r"--session-id", "--session-id", "เลือกห้องแชตด้วย id", 1),
    (r"--format md", "--format md", "ขอผลเป็นไฟล์ข้อความ Markdown ที่เปิดอ่านได้", 1),
    (r"--source cron", "--source cron", "เฉพาะห้องที่งานตามเวลาเปิดเอง", 1),
    (r"--source local", "--source local", "เฉพาะ skill ที่คุณหรือ Hermes สร้างในเครื่องนี้ ไม่รวมที่แถมมา", 1),
    (r"--dry-run", "--dry-run", "ซ้อม ยังไม่ทำจริง", 1),
    (r"rollback --list", "--list", "แค่ดูรายการ ไม่ย้อนอะไร", 0),
    (r"^(?!.*profile delete).*--yes", "--yes", "ตอบตกลงไว้ล่วงหน้า ไม่ต้องถามยืนยัน", 1),
    # ---------- hermes plugins / hooks
    (r"--user\b", "--user", "เฉพาะ plugin ที่คุณใส่เอง ไม่รวมที่แถมมา", 1),
    (r"--plain", "--plain", "แสดงเป็นข้อความธรรมดา ไม่ตีตาราง", 1),
    (r"hooks test (pre_tool_call)", "pre_tool_call", "จังหวะ \"ก่อนใช้ tool\" คือตอนที่ยามตรวจ", 0),
    (r"hooks test (pre_llm_call)", "pre_llm_call", "จังหวะ \"ก่อนส่งข้อความไปหา Claude\"", 0),
    (r"--safe-mode", "--safe-mode", "เปิดแบบเปล่า ๆ: ไม่ใช้ `config.yaml`, plugin, hook, MCP, ความจำ และ AGENTS.md (skill ในตู้ปกติยังเห็นอยู่) ใช้หาว่าปัญหามาจากของเสริมไหม", 1),
    (r"--provider (\S+)", "--provider {0}", "บริษัทเจ้าของโมเดลที่จะเรียก (ต้องบอกเองเพราะไม่ได้อ่าน `config.yaml`)", 1),
    (r"--model (\S+)", "--model {0}", "ชื่อโมเดลที่จะใช้ครั้งนี้", 1),
    (r'"/price (\S+)"', "{0}", "ชื่อสินค้าที่อยากรู้ราคา ต้องตรงกับใน `prices.json`", 0),
    (r"--for-tool (\S+)", "--for-tool {0}", "สมมติว่า Claude กำลังจะใช้ tool `{0}`", 0),
    (r"--payload-file (?:\S+/)?(\S+)", "--payload-file .../{0}", "ข้อมูลปลอมที่จะยื่นให้ยามตรวจ อยู่ในไฟล์ `{0}`", 0),
    (r"matcher: '([^']+)'", "matcher", "ยามตรวจเฉพาะ tool ชื่อ `read_file` หรือ `terminal`", 0),
    (r"command: python3", "command", "โปรแกรมของยามที่จะให้รัน", 0),
    (r"timeout: 10", "timeout: 10", "รอยามตอบไม่เกิน 10 วินาที", 0),
    (r'hooks revoke "python3 \S+/([^"]+)"', '"python3 .../{0}"', "คำสั่งของยามที่จะถอนอนุญาต ต้องพิมพ์เหมือนตอนตั้งทุกตัวอักษร", 0),
    # ---------- docker compose
    (r"compose up -d", "up -d", "เปิด Hermes ให้ทำงานเบื้องหลัง หน้าต่างไม่ค้าง", 0),
    (r"compose stop", "stop", "ปิด Hermes ชั่วคราว ข้อมูลอยู่ครบ", 0),
    (r"compose restart", "restart", "ปิดแล้วเปิดใหม่ ให้ Hermes อ่านไฟล์ใหม่", 0),
    (r"compose logs --tail (\d+)", "logs --tail {0}", "ดูข้อความ {0} บรรทัดท้ายที่ container พิมพ์ออกมา", 0),
    (r"-u hermes hermes python3 - ", "python3 -", "รันโปรแกรม Python ที่ส่งเข้าไปทาง `<` (อ่านไฟล์บน D: แต่รันใน container)", 0),
    # ---------- ดูและกรองไฟล์ใน container
    (r"\bgrep ", "grep", "คัดเฉพาะบรรทัดที่มีคำที่หา", 1),
    (r"grep (?:-\w+ )*-F", "-F", "หาคำตรงตัวตามที่พิมพ์", 1),
    (r"grep (?:-F )?-e", "-e", "ตามด้วยคำที่หา ใส่หลายอันได้ เจออันไหนก็เอา", 1),
    (r"-A (\d+)", "-A {0}", "เอา {0} บรรทัดถัดจากที่เจอมาด้วย", 0),
    (r"-o -E", "-o -E", "เอาเฉพาะคำที่ตรง ไม่เอาทั้งบรรทัด และใช้ `|` แปลว่า \"หรือ\" ได้", 0),
    (r"sort \| uniq -c", "sort | uniq -c", "เรียงแล้วนับว่าแต่ละคำมีกี่ครั้ง", 0),
    (r"ls -t", "ls -t", "เรียงไฟล์จากใหม่ไปเก่า", 1),
    (r"head -n 1", "head -n 1", "เอาแค่อันแรก (ไฟล์ใหม่สุด)", 1),
    (r"xargs", "xargs", "ส่งชื่อไฟล์ที่ได้ไปให้คำสั่งถัดไป", 1),
    (r"tail (?:-v )?-n (\d+)", "tail -n {0}", "ดูเฉพาะ {0} บรรทัดท้าย (ของใหม่สุดมักอยู่ท้าย)", 0),
    (r"tail -v", "-v", "พิมพ์ชื่อไฟล์ให้เห็นด้วย", 0),
    # ---------- คำสั่งของ Windows
    (r"\bfindstr ", "findstr", "คัดเฉพาะบรรทัดที่มีคำที่หา (แบบเดียวกับ grep แต่เป็นของ Windows)", 1),
    (r"/c:", '/c:"..."', "หาทั้งวลีที่มีเว้นวรรค", 1),
    (r"exit_code", "exit_code", "คำที่มีเฉพาะในบรรทัดสรุปผลของแต่ละแชต จึงใช้หาบรรทัดนั้น", 0),
    (r"^type ", "type", "พิมพ์เนื้อไฟล์ขึ้นจอ", 1),
    (r"^dir /a", "dir /a", "ดูรายชื่อไฟล์ รวมไฟล์ที่ซ่อนอยู่", 0),
    (r"^dir /b", "dir /b", "ดูแค่ชื่อไฟล์ ไม่เอาวันที่และขนาด", 0),
    (r"^mkdir ", "mkdir", "สร้างโฟลเดอร์", 1),
    (r"^rmdir /s /q", "rmdir /s /q", "ลบโฟลเดอร์พร้อมทุกอย่างข้างใน โดยไม่ถามซ้ำ", 0),
    (r"^xcopy ", "xcopy", "คัดลอกทั้งโฟลเดอร์", 1),
    (r"xcopy .*/([se])\b", "/{0}", "รวมโฟลเดอร์ย่อย", 0),
    (r"xcopy .*/i", "/i", "ปลายทางเป็นโฟลเดอร์ (ไม่ต้องถาม)", 0),
    (r"xcopy .*/y", "/y", "ทับไฟล์เดิมได้เลย ไม่ต้องถาม", 0),
    (r"^for %j in", "for %j in (...) do", "ทำคำสั่งหลัง do ซ้ำทีละชื่อในวงเล็บ `%j` = ชื่อของรอบนั้น", 0),
    (r"\*\.(\w+)", "*.{0}", "ทุกไฟล์ที่ลงท้ายด้วย .{0} (`*` = อะไรก็ได้)", 0),
    (r'(?<=[\w"]) \| (?=\w)', "|", "ส่งผลของคำสั่งซ้ายไปให้คำสั่งขวากรองต่อ", 1),
    (r" > (?:\S+\\)?(\S+)", "> ...\\{0}", "เก็บผลลงไฟล์ `{0}` แทนการขึ้นจอ (ทับของเดิม)", 0),
]
# ค่าใน config.yaml: (คืออะไร, หลัง unset จะเป็นยังไง)
KEYS = {
    "skills.disabled": ("รายชื่อ skill ที่สั่งปิด · `[]` = ไม่ปิดตัวไหนเลย", "ไม่ปิดตัวไหน"),
    "skills.external_dirs": ("ตู้ skill เพิ่มเติมนอกโฟลเดอร์ปกติ เช่นตู้กลางของทีม", "ใช้แค่ตู้ปกติ"),
    "skills.auto_load": ("รายชื่อ skill ที่ให้ Claude อ่านเนื้อเต็มตั้งแต่เริ่มทุกห้อง", "ไม่โหลดล่วงหน้า"),
    "skills.write_approval": ("ด่านตรวจก่อนแก้ skill · `true` = Claude แก้แล้วต้องรอคุณอนุมัติ", "ไม่มีด่าน แก้แล้วมีผลทันที"),
    "cron.output_retention": ("จำนวนไฟล์ผลล่าสุดที่เก็บไว้ต่อ 1 งาน", "เก็บ 50 ไฟล์"),
    "hooks.pre_llm_call": ("รายชื่อโปรแกรมที่รันก่อนส่งข้อความไปหา Claude ใช้แนบข้อมูลเพิ่ม", "ไม่แนบอะไร"),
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
    (("profile use",), "`-p ชื่อ` กับ `profile use ชื่อ`", "`-p` = มีผลแค่คำสั่งนี้ · `profile use` = เปลี่ยนค่าเริ่มต้นค้างไว้ ทุกคำสั่งหลังจากนี้ไปหาตัวนั้นหมด"),
    (("gateway stop",), "`gateway stop` กับ `profile delete`", "`stop` = พักงาน ของในบ้านยังครบ · `delete` = ลบทั้งบ้าน"),
    (("gateway stop",), "`-p ชื่อ gateway stop` กับ `gateway stop` เฉย ๆ", "มี `-p` = พักเฉพาะตัวนั้น · ไม่มี = สั่งกับตัวหลัก ซึ่งเป็น gateway ที่ดูแลทุกตัว ทุกตัวจึงหยุดหมด อย่าลืม `-p`"),
    (("config set", "config unset"), "`set` กับ `unset`", "`set` = เขียนค่าของคุณทับค่าเริ่มต้น · `unset` = ลบค่าของคุณทิ้ง แล้วกลับไปใช้ค่าเริ่มต้น เหมือนตั้งแอร์ 20 องศา กับกดปุ่มคืนค่าโรงงาน"),
    (("config unset",), "`unset` กับ `set ... false` หรือ `set ... []`", "`set ... false` = คุณ**เลือกเอง**ว่าให้ปิด ค่ายังอยู่ใน `config.yaml` · `unset` = ไม่ออกความเห็น ให้ Hermes ใช้ค่าเริ่มต้น ผลจะเหมือนกันเฉพาะตอนที่ค่าเริ่มต้นเป็นปิดหรือว่างอยู่แล้ว"),
    (("curator rollback <id>", "curator restore"), "`rollback` กับ `restore`", "`rollback <id>` = ย้อน**เนื้อหา**ที่ถูกแก้ · `restore` = เอา skill ที่ถูก**เก็บเข้ากรุ**กลับมา"),
    (("curator run",), "`run` กับ `run --dry-run`", "`--dry-run` = ซ้อม บอกว่าจะทำอะไร · ไม่ใส่ = ทำจริง"),
    (("cron run", "cron runs"), "`cron run` กับ `cron runs`", "`run` = สั่งให้ทำเดี๋ยวนี้ · `runs` (มี s) = ดูประวัติที่ทำไปแล้ว ไม่สั่งงานอะไร"),
    (("cron list", "cron runs"), "`cron list` กับ `cron runs`", "`list` = งานที่ตั้งไว้และนัดถัดไป · `runs` = รอบที่ผ่านมาแล้ว"),
    (("plugins disable",), "`disable` กับลบโฟลเดอร์", "`disable` = ปิดสวิตช์ ไฟล์ยังอยู่ · ลบโฟลเดอร์ (`rmdir`) = ของหายจริง"),
    (("cron edit",), "`--deliver` กับ `--failure-deliver`", "`--deliver` = ส่ง**ผลของงาน**ไปไหน · `--failure-deliver` = ถ้างาน**พัง** ให้แจ้งที่ไหน ถ้าไม่ใส่ จะแจ้งที่เดียวกับ `--deliver`"),
    (("cron create",), "`--script` กับ `--monitor-script`", "`--script` = ตัวงาน · `--monitor-script` = คนเฝ้าประตู ดูก่อนว่ามีอะไรเปลี่ยนไหม ค่อยปลุก Claude"),
    (("cron create",), "`\"in 3m\"` กับ `\"every 3m\"`", "`in` = อีก 3 นาที ครั้งเดียว · `every` = ทุก 3 นาทีไปเรื่อย ๆ"),
    (("chat",), "`/opt/data` กับ `D:\\hermes-learn\\hermes-data`", "โฟลเดอร์เดียวกัน เรียกคนละชื่อ: ใน container เรียก `/opt/data` บนเครื่องคุณเรียก `D:\\...` คำสั่งหลังคำว่า hermes ใช้ชื่อแบบ container"),
    (("hooks doctor",), "`hooks list`, `hooks test` กับ `hooks doctor`", "`list` = มียามกี่ตัว อนุญาตหรือยัง · `test` = ซ้อมยามด้วยข้อมูลที่คุณเลือก · `doctor` = ตรวจสุขภาพทุกตัวรวมถึงไฟล์ถูกแก้หลังอนุญาตไหม"),
    (("hooks doctor",), "`pre_tool_call` กับ `pre_llm_call`", "`pre_tool_call` = ก่อนใช้ tool แต่ละครั้ง ใช้ห้าม แก้ค่า หรือขอคนยืนยัน · `pre_llm_call` = ก่อนส่งข้อความของคุณไปหา Claude ใช้แนบข้อมูลเพิ่ม"),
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
    hs += [(k, v) for k, v in FILES.items() if k in cmd or k.replace("/", "\\") in cmd]
    vs = values(cmd)
    if re.search(r"hermes hermes |\"hermes ", cmd):  # ทุก --ตัวเลือก ของ hermes ต้องมีคำแปล
        shown = " ".join(l for l, *_ in vs) + " " + " ".join(k for k, _ in hs)
        for fl in re.findall(r"(?<= )--[a-z][a-z-]*", cmd):
            assert re.search(re.escape(fl) + r"(?![a-z-])", shown), ("ตัวเลือกยังไม่มีคำแปลใน cmdhelp.VALUES", fl, cmd)
    names = {k for k, _ in hs}
    return hs + [(l, t) for l, t, _ in vs if l not in names]


def values(cmd):
    """[(ค่า, แปล, ขึ้นตารางรวมไหม)] เรียงตามลำดับที่เห็นในคำสั่ง"""
    found = []
    for rx, label, txt, top in VALUES:
        m = re.search(rx, cmd)
        if m:
            f = lambda t: t.replace("{0}", m.group(1)) if m.groups() else t
            found.append((m.start(), f(label), f(txt), top))
    return [(l, t, top) for _, l, t, top in sorted(found, key=lambda x: x[0])]


def used_values(boxes):
    """ค่าที่ขึ้นตารางรวม: [(ค่า, แปล, กล่องแรกที่เจอ)]"""
    out = {}
    for i, b in enumerate(boxes, 1):
        if b.get("file"):
            continue
        for l, t, top in values(b["cmd"]):
            if top and l not in out:
                out[l] = (t, i)
    return [(l, t, i) for l, (t, i) in out.items()]


def used(boxes):
    names = {k for b in boxes for k, _ in explain(b)}
    return [k for k in HERMES if k in names]


def pairs(names):
    return [(t, d) for need, t, d in PAIRS if any(x in names for x in need)]


def first_box(boxes, name):
    return next(i for i, b in enumerate(boxes, 1) if name in dict(explain(b)))


# ชื่อเรียกแต่ละส่วนของคำสั่ง (ผู้เรียนถาม 2026-12-22 ว่า "ค่าแบบนี้เรียกว่าอะไร")
PARTS = [
    ("program (โปรแกรม)", "ตัวที่ถูกสั่ง", "`hermes`"),
    ("subcommand (คำสั่งย่อย)", "บอกว่าให้โปรแกรมทำเรื่องอะไร", "`cron edit`, `config set`"),
    ("argument (อาร์กิวเมนต์)", "สิ่งที่ถูกกระทำ พิมพ์ต่อท้ายได้เลย ไม่ต้องมีชื่อนำหน้า", "`lab53-broken`"),
    ("option หรือ flag (ตัวเลือก)", "ขึ้นต้นด้วย `--` หรือ `-` บอกว่าจะปรับเรื่องไหน", "`--failure-deliver`, `-n`"),
    ("value (ค่าของตัวเลือก)", "คำที่ตามหลัง option", "`bot-chat` ใน `--failure-deliver bot-chat`"),
    ("switch (ตัวเลือกแบบสวิตช์)", "option ที่ไม่ต้องมีค่าตาม แค่พิมพ์ก็คือเปิด", "`--no-agent`, `--dry-run`"),
    ("config key กับ value", "ชื่อค่าใน `config.yaml` และค่าของมัน จุด `.` แปลว่าอยู่ข้างใน", "`skills.write_approval` กับ `true`"),
    ("variable (ตัวแปร)", "ชื่อสั้น ๆ ที่เก็บค่าไว้ใช้ซ้ำ CMD แทนเป็นค่าจริงให้", "`%LOW%`"),
    ("placeholder (ช่องให้แทน)", "คุณต้องแทนเองก่อนรัน", "`<id>`"),
]
PARTS_LINE = "ตัวอย่าง: `hermes` (program) `cron edit` (subcommand) `lab53-broken` (argument) `--failure-deliver` (option) `bot-chat` (value) · คำว่า \"ตัวแปร\" ใช้กับ `%LOW%` เท่านั้น ส่วน `--failure-deliver` ไม่ใช่ตัวแปร"

# ค่าทั้งหมดที่ใส่ได้: (regex ที่ต้องเจอในบท, ตัวเลือก, [(ค่า, แปล)], โค้ด)
_DEST = [("local", "เก็บในเครื่อง ไม่ส่งไปไหน"), ("bot-chat", "ห้องแชตประจำของ Hermes (เสีย token)"), ("bot-chat:<ชื่อ profile>", "ห้องแชตประจำของ Hermes อีกตัวในเครื่องเดียวกัน"),
         ("origin", "ส่งกลับไปที่แชตซึ่งสั่งตั้งงานนี้"), ("matrix, telegram, discord, slack, signal, mattermost, sms, email, dingtalk, feishu, wecom, weixin, bluebubbles, qqbot, whatsapp, whatsapp_cloud", "ส่งไปห้องหลักของแอปนั้น (ต้องต่อแอปไว้ก่อน · plugin เพิ่มแอปอื่นได้)"), ("telegram:<เลขห้อง>", "ส่งไปห้องที่ระบุในแอปนั้น"),
         ("room:<id ห้อง>", "โพสต์ลงห้องกลุ่ม (Group Chat) ของ Hermes")]
CHOICES = [
    (r"profile create ", "แบบของ profile create", [("ไม่ใส่อะไร", "ตัวใหม่เริ่มสะอาด ได้ API key ค่าโมเดล และ skill ที่มากับ image ส่วนการ login ใช้ร่วมกับ default"), ("--clone-from <ชื่อ>", "ถอดแบบ config, SOUL.md, skill และความจำจากตัวนั้น"), ("--description \"...\"", "เพิ่มคำอธิบายหน้าที่")], ("hermes_cli/profiles.py", 1340, "def create_profile(")),
    (r"cron create ", "เวลาของงาน (schedule)", [
        ('"every 30m", "every 2h", "every 1d"', "ทำซ้ำทุก 30 นาที, 2 ชั่วโมง, 1 วัน"), ('"30m"', "เหมือน `every 30m` (ทำซ้ำ)"), ('"in 30m"', "ครั้งเดียวในอีก 30 นาที"),
        ('"every monday 9am"', "ทุกวันจันทร์ 9 โมง"), ('"weekdays at 9am"', "จันทร์ถึงศุกร์ 9 โมง"), ('"2026-12-31T14:00:00"', "ครั้งเดียว ตามวันเวลาที่ระบุ"),
        ('"0 9 * * *"', "แบบ cron 5 ช่อง: นาที ชั่วโมง วันที่ เดือน วันในสัปดาห์ (0 = อาทิตย์)")], ("cron/jobs.py", 791, "def parse_schedule(")),
    (r"--deliver ", "--deliver", _DEST + [("all", "ทุกแอปที่ต่อและตั้งห้องหลักไว้ (ไม่รวม bot-chat)"), ("inbox", "กล่องจดหมายในแอป Hermes เฉพาะงานที่ใช้ Claude"), ("หลายที่พร้อมกัน", "คั่นด้วย `,` เช่น `telegram,bot-chat`")],
     ("cron/scheduler_delivery.py", 968, "def _resolve_delivery_targets(")),
    (r"--failure-deliver ", "--failure-deliver", [("ใส่ได้เหมือน --deliver", "เช่น `local` = พังแล้วไม่แจ้ง, `bot-chat`, `telegram`"), ("ไม่ใส่เลย", "แจ้งที่เดียวกับ `--deliver`")], ("cron/scheduler_delivery.py", 942, "def _delivery_lane_value(")),
    (r"--catch-up ", "--catch-up", [("on", "พลาดนัดแล้วทำย้อนหลัง 1 รอบตอนเปิดเครื่อง"), ("off", "พลาดแล้วข้ามไปเลย"), ("ไม่ใส่เลย", "งานทำซ้ำ = ทำย้อนหลัง (ตาม `cron.catch_up_missed`) · งานครั้งเดียว = ข้าม")], ("hermes_cli/subcommands/cron.py", 15, "def _catch_up_flag(")),
    (r"cron\.output_retention", "cron.output_retention", [("เลขมากกว่า 0", "เก็บไฟล์ล่าสุดเท่านั้นต่อ 1 งาน (ค่าเริ่มต้น 50)"), ("0 หรือเลขติดลบ", "ไม่ลบเลย เก็บทุกไฟล์")], ("cron/jobs.py", 3294, "def ")),
    (r"--format stream-json", "chat --format", [("text", "คำตอบเป็นข้อความธรรมดา (ค่าเริ่มต้น)"), ("stream-json", "ละเอียด 1 บรรทัดต่อ 1 เหตุการณ์")], ("hermes_cli/_parser.py", 277, '"--format"')),
    (r"sessions export", "sessions export --format", [("jsonl", "ข้อมูลดิบ 1 บรรทัดต่อ 1 รายการ (ค่าเริ่มต้น)"), ("md", "ข้อความ Markdown"), ("qmd", "Markdown แบบ Quarto"), ("html", "หน้าเว็บ"), ("trace", "ข้อมูลสำหรับโปรแกรมดูการทำงานของ agent")], ("hermes_cli/subcommands/sessions.py", 120, '"--format"')),
    (r"skills list", "skills list --source", [("all", "ทุกตัว (ค่าเริ่มต้น)"), ("local", "สร้างในเครื่องนี้"), ("builtin", "แถมมากับ Hermes"), ("hub", "ดาวน์โหลดมาจากคลัง skill")], ("hermes_cli/subcommands/skills.py", 70, '"--source"')),
    (r"skills\.write_approval", "skills.write_approval", [("true", "เปิดด่านตรวจ"), ("false", "ปิดด่านตรวจ (ค่าเริ่มต้น)")], ("hermes_cli/config_defaults.py", 1429, '"write_approval": False')),
    (r"skills\.(auto_load|disabled)", "skills.auto_load และ skills.disabled", [("[]", "ไม่มีชื่อไหน"), ("[ชื่อ1,ชื่อ2]", "ใส่ชื่อ skill ได้หลายตัว คั่นด้วย `,` ไม่เว้นวรรค")], ("hermes_cli/config_defaults.py", 1410, '"auto_load": []')),
    (r"skills\.external_dirs", "skills.external_dirs", [("[]", "ใช้แค่ตู้ปกติ (ค่าเริ่มต้น)"), ("[/path1,/path2]", "ที่อยู่ของโฟลเดอร์ใน container ใส่ได้หลายที่")], ("hermes_cli/config_defaults.py", 1397, '"external_dirs": []')),
    (r"/skills approve", "/skills ...", [("pending", "ดูคำขอที่รอ"), ("diff <id>", "ดูว่าจะแก้อะไร"), ("approve <id> หรือ approve all", "อนุมัติ 1 ใบ หรือทุกใบ"), ("reject <id> หรือ reject all", "ไม่อนุมัติ")], ("hermes_cli/write_approval_commands.py", 35, "def handle_pending_subcommand(")),
    (r"hooks\.pre_tool_call \"", "ช่องของยาม 1 ตัว", [("matcher", "ชื่อ tool ที่ตรวจ คั่นด้วย `|` = หรือ · ไม่ใส่ = ทุก tool"), ("command", "โปรแกรมที่ให้รัน"), ("timeout", "รอกี่วินาที ใส่ได้ 1-300 (ไม่ใส่ = 60)"), ("fail_closed", "`true` = ถ้ายามพัง ให้ห้ามไว้ก่อน · ไม่ใส่ = ปล่อยผ่าน")], ("agent/shell_hooks.py", 411, "def _parse_single_entry(")),
    (r"hooks doctor", "คำตอบของยาม (action)", [("block", "ห้าม ต้องมี `message` บอกเหตุผล"), ("modify", "แก้ค่าที่ส่งให้ tool ใส่ค่าใหม่ใน `args`"), ("approve", "ขอให้คนกดยืนยันก่อน ไม่มีคนตอบ = ห้าม"), ("ไม่พิมพ์อะไร", "ปล่อยผ่าน")], ("agent/shell_hooks.py", 647, "def _parse_pre_tool_call")),
    (r"hooks doctor", "ปุ่มในกรอบขออนุญาต", [("Allow once", "ให้ครั้งนี้ครั้งเดียว"), ("Allow for this session", "ให้จนจบห้องแชตนี้"), ("Add to permanent allowlist", "ให้ตลอดไป (ไม่แนะนำ)"), ("Deny", "ไม่ให้")], ("approval/gate.py", 1393, "def request_tool_approval(")),
    (r"hooks test ", "เหตุการณ์ของ hook", [("pre_tool_call", "ก่อนใช้ tool (แบบเดียวที่ห้าม tool ได้ · แก้ค่าที่ส่งให้ tool หรือขอให้คนกดอนุมัติก่อนก็ได้)"), ("post_tool_call", "หลังใช้ tool"), ("pre_llm_call", "ก่อนส่งข้อความไปหา Claude แนบข้อมูลเพิ่ม หรือห้ามทั้งรอบได้"), ("post_llm_call", "หลัง Claude ตอบ"),
        ("subagent_start, subagent_stop", "ตอนผู้ช่วยย่อยเริ่ม และทำงานจบ"),
        ("pre_verify", "ก่อนจบรอบที่ Claude แก้โค้ด สั่งให้ทำต่อได้"),
        ("on_session_start, on_session_end, on_session_finalize, on_session_reset, on_session_delete, on_session_open", "ตอนห้องแชตเริ่ม จบ ปิดงาน ล้าง ลบ และเปิด"),
        ("agent_loop_stopped", "ตอนมีคนสั่งหยุดกลางคัน"),
        ("pre_command", "ก่อนรันคำสั่งที่ขึ้นต้นด้วย `/`"),
        ("post_compaction", "หลังย่อประวัติแชตที่ยาวเกิน"),
        ("on_skill_lifecycle", "เมื่อ skill มีการเปลี่ยนแปลง"),
        ("pre_approval_request, post_approval_response, on_human_input_request, on_human_input_resolved, on_session_prompt, on_session_prompt_settled", "ตอน Hermes ถามคน และตอนคนตอบแล้ว"),
        ("transform_terminal_output, transform_tool_result, transform_llm_output", "จุดที่แก้ข้อความหรือผลก่อนใช้ต่อได้"),
        ("transform_api_error_classification", "ปรับวิธีจัดประเภท error จากโมเดล (ใช้ได้เฉพาะ plugin ใส่ใน `hooks:` ไม่ได้)"),
        ("post_curator_run", "หลังรอบจัดระเบียบ skill (curator) ทำงานจบ"),
        ("pre_api_request, post_api_request, api_request_error, pre_auxiliary_call, post_auxiliary_call", "ก่อน หลัง และตอนพลาดของการเรียกโมเดล (`auxiliary` = งานเสริม เช่น ตั้งชื่อห้อง)"),
        ("on_stream_start, on_stream_delta, on_stream_end, on_interim_message", "ระหว่างคำตอบทยอยออกมา"),
        ("pre_gateway_dispatch, post_gateway_admission, gateway_platform_event", "ตอนข้อความหรือเหตุการณ์เข้ามาจากแอปแชต"),
        ("on_room_member_activity", "ความเคลื่อนไหวของสมาชิกในห้องกลุ่ม"),
        ("pre_transcription", "ก่อนแปลงเสียงเป็นข้อความ"),
        ("kanban_task_claimed, kanban_task_completed, kanban_task_blocked, on_kanban_worker_spawned, on_kanban_worker_exited, on_kanban_worker_stale_claim, on_kanban_task_updated, on_kanban_dispatch_tick", "เหตุการณ์ของกระดานงาน Kanban")], ("hermes_cli/plugins.py", 114, "VALID_HOOKS")),
]


def choices(boxes):
    allc = "\n".join(b["cmd"] for b in boxes if not b.get("file"))
    return [(o, vs, ref) for rx, o, vs, ref in CHOICES if re.search(rx, allc)]
