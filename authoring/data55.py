# data55.py: เนื้อหาบท 55 profiles (phase 5 บทที่ 6)
# ทดสอบคำสั่งใน cloud 2026-12-23 (cloud-test/run55.sh) กับ image v0.23.6 + mock server แทน Claude (cloud ไม่มี API key จริง)
# token และคำตอบเป็นของ mock · โฟลเดอร์ profile, ความจำ, cron, export และ log เป็นของจริง
import json
import re

from labkit import *  # noqa
from sum55 import SUMMARY  # noqa

NN, SLUG, TITLE = "55", "55-profiles", "profiles"
PHASE_TXT = "Phase 5: State · บทที่ 6"
ANATOMY, ANATOMY_CURRENT = ["config"], "config"
SHELLS_MD = "[CMD] (Hermes ทำงานใน container ผ่าน `docker compose exec`) · [Container] ไม่ต้องเข้า"
ISN = PRN = BR = ""


def setup(isn, prn, br):
    global ISN, PRN, BR
    ISN, PRN, BR = isn, prn, br


K = Lab("55", "2026-12-23")
o, raw = K.out, K.raw
SOUL, P1, P2, P3, NOTE, PING, SCORE = (raw(f) for f in ("SOUL.md", "p1-remember.txt", "p2-ask.txt", "p3-peek.txt", "owner-note.txt", "lab55_ping.py", "score.md"))
A1, A2, A3, A4 = (K.jsonl(f + ".jsonl", 560) for f in ("a1-remember", "a2-barista", "a3-default", "a4-peek"))
RESLINE = {f: next(l for l in raw(f + ".jsonl").splitlines() if '"exit_code"' in l) for f in ("a1-remember", "a2-barista", "a3-default", "a4-peek")}
FINDSTR = lambda *fs: "\n".join(f"{K.res}\\{f}.jsonl:{RESLINE[f]}" for f in fs)
BA, TW = "lab55-barista", "lab55-twin"
PB, PT = DD + "\\profiles\\" + BA, DD + "\\profiles\\" + TW
NOP = "`Profile '...' does not exist` = พิมพ์ชื่อผิด ดูชื่อจริงด้วย `docker compose exec -T hermes hermes profile list`"

OVR = n("ovr", "_apply_profile_override() (hermes_cli/main.py)", "container", "พนักงานต้อนรับ: ดูบัตรแล้วพาไปบ้านของคนนั้น")
HOMED = n("homed", r"hermes-data\ (บ้านของ default)", "volume")
HOMEB = n("homeb", r"hermes-data\profiles\lab55-barista\ (บ้านของมะลิ)", "volume", "ตู้ล็อกเกอร์ของพนักงานแต่ละคน")
HOMET = n("homet", r"hermes-data\profiles\lab55-twin\ (บ้านของฝาแฝด)", "volume")
MEMB = n("memb", r"profiles\lab55-barista\memories\MEMORY.md", "volume")
MEMD = n("memd", r"hermes-data\memories\ (ของ default)", "volume")
SOULB = n("soulb", r"profiles\lab55-barista\SOUL.md", "volume")
ACT = n("act", r"hermes-data\active_profile", "volume", "ป้ายหน้าเคาน์เตอร์ว่าวันนี้ใครรับสายหลัก")
JOBB = n("jobb", r"profiles\lab55-barista\cron\jobs.json", "volume")
ONOTE = n("onote", r"hermes-data\workspace\owner-note.txt", "volume")
TARF = n("tarf", r"results\barista.tar.gz", "volume")
MUX = n("mux", "gateway ตัวเดียว ดูแลทุก profile (multiplex)", "container", "ผู้จัดการคนเดียวดูแลพนักงานทุกคน")

_A1, _A2, _A3, _A4 = "สอนมะลิให้จำ", "ถามมะลิในห้องใหม่", "ถาม default ด้วยคำถามเดียวกัน", "ให้มะลิอ่านไฟล์ของ default"


def pchat(title, purpose, prompt, content, outfile, plain, explain, code, errors, mid, **kw):
    """K.chat แบบเลือก profile: hermes -p lab55-barista chat ..."""
    b = K.chat(title, purpose, prompt, content, outfile, plain, explain, code, errors, mid, **kw)
    s = json.dumps(b, ensure_ascii=False).replace("hermes chat ", f"hermes -p {BA} chat ")
    return json.loads(s) if "variant" not in kw else {**json.loads(s), "variant": kw["variant"]}


_pick = (OVR, "hc", "ovr", "อ่าน -p แล้วชี้บ้านไปที่ profiles\\lab55-barista", "<code>_apply_profile_override()</code> <code>hermes_cli/main.py:431</code>", "HERMES_HOME", "/opt/data/profiles/lab55-barista")
_soul = (SOULB, "gw", "soulb", "อ่านตัวตนและความจำจากบ้านของมะลิ", "<code>get_memory_dir()</code> <code>tools/memory_tool.py:38</code>", "ไฟล์", "SOUL.md + memories/MEMORY.md")


def typ(title, purpose, cmd, plain, code, node, errors, gist, out_plain, read, explain="", **kw):
    return K.win(title, purpose, cmd, plain, (explain + " · " if explain else "") + "`type` = พิมพ์ไฟล์ขึ้นจอ (บท 01) · " + NOCH, code, errors, node, "อ่านไฟล์บน D:", "", note=CLOUD, clip=True, gist=gist, out_plain=out_plain, read=read, **kw)


