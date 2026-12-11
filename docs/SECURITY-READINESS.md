# Internal security readiness report

**Internal document. Do not publish.** The How we work page states the controls below as part of our standard. Each one must be true before the site is promoted. Mark each control honestly, keep evidence, and change the public page if a control is not in place.

Status key: **Implemented** (in place for every person and client, with evidence) · **Partial** (in place for some) · **Planned** (date set) · **Requires verification** (nobody has checked yet).

All controls start as **Requires verification** because this review could not inspect the firm's internal systems.

| # | Control | Public claim on How we work | Status | Evidence to keep | Owner |
|---|---|---|---|---|---|
| 1 | Multi-factor authentication on every system used for client work | "Multi-factor authentication on every system we use" | Requires verification | List of systems and MFA settings | |
| 2 | Named user accounts in client systems, no shared logins | "named user accounts, never shared logins" | Requires verification | Access register per client | |
| 3 | Role-based access: only assigned accountant, reviewer and team lead | "Client files open only to the assigned accountant, reviewer and team lead" | Requires verification | Access register, folder permissions | |
| 4 | Company-owned devices with full-disk encryption, screen lock, endpoint protection | stated | Requires verification | Device inventory, encryption status | |
| 5 | USB storage disabled; no client data on personal devices | stated | Requires verification | Device policy, MDM settings | |
| 6 | Password manager for all credentials | stated | Requires verification | Password manager admin console | |
| 7 | Backups: cloud-only working; client data stays in client systems | "Cloud-only working" | Requires verification | Description of where any working files live and how they are backed up | |
| 8 | Incident response: breach plan, who to tell, time limits | Privacy draft says we will notify as the law requires | Requires verification | Written incident response plan | |
| 9 | Staff confidentiality agreements | "Every team member signs a confidentiality agreement" | Requires verification | Signed agreements on file | |
| 10 | Data-protection training at onboarding and every year | stated | Requires verification | Training records | |
| 11 | Background and reference checks before hiring | stated | Requires verification | HR records | |
| 12 | Access removed within 1 business day of an engagement ending, confirmed in writing | stated | Requires verification | Offboarding checklist, confirmation emails | |
| 13 | Data retention and deletion on request | stated | Requires verification | Retention schedule | |
| 14 | We never ask for or use online banking logins | stated | Requires verification | Policy, onboarding checklist | |
| 15 | Client onboarding: NDA before access, written Client Process File | stated | Requires verification | NDA template, process file template | |
| 16 | Business continuity: primary and backup accountant per client | stated | Requires verification | Client allocation list | |
| 17 | Backup internet connection and power | stated | Requires verification | ISP contracts, UPS or generator | |

## Website and enquiry system (verified in this branch)

| Control | Status |
|---|---|
| Enquiry form sends over HTTPS to the Worker; no file uploads accepted | Implemented |
| Server-side validation of every field against a fixed list of options | Implemented |
| Spam protection: hidden field, minimum completion time, optional Turnstile | Implemented (Turnstile needs keys) |
| Duplicate protection and rate limit (5 an hour per address) | Implemented when the KV store is bound |
| Secrets kept out of the repository (`wrangler secret put`) | Implemented by design; nothing secret is committed |
| Consent recorded with each lead (version and time) | Implemented |
| Analytics only after consent | Implemented |

## Not to publish

Do not publish system names, vendors, network details, device management tools or staff counts on the website.
