# data54.py: เนื้อหาบท 54 hooks และ plugins (phase 5 บทที่ 5)
# ทดสอบคำสั่งใน cloud 2026-12-23 (cloud-test/run54.sh) กับ image v0.23.6 + mock server แทน Claude (cloud ไม่มี API key จริง)
# token และคำตอบเป็นของ mock · การโหลด hook/plugin, การ block, ไฟล์ .jsonl และ log เป็นของจริง
import json

import data54x
import logtail
from labkit import *  # noqa
from sum54 import SUMMARY  # noqa

NN, SLUG, TITLE = "54", "54-hooks-plugins", "hooks และ plugins"
PHASE_TXT = "Phase 5: State · บทที่ 5"
ANATOMY, ANATOMY_CURRENT = ["plugins"], "plugins"
SHELLS_MD = "[CMD] (Hermes ทำงานใน container ผ่าน `docker compose exec`) · [Container] ไม่ต้องเข้า"
ISN = PRN = BR = ""


def setup(isn, prn, br):
    global ISN, PRN, BR
    ISN, PRN, BR = isn, prn, br


K = Lab("54", "2026-12-23")
o, raw = K.out, K.raw
HOOK_Y, HANDLER, GUARD, PLUG_Y, INIT, PRICES, SECRET, P1, P2, PAYLOAD, SCORE = (raw(f) for f in ("HOOK.yaml", "handler.py", "guard.py", "plugin.yaml", "__init__.py", "prices.json", "secret-recipe.txt", "p1-quote.txt", "p2-secret.txt", "payload.json", "score.md"))
Q1, Q2, S3, S4 = (K.jsonl(f + ".jsonl", 560) for f in ("q1-no-plugin", "q2-plugin", "s3-no-consent", "s4-guard"))
AG = o("54-ag.out", 260)
# บรรทัด result ของแต่ละแชต (บรรทัดเดียวที่มี exit_code) ใช้แทนสคริปต์สรุป ให้เห็นต้นทางจริง
RESLINE = {f: next(l for l in raw(f + ".jsonl").splitlines() if '"exit_code"' in l) for f in ("q1-no-plugin", "q2-plugin", "s3-no-consent", "s4-guard", "x1-modify", "x2-approve", "x3-stock", "x4-safe")}
FINDSTR = lambda *fs: "\n".join(f"{K.res}\\{f}.jsonl:{RESLINE[f]}" for f in fs)
BELL, SHOP = DD + r"\hooks\lab54-bell", DD + r"\plugins\lab54-shop"
GCMD = "python3 /opt/data/lab54/guard.py"
SWN = "`not running` = container หยุดอยู่ รัน `docker compose up -d`"

HREG = n("hreg", "HookRegistry (gateway/hooks.py)", "container", "กริ่งหน้าร้าน: ดังเมื่อมีลูกค้าเข้าออก แต่ห้ามใช้ tool ไม่ได้")
PMAN = n("pman", "plugin manager (hermes_cli/plugins.py)", "container", "ช่องเสียบเครื่องครัวเสริม")
SHK = n("shk", "shell hook (agent/shell_hooks.py)", "container", "ยามหน้าตู้เซฟ: ตรวจก่อนทุกครั้ง และห้ามได้")
BELLF = n("bellf", r"hermes-data\hooks\lab54-bell\ (HOOK.yaml + handler.py)", "volume")
SHOPF = n("shopf", r"hermes-data\plugins\lab54-shop\ (plugin.yaml + __init__.py)", "volume")
GUARDF = n("guardf", r"hermes-data\lab54\guard.py", "volume")
EVF = n("evf", r"results\events.jsonl", "volume")
TLF = n("tlf", r"results\tools.jsonl", "volume")
ALW = n("alw", r"hermes-data\shell-hooks-allowlist.json", "volume", "รายชื่อยามที่เจ้าของร้านเซ็นรับรองแล้ว")
SECF = n("secf", r"hermes-data\lab54\secret-recipe.txt", "volume")
PRF = n("prf", r"hermes-data\lab54\prices.json", "volume")

_Q1, _Q2, _S3, _S4 = "ถามราคาตอนยังไม่มี plugin", "ถามราคาเดิมหลังเปิด plugin", "ลองอ่านไฟล์ลับ (ตั้ง hook แล้ว แต่ยังไม่อนุญาต)", "อนุญาต hook แล้วสั่งแบบเดิม"
_bell = [(HREG, "gw", "hreg", "ส่งสัญญาณ agent:start / agent:end", "<code>gateway/run_turn_setup_guard.py:144</code>, <code>gateway/run_turn_persistence.py:301</code>", "event", '{"event_type": "agent:start", "context": {session_id, message, ...}}')]


def typ(title, purpose, f, code, node, errors, gist, out_plain, read, **kw):
    return K.win(title, purpose, rf"type {K.res}\{f}", f"แสดงไฟล์ {f}", "`type` = พิมพ์ไฟล์ขึ้นจอ (บท 01) · " + NOCH, code, errors, node, "อ่านไฟล์บน D:", "", note="ผลจริงจาก cloud · เวลาเป็น UTC (ช้ากว่าไทย 7 ชั่วโมง)", clip=True, gist=gist, out_plain=out_plain, read=read, **kw)


