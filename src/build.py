"""Wrap each page body in the shared head, header and footer."""
import pathlib, re
D = pathlib.Path(__file__).parent
OUT = D.parent / "public"
import json, shutil
CFG = json.loads((D / "config.json").read_text())
OUT.mkdir(exist_ok=True)
(OUT / "assets").mkdir(exist_ok=True)
for f in ("index.html", "site.css"):
    shutil.copy(D / "static" / f, OUT / f)
shutil.copytree(D / "static" / "assets", OUT / "assets", dirs_exist_ok=True)

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="claude:search" content="{search}">{extra}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Manrope:wght@600;700;800&family=Instrument+Serif:ital@0;1&family=Mukta:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="site.css">
</head>
<body>
<div class="top"><div class="wrap"><div class="l"><span>Mid Baneshwor, Kathmandu</span><span class="hide">Sunday–Friday, 9:00–18:00 NPT</span></div><div class="l"><a href="https://wa.me/9779869085790">WhatsApp +977 9869085790</a><a href="nepal.html" lang="ne" class="np">नेपाली</a></div></div></div>
<header class="nav" id="nav"><div class="wrap">
  <a class="logo" href="index.html" aria-label="Arthik Advisors home"><svg viewBox="0 0 34 34" aria-hidden="true"><rect width="34" height="34" rx="9" fill="#1A2332"/><path d="M6 24 12 15l4 5 5-9 7 13" fill="none" stroke="#D4845A" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/><path d="M8 27.5h18M8 29.5h18" stroke="#F8F6F2" stroke-width=".9" opacity=".7"/></svg><span>Arthik Advisors<small>Bookkeeping · Payroll · Accounting</small></span></a>
  <nav class="menu" aria-label="Main">{menu}</nav>
  <a class="btn p" href="contact.html#form">Book a free call</a>
</div></header>
"""
MENU = [("services.html", "Services"), ("how-we-work.html", "How we work"), ("pricing.html", "Pricing"), ("case-study.html", "Results"), ("free-tools.html", "Free tools"), ("about.html", "About"), ("contact.html", "Contact")]

FOOT = """<footer><div class="wrap">
  <div><b>Arthik Advisors</b><p style="max-width:340px">Outsourced bookkeeping, payroll and accounting for international businesses and growing Nepali companies.</p><p style="margin-top:12px">Mid Baneshwor, Ward No. 10, Kathmandu 44600, Nepal<br>+977 9869085790</p></div>
  <div><b>International</b><a href="international.html">International businesses</a><a href="outsourced-bookkeeping.html">Outsourced bookkeeping</a><a href="payroll-support.html">Payroll support</a><a href="white-label-accounting-support.html">White-label for firms</a><a href="catch-up-bookkeeping.html">Catch-up bookkeeping</a><a href="australia.html">Australia</a><a href="usa.html">USA</a><a href="xero-bookkeeping.html">Xero bookkeeping</a></div>
  <div><b>Nepal</b><a href="nepal.html">Nepal businesses</a><a href="nepal-vat-services.html">VAT services</a><a href="nepal-tds-services.html">TDS &amp; e-TDS</a><a href="nepal-payroll-ssf.html">Payroll &amp; SSF</a><a href="nepal-financial-statements.html">Financial statements</a><a href="nepal-company-registration-ocr.html">OCR compliance</a><a href="nepal-foreign-owned-companies.html">Foreign-owned companies</a></div>
  <div><b>Company</b><a href="about.html">About</a><a href="how-we-work.html">How we work</a><a href="pricing.html">Pricing</a><a href="case-study.html">Case study</a><a href="free-tools.html">Free tools</a><a href="blog.html">Insights</a><a href="contact.html">Contact</a></div>
  <div class="legal"><span>© 2026 Arthik Advisors. Statutory returns, BAS lodgement and audit opinions remain with your locally licensed professional where regulations require it.</span><span><a href="privacy.html" style="display:inline">Privacy</a> · <a href="terms.html" style="display:inline">Terms</a> · <a href="engagement.html" style="display:inline">Engagement summary</a></span></div>
