# CHANGELOG

บันทึกการเปลี่ยนแปลงของ repo บทเรียน หนึ่งหัวข้อต่อหนึ่งบท (tag `lesson-NN`)

## lesson-55: profiles (2026-12-23)

issue #116 · PR #117

- หน้า `site/lessons/55-profiles.html` และ `notes/55-profiles.md` 56 กล่อง lab + 12 กล่อง GitHub: หลาย Hermes ใน container เดียว แต่ละตัวมีบ้านของตัวเองใน `hermes-data\profiles\<ชื่อ>` (`create_profile()` `hermes_cli/profiles.py:1340`) และ gateway ตัวเดียวดูแลทุกตัว (`profiles_to_serve()` `:1098`)
- แบ่ง Hands-on เป็นหัวข้อใหญ่ 12 ช่วง (การทดลองที่ 1-8, เตรียมตัว, ตรวจหลักฐาน, คืนค่า, ให้คะแนน) แบบบท 54 · เป็นกติกาบังคับของบท 54 ขึ้นไปใน `AGENTS.md` 6.4 และ `check.mjs`
- 🔀 ถามคำถามเดียวกันกับมะลิ (`-p lab55-barista`) และ default: ตัวหนึ่งรู้ อีกตัวไม่รู้ เพราะความจำแยกบ้าน (`tools/memory_tool.py:38`)
- กับดัก 4 จุด: อ่านไฟล์ข้าม profile ได้, `--clone-from` เอาความจำติดไป (`:51`), `profile use` ค้างไว้, `profile export` ตัด `.env` แต่ประวัติแชตติดไป (`:2107`)
- cron แยกสมุดนัด, พักทีละตัวด้วย `-p ชื่อ gateway stop`, กู้คืนด้วย `profile import`, ตรวจ log แยกตาม profile, score.md เฉลย 15 ข้อ, ปัญหาและอุปสรรคที่เจอ
- `cmdhelp.py` เพิ่มคำแปลของ `profile ...`, `-p`, `--clone-from`, `--description`, `gateway stop/start` · `cloud-test/run55.sh` รันชุดทดลองทั้งบท
- ทดสอบคำสั่งทั้งชุดใน cloud กับ image v0.23.6 + mock server แทน Claude (คำตอบและ token เป็นของ mock) · คำศัพท์ 4 คำ · quiz 4 ข้อ · ยังไม่ได้ทดสอบบน Windows

## lesson-54: hooks และ plugins (2026-12-22)

issue #114 · PR #115 (ต่อจาก PR #113 ของบท 53)

- หน้า `site/lessons/54-hooks-plugins.html` และ `notes/54-hooks-plugins.md` 80 กล่อง lab + 13 กล่อง GitHub: จุดเสียบ 3 แบบของ Hermes เทียบเป็นกริ่ง เครื่องคิดเงิน และยาม
- gateway hook `lab54-bell` (`HOOK.yaml` + `handler.py`, `HookRegistry` `gateway/hooks.py:66`) จด agent:start / agent:end ลง `events.jsonl`
- plugin `lab54-shop` เพิ่ม tool `shop_quote` (`register_tool()` `hermes_cli/plugins_context.py:282`) และ hook `post_tool_call` · เทียบก่อน/หลังมี plugin ด้วยคำถามเดียวกัน
- shell hook `guard.py` ห้ามอ่านไฟล์ลับ (`pre_tool_call`, `agent/shell_hooks.py:647`) · 🔀 กับดัก: ตั้ง hook แล้วแต่ยังไม่อนุญาต ความลับยังหลุด · ทดสอบด้วย `hooks test` โดยไม่เสีย token
- ดูคำตอบและ token จากบรรทัด `result` ใน `.jsonl` ตรง ๆ ด้วย `findstr exit_code` (`answer.py` เป็นทางลัด), ตรวจ log 3 ขั้น, score.md เฉลย 20 ข้อ, กล่องเก็บกวาดครบ, ปัญหาและอุปสรรคที่เจอ (เช่น tool_search ไม่ทำดัชนีคำไทย `tools/tool_search_catalog.py:38`)
- ทดสอบคำสั่งทั้งชุดใน cloud กับ image v0.23.6 + mock server แทน Claude (คำตอบและ token เป็นของ mock) · คำศัพท์ 7 คำ · quiz 4 ข้อ · ยังไม่ได้ทดสอบบน Windows
- แบ่ง Hands-on เป็นหัวข้อใหญ่ 13 ช่วง (การทดลองที่ 1-9, เตรียมตัว, ตรวจหลักฐาน, คืนค่า, ให้คะแนน) แต่ละช่วงบอกว่าทำเพื่ออะไรและควรเห็นอะไร พร้อมตารางรวมต้น Hands-on
- แบบฝึกเพิ่ม 6 เรื่อง (ผู้เรียนขอ 2026-12-23, `authoring/data54x.py`): `hooks doctor` จับไฟล์ยามที่ถูกแก้หลังอนุญาต, ยามตอบ `modify` กับ `approve` ได้ (มีแชตโต้ตอบให้กดยืนยันเอง), `pre_llm_call` แนบสต็อก, `--safe-mode` และคำสั่ง `/price` จาก plugin

## lesson-53: cron (2026-12-22)

issue #112 · PR #113

- หน้า `site/lessons/53-cron.html` และ `notes/53-cron.md` 72 กล่อง lab + 12 กล่อง GitHub: นาฬิกา cron อยู่ใน gateway (`InProcessCronScheduler` `cron/scheduler_provider.py:480` ตื่นทุก 60 วินาที), สมุดนัด `cron\jobs.json`, สมุดลงเวลา `cron\executions.db`, ไฟล์ผล `cron\output`
- งาน 3 แบบกับร้านกาแฟสมมติ (มีกับดัก 2 จุด): `--no-agent` ที่ไม่เสีย token (`cron/scheduler.py:1450`), `--monitor-script` + skill ที่ปลุก Claude เฉพาะตอนสต๊อกเปลี่ยน (`cron/monitor.py:155`) และงานที่สั่งเป็นภาษาคนในแชตผ่าน `cronjob_manage` (`tools/cronjob_tools.py:1145`)
- ทดลองเพิ่มตามคำขอผู้เรียน (2026-12-22): ชื่องานเทียบ job id ใน `cron runs`, ปลายทาง `deliver` / `failure_deliver` กับงานที่พังตั้งใจ (`bot-chat`, `all`, `inbox`), การชดเชย 3 แบบตอนปิดเครื่อง 6 นาที (งานวนซ้ำ, `--catch-up off`, งานครั้งเดียว `cron/missed_runs.py:78`) และเพดานไฟล์ผล `cron.output_retention`
- ดูผลจากต้นทางจริง: คำสั่ง `hermes cron ...`, `type` / `findstr` บน `hermes-data` และบรรทัด `API call #` ใน `agent.log` แทนสคริปต์สรุป (ตัด `cronshow.py` ออก) · เพิ่มเป็นมาตรฐานใน AGENTS.md หัวข้อ 6.6
- ตรวจ log · score.md เฉลย 19 ข้อ · ปัญหาและอุปสรรคที่เจอ · การทดลองเพิ่ม · เกร็ดน่ารู้และสิ่งที่ลองจริงไม่ได้พร้อมเหตุผล
- ชุดทดลองเสริมท้ายบท 52 (กล่องที่ 40-85 ทำแยกได้ เลขกล่องเดิม 1-39 ไม่เปลี่ยน): `skills.external_dirs`, `skills.auto_load`, `skills.write_approval`, ledger + `curator rollback <id>`, `curator adopt` / เก็บเข้ากรุ / restore และคืน config ครบ (`authoring/data52x.py`)
- คำแปลคำสั่งแบบง่าย (ตามคำขอผู้เรียน 2026-12-22): ทุกกล่องของบท 52 ขึ้นไปบอกว่าคำสั่ง hermes ค่า config ไฟล์ และทุกตัวเลือกกับค่าที่ใส่คืออะไร ต้น Hands-on มีตารางชื่อเรียกแต่ละส่วน ตารางรวมคำสั่ง ตารางรวมค่า ตารางค่าทั้งหมดที่ใส่ได้ และ "คู่ที่ชวนสับสน" เช่น `config set` กับ `config unset` (`authoring/cmdhelp.py`)
- ท้ายบทแปะแค่ `diff.md`, `tokens.md`, `score.md` ในข้อความเดียว (ตาม AGENTS.md หัวข้อ 11) · เพิ่ม `authoring/labkit.py` ตัวช่วยร่วมของบท 53 ขึ้นไป
- ทดสอบคำสั่งทั้งชุดใน cloud กับ image v0.23.6 + mock server แทน Claude (คำตอบและ token เป็นของ mock) · คำศัพท์ 4 คำ · quiz 4 ข้อ · ยังไม่ได้ทดสอบบน Windows

## lesson-52: skills (2026-12-21)

issue #108 · PR #109 (ต่อจาก PR #107 ของบท 51 ให้ merge PR #106 และ #107 ก่อน)

- หน้า `site/lessons/52-skills.html` และ `notes/52-skills.md` 38 กล่อง lab + 12 กล่อง GitHub: ดูโฟลเดอร์ `hermes-data\skills` (`get_skills_dir()` `hermes_constants.py:1407`, skill ที่มากับ image sync ลงมาพร้อม `.bundled_manifest` `tools/skills_sync.py:398`), `hermes skills list`, `hermes prompt-size` ก่อน/หลังเพิ่ม skill (ดัชนี 3,174 B → 3,340 B)
- เขียน skill เองด้วย VS Code: `skills\team-daily-report\SKILL.md` (frontmatter name/description + กติกาการสรุปรายงาน + ห้ามใส่รหัสผ่าน) แล้วดูว่า system prompt มีแค่ดัชนีสั้น `<available_skills>` (`build_skills_system_prompt()` `agent/prompt_builder.py:1242`, `_render_skills_index()` `:1305`) และ Claude โหลดเนื้อเต็มด้วย tool `skill_view` (`tools/skills_tool.py:634`)
- สคริปต์ `lab52\skillshow.py`: พิมพ์ manifest, SKILL.md ของเรา, `.usage.json` (`bump_view` / `bump_use` `tools/skill_usage.py:502`, `:506`) และ 3 บรรทัดท้ายของ `.curator_ledger.jsonl` (`append_entry()` `tools/skill_ledger.py:298`)
- เทียบ r1 มี skill กับ r2 ปิด skill ด้วย `skills.disabled` (`get_disabled_skill_names()` `agent/skill_utils.py:281`) บน `today.md` ที่มีกับดักรหัสผ่าน wifi · ให้ Hermes สร้าง skill `thai-date` เองด้วย `skill_manage` (`_create_skill()` `tools/skill_manager_tool.py:471`, created_by "learn" + 1 บรรทัดใน ledger) แล้วใช้ skill ใหม่ใน turn ถัดไป · `hermes curator status`
- ท้ายการทดลองแบบบท 50: ตาราง token ต่อ turn ด้วย `lab50\tokens.py` (turn ที่ใช้ skill มีรอบ `skill_view` เพิ่ม 1 รอบ), ตรวจ log 3 ขั้น (`gateway.log`, `agent.log` `tool skill_view completed` `agent/tool_executor.py:1134`, `errors.log`), เก็บ log + สำเนา skill ไว้ใน `lab52\results`, score.md เฉลย 15 ข้อ, 6.2 ปัญหาและอุปสรรคที่เจอ, 6.3 การทดลองเพิ่ม
- สคริปต์ `lab50\answer.py` (ตามคำขอผู้เรียน 2026-12-22): พิมพ์ `result.text` ของทุกไฟล์ `.jsonl` ให้อ่านง่ายบนจอ ไม่เรียก Claude ซ้ำ (`emit_result()` `hermes_cli/stream_json.py:87`) และบันทึกลง `results\answers.md` · บท 50 เพิ่มกล่องเขียน/รัน (กล่องที่ 27-28) บท 51 เพิ่มกล่องที่ 31 บท 52 เพิ่มกล่องที่ 30 พร้อมตัวอย่างคำตอบแบบอ่านง่าย · เลขกล่องหลังจุดที่แทรกเลื่อนตาม
- กล่องตรวจ log ①②③ ของบท 50-52 (ตามคำขอผู้เรียน 2026-12-22): เปลี่ยนจาก `findstr` / `type` ทั้งไฟล์เป็น `docker compose exec -T hermes sh -c "grep -F -e '...' /opt/data/logs/X.log | tail -n N"` และ `tail -n 10 errors.log` ผลจึงเหลือแค่บรรทัดของบทนี้ (`authoring/logtail.py`) · กล่องเก็บ log เป็นไฟล์ผลทดลองยังใช้ findstr เหมือนเดิม
- ทดสอบคำสั่งทั้งชุดใน cloud กับ image v0.23.6 + mock server แทน Claude (ไม่มี API key จึงเป็นคำตอบและตัวเลข token ของ mock) · คำศัพท์ 4 คำ · quiz 5 ข้อ · สรุปภาพเดียวจบแบบบท 27 · ยังไม่ได้ทดสอบบน Windows

## lesson-51: memory (2026-12-21)

issue #105 · PR #107 · ยืนยันบน Windows แล้ว (2026-12-21, claude-opus-5-5, score 17/17) และแก้บทตามผลจริง: ห้องใหม่หลังความจำเปลี่ยนยังอ่าน cache ได้ 13,005 token เขียนใหม่แค่ ~2,400 (ความจำอยู่ใน tier volatile ท้าย system prompt `agent/system_prompt.py:821`) ไม่ใช่ 0 แบบใน mock · ปิด user profile ทำให้ schema ของ tool memory เปลี่ยน จึงอ่าน cache ไม่ได้เลย (`tools/memory_tool.py:450`) · ตาราง token ใช้ตัวเลขจริง (รวม 93,045 token)

- หน้า `site/lessons/51-memory.html` และ `notes/51-memory.md` 38 กล่อง lab + 12 กล่อง GitHub: ดูโฟลเดอร์ `hermes-data\memories` (`get_memory_dir()` `tools/memory_tool.py:38`), `hermes config get memory` (เพดาน 2,200 / 1,375 ตัวอักษร, `nudge_interval` 10, `hermes_cli/config_defaults.py:1259`), `hermes prompt-size` ก่อน/หลัง (user profile 0 B → 573 B), สำรองไฟล์ความจำเดิมไว้ใน `results\before` ก่อนทดลอง
- สคริปต์ `lab51\memshow.py`: โหลดความจำด้วย `MemoryStore.load_from_disk()` ตัวเดียวกับ agent แล้วพิมพ์ไฟล์ดิบ (คั่นด้วย `§` `tools/memory_tool_store.py:26`) คู่กับก้อนที่จะเข้า system prompt (`format_for_system_prompt()` `:655`)
- ให้ Hermes จดความชอบด้วย tool `memory` (add target=user, `tools/memory_tool.py:222`) แล้วเทียบ: ห้องเดิมไม่เห็นความจำใน system prompt (snapshot แช่แข็ง + ห้องที่คุยต่อใช้ system prompt เดิม `agent/conversation_loop.py:898`) ส่วนห้องใหม่รู้จากก้อน USER PROFILE (`_memory_parts()` `agent/system_prompt.py:548`)
- 🔀 ลองอีกแบบ 3 แบบ: ห้องใหม่หลังจด (cache_read 0 / cache_write ทั้งก้อน), ใส่รายการอันตรายลง MEMORY.md ด้วยมือ (ด่านตอนโหลดแทนด้วย `[BLOCKED: ... prompt_injection, send_to_url]` + WARNING ใน log แต่ไม่ลบไฟล์ `tools/memory_tool_store.py:223`, `approval/threat_patterns.py:70`, `:124`) และปิด `memory.user_profile_enabled` (ไฟล์ยังอยู่แต่ก้อนหาย `agent/system_prompt.py:555`)
- ท้ายการทดลองแบบบท 50: ตาราง token ต่อ turn ด้วย `lab50\tokens.py` ซ้ำ (ราคาของความจำ = ก้อนที่ส่งทุก turn + cache miss ครั้งแรกหลังเปลี่ยน), ตรวจ log 3 ขั้น (`gateway.log`, `agent.log` `tool memory completed` / `blocked at load`, `errors.log`), เก็บ log + สำเนาความจำ before/after, score.md เฉลย 17 ข้อ, 6.2 ปัญหาและอุปสรรคที่เจอ, 6.3 การทดลองเพิ่ม
- ทดสอบคำสั่งทั้งชุดใน cloud กับ image v0.23.6 + mock server แทน Claude (ไม่มี API key จึงเป็นคำตอบและตัวเลข token ของ mock) · คำศัพท์ 4 คำ · quiz 5 ข้อ · สรุปภาพเดียวจบแบบบท 27

## lesson-50: sessions และ state.db (2026-12-21)

issue #104 · PR #106 · ยืนยันบน Windows แล้ว (2026-12-21, claude-opus-5-5, score 14/14) และแก้บทตามผลจริง: turn 1 Claude เรียก `memory` เอง จึงเพิ่มกล่องลบชื่อรหัสออกจาก MEMORY.md ก่อนลองห้องใหม่, ตาราง token ใช้ตัวเลขจริง (รวม 196,216 token)

- บทแรกของ phase 5 (State) · หน้า `site/lessons/50-sessions.html` และ `notes/50-sessions.md` 36 กล่อง lab + 12 กล่อง GitHub: ดู `state.db` บน D: (บน Docker Desktop ไม่มี `-wal`/`-shm` เพราะ Hermes ปฏิเสธ WAL บน cross-VM bind mount, `sqlite_support.py:423-431`), `hermes sessions stats` / `list --all` (ห้องจาก `-q` เป็น source `oneshot` ถูกซ่อนถ้าไม่ใส่ `--all`, `hermes_cli/sessions_cmd.py:338`), สคริปต์ `lab50\sessions.py` (เปิด state.db แบบ `mode=ro` ส่องตาราง `sessions` / `messages`)
- คุย 3 turn ในห้องชื่อ `lab50-demo` ด้วย `-c lab50-demo --create-if-missing` (`hermes_cli/_parser.py:288`, `:290`): จำชื่อรหัส → อ่านไฟล์ (มี tool call = รอบเพิ่ม) → ถามชื่อรหัสอีกครั้ง แล้วดูแถวใน state.db ทุกขั้น
- 🔀 ลองอีกแบบ 2 แบบ: ถามใน session ใหม่ (ตอบไม่ได้ เพราะไม่มีประวัติ) และให้ค้นจากห้องเก่าด้วย `session_search` (ซ่อนหลัง `tool_search`, `tools/session_search_tool.py:980`)
- สคริปต์ `lab50\tokens.py`: แปลง token สะสมใน stream-json (`result.tokens` เป็นยอดสะสมของห้อง และ input รวม cache) เป็นตาราง token ต่อ turn (ใหม่ / cache_read / cache_write / output) แล้วเทียบกับยอดใน state.db · `hermes insights` (Input ไม่รวม cache, `agent/insights.py:210`) · `hermes sessions export --session-id`
- เริ่มมาตรฐานท้ายการทดลองแบบใหม่ตั้งแต่บท 50: ตรวจ log 3 ขั้น (`gateway.log` inbound/response ready, `agent.log` บรรทัด `API call #N` พร้อม token ต่อรอบ `agent/turn_usage.py:280`, `errors.log`), เก็บ log เป็นไฟล์ผลทดลองใน `lab50\results`, แบบให้คะแนน `score.md` (เฉลย 14 ข้อ มีกับดัก), หัวข้อ 6.1 ตาราง token ว่าขั้นไหนกินมากเพราะอะไร, 6.2 ปัญหาและอุปสรรคที่เจอ, 6.3 การทดลองเพิ่มที่แนะนำ · `scripts/check.mjs` บังคับ h2#tokens, h2#problems และ score.md ในบท 50 ขึ้นไป
- ทดสอบคำสั่งทั้งชุดใน cloud กับ image v0.23.6 + mock server แทน Claude (ไม่มี API key จึงเป็นตัวเลข token ของ mock) · คำศัพท์ 4 คำ · quiz 5 ข้อ · สรุปภาพเดียวจบแบบบท 27 · ยังไม่ได้ทดสอบบน Windows

## lesson-49: บทพิเศษ ทดสอบ Hermes กับงานเลขาจริง (2026-12-18)

issue #102 · PR #103

