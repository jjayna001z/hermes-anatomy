# Roadmap โปรเจกต์ collab: ควรเน้นบทไหน

เป้าหมาย: ออกแบบระบบ collaboration ของ Hermes: plugin/ห้องให้ Hermes หลายตัว (คนละเจ้าของ) คุยกันผ่าน A2A และแอปองค์กรแนว AI software factory

> เกรดอิงเนื้อหาบทในคอร์สและโค้ด hermes-agent ที่ปักหมุด (v0.23.6, a6d60eda) · บทที่ยังเป็นแผนให้เกรดจากหัวข้อในแผน · บท 56 จะพาอัปเดตเป็น v1.1.1

หน้าเว็บ: `site/roadmap.html` (มีภาพเดียวจบแบบบท 27 และความคืบหน้าแยกเกรด) · ข้อมูลเกรด: `site/data/roadmap.json`

ยังเรียนตามลำดับ phase ปกติ หน้านี้บอกแค่ว่าแต่ละบทควรลงลึกแค่ไหน

## เกรด

- 🔴 **แดง · ต้องเข้าใจลึกสุด ๆ**: เรียนบท แล้วเปิดโค้ดที่ปักหมุดอ่านเอง เขียนสรุปด้วยคำของตัวเอง และลองเสียบของเล็ก ๆ ดู ผ่านเมื่ออธิบายให้คนอื่นฟังได้โดยไม่เปิดบท
- 🟠 **ส้ม · เข้าใจดี ใช้เป็น**: ทำ hands-on ครบ อธิบาย flow ได้ว่าใครส่งอะไรให้ใคร ไม่ต้องจำ path:line
- 🟢 **เขียว · รู้ว่ามี ผ่านเร็วได้**: ทำครั้งเดียวให้เครื่องพร้อม หรืออ่านผ่าน ๆ รู้ว่ามีไว้กลับมาค้นทีหลัง

## ★ 5 เรื่องที่ต้องเข้าใจสุด ๆ

### ★ 73 A2A และ Agents: ให้ agent คุยกัน (A2A plugin, message_agent, hermes peer)

- ทำไมต้องลึก: หัวใจของโปรเจกต์: plugin collab ไม่สร้างท่อใหม่ แต่ครอบ A2A ที่มีอยู่แล้ว (Agent Card, JSON-RPC SendMessage, token ต่อ peer, กันวนลูป, audit)
- ในโปรเจกต์ใช้ตรงไหน: collab_ask ครอบ a2a_call · หนึ่งบทสนทนา = หนึ่ง contextId · เพดานรอบ A2A_MAX_PINGPONG_TURNS (เริ่ม 5 สูงสุด 20)
- โค้ด: `plugins/platforms/a2a/tools.py:180` · `plugins/platforms/a2a/tools.py:113` · `plugins/platforms/a2a/protocol.py:42` · `tools/message_agent_tool.py:26` · `hermes_cli/subcommands/peer.py:1`
- ผ่านเมื่อ: อธิบายได้ว่าทำไม hermes peer และ message_agent (ใช้ key ของ API server ซึ่งเข้าถึง agent ปลายทางได้เต็มตัว) ไม่เหมาะกับ agent คนละเจ้าของ แต่ A2A เหมาะ

### ★ 54 hooks และ plugins

- ทำไมต้องลึก: ตัว plugin collab ทั้งตัวคือ plugin.yaml + register(ctx) และกฎทุกข้อ (ใครทำอะไรได้) อยู่ใน hook
- ในโปรเจกต์ใช้ตรงไหน: register_tool → collab_ask · pre_tool_call → allowlist ต่อ contact · pre_llm_call → ใส่กติกา contact · transform_llm_output → กรองคำตอบ · register_cli_command → hermes collab invite
- โค้ด: `hermes_cli/plugins.py:114` · `hermes_cli/plugins_context.py:808` · `hermes_cli/plugins_context.py:282` · `hermes_cli/plugins.py:1388` · `agent/turn_finalizer.py:556`
- ผ่านเมื่อ: เขียน plugin เปล่า ๆ ที่ block tool terminal ด้วย pre_tool_call ได้ และชี้ได้ว่า hook ถูกเรียกตรงไหนใน loop

### ★ 71 จุดต่อขยาย: plugin, skills, tool registry และ MCP เสียบตรงไหน

