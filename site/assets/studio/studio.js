/* CTRL Solutions — studio reels wall: filters, muted previews, player */
(function () {
  "use strict";
  var root = document.getElementById("studio");
  if (!root) return;
  var isAr = document.documentElement.lang === "ar";
  var T = isAr
    ? { ig: "شوف على إنستجرام", fb: "شوف على فيسبوك", all: "اعرض كل الريلز", play: "تشغيل" }
    : { ig: "Watch on Instagram", fb: "Watch on Facebook", all: "Show all reels", play: "Play" };
  var grid = root.querySelector(".st-grid");
  var items = [].slice.call(grid.querySelectorAll("li"));
  var chips = [].slice.call(root.querySelectorAll(".st-chip"));
  var moreBtn = root.querySelector(".st-more");
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var saveData = navigator.connection && navigator.connection.saveData;
  var small = window.matchMedia && window.matchMedia("(max-width: 640px)");
  var filter = "all", expanded = false;

  function track(name, label) {
    try { if (typeof window.gtag === "function") window.gtag("event", name, { label: label }); } catch (e) {}
  }

  /* filters + show more */
  function limit() {
    var cols = 0;
    try { cols = getComputedStyle(grid).gridTemplateColumns.split(" ").filter(Boolean).length; } catch (e) {}
    if (!cols) return parseInt(root.getAttribute("data-limit"), 10) || 12;
    return cols * (cols <= 2 ? 3 : 2);
  }
  function apply() {
    var n = 0, cap = filter === "all" && !expanded ? limit() : 1e9, total = 0;
    items.forEach(function (li) {
      var ok = filter === "all" || li.getAttribute("data-cat") === filter;
      if (ok) total++;
      var show = ok && n < cap;
      if (show) n++;
      li.hidden = !show;
    });
    if (moreBtn) moreBtn.hidden = !(filter === "all" && !expanded && total > cap);
    observeAll();
  }
  chips.forEach(function (c) {
    c.addEventListener("click", function () {
      filter = c.getAttribute("data-f");
      chips.forEach(function (x) { x.setAttribute("aria-pressed", x === c ? "true" : "false"); });
      apply();
      track("filter_reels", filter);
    });
  });
  if (moreBtn) moreBtn.addEventListener("click", function () {
    expanded = true; apply();
    var first = items.filter(function (li) { return !li.hidden; })[limit()];
    if (first) first.querySelector(".st-card").focus({ preventScroll: true });
    track("show_all_reels", "studio");
  });
  var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(function () { if (!expanded) apply(); }, 200); });

  /* muted previews: play the cards that are on screen, at most 4 at a time */
  var playing = [];
  function startPreview(card) {
    var v = card.querySelector("video");
    if (!v) return;
    if (!v.getAttribute("src")) v.setAttribute("src", card.getAttribute("data-prev"));
    var p = v.play();
    card.classList.add("is-playing");
    if (p && p.catch) p.catch(function () { card.classList.remove("is-playing"); });
    if (playing.indexOf(card) < 0) playing.push(card);
    while (playing.length > 4) stopPreview(playing[0]);
  }
  function stopPreview(card) {
    var v = card.querySelector("video");
    if (v) v.pause();
    card.classList.remove("is-playing");
    var i = playing.indexOf(card);
    if (i > -1) playing.splice(i, 1);
  }
  var io = null;
  if (!reduce && !saveData && "IntersectionObserver" in window) {
    io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && en.intersectionRatio >= 0.6) startPreview(en.target);
        else stopPreview(en.target);
      });
    }, { threshold: [0, 0.6] });
  }
  function observeAll() {
    if (!io) return;
    items.forEach(function (li) {
      var card = li.querySelector(".st-card[data-prev]");
      if (!card) return;
      io.unobserve(card);
      if (!li.hidden) io.observe(card); else stopPreview(card);
    });
  }
  if (!reduce && !saveData) {
    grid.addEventListener("pointerenter", function (e) {
      var card = e.target.closest && e.target.closest(".st-card[data-prev]");
      if (card && e.pointerType === "mouse") startPreview(card);
    }, true);
  }

  /* player */
  var dlg = document.getElementById("vbox");
  var stage = dlg && dlg.querySelector(".vbox-stage");
  var capB = dlg && dlg.querySelector(".vbox-cap b");
  var capS = dlg && dlg.querySelector(".vbox-cap span");
  var link = dlg && dlg.querySelector(".vbox-link");
  var current = -1;
  function visibleCards() {
    return items.filter(function (li) { return !li.hidden; }).map(function (li) { return li.querySelector(".st-card"); });
  }
  function render(card) {
    var kind = card.getAttribute("data-kind"), src = card.getAttribute("data-src");
    stage.innerHTML = "";
    stage.classList.toggle("is-embed", kind !== "video");
    if (kind === "video") {
      var v = document.createElement("video");
      v.src = src; v.controls = true; v.autoplay = true; v.playsInline = true;
      v.setAttribute("playsinline", ""); v.setAttribute("controlsList", "nodownload");
      v.poster = card.querySelector("img").getAttribute("src");
      v.addEventListener("contextmenu", function (e) { e.preventDefault(); });
      stage.appendChild(v);
      var p = v.play(); if (p && p.catch) p.catch(function () {});
    } else {
      var f = document.createElement("iframe");
      f.title = card.getAttribute("data-name");
      f.allow = "autoplay; clipboard-write; encrypted-media; picture-in-picture; web-share";
      f.setAttribute("allowfullscreen", "");
      f.setAttribute("scrolling", "no");
      f.src = kind === "ig"
        ? "https://www.instagram.com/reel/" + src + "/embed/"
        : "https://www.facebook.com/plugins/video.php?href=" + encodeURIComponent("https://www.facebook.com/reel/" + src + "/") + "&show_text=false&width=360&height=640&t=0";
      stage.appendChild(f);
    }
    capB.textContent = card.getAttribute("data-name");
    var views = card.getAttribute("data-views");
    capS.textContent = card.getAttribute("data-label") + (views ? (isAr ? "، " : ", ") + views : "");
    var href = card.getAttribute("data-link");
    if (href) {
      link.hidden = false; link.href = href;
      link.textContent = /facebook\.com/.test(href) ? T.fb : T.ig;
    } else link.hidden = true;
  }
  function open(card) {
    if (!dlg || typeof dlg.showModal !== "function") {
      var href = card.getAttribute("data-link") || card.getAttribute("data-src");
      if (href) window.open(href, "_blank", "noopener");
      return;
    }
    playing.slice().forEach(stopPreview);
    var list = visibleCards();
    current = list.indexOf(card);
    render(card);
    if (!dlg.open) dlg.showModal();
    track("play_reel", card.getAttribute("data-slug"));
  }
  function step(d) {
    var list = visibleCards();
    if (!list.length) return;
    current = (current + d + list.length) % list.length;
    render(list[current]);
    track("play_reel", list[current].getAttribute("data-slug"));
  }
  grid.addEventListener("click", function (e) {
    var card = e.target.closest(".st-card");
    if (card) open(card);
  });
  if (dlg) {
    dlg.querySelector(".vbox-x").addEventListener("click", function () { dlg.close(); });
    dlg.querySelector(".vbox-prev").addEventListener("click", function () { step(-1); });
    dlg.querySelector(".vbox-next").addEventListener("click", function () { step(1); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") step(isAr ? -1 : 1);
      if (e.key === "ArrowLeft") step(isAr ? 1 : -1);
    });
    dlg.addEventListener("close", function () {
      stage.innerHTML = "";
      var list = visibleCards();
      if (list[current]) list[current].focus({ preventScroll: true });
      observeAll();
    });
  }

  apply();
  window.addEventListener("load", function () { if (!expanded) apply(); });
})();