- บทพิเศษตามคำแนะนำพี่เลี้ยงฝึกงาน (บันทึก 10 ธ.ค. 2569: ลองงานเลขาจริงแล้วจดว่าทำได้ดีแค่ไหน) · ใช้เลข 49 ที่ว่างอยู่ท้าย phase 4 ไม่ต้องเลื่อนเลขบทอื่น
- หน้า `site/lessons/49-secretary-test.html` และ `notes/49-secretary-test.md` 34 กล่อง lab + 12 กล่อง GitHub: ข้อมูลตัวอย่างที่มีกับดัก (`meeting.md`, `team-calendar.md`, `followups.md`, `updates.md`), prompt ภาษาไทย 4 ไฟล์, ให้ Hermes ตัวจริงทำ 3 งานด้วย `hermes chat --query-file ... --format stream-json > ...jsonl` (สรุปประชุม + skill `meeting-action-items`, หาเวลานัดและเขียน `.ics`, อัปเดตงานค้างและร่างข้อความทวง), สคริปต์ `lab49\report.py` (นับ tool, token, exit_code จากใบบันทึก และตรวจ `.ics` เทียบปฏิทิน), แบบให้คะแนน `score.md` เฉลย 26 ข้อ (ความถูก / ความครบ / นาทีที่แก้เอง)
- 🔀 ลองอีกแบบ 2 แบบ: สรุปประชุมแบบไม่โหลด skill และตั้งเตือนอัตโนมัติด้วย cron แบบ paused (`tool_search` → `cronjob_manage`, `cron\jobs.json`) แล้ว `hermes cron list` / `remove`
- ตาราง "AI เลขาของทีมต้องมี vs Hermes มี": ปฏิทิน/อีเมล (skill `google-workspace`, `himalaya`, connector ผ่าน Nous Portal ยังไม่ได้ตั้ง), แชตทีม (platform `line`/`slack` phase 6), เชิงรุก (cron มีแล้ว), ทะเบียนงาน (`todo_list` อยู่ใน session เดียว), กันรายงานเกินจริง (`File-mutation verifier`)
- ตรวจ log ของ Hermes 3 ขั้น (31-33): `findstr` ใน `hermes-data\logs\gateway.log` (คู่ `inbound message` / `response ready` ต่องาน พร้อม time และ api_calls, `gateway/run_turn.py:172`, `gateway/run_turn_persistence.py:164`), `agent.log` (`tool ... completed` ต่อ tool พร้อมเลข session, `agent/tool_executor.py:1134`) เทียบกับ report.py และ `errors.log` (คำเตือน `send_document fallback` และ `Connector search failed` เป็นหลักฐานช่องว่างของ AI เลขา)
- ผลจริงบน Windows (2026-12-19, Claude จริง): 5 งานจบปกติ · ขั้นที่ 11 และ 30 ใช้ผลจริงแทน mock · แก้ `lab49\report.py` บรรทัด 43 ให้หาเวลาเฉพาะใน VEVENT (รุ่นแรกอ่าน `DTSTART:19700101T000000` ใน VTIMEZONE ได้ปี 1970) · อัปเดตคำอธิบาย: งานนัดหมาย Claude เรียก `terminal` / `execute_code` เพิ่ม และงานตั้งเตือนใช้ `tool_describe` ตรง ๆ (`tools/tool_search_catalog.py:265`, `tools/deferral.py:797`)
- score.md จริงบน Windows: สรุปประชุม 10/10 (ทั้งมีและไม่มี skill), นัดหมาย 8/8, ติดตามงาน 8/8, ไม่ต้องแก้เอง, cron paused สร้าง/ลบได้ · ผู้เรียนยืนยัน "ผ่าน" ทุกขั้น จึงเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกทั้งบท
- พบระหว่างทดสอบ: รันงานที่เขียนไฟล์ชื่อเดิมซ้ำ `write_file` ปฏิเสธการเขียนทับไฟล์ที่ session ใหม่ยังไม่ได้อ่าน (`tools/file_tools_write_guards.py:617`) บทจึงให้ `ren` ไฟล์ก่อนรอบเทียบ
- ทดสอบคำสั่งทั้งชุดใน cloud กับ image v0.23.6 + mock server แทน Claude (ไม่มี API key) · คะแนนจริงรอผลจาก Windows · คำศัพท์ 6 คำ · quiz 5 ข้อ · สรุปภาพเดียวจบแบบบท 27 · ยังไม่ได้ทดสอบบน Windows

## lesson-48: สรุป phase 4: tool 1 ครั้งเดินทางผ่านอะไรบ้าง (2026-12-17)

issue #100 · PR #101

- หน้า `site/lessons/48-tools-journey.html` และ `notes/48-tools-journey.md` 9 กล่อง lab + 12 กล่อง GitHub: สคริปต์ `journey.py` ตัวเดียวเรียกชิ้นส่วนจริงของบท 40-47 แล้วพิมพ์ผลทีละสถานี (สมุด → toolsets → schema → tool call → ด่าน → backend → tool result → tool_result)
- สรุปภาพเดียวจบ 9 สถานี (แบบบท 27/37) · การ์ดบท 40-47 ต่อสถานี · ตารางเทียบ terminal / browser / MCP · ไฟล์ร่องรอยใน hermes-data · จำ 3 ข้อ
- 🔀 ลองอีกแบบ 2 แบบ: คำสั่งลบในงาน cron (ด่าน approval บล็อก, โฟลเดอร์ยังอยู่) และ tool ของ MCP (ซ่อนหลังสะพาน `tool_call`, ไม่ผ่านด่านคำสั่ง)
- ทดสอบจริงใน cloud กับ image v0.23.6 (ไม่เรียก Claude) · คำศัพท์ 3 คำ · quiz 5 ข้อ · ยังไม่ได้ทดสอบบน Windows

## lesson-47: MCP (2026-12-17)

issue #97 · PR #99 (ต่อจาก PR #98 ของบท 46 ให้ merge PR #98 ก่อน)

- บท 47 แก้คำอธิบาย: tool ของ MCP ไม่ได้อยู่ในรายการ tool ทุกรอบ แต่ซ่อนหลังสะพาน `tool_search` / `tool_call` (บท 41, `tools/deferral.py:453`) พบตอนทำ lab บท 48
- บท 47 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-17): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้า, flow และ notes ของบท 47 และชี้ลิงก์ notes ไป main
- หน้า `site/lessons/47-mcp.html` และ `notes/47-mcp.md` 19 กล่อง lab + 12 กล่อง GitHub: เขียน MCP server เอง `hermes-data\mcp-lab\shop_server.py` (MCP SDK 2.3.0 `MCPServer`, tool `list_items` / `get_price`), `hermes mcp add` / `config get mcp_servers.shop` / `mcp list` / `mcp test`, สคริปต์ `lab47\mcp.py` (`discover_mcp_tools()` → ชื่อ `mcp__shop__*` ใน toolset `mcp-shop` + utility 4 ตัว, schema, tool call 3 ครั้ง), ดู error ที่ถูกซ่อนใน `logs\mcp-stderr.log`
- 🔀 ลองอีกแบบ 2 แบบ: `hermes tools disable shop:list_items` (exclude → `Unknown tool`) และ server v2 ที่โยน `ToolError` (ข้อความ error ถึง Claude ครบ) เทียบกับขั้นที่ 12
- anatomy: `mcp_servers:` → `_load_mcp_config()` → `discover_mcp_tools()` (gateway เรียกตอนเริ่ม) → `_connect_server()` → `_stdio_launch()` (env กรองด้วย `_build_safe_env()`) → `_register_server_tools()` (`_make_tool_filter()`, `mcp_prefixed_tool_name()`, `_convert_mcp_schema()`, `_scan_mcp_description()`) → `_make_tool_handler()` → `session.call_tool()` → `_render_call_tool_result()`
- docs กับโค้ด: ตัวอย่าง `from mcp.server.fastmcp import FastMCP` ในเว็บใช้ไม่ได้กับ SDK 2.3.0 ใน image (ผลจริง: `FastMCP was renamed to MCPServer`) บทนี้ใช้ `MCPServer`
- ทดสอบจริงใน cloud กับ image v0.23.6 (ไม่เรียก Claude) · คำศัพท์ 6 คำ · quiz 5 ข้อ · สรุปภาพเดียวจบแบบบท 27 · กล่อง "บทนี้จะได้เรียนรู้อะไร" + ตาราง "ผลที่คาดว่าจะได้รับ"

## lesson-46: browser tool (2026-12-17)

issue #96 · PR #98 (รวม branch ที่เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 44-45 ออกแล้ว)

- บท 46 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-17): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้า, flow และ notes ของบท 46 และชี้ลิงก์ notes ไป main
- หน้า `site/lessons/46-browser-tool.html` และ `notes/46-browser-tool.md` 15 กล่อง lab + 12 กล่อง GitHub: `hermes tools list | findstr`, `hermes config get browser.engine` / `browser.allow_private_urls`, สคริปต์ที่ผู้เรียนเขียนเอง `lab46\browser.py` (เปิดเว็บจำลองใน container ที่ 127.0.0.1:8046, ส่ง tool call `browser_exec` 6 รอบ: เปิด+อ่าน+เขียน items.json / หน้าเว็บค้าง / ตัวแปรหาย / ถ่ายภาพ / ที่อยู่ metadata ถูกบล็อก), ดู `items.json` และ `shot.png` ใน `hermes-data\cache\browser-use\workspace\lab46` จาก Windows
- 🔀 ลองอีกแบบ 2 แบบ: terminal docker (127.0.0.1 ถูกบล็อก `Blocked: URL targets a private or internal address`) และ `session` แยก (`about:blank`) เทียบกับขั้นที่ 9
- anatomy: tool call → `browser_exec()` → `_code_url_verdict()` / `_url_policy_error()` (metadata บล็อกเสมอ, private บล็อกเมื่อ `is_local_backend()` เป็น False) → `_route_backend()` → `get_session_info()` → `_create_chromium_session()` → `launch_chromium()` → `python -m browser_harness.run` ผ่าน CDP → โฟลเดอร์งาน `_workspace_dir()` → tool result `{success, exit_code, output, workspace, [stderr], [screenshot_path], [session]}` · `browser_exec` ถูกซ่อนเมื่อ session ไม่มี toolset terminal (`_rewrite_browser_exec()`)
- docs กับโค้ด: tool แบบเก่า (`browser_navigate` ฯลฯ) ถูกเอาออกแล้วในโค้ดที่ปักหมุด (`tools/browser_tool.py:1-5`) เหลือ `browser_exec` + `browser_cdp`, `browser_dialog`, `browser_vault` · ยึดโค้ด
- ทดสอบจริงใน cloud กับ image v0.23.6 (ไม่เรียก Claude, ไม่ออกอินเทอร์เน็ต) · คำศัพท์ 6 คำ · quiz 5 ข้อ · สรุปภาพเดียวจบแบบบท 27 · กล่อง "บทนี้จะได้เรียนรู้อะไร" + ตาราง "ผลที่คาดว่าจะได้รับ"
- รวม commit ของบท 44-45 ที่ผ่านบน Windows แล้ว (ผู้เรียนแจ้ง 2026-12-17)

## lesson-45: approval และ guardrail (2026-12-17)

issue #93 · PR #95 (ต่อจาก PR #94 ของบท 44 ให้ merge PR #94 ก่อน)

- หน้า `site/lessons/45-approval.html` และ `notes/45-approval.md` 13 กล่อง lab + 12 กล่อง GitHub: `hermes config get approvals.mode` / `approvals.cron_mode`, `hermes approvals test` แบบไม่รัน 4 คำสั่ง (`ls -la` allow, `rm -rf /tmp/lab45` ask-approval, `rm -rf /` hardline-deny, `--env-type docker` allow), สคริปต์ที่ผู้เรียนเขียนเอง `lab45\gate.py` (ใช้ HERMES_HOME ชั่วคราวใน /tmp ตั้ง `approvals.mode: manual` + `approvals.deny`, ตัวตรวจ 2 ชั้น, ด่านเดียวกันใน 5 สถานการณ์, กฎห้ามชนะ docker, tool result `status: blocked` ใน cron และยืนยันว่าคำสั่งไม่ถูกรัน)
- anatomy: `terminal_tool()` → `_run_approval_guards()` → `check_all_command_guards()` ไล่ ① backend แยกข้าม (เหลือ deny) ② `_floor_block()` hardline/runtime/sudo -S/deny ③ yolo/off/allowlist ④ `_presence()` (cron/-q → `*_mode` deny, ไม่มีช่องทางเลย → ปล่อย) ⑤ `detect_dangerous_command()` ⑥ `_human_decision()` (smart → model ผู้ช่วยก่อน)
- docs กับโค้ด: `security.md:252` บอกว่า backend แยกข้ามด่าน ตรงกับโค้ด แต่โค้ดยังบังคับ `approvals.deny` และไม่ข้ามเมื่อ docker mount path ของ host · ลำดับใน `hermes_cli/approvals_test.py:7-11` ตรงกับ `check_all_command_guards()`
- ทดสอบจริงใน cloud กับ image v0.23.6 (ไม่เรียก Claude, ไม่มีคำสั่งอันตรายถูกรัน) · คำศัพท์ 6 คำ · quiz 5 ข้อ · สรุปภาพเดียวจบแบบบท 27 · กล่องไฟล์มี "โค้ดนี้ทำอะไร (ฉบับย่อ)" · กล่อง 📋 มี "อ่านผลแบบง่าย (ทีละช่วง)" · ทุกกล่องมี "คำสั่งนี้ทำอะไร"
- บท 45 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-17): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้า, flow และ notes ของบท 45 และชี้ลิงก์ notes ไป main

## lesson-44: Docker เป็น terminal backend และความเสี่ยงของ docker socket (2026-12-17)

issue #92 · PR #94 (รวมการเอาป้าย Windows ของบท 42-43 ออกด้วย)

- หน้า `site/lessons/44-docker-backend.html` และ `notes/44-docker-backend.md` 15 กล่อง lab + 12 กล่อง GitHub: โหลด image sandbox `nousresearch/hermes-sandbox:desktop` (ล็อก digest `6bf0f004`), แผ่นใส `compose.sandbox.yaml` ที่ผู้เรียนเขียนเอง (mount `/var/run/docker.sock` + `group_add` + `LAB44_IMAGE`), เช็กสิทธิ์ socket, ความเสี่ยง 2 แบบ (user hermes เห็น container ทั้งเครื่อง, สร้าง container root ที่ mount `/` ของเครื่อง Engine ได้), สคริปต์ `lab44\sandbox.py` เรียก tool `terminal` ด้วย backend docker เฉพาะในสคริปต์, เช็กว่า sandbox ถูกลบ, ถอดแผ่นใสและยืนยันว่า socket หายไป
- anatomy: `TERMINAL_ENV=docker` → `_get_env_config()` → `_build_docker_env()` → `DockerEnvironment` (`docker run -d ... sleep infinity` ผ่าน socket, sibling container) → `docker exec` ทุกคำสั่ง · ค่าความปลอดภัย cap-drop ALL + 5 caps, no-new-privileges, pids 2048, memory 5120 MB, cpu 1 · sandbox ไม่เห็น hermes-data/key/socket · กับดัก path: `-v /opt/data/...` ถูกแปลบนเครื่องของ Engine (skill 0 ตัว) · backend docker ข้ามด่าน approval (`_should_skip_container_guards()`) ยกเว้น `approvals.deny`
- docs ขัดกับโค้ด: `security.md` แสดง `--pids-limit 256` ใน `_BASE_SECURITY_ARGS` แต่โค้ดตั้ง 2048 ใน resource args · docs บอกว่า backend แยกข้ามด่านทั้งหมด แต่โค้ดยังบังคับ `approvals.deny` และไม่ข้ามเมื่อ mount path ของ host (บันทึกไว้ในบท ยึดโค้ด)
- ทดสอบจริงใน cloud กับ image v0.23.6 (ไม่เรียก Claude, socket ตั้งเป็น root:root 660 ให้เหมือน Docker Desktop) · คำศัพท์ 6 คำ · quiz 5 ข้อ · สรุปภาพเดียวจบแบบบท 27 · กล่องไฟล์มี "โค้ดนี้ทำอะไร (ฉบับย่อ)" · กล่อง 📋 มี "อ่านผลแบบง่าย (ทีละช่วง)" · ทุกกล่องมี "คำสั่งนี้ทำอะไร"
- บท 44 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-17): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้า, flow และ notes ของบท 44 และชี้ลิงก์ notes ไป main

## lesson-43: terminal backend แบบ local (2026-12-15)

issue #89 · PR #91 (ต่อจาก PR #90 ของบท 42 ให้ merge PR #90 ก่อน)

- หน้า `site/lessons/43-terminal-local.html` และ `notes/43-terminal-local.md` 11 กล่อง lab + 12 กล่อง GitHub: `findstr /n /b /l /i` หาหมวด `terminal:` (backend/cwd/timeout) ใน config.yaml, สคริปต์ที่ผู้เรียนเขียนเอง `lab43\local.py` (เรียก tool `terminal` ผ่าน `handle_function_call()` โดยไม่ผ่าน Claude: whoami/hostname/whoami/pwd, cd/export ข้ามคำสั่ง, env ไม่มี key, เขียนไฟล์ลง workspace), เทียบ hostname กับ `docker compose ps --format`, เปิดไฟล์ที่ terminal เขียนจากฝั่ง Windows ด้วย `type`
- anatomy: `terminal.backend: local` → `_ensure_terminal_env_bridged()` คัดเป็น `TERMINAL_*` → `_get_env_config()` → `_build_local_env()` → `LocalEnvironment.execute()` เปิด bash ตัวใหม่ทุกคำสั่ง แต่จำ cd/export ผ่าน snapshot และ cwd marker · `_filter_secret_env()` ลบ key ออกจาก env ของคำสั่ง · "local" ในบทเรียนนี้ = ข้างใน container (ความหมาย ก) ยังไม่ใช่ Docker backend (ความหมาย ข บท 44)
- docs/คอมเมนต์: config.yaml ที่ seed บอกว่า local รัน "directly on your machine" ซึ่งในบทเรียนนี้คือ container · path `tools/environments/local.py` ในเอกสารเก่าเป็น shim โค้ดจริงอยู่ `terminal_backends/local.py` (บันทึกไว้ในบท ยึดโค้ด)
- ทดสอบจริงใน cloud กับ image v0.23.6 (ไม่ต่อเน็ต ไม่เรียก Claude) ยกเว้นคำสั่ง Windows (`findstr` จำลองด้วย grep, `type`, `del`) · คำศัพท์ 5 คำ · quiz 5 ข้อ · สรุปภาพเดียวจบแบบบท 27 · ผลที่ควรเห็นแบบย่อยง่ายในกล่อง 📋 · ทุกกล่องมีบรรทัด "คำสั่งนี้ทำอะไร"
- กล่องไฟล์ `local.py` มี "โค้ดนี้ทำอะไร (ฉบับย่อ)" และกล่อง 📋 ทั้ง 4 กล่องมี "อ่านผลแบบง่าย (ทีละช่วง)" (ผู้เรียนขอ 2026-12-17)
- บท 43 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-17): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้า, flow และ notes ของบท 43 และชี้ลิงก์ notes ไป main

## lesson-42: tool call/result ใน loop (2026-12-15)

issue #88 · PR #90 (รวมการเอาป้าย Windows ของบท 41 ออกด้วย)

- หน้า `site/lessons/42-tool-calls.html` และ `notes/42-tool-calls.md` 12 กล่อง lab + 12 กล่อง GitHub: เปิด request dump ด้วย `compose.dump.yaml`, `hermes chat -q` ให้ Claude ใช้ terminal tool รัน `echo hello-from-tool`, สคริปต์ที่ผู้เรียนเขียนเอง `lab42\toolcall.py` (อ่าน dump 2 ไฟล์ + แถวใน state.db ของ tool round) และ `lab42\dispatch.py` (เรียก `handle_function_call()` ตรง ๆ และจำลองแผน `_plan_tool_batch_segments()`)
- anatomy: `_run_conversation_turn()` วนจน `stop_reason` เป็น `end_turn` · `tool_use` → `ToolCall` → `run_tool_round()` จดแถว assistant ลง state.db ก่อนรัน tool (persist before execute) → `handle_function_call()` → `registry.dispatch()` → ข้อความ `role: tool` → ตัวแปลงเปลี่ยนเป็นก้อน `tool_result` ใน `user` · 1 คำถามที่ใช้ tool 1 ครั้ง = 2 คำขอ
- docs ขัดกับโค้ด: `agent-loop.md:132-134` บอกว่า tool รันพร้อมกันเสมอ แต่โค้ดแบ่งช่วงตาม `_PARALLEL_SAFE_TOOLS` / `_NEVER_PARALLEL` · `max_turns` docs `:184` บอก 500, docstring `cli.py:1738` บอก 60, ค่าตั้งต้นในโค้ดไม่จำกัด แต่ config ที่ seed ตั้ง 500 (บันทึกไว้ในบท ยึดโค้ด)
- ทดสอบจริงใน cloud กับ image v0.23.6 โดยใช้ mock แทน Claude (ไม่ต่อเน็ต) ยกเว้นคำสั่ง Windows · คำศัพท์ 6 คำ · quiz 5 ข้อ · สรุปภาพเดียวจบแบบบท 27 · ผลที่ควรเห็นแบบย่อยง่ายในกล่อง 📋 · ทุกกล่องมีบรรทัด "คำสั่งนี้ทำอะไร"
- ผู้เรียนขอ (2026-12-17): กล่องไฟล์โค้ดมี "โค้ดนี้ทำอะไร (ฉบับย่อ)" สรุปเป็นข้อสั้น ๆ เหนือโค้ด (`.code-plain`) และกล่อง 📋 มี "อ่านผลแบบง่าย (ทีละช่วง)" ใต้สรุป 1 ประโยค (`.out-plain`) · check.mjs บังคับตั้งแต่บท 42 ขึ้นไป
- บท 42 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-17): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้า, flow และ notes ของบท 42 และชี้ลิงก์ notes ไป main

## lesson-41: toolsets (2026-12-15)

issue #83 · PR #85 (ต่อจาก PR #84 ของบท 40)

