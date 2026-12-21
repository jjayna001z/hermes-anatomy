# tokens.py: ตาราง token ต่อ turn จากใบบันทึก stream-json + ยอดรวมใน state.db (บท 50 ใช้ต่อในบท 51)
# รัน: docker compose exec -T -u hermes hermes python3 - lab50 < lab50\tokens.py
# ระวัง: tokens ใน event "result" เป็นยอดสะสมของทั้ง session (ไม่ใช่ของ turn เดียว)
#        และ "input" รวม cache_read + cache_write ไว้แล้ว สคริปต์นี้จึงลบกับ turn ก่อนหน้าของ session เดียวกัน
import glob, json, os, sqlite3, sys

LAB = sys.argv[1] if len(sys.argv) > 1 else "lab50"
RES = f"/opt/data/{LAB}/results"
K = ("input", "output", "cache_read", "cache_write")
rows, last, sids = [], {}, []
for path in sorted(glob.glob(f"{RES}/*.jsonl"), key=os.path.getmtime):   # เรียงตามเวลาที่เขียนไฟล์ = ลำดับ turn
    tools, res = [], None
    for line in open(path, encoding="utf-8"):
        try:
            e = json.loads(line)
        except ValueError:
            continue                                   # ข้ามบรรทัดที่ไม่ใช่ JSON
        if e.get("type") == "tool_use":
            tools.append(e.get("name"))
        elif e.get("type") == "result":
            res = e
    if not res:
        continue
    sid = res.get("session_id", "")
    now = {k: (res.get("tokens") or {}).get(k, 0) for k in K}
    before = last.get(sid, dict.fromkeys(K, 0))
    d = {k: now[k] - before[k] for k in K}             # ของ turn นี้ = ยอดสะสมตอนนี้ − ยอดสะสมของ turn ก่อน
    last[sid] = now
    sids.append(sid)
    fresh = d["input"] - d["cache_read"] - d["cache_write"]   # ส่วนที่ไม่ได้ใช้/ไม่ได้เขียน cache
    rows.append((os.path.basename(path), sid[6:14], ",".join(f"{t}×{tools.count(t)}" if tools.count(t) > 1 else t for t in dict.fromkeys(tools)) or "-", d["input"], fresh, d["cache_read"], d["cache_write"], d["output"]))

H = ("ไฟล์ (1 ไฟล์ = 1 turn)", "session", "tool ที่ใช้", "prompt รวม", "ใหม่", "cache_read", "cache_write", "output")
W = (22, 8, max([20] + [len(r[2]) for r in rows]), 10, 6, 10, 11, 6)   # คอลัมน์ tool กว้างตามชื่อที่ยาวที่สุด
fmt = lambda c: "| " + " | ".join(str(x)[:w].ljust(w) if j < 3 else str(x).rjust(w) for j, (x, w) in enumerate(zip(c, W))) + " |"
out = [f"# ผลการใช้ token ของ {LAB} (ต่อ turn)", "", fmt(H), "|" + "|".join("-" * (w + 2) for w in W) + "|"]
tot = [0] * 5
for r in rows:
    out.append(fmt(r))
    tot = [a + b for a, b in zip(tot, r[3:])]
out.append(fmt(("รวมทุก turn", "", "", *tot)))
big = max(rows, key=lambda r: r[3]) if rows else None
if big:
    out.append(f"\nturn ที่ prompt ใหญ่สุด: {big[0]} ({big[3]} token, ใช้ tool: {big[2]})")

db = sqlite3.connect("file:/opt/data/state.db?mode=ro", uri=True)
out += ["", "ยอดสะสมใน state.db (ตาราง sessions · input = เฉพาะส่วนที่ไม่ได้มาจาก cache):"]
for sid in dict.fromkeys(sids):
    r = db.execute("SELECT title, api_call_count, input_tokens, output_tokens, cache_read_tokens, cache_write_tokens FROM sessions WHERE id = ?", (sid,)).fetchone()
    if r:
        out.append(f"- {sid[6:14]} ({r[0] or 'ไม่มีชื่อ'}): api_calls={r[1]} input={r[2]} output={r[3]} cache_read={r[4]} cache_write={r[5]}")
text = "\n".join(out) + "\n"
print(text, end="")
open(f"{RES}/tokens.md", "w", encoding="utf-8").write(text)
print(f"\nบันทึกตารางนี้ลง {RES}/tokens.md แล้ว")
