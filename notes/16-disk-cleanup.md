# บท 16: ดูแลพื้นที่: docker system df และลบของแบบปลอดภัย

- Phase 1: พื้นฐาน Docker · anatomy: `docker` · shell: CMD, Docker Desktop UI · issue [#39](https://github.com/jjayna001z/hermes-anatomy/issues/39) · PR #40
- หน้าเว็บ: `site/lessons/16-disk-cleanup.html` (ล่าสุด) และ `/v/16/` (snapshot หลังติด tag `lesson-16`)
- ไฟล์ทดลอง: `labs/16-disk/compose.yaml`, `labs/16-disk/Dockerfile`
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

ทุกอย่างที่ Docker เก็บ (image, container, volume, build cache (ของที่เก็บไว้ให้ build ครั้งต่อไปเร็วขึ้น)) อยู่ในไฟล์ดิสก์เสมือน `docker_data.vhdx` บน C: บทนี้สอนให้ **ดูก่อน** ว่าอะไรกินที่เท่าไรด้วย `docker system df` แล้ว **ลบเฉพาะของที่เราสร้างเอง** โดยระบุชื่อ, label (ป้ายที่ติดไว้กับของใน Docker) หรือ filter (ตัวกรอง) ให้ชัด บทนี้ใช้ project `lesson16` ที่ build image เล็ก ๆ (`lesson16-fat`) แล้วเขียนไฟล์ลงชั้นเขียนได้ของ container 30 MB และลง volume 20 MB เพื่อให้เห็นตัวเลขขยับจริง

> **ยืนยันบน Windows แล้วทุกขั้น** (ผู้เรียนรายงานว่าผ่าน 2026-12-04 ยังไม่ได้แปะค่าละเอียด จึงคงคำว่า "บน Windows คาดว่า" ไว้) · output ที่แสดงเป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3, Compose v5.7.1 บน Linux, containerd image store, 2026-12-04) ตัวเลขบนเครื่องคุณจะรวมของเดิมทั้งหมดในเครื่อง จึงไม่ตรงกับ cloud ขั้นที่ผลบน Windows น่าจะต่างเขียนไว้ว่า "บน Windows คาดว่า"
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก **แปะผลของทุก 📋 รวมในข้อความเดียว** หรือพิมพ์ "ผ่าน" · เปิด Docker Desktop ให้ Engine running ก่อน
> **ปลอดภัยกับของเดิมในเครื่อง:** บทนี้**ลบเฉพาะของที่ชื่อขึ้นต้นด้วย `lesson16`** (image `lesson16-fat` และ `lesson16-copy:lab`, container `lesson16-fat-1`, volume `lesson16_data`, network `lesson16_default`) ด้วยชื่อหรือ `docker compose down` ในโฟลเดอร์ `labs\16-disk` เท่านั้น · ขั้นที่ 5-9 เป็นการ**ดูอย่างเดียว** ไม่ลบอะไร · **ห้ามรันคำสั่ง `prune` ทุกตัวในบทนี้** (หัวข้อ 2 อธิบายอย่างเดียว) เพราะเครื่องคุณมีของโปรเจกต์อื่น (grafana, home-assistant, postgres, hermes-claude, container `hermes` ที่หยุดอยู่ ฯลฯ) ที่ prune จะกวาดไปด้วย · ไม่ดาวน์โหลด image ของ Hermes

## 1. ภาพรวม: ที่ของ Docker อยู่ตรงไหน

```text
Windows (C:)  %LOCALAPPDATA%\Docker\wsl\disk\docker_data.vhdx   ← ไฟล์เดียว ~31 GB (บท 07)
   └─ WSL2 VM: /var/lib/docker
        ├─ Images        layer ของ image (แชร์กันได้)
        ├─ Containers    ชั้นเขียนได้ของแต่ละ container (หายเมื่อลบ/สร้าง container ใหม่)
        ├─ Local Volumes named / anonymous volume (บท 13)
        └─ Build Cache   ผลของแต่ละ RUN ตอน build
Windows (D:)  D:\hermes-learn\...  ← bind mount (บท 13) อยู่นอก Docker: system df ไม่นับ และ prune ไม่แตะ
```

**อ่าน `docker system df`:**

| คอลัมน์ | ความหมาย |
|---|---|
| `TYPE` | Images / Containers / Local Volumes / Build Cache |
| `TOTAL` | จำนวนทั้งหมด |
| `ACTIVE` | จำนวนที่มี container ใช้อยู่ (**container ที่หยุดแล้วก็นับว่าใช้อยู่**) · สำหรับ Containers = กำลังรัน |
| `SIZE` | ที่ใช้บนดิสก์ (layer ที่แชร์กันนับครั้งเดียว) |
| `RECLAIMABLE` | ขนาดที่ **`prune` จะลบได้** = image ที่ไม่มี container ใช้, container ที่หยุด, volume ที่ไม่มี container ผูก, build cache ที่ไม่ได้ใช้ |

**RECLAIMABLE ไม่ได้แปลว่า "ขยะ"** แปลว่า "ไม่มี container ใช้อยู่ตอนนี้" เท่านั้น ตัวอย่างจาก cloud: image ของ Hermes ที่ pull ไว้แต่ยังไม่ได้รัน = RECLAIMABLE 4.675GB (98%) ทั้งก้อน ถ้า prune ไปก็ต้องดาวน์โหลดใหม่ 1.16 GB บนเครื่องคุณ container `hermes` ที่หยุดอยู่ และ image `nousresearch/hermes-agent:latest` ที่ไม่มี container ใช้ ก็นับเป็น RECLAIMABLE เหมือนกัน

**`DISK USAGE` กับ `CONTENT SIZE` ของ `docker images`:** containerd image store (ระบบเก็บ image แบบใหม่ของ Docker) เก็บทั้งไฟล์บีบอัดที่ดาวน์โหลดมา (`CONTENT SIZE`) และไฟล์ที่แตกแล้ว · ผลจริงจาก cloud: Hermes v0.23.6 = `4.67GB` / `1.16GB` และ container ของมันมี `virtual 3.52GB` (= ส่วนที่แตกแล้ว) 3.52 + 1.16 ≈ 4.67 · alpine = `13MB` / `3.94MB`

**แต่ละ image นับซ้ำไม่ได้:** `docker system df -v` แยก `SHARED SIZE` (layer ที่ใช้ร่วมกับ image อื่น) กับ `UNIQUE SIZE` (ที่จะได้คืนถ้าลบ image นี้) ผลจริงจาก cloud: `lesson16-fat` 54.9MB = แชร์กับ alpine 12.94MB + ของตัวเอง 42MB

**กฎลบของแบบปลอดภัย 5 ข้อ:**
1. **ดูก่อน:** `docker system df`, `docker ps -a`, `docker volume ls`, `docker images` พร้อม `--filter`
2. **ตั้งชื่อของตัวเอง:** ใช้ `name:` ของ compose (ชื่อขึ้นต้น `lesson16`) และ `labels:` (`lesson=16`) แล้วค้นด้วย `--filter label=lesson=16`
3. **ลบด้วยชื่อหรือ ID ที่ระบุ:** `docker rm <ชื่อ>`, `docker volume rm <ชื่อ>`, `docker rmi <ชื่อ:tag>` หรือ `docker compose down` ในโฟลเดอร์ของ project นั้น (แตะแค่ของ project นั้น)
4. **ซ้อมก่อนลบจริง:** `docker compose down ... --dry-run`
5. **ข้อมูลสำคัญอยู่นอก Docker:** bind mount บน D: (`hermes-data`) ไม่ถูกนับและไม่ถูกลบโดยคำสั่งใดของ Docker ในบทนี้ แต่ต้อง backup เอง (บท 26)

Docker กันพลาดให้บางส่วน: `docker rmi` ลบ image ที่มี container ใช้อยู่ไม่ได้ และ `docker volume rm` ลบ volume ที่ผูกกับ container ไม่ได้ (ขั้นที่ 15-16) · ส่วน `docker rmi` ชื่อที่เป็นแค่ tag เพิ่ม จะ "Untagged" (ลบป้ายชื่อ) โดยไม่ลบข้อมูล (ขั้นที่ 21-23)

