# skillshow.py: ส่อง skill ที่ไม่ใช่ของติดเครื่อง + สถิติการใช้ (.usage.json) + บันทึกการแก้ skill (ledger) แบบอ่านอย่างเดียว
# รัน: docker compose exec -T -u hermes hermes python3 - < lab52\skillshow.py
import json, os

SK = "/opt/data/skills"
bundled = set()
for line in open(f"{SK}/.bundled_manifest", encoding="utf-8"):
    if ":" in line:
        bundled.add(line.split(":", 1)[0].strip())              # ชื่อ skill ที่ Hermes copy มาจาก image

print("skill ที่ไม่ใช่ของติดเครื่อง (local):")
for root, dirs, files in sorted(os.walk(SK)):
    dirs[:] = sorted(d for d in dirs if not d.startswith("."))  # ข้าม .hub .archive
    if "SKILL.md" not in files:
        continue
    name = os.path.basename(root)
    if name in bundled:
        continue
    head = open(f"{root}/SKILL.md", encoding="utf-8").read().split("---")[1]   # frontmatter ระหว่าง --- สองเส้น
    desc = [l for l in head.splitlines() if l.startswith("description:")]
    print(f"  {os.path.relpath(root, SK)}/SKILL.md  ({os.path.getsize(root + '/SKILL.md')} bytes)")
    print(f"    {desc[0] if desc else 'description: (ไม่มี)'}")

print("\n.usage.json (สถิติที่ Hermes จดเอง):")
try:
    usage = json.load(open(f"{SK}/.usage.json", encoding="utf-8"))
    for name, rec in sorted(usage.items()):
        keep = {k: v for k, v in rec.items() if k in ("view_count", "use_count", "patch_count", "created_by", "state", "last_viewed_at", "created_at")}
        print(f"  {name}: {json.dumps(keep, ensure_ascii=False)}")
except FileNotFoundError:
    print("  (ยังไม่มีไฟล์: ยังไม่มี skill ไหนถูกเปิดใช้)")

print("\n.curator_ledger.jsonl (3 บรรทัดล่าสุด = การสร้าง/แก้ skill):")
try:
    lines = open(f"{SK}/.curator_ledger.jsonl", encoding="utf-8").read().splitlines()[-3:]
    for l in lines:
        e = json.loads(l)
        print("  " + json.dumps({k: e.get(k) for k in ("ts", "actor", "action", "skill")}, ensure_ascii=False) + f" · ไฟล์ที่เปลี่ยน {len(e.get('after', []))} ไฟล์")
except FileNotFoundError:
    print("  (ยังไม่มีไฟล์: ยังไม่มีการสร้าง/แก้ skill ด้วย skill_manage)")
