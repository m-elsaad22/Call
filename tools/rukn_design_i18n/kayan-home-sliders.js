(function () {
  var groups = [
    { sel: ".why-cards", skin: "benefits", per: [1, 2, 2], ms: 4200 },
    { sel: ".services-grid", skin: "services", per: [1, 2, 3], ms: 3800 },
    { sel: ".hub-grid", skin: "hub", per: [1, 2, 3], ms: 4600 },
    { sel: ".team-grid", skin: "team", per: [1, 2, 3], ms: 5000 },
    { sel: ".area-cards", skin: "cities", per: [1, 1, 2], ms: 4400 },
    { sel: ".blog-grid", skin: "blog", per: [1, 2, 3], ms: 5200 },
    { sel: ".cs-grid", skin: "cases", per: [1, 1, 2], ms: 5600 },
    { sel: ".proj-grid", skin: "works", per: [1, 2, 3], ms: 4000 },
    { sel: ".cert-grid", skin: "certs", per: [1, 2, 3], ms: 4800 },
    { sel: ".price-grid", skin: "price", per: [1, 2, 3], ms: 4500 },
    { sel: ".ba-wrap", skin: "results", per: [1, 1, 1], ms: 6200 },
    { sel: ".stats-grid", skin: "stats", per: [1, 2, 3], ms: 5400 }
  ];

  function visibleCards(track) {
    return Array.prototype.filter.call(track.children, function (card) {
      return card.nodeType === 1 && !card.classList.contains("hide") && getComputedStyle(card).display !== "none";
    });
  }

  function perCount(cfg) {
    var w = window.innerWidth;
    if (w <= 640) return cfg.per[0];
    if (w <= 1024) return cfg.per[1];
    return cfg.per[2];
  }

  function isRtl() {
    var dir = document.documentElement.getAttribute("dir") || getComputedStyle(document.documentElement).direction;
    return dir === "rtl";
  }

  function setup(track, cfg) {
    if (!track || track.getAttribute("data-rukn-hs") === "1") return;
    var cards = visibleCards(track);
    if (cards.length < 2) return;
    track.setAttribute("data-rukn-hs", "1");
    track.classList.add("rukn-hs-track", "rukn-hs-" + cfg.skin);

    var shell = document.createElement("div");
    shell.className = "rukn-hs rukn-hs-" + cfg.skin;
    track.parentNode.insertBefore(shell, track);

    var view = document.createElement("div");
    view.className = "rukn-hs-view rukn-hs-view-" + cfg.skin;
    shell.appendChild(view);
    view.appendChild(track);

    var nav = document.createElement("div");
    nav.className = "rukn-hs-nav rukn-hs-nav-" + cfg.skin;
    var prev = document.createElement("button");
    var next = document.createElement("button");
    prev.type = "button";
    next.type = "button";
    prev.className = "rukn-hs-btn rukn-hs-prev";
    next.className = "rukn-hs-btn rukn-hs-next";
    var en = (document.documentElement.lang || "").indexOf("en") === 0;
    prev.setAttribute("aria-label", en ? "Previous" : "السابق");
    next.setAttribute("aria-label", en ? "Next" : "التالي");
    prev.innerHTML = '<i class="fas fa-chevron-' + (isRtl() ? "right" : "left") + '" aria-hidden="true"></i>';
    next.innerHTML = '<i class="fas fa-chevron-' + (isRtl() ? "left" : "right") + '" aria-hidden="true"></i>';
    nav.appendChild(prev);
    nav.appendChild(next);
    shell.appendChild(nav);

    var idx = 0;
    var step = 0;
    var timer = null;
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    function layout() {
      cards = visibleCards(track);
      var n = Math.min(perCount(cfg), Math.max(1, cards.length));
      var gap = cfg.skin === "results" ? 18 : 16;
      var width = view.clientWidth;
      var cardW = Math.max(160, (width - gap * (n - 1)) / n);
      cards.forEach(function (card) {
        card.style.flex = "0 0 " + cardW + "px";
        card.style.width = cardW + "px";
        card.style.maxWidth = cardW + "px";
        card.style.marginInlineEnd = gap + "px";
      });
      step = cardW + gap;
      var maxIdx = Math.max(0, cards.length - n);
      if (idx > maxIdx) idx = maxIdx;
      nav.hidden = cards.length <= n;
      apply();
    }

    function apply() {
      var sign = isRtl() ? 1 : -1;
      track.style.transform = "translateX(" + sign * idx * step + "px)";
    }

    function maxIdx() {
      var n = Math.min(perCount(cfg), Math.max(1, visibleCards(track).length));
      return Math.max(0, visibleCards(track).length - n);
    }

    function move(dir) {
      idx += dir;
      if (idx > maxIdx()) idx = 0;
      if (idx < 0) idx = maxIdx();
      apply();
    }

    function stop() {
      if (timer) clearInterval(timer);
      timer = null;
    }

    function start() {
      stop();
      if (reduce || nav.hidden) return;
      timer = setInterval(function () { move(1); }, cfg.ms);
    }

    prev.addEventListener("click", function () { move(-1); start(); });
    next.addEventListener("click", function () { move(1); start(); });
    view.addEventListener("mouseenter", stop);
    view.addEventListener("mouseleave", start);
    nav.addEventListener("mouseenter", stop);
    nav.addEventListener("mouseleave", start);

    var startX = 0;
    view.addEventListener("touchstart", function (e) {
      if (!e.changedTouches || !e.changedTouches[0]) return;
      if (e.target && e.target.closest && e.target.closest(".ba-stage")) return;
      startX = e.changedTouches[0].clientX;
      stop();
    }, { passive: true });
    view.addEventListener("touchend", function (e) {
      if (!e.changedTouches || !e.changedTouches[0]) return;
      if (e.target && e.target.closest && e.target.closest(".ba-stage")) { start(); return; }
      var dx = e.changedTouches[0].clientX - startX;
      if (Math.abs(dx) > 40) {
        var forward = isRtl() ? dx > 0 : dx < 0;
        move(forward ? 1 : -1);
      }
      start();
    }, { passive: true });

    window.addEventListener("resize", layout);
    if (cfg.skin === "works") {
      var filters = document.querySelector("[data-proj-filters]");
      if (filters) {
        filters.addEventListener("click", function () {
          idx = 0;
          setTimeout(layout, 0);
        });
      }
    }
    layout();
    start();
  }

  function boot() {
    groups.forEach(function (cfg) {
      document.querySelectorAll(cfg.sel).forEach(function (track) {
        setup(track, cfg);
      });
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
