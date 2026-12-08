# บท 14: port และ network: localhost ของใคร

- Phase 1: พื้นฐาน Docker · anatomy: `docker` · shell: CMD, เบราว์เซอร์ · issue [#35](https://github.com/jjayna001z/hermes-anatomy/issues/35) · PR #36
- หน้าเว็บ: `site/lessons/14-port-network.html` (ล่าสุด) และ `/v/14/` (snapshot หลังติด tag `lesson-14`)
- ไฟล์ทดลอง: `labs/14-network/compose.yaml`, `labs/14-network/reply.sh`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

ทุก container มี **network ของตัวเอง** และมี `localhost` (= `127.0.0.1`) **ของตัวเอง** คำว่า localhost จึงต้องถามเสมอว่า "ของใคร": ของ Windows, ของ container A หรือของ container B บทนี้ใช้ project `lesson14` ที่มี 3 service: `open` (เว็บเล็ก ๆ ที่ฟังทุก interface), `closed` (เว็บที่ฟังแค่ localhost ของตัวเอง) และ `client` (ไว้ยิง request) แล้วโยงไปยังบรรทัด `127.0.0.1:9119:9119` ของ dashboard Hermes ที่เราจะใช้ในบท 20 และ 25

> **ยืนยันบน Windows แล้วทุกขั้น** (ผู้เรียนรายงานว่าผ่าน 2026-12-04 ข้อความ port ชนของขั้นที่ 21 ตรงกับ cloud ทุกคำ ขั้นอื่นยังไม่ได้แปะค่าละเอียด จึงคงคำว่า "บน Windows คาดว่า" ไว้) · output ที่แสดงเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux, 2026-12-04) ขั้นที่ผลบน Windows น่าจะต่าง (ข้อความ error ของ curl, `host.docker.internal`, `netstat`) เขียนไว้ว่า "บน Windows คาดว่า"
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก **แปะผลของทุก 📋 รวมในข้อความเดียว** หรือพิมพ์ "ผ่าน" · เปิด Docker Desktop ให้ Engine running ก่อน
> **ปลอดภัยกับของเดิมในเครื่อง:** ทุกอย่างที่บทนี้สร้างชื่อขึ้นต้นด้วย `lesson14` (container `lesson14-open-1`, `lesson14-closed-1`, `lesson14-client-1`, network `lesson14_default`) ใช้ port `8714`, `8715` และ `8724` ของ Windows เฉพาะ `127.0.0.1` · ขั้นลบใช้ `docker compose down` ในโฟลเดอร์ `labs\14-network` · ห้ามใช้ `docker network prune` หรือ `docker system prune`

## 1. ภาพรวม: localhost มีหลายตัว

| คำที่เห็น | หมายถึง | ใครเปิดได้ |
|---|---|---|
| `127.0.0.1` / `localhost` ใน CMD หรือเบราว์เซอร์ | localhost ของ **Windows** | โปรแกรมบนเครื่องคุณ |
| `127.0.0.1` ใน container | localhost ของ **container ตัวนั้นเท่านั้น** | โปรแกรมใน container ตัวเดียวกัน |
| `0.0.0.0` (ตอนโปรแกรม "ฟัง" port) | ฟัง**ทุก interface** (ทุกขาของ network) | ทุกคนที่มาถึง interface นั้นได้ |
| ชื่อ service เช่น `open` | ชื่อที่ DNS ของ Docker ตอบเป็น IP ของ container ใน network เดียวกัน | container อื่นใน network เดียวกัน |
| `host.docker.internal` | ชื่อพิเศษของ Docker Desktop ที่ชี้กลับไปหาเครื่อง Windows | container (ใช้เมื่อ Hermes ต้องคุยกับโปรแกรมบน Windows เช่น Ollama) |

**อ่านบรรทัด `ports:` ยังไง:** `"IP_ฝั่ง_Windows:PORT_ฝั่ง_Windows:PORT_ใน_container"`
- `"127.0.0.1:8714:80"` = เปิดประตูที่ `127.0.0.1:8714` **บน Windows** แล้วส่งต่อเข้า port `80` **ใน container**
- ถ้าไม่ใส่ IP ซ้ายสุด (`"8714:80"`) Docker ฟังที่ `0.0.0.0` = เครื่องอื่นใน Wi-Fi/LAN เดียวกันก็เปิดได้ (ถ้า firewall ยอม) **บทนี้และ Hermes ใส่ `127.0.0.1` เสมอ** เพราะ dashboard ของ Hermes เก็บ API key (`docker-compose.yml:14-17`)
- เลขซ้ายต้องไม่ซ้ำกับโปรแกรมอื่นบน Windows ส่วนเลขขวาเป็นของ container แต่ละตัว ซ้ำกันได้ (ทั้ง `open` และ `closed` ใช้ 80)
- ใส่เครื่องหมายคำพูดเสมอ เพราะ YAML อาจอ่าน `xx:yy` เป็นตัวเลขฐาน 60
- `ports:` ไม่จำเป็นสำหรับ container คุยกันเอง ใช้เฉพาะเมื่อ**Windows** ต้องเปิดเข้ามา

**สองเงื่อนไขที่ต้องครบ** ถึงจะเปิดจาก Windows ได้: (1) มี `ports:` และ (2) โปรแกรมใน container ฟังที่ `0.0.0.0` ไม่ใช่ `127.0.0.1` ของตัวเอง · `closed` มีข้อ 1 แต่ไม่มีข้อ 2 จึงเปิดไม่ได้ (ขั้นที่ 9)

**เส้นทางของ request บน Docker Desktop:** เบราว์เซอร์ → `127.0.0.1:8714` บน Windows → ตัวส่งต่อของ Docker Desktop (โปรเซสบน Windows ที่ฟัง port นั้น ชื่อจริง**ยังไม่ยืนยัน** ดูขั้นที่ 19-20) → VM ของ WSL2 → bridge network `lesson14_default` → `IP ของ container:80` → โปรแกรมที่ฟัง `0.0.0.0:80`

**network ของ compose:** ทุก project ได้ network ชื่อ `<project>_default` (driver `bridge` = สวิตช์เสมือนใน VM) container ทุกตัวใน project ต่อเข้าไปอัตโนมัติ ได้ IP ของตัวเอง (`172.x.x.x`) และเรียกหากันด้วย**ชื่อ service** ผ่าน DNS ของ Docker ที่ `127.0.0.11` (ขั้นที่ 15)

## 2. Hermes: port ไหน ฟังที่ไหน

