/* Pitchcraft Labs — site interactions. Vanilla JS, no dependencies (WordPress-friendly: enqueue as-is). */
(function () {
  "use strict";
  var d = document, w = window, root = d.documentElement;
  var reduce = w.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fine = w.matchMedia("(pointer: fine)").matches;

  /* ---------- Loader ---------- */
  function hideLoader() { var l = d.querySelector(".loader"); if (l) l.classList.add("done"); }
  if (d.readyState === "complete") hideLoader(); else w.addEventListener("load", hideLoader);
  setTimeout(hideLoader, 1800);
  w.addEventListener("pageshow", function (e) { if (e.persisted) { d.body.classList.remove("leaving"); hideLoader(); } });

  /* ---------- Header: scrolled / hide on scroll down ---------- */
  var header = d.querySelector(".site-header"), lastY = 0, backTop = d.querySelector(".back-top");
  var ring = backTop && backTop.querySelector("circle"), ringLen = 2 * Math.PI * 22;
  if (ring) { ring.style.strokeDasharray = ringLen; ring.style.strokeDashoffset = ringLen; }
  function onScroll() {
    var y = w.scrollY;
    if (header) {
      header.classList.toggle("scrolled", y > 20);
      header.classList.toggle("hide", y > 400 && y > lastY && !d.body.classList.contains("menu-open"));
    }
    if (backTop) {
      backTop.classList.toggle("show", y > 700);
      var max = d.documentElement.scrollHeight - w.innerHeight;
      if (ring && max > 0) ring.style.strokeDashoffset = ringLen * (1 - y / max);
    }
    lastY = y;
  }
  w.addEventListener("scroll", onScroll, { passive: true }); onScroll();
  if (backTop) backTop.addEventListener("click", function () { w.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" }); });

  /* ---------- Mobile menu ---------- */
  var toggle = d.querySelector(".nav-toggle");
  if (toggle) {
    toggle.addEventListener("click", function () {
      var open = d.body.classList.toggle("menu-open");
      toggle.setAttribute("aria-expanded", open);
    });
    d.querySelectorAll(".nav a").forEach(function (a) { a.addEventListener("click", function () { d.body.classList.remove("menu-open"); toggle.setAttribute("aria-expanded", false); }); });
    d.addEventListener("keydown", function (e) { if (e.key === "Escape") { d.body.classList.remove("menu-open"); toggle.setAttribute("aria-expanded", false); } });
  }

  /* ---------- Cursor glow + card spotlight ---------- */
  if (fine && !reduce) {
    d.body.classList.add("has-pointer");
    var glow = d.querySelector(".cursor-glow"), raf = 0, mx = 0, my = 0;
    w.addEventListener("pointermove", function (e) {
      mx = e.clientX; my = e.clientY;
      if (!raf) raf = requestAnimationFrame(function () { if (glow) { glow.style.setProperty("--mx", mx + "px"); glow.style.setProperty("--my", my + "px"); } raf = 0; });
    }, { passive: true });
  }
  d.querySelectorAll(".card").forEach(function (c) {
    c.addEventListener("pointermove", function (e) {
      var r = c.getBoundingClientRect();
      c.style.setProperty("--x", e.clientX - r.left + "px"); c.style.setProperty("--y", e.clientY - r.top + "px");
    });
  });

  /* ---------- 3D tilt (app cards + hero logo) ---------- */
  if (fine && !reduce) {
    d.querySelectorAll("[data-tilt]").forEach(function (el) {
      var max = parseFloat(el.getAttribute("data-tilt")) || 8;
      el.addEventListener("pointermove", function (e) {
        var r = el.getBoundingClientRect(), px = (e.clientX - r.left) / r.width - .5, py = (e.clientY - r.top) / r.height - .5;
        el.style.transform = "perspective(1000px) rotateX(" + (-py * max) + "deg) rotateY(" + (px * max) + "deg)";
      });
      el.addEventListener("pointerleave", function () { el.style.transform = ""; });
    });
    var asm = d.querySelector(".assembly"), hv = d.querySelector(".hero");
    if (asm && hv) hv.addEventListener("pointermove", function (e) {
      var px = e.clientX / w.innerWidth - .5, py = e.clientY / w.innerHeight - .5;
      asm.style.setProperty("--ry", px * 16 + "deg"); asm.style.setProperty("--rx", -py * 16 + "deg");
    });
    /* Magnetic buttons */
    d.querySelectorAll("[data-magnetic]").forEach(function (b) {
      b.addEventListener("pointermove", function (e) {
        var r = b.getBoundingClientRect();
        b.style.transform = "translate(" + (e.clientX - r.left - r.width / 2) * .25 + "px," + (e.clientY - r.top - r.height / 2) * .35 + "px)";
      });
      b.addEventListener("pointerleave", function () { b.style.transform = ""; });
    });
  }

  /* ---------- Split headings into words ---------- */
  d.querySelectorAll("[data-split]").forEach(function (h) {
    var words = h.textContent.trim().split(/\s+/);
    h.innerHTML = words.map(function (wd, i) {
      return '<span class="split-word"><span style="transition-delay:' + (i * 0.045) + 's">' + wd.replace(/&/g, "&amp;").replace(/</g, "&lt;") + "</span></span>";
    }).join(" ");
    h.classList.add("rv-split");
  });

  /* ---------- Reveal on scroll ---------- */
  var targets = d.querySelectorAll(".rv, .rv-split, .steps, .tl, [data-count], .phone-wrap");
  if ("IntersectionObserver" in w && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("in"); if (en.target.hasAttribute("data-count")) countUp(en.target); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: .12 });
    targets.forEach(function (t) { io.observe(t); });
  } else targets.forEach(function (t) { t.classList.add("in"); if (t.hasAttribute("data-count")) t.textContent = t.getAttribute("data-count") + (t.getAttribute("data-suffix") || ""); });

  function countUp(el) {
    var to = parseFloat(el.getAttribute("data-count")), suf = el.getAttribute("data-suffix") || "", t0 = null, dur = 1400;
    function step(ts) { if (!t0) t0 = ts; var p = Math.min((ts - t0) / dur, 1), e = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(to * e) + suf; if (p < 1) requestAnimationFrame(step); }
    requestAnimationFrame(step);
  }

  /* ---------- Terminal typing ---------- */
  var term = d.querySelector("[data-terminal]");
  if (term) {
    var lines = JSON.parse(term.getAttribute("data-terminal"));
    var out = "", li = 0, ci = 0;
    function render(extra) { term.innerHTML = out + (extra || "") + '<span class="caret"></span>'; }
    if (reduce) { out = lines.map(function (l) { return l.h; }).join("\n"); render(); }
    else {
      var typeLine = function () {
        if (li >= lines.length) { render(); return; }
        var L = lines[li];
        if (L.type) { // typed command
          if (ci <= L.t.length) { render('<span class="p">$</span> ' + L.t.slice(0, ci)); ci++; setTimeout(typeLine, 38 + Math.random() * 40); return; }
        }
        out += L.h + "\n"; li++; ci = 0; render(); setTimeout(typeLine, L.wait || 260);
      };
      setTimeout(typeLine, 1400);
    }
  }

  /* ---------- Filter tabs ---------- */
  d.querySelectorAll("[data-tabs]").forEach(function (tabs) {
    var btns = tabs.querySelectorAll("button"), ind = tabs.querySelector(".ind"), grid = d.querySelector(tabs.getAttribute("data-tabs"));
    function move(b) { if (ind) { ind.style.width = b.offsetWidth + "px"; ind.style.transform = "translateX(" + b.offsetLeft + "px)"; } }
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        btns.forEach(function (x) { x.setAttribute("aria-selected", x === b); });
        move(b);
        var f = b.getAttribute("data-filter");
        grid.querySelectorAll("[data-status]").forEach(function (c) {
          var show = f === "all" || c.getAttribute("data-status") === f;
          c.classList.toggle("is-hidden", !show);
          if (show && !reduce) { c.animate([{ opacity: 0, transform: "translateY(20px) scale(.97)" }, { opacity: 1, transform: "none" }], { duration: 500, easing: "cubic-bezier(.2,.8,.2,1)" }); }
        });
      });
    });
    var sel = tabs.querySelector('[aria-selected="true"]') || btns[0];
    requestAnimationFrame(function () { move(sel); });
    w.addEventListener("resize", function () { move(tabs.querySelector('[aria-selected="true"]')); });
  });

  /* ---------- Forms (FormSubmit AJAX, falls back to normal POST) ---------- */
  d.querySelectorAll("form[data-ajax]").forEach(function (f) {
    f.addEventListener("submit", function (e) {
      if (!w.fetch) return;
      e.preventDefault();
      var msg = f.querySelector(".form-msg"), btn = f.querySelector("[type=submit]"), label = btn.innerHTML;
      if (f.querySelector(".hp") && f.querySelector(".hp").value) return;
      btn.disabled = true; btn.innerHTML = "Sending…";
      var data = {}; new FormData(f).forEach(function (v, k) { data[k] = v; });
      fetch(f.getAttribute("data-ajax"), { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(data) })
        .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
        .then(function (res) {
          if (res.ok && String(res.j.success) !== "false") { msg.className = "form-msg ok"; msg.textContent = f.getAttribute("data-ok") || "Thanks! We'll get back to you soon."; f.reset(); }
          else throw new Error();
        })
        .catch(function () { msg.className = "form-msg err"; msg.innerHTML = 'Something went wrong. Please email us at <a href="mailto:pitchcraftlabs@gmail.com">pitchcraftlabs@gmail.com</a>.'; })
        .finally(function () { btn.disabled = false; btn.innerHTML = label; });
    });
  });

  /* ---------- Copy buttons ---------- */
  var toast = d.querySelector(".toast");
  function showToast(t) { if (!toast) return; toast.textContent = t; toast.classList.add("show"); clearTimeout(showToast.t); showToast.t = setTimeout(function () { toast.classList.remove("show"); }, 1600); }
  d.querySelectorAll("[data-copy]").forEach(function (b) {
    b.addEventListener("click", function () {
      var v = b.getAttribute("data-copy"); if (v.charAt(0) === "#" && d.querySelector(v)) v = d.querySelector(v).innerText.trim();
      (navigator.clipboard ? navigator.clipboard.writeText(v) : Promise.reject()).then(function () { showToast("Copied!"); }, function () { showToast("Copy failed"); });
    });
  });

  /* ---------- Soft page transitions for internal links ---------- */
  if (!reduce) d.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a");
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || a.target === "_blank" || a.hasAttribute("download")) return;
    var href = a.getAttribute("href") || "";
    if (a.origin !== location.origin || href.charAt(0) === "#" || /^(mailto|tel):/.test(href) || (a.pathname === location.pathname && a.hash)) return;
    e.preventDefault(); d.body.classList.add("leaving");
    setTimeout(function () { location.href = a.href; }, 260);
  });

  /* Year */
  d.querySelectorAll("[data-year]").forEach(function (y) { y.textContent = new Date().getFullYear(); });
})();
