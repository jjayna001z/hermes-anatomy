# บท 00: วางโครงเว็บบทเรียน

- Phase 0: เตรียมเครื่อง · anatomy: `site` · issue [#3](https://github.com/jjayna001z/hermes-anatomy/issues/3)
- หน้าเว็บ: `site/lessons/00-lesson-site.html` (ล่าสุด) และ `/v/00/` (snapshot หลังติด tag `lesson-00`)
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

บทนี้ยังไม่แตะ Hermes แต่สร้าง "ห้องเรียน" ที่ทุกบทหลังจากนี้ใช้ คือเว็บบทเรียน บทนี้ไม่มีคำสั่งให้รันบนเครื่อง
งานของผู้เรียนคืออ่าน ตรวจ PR และ merge เองผ่านเบราว์เซอร์

## 1. ศัพท์ใหม่ในบทนี้

| คำ | ความหมายสั้น ๆ |
|---|---|
| static site | เว็บที่เป็นไฟล์สำเร็จรูป (HTML, CSS, JS, JSON) ไม่มีฐานข้อมูล ไม่มีโปรแกรมฝั่ง server ที่ต้องคิดคำตอบ |
| Node | โปรแกรมที่รัน JavaScript นอกเบราว์เซอร์ ใช้รัน dev server และ build |
| container | กล่องที่โปรแกรมหนึ่งตัวรันอยู่ แยกจากเครื่องจริง มีไฟล์ของตัวเอง |
| image | แม่แบบของ container (เช่น `node:22-alpine` = Linux Alpine ที่มี Node 22) |
| bind mount | จับคู่โฟลเดอร์บนเครื่องกับโฟลเดอร์ใน container ให้เป็นโฟลเดอร์เดียวกัน |
| port | เลขช่องทางเข้าโปรแกรมบนเครื่อง เช่น 8080 |
| WSL2 | Windows Subsystem for Linux รุ่น 2 ที่ Docker Desktop ใช้รัน Linux ซ่อนไว้ใน Windows |
| branch | สายงานแยกของ repo งานบทนี้อยู่บน `claude/project-thread-saokt9` ส่วน `main` คือสายหลัก |
| PR (pull request) | คำขอรวมงานจาก branch หนึ่งเข้า `main` |
| tag | ป้ายชื่อที่ชี้ commit หนึ่งตัวตลอดไป เช่น `lesson-00` |
| snapshot | เว็บทั้งเว็บที่ build จาก tag หนึ่ง เก็บไว้ที่ `/v/NN/` ไม่เปลี่ยนตามบทใหม่ |
| GitHub Actions | ระบบรันงานอัตโนมัติของ GitHub (ไฟล์ `.github/workflows/*.yml`) |
| GitHub Pages | บริการโฮสต์ static site ฟรีของ GitHub |
| submodule | repo อีกตัวที่ฝังไว้ข้างใน ปักหมุดที่ commit เดียว (`upstream/hermes-agent`) |

## 2. แผนที่ anatomy และขอบเขต

ทุกหน้าบทมีแผนที่ที่แสดง 4 ขอบเขตเสมอ (ข้อมูลอยู่ใน `site/data/anatomy.json`):

- **Windows host** (กรอบสีฟ้า): เครื่อง Windows ของผู้เรียน ไฟล์อยู่ใต้ `D:\hermes-learn`
- **Docker Desktop (WSL2)** (กรอบสีม่วง): Linux VM ที่ Docker Desktop สร้าง
- **container** (กรอบสีเขียว): `hermes` (ตัว Hermes, โค้ดที่ `/opt/hermes`) และ `web` (เว็บบทเรียน, repo ที่ `/repo`)
- **volume / bind mount** (กรอบเส้นประสีเหลือง): `D:\hermes-learn\hermes-data` ↔ `/opt/data`

ชิ้นที่เรียนแล้วเป็นสีเขียว ชิ้นของบทนี้/บทถัดไปเป็นสีส้ม ชิ้นที่ยังไม่เรียนจาง คำนวณจาก `status` และ `anatomy` ใน `site/data/lessons.json`

หลักฐานจากโค้ดว่าทำไม Hermes ต้องมี bind mount ที่ `/opt/data`:

- `Dockerfile:503` `ENV HERMES_HOME=/opt/data`
- `Dockerfile:557` `VOLUME [ "/opt/data" ]`
- `docker/main-wrapper.sh:65` `export HOME=/opt/data`
- `Dockerfile:591` `ENTRYPOINT [ "/opt/hermes/docker/entrypoint-dispatch.sh" ]`

## 3. ชิ้นส่วนของ repo

| path | หน้าที่ |
|---|---|
| `site/index.html` | หน้า Learning Timeline |
| `site/lessons/NN-slug.html` | หน้าบทเรียน |
| `site/data/lessons.json` | ทะเบียนบททั้งหมด (ดูข้อ 5) |
| `site/data/anatomy.json` | กรอบ กล่อง และเส้นบนแผนที่ |
| `site/flows/*.json` | ขั้นตอนและ payload ของ data-flow animation |
| `site/assets/site.js` | แผนที่, animation, กล่องคำสั่ง, ลิงก์โค้ด, checklist, quiz, Timeline |
| `site/assets/style.css` | หน้าตา รวม `prefers-reduced-motion` |
| `site/assets/config.js` | commit ที่ปักหมุด และโหมด dev/latest/snapshot (build เขียนทับ) |
| `scripts/serve.mjs` | dev server (`resolveRequest()` กันการอ่านไฟล์นอก `site/`) |
| `scripts/check.mjs` | `runChecks()` ตรวจลิงก์โค้ด, กล่องคำสั่ง 6 ส่วน, quiz, flow, ลิงก์ภายใน, secret |
| `scripts/build.mjs` | `build()` คัดลอก `site/` และเขียน `config.js` ใหม่ |
| `scripts/build-pages.sh` | build ล่าสุด + snapshot ทุก tag ด้วย `git worktree` |
| `compose.yaml` | service `web` (dev server), `check`, `build` บน image `node:22-alpine` ล็อก digest |
| `.github/workflows/pages.yml` | build ทุก PR, build + deploy ทุก push main และเมื่อกด Run workflow |
| `.github/ISSUE_TEMPLATE/lesson.md` | แม่แบบ issue ของบท |
| `.gitignore` | กัน `.env`, `hermes-data/`, `dist/`, `_site/` |
| `.gitattributes` | เก็บไฟล์ข้อความเป็น LF (shell script ใน container ต้องเป็น LF) |

## 4. ข้อมูลวิ่งยังไง

### 4.1 เปิดเว็บบนเครื่อง (ลองจริงในบท 09)

1. เบราว์เซอร์ส่ง `GET /data/lessons.json` ไปที่ `127.0.0.1:8080`
2. Docker Desktop ส่งต่อเข้า port 8080 ของ container `web` ตาม `"127.0.0.1:8080:8080"` ใน `compose.yaml`
3. `resolveRequest()` ใน `scripts/serve.mjs` แปลงเป็น `/repo/site/data/lessons.json`
4. `/repo` คือ bind mount ของโฟลเดอร์ repo บนเครื่อง (`- ./:/repo:ro`)
5. node อ่านไฟล์ (read-only)
6. ตอบ 200 และพิมพ์ log ที่เห็นได้ด้วย `docker compose logs -f web`

payload จริงที่ได้ตอนทดสอบใน cloud อยู่ใน `site/flows/00-local-preview.json`
(path ฝั่งเครื่องเป็น Linux เพราะ cloud ไม่ใช่ Windows บน Windows จะเป็นโฟลเดอร์บน D: · ยังไม่ได้ทดสอบบน Windows)

### 4.2 จากบทเรียนถึง `/v/NN/`

1. Claude เขียนบทบน branch แล้วเปิด PR
2. workflow `pages` รัน job `build` เพื่อตรวจ (ไม่ deploy)
3. ผู้เรียน merge PR เอง
4. Claude ติด tag `lesson-NN` ที่ merge commit แล้วปิด issue
5. กด Run workflow บน `main` (หรือ `gh workflow run pages.yml`) → `scripts/build-pages.sh` build `_site/` และ `_site/v/NN/` ของทุก tag
6. job `deploy` ส่ง `_site` ขึ้น GitHub Pages

ทำไมไม่ให้ tag trigger workflow เอง: environment `github-pages` ที่ GitHub สร้างให้อนุญาตให้ deploy จาก branch `main`
เป็นค่าเริ่มต้น การ deploy จาก ref ของ tag จะโดนปฏิเสธ จึง build จาก main เสมอ แล้วให้สคริปต์ไปดึงโค้ดของแต่ละ tag เอง

## 5. รูปแบบข้อมูล: `site/data/lessons.json`

| field | type | ความหมาย | ไฟล์ที่สร้าง/แก้ | ไฟล์ที่อ่าน | path ใน container | path บน D: |
|---|---|---|---|---|---|---|
| `id` | string 2 หลัก | เลขบท ใช้ใน `lesson-NN` และ `/v/NN/` | คนเขียนบท (แก้ใน PR) | `site/assets/site.js`, `scripts/check.mjs` | `/repo/site/data/lessons.json` | `D:\hermes-learn\hermes-anatomy\site\data\lessons.json` |
| `slug` | string | ชื่อสั้น ใช้ในชื่อไฟล์ `NN-slug` | 〃 | 〃 | 〃 | 〃 |
| `title` | string | ชื่อบท | 〃 | 〃 | 〃 | 〃 |
| `phase` | number | phase (ตรงกับ label `phase:N`) | 〃 | 〃 | 〃 | 〃 |
| `anatomy` | string[] | ชิ้นบนแผนที่ (ตรงกับ label `anatomy:*`) | 〃 | 〃 | 〃 | 〃 |
| `shells` | string[] | `cmd` / `powershell` / `container` | 〃 | 〃 | 〃 | 〃 |
| `status` | `"done"` \| `"planned"` | done = ชิ้นบนแผนที่สว่าง | 〃 | 〃 | 〃 | 〃 |
| `issue`, `pr` | number \| null | เลข issue / PR | 〃 | 〃 | 〃 | 〃 |
| `date` | string \| null | วันที่จบบท `YYYY-MM-DD` | 〃 | 〃 | 〃 | 〃 |
| `page` | string \| null | path หน้าบทนับจาก `site/` | 〃 | 〃 | 〃 | 〃 |

ตัวอย่างก้อนของบท 00:

```json
{
  "id": "00",
  "slug": "lesson-site",
  "title": "วางโครงเว็บบทเรียน",
  "phase": 0,
  "anatomy": ["site"],
  "shells": [],
  "status": "done",
  "issue": 3,
  "pr": 4,
  "date": "2026-12-03",
  "page": "lessons/00-lesson-site.html"
}
```

## 6. แม่แบบหน้าบทเรียน (สำหรับคนเขียนบท)

ทุกหน้าบทใช้ element เหล่านี้ แล้ว `site.js` ทำให้มีชีวิต และ `check.mjs` ตรวจให้:

- แผนที่: `<div class="anatomy" data-current="site"></div>`
- data-flow: `<div class="flow" data-src="flows/NN-name.json"></div>` (nodes มี `zone` = host/vm/container/volume/external, steps มี `from`, `to`, `label`, `explain`, `payload`)
- ลิงก์โค้ด: `<a class="code-ref" data-path="Dockerfile" data-line="503" data-expect="ENV HERMES_HOME=/opt/data">Dockerfile:503</a>`
  (`data-expect` = ข้อความที่ต้องอยู่ในบรรทัดนั้น ถ้าไม่ตรง build ล้ม, `data-repo="self"` = ไฟล์ใน repo นี้)
- กล่องคำสั่ง: `<div class="cmd" data-shell="cmd|powershell|container|ui|browser" data-cwd="..." data-untested>` ต้องมี
  `.purpose`, `pre.run` หรือ `ol.run`, `.explain`, `details.expect`, `details.error` ครบ ไม่งั้น build ล้ม
  และห้ามมี `&&` ใน CMD/PowerShell เว้นแต่ใส่ `data-allow-chain`
- checklist: `<ul class="checklist" data-key="lesson-NN"><li data-id="...">` (จำใน localStorage ของเบราว์เซอร์)
- quiz: `<div class="quiz" data-answer="ลำดับข้อที่ถูก นับจาก 0">` + `<p class="why">`
- ตาราง data shape: `<table class="shape">` คอลัมน์ field / type / ความหมาย / ไฟล์ที่สร้าง / ไฟล์ที่อ่าน / path ใน container / path บน D:

animation ทั้งหมดหยุดเมื่อเปิด `prefers-reduced-motion` (จุดข้อมูลกระโดดไปที่ปลายทางทันที ไม่วิ่ง)

## 7. ขั้นตอนบนเครื่องผู้เรียน

บทนี้ทำใน **[เบราว์เซอร์]** ทั้งหมด เพราะเครื่องยังไม่มี Git, gh หรือ Docker · **ยังไม่ได้ทดสอบบน Windows**

### ขั้นที่ 1: ดู PR บท 00

1. **ทำไปเพื่ออะไร:** ดูว่าบทนี้เปลี่ยนไฟล์อะไรใน repo
2. **เปิดที่ไหน:** [เบราว์เซอร์] `https://github.com/jjayna001z/hermes-anatomy/pulls`
3. **ทำ:** คลิก PR "บท 00: วางโครงเว็บบทเรียน" → แท็บ **Files changed**
4. **อธิบาย:** Files changed แสดง diff (เขียว = เพิ่ม, แดง = ลบ) ไม่เปลี่ยนอะไรทั้งบนเครื่องและบน GitHub
5. **ผลที่ควรเห็น:** `wants to merge ... into main from claude/project-thread-saokt9` และไฟล์ใหม่เช่น `site/index.html`, `compose.yaml`, `.gitignore`
6. **ถ้า error:** 404 = ยังไม่ login หรือผิดบัญชี (Sign in ด้วย `jjayna001z`); ไม่เห็น PR = กดตัวกรอง **Closed**; ไม่มีอะไรต้องย้อน

### ขั้นที่ 2: เช็ก check `pages / build`

1. **ทำไปเพื่ออะไร:** ยืนยันว่า build ผ่านก่อน merge
2. **เปิดที่ไหน:** [เบราว์เซอร์] หน้า PR แท็บ **Conversation** เลื่อนลงล่างสุด
3. **ทำ:** หากล่อง check ชื่อ **pages / build** คลิก **Details** ถ้าอยากดูรายละเอียด
4. **อธิบาย:** `pages` = workflow ใน `.github/workflows/pages.yml`, `build` = job ที่รัน `scripts/build-pages.sh` (เรียก `check.mjs`) ใน PR ไม่ deploy
5. **ผลที่ควรเห็น:** ✓ สีเขียว และ **All checks have passed**
6. **ถ้า error:** ✗ สีแดง → แปะบรรทัดที่ขึ้นต้นด้วย `ผิด:` กลับมา ห้าม merge จนกว่าจะแก้; วงกลมเหลืองค้าง = รอเครื่องว่าง 1-2 นาที

### ขั้นที่ 3: merge PR

1. **ทำไปเพื่ออะไร:** รวมงานบท 00 เข้า `main` ด้วยตัวเอง
2. **เปิดที่ไหน:** [เบราว์เซอร์] หน้า PR แท็บ **Conversation**
3. **ทำ:** ลูกศร ▾ ข้างปุ่มเขียว → **Create a merge commit** → **Merge pull request** → **Confirm merge** แล้วบอก Claude ว่า merge แล้ว
4. **อธิบาย:** merge commit = เก็บทุก commit แล้วสร้าง commit รวม (แบบที่ repo นี้ใช้); squash = บีบเหลือ commit เดียว; rebase = ย้าย commit ไปต่อท้าย main ไม่มี merge commit · บน GitHub: `main` ได้ไฟล์ของบทนี้และ workflow เริ่ม deploy · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** ป้ายสีม่วง **Merged** และงาน **pages** ตัวใหม่ในแท็บ Actions ครั้งแรกนี้ job **deploy** จะเป็น ✗ สีแดง เป็นเรื่องปกติเพราะยังไม่ได้เปิด Pages (ขั้นที่ 4)
6. **ถ้า error:** "This branch has conflicts" = ให้ Claude แก้ใน branch ก่อน · undo = ปุ่ม **Revert** ในหน้า PR (เปิด PR ใหม่ที่ถอนการเปลี่ยนแปลง ต้อง merge อีกที)

### ขั้นที่ 4: เปิด GitHub Pages (ครั้งเดียว)

1. **ทำไปเพื่ออะไร:** ให้ workflow ส่งเว็บขึ้น `https://jjayna001z.github.io/hermes-anatomy/` ได้
2. **เปิดที่ไหน:** [เบราว์เซอร์] `https://github.com/jjayna001z/hermes-anatomy/settings/pages`
3. **ทำ:** Build and deployment → **Source** = **GitHub Actions** แล้วไปแท็บ **Actions** → workflow **pages** → **Run workflow** → branch `main` → **Run workflow**
4. **อธิบาย:** Claude เปิดค่านี้เองไม่ได้ (ต้องใช้สิทธิ์เจ้าของ repo) · Run workflow = `workflow_dispatch` สั่งรันเดี๋ยวนี้ · บน GitHub: เกิด environment `github-pages` และเว็บขึ้น · บนเครื่อง: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** หลังงาน pages เสร็จ (✓ build และ deploy) Settings → Pages ขึ้น **Your site is live at https://jjayna001z.github.io/hermes-anatomy/**
6. **ถ้า error:** "Branch ... is not allowed to deploy to github-pages" = รันใหม่จาก `main`; "Failed to create deployment (status: 404) ... Ensure GitHub Pages has been enabled" = ยังไม่ได้ตั้ง Source · undo = **Unpublish site**

## 8. ขั้นตอน GitHub ท้ายบท (ใช้ได้ตั้งแต่บท 05 และ 08)

ทุกคำสั่งในส่วนนี้: **[CMD]** อยู่ที่ `D:\hermes-learn\hermes-anatomy` · ต้องติดตั้งและ login `gh` แล้ว (บท 03, 05) และ clone repo แล้ว (บท 08)
· **ยังไม่ได้ทดสอบบน Windows** · ตัวเลข `4` เป็นตัวอย่าง ให้ใช้เลข PR จริงของแต่ละบท

### 8.1 ดูรายการ PR

- **ทำไปเพื่ออะไร:** ดูว่ามี PR อะไรรอให้ตรวจ
- **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`

```cmd
gh pr list
```

- **อธิบาย:** `gh` = GitHub CLI, `pr` = กลุ่มคำสั่งเรื่อง pull request, `list` = แสดงรายการ PR ที่เปิดอยู่ของ repo ในโฟลเดอร์นี้ · เปลี่ยนอะไร: ไม่เปลี่ยนทั้งบนเครื่องและบน GitHub
- **ผลที่ควรเห็น:** ตาราง `ID  TITLE  BRANCH  CREATED AT` เช่น `#4  บท 01: ...  claude/...`
- **ถ้า error:** `gh: command not found` / `'gh' is not recognized` = ยังไม่ได้ติดตั้งหรือยังไม่เปิด CMD ใหม่หลังติดตั้ง · `To get started with GitHub CLI, please run: gh auth login` = ยังไม่ login (บท 05) · `not a git repository` = อยู่ผิดโฟลเดอร์ ให้ `cd /d D:\hermes-learn\hermes-anatomy`

### 8.2 อ่าน PR

- **ทำไปเพื่ออะไร:** อ่านสรุปและสถานะ check ของ PR
- **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`

```cmd
gh pr view 4
```

```cmd
gh pr view 4 --web
```

- **อธิบาย:** `view 4` = แสดงรายละเอียด PR เลข 4 ในหน้าต่างคำสั่ง · `--web` = เปิดหน้า PR ในเบราว์เซอร์แทน · เปลี่ยนอะไร: ไม่เปลี่ยน
- **ผลที่ควรเห็น:** ชื่อ PR, สถานะ `Open`, ข้อความสรุป 5 บรรทัด / เบราว์เซอร์เปิดหน้า PR
- **ถ้า error:** `GraphQL: Could not resolve to a PullRequest with the number of 4` = เลขผิด ดูจาก `gh pr list` · ไม่มีอะไรต้องย้อน

### 8.3 ลองของใน PR บนเครื่องก่อน merge

- **ทำไปเพื่ออะไร:** สลับไฟล์ในโฟลเดอร์เป็นของ PR แล้วเปิดเว็บใน Docker ดู
- **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy` · ต้องเปิด Docker Desktop ก่อน

```cmd
gh pr checkout 4
```

```cmd
docker compose up -d
```

- **อธิบาย:** `checkout 4` = ดึง branch ของ PR เลข 4 มาและสลับไปใช้ · `docker compose up -d` = ใช้ `compose.yaml` ในโฟลเดอร์นี้, `up` = สร้างและเริ่ม container, `-d` = รันเบื้องหลัง หน้าต่างไม่ค้าง · เปลี่ยนอะไร: บนเครื่องไฟล์ในโฟลเดอร์เปลี่ยนเป็นของ branch และมี container `web` รันอยู่; บน GitHub ไม่เปลี่ยน
- **ผลที่ควรเห็น:** `Switched to a new branch '...'` (ครั้งแรก) แล้ว `Container hermes-anatomy-web-1  Started` เปิด `http://127.0.0.1:8080/` ได้
- **ถ้า error:** `error: Your local changes ... would be overwritten` = มีไฟล์แก้ค้าง ดูด้วย `git status` · `Cannot connect to the Docker daemon` / `error during connect` = ยังไม่ได้เปิด Docker Desktop · `port is already allocated` = มีโปรแกรมอื่นใช้ 8080 อยู่ · undo: `docker compose down` และ `git switch main`

### 8.4 merge เอง

- **ทำไปเพื่ออะไร:** รวม PR เข้า `main`
- **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`

```cmd
gh pr merge 4
```

- **อธิบาย:** `merge 4` = merge PR เลข 4 จะถามว่าเลือก **Create a merge commit** / **Squash and merge** / **Rebase and merge** และถามว่าจะลบ branch ไหม · เปลี่ยนอะไร: บน GitHub `main` ได้งานของ PR · บนเครื่อง: ถ้าเคย `gh pr checkout` ไว้และตอบ Yes ให้ลบ branch gh จะลบ branch บนเครื่องแล้วสลับไป `main` ไฟล์จึงเปลี่ยน ถ้าไม่ได้ checkout ไว้ บนเครื่องไม่เปลี่ยนจนกว่าจะ `git pull`
- **ผลที่ควรเห็น:** `✓ Merged pull request #4 (...)`
- **ถ้า error:** `Pull request is not mergeable` = มี conflict หรือ check ยังไม่ผ่าน · undo = ปุ่ม **Revert** ในหน้า PR บน GitHub

### 8.5 กลับมาที่ main และดึงของล่าสุด

- **ทำไปเพื่ออะไร:** ให้โฟลเดอร์บนเครื่องตรงกับ `main` บน GitHub
- **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`

```cmd
git switch main
```

```cmd
git pull
```

```cmd
git submodule update --init
```

- **อธิบาย:** `switch main` = สลับไป branch main · `pull` = ดึง commit ใหม่จาก GitHub มารวม · `submodule update --init` = ทำให้ `upstream\hermes-agent` ตรงกับ commit ที่ปักหมุด (`--init` = ถ้ายังไม่เคยดึงก็ดึงให้) · เปลี่ยนอะไร: ไฟล์บนเครื่องอัปเดต; GitHub ไม่เปลี่ยน
- **ผลที่ควรเห็น:** `Switched to branch 'main'`, `Fast-forward` หรือ `Already up to date.`
- **ถ้า error:** `Your local changes would be overwritten` = ดู `git status` ก่อน · `Permission denied` / auth = login `gh` ใหม่ · undo: ปกติไม่ต้องย้อน ถ้าจำเป็นจริง ๆ `git reset --hard ORIG_HEAD` ย้อน `git pull` ครั้งล่าสุดได้ (ลบงานที่ยังไม่ commit ด้วย ระวัง)

### 8.6 ย้อนดูเว็บเวอร์ชันเก่า

- **ทำไปเพื่ออะไร:** เปิดไฟล์ ณ ตอนจบบทเก่า
- **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`

```cmd
git tag
```

```cmd
git switch --detach lesson-00
```

```cmd
git switch main
```

- **อธิบาย:** `tag` = แสดง tag ทั้งหมด · `switch --detach lesson-00` = ย้ายไฟล์ไปเป็นของ tag นั้นโดยไม่อยู่บน branch ใด (detached HEAD = ดูได้แต่ไม่ควรแก้) · `switch main` = กลับมาที่ main · เปลี่ยนอะไร: ไฟล์บนเครื่อง; GitHub ไม่เปลี่ยน · ทางที่ง่ายกว่าคือเปิด `https://jjayna001z.github.io/hermes-anatomy/v/00/`
- **ผลที่ควรเห็น:** `lesson-00` · `HEAD is now at ...` · `Switched to branch 'main'`
- **ถ้า error:** `invalid reference: lesson-00` = ยังไม่มี tag บนเครื่อง ให้ `git fetch --tags`

### 8.7 เช็กสถานะเสมอ

- **ทำไปเพื่ออะไร:** รู้ว่าอยู่ branch ไหน มีไฟล์อะไรเปลี่ยน และ commit ล่าสุดคืออะไร
- **เปิดที่ไหน:** [CMD] อยู่ที่: `D:\hermes-learn\hermes-anatomy`

```cmd
git status
```

```cmd
git log --oneline -5
```

- **อธิบาย:** `status` = สรุปสถานะ · `log` = ประวัติ commit, `--oneline` = commit ละบรรทัด, `-5` = แค่ 5 ตัวล่าสุด · ไม่เปลี่ยนอะไร
- **ผลที่ควรเห็น:** `On branch main` / `nothing to commit, working tree clean` และ 5 บรรทัด `<hash> <ข้อความ>`
- **ถ้า error:** `not a git repository` = อยู่ผิดโฟลเดอร์

## 9. คำถามค้าง

- GitHub Pages ต้องเปิดเองครั้งแรก (ขั้นที่ 4) ยังไม่เห็นผล deploy จริง
- ทุกขั้นยังไม่ได้ทดสอบบน Windows
- path ใน payload ของ data-flow มาจาก cloud (Linux) จะเทียบกับ Windows จริงในบท 09

## 10. Definition of Done

- [x] labels, milestones, issue template, `.gitignore`
- [x] `docker compose run --rm check` และ `docker compose run --rm build` ผ่าน (ทดสอบใน cloud)
- [x] `scripts/build-pages.sh` สร้าง `/v/00/` ได้ (ทดสอบด้วย tag ทดลองใน repo สำเนา)
- [ ] ผู้เรียน merge PR, เปิด Pages
- [ ] ติด tag `lesson-00`, `/v/00/` เปิดได้, ปิด issue #3

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 11. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| static site | เว็บที่เป็นไฟล์สำเร็จรูป (HTML, CSS, JS, JSON) เปิดแล้วได้หน้าเดิมทุกครั้ง ไม่มีฐานข้อมูลหรือโปรแกรมฝั่ง server คิดคำตอบให้ | เหมือนหนังสือที่พิมพ์เสร็จแล้ว ใครเปิดก็เห็นหน้าเดียวกัน ต่างจากร้านอาหารที่ทำอาหารใหม่ตามสั่งทุกจาน |
| Node (Node.js) | โปรแกรมที่รัน JavaScript นอกเบราว์เซอร์ บทเรียนนี้ใช้รัน dev server, ตัวตรวจ (`check.mjs`) และตัว build | เหมือนเครื่องเล่นแผ่นที่เอาเพลง (JavaScript) ที่ปกติเล่นได้แค่ในรถ (เบราว์เซอร์) มาเล่นในบ้านได้ |
| repository (repo) | โฟลเดอร์โปรเจกต์ที่ Git จดประวัติการแก้ทุกครั้งไว้ เช่น `hermes-anatomy` บน GitHub | เหมือนแฟ้มงานที่มีสมุดบันทึกแนบไว้ ว่าใครแก้หน้าไหนเมื่อไหร่ ย้อนดูได้ทุกเวอร์ชัน |
| commit | ภาพถ่ายของไฟล์ทั้ง repo ณ จังหวะหนึ่ง พร้อมข้อความอธิบาย ชื่อผู้ทำ และรหัสประจำตัว (sha เช่น `a6d60eda`) | เหมือนกดเซฟเกมแล้วตั้งชื่อเซฟไว้ อยากกลับไปจุดไหนก็โหลดเซฟนั้น |
| branch | สายงานแยกของ repo ทำงานใหม่บน branch ของตัวเองได้โดยไม่กระทบ `main` | เหมือนถ่ายเอกสารสูตรอาหารไปลองปรับที่โต๊ะข้าง ๆ ถ้าอร่อยค่อยเอาไปแก้เล่มหลัก |
| pull request (PR) | คำขอบน GitHub ว่า "ขอรวมงานจาก branch นี้เข้า `main`" มีหน้าให้ดูว่าเปลี่ยนอะไร และให้คนตรวจก่อน | เหมือนยื่นแบบแก้บ้านให้เจ้าของบ้านดูก่อน เจ้าของเซ็นอนุมัติแล้วช่างถึงลงมือแก้ของจริง |
| merge | รวมงานจาก branch หนึ่งเข้าอีก branch หลัง merge PR แล้วงานนั้นจะอยู่ใน `main` | เหมือนเทน้ำจากแก้วที่ผสมรสใหม่ลงหม้อแกงหลัก |
| tag (ของ Git) | ป้ายชื่อที่ติดถาวรไว้กับ commit หนึ่ง เช่น `lesson-21` ใช้กลับไปดูเว็บตอนจบบทนั้น | เหมือนที่คั่นหนังสือที่เขียนชื่อไว้ เปิดกลับไปหน้านั้นได้ทันที |
| snapshot (/v/NN/) | เว็บทั้งเว็บที่ build จาก tag `lesson-NN` เก็บไว้ที่ `/v/NN/` หน้าตาไม่เปลี่ยนแม้บทหลังจะแก้เว็บ | เหมือนรูปถ่ายรุ่นของแต่ละปี รูปเก่าไม่เปลี่ยนตามหน้าตาคนในวันนี้ |
| GitHub Actions / workflow | ระบบของ GitHub ที่รันงานอัตโนมัติตามไฟล์ workflow (เช่น `pages.yml`) เช่น ตรวจและ build เว็บทุกครั้งที่มี PR | เหมือนตั้งหม้อหุงข้าวตั้งเวลาไว้ ถึงเวลาก็ทำงานเองตามที่ตั้ง ไม่ต้องยืนเฝ้า |
| GitHub Pages | บริการของ GitHub ที่เอา static site ไปเปิดเป็นเว็บจริงให้เข้าผ่าน URL ได้ฟรี | เหมือนบอร์ดประกาศหน้าตึก เอาแผ่นที่พิมพ์เสร็จไปติด ใครเดินผ่านก็อ่านได้ |
<!-- glossary:end -->
