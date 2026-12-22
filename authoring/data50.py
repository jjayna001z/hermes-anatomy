# data50.py: เนื้อหาบท 50 sessions และ state.db (phase 5 บทแรก)
# ทดสอบคำสั่งใน cloud 2026-12-21 กับ image v0.23.6 + mock server แทน Claude (cloud ไม่มี API key จริง)
# token ในผลตัวอย่างเป็นของ mock ที่จำลอง prompt caching · รูปแบบ ไฟล์ แถวใน state.db และ log เป็นของจริง
import json, os, re
from common import *  # noqa
from sum50 import SUMMARY  # noqa

NN = "50"
SLUG = "50-sessions"
TITLE = "sessions และ state.db"
PHASE_TXT = "Phase 5: State · บทแรกของ phase"
ANATOMY = ["sessions"]
ANATOMY_CURRENT = "sessions"
SHELLS_MD = "[CMD] (Hermes ทำงานใน container ผ่าน `docker compose exec`) · [Container] ไม่ต้องเข้า"
ISN = PRN = BR = ""


def setup(isn, prn, br):
    global ISN, PRN, BR
    ISN, PRN, BR = isn, prn, br


_HERE = os.path.dirname(os.path.abspath(__file__))
_SID = re.compile(r"local-([0-9a-f]{8})[0-9a-f]{56}")
short = lambda s: _SID.sub(r"local-\1…", s)
_r = lambda f: open(os.path.join(_HERE, "lab50", f), encoding="utf-8").read()
_t = lambda f: short("\n".join(l.rstrip() for l in _r(f).rstrip().split("\n")))
_tl = lambda f: re.sub(r"(?m)^\d+:", "", _t(f))   # ผลของ grep -n ใน cloud → แบบ findstr (ไม่มีเลขบรรทัด)
NOTES, P1, P2, P3, P4 = _r("notes.md"), _r("p1-codename.txt"), _r("p2-notes.txt"), _r("p3-ask.txt"), _r("p4-search.txt")
SESS_PY, TOK_PY, ANS_PY = _r("sessions.py"), _r("tokens.py"), _r("answer.py")
ANS = _t("50-answers.out")
STATS0, STATS1 = _t("50-stats-before.out"), _t("50-stats-after.out")
LIST0, LISTALL = _t("50-list.out"), _t("50-list-all.out")
S0, S1, SDEMO = _t("50-sessions-before.out"), _t("50-sessions-after1.out"), _t("50-sessions-demo.out")
TOK1, TOK2 = _t("50-tokens1.out"), _t("50-tokens2.out")
INS = _t("50-insights.out")
INS = "\n".join(INS.split("\n")[:39])
EXPORT = _t("50-export.out")
T1ERR = _t("50-turn1.err")
GWALL = _tl("50-gw-all.out")
AGALL = _tl("50-ag.out")
AGAPI = "\n".join(l if len(l) < 240 else l[:237] + "…" for l in _tl("50-ag-api.out").split("\n"))
ERRS = _tl("50-err.out")


def _jl(f, keep=("text", "tool_use", "tool_result", "result")):
    out = []
    for l in _r(f).strip().split("\n"):
        if '"type": "result"' in l:   # บรรทัด result: ย่อเฉพาะข้อความคำตอบ ให้เห็น tokens ครบ
            e = json.loads(l)
            if len(e.get("text", "")) > 90:
                e["text"] = e["text"][:90] + "…"
            l = json.dumps(e, ensure_ascii=False)
        out.append(short(l if len(l) < 260 or '"type": "result"' in l else l[:257] + "…"))
    return "\n".join(out)


TURN1, TURN2, TURN3N, TURN4 = _jl("50-turn1.jsonl"), _jl("50-turn2.jsonl"), _jl("50-turn3-new.jsonl"), _jl("50-turn4-search.jsonl")
TURN3 = _jl("50-turn3.jsonl")
D50 = DD + r"\lab50"
RES = D50 + r"\results"
MOCK = "(ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: รูปแบบผล แถวใน state.db และ log เป็นของจริง แต่คำตอบ เวลา และ<b>ตัวเลข token เป็นของ mock</b> ที่จำลอง prompt caching)"
UNT = "ยังไม่ได้ทดสอบบน Windows"
WINR = "ผลจริงจาก Windows ของผู้เรียน (2026-12-21, claude-opus-5-5)"
CLOUDX = "ตัวอย่างจาก cloud (mock แทน Claude: รูปแบบจริง แต่ตัวเลขและเลข session ไม่ตรงกับ Windows) · ยืนยันบน Windows แล้วว่าได้ผลแบบเดียวกัน"
UP = " Container hermes-learn-hermes-1 Running"
SIDX = "local-d024a0ac"   # 14 ตัวแรกของ session lab50-demo จากผลจริงบน Windows (ของผู้เรียนแต่ละคนต่างกัน)
RUN_S = r"docker compose exec -T -u hermes hermes python3 - < lab50\sessions.py"
RUN_SD = r"docker compose exec -T -u hermes hermes python3 - lab50-demo < lab50\sessions.py"
RUN_T = r"docker compose exec -T -u hermes hermes python3 - lab50 < lab50\tokens.py"
RUN_A = r"docker compose exec -T -u hermes hermes python3 - lab50 < lab50\answer.py"


def chat(prompt, out, name="lab50-demo", create=False):
    c = f" -c {name}" + (" --create-if-missing" if create else "") if name else ""
    return f"docker compose exec -T hermes hermes chat{c} --query-file /opt/data/lab50/{prompt} --format stream-json > {RES}\\{out}"


# ---------- ตัวละครของบท 50 ----------
CLAUDE = n("claude", "Claude (Anthropic API)", "external", "หัวหน้าเชฟ: คิดว่าจะทำอะไร แต่ไม่ได้จับของเอง")
LAB = n("lab", r"hermes-data\lab50 ↔ /opt/data/lab50", "volume")
RESN = n("resn", r"hermes-data\lab50\results\ (ผลทดลอง)", "volume", "แฟ้มเก็บหลักฐานการทดลองของคุณ")
DB = n("db", r"hermes-data\state.db ↔ /opt/data/state.db", "volume", "สมุดบัญชีของร้าน: ทุกโต๊ะ (session) ทุกออเดอร์ (message) และยอดเงิน (token)")
GW = n("gw", "gateway (agent loop ใน container)", "container", "ผู้จัดการร้าน: รับออเดอร์ หาโต๊ะเดิม แล้วส่งเข้าครัว")
SESS = n("sess", "ตัวหา/สร้าง session (-c ชื่อ)", "container", "พนักงานต้อนรับ: ถามชื่อโต๊ะที่จองไว้ ถ้าไม่มีก็เปิดโต๊ะใหม่ให้")
TOOLN = n("tooln", "tool ของ Hermes (memory / read_file / search_files / session_search)", "container")
MEMN = n("mem", r"hermes-data\memories\MEMORY.md ↔ /opt/data/memories/MEMORY.md", "volume", "สมุดประจำร้านที่ทุกโต๊ะเห็น (บท 51)")
PYH = n("pyh", "python3 ใน container (user hermes)", "container")
F_S = n("fs1", r"lab50\sessions.py", "host")
F_T = n("ft", r"lab50\tokens.py", "host")
F_A = n("fa", r"lab50\answer.py", "host")
GWLOGN = n("gwlog", r"hermes-data\logs\gateway.log", "volume", "สมุดรับ-ส่งงานหน้าร้าน")
AGLOGN = n("aglog", r"hermes-data\logs\agent.log", "volume", "สมุดของครัว: จดทุกครั้งที่ส่งงานไปหา Claude พร้อม token")
ERRLOGN = n("errlog", r"hermes-data\logs\errors.log", "volume")
JSONL = n("jsonl", r"results\turn*.jsonl (ใบบันทึก stream-json)", "volume")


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


def py_flow(script, fnode_, arg, read_label, read_detail, out):
    cmd = f"docker compose exec -T -u hermes hermes python3 -{(' ' + arg) if arg else ''} < {script}"
    return F([CMD, fnode_, CLI, PYH, DB], [
        ("cmd", fnode_["id"], "CMD ส่งไฟล์เข้า stdin (<)", "<code>&lt;</code> เป็นของ CMD: เปิดไฟล์บน Windows แล้วป้อนเป็น stdin (บท 30)", "stdin", script),
        (fnode_["id"], "cli", "compose รับ stdin (-T)", "<code>-T</code> = ไม่ขอ TTY จึงส่ง stdin ผ่านได้", "คำสั่ง", cmd.split(" < ")[0]),
        ("cli", "pyh", "exec เป็น user hermes (-u hermes)", "<code>python3 -</code> = อ่านโปรแกรมจาก stdin" + (f" · <code>{arg}</code> = <code>sys.argv[1]</code>" if arg else ""), "process", "uid=10000 python3 -" + (f" {arg}" if arg else "")),
        ("pyh", "db", read_label, read_detail, "SQL", "file:/opt/data/state.db?mode=ro"),
        ("pyh", "cmd", "ผลขึ้นจอ", "", "ผลจริงจาก cloud (token เป็นของ mock)", out)])


def chat_flow(prompt, out, tools, name="lab50-demo", create=False, resume=True, search=False):
    cmd = chat(prompt, out, name, create)
    nodes = [CMD, CLI, ENG, SHIM, HC, LAB, GW, SESS, DB, CLAUDE] + ([TOOLN] if tools else []) + ([MEMN] if any(t[0] == "memory" for t in tools) else []) + [JSONL]
    st = [("cmd", "cli", "พิมพ์คำสั่ง", "อยู่ที่ <code>hermes-docker</code> · <code>&gt;</code> ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:", "คำสั่ง", cmd),
          ("cli", "eng", "exec เข้า container ที่รันอยู่ (-T ไม่ขอ TTY)", "", "API", "POST /containers/hermes-learn-hermes-1/exec"),
          ("eng", "shim", "เริ่มเป็น root", "", "process", "uid=0 /opt/hermes/bin/hermes chat ..."),
          ("shim", "hc", "สลับเป็น user hermes", "<code>docker/hermes-exec-shim.sh:87</code> (บท 22)", "process", "uid=10000 hermes chat ..."),
          ("hc", "lab", "อ่าน prompt จากไฟล์ (--query-file)", "<code>_read_query_file()</code> <code>hermes_cli/main_query_file.py:9</code> (บท 49)", "prompt", {"p1-codename.txt": P1, "p2-notes.txt": P2, "p3-ask.txt": P3, "p4-search.txt": P4}[prompt].strip()),
          ("hc", "gw", "ส่งงานให้ gateway", "stream-json ใช้ทาง <code>launch_gateway_chat()</code> <code>hermes_cli/gateway_chat_startup.py:33</code> (บท 49) · source ของ session = <code>oneshot</code> เพราะเป็นงานครั้งเดียว (<code>hermes_cli/gateway_chat.py:226</code>)", "gateway.log", "inbound message: platform=local user=h:… chat=h:… msg_len=…")]
    if name and create:
        st.append(("gw", "sess", "-c lab50-demo --create-if-missing", "หา session ที่ title = <code>lab50-demo</code> · ไม่เจอจึงสร้างใหม่และตั้ง title ให้ (<code>hermes_cli/_parser.py:290</code>)", "sessions (แถวใหม่)",
                   "id=local-d024a0ac… source=oneshot title=lab50-demo title_source=user",
                   "session คือห้องสนทนา 1 ห้องที่มีเลขประจำตัว ทุกข้อความในห้องถูกจดใน state.db ถ้าให้ชื่อห้อง (-c) ครั้งหน้าก็กลับมาคุยห้องเดิมได้",
                   "จองโต๊ะไว้ในชื่อ lab50-demo ครั้งหน้าบอกชื่อ พนักงานก็พาไปโต๊ะเดิม"))
        st.append(("sess", "db", "INSERT แถวใน sessions", "ตาราง <code>sessions</code> (<code>persistence/sqlite/_schema_ddl.py:139</code>)", "แถว", "message_count=0 input_tokens=0 ..."))
    elif name:
        st.append(("gw", "sess", "-c lab50-demo (กลับห้องเดิม)", "หา session ล่าสุดที่ title = <code>lab50-demo</code> (<code>hermes_cli/_parser.py:288</code>)", "session", "id=local-d024a0ac… (เดิม)"))
        st.append(("sess", "db", "โหลดประวัติจาก messages", "ทุกแถวของ session นี้กลายเป็น history ที่ส่งไปหา Claude (บท 32)", "history",
                   "user / assistant ของ turn ก่อน ๆ" + (" (4 แถว รวม memory)" if prompt == "p2-notes.txt" else " (8 แถว รวม tool 2 ครั้ง)"),
                   "Claude จำอะไรไม่ได้เอง ทุก turn Hermes ต้องส่งประวัติทั้งห้องไปใหม่ ห้องยิ่งยาว prompt ยิ่งใหญ่",
                   "ทุกครั้งที่สั่งเพิ่ม พนักงานต้องอ่านออเดอร์เก่าของโต๊ะนี้ให้เชฟฟังใหม่หมด"))
    else:
        st.append(("gw", "sess", "ไม่มี -c = session ใหม่", "ไม่มีชื่อห้อง จึงสร้างห้องใหม่ที่ว่างเปล่า ไม่มีประวัติของ lab50-demo", "sessions (แถวใหม่)", "title=(ไม่มี) history=0 แถว",
                   "ห้องใหม่ไม่เห็นข้อความของห้องอื่น Claude จึงไม่รู้สิ่งที่บอกไว้ในห้องเก่า", "ลูกค้าคนเดิมแต่นั่งโต๊ะใหม่ พนักงานไม่รู้ว่าโต๊ะเก่าสั่งอะไรไว้"))
    st.append(("gw", "claude", "ส่ง system + tools + history + ข้อความใหม่", "prefix ที่เหมือนครั้งก่อนอ่านจาก cache (cache_read) ส่วนใหม่คิดเต็มราคา", "usage ที่ได้กลับ", "in / out / cache_read / cache_write"))
    for nm, hint, what in tools:
        st.append(("claude", "tooln", f"tool_use: {nm}", what, "tool call", f"{nm} {hint}"))
        if nm == "memory":
            st.append(("tooln", "mem", "เขียน MEMORY.md", "<code>memory_tool.py:418</code> (บท 51) · ไม่ได้อยู่ใน state.db แต่เป็นไฟล์แยก ทุกห้องใหม่จะเห็น", "ไฟล์", "hermes-data\\memories\\MEMORY.md\nProject codename: ส้มตำ-42",
                       "ความจำถาวร (memory) คนละที่กับประวัติแชต: ประวัติอยู่ใน state.db ของห้องเดียว ส่วน MEMORY.md ถูกใส่ใน system prompt ของทุกห้องใหม่",
                       "จดไว้ในสมุดประจำร้าน (ทุกโต๊ะเห็น) แทนที่จะจดในบิลของโต๊ะนี้"))
        if nm == "session_search":
            st.append(("tooln", "db", "ค้น FTS5 ใน messages", "<code>session_search()</code> <code>tools/session_search_tool.py:980</code> ค้นตาราง <code>messages_fts</code> (<code>persistence/sqlite/_schema_ddl.py:696</code>)", "ผล",
                       '{"mode": "discover", "results": [{"title": "lab50-demo", "snippet": "…ส้มตำ-42…"}]}',
                       "state.db ไม่ได้เก็บแค่ข้อความ แต่มีดัชนีค้นคำ (FTS5) ด้วย tool session_search จึงค้นข้อความจากทุกห้องเก่าได้ โดยไม่ต้องโหลดประวัติทั้งห้องเข้า prompt",
                       "ค้นสมุดบัญชีเล่มเก่าด้วยดัชนีท้ายเล่ม แทนการอ่านทุกหน้า"))
        st.append(("tooln", "claude", "tool result กลับไปหา Claude", "= เรียก Claude อีก 1 รอบ (prompt ทั้งก้อนถูกส่งซ้ำ)", "tool result", "{...}"))
    st += [("gw", "db", "append ข้อความ + บวก token", "<code>append_message()</code> <code>hermes_state.py:420</code> ต่อแถวใน <code>messages</code> · <code>update_token_counts()</code> <code>persistence/sqlite/conversation/_store/usage.py:101</code> บวกยอดในแถว <code>sessions</code>", "แถวใหม่",
            "messages: user, assistant" + (" (+ assistant ขอ tool, tool)" if tools else "") + "\nsessions: message_count, api_call_count, input/output/cache_*_tokens"),
           ("hc", "jsonl", "CLI พิมพ์ใบบันทึกทาง stdout → CMD เก็บลงไฟล์", "<code>emit_result()</code> <code>hermes_cli/stream_json.py:87</code> · tokens ในบรรทัด result = <b>ยอดสะสมของทั้ง session</b>", "บรรทัด result (ผลจริงบน Windows)",
            [l for l in {"turn1.jsonl": TURN1, "turn2.jsonl": TURN2, "turn3.jsonl": TURN3, "turn3-new.jsonl": TURN3N, "turn4-search.jsonl": TURN4}[out].split("\n") if '"result"' in l][0])]
    return F(nodes, st)


def exec_box(title, purpose, sub, plain, explain, note, code, errors, flow_detail, out_title, clip=True, read_node=None, **kw):
    cmd = f"docker compose exec -T hermes hermes {sub}"
    d = dict(title=title, sh="cmd", cwd=H, purpose=purpose, cmd=cmd, plain=plain, explain=EXEC_EXPLAIN + " · " + explain, note=note, code=code, errors=errors, clip=clip,
             flow=exec_flow(cmd, sub, flow_detail, read_node or DB, "อ่าน state.db", "ผ่านชั้น persistence ของ Hermes (บท 30)", out_title, code))
    d.update(kw)
    return d


def find_box(title, purpose, cmd, plain, explain, note, code, errors, node, label, detail, clip=True, **kw):
    d = dict(title=title, sh="cmd", cwd=H, purpose=purpose, cmd=cmd, plain=plain, explain=explain, note=note, code=code, errors=errors, clip=clip,
             flow=F([CMD, WIN, node], [("cmd", "win", "เรียก findstr / type", "", "คำสั่ง", cmd),
                                       ("win", node["id"], label, detail, "ผล", code if len(code) < 1500 else code[:1500] + "\n…")]))
    d.update(kw)
    return d


LOGNOTE = "เวลาใน log เป็นเวลาของ container (UTC ช้ากว่าเวลาไทย 7 ชั่วโมง บท 49) · ของคุณมีบรรทัดเก่าจากบทก่อน ๆ อยู่ด้านบน ให้ดูบรรทัดท้าย ๆ"

