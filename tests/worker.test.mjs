// Run: npm test
import { test } from "node:test";
import assert from "node:assert/strict";
import worker, { handleEnquiry, destinations } from "../src/worker/index.js";
import { validateEnquiry } from "../src/worker/validate.js";

const intl = () => ({
  market: "international",
  answers: { country: "Australia", business_type: "Business owner or manager", software: ["Xero"], volume: "100–300", employees: "1–10", services: ["Ongoing bookkeeping"], current: "Do it ourselves", start: "Within 30 days" },
  contact: { name: "Sam Lee", company: "Lee Pty Ltd", email: "sam@example.com", phone: "" },
  consent: true, website: "", elapsed_ms: 30000, idempotency_key: "k1", source: { page: "/contact.html", landing: "/xero-bookkeeping.html", utm: { utm_source: "google" } },
});
const nepal = () => ({
  market: "nepal",
  answers: { location: "Kathmandu", business_type: "Private Limited", industry: "IT / software", pan_vat: "VAT registered", volume: "50–200", employees: "6–15", services: ["VAT returns", "Payroll & SSF"], current: "Part-time accountant", start: "This month" },
  contact: { name: "Sita Sharma", company: "Sharma Traders", phone: "9812345678", email: "" },
  consent: true, elapsed_ms: 30000,
});
const req = (body, headers = {}) => new Request("https://x.test/api/enquiry", { method: "POST", headers: { "content-type": "application/json", ...headers }, body: typeof body === "string" ? body : JSON.stringify(body) });

function kv() {
  const m = new Map();
  return { m, get: async (k) => (m.has(k) ? m.get(k) : null), put: async (k, v) => { m.set(k, v); } };
}

test("valid international and Nepal enquiries pass validation", () => {
  assert.equal(validateEnquiry(intl()).ok, true);
  assert.equal(validateEnquiry(nepal()).ok, true);
});

test("missing and invalid fields are reported per field", () => {
  const b = intl(); b.answers.services = []; b.contact.email = "nope"; b.consent = false; b.answers.country = "Mars";
  const v = validateEnquiry(b);
  assert.equal(v.ok, false);
  assert.deepEqual(Object.keys(v.errors).sort(), ["consent", "country", "email", "services"]);
});

test("Nepal enquiries require a phone number but not an email", () => {
  const b = nepal(); b.contact.phone = "";
  assert.ok(validateEnquiry(b).errors.phone);
  assert.equal(validateEnquiry(nepal()).ok, true);
});

test("options from the other market are rejected", () => {
  const b = nepal(); b.answers.volume = "100–300";
  assert.ok(validateEnquiry(b).errors.volume);
});

test("no destination configured returns 503, never a fake success", async () => {
  const r = await handleEnquiry(req(intl()), {}, {});
  assert.equal(r.status, 503);
  assert.equal((await r.json()).code, "not_configured");
});

test("lead is stored in KV with source and consent record", async () => {
  const LEADS = kv();
  const r = await handleEnquiry(req(intl(), { "cf-connecting-ip": "1.2.3.4" }), { LEADS }, {});
  const d = await r.json();
  assert.equal(r.status, 200); assert.equal(d.ok, true); assert.deepEqual(d.delivered, ["kv"]);
  const key = [...LEADS.m.keys()].find((k) => k.startsWith("lead:"));
  const lead = JSON.parse(LEADS.m.get(key));
  assert.equal(lead.market, "international");
  assert.equal(lead.source.landing, "/xero-bookkeeping.html");
  assert.equal(lead.source.utm.utm_source, "google");
  assert.equal(lead.consent.given, true);
  assert.ok(lead.consent.version);
});

test("the same idempotency key is not stored twice", async () => {
  const LEADS = kv();
  await handleEnquiry(req(intl()), { LEADS }, {});
  const r2 = await handleEnquiry(req(intl()), { LEADS }, {});
  assert.equal((await r2.json()).duplicate, true);
  assert.equal([...LEADS.m.keys()].filter((k) => k.startsWith("lead:")).length, 1);
});

test("rate limit after 5 enquiries an hour from one address", async () => {
  const LEADS = kv(); let last;
  for (let n = 0; n < 6; n++) { const b = intl(); b.idempotency_key = "k" + n; last = await handleEnquiry(req(b, { "cf-connecting-ip": "9.9.9.9" }), { LEADS }, {}); }
  assert.equal(last.status, 429);
});

test("honeypot and too-fast submissions are dropped quietly", async () => {
  const LEADS = kv();
  const b = intl(); b.website = "http://spam";
  assert.equal((await handleEnquiry(req(b), { LEADS }, {})).status, 200);
  const c = intl(); c.elapsed_ms = 500;
  await handleEnquiry(req(c), { LEADS }, {});
  assert.equal([...LEADS.m.keys()].filter((k) => k.startsWith("lead:")).length, 0);
});

test("invalid JSON, wrong content type and oversize bodies are rejected", async () => {
  assert.equal((await handleEnquiry(req("{bad"), { LEADS: kv() }, {})).status, 400);
  assert.equal((await handleEnquiry(new Request("https://x.test/api/enquiry", { method: "POST", body: "a=b", headers: { "content-type": "application/x-www-form-urlencoded" } }), {}, {})).status, 415);
  const big = intl(); big.contact.message = "x".repeat(25000);
  assert.equal((await handleEnquiry(req(big), { LEADS: kv() }, {})).status, 413);
});

test("webhook and email destinations are called; a failing one doesn't lose the lead", async () => {
  const calls = [];
  const orig = globalThis.fetch;
  globalThis.fetch = async (url, init) => { calls.push(String(url)); if (String(url).includes("crm.test")) return new Response("down", { status: 500 }); return new Response("{}", { status: 200 }); };
  try {
    const env = { CRM_WEBHOOK_URL: "https://crm.test/hook", RESEND_API_KEY: "k", MAIL_FROM: "a@b.co", NOTIFY_TO: "c@d.co" };
    assert.deepEqual(destinations(env).map((d) => d.name), ["crm_webhook", "email"]);
    const r = await handleEnquiry(req(intl()), env, {});
    const d = await r.json();
    assert.equal(r.status, 200); assert.deepEqual(d.delivered, ["email"]); assert.equal(d.confirmation, true);
    assert.equal(calls.filter((u) => u.includes("resend")).length, 2);
  } finally { globalThis.fetch = orig; }
});

test("all destinations failing returns 502", async () => {
  const orig = globalThis.fetch;
  globalThis.fetch = async () => new Response("down", { status: 500 });
  try {
    const r = await handleEnquiry(req(intl()), { CRM_WEBHOOK_URL: "https://crm.test/hook" }, {});
    assert.equal(r.status, 502);
  } finally { globalThis.fetch = orig; }
});

test("non-API requests are passed to static assets; unknown API routes 404", async () => {
  const env = { ASSETS: { fetch: async () => new Response("page") } };
  assert.equal(await (await worker.fetch(new Request("https://x.test/pricing.html"), env, {})).text(), "page");
  assert.equal((await worker.fetch(new Request("https://x.test/api/nothing"), env, {})).status, 404);
  const seen = []; const env2 = { ASSETS: { fetch: async (r) => { seen.push(new URL(r.url).pathname); return new Response("home"); } } };
  await worker.fetch(new Request("https://x.test/"), env2, {});
  assert.deepEqual(seen, ["/index.html"]);
  assert.equal((await worker.fetch(new Request("https://x.test/api/enquiry"), env, {})).status, 405);
});