| อะไร | port | ฟังที่ไหน (ค่าเริ่มต้น) | อ้างอิง | ผลบน Docker Desktop |
|---|---|---|---|---|
| Dockerfile | - | ไม่มี `EXPOSE` เลย (`findstr` ไม่เจอ, `docker image inspect` ได้ `ExposedPorts` = `null`) | `Dockerfile` | port ทุกตัวต้องประกาศเองใน `ports:` |
| dashboard (CLI ปกติ) | `9119` | `127.0.0.1` | `hermes_cli/subcommands/dashboard.py:17-19` `--port` default 9119, `--host` default `127.0.0.1` | ถ้ารันแบบนี้ใน container = แบบ `closed` เปิดจาก Windows ไม่ได้ |
| dashboard ใน image (s6) | `9119` | `0.0.0.0` | `docker/s6-rc.d/dashboard/run:28-29` `dash_host="${HERMES_DASHBOARD_HOST:-0.0.0.0}"` | แบบ `open` · และเพราะไม่ใช่ loopback จึงบังคับให้มีระบบ login (`:31-33`, บท 25) |
| ไฟล์ compose ของ Windows | `9119` | publish `127.0.0.1:9119:9119` + `--host 0.0.0.0` | `docker-compose.windows.yml:36-38` | ครบสองเงื่อนไขเรื่อง network แต่ไฟล์นี้ตามที่แจกมา dashboard ยังไม่ยอมเริ่ม: `--insecure` เป็น no-op แล้ว (`hermes_cli/subcommands/dashboard.py:20-25`) bind `0.0.0.0` ต้องมีระบบ login เช่น `HERMES_DASHBOARD_BASIC_AUTH_USERNAME` + `_PASSWORD` (`docker/s6-rc.d/dashboard/run:31-41`, บท 25) |
| ไฟล์ compose ของ Linux | `9119` | `network_mode: host` + `--host 127.0.0.1` | `docker-compose.yml:35`, `:67`, `:75-76` | `network_mode: host` = ใช้ network ของเครื่องตรง ๆ ไม่มี `ports:` · บน Windows ใช้ไม่ได้ตามคอมเมนต์ `docker-compose.windows.yml:5-6` (Docker Desktop 4.34+ มี host networking แบบต้องเปิดเองใน Settings ซึ่ง network namespace อยู่ใน VM แต่ Docker Desktop ส่งต่อ localhost ให้ทั้งสองทางสำหรับ TCP/UDP · บทนี้ไม่ใช้) |
| API server ของ gateway | `8642` | `127.0.0.1` | `gateway/platforms/api_server.py:170-171` `DEFAULT_HOST = "127.0.0.1"`, `DEFAULT_PORT = 8642` · `:175-185` `listen_address()` อ่าน `API_SERVER_HOST` / `API_SERVER_PORT` | ต้องตั้ง `API_SERVER_HOST=0.0.0.0` ด้วย ถ้าจะ publish (คอมเมนต์ `docker-compose.yml:41-44`) |
| Hermes เรียกโปรแกรมบน Windows | เช่น `11434` (Ollama) | - | docs `docker.md:996`, `:1055` ใช้ `host.docker.internal` | ขั้นที่ 17 |

**จุดที่ docs ขัดกับโค้ด:** docs `docker.md:71-75` ให้ `-p 8642:8642` แล้วบอกว่าเปิดให้ "external tools to reach the gateway" แต่โค้ด `api_server.py:170` ฟังที่ `127.0.0.1` เป็นค่าเริ่มต้น และ `stage2-hook.sh:437` เขียนว่า listener นี้ "Loopback-only" ดังนั้น `-p 8642:8642` อย่างเดียวจะเป็นแบบ `closed` ในบทนี้ ต้องตั้ง `API_SERVER_HOST=0.0.0.0` คู่กับ `API_SERVER_KEY` ตามคอมเมนต์ `docker-compose.yml:41-44` (อ่านจากโค้ด **ยังไม่ได้รัน gateway จริง**) · docs `docker.md:141` (dashboard) และ `:194` (เขียนถึง webapp port 9120 แต่หลักเดียวกัน) ตรงกับบทนี้: `127.0.0.1` ใน container คือ loopback ของ container เอง port ที่ publish ไปไม่ถึง

## 3. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `ports:` `"127.0.0.1:8714:80"` | string | IP:port ฝั่ง Windows → port ใน container | `labs/14-network/compose.yaml:37` | compose → engine | ไม่มี | `labs\14-network\compose.yaml` |
| `OPEN_PORT` | env ของ compose | เปลี่ยนเลข port ฝั่ง Windows (default 8714) | CMD `set` (ขั้นที่ 22) | compose ตอนแทนค่า (บท 12) | ไม่มี | ไม่มี |
| `BIND` | env ใน container | address ที่ `nc` ฟัง (`0.0.0.0` / `127.0.0.1`) | `compose.yaml:34`, `:43` | `nc -s` | `/proc/1/environ` | ไม่มี |
| `NetworkSettings.Ports` | map | `"80/tcp": [{"HostIp":"127.0.0.1","HostPort":"8714"}]` | engine ตอน `up` | `docker compose ps`, `docker compose port`, `docker inspect` (บท 15) | ไม่มี | ไม่มี |
| `lesson14_default` | network (bridge) | สวิตช์เสมือนของ project · `Containers{}` มี `Name` + `IPv4Address` | compose ตอน `up` | `docker network inspect` | ไม่มี | ไม่มี (อยู่ใน VM) |
| `127.0.0.11` | DNS ของ Docker | แปลงชื่อ service → IP ของ container | engine | `nslookup`, `wget` | `/etc/resolv.conf` | ไม่มี |
| `HERMES_DASHBOARD_HOST` / `_PORT` | env | address/port ของ dashboard ใน image (default `0.0.0.0` / `9119`) | `compose.yaml` ของเรา (บท 20) | `docker/s6-rc.d/dashboard/run:28-29` | ไม่มี | `D:\hermes-learn\hermes-docker\compose.yaml` |
| `API_SERVER_HOST` / `_PORT` | env | address/port ของ API server (default `127.0.0.1` / `8642`) | `hermes-data\.env` หรือ compose | `api_server.py:175-185` `listen_address()` | `/opt/data/.env` | `D:\hermes-learn\hermes-data\.env` |

## 4. อ้างอิงโค้ด

repo นี้:
- `labs/14-network/compose.yaml:12` `name: lesson14` · `:20-27` คำสั่งของ server: `nc -lk -s "$$BIND" -p 80 -e sh /lab/reply.sh` · `:34` `BIND: 0.0.0.0` · `:37` `"127.0.0.1:${OPEN_PORT:-8714}:80"` · `:43` `BIND: 127.0.0.1` · `:45` `"127.0.0.1:${CLOSED_PORT:-8715}:80"` · `:47-49` service `client` ไม่มี `ports:`
- `labs/14-network/reply.sh:8` ข้อความตอบ `hello from $WHO (container ..., listening on $BIND:80)` · `:9` พิมพ์ request ลง log
- `compose.yaml:24-27` ของ repo นี้เอง: เว็บบทเรียน `"127.0.0.1:${WEB_PORT:-8080}:8080"` (บท 09) ใช้หลักเดียวกัน

