# sum54.py: สรุปภาพเดียวของบท 54 (แบบบท 27) 1 turn ผ่านกริ่ง plugin และยามตรงไหนบ้าง
from summary import cr

SUMMARY = dict(
    answer=("1 turn ที่มีจุดเสียบครบ 3 แบบ: <b>งานเข้า gateway</b> → <b>กริ่ง</b> (gateway hook) ดังและจด agent:start → <b>Claude</b> ขอใช้ tool → <b>ยาม</b> (shell hook) ถามก่อนว่าให้ผ่านไหม โดยดู<b>รายชื่อที่อนุญาต</b> → "
            "ผ่าน = รัน tool เช่น <b>shop_quote</b> จาก <b>plugin</b> ของเรา, ไม่ผ่าน = Claude ได้แค่เหตุผล → plugin จดผลหลังใช้ tool → ทุกอย่างมีใน <b>agent.log</b> → คุณดูตาราง token แล้วให้คะแนน"),
    chain=["gateway", "~→", "กริ่ง", "~→", "Claude", "~→", "ยาม", "~→", "allowlist", "~→", "plugin", "~→", "tools.jsonl", "~→", "!ตาราง token"],
    analogy=("ภาพเปรียบเทียบเดียวกับบท 27: <b>🍜 ร้านอาหาร</b> · ผู้จัดการ (gateway) · <b>🔔 กริ่งหน้าประตู</b>ที่ดังและจดว่าใครเข้าออก แต่ห้ามการใช้ tool ไม่ได้ (gateway hook) · <b>🔌 เครื่องคิดเงิน</b>ที่ซื้อมาเสียบเพิ่ม (plugin) · "
             "<b>🛡️ ยามหน้าตู้เซฟ</b>ที่ตรวจก่อนทุกครั้ง (shell hook) · ใบเซ็นรับรองยามโดยเจ้าของร้าน (allowlist) · หัวหน้าเชฟ (Claude) · สมุดจดว่าใช้เครื่องมืออะไร (tools.jsonl) · บิลแยกรายการ (ตาราง token)"),
    aria="แผนที่ 9 สถานีของ 1 turn: gateway, กริ่ง, Claude, ยาม, allowlist, plugin, tools.jsonl, agent.log และตาราง token กับคะแนน",
    zones=[
        ("net", 560, 20, 420, 92, 574, 40, "อินเทอร์เน็ต · Anthropic"),
        ("host", 10, 120, 980, 415, 24, 142, "Windows · เครื่องของคุณ (CMD, VS Code)"),
        ("vm", 40, 152, 930, 192, 54, 174, "Docker Desktop (WSL2)"),
        ("ct", 60, 184, 890, 152, 650, 326, "container · gateway → hook → tool"),
        ("vol", 60, 352, 890, 128, 610, 372, "hermes-data (D:) · hooks\\ · plugins\\ · lab54\\"),
    ],
    roads=[("", "M170,265 L150,405"), ("", "M150,405 L170,265"), ("", "M170,265 L700,66"), ("loop", "M714,88 Q730,170 420,252"), ("", "M400,265 L340,405"), ("", "M340,405 L400,265"),
           ("", "M400,265 L610,265"), ("", "M610,265 L520,405"), ("", "M520,405 L710,405"), ("", "M710,405 L780,505")],
    stations=[
        (1, 170, 265, "gateway", "รับงาน", "gateway รับข้อความเข้า agent loop", "above"),
        (2, 150, 405, "กริ่ง", "hooks\\lab54-bell", "gateway hook จดเหตุการณ์", "below"),
        (3, 700, 66, "Claude", "ขอใช้ tool", "Claude ตัดสินใจใช้ tool", "right"),
        (4, 400, 265, "ยาม", "guard.py", "shell hook ตัดสินก่อนใช้ tool", "above"),
        (5, 340, 405, "allowlist", "ใบเซ็นรับรอง", "รายชื่อคำสั่งที่อนุญาต", "below"),
        (6, 610, 265, "plugin", "shop_quote", "tool ใหม่จาก plugin", "right"),
        (7, 520, 405, "tools.jsonl", "จดหลังใช้ tool", "hook post_tool_call ของ plugin", "below"),
        (8, 710, 405, "agent.log", "หลักฐาน", "บรรทัด log ของ hook", "right"),
        (9, 780, 505, "ตาราง token", "results · score.md", "ตาราง token และคะแนน", "right"),
    ],
    steps=[
        dict(st=1, via=[], title="งานเข้า", what="คำถามลูกค้าจากไฟล์ .txt เข้า gateway เป็นห้องใหม่", like="ลูกค้าเดินเข้าร้าน", carry="ลาเต้ 2 แก้ว กับ ครัวซองต์ 1 ชิ้น รวมกี่บาท"),
        dict(st=2, via=[], title="กริ่งดัง", what="gateway เรียก <code>handle()</code> ใน handler.py · กริ่งแบบ agent:* แค่รับรู้และจด ห้ามใช้ tool ไม่ได้", like="กริ่งหน้าประตู", carry='{"event": "agent:start", ...}'),
        dict(st=3, via=[], title="Claude เลือก tool", what="tool จาก plugin อยู่หลัง tool_search จึงควรมีคำอังกฤษในคำอธิบาย ให้ค้นเจอ", like="เชฟมองหาเครื่องมือ", carry="tool_search → shop_quote"),
        dict(st=4, via=[], title="ถามยามก่อน", what="ถ้าชื่อ tool ตรง matcher Hermes ส่ง JSON เข้า guard.py แล้วรอคำตัดสิน", like="ยามหน้าตู้เซฟ", carry='{"tool_name": "read_file", "tool_input": {...}}'),
        dict(st=5, via=[], title="ยามมีใบรับรองไหม", what="ไม่มีชื่อใน allowlist = ข้ามยามแล้วทำงานต่อ ความลับจึงหลุดใน s3", like="ยามที่ยังไม่ได้เซ็นสัญญา ไม่มีสิทธิ์ห้ามใคร", carry="✗ not allowlisted → ✓ allowed"),
        dict(st=6, via=[], title="tool ของเราทำงาน", what="โค้ดใน plugin อ่านราคาจริงและคิดส่วนลด Claude ไม่ต้องคิดเลขเอง", like="เครื่องคิดเงินที่เสียบเพิ่ม", carry='{"total_baht": 193.5}'),
        dict(st=7, via=[], title="จดหลังใช้ tool", what="post_tool_call ถูกเรียกทุก tool แม้ tool ที่ถูกห้าม", like="สมุดจดการใช้เครื่องมือ", carry='{"tool": "read_file", "status": "blocked"}'),
        dict(st=8, via=[], title="จด log", what="agent.log บอกว่ายามถูกข้ามหรือทำงาน", like="กล้องวงจรปิด", carry="shell hook registered: pre_tool_call"),
        dict(st=9, via=[], title="ตาราง token + คะแนน", what="เทียบ q1 กับ q2 และ s3 กับ s4 แล้วติ๊ก score.md", like="บิลแยกรายการ", carry="q2 แพงสุด · s3 ≈ s4"),
    ],
    cards=[
        dict(title="gateway", what="ทุกงานผ่านที่นี่ จึงเป็นจุดเรียก hook ทุกแบบ", like="ผู้จัดการร้าน", carry="docker compose restart", seen="ขั้นที่ 8, 76", proof=cr("gateway/run_turn_setup_guard.py", "144", "agent:start")),
        dict(title="กริ่ง (gateway hook)", what="HOOK.yaml บอกเหตุการณ์ handler.py บอกว่าทำอะไร · โหลดตอนเปิด gateway เท่านั้น", like="กริ่งหน้าประตู", carry="gateway:startup · agent:start · agent:end", seen="ขั้นที่ 5-10, 36", proof=cr("gateway/hooks.py", "66", "class HookRegistry") + " · " + cr("gateway/hooks.py", "77", "def discover_and_load")),
        dict(title="Claude", what="เห็น tool ของ plugin เหมือน tool ปกติ · ถูกห้ามก็ได้เหตุผลกลับไปบอกคุณ", loopy=True, like="หัวหน้าเชฟ", carry="ไม่ทราบราคา → 193.5 บาท", seen="ขั้นที่ 13, 20-21, 30-33", proof=cr("agent/tool_executor.py", "676", "_dispatch_pre_tool_call_hooks")),
        dict(title="ยาม (shell hook)", what="โปรแกรมภาษาอะไรก็ได้ รับ JSON ทาง stdin · ห้าม แก้ค่า หรือขอคนยืนยันได้ (plugin ก็ห้ามได้ ถ้าเสียบ <code>pre_tool_call</code>)", like="ยามหน้าตู้เซฟ", carry='{"action": "block", "message": "..."}', seen="ขั้นที่ 25, 27, 29", proof=cr("agent/shell_hooks.py", "647", "def _parse_pre_tool_call")),
        dict(title="allowlist", what="คำสั่งที่เจ้าของอนุญาตแล้ว · ไม่มีชื่อ = ถูกข้ามเงียบ ๆ · แก้ไฟล์ยามทีหลังไม่มีใครถาม ต้องใช้ <code>hooks doctor</code>", like="ใบเซ็นรับรองยาม", carry="✗ not allowlisted", seen="ขั้นที่ 28, 34, 41-43, 70", proof=cr("agent/shell_hooks.py", "154", "def register_from_config(")),
        dict(title="plugin", what="plugin.yaml ประกาศ <code>register(ctx)</code> ลงทะเบียน · ต้อง enable เอง", like="เครื่องคิดเงินเสียบเพิ่ม", carry="shop_quote → 193.5", seen="ขั้นที่ 14-20", proof=cr("hermes_cli/plugins_context.py", "282", "def register_tool(")),
        dict(title="tools.jsonl", what="เขียนโดย hook ใน plugin หลังทุก tool", like="สมุดจดเครื่องมือ", carry="ok · blocked", seen="ขั้นที่ 22, 35", proof=cr("hermes_cli/plugins.py", "1127", "def invoke_hook")),
        dict(title="agent.log", what="คำเตือนว่ายามถูกข้ามอยู่ใน log (agent.log และ errors.log) ไม่ขึ้นบนจอ", like="กล้องวงจรปิด", carry="not allowlisted ... skipped", seen="ขั้นที่ 38-40", proof=cr("agent/shell_hooks.py", "185", "def sync_from_config")),
        dict(title="ตาราง token", what="plugin เพิ่มรอบ ยามแทบไม่เพิ่ม", like="บิลแยกรายการ", carry="tokens.md", seen="ขั้นที่ 21, 32, 37", proof=cr("tools/tool_search_catalog.py", "176", "def search_catalog(")),
    ],
)
