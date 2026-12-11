"""International and Nepal hub pages."""
import html
e = html.escape
RIDGE = '<svg class="ridge" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true"><path d="M0 82 L110 74 L180 60 L230 66 L300 40 L350 52 L420 26 L470 40 L540 30 L610 54 L680 44 L760 64 L840 48 L900 58 L980 34 L1040 50 L1110 42 L1180 60 L1260 52 L1340 68 L1440 62"/></svg>'
RIDGE2 = '<svg class="ridge" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true"><path d="M0 70 L120 62 L200 44 L260 52 L340 30 L400 42 L470 20 L530 36 L610 26 L690 48 L760 38 L840 56 L920 40 L990 50 L1070 30 L1140 46 L1220 38 L1300 54 L1440 48"/></svg>'

INT_SERVICES = ["outsourced-bookkeeping", "reconciliations", "accounts-payable", "accounts-receivable", "multi-currency-accounting", "month-end-close",
                "management-reporting", "payroll-support", "bas-gst-vat-preparation-support", "white-label-accounting-support", "catch-up-bookkeeping", "dedicated-bookkeeper"]
COUNTRIES = ["australia", "usa", "new-zealand", "uk", "europe", "ireland", "germany", "canada"]
SOFTWARE = ["xero-bookkeeping", "quickbooks-online-bookkeeping", "myob-bookkeeping", "netsuite-accounting-support", "sage-bookkeeping", "dext-hubdoc", "accounting-software-migration"]
INDUSTRIES = ["ecommerce-bookkeeping", "saas-startup-bookkeeping", "agency-consultancy-bookkeeping", "construction-trades-bookkeeping", "hospitality-bookkeeping", "property-investor-bookkeeping", "healthcare-clinic-bookkeeping"]
NP_IND = ["ngo-ingo-accounting-nepal", "import-export-accounting-nepal", "it-bpo-accounting-nepal"]
NP_LOC = ["accounting-services-lalitpur", "accounting-services-bhaktapur", "accounting-services-pokhara"]
NP_SERVICES = ["nepal-bookkeeping-kathmandu", "nepal-vat-services", "nepal-tds-services", "nepal-payroll-ssf", "nepal-income-tax-support",
               "nepal-financial-statements", "nepal-company-registration-ocr", "nepal-cash-flow-forecasting", "nepal-foreign-owned-companies", "tally-nepal"]


def cards(BY, slugs):
    return "".join(f'<a href="{s}.html"><b>{e(BY[s]["short"])}</b><span>{e(BY[s]["card"])}</span><em>Learn more →</em></a>' for s in slugs)


def chips(BY, slugs):
    return "".join(f'<a href="{s}.html">{e(BY[s]["short"].replace("Bookkeeping for ", "").replace(" businesses", ""))}</a>' for s in slugs)


def int_body(BY):
    return f"""
<section class="phead"><div class="wrap">
  <div class="crumb"><a href="index.html">Home</a> / International</div>
  <div class="lab">International businesses and accounting firms</div>
  <h1>Outsourced bookkeeping and payroll support for businesses and accounting firms worldwide.</h1>
  <p class="lead">We keep books, run payroll support and prepare reports for clients in Australia, the US, New Zealand, the UK and Europe, from a secure team in Kathmandu. Documented process, fluent English and fixed monthly fees from US$149.</p>
  <div class="ctas" style="margin-top:28px"><a class="btn p" href="contact.html#form">Book a Free 20-Minute Discovery Call</a><a class="btn s" href="pricing.html">See international pricing</a></div>
</div>{RIDGE}</section>

<section class="band alt"><div class="wrap">
  <div class="lab">Choose your country</div><h2>Built around your tax calendar.</h2>
  <div class="chips">{chips(BY, COUNTRIES)}</div>
</div></section>

<section class="band"><div class="wrap">
  <div class="lab">Services</div><h2>Everything a finance back office does.</h2>
  <div class="hubgrid">{cards(BY, INT_SERVICES)}</div>
</div></section>

<section class="band alt"><div class="wrap">
  <div class="lab">Software</div><h2>We work in your software, not ours.</h2>
  <div class="hubgrid">{cards(BY, SOFTWARE)}</div>
</div></section>

<section class="band"><div class="wrap">
  <div class="lab">Industries</div><h2>Bookkeeping that knows your business.</h2>
  <div class="hubgrid">{cards(BY, INDUSTRIES)}</div>
</div></section>

<section class="band alt"><div class="wrap two-col">
  <div><div class="lab">Why clients choose us</div><h2>The care of a local firm. The price of an offshore one.</h2></div>
  <div><ul class="who" style="margin-top:0">
    <li><span class="i"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round"><path d="m5 12 4 4 10-10"/></svg></span><span>Already trusted by an Australian company for its accounting and payroll</span></li>
    <li><span class="i"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round"><path d="m5 12 4 4 10-10"/></svg></span><span>A named accountant and a second-person review on every close</span></li>
    <li><span class="i"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round"><path d="m5 12 4 4 10-10"/></svg></span><span>Security controls published, not promised: NDA, MFA, encrypted devices, no bank logins</span></li>
    <li><span class="i"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round"><path d="m5 12 4 4 10-10"/></svg></span><span>Fixed monthly fees below typical market rates, with founding client rates locked for 12 months</span></li>
  </ul><a class="btn g" href="how-we-work.html" style="margin-top:18px">See how we work</a></div>
</div></section>

<section class="band dark close">{RIDGE2}
<div class="wrap" style="position:relative"><h2 style="max-width:760px">Find out in 20 minutes whether outsourcing makes sense for you.</h2>
<div class="ctas" style="margin-top:28px"><a class="btn p" href="contact.html#form">Book a Free 20-Minute Discovery Call</a><a class="btn s" href="https://wa.me/9779869085790">Chat on WhatsApp</a></div></div></section>
"""


