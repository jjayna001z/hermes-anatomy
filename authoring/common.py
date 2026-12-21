# common.py: ตัวช่วยร่วมของบท 23-24 (ยกมาจาก data22.py ของบท 22)
R = r"D:\hermes-learn\hermes-anatomy"
H = r"D:\hermes-learn\hermes-docker"
DD = r"D:\hermes-learn\hermes-data"
IMG = "nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b"


def n(i, label, zone, role=None):
    d = {"id": i, "label": label, "zone": zone}
    if role:
        d["role"] = role
    return d


CMD = n("cmd", "CMD (cmd.exe)", "host")
CLI = n("cli", "docker compose (CLI)", "host")
ENG = n("eng", "Docker Engine (WSL2)", "vm")
FS = n("fs", r"D:\hermes-learn\hermes-docker", "host")
WIN = n("win", "Windows (dir / type / findstr)", "host")
CODE = n("code", "VS Code", "host")
S6 = n("s6", "s6-overlay /init (PID 1)", "container", "ผู้จัดการกะ: เปิดร้าน เรียกพนักงานตามลำดับ และคอยดูว่าใครล้ม")
ST2 = n("st2", "stage2-hook.sh (01-hermes-setup)", "container", "พนักงานเปิดร้านรอบเช้า: จัดชั้น เติมของที่ขาด แล้วค่อยเปิดประตู")
SKS = n("sks", "skills_sync.py", "container")
REC = n("rec", "container_boot.py (02-reconcile-profiles)", "container", "สมุดสั่งงานกะ: ดูว่าเมื่อวานสั่งให้ใครเข้างานต่อ")
MW = n("mw", "main-wrapper.sh → hermes gateway run", "container")
GW = n("gw", "gateway (python, user hermes)", "container")
SH = n("sh", "sh ใน container (root)", "container")
DATA = n("data", r"hermes-data ↔ /opt/data (bind)", "volume")


def F(nodes, steps):
    """steps: (from, to, label, explain, payload_title, payload_body[, simple, analogy])"""
    out = []
    L = {x["id"]: x["label"] for x in nodes}
    AUTO = {("cmd", "cli"): "CMD ส่งบรรทัดคำสั่งให้โปรแกรม <code>docker compose</code> บน Windows",
            ("cmd", "win"): "CMD เรียกโปรแกรมของ Windows อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker",
            ("cli", "eng"): "compose คุยกับ Docker Engine ใน WSL2 ผ่าน API"}
    for st in steps:
        a, b, lab, ex, pt, pb = st[:6]
        if not ex:
            ex = AUTO.get((a, b)) or ((f"{L[a]} อ่านไฟล์ผ่าน bind mount (ไฟล์เดียวกับใน <code>/opt/data</code>)" if "hermes-data" in (pb + lab) else f"{L[a]} อ่านไฟล์บน D: ตรง ๆ ไม่ผ่าน Docker (ไม่เกี่ยวกับ <code>/opt/data</code>)") if a == "win" else f"{L[a]} → {L[b]}")
        d = {"from": a, "to": b, "label": lab, "explain": ex, "payload": {"title": pt, "body": pb}}
        if len(st) > 6 and st[6]:
            d["simple"] = st[6]
        if len(st) > 7 and st[7]:
            d["analogy"] = st[7]
        out.append(d)
    return {"nodes": nodes, "steps": out}


def gh_flow(cmd, what_local, what_remote, payload_cmd, payload_res, remote=True):
    nodes = [CMD, n("tool", cmd.split()[0] + " (CLI)", "host"), n("repo", r"hermes-anatomy บนเครื่อง (.git)", "host")]
    if remote:
        nodes.append(n("gh", "GitHub (jjayna001z/hermes-anatomy)", "external"))
    steps = [("cmd", "tool", "พิมพ์คำสั่ง", "CMD ส่งบรรทัดคำสั่งให้โปรแกรม <code>" + cmd.split()[0] + "</code>", "คำสั่ง", payload_cmd)]
    if remote:
        steps.append(("tool", "gh", "คุยกับ GitHub", what_remote, "สิ่งที่ส่ง/ได้กลับ", payload_res))
        steps.append(("gh", "repo", "ผลกลับมาที่เครื่อง", what_local, "ผลบนเครื่อง", payload_res))
    else:
        steps.append(("tool", "repo", "อ่าน/เขียน .git ในเครื่อง", what_local, "ผลบนเครื่อง", payload_res))
    return F(nodes, steps)


def site_flow(up, slug):
    nodes = [CMD, n("cli2", "docker compose (CLI)", "host"), ENG, n("web", "container hermes-anatomy-web-1", "container"), n("repo", r"hermes-anatomy (bind mount /repo)", "volume")]
    if up:
        steps = [("cmd", "cli2", "อ่าน compose.yaml ของ repo", "project <code>hermes-anatomy</code> service <code>web</code> (บท 09) คนละ project กับ <code>hermes-learn</code>", "คำสั่ง", "docker compose up -d"),
                 ("cli2", "eng", "สร้าง + เริ่ม container", "image <code>node:22-alpine</code> ที่ล็อก digest · publish <code>127.0.0.1:8080</code>", "ผลจริง", " Container hermes-anatomy-web-1 Started"),
                 ("eng", "web", "รัน node scripts/serve.mjs", "server อ่านไฟล์เว็บจาก <code>/repo/site</code>", "process", "node scripts/serve.mjs  (PORT=8080)"),
                 ("web", "repo", "อ่านไฟล์บทนี้", "bind mount <code>.:/repo:ro</code> อ่านอย่างเดียว", "ไฟล์ที่ถูกอ่าน", f"/repo/site/lessons/{slug}.html\n/repo/site/flows/{slug}.json")]
    else:
        steps = [("cmd", "cli2", "สั่งปิด project", "ที่ root ของ repo (ไม่ใช่ hermes-docker)", "คำสั่ง", "docker compose down"),
                 ("cli2", "eng", "หยุด + ลบ container และ network", "ไฟล์ใน repo ไม่หาย (bind mount) · Hermes ของ project <code>hermes-learn</code> ไม่ถูกแตะ", "ผลจริง", " Container hermes-anatomy-web-1 Removed\n Network hermes-anatomy_default Removed"),
                 ("eng", "web", "container หาย", "เว็บที่ 127.0.0.1:8080 ปิด", "สถานะ", "docker compose ps → ว่าง")]
    return F(nodes, steps)




