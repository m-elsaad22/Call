(function () {
  var groups = [
    { sel: ".why-cards", skin: "benefits", per: [1, 2, 2], rows: [1, 2, 2], ms: 4200 },
    { sel: ".services-grid", skin: "services", per: [1, 2, 3], ms: 3800 },
    { sel: ".hub-grid", skin: "hub", per: [1, 2, 3], ms: 4600 },
    { sel: ".team-grid", skin: "team", per: [1, 2, 3], ms: 5000 },
    { sel: ".area-cards", skin: "cities", per: [1, 2, 2], rows: [1, 2, 2], ms: 4400 },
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

  function rowCount(cfg) {
    if (!cfg.rows) return 1;
    var w = window.innerWidth;
    if (w <= 640) return cfg.rows[0];
    if (w <= 1024) return cfg.rows[1];
    return cfg.rows[2];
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
      var cols = Math.min(perCount(cfg), Math.max(1, cards.length));
      var rows = Math.min(rowCount(cfg), Math.max(1, cards.length));
      if (rows > 1 && cards.length <= cols) rows = 1;
      var gap = cfg.skin === "results" ? 18 : 16;
      var width = view.clientWidth;
      var cardW = Math.max(rows > 1 ? 140 : 160, (width - gap * (cols - 1)) / cols);
      if (rows > 1) {
        track.classList.add("rukn-hs-rows");
        track.style.display = "grid";
        track.style.gridAutoFlow = "column";
        var fill = cfg.skin === "benefits";
        track.style.gridTemplateRows = "repeat(" + rows + ", " + (fill ? "minmax(0, 1fr)" : "auto") + ")";
        track.style.gap = gap + "px";
        track.style.height = fill ? "100%" : "";
        cards.forEach(function (card) {
          card.style.flex = "";
          card.style.width = cardW + "px";
          card.style.maxWidth = cardW + "px";
          card.style.marginInlineEnd = "0";
          card.style.height = fill ? "100%" : "";
        });
      } else {
        track.classList.remove("rukn-hs-rows");
        track.style.display = "";
        track.style.gridAutoFlow = "";
        track.style.gridTemplateRows = "";
        track.style.gap = "";
        track.style.height = "";
        cards.forEach(function (card) {
          card.style.flex = "0 0 " + cardW + "px";
          card.style.width = cardW + "px";
          card.style.maxWidth = cardW + "px";
          card.style.marginInlineEnd = gap + "px";
          card.style.height = "";
        });
      }
      step = cardW + gap;
      var columns = Math.ceil(cards.length / rows);
      var maxIdx = Math.max(0, columns - cols);
      if (idx > maxIdx) idx = maxIdx;
      nav.hidden = cards.length <= cols * rows;
      apply();
    }

    function apply() {
      var sign = isRtl() ? 1 : -1;
      track.style.transform = "translateX(" + sign * idx * step + "px)";
    }

    function maxIdx() {
      var cardsNow = visibleCards(track);
      var cols = Math.min(perCount(cfg), Math.max(1, cardsNow.length));
      var rows = Math.min(rowCount(cfg), Math.max(1, cardsNow.length));
      if (rows > 1 && cardsNow.length <= cols) rows = 1;
      return Math.max(0, Math.ceil(cardsNow.length / rows) - cols);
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

  function fillFinder() {
    var root = document.querySelector("[id^='ruknfinder']");
    if (!root || root.getAttribute("data-rukn-finder-fill") === "1") return;
    var res = root.querySelector("[data-fn-result]");
    var svc = root.querySelector("[data-fn-svc]");
    var city = root.querySelector("[data-fn-city]");
    var timeEl = root.querySelector("[data-fr-time]");
    var titleEl = root.querySelector("[data-fr-title]");
    var subEl = root.querySelector("[data-fr-sub]");
    if (!res || !svc || !city || !timeEl || !titleEl || !subEl) return;
    var times = null;
    var timesFallback = "";
    var subTemplate = "";
    var scripts = document.querySelectorAll("script");
    for (var i = 0; i < scripts.length; i++) {
      var text = scripts[i].textContent || "";
      if (text.indexOf("data-fr-time") === -1 || text.indexOf("var times=") === -1) continue;
      var tm = text.match(/var times=(\{.*?\}|\[.*?\]);/);
      var sm = text.match(/var subTemplate="([^"]*)"/);
      var fb = text.match(/times\[c\]\|\|"([^"]*)"/);
      if (!tm) continue;
      try { times = tm[1].charAt(0) === "{" ? JSON.parse(tm[1]) : {}; } catch (err) { times = null; }
      if (sm) subTemplate = sm[1];
      if (fb) timesFallback = fb[1];
      break;
    }
    if (!times) return;
    root.setAttribute("data-rukn-finder-fill", "1");
    function placeholder(value) {
      return !value || value === "Services" || value === "الخدمات" || value === "Choose a service" || value === "اختر الخدمة";
    }
    if (!city.options.length) {
      var seen = {};
      document.querySelectorAll(".acard .ah b").forEach(function (node) {
        var name = (node.textContent || "").trim();
        if (!name || seen[name]) return;
        seen[name] = true;
        var opt = document.createElement("option");
        opt.value = name;
        opt.textContent = name;
        city.appendChild(opt);
      });
      if (city.options.length) city.dispatchEvent(new Event("change"));
    }
    if (placeholder(svc.value)) {
      for (var n = 0; n < svc.options.length; n++) {
        if (!placeholder(svc.options[n].value)) {
          svc.selectedIndex = n;
          svc.dispatchEvent(new Event("change"));
          break;
        }
      }
    }
    function paint() {
      var s = svc.value;
      var c = city.value;
      if (placeholder(s) || !c) {
        res.hidden = true;
        return;
      }
      titleEl.textContent = s + " — " + c;
      subEl.textContent = subTemplate.split("{city}").join(c).split("{service}").join(s);
      timeEl.textContent = times[c] || times[String(c).replace(/\s+$/, "")] || timesFallback || "";
      res.hidden = !timeEl.textContent;
    }
    paint();
    svc.addEventListener("change", paint);
    city.addEventListener("change", paint);
  }

  function boot() {
    groups.forEach(function (cfg) {
      document.querySelectorAll(cfg.sel).forEach(function (track) {
        setup(track, cfg);
      });
    });
    fillFinder();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
