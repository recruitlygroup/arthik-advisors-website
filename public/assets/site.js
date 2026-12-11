/* Arthik Advisors shared script: mobile menu, lead-source capture, consent-aware analytics events. */
(function () {
  "use strict";
  var cfg = window.AA_CONFIG || {};
  var store = { get: function (s, k) { try { return s.getItem(k); } catch (e) { return null; } },
                set: function (s, k, v) { try { s.setItem(k, v); } catch (e) {} } };
  var ls = window.localStorage, ss = window.sessionStorage;

  // Mobile menu
  var btn = document.querySelector(".navtoggle"), menu = document.getElementById("mainmenu");
  if (btn && menu) {
    var close = function () { menu.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); btn.setAttribute("aria-label", "Open menu"); };
    btn.addEventListener("click", function () {
      var open = !menu.classList.contains("open");
      menu.classList.toggle("open", open);
      btn.setAttribute("aria-expanded", String(open));
      btn.setAttribute("aria-label", open ? "Close menu" : "Open menu");
      if (open) { var a = menu.querySelector("a"); if (a) a.focus(); }
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && menu.classList.contains("open")) { close(); btn.focus(); } });
    document.addEventListener("click", function (e) { if (!menu.contains(e.target) && !btn.contains(e.target)) close(); });
  }

  // Market journey: nepal pages vs international pages
  var path = location.pathname;
  var journey = /nepal|tally|lalitpur|bhaktapur|pokhara|ngo-ingo|import-export|it-bpo/.test(path) ? "nepal"
    : /international|australia|usa|uk\.html|europe|ireland|germany|canada|new-zealand|xero|quickbooks|myob|netsuite|sage|white-label/.test(path) ? "international" : "";
  if (journey) store.set(ss, "aa_journey", journey);

  // Lead source: first landing page, referrer and UTM tags for this visit
  if (!store.get(ss, "aa_source")) {
    var q = new URLSearchParams(location.search), utm = {};
    ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "gclid"].forEach(function (k) { if (q.get(k)) utm[k] = q.get(k).slice(0, 100); });
    store.set(ss, "aa_source", JSON.stringify({ landing: path, referrer: document.referrer.slice(0, 300), utm: utm, at: new Date().toISOString() }));
  }
  window.AA_source = function () { try { return JSON.parse(store.get(ss, "aa_source") || "{}"); } catch (e) { return {}; } };
  window.AA_journey = function () { return store.get(ss, "aa_journey") || ""; };

  // Analytics: events always go to dataLayer; Google Analytics only loads with an ID and the visitor's consent.
  window.dataLayer = window.dataLayer || [];
  var gaOn = false;
  function loadGA() {
    if (gaOn || !cfg.ga4) return; gaOn = true;
    var s = document.createElement("script"); s.async = true; s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(cfg.ga4);
    document.head.appendChild(s);
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", cfg.ga4, { anonymize_ip: true });
    if (window.AA_journey()) window.gtag("set", "user_properties", { journey: window.AA_journey() });
  }
  window.aaTrack = function (name, params) {
    params = params || {}; params.page = path; if (window.AA_journey()) params.journey = window.AA_journey();
    window.dataLayer.push({ event: name, params: params });
    if (gaOn && window.gtag) window.gtag("event", name, params);
  };
  if (cfg.ga4) {
    var choice = store.get(ls, "aa_consent");
    if (choice === "yes") loadGA();
    else if (!choice) {
      var b = document.createElement("div"); b.className = "consent"; b.setAttribute("role", "region"); b.setAttribute("aria-label", "Cookie choice");
      b.innerHTML = '<p>We use analytics cookies to understand which pages help visitors. No advertising cookies. <a href="privacy.html">Privacy</a></p><div class="row"><button class="yes" type="button">Allow analytics</button><button type="button">No thanks</button></div>';
      document.body.appendChild(b);
      var bs = b.querySelectorAll("button");
      bs[0].onclick = function () { store.set(ls, "aa_consent", "yes"); b.remove(); loadGA(); };
      bs[1].onclick = function () { store.set(ls, "aa_consent", "no"); b.remove(); };
    }
  }

  // Click tracking
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a");
    if (!a) return;
    var h = a.getAttribute("href") || "";
    if (h.indexOf("wa.me") > -1) window.aaTrack("whatsapp_click", { label: (a.textContent || "").trim().slice(0, 60) });
    else if (h.indexOf("tel:") === 0) window.aaTrack("phone_click", {});
    else if (h.indexOf("contact.html#form") > -1) window.aaTrack("cta_click", { label: (a.textContent || "").trim().slice(0, 60) });
  });
  if (/pricing/.test(path)) window.aaTrack("pricing_view", {});
  // First interaction with each free tool
  var seen = {};
  document.addEventListener("input", function (e) {
    var sec = e.target.closest && e.target.closest("section[id]");
    if (sec && /free-tools/.test(path) && !seen[sec.id]) { seen[sec.id] = 1; window.aaTrack("tool_use", { tool: sec.id }); }
  }, true);
})();
