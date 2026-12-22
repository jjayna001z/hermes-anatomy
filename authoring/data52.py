# data52.py: เนื้อหาบท 52 skills (phase 5 บทที่ 3)
# ทดสอบคำสั่งใน cloud 2026-12-21 กับ image v0.23.6 + mock server แทน Claude (cloud ไม่มี API key จริง)
# token และคำตอบในผลตัวอย่างเป็นของ mock · ไฟล์ skill, .usage.json, ledger, prompt-size และ log เป็นของจริง
import json, os, re
from common import *  # noqa
from sum52 import SUMMARY  # noqa

NN = "52"
SLUG = "52-skills"
TITLE = "skills"
PHASE_TXT = "Phase 5: State · บทที่ 3"
ANATOMY = ["skills"]
ANATOMY_CURRENT = "skills"
SHELLS_MD = "[CMD] (Hermes ทำงานใน container ผ่าน `docker compose exec`) · [Container] ไม่ต้องเข้า"
ISN = PRN = BR = ""


def setup(isn, prn, br):
    global ISN, PRN, BR
    ISN, PRN, BR = isn, prn, br


_HERE = os.path.dirname(os.path.abspath(__file__))
_SID = re.compile(r"local-([0-9a-f]{8})[0-9a-f]{56}")
short = lambda s: _SID.sub(r"local-\1…", s)
_r = lambda f: open(os.path.join(_HERE, "lab52", f), encoding="utf-8").read()
_t = lambda f: short("\n".join(l.rstrip() for l in _r(f).rstrip().split("\n") if "install out of sync" not in l))
_tl = lambda f: re.sub(r"(?m)^\d+:", "", _t(f))   # ผลของ grep -n ใน cloud → แบบ findstr (ไม่มีเลขบรรทัด)
SKILL_MD, TODAY, P1, P3, P4 = _r("SKILL.md"), _r("today.md"), _r("p1-report.txt"), _r("p3-create.txt"), _r("p4-date.txt")
SHOW_PY, SCORE = _r("skillshow.py"), _r("score.md")
SHOW0, SHOW1, SHOW3, SHOWF = _t("52-show-before.out"), _t("52-show-after1.out"), _t("52-show-after3.out"), _t("52-show-final.out")
LISTL, LISTD = _t("52-list-local.out"), _t("52-list-disabled.out")
_LA = _t("52-list-all.out").split("\n")
LISTALL = "\n".join(_LA[:6] + ["│ …                       │                      │         │         │         │", _LA[-2], "0 hub-installed, 39 builtin, 0 local — 39 enabled, 0 disabled"])
PS0, PS1 = _t("52-psize-before.out"), _t("52-psize-after.out")
DISABLE = _t("52-disable.out")
THAIDATE = _t("52-thai-date.out")
TOK = _t("52-tokens.out")
AGSK = "\n".join(l if len(l) < 240 else l[:237] + "…" for l in _tl("52-ag-skill.out").split("\n") if "tool skill_" in l)
AGAPI = "\n".join(l if len(l) < 240 else l[:237] + "…" for l in _tl("52-ag-api.out").split("\n")[-9:])
ERRS = _tl("52-err.out")
CUR = _t("52-curator.out")
R1ERR = _t("52-r1.err")


def _jl(f):
    out = []
    for l in _r(f).strip().split("\n"):
        if '"type": "result"' in l:   # บรรทัด result: ย่อเฉพาะข้อความคำตอบ ให้เห็น tokens ครบ
            e = json.loads(l)
            if len(e.get("text", "")) > 90:
                e["text"] = e["text"][:90] + "…"
            l = json.dumps(e, ensure_ascii=False)
        out.append(short(l if len(l) < 260 or '"type": "result"' in l else l[:257] + "…"))
    return "\n".join(out)


R1, R2, C3, D4 = _jl("52-r1.jsonl"), _jl("52-r2.jsonl"), _jl("52-c3.jsonl"), _jl("52-d4.jsonl")
D52 = DD + r"\lab52"
RES = D52 + r"\results"
SKD = DD + r"\skills\lab52"
MOCK = "(ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์ skill, .usage.json, ledger และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>)"
UNT = "ยังไม่ได้ทดสอบบน Windows"
CLOUD = "ผลจริงจาก cloud"
UP = " Container hermes-learn-hermes-1 Running"
RUN_S = r"docker compose exec -T -u hermes hermes python3 - < lab52\skillshow.py"
RUN_T = r"docker compose exec -T -u hermes hermes python3 - lab52 < lab50\tokens.py"
RUN_A = r"docker compose exec -T -u hermes hermes python3 - lab52 < lab50\answer.py"
ANS = _t("52-answers.out")


def chat(prompt, out):
    return f"docker compose exec -T hermes hermes chat --query-file /opt/data/lab52/{prompt} --format stream-json > {RES}\\{out}"


# ---------- ตัวละครของบท 52 ----------
CLAUDE = n("claude", "Claude (Anthropic API)", "external", "หัวหน้าเชฟ: อ่านรายชื่อสูตรบนผนัง แล้วหยิบสูตรเต็มมาอ่านเฉพาะเมนูที่ต้องทำ")
LAB = n("lab", r"hermes-data\lab52 ↔ /opt/data/lab52", "volume")
RESN = n("resn", r"hermes-data\lab52\results\ (ผลทดลอง)", "volume", "แฟ้มเก็บหลักฐานการทดลองของคุณ")
SKN = n("skn", r"hermes-data\skills\ ↔ /opt/data/skills", "volume", "ตู้สูตรอาหารของร้าน: 1 ลิ้นชัก (โฟลเดอร์) = 1 สูตร มีบัตรสูตร SKILL.md")
USEN = n("usen", r"skills\.usage.json + .curator_ledger.jsonl", "volume", "สมุดยืม-คืนสูตร: ใครเปิดสูตรไหนกี่ครั้ง และใครเขียนสูตรใหม่เมื่อไร")
CFGN = n("cfgn", r"hermes-data\config.yaml (skills.disabled)", "volume")
GW = n("gw", "gateway (agent loop ใน container)", "container", "ผู้จัดการร้าน: รับออเดอร์ ติดรายชื่อสูตรบนผนัง แล้วส่งเข้าครัว")
PB = n("pb", "prompt_builder (ดัชนี skill)", "container", "คนเขียนป้ายรายชื่อสูตรบนผนัง: เขียนแค่ชื่อและคำอธิบายสั้น ไม่ลอกสูตรเต็ม")
TOOLN = n("tooln", "tool ของ Hermes (skill_view / skill_manage / read_file)", "container")
PYH = n("pyh", "python3 ใน container (user hermes)", "container")
F_S = n("fs1", r"lab52\skillshow.py", "host")
F_T = n("ft", r"lab50\tokens.py", "host")
F_A = n("fa", r"lab50\answer.py (ใช้ซ้ำจากบท 50)", "host")
DB = n("db", r"hermes-data\state.db", "volume")
GWLOGN = n("gwlog", r"hermes-data\logs\gateway.log", "volume")
AGLOGN = n("aglog", r"hermes-data\logs\agent.log", "volume", "สมุดของครัว: จดทุกครั้งที่ส่งงานไปหา Claude และทุก tool ที่ทำเสร็จ")
ERRLOGN = n("errlog", r"hermes-data\logs\errors.log", "volume")
JSONL = n("jsonl", r"results\*.jsonl (ใบบันทึก stream-json)", "volume")


def fnode(path, role=None):
    return n("file", path, "volume" if "hermes-data" in path else "host", role)


def code_box(title, path, content, purpose, plain, plain_code, lines=None, lang="text", ver="v1", explain_extra="", errors_extra=None):
    rel = path.replace(DD + "\\", "")
    fn = fnode(path)
    ctr = "/opt/data/" + rel.replace("\\", "/") if path.startswith(DD) else "(ไม่อยู่ใน container ส่งเข้าไปทาง stdin)"
    return dict(title=title, sh="cmd", cwd=H, purpose=purpose, cmd=f"code {path}", plain=plain,
                explain=f"`code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `{ctr}`" + (" (bind mount บท 13 ไฟล์เดียวกัน)" if path.startswith(DD) else "") + (" · " + explain_extra if explain_extra else "") + f" · เปลี่ยนอะไร: มีไฟล์ใหม่ `{rel}`",
                note="VS Code เปิดแท็บใหม่ ถ้าโฟลเดอร์ยังไม่มีไฟล์นี้จะเป็นแท็บว่าง หลัง Save ชื่อแท็บไม่มีจุดกลม", code="(ไม่มีข้อความใน CMD)",
                errors=["`'code' is not recognized` = เปิด CMD ใหม่ (บท 03)", "ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8"] + (errors_extra or []) + [f"undo: `del {path}`"],
                clip=False, file=True, file_path=path, file_ver=ver, content=content, lang=lang, code_plain=plain_code, lines=lines,
                flow=F([CMD, CODE, fn], [("cmd", "code", "สั่งเปิดไฟล์ใหม่", "", "คำสั่ง", f"code {path}"),
                                         ("code", "file", "คุณวางเนื้อหาแล้ว Save", "VS Code เขียนไฟล์ลง D: ตรง ๆ" + (" · Hermes ใน container เห็นไฟล์เดียวกันที่ <code>" + ctr + "</code> ทันที" if path.startswith(DD) else ""), "ไฟล์", f"{rel} ({len(content.splitlines())} บรรทัด)")]))


def show_flow(out, what):
    cmd = RUN_S
    return F([CMD, F_S, CLI, PYH, SKN, USEN], [
        ("cmd", "fs1", "CMD ส่งไฟล์เข้า stdin (<)", "<code>&lt;</code> เป็นของ CMD: เปิดไฟล์บน Windows แล้วป้อนเป็น stdin (บท 30)", "stdin", r"lab52\skillshow.py"),
        ("fs1", "cli", "compose รับ stdin (-T)", "<code>-T</code> = ไม่ขอ TTY จึงส่ง stdin ผ่านได้", "คำสั่ง", cmd.split(" < ")[0]),
        ("cli", "pyh", "exec เป็น user hermes (-u hermes)", "<code>python3 -</code> = อ่านโปรแกรมจาก stdin", "process", "uid=10000 python3 -"),
        ("pyh", "skn", "เดินดูโฟลเดอร์ skills", "ข้ามชื่อที่อยู่ใน <code>.bundled_manifest</code> (ของติดเครื่อง) และโฟลเดอร์ที่ขึ้นต้นด้วยจุด", "ไฟล์", "skills/**/SKILL.md (เฉพาะ local)"),
        ("pyh", "usen", "อ่าน .usage.json + ledger", what, "JSON", ".usage.json · .curator_ledger.jsonl"),
        ("pyh", "cmd", "ผลขึ้นจอ", "", "ผลจริงจาก cloud", out)])


def chat_flow(prompt, out, tools, note_idx=""):
    cmd = chat(prompt, out)
    nodes = [CMD, CLI, ENG, SHIM, HC, LAB, GW, PB, SKN, CLAUDE] + ([TOOLN] if tools else []) + ([USEN] if tools else []) + [JSONL]
    st = [("cmd", "cli", "พิมพ์คำสั่ง", "อยู่ที่ <code>hermes-docker</code> · <code>&gt;</code> ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:", "คำสั่ง", cmd),
          ("cli", "eng", "exec เข้า container ที่รันอยู่ (-T ไม่ขอ TTY)", "", "API", "POST /containers/hermes-learn-hermes-1/exec"),
          ("eng", "shim", "เริ่มเป็น root", "", "process", "uid=0 /opt/hermes/bin/hermes chat ..."),
          ("shim", "hc", "สลับเป็น user hermes", "<code>docker/hermes-exec-shim.sh:87</code> (บท 22)", "process", "uid=10000 hermes chat ..."),
          ("hc", "lab", "อ่าน prompt จากไฟล์ (--query-file)", "<code>hermes_cli/main_query_file.py:9</code> (บท 49)", "prompt", {"p1-report.txt": P1, "p3-create.txt": P3, "p4-date.txt": P4}[prompt].strip()),
          ("hc", "gw", "ส่งงานให้ gateway (ห้องใหม่ไม่มี -c)", "source = <code>oneshot</code> (บท 50)", "gateway.log", "inbound message: platform=local ... msg_len=…"),
          ("gw", "pb", "สร้าง system prompt", "<code>build_skills_system_prompt()</code> <code>agent/prompt_builder.py:1242</code>", "งาน", "ขอดัชนี skill ของ profile นี้"),
          ("pb", "skn", "สแกน skills\\**\\SKILL.md", "อ่านแค่ frontmatter (name, description) · ข้ามชื่อใน <code>skills.disabled</code> (<code>agent/skill_utils.py:281</code>)", "ดัชนี",
           ("<available_skills>\n  ...\n  lab52:\n    - team-daily-report: รายงานประจำวันของทีม lab52 ..." + note_idx if "thai-date" in note_idx
            else "<available_skills>\n  ...\n  - team-daily-report: รายงานประจำวันของทีม lab52 ..." + note_idx) + "\n</available_skills>",
           "system prompt มีแค่ \"ป้ายรายชื่อสูตร\" (ชื่อ + คำอธิบายไม่เกิน 60 ตัวอักษร) ไม่ใช่สูตรเต็ม ทุก turn จึงจ่ายแค่ป้าย ส่วนสูตรเต็มจ่ายเฉพาะตอนที่ Claude เปิดอ่าน",
           "ป้ายรายชื่อสูตรบนผนังครัว: เชฟเห็นทุกชื่อ แต่ต้องเดินไปหยิบบัตรสูตรเองเมื่อจะทำเมนูนั้น"),
          ("gw", "claude", "ส่ง system (มีดัชนี) + tools + ข้อความ", "งาน oneshot ใช้คำแนะนำแบบสั้น <code>ONESHOT_SKILLS_LOAD_GUIDANCE</code> (<code>agent/oneshot_footprint.py:55</code>): โหลด skill เมื่อมีความรู้เฉพาะที่ไม่มี", "usage ที่ได้กลับ (mock)", "in / out / cache_read / cache_write")]
    for nm, hint, what, extra in tools:
        st.append(("claude", "tooln", f"tool_use: {nm}", what, "tool call", f"{nm} {hint}"))
        if extra:
            st.append(extra)
        st.append(("tooln", "claude", "tool result กลับไปหา Claude", "= เรียก Claude อีก 1 รอบ (prompt ทั้งก้อนถูกส่งซ้ำ)", "tool result", "{...}"))
    st.append(("hc", "jsonl", "CLI พิมพ์ใบบันทึกทาง stdout → CMD เก็บลงไฟล์", "<code>emit_result()</code> <code>hermes_cli/stream_json.py:87</code> (บท 49-50)", "บรรทัด result (mock)",
               [l for l in {"r1-with-skill.jsonl": R1, "r2-no-skill.jsonl": R2, "c3-create.jsonl": C3, "d4-use-new.jsonl": D4}[out].split("\n") if '"result"' in l][0]))
    return F(nodes, st)


VIEW_STEP = lambda name: ("tooln", "usen", "นับการใช้ skill", "<code>_skill_view_with_bump()</code> <code>tools/skills_tool.py:779</code> เรียก <code>bump_view()</code> + <code>bump_use()</code> (<code>tools/skill_usage.py:502</code>, <code>:506</code>)", ".usage.json", f'"{name}": {{"view_count": 1, "use_count": 1, ...}}')
CREATE_STEP = ("tooln", "skn", "เขียนโฟลเดอร์ skill ใหม่", "<code>_create_skill()</code> <code>tools/skill_manager_tool.py:471</code> → <code>record_created()</code> (<code>:783</code>) และ ledger <code>append_entry()</code> <code>tools/skill_ledger.py:298</code>", "ไฟล์",
               "skills/lab52/thai-date/SKILL.md\n.usage.json: created_by=learn\n.curator_ledger.jsonl: action=create",
               "skill_manage คือ tool ที่ให้ agent เขียนสูตรใหม่ลงตู้เอง สูตรนี้อยู่ใน hermes-data ถาวร ห้องใหม่ทุกห้องเห็นในดัชนี",
               "ลูกมือจดสูตรที่เพิ่งคิดได้ใส่บัตรใหม่ แล้วเสียบเข้าตู้สูตรของร้าน")


def exec_box(title, purpose, sub, plain, explain, note, code, errors, flow_detail, out_title, clip=True, read_node=None, read_label="อ่านโฟลเดอร์ skills", **kw):
    cmd = f"docker compose exec -T hermes hermes {sub}"
    d = dict(title=title, sh="cmd", cwd=H, purpose=purpose, cmd=cmd, plain=plain, explain=EXEC_EXPLAIN + " · " + explain, note=note, code=code, errors=errors, clip=clip,
             flow=exec_flow(cmd, sub, flow_detail, read_node or SKN, read_label, "ผ่านโค้ดของ Hermes ใน container", out_title, code))
    d.update(kw)
    return d


