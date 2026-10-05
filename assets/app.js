(function () {
  var d = document;
  var root = d.documentElement;
  var KEY = "mcreshub-site-theme";

  function applyTheme(t, save) {
    root.setAttribute("data-theme", t);
    var m = d.querySelector('meta[name="theme-color"]');
    if (m) m.setAttribute("content", t === "dark" ? "#0a0913" : "#f5f3fb");
    var b = d.getElementById("themeBtn");
    if (b) {
      b.querySelector("i").className = t === "dark" ? "ri-sun-line" : "ri-moon-line";
      b.setAttribute("aria-label", t === "dark" ? "切换到浅色主题" : "切换到深色主题");
    }
    if (save) { try { localStorage.setItem(KEY, t); } catch (e) {} }
  }

  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) {}
  applyTheme(saved || (window.matchMedia && matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark"), false);

  var themeBtn = d.getElementById("themeBtn");
  if (themeBtn) themeBtn.addEventListener("click", function () {
    applyTheme(root.getAttribute("data-theme") === "dark" ? "light" : "dark", true);
  });

  var nav = d.getElementById("nav");
  var onScroll = function () { nav.classList.toggle("scrolled", window.scrollY > 12); };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  var menuBtn = d.getElementById("menuBtn");
  var mnav = d.getElementById("mnav");
  if (menuBtn && mnav) {
    var setMenu = function (open) {
      mnav.classList.toggle("open", open);
      menuBtn.querySelector("i").className = open ? "ri-close-line" : "ri-menu-line";
      menuBtn.setAttribute("aria-label", open ? "关闭菜单" : "打开菜单");
    };
    menuBtn.addEventListener("click", function () { setMenu(!mnav.classList.contains("open")); });
    mnav.addEventListener("click", function (e) { if (e.target.closest("a")) setMenu(false); });
  }

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (en.isIntersecting) {
        en.target.classList.add("in");
        io.unobserve(en.target);
      }
    });
  }, { threshold: 0.12, rootMargin: "0px 0px -36px 0px" });
  d.querySelectorAll("[data-rv]").forEach(function (el) { io.observe(el); });

  function easeOutCubic(x) { return 1 - Math.pow(1 - x, 3); }

  var counters = d.querySelectorAll("[data-count]");
  var cio = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      cio.unobserve(en.target);
      var el = en.target;
      var target = parseInt(el.getAttribute("data-count"), 10) || 0;
      var dur = 1500;
      var t0 = null;
      function step(ts) {
        if (t0 === null) t0 = ts;
        var p = Math.min((ts - t0) / dur, 1);
        el.textContent = Math.round(target * easeOutCubic(p));
        if (p < 1) requestAnimationFrame(step);
      }
      requestAnimationFrame(step);
    });
  }, { threshold: 0.6 });
  counters.forEach(function (el) { cio.observe(el); });

  var hero = d.querySelector(".hero");
  var visual = d.querySelector(".hero-visual");
  if (hero && visual && matchMedia("(pointer: fine)").matches && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var tx = 0, ty = 0, cx = 0, cy = 0, raf = null;
    function loop() {
      raf = requestAnimationFrame(function () {
        cx += (tx - cx) * 0.075;
        cy += (ty - cy) * 0.075;
        visual.style.transform = "translate(" + cx.toFixed(2) + "px," + cy.toFixed(2) + "px) rotateY(" + (cx * 0.16).toFixed(2) + "deg) rotateX(" + (-cy * 0.12).toFixed(2) + "deg)";
        if (Math.abs(tx - cx) > 0.04 || Math.abs(ty - cy) > 0.04) loop();
        else raf = null;
      });
    }
    hero.addEventListener("mousemove", function (e) {
      var r = hero.getBoundingClientRect();
      tx = ((e.clientX - r.left) / r.width - 0.5) * 16;
      ty = ((e.clientY - r.top) / r.height - 0.5) * 12;
      if (raf === null) loop();
    });
    hero.addEventListener("mouseleave", function () {
      tx = 0; ty = 0;
      if (raf === null) loop();
    });
  }

  var yr = d.getElementById("yr");
  if (yr) yr.textContent = new Date().getFullYear();
})();