- ทำไมต้องลึก: Hermes มีหลายทางให้เสียบ (plugin, platform, tool, skill, MCP) เลือกผิดคือต้องแก้ core หรือสร้างของซ้ำ
- ในโปรเจกต์ใช้ตรงไหน: A2A เองเป็น platform plugin ที่เสียบด้วย ctx.register_platform โดยไม่แก้ core · บอร์ดงานกลาง = MCP server · มารยาทการคุย = skill
- โค้ด: `plugins/platforms/a2a/__init__.py:107` · `hermes_cli/plugins_context.py:643` · `tools/registry.py:778`
- ผ่านเมื่อ: ได้โจทย์ 1 อย่าง แล้วบอกได้ทันทีว่าควรทำเป็น hook, tool, platform, skill หรือ MCP พร้อมเหตุผล

### ★ 70 Gateway anatomy: ข้อความจากแพลตฟอร์มไหลเข้า agent loop และ session/identity ต่อผู้ใช้

- ทำไมต้องลึก: ทุกอย่างรวมถึง A2A วิ่งใน gateway ข้อความจาก peer กลายเป็น MessageEvent ที่มี user_id เป็นชื่อ peer
- ในโปรเจกต์ใช้ตรงไหน: ตัวตนของ peer มาจาก token ไม่ใช่จากข้อความ · ส่งเข้า session ที่ทำงานอยู่ หรือส่งต่อไป profile แยก (agent หน้าบ้าน)
- โค้ด: `plugins/platforms/a2a/adapter.py:620` · `gateway/platforms/event.py:74` · `plugins/platforms/a2a/adapter.py:232` · `plugins/platforms/a2a/adapter.py:612`
- ผ่านเมื่อ: วาดได้ว่า 1 ข้อความจาก peer ไปลง session ไหน และ session นั้นรู้ได้ยังไงว่าคนส่งคือใคร

### ★ 75 Security/multi-user: auth, allowlist, sandbox

- ทำไมต้องลึก: agent คนละเจ้าของ = คนอื่นเรียกใช้ข้อมูลและ tool ของคุณได้ ด่านต้องแน่นที่สุดและปฏิเสธไว้ก่อน
- ในโปรเจกต์ใช้ตรงไหน: token ต่อ peer + trusted peers · ข้อความขาเข้าถูกตีกรอบว่าไม่น่าเชื่อถือ · ลบ secret ก่อนส่งออก · audit ทุกข้อความ
- โค้ด: `plugins/platforms/a2a/security.py:117` · `plugins/platforms/a2a/security.py:192` · `plugins/platforms/a2a/security.py:216` · `plugins/platforms/a2a/adapter.py:258` · `plugins/platforms/a2a/security.py:287`
- ผ่านเมื่อ: ไล่ได้ว่าถ้า Alice สั่ง agent ของ Bob ให้ cat .env จะโดนกันกี่ชั้น ชั้นไหนบ้าง และดูหลักฐานได้จากไฟล์ไหน

## ลำดับทบทวนตอนเริ่มทำโปรเจกต์

1. **plugin และจุดต่อขยาย** (รู้ก่อนว่าเสียบอะไรได้ตรงไหน ไม่ต้องแก้ core): 🔴 54 hooks และ plugins, 🔴 71 จุดต่อขยาย: plugin, skills, tool registry และ MCP เสียบตรงไหน
2. **platform adapter และ gateway** (A2A เป็น adapter ตัวหนึ่ง ข้อความเข้ามาเป็น session ของใคร): 🔴 61 messaging platform (ลองกับ Telegram), 🔴 70 Gateway anatomy: ข้อความจากแพลตฟอร์มไหลเข้า agent loop และ session/identity ต่อผู้ใช้
3. **A2A และ Agents** (ช่องทางกลางที่ plugin collab จะครอบ): 🔴 73 A2A และ Agents: ให้ agent คุยกัน (A2A plugin, message_agent, hermes peer)
4. **ปฏิเสธไว้ก่อน** (toolset ขาเข้า, approval, กฎราย tool และ auth ของ peer): 🔴 41 toolsets, 🔴 45 approval และ guardrail, 🔴 65 กฎสิทธิ์ของ agent: allow / ask / deny ราย tool, 🔴 75 Security/multi-user: auth, allowlist, sandbox
5. **แยกตัวตนและข้อมูล** (agent หน้าบ้าน และอะไรแชร์ได้): 🔴 55 profiles, 🔴 74 Memory และ state: อะไรแชร์ได้ อะไรผูกกับ instance
6. **หลาย agent ในบ้านเดียวกัน** (ทีมที่แบ่งงานกันผ่านบอร์ด และห้องที่ agent คุยกัน): 🔴 58 บทพิเศษ: ทีม Hermes 3 ตัว ผ่าน Kanban, 🔴 68 ห้องคุยของ Hermes หลายตัว (group chat)
7. **ต่อกับโลกภายนอก** (แอปองค์กรเรียก Hermes และ Hermes สั่งงานเครื่องอื่น): 🔴 62 API server, 🔴 72 Hermes คุยกับภายนอก: API/endpoint, เรียกจากโปรแกรมอื่น, hermes machines

