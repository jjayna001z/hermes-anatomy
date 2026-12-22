# data52x.py: ชุดทดลองเสริมของบท 52 (ผู้เรียนขอ 2026-12-22): external_dirs, auto_load, write_approval, ledger + rollback, curator
# ต่อท้ายกล่องเดิม ทำแยกได้โดยไม่ต้องทำบท 52 ซ้ำ · ทดสอบใน cloud ด้วย cloud-test/run52x.sh (คำตอบและ token เป็นของ mock)
# ผู้เรียนขอให้ดูผลจากคำสั่ง hermes และไฟล์จริง จึงไม่มีสคริปต์ Python ในชุดนี้
from labkit import *  # noqa

K = Lab("52", "2026-12-22")
o, raw = (lambda f, w=0: K.out("extra/" + f, w)), (lambda f: K.raw("extra/" + f))
SKILLS = DD + r"\skills"
SHARED = K.dir + r"\shared"
CONF = n("conf", r"hermes-data\config.yaml", "volume", "ไฟล์ตั้งค่าของ Hermes")
EXT = n("ext", r"hermes-data\lab52\shared\closing-line\SKILL.md", "volume", "ตู้ skill กลาง อยู่นอก skills\\")
NOTE = n("note", r"hermes-data\skills\lab52\shop-note\SKILL.md", "volume")
PEND = n("pend", r"hermes-data\pending\skills\<id>.json", "volume", "ถาดเอกสารรอเซ็น")
LEDG = n("ledg", r"hermes-data\skills\.curator_ledger.jsonl", "volume", "สมุดจดการแก้ skill ทุกครั้ง")
USE = n("use", r"hermes-data\skills\.usage.json", "volume")
ARCH = n("arch", r"hermes-data\skills\.archive", "volume", "ห้องเก็บของเก่า")
NOTE_MD, CLOSE_MD, X1, X3 = raw("shop-note.md"), raw("closing-line.md"), raw("x1-ask.txt"), raw("x3-edit.txt")
SUF = " (ชุดเสริม)"
NOTEP = SKILLS + r"\lab52\shop-note\SKILL.md"
_res = lambda f: [l for l in K.jsonl("extra/" + f).split("\n") if '"type": "result"' in l][0]
_slash = lambda f: o(f).split("\n\nResume this session")[0]
_yaml = "ถ้าขึ้น `✗` หรือค่าไม่ใช่ที่พิมพ์ ให้ดูว่ามีช่องว่างในวงเล็บไหม"


def conf(title, purpose, sub, plain, explain, f, undo, detail):
    return K.hermes(title, purpose, sub, plain, explain, o(f), [undo] if "unset" in sub else [_yaml, undo], CONF, "เขียน config.yaml", detail, clip=False)


def result_box(title, purpose, f, look, read, gist):
    """ดูคำตอบจากไฟล์ .jsonl ตรง ๆ: บรรทัด result"""
    return K.win(title, purpose, rf"findstr exit_code {K.res}\{f}", f"แสดงบรรทัดที่มีคำว่า exit_code ในไฟล์ {f}",
                 "`findstr` = ค้นข้อความในไฟล์ (บท 25) · มีแค่บรรทัดสุดท้าย (`\"type\": \"result\"`) ที่มีช่อง `exit_code` จึงได้บรรทัดคำตอบพอดี · ช่อง `text` = คำตอบเต็ม · ช่อง `tokens` = ยอดของ turn นี้ · " + NOCH,
                 _res(f), ["ไม่มีบรรทัด = แชตหยุดกลางทาง เปิดไฟล์ด้วย `code` ดูบรรทัดสุดท้าย", "ภาษาไทยเพี้ยน = รัน `chcp 65001`"],
                 n("jl", rf"hermes-data\lab52\results\{f}", "volume"), "อ่านบรรทัด result", "<code>emit_result()</code> <code>hermes_cli/stream_json.py:87</code> เขียนไว้", note="คำตอบและ token เป็นของ mock", clip=True, gist=gist, out_plain=look, read=read)


def usage_box(title, purpose, f, look, read, gist):
    return K.short(title, purpose, "grep -A 14 shop-note /opt/data/skills/.usage.json", "แสดงแถวของ shop-note จากไฟล์ .usage.json ตัวจริง",
                   r"`grep -A 14 shop-note` = บรรทัดที่เจอชื่อ และอีก 14 บรรทัดถัดไป (After) · ไฟล์เดียวกันบน D: คือ `hermes-data\skills\.usage.json` · " + NOCH, o(f),
                   ["ไม่มีผล = ยังไม่มีแถวของ shop-note แปลว่ายังไม่เคยอนุมัติการแก้ กลับไปทำกล่องอนุมัติก่อน"], USE, "อ่านแถวของ skill", "<code>_empty_record()</code> <code>tools/skill_usage.py:348</code>", gist=gist, out_plain=look, read=read)


_st = K.start()
for _b in _st:
    _b["title"] += SUF
_c1, _c2 = "ถาม Claude ตอน skill อยู่แค่ในดัชนี", "ถามเดิมอีกครั้ง หลังเปิด auto_load"
_mid = lambda txt: [(None, "claude", "gw", "ตอบทันที ไม่เรียก tool", "", "ข้อความ (mock)", txt)]
SCORE = raw("score-extra.md")
API = o("auto-api.out")

