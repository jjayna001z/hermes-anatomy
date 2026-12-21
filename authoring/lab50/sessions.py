# sessions.py: ส่องตาราง sessions และ messages ใน state.db แบบอ่านอย่างเดียว (บท 50)
# รัน: docker compose exec -T -u hermes hermes python3 - < lab50\sessions.py
#      docker compose exec -T -u hermes hermes python3 - lab50-demo < lab50\sessions.py   (ดูข้อความของ session ชื่อ lab50-demo)
import sqlite3, sys, time

DB = "file:/opt/data/state.db?mode=ro"          # mode=ro = เปิดแบบอ่านอย่างเดียว ไม่แก้ฐานข้อมูลของ Hermes
db = sqlite3.connect(DB, uri=True)
db.row_factory = sqlite3.Row
t = lambda x: time.strftime("%H:%M:%S", time.localtime(x)) if x else "-"

n_s = db.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
n_m = db.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
print(f"state.db: {n_s} sessions, {n_m} messages")
print("ล่าสุด 5 session (เก่า → ใหม่):")
print(f"  {'id (12 ตัวแรก)':14} {'source':8} {'title':12} {'msg':>3} {'tool':>4} {'api':>3} {'input':>6} {'output':>6} {'c_read':>6} {'c_write':>7} {'start':>8} end_reason")
rows = db.execute("SELECT * FROM sessions ORDER BY started_at DESC LIMIT 5").fetchall()
for r in reversed(rows):
    print(f"  {r['id'][:14]:14} {r['source']:8} {(r['title'] or '-')[:12]:12} {r['message_count']:>3} {r['tool_call_count']:>4} {r['api_call_count']:>3} "
          f"{r['input_tokens']:>6} {r['output_tokens']:>6} {r['cache_read_tokens']:>6} {r['cache_write_tokens']:>7} {t(r['started_at']):>8} {r['end_reason'] or '-'}")

if len(sys.argv) > 1:                            # มีชื่อ session ส่งมา → แสดงข้อความทีละแถว
    s = db.execute("SELECT id FROM sessions WHERE title = ? ORDER BY started_at DESC LIMIT 1", (sys.argv[1],)).fetchone()
    if not s:
        sys.exit(f"ไม่พบ session ชื่อ {sys.argv[1]}")
    print(f"\nข้อความของ session '{sys.argv[1]}' ({s['id'][:14]}...):")
    for m in db.execute("SELECT id, role, tool_name, content, tool_calls FROM messages WHERE session_id = ? ORDER BY id", (s["id"],)):
        what = m["content"] or ""
        if m["tool_calls"]:
            what = "ขอ tool: " + m["tool_calls"][:60]
        print(f"  #{m['id']:<3} {m['role']:9} {(m['tool_name'] or ''):10} {what.replace(chr(10), ' ')[:70]}")