## ทุกบท

### Phase 0: เตรียมเครื่อง

| บท | เกรด | ชื่อบท | เหตุผล |
|---|---|---|---|
| 00 | 🟢 | วางโครงเว็บบทเรียน | เว็บบทเรียนเอง ไม่เกี่ยวกับตัว Hermes |
| 01 | 🟢 | เปิด CMD และ PowerShell | ใช้ CMD เป็นแล้วพอ ไม่ใช่แกนของโปรเจกต์ |
| 02 | 🟢 | สร้างโครงโฟลเดอร์ D:\hermes-learn | โครงโฟลเดอร์ทำครั้งเดียวจบ |
| 03 | 🟢 | ติดตั้ง Git, gh และ VS Code ด้วย winget | ติดตั้งเครื่องมือครั้งเดียวจบ |
| 04 | 🟢 | ตั้งค่า Git ครั้งแรกและ line ending | ตั้ง Git ครั้งเดียว แต่ line ending ยังสำคัญตอนเขียนไฟล์ plugin |
| 05 | 🟢 | Login GitHub ด้วย gh auth login | login ครั้งเดียวจบ |
| 06 | 🟢 | เปิดใช้ WSL2 | WSL2 เป็นพื้นของ Docker Desktop รู้ว่ามีก็พอ |
| 07 | 🟢 | ตั้งค่า Docker Desktop และ container แรก | Docker Desktop พร้อมใช้แล้ว ไม่ต้องลงลึก |
| 08 | 🟢 | git clone --recurse-submodules และ submodule คืออะไร | รู้ว่า submodule ปักหมุด commit ยังไง พอจะเลื่อนหมุดไปรุ่นใหม่ได้ |
| 09 | 🟢 | รันเว็บบทเรียนผ่าน Docker และ workflow PR ท้ายบท | workflow PR ใช้ทุกบทจนเป็นนิสัยอยู่แล้ว |

### Phase 1: พื้นฐาน Docker

| บท | เกรด | ชื่อบท | เหตุผล |
|---|---|---|---|
| 10 | 🟢 | image กับ container | image/container เป็นคำพื้นฐาน เข้าใจแล้วพอ |
| 11 | 🟠 | compose เบื้องต้น: up, down, ps, logs, restart, pull | ห้องทดลองต้องรัน hermes-alice กับ hermes-bob พร้อมกันด้วย compose |
| 12 | 🟠 | environment และ .env ของ compose | token ของ peer (A2A_PEER_TOKENS) อยู่ใน .env ต้องแยก secret ต่อ agent ให้เป็น |
| 13 | 🟠 | volume กับ bind mount | agent แต่ละตัวต้องมี hermes-data ของตัวเอง ห้ามใช้โฟลเดอร์ร่วมกัน |
| 14 | 🟠 | port และ network: localhost ของใคร | สอง agent คุยข้าม container คือเรื่อง network และ "localhost ของใคร" ตรง ๆ |
| 15 | 🟢 | docker compose exec และ docker inspect | exec/inspect เป็นเครื่องมือ debug ใช้เป็นก็พอ |
| 16 | 🟢 | ดูแลพื้นที่: docker system df และลบของแบบปลอดภัย | ดูแลพื้นที่ดิสก์ ไม่เกี่ยวกับดีไซน์ |
| 17 | 🟢 | อ่าน Dockerfile ของ hermes-agent ทีละ stage | อ่าน image ออกแล้วพอ plugin ไม่ต้องแก้ Dockerfile |
| 18 | 🟢 | อ่าน entrypoint, s6-overlay และ compose ของ hermes-agent | รู้ว่า s6 ปลุก gateway ส่วนที่ลึกกว่าไปเน้นบท 60 และ 70 |

