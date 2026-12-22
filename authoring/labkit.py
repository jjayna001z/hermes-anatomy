# labkit.py: ตัวช่วยร่วมของบท 53 ขึ้นไป (ยกจาก data52.py) ใช้: K = Lab("53", results_nodes...) ใน dataNN.py
import json, os, re
from common import *  # noqa

_HERE = os.path.dirname(os.path.abspath(__file__))
_SID = re.compile(r"local-([0-9a-f]{8})[0-9a-f]{56}")
UNT = "ยังไม่ได้ทดสอบบน Windows"
CLOUD = "ผลจริงจาก cloud"
UP = " Container hermes-learn-hermes-1 Running"
HEX = "docker compose exec -T hermes hermes "
PYX = "docker compose exec -T -u hermes hermes python3 -"
NOCH = "ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน"
LOGNOTE = "เวลาใน log เป็นเวลาของ container (UTC ช้ากว่าเวลาไทย 7 ชั่วโมง บท 49) · ของคุณมีบรรทัดเก่าจากบทก่อน ๆ อยู่ด้านบน ให้ดูบรรทัดท้าย ๆ"

CLAUDE = n("claude", "Claude (Anthropic API)", "external")
GWA = n("gw", "gateway (agent loop ใน container)", "container")
PYH = n("pyh", "python3 ใน container (user hermes)", "container")
DB = n("db", r"hermes-data\state.db", "volume")
AGLOG = n("aglog", r"hermes-data\logs\agent.log", "volume")
ERRLOG = n("errlog", r"hermes-data\logs\errors.log", "volume")


def cref(p, l, exp, t=None):
    return f'<a class="code-ref" data-path="{p}" data-line="{l}" data-expect="{exp}">{t or (p + ":" + str(l))}</a>'


