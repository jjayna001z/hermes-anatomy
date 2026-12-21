# summary.py: หัวข้อ "สรุปภาพเดียว" แบบบท 27 (journey + การ์ดสถานี) สำหรับบทปกติ
# D.SUMMARY = dict(answer, chain, analogy, aria, svg_extra, zones, roads, stations, steps, cards)
#   stations: [(n, x, y, lbl, sub, aria, side)]  side="below" | "right"
#   steps:    [dict(st, via, title, what, like, carry)]  → j-data ของ site.js journey()
#   cards:    [dict(title, what, like, carry, proof, loopy)]  เรียงตามเลขสถานี 1..N
import json
import re
from html import escape as E


def cr(p, l, exp, t=None):
    return f'<a class="code-ref" data-path="{p}" data-line="{l}" data-expect="{E(exp)}">{E(t or (p + ":" + l))}</a>'


ZONE = {"host": "z-host", "vm": "z-vm", "ct": "z-ct", "vol": "z-vol", "net": "z-net"}


def _svg(S):
    out = [f'<svg viewBox="0 0 1000 540" role="img" aria-label="{E(S["aria"])}">']
    for kind, x, y, w, h, tx, ty, label in S["zones"]:
        out.append(f'<g class="zone {ZONE[kind]}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/><text x="{tx}" y="{ty}">{E(label)}</text></g>')
    for cls, d in S["roads"]:
        out.append(f'<path class="road{(" " + cls) if cls else ""}" d="{d}"/>')
    out.extend(S.get("svg_extra", []))
    for n, x, y, lbl, sub, aria, side in S["stations"]:
        if side == "right":
            t = (f'<text class="lbl" x="{x + 34}" y="{y - 4}" style="text-anchor:start">{E(lbl)}</text>'
                 f'<text class="sub" x="{x + 34}" y="{y + 16}" style="text-anchor:start">{E(sub)}</text>')
        elif side == "above":
            t = f'<text class="lbl" x="{x}" y="{y - 52}">{E(lbl)}</text><text class="sub" x="{x}" y="{y - 34}">{E(sub)}</text>'
        else:
            t = f'<text class="lbl" x="{x}" y="{y + 44}">{E(lbl)}</text><text class="sub" x="{x}" y="{y + 62}">{E(sub)}</text>'
        out.append(f'<g class="st" data-st="{n}" tabindex="0" role="button" aria-label="สถานี {n}: {E(aria)}">'
                   f'<circle cx="{x}" cy="{y}" r="22"/><text class="num" x="{x}" y="{y}">{n}</text>{t}</g>')
    x0, y0 = S["stations"][0][1], S["stations"][0][2]
    out.append(f'<circle class="packet" r="9" cx="{x0}" cy="{y0}"/>')
    out.append("</svg>")
    return "\n".join(out)


