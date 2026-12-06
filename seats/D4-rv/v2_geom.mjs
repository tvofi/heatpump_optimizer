// RV-D4 V2 harness (round 11 schema re-intake, verifier seat RV-D4): independent geometry
// for D4-s1-02 (chart tooltip vs its chart) and D4-s1-04 (plan-editor slot targets).
//
// Metrics (one line each):
//   tip: over EVERY shared step (space & DHW both heating) in the expanded chart, hovered with a
//        real page.mouse.move at that step's centre, count hovers whose visible .tooltip bottom
//        (or top) passes its .chartwrap by >0.5 px; also report the max spill and the tooltip's
//        height minus fitWhy's cap (chartwrap height - 16).
//   slot: every rendered .slot-hit rect, horizontal width in CSS px (getBoundingClientRect), counted
//        under the pointer floor (24 fine / 44 coarse); WCAG 2.5.8 spacing test: a 24 px circle on the
//        undersized target's centre that intersects another target's rect or that target's own
//        circle (if it is also undersized) fails.
// Command (from a tree root):
//   PW=/opt/node-tools/node_modules/playwright PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers \
//     HPO_PLANDATA=<plan_view.py payload> PYTHONPATH=tests/hastub node $HOME/rv-D4/seat/v2_geom.mjs [PERTURB=tip|slot]
// Expected: tip spill count > 0 at the baseline, 0 at main if 123db89390 fixed it (tolerance exact);
//   slot under-floor count > 0 at 375 px, 0 at 768/1280 (tolerance exact).
// SHA: run at c6e70c0b9ca71d907797db0bc0810bc0f5a48e22 (main) and 92d38ecb640bd462f2e19c0814d0f0b7df1ee692 (baseline).
// Machine: Claude Code cloud container, Chromium from /opt/pw-browsers (playwright 1.63.0, rev 1243).
// Thread pin: no BLAS in this harness (node + chromium); thread_factor 1.0. Private temp root: none written.
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW || "playwright");
const REPO = process.cwd();
const rig = await import(pathToFileURL(path.join(REPO, "tests/card_rig.mjs")).href);
const { planStates, DEFAULT_SPACE, DEFAULT_DHW, HOUR } = rig;
const plan = JSON.parse(readFileSync(process.env.HPO_PLANDATA, "utf8"));
const CARD = path.join(REPO, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js");
let src = readFileSync(CARD, "utf8");
const PERT = (process.argv.find((a) => a.startsWith("PERTURB=")) || "").slice(8) || process.env.PERTURB || "";
const sub = (from, to) => { const n = src.split(from).length - 1; if (n !== 1) { console.error(`perturb: ${n} matches for ${from}`); process.exit(2); } src = src.replace(from, to); };
if (PERT === "tip") {
  // Undo the fix direction: fitWhy stops after the .tt-why block (no .tt-reason/.tt-shared trimming).
  if (src.includes('for (const sel of [".tt-reason", ".tt-shared"])')) sub('for (const sel of [".tt-reason", ".tt-shared"])', 'for (const sel of [])');
  else sub('const why = tt.querySelector(".tt-why");', 'const why = tt.querySelector(".tt-why") || tt.querySelector(".tt-reason");');
}
if (PERT === "slot") sub("if (t[p].r <= t[p + 1].l) continue;", "continue;");

const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
const shared = () => {
  const st = planStates(plan);
  const heat = new Set(st[DEFAULT_SPACE].attributes.forecast.filter((p) => Number(p.space_power) > 0.05).map((p) => p.t));
  st[DEFAULT_DHW].attributes.forecast = st[DEFAULT_DHW].attributes.forecast.map((p) => heat.has(p.t) ? { ...p, dhw_power: 1.5 } : p);
  return st;
};
const browser = await chromium.launch();
const out = { tip: {}, slot: {} };
async function cell(width, pointer, states, config) {
  const ctx = await browser.newContext({ viewport: { width, height: 812 }, deviceScaleFactor: 1, colorScheme: "light",
    hasTouch: pointer === "coarse" });
  await ctx.clock.setFixedTime(FROZEN);
  const page = await ctx.newPage();
  await page.setContent("<!doctype html><html><head></head><body></body></html>");
  await page.addScriptTag({ content: src });
  await page.evaluate(([st, cfg]) => {
    const s = document.createElement("style");
    s.textContent = "body{margin:0;padding:0} heatpump-optimizer-card{display:block;width:100%}";
    document.head.appendChild(s);
    const c = document.createElement("heatpump-optimizer-card");
    document.body.appendChild(c);
    c.setConfig({ type: "custom:heatpump-optimizer-card", ...cfg });
    c.hass = { states: st, language: "en", themes: { darkMode: false } };
    c._onCardClick({});
    window.__c = c;
  }, [states, config]);
  await page.waitForTimeout(150);
  const coarse = await page.evaluate(() => matchMedia("(pointer: coarse)").matches);
  return { ctx, page, coarse };
}
for (const width of [375, 768, 1280]) for (const pointer of ["fine", "coarse"]) {
  const key = `${width}/${pointer}`;
  // ---- tip ----
  {
    const st = shared();
    const { ctx, page, coarse } = await cell(width, pointer, st, {});
    const dh = new Set(st[DEFAULT_DHW].attributes.forecast.filter((p) => Number(p.dhw_power) > 0.05).map((p) => p.t));
    const ts = st[DEFAULT_SPACE].attributes.forecast.filter((p) => Number(p.space_power) > 0.05 && dh.has(p.t)).map((p) => Date.parse(p.t));
    const xs = await page.evaluate((ts) => {
      const c = window.__c, root = c.shadowRoot, svgs = [...root.querySelectorAll("dialog[open] svg.chart, dialog[open] .chartwrap svg")];
      const svg = svgs[svgs.length - 1], plot = c._plot;
      if (!svg || !plot) return null;
      const r = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal;
      svg.scrollIntoView({ block: "center" });
      const r2 = svg.getBoundingClientRect();
      return ts.filter((t) => t >= plot.windowStart && t < plot.windowEnd)
        .map((t) => ({ x: r2.left + (plot.scaleX(t + 900000) - vb.x) * r2.width / vb.width, y: r2.top + r2.height * 0.45 }));
    }, ts);
    let n = 0, spill = 0, max = 0, overCap = -1e9, none = 0;
    for (const p of xs || []) {
      if (p.x < 0 || p.x > width) continue;
      await page.mouse.move(p.x, p.y);
      await page.waitForTimeout(30);
      const m = await page.evaluate(() => {
        const t = window.__c.shadowRoot.querySelector(".tooltip:not([hidden])");
        if (!t) return null;
        const b = t.getBoundingClientRect(), w = t.closest(".chartwrap").getBoundingClientRect();
        return { s: Math.max(0, b.bottom - w.bottom, w.top - b.top), over: b.height - (w.height - 16) };
      });
      if (!m) { none++; continue; }
      n++; if (m.s > 0.5) spill++; max = Math.max(max, m.s); overCap = Math.max(overCap, m.over);
    }
    out.tip[key] = { coarse, hovers: n, none, spill, max_px: +max.toFixed(1), max_height_minus_cap: +overCap.toFixed(1), xs: xs ? xs.length : null };
    await ctx.close();
  }
  // ---- slot ----
  for (const [sname, st] of [["plan", planStates(plan)], ["shared", shared()]]) {
    const { ctx, page, coarse } = await cell(width, pointer, st, { what_if: true });
    const r = await page.evaluate((floor) => {
      const hits = [...window.__c.shadowRoot.querySelectorAll("dialog[open] .slot-hit")].map((h) => h.getBoundingClientRect())
        .filter((b) => b.width > 0 && b.height > 0);
      const small = hits.map((b, i) => ({ b, i, w: b.width, h: b.height })).filter((o) => o.w < floor || o.h < floor);
      const cx = (b) => [b.left + b.width / 2, b.top + b.height / 2];
      const distRect = (p, b) => Math.hypot(Math.max(b.left - p[0], 0, p[0] - b.right), Math.max(b.top - p[1], 0, p[1] - b.bottom));
      const smallSet = new Set(small.map((o) => o.i));
      let wcag = 0;
      for (const o of small) {
        const c = cx(o.b);
        const bad = hits.some((b, j) => j !== o.i && (distRect(c, b) < 12 || (smallSet.has(j) && Math.hypot(c[0] - cx(b)[0], c[1] - cx(b)[1]) < 24)));
        if (bad) wcag++;
      }
      return { n: hits.length, under: small.length, wcag, minW: hits.length ? +Math.min(...hits.map((b) => b.width)).toFixed(1) : null };
    }, pointer === "coarse" ? 44 : 24);
    out.slot[`${key}/${sname}`] = { coarse, ...r };
    await ctx.close();
  }
}
await browser.close();
const sum = (o, f) => Object.values(o).reduce((a, v) => a + (v[f] || 0), 0);
for (const [k, v] of Object.entries(out.tip)) console.log(`  tip ${k} ${JSON.stringify(v)}`);
for (const [k, v] of Object.entries(out.slot)) console.log(`  slot ${k} ${JSON.stringify(v)}`);
const R = (k, v) => console.log(`RESULT ${k}=${v}`);
R("perturb", PERT || "none");
R("tip_hovers", sum(out.tip, "hovers"));
R("tip_spill_hovers", sum(out.tip, "spill"));
R("tip_spill_hovers_375", Object.entries(out.tip).filter(([k]) => k.startsWith("375")).reduce((a, [, v]) => a + v.spill, 0));
R("tip_spill_max_px", Math.max(...Object.values(out.tip).map((v) => v.max_px)));
R("slot_targets", sum(out.slot, "n"));
R("slot_under_floor", sum(out.slot, "under"));
R("slot_under_floor_375", Object.entries(out.slot).filter(([k]) => k.startsWith("375")).reduce((a, [, v]) => a + v.under, 0));
R("slot_under_floor_null_768_1280", Object.entries(out.slot).filter(([k]) => !k.startsWith("375")).reduce((a, [, v]) => a + v.under, 0));
R("slot_wcag_fail", sum(out.slot, "wcag"));
R("thread_factor", 1.0);
R("load1", os.loadavg()[0].toFixed(2));
