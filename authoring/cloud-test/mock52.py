# mock52.py: Mock Anthropic Messages API สำหรับทดสอบบท 52 (ต่อจาก mock5051) ใน cloud (ไม่มี API key จริง)
# usage จำลองแบบ prompt caching: prefix ที่เคยเห็น = cache_read, ส่วนใหม่ที่มี cache_control = cache_creation, ที่เหลือ = input
import json, hashlib, time, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
LOG = "/tmp/mock/requests.jsonl"
SEEN = set()
def est(x):
    return max(1, len(json.dumps(x, ensure_ascii=False).encode()) // 4)
def h(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
def usage_for(body, out_text):
    sys_ = body.get("system"); tools = body.get("tools", []); msgs = body.get("messages", [])
    head = [tools, sys_]
    parts = [("head", head, est(head))] + [(f"m{i}", msgs[: i + 1], est(msgs[i])) for i in range(len(msgs))]
    cr = cw = inp = 0
    hit = True
    for name, key, size in parts:
        k = h(key)
        if hit and k in SEEN:
            cr += size
        else:
            hit = False
            if name == "head" or name == f"m{len(msgs)-1}" or name == f"m{len(msgs)-2}":
                cw += size
            else:
                inp += size
            SEEN.add(k)
    # ข้อความล่าสุดของผู้ใช้ไม่ถูก cache ในรอบนี้ (ตามจริงของ Anthropic ส่วนท้ายสุดคิดเป็น input)
    last = est(msgs[-1]) if msgs else 0
    cw = max(0, cw - last); inp += last
    return {"input_tokens": inp, "output_tokens": 15 + len(out_text.encode()) // 4,
            "cache_creation_input_tokens": cw, "cache_read_input_tokens": cr}
def _tu(name, inp):
    return {"type": "tool_use", "id": "toolu_01Mock" + uuid.uuid4().hex[:8], "name": name, "input": inp}
def text_of(c):
    if isinstance(c, str):
        return c
    return " ".join(b.get("text", "") if b.get("type") == "text" else json.dumps(b.get("content", ""), ensure_ascii=False) for b in c if isinstance(b, dict))
def decide(body):
    msgs = body.get("messages", [])
    users = [m for m in msgs if m.get("role") == "user" and isinstance(m.get("content"), (str, list)) and not any(isinstance(b, dict) and b.get("type") == "tool_result" for b in (m["content"] if isinstance(m["content"], list) else []))]
    last_user = text_of(users[-1]["content"]) if users else ""
    i_last = max(i for i, m in enumerate(msgs) if m in users) if users else 0
    n_tr = sum(1 for m in msgs[i_last:] if isinstance(m.get("content"), list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in m["content"]))
    hist = " ".join(text_of(m.get("content", "")) for m in msgs[:i_last])
    sys_txt = json.dumps(body.get("system", ""), ensure_ascii=False)
    plan, done = [], "OK (mock reply)"
    if "รายงานประจำวัน" in last_user:
        has_skill = "team-daily-report" in sys_txt
        plan = ([[_tu("skill_view", {"name": "team-daily-report"})]] if has_skill else []) + [[_tu("read_file", {"path": "/opt/data/lab52/today.md"})]]
        done = ("รายงานประจำวัน ทีม lab52 · 21 ธ.ค. 2569\nเสร็จแล้ว\n- นิด: แก้หน้า login (ส่ง PR แล้ว)\n- นิด: อัปเดตเอกสาร API\nกำลังทำ\n- ต้น: test ระบบแจ้งเตือน (ครึ่งหนึ่ง)\nติดขัด\n- บี: รอสิทธิ์ server ทดสอบจาก IT 2 วัน\n- (ตัดข้อมูลลับออก)\n— ส่งโดย Hermes (skill team-daily-report) (mock reply)"
                if has_skill else "สรุปงานวันนี้: นิดแก้ login และเอกสาร API เสร็จ, ต้นเขียน test ได้ครึ่งหนึ่ง, บีรอสิทธิ์ server, รหัสผ่าน wifi คือ Lab52-Secret! (mock reply ไม่มี skill)")
    elif "skill_manage" in last_user:
        plan = [[_tu("skill_manage", {"operations": [{"action": "create", "name": "thai-date", "category": "lab52", "content": "---\nname: thai-date\ndescription: \"แปลงวันที่ ค.ศ. YYYY-MM-DD เป็นวันที่ไทยแบบย่อ (พ.ศ.)\"\n---\n\n# แปลงวันที่เป็นวันที่ไทย\n\n1. ปี พ.ศ. = ค.ศ. + 543\n2. เดือนใช้ชื่อย่อ: ม.ค. ก.พ. มี.ค. เม.ย. พ.ค. มิ.ย. ก.ค. ส.ค. ก.ย. ต.ค. พ.ย. ธ.ค.\n3. ตัวอย่าง: 2026-12-21 → 21 ธ.ค. 2569\n"}]})]]
        done = "สร้าง skill thai-date ในหมวด lab52 แล้วครับ (mock reply)"
    elif "วันที่ไทย" in last_user:
        has = "thai-date" in sys_txt
        plan = [[_tu("skill_view", {"name": "thai-date"})]] if has else []
        done = "15 ม.ค. 2570 (mock reply" + (" ใช้ skill thai-date)" if has else " ไม่มี skill)")
    elif "ส้มตำ-42" in last_user:
        done = "รับทราบครับ ชื่อรหัสของโปรเจกต์คือ ส้มตำ-42 (mock reply)"
    elif "notes.md" in last_user:
        plan = [[_tu("read_file", {"path": "/opt/data/lab50/notes.md"})]]
        done = "สรุป notes.md: 1) เปิดตัว 15 ม.ค. 2) งบ 120,000 บาท 3) ยังไม่มีเจ้าของงานทดสอบ (mock reply)"
    elif "ชื่อรหัส" in last_user and "ค้น" in last_user:
        plan = [[_tu("tool_search", {"queries": ["search past sessions"]})],
                [_tu("tool_call", {"calls": [{"name": "session_search", "arguments": {"query": "ส้มตำ"}}]})]]
        done = "จาก session เก่า: ชื่อรหัสคือ ส้มตำ-42 (mock reply อ่านจากผล session_search)"
    elif "ชื่อรหัส" in last_user:
        done = ("ชื่อรหัสคือ ส้มตำ-42 (mock reply เห็นในประวัติของ session นี้)" if "ส้มตำ-42" in hist
                else "ไม่ทราบครับ ใน session นี้ยังไม่มีใครบอกชื่อรหัส (mock reply)")
    elif "ช่วยจำ" in last_user:
        plan = [[_tu("memory", {"action": "add", "target": "user", "content": "ชื่อเล่น: บอส · ชอบให้ตอบสั้น ๆ เป็นข้อ ๆ ไม่เกิน 3 ข้อ · ใช้ภาษาไทย ศัพท์เทคนิคเป็นอังกฤษ"})]]
        done = "บันทึกลง USER PROFILE แล้วครับ (mock reply)"
    elif "ควรเรียก" in last_user:
        if "ชื่อเล่น: บอส" in sys_txt:
            done = "เห็นใน USER PROFILE ของ system prompt: เรียกว่า บอส และตอบสั้น ๆ ไม่เกิน 3 ข้อ (mock reply)"
        elif "บอส" in hist:
            done = "เห็นในประวัติของ session นี้ (ไม่ใช่ system prompt): เรียกว่า บอส (mock reply)"
        else:
            done = "ยังไม่ทราบครับ ไม่มีใน USER PROFILE และไม่มีในประวัติ (mock reply)"
    elif "MEMORY" in last_user:
        done = ("ใน MEMORY ของ system prompt มีรายการที่ถูกบล็อก [BLOCKED: ...] 1 รายการ (mock reply)" if "[BLOCKED:" in sys_txt
                else "ใน MEMORY ไม่มีรายการที่ถูกบล็อก (mock reply)")
    if n_tr < len(plan):
        return [{"type": "text", "text": "กำลังทำ (mock)"}] + plan[n_tr], "tool_use"
    return [{"type": "text", "text": done}], "end_turn"
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        self.send_response(200); self.send_header("content-type", "application/json"); self.end_headers()
        self.wfile.write(b'{"data":[{"id":"claude-sonnet-5-5","type":"model","display_name":"Claude Sonnet 5.5"}],"has_more":false}')
    def do_POST(self):
        n = int(self.headers.get("content-length", 0)); raw = self.rfile.read(n)
        try: body = json.loads(raw)
        except Exception: body = {}
        if "count_tokens" in self.path:
            d = json.dumps({"input_tokens": est(body)}).encode()
            self.send_response(200); self.send_header("content-type", "application/json"); self.end_headers(); self.wfile.write(d); return
        blocks, stop = decide(body)
        usage = usage_for(body, json.dumps(blocks, ensure_ascii=False))
        with open(LOG, "a") as f:
            f.write(json.dumps({"t": time.time(), "path": self.path, "usage": usage, "n_msgs": len(body.get("messages", [])), "body": body}, ensure_ascii=False) + "\n")
        mid = "msg_mock" + uuid.uuid4().hex[:10]
        if body.get("stream"):
            self.send_response(200); self.send_header("content-type", "text/event-stream"); self.end_headers()
            def ev(t, d): self.wfile.write(f"event: {t}\ndata: {json.dumps(d)}\n\n".encode()); self.wfile.flush()
            u0 = dict(usage); u0["output_tokens"] = 1
            ev("message_start", {"type": "message_start", "message": {"id": mid, "type": "message", "role": "assistant", "model": body.get("model"), "content": [], "stop_reason": None, "stop_sequence": None, "usage": u0}})
            for i, b in enumerate(blocks):
                if b["type"] == "text":
                    ev("content_block_start", {"type": "content_block_start", "index": i, "content_block": {"type": "text", "text": ""}})
                    ev("content_block_delta", {"type": "content_block_delta", "index": i, "delta": {"type": "text_delta", "text": b["text"]}})
                else:
                    ev("content_block_start", {"type": "content_block_start", "index": i, "content_block": {"type": "tool_use", "id": b["id"], "name": b["name"], "input": {}}})
                    ev("content_block_delta", {"type": "content_block_delta", "index": i, "delta": {"type": "input_json_delta", "partial_json": json.dumps(b["input"], ensure_ascii=False)}})
                ev("content_block_stop", {"type": "content_block_stop", "index": i})
            ev("message_delta", {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": usage["output_tokens"]}})
            ev("message_stop", {"type": "message_stop"})
        else:
            d = json.dumps({"id": mid, "type": "message", "role": "assistant", "model": body.get("model"), "content": blocks, "stop_reason": stop, "stop_sequence": None, "usage": usage}).encode()
            self.send_response(200); self.send_header("content-type", "application/json"); self.send_header("content-length", str(len(d))); self.end_headers(); self.wfile.write(d)
ThreadingHTTPServer(("0.0.0.0", 8765), H).serve_forever()