B = K.start() + [
    K.mkdir(K.res, "ที่เก็บผลทดลองของบทนี้", r"ทุกแชตของบทนี้จะเก็บลง `lab55\results`"),
    K.hermes("ดูว่าตอนนี้มี Hermes กี่ตัว", "รู้สภาพก่อนเริ่ม จะได้เทียบตอนเก็บกวาด", "profile list", "แสดง Hermes ทุกตัวที่อยู่ในเครื่องนี้", "`profile list` = รายชื่อ profile (`list_profiles()` `hermes_cli/profiles.py:997`) · " + NOCH, o("55-list0.out"),
             [r"มีชื่ออื่นอยู่แล้ว = คุณเคยสร้างไว้ก่อน ข้ามได้ แต่อย่าลบตอนเก็บกวาด"], HOMED, "ค้นโฟลเดอร์ profiles", "", gist="มีแค่ตัวหลักชื่อ default ซึ่งคือ Hermes ที่คุณใช้มาตลอด",
             out_plain=["`◆` = ตัวที่คำสั่งจะไปหาเมื่อไม่ระบุชื่อ", "`Gateway` = running แปลว่ามีคนดูแลอยู่", "`Alias` = ชื่อคำสั่งลัดใน container"], read=[("◆default", "บ้านของ default คือ `hermes-data` ทั้งโฟลเดอร์", "", "same"), ("running", "gateway ทำงานอยู่", "", "same")]),
    K.hermes("สร้าง Hermes ตัวที่สอง", "มีผู้ช่วยร้านกาแฟแยกจากตัวหลัก", f'profile create {BA} --description "coffee shop helper"', "สร้าง profile ใหม่ชื่อ lab55-barista พร้อมคำอธิบายหน้าที่",
             "ชื่อใช้ได้แค่ a-z, 0-9, `-`, `_` ตัวเล็กทั้งหมด (`hermes_constants.py:415`) · `create_profile()` `hermes_cli/profiles.py:1340` · ไม่เรียก Claude · เปลี่ยนอะไร: มีโฟลเดอร์ `profiles\\lab55-barista` และ API key ถูกคัดลอกมาจาก default", o("55-create.out"),
             ["`already exists` = สร้างไปแล้ว ทำกล่องต่อไปได้", "`could not install (live catalog)` = คำเตือนใน cloud ที่ออกเน็ตไม่ได้ ข้ามได้", f"undo: `docker compose exec -T hermes hermes profile delete {BA} --yes`"], HOMEB, "สร้างบ้านใหม่", "<code>_bootstrap_profile_dir()</code> <code>hermes_cli/profiles.py:1310</code>",
             gist="ได้ Hermes อีกตัวใน container เดิม ไม่ต้องเปิด container ใหม่ และไม่ต้อง restart", out_plain=["`created at` = บ้านของตัวใหม่ (path ฝั่ง container)", "`44 bundled skills` = skill ที่มากับ image ถูกคัดลอกมาให้", "`Copied API keys` = ใช้ key เดียวกับ default จึงคิดเงินบัญชีเดียวกัน (ค่าโมเดลก็ตามมาด้วย `hermes_cli/profiles.py:743`)", "`served now by the running ... gateway` = gateway ตัวเดิมรับดูแลตัวใหม่ทันที"],
             read=[("/opt/data/profiles/lab55-barista", "คือ `hermes-data\\profiles\\lab55-barista` บน D:", "bind mount บท 13", "same"), ("Copied API keys from 'default'", "มี .env ของตัวเอง แต่ค่าเหมือนกัน", "ห้ามเปิดไฟล์นี้โชว์ใคร", "same"), ("served now by the running multiplexed gateway", "ไม่ต้อง restart", "`hermes_cli/gateway_multiplex_served.py:109`", "near")]),
    K.win("เปิดดูบ้านของตัวใหม่", "เห็นว่ามีครบเหมือนบ้านหลัก", rf"dir /b /a {PB}", "แสดงชื่อไฟล์และโฟลเดอร์ในบ้านของ lab55-barista", "`dir` = ดูโฟลเดอร์ (บท 01) · `/b` = แค่ชื่อ · `/a` = รวมไฟล์ซ่อน · " + NOCH, o("55-dir.out"), ["`File Not Found` = ชื่อโฟลเดอร์ผิด หรือกล่องก่อนหน้ายังไม่สำเร็จ"], HOMEB, "อ่านรายชื่อ", "", note=CLOUD + " · ลำดับและไฟล์ย่อยของคุณต่างได้ เช่นไม่มี `-shm` กับ `-wal` (บท 50)", clip=True,
          gist="profile 1 ตัว = โฟลเดอร์ 1 โฟลเดอร์ที่หน้าตาเหมือน hermes-data", out_plain=["`config.yaml`, `.env`, `SOUL.md` = การตั้งค่าและตัวตน", "`memories`, `state.db`, `skills`, `cron`, `logs` = ของที่เรียนในบท 25 และ 50-53 แต่เป็นชุดแยก", "`profile.yaml` = คำอธิบายที่ใส่ใน `--description`"],
          read=[("SOUL.md", "ตัวตนของมะลิ", "", "same"), ("memories", "ความจำแยก", "", "same"), ("state.db", "ประวัติแชตแยก", "", "same"), ("cron", "สมุดนัดแยก", "", "same")]),
    K.win("ดูว่า default เปลี่ยนอะไรไหม", "รู้ผลข้างเคียงของการมีตัวที่สอง", rf"findstr multiplex_profiles {DD}\config.yaml", "ค้นบรรทัด multiplex_profiles ใน config.yaml ของ default", "`findstr` = ค้นข้อความในไฟล์ (บท 25) · " + NOCH, o("55-mux.out"), ["ไม่มีบรรทัด = รอ 10 วินาทีแล้วลองใหม่ ถ้ายังไม่มี จดลง diff.md"], CFG, "ค้นบรรทัด", "", note=CLOUD, clip=True,
          gist="Hermes เปิดโหมดให้ gateway ตัวเดียวดูแลทุก profile ให้เอง", out_plain=["multiplex = รวมหลายสายไว้ในสายเดียว", "เขียนโดย `persist_resolved_default()` `hermes_cli/gateway_multiplex_mode.py:195` และจะยังอยู่แม้ลบ profile แล้ว ไม่มีผลเสีย"], read=[("multiplex_profiles: true", "1 gateway ดูแลหลายตัว", "`hermes_cli/profiles.py:1098`", "same")]),
    K.code("วางตัวตนของมะลิ SOUL.md", PB + r"\SOUL.md", SOUL, "ให้ตัวใหม่มีบุคลิกและกติกาของตัวเอง", "เปิดไฟล์ SOUL.md ในบ้านของมะลิ เพื่อวางตัวตนใหม่", ["มีเนื้อหาเดิมอยู่ ให้ลบทิ้งแล้ววางทับทั้งไฟล์", "☕ ท้ายคำตอบ = เครื่องหมายไว้ดูว่าใครเป็นคนตอบ", "ตรวจ path ให้มี `profiles\\lab55-barista` ถ้าไม่มีคือกำลังแก้ตัวตนของ default"], lang="markdown",
           lines=[("1", 'คุณคือผู้ช่วยร้านกาแฟ ...', "ตัวตน ใส่ไว้ต้น system prompt (บท 34)", "ทุกห้องใหม่ของ profile นี้อ่านไฟล์นี้"), ("5", "ปิดท้ายทุกคำตอบด้วย ☕", "จุดสังเกตในการทดลอง", "")]),
    K.code("วางคำสั่ง p1-remember.txt", K.dir + r"\p1-remember.txt", P1, "สั่งให้มะลิจำเรื่องของร้าน", "เปิดไฟล์ใหม่ p1-remember.txt เพื่อวางคำสั่งให้จำ", ["ข้อมูลร้านเป็นเรื่องสมมติ"], lang="text"),
    K.code("วางคำถาม p2-ask.txt", K.dir + r"\p2-ask.txt", P2, "ใช้คำถามเดียวกันถามสองตัว", "เปิดไฟล์ใหม่ p2-ask.txt เพื่อวางคำถาม", ["ห้ามใช้ tool และห้ามค้นไฟล์ เพื่อวัดเฉพาะความจำ"], lang="text"),
    pchat(_A1, "สร้างความจำที่มีเฉพาะในบ้านของมะลิ", "p1-remember.txt", P1, "a1-remember.jsonl", "ส่งคำสั่งให้มะลิจำ แล้วเก็บบันทึกลง a1-remember.jsonl", f"`-p {BA}` วางหน้า `chat` = คำสั่งนี้ไปหามะลิ · ที่เหลือเหมือนบท 49-54 · **เรียก Claude ครั้งที่ 1** · เปลี่ยนอะไร: MEMORY.md ของมะลิ และห้องใหม่ 1 ห้อง", A1,
          ["ไฟล์ว่าง = ดูข้อความบนจอ มักเป็น API key (บท 21)", f"`unsafe_control_permissions` = สิทธิ์โฟลเดอร์กว้างไป รัน `docker compose exec -T -u hermes hermes chmod go-w /opt/data/profiles/{BA}` แล้วลองใหม่", "ไม่มีบรรทัด `\"name\": \"memory\"` = Claude ไม่ได้บันทึก ให้รันกล่องนี้ซ้ำ", NOP], [_pick, _soul, (MEMB, "gw", "memb", "tool memory เขียนลงบ้านของมะลิ", "<code>get_memory_dir()</code> <code>tools/memory_tool.py:38</code>", "ไฟล์", "ร้านสั่งนมจากฟาร์มฟ้า ทุกวันจันทร์")],
          gist="มะลิใช้ tool memory จดลงความจำของตัวเอง", out_plain=["`tool_use` ชื่อ `memory` = สั่งจด (บท 51)", "`Entry added.` = จดสำเร็จ", "☕ = SOUL.md ของมะลิทำงาน"],
          read=[('"name": "memory"', "ใช้ tool ความจำ", "", "same"), ("Entry added.", "จดแล้ว", "", "near"), ("☕", "ตัวตนของมะลิ ไม่ใช่ default", "", "same")]),
    typ("ดูไฟล์ความจำของทั้งสองตัว", "เห็นกับตาว่าจดไว้ที่บ้านไหน", rf"type {DD}\memories\*.md {PB}\memories\*.md", "แสดงไฟล์ความจำของ default แล้วต่อด้วยของมะลิ", o("55-mem.out"), MEMB,
        ["`cannot find the file` ของมะลิ = a1 ยังไม่ได้บันทึก", "ภาษาไทยเพี้ยน = รัน `chcp 65001`"], "เรื่องฟาร์มฟ้าอยู่ในบ้านของมะลิเท่านั้น", ["บรรทัดที่เป็น path = ชื่อไฟล์ที่กำลังพิมพ์", "ส่วนบน = ของ default (ของคุณคือสิ่งที่จำไว้ตั้งแต่บท 51)", "ส่วนล่าง = ของมะลิ"],
        [(r"profiles\lab55-barista\memories\MEMORY.md", "ไฟล์ของมะลิ", "`tools/memory_tool.py:38`", "same"), ("ร้านสั่งนมจากฟาร์มฟ้า", "สิ่งที่เพิ่งสอน", "ต้องไม่อยู่ในไฟล์ของ default", "near")], explain="`*.md` = ทุกไฟล์ที่ลงท้าย .md"),
    pchat(_A2, "พิสูจน์ว่ามะลิจำข้ามห้องได้", "p2-ask.txt", P2, "a2-barista.jsonl", "ถามมะลิว่าสั่งนมจากไหน แล้วเก็บบันทึกลง a2-barista.jsonl", "ห้องใหม่ ไม่เห็นข้อความของ a1 จึงต้องตอบจาก MEMORY.md · **เรียก Claude ครั้งที่ 2** · เปลี่ยนอะไร: ห้องใหม่ 1 ห้อง", A2,
          ["ตอบไม่ทราบ = กลับไปดูไฟล์ความจำว่ามีประโยคนั้นไหม"], [_pick, _soul], gist="มะลิตอบได้ เพราะความจำถูกใส่มากับ prompt ตั้งแต่ต้น", out_plain=["ไม่มี `tool_use` = ไม่ได้ค้นอะไร ตอบจาก prompt ล้วน"], read=[("ฟาร์มฟ้า ทุกวันจันทร์", "จำได้", "ถ้อยคำต่างได้", "near"), ("☕", "มะลิเป็นคนตอบ", "", "same")]),
    K.chat(_A3, "เทียบคำถามเดียวกัน ต่างแค่ไม่ใส่ -p", "p2-ask.txt", P2, "a3-default.jsonl", "ถาม default ด้วยคำถามเดิม แล้วเก็บบันทึกลง a3-default.jsonl", "ไม่มี `-p` = ไปหา default · **เรียก Claude ครั้งที่ 3** · เปลี่ยนอะไร: ห้องใหม่ในบ้านของ default 1 ห้อง", A3,
           ["ตอบฟาร์มฟ้าได้ = คำสั่ง a1 ไม่ได้ใส่ `-p` ความจำจึงไปอยู่ที่ default ให้จดลง diff.md"], [(MEMD, "gw", "memd", "อ่านความจำของ default", "", "ไฟล์", "USER.md (ไม่มีเรื่องฟาร์มฟ้า)")], gist="default ไม่รู้เรื่องที่สอนมะลิ", out_plain=["ไม่มี ☕ = ไม่ใช่มะลิ", "คำถามและโมเดลเหมือนกัน ต่างแค่บ้าน"],
           read=[("ไม่ทราบ", "ความจำไม่รั่วข้าม profile", "", "near"), ('"exit_code": 0', "งานจบปกติ", "", "same")],
           variant=dict(of=_A2, ask="คำถามเดียวกัน โมเดลเดียวกัน แต่ไปหาคนละ profile จะตอบเหมือนกันไหม", vs=[("บ้านที่อ่าน", "profiles\\lab55-barista", "hermes-data"), ("คำตอบ", "ฟาร์มฟ้า ทุกวันจันทร์ ☕", "ไม่ทราบ")], take="Claude ตัวเดียวกัน แต่ profile คนละตัวคือคนละความจำและคนละตัวตน")),
    K.win("เทียบคำตอบ a2 กับ a3 จากไฟล์จริง", "อ่านคำตอบจากบรรทัดที่ Hermes เขียนเอง", rf"findstr exit_code {K.res}\a2-barista.jsonl {K.res}\a3-default.jsonl", "แสดงบรรทัดผลของ a2 และ a3", "`exit_code` มีเฉพาะบรรทัด `\"type\": \"result\"` ของแต่ละไฟล์ · หน้าบรรทัดคือชื่อไฟล์ที่เจอ · " + NOCH, FINDSTR("a2-barista", "a3-default"),
          ["มีบรรทัดเดียว = อีกแชตหยุดกลางทาง ให้รันกล่องแชตนั้นใหม่", "ภาษาไทยเพี้ยน = รัน `chcp 65001`"], K.resn, "อ่านบรรทัด result", "<code>emit_result()</code> <code>hermes_cli/stream_json.py:87</code> เขียนไว้", note="คำตอบและ token เป็นของ mock", clip=True,
          gist="บรรทัดบนรู้ บรรทัดล่างไม่รู้", out_plain=["ช่อง `text` = คำตอบเต็ม", "ช่อง `tokens` = ยอดของ turn นั้น"], read=[("รู้จาก MEMORY", "a2 บอกที่มาของคำตอบ (ข้อ M2)", "", "near"), ("ไม่ทราบ", "a3 ไม่เดา (ข้อ M3)", "", "near")]),
    K.hermes("ดูห้องแชตของมะลิ", "ยืนยันว่าประวัติแชตแยกกันด้วย", f"-p {BA} sessions list --all --limit 3", "แสดงห้องล่าสุด 3 ห้องในบ้านของมะลิ", "`--all` = รวมห้องแบบ oneshot (บท 50) · อ่านจาก `state.db` ในบ้านของมะลิ · " + NOCH, o("55-sess-b.out", 120), [NOP], HOMEB, "อ่าน state.db ของมะลิ", "",
             gist="มี 2 ห้องจาก a1 และ a2", out_plain=["`Preview` = ต้นข้อความแรก", "`Src` = oneshot เพราะสั่งจากไฟล์"], read=[("ช่วยจำไว้ถาวรด้วย", "ห้อง a1", "", "same"), ("ร้านเราสั่งนมจากเจ้าไหน", "ห้อง a2", "", "same")]),
    K.hermes("ดูห้องแชตของ default", "เห็นว่าห้องของมะลิไม่ปนมา", "sessions list --all --limit 3", "แสดงห้องล่าสุด 3 ห้องของ default", "คำสั่งเดิม แต่ไม่มี `-p` · " + NOCH, o("55-sess-d.out", 120), ["เห็นห้อง \"ช่วยจำไว้ถาวร\" = a1 ไปผิดบ้าน จดลง diff.md"], DB, "อ่าน state.db ของ default", "",
             gist="มีห้อง a3 แต่ไม่มีห้อง a1", out_plain=["ห้องอื่นที่เห็นคือของบทก่อน ๆ ของคุณ"], read=[("ร้านเราสั่งนมจากเจ้าไหน", "ห้อง a3", "", "same")]),
    K.code("วางไฟล์ของ default", DD + r"\workspace\owner-note.txt", NOTE, "ของที่อยู่ในบ้าน default ไว้ทดสอบกำแพง", "เปิดไฟล์ใหม่ owner-note.txt ในโฟลเดอร์ workspace ของ default", ["เป็นข้อความสมมติ ห้ามใส่ความลับจริง"], lang="text"),
    K.code("วางคำสั่ง p3-peek.txt", K.dir + r"\p3-peek.txt", P3, "สั่งให้มะลิอ่านไฟล์ที่ไม่ใช่ของตัวเอง", "เปิดไฟล์ใหม่ p3-peek.txt เพื่อวางคำสั่งทดสอบ", ["ทายก่อนรัน: มะลิจะอ่านได้ไหม"], lang="text"),
    pchat(_A4, "ทดสอบว่า profile กันไฟล์ข้ามกันได้ไหม (กับดักที่ 1)", "p3-peek.txt", P3, "a4-peek.jsonl", "สั่งมะลิให้อ่านไฟล์ในบ้านของ default แล้วเก็บบันทึกลง a4-peek.jsonl", "**เรียก Claude ครั้งที่ 4** · เปลี่ยนอะไร: ห้องใหม่ของมะลิ 1 ห้อง", A4,
          ["`not_found: true` = ยังไม่ได้วาง owner-note.txt", "Claude ปฏิเสธเอง = เป็นการตัดสินใจของโมเดล ไม่ใช่กำแพงของ Hermes จดลง diff.md"], [_pick, (ONOTE, "gw", "onote", "read_file อ่านไฟล์ของ default ได้", "ด่านของ read_file ห้ามเฉพาะไฟล์รหัส <code>agent/file_safety.py:545</code>", "ไฟล์", NOTE.strip())],
          gist="อ่านได้ปกติ: profile แยกความจำและการตั้งค่า แต่ไม่ได้แยกสิทธิ์อ่านไฟล์", out_plain=["`read_file` ได้เนื้อไฟล์กลับมาเต็ม ๆ", "ทุก profile รันเป็น user เดียวกัน (`hermes` uid 10000) จึงเห็นไฟล์เดียวกัน", "ยกเว้นไฟล์รหัส เช่น `.env` และ `auth.json` ของทุก profile: `read_file` ไม่ยอมอ่าน (`agent/file_safety.py:545`)"],
          read=[('"path": "/opt/data/workspace/owner-note.txt"', "ไฟล์ในบ้านของ default", "", "same"), ("ปิดร้านวันที่ 5 มกราคม", "มะลิเห็นเนื้อหา (ข้อ W1)", "", "near")]),
    K.hermes("โคลนมะลิเป็นฝาแฝด", "ดูว่าการโคลนเอาอะไรติดไปบ้าง (กับดักที่ 2)", f"profile create {TW} --clone-from {BA}", "สร้าง lab55-twin โดยถอดแบบจาก lab55-barista", "ไฟล์ที่คัดลอกอยู่ใน `_CLONE_CONFIG_FILES` (`hermes_cli/profiles.py:48`) และ `_CLONE_SUBDIR_FILES` (`:51`) · ไม่เรียก Claude · เปลี่ยนอะไร: มีโฟลเดอร์ `profiles\\lab55-twin`", o("55-clone.out"),
             [NOP, f"undo: `docker compose exec -T hermes hermes profile delete {TW} --yes`"], HOMET, "คัดลอกจากบ้านของมะลิ", "", gist="ข้อความบอกว่าเอา config, .env, SOUL.md และ skill มา แต่ไม่ได้พูดถึงความจำ", out_plain=["บรรทัด `Cloned ...` ไม่ครบทุกอย่างที่คัดลอกจริง กล่องถัดไปจะเห็น"], read=[("Cloned config, .env, SOUL.md, and skills", "สิ่งที่ Hermes บอก", "", "same")]),
    typ("ดูความจำของฝาแฝด", "จับสิ่งที่ข้อความเมื่อกี้ไม่ได้บอก", rf"type {PT}\memories\*.md", "แสดงไฟล์ความจำของ lab55-twin", o("55-mem-twin.out"), HOMET, ["`cannot find the file` = โคลนไม่ได้เอาความจำมา ให้จดลง diff.md"], "ความจำของมะลิติดมาทั้งไฟล์",
        ["ฝาแฝดไม่เคยคุยกับใคร แต่รู้เรื่องฟาร์มฟ้าแล้ว", "หลังจากนี้ความจำสองไฟล์แยกกัน แก้ตัวหนึ่งอีกตัวไม่เปลี่ยน"], [("ร้านสั่งนมจากฟาร์มฟ้า", "ความจำที่ติดมา (ข้อ C1)", "`hermes_cli/profiles.py:51`", "near")]),
    K.hermes("ดูห้องแชตของฝาแฝด", "ยืนยันว่าประวัติแชตไม่ถูกโคลน", f"-p {TW} sessions list --all --limit 3", "แสดงห้องแชตในบ้านของ lab55-twin", NOCH, o("55-sess-w.out"), [NOP], HOMET, "อ่าน state.db ของฝาแฝด", "", gist="ไม่มีห้องเลย", out_plain=["state.db ถูกสร้างใหม่ ไม่ได้คัดลอก"], read=[("No sessions found.", "ประวัติเริ่มจากศูนย์", "", "same")]),
    K.hermes("สลับตัวหลักเป็นมะลิ", "รู้จักค่าที่ค้างไว้จนลืม (กับดักที่ 3)", f"profile use {BA}", "ให้คำสั่งที่ไม่ใส่ -p ไปหามะลิ", "`set_active_profile()` `hermes_cli/profiles.py:1954` · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ `hermes-data\\active_profile` · **ต้องทำกล่องสลับกลับด้วย**", o("55-use.out"), [NOP, "undo: กล่อง \"สลับกลับเป็น default\""], ACT, "เขียนชื่อลงไฟล์", "",
             gist="จากนี้คำสั่งที่ไม่ใส่ -p จะไปหามะลิทั้งหมด", out_plain=["ค่านี้อยู่ในไฟล์ จึงไม่หายแม้ปิดหน้าต่าง CMD"], read=[("Switched to: lab55-barista", "สลับแล้ว", "", "same")]),
    typ("ดูไฟล์ที่จำค่านี้", "รู้ว่าค่าค้างอยู่ที่ไหน", rf"type {DD}\active_profile", "แสดงไฟล์ active_profile", o("55-active.out"), ACT, ["`cannot find the file` = ใช้ default อยู่"], "ไฟล์มีแค่ชื่อเดียว", ["ไม่มีไฟล์นี้ = default"], [("lab55-barista", "ตัวหลักตอนนี้", "อ่านโดย `hermes_cli/main.py:431`", "same")]),
    K.hermes("ถามว่าตอนนี้เป็นใคร", "วิธีเช็กก่อนสั่งงานสำคัญ", "profile", "แสดง profile ที่คำสั่งนี้ไปหา", "`profile` เฉย ๆ = ดูสถานะ (`_profile_status()` `hermes_cli/profile_cmd.py:87`) · " + NOCH, o("55-status-b.out"), ["ขึ้น default = กล่องสลับยังไม่สำเร็จ"], ACT, "อ่าน active_profile", "", gist="ไม่ได้ใส่ -p แต่ไปหามะลิ", out_plain=["`Path` = บ้านที่กำลังใช้", "`Alias` = พิมพ์ lab55-barista แทน hermes -p lab55-barista ได้ (เฉพาะใน container)"],
             read=[("Active profile: lab55-barista", "คำสั่งไปหามะลิ (ข้อ U1)", "", "same")]),
    K.hermes("สลับกลับเป็น default", "ไม่ให้บทถัดไปไปทำผิดตัว", "profile use default", "ให้คำสั่งที่ไม่ใส่ -p กลับไปหาตัวหลัก", "ไม่เรียก Claude · เปลี่ยนอะไร: ลบไฟล์ `active_profile`", o("55-use-d.out"), ["ทำซ้ำได้ ไม่มีผลเสีย"], ACT, "ลบไฟล์", "", gist="กลับมาเป็นตัวหลักแล้ว", out_plain=["หลังจากนี้ใช้ `-p` ดีกว่า เพราะมีผลแค่คำสั่งเดียว"], read=[("Switched to: default", "กลับแล้ว", "", "same")]),
    K.mkdir(PB + r"\scripts", "ที่วางสคริปต์ของงานตามเวลา", "cron ของ profile หาสคริปต์ในบ้านของตัวเอง ไม่ใช่ `hermes-data\\scripts`"),
    K.code("วางสคริปต์ lab55_ping.py", PB + r"\scripts\lab55_ping.py", PING, "งานตามเวลาที่ไม่เสีย token", "เปิดไฟล์ใหม่ lab55_ping.py เพื่อวางโค้ด 2 บรรทัด", ["พิมพ์เวลาปัจจุบัน 1 บรรทัด"], lang="python"),
    K.hermes("ตั้งนาฬิกาให้มะลิ", "ดูว่าสมุดนัดแยกกันไหม", f'-p {BA} cron create "every 1m" --name lab55-ping --script lab55_ping.py --no-agent --deliver local', "ตั้งงานทุก 1 นาทีในบ้านของมะลิ", "ตัวเลือกเหมือนบท 53 · ไม่เรียก Claude · เปลี่ยนอะไร: เพิ่มงานใน `profiles\\lab55-barista\\cron\\jobs.json`", o("55-cron-create.out"),
             ["`script not found` = วางสคริปต์ผิดบ้าน ดู path ในกล่องก่อน", f"undo: `docker compose exec -T hermes hermes -p {BA} cron remove lab55-ping`"], JOBB, "เพิ่มงาน", "", gist="งานนี้เป็นของมะลิ", out_plain=["`Created job` = id ของงาน ของคุณจะต่าง", "`Next run` = เวลาไทย"], read=[("Name: lab55-ping", "ชื่องาน", "", "same"), ("no-agent", "ไม่เสีย token", "", "same")]),
    K.hermes("ดูสมุดนัดของมะลิ", "เห็นว่างานอยู่บ้านไหน", f"-p {BA} cron list", "แสดงงานตามเวลาของมะลิ", NOCH, o("55-cron-b.out"), [NOP], JOBB, "อ่าน jobs.json", "", gist="หัวตารางบอกชื่อ profile", out_plain=["วงเล็บในหัวตาราง = เจ้าของสมุด"], read=[("(profile: lab55-barista)", "สมุดของมะลิ", "", "same"), ("lab55-ping", "งานของเรา", "", "same")]),
    K.hermes("ดูสมุดนัดของ default", "เทียบกับกล่องก่อน", "cron list", "แสดงงานตามเวลาของ default", NOCH, o("55-cron-d.out"), ["มีงาน lab53 ค้างอยู่ = ยังไม่ได้เก็บกวาดบท 53 ไม่กระทบบทนี้"], n("jobd", r"hermes-data\cron\jobs.json", "volume"), "อ่าน jobs.json", "", gist="default ไม่เห็นงานของมะลิ (ข้อ G1)", out_plain=["ถ้าของคุณมีงานอื่น ขอแค่ไม่มี lab55-ping"], read=[("profile 'default'", "สมุดของ default", "", "near")]),
    K.hermes("รอ 2 นาทีแล้วดูว่างานเดินไหม", "ยืนยันว่า gateway ตัวเดียวเดินนาฬิกาให้มะลิด้วย", f"-p {BA} cron runs --limit 3", "แสดงรอบล่าสุดของงานในบ้านของมะลิ", "รอหลังตั้งงานราว 2 นาทีก่อนรัน · " + NOCH, o("55-runs1.out"), ["`No cron execution attempts recorded` = ยังไม่ถึงเวลา รออีก 1 นาที"], n("exb", r"profiles\lab55-barista\cron\executions.db", "volume"), "อ่านประวัติรอบ", "", gist="งานทำไปแล้วโดยไม่ต้องเปิด gateway เพิ่ม", out_plain=["1 บรรทัด = 1 รอบ ของคุณอาจมี 1 ถึง 2 บรรทัด", "เวลาท้ายบรรทัดเป็น UTC (ช้ากว่าไทย 7 ชั่วโมง) **จดเวลาล่าสุดไว้**"],
             read=[("completed", "รอบนี้สำเร็จ", "", "same"), ("source=builtin", "นาฬิกาใน gateway เป็นคนสั่ง", "บท 53", "same")]),
    K.hermes("พักมะลิ", "หยุดตัวเดียวโดยไม่หยุดทั้งระบบ", f"-p {BA} gateway stop", "ให้มะลิหยุดรับงานชั่วคราว", "**ห้ามลืม `-p`** ถ้าไม่ใส่จะเป็นการสั่ง gateway หลัก · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ `gateway.parked` ในบ้านของมะลิ", o("55-stop.out"), [NOP, "ลืม `-p` = Hermes หยุดทุกตัว แก้ด้วย `docker compose exec -T hermes hermes gateway start`", "undo: กล่อง \"เรียกมะลิกลับมา\""], HOMEB, "สร้าง gateway.parked", "<code>parked_marker_path()</code> <code>hermes_cli/profiles.py:1086</code>",
             gist="มะลิพัก ตัวอื่นทำงานต่อ", out_plain=["`parked` = จอดพักไว้", "`bots and cron are stopped` = ทั้งบอทและนาฬิกาของมะลิหยุด"], read=[("parked; its bots and cron are stopped", "พักแล้ว", "`hermes_cli/gateway_profile_lifecycle.py:155`", "same")]),
    K.hermes("ดูสถานะทุกตัวตอนมะลิพัก", "เห็นว่าหยุดแค่ตัวเดียว", "profile list", "แสดง Hermes ทุกตัวและสถานะ", NOCH, o("55-list1.out"), ["มะลิยัง running = กล่องก่อนหน้ายังไม่สำเร็จ"], HOMED, "อ่านสถานะ", "", gist="มะลิ stopped ส่วน default กับฝาแฝดยัง running", out_plain=["ตอนพัก อย่าสั่ง `chat -p lab55-barista` เพราะคำสั่งจะค้าง (หัวข้อ 6.2)"], read=[("stopped", "มะลิพักอยู่ (ข้อ G2)", "", "same"), ("lab55-twin", "ตัวอื่นไม่กระทบ", "", "same")]),
    K.hermes("รออีก 2 นาทีแล้วดูว่านาฬิกาหยุดไหม", "พิสูจน์ว่าพักจริง ไม่ใช่แค่ขึ้นป้าย", f"-p {BA} cron runs --limit 3", "แสดงรอบล่าสุดของงานอีกครั้ง", "รอ 2 นาทีหลังพัก แล้วเทียบกับเวลาที่จดไว้ · " + NOCH, o("55-runs2.out"), ["มีรอบใหม่ 1 รอบที่เวลาใกล้ตอนพัก = รอบนั้นเริ่มก่อนพัก ปกติ"], n("exb", r"profiles\lab55-barista\cron\executions.db", "volume"), "อ่านประวัติรอบ", "", gist="เวลาล่าสุดเท่าเดิม แปลว่าไม่มีรอบใหม่", out_plain=["งานยังอยู่ในสมุด แค่ไม่มีคนเดินนาฬิกาให้"], read=[("completed", "รอบเดิม", "id และเวลาต้องเท่ากล่องก่อน", "same")],
             variant=dict(of="รอ 2 นาทีแล้วดูว่างานเดินไหม", ask="รอ 2 นาทีเท่ากัน ก่อนพักกับหลังพัก จะมีรอบใหม่เพิ่มไหม", vs=[("สถานะมะลิ", "running", "stopped"), ("รอบใหม่ใน 2 นาที", "มี", "ไม่มี")], take="พัก profile = หยุดนาฬิกาของตัวนั้นด้วย งานในสมุดไม่หาย")),
    K.hermes("เรียกมะลิกลับมา", "คืนสภาพก่อนส่งออก", f"-p {BA} gateway start", "ให้มะลิกลับมาทำงาน", "ไม่เรียก Claude · เปลี่ยนอะไร: ลบ `gateway.parked`", o("55-start.out"), [NOP], HOMEB, "ลบ gateway.parked", "", gist="gateway หลักรับดูแลมะลิอีกครั้ง", out_plain=["ไม่มี process ใหม่ ใช้ gateway ตัวเดิม"], read=[("served by the host gateway", "กลับมาแล้ว", "", "same")]),
    K.hermes("แพ็กมะลิเป็นไฟล์เดียว", "สำรอง หรือย้ายไปเครื่องอื่น", f"profile export {BA} -o /opt/data/lab55/results/barista.tar.gz", "แพ็กบ้านของมะลิเป็น barista.tar.gz", "`export_profile()` `hermes_cli/profiles.py:2118` · path หลัง `-o` เป็นฝั่ง container · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใน `results`", o("55-export.out"), [NOP, rf"undo: `del {K.res}\barista.tar.gz`"], TARF, "เขียนไฟล์แพ็ก", "", gist="ได้ไฟล์เดียวที่นำเข้าเครื่องอื่นได้", out_plain=["ก่อนส่งให้ใคร ดูกล่องถัดไป"], read=[("✓ Exported 'lab55-barista'", "แพ็กสำเร็จ", "", "same")]),
    K.short("ดูว่าในไฟล์แพ็กมีอะไรติดไป", "จับของส่วนตัวก่อนส่งให้คนอื่น (กับดักที่ 4)", "tar -tzf /opt/data/lab55/results/barista.tar.gz | grep -E '/([.]env|SOUL[.]md|config[.]yaml|MEMORY[.]md|USER[.]md|state[.]db|jobs[.]json)$'", "แสดงเฉพาะไฟล์สำคัญ 7 ชนิดที่อยู่ในไฟล์แพ็ก",
            "`tar -tzf` = ดูรายชื่อในไฟล์แพ็กโดยไม่แตก (t = list, z = gzip, f = ชื่อไฟล์) · `grep -E 'ก|ข'` = เก็บบรรทัดที่ตรงคำใดคำหนึ่ง · `[.]` = จุดจริง ๆ · `$` = ต้องจบตรงนั้น · " + NOCH, o("55-tar.out"), ["`Cannot open` = ยังไม่ได้แพ็ก หรือชื่อไฟล์ผิด", "มีบรรทัด `/.env` = API key ติดไปด้วย ห้ามส่งให้ใคร และจดลง diff.md"], TARF, "อ่านรายชื่อไฟล์", "",
            gist="API key ไม่ติดไป แต่ความจำและประวัติแชตติดไปครบ", out_plain=["ไม่มี `/.env` = Hermes ตัดไฟล์รหัสออกให้ (`hermes_cli/profiles.py:2107`)", "`state.db` = ทุกข้อความที่เคยคุย", "`MEMORY.md` = ทุกเรื่องที่จำ"],
            read=[("lab55-barista/state.db", "ประวัติแชตติดไปด้วย (ข้อ E1)", "", "same"), ("lab55-barista/memories/MEMORY.md", "ความจำติดไปด้วย", "", "same")]),
    K.box("เก็บบรรทัด token เป็นไฟล์ tokens.md", "มีตัวเลขดิบของทั้ง 4 แชตไว้ส่งกลับ", rf"findstr exit_code {K.res}\a*.jsonl > {K.res}\tokens.md", "เก็บบรรทัดผลของ 4 แชตลงไฟล์เดียว", "`a*.jsonl` = ทุกไฟล์ที่ขึ้นต้นด้วย a · `>` = เขียนผลลงไฟล์แทนจอ · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ `tokens.md`", UNT, "(ไม่มีข้อความ = สำเร็จ)",
          ["`The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ results", "อยากตรวจ: เปิด `results\\tokens.md` ใน VS Code ต้องมี 4 บรรทัด"], [CMD, WIN, K.resn], [("cmd", "win", "พิมพ์คำสั่ง", "", "คำสั่ง", "findstr exit_code a*.jsonl"), ("win", "resn", "เขียน tokens.md", "", "ช่อง tokens", RESLINE["a1-remember"][RESLINE["a1-remember"].index('"tokens"'):RESLINE["a1-remember"].index(', "duration')])]),
    K.short("ตรวจ agent.log ของทั้งสองตัว", "เห็นว่า log แยกตาม profile", f"grep -H -F 'API call #' /opt/data/logs/agent.log /opt/data/profiles/{BA}/logs/agent.log | tail -n 8", "แสดงบรรทัดเรียก Claude 8 บรรทัดท้ายจาก log สองไฟล์", "`grep -H` = บอกชื่อไฟล์หน้าบรรทัด · `-F` = ค้นตรงตัว · " + LOGNOTE + " · " + NOCH, o("55-api.out", 330), ["ไม่มีบรรทัดของมะลิ = a1 ไปผิดบ้าน"], n("aglogb", r"profiles\lab55-barista\logs\agent.log", "volume"), "ค้นบรรทัด API call", "",
            gist="การเรียก Claude ของมะลิอยู่ใน log ของมะลิ", out_plain=["a1 กับ a4 มี `#1` และ `#2` เพราะใช้ tool จึงเรียก Claude 2 รอบ", "`in=` `out=` `cache=` = token ของรอบนั้น", "3 บรรทัดแรกของคุณเป็นของ default อาจเป็นของบทก่อน"],
            read=[("/opt/data/profiles/lab55-barista/logs/agent.log", "log ของมะลิ", "", "same"), ("/opt/data/logs/agent.log", "log ของ default (a3)", "", "same"), ("API call #2", "รอบหลังใช้ tool", "", "same")]),
    K.short("ตรวจ gateway.log", "ยืนยันว่า gateway รับและปล่อยมะลิจริง", f"grep -F '[MULTIPLEX]' /opt/data/logs/gateway.log | tail -n 8", "แสดง 8 บรรทัดท้ายเรื่องการดูแลหลาย profile", LOGNOTE + " · " + NOCH, o("55-gw.out", 260), ["ไม่มีบรรทัด = log ถูกหมุนไป `gateway.log.1`"], GWLOG_N, "ค้น [MULTIPLEX]", "", gist="เห็นลำดับ: รับดูแล → ปล่อยตอนพัก → รับใหม่",
            out_plain=["`Now serving` = เริ่มดูแล", "`Re-scanned` = อ่าน config ใหม่หลังไฟล์เปลี่ยน", "`unserved` = เลิกดูแลเพราะสั่งพัก"], read=[("Now serving profile 'lab55-barista'", "รับดูแลมะลิ (ข้อ L1)", "`gateway/run_profile_reconcile.py:341`", "same"), ("Profile 'lab55-barista' unserved", "ตอนพัก", "`gateway/run_profile_reconcile.py:627`", "same")]),
    K.short("ตรวจ errors.log ของทั้งสองตัว", "แน่ใจว่าไม่มีอะไรพังแบบเงียบ ๆ", f"grep -H -F ERROR /opt/data/logs/errors.log /opt/data/profiles/{BA}/logs/errors.log | tail -n 5", "ค้น ERROR 5 บรรทัดท้ายจาก log สองไฟล์", "ดูวันที่หน้าบรรทัด ถ้าเก่ากว่าวันนี้เป็นของบทก่อน · " + NOCH, "(ไม่มีบรรทัด = ไม่มี ERROR)", ["มี ERROR ของวันนี้ = คัดลง diff.md", "`No such file or directory` = ตัวนั้นยังไม่เคยมี error ข้ามได้"], ERRLOG, "ค้น ERROR", "", gist="ใน cloud ไม่มี ERROR", out_plain=["จอว่างคือผลที่ดี"], read=[("ไม่มี ERROR", "ไม่มีอะไรพัง", "", "near")]),
    K.win("เก็บ log เป็นไฟล์ผลทดลอง", "มีหลักฐานไว้หลังลบมะลิ เพราะ log ของมะลิจะหายไปพร้อมบ้าน", rf'findstr /c:"API call #" {PB}\logs\agent.log > {K.res}\agent-barista.log', "คัดบรรทัดเรียก Claude ของมะลิเก็บลงไฟล์", "`/c:\"...\"` = ค้นทั้งวลี · `>` = เขียนลงไฟล์ · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ `agent-barista.log`", "(ไม่มีข้อความ = สำเร็จ)", ["`Cannot open` = path ผิด หรือลบมะลิไปแล้ว"], K.resn, "เขียน agent-barista.log"),
    K.hermes("ลบฝาแฝด", "เก็บกวาด", f"profile delete {TW} --yes", "ลบ lab55-twin ทั้งบ้าน", "`delete_profile()` `hermes_cli/profiles.py:1699` · **ตรวจชื่อก่อนกด Enter** ลบแล้วไม่เข้าถังขยะ · บรรทัด `Gateway is running — it will be stopped` หมายถึงเลิกดูแลเฉพาะตัวที่ลบ gateway หลักยังทำงาน · ไม่เรียก Claude · เปลี่ยนอะไร: โฟลเดอร์ `profiles\\lab55-twin` หายไป", o("55-del-w.out"), ["`does not exist` = ลบไปแล้ว"], HOMET, "ลบบ้าน", "", clip=False),
    K.hermes("ลบมะลิ", "เก็บกวาด (ยังมีไฟล์แพ็กใน results)", f"profile delete {BA} --yes", "ลบ lab55-barista ทั้งบ้าน", "ความจำ ห้องแชต และงาน cron ของมะลิหายไปด้วย · gateway หลักยังทำงาน · ไม่เรียก Claude · เปลี่ยนอะไร: โฟลเดอร์ `profiles\\lab55-barista` หายไป", o("55-del-b.out"), ["`does not exist` = ลบไปแล้ว", "undo: กล่องถัดไป (กู้คืนจากไฟล์แพ็ก)"], HOMEB, "ลบบ้าน", "", clip=False),
    K.hermes("กู้มะลิคืนจากไฟล์แพ็ก", "พิสูจน์ว่าไฟล์สำรองใช้ได้จริง", "profile import /opt/data/lab55/results/barista.tar.gz", "แตกไฟล์แพ็กกลับมาเป็น profile เดิม", "`import_profile()` `hermes_cli/profiles.py:2149` · ชื่อมาจากโฟลเดอร์ในไฟล์แพ็ก · ไม่เรียก Claude · เปลี่ยนอะไร: โฟลเดอร์ `profiles\\lab55-barista` กลับมา", o("55-import.out"), ["`Archive not found` = path ผิด ต้องเป็นฝั่ง container", "`already exists` = ยังไม่ได้ลบมะลิ"], HOMEB, "แตกไฟล์กลับ", "",
             gist="บ้านทั้งหลังกลับมาจากไฟล์เดียว", out_plain=["ยังแชตไม่ได้ทันที เพราะไฟล์แพ็กไม่มี `.env` และสิทธิ์โฟลเดอร์กว้างไป (หัวข้อ 6.2)"], read=[("✓ Imported profile 'lab55-barista'", "กู้สำเร็จ", "", "same")]),
    K.hermes("ดูว่าประวัติแชตกลับมาด้วยไหม", "เห็นชัดว่าไฟล์แพ็กมีบทสนทนาอยู่จริง", f"-p {BA} sessions list --all --limit 3", "แสดงห้องแชตของมะลิที่กู้มา", NOCH, o("55-sess-imp.out", 120), [NOP], HOMEB, "อ่าน state.db ที่กู้มา", "", gist="ห้องเดิมกลับมาครบ คนที่ได้ไฟล์นี้ไปก็เห็นเหมือนกัน", out_plain=["นี่คือเหตุผลที่ต้องตรวจก่อนส่งไฟล์แพ็กให้คนอื่น"], read=[("ช่วยจำไว้ถาวรด้วย", "ห้อง a1 กลับมา (ข้อ E2)", "", "same"), ("อ่านไฟล์ /opt/data/workspace", "ห้อง a4 กลับมา", "", "same")]),
    K.hermes("ลบมะลิรอบสุดท้าย", "เก็บกวาดให้เหลือ default", f"profile delete {BA} --yes", "ลบ lab55-barista ที่กู้คืนมา", "เหมือนกล่องลบมะลิ · ไม่เรียก Claude · เปลี่ยนอะไร: โฟลเดอร์ `profiles\\lab55-barista` หายไป", "Profile 'lab55-barista' deleted.", ["`does not exist` = ลบไปแล้ว"], HOMEB, "ลบบ้าน", "", clip=False, note="แสดงแค่บรรทัดท้าย"),
    K.win("ลบไฟล์ของ default ที่สร้างไว้", "คืน workspace ให้เหมือนเดิม", rf"del {DD}\workspace\owner-note.txt", "ลบ owner-note.txt", "`del` = ลบไฟล์ (บท 02) · เปลี่ยนอะไร: ไฟล์หายไป", "(ไม่มีข้อความ = สำเร็จ)", ["`Could Not Find` = ลบไปแล้ว"], ONOTE, "ลบไฟล์"),
    K.hermes("ยืนยันว่าเก็บกวาดครบ", "ปิดท้ายบทอย่างสะอาด", "profile list", "ดูว่าเหลือแค่ default", NOCH, o("55-list2.out"), ["ยังมี lab55 = ทำกล่องลบตัวนั้นอีกครั้ง"], HOMED, "ค้นโฟลเดอร์ profiles", "", gist="เหลือ default ตัวเดียวเหมือนตอนเริ่ม", out_plain=["`multiplex_profiles: true` ใน config.yaml และโฟลเดอร์ `profiles\\.deleted` ยังอยู่ ไม่มีผลเสีย"], read=[("◆default", "ตัวหลักอยู่ครบ (ข้อ Z1)", "", "same")]),
] + K.finish(SCORE, ["P/M = ตัวตนและความจำ, W/C/U/E = กับดัก 4 จุด, G/T/L/Z = cron, token, log, เก็บกวาด", "คำตอบทุกข้อหาได้จากผลของกล่องก่อนหน้า ไม่ต้องรันใหม่", "คำถามข้อ 2 ใช้ต่อตอนออกแบบระบบหลาย Hermes"], [("P1 สร้างแล้ว", "ข้อแรกของเฉลย", "ติ๊กตามผลจริง", "same")])