def table(head, rows):
    return ('    <div class="table-wrap"><table class="shape"><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>\n"
            + "\n".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table></div>")


class Lab:
    def __init__(self, nn, date):
        self.nn, self.date = nn, date
        self.dir = DD + rf"\lab{nn}"
        self.res = self.dir + r"\results"
        self.resn = n("resn", rf"hermes-data\lab{nn}\results\ (ผลทดลอง)", "volume")
        self.mock = f"(ผลจริงจาก cloud กับ image v0.23.6 · cloud ไม่มี API key จริง จึงชี้ Hermes ไปที่ mock server: ไฟล์, สถานะ และ log เป็นของจริง แต่คำตอบและ<b>ตัวเลข token เป็นของ mock</b>)"

    # ---------- อ่านผลทดลอง ----------
    def raw(self, f):
        return open(os.path.join(_HERE, f"lab{self.nn}", f), encoding="utf-8").read()

    def out(self, f, width=0):
        ls = [_SID.sub(r"local-\1…", l.rstrip()) for l in self.raw(f).strip("\n").split("\n") if "install out of sync" not in l]
        return "\n".join(l if not width or len(l) <= width else l[:width - 1] + "…" for l in ls)

    def jsonl(self, f, width=260):
        o = []
        for l in self.raw(f).strip().split("\n"):
            res = '"type": "result"' in l
            l = _SID.sub(r"local-\1…", l)
            o.append(l if res or len(l) <= width else l[:width - 1] + "…")
        return "\n".join(o)

    # ---------- กล่องคำสั่ง ----------
    def box(self, title, purpose, cmd, plain, explain, note, code, errors, nodes, steps, clip=False, cwd=H, **kw):
        return dict(title=title, sh="cmd", cwd=cwd, purpose=purpose, cmd=cmd, plain=plain, explain=explain, note=note, code=code,
                    errors=errors, clip=clip, flow=F(nodes, steps), **kw)

    def hermes(self, title, purpose, sub, plain, explain, code, errors, node, label, detail, note="", clip=True, extra=None, **kw):
        """docker compose exec -T hermes hermes <sub> · node = ไฟล์/ส่วนที่คำสั่งนี้แตะ"""
        cmd = HEX + sub
        nodes = [CMD, CLI, ENG, SHIM, HC, node] + [x for x in (extra or {}).get("nodes", [])]
        steps = [("cmd", "cli", "พิมพ์คำสั่ง", "", "คำสั่ง", cmd),
                 ("cli", "eng", "exec เข้า container ที่รันอยู่", "", "API", "POST /containers/hermes-learn-hermes-1/exec"),
                 ("eng", "shim", "เริ่มเป็น root แล้วสลับเป็น user hermes", "<code>docker/hermes-exec-shim.sh:87</code> (บท 22)", "process", "uid=10000 hermes " + sub),
                 ("shim", "hc", "เริ่ม hermes CLI", "", "process", "hermes " + sub),
                 ("hc", node["id"], label, detail, "ข้อมูล", sub)] + (extra or {}).get("steps", []) + [
                 (((extra or {}).get("last") or "hc"), "cmd", "ผลขึ้นจอ", "stdout ของ exec ไหลกลับมาที่ CMD", "ผลจริงจาก cloud", code)]
        return self.box(title, purpose, cmd, plain, EXEC_EXPLAIN + " · " + explain, f"{CLOUD} · " + (note + " · " if note else "") + UNT, code, errors, nodes, steps, clip, **kw)

    def script(self, title, purpose, path, args, plain, explain, code, errors, reads, note="", clip=True, **kw):
        """ส่งสคริปต์บน Windows เข้า python3 ใน container ทาง stdin · reads = [(node, label, detail, payload)]"""
        cmd = PYX + (" " + args if args else "") + " < " + path
        fn = n("fs1", path, "host")
        steps = [("cmd", "fs1", "CMD ส่งไฟล์เข้า stdin (<)", "<code>&lt;</code> เป็นของ CMD (บท 30)", "stdin", path),
                 ("fs1", "cli", "compose รับ stdin (-T)", "<code>-T</code> = ไม่ขอ TTY จึงส่ง stdin ผ่านได้", "คำสั่ง", cmd.split(" < ")[0]),
                 ("cli", "pyh", "exec เป็น user hermes (-u hermes)", "<code>python3 -</code> = อ่านโปรแกรมจาก stdin", "process", "uid=10000 python3 -" + (" " + args if args else ""))]
        steps += [("pyh", nd["id"], lab, det, "ข้อมูล", pay) for nd, lab, det, pay in reads]
        steps.append(("pyh", "cmd", "ผลขึ้นจอ", "", "ผลจริงจาก cloud", code))
        return self.box(title, purpose, cmd, plain, explain, f"{CLOUD} · " + (note + " · " if note else "") + UNT, code, errors,
                        [CMD, fn, CLI, PYH] + [r[0] for r in reads], steps, clip, **kw)

    def win(self, title, purpose, cmd, plain, explain, code, errors, node, label, detail="", note="", clip=False, **kw):
        """คำสั่งของ Windows ล้วน ๆ (dir, type, findstr, mkdir, xcopy)"""
        return self.box(title, purpose, cmd, plain, explain, (note + " · " if note else "") + UNT, code, errors, [CMD, WIN, node],
                        [("cmd", "win", "CMD เรียกโปรแกรมของ Windows", "", "คำสั่ง", cmd), ("win", node["id"], label, detail, "ผล", code[:1500])], clip, **kw)

    def mkdir(self, path, purpose, why):
        return self.win(f"สร้างโฟลเดอร์ {path.split(chr(92))[-1] if 'results' not in path else 'ผลทดลอง results'}", purpose, f"mkdir {path}", f"สร้างโฟลเดอร์ {path}",
                        f"`mkdir` = สร้างโฟลเดอร์ (บท 01) รวมโฟลเดอร์แม่ที่ยังไม่มี · {why} · เปลี่ยนอะไร: มีโฟลเดอร์ใหม่", "(ไม่มีข้อความ = สำเร็จ)",
                        ["`A subdirectory or file ... already exists.` = มีอยู่แล้ว ทำต่อได้", f"undo: `rmdir {path}` (ลบได้เฉพาะตอนว่าง)"],
                        n("dirn", path, "volume" if "hermes-data" in path else "host"), "สร้างโฟลเดอร์")

    def code(self, title, path, content, purpose, plain, plain_code, lines=None, lang="text", ver="v1", diff=None, diffnote=None, extra="", errors=None):
        rel = path.replace(DD + "\\", "")
        inctr = path.startswith(DD)
        ctr = "/opt/data/" + rel.replace("\\", "/") if inctr else "(ไม่อยู่ใน container ส่งเข้าไปทาง stdin)"
        fn = n("file", path, "volume" if inctr else "host")
        b = self.box(title, purpose, f"code {path}", plain,
                     f"`code` = เปิด VS Code (บท 03) · วางเนื้อหาทั้งไฟล์ด้านล่างแล้วกด Ctrl+S · path ใน container: `{ctr}`" + (" (bind mount บท 13 ไฟล์เดียวกัน)" if inctr else "")
                     + (" · " + extra if extra else "") + f" · เปลี่ยนอะไร: {'แก้ไฟล์' if diff else 'มีไฟล์ใหม่'} `{rel}`",
                     "VS Code เปิดแท็บของไฟล์นี้ " + ("มีเนื้อหาเดิมอยู่ ให้แก้เฉพาะส่วนที่ไฮไลต์หรือวางทับทั้งไฟล์" if diff else "ถ้ายังไม่มีไฟล์จะเป็นแท็บว่าง") + " หลัง Save ชื่อแท็บไม่มีจุดกลม",
                     "(ไม่มีข้อความใน CMD)",
                     ["`'code' is not recognized` = เปิด CMD ใหม่ (บท 03)", "ภาษาไทยเป็นตัวแปลก = มุมขวาล่างของ VS Code ต้องเป็น `UTF-8` ถ้าไม่ใช่ คลิกแล้วเลือก Save with Encoding → UTF-8"] + (errors or [])
                     + ["undo: กด Ctrl+Z ใน VS Code แล้ว Save" if diff else f"undo: `del {path}`"],
                     [CMD, CODE, fn], [("cmd", "code", "สั่งเปิดไฟล์", "", "คำสั่ง", f"code {path}"),
                                       ("code", "file", "คุณวางเนื้อหาแล้ว Save", "VS Code เขียนไฟล์ลง D: ตรง ๆ" + (f" · Hermes ใน container เห็นไฟล์เดียวกันที่ <code>{ctr}</code> ทันที" if inctr else ""), "ไฟล์", f"{rel} ({len(content.splitlines())} บรรทัด)")])
        b.update(file=True, file_path=path, file_ver=ver, content=content, lang=lang, code_plain=plain_code, lines=lines)
        if diff:
            b.update(diff=diff, diffnote=diffnote)
        return b

    def chat(self, title, purpose, prompt, content, outfile, plain, explain, code, errors, mid, flags="", note="", **kw):
        """คุยแบบ oneshot เก็บใบบันทึกลง results · mid = ขั้นย่อยระหว่าง gateway กับ Claude"""
        cmd = f"{HEX}chat {flags + ' ' if flags else ''}--query-file /opt/data/lab{self.nn}/{prompt} --format stream-json > {self.res}\\{outfile}"
        nodes, steps = [CMD, CLI, HC, n("lab", rf"hermes-data\lab{self.nn}\{prompt}", "volume"), GWA, CLAUDE], [
            ("cmd", "cli", "พิมพ์คำสั่ง", "<code>&gt;</code> ท้ายคำสั่งเป็นของ CMD: เก็บ stdout ลงไฟล์บน D:", "คำสั่ง", cmd),
            ("cli", "hc", "exec เข้า container (-T ไม่ขอ TTY)", "ผ่าน Docker Engine และ shim ของ Hermes เหมือนทุกคำสั่ง (บท 22)", "process", "uid=10000 hermes chat ..."),
            ("hc", "lab", "อ่าน prompt จากไฟล์ (--query-file)", "<code>hermes_cli/main_query_file.py:9</code> (บท 49)", "prompt", content.strip()),
            ("hc", "gw", "ส่งงานให้ gateway (ห้องใหม่)", "source = <code>oneshot</code> (บท 50)", "ข้อความ", content.strip().split("\n")[0]),
            ("gw", "claude", "ส่ง system prompt + รายการ tool + ข้อความ", "", "request", "POST /v1/messages {system, tools, messages}")]
        for nd, *st in mid:
            if nd and nd["id"] not in [x["id"] for x in nodes]:
                nodes.append(nd)
            steps.append(tuple(st))
        nodes.append(self.resn)
        steps.append(("hc", "resn", "ใบบันทึกลงไฟล์", "<code>emit_result()</code> <code>hermes_cli/stream_json.py:87</code> (บท 49-50)", "บรรทัด result (mock)", [l for l in code.split("\n") if '"type": "result"' in l][0]))
        return self.box(title, purpose, cmd, plain, explain, f"บนจอมีแค่บรรทัด `Session: ...` ส่วนข้างล่างคือเนื้อในไฟล์ `{outfile}` (ตัดบรรทัดยาว) · {self.mock} · " + (note + " · " if note else "") + UNT,
                        code, errors, nodes, steps, True, **kw)

    def answers(self, title, purpose, pick, files, code, look, read, gist, errors=(), pick_note="", **kw):
        """อ่านคำตอบจาก results\\*.jsonl ด้วย lab50\\answer.py (ไม่เรียก Claude ซ้ำ) · pick = ส่วนของชื่อไฟล์ที่อยากดู (ว่าง = ทุกไฟล์) · look = จุดที่ต้องตรวจ"""
        args = f"lab{self.nn}" + (f" {pick}" if pick else "")
        jl = n("jl", rf"hermes-data\lab{self.nn}\results\{files}", "volume")
        ansn = n("ansn", rf"hermes-data\lab{self.nn}\results\answers.md", "volume")
        return self.script(title, purpose, r"lab50\answer.py", args, "อ่านไฟล์ .jsonl ที่มีอยู่แล้ว แล้วพิมพ์คำตอบของ Claude เป็นข้อความ",
                           "ใช้สคริปต์ `lab50\\answer.py` ซ้ำ (**สร้างไว้ในบท 50 กล่องที่ 27** เป็นกล่องที่เพิ่มทีหลัง ถ้ายังไม่มีไฟล์ให้สร้างก่อน) · "
                           f"`lab{self.nn}` = โฟลเดอร์ผลที่จะอ่าน" + (f" · `{pick}` = เอาเฉพาะไฟล์ที่ชื่อมี `{pick}` {pick_note}" if pick else "")
                           + " · ไม่เรียก Claude · เปลี่ยนอะไร: เขียน `results\\answers.md` ทับทุกครั้ง", code,
                           list(errors) + ["`The system cannot find the file specified.` = ยังไม่มี `lab50\\answer.py` ให้สร้างตามบท 50 กล่องที่ 27",
                                           "มีแค่บรรทัดหัวข้อ = ไม่มีไฟล์ .jsonl ที่ชื่อตรง หรือพิมพ์ชื่อ lab ผิด", "`ไม่มีบรรทัด result (งานไม่จบ)` = แชตนั้นหยุดกลางทาง ให้รันกล่องแชตนั้นใหม่",
                                           f"undo: `del {self.res}\\answers.md`"],
                           [(jl, "อ่านใบบันทึก หยิบบรรทัด tool_use และ result", "เขียนไว้โดย <code>emit_result()</code> <code>hermes_cli/stream_json.py:87</code>", '{"type": "result", "text": "...", "exit_code": 0}'),
                            (ansn, "เก็บคำตอบเป็นไฟล์", "", "answers.md")],
                           note="ตัวอย่างคำตอบแบบอ่านง่าย (<b>เป็นคำตอบของ mock</b> ถ้อยคำของ Claude จริงจะต่าง)", gist=gist,
                           out_plain=["`=== ชื่อไฟล์ ===` = 1 แชต เรียงตามเวลาที่เขียนไฟล์", "`exit_code: 0` = งานจบปกติ · `tool ที่ใช้: -` = ไม่ได้ใช้ tool", "ใต้ `คำตอบ:` = `result.text` คำตอบเต็มของ Claude"] + look, read=read, **kw)

    def short(self, title, purpose, inner, plain, explain, code, errors, node, label, detail, **kw):
        """เรียกดูเท่าที่จำเป็น: รัน inner (คำสั่ง | grep/tail) ด้วย sh ใน container ให้ขึ้นจอแค่บรรทัดที่ต้องตรวจ"""
        cmd = f'docker compose exec -T hermes sh -c "{inner}"'
        shn = n("shn", "sh ใน container (กรองผล)", "container")
        return self.box(title, purpose, cmd, plain,
                        "`sh -c \"...\"` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงส่งต่อให้ container) · " + explain,
                        f"{CLOUD} · {UNT}", code, errors, [CMD, CLI, shn, node],
                        [("cmd", "cli", "พิมพ์คำสั่ง", "", "คำสั่ง", cmd), ("cli", "shn", "exec เข้า container (-T)", "", "process", f"sh -c \"{inner}\""),
                         ("shn", node["id"], label, detail, "ข้อมูล", inner.split(" | ")[0]), ("shn", "cmd", "ส่งกลับเฉพาะบรรทัดที่กรองแล้ว", "", "ผลจริงจาก cloud", code)], True, **kw)

    # ---------- กล่องที่ทุกบทใช้เหมือนกัน ----------
    def start(self):
        return [self.box("เข้าโฟลเดอร์ hermes-docker", "ทุกกล่องในบทนี้รันที่โฟลเดอร์นี้ (Hermes ตัวจริงของคุณ)", r"cd /d D:\hermes-learn\hermes-docker", "ย้ายหน้าต่าง CMD ไปอยู่ที่โฟลเดอร์ hermes-docker",
                         "`cd /d` = เปลี่ยนโฟลเดอร์และไดรฟ์ (บท 01) · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้", "prompt เปลี่ยนเป็น", H + ">", ["`The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ (บท 20)"],
                         [CMD, FS], [("cmd", "fs", "เปลี่ยนโฟลเดอร์ปัจจุบัน", "", "prompt", H + ">")], cwd="ที่ไหนก็ได้"),
                self.box("ให้ CMD แสดง UTF-8", "ภาษาไทยในผลลัพธ์แสดงถูก", "chcp 65001", "สลับหน้าต่างนี้ให้แสดงตัวอักษรแบบ UTF-8", "บท 23 · เปลี่ยนอะไร: การแสดงผลของหน้าต่างนี้", "",
                         "Active code page: 65001", ["undo: ปิดหน้าต่าง"], [CMD], [("cmd", "cmd", "เปลี่ยน code page", "เคยอธิบายแล้วในบท 23", "ผล", "Active code page: 65001")]),
                self.box("ให้ Hermes ตัวจริงรันอยู่", "ทุกการทดลองในบทนี้ใช้ gateway ใน container ที่รันอยู่", "docker compose up -d", "เปิด Hermes ถ้ายังไม่ได้เปิด (ถ้าเปิดอยู่แล้วจะไม่เปลี่ยนอะไร)",
                         "บท 11 · เปลี่ยนอะไร: ถ้าหยุดอยู่ container จะเริ่ม", "`Running` หรือ `Started`", UP, ["`error during connect` = เปิด Docker Desktop ก่อน (บท 07)"],
                         [CMD, CLI, ENG], [("cmd", "cli", "สั่ง up", "", "คำสั่ง", "docker compose up -d"), ("cli", "eng", "ตรงกับ compose.yaml อยู่แล้ว", "", "ผลจริง", UP)])]

    def finish(self, score, points, read):
        """score.md + diff.md + แปะกลับ + กลับ repo"""
        diffmd = (f"# ผลที่ต่างจากบท {self.nn}\n\nวันที่: ____ · โมเดล: ____\n\n"
                  "(ไม่ต้องจดความต่างของเลข token, เลข id, เวลา และถ้อยคำของ Claude ที่ความหมายเหมือนเดิม)\n\n"
                  "ไม่มีกล่องที่ต่าง\n\n<!-- ถ้ามี ให้ลบบรรทัดบน แล้วคัดแบบนี้ 1 ชุดต่อ 1 กล่อง\n"
                  "## กล่องที่ __: ชื่อกล่อง\n- บทบอกว่า:\n- ผลจริง (เฉพาะบรรทัดที่ต่าง):\n- ข้อสังเกต:\n-->\n")
        three = f"type {self.res}\\diff.md {self.res}\\tokens.md {self.res}\\score.md"
        head = "\n".join(score.split("\n")[:12]) + "\n..."
        return [
            self.code("วางแบบให้คะแนน score.md", self.res + r"\score.md", score, "ให้คะแนนผลทดลองของตัวเองด้วยเฉลยที่เขียนไว้ก่อน (แบบบท 49-52)", "เปิดไฟล์ใหม่ score.md เพื่อวางแบบให้คะแนน แล้วติ๊ก/กรอกตามผลจริงของคุณ", points, lang="markdown"),
            self.code("วางใบสรุปความต่าง diff.md", self.res + r"\diff.md", diffmd, "จดเฉพาะกล่องที่ผลของคุณต่างจากบท แทนการแปะ log ยาว ๆ", "เปิดไฟล์ใหม่ diff.md เพื่อจดกล่องที่ผลต่างในความหมาย",
                      ["ถ้าทุกกล่องตรง ปล่อยไว้ตามเดิม (`ไม่มีกล่องที่ต่าง`)", "ถ้ามีกล่องที่ต่าง ลบบรรทัดนั้น แล้วคัดแบบฟอร์มใน comment มากรอก", "สิ่งที่ต้องจด: tool ที่เรียกต่าง, ไฟล์ที่เกิดหรือไม่เกิด, error, กับดักที่หลุด"], lang="markdown"),
            self.win("รวมผล 3 ไฟล์แปะกลับในข้อความเดียว", "ส่งผลทั้งบทให้ Claude อัปเดต PR ครั้งเดียว ไม่ต้องแปะทีละกล่อง", three, "แสดง diff.md, tokens.md และ score.md ต่อกันบนจอ",
                     "`type` รับหลายไฟล์ได้ และพิมพ์ชื่อไฟล์คั่นให้ (บท 01) · ไม่เรียก Claude · เปลี่ยนอะไร: ไม่เปลี่ยน", head,
                     ["ภาษาไทยเพี้ยน = รัน `chcp 65001` (กล่องที่ 2)", "`The system cannot find the file specified.` = ยังไม่ได้สร้างไฟล์นั้น ดูชื่อไฟล์ในบรรทัดก่อนหน้า"],
                     self.resn, "อ่าน 3 ไฟล์บน D:", note="ตัวอย่างคือส่วนหัวของ score.md ที่ยังไม่กรอก ของคุณจะยาวกว่า", clip=True,
                     gist="3 ไฟล์นี้คือผลทั้งบท: อะไรต่าง, ใช้ token เท่าไร, ได้กี่คะแนน",
                     out_plain=["`diff.md` = กล่องที่ผลต่างจากบท", "`tokens.md` = ตัวเลข token จริง ใช้แทนตัวเลข mock ในบท", "`score.md` = เฉลยที่ติ๊กแล้ว + คำตอบท้ายบท"], read=read),
            self.box("กลับไปที่ repo บทเรียน", "ขั้นตอน GitHub ท้ายบทรันที่ repo บทเรียน", rf"cd /d {R}", "ย้ายหน้าต่าง CMD ไปที่โฟลเดอร์ hermes-anatomy", "บท 08 · เปลี่ยนอะไร: แค่ตำแหน่งของหน้าต่างนี้",
                     "prompt เปลี่ยนเป็น", R + ">", [r"undo: `cd /d D:\hermes-learn\hermes-docker`"], [CMD, n("repo", R, "host")], [("cmd", "repo", "เปลี่ยนโฟลเดอร์ปัจจุบัน", "", "prompt", R + ">")])]

    def after(self, tok_intro, toktab, tok_sum, prob, more):
        return [("tokens", "6.1 ผลการใช้ token: ขั้นไหนกินมาก เพราะอะไร",
                 f"    <p>{tok_intro}</p>\n" + table(("turn (เรียงจากแพงไปถูก)", "prompt รวม (mock)", "เพราะอะไร"), toktab) + f"\n    <p><b>สรุป:</b> {tok_sum}</p>"),
                ("problems", "6.2 ปัญหาและอุปสรรคที่เจอ",
                 f"    <p>ปัญหาที่เจอจริงตอนทดลองใน cloud ({self.date}) และข้อจำกัดของ Hermes ที่พบ · <b>ผลจาก Windows ที่คุณส่งกลับมาจะถูกเพิ่มในตารางนี้</b> ใช้เขียนบันทึกฝึกงานได้</p>\n"
                 + table(("ปัญหา", "เจอที่", "สาเหตุ", "วิธีแก้ / ข้อสรุป"), prob)),
                ("more", "6.3 การทดลองเพิ่มที่น่าทำ (ถ้ามีเวลา)", table(("ลองอะไร", "จะได้เห็นอะไร", "วัดด้วย"), more))]


def main_flow(nodes, steps, io):
    M = F(nodes, steps)
    assert len(M["steps"]) == len(io)
    for s, (i, o) in zip(M["steps"], io):
        s["io"] = {"in": i, "out": o}
    return M


PASTE = "แปะ diff.md, tokens.md, score.md รวมในข้อความเดียว"


def finalize(B):
    """ตรวจกล่อง 📋 และบอกให้จดความต่างลง diff.md แทนการแปะทีละกล่อง (AGENTS.md หัวข้อ 11)"""
    for b in B:
        if b["clip"] and not b["title"].startswith("รวมผล 3 ไฟล์"):
            b["clip_text"] = "📋 เทียบกับผลของคุณ ถ้าความหมายต่าง จดลง diff.md (ไม่ต้องแปะกล่องนี้)"
        if b["clip"]:
            assert b.get("out_plain") and b.get("gist") and b.get("read"), b["title"]
        for needle, *_ in b.get("read", []):
            assert needle in b["code"], (b["title"], needle)