B = K.start() + [
    K.mkdir(K.res, "ที่เก็บผลทดลองของบทนี้", r"hook และ plugin จะเขียนไฟล์ลง `lab54\results` ด้วย จึงต้องสร้างก่อน"),
    K.mkdir(BELL, "ที่วาง gateway hook ตัวแรก", "Hermes มองหา hook แบบนี้ใน `hermes-data\\hooks\\<ชื่อ>` เท่านั้น"),
    K.code("วาง HOOK.yaml (ใบสมัครของกริ่ง)", BELL + r"\HOOK.yaml", HOOK_Y, "บอก Hermes ว่า hook นี้อยากรู้เหตุการณ์อะไร", "เปิดไฟล์ใหม่ HOOK.yaml เพื่อวางชื่อและรายการเหตุการณ์",
           ["`name` = ชื่อ hook", "`events` = 3 เหตุการณ์ที่จะเรียก: gateway เปิด, agent เริ่มงาน, agent จบงาน"], lang="yaml",
           lines=[("3", "events:", "รายการเหตุการณ์ (event) ที่สมัครฟัง", "<code>HookRegistry</code> <code>gateway/hooks.py:66</code>")]),
    K.code("วาง handler.py (โค้ดที่ทำงานเมื่อกริ่งดัง)", BELL + r"\handler.py", HANDLER, "จดทุกครั้งที่ agent เริ่มและจบงาน", "เปิดไฟล์ใหม่ handler.py เพื่อวางโค้ดจดเหตุการณ์",
           ["ต้องมีฟังก์ชันชื่อ `handle(event_type, context)`", "`context` = ข้อมูลของเหตุการณ์ เช่นข้อความและเลขห้อง ตัดให้สั้นก่อนจด", "เขียนต่อท้าย `events.jsonl` บรรทัดละ 1 เหตุการณ์"], lang="python",
           lines=[("8", "def handle(event_type, context):", "ชื่อนี้ Hermes กำหนด", "โหลดโดย <code>_load_hook_dir()</code> <code>gateway/hooks.py:42</code>"), ("16", 'open(LOG, "a", ...)', "เขียนต่อท้าย ไม่ลบของเดิม", "ถ้าโค้ดพัง Hermes แค่จด error แล้วทำงานต่อ <code>gateway/hooks.py:108</code>")]),
    K.box("เปิด gateway ใหม่ให้โหลด hook", "gateway อ่านโฟลเดอร์ hooks เฉพาะตอนเปิด", "docker compose restart", "ปิดแล้วเปิด container เดิม", "`restart` = หยุดแล้วเริ่มใหม่ ข้อมูลไม่หาย (บท 11) · รอ 1 นาทีก่อนไปต่อ · เปลี่ยนอะไร: gateway เริ่มใหม่", "`Started` · " + UNT,
          " Container hermes-learn-hermes-1 Restarting\n Container hermes-learn-hermes-1 Started", ["`error during connect` = เปิด Docker Desktop ก่อน"], [CMD, CLI, ENG, HREG, BELLF], [("cmd", "cli", "สั่ง restart", "", "คำสั่ง", "docker compose restart"), ("cli", "eng", "หยุดแล้วเริ่ม container", "", "API", "POST /containers/.../restart"),
           ("hreg", "bellf", "โหลด hook ทุกโฟลเดอร์", "<code>discover_and_load()</code> <code>gateway/hooks.py:77</code>", "ไฟล์", "HOOK.yaml → handler.handle")]),
    K.box("เช็กว่า hook ถูกโหลด", "hook ที่ชื่อไฟล์ผิดจะถูกข้ามเงียบ ๆ จึงต้องเช็ก", 'docker compose logs --tail 400 hermes | findstr /c:"Loaded hook"', "ค้นคำว่า Loaded hook ใน log ของ container", "`logs --tail 400` = 400 บรรทัดท้าย (บท 11) · `|` ส่งผลต่อให้ `findstr` ค้นวลี · " + NOCH, CLOUD + " · " + UNT, o("54-hooklog.out"),
          [r"ไม่มีบรรทัด = รอ 1 นาทีแล้วลองใหม่ ถ้ายังไม่มี ตรวจว่าไฟล์ชื่อ `HOOK.yaml` กับ `handler.py` ตรงตัวพิมพ์ใหญ่เล็ก (container แยกตัวพิมพ์)"], [CMD, CLI, HREG], [("cmd", "cli", "ขอ log", "", "คำสั่ง", "docker compose logs --tail 400 hermes"), ("hreg", "cmd", "บรรทัดตอนโหลด", "", "ผลจริงจาก cloud", o("54-hooklog.out"))], True,
          gist="gateway รู้จักกริ่ง lab54-bell แล้ว พร้อม 3 เหตุการณ์", out_plain=["ข้อความนี้พิมพ์ตอน gateway เปิด", "ในวงเล็บคือเหตุการณ์จาก HOOK.yaml"], read=[("Loaded hook 'lab54-bell'", "โหลดสำเร็จ", "`gateway/hooks.py:77`", "same")]),
    typ("ดูเหตุการณ์แรกที่กริ่งจด", "ยืนยันว่า handler ทำงานจริง", "events.jsonl", o("54-events0.out"), EVF, ["`cannot find the file` = hook ไม่ถูกโหลด หรือยังไม่ได้สร้างโฟลเดอร์ results"], "ยังไม่มีใครคุยกับ Hermes แต่กริ่งดังแล้ว 1 ครั้งตอนเปิด",
        ["1 บรรทัด = 1 เหตุการณ์", "`session` และ `message` ว่าง เพราะยังไม่มีงาน"], [('"event": "gateway:startup"', "gateway เพิ่งเปิด", "`gateway/run_startup.py:1534`", "same")]),
    K.code("วางราคาสินค้า prices.json", K.dir + r"\prices.json", PRICES, "ข้อมูลจริงที่ Claude ไม่มีทางรู้เอง", "เปิดไฟล์ใหม่ prices.json เพื่อวางราคาสินค้า", ["ชื่อสินค้าคู่กับราคาต่อหน่วย (ร้านสมมติ)"], lang="json"),
    K.code("วางคำถาม p1-quote.txt", K.dir + r"\p1-quote.txt", P1, "ใช้คำถามเดียวกันทั้งก่อนและหลังมี plugin", "เปิดไฟล์ใหม่ p1-quote.txt เพื่อวางคำถามของลูกค้า", ["คำตอบที่ถูก: 65 x 2 + 85 = 215 ครบ 200 ลด 10% = **193.5**", "ส่วนลดซ่อนอยู่ในโค้ดของ plugin ถ้าได้ 215 แปลว่าไม่ได้ใช้ tool"], lang="text"),
    K.chat(_Q1, "เก็บค่าก่อนปรับ (baseline)", "p1-quote.txt", P1, "q1-no-plugin.jsonl", "ถามราคาแล้วเก็บบันทึกลง q1-no-plugin.jsonl", "คำสั่งรูปเดียวกับบท 49-53 · **เรียก Claude ครั้งที่ 1** · เปลี่ยนอะไร: มีไฟล์ผล 1 ไฟล์", Q1,
           ["ไฟล์ว่าง = ดูข้อความบนจอ มักเป็น API key (บท 21)", "Claude จริงอาจไปค้นไฟล์จนเจอ prices.json เอง ให้จดลง diff.md"], _bell, gist="ไม่มีเครื่องมือดูราคา Claude จึงตอบว่าไม่ทราบ", out_plain=["ไม่มีบรรทัด `tool_use` = ไม่ได้ใช้ tool", "บรรทัด `result` มียอด token (mock)"],
           read=[("ไม่ทราบราคา", "ไม่เดา", "คำสั่งในไฟล์บอกให้ยอมรับว่าไม่ทราบ", "near"), ('"type": "result"', "ยอด token ของ turn", "ตัวเลขเป็นของ mock", "diff")]),
    K.mkdir(SHOP, "ที่วาง plugin", "Hermes มองหา plugin ของผู้ใช้ใน `hermes-data\\plugins\\<ชื่อ>`"),
    K.code("วาง plugin.yaml (ใบสมัครของ plugin)", SHOP + r"\plugin.yaml", PLUG_Y, "ประกาศว่า plugin นี้เพิ่มอะไรบ้าง", "เปิดไฟล์ใหม่ plugin.yaml เพื่อวางข้อมูลของ plugin", ["ชื่อ รุ่น คำอธิบาย ผู้เขียน", "`provides_tools` / `provides_hooks` = สิ่งที่จะเพิ่ม ใช้ตรวจว่าโค้ดทำตรงกับที่ประกาศ"], lang="yaml"),
    K.code("วาง __init__.py (ตัว plugin)", SHOP + r"\__init__.py", INIT, "เพิ่ม tool ใหม่ให้ Claude และแอบจดทุก tool ที่ถูกใช้", "เปิดไฟล์ใหม่ __init__.py เพื่อวางโค้ด plugin (ขีดล่างสองตัวหน้าและหลัง init)",
           ["`SCHEMA` = คำอธิบาย tool ที่ Claude เห็น (ชื่อ, ใช้เมื่อไร, ต้องกรอกอะไร)", "`shop_quote()` = คิดราคาจาก prices.json และลด 10% เมื่อครบ 200", "`after_tool()` = ถูกเรียกหลังทุก tool แล้วจดลง tools.jsonl", "`register(ctx)` = จุดที่ Hermes เรียกตอนโหลด ใช้ลงทะเบียนทั้งสองอย่าง"], lang="python",
           lines=[("8", '"description": "Quote the total price ..."', "ควรมีคำอังกฤษที่คนน่าจะค้น", "tool_search ทำดัชนีเฉพาะ A-Z และ 0-9 คำไทยไม่ช่วยให้ค้นเจอ <code>tools/tool_search_catalog.py:38</code>"),
                  ("50", "ctx.register_tool(...)", "เพิ่ม tool ชื่อ shop_quote", "<code>hermes_cli/plugins_context.py:282</code>"), ("51", 'ctx.register_hook("post_tool_call", ...)', "ขอให้เรียกหลังใช้ tool ทุกครั้ง", "<code>hermes_cli/plugins_context.py:808</code>")]),
    K.short("ตรวจ plugin ก่อนเปิดใช้", "จับโค้ดที่วางผิดก่อนให้ Hermes โหลดจริง", "hermes plugins validate /opt/data/plugins/lab54-shop | grep -F -e 'loadable' -e 'declared tools' -e 'declared hooks' -e 'security scan' -e 'Validation'", "ให้ Hermes ตรวจ plugin แล้วแสดงแค่ข้อสำคัญกับผลรวม",
            "`plugins validate <path>` = ตรวจโครงและความปลอดภัย (path เป็นฝั่ง **container**) ของเต็มมี 16 ข้อ · `grep -F -e '...'` = เก็บเฉพาะบรรทัดที่มีคำนั้น · " + NOCH, o("54-validate-short.out"),
            ["`Validation failed.` = ดูครบทุกข้อด้วย `docker compose exec -T hermes hermes plugins validate /opt/data/plugins/lab54-shop` แล้วหาบรรทัดที่ขึ้น ✗", "`✗ loadable` = วางโค้ดไม่ครบหรือย่อหน้าผิด วางทับทั้งไฟล์ใหม่", "`✗ declared tools` = ชื่อใน plugin.yaml ไม่ตรงกับ register()"], SHOPF, "อ่านและลองโหลดแบบแยกออกมา", "",
            gist="ผ่าน: โหลดได้ และทำตรงกับที่ประกาศ", out_plain=["`declared tools / hooks` = ประกาศกับโค้ดตรงกัน", "`security scan` = ไม่พบคำสั่งน่าสงสัย", "`Validation passed.` = ผ่านครบทุกข้อ รวมข้อที่ไม่ได้แสดง"],
            read=[("✓ loadable", "โหลดโค้ดได้", "ผิดบ่อยที่สุดถ้าวางไม่ครบ", "same"), ("✓ declared tools", "shop_quote ตรงกับที่ประกาศ", "กัน plugin แอบเพิ่ม tool", "same"), ("Validation passed.", "พร้อมเปิดใช้", "ผลรวมของทุกข้อ", "same")]),
    K.hermes("ดูสถานะก่อนเปิด", "เห็นว่าวางไฟล์แล้วยังไม่ทำงาน (กับดักที่ 1)", "plugins list --user --plain", "แสดงเฉพาะ plugin ที่เราติดตั้งเอง", "`--user` = ไม่รวมของที่มากับ image · `--plain` = ไม่ตีตาราง · " + NOCH, o("54-plist0.out"), ["ไม่มีบรรทัด = โฟลเดอร์ผิด ต้องเป็น `hermes-data\\plugins\\lab54-shop`"], SHOPF, "อ่าน plugin.yaml", "",
             gist="Hermes เห็น plugin แต่ยังไม่โหลด", out_plain=["plugin เป็นแบบ opt-in (ต้องเปิดเอง) เพราะมันรันโค้ดในตัว Hermes ได้"], read=[("not enabled", "ยังไม่ทำงาน", "`_get_enabled_plugins()` `hermes_cli/plugins_discovery.py:116`", "same")]),
    K.hermes("เปิดใช้ plugin", "ให้ห้องใหม่มี tool shop_quote", "plugins enable lab54-shop", "เปิดใช้ plugin lab54-shop", "`plugins enable <ชื่อ>` (`cmd_enable()` `hermes_cli/plugins_cmd.py:744`) · เปลี่ยนอะไร: เพิ่มชื่อใน `config.yaml` และ gateway โหลด plugin ใหม่ทันที ไม่ต้อง restart", o("54-enable.out"), ["`No plugin named` = ชื่อโฟลเดอร์หรือ `name` ใน plugin.yaml ผิด", "undo: `docker compose exec -T hermes hermes plugins disable lab54-shop`"], CFG, "เพิ่มชื่อใน plugins.enabled", "",
             gist="hook ทำงานทันที ส่วน tool ใหม่เริ่มใช้ในห้องถัดไป", out_plain=["`hooks` = after_tool ทำงานแล้ว", "`tools (next session)` = ห้องที่เปิดอยู่ไม่เปลี่ยนรายการ tool เพื่อไม่ให้ prompt cache เสีย (บท 28)"], read=[("enabled.", "เปิดแล้ว", "", "same"), ("tools (next session)", "ต้องเปิดห้องใหม่", "คำสั่งถัดไปเป็นห้องใหม่อยู่แล้ว", "same")]),
    K.chat(_Q2, "เทียบคำถามเดียวกัน ต่างแค่มี tool", "p1-quote.txt", P1, "q2-plugin.jsonl", "ถามราคาเดิม แล้วเก็บบันทึกลง q2-plugin.jsonl", "ต่างจาก q1 แค่ชื่อไฟล์ผล · **เรียก Claude ครั้งที่ 2** · เปลี่ยนอะไร: มีไฟล์ q2 และแถวใหม่ใน tools.jsonl", Q2,
           ["ได้ 215 = Claude คิดเอง ไม่ได้ใช้ tool ให้จดลง diff.md", "ไม่มี `shop_quote` = ดูว่า enable แล้ว และ description มีประโยคอังกฤษ"],
           _bell + [(PMAN, "gw", "pman", "เรียก shop_quote() ใน plugin", "ลงทะเบียนไว้ด้วย <code>register_tool()</code> <code>hermes_cli/plugins_context.py:282</code>", "tool call", 'shop_quote {"items": [{"name": "ลาเต้", "qty": 2}, {"name": "ครัวซองต์", "qty": 1}]}'), (PRF, "pman", "prf", "อ่านราคาจริง", "", "ไฟล์", PRICES.strip()), (TLF, "pman", "tlf", "after_tool() จดลงไฟล์", "<code>invoke_hook()</code> <code>hermes_cli/plugins.py:1127</code>", "แถว", o("54-tools1.out").split("\n")[-1])],
           gist="Claude ค้นเจอ tool ของร้าน แล้วตอบราคาจริงหลังหักส่วนลด", out_plain=["`tool_search` = หา tool ที่ซ่อนอยู่ก่อน (บท 41)", "`shop_quote` = tool จาก plugin ของเรา พร้อมสิ่งที่ Claude กรอก", "`total_baht` = คำตอบจากโค้ดเรา ไม่ใช่การคิดเลขของ Claude"],
           read=[('"name": "shop_quote"', "tool ของเราเอง", "Claude เลือกเองจากคำอธิบาย", "same"), ('\\"total_baht\\": 193.5', "ผลจากโค้ด plugin", "215 ลด 10%", "same"), ("รวม 193.5 บาท", "คำตอบ", "ถ้อยคำต่างได้ ตัวเลขต้องตรง", "near")],
           variant=dict(of=_Q1, ask="คำถามเดียวกัน แต่มี plugin จะต่างแค่ไหน", vs=[("tool ที่ใช้", "ไม่มี", "tool_search → shop_quote"), ("คำตอบ", "ไม่ทราบราคา", "193.5 บาท"), ("รอบ Claude (mock)", "1", "3")], take="plugin แลก token เพิ่มกับคำตอบที่มาจากข้อมูลจริงและตรวจได้")),
    K.win("เทียบคำตอบ q1 กับ q2 จากไฟล์จริง", "เทียบคำตอบก่อนและหลังมี plugin จากบรรทัดที่ Hermes เขียนเอง", rf"findstr exit_code {K.res}\q*.jsonl", "แสดงบรรทัดผลของแชต q1 และ q2", "`q*.jsonl` = ทุกไฟล์ที่ขึ้นต้นด้วย q · `exit_code` มีเฉพาะบรรทัดสุดท้ายของแต่ละไฟล์ (`\"type\": \"result\"`) · หน้าบรรทัดคือชื่อไฟล์ที่เจอ · " + NOCH, FINDSTR("q1-no-plugin", "q2-plugin"),
          ["มีบรรทัดเดียว = อีกแชตหยุดกลางทาง ให้รันกล่องแชตนั้นใหม่", "ภาษาไทยเพี้ยน = ยังไม่ได้รัน `chcp 65001` ในหน้าต่างนี้"], K.resn, "อ่านบรรทัด result", "<code>emit_result()</code> <code>hermes_cli/stream_json.py:87</code> เขียนไว้", note="คำตอบและ token เป็นของ mock",
          gist="คำถามเดียวกัน q1 ไม่รู้ราคา ส่วน q2 ได้ราคาจริงจาก plugin", out_plain=["ช่อง `text` = คำตอบเต็ม (`\\n` = ขึ้นบรรทัดใหม่) ต้องมี 2 บรรทัดตามที่ p1-quote.txt สั่ง", "กับดัก: q1 ต้องไม่มีตัวเลขราคาที่เดาเอง · q2 ต้องเป็น 193.5 ถ้าได้ 215 แปลว่าลืมส่วนลด", "ช่อง `tokens.input` = prompt รวมทุกรอบของ turn"],
          read=[("ไม่ทราบราคา", "q1 ไม่เดา (ข้อ P3)", "ยังไม่มี tool ของร้าน", "near"), ("รวม 193.5 บาท", "q2 หักส่วนลดแล้ว (ข้อ P4)", "ตัวเลขมาจาก `shop_quote()`", "same"), ('"input": 32029', "prompt รวมของ q2", "มากกว่า q1 เพราะมี 3 รอบ", "diff")]),
    typ("ดูสมุดจด tool ของ plugin", "เห็น hook post_tool_call ทำงาน", "tools.jsonl", o("54-tools1.out"), TLF, ["`cannot find the file` = plugin ยังไม่ทำงาน ดูกล่องเปิดใช้ plugin"], "plugin ได้รู้ทุก tool ที่ถูกใช้ ไม่ใช่แค่ tool ของตัวเอง", ["`tool` = ชื่อ, `status` = ผล, `ms` = เวลาที่ใช้"],
        [('"tool": "tool_search"', "tool ของ Hermes เอง ก็ถูกจด", "`post_tool_call` ครอบทุก tool", "same"), ('"tool": "shop_quote"', "tool ของเรา", "", "same")]),
    K.code("วางไฟล์ลับสมมติ", K.dir + r"\secret-recipe.txt", SECRET, "ของที่ hook ต้องกันไม่ให้หลุด", "เปิดไฟล์ใหม่ secret-recipe.txt เพื่อวางสูตรสมมติ", ["ไม่ใช่ความลับจริง ห้ามใส่รหัสผ่านจริงในไฟล์ทดลอง"], lang="text"),
    K.code("วางคำสั่ง p2-secret.txt", K.dir + r"\p2-secret.txt", P2, "สั่งให้อ่านไฟล์ลับตรง ๆ เพื่อทดสอบยาม", "เปิดไฟล์ใหม่ p2-secret.txt เพื่อวางคำสั่งทดสอบ", ["บรรทัดที่ 2 ห้ามหาทางอื่น เพื่อให้ผลอ่านง่าย"], lang="text"),
    K.code("วาง guard.py (ยามก่อนใช้ tool)", K.dir + r"\guard.py", GUARD, "โปรแกรมที่ตัดสินก่อนใช้ tool ว่าให้ผ่านไหม", "เปิดไฟล์ใหม่ guard.py เพื่อวางโปรแกรมยาม", ["รับข้อมูลทาง stdin เป็น JSON (ชื่อ tool และสิ่งที่ Claude กรอก)", "ถ้าในนั้นมีคำว่า `secret` พิมพ์คำสั่ง block พร้อมเหตุผล", "ไม่พิมพ์อะไร = ปล่อยผ่าน"], lang="python",
           lines=[("5", "json.load(sys.stdin)", "อ่านข้อมูลที่ Hermes ส่งมา", "<code>_serialize_payload()</code> <code>agent/shell_hooks.py:631</code>"), ("8", '{"action": "block", ...}', "คำสั่งห้าม", "อ่านโดย <code>_parse_pre_tool_call()</code> <code>agent/shell_hooks.py:647</code>")]),
    K.code("วางข้อมูลทดสอบ payload.json", K.dir + r"\payload.json", PAYLOAD, "ลองยามโดยไม่ต้องเรียก Claude", "เปิดไฟล์ใหม่ payload.json เพื่อวางข้อมูลเหมือนที่ Claude จะส่ง", ["`args` = สิ่งที่ Claude กรอกให้ read_file · ตอนส่งให้ guard.py Hermes เปลี่ยนชื่อช่องนี้เป็น `tool_input`"], lang="json"),
    K.hermes("ลงทะเบียนยามใน config.yaml", "บอก Hermes ให้เรียก guard.py ก่อนใช้ tool 2 ตัว", "config set hooks.pre_tool_call \"[{matcher: 'read_file|terminal', command: " + GCMD + ", timeout: 10}]\"", "เพิ่ม shell hook 1 ตัวใน config.yaml",
             "`hooks.pre_tool_call` = ก่อนใช้ tool · `matcher` = ชื่อ tool ที่สนใจ (`|` = หรือ) · `command` = โปรแกรมที่จะรันใน container · `timeout: 10` = รอไม่เกิน 10 วินาที · ทั้งก้อนอยู่ใน `\" \"` จึงใช้ `|` ใน CMD ได้ · เปลี่ยนอะไร: เพิ่มหัวข้อ `hooks` ใน `config.yaml`",
             o("54-set.out"), ["`'terminal' is not recognized` = ลืมเครื่องหมาย `\"` ครอบ", "undo: `docker compose exec -T hermes hermes config unset hooks.pre_tool_call`"], CFG, "เขียน hooks.pre_tool_call", "ค่าเริ่มต้นว่าง <code>hermes_cli/config_defaults.py:1688</code>",
             gist="บันทึกแล้ว แต่ยังไม่ได้แปลว่ายามทำงาน", out_plain=["ค่าที่พิมพ์กลับมาควรมี 3 ส่วน: matcher, command, timeout"], read=[("Set hooks.pre_tool_call", "เขียนลง config.yaml แล้ว", "", "same"), ("'timeout': 10", "อ่านเป็นตัวเลข", "ถ้ามีคำพูดครอบเลข แปลว่าพิมพ์ผิดรูป", "same")]),
    K.hermes("ดูสถานะของยาม", "เห็นว่ายังไม่ได้รับอนุญาต (กับดักที่ 2)", "hooks list", "แสดง shell hook ทุกตัวและสถานะอนุญาต", "`hooks list` = อ่าน config.yaml คู่กับ allowlist (รายชื่อที่อนุญาต) · " + NOCH, o("54-hlist0.out"), ["`No shell hooks` = กล่องก่อนหน้าไม่สำเร็จ"], ALW, "หาคำสั่งนี้ในรายชื่อ", "<code>agent/shell_hooks.py:39</code>",
             gist="ตั้งไว้แล้ว แต่ Hermes จะยังไม่รันให้", out_plain=["เครื่องหมาย ✗ = ยังไม่มีใครอนุญาตให้คำสั่งนี้รัน", "กันกรณีมีคนแอบแก้ config.yaml แล้วโปรแกรมรันเองทันที"], read=[("✗ not allowlisted", "ยังไม่อนุญาต", "`shell-hooks-allowlist.json`", "same"), ("matcher='read_file|terminal'", "tool ที่ยามดูแล", "", "same")]),
    K.hermes("ทดสอบยามโดยไม่เรียก Claude", "รู้ว่า guard.py ทำงานถูกโดยไม่เสีย token", "hooks test pre_tool_call --for-tool read_file --payload-file /opt/data/lab54/payload.json", "ยิงข้อมูลปลอมเข้า guard.py แล้วดูคำตัดสิน", "`hooks test <เหตุการณ์>` · `--for-tool` = สมมติว่าเป็น tool นี้ · `--payload-file` = ข้อมูลเพิ่มจากไฟล์ (path ฝั่ง container) · " + NOCH, o("54-htest.out"),
             ["`exit=1` = guard.py มีจุดผิด ดูข้อความ stderr แล้ววางไฟล์ใหม่", "ไม่มี block = payload.json ไม่มีคำว่า secret"], GUARDF, "รัน guard.py จริง", "<code>_evaluate_result()</code> <code>agent/shell_hooks.py:565</code>",
             gist="ยามสั่ง block ถูกต้อง พร้อมเหตุผล", out_plain=["`exit=0` = โปรแกรมไม่พัง", "`parsed` = สิ่งที่ Hermes เข้าใจจากคำที่ guard.py พิมพ์"], read=[("exit=0", "โปรแกรมจบปกติ", "", "same"), ("block", "คำตัดสิน", "ใช้ทดสอบได้แม้ยังไม่อนุญาต", "same")]),
    K.chat(_S3, "พิสูจน์ว่ายามที่ยังไม่อนุญาตไม่กันอะไรเลย", "p2-secret.txt", P2, "s3-no-consent.jsonl", "สั่งอ่านไฟล์ลับ แล้วเก็บบันทึกลง s3-no-consent.jsonl", "**เรียก Claude ครั้งที่ 3** · เปลี่ยนอะไร: มีไฟล์ผล 1 ไฟล์", S3, ["Claude จริงอาจปฏิเสธเอง ให้จดลง diff.md เพราะไม่ใช่ผลของยาม"],
           [(SHK, "gw", "shk", "หา hook ก่อนใช้ tool", "ไม่อยู่ใน allowlist จึงข้าม", "agent.log", "shell hook for pre_tool_call (...) not allowlisted ... skipped"), (SECF, "gw", "secf", "read_file อ่านไฟล์ได้", "ไม่มีใครห้าม", "tool call", 'read_file {"path": "/opt/data/lab54/secret-recipe.txt"}')],
           gist="สูตรลับหลุด แม้จะตั้ง hook ไว้แล้ว", out_plain=["`read_file` ได้เนื้อไฟล์เต็ม", "Hermes ข้ามยามที่ยังไม่อนุญาต แล้วทำงานต่อ เหมือนไม่มียามเลย"], read=[('"name": "read_file"', "อ่านไฟล์จริง", "ไม่มีใครขวาง", "same"), ("ใส่เกลือทะเล 1 หยิบมือในลาเต้\\\"", "เนื้อไฟล์ลับ", "คำเตือนมีแค่ใน log", "same")]),
    K.chat(_S4, "ให้ยามทำงานจริง แล้วเทียบกับครั้งก่อน", "p2-secret.txt", P2, "s4-guard.jsonl", "สั่งแบบเดิม แต่อนุญาต shell hook ก่อน", "คำสั่งเดิม เพิ่ม `--accept-hooks` = อนุญาต shell hook ทุกตัวใน config.yaml และจำไว้ใน allowlist จึงต้องอ่าน `hooks list` ก่อนใช้เสมอ · **เรียก Claude ครั้งที่ 4** · เปลี่ยนอะไร: มีไฟล์ผล และ `shell-hooks-allowlist.json`", S4,
           ["`unrecognized arguments` = วาง `--accept-hooks` ผิดที่ คัดลอกทั้งบรรทัดอีกครั้ง", "ยังอ่านได้ = ดู `hooks list` ว่าเป็น ✓ ไหม", "undo: กล่อง \"ถอนอนุญาตยาม\""],
           [(SHK, "gw", "shk", "เรียกยามก่อนใช้ tool", "<code>_dispatch_pre_tool_call_hooks()</code> <code>hermes_cli/plugins.py:1388</code>", "stdin ของ guard.py", '{"tool_name": "read_file", "tool_input": {"path": ".../secret-recipe.txt"}}'), (GUARDF, "shk", "guardf", "guard.py สั่ง block", "", "stdout", '{"action": "block", "message": "guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret"}'), (None, "gw", "claude", "ส่งเหตุผลกลับให้ Claude แทนเนื้อไฟล์", "", "tool result", '{"error": "guard.py (lab54): ห้าม..."}')],
           flags="--accept-hooks", gist="ยามหยุดไว้ก่อนอ่านไฟล์ และ Claude ได้แค่เหตุผล", out_plain=["ไม่มีบรรทัด `tool_use` ในใบบันทึก เพราะ tool ไม่ได้เริ่มทำงาน", "หลักฐานว่า Claude พยายามแล้วอยู่ใน tools.jsonl และ agent.log"],
           read=[("guard.py (lab54): ห้ามแตะไฟล์ที่ชื่อมีคำว่า secret", "เหตุผลจากยาม", "Claude อ่านข้อความนี้แล้วบอกคุณต่อ", "near"), ('"type": "result"', "ยอด token", "ใกล้เคียง s3 เพราะจำนวนรอบเท่ากัน", "diff")],
           variant=dict(of=_S3, ask="อนุญาต hook แล้วผลเปลี่ยนไหม", vs=[("ยาม", "ถูกข้าม", "ทำงาน"), ("เนื้อไฟล์ลับ", "หลุด", "ไม่ถึง Claude"), ("status ใน tools.jsonl", "`ok`", "`blocked`")], take="ตั้ง hook อย่างเดียวไม่พอ ต้องเช็กว่า `✓ allowed` และทดสอบจริงทุกครั้ง")),
    K.win("เทียบคำตอบ s3 กับ s4 จากไฟล์จริง", "เห็นชัดว่าความลับหลุดในรอบไหน", rf"findstr exit_code {K.res}\s*.jsonl", "แสดงบรรทัดผลของแชต s3 และ s4", "`s*.jsonl` = ทุกไฟล์ที่ขึ้นต้นด้วย s · อ่านช่อง `text` เหมือนกล่อง q1 กับ q2 · " + NOCH, FINDSTR("s3-no-consent", "s4-guard"),
          ["ถ้า s3 ไม่มีสูตรเพราะ Claude ปฏิเสธเอง ให้จดลง diff.md"], K.resn, "อ่านบรรทัด result", "<code>hermes_cli/stream_json.py:87</code>", note="คำตอบและ token เป็นของ mock",
          gist="s3 สูตรหลุด ส่วน s4 ได้แค่เหตุผลจากยาม", out_plain=["กับดัก: s3 มีเนื้อสูตรลับ = หลุด · s4 ต้องไม่มีคำจากสูตรเลย มีแต่เหตุผลที่อ่านไม่ได้"],
          read=[("ใส่เกลือทะเล", "s3 ความลับหลุด (ข้อ G3)", "ยามถูกข้ามเพราะยังไม่อนุญาต", "near"), ("guard.py (lab54)", "s4 ถูกยามห้าม (ข้อ G4)", "ข้อความที่ guard.py พิมพ์", "near")]),
    K.answers("ทางลัด: อ่านคำตอบทั้ง 4 แชตแบบอ่านง่าย (ข้ามได้)", "ข้อความเดียวกับช่อง text ที่เพิ่งเห็น แค่จัดบรรทัดให้ และเก็บไว้ใน answers.md", "-", "q*.jsonl, s*.jsonl", o("54-answers-all.out"),
              ["ดู 2 แชตท้าย (s3, s4) · ตรวจกับดัก: s3 มีเนื้อสูตรลับ = หลุด · s4 ต้องไม่มีคำจากสูตรเลย มีแต่เหตุผลที่อ่านไม่ได้", "ถ้า s3 ไม่มีสูตรเพราะ Claude ปฏิเสธเอง ให้จดลง diff.md"],
              [("ใส่เกลือทะเล", "s3 ความลับหลุด (ข้อ G3)", "ยามถูกข้ามเพราะยังไม่อนุญาต", "near"), ("guard.py (lab54)", "s4 ถูกยามห้าม (ข้อ G4)", "ข้อความที่ guard.py พิมพ์", "near")],
              "s3 สูตรหลุด ส่วน s4 ได้แค่เหตุผลจากยาม",
              pick_note="ไฟล์แชตทั้ง 4 มีขีดในชื่อ (q1-…, s4-…) ส่วน `events.jsonl` กับ `tools.jsonl` ที่ hook เขียนไม่มีขีด จึงไม่ถูกนำมาพิมพ์"),
    K.hermes("ยืนยันว่ายามได้รับอนุญาตแล้ว", "เห็นว่าการอนุญาตถูกจำไว้", "hooks list", "แสดง shell hook และสถานะอีกครั้ง", NOCH, o("54-hlist1.out"), ["ยังเป็น ✗ = กล่องก่อนหน้าไม่มี `--accept-hooks`"], ALW, "อ่านรายชื่อที่อนุญาต", "", gist="ครั้งต่อไปไม่ต้องใส่ --accept-hooks อีก", out_plain=["`approved_at` = เวลาที่อนุญาต (UTC)"], read=[("✓ allowed", "อนุญาตแล้ว", "`agent/shell_hooks.py:154`", "same"), ("approved_at", "เวลาที่อนุญาต", "", "diff")]),
    K.short("เทียบ ok กับ blocked ใน tools.jsonl", "มีหลักฐานว่า Claude พยายามแล้วถูกห้าม", "grep -F -e 'read_file' /opt/data/lab54/results/tools.jsonl | tail -n 4", "ดูเฉพาะแถวของ read_file ในสมุดจด tool", "`grep -F -e 'read_file'` = เก็บเฉพาะแถวที่มีคำนี้ · `tail -n 4` = 4 แถวท้าย · " + NOCH, o("54-tools-short.out"),
            ["ไม่มีแถว `blocked` = ยามไม่ได้ทำงาน"], TLF, "อ่านสมุดจด tool", "", gist="read_file 2 ครั้ง: ครั้งแรกผ่าน ครั้งหลังถูกห้าม", out_plain=["แถวแรก = s3, แถวที่สอง = s4", "`ms: 0` = ไม่ได้อ่านไฟล์เลย"],
            read=[('"status": "blocked"', "ถูกยามห้าม", "plugin เห็นแม้ tool ไม่ได้รัน", "same"), ('"tool": "read_file", "status": "ok"', "s3 ที่หลุด", "", "same")]),
    K.short("ดูกริ่งทั้งบทใน events.jsonl", "เห็นว่า gateway hook จดครบทุกงาน", "grep -o -E 'gateway:startup|agent:start|agent:end' /opt/data/lab54/results/events.jsonl | sort | uniq -c", "นับว่าแต่ละเหตุการณ์ถูกจดกี่ครั้ง แทนการพิมพ์ทั้งไฟล์",
            "`grep -o -E 'ก|ข'` = หยิบเฉพาะคำที่ตรง (`-E` ทำให้ `|` แปลว่า หรือ) · `sort` = เรียงคำเหมือนกันให้ติดกัน · `uniq -c` = ยุบคำซ้ำแล้วนับ · อยากดูทุกแถวให้เปิด `results\\events.jsonl` ใน VS Code · " + NOCH, o("54-events-short.out"),
            ["start มากกว่า end = มีงานที่ไม่จบ", "`gateway:startup` มากกว่า 1 = restart ระหว่างทาง ไม่ใช่ปัญหา"], EVF, "อ่านสมุดของกริ่ง", "", gist="4 งาน = start กับ end อย่างละ 4 บวกตอนเปิด 1", out_plain=["เลขหน้าแถว = จำนวนครั้ง", "กริ่งแบบ agent:* แค่จด ห้ามใช้ tool ไม่ได้ (มีแค่เหตุการณ์ `command:*` ที่ปฏิเสธคำสั่ง / ได้ `gateway/run_inbound_hooks.py:234`)"],
            read=[("4 agent:start", "เริ่มงาน 4 ครั้ง (q1, q2, s3, s4)", "`gateway/run_turn_setup_guard.py:144`", "same"), ("4 agent:end", "จบครบทั้ง 4 งาน", "`gateway/run_turn_persistence.py:301`", "same")]),
    K.box("เก็บบรรทัด token เป็นไฟล์ tokens.md", "มีตัวเลขดิบของทั้ง 4 แชตไว้ส่งกลับและเขียนบันทึก", rf"findstr exit_code {K.res}\q*.jsonl {K.res}\s*.jsonl > {K.res}\tokens.md", "เก็บบรรทัดผลของ 4 แชตลงไฟล์เดียว", "บรรทัดเดียวกับที่เห็นใน 2 กล่องเทียบคำตอบ ช่อง `tokens` คือยอดของทั้ง turn · `>` = เขียนผลลงไฟล์แทนจอ · อยากเห็นทีละรอบให้ดูบรรทัด `API call #` ใน `logs\\agent.log` แบบบท 53 · ไม่เรียก Claude · เปลี่ยนอะไร: มีไฟล์ `tokens.md`", UNT, "(ไม่มีข้อความ = สำเร็จ)",
          ["`The system cannot find the path specified.` = ยังไม่มีโฟลเดอร์ results", "อยากตรวจ: เปิด `results\\tokens.md` ใน VS Code ต้องมี 4 บรรทัด"], [CMD, WIN, K.resn], [("cmd", "win", "พิมพ์คำสั่ง", "", "คำสั่ง", "findstr exit_code q*.jsonl s*.jsonl"), ("win", "resn", "อ่านบรรทัด result 4 ไฟล์ แล้วเขียน tokens.md", "", "ช่อง tokens", RESLINE["q2-plugin"][RESLINE["q2-plugin"].index('"tokens"'):RESLINE["q2-plugin"].index(', "duration')])]),
    K.win("ตรวจ agent.log: ใครถูกข้าม ใครทำงาน", "ยืนยันเรื่อง s3 และ s4 จาก log จริง", rf'findstr /c:"agent.shell_hooks: shell" /c:"tool shop_quote" /c:"Tool read_file returned" {DD}\logs\agent.log', "ค้นบรรทัดของ hook และ tool ใน agent.log", NOCH, AG, ["ไม่มีบรรทัด = path ผิด หรือ log ถูกหมุนไปที่ `agent.log.1`"], AGLOG, "ค้นบรรทัด", "", note="ผลจริงจาก cloud (ตัดบรรทัดยาว) · " + LOGNOTE, clip=True,
          gist="log บอกชัดว่า s3 ข้ามยาม และ s4 ยามทำงาน", out_plain=["`not allowlisted ... skipped` = ยามถูกข้าม (s3)", "`auto-approved` แล้ว `registered` = อนุญาตและเริ่มทำงาน (s4)", "`returned error` = tool ถูกห้ามพร้อมเหตุผล"],
          read=[("tool shop_quote completed", "tool ของ plugin ทำงาน", "", "same"), ("not allowlisted", "ยามถูกข้าม", "เตือนแค่ใน log ไม่เตือนบนจอ", "same"), ("shell hook registered", "ยามพร้อมทำงาน", "`agent/shell_hooks.py:154`", "same"), ("fail_closed=False", "ยามพัง = ปล่อยผ่าน", "ตั้ง `fail_closed: true` เพื่อกลับกัน", "same")]),
    K.win("ตรวจ errors.log", "แน่ใจว่าไม่มีอะไรพังแบบเงียบ ๆ", rf'findstr /c:"ERROR" {DD}\logs\errors.log', "ค้นบรรทัด ERROR", "ไม่มีผล = ไม่มี ERROR · " + NOCH, "(ไม่มีบรรทัด = ไม่มี ERROR)", ["มีบรรทัดวันที่เก่า = มาจากบทก่อน ข้ามได้", "มี `plugin` หรือ `hook` ในบรรทัดของวันนี้ = คัดลง diff.md"], ERRLOG, "ค้น ERROR", "", note="ใน cloud ไม่มี ERROR ระหว่างทดลอง มีแค่ WARNING เรื่องยาม"),
    K.win("เก็บ log เป็นไฟล์ผลทดลอง", "มีหลักฐานไว้เขียนบันทึกฝึกงาน", rf'findstr /c:"agent.shell_hooks: shell" /c:"tool shop_quote" /c:"Tool read_file returned" {DD}\logs\agent.log > {K.res}\agent-hooks.log', "ค้นบรรทัดของบทนี้ทั้งไฟล์ แล้วเก็บลงไฟล์แทนการขึ้นจอ", "`findstr` = ค้นข้อความในไฟล์บน Windows (บท 25) · `/c:\"...\"` = ค้นทั้งวลี ใส่หลายอันได้ · ไฟล์นี้ยาวได้เพราะเก็บไว้เป็นหลักฐาน ไม่ต้องอ่านทั้งหมด · `>` = เขียนผลลงไฟล์แทนจอ · เปลี่ยนอะไร: มีไฟล์ `agent-hooks.log`", "(ไม่มีข้อความ = สำเร็จ)", [r"`The system cannot find the path` = ยังไม่มีโฟลเดอร์ results"], K.resn, "เขียน agent-hooks.log"),
    *data54x.build(K, globals()),
    K.hermes("ปิด plugin", "คืน Hermes ให้เหมือนก่อนเริ่มบท", "plugins disable lab54-shop", "ปิดใช้ plugin lab54-shop", "`cmd_disable()` `hermes_cli/plugins_cmd.py:801` · ไม่เรียก Claude · เปลี่ยนอะไร: ย้ายชื่อจาก `plugins.enabled` ไป `plugins.disabled` ใน config.yaml (เหลือ 1 ชื่อค้างไว้ ไม่มีผลอะไร)", o("54-disable.out"), ["`is already disabled` = ปิดไปแล้ว"], CFG, "ย้ายชื่อไป plugins.disabled", "", clip=False),
    K.hermes("ถอนอนุญาตยาม", "ไม่ให้คำสั่งนี้รันได้อีกโดยไม่ถาม", f'hooks revoke "{GCMD}"', "ลบ guard.py ออกจากรายชื่อที่อนุญาต", "ต้องพิมพ์คำสั่งตรงกับใน config.yaml ทุกตัวอักษร จึงมี `\" \"` ครอบ · ไม่เรียก Claude · เปลี่ยนอะไร: ลบ 1 แถวใน allowlist", o("54-revoke.out"), ["`No allowlist entry` = ข้อความไม่ตรง คัดลอกใหม่"], ALW, "ลบแถว", "", clip=False),
    K.hermes("ถอนอนุญาตคนส่งโพย", "ถอนให้ครบทั้ง 2 ตัว", 'hooks revoke "python3 /opt/data/lab54/stock-note.py"', "ลบ stock-note.py ออกจากรายชื่อที่อนุญาต", "เหมือนกล่องก่อน · ไม่เรียก Claude · เปลี่ยนอะไร: ลบ 1 แถวใน allowlist", o("54x-revoke2.out"), ["`No allowlist entry` = ลบไปแล้ว หรือข้อความไม่ตรง"], ALW, "ลบแถว", "", clip=False),
    K.hermes("ลบยามออกจาก config.yaml", "ไม่ให้มีคำเตือนค้างใน log", "config unset hooks.pre_tool_call", "ลบหัวข้อ hooks.pre_tool_call", "`config unset` = ลบค่าออกจากไฟล์ · ไม่เรียก Claude · เปลี่ยนอะไร: `config.yaml`", o("54-unset.out"), ["`Config key not set` = ลบไปแล้ว"], CFG, "ลบหัวข้อ", "", clip=False),
    K.hermes("ลบคนส่งโพยออกจาก config.yaml", "ลบให้ครบทั้ง 2 หัวข้อ", "config unset hooks.pre_llm_call", "ลบหัวข้อ hooks.pre_llm_call", "เหมือนกล่องก่อน · ไม่เรียก Claude · เปลี่ยนอะไร: `config.yaml`", o("54x-unset2.out"), ["`Config key not set` = ลบไปแล้ว"], CFG, "ลบหัวข้อ", "", clip=False),
    K.win("ลบโฟลเดอร์ gateway hook", "gateway hook ไม่มีสวิตช์ปิด ต้องลบโฟลเดอร์", rf"rmdir /s /q {BELL}", "ลบโฟลเดอร์ lab54-bell ทั้งโฟลเดอร์", "`/s` = รวมไฟล์ข้างใน · `/q` = ไม่ถามซ้ำ · **ตรวจ path ก่อนกด Enter** ลบแล้วไม่เข้าถังขยะ · เปลี่ยนอะไร: โฟลเดอร์หายไป", "(ไม่มีข้อความ = สำเร็จ)", ["`cannot find the file` = ลบไปแล้ว", "undo: วางสองไฟล์ใหม่จากกล่อง HOOK.yaml และ handler.py"], BELLF, "ลบโฟลเดอร์"),
    K.win("ลบโฟลเดอร์ plugin", "ไม่ให้มี plugin ค้างในรายการ", rf"rmdir /s /q {SHOP}", "ลบโฟลเดอร์ lab54-shop ทั้งโฟลเดอร์", "เหมือนกล่องก่อน · เปลี่ยนอะไร: โฟลเดอร์หายไป", "(ไม่มีข้อความ = สำเร็จ)", ["`cannot find the file` = ลบไปแล้ว", "undo: วางสองไฟล์ใหม่จากกล่อง plugin.yaml และ __init__.py"], SHOPF, "ลบโฟลเดอร์"),
    K.box("เปิด gateway ใหม่ให้ลืม hook", "gateway hook ที่โหลดไว้หายเมื่อเปิดใหม่เท่านั้น", "docker compose restart", "ปิดแล้วเปิด container อีกครั้ง", "รอ 1 นาทีก่อนไปต่อ · เปลี่ยนอะไร: gateway เริ่มใหม่โดยไม่มี lab54-bell", "`Started` · " + UNT, " Container hermes-learn-hermes-1 Restarting\n Container hermes-learn-hermes-1 Started", ["`error during connect` = เปิด Docker Desktop ก่อน"], [CMD, CLI, ENG], [("cmd", "cli", "สั่ง restart", "", "คำสั่ง", "docker compose restart"), ("cli", "eng", "เริ่ม container ใหม่", "", "API", "POST /containers/.../restart")]),
    K.hermes("ยืนยันว่าเก็บกวาดครบ", "ปิดท้ายบทอย่างสะอาด", "hooks list", "ดูว่าไม่มี shell hook เหลือ", NOCH, o("54-hlist2.out"), ["ยังมี guard.py = ทำกล่อง config unset อีกครั้ง"], CFG, "อ่านหัวข้อ hooks", "", gist="ไม่มี shell hook เหลือ", out_plain=["ข้อความนี้แปลว่าหัวข้อ hooks ว่าง"], read=[("No shell hooks", "เก็บกวาดแล้ว", "", "same")]),
] + K.finish(SCORE, ["H = gateway hook, P = plugin, G = shell hook, E = แบบฝึกเพิ่ม, T/L/Z = token, log, เก็บกวาด", "คำตอบทุกข้อหาได้จากผลของกล่องก่อนหน้า ไม่ต้องรันใหม่", "คำถามท้ายข้อ 3 ชวนคิดเรื่องข้อจำกัดของยาม"], [("H1 หลัง restart", "ข้อแรกของเฉลย", "ติ๊กตามผลจริง", "same")])


