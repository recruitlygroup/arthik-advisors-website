"""Builds the long-tail service, country and software pages and the two hub pages
from the content modules in this folder (content_int, content_np, content_geo, content_sw)."""
import html, json, urllib.parse
from content_int import PAGES as P_INT
from content_np import PAGES as P_NP
from content_geo import PAGES as P_GEO
from content_sw import PAGES as P_SW
from content_ind import PAGES as P_IND
from hubs import HUBS
import blog

ALL = P_INT + P_NP + P_GEO + P_SW + P_IND
BY = {p["slug"]: p for p in ALL}
e = html.escape
TICK = '<svg viewBox="0 0 24 24"><path d="m5 12 4 4 10-10"/></svg>'
WARN = '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/></svg>'
RIDGE = '<svg class="ridge" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true"><path d="M0 82 L110 74 L180 60 L230 66 L300 40 L350 52 L420 26 L470 40 L540 30 L610 54 L680 44 L760 64 L840 48 L900 58 L980 34 L1040 50 L1110 42 L1180 60 L1260 52 L1340 68 L1440 62"/></svg>'
RIDGE2 = '<svg class="ridge" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true"><path d="M0 70 L120 62 L200 44 L260 52 L340 30 L400 42 L470 20 L530 36 L610 26 L690 48 L760 38 L840 56 L920 40 L990 50 L1070 30 L1140 46 L1220 38 L1300 54 L1440 48"/></svg>'
SCOPE = "We handle the operational accounting, bookkeeping, payroll processing and management reporting. Statutory tax returns, BAS lodgement, and formal audit opinions remain the responsibility of the client's locally licensed professional where regulations require it."
HUB_OF = {"int": ("international.html", "International"), "np": ("nepal.html", "Nepal"), "geo": ("international.html", "International"), "sw": ("international.html", "Software")}

EXCL = {"int": ["Lodging tax returns, BAS, GST, VAT or sales tax returns with tax authorities", "Tax advice or acting as your tax representative", "Audit or assurance opinions", "Releasing payments from your bank accounts", "Regulated financial, investment or legal advice"],
        "np": ["Statutory audit opinions, which come from your independent ICAN-member auditor", "Representing you before the Inland Revenue Department, unless separately agreed and permitted", "Legal advice and company secretarial work", "Releasing payments from your bank accounts"]}
DOCS = {"int": ["Named user access to your accounting software", "Bank and card statements, or connected bank feeds", "Supplier bills and sales invoices, or access to where they're kept", "Your last year-end trial balance and accounts", "Payroll reports and settings, if payroll is in scope", "Contact details for your accountant or tax agent"],
        "np": ["PAN and VAT registration certificates", "Company registration documents from the OCR", "Statements for every bank account", "Sales and purchase invoices", "Salary details and SSF registration, if payroll is in scope", "Your last VAT, TDS and income tax filings", "Your last audited financial statements"]}

STEPS = [("Day 0", "20-minute call", "We learn your software, volumes, deadlines and what is going wrong."),
         ("Within 2 business days", "Fixed-price proposal", "One monthly fee, the exact scope, and the date your report arrives."),
         ("Weeks 1–2", "Secure onboarding", "NDA, named user access, and a written Client Process File for your books."),
         ("Every month", "Steady rhythm", "Processing, a close checklist, second-person review and your report on a fixed date.")]
STEPS_NP = [("Day 0", "Call or office visit", "We look at your records, filings and what is overdue."),
            ("Within 2 business days", "Fixed monthly fee", "One price in NPR covering the work, with VAT shown separately."),
            ("Week 1", "Catch-up and setup", "We bring books and filings up to date and set your compliance calendar."),
            ("Every month", "On time, every time", "Books, returns and payroll done before each deadline, with a report you can read.")]


def faq_schema(p):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faqs"]]}