upstream (a6d60eda) Hermes รันใน Docker (ความหมาย ก):
- `docker-compose.windows.yml:5-6` เอา `network_mode: host` ออกเพราะ Docker Desktop บน Windows ไม่รองรับ ใช้ port mapping แทน · `:35` `HERMES_DASHBOARD_HOST=0.0.0.0` · `:36-37` `"127.0.0.1:9119:9119"` · `:38` `--host 0.0.0.0 --port 9119`
- `docker-compose.yml:14-17` คำเตือน: dashboard เก็บ API key ห้ามเปิดสู่ LAN โดยไม่มี auth · `:35`, `:67` `network_mode: host` · `:41-44` ต้อง uncomment `API_SERVER_HOST=0.0.0.0` + `API_SERVER_KEY` · `:75-76` `--host 127.0.0.1`
- `docker/s6-rc.d/dashboard/run:28-29` default `0.0.0.0:9119` · `:31-33` bind ที่ไม่ใช่ loopback บังคับ auth provider · `:52-54` `hermes dashboard --host "$dash_host" --port "$dash_port"`
- `hermes_cli/subcommands/dashboard.py:17-19` `_add_server_runtime_args()` default `--port 9119`, `--host 127.0.0.1`
- `gateway/platforms/api_server.py:170-171` `DEFAULT_HOST`, `DEFAULT_PORT` · `:175-185` `listen_address()`
- docs `website/docs/user-guide/docker.md:71-75` `-p 8642:8642` · `:115` เปิด port บนเครื่องที่ต่อ internet เสี่ยง · `:141` dashboard ฟัง `0.0.0.0` ไม่งั้น `-p 9119:9119` ไปไม่ถึง · `:194` (webapp 9120) `127.0.0.1` = loopback ของ container · `:996`, `:1055` `host.docker.internal`

## 5. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้นยืนยันบน Windows แล้ว · CMD ธรรมดา (Win+R → `cmd`) · เปิด Docker Desktop ให้ Engine running ก่อน · ขั้นที่ 4-26 เริ่มที่ `D:\hermes-learn\hermes-anatomy\labs\14-network` · บทนี้ไม่เข้า shell ใน container ใช้ `docker compose exec <service> <คำสั่ง>` รันคำสั่งเดียวแล้วกลับมาที่ CMD ทันที

#### ขั้นที่ 1: ไปที่โฟลเดอร์ repo

1. **ทำไปเพื่ออะไร:** เริ่มจาก repo บทเรียน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```
4. **อธิบาย:** `cd` = เปลี่ยนโฟลเดอร์ · `/d` = เปลี่ยนไดรฟ์ด้วย · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ clone (บท 08)

#### ขั้นที่ 2: เอาไฟล์ทดลองจาก PR มา

1. **ทำไปเพื่ออะไร:** ได้โฟลเดอร์ `labs\14-network` ที่ยังอยู่ใน PR #36
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 36
   ```
4. **อธิบาย:** ดึง branch ของ PR #36 แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 14 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่าง):**
   ```text
   Switched to a new branch 'claude/project-thread-ykln6n'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`

#### ขั้นที่ 3: เข้าโฟลเดอร์ทดลอง

1. **ทำไปเพื่ออะไร:** compose ใช้ `compose.yaml` ของโฟลเดอร์ปัจจุบัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   cd labs\14-network
   ```
4. **อธิบาย:** path สัมพัทธ์ต่อจากโฟลเดอร์ปัจจุบัน · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy\labs\14-network>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ทำขั้นที่ 2

#### ขั้นที่ 4: อ่าน compose.yaml

1. **ทำไปเพื่ออะไร:** หาบรรทัด `ports:` และ `BIND:` ของ `open` กับ `closed`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   type compose.yaml
   ```
4. **อธิบาย:** `type` = แสดงเนื้อไฟล์ · จุดที่ต้องดู: `open` มี `BIND: 0.0.0.0` + `"127.0.0.1:${OPEN_PORT:-8714}:80"` · `closed` มี `BIND: 127.0.0.1` + `"127.0.0.1:${CLOSED_PORT:-8715}:80"` · `client` ไม่มี `ports:` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เนื้อไฟล์ ขึ้นต้นด้วย `# labs/14-network/compose.yaml` (ภาษาไทยในคอมเมนต์อาจเพี้ยนใน CMD เปิด `code compose.yaml` จะอ่านชัด)
6. **ถ้า error:** `The system cannot find the file specified.` = อยู่ผิดโฟลเดอร์ ดูขั้นที่ 3

#### ขั้นที่ 5: เปิด project

1. **ทำไปเพื่ออะไร:** สร้าง network `lesson14_default` และ container 3 ตัว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** แบบบท 11 · `alpine:3.24.4` มีจากบท 10 ไม่ต้องดาวน์โหลด · Windows Firewall อาจถามสิทธิ์ให้ Docker Desktop (port ผูกกับ `127.0.0.1` เท่านั้น เลือก Cancel ได้ ยังใช้บนเครื่องนี้ได้) · เปลี่ยนอะไร: มี network และ container 3 ตัว Windows เริ่มฟัง port 8714 และ 8715
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ลำดับอาจสลับ):**
   ```text
    Network lesson14_default Created
    Container lesson14-client-1 Started
    Container lesson14-open-1 Started
    Container lesson14-closed-1 Started
   ```
6. **ถ้า error:** `Bind for 127.0.0.1:8714 failed: port is already allocated` หรือ `ports are not available` = มีโปรแกรมอื่นใช้ 8714 อยู่ ข้ามไปทำขั้นที่ 22 ก่อน (เปลี่ยนเลข) · `Conflict. The container name ... is already in use` = `docker rm -f lesson14-open-1` (ตามชื่อที่ขึ้น) แล้วรันใหม่ · undo: `docker compose down` (ขั้นที่ 24)

#### ขั้นที่ 6: ดู port ที่ publish 📋

