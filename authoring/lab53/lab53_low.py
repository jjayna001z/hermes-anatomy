# lab53_low.py: งาน cron แบบไม่ใช้ Claude (--no-agent) stdout ของไฟล์นี้ = ผลของงานทั้งหมด
# ไม่มีของขาด = ไม่พิมพ์อะไรเลย = Hermes เงียบ (ไม่ส่งข้อความ ไม่เสีย token)
import csv

rows = list(csv.DictReader(open("/opt/data/lab53/stock.csv", encoding="utf-8-sig")))
low = [r for r in rows if r["สถานะ"] == "ขายอยู่" and int(r["เหลือ"]) < int(r["ขั้นต่ำ"])]
if low:
    print("ของใกล้หมด (ต่ำกว่าขั้นต่ำ):")
    for r in low:
        print(f"- {r['สินค้า']}: เหลือ {r['เหลือ']} (ขั้นต่ำ {r['ขั้นต่ำ']})")