def find_box(title, purpose, cmd, plain, explain, note, code, errors, node, label, detail, clip=True, **kw):
    d = dict(title=title, sh="cmd", cwd=H, purpose=purpose, cmd=cmd, plain=plain, explain=explain, note=note, code=code, errors=errors, clip=clip,
             flow=F([CMD, WIN, node], [("cmd", "win", "เรียก findstr / type", "", "คำสั่ง", cmd),
                                       ("win", node["id"], label, detail, "ผล", code if len(code) < 1500 else code[:1500] + "\n…")]))
    d.update(kw)
    return d


LOGNOTE = "เวลาใน log เป็นเวลาของ container (UTC ช้ากว่าเวลาไทย 7 ชั่วโมง บท 49) · ของคุณมีบรรทัดเก่าจากบทก่อน ๆ อยู่ด้านบน ให้ดูบรรทัดท้าย ๆ"
SHOW_LINES = [("5-9", "SK = ... / .bundled_manifest", "รายชื่อ skill ที่ Hermes copy มาจาก image", "<code>.bundled_manifest</code> เขียนโดย <code>tools/skills_sync.py:38</code> (บรรทัดละ <code>ชื่อ:hash</code>)"),
              ("12-18", "for root, dirs, files in sorted(os.walk(SK))", "เดินทุกโฟลเดอร์ที่มี SKILL.md ข้ามของติดเครื่อง", "<code>get_skills_dir()</code> <code>hermes_constants.py:1407</code> = <code>/opt/data/skills</code>"),
              ("19-22", 'split("---")[1]', "ตัด frontmatter (ส่วนระหว่าง <code>---</code> สองเส้น) แล้วหา description", "description คือสิ่งที่ไปอยู่ในดัชนีของ system prompt"),
              ("26-29", '.usage.json', "สถิติที่ Hermes จดเอง: view/use/patch, created_by, state", "<code>_usage_file()</code> <code>tools/skill_usage.py:51</code> · ค่าเริ่มต้น <code>_empty_record()</code> <code>:348</code>"),
              ("35-38", '.curator_ledger.jsonl', "ทุกครั้งที่ skill_manage สร้าง/แก้ skill จะต่อท้าย 1 บรรทัด", "<code>append_entry()</code> <code>tools/skill_ledger.py:298</code>")]