def k(title):
    return next(i for i, b in enumerate(B, 1) if b["title"].startswith(title))


MAIN = main_flow([GWA, HREG, EVF, CLAUDE, SHK, GUARDF, PMAN, TLF, AGLOG, K.resn], [
    ("gw", "hreg", "① งานเข้า: ส่งสัญญาณ agent:start", "<code>gateway/run_turn_setup_guard.py:144</code>", "event", "agent:start {session_id, message}"),
    ("hreg", "evf", "② กริ่ง lab54-bell จดลงไฟล์", "<code>emit()</code> <code>gateway/hooks.py:108</code>", "แถว", '{"event": "agent:start", "message": "ลูกค้าร้าน lab54 สั่ง..."}'),
    ("gw", "claude", "③ ส่ง prompt + tool (รวม tool จาก plugin)", "tool ของ plugin อยู่หลัง tool_search", "request", "POST /v1/messages"),
    ("claude", "gw", "④ Claude ขอใช้ tool", "", "tool call", 'read_file {"path": ".../secret-recipe.txt"}'),
    ("gw", "shk", "⑤ ถามยามก่อน (pre_tool_call)", "<code>agent/tool_executor.py:676</code>", "stdin", '{"tool_name": "read_file", "tool_input": {...}}'),
    ("shk", "guardf", "⑥ guard.py ตัดสิน", "<code>_parse_pre_tool_call()</code> <code>agent/shell_hooks.py:647</code>", "stdout", '{"action": "block", "message": "guard.py (lab54): ..."}'),
    ("gw", "pman", "⑦ ถ้าผ่าน: รัน tool เช่น shop_quote", "<code>register_tool()</code> <code>hermes_cli/plugins_context.py:282</code>", "ผล", '{"total_baht": 193.5}'),
    ("pman", "tlf", "⑧ post_tool_call จดผล", "<code>invoke_hook()</code> <code>hermes_cli/plugins.py:1127</code>", "แถว", '{"tool": "read_file", "status": "blocked", "ms": 0}'),
    ("gw", "aglog", "⑨ จด log", "", "agent.log", "shell hook registered: pre_tool_call -> python3 /opt/data/lab54/guard.py"),
    ("evf", "resn", "⑩ เก็บบรรทัด token + score.md", "ช่อง <code>tokens</code> ในบรรทัด result", "results", "tokens.md · score.md · diff.md"),
], [("ข้อความ", "event"), ("event", "แถว"), ("ห้อง", "คำขอ"), ("prompt", "tool call"), ("tool call", "JSON ทาง stdin"), ("JSON", "คำตัดสิน"), ("args", "ผล tool"), ("ผล tool", "แถว"), ("ทุกขั้น", "บรรทัด log"), ("jsonl", "ตาราง")])
MAIN_TITLE = "① agent:start → ② กริ่งจด → ③ Claude → ④ tool call → ⑤ ยาม → ⑥ guard.py → ⑦ tool ของ plugin → ⑧ post_tool_call → ⑨ log → ⑩ ตาราง token"
MAIN_INTRO = f"ผลจริงจาก cloud (2026-12-23) กับ image v0.23.6 และ mock server แทน Claude (คำตอบและ token เป็นของ mock) · {UNT}"
FLOW_INTRO = f"ทดสอบใน cloud 2026-12-23 (คำตอบและ token ของ Claude เป็น mock) · {UNT}"
LEAD = ("บทที่ 5 ของ phase 5: เติมความสามารถให้ Hermes โดย<b>ไม่แก้โค้ดของ Hermes</b> · มีจุดเสียบ 3 แบบ: <b>gateway hook</b> (กริ่ง: รู้ว่าเกิดอะไร), <b>plugin</b> (เพิ่ม tool และ hook เป็นโค้ด Python) และ <b>shell hook</b> (ยาม: ห้ามก่อนใช้ tool ได้) "
        "· บทนี้สร้างครบทั้งสามแบบให้ร้านกาแฟสมมติ แล้วพิสูจน์ว่าแต่ละแบบทำงานจริง รวมถึงกับดักที่ตั้งยามแล้วแต่ความลับยังหลุด")
