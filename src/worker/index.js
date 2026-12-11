/**
 * Arthik Advisors Worker.
 * Serves the static site from ./public and handles POST /api/enquiry.
 *
 * An enquiry is delivered to every destination that is configured. Nothing is configured by default.
 *   LEADS          KV namespace binding: stores each lead (also used for duplicate and rate limiting)
 *   CRM_WEBHOOK_URL secret: lead JSON is POSTed here (HubSpot, Zoho, Pipedrive via Zapier/Make, etc.)
 *   CRM_WEBHOOK_TOKEN secret (optional): sent as "Authorization: Bearer <token>"
 *   RESEND_API_KEY secret + MAIL_FROM + NOTIFY_TO vars: internal notification and customer confirmation emails
 *   TURNSTILE_SECRET secret (optional): Cloudflare Turnstile verification
 * If no destination accepts the lead, the API answers 503 and the page tells the visitor plainly
 * that the message was not sent, with WhatsApp and email as alternatives.
 */
import { validateEnquiry, CONSENT_VERSION } from "./validate.js";

const JSON_HEADERS = { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" };
const MAX_BODY = 20000;

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === "/api/enquiry") {
      if (request.method === "POST") return handleEnquiry(request, env, ctx);
      if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: { allow: "POST" } });
      return json({ ok: false, code: "method_not_allowed" }, 405);
    }
    if (url.pathname === "/api/health") {
      return json({ ok: true, destinations: destinations(env).map((d) => d.name) });
    }
    if (url.pathname.startsWith("/api/")) return json({ ok: false, code: "not_found" }, 404);
    // Pages keep their .html addresses; a folder address serves that folder's index.html
    if (url.pathname.endsWith("/")) {
      url.pathname += "index.html";
      return env.ASSETS.fetch(new Request(url.toString(), request));
    }
    return env.ASSETS.fetch(request);
  },
};

function json(body, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: JSON_HEADERS });
}

export function destinations(env) {
  const d = [];
  if (env.LEADS) d.push({ name: "kv", send: (lead) => env.LEADS.put(`lead:${lead.received_at}:${lead.id}`, JSON.stringify(lead), { metadata: { market: lead.market, email: lead.contact.email || "" } }) });
  if (env.CRM_WEBHOOK_URL) d.push({ name: "crm_webhook", send: (lead) => postJSON(env.CRM_WEBHOOK_URL, lead, env.CRM_WEBHOOK_TOKEN) });
  if (env.RESEND_API_KEY && env.MAIL_FROM && env.NOTIFY_TO) d.push({ name: "email", send: (lead) => sendNotification(env, lead) });
  return d;
}

async function postJSON(url, body, token) {
  const headers = { "content-type": "application/json" };
  if (token) headers.authorization = `Bearer ${token}`;
  const r = await fetch(url, { method: "POST", headers, body: JSON.stringify(body) });
  if (!r.ok) throw new Error(`webhook ${r.status}`);
}

async function sendEmail(env, to, subject, text, replyTo) {
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { authorization: `Bearer ${env.RESEND_API_KEY}`, "content-type": "application/json" },
    body: JSON.stringify({ from: env.MAIL_FROM, to: [to], subject, text, ...(replyTo ? { reply_to: replyTo } : {}) }),
  });
  if (!r.ok) throw new Error(`email ${r.status}`);
}