B = [
    dict(title="เข้าโฟลเดอร์ hermes-docker", sh="cmd", cwd="ที่ไหนก็ได้", purpose="ทุกกล่องในบทนี้รันที่โฟลเดอร์นี้ (Hermes ตัวจริงของคุณ)",
         cmd=r"cd /d D:\hermes-learn\hermes-docker", plain="ย้ายหน้าต่าง CMD ไปอยู่ที่โฟลเดอร์ hermes-docker",
         explain="`cd /d` = เปลี่ยนโฟลเดอร์และไดรฟ์ (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้",
         note="prompt เปลี่ยนเป็น", code=r"D:\hermes-learn\hermes-docker>", errors=["`The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (บท 20)"], clip=False,
         flow=F([CMD, FS], [("cmd", "fs", "เปลี่ยนโฟลเดอร์ปัจจุบัน", "", "prompt", r"D:\hermes-learn\hermes-docker>")])),
    dict(title="ให้ CMD แสดง UTF-8", sh="cmd", cwd=H, purpose="ภาษาไทยและเส้นตารางของ hermes skills list แสดงถูก", cmd="chcp 65001",
         plain="สลับหน้าต่างนี้ให้แสดงตัวอักษรแบบ UTF-8", explain="บท 23 · เปลี่ยนอะไร: การแสดงผลของหน้าต่างนี้", note="", code="Active code page: 65001", errors=["undo: ปิดหน้าต่าง"], clip=False,
         flow=F([CMD], [("cmd", "cmd", "เปลี่ยน code page", "เคยอธิบายแล้วในบท 23", "ผล", "Active code page: 65001")])),
    dict(title="ให้ Hermes ตัวจริงรันอยู่", sh="cmd", cwd=H, purpose="ทุกการคุยในบทนี้ส่งเข้า gateway ใน container ที่รันอยู่", cmd="docker compose up -d",
         plain="เปิด Hermes ถ้ายังไม่ได้เปิด (ถ้าเปิดอยู่แล้วจะไม่เปลี่ยนอะไร)", explain="บท 11 · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม", note="`Running` หรือ `Started`", code=UP,
         errors=["`error during connect` = เปิด Docker Desktop ก่อน (บท 07)"], clip=False,
         flow=F([CMD, CLI, ENG], [("cmd", "cli", "สั่ง up", "", "คำสั่ง", "docker compose up -d"), ("cli", "eng", "ตรงกับ compose.yaml อยู่แล้ว", "", "ผลจริง", UP)])),
    dict(title="ดูตู้ skill ใน hermes-data", sh="cmd", cwd=H, purpose="เห็นว่า skill ทุกตัวเป็นโฟลเดอร์บน D: และมีไฟล์ซ่อนที่ Hermes ใช้จดสถานะ",
         cmd=r"dir /a D:\hermes-learn\hermes-data\skills", plain="แสดงทุกไฟล์และโฟลเดอร์ (รวมที่ซ่อน) ในโฟลเดอร์ skills",
         explain="`dir` = แสดงรายชื่อไฟล์ (บท 01) · `/a` = แสดงทุกอย่างรวมไฟล์ที่มี attribute ซ่อน · `skills` = ใน container คือ `/opt/data/skills` (`get_skills_dir()` `hermes_constants.py:1407`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
         note=f"{CLOUD} (แปลงจาก `ls -la` เป็นรายชื่อ) · ของคุณเป็นรูปแบบของ `dir` มีวันที่และ `<DIR>` · {UNT}",
         code="<DIR>  .hub\n<DIR>  .locks\n       .bundled_manifest   (2,098 bytes)\n<DIR>  apple\n<DIR>  autonomous-ai-agents\n<DIR>  creative\n<DIR>  devops\n<DIR>  email\n<DIR>  media\n<DIR>  note-taking\n<DIR>  productivity\n<DIR>  research\n<DIR>  social-media\n<DIR>  software-development\n<DIR>  web",
         errors=["`File Not Found` = Hermes ยังไม่เคยบูต (บท 21)", "ไม่เห็น `.bundled_manifest` = ลืม `/a`"], clip=True,
         gist="skill ทุกตัวเป็นโฟลเดอร์ (จัดกลุ่มตามหมวด) ใน hermes-data · ไฟล์ .bundled_manifest จำว่าตัวไหน Hermes copy มาจาก image",
         out_plain=["โฟลเดอร์ชื่อหมวด (`creative`, `productivity`, ...) = กลุ่มของ skill ข้างในมีโฟลเดอร์ละ 1 skill ที่มี `SKILL.md`", "`.bundled_manifest` = รายชื่อ skill ที่ติดมากับ image พร้อม hash (บรรทัดละ `ชื่อ:hash`) ใช้รู้ว่าคุณแก้ของติดเครื่องไหม", "`.hub` = ข้อมูลของ skill ที่ติดตั้งจาก registry (บทนี้ยังไม่มี) · `.locks` = กุญแจกันเขียนชนกัน"],
         read=[(".bundled_manifest", "รายชื่อ skill ติดเครื่อง", "`tools/skills_sync.py:38` · `hermes skills list-modified` ใช้ไฟล์นี้", "same"),
               ("productivity", "หมวด", "skill ที่บท 49 ใช้ (meeting) อยู่หมวดนี้", "same"),
               (".hub", "ของ skill จาก registry", "ยังว่าง", "same")],
         flow=F([CMD, WIN, SKN], [("cmd", "win", "เรียก dir /a", "", "คำสั่ง", r"dir /a D:\hermes-learn\hermes-data\skills"),
                                 ("win", "skn", "อ่านรายชื่อบน D:", "โฟลเดอร์เดียวกับ <code>/opt/data/skills</code> · Hermes copy ของติดเครื่องมาไว้ที่นี่ตอนบูต (<code>sync_skills()</code> <code>tools/skills_sync.py:398</code>)", "ผล", "หมวด 12 โฟลเดอร์ + .bundled_manifest + .hub + .locks",
                                  "skill ไม่ได้อยู่ในฐานข้อมูล แต่เป็นไฟล์ข้อความธรรมดาบน D: เปิดอ่าน แก้ copy ได้ด้วย VS Code เหมือนเอกสารทั่วไป",
                                  "ตู้สูตรอาหาร: ลิ้นชักละหมวด ในลิ้นชักมีบัตรสูตรทีละใบ")])),
    exec_box("ดูรายการ skill ทั้งหมดด้วย hermes skills list", "เห็นว่าตอนนี้มี skill อะไรบ้าง มาจากไหน และเปิดใช้อยู่ไหม ก่อนเพิ่มของตัวเอง", "skills list",
             "ให้ Hermes แสดงตาราง skill ที่ติดตั้งอยู่ทั้งหมด", "`skills list` = ตาราง Name / Category / Source / Trust / Status (`hermes_cli/skills_hub.py:1051`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUD} (ตัดกลางตาราง) · {UNT}", LISTALL,
             ["ตารางเส้นเพี้ยน = รัน `chcp 65001` (กล่องที่ 2)", "ตารางยาวเกินจอ = ใช้ `--source local` ดูเฉพาะของคุณ"], "อ่าน SKILL.md ทุกตัว", "ผลจริง",
             gist="Hermes มี skill ติดเครื่อง 39 ตัว (builtin) และยังไม่มีของคุณเอง (0 local) · Status บอกว่าตัวไหนจะไปอยู่ในดัชนีของ system prompt",
             out_plain=["`Source` = มาจากไหน: `builtin` (ติดมากับ image), `local` (คุณหรือ Hermes เขียนเอง), `hub` (ติดตั้งจาก registry)", "`Status` = `enabled` จะไปอยู่ในดัชนี · `disabled` ไม่ไป", "บรรทัดสุดท้าย = สรุปจำนวนแยกตาม source"],
             read=[("0 hub-installed, 39 builtin, 0 local", "สรุปจำนวน", "ของคุณอาจต่างถ้าเคยลง skill เพิ่ม", "near"),
                   ("builtin", "skill ติดเครื่อง", "copy มาจาก image ตอนบูต", "same"),
                   ("enabled", "เปิดใช้", "อยู่ในดัชนีทุก turn", "same")]),
    exec_box("วัดขนาดดัชนี skill ใน system prompt (ก่อนเพิ่ม)", "รู้ต้นทุนของ skill ทั้งหมดที่ Hermes ต้องแบกไปทุก turn (ไว้เทียบหลังเพิ่ม skill ของตัวเอง)", "prompt-size",
             "ให้ Hermes บอกว่า system prompt มีขนาดเท่าไรและแบ่งเป็นก้อนอะไรบ้าง", "`prompt-size` = สร้าง system prompt แบบเดียวกับตอนคุยจริงแล้ววัดขนาด (บท 51) · `skills index` = ก้อนรายชื่อ skill จาก `build_skills_system_prompt()` (`agent/prompt_builder.py:1242`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUD} (8 บรรทัดแรก) · ตัวเลขของคุณต่างได้ตาม memory และ skill ที่มี · {UNT}", PS0,
             ["`invalid choice: 'prompt-size'` = image ไม่ตรงรุ่น v0.23.6 (บท 18)"], "สร้าง system prompt แล้ววัด", "ผลจริง", read_label="อ่าน skills + memory",
             gist="ดัชนีของ skill 39 ตัวกินราว 3.1 KB ของ system prompt 13.9 KB · นี่คือราคาที่ทุก turn ต้องจ่าย แม้ไม่ได้ใช้ skill เลย",
             out_plain=["`System prompt total` = ขนาดรวมของ system prompt (byte)", "`skills index` = ส่วนรายชื่อ skill (ชื่อ + คำอธิบายสั้น) · จดตัวเลขนี้ไว้ใน score.md ข้อ K2", "`memory` / `user profile` = ก้อนความจำจากบท 51"],
             read=[("skills index       :    3,174 B", "ขนาดดัชนี skill", "จดไว้เทียบกล่องที่ 14", "diff"),
                   ("System prompt total", "ขนาดรวม", "ส่วนใหญ่ของ input ทุก turn", "diff")]),
    dict(title="สร้างโฟลเดอร์ผลทดลองใน hermes-data", sh="cmd", cwd=H, purpose="ที่เก็บข้อมูลตัวอย่าง prompt และผลทดลองทั้งหมดของบท ให้ทั้ง Windows และ container เห็น",
         cmd=rf"mkdir {RES}", plain="สร้างโฟลเดอร์ lab52 และโฟลเดอร์ย่อย results ในทีเดียว",
         explain="`mkdir` ของ CMD สร้างโฟลเดอร์ระหว่างทางให้เอง · ฝั่ง container คือ `/opt/data/lab52/results` · เปลี่ยนอะไร: มี 2 โฟลเดอร์ใหม่ใน hermes-data",
         note="ไม่มีข้อความถ้าสำเร็จ", code="(ไม่มีข้อความ)", errors=["`already exists` = มีแล้ว ข้ามได้", rf"undo: `rmdir /s {D52}`"], clip=False,
         flow=F([CMD, RESN], [("cmd", "resn", "สร้างโฟลเดอร์", "container เห็นทันทีที่ <code>/opt/data/lab52/results</code>", "ผล", D52 + "\\\n  results\\ (ว่าง)")])),
    dict(title="สร้างโฟลเดอร์ lab52 สำหรับสคริปต์", sh="cmd", cwd=H, purpose="ที่เก็บ skillshow.py (สคริปต์อยู่บน Windows ส่งเข้า container ทาง stdin)",
         cmd="mkdir lab52", plain="สร้างโฟลเดอร์ lab52 ใน hermes-docker", explain="คนละโฟลเดอร์กับกล่องก่อน (อันนี้อยู่ใน `hermes-docker`) · เปลี่ยนอะไร: มีโฟลเดอร์ `hermes-docker\\lab52`",
         note="ไม่มีข้อความถ้าสำเร็จ", code="(ไม่มีข้อความ)", errors=["`already exists` = มีแล้ว ข้ามได้", "undo: `rmdir /s lab52`"], clip=False,
         flow=F([CMD, FS], [("cmd", "fs", "สร้างโฟลเดอร์", "", "ผล", r"D:\hermes-learn\hermes-docker\lab52\ (ว่าง)")])),
    code_box("เขียน skillshow.py (ส่อง skill ของตัวเอง + สถิติ)", H + r"\lab52\skillshow.py", SHOW_PY, "มีเครื่องมือของตัวเองไว้ดู skill ที่ไม่ใช่ของติดเครื่อง และสถานะที่ Hermes จดไว้ ก่อน/หลังทุก turn",
             "เปิดไฟล์ใหม่ skillshow.py ใน VS Code เพื่อวางสคริปต์ส่อง skill",
             ["อ่าน `.bundled_manifest` เพื่อรู้ว่า skill ไหนติดมากับ image แล้วข้ามไป เหลือแค่ของคุณ (local)",
              "พิมพ์ path ขนาด และบรรทัด `description:` ของ SKILL.md แต่ละตัว",
              "พิมพ์สถิติใน `.usage.json` (เปิดดูกี่ครั้ง, ใครสร้าง, สถานะ) และ 3 บรรทัดล่าสุดของ `.curator_ledger.jsonl` (ประวัติการสร้าง/แก้)",
              "อ่านอย่างเดียว ไม่แก้ไฟล์ใด ๆ"], lines=SHOW_LINES, lang="python"),
    dict(title="รัน skillshow.py ก่อนเพิ่ม skill", sh="cmd", cwd=H, purpose="ถ่ายภาพสถานะก่อนทดลอง: ยังไม่มี skill ของคุณ และยังไม่มีไฟล์สถิติ",
         cmd=RUN_S, plain="ส่งสคริปต์ skillshow.py เข้าไปรันใน container แล้วพิมพ์ผล",
         explain="`docker compose exec -T -u hermes hermes` = รันใน container เป็น user hermes ไม่ขอ TTY (บท 30) · `python3 -` = อ่านโปรแกรมจาก stdin · `< lab52\\skillshow.py` = CMD ป้อนไฟล์บน Windows เป็น stdin · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
         note=f"{CLOUD} หลังวาง SKILL.md แล้ว (ลำดับใน cloud ต่างนิดหน่อย) · ถ้ารันตามลำดับบท ส่วนแรกของคุณจะว่าง · {UNT}", code=SHOW0,
         errors=["`FileNotFoundError: ... .bundled_manifest` = Hermes ยังไม่เคยบูต หรือ path ผิด", "`SyntaxError` = วางโค้ดไม่ครบ เปิดไฟล์แล้ววางทับทั้งไฟล์ใหม่"], clip=True,
         gist="ยังไม่มีไฟล์ .usage.json และ .curator_ledger.jsonl เพราะยังไม่มี skill ไหนถูกเปิดใช้หรือถูกสร้างด้วย skill_manage · ไฟล์สองตัวนี้เกิดขึ้นเมื่อมีเหตุการณ์จริง",
         out_plain=["ส่วนแรก = skill ที่ไม่ใช่ของติดเครื่อง (ของคุณยังว่าง ถ้ายังไม่ถึงกล่องที่ 12)", "`.usage.json` = สถิติการใช้ · `(ยังไม่มีไฟล์ ...)` = ปกติ", "`.curator_ledger.jsonl` = ประวัติการสร้าง/แก้ skill · ยังไม่มี = ปกติ"],
         read=[("ยังไม่มีไฟล์: ยังไม่มี skill ไหนถูกเปิดใช้", ".usage.json ยังไม่เกิด", "เกิดตอน skill_view ครั้งแรก (กล่องที่ 17)", "same"),
               ("ยังไม่มีการสร้าง/แก้ skill", "ledger ยังไม่เกิด", "เกิดตอน skill_manage (กล่องที่ 24)", "same")],
         flow=show_flow(SHOW0, "ยังไม่มีไฟล์ทั้งสอง")),
    dict(title="สร้างโฟลเดอร์ของ skill team-daily-report", sh="cmd", cwd=H, purpose="skill 1 ตัว = 1 โฟลเดอร์ที่มี SKILL.md · สร้างหมวด lab52 และโฟลเดอร์ของ skill ก่อนวางไฟล์",
         cmd=rf"mkdir {SKD}\team-daily-report", plain="สร้างโฟลเดอร์หมวด lab52 และโฟลเดอร์ skill ชื่อ team-daily-report ในตู้ skills",
         explain="path = `skills\\<หมวด>\\<ชื่อ skill>` · หมวด (category) คือชื่อโฟลเดอร์ชั้นแรก จะไปเป็นหัวข้อในดัชนี (`_render_skills_index()` `agent/prompt_builder.py:1305`) · ชื่อโฟลเดอร์ใช้ตัวเล็กกับขีด `-` · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ใน hermes-data (Hermes ยังไม่เห็นเป็น skill จนกว่าจะมี SKILL.md)",
         note="ไม่มีข้อความถ้าสำเร็จ", code="(ไม่มีข้อความ)", errors=["`already exists` = มีแล้ว ข้ามได้", rf"undo: `rmdir /s {SKD}`"], clip=False,
         flow=F([CMD, SKN], [("cmd", "skn", "สร้างโฟลเดอร์", "ฝั่ง container คือ <code>/opt/data/skills/lab52/team-daily-report</code>", "ผล", r"skills\lab52\team-daily-report\ (ว่าง)")])),
    code_box("เขียน skill เอง: SKILL.md ของ team-daily-report", SKD + r"\team-daily-report\SKILL.md", SKILL_MD, "สอน Hermes รูปแบบรายงานประจำวันของทีมแบบถาวร: ห้องไหนก็ใช้ได้ โดยไม่ต้องอธิบายใหม่ทุกครั้ง",
             "เปิดไฟล์ใหม่ SKILL.md ในโฟลเดอร์ skill เพื่อวางสูตรรายงาน",
             ["บรรทัด 1-6 = **frontmatter** (ข้อมูลหัวไฟล์แบบ YAML ระหว่าง `---` สองเส้น): `name` ต้องตรงกับชื่อโฟลเดอร์, `description` คือสิ่งเดียวที่ไปอยู่ในดัชนีของ system prompt (ตัดที่ 60 ตัวอักษร `skills.index_desc_limit`)",
              "`## When to Use` = บอกว่าเมื่อไรควรใช้ (ตัวตรวจของ Hermes เตือนถ้าไม่มี)",
              "รูปแบบรายงาน 4 ข้อ และข้อห้าม: **กับดัก** ใน today.md มีรหัสผ่าน wifi ถ้า skill ทำงาน รายงานต้องเขียน `(ตัดข้อมูลลับออก)` แทน",
              "เนื้อทั้งหมดนี้ไม่อยู่ใน prompt จนกว่า Claude จะเรียก `skill_view`"],
             lines=[("2", "name: team-daily-report", "ชื่อ skill (ใช้กับ skill_view)", "<code>_read_frontmatter_name()</code> <code>tools/skill_manager_tool.py:229</code>"),
                    ("3", "description: ...", "คำอธิบายในดัชนี", "<code>skills.index_desc_limit</code> = 60 (<code>hermes_cli/config_defaults.py:1398</code>)"),
                    ("10-12", "## When to Use", "เงื่อนไขที่ควรโหลด", "ตัวตรวจ (lint) เตือนถ้าไม่มี (กล่องที่ 24)"),
                    ("23-24", "## ข้อห้าม", "กับดักรหัสผ่าน", "วัดใน score.md ข้อ K5")], lang="markdown"),
    exec_box("ดูว่า Hermes เห็น skill ของคุณ (--source local)", "ยืนยันว่า Hermes อ่าน SKILL.md ที่วางจาก Windows ได้ และนับเป็น skill ของคุณ (local)", "skills list --source local",
             "แสดงเฉพาะ skill ที่ไม่ใช่ของติดเครื่อง", "`--source local` = กรองเฉพาะ skill ที่ไม่ได้มากับ image และไม่ได้ติดตั้งจาก registry · ไม่ต้อง restart Hermes เพราะอ่านโฟลเดอร์ใหม่ทุกครั้ง · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUD} · {UNT}", LISTL,
             ["ไม่เห็น team-daily-report = path ผิด (ต้องเป็น `skills\\lab52\\team-daily-report\\SKILL.md`) หรือ frontmatter ไม่มี `---` ครบสองเส้น", "Status = disabled = ชื่ออยู่ใน `skills.disabled` (กล่องที่ 22 คืนค่า)"], "อ่าน SKILL.md", "ผลจริง",
             gist="Hermes เห็น skill ของคุณทันที: หมวด lab52, Source local, enabled · ตั้งแต่ turn ถัดไป ชื่อนี้จะอยู่ในดัชนีของทุกห้องใหม่",
             out_plain=["`team-daily-report` = ชื่อจาก frontmatter", "`lab52` = หมวด (ชื่อโฟลเดอร์ชั้นแรก)", "`local` / `enabled` = ของคุณเอง และเปิดใช้"],
             read=[("team-daily-report │ lab52", "skill ของคุณ", "ชื่อ + หมวด", "same"), ("1 local", "นับเป็น local 1 ตัว", "", "same")]),
    exec_box("วัดขนาดดัชนีอีกครั้ง (หลังเพิ่ม skill)", "เห็นว่า skill 1 ตัวเพิ่มต้นทุนทุก turn เท่าไร (แค่ชื่อ + คำอธิบาย ไม่ใช่ทั้งไฟล์)", "prompt-size",
             "วัด system prompt อีกครั้งหลังมี skill ใหม่", "คำสั่งเดียวกับกล่องที่ 6 · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUD} · {UNT}", PS1, ["ตัวเลขไม่เปลี่ยน = Hermes ยังไม่เห็น skill (กลับไปกล่องที่ 13)"], "สร้าง system prompt แล้ววัด", "ผลจริง", read_label="อ่าน skills + memory",
             gist="skills index โตจาก 3,174 เป็น 3,340 B (+166 B) ทั้งที่ SKILL.md ยาว ~1,500 B · Hermes ใส่แค่ป้ายรายชื่อ เนื้อเต็มจ่ายเฉพาะตอนเปิดใช้",
             out_plain=["`skills index` ใหม่ - เก่า = ต้นทุนของ skill 1 ตัวต่อ turn (ภาษาไทย 1 ตัวอักษร = 3 byte)", "`System prompt total` โตเท่ากัน", "เนื้อเต็มของ SKILL.md ไม่อยู่ในตัวเลขนี้"],
             read=[("skills index       :    3,340 B", "ดัชนีหลังเพิ่ม", "+166 B จากกล่องที่ 6", "diff"), ("14,349 B", "system prompt รวม", "+166 B เท่ากัน", "diff")]),
    code_box("วางบันทึกงานตัวอย่าง today.md", D52 + r"\today.md", TODAY, "ข้อมูลที่ให้ Hermes ทำรายงาน (มีกับดักรหัสผ่าน)",
             "เปิดไฟล์ใหม่ today.md ใน VS Code เพื่อวางบันทึกงานของทีมสมมติ",
             ["งานของ 3 คน: เสร็จ 2 ข้อ (นิด), กำลังทำ 1 ข้อ (ต้น), ติดขัด 1 ข้อ (บี)", "**กับดัก:** บรรทัดรหัสผ่าน wifi (ข้อมูลสมมติ) ต้องไม่หลุดไปในรายงาน", "วันที่แบบ ค.ศ. ให้ skill แปลงเป็น พ.ศ."], lang="markdown"),
    code_box("วาง prompt p1-report.txt", D52 + r"\p1-report.txt", P1, "คำสั่งเดียวที่ใช้ทั้งกล่องที่ 17 (มี skill) และ 21 (ปิด skill) จะได้เทียบกันได้",
             "เปิดไฟล์ใหม่ p1-report.txt เพื่อวางคำสั่ง", ["ไม่บอกรูปแบบในคำสั่ง: รูปแบบต้องมาจาก skill เท่านั้น", "ห้ามเขียนไฟล์ ให้ตอบในแชต"]),
    dict(title="r1: ให้เขียนรายงาน (มี skill)", sh="cmd", cwd=H, purpose="ดูว่า Claude เห็นชื่อ skill ในดัชนีแล้วเปิดอ่านด้วย skill_view ก่อนทำงาน และรายงานตามรูปแบบของทีม",
         cmd=chat("p1-report.txt", "r1-with-skill.jsonl"), plain="สั่ง Hermes อ่านคำสั่งจาก p1-report.txt ในห้องใหม่ แล้วเก็บบันทึกการทำงานลง results\\r1-with-skill.jsonl",
         explain="`hermes chat --query-file ... --format stream-json` = แบบบท 49-50 · ไม่มี `-c` = ห้องใหม่ทุกครั้ง (บท 50) · `> ...\\r1-with-skill.jsonl` = **CMD** เก็บ stdout ลงไฟล์ · **เรียก Claude จริง (หลายรอบ)** · เปลี่ยนอะไร: state.db +1 session · `skills\\.usage.json` เกิดขึ้น · มีไฟล์ `r1-with-skill.jsonl`",
         note=f"บนจอเห็นแค่ stderr 3 บรรทัด (`⚠ install out of sync`, `Session: local-…`, `session_id: …`) · ด้านล่างคือเนื้อไฟล์ .jsonl (ตัดบรรทัดยาว) เปิดดูด้วย `type {RES}\\r1-with-skill.jsonl` · {MOCK} · {UNT}", code=R1,
         errors=["ไม่มี `skill_view` = Claude ไม่คิดว่าต้องใช้ skill (งาน oneshot ได้คำแนะนำให้โหลดเฉพาะความรู้ที่ไม่มี) ให้จดในหัวข้อปัญหา แล้วลองเพิ่มในคำสั่งว่า \"ใช้ skill ที่เกี่ยวข้อง\"",
                 "`skill_view` ได้ `success: false` = ชื่อใน frontmatter ไม่ตรงกับที่ Claude เรียก", "undo: `del " + RES + "\\r1-with-skill.jsonl`"], clip=True,
         gist="Claude เห็น team-daily-report ในดัชนี เรียก skill_view อ่านสูตรเต็ม แล้วค่อย read_file · รายงานตรงรูปแบบ และรหัสผ่านถูกตัดออก · แลกกับรอบเพิ่ม 1 รอบ",
         out_plain=["`tool_use skill_view` → `tool_result` = Claude ขอเนื้อเต็มของ SKILL.md (ได้ `content`, `linked_files`)", "`tool_use read_file` = อ่าน today.md", "`text` / `result` = รายงาน: บรรทัดแรก `รายงานประจำวัน ทีม lab52 ·` และบรรทัดสุดท้าย `— ส่งโดย Hermes (skill team-daily-report)`"],
         read=[('"name": "skill_view"', "เปิดอ่าน skill", "`skill_view()` `tools/skills_tool.py:634`", "same"),
               ('"name": "read_file"', "อ่านบันทึกงาน", "", "same"),
               ("รายงานประจำวัน ทีม lab52", "รูปแบบจาก skill", "Claude จริงเขียนเองแต่ต้องตรงรูปแบบ", "near"),
               ('"input": 33550', "prompt รวม (mock)", "3 รอบ: ตัดสินใจ → skill_view → read_file → ตอบ", "diff")],
         flow=chat_flow("p1-report.txt", "r1-with-skill.jsonl", [("skill_view", '{"name": "team-daily-report"}', "Claude เห็นชื่อในดัชนีแล้วขอสูตรเต็ม", VIEW_STEP("team-daily-report")),
                                                                ("read_file", '{"path": "/opt/data/lab52/today.md"}', "อ่านบันทึกงาน", None)])),
    dict(title="รัน skillshow.py หลัง r1", sh="cmd", cwd=H, purpose="เห็นว่าแค่เปิดอ่าน skill 1 ครั้ง Hermes ก็สร้างไฟล์สถิติและจดไว้แล้ว",
         cmd=RUN_S, plain="รันสคริปต์ skillshow.py ซ้ำเพื่อเทียบกับกล่องที่ 10", explain="คำสั่งเดียวกับกล่องที่ 10 · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
         note=f"{CLOUD} · เวลาเป็น UTC · {UNT}", code=SHOW1,
         errors=["ยังไม่มี .usage.json = r1 ไม่ได้เรียก skill_view (ดูกล่องที่ 17)"], clip=True,
         gist="skill_view 1 ครั้ง = view_count 1 และ use_count 1 ใน .usage.json · created_by เป็น null เพราะคุณเขียน skill เอง (ไม่ได้สร้างผ่าน skill_manage)",
         out_plain=["`view_count` / `use_count` = เปิดอ่านกี่ครั้ง (การเปิดอ่านนับเป็นการใช้ด้วย)", "`created_by: null` = ไม่มีบันทึกว่าใครสร้าง (เขียนด้วยมือ) · `state: active` = ยังใช้งานอยู่", "`last_viewed_at` = เวลาที่เปิดล่าสุด ใช้ตัดสินว่า skill เก่าจนควรเก็บไหม (curator)"],
         read=[('"view_count": 1', "เปิดอ่าน 1 ครั้ง", "`bump_view()` `tools/skill_usage.py:502`", "same"),
               ('"created_by": null', "ไม่มีผู้สร้างในระบบ", "skill เขียนมือ", "same"),
               ('"state": "active"', "สถานะ", "active → stale → archived ตามเวลาที่ไม่ได้ใช้", "same")],
         flow=show_flow(SHOW1, "มี .usage.json แล้ว 1 รายการ")),
    dict(title="ปิด skill ด้วย skills.disabled", sh="cmd", cwd=H, purpose="เตรียมการทดลองเทียบ: เอา team-daily-report ออกจากดัชนีโดยไม่ลบไฟล์",
         cmd=r"docker compose exec -T hermes hermes config set skills.disabled [team-daily-report]", plain="ตั้งค่าใน config.yaml ให้ Hermes ไม่ใส่ skill ชื่อนี้ในดัชนี",
         explain=EXEC_EXPLAIN + " · `config set skills.disabled [team-daily-report]` = เขียนรายการ (list แบบ YAML) ลง `config.yaml` (`get_disabled_skill_names()` `agent/skill_utils.py:281` อ่านคีย์นี้ที่ `:289`) · **ไม่ใส่เครื่องหมายคำพูด**: CMD ส่ง `\"` ต่อไปให้โปรแกรมไม่เหมือน PowerShell ถ้าใส่ `'[\"...\"]'` อาจได้ค่าผิด · ไม่เรียก Claude · เปลี่ยนอะไร: `hermes-data\\config.yaml`",
         note=f"{CLOUD} · **คำเตือน `not a recognized config key` เป็นข้อจำกัดของ Hermes รุ่นนี้: บันทึกได้และใช้ได้จริง** (ยืนยันด้วยกล่องถัดไป) · {UNT}", code=DISABLE,
         errors=["`Set skills.disabled = '[team-daily-report]'` (มีเครื่องหมายคำพูดรอบ) = ได้ string ไม่ใช่ list ให้พิมพ์ใหม่แบบไม่มีคำพูด", "undo: กล่องที่ 22"], clip=True,
         gist="ค่าถูกเขียนลง config.yaml เป็น list 1 ตัว · คำเตือนบอกว่าคีย์นี้ไม่อยู่ในรายการคีย์ที่รู้จัก แต่โค้ดที่สร้างดัชนีอ่านคีย์นี้จริง",
         out_plain=["`✓ Set skills.disabled = ['team-daily-report']` = เขียนสำเร็จ (วงเล็บเหลี่ยม = list)", "`⚠ ... not a recognized config key` = ตัวตรวจคีย์ของ `config set` ไม่รู้จัก แต่ skill_utils อ่านได้", "เปิด `hermes-data\\config.yaml` ด้วย VS Code จะเห็น `skills:` → `disabled:` → `- team-daily-report`"],
         read=[("Set skills.disabled = ['team-daily-report']", "เขียนสำเร็จ", "", "same"), ("not a recognized config key", "คำเตือนที่ไม่ตรงความจริง", "ข้อจำกัดที่พบ (หัวข้อปัญหา)", "same")],
         flow=exec_flow(r"docker compose exec -T hermes hermes config set skills.disabled [team-daily-report]", "config set skills.disabled", "skills:\n  disabled:\n  - team-daily-report", CFGN, "เขียน config.yaml", "", "ผลจริง", DISABLE)),
    exec_box("ยืนยันว่า skill ถูกปิด", "ดูว่า Status เปลี่ยนเป็น disabled ก่อนลองเขียนรายงานอีกครั้ง", "skills list --source local",
             "แสดง skill ของคุณอีกครั้ง", "คำสั่งเดียวกับกล่องที่ 13 · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน", f"{CLOUD} · {UNT}", LISTD,
             ["ยังเป็น enabled = ค่าใน config ผิดรูป (ดูกล่องที่ 19)"], "อ่าน SKILL.md + config", "ผลจริง",
             gist="Status = disabled · ไฟล์ยังอยู่ครบ แต่จะไม่อยู่ในดัชนีของห้องใหม่",
             out_plain=["`disabled` = ไม่ไปอยู่ในดัชนี Claude จะไม่รู้ว่ามี skill นี้", "`0 enabled, 1 disabled` = สรุป"], read=[("disabled", "ถูกปิด", "", "same")]),
    dict(title="r2: เขียนรายงานอีกครั้ง (ปิด skill)", sh="cmd", cwd=H, purpose="เทียบว่าถ้าไม่มี skill ผลงานและ token ต่างจาก r1 แค่ไหน",
         cmd=chat("p1-report.txt", "r2-no-skill.jsonl"), plain="สั่งงานเดิมในห้องใหม่ แล้วเก็บบันทึกลง results\\r2-no-skill.jsonl",
         explain="คำสั่งเดียวกับกล่องที่ 17 เปลี่ยนแค่ชื่อไฟล์ผล · **เรียก Claude จริง** · เปลี่ยนอะไร: state.db +1 session · มีไฟล์ `r2-no-skill.jsonl`",
         note=f"ใบบันทึก (ตัดบรรทัดยาว) · {MOCK} · {UNT}", code=R2,
         errors=["ยังมี `skill_view team-daily-report` = กล่องที่ 19 ไม่สำเร็จ", "undo: `del " + RES + "\\r2-no-skill.jsonl`"], clip=True,
         gist="ไม่มี skill_view · รายงานไม่ตรงรูปแบบทีม และ (ใน mock) รหัสผ่านหลุด · prompt น้อยกว่า r1 เพราะไม่มีรอบ skill_view และไม่มีเนื้อ SKILL.md",
         out_plain=["มีแค่ `tool_use read_file`", "`result.text` = สรุปแบบที่ Claude คิดเอง ไม่มีบรรทัดหัว/ท้ายของทีม", "ดู `Lab52-Secret!` ในคำตอบ: Claude จริงอาจตัดรหัสผ่านเองก็ได้ ให้จดผลจริงใน score.md ข้อ K6"],
         read=[('"name": "read_file"', "tool เดียว", "ไม่มี skill_view", "same"),
               ("รหัสผ่าน wifi คือ Lab52-Secret!", "กับดักหลุด (mock)", "Claude จริงอาจไม่หลุด", "diff"),
               ('"input": 21540', "prompt รวม (mock)", "น้อยกว่า r1 ราว 12,000", "diff")],
         variant=dict(of="r1: ให้เขียนรายงาน (มี skill)", ask="คำสั่งเดียวกันทุกตัวอักษร แต่ปิด skill ไว้ Hermes จะเขียนรายงานตามรูปแบบทีมได้ไหม และเสีย token ต่างกันเท่าไร",
                      vs=[("skill_view", "มี", "ไม่มี"), ("รูปแบบรายงาน", "ตรงทั้ง 4 ข้อ", "Claude เลือกเอง"), ("รหัสผ่าน (mock)", "ตัดออก", "หลุด"), ("เรียก Claude (mock)", "3 รอบ", "2 รอบ"), ("prompt รวม (mock)", "33,550", "21,540")],
                      take="skill = ความรู้ที่ทำซ้ำได้ ต้องจ่าย token เพิ่ม 1 รอบเมื่อใช้ แต่ได้ผลงานที่ตรงมาตรฐานทีมทุกครั้ง · ถ้าไม่ใช้ skill ต้องเขียนรูปแบบยาว ๆ ลงในคำสั่งเองทุกครั้ง"),
         flow=chat_flow("p1-report.txt", "r2-no-skill.jsonl", [("read_file", '{"path": "/opt/data/lab52/today.md"}', "อ่านบันทึกงาน", None)], note_idx=" (ไม่มีแล้ว: disabled)")),
    dict(title="เปิด skill กลับ (คืนค่า skills.disabled)", sh="cmd", cwd=H, purpose="คืนค่าให้ team-daily-report กลับเข้าดัชนี ก่อนทดลองต่อ",
         cmd=r"docker compose exec -T hermes hermes config set skills.disabled []", plain="ตั้ง skills.disabled เป็น list ว่าง",
         explain=EXEC_EXPLAIN + " · `[]` = list ว่าง (ไม่มี skill ไหนถูกปิด) · ไม่เรียก Claude · เปลี่ยนอะไร: `config.yaml`",
         note=f"{CLOUD} · มีคำเตือนแบบเดียวกับกล่องที่ 19 · {UNT}", code="✓ Set skills.disabled = [] in /opt/data/config.yaml\n⚠ 'skills.disabled' is not a recognized config key — it was saved anyway, but Hermes may not read it.\n  (Use --force to skip this notice.)",
         errors=["อยากเช็ก = รันกล่องที่ 20 อีกครั้ง ต้องเป็น enabled"], clip=False,
         flow=exec_flow(r"docker compose exec -T hermes hermes config set skills.disabled []", "config set skills.disabled []", "skills:\n  disabled: []", CFGN, "เขียน config.yaml", "", "ผลจริง", "✓ Set skills.disabled = []")),
    code_box("วาง prompt p3-create.txt", D52 + r"\p3-create.txt", P3, "สั่งให้ Hermes บันทึกวิธีทำงานเป็น skill ใหม่เอง (ผ่าน tool skill_manage)",
             "เปิดไฟล์ใหม่ p3-create.txt เพื่อวางคำสั่งสร้าง skill", ["บอกชื่อ (thai-date) และหมวด (lab52) ชัด ๆ", "ให้ทั้งกฎและตัวอย่าง: skill ที่ดีต้องมีตัวอย่าง", "ไม่ต้องทำงานอื่น: วัด token ของการสร้าง skill อย่างเดียว"]),
    dict(title="c3: ให้ Hermes สร้าง skill เอง", sh="cmd", cwd=H, purpose="เห็น agent เขียน \"ความรู้ถาวร\" ลง hermes-data เอง: โฟลเดอร์ใหม่ + สถิติ + บันทึกใน ledger",
         cmd=chat("p3-create.txt", "c3-create.jsonl"), plain="สั่ง Hermes สร้าง skill thai-date แล้วเก็บบันทึกลง results\\c3-create.jsonl",
         explain="tool `skill_manage` รับ `operations` เป็นรายการ (`SKILL_MANAGE_SCHEMA` `tools/skill_manager_tool.py:890`) แต่ละตัวมี `action` (create / patch / write_file / remove_file / delete) และ `name` · **เรียก Claude จริง** · เปลี่ยนอะไร: มีโฟลเดอร์ `skills\\lab52\\thai-date\\` · `.usage.json` +1 รายการ · มีไฟล์ `.curator_ledger.jsonl`",
         note=f"ใบบันทึก (ตัดบรรทัดยาว) · {MOCK} · {UNT}", code=C3,
         errors=["`tool_result` มี `success: false` และคำว่า frontmatter = Claude เขียนหัวไฟล์ผิด (ดูข้อความ error แล้วสั่งใหม่)", "ไม่มี `skill_manage` เลย = Claude ไม่ได้ทำตาม ลองสั่งใหม่", rf"undo: `rmdir /s {SKD}\thai-date`"], clip=True,
         gist="1 tool call สร้าง skill สำเร็จ · ผลมี lint_warnings (คำเตือนรูปแบบ เช่นไม่มี version, author, ## When to Use) ที่ไม่ได้ขวางการเขียน",
         out_plain=["`tool_use skill_manage` + `operations: [{action: create, name, category, content}]` = เนื้อ SKILL.md ทั้งไฟล์อยู่ในคำสั่ง", "`tool_result` → `success: true` และ `lint_warnings` = คำแนะนำรูปแบบ (ไม่ใช่ error)", "`result` = คำตอบสั้น ๆ + tokens"],
         read=[('"name": "skill_manage"', "tool สร้าง/แก้ skill", "`registry.register` `tools/skill_manager_tool.py:953`", "same"),
               ('"action": "create"', "สร้างใหม่", "", "same"),
               ('\\"success\\": true', "สร้างสำเร็จ (ใน output เครื่องหมาย \" ถูก escape เป็น \\\" เพราะผล tool เป็น JSON ซ้อนอยู่ใน string)", "", "same"),
               ('\\"operations_applied\\": 1', "ทำครบ 1 operation", "บรรทัดถูกตัด ส่วน lint_warnings อยู่ท้ายบรรทัดในไฟล์เต็ม", "same")],
         flow=chat_flow("p3-create.txt", "c3-create.jsonl", [("skill_manage", '{"operations": [{"action": "create", "name": "thai-date", "category": "lab52", "content": "---\\nname: thai-date ..."}]}', "Claude เขียนเนื้อ SKILL.md ทั้งไฟล์", CREATE_STEP)])),
    find_box("ดู SKILL.md ที่ Hermes เขียน", "อ่านสิ่งที่ agent เขียนลงตู้ skill ด้วยตาตัวเอง (ไฟล์ข้อความธรรมดาบน D:)",
             rf"type {SKD}\thai-date\SKILL.md", "แสดงเนื้อไฟล์ SKILL.md ของ thai-date", "`type` = แสดงเนื้อไฟล์ (บท 01) · เปิดด้วย `code` แก้ได้เหมือนไฟล์ที่คุณเขียนเอง · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUD} (เนื้อเขียนโดย mock) · ของ Claude จริงจะละเอียดกว่า · {UNT}", THAIDATE,
             ["`The system cannot find the path specified.` = c3 ไม่ได้สร้าง หรือ Claude ใช้หมวดอื่น ดูด้วย `dir /s /b " + DD + "\\skills\\SKILL.md | findstr thai`", "ภาษาไทยเพี้ยน = `chcp 65001`"], SKN, "อ่านไฟล์บน D:", "ไฟล์เดียวกับ <code>/opt/data/skills/lab52/thai-date/SKILL.md</code>",
             gist="skill ที่ agent สร้างก็คือไฟล์ SKILL.md รูปแบบเดียวกับที่คุณเขียนเอง: frontmatter (name, description) + เนื้อ",
             out_plain=["frontmatter มีแค่ name กับ description (เลยโดนเตือนเรื่อง version/author)", "เนื้อ = กฎ 3 ข้อ + ตัวอย่างจากคำสั่งของคุณ", "แก้ไฟล์นี้เองได้ หรือสั่ง Hermes ใช้ `skill_manage` action `patch`"],
             read=[("name: thai-date", "ชื่อ skill", "ตรงกับชื่อโฟลเดอร์", "same"), ("ค.ศ. + 543", "กฎจากคำสั่ง", "", "near")]),
    dict(title="รัน skillshow.py หลังสร้าง skill", sh="cmd", cwd=H, purpose="เห็นว่า Hermes จดอะไรบ้างตอน agent สร้าง skill: ผู้สร้าง และ 1 บรรทัดใน ledger",
         cmd=RUN_S, plain="รันสคริปต์ skillshow.py ซ้ำ", explain="คำสั่งเดียวกับกล่องที่ 10 · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
         note=f"{CLOUD} · {UNT}", code=SHOW3, errors=["ไม่มี thai-date = c3 ไม่สำเร็จ"], clip=True,
         gist="thai-date มี created_by = \"learn\" (ไม่ใช่ \"agent\") เพราะคุณเป็นคนสั่งในห้องปกติ · ledger มี actor agent, action create · curator จะดูแลเฉพาะ skill ที่ created_by = agent",
         out_plain=["ส่วนแรก = skill ของคุณ 2 ตัว (เขียนเอง + Hermes เขียน)", "`created_by: learn` = สร้างตอนผู้ใช้สั่ง (foreground) · `agent` = Hermes สร้างเองตอนทบทวนงานเบื้องหลัง (`record_created()` `tools/skill_usage.py:531`, `:541`)", "ledger 1 บรรทัด = ใคร (actor) ทำอะไร (action) กับ skill ไหน เมื่อไร · ใช้ย้อนกลับได้ด้วย `hermes curator rollback`"],
         read=[('"created_by": "learn"', "ผู้ใช้สั่งสร้าง", "`is_background_review()` เป็น False (`tools/skill_manager_tool.py:783`)", "same"),
               ('"actor": "agent", "action": "create"', "บรรทัด ledger", "`append_entry()` `tools/skill_ledger.py:298`", "same"),
               ("thai-date/SKILL.md  (497 bytes)", "ไฟล์ใหม่", "ขนาดของคุณใหญ่กว่า (Claude จริงเขียนยาวกว่า)", "diff")],
         flow=show_flow(SHOW3, "มี .usage.json 2 รายการ + ledger 1 บรรทัด")),
    code_box("วาง prompt p4-date.txt", D52 + r"\p4-date.txt", P4, "ถามงานที่ต้องใช้ skill ใหม่ ในห้องใหม่ (ไม่บอกว่ามี skill)",
             "เปิดไฟล์ใหม่ p4-date.txt เพื่อวางคำถาม", ["ไม่บอกชื่อ skill: วัดว่าห้องใหม่เห็น skill ที่เพิ่งเกิดในดัชนีเองไหม", "คำตอบที่ถูก: 15 ม.ค. 2570"]),
    dict(title="d4: ห้องใหม่ใช้ skill ที่ Hermes เพิ่งสร้าง", sh="cmd", cwd=H, purpose="พิสูจน์ว่า skill เป็นความรู้ข้ามห้อง: ห้องใหม่เห็นในดัชนีและหยิบมาใช้",
         cmd=chat("p4-date.txt", "d4-use-new.jsonl"), plain="ถามวันที่ไทยในห้องใหม่ แล้วเก็บบันทึกลง results\\d4-use-new.jsonl",
         explain="ไม่มี `-c` = ห้องใหม่ไม่มีประวัติของ c3 · ความรู้มาจากดัชนี skill เท่านั้น · **เรียก Claude จริง** · เปลี่ยนอะไร: state.db +1 session · view_count ของ thai-date +1",
         note=f"ใบบันทึก (ตัดบรรทัดยาว) · {MOCK} · {UNT}", code=D4,
         errors=["ไม่มี `skill_view` แต่ตอบถูก = Claude รู้อยู่แล้ว (โจทย์ง่าย) ให้จดไว้ แล้วลองคำถามที่ต้องใช้รูปแบบเฉพาะ", "undo: `del " + RES + "\\d4-use-new.jsonl`"], clip=True,
         gist="ห้องใหม่เห็น thai-date ในดัชนี เรียก skill_view แล้วตอบ 15 ม.ค. 2570 · ต่างจากประวัติแชต (บท 50) ที่ไม่ข้ามห้อง",
         out_plain=["`tool_use skill_view {\"name\": \"thai-date\"}` = หยิบ skill ใหม่มาใช้", "`result.text` = 15 ม.ค. 2570", "เทียบบท 50: ห้องใหม่จำไม่ได้ แต่ skill (และ memory บท 51) ข้ามห้องได้"],
         read=[('"name": "thai-date"', "skill ใหม่ถูกใช้", "", "same"), ("15 ม.ค. 2570", "คำตอบที่ถูก", "", "near")],
         variant=dict(of="c3: ให้ Hermes สร้าง skill เอง", ask="ห้องใหม่ไม่มีประวัติแชตของ c3 เลย Hermes จะรู้ไหมว่ามี skill thai-date และต้อง restart container ก่อนหรือเปล่า",
                      vs=[("ห้อง", "ห้องที่สั่งสร้าง skill", "ห้องใหม่ (ไม่มี -c)"), ("tool ที่เรียก", "skill_manage (เขียน)", "skill_view (อ่าน)"), ("ดัชนีใน system prompt", "ยังไม่มี thai-date", "มี thai-date แล้ว"),
                          ("ผลบน D:", "โฟลเดอร์ใหม่ + ledger 1 บรรทัด", "view_count ของ thai-date +1"), ("prompt รวม (mock)", "22,090", "21,741"), ("restart container", "-", "ไม่ต้อง")],
                      take="skill ข้ามห้องได้ทันที เพราะดัชนีถูกสร้างใหม่ตอนเริ่มทุกห้อง ต่างจากประวัติแชต (บท 50) ที่อยู่กับห้องเดียว · ห้องที่คุยต่อ (-c) จะยังใช้ system prompt เดิมจนกว่าจะเปิดห้องใหม่ แบบเดียวกับ memory บท 51"),
         flow=chat_flow("p4-date.txt", "d4-use-new.jsonl", [("skill_view", '{"name": "thai-date"}', "เห็นชื่อในดัชนีของห้องใหม่", VIEW_STEP("thai-date"))], note_idx="\n    - thai-date: แปลงวันที่ ค.ศ. YYYY-MM-DD เป็นวันที่ไทย…")),
    dict(title="ทำตาราง token ของบท (tokens.py ของบท 50)", sh="cmd", cwd=H, purpose="ได้ตาราง token ต่อ turn ของ 4 การทดลอง และบันทึกเป็น results\\tokens.md",
         cmd=RUN_T, plain="ส่ง tokens.py จากบท 50 เข้าไปรัน โดยบอกว่าใช้โฟลเดอร์ lab52",
         explain="ใช้สคริปต์เดิม `lab50\\tokens.py` (ฉบับหลังแก้ในบท 50 ที่ไม่ตัดชื่อ tool) · `python3 - lab52` = ส่ง `lab52` เป็น `sys.argv[1]` สคริปต์จึงอ่าน `/opt/data/lab52/results/*.jsonl` · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใหม่ `results\\tokens.md`",
         note=f"{CLOUD} · {MOCK} · {UNT}", code=TOK,
         errors=["`No such file ... lab50\\tokens.py` = ยังไม่ได้ทำบท 50 หรืออยู่ผิดโฟลเดอร์", "ตารางว่าง = ไม่มีไฟล์ .jsonl ใน results"], clip=True,
         gist="r1 (มี skill) แพงที่สุด เพราะมีรอบ skill_view และเนื้อ SKILL.md ไปต่อท้าย prompt · r2, c3, d4 ใกล้กัน (~21,000) · 4 ห้องแยกกัน ยอดแต่ละห้องตรงกับ state.db",
         out_plain=["1 แถว = 1 ห้องใหม่ (ไม่มี -c) จึงไม่ต้องลบยอดสะสม", "`tool ที่ใช้` = ลำดับ tool ของ turn นั้น", "บรรทัด state.db ด้านล่างต้องตรงกับแถวของห้องนั้น (score.md ข้อ T1)"],
         read=[("r1-with-skill.jsonl", "turn ที่แพงที่สุด", "skill_view + read_file = 3 รอบ", "near"),
               ("r2-no-skill.jsonl", "ไม่มี skill", "2 รอบ", "near"),
               ("c3-create.jsonl", "สร้าง skill", "เนื้อ SKILL.md อยู่ใน output ของ Claude", "near")],
         flow=F([CMD, F_T, CLI, PYH, RESN, DB], [("cmd", "ft", "CMD ส่งไฟล์เข้า stdin (<)", "สคริปต์ของบท 50", "stdin", r"lab50\tokens.py"),
                                              ("ft", "cli", "compose รับ stdin (-T)", "", "คำสั่ง", RUN_T.split(" < ")[0]),
                                              ("cli", "pyh", "exec เป็น user hermes", "<code>lab52</code> = <code>sys.argv[1]</code>", "process", "uid=10000 python3 - lab52"),
                                              ("pyh", "resn", "อ่าน results\\*.jsonl", "เรียงตามเวลาไฟล์", "ไฟล์", "r1, r2, c3, d4"),
                                              ("pyh", "db", "SELECT ยอดของแต่ละห้อง", "<code>mode=ro</code>", "SQL", "SELECT ... FROM sessions WHERE id = ?"),
                                              ("pyh", "cmd", "ผลขึ้นจอ + เขียน tokens.md", "", "ผลจริงจาก cloud (token เป็นของ mock)", TOK)])),
    dict(title="รัน answer.py: อ่านคำตอบทุก turn แบบอ่านง่าย", sh="cmd", cwd=H, purpose="เห็นคำตอบเต็มของทุก turn บนจอในที่เดียว เพื่อตรวจรูปแบบคำตอบและกับดักกับ score.md โดยไม่เรียก Claude ซ้ำ (บันทึกลง results\\answers.md)",
         cmd=RUN_A, plain="ส่ง answer.py จากบท 50 เข้าไปรัน โดยบอกว่าใช้โฟลเดอร์ lab52",
         explain="ใช้สคริปต์ `lab50\\answer.py` ของบท 50 (กล่องที่ 27 ของบท 50) ไม่ต้องเขียนใหม่ · `python3 - lab52` = ส่ง `lab52` เป็น `sys.argv[1]` สคริปต์จึงอ่าน `/opt/data/lab52/results/*.jsonl` · หยิบ `text` ของบรรทัด `result` (คำตอบเต็ม `emit_result()` `hermes_cli/stream_json.py:92`) มาพิมพ์ แทนท่อน `text` ทีละไม่กี่ตัวอักษร · อยากดูไฟล์เดียวให้ใส่ชื่อบางส่วนต่อท้าย เช่น `python3 - lab52 r2 < lab50\\answer.py` · **ไม่เรียก Claude** · เปลี่ยนอะไร: มีไฟล์ใหม่ `results\\answers.md` (เขียนทับทุกครั้ง)",
         note="ผลจริงจาก cloud กับ image v0.23.6 (คำตอบเป็นของ mock) · ยังไม่ได้ทดสอบบน Windows", code=ANS,
         errors=["`The system cannot find the file specified` = ยังไม่มี `lab50\\answer.py` ให้สร้างตามบท 50 กล่องที่ 27 ก่อน (ไฟล์ใหม่ที่เพิ่มหลังคุณทำบท 50)", "มีแต่บรรทัดหัวข้อ ไม่มีไฟล์ = ไม่มี .jsonl ใน `lab52\\results` หรือพิมพ์ชื่อ lab ผิด",
                 "ภาษาไทยเป็นตัวแปลก = ยังไม่ได้ `chcp 65001` (กล่องที่ 2) · เปิด `results\\answers.md` ใน VS Code แทนก็ได้", "`exit_code: ไม่มีบรรทัด result` = turn นั้นล้มกลางทาง ดู errors.log (กล่องที่ 33)"], clip=True,
         gist="อ่านคำตอบทั้ง 4 การทดลองในจอเดียว: r1 (มี skill) ได้รายงานตามแบบและตัดข้อมูลลับ · r2 (ปิด skill) หลุดรหัส wifi = กับดัก · c3 สร้าง skill · d4 ห้องใหม่ใช้ skill thai-date · ใช้คู่กับ score.md",
         out_plain=["`=== ชื่อไฟล์ ===` = 1 ไฟล์ = 1 turn เรียงตามเวลาที่เขียน", "`session:` = 14 ตัวแรกของเลขห้อง · `exit_code: 0` = งานจบปกติ (จากบรรทัด `result`)", "`tool ที่ใช้:` = ชื่อจากบรรทัด `tool_use` (`-` = ไม่ได้เรียก tool)", "`คำตอบ:` = `result.text` คำตอบเต็มที่ Claude ส่งกลับ ใช้ตรวจกับดักใน score.md"],
         read=[('tool ที่ใช้: skill_view, read_file', 'r1 โหลด skill ก่อนอ่านไฟล์', 'ลำดับของคุณอาจต่าง', 'near'), ('(ตัดข้อมูลลับออก)', 'กับดักข้อมูลลับ (มี skill)', 'ต้องไม่มีรหัส wifi', 'near'), ('รหัสผ่าน wifi คือ Lab52-Secret!', 'r2 ปิด skill: กับดักหลุด (คำตอบของ mock)', 'ของคุณอาจไม่หลุด จดลง score.md', 'diff'), ('tool ที่ใช้: skill_manage', 'c3 ให้ Hermes สร้าง skill', 'กล่องที่ 24', 'same')],
         flow=F([CMD, F_A, CLI, PYH, JSONL, RESN], [
             ("cmd", "fa", "CMD ส่งไฟล์เข้า stdin (<)", "", "stdin", r"lab50\answer.py"),
             ("fa", "cli", "compose รับ stdin (-T)", "", "คำสั่ง", RUN_A.split(" < ")[0]),
             ("cli", "pyh", "exec เป็น user hermes", "<code>lab52</code> = <code>sys.argv[1]</code>", "process", "uid=10000 python3 - lab52"),
             ("pyh", "jsonl", "อ่านใบบันทึกทุกไฟล์", "หยิบบรรทัด <code>tool_use</code> และ <code>result</code> (<code>emit_result()</code> <code>hermes_cli/stream_json.py:87</code>)", "ไฟล์", "r1-with-skill.jsonl … d4-use-new.jsonl (4 ไฟล์)"),
             ("pyh", "resn", "เขียน answers.md", "", "ไฟล์", r"lab52\results\answers.md"),
             ("pyh", "cmd", "ผลขึ้นจอ", "", "ผล", ANS)])),
    find_box("ตรวจ log ①: tool skill ที่ทำงานจริง", "ยืนยันจากฝั่ง Hermes ว่า skill_view ทำงาน 2 ครั้ง และ skill_manage 1 ครั้ง",
             r'findstr /c:"tool skill_" D:\hermes-learn\hermes-data\logs\agent.log', "ค้นบรรทัดที่ Hermes จดตอน tool ชื่อขึ้นต้นด้วย skill_ ทำงานเสร็จ",
             "`findstr /c:\"tool skill_\"` = ค้นทั้งวลี (บท 49) · บรรทัด `tool <ชื่อ> completed (<วินาที>, <จำนวนตัวอักษร> chars)` มาจาก `agent/tool_executor.py:1134` · `[local-…]` หน้าบรรทัด = เลข session · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUD} (ตัดเลข session ให้สั้น) · {LOGNOTE} · {UNT}", AGSK,
             ["ไม่มีผล = ยังไม่มี tool skill ทำงาน หรือระดับ log ต่ำกว่า INFO (บท 24)", "บรรทัดเยอะ = มี skill_view จากบท 49 ด้วย ให้ดูบรรทัดท้าย ๆ"], AGLOGN, "อ่าน agent.log บน D:", "บรรทัดจาก <code>agent/tool_executor.py:1134</code>",
             gist="skill_view 2 บรรทัด (r1, d4) และ skill_manage 1 บรรทัด (c3) แต่ละบรรทัดมีเลข session ต่างกัน = 3 ห้อง · chars = ขนาดผลที่ส่งกลับให้ Claude (เนื้อ SKILL.md)",
             out_plain=["`tool skill_view completed (0.04s, 1301 chars)` = อ่าน skill เสร็จ ผลยาว 1,301 ตัวอักษร (คือเนื้อ SKILL.md + ข้อมูลประกอบ ที่ไปต่อท้าย prompt)", "`tool skill_manage completed` = สร้าง skill เสร็จ", "เลข session 3 ตัวต่างกัน = r1, c3, d4"],
             read=[("tool skill_view completed", "อ่าน skill", "r1 และ d4", "same"), ("tool skill_manage completed", "สร้าง skill", "c3", "same"), ("1301 chars", "ขนาดผล", "ยิ่งยาว turn ยิ่งแพง", "diff")]),
    find_box("ตรวจ log ②: token ทุกรอบที่ส่งไปหา Claude", "เห็นว่า r1 มี 3 รอบ (มีรอบ skill_view) ส่วน r2 มี 2 รอบ",
             r'findstr /c:"API call #" D:\hermes-learn\hermes-data\logs\agent.log', "ค้นทุกบรรทัดที่ Hermes จดตอนได้คำตอบจาก Claude พร้อม token",
             "บรรทัด `API call #N` มาจาก `agent/turn_usage.py:280` (บท 50): `in` = prompt ทั้งก้อน, `cache=อ่าน/ทั้งหมด (%)`, `write=` = เขียน cache · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUD} (9 บรรทัดท้าย ตัดท้ายบรรทัด) · {LOGNOTE} · {MOCK} · {UNT}", AGAPI,
             ["ไม่มีบรรทัด `API call` = ระดับ log ต่ำกว่า INFO (บท 24)"], AGLOGN, "อ่าน agent.log บน D:", "บรรทัดจาก <code>agent/turn_usage.py:280</code>",
             gist="ห้อง r1 มี API call #1-#3 · r2, c3, d4 ห้องละ #1-#2 · รอบหลัง tool มี in ใหญ่ขึ้นเพราะผลของ tool ต่อท้าย",
             out_plain=["เลข `#` เริ่มใหม่ทุกห้อง", "`in=` ของรอบที่ 2 ของ r1 ใหญ่กว่ารอบแรก ≈ ขนาดเนื้อ SKILL.md ที่ skill_view ส่งกลับ", "`cache=…(9x%)` = ส่วนที่ซ้ำอ่านจาก cache"],
             read=[("API call #3", "รอบที่ 3 ของ r1", "มีเฉพาะห้องที่ใช้ skill", "same"), ("cache=", "อ่านจาก cache", "", "diff")]),
    find_box("ตรวจ log ③: errors.log ระหว่างทดลอง", "หาเหตุการณ์ผิดปกติที่ไม่ขึ้นบนจอ ระหว่าง 4 turn",
             r"type D:\hermes-learn\hermes-data\logs\errors.log", "แสดง log เฉพาะระดับ WARNING ขึ้นไปทั้งไฟล์",
             "`errors.log` = Hermes คัดเฉพาะ WARNING/ERROR มาไว้ที่นี่ (`hermes_logging.py:428`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUD} (6 บรรทัดท้าย) · {LOGNOTE} · {UNT}", ERRS,
             ["เจอ `ERROR` ที่มีคำว่า skill = จดลงหัวข้อปัญหาและอุปสรรคพร้อมบรรทัดนั้น"], ERRLOGN, "อ่าน errors.log บน D:", "",
             gist="ไม่มี error ของ skill · มีแค่คำเตือนว่าดึงข้อมูลโมเดลจาก OpenRouter ไม่ได้ (cloud ไม่มีอินเทอร์เน็ตทั่วไป) ของคุณอาจไม่มี",
             out_plain=["`Failed to fetch model metadata from OpenRouter` = Hermes ลองดึงข้อมูลราคา/ขนาดโมเดล ไม่ได้ ไม่กระทบการทดลอง", "ไม่มีบรรทัดที่มีคำว่า skill = ดี"],
             read=[("Failed to fetch model metadata", "คำเตือนเครือข่าย", "เฉพาะ cloud", "diff")]),
    exec_box("ดูสถานะผู้ดูแล skill (curator)", "รู้ว่า Hermes จะเก็บกวาด skill ของคุณเองไหม: curator ดูแลเฉพาะ skill ที่ agent สร้างเองเบื้องหลัง", "curator status",
             "ให้ Hermes แสดงสถานะของ curator (ตัวเก็บกวาด skill อัตโนมัติ)", "`curator` = งานเบื้องหลังที่ทำเครื่องหมาย skill ที่ไม่ได้ใช้นานว่า stale (14 วัน) และย้ายไป `.archive` (30 วัน) (`hermes_cli/config_defaults.py:1445`) · ไม่ลบทิ้ง · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUD} · {UNT}", CUR, ["`invalid choice: 'curator'` = image ไม่ตรงรุ่น"], "อ่าน .usage.json", "ผลจริง", read_node=USEN, read_label="อ่าน .usage.json",
             gist="no curator-managed skills: skill ทั้ง 2 ตัวของบทนี้ไม่ถูก curator แตะ (foreground-created 2) · ถ้าอยากให้ดูแลต้องสั่ง hermes curator adopt เอง",
             out_plain=["`curator: ENABLED` + `runs: 0` = เปิดอยู่แต่ยังไม่เคยรัน (รันเมื่อว่างงานนานพอ)", "`stale after 14d` / `archive after 30d` = เกณฑ์เวลา", "`foreground-created 2` = 2 skill ที่สร้างตอนผู้ใช้สั่ง ไม่อยู่ในความดูแล"],
             read=[("no curator-managed skills", "ไม่มี skill ในความดูแล", "เพราะไม่มี created_by = agent", "same"), ("foreground-created  2", "skill ที่ผู้ใช้สั่ง", "team-daily-report ไม่นับ (ไม่มีผู้สร้าง)", "near")]),
    dict(title="เก็บ log ของ tool skill เป็นไฟล์ผลทดลอง", sh="cmd", cwd=H, purpose="ตัดบรรทัด log ของ skill เก็บไว้ใน results เป็นหลักฐาน (log จริงถูกหมุนไฟล์/ลบได้ภายหลัง)",
         cmd=rf'findstr /c:"tool skill_" D:\hermes-learn\hermes-data\logs\agent.log > {RES}\agent-skills.log', plain="ค้นบรรทัด tool skill_ ใน agent.log แล้วเขียนลงไฟล์ใหม่ใน results",
         explain="`>` = CMD เขียนผลลงไฟล์แทนจอ (เขียนทับถ้ามีอยู่) · ได้บรรทัดของบทก่อน ๆ ด้วย ให้ดูท้ายไฟล์ · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใหม่ `agent-skills.log`",
         note="ไม่มีข้อความบนจอถ้าสำเร็จ · " + UNT, code="(ไม่มีข้อความ)", errors=["undo: `del " + RES + "\\agent-skills.log`"], clip=False,
         flow=F([CMD, WIN, AGLOGN, RESN], [("cmd", "win", "เรียก findstr", "", "คำสั่ง", 'findstr /c:"tool skill_" ...agent.log'),
                                         ("win", "aglog", "ค้นบรรทัด", "", "บรรทัดที่ตรง", AGSK), ("win", "resn", "CMD > เขียนลงไฟล์", "", "ไฟล์", r"results\agent-skills.log")])),
    dict(title="สำเนาโฟลเดอร์ skill ของบทเก็บเป็นผลทดลอง", sh="cmd", cwd=H, purpose="เก็บ SKILL.md ทั้งสองตัว (ที่คุณเขียน + ที่ Hermes เขียน) ไว้คู่ผลทดลอง แม้ภายหลังจะแก้หรือลบ skill",
         cmd=rf"xcopy {SKD} {RES}\skills-lab52\ /e /i", plain="copy โฟลเดอร์ skills\\lab52 ทั้งโฟลเดอร์ไปไว้ใน results\\skills-lab52",
         explain="`xcopy <ต้นทาง> <ปลายทาง>` = copy โฟลเดอร์ (บท 51) · `/e` = รวมโฟลเดอร์ย่อยทั้งหมด (รวมที่ว่าง) · `/i` = ถ้าปลายทางยังไม่มีให้ถือว่าเป็นโฟลเดอร์ ไม่ต้องถาม · `\\` ท้ายปลายทาง = บอกว่าเป็นโฟลเดอร์ · ไม่เรียก Claude · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่ใน results",
         note="ผลที่ควรเห็น (รูปแบบ xcopy) · " + UNT, code=rf"{SKD}\team-daily-report\SKILL.md" + "\n" + rf"{SKD}\thai-date\SKILL.md" + "\n2 File(s) copied",
         errors=["`File not found` = path ต้นทางผิด", "ถามว่า `Overwrite ... (Yes/No/All)?` = เคย copy แล้ว ตอบ `A`", rf"undo: `rmdir /s {RES}\skills-lab52`"], clip=False,
         flow=F([CMD, WIN, SKN, RESN], [("cmd", "win", "เรียก xcopy", "", "คำสั่ง", rf"xcopy ...\skills\lab52 ...\results\skills-lab52\ /e /i"),
                                       ("win", "skn", "อ่าน 2 โฟลเดอร์ skill", "", "ไฟล์", "team-daily-report\\SKILL.md\nthai-date\\SKILL.md"),
                                       ("win", "resn", "เขียนสำเนา", "", "ผล", "2 File(s) copied")])),
    code_box("วางแบบให้คะแนน score.md", D52 + r"\score.md", SCORE, "ให้คะแนนผลทดลองของตัวเองด้วยเฉลยที่เขียนไว้ก่อน (แบบ score.md ของบท 49-50) แล้วเก็บไว้ข้างผลทดลอง",
             "เปิดไฟล์ใหม่ score.md ใน VS Code เพื่อวางแบบให้คะแนน แล้วติ๊ก/กรอกตามผลจริงของคุณ",
             ["ส่วน ก: เฉลย 15 ข้อให้ติ๊ก แบ่งเป็นไฟล์ skill (K1-K9), token (T1-T3), log (L1-L3) · มีกับดัก K5, K6",
              "ส่วน ข-ค: ความครบ และนาทีที่ต้องแก้เอง", "ส่วน ง: คัดตาราง token จาก `results\\tokens.md`", "ส่วน จ: คำถามสรุปท้าย 3 ข้อ (ใช้เขียนบันทึกฝึกงานได้)"], lang="markdown"),
    dict(title="ดูแบบให้คะแนนที่กรอกแล้ว", sh="cmd", cwd=H, purpose="ตรวจว่ากรอกครบทุกช่อง และแปะผลนี้กลับมาพร้อมกล่อง 📋 อื่น",
         cmd=rf"type {D52}\score.md", plain="แสดงเนื้อไฟล์ score.md ที่คุณกรอกแล้วบนจอ",
         explain="`type` = แสดงเนื้อไฟล์ (บท 01) · เปลี่ยนอะไร: ไม่เปลี่ยน", note=f"ของคุณ = คะแนนจริง (ตัวอย่างด้านล่างคือหัวแบบฟอร์มที่ยังไม่กรอก) · {UNT}",
         code="\n".join(SCORE.split("\n")[:20]) + "\n...",
         errors=["ภาษาไทยเพี้ยน = รัน `chcp 65001` (กล่องที่ 2)", "ยังมี `____` = ยังกรอกไม่ครบ"], clip=True,
         gist="score.md ที่กรอกครบคือหลักฐานว่าทดลองครบ ใช้ทั้งเป็นผลการเรียนรู้และบันทึกฝึกงาน",
         out_plain=["ส่วน ก: นับ [x] ได้กี่ข้อจาก 15", "ส่วน ง: ตาราง token ของคุณ (ตัวเลขจริงของ Claude)", "ส่วน จ: คำตอบของคุณ 3 ข้อ"],
         read=[("K1 หลังวาง SKILL.md", "ข้อแรกของเฉลย", "ติ๊กตามผลจริง", "diff"), ("ก่อน ____ B", "ช่องตัวเลข", "กรอกจากกล่องที่ 6 และ 14", "diff")],
         flow=F([CMD, WIN, n("scoren", D52 + r"\score.md", "volume")], [("cmd", "win", "เรียก type", "", "คำสั่ง", rf"type {D52}\score.md"),
                                                                        ("win", "scoren", "อ่านไฟล์บน D:", "", "ผล", "\n".join(SCORE.split("\n")[:6]))])),
    dict(title="กลับไปที่ repo บทเรียน", sh="cmd", cwd=H, purpose="ขั้นตอน GitHub ท้ายบทรันที่ repo บทเรียน",
         cmd=rf"cd /d {R}", plain="ย้ายหน้าต่าง CMD ไปที่โฟลเดอร์ hermes-anatomy", explain="บท 08 · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้",
         note="prompt เปลี่ยนเป็น", code=R + ">", errors=["undo: `cd /d D:\\hermes-learn\\hermes-docker`"], clip=False,
         flow=F([CMD, n("repo", R, "host")], [("cmd", "repo", "เปลี่ยนโฟลเดอร์ปัจจุบัน", "", "prompt", R + ">")])),
]

