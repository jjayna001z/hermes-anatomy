# guard.py: hook แบบที่ 2 (shell hook) Hermes รันไฟล์นี้ก่อนใช้ tool แล้วส่งข้อมูลมาทาง stdin เป็น JSON
# พิมพ์ {"action": "block", ...} = ห้ามใช้ tool ครั้งนี้ · ไม่พิมพ์อะไร = ปล่อยผ่าน
import json, sys

call = json.load(sys.stdin)
target = json.dumps(call.get("tool_input") or {}, ensure_ascii=False)
if "secret" in target.lower():
    print(json.dumps({"action": "block", "message": "guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret"}, ensure_ascii=False))
