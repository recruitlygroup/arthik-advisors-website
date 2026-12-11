"""Blog index and article pages, built from articles_a.py and articles_b.py.
Article sections: list of (heading, blocks); a block is a paragraph string or a list of bullet strings."""
import html, json, urllib.parse
from articles_a import ARTICLES as A
from articles_b import ARTICLES as B

ARTS = A + B
e = html.escape
CATS = ["Outsourcing guides", "Bookkeeping how-tos", "Nepal tax & compliance", "For accounting firms", "Software guides"]
RIDGE = '<svg class="ridge" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true"><path d="M0 82 L110 74 L180 60 L230 66 L300 40 L350 52 L420 26 L470 40 L540 30 L610 54 L680 44 L760 64 L840 48 L900 58 L980 34 L1040 50 L1110 42 L1180 60 L1260 52 L1340 68 L1440 62"/></svg>'
RIDGE2 = '<svg class="ridge" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true"><path d="M0 70 L120 62 L200 44 L260 52 L340 30 L400 42 L470 20 L530 36 L610 26 L690 48 L760 38 L840 56 L920 40 L990 50 L1070 30 L1140 46 L1220 38 L1300 54 L1440 48"/></svg>'
STYLE = """<style>
.art{max-width:720px}.art h2{font-size:clamp(24px,2.6vw,30px);margin:44px 0 14px}.art p{font-size:18px;line-height:1.7}.art p+p{margin-top:16px}
.art ul{margin:14px 0;padding-left:22px;display:grid;gap:8px;font-size:17.5px}.art li::marker{color:var(--tcd)}
.meta{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:14.5px;color:var(--mut);margin-top:18px}.meta b{color:var(--sgt);font-weight:600}
.alayout{display:grid;grid-template-columns:minmax(0,720px) minmax(0,1fr);gap:clamp(28px,5vw,72px);align-items:start}
.aside{position:sticky;top:96px;display:grid;gap:14px}@media(max-width:960px){.alayout{grid-template-columns:1fr}.aside{position:static}}
.note{margin-top:36px;padding:18px 22px;border-radius:14px;background:var(--sgl);font-size:15px}
.bgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px;margin-top:28px}
.bcard{display:flex;flex-direction:column;gap:10px;padding:24px;border-radius:16px;background:var(--bg);border:1px solid var(--line);text-decoration:none;transition:transform .2s,box-shadow .2s,border-color .2s}
.bcard[hidden]{display:none}.bcard:hover{transform:translateY(-2px);box-shadow:var(--shm);border-color:var(--line2)}.bcard .c{font:600 13px Inter,sans-serif;color:var(--sgt)}.bcard b{font:700 19px/1.3 Manrope,sans-serif}.bcard p{font-size:15px;color:var(--mut)}.bcard em{font-style:normal;font-size:13.5px;color:var(--mut);margin-top:auto}
.cats{display:flex;flex-wrap:wrap;gap:8px;margin-top:28px}.cats button{font:600 14.5px Inter,sans-serif;padding:10px 16px;border-radius:999px;border:1px solid var(--line2);background:var(--card);color:var(--ink);cursor:pointer;min-height:44px}
.cats button[aria-pressed=true]{background:var(--mid);color:var(--pap);border-color:var(--mid)}
</style>"""