## 2. คำสั่งอันตราย: อธิบายอย่างเดียว ห้ามรันในบทนี้

คำสั่ง `prune` (ตัดแต่ง) ทำงาน**ทั้งเครื่อง** ไม่สนว่าของเป็นของ project ไหน ข้อความเตือนด้านล่างเป็นผลจริงจาก cloud (ตอบ `N` ให้ยกเลิก)

| คำสั่ง | ลบอะไร (ข้อความเตือนจริง) | ถ้ารันบนเครื่องคุณ น่าจะหายอะไร | ได้คืนไหม |
|---|---|---|---|
| `docker container prune` | `all stopped containers` | container `hermes` ที่หยุดอยู่ พร้อมชั้นเขียนได้และ `docker logs` ของมัน และ container ที่หยุดของ project อื่น | ไม่ได้ (image ยังอยู่ แต่ของที่เขียนใน container หาย) |
| `docker image prune` | `all dangling images` (`<none>:<none>`) | image เก่าที่ถูกแทนชื่อแล้ว ของทุก project | ได้ถ้า build/pull ใหม่ |
| `docker image prune -a` | `all images without at least one container associated to them` | `nousresearch/hermes-agent:latest` และ image ที่ไม่มี container (รวมที่ build เองซึ่งต้อง build ใหม่นาน) | pull/build ใหม่ (เสียเวลา, เน็ต) |
| `docker volume prune` | `anonymous local volumes not used by at least one container` | volume ไร้ชื่อ เช่นข้อมูล Hermes ถ้าเคยรันโดยไม่ mount `/opt/data` (`Dockerfile:557` `VOLUME` สร้างให้) | **ไม่ได้** |
| `docker volume prune -a` | `all local volumes not used by at least one container` | named volume ทุกตัวที่ container ถูกลบไปแล้ว เช่นฐานข้อมูล postgres ของ app-db ถ้าเคย `down` ไว้ | **ไม่ได้** |
| `docker system prune` | stopped containers + `all networks not used by at least one container` + dangling images + `unused build cache` | ทั้งแถว container prune ข้างบน + build cache ของ hermes-claude | container ไม่ได้ |
| `docker system prune -a --volumes` | ทั้งหมดข้างบน + image ที่ไม่มี container + anonymous volume + `all build cache` | เกือบทุกอย่างที่ไม่ได้รันอยู่ตอนนี้ | **ส่วนใหญ่ไม่ได้** |
| `docker builder prune` | build cache ที่ไม่ได้ใช้ | ไม่เสียข้อมูล แต่ build ครั้งหน้าช้า (เช่น hermes-claude) | build ใหม่ |
| `docker compose down -v` ใน**โฟลเดอร์ project อื่น** | named volume ของ project นั้น | เช่นฐานข้อมูลของ app-db | **ไม่ได้** |
| Docker Desktop → Troubleshoot → Clean / Purge data | ทุกอย่างใน `docker_data.vhdx` | ทุก image/container/volume | **ไม่ได้** |

