#!/usr/bin/env python3
# gen.py <data-module> <repo-root> <issue> <pr> <branch>
# สร้างหน้าเว็บ, notes, flow JSON และ issue body ของบทหนึ่งบท (ยกโครงจาก gen22.py ของบท 22)
import html, importlib, json, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
MOD, ROOT, ISN, PRN, BR = sys.argv[1:6]
import cmdhelp  # noqa
import common  # noqa
common_ns = common.__dict__
common_ns.update(ISN=ISN, PRN=PRN, BR=BR)
D = importlib.import_module(MOD)
D.setup(ISN, PRN, BR)
from common import IMG, R, H  # noqa
from summary import summary_html, summary_md  # noqa

E = html.escape
NN, SLUG, TITLE = D.NN, D.SLUG, D.TITLE
SHL = {"cmd": "[CMD]", "container": "[Container]", "powershell": "[PowerShell]", "ui": "[Docker Desktop UI]", "browser": "[เบราว์เซอร์]"}
REPO = "https://github.com/jjayna001z/hermes-anatomy"
NOTES_BR = f"{REPO}/blob/{BR}/notes/{SLUG}.md"
NOTES_MAIN = f"{REPO}/blob/main/notes/{SLUG}.md"
NUM = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"
B = D.B
PASTE = getattr(D, "PASTE", "แปะผล 📋 ทั้งหมดในข้อความเดียว")   # บท 53 ขึ้นไป: แปะแค่ diff.md / tokens.md / score.md


def clip_text(b):
    return b.get("clip_text") or "📋 แปะผลนี้"


G = common.gh_boxes(NN, SLUG, ISN, PRN, BR)
GH_PLAIN = ["ดาวน์โหลด branch ของ PR บทนี้จาก GitHub มาไว้บนเครื่อง แล้วสลับไปใช้ branch นั้น",
            "เปิดเว็บบทเรียนใน Docker เพื่อดูหน้าบทนี้ในเบราว์เซอร์ก่อน merge",
            "ดึงการแก้ล่าสุดของ PR จาก GitHub ลงเครื่อง",
            "ดูว่าการตรวจอัตโนมัติบน GitHub ของ PR นี้ผ่านหรือยัง (อ่านอย่างเดียว)",
            f"รวมบท {NN} เข้า main บน GitHub",
            "สลับไฟล์ในเครื่องกลับไปเป็น branch main",
            f"ดึง main ล่าสุด (ที่มีบท {NN} แล้ว) จาก GitHub ลงเครื่อง",
            "ทำให้โค้ด hermes-agent ในเครื่องตรงกับ commit ที่ปักหมุดไว้",
            "โชว์ 5 commit ล่าสุด เพื่อเช็กว่าบทนี้อยู่ในเครื่องแล้ว (อ่านอย่างเดียว)",
            f"ติดป้าย lesson-{NN} ให้ main บน GitHub เป็นจุดย้อนกลับมาดูบทนี้ได้",
            f"สั่ง GitHub สร้างเว็บใหม่และ snapshot /v/{NN}/",
            "ปิดเว็บบทเรียนที่เปิดไว้ใน Docker"]
assert len(G) == len(GH_PLAIN), len(G)
for g, pl in zip(G, GH_PLAIN):
    g["gh"] = True
    g["plain"] = pl
for b in B:
    assert b.get("plain"), ("ขาด plain", b["title"])


def ih(t):
    t = E(t, quote=False).replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return t


def easy(b):
    """แปลคำสั่งของกล่องเป็นภาษาง่าย (cmdhelp.py)"""
    return [] if b.get("file") or b.get("gh") else cmdhelp.explain(b)


def cmds_html():
    names = cmdhelp.used(B)
    ref = lambda r: f'<a class="code-ref" data-path="{r[0]}" data-line="{r[1]}" data-expect="{E(r[2])}">{r[0]}:{r[1]}</a>'
    rows = "".join(f"<tr><td><code>{E(k)}</code></td><td>{ih(cmdhelp.HERMES[k][1])}</td><td>{ih(cmdhelp.HERMES[k][2])}</td><td><a href=\"#s{cmdhelp.first_box(B, k)}\">{cmdhelp.first_box(B, k)}</a></td><td>{ref(cmdhelp.HERMES[k][3])}</td></tr>" for k in names)
    ps = "".join(f"<li><b>{ih(t)}:</b> {ih(d)}</li>" for t, d in cmdhelp.pairs(names))
    vrows = "".join(f"<tr><td><code>{E(l)}</code></td><td>{ih(t)}</td><td><a href=\"#s{i}\">{i}</a></td></tr>" for l, t, i in cmdhelp.used_values(B))
    vals = f'''    <h3 id="values">ค่าและตัวเลือกที่พิมพ์ต่อท้ายคำสั่ง</h3>
    <p>คำที่ขึ้นต้นด้วย <code>--</code> คือตัวเลือก คำที่ตามมาคือค่าที่เลือก เช่น <code>--limit 3</code> = จำกัดแค่ 3 · <code>-T</code> = ไม่ต้องเปิดหน้าจอโต้ตอบ ใช้ทุกกล่อง</p>
    <div class="table-wrap"><table class="shape"><tr><th>ค่า</th><th>แปลว่า</th><th>เจอครั้งแรกในขั้นที่</th></tr>{vrows}</table></div>
'''
    prow = "".join(f"<tr><td><b>{ih(t)}</b></td><td>{ih(d)}</td><td>{ih(x)}</td></tr>" for t, d, x in cmdhelp.PARTS)
    parts = f'''    <h3 id="parts">แต่ละส่วนของคำสั่งเรียกว่าอะไร</h3>
    <p>{ih(cmdhelp.PARTS_LINE)}</p>
    <div class="table-wrap"><table class="shape"><tr><th>ชื่อเรียก</th><th>คืออะไร</th><th>ตัวอย่าง</th></tr>{prow}</table></div>
'''
    crow = "".join(f"<tr>{f'<td rowspan={chr(34)}{len(vs)}{chr(34)}><code>{E(o)}</code><br>{ref(r)}</td>' if i == 0 else ''}<td><code>{E(v)}</code></td><td>{ih(t)}</td></tr>" for o, vs, r in cmdhelp.choices(B) for i, (v, t) in enumerate(vs))
    vals += f'''    <h3 id="choices">แต่ละตัวเลือกใส่ค่าอะไรได้บ้าง</h3>
    <p>รวมค่าที่บทนี้ไม่ได้ใช้ด้วย เผื่อเอาไปปรับเอง · ค่าที่มีคำว่า "ชื่อ" "เลข" หรือ &lt; &gt; ให้แทนด้วยของคุณ</p>
    <div class="table-wrap"><table class="shape" style="min-width:0;width:100%;table-layout:fixed;overflow-wrap:anywhere"><tr><th style="width:27%">ตัวเลือก</th><th style="width:33%">ค่าที่ใส่ได้</th><th>แปลว่า</th></tr>{crow}</table></div>
'''
    return parts + f'''    <h3 id="commands">คำสั่ง hermes ที่ใช้ในบทนี้ แปลเป็นภาษาง่าย ๆ</h3>
    <p>ไม่ต้องจำ กลับมาเปิดดูได้ตลอด · ทุกกล่องมีคำแปลของคำสั่งนั้นอยู่ใต้คำสั่งด้วย · ใน <code>docker compose exec -T hermes hermes ...</code> คำว่า hermes ตัวแรก = ชื่อ service ใน compose.yaml (container ที่จะเข้าไป) ตัวที่สอง = โปรแกรม Hermes ที่จะสั่ง</p>
    <div class="table-wrap"><table class="shape"><tr><th>คำสั่ง</th><th>แปลว่า</th><th>แก้อะไรไหม</th><th>เจอครั้งแรกในขั้นที่</th><th>โค้ด</th></tr>{rows}</table></div>
''' + vals + (f"    <p><b>คู่ที่ชวนสับสน</b></p>\n    <ul>{ps}</ul>\n" if ps else "")


