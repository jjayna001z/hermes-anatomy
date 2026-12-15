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

  // ---------- diagram การไหลของการทำงานของโปรแกรม (หน้าที่มี <main data-step-flows>, บท 18 ขึ้นไป) ----------
  // ส่วนบน: แผนที่ component แบบเดิม (ก้อนข้อมูลวิ่ง + ปุ่ม เริ่มใหม่/ย้อน/เล่น/ถัดไป) พร้อมกล่อง "ขั้นนี้" และ
  // "payload จริงของขั้นนี้" ที่เปิดไว้ตลอด · ส่วนล่าง: ตัวละคร (โปรแกรม + บทบาทในคำเปรียบเทียบ), sequence diagram
  // (ใครเรียกใคร) และทุกขั้นย่อยพร้อมคำอธิบายภาษาง่าย คำเปรียบเทียบ รายละเอียด และ payload จริง
  // ทั้งหมดแสดงแบบ static ไม่มี dropdown · ปุ่มแค่ไฮไลต์ทีละขั้น และไม่ขยับเมื่อ prefers-reduced-motion
  var ZONE = { host: "Windows host", vm: "Docker Desktop (WSL2)", container: "container", volume: "volume / bind mount", external: "อินเทอร์เน็ต" };
  var NUM = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳";
  // ตัดข้อความเป็นบรรทัดไม่เกิน max ตัวอักษร: ตัดที่ช่องว่างก่อน ถ้าคำยาวเกิน (เช่น path) ตัดหลัง \ หรือ /
  function wrapText(s, max, maxLines) {
    var tokens = [];
    String(s).split(" ").forEach(function (w) {
      while (w.length > max) {
        var cut = Math.max(w.lastIndexOf("\\", max - 1), w.lastIndexOf("/", max - 1));
        cut = cut > 0 ? cut + 1 : max;
        tokens.push(w.slice(0, cut)); w = w.slice(cut);
      }
      tokens.push(w);
    });
    var lines = [""];
    tokens.forEach(function (w) {
      var cur = lines[lines.length - 1], glue = cur && !/[\\\/]$/.test(cur) ? " " : "";
      if (cur && (cur + glue + w).length > max) lines.push(w); else lines[lines.length - 1] = cur + glue + w;
    });
    if (lines.length > maxLines) { lines = lines.slice(0, maxLines); lines[maxLines - 1] = lines[maxLines - 1].slice(0, max - 1) + "…"; }
    return lines;
  }
  // ความกว้างโดยประมาณของข้อความ (px) ที่ font 12px: ตัวอักษรไทยที่เป็นสระบน/ล่างไม่กินที่
  function textW(s) { return String(s).replace(/[ัิ-ฺ็-๎]/g, "").length * 6.8; }
  function svgLines(lines, x, yMid, lh, cls) {
    var y0 = yMid - (lines.length - 1) * lh / 2;
    return lines.map(function (ln, j) {
      return "<text" + (cls ? " class=\"" + cls + "\"" : "") + " x=\"" + x + "\" y=\"" + (y0 + j * lh) + "\">" + esc(ln) + "</text>";
    }).join("");
  }
  // ข้อมูลเข้า → ข้อมูลออก ของขั้น (ถ้ามี s.io = {in, out}) วางเหนือ payload (บท 23 เป็นต้นไป)
  function ioHtml(s) {
    if (!s.io) return "";
    return "<div class=\"io\"><div class=\"io-in\"><div class=\"io-h\">▶ ข้อมูลเข้า (input)</div><pre><code>" + esc(s.io["in"]) + "</code></pre></div>" +
      "<div class=\"io-arrow\" aria-hidden=\"true\">→</div>" +
      "<div class=\"io-out\"><div class=\"io-h\">◀ ข้อมูลออก (output)</div><pre><code>" + esc(s.io.out) + "</code></pre></div></div>";
  }
  function payloadHtml(p) {
    return esc(typeof p.body === "string" ? p.body : JSON.stringify(p.body, null, 2));
  }

  function seqFlow(el) {
    getJSON(el.dataset.src).then(function (D) {
      var F = el.dataset.key ? (D.flows || {})[el.dataset.key] : D;
      if (!F) throw new Error("ไม่พบ flow " + el.dataset.key + " ใน " + el.dataset.src);
      el.classList.add("seq");
      var uid = esc(el.dataset.key || "main");
      var lane = {}, byId = {};
      F.nodes.forEach(function (nd, i) { lane[nd.id] = i; byId[nd.id] = nd; });
      var n = F.nodes.length;

      // ===== 1) แผนที่ component (แบบเดิม): กล่องเรียงแบบงูเลื้อย + ก้อนข้อมูลวิ่ง =====
      var cols = Math.min(n, 4), rows = Math.ceil(n / cols);
      var GW = 1000, NW = 210, NH = 64, GAPY = 70, GH = rows * NH + (rows - 1) * GAPY + 40, pos = {};
      F.nodes.forEach(function (nd, i) {
        var r = Math.floor(i / cols), c = i % cols;
        if (r % 2 === 1) c = cols - 1 - c;
        var slot = GW / 4, off = (GW - slot * cols) / 2; // กล่องกว้างเท่ากันทุก flow ไม่ขยายตามจำนวน
        pos[nd.id] = { x: off + slot * c + (slot - NW) / 2, y: 20 + r * (NH + GAPY) };
      });
      var g = "<svg class=\"gridmap\" viewBox=\"0 0 " + GW + " " + GH + "\" role=\"img\" aria-label=\"" + esc(F.title) + ": แผนที่โปรแกรมที่เกี่ยวข้อง\">";
      F.steps.forEach(function (st) {
        var a = pos[st.from], b = pos[st.to];
        if (st.from === st.to) return;
        g += "<line class=\"flink\" x1=\"" + (a.x + NW / 2) + "\" y1=\"" + (a.y + NH / 2) + "\" x2=\"" + (b.x + NW / 2) + "\" y2=\"" + (b.y + NH / 2) + "\"/>";
      });
      F.nodes.forEach(function (nd) {
        var p = pos[nd.id], lines = wrapText(nd.label, 26, 2);
        g += "<g class=\"fnode z-" + esc(nd.zone || "") + "\" data-id=\"" + esc(nd.id) + "\"><rect x=\"" + p.x + "\" y=\"" + p.y + "\" width=\"" + NW + "\" height=\"" + NH + "\"/>" +
          svgLines(lines, p.x + NW / 2, p.y + (lines.length > 1 ? 24 : 28), 15) +
          "<text class=\"zone-tag\" x=\"" + (p.x + NW / 2) + "\" y=\"" + (p.y + NH - 9) + "\">" + esc(ZONE[nd.zone] || nd.zone || "") + "</text></g>";
      });
      g += "<circle class=\"packet\" r=\"11\" cx=\"-50\" cy=\"-50\"/></svg>";

      // ===== 2) sequence diagram: ใครเรียกใคร (ขนาดจริง ไม่ขยาย ล้นแล้วเลื่อนแนวนอน) =====
      var LW = 150, HEAD = 66, ROW = 44, W = n * LW;
      function cx(id) { return lane[id] * LW + LW / 2; }
      var msgs = F.steps.map(function (s, i) {
        var lab = (NUM[i] || (i + 1) + ".") + " " + s.label, a = cx(s.from), b = cx(s.to);
        var x = s.from === s.to ? a + 42 : Math.min(a, b) + 8;
        W = Math.max(W, Math.ceil(x + textW(lab) + 12));
        return { lab: lab, a: a, b: b, x: x };
      });
      var H = HEAD + F.steps.length * ROW + 16;
      var mk = "url(#sq-arr-" + uid + ")";
      var svg = "<svg class=\"seqmap\" width=\"" + W + "\" height=\"" + H + "\" style=\"width:" + W + "px;height:" + H + "px\" viewBox=\"0 0 " + W + " " + H + "\" role=\"img\" aria-label=\"" +
        esc(F.title) + ": ลำดับว่าโปรแกรมไหนเรียกโปรแกรมไหน\"><defs><marker id=\"sq-arr-" + uid +
        "\" viewBox=\"0 0 10 10\" refX=\"9\" refY=\"5\" markerWidth=\"7\" markerHeight=\"7\" orient=\"auto-start-reverse\"><path d=\"M0,0 L10,5 L0,10 z\" fill=\"currentColor\"/></marker></defs>";
      F.nodes.forEach(function (nd) {
        var x = cx(nd.id);
        svg += "<g class=\"lane z-" + esc(nd.zone || "") + "\"><line x1=\"" + x + "\" y1=\"" + (HEAD - 6) + "\" x2=\"" + x + "\" y2=\"" + (H - 6) + "\"/>" +
          "<rect x=\"" + (x - LW / 2 + 6) + "\" y=\"4\" width=\"" + (LW - 12) + "\" height=\"" + (HEAD - 14) + "\" rx=\"8\"/>" +
          svgLines(wrapText(nd.label, 18, 3), x, 4 + (HEAD - 14) / 2 + 4, 13) + "</g>";
      });
      F.steps.forEach(function (s, i) {
        var m = msgs[i], y = HEAD + i * ROW + ROW / 2 + 4;
        svg += "<g class=\"msg\" data-i=\"" + i + "\" tabindex=\"0\"><title>" + esc(m.lab) + "</title>";
        if (s.from === s.to) {
          svg += "<path d=\"M" + m.a + "," + (y - 8) + " h34 v16 h-34\" marker-end=\"" + mk + "\"/>" +
            "<text class=\"mlabel\" x=\"" + m.x + "\" y=\"" + (y + 4) + "\">" + esc(m.lab) + "</text>";
        } else {
          svg += "<line x1=\"" + m.a + "\" y1=\"" + y + "\" x2=\"" + (m.b + (m.b > m.a ? -6 : 6)) + "\" y2=\"" + y + "\" marker-end=\"" + mk + "\"/>" +
            "<text class=\"mlabel\" x=\"" + m.x + "\" y=\"" + (y - 7) + "\">" + esc(m.lab) + "</text>";
        }
        svg += "</g>";
      });
      svg += "<circle class=\"packet\" r=\"7\" cx=\"-50\" cy=\"-50\"/></svg>";

      var cast = "<ul class=\"cast\">" + F.nodes.map(function (nd) {
        return "<li class=\"z-" + esc(nd.zone || "") + "\"><b>" + esc(nd.label) + "</b><span class=\"zone-tag\">" + esc(ZONE[nd.zone] || nd.zone || "") + "</span>" +
          (nd.role ? "<span class=\"role\">เปรียบเหมือน " + esc(nd.role) + "</span>" : "") + "</li>";
      }).join("") + "</ul>";

      var steps = "<ol class=\"seq-steps\">" + F.steps.map(function (s, i) {
        var fr = byId[s.from], to = byId[s.to];
        var who = s.from === s.to ? "<span class=\"chip z-" + esc(fr.zone) + "\">" + esc(fr.label) + "</span> ทำเอง"
          : "<span class=\"chip z-" + esc(fr.zone) + "\">" + esc(fr.label) + "</span> <span class=\"arr\">→</span> <span class=\"chip z-" + esc(to.zone) + "\">" + esc(to.label) + "</span>";
        var pl = s.payload ? "<div class=\"ss-payload\"><div class=\"pl-title\">payload จริงของขั้นนี้: <b>" + esc(s.payload.title || "") + "</b></div><pre><code>" +
          payloadHtml(s.payload) + "</code></pre></div>" : "";
        return "<li class=\"seq-step\" data-i=\"" + i + "\"><div class=\"ss-head\"><span class=\"ss-num\">" + (i + 1) + "</span>" + who +
          "<span class=\"ss-label\">" + esc(s.label) + "</span></div>" +
          (s.simple ? "<p class=\"ss-simple\">" + esc(s.simple) + "</p>" : "") +
          (s.analogy ? "<p class=\"ss-analogy\"><b>เปรียบเทียบ:</b> " + esc(s.analogy) + "</p>" : "") +
          (s.explain ? "<p class=\"ss-tech\"><b>รายละเอียด:</b> " + s.explain + "</p>" : "") + ioHtml(s) + pl + "</li>";
      }).join("") + "</ol>";

      el.innerHTML = "<h3>" + esc(F.title) + "</h3>" + (F.intro ? "<p class=\"meta\">" + esc(F.intro) + "</p>" : "") +
        "<p class=\"seq-cap\">แผนที่: ข้อมูลวิ่งผ่านโปรแกรมไหนบ้าง (กดเล่นเพื่อดูก้อนข้อมูลวิ่ง)</p>" + g +
        "<div class=\"controls\"><button data-a=\"reset\" aria-label=\"เริ่มใหม่\">⏮ เริ่มใหม่</button>" +
        "<button data-a=\"prev\" aria-label=\"ย้อนหนึ่งขั้น\">◀ ย้อน</button>" +
        "<button data-a=\"play\" aria-label=\"เล่นหรือหยุด\">▶ เล่น</button>" +
        "<button data-a=\"next\" aria-label=\"ไปหนึ่งขั้น\">ถัดไป ▶</button><span class=\"counter\"></span></div>" +
        "<div class=\"step-text\" aria-live=\"polite\"></div>" +
        "<div class=\"io-now\"></div>" +
        "<div class=\"payload-now\"><div class=\"pl-title\"></div><pre><code></code></pre></div>" +
        "<p class=\"seq-cap\">ตัวละครในขั้นนี้</p>" + cast +
        "<p class=\"seq-cap\">ใครเรียกใคร (อ่านจากบนลงล่าง)</p><div class=\"seq-svg\">" + svg + "</div>" +
        "<p class=\"seq-cap\">ทุกขั้นย่อย (" + F.steps.length + " ขั้น)</p>" + steps;

      var gPacket = el.querySelector(".gridmap .packet"), sPacket = el.querySelector(".seqmap .packet");
      var counter = el.querySelector(".counter"), text = el.querySelector(".step-text"), playBtn = el.querySelector("[data-a=play]");
      var plTitle = el.querySelector(".payload-now .pl-title"), plCode = el.querySelector(".payload-now code"), plPre = el.querySelector(".payload-now pre");
      var ioNow = el.querySelector(".io-now");
      var idx = -1, timer = null, anim = null;
      function gpt(id) { var p = pos[id]; return { x: p.x + NW / 2, y: p.y }; }
      function setP(c, x, y) { c.setAttribute("cx", x); c.setAttribute("cy", y); }
      function render(i, animate) {
        var prev = idx;
        idx = i;
        el.querySelectorAll(".fnode").forEach(function (x) { x.classList.remove("active"); });
        el.querySelectorAll(".msg").forEach(function (x) { x.classList.toggle("on", +x.dataset.i === i); });
        el.querySelectorAll(".seq-step").forEach(function (x) { x.classList.toggle("on", +x.dataset.i === i); });
        if (anim) cancelAnimationFrame(anim);
        if (i < 0) {
          setP(gPacket, -50, -50); setP(sPacket, -50, -50);
          counter.textContent = "0 / " + F.steps.length;
          text.innerHTML = "กด <b>▶ เล่น</b> หรือ <b>ถัดไป ▶</b> เพื่อดูข้อมูลวิ่งทีละขั้น · ทุกขั้นย่อยแสดงอยู่ด้านล่างแล้ว";
          plTitle.innerHTML = "payload จริงของขั้นนี้: <span class=\"meta\">เลือกขั้นก่อน</span>";
          plPre.hidden = true; ioNow.innerHTML = "";
          return;
        }
        var s = F.steps[i], ga = gpt(s.from), gb = gpt(s.to);
        var y = HEAD + i * ROW + ROW / 2 + 4, sa = cx(s.from), sb = cx(s.to);
        el.querySelector(".fnode[data-id=\"" + s.to + "\"]").classList.add("active");
        counter.textContent = (i + 1) + " / " + F.steps.length;
        text.innerHTML = "<b>ขั้น " + (i + 1) + ": " + esc(s.label) + "</b><br>" + (s.simple ? esc(s.simple) : (s.explain || "")) +
          (s.analogy ? "<br><span class=\"an\">เปรียบเทียบ: " + esc(s.analogy) + "</span>" : "");
        ioNow.innerHTML = ioHtml(s);
        if (s.payload) {
          plTitle.innerHTML = "payload จริงของขั้นนี้: <b>" + esc(s.payload.title || "") + "</b>";
          plCode.innerHTML = payloadHtml(s.payload); plPre.hidden = false;
        } else { plTitle.textContent = "ขั้นนี้ไม่มี payload"; plPre.hidden = true; }
        if (!animate || REDUCED || prev !== i - 1) { setP(gPacket, gb.x, gb.y); setP(sPacket, sb, y); return; }
        var t0 = null;
        setP(gPacket, ga.x, ga.y); setP(sPacket, sa, y);
        anim = requestAnimationFrame(function f(ts) {
          if (!t0) t0 = ts;
          var k = Math.min(1, (ts - t0) / 900), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
          setP(gPacket, ga.x + (gb.x - ga.x) * e, ga.y + (gb.y - ga.y) * e);
          setP(sPacket, sa + (sb - sa) * e, y);
          if (k < 1) anim = requestAnimationFrame(f);
        });
      }
      function stop() { clearInterval(timer); timer = null; playBtn.textContent = "▶ เล่น"; }
      function play() {
        if (timer) return stop();
        if (idx >= F.steps.length - 1) render(-1);
        playBtn.textContent = "⏸ หยุด";
        render(idx + 1, true);
        timer = setInterval(function () { if (idx >= F.steps.length - 1) return stop(); render(idx + 1, true); }, REDUCED ? 3500 : 2600);
      }
      el.querySelector(".controls").addEventListener("click", function (ev) {
        var a = ev.target.getAttribute("data-a");
        if (a === "play") play();
        if (a === "next") { stop(); if (idx < F.steps.length - 1) render(idx + 1, true); }
        if (a === "prev") { stop(); if (idx > -1) render(idx - 1, false); }
        if (a === "reset") { stop(); render(-1); }
      });
      el.querySelectorAll(".msg, .seq-step").forEach(function (x) {
        function pick() { stop(); render(+x.dataset.i, false); }
        x.addEventListener("click", pick);
        x.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); pick(); } });
      });
      render(-1);
    }).catch(function (e) { el.textContent = "โหลด diagram ไม่ได้: " + e.message; });
  }

  // ---------- ภาพเดียวจบ (หน้าสรุป phase แบบเรื่องเล่า) ----------
  // <div class="journey"> มี svg ที่มี g.st[data-st] (สถานี) + circle.packet และ <script type="application/json" class="j-data">
  // j-data = [{st, via:[สถานีที่วิ่งผ่าน], title, what, like, carry}] · เปลี่ยนหัวข้อช่อง like/carry ได้ด้วย data-like-label / data-carry-label
  // prefers-reduced-motion: ก้อนข้อมูลกระโดดไปเลย ไม่เล่นอัตโนมัติ
  function journey(el) {
    var S;
    try { S = JSON.parse(el.querySelector("script.j-data").textContent); } catch (e) { return; }
    var svg = el.querySelector("svg"), pk = svg.querySelector(".packet");
    var pos = {};
    svg.querySelectorAll("g.st").forEach(function (g) {
      var c = g.querySelector("circle");
      pos[g.dataset.st] = { x: +c.getAttribute("cx"), y: +c.getAttribute("cy") };
    });
    var cap = el.querySelector(".caption"), cnt = el.querySelector(".count");
    var idx = 0, timer = null, anim = null;
    function setP(p) { pk.setAttribute("cx", p.x); pk.setAttribute("cy", p.y); }
    function show(i) {
      var s = S[i];
      svg.querySelectorAll("g.st").forEach(function (g) {
        var on = g.dataset.st === String(s.st);
        g.classList.toggle("on", on);
        g.setAttribute("aria-current", on ? "step" : "false");
      });
      S.slice(0, i + 1).forEach(function (x) { var g = svg.querySelector("g.st[data-st=\"" + x.st + "\"]"); if (g) g.classList.add("seen"); });
      cap.innerHTML = "<div class=\"c-title\">ขั้น " + (i + 1) + "/" + S.length + " · " + esc(s.title) + "</div>" +
        "<div><span class=\"k\">เกิดอะไรขึ้น</span>" + esc(s.what) + "</div>" +
        "<div class=\"c-like\"><span class=\"k\">" + esc(el.dataset.likeLabel || "🍜 ในร้านอาหาร") + "</span>" + esc(s.like) + "</div>" +
        "<div class=\"c-carry\"><span class=\"k\">" + esc(el.dataset.carryLabel || "ของที่ถืออยู่ในมือตอนนี้ (ของจริง)") + "</span><pre>" + esc(s.carry) + "</pre></div>";
      cnt.textContent = (i + 1) + " / " + S.length;
    }
    function go(i, animate) {
      if (anim) cancelAnimationFrame(anim);
      var prev = S[idx], s = S[i];
      var pts = (animate && !REDUCED && i === idx + 1 ? [prev.st].concat(s.via || [], [s.st]) : [s.st]).map(function (k) { return pos[k]; });
      idx = i;
      show(i);
      if (pts.length < 2) { setP(pts[0]); return; }
      var seg = [], total = 0;
      for (var j = 1; j < pts.length; j++) { var d = Math.hypot(pts[j].x - pts[j - 1].x, pts[j].y - pts[j - 1].y); seg.push(d); total += d; }
      var dur = Math.min(1800, 300 + total * 1.6), t0 = null;
      anim = requestAnimationFrame(function f(ts) {
        if (t0 === null) t0 = ts;
        var r = Math.min(1, (ts - t0) / dur), want = r * total, k = 0;
        while (k < seg.length - 1 && want > seg[k]) { want -= seg[k]; k++; }
        var a = pts[k], b = pts[k + 1], u = seg[k] ? Math.min(1, want / seg[k]) : 1;
        setP({ x: a.x + (b.x - a.x) * u, y: a.y + (b.y - a.y) * u });
        if (r < 1) anim = requestAnimationFrame(f);
      });
    }
    var playBtn = el.querySelector("[data-act=play]");
    function stop() { clearInterval(timer); timer = null; playBtn.textContent = "▶ เล่น"; }
    function play() {
      if (idx >= S.length - 1) { svg.querySelectorAll("g.st").forEach(function (g) { g.classList.remove("seen"); }); go(0, false); }
      playBtn.textContent = "⏸ หยุด";
      timer = setInterval(function () { if (idx >= S.length - 1) return stop(); go(idx + 1, true); }, REDUCED ? 4500 : 3400);
    }
    el.querySelector(".controls").addEventListener("click", function (ev) {
      var act = ev.target.dataset && ev.target.dataset.act;
      if (!act) return;
      if (act === "play") return timer ? stop() : play();
      stop();
      if (act === "reset") { svg.querySelectorAll("g.st").forEach(function (g) { g.classList.remove("seen"); }); go(0, false); }
      if (act === "prev" && idx > 0) go(idx - 1, false);
      if (act === "next" && idx < S.length - 1) go(idx + 1, true);
    });
    svg.querySelectorAll("g.st").forEach(function (g) {
      function pick() { stop(); for (var i = 0; i < S.length; i++) if (String(S[i].st) === g.dataset.st) return go(i, false); }
      g.addEventListener("click", pick);
      g.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); pick(); } });
    });
    go(0, false);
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
      function item(l) {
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
      }
      D.phases.forEach(function (p) {
        var ls = L.filter(function (l) { return l.phase === p.id; });
        if (!ls.length) return;
        html += "<section class=\"phase\"><h3>Phase " + p.id + ": " + esc(p.title) + "</h3><ul class=\"tl\">";
        ls.forEach(item);
        html += "</ul></section>";
      });
      el.innerHTML = html;
      if (map) anatomyMap(map);
    }).catch(function (e) { el.textContent = "โหลด Timeline ไม่ได้: " + e.message; });
  }

  // ---------- หน้า Roadmap (เกรดทุกบทตามความสำคัญต่อโปรเจกต์ collab) ----------
  // อ่าน data/roadmap.json (เกรด + เหตุผล) คู่กับ data/lessons.json (ชื่อบท, สถานะ, หน้า) บทที่เรียนแล้วมีลิงก์ให้เอง
  function roadmap(el) {
    Promise.all([lessons(), getJSON("data/roadmap.json")]).then(function (r) {
      var D = r[0], R = r[1], G = R.grades, byId = {};
      D.lessons.forEach(function (l) { byId[l.id] = l; });
      function gradeOf(id) { return (R.lessons[id] || {}).g || "green"; }
      function chip(id) {
        var l = byId[id] || { id: id, title: "?" }, g = gradeOf(id);
        var inner = "<span class=\"num\">" + esc(id) + "</span> " + esc(l.title);
        return "<span class=\"rm-chip g-" + g + "\" title=\"" + esc(G[g].label) + "\">" +
          (l.page ? "<a href=\"" + esc(url(l.page)) + "\">" + inner + "</a>" : inner) + "</span>";
      }
      // ความคืบหน้าต่อเกรด
      var prog = document.getElementById("rm-progress");
      if (prog) {
        prog.innerHTML = ["red", "amber", "green"].map(function (g) {
          var ids = Object.keys(R.lessons).filter(function (id) { return R.lessons[id].g === g && byId[id]; });
          var done = ids.filter(function (id) { return byId[id].status === "done"; }).length;
          var pct = ids.length ? Math.round(done * 100 / ids.length) : 0;
          return "<div class=\"rm-prog g-" + g + "\"><div class=\"rm-prog-h\">" + G[g].icon + " " + esc(G[g].label) + "</div>" +
            "<div class=\"rm-bar\" role=\"img\" aria-label=\"เรียนแล้ว " + done + " จาก " + ids.length + " บท\"><span style=\"width:" + pct + "%\"></span></div>" +
            "<div class=\"meta\">เรียนแล้ว <b>" + done + "</b> / " + ids.length + " บท</div>" +
            "<p class=\"rm-how\">" + esc(G[g].how) + "</p></div>";
        }).join("");
      }
      // ลำดับเน้นตอนเริ่มทำโปรเจกต์
      var fo = document.getElementById("rm-focus");
      if (fo) {
        fo.innerHTML = R.focus.map(function (f) {
          return "<li><b>" + esc(f.title) + "</b> <span class=\"meta\">" + esc(f.why) + "</span><div class=\"rm-chips\">" + f.ids.map(chip).join("") + "</div></li>";
        }).join("");
      }
      // ทุกบทแยกตาม phase: แถบสีย่อ + การ์ดทีละบท
      var html = "";
      D.phases.forEach(function (p) {
        var ls = D.lessons.filter(function (l) { return l.phase === p.id; });
        if (!ls.length) return;
        var nRed = ls.filter(function (l) { return gradeOf(l.id) === "red"; }).length;
        html += "<section class=\"rm-phase\"><h3>Phase " + p.id + ": " + esc(p.title) +
          (nRed ? " <span class=\"badge g-red\">แดง " + nRed + " บท</span>" : "") + "</h3>" +
          "<div class=\"rm-strip\" aria-hidden=\"true\">" + ls.map(function (l) { return "<span class=\"g-" + gradeOf(l.id) + "\" title=\"" + esc(l.id) + "\"></span>"; }).join("") + "</div><ul class=\"rm-list\">";
        ls.forEach(function (l) {
          var x = R.lessons[l.id] || {}, g = gradeOf(l.id);
          var st = l.status === "done" ? "<span class=\"badge done\">เรียนแล้ว</span>" : "<span class=\"badge planned\">ในแผน</span>";
          html += "<li class=\"g-" + g + (x.star ? " star" : "") + "\"><span class=\"rm-grade\">" + G[g].icon + (x.star ? " ★" : "") + "</span>" +
            "<div><div class=\"rm-title\"><span class=\"num\">" + esc(l.id) + "</span> " +
            (l.page ? "<a href=\"" + esc(url(l.page)) + "\">" + esc(l.title) + "</a>" : esc(l.title)) + " " + st + "</div>" +
            "<div class=\"rm-why\">" + esc(x.why || "") + "</div></div></li>";
        });
        html += "</ul></section>";
      });
      el.innerHTML = html;
    }).catch(function (e) { el.textContent = "โหลด roadmap ไม่ได้: " + e.message; });
  }

  function init() {
    topbar();
    document.querySelectorAll(".cmd").forEach(cmdBox);
    document.querySelectorAll(".file").forEach(fileBox);
    document.querySelectorAll("a.code-ref").forEach(codeRef);
    document.querySelectorAll("ul.checklist").forEach(checklist);
    document.querySelectorAll(".quiz").forEach(quiz);
    document.querySelectorAll(".journey").forEach(journey);
    // หน้าที่มี <main data-step-flows> ใช้ diagram การทำงานของโปรแกรมแบบ static ทุกอัน บทก่อนหน้ายังใช้ data-flow แบบเดิม
    var seq = !!document.querySelector("main[data-step-flows]");
    document.querySelectorAll(".flow[data-src]").forEach(seq ? seqFlow : flow);
    var tl = document.getElementById("timeline");
    if (tl) timeline(tl);
    var rm = document.getElementById("roadmap");
    if (rm) roadmap(rm);
    document.querySelectorAll(".anatomy:not([data-from-next])").forEach(anatomyMap);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