def np_body(BY):
    return f"""
<section class="phead"><div class="wrap">
  <div class="crumb"><a href="index.html">Home</a> / Nepal</div>
  <div class="lab">Nepal businesses <span class="np" lang="ne">· नेपालका व्यवसायहरू</span></div>
  <h1>Accounting, VAT, TDS and payroll services for growing Nepali businesses.</h1>
  <p class="lead">One monthly fee covers your bookkeeping, VAT and TDS returns, payroll and SSF, from our office in Mid Baneshwor. Clear reports, deadlines met, and an accountant who answers the phone.</p>
  <p class="np mut" lang="ne" style="margin-top:14px;font-size:19px">हिसाब किताब, भ्याट, टीडीएस, तलब र सामाजिक सुरक्षा कोषका काम एकै मासिक शुल्कमा। प्याकेज रु. ७,५०० देखि।</p>
  <div class="ctas" style="margin-top:28px"><a class="btn p" href="contact.html#form">Book a free call</a><a class="btn wa" href="https://wa.me/9779869085790?text=%E0%A4%A8%E0%A4%AE%E0%A4%B8%E0%A5%8D%E0%A4%95%E0%A4%BE%E0%A4%B0">WhatsApp +977 9869085790</a><a class="btn s" href="pricing.html#nepal">See Nepal packages</a></div>
</div>{RIDGE}</section>

<section class="band alt"><div class="wrap">
  <div class="lab">Services</div><h2>Everything your business needs to stay compliant.</h2>
  <div class="hubgrid">{cards(BY, NP_SERVICES)}</div>
</div></section>

<section class="band"><div class="wrap">
  <div class="lab">Industries and locations</div><h2>For every kind of Nepali business, across the country.</h2>
  <div class="hubgrid">{cards(BY, NP_IND)}</div>
  <div class="chips">{"".join(f'<a href="{s}.html">{e(BY[s]["short"].replace("Accounting services in ", ""))}</a>' for s in NP_LOC)}<a href="nepal-bookkeeping-kathmandu.html">Kathmandu</a></div>
</div></section>

<section class="band alt"><div class="wrap two-col">
  <div><div class="lab">Packages</div><h2>From NPR 7,500 a month.</h2><p class="mut" style="margin-top:14px">Prices exclude VAT. Startup, SME, Growth and foreign-owned company packages, plus one-off services.</p><a class="btn s" href="pricing.html#nepal" style="margin-top:20px">Compare Nepal packages</a></div>
  <div class="proofcard"><b style="font-family:Manrope,sans-serif">Trusted by an Australian company</b><p>We run bookkeeping, payroll and SSF, VAT and TDS, and monthly reporting for an Australian company's Nepal operations. Local businesses get the same process and the same standards.</p><a class="btn g" href="case-study.html" style="margin-top:10px;color:#D4845A">Read the case study</a></div>
</div></section>

<section class="band"><div class="wrap">
  <div class="lab">Free tool</div><h2>Estimate this month's VAT and TDS.</h2>
  <p class="mut" style="margin-top:12px;max-width:640px">Our free estimator works out VAT payable and TDS to deposit, and checks whether you are ready to file.</p>
  <a class="btn p" href="free-tools.html#vat" style="margin-top:20px">Use the free estimator</a>
</div></section>

<section class="band dark close">{RIDGE2}
<div class="wrap" style="position:relative"><h2 style="max-width:760px">Visit us in Mid Baneshwor, or let us come to you.</h2>
<p class="mut" style="margin-top:16px;font-size:18px">Mid Baneshwor, Ward No. 10, Kathmandu · Sunday–Friday, 9:00–18:00</p>
<div class="ctas" style="margin-top:28px"><a class="btn p" href="contact.html#form">Book a free call</a><a class="btn s" href="https://wa.me/9779869085790">Chat on WhatsApp</a></div></div></section>
"""


HUBS = [
    dict(slug="international", short="International businesses", title="Outsourced Bookkeeping for International Businesses | Arthik Advisors",
         meta="Xero, QuickBooks, MYOB and NetSuite bookkeeping, reconciliations and payroll support from a secure Kathmandu team. From US$149/month.",
         search="Hub page for international clients of a Kathmandu accounting firm. Lists country pages for Australia, the US, New Zealand, the UK, Europe and Canada, twelve bookkeeping and payroll services, and the accounting software supported, with links to pricing and a discovery call.",
         body=int_body),
    dict(slug="nepal", short="Nepal businesses", title="Accounting, VAT & TDS Services in Kathmandu | Arthik Advisors",
         meta="Bookkeeping, VAT returns, TDS, payroll and SSF for Nepali businesses. Clear monthly packages from NPR 7,500. Call or WhatsApp today.",
         search="Hub page for Nepali businesses from a Kathmandu accounting firm, in English with Nepali lines. Lists bookkeeping, VAT, TDS, payroll and SSF, income tax support, financial statements, OCR compliance and services for foreign-owned companies, with package prices from NPR 7,500.",
         body=np_body),
]