def summary_html(D):
    S = getattr(D, "SUMMARY", None)
    if not S:
        return ""
    chain = "".join(f'<li class="arrow">{E(c[1:])}</li>' if c.startswith("~") else
                    (f'<li class="loop">{E(c[1:])}</li>' if c.startswith("!") else f"<li>{E(c)}</li>") for c in S["chain"])
    data = json.dumps(S["steps"], ensure_ascii=False).replace("</", "<\\/")
    cards = []
    for c in S["cards"]:
        cards.append(f'''      <li class="station{" loopy" if c.get("loopy") else ""}">
        <h3>{c["title"]}</h3>
        <div class="pair">
          <div><span class="k">โปรแกรมทำอะไร</span>{c["what"]}</div>
          <div class="like"><span class="k">🍜 ในร้านอาหาร</span>{c["like"]}</div>
        </div>
        <div class="carry"><span class="k meta">ของที่ถืออยู่ในมือ (ผลจริงจากบทนี้)</span><pre>{E(c["carry"])}</pre></div>
        <p class="proof"><b>เห็นได้ที่:</b> {c["seen"]}<br><b>โค้ด:</b> {c["proof"]}</p>
      </li>''')
    n = len(S["stations"])
    return f'''
    <h2 id="one-picture">สรุปภาพเดียวจบ (อ่านก่อนลงมือ หรือกลับมาทบทวนหลังทำเสร็จ)</h2>
    <p class="answer"><b>คำตอบสั้นที่สุด:</b> {S["answer"]}</p>
    <ul class="chain" aria-label="เส้นทางย่อ">{chain}</ul>
    <p>กด <b>▶ เล่น</b> ดูก้อนข้อมูลสีแดงวิ่ง หรือกด <b>ถัดไป ▶</b> ทีละขั้น · กดที่วงกลมเลขไหนก็ได้เพื่อกระโดดไปสถานีนั้น · กรอบสี: <span style="color:var(--host)">Windows</span> › <span style="color:var(--vm)">Docker Desktop</span> › <span style="color:var(--container)">container</span> · <span style="color:var(--volume)">hermes-data</span> = ไดรฟ์ D: · <span style="color:var(--external)">อินเทอร์เน็ต</span> · {S["analogy"]}</p>
    <div class="journey">
      <div class="j-scroll">
{_svg(S)}
      </div>
      <div class="controls">
        <button type="button" data-act="reset">⏮ เริ่มใหม่</button>
        <button type="button" data-act="prev">◀ ย้อน</button>
        <button type="button" data-act="play">▶ เล่น</button>
        <button type="button" data-act="next">ถัดไป ▶</button>
        <span class="count" aria-live="polite"></span>
      </div>
      <div class="caption" aria-live="polite"></div>
      <script type="application/json" class="j-data">{data}</script>
    </div>
    <p class="meta">ถ้าเครื่องตั้งค่า "ลดการเคลื่อนไหว" (prefers-reduced-motion) ก้อนข้อมูลจะกระโดดไปสถานีถัดไปเลยไม่วิ่ง</p>

    <h3 id="stations">{n} สถานี ทีละสถานี: โปรแกรมจริง เทียบ ร้านอาหาร</h3>
    <ol class="stations">
{chr(10).join(cards)}
    </ol>
'''


def _md(s):
    s = re.sub(r"<code>(.*?)</code>", r"`\1`", s)
    s = re.sub(r"<b>(.*?)</b>", r"**\1**", s)
    s = re.sub(r'<a class="code-ref" data-path="([^"]*)" data-line="([^"]*)"[^>]*>.*?</a>', r"`\1:\2`", s)
    s = re.sub(r"<[^>]+>", "", s)
    return s.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&amp;", "&")


def summary_md(D):
    S = getattr(D, "SUMMARY", None)
    if not S:
        return ""
    chain = " ".join(c[1:] if c[0] in "~!" else c for c in S["chain"])
    steps = "\n".join(f"{i}. **สถานี {s['st']} · {s['title']}:** {s['what']} · *ร้านอาหาร:* {s['like']}" for i, s in enumerate(S["steps"], 1))
    cards = []
    for i, c in enumerate(S["cards"], 1):
        body = "\n".join("   " + l for l in c["carry"].split("\n"))
        cards.append(f"{i}. **{_md(c['title'])}**\n   - โปรแกรมทำอะไร: {_md(c['what'])}\n   - 🍜 ในร้านอาหาร: {_md(c['like'])}\n"
                     f"   - เห็นได้ที่: {_md(c['seen'])} · โค้ด: {_md(c['proof'])}\n   - ของที่ถืออยู่ในมือ:\n\n   ```text\n{body}\n   ```")
    return f"""## สรุปภาพเดียวจบ

**คำตอบสั้นที่สุด:** {_md(S['answer'])}

เส้นทางย่อ: {chain}

ในเว็บเป็นแผนที่ที่ก้อนข้อมูลวิ่งทีละขั้น (▶ เล่น / ถัดไป ▶) · {_md(S['analogy'])}

{steps}

### สถานีทีละสถานี

{chr(10).join(cards)}

"""