- หน้า `site/lessons/41-toolsets.html` และ `notes/41-toolsets.md` 15 กล่อง lab + 12 กล่อง GitHub: `findstr /n /b /l /i` หา `platform_toolsets` / `cli:` ใน config.yaml, `hermes tools list`, สำรอง config.yaml ด้วย `copy`, สคริปต์ที่ผู้เรียนเขียนเอง `lab41\resolve.py` (ไล่ตะแกรงด้วยโค้ดตัวจริง), `hermes tools disable web` แล้วดู config.yaml และ resolve.py อีกครั้ง, คืนไฟล์ด้วย `copy /y`
- anatomy: ตะแกรง 4 ชั้น registry 68 → `_get_platform_tools()` 17 กลุ่ม → `resolve_toolset()` 27 ชื่อ → check_fn 22 → Tool Search (ซ่อน 6 + สะพาน 3) 19 ตัว · `hermes chat -q` ตัด `clarify` = 18 ตรงกับคำขอจริงในบท 36 · `disable` บันทึกรายการกลุ่มแทน `[hermes-cli]` และเขียน config.yaml ใหม่ทั้งไฟล์ (`enable` คืนชุดเดิมไม่ได้ จึงสอนคืนจากไฟล์สำรอง)
- docs/คอมเมนต์: config.yaml ที่ seed แนะนำ `hermes chat --list-toolsets` ซึ่งไม่มีใน v0.23.6 และใช้ชื่อ tool เก่า (`todo`, `process`) · `tools-runtime.md:107-117` ไม่พูดถึง Tool Search (บันทึกไว้ในบท ยึดโค้ด)
- ทดสอบจริงใน cloud กับ image v0.23.6 (ไม่ต่อเน็ต ไม่เรียก Claude) ยกเว้นคำสั่ง Windows (`findstr`, `copy`, `code`) · คำศัพท์ 6 คำ · quiz 5 ข้อ · สรุปภาพเดียวจบแบบบท 27 (7 สถานี) · ผลที่ควรเห็นแบบย่อยง่ายในกล่อง 📋 ทั้ง 7 กล่อง
- บท 41 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-15): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้า, flow และ notes ของบท 41 และชี้ลิงก์ notes ไป main
- ทุกกล่องคำสั่งมีบรรทัด "คำสั่งนี้ทำอะไร" อธิบายสั้นภาษาง่ายใต้คำสั่ง (ผู้เรียนขอ 2026-12-15)

## lesson-40: tool registry และ schema (2026-12-15)

issue #82 · PR #84

- หน้า `site/lessons/40-tool-registry.html` และ `notes/40-tool-registry.md` 13 กล่อง lab + 12 กล่อง GitHub: `grep -n -A4 "^registry.register("` ในไฟล์ tool ของ container, นับไฟล์ที่ลงทะเบียน (38), สคริปต์ที่ผู้เรียนเขียนเอง `lab40\registry.py` (สมุด 68 tool, ToolEntry ของ terminal, check_fn 36 ผ่าน), `lab40\schema.py` (schema ของ todo_list 3 รูป: registry → OpenAI → `input_schema`), `lab40\mytool.py` (ลงทะเบียน tool ของตัวเองแล้ว dispatch 5 แบบ)
- anatomy: tool = schema (model เห็น) + handler (Hermes รัน) · ลงทะเบียนตอน import (`discover_builtin_tools()` → `registry.register()`) · `get_definitions()` คัดด้วย check_fn (จำ 30 วินาที) แล้วห่อรูป OpenAI · `convert_tools_to_anthropic()` เปลี่ยน `parameters` → `input_schema` · `dispatch()` เช็ก argument: tool ในตัวขาด required = ไม่เรียก, tool ภายนอกเช็กเฉพาะ schema ที่ปิดด้วย `additionalProperties: false`
- docs: `website/docs/developer-guide/tools-runtime.md:92` บอกว่า check_fn cache ต่อการเรียก แต่โค้ดจำข้ามการเรียก 30 วินาที (`tools/registry.py:208`) · docs `:107-117` ไม่พูดถึง schema sanitizer และ Tool Search (บันทึกไว้ในบท ยึดโค้ด)
- ทดสอบจริงใน cloud กับ image v0.23.6 (ไม่ต่อเน็ต ไม่เรียก Claude) ยกเว้นคำสั่ง Windows · คำศัพท์ 7 คำ · quiz 5 ข้อ · สรุปภาพเดียวจบแบบบท 27 (8 สถานี) · ผลที่ควรเห็นแบบย่อยง่ายในกล่อง 📋 ทั้ง 4 กล่อง
- บท 38-39 ไม่มีใน Timeline บทนี้ต่อจากบท 37 ได้เลย
- บท 40 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-15): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้า, flow และ notes ของบท 40
- ผู้เรียนขอ (2026-12-15): ทุกกล่องคำสั่งมีบรรทัด "คำสั่งนี้ทำอะไร" อธิบายสั้นภาษาง่ายใต้คำสั่ง (หน้าเว็บ `.plain` + notes) · check.mjs บังคับตั้งแต่บท 40 ขึ้นไป

## lesson-37: สรุป phase 3 — ข้างใน agent core 1 คำขอผ่านอะไรบ้าง (2026-12-14)

issue #79 · PR #81 (ต่อจาก PR #80 ของบท 36)

- หน้าสรุปแบบบท 27 `site/lessons/37-agent-core-journey.html` + `notes/37-agent-core-journey.md` · ไม่มีคำสั่งให้รัน ใช้ผลจริงจาก lab ของบท 24, 31-36
- ภาพเดียวจบ: แผนที่ 10 สถานีตามลำดับจริงในโค้ด (คุณ/hermes chat → ค่าตั้ง → provider → ประวัติ [gateway ทำทุก turn] → agent loop → prompt [ครั้งเดียวต่อ session] → ตัวย่อ → แปลง+ป้าย [ทุกครั้งที่เรียก] ⇄ Claude → state.db + log) ก้อนข้อมูลวิ่ง 13 ขั้น เส้นประบอกไฟล์ใน hermes-data ที่แต่ละสถานีอ่าน + การ์ดสถานีเทียบร้านอาหาร (บอกบทที่เรียนละเอียด)
- หัวใจของเรื่อง: ภาพชั้นของ "แฟ้ม 1 คำขอ" (tools → system 2 ก้อน → ข้อความ หัว/กลาง/ท้าย) พร้อมตำแหน่งป้าย cache และตารางเทียบ turn แรกกับ turn ถัดไปในห้องเดิม
- ตารางไฟล์บน D: ที่แต่ละสถานีอ่าน/เขียน · recap บท 30-36 · จำ 3 ข้อ · quiz 5 ข้อ · คำศัพท์ 3 คำ (agent core, การประกอบคำขอ, ส่วนต้นของคำขอ)
- ข้อสังเกตจากการตรวจ: การอ่านค่าตั้ง (`gateway/run_turn_runner.py:1401`), หา provider (`:1411`) และดึงประวัติ (`:1489`) เกิดใน gateway ทุก turn ก่อนเรียก agent loop (`:1497`) · system prompt สร้างเมื่อ agent ยังไม่มี (`agent/turn_context.py:1330`) · ตัวเลขในการ์ดมาจาก lab ต่างบทกัน จึงบอกที่มาไว้ในแต่ละการ์ด
- เลขบท: ไม่มีช่องว่างสำหรับบทสรุปใน Timeline จึงใช้บท 37 ต่อจากบท 36 (แบบเดียวกับบท 27 ต่อจากบท 26)

## lesson-36: context compression และ caching (2026-12-14)

issue #78 · PR #80 (ต่อจาก PR #76 ของบท 35)

- หน้า `site/lessons/36-compression.html` และ `notes/36-compression.md` 18 กล่อง lab + 12 กล่อง GitHub: `findstr` หาค่าตั้งหมวด compression ใน config.yaml, สคริปต์ที่ผู้เรียนเขียนเอง `lab36\budget.py` (คำนวณเส้นเริ่มย่อ/หาง/สรุปด้วย `ContextCompressor` ตัวจริง), `lab36\cache.py` (เรียก `apply_anthropic_cache_control()` กับบทสนทนาสมมติ), แผ่นใส `compose.dump.yaml` ของบท 32 + `hermes chat -q` (Claude 2 ครั้ง), `lab36\markers.py` (อ่านป้าย `cache_control` ใน dump + `session_model_usage` + บรรทัด `API call #`), `lab36\squeeze.py` (ย่อบทสนทนาปลอม 26 ข้อความด้วย `compress()` ตัวจริง, Claude 1 ครั้ง)
- anatomy: เส้นเริ่มย่อ = หน้าต่าง × threshold (หน้าต่าง < 512K ใช้ ≥ 0.75, พื้น 64,000, เพดาน 85%) · หัว `protect_first_n` + หาง lean 2.5% (10K-25K) · สรุปขึ้นต้น `[CONTEXT COMPACTION — REFERENCE ONLY]` · `in_place: true` ใช้ session เดิม ข้อความเก่า `compacted=1` · ป้าย cache ≤ 4: system[0] (ชั้น stable) + system[1] + 2 ข้อความท้าย · TTL auto: คนพิมพ์ 1h (เริ่ม 5m), งานอัตโนมัติ 5m
- docs: `context-compression-and-caching.md:803-812` ยังอธิบายแบบ system_and_3 แต่โค้ดและคำขอจริงเป็น system 2 + ข้อความ 2 · คอมเมนต์หัวหมวด compression ใน config.yaml ที่ seed ยังคำนวณหางแบบ legacy (20K สำหรับ 200K) ส่วนค่าตั้งต้นจริงคือ lean (10K) · docstring ของ `compress_context()` ยังพูดถึงการแยก session ซึ่งเกิดเฉพาะ `in_place: false` (บันทึกไว้ในบท ยึดโค้ด)
- ทดสอบจริงใน cloud กับ image v0.23.6 ด้วย key ปลอม (คำตอบ, สรุป และตัวเลข cache จาก mock server) ยกเว้นคำสั่ง Windows · คำศัพท์ 7 คำ · quiz 5 ข้อ · prompt NotebookLM `notes/notebooklm/36-compression-prompt.md` · สรุปภาพเดียวจบแบบบท 27 (8 สถานี)
- ผลที่ควรเห็นแบบย่อยง่าย (ผู้เรียนขอ 2026-12-15): กล่อง 📋 ทั้ง 6 กล่องมี "สรุปผลใน 1 ประโยค" + ตาราง "อ่านผลทีละส่วน" (ไฮไลต์เลขในผล → แปลว่าอะไร / ของคุณต้องเหมือนไหม / มาจากไหน) ย้ายคำอธิบายผลออกจาก "อธิบาย" มาไว้ในตารางนี้ · แก้จำนวนข้อความที่ถูกสรุปใน squeeze เป็น 13 (คำตอบข้อ 2 ถึงข้อ 8) · `check.mjs` บังคับรูปแบบนี้กับกล่อง 📋 ของบท 36 ขึ้นไป · `style.css` ตาราง `read-out`
- บท 36 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-15): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้า, flow และ notes ของบท 36 และชี้ลิงก์ notes ไป main

## lesson-35: การประกอบ prompt และ SOUL.md (2026-12-14)

issue #74 · PR #76 (ต่อจาก PR #75 ของบท 34)

- หน้า `site/lessons/35-prompt-soul.html` และ `notes/35-prompt-soul.md` 21 กล่อง lab + 12 กล่อง GitHub: `type D:\hermes-learn\hermes-data\SOUL.md`, `hermes prompt-size`, สคริปต์ที่ผู้เรียนเขียนเอง `lab35\prompt.py` (เรียก `build_system_prompt_parts()` ตัวจริง พิมพ์ขนาดและหัวข้อของแต่ละชั้น), แก้ SOUL.md เพิ่มบรรทัด `[soul-35]`, ไฟล์กติกา `workspace\lab35\AGENTS.md` และ `.hermes.md` รันด้วย `-w`, `hermes chat -q` (เรียก Claude 1 ครั้ง), `lab35\saved.py` อ่าน prompt จาก `state.db` แบบอ่านอย่างเดียว, คืน SOUL.md และลบ workspace\lab35
- anatomy: system prompt 3 ชั้น stable (SOUL.md หรือ `DEFAULT_AGENT_IDENTITY` + คำแนะนำ) / context (ไฟล์กติกาใน cwd ตัวแรกชนะ `.hermes.md` → `AGENTS.md` → `CLAUDE.md` → `.cursorrules`, สแกน injection) / volatile (skills, memory, model, เวลา, runtime env) · ประกอบครั้งเดียวต่อ session · เก็บใน `system_prompts` ด้วย hash และ resume ใช้สำเนาเดิม
- docs: `website/docs/developer-guide/prompt-assembly.md` ตรงกับโค้ดเรื่อง 3 ชั้น แต่ตาราง `:262` บอกว่า AGENTS.md หาเฉพาะ cwd (ขัดกับ `:293` ของ docs เอง) ขณะที่ docstring ในโค้ดบอก git root → cwd · docs `:38` และป้ายของ `hermes prompt-size` บอกว่า skills อยู่ชั้น stable แต่โค้ดวาง skills index ในชั้น volatile (`agent/system_prompt.py:821`) (บันทึกไว้ในบท ยึดโค้ด)
- อ้างอิง upstream: `agent/system_prompt.py:576`, `:751`, `:772`, `:838`, `agent/prompt_builder.py:84`, `:160`, `:1523`, `:1708`, `:1770`, `:1795-1796`, `hermes_cli/prompt_size.py:48`, `agent/runtime_cwd.py:112`, `agent/conversation_loop.py:822`, `:898`, `persistence/sqlite/_holder.py:277`, `docker/stage2-hook.sh:427`
- ทดสอบจริงใน cloud กับ image v0.23.6 ด้วย key ปลอม (ขั้นที่ 16 คำตอบจาก mock server) ยกเว้นคำสั่ง Windows (`type`, `code`, `rmdir`) · คำศัพท์ 5 คำ · quiz · `lessons.json`: บท 35 เป็น done (shell: cmd, container)
- prompt NotebookLM: `notes/notebooklm/35-prompt-soul-prompt.md`
- สรุปภาพเดียวจบแบบบท 27: แผนที่ 8 สถานี (SOUL.md → stable → ไฟล์กติกา → context + volatile → build_system_prompt → state.db → Claude) ก้อนข้อมูลวิ่ง 8 ขั้น + การ์ดสถานีเทียบแฟ้มบรีฟพนักงาน
- บท 34 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-14): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้า, flow และ notes ของบท 34 และชี้ลิงก์ notes ไป main
- บท 35 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-14): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้า, flow และ notes ของบท 35 และชี้ลิงก์ notes ไป main

## lesson-34: config.yaml และลำดับค่า (2026-12-14)

issue #73 · PR #75 (ต่อจาก PR #72 ของบท 33)

- หน้า `site/lessons/34-config-order.html` และ `notes/34-config-order.md` 21 กล่อง lab + 12 กล่อง GitHub: `hermes config get terminal.timeout`, `findstr /n /b /c:"  timeout:" ...\config.yaml`, `findstr /n "TERMINAL_TIMEOUT" ...\.env`, สคริปต์ที่ผู้เรียนเขียนเอง `lab34\layers.py` (อ่าน 4 ชั้นด้วยโค้ดตัวจริงแล้วบอกค่าที่ terminal tool ใช้), แผ่นใส `compose.order.yaml` (`TERMINAL_TIMEOUT: "111"`), comment key ใน config.yaml ด้วย VS Code, `hermes config set terminal.timeout 240` แล้ว findstr สองไฟล์, คืนค่าและถอดแผ่นใส
- anatomy: ค่าเดียวมี 5 ชั้น (flag, config.yaml, .env, environment ของ compose, `DEFAULT_CONFIG` + managed) · `load_config()` = DEFAULT_CONFIG ทาบ config.yaml (`hermes config get` ไม่ดู .env) · `load_hermes_dotenv()` ให้ .env ทับ environment (`override=True`) แล้วสะพาน `terminal.*` ทำสุดท้าย: key ที่เขียนใน config.yaml ทับ env, ไม่เขียน = env ชนะ · `.env` ที่ seed มี `TERMINAL_TIMEOUT=60` ไม่ตรงกับ config.yaml 180 · `config set terminal.*` เขียนสองไฟล์ และเขียน config.yaml ใหม่ทั้งไฟล์
- docs: `website/docs/user-guide/configuration.md:57-66` ตรงกับโค้ดสำหรับ terminal.* แต่ไม่พูดถึง environment ของ compose และชั้น managed
- อ้างอิง upstream: `hermes_cli/config.py:1345`, `:1441`, `:1728`, `:1866`, `:1902`, `:1948`, `:1994`, `:2058`, `:2136`, `:2150`, `:3142`, `:3244`, `:3264`, `:3361`, `hermes_cli/env_loader.py:966`, `:986`, `:993`, `:1063`, `:1127`, `hermes_cli/config_defaults.py:22`, `:302`, `tools/terminal_tool.py:889`, `:930`, `docker/stage2-hook.sh:425-426`, `.env.example:248`
- ทดสอบจริงใน cloud กับ image v0.23.6 (ไม่มีคำขอออกเน็ต) ยกเว้นคำสั่ง Windows (`findstr`, `code`) · คำศัพท์ 6 คำ · quiz 5 ข้อ · `lessons.json`: บท 34 เป็น done
- prompt NotebookLM: `notes/notebooklm/34-config-order-prompt.md`
- สรุปภาพเดียวจบแบบบท 27: แผนที่ 8 สถานี (ค่าตั้งต้น → compose env → .env ทับ → load_config → config.yaml → สะพาน terminal.* → terminal tool) ก้อนข้อมูลวิ่ง 9 ขั้น + การ์ดสถานีเทียบร้านอาหาร
- ทุกกล่องของบท 34 ยังไม่ได้ทดสอบบน Windows

## lesson-33: provider และ auth (2026-12-14)

issue #70 · PR #72 (ต่อจาก PR #71 ของบท 32)

- หน้า `site/lessons/33-provider-auth.html` และ `notes/33-provider-auth.md` 15 กล่อง lab + 12 กล่อง GitHub: `hermes config get model`, ดูชื่อตัวแปรใน `.env` ด้วย `grep -o` (ไม่โชว์ค่า), `hermes auth list`, `findstr /n "label source base_url request_count" ...\auth.json`, สคริปต์ที่ผู้เรียนเขียนเอง `lab33\provider.py` (เรียก `resolve_runtime_provider()` และ `_auth_style()` ตัวจริง, ปิด key ตรงกลาง) ด้วย `docker compose exec -T -u hermes`, ดู `request_count` เพิ่มหลังเลือก key และหลังถามจริง, `hermes chat --provider deepseek` (AuthError ไม่มีคำขอออกเน็ต)
- anatomy: สามคำถามก่อนส่งคำขอ (provider/base_url, api_mode, key/header) · บันได `resolve_runtime_provider()` → `_ladder_rungs()` เครื่องผู้เรียนหยุดที่ขั้น credential pool (แถว `env:ANTHROPIC_API_KEY` ที่ `_seed_from_env()` สร้าง) · `auth.json` ไม่มีค่า key ของแถวจาก env (`secret_fingerprint`) · `request_count` นับการเลือก ไม่ใช่ API call · API key (`sk-ant-api…`) → `x-api-key`, OAuth token (`sk-ant-oat…`) → `Authorization: Bearer` · ความเสี่ยงของ `base_url` / `ANTHROPIC_BASE_URL`
- docs: `website/docs/user-guide/features/credential-pools.md:157` (นับทุกการเลือก) ตรงกับโค้ด
- อ้างอิง upstream: `hermes_cli/runtime_provider.py:362`, `:409`, `:671`, `:814`, `:1091`, `:1131`, `:1268`, `:1335`, `hermes_cli/auth.py:175`, `:210`, `:1611`, `hermes_cli/env_loader.py:986`, `agent/credential_pool.py:2686`, `:2803`, `agent/credential_pool_selection.py:394`, `agent/anthropic_credentials.py:62`, `:703`, `agent/anthropic_adapter.py:429`, `:510`, `:530`, `:553`
- ทดสอบจริงใน cloud กับ image v0.23.6 ด้วย key ปลอม และ hermes-data ทดลองที่ไม่มี `ANTHROPIC_BASE_URL` (เหมือนเครื่องผู้เรียน) ยกเว้นคำสั่ง Windows (`findstr`, `code`) · คำศัพท์ 6 คำ · quiz 5 ข้อ · `lessons.json`: บท 33 เป็น done (shell: cmd, container)
- prompt NotebookLM: `notes/notebooklm/33-provider-auth-prompt.md`
- หัวข้อใหม่ "สรุปภาพเดียวจบ" แบบบท 27: แผนที่ 9 สถานี (config.yaml + .env → บันได provider → credential pool ⇄ auth.json → `_auth_style` → api.anthropic.com และทางตันเมื่อไม่มี key) ก้อนข้อมูลวิ่ง 9 ขั้น + การ์ดสถานีเทียบร้านอาหาร (เว็บ + notes)
- บท 32 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-14): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้า, flow และ notes ของบท 32 และชี้ลิงก์ notes ไป main
- บท 33 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-14): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้า, flow และ notes ของบท 33 และชี้ลิงก์ notes ไป main (ส่งไปกับ PR ของบทถัดไป)
- ทุกกล่องของบท 33 ยังไม่ได้ทดสอบบน Windows

## lesson-32: รูปแบบ message JSON (2026-12-14)

issue #69 · PR #71 (base = main หลัง PR #67, #68 merge แล้ว)

