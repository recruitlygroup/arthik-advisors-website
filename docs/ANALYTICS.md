# Analytics and business dashboard

## How tracking works

- `public/assets/site.js` records events in `window.dataLayer` on every page.
- Google Analytics 4 loads **only** when `ga4_id` is set in `src/config.json` **and** the visitor clicks "Allow analytics" in the consent banner. Without an ID, no banner shows and nothing is sent to Google.
- IP anonymisation is on. No advertising features are used.

To switch on: create a GA4 property, copy the measurement ID (`G-…`) into `src/config.json`, run `python3 src/build.py`, commit and deploy. Then mark these events as key events in GA4: `form_submit_success`, `whatsapp_click`, `phone_click`.

## Events

| Event | When | Parameters |
|---|---|---|
| `page_view` | Every page (GA4 automatic) | page, journey user property |
| `pricing_view` | Pricing page opened | page |
| `cta_click` | Any link to the enquiry form | label, page, journey |
| `whatsapp_click` | Any WhatsApp link | label, page, journey |
| `phone_click` | Any phone link | page |
| `form_start` | First answer in the enquiry form, or homepage step 1 | market, from |
| `form_step` | Each step completed | step, market |
| `form_submit_success` | Enquiry accepted by the backend | market |
| `form_submit_error` | Validation, rate limit, not configured or network failure | market, code |
| `tool_use` | First interaction with each free tool | tool |

`journey` is "international" or "nepal", set from the kind of page the visitor reads.

## Lead source

Every enquiry carries its first landing page, referrer and UTM tags in the lead record, so the CRM shows which page and channel produced each lead, whether or not the visitor allowed analytics. Tag every campaign link with `utm_source`, `utm_medium` and `utm_campaign`.

## Dashboard specification (monthly, one page)

| Panel | Source | Question it answers |
|---|---|---|
| Enquiries by market and week | CRM / KV | Is lead volume growing? |
| Qualified enquiries by landing page | CRM (lead source) + qualification field | Which pages produce real prospects? |
| Enquiries by channel (organic, direct, referral, campaign) | CRM (UTM, referrer) | Where should effort go? |
| Form funnel: start → steps → success, by market | GA4 events | Where do people drop off? |
| WhatsApp and phone clicks by page | GA4 events | Which pages prompt direct contact? |
| Pricing page visits → enquiries | GA4 | Does pricing help or hinder? |
| Tool use → enquiries | GA4 + CRM | Are free tools worth maintaining? |
| Error events by code | GA4 `form_submit_error` | Is the form healthy? |

Build it in Looker Studio (free, connects to GA4) with a CRM export as a second source. Report real figures only; until there is data, the dashboard should show "no data yet".
