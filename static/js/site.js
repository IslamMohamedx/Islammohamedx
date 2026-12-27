/* كورس الميديا باينج — mediabuying.ctrlsolutions-eg.com */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  function track(name, params, fbName) {
    try { if (typeof gtag === "function") gtag("event", name, params || {}); } catch (e) {}
    try {
      if (typeof fbq === "function") {
        if (fbName) fbq("track", fbName, params || {});
        else fbq("trackCustom", name, params || {});
      }
    } catch (e) {}
  }
  var digits = function (s) { return String(s).replace(/[٠-٩]/g, function (d) { return "٠١٢٣٤٥٦٧٨٩".indexOf(d); }); };

  /* WhatsApp clicks */
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-wa]");
    if (a && a.tagName === "A") track("whatsapp_click", { placement: a.getAttribute("data-wa"), page_path: location.pathname }, "Contact");
  });

  /* drawer */
  var drawer = $("#drawer"), opener = $("[data-drawer-open]");
  function setDrawer(open) {
    if (!drawer) return;
    drawer.classList.toggle("open", open);
    drawer.setAttribute("aria-hidden", open ? "false" : "true");
    if (opener) opener.setAttribute("aria-expanded", open ? "true" : "false");
    document.body.style.overflow = open ? "hidden" : "";
    if (open) { var cur = $("[aria-current]", drawer); if (cur) cur.scrollIntoView({ block: "center" }); }
  }
  if (opener) opener.addEventListener("click", function () { setDrawer(true); });
  $$("[data-drawer-close]").forEach(function (b) { b.addEventListener("click", function () { setDrawer(false); }); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") { setDrawer(false); closeLb(); } });

  /* lightbox */
  var lb = $("#lb"), lbImg = lb && $("img", lb);
  function closeLb() { if (lb && !lb.hidden) { lb.hidden = true; lb.classList.remove("open"); document.body.style.overflow = ""; } }
  $$("[data-lb]").forEach(function (a) {
    a.addEventListener("click", function (e) {
      if (!lb) return;
      e.preventDefault();
      var img = $("img", a);
      lbImg.src = a.getAttribute("href");
      lbImg.alt = img ? img.alt : "";
      lb.hidden = false; lb.classList.add("open"); document.body.style.overflow = "hidden";
    });
  });
  if (lb) lb.addEventListener("click", closeLb);

  /* progress: lessons done */
  var DONE_KEY = "mb:done", QUIZ_KEY = "mb:quiz";
  var done = store.get(DONE_KEY, {});
  function paintDone() {
    $$("a[data-lid]").forEach(function (a) { a.classList.toggle("done", !!done[a.getAttribute("data-lid")]); });
    $$("[data-module-card]").forEach(function (card) {
      var key = card.getAttribute("data-module-card");
      var all = $$('.cmap a[data-lid^="' + key + '/"]').length || 1;
      var n = Object.keys(done).filter(function (k) { return k.indexOf(key + "/") === 0; }).length;
      var bar = $(".bar span", card); if (bar) bar.style.width = Math.min(100, Math.round(n / all * 100)) + "%";
    });
  }
  paintDone();
  var lid = document.body.getAttribute("data-lesson");
  var markBtn = $("[data-done]");
  if (markBtn) {
    var sync = function () {
      var on = !!done[lid];
      markBtn.setAttribute("aria-pressed", on ? "true" : "false");
      markBtn.textContent = on ? "خلّصته ✓" : "خلّصت الدرس ده";
    };
    sync();
    markBtn.addEventListener("click", function () {
      if (done[lid]) delete done[lid];
      else { done[lid] = new Date().toISOString().slice(0, 10); track("lesson_complete", { lesson: lid }); }
      store.set(DONE_KEY, done); sync(); paintDone();
    });
  }

  /* reading progress + toc highlight */
  var prog = $(".prog span"), article = $(".prose");
  if (prog && article) {
    var onScroll = function () {
      var r = article.getBoundingClientRect(), h = article.offsetHeight - window.innerHeight * 0.6;
      var p = Math.max(0, Math.min(1, -r.top / Math.max(1, h)));
      prog.style.width = (p * 100).toFixed(1) + "%";
      if (p > 0.92 && lid && !done[lid] && !markBtn.dataset.nudged) { markBtn.dataset.nudged = "1"; }
    };
    window.addEventListener("scroll", onScroll, { passive: true }); onScroll();
  }
  var tocLinks = $$(".toc a");
  if (tocLinks.length && "IntersectionObserver" in window) {
    var map = {}; tocLinks.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (en.isIntersecting) { tocLinks.forEach(function (a) { a.classList.remove("on"); }); var a = map[en.target.id]; if (a) a.classList.add("on"); }
      });
    }, { rootMargin: "-80px 0px -70% 0px" });
    $$(".prose h2[id]").forEach(function (h) { io.observe(h); });
  }

  /* quizzes */
  $$("[data-quiz]").forEach(function (q) {
    var key = q.getAttribute("data-quiz"), btn = $("[data-check]", q), res = $(".res", q);
    var best = store.get(QUIZ_KEY, {});
    if (best[key] != null) res.textContent = "أحسن نتيجة ليك قبل كده: " + best[key] + " من " + $$("fieldset", q).length;
    btn.addEventListener("click", function () {
      var sets = $$("fieldset", q), score = 0, missing = 0;
      sets.forEach(function (fs) {
        var ans = parseInt($(".ex", fs).getAttribute("data-a"), 10);
        var picked = $("input:checked", fs);
        $$("label", fs).forEach(function (l, i) { l.classList.remove("right", "wrong"); if (i === ans) l.classList.add("right"); });
        if (!picked) { missing++; return; }
        if (parseInt(picked.value, 10) === ans) score++;
        else picked.closest("label").classList.add("wrong");
      });
      q.classList.add("checked");
      var total = sets.length, pass = score >= Math.ceil(total * 0.8);
      res.textContent = "نتيجتك: " + score + " من " + total + (missing ? " (فيه " + missing + " من غير إجابة)" : "") + (pass ? ". عدّيت الجزء ده ✓" : ". راجع الإجابات اللي باللون الأحمر وجرّب تاني.");
      best = store.get(QUIZ_KEY, {});
      if (best[key] == null || score > best[key]) { best[key] = score; store.set(QUIZ_KEY, best); }
      track("quiz_complete", { module: key, score: score, total: total });
    });
  });

  /* number helpers */
  function num(box, k) { var el = $('[data-in="' + k + '"]', box); var v = parseFloat(digits(el.value)); return isFinite(v) ? v : 0; }
  function out(box, k, v) { var el = $('[data-out="' + k + '"]', box); if (el) el.textContent = v; return el; }
  var egp = function (v) { return isFinite(v) && v > 0 ? v.toLocaleString("en-US", { maximumFractionDigits: v < 10 ? 2 : 0 }) + " EGP" : "-"; };
  var pct = function (v) { return isFinite(v) && v >= 0 ? v.toFixed(2) + "%" : "-"; };

  /* tool: ads calculator */
  $$('[data-tool="ads"]').forEach(function (box) {
    var calc = function () {
      var s = num(box, "spend"), imp = num(box, "imp"), reach = num(box, "reach"), cl = num(box, "clicks"), r = num(box, "res"), rev = num(box, "rev");
      out(box, "cpm", imp ? egp(s / imp * 1000) : "-");
      out(box, "ctr", imp ? pct(cl / imp * 100) : "-");
      out(box, "cpc", cl ? egp(s / cl) : "-");
      out(box, "cvr", cl ? pct(r / cl * 100) : "-");
      out(box, "cpa", r ? egp(s / r) : "-");
      out(box, "roas", s && rev ? (rev / s).toFixed(2) + "X" : "-");
      out(box, "freq", reach ? (imp / reach).toFixed(2) : "-");
    };
    box.addEventListener("input", calc); calc();
  });

  /* tool: break-even (COD) */
  $$('[data-tool="be"]').forEach(function (box) {
    var calc = function () {
      var price = num(box, "price"), cost = num(box, "cost"), ship = num(box, "ship"), other = num(box, "other");
      var conf = Math.min(100, num(box, "conf")) / 100, deliv = Math.min(100, num(box, "deliv")) / 100, ret = num(box, "ret");
      var unit = price - cost - ship - other;
      var delivered = 100 * conf * deliv, returned = 100 * conf * (1 - deliv);
      var profit100 = delivered * unit - returned * (ship + other + ret); /* a returned order still paid shipping out + handling, plus the return fee */
      var maxcpa = profit100 / 100;
      out(box, "unit", egp(unit));
      out(box, "netrate", pct(conf * deliv * 100));
      var el = out(box, "maxcpa", maxcpa > 0 ? egp(maxcpa) : "خسارة حتى من غير إعلان");
      el.parentNode.className = "out " + (maxcpa > 0 ? "good" : "bad");
      out(box, "maxcpd", maxcpa > 0 && delivered ? egp(profit100 / delivered) : "-");
      var revPerOrder = price; /* value Meta sees per registered order */
      out(box, "beroas", maxcpa > 0 ? (revPerOrder / maxcpa).toFixed(2) + "X" : "-");
    };
    box.addEventListener("input", calc); calc();
  });

  /* tool: UTM builder */
  $$('[data-tool="utm"]').forEach(function (box) {
    var o = $('[data-out="link"]', box), note = $("[data-utm-note]", box);
    var val = function (k) { return ($('[data-in="' + k + '"]', box).value || "").trim(); };
    var clean = function (s) { return s.toLowerCase().replace(/\s+/g, "_"); };
    var calc = function () {
      var u = val("url"), warn = [];
      if (!u) { o.textContent = "-"; return; }
      if (!/^https?:\/\//i.test(u)) u = "https://" + u;
      var url;
      try { url = new URL(u); } catch (e) { o.textContent = "الرابط مش مظبوط"; return; }
      var p = { utm_source: val("src"), utm_medium: val("med"), utm_campaign: val("camp"), utm_content: val("cont"), utm_term: val("term") };
      Object.keys(p).forEach(function (k) {
        if (!p[k]) { url.searchParams.delete(k); return; }
        var c = clean(p[k]); if (c !== p[k]) warn.push(k);
        url.searchParams.set(k, c);
      });
      o.textContent = url.toString();
      note.textContent = warn.length ? "حوّلنا المسافات والحروف الكبيرة في " + warn.join("، ") + " لحروف صغيرة و _ عشان التقارير متتلخبطش." : "";
    };
    box.addEventListener("input", calc); calc();
    var cp = $("[data-copy]", box);
    if (cp) cp.addEventListener("click", function () {
      var t = o.textContent;
      var ok = function () { cp.textContent = "اتنسخ ✓"; setTimeout(function () { cp.textContent = "انسخ الرابط"; }, 1600); };
      if (navigator.clipboard) navigator.clipboard.writeText(t).then(ok, function () {});
      else { var r = document.createRange(); r.selectNodeContents(o); var s = getSelection(); s.removeAllRanges(); s.addRange(r); try { document.execCommand("copy"); ok(); } catch (e) {} }
    });
  });

  /* glossary search */
  var gs = $("[data-gl-search]");
  if (gs) gs.addEventListener("input", function () {
    var q = gs.value.trim().toLowerCase();
    $$("[data-term]").forEach(function (d) { d.hidden = q && d.getAttribute("data-term").indexOf(q) < 0 && d.textContent.toLowerCase().indexOf(q) < 0; });
  });

  /* lead form → WhatsApp */
  $$("[data-lead]").forEach(function (f) {
    var err = $(".lerr", f);
    var fail = function (el, msg) { el.setAttribute("aria-invalid", "true"); err.textContent = msg; err.hidden = false; el.focus(); };
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      $$("[aria-invalid]", f).forEach(function (x) { x.removeAttribute("aria-invalid"); });
      err.hidden = true;
      var lines = [f.getAttribute("data-intro"), ""], els = $$("[data-label]", f), need = "";
      for (var i = 0; i < els.length; i++) {
        var el = els[i], v = el.value.trim(), kind = el.getAttribute("data-kind");
        if (kind === "phone") {
          v = digits(v).replace(/[\s\-()]/g, "");
          if (!/^(\+?20|0020)?0?1[0125]\d{8}$/.test(v)) return fail(el, "اكتب رقم موبايل مصري صحيح، زي 01012345678.");
        } else if (el.required && !v) return fail(el, el.getAttribute("data-err") || "الخانة دي مطلوبة.");
        if (kind === "url" && v && !/^https?:\/\//i.test(v)) v = "https://" + v;
        if (el.tagName === "SELECT") need = v;
        lines.push(el.getAttribute("data-label") + ": " + (v || el.getAttribute("data-empty") || "-"));
      }
      track("generate_lead", { method: "whatsapp_form", need: need, page_path: location.pathname }, "Lead");
      var url = "https://wa.me/" + f.getAttribute("data-wa") + "?text=" + encodeURIComponent(lines.join("\n"));
      var w = window.open(url, "_blank"); if (!w) location.href = url;
    });
  });

  /* certificate */
  var cert = $("[data-cert]");
  if (cert) {
    var canvas = $("#cert"), ctx = canvas.getContext("2d"), nameIn = $("#cert-name"), dl = $("[data-cert-dl]");
    var quiz = store.get(QUIZ_KEY, {}), mods = $$("[data-cert-mod]"), passed = 0;
    mods.forEach(function (li) {
      var k = li.getAttribute("data-cert-mod"), s = quiz[k], st = $(".st", li);
      if (s != null && s >= 4) { passed++; st.textContent = "عدّيت ✓ (" + s + "/5)"; st.style.color = "var(--mint)"; }
      else if (s != null) st.textContent = "حاول تاني (" + s + "/5)";
    });
    var all = passed === mods.length;
    $("[data-cert-summary]").textContent = all ? "عدّيت كل الاختبارات. اكتب اسمك واعمل الشهادة." : "عدّيت " + passed + " من " + mods.length + " اختبارات. الشهادة بتتفتح لما تعدّي الثمانية (من صفحة كل جزء).";
    nameIn.value = store.get("mb:name", "");
    var logo = new Image();
    logo.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(($(".ribbon svg") || {}).outerHTML ? $(".ribbon svg").outerHTML.replace("currentColor", "#ffffff").replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"') : "<svg xmlns='http://www.w3.org/2000/svg'/>");
    var draw = function (preview) {
      var W = canvas.width, H = canvas.height, name = (nameIn.value || "").trim() || "اسمك هنا";
      ctx.save();
      ctx.fillStyle = "#151413"; ctx.fillRect(0, 0, W, H);
      var g = ctx.createRadialGradient(W, 0, 40, W, 0, 900); g.addColorStop(0, "rgba(250,103,95,.35)"); g.addColorStop(1, "rgba(250,103,95,0)");
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
      var g2 = ctx.createRadialGradient(0, H, 40, 0, H, 800); g2.addColorStop(0, "rgba(156,140,255,.25)"); g2.addColorStop(1, "rgba(156,140,255,0)");
      ctx.fillStyle = g2; ctx.fillRect(0, 0, W, H);
      ctx.strokeStyle = "rgba(255,255,255,.14)"; ctx.lineWidth = 3; ctx.strokeRect(46, 46, W - 92, H - 92);
      ctx.direction = "rtl"; ctx.textAlign = "center"; ctx.fillStyle = "#ece9e3";
      ctx.font = "600 34px Plex, sans-serif"; ctx.fillStyle = "#fa675f"; ctx.fillText("شهادة إتمام", W / 2, 200);
      ctx.fillStyle = "#ece9e3"; ctx.font = "700 64px Alex, sans-serif"; ctx.fillText("كورس الميديا باينج", W / 2, 290);
      ctx.font = "400 30px Plex, sans-serif"; ctx.fillStyle = "#cfcac2"; ctx.fillText("بنشهد إن", W / 2, 400);
      ctx.font = "700 86px Alex, sans-serif"; ctx.fillStyle = "#ffffff"; ctx.fillText(name, W / 2, 510, W - 240);
      ctx.fillStyle = "#fa675f"; ctx.fillRect(W / 2 - 160, 545, 320, 5);
      ctx.font = "400 30px Plex, sans-serif"; ctx.fillStyle = "#cfcac2";
      ctx.fillText("خلّص دروس الكورس وعدّى اختبارات الأجزاء الثمانية:", W / 2, 630);
      ctx.fillText("الأساسيات، فيسبوك، إنستجرام، جوجل، يوتيوب، X، لينكد إن، وبعد الإطلاق", W / 2, 680);
      var d = new Date(), months = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"];
      ctx.font = "500 28px Plex, sans-serif"; ctx.fillStyle = "#9f9a92";
      ctx.fillText("بتاريخ " + d.getDate() + " " + months[d.getMonth()] + " " + d.getFullYear() + " · mediabuying.ctrlsolutions-eg.com", W / 2, 780);
      ctx.font = "500 28px Plex, sans-serif"; ctx.fillStyle = "#ece9e3"; ctx.fillText("الكورس برعاية", W / 2, 900);
      try { if (logo.complete && logo.naturalWidth) ctx.drawImage(logo, W / 2 - 120, 930, 240, 86); } catch (e) {}
      ctx.font = "400 22px Plex, sans-serif"; ctx.fillStyle = "#77726b";
      ctx.fillText("شهادة إتمام من موقع الكورس، وليست شهادة معتمدة من أي منصة أو جهة رسمية.", W / 2, 1065);
      if (preview) {
        ctx.fillStyle = "rgba(21,20,19,.55)"; ctx.fillRect(0, 0, W, H);
        ctx.font = "700 54px Alex, sans-serif"; ctx.fillStyle = "#fa675f"; ctx.fillText("معاينة: عدّي الاختبارات الأول", W / 2, H / 2);
      }
      ctx.restore();
    };
    var fontsReady = document.fonts && document.fonts.load ? Promise.all([document.fonts.load("700 64px Alex"), document.fonts.load("400 30px Plex"), document.fonts.load("600 30px Plex")]) : Promise.resolve();
    fontsReady.then(function () { draw(!all); });
    logo.onload = function () { draw(!all); };
    nameIn.addEventListener("input", function () { store.set("mb:name", nameIn.value); draw(!all); });
    $("[data-cert-make]").addEventListener("click", function () {
      if (!all) { $("[data-cert-summary]").scrollIntoView({ block: "center" }); return; }
      if (!nameIn.value.trim()) { nameIn.focus(); return; }
      draw(false);
      dl.href = canvas.toDataURL("image/png"); dl.hidden = false;
      track("certificate_created", { modules: passed }, "CompleteRegistration");
    });
  }

  /* pre-publish checklist: remember ticks per page */
  (function () {
    var boxes = $$(".prose li.task input");
    if (!boxes.length) return;
    var key = "mb:chk:" + location.pathname, saved = [];
    try { saved = JSON.parse(localStorage.getItem(key) || "[]"); } catch (e) {}
    boxes.forEach(function (b, i) {
      b.checked = saved.indexOf(i) > -1;
      b.parentNode.classList.toggle("done", b.checked);
      b.addEventListener("change", function () {
        b.parentNode.classList.toggle("done", b.checked);
        var on = [];
        boxes.forEach(function (x, j) { if (x.checked) on.push(j); });
        try { localStorage.setItem(key, JSON.stringify(on)); } catch (e) {}
      });
    });
  })();
})();
