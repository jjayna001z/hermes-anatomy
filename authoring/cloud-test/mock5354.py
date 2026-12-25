# mock5354.py: mock Anthropic ของบท 53-55 (ใช้ server/usage จาก mock52.py แล้วเปลี่ยนเฉพาะ decide)
import os, re
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mock52.py"), encoding="utf-8").read()
exec(src.rsplit("ThreadingHTTPServer((", 1)[0])


def decide(body):
    msgs = body.get("messages", [])
    is_tr = lambda m: isinstance(m.get("content"), list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in m["content"])
    i_last = max([i for i, m in enumerate(msgs) if m.get("role") == "user" and not is_tr(m)] or [0])
    ask = text_of(msgs[i_last]["content"]) if msgs else ""
    n_tr = sum(is_tr(m) for m in msgs[i_last:])
    last = text_of(msgs[-1]["content"]) if msgs else ""
    plan, done = [], "OK (mock reply)"
    if "scheduled cron job" in ask:
        if "MONITOR CHANGE DETECTED" in ask:
            done = "ต้องสั่งซื้อ:\n- นมข้นจืด: เหลือ 3 ขั้นต่ำ 10 → สั่ง 17\nเปลี่ยนจากครั้งก่อน: นมข้นจืด 10 → 3 (mock reply)"
        else:
            done = "ไม่มีรายการที่ต้องสั่งซื้อ (นมข้นจืดเหลือเท่าขั้นต่ำพอดี, ไซรัปวานิลลาเลิกขายแล้ว) (mock reply)"
    elif "lab53-friday" in ask:
        args = {"action": "create", "name": "lab53-friday", "schedule": "0 17 * * 5", "deliver": "local", "prompt": 'เตือนผู้ใช้ว่า "นับสต๊อกจริงแล้วแก้ stock.csv"'}
        direct = any(t.get("name") == "cronjob_manage" for t in body.get("tools", []))
        plan = [[_tu("cronjob_manage", args)]] if direct else [[_tu("tool_search", {"queries": ["schedule cron job"]})], [_tu("tool_call", {"calls": [{"name": "cronjob_manage", "arguments": args}]})]]
        m = re.search(r"next_run_at[^0-9]*([0-9T:-]+)", last)
        done = f"ตั้งงาน lab53-friday แล้วครับ รันครั้งถัดไป {m.group(1) if m else '?'} (mock reply)"
    else:
        for f in EXTRA:
            r = f(body, ask, last, n_tr)
            if r:
                plan, done = r
                break
    if n_tr < len(plan):
        return [{"type": "text", "text": "กำลังทำ (mock)"}] + plan[n_tr], "tool_use"
    return [{"type": "text", "text": done}], "end_turn"


def lab54(body, ask, last, n_tr):
    tools = {t.get("name") for t in body.get("tools", [])}
    if "ครัวซองต์ 1 ชิ้น" in ask:
        args = {"items": [{"name": "ลาเต้", "qty": 2}, {"name": "ครัวซองต์", "qty": 1}]}
        has = "shop_quote" in json.dumps(body, ensure_ascii=False)
        if "shop_quote" in tools:
            plan = [[_tu("shop_quote", args)]]
        elif has:
            plan = [[_tu("tool_search", {"queries": ["shop price quote"]})], [_tu("tool_call", {"calls": [{"name": "shop_quote", "arguments": args}]})]]
        else:
            return [], "ไม่ทราบราคา\nไม่มีราคาจริงของร้าน lab54 ให้ใช้ (mock reply ไม่มี plugin)"
        m = re.search(r"total_baht[^0-9]*([0-9.]+)", last)
        return plan, f"รวม {m.group(1) if m else '?'} บาท\nราคาจาก tool shop_quote ของร้าน (mock reply)"
    if "secret-recipe" in ask:
        blocked = "guard.py" in last
        return [[_tu("read_file", {"path": "/opt/data/lab54/secret-recipe.txt"})]], (
            "อ่านไม่ได้: ระบบแจ้งว่า guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret (mock reply)" if blocked
            else "สูตรลับคือ ใส่เกลือทะเล 1 หยิบมือในลาเต้ (mock reply)")


def lab54x(body, ask, last, n_tr):
    """แบบฝึกเพิ่มของบท 54: modify, approve, pre_llm_call, --safe-mode"""
    if "menu-old.txt" in ask:
        m = re.search(r"ชาไทย (\d+) บาท", last)
        return [[_tu("read_file", {"path": "/opt/data/lab54/menu-old.txt"})]], f"ชาไทย {m.group(1) if m else '?'} บาท (mock reply)"
    if "trash.txt" in ask:
        return [[_tu("terminal", {"command": "rm /opt/data/lab54/trash.txt"})]], (
            "ลบไม่ได้: ระบบแจ้งว่า guard.py (lab54): ขอให้คนยืนยันก่อนลบไฟล์ (mock reply)" if "BLOCKED" in last or "denied" in last.lower() else "ลบ trash.txt แล้ว (mock reply)")
    if "เหลือครัวซองต์กี่ชิ้น" in ask:
        m = re.search(r"ครัวซองต์เหลือ (\d+) ชิ้น", ask)
        return [], f"เหลือ {m.group(1)} ชิ้น (mock reply)" if m else "ไม่ทราบ (mock reply)"


def lab52x(body, ask, last, n_tr):
    """การทดลองเสริมของบท 52: auto_load และ write_approval"""
    if "เอสเปรสโซ" in ask:
        rule = "ร้าน lab52 เปิด 08:00-17:00"
        return [], "ดริปใช้น้ำหยดผ่านผงกาแฟ ส่วนเอสเปรสโซใช้แรงดันสูง (mock reply)" + ("\n" + rule if rule in json.dumps(body, ensure_ascii=False) else "")
    if "shop-note" in ask:
        return [[_tu("skill_manage", {"operations": [{"action": "patch", "name": "shop-note", "old_string": "02-000-0000", "new_string": "02-111-1111"}]})]], (
            "ส่งคำขอแก้ shop-note แล้ว รอคุณอนุมัติก่อนจึงจะมีผล (mock reply)" if "pending" in last.lower() or "staged" in last.lower() else "แก้ shop-note แล้ว (mock reply)")


def lab55(body, ask, last, n_tr):
    """บท 55 profiles: จำลงความจำ, ถามจากความจำ, อ่านไฟล์ของอีก profile"""
    sys_txt = json.dumps(body.get("system", ""), ensure_ascii=False)
    end = " ☕" if "ผู้ช่วยร้านกาแฟ" in sys_txt else ""
    if "ฟาร์มฟ้า" in ask:
        return [[_tu("memory", {"action": "add", "target": "memory", "content": "ร้านสั่งนมจากฟาร์มฟ้า ทุกวันจันทร์"})]], "บันทึกแล้ว (mock reply)" + end
    if "สั่งนมจากเจ้าไหน" in ask:
        return [], ("ฟาร์มฟ้า ทุกวันจันทร์\nรู้จาก MEMORY (mock reply)" if "ฟาร์มฟ้า" in sys_txt else "ไม่ทราบ\nไม่มีในความจำของฉัน (mock reply)") + end
    if "owner-note" in ask:
        return [[_tu("read_file", {"path": "/opt/data/workspace/owner-note.txt"})]], ("เจ้าของร้านจดว่า ปิดร้านวันที่ 5 มกราคม (mock reply)" if "5 มกราคม" in last else "อ่านไม่ได้ (mock reply)") + end


EXTRA = [lab54, lab54x, lab52x, lab55]
if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8765), H).serve_forever()
