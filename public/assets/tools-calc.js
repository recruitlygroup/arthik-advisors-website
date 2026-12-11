/* Calculation logic for the free tools. Pure functions, no DOM, covered by tests/tools.test.mjs.
   Rates passed in are assumptions the visitor can see and edit; nothing here is tax advice. */
(function (root) {
  "use strict";
  var r2 = function (n) { return Math.round(n * 100) / 100; };

  /** Parse a typed number. Returns NaN for anything that is not a plain non-negative number. */
  function parse(v) {
    var s = String(v == null ? "" : v).replace(/[,\s]/g, "");
    if (s === "") return 0;
    if (!/^\d*\.?\d+$/.test(s)) return NaN;
    return Number(s);
  }

  /** VAT for a period. Amounts exclude VAT. ratePct e.g. 13. A negative result is a credit. */
  function vat(sales, purchases, ratePct) {
    var out = r2(sales * ratePct / 100), inp = r2(purchases * ratePct / 100), net = r2(out - inp);
    return { output: out, input: inp, payable: Math.max(net, 0), credit: Math.max(-net, 0) };
  }

  /** TDS total: lines of {amount, ratePct} plus TDS already worked out (e.g. salary TDS from payroll). */
  function tds(lines, fixed) {
    var parts = lines.map(function (l) { return r2(l.amount * l.ratePct / 100); });
    return { lines: parts, total: r2(parts.reduce(function (a, b) { return a + b; }, 0) + (fixed || 0)) };
  }

  /** 13-week cash forecast. payrollEvery: 1, 2 or 4 weeks (paid in weeks divisible by it). taxWeek: week the tax payment falls in. */
  function cashFlow(p) {
    var bal = p.opening, weeks = [];
    for (var i = 1; i <= 13; i++) {
      var pay = i % p.payrollEvery === 0 ? p.payroll : 0, tax = i === p.taxWeek ? p.tax : 0, open = bal;
      bal = r2(open + p.receipts - p.payments - pay - tax);
      weeks.push({ week: i, opening: open, receipts: p.receipts, payments: p.payments, payroll: pay, tax: tax, closing: bal, belowBuffer: bal < p.buffer });
    }
    var low = weeks.reduce(function (a, b) { return b.closing < a.closing ? b : a; });
    var under = weeks.filter(function (w) { return w.belowBuffer; });
    return { weeks: weeks, lowest: low, weeksBelowBuffer: under.length, firstBelowBuffer: under.length ? under[0].week : null };
  }

  /** Outsourcing comparison. Current cost is annual; ours is a monthly package fee. */
  function savings(currentAnnual, ourMonthly) {
    var ours = ourMonthly * 12, s = currentAnnual - ours;
    return { current: r2(currentAnnual), ours: ours, saving: r2(Math.max(s, 0)), savingPct: currentAnnual > 0 && s > 0 ? Math.round(s / currentAnnual * 100) : 0 };
  }

  /** In-house cost: salary share plus on-costs percentage. */
  function inHouseCost(salary, onCostPct) { return r2(salary * (1 + onCostPct / 100)); }

  /** Invoice totals from lines of {qty, price} and a tax rate. */
  function invoice(lines, ratePct) {
    var sub = r2(lines.reduce(function (a, l) { return a + l.qty * l.price; }, 0)), tax = r2(sub * ratePct / 100);
    return { subtotal: sub, tax: tax, total: r2(sub + tax) };
  }

  /** Health score from per-question points (0-10 each, answered questions only). */
  function health(points) {
    if (!points.length) return null;
    var score = Math.round(points.reduce(function (a, b) { return a + b; }, 0) / (points.length * 10) * 100);
    return { score: score, band: score >= 75 ? "Healthy" : score >= 50 ? "Needs attention" : "At risk" };
  }

  /** Rough catch-up range: months behind x monthly rate x volume multiplier, rounded to 10. */
  function catchUp(months, ratePerMonth, volumeMultiplier) {
    if (!months) return null;
    var base = months * ratePerMonth * volumeMultiplier;
    return { low: Math.round(base / 10) * 10, high: Math.round(base * 1.7 / 10) * 10 };
  }

  var api = { parse: parse, vat: vat, tds: tds, cashFlow: cashFlow, savings: savings, inHouseCost: inHouseCost, invoice: invoice, health: health, catchUp: catchUp };
  root.AATools = api;
})(typeof window !== "undefined" ? window : globalThis);
