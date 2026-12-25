# stock-note.py: shell hook ของเหตุการณ์ pre_llm_call Hermes รันก่อนส่งข้อความของคุณไปหา Claude (1 ครั้งต่อ 1 ข้อความ)
# พิมพ์ {"context": "..."} = แนบข้อความนี้ต่อท้ายข้อความของผู้ใช้
import json

stock = open("/opt/data/lab54/stock.txt", encoding="utf-8-sig").read().strip()
print(json.dumps({"context": "ข้อมูลล่าสุดของร้าน lab54: " + stock}, ensure_ascii=False))
