(function () {
  var groups = [
    { sel: ".why-cards", skin: "benefits", mode: "stack", ms: 4800 },
    { sel: ".services-grid", skin: "services", mode: "cover", ms: 4400 },
    { sel: ".hub-grid", skin: "hub", mode: "peek", ms: 5000 },
    { sel: ".team-grid", skin: "team", mode: "deck", ms: 5200 },
    { sel: ".area-cards", skin: "cities", mode: "arch", ms: 4600 },
    { sel: ".blog-grid", skin: "blog", mode: "cinema", ms: 5600 },
    { sel: ".cs-grid", skin: "cases", mode: "story", ms: 6000 },
    { sel: ".proj-grid", skin: "works", mode: "gallery", ms: 5400 },
    { sel: ".cert-grid", skin: "certs", mode: "fan", ms: 5000 },
    { sel: ".price-grid", skin: "price", mode: "shelf", ms: 4800 },
    { sel: ".ba-wrap", skin: "results", mode: "compare", ms: 6800 },
    { sel: ".stats-grid", skin: "stats", mode: "band", ms: 5400 }
  ];

  function visibleCards(track) {
    return Array.prototype.filter.call(track.children, function (card) {
      return card.nodeType === 1 && !card.classList.contains("hide") && getComputedStyle(card).display !== "none";
    });
  }

  function isRtl() {
    var dir = document.documentElement.getAttribute("dir") || getComputedStyle(document.documentElement).direction;
    return dir === "rtl";
  }

  function isEnglish() {
    return (document.documentElement.lang || "").indexOf("en") === 0;
  }

  function signedDist(i, idx, n, wrap) {
    var d = i - idx;
    if (wrap && n >= 3) {
      if (d > n / 2) d -= n;
      if (d < -n / 2) d += n;
    }
    return d;
  }

  function setup(track, cfg) {
    if (!track || track.getAttribute("data-rukn-hs") === "1") return;
    var cards = visibleCards(track);
    if (cards.length < 2) return;
    track.setAttribute("data-rukn-hs", "1");
    track.classList.add("rukn-hs-track", "rukn-hs-" + cfg.skin);

    var shell = document.createElement("div");
    shell.className = "rukn-hs rukn-hs-" + cfg.skin + " rukn-hs-mode-" + cfg.mode;
    track.parentNode.insertBefore(shell, track);

    var clip = document.createElement("div");
    clip.className = "rukn-hs-clip";
    var view = document.createElement("div");
    view.className = "rukn-hs-view rukn-hs-view-" + cfg.skin;
    shell.appendChild(clip);
    clip.appendChild(view);
    view.appendChild(track);

    var nav = document.createElement("div");
    nav.className = "rukn-hs-nav rukn-hs-nav-" + cfg.skin;
    var prev = document.createElement("button");
    var next = document.createElement("button");
    prev.type = "button";
    next.type = "button";
    prev.className = "rukn-hs-btn rukn-hs-prev";
    next.className = "rukn-hs-btn rukn-hs-next";
    var en = isEnglish();
    prev.setAttribute("aria-label", en ? "Previous" : "السابق");
    next.setAttribute("aria-label", en ? "Next" : "التالي");
    prev.innerHTML = '<i class="fas fa-chevron-' + (isRtl() ? "right" : "left") + '" aria-hidden="true"></i>';
    next.innerHTML = '<i class="fas fa-chevron-' + (isRtl() ? "left" : "right") + '" aria-hidden="true"></i>';

    var dots = document.createElement("div");
    dots.className = "rukn-hs-dots rukn-hs-dots-" + cfg.skin;
    var meter = document.createElement("div");
    meter.className = "rukn-hs-meter";
    meter.setAttribute("aria-hidden", "true");
    var meterFill = document.createElement("span");
    meter.appendChild(meterFill);
    var count = document.createElement("div");
    count.className = "rukn-hs-count";
    count.setAttribute("aria-hidden", "true");

    var useCount = cfg.skin === "blog" || cfg.skin === "results" || cfg.skin === "cities" || cfg.skin === "cases";
    var useMeter = cfg.skin === "hub" || cfg.skin === "stats";
    nav.appendChild(prev);
    if (useCount) nav.appendChild(count);
    else if (useMeter) nav.appendChild(meter);
    else nav.appendChild(dots);
    nav.appendChild(next);
    shell.appendChild(nav);

    var idx = 0;
    var timer = null;
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var wrap = cards.length >= 3;

    function paintDots() {
      if (!dots.parentNode) return;
      var n = visibleCards(track).length;
      if (dots.children.length !== n) {
        dots.innerHTML = "";
        for (var i = 0; i < n; i++) {
          var dot = document.createElement("button");
          dot.type = "button";
          dot.className = "rukn-hs-dot";
          dot.setAttribute("aria-label", String(i + 1));
          dot.addEventListener("click", (function (go) {
            return function () { idx = go; layout(); start(); };
          })(i));
          dots.appendChild(dot);
        }
      }
      Array.prototype.forEach.call(dots.children, function (dot, i) {
        dot.classList.toggle("is-on", i === idx);
      });
    }

    function metrics(viewW) {
      var mobile = window.innerWidth <= 640;
      var compact = window.innerWidth <= 1024;
      var width = Math.round(viewW * 0.34);
      var reach = 1;
      if (cfg.mode === "stack") reach = 2;
      if (cfg.mode === "arch") reach = compact || viewW < 980 ? 1 : 2;
      if (!wrap) reach = 1;
      return { width: width, reach: reach, mobile: mobile, compact: compact };
    }

    function edgePeek(viewW, peek, prefer) {
      var wide = viewW >= 700;
      var gap = wide ? 16 : 8;
      var visible = Math.max(peek || 0, wide ? 120 : 52);
      var active;
      if (wide) {
        active = Math.round(viewW * 0.5);
        var room = viewW - (visible + gap) * 2;
        if (active > room) active = room;
        if (active < 260) active = Math.max(240, Math.min(active, viewW - (80 + gap) * 2));
      } else {
        active = prefer || Math.round(viewW * 0.66);
        var maxActive = viewW - (visible + gap) * 2;
        if (active > maxActive) active = maxActive;
        var minActive = Math.min(maxActive, 220);
        if (active < minActive) active = minActive;
      }
      var side = Math.max(wide ? 180 : 132, Math.round(viewW * (wide ? 0.26 : 0.42)));
      var shift = Math.round(active / 2 + gap + side / 2);
      var maxShift = Math.round(viewW / 2 - visible + side / 2);
      if (shift > maxShift) shift = maxShift;
      return { active: active, side: side, shift: shift };
    }

    function fitPair(viewW, activeW, sideW, gap) {
      var edge = 14;
      var room = Math.max(280, viewW - edge * 2);
      var guard = 0;
      while (activeW + sideW + gap > room && guard < 60) {
        if (sideW > 200) sideW -= 6;
        else if (activeW > 250) activeW -= 6;
        else if (sideW > 160) sideW -= 4;
        else break;
        guard++;
      }
      var shift = Math.round(activeW / 2 + sideW / 2 + gap);
      var limit = Math.round(viewW / 2 - sideW / 2 - edge);
      guard = 0;
      while (shift > limit && sideW > 150 && guard < 40) {
        sideW -= 6;
        shift = Math.round(activeW / 2 + sideW / 2 + gap);
        limit = Math.round(viewW / 2 - sideW / 2 - edge);
        guard++;
      }
      return { active: activeW, side: sideW, shift: shift };
    }

    function fitSym(viewW, active, near, far, gap) {
      var edge = 16;
      var room = Math.max(260, viewW - edge * 2);
      function total() {
        return active + near * 2 + (far ? far * 2 : 0) + gap * (far ? 4 : 2);
      }
      var guard = 0;
      while (total() > room && guard < 80) {
        if (far && far > 128) far -= 4;
        else if (near > 148) near -= 4;
        else if (active > 210) active -= 4;
        else if (far) far = 0;
        else break;
        guard++;
      }
      var shiftNear = Math.round(active / 2 + gap + near / 2);
      var shiftFar = far ? Math.round(shiftNear + near / 2 + gap + far / 2) : 0;
      return { active: active, near: near, far: far, shiftNear: shiftNear, shiftFar: shiftFar };
    }

    function pairLayout(viewW, rtl) {
      var edge = 18;
      var gap = 20;
      var room = Math.max(280, viewW - edge * 2);
      var active = Math.min(620, Math.round(room * 0.58));
      var side = room - active - gap;
      if (side > 400) {
        side = 400;
        active = Math.min(640, room - side - gap);
      }
      if (side < 250) {
        side = Math.max(210, Math.round(room * 0.4));
        active = Math.max(220, room - side - gap);
      }
      var total = active + gap + side;
      var activeX;
      var sideX;
      if (rtl) {
        activeX = Math.round(total / 2 - active / 2);
        sideX = Math.round(-total / 2 + side / 2);
      } else {
        activeX = Math.round(-total / 2 + active / 2);
        sideX = Math.round(total / 2 - side / 2);
      }
      return { active: active, side: side, activeX: activeX, sideX: sideX };
    }

    function place(card, d, spec, viewW) {
      var rtl = isRtl();
      var dir = rtl ? -1 : 1;
      var side = d === 0 ? 0 : (d > 0 ? dir : -dir);
      var ad = Math.abs(d);
      var x = 0;
      var y = 0;
      var scale = 1;
      var rotY = 0;
      var rotZ = 0;
      var z = d === 0 ? 60 : -ad * 28;
      var op = ad > spec.reach ? 0 : 1;
      var width = spec.width;

      if (cfg.mode === "cover") {
        if (spec.compact) {
          var cover = edgePeek(viewW, 64);
          width = d === 0 ? cover.active : cover.side;
          x = d === 0 ? 0 : side * cover.shift;
          rotY = 0;
          scale = d === 0 ? 1 : 0.98;
          y = ad ? 10 : 0;
        } else {
          var coverRow = fitSym(viewW, Math.min(440, Math.round(viewW * 0.34)), Math.min(260, Math.round(viewW * 0.2)), 0, 22);
          width = d === 0 ? coverRow.active : coverRow.near;
          x = side * (d === 0 ? 0 : coverRow.shiftNear);
          rotY = side * -18;
          scale = d === 0 ? 1.02 : 0.94;
          y = d === 0 ? -6 : 12;
        }
      } else if (cfg.mode === "fan") {
        if (spec.compact) {
          var fan = edgePeek(viewW, 54);
          width = d === 0 ? fan.active : fan.side;
          x = d === 0 ? 0 : side * fan.shift;
          rotZ = side * 4;
          scale = d === 0 ? 1 : 0.98;
          y = ad ? 12 : 0;
        } else {
          var fanRow = fitSym(viewW, Math.min(320, Math.round(viewW * 0.26)), Math.min(260, Math.round(viewW * 0.2)), 0, 48);
          width = d === 0 ? fanRow.active : fanRow.near;
          x = side * (d === 0 ? 0 : fanRow.shiftNear);
          rotZ = side * 8;
          scale = d === 0 ? 1.03 : 0.94;
          y = ad ? 22 : -6;
        }
      } else if (cfg.mode === "deck") {
        if (spec.compact) {
          var deck = edgePeek(viewW, 58);
          width = d === 0 ? deck.active : deck.side;
          x = d === 0 ? 0 : side * deck.shift;
          rotZ = side * 3;
          scale = d === 0 ? 1 : 0.98;
          y = d === 0 ? 0 : 10;
        } else {
          var deckRow = fitSym(viewW, Math.min(292, Math.round(viewW * 0.23)), Math.min(220, Math.round(viewW * 0.17)), 0, 36);
          width = d === 0 ? deckRow.active : deckRow.near;
          x = side * (d === 0 ? 0 : deckRow.shiftNear);
          rotZ = side * 8;
          scale = d === 0 ? 1.04 : 0.9;
          y = d === 0 ? -10 : 20;
        }
      } else if (cfg.mode === "stack") {
        var stackDir = rtl ? -1 : 1;
        var spread = spec.mobile ? 22 : 48;
        var depth = d < 0 && !wrap ? -d : d;
        width = spec.mobile ? Math.round(viewW * 0.82) : Math.min(440, Math.round(viewW * 0.72));
        var stackMax = Math.max(220, viewW - 36 - spread * 2);
        if (width > stackMax) width = stackMax;
        ad = Math.abs(depth);
        x = stackDir * (ad * spread);
        y = ad * (spec.mobile ? 16 : 28);
        rotZ = stackDir * ad * -9;
        scale = 1 - ad * 0.035;
        op = (wrap && d < 0) || ad > spec.reach ? 0 : 1;
      } else if (cfg.mode === "shelf") {
        if (spec.compact) {
          var shelf = edgePeek(viewW, 54);
          width = d === 0 ? shelf.active : shelf.side;
          x = d === 0 ? 0 : side * shelf.shift;
          scale = d === 0 ? 1 : 0.98;
          y = d === 0 ? -4 : 14;
        } else {
          var shelfRow = fitSym(viewW, Math.min(380, Math.round(viewW * 0.3)), Math.min(270, Math.round(viewW * 0.21)), 0, 24);
          width = d === 0 ? shelfRow.active : shelfRow.near;
          x = side * (d === 0 ? 0 : shelfRow.shiftNear);
          scale = d === 0 ? 1.02 : 0.92;
          y = d === 0 ? -8 : 10;
        }
      } else if (cfg.mode === "band") {
        if (spec.compact) {
          var band = edgePeek(viewW, 68);
          width = d === 0 ? band.active : band.side;
          x = d === 0 ? 0 : side * band.shift;
          rotY = 0;
          scale = d === 0 ? 1 : 0.98;
          y = d === 0 ? 0 : 8;
        } else {
          var bandRow = fitSym(viewW, Math.min(300, Math.round(viewW * 0.24)), Math.min(220, Math.round(viewW * 0.17)), 0, 18);
          width = d === 0 ? bandRow.active : bandRow.near;
          x = side * (d === 0 ? 0 : bandRow.shiftNear);
          rotY = side * -36;
          rotZ = side * 4;
          scale = d === 0 ? 1.06 : 0.9;
          y = d === 0 ? -10 : 16;
        }
      } else if (cfg.mode === "peek") {
        if (spec.compact) {
          var peek = edgePeek(viewW, 54);
          width = d === 0 ? peek.active : peek.side;
          x = d === 0 ? 0 : side * peek.shift;
          scale = d === 0 ? 1 : 0.98;
          y = ad ? 8 : 0;
          rotZ = 0;
        } else {
          var hubRow = fitSym(viewW, Math.min(400, Math.round(viewW * 0.32)), Math.min(310, Math.round(viewW * 0.24)), 0, 18);
          width = d === 0 ? hubRow.active : hubRow.near;
          x = side * (d === 0 ? 0 : hubRow.shiftNear);
          rotZ = side * 5;
          scale = d === 0 ? 1.02 : 0.96;
          y = d === 0 ? -8 : 14;
        }
      } else if (cfg.mode === "cinema") {
        if (spec.compact) {
          var cine = edgePeek(viewW, 46, Math.round(viewW * 0.74));
          width = d === 0 ? cine.active : cine.side;
          x = d === 0 ? 0 : side * cine.shift;
          rotY = 0;
          scale = d === 0 ? 1 : 0.98;
          y = ad ? 8 : 0;
        } else {
          var cineRow = fitSym(viewW, Math.min(620, Math.round(viewW * 0.48)), Math.min(300, Math.round(viewW * 0.24)), 0, 16);
          width = d === 0 ? cineRow.active : cineRow.near;
          x = side * (d === 0 ? 0 : cineRow.shiftNear);
          rotY = side * -16;
          scale = d === 0 ? 1.02 : 0.92;
          y = ad ? 10 : -4;
        }
      } else if (cfg.mode === "story") {
        if (spec.compact) {
          var story = edgePeek(viewW, 34, Math.round(viewW * 0.84));
          width = d === 0 ? story.active : story.side;
          x = d === 0 ? 0 : side * story.shift;
          scale = d === 0 ? 1 : 0.98;
          y = ad ? 8 : 0;
        } else {
          var storyPair = pairLayout(viewW, rtl);
          width = d === 0 ? storyPair.active : storyPair.side;
          x = d === 0 ? storyPair.activeX : storyPair.sideX;
          rotY = 0;
          scale = d === 0 ? 1 : 0.98;
          y = d === 0 ? -2 : 10;
          if (ad > 1) op = 0;
        }
      } else if (cfg.mode === "compare") {
        if (spec.compact) {
          var cmp = edgePeek(viewW, 36, Math.round(viewW * 0.82));
          width = d === 0 ? cmp.active : cmp.side;
          x = d === 0 ? 0 : side * cmp.shift;
          scale = d === 0 ? 1 : 0.98;
          y = ad ? 8 : 0;
        } else {
          var cmpRow = fitSym(viewW, Math.min(640, Math.round(viewW * 0.5)), Math.min(280, Math.round(viewW * 0.22)), 0, 20);
          width = d === 0 ? cmpRow.active : cmpRow.near;
          x = side * (d === 0 ? 0 : cmpRow.shiftNear);
          scale = d === 0 ? 1.02 : 0.9;
          y = d === 0 ? -4 : 18;
          if (ad > 1) op = 0;
        }
      } else if (cfg.mode === "gallery") {
        if (spec.compact) {
          var gallery = edgePeek(viewW, 54);
          width = d === 0 ? gallery.active : gallery.side;
          x = d === 0 ? 0 : side * gallery.shift;
          rotY = 0;
          scale = d === 0 ? 1 : 0.98;
          y = ad ? 8 : 0;
        } else {
          var galleryRow = fitSym(viewW, Math.round(viewW * 0.42), Math.round(viewW * 0.24), 0, 18);
          width = d === 0 ? galleryRow.active : galleryRow.near;
          x = side * (d === 0 ? 0 : galleryRow.shiftNear);
          rotY = side * -18;
          scale = d === 0 ? 1.02 : 0.92;
          y = ad ? 14 : -6;
        }
      } else if (cfg.mode === "arch") {
        if (spec.compact || viewW < 980) {
          var arch = edgePeek(viewW, 48, Math.min(286, Math.round(viewW * 0.74)));
          width = d === 0 ? arch.active : arch.side;
          x = d === 0 ? 0 : side * arch.shift;
          scale = d === 0 ? 1 : 0.98;
          y = d === 0 ? -4 : 12;
          op = ad > 1 ? 0 : 1;
        } else {
          var archRow = fitSym(
            viewW,
            Math.min(300, Math.round(viewW * 0.22)),
            Math.min(220, Math.round(viewW * 0.17)),
            spec.reach > 1 ? 210 : 0,
            14
          );
          if (archRow.far && archRow.far < 196) {
            archRow = fitSym(viewW, Math.min(300, Math.round(viewW * 0.22)), Math.min(220, Math.round(viewW * 0.17)), 0, 14);
          }
          width = ad === 0 ? archRow.active : ad === 1 ? archRow.near : archRow.far || archRow.near;
          x = side * (ad === 0 ? 0 : ad === 1 ? archRow.shiftNear : archRow.shiftFar);
          scale = ad === 0 ? 1.03 : ad === 1 ? 0.96 : 0.9;
          y = ad === 0 ? -12 : ad === 1 ? 12 : 28;
          op = ad > spec.reach || (ad === 2 && !archRow.far) ? 0 : 1;
        }
      }

      if (d === 0 && cfg.mode === "story" && !spec.compact) {
        var pair = pairLayout(viewW, rtl);
        x = pair.activeX;
        width = pair.active;
      }
      if (d === 0 && cfg.mode !== "stack") {
        var half = Math.round(width * scale / 2) + 10;
        var limit = Math.max(0, Math.round(viewW / 2 - half));
        if (x > limit) x = limit;
        if (x < -limit) x = -limit;
      }
      if (!spec.compact && cfg.mode !== "stack" && ad > 0 && op > 0) {
        var sideHalf = Math.round(width / 2) + 8;
        var sideLimit = Math.round(viewW / 2 - sideHalf);
        if (x > sideLimit) x = sideLimit;
        if (x < -sideLimit) x = -sideLimit;
      }
      card.style.width = width + "px";
      card.style.maxWidth = width + "px";
      card.style.transform = "translateX(calc(-50% + " + x + "px)) translateY(" + y + "px) rotateY(" + rotY + "deg) rotateZ(" + rotZ + "deg) scale(" + scale + ")";
      card.style.opacity = String(op);
      card.style.zIndex = String(40 - ad);
      card.style.pointerEvents = ad > spec.reach || op === 0 ? "none" : "auto";
      card.classList.toggle("is-hs-on", d === 0);
      card.setAttribute("data-hs-depth", String(Math.min(cfg.mode === "stack" ? Math.abs(d < 0 && !wrap ? -d : d) : ad, 3)));
      card.setAttribute("data-hs-side", String(d === 0 ? 0 : side < 0 ? -1 : 1));
      card.classList.toggle("open", cfg.skin === "cities" && ad === 0);
      card.setAttribute("aria-hidden", ad > spec.reach || op === 0 ? "true" : "false");
    }

    function layout() {
      cards = visibleCards(track);
      if (!cards.length) return;
      wrap = cards.length >= 3;
      if (idx > cards.length - 1) idx = cards.length - 1;
      if (idx < 0) idx = 0;
      var viewW = view.clientWidth || shell.clientWidth || 320;
      var spec = metrics(viewW);
      shell.classList.toggle("rukn-hs-compact", !!spec.compact);
      var tall = 0;
      var activeH = 0;
      var extra = 36;
      if (cfg.mode === "stack") extra = spec.compact ? 64 : 92;
      else if (cfg.mode === "arch") extra = spec.compact ? 52 : 78;
      else if (cfg.mode === "cover") extra = spec.compact ? 48 : 64;
      else if (cfg.mode === "cinema") extra = spec.compact ? 78 : 96;
      else if (cfg.mode === "shelf") extra = spec.compact ? 78 : 98;
      else if (cfg.mode === "fan") extra = spec.compact ? 64 : 98;
      else if (cfg.mode === "deck" || cfg.mode === "band" || cfg.mode === "peek" || cfg.mode === "story" || cfg.mode === "compare") extra = spec.compact ? 56 : 84;
      cards.forEach(function (card, i) {
        var d = signedDist(i, idx, cards.length, wrap);
        card.style.position = "absolute";
        card.style.left = "50%";
        card.style.top = (cfg.mode === "stack" ? 8 : cfg.mode === "arch" ? 22 : cfg.mode === "shelf" ? 42 : 20) + "px";
        card.style.margin = "0";
        card.style.flex = "none";
        place(card, d, spec, viewW);
        if (d === 0) activeH = card.offsetHeight;
        if (cfg.mode === "stack") {
          if (!(wrap && d < 0) && Math.abs(d) <= spec.reach) tall = Math.max(tall, card.offsetHeight + Math.abs(d) * 28);
        } else if (Math.abs(d) <= spec.reach) {
          tall = Math.max(tall, card.offsetHeight);
        }
      });
      if (spec.compact && cfg.mode !== "stack" && activeH) tall = activeH;
      view.style.height = (tall ? tall + extra + 24 : 280) + "px";
      nav.hidden = cards.length < 2;
      paintDots();
      if (count.parentNode) {
        var cur = String(idx + 1);
        var all = String(cards.length);
        if (cur.length < 2) cur = "0" + cur;
        if (all.length < 2) all = "0" + all;
        count.textContent = cur + " / " + all;
      }
      if (meter.parentNode) meterFill.style.width = ((idx + 1) / cards.length) * 100 + "%";
      shell.classList.add("is-ready");
    }

    function move(dir) {
      var n = visibleCards(track).length;
      if (!n) return;
      idx = (idx + dir + n) % n;
      layout();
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

    track.addEventListener("click", function (e) {
      var card = e.target.closest && e.target.closest(".rukn-hs-track > *");
      if (!card || !track.contains(card)) return;
      var now = visibleCards(track);
      var at = now.indexOf(card);
      if (at < 0 || at === idx) return;
      if (e.target.closest("a")) return;
      idx = at;
      layout();
      start();
    });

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

    var resizeTimer = null;
    window.addEventListener("resize", function () {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(layout, 80);
    });
    if (cfg.skin === "works") {
      var filters = document.querySelector("[data-proj-filters]");
      if (filters) {
        filters.addEventListener("click", function () {
          idx = 0;
          setTimeout(layout, 0);
        });
      }
    }
    if (cfg.skin === "cities") window.setTimeout(layout, 480);
    layout();
    start();
    window.setTimeout(layout, 400);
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
    if (!/^\/bh(?:\/|$)/.test(location.pathname || "")) return;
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