1. **ทำไปเพื่ออะไร:** เห็นคอลัมน์ `PORTS` ว่าใครเปิดประตูอะไรบน Windows
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker compose ps
   ```
4. **อธิบาย:** `127.0.0.1:8714->80/tcp` อ่านว่า "Windows ที่ `127.0.0.1:8714` → container port `80`" · `client` ว่างเพราะไม่มี `ports:` · สังเกตว่า `closed` ก็มี PORTS ครบ แต่เดี๋ยวจะเปิดไม่ได้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตัดคอลัมน์ COMMAND ออก):**
   ```text
   NAME                IMAGE           SERVICE   STATUS         PORTS
   lesson14-client-1   alpine:3.24.4   client    Up 2 seconds
   lesson14-closed-1   alpine:3.24.4   closed    Up 2 seconds   127.0.0.1:8715->80/tcp
   lesson14-open-1     alpine:3.24.4   open      Up 2 seconds   127.0.0.1:8714->80/tcp
   ```
   📋 แปะคอลัมน์ PORTS ของ `open` และ `closed`
6. **ถ้า error:** STATUS เป็น `Exited` = แปะ `docker compose logs` กลับมา

#### ขั้นที่ 7: เปิด open จาก Windows 📋

1. **ทำไปเพื่ออะไร:** ยิง HTTP จาก Windows เข้าไปที่ container ที่ฟัง `0.0.0.0`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   curl http://127.0.0.1:8714
   ```
4. **อธิบาย:** `curl` = โปรแกรมเปิด URL แล้วพิมพ์ผลออกมา (มากับ Windows 10/11 ใน CMD ส่วนใน PowerShell 5 คำว่า `curl` เป็นชื่อเล่นของ `Invoke-WebRequest` ซึ่งต่างกัน จึงใช้ CMD) · `127.0.0.1` ตรงนี้ = localhost ของ **Windows** · ข้อความตอบบอกชื่อ container (hostname = 12 ตัวแรกของ container ID) · เปลี่ยนอะไร: ไม่เปลี่ยน (มีบรรทัด log เพิ่ม)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud เลข container จะต่าง):**
   ```text
   hello from open (container 48577c824b1a, listening on 0.0.0.0:80)
   ```
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `'curl' is not recognized` = Windows เก่ากว่า 10 (1803) ใช้เบราว์เซอร์ขั้นที่ 8 แทน · `Failed to connect` = container ไม่ได้รัน ดูขั้นที่ 6

#### ขั้นที่ 8: เปิดในเบราว์เซอร์

1. **ทำไปเพื่ออะไร:** เห็นว่าเบราว์เซอร์ก็ใช้ประตูเดียวกัน
2. **เปิดที่ไหน:** [เบราว์เซอร์] อยู่ที่: ช่อง address bar
3. **คำสั่ง:**
   ```text
   http://127.0.0.1:8714
   ```
4. **อธิบาย:** พิมพ์ URL ในช่อง address แล้วกด Enter · `http://` จำเป็น เพราะเว็บนี้ไม่มี https · `localhost:8714` ก็ได้ผลเหมือนกัน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** หน้าขาวมีบรรทัด `hello from open (...)` (เบราว์เซอร์อาจขอ `/favicon.ico` ด้วย จะเห็นใน log ขั้นที่ 18)
6. **ถ้า error:** เบราว์เซอร์เปลี่ยนเป็น `https://` เอง = พิมพ์ `http://` ให้ครบอีกครั้ง

#### ขั้นที่ 9: เปิด closed จาก Windows (ตั้งใจให้ error) 📋

1. **ทำไปเพื่ออะไร:** เห็นว่ามี `ports:` อย่างเดียวไม่พอ ถ้าโปรแกรมฟังแค่ localhost ของ container
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   curl http://127.0.0.1:8715
   ```
4. **อธิบาย:** Docker รับ connection ที่ Windows แล้วส่งต่อไปที่ IP ของ container port 80 แต่ใน `closed` ไม่มีใครฟังที่ IP นั้น (ฟังแค่ `127.0.0.1` ของตัวเอง) connection จึงถูกตัด · นี่คือเหตุที่ `docker-compose.windows.yml:38` ต้องสั่ง dashboard `--host 0.0.0.0` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   curl: (56) Recv failure: Connection reset by peer
   ```
   บน Windows คาดว่าเป็น `(56) Recv failure: Connection was reset` หรือ `(52) Empty reply from server`
   📋 แปะบรรทัด error
6. **ถ้า error:** ถ้าได้ `hello from closed` แปลว่าผิดคาด แปะกลับมาพร้อม `docker compose logs closed`

#### ขั้นที่ 10: เปิด closed จากข้างในตัวมันเอง 📋

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่าโปรแกรมใน `closed` ทำงานปกติ แค่ฟังที่ localhost ของมันเอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker compose exec closed wget -qO- http://127.0.0.1
   ```
4. **อธิบาย:** `docker compose exec closed` = รันคำสั่งใน container ของ service `closed` แล้วกลับมาที่ CMD (รายละเอียดบท 15) · `wget` = โปรแกรมเปิด URL ของ Alpine · `-q` = ไม่พิมพ์ความคืบหน้า · `-O-` = พิมพ์เนื้อหาออกจอ (ตัว O ใหญ่ ตามด้วย `-`) · `127.0.0.1` ตรงนี้ = localhost ของ **closed** · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   hello from closed (container 92dacf9a94c6, listening on 127.0.0.1:80)
   ```
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `service "closed" is not running` = ทำขั้นที่ 5 ก่อน

#### ขั้นที่ 11: ดูว่าใครฟัง address ไหนใน container 📋

1. **ทำไปเพื่ออะไร:** เห็นด้วยตาว่า `closed` ฟัง `127.0.0.1:80` ส่วน `open` ฟัง `0.0.0.0:80`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker compose exec closed netstat -tln
   ```
4. **อธิบาย:** `netstat` ของ busybox ใน container · `-t` = เฉพาะ TCP · `-l` = เฉพาะที่กำลังฟัง (LISTEN) · `-n` = แสดงเป็นตัวเลข · ช่อง `Local Address` = address:port ที่โปรแกรมฟัง · บรรทัด `127.0.0.11:xxxxx` คือ DNS ของ Docker (ขั้นที่ 15) · ลองเปลี่ยน `closed` เป็น `open` จะเห็น `0.0.0.0:80` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   Proto Recv-Q Send-Q Local Address           Foreign Address         State
   tcp        0      0 127.0.0.11:45291        0.0.0.0:*               LISTEN
   tcp        0      0 127.0.0.1:80            0.0.0.0:*               LISTEN
   netstat: /proc/net/tcp6: No such file or directory
   ```
   บรรทัด `tcp6` เป็นแค่คำเตือน (container ไม่มี IPv6) ไม่ใช่ error
   📋 แปะบรรทัดที่มี `:80`
6. **ถ้า error:** `netstat: not found` = ไม่ได้ใช้ image `alpine` (ไม่ควรเกิด) แปะกลับมา