### Phase 2: ติดตั้ง Hermes ใน Docker

| บท | เกรด | ชื่อบท | เหตุผล |
|---|---|---|---|
| 20 | 🟠 | เขียน compose.yaml และ .env สำหรับ Hermes | compose ของบทนี้คือต้นแบบห้องทดลองสอง agent |
| 21 | 🟠 | บูตครั้งแรก: ส่องไฟล์ใน hermes-data | รู้ว่า config, sessions, logs อยู่ไหน ซึ่งเป็นที่ที่ plugin จะอ่านเขียน |
| 22 | 🟠 | setup wizard, API key และ .env สองไฟล์ | .env สองไฟล์: ต้องรู้ว่า token ของ peer ไปอยู่ไฟล์ไหน |
| 23 | 🟠 | คุยกับ Hermes ครั้งแรก แล้วเทียบ state.db ก่อน-หลัง | hermes chat เป็นแค่ client ของ gateway ทุกอย่างวิ่งใน gateway ซึ่งเป็นบ้านของ A2A |
| 24 | 🟠 | อ่าน log และระดับ debug | ใช้ log ไล่บทสนทนาข้าม agent และอ่าน audit |
| 25 | 🟢 | dashboard ที่ 127.0.0.1:9119 และ auth gate | dashboard มี auth gate ให้ดูเป็นตัวอย่าง ส่วนลึกไปเน้นบท 75 |
| 26 | 🟢 | อัปเดต/ย้อนเวอร์ชัน image และ backup hermes-data | ใช้ตอนลอง image รุ่นใหม่ในห้องแยกและ backup ก่อนลอง |
| 27 | 🟠 | สรุป phase 2: 1 prompt เดินทางยังไงจนได้คำตอบ | แผนที่ 1 prompt ข้ามทุกชั้น เป็นภาพในหัวที่บทแดงทุกบทต่อยอด |

### Phase 3: Agent core

| บท | เกรด | ชื่อบท | เหตุผล |
|---|---|---|---|
| 30 | 🟠 | แผนที่โค้ดทั้ง repo | repo ใหญ่มาก ต้องหาไฟล์เองได้ตอนออกแบบ |
| 31 | 🟠 | เส้นทางจากคำสั่ง hermes ถึง agent loop | เส้นทางคำสั่งเข้า loop ช่วยเห็นว่าข้อความจาก peer จะเข้ามาทางไหน |
| 32 | 🟠 | รูปแบบ message JSON | ข้อความจาก peer กลายเป็น message ในห้อง ต้องรู้รูปร่างของมัน |
| 33 | 🟢 | provider และ auth | auth ของ LLM provider คนละเรื่องกับ auth ระหว่าง agent |
| 34 | 🟠 | config.yaml และลำดับค่า | a2a_agents อยู่ใน config.yaml ต้องรู้ว่าค่าไหนมาจากไหนและอะไรชนะ |
| 35 | 🟠 | การประกอบ prompt และ SOUL.md | กติกาของ contact ถูกใส่เข้า prompt และ agent หน้าบ้านควรมี SOUL ของตัวเอง |
| 36 | 🟢 | context compression และ caching | compression/caching เป็นเรื่องประสิทธิภาพ ไม่ใช่แกนของดีไซน์ |
| 37 | 🟠 | สรุป phase 3: ข้างใน agent core 1 คำขอผ่านอะไรบ้าง | ใช้หาว่า hook แต่ละตัวเสียบช่วงไหนของ loop |

### Phase 4: Tools และ security