BX = _st + [
    K.win("สร้างโฟลเดอร์ผลทดลอง" + SUF, "มีที่เก็บผล แม้คุณลบ lab52 ไปแล้ว", rf"mkdir {K.res}", "สร้างโฟลเดอร์ results ของบท 52", "บท 01 · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ (ถ้ายังไม่มี)", "(ไม่มีข้อความ = สำเร็จ)",
          ["`A subdirectory or file ... already exists.` = มีอยู่แล้ว ทำต่อได้"], n("dirn", K.res, "volume"), "สร้างโฟลเดอร์"),
    # ---------- ① external_dirs + auto_load
    K.code("วาง skill ในตู้กลาง closing-line", SHARED + r"\closing-line\SKILL.md", CLOSE_MD, "จำลองโฟลเดอร์ skill ที่ทั้งทีมแชร์กัน อยู่นอก hermes-data\\skills", "เปิดไฟล์ใหม่ SKILL.md เพื่อวางกติกาปิดท้ายคำตอบ",
           ["ชื่อและคำอธิบายกว้าง ๆ ตั้งใจให้ Claude ไม่รู้สึกว่าต้องเปิดอ่าน", "กติกามีข้อเดียวและตรวจง่าย: บรรทัดสุดท้ายต้องเป็นข้อความนี้คำต่อคำ"], lang="markdown"),
    K.code("วางคำถามที่ไม่เกี่ยวกับ skill", K.dir + r"\x1-ask.txt", X1, "คำถามเดียวกันจะใช้ 2 รอบ เพื่อเทียบก่อนและหลังเปิด auto_load", "เปิดไฟล์ใหม่ x1-ask.txt เพื่อวางคำถาม", ["คำถามทั่วไป ไม่เอ่ยถึงร้านหรือ skill"], lang="text"),
    conf("ให้ Hermes เห็นตู้ skill กลาง (external_dirs)", "ใช้ skill จากโฟลเดอร์อื่นโดยไม่ต้องคัดลอก", "config set skills.external_dirs [/opt/data/lab52/shared]", "บอก Hermes ว่ามีตู้ skill อีกตู้ที่ lab52/shared",
         r"`config set <คีย์> <ค่า>` = เขียนลง config.yaml (บท 51) · `[...]` = รายการ (list) ไม่ต้องมีคำพูดใน CMD · **ต้องเป็น path ใน container** (`/opt/data/...`) ไม่ใช่ `D:\...` เพราะคนอ่านคือ Hermes ใน container · โฟลเดอร์นอก hermes-data ต้องเพิ่ม bind mount ใน compose.yaml ก่อน (บท 13) · เปลี่ยนอะไร: 1 คีย์ใน config.yaml",
         "ext-set.out", "undo: `docker compose exec -T hermes hermes config unset skills.external_dirs`", "<code>skills.external_dirs</code> ค่าเริ่มต้นว่าง <code>hermes_cli/config_defaults.py:1397</code>"),
    K.hermes("ดูว่า skill มาจากตู้ไหน", "ยืนยันว่า Hermes อ่านตู้กลางได้", "skills list --source local", "แสดง skill ที่ไม่ใช่ของติดเครื่อง", "`--source local` = เฉพาะที่คุณหรือทีมเขียน · " + NOCH, o("ext-list.out"),
             ["ไม่มี closing-line = path ใน external_dirs ผิด · Hermes **ข้ามโฟลเดอร์ที่ไม่มีอยู่โดยไม่เตือน** (`agent/skill_utils.py:340`)"], EXT, "อ่านตู้กลาง", "<code>get_external_skills_dirs()</code> <code>agent/skill_utils.py:340</code>",
             note="ของคุณมี skill อื่นจากบท 52 ด้วย และอาจยังไม่มี shop-note", gist="closing-line มาจากตู้กลาง (external) โดยไม่มีไฟล์ใน hermes-data\\skills", out_plain=["ช่อง `Source` บอกตู้: `external` = ตู้กลาง, `local` = hermes-data\\skills"],
             read=[("external", "มาจาก skills.external_dirs", "ถ้าชื่อซ้ำกัน ตัวใน hermes-data\\skills ชนะ", "same")]),
    K.chat(_c1, "ดูว่า skill ที่ Claude เห็นแค่ชื่อ ถูกใช้หรือถูกมองข้าม", "x1-ask.txt", X1, "a1-index.jsonl", "ส่งคำถามให้ Claude แล้วเก็บบันทึกลง a1-index.jsonl", "รูปแบบเดียวกับ r1 (กล่องที่ 17) · **เรียก Claude ครั้งที่ 1 ของชุดเสริม** · เปลี่ยนอะไร: มีไฟล์ผล 1 ไฟล์",
           K.jsonl("extra/a1-index.jsonl"), ["ไฟล์ว่าง = ดูข้อความบนจอ มักเป็น API key (บท 21)"], _mid("ดริปใช้น้ำหยด... (ไม่มีบรรทัดปิดท้าย)"),
           gist="Claude ตอบโดยไม่เปิด skill", out_plain=["ไม่มีบรรทัด `skill_view` = เห็นแค่ชื่อในดัชนีแล้วตัดสินใจไม่เปิด", "Claude จริงอาจเปิด skill เองก็ได้ ถ้าเปิดให้จดลงแบบให้คะแนน"], read=[('"type": "result"', "คำตอบและยอด token", "กล่องถัดไปดูเฉพาะบรรทัดนี้", "same")]),
    result_box("ดูคำตอบก่อนเปิด auto_load", "อ่านคำตอบจากไฟล์จริง", "a1-index.jsonl", ["ในช่อง `text` ไม่มีบรรทัด `ร้าน lab52 เปิด 08:00-17:00`"], [('"text"', "คำตอบเต็มของ Claude", "ตรวจว่ามีบรรทัดปิดท้ายไหม", "near"), ('"tokens"', "ยอดของ turn", "ช่อง input คือ prompt ทั้งก้อน", "diff")], "ไม่มีบรรทัดปิดท้าย กติกาถูกมองข้าม"),
    conf("โหลด skill เต็มทุกห้อง (auto_load)", "ทำให้กติกาที่ห้ามพลาดอยู่ใน prompt ตั้งแต่ต้น", "config set skills.auto_load [closing-line]", "สั่งให้ใส่เนื้อเต็มของ closing-line ใน system prompt ของทุกห้องใหม่",
         "ใส่ได้หลายชื่อ คั่นด้วย `,` ไม่เว้นวรรค · อ่านตอนสร้าง prompt ครั้งแรกของห้อง ห้องที่เปิดอยู่แล้วจึงไม่เปลี่ยน · เปลี่ยนอะไร: 1 คีย์ใน config.yaml", "auto-set.out", "undo: `docker compose exec -T hermes hermes config unset skills.auto_load`", "<code>skills.auto_load</code> <code>hermes_cli/config_defaults.py:1410</code>"),
    K.chat(_c2, "คำถามเดิม ต่างแค่ค่า auto_load", "x1-ask.txt", X1, "a2-autoload.jsonl", "ส่งคำถามเดิมในห้องใหม่ แล้วเก็บลง a2-autoload.jsonl", "ห้องใหม่จึงอ่านค่า auto_load · **เรียก Claude ครั้งที่ 2 ของชุดเสริม** · เปลี่ยนอะไร: มีไฟล์ผล 1 ไฟล์",
           K.jsonl("extra/a2-autoload.jsonl"), ["ไฟล์ว่าง = ดูข้อความบนจอ", "ยังไม่มีบรรทัดปิดท้าย = พิมพ์ชื่อ skill ผิด Hermes แค่เตือนใน log แล้วทำงานต่อ (`agent/system_prompt.py:350`)"],
           [(EXT, "gw", "ext", "ใส่เนื้อเต็มลง system prompt", "<code>_auto_load_parts()</code> <code>agent/system_prompt.py:332</code>", "SKILL.md", "จบคำตอบด้วยบรรทัดนี้คำต่อคำ: ร้าน lab52 เปิด 08:00-17:00")] + _mid("ดริปใช้น้ำหยด...\nร้าน lab52 เปิด 08:00-17:00"),
           gist="ตอบคำถามเดิม แต่มีบรรทัดปิดท้ายแล้ว", out_plain=["ไม่มี `skill_view` เหมือนเดิม เพราะเนื้ออยู่ใน prompt แล้ว ไม่ต้องเปิด"], read=[("ร้าน lab52 เปิด 08:00-17:00", "ทำตามกติกาแล้ว", "มาจากเนื้อ SKILL.md ใน system prompt", "same")],
           variant=dict(of=_c1, ask="ถ้าเนื้อ skill อยู่ใน prompt ตั้งแต่ต้น คำตอบต่างไหม และแพงขึ้นไหม", vs=[("skill ใน prompt", "ชื่อ + คำอธิบาย", "เนื้อเต็มทั้งไฟล์"), ("บรรทัดปิดท้าย", "ไม่มี", "มี"), ("ราคา", "ถูกกว่า", "แพงขึ้นเท่าเนื้อ skill ทุก turn")],
                        take="auto_load เหมาะกับกติกาสั้นที่ห้ามพลาด ส่วน skill ยาวปล่อยไว้ในดัชนี")),
    result_box("ดูคำตอบหลังเปิด auto_load", "เทียบบรรทัดเดียวกันของสองไฟล์", "a2-autoload.jsonl", ["ท้ายช่อง `text` มี `\\n` (ขึ้นบรรทัดใหม่) แล้วตามด้วยบรรทัดปิดท้าย"], [("ร้าน lab52 เปิด 08:00-17:00", "กติกาจาก skill", "รอบก่อนไม่มี", "same")], "มีบรรทัดปิดท้ายแล้ว"),
    K.short("เทียบราคาจาก agent.log", "เห็นราคาของ auto_load จากตัวเลขที่ Hermes จดเอง", "grep -F 'API call #' /opt/data/logs/agent.log | tail -n 2", "แสดง 2 บรรทัดล่าสุดที่ Hermes จดตอนเรียก Claude",
            "`grep -F` = หาคำนี้ตรง ๆ · `tail -n 2` = 2 บรรทัดท้าย คือ 2 ครั้งที่เพิ่งถาม · `in=` คือ prompt ทั้งก้อนของครั้งนั้น · " + NOCH, API, ["ได้มากกว่า 1 รอบต่อคำถาม = Claude เรียก tool ระหว่างทาง ให้เพิ่มเลขหลัง `-n`"], AGLOG, "อ่านบรรทัด API call", "<code>agent/turn_usage.py:280</code>",
            gist="ช่อง in= ของรอบที่สองมากกว่ารอบแรก ส่วนต่างคือเนื้อเต็มของ closing-line", out_plain=["บรรทัดแรก = ก่อนเปิด auto_load · บรรทัดที่สอง = หลังเปิด", "ส่วนต่างนี้จ่ายทุกรอบของทุกห้อง แต่อยู่ในส่วนต้นของ prompt จึงใช้ cache ได้"],
            read=[("in=10340", "ก่อน", "มีแค่ชื่อ skill", "diff"), ("in=10565", "หลัง", "ใน cloud ต่างกัน 225 token (mock นับจากขนาดข้อความ)", "diff")]),
    conf("ปิด auto_load คืนค่าเดิม", "ไม่ให้ทุกห้องของคุณลงท้ายด้วยเวลาร้านสมมติ", "config unset skills.auto_load", "ลบค่า auto_load กลับไปใช้ค่าเริ่มต้น (ว่าง)", "`config unset` = ลบคีย์ออกจาก config.yaml · ถ้าคุณเคยตั้งรายการนี้เองมาก่อน ให้ตั้งกลับแทน · เปลี่ยนอะไร: 1 คีย์", "auto-unset.out", "`Config key not set` = คืนค่าไปแล้ว ไม่ใช่ปัญหา", "กลับเป็นค่าเริ่มต้น"),
    conf("ปิด external_dirs คืนค่าเดิม", "ตู้กลางจำลองจะถูกลบท้ายชุดนี้", "config unset skills.external_dirs", "ลบค่า external_dirs", "เหมือนกล่องก่อน · เปลี่ยนอะไร: 1 คีย์", "ext-unset.out", "`Config key not set` = คืนค่าไปแล้ว ไม่ใช่ปัญหา", "กลับเป็นค่าเริ่มต้น"),
    # ---------- ② write_approval
    K.code("วาง skill shop-note", NOTEP, NOTE_MD, "skill ตัวเล็กที่จะให้ Claude แก้ แล้วเราอนุมัติ ย้อนกลับ และเก็บเข้ากรุ", "เปิดไฟล์ใหม่ SKILL.md เพื่อวางข้อมูลร้าน", ["มีเบอร์โทร `02-000-0000` ที่จะสั่งให้แก้", "อยู่ในตู้ปกติ `hermes-data\\skills` เพราะการแก้และ curator ทำงานกับตู้นี้"], lang="markdown"),
    K.code("วางคำสั่งให้ Claude แก้ skill", K.dir + r"\x3-edit.txt", X3, "ให้ Claude แก้ผ่าน skill_manage ซึ่งเป็นทางที่มีด่านอนุมัติ", "เปิดไฟล์ใหม่ x3-edit.txt เพื่อวางคำสั่ง", ["ระบุ `skill_manage` ชัด ๆ เพราะด่านอนุมัติคุมแค่ tool นี้ ถ้า Claude ใช้ `write_file` หรือ `patch` จะไม่ผ่านด่าน (`approval/write_approval.py:8`)"], lang="text"),
    conf("เปิดด่านอนุมัติ (write_approval)", "ให้คนตรวจก่อนที่ skill จะเปลี่ยนจริง", "config set skills.write_approval true", "เปิดด่านอนุมัติการสร้างและแก้ skill", "ค่าเริ่มต้นคือ `false` = Claude แก้ได้ทันที · เปลี่ยนอะไร: 1 คีย์ใน config.yaml", "wa-set.out", "undo: `docker compose exec -T hermes hermes config unset skills.write_approval`", "<code>hermes_cli/config_defaults.py:1429</code>"),
    K.chat("ให้ Claude แก้เบอร์โทรใน shop-note", "เห็นว่าคำขอแก้ไปค้างที่ด่าน", "x3-edit.txt", X3, "x3-edit.jsonl", "ส่งคำสั่งแก้ skill แล้วเก็บบันทึกลง x3-edit.jsonl", "**เรียก Claude ครั้งที่ 3 ของชุดเสริม (ครั้งสุดท้าย)** · เปลี่ยนอะไร: มีไฟล์รออนุมัติ 1 ไฟล์ ส่วน SKILL.md ยังไม่เปลี่ยน",
           K.jsonl("extra/x3-edit.jsonl", 420), ["ไม่มี `staged` ในผล = ยังไม่ได้เปิด write_approval หรือ Claude ใช้ tool อื่น ดูช่อง `name`"],
           [(None, "claude", "gw", "ขอแก้ skill", "schema: <code>tools/skill_manager_tool.py:890</code>", "tool call", '{"action": "patch", "name": "shop-note", "old_string": "02-000-0000", "new_string": "02-111-1111"}'),
            (PEND, "gw", "pend", "ด่านเก็บคำขอไว้ ไม่แตะ SKILL.md", "<code>evaluate_gate()</code> <code>approval/write_approval.py:204</code> → <code>stage_write()</code> <code>:77</code>", "ผล tool", '{"staged": true, "pending_id": "a1e781d0"}')],
           gist="คำขอแก้ถูกพักไว้ (staged) ยังไม่ได้บันทึก", out_plain=["บรรทัด `tool_use` = สิ่งที่ Claude ขอแก้", "บรรทัด `tool_result` = Hermes ตอบว่าพักไว้รออนุมัติ พร้อมเลขคำขอ (`pending_id`)", "Claude จริงอาจเรียก `skill_view` อ่านก่อนแก้ ถือว่าปกติ"],
           read=[('\\"staged\\": true', "ติดด่าน", "`approval/write_approval.py:77`", "same"), ("pending_id", "เลขคำขอ", "ของคุณเป็นเลขอื่น ใช้ในกล่องถัด ๆ ไป", "diff")]),
    K.win("เปิดไฟล์คำขอที่รออนุมัติ", "เห็นว่าคำขอเป็นไฟล์ธรรมดาบน D:", rf"type {DD}\pending\skills\*.json", "แสดงไฟล์คำขอทุกใบที่รออยู่", "`type` รับ `*.json` ได้ · ชื่อไฟล์คือเลขคำขอ · " + NOCH, raw("wa-pending.json").strip(), ["`The system cannot find the file specified.` = ไม่มีคำขอค้าง ดูผลของกล่องก่อนหน้า"], PEND, "อ่านไฟล์คำขอ",
          clip=True, gist="คำขอบอกครบว่าจะแก้อะไร จากอะไร เป็นอะไร", out_plain=["`id` = เลขคำขอ", "`operations` = รายการแก้ที่ Claude ส่งมา", "`origin` = ใครขอ: `assistant_tool` คือ Claude ในห้องที่คุณสั่ง"],
          read=[('"id": "a1e781d0"', "เลขคำขอ", "จดไว้ใช้อนุมัติ", "diff"), ('"new_string": "02-111-1111"', "ค่าใหม่ที่ขอ", "ตรงกับที่สั่งใน x3-edit.txt", "same")]),
    K.hermes("ดูคำขอด้วยคำสั่ง /skills pending", "รู้วิธีดูจาก Hermes เอง และเห็นเลขคำขอเดียวกับไฟล์", 'chat -q "/skills pending"', "เปิดแชตสั้น ๆ เพื่อรันคำสั่ง /skills pending แล้วออก", "`/skills ...` เป็นคำสั่งในแชต (slash command) · `chat -q \"...\"` = พิมพ์ข้อความเดียวแล้วจบ · Hermes จัดการเองโดย**ไม่เรียก Claude** · เปลี่ยนอะไร: มีห้องว่างเพิ่ม 1 ห้อง",
             _slash("wa-pending.out"), ["`No pending skills writes.` = ไม่มีคำขอค้าง"], PEND, "อ่านรายการคำขอ", "<code>handle_pending_subcommand()</code> <code>hermes_cli/write_approval_commands.py:35</code>", note="ตัดท้ายที่เป็นข้อมูลห้องออก",
             gist="มีคำขอค้าง 1 ใบ เลขตรงกับชื่อไฟล์", out_plain=["อยากเห็น diff: `chat -q \"/skills diff <เลขคำขอ>\"`", "ไม่อนุมัติ: `chat -q \"/skills reject <เลขคำขอ>\"`"], read=[("a1e781d0", "เลขคำขอ", "ตรงกับไฟล์ใน pending\\skills", "diff"), ("approve <id>", "ต้องใส่เลขหรือ all", "ใส่แค่ `/skills approve` จะได้แค่วิธีใช้", "same")]),
    K.hermes("อนุมัติคำขอ", "ให้การแก้มีผลจริง", 'chat -q "/skills approve all"', "อนุมัติคำขอแก้ skill ทุกใบที่ค้างอยู่", "`all` = ทุกใบ ใช้ได้เพราะเมื่อกี้มีใบเดียว ถ้ามีหลายใบให้ใส่เลขแทน · **ต้องมีเลขหรือ all เสมอ** · ไม่เรียก Claude · เปลี่ยนอะไร: SKILL.md ถูกแก้, ไฟล์คำขอหายไป, ledger เพิ่ม 1 แถว",
             _slash("wa-approve.out"), ["`Failed:` = SKILL.md ถูกแก้ไปแล้วจนหาเบอร์เดิมไม่เจอ"], NOTE, "แก้ SKILL.md จริง", "<code>_approve()</code> <code>hermes_cli/write_approval_commands.py:64</code>", note="ใน cloud อนุมัติด้วยเลข ผลเหมือนกัน",
             gist="อนุมัติแล้ว 1 ใบ", out_plain=["`Approved 1 skills write(s).` = เขียนจริงแล้ว"], read=[("Approved 1", "จำนวนที่อนุมัติ", "ต้องเป็น 1", "same")]),
    K.win("เปิด SKILL.md หลังอนุมัติ", "ยืนยันจากไฟล์จริงว่าเบอร์เปลี่ยน", f"type {NOTEP}", "แสดงไฟล์ skill", NOCH, o("note-after.md"), ["ยังเป็น 02-000-0000 = ยังไม่ได้อนุมัติ"], NOTE, "อ่านไฟล์", clip=True, gist="เบอร์เป็น 02-111-1111 แล้ว", out_plain=["มีแค่บรรทัดโทรที่เปลี่ยน"], read=[("02-111-1111", "ค่าใหม่", "มาจากคำขอที่อนุมัติ", "same")]),
    conf("ปิดด่านอนุมัติ คืนค่าเดิม", "กลับไปเป็นค่าเริ่มต้น", "config unset skills.write_approval", "ลบค่า write_approval", "อยากเปิดใช้จริงต่อก็ข้ามกล่องนี้ได้ · เปลี่ยนอะไร: 1 คีย์", "wa-unset.out", "`Config key not set` = คืนค่าไปแล้ว ไม่ใช่ปัญหา", "กลับเป็น false"),
    # ---------- ③ ledger + rollback
    K.short("เปิดสมุดจดการแก้ (ledger) ตัวจริง", "เห็นว่า Hermes จดการแก้ skill ไว้ยังไง", "tail -n 1 /opt/data/skills/.curator_ledger.jsonl", "แสดงแถวล่าสุดของ ledger", r"**ledger** (สมุดบัญชี) = ไฟล์ที่เพิ่มบรรทัดอย่างเดียว · 1 บรรทัดต่อ 1 การแก้ · บน D: คือ `hermes-data\skills\.curator_ledger.jsonl` · " + NOCH, o("ledger-raw.out"),
            ["`No such file` = ยังไม่เคยมีการแก้ผ่าน skill_manage"], LEDG, "อ่านแถวสุดท้าย", "<code>append_entry()</code> <code>tools/skill_ledger.py:298</code>",
            gist="จดว่าใครแก้อะไรเมื่อไร พร้อมลายนิ้วมือของไฟล์ก่อนและหลัง", out_plain=["`id` = เลขของการแก้ครั้งนี้ ใช้ย้อนกลับ", "`before` / `after` = path กับ sha256 (ลายนิ้วมือของเนื้อไฟล์) **ไม่ใช่เนื้อไฟล์** เนื้อเก่าเก็บแยกใน `hermes-data\\.curator_backups\\blobs`", "ถ้าคุณแก้ SKILL.md เองใน VS Code จะไม่มีแถวใน ledger"],
            read=[('"action": "patch"', "แก้บางส่วน", "ตรงกับคำขอที่อนุมัติ", "same"), ('"id"', "เลขสำหรับย้อนกลับ", "ใช้ในกล่องย้อนกลับ", "diff")]),
    K.hermes("ดู ledger ด้วยคำสั่ง hermes", "ได้เลข id ในรูปที่อ่านง่าย", "curator ledger", "แสดงรายการแก้ skill ล่าสุด", "`curator` = ผู้ดูแลตู้ skill · " + NOCH, o("ledger.out"), ["`ledger is empty` = ยังไม่มีการแก้"], LEDG, "อ่านทุกแถว", "<code>hermes_cli/curator.py:422</code>", note="ของคุณมีแถว create ของ thai-date จากบท 52 ด้วย",
             gist="แถวบนสุดคือการแก้ shop-note", out_plain=["ช่องแรก = id ให้คัดลอกไว้"], read=[("de284e498d60", "เลขของการแก้", "ตรงกับ `id` ในไฟล์ดิบ", "diff"), ("patch        shop-note", "การแก้เบอร์โทร", "", "same")]),
    K.hermes("ดูว่ามี snapshot ทั้งตู้ไหม", "แยกการย้อนกลับ 2 แบบให้ออก", "curator rollback --list", "แสดงรายการ snapshot (ภาพถ่ายทั้งตู้ skill)", "`rollback` **ไม่ใส่เลข** = ย้อนทั้งตู้จาก snapshot ล่าสุด · `rollback <id>` = ย้อนการแก้ครั้งเดียวจาก ledger · `--list` = ดูอย่างเดียว · " + NOCH, o("rb-list.out"),
             ["มีรายการ snapshot = เคยสั่ง `curator backup` หรือเคยเปิดการยุบรวม (consolidate) ถือว่าปกติ"], n("snap", r"hermes-data\skills\.curator_backups", "volume"), "หา snapshot", "<code>_cmd_rollback()</code> <code>hermes_cli/curator.py:547</code>",
             gist="ยังไม่มี snapshot ดังนั้นถ้าสั่ง rollback เฉย ๆ จะย้อนอะไรไม่ได้", out_plain=["จะย้อนการแก้ 1 ครั้ง ต้องใส่ id จาก ledger เสมอ"], read=[("No curator snapshots yet.", "ไม่มีภาพถ่ายทั้งตู้", "สร้างเองได้ด้วย `hermes curator backup`", "near")]),
    K.hermes("ย้อนการแก้ครั้งนั้นกลับ", "เอาเบอร์เดิมคืนโดยไม่กระทบ skill อื่น", "curator rollback <id> --yes", "คืนไฟล์ของการแก้ครั้งนั้นเป็นเนื้อเดิม", "**แทน `<id>` ด้วยเลขของคุณ** เช่น `de284e498d60` · `--yes` = ไม่ต้องถามยืนยัน เพราะ `-T` ไม่มีช่องให้ตอบ · ไม่เรียก Claude · เปลี่ยนอะไร: SKILL.md กลับเป็นเนื้อเดิม และ ledger เพิ่ม 2 แถว (`pre-rollback`, `rollback`)",
             o("rb.out"), ["`The syntax of the command is incorrect.` = ลืมแทน `<id>` เครื่องหมาย `<` เป็นของ CMD", "`no ledger entry` = เลขผิด ดูกล่อง ledger"], NOTE, "เขียนเนื้อเดิมกลับ", "<code>rollback_entry()</code> <code>tools/skill_ledger.py:569</code>",
             gist="คืนไฟล์ 1 ไฟล์ และจดสภาพก่อนย้อนไว้ให้ย้อนกลับมาได้อีก", out_plain=["`Rollback target` = การแก้ที่จะย้อน", "`Safety entry` = เลขสำหรับยกเลิกการย้อน"], read=[("1 file(s) restored", "คืนแล้ว", "", "same"), ("Safety entry", "ย้อนการย้อนได้", "ใช้ `rollback` กับเลขนี้", "diff")]),
    K.win("เปิด SKILL.md หลังย้อนกลับ", "ยืนยันจากไฟล์จริง", f"type {NOTEP}", "แสดงไฟล์ skill", NOCH, o("note-rb.md"), ["ยังเป็น 02-111-1111 = ย้อนผิดเลข"], NOTE, "อ่านไฟล์", clip=True, gist="เบอร์กลับเป็น 02-000-0000", out_plain=["ไฟล์เหมือนตอนที่คุณวางทุกตัวอักษร"], read=[("02-000-0000", "ค่าเดิม", "มาจาก `before` ใน ledger", "same")]),
    # ---------- ④ curator
    usage_box("ดูประวัติการใช้ก่อนให้ curator ดูแล", "เห็นช่องที่ curator ใช้ตัดสินใจ", "usage-before.out", ["`created_by: null` = คุณเขียนเอง curator ไม่แตะ", "`last_*_at` = ครั้งล่าสุดที่แก้ ใช้ หรือเปิดอ่าน"], [('"created_by": null', "ไม่มีเจ้าของ", "ถ้าสั่งให้ Claude สร้างในแชตจะเป็น `learn` ซึ่ง curator ก็ไม่แตะเหมือนกัน", "same"), ('"last_patched_at"', "แก้ล่าสุดเมื่อไร", "มาจากการอนุมัติเมื่อกี้", "diff")], "ยังไม่มีใครดูแล skill นี้"),
    K.hermes("มอบ skill ให้ curator ดูแล (adopt)", "ให้ curator เก็บกวาด skill ที่คนสร้างได้", "curator adopt shop-note", "บอกว่า shop-note ให้ curator ดูแลได้", "ใช้กับ skill ที่ `created_by` เป็น `learn` หรือ `null` · skill ติดเครื่อง, จาก hub และจากตู้กลาง adopt ไม่ได้ · ไม่เรียก Claude · เปลี่ยนอะไร: `created_by` ใน .usage.json", o("adopt.out"), ["`not found` = พิมพ์ชื่อผิด"], USE, "เปลี่ยน created_by", "<code>adopt_skill()</code> <code>tools/skill_usage.py:321</code>", clip=False),
    usage_box("ดูแถวเดิมหลัง adopt", "เห็นว่า adopt เปลี่ยนแค่ช่องเดียว", "usage-after.out", ["เปลี่ยนช่องเดียวคือ `created_by`", "วันที่ไม่ถูกตั้งใหม่ จึงนับจากครั้งที่ใช้ล่าสุดจริง"], [('"created_by": "agent"', "curator ดูแลแล้ว", "`apply_automatic_transitions()` `agent/curator.py:210` ดูเฉพาะค่านี้", "same")], "created_by เปลี่ยนเป็น agent"),
    K.box("แก้วันที่ให้เหมือนไม่ได้ใช้มานาน", "รอ 30 วันจริงไม่ไหว จึงแก้วันที่ในไฟล์แทน กติกาที่ใช้ตัดสินยังเป็นของจริง", rf"code {SKILLS}\.usage.json", "เปิดไฟล์ประวัติการใช้ใน VS Code",
          'ใน VS Code กด Ctrl+F หา `"shop-note"` แล้วแก้**เฉพาะในก้อนนี้**: ทุกช่องที่ชื่อขึ้นต้นด้วย `last_` ลงท้ายด้วย `_at` และไม่ใช่ `null` ให้เปลี่ยนค่าเป็น `"2026-01-01T00:00:00+00:00"` แล้ว Ctrl+S · ไม่แสดงทั้งไฟล์เพราะไฟล์ของคุณมี skill อื่นอยู่ด้วย **ห้ามวางทับทั้งไฟล์** · เปลี่ยนอะไร: วันที่ของ shop-note',
          "ก้อน shop-note หลังแก้ (เทียบกับกล่องก่อนหน้า ต่างกันที่ `last_patched_at`) · " + UNT, o("usage-old.out"),
          ["ลืมเครื่องหมายคำพูดหรือ `,` = ไฟล์ JSON เสีย VS Code จะขีดแดง กด Ctrl+Z แล้วแก้ใหม่", "undo: Ctrl+Z จนกลับเป็นค่าเดิม แล้ว Ctrl+S"], [CMD, CODE, USE], [("cmd", "code", "เปิดไฟล์", "", "คำสั่ง", rf"code {SKILLS}\.usage.json"), ("code", "use", "แก้วันที่แล้ว Save", "เปลี่ยนเฉพาะก้อน shop-note", "ก่อน → หลัง", '"last_patched_at": "2026-12-22..."\n"last_patched_at": "2026-01-01T00:00:00+00:00"')]),
    K.hermes("ให้ curator ซ้อมก่อน (dry-run)", "ดูว่าจะเกิดอะไรโดยยังไม่ทำจริง", "curator run --dry-run", "ซ้อมเก็บกวาดโดยไม่แตะ skill", "`--dry-run` = รายงานอย่างเดียว (skill ไม่เปลี่ยน มีแค่ไฟล์รายงานของ curator เพิ่ม) · การยุบรวม skill (consolidate) ที่ใช้ Claude ปิดอยู่เป็นค่าเริ่มต้น จึงไม่เสีย token · " + NOCH, o("cur-dry.out"), ["`candidate` มากกว่า 1 = คุณมี skill อื่นที่ curator ดูแลอยู่ ดูชื่อด้วย `curator usage`"], USE, "นับ skill ที่ดูแล", "<code>_cmd_run()</code> <code>hermes_cli/curator.py:148</code>",
             gist="มี skill ในความดูแล 1 ตัว ยังไม่มีอะไรเปลี่ยน", out_plain=["`llm: skipped` = ไม่เรียก Claude", "**dry-run บอกแค่จำนวน ไม่บอกว่าตัวไหนจะถูกเก็บ**"], read=[("1 candidate skill(s)", "จำนวนที่จะตรวจ", "", "near"), ("llm: skipped", "ไม่เสีย token", "`curator.consolidate: false` `hermes_cli/config_defaults.py:1453`", "same")]),
    K.hermes("ให้ curator เก็บกวาดจริง", "เห็นกติกา 30 วันทำงาน", "curator run", "เก็บกวาด skill ที่ไม่ได้ใช้นาน", "ปกติทำเองทุก 7 วันตอนที่ Hermes ว่าง · ไม่ใช้ 14 วัน = `stale` (แค่ติดป้าย) · 30 วัน = ย้ายเข้า `.archive` · ไม่เรียก Claude · เปลี่ยนอะไร: ย้ายโฟลเดอร์ shop-note", o("cur-run.out"), ["`archived=0` = แก้วันที่ไม่ครบทุกช่อง `last_..._at` หรือยังไม่ได้ Save", "`stale=1` = วันที่ที่ใส่ใหม่ไม่เก่าพอ"], ARCH, "ย้ายเข้า .archive", "<code>apply_automatic_transitions()</code> <code>agent/curator.py:210</code>",
             gist="ย้าย 1 ตัวเข้ากรุ ไม่ได้ลบ", out_plain=["`checked` = ตรวจกี่ตัว · `archived` = ย้ายเข้ากรุกี่ตัว"], read=[("archived=1", "ย้าย shop-note แล้ว", "เกิน 30 วัน (`hermes_cli/config_defaults.py:1450`)", "same")]),
    K.win("เปิดดูกรุ .archive", "ยืนยันว่าไฟล์ยังอยู่", rf"dir /b {SKILLS}\.archive", "แสดงชื่อ skill ในกรุ", "`/b` = แสดงแค่ชื่อ · " + NOCH, o("archive-dir.out"), ["`File Not Found` = ยังไม่มีอะไรถูกเก็บ"], ARCH, "แสดงรายชื่อ", clip=True, gist="shop-note อยู่ในกรุครบทั้งโฟลเดอร์", out_plain=["คำสั่ง `hermes curator list-archived` ให้ผลเดียวกัน"], read=[("shop-note", "ถูกย้าย ไม่ได้ถูกลบ", "`archive_skill()` `tools/skill_usage.py:649`", "same")]),
    K.hermes("เอา skill ออกจากกรุ (restore)", "กู้คืนได้ด้วยคำสั่งเดียว", "curator restore shop-note", "ย้าย shop-note กลับมาที่ตู้ skill", "ไม่เรียก Claude · เปลี่ยนอะไร: ย้ายโฟลเดอร์กลับ", o("restore.out"), ["`not found` = ชื่อผิดหรือไม่ได้อยู่ในกรุ"], ARCH, "ย้ายกลับ", "<code>restore_skill()</code> <code>tools/skill_usage.py:679</code>",
             gist="กลับมาแล้ว แต่อยู่ที่ skills\\shop-note ไม่ใช่ skills\\lab52\\shop-note", out_plain=["ดู path ในผล: **หมวดเดิม (lab52) หายไป** ถ้าอยากได้หมวดคืนต้องย้ายโฟลเดอร์เอง"], read=[("/opt/data/skills/shop-note", "ที่อยู่ใหม่", "ไม่มี lab52 คั่น", "same")]),
    # ---------- ⑤ ตรวจและเก็บกวาด
    K.short("ตรวจ agent.log ของชุดเสริม", "ยืนยันว่ามีแค่ 3 คำถามที่เรียก Claude", "grep -F -e 'tool skill_manage' -e 'API call #' /opt/data/logs/agent.log | tail -n 6", "แสดงบรรทัดที่เรียก Claude และบรรทัดที่แก้ skill",
            "`-e '...'` = คำที่หา ใส่ได้หลายคำ · " + NOCH, o("ag.out"), ["มีบรรทัดเก่าปน = ดูเวลาหน้าบรรทัด (UTC)"], AGLOG, "อ่านบรรทัดท้าย", "", gist="ถาม 2 ครั้ง และแก้ skill 1 ครั้ง (2 รอบ) รวม 4 บรรทัด API call",
            out_plain=["คำสั่ง `/skills ...` และ `curator ...` ไม่มีบรรทัด API call เลย = ไม่เสีย token"], read=[("tool skill_manage completed", "คำขอแก้ถึงด่าน", "`agent/tool_executor.py:1134`", "same"), ("API call #2", "รอบที่ Claude สรุปผล", "", "near")]),
    K.short("ตรวจ errors.log ของชุดเสริม", "แน่ใจว่าไม่มีอะไรพังเงียบ ๆ", "grep -F ERROR /opt/data/logs/errors.log | tail -n 3", "แสดงบรรทัด ERROR ล่าสุด", "ไม่มีผล = ไม่มี ERROR · " + NOCH, "(ไม่มีบรรทัด = ไม่มี ERROR)", ["มีบรรทัดวันที่เก่า = มาจากบทก่อน ข้ามได้"], ERRLOG, "ค้น ERROR", "", gist="ไม่มี ERROR", out_plain=["ใน cloud ไม่มีบรรทัด ERROR"], read=[("ไม่มี ERROR", "ปกติ", "", "near")]),
    K.box("เก็บตัวเลข token ของชุดเสริม", "มีหลักฐานเป็นไฟล์", "docker compose exec -T hermes sh -c \"grep -F 'API call #' /opt/data/logs/agent.log | tail -n 4\" > " + K.res + r"\tokens-extra.md", "เก็บ 4 บรรทัด API call ลงไฟล์", "`>` อยู่นอกคำพูด จึงเป็นของ CMD: เขียนไฟล์บน D: · เปลี่ยนอะไร: มีไฟล์ `tokens-extra.md`", UNT, "(ไม่มีข้อความ = สำเร็จ)",
          ["Claude ใช้มากกว่า 4 รอบ = เพิ่มเลขหลัง `-n`"], [CMD, CLI, AGLOG, K.resn], [("cmd", "cli", "พิมพ์คำสั่ง", "", "คำสั่ง", "sh -c \"grep ... | tail -n 4\""), ("cli", "aglog", "อ่านบรรทัด API call", "", "log", API.split("\n")[0]), ("cmd", "resn", "เขียนลงไฟล์ (>)", "", "ไฟล์", "tokens-extra.md")]),
    K.win("ลบ skill shop-note", "ไม่ให้ข้อมูลร้านสมมติค้างในดัชนี", rf"rmdir /s /q {SKILLS}\shop-note", "ลบโฟลเดอร์ shop-note", "`/s` = ลบทั้งข้างใน · `/q` = ไม่ถาม · **ดูชื่อโฟลเดอร์ให้ตรงก่อนกด Enter** ลบแล้วกู้ไม่ได้ · แถวใน .usage.json ค้างได้ไม่มีผล · เปลี่ยนอะไร: skill หายไป", "(ไม่มีข้อความ = สำเร็จ)", [rf"`The system cannot find the file specified.` = ยังไม่ได้ restore หรืออยู่ที่ `{SKILLS}\lab52\shop-note`"], n("sn", SKILLS + r"\shop-note", "volume"), "ลบโฟลเดอร์"),
    K.win("ลบตู้กลางจำลอง", "ปิดท้ายอย่างสะอาด", rf"rmdir /s /q {SHARED}", "ลบโฟลเดอร์ shared", "เหมือนกล่องก่อน · เปลี่ยนอะไร: closing-line หายไป", "(ไม่มีข้อความ = สำเร็จ)", ["`The system cannot find the file specified.` = ลบไปแล้ว"], n("sh", SHARED, "volume"), "ลบโฟลเดอร์"),
    K.short("ยืนยันว่าคืนค่า config ครบ", "3 คีย์กลับเป็นค่าเริ่มต้น", "hermes config get skills.auto_load; hermes config get skills.external_dirs; hermes config get skills.write_approval", "พิมพ์ค่าปัจจุบันของ 3 คีย์", "`;` = รันต่อกันทีละคำสั่งใน container · " + NOCH, o("conf-final.out"), ["ไม่ใช่ค่านี้ = รันกล่อง `config unset` ของคีย์นั้นอีกครั้ง"], CONF, "อ่าน 3 คีย์", "", gist="ว่าง, ว่าง, false = ค่าเริ่มต้น", out_plain=["ลำดับ: auto_load, external_dirs, write_approval", "`⚠ install out of sync` ขึ้นมาด้วยได้ ข้ามได้ (บท 18)"], read=[("false", "ด่านปิด", "ถ้าตั้งใจเปิดใช้ต่อจะเป็น true", "near")]),
    K.code("วางแบบให้คะแนน score-extra.md", K.res + r"\score-extra.md", SCORE, "ให้คะแนนชุดเสริมด้วยเฉลยที่เขียนไว้ก่อน", "เปิดไฟล์ใหม่ score-extra.md เพื่อวางแบบให้คะแนน", ["A = auto_load และตู้กลาง, W = ด่านอนุมัติ, R = ledger, C = curator, Z = คืนค่า", "ช่องท้ายไว้จดกล่องที่ผลต่างจากบท"], lang="markdown"),
    K.win("รวมผลชุดเสริมแปะกลับ", "ส่งผลชุดเสริมในข้อความเดียว", rf"type {K.res}\tokens-extra.md {K.res}\score-extra.md", "แสดง 2 ไฟล์ต่อกันบนจอ", NOCH, "\n".join(SCORE.split("\n")[:9]) + "\n...", ["`The system cannot find the file specified.` = ยังไม่ได้สร้างไฟล์นั้น"], K.resn, "อ่าน 2 ไฟล์", note="ส่งพร้อมผลของบทอื่นได้", clip=True,
          gist="2 ไฟล์นี้คือผลทั้งชุดเสริม", out_plain=["`tokens-extra.md` = บรรทัด log จริง", "`score-extra.md` = เฉลยที่ติ๊กแล้ว"], read=[("A1", "ข้อแรกของเฉลย", "ติ๊กตามผลจริง", "same")]),
]
finalize(BX)
BX[-1]["clip_text"] = "📋 แปะ 2 ไฟล์นี้กลับมาในข้อความเดียว"

