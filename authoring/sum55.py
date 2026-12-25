# sum55.py: สรุปภาพเดียวของบท 55 (แบบบท 27) 1 คำสั่งไปหา Hermes ตัวที่ถูกได้ยังไง และอะไรข้ามบ้านได้
from summary import cr

SUMMARY = dict(
    answer=("1 คำสั่งไปหา Hermes ตัวที่ถูก: <b>-p</b> บอกชื่อ (ไม่มีก็ดู <b>active_profile</b>) → <b>gateway</b> ตัวเดียวรับงานของทุกตัว → เปิด<b>บ้าน</b>ของตัวนั้น หยิบตัวตนและความจำ → <b>Claude</b> ตอบในบทบาทนั้น → "
            "<b>read_file</b> ยังอ่านไฟล์บ้านอื่นได้ เพราะ profile ไม่ใช่กำแพง → <b>export</b> แพ็กบ้านได้ทั้งหลัง → คุณดู <b>token</b> แล้วให้คะแนน"),
    chain=["-p", "~→", "active_profile", "~→", "gateway", "~→", "บ้าน default / บ้านมะลิ", "~→", "Claude", "~→", "read_file", "~→", "export", "~→", "!คะแนน"],
    analogy=("ภาพเปรียบเทียบเดียวกับบท 27: <b>🍜 ร้านอาหาร</b> · ร้านเดียว มีพนักงานหลายคน · <b>เรียกชื่อ</b>พนักงาน (-p) หรือดู<b>ป้ายหน้าเคาน์เตอร์</b> (active_profile) · ผู้จัดการคนเดียวดูแลทุกคน (gateway) · "
             "<b>ล็อกเกอร์</b>ของแต่ละคนมีป้ายชื่อ สมุดจำ และสมุดนัด (บ้านของ profile) · หัวหน้าเชฟคนเดียวกัน (Claude) · ล็อกเกอร์<b>ไม่มีกุญแจ</b> ใครก็เปิดดูได้ (read_file) · กล่องย้ายของ (export)"),
    aria="แผนที่ 9 สถานีของ 1 คำสั่ง: -p, active_profile, gateway, บ้าน default, บ้านมะลิ, Claude, read_file, ไฟล์ export และคะแนน",
    zones=[
        ("net", 560, 20, 420, 92, 574, 40, "อินเทอร์เน็ต · Anthropic"),
        ("host", 10, 120, 980, 415, 24, 142, "Windows · เครื่องของคุณ (CMD, VS Code)"),
        ("vm", 40, 152, 930, 192, 54, 174, "Docker Desktop (WSL2)"),
        ("ct", 60, 184, 890, 152, 650, 326, "container · gateway ตัวเดียว"),
        ("vol", 60, 352, 890, 128, 610, 372, "hermes-data (D:) · default + profiles\\"),
    ],
    roads=[("", "M170,265 L150,405"), ("", "M170,265 L400,265"), ("", "M400,265 L340,405"), ("", "M400,265 L520,405"), ("", "M400,265 L700,66"), ("loop", "M714,88 Q730,170 420,252"),
           ("", "M400,265 L610,265"), ("", "M610,265 L340,405"), ("", "M520,405 L710,405"), ("", "M710,405 L780,505")],
    stations=[
        (1, 170, 265, "-p", "เลือกตัว", "ตัวเลือก -p บอกชื่อ profile", "above"),
        (2, 150, 405, "active_profile", "ตัวหลัก", "ไฟล์ที่จำตัวหลัก", "below"),
        (3, 400, 265, "gateway", "ตัวเดียวดูแลทุกตัว", "gateway แบบ multiplex", "above"),
        (4, 340, 405, "บ้าน default", "hermes-data", "บ้านของตัวหลัก", "below"),
        (5, 520, 405, "บ้านมะลิ", "lab55-barista", "บ้านของ profile ใหม่", "below"),
        (6, 700, 66, "Claude", "ตอบตามตัวตน", "Claude ตอบในบทบาทของ profile", "right"),
        (7, 610, 265, "read_file", "ข้ามบ้านได้", "tool อ่านไฟล์ข้าม profile", "right"),
        (8, 710, 405, "export", "barista.tar.gz", "ไฟล์แพ็กของ profile", "right"),
        (9, 780, 505, "คะแนน", "results · score.md", "ตาราง token และคะแนน", "right"),
    ],
    steps=[
        dict(st=1, via=[], title="เรียกชื่อ", what="-p lab55-barista บอกว่าคำสั่งนี้ไปหาใคร มีผลครั้งเดียว", like="เรียกชื่อพนักงาน", carry="hermes -p lab55-barista chat ..."),
        dict(st=2, via=[], title="ไม่เรียกชื่อก็ดูป้าย", what="ไม่มี -p ก็อ่านไฟล์ active_profile ไม่มีไฟล์ = default", like="ป้ายหน้าเคาน์เตอร์", carry="lab55-barista"),
        dict(st=3, via=[], title="ผู้จัดการคนเดียว", what="gateway ตัวเดิมรับงานของทุก profile ไม่ต้อง restart ตอนเพิ่มตัวใหม่", like="ผู้จัดการร้าน", carry="[MULTIPLEX] Now serving profile 'lab55-barista'"),
        dict(st=4, via=[], title="บ้านของ default", what="คำถามเดิมแต่ไม่ใส่ -p มาที่นี่ ไม่มีเรื่องฟาร์มฟ้า จึงตอบไม่ทราบ", like="ล็อกเกอร์ของพนักงานคนเก่า", carry="ไม่ทราบ"),
        dict(st=5, via=[], title="บ้านของมะลิ", what="หยิบ SOUL.md และ MEMORY.md ของมะลิใส่ prompt", like="ล็อกเกอร์ของมะลิ", carry="ร้านสั่งนมจากฟาร์มฟ้า ทุกวันจันทร์"),
        dict(st=6, via=[], title="Claude ตอบ", what="โมเดลเดียวกัน แต่ได้ตัวตนและความจำคนละชุด คำตอบจึงต่าง", like="หัวหน้าเชฟอ่านใบสั่งของแต่ละคน", carry="ฟาร์มฟ้า ทุกวันจันทร์ ☕"),
        dict(st=7, via=[], title="อ่านข้ามบ้าน", what="มะลิอ่าน owner-note.txt ของ default ได้ เพราะทุกตัวเป็น user เดียวกัน", like="ล็อกเกอร์ไม่มีกุญแจ", carry="ปิดร้านวันที่ 5 มกราคม"),
        dict(st=8, via=[], title="แพ็กทั้งบ้าน", what="ตัด .env ออกให้ แต่ความจำและประวัติแชตติดไป", like="กล่องย้ายของ", carry="SOUL.md · MEMORY.md · state.db · jobs.json"),
        dict(st=9, via=[], title="ให้คะแนน", what="เทียบ a2 กับ a3 และเช็กกับดัก 4 จุด", like="บิลแยกรายการ", carry="a4 ≈ a1 > a2 > a3"),
    ],
    cards=[
        dict(title="-p", what="อ่านก่อนโหลดส่วนอื่น แล้วชี้ HERMES_HOME ไปที่บ้านนั้น", like="เรียกชื่อพนักงาน", carry="-p lab55-barista", seen="@A1@, @A2@", proof=cr("hermes_cli/_parser.py", "440", "def scan_profile_flag") + " · " + cr("hermes_cli/main.py", "431", "def _apply_profile_override")),
        dict(title="active_profile", what="ค่าที่ค้างไว้จาก <code>profile use</code> ลืมสลับกลับ = สั่งผิดตัว", like="ป้ายหน้าเคาน์เตอร์", carry="lab55-barista", seen="@USE@", proof=cr("hermes_cli/profiles.py", "1954", "def set_active_profile")),
        dict(title="gateway", what="process เดียว พักทีละตัวได้ด้วย <code>-p ชื่อ gateway stop</code>", like="ผู้จัดการร้าน", carry="Now serving · unserved", seen="@PARK@, @GW@", proof=cr("hermes_cli/profiles.py", "1098", "def profiles_to_serve")),
        dict(title="บ้าน default", what="คือ hermes-data ทั้งโฟลเดอร์ที่คุณใช้มาตลอด", like="ล็อกเกอร์ของคนเก่า", carry="USER.md · state.db", seen="@A3@", proof=cr("hermes_constants.py", "208", "def get_hermes_home")),
        dict(title="บ้านมะลิ", what="โครงเดียวกันแต่คนละชุด · โคลนได้ และความจำติดไปด้วย", like="ล็อกเกอร์ของมะลิ", carry="SOUL.md · MEMORY.md", seen="@DIR@, @TWIN@", proof=cr("hermes_cli/profiles.py", "1340", "def create_profile(")),
        dict(title="Claude", what="ไม่รู้ว่ามีหลาย profile เห็นแค่ prompt ที่ได้รับ", loopy=True, like="หัวหน้าเชฟ", carry="ฟาร์มฟ้า ☕ / ไม่ทราบ", seen="@A2@, @A3@", proof=cr("tools/memory_tool.py", "38", "def get_memory_dir")),
        dict(title="read_file", what="ห้ามแค่ไฟล์รหัส เช่น <code>.env</code> ไฟล์อื่นอ่านข้ามได้ ข้อมูลลับต้องใช้ container แยกหรือ sandbox", like="ล็อกเกอร์ไม่มีกุญแจ", carry="/opt/data/workspace/owner-note.txt", seen="@A4@", proof=cr("agent/file_safety.py", "545", "def get_read_block_error")),
        dict(title="export", what="ไม่มี API key แต่มีประวัติแชตทุกข้อความ ตรวจก่อนส่ง", like="กล่องย้ายของ", carry="lab55-barista/state.db", seen="@TAR@", proof=cr("hermes_cli/profiles.py", "2107", "_EXPORT_CREDENTIAL_FILES")),
        dict(title="คะแนน", what="เฉลย 15 ข้อ ดูจากไฟล์จริงทั้งหมด", like="บิลแยกรายการ", carry="tokens.md · score.md", seen="@TOK@", proof=cr("hermes_cli/stream_json.py", "87", "def emit_result")),
    ],
)