| บท | เกรด | ชื่อบท | เหตุผล |
|---|---|---|---|
| 40 | 🟠 | tool registry และ schema | tool collab_ask ของ plugin จะไปอยู่ใน registry เดียวกันนี้ |
| 41 | 🔴 | toolsets | ล็อก tool ขาเข้าของ platform a2a ด้วย toolset คือด่านแรกของหลัก "ปฏิเสธไว้ก่อน" |
| 42 | 🟠 | tool call/result ใน loop | รู้ว่า pre_tool_call ถูกเรียกตรงไหนก่อน tool รัน |
| 43 | 🟢 | terminal backend แบบ local | terminal backend แบบ local รู้ว่ามีก็พอ |
| 44 | 🟠 | Docker เป็น terminal backend และความเสี่ยงของ docker socket | agent ในโรงงานซอฟต์แวร์จะรันโค้ด ต้องรู้ sandbox และอันตรายของ docker socket |
| 45 | 🔴 | approval และ guardrail | ให้เจ้าของอนุมัติก่อนทำเรื่องเสี่ยงหรือก่อนข้อมูลออก ต้องต่อยอดจาก approval ที่มีอยู่ |
| 46 | 🟢 | browser tool | browser tool ไม่เกี่ยวกับการคุยระหว่าง agent |
| 47 | 🟠 | MCP | บอร์ดงานกลางที่ทุกคนแชร์ทำเป็น MCP server |
| 48 | 🟠 | สรุป phase 4: tool 1 ครั้งเดินทางผ่านอะไรบ้าง | แผนที่รวมว่า tool call ของ agent ผ่านจุดไหนบ้าง ใช้เลือกจุดวางด่านและ log กลาง |
| 49 | 🟠 | บทพิเศษ: ทดสอบ Hermes กับงานเลขาจริง (สรุปประชุม นัดหมาย ติดตามงาน) | วิธีวัดผลงานของ agent ด้วยเฉลยและใบบันทึก stream-json ใช้ต่อตอนทดสอบระบบหลาย agent และรู้ว่า AI เลขายังขาดท่อไหน |

### Phase 5: State

| บท | เกรด | ชื่อบท | เหตุผล |
|---|---|---|---|
| 50 | 🟠 | sessions และ state.db | contextId ของ A2A ผูกกับ session และประวัติใน state.db |
| 51 | 🟠 | memory | ต้องกันไม่ให้ memory ของเจ้าของหลุดไปหาคนอื่น |
| 52 | 🟢 | skills | ใส่ skill มารยาทการคุยได้ แต่ไม่ใช่แกนของ plugin |
| 53 | 🟢 | cron | cron ไม่เกี่ยวกับการคุยระหว่าง agent |
| 54 | 🔴 ★ | hooks และ plugins | แกนของ plugin collab ทั้งตัว: plugin.yaml, register(ctx) และ hook ที่ใช้ทำ policy |
| 55 | 🔴 | profiles | แยก agent หน้าบ้าน (envoy) เป็น profile ของตัวเอง และจำลองหลายคนบนเครื่องเดียว |
| 56 | 🟠 | อัปเดต Hermes เป็นรุ่นล่าสุด (v0.23.6 → v1.1.1) | ระบบที่มีหลาย agent ต้องอัปเดตทีละตัวได้โดยข้อมูลไม่หาย และย้อนกลับเป็น |
| 57 | 🟠 | ความเปลี่ยนแปลงหลักระหว่าง v0.23.6 กับ v1.1.1 | รู้ว่ารุ่นใหม่เปลี่ยนอะไรก่อนออกแบบ ค่าเริ่มต้นที่เปลี่ยนมีผลกับทุก agent ในระบบ |
| 58 | 🔴 | บทพิเศษ: ทีม Hermes 3 ตัว ผ่าน Kanban | ทีม agent ชุดแรกที่ลงมือสร้างเอง: แบ่งบทบาท ส่งงานต่อ และตีกลับงานผ่านบอร์ด Kanban |
| 59 | 🟠 | สรุป phase 5 | ภาพรวมว่า state แต่ละชนิดอยู่ไหน ใช้ตอนตัดสินว่าอะไรแยกต่อ agent |

### Phase 6: Interfaces

