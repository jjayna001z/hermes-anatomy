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
  // แสดงแบบ static ทั้งหมด ไม่มี dropdown: แถวตัวละคร (โปรแกรม + บทบาทในคำเปรียบเทียบ), sequence diagram
  // (ใครเรียกใคร ตามลำดับ) และทุกขั้นย่อยพร้อมคำอธิบายภาษาง่าย คำเปรียบเทียบ รายละเอียด และ payload จริง
  // ปุ่ม เล่น/ถัดไป แค่ไฮไลต์ทีละขั้น (ไม่ซ่อนอะไร) และไม่ขยับเมื่อ prefers-reduced-motion
  var ZONE = { host: "Windows host", vm: "Docker Desktop (WSL2)", container: "container", volume: "volume / bind mount", external: "อินเทอร์เน็ต" };
  var NUM = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳";
  function wrapText(s, max) {
    var words = String(s).split(" "), lines = [""];
    words.forEach(function (w) {
      var cur = lines[lines.length - 1];
      if (cur && (cur + " " + w).length > max) lines.push(w); else lines[lines.length - 1] = cur ? cur + " " + w : w;
    });
    return lines.slice(0, 3);
  }
  function seqFlow(el) {
    getJSON(el.dataset.src).then(function (D) {
      var F = el.dataset.key ? (D.flows || {})[el.dataset.key] : D;
      if (!F) throw new Error("ไม่พบ flow " + el.dataset.key + " ใน " + el.dataset.src);
      el.classList.add("seq");
      var lane = {}, byId = {};
      F.nodes.forEach(function (nd, i) { lane[nd.id] = i; byId[nd.id] = nd; });
      var n = F.nodes.length, LW = 140, W = n * LW, HEAD = 70, ROW = 46, H = HEAD + F.steps.length * ROW + 20;
      function cx(id) { return lane[id] * LW + LW / 2; }

      var svg = "<svg viewBox=\"0 0 " + W + " " + H + "\" style=\"min-width:" + W + "px\" role=\"img\" aria-label=\"" +
        esc(F.title) + ": ลำดับว่าโปรแกรมไหนเรียกโปรแกรมไหน\"><defs><marker id=\"sq-arr-" + esc(el.dataset.key || "main") +
        "\" viewBox=\"0 0 10 10\" refX=\"9\" refY=\"5\" markerWidth=\"7\" markerHeight=\"7\" orient=\"auto-start-reverse\"><path d=\"M0,0 L10,5 L0,10 z\" fill=\"currentColor\"/></marker></defs>";
      var mk = "url(#sq-arr-" + esc(el.dataset.key || "main") + ")";
      F.nodes.forEach(function (nd) {
        var x = cx(nd.id), lines = wrapText(nd.label, 17);
        svg += "<g class=\"lane z-" + esc(nd.zone || "") + "\"><line x1=\"" + x + "\" y1=\"" + HEAD + "\" x2=\"" + x + "\" y2=\"" + (H - 6) + "\"/>" +
          "<rect x=\"" + (x - LW / 2 + 6) + "\" y=\"4\" width=\"" + (LW - 12) + "\" height=\"" + (HEAD - 12) + "\" rx=\"8\"/>";
        var y0 = 4 + (HEAD - 12) / 2 - (lines.length - 1) * 7 + 4;
        lines.forEach(function (ln, j) { svg += "<text x=\"" + x + "\" y=\"" + (y0 + j * 14) + "\">" + esc(ln) + "</text>"; });
        svg += "</g>";
      });
      F.steps.forEach(function (s, i) {
        var y = HEAD + i * ROW + ROW / 2 + 6, a = cx(s.from), b = cx(s.to), lab = (NUM[i] || (i + 1) + ".") + " " + s.label;
        svg += "<g class=\"msg\" data-i=\"" + i + "\" tabindex=\"0\"><title>" + esc(lab) + "</title>";
        if (s.from === s.to) {
          var left = lane[s.from] === n - 1; // lane ขวาสุด: วนไปทางซ้ายแทน
          var d = left ? -36 : 36;
          svg += "<path d=\"M" + a + "," + (y - 8) + " h" + d + " v16 h" + (-d) + "\" marker-end=\"" + mk + "\"/>" +
            "<text class=\"mlabel\" x=\"" + (a + (left ? -42 : 42)) + "\" y=\"" + (y + 4) + "\" text-anchor=\"" + (left ? "end" : "start") + "\">" + esc(lab) + "</text>";
        } else {
          var lo = Math.min(a, b), hi = Math.max(a, b), rightHalf = (lo + hi) / 2 > W / 2;
          svg += "<line x1=\"" + a + "\" y1=\"" + y + "\" x2=\"" + (b + (b > a ? -6 : 6)) + "\" y2=\"" + y + "\" marker-end=\"" + mk + "\"/>" +
            "<text class=\"mlabel\" x=\"" + (rightHalf ? hi - 6 : lo + 6) + "\" y=\"" + (y - 7) + "\" text-anchor=\"" + (rightHalf ? "end" : "start") + "\">" + esc(lab) + "</text>";
        }
        svg += "</g>";
      });
      svg += "<circle class=\"packet\" r=\"8\" cx=\"-50\" cy=\"-50\"/></svg>";

      var cast = "<ul class=\"cast\">" + F.nodes.map(function (nd) {
        return "<li class=\"z-" + esc(nd.zone || "") + "\"><b>" + esc(nd.label) + "</b><span class=\"zone-tag\">" + esc(ZONE[nd.zone] || nd.zone || "") + "</span>" +
          (nd.role ? "<span class=\"role\">เปรียบเหมือน " + esc(nd.role) + "</span>" : "") + "</li>";
      }).join("") + "</ul>";

      var steps = "<ol class=\"seq-steps\">" + F.steps.map(function (s, i) {
        var fr = byId[s.from], to = byId[s.to];
        var who = s.from === s.to ? "<span class=\"chip z-" + esc(fr.zone) + "\">" + esc(fr.label) + "</span> ทำเอง"
          : "<span class=\"chip z-" + esc(fr.zone) + "\">" + esc(fr.label) + "</span> <span class=\"arr\">→</span> <span class=\"chip z-" + esc(to.zone) + "\">" + esc(to.label) + "</span>";
        var pl = s.payload ? "<div class=\"ss-payload\"><div class=\"pl-title\">payload จริงของขั้นนี้: <b>" + esc(s.payload.title || "") + "</b></div><pre><code>" +
          esc(typeof s.payload.body === "string" ? s.payload.body : JSON.stringify(s.payload.body, null, 2)) + "</code></pre></div>" : "";
        return "<li class=\"seq-step\" data-i=\"" + i + "\"><div class=\"ss-head\"><span class=\"ss-num\">" + (i + 1) + "</span>" + who +
          "<span class=\"ss-label\">" + esc(s.label) + "</span></div>" +
          (s.simple ? "<p class=\"ss-simple\">" + esc(s.simple) + "</p>" : "") +
          (s.analogy ? "<p class=\"ss-analogy\"><b>เปรียบเทียบ:</b> " + esc(s.analogy) + "</p>" : "") +
          (s.explain ? "<p class=\"ss-tech\"><b>รายละเอียด:</b> " + s.explain + "</p>" : "") + pl + "</li>";
      }).join("") + "</ol>";

      el.innerHTML = "<h3>" + esc(F.title) + "</h3>" + (F.intro ? "<p class=\"meta\">" + esc(F.intro) + "</p>" : "") +
        "<p class=\"seq-cap\">ตัวละครในขั้นนี้</p>" + cast +
        "<p class=\"seq-cap\">ใครเรียกใคร (อ่านจากบนลงล่าง)</p><div class=\"seq-svg\">" + svg + "</div>" +
        "<div class=\"controls\"><button data-a=\"reset\" aria-label=\"เริ่มใหม่\">⏮ เริ่มใหม่</button>" +
        "<button data-a=\"prev\" aria-label=\"ย้อนหนึ่งขั้น\">◀ ย้อน</button>" +
        "<button data-a=\"play\" aria-label=\"เล่นหรือหยุด\">▶ เล่น</button>" +
        "<button data-a=\"next\" aria-label=\"ไปหนึ่งขั้น\">ถัดไป ▶</button><span class=\"counter\" aria-live=\"polite\"></span></div>" +
        "<p class=\"seq-cap\">ทุกขั้นย่อย (" + F.steps.length + " ขั้น)</p>" + steps;

      var packet = el.querySelector(".packet"), counter = el.querySelector(".counter"), playBtn = el.querySelector("[data-a=play]");
      var idx = -1, timer = null, anim = null;
      function render(i, animate) {
        idx = i;
        el.querySelectorAll(".msg").forEach(function (g) { g.classList.toggle("on", +g.dataset.i === i); });
        el.querySelectorAll(".seq-step").forEach(function (li) { li.classList.toggle("on", +li.dataset.i === i); });
        if (anim) cancelAnimationFrame(anim);
        if (i < 0) { packet.setAttribute("cx", -50); counter.textContent = "ทุกขั้นแสดงอยู่ด้านล่าง · กดเล่นเพื่อไฮไลต์ทีละขั้น"; return; }
        counter.textContent = "ขั้นย่อย " + (i + 1) + " / " + F.steps.length + ": " + F.steps[i].label;
        var s = F.steps[i], y = HEAD + i * ROW + ROW / 2 + 6, a = cx(s.from), b = cx(s.to);
        packet.setAttribute("cy", y);
        if (!animate || REDUCED || a === b) { packet.setAttribute("cx", b); return; }
        var t0 = null;
        packet.setAttribute("cx", a);
        anim = requestAnimationFrame(function f(ts) {
          if (!t0) t0 = ts;
          var k = Math.min(1, (ts - t0) / 800), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
          packet.setAttribute("cx", a + (b - a) * e);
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
    // หน้าที่มี <main data-step-flows> ใช้ diagram การทำงานของโปรแกรมแบบ static ทุกอัน บทก่อนหน้ายังใช้ data-flow แบบเดิม
    var seq = !!document.querySelector("main[data-step-flows]");
    document.querySelectorAll(".flow[data-src]").forEach(seq ? seqFlow : flow);
    var tl = document.getElementById("timeline");
    if (tl) timeline(tl);
    document.querySelectorAll(".anatomy:not([data-from-next])").forEach(anatomyMap);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
