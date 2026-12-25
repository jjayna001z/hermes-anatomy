# gloss55.py: คำศัพท์บท 55 → site/data/glossary.json  (ใช้: python3 gloss55.py <glossary.json>)
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gdump import dump
T = {"55": {"terms": [
 {"id": "hermes-profile", "term": "profile ของ Hermes", "simple": "Hermes อีกตัวในเครื่องเดียวกันที่มีโฟลเดอร์บ้านของตัวเอง ทั้งตัวตน ความจำ แชต และ cron (`hermes_cli/profiles.py:1340`) · คนละเรื่องกับ `profiles` ใน compose.yaml", "analogy": "พนักงานอีกคนในร้านเดียวกัน มีล็อกเกอร์ของตัวเอง"},
 {"id": "active-profile", "term": "`active_profile`", "simple": "ไฟล์ที่จำว่าคำสั่งที่ไม่ใส่ `-p` จะไปหาตัวไหน ไม่มีไฟล์ = default (`hermes_cli/profiles.py:1954`)", "analogy": "ป้ายหน้าเคาน์เตอร์ว่าวันนี้ใครรับสายหลัก"},
 {"id": "multiplex-gateway", "term": "multiplex (gateway ตัวเดียวดูแลหลาย profile)", "simple": "gateway process เดียวรับงานและเดินนาฬิกา cron ให้ทุก profile ไม่ต้องเปิดเพิ่ม (`hermes_cli/profiles.py:1098`)", "analogy": "ผู้จัดการคนเดียวดูแลพนักงานทุกคน"},
 {"id": "profile-export", "term": "`profile export` (ไฟล์ `.tar.gz`)", "simple": "แพ็กบ้านของ profile เป็นไฟล์เดียว ตัด `.env` ออก แต่ความจำและประวัติแชตยังอยู่ (`hermes_cli/profiles.py:2118`)", "analogy": "ย้ายล็อกเกอร์ทั้งตู้ใส่กล่อง ถอดกุญแจร้านออก แต่สมุดบันทึกยังอยู่ข้างใน"}],
 "seeAlso": ["hermes-home", "compose-profile", "soul-md", "memory-files", "gateway", "cron-ticker", "sandbox"]}}
if __name__ == "__main__":
    p = sys.argv[1]
    g = json.load(open(p, encoding="utf-8"))
    g["lessons"].update(T)
    open(p, "w", encoding="utf-8").write(dump(g))