| บท | เกรด | ชื่อบท | เหตุผล |
|---|---|---|---|
| 60 | 🟠 | gateway และ s6 | gateway เป็นบ้านของ A2A adapter ต้องรู้ว่ามันเริ่มและหยุดยังไง |
| 61 | 🔴 | messaging platform (ลองกับ Telegram) | A2A คือ platform adapter ตัวหนึ่งแบบเดียวกับ Telegram เรียนบทนี้ = เข้าใจครึ่งหนึ่งของ A2A |
| 62 | 🔴 | API server | hermes peer และแอปองค์กรเรียก Hermes ผ่าน API server |
| 63 | 🟢 | dashboard และ webapp (รวมต่อจากมือถือ) | ดูเป็นตัวอย่าง UI ตอนทำหน้าจอของแอปองค์กร และวิธีเปิดให้ใช้จากมือถืออย่างปลอดภัย |
| 64 | 🟢 | TUI | TUI เป็นแค่อีกหน้าจอหนึ่ง |
| 65 | 🔴 | กฎสิทธิ์ของ agent: allow / ask / deny ราย tool | กฎที่ระบบบังคับจริงราย tool ต่างจากคำสั่งใน SOUL.md ที่ agent อาจไม่ทำตาม |
| 66 | 🟠 | แตกงานให้ลูกมือหลายตัว (delegate_task) | สายงานผลิตของ software factory: แตกงานให้ลูกมือในเครื่องเดียว คุมค่าใช้จ่าย (ไม่ใช่คุยกับ agent ของคนอื่น) |
| 67 | 🟠 | งานยาวที่เดินเอง (/goal) | งานที่ agent ทำข้ามชั่วโมงโดยไม่ต้องเฝ้า และกันไม่ให้แก้ไฟล์ตรวจเพื่อโกง |
| 68 | 🔴 | ห้องคุยของ Hermes หลายตัว (group chat) | ต้นแบบของห้องให้ Hermes หลายตัวคุยกันโดยตรง แต่ออกแบบมาสำหรับเจ้าของคนเดียว |
| 69 | 🟠 | สรุป phase 6 | ภาพรวมทางเข้าออกทั้งหมดของ Hermes ใช้เลือกว่าแอปองค์กรจะต่อทางไหน |

### Phase 7: พื้นฐานสำหรับออกแบบระบบ

| บท | เกรด | ชื่อบท | เหตุผล |
|---|---|---|---|
| 70 | 🔴 ★ | Gateway anatomy: ข้อความจากแพลตฟอร์มไหลเข้า agent loop และ session/identity ต่อผู้ใช้ | ข้อความเข้า gateway กลายเป็น session/identity ต่อผู้ใช้ยังไง = ตัวตนของ peer มาจากไหน |
| 71 | 🔴 ★ | จุดต่อขยาย: plugin, skills, tool registry และ MCP เสียบตรงไหน | เลือกจุดเสียบให้ถูก (plugin, skill, tool, MCP) ก่อนเขียนโค้ดบรรทัดแรก |
| 72 | 🔴 | Hermes คุยกับภายนอก: API/endpoint, เรียกจากโปรแกรมอื่น, hermes machines | แยกให้ออกว่าการเรียกผ่าน API และการสั่งงานเครื่องอื่น ต่างจาก A2A ยังไง และใช้อันไหนเมื่อไหร่ |
| 73 | 🔴 ★ | A2A และ Agents: ให้ agent คุยกัน (A2A plugin, message_agent, hermes peer) | หัวใจของโปรเจกต์: A2A plugin, message_agent และ hermes peer |
| 74 | 🔴 | Memory และ state: อะไรแชร์ได้ อะไรผูกกับ instance | อะไรแชร์ข้าม agent ได้ อะไรผูกกับ instance คือโจทย์หลักของแอปองค์กร |
| 75 | 🔴 ★ | Security/multi-user: auth, allowlist, sandbox | agent คนละเจ้าของ: auth, allowlist และ sandbox ต้องแน่นที่สุด ต่อจากกฎราย tool ในบท 65 |
| 76 | 🟠 | สรุป phase 7 | รวมทุกชิ้นเป็นภาพเดียวก่อนเริ่มออกแบบระบบจริง |

## เรื่องที่ไม่มีบทของตัวเอง แต่ควรรู้ว่ามี

- กันบอทคุยวน (`gateway/bot_loop_guard.py:40`): อีกกลไกกันวนลูป คนละตัวกับเพดานรอบของ A2A
- ACP (`acp_adapter/__init__.py:1`): ใช้ฝัง Hermes ในโปรแกรมโฮสต์ เช่น editor ไม่ใช่ช่อง agent คุยกัน

## ข้อควรรู้

- รุ่นล่าสุดของ Hermes ตอนวางแผน (25 ธ.ค. 2026) คือ v1.1.1 บท 56 จะพาอัปเดต และบท 57 จะเทียบว่าต่างจาก v0.23.6 ยังไง ส่วนบท 00-55 อ้างโค้ดรุ่นเดิมต่อไป
- collab_ask, contacts, ระดับสิทธิ์ และ profile envoy มาจากร่างดีไซน์ ยังไม่มีในโค้ดของ Hermes