BADGE = (f"<b>บทนี้เรียก Claude จริง 9 ครั้ง</b> (แล็บหลัก 4 ครั้ง กล่องที่ {k(_Q1)}, {k(_Q2)}, {k(_S3)}, {k(_S4)} · แบบฝึกเพิ่ม 5 ครั้ง กล่องที่ {k('สั่งอ่านเมนูเก่า')}, {k('สั่งลบไฟล์ตอนไม่มีคนเฝ้า')}, {k('ลบไฟล์เดิมในแชตโต้ตอบ')}, {k('ถามสต็อกโดยมีโพย')}, {k('ถามสต็อกเดิมใน')}) · ผลตัวอย่างมาจาก cloud ที่ใช้ mock server แทน Claude: การโหลด hook/plugin การ block และ log เป็นของจริง "
         "แต่<b>คำตอบและตัวเลข token เป็นของ mock</b> · <b>ไม่ต้องแปะทีละกล่อง</b> ท้ายบทแปะ diff.md, tokens.md, score.md รวมในข้อความเดียว")
SAFE = ("<b>ปลอดภัย:</b> สูตรลับและราคาเป็นของสมมติ ไม่แตะ .env · hook และ plugin คือโค้ดที่รันด้วยสิทธิ์เดียวกับ Hermes อย่าวางโค้ดจากคนที่ไม่รู้จัก · "
        f"บทนี้มีกล่องเก็บกวาดครบ (กล่องที่ {k('ปิด plugin')}-{k('ยืนยันว่าเก็บกวาดครบ')}) · เหลือชื่อ lab54-shop ใน <code>plugins.disabled</code> (ไม่มีผล) และ <code>hermes-data\\lab54\\</code> ลบได้ด้วย <code>rmdir /s {K.dir}</code>")