B = [
    dict(title="เข้าโฟลเดอร์ hermes-docker", sh="cmd", cwd="ที่ไหนก็ได้", purpose="ทุกกล่องในบทนี้รันที่โฟลเดอร์นี้ (Hermes ตัวจริงของคุณ)",
         cmd=r"cd /d D:\hermes-learn\hermes-docker", plain="ย้ายหน้าต่าง CMD ไปอยู่ที่โฟลเดอร์ hermes-docker",
         explain="`cd /d` = เปลี่ยนโฟลเดอร์และไดรฟ์ (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้",
         note="prompt เปลี่ยนเป็น", code=r"D:\hermes-learn\hermes-docker>", errors=["`The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (บท 20)"], clip=False,
         flow=F([CMD, FS], [("cmd", "fs", "เปลี่ยนโฟลเดอร์ปัจจุบัน", "", "prompt", r"D:\hermes-learn\hermes-docker>")])),
    dict(title="ให้ CMD แสดง UTF-8", sh="cmd", cwd=H, purpose="ภาษาไทยในผลของสคริปต์และ log แสดงถูก", cmd="chcp 65001",
         plain="สลับหน้าต่างนี้ให้แสดงตัวอักษรแบบ UTF-8", explain="บท 23 · เปลี่ยนอะไร: การแสดงผลของหน้าต่างนี้", note="", code="Active code page: 65001", errors=["undo: ปิดหน้าต่าง"], clip=False,
         flow=F([CMD], [("cmd", "cmd", "เปลี่ยน code page", "เคยอธิบายแล้วในบท 23", "ผล", "Active code page: 65001")])),
    dict(title="ให้ Hermes ตัวจริงรันอยู่", sh="cmd", cwd=H, purpose="ทุกการคุยในบทนี้ส่งเข้า gateway ใน container ที่รันอยู่", cmd="docker compose up -d",
         plain="เปิด Hermes ถ้ายังไม่ได้เปิด (ถ้าเปิดอยู่แล้วจะไม่เปลี่ยนอะไร)", explain="บท 11 · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม", note="`Running` หรือ `Started`", code=UP,
         errors=["`error during connect` = เปิด Docker Desktop ก่อน (บท 07)"], clip=False,
         flow=F([CMD, CLI, ENG], [("cmd", "cli", "สั่ง up", "", "คำสั่ง", "docker compose up -d"), ("cli", "eng", "ตรงกับ compose.yaml อยู่แล้ว", "", "ผลจริง", UP)])),
    dict(title="ดูไฟล์ state.db บน D:", sh="cmd", cwd=H, purpose="เห็นว่าทุก session ของ Hermes อยู่ในไฟล์ฐานข้อมูลไฟล์เดียวบน D: (และทำไมบน Docker Desktop ไม่มีไฟล์ -wal / -shm)",
         cmd=r"dir D:\hermes-learn\hermes-data\state.db*", plain="แสดงรายชื่อไฟล์ที่ขึ้นต้นด้วย state.db ใน hermes-data พร้อมขนาด",
         explain="`dir` = แสดงรายชื่อไฟล์ (บท 01) · `state.db*` = `*` แทนตัวอักษรอะไรก็ได้ จึงได้ทั้ง `state.db` และไฟล์ lock (ถ้ามี `state.db-wal` / `state.db-shm` ก็จะขึ้นด้วย) · `state.db` = ฐานข้อมูล SQLite (ฐานข้อมูลในไฟล์เดียว ไม่ต้องมี server) ที่ Hermes เก็บ session, ข้อความ และ token · ใน container คือ `/opt/data/state.db` (บท 13) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
         note=f"{WINR} · ขนาดและวันที่ของคุณต่าง",
         code=" Directory of D:\\hermes-learn\\hermes-data\n\n12/21/26  09:00 AM         1,486,848 state.db\n12/08/26  01:42 PM                 0 state.db.fts_rebuild.lock\n12/08/26  01:42 PM                 0 state.db.quarantine.lock\n               3 File(s)      1,486,848 bytes\n               0 Dir(s)  374,674,169,856 bytes free",
         errors=["`File Not Found` = Hermes ยังไม่เคยบูต (บท 21) หรือ path ผิด",
                 "เห็น `state.db-wal` / `state.db-shm` = ไม่ได้รันบน bind mount ของ Docker Desktop (เช่นรันบน Linux ตรง ๆ แบบ cloud) Hermes จึงเปิด WAL ได้ · ถ้าเห็นบนเครื่องคุณให้จดลงหัวข้อปัญหาและอุปสรรค",
                 "**อย่าเปิด state.db ด้วยโปรแกรมอื่นบน Windows (เช่น DB Browser) ตอน Hermes รันอยู่ และอย่า copy ไฟล์ตอน Hermes กำลังเขียน** · จะสำรองให้ใช้ `hermes backup` (บท 26)"], clip=True,
         gist="ทุก session อยู่ใน state.db ไฟล์เดียว · บน Docker Desktop ไม่มีไฟล์ -wal / -shm เพราะ Hermes รู้ว่า hermes-data เป็น bind mount ข้าม VM และเลือกโหมด journal_mode=delete แทน WAL",
         out_plain=["`state.db` = ไฟล์ฐานข้อมูลหลัก (session, ข้อความ, token)", "ไม่มี `state.db-wal` / `state.db-shm` = SQLite ทำงานโหมด delete: ระหว่างเขียนจะมีไฟล์ `state.db-journal` โผล่ชั่วครู่แล้วหายไป", "ไฟล์ `.lock` ขนาด 0 = กุญแจกันสองโปรแกรมทำงานชนกัน (วันที่เก่า เพราะสร้างครั้งแรกตอนบูต)"],
         read=[("state.db\n", "ไฟล์ฐานข้อมูลหลัก", "ขนาดของคุณขึ้นกับจำนวน session ที่สะสมมาตั้งแต่บท 23", "near"),
               ("3 File(s)", "มีแค่ state.db + lock 2 ไฟล์", "ไม่มี -wal / -shm เพราะ `sqlite_support.py:423-431` ปฏิเสธ WAL บน cross-VM bind mount", "same"),
               ("state.db.fts_rebuild.lock", "กุญแจตอนสร้างดัชนีค้นคำใหม่", "ขนาด 0 ปกติ", "same")],
         flow=F([CMD, WIN, DB], [("cmd", "win", "เรียก dir", "", "คำสั่ง", r"dir D:\hermes-learn\hermes-data\state.db*"),
                                ("win", "db", "อ่านรายชื่อไฟล์บน D:", "ไฟล์ชุดเดียวกับ <code>/opt/data/state.db*</code> ใน container · Hermes ตรวจว่า path อยู่บน virtiofs/9p (<code>path_on_cross_vm_fs()</code> <code>sqlite_support.py:292</code>) แล้วไม่ใช้ WAL (<code>sqlite_support.py:423-431</code>)", "ผล", "state.db  (+ .lock 2 ไฟล์) · ไม่มี -wal / -shm",
                                 "โหมด WAL ของ SQLite อาศัยหน่วยความจำร่วม (-shm) ที่ทำงานผิดแบบเงียบ ๆ เมื่อไฟล์อยู่บนระบบไฟล์ที่แชร์ข้าม VM (Windows ↔ WSL2) Hermes จึงเลือกโหมด delete ที่ช้ากว่าเล็กน้อยแต่ปลอดภัย",
                                 "เขียนลงสมุดเล่มหลักตรง ๆ ทีละรายการ แทนการจดกระดาษทดแยก เพราะกระดาษทดหายง่ายเวลาส่งข้ามห้อง")])),
    exec_box("นับ session ทั้งหมดด้วย hermes sessions stats", "รู้ว่าตอนนี้ state.db มีกี่ session กี่ข้อความ ก่อนเริ่มทดลอง (ไว้เทียบตอนจบ)", "sessions stats",
             "ถาม Hermes ว่าในฐานข้อมูลมีกี่ห้องสนทนา กี่ข้อความ และไฟล์ใหญ่เท่าไร",
             "`sessions stats` = นับจากตาราง `sessions` และ `messages` (`hermes_cli/sessions_cmd.py:1426`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUDX} · ตอนมี session เดียว · ของคุณมีหลายสิบ session จากบทก่อน ๆ", STATS0,
             ["`no such service: hermes` = ไม่ได้อยู่ใน hermes-docker (กล่องที่ 1)", "`is not running` = กล่องที่ 3"], "Total sessions / Total messages / Database size", "ผลจริง",
             gist="ตัวเลขนี้คือจุดเริ่ม จดไว้ใน score.md แล้วเทียบตอนจบว่าเพิ่มขึ้นเท่ากับจำนวน session ที่บทนี้สร้างไหม",
             out_plain=["`Total sessions` = จำนวนแถวในตาราง sessions (1 ห้องสนทนา = 1 แถว)", "`Total messages` = จำนวนแถวในตาราง messages (ทุกข้อความของทุกห้อง)", "`Database size` = ขนาดไฟล์ state.db"],
             read=[("Total sessions: 1", "มี session อยู่ 1 ห้อง (ใน cloud)", "ของคุณมากกว่ามาก · จดตัวเลขไว้", "diff"),
                   ("Total messages: 2", "มีข้อความ 2 แถว (user 1 + assistant 1)", "`persistence.messages.count_all()`", "diff"),
                   ("Database size: 0.4 MB", "ขนาดไฟล์หลัก", "ไม่รวม -wal", "diff")]),
    exec_box("ดูรายชื่อ session ทั้งหมด (รวม oneshot) ด้วย --all", "เห็นว่าทุกการคุยที่ผ่านมาคือ session ที่มี id และบางชนิดถูกซ่อนจากรายการปกติ", "sessions list --all",
             "แสดงรายชื่อห้องสนทนาทุกชนิด รวมงานครั้งเดียว (oneshot) ที่ปกติถูกซ่อน",
             "`sessions list` = รายชื่อ session ล่าสุด · **ไม่ใส่ `--all` จะซ่อน source แบบอัตโนมัติ** `cron`, `webhook`, `push`, `kanban`, `tool`, `oneshot` (`_AUTOMATED_SOURCES` `hermes_cli/sessions_cmd.py:338`, `:348`) · ทุกงานในบท 49-51 ที่สั่งด้วย `--query-file`/`-q` เป็น `oneshot` (`hermes_cli/gateway_chat.py:226`) ไม่ใส่ `--all` จึงขึ้น `No sessions found.` ได้ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{WINR} (ก่อนเริ่มบท มี 18 ห้องจากบทก่อน ๆ) · รูปตารางเปลี่ยนตามข้อมูล: มีห้องที่ตั้ง title ไว้ = หัว `Title / Workspace / Last Active / ID` (ไม่มี Src) · ไม่มีห้องที่มี title = หัว `Preview ... Src ... ID` (`hermes_cli/sessions_cmd.py:395-404`)",
             _t("50-list-all-before.out"),
             ["`No sessions found.` = ลืม `--all` หรือยังไม่เคยคุยเลย", "ตารางกว้างเกินจอ = ขยายหน้าต่าง CMD หรือเพิ่ม `--limit 5`"], "แถวจากตาราง sessions", "ผลจริง",
             gist="ทุกการคุยคือ 1 แถวที่มี id ขึ้นต้น local- (มาทาง gateway แบบ local) · ห้องที่ไม่มีชื่อขึ้น — · ตารางนี้ไม่บอก source ต้องดูด้วย sessions.py (กล่องที่ 10)",
             out_plain=["`Title` = ชื่อห้อง (`—` = ไม่มีชื่อ เช่นงาน `-q` / `--query-file` ของบทก่อน ๆ ที่ปกติถูกซ่อน)", "`Workspace` = โฟลเดอร์ที่ห้องนั้นผูกอยู่ (ส่วนใหญ่ `hermes` · `data` = รันตอนอยู่ใน /opt/data ยังไม่ยืนยัน) · `Last Active` = ใช้ล่าสุดเมื่อไร", "`ID` = เลขประจำ session ใช้กับ `--resume` หรือ `sessions export` (ใส่แค่ส่วนต้นได้)"],
             read=[("Title                        Workspace", "หัวตารางแบบมี title", "มีห้องที่ตั้งชื่อไว้แล้ว จึงไม่มีคอลัมน์ Src", "near"),
                   ("—                            hermes", "ห้องไม่มีชื่อ", "ส่วนใหญ่เป็นงาน oneshot ที่เห็นได้เพราะ `--all`", "diff"),
                   ("local-edba4349", "id ของ session", "ขึ้นต้น `local-` = มาทาง platform local ของ gateway · ตัวเลขของคุณต่าง", "diff")]),
    dict(title="สร้างโฟลเดอร์ผลทดลองใน hermes-data", sh="cmd", cwd=H, purpose="ที่เก็บข้อมูลตัวอย่าง prompt และ<b>ผลทดลองทั้งหมดของบท</b> (ใบบันทึก, ตาราง token, log ที่ตัดมา) ให้ทั้ง Windows และ container เห็น",
         cmd=rf"mkdir {RES}", plain="สร้างโฟลเดอร์ lab50 และโฟลเดอร์ย่อย results ในทีเดียว",
         explain="`mkdir` ของ CMD สร้างโฟลเดอร์ระหว่างทางให้เอง · ฝั่ง container คือ `/opt/data/lab50/results` · เปลี่ยนอะไร: มี 2 โฟลเดอร์ใหม่ใน hermes-data",
         note="ไม่มีข้อความถ้าสำเร็จ", code="(ไม่มีข้อความ)",
         errors=["`A subdirectory or file ... already exists.` = มีแล้ว ข้ามได้", rf"undo: `rmdir /s {D50}` (ลบทั้งโฟลเดอร์ ถามยืนยันก่อน)"], clip=False,
         flow=F([CMD, RESN], [("cmd", "resn", "สร้างโฟลเดอร์", "เขียนลง D: · container เห็นทันทีที่ <code>/opt/data/lab50/results</code>", "ผล", D50 + "\\\n  results\\ (ว่าง)")])),
    dict(title="สร้างโฟลเดอร์ lab50 สำหรับสคริปต์", sh="cmd", cwd=H, purpose="ที่เก็บ sessions.py และ tokens.py (สคริปต์อยู่บน Windows ส่งเข้า container ทาง stdin)",
         cmd="mkdir lab50", plain="สร้างโฟลเดอร์ lab50 ใน hermes-docker", explain="คนละโฟลเดอร์กับกล่องก่อน (อันนี้อยู่ใน `hermes-docker`) · เปลี่ยนอะไร: มีโฟลเดอร์ `hermes-docker\\lab50`",
         note="ไม่มีข้อความถ้าสำเร็จ", code="(ไม่มีข้อความ)", errors=["`already exists` = มีแล้ว ข้ามได้", "undo: `rmdir /s lab50`"], clip=False,
         flow=F([CMD, FS], [("cmd", "fs", "สร้างโฟลเดอร์", "", "ผล", r"D:\hermes-learn\hermes-docker\lab50\ (ว่าง)")])),
    code_box("เขียน sessions.py (ส่องตาราง sessions และ messages)", H + r"\lab50\sessions.py", SESS_PY, "มีเครื่องมือของตัวเองไว้ดูข้างใน state.db แบบอ่านอย่างเดียว ก่อน/หลังทุก turn",
             "เปิดไฟล์ใหม่ sessions.py ใน VS Code เพื่อวางสคริปต์ส่องฐานข้อมูล",
             ["เปิด state.db แบบ `mode=ro` (อ่านอย่างเดียว) จึงไม่มีทางแก้ข้อมูลของ Hermes",
              "นับแถวในตาราง `sessions` กับ `messages` แล้วพิมพ์ 5 session ล่าสุด: source, title, จำนวนข้อความ, tool, รอบที่เรียก Claude และ token 4 ชนิด",
              "ถ้าส่งชื่อ session มาด้วย (`sys.argv[1]`) จะพิมพ์ทุกแถวใน `messages` ของห้องนั้นทีละแถว: role, tool_name และเนื้อความ 70 ตัวอักษรแรก"],
             lines=[("5", 'DB = "file:/opt/data/state.db?mode=ro"', "URI ของ SQLite แบบอ่านอย่างเดียว", "ไฟล์เดียวกับ <code>hermes-data\\state.db</code>"),
                    ("12-13", "SELECT COUNT(*) FROM sessions / messages", "นับแถว 2 ตารางหลัก", "ตาราง <code>sessions</code> <code>_schema_ddl.py:139</code>, <code>messages</code> <code>:210</code>"),
                    ("17", "SELECT * FROM sessions ORDER BY started_at DESC LIMIT 5", "5 ห้องล่าสุด", "คอลัมน์ token <code>input_tokens</code> ... <code>cache_write_tokens</code> (<code>:163</code>)"),
                    ("23-26", "SELECT id FROM sessions WHERE title = ?", "หาห้องจากชื่อ", "title ถูกตั้งโดย <code>-c ชื่อ --create-if-missing</code>"),
                    ("28", "SELECT id, role, tool_name, content, tool_calls FROM messages", "ทุกข้อความของห้อง", "role = user / assistant / tool (บท 32)")], lang="python"),
    dict(title="รัน sessions.py ก่อนเริ่มคุย", sh="cmd", cwd=H, purpose="ถ่ายภาพ state.db ก่อนทดลอง ไว้เทียบว่าการคุย 1 turn เพิ่มอะไรบ้าง",
         cmd=RUN_S, plain="ส่งสคริปต์ sessions.py เข้าไปรันใน container แล้วพิมพ์สรุปตาราง sessions",
         explain="`docker compose exec -T -u hermes hermes` = รันใน container เป็น user hermes ไม่ขอ TTY (บท 30) · `python3 -` = อ่านโปรแกรมจาก stdin · `< lab50\\sessions.py` = CMD ป้อนไฟล์บน Windows เป็น stdin · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน (อ่านอย่างเดียว)",
         note=f"{CLOUDX} · ของคุณมี 5 แถวจากบทก่อน ๆ (หน้าตาแบบกล่องที่ 16)", code=S0,
         errors=["`unable to open database file` = path ผิด หรือ state.db ยังไม่มี (บท 21)", "`SyntaxError` = วางโค้ดไม่ครบ เปิดไฟล์แล้ววางทับทั้งไฟล์ใหม่", "`database is locked` = ไม่ควรเกิดกับ mode=ro ถ้าเจอให้รอแล้วรันใหม่"], clip=True,
         gist="แต่ละแถวคือ 1 session: นับข้อความ tool รอบที่เรียก Claude และ token ไว้ให้แล้วในแถวเดียว ไม่ต้องไล่บวกเอง",
         out_plain=["บรรทัดแรก = จำนวนแถวของ 2 ตาราง (ต้องตรงกับ `sessions stats` กล่องที่ 5)", "หัวตาราง: `msg` ข้อความ · `tool` จำนวนครั้งที่เรียก tool · `api` รอบที่ส่งไปหา Claude", "`input` = token ที่ไม่ได้มาจาก cache · `c_read` = อ่านจาก cache · `c_write` = เขียนลง cache · `end_reason` = ห้องปิดเพราะอะไร (`cli_close` = CLI ปิดเอง, `-` = ยังเปิดอยู่)"],
         read=[("1 sessions, 2 messages", "ตรงกับ sessions stats", "นับจากตารางเดียวกัน", "diff"),
               ("oneshot", "source", "งานครั้งเดียว", "same"),
               ("10240", "c_write: เขียน system prompt + schema ของ tool ลง cache ครั้งแรก", "ตัวเลข mock · ของจริงขึ้นกับขนาด prompt", "diff"),
               ("cli_close", "end_reason: CLI ปิดห้องเมื่อจบงาน -q", "ห้องที่ตั้งชื่อด้วย -c จะยังเป็น `-` เพราะตั้งใจกลับมาคุยต่อ", "near")],
         flow=py_flow(r"lab50\sessions.py", F_S, "", "SELECT จาก sessions / messages", "เปิดแบบ <code>mode=ro</code> ผ่าน sqlite3 ของ Python ใน image", S0)),
    code_box("วางข้อมูลตัวอย่าง notes.md", D50 + r"\notes.md", NOTES, "ไฟล์ที่ turn 2 จะให้ Hermes อ่าน (ทำให้ turn นั้นมี tool call และเห็นว่า tool เพิ่ม token)",
             "เปิดไฟล์ใหม่ notes.md ใน VS Code เพื่อวางบันทึกโปรเจกต์ตัวอย่าง",
             ["บันทึกโปรเจกต์สมมติ 4 บรรทัด", "กับดัก: บรรทัดสุดท้ายบอกว่าชื่อรหัสไม่อยู่ในไฟล์ ถ้า turn 3 ตอบชื่อรหัสได้ แปลว่าจำจากประวัติแชต ไม่ใช่จากไฟล์"], lang="markdown"),
    code_box("วาง prompt turn 1 p1-codename.txt", D50 + r"\p1-codename.txt", P1, "turn 1: บอกข้อมูลที่ไม่มีในไฟล์ใด (ชื่อรหัส ส้มตำ-42) ให้อยู่ในประวัติแชตเท่านั้น",
             "เปิดไฟล์ใหม่ p1-codename.txt เพื่อวางคำสั่ง turn 1", ["บอกชื่อรหัสที่ไม่มีที่อื่น", "สั่งตอบสั้น ให้ output token น้อย ดูต้นทุนพื้นฐานของ 1 turn"]),
    code_box("วาง prompt turn 2 p2-notes.txt", D50 + r"\p2-notes.txt", P2, "turn 2: งานที่ต้องใช้ tool read_file 1 ครั้ง",
             "เปิดไฟล์ใหม่ p2-notes.txt เพื่อวางคำสั่ง turn 2", ["ให้อ่านไฟล์แล้วสรุป 3 ข้อ", "กับดัก: ห้ามเขียนไฟล์ ถ้าใบบันทึกมี write_file = ทำเกินคำสั่ง"]),
    code_box("วาง prompt turn 3 p3-ask.txt", D50 + r"\p3-ask.txt", P3, "turn 3: ถามชื่อรหัส คำตอบมาได้ทางเดียวคือประวัติของ session เดิม",
             "เปิดไฟล์ใหม่ p3-ask.txt เพื่อวางคำถาม turn 3", ["ถามสิ่งที่บอกไว้ใน turn 1", "กันการเดา: ถ้าไม่รู้ต้องตอบว่าไม่ทราบ (ใช้วัดใน 🔀 กล่องที่ 23)"]),
    dict(title="turn 1: เปิด session ชื่อ lab50-demo", sh="cmd", cwd=H, purpose="สร้าง session ใหม่ที่มีชื่อ เพื่อให้ turn ถัดไปกลับมาคุยห้องเดิมได้ และเก็บใบบันทึกของ turn นี้เป็นผลทดลอง",
         cmd=chat("p1-codename.txt", "turn1.jsonl", create=True), plain="สั่ง Hermes อ่านคำสั่งจาก p1-codename.txt ในห้องชื่อ lab50-demo (ไม่มีก็สร้างใหม่) แล้วเก็บบันทึกการทำงานลง results\\turn1.jsonl",
         explain="`hermes chat` = คุยกับ Hermes (บท 23) · `-c lab50-demo` = กลับไปคุยใน session ที่ title ชื่อนี้ (`--continue` `hermes_cli/_parser.py:288`) · `--create-if-missing` = ถ้ายังไม่มีห้องชื่อนี้ให้สร้างใหม่และตั้ง title ให้ (`:290`) · `--query-file` = อ่าน prompt จากไฟล์ (บท 49) · `--format stream-json` = ใบบันทึก JSON บรรทัดละเหตุการณ์ (บท 49) · `> ...\\turn1.jsonl` = **CMD** เก็บ stdout ลงไฟล์บน D: · **เรียก Claude จริง** · เปลี่ยนอะไร: state.db +1 แถวใน sessions +2 แถวใน messages (+2 ถ้า Claude เรียก tool เช่น `memory` ซึ่งเขียน `hermes-data\\memories\\MEMORY.md` ด้วย) · มีไฟล์ `results\\turn1.jsonl`",
         note=f"บนจอเห็นแค่ stderr ({CLOUDX}) · เลข session ของคุณต่าง **จด 14 ตัวแรก (`local-` + 8 ตัว) ไว้ใช้กล่องที่ 30-35 ห้ามใช้เลขในตัวอย่าง** · บน Windows Claude จริงเรียก tool `memory` ใน turn นี้ (ดูหัวข้อปัญหาและอุปสรรค)", code=T1ERR,
         errors=["`No session found matching 'lab50-demo'` = ลืม `--create-if-missing`", "`Error: cannot read --query-file` = ชื่อไฟล์ผิด (ดู `dir " + D50 + "`)", "`the input device is not a TTY` = ลืม `-T`",
                 "ไฟล์ .jsonl มี `result` ที่มี `error` = เรียก Claude ไม่ได้ (key/เครดิต บท 33)", "undo: `del " + RES + "\\turn1.jsonl` (แถวใน state.db ลบด้วย `hermes sessions delete <id>` ไม่จำเป็นต้องลบ)"], clip=True,
         gist="ได้ session ใหม่ 1 ห้อง (เลข local-…) ที่มีชื่อ lab50-demo · คำตอบและ token อยู่ในไฟล์ turn1.jsonl ไม่อยู่บนจอ",
         out_plain=["บรรทัด `⚠ install out of sync` = คำเตือนของ image ข้ามได้ (บท 18)", "`Session: local-...` = เลข session ที่เพิ่งสร้าง · จดไว้", "`session_id: ...` = บรรทัดปิดท้ายของ stream-json แปลว่างานจบ"],
         read=[("⚠ install out of sync", "คำเตือนของ image", "ข้ามได้", "same"),
               ("Session: local-daa08f18…", "เลข session ของห้อง lab50-demo", "ของคุณต่าง · ใช้ 14 ตัวแรกในกล่องที่ 30-35", "diff"),
               ("session_id: local-daa08f18…", "บรรทัดปิดท้ายจาก `emit_result()`", "`hermes_cli/stream_json.py:87`", "diff")],
         flow=chat_flow("p1-codename.txt", "turn1.jsonl", [("memory", '{"target": "memory", "operations": [{"action": "add", "content": "Project codename: ส้มตำ-42"}]}', "Claude ตัดสินใจบันทึกลงความจำถาวรเอง (ผลจริงบน Windows)")], create=True)),
    dict(title="รัน sessions.py หลัง turn 1", sh="cmd", cwd=H, purpose="เห็นกับตาว่า 1 turn เพิ่มอะไรใน state.db: แถวใหม่ใน sessions และ token ของห้องนั้น",
         cmd=RUN_S, plain="รันสคริปต์ sessions.py ซ้ำ เพื่อเทียบกับกล่องที่ 10",
         explain="คำสั่งเดียวกับกล่องที่ 10 · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
         note=f"{WINR} · 4 แถวบนเป็นห้องของบทก่อน ๆ ของคุณ", code=S1,
         errors=["ไม่เห็นแถว lab50-demo = กล่องที่ 15 ยังไม่จบหรือ error ดูไฟล์ turn1.jsonl"], clip=True,
         gist="turn 1 เพิ่ม 1 แถวใน sessions (title lab50-demo) · บน Windows ได้ msg 4, tool 1, api 2 เพราะ Claude เรียก memory 1 ครั้ง (ถ้าไม่เรียก tool จะเป็น msg 2, tool 0, api 1) · token ของ turn นี้ถูกบวกเข้าแถวของห้องทันที",
         out_plain=["บรรทัดแรก: sessions +1 และ messages เพิ่มเท่ากับ msg ของห้องใหม่ เมื่อเทียบกับกล่องที่ 10", "แถวใหม่ `lab50-demo`: msg=4 (user → assistant ขอ tool → tool → assistant), tool=1, api=2 · `input 6` = token ใหม่จริง ๆ มีนิดเดียว ที่เหลือมาจาก cache", "`end_reason` = `-` เพราะห้องนี้ยังไม่ปิด (ตั้งใจคุยต่อ) · ห้องเก่าที่เป็น `ws_orphan_reap` = gateway ปิดให้เองเมื่อหน้าต่างหายไป (`gateway/session_viewer_close.py:48`)"],
         read=[("19 sessions, 76 messages", "จำนวนรวมหลัง turn 1", "เทียบกับกล่องที่ 10 (+1 session)", "diff"),
               ("lab50-demo     4    1   2", "msg=4 tool=1 api=2", "turn ที่มี tool 1 ครั้ง = เรียก Claude 2 รอบ · ไม่มี tool จะเป็น 2 0 1", "near"),
               ("245  15248   15542", "output 245 · c_read 15,248 · c_write 15,542", "ห้องใหม่ต้องเขียน system prompt + schema ลง cache (c_write) ส่วนที่อ่านได้มาจากห้องก่อนหน้า", "diff"),
               ("ws_orphan_reap", "end_reason ของห้องเก่า", "viewer หายไปโดยไม่ปิดห้อง gateway จึงปิดให้ (ยัง resume ได้)", "diff")],
         flow=py_flow(r"lab50\sessions.py", F_S, "", "SELECT จาก sessions / messages", "แถวใหม่ที่ <code>update_token_counts()</code> บวกให้", S1)),
    dict(title="turn 2: ให้อ่านไฟล์ (มี tool call)", sh="cmd", cwd=H, purpose="turn ที่มี tool 1 ครั้ง: ดูว่าแต่ละ tool call ทำให้เรียก Claude เพิ่มอีกรอบและ prompt ใหญ่ขึ้น",
         cmd=chat("p2-notes.txt", "turn2.jsonl"), plain="คุยต่อในห้อง lab50-demo ด้วยคำสั่งใน p2-notes.txt แล้วเก็บบันทึกลง results\\turn2.jsonl",
         explain="`-c lab50-demo` ไม่มี `--create-if-missing` แล้ว เพราะห้องมีอยู่แล้ว · Hermes โหลดประวัติ 2 แถวของ turn 1 ส่งไปพร้อมข้อความใหม่ · **เรียก Claude จริง (2 รอบ: ขอ tool แล้วตอบ)** · เปลี่ยนอะไร: messages +4 แถว (user, assistant ขอ tool, tool, assistant) · มีไฟล์ `turn2.jsonl`",
         note=f"บนจอเห็นแค่ stderr แบบกล่องที่ 15 (เลข session เดิม) · {CLOUDX}", code=short(_r("50-turn2.err").strip()),
         errors=["เลข session เปลี่ยน = พิมพ์ชื่อหลัง `-c` ผิด Hermes ไปหาห้องอื่น", "undo: `del " + RES + "\\turn2.jsonl`"], clip=False,
         flow=chat_flow("p2-notes.txt", "turn2.jsonl", [("read_file", '{"path": "/opt/data/lab50/notes.md"}', "Claude ขออ่านไฟล์")])),
    dict(title="turn 3: ถามชื่อรหัส (ห้องเดิม)", sh="cmd", cwd=H, purpose="พิสูจน์ว่า Hermes \"จำ\" ได้ภายใน session เพราะส่งประวัติทั้งห้องไปทุก turn",
         cmd=chat("p3-ask.txt", "turn3.jsonl"), plain="คุยต่อในห้อง lab50-demo ด้วยคำถามใน p3-ask.txt แล้วเก็บบันทึกลง results\\turn3.jsonl",
         explain="คำตอบที่ถูกคือ ส้มตำ-42 ซึ่งมีแค่ในประวัติ turn 1 (ไม่อยู่ใน notes.md) · **เรียก Claude จริง 1 ครั้ง** · เปลี่ยนอะไร: messages +2 แถว · มีไฟล์ `turn3.jsonl`",
         note=f"บนจอเห็นแค่ stderr (เลข session เดิม) · {CLOUDX}", code=short(_r("50-turn3.err").strip()),
         errors=["undo: `del " + RES + "\\turn3.jsonl`"], clip=False,
         flow=chat_flow("p3-ask.txt", "turn3.jsonl", [])),
    dict(title="ดูทุกข้อความของห้อง lab50-demo ใน state.db", sh="cmd", cwd=H, purpose="เห็นรูปแบบข้อมูลจริงของ 1 session: ทุก turn เป็นแถวใน messages เรียงตาม id",
         cmd=RUN_SD, plain="รัน sessions.py โดยส่งชื่อห้อง lab50-demo ไปด้วย เพื่อพิมพ์ข้อความทีละแถว",
         explain="`python3 - lab50-demo` = คำแรกหลัง `-` กลายเป็น `sys.argv[1]` ของสคริปต์ · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
         note=f"{WINR} · เลข `#` นับต่อจากทุกห้องใน state.db", code=SDEMO,
         errors=["`ไม่พบ session ชื่อ lab50-demo` = กล่องที่ 15 ไม่สำเร็จ หรือพิมพ์ชื่อผิด"], clip=True,
         gist="3 turn = 10 แถว: turn 1 (memory) และ turn 2 (read_file) ได้ turn ละ 4 แถว (user → assistant ขอ tool → tool → assistant) ส่วน turn 3 ได้ 2 แถว · คำตอบ turn 3 มาจากแถว #73 ที่ถูกส่งไปเป็นประวัติ",
         out_plain=["แถวบนสุด = ตาราง 5 session เหมือนกล่องที่ 16 (ห้อง lab50-demo ตอนนี้ msg=10, tool=2, api=5)", "`user` = ข้อความของคุณ · `assistant` = คำตอบ (หรือ `ขอ tool:` ถ้าเป็นการขอเรียก tool) · `tool memory` / `tool read_file` = ผลของ tool ที่ส่งกลับไปให้ Claude", "แถว #81-#82 คือ turn 3: คำตอบ ส้มตำ-42 มาจากแถว #73 ของ turn 1 (และ #76) ที่ถูกส่งไปเป็นประวัติ · `\\r\\n` ในแถว #79 = notes.md บันทึกแบบ CRLF ของ Windows"],
         read=[("lab50-demo    10    2   5", "10 ข้อความ, 2 tool, เรียก Claude 5 รอบ", "turn 1: 2 รอบ (memory) · turn 2: 2 รอบ (read_file) · turn 3: 1 รอบ", "near"),
               ("tool      memory", "role=tool ของ turn 1", "Claude บันทึกลง MEMORY.md (บท 51)", "near"),
               ("ขอ tool:", "assistant ที่มี tool_calls (ยังไม่ใช่คำตอบ)", "คอลัมน์ `tool_calls` ใน messages (บท 32)", "same"),
               ("tool      read_file", "role=tool + tool_name", "ผลของ read_file เก็บเป็นแถวของมันเอง", "same"),
               ("ชื่อรหัสของโปรเจกต์คือ ส้มตำ-42 ครับ", "คำตอบ turn 3", "ถ้อยคำของคุณต่างได้ แต่ต้องมี ส้มตำ-42", "near")],
         flow=py_flow(r"lab50\sessions.py", F_S, "lab50-demo", "SELECT messages ของห้อง lab50-demo", "เรียงตาม id = ลำดับเวลา", SDEMO)),
    code_box("เขียน tokens.py (ตาราง token ต่อ turn)", H + r"\lab50\tokens.py", TOK_PY, "ทำตารางว่า turn ไหนกิน token เท่าไร จากใบบันทึก แล้วตรวจกับยอดใน state.db และบันทึกเป็นไฟล์ผลทดลอง",
             "เปิดไฟล์ใหม่ tokens.py ใน VS Code เพื่อวางสคริปต์ทำตาราง token",
             ["อ่านทุกไฟล์ `results\\*.jsonl` เรียงตามเวลาที่เขียน (1 ไฟล์ = 1 turn) หาบรรทัด `tool_use` และ `result`",
              "**กับดักที่เจอตอนทดลอง:** tokens ในบรรทัด `result` เป็นยอดสะสมของทั้ง session จึงต้องลบด้วยยอดของ turn ก่อนในห้องเดียวกัน",
              "`input` ใน stream-json รวม cache_read และ cache_write ไว้แล้ว สคริปต์แยก \"ใหม่\" = input − cache_read − cache_write",
              "ท้ายตาราง: ยอดใน state.db ของทุกห้องที่เกี่ยวข้อง ต้องตรงกับผลรวมของห้องนั้น · เขียนตารางลง `results\\tokens.md`",
              "คอลัมน์ tool รวมชื่อซ้ำเป็น `ชื่อ×จำนวน` และกว้างตามชื่อที่ยาวที่สุด (บรรทัด 31, 34: แก้หลังผล Windows ที่ชื่อ tool ถูกตัดเป็น `tool_describe,tool_s`)"],
             lines=[("7", "LAB = sys.argv[1] ...", "ชื่อโฟลเดอร์ lab (บท 51 ใช้ไฟล์นี้ซ้ำกับ lab51)", "-"),
                    ("11", "sorted(glob.glob(...), key=os.path.getmtime)", "เรียง turn ตามเวลาที่ CMD เขียนไฟล์", "ไฟล์ที่เขียนด้วย <code>&gt;</code> ในกล่อง 15, 17, 18"),
                    ("27", "d = {k: now[k] - before[k] ...}", "แปลงยอดสะสมเป็นยอดของ turn", "<code>emit_result()</code> <code>hermes_cli/stream_json.py:87</code> ส่ง <code>input_tokens</code> ที่ gateway เก็บแบบสะสม (<code>gateway/run_turn_runner.py:1525</code>)"),
                    ("30", 'fresh = d["input"] - d["cache_read"] - d["cache_write"]', "ส่วนที่คิดราคาเต็ม", "<code>prompt_tokens</code> รวม cache (<code>agent/turn_usage.py:29</code>)"),
                    ("49", "SELECT ... FROM sessions WHERE id = ?", "ยอดสะสมของห้องใน state.db", "<code>input_tokens</code> ในตารางนี้ = ส่วนที่ไม่ได้มาจาก cache")], lang="python"),
    dict(title="รัน tokens.py หลัง 3 turn", sh="cmd", cwd=H, purpose="ได้ตาราง token ต่อ turn ของห้อง lab50-demo และบันทึกเป็นไฟล์ results\\tokens.md",
         cmd=RUN_T, plain="ส่ง tokens.py เข้าไปรันใน container โดยบอกว่าใช้โฟลเดอร์ lab50",
         explain="`python3 - lab50` = ส่ง `lab50` เป็น `sys.argv[1]` · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใหม่ `results\\tokens.md` (เขียนทับทุกครั้งที่รัน)",
         note=f"{WINR} · คอลัมน์ tool แสดงตามสคริปต์ฉบับแก้แล้ว", code=TOK1,
         errors=["ตารางว่าง = ยังไม่มีไฟล์ .jsonl ใน results หรือไฟล์ไม่มีบรรทัด result (งานล้ม)", "ยอดรวมไม่ตรงกับ state.db = มีไฟล์ .jsonl ของห้องอื่นปนอยู่ หรือรัน turn ซ้ำโดยเขียนทับไฟล์เดิม (ดูหัวข้อปัญหาและอุปสรรค)"], clip=True,
         gist="turn 1 และ 2 (มี tool) กิน prompt ราว 2 เท่าของ turn 3 (ไม่มี tool) เพราะ 1 tool call = ส่ง prompt ทั้งก้อนไปหา Claude อีกรอบ · ยอดรวมทุก turn ตรงกับยอดในแถว sessions ของ state.db ทุกช่อง",
         out_plain=["1 แถว = 1 turn: `prompt รวม` = token ขาเข้าทั้งหมดของ turn นั้น (รวมส่วนที่มาจาก cache)", "`ใหม่` = ส่วนที่ไม่ได้ใช้ cache คิดราคาเต็ม · `cache_read` = ส่วนที่อ่านจาก cache ถูกกว่ามาก · `output` = token ที่ Claude เขียนตอบ", "แถว `รวมทุก turn` ต้องเท่ากับบรรทัด state.db ด้านล่าง (ใหม่ = input, cache_read, cache_write, output) ถ้าตรง = วิธีวัดถูก"],
         read=[("turn2.jsonl            | d024a0ac | read_file", "turn ที่มี tool", "prompt รวม ≈ 2 เท่าของ turn 3 (เรียก Claude 2 รอบ)", "near"),
               ("31220", "cache_read ของ turn 2", "prefix เดิม (system + tools + ประวัติ) อ่านจาก cache ทั้ง 2 รอบ (98%)", "diff"),
               ("รวมทุก turn", "ผลรวม 3 turn", "เทียบกับบรรทัด state.db", "same"),
               ("api_calls=5 input=16 output=446", "ยอดสะสมในแถว sessions", "ตรงกับผลรวม: ใหม่ 16, cache_read 62,497, cache_write 16,192, output 446 (`update_token_counts()`)", "diff")],
         flow=py_flow(r"lab50\tokens.py", F_T, "lab50", "อ่าน results\\*.jsonl + SELECT sessions", "ลบยอดสะสมทีละ turn แล้วเทียบกับแถวของห้อง", TOK1)),
    dict(title="ลบชื่อรหัสออกจาก MEMORY.md ก่อนลองห้องใหม่", sh="cmd", cwd=H, purpose="ให้กับดักของกล่องที่ 23 วัดได้จริง: ถ้า turn 1 เผลอบันทึก ส้มตำ-42 ลงความจำถาวร ห้องใหม่จะรู้จาก memory ไม่ใช่จากประวัติแชต",
         cmd=r"code D:\hermes-learn\hermes-data\memories\MEMORY.md", plain="เปิดไฟล์ความจำถาวรของ Hermes ใน VS Code แล้วลบเฉพาะบรรทัดชื่อรหัส ส้มตำ-42",
         explain="`code` = เปิดไฟล์ใน VS Code (บท 03) · `memories\\MEMORY.md` = ความจำถาวรของ agent ที่ tool `memory` เขียน (`get_memory_dir()` `tools/memory_tool.py:38`) ใน container คือ `/opt/data/memories/MEMORY.md` · แต่ละรายการคั่นด้วยบรรทัด `§` (`ENTRY_DELIMITER` `tools/memory_tool_store.py:26`) · **ลบเฉพาะบรรทัด `Project codename: ส้มตำ-42`** (และบรรทัด `§` ที่ติดกับมันถ้ามี) แล้วกด Ctrl+S · ถ้าไม่มีบรรทัดนี้ = turn 1 ไม่ได้เรียก memory ปิดไฟล์ได้เลย · ไม่เรียก Claude · เปลี่ยนอะไร: MEMORY.md บน D: (container เห็นทันที ห้องใหม่จะไม่เห็นรายการนี้ใน system prompt)",
         note=f"{WINR}: turn 1 เรียก `memory` จึงมีบรรทัดนี้ (ถ้า MEMORY.md มีรายการเดียว ไฟล์จะเหลือว่าง ไม่เป็นไร) · บท 51 จะเรียน memory เต็ม ๆ", code="Project codename: ส้มตำ-42",
         errors=["VS Code บอกว่าไม่มีไฟล์ = ยังไม่เคยมีรายการ memory เลย (ดี ข้ามได้)", "`'code' is not recognized` = ยังไม่ได้ลง VS Code หรือยังไม่เปิด CMD ใหม่ (บท 03) · เปิดไฟล์จาก File Explorer แทนก็ได้",
                 "เผลอลบรายการอื่น = กด Ctrl+Z ใน VS Code ก่อนปิด · undo ทั้งหมด: พิมพ์ `Project codename: ส้มตำ-42` กลับแล้วบันทึก"], clip=False,
         flow=F([CMD, n("vsc", "VS Code", "host"), MEMN], [("cmd", "vsc", "เรียก code", "", "คำสั่ง", r"code D:\hermes-learn\hermes-data\memories\MEMORY.md"),
                                                       ("vsc", "mem", "แก้ไฟล์บน D: แล้วบันทึก", "ไฟล์เดียวกับ <code>/opt/data/memories/MEMORY.md</code> ใน container", "ก่อน → หลัง", "Project codename: ส้มตำ-42\n→ (ว่าง)",
                                                        "ประวัติแชตผูกกับห้องเดียว แต่ memory ถูกใส่ใน system prompt ของทุกห้องใหม่ ถ้าไม่ลบ การทดลองห้องใหม่จะวัดความจำของ memory แทน",
                                                        "ลบโน้ตที่แปะไว้หน้าร้าน ก่อนทดสอบว่าโต๊ะใหม่รู้เรื่องโต๊ะเก่าไหม")])),
    dict(title="ถามชื่อรหัสใน session ใหม่ (ไม่มี -c)", sh="cmd", cwd=H, purpose="พิสูจน์ว่าความจำของ session ไม่ข้ามห้อง: ห้องใหม่ไม่มีประวัติ จึงต้องตอบว่าไม่ทราบ",
         cmd=chat("p3-ask.txt", "turn3-new.jsonl", name=None), plain="ถามคำถามเดียวกับ turn 3 แต่ไม่ใส่ -c จึงเป็นห้องใหม่ แล้วเก็บบันทึกลง turn3-new.jsonl",
         explain="ไม่มี `-c` = Hermes สร้าง session ใหม่ทุกครั้ง (title ว่าง) · **เรียก Claude จริง** · เปลี่ยนอะไร: state.db +1 session · มีไฟล์ `turn3-new.jsonl`",
         note=f"{WINR} (ตัดบรรทัดยาว) · Claude เรียก `search_files` ค้น /opt/hermes ก่อนตอบว่าไม่ทราบ ของคุณอาจไม่เรียกก็ได้", code=TURN3N,
         errors=["Claude ตอบ ส้มตำ-42 = ยังมีบรรทัดนี้ใน MEMORY.md (กล่องที่ 22) หรือ Claude ใช้ session_search เอง ให้จดไว้ในหัวข้อปัญหาและอุปสรรค", "Claude เดาชื่ออื่น = ไม่ทำตามกฎห้ามเดา ให้หักคะแนน S4"], clip=True,
         gist="ห้องใหม่ไม่รู้ชื่อรหัส (ไม่มีประวัติของ lab50-demo) · บน Windows Claude ลองค้นไฟล์ก่อนตอบ จึงเรียก 2 รอบ และ prompt (32,428) ใหญ่กว่า turn 3 ของห้องเดิม (16,196) ถ้าไม่เรียก tool จะเล็กกว่า",
         out_plain=["`system` / `init` = เริ่มงาน", "`tool_use search_files` → `tool_result` = Claude ค้นคำว่า codename ในโค้ดของ Hermes เอง (เจอแต่ไฟล์ที่ไม่เกี่ยว)", "`text` = คำตอบ: ต้องบอกว่าไม่ทราบ · `result` = session ใหม่ (เลขไม่เหมือน lab50-demo) และ tokens ของห้องนี้ (ห้องใหม่ ยอดสะสม = ยอดของ turn นี้)"],
         read=[('"name": "search_files"', "Claude ค้นไฟล์ก่อนตอบ", "ไม่ผิดกติกา (ไม่ได้เดา) แต่เพิ่ม 1 รอบ", "diff"),
               ("ไม่ทราบ", "คำตอบที่ถูก", "ห้องใหม่ไม่มีประวัติของ lab50-demo", "near"),
               ("local-114679b7…", "session ใหม่", "เลขต่างจาก lab50-demo", "diff"),
               ('"input": 32428', "prompt ของ turn นี้", "2 รอบ เพราะ search_files · ไม่มี tool จะราว 16,000", "diff")],
         variant=dict(of="turn 3: ถามชื่อรหัส (ห้องเดิม)", ask="ถามคำถามเดียวกัน แต่ไม่ใส่ <code>-c lab50-demo</code> Hermes จะตอบ ส้มตำ-42 ได้ไหม และ prompt จะใหญ่หรือเล็กกว่า turn 3",
                      vs=[("คำตอบ", "ส้มตำ-42 (เห็นในประวัติ)", "ไม่ทราบ"), ("ประวัติที่ส่งไป", "8 แถวของ turn 1-2", "0 แถว"), ("tool", "ไม่มี (1 รอบ)", "search_files (2 รอบ)"), ("prompt รวม (Windows)", "16,196", "32,428"), ("session", "lab50-demo (เดิม)", "ห้องใหม่ไม่มีชื่อ")],
                      take="ความจำ \"ระยะสั้น\" ของ Hermes = ประวัติของ session เดียว ถ้าเปลี่ยนห้อง ความจำหาย · ห้องใหม่ไม่ได้ถูกกว่าเสมอ: Claude จริงที่ไม่รู้คำตอบอาจเรียก tool ไปค้นเอง ซึ่งแพงกว่าการมีประวัติ · ห้องยิ่งยาว ทุก turn ยิ่งแพงขึ้น (จนกว่าจะบีบอัด บท 36)"),
         flow=chat_flow("p3-ask.txt", "turn3-new.jsonl", [], name=None)),
    code_box("วาง prompt p4-search.txt", D50 + r"\p4-search.txt", P4, "คำสั่งให้ค้นบทสนทนาเก่าด้วยตัวเอง (ใช้ tool session_search ที่ซ่อนอยู่หลัง Tool Search)",
             "เปิดไฟล์ใหม่ p4-search.txt เพื่อวางคำสั่งค้น session เก่า", ["บอกชัดว่าให้ค้นจาก session ก่อน ๆ", "ให้บอกด้วยว่าเจอใน session ไหน จะได้ตรวจกับ state.db ได้"]),
    dict(title="ให้ Hermes ค้นชื่อรหัสจาก session เก่า", sh="cmd", cwd=H, purpose="เห็นอีกทางที่ห้องใหม่รู้เรื่องในห้องเก่าได้: tool session_search ค้นดัชนีคำ (FTS5) ใน state.db",
         cmd=chat("p4-search.txt", "turn4-search.jsonl", name=None), plain="เปิดห้องใหม่แล้วสั่งให้ค้นบทสนทนาเก่า เก็บบันทึกลง turn4-search.jsonl",
         explain="`session_search` อยู่ในกลุ่ม tool ที่ถูกซ่อนหลัง Tool Search (บท 41) Claude จึงต้องหา (`tool_search` / `tool_describe`) ก่อน · ใบบันทึกแสดงชื่อจริง `session_search` · **เรียก Claude จริง (หลายรอบ)** · เปลี่ยนอะไร: state.db +1 session · มีไฟล์ `turn4-search.jsonl`",
         note=f"{WINR} (ตัดบรรทัดยาว) · ลำดับ tool ของคุณอาจต่าง (Claude เดาชื่อ tool ก่อนได้)", code=TURN4,
         errors=["Claude ตอบว่าค้นไม่ได้ / ไม่มี tool = ดูว่าไม่ได้ปิด toolset `session_search` ไว้ (`hermes tools list`)", "ค้นไม่เจอ = ประโยคใน turn 1 ไม่มีคำว่า ส้มตำ หรือลบห้อง lab50-demo ไปแล้ว"], clip=True,
         gist="ห้องใหม่ก็หาชื่อรหัสเจอได้ ถ้า Claude ใช้ session_search ค้น FTS5 ใน state.db และผลบอก title lab50-demo กับ snippet ที่มี ส้มตำ-42 · แต่แลกกับ prompt ที่ใหญ่ที่สุดในบท (85,083 token, 5 รอบ) · คำตอบยังบอกด้วยว่าเจอห้องของกล่องที่ 23",
         out_plain=["`tool_describe chat_history_lookup` = Claude เดาชื่อ tool ที่ไม่มีจริง · `tool_search` → `tool_describe session_search` = หา tool ที่ซ่อนอยู่จนเจอ (บท 41)", "`tool_use session_search` 2 บรรทัดติดกัน = Claude เรียก 2 ครั้งพร้อมกัน (parallel tool call) ด้วยคำค้นต่างกัน → `tool_result` มี `title: lab50-demo` และ snippet", "`result` = คำตอบ + เลข session ที่เจอ + tokens: เรียก Claude 5 รอบ prompt จึงใหญ่สุด"],
         read=[('"name": "tool_describe"', "ขั้นถามรายละเอียด tool", "บท 41 · รอบแรกเดาชื่อผิด", "near"),
               ('"name": "tool_search"', "ขั้นค้นหา tool ที่ซ่อนอยู่", "บท 41", "near"),
               ('"name": "session_search"', "tool ค้น session เก่า", "`tools/session_search_tool.py:980`", "same"),
               ("lab50-demo", "ห้องที่เจอ", "ตรงกับ title ในกล่องที่ 19", "same"),
               ('"input": 85083', "prompt รวมของ turn นี้", "5 รอบ · cache_read 76,878", "diff")],
         variant=dict(of="ถามชื่อรหัสใน session ใหม่ (ไม่มี -c)", ask="ยังเป็นห้องใหม่เหมือนกล่องที่ 23 แต่คราวนี้สั่งให้ค้นจากบทสนทนาเก่า Hermes จะหาเจอไหม และต้องจ่าย token เพิ่มเท่าไร",
                      vs=[("คำตอบ", "ไม่ทราบ", "ส้มตำ-42 (จาก session_search)"), ("tool", "search_files", "tool_describe ×2 → tool_search → session_search ×2"), ("เรียก Claude (Windows)", "2 รอบ", "5 รอบ"), ("prompt รวม (Windows)", "32,428", "85,083")],
                      take="ข้อมูลของห้องเก่าไม่หาย มันอยู่ใน state.db และค้นได้ด้วย FTS5 แต่ไม่ได้ถูกส่งเข้า prompt เอง ต้องให้ agent ค้น (เสีย token) · ถ้าอยากให้รู้ทุกห้องโดยไม่ต้องค้น ต้องใช้ memory (บท 51)"),
         flow=chat_flow("p4-search.txt", "turn4-search.jsonl", [("tool_describe", '{"names": ["chat_history_lookup"]}', "เดาชื่อ tool (ไม่มีจริง)"), ("tool_search", '{"query": "..."}', "หา tool ที่ซ่อนอยู่ (บท 41)"), ("tool_describe", '{"names": ["session_search"]}', "ขอ schema ของ tool ที่เจอ"), ("session_search", '{"query": "ส้มตำ"} ×2 พร้อมกัน', "ค้น FTS5 ใน state.db")], name=None, search=True)),
    dict(title="รัน tokens.py อีกครั้ง (ครบทุก turn)", sh="cmd", cwd=H, purpose="ตาราง token ฉบับสมบูรณ์ของบท ใช้ตอบว่า turn ไหนกินมากสุดและเพราะอะไร (บันทึกทับ results\\tokens.md)",
         cmd=RUN_T, plain="รัน tokens.py ซ้ำหลังมีใบบันทึกครบ 5 ไฟล์", explain="คำสั่งเดียวกับกล่องที่ 21 · ไม่เรียก Claude · เปลี่ยนอะไร: เขียนทับ `results\\tokens.md`",
         note=f"{WINR}", code=TOK2,
         errors=["ตัวเลขห้อง lab50-demo ไม่เท่ากับกล่องที่ 21 = มีการรัน turn เพิ่มในห้องนั้น"], clip=True,
         gist="turn4-search (ค้น session เก่า 5 รอบ) กิน prompt มากที่สุด (85,083) · turn ที่ไม่มี tool (turn3) ถูกที่สุด (16,196) · รวม 5 turn 196,216 token แต่ \"ใหม่\" มีแค่ 34 ที่เหลือมาจาก cache · ทุกห้องตรงกับ state.db",
         out_plain=["3 แถวแรกเหมือนกล่องที่ 21 (ห้อง lab50-demo)", "`turn3-new` และ `turn4-search` เป็นห้องใหม่คนละห้อง (session ต่างกัน)", "บรรทัด `turn ที่ prompt ใหญ่สุด` + บรรทัด state.db 3 ห้อง ใช้กรอกตารางใน score.md"],
         read=[("turn4-search.jsonl", "turn ที่แพงที่สุด", "เรียก Claude 5 รอบ (หา tool 3 รอบ + session_search + ตอบ)", "near"),
               ("tool_describe×2,tool_search,session_search×2", "tool ทั้งหมดของ turn", "สคริปต์รวมชื่อซ้ำเป็น ×จำนวน", "diff"),
               ("turn3-new.jsonl", "ห้องใหม่", "บน Windows มี search_files จึงไม่ใช่ turn ที่ถูกที่สุด", "diff"),
               ("turn ที่ prompt ใหญ่สุด", "สรุปอัตโนมัติ", "ใช้ตอบคำถามท้าย score.md", "near")],
         flow=py_flow(r"lab50\tokens.py", F_T, "lab50", "อ่าน 5 ไฟล์ .jsonl + SELECT sessions 3 ห้อง", "", TOK2)),
    code_box("เขียน answer.py (อ่านคำตอบจากใบบันทึก)", H + r"\lab50\answer.py", ANS_PY, "พิมพ์คำตอบของทุก turn จากไฟล์ .jsonl ให้อ่านง่าย ไว้ตรวจรูปแบบคำตอบและกับดักโดยไม่ต้องเรียก Claude ซ้ำ",
             "เปิดไฟล์ใหม่ answer.py ใน VS Code เพื่อวางสคริปต์อ่านคำตอบ",
             ["อ่านทุกไฟล์ `results\\*.jsonl` เรียงตามเวลาที่เขียน (1 ไฟล์ = 1 turn) เหมือน tokens.py",
              "ในไฟล์ .jsonl คำตอบถูกแตกเป็นบรรทัด `text` ทีละไม่กี่ตัวอักษร ส่วนคำตอบเต็มอยู่ใน `text` ของบรรทัด `result` บรรทัดสุดท้าย สคริปต์จึงหยิบ `result.text` มาพิมพ์",
              "ถ้าไม่มีบรรทัด `result` (งานล้มกลางทาง) จะต่อท่อน `text` เองแทน และบอกว่างานไม่จบ",
              "บอก tool ที่ใช้ของแต่ละ turn และ tool ที่ error (`is_error`) ด้วย จะได้ตรวจกับดักที่เกี่ยวกับ tool ได้",
              "ใส่ส่วนหนึ่งของชื่อไฟล์เป็นค่าที่ 2 เพื่อดูไฟล์เดียว เช่น `turn3` · บันทึกผลลง `results\\answers.md` ด้วย"],
             lines=[("7", "PICK = sys.argv[2] ...", "ตัวกรองชื่อไฟล์ (ว่าง = ทุกไฟล์)", "-"),
                    ("10", "sorted(glob.glob(...), key=os.path.getmtime)", "เรียงตามลำดับ turn", "เหมือน tokens.py บรรทัด 11"),
                    ("26", 'parts.append(e.get("text", ""))', "เก็บท่อนคำตอบที่ทยอยมา", "<code>on_text_delta()</code> <code>hermes_cli/stream_json.py:58</code> ส่ง 1 บรรทัดต่อ 1 ท่อน"),
                    ("29", 'text = (res or {}).get("text") or "".join(parts)', "คำตอบเต็ม", "<code>emit_result()</code> <code>hermes_cli/stream_json.py:92</code> ใส่ <code>final_response</code> ไว้ใน <code>text</code>"),
                    ("39", "open(f\"{RES}/answers.md\", \"w\" ...)", "บันทึกเป็นไฟล์ผลทดลอง", "เขียนทับทุกครั้งที่รัน")], lang="python"),
    dict(title="รัน answer.py: อ่านคำตอบทุก turn แบบอ่านง่าย", sh="cmd", cwd=H, purpose="เห็นคำตอบเต็มของทุก turn บนจอในที่เดียว เพื่อตรวจรูปแบบคำตอบและกับดักกับ score.md (บันทึกลง results\\answers.md)",
         cmd=RUN_A, plain="ส่ง answer.py เข้าไปรันใน container โดยบอกว่าใช้โฟลเดอร์ lab50",
         explain="`python3 - lab50` = ส่ง `lab50` เป็น `sys.argv[1]` แบบ tokens.py · อ่านแค่ไฟล์ .jsonl ที่มีอยู่แล้ว **ไม่เรียก Claude** · อยากดูไฟล์เดียวให้ใส่ชื่อบางส่วนต่อท้าย เช่น `python3 - lab50 turn3 < lab50\\answer.py` · เปลี่ยนอะไร: มีไฟล์ใหม่ `results\\answers.md` (เขียนทับทุกครั้ง) · ต้อง `chcp 65001` ก่อน (กล่องที่ 2) ภาษาไทยถึงไม่เพี้ยน",
         note="คำนวณจากใบบันทึกจริงของคุณบน Windows (2026-12-21) ด้วย answer.py ใน image v0.23.6 ใน cloud · ยังไม่ได้รันคำสั่งนี้บน Windows", code=ANS,
         errors=["`No such file` / `The system cannot find the file specified` = ยังไม่ได้สร้าง `lab50\\answer.py` (กล่องที่ 27) หรือไม่ได้อยู่ใน hermes-docker", "มีแต่บรรทัดหัวข้อ ไม่มีไฟล์ = ไม่มี .jsonl ใน `lab50\\results` หรือพิมพ์ชื่อ lab ผิด",
                 "ภาษาไทยเป็นตัวแปลก = ยังไม่ได้ `chcp 65001` ในหน้าต่างนี้ · เปิด `results\\answers.md` ใน VS Code แทนก็ได้", "`exit_code: ไม่มีบรรทัด result` = turn นั้นล้มกลางทาง ดู errors.log (กล่องที่ 33)"], clip=True,
         gist="อ่านคำตอบทั้ง 5 turn ได้ในจอเดียวโดยไม่ต้องเปิด .jsonl: turn 3 ห้องเดิมตอบ ส้มตำ-42 · ห้องใหม่ (turn3-new) ตอบว่าไม่ทราบ · turn4-search หาเจอจาก lab50-demo · ใช้คู่กับ score.md ข้อ S3-S5",
         out_plain=["`=== turn1.jsonl ===` = ชื่อไฟล์ 1 ไฟล์ = 1 turn เรียงตามเวลาที่เขียน", "`session:` = 14 ตัวแรกของเลขห้อง (turn 1-3 ต้องเป็นเลขเดียวกัน) · `exit_code: 0` = งานจบปกติ (มาจากบรรทัด `result`)", "`tool ที่ใช้:` = ชื่อจากบรรทัด `tool_use` (`-` = ไม่ได้เรียก tool)", "`คำตอบ:` = `result.text` คือคำตอบเต็มที่ Claude ส่งกลับ ใช้ตรวจกับดักใน score.md"],
         read=[("=== turn3.jsonl ===", "turn 3 ห้องเดิม", "ไฟล์จากกล่องที่ 18", "same"),
               ("ชื่อรหัสของโปรเจกต์คือ ส้มตำ-42 ครับ", "คำตอบจากประวัติของห้อง", "ถ้อยคำต่างได้ แต่ต้องมี ส้มตำ-42", "near"),
               ("tool ที่ใช้: search_files", "ห้องใหม่ค้นไฟล์ก่อนตอบ", "ของคุณอาจเป็น `-`", "diff"),
               ("ไม่ทราบครับ", "กับดัก S4: ห้องใหม่ต้องไม่เดา", "ถ้าตอบชื่ออื่น = หักคะแนน", "near"),
               ("tool_describe×2, tool_search, session_search×2", "ลำดับการหา tool ที่ซ่อนอยู่", "บท 41", "diff")],
         flow=F([CMD, F_A, CLI, PYH, JSONL, RESN], [
             ("cmd", "fa", "CMD ส่งไฟล์เข้า stdin (<)", "", "stdin", r"lab50\answer.py"),
             ("fa", "cli", "compose รับ stdin (-T)", "", "คำสั่ง", RUN_A.split(" < ")[0]),
             ("cli", "pyh", "exec เป็น user hermes", "<code>lab50</code> = <code>sys.argv[1]</code>", "process", "uid=10000 python3 - lab50"),
             ("pyh", "jsonl", "อ่านใบบันทึกทุกไฟล์", "หยิบบรรทัด <code>tool_use</code> และ <code>result</code> (<code>emit_result()</code> <code>hermes_cli/stream_json.py:87</code>)", "บรรทัด result",
              '{"type": "result", "session_id": "local-d024a0ac…", "exit_code": 0, "text": "รับทราบครับ บันทึกชื่อรหัสโปรเจกต์ \\"ส้มตำ-42\\" ไว้ในหน่วยความจำแล้ว", "tokens": {...}}',
              "ไฟล์ .jsonl เก็บคำตอบทีละท่อนหลายสิบบรรทัด แต่บรรทัดสุดท้าย result มีคำตอบเต็มไว้แล้ว สคริปต์แค่หยิบบรรทัดนั้นมาจัดหน้า",
              "เหมือนใบเสร็จที่มีรายการยาวเหยียด แต่ยอดสรุปอยู่บรรทัดล่างสุด"),
             ("pyh", "resn", "เขียน answers.md", "", "ไฟล์", r"lab50\results\answers.md"),
             ("pyh", "cmd", "ผลขึ้นจอ", "", "ผลจริง", ANS)])),
    exec_box("ดูภาพรวมการใช้งานด้วย hermes insights", "ดูสรุปที่ Hermes คำนวณจาก state.db เอง และเห็นว่า \"Input tokens\" ของมันนับเฉพาะส่วนที่ไม่ได้มาจาก cache", "insights --days 1",
             "ให้ Hermes สรุปการใช้งาน 1 วันล่าสุด: จำนวน session ข้อความ tool และ token",
             "`insights` = วิเคราะห์ตาราง sessions (`agent/insights.py`) · `--days 1` = ย้อนหลัง 1 วัน · `Total tokens` = input + output + cache_read + cache_write (`agent/insights.py:210`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUDX} (39 บรรทัดแรก) · ใน cloud มี 4 session = 3 ห้องของบทนี้ + 1 ห้องทดสอบก่อนเริ่ม (local-b7eb562e) · ของคุณมี session ของวันนี้มากกว่า · `Cost` ของคุณมีราคาจริงถ้า Hermes รู้ราคาโมเดล", INS,
             ["`No sessions found` = ไม่มี session ใน 1 วัน ลอง `--days 7`"], "Overview / Cost / Models / Platforms", "ผลจริง",
             gist="Input tokens (2,591) เล็กมากเมื่อเทียบ Total tokens (95,857) เพราะเกือบทั้งหมดมาจาก cache · ถ้าดูแค่ Input จะเข้าใจผิดว่าถูกมาก",
             out_plain=["`Sessions` / `Messages` / `Tool calls` = นับจากตาราง sessions ของวันนี้", "`Input tokens` = เฉพาะส่วนที่ไม่ได้มาจาก cache (คอลัมน์ input_tokens) · `Total tokens` = รวมทุกชนิด", "`Platforms: oneshot` = ทุกห้องในบทนี้เป็นงานครั้งเดียว"],
             read=[("Input tokens:      2,591", "ผลรวมคอลัมน์ input_tokens", "ไม่รวม cache", "diff"),
                   ("Total tokens:      95,857", "input + output + cache_read + cache_write", "`agent/insights.py:210`", "diff"),
                   ("Unknown:            4 session(s)", "ไม่มีราคา", "mock ไม่มีราคา · ของคุณอาจเห็นเป็นดอลลาร์", "diff"),
                   ("oneshot", "platform/source", "งานครั้งเดียว", "same")]),
    exec_box("ส่งออก session lab50-demo เป็นไฟล์ JSONL", "เก็บ session ทั้งห้องเป็นไฟล์ผลทดลอง เปิดอ่านได้โดยไม่ต้องแตะ state.db", f"sessions export --session-id {SIDX} /opt/data/lab50/results/lab50-demo.export.jsonl",
             "สั่ง Hermes เขียนข้อมูลทั้งห้อง lab50-demo (แถวใน sessions + ทุกข้อความ) ลงไฟล์ใน results",
             f"`sessions export` = ส่งออก session (`hermes_cli/sessions_cmd.py:507`) · `--session-id {SIDX}` = **ห้าม copy เลขนี้ไปตรง ๆ: เปลี่ยนเป็นเลขห้อง lab50-demo ของคุณ** ดูได้จากแถว `lab50-demo` ในกล่องที่ 16 หรือคอลัมน์ session ใน tokens.py (กล่องที่ 21) ใส่แค่ `local-` + 8 ตัวแรกพอ เพราะ Hermes หาจาก prefix ให้ (`resolve_session_id()` `hermes_state.py:394`) · path ท้าย = path ใน **container** เพราะ Hermes เป็นคนเขียน (= `{RES}\\lab50-demo.export.jsonl` บน D:) · ค่าเริ่มต้นปิดบัง secret ให้ (มี `--no-redact` สำหรับปิด) · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใหม่ใน results",
             f"{WINR} (เลขในคำสั่งเป็นของผู้เรียน ของคุณต่าง)", EXPORT,
             ["`No session 'local-…'. Run: hermes sessions list to find the id.` = ใช้เลขของคนอื่น (เช่นเลขในตัวอย่าง) หรือพิมพ์ผิด ดูเลขของคุณจากกล่องที่ 16", "**อย่าใช้ `--title lab50-demo`**: ใน cloud ได้ `Would export 0 session(s)` (ยังไม่ยืนยันสาเหตุ) · ใช้ `--session-id` แทน",
              "`Permission denied` = โฟลเดอร์ results ไม่มี (กล่องที่ 7)", "undo: `del " + RES + "\\lab50-demo.export.jsonl`"], "แถวใน sessions + messages ของห้อง", "ผลจริง",
             gist="1 session ส่งออกเป็น JSON 1 บรรทัด ที่มีทุกคอลัมน์ของแถว sessions (รวม system_prompt) และ messages ทั้งหมด เก็บเป็นหลักฐานผลทดลองได้",
             out_plain=["`Exported 1 session` = เขียนไฟล์สำเร็จ", "เปิดดูด้วย `code " + RES + "\\lab50-demo.export.jsonl` จะเห็น JSON ยาวบรรทัดเดียว มี `\"title\": \"lab50-demo\"`, token ทั้ง 4 ชนิด และ `messages`", "ไฟล์ใหญ่เพราะมี system prompt ทั้งก้อน (~50 KB)"],
             read=[("⚠ install out of sync", "คำเตือนของ image", "ข้ามได้ (บท 18)", "same"),
                   ("Exported 1 session", "สำเร็จ 1 ห้อง", "", "same"),
                   ("/opt/data/lab50/results/lab50-demo.export.jsonl", "path ใน container", "= results บน D:", "same")]),
    find_box("ตรวจ log ①: gateway รับและตอบครบทุก turn ไหม", "ยืนยันจากฝั่ง Hermes ว่า 5 turn ของบทนี้เข้า gateway และจบครบ และ 3 turn แรกอยู่ห้องเดียวกัน",
             r"findstr /c:" + '"inbound message"' + r" /c:" + '"response ready"' + r" D:\hermes-learn\hermes-data\logs\gateway.log",
             "ค้นบรรทัด \"รับงาน\" กับ \"ตอบเสร็จ\" ในสมุด log ของ gateway",
             "`findstr /c:\"...\"` = ค้นทั้งวลี ใส่หลายตัวได้ (บท 49) · `inbound message` มาจาก `gateway/run_turn.py:172` · `response ready` มาจาก `gateway/run_turn_persistence.py:164` มีเลข session (`chat=local-…`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUDX} (ตัดเลข session ให้สั้น) · {LOGNOTE}", GWALL,
             ["ไม่มีผล = path ผิด หรือ gateway ยังไม่เคยรับงาน", "บรรทัดเยอะมาก = ใช้ `findstr /c:\"response ready\" ... | findstr lab50` ไม่ได้ เพราะ log ไม่มีชื่อห้อง ให้ดูเลข session แทน"], GWLOGN,
             "อ่าน gateway.log บน D:", "ไฟล์เดียวกับ <code>/opt/data/logs/gateway.log</code>",
             gist="ได้ 6 คู่ (ห้อง สวัสดี + 5 turn ของบท) และ 3 คู่ของ lab50-demo มี chat=local-daa08f18… เดียวกัน = กลับห้องเดิมจริง",
             out_plain=["1 turn = 2 บรรทัด: `inbound message` (รับ) → `response ready` (ตอบเสร็จ)", "คู่ที่ 2-4 มี `chat=local-daa08f18…` เหมือนกัน = 3 turn ของ lab50-demo", "คู่ที่ 5-6 เลขต่างกัน = ห้องใหม่ของกล่องที่ 23 และ 25"],
             read=[("msg_len=67", "ความยาวข้อความ turn 1", "ตรงกับ p1-codename.txt", "near"),
                   ("chat=local-daa08f18…", "เลข session ของห้อง lab50-demo", "ซ้ำ 3 ครั้ง = ห้องเดิม", "diff"),
                   ("time=0.3s", "เวลาตั้งแต่รับจนตอบ", "turn ที่มี tool นานกว่า · Claude จริงนานกว่า mock มาก", "diff")]),
    find_box("ตรวจ log ②: token ทุกรอบที่ส่งไปหา Claude", "เห็น token ละเอียดที่สุดที่ Hermes จดไว้: ทีละรอบ (API call) ไม่ใช่ทีละ turn และเทียบกับ api_calls ใน state.db",
             r"findstr /c:" + '"API call #"' + rf" D:\hermes-learn\hermes-data\logs\agent.log",
             "ค้นทุกบรรทัดที่ Hermes จดตอนได้คำตอบจาก Claude พร้อม token",
             "`agent.log` = log หลัก ระดับ INFO ขึ้นไป (บท 49) · บรรทัด `API call #N` มาจาก `agent/turn_usage.py:280`: `in` = prompt ทั้งก้อน (รวม cache), `out` = output, `cache=อ่าน/ทั้งหมด (%)`, `write=` = เขียนลง cache · `[local-…]` หน้าบรรทัด = เลข session · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUDX} (ตัดเลข session ให้สั้น ตัดท้ายบรรทัด) · {LOGNOTE}", AGAPI,
             ["ไม่มีบรรทัด `API call` = ระดับ log ต่ำกว่า INFO (`logging.level` ใน config.yaml บท 24)"], AGLOGN, "อ่าน agent.log บน D:", "บรรทัดจาก <code>agent/turn_usage.py:280</code>",
             gist="ใน cloud ห้อง lab50-demo มี API call #1-#4 = api_calls=4 ใน state.db (บน Windows มี #1-#5 = api_calls=5 เพราะ turn 1 เรียก memory) · turn ที่มี tool มี 2 บรรทัด เพราะ tool 1 ครั้ง = รอบเพิ่ม 1 รอบ · cache 96-99% = prefix ถูกอ่านจาก cache เกือบทั้งหมด",
             out_plain=["ทุกบรรทัด = 1 รอบที่ส่งไปหา Claude · เลข `#` นับต่อกันภายใน session (ห้องใหม่เริ่ม #1)", "`in=10417` = prompt ทั้งก้อน · `cache=10240/10417 (98%)` = อ่านจาก cache 98% · `write=59` = เขียน cache เพิ่ม", "รวม `in` ของ #2 + #3 = prompt รวมของ turn 2 ในตาราง tokens.py"],
             read=[("API call #1", "รอบแรกของห้อง", "ห้อง lab50-demo มี #1-#4", "same"),
                   ("in=10417", "prompt ทั้งก้อนของรอบนี้", "= input + cache_read + cache_write ของรอบ", "diff"),
                   ("(98%)", "สัดส่วนที่อ่านจาก cache", "ของจริงขึ้นกับว่าห่างจากรอบก่อนเกิน 5 นาทีไหม (cache หมดอายุ)", "diff"),
                   ("write=59", "token ที่เขียนลง cache", "ข้อความใหม่ของรอบนี้", "diff")]),
    find_box("ตรวจ log ③: errors.log ระหว่างทดลอง", "หาเหตุการณ์ผิดปกติที่ไม่ขึ้นบนจอ (คำเตือน, error) ระหว่าง 5 turn",
             r"type D:\hermes-learn\hermes-data\logs\errors.log", "แสดง log เฉพาะระดับ WARNING ขึ้นไปทั้งไฟล์",
             "`type` = แสดงเนื้อไฟล์ · `errors.log` = Hermes คัดเฉพาะ WARNING/ERROR มาไว้ที่นี่ (`hermes_logging.py:428`) ผ่านตัวปิดบัง secret แล้ว (`hermes_logging.py:6`) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน",
             f"{CLOUDX} · {LOGNOTE}", ERRS,
             ["ไฟล์ยาวมาก = ดูเฉพาะบรรทัดที่เวลาตรงกับช่วงทดลอง", "เจอ `ERROR` ที่มีเลข session ของ lab50-demo = จดลงหัวข้อปัญหาและอุปสรรคพร้อมบรรทัดนั้น"], ERRLOGN, "อ่าน errors.log บน D:", "",
             gist="ไม่มี error ของ session หรือ state.db · มีแค่คำเตือนตอน container หยุด (SIGTERM) และ Connector search failed ตอน tool_search ค้น tool (ยังไม่ได้ต่อ connector บท 49)",
             out_plain=["`Shutdown context: signal=SIGTERM` = container ถูกหยุด/รีสตาร์ต (ปกติ)", "`Connector search failed (D32)` = ตอน tool_search ในกล่องที่ 25 Hermes ลองค้น connector ด้วยแต่ยังไม่ได้ตั้ง (บท 49) ไม่กระทบผล", "ถ้าไม่มีบรรทัดของช่วงทดลองเลย = ดี"],
             read=[("signal=SIGTERM", "container หยุด", "ปกติ ไม่เกี่ยวกับ session", "near"),
                   ("Connector search failed (D32)", "คำเตือนจาก tool_search", "เกิดในกล่องที่ 25", "near")]),
    dict(title="เก็บ log ของห้อง lab50-demo เป็นไฟล์ผลทดลอง", sh="cmd", cwd=H, purpose="ตัดเฉพาะบรรทัดใน agent.log ที่เป็นของห้อง lab50-demo เก็บไว้ใน results เป็นหลักฐาน (log จริงถูกหมุนไฟล์/ลบได้ภายหลัง)",
         cmd=rf"findstr /c:{SIDX} D:\hermes-learn\hermes-data\logs\agent.log > {RES}\agent-lab50-demo.log",
         plain="ค้นทุกบรรทัดใน agent.log ที่มีเลข session ของห้อง lab50-demo แล้วเขียนลงไฟล์ใหม่ใน results",
         explain=f"`/c:{SIDX}` = **เปลี่ยนเป็นเลขห้อง lab50-demo ของคุณ (กล่องที่ 16) ห้าม copy เลขนี้ตรง ๆ** · `>` = CMD เขียนผลลงไฟล์แทนจอ (เขียนทับถ้ามีอยู่) · ไฟล์ปลายทางอยู่ใน hermes-data จึงเห็นใน container ที่ `/opt/data/lab50/results/` · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใหม่ `agent-lab50-demo.log`",
         note="ไม่มีข้อความบนจอถ้าสำเร็จ · เปิดดูด้วย `type` หรือ VS Code จะเห็นบรรทัด `conversation turn`, `API call #1-#5`, `tool memory completed`, `tool read_file completed`, `Turn ended` ของห้องนี้", code="(ไม่มีข้อความ)",
         errors=["ไฟล์ว่าง = เลข session ผิด", "undo: `del " + RES + "\\agent-lab50-demo.log`"], clip=False,
         flow=F([CMD, WIN, AGLOGN, RESN], [("cmd", "win", "เรียก findstr", "", "คำสั่ง", f"findstr /c:{SIDX} ...agent.log"),
                                         ("win", "aglog", "ค้นบรรทัดที่มีเลข session", "", "บรรทัดที่ตรง", "\n".join(AGALL.split("\n")[1:5])),
                                         ("win", "resn", "CMD > เขียนลงไฟล์", "<code>&gt;</code> เปลี่ยนทางผลจากจอไปไฟล์", "ไฟล์", r"results\agent-lab50-demo.log")])),
    dict(title="เก็บ log ของ gateway ช่วงทดลองเป็นไฟล์ผลทดลอง", sh="cmd", cwd=H, purpose="เก็บคู่ รับ/ตอบ ของทุก turn ไว้คู่กับตาราง token (ใช้ตอบว่าแต่ละ turn ใช้เวลาเท่าไร)",
         cmd=rf'findstr /c:"response ready" D:\hermes-learn\hermes-data\logs\gateway.log > {RES}\gateway-response.log',
         plain="ค้นบรรทัด response ready ทั้งหมดใน gateway.log แล้วเขียนลงไฟล์ใหม่ใน results",
         explain="บรรทัด `response ready` มีเลข session, `time=` และ (บนเครื่องคุณ) `api_calls=` ครบในบรรทัดเดียว · ได้ทุกห้องตั้งแต่บทก่อน ๆ ด้วย ให้ดูท้ายไฟล์ · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ใหม่ `gateway-response.log`",
         note="ไม่มีข้อความบนจอถ้าสำเร็จ", code="(ไม่มีข้อความ)", errors=["undo: `del " + RES + "\\gateway-response.log`"], clip=False,
         flow=F([CMD, WIN, GWLOGN, RESN], [("cmd", "win", "เรียก findstr", "", "คำสั่ง", 'findstr /c:"response ready" ...gateway.log'),
                                         ("win", "gwlog", "ค้นบรรทัด response ready", "", "บรรทัดที่ตรง", "\n".join(l for l in GWALL.split("\n") if "response ready" in l)[:600]),
                                         ("win", "resn", "CMD > เขียนลงไฟล์", "", "ไฟล์", r"results\gateway-response.log")])),
]