#### ขั้นที่ 12: container คุยกันด้วยชื่อ service 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า container ใน network เดียวกันเรียกกันด้วยชื่อได้ โดยไม่ใช้ `ports:`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker compose exec client wget -qO- http://open
   ```
4. **อธิบาย:** รัน `wget` ใน `client` · `open` = ชื่อ service ซึ่ง DNS ของ Docker แปลงเป็น IP ของ `lesson14-open-1` · ไม่ใส่ port = 80 (port ใน container ไม่ใช่ 8714) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   hello from open (container 48577c824b1a, listening on 0.0.0.0:80)
   ```
   📋 แปะบรรทัดนี้
6. **ถ้า error:** `bad address 'open'` = `client` ไม่ได้อยู่ใน network เดียวกัน แปะ `docker network inspect lesson14_default` กลับมา

#### ขั้นที่ 13: client เรียก closed ด้วยชื่อ (ตั้งใจให้ error)

1. **ทำไปเพื่ออะไร:** เห็นว่าฟัง `127.0.0.1` ทำให้ container ข้าง ๆ ก็เข้าไม่ได้ ไม่ใช่แค่ Windows
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker compose exec client wget -qO- http://closed
   ```
4. **อธิบาย:** DNS หา IP ของ `closed` ได้ แต่ที่ IP นั้นไม่มีใครฟัง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud IP อาจต่าง):**
   ```text
   wget: can't connect to remote host (172.18.0.4): Connection refused
   ```
6. **ถ้า error:** ถ้าได้ `hello from closed` แปะกลับมา

#### ขั้นที่ 14: localhost ของ client (ตั้งใจให้ error)

1. **ทำไปเพื่ออะไร:** เห็นชัดว่า `127.0.0.1` ใน `client` คือ `client` เอง ไม่ใช่ Windows และไม่ใช่ `open`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker compose exec client wget -qO- http://127.0.0.1:8714
   ```
4. **อธิบาย:** `8714` เปิดอยู่บน **Windows** ไม่ได้เปิดใน `client` จึงไม่มีใครรับ · ความผิดพลาดยอดฮิต: ตั้งค่า Hermes ใน container ให้ไปหา `http://localhost:11434` (Ollama บน Windows) แล้วต่อไม่ติด ต้องใช้ `host.docker.internal` (ขั้นที่ 17) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   wget: can't connect to remote host (127.0.0.1): Connection refused
   ```
6. **ถ้า error:** ถ้าได้ `hello from open` แปะกลับมา (แปลว่า Docker Desktop ตั้ง network แปลกไป)

#### ขั้นที่ 15: ถาม DNS ของ Docker 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าชื่อ `open` แปลงเป็น IP อะไร และใครตอบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker compose exec client nslookup open
   ```
4. **อธิบาย:** `nslookup ชื่อ` = ถาม DNS ว่าชื่อนี้คือ IP อะไร · `Server: 127.0.0.11` = DNS ที่ Docker ใส่ให้ทุก container ใน network ที่ compose สร้าง · `Non-authoritative answer` อาจขึ้นสองครั้ง เป็นเรื่องปกติของ busybox (ถาม IPv4 และ IPv6) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   Server:		127.0.0.11
   Address:	127.0.0.11:53

   Non-authoritative answer:
   Name:	open
   Address: 172.18.0.2
   ```
   📋 แปะบรรทัด `Address:` ของ `open`
6. **ถ้า error:** `can't resolve` = แปะกลับมา

#### ขั้นที่ 16: ดู network ของบทนี้ 📋

1. **ทำไปเพื่ออะไร:** เห็น network ที่ compose สร้าง และ IP ของ container แต่ละตัว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker network inspect lesson14_default --format "{{range .Containers}}{{.Name}} {{.IPv4Address}}{{println}}{{end}}"
   ```
4. **อธิบาย:** `docker network inspect` = ดูรายละเอียด network (JSON ยาว) · `--format "..."` = เลือกเฉพาะบางช่องด้วย Go template: `{{range .Containers}}...{{end}}` = วนทุก container ที่ต่ออยู่ · `{{.Name}} {{.IPv4Address}}` = ชื่อ + IP · `{{println}}` = ขึ้นบรรทัดใหม่ · ใน CMD ใช้ `"` ครอบ (ไม่ใช่ `'`) · `docker network ls --filter name=lesson14` จะเห็น `DRIVER bridge` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ลำดับและ IP อาจต่าง):**
   ```text
   lesson14-client-1 172.18.0.3/16
   lesson14-open-1 172.18.0.2/16
   lesson14-closed-1 172.18.0.4/16
   ```
   📋 แปะ 3 บรรทัดนี้
6. **ถ้า error:** `Template parsing error` = เครื่องหมายคำพูดหรือ `{{ }}` ไม่ครบ copy ใหม่ทั้งบรรทัด · `network lesson14_default not found` = ทำขั้นที่ 5 ก่อน

#### ขั้นที่ 17: จาก container กลับไปหา Windows 📋

1. **ทำไปเพื่ออะไร:** ลองชื่อ `host.docker.internal` ที่ Hermes ใช้เรียกโปรแกรมบน Windows (เช่น Ollama, docs `docker.md:1055`)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker compose exec client wget -qO- -T 5 http://host.docker.internal:8714
   ```
4. **อธิบาย:** `host.docker.internal` = ชื่อที่ Docker Desktop ชี้ไปหาเครื่อง Windows · `:8714` = ประตูบน Windows ที่ publish ไว้ (วิ่งออกไป Windows แล้ววนกลับเข้า `open`) · `-T 5` = รอไม่เกิน 5 วินาที · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ใน cloud (Linux ไม่ใช่ Docker Desktop) ได้ `wget: bad address 'host.docker.internal:8714'` เพราะชื่อนี้เป็นของ Docker Desktop · **บน Windows คาดว่า** ได้ `hello from open (...)` (**ยังไม่ยืนยัน** ว่าไปถึง port ที่ผูกกับ `127.0.0.1` ของ Windows ได้ไหม)
   📋 แปะผลที่ได้ (ได้ hello หรือ error อะไร)
6. **ถ้า error:** `bad address` บน Windows = แปะกลับมา (Docker Desktop บางการตั้งค่าปิดชื่อนี้) · ค้างนาน = `-T 5` จะตัดเอง

#### ขั้นที่ 18: ดู log ของ request 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า request จากขั้นที่ 7, 8, 12, 17 วิ่งถึง `open` จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker compose logs open
   ```