def article_body(a, BY):
    secs = ""
    for h, blocks in a["sections"]:
        secs += f"<h2>{e(h)}</h2>"
        for b in blocks:
            secs += f'<ul>{"".join(f"<li>{e(x)}</li>" for x in b)}</ul>' if isinstance(b, list) else f"<p>{e(b)}</p>"
    rel = "".join(f'<a href="{s}.html">{e(BY[s]["short"])}<span>{e(BY[s]["card"])}</span></a>' for s in a["related"])
    more = [x for x in ARTS if x["cat"] == a["cat"] and x["slug"] != a["slug"]][:3]
    morehtml = "".join(f'<a class="bcard" href="blog-{x["slug"]}.html"><span class="c">{e(x["cat"])}</span><b>{e(x["title"])}</b><p>{e(x["summary"])}</p><em>{x["mins"]} min read</em></a>' for x in more)
    tool = f'<div class="card"><b style="font-family:Manrope,sans-serif">{e(a["tool"][0])}</b><p class="mut" style="font-size:15px;margin-top:6px">{e(a["tool"][1])}</p><a class="btn g" href="{a["tool"][2]}" style="margin-top:10px">Try it free</a></div>' if a.get("tool") else ""
    return f"""{STYLE}
<section class="phead"><div class="wrap"><div class="art">
  <div class="crumb"><a href="index.html">Home</a> / <a href="blog.html">Insights</a> / {e(a["cat"])}</div>
  <div class="lab">{e(a["cat"])}</div><h1 style="font-size:clamp(32px,4.2vw,48px)">{e(a["title"])}</h1>
  <p class="lead">{e(a["summary"])}</p>
  <div class="meta"><span><b>Arthik Advisors</b></span><span>{e(a["date_h"])}</span><span>{a["mins"]} min read</span></div>
</div></div>{RIDGE}</section>
<section class="band" style="padding-top:24px"><div class="wrap alayout">
  <article class="art">{secs}<p class="note">This article is general information, not tax, legal or financial advice. Rules change; confirm anything you rely on with a licensed professional in your country.</p></article>
  <aside class="aside"><div class="proofcard"><b style="font-family:Manrope,sans-serif">Talk to an accountant</b><p>Free 20-minute call. A fixed-price proposal within 2 business days.</p><a class="btn p" href="contact.html#form" style="margin-top:14px;width:100%">Book a free call</a></div>{tool}</aside>
</div></section>
<section class="band alt"><div class="wrap"><div class="lab">Related services</div><h2>How we can help.</h2><div class="rel">{rel}</div></div></section>
{"<section class='band'><div class='wrap'><div class='lab'>Keep reading</div><h2>More in " + e(a["cat"]) + ".</h2><div class='bgrid'>" + morehtml + "</div></div></section>" if more else ""}
<section class="band dark close">{RIDGE2}<div class="wrap" style="position:relative"><h2 style="max-width:760px">{e(a["cta"])}</h2>
<div class="ctas" style="margin-top:28px"><a class="btn p" href="contact.html#form">Book a Free 20-Minute Discovery Call</a><a class="btn s" href="pricing.html">See pricing</a></div></div></section>
"""


def index_body():
    cards = "".join(f'<a class="bcard" data-c="{e(a["cat"])}" href="blog-{a["slug"]}.html"><span class="c">{e(a["cat"])}</span><b>{e(a["title"])}</b><p>{e(a["summary"])}</p><em>{e(a["date_h"])} · {a["mins"]} min read</em></a>' for a in ARTS)
    btns = '<button aria-pressed="true" data-f="">All</button>' + "".join(f'<button aria-pressed="false" data-f="{e(c)}">{e(c)}</button>' for c in CATS)
    return f"""{STYLE}
<section class="phead"><div class="wrap">
  <div class="crumb"><a href="index.html">Home</a> / Insights</div>
  <div class="lab">Insights</div><h1>Practical guides to bookkeeping, payroll and compliance.</h1>
  <p class="lead">Plain-English articles for business owners and accounting firms in Australia, the US, New Zealand, the UK, Europe and Nepal.</p>
  <div class="cats" role="group" aria-label="Filter by topic">{btns}</div>
</div>{RIDGE}</section>
<section class="band alt" style="padding-top:40px"><div class="wrap"><div class="bgrid" id="bg">{cards}</div></div></section>
<script>{{const bs=document.querySelectorAll('[data-f]');bs.forEach(b=>b.onclick=()=>{{bs.forEach(x=>x.setAttribute('aria-pressed',x===b));document.querySelectorAll('#bg .bcard').forEach(c=>c.hidden=!!b.dataset.f&&c.dataset.c!==b.dataset.f)}})}}</script>
"""


def article_ld(a):
    return "\n" + '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["meta"], "datePublished": a["date"], "author": {"@type": "Organization", "name": "Arthik Advisors"}, "publisher": {"@type": "Organization", "name": "Arthik Advisors"}}, ensure_ascii=False) + "</script>"


def pages(BY):
    out = []
    for a in ARTS:
        for r in a["related"]:
            assert r in BY, (a["slug"], r)
        assert len(a["meta"]) <= 160, (a["slug"], len(a["meta"]))
        out.append((f'blog-{a["slug"]}.html', a["title"][:52] + (" | Arthik Advisors" if len(a["title"]) <= 52 else ""), a["meta"],
                    f"Article from the Arthik Advisors insights blog: {a['title']}. {a['summary']}", article_ld(a), article_body(a, BY), "blog"))
    out.append(("blog.html", "Insights: Bookkeeping, Payroll & Tax Guides | Arthik Advisors", "Plain-English guides to outsourced bookkeeping, payroll, Nepal VAT and TDS, and accounting software, from the Arthik Advisors team in Kathmandu.",
                "Blog index for an accounting firm in Kathmandu, listing twenty plain-English articles on outsourcing, bookkeeping, Nepal tax and compliance, accounting firms and software, with buttons to filter by topic.", "", index_body(), "blog"))
    return out
