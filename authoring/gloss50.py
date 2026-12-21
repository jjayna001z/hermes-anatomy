# gloss50.py: คำศัพท์บท 50 → site/data/glossary.json  (ใช้: python3 gloss50.py <glossary.json>)
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gdump import dump
T = {"50": {"terms": [
 {"id": "named-session", "term": "session ที่มีชื่อ (`-c ชื่อ` / `--create-if-missing`)", "simple": "`hermes chat -c lab50-demo` = ต่อห้องสนทนาที่ตั้งชื่อ (title) ไว้ ประวัติของห้องถูกโหลดจาก state.db ทุก turn · ถ้ายังไม่มีห้องชื่อนี้ต้องใส่ `--create-if-missing` ให้สร้างใหม่ (`hermes_cli/_parser.py:288`, `:290`) · ไม่ใส่ `-c` = ห้องใหม่ที่จำอะไรไม่ได้", "analogy": "จองโต๊ะในชื่อตัวเอง มาครั้งหน้าบอกชื่อ พนักงานก็พาไปโต๊ะเดิมที่มีบิลเก่าค้างอยู่"},
 {"id": "cumulative-tokens", "term": "token สะสมของ session", "simple": "ตัวเลข `tokens` ในบรรทัด `result` ของ stream-json และคอลัมน์ token ในตาราง sessions เป็นยอดรวมตั้งแต่เปิดห้อง ไม่ใช่ของ turn ล่าสุด (`agent/turn_usage.py:25`) · ต้องลบกับยอดของ turn ก่อนจึงได้ token ต่อ turn · ใน stream-json `input` รวม cache แล้ว แต่ใน state.db `input_tokens` คือเฉพาะส่วนที่ไม่ได้มาจาก cache", "analogy": "ใบเสร็จสะสมของโต๊ะ อยากรู้ว่าจานล่าสุดเท่าไรต้องเอายอดใหม่ลบยอดเก่า"},
 {"id": "session-search", "term": "`session_search` (ค้นห้องสนทนาเก่า)", "simple": "tool ที่ค้นข้อความในทุก session ผ่านดัชนีค้นหาเต็มข้อความ (FTS) ของ state.db ทำให้ห้องใหม่หยิบข้อมูลจากห้องเก่ามาตอบได้ (`tools/session_search_tool.py:980`) · ใน image นี้ถูกซ่อนหลัง `tool_search` จึงมีรอบคุยกับ Claude เพิ่มและกิน token มาก", "analogy": "พนักงานเปิดสมุดบัญชีย้อนหลังหาว่าเคยมีลูกค้าสั่งเมนูนี้ที่โต๊ะไหน"},
 {"id": "sqlite-readonly", "term": "เปิด SQLite แบบอ่านอย่างเดียว (`mode=ro`)", "simple": "เปิดไฟล์ฐานข้อมูลด้วย URI `file:/opt/data/state.db?mode=ro` สคริปต์จะอ่านได้แต่เขียนไม่ได้ จึงไม่ทำให้ข้อมูลของ Hermes เสียแม้สคริปต์มีบั๊ก และอ่านพร้อมกับที่ Hermes เขียนได้เพราะ state.db ใช้โหมด WAL", "analogy": "ขอดูสมุดบัญชีผ่านกระจก อ่านได้ทุกหน้าแต่จับปากกาเขียนไม่ได้"}],
 "seeAlso": ["session", "sqlite", "wal", "oneshot", "prompt-caching", "cache-read-write", "stream-json", "tool-search-deferral"]}}
if __name__ == "__main__":
    p = sys.argv[1]
    g = json.load(open(p, encoding="utf-8"))
    g["lessons"]["50"] = T["50"]
    open(p, "w", encoding="utf-8").write(dump(g))
