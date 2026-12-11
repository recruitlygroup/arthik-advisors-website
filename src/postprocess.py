"""Final pass over every built page: SEO head tags, robots rules, shared script and styles,
mobile menu button, optional promotional blocks, sitemap.xml and robots.txt."""
import datetime as dt
import html
import json
import re

TOGGLE = ('<button class="navtoggle" type="button" aria-expanded="false" aria-controls="mainmenu" aria-label="Open menu">'
          '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>'
          '<nav class="menu" id="mainmenu" aria-label="Main">')


def _attr(t, pattern):
    m = re.search(pattern, t, re.S)
    return html.unescape(m.group(1)).strip() if m else ""


def run(OUT, CFG, names):
    base = CFG["base_url"].rstrip("/") + "/"
    noindex = set(CFG.get("noindex_pages", []))
    client_cfg = json.dumps({"ga4": CFG.get("ga4_id", ""), "turnstile": CFG.get("turnstile_site_key", "")})
    for n in sorted(set(names)):
        f = OUT / n
        t = f.read_text()
        # remove anything a previous build injected
        t = re.sub(r"<!--aa-head-->.*?<!--/aa-head-->\n?", "", t, flags=re.S)
        t = re.sub(r"<!--analytics-->.*?<!--/analytics-->\n?", "", t, flags=re.S)
        title = _attr(t, r"<title>(.*?)</title>")
        desc = _attr(t, r'<meta name="description" content="(.*?)">')
        url = base + ("" if n == "index.html" else n)
        tags = [f'<link rel="canonical" href="{url}">' if n not in noindex else "",
                '<meta name="robots" content="noindex, follow">' if n in noindex else "",
                f'<meta property="og:type" content="{"article" if n.startswith("blog-") else "website"}">',
                '<meta property="og:site_name" content="Arthik Advisors">',
                f'<meta property="og:title" content="{html.escape(title)}">',
                f'<meta property="og:description" content="{html.escape(desc)}">' if desc else "",
                f'<meta property="og:url" content="{url}">',
                '<meta name="twitter:card" content="summary">',
                '<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">',
                '<link rel="stylesheet" href="assets/common.css">',
                f'<script>window.AA_CONFIG={client_cfg}</script>',
                '<script src="assets/site.js" defer></script>']
        head = "<!--aa-head-->" + "".join(x for x in tags if x) + "<!--/aa-head-->\n"
        t = t.replace("</head>", head + "</head>", 1)
        # mobile menu button
        if 'class="navtoggle"' not in t:
            t = t.replace('<nav class="menu" aria-label="Main">', TOGGLE, 1)
        # promotional blocks can be switched off in config.json
        if not CFG.get("show_founding_offer", True):
            t = re.sub(r"<!--offer-->.*?<!--/offer-->", "", t, flags=re.S)
        f.write_text(t)
    today = dt.date.today().isoformat()
    urls = "".join(f"<url><loc>{base}{'' if n == 'index.html' else n}</loc><lastmod>{today}</lastmod></url>"
                   for n in sorted(set(names)) if n not in noindex)
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                     f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: {base}sitemap.xml\n")
    print("postprocess:", len(set(names)), "pages;", len(set(names) - noindex), "in sitemap")