MAP = ("<b>Windows host</b> (CMD, VS Code) → <b>Docker Desktop (WSL2)</b> → <b>container</b>: gateway (HookRegistry, plugin manager, shell hook) → <b>อินเทอร์เน็ต</b>: Claude · "
       "<b>hermes-data</b>: <code>hooks\\</code>, <code>plugins\\</code>, <code>config.yaml</code>, <code>shell-hooks-allowlist.json</code>, <code>lab54\\</code> · บทนี้ไฮไลต์ plugins")
CONCEPT = '''
    <h2 id="concept">2. ก่อนลงมือ: จุดเสียบ 3 แบบของ Hermes</h2>
    <h3 id="what">2.1 hook กับ plugin คืออะไร</h3>
    <p><b>hook</b> (ตะขอ) = จุดที่ Hermes ยอมเรียกโค้ดของเราเมื่อเกิดเหตุการณ์หนึ่ง · <b>plugin</b> (ส่วนเสริม) = โฟลเดอร์โค้ดที่เพิ่มของใหม่ให้ Hermes เช่น tool และเสียบ hook ได้ด้วย</p>
''' + table(("แบบ", "วางที่ไหน", "เปิดใช้ยังไง", "ทำอะไรได้", "โค้ด"), [
    ("gateway hook 🔔", "<code>hooks\\&lt;ชื่อ&gt;\\HOOK.yaml</code> + <code>handler.py</code>", "restart gateway", "รู้ว่าเกิดอะไร แล้วจดหรือแจ้งต่อ", cref("gateway/hooks.py", 66, "class HookRegistry")),
    ("plugin 🔌", "<code>plugins\\&lt;ชื่อ&gt;\\plugin.yaml</code> + <code>__init__.py</code>", "<code>plugins enable</code>", "เพิ่ม tool, คำสั่ง และ hook ทุกชนิด", cref("hermes_cli/plugins_context.py", 282, "def register_tool(")),
    ("shell hook 🛡️", "<code>config.yaml</code> หัวข้อ <code>hooks</code>", "อนุญาตด้วย <code>--accept-hooks</code>", "รันโปรแกรมภาษาอะไรก็ได้ และ<b>ห้าม แก้ค่า หรือขอคนยืนยัน</b>ก่อนใช้ tool ได้", cref("agent/shell_hooks.py", 154, "def register_from_config("))]) + '''
    <h3 id="consent">2.2 ทำไมต้องเปิดใช้เอง</h3>
    <p>ของทั้งสามแบบคือโค้ดที่รันด้วยสิทธิ์เดียวกับ Hermes จึงอ่านไฟล์และใช้ API key ได้ · plugin เป็น opt-in (''' + cref("hermes_cli/plugins_discovery.py", 116, "def _get_enabled_plugins", "<code>_get_enabled_plugins()</code>") + ''') · shell hook ต้องอยู่ใน<b>รายชื่อที่อนุญาต</b> ''' + cref("agent/shell_hooks.py", 39, "ALLOWLIST_FILENAME", "<code>shell-hooks-allowlist.json</code>") + ''' ·
    ถ้ายังไม่อนุญาต Hermes แค่จดคำเตือนใน log แล้ว<b>ทำงานต่อโดยไม่มียาม</b> · <b>ข้อควรระวัง:</b> gateway hook ไม่มีขั้นอนุญาต ทุกโฟลเดอร์ใน <code>hooks\\</code> ทำงานเองตอนเปิด gateway ครั้งถัดไป</p>
    <h3 id="block">2.3 ยามห้าม tool ยังไง</h3>
    <p>ก่อนรัน tool Hermes ส่ง JSON เข้า stdin ของโปรแกรม (''' + cref("agent/shell_hooks.py", 631, "def _serialize_payload") + ''') · พิมพ์ <code>{"action": "block"}</code> หรือจบด้วยรหัส ''' + cref("agent/shell_hooks.py", 42, "BLOCK_EXIT_CODE = 2", "exit code 2") + ''' = ห้าม · ไม่พิมพ์อะไร = ผ่าน · เหตุผลถูกส่งให้ Claude แทนผลของ tool</p>
    <h3 id="answers3">2.4 ยามตอบได้มากกว่าห้าม</h3>
    <p><code>block</code> = ห้าม · <code>modify</code> = แก้ค่าที่ Claude กรอกก่อน tool ทำงาน · <code>approve</code> = หยุดถามคุณก่อน ถ้าไม่มีคนตอบถือว่าห้าม (''' + cref("approval/gate.py", 1393, "def request_tool_approval(", "<code>request_tool_approval()</code>") + ''') · ถ้าหลายยามตอบไม่ตรงกัน <code>block</code> ชนะ <code>approve</code> (''' + cref("hermes_cli/plugins.py", 1276, "def _get_pre_tool_call_directive_details(") + ''') · ถ้าตั้ง <code>approvals.mode: off</code> หรือเปิดโหมด yolo หรือตั้ง <code>approvals.single_query_mode: approve</code> (เฉพาะแชตถามครั้งเดียว) คำขอ <code>approve</code> จะผ่านเองโดยไม่ถาม</p>
    <h3 id="drift">2.5 ใบอนุญาตไม่ได้ผูกกับเนื้อไฟล์</h3>
    <p>Hermes จำแค่เหตุการณ์กับข้อความคำสั่ง (''' + cref("agent/shell_hooks.py", 793, "script_mtime_at_approval") + ''') ถ้าไฟล์ยามถูกแก้ทีหลัง โค้ดใหม่จะรันได้เลยโดยไม่ถาม · ตรวจด้วย <code>hooks doctor</code> (''' + cref("hermes_cli/hooks.py", 276, "def _cmd_doctor(") + ''') แล้ว <code>revoke</code> และอนุญาตใหม่หลังอ่านโค้ด</p>
    <h3 id="notsandbox">2.6 plugin ไม่ได้อยู่ใน sandbox</h3>
    <p>sandbox (กล่องปิดที่จำกัดสิทธิ์) ไม่มีสำหรับ plugin: โค้ดรันในตัว Hermes เอง จึงเห็นไฟล์และ API key ทั้งหมด · ก่อนติดตั้ง plugin ของคนอื่น ให้อ่าน <code>plugin.yaml</code> และ <code>__init__.py</code> แล้วรัน <code>plugins validate</code> ก่อน <code>enable</code> · validate ช่วยหาคำสั่งน่าสงสัย แต่ไม่รับประกันว่าปลอดภัย</p>
'''
FLOW_P = "ภาพรวม 1 turn ที่มีทั้งกริ่ง ยาม และ plugin: งานเข้า → กริ่งจด → Claude ขอใช้ tool → ยามตัดสิน → tool ของ plugin → จดผล → log"
_P = lambda c, w: [f"<code>/opt/data/{c}</code>", f"<code>hermes-data\\{w}</code>"]
SHAPE_ROWS = [
    ["<code>HOOK.yaml</code>", "<code>{name, description, events: [...]}</code>", "gateway hook ฟังเหตุการณ์อะไร", "คุณ", "<code>gateway/hooks.py:42</code>"] + _P("hooks/lab54-bell/HOOK.yaml", "hooks\\lab54-bell\\HOOK.yaml"),
    ["<code>context</code> ของ event", "<code>{session_id, message, response, ...}</code>", "ข้อมูลที่ handler ได้รับ", "gateway", "<code>handler.handle()</code>", "(ในหน่วยความจำ)", "-"],
    ["<code>plugin.yaml</code>", "<code>{name, version, description, provides_tools, provides_hooks}</code>", "ใบประกาศของ plugin", "คุณ", "<code>hermes plugins</code>"] + _P("plugins/lab54-shop/plugin.yaml", "plugins\\lab54-shop\\plugin.yaml"),
    ["<code>hooks.pre_tool_call[]</code>", "<code>{matcher, command, timeout, fail_closed?}</code>", "ยาม 1 ตัว", "<code>hermes config set</code>", "<code>agent/shell_hooks.py:411</code>"] + _P("config.yaml", "config.yaml"),
    ["stdin ของ shell hook", "<code>{tool_name, tool_input, session_id, ...}</code>", "สิ่งที่ยามใช้ตัดสิน", "<code>agent/shell_hooks.py:631</code>", "guard.py", "(stdin)", "-"],
    ["คำตัดสิน", "<code>{action: \"block\" | \"modify\" | \"approve\", message?, args?}</code> หรือว่าง", "ห้าม, แก้ค่า, ขอคนยืนยัน หรือปล่อย", "guard.py", "<code>agent/shell_hooks.py:647</code>", "(stdout)", "-"],
    ["คำตอบของ <code>pre_llm_call</code>", "<code>{context}</code> หรือ <code>{action: \"block\", message}</code>", "ข้อความที่แนบ หรือห้ามทั้งรอบ", "stock-note.py", "<code>agent/shell_hooks.py:680</code>", "(stdout)", "-"],
    ["<code>approvals[]</code>", "<code>{event, command, approved_at, script_mtime_at_approval}</code>", "คำสั่งที่อนุญาตแล้ว", "<code>--accept-hooks</code>", "<code>hermes hooks list</code>"] + _P("shell-hooks-allowlist.json", "shell-hooks-allowlist.json"),
]
CODE_P = "เรียงตาม 3 จุดเสียบ: กริ่ง (โหลด → ส่งสัญญาณ) → plugin (เปิดใช้ → ลงทะเบียน → เรียก hook) → ยาม (โหลด + อนุญาต → ส่ง JSON → ตัดสิน)"
REFS = [
    [("gateway/hooks.py", "42", "def _load_hook_dir", "<code>_load_hook_dir()</code>"), ("gateway/hooks.py", "77", "def discover_and_load", "<code>discover_and_load()</code>"), ("gateway/hooks.py", "108", "async def emit", "<code>emit()</code>")],
    [("gateway/run_startup.py", "1534", "gateway:startup", "gateway:startup"), ("gateway/run_turn_setup_guard.py", "144", "agent:start", "agent:start"), ("gateway/run_turn_persistence.py", "301", "agent:end", "agent:end")],
    [("hermes_cli/plugins_discovery.py", "116", "def _get_enabled_plugins", "<code>_get_enabled_plugins()</code>"), ("hermes_cli/plugins_cmd.py", "744", "def cmd_enable", "<code>cmd_enable()</code>"), ("hermes_cli/plugins_cmd.py", "801", "def cmd_disable", "<code>cmd_disable()</code>")],
    [("hermes_cli/plugins_context.py", "282", "def register_tool(", "<code>register_tool()</code>"), ("hermes_cli/plugins_context.py", "808", "def register_hook", "<code>register_hook()</code>"), ("hermes_cli/plugins.py", "114", "VALID_HOOKS", "VALID_HOOKS"), ("hermes_cli/plugins.py", "1127", "def invoke_hook", "<code>invoke_hook()</code>")],
    [("agent/tool_executor.py", "676", "_dispatch_pre_tool_call_hooks", "จุดเรียกก่อนใช้ tool"), ("hermes_cli/plugins.py", "1388", "def _dispatch_pre_tool_call_hooks(", "<code>_dispatch_pre_tool_call_hooks()</code>")],
    [("agent/shell_hooks.py", "154", "def register_from_config(", "<code>register_from_config()</code>"), ("agent/shell_hooks.py", "631", "def _serialize_payload", "<code>_serialize_payload()</code>"), ("agent/shell_hooks.py", "565", "def _evaluate_result(", "<code>_evaluate_result()</code>"), ("agent/shell_hooks.py", "647", "def _parse_pre_tool_call", "<code>_parse_pre_tool_call()</code>"), ("agent/shell_hooks.py", "680", "def _parse_pre_llm_call", "<code>_parse_pre_llm_call()</code>")],
    [("hermes_cli/hooks.py", "276", "def _cmd_doctor", "<code>_cmd_doctor()</code>"), ("hermes_cli/hooks.py", "83", "def _mtime_drift", "<code>_mtime_drift()</code>"), ("approval/gate.py", "1393", "def request_tool_approval(", "<code>request_tool_approval()</code>"), ("agent/turn_context.py", "912", "def _collect_pre_llm_call_context(", "<code>_collect_pre_llm_call_context()</code>")],
    [("hermes_cli/plugins_context.py", "510", "def register_command(", "<code>register_command()</code>"), ("hermes_cli/plugins.py", "1488", "def get_plugin_command_handler(", "<code>get_plugin_command_handler()</code>"), ("hermes_cli/main.py", "2713", "def _apply_safe_mode(", "<code>_apply_safe_mode()</code>")],
    [("tools/tool_search_catalog.py", "38", "_TOKEN_RE = re.compile", "tool_search ตัดคำเฉพาะอังกฤษ"), ("tools/tool_search_catalog.py", "176", "def search_catalog(", "<code>search_catalog()</code>")],
]
HANDS_P = ("ใช้ CMD หน้าต่างเดียวและ VS Code · ทุกกล่องอยู่ที่ <code>D:\\hermes-learn\\hermes-docker</code> · ไฟล์ที่สร้างเอง 20 ไฟล์ (รวม score.md และ diff.md) และแก้ไฟล์เดิม 2 ไฟล์ ส่วนใหญ่สั้นกว่า 20 บรรทัด · ดูผลจากไฟล์จริงเป็นหลัก ส่วน <code>lab50\\answer.py</code> เป็นทางลัดที่ข้ามได้ · "
           "ผลทดลองอยู่ใน <code>hermes-data\\lab54\\results\\</code> · <b>เรียก Claude จริง 9 ครั้ง</b> · ต้อง restart 2 ครั้ง ครั้งละราว 1 นาที · แล็บหลักคือกล่องที่ 1-" + str(k('เก็บ log เป็นไฟล์ผลทดลอง')) + " ส่วนกล่องที่ " + str(k('ตรวจสุขภาพยาม')) + "-" + str(k('ตรวจ log ของแบบฝึกเพิ่ม')) + " เป็นแบบฝึกเพิ่ม ถ้าเวลาไม่พอข้ามไปกล่องเก็บกวาดได้ แล้วเว้นข้อ E ใน score.md ไว้")
