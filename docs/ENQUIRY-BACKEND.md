# Enquiry backend: how it works and how to connect it

## What happens when someone sends an enquiry

1. The contact page form (two versions: International and Nepal) validates every field in the browser and shows accessible error messages.
2. It POSTs JSON to `/api/enquiry`, handled by the Worker in `src/worker/index.js`.
3. The Worker:
   - drops spam quietly (hidden "website" field filled, or form completed in under 2.5 seconds);
   - verifies Cloudflare Turnstile if `TURNSTILE_SECRET` is set;
   - validates every field again (`src/worker/validate.js`);
   - with KV bound, rejects duplicates (same idempotency key) and rate-limits to 5 enquiries an hour per address;
   - builds a lead record: answers, contact details, lead source (landing page, referrer, UTM tags, form page, network country) and consent record (version and time);
   - sends it to every configured destination at the same time;
   - sends the visitor a confirmation email if email is configured.
4. If no destination is configured, the API returns **503** and the page says clearly that nothing was sent, with WhatsApp (pre-filled with their answers), copy and email alternatives. It never shows a false success.

## Destinations (configure one or more)

Nothing is configured yet. Until at least one is, the form will show the "not sent" message.

| Destination | What you need | How to set it |
|---|---|---|
| **Cloudflare KV** (recommended first) | A KV namespace | `npx wrangler kv namespace create LEADS`, then uncomment `kv_namespaces` in `wrangler.jsonc` with the id it prints. View leads in the Cloudflare dashboard under KV. Also enables duplicate and rate protection. |
| **CRM webhook** | A webhook URL from your CRM or an automation tool (HubSpot via Zapier or Make, Zoho Flow, Pipedrive, Airtable, Google Sheets via Make) | `npx wrangler secret put CRM_WEBHOOK_URL`; optionally `npx wrangler secret put CRM_WEBHOOK_TOKEN` (sent as a Bearer token) |
| **Email** (internal notification and customer confirmation) | A Resend account with your domain verified | `npx wrangler secret put RESEND_API_KEY`; set `MAIL_FROM` (for example `Arthik Advisors <hello@arthikadvisors.com>`) and `NOTIFY_TO` in `wrangler.jsonc` vars |
| **Turnstile** (optional spam check) | A Turnstile widget in the Cloudflare dashboard | Put the site key in `src/config.json` (`turnstile_site_key`), rebuild; `npx wrangler secret put TURNSTILE_SECRET` |

Check what is connected at `/api/health`, which lists active destinations (never secrets).

## Lead record format (sent to KV and the webhook)

```json
{
  "id": "uuid", "received_at": "ISO time", "market": "international | nepal",
  "answers": { "country": "...", "software": ["Xero"], "services": ["..."] },
  "contact": { "name": "", "company": "", "email": "", "phone": "", "preferred": "", "language": "", "message": "" },
  "source": { "page": "/contact.html", "landing": "/xero-bookkeeping.html", "referrer": "", "utm": {}, "journey": "international", "country": "AU" },
  "consent": { "given": true, "version": "privacy-draft-2026-12", "at": "ISO time" }
}
```

When the Privacy Policy is approved, update `CONSENT_VERSION` in `src/worker/validate.js`.

## What the form must never collect

No document uploads, bank details, passwords, tax numbers or financial statements. The form says so, and the confirmation email repeats it.

## Testing

`npm test` runs 13 backend tests. To test locally with a real Worker, see DEPLOYMENT.md.
