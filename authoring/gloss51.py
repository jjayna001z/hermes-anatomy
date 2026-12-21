# gloss51.py: คำศัพท์บท 51 → site/data/glossary.json  (ใช้: python3 gloss51.py <glossary.json>)
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gdump import dump
T = {"51": {"terms": [
 {"id": "memory-files", "term": "ไฟล์ความจำ (`MEMORY.md` / `USER.md`)", "simple": "ความจำถาวรของ Hermes คือไฟล์ Markdown 2 ไฟล์ใน `hermes-data\\memories` (`get_memory_dir()` `tools/memory_tool.py:38`): `MEMORY.md` = โน้ตของ agent (สภาพแวดล้อม ธรรมเนียม บทเรียน) จุ 2,200 ตัวอักษร · `USER.md` = โปรไฟล์ผู้ใช้ จุ 1,375 ตัวอักษร · รายการคั่นด้วยบรรทัด `§`", "analogy": "สมุดโน้ต 2 เล่มของพนักงาน เล่มหนึ่งจดเรื่องงาน อีกเล่มจดเรื่องลูกค้าประจำ"},
 {"id": "frozen-memory-snapshot", "term": "snapshot ความจำที่แช่แข็ง", "simple": "ตอนเปิดห้องใหม่ Hermes อ่านไฟล์ความจำแล้วถ่ายเป็นก้อนข้อความแปะเข้า system prompt และใช้ก้อนนั้นทั้งห้อง การเขียนความจำกลางห้องลงไฟล์ทันทีแต่ไม่เปลี่ยน prompt ของห้องนั้น เพื่อให้ prompt cache ยังตรง (`format_for_system_prompt()` `tools/memory_tool_store.py:655`)", "analogy": "สำเนาสมุดที่วางบนโต๊ะเชฟตอนเปิดโต๊ะ ใครเขียนสมุดเล่มจริงเพิ่ม สำเนาบนโต๊ะเดิมก็ไม่เปลี่ยน"},
 {"id": "memory-tool", "term": "tool `memory`", "simple": "tool ที่ Claude ใช้เขียนความจำถาวร: `action` = add / patch / remove (ใน `operations` หลายรายการต่อครั้งได้), `target` = memory หรือ user · ก่อนเขียนตรวจข้อความอันตรายและเพดานตัวอักษร แล้วตอบเป็น % ที่ใช้ไป (`memory_tool()` `tools/memory_tool.py:222`, `MemoryStore.add()` `tools/memory_tool_store.py:403`)", "analogy": "ปากกาของพนักงานที่มีด่านตรวจในตัว เขียนคำต้องห้ามไม่ได้ และเตือนเมื่อสมุดใกล้เต็ม"},
 {"id": "memory-load-scan", "term": "ด่านตรวจความจำตอนโหลด (`[BLOCKED: ...]`)", "simple": "ทุกครั้งที่เปิดห้องใหม่ `load_from_disk()` ตรวจทุกรายการในไฟล์ความจำแบบ strict รวมรายการที่แก้ด้วยมือ ถ้าเจอรูปแบบอันตราย (เช่น prompt_injection, send_to_url) จะแทนด้วยป้าย `[BLOCKED: ...]` ใน system prompt จด WARNING ลง log แต่ไม่ลบไฟล์ดิบ (`tools/memory_tool_store.py:223`)", "analogy": "ยามหน้าครัวเจอของต้องห้ามในกระเป๋า ไม่ทิ้งเงียบ ๆ แต่แปะป้ายกักไว้ให้เจ้าของมาจัดการ"}],
 "seeAlso": ["system-prompt", "prompt-size", "prompt-caching", "cache-read-write", "prompt-injection-scan", "named-session", "bind-mount"]}}
if __name__ == "__main__":
    p = sys.argv[1]
    g = json.load(open(p, encoding="utf-8"))
    g["lessons"]["51"] = T["51"]
    open(p, "w", encoding="utf-8").write(dump(g))