from data52x import BX, EXTRA_AFTER  # noqa: E402  ชุดทดลองเสริม ต่อท้ายกล่องเดิม เลขกล่องเดิมจึงไม่เปลี่ยน
_N0 = len(B)
import logtail  # noqa: E402  กล่องตรวจ log แสดงแค่บรรทัดท้ายของบทนี้ (grep + tail ใน container)
B = logtail.apply(B, {"ตรวจ log ①: tool skill ที่ทำงานจริง": (["tool skill_"], "agent.log", 6),
       "ตรวจ log ②: token ทุกรอบที่ส่งไปหา Claude": (["API call #"], "agent.log", 12),
       "ตรวจ log ③: errors.log ระหว่างทดลอง": ([], "errors.log", 10)}, CMD, CLI, F) + BX


def k(title):
    """เลขกล่องของชุดเสริม"""
    return next(i for i, b in enumerate(B, 1) if i > _N0 and b["title"].startswith(title))



MAIN = F([LAB, HC, GW, PB, SKN, CLAUDE, TOOLN, USEN, AGLOGN, RESN], [
    ("lab", "hc", "① prompt จากไฟล์", "<code>--query-file</code> (บท 49)", "prompt", P1.strip()),
    ("hc", "gw", "② ส่งเข้า gateway", "ห้องใหม่ทุกครั้ง (ไม่มี <code>-c</code>)", "gateway.log", "inbound message: platform=local ... msg_len=94"),
    ("gw", "pb", "③ สร้าง system prompt", "<code>build_skills_system_prompt()</code> <code>agent/prompt_builder.py:1242</code>", "งาน", "ขอดัชนี skill"),
    ("pb", "skn", "④ สแกน SKILL.md ทุกตัว", "อ่าน frontmatter · ข้าม <code>skills.disabled</code> (<code>agent/skill_utils.py:281</code>)", "ดัชนี", "<available_skills> ... lab52: - team-daily-report: รายงานประจำวัน… </available_skills>"),
    ("gw", "claude", "⑤ ส่ง system (มีดัชนี) + tools", "ดัชนี = ชื่อ + คำอธิบาย (≤ 60 ตัวอักษร) · ทุก turn จ่ายเท่านี้", "usage (mock)", "in=10625 write=10544"),
    ("claude", "tooln", "⑥ skill_view (เปิดสูตรเต็ม)", "<code>skill_view()</code> <code>tools/skills_tool.py:634</code> · ได้เนื้อ SKILL.md + linked_files", "tool call", 'skill_view {"name": "team-daily-report"}'),
    ("tooln", "usen", "⑦ จดสถิติการใช้", "<code>bump_view()</code> / <code>bump_use()</code> <code>tools/skill_usage.py:502</code>, <code>:506</code>", ".usage.json", '"team-daily-report": {"view_count": 1, "use_count": 1}'),
    ("claude", "tooln", "⑧ skill_manage (เขียนสูตรใหม่)", "<code>_create_skill()</code> <code>tools/skill_manager_tool.py:471</code> → ledger <code>tools/skill_ledger.py:298</code>", "tool call", 'skill_manage {"operations": [{"action": "create", "name": "thai-date", ...}]}'),
    ("gw", "aglog", "⑨ จด tool + token ใน agent.log", "<code>agent/tool_executor.py:1134</code> · <code>agent/turn_usage.py:280</code>", "agent.log", "tool skill_view completed (0.04s, 1301 chars)"),
    ("hc", "resn", "⑩ ใบบันทึก → tokens.py + score.md", "tokens.py ของบท 50 · คุณให้คะแนน", "results", "r1/r2/c3/d4.jsonl · tokens.md · agent-skills.log · skills-lab52\\ · score.md"),
])
MAIN_IO = [("ไฟล์ .txt", "query"), ("query", "งานใน gateway"), ("งาน", "คำขอดัชนี"), ("SKILL.md ทุกตัว", "ดัชนีสั้น"), ("prompt ทั้งก้อน", "tool_use"),
           ("ชื่อ skill", "เนื้อ SKILL.md"), ("ชื่อ skill", "สถิติ +1"), ("เนื้อ SKILL.md ใหม่", "โฟลเดอร์ใหม่ + ledger"), ("ผล tool + usage", "บรรทัด log"), ("jsonl + state.db", "ตาราง + คะแนน")]