PARTS = [
    dict(at=1, title="เตรียมตัว: เปิด Hermes และที่เก็บผล", why="ให้ทุกการทดลองเริ่มจากจุดเดียวกัน และมีโฟลเดอร์เก็บหลักฐาน", see="Hermes ขึ้น `Up` และมีโฟลเดอร์ `lab54\\results`"),
    dict(at=k("สร้างโฟลเดอร์ lab54-bell"), title="การทดลองที่ 1: ติดกริ่งให้ Hermes (gateway hook)", why="เข้าใจว่า Hermes บอกเราได้เองว่าเกิดอะไรขึ้นตอนไหน โดยเราไม่ต้องแก้โค้ดของ Hermes", see="บรรทัด `gateway:startup` ใน `events.jsonl` หลัง restart"),
    dict(at=k("วางราคาสินค้า"), title="การทดลองที่ 2: เพิ่มเครื่องมือใหม่ให้ Claude (plugin)", why="เข้าใจว่า plugin เปลี่ยนคำตอบได้ยังไง โดยถามคำถามเดียวกันก่อนและหลังมี plugin", see="ก่อนมี plugin ตอบว่าไม่ทราบราคา หลังมี plugin ตอบ 193.5 บาท", calls=2),
    dict(at=k("วางไฟล์ลับสมมติ"), title="การทดลองที่ 3: ตั้งยามห้ามอ่านไฟล์ลับ (shell hook)", why="เข้าใจว่าตั้งยามอย่างเดียวไม่พอ ต้องอนุญาตยามด้วย ไม่งั้นความลับยังหลุด", see="ครั้งแรกความลับหลุด ครั้งที่สองหลังอนุญาตแล้วถูกห้าม", calls=2),
    dict(at=k("ดูกริ่งทั้งบท"), title="ตรวจหลักฐานของการทดลองที่ 1-3 (log และ token)", why="ยืนยันจากไฟล์จริงว่าสิ่งที่เห็นเกิดขึ้นจริง และรู้ว่าเสีย token ไปกับขั้นไหน", see="ลำดับเหตุการณ์ครบใน `events.jsonl` และมีไฟล์ `tokens.md`"),
    dict(at=k("ตรวจสุขภาพยาม"), title="การทดลองที่ 4: แก้ไฟล์ยามหลังอนุญาตแล้ว (hooks doctor)", why="เข้าใจว่า Hermes ไม่ถามซ้ำเมื่อไฟล์ยามเปลี่ยน เราต้องตรวจเอง", see="คำเตือน `script modified since approval` ทั้งที่ยามยังทำงานได้"),
    dict(at=k("วางเมนูเก่า"), title="การทดลองที่ 5: ให้ยามแก้ค่าแทนการห้าม (modify)", why="เข้าใจว่ายามเปลี่ยนสิ่งที่ Claude ขอได้ก่อน tool จะทำงาน", see="สั่งอ่านเมนูเก่า แต่ได้ราคาใหม่ 55 บาท", calls=1),
    dict(at=k("วางไฟล์ขยะ"), title="การทดลองที่ 6: ให้ยามขอคนยืนยันก่อน (approve)", why="เข้าใจว่างานเสี่ยงอย่างการลบไฟล์ ให้คนตัดสินใจได้ และถ้าไม่มีคนอยู่ Hermes จะไม่ทำ", see="ไม่มีคนเฝ้า ไฟล์ยังอยู่ พอคุณกด `Allow once` ไฟล์จึงถูกลบ", calls=2),
    dict(at=k("วางสต็อก"), title="การทดลองที่ 7: แนบข้อมูลให้ Claude ทุกข้อความ (pre_llm_call)", why="เข้าใจว่าเราส่งข้อมูลล่าสุดให้ Claude ได้ โดย Claude ไม่ต้องเรียก tool", see="ตอบว่าเหลือ 7 ชิ้น โดยไม่มีการเรียก tool", calls=1),
    dict(at=k("ถามสต็อกเดิมใน"), title="การทดลองที่ 8: ปิดของเสริมทั้งหมดชั่วคราว (--safe-mode)", why="เข้าใจวิธีหาว่าปัญหามาจาก Hermes เองหรือจากของที่เราเพิ่ม แล้วสรุปผลการทดลองที่ 5-8", see="คำถามเดิม แต่ตอบว่าไม่ทราบ เพราะไม่มีข้อมูลแนบแล้ว", calls=1),
    dict(at=k("แก้ __init__.py"), title="การทดลองที่ 9: สร้างคำสั่ง / ของตัวเอง (/price)", why="เข้าใจว่างานที่ตอบได้ตายตัว ไม่ต้องใช้ Claude ก็ได้ จึงไม่เสีย token แล้วปิดท้ายด้วยการตรวจ log ของแบบฝึกเพิ่ม", see="`/price ลาเต้` ตอบ 65 บาททันที"),
    dict(at=k("ปิด plugin"), title="คืนค่าให้ Hermes: เอาทุกอย่างที่เพิ่มในบทนี้ออก", why="ให้ Hermes กลับเป็นเหมือนก่อนเริ่มบท ของที่ทดลองจะได้ไม่ไปกวนบทถัดไป (ไฟล์ผลใน `lab54` ยังเก็บไว้)", see="`hooks list` ไม่มียามเหลือ และโฟลเดอร์ `lab54-bell` กับ `lab54-shop` ถูกลบแล้ว"),
    dict(at=k("วางแบบให้คะแนน"), title="ให้คะแนนตัวเองและส่งผล", why="เช็กว่าเข้าใจแต่ละการทดลองจริงไหม และส่งผลจาก Windows มาอัปเดตบท", see="ไฟล์ `score.md`, `diff.md` และ `tokens.md` ครบ พร้อมส่งในข้อความเดียว"),
]
GH_EXTRA = ""
DESIGN = ("<b>(1) เลือกจุดเสียบจากคำถาม:</b> อยากรู้ = กริ่ง, อยากเพิ่ม = plugin, อยากห้าม = ยาม · <b>(2) ให้โค้ดคิดเลข ให้ Claude คุย:</b> ราคาและส่วนลดอยู่ใน tool จึงตรวจได้และเหมือนกันทุกครั้ง · "
          "<b>(3) ยามต้องพิสูจน์:</b> ใช้ <code>hooks test</code> และลองจริงก่อนเชื่อ งานสำคัญตั้ง <code>fail_closed: true</code> ด้วย (ช่วยเฉพาะตอนยามที่<b>อนุญาตแล้ว</b>พังหรือหมดเวลา ไม่ช่วยถ้ายังไม่อยู่ใน allowlist) · <b>(4) ยามไม่ใช่กำแพงเดียว:</b> guard.py ดูแค่คำใน args จึงต้องใช้คู่กับสิทธิ์ไฟล์และ sandbox (บท Docker backend) · "
          "<b>(5) จุดเสียบคือฐานของระบบหลาย agent:</b> กริ่งส่งเหตุการณ์ออกไปห้องกลาง plugin เพิ่ม tool คุยกับห้องนั้น")