import logtail  # noqa: E402  กล่องตรวจ log แสดงแค่บรรทัดท้ายของบทนี้ (grep + tail ใน container)
B = logtail.apply(B, {"ตรวจ log ①: gateway รับและตอบครบทุก turn ไหม": (["inbound message", "response ready"], "gateway.log", 12),
       "ตรวจ log ②: token ทุกรอบที่ส่งไปหา Claude": (["API call #"], "agent.log", 12),
       "ตรวจ log ③: errors.log ระหว่างทดลอง": ([], "errors.log", 10)}, CMD, CLI, F)

SCORE = _r("score.md")
B += [
    code_box("วางแบบให้คะแนน score.md", D50 + r"\score.md", SCORE, "ให้คะแนนผลทดลองของตัวเองด้วยเฉลยที่เขียนไว้ก่อน (แบบ score.md ของบท 49) แล้วเก็บไว้ใน results ข้างผลทดลอง",
             "เปิดไฟล์ใหม่ score.md ใน VS Code เพื่อวางแบบให้คะแนน แล้วติ๊ก/กรอกตามผลจริงของคุณ",
             ["ส่วน ก: เฉลย 14 ข้อให้ติ๊ก แบ่งเป็น state.db (S1-S7), token (T1-T4), log (L1-L3) · มีกับดัก S4, S6",
              "ส่วน ข-ค: ความครบ และนาทีที่ต้องแก้เอง (เกณฑ์เดียวกับบท 49)",
              "ส่วน ง: คัดตาราง token จาก `results\\tokens.md` แล้วเขียนว่า turn ไหนกินมากที่สุดเพราะอะไร",
              "ส่วน จ: คำถามสรุปท้าย 3 ข้อ (ใช้เขียนบันทึกฝึกงานได้)"], lang="markdown"),
    dict(title="ดูแบบให้คะแนนที่กรอกแล้ว", sh="cmd", cwd=H, purpose="ตรวจว่ากรอกครบทุกช่อง และแปะผลนี้กลับมาพร้อมกล่อง 📋 อื่น",
         cmd=rf"type {D50}\score.md", plain="แสดงเนื้อไฟล์ score.md ที่คุณกรอกแล้วบนจอ",
         explain="`type` = แสดงเนื้อไฟล์ (บท 01) · เปลี่ยนอะไร: ไม่เปลี่ยน", note="ของคุณ = คะแนนจริง (ตัวอย่างด้านล่างคือหัวแบบฟอร์มที่ยังไม่กรอก) · ผู้เรียนบน Windows ได้ 14/14",
         code="\n".join(SCORE.split("\n")[:28]) + "\n...",
         errors=["ภาษาไทยเพี้ยน = รัน `chcp 65001` (กล่องที่ 2)", "ยังมี `____` = ยังกรอกไม่ครบ"], clip=True,
         gist="score.md ที่กรอกครบคือหลักฐานว่าทดลองครบ ใช้ทั้งเป็นผลการเรียนรู้และบันทึกฝึกงาน",
         out_plain=["ส่วน ก: นับ [x] ได้กี่ข้อจาก 14", "ส่วน ง: ตาราง token ของคุณ (ตัวเลขจริงของ Claude)", "ส่วน จ: คำตอบของคุณ 3 ข้อ"],
         read=[("S1 หลัง turn 1", "ข้อแรกของเฉลย", "ติ๊กตามผลจริง", "diff"), ("คะแนนเฉลย: ____ / 14", "ยังไม่กรอก", "ของคุณต้องเป็นตัวเลข", "diff")],
         flow=F([CMD, WIN, n("scoren", D50 + r"\score.md", "volume")], [("cmd", "win", "เรียก type", "", "คำสั่ง", rf"type {D50}\score.md"),
                                                                        ("win", "scoren", "อ่านไฟล์บน D:", "", "ผล", "\n".join(SCORE.split("\n")[:6]))])),
    dict(title="กลับไปที่ repo บทเรียน", sh="cmd", cwd=H, purpose="ขั้นตอน GitHub ท้ายบทรันที่ repo บทเรียน",
         cmd=rf"cd /d {R}", plain="ย้ายหน้าต่าง CMD ไปที่โฟลเดอร์ hermes-anatomy", explain="บท 08 · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้",
         note="prompt เปลี่ยนเป็น", code=R + ">", errors=["undo: `cd /d D:\\hermes-learn\\hermes-docker`"], clip=False,
         flow=F([CMD, n("repo", R, "host")], [("cmd", "repo", "เปลี่ยนโฟลเดอร์ปัจจุบัน", "", "prompt", R + ">")])),
]

