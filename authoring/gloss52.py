# gloss52.py: คำศัพท์บท 52 → site/data/glossary.json  (ใช้: python3 gloss52.py <glossary.json>)
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gdump import dump
T = {"52": {"terms": [
 {"id": "skill-md", "term": "`SKILL.md` (ไฟล์ skill)", "simple": "1 skill = 1 โฟลเดอร์ใน `/opt/data/skills` ที่มีไฟล์ `SKILL.md` · ส่วนบนเป็น frontmatter (YAML ระหว่าง `---` สองเส้น มี `name`, `description`) ส่วนล่างเป็นวิธีทำงานที่ agent ต้องทำตาม (`hermes_constants.py:1407`)", "analogy": "ตำราอาหาร 1 เล่ม หน้าปกมีชื่อเมนูกับคำโปรย ข้างในเป็นสูตร"},
 {"id": "skills-index", "term": "ดัชนี skill (`<available_skills>`)", "simple": "ส่วนหนึ่งของ system prompt ที่มีแค่ชื่อและคำอธิบายสั้นของทุก skill ที่เปิดอยู่ (`agent/prompt_builder.py:1242`, `:1305`) · Claude อ่านดัชนีแล้วเลือกเองว่าจะโหลด skill ไหนด้วย `skill_view` (`tools/skills_tool.py:634`) จึงเรียกว่าโหลดทีละขั้น (progressive disclosure)", "analogy": "สารบัญตำราที่แปะหน้าครัว เชฟดูสารบัญก่อน แล้วค่อยหยิบเล่มที่ต้องใช้"},
 {"id": "skill-manage", "term": "`skill_manage` (agent สร้าง skill เอง)", "simple": "tool ที่ให้ agent สร้าง แก้ เขียนไฟล์เสริม หรือลบ skill ได้เอง (`tools/skill_manager_tool.py:471`) · ทุกการเปลี่ยนแปลงถูกจดลง `skills/.curator_ledger.jsonl` (`tools/skill_ledger.py:298`)", "analogy": "เชฟเขียนตำราเล่มใหม่เก็บเข้าตู้ แล้วลงชื่อในทะเบียนตำรา"},
 {"id": "skill-usage", "term": "`.usage.json` (สถิติการใช้ skill)", "simple": "ไฟล์ใน `/opt/data/skills` ที่นับ `view_count`, `use_count`, `last_used_at` และ `created_by` ของแต่ละ skill (`tools/skill_usage.py:51`, `:502`) · curator ใช้ข้อมูลนี้ตัดสินว่า skill ไหนควรเก็บหรือเลิกใช้", "analogy": "สมุดนับว่าตำราเล่มไหนถูกเปิดกี่ครั้ง ใครเป็นคนเขียน"}],
 "seeAlso": ["skills", "skill-preload", "config-yaml", "system-prompt", "tool-call", "prompt-caching", "stream-json"]}}
if __name__ == "__main__":
    p = sys.argv[1]
    g = json.load(open(p, encoding="utf-8"))
    g["lessons"]["52"] = T["52"]
    open(p, "w", encoding="utf-8").write(dump(g))
