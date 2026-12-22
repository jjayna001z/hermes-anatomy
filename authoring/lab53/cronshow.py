# cronshow.py: ส่องข้อมูลของ cron แบบอ่านอย่างเดียว (jobs.json, executions.db, output) + ตาราง token ของแต่ละรอบ
# รัน: docker compose exec -T -u hermes hermes python3 - < lab53\cronshow.py
#      เติมคำท้ายขีดได้: last lab53-brief = ผลรอบล่าสุดของงานนั้น · tokens = ตาราง token และเขียน results/tokens.md
import glob, json, os, sqlite3, sys

CRON, RES = "/opt/data/cron", "/opt/data/lab53/results"
ro = lambda p: sqlite3.connect(f"file:{p}?mode=ro", uri=True)
jobs = json.load(open(f"{CRON}/jobs.json", encoding="utf-8"))["jobs"] if os.path.exists(f"{CRON}/jobs.json") else []
jobs = [j for j in jobs if j["name"].startswith("lab53")]             # ดูเฉพาะงานของบทนี้

if "last" in sys.argv:
    for j in jobs:
        files = sorted(glob.glob(f"{CRON}/output/{j['id']}/*.md"))
        if j["name"] == sys.argv[-1] and files:
            text = open(files[-1], encoding="utf-8").read()
            print(f"{j['name']}/{os.path.basename(files[-1])}  ({len(files)} ไฟล์)")
            for mark in ("## MONITOR CHANGE DETECTED", "## Response", "**Status:**", "---\n"):   # ตัดส่วน prompt ยาว ๆ ทิ้ง
                if mark in text:
                    part = text[text.rindex(mark):] if mark != "## MONITOR CHANGE DETECTED" else text[text.index(mark):text.index("### Current output")]
                    print(part.strip().strip("-").strip() + "\n")
                    if mark != "## MONITOR CHANGE DETECTED":
                        break
    sys.exit()

if "tokens" not in sys.argv:
    print("jobs.json (งานของบทนี้):" if jobs else "jobs.json: ยังไม่มีงานของบทนี้")
    for j in jobs:
        print(f"  {j['id']}  {j['name']}")
        keep = ("schedule", "repeat", "state", "next_run_at", "last_run_at", "last_status", "no_agent", "script", "monitor_script", "monitor_state", "deliver")
        for k in keep:
            if j.get(k) not in (None, False):
                print(f"    {k}: {json.dumps(j[k], ensure_ascii=False)}")
    print("\nexecutions.db (8 รอบล่าสุด: เริ่ม | จบ | แหล่งที่สั่ง | สถานะ):")
    for jid, src, st, a, b in ro(f"{CRON}/executions.db").execute(
            "SELECT job_id, source, status, claimed_at, finished_at FROM executions ORDER BY claimed_at DESC LIMIT 8").fetchall()[::-1]:
        print(f"  {jid} | {a[11:19]} | {(b or '-')[11:19]} | {src} | {st}")
    print("\noutput (ไฟล์ผลของแต่ละรอบ):")
    for j in jobs:
        for p in sorted(glob.glob(f"{CRON}/output/{j['id']}/*.md"))[-4:]:
            text = open(p, encoding="utf-8").read()
            st = [l for l in text.splitlines() if l.startswith("**Status:**")]
            print(f"  {j['name']}/{os.path.basename(p)}  {os.path.getsize(p):,} bytes  {st[0] if st else '(มีเนื้อหา)'}")
    sys.exit()

names = {j["id"]: j["name"] for j in jobs}
c1 = f"{RES}/c1-friday.jsonl"
chat = open(c1, encoding="utf-8", errors="replace").read() if os.path.exists(c1) else ""
out = ["# ผลการใช้ token ของ lab53", "", "| ห้อง (session) | แหล่ง | รอบ Claude | ใหม่ | cache_read | cache_write | output |", "|---|---|---|---|---|---|---|"]
tot = [0] * 5
for sid, src, title, *t in ro("/opt/data/state.db").execute(
        "SELECT id, source, title, api_call_count, input_tokens, cache_read_tokens, cache_write_tokens, output_tokens FROM sessions ORDER BY started_at"):
    if (src == "cron" and (title or "").startswith("lab53")) or sid in chat:   # cron ตั้งชื่อห้อง = ชื่องาน · เวลา
        out.append(f"| {'c1-friday (สั่งในแชต)' if sid in chat else title} | {src} | " + " | ".join(f"{x or 0:,}" for x in t) + " |")
        tot = [a + (b or 0) for a, b in zip(tot, t)]
out.append("| รวม | | " + " | ".join(f"{x:,}" for x in tot) + " |")
runs = ro(f"{CRON}/executions.db").execute("SELECT job_id, count(*) FROM executions WHERE status != 'missed' GROUP BY job_id").fetchall()
out += ["", "จำนวนรอบที่ cron รันจริง (นับจาก executions.db ไม่รวม missed):"] + [f"- {names[i]}: {c} รอบ" for i, c in runs if i in names]
text = "\n".join(out) + "\n"
print(text)
open(f"{RES}/tokens.md", "w", encoding="utf-8").write(text)
print(f"บันทึกตารางนี้ลง {RES}/tokens.md แล้ว")
