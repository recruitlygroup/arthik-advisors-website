# Deployment guide

## Structure

| Path | Purpose |
|---|---|
| `src/` | Page sources, content and the build scripts |
| `src/config.json` | Site address, GA4 ID, Turnstile key, offer switch, noindex list |
| `src/worker/` | Cloudflare Worker: `/api/enquiry`, `/api/health`, serves everything else from `public/` |
| `public/` | **Generated** website. Committed, so Cloudflare can deploy without running Python |
| `wrangler.jsonc` | Cloudflare configuration |
| `tests/` | Unit tests (`npm test`) |

## Everyday workflow

```bash
python3 src/build.py        # regenerate public/
npm test                    # run tests
git add -A && git commit    # commit sources and public/ together
```

Always rebuild before committing; `public/` must match the sources.

## Cloudflare

The live Worker is `arthik-advisors-website` on the `aarthikadvisors-np` workers.dev subdomain, deployed from this GitHub repository.

**Important:** until this branch, the repository had no `wrangler.jsonc`, so Cloudflare deployed the repository root as static files using settings in the dashboard. With this branch, `wrangler.jsonc` makes Cloudflare deploy `public/` plus the Worker. Before merging to `main`:

1. Open the Cloudflare dashboard → Workers & Pages → arthik-advisors-website → Settings → Build. Check the deploy command is `npx wrangler deploy` (the default) and that no custom "assets directory" overrides `wrangler.jsonc`.
2. Check the preview deployment Cloudflare creates for the `improvements-audit` branch. Workers Builds creates preview URLs for non-production branches when preview builds are enabled. Test the homepage, mobile menu, a service page and the contact form there. The form shows "not sent" until a destination is configured.
3. Merge the branch to `main` only when the preview works.

### Secrets and settings

Set secrets in the dashboard (Settings → Variables and Secrets) or with `npx wrangler secret put NAME`. Never commit them. See ENQUIRY-BACKEND.md for the list.

### Local development

```bash
npm install
python3 src/build.py
npx wrangler dev            # http://localhost:8787
```

For local KV, add a `kv_namespaces` entry with any id; Wrangler simulates it locally.

### Staging

Use a branch (for example `staging`) and its preview URL as staging. Keep production on `main`.

## Custom domain

No domain has been checked for availability. When you have one (for example arthikadvisors.com or arthikadvisors.com.np):

1. Add the domain to Cloudflare (it becomes the DNS host), or add a CNAME if your registrar must stay.
2. In the Worker's Settings → Domains & Routes, add a Custom Domain. Cloudflare issues the HTTPS certificate.
3. Set `base_url` in `src/config.json` to the new address, rebuild and deploy. Canonical URLs, Open Graph tags and the sitemap update automatically.
4. Keep the workers.dev address working, or redirect it to the custom domain with a redirect rule.
5. Submit `sitemap.xml` in Google Search Console.
6. Set up email on the domain (for `hello@` and the form's `MAIL_FROM`), with SPF, DKIM and DMARC records.

Do not change live DNS without the owner's approval.

## Monitoring

`observability` is on in `wrangler.jsonc`, so Worker logs (including failed lead deliveries) appear in the Cloudflare dashboard under Logs. Add an uptime check on `/api/health` with any free uptime service.