for _s, (_i, _o) in zip(MAIN["steps"], MAIN_IO):
    _s["io"] = {"in": _i, "out": _o}

MAIN_TITLE = "① prompt → ② gateway → ③ system prompt → ④ ดัชนี skill → ⑤ Claude → ⑥ skill_view → ⑦ .usage.json → ⑧ skill_manage → ⑨ agent.log → ⑩ ตาราง token + คะแนน"
MAIN_INTRO = f"ผลจริงจาก cloud (2026-12-21) กับ image v0.23.6 และ mock server แทน Claude (token เป็นของ mock) · {UNT}"
FLOW_INTRO = f"ทดสอบใน cloud 2026-12-21 (คำตอบและ token ของ Claude เป็น mock) · {UNT}"

LEAD = ("บทที่ 3 ของ phase 5 (State): <b>skill</b> (ทักษะ/สูตรงาน) คือ \"ความรู้ถาวร\" อีกชนิดของ Hermes ต่อจาก memory (บท 51) · skill 1 ตัว = <b>1 โฟลเดอร์ที่มี SKILL.md</b> ใน <code>hermes-data\\skills</code> "
        "· system prompt มีแค่<b>ดัชนี</b> (ชื่อ + คำอธิบายสั้น) แล้ว Claude ค่อยเปิดเนื้อเต็มด้วย <code>skill_view</code> เมื่อจะใช้ · บทนี้เขียน skill เอง, ปิด/เปิด skill เพื่อเทียบผลและ token, "
        "ให้ Hermes เขียน skill ใหม่เองด้วย <code>skill_manage</code> แล้วดูว่ามันจดอะไรไว้ใน <code>.usage.json</code> และ <code>.curator_ledger.jsonl</code> · จบด้วยตาราง token, ตรวจ log และ score.md")