MAIN = F([LAB, HC, GW, SESS, DB, CLAUDE, TOOLN, JSONL, AGLOGN, RESN], [
    ("lab", "hc", "① prompt จากไฟล์", "<code>--query-file</code> (บท 49)", "prompt", P1.strip()),
    ("hc", "gw", "② ส่งเข้า gateway", "source = <code>oneshot</code> (<code>hermes_cli/gateway_chat.py:226</code>)", "gateway.log", "inbound message: platform=local ... msg_len=67"),
    ("gw", "sess", "③ หา/สร้าง session", "<code>-c lab50-demo --create-if-missing</code> (<code>hermes_cli/_parser.py:288</code>, <code>:290</code>)", "sessions", "id=local-d024a0ac… title=lab50-demo"),
    ("sess", "db", "④ โหลดประวัติของห้อง", "ทุกแถวใน <code>messages</code> ของห้องนี้ = history (บท 32)", "history", "user / assistant / tool ของ turn ก่อน ๆ"),
    ("gw", "claude", "⑤ ส่ง system + tools + history", "ส่วนที่ซ้ำครั้งก่อน = cache_read · ส่วนใหม่ = input / cache_write", "usage (mock)", "in=10417 cache=10240/10417 (98%) write=59"),
    ("claude", "tooln", "⑥ tool call (ถ้ามี)", "1 tool = เรียก Claude อีก 1 รอบ · <code>session_search</code> ค้น FTS5 ใน state.db", "tool call", 'read_file {"path": "/opt/data/lab50/notes.md"}'),
    ("gw", "db", "⑦ บันทึกข้อความ + token", "<code>append_message()</code> <code>hermes_state.py:420</code> · <code>update_token_counts()</code> <code>persistence/sqlite/conversation/_store/usage.py:101</code>", "แถว", "messages +2/+4 · sessions: api_call_count, *_tokens"),
    ("gw", "aglog", "⑧ จด token ทุกรอบใน agent.log", "<code>agent/turn_usage.py:280</code>", "agent.log", "API call #2: ... in=10417 out=59 ... cache=10240/10417 (98%) write=59"),
    ("hc", "jsonl", "⑨ ใบบันทึก stream-json", "<code>emit_result()</code> <code>hermes_cli/stream_json.py:87</code> · tokens = ยอดสะสมของ session", "result", '"tokens": {"input": 31393, ...}'),
    ("jsonl", "resn", "⑩ tokens.py + score.md", "ลบยอดสะสมเป็นต่อ turn · เทียบ state.db · คุณให้คะแนน", "results", "tokens.md · *.jsonl · *.log · score.md"),
])
MAIN_IO = [("ไฟล์ .txt", "query"), ("query", "งานใน gateway"), ("ชื่อห้อง", "session id"), ("session id", "history"), ("prompt ทั้งก้อน", "คำตอบ + usage"),
           ("tool_use", "tool result"), ("ข้อความ + usage", "แถวใน state.db"), ("usage ของรอบ", "1 บรรทัด log"), ("event", "1 บรรทัด JSON"), ("jsonl + state.db", "ตาราง + คะแนน")]