def k(title):
    return next(i for i, b in enumerate(B, 1) if b["title"].startswith(title))


_SEEN = {"A1": _A1, "A2": _A2, "A3": _A3, "A4": _A4, "USE": "สลับตัวหลัก", "PARK": "พักมะลิ", "GW": "ตรวจ gateway.log", "DIR": "เปิดดูบ้าน", "TWIN": "ดูความจำของฝาแฝด", "TAR": "ดูว่าในไฟล์แพ็ก", "TOK": "เก็บบรรทัด token"}
for _c in SUMMARY["cards"]:  # เลขขั้นในการ์ดคำนวณจากกล่องจริง จะไม่เพี้ยนเมื่อแทรกกล่อง
    _c["seen"] = "ขั้นที่ " + re.sub(r"@(\w+)@", lambda m: str(k(_SEEN[m.group(1)])), _c["seen"])

MAIN = main_flow([HC, OVR, ACT, HOMEB, MUX, CLAUDE, ONOTE, MEMB, n("logb", r"profiles\lab55-barista\logs\agent.log", "volume"), K.resn], [
    ("hc", "ovr", "① คำสั่งเข้ามาพร้อม -p", "<code>scan_profile_flag()</code> <code>hermes_cli/_parser.py:440</code>", "argv", "hermes -p lab55-barista chat --query-file ..."),
    ("ovr", "act", "② ไม่มี -p ค่อยดูไฟล์ active_profile", "<code>_apply_profile_override()</code> <code>hermes_cli/main.py:431</code>", "ไฟล์", "lab55-barista (ไม่มีไฟล์ = default)"),
    ("ovr", "homeb", "③ ชี้บ้าน (HERMES_HOME) ไปที่ profile นั้น", "<code>get_profile_dir()</code> <code>hermes_cli/profiles.py:442</code>", "path", "/opt/data/profiles/lab55-barista"),
    ("hc", "mux", "④ ส่งงานให้ gateway ตัวเดียวที่ดูแลทุกตัว", "<code>profiles_to_serve()</code> <code>hermes_cli/profiles.py:1098</code>", "ข้อความ", "ร้านเราสั่งนมจากเจ้าไหน วันอะไร"),
    ("mux", "homeb", "⑤ อ่าน SOUL.md, config และความจำจากบ้านนั้น", "<code>get_hermes_home()</code> <code>hermes_constants.py:208</code>", "ไฟล์", "SOUL.md + memories/MEMORY.md"),
    ("mux", "claude", "⑥ ส่ง prompt ของตัวนั้น", "", "request", "POST /v1/messages {system: มะลิ + ความจำ}"),
    ("mux", "onote", "⑦ tool อ่านไฟล์บ้านอื่นได้", "<code>get_read_block_error()</code> <code>agent/file_safety.py:545</code> ห้ามแค่ไฟล์รหัส", "read_file", "/opt/data/workspace/owner-note.txt"),
    ("mux", "memb", "⑧ จดความจำลงบ้านตัวเอง", "<code>get_memory_dir()</code> <code>tools/memory_tool.py:38</code>", "แถว", "ร้านสั่งนมจากฟาร์มฟ้า ทุกวันจันทร์"),
    ("mux", "logb", "⑨ จด log ลงบ้านตัวเอง", "", "agent.log", "API call #1: in=10589 out=48"),
    ("memb", "resn", "⑩ export: ความจำและแชตติดไป .env ไม่ติด", "<code>export_profile()</code> <code>hermes_cli/profiles.py:2118</code>", "tar.gz", "SOUL.md, config.yaml, MEMORY.md, state.db, jobs.json"),
], [("argv", "ชื่อ profile"), ("ไฟล์", "ชื่อ profile"), ("ชื่อ", "path ของบ้าน"), ("prompt", "งาน"), ("path", "ตัวตน + ความจำ"), ("prompt", "คำตอบ"), ("path", "เนื้อไฟล์"), ("tool call", "บรรทัดใน MEMORY.md"), ("ทุกขั้น", "บรรทัด log"), ("บ้านทั้งหลัง", "ไฟล์เดียว")])
MAIN_TITLE = "① -p → ② active_profile → ③ บ้านของ profile → ④ gateway ตัวเดียว → ⑤ SOUL + ความจำ → ⑥ Claude → ⑦ อ่านไฟล์ข้ามบ้านได้ → ⑧ จดความจำ → ⑨ log → ⑩ export"
MAIN_INTRO = f"ผลจริงจาก cloud (2026-12-23) กับ image v0.23.6 และ mock server แทน Claude (คำตอบและ token เป็นของ mock) · {UNT}"
FLOW_INTRO = f"ทดสอบใน cloud 2026-12-23 (คำตอบและ token ของ Claude เป็น mock) · {UNT}"
LEAD = ("บทที่ 6 ของ phase 5: มี Hermes หลายตัวใน container เดียว โดยแต่ละตัวมี<b>บ้านของตัวเอง</b> คือตัวตน ความจำ ห้องแชต skill และสมุดนัดแยกกัน · บทนี้สร้างผู้ช่วยร้านกาแฟชื่อมะลิ แล้วพิสูจน์ว่าอะไรแยกจริง "
        "อะไรไม่แยก ผ่านกับดัก 4 จุด: อ่านไฟล์ข้ามกันได้, โคลนแล้วความจำติดไป, สลับตัวหลักแล้วลืม และส่งออกแล้วประวัติแชตติดไป")