- หน้า `site/lessons/32-message-json.html` และ `notes/32-message-json.md` 20 กล่อง lab + 12 กล่อง GitHub: แผ่นใส `compose.dump.yaml` (`HERMES_DUMP_REQUESTS: "1"`) → `docker compose -f compose.yaml -f compose.dump.yaml up -d` → `printenv` → ถามคำถามที่ใช้ tool `terminal` (`date -u`) → `dir /b ...\sessions\request_dump_*` (2 ไฟล์ = 2 คำขอ) → สคริปต์ที่ผู้เรียนเขียนเอง `lab32\wire.py` (แบบที่ส่ง), `lab32\rows.py` (แบบที่เก็บใน state.db), `lab32\convert.py` (เรียก `convert_messages_to_anthropic()` ตัวจริง) ด้วย `docker compose exec -T -u hermes` → ถอดแผ่นใส + `%ERRORLEVEL%` → ลบไฟล์ dump
- anatomy: ภายในเก็บแบบ OpenAI (`role`, `content`, `tool_calls` ที่ `function.arguments` เป็นข้อความ JSON, role `tool`, `finish_reason` `stop`/`tool_calls`) · ที่ส่งเป็น Anthropic content blocks (`text`, `tool_use`, `tool_result` ใน message ของ user, `stop_reason` `end_turn`/`tool_use`) · แปลงขาไปที่ `convert_messages_to_anthropic()` ขากลับที่ `AnthropicTransport.normalize_response()`
- request dump ไม่ตรงสายจริง 3 จุด (เทียบ log ของ mock server): url ไม่มี `/v1`, header เขียน `Authorization: Bearer` (ของจริง `x-api-key`), ไม่มี `stream: true`
- docs ขัดกับโค้ด: `website/docs/reference/environment-variables.md:142` บอกว่า dump ลง log files แต่โค้ดเขียนที่ `sessions/` (`agent/agent_init.py:1051`) ถือโค้ด
- อ้างอิง upstream: `agent/turn_api_request.py:115`, `:186`, `:212-213`, `utils/env.py:20`, `agent/anthropic_adapter.py:718`, `:734`, `:747`, `agent/anthropic_message_convert.py:144`, `:398`, `:465`, `:481`, `:542`, `:761`, `agent/prompt_caching.py:503`, `agent/agent_runtime_helpers.py:1069`, `:1090`, `:1092`, `:1104`, `:1108`, `agent/agent_init.py:1051`, `agent/transports/anthropic.py:42-44`, `:71`, `agent/transports/types.py:62`, `agent/chat_completion_helpers.py:1583`, `:1611`, `agent/tool_dispatch_helpers.py:436`, `hermes_state.py:420`, `:461`, `persistence/sqlite/_schema_ddl.py:210`, `persistence/conversation/messages.py:638`
- ทดสอบจริงใน cloud กับ image v0.23.6 และ Anthropic API จำลอง (ไม่มี key จริง) ยกเว้นคำสั่ง Windows (`dir`, `del`, `code`, `%ERRORLEVEL%`) · คำศัพท์ 6 คำ · quiz 5 ข้อ · `lessons.json`: บท 32 เป็น done (shell: cmd, container) และเพิ่มบท 32-33 เข้า track "เรียนก่อน" ต่อจากบท 31
- prompt NotebookLM: `notes/notebooklm/32-message-json-prompt.md`
- หัวข้อใหม่ "สรุปภาพเดียวจบ" แบบบท 27 ใต้หัวบท: แผนที่ 9 สถานี (ก้อนข้อมูลวิ่ง 12 ขั้น + ปุ่ม เริ่มใหม่/ย้อน/เล่น/ถัดไป, รองรับ prefers-reduced-motion) และการ์ดสถานีเทียบ "โปรแกรมทำอะไร" กับ "ร้านอาหาร" · notes มีฉบับ markdown · `ul.chain` และ `p.answer` ใน `style.css` ใช้ได้นอกหน้าบท 27
- รวม PR ของบท 31 ที่ผ่านบน Windows (`claude/lesson31-windows-pass`): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 31 ออก
- ทุกกล่องของบท 32 ยังไม่ได้ทดสอบบน Windows

## lesson-31: เส้นทางจากคำสั่ง hermes ถึง agent loop (2026-12-14)

issue #66 · PR #68 (ต่อจาก PR #67 ของบท 30)

- หน้า `site/lessons/31-cli-to-loop.html` และ `notes/31-cli-to-loop.md` 27 กล่อง lab + 12 กล่อง GitHub: `command -v hermes`, `head` shim, `tail` launcher, `pgrep` gateway, `lab31\whereis.py`, ตัวจับ call stack (`lab31\trace\zz_trace_hook.py` + `zz_trace.pth`) ที่ใส่ด้วย `compose.trace.yaml` (`docker compose -f compose.yaml -f compose.trace.yaml config / up -d`), ถามหนึ่งคำถามด้วย `hermes chat -q`, อ่าน 7 ก้อนด้วย `findstr` และ `lab31\stacks.py`, `findstr prompt_turn` + `%ERRORLEVEL%`, ถอดตัวจับด้วย `docker compose up -d` และลบไฟล์ผล
- anatomy (ยืนยันด้วย call stack จริง): shim → launcher (bash) → `hermes_cli.main:main` → `cli.py:main` → `HermesCLI.chat` → `GatewayAgent.run_conversation` ส่ง `prompt.submit` ทาง websocket · gateway: `handle_ws` → `AuthorityConnection.submit` → `SessionAuthority.submit` / `_drain` → `GatewayRunner._handle_message` → `_handle_message_with_agent` (log `inbound message`, MainThread) → thread `hermes-gateway_1` → `run_classic_cli_turn` → `AIAgent.run_conversation` → `response ready` → `message.complete`
- แก้ข้อสังเกตบท 27: `tui_gateway/prompt_turn.py` เป็นทางเมื่อไม่มี session authority ไม่อยู่ใน stack จริง (docs `gateway-local-sessions.md:8-10` ตรงกับโค้ด)
- อ้างอิง upstream: `Dockerfile:541`, `docker/hermes-exec-shim.sh:87`, `scripts/build/launchers.py:87`, `pyproject.toml:607`, `hermes_cli/main.py:3206`, `:2844`, `:1473`, `cli.py:1691`, `hermes_cli/cli_chat_turn_mixin.py:210`, `hermes_cli/gateway_agent.py:5`, `:763`, `:794`, `hermes_cli/gateway_chat.py:246`, `hermes_cli/gateway_client.py:230`, `tui_gateway/ws.py:384`, `:406-408`, `gateway/session_controls.py:847`, `gateway/session_authority.py:737`, `:1413`, `gateway/run_inbound.py:1354`, `gateway/run_turn.py:171-172`, `gateway/session_cli_turn.py:232`, `gateway/turn_executor.py:133`, `agent/turn_facade.py:41`, `agent/conversation_loop.py:1820`, `gateway/run_turn_persistence.py:163-164`, `gateway/session_settlement_recovery.py:95`, `gateway/session_events.py:75`
- ทดสอบจริงใน cloud กับ image v0.23.6 และ Anthropic API จำลอง (ไม่มี key จริง) ยกเว้นคำสั่ง Windows (`findstr`, `del`, `code`, `%ERRORLEVEL%`) · คำศัพท์ 7 คำ · quiz 5 ข้อ · `lessons.json`: บท 31 เป็น done (shell: cmd, container)
- prompt NotebookLM: `notes/notebooklm/31-cli-to-loop-prompt.md`
- ทุกกล่องของบท 31 ยังไม่ได้ทดสอบบน Windows
- บท 31 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-14): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้าและ notes ของบท 31 (ส่งไปกับ PR ของบทถัดไป)
- บท 30 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-14, ขั้นที่ 12 แก้ `findstr /x` เป็น `/b` เพราะ `/x` ไม่เจอบรรทัดที่จบด้วย LF): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้าและ notes ของบท 30

## lesson-30: แผนที่โค้ดทั้ง repo (2026-12-14)

issue #65 · PR #67

- หน้า `site/lessons/30-code-map.html` และ `notes/30-code-map.md` 18 กล่อง lab + 12 กล่อง GitHub: ฝั่ง repo บทเรียน (`git submodule status`, `dir /b /ad`, `dir /b *.py`, `findstr` หา `[project.scripts]`, นับ `agent\*.py` ด้วย pipe, `git -C ... grep -n`, เปิด `AGENTS.md`) และฝั่ง container (`ls -d` เทียบโฟลเดอร์ที่มี/ไม่มีใน image, `findstr` ใน `.dockerignore`, `install-stamp.json`, สคริปต์ `lab30\codemap.py` ที่ผู้เรียนเขียนเองแล้วรันด้วย `exec -T ... python3 - <`, `grep -rn` ใน `/opt/hermes`)
- anatomy: ประตูเข้า 3 คำสั่งใน `pyproject.toml` · โฟลเดอร์หลัก (agent, hermes_cli, gateway, tui_gateway, tools, plugins, terminal_backends ...) และไฟล์ facade ระดับบนสุด (`run_agent.py`, `cli.py`) · image ไม่มี `tests/`, `website/`, `nix/` เพราะ `.dockerignore`
- docs ขัดกับโค้ด: `website/docs/developer-guide/architecture.md` ยังวาง backend ไว้ที่ `tools/environments/` แต่โค้ดย้ายไป `terminal_backends/` (ถือโค้ด; `tools/environments/` ที่เหลือใช้ทำอะไร ยังไม่ยืนยัน)
- อ้างอิง upstream: `pyproject.toml:606-609`, `hermes_cli/main.py:3206`, `cli.py:883`, `run_agent.py:216`, `AGENTS.md:74`, `:92`, `:148`, `website/docs/developer-guide/architecture.md:11`, `agent/conversation_loop.py:1820`, `agent/turn_facade.py:41`, `hermes_cli/gateway_agent.py:763`, `gateway/run.py:3161`, `tools/registry.py:531`, `hermes_constants.py:208`, `.dockerignore:111`, `:114`, `:131`, `Dockerfile:406`
- ทดสอบจริงใน cloud กับ image v0.23.6 (ยกเว้นคำสั่ง Windows: `dir`, `findstr`, `find`, `code`) · คำศัพท์ 6 คำ · quiz 4 ข้อ · `lessons.json`: บท 30 เป็น done (shell: cmd, container) และย้ายบท 30-31 เข้า track "เรียนก่อน" ก่อนบท 54 และ 71
- บท 27: ปิดคำถามค้างเรื่อง `inbound message` / `response ready` ด้วยผลจาก call stack จริงของบท 31 (สถานี 4 และ 9 ชี้ไปบท 31 และเพิ่มลิงก์ `tui_gateway/ws.py:408`, `gateway/run_turn.py:172`, `gateway/run_turn_persistence.py:164`, `gateway/session_settlement_recovery.py:108`)
- `style.css`: การ์ดตัวละครใน diagram ตัดคำยาว (path) ไม่ให้ล้นกรอบ (`overflow-wrap: anywhere`)
- prompt NotebookLM: `notes/notebooklm/30-code-map-prompt.md`
- ทุกกล่องของบท 30 ยังไม่ได้ทดสอบบน Windows

## lesson-27: สรุป phase 2 — 1 prompt เดินทางยังไงจนได้คำตอบ (2026-12-13)

issue #61 · PR #62

- หน้าสรุปแบบใหม่ (ผู้เรียนขอให้ต่างจากบทปกติและย่อยง่ายที่สุด) `site/lessons/27-prompt-journey.html` + `notes/27-prompt-journey.md`: ไม่มีกล่องคำสั่ง ไม่ใช้โครง diagram/6 ส่วน · hero คำตอบสั้น → **ภาพเดียวจบ** (แผนที่ SVG 9 สถานีในกรอบ Windows / Docker Desktop / container / hermes-data / อินเทอร์เน็ต ก้อนข้อมูลวิ่ง 10 ขั้น ปุ่ม เริ่มใหม่/ย้อน/เล่น/ถัดไป กดวงกลมเพื่อกระโดด) → การ์ด 9 สถานี (โปรแกรมทำอะไร คู่ 🍜 ร้านอาหาร + ของที่ถือในมือ + ลิงก์โค้ด) → วงวน tool (ถามธรรมดา vs ใช้ tool) → หลักฐานใน agent.log → phase 2 ทั้ง 7 บท → จำ 3 ข้อ → checklist + quiz 4 ข้อ
- คำเปรียบเทียบเดียวตลอดหน้า: ร้านอาหาร (ลูกค้า, ยาม=shim, พนักงานรับออเดอร์=`hermes chat`, ผู้จัดการ=gateway, เชฟ=agent loop, ที่ปรึกษาทางโทรศัพท์=Claude, ลูกมือ=tool, สมุดบัญชี=state.db, กล้องวงจรปิด=agent.log)
- `site.js`: `journey()` สำหรับ `.journey` (prefers-reduced-motion = ก้อนข้อมูลกระโดด ไม่วิ่ง) · `style.css`: ส่วน "หน้าสรุป phase แบบเรื่องเล่า" (`main.story`) ใช้ซ้ำกับสรุป phase ต่อไปได้ · check.mjs ไม่ต้องแก้ (หน้าไม่มี `data-step-flows` และไม่มีกล่องคำสั่ง)
- ข้อสังเกตจากการตรวจ: ในโค้ด `prompt.submit` วิ่ง `tui_gateway/prompt_turn.py` → `run_conversation()` และตอบกลับด้วย `message.complete` (`:1223`) ส่วนบรรทัด log `inbound message` / `response ready` ที่เห็นจริงในบท 24 มาจาก `gateway/run_turn.py:172` / `gateway/run_turn_persistence.py:164` ซึ่งเป็นทางของ messaging platform → **ยังไม่ยืนยัน**ว่า turn ของ `hermes chat` ผ่านโค้ดนั้นจุดไหน (notes บท 24 บรรทัด 50 ผูกสองจุดนี้ไว้ ยังไม่แก้)
- อ้างอิง upstream: `hermes_cli/_parser.py:239`, `docker/hermes-exec-shim.sh:3`, `:23`, `hermes_cli/gateway_chat.py:1`, `:246`, `hermes_cli/gateway_client.py:288`, `:334`, `hermes_cli/gateway_chat_view.py:355`, `tui_gateway/ws.py:656`, `:768`, `tui_gateway/methods_prompt.py:856`, `tui_gateway/prompt_turn.py:830`, `:1181`, `:1223`, `agent/conversation_loop.py:1762`, `:1800`, `:1820`, `agent/turn_context.py:1278`, `agent/system_prompt.py:838`, `agent/prompt_builder.py:1523`, `agent/anthropic_message_convert.py:761`, `agent/anthropic_adapter.py:718`, `agent/turn_usage.py:280`, `agent/tool_executor.py:1134`, `tools/terminal_tool.py:1394`, `agent/turn_finalizer.py:384`, `:767`, `agent/session_persistence.py:512`, `hermes_state.py:420`, `hermes_logging.py:3`
- คำศัพท์ 4 คำ (agent loop, system prompt, turn, websocket) · `lessons.json`: บท 27 เป็น done (ไม่มี shell)

## lesson-26: อัปเดต/ย้อนเวอร์ชัน image และ backup hermes-data (2026-12-11)

issue #58 · PR #60 (ต่อจาก PR #59 ของบท 25)

- หน้า `site/lessons/26-update-backup.html` และ `notes/26-update-backup.md` 52 กล่อง lab + 12 กล่อง GitHub: ของจริง: `--version`, `type .env`, `docker compose images`, `image-provenance.json`, `hermes update` ถูกปฏิเสธ, `hermes backup -o`, ตู้เซฟ `D:\hermes-learn\backups` (`copy`, `tar -tf | findstr /x`), `stop` → `robocopy /E` → `%ERRORLEVEL%` → `start` · project ทดลอง `lab26` (`hermes-trial`): `buildx imagetools inspect` หา digest, `.env` v1 (v0.23.5) → v2 (v0.23.6) → v3 (ย้อน), `pull`, `up -d`, `config-migrate` 54 → 56, `agent.max_turns 77` อยู่รอด, ย้อน image แล้วข้อมูลยัง 56, `gateway stop` → `import --force` → `restart` → 54, ลบ image เก่า, `system df`
- anatomy: `hermes update` ใน Docker ถูกปฏิเสธด้วย `_DOCKER_UPDATE_MESSAGE` (โค้ดอยู่ใน image) · `run_backup()` ข้าม `_EXCLUDED_DIRS` และคัดลอก SQLite ด้วย `_safe_copy_db()` · stage2 รัน `docker_config_migrate.py` ทุกบูต (เก็บ `pre-docker-migrate`) · `run_import()` ถูกปฏิเสธถ้า gateway ยังถือ /opt/data
- docs: `website/docs/user-guide/docker.md:814` (อัปเดตด้วย pull) ตรงกับโค้ด · คอร์สยังปักหมุด v0.23.6 ห้องทดลองใช้ v0.23.5 → v0.23.6 เท่านั้น
- อ้างอิง upstream: `hermes_cli/config.py:346`, `:376`, `hermes_cli/main.py:2138`, `hermes_cli/_startup_fast.py:211`, `Dockerfile:458`, `hermes_cli/backup.py:86`, `:164`, `:497`, `:641`, `:713`, `hermes_cli/backup_sqlite.py:158`, `hermes_cli/subcommands/backup.py:16`, `gateway/runtime_ownership.py:387`, `docker/stage2-hook.sh:641`, `scripts/docker_config_migrate.py:81`, `hermes_cli/config_defaults.py:2663`
- ทดสอบจริงใน cloud กับ image v0.23.5 และ v0.23.6 ยกเว้น `tar`, `robocopy` (คำสั่ง Windows) · คำศัพท์ 5 คำ · quiz 5 ข้อ · `lessons.json`: บท 26 เป็น done (shell: cmd)
- prompt NotebookLM: `notes/notebooklm/26-update-backup-prompt.md`
- ทุกกล่องของบท 26 ยังไม่ได้ทดสอบบน Windows
- ขั้นที่ 14 (robocopy) แก้ตามผลจริงบน Windows: `gateway.sock` (unix socket ที่ค้างหลัง stop) ทำให้ `ERROR 1920` แล้ว robocopy รอลองซ้ำไม่จบ → เพิ่ม `/XF *.sock /R:1 /W:1` และใส่ error นี้ในหัวข้อ "ถ้า error"
- บท 25 ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-11): เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้าและ notes ของบท 25

## lesson-25: dashboard ที่ 127.0.0.1:9119 และ auth gate (2026-12-11)

issue #57 · PR #59

- หน้า `site/lessons/25-dashboard.html` และ `notes/25-dashboard.md` 32 กล่อง lab + 12 กล่อง GitHub: เคาะ 9119 ก่อนเปิด (`curl.exe` (7)), `s6-svstat` ช่อง dashboard, compose.yaml v4 (`HERMES_DASHBOARD: "1"` + `ports: "127.0.0.1:9119:9119"` พร้อม diff จาก v3), `up -d`, อ่านคำปฏิเสธ `Refusing to bind dashboard to 0.0.0.0` + `down (exitcode 78)`, สุ่มรหัสด้วย `secrets.token_hex`, `hermes config set HERMES_DASHBOARD_BASIC_AUTH_USERNAME / _PASSWORD / _SECRET`, `restart`, `Dashboard binding ... Providers: basic`, curl 302 `/login` / 401 `no_cookie` / `/api/status`, login ในเบราว์เซอร์ (รหัสผิด + รหัสจริง), `dashboard-auth.log`, `netstat` + `docker compose port`
- anatomy: ช่อง s6 `dashboard` อ่าน `HERMES_DASHBOARD` และฟัง 0.0.0.0:9119 · `_configure_auth_gate()` ปิดทางทุก bind ที่ไม่ใช่ loopback ถ้าไม่มี provider จะโยน `DashboardAuthRefusal` → exit 78 → s6 จอดช่อง · provider `basic` อ่านจาก env, hash ด้วย scrypt, cookie 12 ชม./30 วัน เซ็นด้วย SECRET · audit log เป็น JSONL
- docs ขัดกับโค้ด: `website/docs/user-guide/docker.md:143` บอกว่าด่านทำงานเมื่อ bind ไม่ใช่ loopback **และ** มี provider แต่โค้ดปฏิเสธเลยถ้าไม่มี provider (ถือโค้ด) · ปิดข้อสังเกตบท 18 เรื่อง `--insecure` ไม่มีผล
- อ้างอิง upstream: `docker/s6-rc.d/dashboard/run:9`, `:28`, `:42`, `:53`, `docker/s6-rc.d/dashboard/finish:25`, `hermes_cli/main.py:2381`, `:2419`, `hermes_cli/main_dashboard.py:782`, `:792`, `gateway/restart.py:17`, `hermes_cli/web_server.py:889`, `:1002`, `:1058`, `:1060`, `hermes_cli/web_server_boundary.py:18`, `:137`, `plugins/dashboard_auth/basic/__init__.py:39`, `:60`, `:295`, `:334`, `:390`, `hermes_cli/dashboard_auth/routes.py:568`, `public_paths.py:9`, `audit.py:63`
- ทดสอบจริงใน cloud กับ image v0.23.6 (ไม่มี key จริง) · คำศัพท์ 7 คำ · quiz 5 ข้อ · `lessons.json`: บท 25 เป็น done (shell: cmd)
- prompt ทำคลิปสรุปด้วย NotebookLM (ผู้เรียนขอ) ทำเฉพาะแต่ละบท: `notes/notebooklm/22-setup-wizard-prompt.md`, `23-first-chat-prompt.md`, `24-read-logs-prompt.md`, `25-dashboard-prompt.md` (ต่อไปทุกบทมีไฟล์นี้)
- ทุกกล่องของบท 25 ยังไม่ได้ทดสอบบน Windows

## lesson-24: อ่าน log และระดับ debug (2026-12-10)

issue #54 · PR #56 (ต่อจาก PR #55 ของบท 23)