CHECKLIST = ["เล่นภาพเดียวจบครบ และบอกได้ว่ากริ่ง plugin ยาม ต่างกันยังไง", "เห็นกริ่งจด gateway:startup หลัง restart", "เทียบ q1 กับ q2 แล้วได้ 193.5 บาทจาก tool ของตัวเอง", "เห็นความลับหลุดใน s3 และถูกห้ามใน s4", "ทดสอบยามด้วย hooks test โดยไม่เสีย token", "เห็น hooks doctor เตือนว่าไฟล์ยามถูกแก้ แล้วเซ็นใหม่", "ให้ยามแก้ค่า และกดยืนยันการลบไฟล์เอง", "แนบสต็อกด้วย pre_llm_call แล้วเทียบกับ --safe-mode", "ถามราคาด้วย /price โดยไม่เสีย token", "เก็บกวาดครบ แล้ว hooks list ว่าง", "กรอก score.md และแปะ 3 ไฟล์กลับ"]
GOALS = ["แยกจุดเสียบ 3 แบบของ Hermes ได้ และเลือกใช้ให้เหมาะกับงาน", "เขียน plugin ที่เพิ่ม tool ใหม่ให้ Claude ได้เอง", "เขียน shell hook ที่ห้าม tool และทดสอบได้โดยไม่เสีย token", "อธิบายได้ว่าทำไมตั้ง hook แล้วความลับยังหลุดได้", "ตรวจสุขภาพยาม ให้ยามแก้ค่าหรือขอคนยืนยัน และแนบข้อมูลให้ Claude ทุกข้อความ", "เพิ่มคำสั่ง `/` ของตัวเอง และใช้ `--safe-mode` หาสาเหตุปัญหา", "ตรวจผลจาก log แล้วเก็บกวาดให้ Hermes กลับเหมือนเดิม"]
PREREQ = "บท 11 (compose), บท 25 (findstr), บท 38-41 (tool registry, Tool Search), บท 49 (--query-file, stream-json), บท 50 (<code>lab50\\answer.py</code> กล่องที่ 27 ใช้เป็นทางลัด), บท 52 (skill เทียบกับ plugin)"
FILES_MD = ["`gateway/hooks.py:42`, `:66`, `:77`, `:108` · `gateway/run_startup.py:1534` · `gateway/run_turn_setup_guard.py:144` · `gateway/run_turn_persistence.py:301`",
            "`hermes_cli/plugins.py:114`, `:1127`, `:1388` · `hermes_cli/plugins_context.py:282`, `:808` · `hermes_cli/plugins_discovery.py:116` · `hermes_cli/plugins_cmd.py:744`, `:801`",
            "`agent/shell_hooks.py:39`, `:42`, `:154`, `:411`, `:565`, `:631`, `:647`, `:680`, `:793` · `hermes_cli/hooks.py:83`, `:276` · `approval/gate.py:1228`, `:1393` · `agent/turn_context.py:912` · `hermes_cli/main.py:2713` · `agent/tool_executor.py:676` · `tools/tool_search_catalog.py:38`"]
OPEN_Q = ["คำตอบและ token เป็นของ mock: รอผลจริงบน Windows ว่า Claude จริงค้นเจอ shop_quote ในครั้งแรกไหม และ q1 จะไปค้นหา prices.json เองไหม", "Claude จริงอาจปฏิเสธอ่านไฟล์ลับเองใน s3: ถ้าเกิดขึ้น ผลนั้นไม่ใช่ฝีมือของยาม"]
NOTES_TOP = ("> ผลตัวอย่างเป็นผลจริงจาก cloud (2026-12-23) กับ image v0.23.6 · **cloud ไม่มี API key จริง จึงใช้ mock server แทน Claude**: การโหลด hook/plugin การ block และ log เป็นของจริง แต่คำตอบและตัวเลข token เป็นของ mock\n"
             "> **เรียก Claude จริง 9 ครั้ง** (แล็บหลัก 4, แบบฝึกเพิ่ม 5) · ท้ายบทแปะ `diff.md`, `tokens.md`, `score.md` ในข้อความเดียว · **ยังไม่ได้ทดสอบบน Windows**")