def ld(p):
    hub = HUB_OF[p["kind"]]
    data = [
        {"@context": "https://schema.org", "@type": "Service", "name": p["short"], "serviceType": p["short"], "description": p["meta"],
         "provider": {"@type": "AccountingService", "name": "Arthik Advisors", "telephone": "+977 9869085790",
                      "address": {"@type": "PostalAddress", "streetAddress": "Mid Baneshwor, Ward No. 10", "addressLocality": "Kathmandu", "postalCode": "44600", "addressRegion": "Bagmati Province", "addressCountry": "NP"}},
         "areaServed": p.get("area", "Worldwide")},
        faq_schema(p),
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "index.html"},
            {"@type": "ListItem", "position": 2, "name": hub[1], "item": hub[0]},
            {"@type": "ListItem", "position": 3, "name": p["short"]}]},
    ]
    return "\n" + "\n".join(f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>' for d in data)


def body(p):
    np = p["kind"] == "np"
    hub = HUB_OF[p["kind"]]
    lang = ' lang="ne"'
    nepali = f'<p class="np mut"{lang} style="margin-top:14px;font-size:18px">{e(p["ne"])}</p>' if p.get("ne") else ""
    glance = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in p["glance"])
    who = "".join(f'<li><span class="i">{TICK}</span><span>{e(w)}</span></li>' for w in p["who"])
    probs = "".join(f'<div class="card"><span class="ic">{WARN}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></div>' for t, d in p["problems"])
    inc = "".join(f'<div><span class="i">{TICK}</span><span>{e(x)}</span></div>' for x in p["included"])
    steps = "".join(f"<div><span>{a}</span><h3>{b}</h3><p>{c}</p></div>" for a, b, c in (STEPS_NP if np else STEPS))
    kh = "".join(f"<p>{e(x)}</p>" for x in p["knowhow"])
    faqs = "".join(f'<details{"" if i else " open"}><summary>{e(q)}</summary><p>{e(a)}</p></details>' for i, (q, a) in enumerate(p["faqs"]))
    rel = "".join(f'<a href="{r}.html">{e(BY[r]["short"])}<span>{e(BY[r]["card"])}</span></a>' for r in p["related"])
    wa = urllib.parse.quote(f"Hi Arthik Advisors, I'm interested in {p['short'].lower()}")
    proof = ("An Australian company with operations in Nepal trusts us with its bookkeeping, payroll and SSF, VAT and TDS, and monthly reporting to head office."
             if np else "We run day-to-day accounting and payroll for an Australian company with operations in Nepal, reporting to its directors on an agreed date every month.")
    return f"""
<section class="phead"><div class="wrap lt-hero">
  <div><div class="crumb"><a href="index.html">Home</a> / <a href="{hub[0]}">{hub[1]}</a> / {e(p["short"])}</div>
    <div class="lab">{e(p["lab"])}</div><h1>{e(p["h1"])}</h1>
    <p class="lead">{e(p["intro"])}</p>{nepali}
    <div class="ctas" style="margin-top:28px"><a class="btn p" href="contact.html#form">Book a Free 20-Minute Discovery Call</a><a class="btn s" href="contact.html#form">Get a Fixed-Price Proposal</a></div></div>
  <aside class="glance" aria-label="At a glance"><span class="sub">{e(p["price_label"])}</span><div class="from">{e(p["price"])}</div><span class="sub">{e(p["price_sub"])}</span><span class="ledger"></span><dl>{glance}</dl></aside>
</div>{RIDGE}</section>

<section class="band alt"><div class="wrap two-col">
  <div><div class="lab">Who this is for</div><h2>{e(p["who_h"])}</h2><ul class="who">{who}</ul></div>
  <div class="probs">{probs}</div>
</div></section>

<section class="band"><div class="wrap">
  <div class="lab">What's included</div><h2>{e(p["inc_h"])}</h2>
  <div class="inc">{inc}</div>
  <p class="scopeline">{SCOPE}</p>
</div></section>

<section class="band" style="padding-top:0"><div class="wrap">
  <div class="scopegrid">
    <div class="card"><h3>Not included</h3><ul class="plain">{"".join(f"<li>{e(x)}</li>" for x in p.get("excluded", EXCL["np" if np else "int"]))}</ul></div>
    <div class="card"><h3>What we'll need from you</h3><ul class="plain">{"".join(f"<li>{e(x)}</li>" for x in p.get("docs", DOCS["np" if np else "int"]))}</ul><p class="mut" style="font-size:14px;margin-top:10px">Shared securely once we start working together, never through the enquiry form.</p></div>
    <div class="card"><h3>How pricing works</h3><p class="mut" style="font-size:15px;margin-top:8px">The starting price is for the smallest scope. Your fee depends on monthly transaction volume, number of accounts, payroll headcount and reporting needs, and is confirmed in a written proposal. Prices exclude taxes and software subscriptions.</p><a class="btn g" href="pricing.html{"#nepal" if np else ""}" style="margin-top:10px">See packages</a></div>
  </div>
</div></section>

<section class="band alt"><div class="wrap two-col kh">
  <div><div class="lab">What we know</div><h2>{e(p["kh_h"])}</h2></div>
  <div>{kh}</div>
</div></section>

<section class="band"><div class="wrap">
  <div class="lab">How it works</div><h2>From first call to {"filings on time" if np else "clean books"} in four steps.</h2>
  <div class="steps4">{steps}</div>
  <div class="two-col" style="margin-top:40px;align-items:stretch">
    <div class="proofcard"><b style="font-family:Manrope,sans-serif">Client proof</b><p>{proof}</p><a class="btn g" href="case-study.html" style="margin-top:10px;color:#D4845A">Read the case study</a></div>
    <div class="card"><b style="font-family:Manrope,sans-serif">Security as standard</b><p class="mut" style="font-size:15px;margin-top:8px">NDA before onboarding, named logins with MFA inside your systems, encrypted company devices, and we never ask for your bank login.</p><a class="btn g" href="how-we-work.html#security" style="margin-top:10px">See our security standards</a></div>
  </div>
</div></section>

<section class="band alt"><div class="wrap two-col">
  <div><div class="lab">Questions</div><h2>{e(p["short"])}: common questions.</h2><a class="btn wa" style="margin-top:22px" href="https://wa.me/9779869085790?text={wa}">Ask on WhatsApp</a></div>
  <div>{faqs}</div>
</div></section>

<section class="band"><div class="wrap">
  <div class="lab">Related</div><h2>You may also need.</h2>
  <div class="rel">{rel}</div>
</div></section>

<section class="band dark close">{RIDGE2}
<div class="wrap" style="position:relative">
  <h2 style="max-width:780px">{e(p["cta_h"])}</h2>
  <p class="mut" style="margin-top:16px;font-size:18px;max-width:640px">Tell us about your books. We will tell you honestly what it would take, what it would cost, and whether we are the right fit.</p>
  <div class="ctas" style="margin-top:28px"><a class="btn p" href="contact.html#form">Book a Free 20-Minute Discovery Call</a><a class="btn s" href="pricing.html{"#nepal" if np else ""}">See pricing</a></div>
</div></section>
"""


