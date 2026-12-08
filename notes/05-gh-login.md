# บท 05: Login GitHub ด้วย gh auth login

- Phase 0: เตรียมเครื่อง · anatomy: `host` · shell: CMD · issue [#13](https://github.com/jjayna001z/hermes-anatomy/issues/13) · PR #14
- หน้าเว็บ: `site/lessons/05-gh-login.html` (ล่าสุด) และ `/v/05/` (snapshot หลังติด tag `lesson-05`)
- อ้างอิง hermes-agent ที่ commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141` (`v0.23.6`)

บทสั้น: ให้ `gh` (GitHub CLI จากบท 03) รู้ว่าเราคือใครบน GitHub โดย login ผ่านเบราว์เซอร์
ไม่ต้องสร้างหรือแปะ token (รหัสผ่านแบบยาวที่โปรแกรมใช้แทนเรา) เอง หลังบทนี้ขั้นตอนท้ายบททำจาก CMD ได้

> **ยืนยันบน Windows แล้ว:** ขั้นที่ 2, 3, 6 (login ผ่าน, `gh auth status` ขึ้น `(keyring)`, ผล `--get-regexp credential`) · ขั้นอื่นยังไม่ได้ทดสอบบน Windows
> ผลจริงจาก cloud (gh 2.89.0 บน Linux):
> หน้าจอคำถาม 4 ข้อของ `gh auth login`, ข้อความตอนยังไม่ login ของ `gh auth status` / `gh repo view` / `gh auth logout`
> ขั้นขอ code จาก GitHub ทำใน cloud ไม่ได้ (proxy ตอบ `HTTP 415`) ส่วนนั้นเป็นตัวอย่าง
> **ห้ามแปะ token** (ข้อความขึ้นต้น `gho_`, `ghp_`, `github_pat_`) ในแชต issue หรือ PR

## 1. login แล้วของไปอยู่ไหน

| field | type | ความหมาย | ไฟล์ที่สร้าง | ไฟล์ที่อ่าน | path ใน container | path บน Windows |
|---|---|---|---|---|---|---|
| token | string `gho_...` | ตัวแทนบัญชีคุณ ใครได้ไปก็ทำแทนคุณได้ตาม scope | `gh auth login` | `gh` ทุกคำสั่ง, `git push` (ถ้าตอบ Yes ข้อ 3) | ไม่มี (บทหลังใช้ `GITHUB_TOKEN` ใน `.env`) | Windows Credential Manager (ยืนยันแล้ว: `(keyring)`) |
| `user` | string | ชื่อบัญชีที่ login | `gh auth login` | `gh auth status` | ไม่มี | `%APPDATA%\GitHub CLI\hosts.yml` |
| `git_protocol` | `https` / `ssh` | คำตอบข้อ 2 | `gh auth login` | `gh repo clone`, `gh pr checkout` | ไม่มี | `%APPDATA%\GitHub CLI\hosts.yml` |
| scopes | รายการ string | ขอบเขตที่ token ทำได้ (scope) เช่น `repo`, `workflow` | GitHub ตอน Authorize | `gh auth status` | ไม่มี | บน GitHub: Settings → Applications → Authorized OAuth Apps |

ตาม [manual ของ gh](https://cli.github.com/manual/gh_auth_login): token ถูกเก็บใน credential store ของระบบ
ถ้าหาไม่เจอหรือใช้ไม่ได้ gh จะเขียน token ลงไฟล์ข้อความแทน (`--insecure-storage` บังคับแบบไฟล์)

**login นี้อยู่บน Windows เท่านั้น** container ของ Hermes มองไม่เห็น เพราะ image ไม่มี `gh` (`Dockerfile:79-81` มีแค่ `git`)
และ Credential Manager อยู่นอก container ถ้าให้ Hermes ใน Docker ใช้ GitHub ต้องใส่ `GITHUB_TOKEN` ใน `.env` (`.env.example:462` บรรทัดที่ comment ไว้) ในบทหลัง

## 2. อ้างอิงโค้ด

- `skills/software-development/github/references/auth.md:143-156` = skill GitHub ของ Hermes login แบบเดียวกับบทนี้ (GitHub.com → HTTPS → browser)
- `skills/software-development/github/references/auth.md:149` = pitfall บน Windows: Enter ของ ConPTY เป็น CR ถ้า agent ส่ง `\n` เปล่า หน้าจอ "Press Enter" จะค้าง
- `hermes_cli/github_api.py:9-14` = ลำดับหา credential (credential ladder): `GITHUB_TOKEN` → `GH_TOKEN` → `gh auth token` → ไม่ login (60 request/ชั่วโมง)
- `hermes_cli/github_api.py:42-59` `_gh_cli_token()` = รัน `gh auth token` ครั้งเดียวต่อ process, timeout 3 วินาที (`:28`)
- `hermes_cli/github_api.py:62-64` `github_token()` = `return github_token_from_env() or _gh_cli_token()`
- `hermes_cli/git_credentials.py:11-17` = ลำดับเดียวกันตอน clone repo ส่วนตัว, `:19-22` = ถ้าตัวไหนโดนปฏิเสธจะลองตัวถัดไป
- `agent/redact_headers.py:31` = `gh auth token` อยู่ในรายการคำสั่งที่ "อ่าน secret ออกมา" header ที่เขียนว่า `$(gh auth token)` จึงนับเป็นแค่การอ้างถึงที่เก็บ secret ไม่ใช่ตัว secret และ Hermes ไม่ปิดบัง (`:10-12`) ในทางกลับกันแปลว่าคำสั่งนี้พิมพ์ token ตัวจริงออกจอ บทนี้จึงไม่รัน
- `hermes_cli/skills_hub.py:674-675` = ข้อความแนะนำ `GITHUB_TOKEN` หรือ `gh auth login` เมื่อ rate limit หมด

## 3. ข้อมูลวิ่งยังไง (device flow)

device flow = ยืนยันตัวตนด้วย code ในเบราว์เซอร์แทนการพิมพ์รหัสผ่านใน CMD

1. CMD: ตอบคำถาม 4 ข้อ (ผลจริงจาก cloud)
2. gh → github.com: ขอ one-time code และขอ scope
3. gh → เบราว์เซอร์: เปิด `https://github.com/login/device` ผู้เรียนใส่ code แล้ว Authorize
4. github.com → gh: gh ถามซ้ำจนได้ token `gho_...`
5. gh → Windows Credential Manager (token) และ `hosts.yml` (user, git_protocol)
6. container: มองไม่เห็นทั้งสองอย่าง

## 4. ขั้นตอนบนเครื่องผู้เรียน

ขั้นที่ 2, 3, 6: **ยืนยันบน Windows แล้ว** · ขั้นอื่น: ยังไม่ได้ทดสอบบน Windows · CMD ธรรมดา (Win+R → `cmd`) · รันที่โฟลเดอร์ไหนก็ได้ · ต้องทำบท 03 แล้ว

#### ขั้นที่ 1: ดูสถานะก่อน login

1. **ทำไปเพื่ออะไร:** มีไว้เทียบกับหลัง login
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   gh auth status
   ```
4. **อธิบาย:** `gh` = GitHub CLI · `auth` = กลุ่มคำสั่งเรื่อง login · `status` = บอกว่า login บัญชีไหนอยู่ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจาก cloud)
   ```text
   You are not logged into any GitHub hosts. To log in, run: gh auth login
   ```
   ถ้าเห็น `✓ Logged in to github.com` = เคย login แล้ว ข้ามขั้นที่ 2 ได้
6. **ถ้า error:**
   - `'gh' is not recognized ...` = ยังไม่ได้ทำบท 03 หรือใช้หน้าต่างเก่า
   - เห็น `(GH_TOKEN)` / `(GITHUB_TOKEN)` = มีตัวแปรนี้ในเครื่อง ดูวิธีลบในขั้นที่ 2

#### ขั้นที่ 2: login ผ่านเบราว์เซอร์

1. **ทำไปเพื่ออะไร:** ให้ `gh` และ `git` ใช้บัญชีคุณได้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้ แล้วต่อด้วย [เบราว์เซอร์]
3. **คำสั่ง:**
   ```cmd
   gh auth login
   ```
4. **อธิบาย:** ใช้ลูกศร ↑↓ เลือกแล้วกด Enter
   1. `Where do you use GitHub?` → **GitHub.com**
   2. `What is your preferred protocol for Git operations on this host?` → **HTTPS** (SSH ต้องสร้าง key เพิ่ม)
   3. `Authenticate Git with your GitHub credentials? (Y/n)` → **Y** ให้ `git push` ใช้ login นี้
   4. `How would you like to authenticate GitHub CLI?` → **Login with a web browser**
   5. จำ code จาก `! First copy your one-time code: XXXX-XXXX` แล้วกด Enter
   6. [เบราว์เซอร์] `https://github.com/login/device` → ใส่ code → **Continue** → **Authorize github**

   เปลี่ยนอะไร: บนเครื่องเก็บ token และสร้าง `hosts.yml` · บน GitHub มี "GitHub CLI" ใน Authorized OAuth Apps
5. **ผลที่ควรเห็น:** 4 บรรทัดแรกเป็นผลจริงจาก cloud ที่เหลือเป็นตัวอย่าง
   ```text
   ? Where do you use GitHub? GitHub.com
   ? What is your preferred protocol for Git operations on this host? HTTPS
   ? Authenticate Git with your GitHub credentials? Yes
   ? How would you like to authenticate GitHub CLI? Login with a web browser

   ! First copy your one-time code: XXXX-XXXX
   Press Enter to open https://github.com/login/device in your browser...
   ✓ Authentication complete.
   - gh config set -h github.com git_protocol https
   ✓ Configured git protocol
   ✓ Logged in as yourlogin
   ```
6. **ถ้า error:**
   - เบราว์เซอร์ไม่เปิด = เปิด `https://github.com/login/device` เองแล้วใส่ code เดิม
   - code หมดอายุ / ใส่ผิด / เลือกผิดข้อ = Ctrl+C แล้วรันใหม่ (ไม่มีอะไรถูกบันทึกจนกว่าจะ Authorize)
   - `The value of the GH_TOKEN environment variable is being used for authentication` = ลบตัวแปร `reg delete "HKCU\Environment" /v GH_TOKEN /f` แล้วเปิด CMD ใหม่ (ลบได้แค่ตัวแปรระดับผู้ใช้ ถ้ายังอยู่ แปลว่าตั้งไว้ระดับเครื่อง ต้องลบใน System Properties → Environment Variables แบบ admin)
   - ย้อนกลับ: ขั้นที่ 7

#### ขั้นที่ 3: ยืนยันว่า login สำเร็จ 📋

1. **ทำไปเพื่ออะไร:** เห็นชื่อบัญชี ที่เก็บ token และ scope
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   gh auth status
   ```
4. **อธิบาย:** คำสั่งเดิม ตอนนี้บอกบัญชี, ที่เก็บ token (วงเล็บท้ายบรรทัด ✓), protocol, scope · token ถูกปิดด้วย `****` แต่**อย่าแปะบรรทัด Token** · แปะแค่บรรทัด ✓ กับ Token scopes · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจากเครื่องผู้เรียน ชื่อบัญชีแทนด้วย `yourlogin`)
   ```text
   github.com
     ✓ Logged in to github.com account yourlogin (keyring)
     - Active account: true
     - Git operations protocol: https
     - Token: gho_************************************
     - Token scopes: 'gist', 'read:org', 'repo', 'workflow'
   ```
   `(keyring)` = token อยู่ใน credential store ของ Windows (ยืนยันแล้ว) · `workflow` มาจากการตอบ Yes ข้อ 3
6. **ถ้า error:**
   - ยังเห็น `You are not logged into any GitHub hosts` = ยังไม่ได้กด Authorize
   - `X Failed to log in ... token ... is invalid` = token ถูกยกเลิก รัน `gh auth login` ใหม่

#### ขั้นที่ 4: ลองเรียก GitHub

1. **ทำไปเพื่ออะไร:** ทดสอบว่า gh คุยกับ GitHub ได้ด้วยบัญชีนี้
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   gh repo view jjayna001z/hermes-anatomy
   ```
4. **อธิบาย:** `repo view` = แสดงข้อมูลและ README · `jjayna001z/hermes-anatomy` = เจ้าของ/ชื่อ repo · ยังไม่ต้อง clone · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** บรรทัดแรก `jjayna001z/hermes-anatomy` ตามด้วยเนื้อ README ถ้าขึ้น `:` ด้านล่าง กด `q`
6. **ถ้า error:**
   - `To get started with GitHub CLI, please run:  gh auth login` = ยังไม่ login (ผลจริงจาก cloud)
   - `Could not resolve to a Repository` = พิมพ์ชื่อผิด

#### ขั้นที่ 5: เปิด hosts.yml

1. **ทำไปเพื่ออะไร:** เห็นไฟล์ที่ gh เขียน และเห็นว่าไม่มี token
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   type "%APPDATA%\GitHub CLI\hosts.yml"
   ```
4. **อธิบาย:** `%APPDATA%` = `C:\Users\<ชื่อคุณ>\AppData\Roaming` · `GitHub CLI` มีช่องว่าง **ต้องใส่ `"..."`** · `hosts.yml` = ไฟล์ YAML (ข้อความที่ใช้ย่อหน้าบอกโครงสร้าง แบบเดียวกับ `compose.yaml`) · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ตัวอย่าง · ยังไม่ยืนยัน)
   ```yaml
   github.com:
       users:
           yourlogin:
       git_protocol: https
       user: yourlogin
   ```
   ถ้ามีบรรทัด `oauth_token:` = token อยู่ในไฟล์แบบข้อความ **อย่าแปะไฟล์นี้** บอกแค่ว่ามี
6. **ถ้า error:** `The system cannot find the path specified.` หรือ `The system cannot find the file specified.` = ยังไม่ login หรือลืม `"..."`

#### ขั้นที่ 6: ดูว่า gh แตะค่าตั้งของ Git ไหม 📋

1. **ทำไปเพื่ออะไร:** ดูผลของคำตอบ Yes ข้อ 3
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   git config --show-origin --get-regexp credential
   ```
4. **อธิบาย:** `--get-regexp credential` = ทุก key ที่มีคำว่า credential · `--show-origin` = บอกไฟล์ต้นทาง ·
   เครื่องคุณมี `credential.helper=manager` จาก installer อยู่แล้ว (บท 04) · ไม่มี token ในผลนี้ แปะได้ · เปลี่ยนอะไร: ไม่เปลี่ยน
5. **ผลที่ควรเห็น:** (ผลจริงจากเครื่องผู้เรียน)
   ```text
   file:C:/Program Files/Git/etc/gitconfig credential.helper manager
   file:C:/Program Files/Git/etc/gitconfig credential.https://dev.azure.com.usehttppath true
   ```
   ทั้งสองบรรทัดมาจากไฟล์ system ไม่มีบรรทัดจาก `.gitconfig` = gh **ไม่ได้**เพิ่ม helper ของตัวเองเพราะมี manager อยู่แล้ว · บรรทัดที่สองเป็นของ Azure DevOps ไม่เกี่ยว ·
   ตอน `git push` Git จะถาม Git Credential Manager ส่วน gh ฝาก token ไว้กับ manager แล้วหรือไม่ ยังไม่ยืนยัน (ดูตอน push ครั้งแรกในบท 08) · ถ้าเครื่องอื่นมี `credential.https://github.com.helper ... gh.exe auth git-credential` เพิ่มมาก็ไม่ผิด
6. **ถ้า error:** ไม่ขึ้นอะไรเลย = ไม่มีค่า credential ไม่ผิด แปะกลับมาว่า "ว่าง"

#### ขั้นที่ 7: (ย้อนกลับ) logout

1. **ทำไปเพื่ออะไร:** ลบ token ออกจากเครื่อง ทำเมื่อต้องการเท่านั้น
2. **เปิดที่ไหน:** [CMD] อยู่ที่: ที่ไหนก็ได้
3. **คำสั่ง:**
   ```cmd
   gh auth logout
   ```
4. **อธิบาย:** ลบ token และชื่อบัญชีใน `hosts.yml` · บน GitHub token ยังใช้ได้ ถ้าจะยกเลิกจริงไปที่ Settings → Applications → Authorized OAuth Apps → GitHub CLI → **Revoke**
5. **ผลที่ควรเห็น:** (ตัวอย่าง) `✓ Logged out of github.com account yourlogin`
6. **ถ้า error:** `not logged in to any hosts` = ไม่ได้ login อยู่แล้ว (ผลจริงจาก cloud)

## 5. ขั้นตอน GitHub ท้ายบท (เริ่มใช้ gh)

[CMD] อยู่ที่: ที่ไหนก็ได้ · ยังไม่มี repo บนเครื่อง (บท 08) จึงใส่ `-R jjayna001z/hermes-anatomy` · ทุกขั้นยังไม่ได้ทดสอบบน Windows · บนเครื่อง: ไม่เปลี่ยน

1. **อ่าน PR**
   ```cmd
   gh pr view 14 -R jjayna001z/hermes-anatomy
   ```
   `pr view 14` = หัวข้อ สถานะ คำอธิบายของ PR #14 · ใส่ `--web` ต่อท้ายเพื่อเปิดในเบราว์เซอร์ · `gh pr list -R ...` = ดูทุก PR · บน GitHub: ไม่เปลี่ยน
2. **เช็ก build**
   ```cmd
   gh pr checks 14 -R jjayna001z/hermes-anatomy
   ```
   ต้องเห็น `build` + `pass` · `fail` = แปะบรรทัด `ผิด:` กลับมา ห้าม merge · `pending` = รอแล้วรันใหม่
3. **merge**
   ```cmd
   gh pr merge 14 -R jjayna001z/hermes-anatomy --merge
   ```
   `--merge` = merge commit (เก็บทุก commit) · `--squash` = รวมเป็น commit เดียว · `--rebase` = เอา commit ไปต่อท้ายทีละตัว · บน GitHub: `main` ได้บทนี้ · undo: ปุ่ม **Revert** ในหน้า PR
4. **ติด tag `lesson-05`** (หลัง merge)
   ```cmd
   gh release create lesson-05 -R jjayna001z/hermes-anatomy --target main --title "Lesson 05" --generate-notes
   ```
   `--target main` = ติดที่ปลาย `main` · `--title` ภาษาอังกฤษ กัน CMD ส่งภาษาไทยเพี้ยน · `--generate-notes` = ให้ GitHub เขียนรายละเอียดเอง ไม่เปิด editor · บน GitHub: เกิด tag
   · ผลที่ควรเห็น: URL `.../releases/tag/lesson-05` · error `a release with the same tag name already exists` = มีแล้ว · undo: `gh release delete lesson-05 -R jjayna001z/hermes-anatomy --cleanup-tag` (จะถาม y/N ก่อนลบ)
5. **build `/v/05/`** (หลังมี tag เท่านั้น หรือบอก Claude ให้รันแทน)
   ```cmd
   gh workflow run pages.yml -R jjayna001z/hermes-anatomy --ref main
   ```
   ผลที่ควรเห็น: `✓ Created workflow_dispatch event for pages.yml at main` แล้ว `https://jjayna001z.github.io/hermes-anatomy/v/05/` เปิดได้ · `HTTP 403` = บัญชีไม่มีสิทธิ์เขียนใน repo นี้ หรือ token ขาด scope `repo` (ยังไม่ยืนยัน) แปะบรรทัด error กลับมา · 404 = รันก่อนมี tag ให้รันอีกรอบ

## 6. คำถามค้าง

- ปิดแล้ว: token อยู่ใน keyring, scope `gist`, `read:org`, `repo`, `workflow`, gh ไม่แก้ `.gitconfig` เมื่อมี `credential.helper=manager`
- `git push` ครั้งแรกจะเปิดหน้าต่าง Git Credential Manager ให้ login อีกรอบหรือไม่ (ยังไม่ยืนยัน ดูในบท 08)
- (บท 03) ยังรอยืนยันขั้นที่ 6-7

## 7. Definition of Done

- [x] `notes/05-gh-login.md`, หน้า `lessons/05-gh-login.html`, flow 1 ชุด
- [x] check ผ่าน (ทดสอบใน cloud)
- [x] ผู้เรียนรันบน Windows และแปะผลขั้นที่ 3 (บรรทัด ✓ และ scopes) กับขั้นที่ 6
- [ ] ผู้เรียน merge PR, ติด tag `lesson-05`, `/v/05/` เปิดได้, ปิด issue #13

<!-- glossary:start (สร้างจาก site/data/glossary.json ด้วย scripts/glossary.mjs ห้ามแก้มือ) -->
## 8. คำศัพท์ที่ควรรู้

คำที่ใหม่หรือสำคัญในบทนี้ อธิบายแบบภาษาง่ายพร้อมภาพเปรียบเทียบ · หน้ารวมคำศัพท์ทุกบท: `site/glossary.html`

| คำ | ความหมายแบบง่าย | นึกภาพ |
|---|---|---|
| GitHub CLI (`gh`) | โปรแกรมคุยกับ GitHub จาก CMD เช่น ดู PR (`gh pr view`), ลอง PR (`gh pr checkout`), merge (`gh pr merge`) | เหมือนรีโมตทีวี ทำได้เหมือนเดินไปกดที่ตัวเครื่อง (เว็บ GitHub) แต่ไม่ต้องลุก |
| authentication (login) | การพิสูจน์กับ GitHub ว่าเราเป็นใคร หลัง login แล้ว `gh` ทำงานในนามเราได้ | เหมือนแสดงบัตรพนักงานตอนเข้าตึก ยามรู้ว่าเป็นใครและเข้าชั้นไหนได้ |
| token | รหัสผ่านยาว ๆ ที่โปรแกรมใช้แทนเรา (เช่นขึ้นต้น `gho_`, `ghp_`) ใครได้ไปก็ทำแทนเราได้ จึงห้ามแปะในแชต issue หรือ PR | เหมือนกุญแจสำรองบ้าน ใครถือก็เปิดบ้านได้ ไม่ต้องรู้ว่าเจ้าของเป็นใคร |
| one-time code (login ผ่านเบราว์เซอร์) | `gh auth login` แสดงรหัสสั้น ๆ ให้กรอกในหน้าเว็บ GitHub เพื่อยืนยันว่าเครื่องนี้เป็นของเรา โดยเราไม่ต้องแตะ token เอง | เหมือนรหัส OTP ทาง SMS ใช้ครั้งเดียวเพื่อยืนยันว่าคนกดคือเจ้าของจริง |
| keyring (Credential Manager) | ที่เก็บรหัสลับที่ปลอดภัยของระบบ `gh` เก็บ token ไว้ตรงนี้ `gh auth status` จึงขึ้น `(keyring)` ไม่ได้เก็บเป็นไฟล์ข้อความธรรมดา | เหมือนตู้เซฟในห้องพัก เก็บกุญแจสำรองไว้แทนการวางบนโต๊ะ |
| credential helper | ตัวที่ Git เรียกไปขอรหัสทุกครั้งที่ต้องคุยกับ GitHub ตอบ Y ข้อ `Authenticate Git with your GitHub credentials?` ใน `gh auth login` แล้ว Git จะขอจาก `gh` เราจึงไม่ต้องพิมพ์รหัสตอน `git push` ดูของที่ตั้งไว้ด้วย `git config --get-regexp credential` | เหมือนเลขาที่ถือกุญแจไว้ ทุกครั้งที่ต้องเปิดห้องก็เรียกเลขามาเปิดให้ |

**คำที่เคยอธิบายแล้วและใช้ในบทนี้:** [pull request (PR)](00-lesson-site.md) (บท 00)
<!-- glossary:end -->