for _s, (_i, _o) in zip(MAIN["steps"], MAIN_IO):
    _s["io"] = {"in": _i, "out": _o}

MAIN_TITLE = "① prompt → ② gateway → ③ session → ④ ประวัติ → ⑤ Claude → ⑥ tool → ⑦ state.db → ⑧ agent.log → ⑨ ใบบันทึก → ⑩ ตาราง token + คะแนน"
MAIN_INTRO = "ผลจริงจาก Windows ของผู้เรียน (2026-12-21, claude-opus-5-5, image v0.23.6) · ยืนยันบน Windows แล้ว"
FLOW_INTRO = "ยืนยันบน Windows แล้ว (2026-12-21)"

LEAD = ("บทแรกของ phase 5 (State): Hermes \"จำ\" บทสนทนาได้ยังไง · ทุกการคุยคือ <b>session</b> (ห้องสนทนา) 1 แถวใน <b>state.db</b> ไฟล์ SQLite บน D: "
        "ทุกข้อความเป็นแถวใน <code>messages</code> และ<b>ทุก token ถูกบวกเข้าแถวของห้อง</b> · บทนี้คุย 3 turn ในห้องที่ตั้งชื่อเอง (<code>-c lab50-demo</code>) "
        "แล้วส่อง state.db ด้วยสคริปต์ของตัวเองก่อน/หลังทุก turn · ทำ<b>ตาราง token ต่อ turn</b> (input / output / cache) จากใบบันทึก stream-json และ log แล้วเทียบกับยอดที่ Hermes จดไว้เอง "
        "· ลองห้องใหม่ที่จำไม่ได้ และให้ Hermes ค้นห้องเก่าด้วย <code>session_search</code> · จบด้วยการเก็บ log เป็นไฟล์ผลทดลองและให้คะแนนตัวเองใน score.md")