def cmds_md():
    names = cmdhelp.used(B)
    o = ["### คำสั่ง hermes ที่ใช้ในบทนี้ แปลเป็นภาษาง่าย ๆ", "", "ไม่ต้องจำ กลับมาเปิดดูได้ตลอด · ทุกกล่องมีคำแปลของคำสั่งนั้นอยู่ใต้คำสั่งด้วย · ใน `docker compose exec -T hermes hermes ...` คำว่า hermes ตัวแรก = ชื่อ service ใน compose.yaml (container ที่จะเข้าไป) ตัวที่สอง = โปรแกรม Hermes ที่จะสั่ง", "",
         "| คำสั่ง | แปลว่า | แก้อะไรไหม | เจอครั้งแรกในขั้นที่ | โค้ด |", "|---|---|---|---|---|"]
    o += [f"| `{k}` | {cmdhelp.HERMES[k][1]} | {cmdhelp.HERMES[k][2]} | {cmdhelp.first_box(B, k)} | `{cmdhelp.HERMES[k][3][0]}:{cmdhelp.HERMES[k][3][1]}` |" for k in names]
    o += ["", "### ค่าและตัวเลือกที่พิมพ์ต่อท้ายคำสั่ง", "", "คำที่ขึ้นต้นด้วย `--` คือตัวเลือก คำที่ตามมาคือค่าที่เลือก เช่น `--limit 3` = จำกัดแค่ 3 · `-T` = ไม่ต้องเปิดหน้าจอโต้ตอบ ใช้ทุกกล่อง", "",
          "| ค่า | แปลว่า | เจอครั้งแรกในขั้นที่ |", "|---|---|---|"]
    o += ["| `" + l.replace("|", "\\|") + "` | " + t.replace("|", "\\|") + f" | {i} |" for l, t, i in cmdhelp.used_values(B)]
    bar = lambda t: t.replace("|", "\\|")
    o += ["", "### แต่ละตัวเลือกใส่ค่าอะไรได้บ้าง", "", "รวมค่าที่บทนี้ไม่ได้ใช้ด้วย เผื่อเอาไปปรับเอง · ค่าที่มีคำว่า \"ชื่อ\" \"เลข\" หรือ `< >` ให้แทนด้วยของคุณ", "",
          "| ตัวเลือก | ค่าที่ใส่ได้ | แปลว่า | โค้ด |", "|---|---|---|---|"]
    o += [f"| {f'`{op}`' if i == 0 else ''} | `{bar(v)}` | {bar(t)} | {f'`{r[0]}:{r[1]}`' if i == 0 else ''} |" for op, vs, r in cmdhelp.choices(B) for i, (v, t) in enumerate(vs)]
    o = ["### แต่ละส่วนของคำสั่งเรียกว่าอะไร", "", cmdhelp.PARTS_LINE, "", "| ชื่อเรียก | คืออะไร | ตัวอย่าง |", "|---|---|---|"] + [f"| **{t}** | {d} | {x} |" for t, d, x in cmdhelp.PARTS] + [""] + o
    ps = cmdhelp.pairs(names)
    return "\n".join(o + (["", "**คู่ที่ชวนสับสน**", ""] + [f"- {t}: {d}" for t, d in ps] if ps else []))


ALL = B + G
FLOWS = {}
for i, b in enumerate(ALL, 1):
    key = f"b{i:02d}"
    b["key"] = key
    f = dict(b["flow"])
    f["title"] = f"ขั้น {i}: {("🔀 ลองอีกแบบ: " if b.get("variant") else "") + b["title"]}"
    f["intro"] = "image v0.23.6 (digest 0baca7f8) · " + ("ยืนยันบน Windows แล้ว (บท 11-22)" if b.get("gh") else "ยืนยันบน Windows แล้ว" if b.get("win") else D.FLOW_INTRO)
    FLOWS[key] = f


