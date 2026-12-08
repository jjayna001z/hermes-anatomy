# บท 09: รันเว็บบทเรียนผ่าน Docker และ workflow PR ท้ายบท

- Phase 0: เตรียมเครื่อง · anatomy: `site`, `docker` · shell: CMD, เบราว์เซอร์ · issue [#22](https://github.com/jjayna001z/hermes-anatomy/issues/22) · PR #23
- หน้าเว็บ: `site/lessons/09-run-site.html` (ล่าสุด) และ `/v/09/` (snapshot หลังติด tag `lesson-09`)
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

บทนี้เปิดเว็บบทเรียนจากเครื่องตัวเองครั้งแรก: Node อยู่ใน container `web` (image `node:22-alpine` ล็อก digest ที่ pull ไว้แล้ว) ไม่ได้ลงบน Windows
แล้วใช้มันลองของใน PR ก่อน merge: `gh pr checkout` เปลี่ยนไฟล์บน D: แล้วกด refresh เห็นบทใหม่ทันทีโดยไม่ต้อง restart container
เป็นการซ้อมใหญ่ของสิ่งที่จะทำกับ Hermes ในบท 20 (compose.yaml, port 127.0.0.1, bind mount จาก D:)

> **ยืนยันบน Windows แล้ว:** ขั้นที่ 1, 3 (`source: D:\hermes-learn\hermes-anatomy`), 4, 5 (`Up 7 seconds`, `127.0.0.1:8080->8080/tcp`), 6 (เปิดเว็บได้), 8 (check ผ่าน)
> ขั้นอื่น **ยังไม่ได้ทดสอบบน Windows** · output เป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux วันที่ 2026-12-03) ยกเว้นที่เขียนว่าตัวอย่าง · path ใน cloud เป็น `/home/user/...` บน Windows จะเป็น `D:\hermes-learn\...`
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก หรือพิมพ์ "ผ่าน" · ต้องเปิด Docker Desktop ก่อน (ไอคอนวาฬที่ taskbar ขึ้น Engine running)

## 1. ภาพรวม

1. `docker compose` อ่าน `compose.yaml` ในโฟลเดอร์ปัจจุบัน เห็น service ปกติ 1 ตัวคือ `web` ส่วน `check` กับ `build` มี `profiles: ["tools"]` จึงไม่ถูกเปิดตอน `up` (เรียกเองด้วย `run --rm`)
2. `x-node: &node` = ค่าร่วม (image + `working_dir`) ตั้งชื่อ anchor `&node` แล้วแต่ละ service ดึงไปใช้ด้วย `<<: *node` (ไม่ต้องพิมพ์ digest ยาวซ้ำ 3 ที่) · ชื่อที่ขึ้นต้นด้วย `x-` compose ไม่ถือเป็น service
3. `up -d` ให้ engine สร้าง network `hermes-anatomy_default` และ container `hermes-anatomy-web-1` (ชื่อ = `name:` ของโปรเจกต์ + service + เลขลำดับ) แล้วรัน `node scripts/serve.mjs`
4. bind mount `./:/repo:ro` = `.` คือโฟลเดอร์ที่มี `compose.yaml` (`D:\hermes-learn\hermes-anatomy`) ↔ `/repo` ใน container · `:ro` = อ่านอย่างเดียว (ผลจริงจาก cloud: `touch: /repo/x: Read-only file system`) · บน Windows mount นี้เป็น `9p` (`aname=drvfs`) ตามที่เห็นในบท 07
5. port `127.0.0.1:${WEB_PORT:-8080}:8080` = ฝั่ง Windows ฟังที่ `127.0.0.1` port 8080 (หรือค่าใน `WEB_PORT`) ส่งต่อเข้า port 8080 ใน container · `127.0.0.1` = เปิดเฉพาะเครื่องนี้ เครื่องอื่นในวง Wi-Fi เปิดไม่ได้
6. `serve.mjs` ฟังที่ `0.0.0.0:8080` **ใน container** (ต้องฟังทุก interface ของ container ไม่งั้น Docker ส่งต่อเข้ามาไม่ได้) แล้วอ่านไฟล์จาก `/repo/site` ใหม่ทุก request ส่ง `Cache-Control: no-store` ไฟล์บน D: เปลี่ยนเมื่อไร กด refresh ก็เห็นทันที ไม่ต้อง restart (ไม่ได้อาศัย file watch จึงไม่ติดข้อจำกัดของ 9p เรื่อง inotify)
7. `resolveRequest()` แปลง URL เป็น path และกันไม่ให้หลุดออกนอก `site/` (เช่น `/../compose.yaml` ได้ 404 ไม่ใช่ไฟล์)
8. ป้ายบนแถบบนของเว็บบอกโหมด: `dev server บนเครื่อง` (มาจาก `site/assets/config.js` ที่ยังไม่ผ่าน build) · บน GitHub Pages เป็นเวอร์ชันล่าสุด หรือ snapshot `/v/NN/`