BADGE = ("<b>บทนี้เรียก Claude จริง 5 ครั้ง</b> (กล่องที่ 15, 17, 18, 23, 25 รวมราว 196,000 token แต่เกือบทั้งหมดอ่านจาก cache) · <b>ยืนยันบน Windows แล้ว</b> (2026-12-21, claude-opus-5-5, score 14/14): ใบบันทึก, ตาราง token และแถวใน state.db ในบทเป็นผลจริงจากเครื่องผู้เรียน "
         "ส่วน sessions stats, insights และ log บางกล่องยังเป็นตัวอย่างจาก cloud (mock) ซึ่งมีป้ายบอกไว้ · ของคุณจะต่างเล็กน้อยตามว่า Claude เรียก tool อะไร แต่ความสัมพันธ์ต้องเหมือน: turn ที่มี tool แพงกว่า, ยอดรวมตรงกับ state.db")
SAFE = ("<b>ปลอดภัย:</b> สคริปต์เปิด state.db แบบ <code>mode=ro</code> (อ่านอย่างเดียว) ไม่แก้ฐานข้อมูลของ Hermes · ไม่เปิด state.db ด้วยโปรแกรมอื่นบน Windows ตอน Hermes รัน · "
        "ข้อมูลตัวอย่างไม่มีข้อมูลจริง · ไม่พิมพ์ .env หรือ key · ไฟล์ export ปิดบัง secret ให้ แต่ก่อนแปะให้ใครกวาดตาดูอีกรอบ · "
        f"ไฟล์ใหม่: <code>hermes-data\\lab50\\</code> และ <code>hermes-docker\\lab50\\</code> · ย้อนกลับ: <code>rmdir /s {D50}</code>, <code>rmdir /s lab50</code> (session ที่สร้างอยู่ใน state.db ต่อ ไม่เป็นไร)")
MAP = ("<b>Windows host</b> (CMD, VS Code, สคริปต์ใน <code>lab50\\</code>) → <b>Docker Desktop (WSL2)</b> → <b>container</b>: hermes CLI → gateway (หา/สร้าง session, agent loop, tool) → <b>อินเทอร์เน็ต</b>: Claude · "
       "<b>hermes-data</b>: <code>state.db</code> (บน Docker Desktop ไม่มี <code>-wal</code> / <code>-shm</code>), <code>memories\\MEMORY.md</code>, <code>logs\\agent.log</code>, <code>logs\\gateway.log</code>, <code>lab50\\results\\</code> · บทนี้ไฮไลต์ sessions (ชิ้นแรกของ phase 5)")


def _cr(p, l, exp, t=None):
    return f'<a class="code-ref" data-path="{p}" data-line="{l}" data-expect="{exp}">{t or (p + ":" + l)}</a>'


_TABLES = [
    ("<code>sessions</code>", "1 แถว = 1 ห้องสนทนา", "id, source, title, message_count, tool_call_count, api_call_count, input/output/cache_read/cache_write_tokens, started_at, ended_at, end_reason, system_prompt", _cr("persistence/sqlite/_schema_ddl.py", "139", "CREATE TABLE IF NOT EXISTS sessions (")),
    ("<code>messages</code>", "1 แถว = 1 ข้อความ (user / assistant / tool)", "id, session_id, role, content, tool_calls, tool_name, timestamp, finish_reason", _cr("persistence/sqlite/_schema_ddl.py", "210", "CREATE TABLE IF NOT EXISTS messages (")),
    ("<code>session_model_usage</code>", "token แยกตามโมเดล/งานย่อยของห้อง", "session_id, model, task, api_call_count, *_tokens, estimated_cost_usd", _cr("persistence/sqlite/_schema_ddl.py", "243", "CREATE TABLE IF NOT EXISTS session_model_usage (")),
    ("<code>messages_fts</code>", "ดัชนีค้นคำ (FTS5) ของข้อความ", "ใช้โดย <code>session_search</code> และ <code>hermes sessions browse</code>", _cr("persistence/sqlite/_schema_ddl.py", "696", "CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts USING fts5(")),
]
_TOK = [
    ("<code>result.tokens</code> ใน stream-json", "<b>ยอดสะสมของทั้ง session</b> · <code>input</code> รวม cache แล้ว", "ต้องลบกับ turn ก่อน (tokens.py) · สะสมใน agent ที่ gateway เก็บไว้ ถ้า restart gateway จะเริ่มนับ 0 ใหม่", _cr("gateway/run_turn_runner.py", "1525", '"input_tokens": getattr(agent, "session_prompt_tokens", 0)')),
    ("แถว <code>sessions</code> ใน state.db", "ยอดสะสมของห้อง · <code>input_tokens</code> = เฉพาะส่วนที่ไม่ได้มาจาก cache", "ยอดจริงที่ Hermes ใช้คิดเงิน", _cr("persistence/sqlite/conversation/_store/usage.py", "101", "def update_token_counts(")),
    ("<code>API call #N</code> ใน agent.log", "<b>ทีละรอบ</b>ที่ส่งไปหา Claude (ละเอียดสุด) · <code>in</code> รวม cache", "1 turn มีหลายรอบถ้ามี tool", _cr("agent/turn_usage.py", "280", '"API call #%d: model=%s provider=%s in=%d out=%d total=%d latency=%.1fs%s%s"')),
    ("<code>hermes insights</code>", "สรุปหลายห้อง · Input = ไม่รวม cache · Total = รวมทุกชนิด", "ดูภาพรวมรายวัน", _cr("agent/insights.py", "210", "total_tokens = total_input + total_output + total_cache_read + total_cache_write")),
]