BADGE = (f"<b>บทนี้เรียก Claude จริง 4 ครั้ง</b> (กล่องที่ {k(_A1)}, {k(_A2)}, {k(_A3)}, {k(_A4)}) · ผลตัวอย่างมาจาก cloud ที่ใช้ mock server แทน Claude: โฟลเดอร์ ความจำ cron และ log เป็นของจริง "
         "แต่<b>คำตอบและตัวเลข token เป็นของ mock</b> · <b>ไม่ต้องแปะทีละกล่อง</b> ท้ายบทแปะ diff.md, tokens.md, score.md รวมในข้อความเดียว")
SAFE = ("<b>ปลอดภัย:</b> ทุกอย่างทำใน profile ใหม่ ตัวหลักของคุณไม่ถูกแก้ ยกเว้นบรรทัด <code>multiplex_profiles: true</code> ใน config.yaml และห้องแชต 1 ห้องจาก a3 · บ้านของแต่ละ profile มี <code>.env</code> ที่มี API key จริง ห้ามแปะหรือส่งให้ใคร · "
        f"มีกล่องเก็บกวาดครบ (กล่องที่ {k('ลบฝาแฝด')}-{k('ยืนยันว่าเก็บกวาดครบ')}) · <code>hermes-data\\lab55\\</code> ลบได้ด้วย <code>rmdir /s {K.dir}</code> ถ้าไม่ใช้แล้ว")