# ---------- ตัวละครที่บท 22 ใช้ (ใช้ต่อในบท 23-24) ----------
SHIM = n("shim", "hermes shim (/opt/hermes/bin/hermes)", "container", "ยามหน้าห้อง: เห็นว่าคุณเข้ามาเป็น root ก็พาไปเปลี่ยนเป็นบัตรพนักงาน hermes ก่อนเข้าห้อง")
WIZ = n("wiz", "hermes setup model (wizard)", "container", "พนักงานรับสมัครที่ถามทีละข้อ แล้วกรอกแบบฟอร์มให้เอง")
ENVF = n("envf", r"hermes-data\.env ↔ /opt/data/.env", "volume", "สมุดรหัสส่วนตัวของ Hermes")
CFG = n("cfg", r"hermes-data\config.yaml", "volume")
CENV = n("cenv", r"hermes-docker\.env (ของ compose)", "host", "ใบสั่งงานช่าง: บอกว่าใช้ image ไหน เก็บของที่ไหน")
HC = n("hc", "hermes (CLI ใน container)", "container")
LOADER = n("loader", "load_hermes_dotenv()", "container", "คนอ่านสมุดรหัสให้ทุกโปรแกรมก่อนเริ่มงาน")
CONSOLE = n("console", "Anthropic Console (platform.claude.com)", "external")
BROWSER = n("br", "เบราว์เซอร์", "host")
WATCH = n("watch", "gateway watcher (Platform reconcile)", "container")
BOOTLOG = n("blog", r"logs\container-boot.log", "volume")
GWLOG_N = n("gwlog", r"logs\gateway.log", "volume")


def X(cmd, *rest):
    """flow สั้นของคำสั่ง docker compose exec: CMD → compose → Engine → shim → hermes CLI ..."""
    return cmd


KEYMASK = "sk-ant-api03-…(ซ่อน)"
EXEC_EXPLAIN = "`docker compose exec hermes <คำสั่ง>` = รันคำสั่งใน container ของ service `hermes` ที่กำลังรันอยู่ (บท 15) · คำสั่ง `hermes` ใน container คือ shim `/opt/hermes/bin/hermes` (`Dockerfile:527`) เห็นว่าคุณเข้ามาเป็น root จึงสลับเป็น user `hermes` ก่อน (`docker/hermes-exec-shim.sh:54`, `:71`, `:87`) ไฟล์ที่เขียนจึงเป็นของ hermes เหมือนที่ gateway ใช้"


def exec_flow(cmd, prog_label, prog_detail, read_node, read_label, read_detail, out_title, out_body, extra=None):
    nodes = [CMD, CLI, ENG, SHIM, HC]
    if read_node:
        nodes.append(read_node)
    steps = [("cmd", "cli", "พิมพ์คำสั่ง", "อยู่ที่ <code>hermes-docker</code> compose จึงรู้ว่าหมายถึง project <code>hermes-learn</code>", "คำสั่ง", cmd),
             ("cli", "eng", "exec เข้า container ที่รันอยู่", "ไม่สร้าง container ใหม่ (ต่างจาก <code>run</code>)", "API", "POST /containers/hermes-learn-hermes-1/exec"),
             ("eng", "shim", "เริ่มเป็น root", "exec เริ่มด้วย user ของ image (root) แล้วเจอ shim ก่อน", "process", "uid=0 /opt/hermes/bin/hermes " + prog_label),
             ("shim", "hc", "สลับเป็น user hermes", "<code>s6-setuidgid hermes</code> (<code>hermes-exec-shim.sh:87</code>)", "process", "uid=10000 hermes " + prog_label)]
    if read_node:
        steps.append(("hc", read_node["id"], read_label, read_detail, "อ่าน", prog_detail))
        steps.append((read_node["id"], "cmd", "ผลกลับมาที่จอ", "stdout ของ exec ไหลกลับมาที่ CMD", out_title, out_body))
    else:
        steps.append(("hc", "cmd", "ผลกลับมาที่จอ", prog_detail, out_title, out_body))
    if extra:
        steps = steps[:-1] + extra + steps[-1:]
    return F(nodes, steps)




def gh_boxes(NN, SLUG, ISN, PRN, BR):
    """กล่อง GitHub ท้ายบท (ยกจาก g_part.py ของบท 22 แล้วเปลี่ยนเลขบท)"""
    import os as _os
    src = open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "g_part_tpl.py"), encoding="utf-8").read().split("=", 1)[1]
    src = src.replace("22-setup-wizard", SLUG).replace("บท 22", f"บท {NN}").replace("lesson-22", f"lesson-{NN}").replace("Lesson 22", f"Lesson {NN}").replace("/v/22/", f"/v/{NN}/")
    src = src.replace("site_flow(True)", "site_flow(True, SLUG)").replace("site_flow(False)", "site_flow(False, SLUG)")
    return eval(src, dict(globals(), NN=NN, SLUG=SLUG, ISN=ISN, PRN=PRN, BR=BR, R=R))
