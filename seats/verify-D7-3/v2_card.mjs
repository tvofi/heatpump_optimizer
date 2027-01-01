// V2 (own) for D7-s3-01, 03, 05. Run from the tree root: node $HOME/verify-D7-3/v2_card.mjs
// Lifts the card's own text (planAge, the click's clamp, the slider's range, RUNNING_KW) by brace matching; no rig.
import fs from "node:fs";
const P = "custom_components/heatpump_optimizer/";
const S = fs.readFileSync(P + "www/heatpump-optimizer-card.js", "utf8");
const cut = (head) => { let i = S.indexOf(head), j = S.indexOf("{", S.indexOf(")", i)), d = 0, k = j; for (;; k++) { if (S[k] === "{") d++; if (S[k] === "}" && --d === 0) break; } return S.slice(i, k + 1); };
const num = (n) => Number(S.match(new RegExp("const " + n + " = ([0-9.]+)"))[1]);
// 01: targets the options accept (16..26 by 0.5), tile prices t-1, click seeds clamp(t-1)
const [, lo, hi] = S.match(/draft\(\)\.comfort = clampNum\(to, (\d+), (\d+)\)/).map(Number);
const sl = S.match(/class="wi-temp" min="(\d+)" max="(\d+)"/).slice(1).map(Number);
let bad = [], off = [];
for (let t = 16; t <= 26; t += 0.5) { const s = Math.min(hi, Math.max(lo, t - 1)); if (s !== t - 1) bad.push(`${t}: tile ${t - 1} -> ${s}`); if (t < sl[0] || t > sl[1]) off.push(t); }
console.log("RESULT 01 missent=%d of 21 [%s]; targets the slider cannot hold=%d [%s]", bad.length, bad.join("; "), off.length, off.join(","));
// 03
const th = num("RUNNING_KW"), py = Number(fs.readFileSync(P + "const.py", "utf8").match(/MIN_RUNNING_DRAW_KW[^=]*= ([0-9.]+)/)[1]);
let n = 0; for (let w = 1; w <= 500; w++) if ((w / 1000 > th) !== (w / 1000 > py)) n++;
console.log("RESULT 03 card=%s python=%s powers 1..500 W judged differently=%d", th, py, n);
// 05: reload at minute r after the last solve, then no solve succeeds; verdict at age a; truth = max(3*interval, 90)
const src = cut("function planAge(");
console.log(src);
const consts = ["PLAN_STALE_INTERVALS", "PLAN_STALE_FLOOR_MIN", "DEFAULT_SOLVE_INTERVAL_MIN"].map(c => `const ${c}=${num(c)};`).join("");
globalThis.__src = consts + src;
{
  const f = new Function(globalThis.__src + ";return planAge;")();
  const MIN = 60000, T0 = 1.8e12; let tot = 0, diff = 0, early = 0, late = 0, ctl = 0; const by = {};
  for (const iv of [15, 30, 45, 60, 90, 120, 180, 240]) for (let r = 0; r < iv; r += Math.max(1, iv / 12)) for (let a = r; a <= 4 * iv + 120; a += 10) {
    const mk = (lc) => ({ statEntity: (k) => k === "_last_optimization" ? { state: new Date(T0).toISOString() } : { state: new Date(T0 + iv * MIN).toISOString(), last_changed: new Date(T0 + lc * MIN).toISOString() } });
    const truth = a > Math.max(3 * iv, 90), g = f(mk(r), T0 + a * MIN), z = f(mk(0), T0 + a * MIN);
    tot++; const c = g.minutes > g.limit; if (c !== truth) { diff++; c ? early++ : late++; by[iv] = (by[iv] || 0) + 1; } if ((z.minutes > z.limit) !== truth) ctl++;
  }
  console.log("RESULT 05 differ=%d of %d (card early=%d, late=%d) per interval %s; null control without a reload=%d", diff, tot, early, late, JSON.stringify(by), ctl);
}