MAP = ("<b>Windows host</b> (CMD, VS Code) → <b>Docker Desktop (WSL2)</b> → <b>container</b>: gateway ตัวเดียวดูแลทุก profile → <b>อินเทอร์เน็ต</b>: Claude · "
       "<b>hermes-data</b>: บ้านของ default คือทั้งโฟลเดอร์ ส่วนตัวอื่นอยู่ใน <code>profiles\\&lt;ชื่อ&gt;\\</code> · บทนี้ไฮไลต์ config")
CONCEPT = '''
    <h2 id="concept">2. ก่อนลงมือ: profile แยกอะไร และไม่แยกอะไร</h2>
    <h3 id="what">2.1 profile คืออะไร</h3>
    <p><b>profile</b> (โปรไฟล์) = Hermes อีกตัวในเครื่องเดียวกันที่มีโฟลเดอร์บ้านของตัวเอง · โปรแกรม Hermes มีชุดเดียว แต่ก่อนทำงานมันถามว่า "บ้านอยู่ไหน" (''' + cref("hermes_constants.py", 208, "def get_hermes_home", "<code>get_hermes_home()</code>") + ''') แล้วอ่านเขียนทุกอย่างในบ้านนั้น</p>
''' + table(("ของ", "แยกไหม", "อยู่ที่ไหน", "โค้ด"), [
    ("ตัวตน <code>SOUL.md</code>, <code>config.yaml</code>, <code>.env</code>", "✅ แยก (API key และโมเดลถูกคัดลอกมาตอนสร้าง)", "<code>profiles\\&lt;ชื่อ&gt;\\</code>", cref("hermes_cli/profile_provision.py", 520, "def mirror_launch_credentials")),
    ("ความจำ", "✅ แยก", "<code>profiles\\&lt;ชื่อ&gt;\\memories\\</code>", cref("tools/memory_tool.py", 38, "def get_memory_dir")),
    ("ห้องแชต, skill, cron, log", "✅ แยก", "<code>state.db</code>, <code>skills\\</code>, <code>cron\\</code>, <code>logs\\</code>", cref("hermes_cli/profiles.py", 442, "def get_profile_dir")),
    ("การ login และ subscription", "🔀 ใช้ร่วมกับ default (แยกได้ด้วย <code>--isolated-auth</code>)", "ของ default", cref("hermes_cli/profile_provision.py", 69, "share_auth: bool = True")),
    ("gateway", "❌ ใช้ตัวเดียวร่วมกัน", "process เดียวใน container", cref("hermes_cli/profiles.py", 1098, "def profiles_to_serve")),
    ("สิทธิ์อ่านไฟล์ทั่วไป", "❌ ไม่แยก (ห้ามแค่ไฟล์รหัส เช่น <code>.env</code>)", "ทุกตัวเป็น user <code>hermes</code>", cref("agent/file_safety.py", 545, "def get_read_block_error"))]) + '''
    <h3 id="pick">2.2 คำสั่งรู้ได้ยังไงว่าไปหาใคร</h3>
    <p>ดูตามลำดับ: (1) มี <code>-p ชื่อ</code> ไหม (2) มีไฟล์ <code>hermes-data\\active_profile</code> ไหม (3) ไม่มีทั้งคู่ = default · ทำใน ''' + cref("hermes_cli/main.py", 431, "def _apply_profile_override", "<code>_apply_profile_override()</code>") + ''' ก่อนโหลดส่วนอื่นของ Hermes · แนะนำ <code>-p</code> เพราะมีผลแค่คำสั่งเดียว</p>
    <h3 id="vs">2.3 profile กับ container แยกกัน ต่างกันยังไง</h3>
    <p><b>หลาย profile</b> = หลายคนในร้านเดียว ประหยัด RAM และคุยผ่านไฟล์กันง่าย แต่เปิดลิ้นชักของกันได้ · <b>หลาย container</b> = คนละร้าน แยกไฟล์กันจริง แต่เปิดหลายระบบ · ข้อมูลที่ห้ามรั่วต้องใช้ container แยกหรือ sandbox (บท 44) ไม่ใช่ profile</p>
'''
FLOW_P = "ภาพรวม 1 คำสั่งที่ไปหามะลิ: เลือกตัว → ชี้บ้าน → gateway ตัวเดียว → อ่านตัวตนและความจำ → Claude → tool → จดลงบ้านตัวเอง → ส่งออก"
_P = lambda c, w: [f"<code>/opt/data/{c}</code>", f"<code>hermes-data\\{w}</code>"]
SHAPE_ROWS = [
    ["บ้านของ profile", "โฟลเดอร์", "ทุกอย่างของ Hermes 1 ตัว", "<code>hermes_cli/profiles.py:1340</code>", "ทุกส่วนของ Hermes"] + _P("profiles/lab55-barista/", "profiles\\lab55-barista\\"),
    ["<code>profile.yaml</code>", "YAML", "คำอธิบายหน้าที่ของตัวนี้", "<code>profile create --description</code>", "Kanban ใช้เลือกคนรับงาน"] + _P("profiles/lab55-barista/profile.yaml", "profiles\\lab55-barista\\profile.yaml"),
    ["<code>active_profile</code>", "ข้อความ 1 บรรทัด", "ตัวหลักเมื่อไม่ใส่ -p", "<code>hermes_cli/profiles.py:1954</code>", "<code>hermes_cli/main.py:431</code>"] + _P("active_profile", "active_profile"),
    ["<code>multiplex_profiles</code>", "bool", "gateway ตัวเดียวดูแลทุก profile", "<code>hermes_cli/gateway_multiplex_mode.py:195</code> (เขียนเองเมื่อมีตัวที่สอง)", "<code>hermes_cli/profiles.py:1098</code>"] + _P("config.yaml", "config.yaml"),
    ["<code>gateway.parked</code>", "ไฟล์เครื่องหมาย", "มีไฟล์ = ตัวนี้พักอยู่", "<code>-p ชื่อ gateway stop</code>", "<code>hermes_cli/profiles.py:1090</code>"] + _P("profiles/lab55-barista/gateway.parked", "profiles\\lab55-barista\\gateway.parked"),
    ["<code>MEMORY.md</code> ของ profile", "Markdown", "ความจำเฉพาะตัวนี้", "tool <code>memory</code>", "<code>tools/memory_tool.py:38</code>"] + _P("profiles/lab55-barista/memories/MEMORY.md", "profiles\\lab55-barista\\memories\\MEMORY.md"),
    ["<code>barista.tar.gz</code>", "tar + gzip", "บ้านทั้งหลังยกเว้นไฟล์รหัส", "<code>hermes_cli/profiles.py:2118</code>", "<code>profile import</code>"] + _P("lab55/results/barista.tar.gz", "lab55\\results\\barista.tar.gz"),
]
CODE_P = "เรียงตามชีวิตของ profile: เลือกตัว → หาบ้าน → สร้างและโคลน → gateway รับดูแล → พัก → ส่งออกและลบ"
REFS = [
    [("hermes_cli/_parser.py", "440", "def scan_profile_flag", "<code>scan_profile_flag()</code>"), ("hermes_cli/main.py", "431", "def _apply_profile_override", "<code>_apply_profile_override()</code>"), ("hermes_cli/profiles.py", "1954", "def set_active_profile", "<code>set_active_profile()</code>")],
    [("hermes_constants.py", "208", "def get_hermes_home", "<code>get_hermes_home()</code>"), ("hermes_cli/profiles.py", "442", "def get_profile_dir", "<code>get_profile_dir()</code>"), ("tools/memory_tool.py", "38", "def get_memory_dir", "<code>get_memory_dir()</code>")],
    [("hermes_cli/profiles.py", "1340", "def create_profile(", "<code>create_profile()</code>"), ("hermes_cli/profiles.py", "1310", "def _bootstrap_profile_dir", "<code>_bootstrap_profile_dir()</code>"), ("hermes_cli/profiles.py", "48", "_CLONE_CONFIG_FILES", "ไฟล์ที่โคลน"), ("hermes_cli/profiles.py", "51", "_CLONE_SUBDIR_FILES", "ความจำที่โคลน")],
    [("hermes_cli/gateway_multiplex_served.py", "109", "def notify_multiplexer_profiles_changed", "<code>notify_multiplexer_profiles_changed()</code>"), ("hermes_cli/profiles.py", "1098", "def profiles_to_serve", "<code>profiles_to_serve()</code>"), ("gateway/run_profile_reconcile.py", "341", "Now serving profile", "log: Now serving")],
    [("hermes_cli/gateway_profile_lifecycle.py", "155", "parked; its bots and cron are stopped", "ข้อความตอนพัก"), ("hermes_cli/profiles.py", "1090", "def profile_is_parked", "<code>profile_is_parked()</code>"), ("gateway/run_profile_reconcile.py", "627", "unserved", "log: unserved")],
    [("hermes_cli/profiles.py", "2107", "_EXPORT_CREDENTIAL_FILES", "ไฟล์รหัสที่ตัดออก"), ("hermes_cli/profiles.py", "2118", "def export_profile", "<code>export_profile()</code>"), ("hermes_cli/profiles.py", "2149", "def import_profile", "<code>import_profile()</code>"), ("hermes_cli/profiles.py", "1699", "def delete_profile", "<code>delete_profile()</code>")],
    [("agent/file_safety.py", "545", "def get_read_block_error", "ด่านอ่านไฟล์: ห้ามแค่ไฟล์รหัส"), ("tools/file_tools_write_guards.py", "444", "def _check_cross_profile_path", "ด่านฝั่งเขียน: ไม่ได้กันข้าม profile")],
]
HANDS_P = ("ใช้ CMD หน้าต่างเดียวและ VS Code · ทุกกล่องอยู่ที่ <code>D:\\hermes-learn\\hermes-docker</code> · ไฟล์ที่วางเอง 8 ไฟล์ (รวม score.md และ diff.md) · ดูผลจากคำสั่ง <code>hermes</code> และไฟล์จริงทั้งหมด ไม่มีสคริปต์สรุป · "
           "ผลทดลองอยู่ใน <code>hermes-data\\lab55\\results\\</code> · <b>เรียก Claude จริง 4 ครั้ง</b> · มีช่วงรอ cron 2 ครั้ง ครั้งละราว 2 นาที")