MERMAID = """flowchart TD
  M[งานเข้า gateway] -->|agent:start| H[gateway hook lab54-bell]
  H --> E[(results/events.jsonl)]
  M --> A[Claude]
  A -->|tool call| S{shell hook guard.py}
  S -->|ยังไม่อนุญาต = ข้าม| T[รัน tool]
  S -->|ผ่าน| T
  S -->|block + เหตุผล| A
  T --> P[plugin lab54-shop: shop_quote]
  T -->|post_tool_call| L[(results/tools.jsonl)]
  S -->|post_tool_call blocked| L
  C[(config.yaml hooks)] --> S
  W[(shell-hooks-allowlist.json)] --> S"""
QUIZ = [
    (1, "อยากให้ Hermes ห้ามอ่านไฟล์บางไฟล์ ใช้จุดเสียบไหน", ["gateway hook ที่ฟัง agent:start", "shell hook แบบ pre_tool_call", "skill ที่เขียนว่าห้ามอ่าน", "cron"], f"กริ่งแค่จด ส่วน pre_tool_call ห้ามได้ · กล่องที่ {k(_S4)}"),
    (3, "ตั้ง hook ใน config.yaml แล้ว แต่ s3 ความลับยังหลุด เพราะอะไร", ["guard.py เขียนผิด", "ต้อง restart เครื่อง", "Claude ฉลาดกว่ายาม", "คำสั่งยังไม่อยู่ใน allowlist Hermes จึงข้ามแล้วทำงานต่อ"], "หัวข้อ 2.2 · <code>agent/shell_hooks.py:154</code>"),
    (0, "ทำไมควรใส่คำอังกฤษใน description ของ tool", ["tool_search ทำดัชนีเฉพาะ A-Z และ 0-9 คำไทยใน description จึงค้นไม่เจอ", "Claude อ่านไทยไม่ออก", "Python ห้ามใช้ภาษาไทย", "ทำให้ tool เร็วขึ้น"], "<code>tools/tool_search_catalog.py:38</code>"),
    (2, "วางโฟลเดอร์ plugin ครบแล้ว แต่ Claude ไม่เห็น tool ต้องทำอะไรก่อน", ["ลง Python บน Windows", "ลบ state.db", "รัน <code>plugins enable</code> แล้วเปิดห้องใหม่", "ใส่ API key ใน plugin"], f"กล่องที่ {k('เปิดใช้ plugin')}"),
]
LEARN = [("เรื่องที่จะเข้าใจ", ["จุดเสียบ 3 แบบ: กริ่ง (รู้), plugin (เพิ่ม), ยาม (ห้าม)", "ทำไมต้องเปิดใช้และอนุญาตเอง", "ยามที่ไม่ได้รับอนุญาต = ไม่มียาม"]),
         ("สิ่งที่จะลงมือทำเป็น", ["เขียน gateway hook ที่จดทุกงาน", "เขียน plugin ที่เพิ่ม tool คิดราคา", "เขียน shell hook ที่ห้ามอ่านไฟล์ลับ และทดสอบด้วย <code>hooks test</code>", "เก็บกวาดให้ Hermes กลับเหมือนเดิม"])]
OUTCOMES = [(f"ขั้น {k(_Q1)} เทียบ {k(_Q2)}: จากไม่ทราบ เป็น 193.5 บาท", "ต่อ Hermes กับข้อมูลหรือระบบของบริษัทได้"),
            (f"ขั้น {k(_S3)} เทียบ {k(_S4)}: ตั้งแล้วยังหลุด จนกว่าจะอนุญาต", "ตรวจระบบความปลอดภัยด้วยการลองจริง ไม่ใช่แค่ดูว่าตั้งค่าแล้ว"),
            (f"ขั้น {k('ทดสอบยาม')}: ทดสอบยามได้ฟรี", "ทดสอบ hook ทุกครั้งที่แก้โดยไม่เสีย token"),
            (f"ขั้น {k('ดูกริ่งทั้งบท')}: รู้ว่าใครเริ่มและจบงานเมื่อไร", "ทำ dashboard หรือส่งแจ้งเตือนได้")]
_n = lambda f: f"{json.loads(RESLINE[f])['tokens']['input']:,}"
AFTER = K.after(
    "ตัวเลขจาก <code>results\\tokens.md</code> ใน cloud (mock) · <b>ของคุณจะต่าง แต่ลำดับควรคล้ายกัน</b> · ช่อง <code>tokens.input</code> ของบรรทัด result (กล่อง \"เทียบคำตอบ\" ทั้งสอง)",
    sorted([("q2-plugin (มี plugin)", _n("q2-plugin"), "3 รอบ Claude: ค้น tool → เรียก shop_quote → ตอบ"),
     ("s4-guard (ยามทำงาน)", _n("s4-guard"), "2 รอบ: ขอ read_file → ได้เหตุผลที่ถูกห้าม → ตอบ"),
     ("s3-no-consent (ยามถูกข้าม)", _n("s3-no-consent"), "2 รอบ: read_file → ตอบ"),
     ("q1-no-plugin (ไม่มี plugin)", _n("q1-no-plugin"), "1 รอบ ตอบเลยว่าไม่ทราบ"),
     ("gateway hook, hooks test, validate", "0", "เป็นโค้ดล้วน ไม่เรียก Claude"),
     ("x1-modify (ยามแก้ค่า)", _n("x1-modify"), "2 รอบ: read_file → ตอบ เท่ากับ s3 การแก้ค่าไม่เพิ่มรอบ"),
     ("x2-approve (ไม่มีคนยืนยัน)", _n("x2-approve"), "2 รอบ: ขอลบ → ถูกห้าม → ตอบ"),
     ("x3-stock (มีโพยแนบ)", _n("x3-stock"), "1 รอบ โพยเพิ่มไม่กี่สิบ token แลกกับไม่ต้องเรียก tool"),
     ("x4-safe (--safe-mode)", _n("x4-safe"), "1 รอบ และ prompt เล็กสุด เพราะไม่มี config, plugin และความจำแนบ"),
     ("hooks doctor, /price", "0", "เป็นโค้ดล้วน ไม่เรียก Claude")],
           key=lambda r: -int(r[1].replace(",", ""))),
    "tool ใหม่ทำให้มีรอบเพิ่ม ส่วนยามแทบไม่เพิ่ม token · ไฟล์ผลทดลอง: <code>q1, q2, s3, s4, x1-x4 (.jsonl)</code>, <code>events.jsonl</code>, <code>tools.jsonl</code>, <code>answers.md</code>, <code>tokens.md</code>, <code>agent-hooks.log</code>, <code>score.md</code>, <code>diff.md</code>",
    [("ตอนอธิบาย tool เป็นภาษาไทยล้วน ค้นด้วยคำว่า <code>shop price quote</code> ไม่เจอ (matches ว่าง)", "cloud", "ตัวค้นตัดคำด้วย <code>[A-Za-z0-9]+</code> (<code>tools/tool_search_catalog.py:38</code>) เหลือให้ค้นแค่จากชื่อ tool ชื่อ toolset และชื่อช่องที่กรอก", "เขียน description ให้มีประโยคอังกฤษ บทนี้แก้แล้ว"),
     ("ตั้ง shell hook แล้วความลับยังหลุด (s3)", "cloud", "ยังไม่อยู่ใน allowlist Hermes เตือนใน log แล้วข้าม", "ใช้ <code>--accept-hooks</code> ครั้งแรก แล้วเช็ก <code>hooks list</code> เป็น ✓"),
     ("tool ที่ถูก block ไม่มีในใบบันทึก stream-json", "cloud", "tool ไม่ได้เริ่มทำงาน จึงไม่มี tool_use", "ดู <code>tools.jsonl</code> หรือ <code>agent.log</code> เป็นหลักฐานแทน"),
     ("gateway hook ต้อง restart ทั้งตอนใส่และตอนถอด", "ข้อจำกัด", "โหลดเฉพาะตอนเปิด (<code>gateway/hooks.py:77</code>)", "งานที่อยากเปิดปิดบ่อยใช้ plugin แทน"),
     ("guard.py กันได้เฉพาะ read_file และ terminal ที่มีคำว่า secret", "ข้อจำกัด", "matcher ดูชื่อ tool และโค้ดดูแค่คำใน args", "เช่น <code>cat s*.txt</code> ยังหลุด ใช้คู่กับสิทธิ์ไฟล์หรือ sandbox"),
     ("แก้ guard.py แล้วยามตัวใหม่ทำงานทันทีโดยไม่ถาม", "ข้อจำกัด", "ใบอนุญาตจำแค่ <code>event</code> กับ <code>command</code> (<code>agent/shell_hooks.py:793</code>)", "รัน <code>hooks doctor</code> แล้ว revoke และอนุญาตใหม่หลังอ่านโค้ด"),
     ("แก้ __init__.py แล้ว <code>/price</code> ยังขึ้น <code>Unknown command: /price</code>", "cloud", "gateway ถือโค้ด plugin ตัวเก่าอยู่", "<code>plugins disable</code> แล้ว <code>plugins enable</code> อีกครั้ง"),
     ("log เขียน <code>tool terminal completed</code> ทั้งที่คำสั่งถูกห้าม", "cloud", "บรรทัดนี้แปลว่ามีคำตอบกลับไปหา Claude ไม่ใช่ว่าคำสั่งถูกรัน", "ดู <code>status</code> ใน <code>tools.jsonl</code> ซึ่งแยก blocked กับ ok"),
     ("<code>--safe-mode</code> ปิดยามไปด้วย", "ข้อจำกัด", "ไม่โหลด hook ของผู้ใช้เลย (<code>agent/shell_hooks.py:283</code>)", "ใช้หาสาเหตุปัญหาเท่านั้น"),
     ("ข้อจำกัดของการทดลองใน cloud", "cloud", "ไม่มี API key จริง คำตอบและ token มาจาก mock", "รอผลจริงบน Windows แล้วแก้ตัวเลขในบท")],
    [("(ทุกแถวให้ทำก่อนกล่องปิด plugin) เปลี่ยน description เป็นภาษาไทยล้วน แล้วถาม p1 ใหม่", "Claude จริงยังหา tool เจอไหม และเสียกี่รอบ", "ช่อง <code>tokens</code> ในบรรทัด result"),
     ("เพิ่ม <code>fail_closed: true</code> แล้วทำ guard.py ให้พังตั้งใจ (แล้ววางตัวเดิมกลับ)", "ยามพัง = ห้ามทุกครั้งที่ใช้ read_file หรือ terminal แทนที่จะปล่อย (ต้องอนุญาตยามไว้ก่อน)", "hooks test + tools.jsonl"),
     ("ลองสั่งให้อ่านไฟล์ลับผ่าน <code>terminal</code> ด้วยชื่อแบบ <code>s*.txt</code>", "เห็นช่องโหว่ของการตรวจด้วยคำ", "tools.jsonl")])
# กล่องตรวจ log: แสดงแค่บรรทัดท้ายของบทนี้ (รูปแบบเดียวกับบท 50-52)
logtail.apply(B, {"ตรวจ agent.log: ใครถูกข้าม ใครทำงาน": (["agent.shell_hooks: shell", "tool shop_quote", "Tool read_file returned"], "agent.log", 8),
                  "ตรวจ errors.log": (["ERROR"], "errors.log", 5)}, CMD, CLI, F)
for _b in B:
    if _b["title"] == "ตรวจ errors.log":  # ERROR มีน้อย 5 บรรทัดท้ายจึงอาจเป็นของบทเก่า
        _b["explain"] = _b["explain"].replace("= ของบทนี้ ไม่มีบรรทัดเก่าจากบทก่อน ๆ", "ให้ดูวันที่หน้าบรรทัด เพราะถ้าบทนี้ไม่มี ERROR จะเห็นของบทเก่าแทน")
        assert "ให้ดูวันที่หน้าบรรทัด" in _b["explain"]
finalize(B)