</div></footer>
<a class="fwa" href="https://wa.me/9779869085790?text={wa}" aria-label="Chat on WhatsApp"><svg viewBox="0 0 24 24"><path d="M21 11.5a8.4 8.4 0 0 1-12.3 7.5L3 21l2-5.5A8.4 8.4 0 1 1 21 11.5z"/><path d="M9 9.5c.3 1.8 2.6 4.3 4.6 4.8l1.1-1.1 2 .9c-.3 1.2-1.3 1.8-2.4 1.7-3-.3-6.4-3.6-6.7-6.6-.1-1.1.5-2.1 1.7-2.4l.9 2z"/></svg></a>
<script>{{const n=document.getElementById('nav'),f=()=>n.classList.toggle('on',scrollY>8);addEventListener('scroll',f,{{passive:true}});f()}}</script>
"""

DESC = {
    "pricing.html": "Transparent bookkeeping and payroll pricing in USD, AUD and NPR. Packages from US$149/month. Lock your founding client rate today.",
    "how-we-work.html": "See our onboarding process, two-person review, close checklist and security controls: NDA, MFA, encrypted devices and no bank logins.",
    "contact.html": "Book a free 20-minute call, request a fixed-price proposal or WhatsApp our accountants. Office in Mid Baneshwor, Kathmandu.",
    "services.html": "Full-cycle bookkeeping, reconciliations, AP/AR, month-end close, reporting and payroll support, plus VAT, TDS and SSF for Nepal businesses.",
    "case-study.html": "How an Australian company with operations in Nepal gets on-time payroll, VAT/TDS compliance and monthly reports from Arthik Advisors.",
    "about.html": "Meet the Kathmandu team behind Arthik Advisors: experienced in Australian, US, NZ, European and Nepali bookkeeping and payroll.",
    "free-tools.html": "Free bookkeeping health score, Nepal VAT & TDS estimator and 13-week cash flow forecast. No sign-up needed.",
    "privacy.html": "How Arthik Advisors collects, uses and protects personal and client financial information.",
    "terms.html": "Terms of use for the Arthik Advisors website and free tools.",
    "404.html": "The page you were looking for could not be found.",
    "engagement.html": "A plain-English summary of how engagements with Arthik Advisors work: scope, responsibilities, fees and notice.",
}

PAGES = {
    "404.html": ("Page not found | Arthik Advisors", "Page-not-found screen for an accounting firm website, with links to the main pages and WhatsApp.", "Hi%20Arthik%20Advisors"),
    "pricing.html": ("Pricing | Arthik Advisors", "Pricing page for an outsourced bookkeeping and payroll firm. Visitors switch between international packages in US or Australian dollars and Nepal packages in rupees, compare tiers in tables, and see add-ons, white-label plans and a pricing FAQ. Warm paper and midnight styling with terracotta buttons.", "Hi%20Arthik%20Advisors%2C%20I%27m%20on%20your%20pricing%20page"),
    "how-we-work.html": ("How we work and security | Arthik Advisors", "Process and security page for an outsourced accounting firm. It walks through five stages from discovery call to quarterly review on a timeline, then lists quality controls, security and confidentiality standards, communication standards and the scope of what the firm does and does not do.", "Hi%20Arthik%20Advisors%2C%20I%20have%20a%20question%20about%20security"),
    "contact.html": ("Contact | Arthik Advisors", "Contact page for an accounting and payroll firm in Kathmandu. Visitors book a call, message on WhatsApp, or work through a four-step proposal form that branches for international and Nepal businesses and ends with a summary to send. Shows office address, hours and a live clock comparing the visitor's time with Kathmandu time.", "Hi%20Arthik%20Advisors%2C%20I%27d%20like%20to%20know%20more%20about%20your%20services"),
    "services.html": ("Services | Arthik Advisors", "Services page for an outsourced bookkeeping, payroll and accounting firm in Kathmandu. Lists international services such as bookkeeping, reconciliations, payroll support and white-label work, and Nepal services such as VAT, TDS, payroll and SSF, each with what is included and a starting price.", "Hi%20Arthik%20Advisors%2C%20I%27m%20looking%20at%20your%20services"),
    "case-study.html": ("Case study | Arthik Advisors", "Case study page describing how an accounting firm in Nepal runs bookkeeping, payroll, VAT, TDS and monthly reporting for an Australian company with a Nepal entity: the challenge, what was set up, and what the directors receive each month.", "Hi%20Arthik%20Advisors%2C%20I%20read%20your%20case%20study"),
    "about.html": ("About | Arthik Advisors", "About page for a Kathmandu accounting firm, explaining the meaning of its Nepali name, its principles, its experience across Australia, the US, New Zealand, the UK, Europe and Nepal, its team roles and its office.", "Hi%20Arthik%20Advisors"),
    "free-tools.html": ("Free tools | Arthik Advisors", "Free finance tools page with a bookkeeping health score quiz and catch-up cost estimate, a Nepal VAT and TDS estimator with filing readiness checklist, and a 13-week cash flow forecast with a bar chart and weekly table. Runs in the browser with editable sample figures.", "Hi%20Arthik%20Advisors%2C%20I%20used%20your%20free%20tools"),
    "privacy.html": ("Privacy Policy | Arthik Advisors", "Draft privacy policy page for an accounting firm in Nepal, covering what information is collected, how client financial data is protected, international transfers, applicable privacy laws and individual rights.", "Hi%20Arthik%20Advisors"),
    "terms.html": ("Terms of Use | Arthik Advisors", "Draft website terms of use for an accounting firm in Nepal, covering general information, free tools disclaimers, indicative prices, intellectual property, liability and governing law.", "Hi%20Arthik%20Advisors"),
    "engagement.html": ("Engagement summary | Arthik Advisors", "Plain-English summary of how engagements work with an outsourced accounting firm: scope, client responsibilities, service standards, fixed monthly fees, confidentiality and ending an engagement.", "Hi%20Arthik%20Advisors"),
}

for name, (title, search, wa) in PAGES.items():
    menu = "".join(f'<a href="{h}"{" aria-current=page" if h == name else ""}>{t}</a>' for h, t in MENU)
    body = (D / "parts" / name).read_text()
    if "<!--TEAM-->" in body:
        import html as _h
        team = json.loads((D / "team.json").read_text())["members"]
        def card(m):
            ok = m.get("verified") and m.get("name")
            img = f'<img src="assets/team/{_h.escape(m["photo"])}" alt="{_h.escape(m["name"])}" width="600" height="600" loading="lazy" style="width:100%;height:100%;object-fit:cover">' if ok and m.get("photo") else '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg>'
            who = (f'<h3>{_h.escape(m["name"])}</h3><p style="font-weight:600;color:var(--ink);margin-top:2px">{_h.escape(m["role"])}</p>' + (f'<p>{_h.escape(m["qualifications"])}</p>' if m.get("qualifications") else "")) if ok else f'<h3>{_h.escape(m["role"])}</h3>'
            li = f'<a class="btn g" href="{_h.escape(m["linkedin"])}" rel="noopener" style="margin-top:8px">LinkedIn</a>' if ok and m.get("linkedin") else ""
            return f'<div class="tm"><div class="ph">{img}</div><div>{who}<p>{_h.escape(m["summary"])}</p>{li}</div></div>'
        pending = any(not (m.get("verified") and m.get("name")) for m in team)
        note = '<p class="mut" style="margin-top:12px">Named profiles are published once each person\'s details and qualifications have been confirmed.</p>' if pending else ""
        body = body.replace("<!--TEAM-->", note + '<div class="team">' + "".join(card(m) for m in team) + "</div>")
    (OUT / name).write_text(HEAD.format(title=title, desc=DESC[name], search=search, extra="", menu=menu) + body + FOOT.format(wa=wa) + "</body>\n</html>\n")
    print("built", name)

import sys
sys.path.insert(0, str(D))
import longtail
built = longtail.build(HEAD, MENU, FOOT, OUT)

import postprocess
postprocess.run(OUT, CFG, ["index.html"] + list(PAGES) + built)
