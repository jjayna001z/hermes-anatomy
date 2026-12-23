# gloss54.py: คำศัพท์บท 54 → site/data/glossary.json  (ใช้: python3 gloss54.py <glossary.json>)
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gdump import dump
T = {"54": {"terms": [
 {"id": "gateway-hook", "term": "gateway hook (`HOOK.yaml` + `handler.py`)", "simple": "โค้ดที่ gateway เรียกเมื่อเกิดเหตุการณ์ เช่น `agent:start` · ใช้จดหรือแจ้งต่อ ห้ามการใช้ tool ไม่ได้ (`gateway/hooks.py:66`)", "analogy": "กริ่งหน้าประตูร้าน ดังเมื่อมีคนเข้าออก"},
 {"id": "hermes-plugin", "term": "plugin ของ Hermes", "simple": "โฟลเดอร์ที่มี `plugin.yaml` กับ `__init__.py` เพิ่ม tool และ hook ให้ Hermes โดยไม่แก้โค้ดเดิม ต้องเปิดด้วย `plugins enable` (`hermes_cli/plugins_context.py:282`)", "analogy": "เครื่องครัวเสริมที่ซื้อมาเสียบเพิ่ม"},
 {"id": "shell-hook", "term": "shell hook (`pre_tool_call`)", "simple": "โปรแกรมที่ Hermes รันก่อนใช้ tool ส่งข้อมูลเป็น JSON ทาง stdin และพิมพ์ block เพื่อห้ามได้ (`agent/shell_hooks.py:647`)", "analogy": "ยามหน้าตู้เซฟที่ตรวจก่อนทุกครั้ง"},
 {"id": "fail-open", "term": "fail open / fail closed", "simple": "fail open = ยามใช้ไม่ได้ก็ปล่อยผ่าน (ค่าเริ่มต้นของ shell hook) · fail closed = ยามใช้ไม่ได้ให้ห้ามไว้ก่อน (`agent/shell_hooks.py:148`)", "analogy": "ไฟดับแล้วประตูปลดล็อกเอง กับไฟดับแล้วประตูล็อกค้าง"},
 {"id": "pre-llm-call", "term": "`pre_llm_call` (แนบ context)", "simple": "จังหวะก่อนส่งข้อความของคุณไปหา Claude โปรแกรมของเราพิมพ์ `context` เพื่อแนบข้อมูลเพิ่ม เช่น สต็อกล่าสุด (`agent/shell_hooks.py:680`)", "analogy": "คนส่งโพยให้เชฟก่อนเริ่มทำอาหาร"},
 {"id": "hook-drift", "term": "script drift (ไฟล์เปลี่ยนหลังอนุญาต)", "simple": "ไฟล์ของยามถูกแก้หลังได้ใบอนุญาต แต่ใบเดิมยังใช้ได้ ตรวจเจอด้วย `hooks doctor` (`hermes_cli/hooks.py:83`)", "analogy": "เปลี่ยนตัวยามแต่ยังใช้บัตรของคนเก่า"},
 {"id": "safe-mode", "term": "`--safe-mode`", "simple": "เปิด Hermes แบบไม่โหลด config, plugin และ hook ของเรา ใช้หาว่าปัญหามาจากของเสริมไหม (`hermes_cli/main.py:2713`)", "analogy": "ปิดเครื่องเสริมทุกตัวในครัว แล้วดูว่าเตายังเสียอยู่ไหม"}],
 "seeAlso": ["tool-registry", "tool-search-deferral", "approval-gate", "config-yaml", "stdin-redirect", "skills"]}}
if __name__ == "__main__":
    p = sys.argv[1]
    g = json.load(open(p, encoding="utf-8"))
    g["lessons"].update(T)
    open(p, "w", encoding="utf-8").write(dump(g))
