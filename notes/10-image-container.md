# บท 10: image กับ container

- Phase 1: พื้นฐาน Docker · anatomy: `docker` · shell: CMD, Container · issue [#24](https://github.com/jjayna001z/hermes-anatomy/issues/24) · PR #25
- หน้าเว็บ: `site/lessons/10-image-container.html` (ล่าสุด) และ `/v/10/` (snapshot หลังติด tag `lesson-10`)
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

บทแรกของ Phase 1: แยก **image** (แม่พิมพ์อ่านอย่างเดียว ประกอบจากชั้น ๆ เรียกว่า layer) กับ **container** (ของที่รันจาก image บวกชั้นเขียนได้ของตัวเอง) ให้ออก
ลองกับ `alpine:3.24.4` (Linux จิ๋ว ดาวน์โหลดราว 4 MB) จะได้ไม่เปลือง C: แล้วโยงกลับไปที่ Hermes: image ของ Hermes เป็น stateless ข้อมูลจริงอยู่ใน `/opt/data` ซึ่งบท 20 จะ bind mount ออกมาที่ `D:\hermes-learn\hermes-data`

> **ยืนยันบน Windows แล้ว:** ขั้นที่ 1, 2, 4, 5, 6 (ผู้เรียนแปะผลจริง 2026-12-04) ขั้นอื่น**ยังไม่ได้ทดสอบบน Windows** · output เป็น**ผลจริงจาก cloud** (Docker Engine 29.9.3 บน Linux, containerd image store, วันที่ 2026-12-04) ยกเว้นที่เขียนว่าตัวอย่าง · ID และเวลาของ container บนเครื่องคุณจะไม่ตรงกับนี้ (สุ่มใหม่ทุกครั้ง)
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก หรือพิมพ์ "ผ่าน" · ต้องเปิด Docker Desktop ก่อน (ไอคอนวาฬที่ taskbar ขึ้น Engine running)

## 1. ภาพรวม

| | image | container |
|---|---|---|
| คืออะไร | แม่พิมพ์: ไฟล์ระบบ + ค่าตั้ง (`Cmd`, `Env`) อ่านอย่างเดียว | สิ่งที่สร้างจาก image แล้วรัน มีชั้นเขียนได้บาง ๆ ของตัวเองซ้อนข้างบน |
| ได้มาจาก | `docker pull` (จาก registry เช่น Docker Hub) หรือ build จาก `Dockerfile` | `docker run` (= create + start) |
| ดูด้วย | `docker images` | `docker ps -a` (`-a` = รวมตัวที่หยุดแล้ว) |
| ชื่อ | `ชื่อ:tag` เช่น `alpine:3.24.4` หรือ `ชื่อ@sha256:digest` | `--name` ที่ตั้งเอง หรือชื่อสุ่ม เช่น `quirky_newton` |
| ลบ | `docker image rm` (ลบไม่ได้ถ้ายังมี container ใช้อยู่) | `docker rm` (ไฟล์ที่ container เขียนหายไปด้วย) |
| เทียบ | ไฟล์ติดตั้งโปรแกรม / แม่พิมพ์ขนม | โปรแกรมที่เปิดอยู่ / ขนมแต่ละชิ้น |

1. **tag กับ digest:** `alpine:3.24.4` = ป้ายชื่อ ย้ายไปชี้ของใหม่ได้ (เช่น `latest`) · `sha256:f59abe...` = ลายนิ้วมือของเนื้อหา เปลี่ยนไม่ได้ · compose ของบท 09 ล็อก `node:22-alpine@sha256:1314...` · ใน cloud ที่ pull ด้วย digest อย่างเดียว image แสดงเป็น `node@sha256:1314...` (ไม่มี tag) · บนเครื่องผู้เรียนแสดงเป็น `node:22-alpine` แถวเดียว ID `1314fb30ec37` = 12 ตัวแรกของ digest ที่ล็อก แปลว่าเป็น image ตัวเดียวกันเป๊ะ (ผลจริงจาก Windows)
2. **layer ใช้ร่วมกันได้:** `node:22-alpine` = layer ของ alpine 3.24.4 (`sha256:75f1d965...`) + อีก 3 layer ตอน pull alpine จึงไม่ต้องดาวน์โหลด layer นั้นซ้ำ (cloud ขึ้น `Already exists` ส่วน Windows ไม่แสดงบรรทัดของ layer นั้นเลย) ดิสก์ไม่เสียซ้ำ
3. **container มีชั้นเขียนได้ของตัวเอง:** `touch /hello-from-a.txt` ใน `lesson10-a` → `docker diff` เห็น `A /hello-from-a.txt` · container ใหม่จาก image เดียวกันไม่เห็นไฟล์นี้ · `docker rm` แล้วไฟล์หายไปด้วย
4. **container จบเมื่อคำสั่งหลักจบ:** `touch` เสร็จใน 0.1 วินาที STATUS จึงเป็น `Exited (0)` (เลข 0 = สำเร็จ) container ยังอยู่จนกว่าจะ `docker rm` ยกเว้นใส่ `--rm`
5. **ทำไมเรื่องนี้สำคัญกับ Hermes:** ถ้าเก็บ config/session ไว้ในชั้นเขียนได้ของ container พอลบ container (เช่นตอนอัปเดต image) ข้อมูลหายหมด Hermes จึงเก็บทุกอย่างที่ `/opt/data` และ docs บอกว่า image เป็น stateless (`docker.md:14`) บท 13 และ 20 จะ mount `/opt/data` ออกมาที่ D:

## 2. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `IMAGE` ของ `docker images` | string `ชื่อ:tag` หรือ `ชื่อ@sha256:...` | ชื่อที่ใช้อ้าง image | `docker pull` | `docker run` | ไม่มี | ไม่มี (อยู่ใน `docker_data.vhdx` บน C:) |
| `ID` | hex 12 ตัวแรกของ `sha256` | ID ของ image (alpine: `f59abe656b69`) | engine | ผู้เรียน, `docker image rm <ID>` | ไม่มี | ไม่มี |
| `DISK USAGE` / `CONTENT SIZE` | ขนาด | ที่ใช้บนดิสก์รวมแตกไฟล์แล้ว (13MB) / ขนาดที่ดาวน์โหลดแบบบีบอัด (3.94MB) | engine | ผู้เรียน | ไม่มี | ไม่มี |
| `EXTRA` = `U` | ตัวอักษร | image นี้มี container ใช้อยู่ (In use) | engine | ผู้เรียน | ไม่มี | ไม่มี |
| `Digest:` ตอน pull | `sha256:...` 64 hex | ลายนิ้วมือของ image (alpine 3.24.4: `sha256:f59abe656b692d90...`) | Docker Hub | ผู้เรียน, `compose.yaml` ที่ล็อก digest | ไม่มี | ไม่มี |
| `RootFS.Layers` | list ของ `sha256` | layer ที่ซ้อนกันเป็น image (alpine 1 ชั้น, node 4 ชั้น) | `Dockerfile` ตอน build | engine ตอนสร้าง container | ไม่มี | ไม่มี |
| `Config.Cmd` | list | คำสั่ง default ถ้า `docker run` ไม่ใส่คำสั่ง (alpine: `["/bin/sh"]`) | `CMD` ใน Dockerfile | engine | ไม่มี | ไม่มี |
| `NAMES` ของ `docker ps -a` | string | ชื่อ container (`lesson10-a`) ห้ามซ้ำ | `docker run --name` | `docker rm`, `diff`, `inspect` | ไม่มี | ไม่มี |
| `STATUS` | string | `Up 5 seconds` = รันอยู่ · `Exited (0) ...` = จบแล้ว (เลขในวงเล็บ = exit code) | engine | ผู้เรียน | ไม่มี | ไม่มี |
| `SIZE` ของ `ps -s` | `ชั้นเขียนได้ (virtual รวม image)` | `4.1kB (virtual 9.11MB)` = container เขียนเพิ่มแค่ 4.1kB | engine | ผู้เรียน | ไม่มี | ไม่มี |
| `docker diff` | บรรทัด `A`/`C`/`D` + path | ไฟล์ที่ Added / Changed / Deleted ในชั้นเขียนได้ | engine | ผู้เรียน | `/hello-from-a.txt` | ไม่มี (หายเมื่อ `docker rm`) |
| hostname ใน container | hex 12 ตัว | = CONTAINER ID ย่อ (`Config.Hostname`) | engine | โปรแกรมใน container | `/etc/hostname` | ไม่มี |

## 3. อ้างอิงโค้ด

upstream (a6d60eda):
- `docker-compose.windows.yml:14` และ `:25` `image: nousresearch/hermes-agent:latest` = **image เดียว สอง container** (`container_name: hermes` บรรทัด 15 และ `hermes-dashboard` บรรทัด 26) แบบเดียวกับที่บทนี้รัน alpine หลาย container
- `website/docs/user-guide/docker.md:14` "The image itself is stateless and can be upgraded by pulling a new version without losing any configuration." · `:22` `X.Y.Z` "Use a digest for an exact deployment pin." (เราล็อก `v0.23.6@sha256:0baca7f8...`)
- `Dockerfile:47` `FROM debian:trixie-20261020@sha256:4c25...` = image ของ Hermes ก็สร้างทับ image อื่น (base image) และล็อก digest เช่นกัน · `:591-592` `ENTRYPOINT [ "/opt/hermes/docker/entrypoint-dispatch.sh" ]` / `CMD [ ]` = คำสั่ง default (เหมือน `CMD ["/bin/sh"]` ของ alpine) คอมเมนต์ `:579-582` แสดงว่า `docker run <image> chat -q "hi"` ต่อท้าย entrypoint ยังไง (บท 17-18)
- `terminal_backends/docker.py` (ความหมาย ข: Hermes **ใช้** Docker รัน tool, บท 44) ใช้คำสั่งชุดเดียวกับบทนี้:
  - `_image_available_locally()` `:996-1008` = `docker image inspect <image>` ถ้าไม่มีจึง `docker pull`
  - `_run_command()` `:1018-1033` = `docker run -d --name <name> ... <image> sleep infinity` (container ไม่จบเพราะ `sleep infinity`)
  - `_docker_run()` `:1039` = ตั้งชื่อ `hermes-<8 hex>`
  - `reap_orphan_containers()` `:187-192` = `docker ps -a --filter label=hermes-agent=1 --filter status=exited` แล้ว `:214` `docker rm` = เก็บกวาด container ที่ `Exited` ค้าง แบบเดียวกับขั้นที่ 11 (`docker rm`)

## 4. ขั้นตอนบนเครื่องผู้เรียน

ขั้นที่ 1, 2, 4, 5, 6 ยืนยันบน Windows แล้ว ขั้นอื่น**ยังไม่ได้ทดสอบบน Windows** · CMD ธรรมดา (Win+R → `cmd`) · คำสั่ง docker รันที่โฟลเดอร์ไหนก็ได้ (ไม่ได้ใช้ไฟล์ในโฟลเดอร์) · เปิด Docker Desktop ให้ Engine running ก่อน

#### ขั้นที่ 1: ดู image ที่มีในเครื่อง 📋 (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** เห็นว่าเครื่องเก็บ image อะไรไว้แล้วบ้าง (จากบท 07 และ 09)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   docker images
   ```
4. **อธิบาย:** `docker images` = รายการ image ในเครื่อง (ชื่อยาวคือ `docker image ls`) · `IMAGE` = ชื่อ:tag · `ID` = 12 ตัวแรกของ sha256 · `DISK USAGE` = ที่ใช้บนดิสก์ · `CONTENT SIZE` = ขนาดดาวน์โหลด · `EXTRA` = `U` ถ้ามี container ใช้อยู่ · image เก็บใน `docker_data.vhdx` บน C: ไม่ได้อยู่ใน D: · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก Windows ตัดเหลือแถวที่เกี่ยวกับบทนี้):**
   ```text
                                                                       i Info →   U  In Use
   IMAGE                                          ID             DISK USAGE   CONTENT SIZE   EXTRA
   hello-world:latest                             1e4c05b897a7       25.9kB         9.49kB
   node:22-alpine                                 1314fb30ec37        239MB         61.8MB
   ```
   บรรทัดบนสุด `i Info → U In Use` = คำอธิบายว่า `U` ในคอลัมน์ EXTRA แปลว่ามี container ใช้อยู่ · ID `1314fb30ec37` = 12 ตัวแรกของ digest ที่ `compose.yaml` ล็อกไว้ (`sha256:1314fb30ec37...`) จึงเป็น image เดียวกับที่ container `web` ใช้ · ใน cloud ที่ pull ด้วย digest อย่างเดียว แถวนี้แสดงเป็น `node@sha256:1314...` แทน · เครื่องที่ใช้ Docker มาก่อนจะมี image อื่นอีกหลายแถว ไม่เป็นไร (บท 16 สอนดูพื้นที่และลบของที่ไม่ใช้)
6. **ถ้า error:** `error during connect` ... `dockerDesktopLinuxEngine` = Docker Desktop ยังไม่เปิด รอ Engine running แล้วรันใหม่ · `'docker' is not recognized` = เปิด CMD ใหม่หลังติดตั้ง (บท 07)

#### ขั้นที่ 2: ดาวน์โหลด image เล็ก ๆ 📋 (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** ได้ image ไว้ทดลอง และเห็น digest กับ layer ตอนดาวน์โหลด
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   docker pull alpine:3.24.4
   ```
4. **อธิบาย:** `pull` = ดาวน์โหลดจาก registry (ไม่ใส่ชื่อ registry = Docker Hub, `docker.io/library/`) · `alpine` = ชื่อ image (Linux ขนาดเล็ก) · `:3.24.4` = tag ระบุเวอร์ชันตายตัว ไม่ใช้ `latest` ที่ขยับได้ · เปลี่ยนอะไร: image ใหม่ ~13MB ใน Docker Desktop (C:)
5. **ผลที่ควรเห็น (ผลจริงจาก Windows):**
   ```text
   3.24.4: Pulling from library/alpine
   c35a7d82b8fa: Download complete
   86ff264fe568: Download complete
   Digest: sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf
   Status: Downloaded newer image for alpine:3.24.4
   docker.io/library/alpine:3.24.4
   ```
   `Digest:` ตรงกับ cloud ทุกตัวอักษร (Docker Hub ให้ digest เดียวกันทุกเครื่อง) · layer ของไฟล์ระบบ alpine (`881fc932939e`) ไม่ขึ้นเลย เพราะมีอยู่แล้วจาก `node:22-alpine` (cloud แสดงเป็นบรรทัด `881fc932939e: Already exists`) ที่ดาวน์โหลดจริงมีแค่ 2 ชิ้นเล็ก ๆ (ข้อมูลกำกับของ image)
6. **ถ้า error:** `manifest for alpine:3.24.4 not found` = พิมพ์ tag ผิด · `TLS handshake timeout` / `dial tcp ... i/o timeout` = เน็ตช้า รันใหม่ · undo: `docker image rm alpine:3.24.4`

#### ขั้นที่ 3: ดู layer ของ image

1. **ทำไปเพื่ออะไร:** เห็นว่า image ประกอบจากขั้นตอนใน Dockerfile ซ้อนกัน
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   docker image history alpine:3.24.4
   ```
4. **อธิบาย:** `image history` = แสดงขั้นตอนที่สร้าง image จากบนสุด (ใหม่สุด) ลงล่าง · `ADD alpine-minirootfs...` = ใส่ไฟล์ระบบ 9.09MB · `CMD ["/bin/sh"]` = คำสั่ง default (0B ไม่ใช่ไฟล์ แค่ค่าตั้ง) · `<missing>` = ปกติ หมายถึงขั้นที่ build ที่อื่น ไม่มี ID ในเครื่อง · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   IMAGE          CREATED       CREATED BY                                      SIZE      COMMENT
   f59abe656b69   4 weeks ago   CMD ["/bin/sh"]                                 0B        buildkit.dockerfile.v0
   <missing>      4 weeks ago   ADD alpine-minirootfs-3.24.4-x86_64.tar.gz /…   9.09MB    buildkit.dockerfile.v0
   ```
6. **ถ้า error:** `No such image: alpine:3.24.4` = ยังไม่ได้ทำขั้นที่ 2

#### ขั้นที่ 4: ดู container ทั้งหมด (ก่อนทดลอง) (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** จำไว้ว่าตอนนี้มี container อะไรอยู่ เพื่อเทียบหลังทดลอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   docker ps -a
   ```
4. **อธิบาย:** `ps` = รายการ container ที่**รันอยู่** · `-a` = all รวมที่หยุดแล้ว (ไม่ใส่จะไม่เห็นตัวที่ `Exited`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
   ```
   มีแค่หัวตาราง = ไม่มี container (บท 07 ใช้ `--rm`, บท 09 `docker compose down` แล้ว) · ถ้าเคยใช้ Docker มาก่อนจะเห็น container เก่าที่ `Exited` อยู่ด้วย ไม่เป็นไร ไม่ต้องลบ (ผลจริงจาก Windows: มี 3 ตัวที่ `Exited` อยู่แล้ว) · `Exited (137)` = ถูกบังคับหยุด (137 = 128 + 9 คือสัญญาณ KILL เช่นตอนปิด Docker Desktop) ต่างจาก `Exited (0)` ที่จบเองสำเร็จ
6. **ถ้า error:** `error during connect` = Docker Desktop ยังไม่เปิด

#### ขั้นที่ 5: สร้าง container ที่เขียนไฟล์แล้วจบ (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** สร้าง container ตั้งชื่อเอง ให้มันเขียนไฟล์หนึ่งไฟล์ลงชั้นเขียนได้ของตัวเอง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   docker run --name lesson10-a alpine:3.24.4 touch /hello-from-a.txt
   ```
4. **อธิบาย:** `docker run` = สร้าง container จาก image แล้วเริ่ม · `--name lesson10-a` = ตั้งชื่อเอง (ไม่ตั้งจะได้ชื่อสุ่ม) · `alpine:3.24.4` = image · ทุกอย่างหลังชื่อ image คือคำสั่งที่รัน**ใน container** แทน `CMD` default: `touch` = สร้างไฟล์ว่าง · `/hello-from-a.txt` = path ฝั่ง Linux ใน container (ไม่ใช่ D:) · ไม่มี `--rm` container จึงค้างอยู่หลังจบ · เปลี่ยนอะไร: เกิด container `lesson10-a` สถานะ Exited
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):** ไม่มี output กลับมาที่ prompt ทันที = สำเร็จ
6. **ถ้า error:** `Conflict. The container name "/lesson10-a" is already in use` = เคยรันแล้ว ข้ามไปขั้นที่ 6 ได้เลย หรือ `docker rm lesson10-a` แล้วรันใหม่ · undo: `docker rm lesson10-a` (ขั้นที่ 11)

#### ขั้นที่ 6: ดูสถานะและขนาด container 📋 (ยืนยันบน Windows แล้ว)

1. **ทำไปเพื่ออะไร:** เห็นว่า container ยังอยู่ทั้งที่จบแล้ว และเขียนเพิ่มจาก image แค่นิดเดียว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   docker ps -a -s
   ```
4. **อธิบาย:** `-a` = รวมที่หยุดแล้ว · `-s` = เพิ่มคอลัมน์ SIZE: เลขแรก = ชั้นเขียนได้ของ container · `virtual` = รวม image ข้างใต้ · `Exited (0)` = จบแล้ว exit code 0 (สำเร็จ) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   CONTAINER ID   IMAGE           COMMAND                  CREATED        STATUS                              PORTS     NAMES        SIZE
   32a46b3723f6   alpine:3.24.4   "touch /hello-from-a…"   1 second ago   Exited (0) Less than a second ago             lesson10-a   4.1kB (virtual 9.11MB)
   ```
   ผลจริงจาก Windows: `Exited (0) 8 seconds ago` และ `4.1kB (virtual 9.11MB)` ตรงกับ cloud (ID `945c599cd98e` ต่างตามที่คาด)
6. **ถ้า error:** ไม่เห็น `lesson10-a` = ลืม `-a` หรือขั้นที่ 5 ใส่ `--rm` ไป · `Exited (1)` = คำสั่งพัง แปะบรรทัดนั้นกลับมา

#### ขั้นที่ 7: ดูไฟล์ที่ container เขียนเพิ่ม

1. **ทำไปเพื่ออะไร:** เห็นชั้นเขียนได้ของ container ด้วยตา
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   docker diff lesson10-a
   ```
4. **อธิบาย:** `diff` = เทียบไฟล์ใน container กับ image · `A` = Added (เพิ่ม) · `C` = Changed · `D` = Deleted · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   A /hello-from-a.txt
   ```
6. **ถ้า error:** `No such container: lesson10-a` = พิมพ์ชื่อผิด ดูชื่อจากคอลัมน์ NAMES ในขั้นที่ 6

#### ขั้นที่ 8: container ใหม่จาก image เดียวกัน ไม่เห็นไฟล์นั้น

1. **ทำไปเพื่ออะไร:** พิสูจน์ว่า image ไม่ถูกแก้ ไฟล์อยู่ใน `lesson10-a` ตัวเดียว
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   docker run --rm alpine:3.24.4 ls /hello-from-a.txt
   ```
4. **อธิบาย:** `--rm` = ลบ container ทิ้งทันทีเมื่อจบ (ไม่ค้างใน `ps -a`) · `ls /hello-from-a.txt` = ลองหาไฟล์ · ได้ container ใหม่เอี่ยมจาก image สะอาด · เปลี่ยนอะไร: ไม่เปลี่ยน (container ถูกลบเอง)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   ls: /hello-from-a.txt: No such file or directory
   ```
   ข้อความนี้คือ**ผลที่ถูก** (หาไม่เจอ = image ไม่มีไฟล์นั้น)
6. **ถ้า error:** ถ้าเจอไฟล์ (`/hello-from-a.txt` พิมพ์กลับมา) = ผิดปกติ แปะกลับมา

#### ขั้นที่ 9: เข้าไปข้างใน container แล้วออก

1. **ทำไปเพื่ออะไร:** ใช้ shell ใน container เอง เห็นว่าเป็น Linux แยกจาก Windows
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ → แล้วเป็น [Container] (prompt `/ #`)
3. **คำสั่ง:**
   ```cmd
   docker run -it --rm alpine:3.24.4 sh
   ```
   พอขึ้น `/ #` แล้ว พิมพ์ทีละบรรทัด:
   ```sh
   hostname
   ```
   ```sh
   cat /etc/alpine-release
   ```
   ```sh
   exit
   ```
4. **อธิบาย:** `-i` = ส่งสิ่งที่พิมพ์เข้า container · `-t` = ให้หน้าจอแบบ terminal (มี prompt) · รวมกันเป็น `-it` · `sh` = shell ของ Linux · `/ #` = prompt ใน container (`/` = อยู่ที่ root, `#` = เป็นผู้ใช้ root) · ข้างในใช้คำสั่ง Linux (`ls`, `cat`) ไม่ใช่ `dir`, `type` · `hostname` = ชื่อเครื่องของ container = CONTAINER ID ย่อ · `exit` (หรือ Ctrl+D) = ออก shell → container จบ → `--rm` ลบทิ้ง → กลับมาที่ prompt CMD · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   / # hostname
   7b3b1c4c7d13
   / # cat /etc/alpine-release
   3.24.4
   / # exit
   ```
   แล้ว prompt กลับเป็น `D:\...>` หรือ `C:\...>`
6. **ถ้า error:** `the input device is not a TTY` = รันจาก Git Bash ให้ใช้ CMD · พิมพ์ `dir` แล้วได้ `sh: dir: not found` = ลืมว่าอยู่ใน container · ค้างไม่ขึ้น prompt = กด Enter หนึ่งครั้ง

#### ขั้นที่ 10: ลองลบ image ที่ container ยังใช้อยู่ (ตั้งใจให้ error)

1. **ทำไปเพื่ออะไร:** เห็นว่า container พึ่ง image Docker จึงไม่ยอมลบ image ที่ยังมี container อ้างถึง
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   docker image rm alpine:3.24.4
   ```
4. **อธิบาย:** `image rm` = ลบ image (ชื่อสั้น `docker rmi`) · `lesson10-a` ยังอ้างถึง image นี้อยู่ จึงถูกปฏิเสธ · **ห้ามใส่ `-f`** (บังคับ) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   Error response from daemon: conflict: unable to delete alpine:3.24.4 (must be forced) - container 32a46b3723f6 is using its referenced image f59abe656b69
   ```
   error นี้คือผลที่ถูก
6. **ถ้า error:** ถ้าลบสำเร็จ (`Untagged: alpine:3.24.4`) = `lesson10-a` ถูกลบไปก่อนแล้ว ไม่เสียหาย `docker pull alpine:3.24.4` ใหม่ได้

#### ขั้นที่ 11: ลบ container แล้วเช็กว่า image ยังอยู่ 📋

1. **ทำไปเพื่ออะไร:** เก็บกวาด container ที่จบแล้ว และเห็นว่าลบ container ไม่กระทบ image
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   docker rm lesson10-a
   ```
   ```cmd
   docker ps -a
   ```
   ```cmd
   docker images
   ```
4. **อธิบาย:** `rm` = ลบ container (ต้องหยุดแล้ว ตัวที่ `Up` ต้อง `docker stop` ก่อน) · ชั้นเขียนได้และ `/hello-from-a.txt` หายไปด้วย · `ps -a` เช็กว่าหายแล้ว · `images` เช็กว่า `alpine:3.24.4` ยังอยู่ และ `EXTRA` ไม่มี `U` แล้ว (เก็บไว้ใช้บทหลัง บท 16 สอนลบของที่ไม่ใช้) · เปลี่ยนอะไร: container `lesson10-a` หายจาก Docker Desktop
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):**
   ```text
   lesson10-a
   ```
   ```text
   CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
   ```
   ```text
   IMAGE                                                                          ID             DISK USAGE   CONTENT SIZE   EXTRA
   alpine:3.24.4                                                                  f59abe656b69         13MB         3.94MB
   hello-world:latest                                                             1e4c05b897a7       25.9kB         9.49kB
   node@sha256:1314fb30ec37592d5845e5a160d522c0e680972aa534549940b8d73bde88481a   1314fb30ec37        239MB         61.8MB
   ```
   📋 แปะผล `docker images` ทั้งตาราง (ใช้ตอบคำถามค้าง)
