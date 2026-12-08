// site.js: ทำให้หน้าบทเรียนมีชีวิต (แผนที่ anatomy, data-flow animation, กล่องคำสั่ง,
// ลิงก์โค้ด, checklist, quiz, Timeline) ไม่มี dependency ภายนอก ไม่ต้อง build
(function () {
  "use strict";

  var CFG = window.HERMES_ANATOMY || {};
  var SCRIPT = document.currentScript;
  // base = โฟลเดอร์รากของเว็บ (ที่มี index.html) คำนวณจากที่อยู่ของ site.js เอง
  // ทำให้เว็บทำงานได้ทั้งที่ 127.0.0.1:8080/, /hermes-anatomy/ และ /hermes-anatomy/v/00/
  var BASE = new URL("../", SCRIPT.src);
  var REDUCED = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var SVGNS = "http://www.w3.org/2000/svg";

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function url(path) { return new URL(path, BASE).href; }
  // no-cache: ให้เบราว์เซอร์ถาม server ทุกครั้ง (ETag) Timeline จะไม่ค้างที่ lessons.json เก่าหลัง deploy
  // จำ promise ต่อ path ไว้: หน้าเดียวมี diagram หลายอันที่อ่านไฟล์ flow เดียวกัน (บท 18 ขึ้นไป) ดึงครั้งเดียวพอ
  var jsonCache = {};
  function getJSON(path) {
    return jsonCache[path] || (jsonCache[path] = fetch(url(path), { cache: "no-cache" }).then(function (r) {
      if (!r.ok) throw new Error(path + " → HTTP " + r.status);
      return r.json();
    }));
  }
  function store(key, val) {
    try {
      if (val === undefined) return JSON.parse(localStorage.getItem("hermes-anatomy:" + key) || "null");
      localStorage.setItem("hermes-anatomy:" + key, JSON.stringify(val));
    } catch (e) { return null; }
  }
  function upstreamUrl(path, line, lineEnd) {
    var u = CFG.upstream || {};
    var h = line ? "#L" + line + (lineEnd ? "-L" + lineEnd : "") : "";
    return "https://github.com/" + u.repo + "/blob/" + u.commit + "/" + path + h;
  }
  function selfUrl(path, line) {
    var ref = CFG.mode === "snapshot" && CFG.version ? "lesson-" + CFG.version : "main";
    return "https://github.com/" + CFG.repo + "/blob/" + ref + "/" + path + (line ? "#L" + line : "");
  }

  var lessonsP = null;
  function lessons() { return lessonsP || (lessonsP = getJSON("data/lessons.json")); }

  // ---------- แถบบนและป้าย snapshot ----------
  function topbar() {
    if (CFG.mode === "snapshot") {
      var b = document.createElement("div");
      b.className = "snapshot-banner";
      b.innerHTML = "คุณกำลังดูเว็บเวอร์ชันเก่า <b>lesson-" + esc(CFG.version) +
        "</b> (ภาพนิ่ง ณ ตอนจบบทนั้น) · <a href=\"../../\">ไปเวอร์ชันล่าสุด</a>";
      document.body.insertBefore(b, document.body.firstChild);
    }
    var v = document.querySelector("[data-version-label]");
    if (v) {
      v.textContent = CFG.mode === "snapshot" ? "snapshot lesson-" + CFG.version
        : CFG.mode === "latest" ? "เวอร์ชันล่าสุด (main)" : "dev server บนเครื่อง";
    }
    if (CFG.upstream) document.querySelectorAll("[data-upstream-label]").forEach(function (u) {
      u.innerHTML = "hermes-agent <a href=\"https://github.com/" + esc(CFG.upstream.repo) + "/tree/" +
        esc(CFG.upstream.commit) + "\">" + esc(CFG.upstream.tag) + " (" + esc(CFG.upstream.commit.slice(0, 8)) + ")</a>";
    });
  }

  // ---------- แผนที่ anatomy ----------
  function anatomyMap(el) {
    Promise.all([getJSON("data/anatomy.json"), lessons()]).then(function (res) {
      var A = res[0], L = res[1].lessons;
      var current = (el.dataset.current || "").split(",").filter(Boolean);
      var learned = {}, taughtIn = {};
      L.forEach(function (l) {
        l.anatomy.forEach(function (a) {
          (taughtIn[a] = taughtIn[a] || []).push(l.id);
          if (l.status === "done") learned[a] = true;
        });
      });
      var byKey = {};
      A.nodes.forEach(function (n) { byKey[n.id || n.label] = n; });
      var s = "<svg viewBox=\"" + A.viewBox + "\" role=\"img\" aria-label=\"แผนที่ anatomy ของ Hermes Agent บน Windows\">" +
        "<defs><marker id=\"arrow\" viewBox=\"0 0 10 10\" refX=\"9\" refY=\"5\" markerWidth=\"7\" markerHeight=\"7\" orient=\"auto-start-reverse\">" +
        "<path d=\"M0,0 L10,5 L0,10 z\" fill=\"#9aa7b4\"/></marker></defs>";
      A.zones.forEach(function (z) {
        s += "<g class=\"zone " + z.kind + "\"><rect x=\"" + z.x + "\" y=\"" + z.y + "\" width=\"" + z.w + "\" height=\"" + z.h + "\"/>" +
          "<text x=\"" + (z.x + 12) + "\" y=\"" + (z.kind === "volume" ? z.y + z.h - 14 : z.y + 24) + "\">" + esc(z.label) + "</text></g>";
      });
      A.edges.forEach(function (e) {
        // เส้นเชื่อมเดินตามจุด points ที่กำหนดใน anatomy.json เพื่อไม่ให้ทับกล่องอื่น
        if (!byKey[e.from] || !byKey[e.to] || !e.points) return;
        s += "<path class=\"edge\" d=\"M" + e.points.map(function (p) { return p.join(","); }).join(" L") + "\"/>";
        if (e.label) s += "<text class=\"edge-label\" x=\"" + e.lx + "\" y=\"" + e.ly + "\">" + esc(e.label) + "</text>";
      });
      A.nodes.forEach(function (n, i) {
        var cls = "node " + (n.deco ? "deco" : learned[n.id] ? "learned" : "todo");
        if (n.id && current.indexOf(n.id) >= 0) cls += " current";
        s += "<g class=\"" + cls + "\" tabindex=\"0\" data-i=\"" + i + "\"><rect x=\"" + n.x + "\" y=\"" + n.y + "\" width=\"" + n.w + "\" height=\"36\"/>" +
          "<text x=\"" + (n.x + 10) + "\" y=\"" + (n.y + 23) + "\">" + esc(n.label) + "</text></g>";
      });
      s += "</svg>";
      el.innerHTML = s +
        "<div class=\"legend\"><span><i style=\"border-color:var(--host)\"></i>Windows host</span>" +
        "<span><i style=\"border-color:var(--vm)\"></i>Docker Desktop (WSL2)</span>" +
        "<span><i style=\"border-color:var(--container)\"></i>container</span>" +
        "<span><i style=\"border-color:var(--volume);border-style:dashed\"></i>volume / bind mount</span>" +
        "<span><i style=\"border-color:var(--ok);background:#12301b\"></i>เรียนแล้ว</span>" +
        "<span><i style=\"border-color:var(--accent);background:#3b2a07\"></i>บทนี้</span>" +
        "<span style=\"opacity:.5\"><i style=\"border-color:var(--line)\"></i>ยังไม่เรียน</span></div>" +
        "<div class=\"info\" aria-live=\"polite\">คลิกชิ้นไหนก็ได้เพื่อดูว่าคืออะไรและสอนในบทไหน</div>";
      var info = el.querySelector(".info");
      function show(g) {
        var n = A.nodes[+g.getAttribute("data-i")];
        var t = n.id && taughtIn[n.id] ? " · สอนในบท " + taughtIn[n.id].join(", ") : "";
        info.innerHTML = "<b>" + esc(n.label) + "</b>: " + esc(n.desc || "") + esc(t);
      }
      el.querySelectorAll("g.node").forEach(function (g) {
        g.addEventListener("click", function () { show(g); });
        g.addEventListener("focus", function () { show(g); });
      });
    }).catch(function (e) { el.textContent = "โหลดแผนที่ไม่ได้: " + e.message; });
  }

  // ---------- data-flow animation ----------
  // data-src = ไฟล์ flow · data-key (ถ้ามี) = เลือก flow ย่อยจาก { "flows": { key: {...} } }
  // ใช้กับ diagram รายขั้นที่วางติดกล่องคำสั่ง (บท 18 ขึ้นไป)
  function flow(el) {
    getJSON(el.dataset.src).then(function (D) {
      var F = el.dataset.key ? (D.flows || {})[el.dataset.key] : D;
      if (!F) throw new Error("ไม่พบ flow " + el.dataset.key + " ใน " + el.dataset.src);
      var n = F.nodes.length, cols = Math.min(n, 4), rows = Math.ceil(n / cols);
      var W = 1000, NW = 200, NH = 64, GAPY = 70;
      var H = rows * NH + (rows - 1) * GAPY + 40;
      var pos = {};
      F.nodes.forEach(function (nd, i) {
        var r = Math.floor(i / cols), c = i % cols;
        if (r % 2 === 1) c = cols - 1 - c; // งูเลื้อย: แถวคู่วิ่งกลับ ให้ลำดับต่อเนื่อง
        var slot = W / cols;
        pos[nd.id] = { x: slot * c + (slot - NW) / 2, y: 20 + r * (NH + GAPY) };
      });
      var zl = { host: "Windows host", vm: "Docker Desktop (WSL2)", container: "container", volume: "bind mount", external: "อินเทอร์เน็ต" };
      var svg = "<svg viewBox=\"0 0 " + W + " " + H + "\" role=\"img\" aria-label=\"" + esc(F.title) + "\">";
      // เส้นทางของทุกขั้น (จาง ๆ) ให้เห็นว่าข้อมูลจะวิ่งผ่านไหน
      F.steps.forEach(function (st) {
        var a = pos[st.from], b = pos[st.to];
        if (!a || !b || st.from === st.to) return;
        svg += "<line class=\"flink\" x1=\"" + (a.x + NW / 2) + "\" y1=\"" + (a.y + NH / 2) + "\" x2=\"" + (b.x + NW / 2) + "\" y2=\"" + (b.y + NH / 2) + "\"/>";
      });
      F.nodes.forEach(function (nd) {
        var p = pos[nd.id];
        svg += "<g class=\"fnode z-" + esc(nd.zone || "") + "\" data-id=\"" + esc(nd.id) + "\"><rect x=\"" + p.x + "\" y=\"" + p.y + "\" width=\"" + NW + "\" height=\"" + NH + "\"/>" +
          "<text x=\"" + (p.x + NW / 2) + "\" y=\"" + (p.y + 27) + "\">" + esc(nd.label) + "</text>" +
          "<text class=\"zone-tag\" x=\"" + (p.x + NW / 2) + "\" y=\"" + (p.y + 48) + "\">" + esc(zl[nd.zone] || nd.zone || "") + "</text></g>";
      });
      svg += "<circle class=\"packet\" r=\"11\" cx=\"-50\" cy=\"-50\"><title>คลิกเพื่อดู payload</title></circle></svg>";
      el.innerHTML = "<h3>" + esc(F.title) + "</h3>" + (F.intro ? "<p class=\"meta\">" + esc(F.intro) + "</p>" : "") + svg +
        "<div class=\"controls\"><button data-a=\"reset\" aria-label=\"เริ่มใหม่\">⏮ เริ่มใหม่</button>" +
        "<button data-a=\"prev\" aria-label=\"ย้อนหนึ่งขั้น\">◀ ย้อน</button>" +
        "<button data-a=\"play\" aria-label=\"เล่นหรือหยุด\">▶ เล่น</button>" +
        "<button data-a=\"next\" aria-label=\"ไปหนึ่งขั้น\">ถัดไป ▶</button><span class=\"counter\"></span></div>" +
        "<div class=\"step-text\" aria-live=\"polite\"></div>" +
        "<details class=\"payload\"><summary>ดู payload จริงของขั้นนี้</summary><div class=\"pl-title meta\"></div><pre><code></code></pre></details>" +
        "<details><summary class=\"meta\">ทุกขั้น</summary><ol class=\"steps\">" +
        F.steps.map(function (s, i) { return "<li data-i=\"" + i + "\">" + esc(s.label) + "</li>"; }).join("") + "</ol></details>";

      var packet = el.querySelector(".packet"), text = el.querySelector(".step-text"),
        counter = el.querySelector(".counter"), plBox = el.querySelector(".payload"),
        plTitle = el.querySelector(".pl-title"), plCode = el.querySelector(".payload code"),
        playBtn = el.querySelector("[data-a=play]");
      var idx = -1, timer = null, anim = null;

      function center(id) { var p = pos[id]; return { x: p.x + NW / 2, y: p.y }; } // จุดวิ่งบนขอบบนของกล่อง ไม่บังชื่อ
      function setPacket(pt) { packet.setAttribute("cx", pt.x); packet.setAttribute("cy", pt.y); }
      function move(a, b, done) {
        if (anim) cancelAnimationFrame(anim);
        if (REDUCED) { setPacket(b); return done && done(); }
        var t0 = null, dur = 900;
        function f(ts) {
          if (!t0) t0 = ts;
          var k = Math.min(1, (ts - t0) / dur), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
          setPacket({ x: a.x + (b.x - a.x) * e, y: a.y + (b.y - a.y) * e });
          if (k < 1) anim = requestAnimationFrame(f); else if (done) done();
        }
        anim = requestAnimationFrame(f);
      }
      function render(i, animate) {
        var prev = idx;
        idx = i;
        el.querySelectorAll(".fnode").forEach(function (g) { g.classList.remove("active"); });
        el.querySelectorAll("ol.steps li").forEach(function (li) { li.classList.toggle("active", +li.dataset.i === i); });
        if (i < 0) {
          setPacket({ x: -50, y: -50 });
          text.innerHTML = "กด <b>▶ เล่น</b> หรือ <b>ถัดไป ▶</b> เพื่อดูข้อมูลวิ่งทีละขั้น";
          counter.textContent = "0 / " + F.steps.length;
          plTitle.textContent = ""; plCode.textContent = "";
          return;
        }
        var s = F.steps[i];
        var from = center(s.from), to = center(s.to);
        el.querySelector(".fnode[data-id=\"" + s.to + "\"]").classList.add("active");
        if (animate && prev === i - 1) move(from, to); else setPacket(to);
        text.innerHTML = "<b>ขั้น " + (i + 1) + ": " + esc(s.label) + "</b><br>" + s.explain;
        counter.textContent = (i + 1) + " / " + F.steps.length;
        if (s.payload) {
          plBox.hidden = false;
          plTitle.textContent = s.payload.title || "";
          plCode.textContent = typeof s.payload.body === "string" ? s.payload.body : JSON.stringify(s.payload.body, null, 2);
        } else { plBox.hidden = true; }
      }
      function stop() { clearInterval(timer); timer = null; playBtn.textContent = "▶ เล่น"; }
      function play() {
        if (timer) return stop();
        if (idx >= F.steps.length - 1) render(-1);
        playBtn.textContent = "⏸ หยุด";
        render(idx + 1, true);
        timer = setInterval(function () {
          if (idx >= F.steps.length - 1) return stop();
          render(idx + 1, true);
        }, REDUCED ? 3500 : 2600);
      }
      el.querySelector(".controls").addEventListener("click", function (ev) {
        var a = ev.target.getAttribute("data-a");
        if (a === "play") play();
        if (a === "next") { stop(); if (idx < F.steps.length - 1) render(idx + 1, true); }
        if (a === "prev") { stop(); if (idx > -1) render(idx - 1, false); }
        if (a === "reset") { stop(); render(-1); }
      });
      el.querySelectorAll("ol.steps li").forEach(function (li) {
        li.addEventListener("click", function () { stop(); render(+li.dataset.i, false); });
      });
      packet.addEventListener("click", function () { plBox.open = true; plBox.scrollIntoView({ block: "nearest" }); });
      render(-1);
    }).catch(function (e) { el.textContent = "โหลด data-flow ไม่ได้: " + e.message; });
  }

  // ---------- กล่องคำสั่ง ----------
  var SHELLS = { cmd: "CMD", powershell: "PowerShell", container: "Container", ui: "Docker Desktop UI", browser: "เบราว์เซอร์" };
  function cmdBox(el) {
    var sh = el.dataset.shell;
    var head = document.createElement("div");
    head.className = "cmd-head";
    head.innerHTML = "<span class=\"shell\">[" + esc(el.dataset.shellLabel || SHELLS[sh] || sh) + "]</span>" +
      (el.dataset.cwd ? "<span class=\"cwd\">อยู่ที่: " + esc(el.dataset.cwd) + "</span>" : "") +
      "<span class=\"spacer\"></span>" +
      (el.hasAttribute("data-untested") ? "<span class=\"badge untested\" title=\"ยังไม่มีผลรันจริงบนเครื่อง Windows ของผู้เรียน\">ยังไม่ได้ทดสอบบน Windows</span>" : "");
    var run = el.querySelector("pre.run");
    if (run) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = "copy";
      btn.setAttribute("aria-label", "คัดลอกคำสั่ง");
      btn.addEventListener("click", function () {
        var t = run.textContent.replace(/\s+$/, "");
        (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(function () {
          btn.textContent = "copied ✓";
        }, function () { btn.textContent = "เลือกข้อความแล้วกด Ctrl+C"; });
        setTimeout(function () { btn.textContent = "copy"; }, 1800);
      });
      head.appendChild(btn);
    }
    el.insertBefore(head, el.firstChild);
  }

  // ---------- กล่องไฟล์ (ผู้เรียนสร้างไฟล์เองแล้ววางโค้ด) ----------
  function copyButton(getText, label) {
    var btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = label;
    btn.setAttribute("aria-label", "คัดลอกเนื้อไฟล์ทั้งหมด");
    btn.addEventListener("click", function () {
      (navigator.clipboard ? navigator.clipboard.writeText(getText()) : Promise.reject()).then(function () {
        btn.textContent = "copied ✓";
      }, function () { btn.textContent = "เลือกข้อความแล้วกด Ctrl+C"; });
      setTimeout(function () { btn.textContent = label; }, 1800);
    });
    return btn;
  }
  function fileBox(el) {
    var code = el.querySelector("pre.file-code");
    var head = document.createElement("div");
    head.className = "file-head";
    head.innerHTML = "<span class=\"shell\">[ไฟล์]</span><span class=\"cwd\">" + esc(el.dataset.path || "") + "</span>" +
      (el.dataset.version ? "<span class=\"badge\">" + esc(el.dataset.version) + "</span>" : "") + "<span class=\"spacer\"></span>";
    if (code) head.appendChild(copyButton(function () { return code.textContent.replace(/\s+$/, "") + "\n"; }, "copy ทั้งไฟล์"));
    el.insertBefore(head, el.firstChild);
  }

  // ---------- ลิงก์โค้ด ----------
  function codeRef(a) {
    var line = a.dataset.line ? a.dataset.line.split("-") : [];
    a.href = a.dataset.repo === "self" ? selfUrl(a.dataset.path, line[0]) : upstreamUrl(a.dataset.path, line[0], line[1]);
    a.target = "_blank";
    a.rel = "noopener";
    if (!a.textContent.trim()) a.textContent = a.dataset.path + (a.dataset.line ? ":" + a.dataset.line : "");
    a.title = (a.dataset.repo === "self" ? CFG.repo : CFG.upstream.repo + " @ " + CFG.upstream.commit.slice(0, 8)) +
      " · " + a.dataset.path + (a.dataset.line ? ":" + a.dataset.line : "");
  }

  // ---------- checklist (จำใน localStorage) ----------
  function checklist(ul) {
    var key = "checklist:" + ul.dataset.key, state = store(key) || {};
    var items = ul.querySelectorAll("li");
    var prog = document.createElement("p");
    prog.className = "progress";
    function update() {
      var n = 0;
      items.forEach(function (li) { if (state[li.dataset.id]) n++; });
      prog.textContent = "ทำแล้ว " + n + " / " + items.length + " ข้อ (จำไว้ในเบราว์เซอร์นี้)";
    }
    items.forEach(function (li) {
      var id = li.dataset.id;
      li.innerHTML = "<label><input type=\"checkbox\"" + (state[id] ? " checked" : "") + "><span>" + li.innerHTML + "</span></label>";
      li.querySelector("input").addEventListener("change", function (e) {
        state[id] = e.target.checked; store(key, state); update();
      });
    });
    ul.parentNode.insertBefore(prog, ul.nextSibling);
    update();
  }

  // ---------- quiz ----------
  function quiz(el) {
    var ans = +el.dataset.answer;
    el.querySelectorAll("ol > li").forEach(function (li, i) {
      var b = document.createElement("button");
      b.type = "button";
      b.innerHTML = li.innerHTML;
      li.innerHTML = "";
      li.appendChild(b);
      b.addEventListener("click", function () {
        el.classList.add("answered");
        b.classList.add(i === ans ? "right" : "wrong");
        el.querySelectorAll("ol > li button")[ans].classList.add("right");
      });
    });
  }

  // ---------- หน้า Timeline ----------
  function timeline(el) {
    lessons().then(function (D) {
      var L = D.lessons;
      var done = L.filter(function (l) { return l.status === "done"; });
      var next = L.filter(function (l) { return l.status !== "done"; })[0];
      var last = done[done.length - 1];
      var snaps = CFG.snapshots || [];
      var now = document.getElementById("now");
      if (now) {
        now.innerHTML = "<p>ตอนนี้อยู่บท <b>" + esc(last ? last.id + ": " + last.title : "-") + "</b>" +
          (next ? " · บทถัดไปคือ <b>" + esc(next.id + ": " + next.title) + "</b>" : "") + "</p>" +
          "<p class=\"meta\">เรียนแล้ว " + done.length + " จาก " + L.length + " บทในแผน</p>";
      }
      var map = document.querySelector(".anatomy[data-from-next]");
      if (map && next) { map.dataset.current = next.anatomy.join(","); }
      var html = "";
      D.phases.forEach(function (p) {
        var ls = L.filter(function (l) { return l.phase === p.id; });
        if (!ls.length) return;
        html += "<section class=\"phase\"><h3>Phase " + p.id + ": " + esc(p.title) + "</h3><ul class=\"tl\">";
        ls.forEach(function (l) {
          var st = l.status === "done" ? "done" : (next && l.id === next.id ? "next" : "planned");
          var badge = { done: "เรียนแล้ว", next: "บทถัดไป", planned: "ในแผน" }[st];
          var links = [];
          if (l.page) links.push("<a href=\"" + esc(url(l.page)) + "\">เปิดบท</a>");
          if (CFG.mode !== "snapshot" && snaps.indexOf(l.id) >= 0) links.push("<a href=\"" + esc(url("v/" + l.id + "/")) + "\">เวอร์ชัน lesson-" + esc(l.id) + "</a>");
          if (l.issue) links.push("<a href=\"https://github.com/" + esc(CFG.repo) + "/issues/" + l.issue + "\">issue #" + l.issue + "</a>");
          if (l.pr) links.push("<a href=\"https://github.com/" + esc(CFG.repo) + "/pull/" + l.pr + "\">PR #" + l.pr + "</a>");
          html += "<li class=\"" + st + "\"><span class=\"num\">" + esc(l.id) + "</span>" + esc(l.title) +
            " <span class=\"badge " + st + "\">" + badge + "</span>" +
            (l.date ? " <span class=\"meta\">" + esc(l.date) + "</span>" : "") +
            (links.length ? "<span class=\"links\">" + links.join("") + "</span>" : "") + "</li>";
        });
        html += "</ul></section>";
      });
      el.innerHTML = html;
      if (map) anatomyMap(map);
    }).catch(function (e) { el.textContent = "โหลด Timeline ไม่ได้: " + e.message; });
  }

  function init() {
    topbar();
    document.querySelectorAll(".cmd").forEach(cmdBox);
    document.querySelectorAll(".file").forEach(fileBox);
    document.querySelectorAll("a.code-ref").forEach(codeRef);
    document.querySelectorAll("ul.checklist").forEach(checklist);
    document.querySelectorAll(".quiz").forEach(quiz);
    document.querySelectorAll(".flow[data-src]").forEach(flow);
    var tl = document.getElementById("timeline");
    if (tl) timeline(tl);
    document.querySelectorAll(".anatomy:not([data-from-next])").forEach(anatomyMap);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