def chain(f):
    seen = []
    lab = {x["id"]: x["label"] for x in f["nodes"]}
    for s in f["steps"]:
        for k in (s["from"], s["to"]):
            if lab[k] not in seen:
                seen.append(lab[k])
    return " → ".join(seen)


def file_html(b):
    cp = "".join(f"<li>{ih(x)}</li>" for x in b["code_plain"])
    o = [f'      <div class="file" data-path="{E(b["file_path"])}" data-version="{E(b["file_ver"])}">',
         f'        <div class="code-plain"><b>โค้ดนี้ทำอะไร (ฉบับย่อ):</b><ol>{cp}</ol></div>',
         f'        <pre class="file-code">{E(b["content"].rstrip())}</pre>', "      </div>"]
    if b.get("lines"):
        o.append('      <div class="table-wrap"><table class="shape lines"><tr><th>บรรทัด</th><th>โค้ด</th><th>ทำอะไร</th><th>เชื่อมกับ Hermes</th></tr>')
        for ln, code, what, link in b["lines"]:
            o.append(f"<tr><td>{ln}</td><td><code>{E(code)}</code></td><td>{what}</td><td>{link}</td></tr>")
        o.append("</table></div>")
    if b.get("diff"):
        pre = {"add": "+ ", "del": "- "}
        d = "".join(f'<span class="{k or "same"}">{pre.get(k, "  ")}{E(t)}</span>\n' for k, t in b["diff"])
        o.append(f'      <p><b>ส่วนที่เปลี่ยน (เขียว = เพิ่ม, แดง = ลบ):</b></p>\n      <pre class="diff">{d.rstrip()}</pre>')
        o.append(f'      <p><b>ต่างจากเวอร์ชันเก่ายังไง:</b> {ih(b["diffnote"])}</p>')
    return "\n".join(o) + "\n"


HLK = {"do": ("hl-do", "✋ ต้องทำ"), "see": ("hl-see", "👀 สังเกต")}


SAME = {"same": "✅ ต้องเหมือน", "near": "≈ ใกล้เคียง", "diff": "🔀 ต่างได้"}


def read_rows(b):
    """b["read"] = [(needle, meaning, same, why)] · needle ต้องอยู่ใน code · same = same/near/diff"""
    return b.get("read", [])


def hl_html(b):
    code = E(b["code"])
    notes = []
    items = [(k, n, t) for k, n, t in b.get("hl", [])] if not b.get("read") else []
    for k, (kind, needle, note) in enumerate(items, 1):
        en = E(needle)
        assert en in code, (b["title"], needle)
        cls, lab = HLK[kind]
        code = code.replace(en, f'<mark class="{cls}">{en}</mark><sup class="{cls}">{k}</sup>', 1)
        notes.append(f'<li class="{cls}"><span class="hl-tag">{k} {lab}</span> {ih(note)}</li>')
    rows = []
    for k, (needle, meaning, why, same) in enumerate(read_rows(b), 1):
        en = E(needle)
        assert en in code, (b["title"], needle)
        code = code.replace(en, f'<mark class="hl-see">{en}</mark><sup class="hl-see">{k}</sup>', 1)
        rows.append(f"<tr><td>{k}</td><td><code>{en.strip()}</code></td><td>{ih(meaning)}</td><td>{SAME[same]}</td><td>{ih(why)}</td></tr>")
    out = ""
    if b.get("gist"):
        out += f'<p class="gist"><b>สรุปผลใน 1 ประโยค:</b> {ih(b["gist"])}</p>'
    if b.get("out_plain"):
        out += '<div class="out-plain"><b>อ่านผลแบบง่าย (ทีละช่วง):</b><ul>' + "".join(f"<li>{ih(x)}</li>" for x in b["out_plain"]) + "</ul></div>"
    out += f"<pre><code>{code}</code></pre>"
    if notes:
        out += '<ol class="hl-notes">' + "".join(notes) + "</ol>"
    if rows:
        out += ('<div class="table-wrap"><table class="shape read-out"><caption>อ่านผลทีละส่วน (เลขตรงกับไฮไลต์ในผลด้านบน)</caption>'
                "<tr><th>#</th><th>ส่วนของผล</th><th>แปลว่าอะไร</th><th>ของคุณ</th><th>มาจากไหน / ทำไมสำคัญ</th></tr>" + "".join(rows) + "</table></div>"
                + "<p class=\"meta\">ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, " + ("ตัวเลข token" if getattr(D, "TESTED", None) else "ตัวเลขจาก mock") + ")</p>")
    return out


def step_of(title):
    return next(k for k, x in enumerate(B, 1) if x["title"] == title)


def vtitle(b):
    return ("🔀 ลองอีกแบบ: " if b.get("variant") else "") + b["title"]


def variant_html(b):
    """🔀 ลองอีกแบบ (ผู้เรียนขอ 2026-12-17): ทายก่อนรัน + ตารางเทียบกับขั้นหลัก + ได้เรียนรู้อะไร"""
    v = b["variant"]; k = step_of(v["of"])
    rows = "".join(f"<tr><td>{a}</td><td>{m}</td><td>{t}</td></tr>" for a, m, t in v["vs"])
    return (f'<div class="table-wrap"><table class="vs"><caption>เทียบกับขั้นที่ {k} (แบบหลัก)</caption>'
            f"<tr><th>ดูที่</th><th>ขั้นที่ {k} แบบหลัก</th><th>ขั้นนี้ ลองอีกแบบ</th></tr>{rows}</table></div>"
            f'<p class="take"><b>ได้เรียนรู้อะไรจากการเทียบ:</b> {v["take"]}</p>')


# ---------- หัวข้อใหญ่ของการทดลอง: D.PARTS = [dict(at=เลขกล่องแรก, title, why, see, calls)] เรียงตามเลขกล่อง ไม่มี = ไม่แสดง
PARTS = [dict(p, n=n) for n, p in enumerate(getattr(D, "PARTS", []), 1)]
for p, nxt in zip(PARTS, PARTS[1:] + [dict(at=len(B) + 1)]):
    p["to"] = nxt["at"] - 1
    assert p["at"] <= p["to"], (p["title"], p["at"], p["to"])
