# gloss53.py: คำศัพท์บท 53 → site/data/glossary.json  (ใช้: python3 gloss53.py <glossary.json>)
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gdump import dump
T = {"53": {"terms": [
 {"id": "cron-ticker", "term": "cron ticker (นาฬิกาของ cron)", "simple": "thread ใน gateway ที่ตื่นทุก 60 วินาทีมาดูว่างานไหนถึงเวลา (`cron/scheduler_provider.py:480`, `cron/jobs.py:109`) · ปิด gateway = ไม่มีงานรัน", "analogy": "ยามที่เดินมาดูสมุดนัดทุกนาที ยามไม่อยู่ก็ไม่มีใครปลุกใคร"},
 {"id": "cron-expression", "term": "cron expression (เช่น `0 8 * * 1-5`)", "simple": "ตารางเวลา 5 ช่อง: นาที ชั่วโมง วันที่ เดือน วันในสัปดาห์ · `*` = ทุกค่า (`cron/jobs.py:791`)", "analogy": "ตั้งนาฬิกาปลุก 08:00 เฉพาะวันจันทร์ถึงศุกร์"},
 {"id": "monitor-script", "term": "monitor script (ตัวเฝ้า)", "simple": "โปรแกรมที่ cron รันก่อน ถ้าผลเหมือนครั้งก่อนจะไม่ปลุก Claude ถ้าต่างจะปลุกพร้อม diff (`cron/monitor.py:155`)", "analogy": "กล้องหน้าบ้านที่โทรหาคุณเฉพาะตอนมีอะไรขยับ"},
 {"id": "catch-up-run", "term": "catch-up run (รอบชดเชย)", "simple": "เมื่อเครื่องปิดจนพลาดหลายนัด Hermes ยุบเป็นรอบเดียวตอนเปิดกลับมา และจดแถว `missed` ไว้ (`cron/missed_runs.py:78`)", "analogy": "หนังสือพิมพ์ที่ค้าง 5 วัน คุณอ่านฉบับล่าสุดฉบับเดียว"}],
 "seeAlso": ["paused-cron-job", "gateway", "sqlite", "skill-md", "tool-search-deferral", "stream-json"]}}
if __name__ == "__main__":
    p = sys.argv[1]
    g = json.load(open(p, encoding="utf-8"))
    g["lessons"].update(T)
    open(p, "w", encoding="utf-8").write(dump(g))