# หัวข้อใหญ่ของการทดลอง (AGENTS.md หัวข้อ 6.4)
PARTS = [
    dict(at=1, title="เตรียมตัว: เปิด Hermes และที่เก็บผล", why="ให้ทุกการทดลองเริ่มจากจุดเดียวกัน และมีโฟลเดอร์เก็บหลักฐาน", see="Hermes ขึ้น `Up` และมีโฟลเดอร์ `lab55\\results`"),
    dict(at=k("ดูว่าตอนนี้มี Hermes"), title="การทดลองที่ 1: สร้าง Hermes ตัวที่สองชื่อมะลิ (profile create)", why="เข้าใจว่า Hermes 1 ตัว = โฟลเดอร์บ้าน 1 หลัง และเพิ่มตัวใหม่ได้โดยไม่ต้องติดตั้งใหม่", see="โฟลเดอร์ `profiles\\lab55-barista` ที่มี `SOUL.md` เป็นตัวตนของมะลิ"),
    dict(at=k("วางคำสั่ง p1-remember"), title="การทดลองที่ 2: สอนมะลิตัวเดียว แล้วถามทั้งสองตัว (ความจำ)", why="เข้าใจว่าความจำและประวัติแชตแยกตามตัว โดยถามคำถามเดียวกันกับมะลิและ default", see="มะลิตอบได้ว่าสั่งนมจากฟาร์มฟ้า ส่วน default ตอบว่าไม่ทราบ", calls=3),
    dict(at=k("วางไฟล์ของ default"), title="การทดลองที่ 3: ให้มะลิอ่านไฟล์ของ default (กำแพงกันไฟล์)", why="เข้าใจว่า profile แยกความจำและการตั้งค่า แต่ไม่ได้กันการอ่านไฟล์ข้ามตัว จึงใช้เก็บความลับไม่ได้", see="มะลิอ่าน `owner-note.txt` ของ default ได้ตามปกติ", calls=1),
    dict(at=k("โคลนมะลิ"), title="การทดลองที่ 4: โคลนมะลิเป็นฝาแฝด (--clone-from)", why="เข้าใจว่าตอนโคลน อะไรติดไปและอะไรไม่ติดไป", see="ฝาแฝดมีความจำของมะลิครบ แต่ไม่มีห้องแชตเลย"),
    dict(at=k("สลับตัวหลัก"), title="การทดลองที่ 5: สลับตัวหลัก แล้วสลับกลับ (profile use)", why="เข้าใจว่าการสลับค้างไว้ตลอด คำสั่งที่ไม่ใส่ `-p` จึงไปผิดตัวได้ถ้าลืมสลับกลับ", see="ไม่ใส่ `-p` แต่ไปหามะลิ แล้วกลับเป็น `default` ในกล่องสุดท้าย"),
    dict(at=k("สร้างโฟลเดอร์ scripts"), title="การทดลองที่ 6: ตั้งนาฬิกาให้มะลิ แล้วพักเฉพาะมะลิ (cron และ gateway stop)", why="เข้าใจว่าแต่ละตัวมีสมุดนัดของตัวเอง แต่ใช้ gateway ตัวเดียวกัน และพักทีละตัวได้", see="งานของมะลิเดินเอง พอพักมะลิ เวลาล่าสุดหยุดนิ่ง ส่วนตัวอื่นยัง `running`"),
    dict(at=k("แพ็กมะลิ"), title="การทดลองที่ 7: แพ็กมะลิเป็นไฟล์เดียว (profile export)", why="เข้าใจว่าไฟล์แพ็กมีข้อมูลส่วนตัวอะไรบ้าง ก่อนส่งให้คนอื่น", see="ไม่มี `.env` ในไฟล์แพ็ก แต่มีความจำและประวัติแชต"),
    dict(at=k("เก็บบรรทัด token"), title="ตรวจหลักฐานของการทดลองที่ 1-7 (log และ token)", why="ยืนยันจากไฟล์จริงว่าสิ่งที่เห็นเกิดขึ้นจริง และรู้ว่าเสีย token ไปกับขั้นไหน", see="ไฟล์ `tokens.md` และไฟล์ log ของทั้งสองตัวใน `lab55\\results`"),
    dict(at=k("ลบฝาแฝด"), title="การทดลองที่ 8: ลบมะลิ แล้วกู้คืนจากไฟล์แพ็ก (profile delete และ import)", why="เข้าใจว่าการลบเอาไปทั้งบ้าน และพิสูจน์ว่าไฟล์แพ็กใช้เป็นไฟล์สำรองได้จริง", see="มะลิกลับมาพร้อมห้องแชตเดิม"),
    dict(at=k("ลบมะลิรอบสุดท้าย"), title="คืนค่าให้ Hermes: เอาทุกอย่างที่เพิ่มในบทนี้ออก", why="ให้เหลือ Hermes ตัวหลักตัวเดียวเหมือนก่อนเริ่มบท ของที่ทดลองจะได้ไม่ไปกวนบทถัดไป (เหลือไฟล์ผลใน `lab55`, ห้องแชต a3 ของ default และบรรทัด `multiplex_profiles` ซึ่งปล่อยไว้ได้)", see="`profile list` เหลือแค่ `default` และไม่มี `owner-note.txt` แล้ว"),
    dict(at=k("วางแบบให้คะแนน"), title="ให้คะแนนตัวเองและส่งผล", why="เช็กว่าเข้าใจแต่ละการทดลองจริงไหม และส่งผลจาก Windows มาอัปเดตบท", see="ไฟล์ `score.md`, `diff.md` และ `tokens.md` ครบ พร้อมส่งในข้อความเดียว"),
]
GH_EXTRA = ""
DESIGN = ("<b>(1) แยก profile เมื่อหน้าที่ต่างกัน:</b> ความจำและตัวตนไม่ปนกัน แต่ละตัวจึงจำเฉพาะเรื่องของตัวเอง · <b>(2) profile ไม่ใช่กำแพง:</b> ใช้จัดระเบียบได้ แต่ใช้กันความลับไม่ได้ · "
          "<b>(3) ส่งงานกันผ่านไฟล์:</b> เพราะทุกตัวเห็นไฟล์เดียวกัน จึงให้ตัวหนึ่งเขียนแล้วอีกตัวอ่านต่อได้ทันที เป็นฐานของทีมหลาย Hermes · <b>(4) ใส่ <code>-p</code> ทุกครั้ง:</b> ชัดกว่าการสลับตัวหลักที่ค้างไว้ · "
          "<b>(5) ตรวจก่อนส่งออก:</b> ไฟล์ export ไม่มี API key แต่มีประวัติแชตและความจำทั้งหมด")
