# memshow.py: ส่องความจำของ Hermes (MEMORY.md / USER.md) แบบเดียวกับที่ agent โหลดตอนเริ่ม session (บท 51)
# รัน: docker compose exec -T -u hermes hermes python3 - < lab51\memshow.py
import sys
sys.path.insert(0, "/opt/hermes")
from hermes_cli.config import load_config
from tools.memory_tool import get_memory_dir, get_builtin_memory_config, get_builtin_memory_store_flags
from tools.memory_tool_store import MemoryStore, ENTRY_DELIMITER

cfg = load_config() or {}
mc = get_builtin_memory_config(cfg)                     # หมวด memory: ใน config.yaml
on_mem, on_user = get_builtin_memory_store_flags(cfg)
print(f"config: memory_enabled={on_mem} user_profile_enabled={on_user} "
      f"memory_char_limit={mc.get('memory_char_limit', 2200)} user_char_limit={mc.get('user_char_limit', 1375)} "
      f"nudge_interval={mc.get('nudge_interval', 10)} provider={mc.get('provider') or '(built-in เท่านั้น)'}")

d = get_memory_dir()                                    # /opt/data/memories
for name in ("MEMORY.md", "USER.md"):
    p = d / name
    raw = p.read_text(encoding="utf-8-sig") if p.exists() else ""
    entries = [e.strip() for e in raw.split(ENTRY_DELIMITER) if e.strip()]
    print(f"\n{p} : {'มีไฟล์' if p.exists() else 'ยังไม่มีไฟล์'} · {len(entries)} รายการ · {len(ENTRY_DELIMITER.join(entries))} ตัวอักษร")
    for i, e in enumerate(entries, 1):
        print(f"  [{i}] {e[:90]}")

store = MemoryStore(int(mc.get("memory_char_limit", 2200)), int(mc.get("user_char_limit", 1375)),
                    memory_enabled=on_mem, user_profile_enabled=on_user)
store.load_from_disk()                                  # ตัวเดียวกับที่ agent เรียกตอนเริ่ม session
for t in ("memory", "user"):
    block = store.format_for_system_prompt(t)           # ก้อนที่จะถูกแปะเข้า system prompt (frozen snapshot)
    print(f"\n--- ก้อน {t} ที่จะเข้า system prompt ของ session ใหม่ ---")
    print(block if block else "(ว่าง: ไม่มีก้อนนี้ใน system prompt)")