- หน้า `site/lessons/24-read-logs.html` และ `notes/24-read-logs.md` 36 กล่อง lab + 12 กล่อง GitHub: `dir logs`, `hermes logs list`, `-n 15`, `errors`, `gateway`, เทียบ `docker compose logs`, ตัวกรอง `--level` / `--session` / `--component` / `--since`, เปิด CMD หน้าต่างที่ 2 (`start "hermes-logs" cmd /k`) เฝ้า `hermes logs -f` ขณะถามแบบใช้ tool `terminal`, ดึงรอยด้วย `findstr`, peek v2 เห็นแถว role `tool`, `logging.level` DEBUG → restart → `find /c " DEBUG "` + คำขอ HTTP → คืน INFO, `ls -la /opt/data/logs`
- anatomy: `setup_logging()` เปิด agent.log (ตาม `logging.level`, 5 MB × 3), errors.log (WARNING, 2 MB × 2), gateway.log (เฉพาะ component gateway) ทุกไฟล์ผ่าน `RedactingFormatter` · รูปแบบบรรทัด `_LOG_FORMAT` + session tag · ค่าระดับอ่านตอนเริ่มเท่านั้น ต้อง restart
- รอยของ turn ที่ใช้ tool: `ws accepted` → `inbound message` → `conversation turn` → `API call #1` (tool_use) → `tool terminal completed` → `API call #2` → `Turn ended ... tool_turns=1` → `response ready` → `ws closed`
- คำเตือนความเป็นส่วนตัว: DEBUG จดบรรทัด `Request options` ที่มี system prompt และข้อความทั้งก้อน (ไม่พบ key ในไฟล์)
- อ้างอิง upstream: `hermes_logging.py:3`, `:107`, `:263`, `:330`, `:381`, `:427-429`, `:1057`, `hermes_cli/config_defaults.py:1974`, `agent/redact.py:1949`, `hermes_cli/subcommands/logs.py:9`, `hermes_cli/main.py:2486`, `hermes_cli/logs.py:35`, `:79`, `:157`, `:296`, `:330`, `tui_gateway/ws.py:656`, `:768`, `gateway/run_turn.py:172`, `tools/terminal_tool.py:1394`, `agent/tool_executor.py:1134`
- ทดสอบจริงใน cloud กับ image v0.23.6 + mock server (ไม่มี key จริง) · คำศัพท์ 8 คำ · quiz 5 ข้อ · `lessons.json`: บท 24 เป็น done (shell: cmd, container)
- ไฮไลต์ใน "ผลที่ควรเห็น" (ผู้เรียนขอ): ✋ ต้องทำ (เหลือง) และ 👀 สังเกต (ฟ้า) พร้อมเลขกำกับและคำอธิบายสั้นใต้กล่อง ใส่ทั้งบท 23 (19 กล่อง) และบท 24 (23 กล่อง) · CSS ใหม่ใน `site/assets/style.css` · notes .md แสดงเป็นรายการใต้ code block
- แผนที่ด้านบน (ผู้เรียนขอ): ทุกขั้นมีกล่อง "▶ ข้อมูลเข้า → ◀ ข้อมูลออก" ของจริงวางเหนือ payload (เช่น prompt ที่พิมพ์ → คำขอ `/v1/messages` → คำตอบ → แถวใน state.db) ใส่ทั้งบท 23 (12 ขั้น) และบท 24 (13 ขั้น) · `site.js` รองรับ field `io` ใน flow (ไม่บังคับ บทเก่าไม่กระทบ) · notes .md แสดงใต้แต่ละขั้น
- บท 23 ผ่านบน Windows: เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้าและ notes ของบท 23 (`TESTED` ใน generator)
- ทุกกล่องของบท 24 ยังไม่ได้ทดสอบบน Windows

## lesson-23: คุยกับ Hermes ครั้งแรก แล้วเทียบ state.db ก่อน-หลัง (2026-12-10)

issue #53 · PR #55

- หน้า `site/lessons/23-first-chat.html` และ `notes/23-first-chat.md` 32 กล่อง lab + 12 กล่อง GitHub: `chcp 65001`, `start`, `hermes status`, `dir state.db*` ก่อน/หลัง, สร้าง `lab23\peek_state.py` v1 → v2 เอง (อ่าน state.db แบบ `mode=ro` ผ่าน `python3 - <`), `sessions stats`, คุย `--oneshot`, `sessions list` / `--all`, `findstr` agent.log, `--resume latest`, `sessions export` → JSONL, `ls -la` ใน container, คุยแบบโต้ตอบ (`/exit`, คำถาม telemetry), `stop`
- หัวใจของบท: `hermes chat` เป็น client ของ gateway (`hermes_cli/gateway_chat.py:1` "never AIAgent") ขอ ticket ทาง `gateway.sock` แล้วต่อ websocket · agent loop (`AIAgent`, `run_conversation()`) อยู่ใน gateway · ความจำ = แถวใน state.db ที่ส่งไปใหม่ทุก turn (`history=N`)
- ตาราง state.db 4 ตัว (`sessions`, `messages`, `session_model_usage`, `system_prompts`, schema 34) + คำขอจริงที่ส่งไป `/v1/messages` (system 2 ก้อน, tools 18 ตัว, thinking adaptive)
- ทดสอบจริงใน cloud (Docker Engine 29.9.3, Compose v5.7.1, ext4) กับ image v0.23.6 โดยชี้ `ANTHROPIC_BASE_URL` ไปที่ mock server (ไม่มี key จริง): โครงข้อมูล, log, คำขอเป็นของจริง แต่ข้อความคำตอบและตัวเลข token เป็นของ mock
- อ้างอิง upstream: `hermes_cli/_parser.py:235`, `:239`, `:250`, `cli.py:848`, `hermes_cli/gateway_chat.py:164`, `:185`, `:246`, `:364`, `hermes_cli/gateway_client.py:260`, `:288`, `:334`, `tui_gateway/methods_prompt.py:856`, `run_agent.py:216`, `agent/conversation_loop.py:1820`, `hermes_state.py:312`, `:420`, `persistence/sqlite/_schema_ddl.py:87`, `hermes_cli/sessions_cmd.py:338`, `:415`, `:545`, `sqlite_support.py:423`
- คำศัพท์ 9 คำ (session, one-shot, client กับ gateway, model ไม่มีความจำ, token ของ model, stdin และ `<`, `mode=ro`, JSONL, code page) · quiz 5 ข้อ · `lessons.json`: บท 23 เป็น done (shell: cmd, container)
- ผ่านบน Windows แล้วทุกกล่อง (ผู้เรียนแจ้ง 2026-12-11) ป้ายถูกเอาออกใน PR #56

## lesson-22: setup wizard, API key และ .env สองไฟล์ (2026-12-09)

issue #51 · PR #52

- หน้า `site/lessons/22-setup-wizard.html` และ `notes/22-setup-wizard.md` 28 กล่อง lab + 12 กล่อง GitHub: `cd /d hermes-docker`, `ps -a` (เลข Exited จากบท 21), `start`, `ps`, `type container-boot.log` (`prior_exit`), `hermes status` ก่อน/หลัง, `type .env` ของ compose, `printenv HERMES_IMAGE` + `echo %ERRORLEVEL%` (= 1, .env ของ compose ไม่เข้า container), `printenv HERMES_TIMEZONE`, `hermes config env-path`, `find /c /v ""` นับบรรทัด `.env` ก่อน/หลัง (543 → 545), `findstr ... > nul && echo HAS KEY || echo NO KEY`, [เบราว์เซอร์] สร้าง key ที่ `platform.claude.com/settings/keys`, `hermes setup model` (Anthropic → API key → `claude-sonnet-5-5` → medium), `sh -c "grep -n ^ANTHROPIC ... | cut -d= -f1"` (ชื่อตัวแปรไม่เอาค่า), `hermes auth list`, `config get model.provider` / `model.default`, `dir backups\config` (`config.yaml.pre-setup.*`), `exec -e ANTHROPIC_API_KEY=from-docker-e ... auth list` (id เดิม = `.env` ชนะ), `findstr "Platform reconcile"` (watcher), `restart`, `findstr "Model context warmed"`, `stop`, `ps -a`
- provider: สอนได้ทุกแบบที่ใช้ API key (ผู้เรียนขอเพิ่ม) หัวข้อ 2.1 เทียบ 4 แบบที่รันจริง Anthropic / OpenRouter / OpenAI API / Google AI Studio (เมนู, ตัวแปรใน `.env`, `model.provider`, `model.base_url`, หน้าจอ wizard) + ตารางตัวแปรของเจ้าอื่น 18 เจ้าจาก `PROVIDER_REGISTRY` (`_REGISTRY_ROWS` `hermes_cli/auth.py:175` + plugin profiles `:256`) + แบบที่ไม่ใช้ key (ไม่สอนในบทนี้) + การเปลี่ยน provider ทีหลัง (key เก่าไม่ถูกลบ) · กล่อง 13, 14, 15, 16, 17 ใช้ได้ทุก provider (`findstr /r` หา `*_API_KEY=` และ `HF_TOKEN=`, `grep -E` เอาแต่ชื่อตัวแปร) · OpenRouter ขึ้น `Provider: custom` ใน `hermes status` เพราะมี `model.base_url` (`hermes_cli/status.py:82-91`) · ตัวอย่างหลักในกล่องยังเป็น Anthropic · ไม่มีไฟล์ให้สร้าง: ไฟล์ที่เปลี่ยน (`hermes-data\.env` +2 บรรทัด `ANTHROPIC_API_KEY` / `ANTHROPIC_TOKEN=`, `config.yaml` `model.provider` / `model.default` / ลบ `model.base_url`) ให้ wizard เขียน
- ทดสอบจริงใน cloud (Docker Engine 29.9.3, Compose v5.7.1, ext4) กับ image v0.23.6 ด้วย key ปลอม: เมนู provider (Anthropic อยู่ลำดับ 7), ตัวเลือก auth 1/2/3, รายชื่อ model ของ Anthropic, `✓ API key saved.`, `.env` คงสิทธิ์ 600, `config.yaml` 2,463 → 2,205 บรรทัด (`save_config()` เขียนใหม่ทั้งไฟล์), watcher restart `api_server` เองหลัง wizard, บูตหลัง stop `prior_exit=clean` และ `Exited (0)`
- **docs ขัดกับโค้ด:** docs `docker.md:553` เขียนว่า `-e` ทับ `.env` แต่ `env_loader.py:1063` โหลด `/opt/data/.env` แบบ override และ credential pool อ่าน `.env` ก่อน (`agent/credential_pool.py:2589`) ผลจริงคือ `.env` ชนะ
- อ้างอิง upstream: `hermes_cli/subcommands/setup.py:17`, `hermes_cli/setup.py:79`, `:379`, `:602`, `:612`, `:627`, `:683`, `:695`, `hermes_cli/main.py:1676`, `:1774`, `hermes_cli/model_setup_flows.py:820`, `:832`, `:839`, `:846`, `:882`, `:898`, `hermes_cli/config.py:467`, `:2254`, `:2424`, `:2551`, `:2611`, `:2629`, `:3142`, `hermes_cli/env_loader.py:966`, `:986`, `:1063`, `agent/credential_pool.py:2589`, `gateway/run.py:982`, `:1443`, `:1446`, `gateway/run_platform_reconcile.py:5`, `:210`, `:663`, `docker/hermes-exec-shim.sh:54`, `:71`, `Dockerfile:527`, `hermes_cli/config_backups.py:44`, `hermes_cli/container_boot.py:435`, docs `docker.md:553`, `:791`
- คำศัพท์ที่ควรรู้ (บังคับตั้งแต่บทนี้): provider, API key, setup wizard, TTY, override + ลิงก์กลับ 7 คำของบทก่อน · ตาราง data shape, quiz 5 ข้อ · `lessons.json`: บท 22 เป็น done (shell: cmd)
- หัวข้อ 2.2 ทางเลือก Anthropic ข้อ 1 Claude Pro/Max (OAuth, ผู้เรียนขอเพิ่ม): docs (`providers.md:140-141`, `:171-176`) เขียนว่า Pro ใช้ไม่ได้ แต่โค้ดไม่เช็กแพ็กเกจ (`agent/anthropic_credentials.py:786` เขียน "Claude Pro/Max") และผู้เรียนใช้ Pro ได้จริง จึงบันทึกเป็นจุดที่ docs ขัด · นโยบาย Anthropic · flow `_run_anthropic_oauth_flow()` `hermes_cli/main_provider_setup.py:793` (image ไม่มี `claude` จึงให้วาง token เอง `:841`) · สร้าง setup-token ด้วย `docker run --rm -it node:22-alpine npx -y @anthropic-ai/claude-code setup-token` (ยังไม่ได้ทดสอบทั้ง cloud และ Windows) · ทดสอบ cloud ด้วย token ปลอม: `.env` ได้ `ANTHROPIC_TOKEN=` + `ANTHROPIC_API_KEY=` ว่าง (`config.py:2619`), `Provider: Anthropic` · ลำดับ token ก่อน key (`agent/anthropic_credentials.py:709`), ส่งแบบ Bearer (`agent/anthropic_adapter.py:510`) · กล่องลงมือยังใช้ API key
- กล่องลงมือทางเลือก 15ก-15ค (ผู้เรียนขอให้สอน setup ข้อ 1): 15ก `docker run --rm -it node:22-slim npx -y @anthropic-ai/claude-code setup-token` (ยังไม่ได้ทดสอบทั้ง cloud และ Windows), 15ข wizard ตอบ `1` แล้ววาง token (cloud token ปลอม: `✓ Setup-token saved.`), 15ค `grep` เห็น `ANTHROPIC_TOKEN` + `ANTHROPIC_API_KEY` ว่าง · แต่ละกล่องมี diagram · ผู้เรียนรายงานว่าใช้ Pro ได้และนับรวมกับโควตา Claude Code
- กล่อง wizard เพิ่ม "ถ้า error": คำเตือน `install out of sync (pnpm ...)` ไม่ต้องแก้ (`hermes_cli/venv_sync.py:52`, เจอจริงบน Windows) และการยกเลิกเมื่อเผลอเลือกข้อ 1
- ทุกกล่องของบท 22 ยังไม่ได้ทดสอบบน Windows

## ไม่ผูก tag: คำศัพท์ที่ควรรู้ท้ายทุกบท (2026-12-08)

แก้หลายบท ไม่ใช่บทใหม่ จึงไม่ติด tag ใหม่ (snapshot `/v/NN/` เดิมไม่เปลี่ยน เวอร์ชันล่าสุดเห็นหัวข้อนี้ทุกบท)

- หัวข้อ "คำศัพท์ที่ควรรู้" ท้ายบท 00-21 ทั้งหน้าเว็บ `site/lessons/*.html` และ `notes/*.md`: 146 คำ แต่ละคำมีความหมายแบบภาษาง่าย + ภาพเปรียบเทียบในชีวิตประจำวัน คำเดียวอยู่บทเดียว (บทที่อธิบายจริงจังครั้งแรก) บทหลังที่ใช้คำเดิมมีบรรทัด "คำที่เคยอธิบายแล้ว" ลิงก์กลับบทต้นทาง
- หน้ารวมคำศัพท์ `site/glossary.html` (ค้นคำได้ ลิงก์ไปบทต้นทาง `#g-<id>`) ลิงก์จาก Timeline และจากหัวข้อคำศัพท์ทุกบท
- แหล่งเดียวของคำศัพท์คือ `site/data/glossary.json` · ตัวสร้าง `scripts/glossary.mjs` (รัน `docker compose run --rm glossary`) ใส่/อัปเดตบล็อกระหว่าง `<!-- glossary:start -->` กับ `<!-- glossary:end -->` และสร้างหน้ารวม
- `check.mjs`: ทุกคำต้องมี term / simple / analogy, id และชื่อคำไม่ซ้ำข้ามบท, seeAlso ต้องเป็นคำของบทก่อนหน้า, ไฟล์ที่สร้างต้องตรงกับ `glossary.json` และ **บท 22 ขึ้นไปต้องมีหัวข้อนี้อย่างน้อย 3 คำ ทั้งในหน้าเว็บและ notes**
- issue template, PR template และ README เพิ่มขั้นตอนเขียนคำศัพท์ของบทใหม่ · `compose.yaml` เพิ่ม service `glossary` (profile tools) ต่อท้ายไฟล์ บรรทัดเดิมไม่เลื่อน · ไม่แตะ `pages.yml`

## lesson-21: บูตครั้งแรก: ส่องไฟล์ใน hermes-data (2026-12-08)

issue #48 · PR #49

- หน้า `site/lessons/21-first-boot.html` และ `notes/21-first-boot.md` 30 กล่อง lab + 12 กล่อง GitHub: `cd /d hermes-docker`, `docker ps -a --filter name=hermes` (กันสอง gateway ใช้โฟลเดอร์เดียว), `dir /a /b hermes-data` ก่อน/หลัง, `compose config | findstr source:`, `up -d`, `ps`, `logs | findstr /l /i "[stage2]" ...`, `logs -f --tail 20`, `code hermes-data`, `type SOUL.md`, `exec cmp config.yaml cli-config.yaml.example && echo SAME`, `findstr` หัวข้อหลักของ config.yaml, เช็ก `API_SERVER_KEY` แบบ `> nul && echo` (ไม่พิมพ์ค่า), `type gateway_state.json` / `container-boot.log` / `gateway.log`, `dir *.db*` (WAL บน 9p), `dir gateway.sock*`, `exec ps --forest`, `exec hermes status`, `exec sh` + [Container] `ls -la /opt/data`, `stat`, `exit`, `restart` + เทียบ log บูตสอง, `stop`, `ps -a`
- ไม่มีไฟล์ให้สร้าง: ใช้ compose.yaml v3 + .env จากบท 20 · จบบทด้วย `docker compose stop` (บท 22 เริ่มด้วย `start`)
- ทดสอบจริงใน cloud (Docker Engine 29.9.3, Compose v5.7.1, ext4) กับ image v0.23.6: stage2 seed `.env` (543 บรรทัด + API_SERVER_KEY), `config.yaml` = `cli-config.yaml.example` ทั้งไฟล์, `SOUL.md`, skills 44 ตัว · reconcile seed `gateway_state.json` `migrated_from: legacy-container-cmd` · gateway เป็น user hermes ใต้ `s6-supervise gateway-default`, main program `sleep infinity` (คำถามค้างบท 18 เห็นของจริงแล้ว) · API server 127.0.0.1:8642 · `hermes status` = Providers none connected · บูตสอง: ไม่ chown, ไม่สร้าง key ใหม่, skills `0 new 44 unchanged`, `prior_exit=clean`
- ผลจริงจาก Windows (ก่อน merge, Compose v2.40.3-desktop.1) กล่อง 12-30: ไม่มี `-wal`/`-shm` บน 9p ตรงตามโค้ด, ได้ `gateway.sock` ตรง ๆ, 9p + `metadata` เก็บเจ้าของ hermes / สิทธิ์ 600 ได้ · **แก้ตามผลจริง:** เครื่องผู้เรียนต่อ catalog ได้ default plugins จึงติดตั้ง `hermes-mobile-app-connector` และเขียน `config.yaml` (`plugins.enabled`, `_default_plugins_installed` `default_plugins.py:51`, `:146`) ทำให้ `cmp` ไม่ตรง จึงเปลี่ยนกล่อง 12 เป็น `diff` + อธิบายสำเนา `backups\config\config.yaml.good.*` (`config.py:2157`) · เลขบรรทัดของกล่อง 13 เลื่อน 3 บรรทัด · `models_dev_cache.json` · `stop` ได้ `Exited (137)` (cloud 0) ยังไม่ยืนยันสาเหตุ · CMD แสดง ✓ เป็น `Γ£ô`
- อ้างอิง upstream: `docker/stage2-hook.sh:86`, `:228`, `:334-339`, `:350`, `:425-427`, `:500`, `:591`, `:678`, `:776`, `:799`, `hermes_cli/container_boot.py:89`, `:120`, `:175`, `:193`, `:435`, `:467`, `hermes_cli/gateway.py:4814`, `:4858`, `docker/main-wrapper.sh:97`, `gateway/status.py:40`, `:308`, `hermes_logging.py:335`, `:427-429`, `hermes_cli/venv_sync.py:66`, `gateway/control_socket.py:33-34`, `:41`, `:74`, `:262-276`, `sqlite_support.py:212`, `:262`, `:423-431`, `hermes_time.py:87`, `tools/skills_sync.py:38`, docs `docker.md:411`
- ตาราง "อะไรอยู่ใน hermes-data", ตารางบูต 1 vs บูต 2, data shape, quiz 5 ข้อ · `lessons.json`: บท 21 เป็น done
- ผู้เรียนรายงานว่ากล่อง 1-11 ผ่าน จึงเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 21 ออกทั้งหมด

## lesson-20: เขียน compose.yaml และ .env สำหรับ Hermes (2026-12-08)

issue #46 · PR #47