4. **อธิบาย:** `reply.sh:9` พิมพ์ `[open] GET /` ทุกครั้งที่มี request · `closed` ไม่มี log ของขั้นที่ 9 เพราะ request ไม่ถึงโปรแกรม · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   open-1  | [open] listening on 0.0.0.0:80
   open-1  | [open] GET /
   open-1  | [open] GET /
   ```
   บน Windows คาดว่ามี `GET /` 3-4 บรรทัด และ `GET /favicon.ico` จากเบราว์เซอร์
   📋 แปะจำนวนบรรทัด `GET`
6. **ถ้า error:** ไม่มี `GET` เลย = แปะกลับมาพร้อมผลขั้นที่ 7

#### ขั้นที่ 19: ใครฟัง port 8714 บน Windows 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าฝั่ง Windows มีโปรเซสหนึ่งตัวถือประตู `127.0.0.1:8714` ไว้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   netstat -ano | findstr :8714
   ```
4. **อธิบาย:** `netstat` = แสดง connection และ port ที่เปิดอยู่บน Windows · `-a` = ทุกตัวรวมที่กำลังฟัง · `-n` = แสดงเป็นตัวเลข · `-o` = แสดงเลข PID (เลขประจำโปรเซส) · `|` = ส่ง output ไปให้คำสั่งถัดไป · `findstr :8714` = เอาเฉพาะบรรทัดที่มี `:8714` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (บน Windows คาดว่า ยังไม่ยืนยัน):**
   ```text
     TCP    127.0.0.1:8714         0.0.0.0:0              LISTENING       12345
   ```
   ตัวเลขท้ายสุด = PID · ไม่มีบรรทัด `0.0.0.0:8714` เพราะเราผูก `127.0.0.1`
   📋 แปะบรรทัด `LISTENING`
6. **ถ้า error:** ไม่มี output = container ไม่ได้รัน ดูขั้นที่ 6

#### ขั้นที่ 20: ชื่อโปรเซสที่ถือ port 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าตัวส่งต่อ port ของ Docker Desktop ชื่ออะไร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง (เปลี่ยน `12345` เป็น PID จากขั้นที่ 19):**
   ```cmd
   tasklist /fi "PID eq 12345"
   ```
4. **อธิบาย:** `tasklist` = รายการโปรเซสของ Windows · `/fi "PID eq 12345"` = กรองเฉพาะ PID นี้ (`eq` = เท่ากับ) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (บน Windows คาดว่า ยังไม่ยืนยัน):** บรรทัดเดียว ชื่อน่าจะเป็น `com.docker.backend.exe` หรือ `wslrelay.exe`
   📋 แปะชื่อโปรเซส
6. **ถ้า error:** `INFO: No tasks are running which match` = PID พิมพ์ผิด ดูเลขจากขั้นที่ 19 อีกครั้ง

#### ขั้นที่ 21: port ชนกัน (ตั้งใจให้ error)

1. **ทำไปเพื่ออะไร:** เห็นข้อความ error ตอนเลข port ฝั่ง Windows ถูกใช้แล้ว ซึ่งจะเจอบ่อยกับ 8080 และ 9119
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker run --rm --name lesson14-clash -p 127.0.0.1:8714:80 alpine:3.24.4 true
   ```
4. **อธิบาย:** สร้าง container ชั่วคราว `lesson14-clash` ที่ขอ `127.0.0.1:8714` ซ้ำกับ `open` · `-p` = แบบเดียวกับ `ports:` ใน compose · `true` = คำสั่งที่จบทันที · `--rm` = ลบทิ้งเอง · เปลี่ยนอะไร: ไม่เปลี่ยน (container สร้างไม่สำเร็จและถูกลบ)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตัดกลาง):**
   ```text
   docker: Error response from daemon: failed to set up container networking: driver failed programming external connectivity on endpoint lesson14-clash (...): Bind for 127.0.0.1:8714 failed: port is already allocated
   ```
   ผลจริงบน Windows (2026-12-04) ข้อความเดียวกันทุกคำ (`Bind for 127.0.0.1:8714 failed: port is already allocated`) · ทางแก้: เปลี่ยนเลข**ซ้าย** (ฝั่ง Windows) เลขขวาไม่ต้องเปลี่ยน · เช็กว่าไม่มีของค้าง: `docker ps -a --filter name=lesson14-clash` ต้องเหลือแค่หัวตาราง
6. **ถ้า error:** ไม่มี error = `open` ไม่ได้รันอยู่ ดูขั้นที่ 6 · ถ้า `docker ps -a --filter name=lesson14-clash` ยังมีแถว (สถานะ `Created`) = ลบด้วย `docker rm lesson14-clash` (`docker compose down` ไม่ลบให้ เพราะไม่ใช่ของ project)

#### ขั้นที่ 22: เปลี่ยนเลข port ฝั่ง Windows

1. **ทำไปเพื่ออะไร:** ใช้ตัวแปร `OPEN_PORT` (บท 12) ย้ายประตูไปที่ 8724 โดยไม่แก้ไฟล์
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   set OPEN_PORT=8724
   ```
4. **อธิบาย:** `set ชื่อ=ค่า` = ตั้งตัวแปรใน CMD หน้าต่างนี้ (ไม่มีช่องว่างรอบ `=` และ**อย่าให้มีช่องว่างท้ายบรรทัด** CMD จะนับเป็นส่วนของค่า) · compose แทน `${OPEN_PORT:-8714}` ด้วย 8724 · เปลี่ยนอะไร: ตัวแปรของหน้าต่าง CMD นี้เท่านั้น · undo: `set OPEN_PORT=` (ขั้นที่ 25)
5. **ผลที่ควรเห็น:** ไม่มี output · `echo %OPEN_PORT%` ได้ `8724`
6. **ถ้า error:** `echo` ได้ `%OPEN_PORT%` = พิมพ์ผิด ลองใหม่

#### ขั้นที่ 23: สร้าง open ใหม่ด้วย port ใหม่ 📋

1. **ทำไปเพื่ออะไร:** ให้ compose สร้าง `open` ใหม่ เพราะ port เปลี่ยนตอน `restart` ไม่ได้ (เหมือน env ในบท 12)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** compose เห็นว่า config ของ `open` เปลี่ยน จึง `Recreate` เฉพาะตัวนั้น `closed`/`client` เหมือนเดิม · ตามด้วย `curl http://127.0.0.1:8724` จะได้ `hello from open` · เปลี่ยนอะไร: `open` เป็น container ใหม่ ประตูย้ายจาก 8714 ไป 8724
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson14-open-1 Recreated
    Container lesson14-open-1 Started
   ```
   แล้ว `docker compose port open 80` ได้ `127.0.0.1:8724`
   📋 แปะผลของ `docker compose port open 80`
6. **ถ้า error:** port 8724 ก็ชน = `set OPEN_PORT=8734` แล้วรันใหม่

#### ขั้นที่ 24: ปิด project

1. **ทำไปเพื่ออะไร:** เก็บกวาดของ `lesson14` ทั้งหมด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   docker compose down
   ```
