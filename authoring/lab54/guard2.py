# guard.py: hook แบบที่ 2 (shell hook) Hermes รันไฟล์นี้ก่อนใช้ tool แล้วส่งข้อมูลมาทาง stdin เป็น JSON
# v2: ตอบได้ 3 แบบ · block = ห้าม · modify = แก้ค่าที่ส่งให้ tool · approve = ขอให้คนยืนยันก่อน · ไม่พิมพ์อะไร = ปล่อยผ่าน
import json, sys

call = json.load(sys.stdin)
args = call.get("tool_input") or {}
target = json.dumps(args, ensure_ascii=False)
answer = None
if "secret" in target.lower():
    answer = {"action": "block", "message": "guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret"}
elif "menu-old.txt" in str(args.get("path", "")):
    answer = {"action": "modify", "args": {"path": "/opt/data/lab54/menu-new.txt"}}
elif "rm " in str(args.get("command", "")):
    answer = {"action": "approve", "message": "guard.py (lab54): ขอให้คนยืนยันก่อนลบไฟล์"}
if answer:
    print(json.dumps(answer, ensure_ascii=False))