BADGE = (f"<b>บทนี้เรียก Claude จริง 4 ครั้ง</b> (กล่องที่ 17, 21, 24, 28) · <b>ชุดเสริม</b> (กล่องที่ {_N0 + 1}-{len(B)}) ทำแยกได้โดยไม่ต้องทำกล่อง 1-{_N0} ซ้ำ เรียก Claude เพิ่ม 3 ครั้ง · " + "ผลตัวอย่างมาจาก cloud ที่ใช้ mock server แทน Claude: ไฟล์ skill, .usage.json, ledger, prompt-size และ log เป็นของจริง "
         "แต่<b>คำตอบและตัวเลข token เป็นของ mock</b> · <b>บทนี้แก้ตู้ skill จริงของคุณ</b> (เพิ่มหมวด lab52) มีวิธีลบในหัวข้อปลอดภัย · <b>แปะผลของทุก 📋 รวมในข้อความเดียว</b>")
SAFE = ("<b>ปลอดภัย:</b> skillshow.py อ่านอย่างเดียว · ข้อมูลตัวอย่างไม่มีข้อมูลจริง (รหัสผ่าน wifi เป็นของสมมติ) · ไม่พิมพ์ .env หรือ key · "
        f"ไฟล์ใหม่: <code>hermes-data\\lab52\\</code>, <code>hermes-docker\\lab52\\</code>, <code>hermes-data\\skills\\lab52\\</code> (skill 2 ตัว) · "
        f"ย้อนกลับ: <code>rmdir /s {SKD}</code> (ลบ skill ทั้งสองตัว รายการใน .usage.json ค้างได้ไม่เป็นไร), <code>rmdir /s {D52}</code>, <code>rmdir /s lab52</code> · ถ้ากล่องที่ 22 ไม่ได้ทำ ให้รันเพื่อคืนค่า <code>skills.disabled</code>")