assert not PARTS or PARTS[0]["at"] == 1, "หัวข้อใหญ่แรกต้องเริ่มที่กล่อง 1"
PART_AT = {p["at"]: p for p in PARTS}


def part_range(p):
    return f"{p['at']}-{p['to']}" if p["to"] > p["at"] else str(p["at"])


def part_calls(p):
    return f"{p['calls']} ครั้ง" if p.get("calls") else "ไม่เรียก"


def part_html(i):
    p = PART_AT.get(i)
    if not p:
        return ""
    return f'''    <section class="part" id="part{p["n"]}">
      <h3>{E(p["title"])}</h3>
      <p><b>ทำเพื่อ:</b> {ih(p["why"])}</p>
      <p><b>จบแล้วควรเห็น:</b> {ih(p["see"])}</p>
      <p class="meta">กล่องที่ {part_range(p)} · เรียก Claude: {part_calls(p)}</p>
    </section>
'''


def part_md(i):
    p = PART_AT.get(i)
    if not p:
        return ""
    return (f"---\n\n### 🧪 {p['title']}\n\n**ทำเพื่อ:** {p['why']}\n\n**จบแล้วควรเห็น:** {p['see']}\n\n"
            f"กล่องที่ {part_range(p)} · เรียก Claude: {part_calls(p)}\n\n")


def parts_html():
    if not PARTS:
        return ""
    rows = "".join(f'<tr><td><a href="#part{p["n"]}">{E(p["title"])}</a></td><td>{ih(p["why"])}</td><td class="nw"><a href="#s{p["at"]}">{part_range(p)}</a></td><td>{part_calls(p)}</td></tr>' for p in PARTS)
    return f'''    <h3 id="parts-overview">บทนี้มีหัวข้อใหญ่อะไรบ้าง</h3>
    <div class="table-wrap"><table class="vs"><tr><th>หัวข้อใหญ่</th><th>ทำเพื่ออะไร</th><th class="nw">กล่องที่</th><th class="nw">เรียก Claude</th></tr>{rows}</table></div>
'''


def parts_md():
    if not PARTS:
        return ""
    return ("### บทนี้มีหัวข้อใหญ่อะไรบ้าง\n\n| หัวข้อใหญ่ | ทำเพื่ออะไร | กล่องที่ | เรียก Claude |\n|---|---|---|---|\n"
            + "\n".join(f"| {p['title']} | {p['why']} | {part_range(p)} | {part_calls(p)} |" for p in PARTS) + "\n\n")


def box_html(i, b):
    p = ih(b["purpose"]) + (' <span class="badge">📋</span>' if b["clip"] else "")
    exp = (f"<details class=\"expect\"><summary>ผลที่ควรเห็น</summary>" + (f"<p>{ih(b['note'])}</p>" if b["note"] else "")
           + (hl_html(b) if b["code"] else "") + (variant_html(b) if b.get("variant") else "") + (f"<p>{clip_text(b)}</p>" if b["clip"] else "") + "</details>")
    pred = (f'      <p class="predict"><b>🤔 ทายก่อนรัน:</b> {b["variant"]["ask"]} (เดาไว้ในใจก่อน แล้วค่อยเปิด "ผลที่ควรเห็น" ดูเฉลยและตารางเทียบ)</p>\n'
            if b.get("variant") else "")
    er = "".join(f"<li>{ih(e)}</li>" for e in b["errors"])
    fh = file_html(b) if b.get("file") else ""
    ez = "".join(f"<li><code>{E(k)}</code> = {ih(t)}</li>" for k, t in easy(b))
    ez = f'      <div class="plain"><b>แปลคำสั่งแบบง่าย:</b><ul>{ez}</ul></div>\n' if ez else ""
    f = FLOWS[b["key"]]
    return f'''    <h3 class="step" id="s{i}">{i}. {E(vtitle(b))}</h3>
    <div class="cmd" data-shell="{b["sh"]}" data-cwd="{E(b["cwd"])}"{"" if b.get("win") or b.get("gh") else " data-untested"}{" data-allow-chain=\"1\"" if "&&" in b["cmd"] else ""}{" data-variant=\"1\"" if b.get("variant") else ""}>
{pred}      <p class="purpose"><b>ทำไปเพื่ออะไร:</b> {p}</p>
      <pre class="run">{E(b["cmd"])}</pre>
      <p class="plain"><b>คำสั่งนี้ทำอะไร:</b> {ih(b["plain"])}</p>
{ez}{fh}      <div class="explain"><b>อธิบาย:</b> {ih(b["explain"])}</div>
      {exp}
      <details class="error"><summary>ถ้า error</summary><ul>{er}</ul></details>
    </div>
    <section class="step-flow-wrap" aria-label="การทำงานของโปรแกรมในขั้น {i}"><p class="sf-head"><b>การทำงานของโปรแกรมในขั้น {i}</b> ({len(f["steps"])} ขั้นย่อย): {E(chain(f))}</p>
      <div class="flow step-flow" data-src="flows/{SLUG}.json" data-key="{b["key"]}"></div>
    </section>
'''


def strip(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s.replace("<code>", "`").replace("</code>", "`").replace("<b>", "**").replace("</b>", "**")))