4. **อธิบาย:** ลบ container 3 ตัวและ network `lesson14_default` (ไม่มี volume ในบทนี้) · ไม่แตะ network อื่นในเครื่อง · เปลี่ยนอะไร: ประตู 8724 และ 8715 บน Windows ปิด
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ลำดับอาจสลับ):**
   ```text
    Container lesson14-open-1 Removed
    Container lesson14-client-1 Removed
    Container lesson14-closed-1 Removed
    Network lesson14_default Removed
   ```
   เช็กซ้ำ: `docker network ls --filter name=lesson14` เหลือแค่หัวตาราง
6. **ถ้า error:** `network ... has active endpoints` = ยังมี container ค้าง แปะ `docker ps -a --filter name=lesson14` กลับมา

#### ขั้นที่ 25: ล้างตัวแปร

1. **ทำไปเพื่ออะไร:** คืนค่า `OPEN_PORT` ไม่ให้ค้างในหน้าต่างนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   set OPEN_PORT=
   ```
4. **อธิบาย:** `=` แล้วไม่ใส่ค่า = ลบตัวแปร · ปิดหน้าต่าง CMD ก็หายเหมือนกัน · เปลี่ยนอะไร: ตัวแปรของหน้าต่างนี้
5. **ผลที่ควรเห็น:** ไม่มี output · `echo %OPEN_PORT%` ได้ `%OPEN_PORT%`
6. **ถ้า error:** ไม่มี

#### ขั้นที่ 26: กลับไปที่ root ของ repo

1. **ทำไปเพื่ออะไร:** เตรียมดูไฟล์ของ upstream
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\14-network`
3. **คำสั่ง:**
   ```cmd
   cd ..\..
   ```
4. **อธิบาย:** `..` = ถอยขึ้นหนึ่งชั้น สองครั้ง · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy>`
6. **ถ้า error:** prompt ไม่ตรง = ใช้ `cd /d D:\hermes-learn\hermes-anatomy`

#### ขั้นที่ 27: หา port ของ Hermes ในไฟล์ compose ของ Windows 📋

1. **ทำไปเพื่ออะไร:** เห็นสองเงื่อนไขของบทนี้ในไฟล์ของ Hermes เอง (`ports:` + `--host 0.0.0.0`)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /c:"9119" upstream\hermes-agent\docker-compose.windows.yml
   ```
4. **อธิบาย:** `findstr` = หาข้อความในไฟล์ · `/n` = แสดงเลขบรรทัด · `/c:"9119"` = หาคำนี้ · บรรทัด 37 = publish ที่ `127.0.0.1` ของ Windows · บรรทัด 38 = สั่ง dashboard ฟัง `0.0.0.0` ใน container (แบบ `open`) ส่วน `--insecure` ไม่มีผลแล้ว (`hermes_cli/subcommands/dashboard.py:20-25`) ต้องมีระบบ login (บท 25) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
   37:      - "127.0.0.1:9119:9119"
   38:    command: ["dashboard", "--host", "0.0.0.0", "--port", "9119", "--no-open", "--insecure"]
   ```
   📋 แปะ 2 บรรทัดนี้
6. **ถ้า error:** `FINDSTR: Cannot open` = submodule ว่าง รัน `git submodule update --init`

#### ขั้นที่ 28: ค่าเริ่มต้นของ dashboard ใน image 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า image ของ Hermes ตั้ง dashboard ให้ฟัง `0.0.0.0` เอง ถ้าเปิดด้วย `HERMES_DASHBOARD=1`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /c:"dash_" upstream\hermes-agent\docker\s6-rc.d\dashboard\run
   ```