def build(HEAD, MENU, FOOT, OUT):
    seen = set()
    for p in ALL:
        assert p["slug"] not in seen, p["slug"]
        seen.add(p["slug"])
        for r in p["related"]:
            assert r in BY, (p["slug"], r)
        assert len(p["meta"]) <= 160, (p["slug"], len(p["meta"]))
        assert len(p["title"]) <= 70, (p["slug"], len(p["title"]))
    pages = [(p["slug"] + ".html", p["title"], p["meta"], p.get("search") or f"Service page from Arthik Advisors, an accounting firm in Kathmandu, about {p['short'].lower()}. It explains who the service is for, what is included, how onboarding works and the starting price, and answers common questions. Warm paper and midnight styling with terracotta buttons.", ld(p), body(p), p["short"]) for p in ALL]
    pages += [(h["slug"] + ".html", h["title"], h["meta"], h["search"], "", h["body"](BY), h["short"]) for h in HUBS]
    pages += blog.pages(BY)
    for name, title, meta, search, extra, b, short in pages:
        cur = "" if name.startswith("blog") else "services.html"
        menu = "".join(f'<a href="{h}"{" aria-current=page" if h == cur else ""}>{t}</a>' for h, t in MENU)
        wa = urllib.parse.quote(f"Hi Arthik Advisors, I'm on your {short} page")
        (OUT / name).write_text(HEAD.format(title=e(title), desc=e(meta), search=e(search), extra=extra, menu=menu) + b + FOOT.format(wa=wa) + "</body>\n</html>\n")
    print("built", len(pages), "long-tail, hub and blog pages")
    return [n for n, *_ in pages]