def box_md(i, b):
    lab = SHL[b["sh"]]
    cw = b["cwd"] if b["cwd"] == "ที่ไหนก็ได้" else f"`{b['cwd']}`"
    o = [f"#### ขั้นที่ {i}: {vtitle(b)}{' 📋' if b['clip'] else ''}", "",
         *([f"> 🤔 **ทายก่อนรัน:** {strip(b['variant']['ask'])}", ""] if b.get("variant") else []),
         f"1. **ทำไปเพื่ออะไร:** {b['purpose']}",
         f"2. **เปิดที่ไหน:** {lab} อยู่ที่: {cw}" + (" · ยืนยันบน Windows แล้ว" if b.get("win") or b.get("gh") else " · ยังไม่ได้ทดสอบบน Windows"),
         "3. **คำสั่ง:**", "   ```" + ("sh" if b["sh"] == "container" else "text" if b["sh"] == "browser" else "cmd"), *[f"   {l}" for l in b["cmd"].split("\n")], "   ```", "", f"   **คำสั่งนี้ทำอะไร:** {b['plain']}"]
    if easy(b):
        o += ["", "   **แปลคำสั่งแบบง่าย:**", *[f"   - `{k}` = {t}" for k, t in easy(b)], ""]
    if b.get("file"):
        o += ["", f"   **ไฟล์ที่ต้องสร้าง/วางทับ:** `{b['file_path']}` ({b['file_ver']}) วางทั้งไฟล์ใน VS Code แล้ว Ctrl+S", "",
              "   **โค้ดนี้ทำอะไร (ฉบับย่อ):**", *[f"   {i}. {x}" for i, x in enumerate(b["code_plain"], 1)], "", f"   ```{b.get('lang', 'yaml')}"]
        o += ["   " + l if l else "" for l in b["content"].rstrip().split("\n")] + ["   ```"]
        if b.get("lines"):
            o += ["", "   | บรรทัด | โค้ด | ทำอะไร | เชื่อมกับ Hermes |", "   |---|---|---|---|"]
            for ln, code, what, link in b["lines"]:
                o.append(f"   | {ln} | `{code}` | {strip(what).replace('|', '/')} | {strip(link).replace('|', '/')} |")
        if b.get("diff"):
            pre = {"add": "+ ", "del": "- "}
            o += ["", "   **ส่วนที่เปลี่ยน:**", "   ```diff"] + ["   " + pre.get(k, "  ") + t for k, t in b["diff"]] + ["   ```",
                  "", f"   **ต่างจากเวอร์ชันเก่ายังไง:** {b['diffnote']}"]
        o.append("")
    o.append(f"4. **อธิบาย:** {b['explain']}")
    if b["code"]:
        o += [f"5. **ผลที่ควรเห็น:** {b['note']}", "   ```text"] + ["   " + l for l in b["code"].split("\n")] + ["   ```"]
        if b.get("gist"):
            o.insert(len(o) - len(b["code"].split("\n")) - 2, f"   **สรุปผลใน 1 ประโยค:** {b['gist']}")
        if b.get("out_plain"):
            at = len(o) - len(b["code"].split("\n")) - 2
            o[at:at] = ["", "   **อ่านผลแบบง่าย (ทีละช่วง):**", *[f"   - {x}" for x in b["out_plain"]], ""]
        if not b.get("read"):
            for k, (kind, needle, note) in enumerate(b.get("hl", []), 1):
                o.append(f"   - {k}. {HLK[kind][1]} `{needle.strip()}`: {note}")
        else:
            o += ["", "   **อ่านผลทีละส่วน:**", "", "   | # | ส่วนของผล | แปลว่าอะไร | ของคุณ | มาจากไหน / ทำไมสำคัญ |", "   |---|---|---|---|---|"]
            for k, (needle, meaning, why, same) in enumerate(read_rows(b), 1):
                o.append(f"   | {k} | `{needle.strip()}` | {meaning.replace('|', '/')} | {SAME[same]} | {why.replace('|', '/')} |")
            o += ["", "   ของคุณ: ✅ ต้องเหมือน · ≈ ใกล้เคียง (ตัวเลขต่างได้เล็กน้อย) · 🔀 ต่างได้ (เวลา, ข้อความของ Claude, " + ("ตัวเลข token" if getattr(D, "TESTED", None) else "ตัวเลขจาก mock") + ")"]
        if b.get("variant"):
            v = b["variant"]; k = step_of(v["of"])
            o += ["", f"   **เทียบกับขั้นที่ {k} (แบบหลัก):**", "", f"   | ดูที่ | ขั้นที่ {k} แบบหลัก | ขั้นนี้ ลองอีกแบบ |", "   |---|---|---|"]
            o += [f"   | {strip(a)} | {strip(m).replace('|', '/')} | {strip(t).replace('|', '/')} |" for a, m, t in v["vs"]]
            o += ["", f"   **ได้เรียนรู้อะไรจากการเทียบ:** {strip(v['take'])}"]
        if b["clip"]:
            o.append("   " + clip_text(b))
    else:
        o.append(f"5. **ผลที่ควรเห็น:** {b['note']}" + (" · " + clip_text(b) if b["clip"] else ""))
    o.append("6. **ถ้า error:** " + " · ".join(b["errors"]))
    F = FLOWS[b["key"]]
    L = {x["id"]: x["label"] for x in F["nodes"]}
    o.append(f"7. **การทำงานของโปรแกรม (diagram ในเว็บ):** {chain(F)}")
    for j, s in enumerate(F["steps"]):
        arrow = L[s["from"]] if s["from"] == s["to"] else f"{L[s['from']]} → {L[s['to']]}"
        body = s.get("simple") or strip(s.get("explain", "")) or "-"
        o.append(f"   - {NUM[j]} **{arrow}** ({s['label']}): {body}" + (f" · *เปรียบเทียบ:* {s['analogy']}" if s.get("analogy") else ""))
    return "\n".join(o)


def refs():
    def a(p, l, exp, text=None):
        t = text or (f"{p}:{l}" if l else p)
        return f'<a class="code-ref" data-path="{p}"' + (f' data-line="{l}"' if l else "") + f' data-expect="{E(exp)}">{E(t)}</a>'
    return "\n".join("      <li>" + " · ".join((a(*x[:3]) + (" " + x[3] if len(x) > 3 and x[3] else "")) if isinstance(x, tuple) else x for x in row) + "</li>" for row in D.REFS)