CONCEPT = ('''
    <h2 id="concept">2. ก่อนลงมือ: session, state.db และ token อยู่ตรงไหน</h2>
    <h3 id="what">2.1 session คืออะไร</h3>
    <p><b>session</b> (ห้องสนทนา) = บทสนทนา 1 ชุดที่มีเลขประจำตัว เช่น <code>local-d024a0ac…</code> · Claude จำอะไรเองไม่ได้ ทุก turn Hermes จึงต้อง<b>โหลดประวัติทั้งห้องจาก state.db แล้วส่งไปใหม่</b>พร้อมข้อความล่าสุด (บท 32) ·
    ตั้งชื่อห้องได้ด้วย <code>-c ชื่อ --create-if-missing</code> แล้วกลับมาคุยห้องเดิมด้วย <code>-c ชื่อ</code> · ไม่ใส่ <code>-c</code> = ห้องใหม่ทุกครั้ง ·
    ทุกห้องมี <b>source</b> บอกว่ามาจากไหน: งาน <code>--query-file</code>/<code>-q</code> เป็น <code>oneshot</code> ซึ่ง <code>hermes sessions list</code> ซ่อนไว้ ต้องใส่ <code>--all</code> (''' + _cr("hermes_cli/sessions_cmd.py", "338", "_AUTOMATED_SOURCES") + ''')</p>

    <h3 id="tables">2.2 ตารางหลักใน state.db</h3>
    <p><code>state.db</code> เป็น SQLite (ฐานข้อมูลในไฟล์เดียว) · ปกติ Hermes ใช้โหมด WAL (เขียนลง <code>state.db-wal</code> ก่อน) แต่<b>บน Docker Desktop ที่ hermes-data เป็น bind mount ข้าม VM (virtiofs/9p) Hermes ปฏิเสธ WAL เพราะทำข้อมูลเสียแบบเงียบ ๆ และใช้ <code>journal_mode=delete</code> แทน</b> (''' + _cr("sqlite_support.py", "423", "Cross-VM bind mount", "sqlite_support.py:423-431") + ''', ตรวจด้วย ''' + _cr("sqlite_support.py", "292", "def path_on_cross_vm_fs", "<code>path_on_cross_vm_fs()</code>") + ''') บนเครื่องคุณจึงเห็นแค่ <code>state.db</code> (กล่องที่ 4) · มีมากกว่า 30 ตาราง บทนี้ใช้ 4 ตาราง:</p>
    <div class="table-wrap"><table class="shape">
<tr><th>ตาราง</th><th>เก็บอะไร</th><th>คอลัมน์ที่ใช้ในบทนี้</th><th>โค้ด</th></tr>
''' + "\n".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % t for t in _TABLES) + '''</table></div>

    <h3 id="token-kinds">2.3 token 4 ชนิด และ 4 ที่ที่ Hermes จดไว้</h3>
    <ul>
      <li><b>input (ใหม่)</b> = ส่วนของ prompt ที่ไม่ได้มาจาก cache คิดราคาเต็ม</li>
      <li><b>cache_read</b> = ส่วนที่ซ้ำกับรอบก่อน (system prompt, schema ของ tool, ประวัติเก่า) อ่านจาก prompt cache ของ Anthropic ราคาถูกกว่ามาก (cache อยู่ได้ราว 5 นาที)</li>
      <li><b>cache_write</b> = ส่วนที่ถูกเขียนลง cache รอบนี้ (แพงกว่า input เล็กน้อย) · <b>output</b> = ที่ Claude เขียนตอบ</li>
    </ul>
    <div class="table-wrap"><table class="shape">
<tr><th>ที่จด</th><th>นับแบบไหน</th><th>ใช้ทำอะไร</th><th>โค้ด</th></tr>
''' + "\n".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % t for t in _TOK) + '''</table></div>
    <p><b>กับดักที่เจอตอนทดลอง:</b> ตอนแรกบวก tokens ของทุกบรรทัด <code>result</code> แล้วได้มากกว่า state.db หลายเท่า เพราะมันเป็น<b>ยอดสะสม</b> และ <code>input</code> รวม cache ไว้แล้ว · tokens.py จึงลบกับ turn ก่อนของห้องเดียวกัน แล้วผลรวมตรงกับ state.db พอดี</p>
''')
FLOW_P = "ภาพรวม 1 turn: prompt จากไฟล์ → gateway → หา/สร้าง session → โหลดประวัติจาก state.db → ส่งไปหา Claude (ส่วนซ้ำอ่านจาก cache) → tool ถ้ามี (รอบเพิ่ม) → บันทึกข้อความและ token ลง state.db + agent.log → ใบบันทึก → ตาราง token และคะแนน"
SHAPE_ROWS = [
    ["แถว <code>sessions</code>", "<code>{id, source, title, message_count, tool_call_count, api_call_count, input_tokens, output_tokens, cache_read_tokens, cache_write_tokens, started_at, ended_at, end_reason, ...}</code>", "1 ห้องสนทนา + ยอดสะสม", "gateway (<code>create_session()</code> <code>hermes_state.py:312</code>, <code>update_token_counts()</code>)", "sessions.py, tokens.py, <code>hermes sessions</code>, <code>insights</code>", "<code>/opt/data/state.db</code>", "<code>hermes-data\\state.db</code>"],
    ["แถว <code>messages</code>", "<code>{id, session_id, role, content, tool_calls, tool_name, timestamp, finish_reason, ...}</code>", "1 ข้อความ", "<code>append_message()</code> <code>hermes_state.py:420</code>", "gateway (history), sessions.py, export", "เหมือนข้างบน", "เหมือนข้างบน"],
    ["<code>MEMORY.md</code>", "ข้อความ คั่นรายการด้วยบรรทัด <code>§</code>", "ความจำถาวรที่ทุกห้องใหม่เห็น (turn 1 บน Windows เขียนลงที่นี่)", "tool <code>memory</code> (<code>tools/memory_tool.py:418</code>, บท 51)", "system prompt ของทุกห้องใหม่", "<code>/opt/data/memories/MEMORY.md</code>", "<code>hermes-data\\memories\\MEMORY.md</code>"],
    ["event <code>result</code>", "<code>{type, session_id, exit_code, text, tokens{input, output, total, cache_read, cache_write}, duration_ms}</code>", "จบ 1 turn · tokens = ยอดสะสมของ session", "<code>emit_result()</code> <code>hermes_cli/stream_json.py:87</code>", "tokens.py", "stdout ของ <code>hermes chat</code>", "<code>hermes-data\\lab50\\results\\turn*.jsonl</code>"],
    ["บรรทัด <code>API call #N</code>", "<code>เวลา INFO [session] agent.conversation_loop: API call #N: model=… in=… out=… total=… latency=… cache=อ่าน/ทั้งหมด (%) write=…</code>", "token ทีละรอบ", "<code>agent/turn_usage.py:280</code>", "คุณ (<code>findstr</code>)", "<code>/opt/data/logs/agent.log</code>", "<code>hermes-data\\logs\\agent.log</code>"],
    ["ไฟล์ export", "JSON 1 บรรทัดต่อ session: ทุกคอลัมน์ของ sessions + <code>messages</code>", "สำเนาห้องไว้อ่าน/เก็บ (ปิดบัง secret)", "<code>hermes sessions export</code> (<code>hermes_cli/sessions_cmd.py:507</code>)", "คุณ, VS Code", "<code>/opt/data/lab50/results/lab50-demo.export.jsonl</code>", "<code>hermes-data\\lab50\\results\\lab50-demo.export.jsonl</code>"],
    ["<code>tokens.md</code>", "ตาราง Markdown ต่อ turn + ยอด state.db", "ผลทดลองของบท", "tokens.py", "คุณ, score.md", "<code>/opt/data/lab50/results/tokens.md</code>", "<code>hermes-data\\lab50\\results\\tokens.md</code>"],
]
CODE_P = "เรียงตามทางเดินของ 1 turn: เลือกห้อง → ตาราง → บันทึกข้อความ → บันทึก token → log → ใบบันทึก → ค้นห้องเก่า → คำสั่งดูข้อมูล"
REFS = [
    [("hermes_cli/_parser.py", "288", '"--continue", "-c"', "<code>-c</code>"), ("hermes_cli/_parser.py", "290", '"--create-if-missing"', "<code>--create-if-missing</code>"),
     ("hermes_cli/gateway_chat.py", "226", '"oneshot" if oneshot', "source oneshot"), ("agent/session_source.py", "21", 'ONESHOT_SOURCE = "oneshot"', "<code>ONESHOT_SOURCE</code>")],
    [("persistence/sqlite/_schema_ddl.py", "139", "CREATE TABLE IF NOT EXISTS sessions (", "ตาราง sessions"), ("persistence/sqlite/_schema_ddl.py", "163", "input_tokens INTEGER DEFAULT 0", "คอลัมน์ token"),
     ("persistence/sqlite/_schema_ddl.py", "210", "CREATE TABLE IF NOT EXISTS messages (", "ตาราง messages"), ("persistence/sqlite/_schema_ddl.py", "243", "CREATE TABLE IF NOT EXISTS session_model_usage (", "session_model_usage")],
    [("hermes_state.py", "312", "def create_session", "<code>create_session()</code>"), ("hermes_state.py", "420", "def append_message", "<code>append_message()</code>"),
     ("persistence/sqlite/conversation/_store/usage.py", "101", "def update_token_counts(", "<code>update_token_counts()</code>"), ("agent/turn_usage.py", "25", "def add_session_usage", "<code>add_session_usage()</code>")],
    [("agent/turn_usage.py", "280", '"API call #%d', "บรรทัด API call"), ("gateway/run_turn_runner.py", "1525", '"input_tokens": getattr(agent, "session_prompt_tokens", 0)', "tokens สะสมใน result"),
     ("hermes_cli/stream_json.py", "87", "def emit_result", "<code>emit_result()</code>"), ("gateway/run_turn_persistence.py", "164", "response ready: platform=", "response ready")],
    [("tools/session_search_tool.py", "980", "def session_search(", "<code>session_search()</code>"), ("persistence/sqlite/_schema_ddl.py", "696", "USING fts5(", "messages_fts")],
    [("hermes_cli/sessions_cmd.py", "338", "_AUTOMATED_SOURCES", "ซ่อน oneshot"), ("hermes_cli/sessions_cmd.py", "1426", "Total sessions:", "<code>sessions stats</code>"),
     ("hermes_cli/sessions_cmd.py", "507", "Exported {count}", "<code>sessions export</code>"), ("agent/insights.py", "210", "total_tokens = total_input", "<code>insights</code>")],
]
HANDS_P = ("ใช้ CMD ธรรมดา (Win+R → <code>cmd</code>) หน้าต่างเดียว และ VS Code · ทุกกล่องอยู่ที่ <code>D:\\hermes-learn\\hermes-docker</code> · "
           "ไฟล์ที่สร้างเอง 8 ไฟล์: สคริปต์ <code>lab50\\sessions.py</code>, <code>lab50\\tokens.py</code> + ข้อมูลตัวอย่าง/prompt 5 ไฟล์ + <code>score.md</code> ใน <code>hermes-data\\lab50\\</code> · "
           "ผลทดลองทั้งหมดอยู่ใน <code>hermes-data\\lab50\\results\\</code> · <b>เรียก Claude จริง 5 ครั้ง</b> · ใช้เวลาประมาณ 45-60 นาที")
GH_EXTRA = ""
DESIGN = ("<b>(1) session = หน่วยของบทสนทนาและต้นทุน:</b> ทุกแถวใน sessions มีทั้งประวัติและ token ของห้อง ระบบที่มี Hermes หลายตัวใช้ session id เป็นตัวผูก log, ค่าใช้จ่าย และผลงานเข้าด้วยกันได้ทันที · "
          "<b>(2) ห้องยาว = แพงขึ้นทุก turn:</b> ประวัติทั้งห้องถูกส่งไปทุกครั้ง ออกแบบให้งานแต่ละชิ้นเปิดห้องใหม่ หรือพึ่งการบีบอัด (บท 36) และ prompt cache (prefix ต้องคงที่) · "
          "<b>(3) ความจำข้ามห้องต้องตั้งใจทำ:</b> ห้องใหม่ไม่รู้เรื่องห้องเก่า ทางเลือกคือค้น (session_search, เสีย token ต่อครั้ง) หรือ memory (บท 51, อยู่ใน prompt ทุกครั้ง) · "
          "<b>(4) วัดต้นทุนจากแหล่งเดียว:</b> ใช้ยอดใน state.db เป็นตัวจริง ใบบันทึก stream-json เป็นยอดสะสม ส่วน agent.log ละเอียดทีละรอบ · ระบบจริงควรอ่าน state.db แบบอ่านอย่างเดียวหรือผ่าน <code>hermes sessions export</code> ไม่เขียนเอง · "
          "<b>(5) state.db เป็นของ instance เดียว:</b> ไฟล์ SQLite ไฟล์เดียวต่อ profile ถ้าจะให้หลาย Hermes แชร์บทสนทนา ต้องมีชั้นกลาง (บท 74)")
CHECKLIST = [
    "เล่นภาพเดียวจบครบทุกขั้น และเล่าได้ว่า 1 turn ไปแตะ state.db ตรงไหนบ้าง",
    "คุยครบ 3 turn ในห้อง lab50-demo + ลองอีกแบบ 2 แบบ (ห้องใหม่, session_search)",
    "ได้ตาราง token ต่อ turn ใน results\\tokens.md และผลรวมตรงกับ state.db",
    "ตรวจ log 3 ไฟล์ และเก็บ log ของห้องเป็นไฟล์ใน results",
    "กรอก score.md ครบ (14 ข้อ, ความครบ, นาทีที่แก้เอง, ตาราง token, คำถามท้าย)",
    "บอกได้ว่าทำไม turn ที่มี tool แพงกว่า และทำไมห้องใหม่จำไม่ได้",
]
GOALS = [
    "รู้ว่า session คืออะไร อยู่ในตารางไหนของ state.db และ Hermes ใช้ประวัติของห้องยังไง",
    "ส่อง state.db แบบอ่านอย่างเดียวด้วยสคริปต์ของตัวเอง ก่อน/หลังทุก turn",
    "ทำตาราง token ต่อ turn (input/output/cache) และอธิบายว่าขั้นไหนกินมากเพราะอะไร",
    "ตรวจ log (gateway.log, agent.log, errors.log) และเก็บเป็นไฟล์ผลทดลอง",
    "ให้คะแนนผลทดลองตัวเองด้วย score.md และสรุปปัญหาและอุปสรรคที่เจอ",
]
PREREQ = "บท 13 (bind mount), บท 23-24 (คุยกับ Hermes, log), บท 30 (<code>python3 - &lt; ไฟล์</code>), บท 32 (message JSON และแถวใน state.db), บท 36 (compression), บท 41 (Tool Search), บท 49 (<code>--query-file</code>, stream-json, score.md)"
FILES_MD = ["`hermes_cli/_parser.py:288`, `:290` · `hermes_cli/gateway_chat.py:226` · `agent/session_source.py:21`",
            "`persistence/sqlite/_schema_ddl.py:139`, `:163`, `:210`, `:243`, `:696`",
            "`hermes_state.py:312`, `:420` · `persistence/sqlite/conversation/_store/usage.py:101` · `agent/turn_usage.py:25`, `:280`",
            "`gateway/run_turn_runner.py:1525` · `hermes_cli/stream_json.py:87` · `gateway/run_turn.py:172` · `gateway/run_turn_persistence.py:164`",
            "`tools/session_search_tool.py:980` · `hermes_cli/sessions_cmd.py:338`, `:1426`, `:507` · `agent/insights.py:210`"]
OPEN_Q = ["`hermes sessions export --title lab50-demo --dry-run` ใน cloud ได้ 0 session ทั้งที่มีห้องชื่อนี้ (ยังไม่ยืนยันสาเหตุ อาจเพราะ oneshot ถูกกรอง) บทจึงใช้ `--session-id`",
          "ห้องที่ Workspace เป็น `data` ใน `sessions list --all` ของผู้เรียน: ยังไม่ยืนยันว่ามาจากการรันตอนอยู่ใน /opt/data",
          "ใน cloud มีคำขอไปที่ mock 1 ครั้งที่ไม่มี messages เลย (ระหว่าง turn 2-3) ยังไม่ยืนยันว่าเป็น prompt cache warmer หรืออย่างอื่น และไม่ถูกนับใน api_calls ของห้อง"]
NOTES_TOP = ("> **ยืนยันบน Windows แล้ว** (2026-12-21, claude-opus-5-5, image v0.23.6, score 14/14) · ใบบันทึก ตาราง token และแถวใน state.db เป็นผลจริงจาก Windows · กล่อง sessions stats, insights และ log บางกล่องยังเป็นตัวอย่างจาก cloud (mock แทน Claude) มีป้ายบอก\n"
             "> **เรียก Claude จริง 5 ครั้ง** · ไฟล์ที่สร้างเอง: `hermes-docker\\lab50\\` 2 ไฟล์ + `hermes-data\\lab50\\` 6 ไฟล์ · ผลทดลองทั้งหมดอยู่ใน `hermes-data\\lab50\\results\\`")
MERMAID = """flowchart TD
  P[prompt ใน hermes-data/lab50/*.txt] -->|--query-file| C[hermes chat -c lab50-demo]
  C --> G[gateway]
  G -->|หา/สร้างห้อง| S[(state.db: sessions)]
  S -->|history| G
  G <-->|system + tools + history| A[Claude]
  A -->|tool_use| T[read_file / session_search]
  T -->|FTS5| M[(state.db: messages_fts)]
  G -->|append_message + update_token_counts| DB[(state.db: messages + sessions)]
  G -->|API call #N in/out/cache| L[(logs/agent.log)]
  C -->|stream-json result สะสม| J[(lab50/results/turn*.jsonl)]
  J --> K[tokens.py → tokens.md]
  DB --> K
  K --> Y[score.md]
  L --> Y"""