- หน้า `site/lessons/20-compose-hermes.html` และ `notes/20-compose-hermes.md` 28 กล่อง lab + 12 กล่อง GitHub: `cd /d hermes-docker`, `dir`, `docker ps -a --filter name=hermes`, `code compose.yaml` (v1/v2/v3 ผู้เรียนวางเอง), `code .env`, `code .gitignore`, `compose config` (v1/v2/v3 + ตอนไม่มี `.env` ตั้งใจให้ error), `ren .env env.bak` และคืน, `compose pull`, `images --digests`, `run --rm --entrypoint cat ... install-stamp.json` / `grep /opt/data /proc/self/mountinfo` / `ls -la /opt/data`, `echo > hermes-data\from-windows.txt` และ `del`, `set HERMES_DATA=...hermes-dta` + run แล้ว `dir D:\hermes-learn` เห็นโฟลเดอร์ใหม่ + `rmdir` + `set HERMES_DATA=`, `compose down`, `dir hermes-data`
- compose ตัวจริงของผู้เรียน (`D:\hermes-learn\hermes-docker`): project `hermes-learn` (ไม่ชน container `hermes` เดิม), service `hermes`, image `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8...` ผ่าน `.env` (`${HERMES_IMAGE:?}`), bind `${HERMES_DATA:?}:/opt/data`, `command: ["gateway", "run"]`, `restart: unless-stopped`, `HERMES_TIMEZONE: Asia/Bangkok`, log json-file 3×10m · ไม่มี `ports:` (ย้ายไปบท 25 เปลี่ยนจากแผนในบท 18) · ไม่ mount docker socket · ยังไม่บูต Hermes (บท 21)
- ทดสอบจริงใน cloud: `config` ทั้ง 3 เวอร์ชัน (path `D:\...` ยังเป็น bind ทั้งแบบสั้นและแบบยาว), error ของ `:?`, pull ด้วย digest, `install-stamp.json` commit `a6d60eda` / `0.23.6`, v3 บูตได้จริง (container Up, `HERMES_TIMEZONE`, LogConfig, RestartPolicy) แล้วลบทิ้ง
- คำถามค้างจากบท 18 (docs `docker.md:78`): ยืนยันด้วยโค้ด `hermes_cli/gateway.py:4814` `_maybe_redirect_run_to_s6_supervision()` และ `:4858` heartbeat `sleep infinity`
- อ้างอิง upstream: `Dockerfile:503`, `:557`, `:591`, `docker-compose.windows.yml:14-22`, `:24-38`, `docker/main-wrapper.sh:97`, `hermes_cli/gateway.py:4814`, `:4858`, `sqlite_support.py:212`, `:262`, `:285`, `:423-431`, `hermes_time.py:95`, `gateway/run.py:1938-1939`, docs `docker.md:22`, `:180`, `:387-394`, `:411`, `:543`
- **diagram ตั้งแต่บท 19:** `check.mjs` ไม่บังคับ `role` / `simple` / `analogy` ทุกขั้นย่อยแล้วสำหรับหน้าบท 19 ขึ้นไป (บังคับ `label` + `simple` หรือ `explain` และถ้ามี `analogy` ต้องมี `simple`) บท 18 ยังบังคับแบบเดิม · `site.js` แสดง `explain` ในกล่อง "ขั้นนี้" เมื่อขั้นนั้นไม่มี `simple` · บทนี้ใส่คำอธิบายภาษาง่าย/คำเปรียบเทียบเฉพาะขั้นที่ใหม่หรือยาก (การแทนค่า `.env`, `:?`, digest, 9p, `create_host_path`, bind สองฝั่ง)
- ตาราง data shape, quiz 5 ข้อ · `lessons.json`: บท 20 เป็น done
- ผลจริงจาก Windows (ก่อน merge, Docker Desktop + Compose v2.40.3-desktop.1): ขั้นที่ 13, 16-28 ผ่านและใส่ output จริงแล้ว (digest `0baca7f8` คู่กับ `latest`/`stable` เดิม, commit `a6d60eda`, `/opt/data` = `9p` `aname=drvfs`, ไฟล์ 20 byte `rwxrwxrwx` root) · **แก้ตามผลจริง:** `create_host_path: false` (ผ่านใน cloud Compose v5.7.1) ใช้ไม่ได้กับ Compose v2.40.3-desktop.1 (`config` เหลือ `bind: {}` และ Docker Desktop สร้าง `hermes-dta` ให้เงียบ ๆ) จึงเปลี่ยน v3 กลับเป็น bind แบบสั้น และเปลี่ยนขั้นที่ 22-26 เป็นการดูผลจริงนี้ + `rmdir` + ย้ำให้ดู `source:` ใน `config` ก่อนบูต · ผู้เรียนรายงานว่าทุกขั้นผ่าน จึงเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 20 ออกทั้งหมด

## lesson-18: อ่าน entrypoint, s6-overlay และ compose ของ hermes-agent (2026-12-08)

issue #43 · PR #44

- หน้า `site/lessons/18-read-entrypoint.html` และ `notes/18-read-entrypoint.md` 34 กล่อง lab + 12 กล่อง GitHub: `mkdir` / `cd /d` `hermes-docker\lab18`, `code compose.yaml` (v1/v2/v3 ผู้เรียนวางเอง), `compose config`, `run --rm boot id` / `--version` / `--user 1000` (ตั้งใจให้ error), `up -d`, `logs`, `exec ps -eo`, `exec sh` + [Container] `ls /etc/cont-init.d`, `cat 01-hermes-setup`, `ls .../user/contents.d`, `s6-svstat` main-hermes / dashboard, `ls -la /opt/data`, `exit`, dashboard ใต้ s6 + `pkill` แล้ว s6 เริ่มใหม่, `init: true` fallback, `down -v`, `findstr /c:"/init"`, `code --diff` compose 2 ไฟล์, `code stage2-hook.sh`
- **กติกาใหม่ (ตั้งแต่บท 18):** ผู้เรียนสร้างไฟล์เองใน VS Code (ไม่มีไฟล์สำเร็จรูปใน repo) กล่องไฟล์มีโค้ดเต็ม + ปุ่ม copy ทั้งไฟล์ + ตารางอธิบายทีละบรรทัด, การแก้ไฟล์มีโค้ดเต็ม + diff + คำอธิบายความต่าง + กล่องตรวจ (`docker compose config`) · diagram การไหลของข้อมูลรายขั้นวางใต้**ทุก**กล่องคำสั่ง (46 อัน, payload จริง) ใน `site/flows/18-read-entrypoint.json` (`flows.bNN`)
- เว็บ: `site.js` รองรับ `data-key` (flow ย่อยในไฟล์เดียว, cache JSON), กล่องไฟล์ `.file`, `pre.diff` · `check.mjs` บังคับ: หน้าที่มี `<main data-step-flows>` ทุกกล่องคำสั่งต้องตามด้วย diagram, flow รายขั้นต้องมี payload, กล่องไฟล์ต้องมี path
- ทดสอบจริงใน cloud กับ `nousresearch/hermes-agent:v0.23.6`: log การบูต (preinit → cont-init 01/015/02 → s6-rc → main program), ต้นไม้ process (PID 1 `s6-svscan`, CMD เป็น hermes), `hermes --version` = `v0.23.6 · upstream a6d60eda`, `--user 1000` ถูกปฏิเสธสองด่าน exit 1, dashboard pid 146 → 253 หลัง `pkill`, `init: true` → PID 1 `docker-init` ไม่มี s6, dashboard ของ `docker-compose.windows.yml` (`--host 0.0.0.0 --insecure`) exit 78
- จุดที่ docs/คอมเมนต์ขัดกับโค้ด: `docker-compose.yml:18-20` (ENTRYPOINT ตกรุ่น เทียบ `Dockerfile:591`), `docker-compose.windows.yml:38` (`--insecure` ไม่มีผลแล้ว `web_server.py:1039-1047`), docs `docker.md:78` ยังไม่ยืนยัน
- อ้างอิง upstream: `Dockerfile:65-70`, `:136-163`, `:175`, `:415`, `:426-429`, `:468`, `:478-483`, `:591-592`, `docker/entrypoint-dispatch.sh:17`, `:22-26`, `:29-33`, `docker/main-wrapper.sh:23-28`, `:31`, `:40-59`, `:79-97`, `docker/stage2-hook.sh:24`, `:49-74`, `:104-172`, `:228-255`, `:350-364`, `:412-510`, `:630-643`, `:775-778`, `docker/s6-rc.d/*`, `docker/cont-init.d/*`, compose 2 ไฟล์, docs `docker.md:445`, `:519`, `:532`, `:752-762`, `:786`, `:807`
- ตาราง data shape, quiz 5 ข้อ · `lessons.json`: บท 18 เป็น done
- แผนหลักสูตร: เพิ่ม Phase 7 "พื้นฐานสำหรับออกแบบระบบ" บท 70-74 (Gateway anatomy, จุดต่อขยาย, Hermes คุยกับภายนอก, Memory/state, Security/multi-user) ใน `lessons.json` และ Timeline
- ทุกกล่องของบท 18 ยังไม่ได้ทดสอบบน Windows ตอน merge · PR นี้รวมการเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 17 ออกด้วย
- ผลจริงจาก Windows (หลัง merge): ผู้เรียนรันครบ 46 กล่องผ่านทั้งหมด จึงเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 18 ออก · snapshot `/v/18/` เป็นเวอร์ชันก่อนแก้ป้าย
- หลัง merge: diagram รายขั้นเปลี่ยนเป็น "การไหลของการทำงานของโปรแกรม" แบบ static (ไม่มี dropdown): เก็บแผนที่ component เดิม (ก้อนข้อมูลวิ่ง + ปุ่มเล่น) พร้อม payload จริงของขั้นปัจจุบันเปิดไว้ตลอด แล้วต่อด้วยแถวตัวละครพร้อมบทบาทในคำเปรียบเทียบ (ร้านอาหาร = Docker, ไปรษณีย์ = GitHub), sequence diagram ใครเรียกใคร (ขนาดจริง ตัดบรรทัดชื่อยาว ไม่ล้นกล่อง), ทุกขั้นย่อยมีคำอธิบายภาษาง่าย + คำเปรียบเทียบ + payload จริงเปิดไว้ตลอด · ใช้กับทุก diagram ในหน้าที่มี `<main data-step-flows>` · flows JSON เพิ่ม `role`, `simple`, `analogy` · `check.mjs` บังคับ `section.step-flow-wrap` (ห้าม `<details>`) และ field ใหม่ · notes ข้อ 7 ของทุกขั้นมีขั้นย่อยพร้อมคำเปรียบเทียบ

## lesson-17: อ่าน Dockerfile ของ hermes-agent ทีละ stage (2026-12-04)

issue #41 · PR #42

- หน้า `site/lessons/17-read-dockerfile.html` และ `notes/17-read-dockerfile.md` 23 กล่อง: `cd /d`, `gh pr checkout 42`, `cd labs\17-multistage`, `type Dockerfile`, `compose build`, `images lesson17-app`, `compose run --rm app` (+ ทับ CMD), `history lesson17-app`, `image inspect --format` Config, `down --rmi local`, `cd ..\..`, `findstr /n /b` `FROM` / `COPY --from` / `USER WORKDIR VOLUME ENTRYPOINT CMD` / `ENV` ใน Dockerfile ของ upstream, `code`, `images nousresearch/hermes-agent`, `RepoDigests`, `history | findstr "MB GB"`, Config ของ Hermes, `run --rm --pull never --entrypoint cat ... install-stamp.json`, `--entrypoint id ... hermes`
- ไฟล์ทดลองใหม่ `labs/17-multistage/`: `Dockerfile` (stage `builder` สร้างไฟล์ 20 MB + `message.txt`, stage `final` บน `alpine:3.24.4` มี `LABEL`, `adduser -u 10000`, `WORKDIR`, `COPY --from=builder`, `ENV`, `USER`, `VOLUME`, `ENTRYPOINT ["cat"]`, `CMD`), `compose.yaml` (project `lesson17` service `app` `build: .`)
- ตารางคำสั่ง Dockerfile → layer / Config, multi-stage, build cache, แผนภาพ 7 stage ของ Hermes, ตาราง layer ใหญ่ (1.47GB `:215`, 865MB `:79`, 629MB `:303`, 204MB `:406`, ...)
- ทดสอบจริงใน cloud กับ `nousresearch/hermes-agent:v0.23.6`: history 63 แถว / 39 layer, Config (`root`, `/opt/hermes`, dispatch, `cmd=null`, `/opt/data`), Env 13 ตัว, `install-stamp.json` commit `a6d60eda`, `id hermes` = 10000 · lab image 13MB (ไม่มีไฟล์ของ builder)
- data-flow `site/flows/17-read-dockerfile.json` ผลจริงจาก cloud
- อ้างอิง upstream: `Dockerfile:1-4`, `:8`, `:47`, `:79`, `:107`, `:133`, `:141`, `:178`, `:181`, `:215`, `:232`, `:237`, `:296`, `:303`, `:313`, `:319`, `:342`, `:349`, `:363`, `:365`, `:381-383`, `:386-388`, `:406`, `:415`, `:440-455`, `:503`, `:541`, `:556-557`, `:591-592`, `.dockerignore`, docs `docker.md:885`
- ตาราง data shape, quiz 5 ข้อ · `lessons.json`: บท 17 เป็น done
- ทุกกล่องของบท 17 ยังไม่ได้ทดสอบบน Windows ตอน merge · PR นี้รวมการเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 16 ออกด้วย
- ผลจริงจาก Windows (หลัง merge, ใน PR ของบท 18): ผู้เรียนรันครบ 23 กล่องผ่านทั้งหมด จึงเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 17 ออก · เพิ่ม error `open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.` (Docker Desktop ยังไม่เปิด → เปิดแล้วรอ Engine running, เช็ก `docker version` ต้องเห็นทั้ง Client และ Server) ใน "ถ้า error" ของกล่อง `docker compose build` (ขั้นที่ 5) ตามที่เจอจริง · snapshot `/v/17/` เป็นเวอร์ชันก่อนแก้ป้าย

## lesson-16: ดูแลพื้นที่: docker system df และลบของแบบปลอดภัย (2026-12-04)

issue #39 · PR #40

- หน้า `site/lessons/16-disk-cleanup.html` และ `notes/16-disk-cleanup.md` 34 กล่อง: `cd /d`, `gh pr checkout 40`, `cd labs\16-disk`, `type compose.yaml`, `docker system df` (ก่อน/หลังสร้าง/หลังลบ), `dir` ขนาด `docker_data.vhdx` (ก่อน/หลัง), ดูอย่างเดียวว่า prune จะลบอะไร (`ps -a --filter status=exited --filter status=created`, `volume ls --filter dangling=true`, `images --filter dangling=true`), `up -d --build`, `logs fat`, `system df -v | findstr lesson16`, `ps -a -s --filter label=lesson=16`, `rmi` / `volume rm` ของที่ใช้อยู่ (ตั้งใจให้ error), `set VERSION=v2` + build ใหม่, `images --filter label=lesson=16 --filter dangling=true`, `tag` + `rmi` (`Untagged`), `down -v --rmi local --dry-run`, `compose ps -a`, `down -v --rmi local`, เช็กด้วย filter label, [Docker Desktop UI] Settings → Docker Engine (`builder.gc`), `cd ..\..`, `findstr` `docker rm -f hermes` ใน docs
- ไฟล์ทดลองใหม่ `labs/16-disk/`: `Dockerfile` (alpine + layer 40 MB, `LABEL lesson="16"`, `ARG VERSION`), `compose.yaml` (project `lesson16` service `fat` build เอง, เขียน 30 MB ลงชั้นเขียนได้ และ 20 MB ลง volume `lesson16_data`, label `lesson=16` ทั้ง container และ volume)
- ตารางอ่าน system df (ACTIVE, RECLAIMABLE ≠ ขยะ, SHARED/UNIQUE, DISK USAGE/CONTENT SIZE), กฎลบปลอดภัย 5 ข้อ, ตารางคำสั่งอันตราย (prune ทุกตัว, `compose down -v` ของ project อื่น, Purge data) **อธิบายอย่างเดียว ไม่มีกล่องให้รัน**, vhdx ไม่หดเอง, build cache GC 20GB
- ทดสอบจริงใน cloud กับ `nousresearch/hermes-agent:v0.23.6`: image 4.67GB / ดาวน์โหลด 1.16GB, container `705kB (virtual 3.52GB)`, bind mount ไม่ถูกนับ, ลืม mount `/opt/data` → anonymous volume ค้างเป็น dangling หลัง `docker rm`
- data-flow `site/flows/16-disk-cleanup.json` ผลจริงจาก cloud (Docker Engine 29.9.3, Compose v5.7.1, containerd image store)
- อ้างอิง upstream: `Dockerfile:503`, `:557`, docs `docker.md:14`, `:303`, `:313`, `:538`, `:678`, `:814-836` · ข้อควรระวัง: docs ใช้ `docker rm -f hermes` ซึ่งชนกับ container `hermes` เดิมบนเครื่องผู้เรียน
- ตาราง data shape (name, LABEL, labels, VERSION, scratch.bin, keep.bin, system df, SHARED/UNIQUE SIZE, docker_data.vhdx, builder.gc), quiz 5 ข้อ · `lessons.json`: บท 16 เป็น done
- ทุกกล่องของบท 16 ยังไม่ได้ทดสอบบน Windows ตอน merge · PR นี้รวมการเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 15 ออกด้วย
- ผลจริงจาก Windows (หลัง merge, ใน PR ของบท 17): ผู้เรียนรันครบ 34 กล่องผ่านทั้งหมด จึงเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 16 ออก · snapshot `/v/16/` เป็นเวอร์ชันก่อนแก้ป้าย

## lesson-15: docker compose exec และ docker inspect (2026-12-04)

issue #37 · PR #38

- หน้า `site/lessons/15-exec-inspect.html` และ `notes/15-exec-inspect.md` 32 กล่อง: `cd /d`, `gh pr checkout 38`, `cd labs\15-exec`, `type compose.yaml`, `up -d`, `exec app sh` + [Container] `id`, `whoami`, `ps`, `pwd`, `echo $APP_MODE`, `touch /root/x` (ตั้งใจให้ error), `exit` · [CMD] `exec app id`, `exec -u root`, `exec -w /`, `exec -e GREETING=hi ... printenv`, `docker inspect > %TEMP%\lesson15-inspect.json`, `code`, `--format` ของ `State` / `Config` / image config / `Labels`, `stop`, `exec` ใส่ container ที่หยุด (ตั้งใจให้ error), inspect `ExitCode`, `run --rm app id`, `down`, `del`, `cd ..\..`, `findstr` `USER`/`WORKDIR`/`ENTRYPOINT` ใน Dockerfile และบรรทัด shim ใน `docker/hermes-exec-shim.sh`
- ไฟล์ทดลองใหม่ `labs/15-exec/compose.yaml`: project `lesson15` service `app` บน `alpine:3.24.4` รันเป็น `user: "10000:10000"`, `working_dir: /tmp`, `APP_MODE: lab`
- ตาราง exec / run / inspect, การเข้า-ออก container, โครง JSON ของ inspect, image config + compose = container config
- ทดสอบจริงใน cloud กับ `nousresearch/hermes-agent:v0.23.6`: `Config.User` = `root`, exec ได้ `uid=0(root)`, `-u hermes` ได้ UID 10000, PID 1 = `s6-svscan`, `hermes` บน PATH = shim `/opt/hermes/bin/hermes`, `hermes` เขียน `/opt/hermes` ไม่ได้, ไฟล์ใน `/opt/hermes/docker` ตรงกับ upstream
- data-flow `site/flows/15-exec-inspect.json` ผลจริงจาก cloud (Docker Engine 29.9.3, Compose v5.7.1)
- อ้างอิง upstream: `Dockerfile:181`, `:415`, `:416-418`, `:527`, `:541`, `:557`, `:591-592`, `docker/entrypoint-dispatch.sh:17-26`, `docker/main-wrapper.sh:31`, `:40-58`, `:79-80`, `docker/hermes-exec-shim.sh:43`, `:54-56`, `:59-63`, `:71`, `:85-87`, docs `docker.md:49-53`, `:398-400`, `:406`, `:769`, `:789-796`
- ตาราง data shape (user, working_dir, State, Config, Labels, image Config, %TEMP% JSON, Hermes Config.User, HERMES_DOCKER_EXEC_AS_ROOT), quiz 5 ข้อ · `lessons.json`: บท 15 เป็น done
- ทุกกล่องของบท 15 ยังไม่ได้ทดสอบบน Windows ตอน merge · PR นี้รวมการเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 14 ออกด้วย
- ผลจริงจาก Windows (หลัง merge, ใน PR ของบท 16): ผู้เรียนรันครบ 32 กล่องผ่านทั้งหมด จึงเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 15 ออก · snapshot `/v/15/` เป็นเวอร์ชันก่อนแก้ป้าย

## lesson-14: port และ network: localhost ของใคร (2026-12-04)

issue #35 · PR #36

