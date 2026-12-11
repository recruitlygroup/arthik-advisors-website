# Arthik Advisors website

Static website for Arthik Advisors, an outsourced bookkeeping, payroll and accounting firm in Mid Baneshwor, Kathmandu.

## Pages

`index.html` (home), `services.html`, `pricing.html`, `how-we-work.html`, `case-study.html`, `about.html`, `free-tools.html`, `contact.html`, `privacy.html`, `terms.html`, `engagement.html`. Shared styles are in `site.css`.

## Editing

The homepage is a standalone file. Every other page is built from a body in `src/parts/` wrapped in the shared header and footer:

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
- Have the Nepal VAT/TDS rates in the free tools checked by a tax professional.
