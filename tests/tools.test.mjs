// Tests for public/assets/tools-calc.js (the free tools' calculation logic). Run: npm test
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const ctx = {};
vm.runInNewContext(readFileSync(new URL("../src/static/assets/tools-calc.js", import.meta.url), "utf8"), ctx);
const T = ctx.AATools;

test("parse accepts plain numbers and commas, rejects text and negatives", () => {
  assert.equal(T.parse("1,500,000"), 1500000);
  assert.equal(T.parse(" 12.5 "), 12.5);
  assert.equal(T.parse(""), 0);
  assert.ok(Number.isNaN(T.parse("-5")));
  assert.ok(Number.isNaN(T.parse("NPR 100")));
  assert.ok(Number.isNaN(T.parse("1.2.3")));
});

test("VAT at 13%: payable when output exceeds input", () => {
  const v = T.vat(1500000, 900000, 13);
  assert.equal(v.output, 195000); assert.equal(v.input, 117000);
  assert.equal(v.payable, 78000); assert.equal(v.credit, 0);
});

test("VAT credit is carried forward when input exceeds output", () => {
  const v = T.vat(100000, 300000, 13);
  assert.equal(v.payable, 0); assert.equal(v.credit, 26000);
});

test("TDS adds each line at its rate plus salary TDS", () => {
  const d = T.tds([{ amount: 80000, ratePct: 10 }, { amount: 120000, ratePct: 1.5 }, { amount: 0, ratePct: 15 }], 45000);
  assert.deepEqual([...d.lines], [8000, 1800, 0]);
  assert.equal(d.total, 54800);
});

test("cash flow: monthly payroll in weeks 4, 8, 12 and tax in week 6", () => {
  const f = T.cashFlow({ opening: 40000, receipts: 12000, payments: 7500, payroll: 18000, payrollEvery: 4, tax: 9000, taxWeek: 6, buffer: 20000 });
  assert.equal(f.weeks.length, 13);
  assert.deepEqual([...f.weeks.filter((w) => w.payroll).map((w) => w.week)], [4, 8, 12]);
  assert.equal(f.weeks[5].tax, 9000);
  assert.equal(f.weeks[3].closing, 40000);
  assert.equal(f.lowest.closing, 31000);
  assert.equal(f.lowest.week, 8);
  assert.equal(f.weeksBelowBuffer, 0);
  assert.equal(f.weeks[12].closing, 40000 + 13 * 4500 - 3 * 18000 - 9000);
});

test("cash flow flags weeks below the buffer", () => {
  const f = T.cashFlow({ opening: 5000, receipts: 1000, payments: 2000, payroll: 0, payrollEvery: 4, tax: 0, taxWeek: 6, buffer: 3000 });
  assert.equal(f.firstBelowBuffer, 3);
  assert.equal(f.weeksBelowBuffer, 11);
});

test("savings: in-house cost with on-costs against a monthly package", () => {
  const cost = T.inHouseCost(20000, 25);
  assert.equal(cost, 25000);
  const s = T.savings(cost, 299);
  assert.equal(s.ours, 3588); assert.equal(s.saving, 21412); assert.equal(s.savingPct, 86);
  assert.equal(T.savings(1000, 299).saving, 0);
});

test("invoice totals with tax, rounded to cents", () => {
  const i = T.invoice([{ qty: 1, price: 15000 }, { qty: 3, price: 333.335 }], 13);
  assert.equal(i.subtotal, 16000.01);
  assert.equal(i.tax, 2080);
  assert.equal(i.total, 18080.01);
  assert.equal(T.invoice([{ qty: 2, price: 50 }], 0).total, 100);
});

test("health score bands and catch-up range", () => {
  assert.equal(T.health([]), null);
  assert.equal(T.health([10, 10, 10, 10]).band, "Healthy");
  assert.deepEqual({ ...T.health([10, 5, 6, 2, 3, 10, 2, 5, 5, 10]) }, { score: 58, band: "Needs attention" });
  assert.equal(T.health([0, 2, 1]).band, "At risk");
  assert.deepEqual({ ...T.catchUp(2, 59, 1.8) }, { low: 210, high: 360 });
  assert.equal(T.catchUp(0, 59, 1), null);
});