- หน้า `site/lessons/14-port-network.html` และ `notes/14-port-network.md` 28 กล่อง: `cd /d`, `gh pr checkout 36`, `cd labs\14-network`, `type compose.yaml`, `up -d`, `ps` (คอลัมน์ PORTS), `curl http://127.0.0.1:8714`, [เบราว์เซอร์] `http://127.0.0.1:8714`, `curl http://127.0.0.1:8715` (ตั้งใจให้ error), `exec closed wget http://127.0.0.1`, `exec closed netstat -tln`, `exec client wget http://open` / `http://closed` / `http://127.0.0.1:8714`, `exec client nslookup open`, `docker network inspect lesson14_default --format`, `exec client wget http://host.docker.internal:8714`, `logs open`, `netstat -ano | findstr :8714`, `tasklist /fi`, `docker run ... -p 127.0.0.1:8714:80` (port ชน), `set OPEN_PORT=8724`, `up -d` (`Recreated`), `down`, `set OPEN_PORT=`, `cd ..\..`, `findstr` port 9119 ใน `docker-compose.windows.yml` และ `dash_` ใน `docker/s6-rc.d/dashboard/run`
- ไฟล์ทดลองใหม่ `labs/14-network/`: `compose.yaml` (project `lesson14` service `open` ฟัง `0.0.0.0:80` publish `127.0.0.1:${OPEN_PORT:-8714}`, `closed` ฟัง `127.0.0.1:80` publish `127.0.0.1:${CLOSED_PORT:-8715}`, `client` ไม่มี `ports:` · ทุก service บน `alpine:3.24.4`, `open`/`closed` ใช้ `nc -lk`), `reply.sh` (ตอบ HTTP ง่าย ๆ และพิมพ์ request ลง log)
- ตาราง localhost หลายตัว (Windows / container / `0.0.0.0` / ชื่อ service / `host.docker.internal`), การอ่าน `ports:`, สองเงื่อนไขของการเปิดจาก Windows, bridge network และ DNS `127.0.0.11`, ตาราง port ของ Hermes (dashboard 9119, API server 8642, ไม่มี `EXPOSE`, `network_mode: host` ของ Linux)
- data-flow `site/flows/14-port-network.json` ผลจริงจาก cloud (Docker Engine 29.9.3, Compose v5.7.1) รวม `NetworkSettings.Ports`, `netstat -tln` ใน container และ `ExposedPorts` = `null` ของ `nousresearch/hermes-agent:v0.23.6`
- อ้างอิง upstream: `docker-compose.windows.yml:5-6`, `:35`, `:36-38`, `docker-compose.yml:14-17`, `:35`, `:41-44`, `:67`, `:75-76`, `docker/s6-rc.d/dashboard/run:28-29`, `:31-33`, `:52-54`, `hermes_cli/subcommands/dashboard.py:17-19`, `gateway/platforms/api_server.py:170-171`, `:175-185`, `docker/stage2-hook.sh:437`, docs `docker.md:71-75`, `:115`, `:141`, `:194`, `:996`, `:1055`
- จุดที่ docs ขัดกับโค้ด: `docker.md:71-75` ให้ `-p 8642:8642` แต่ API server ฟัง `127.0.0.1` เป็นค่าเริ่มต้น (`api_server.py:170`) ต้องตั้ง `API_SERVER_HOST=0.0.0.0` ด้วย (อ่านจากโค้ด ยังไม่ได้รัน gateway จริง)
- ตาราง data shape (ports, OPEN_PORT, BIND, NetworkSettings.Ports, lesson14_default, 127.0.0.11, HERMES_DASHBOARD_HOST/_PORT, API_SERVER_HOST/_PORT), quiz 5 ข้อ · `lessons.json`: บท 14 เป็น done
- ทุกกล่องของบท 14 ยังไม่ได้ทดสอบบน Windows ตอน merge
- ผลจริงจาก Windows (หลัง merge, ใน PR ของบท 15): ผู้เรียนรันครบ 28 กล่องผ่านทั้งหมด จึงเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 14 ออก ข้อความ port ชน (กล่อง 21) ตรงกับ cloud ทุกคำ · snapshot `/v/14/` เป็นเวอร์ชันก่อนแก้ป้าย

## lesson-13: volume กับ bind mount (2026-12-04)

issue #32 · PR #33

- หน้า `site/lessons/13-volume-bind.html` และ `notes/13-volume-bind.md` 28 กล่อง: `cd /d`, `gh pr checkout 33`, `cd labs\13-volume`, `type compose.yaml`, `up -d`, `docker volume ls --filter name=lesson13`, `exec box sh` + [Container] `echo > /data/note.txt`, `echo > /shared/note.txt`, `grep` mountinfo, `chown 10000:10000`, `ls -ln`, `sh /lab/perf.sh`, `echo >> /lab/perf.sh` (ตั้งใจให้ error `:ro`), `exit` · [CMD] `type shared\note.txt`, `echo from-windows>>`, `exec box cat -A`, `logs --tail 4 box`, `docker volume inspect`, `down`, `volume ls`, `up -d`, `exec box cat /data/note.txt`, `down -v`, `del shared\note.txt`, `cd ..\..`, `findstr /n /c:"VOLUME"` ใน Dockerfile ของ upstream
- ไฟล์ทดลองใหม่ `labs/13-volume/`: `compose.yaml` (project `lesson13` service `box` บน `alpine:3.24.4`, named volume `notes:/data`, bind mount `./shared:/shared`, ไฟล์เดียว `./perf.sh:/lab/perf.sh:ro`, `inotifyd` พิมพ์ event), `perf.sh` (เขียน 1000 ไฟล์จับเวลา), `shared/.gitignore`
- ตารางที่เก็บ 3 แบบ (ชั้นเขียนได้ / named volume / bind mount), path สองฝั่ง, anonymous volume จาก `VOLUME`, ตาราง 9p (drvfs) เทียบ ext4: ความเร็ว, เจ้าของไฟล์, inotify, SQLite WAL, CRLF, ดิสก์ C: กับ D: และการตัดสินใจใช้ bind mount `hermes-data`
- data-flow `site/flows/13-volume-bind.json` ผลจริงจาก cloud (Docker Engine 29.9.3, Compose v5.7.1, bind mount เป็น ext4) รวมทดสอบ anonymous volume จาก `VOLUME [ "/opt/data" ]`
- อ้างอิง upstream: `Dockerfile:503`, `:557`, `docker/main-wrapper.sh:65`, `docker-compose.windows.yml:17-18`, `:30-31`, `docker-compose.yml:36-37`, `docker/stage2-hook.sh:175-252`, `:219-220`, `:228-232`, `:244-245`, `sqlite_support.py:205-212`, `:262-282`, `:285-289`, `hermes_cli/config.py:173-178`, docs `docker.md:14`, `:367-383`, `:387`, `:394`, `:519`, `:678`
- ตาราง data shape (lesson13_notes, /data/note.txt, ./shared, /shared/note.txt, ./perf.sh, Mounts[], mountinfo, HERMES_HOME, VOLUME), quiz 5 ข้อ · `lessons.json`: บท 13 เป็น done
- ทุกกล่องของบท 13 ยังไม่ได้ทดสอบบน Windows (รอผล: fstype, chown บน 9p, เวลา perf, inotify, CRLF) ตอน merge
- ผลจริงจาก Windows (หลัง merge, PR ติดตาม): ผู้เรียนรันครบ 28 กล่องและรายงานว่าผ่านทั้งหมด จึงเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 13 ออก ค่าละเอียดของกล่อง 10, 12, 13, 18, 19 ยังไม่ได้แปะ · snapshot `/v/13/` เป็นเวอร์ชันก่อนแก้ป้าย

## lesson-12: environment และ .env ของ compose (2026-12-04)

issue #29 · PR #30

- หน้า `site/lessons/12-compose-env.html` และ `notes/12-compose-env.md` 22 กล่อง: `cd /d`, `gh pr checkout 30`, `cd labs\12-env`, `dir`, `type compose.yaml`, `docker compose config` (ตั้งใจให้ error `required variable`), `copy .env.example .env`, `config`, `up -d`, `logs show`, `set GREETING=hello-from-cmd`, `echo %GREETING%`, `restart show`, `logs show | findstr GREETING` (ยังค่าเดิม), `up -d` (`Recreated`), `logs | findstr` (`hello-from-cmd`), `set GREETING=`, `down`, `del .env`, `cd ..\..`, `findstr /n /c:"ENV HERMES_HOME"` ใน Dockerfile ของ upstream, `findstr /n /c:"OPENROUTER_API_KEY="` ใน `.env.example` ของ upstream
- ไฟล์ทดลองใหม่ `labs/12-env/`: `compose.yaml` (project `lesson12` service `show` บน `alpine:3.24.4` พิมพ์ env ที่ได้รับ, `${ALPINE_TAG:-3.24.4}`, `${GREETING:-...}`, `${FAKE_API_KEY:?...}`, `env_file: app.env`), `.env.example` (ค่าปลอม `xxx-not-a-real-key`), `app.env` (`COLOR=red` แพ้ `environment:`)
- ตาราง env 3 ที่ (① `.env` ของ compose แทนค่า, ② `environment:`/`env_file:` เข้า container, ③ `/opt/data/.env` ที่ Hermes อ่านเอง), ลำดับ CMD > `.env` > default, `environment:` > `env_file:`, แก้ env ต้อง `up -d` ไม่ใช่ `restart`
- data-flow `site/flows/12-compose-env.json` ผลจริงจาก cloud (Docker Engine 29.9.3, Compose v5.7.1) รวม `Config.Env` และการทดสอบ `load_hermes_dotenv()` ใน image `nousresearch/hermes-agent:v0.23.6`: `/opt/data/.env` ชนะค่าจาก `-e`
- อ้างอิง upstream: `Dockerfile:503`, `hermes_constants.py:257-266`, `hermes_cli/main.py:550`, `gateway/run.py:1453`, `hermes_cli/env_loader.py:637-644`, `:966`, `:986-995`, `:1010`, `:1041`, `:1063`, `docker/stage2-hook.sh:425`, `:456`, `docker-compose.windows.yml:18`, `docker-compose.yml:39-40`, docs `docker.md:274`, `:300`, `:543`, `:553`
- จุดที่ docs ขัดกับโค้ด: `docker.md:553` บอกว่า `-e` ชนะ `.env` แต่โค้ดและการทดสอบจริงบอกว่า `/opt/data/.env` ชนะ
- ตาราง data shape (ALPINE_TAG, GREETING, FAKE_API_KEY, COLOR, APP_MODE, Config.Env, HERMES_HOME, /opt/data/.env), quiz 5 ข้อ · `lessons.json`: บท 12 เป็น done (anatomy docker + config)
- กล่อง 4-22 ยังไม่ได้ทดสอบบน Windows ตอน merge
- ผลจริงจาก Windows (หลัง merge, PR ติดตาม): ผู้เรียนรันครบ 22 กล่องผ่านทั้งหมด จึงเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 12 ออก · snapshot `/v/12/` จะเป็นเวอร์ชันก่อนแก้ป้าย ถ้าติด tag ที่ merge commit ของ PR #30

## lesson-11: compose เบื้องต้น (2026-12-04)

issue #26 · PR #27

- หน้า `site/lessons/11-compose-basics.html` และ `notes/11-compose-basics.md` 18 กล่อง: `cd /d`, `gh pr checkout 27`, `cd labs\11-compose`, `type compose.yaml`, `docker compose pull`, `up -d`, `ps`, `up -d` ซ้ำ (`Running`), `logs -f ticker`, `restart ticker`, `ps` (CREATED เดิม STATUS ใหม่), `logs ticker | findstr "boot SIGTERM"` (`boot #2`), `down`, `ps -a`, `up -d`, `logs | findstr` (`boot #1` hostname ใหม่), `down`, `cd ..\..`
- ไฟล์ทดลองใหม่ `labs/11-compose/compose.yaml`: project `lesson11` service `ticker` บน `alpine:3.24.4` พิมพ์ `boot #N` (นับจาก `/boots.txt` ในชั้นเขียนได้) แล้ว `tick` ทุก 2 วินาที, `trap` SIGTERM ให้ restart/down เสร็จทันที, ไม่มี `restart:` policy · ทุกอย่างชื่อขึ้นต้นด้วย `lesson11` ไม่แตะ container อื่นในเครื่อง
- ตารางคำสั่ง 6 ตัวว่าแต่ละตัวเปลี่ยน image / container / network อย่างไร, restart (ตัวเดิม) กับ down + up (ตัวใหม่), คำสั่ง `restart` กับค่า `restart:` ในไฟล์
- data-flow `site/flows/11-compose-basics.json` จาก config → pull → up (label `com.docker.compose.*`, `config-hash`) → logs → restart (Id/Created เดิม StartedAt ใหม่) → down → up ใหม่ → อัปเดต Hermes · ผลจริงจาก cloud (Docker Engine 29.9.3, Compose v5.7.1)
- อ้างอิง upstream: `docker-compose.windows.yml:10`, `:13`, `:15`, `:16`, `:28-29`, docs `docker.md:78`, `:300`, `:343-344`, `:538`, `:588`, `:809`, `:816`, `:835-836`
- ตาราง data shape (name, image, command, NAME, SERVICE, CREATED/STATUS, บรรทัด log, `/boots.txt`, label project / config-hash, network), quiz 4 ข้อ · `lessons.json`: บท 11 เป็น done
- ทุกกล่องของบท 11 ยังไม่ได้ทดสอบบน Windows ยกเว้น `cd`, `git switch / pull / submodule update / log`, `gh pr checkout` และ `docker compose up -d / down` ของเว็บที่ผ่านในบท 08-10
- ผลจริงจาก Windows (หลัง merge, PR ติดตาม): ผู้เรียนรันครบ 18 กล่อง + ขั้นตอน GitHub ท้ายบท ผ่านทั้งหมด (รวม `findstr`, `gh release create lesson-11`, `gh workflow run pages.yml`) จึงเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 11 ออก · snapshot `/v/11/` ยังเป็นเวอร์ชันก่อนแก้ป้าย

## lesson-10: image กับ container (2026-12-04)

issue #24 · PR #25

- บทแรกของ Phase 1 · หน้า `site/lessons/10-image-container.html` และ `notes/10-image-container.md` 15 กล่อง: `docker images`, `docker pull alpine:3.24.4`, `docker image history`, `docker ps -a`, `docker run --name lesson10-a ... touch`, `docker ps -a -s`, `docker diff`, `docker run --rm ... ls`, `docker run -it --rm ... sh` + [Container] `hostname` / `cat /etc/alpine-release` / `exit`, `docker image rm` (ตั้งใจให้ `conflict`), `docker rm`, `docker images`
- ใช้ `alpine:3.24.4` (ดาวน์โหลด ~4 MB) เพื่อไม่เปลือง C: · layer แรกใช้ร่วมกับ `node:22-alpine` (`sha256:75f1d965...`) จึงขึ้น `Already exists`
- ตารางเทียบ image / container, tag กับ digest (ID ของ image = 12 ตัวแรกของ digest ที่ compose บท 09 ล็อก)
- data-flow `site/flows/10-image-container.json` จาก pull → image (layer, `Config.Cmd`) → container (ชั้นเขียนได้, `Exited (0)`, `docker diff`) → container ใหม่ไม่เห็นไฟล์ → `rm` → เหตุผลที่ Hermes เก็บข้อมูลที่ `/opt/data` · ผลจริงจาก cloud (Docker Engine 29.9.3, containerd image store)
- อ้างอิง upstream: `docker-compose.windows.yml:14`, `:25` (image เดียว สอง container), `:15`, `:26`, docs `docker.md:14` (stateless), `:22` (pin ด้วย digest), `Dockerfile:47`, `:579-582`, `:591-592`, `terminal_backends/docker.py` `_image_available_locally()` `:996-1008`, `_run_command()` `:1018-1033`, `_docker_run()` `:1039`, `reap_orphan_containers()` `:187-192`, `:214`
- ตาราง data shape (IMAGE, ID, DISK USAGE / CONTENT SIZE, EXTRA `U`, Digest, RootFS.Layers, Config.Cmd, NAMES, STATUS, SIZE, diff, hostname), quiz 4 ข้อ · `lessons.json`: บท 10 เป็น done (shell cmd + container)
- ผลจริงจาก Windows: `docker images` หัวตารางแบบใหม่เหมือน cloud + บรรทัด `i Info → U In Use`, `node:22-alpine` แถวเดียว ID `1314fb30ec37` (= digest ที่ compose ล็อก, cloud เป็น `node@sha256:...`), `docker pull alpine:3.24.4` Digest ตรงกับ cloud แต่ไม่แสดง `Already exists`, `docker ps -a -s` ของ `lesson10-a` = `Exited (0)` / `4.1kB (virtual 9.11MB)` ตรงกับ cloud · เพิ่มคำอธิบาย `Exited (137)` และเปลี่ยน quiz ข้อ 3 เป็นเรื่อง ID = digest · กล่อง 7-15 ยังไม่ได้ทดสอบบน Windows

## lesson-09: รันเว็บบทเรียนผ่าน Docker และ workflow PR ท้ายบท (2026-12-03)

issue #22 · PR #23

- หน้า `site/lessons/09-run-site.html` และ `notes/09-run-site.md` 16 กล่อง: `cd /d`, `git switch main`, `git pull`, `docker compose version`, `type compose.yaml`, `docker compose config`, `gh pr checkout 23`, `docker compose up -d`, `docker compose ps`, [เบราว์เซอร์] `http://127.0.0.1:8080/`, `docker compose logs -f web`, `docker compose run --rm check`, `docker compose run --rm build`, `dir dist`, (port ชน) `set WEB_PORT=8081` + `up -d`
- ขั้นตอน GitHub ท้ายบทแบบดูเว็บเปลี่ยนตาม branch: `git switch main` (บท 09 เป็น 404 โดยไม่ restart), `gh pr checks / merge`, `git pull`, `git submodule update --init`, `gh release create lesson-09`, `git fetch --tags`, `git switch --detach lesson-08` (ดูเว็บเก่าในเครื่อง), `git switch main`, `docker compose down`, `gh workflow run pages.yml`
- `compose.yaml`: port เป็น `127.0.0.1:${WEB_PORT:-8080}:8080` เปลี่ยน port ฝั่ง Windows ได้โดยไม่แก้ไฟล์ · `serve.mjs` บอก WEB_PORT ในข้อความเริ่มต้น
- data-flow `site/flows/09-run-site.json` จาก CMD → compose → engine → container → bind mount และ request จากเบราว์เซอร์ → port → `resolveRequest()` → ไฟล์บน D: · ผลจริงจาก cloud: `compose config`, `up -d`, `ps`, `inspect` (Ports, Mounts), log, 404 → 200 หลังสลับ branch, port ชน (`address already in use`), `Read-only file system`, Chromium โหลด Timeline 6 ไฟล์ 200
- อ้างอิง upstream: `docker-compose.windows.yml:5-6`, `:18`, `:37`, `docker-compose.yml:14-17`, `:73-74`
- ตาราง data shape (name, volumes, ports, WEB_PORT, profiles, PORTS, log, config.js, dist), quiz 4 ข้อ · `lessons.json`: บท 09 เป็น done
- บท 08: ผู้เรียนยืนยันว่า `gh pr checkout`, `git pull`, `git fetch --tags`, `git switch --detach` ผ่านบน Windows เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของ 4 กล่องนั้นออก
- ผลจริงจาก Windows: `docker compose config` ได้ `source: D:\hermes-learn\hermes-anatomy` (+ `create_host_path: true`), `ps` = `Up 7 seconds` / `127.0.0.1:8080->8080/tcp`, เปิดเว็บและหน้าบท 09 ได้, `check` ผ่าน 11 หน้า · กล่องอื่น (logs, build, WEB_PORT, ขั้น GitHub หลัง merge) ยังไม่ได้ทดสอบบน Windows

## lesson-08: git clone --recurse-submodules และ submodule คืออะไร (2026-12-03)

issue #20 · PR #21

- หน้า `site/lessons/08-clone.html` และ `notes/08-clone.md` 14 กล่อง: `cd /d D:\hermes-learn`, `dir`, `git clone --recurse-submodules`, `cd hermes-anatomy`, `git status`, `git log --oneline -5`, `git submodule status`, `type .gitmodules`, `git ls-tree HEAD upstream/hermes-agent`, `type upstream\hermes-agent\.git`, `git -C upstream\hermes-agent status`, `ls-files --eol`, `git submodule update --init`, `code .`
- ขั้นตอน GitHub ท้ายบทเปลี่ยนเป็นแบบอยู่ใน repo (ไม่ต้อง `-R`): `gh pr list / view / checkout / checks / merge`, `git switch main`, `git pull`, `git submodule update --init`, `gh release create lesson-08`, `git fetch --tags`, `git tag`, `git switch --detach lesson-07`, `gh workflow run pages.yml`
- data-flow `site/flows/08-clone.json` จาก GitHub สองที่ ถึง `.git\modules`, ไฟล์ `gitdir:` และ (บท 20) `install-stamp.json` ใน image · ผลจริงจาก cloud: output ของ clone (905,846 object, 1.50 GiB), ขนาด ~1.9 GB, `ls-tree` `160000`, detached HEAD, `w/lf`
- เช็กใน cloud: path ยาวสุดใน upstream 154 + prefix 53 = 207 (< 260), ไม่มีชื่อไฟล์ต้องห้ามของ Windows, ไม่มีชื่อซ้ำต่างตัวพิมพ์, ไม่มี symlink
- อ้างอิง upstream: `hermes_cli/_early_recovery.py:220` (gitlink `160000`), `hermes_cli/update_lock.py:111-115` (`_git_common_dir`), `.gitattributes:7-13`, `.dockerignore:1-4`, `Dockerfile:432-438` (`install-stamp.json`), `hermes_cli/version_info.py`
- ตาราง data shape (`.gitmodules` path/url, gitlink, prefix ของ `submodule status`, ไฟล์ `.git`, HEAD, commit ใน install-stamp), quiz 4 ข้อ · `lessons.json`: บท 08 เป็น done
- `site.js`: `getJSON()` ใช้ `fetch(..., { cache: "no-cache" })` Timeline จึงไม่ค้างที่ `lessons.json` เก่าหลัง deploy (ผู้เรียนเจอในบท 07)
- ผลจริงจาก Windows: clone ผ่าน (repo แม่ 266 object, submodule 905,846 object 1.50 GiB, path แสดงเป็น `D:/hermes-learn/...`), `git submodule status` = ` a6d60eda... (v0.23.6)`, `HEAD detached at a6d60eda2a`, `Dockerfile` และ `docker/entrypoint.sh` เป็น `w/lf` · กล่องอื่นยังไม่ได้ทดสอบบน Windows

## lesson-07: ตั้งค่า Docker Desktop และ container แรก (2026-12-03)

issue #18 · PR #19