- `-f` / `--force` = ข้ามคำถาม `[y/N]` ทำให้อันตรายขึ้นอีก · `prune` มี `--filter` (เช่น `label=...`) แต่ถ้าพิมพ์ filter ผิดหรือลืม จะกลายเป็นลบทั้งเครื่อง บทนี้จึงไม่ใช้
- อยากรู้ว่า prune จะลบอะไรโดยไม่ลบ: ใช้ filter ดู (ขั้นที่ 7-9) · `docker ps -a --filter status=exited --filter status=created` (≈ container prune), `docker volume ls --filter dangling=true` (≈ volume prune -a: volume ที่ไม่มี container ผูก), `docker images --filter dangling=true` (≈ image prune)
- build cache มีตัวเก็บกวาดอัตโนมัติอยู่แล้ว: Docker Desktop ตั้ง `"builder": {"gc": {"defaultKeepStorage": "20GB", "enabled": true}}` เป็นค่าเริ่มต้น ([docs](https://docs.docker.com/build/cache/garbage-collection/)) build cache จึงโตได้ถึงราว 20 GB ก่อนถูกลบเอง (ขั้นที่ 32 ดูค่าจริงบนเครื่อง) บทนี้ทิ้ง build cache ของ `lesson16` (~55 MB) ไว้ให้ระบบเก็บเอง
- **ลบใน Docker แล้ว C: ไม่ได้ว่างทันที:** พื้นที่ว่างเกิด**ข้างใน** VM แต่ไฟล์ `docker_data.vhdx` มักไม่หดเอง ([forum ของ Docker](https://forums.docker.com/t/docker-desktop-wsl2-vhdx-grows-by-1-5gb-after-every-update-no-way-to-reclaim-space/151729)) Docker จะใช้ที่ว่างนั้นซ้ำก่อนขยายไฟล์ · การบีบไฟล์ (compact) ต้องปิด Docker/WSL และใช้เครื่องมือของ Windows อยู่นอกขอบเขตบทนี้ (ยังไม่ยืนยันบนเครื่องคุณ ขั้นที่ 6 กับ 31 วัดให้ดู)

## 3. Hermes: อะไรกินที่ และอะไรห้ามหาย

| ของ | อยู่ที่ไหน | system df นับไหม | หายเมื่อ | อ้างอิง |
|---|---|---|---|---|
| image `nousresearch/hermes-agent:v0.23.6` | vhdx (Images) | นับ `4.67GB` (ดาวน์โหลด `1.16GB`) ผลจริงจาก cloud | `docker rmi`, `image prune -a` (ถ้าไม่มี container) | docs `docker.md:14` image เป็น stateless |
| ชั้นเขียนได้ของ container Hermes | vhdx (Containers) | นับ (ผลจริงจาก cloud หลังบูต: `705kB (virtual 3.52GB)`) | ลบ/สร้าง container ใหม่ เช่นตอนอัปเดต image | docs `docker.md:313` ของที่ติดตั้งลง filesystem ของ container ไม่ถูกเก็บ |
| `docker logs` ของ container | ไฟล์ log ของ engine | ไม่อยู่ในตาราง | `docker rm` | docs `docker.md:538` "wiped on `docker rm`" |
| `/opt/data` แบบ bind mount → `D:\hermes-learn\hermes-data` | D: (นอก Docker) | **ไม่นับ** (ผลจริงจาก cloud: data 3.9M แต่ `Local Volumes 0B`) | ลบไฟล์บน D: เองเท่านั้น | `Dockerfile:503` `HERMES_HOME=/opt/data` |
| `/opt/data` ถ้า**ลืม** mount | anonymous volume (ชื่อเป็นเลขฐาน 16 ยาว) | นับใน Local Volumes | `docker rm -v`, `volume prune`, `system prune --volumes` | `Dockerfile:557` `VOLUME [ "/opt/data" ]` |

ผลจริงจาก cloud ของกรณีลืม mount: `docker create` image Hermes โดยไม่ใส่ `-v` → ได้ volume `0826242c63c5...` label `com.docker.volume.anonymous` ผูกกับ `/opt/data` · `docker rm` container (ไม่มี `-v`) → volume ยังค้าง และ `docker volume ls --filter dangling=true` แสดงมัน = ตัวที่ `volume prune` จะลบ · นี่คือเหตุที่บท 20 ต้อง bind mount `hermes-data` เสมอ

**ตอนอัปเดต Hermes (บท 26):** docs `docker.md:814-836` ให้ `docker pull` แล้วสร้าง container ใหม่ image เก่าจะค้างอยู่ (ไม่มี container ใช้ = RECLAIMABLE) ให้ลบ image เก่าด้วยชื่อ/ID ที่ระบุ ไม่ใช่ `image prune -a` · **ระวัง:** ตัวอย่างใน docs (`docker.md:303`, `:824`) ใช้ `docker rm -f hermes` ซึ่งชื่อ `hermes` **ชนกับ container `hermes` เดิมบนเครื่องคุณ** (ของ hermes-claude) ถ้าลอกไปรันจะลบ container นั้นทิ้ง บท 20 จะใช้ compose project ชื่อของเราเองแทน

## 4. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `name: lesson16` | string | ชื่อ project = คำนำหน้าชื่อของทุกอย่าง | `labs/16-disk/compose.yaml:12` | compose | ไม่มี | `labs\16-disk\compose.yaml` |
| `LABEL lesson="16"` | label ของ image | ค้น image ด้วย `--filter label=lesson=16` | `labs/16-disk/Dockerfile:5` | engine | ไม่มี | `labs\16-disk\Dockerfile` |
| `labels: lesson: "16"` | label ของ container / volume | ค้นด้วย `--filter label=lesson=16` | `compose.yaml:20-21`, `:38-39` | engine | ไม่มี | ไม่มี |
| `VERSION` | build arg | `v1` / `v2` ทำให้ layer สุดท้ายเปลี่ยน | `compose.yaml:19` (อ่าน `%VERSION%` ของ CMD) | `Dockerfile:9-10` | `/version.txt` | ไม่มี |
| `/scratch.bin` 30 MB | ไฟล์ | อยู่ในชั้นเขียนได้ของ container → `SIZE 31.5MB` | `compose.yaml:30` | `docker ps -s` | `/scratch.bin` | ไม่มี (ใน vhdx บน C:) |
| `/data/keep.bin` 20 MB | ไฟล์ | อยู่ใน volume `lesson16_data` → `20.97MB` | `compose.yaml:31` | `docker system df -v` | `/data/keep.bin` | ไม่มี (ใน vhdx บน C:) |
| ตาราง `docker system df` | ข้อความ | TYPE / TOTAL / ACTIVE / SIZE / RECLAIMABLE | engine | ผู้เรียน | ไม่มี | ไม่มี |
| `SHARED SIZE` / `UNIQUE SIZE` | ขนาด | layer ที่ใช้ร่วม / ที่ได้คืนถ้าลบ image นี้ | engine | `docker system df -v` | ไม่มี | ไม่มี |
| `SIZE` ของ `docker ps -s` | ขนาด | ชั้นเขียนได้ (`virtual` = รวม image) | engine | ผู้เรียน | ไม่มี | ไม่มี |
| `docker_data.vhdx` | ไฟล์ดิสก์เสมือน | เก็บทุกอย่างของ Docker | Docker Desktop | WSL2 | `/var/lib/docker` (ใน VM) | `%LOCALAPPDATA%\Docker\wsl\disk\docker_data.vhdx` (C:) |
| `builder.gc.defaultKeepStorage` | JSON ใน Docker Engine settings | เพดาน build cache ก่อนลบอัตโนมัติ (ค่าเริ่มต้น `20GB`) | Docker Desktop | BuildKit | ไม่มี | ไม่มี (Settings → Docker Engine) |

## 5. อ้างอิงโค้ด

repo นี้:
- `labs/16-disk/Dockerfile:3` `FROM alpine:3.24.4` · `:5` `LABEL lesson="16"` · `:7` layer 40 MB · `:9-10` `ARG VERSION` + layer เล็ก
- `labs/16-disk/compose.yaml:12` `name: lesson16` · `:16-19` `build:` + `VERSION` · `:20-21` `labels:` · `:22-23` volume `data:/data` · `:30-31` เขียน 30 MB / 20 MB · `:36-39` volume มี label

upstream (a6d60eda) Hermes รันใน Docker (ความหมาย ก):
- `Dockerfile:503` `ENV HERMES_HOME=/opt/data` · `:557` `VOLUME [ "/opt/data" ]` (ลืม mount = anonymous volume)
- docs `website/docs/user-guide/docker.md:14` image stateless · `:303` และ `:824` `docker rm -f hermes` · `:313` ของใน filesystem ของ container ไม่ถูกเก็บ · `:538` `docker logs` หายเมื่อ `docker rm` · `:678` data volume โตได้ 2+ GB · `:814-836` Upgrading

## 6. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้นยืนยันบน Windows แล้ว · CMD ธรรมดา (Win+R → `cmd`) · เปิด Docker Desktop ให้ Engine running ก่อน · ขั้นที่ 4-32 เริ่มที่ `D:\hermes-learn\hermes-anatomy\labs\16-disk` · **ขั้นที่ 5-9 ดูอย่างเดียว** (ตัวเลขเป็นของเครื่องคุณทั้งเครื่อง แปะได้ ไม่มีความลับ แต่ถ้ามีชื่อที่ไม่อยากเปิดเผย ลบออกก่อนแปะได้)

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

1. **ทำไปเพื่ออะไร:** ได้โฟลเดอร์ `labs\16-disk` ที่ยังอยู่ใน PR #40
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   gh pr checkout 40
   ```
4. **อธิบาย:** ดึง branch ของ PR #40 แล้วสลับไป · เปลี่ยนอะไร: บนเครื่องมีไฟล์บท 16 · GitHub ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่าง):**
   ```text
   Switched to a new branch 'claude/project-thread-4km7ci'
   ```
6. **ถ้า error:** `Your local changes ... would be overwritten` = แปะ `git status` · undo: `git switch main`

#### ขั้นที่ 3: เข้าโฟลเดอร์ทดลอง

1. **ทำไปเพื่ออะไร:** compose ใช้ `compose.yaml` ของโฟลเดอร์ปัจจุบัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   cd labs\16-disk
   ```
4. **อธิบาย:** path สัมพัทธ์ต่อจากโฟลเดอร์ปัจจุบัน · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy\labs\16-disk>`
6. **ถ้า error:** `The system cannot find the path specified.` = ยังไม่ได้ทำขั้นที่ 2

#### ขั้นที่ 4: อ่าน compose.yaml

1. **ทำไปเพื่ออะไร:** หา `name:`, `build:`, `labels:` และบรรทัดที่เขียนไฟล์ 30 MB / 20 MB
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   type compose.yaml
   ```
4. **อธิบาย:** `type` = แสดงเนื้อไฟล์ · `build: context: .` = build image จาก `Dockerfile` ในโฟลเดอร์นี้ (ไม่มี `image:` จึงได้ชื่อ `lesson16-fat` = project + service) · `labels: lesson: "16"` ติดทั้ง container และ volume · ดู `Dockerfile` ด้วย `type Dockerfile` ได้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** เนื้อไฟล์ ขึ้นต้นด้วย `# labs/16-disk/compose.yaml` (ภาษาไทยในคอมเมนต์อาจเพี้ยนใน CMD เปิด `code compose.yaml` จะอ่านชัด)
6. **ถ้า error:** `The system cannot find the file specified.` = อยู่ผิดโฟลเดอร์ ดูขั้นที่ 3

#### ขั้นที่ 5: ดูพื้นที่ทั้งเครื่องก่อนเริ่ม 📋

1. **ทำไปเพื่ออะไร:** จดตัวเลข "ก่อน" ไว้เทียบตอนจบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker system df
   ```
4. **อธิบาย:** `system df` = สรุปพื้นที่ที่ Docker ใช้ (ชื่อมาจากคำสั่ง `df` = disk free ของ Linux) · อ่านคอลัมน์ตามตารางหัวข้อ 1 · RECLAIMABLE ของคุณจะรวม container `hermes` ที่หยุดและ image ที่ไม่ได้รัน ซึ่ง**ไม่ใช่ขยะ** · เปลี่ยนอะไร: ไม่เปลี่ยน (อ่านอย่างเดียว)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ซึ่งมีแค่ alpine กับ Hermes):**
   ```text
   TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
   Images          2         0         4.687GB   4.687GB (99%)
   Containers      0         0         0B        0B
   Local Volumes   0         0         0B        0B
   Build Cache     0         0         0B        0B
   ```
   บนเครื่องคุณตัวเลขจะใหญ่กว่ามาก (หลาย GB) 📋 แปะทั้งตาราง 5 บรรทัด
6. **ถ้า error:** `error during connect` = Docker Desktop ยังไม่ขึ้น Engine running · ช้ามาก (เกิน 1 นาที) = ปกติเมื่อมีของเยอะ รอได้

#### ขั้นที่ 6: ขนาดไฟล์ดิสก์ของ Docker บน C: ก่อนเริ่ม 📋

1. **ทำไปเพื่ออะไร:** ดูขนาด `docker_data.vhdx` "ก่อน" เพื่อเทียบว่าการลบใน Docker ทำให้ C: ว่างขึ้นจริงไหม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   dir "%LOCALAPPDATA%\Docker\wsl\disk\docker_data.vhdx"
   ```
4. **อธิบาย:** `dir <ไฟล์>` = แสดงขนาดและวันที่ของไฟล์นั้น · `%LOCALAPPDATA%` = `C:\Users\<ชื่อคุณ>\AppData\Local` (ตัวแปรของ CMD) · ใส่ `"..."` กันช่องว่างใน path · path นี้ยืนยันแล้วในบท 07 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่างจากบท 07):**
   ```text
   12/03/26  03:24 PM    31,365,005,312 docker_data.vhdx
   ```
   📋 แปะบรรทัดที่มี `docker_data.vhdx` (บรรทัด `Directory of` มีชื่อผู้ใช้ ไม่ต้องแปะ)
6. **ถ้า error:** `File Not Found` = ย้ายดิสก์ไปแล้ว ใช้ `dir /s "D:\hermes-learn\docker-disk\*.vhdx"` แทน (บท 07 ขั้นที่ 6)

#### ขั้นที่ 7: ดูว่า container prune จะลบตัวไหน (ดูอย่างเดียว) 📋

1. **ทำไปเพื่ออะไร:** เห็นด้วยตาว่า "container ที่หยุดแล้ว" ในเครื่องมีอะไรบ้าง ซึ่งคือสิ่งที่ `docker container prune` จะลบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker ps -a --filter status=exited --filter status=created
   ```
4. **อธิบาย:** `ps -a` = container ทั้งหมดรวมที่หยุด · `--filter status=exited` = หยุดแล้ว · `--filter status=created` = สร้างแต่ไม่เคยเริ่ม · filter ชื่อเดียวกันสองตัว = "หรือ" · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** cloud ไม่มีแถว (มีแค่หัวตาราง) · บนเครื่องคุณคาดว่าเห็น `hermes` (STATUS `Exited (...)`) และตัวอื่นที่หยุดอยู่ · 📋 แปะคอลัมน์ NAMES กับ STATUS
6. **ถ้า error:** ไม่มี error ที่คาด · ถ้าเห็นตัวที่จำไม่ได้ **อย่าลบ** ถามก่อน

#### ขั้นที่ 8: ดู volume ที่ไม่มี container ผูก (ดูอย่างเดียว) 📋

1. **ทำไปเพื่ออะไร:** เห็น volume ที่ `docker volume prune` (anonymous) และ `prune -a` (ทุกชนิด) จะลบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker volume ls --filter dangling=true
   ```
4. **อธิบาย:** `dangling=true` = volume ที่ไม่มี container ไหนผูก (ทั้งที่รันและที่หยุด) · ชื่อยาว 64 ตัว = anonymous volume · ชื่อปกติ (เช่น `xxx_data`) = named volume ของ project ที่เคย `down` แล้ว · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** cloud มีแค่หัวตาราง `DRIVER    VOLUME NAME` · 📋 แปะจำนวนแถว และชื่อที่ไม่ใช่เลขยาว
6. **ถ้า error:** ไม่มี error ที่คาด · ข้อมูลใน volume เหล่านี้อาจสำคัญ (เช่นฐานข้อมูล) **อย่าลบ** ในบทนี้

#### ขั้นที่ 9: ดู image ที่ไม่มีชื่อ (ดูอย่างเดียว) 📋

1. **ทำไปเพื่ออะไร:** เห็น dangling image (`<none>`) ที่ `docker image prune` จะลบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker images --filter dangling=true
   ```
4. **อธิบาย:** dangling image = image ที่ถูกชื่อใหม่แย่งป้ายไปแล้ว (เช่น build ซ้ำ หรือ pull tag ใหม่ทับ) · image ที่ pull ด้วย digest (`ชื่อ@sha256:...`) **ไม่นับ** เป็น dangling (ผลจริงจาก cloud: image Hermes ที่ pull ด้วย digest ไม่ขึ้นในรายการนี้) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** cloud มีแค่หัวตาราง · 📋 แปะจำนวนแถว
6. **ถ้า error:** ไม่มี error ที่คาด

#### ขั้นที่ 10: build และเปิด project

1. **ทำไปเพื่ออะไร:** สร้าง image `lesson16-fat`, volume `lesson16_data` และ container `lesson16-fat-1`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d --build
   ```
4. **อธิบาย:** `--build` = build image จาก `Dockerfile` ก่อนเปิด (ใช้ `alpine:3.24.4` ที่มีจากบท 10 ไม่ต้องดาวน์โหลด) · ทุก `RUN` กลายเป็น layer และเป็น build cache · เปลี่ยนอะไร: ใน vhdx มี image ~55 MB, volume, network, container
5. **ผลที่ควรเห็น (ผลจริงจาก cloud ตัดบางบรรทัด):**
   ```text
   #6 [2/3] RUN dd if=/dev/zero of=/fat.bin bs=1M count=40
   #7 [3/3] RUN echo "lesson16 image v1" > /version.txt
   #8 naming to docker.io/library/lesson16-fat:latest done
    Image lesson16-fat Built
    Volume lesson16_data Created
    Network lesson16_default Created
    Container lesson16-fat-1 Started
   ```
6. **ถ้า error:** ถ้าไม่มี alpine ในเครื่อง build จะดาวน์โหลดให้เอง (~4 MB) · `failed to solve: alpine:3.24.4: not found` = พิมพ์ tag ผิดหรือไม่มีอินเทอร์เน็ต ลอง `docker pull alpine:3.24.4` (บท 10) · `Conflict. The container name ... is already in use` = `docker rm -f lesson16-fat-1` แล้วรันใหม่ · undo: `docker compose down -v --rmi local` (ขั้นที่ 26)

#### ขั้นที่ 11: ดู log ว่าเขียนไฟล์เสร็จ

1. **ทำไปเพื่ออะไร:** ยืนยันว่า container เขียน 30 MB และ 20 MB แล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker compose logs fat
   ```
4. **อธิบาย:** `logs fat` = log ของ service `fat` (บท 11) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   fat-1  | lesson16 image v1
   fat-1  | ready: 30 MB in container layer, 20 MB in volume
   ```
6. **ถ้า error:** ยังไม่เห็น `ready` = รอ 2-3 วินาทีแล้วรันใหม่

#### ขั้นที่ 12: ดูพื้นที่หลังสร้าง 📋

1. **ทำไปเพื่ออะไร:** เห็นทุกแถวขยับ เทียบกับขั้นที่ 5
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker system df
   ```
4. **อธิบาย:** Images +1 (`ACTIVE` +1 เพราะมี container ใช้) · Containers +1 ขนาด ~31 MB · Local Volumes +1 ~21 MB · Build Cache เพิ่ม · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
   Images          3         1         4.729GB   4.675GB (98%)
   Containers      1         1         31.47MB   0B (0%)
   Local Volumes   1         1         20.97MB   0B (0%)
   Build Cache     5         0         54.96MB   12.29kB
   ```
   Images เพิ่มแค่ ~42 MB ไม่ใช่ 55 MB เพราะ layer ของ alpine แชร์กัน · 📋 แปะทั้งตาราง
6. **ถ้า error:** ตัวเลขไม่ขยับ = ขั้นที่ 10 ไม่สำเร็จ ดู `docker compose ps`

#### ขั้นที่ 13: ดูรายตัวเฉพาะของบทนี้ 📋

1. **ทำไปเพื่ออะไร:** เห็นขนาดของ image / container / volume ของ `lesson16` แยกจากของอื่น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker system df -v | findstr lesson16
   ```
4. **อธิบาย:** `-v` = verbose (แยกรายตัว ยาวมากถ้ามีของเยอะ) · `|` = pipe ส่ง output ของคำสั่งซ้ายไปเป็น input ของคำสั่งขวา (CMD และ PowerShell ใช้เหมือนกัน) · `findstr lesson16` = เก็บเฉพาะบรรทัดที่มีคำว่า `lesson16` (ตัวพิมพ์เล็ก-ใหญ่ต้องตรง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   lesson16-fat   latest    ab4cc93f012e   3 seconds ago   54.9MB    12.94MB       42MB          1
   9b90ba6dca8b   lesson16-fat   "sh -c 'cat /version…"   1               31.5MB    2 seconds ago   Up 2 seconds   lesson16-fat-1
   lesson16_data   1         20.97MB
   ```
   บรรทัด 1 = image (SIZE / SHARED SIZE / UNIQUE SIZE / จำนวน container) · บรรทัด 2 = container (LOCAL VOLUMES 1, SIZE 31.5MB) · บรรทัด 3 = volume (LINKS 1, SIZE) · 📋 แปะ 3 บรรทัด
6. **ถ้า error:** ไม่มีบรรทัดออก = ยังไม่ได้ทำขั้นที่ 10 หรือพิมพ์ `Lesson16` ตัวใหญ่

#### ขั้นที่ 14: ขนาดชั้นเขียนได้ของ container 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า container มีพื้นที่ของตัวเองแยกจาก image
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker ps -a -s --filter label=lesson=16
   ```
4. **อธิบาย:** `-s` = เพิ่มคอลัมน์ SIZE · `--filter label=lesson=16` = เฉพาะ container ที่ติดป้าย `lesson=16` (จาก `labels:` ใน compose) · SIZE = ชั้นเขียนได้ · `virtual` = รวม image ด้วย · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   NAMES            SIZE
   lesson16-fat-1   31.5MB (virtual 82.5MB)
   ```
   (ตัดคอลัมน์อื่นออก) 📋 แปะคอลัมน์ SIZE
6. **ถ้า error:** ไม่มีแถว = พิมพ์ filter ผิด ต้องเป็น `label=lesson=16` ไม่มีช่องว่าง

#### ขั้นที่ 15: ลบ image ที่ container ใช้อยู่ไม่ได้ (ตั้งใจให้ error) 📋

1. **ทำไปเพื่ออะไร:** เห็นว่า Docker กันไม่ให้ลบ image ที่ยังมี container ใช้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker rmi lesson16-fat
   ```
4. **อธิบาย:** `rmi` = remove image (ชื่อยาว `docker image rm`) · `lesson16-fat` = ไม่ใส่ tag หมายถึง `:latest` · เปลี่ยนอะไร: ไม่เปลี่ยน (ถูกปฏิเสธ)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   Error response from daemon: conflict: unable to delete lesson16-fat:latest (must be forced) - container 7bc8c0e95ca3 is using its referenced image 057d4a301d37
   ```
   `must be forced` = ต้องใส่ `-f` ซึ่ง**ไม่ควรใช้** · 📋 แปะบรรทัด error
6. **ถ้า error:** ถ้าลบได้ (`Untagged` + `Deleted`) แปลว่า container ไม่ได้รันอยู่ ไม่เสียหาย รันขั้นที่ 10 ใหม่

#### ขั้นที่ 16: ลบ volume ที่ผูกกับ container ไม่ได้ (ตั้งใจให้ error)

1. **ทำไปเพื่ออะไร:** เห็นว่า Docker กันไม่ให้ลบ volume ที่ container ใช้อยู่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker volume rm lesson16_data
   ```
4. **อธิบาย:** `volume rm <ชื่อ>` = ลบ volume ตามชื่อ (ข้อมูลข้างในหายถาวร) · ชื่อ `lesson16_data` = project `lesson16` + `_` + volume `data` · เปลี่ยนอะไร: ไม่เปลี่ยน (ถูกปฏิเสธ)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   Error response from daemon: remove lesson16_data: volume is in use - [7bc8c0e95ca3...]
   ```
   เลขในวงเล็บ = ID ของ container ที่ผูกอยู่ (ตรงกับ CONTAINER ID ของ `docker ps -a --filter label=lesson=16` บนเครื่องคุณ · ID ในตัวอย่างแต่ละขั้นมาจากคนละรอบใน cloud จึงไม่ตรงกัน)
6. **ถ้า error:** ถ้าลบได้ แปลว่าไม่มี container ผูก ข้อมูลทดลอง 20 MB หายไป ไม่เสียหาย รันขั้นที่ 10 ใหม่

#### ขั้นที่ 17: ตั้งเวอร์ชันใหม่

1. **ทำไปเพื่ออะไร:** ให้ build ครั้งหน้าได้ layer สุดท้ายต่างไป
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   set VERSION=v2
   ```
4. **อธิบาย:** `set ชื่อ=ค่า` = ตั้งตัวแปรใน**หน้าต่าง CMD นี้เท่านั้น** (บท 12) ห้ามมีช่องว่างรอบ `=` · compose อ่านเป็น `${VERSION:-v1}` · PowerShell จะเป็น `$env:VERSION="v2"` · เปลี่ยนอะไร: แค่ตัวแปรในหน้าต่างนี้
5. **ผลที่ควรเห็น:** ไม่มี output · เช็กด้วย `echo %VERSION%` ได้ `v2`
6. **ถ้า error:** `echo` ได้ `v2 ` (มีช่องว่างท้าย) = พิมพ์ช่องว่างเกิน ตั้งใหม่

#### ขั้นที่ 18: build ใหม่แทน image เดิม

1. **ทำไปเพื่ออะไร:** เห็นว่า build ใหม่ใช้ cache ของ layer 40 MB ซ้ำ และสร้าง container ใหม่ (ชั้นเขียนได้เดิมหาย volume อยู่)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker compose up -d --build
   ```
4. **อธิบาย:** เหมือนขั้นที่ 10 แต่ `VERSION=v2` · ชื่อ `lesson16-fat:latest` ย้ายไปที่ image ใหม่ · container ถูก `Recreate` = ลบตัวเก่า (พร้อม `/scratch.bin`) สร้างตัวใหม่ · volume `lesson16_data` ไม่ถูกแตะ · เปลี่ยนอะไร: image และ container ใหม่
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Image lesson16-fat Built
    Container lesson16-fat-1 Recreate
    Container lesson16-fat-1 Recreated
    Container lesson16-fat-1 Started
   ```
   `docker compose logs fat` จะเห็น `lesson16 image v2` · ใน build log บรรทัด `RUN dd ...` ขึ้น `CACHED` (ใช้ของเดิม)
6. **ถ้า error:** ยังได้ `v1` = ตัวแปรไม่ถูกตั้ง (เปิดหน้าต่างใหม่?) ทำขั้นที่ 17 ใหม่

#### ขั้นที่ 19: image เก่าของบทนี้ค้างไหม 📋

1. **ทำไปเพื่ออะไร:** ดูว่า image `v1` ที่ถูกแย่งชื่อกลายเป็น `<none>` ค้างอยู่หรือถูกลบเอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker images --filter label=lesson=16 --filter dangling=true
   ```
4. **อธิบาย:** filter ต่างชื่อสองตัว = "และ" → dangling **และ** เป็นของบทนี้ (ไม่แตะของ project อื่น) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud มีแค่หัวตาราง (containerd image store ลบ image เก่าที่ไม่มีใครอ้างให้เอง) · บน Windows ถ้าเห็นแถว `<none>` ที่มี ID ให้ลบด้วย ID นั้นตรง ๆ: `docker rmi <IMAGE ID>` (เป็นของบทนี้แน่นอนเพราะผ่าน filter `label=lesson=16`) · 📋 แปะผล
6. **ถ้า error:** `docker rmi <ID>` ได้ `image is being used` = ID ผิดตัว (เป็นตัวที่ container ใช้) อย่าใส่ `-f`

#### ขั้นที่ 20: ล้างตัวแปรเวอร์ชัน

1. **ทำไปเพื่ออะไร:** กลับไปใช้ค่าเริ่มต้น `v1`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   set VERSION=
   ```
4. **อธิบาย:** `set ชื่อ=` (ไม่มีค่า) = ลบตัวแปร · เปลี่ยนอะไร: แค่ตัวแปรในหน้าต่างนี้
5. **ผลที่ควรเห็น:** ไม่มี output · `echo %VERSION%` ได้ `%VERSION%` (= ไม่มีตัวแปรนี้)
6. **ถ้า error:** ไม่มี error ที่คาด (ปิดหน้าต่าง CMD ก็ล้างเหมือนกัน)

#### ขั้นที่ 21: ติดชื่อเพิ่มให้ image ที่มีอยู่

1. **ทำไปเพื่ออะไร:** เห็นว่า tag เป็นแค่ป้ายชื่อ ไม่ได้ copy ข้อมูล
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker tag alpine:3.24.4 lesson16-copy:lab
   ```
4. **อธิบาย:** `docker tag <ของเดิม> <ชื่อใหม่>` = เพิ่มชื่อให้ image เดิม · เปลี่ยนอะไร: มีชื่อ `lesson16-copy:lab` ชี้ไปที่ image เดียวกับ alpine (ไม่กินที่เพิ่ม)
5. **ผลที่ควรเห็น:** ไม่มี output
6. **ถ้า error:** `No such image: alpine:3.24.4` = ไม่มี alpine ในเครื่อง ข้ามขั้นที่ 21-23 ได้

#### ขั้นที่ 22: ดู image ของบทนี้ด้วยชื่อ

1. **ทำไปเพื่ออะไร:** เห็นว่า `lesson16-copy:lab` มี ID เดียวกับ alpine
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker images --filter "reference=lesson16*"
   ```
4. **อธิบาย:** `reference=lesson16*` = ชื่อ image ขึ้นต้นด้วย `lesson16` (`*` = อะไรก็ได้ ตรงนี้ Docker แปลเอง CMD ไม่แปล) · ใส่ `"..."` ทั้งก้อน · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   IMAGE                 ID             DISK USAGE   CONTENT SIZE   EXTRA
   lesson16-copy:lab     f59abe656b69         13MB         3.94MB
   lesson16-fat:latest   fa621a93e4e2       54.9MB          3.9MB   U
   ```
   ID `f59abe656b69` ตรงกับ `alpine:3.24.4` (ดูด้วย `docker images alpine`)
6. **ถ้า error:** ไม่มีแถว = ขั้นที่ 21 ไม่สำเร็จ

#### ขั้นที่ 23: ลบชื่อที่ติดเพิ่ม 📋

1. **ทำไปเพื่ออะไร:** เห็นว่าการลบชื่อที่ไม่ใช่ชื่อสุดท้าย แค่ "Untagged" ข้อมูลไม่หาย
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker rmi lesson16-copy:lab
   ```
4. **อธิบาย:** ใส่ชื่อเต็ม `ชื่อ:tag` เสมอ ไม่ใช้ ID (ID เดียวกับ alpine ถ้าใช้ ID จะไปลบ alpine) · เปลี่ยนอะไร: ชื่อ `lesson16-copy:lab` หาย alpine อยู่ครบ
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   Untagged: lesson16-copy:lab
   ```
   ไม่มีบรรทัด `Deleted:` = ไม่ได้ลบข้อมูล · `docker images alpine` ยังเห็น `alpine:3.24.4` · 📋 แปะผล
6. **ถ้า error:** `No such image` = ขั้นที่ 21 ไม่สำเร็จ ข้ามได้

#### ขั้นที่ 24: ซ้อมลบก่อนลบจริง

1. **ทำไปเพื่ออะไร:** ดูรายการที่ `down` จะลบ โดยยังไม่ลบอะไร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker compose down -v --rmi local --dry-run
   ```
4. **อธิบาย:** `down` = หยุดและลบ container + network ของ project นี้ · `-v` = ลบ named volume ที่ประกาศใน `volumes:` ของไฟล์นี้ด้วย (ข้อมูลหาย) · `--rmi local` = ลบ image ที่ compose build ให้และไม่มีชื่อ `image:` กำหนดเอง (= `lesson16-fat`) **ไม่แตะ** `alpine:3.24.4` · (`--rmi all` จะลบ image ทุกตัวที่ service ใช้ รวม image สาธารณะ จึงไม่ใช้) · `--dry-run` = ซ้อม: พิมพ์ว่าจะทำอะไรแต่ไม่ทำจริง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson16-fat-1 Stopping
    Container lesson16-fat-1 Stopped
    Container lesson16-fat-1 Removing
    Container lesson16-fat-1 Removed
    Volume lesson16_data Removing
    Volume lesson16_data Removed
    Network lesson16_default Removing
    Network lesson16_default Resource is still in use
    Image lesson16-fat:latest Removing
    Image lesson16-fat:latest Removed
   ```
   คำว่า `Removed` ในโหมดซ้อม**ไม่ได้ลบจริง** (ขั้นถัดไปพิสูจน์) · `Resource is still in use` ของ network ขึ้นเพราะในการซ้อม container ยังอยู่จริง · ทุกชื่อขึ้นต้นด้วย `lesson16` = ปลอดภัย
6. **ถ้า error:** `unknown flag: --dry-run` = Compose รุ่นเก่า อัปเดต Docker Desktop หรือข้ามขั้นนี้แล้วเช็กชื่อด้วยขั้นที่ 13 แทน · ถ้าเห็นชื่อที่ไม่ใช่ `lesson16` = อยู่ผิดโฟลเดอร์ **หยุด** แล้วดูขั้นที่ 3

#### ขั้นที่ 25: พิสูจน์ว่าการซ้อมไม่ได้ลบ

1. **ทำไปเพื่ออะไร:** เห็นว่า container ยังรันอยู่หลัง `--dry-run`
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker compose ps -a
   ```
4. **อธิบาย:** `ps -a` = container ของ project นี้รวมที่หยุด · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   NAME             IMAGE          COMMAND                  SERVICE   CREATED        STATUS                  PORTS
   lesson16-fat-1   lesson16-fat   "sh -c 'cat /version…"   fat       1 second ago   Up Less than a second
   ```
6. **ถ้า error:** ถ้าไม่มีแถว = ไม่ได้ใส่ `--dry-run` ในขั้นที่ 24 ของถูกลบไปแล้ว (เฉพาะของ lesson16) ข้ามไปขั้นที่ 27

#### ขั้นที่ 26: ลบของบทนี้จริง

1. **ทำไปเพื่ออะไร:** คืนพื้นที่ทุกอย่างที่บทนี้สร้าง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker compose down -v --rmi local
   ```
4. **อธิบาย:** เหมือนขั้นที่ 24 แต่ไม่มี `--dry-run` · compose แตะเฉพาะของที่มี label `com.docker.compose.project=lesson16` · เปลี่ยนอะไร: container, network, volume (ข้อมูล 20 MB) และ image `lesson16-fat` หาย · build cache ยังอยู่ (หัวข้อ 2)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
    Container lesson16-fat-1 Removed
    Volume lesson16_data Removed
    Image lesson16-fat:latest Removed
    Network lesson16_default Removed
   ```
6. **ถ้า error:** `error during connect` = Docker Desktop ปิด · undo: ไม่มี (ของทดลองสร้างใหม่ได้ด้วยขั้นที่ 10)

#### ขั้นที่ 27: เช็กว่าไม่เหลือ container ของบทนี้

1. **ทำไปเพื่ออะไร:** ยืนยันว่าลบครบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker ps -a --filter label=lesson=16
   ```
4. **อธิบาย:** ใช้ filter เดียวกับขั้นที่ 14 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** มีแค่หัวตาราง `CONTAINER ID   IMAGE   COMMAND ...`
6. **ถ้า error:** ยังมีแถว = รันขั้นที่ 26 อีกครั้ง

#### ขั้นที่ 28: เช็กว่าไม่เหลือ volume ของบทนี้

1. **ทำไปเพื่ออะไร:** ยืนยันว่า `lesson16_data` หายแล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker volume ls --filter label=lesson=16
   ```
4. **อธิบาย:** volume ก็มี label `lesson=16` (`compose.yaml:38-39`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** มีแค่หัวตาราง `DRIVER    VOLUME NAME`
6. **ถ้า error:** ยังมี `lesson16_data` = ขั้นที่ 26 ลืม `-v` ลบด้วยชื่อ: `docker volume rm lesson16_data`

#### ขั้นที่ 29: เช็กว่าไม่เหลือ image ของบทนี้

1. **ทำไปเพื่ออะไร:** ยืนยันว่า `lesson16-fat` หายแล้ว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker images --filter label=lesson=16
   ```
4. **อธิบาย:** image มี label จาก `Dockerfile:5` · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** มีแค่หัวตาราง
6. **ถ้า error:** ยังมีแถว = ลบด้วยชื่อหรือ ID ที่เห็น: `docker rmi lesson16-fat` หรือ `docker rmi <IMAGE ID>`

#### ขั้นที่ 30: ดูพื้นที่หลังลบ 📋

1. **ทำไปเพื่ออะไร:** เทียบกับขั้นที่ 5 และ 12
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   docker system df
   ```
4. **อธิบาย:** Images / Containers / Local Volumes ควรกลับเท่าขั้นที่ 5 · Build Cache ยังมากกว่าขั้นที่ 5 ราว 55 MB (ของบทนี้ ปล่อยให้ระบบเก็บเอง) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
   Images          2         0         4.687GB   4.687GB (99%)
   Containers      0         0         0B        0B
   Local Volumes   0         0         0B        0B
   Build Cache     6         0         54.97MB   42.03MB
   ```
   📋 แปะทั้งตาราง
6. **ถ้า error:** ตัวเลขของคุณไม่กลับเท่าเดิม = ของ project อื่นเปลี่ยนระหว่างนั้น (เช่น container อื่นเขียน log) ปกติ

#### ขั้นที่ 31: ขนาดไฟล์ดิสก์บน C: หลังลบ 📋

1. **ทำไปเพื่ออะไร:** ดูว่าการลบใน Docker ทำให้ไฟล์บน C: เล็กลงไหม
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   dir "%LOCALAPPDATA%\Docker\wsl\disk\docker_data.vhdx"
   ```
4. **อธิบาย:** เหมือนขั้นที่ 6 · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บน Windows คาดว่าขนาด**เท่าเดิมหรือมากกว่า**ขั้นที่ 6 เล็กน้อย (ที่ว่างอยู่ข้างใน VM ไฟล์ไม่หดเอง หัวข้อ 2) ยังไม่ยืนยัน · 📋 แปะบรรทัด `docker_data.vhdx`
6. **ถ้า error:** `File Not Found` = ดูขั้นที่ 6

#### ขั้นที่ 32: ดูเพดาน build cache ใน Docker Desktop 📋

1. **ทำไปเพื่ออะไร:** รู้ว่า build cache ถูกเก็บกวาดอัตโนมัติเมื่อเกินเท่าไร
2. **เปิดที่ไหน:** [Docker Desktop UI] หน้าต่าง Docker Desktop
3. **ขั้นตอน:**
   ```text
   Settings (รูปเฟือง มุมขวาบน) → Docker Engine → อ่านกล่อง JSON (ไม่ต้องแก้ ไม่ต้องกด Apply)
   ```
4. **อธิบาย:** กล่องนี้คือ `daemon.json` (ไฟล์ตั้งค่าของ engine) · `"builder": {"gc": {"defaultKeepStorage": "20GB", "enabled": true}}` = เก็บ build cache ไม่เกินราว 20 GB เกินแล้วลบตัวเก่าที่ไม่ใช้เอง · เปลี่ยนอะไร: ไม่เปลี่ยน (ถ้าเผลอแก้ ให้กด Cancel)
5. **ผลที่ควรเห็น (ค่าเริ่มต้นตาม [docs](https://docs.docker.com/build/cache/garbage-collection/)):**
   ```json
   {
     "builder": {
       "gc": {
         "defaultKeepStorage": "20GB",
         "enabled": true
       }
     },
     "experimental": false
   }
   ```
   📋 แปะค่า `defaultKeepStorage` และ `enabled`
6. **ถ้า error:** ไม่เห็นเมนู Docker Engine = Docker Desktop รุ่นอื่น แปะชื่อเมนูใน Settings กลับมา · ไม่มี `builder` = ใช้ค่าเริ่มต้นภายใน (ยังไม่ยืนยัน)

#### ขั้นที่ 33: กลับไปที่ root ของ repo

1. **ทำไปเพื่ออะไร:** ใช้ path ของ upstream และทำขั้นตอน GitHub ต่อ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy\labs\16-disk`
3. **คำสั่ง:**
   ```cmd
   cd ..\..
   ```
4. **อธิบาย:** `..` = ขึ้นไปหนึ่งชั้น สองครั้ง · เปลี่ยนอะไร: แค่ตำแหน่ง
5. **ผลที่ควรเห็น:** prompt เป็น `D:\hermes-learn\hermes-anatomy>`
6. **ถ้า error:** ไม่มี error ที่คาด

#### ขั้นที่ 34: หาคำสั่งใน docs ที่ชนกับ container เดิมของคุณ 📋

1. **ทำไปเพื่ออะไร:** เห็นด้วยตาว่า docs ของ Hermes ใช้ชื่อ `hermes` ซึ่งชนกับ container ที่มีอยู่ในเครื่อง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`
3. **คำสั่ง:**
   ```cmd
   findstr /n /c:"docker rm -f hermes" upstream\hermes-agent\website\docs\user-guide\docker.md
   ```
4. **อธิบาย:** `findstr` = หาข้อความในไฟล์ · `/n` = ใส่เลขบรรทัด · `/c:"..."` = หาทั้งวลี (มีช่องว่าง) · **อย่ารันคำสั่ง `docker rm -f hermes` ที่เจอ** มันจะลบ container `hermes` เดิมของคุณ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   303:   docker rm -f hermes
   824:docker rm -f hermes
   ```
   บรรทัด 824 อยู่ในหัวข้อ Upgrading (`docker.md:814`) · 📋 แปะ 2 บรรทัด
6. **ถ้า error:** `FINDSTR: Cannot open ...` = submodule ยังไม่มา รัน `git submodule update --init` (บท 08)

## 7. ขั้นตอน GitHub ท้ายบท

ทุกขั้นรันที่ [CMD] `D:\hermes-learn\hermes-anatomy` · ยืนยันบน Windows แล้วในบท 11-15 · รายละเอียด 6 ส่วนครบในหน้าเว็บหัวข้อ 7 · **ยังไม่ต้อง merge: แปะผล 📋 ทั้งหมดในข้อความเดียวก่อน Claude อัปเดต PR เดิม แล้วค่อย merge** · PR นี้มีการเอาป้าย "ยังไม่ได้ทดสอบบน Windows" ของบท 15 ออกด้วย

1. **ดูเว็บบท 16 ก่อน merge:** `docker compose up -d` แล้วเปิด `http://127.0.0.1:8080/lessons/16-disk-cleanup.html` (ถ้าตั้ง `WEB_PORT` ไว้ ใช้เลขนั้น) · บนเครื่อง: มี container `hermes-anatomy-web-1` · GitHub: ไม่เปลี่ยน
2. **ดึงการแก้ล่าสุดของ PR:** `git pull` (บน branch ของ PR) · บนเครื่อง: ได้ commit ผลจริงจาก Windows
3. **เช็ก build ของ PR:** `gh pr checks 40` ต้องเห็น `build` `pass`
4. **merge:** `gh pr merge 40 --merge` · GitHub: `main` ได้บท 16 · undo: ปุ่ม Revert ในหน้า PR
5. **กลับ main:** `git switch main`
6. **ดึงของล่าสุด:** `git pull`
7. **submodule:** `git submodule update --init` (หมุดไม่เปลี่ยน ไม่มี output)
8. **เช็ก:** `git log --oneline -5` บนสุดเป็น `Merge pull request #40 ...` และ `git status` = clean
9. **ติด tag:** `gh release create lesson-16 --target main --title "Lesson 16" --generate-notes` · undo: `gh release delete lesson-16 --cleanup-tag`
10. **สร้าง /v/16/ (หลังติด tag):** `gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main`
11. **ปิดเว็บ:** `docker compose down`

## 8. Checklist

- [ ] อ่าน `docker system df` ได้ทุกคอลัมน์ และรู้ว่า RECLAIMABLE ≠ ขยะ 📋
- [ ] วัดขนาด `docker_data.vhdx` ก่อนและหลัง 📋
- [ ] ดูว่า prune จะลบอะไรด้วย filter (container ที่หยุด, volume ไม่มีเจ้าของ, dangling image) โดยไม่ลบ 📋
- [ ] build `lesson16-fat` แล้วเห็นทุกแถวของ system df ขยับ 📋 และแยกรายตัวด้วย `-v | findstr` 📋
- [ ] เห็น SIZE ของชั้นเขียนได้ด้วย `ps -s` 📋
- [ ] `rmi` / `volume rm` ของที่ใช้อยู่ถูกปฏิเสธ 📋
- [ ] build `v2` แล้ว container ถูกสร้างใหม่ และเช็ก image เก่าของบทนี้ด้วย filter "และ" 📋
- [ ] `tag` + `rmi` ได้แค่ `Untagged` 📋
- [ ] `down -v --rmi local --dry-run` ก่อน แล้วค่อยลบจริง ไม่เหลือของ `lesson16`
- [ ] อ่านเพดาน build cache ใน Docker Desktop 📋
- [ ] เจอ `docker rm -f hermes` ใน docs บรรทัด 303 และ 824 📋 และรู้ว่าห้ามรันบนเครื่องนี้
- [ ] ตอบ quiz ครบ
- [ ] แปะผล 📋 ทั้งหมดในข้อความเดียว → Claude อัปเดต PR → merge PR #40, ติด tag `lesson-16`, รัน `gh workflow run pages.yml`

## 9. Quiz

1. `docker system df` บอก Images RECLAIMABLE 4.6GB แปลว่าอะไร → **image ขนาดนั้นไม่มี container ใช้อยู่ตอนนี้ และ `image prune -a` จะลบได้** ไม่ได้แปลว่าเป็นขยะ (เช่น image Hermes ที่ยังไม่ได้รัน)
2. คำสั่งไหนลบเฉพาะของบทนี้แน่นอน → **`docker compose down -v --rmi local` ในโฟลเดอร์ `labs\16-disk`** (ไม่ใช่ `docker system prune` ซึ่งทำทั้งเครื่อง)
3. `docker rmi lesson16-copy:lab` (ชื่อที่ติดเพิ่มให้ alpine) ได้ `Untagged` อย่างเดียว แปลว่า → **ลบแค่ป้ายชื่อ ข้อมูลของ image ยังอยู่เพราะ `alpine:3.24.4` ยังชี้อยู่**
4. ถ้ารัน Hermes โดยลืม mount `/opt/data` แล้วรัน `docker volume prune` จะเกิดอะไร → **ข้อมูล Hermes (config, session, memory) ใน anonymous volume ที่ `Dockerfile:557` สร้างให้ อาจหายถาวร** (ถ้า container ถูกลบไปแล้ว)
5. ลบ image 5 GB ใน Docker แล้วไฟล์ `docker_data.vhdx` บน C: เป็นยังไง → **มักไม่หดเอง** ที่ว่างอยู่ข้างใน VM และ Docker ใช้ซ้ำก่อนขยายไฟล์

## 10. คำถามค้าง

- ผู้เรียนรันผ่านทุกขั้นแล้ว ยังไม่ได้แปะค่าละเอียดของ: Docker Desktop ใช้ containerd image store ไหม (ถ้าไม่ใช่ ขั้นที่ 19 อาจเห็น `<none>` ค้าง), ขนาด `docker_data.vhdx` หลังลบ, ค่า `builder.gc` ใน Docker Engine settings, `--dry-run` มีใน Compose ของ Docker Desktop 4.55
- การบีบ `docker_data.vhdx` ให้เล็กลงบน Windows (ต้องปิด Docker และ `wsl --shutdown`) ยังไม่สอน ถ้าดิสก์ C: ใกล้เต็มจะทำเป็นบทเสริม
- บท 26: ลบ image Hermes เวอร์ชันเก่าหลังอัปเดตด้วยชื่อ/digest ที่ระบุ

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 11. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| `docker system df` | สรุปว่า Docker ใช้ดิสก์ไปเท่าไหร่ แยกเป็น Images, Containers, Local Volumes, Build Cache (ไม่นับ bind mount บน D:) | เหมือนใบสรุปค่าใช้จ่ายรายเดือนแยกหมวด ดูว่าเงินหายไปกับอะไร |
| RECLAIMABLE | ขนาดที่ `prune` จะลบได้ = ของที่ไม่มี container ใช้อยู่ตอนนี้ ไม่ได้แปลว่าเป็นขยะ (เช่น image ของ Hermes ที่ยังไม่ได้รัน) | เหมือนของในตู้ที่ไม่ได้ใช้เดือนนี้ ทิ้งได้ แต่ไม่ได้แปลว่าไม่สำคัญ |
| prune | คำสั่งลบของที่ไม่มีใครใช้แบบเหมาเข่ง เช่น `docker image prune`, `docker system prune` ลบทุก project ในเครื่อง ไม่ใช่แค่ของบทนี้ จึงต้องดูก่อนลบ | เหมือนจ้างคนมาเก็บกวาดทั้งบ้าน เขาทิ้งทุกอย่างที่ดูไม่ได้ใช้ รวมของที่เราตั้งใจเก็บไว้ด้วย |
| dangling image (`<none>:<none>`) | image ที่เสียชื่อไปแล้วเพราะ image ใหม่มาใช้ชื่อเดิม (หลัง pull หรือ build ใหม่) มักลบได้ | เหมือนกุญแจเก่าที่เปลี่ยนแม่กุญแจไปแล้ว ไม่มีป้ายชื่อและไม่เปิดอะไรอีก |
| build cache | ผลของแต่ละบรรทัดตอน build ที่ Docker เก็บไว้ build ครั้งต่อไปถ้าบรรทัดนั้นไม่เปลี่ยนก็ใช้ของเดิม เร็วขึ้นมาก | เหมือนเตรียมวัตถุดิบหั่นไว้ในตู้เย็น ทำกับข้าวรอบหน้าไม่ต้องหั่นใหม่ |
| SHARED SIZE / UNIQUE SIZE | SHARED = layer ที่ใช้ร่วมกับ image อื่น UNIQUE = ส่วนของ image นี้เท่านั้น ลบ image หนึ่งตัวได้พื้นที่คืนแค่ UNIQUE | เหมือนรูมเมตใช้ตู้เย็นร่วมกัน คนหนึ่งย้ายออก ตู้เย็นยังอยู่ ได้ที่คืนแค่ของส่วนตัวของเขา |
| ลบใน Docker แล้ว C: ไม่ว่างทันที | ไฟล์ `.vhdx` ขยายเองแต่ไม่หดเอง ลบของใน Docker แล้วพื้นที่ว่างอยู่ในไฟล์ ต้องสั่งย่อไฟล์แยกต่างหากถึงจะคืนให้ C: | เหมือนลูกโป่งที่เป่าพองแล้ว เอาของออกข้างในก็ไม่แฟบเอง ต้องปล่อยลมเอง |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [disk image (.vhdx)](07-docker-desktop.md) (บท 07) · [layer](10-image-container.md) (บท 10) · [anonymous volume](13-volume-bind.md) (บท 13)
<!-- glossary:end -->