ผลจริงจาก cloud:

```text
$ docker compose up -d
 Network hermes-anatomy_default Created
 Container hermes-anatomy-web-1 Started
$ docker compose ps
NAME                   IMAGE                       COMMAND                  SERVICE   CREATED         STATUS         PORTS
hermes-anatomy-web-1   node:22-alpine@sha256:...   "docker-entrypoint.s…"   web       3 seconds ago   Up 2 seconds   127.0.0.1:8080->8080/tcp
$ docker compose logs web
web-1  | hermes-anatomy dev server: เสิร์ฟ /repo/site
web-1  | 2026-12-03T09:31:14.295Z GET /lessons/08-clone.html → 200 (1ms)
web-1  | 2026-12-03T09:31:14.301Z GET /nope → 404 (1ms)
web-1  | 2026-12-03T09:31:14.306Z GET /lessons → 301 (0ms)
```

เปิดหน้า Timeline หนึ่งครั้ง เบราว์เซอร์ขอไฟล์ 6 ตัว (ผลจริงจาก Chromium ใน cloud): `/`, `assets/style.css`, `assets/config.js`, `assets/site.js`, `data/lessons.json`, `data/anatomy.json` ทุกตัวได้ 200

## 2. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `name` | string | ชื่อโปรเจกต์ compose ใช้นำหน้าชื่อ container และ network (`hermes-anatomy`) | ผู้ดูแล repo | `docker compose` | ไม่มี | `D:\hermes-learn\hermes-anatomy\compose.yaml` |
| `services.web.volumes` | list `ต้นทาง:ปลายทาง:โหมด` | `./:/repo:ro` → หลัง `config` เป็น `source: D:\hermes-learn\hermes-anatomy`, `target: /repo`, `read_only: true` | ผู้ดูแล repo | `docker compose`, engine | `/repo` | `D:\hermes-learn\hermes-anatomy` |
| `services.web.ports` | string `IP:port เครื่อง:port container` | `127.0.0.1:${WEB_PORT:-8080}:8080` | ผู้ดูแล repo | `docker compose`, engine | port 8080 | ไม่มี (อยู่ที่ Docker Desktop) |
| `WEB_PORT` | ตัวแปร environment ของ CMD (ไม่บังคับ) | port ฝั่ง Windows ถ้าไม่ตั้ง = 8080 | ผู้เรียน (`set WEB_PORT=8081`) | `docker compose` ตอนแทนค่า `${...}` | ไม่มี | ไม่มี (อยู่ในหน้าต่าง CMD นั้นเท่านั้น) |
| `profiles` | list | `["tools"]` = ไม่เปิดตอน `up` เรียกด้วย `run` | ผู้ดูแล repo | `docker compose` | ไม่มี | `compose.yaml` |
| `PORTS` ของ `compose ps` | string | `127.0.0.1:8080->8080/tcp` = จับคู่ที่ engine ทำจริง | engine | ผู้เรียน | ไม่มี | ไม่มี |
| log ของ `serve.mjs` | ข้อความ บรรทัดละ request | `เวลา(UTC) METHOD URL → code (ms)` | `scripts/serve.mjs` (stdout) | `docker compose logs` | ไม่เป็นไฟล์ (engine เก็บ) | ไม่มี |
| `config.js` | JS (`window.HERMES_ANATOMY`) | `mode` = dev / latest / snapshot, commit ที่ปักหมุด | ผู้ดูแล repo, `build.mjs` เขียนทับใน `dist` | `site.js` ในเบราว์เซอร์ | `/repo/site/assets/config.js` | `site\assets\config.js` |
| `dist\` | โฟลเดอร์ | เว็บที่ build แล้ว (29 ไฟล์ใน cloud) อยู่ใน `.gitignore` | `docker compose run --rm build` | เปิดดูเฉย ๆ | `/repo/dist` | `D:\hermes-learn\hermes-anatomy\dist` |

## 3. อ้างอิงโค้ด

repo นี้:
- `compose.yaml` = service `web` / `check` / `build`, anchor `x-node`, `profiles: ["tools"]`, `./:/repo:ro`, `"127.0.0.1:${WEB_PORT:-8080}:8080"` (บทนี้เพิ่ม `WEB_PORT`)
- `scripts/serve.mjs` `resolveRequest()` = `path.posix.normalize` แล้วเช็กว่าขึ้นต้นด้วย root · `HOST` default `0.0.0.0` (คอมเมนต์บอกเหตุผล) · `Cache-Control: no-store`
- `scripts/check.mjs` `runChecks()` และ `scripts/build.mjs` `build()` = build เรียก check ก่อน ถ้าไม่ผ่านไม่ build

upstream (a6d60eda):
- `docker-compose.windows.yml:5-6` "Removes `network_mode: host` (not supported on Docker Desktop for Windows)" และ "Uses explicit port mappings instead" = เหตุผลเดียวกับที่ compose ของเราใช้ `ports:`
- `docker-compose.windows.yml:18` `${USERPROFILE}/.hermes:/opt/data` = compose แทนค่าตัวแปรจาก environment ของ Windows กลไกเดียวกับ `${WEB_PORT}`
- `docker-compose.windows.yml:37` `"127.0.0.1:9119:9119"` = dashboard ของ Hermes เปิดเฉพาะเครื่องนี้ รูปแบบเดียวกับ `127.0.0.1:8080:8080`
- `docker-compose.yml:14-17` Security notes: dashboard bind 127.0.0.1 เพราะเก็บ API key ห้าม `--insecure --host 0.0.0.0` (บท 25)
- `docker-compose.yml:73-74` `HERMES_UID=${HERMES_UID:-10000}` = ไวยากรณ์ `${ตัวแปร:-ค่าdefault}` แบบเดียวกับ `WEB_PORT`

## 4. ขั้นตอนบนเครื่องผู้เรียน

**ยังไม่ได้ทดสอบบน Windows** ทุกขั้น · CMD ธรรมดา (Win+R → `cmd`) · เปิด Docker Desktop รอจน Engine running ก่อน

#### ขั้นที่ 1: ไปที่ repo และอัปเดต main (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** ให้คำสั่ง docker compose เจอ `compose.yaml` และไฟล์ล่าสุดของ `main`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ (หลัง `cd` อยู่ที่ `D:\hermes-learn\hermes-anatomy`)
3. **คำสั่ง:**
   ```cmd
   cd /d D:\hermes-learn\hermes-anatomy
   ```
   ```cmd
   git switch main
   ```
   ```cmd
   git pull
   ```
4. **อธิบาย:** `cd /d` = ย้ายไดรฟ์และโฟลเดอร์ · `git switch main` = กลับสายหลัก (ถ้าค้างอยู่ที่ branch ของ PR บท 08) · `git pull` = ดึง commit ใหม่จาก GitHub · เปลี่ยนอะไร: ไฟล์ในโฟลเดอร์ตาม `main` · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** prompt `D:\hermes-learn\hermes-anatomy>` · `Already on 'main'` หรือ `Switched to branch 'main'` · `Already up to date.` (ผลจริงจาก cloud)
6. **ถ้า error:** `cannot find the path` = ยังไม่ clone (บท 08) · `Your local changes ... would be overwritten` = มีไฟล์แก้ค้าง แปะ `git status`

#### ขั้นที่ 2: เช็ก compose และอ่าน compose.yaml

1. **ทำไปเพื่ออะไร:** ยืนยันว่ามี compose และเห็นด้วยตาว่า service ทั้ง 3 ตัวตั้งค่าอะไรไว้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   docker compose version
   ```
   ```cmd
   type compose.yaml
   ```