- เครื่องผู้เรียนมี Docker Desktop แล้ว บทนี้จึงเป็น: เช็กเวอร์ชัน, ย้าย disk image, `hello-world` และส่อง container · ขั้นติดตั้งด้วย winget เขียนไว้สำหรับเครื่องใหม่
- หน้า `site/lessons/07-docker-desktop.html` และ `notes/07-docker-desktop.md` 9 กล่อง: `docker version`, (เครื่องใหม่) `winget install -e --id Docker.DockerDesktop`, อัปเดต + WSL 2 engine (UI), `dir /s` ดู `.vhdx` ก่อน/หลัง, (ทางเลือก) ย้าย Disk image location (UI), `docker run --rm hello-world`, `/proc/version` ใน container, fstype ของ bind mount จาก `D:` ใน `/proc/self/mountinfo`
- แนะนำ Docker Desktop ≥ 4.98.0 ก่อนย้าย (release notes: 4.92.0 แก้ย้ายข้ามไดรฟ์ล้มบน Windows, 4.98.0 แก้ copy นานเกิน 5 นาทีล้ม) · บันทึกจุดที่ docs ของ Docker ขัดกันเรื่อง Disk image location บน WSL 2
- data-flow `site/flows/07-docker-desktop.json` จาก client ใน CMD ถึง engine, registry, ไฟล์ `.vhdx` และ bind mount · ผลจริงจาก cloud: `hello-world`, `/proc/version`, mountinfo (`ext4`)
- อ้างอิง upstream: `terminal_backends/docker.py:281-300` (`find_docker`), `:44-48`, `hermes_cli/web_routers/tools.py:72`, `:76`, `hermes_platform/host/runtime.py:17-26` (`is_wsl`), `sqlite_support.py:205-212` (`_CROSS_VM_FSTYPES`), `:262-282` (`_mountinfo_fstype`), `:285-289` (`_detect_cross_vm_fs`), `docker-compose.windows.yml:2-5`, `:17-18`, docs `docker.md:387` (docs บอก 9p / drvfs แต่ชุดในโค้ดไม่มี `drvfs`)
- ตาราง data shape (เวอร์ชัน, context, Disk image location, `docker_data.vhdx`, `ext4.vhdx`, `/proc/version`, fstype), quiz 4 ข้อ · `lessons.json`: บท 07 เป็น done
- ผลจริงจาก Windows: Docker Desktop 4.55.0 (213807) / Engine 29.1.3 / context `desktop-linux`, `docker_data.vhdx` ~31 GB + `ext4.vhdx` ~100 MB บน C:, `/proc/version` = `6.6.87.2-microsoft-standard-WSL2` (`is_wsl()` จริงใน container), `hello-world` ผ่าน (digest ตรงกับ cloud), bind mount จาก D: = `9p` (`aname=drvfs`) อยู่ใน `_CROSS_VM_FSTYPES` · ผู้เรียน**เลือกไม่ย้าย** disk image ไป D: กล่องย้ายจึงเป็นทางเลือก และเปลี่ยนชื่อบทเป็น "ตั้งค่า Docker Desktop และ container แรก" · เพิ่ม error `invalid reference format` ในกล่อง hello-world

## lesson-06: เปิดใช้ WSL2 (2026-12-03)

issue #16 · PR #17

- หน้า `site/lessons/06-wsl2.html` และ `notes/06-wsl2.md` 8 กล่องคำสั่ง: `ver`, Virtualization ใน Task Manager, `wsl --status`, `wsl --install --no-distribution` (CMD admin), `shutdown /r /t 60` (ยกเลิกด้วย `shutdown /a`), `wsl --version`, `wsl --status` + `wsl --list --verbose`, `wsl --update`
- เลือก `--no-distribution` เพราะ Docker Desktop ไม่ต้องใช้ Ubuntu (ตาม docs ของ Docker) และไม่กินที่ C:
- data-flow `site/flows/06-wsl2.json` จาก CMD admin ถึง WSL2 VM และ (บท 07) distro `docker-desktop` → container ใช้ kernel ร่วม · ผลจริงจาก cloud: `/proc/version` ของเครื่องกับใน container ตรงกัน
- อ้างอิง upstream: `hermes_platform/host/runtime.py:17-26` (`is_wsl`), `:53-63` (`_detect_container`), `agent/prompt_builder.py:740-745`, `:1032` (`WSL_ENVIRONMENT_HINT`), `hermes_constants.py:1375-1378` (`windows_path_to_wsl`), `pm/shell.py:65-66`, `docker-compose.windows.yml:2-5`, docs `windows-wsl-quickstart.md:43-66`, `docker.md:387`
- ตาราง data shape (WSL version, Virtual Machine Platform, Default Version, distro list, `.wslconfig`, `/proc/version`), quiz 4 ข้อ · `lessons.json`: บท 06 เป็น done
- `site.js`: กล่องคำสั่งรองรับ `data-shell-label` (ใช้แสดง `[CMD (admin)]` และ `[Task Manager]`)
- บท 03: ผู้เรียนยืนยันว่าขั้นที่ 6-7 ผ่านบน Windows (จึงผ่าน 1-5 ด้วย) เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากหน้าเว็บ, notes และ flow แล้วปิดคำถามค้าง (output ยังเป็นตัวอย่าง) ส่วนขั้น GitHub ท้ายบท 03 ทำไปแล้วจริง (merge PR #10 และ tag `lesson-03`) จึงเอาป้ายออกด้วย
- บท 06: ผู้เรียนแปะ `wsl --version` จริง (WSL 2.6.3.0, kernel 6.6.87.2-1, Windows build 26300) ใส่แทนตัวอย่างในหน้าเว็บ, notes และ flow และ `wsl --status` / `wsl -l -v` จริง (`Default Version: 2`, distro `Ubuntu` และ `docker-desktop` VERSION 2) · เครื่องผู้เรียนมี WSL และ Docker Desktop อยู่แล้ว กล่องติดตั้ง/รีสตาร์ตจึงยังไม่ได้ทดสอบบน Windows

## lesson-05: Login GitHub ด้วย gh auth login (2026-12-03)

issue #13 · PR #14

- บทแบบสั้น: หน้า `site/lessons/05-gh-login.html` และ `notes/05-gh-login.md` 7 กล่องคำสั่ง (`gh auth status` ก่อน/หลัง, `gh auth login` แบบเบราว์เซอร์, `gh repo view`, `type "%APPDATA%\GitHub CLI\hosts.yml"`, `git config --show-origin --get-regexp credential`, `gh auth logout`)
- หน้าจอคำถาม 4 ข้อของ `gh auth login` และข้อความตอนยังไม่ login เป็นผลจริงจาก gh 2.89.0 ใน cloud ขั้นขอ code จาก GitHub ทำใน cloud ไม่ได้ จึงเป็นตัวอย่าง
- data-flow `site/flows/05-gh-login.json` (device flow จาก CMD ถึง Windows Credential Manager) และเหตุที่ container มองไม่เห็น login นี้
- อ้างอิง upstream: `auth.md:143-156`, `:149`, `hermes_cli/github_api.py:9-14`, `:42-59` (`_gh_cli_token`), `:62-64` (`github_token`), `git_credentials.py:11-17`, `agent/redact_headers.py:31`, `Dockerfile:79-81`, `.env.example:462`
- ขั้นตอนท้ายบทเปลี่ยนเป็นคำสั่ง `gh` (`pr view`, `pr checks`, `pr merge --merge`, `release create lesson-05`, `workflow run pages.yml`) ใช้ `-R` เพราะยังไม่ได้ clone
- ตาราง data shape ของ token, `user`, `git_protocol`, scopes, quiz 3 ข้อ · `lessons.json`: บท 05 เป็น done
- บท 04: ผู้เรียนยืนยันว่า `git config core.autocrlf` ได้ `input` เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากขั้นที่ 3 และปิดคำถามค้าง
- บท 05: ผู้เรียนยืนยันบน Windows แล้ว: login ผ่าน, token อยู่ใน `(keyring)`, scope `gist read:org repo workflow`, และ gh ไม่เพิ่ม credential helper ใน `.gitconfig` เพราะมี `credential.helper=manager` อยู่แล้ว เอาป้ายออกจากขั้นที่ 2, 3, 6 ขั้นอื่นยังมีป้าย

## lesson-04: ตั้งค่า Git ครั้งแรกและ line ending (2026-12-03)

issue #11 · PR #12

- บทแบบสั้น: หน้า `site/lessons/04-git-config.html` และ `notes/04-git-config.md` 6 กล่องคำสั่ง (`git config --global user.name / user.email / core.autocrlf input`, `git config --list --show-origin`, `type "%USERPROFILE%\.gitconfig"`, `code "%USERPROFILE%\.gitconfig"`) พร้อมวิธี `--unset`
- ตาราง LF/CRLF และค่า `core.autocrlf` 3 แบบ, แนะนำอีเมล noreply ของ GitHub
- data-flow `site/flows/04-git-config.json` จาก `git config` ถึง `/bin/sh` ใน container ใช้ผลจริงจาก cloud: `git ls-files --eol` ทั้ง repo ทดลองและ repo นี้ที่ clone ด้วย `autocrlf=true`, และ `.sh` แบบ CRLF ที่รันไม่ได้
- อ้างอิง upstream: `.gitattributes:7-13`, `:16`, `:18-24`, `:42`, `docker/entrypoint.sh:1`, `windows-quirks.md:58-60`, `auth.md:83-84`
- ตาราง data shape ของ `user.name`, `user.email`, `core.autocrlf`, `.gitattributes`, quiz 4 ข้อ
- `lessons.json`: บท 04 เป็น done
- บท 02: ผู้เรียนรันขั้นที่ 1-4 บน Windows แล้ว โครงถูกต้อง เอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออกจากขั้นเหล่านั้นและขั้น GitHub (หน้าเว็บ, notes, flow) ขั้น `explorer .` และ `rmdir /s` ยังมีป้าย แทนตัวอย่างด้วย output จริง (ชื่อไดรฟ์ `New Volume`, ปี 2 หลัก, ไม่มีแถว `..`, `4 Dir(s)`) และปิดคำถามค้าง สาเหตุที่ไม่มี `..` ยังไม่ยืนยัน
- บท 04: ผู้เรียนแปะ output `git config --list --show-origin` จริง ยืนยันว่า installer ตั้ง `core.autocrlf=true` ในไฟล์ system ใส่แทนตัวอย่างแล้ว (ชื่อผู้ใช้และอีเมลแทนด้วยตัวอย่าง) ขั้นที่ 1, 2, 4 ยืนยันแล้ว ขั้นที่ 3, 5 ยังไม่ได้ทดสอบบน Windows · บท 03 ยังคงป้าย (รอ output ขั้นที่ 6-7)

## lesson-03: ติดตั้ง Git, gh และ VS Code ด้วย winget (2026-12-03)

issue #9 · PR #10

- บทแบบสั้น: หน้า `site/lessons/03-winget-tools.html` และ `notes/03-winget-tools.md` 9 กล่องคำสั่ง (`winget --version`, `winget install --id Git.Git / GitHub.cli / Microsoft.VisualStudioCode -e --source winget`, `exit` แล้วเปิด CMD ใหม่, `git/gh/code --version`, `where git gh code`) พร้อมวิธี `winget uninstall`
- data-flow `site/flows/03-winget.json` จาก `winget install` ถึง PATH ของหน้าต่างใหม่ และเทียบกับ git ใน container (`Dockerfile:79-81`)
- อ้างอิง upstream: `README.md:80` (`winget install --id GitHub.cli`), `skills/software-development/github/references/auth.md:198` (path ของ gh)
- ตาราง data shape ของ `git`, `gh`, `code`, `PATH`, quiz 3 ข้อ
- `lessons.json`: บท 03 เป็น done
- ขั้นตอนท้ายบทเน้นว่าต้องรัน workflow pages **หลัง** ติด tag
- คำสั่งบท 03 ยังไม่ได้ทดสอบบน Windows · บท 02 ยังคงป้าย "ยังไม่ได้ทดสอบบน Windows" (ยังไม่ได้รับ output ของ `dir`)

## lesson-02: สร้างโครงโฟลเดอร์ D:\hermes-learn (2026-12-03)

issue #7 · PR #8

- บทแบบสั้น (ผู้เรียนรู้พื้นฐาน CMD แล้ว): หน้า `site/lessons/02-folders.html` และ `notes/02-folders.md` 6 กล่องคำสั่ง (`mkdir D:\hermes-learn`, `cd /d`, `mkdir hermes-docker hermes-data docker-disk`, `dir`, `explorer .`, `rmdir /s` สำหรับเริ่มใหม่)
- data-flow `site/flows/02-folders.json` จาก `mkdir` ถึง `/opt/data`: `Dockerfile:503` (`HERMES_HOME`), `Dockerfile:557` (`VOLUME`), `docker/stage2-hook.sh:350-364` (โฟลเดอร์ย่อย 14 ตัว) และผลจริงของ `docker compose config` กับ path `D:\...`
- ตาราง data shape ของ 4 โฟลเดอร์ (path บน D: ↔ path ใน container), quiz 3 ข้อ
- `lessons.json`: บท 02 เป็น done
- บท 01: ผู้เรียนรันบน Windows แล้ว ผลตรงกับบท จึงเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ออก (หน้าเว็บ, notes, flows) และปิดคำถามค้าง
- คำสั่งบท 02 ยังไม่ได้ทดสอบบน Windows

## lesson-01: เปิด CMD และ PowerShell (2026-12-03)

issue #5 · PR #6

- หน้าบท `site/lessons/01-open-cmd.html` และ `notes/01-open-cmd.md`: 22 ขั้น (25 กล่องบนเว็บ) ครบ 6 ส่วน (CMD: `ver`, `cd`, `cd /d`, `dir`, `mkdir`, `rmdir`, `cls`, `exit`; PowerShell: `$PSVersionTable`, `cd`, `ls`, `$env:USERPROFILE`; ต่อบรรทัด `^` กับ backtick; path ที่มีช่องว่าง; ลบโฟลเดอร์ฝึกแบบปลอดภัย)
- data-flow `site/flows/01-dir.json` (พิมพ์ `dir` แล้วเกิดอะไรขึ้น) และ `site/flows/01-userprofile.json` (`USERPROFILE` จาก Windows ถึง `docker-compose.windows.yml:18`) ขั้น compose เป็นผลจริงจาก `docker compose config`
- ตาราง data shape ของสถานะหน้าต่างคำสั่ง (current directory, `PROMPT`, `USERPROFILE`, `PATH`, `ERRORLEVEL`), ตารางเทียบ CMD กับ PowerShell, checklist, quiz 5 ข้อ
- ขั้นตอนท้ายบทเพิ่มการติด tag `lesson-NN` ผ่านหน้า Releases (cloud push tag ไม่ได้)
- `lessons.json`: บท 01 เป็น done
- ทุกคำสั่งยังไม่ได้ทดสอบบน Windows

## lesson-00: วางโครงเว็บบทเรียน (2026-12-03)

issue #3 · PR #4

- เพิ่มเว็บบทเรียนแบบ static ใน `site/`: หน้า Learning Timeline, แผนที่ anatomy (Windows host / Docker Desktop (WSL2) / container / volume), หน้าบท 00
- แม่แบบหน้าบท: data-flow animation (play/pause/step + payload จริง), ตาราง data shape, ลิงก์โค้ดไปที่ commit ที่ปักหมุด, กล่องคำสั่งแยกสีตาม shell พร้อมปุ่ม copy, checklist (localStorage), quiz, รองรับ `prefers-reduced-motion`
- `compose.yaml`: service `web` (dev server ที่ `127.0.0.1:8080`), `check`, `build` บน `node:22-alpine` ล็อก digest ไม่ต้องติดตั้ง Node บน Windows
- `scripts/check.mjs`: ตรวจลิงก์โค้ดกับ upstream, กล่องคำสั่ง 6 ส่วน, quiz, flow, ลิงก์ภายใน และ secret
- `.github/workflows/pages.yml` + `scripts/build-pages.sh`: build ทุก PR, deploy GitHub Pages จาก `main` พร้อม snapshot `/v/NN/` ของทุก tag `lesson-NN`
- issue template, PR template, labels (`lesson`, `phase:0-6`, `anatomy:*`, `shell:*`), milestones Phase 0-6
- `.gitignore` กัน `.env` และ `hermes-data/`, `.gitattributes` เก็บไฟล์เป็น LF
- `notes/00-lesson-site.md`

## การปรับแผนคอร์ส (ไม่ใช่บท ไม่มี tag)

### 2026-12-25: เพิ่ม 6 บทสำหรับ Hermes v1.1.1 และเลื่อนเลขบทท้าย phase 5

PR #118

ผู้เรียนขออัปเดต Hermes เป็นรุ่นล่าสุดหลังบท 55 และเรียนฟีเจอร์หลักที่ใช้กับระบบที่จะทำ

- `lessons.json`: เพิ่มบทใหม่ 6 บท: **56** อัปเดต Hermes, **57** ความเปลี่ยนแปลงหลักระหว่างสองเวอร์ชัน, **65** กฎสิทธิ์ของ agent, **66** แตกงานให้ลูกมือ, **67** งานยาวที่เดินเอง, **68** ห้องคุยของ Hermes หลายตัว
- ใส่บทที่อยู่ในแผนแต่ยังไม่เคยขึ้น Timeline: ทีม Hermes 3 ตัว (เดิมวางไว้เลข 57 → **58**), สรุป phase 5 (เดิม 56 → **59**), สรุป phase 6 (**69**) และสรุป phase 7 (**76**) · ลูกมือย้ายจากบท 72 ไป 66 และ group chat ย้ายจากบท 73 ไป 68
- หน้า roadmap: เกรดของบทใหม่ทุกบท, เพิ่มขั้น "หลาย agent ในบ้านเดียวกัน" ในลำดับทบทวน, เอา group chat / delegate_task / Kanban ออกจากตาราง "ไม่มีบทของตัวเอง" · `notes/roadmap-collab.md` เพิ่มบท 48-49 ที่ตกไป
- แก้เลขบทที่ค้างจากการเลื่อนเมื่อ 2026-12-13 ในบท 23, 24, 25, 26, 33, 51: Memory/state = บท 74, Security = บท 75
- submodule และ image ยังเป็น v0.23.6 เหมือนเดิม

### 2026-12-14: เอาหมวด "เรียนก่อน" ออก กลับไปเรียนตามลำดับ phase

ผู้เรียนขอให้ลำดับบทกลับเป็นเหมือนเดิม

- `lessons.json`: ลบ `tracks` (track `plugin-first` = บท 30-33, 54, 71) · บท 54 กลับไปอยู่ใน Phase 5 และบท 71 อยู่ใน Phase 7 ตามเดิม
- หน้า Timeline (`site.js` `timeline()`): ไล่บทตาม phase ตรง ๆ ไม่มีหมวด "เรียนก่อน" และบรรทัด "ย้ายไปเรียนก่อน" แล้ว · "บทถัดไป" = บทแรกที่ยังไม่ done ตามลำดับ phase (ตอนนี้คือบท 33 แล้วต่อด้วย 34, 35, 36 ...)
- `check.mjs`: เอาการตรวจ `tracks` ออก
- ยังคงไว้จากการปรับแผน 2026-12-13: บท 73 A2A และ Agents, บท 74 Memory และ state, บท 75 Security/multi-user และชิ้น `a2a` ใน `anatomy.json`

### 2026-12-13: เพิ่มบท A2A และ Agents, ย้ายบท 54 กับ 71 ขึ้นมาเรียนก่อน

ที่มา: รีวิวคอร์สที่ผู้เรียนแนบมา (เป้าหมายหลักคือเขียน plugin ให้ agent ของคนละเจ้าของคุยกัน)

- `lessons.json`: เพิ่มบท **73 A2A และ Agents** (`a2a-agents`, phase 7) ต่อจากบท 72 · บทเดิม 73 (Memory และ state) → **74**, บทเดิม 74 (Security/multi-user) → **75** (ยังเป็นแผน ไม่มี issue/PR จึงเปลี่ยนเลขได้)
- `lessons.json`: เพิ่ม `tracks` (บทที่ย้ายขึ้นมาเรียนก่อน phase หนึ่ง) ใส่ track `plugin-first` = บท 54 (hooks และ plugins) และ 71 (จุดต่อขยาย) เรียนก่อน Phase 3 · เลขบทและ phase เดิมไม่เปลี่ยน
- หน้า Timeline (`site.js` `timeline()`): ไล่ลำดับเรียนตาม `tracks` แล้ว "บทถัดไป" ถัดจากบท 26/27 จึงเป็นบท 54 · หมวด "เรียนก่อน: hooks/plugins และจุดต่อขยาย" ขึ้นก่อน Phase 3 และในหมวด phase เดิมมีบรรทัด "ย้ายไปเรียนก่อน"
- `anatomy.json`: เพิ่มชิ้น `a2a` ("A2A · Agents" ใน container hermes) และชิ้นภายนอก "agent ของคนอื่น (A2A peer)" พร้อมเส้น A2A JSON-RPC
- `check.mjs`: ตรวจ `tracks` (บทต้องมีจริง, `before_phase` ต้องมีใน phases, บทหนึ่งอยู่ได้ track เดียว)
- อ้างอิง upstream (a6d60eda, v0.23.6) ว่ามีของจริงที่บท 73 จะสอน: `plugins/platforms/a2a/__init__.py:97` (`register()` เรียก `ctx.register_platform(name="a2a", ...)` ที่ `:107`), `plugins/platforms/a2a/tools.py:361` (`register_tools()`), `plugins/platforms/a2a/protocol.py:41` (`A2A_MAX_PINGPONG_TURNS`), `hermes_cli/plugins_context.py:643` (`register_platform`), `tools/message_agent_tool.py:26`, `gateway/bot_loop_guard.py`, `hermes_cli/main.py:3097` (`build_peer_parser`)
- ยังไม่ทำในรอบนี้: อัปเดต submodule เป็น v1.0.x (ต้องถามผู้เรียนก่อน) และแผนที่ anatomy หน้าแรกที่รีวิวบอกว่าไม่แสดงผล