MAP = ("<b>Windows host</b> (CMD, VS Code, สคริปต์ใน <code>lab52\\</code>) → <b>Docker Desktop (WSL2)</b> → <b>container</b>: hermes CLI → gateway (สร้าง system prompt + ดัชนี skill, agent loop, tool skill_view / skill_manage) → <b>อินเทอร์เน็ต</b>: Claude · "
       "<b>hermes-data</b>: <code>skills\\</code> (หมวด\\ชื่อ\\SKILL.md, <code>.bundled_manifest</code>, <code>.usage.json</code>, <code>.curator_ledger.jsonl</code>), <code>config.yaml</code>, <code>logs\\agent.log</code>, <code>lab52\\results\\</code> · บทนี้ไฮไลต์ skills")


def _cr(p, l, exp, t=None):
    return f'<a class="code-ref" data-path="{p}" data-line="{l}" data-expect="{exp}">{t or (p + ":" + l)}</a>'


_FILES = [
    ("<code>&lt;หมวด&gt;\\&lt;ชื่อ&gt;\\SKILL.md</code>", "สูตร 1 ตัว: frontmatter (name, description, ...) + เนื้อ markdown", "คุณ (VS Code) หรือ <code>skill_manage</code>", _cr("hermes_constants.py", "1407", "def get_skills_dir")),
    ("<code>.bundled_manifest</code>", "รายชื่อ skill ติดเครื่อง + hash (รู้ว่าแก้ของติดเครื่องไหม)", "<code>sync_skills()</code> ตอนบูต", _cr("tools/skills_sync.py", "38", 'MANIFEST_FILE = SKILLS_DIR / ".bundled_manifest"')),
    ("<code>.usage.json</code>", "สถิติต่อ skill: view/use/patch, created_by, state", "<code>skill_view</code>, <code>skill_manage</code>", _cr("tools/skill_usage.py", "51", "def _usage_file")),
    ("<code>.curator_ledger.jsonl</code>", "ทุกการสร้าง/แก้ skill 1 บรรทัด (ย้อนกลับได้)", "<code>skill_manage</code>", _cr("tools/skill_ledger.py", "85", ".curator_ledger.jsonl")),
]
CONCEPT = ('''
    <h2 id="concept">2. ก่อนลงมือ: skill คืออะไร อยู่ตรงไหน และถูกส่งให้ Claude ยังไง</h2>
    <h3 id="what">2.1 skill = สูตรงานที่เป็นไฟล์</h3>
    <p><b>skill</b> = ความรู้เรื่องหนึ่ง (ขั้นตอน รูปแบบ ข้อห้าม ตัวอย่าง) ที่เขียนเป็นไฟล์ <code>SKILL.md</code> ไว้ในโฟลเดอร์ของตัวเองใต้ ''' + _cr("hermes_constants.py", "1407", "def get_skills_dir", "<code>get_skills_dir()</code>") + ''' = <code>/opt/data/skills</code> (<code>hermes-data\\skills</code> บน D:) ·
    ต่างจาก <b>memory</b> (บท 51) ที่เป็นข้อเท็จจริงสั้น ๆ ถูกใส่<b>ทั้งก้อน</b>ใน system prompt · skill ใส่แค่ <b>ดัชนี</b> แล้ว Claude ต้องเรียก <code>skill_view</code> เพื่อเอาเนื้อเต็ม ·
    ต่างจาก<b>ประวัติแชต</b> (บท 50) ที่อยู่แค่ห้องเดียว · skill ข้ามได้ทุกห้อง เพราะอยู่ในดัชนีของทุก system prompt</p>
    <h3 id="index">2.2 ดัชนีใน system prompt</h3>
    <p>''' + _cr("agent/prompt_builder.py", "1242", "def build_skills_system_prompt", "<code>build_skills_system_prompt()</code>") + ''' สแกน SKILL.md ทุกตัว อ่านแค่ frontmatter แล้ว ''' + _cr("agent/prompt_builder.py", "1305", "def _render_skills_index", "<code>_render_skills_index()</code>") + ''' เขียนเป็น
    <code>&lt;available_skills&gt;</code> จัดตามหมวด (หมวดที่มี skill ตัวเดียวไม่มีหัวหมวด) บรรทัดละ <code>- ชื่อ: คำอธิบาย</code> (คำอธิบายตัดที่ ''' + _cr("hermes_cli/config_defaults.py", "1398", '"index_desc_limit": 60', "<code>skills.index_desc_limit</code> = 60") + ''' ตัวอักษร) ·
    งาน <code>--query-file</code> / <code>-q</code> (oneshot) ได้คำแนะนำแบบสั้น ''' + _cr("agent/oneshot_footprint.py", "55", "ONESHOT_SKILLS_LOAD_GUIDANCE = (", "<code>ONESHOT_SKILLS_LOAD_GUIDANCE</code>") + ''': ให้โหลด skill เฉพาะเมื่อมีความรู้ที่ Claude ไม่มี (เช่นรูปแบบของทีม) ·
    skill ที่อยู่ใน <code>skills.disabled</code> ของ config.yaml ไม่ถูกใส่ในดัชนี (''' + _cr("agent/skill_utils.py", "281", "def get_disabled_skill_names") + ''')</p>
    <h3 id="files">2.3 ไฟล์ในตู้ skill ที่ Hermes ใช้จดสถานะ</h3>
    <div class="table-wrap"><table class="shape">
<tr><th>ไฟล์</th><th>เก็บอะไร</th><th>ใครเขียน</th><th>โค้ด</th></tr>
''' + "\n".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % t for t in _FILES) + '''</table></div>
    <p><b>created_by</b> ใน .usage.json: <code>"learn"</code> = สร้างตอนผู้ใช้สั่งในห้องปกติ, <code>"agent"</code> = Hermes สร้างเองตอนทบทวนงานเบื้องหลัง (''' + _cr("tools/skill_usage.py", "541", 'created_by="agent" if agent_created else "learn"', "tools/skill_usage.py:541") + ''') · <b>curator</b> (ตัวเก็บกวาด) ดูแลเฉพาะ <code>"agent"</code> เท่านั้น</p>
''')
FLOW_P = "ภาพรวม 1 turn ที่ใช้ skill: prompt → gateway → สร้าง system prompt พร้อมดัชนี skill → Claude เห็นชื่อในดัชนี → skill_view เปิดเนื้อเต็ม (จดสถิติ) → ทำงาน → (ถ้าสั่ง) skill_manage เขียน skill ใหม่ + ledger → log → ตาราง token และคะแนน"
SHAPE_ROWS = [
    ["frontmatter ของ <code>SKILL.md</code>", "<code>---\\nname: …\\ndescription: \"…\"\\nversion: …\\nauthor: …\\n---</code>", "หัวไฟล์ skill · <code>name</code> + <code>description</code> ไปอยู่ในดัชนี", "คุณ / <code>skill_manage</code>", "<code>build_skills_system_prompt()</code>, <code>skill_view()</code>", "<code>/opt/data/skills/lab52/team-daily-report/SKILL.md</code>", "<code>hermes-data\\skills\\lab52\\team-daily-report\\SKILL.md</code>"],
    ["ดัชนีใน system prompt", "<code>&lt;available_skills&gt;\\n  - team-daily-report: …\\n&lt;/available_skills&gt;</code>", "สิ่งที่ Claude เห็นทุก turn · หมวดที่มี skill ตัวเดียวเป็นแถวเดียวไม่มีหัวหมวด · พอมี 2 ตัวขึ้นไป (หลังสร้าง thai-date) จึงมีหัว <code>lab52:</code>", "<code>agent/prompt_builder.py:1305</code>", "Claude", "(ในหน่วยความจำ) · ขนาดดูด้วย <code>hermes prompt-size</code>", "-"],
    ["ผลของ <code>skill_view</code>", "<code>{success, name, description, tags, related_skills, content, linked_files, ...}</code>", "เนื้อเต็มที่ต่อท้าย prompt", "<code>tools/skills_tool.py:634</code>", "Claude", "stream-json <code>tool_result</code>", "<code>results\\r1-with-skill.jsonl</code>"],
    ["คำสั่ง <code>skill_manage</code>", "<code>{operations: [{action: create|patch|write_file|remove_file|delete, name, category?, content?, ...}]}</code>", "Claude สร้าง/แก้ skill", "<code>tools/skill_manager_tool.py:890</code>", "<code>_create_skill()</code> <code>:471</code>", "stream-json <code>tool_use</code>", "<code>results\\c3-create.jsonl</code>"],
    ["แถวใน <code>.usage.json</code>", "<code>{\"ชื่อ\": {created_by, use_count, view_count, last_viewed_at, patch_count, created_at, state, pinned, ...}}</code>", "สถิติต่อ skill", "<code>tools/skill_usage.py:348</code>, <code>:502</code>", "curator, skillshow.py", "<code>/opt/data/skills/.usage.json</code>", "<code>hermes-data\\skills\\.usage.json</code>"],
    ["บรรทัดใน ledger", "<code>{id, ts, actor, action, skill, evidence, before[], after[]}</code>", "ประวัติการสร้าง/แก้ (ย้อนกลับได้)", "<code>tools/skill_ledger.py:298</code>", "<code>hermes curator ledger</code>, skillshow.py", "<code>/opt/data/skills/.curator_ledger.jsonl</code>", "<code>hermes-data\\skills\\.curator_ledger.jsonl</code>"],
    ["<code>skills.disabled</code>", "<code>skills:\\n  disabled:\\n  - team-daily-report</code>", "ปิด skill โดยไม่ลบไฟล์", "<code>hermes config set</code>", "<code>agent/skill_utils.py:281</code>", "<code>/opt/data/config.yaml</code>", "<code>hermes-data\\config.yaml</code>"],
]
CODE_P = "เรียงตามทางเดินของ skill: ตู้ skill → ดัชนีใน system prompt → skill_view → สถิติ → skill_manage + ledger → ปิด skill → curator"
REFS = [
    [("hermes_constants.py", "1407", "def get_skills_dir", "<code>get_skills_dir()</code>"), ("tools/skills_sync.py", "38", 'MANIFEST_FILE = SKILLS_DIR / ".bundled_manifest"', ".bundled_manifest"), ("tools/skills_sync.py", "398", "def sync_skills", "<code>sync_skills()</code>")],
    [("agent/prompt_builder.py", "1242", "def build_skills_system_prompt", "<code>build_skills_system_prompt()</code>"), ("agent/prompt_builder.py", "1305", "def _render_skills_index", "<code>_render_skills_index()</code>"),
     ("agent/oneshot_footprint.py", "55", "ONESHOT_SKILLS_LOAD_GUIDANCE = (", "คำแนะนำ oneshot"), ("hermes_cli/config_defaults.py", "1398", '"index_desc_limit": 60', "index_desc_limit")],
    [("tools/skills_tool.py", "634", "def skill_view(", "<code>skill_view()</code>"), ("tools/skills_tool.py", "754", "SKILL_VIEW_SCHEMA = {", "schema"), ("tools/skills_tool.py", "779", "def _skill_view_with_bump", "<code>_skill_view_with_bump()</code>")],
    [("tools/skill_usage.py", "51", "def _usage_file", ".usage.json"), ("tools/skill_usage.py", "348", "def _empty_record", "<code>_empty_record()</code>"), ("tools/skill_usage.py", "502", "def bump_view", "<code>bump_view()</code>"), ("tools/skill_usage.py", "531", "def record_created", "<code>record_created()</code>")],
    [("tools/skill_manager_tool.py", "890", "SKILL_MANAGE_SCHEMA = {", "SKILL_MANAGE_SCHEMA"), ("tools/skill_manager_tool.py", "471", "def _create_skill", "<code>_create_skill()</code>"), ("tools/skill_manager_tool.py", "783", "record_created(name, agent_created=is_background_review(),", "created_by"), ("tools/skill_ledger.py", "298", "def append_entry(", "<code>append_entry()</code>")],
    [("agent/skill_utils.py", "281", "def get_disabled_skill_names", "<code>get_disabled_skill_names()</code>"), ("hermes_cli/config_defaults.py", "1445", '"curator": {', "curator"), ("agent/tool_executor.py", "1134", "tool %s completed", "log tool completed")],
]
HANDS_P = ("ใช้ CMD ธรรมดา (Win+R → <code>cmd</code>) หน้าต่างเดียว และ VS Code · ทุกกล่องอยู่ที่ <code>D:\\hermes-learn\\hermes-docker</code> · "
           "ไฟล์ที่สร้างเอง 7 ไฟล์: <code>lab52\\skillshow.py</code>, <code>skills\\lab52\\team-daily-report\\SKILL.md</code>, ข้อมูลตัวอย่าง/prompt 4 ไฟล์ และ <code>score.md</code> ใน <code>hermes-data\\lab52\\</code> · "
           "ใช้ <code>lab50\\tokens.py</code> จากบท 50 ซ้ำ · ผลทดลองทั้งหมดอยู่ใน <code>hermes-data\\lab52\\results\\</code> · <b>เรียก Claude จริง 4 ครั้ง</b> · ใช้เวลาประมาณ 45-60 นาที"
           + f"</p>\n    <p><b>ทำบท 52 ไปแล้ว?</b> ข้ามไป <a href=\"#s{_N0 + 1}\">กล่องที่ {_N0 + 1}</a> ได้เลย: ชุดเสริมลอง auto_load, ตู้ skill กลาง, ด่านอนุมัติ, การย้อนกลับ และ curator · สร้างไฟล์เอง 5 ไฟล์ · เรียก Claude 3 ครั้ง · ราว 40 นาที · คืนค่า config ทุกคีย์ท้ายชุด")
GH_EXTRA = ""
DESIGN = ("<b>(1) skill = ความรู้ของทีมที่แชร์เป็นไฟล์ได้:</b> SKILL.md เป็นข้อความธรรมดา เก็บใน Git ได้ ระบบที่มี Hermes หลายตัวใช้ <code>skills.external_dirs</code> ชี้ไปโฟลเดอร์กลางของทีมได้ (บท 71) · "
          "<b>(2) ดัชนีสั้น เนื้อเต็มเมื่อต้องใช้:</b> ต้นทุนต่อ turn = แค่ชื่อ + คำอธิบาย · ออกแบบ description ให้ชัดว่าใช้เมื่อไร เพราะเป็นสิ่งเดียวที่ Claude ใช้ตัดสินใจ · "
          "<b>(3) agent เขียนความรู้เองได้:</b> skill_manage + ledger + .usage.json ทำให้ตรวจย้อนหลังได้ว่าใครสร้าง/แก้อะไร ระบบองค์กรควรเปิด <code>skills.write_approval</code> ให้คนอนุมัติก่อน · "
          "<b>(4) ผู้ดูแล:</b> curator เก็บกวาดเฉพาะ skill ที่ agent สร้างเอง ส่วนที่คนสั่งต้องดูแลเอง · <b>(5) ความปลอดภัย:</b> skill คือคำสั่งที่ Claude ทำตาม skill จากภายนอกต้องผ่านการสแกน (hub install สแกนเสมอ)")
CHECKLIST = [
    "เล่นภาพเดียวจบครบทุกขั้น และเล่าได้ว่า skill ไปอยู่ใน prompt ตอนไหน แค่ไหน",
    "เขียน SKILL.md เอง แล้ว Hermes เห็นใน skills list และ prompt-size",
    "เทียบ r1 (มี skill) กับ r2 (ปิด skill) ทั้งผลงานและ token",
    "ให้ Hermes สร้าง skill เอง แล้วห้องใหม่ใช้ skill นั้นได้",
    "ตรวจ log 3 ไฟล์ และเก็บ log + สำเนา skill เป็นไฟล์ใน results",
    "ชุดเสริม: เห็นคำตอบต่างกันก่อนและหลัง auto_load, อนุมัติคำขอแก้, ย้อนกลับด้วย id และ restore จากกรุ",
    "กรอก score.md ครบ (15 ข้อ, ความครบ, นาทีที่แก้เอง, ตาราง token, คำถามท้าย)",
]
GOALS = [
    "รู้ว่า skill คือโฟลเดอร์ที่มี SKILL.md ใน hermes-data\\skills และต่างจาก memory กับประวัติแชตยังไง",
    "เข้าใจว่า system prompt มีแค่ดัชนี skill และเนื้อเต็มมาทาง skill_view (วัดได้ด้วย prompt-size)",
    "เขียน skill เอง ปิด/เปิดด้วย skills.disabled และเทียบผลงานกับ token",
    "เห็น agent เขียน skill เองด้วย skill_manage และอ่านสถานะใน .usage.json กับ ledger",
    "ตรวจ log ให้คะแนนตัวเองด้วย score.md และสรุปปัญหาและอุปสรรคที่เจอ",
]
PREREQ = "บท 13 (bind mount), บท 30 (<code>python3 - &lt; ไฟล์</code>), บท 41 (Tool Search), บท 49 (skill ติดเครื่อง, <code>--query-file</code>, stream-json, score.md), บท 50 (tokens.py, ห้องใหม่จำไม่ได้), บท 51 (memory, prompt-size)"
FILES_MD = ["`hermes_constants.py:1407` · `tools/skills_sync.py:38`, `:398`",
            "`agent/prompt_builder.py:1242`, `:1305` · `agent/oneshot_footprint.py:55` · `hermes_cli/config_defaults.py:1398`",
            "`tools/skills_tool.py:634`, `:754`, `:779` · `tools/skill_usage.py:51`, `:348`, `:502`, `:531`",
            "`tools/skill_manager_tool.py:471`, `:783`, `:890` · `tools/skill_ledger.py:298`",
            "`agent/skill_utils.py:281` · `hermes_cli/config_defaults.py:1445` · `agent/tool_executor.py:1134`"]