6. **ถ้า error:** `You cannot remove a running container` = container ยังรัน ใช้ `docker stop <ชื่อ>` ก่อน · `No such container` = ลบไปแล้ว

## 5. ขั้นตอน GitHub ท้ายบท

[CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ผลที่ควรเห็นและถ้า error อยู่ในหน้าเว็บหัวข้อ 7 (กล่องละคำสั่ง) · ทุกคำสั่งผ่านบน Windows แล้วในบท 08-09 ยกเว้นที่ติดป้าย

1. `git switch main` แล้ว `git pull` = เริ่มจาก `main` ล่าสุด
2. `gh pr checkout 25` แล้ว `docker compose up -d` = เปิดบท 10 ก่อน merge ที่ `http://127.0.0.1:8080/lessons/10-image-container.html` (container `web` ก็คือ container จาก image `node:22-alpine` (digest `1314...`) แบบเดียวกับบทนี้ ลอง `docker ps -a` ดู)
3. `gh pr checks 25` ต้องเห็น `build` `pass`
4. `gh pr merge 25 --merge` = merge บน GitHub · undo: ปุ่ม Revert ในหน้า PR
5. `git switch main` แล้ว `git pull` และ `git submodule update --init` = ดึง `main` ที่มีบท 10
6. `git log --oneline -5` และ `git status` = บนสุดเป็น `Merge pull request #25`
7. `gh release create lesson-10 --target main --title "Lesson 10" --generate-notes` = tag `lesson-10` บน GitHub · undo: `gh release delete lesson-10 --cleanup-tag`
8. **`gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main` ต้องรันหลังข้อ 7** (build ตอน merge เกิดก่อนมี tag จึงยังไม่มี `/v/10/`) แล้วบอก Claude ปิด issue #24
9. `docker compose down` = ปิดเว็บ (image `node:22-alpine` ยังอยู่)

## 6. คำถามค้าง

- ปิดแล้ว: Docker Desktop 4.55 แสดง `docker images` หัวตารางแบบใหม่เหมือน cloud และมีบรรทัดคำอธิบาย `i Info → U In Use` เพิ่ม · ใช้ containerd image store หรือไม่ ยังไม่ยืนยัน
- ปิดแล้ว: เครื่องผู้เรียนมี `node:22-alpine` แถวเดียว ID `1314fb30ec37` ตรงกับ digest ที่ compose ล็อก · สาเหตุที่ไม่มีแถว `node@sha256:...` แยก (cloud มี) ยังไม่ยืนยัน คาดว่า compose เจอ image digest ตรงในเครื่องแล้วจึงไม่ pull ใหม่ (ใน cloud ถ้า tag `node:22-alpine` ให้ image เดียวกันจะเห็น 2 แถว ID เดียวกัน)
- ปิดแล้ว: pull alpine บน Windows ไม่แสดงบรรทัด `Already exists` แต่ก็ไม่ดาวน์โหลด layer ไฟล์ระบบซ้ำ
- ข้อสังเกตสำหรับบท 20: เครื่องผู้เรียนมี `nousresearch/hermes-agent:latest` / `:stable` (ID `bc79a80fc9cb`) อยู่แล้ว ซึ่งไม่ใช่ `v0.23.6` ที่ปักหมุด (digest `0baca7f8...`) บท 20 จะ pull ด้วย digest ที่ล็อกไว้

## 7. Definition of Done

- [x] `notes/10-image-container.md`, หน้า `lessons/10-image-container.html`, flow `flows/10-image-container.json`
- [x] check และ build ผ่าน (ทดสอบใน cloud)
- [x] ผู้เรียนรันขั้นที่ 1, 2, 4, 5, 6 บน Windows
- [ ] ผู้เรียนรันขั้นที่ 7-11 บน Windows (📋 ขั้นที่ 11)
- [ ] ผู้เรียน merge PR, ติด tag `lesson-10`, รัน pages workflow, `/v/10/` เปิดได้, ปิด issue #24

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 8. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| image | แม่แบบอ่านอย่างเดียวของ container มีไฟล์ระบบและค่าตั้ง (`Cmd`, `Env`) ได้จาก `docker pull` หรือ build ดูด้วย `docker images` | เหมือนแม่พิมพ์ขนม ใช้ทำขนมได้เรื่อย ๆ แม่พิมพ์ไม่เปลี่ยนตามขนมที่ทำ |
| container | สิ่งที่สร้างจาก image แล้วรัน มีไฟล์และ process ของตัวเอง แยกจากเครื่องจริง ดูด้วย `docker ps -a` | เหมือนขนมที่ออกจากแม่พิมพ์ ชิ้นไหนจะแต่งหน้ายังไงก็ได้ ไม่กระทบแม่พิมพ์ |
| layer | ชั้นของไฟล์ที่ซ้อนกันเป็น image แต่ละชั้นเก็บเฉพาะส่วนที่เปลี่ยน image หลายตัวใช้ layer เดียวกันร่วมกันได้ | เหมือนกระดาษใสซ้อนกันบนเครื่องฉาย แต่ละแผ่นวาดเพิ่มนิดหน่อย มองจากบนเห็นเป็นภาพเดียว |
| ชั้นเขียนได้ของ container | ชั้นบาง ๆ ที่ container เขียนไฟล์ใหม่ลงไป อยู่บน layer ของ image ลบ container เมื่อไหร่ไฟล์ในชั้นนี้หายหมด | เหมือนแผ่นใสแผ่นบนสุดที่เขียนด้วยปากกาลบได้ เปลี่ยนแผ่นใหม่ ลายมือเก่าก็หายไป |
| image tag (`:3.24.4`) | ชื่อเวอร์ชันต่อท้ายชื่อ image เช่น `alpine:3.24.4`, `hermes-agent:v0.23.6` ไม่ใส่ = `latest` ซึ่งเปลี่ยนไปเรื่อย ๆ | เหมือนเลขรุ่นของสินค้า "รุ่น 2025" บอกรุ่นได้ แต่ร้านอาจเอาของล็อตใหม่มาใช้ชื่อรุ่นเดิม |
| stateless image | image ที่ไม่เก็บข้อมูลของผู้ใช้ไว้ในตัว ข้อมูลจริงของ Hermes อยู่ที่ `/opt/data` ซึ่ง mount ออกมา จึงเปลี่ยน image ได้โดยข้อมูลไม่หาย | เหมือนเครื่องเล่นเพลงที่เล่นจากแผ่น เปลี่ยนเครื่องใหม่ แผ่นเพลง (ข้อมูล) ก็ยังอยู่ |
| exit code / สถานะ Exited | ตัวเลขที่โปรแกรมคืนตอนจบ `0` = จบปกติ เลขอื่น = มีปัญหา `docker ps -a` แสดงเป็น `Exited (0)` | เหมือนใบรายงานผลหลังเลิกงาน "เรียบร้อย" หรือ "มีปัญหาข้อ 3" |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [registry (Docker Hub)](07-docker-desktop.md) (บท 07)
<!-- glossary:end -->