4. **อธิบาย:** `docker compose` = plugin ของ docker ที่อ่านไฟล์ compose (มากับ Docker Desktop) · `version` = แสดงเวอร์ชัน · `type` = พิมพ์ไฟล์ (หรือเปิดใน VS Code: `code compose.yaml`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** `Docker Compose version v2.x.x-desktop.x` (ตัวอย่าง: cloud ได้ `v5.7.1` ไม่ใช่ Desktop) และเนื้อไฟล์ที่มี `services:` `web:` `check:` `build:`
6. **ถ้า error:** `'docker' is not recognized` = เปิด CMD ใหม่หลังติดตั้ง Docker Desktop (บท 07) · ภาษาไทยในคอมเมนต์เป็นตัวแปลก = เรื่องฟอนต์ของ CMD ไฟล์ไม่เสีย เปิดด้วย VS Code แทน

#### ขั้นที่ 3: ดู compose.yaml หลังแทนค่าแล้ว 📋 (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** เห็นว่า `./` กลายเป็น path จริงบน D: และ `${WEB_PORT:-8080}` กลายเป็น 8080
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   docker compose config
   ```
4. **อธิบาย:** `config` = อ่าน `compose.yaml` แทนค่าตัวแปร ขยาย anchor (`<<: *node`) แปลง path สัมพัทธ์เป็นเต็ม แล้วพิมพ์ผลลัพธ์ ยังไม่สร้างอะไร · แสดงเฉพาะ `web` เพราะอีก 2 ตัวอยู่ใน profile `tools` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตัดบางส่วน):**
   ```text
   name: hermes-anatomy
   services:
     web:
       command:
         - node
         - scripts/serve.mjs
       image: node:22-alpine@sha256:1314fb30ec37592d5845e5a160d522c0e680972aa534549940b8d73bde88481a
       volumes:
         - type: bind
           source: /home/user/hermes-anatomy
           target: /repo
           read_only: true
       working_dir: /repo
       ports:
         - mode: ingress
           host_ip: 127.0.0.1
           target: 8080
           published: "8080"
           protocol: tcp
   ```
   ผลจริงจากเครื่องผู้เรียน: `source: D:\hermes-learn\hermes-anatomy` และมีบรรทัดเพิ่ม `bind:` / `create_host_path: true` (ถ้าไม่มีโฟลเดอร์ต้นทาง Docker สร้างให้ ไม่มีใน cloud เพราะ Compose คนละเวอร์ชัน)
6. **ถ้า error:** `no configuration file provided: not found` = ไม่ได้อยู่ในโฟลเดอร์ที่มี `compose.yaml` · `yaml: line N: ...` = ไฟล์ถูกแก้จนพัง กู้ด้วย `git restore compose.yaml`

#### ขั้นที่ 4: เอาบท 09 จาก PR มาไว้ในเครื่อง (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** ให้เว็บบนเครื่องมีหน้าบท 09 ที่ยังไม่ได้ merge (ลองของก่อน merge)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 23
   ```
4. **อธิบาย:** ดึง branch ของ PR #23 มาเป็น branch ในเครื่องแล้วสลับไป (ผ่านบน Windows แล้วในบท 08) · เปลี่ยนอะไร: บนเครื่องไฟล์บท 09 ปรากฏ · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่าง):** `Switched to a new branch 'claude/project-thread-d9ko67'` · `dir notes` เห็น `09-run-site.md`
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`

#### ขั้นที่ 5: เปิด container web 📋 (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** สร้างและเริ่ม container ที่เสิร์ฟเว็บบทเรียน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d
   ```
   ```cmd
   docker compose ps
   ```
4. **อธิบาย:** `up` = สร้าง network + container ตาม `compose.yaml` แล้วเริ่ม · `-d` = detached รันเบื้องหลัง หน้าต่างไม่ค้าง · image มีในเครื่องแล้ว (pull ไว้ในบทก่อน) จึงไม่ดาวน์โหลด · `ps` = container ของโปรเจกต์นี้และสถานะ · เปลี่ยนอะไร: บน Docker Desktop เกิด container `hermes-anatomy-web-1` (เห็นในแท็บ Containers) · ไฟล์บน D: ไม่เปลี่ยน (`:ro`)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Network hermes-anatomy_default Created
    Container hermes-anatomy-web-1 Started
   ```
   ```text
   NAME                   IMAGE                       COMMAND                  SERVICE   CREATED         STATUS         PORTS
   hermes-anatomy-web-1   node:22-alpine@sha256:...   "docker-entrypoint.s…"   web       3 seconds ago   Up 2 seconds   127.0.0.1:8080->8080/tcp
   ```
   ผลจริงจากเครื่องผู้เรียน: `Up 7 seconds` และ `127.0.0.1:8080->8080/tcp` ตรงกับ cloud
6. **ถ้า error:** `error during connect: ... dockerDesktopLinuxEngine ... cannot find the file specified` = Docker Desktop ยังไม่เปิด/ยังไม่ Engine running รอแล้วรันใหม่ · `Bind for 127.0.0.1:8080 failed: port is already allocated` หรือ `address already in use` (cloud) หรือ `Ports are not available` = มีโปรแกรมอื่นใช้ 8080 ทำขั้นที่ 9 · STATUS เป็น `Exited` = แปะ `docker compose logs web` · undo: `docker compose down`

#### ขั้นที่ 6: เปิดเว็บในเบราว์เซอร์ 📋 (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** ดูเว็บบทเรียนที่เสิร์ฟจากเครื่องตัวเอง
2. **เปิดที่ไหน:** [เบราว์เซอร์] (Edge/Chrome) ช่อง address
3. **คำสั่ง:**
   ```text
   http://127.0.0.1:8080/
   ```
4. **อธิบาย:** `http://` (ไม่ใช่ https เพราะ dev server ไม่มีใบรับรอง) · `127.0.0.1` = เครื่องตัวเอง (เหมือน `localhost`) · `:8080` = port ที่ Docker Desktop ฟังให้ · `/` = หน้า Timeline (`site/index.html`) · จากนั้นคลิกบท 09 หรือเปิด `http://127.0.0.1:8080/lessons/09-run-site.html` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** หน้า Learning Timeline ป้ายบนแถบบนเป็น `dev server บนเครื่อง` และกล่อง "ตอนนี้อยู่บท 09 ..." (เพราะอยู่บน branch ของ PR) ภาพจริงจาก Chromium ใน cloud ตอนอยู่บน `main`: "ตอนนี้อยู่บท 08" ผู้เรียนเปิดหน้าบท 09 ได้แล้ว
6. **ถ้า error:** `This site can't be reached` / `ERR_CONNECTION_REFUSED` = container ไม่ได้รัน ดู `docker compose ps` · ใส่ `https://` = เปิดไม่ได้ ใช้ `http://` · `404 ไม่พบไฟล์` = URL ผิด หรือยังไม่ได้ `gh pr checkout` (ขั้นที่ 4) · ใช้ `WEB_PORT` (ขั้นที่ 9) = เปลี่ยน 8080 เป็นเลขนั้น

#### ขั้นที่ 7: ดู log ของ dev server

1. **ทำไปเพื่ออะไร:** เห็นว่าทุก request จากเบราว์เซอร์วิ่งเข้า container จริง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   docker compose logs -f web
   ```
4. **อธิบาย:** `logs` = ข้อความที่ container พิมพ์ (stdout) · `-f` = follow ค้างดูต่อเรื่อย ๆ · `web` = เฉพาะ service นี้ · ระหว่างนี้กด refresh ในเบราว์เซอร์จะเห็นบรรทัดใหม่ · ออกด้วย **Ctrl+C** (หยุดดู log เท่านั้น container ยังรันอยู่) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   web-1  | hermes-anatomy dev server: เสิร์ฟ /repo/site
   web-1  | ฟังที่ 0.0.0.0:8080 ใน container → เปิด http://127.0.0.1:8080/ บน Windows (หรือ port ที่ตั้งใน WEB_PORT)
   web-1  | 2026-12-03T09:31:14.295Z GET /lessons/08-clone.html → 200 (1ms)
   ```
   เวลาใน log เป็น UTC (ตัว `Z`) ช้ากว่าเวลาไทย 7 ชั่วโมง
6. **ถ้า error:** ไม่มีบรรทัด GET = เบราว์เซอร์อาจเปิดคนละ port · Ctrl+C แล้ว container หยุดไปด้วย = ไม่ควรเกิด เช็ก `docker compose ps` แล้ว `up -d` ใหม่

#### ขั้นที่ 8: ตรวจและ build เว็บใน container 📋 (check ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** รันตัวตรวจ (ลิงก์โค้ด, กล่องคำสั่ง 6 ส่วน, secret) และ build แบบเดียวกับที่ GitHub Actions ทำ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   docker compose run --rm check
   ```
   ```cmd
   docker compose run --rm build
   ```
   ```cmd
   dir dist
   ```
4. **อธิบาย:** `run` = สร้าง container ใหม่ของ service นั้นรันครั้งเดียว (ไม่สนใจ profile) · `--rm` = ลบ container ทิ้งเมื่อจบ · `check` = `node scripts/check.mjs` (mount `:ro`) · `build` = `node scripts/build.mjs --out dist` (mount เขียนได้ จึงสร้าง `dist` บน D:) · `dist` อยู่ใน `.gitignore` git จึงไม่สนใจ · เปลี่ยนอะไร: เกิดโฟลเดอร์ `D:\hermes-learn\hermes-anatomy\dist`
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   ตรวจ 11 หน้า, 52 บทใน lessons.json → ผ่าน
   ```
   ```text
   build latest → /repo/dist (29 ไฟล์)
   ```
   `dir dist` เห็น `<DIR>` `assets`, `data`, `flows`, `lessons` และ `index.html` · ผลจริงจากเครื่องผู้เรียน: `ตรวจ 11 หน้า, 52 บทใน lessons.json → ผ่าน` ตรงกับ cloud
6. **ถ้า error:** `คำเตือน: ไม่พบ upstream/hermes-agent` = submodule ยังไม่ init (`git submodule update --init`) · `ผิด: ...` = แปะบรรทัดนั้นกลับมา · undo: `rmdir /s dist` (ตอบ `Y`)

#### ขั้นที่ 9: (ถ้า port 8080 ชน) เปลี่ยน port ฝั่ง Windows

1. **ทำไปเพื่ออะไร:** เปิดเว็บที่ port อื่นโดยไม่ต้องแก้ `compose.yaml`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   set WEB_PORT=8081
   ```
   ```cmd
   docker compose up -d
   ```
4. **อธิบาย:** `set ชื่อ=ค่า` = ตั้งตัวแปร environment ของ CMD **ห้ามเว้นวรรครอบ `=`** มีผลเฉพาะหน้าต่างนี้จนกว่าจะปิด (PowerShell ใช้ `$env:WEB_PORT="8081"`) · compose แทน `${WEB_PORT:-8080}` ด้วย 8081 ฝั่ง container ยังเป็น 8080 · ดูว่าใครใช้ 8080: `netstat -ano | findstr :8080` (`|` = ส่ง output ให้ `findstr` กรอง เลขท้ายบรรทัดคือ PID) · เปลี่ยนอะไร: container ถูกสร้างใหม่ด้วย port ใหม่
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):** `docker compose ps` คอลัมน์ PORTS เป็น `127.0.0.1:8081->8080/tcp` แล้วเปิด `http://127.0.0.1:8081/`
6. **ถ้า error:** ยังเป็น 8080 = พิมพ์ `set WEB_PORT = 8081` (มีวรรค) ผิด ลองใหม่ หรือเปิดหน้าต่างใหม่แล้วลืม set · undo: `set WEB_PORT=` (ว่าง = ลบตัวแปร) แล้ว `docker compose up -d`

## 5. ขั้นตอน GitHub ท้ายบท

[CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · **ปล่อย container `web` รันไว้** เพื่อดูเว็บเปลี่ยนตาม branch · ผลที่ควรเห็นและถ้า error อยู่ในหน้าเว็บหัวข้อ 6 · ข้อ 4, 8, 9 ผ่านบน Windows แล้วในบท 08 ข้ออื่นยังไม่ได้ทดสอบบน Windows

1. `git switch main` = กลับ `main` แล้ว refresh เบราว์เซอร์: Timeline กลับเป็น "ตอนนี้อยู่บท 08" และหน้าบท 09 เป็น 404 (ยังไม่ merge) โดยไม่ได้ restart container
2. `gh pr checks 23` ต้องเห็น `build` `pass`
3. `gh pr merge 23 --merge` = merge บน GitHub (`--squash` / `--rebase` คือทางเลือก) · undo: ปุ่ม Revert ในหน้า PR
4. `git pull` = ดึง `main` ที่มีบท 09 แล้ว refresh เห็นบท 09 อีกครั้ง คราวนี้จาก `main`
5. `git submodule update --init` = หมุดไม่เปลี่ยน ไม่มี output
6. `git log --oneline -5` และ `git status` = บนสุดเป็น `Merge pull request #23`
7. `gh release create lesson-09 --target main --title "Lesson 09" --generate-notes` = tag `lesson-09` บน GitHub · undo: `gh release delete lesson-09 --cleanup-tag`
8. `git fetch --tags` แล้ว `git tag` = เห็น `lesson-00` ... `lesson-09`
9. `git switch --detach lesson-08` แล้ว refresh เบราว์เซอร์ = เห็นเว็บตอนจบบท 08 จากเครื่องตัวเอง (เทียบ `/v/08/` บน GitHub Pages) · `git switch main` กลับ
10. `docker compose down` = หยุดและลบ container + network (image ยังอยู่ ไฟล์บน D: ไม่หาย) เปิดใหม่เมื่อไรก็ `docker compose up -d`
11. `gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main` = build เว็บ + `/v/09/` แล้วบอก Claude ปิด issue #22

## 6. คำถามค้าง

- ยังไม่ยืนยัน: Windows Firewall เด้งถามตอน `up` ครั้งแรกไหม (คาดว่าไม่ เพราะ bind แค่ `127.0.0.1`)
- ยังไม่ยืนยัน: `check` และ `build` บน bind mount 9p จาก D: ใช้เวลาเท่าไร (cloud ext4 < 1 วินาที)
- ยังไม่ยืนยัน: ข้อความ error ตอน port ชนบน Docker Desktop Windows (cloud: `failed to bind host port 127.0.0.1:8080/tcp: address already in use`)
- ยังไม่ยืนยัน: `gh pr merge` ใน repo ที่ clone แล้วจะถามลบ branch หรือไม่ (ค้างจากบท 08)

## 7. Definition of Done

- [x] `notes/09-run-site.md`, หน้า `lessons/09-run-site.html`, flow `flows/09-run-site.json`
- [x] check และ build ผ่าน (ทดสอบใน cloud), `compose.yaml` รองรับ `WEB_PORT`
- [x] ผู้เรียนรันขั้นที่ 3, 5, 6, 8 บน Windows
- [ ] ผู้เรียน merge PR, ติด tag `lesson-09`, `/v/09/` เปิดได้, ปิด issue #22

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 8. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| Docker Compose (`docker compose`) | เครื่องมือที่อ่านไฟล์ `compose.yaml` แล้วสร้าง/เริ่ม/หยุด container ตามที่เขียนไว้ ด้วยคำสั่งสั้น ๆ แทน `docker run` บรรทัดยาว | เหมือนสูตรอาหารที่เขียนไว้ครบ ใครทำตามสูตรก็ได้อาหารรสเดิม ไม่ต้องจำเอง |
| `compose.yaml` (YAML) | ไฟล์ตั้งค่าแบบ YAML (เขียนเป็น `ชื่อ: ค่า` และใช้การย่อหน้าบอกว่าอะไรอยู่ใต้อะไร) บอกว่ามี service อะไร ใช้ image ไหน mount อะไร เปิด port ไหน | เหมือนใบสั่งงานที่มีหัวข้อย่อยเยื้องเข้าไป ย่อหน้าผิดก็เหมือนเขียนข้อย่อยไว้ผิดหัวข้อ |
| service | หนึ่งงานใน `compose.yaml` เช่น `web`, `check`, `build` แต่ละ service สร้าง container ได้ ในคำสั่ง compose ใช้ชื่อ service ไม่ใช่ชื่อ container | เหมือนตำแหน่งงานในร้าน (แคชเชียร์, พ่อครัว) ส่วนคนที่มาทำจริงวันนั้นคือ container |
| profile (`profiles: ["tools"]`) | ป้ายที่ทำให้ service ไม่ถูกเปิดตอน `up` เปิดเฉพาะเมื่อเรียกชื่อตรง ๆ เช่น `docker compose run --rm check` | เหมือนเครื่องมือในกล่องเครื่องมือ ไม่ได้วางบนโต๊ะทุกวัน หยิบออกมาเมื่อจะใช้ |
| YAML anchor (`&node` / `<<: *node`) | ตั้งชื่อให้ก้อนค่าร่วม (`&node`) แล้วให้หลาย service ดึงไปใช้ (`<<: *node`) ไม่ต้องพิมพ์ image และ digest ยาว ๆ ซ้ำหลายที่ | เหมือนตรายางที่ทำไว้ครั้งเดียว แล้วปั๊มลงเอกสารทุกแผ่น |
| digest (`@sha256:...`) | ลายนิ้วมือของ image ที่คำนวณจากเนื้อหา ล็อกด้วย digest แล้วได้ image เดิมเป๊ะเสมอ ต่างจาก tag ที่ถูกย้ายไปชี้ image ใหม่ได้ | tag เหมือนชื่อเมนู "ข้าวผัดพิเศษ" ที่สูตรอาจเปลี่ยน ส่วน digest เหมือนเลขล็อตการผลิตที่บอกตัวจานนั้นเป๊ะ |
| dev server | โปรแกรมเล็ก ๆ (`scripts/serve.mjs`) ที่เปิดเว็บบทเรียนจากไฟล์ในเครื่อง แก้ไฟล์แล้วกด refresh เห็นผลทันที | เหมือนกระจกในห้องแต่งตัว ลองชุดไหนก็เห็นทันที ก่อนออกไปเดินจริง (GitHub Pages) |
| `gh pr checkout` | ดึงไฟล์ของ PR มาไว้บนเครื่อง (สลับไป branch ของ PR) เพื่อลองของจริงก่อน merge | เหมือนขอลองขับรถก่อนซื้อ |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [Node (Node.js)](00-lesson-site.md) (บท 00) · [pull request (PR)](00-lesson-site.md) (บท 00)
<!-- glossary:end -->