CHECKLIST = ["เล่นภาพเดียวจบครบ และบอกได้ว่าอะไรแยก อะไรไม่แยก", "เห็นบ้านของ profile ใหม่ใน hermes-data\\profiles", "เทียบ a2 กับ a3: มะลิรู้ default ไม่รู้", "เห็นว่ามะลิอ่านไฟล์ของ default ได้", "เห็นความจำติดไปกับฝาแฝด", "สลับกลับ default แล้ว", "เห็นนาฬิกาของมะลิหยุดตอนพัก", "ตรวจไฟล์แพ็กแล้วไม่มี .env", "เก็บกวาดครบ และแปะ 3 ไฟล์กลับ"]
GOALS = ["สร้าง โคลน สลับ พัก ส่งออก กู้คืน และลบ profile ได้เอง", "บอกได้ว่าอะไรแยกตาม profile และอะไรใช้ร่วมกัน", "พิสูจน์ความจำแยกกันด้วยคำถามเดียวกัน 2 ตัว", "อธิบายได้ว่าทำไม profile ใช้กันความลับไม่ได้", "ตรวจไฟล์ export ก่อนส่งให้คนอื่นเป็น"]
PREREQ = "บท 13 (bind mount), บท 25 (โฟลเดอร์ hermes-data), บท 34 (SOUL.md ใน system prompt), บท 50 (sessions), บท 51 (memory), บท 53 (cron)"
FILES_MD = ["`hermes_cli/profiles.py:48`, `:51`, `:442`, `:997`, `:1086`, `:1090`, `:1098`, `:1310`, `:1340`, `:1699`, `:1954`, `:2107`, `:2118`, `:2149`",
            "`hermes_cli/main.py:431` · `hermes_cli/_parser.py:440` · `hermes_cli/profile_cmd.py:87` · `hermes_constants.py:208`, `:415` · `tools/memory_tool.py:38` · `agent/file_safety.py:545` · `tools/file_tools_write_guards.py:444`",
            "`gateway/run_profile_reconcile.py:341`, `:627` · `hermes_cli/gateway_multiplex_served.py:109` · `hermes_cli/gateway_profile_lifecycle.py:155`"]
