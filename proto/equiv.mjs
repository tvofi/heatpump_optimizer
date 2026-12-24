// equiv.mjs <base card.js> <prototype card.js> [--perturb <function>]: every touched pure function, both files, same inputs.
// The two files are evaluated in one context shape each; outputs compared as JSON (NaN, undefined and -0 kept apart).
import fs from "node:fs"; import vm from "node:vm";
const [a, b] = process.argv.slice(2); const pi = process.argv.indexOf("--perturb"); const bad = pi > 0 ? process.argv[pi + 1] : null;
function load(file) {
  const g = { console, setTimeout, clearTimeout, URL, Intl, Date, Math, HTMLElement: class {}, navigator: { language: "en" },
    customElements: { define() {}, get() {} }, document: { addEventListener() {}, createElement: () => ({ style: {} }) } };
  g.window = g; g.globalThis = g; g.matchMedia = (q) => { if (g.boom) throw new Error("x"); return { matches: q.includes(g.media || "none") }; };
  const ctx = vm.createContext(g); vm.runInContext(fs.readFileSync(file, "utf8"), ctx);
  return { g, fn: (n) => vm.runInContext(n, ctx) };
}
const A = load(a), B = load(b);
const enc = (v) => JSON.stringify(v, (_k, x) => (x === undefined ? "<undef>" : typeof x === "number" && !Number.isFinite(x) ? `<${x}>` : Object.is(x, -0) ? "<-0>" : x));
const run = (f, args) => { try { return enc(f(...args)); } catch (e) { return `throw ${e.name}`; } };
let n = 0, diff = 0; const rows = [];
function cmp(label, oldName, newName, inputs, distinct = 2) {
  const f = A.fn(oldName); let h = B.fn(newName); if (bad === label) { const real = h; h = (...x) => { const r = real(...x); return typeof r === "number" ? r + 1 : typeof r === "string" ? r + "!" : r === null ? 0 : r === true ? false : null; }; }
  let d = 0; const seen = new Set();
  for (const x of inputs) { const p = run(f, x), q = run(h, x); seen.add(p); n++; if (p !== q) { d++; if (d < 4) console.log("DIFF", label, enc(x), p, q); } }
  diff += d; rows.push([label, inputs.length, seen.size, d]); if (seen.size < distinct) { console.log("VACUOUS", label); diff++; }
}
const raw = [null, undefined, "", " ", 0, -0, 1, -2.5, "3.5", "abc", NaN, Infinity, "Infinity", true, false, [], [4], {}, "0", "1e3"];
const states = [null, undefined, {}, ...raw.map((v) => ({ state: v })), { state: "unavailable" }, { state: "unknown" }, { state: "Unknown" }, { state: "21.4", attributes: { x: 1 } }];
cmp("finiteProbe", "finiteProbe", "readNumber", raw.map((v) => [v]));
cmp("readNumber", "readNumber", "readNumber", raw.map((v) => [v]));
cmp("indoorValue", "indoorValue", "stateNumber", states.map((v) => [v]));
const words = ["", null, undefined, "daily", "Daily ", "everyday", "ALL", "weekdays", "week days", "weekend", " Weekends", "week end", "mo", "Mo-Fr", "fr-mo", "sa,su", "Sa, Su", "mo-fr,su", "xx", "mo,xx", "mo-", "tu-tu", 5, "holiday"];
cmp("daySelector", "daySelector", "daySelector", words.map((v) => [v]));
cmp("daysNamed", "daysNamed", "daysNamed", words.map((v) => [v]));
const w = (start, end, action, days = "daily") => ({ days, start, end, action });
cmp("quietServiceFields", "quietServiceFields", "quietServiceFields", [[], undefined, [w("22:00", "06:00", "silent")], [w("22:00", "06:00", "off")], [w("22:00", "06:00"), w("01:00", "02:00", "off", "weekend"), w("3:00", "4:00", "silent", "Mo")]].flatMap((q) => [0.5, "x", null].map((silentFraction) => [{ quietWindows: q, silentFraction }])));
const now = Date.now(), stamps = []; for (let h = -72; h <= 72; h += 1) stamps.push([new Date(now + h * 3600e3 + 61e3)]);
cmp("fmtExpiry", "fmtExpiry", "fmtExpiry", stamps);
let s = 7; const rnd = () => (s = (s * 48271) % 2147483647) / 2147483647;
const poly = (k) => Array.from({ length: k }, () => ({ x: rnd() * 100, y: rnd() * 100 }));
const lines = [1, 2, 3, 4, 7, 30].flatMap((k) => Array.from({ length: 40 }, () => [poly(k)]));
for (const f of ["steppedLine", "smoothLine", "layoutPolylineLength"]) cmp(f, f, f, lines);
cmp("layoutPolylinesCross", "layoutPolylinesCross", "layoutPolylinesCross", lines.map(([p], i) => [p, lines[(i * 7 + 3) % lines.length][0]]));
cmp("layoutPolylineHitsRect", "layoutPolylineHitsRect", "layoutPolylineHitsRect", lines.map(([p]) => [p, { x: rnd() * 80, y: rnd() * 80, w: 8, h: 8 }]));
const flat = (p) => p.map((q) => [Math.round(q.x), Math.round(q.y)]);
cmp("processChevron", "processChevron", "processChevron", lines.map(([p]) => [flat(p), 10]));
const steps = (p) => flat(p).flatMap(([x, y], i, all) => (i ? [[x, all[i - 1][1]], [x, y]] : [[x, y]]));
cmp("processBridgePaths", "processBridgePaths", "processBridgePaths", lines.map(([p]) => { const q = steps(p), b = q[1] || q[0]; return ["s", q, [{ over: "s", x: Math.round((q[0][0] + b[0]) / 2), y: q[0][1] }, { over: "t", x: 0, y: 0 }], 3]; }));
for (const m of ["none", "coarse", "reduce", "boom"]) for (const f of ["_coarsePointer", "_reducedMotion"]) { for (const c of [A, B]) { c.g.media = m; c.g.boom = m === "boom"; } cmp(`${f}/${m}`, f, f, [[]], 1); }
const spec = ["", "06:00-08:30", "weekdays 06:00-08:30, weekend 08:00-24:00", "Mo 05:30-07:00, Sa,Su 08:00-23:59"];
const proto = (C, name, plan) => C.fn(`(plan) => enc(WhatIfPanel.prototype.${name}.call({ host: { plan } }))`);
for (const c of [A, B]) c.g.enc = enc;
const plans = spec.flatMap((q) => spec.map((o) => ({ stateOf: (i) => i, resolveEntity: () => ({ attributes: { dhw_windows_spec: q, dhw_windows: o } }), attrRaw: (k, d) => (k === "quiet_silent_windows_spec" ? q : k === "quiet_off_windows_spec" ? o : d) })));
for (const m of ["currentDhwWindows", "currentQuietWindows"]) cmp(m, `(plan) => enc(WhatIfPanel.prototype.${m}.call({ host: { plan } }))`, `(plan) => enc(WhatIfPanel.prototype.${m}.call({ host: { plan } }))`, plans.map((p) => [p]));
for (const r of rows) console.log(r[0].padEnd(28), "inputs", r[1], "distinct", r[2], "different", r[3]);
console.log(`RESULT compared=${n} different=${diff}`); process.exit(diff ? 1 : 0);