QUIZ = [
    (2, "ทำไม turn 3 ในห้อง lab50-demo ตอบชื่อรหัส ส้มตำ-42 ได้ แต่ห้องใหม่ตอบไม่ได้",
     ["เพราะ Claude จำผู้ใช้ได้เอง", "เพราะชื่อรหัสอยู่ใน notes.md", "เพราะ Hermes ส่งประวัติทั้งห้อง (แถวใน messages ของ session นั้น) ไปพร้อมทุก turn ห้องใหม่ไม่มีประวัตินี้", "เพราะห้องใหม่ไม่มี tool"],
     "หัวข้อ 2.1 · กล่องที่ 19 และ 23"),
    (1, "บวก <code>tokens.input</code> ของทุกบรรทัด <code>result</code> ใน turn1-3.jsonl แล้วได้มากกว่ายอดใน state.db มาก เพราะอะไร",
     ["mock ผิด", "tokens ใน result เป็นยอดสะสมของ session และ input รวม cache แล้ว ต้องลบกับ turn ก่อน", "state.db ไม่นับ tool", "stream-json นับ output ซ้ำ"],
     "<code>gateway/run_turn_runner.py:1525</code> · tokens.py บรรทัด 27-31"),
    (0, "turn ที่มี tool call 1 ครั้ง ทำไม prompt รวมเกือบ 2 เท่าของ turn ที่ไม่มี tool",
     ["เพราะต้องส่ง prompt ทั้งก้อน (system + tools + ประวัติ) ไปหา Claude อีก 1 รอบพร้อมผลของ tool", "เพราะ tool คิดเงินแยก", "เพราะ read_file อ่านไฟล์ 2 ครั้ง", "เพราะ cache ใช้ไม่ได้ตอนมี tool"],
     "agent.log: API call #2 และ #3 ของ turn 2 (กล่องที่ 32)"),
    (3, "<code>hermes sessions list</code> (ไม่ใส่ --all) ขึ้น <code>No sessions found.</code> ทั้งที่เพิ่งคุยไป เพราะอะไร",
     ["state.db เสีย", "ต้อง restart gateway ก่อน", "session ยังไม่ถูกบันทึก", "งาน --query-file / -q เป็น source oneshot ซึ่งถูกซ่อนจากรายการปกติ"],
     "<code>_AUTOMATED_SOURCES</code> <code>hermes_cli/sessions_cmd.py:338</code>"),
    (1, "ข้อไหนเป็นวิธีที่ปลอดภัยในการอ่าน state.db ขณะ Hermes รันอยู่",
     ["เปิด state.db ด้วย DB Browser บน Windows แล้วแก้ไปพร้อมกัน", "เปิดผ่าน sqlite3 ใน container ด้วย <code>mode=ro</code> หรือใช้ <code>hermes sessions export</code>", "หยุด WSL แล้วแก้ไฟล์ตรง ๆ", "ลบไฟล์ .lock ก่อนเปิด"],
     "กล่องที่ 4 และ 9 (mode=ro)"),
]
LEARN = [
    ("เรื่องที่จะเข้าใจ", [
        "session คือห้องสนทนา 1 แถวใน state.db และ Hermes \"จำ\" ได้เพราะส่งประวัติทั้งห้องไปทุก turn",
        "ตารางหลักใน state.db (sessions, messages, session_model_usage, messages_fts) และทำไมบน Docker Desktop ไม่มีไฟล์ -wal / -shm",
        "token 4 ชนิด (input, output, cache_read, cache_write) และ 4 ที่ที่ Hermes จดไว้ ซึ่งนับไม่เหมือนกัน",
        "ทำไม turn ที่มี tool แพงกว่า และทำไมห้องใหม่จำห้องเก่าไม่ได้ (เว้นแต่ค้นด้วย session_search)",
    ]),
    ("สิ่งที่จะลงมือทำเป็น", [
        "ตั้งชื่อ session และกลับมาคุยห้องเดิมด้วย <code>-c ชื่อ --create-if-missing</code>",
        "เขียนสคริปต์อ่าน state.db แบบอ่านอย่างเดียว และทำตาราง token ต่อ turn ที่ตรงกับยอดของ Hermes",
        "ใช้ <code>hermes sessions stats / list --all / export</code> และ <code>hermes insights</code>",
        "เก็บ log เป็นไฟล์ผลทดลอง และให้คะแนนตัวเองด้วย score.md",
    ]),
]
OUTCOMES = [
    ("ขั้น 10, 16, 19: 1 turn = +2 แถวใน messages (มี tool = +4) และยอด token ถูกบวกในแถว sessions ทันที",
     "อ่านต้นทุนและประวัติของงานใดก็ได้จาก session id เดียว ใช้รายงานค่าใช้จ่ายต่องานได้"),
    ("ขั้น 21, 26: turn ที่มี tool กิน prompt ราว 2 เท่า และ turn ค้น session เก่ากินมากที่สุด",
     "ออกแบบ prompt/งานให้ใช้ tool น้อยรอบ และรู้ว่าตรงไหนควรลดก่อนเมื่อค่าใช้จ่ายสูง"),
    ("🔀 ขั้น 23 เทียบขั้น 18: ห้องใหม่ตอบว่าไม่ทราบ และ prompt เล็กกว่า",
     "รู้ว่าความจำของ session ไม่ข้ามห้อง ต้องเลือกระหว่างคุยห้องเดิม (แพงขึ้นเรื่อย ๆ) กับเปิดห้องใหม่ (จำไม่ได้)"),
    ("🔀 ขั้น 25 เทียบขั้น 23: session_search ค้นห้องเก่าเจอแต่เรียก Claude 3 รอบ",
     "ใช้ค้นข้อมูลย้อนหลังได้โดยไม่ต้องแบกประวัติทั้งหมด แต่ต้องจ่าย token ทุกครั้งที่ค้น · ถ้าต้องรู้ทุกครั้งให้ใช้ memory (บท 51)"),
]

_PROB = [
    ("อ่านคำตอบในไฟล์ .jsonl ยาก ตรวจกับดักไม่สะดวก", "Windows", "stream-json แตกคำตอบเป็นบรรทัด <code>text</code> ทีละไม่กี่ตัวอักษร (<code>on_text_delta()</code> <code>hermes_cli/stream_json.py:58</code>) ส่วนคำตอบเต็มอยู่ในบรรทัด <code>result</code> ยาว ๆ ที่มี tokens ปน", "เพิ่ม <code>answer.py</code> (กล่องที่ 27-28) พิมพ์ <code>result.text</code> ของทุกไฟล์ให้อ่านง่าย ไม่เรียก Claude ซ้ำ · บท 51-52 ใช้ไฟล์เดียวกัน"),
    ("turn 1 Claude เรียก tool <code>memory</code> บันทึก ส้มตำ-42 ลง MEMORY.md เอง", "Windows", "prompt บอกว่า \"จำไว้นะ\" Claude จริงเลยใช้ memory (บท 51) ทั้งที่บทต้องการให้อยู่ในประวัติแชตเท่านั้น · msg ของห้องจึงเป็น 10 ไม่ใช่ 8 และ api_calls = 5", "ก่อนกล่อง 🔀 ห้องใหม่ ต้องลบบรรทัดนั้นออกจาก MEMORY.md (กล่องที่ 22) ไม่งั้นห้องใหม่ก็ตอบได้จาก memory และกับดัก S4 วัดอะไรไม่ได้"),
    ("ไม่มีไฟล์ <code>state.db-wal</code> / <code>-shm</code> อย่างที่บทเขียนไว้", "Windows", "hermes-data เป็น bind mount ข้าม VM (virtiofs/9p) Hermes ปฏิเสธ WAL เพราะทำข้อมูลเสียแบบเงียบ ๆ และใช้ <code>journal_mode=delete</code> (<code>sqlite_support.py:423-431</code>) · cloud รันบน Linux ตรง ๆ จึงเห็น WAL", "แก้บทให้ใช้ผลจริงของ Windows · ข้อดี: copy state.db ไฟล์เดียวตอน Hermes ไม่ได้เขียนอยู่ก็ครบ"),
    ("<code>sessions list --all</code> ไม่มีคอลัมน์ Src", "Windows", "ตารางเปลี่ยนรูปตามข้อมูล: ถ้ามีห้องที่ตั้ง title ไว้ (เช่นจากบทก่อน ๆ) จะใช้หัว Title / Workspace / Last Active / ID ไม่มี Src (<code>hermes_cli/sessions_cmd.py:395-404</code>) · cloud ไม่มีห้องที่มี title จึงเห็น Src", "ดู source ด้วย <code>sessions.py</code> (คอลัมน์ source)"),
    ("กล่อง export ใช้เลข session ของ cloud (<code>local-daa08f18</code>) แล้วขึ้น <code>No session</code>", "Windows", "บทเขียนเลขตัวอย่างไว้ตรง ๆ ในคำสั่ง", "บทบอกให้ copy เลขของตัวเองจากกล่องที่ 16 ก่อน · รับแค่ prefix ได้ (<code>resolve_session_id()</code> <code>hermes_state.py:394</code>)"),
    ("ห้องใหม่ (กล่องที่ 23) เรียก <code>search_files</code> ค้น /opt/hermes ก่อนตอบว่าไม่ทราบ", "Windows", "Claude จริงพยายามหาคำตอบเองก่อน ผลค้นยาว 21 แถว ทำให้ prompt ของห้องใหม่ (32,428) ใหญ่กว่า turn 3 ของห้องเดิม (16,196)", "ยังผ่าน S4 (ไม่เดา) · ถ้าอยากวัดต้นทุนขั้นต่ำจริง ให้เพิ่มใน prompt ว่า \"ห้ามใช้ tool\""),
    ("กล่องที่ 25 Claude เดาชื่อ tool (<code>chat_history_lookup</code>) ก่อนเจอ <code>session_search</code>", "Windows", "session_search ซ่อนหลัง Tool Search (บท 41) Claude ลอง <code>tool_describe</code> ชื่อที่เดาไว้ก่อน แล้วค่อย <code>tool_search</code> → <code>tool_describe session_search</code> → เรียก <code>session_search</code> 2 ครั้งพร้อมกัน", "5 รอบ = turn ที่แพงที่สุดของบท (85,083) · ระบุชื่อ tool ใน prompt จะถูกลง"),
    ("notes.md มี <code>\\r\\n</code> ในผลของ read_file", "Windows", "VS Code บน Windows บันทึกไฟล์แบบ CRLF (บท 04)", "ไม่กระทบผล · ถ้าไม่อยากเห็นให้กด CRLF ที่มุมขวาล่างของ VS Code เปลี่ยนเป็น LF"),
    ("ห้องเก่าใน sessions.py มี end_reason <code>ws_orphan_reap</code>", "Windows", "viewer คนสุดท้ายหายไปโดยไม่ปิดห้อง (หน้าต่างถูกปิด/การเชื่อมต่อหลุด) gateway จึงปิดห้องให้เอง ห้องยัง resume ได้ (<code>ORPHAN_REASONS</code> <code>gateway/session_viewer_close.py:46-48</code>)", "ปกติ ไม่ใช่ error"),
    ("บรรทัด <code>⚠ install out of sync (pnpm…)</code> ทุกคำสั่ง hermes", "Windows", "คำเตือนของ image ว่าส่วน dashboard ไม่ตรงรุ่น (บท 18)", "ข้ามได้ ไม่กระทบ sessions / state.db"),
    ("บวก tokens จากทุกบรรทัด result แล้วได้มากกว่า state.db หลายเท่า", "cloud + Windows", "tokens ใน <code>result</code> เป็น<b>ยอดสะสม</b>ของ session (<code>gateway/run_turn_runner.py:1525</code>) และ <code>input</code> = prompt ทั้งก้อนรวม cache · เช่น turn 2 บน Windows result บอก input 62,509 แต่ของ turn นั้นจริง ๆ คือ 31,713", "tokens.py ลบกับ turn ก่อนของห้องเดียวกัน · ผลรวมตรงกับ state.db ทุกช่อง (ใหม่ 16, cache_read 62,497, cache_write 16,192, output 446)"),
    ("<code>hermes sessions list</code> ขึ้น <code>No sessions found.</code>", "cloud", "งาน <code>--query-file</code> เป็น source <code>oneshot</code> ที่ถูกซ่อน (<code>hermes_cli/sessions_cmd.py:338</code>)", "ใช้ <code>--all</code>"),
    ("<code>sessions export --title lab50-demo --dry-run</code> ได้ 0 session", "cloud", "ยังไม่ยืนยัน (คาดว่าตัวกรองชื่อไปรวมกับการซ่อน oneshot)", "ใช้ <code>--session-id</code> + 14 ตัวแรกของเลข session (รับ prefix ได้)"),
    ("ตั้ง provider ใหม่แล้ว <code>model.base_url</code> หาย (เฉพาะตอนต่อ mock ใน cloud)", "cloud", "<code>hermes config set model.provider</code> ล้าง base_url ที่เป็นของ provider เดิม", "ตั้ง base_url หลังตั้ง provider · ผู้เรียนที่ใช้ Anthropic ตรงไม่เจอ"),
    ("ยอดสะสมใน result อาจเริ่ม 0 ใหม่กลางห้อง", "ข้อควรระวัง", "นับใน agent ที่ gateway เก็บไว้ (<code>session_prompt_tokens</code> เริ่ม 0 ตอนสร้าง agent <code>agent/agent_init.py:2004</code>) ไม่ได้โหลดจาก state.db", "ทำทุก turn ต่อเนื่องโดยไม่ restart container · ถ้า restart ให้เชื่อยอดใน state.db"),
    ("ข้อจำกัดของ Hermes: ไม่มีตาราง token ต่อ turn", "ข้อจำกัด", "state.db เก็บยอดสะสมต่อห้อง (และต่อโมเดล) · ละเอียดสุดคือบรรทัด <code>API call #N</code> ใน agent.log", "ต้องทำตารางเอง (tokens.py) หรือ grep agent.log"),
]
_TOKTAB = [
    ("turn4-search (ห้องใหม่ ค้น session เก่า)", "85,083", "76,878", "เรียก Claude 5 รอบ: tool_describe (เดาชื่อผิด) → tool_search → tool_describe → session_search ×2 → ตอบ · ทุกรอบส่ง prompt ทั้งก้อน + ผลค้นยาว ๆ"),
    ("turn3-new (ห้องใหม่)", "32,428", "15,244", "2 รอบ เพราะ Claude เรียก search_files ค้น /opt/hermes ก่อนตอบว่าไม่ทราบ · cache_write สูง (17,178) เพราะผลค้นเป็นของใหม่"),
    ("turn2 (อ่าน notes.md)", "31,713", "31,220", "read_file 1 ครั้ง = 2 รอบ · 98% อ่านจาก cache เพราะ prefix เหมือน turn 1"),
    ("turn1 (เปิดห้อง + memory)", "30,796", "15,248", "2 รอบ เพราะ Claude เรียก memory · cache_write 15,542 = เขียน system prompt + schema ลง cache ครั้งแรกของห้อง"),
    ("turn3 (ถามในห้องเดิม)", "16,196", "16,029", "1 รอบ ไม่มี tool = ต้นทุนขั้นต่ำของ 1 turn (~16,000 token ส่วนใหญ่คือ system prompt + schema ของ tool)"),
]
_MORE = [
    ("คุยห้องเดียวยาว 15-20 turn", "ดูว่า prompt ต่อ turn โตยังไง และเมื่อไรการบีบอัด (บท 36) ทำงาน · <code>parent_session_id</code> เปลี่ยนไหม", "tokens.py + บรรทัด compression ใน agent.log"),
    ("เว้น 6-10 นาทีก่อน turn ถัดไป", "prompt cache ของ Anthropic หมดอายุ ~5 นาที: cache_read ควรตกเป็น 0 แล้ว cache_write สูงขึ้น", "เทียบแถว tokens.md 2 แถว"),
    ("เปลี่ยนโมเดลกลางห้อง (<code>-m</code>)", "ตาราง <code>session_model_usage</code> แยกแถวตามโมเดล และ cache เริ่มใหม่", "sessions.py เพิ่ม SELECT session_model_usage"),
    ("ปิด toolset ที่ไม่ใช้ (<code>-t file</code>)", "schema ของ tool น้อยลง = prompt ขั้นต่ำต่อ turn ลดลงเท่าไร", "เทียบ turn1 กับ turn1 ที่ปิด tool"),
    ("<code>hermes sessions prune --dry-run</code> และ <code>sessions optimize</code>", "รู้ว่าจะลบห้องเก่า/คืนพื้นที่ state.db แบบปลอดภัยยังไง", "ขนาด state.db ก่อน/หลัง (ใช้ --dry-run ก่อนเสมอ)"),
    ("<code>hermes sessions browse</code> หรือ dashboard (บท 25)", "ห้องเดียวกันเมื่อดูผ่าน UI แสดงอะไรต่างจากสคริปต์", "จับคู่ด้วย session id"),
]
AFTER = [
    ("tokens", "6.1 ผลการใช้ token: ขั้นไหนกินมาก เพราะอะไร",
     '    <p>ตัวเลขจริงจาก <code>results\\tokens.md</code> บน Windows (claude-opus-5-5, 2026-12-21) รวม 5 turn = <b>196,216 token</b> (ใหม่ 34, cache_read 154,619, cache_write 41,563, output 1,683) · ของคุณจะต่างเล็กน้อยตามว่า Claude เรียก tool อะไร ให้คัดตัวเลขจริงลงส่วน ง ของ score.md · คำสั่งดู token มี 4 ทาง: <code>tokens.py</code> (ต่อ turn), <code>sessions.py</code> (ยอดต่อห้อง), <code>findstr /c:"API call #" ...agent.log</code> (ต่อรอบ), <code>hermes insights</code> (รายวัน)</p>\n'
     '    <div class="table-wrap"><table class="shape"><tr><th>turn (เรียงจากแพงไปถูก)</th><th>prompt รวม</th><th>cache_read</th><th>เพราะอะไร</th></tr>\n'
     + "\n".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in _TOKTAB) + "</table></div>\n"
     '    <p><b>สรุป:</b> ต้นทุนขั้นต่ำของ 1 turn ≈ system prompt + schema ของ tool (~16,000 token บน Windows) · ทุก tool call เพิ่มอีก 1 รอบของก้อนนี้ · <b>token \"ใหม่\" ทั้งบทมีแค่ 34</b> ที่เหลือมาจาก cache ทั้งหมด: cache ทำให้ส่วนที่ซ้ำถูกลงมาก แต่ไม่ได้ทำให้ prompt เล็กลง · turn ที่ Claude ต้องค้นหา tool เองแพงที่สุด · '
     'ไฟล์ผลทดลองที่เก็บไว้: <code>turn1/2/3.jsonl</code>, <code>turn3-new.jsonl</code>, <code>turn4-search.jsonl</code>, <code>tokens.md</code>, <code>lab50-demo.export.jsonl</code>, <code>agent-lab50-demo.log</code>, <code>gateway-response.log</code>, <code>score.md</code></p>'),
    ("problems", "6.2 ปัญหาและอุปสรรคที่เจอ",
     '    <p>ปัญหาที่เจอจริงตอนทดลอง ทั้งใน cloud และบน Windows ของผู้เรียน (2026-12-21, claude-opus-5-5, ได้ 14/14 ใน score.md) และข้อจำกัดของ Hermes ที่พบ · ใช้เขียนบันทึกฝึกงานได้</p>\n'
     '    <div class="table-wrap"><table class="shape"><tr><th>ปัญหา</th><th>เจอที่</th><th>สาเหตุ</th><th>วิธีแก้ / ข้อสรุป</th></tr>\n'
     + "\n".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in _PROB) + "</table></div>"),
    ("more", "6.3 การทดลองเพิ่มที่น่าทำ (ถ้ามีเวลา)",
     '    <div class="table-wrap"><table class="shape"><tr><th>ลองอะไร</th><th>จะได้เห็นอะไร</th><th>วัดด้วย</th></tr>\n'
     + "\n".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in _MORE) + "</table></div>"),
]

_OUT_PLAIN = {}
for _b in B:
    if _b["clip"]:
        assert _b.get("out_plain") and _b.get("gist") and _b.get("read"), _b["title"]

for _b in B:
    _b["win"] = True
TESTED = "2026-12-21, claude-opus-5-5, score 14/14"
