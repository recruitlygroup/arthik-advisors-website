# Arthik Advisors website

Static website for Arthik Advisors, an outsourced bookkeeping, payroll and accounting firm in Mid Baneshwor, Kathmandu.

## Pages (50)

- Core: `index.html`, `services.html`, `pricing.html`, `how-we-work.html`, `case-study.html`, `about.html`, `free-tools.html`, `contact.html`
- Hubs: `international.html`, `nepal.html`
- 12 international service pages, 10 Nepal service pages (including Tally), 8 country pages, 7 software pages
- Legal drafts: `privacy.html`, `terms.html`, `engagement.html`

Shared styles are in `site.css`.

## Editing

The homepage is a standalone file. Core pages are built from bodies in `src/parts/`. Service, country, software and hub pages are generated from the content files `src/content_int.py`, `src/content_np.py`, `src/content_geo.py`, `src/content_sw.py` and `src/hubs.py` through the template in `src/longtail.py`, with FAQ, Service and Breadcrumb structured data. Rebuild everything with:

```
python3 src/build.py
```

Edit the part, run the build, commit the generated HTML.

## Hosting

Plain HTML and CSS with no build step needed to serve it. Works on GitHub Pages, Netlify, Cloudflare Pages or any web host. Fonts load from Google Fonts.

## Before launch

- Legal pages are drafts for legal review.
- Add team names, qualifications and approved case study figures.
- Connect the proposal form to a CRM and add a booking calendar link.
- Have the Nepal VAT/TDS rates in the free tools and Nepal service pages checked by a tax professional.
- Have all Nepali-language lines checked by a native speaker.
- Add partner status for Xero, QuickBooks or MYOB only if held.