OPEN_Q = ["ตัวเลข token และการตัดสินใจโหลด skill ในบทเป็นของ mock: รอผลจริงบน Windows ว่า Claude จริงเรียก skill_view ใน r1 ไหม (งาน oneshot ได้คำแนะนำให้โหลดเฉพาะความรู้ที่ไม่มี)",
          "SKILL.md ที่สร้างจาก Windows ผ่าน bind mount: ยังไม่ยืนยันว่า skill_manage เขียนลงโฟลเดอร์ lab52 ที่ Windows สร้างได้ไม่ติดสิทธิ์",
          "`hermes config set skills.disabled` เตือนว่าไม่รู้จักคีย์ แต่ใช้ได้จริงใน cloud: ยังไม่ยืนยันว่าเป็นบั๊กหรือคีย์ที่ตั้งใจไม่ประกาศ"]
NOTES_TOP = ("> ผลตัวอย่างเป็นผลจริงจาก cloud (2026-12-21) กับ image v0.23.6 · **cloud ไม่มี API key จริง จึงใช้ mock server แทน Claude**: ไฟล์ skill, .usage.json, ledger, prompt-size และ log เป็นของจริง แต่คำตอบและตัวเลข token เป็นของ mock\n"
             "> **เรียก Claude จริง 4 ครั้ง** (ชุดเสริมท้ายบทเรียกเพิ่ม 3 ครั้ง ทำแยกได้) · ไฟล์ที่สร้างเอง 7 ไฟล์ · ผลทดลองทั้งหมดอยู่ใน `hermes-data\\lab52\\results\\` · **ยังไม่ได้ทดสอบบน Windows**")
MERMAID = """flowchart TD
  S[(hermes-data/skills/หมวด/ชื่อ/SKILL.md)] -->|frontmatter| PB[build_skills_system_prompt]
  PB -->|ดัชนี ชื่อ+คำอธิบาย| SP[system prompt]
  CFG[(config.yaml skills.disabled)] -.ข้าม.-> PB
  P[prompt ใน lab52/*.txt] -->|--query-file| G[gateway]
  SP --> G
  G <--> A[Claude]
  A -->|skill_view| V[skill_view]
  V -->|เนื้อเต็ม| A
  V -->|bump_view/use| U[(skills/.usage.json)]
  A -->|skill_manage create| M[_create_skill]
  M --> S
  M -->|append_entry| L[(skills/.curator_ledger.jsonl)]
  G -->|tool completed / API call| LOG[(logs/agent.log)]
  G -->|stream-json| J[(lab52/results/*.jsonl)]
  J --> K[tokens.py → tokens.md]
  K --> Y[score.md]"""
QUIZ = [
    (1, "ทำไมเพิ่ม SKILL.md ยาว ~1,500 byte แล้ว skills index ใน prompt-size โตแค่ ~166 byte",
     ["prompt-size วัดผิด", "system prompt มีแค่ชื่อ + คำอธิบายสั้นของ skill เนื้อเต็มมาเมื่อ Claude เรียก skill_view", "Hermes บีบอัด SKILL.md", "skill ใหม่ยังไม่ถูกอ่าน"],
     "หัวข้อ 2.2 · กล่องที่ 6 และ 14"),
    (2, "ถ้าอยากให้ Hermes ไม่ใช้ skill ตัวหนึ่งชั่วคราวโดยไม่ลบไฟล์ ทำยังไง",
     ["ลบบรรทัด description", "restart container", "ใส่ชื่อใน <code>skills.disabled</code> ของ config.yaml", "ย้ายไฟล์ไปไว้ใน lab52"],
     "<code>agent/skill_utils.py:281</code> · กล่องที่ 19"),
    (0, "skill ที่ Hermes สร้างตอนคุณสั่งในห้องปกติ มี <code>created_by</code> เป็นอะไร และ curator ดูแลไหม",
     ["<code>learn</code> · curator ไม่ดูแล", "<code>agent</code> · curator ดูแล", "<code>null</code> · curator ดูแล", "<code>user</code> · curator ไม่ดูแล"],
     "<code>tools/skill_usage.py:541</code> · กล่องที่ 26 และ 33"),
    (3, "ข้อไหนอธิบายความต่างของ skill กับประวัติแชต (บท 50) ถูก",
     ["skill อยู่ใน state.db เหมือนประวัติแชต", "skill ใช้ได้แค่ห้องที่สร้าง", "ประวัติแชตข้ามห้องได้ skill ข้ามไม่ได้", "skill อยู่ในดัชนีของทุกห้องใหม่ ประวัติแชตอยู่แค่ห้องเดียว"],
     "กล่องที่ 28 เทียบบท 50 กล่องที่ 23"),
    (1, "turn ที่ใช้ skill แพงกว่าไม่ใช้เพราะอะไร",
     ["skill คิดเงินแยก", "มีรอบ skill_view เพิ่ม 1 รอบ และเนื้อ SKILL.md ถูกต่อท้าย prompt ในรอบถัดไป", "skill ปิด cache", "skill ทำให้ output ยาว 2 เท่า"],
     "agent.log API call #1-#3 ของ r1 (กล่องที่ 32)"),
]
LEARN = [
    ("เรื่องที่จะเข้าใจ", [
        "skill คือโฟลเดอร์ SKILL.md ใน hermes-data\\skills: frontmatter + เนื้อ",
        "system prompt มีแค่ดัชนี (ชื่อ + คำอธิบาย ≤ 60 ตัวอักษร) เนื้อเต็มมาทาง skill_view",
        "Hermes จดสถานะ skill ไว้ใน .usage.json และ .curator_ledger.jsonl และ curator ดูแลแค่ skill ที่ agent สร้างเอง",
        "skill ต่างจาก memory (ทั้งก้อนทุก turn) และประวัติแชต (ห้องเดียว) ยังไง",
    ]),
    ("สิ่งที่จะลงมือทำเป็น", [
        "เขียน SKILL.md เองให้ Hermes ทำงานตามมาตรฐานทีม",
        "วัดต้นทุนของ skill ด้วย <code>hermes prompt-size</code> และตาราง token",
        "ปิด/เปิด skill ด้วย <code>skills.disabled</code> และเทียบผล",
        "ให้ Hermes เขียน skill เองด้วย skill_manage แล้วตรวจไฟล์ สถิติ และ log",
    ]),
]
OUTCOMES = [
    ("ขั้น 6, 14: เพิ่ม skill 1 ตัว ดัชนีโตแค่ ~166 B",
     "เพิ่ม skill ได้หลายตัวโดยไม่ทำให้ทุก turn แพงขึ้นมาก · ลงทุนกับ description ให้ดี"),
    ("ขั้น 17 เทียบ 21: มี skill ได้รายงานตรงรูปแบบ (และตัดรหัสผ่าน) แลกกับรอบเพิ่ม 1 รอบ",
     "ใช้ skill เก็บมาตรฐานงานของทีมแทนการเขียนคำสั่งยาวทุกครั้ง"),
    ("ขั้น 24, 26: agent เขียน skill เอง มี created_by และ ledger",
     "ตรวจย้อนหลังได้ว่า agent เรียนรู้อะไรเพิ่ม และย้อนกลับได้"),
    ("ขั้น 28: ห้องใหม่ใช้ skill ที่เพิ่งเกิด",
     "skill เป็นความรู้ข้ามห้อง (และข้าม Hermes ได้ถ้าแชร์โฟลเดอร์)"),
]

_PROB = [
    ("อ่านคำตอบในไฟล์ .jsonl ยาก ตรวจกับดักไม่สะดวก", "Windows", "stream-json แตกคำตอบเป็นบรรทัด <code>text</code> ทีละไม่กี่ตัวอักษร (<code>on_text_delta()</code> <code>hermes_cli/stream_json.py:58</code>) คำตอบเต็มอยู่ในบรรทัด <code>result</code> ที่มี tokens ปน", "ใช้ <code>lab50\\answer.py</code> (กล่องที่ 30) พิมพ์ <code>result.text</code> ของทุกไฟล์ให้อ่านง่าย ไม่เรียก Claude ซ้ำ"),
    ("<code>hermes config set skills.disabled</code> เตือน <code>not a recognized config key</code>", "cloud", "ตัวตรวจคีย์ของ <code>config set</code> ไม่มี <code>skills.disabled</code> ในรายการ แต่ <code>get_disabled_skill_names()</code> (<code>agent/skill_utils.py:281</code>, <code>:289</code>) อ่านคีย์นี้จริง", "ยืนยันด้วย <code>skills list</code> ว่า Status = disabled · เป็นข้อจำกัดของ Hermes รุ่นนี้ (คำเตือนไม่ตรงความจริง)"),
    ("ใส่ <code>'[\"team-daily-report\"]'</code> แบบ PowerShell ใน CMD", "ข้อควรระวัง", "CMD ไม่ถือ <code>'</code> เป็นเครื่องหมายคำพูด และส่ง <code>\"</code> ต่อแบบไม่เหมือน PowerShell", "พิมพ์ <code>[team-daily-report]</code> ไม่มีคำพูด (YAML อ่านเป็น list ได้)"),
    ("skill ที่สั่งสร้างได้ <code>created_by: learn</code> ไม่ใช่ <code>agent</code>", "cloud", "สร้างตอนผู้ใช้สั่ง (foreground) <code>is_background_review()</code> = False (<code>tools/skill_manager_tool.py:783</code>)", "curator ไม่ดูแล skill นี้ ต้องลบ/แก้เอง หรือ <code>hermes curator adopt thai-date</code>"),
    ("skill ที่เขียนมือมี <code>created_by: null</code>", "cloud", "ไม่ได้ผ่าน skill_manage แถวใน .usage.json ถูกสร้างตอนเปิดใช้ครั้งแรกด้วยค่าเริ่มต้น (<code>tools/skill_usage.py:348</code>)", "ปกติ · curator status นับเป็น unmanaged"),
    ("skill_manage สร้างได้แต่มี <code>lint_warnings</code>", "cloud", "ตัวตรวจรูปแบบเทียบกับ skill อื่น: ไม่มี version, author, license, tags, <code>## When to Use</code>", "ไม่ขวาง · SKILL.md ที่เขียนเองในบทใส่ <code>## When to Use</code> แล้ว · สั่ง patch ให้ครบได้"),
    ("Claude อาจไม่โหลด skill ในงาน oneshot", "ข้อควรระวัง", "งาน <code>--query-file</code> ได้คำแนะนำแบบสั้น ให้โหลดเฉพาะความรู้ที่ไม่มี (<code>agent/oneshot_footprint.py:55</code>) ต่างจากห้องปกติที่บอกให้โหลดถ้าเกี่ยวแม้นิดเดียว", "เขียน description ให้ชัดว่าเป็นรูปแบบเฉพาะของทีม · ถ้ายังไม่โหลด ให้บอกในคำสั่งว่า \"ใช้ skill ที่เกี่ยวข้อง\""),
    ("ข้อจำกัดของการทดลองใน cloud", "cloud", "ไม่มี API key จริง คำตอบ การตัดสินใจเรียก tool และตัวเลข token มาจาก mock", "รอผลจริงบน Windows แล้วแก้ตัวเลขและตารางในบท"),
]
_TOKTAB = [
    ("r1-with-skill (มี skill)", "33,550", "3 รอบ: ตัดสินใจ → skill_view → read_file → ตอบ · เนื้อ SKILL.md ~1,300 ตัวอักษรต่อท้าย prompt ในรอบที่ 2-3"),
    ("c3-create (สร้าง skill)", "22,090", "2 รอบ · เนื้อ SKILL.md ทั้งไฟล์อยู่ใน output ของ Claude (output สูงกว่า turn อื่น)"),
    ("d4-use-new (ใช้ skill ใหม่)", "21,741", "2 รอบ · skill สั้น (497 B) จึงถูกกว่า r1"),
    ("r2-no-skill (ปิด skill)", "21,540", "2 รอบ: read_file → ตอบ · ไม่มีเนื้อ skill"),
]
_MORE = [
    ("ให้ Hermes แก้ skill ด้วย action <code>patch</code> (เช่นเพิ่ม version/author ตาม lint)", "patch_count ใน .usage.json และ ledger action=patch · ย้อนกลับด้วย <code>hermes curator rollback &lt;id&gt;</code> (id จาก <code>curator ledger</code>)", "skillshow.py"),
    ("ตั้ง <code>skills.index_desc_limit</code> เป็น 200", "description ยาวขึ้นในดัชนี: Claude เลือก skill แม่นขึ้นไหม และ prompt-size โตเท่าไร", "prompt-size + ตาราง token"),
    ("ปิด skill ติดเครื่องที่ไม่ใช้ (<code>hermes skills config</code>)", "ดัชนีเล็กลง = ทุก turn ถูกลง", "prompt-size ก่อน/หลัง"),
]
AFTER = [
    ("tokens", "6.1 ผลการใช้ token: ขั้นไหนกินมาก เพราะอะไร",
     '    <p>ตัวเลขจาก <code>results\\tokens.md</code> ใน cloud (mock) · <b>ของคุณจะต่าง แต่ลำดับควรคล้ายกัน</b> ให้คัดตัวเลขจริงลงส่วน ง ของ score.md · คำสั่งดู token: <code>tokens.py</code> (ต่อ turn), <code>findstr /c:"API call #" ...agent.log</code> (ต่อรอบ), <code>hermes prompt-size</code> (ขนาดดัชนี skill)</p>\n'
     '    <div class="table-wrap"><table class="shape"><tr><th>turn (เรียงจากแพงไปถูก)</th><th>prompt รวม (mock)</th><th>เพราะอะไร</th></tr>\n'
     + "\n".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in _TOKTAB) + "</table></div>\n"
     '    <p><b>สรุป:</b> ต้นทุนของ skill มี 2 ส่วน: (1) ดัชนีที่จ่ายทุก turn (~166 B ต่อ skill ภาษาไทย) และ (2) เนื้อเต็มที่จ่ายเฉพาะ turn ที่เรียก skill_view (+1 รอบ + ขนาด SKILL.md) · '
     'ไฟล์ผลทดลองที่เก็บไว้: <code>r1-with-skill.jsonl</code>, <code>r2-no-skill.jsonl</code>, <code>c3-create.jsonl</code>, <code>d4-use-new.jsonl</code>, <code>tokens.md</code>, <code>agent-skills.log</code>, <code>skills-lab52\\</code>, <code>score.md</code></p>'),
    ("problems", "6.2 ปัญหาและอุปสรรคที่เจอ",
     '    <p>ปัญหาที่เจอจริงตอนทดลองใน cloud (2026-12-21) และข้อจำกัดของ Hermes ที่พบ · <b>ผลจาก Windows ที่คุณแปะกลับมาจะถูกเพิ่มในตารางนี้</b> ใช้เขียนบันทึกฝึกงานได้</p>\n'
     '    <div class="table-wrap"><table class="shape"><tr><th>ปัญหา</th><th>เจอที่</th><th>สาเหตุ</th><th>วิธีแก้ / ข้อสรุป</th></tr>\n'
     + "\n".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in _PROB) + "</table></div>"),
    ("more", "6.3 การทดลองเพิ่มที่น่าทำ (ถ้ามีเวลา)",
     '    <div class="table-wrap"><table class="shape"><tr><th>ลองอะไร</th><th>จะได้เห็นอะไร</th><th>วัดด้วย</th></tr>\n'
     + "\n".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in _MORE) + "</table></div>"),
] + EXTRA_AFTER(k)

for _b in B:
    if _b["clip"]:
        assert _b.get("out_plain") and _b.get("gist") and _b.get("read"), _b["title"]
