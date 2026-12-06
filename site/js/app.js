// Small, dependency-free: menu, copy buttons, table of contents.
(function () {
  "use strict";

  var btn = document.querySelector(".menubtn");
  var nav = document.querySelector(".nav");
  if (btn && nav) {
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) {
        nav.classList.remove("open");
        btn.setAttribute("aria-expanded", "false");
      }
    });
  }

  document.querySelectorAll("[data-copy]").forEach(function (b) {
    b.addEventListener("click", function () {
      var text = b.getAttribute("data-copy");
      var done = function () {
        var old = b.innerHTML;
        var label = b.getAttribute("aria-label");
        b.classList.add("done");
        b.innerHTML = b.getAttribute("data-done") || old;
        b.setAttribute("aria-label", "Copied");
        setTimeout(function () {
          b.innerHTML = old;
          b.classList.remove("done");
          if (label) b.setAttribute("aria-label", label);
        }, 1400);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () {});
      } else {
        var t = document.createElement("textarea");
        t.value = text; document.body.appendChild(t); t.select();
        try { document.execCommand("copy"); done(); } catch (e) {}
        document.body.removeChild(t);
      }
    });
  });

  // Mark the section you have scrolled past. The first heading is marked at the top.
  var links = Array.prototype.slice.call(document.querySelectorAll(".toc a[href^='#']"));
  if (!links.length) return;
  var heads = links.map(function (a) { return document.getElementById(a.getAttribute("href").slice(1)); })
                   .filter(Boolean);
  if (!heads.length) return;
  var ticking = false;
  function mark() {
    var line = 120, active = heads[0];
    heads.forEach(function (h) {
      if (h.getBoundingClientRect().top <= line) active = h;
    });
    links.forEach(function (a) {
      var on = a.getAttribute("href") === "#" + active.id;
      a.classList.toggle("active", on);
      if (on) a.setAttribute("aria-current", "true");
      else a.removeAttribute("aria-current");
    });
  }
  window.addEventListener("scroll", function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () { mark(); ticking = false; });
  }, { passive: true });
  mark();
})();
