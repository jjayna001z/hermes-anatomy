# logtail.py: เปลี่ยนกล่อง "ตรวจ log" ให้แสดงแค่บรรทัดท้าย ๆ ของบทนี้ (ตามคำขอผู้เรียน 2026-12-22)
# เดิมใช้ findstr / type ทั้งไฟล์บน Windows ซึ่งได้บรรทัดเก่าจากทุกบทยาวมาก
# ใหม่: ให้ grep + tail ใน container ทำ (CMD ไม่มี tail) ผลจึงสั้นและเป็นของบทนี้
#   docker compose exec -T hermes sh -c "grep -F -e 'วลี' /opt/data/logs/agent.log | tail -n 12"
#   docker compose exec -T hermes tail -n 10 /opt/data/logs/errors.log
# ใช้: B = apply(B, {"ตรวจ log ①: ...": (["วลี", ...], "gateway.log", 12), ...}, nodes=dict(CMD=..., CLI=..., F=F))
import re

UNT = "ยังไม่ได้ทดสอบบน Windows"
SH = {"id": "shn", "label": "sh ใน container (grep / tail)", "zone": "container"}


def cmd_for(phrases, log, n):
    if not phrases:
        return f"docker compose exec -T hermes tail -n {n} /opt/data/logs/{log}"
    e = " ".join(f"-e '{p}'" for p in phrases)
    return f'docker compose exec -T hermes sh -c "grep -F {e} /opt/data/logs/{log} | tail -n {n}"'


def explain_for(phrases, log, n, old):
    head = ("`docker compose exec -T hermes` = รันคำสั่งใน container ที่รันอยู่ (`-T` ไม่ขอ TTY) · ")
    if phrases:
        head += ("`sh -c \"...\"` = ให้ shell ใน container รันทั้งบรรทัด (`|` อยู่ในเครื่องหมายคำพูด CMD จึงไม่ตีความเอง ส่งต่อให้ container) · "
                 f"`grep -F -e '...'` = ค้นทั้งวลีแบบตัวอักษรตรง ๆ ใส่ `-e` ได้หลายวลี (เหมือน `findstr /c:`) · ")
    head += (f"`tail -n {n}` = เอาแค่ {n} บรรทัดท้าย = ของบทนี้ ไม่มีบรรทัดเก่าจากบทก่อน ๆ (CMD ไม่มี tail จึงใช้ของ container) อยากดูมากขึ้นให้เพิ่มเลข · "
             f"`/opt/data/logs/{log}` = ไฟล์เดียวกับ `D:\\hermes-learn\\hermes-data\\logs\\{log}` (bind mount บท 13)")
    rest = re.sub(r"`findstr[^·]*· ", "", old)
    rest = rest.replace("`type` = แสดงเนื้อไฟล์ · ", "")
    return head + " · " + rest


def apply(B, specs, CMD, CLI, F):
    seen = set()
    for b in B:
        sp = specs.get(b["title"])
        if not sp:
            continue
        seen.add(b["title"])
        phrases, log, n = sp
        node = b["flow"]["nodes"][-1]
        b["cmd"] = cmd_for(phrases, log, n)
        b["plain"] = (f"ให้ container ค้นบรรทัดที่ต้องการใน {log} แล้วส่งกลับมาแค่ {n} บรรทัดท้าย" if phrases else f"ให้ container แสดงแค่ {n} บรรทัดท้ายของ {log}")
        b["explain"] = explain_for(phrases, log, n, b["explain"])
        note = re.sub(r"ของคุณมีบรรทัดเก่าจากบทก่อน ๆ อยู่ด้านบน ให้ดูบรรทัดท้าย ๆ", f"tail ตัดบรรทัดเก่าออกให้แล้ว (ถ้ารันหลังทำบทถัดไป จะเห็นบรรทัดของบทหลังแทน)", b["note"])
        b["note"] = note if UNT in note else note + " · " + UNT
        b["win"] = False          # คำสั่งเปลี่ยน ต้องยืนยันบน Windows ใหม่
        b["errors"] = [e for e in b["errors"] if "บรรทัดเยอะ" not in e and "ไฟล์ยาวมาก" not in e and "findstr" not in e] + [
            "`service \"hermes\" is not running` = ยังไม่ได้เปิด Hermes (`docker compose up -d` กล่องที่ 3)",
            f"`tail: cannot open` / `No such file` = ยังไม่มี {log} (Hermes ยังไม่เคยเขียน) หรือพิมพ์ชื่อไฟล์ผิด",
            "ผลสั้นเกินไป มีบรรทัดของบทนี้ไม่ครบ = เพิ่มเลขหลัง `tail -n` · undo: ไม่มี (อ่านอย่างเดียว)"]
        b["flow"] = F([CMD, CLI, SH, node], [
            ("cmd", "cli", "พิมพ์คำสั่ง", "อยู่ที่ <code>hermes-docker</code> · ทั้งก้อนในเครื่องหมายคำพูดส่งต่อให้ container", "คำสั่ง", b["cmd"]),
            ("cli", "shn", "exec เข้า container (-T)", "", "process", (f"sh -c \"grep ... | tail -n {n}\"" if phrases else f"tail -n {n} ...")),
            ("shn", node["id"], ("grep ค้นทั้งไฟล์" if phrases else "tail อ่านท้ายไฟล์"), f"<code>/opt/data/logs/{log}</code> = ไฟล์เดียวกับบน D:", "ไฟล์", f"/opt/data/logs/{log}"),
            ("shn", "cmd", f"tail ส่งกลับแค่ {n} บรรทัดท้าย", "บรรทัดเก่าของบทก่อน ๆ ไม่ขึ้นจอ", "ผล", b["code"],
             "log เก็บทุกบรรทัดตั้งแต่ติดตั้ง ถ้าค้นทั้งไฟล์จะได้ของทุกบทปนกัน tail เก็บไว้แค่ท้ายไฟล์ซึ่งเป็นของบทที่เพิ่งทำ",
             "เหมือนเปิดสมุดบันทึกแค่หน้าสุดท้าย แทนการอ่านทั้งเล่ม")])
    assert seen == set(specs), set(specs) - seen
    return B