function leadText(lead) {
  const lines = Object.entries(lead.answers).map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(", ") : v}`);
  return [`Market: ${lead.market}`, ...lines, "", `Name: ${lead.contact.name}`, `Company: ${lead.contact.company}`,
    `Email: ${lead.contact.email || "-"}`, `Phone: ${lead.contact.phone || "-"}`, `Preferred contact: ${lead.contact.preferred || "-"}`,
    "", `Landing page: ${lead.source.landing || "-"}`, `Referrer: ${lead.source.referrer || "-"}`,
    `UTM: ${JSON.stringify(lead.source.utm || {})}`, `Form page: ${lead.source.page || "-"}`, `Country (network): ${lead.source.country || "-"}`,
    `Consent: ${lead.consent.given ? "yes" : "no"} (${lead.consent.version}) at ${lead.consent.at}`, `Lead ID: ${lead.id}`].join("\n");
}

async function sendNotification(env, lead) {
  await sendEmail(env, env.NOTIFY_TO, `New ${lead.market} enquiry: ${lead.contact.company || lead.contact.name}`, leadText(lead), lead.contact.email || undefined);
}

async function sendConfirmation(env, lead) {
  if (!(env.RESEND_API_KEY && env.MAIL_FROM && lead.contact.email)) return false;
  const first = lead.contact.name.split(" ")[0];
  const text = `Hi ${first},\n\nThank you for contacting Arthik Advisors. We have received your enquiry and will reply within one business day (Sunday to Friday, Nepal time).\n\nFor anything urgent, message us on WhatsApp: +977 9869085790.\n\nPlease do not send financial documents by email at this stage. We will share a secure way to exchange documents if we work together.\n\nArthik Advisors\nMid Baneshwor, Kathmandu, Nepal`;
  await sendEmail(env, lead.contact.email, "We've received your enquiry | Arthik Advisors", text, env.NOTIFY_TO);
  return true;
}

async function sha256(s) {
  const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
}

async function verifyTurnstile(env, token, ip) {
  const form = new FormData();
  form.append("secret", env.TURNSTILE_SECRET);
  form.append("response", token || "");
  if (ip) form.append("remoteip", ip);
  const r = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", { method: "POST", body: form });
  const d = await r.json().catch(() => ({}));
  return !!d.success;
}

export async function handleEnquiry(request, env, ctx) {
  const ctype = request.headers.get("content-type") || "";
  if (!ctype.includes("application/json")) return json({ ok: false, code: "bad_request" }, 415);
  const len = Number(request.headers.get("content-length") || 0);
  if (len > MAX_BODY) return json({ ok: false, code: "too_large" }, 413);
  let raw;
  try {
    const text = await request.text();
    if (text.length > MAX_BODY) return json({ ok: false, code: "too_large" }, 413);
    raw = JSON.parse(text);
  } catch {
    return json({ ok: false, code: "bad_json" }, 400);
  }

  // Spam: hidden field must be empty, and a human takes a few seconds to fill the form.
  if (raw.website || (typeof raw.elapsed_ms === "number" && raw.elapsed_ms < 2500)) {
    return json({ ok: true, id: "accepted" }); // quietly accept and drop
  }
  const ip = request.headers.get("cf-connecting-ip") || "";
  if (env.TURNSTILE_SECRET && !(await verifyTurnstile(env, raw.turnstile_token, ip))) {
    return json({ ok: false, code: "verification_failed" }, 400);
  }

  const v = validateEnquiry(raw);
  if (!v.ok) return json({ ok: false, code: "invalid", errors: v.errors }, 422);

  const dests = destinations(env);
  if (!dests.length) return json({ ok: false, code: "not_configured" }, 503);

  // Duplicate protection and a simple rate limit (only when KV is bound)
  if (env.LEADS) {
    const idem = typeof raw.idempotency_key === "string" ? raw.idempotency_key.slice(0, 64) : "";
    if (idem && (await env.LEADS.get(`idem:${idem}`))) return json({ ok: true, id: await env.LEADS.get(`idem:${idem}`), duplicate: true });
    const ipKey = `rate:${(await sha256(ip + new Date().toISOString().slice(0, 13))).slice(0, 24)}`;
    const count = Number((await env.LEADS.get(ipKey)) || 0);
    if (count >= 5) return json({ ok: false, code: "rate_limited" }, 429);
    await env.LEADS.put(ipKey, String(count + 1), { expirationTtl: 3700 });
  }

  const now = new Date().toISOString();
  const src = raw.source && typeof raw.source === "object" ? raw.source : {};
  const lead = {
    id: crypto.randomUUID(),
    received_at: now,
    market: v.data.market,
    answers: v.data.answers,
    contact: v.data.contact,
    source: {
      page: String(src.page || "").slice(0, 200),
      landing: String(src.landing || "").slice(0, 200),
      referrer: String(src.referrer || "").slice(0, 300),
      utm: src.utm && typeof src.utm === "object" ? Object.fromEntries(Object.entries(src.utm).slice(0, 6).map(([k, x]) => [String(k).slice(0, 20), String(x).slice(0, 100)])) : {},
      journey: String(src.journey || "").slice(0, 20),
      country: (request.cf && request.cf.country) || "",
    },
    consent: { given: true, version: CONSENT_VERSION, at: now },
  };

  const results = await Promise.allSettled(dests.map((d) => d.send(lead)));
  const delivered = dests.filter((_, i) => results[i].status === "fulfilled").map((d) => d.name);
  results.forEach((r, i) => { if (r.status === "rejected") console.error("delivery failed", dests[i].name, String(r.reason)); });
  if (!delivered.length) return json({ ok: false, code: "delivery_failed" }, 502);

  if (env.LEADS && raw.idempotency_key) await env.LEADS.put(`idem:${String(raw.idempotency_key).slice(0, 64)}`, lead.id, { expirationTtl: 86400 });
  let confirmation = false;
  try { confirmation = await sendConfirmation(env, lead); } catch (e) { console.error("confirmation failed", String(e)); }
  return json({ ok: true, id: lead.id, delivered, confirmation });
}