def html_to_md(concept):
    concept = re.sub(r"<pre><code>(.*?)</code></pre>", lambda m: "```text\n" + html.unescape(m.group(1)) + "\n```", concept, flags=re.S)
    concept = re.sub(r'<pre><code class="language-(\w+)">(.*?)</code></pre>', lambda m: "```" + m.group(1) + "\n" + html.unescape(m.group(2)) + "\n```", concept, flags=re.S)
    concept = re.sub(r'<a href="([^"]+)">(.*?)</a>', r"[\2](\1)", concept)
    concept = re.sub(r'<span class="badge">(.*?)</span>', r"`\1`", concept)
    concept = re.sub(r"\s*<li>", "\n- ", concept).replace("</li>", "")
    concept = re.sub(r'<h3 id="[^"]*">(.*?)</h3>', r"### \1", concept)
    concept = concept.replace('<td colspan="2">', "<td>")
    concept = concept.replace("<code>", "`").replace("</code>", "`").replace("<b>", "**").replace("</b>", "**")
    concept = re.sub(r"<h2[^>]*>(.*?)</h2>", r"## \1", concept)
    concept = re.sub(r"<h3>(.*?)</h3>", r"### \1", concept)
    concept = re.sub(r"<tr><th>(.*?)</th></tr>", lambda m: "| " + m.group(1).replace("</th><th>", " | ") + " |\n|" + "---|" * (m.group(1).count("</th><th>") + 1), concept)
    concept = re.sub(r"<tr><td>(.*?)</td></tr>", lambda m: "| " + m.group(1).replace("</td><td>", " | ") + " |", concept)
    concept = re.sub(r"</?(div|table|ul|p)[^>]*>", "", concept)
    concept = html.unescape(concept)
    out, fence = [], False
    for l in concept.split("\n"):
        if l.lstrip().startswith("```"):
            fence = not fence
            out.append(l.strip())
        elif fence:
            out.append(l)
        else:
            out.append(l.strip() if not l.startswith("    ") or "|" in l or l.strip().startswith(("#", "-")) else l[4:])
    return "\n".join(out)


def learn_html(D):
    """กล่อง "บทนี้จะได้เรียนรู้อะไร" ต้นบท (ตรวจโดย check.mjs ตั้งแต่บท 44)"""
    groups = "".join(f'      <h3>{g}</h3>\n      <ul>{"".join(f"<li>{x}</li>" for x in items)}</ul>\n' for g, items in D.LEARN)
    rows = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in D.OUTCOMES)
    out = ('      <h3>ผลที่คาดว่าจะได้รับ: ทดลองแล้วจะเห็นอะไร และเอาไปใช้จริงยังไง</h3>\n'
           f'      <div class="table-wrap"><table class="outcomes"><tr><th>จากการทดลองในบทนี้ จะเห็นว่า</th><th>เอาไปใช้จริงยังไง</th></tr>{rows}</table></div>\n')
    vs = [(i, b) for i, b in enumerate(B, 1) if b.get("variant")]
    if vs:
        out += ('      <p class="variants"><b>🔀 การทดลองแบบเทียบ 2 ทางในบทนี้</b> (ทายก่อนรัน แล้วเทียบกับแบบหลัก): '
                + " · ".join(f'<a href="#s{i}">ขั้น {i} เทียบขั้น {step_of(b["variant"]["of"])}: {E(b["title"])}</a>' for i, b in vs) + "</p>\n")
    return f'    <section class="learn" id="learn">\n      <h2>บทนี้จะได้เรียนรู้อะไร</h2>\n{groups}{out}    </section>'


def learn_md(D, head):
    out = [head]
    for g, items in D.LEARN:
        out += ["", f"**{g}**", ""] + [f"- {strip(x)}" for x in items]
    out += ["", "**ผลที่คาดว่าจะได้รับ: ทดลองแล้วจะเห็นอะไร และเอาไปใช้จริงยังไง**", "",
            "| จากการทดลองในบทนี้ จะเห็นว่า | เอาไปใช้จริงยังไง |", "|---|---|"]
    out += [f"| {strip(a)} | {strip(b)} |" for a, b in D.OUTCOMES]
    vs = [(i, b) for i, b in enumerate(B, 1) if b.get("variant")]
    if vs:
        out += ["", "**🔀 การทดลองแบบเทียบ 2 ทางในบทนี้** (ทายก่อนรัน แล้วเทียบกับแบบหลัก): " + " · ".join(f"ขั้น {i} เทียบขั้น {step_of(b['variant']['of'])}: {b['title']}" for i, b in vs)]
    return "\n".join(out)


def after_html(D):
    """หัวข้อหลังการทดลอง (บท 50 ขึ้นไป): ผล token, logs ที่เก็บ, score.md, ปัญหาและอุปสรรค, การทดลองเพิ่ม"""
    A = getattr(D, "AFTER", [])
    return "".join(f'    <h2 id="{a}">{t}</h2>\n{h}\n' for a, t, h in A)


def after_md(D):
    A = getattr(D, "AFTER", [])
    return "".join(html_to_md(f'<h2 id="{a}">{t}</h2>\n{h}') + "\n\n" for a, t, h in A)


