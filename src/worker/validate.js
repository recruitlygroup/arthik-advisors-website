/**
 * Enquiry validation, shared by the Worker and the unit tests.
 * Each market has its own fields. Only listed option values are accepted for choice fields.
 */
export const CONSENT_VERSION = "privacy-draft-2026-12";

export const OPTIONS = {
  international: {
    country: ["Australia", "United Kingdom", "United States", "New Zealand", "Ireland", "Germany", "Other Europe", "UAE", "Canada", "Other"],
    business_type: ["Business owner or manager", "Accounting or bookkeeping firm", "Company with operations in Nepal", "Other"],
    software: ["Xero", "QuickBooks Online", "MYOB", "NetSuite", "Sage", "Other", "None yet"],
    volume: ["Under 100", "100–300", "300–750", "750–2,000", "2,000+", "Not sure"],
    employees: ["None", "1–10", "11–25", "26–100", "100+"],
    services: ["Ongoing bookkeeping", "Reconciliations", "Accounts payable", "Accounts receivable", "Month-end close", "Management reports", "Payroll support", "BAS/GST/VAT preparation support", "Catch-up / clean-up", "White-label capacity", "Dedicated bookkeeper"],
    current: ["Do it ourselves", "In-house bookkeeper", "Local accountant or bookkeeper", "Another outsourced provider", "Nothing in place"],
    start: ["Immediately", "Within 30 days", "1–3 months", "Just researching"],
  },
  nepal: {
    location: ["Kathmandu", "Lalitpur", "Bhaktapur", "Pokhara", "Other Nepal"],
    business_type: ["Private Limited", "Public Limited", "Proprietorship / Partnership", "Foreign-owned company / branch", "NGO / INGO", "Not registered yet"],
    industry: ["Trading / distribution", "IT / software", "Education consultancy", "Hospitality / travel", "Construction", "Manufacturing", "Services", "Other"],
    pan_vat: ["VAT registered", "PAN only", "Not sure", "Need help registering"],
    volume: ["Under 50", "50–200", "200–500", "500+"],
    employees: ["0–5", "6–15", "16–40", "40+"],
    services: ["Bookkeeping", "VAT returns", "TDS / e-TDS", "Payroll & SSF", "Income tax return support", "Financial statements", "OCR compliance", "Management reports / cash flow", "Financial advisory"],
    current: ["Do it ourselves", "Part-time accountant", "Full-time accountant", "Another firm", "Nothing in place"],
    start: ["This month", "Next month", "Before fiscal year-end", "Just researching"],
  },
};

const REQUIRED = {
  international: ["country", "business_type", "software", "volume", "employees", "services", "current", "start"],
  nepal: ["location", "business_type", "industry", "pan_vat", "volume", "employees", "services", "current", "start"],
};
const MULTI = new Set(["services", "software"]);
const EMAIL = /^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]{2,}$/;
const PHONE = /^[+()\-\s0-9]{7,20}$/;

function clean(s, n) {
  return String(s == null ? "" : s).replace(/[\u0000-\u001f\u007f]/g, " ").trim().slice(0, n);
}

export function validateEnquiry(raw) {
  const errors = {};
  const market = raw && raw.market;
  if (!OPTIONS[market]) return { ok: false, errors: { market: "Choose International or Nepal." } };
  const opts = OPTIONS[market];
  const a = (raw.answers && typeof raw.answers === "object") ? raw.answers : {};
  const answers = {};
  for (const k of REQUIRED[market]) {
    let v = a[k];
    if (MULTI.has(k)) {
      v = Array.isArray(v) ? v.filter((x) => opts[k].includes(x)) : [];
      if (!v.length) errors[k] = "Choose at least one option.";
    } else if (!opts[k].includes(v)) {
      errors[k] = "Choose an option.";
    }
    answers[k] = v;
  }
  const c = (raw.contact && typeof raw.contact === "object") ? raw.contact : {};
  const contact = {
    name: clean(c.name, 100),
    company: clean(c.company, 150),
    email: clean(c.email, 200).toLowerCase(),
    phone: clean(c.phone, 30),
    preferred: clean(c.preferred, 30),
    language: clean(c.language, 20),
    message: clean(c.message, 1000),
  };
  if (contact.name.length < 2) errors.name = "Enter your name.";
  if (contact.company.length < 2) errors.company = "Enter your company name.";
  if (market === "international") {
    if (!EMAIL.test(contact.email)) errors.email = "Enter a valid email address.";
    if (contact.phone && !PHONE.test(contact.phone)) errors.phone = "Enter a valid phone number, or leave it blank.";
  } else {
    if (!PHONE.test(contact.phone)) errors.phone = "Enter a valid mobile or WhatsApp number.";
    if (contact.email && !EMAIL.test(contact.email)) errors.email = "Enter a valid email address, or leave it blank.";
  }
  if (raw.consent !== true) errors.consent = "Please tick to agree before sending.";
  if (Object.keys(errors).length) return { ok: false, errors };
  return { ok: true, data: { market, answers, contact } };
}
