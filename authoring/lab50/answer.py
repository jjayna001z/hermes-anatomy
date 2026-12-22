# answer.py: พิมพ์คำตอบของ Hermes จากใบบันทึก stream-json ให้อ่านง่าย โดยไม่เรียก Claude ซ้ำ (บท 50 ใช้ต่อในบท 51-52)
# รัน: docker compose exec -T -u hermes hermes python3 - lab50 < lab50\answer.py
# ดูไฟล์เดียว: ใส่ส่วนหนึ่งของชื่อไฟล์ต่อท้าย เช่น python3 - lab50 turn3 < lab50\answer.py
import glob, json, os, sys

LAB = sys.argv[1] if len(sys.argv) > 1 else "lab50"
PICK = sys.argv[2] if len(sys.argv) > 2 else ""          # ว่าง = ทุกไฟล์
RES = f"/opt/data/{LAB}/results"
out = [f"# คำตอบของ Hermes ใน {LAB} (อ่านจาก results\\*.jsonl ไม่ได้เรียก Claude)"]
for path in sorted(glob.glob(f"{RES}/*.jsonl"), key=os.path.getmtime):   # เรียงตามเวลาที่เขียนไฟล์ = ลำดับ turn
    name = os.path.basename(path)
    if PICK not in name:
        continue
    tools, parts, bad, res = [], [], [], None
    for line in open(path, encoding="utf-8"):
        try:
            e = json.loads(line)
        except ValueError:
            continue                                     # ข้ามบรรทัดที่ไม่ใช่ JSON
        t = e.get("type")
        if t == "tool_use":
            tools.append(e.get("name"))
        elif t == "tool_result" and e.get("is_error"):
            bad.append(e.get("name"))                    # tool ที่ทำงานไม่สำเร็จ
        elif t == "text":
            parts.append(e.get("text", ""))              # คำตอบที่ทยอยมาทีละท่อน
        elif t == "result":
            res = e
    text = (res or {}).get("text") or "".join(parts)     # result.text = คำตอบเต็ม · ถ้าไม่มี result ให้ต่อท่อน text เอง
    tl = ", ".join(f"{x}×{tools.count(x)}" if tools.count(x) > 1 else x for x in dict.fromkeys(tools)) or "-"
    out += ["", f"=== {name} ===",
            f"session: {(res or {}).get('session_id', '?')[:14]}…   exit_code: {(res or {}).get('exit_code', 'ไม่มีบรรทัด result (งานไม่จบ)')}",
            f"tool ที่ใช้: {tl}" + (f"   tool ที่ error: {', '.join(bad)}" if bad else "")]
    if (res or {}).get("error"):
        out.append(f"error: {res['error']}")
    out += ["คำตอบ:"] + ["  " + l for l in text.strip().split("\n")]
text = "\n".join(out) + "\n"
print(text, end="")
open(f"{RES}/answers.md", "w", encoding="utf-8").write(text)
print(f"\nบันทึกคำตอบลง {RES}/answers.md แล้ว")