def page():
    hands = "".join(part_html(i) + box_html(i, b) for i, b in enumerate(B, 1))
    gh = "".join(box_html(i, b) for i, b in enumerate(G, len(B) + 1))
    shape = "\n".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in D.SHAPE_ROWS)
    quiz = "\n".join(f'''    <div class="quiz" data-answer="{a}">
      <p class="q">{q}</p>
      <ol>{"".join(f"<li>{o}</li>" for o in opts)}</ol>
      <p class="why">{why}</p>
    </div>''' for a, q, opts, why in D.QUIZ)
    checklist = "\n".join(f'      <li data-id="c{j}">{t}</li>' for j, t in enumerate(D.CHECKLIST + [
        "ตอบ quiz ครบ", f"{PASTE} → Claude อัปเดต PR → merge PR #{PRN}, ติด tag <code>lesson-{NN}</code>, รัน <code>gh workflow run pages.yml</code>"], 1))
    return f'''<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>บท {NN}: {E(TITLE)} · Hermes Anatomy</title>
  <link rel="stylesheet" href="../assets/style.css">
  <script src="../assets/config.js"></script>
  <script src="../assets/site.js" defer></script>
</head>
<body>
  <nav class="topbar">
    <a class="brand" href="../index.html">Hermes Anatomy</a>
    <a href="../index.html">← Timeline</a>
    <span class="badge" data-version-label></span>
    <span class="spacer"></span>
    <span class="meta" data-upstream-label></span>
  </nav>
  <main data-step-flows>
    <p class="meta">{D.PHASE_TXT} · บท {NN} · anatomy: {", ".join(D.ANATOMY)} ·
      <a href="https://github.com/jjayna001z/hermes-anatomy/issues/{ISN}">issue #{ISN}</a> ·
      <a href="https://github.com/jjayna001z/hermes-anatomy/pull/{PRN}">PR #{PRN}</a> ·
      <a href="{NOTES_BR}">notes (branch)</a> · <a href="{NOTES_MAIN}">notes (main หลัง merge)</a></p>
    <h1>บท {NN}: {E(TITLE)}</h1>
    <p class="lead">{D.LEAD}</p>
    <p><span class="badge">{"ผ่านบน Windows แล้ว (" + D.TESTED + ")" if getattr(D, "TESTED", "") else "ยังไม่ได้ทดสอบบน Windows"}</span>
      {D.BADGE}
      · <b>ใต้ทุกกล่องคำสั่งมี diagram การทำงานของโปรแกรมในขั้นนั้น</b> เปิดไว้ตลอด: แผนที่ที่ก้อนข้อมูลวิ่ง (▶ เล่น / ถัดไป ▶) + payload จริง แล้วต่อด้วยตัวละคร ใครเรียกใคร และทุกขั้นย่อย
      · คำอธิบายภาษาง่ายและคำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก</p>
    <p>{D.SAFE}</p>
{learn_html(D)}
{summary_html(D)}
    <h2 id="map">1. บทนี้อยู่ตรงไหนบนแผนที่</h2>
    <p>{D.MAP}</p>
    <div class="anatomy" data-current="{D.ANATOMY_CURRENT}"></div>
{D.CONCEPT}
    <h2 id="flow">3. โปรแกรมทำงานต่อกันยังไง (ภาพรวมทั้งสาย)</h2>
    <p>{D.FLOW_P}</p>
    <div class="flow" data-src="flows/{SLUG}.json"></div>

    <h2 id="shape">4. รูปแบบข้อมูล: อะไรอยู่ตรงไหน</h2>
    <div class="table-wrap"><table class="shape">
<tr><th>field</th><th>type</th><th>ความหมาย</th><th>ไฟล์ที่สร้าง</th><th>ไฟล์ที่อ่าน</th><th>path ใน container</th><th>path บน D:</th></tr>
{shape}</table></div>

    <h2 id="code">5. Code walkthrough</h2>
    <p>{D.CODE_P} (คลิกเพื่อเปิดบรรทัดบน GitHub ที่ commit ที่ปักหมุด):</p>
    <ul>
{refs()}
    </ul>

    <h2 id="handson">6. Hands-on</h2>
    <p>{D.HANDS_P}</p>
{parts_html()}{cmds_html()}{hands}
{after_html(D)}
    <h2 id="github">7. ขั้นตอน GitHub ท้ายบท</h2>
    <p>ทุกกล่องรันที่ <code>D:\\hermes-learn\\hermes-anatomy</code> · ชุดคำสั่งนี้ผ่านบน Windows แล้วในบท 11-22 · <b>ยังไม่ต้อง merge: {PASTE}ก่อน</b> แล้ว Claude จะอัปเดต PR #{PRN} ตามผลจริง{D.GH_EXTRA}</p>
{gh}
    <h2 id="design">8. ใช้ต่อยอดตอนออกแบบระบบยังไง</h2>
    <p>{D.DESIGN}</p>

    <h2 id="checklist">9. Checklist</h2>
    <ul class="checklist" data-key="lesson-{NN}">
{checklist}
    </ul>

    <h2 id="quiz">10. Quiz</h2>
{quiz}
  </main>
</body>
</html>
'''