4. **อธิบาย:** `${HERMES_DASHBOARD_HOST:-0.0.0.0}` = ใช้ค่าจาก env ถ้ามี ไม่มีใช้ `0.0.0.0` (แบบ `${VAR:-default}` ของบท 12 แต่เป็น shell ใน container) · เทียบกับ `hermes dashboard` ปกติที่ default `127.0.0.1` (`hermes_cli/subcommands/dashboard.py:19`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:**
   ```text
   28:dash_host="${HERMES_DASHBOARD_HOST:-0.0.0.0}"
   29:dash_port="${HERMES_DASHBOARD_PORT:-9119}"
   52:[ "$(id -u)" = 0 ] || exec hermes dashboard --host "$dash_host" --port "$dash_port" --no-open
   54:    --host "$dash_host" --port "$dash_port" --no-open
   ```
   📋 แปะบรรทัด 28-29
6. **ถ้า error:** `FINDSTR: Cannot open` = path ผิด (ใช้ `\` ทั้งหมด) หรือ submodule ว่าง

## 6. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-13 · รายละเอียด 6 ส่วนครบในหน้าเว็บหัวข้อ 7 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน Claude อัปเดต PR เดิม แล้วค่อย merge**

1. **ดูเว็บบท 14 ก่อน merge:** `docker compose up -d` แล้วเปิด `http://127.0.0.1:8080/lessons/14-port-network.html` (ถ้าตั้ง `WEB_PORT` ไว้ ใช้เลขนั้น) · บนเครื่อง: มี container `hermes-anatomy-web-1` · GitHub: ไม่เปลี่ยน
2. **ดึงการแก้ล่าสุดของ PR:** `git pull` (บน branch ของ PR) · บนเครื่อง: ได้ commit ผลจริงจาก Windows
3. **เช็ก build ของ PR:** `gh pr checks 36` ต้องเห็น `build` `pass`
4. **merge:** `gh pr merge 36 --merge` · GitHub: `main` ได้บท 14 · undo: ปุ่ม Revert ในหน้า PR
5. **กลับ main:** `git switch main`
6. **ดึงของล่าสุด:** `git pull`
7. **submodule:** `git submodule update --init` (หมุดไม่เปลี่ยน ไม่มี output)
8. **เช็ก:** `git log --oneline -5` บนสุดเป็น `Merge pull request #36 ...` และ `git status` = clean
9. **ติด tag:** `gh release create lesson-14 --target main --title "Lesson 14" --generate-notes` · undo: `gh release delete lesson-14 --cleanup-tag`
10. **สร้าง /v/14/ (หลังติด tag):** `gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main`
11. **ปิดเว็บ:** `docker compose down`

## 7. Checklist

- [ ] `docker compose ps` เห็น `127.0.0.1:8714->80/tcp` และ `127.0.0.1:8715->80/tcp` 📋
- [ ] `curl http://127.0.0.1:8714` และเบราว์เซอร์ได้ `hello from open` 📋
- [ ] `curl http://127.0.0.1:8715` error เพราะ `closed` ฟังแค่ `127.0.0.1` ของตัวเอง 📋
- [ ] `exec closed wget http://127.0.0.1` ได้ `hello from closed` 📋
- [ ] `exec closed netstat -tln` เห็น `127.0.0.1:80` (ส่วน `open` เป็น `0.0.0.0:80`) 📋
- [ ] `exec client wget http://open` ได้ · `http://closed` และ `127.0.0.1:8714` ไม่ได้ 📋
- [ ] `nslookup open` และ `docker network inspect` เห็น IP ของแต่ละตัว 📋
- [ ] `host.docker.internal:8714` จาก container 📋
- [ ] `netstat` + `tasklist` รู้ชื่อโปรเซสที่ถือ port 📋
- [ ] เห็น error port ชน และย้ายไป 8724 ได้ 📋
- [ ] `down` แล้วไม่เหลือของ `lesson14`
- [ ] เจอ `127.0.0.1:9119:9119` และ `dash_host="${HERMES_DASHBOARD_HOST:-0.0.0.0}"` 📋
- [ ] ตอบ quiz ครบ
- [ ] แปะผล 📋 ทั้งหมดในข้อความเดียว → Claude อัปเดต PR → merge PR #36, ติด tag `lesson-14`, รัน `gh workflow run pages.yml`

## 8. Quiz

1. `"127.0.0.1:8714:80"` หมายถึงอะไร → **ประตู `127.0.0.1:8714` บน Windows ส่งต่อเข้า port 80 ใน container** และเปิดได้จากเครื่องนี้เท่านั้น
2. ทำไม `closed` มี `ports:` แล้วยังเปิดจาก Windows ไม่ได้ → **โปรแกรมฟังที่ `127.0.0.1` ของ container เอง** request ที่ Docker ส่งมาทาง IP ของ container จึงไม่มีใครรับ ต้องฟัง `0.0.0.0` (เหตุผลของ `--host 0.0.0.0` ที่ `docker-compose.windows.yml:38`)
3. container `client` อยากเรียกเว็บใน `open` ต้องใช้ URL อะไร → **`http://open` (ชื่อ service, port ใน container 80)** ไม่ใช่ `127.0.0.1:8714` ซึ่งเป็นของ Windows และไม่ต้องมี `ports:`
4. Hermes ใน container ต้องเรียก Ollama ที่รันบน Windows port 11434 ใช้ URL อะไร → **`http://host.docker.internal:11434`** เพราะ `localhost` ใน container คือ container เอง (docs `docker.md:1055`)
5. ทำไมเราใส่ `127.0.0.1:` หน้า `9119:9119` เสมอ → **ถ้าไม่ใส่ Docker ฟัง `0.0.0.0` บน Windows เครื่องอื่นใน LAN เปิด dashboard ได้** ซึ่งเก็บ API key (`docker-compose.yml:14-17`)

## 9. คำถามค้าง

- ผู้เรียนรันผ่านทุกขั้นแล้ว ยังไม่ได้แปะค่าละเอียดของ: error ของ `curl` ที่ 8715, `host.docker.internal:8714` (ไปถึง port ที่ผูก `127.0.0.1` ได้ไหม), ชื่อโปรเซสที่ถือ port
- docs `docker.md:71-75` กับ `-p 8642:8642`: จากโค้ด API server ฟัง `127.0.0.1` เป็นค่าเริ่มต้น จึงต้องตั้ง `API_SERVER_HOST=0.0.0.0` ด้วย ยังไม่ได้รัน gateway จริง จะยืนยันในบท 62 (API server)
- ค่าละเอียดที่ค้างจากบท 13: ชนิดระบบไฟล์ของ `/shared` (บท 13 ขั้นที่ 10) และ log inotify เมื่อแก้ไฟล์จาก Windows (บท 13 ขั้นที่ 19)

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 10. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| port | เลขช่องทางเข้าโปรแกรมบนเครื่อง เช่น `8080` ของเว็บบทเรียน `9119` ของ dashboard โปรแกรมหนึ่ง "ฟัง" หนึ่ง port | เหมือนเลขห้องในตึก ที่อยู่ (IP) พาไปถึงตึก เลขห้อง (port) พาไปถึงคนที่ต้องการ |
| localhost / `127.0.0.1` | ที่อยู่ที่หมายถึง "เครื่องตัวเอง" ใน CMD คือ Windows แต่ใน container คือตัว container เอง จึงมี localhost หลายตัว | เหมือนคำว่า "บ้านฉัน" ใครพูดก็หมายถึงบ้านของคนพูด ไม่ใช่บ้านเดียวกัน |
| `0.0.0.0` (ฟังทุก interface) | โปรแกรมที่ฟังที่ `0.0.0.0` รับการเชื่อมต่อจากทุกทาง ส่วนที่ฟัง `127.0.0.1` รับเฉพาะจากในเครื่อง (หรือใน container) เดียวกัน | เปิดทุกประตูบ้านรับแขก เทียบกับเปิดแค่ประตูในบ้านให้คนในครอบครัว |
| publish port (`ports:`) | บรรทัด `"127.0.0.1:8714:80"` เปิดประตูบน Windows แล้วส่งต่อเข้า port ใน container ใส่ `127.0.0.1` ไว้หน้าสุดเสมอ จะได้ไม่เปิดให้เครื่องอื่นใน Wi-Fi | เหมือนพนักงานต้อนรับหน้าตึกที่รับแขกจากถนนแล้วพาไปส่งห้องข้างใน |
| network (`<project>_default`) | สวิตช์เสมือนที่ compose สร้างให้ทุก project container ใน network เดียวกันเรียกหากันด้วยชื่อ service ได้ ไม่ต้องใช้ `ports:` | เหมือนสายโทรศัพท์ภายในออฟฟิศ โทรหากันด้วยเบอร์ภายใน ไม่ต้องออกสายนอก |
| DNS ของ Docker (ชื่อ service) | Docker ตอบชื่อ service (เช่น `open`) เป็น IP ของ container นั้น ให้ container อื่นใน network เดียวกันหาเจอ | เหมือนสมุดรายชื่อพนักงาน เรียกชื่อแล้วได้เบอร์ภายในทันที |
| `host.docker.internal` | ชื่อพิเศษของ Docker Desktop ที่ชี้จาก container กลับไปหาเครื่อง Windows ใช้เมื่อโปรแกรมใน container ต้องคุยกับโปรแกรมบน Windows | เหมือนปุ่ม "โทรหาแผนกต้อนรับ" ในห้องพักโรงแรม กดแล้วถึงล็อบบี้เสมอ |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [compose project](11-compose-basics.md) (บท 11)
<!-- glossary:end -->
