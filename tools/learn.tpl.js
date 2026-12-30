/* PullAway learner pages: postcode-first booking, page animations.
   Built from tools/learn.tpl.js by tools/build_learner_site.py. Do not edit assets/learn.js by hand.
   Bookings go to the DriveSQ admin (Website Bookings), tagged [WEB][PULLAWAY] with "Source: PullAway SEO page". No payment is taken here. */
(function () {
  "use strict";
  var COVER = __COVER__;            // district -> [area, borough, nearest test centre, miles, pass rate %, page url]
  var NOT = __NOT__;                // districts we do not cover -> place name
  var B = { sbUrl: "__SBURL__", sbKey: "__SBKEY__", mail: "__MAIL__", adminId: "00000000-0000-0000-0000-000000000001" };
  var PRICE = __PRICE__, WA = "__WA__";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.documentElement.classList.remove("no-js");

  /* ---------- where the visitor came from ---------- */
  var SRC = (function () {
    var KEY = "pa_src_v1", DAYS = 30;
    function host(u) { try { return new URL(u).hostname.replace(/^www\./, "").toLowerCase(); } catch (e) { return ""; } }
    function detect() {
      var q; try { q = new URLSearchParams(location.search); } catch (e) { q = { get: function () { return null; } }; }
      var med = (q.get("utm_medium") || "").toLowerCase(), src = (q.get("utm_source") || "").toLowerCase(), ref = host(document.referrer || ""), self = location.hostname.replace(/^www\./, "").toLowerCase();
      if (q.get("gclid") || q.get("gbraid") || q.get("wbraid") || /^(cpc|ppc|paid|paidsearch|pmax)$/.test(med)) return "Google Ads";
      if (/^(gbp|google_business|googlemybusiness|gmb)$/.test(src) || /maps\.google|google\.[a-z.]+\/maps/.test(document.referrer || "")) return "Google Maps";
      if (src) { if (/chatgpt|openai|perplexity|copilot|gemini|claude/.test(src)) return "AI assistant"; if (/instagram|facebook|fb|tiktok|snapchat|youtube/.test(src)) return "Social"; return "Campaign: " + src; }
      if (!ref || ref === self) return "Direct";
      if (/(^|\.)google\./.test(ref)) return "Google search";
      if (/bing\.|duckduckgo\.|yahoo\.|ecosia\./.test(ref)) return "Other search";
      if (/chatgpt\.com|openai\.com|perplexity\.ai|copilot\.microsoft|gemini\.google|claude\.ai/.test(ref)) return "AI assistant";
      if (/instagram\.|facebook\.|fb\.|tiktok\.|t\.co$|twitter\.|x\.com|snapchat\.|youtube\.|whatsapp\./.test(ref)) return "Social";
      if (/drivesq\.co\.uk|sqdrivingschool\.com/.test(ref)) return "DriveSQ website";
      return "Website link: " + ref;
    }
    var now = Date.now(), found = detect(), prev = null;
    try { prev = JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) {}
    var fresh = prev && prev.t && now - prev.t < DAYS * 864e5;
    var rec = (found === "Direct" && fresh) ? prev : (fresh && prev.s === found && prev.l) ? prev : { s: found, l: location.pathname, t: now };
    try { localStorage.setItem(KEY, JSON.stringify(rec)); } catch (e) {}
    return rec;
  })();

  /* ---------- postcode helpers ---------- */
  function clean(v) { return String(v || "").toUpperCase().replace(/[^A-Z0-9]/g, ""); }
  function full(v) { var c = clean(v); return /^[A-Z]{1,2}[0-9][A-Z0-9]?[0-9][A-Z]{2}$/.test(c) ? c.slice(0, -3) + " " + c.slice(-3) : ""; }
  function district(v) { var f = full(v); if (f) return f.split(" ")[0]; var c = clean(v); return /^[A-Z]{1,2}[0-9][A-Z0-9]?$/.test(c) ? c : ""; }
  function phoneOk(v) { var d = String(v || "").replace(/\D/g, ""); if (d.indexOf("44") === 0) d = "0" + d.slice(2); return /^0\d{9,10}$/.test(d); }
  function emailOk(v) { v = String(v || "").trim(); return !v || /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v); }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  window.PACover = function (v) { var d = district(v); return d && COVER[d] ? { district: d, area: COVER[d][0], borough: COVER[d][1] } : null; };

  /* ---------- send the booking ---------- */
  function sendBooking(d) {
    var H = { "Content-Type": "application/json", apikey: B.sbKey, Authorization: "Bearer " + B.sbKey, Prefer: "return=minimal" };
    var gear = /auto/i.test(d.gearbox || "") ? "Automatic" : "Manual";
    var notes = ["[WEB][PULLAWAY] Booking form — pullaway.co.uk" + location.pathname,
      "Lesson: " + d.lesson, "Experience: " + d.exp, d.times ? "Best times: " + d.times : "", "Gearbox: " + (d.gearbox || "Not sure"),
      "Postcode: " + d.postcode, d.area ? "Area: " + d.area : "", d.email ? "Email: " + d.email : "",
      d.message ? "Message from learner: " + String(d.message).replace(/\s*\n+\s*/g, " · ").slice(0, 500) : "",
      "Source: PullAway SEO page", "Found via: " + SRC.s, "Landing: pullaway.co.uk" + SRC.l, "Booked on: pullaway.co.uk" + location.pathname].filter(Boolean).join("\n");
    var row = { student_name: d.name, student_phone: d.phone, postcode: d.postcode, area: d.area || null, lesson_type: gear, notes: notes, status: "waiting", created_at: new Date().toISOString() };
    var base = { student_name: d.name, student_phone: d.phone, notes: notes, status: "waiting" };
    var tries = [row, Object.assign({}, base, { postcode: d.postcode, lesson_type: gear }), Object.assign({}, base, { postcode: d.postcode }), base];
    var admin = (function attempt(k) {
      return fetch(B.sbUrl + "/rest/v1/waiting_list", { method: "POST", headers: H, body: JSON.stringify(tries[k]) }).then(function (r) {
        if (r.ok) return true;
        if (k + 1 < tries.length && r.status >= 400 && r.status < 500 && r.status !== 401 && r.status !== 403) return attempt(k + 1);
        throw new Error("admin " + r.status);
      });
    })(0);
    var fd = new FormData();
    [["Name", d.name], ["Phone", d.phone], ["Email", d.email], ["Postcode", d.postcode], ["Area", d.area], ["Gearbox", d.gearbox], ["Lesson", d.lesson], ["Experience", d.exp], ["Best times", d.times], ["Message", d.message]]
      .forEach(function (x) { if (x[1]) fd.append(x[0], x[1]); });
    fd.append("_subject", "New PullAway booking — " + d.name + " (" + d.postcode + ")");
    fd.append("Source", "PullAway SEO page: pullaway.co.uk" + location.pathname + " (" + SRC.s + ")");
    var mail = B.mail ? fetch(B.mail, { method: "POST", body: fd, headers: { Accept: "application/json" } }).then(function (r) { if (!r.ok) throw new Error("email " + r.status); return true; }) : Promise.reject(new Error("no mail"));
    return Promise.allSettled([admin, mail]).then(function (res) {
      if (!res.some(function (x) { return x.status === "fulfilled"; })) throw new Error("send failed");
      try { fetch(B.sbUrl + "/functions/v1/send-push", { method: "POST", keepalive: true, headers: { "Content-Type": "application/json", Authorization: "Bearer " + B.sbKey },
        body: JSON.stringify({ instructor_id: B.adminId, title: "📅 New PullAway booking", body: d.name + " · " + d.postcode + " · " + gear, url: "/admin.html", tag: "drivesq-admin-" + Date.now() }) }).catch(function () {}); } catch (e) {}
      return true;
    });
  }
  window.PASend = sendBooking;

  /* ---------- the booking card ---------- */
  var card = $("#bk");
  if (card) (function () {
    var S = { step: 1, pc: "", area: "" }, steps = $$(".steps i", card), panes = $$(".pane", card);
    var pcIn = $("#bkPc", card), pcMsg = $("#bkPcMsg", card), go2 = $("#bkGo2", card);
    function show(n) {
      S.step = n; panes.forEach(function (p) { p.classList.toggle("on", +p.dataset.step === n); });
      steps.forEach(function (i, k) { i.classList.toggle("on", k < n); });
      var f = $(".pane.on input:not([type=radio]):not([type=checkbox]), .pane.on textarea", card); if (f && n > 1 && n < 5 && !calm) try { f.focus({ preventScroll: true }); } catch (e) {}
      if (n > 1) { var r = card.getBoundingClientRect(); if (r.top < 70) window.scrollTo({ top: window.scrollY + r.top - 80, behavior: calm ? "auto" : "smooth" }); }
    }
    function say(el, cls, html) { el.className = "msg on " + cls; el.innerHTML = html; }
    function check() {
      var d = district(pcIn.value), f = full(pcIn.value); go2.hidden = true;
      if (!d) { say(pcMsg, "err", "<b>That does not look like a postcode.</b>Type your full postcode, for example M20 2AB."); return false; }
      var c = COVER[d];
      if (!c) {
        var where = NOT[d] || NOT[d.replace(/[0-9].*$/, "")];
        say(pcMsg, "no", "<b>Sorry, we do not cover " + esc(d) + (where ? " (" + esc(where) + ")" : "") + " yet.</b>We cover Manchester, Salford, Trafford, Stockport, Tameside, Oldham, Rochdale, Bury and Bolton. We have not taken any of your details."); return false;
      }
      S.area = c[0];
      var html = "<b>Yes, we cover " + esc(d) + " (" + esc(c[0]) + ").</b><ul><li>Manual and automatic lessons, £" + PRICE.hour + " an hour (" + PRICE.min + " hours minimum, £" + PRICE.hour * PRICE.min + ")</li><li>Nearest test centre: " + esc(c[2]) + ", about " + c[3] + " mile" + (c[3] === 1 ? "" : "s") + " away" + (c[4] ? " (" + c[4] + "% pass rate)" : "") + "</li><li>Lessons with a DriveSQ instructor, picked up from your door</li></ul>";
      if (!f) { say(pcMsg, "ok", html + "<p style='margin:10px 0 0'><b style='display:inline'>Now type your full postcode</b> so we can match the nearest instructor.</p>"); return false; }
      S.pc = f; pcIn.value = f; say(pcMsg, "ok", html); go2.hidden = false; return true;
    }
    $("#bkCheck", card).addEventListener("click", function () { if (check() && !calm) go2.focus(); });
    pcIn.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); if (check()) show(2); } });
    go2.addEventListener("click", function () { show(2); });
    $$("[data-back]", card).forEach(function (b) { b.addEventListener("click", function () { show(S.step - 1); }); });
    function val(name) { var r = $('input[name="' + name + '"]:checked', card); return r ? r.value : ""; }
    $("#bkGo3", card).addEventListener("click", function () {
      var m = $("#bkMsg2", card);
      if (!val("gear") || !val("lesson") || !val("exp")) { say(m, "err", "Please choose one option in each of the three questions."); return; }
      m.className = "msg"; show(3);
    });
    $("#bkGo4", card).addEventListener("click", function () {
      var m = $("#bkMsg3", card), name = $("#bkName", card).value.trim(), phone = $("#bkPhone", card).value.trim(), email = $("#bkEmail", card).value.trim();
      if (name.length < 2) { say(m, "err", "Please type your name."); return; }
      if (!phoneOk(phone)) { say(m, "err", "Please type a UK phone number, for example 07123 456789."); return; }
      if (!emailOk(email)) { say(m, "err", "That email address does not look right. You can also leave it empty."); return; }
      m.className = "msg";
      var times = $$('input[name="times"]:checked', card).map(function (x) { return x.value; }).join(", ");
      S.d = { name: name, phone: phone, email: email, postcode: S.pc, area: S.area, gearbox: val("gear"), lesson: val("lesson"), exp: val("exp"), times: times, message: $("#bkNote", card).value.trim() };
      var rows = [["Postcode", S.pc + " (" + S.area + ")"], ["Gearbox", S.d.gearbox], ["Lesson", S.d.lesson], ["Minimum lesson", PRICE.min + " hours (£" + PRICE.hour * PRICE.min + ")"], ["Experience", S.d.exp], ["Best times", times || "Any time"], ["Name", name], ["Phone", phone]];
      if (email) rows.push(["Email", email]);
      $("#bkSum", card).innerHTML = rows.map(function (r) { return "<li><span>" + esc(r[0]) + "</span><span>" + esc(r[1]) + "</span></li>"; }).join("");
      show(4);
    });
    $("#bkSend", card).addEventListener("click", function () {
      var btn = this, m = $("#bkMsg4", card);
      if ($("#bkWeb", card).value) { show(5); return; }   // hidden field filled in: a robot
      btn.disabled = true; btn.textContent = "Sending…";
      sendBooking(S.d).then(function () {
        $("#bkDoneName", card).textContent = S.d.name.split(" ")[0];
        $("#bkDoneWa", card).href = "https://wa.me/" + WA + "?text=" + encodeURIComponent("Hi, I just booked on PullAway. My name is " + S.d.name + " and my postcode is " + S.d.postcode + ".");
        show(5); try { if (window.gtag) gtag("event", "generate_lead", { method: "pullaway", page: location.pathname }); } catch (e) {}
      }).catch(function () {
        btn.disabled = false; btn.textContent = "Send my booking request";
        say(m, "err", "<b>We could not send that.</b>Please check your connection and try again, or message us on WhatsApp.");
      });
    });
    if (card.dataset.pc) pcIn.value = card.dataset.pc + " ";
    show(1);
  })();

  /* ---------- animations ---------- */
  var rv = $$(".rv"), counts = $$("[data-count]"), bars = $$(".bar i[data-w]");
  function count(el) {
    var to = parseFloat(el.dataset.count), dec = (el.dataset.count.split(".")[1] || "").length, pre = el.dataset.pre || "", suf = el.dataset.suf || "";
    var fmt = function (v) { return pre + (dec ? v.toFixed(dec) : Math.round(v).toLocaleString("en-GB")) + suf; };
    if (calm) { el.textContent = fmt(to); return; }
    var t0 = null; requestAnimationFrame(function tick(t) { if (!t0) t0 = t; var k = Math.min(1, (t - t0) / 1300), e = 1 - Math.pow(1 - k, 3); el.textContent = fmt(to * e); if (k < 1) requestAnimationFrame(tick); });
  }
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting && !(e.boundingClientRect.bottom < 0)) return; var el = e.target; io.unobserve(el);   // also show anything already scrolled past
        if (el.classList.contains("rv")) el.classList.add("in");
        if (el.dataset.count) count(el);
        if (el.dataset.w) el.style.width = el.dataset.w + "%";
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
    rv.concat(counts, bars).forEach(function (el) { io.observe(el); });
    // safety net: after scrolling stops, show anything on screen or above it that the observer missed (fast scrolls and jumps)
    var sweepT = null, sweep = function () {
      rv.forEach(function (el) { if (!el.classList.contains("in") && el.getBoundingClientRect().top < window.innerHeight) el.classList.add("in"); });
      bars.forEach(function (b) { if (!b.style.width && b.getBoundingClientRect().top < window.innerHeight) b.style.width = b.dataset.w + "%"; });
    };
    window.addEventListener("scroll", function () { clearTimeout(sweepT); sweepT = setTimeout(sweep, 160); }, { passive: true });
  } else { rv.forEach(function (el) { el.classList.add("in"); }); counts.forEach(count); bars.forEach(function (b) { b.style.width = b.dataset.w + "%"; }); }

  var mbar = $("#mbar"), hero = $(".hero");
  if (mbar && hero) {
    var onS = function () { mbar.classList.toggle("on", window.scrollY > hero.offsetHeight - 120); };
    window.addEventListener("scroll", onS, { passive: true }); onS();
  }
  $$("[data-book]").forEach(function (a) { a.addEventListener("click", function (e) { if (!card) return; e.preventDefault(); card.scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "center" }); setTimeout(function () { var i = $("#bkPc"); if (i) i.focus({ preventScroll: true }); }, 450); }); });

  /* WhatsApp source code: every WhatsApp button adds "\uD83D\uDFE0 Ref: P-7K2Q" so DriveSQ admin knows the enquiry came from this site
     (counted as SEO) and which page they landed on. The code is random; nothing about the visitor is stored. */
  (function () {
    var LET = "P", NUM = WA, U = B.sbUrl, K = B.sbKey, KEYN = "wa_sref_v1", saved = {};
    function ref() {
      try {
        var k = JSON.parse(localStorage.getItem(KEYN) || "null");
        if (k && k.r && k.r.charAt(0) === LET && /^[A-Z]-[A-HJ-NP-Z2-9]{4}$/.test(k.r) && Date.now() - k.t < 30 * 864e5) return k;
        var A = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789", r = LET + "-", b = new Uint8Array(4);
        (window.crypto || window.msCrypto).getRandomValues(b);
        for (var i = 0; i < 4; i++) r += A.charAt(b[i] % 32);
        k = { r: r, t: Date.now(), p: location.pathname }; localStorage.setItem(KEYN, JSON.stringify(k)); return k;
      } catch (e) { return null; }
    }
    function save(k) {
      if (!k || saved[k.r] || !U || !K) return; saved[k.r] = 1;
      try {
        var pg = /^\/[A-Za-z0-9\/_.\-]{0,100}$/.test(k.p || "") ? k.p : "/";
        fetch(U + "/rest/v1/rpc/save_wa_src_ref", { method: "POST", keepalive: true, headers: { "Content-Type": "application/json", apikey: K, Authorization: "Bearer " + K },
          body: JSON.stringify({ p_ref: k.r, p_page: "/" + location.hostname.replace(/^www\./, "") + pg }) }).catch(function () { saved[k.r] = 0; });
      } catch (e) { saved[k.r] = 0; }
    }
    document.addEventListener("click", function (e) {
      try {
        var a = e.target && e.target.closest && e.target.closest('a[href*="wa.me/"],a[href*="api.whatsapp.com/send"]'); if (!a) return;
        var h = a.getAttribute("href") || ""; if (h.indexOf(NUM) < 0) return;
        var u = new URL(h), t = u.searchParams.get("text") || ""; if (/Ref: [A-Z]-[A-Z0-9]{4,6}(?![A-Z0-9])/.test(t)) return;
        var k = ref(); if (!k) return; save(k);
        u.searchParams.set("text", (t || "Hi. I want to book a driving lesson.") + "\n\uD83D\uDFE0 Ref: " + k.r); a.setAttribute("href", u.toString());
      } catch (err) {}
    }, true);
  })();
})();
