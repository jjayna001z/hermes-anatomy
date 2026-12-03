# บท 07: ตั้งค่า Docker Desktop และย้าย disk image ไป D:

- Phase 0: เตรียมเครื่อง · anatomy: `docker`, `host` · shell: CMD, Docker Desktop UI · issue [#18](https://github.com/jjayna001z/hermes-anatomy/issues/18) · PR #19
- หน้าเว็บ: `site/lessons/07-docker-desktop.html` (ล่าสุด) และ `/v/07/` (snapshot หลังติด tag `lesson-07`)
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

เครื่องผู้เรียนมี Docker Desktop แล้ว (บท 06: distro `docker-desktop` Running) บทนี้จึง: เช็กเวอร์ชัน, ย้าย disk image
(ไฟล์ดิสก์เสมือน `.vhdx` ที่เก็บ image/container/volume ทั้งหมด) ไป `D:\hermes-learn\docker-disk`, รัน `hello-world`
และส่อง `/proc/version` กับ fstype ของ bind mount ใน container · ขั้นติดตั้ง (ขั้นที่ 2) เขียนไว้สำหรับเครื่องใหม่

> **ยังไม่ได้ทดสอบบน Windows** ทุกขั้น · ผลจริงจาก cloud (Docker Engine 29.9.3 บน Linux): `hello-world`, `/proc/version`, `mountinfo`
> ขั้นที่มี 📋 ขอแค่บรรทัดที่บอก หรือพิมพ์ "ผ่าน" · เปิด Docker Desktop ไว้ก่อนทุกขั้นที่ใช้ `docker`

## 1. ภาพรวม

1. `docker.exe` ใน CMD เป็น **client** ส่งคำสั่งไป **Docker Engine** (daemon) ใน distro `docker-desktop` บน WSL2 VM ผ่าน context `desktop-linux` (ชื่อยังไม่ยืนยัน)
2. engine เก็บทุกอย่างใน `/var/lib/docker` ซึ่งอยู่ในไฟล์ `.vhdx` บน Windows ค่าเริ่มต้น `%LOCALAPPDATA%\Docker\wsl` ([docs](https://docs.docker.com/desktop/features/wsl/)) เปลี่ยนได้ที่ Settings → Resources → Advanced
3. เวอร์ชันที่แนะนำก่อนย้าย: **4.98.0 ขึ้นไป** ตาม [release notes](https://docs.docker.com/desktop/release-notes/): 4.91.0 แก้บั๊กย้ายแล้วดิสก์หายถ้าถูกขัดจังหวะ, 4.92.0 (Windows) แก้บั๊กย้ายข้ามไดรฟ์ล้มเสมอ, 4.97.0 (Windows) ย้ายกลับโฟลเดอร์เดิมได้, 4.98.0 แก้บั๊ก copy นานเกิน 5 นาทีแล้วล้ม · รุ่นล่าสุดตอนเขียน 4.101.0 (2026-11-30)
4. ข้อขัดกันใน docs: หน้า [Settings](https://docs.docker.com/desktop/settings-and-maintenance/settings/) ระบุ Disk image location ว่าใช้กับ "Mac, Linux, Windows Hyper-V" แต่หน้า WSL บอกให้เปลี่ยนที่ Resources → Advanced และ release notes 4.92/4.97 พูดถึงการย้ายบน Windows · ยึดหน้าจอจริงของผู้เรียน (ยังไม่ยืนยัน)
5. ชื่อไฟล์ `disk\docker_data.vhdx` (ใหญ่) และ `main\ext4.vhdx` (เล็ก) มาจาก [กระทู้ forum ของ Docker](https://forums.docker.com/t/troubles-with-moving-docker-desktop-data-to-new-disk-in-version-4-46/149875) ยังไม่ยืนยัน

ผลจริงจาก cloud:

```text
$ docker run --rm hello-world
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
4f55086f7dd0: Pull complete
Digest: sha256:1e4c05b897a751332ce85c7e9449da2d93514ea2dea6dbb0e2753c9e949b2bfa
Status: Downloaded newer image for hello-world:latest
Hello from Docker!
This message shows that your installation appears to be working correctly.
$ docker run --rm node:22-alpine cat /proc/version
Linux version 6.18.44-fc-v1157 (builder@sandboxing) (gcc (GCC) 15.3.0, GNU ld (GNU Binutils) 2.46) #1 SMP PREEMPT_DYNAMIC @0
$ docker run --rm -v /tmp/hd:/opt/data:ro node:22-alpine grep /opt/data /proc/self/mountinfo
116 95 254:0 /tmp/hd /opt/data ro,relatime - ext4 /dev/vda rw,discard,no_prefetch_block_bitmaps,resv_strict,resuid=65534,resgid=65534
```

## 2. รูปแบบข้อมูล

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน Windows |
|---|---|---|---|---|---|---|
| `Server: Docker Desktop` | string `4.x.y (build)` | เวอร์ชัน Docker Desktop ต้อง ≥ 4.98.0 ก่อนย้าย | installer / ตัวอัปเดต | `docker version` | ไม่มี | ไม่มี |
| `Context` | string | engine ที่ client คุยด้วย (`desktop-linux` ยังไม่ยืนยัน) | Docker Desktop | `docker.exe` | ไม่มี | `%USERPROFILE%\.docker` (ยังไม่ยืนยัน) |
| Disk image location | path | ที่เก็บดิสก์ | ผู้ใช้ (ขั้นที่ 5) | Docker Desktop ตอนเริ่ม engine | ไม่มี | `%APPDATA%\Docker\settings-store.json` (ชื่อ key ยังไม่ยืนยัน) |
| `docker_data.vhdx` | VHDX | image/container/volume | Docker Desktop | WSL2 VM | engine: `/var/lib/docker` | `%LOCALAPPDATA%\Docker\wsl\disk\` → ใต้ `D:\hermes-learn\docker-disk` |
| `ext4.vhdx` | VHDX | ระบบของ distro `docker-desktop` | Docker Desktop | WSL2 VM | ไม่มี | `%LOCALAPPDATA%\Docker\wsl\main\` (ย้ายด้วยหรือไม่ ยังไม่ยืนยัน) |
| `/proc/version` | string | kernel ของ WSL2 VM | kernel | `is_wsl()` | `/proc/version` | ไม่มี |
| fstype ใน mountinfo | string หลัง ` - ` | ชนิด filesystem ของ bind mount | engine | `_mountinfo_fstype()` | `/proc/self/mountinfo` | ต้นทาง `D:\hermes-learn\hermes-data` |

## 3. อ้างอิงโค้ด

- `terminal_backends/docker.py:281-300` `find_docker()` = `HERMES_DOCKER_BINARY` → `shutil.which("docker")` → `podman` → `_DOCKER_SEARCH_PATHS` (`:44-48` มีแค่ path ของ macOS) บน Windows จึงพึ่ง PATH อย่างเดียว
- `hermes_cli/web_routers/tools.py:72` ข้อความ `Docker CLI not found — install Docker Desktop, docker-ce, or Podman.` และ `:76` รัน `docker version` (timeout 2 วินาที) ใน `_probe_docker_backend()` (`:57`) = มี CLI แต่ engine ไม่ตอบ ก็ไม่ผ่าน
- `hermes_platform/host/runtime.py:17-26` `is_wsl()` = `"microsoft" in /proc/version` (ขั้นที่ 8)
- `sqlite_support.py:205-212` คอมเมนต์และ `_CROSS_VM_FSTYPES = {virtiofs, fuse.virtiofs, 9p, 9p2000, 9p2000.l, 9p2000.u}`, `:262-282` `_mountinfo_fstype()` = mount point ที่ยาวที่สุดที่ครอบโฟลเดอร์ แล้วเอาคำแรกหลัง ` - `, `:285-289` `_detect_cross_vm_fs()` = เฉพาะ Linux และ fstype อยู่ในชุด (ขั้นที่ 9)
- `docker-compose.windows.yml:2-5` compose สำหรับ Docker Desktop Windows (ไม่มี `network_mode: host`) และ `:17-18` mount `${USERPROFILE}/.hermes:/opt/data` (เราใช้ `D:\hermes-learn\hermes-data` ในบท 20)
- docs `website/docs/user-guide/docker.md:387` = bind mount บน Docker Desktop Windows เป็น **9p / drvfs** · ชุด `_CROSS_VM_FSTYPES` ไม่มี `drvfs` ถ้าขั้นที่ 9 ได้ fstype นอกชุด = docs กับโค้ดไม่ตรงกัน (บันทึกไว้ ดูบท 21)

## 4. ขั้นตอนบนเครื่องผู้เรียน

ทุกขั้น: **ยังไม่ได้ทดสอบบน Windows** · CMD ธรรมดา (Win+R → `cmd`) และหน้าต่าง Docker Desktop · เปิด Docker Desktop และรอ Engine running ก่อน

#### ขั้นที่ 1: เช็กเวอร์ชันและการเชื่อมต่อ 📋

1. **ทำไปเพื่ออะไร:** ดูเวอร์ชัน Docker Desktop และเช็กว่า client ต่อ engine ได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   docker version
   ```
4. **อธิบาย:** `docker` = client ที่ Docker Desktop ใส่ใน PATH · `version` = พิมพ์ Client (บน Windows) และ Server (engine ใน VM) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่าง):**
   ```text
   Client:
    Version:           29.x.x
    OS/Arch:           windows/amd64
    Context:           desktop-linux

   Server: Docker Desktop 4.101.0 (xxxxxx)
    Engine:
     Version:          29.x.x
     OS/Arch:          linux/amd64
   ```
   แปะบรรทัด `Server:` และ `Context:` · ต่ำกว่า 4.98.0 = ขั้นที่ 3
6. **ถ้า error:** `'docker' is not recognized` = ยังไม่ติดตั้ง (ขั้นที่ 2) หรือใช้หน้าต่างเก่า เปิด CMD ใหม่ · `error during connect` / `failed to connect to the docker API` = Docker Desktop ยังไม่เปิด · Engine เป็น `windows/amd64` = คลิกขวาไอคอนวาฬ → Switch to Linux containers

#### ขั้นที่ 2: (เครื่องใหม่เท่านั้น) ติดตั้ง Docker Desktop

1. **ทำไปเพื่ออะไร:** ติดตั้ง Docker Desktop ด้วย winget (เครื่องผู้เรียนมีแล้ว ข้าม)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · ต้องผ่านบท 06 ก่อน (WSL ≥ 2.1.5 ตาม docs ของ Docker)
3. **คำสั่ง:**
   ```cmd
   winget install -e --id Docker.DockerDesktop
   ```
4. **อธิบาย:** `-e` = ชื่อตรงเป๊ะ · `--id Docker.DockerDesktop` = แพ็กเกจของ Docker · UAC ถามให้กด Yes · ติดตั้งเสร็จ sign out/รีสตาร์ตถ้าขอ เปิด Docker Desktop → Accept (sign in ข้ามได้) · เปลี่ยนอะไร: ติดตั้งโปรแกรม + distro `docker-desktop`
5. **ผลที่ควรเห็น (ตัวอย่าง):** `Found Docker Desktop [Docker.DockerDesktop] Version 4.101.0` ... `Successfully installed` แล้วเปิด CMD ใหม่ไปขั้นที่ 1
6. **ถ้า error:** WSL เก่า = บท 06 ขั้นที่ 8 · ค้าง Starting the Docker Engine = เปิดใหม่หนึ่งครั้ง · undo: `winget uninstall -e --id Docker.DockerDesktop` (ลบ image/container ด้วย)

#### ขั้นที่ 3: (ถ้าต่ำกว่า 4.98.0) อัปเดต และเช็ก WSL 2 engine

1. **ทำไปเพื่ออะไร:** ให้ได้เวอร์ชันที่แก้บั๊กการย้ายดิสก์แล้ว และยืนยันว่าใช้ WSL 2 backend
2. **เปิดที่ไหน:** [Docker Desktop UI] หน้าต่าง Docker Desktop → Settings (เฟือง)
3. **ขั้นตอน:** General → ติ๊ก **Use the WSL 2 based engine** อยู่ (ไม่มีตัวเลือกให้เห็นก็ข้าม) · Software updates → Check for updates → Download → Update and restart
4. **อธิบาย:** WSL 2 backend เร็วกว่า Hyper-V ตาม docs · ทางเลือก [CMD]: `winget upgrade -e --id Docker.DockerDesktop` · เปลี่ยนอะไร: เวอร์ชันโปรแกรม container ที่รันอยู่หยุดระหว่างอัปเดต
5. **ผลที่ควรเห็น:** รัน `docker version` ซ้ำ Server ≥ 4.98.0
6. **ถ้า error:** ติ๊ก WSL 2 ไม่ได้ = แปะข้อความก่อนทำขั้นที่ 5 · undo: ไม่จำเป็น

#### ขั้นที่ 4: ดูดิสก์บน C: ก่อนย้าย 📋

1. **ทำไปเพื่ออะไร:** รู้ว่าดิสก์อยู่ไหนและใหญ่เท่าไร
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   dir /s "%LOCALAPPDATA%\Docker\wsl\*.vhdx"
   ```
4. **อธิบาย:** `/s` = ค้นโฟลเดอร์ย่อย · `%LOCALAPPDATA%` = `C:\Users\<ชื่อ>\AppData\Local` · `*.vhdx` = เฉพาะไฟล์ดิสก์เสมือน · ใส่ `"..."` กันช่องว่าง · ลบชื่อผู้ใช้ออกก่อนแปะได้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่าง):** `Directory of C:\Users\...\AppData\Local\Docker\wsl\disk` + `docker_data.vhdx` หลาย GB และ `...\wsl\main` + `ext4.vhdx` · D: ต้องว่างมากกว่าขนาดนี้
6. **ถ้า error:** `File Not Found` = อาจย้ายไปแล้ว ดูช่องในขั้นที่ 5 · `The system cannot find the path specified` = path ผิด หรือใช้ Hyper-V

#### ขั้นที่ 5: ย้าย Disk image location

1. **ทำไปเพื่ออะไร:** ไม่ให้ image หลาย GB ของ Hermes กิน C:
2. **เปิดที่ไหน:** [Docker Desktop UI] Settings → Resources → Advanced
3. **ขั้นตอน:** Stop container ที่ Running ทั้งหมด → ช่อง **Disk image location** → Browse → `D:\hermes-learn\docker-disk` → **Apply & restart** → รอจนเสร็จ ห้ามปิดหน้าต่าง/เครื่อง
4. **อธิบาย:** Docker Desktop หยุด engine, copy `.vhdx` ไปที่ใหม่, เริ่ม engine ใหม่ image/container ไม่หาย · ใช้ดิสก์ในเครื่อง ไม่ใช่ USB · เปลี่ยนอะไร: ไฟล์ดิสก์ย้ายจาก C: ไป D: · บน GitHub: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** แถบความคืบหน้า → Engine running → ช่องแสดง path ใหม่ (ข้อความจริงยังไม่ยืนยัน)
6. **ถ้า error:** ไม่มีช่องนี้ = หยุด แปะภาพหน้าจอ (ไม่ใช้ `wsl --export/--import`) · ถามว่าใช้ดิสก์เดิมหรือแทนที่ = ยกเลิกแล้วบอก Claude · ย้ายไม่สำเร็จ = เช็กเวอร์ชันและที่ว่าง, โฟลเดอร์ไม่เปิด compression/encryption (ยังไม่ยืนยัน) · ค้าง Starting = Quit แล้วเปิดใหม่ · undo: ทำขั้นนี้ซ้ำแล้วเลือก `%LOCALAPPDATA%\Docker\wsl`

#### ขั้นที่ 6: ยืนยันว่าดิสก์อยู่บน D: 📋

1. **ทำไปเพื่ออะไร:** เห็นไฟล์ `.vhdx` ในโฟลเดอร์ใหม่
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ (หลัง Engine running)
3. **คำสั่ง:**
   ```cmd
   dir /s "D:\hermes-learn\docker-disk\*.vhdx"
   ```
4. **อธิบาย:** `/s` เจอแม้ Docker สร้างโฟลเดอร์ย่อยเอง (ชื่อยังไม่ยืนยัน) · แล้วรันคำสั่งขั้นที่ 4 ซ้ำดูว่าที่ C: เหลืออะไร · ดูค่าตั้งได้ด้วย `type "%APPDATA%\Docker\settings-store.json"` (ไม่ต้องแปะ) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น (ตัวอย่าง):** `Directory of D:\hermes-learn\docker-disk\DockerDesktopWSL\disk` + `docker_data.vhdx` ขนาดใกล้ขั้นที่ 4 · ที่ C: ไม่มี `docker_data.vhdx` แล้ว
6. **ถ้า error:** `File Not Found` = ยังย้ายไม่เสร็จ/ไม่สำเร็จ · เจอทั้ง C: และ D: = ห้ามลบเอง บอก Claude

#### ขั้นที่ 7: container ตัวแรก 📋 ("ผ่าน")

1. **ทำไปเพื่ออะไร:** ยืนยันว่า client, engine, registry และดิสก์ใหม่ทำงานครบ
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   docker run --rm hello-world
   ```
4. **อธิบาย:** `run` = สร้างและรัน container (ดึง image ก่อนถ้ายังไม่มี) · `--rm` = ลบ container เมื่อจบ · `hello-world` = image ทดสอบ · เปลี่ยนอะไร: มี image `hello-world` ในดิสก์ (`docker images` ดู, `docker image rm hello-world` ลบ)
5. **ผลที่ควรเห็น (ผลจริงจาก cloud):** `Hello from Docker!` (ดูข้อ 1)
6. **ถ้า error:** `error during connect` = engine ยังไม่ทำงาน · `TLS handshake timeout` / `context deadline exceeded` = เน็ต ลองใหม่ · `toomanyrequests` = Docker Hub จำกัดจำนวนครั้ง รอแล้วลองใหม่

#### ขั้นที่ 8: kernel ใน container 📋

1. **ทำไปเพื่ออะไร:** ดูว่า container ใช้ kernel ของ WSL2 (บท 06: `6.6.87.2-1`)
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ · คำสั่งรันข้างใน container แล้วจบ ไม่ต้องเข้า/ออก shell
3. **คำสั่ง:**
   ```cmd
   docker run --rm node:22-alpine cat /proc/version
   ```
4. **อธิบาย:** `node:22-alpine` = image ของเว็บบทเรียน (ใช้ต่อบท 09) · `cat /proc/version` = รันใน container · เปลี่ยนอะไร: ดึง image ~50 MB · undo: `docker image rm node:22-alpine` (เก็บไว้ดีกว่า บท 09 ใช้ต่อ)
5. **ผลที่ควรเห็น (ตัวอย่าง):** `Linux version 6.6.87.2-microsoft-standard-WSL2 ...` · มี `microsoft` = `is_wsl()` ใน container เป็นจริง
6. **ถ้า error:** เลขไม่ตรงบท 06 = รัน `wsl --version` ซ้ำแล้วแปะทั้งคู่ · pull ไม่ผ่าน = ดูขั้นที่ 7

#### ขั้นที่ 9: fstype ของ bind mount จาก D: 📋

1. **ทำไปเพื่ออะไร:** เห็นข้อมูลเดียวกับที่ Hermes ใช้ตัดสินโหมด SQLite
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   docker run --rm -v D:\hermes-learn\hermes-data:/opt/data:ro node:22-alpine grep /opt/data /proc/self/mountinfo
   ```
4. **อธิบาย:** `-v D:\hermes-learn\hermes-data:/opt/data:ro` = bind mount ฝั่ง Windows ↔ `/opt/data` ฝั่ง container (path ของ Hermes) `:ro` = อ่านอย่างเดียว · Docker แยก `D:` ออกจากตัวคั่น `:` ได้เอง · `grep /opt/data /proc/self/mountinfo` = บรรทัดของ mount นี้ ดูคำแรกหลัง ` - ` = fstype · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ผลจริงจาก cloud `... /opt/data ro,relatime - ext4 /dev/vda ...` · บน Windows คาดว่าไม่ใช่ ext4 (docs: 9p / drvfs · ยังไม่ยืนยัน)
6. **ถ้า error:** ไม่มี output = ลืม `-v` หรือพิมพ์ฝั่ง `/opt/data` ผิด (พิมพ์ฝั่ง `D:\...` ผิดยังมี output แต่ Docker อาจสร้างโฟลเดอร์ใหม่ที่ path ผิดนั้น เช็กใน File Explorer) · `invalid volume specification` = มีช่องว่างแทรก copy ใหม่ · ถามเรื่อง file sharing = อนุญาตเฉพาะ `D:\hermes-learn` (ยังไม่ยืนยันว่าจะถาม)

## 5. ขั้นตอน GitHub ท้ายบท

[CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่ได้ทดสอบบน Windows · บนเครื่อง: ไม่เปลี่ยน

1. `gh pr checks 19 -R jjayna001z/hermes-anatomy` = ต้องเห็น `build` `pass` (อ่านด้วย `gh pr view 19 -R ...`, `--web` เปิดเบราว์เซอร์)
2. `gh pr merge 19 -R jjayna001z/hermes-anatomy --merge` = `main` บน GitHub ได้บทนี้ · undo: ปุ่ม Revert
3. `gh release create lesson-07 -R jjayna001z/hermes-anatomy --target main --title "Lesson 07" --generate-notes` · undo: `gh release delete lesson-07 -R jjayna001z/hermes-anatomy --cleanup-tag`
4. บอก Claude Claude จะรัน workflow pages ให้เกิด `/v/07/` และปิด issue #18

## 6. คำถามค้าง

- เวอร์ชัน Docker Desktop และ WSL 2 based engine บนเครื่องผู้เรียน
- ช่อง Disk image location บน WSL 2 backend (docs ขัดกัน ดูข้อ 1.4)
- ชื่อโฟลเดอร์ย่อยใน `docker-disk` และ `ext4.vhdx` ย้ายด้วยหรือไม่
- `/proc/version` ใน container มี `microsoft` หรือไม่ (ถ้ามี `WSL_ENVIRONMENT_HINT` จะชี้ `/mnt/d/` ที่ไม่มีใน container บท 35)
- fstype ของ bind mount จาก D: เทียบกับ `_CROSS_VM_FSTYPES` และ docs `docker.md:387` (บท 21)

## 7. Definition of Done

- [x] `notes/07-docker-desktop.md`, หน้า `lessons/07-docker-desktop.html`, flow `flows/07-docker-desktop.json`
- [x] check และ build ผ่าน (ทดสอบใน cloud)
- [ ] ผู้เรียนรันขั้นที่ 1, 4-9 บน Windows (📋 หรือ "ผ่าน")
- [ ] ผู้เรียน merge PR, ติด tag `lesson-07`, `/v/07/` เปิดได้, ปิด issue #18