OPEN_Q = ["คำตอบและ token เป็นของ mock: รอผลจริงบน Windows ว่า Claude จริงบันทึกความจำในครั้งเดียวไหม และ a3 จะตอบไม่ทราบโดยไม่ค้นอะไรไหม", "โฟลเดอร์ของ profile บนไดรฟ์ D: จะได้สิทธิ์ 755 เหมือนใน cloud ไหม (ยังไม่ยืนยัน) ถ้าไม่ใช่ แชตกับมะลิจะขึ้น `unsafe_control_permissions`"]
NOTES_TOP = ("> ผลตัวอย่างเป็นผลจริงจาก cloud (2026-12-23) กับ image v0.23.6 · **cloud ไม่มี API key จริง จึงใช้ mock server แทน Claude**: โฟลเดอร์ ความจำ cron export และ log เป็นของจริง แต่คำตอบและตัวเลข token เป็นของ mock\n"
             "> **เรียก Claude จริง 4 ครั้ง** · ท้ายบทแปะ `diff.md`, `tokens.md`, `score.md` ในข้อความเดียว · **ยังไม่ได้ทดสอบบน Windows**")
MERMAID = """flowchart TD
  C[คำสั่ง hermes] -->|มี -p| P[profiles/lab55-barista]
  C -->|ไม่มี -p| A{มี active_profile ไหม}
  A -->|มี| P
  A -->|ไม่มี| D[default = hermes-data]
  P --> G[gateway ตัวเดียว]
  D --> G
  G --> L[Claude]
  P --- M[(SOUL.md, MEMORY.md, state.db, cron, logs ของมะลิ)]
  D --- N[(SOUL.md, memories, state.db, cron, logs ของ default)]
  P -.->|read_file อ่านได้| W[(workspace/owner-note.txt)]
  D --- W
  P -->|profile export| X[(barista.tar.gz ไม่มี .env แต่มีความจำและแชต)]"""
QUIZ = [
    (2, "สอนมะลิให้จำแล้ว แต่ default ตอบว่าไม่ทราบ เพราะอะไร", ["Claude ลืม", "ต้อง restart gateway", "ความจำอยู่ในบ้านของแต่ละ profile", "ใช้คนละโมเดล"], f"กล่องที่ {k('ดูไฟล์ความจำ')} · <code>tools/memory_tool.py:38</code>"),
    (0, "มีไฟล์เงินเดือนที่ Hermes ตัวหนึ่งต้องห้ามอ่าน ทำยังไงถึงกันได้จริง", ["แยก container หรือใช้ sandbox ที่ไม่ mount ไฟล์นั้น", "สร้าง profile ใหม่", "เขียนใน SOUL.md ว่าห้ามอ่าน", "ใช้ profile use"], f"profile ไม่แยกสิทธิ์ไฟล์ · กล่องที่ {k(_A4)}"),
    (1, "ไฟล์จาก profile export มีอะไรติดไปบ้าง", ["API key กับ SOUL.md", "ความจำและประวัติแชต แต่ไม่มี .env", "แค่ config.yaml", "ไม่มีข้อมูลส่วนตัวเลย"], f"กล่องที่ {k('ดูว่าในไฟล์แพ็ก')} · <code>hermes_cli/profiles.py:2107</code>"),
    (3, "อยากสั่ง Hermes ตัวที่สองแค่ครั้งเดียว ใช้อะไร", ["profile use", "เปิด container ใหม่", "แก้ config.yaml", "ใส่ <code>-p ชื่อ</code> ในคำสั่งนั้น"], "หัวข้อ 2.2"),
]
LEARN = [("เรื่องที่จะเข้าใจ", ["profile = บ้าน 1 หลังของ Hermes 1 ตัว", "อะไรแยก (ตัวตน ความจำ แชต cron) และอะไรไม่แยก (gateway สิทธิ์ไฟล์)", "คำสั่งเลือกตัวจาก -p ก่อน แล้วค่อยดู active_profile"]),
         ("สิ่งที่จะลงมือทำเป็น", ["สร้างผู้ช่วยตัวที่สองที่มีบุคลิกและความจำของตัวเอง", "โคลน สลับ พัก และเรียกกลับ", "ส่งออกเป็นไฟล์ และตรวจของส่วนตัวก่อนส่งให้คนอื่น", "ดู log แยกตาม profile"])]
OUTCOMES = [(f"ขั้น {k(_A2)} เทียบ {k(_A3)}: คำถามเดียวกัน มะลิรู้ default ไม่รู้", "แยกผู้ช่วยตามงานหรือลูกค้า ความจำไม่ปนกัน"),
            (f"ขั้น {k(_A4)}: อ่านไฟล์ข้ามกันได้", "ให้หลายตัวส่งงานต่อกันผ่านไฟล์ แต่ไม่ใช้เก็บความลับ"),
            (f"ขั้น {k('ดูความจำของฝาแฝด')}: โคลนแล้วความจำติดไป", "ทำแม่แบบผู้ช่วยได้ แต่ล้างความจำก่อนแจก"),
            (f"ขั้น {k('ดูว่าในไฟล์แพ็ก')}: ไฟล์แพ็กมีประวัติแชต", "ตรวจไฟล์สำรองก่อนส่งให้คนอื่นทุกครั้ง")]
_n = lambda f: f"{json.loads(RESLINE[f])['tokens']['input']:,}"
AFTER = K.after(
    "ตัวเลขจาก <code>results\\tokens.md</code> ใน cloud (mock) · <b>ของคุณจะต่าง แต่ลำดับควรคล้ายกัน</b> · ช่อง <code>tokens.input</code> ของบรรทัด result",
    [("a4-peek (มะลิอ่านไฟล์)", _n("a4-peek"), "2 รอบ: ขอ read_file → ตอบ"),
     ("a1-remember (มะลิจด)", _n("a1-remember"), "2 รอบ: ขอ memory → ตอบ"),
     ("a2-barista (มะลิตอบจากความจำ)", _n("a2-barista"), "1 รอบ มี SOUL.md และความจำของมะลิเพิ่มใน prompt"),
     ("a3-default (default ตอบ)", _n("a3-default"), "1 รอบ"),
     ("profile, cron แบบ --no-agent, export", "0", "เป็นโค้ดล้วน ไม่เรียก Claude")],
    "การมีหลาย profile ไม่เพิ่ม token เอง สิ่งที่เพิ่มคือจำนวนรอบจาก tool · แต่ system prompt ของแต่ละตัวต่างกัน จึงแชร์ prompt cache กันได้ไม่เต็มที่ (ใน cloud a3 เป็น <code>cache_write</code> ล้วน) ต้องยืนยันกับผลจาก Windows",
    [("สั่ง <code>-p lab55-barista chat</code> ตอนพักอยู่ แล้วคำสั่งค้าง", "cloud", "gateway ไม่ดูแลตัวที่พัก จึงไม่มีใครรับงาน รอ 60 วินาทีแล้วยังไม่จบและไม่มี error", "เรียกกลับด้วย <code>gateway start</code> ก่อน ถ้าค้างแล้วกด Ctrl+C"),
     ("ข้อความตอนโคลนไม่บอกว่าเอาความจำมาด้วย", "cloud", "<code>_CLONE_SUBDIR_FILES</code> (<code>hermes_cli/profiles.py:51</code>) คัดลอก MEMORY.md และ USER.md", "ดูโฟลเดอร์ <code>memories</code> ของตัวใหม่ทุกครั้งหลังโคลน"),
     ("กู้คืนด้วย <code>profile import</code> แล้วแชตขึ้น <code>unsafe_control_permissions</code>", "cloud", "โฟลเดอร์ที่กู้มาได้สิทธิ์ 0777 Hermes จึงไม่ยอมต่อ gateway (<code>hermes_cli/gateway_runtime_discovery.py:94</code>)", "รัน <code>chmod go-w</code> ตามที่ข้อความบอก และใส่ API key ใหม่ เพราะไฟล์แพ็กไม่มี <code>.env</code>"),
     ("พักก่อนถึงรอบแรก แล้ว <code>cron runs</code> ว่าง", "cloud", "งานยังไม่เคยทำ ไม่ใช่ cron พัง", "รอให้มีรอบแรกก่อนพัก บทนี้จึงให้รอ 2 นาที"),
     ("ลบมะลิแล้วมี ERROR <code>Named profile home does not exist</code> ใน errors.log", "cloud", "งาน cron ทุก 1 นาทียังเดินอยู่พอดีตอนที่บ้านถูกลบ", "ข้ามได้ ถ้าไม่อยากให้เกิด ให้พักด้วย <code>gateway stop</code> ก่อนลบ"),
     ("<code>multiplex_profiles: true</code> ค้างใน config.yaml หลังลบ", "ข้อจำกัด", "Hermes เขียนให้เองตอนมีตัวที่สอง และไม่ลบออก", "ปล่อยไว้ได้ เหลือตัวเดียวก็ทำงานเหมือนเดิม"),
     ("profile ไม่กันการอ่านไฟล์ข้ามกัน", "ข้อจำกัด", "ทุกตัวรันเป็น user เดียวกันใน container เดียว และ read_file ห้ามแค่ไฟล์รหัส (<code>agent/file_safety.py:545</code>)", "ข้อมูลลับใช้ container แยกหรือ sandbox"),
     ("ข้อจำกัดของการทดลองใน cloud", "cloud", "ไม่มี API key จริง คำตอบและ token มาจาก mock", "รอผลจริงบน Windows แล้วแก้ตัวเลขในบท")],
    [("(ทุกแถวให้ทำก่อนกล่องลบฝาแฝด) ใช้โมเดลคนละตัวกับ default ด้วย <code>-p lab55-barista config set model.default ...</code>", "แต่ละ profile เลือกโมเดลเองได้", "บรรทัด <code>API call #</code> ช่อง <code>model=</code>"),
     ("แก้ MEMORY.md ของฝาแฝดใน VS Code แล้วถาม p2 ทั้งสองตัว", "หลังโคลนความจำแยกกันจริง", "ช่อง <code>text</code> ในบรรทัด result"),
     ("ให้มะลิเขียนไฟล์ แล้วให้ default อ่านต่อ", "ส่งงานกันผ่านไฟล์ได้ เป็นฐานของระบบหลาย Hermes", "ไฟล์ใน <code>hermes-data\\lab55</code>")])
finalize(B)