EXTRA_AFTER = lambda k: [("tips", "6.4 เกร็ดน่ารู้: 4 เรื่องที่ได้ลองในชุดเสริม",
    "    <p>ทุกข้อตรวจกับโค้ดที่ปักหมุดแล้ว · ช่อง \"ระวัง\" คือจุดที่โค้ดหรือผลจริงละเอียดกว่าที่คิดไว้ตอนแรก</p>\n" + table(("เรื่อง", "ทำอะไรได้", "ระวัง", "ลองที่กล่อง", "โค้ด"), [
        ("<code>skills.auto_load</code>", "โหลดเนื้อเต็มของ skill ที่ห้ามพลาดตั้งแต่ต้นทุกห้อง", "จ่ายเพิ่มทุก turn · ห้องที่เปิดอยู่แล้วไม่เปลี่ยน · พิมพ์ชื่อผิดมีแค่คำเตือนใน log", f"{k('โหลด skill เต็ม')}-{k('เทียบราคา')}", cref("agent/system_prompt.py", 332, "def _auto_load_parts")),
        ("<code>skills.external_dirs</code>", "Hermes หลายตัวใช้ตู้ skill กลางชุดเดียวกัน", "ต้องเป็น path ใน container และ mount ไว้แล้ว · path ผิดถูกข้ามเงียบ ๆ · curator ไม่แตะตู้กลาง แต่ Claude ที่คุณสั่งแก้ในแชตจะแก้ไฟล์ในตู้กลางได้ไหม: ยังไม่ยืนยัน", f"{k('ให้ Hermes เห็นตู้')}-{k('ดูว่า skill มาจาก')}", cref("agent/skill_utils.py", 340, "def get_external_skills_dirs")),
        ("<code>skills.write_approval</code>", "คนอนุมัติก่อน skill เปลี่ยนจริง", "ต้องใส่เลขคำขอหรือ <code>all</code> · คุมแค่ <code>skill_manage</code> ถ้า Claude แก้ไฟล์ด้วย <code>write_file</code> จะไม่ติดด่าน", f"{k('เปิดด่าน')}-{k('ปิดด่าน')}", cref("approval/write_approval.py", 204, "def evaluate_gate")),
        ("ledger + rollback", "ย้อนการแก้ทีละครั้ง", "<b>ต้องใส่ id จาก <code>curator ledger</code></b> · <code>curator rollback</code> เฉย ๆ คือย้อนทั้งตู้จาก snapshot ซึ่งปกติยังไม่มี · แก้มือใน VS Code ไม่ถูกจด", f"{k('เปิดสมุดจด')}-{k('เปิด SKILL.md หลังย้อน')}", cref("tools/skill_ledger.py", 569, "def rollback_entry")),
        ("curator 14 / 30 วัน", "เก็บ skill ที่ไม่ใช้เข้ากรุ ไม่ลบ", "ดูแลเฉพาะ <code>created_by: agent</code> หรือที่ adopt แล้ว · ข้าม skill ที่ pin ไว้หรือที่งาน cron ใช้อยู่ · restore แล้วหมวดเดิมหาย", f"{k('ดูประวัติการใช้')}-{k('เอา skill ออก')}", cref("agent/curator.py", 210, "def apply_automatic_transitions")),
    ]) + "\n    <p><b>สิ่งที่ลองจริงไม่ได้:</b> (1) รอ 14 หรือ 30 วันให้ skill เก่าเอง: ใช้การแก้วันที่ใน <code>.usage.json</code> แทน กติกาที่ตัดสินเป็นตัวเดียวกัน · (2) รอบอัตโนมัติทุก 7 วันตอน Hermes ว่าง: ใช้ <code>curator run</code> สั่งเอง · "
    "(3) Hermes หลายเครื่องแชร์ตู้เดียวกัน: ในบทนี้มีเครื่องเดียว จึงเห็นแค่ว่าอ่านตู้นอก <code>skills\\</code> ได้</p>")]