def notes():
    hands = "\n\n".join(part_md(i) + box_md(i, b) for i, b in enumerate(B, 1))
    gh = "\n\n".join(box_md(i, b) for i, b in enumerate(G, len(B) + 1))
    shape = "\n".join("| " + " | ".join(strip(c).replace("|", "\\|") for c in r) + " |" for r in D.SHAPE_ROWS)
    quiz = "\n".join(f"{strip(q)}\n" + "\n".join(f"   - {'**' if j == a else ''}{strip(o)}{'**' if j == a else ''}" for j, o in enumerate(opts)) + f"\n   ({strip(why)})" for a, q, opts, why in D.QUIZ)
    ML = {x["id"]: x["label"] for x in D.MAIN["nodes"]}
    main_steps = "\n".join(f"{j + 1}. **{ML[s['from']]} → {ML[s['to']]}** ({s['label']}): {s.get('simple') or strip(s['explain'])}" + (f" · *เปรียบเทียบ:* {s['analogy']}" if s.get("analogy") else "") for j, s in enumerate(D.MAIN["steps"]))
    def _io(s):
        if not s.get("io"):
            return ""
        ind = lambda t: "\n".join("      " + l for l in t.split("\n"))
        return f"\n   - ▶ ข้อมูลเข้า:\n      ```text\n{ind(s['io']['in'])}\n      ```\n   - ◀ ข้อมูลออก:\n      ```text\n{ind(s['io']['out'])}\n      ```"
    main_steps = "\n".join(l + _io(s) for l, s in zip(main_steps.split("\n"), D.MAIN["steps"]))
    files = "\n".join(f"- {x}" for x in D.FILES_MD)
    goals = "\n".join(f"- {x}" for x in D.GOALS)
    openq = "\n".join(f"- {x}" for x in D.OPEN_Q)
    return f"""# บท {NN}: {TITLE}

- {D.PHASE_TXT} · anatomy: {", ".join(f"`{a}`" for a in D.ANATOMY)} · shell: {D.SHELLS_MD}
- issue #{ISN} · PR #{PRN} · หน้าเว็บ `site/lessons/{SLUG}.html`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`) · image `{IMG}`

{D.NOTES_TOP}
> **diagram:** ข้อ 7 ของทุกขั้นคือขั้นย่อยของ diagram การทำงานของโปรแกรมในเว็บ · คำอธิบายภาษาง่าย/คำเปรียบเทียบใส่เฉพาะขั้นย่อยที่ใหม่หรือเข้าใจยาก

{summary_md(D)}{learn_md(D, "## 1. เป้าหมาย: บทนี้จะได้เรียนรู้อะไร")}

## 1.1 ความรู้ที่ต้องมีก่อน

{D.PREREQ}

{html_to_md(D.CONCEPT)}

## 3. โปรแกรมทำงานต่อกันยังไง

ดู diagram ในหน้าเว็บหัวข้อ 3 (ภาพรวม) และใต้ทุกกล่องในหัวข้อ 6 ไฟล์ข้อมูล `site/flows/{SLUG}.json` (ภาพรวม = `nodes`/`steps`, รายขั้น = `flows.b01` ... `flows.b{len(ALL):02d}`) · ขั้นย่อยมี `label`, `explain`, `payload` และเฉพาะขั้นที่ใหม่/ยากมี `simple` + `analogy`

{main_steps}

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
{shape}

## 5. ไฟล์ที่ต้องอ่าน (upstream a6d60eda)

{files}

## 6. ขั้นตอนบนเครื่องผู้เรียน

{strip(D.HANDS_P)}

{parts_md()}{cmds_md()}

{hands}

{after_md(D)}## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `{R}` · ยืนยันบน Windows แล้วในบท 11-22 · **ยังไม่ต้อง merge: {PASTE}ก่อน**{strip(D.GH_EXTRA)}

{gh}

## 8. ใช้ต่อยอดตอนออกแบบระบบยังไง

{strip(D.DESIGN)}

## 9. Quiz

{quiz}

## 10. Definition of Done

- [ ] ผู้เรียนแปะผล 📋 ทั้งหมดแล้ว (ไม่มี key) Claude แก้บทตามผลจริงใน PR #{PRN}
- [ ] `docker compose run --rm check` ผ่าน
- [ ] merge PR #{PRN}, tag `lesson-{NN}`, `/v/{NN}/` เปิดได้, ปิด issue #{ISN}

## 11. คำถามค้าง

{openq}
"""


def issue():
    steps = "\n".join((f"\n**{PART_AT[i]['title']}** (ทำเพื่อ: {PART_AT[i]['why']})\n\n" if i in PART_AT else "") + f"{i}. {SHL[b['sh']]} `{b['cmd'].splitlines()[0]}`{' 📋' if b['clip'] else ''}" for i, b in enumerate(B, 1))
    goals = "\n".join(f"- {x}" for x in D.GOALS)
    files = "\n".join(f"- {x}" for x in D.FILES_MD)
    checks = "\n".join(f"- [ ] {strip(x)}" for x in D.CHECKLIST)
    openq = "\n".join(f"- {x}" for x in D.OPEN_Q)
    return f"""📄 ขั้นตอนเต็ม (notes): [notes/{SLUG}.md]({NOTES_BR}) (หลัง merge: [บน main]({NOTES_MAIN}))

{learn_md(D, "## เป้าหมาย: บทนี้จะได้เรียนรู้อะไร")}

## ความรู้ที่ต้องมีก่อน
{D.PREREQ}

## ไฟล์ที่ต้องอ่าน
upstream (commit a6d60eda, v0.23.6):
{files}

## ขั้นตอนบนเครื่องผู้เรียน
{"ผ่านบน Windows แล้ว (" + D.TESTED + ") · ผลตัวอย่างส่วนใหญ่ในบทเป็นผลจริงจาก Windows" if getattr(D, "TESTED", "") else "ยังไม่ได้ทดสอบบน Windows (ผลในบทเป็นผลจริงจาก cloud)"} · ครบ 6 ส่วน + diagram การทำงานของโปรแกรมรายขั้นใน notes และหน้าเว็บ · **ห้ามแปะ API key / เนื้อ `hermes-data\\.env`**

{steps}

## Checklist ย่อย
{checks}

## แผนภาพ
```mermaid
{D.MERMAID}
```

## ขั้นตอน GitHub ท้ายบท
`gh pr checkout {PRN}` · `docker compose up -d` (ดูเว็บ) · `git pull` · `gh pr checks {PRN}` · `gh pr merge {PRN} --merge` · `git switch main` · `git pull` · `git submodule update --init` · `git log --oneline -5` · `gh release create lesson-{NN} ...` · `gh workflow run pages.yml ...` · `docker compose down`

## คำถามค้าง
{openq}

## Definition of Done
- [ ] ผู้เรียนแปะผล 📋 (ไม่มี key) และ PR อัปเดตตามผลจริง
- [ ] check ผ่าน · merge · tag `lesson-{NN}` · `/v/{NN}/` เปิดได้ · ปิด issue
"""


if __name__ == "__main__":
    flows_json = {"title": D.MAIN_TITLE, "intro": D.MAIN_INTRO,
                  "nodes": D.MAIN["nodes"], "steps": D.MAIN["steps"], "flows": FLOWS}
    w = lambda p, s: open(os.path.join(ROOT, p), "w", encoding="utf-8").write(s)
    w(f"site/lessons/{SLUG}.html", page())
    w(f"notes/{SLUG}.md", notes())
    w(f"site/flows/{SLUG}.json", json.dumps(flows_json, ensure_ascii=False, indent=2) + "\n")
    os.makedirs("/tmp/gen", exist_ok=True)
    open(f"/tmp/gen/issue{NN}.md", "w", encoding="utf-8").write(issue())
    print("ok", len(ALL), "boxes")
