// usage: node layout.mjs <card before> <card now>: the same helper outputs, then the orders each picks against exhaustive search
import fs from "fs"; import { performance } from "perf_hooks";
const load = (p) => { globalThis.HTMLElement ||= class {}; globalThis.window ||= globalThis; globalThis.customElements = { define() {}, get() { return undefined; } };
  globalThis.document ||= { createElement: () => ({ style: {} }), addEventListener() {} };
  const log = console.info; console.info = () => {}; const o = new Function(fs.readFileSync(p, "utf8") + "\nreturn {layoutArrange,layoutCost,layoutPolylinesCross,layoutPolylineHitsRect}")(); console.info = log; return o; };
const B = load(process.argv[2]), N = load(process.argv[3]);
let seed = 7; const r = (n) => { seed = (seed * 1103515245 + 12345) % 2147483648; return Math.floor(seed / 65536) % n; };
let bad = 0, hits = 0; const P = 200000;
for (let i = 0; i < P; i++) { const pt = () => ({ x: r(12), y: r(12) }); const poly = () => Array.from({ length: 2 + r(3) }, pt); const a = poly(), b = poly(), q = { x: r(9), y: r(9), w: 1 + r(5), h: 1 + r(5) };
  const c0 = B.layoutPolylinesCross(a, b), h0 = B.layoutPolylineHitsRect(a, q); hits += c0 + h0; if (c0 !== N.layoutPolylinesCross(a, b)) bad++; if (h0 !== N.layoutPolylineHitsRect(a, q)) bad++; }
console.log(`helpers: ${2 * P} comparisons on an integer grid (touching and collinear included), ${hits} positive, ${bad} differ`);
const box = (place, col, h) => ({ place, col, w: 200, h });
const cost = (bx, ed, at) => N.layoutCost(bx.map((b) => ({ ...b, x: at[b.place][0], y: at[b.place][1] })), ed);
const tot = {};
for (const wood of [0, 1]) for (const dhw of [0, 1]) for (const n of [1, 2, 3, 4, 5, 6]) for (let k = 0; k < 6; k++) {
  const z = Array.from({ length: n }, (_, i) => `zone_g${i}`), src = z.map(() => (r(2) ? "mixing_valve" : "buffer_tank"));
  const bx = [box("outdoor", 0, 83), box("heat_pump", 0, 60), ...(wood ? [box("wood_tank", 0, 66)] : []), box("mixing_valve", 1, 32), box("buffer_tank", 1, 66), ...(dhw ? [box("dhw_tank", 1, 66)] : []), box("house", 2, 60), ...z.map((q) => box(q, 2, 50 + 16 * r(3)))];
  const ed = [["heat_pump", "buffer_tank"], ["buffer_tank", "mixing_valve"], ...(dhw ? [["heat_pump", "dhw_tank"]] : []), ...(wood ? [["wood_tank", "buffer_tank"]] : []), ...z.map((q, i) => [src[i], q])];
  const f = [1, 1, 2, 6, 24, 120, 720, 5040], orders = f[2 + wood] * f[2 + dhw] * f[n + 1]; if (orders > 9000) continue;
  let t = performance.now(); const b0 = B.layoutArrange(bx, ed); const tb = performance.now() - t; t = performance.now(); const n0 = N.layoutArrange(bx, ed); const tn = performance.now() - t;
  const cb = cost(bx, ed, b0), cn = cost(bx, ed, n0); const s = (tot[n] ||= { houses: 0, worse: 0, moreCrossings: 0, maxExtra: 0, msBefore: 0, msNow: 0, small_differs: 0 });
  s.houses++; if (cn > cb + 1e-9) s.worse++; if (Math.floor(cn) > Math.floor(cb)) s.moreCrossings++; s.maxExtra = Math.max(s.maxExtra, +(cn - cb).toFixed(3)); s.msBefore = Math.max(s.msBefore, Math.round(tb)); s.msNow = Math.max(s.msNow, Math.round(tn));
  if (orders <= 72 && JSON.stringify(b0) !== JSON.stringify(n0)) s.small_differs++; }
console.table(tot);
