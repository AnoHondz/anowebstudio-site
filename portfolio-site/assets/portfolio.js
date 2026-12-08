/* Anotida Hondonga portfolio: progressive enhancement only. Every page works without this file. */
(function () {
  "use strict";
  var doc = document.documentElement;
  doc.classList.remove("no-js");
  var RM = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var FINE = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------------------------------------------------------- theme (light default, dark only when chosen) */
  var toggle = $("[data-theme-toggle]");
  function setTheme(dark) {
    if (dark) doc.dataset.theme = "dark"; else delete doc.dataset.theme;
    try { localStorage.setItem("ah-theme", dark ? "dark" : "light"); } catch (e) {}
    var m = $('meta[name="theme-color"]'); if (m) m.content = dark ? "#0a0b0e" : "#f6f6f3";
    if (toggle) toggle.setAttribute("aria-label", dark ? "Switch to light theme" : "Switch to dark theme");
  }
  if (toggle) {
    toggle.setAttribute("aria-label", doc.dataset.theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
    toggle.addEventListener("click", function () { setTheme(doc.dataset.theme !== "dark"); });
  }

  /* ---------------------------------------------------------- header */
  var top = $(".top");
  function onScroll() { if (top) top.classList.toggle("scrolled", window.scrollY > 8); }
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  /* ---------------------------------------------------------- count-up */
  function fmt(n) { return Math.round(n).toLocaleString("en-US"); }
  function countUp(el) {
    var end = parseFloat(el.dataset.count), suf = el.dataset.suffix || "";
    if (RM || !isFinite(end)) return;
    var t0 = null, dur = 1300;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      el.textContent = fmt(end * e) + suf;
      if (p < 1) requestAnimationFrame(step);
    }
    el.textContent = "0" + suf;
    requestAnimationFrame(step);
  }

  /* ---------------------------------------------------------- reveal on scroll */
  var io = "IntersectionObserver" in window ? new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      var el = en.target;
      el.classList.add("in");
      $$("[data-count]", el).forEach(countUp);
      if (el.matches("[data-count]")) countUp(el);
      io.unobserve(el);
    });
  }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 }) : null;
  $$(".reveal").forEach(function (el) { if (io) io.observe(el); else el.classList.add("in"); });
  $$(".tile [data-count], .stage [data-count]").forEach(function (el) { if (io) io.observe(el); });

  /* ---------------------------------------------------------- 3D tilt on pointer (fine pointers only) */
  if (FINE && !RM) {
    $$("[data-stage], [data-tilt]").forEach(function (box) {
      var rig = $(".stage-rig", box) || $(".rig", box);
      if (!rig) return;
      var base = box.matches("[data-stage]") ? [8, -16] : box.classList.contains("cs-visual") ? [6, -12]
        : box.classList.contains("desk-stage") ? [8, -8] : [0, 0];
      var host = box.closest(".tile") || box;
      var cur = [0, 0], tgt = [0, 0], raf = 0, active = false;
      function frame() {
        cur[0] += (tgt[0] - cur[0]) * 0.1; cur[1] += (tgt[1] - cur[1]) * 0.1;
        rig.style.transform = "rotateX(" + (base[0] - cur[1] * 8).toFixed(2) + "deg) rotateY(" + (base[1] + cur[0] * 10).toFixed(2) + "deg)";
        box.style.setProperty("--mx", cur[0].toFixed(3)); box.style.setProperty("--my", cur[1].toFixed(3));
        if (active || Math.abs(tgt[0] - cur[0]) > 0.002 || Math.abs(tgt[1] - cur[1]) > 0.002) raf = requestAnimationFrame(frame);
        else { raf = 0; if (!active) { rig.style.transform = ""; box.classList.remove("tilting"); } }
      }
      host.addEventListener("pointermove", function (e) {
        var r = box.getBoundingClientRect();
        tgt = [Math.max(-0.5, Math.min(0.5, (e.clientX - r.left) / r.width - 0.5)), Math.max(-0.5, Math.min(0.5, (e.clientY - r.top) / r.height - 0.5))];
        active = true; box.classList.add("tilting");
        if (!raf) raf = requestAnimationFrame(frame);
      });
      host.addEventListener("pointerleave", function () { active = false; tgt = [0, 0]; if (!raf) raf = requestAnimationFrame(frame); });
    });
  }

  /* ---------------------------------------------------------- table of contents */
  var tocLinks = $$(".toc a");
  if (tocLinks.length && io) {
    var map = {};
    tocLinks.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var tio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          tocLinks.forEach(function (a) { a.classList.remove("on"); });
          var a = map[en.target.id]; if (a) a.classList.add("on");
        }
      });
    }, { rootMargin: "-30% 0px -60% 0px" });
    Object.keys(map).forEach(function (id) { var s = document.getElementById(id); if (s) tio.observe(s); });
  }

  /* ---------------------------------------------------------- architecture diagrams */
  $$(".arch").forEach(function (box) {
    var nodes = $$(".node", box), detail = $(".detail", box);
    if (!detail || !nodes.length) return;
    function pick(n) {
      nodes.forEach(function (x) { x.setAttribute("aria-pressed", x === n ? "true" : "false"); });
      var tech = (n.dataset.tech || "").split("|").filter(Boolean)
        .map(function (t) { return "<li>" + t + "</li>"; }).join("");
      detail.innerHTML = "<h4>" + $(".t", n).textContent + "</h4><p>" + n.dataset.detail + "</p>" +
        (tech ? '<ul class="tags">' + tech + "</ul>" : "");
    }
    nodes.forEach(function (n) { n.addEventListener("click", function () { pick(n); }); });
    pick(nodes[0]);
    if (!RM && io) {
      var aio = new IntersectionObserver(function (en) { box.classList.toggle("live", en[0].isIntersecting); });
      aio.observe(box);
    }
  });

  /* ---------------------------------------------------------- charts with states (tweened SVG attributes) */
  var NUM = /-?\d+(\.\d+)?/g;
  function tweenAttr(el, name, to, dur) {
    var from = el.getAttribute(name) || to;
    var a = (from.match(NUM) || []).map(Number), b = (to.match(NUM) || []).map(Number);
    if (RM || a.length !== b.length || !a.length) { el.setAttribute(name, to); return; }
    var parts = to.replace(NUM, "\u0000").split("\u0000"), t0 = null;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3), s = parts[0];
      for (var k = 0; k < b.length; k++) s += (a[k] + (b[k] - a[k]) * e).toFixed(1) + parts[k + 1];
      el.setAttribute(name, p < 1 ? s : to);
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  $$("[data-chart]").forEach(function (chart) {
    var btns = $$(".seg button[data-state]", chart), tip = $(".chart-tip", chart), state = 0;
    function apply(s) {
      state = s;
      btns.forEach(function (b) { b.setAttribute("aria-pressed", +b.dataset.state === s ? "true" : "false"); });
      $$("[data-tw]", chart).forEach(function (el) {
        var tw = JSON.parse(el.dataset.tw);
        Object.keys(tw).forEach(function (k) { if (tw[k][s] != null) tweenAttr(el, k, String(tw[k][s]), 650); });
      });
      $$("[data-tx]", chart).forEach(function (el) {
        var tx = JSON.parse(el.dataset.tx); if (tx[s] == null) return;
        if (el === tip) el.innerHTML = tx[s]; else el.textContent = tx[s];
      });
      $$("[data-cls]", chart).forEach(function (el) { el.setAttribute("class", JSON.parse(el.dataset.cls)[s]); });
      $$("[data-tip]", chart).forEach(function (el) {
        var t = $("title", el); if (t) t.textContent = JSON.parse(el.dataset.tip)[s];
      });
    }
    btns.forEach(function (b) { b.addEventListener("click", function () { apply(+b.dataset.state); }); });
    if (tip) {
      $$("[data-tip]", chart).forEach(function (el) {
        el.addEventListener("pointerenter", function () { tip.textContent = JSON.parse(el.dataset.tip)[state]; });
        el.addEventListener("pointerleave", function () { tip.innerHTML = JSON.parse(tip.dataset.tx)[state]; });
      });
    }
  });

  /* ---------------------------------------------------------- shot inspector (Content Studio) */
  var shotEl = document.getElementById("shot-data");
  var SHOTS = shotEl ? JSON.parse(shotEl.textContent) : null;
  function pc(v) { return (v * 100).toFixed(v < 0.1 && v > 0 ? 1 : 0) + "%"; }
  $$("[data-inspector]").forEach(function (box) {
    if (!SHOTS) return;
    var src = box.dataset.src, idx = 0, timer = null, playing = !RM, visible = false;
    var fr = $(".insp-frame", box), crop = $(".crop", box), subj = $(".subject", box), tag = $(".tag", box);
    var why = $(".insp-why", box), scrub = $("[data-scrub]", box), count = $("[data-count-label]", box), play = $("[data-play]", box);
    var M = {}; $$(".meter", box).forEach(function (m) { M[m.dataset.m] = m; });
    function setM(k, text, v) { var m = M[k]; if (!m) return; $("b", m).textContent = text; m.style.setProperty("--v", Math.max(0, Math.min(1, v))); }
    function show(i) {
      var list = SHOTS[src]; idx = (i + list.length) % list.length;
      var r = list[idx], floor = r[0], face = r[1], person = r[2], team = r[3], motion = r[4], tx = r[5], wide = !!r[6];
      fr.classList.toggle("is-wide", wide);
      crop.style.left = (Math.max(0, Math.min(1 - 0.3164, tx - 0.1582)) * 100).toFixed(2) + "%";
      subj.style.left = "calc(" + (tx * 100).toFixed(1) + "% - 3%)";
      subj.style.setProperty("--h", (person > 0 ? 18 + person * 50 : face > 0 ? 34 : 22).toFixed(0) + "%");
      subj.style.opacity = person > 0 || face > 0 ? "1" : ".35";
      tag.textContent = "shot " + (idx + 1) + (wide ? " · wide" : "");
      setM("floor", pc(floor), floor);
      setM("face", face > 0 ? (face * 100).toFixed(1) + "% area" : "none", face * 60);
      setM("person", person > 0 ? pc(person) + " tall" : "none", person);
      setM("motion", motion.toFixed(1), motion / 50);
      setM("knicks", pc(team), team * 4);
      if (scrub) { scrub.max = list.length - 1; scrub.value = idx; }
      if (count) count.textContent = (idx + 1) + " / " + list.length;
      if (why) {
        var basis = face > 0 ? "the largest face" : person > 0 ? "the tallest person (" + pc(person) + " of frame height)" : "the motion centroid (no face or person found)";
        why.innerHTML = wide
          ? "<b>Wide shot.</b> " + pc(floor) + " of the frame is floor and nobody is close to the camera, so it is skipped on the first pass. If it is needed, the full 16:9 frame is placed over a blurred 9:16 background instead of being cropped."
          : "<b>Crop centered at " + pc(tx) + " across</b>, on " + basis + ". Rule: face first, then person, then motion, using the median of two sampled frames.";
      }
    }
    function tick() { show(idx + 1); }
    function run() { clearInterval(timer); timer = null; if (playing && visible) timer = setInterval(tick, 1500); }
    function setPlaying(p) {
      playing = p; run();
      if (play) { play.innerHTML = p ? play.dataset.pauseHtml : play.dataset.playHtml; play.setAttribute("aria-label", p ? "Pause" : "Play"); }
    }
    if (play) {
      play.dataset.pauseHtml = play.innerHTML;
      play.dataset.playHtml = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 4v16l13-8z"/></svg><span>Play</span>';
      play.addEventListener("click", function () { setPlaying(!playing); });
      if (!playing) { play.innerHTML = play.dataset.playHtml; play.setAttribute("aria-label", "Play"); }
    }
    if (scrub) scrub.addEventListener("input", function () { setPlaying(false); show(+scrub.value); });
    $$(".seg button[data-src]", box).forEach(function (b, _, all) {
      b.addEventListener("click", function () {
        all.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        src = b.dataset.src; show(0);
      });
    });
    if (io) {
      new IntersectionObserver(function (en) { visible = en[0].isIntersecting; run(); }).observe(box);
    }
    // start on a close-up so the crop is visible straight away
    var first = SHOTS[src].findIndex(function (r) { return !r[6] && r[2] > 0.4; });
    show(first > 0 ? first : 0);
  });

  /* ---------------------------------------------------------- real-footage comparison and muted loops (Content Studio) */
  $$("video[data-loop]").forEach(function (v) {
    if (RM || !io) return;  // reduced motion: the poster frame stays
    new IntersectionObserver(function (en) {
      if (en[0].isIntersecting) { v.preload = "auto"; var p = v.play(); if (p && p.catch) p.catch(function () {}); } else v.pause();
    }, { threshold: 0.25 }).observe(v);
  });

  /* ---------------------------------------------------------- before / after slider */
  $$("[data-compare]").forEach(function (c) {
    var r = $("input", c);
    r.addEventListener("input", function () { c.style.setProperty("--pos", r.value + "%"); });
  });

  /* ---------------------------------------------------------- desktop routing simulator */
  $$("[data-router]").forEach(function (box) {
    var btns = $$("[data-route]", box), hops = $$(".hop", box);
    function pick(b) {
      btns.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      var d = JSON.parse(b.dataset.route);
      hops.forEach(function (h, i) {
        $("b", h).textContent = d.v[i];
        h.classList.toggle("on", !!d.on[i]); h.classList.toggle("off", !d.on[i]);
      });
    }
    btns.forEach(function (b) { b.addEventListener("click", function () { pick(b); }); });
    if (btns[0]) pick(btns[0]);
  });

  /* ---------------------------------------------------------- skills: where each technology was used */
  var sk = $("[data-skills]");
  if (sk) {
    var names = JSON.parse(sk.dataset.names), panel = $(".skill-panel"), skills = $$(".skill", sk);
    var hint = panel ? panel.innerHTML : "";
    var LEVEL = { projects: "Used in shipped projects", coursework: "Used in university coursework", learning: "Currently learning" };
    function select(btn) {
      var on = btn && btn.getAttribute("aria-pressed") !== "true";
      skills.forEach(function (s) { s.setAttribute("aria-pressed", on && s === btn ? "true" : "false"); });
      if (!panel) return;
      if (!on) { panel.innerHTML = hint; return; }
      var used = btn.dataset.projects.split(" ").map(function (p) {
        return /^(scorpred|ano-web-studio|content-studio|ano-desktop)$/.test(p)
          ? '<a href="/' + p + '/">' + names[p] + " →</a>" : "<span>" + names[p] + "</span>";
      }).join("");
      panel.innerHTML = '<span class="t">' + $("span:not(.mono-mark)", btn).textContent + "<small>" + LEVEL[btn.dataset.level] + "</small></span>" +
        '<span class="used">' + used + "</span>";
    }
    skills.forEach(function (s) { s.addEventListener("click", function () { select(s); }); });
    $$("[data-filter]").forEach(function (f, _, all) {
      f.addEventListener("click", function () {
        all.forEach(function (x) { x.setAttribute("aria-pressed", x === f ? "true" : "false"); });
        var k = f.dataset.filter;
        sk.classList.toggle("skills-dim", k !== "all");
        skills.forEach(function (s) { s.classList.toggle("match", k !== "all" && s.dataset.projects.split(" ").indexOf(k) > -1); });
      });
    });
  }

  /* ---------------------------------------------------------- website demo gallery */
  var demoData = document.getElementById("demo-data");
  if (demoData) {
    var DEMOS = JSON.parse(demoData.textContent);
    // scroll previews: each screenshot pans from top to bottom at a steady reading pace
    function measure(screen) {
      var im = $("img", screen); if (!im) return;
      var d = Math.max(0, im.offsetHeight - screen.clientHeight);
      screen.style.setProperty("--d", d + "px");
      screen.style.setProperty("--dur", Math.max(4, d / 140).toFixed(1) + "s");
    }
    var screens = $$("[data-pan]");
    screens.forEach(function (sc) {
      var im = $("img", sc);
      if (im.complete) measure(sc); else im.addEventListener("load", function () { measure(sc); });
    });
    window.addEventListener("resize", function () { screens.forEach(measure); });
    if (!RM && !FINE && io) {
      // touch screens have no hover: pan while the card is in view
      var pio = new IntersectionObserver(function (es) {
        es.forEach(function (e) { e.target.classList.toggle("panning", e.isIntersecting); });
      }, { threshold: 0.55 });
      $$(".demo").forEach(function (d) { pio.observe(d); });
    }
    // full-page preview
    var box = $(".demo-box"), bimg = $("[data-box-img]", box), body = $(".demo-box-body", box), cur = 0, view = "d", opener = null;
    function show(v) {
      view = v; var d = DEMOS[cur];
      $$("[data-view]", box).forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.view === v ? "true" : "false"); });
      body.classList.toggle("is-phone", v === "m");
      bimg.src = d[v]; bimg.width = d[v + "w"][0]; bimg.height = d[v + "w"][1];
      bimg.alt = "Full-page " + (v === "m" ? "phone" : "desktop") + " screenshot of the " + d.name + " website demo";
      body.scrollTop = 0;
    }
    $$(".demo-open").forEach(function (b) {
      b.addEventListener("click", function () {
        cur = +b.dataset.demo; opener = b;
        $("[data-box-name]", box).textContent = DEMOS[cur].name;
        $("[data-box-cat]", box).textContent = DEMOS[cur].category;
        show("d");
        if (box.showModal) box.showModal(); else box.setAttribute("open", "");
        document.documentElement.classList.add("box-open");
      });
    });
    $$("[data-view]", box).forEach(function (b) { b.addEventListener("click", function () { show(b.dataset.view); }); });
    function close() { if (box.close) box.close(); else box.removeAttribute("open"); }
    $("[data-box-close]", box).addEventListener("click", close);
    box.addEventListener("click", function (e) { if (e.target === box) close(); });
    box.addEventListener("close", function () { document.documentElement.classList.remove("box-open"); if (opener) opener.focus(); });
  }


  // Film Room player: source, perception output and 9:16 reframe, kept in sync, with one timeline
  $$("[data-fr]").forEach(function (box) {
    var vids = $$("video", box), m = vids[0], playBtn = $("[data-fr-play]", box), speed = $("[data-fr-speed]", box);
    var range = $("[data-fr-range]", box), clock = $("[data-fr-time]", box), track = $(".fr-track", box);
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches, raf = 0, userPaused = false;
    function t2s(t) { t = Math.max(0, t || 0); return Math.floor(t / 60) + ":" + ("0" + Math.floor(t % 60)).slice(-2); }
    function paint() {
      var d = m.duration || 17.7, t = m.currentTime || 0;
      track.style.setProperty("--p", (t / d * 100).toFixed(2) + "%");
      if (document.activeElement !== range) range.value = Math.round(t / d * 1000);
      clock.textContent = t2s(t) + " / " + t2s(d);
      vids.slice(1).forEach(function (v) {
        var target = Math.min(t, (v.duration || d) - 0.05);
        if (Math.abs(v.currentTime - target) > 0.12) v.currentTime = target;
      });
    }
    function loop() { paint(); raf = m.paused ? 0 : requestAnimationFrame(loop); }
    function play() {
      vids.forEach(function (v) { v.preload = "auto"; var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); });
      playBtn.setAttribute("aria-pressed", "true"); playBtn.setAttribute("aria-label", "Pause");
      if (!raf) raf = requestAnimationFrame(loop);
    }
    function pause() {
      vids.forEach(function (v) { v.pause(); });
      playBtn.setAttribute("aria-pressed", "false"); playBtn.setAttribute("aria-label", "Play");
      paint();
    }
    playBtn.addEventListener("click", function () { if (m.paused) { userPaused = false; play(); } else { userPaused = true; pause(); } });
    speed.addEventListener("click", function () {
      var r = m.playbackRate === 1 ? 0.5 : (m.playbackRate === 0.5 ? 0.25 : 1);
      vids.forEach(function (v) { v.playbackRate = r; });
      speed.textContent = r + "×";
    });
    range.addEventListener("input", function () {
      var t = range.value / 1000 * (m.duration || 17.7);
      vids.forEach(function (v) { v.preload = "auto"; v.currentTime = Math.min(t, (v.duration || t) - 0.05); });
      paint();
    });
    m.addEventListener("loadedmetadata", paint);
    m.addEventListener("seeked", paint);
    box.addEventListener("keydown", function (e) {
      if (e.target === range) return;
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
        var step = (e.key === "ArrowRight" ? 1 : -1) / 24;  // one frame
        pause(); vids.forEach(function (v) { v.currentTime = Math.max(0, v.currentTime + step); }); paint(); e.preventDefault();
      }
    });
    if (!reduce && "IntersectionObserver" in window) {
      new IntersectionObserver(function (en) {
        if (en[0].isIntersecting) { if (!userPaused && m.paused) play(); } else if (!m.paused) pause();
      }, { threshold: 0.45 }).observe(box);
    }
  });

  var yr = document.getElementById("yr"); if (yr) yr.textContent = new Date().getFullYear();
})();
