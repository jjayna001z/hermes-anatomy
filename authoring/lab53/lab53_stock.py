# lab53_stock.py: "ตัวเฝ้า" (--monitor-script) พิมพ์สต๊อกทั้งหมดแบบคงที่ ห้ามพิมพ์เวลา
# Hermes เอา stdout ไปทำ hash: เหมือนครั้งก่อน = ไม่ปลุก Claude, ต่าง = ปลุก Claude พร้อม diff
import csv

for r in csv.DictReader(open("/opt/data/lab53/stock.csv", encoding="utf-8-sig")):
    print(f"{r['สินค้า']} | เหลือ {r['เหลือ']} | ขั้นต่ำ {r['ขั้นต่ำ']} | {r['สถานะ']}")
