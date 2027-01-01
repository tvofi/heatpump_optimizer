// D6-s8 (round 13): how much of the "likely because" hover survives fitWhy in real layout.
// Run: HPO_PLANDATA=<payload json> node dev/audit/rounds/round13/D6/s8/tooltip_fit.mjs   (from the repository root)
// The card is loaded with one in-memory change: every fitWhy call is recorded in window.__fit.
// pageStates, NARRATIVE_ITEMS and THEMES are read out of tests/card_browser.mjs's source, which is not run.
import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
import { HOUR, DEFAULT_SPACE, DEFAULT_DHW, planStates, setupSensorStates, qaTopologies } from "../../../../../../tests/card_rig.mjs";
const { chromium } = createRequire(path.resolve("tests/card_browser.mjs"))("playwright");

const plan = JSON.parse(fs.readFileSync(process.env.HPO_PLANDATA, "utf8"));
const test = fs.readFileSync("tests/card_browser.mjs", "utf8");
const cut = (re) => { const m = re.exec(test); if (!m) throw new Error(`fixture moved: ${re}`); return m[0]; };
const { pageStates, THEMES } = new Function("planStates", "setupSensorStates", "qaTopologies", "DEFAULT_SPACE", "DEFAULT_DHW",
  [/^const NARRATIVE_ITEMS = [\s\S]*?^\];/m, /^const THEMES = [\s\S]*?^\};/m, /^function pageStates\([\s\S]*?^\}/m].map(cut).join("\n") +
  "\nreturn { pageStates, THEMES };")(planStates, setupSensorStates, qaTopologies, DEFAULT_SPACE, DEFAULT_DHW);

const had = "function fitWhy(tt, cap) {";
let src = fs.readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8");
if (src.split(had).length !== 2) throw new Error("fitWhy moved");
src = src.replace(had, `function fitWhy(tt, cap) {
  const n = () => tt.querySelectorAll(".tt-why li").length;
  const before = n(), height = tt.offsetHeight;
  __fitWhy(tt, cap);
  window.__fit.push({ before, after: n(), height, cap });
}
function __fitWhy(tt, cap) {`);

const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
const states = pageStates(plan);
const fc = (id) => states[id].attributes.forecast;
const dhwAt = new Map(fc(DEFAULT_DHW).map((p) => [Date.parse(p.t), p]));
const idle = fc(DEFAULT_SPACE).filter((p) => !(Number(p.space_power) > 0.05) && !(Number(dhwAt.get(Date.parse(p.t))?.dhw_power) > 0.05))
  .map((p) => Date.parse(p.t));

const browser = await chromium.launch();
try {
  const ctx = await browser.newContext({ viewport: { width: 1100, height: 860 }, deviceScaleFactor: 1, colorScheme: "light", reducedMotion: "reduce" });
  await ctx.clock.setFixedTime(FROZEN);
  const page = await ctx.newPage();
  const load = async (w, h, dialog) => {
    await page.setViewportSize({ width: w, height: h });
    await page.goto("about:blank");
    await page.evaluate(() => { window.__fit = []; });
    await page.addScriptTag({ content: src });
    await page.evaluate(([themeCss, st, dialog]) => {
      const style = document.createElement("style");
      style.textContent = `html{${themeCss};background:var(--primary-background-color)}` +
        `body{margin:0;padding:${dialog ? 16 : 10}px;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color)}` +
        `ha-card{display:block;background:var(--card-background-color);border-radius:12px;` +
        `border:1px solid var(--divider-color)}heatpump-optimizer-card{display:block;width:${dialog ? 900 : 400}px}`;
      document.head.appendChild(style);
      const card = document.createElement("heatpump-optimizer-card");
      document.body.appendChild(card);
      card.setConfig({ type: "custom:heatpump-optimizer-card" });
      card.hass = { states: st, language: "en", themes: { darkMode: false } };
      if (dialog) { card._onCardClick({}); card.dialog.page = "plan"; card._render(); }
      window.__card = card;
    }, [THEMES.light, states, dialog]);
    await page.waitForTimeout(250);
    await page.evaluate((dialog) => {
      const all = [...window.__card.shadowRoot.querySelectorAll(dialog ? "dialog[open] .chartwrap svg" : ".chartwrap svg")];
      window.__svg = dialog ? all[all.length - 1] : all[0];
      window.__svg.scrollIntoView({ block: "center" });
    }, dialog);
  };
  // The page coordinates of time `at`, or null when it is outside the drawn window.
  const point = (at) => page.evaluate((at) => {
    const p = window.__card._plot, svg = window.__svg, r = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal;
    if (at < p.windowStart || at > p.windowEnd) return null;
    return { x: r.left + (p.scaleX(at) / vb.width) * r.width, y: r.top + r.height * 0.45 };
  }, at);
  for (const [name, w, h, dialog] of [["dialog-1100x860", 1100, 860, true], ["dialog-1400x900", 1400, 900, true],
    ["dialog-1920x1080", 1920, 1080, true], ["card-400px", 420, 900, false]]) {
    await load(w, h, dialog);
    const steps = [];
    let offWindow = 0;
    for (const t of idle) {
      // 0.45 of the step, not 0.5: the exact middle ties between two samples.
      const at = await point(t + 0.45 * 900000);
      if (!at) { offWindow++; continue; }
      await page.evaluate(() => { window.__fit = []; });
      await page.mouse.move(at.x, at.y);
      const calls = await page.evaluate(() => window.__fit);
      if (!calls.length) throw new Error(`${name}: no fitWhy call at ${new Date(t).toISOString()}`);
      steps.push(calls);
    }
    const first = steps.map((c) => c[0]), all = steps.flat();
    console.log(`RESULT ${name} steps=${steps.length} with_reasons=${first.filter((c) => c.before > 0).length}` +
      ` trimmed=${steps.filter((c) => c[c.length - 1].after < c[0].before).length}` +
      ` max_items=${Math.max(...first.map((c) => c.before))} max_height=${Math.max(...all.map((c) => c.height))}px` +
      ` min_cap=${Math.round(Math.min(...all.map((c) => c.cap)))}px`);
    console.log(`  idle steps in the plan: ${idle.length}; outside the drawn window, not hovered: ${offWindow}; items left after fitWhy: ${Math.min(...steps.map((c) => c[c.length - 1].after))}..${Math.max(...steps.map((c) => c[c.length - 1].after))}`);
  }
  // The repository's "plan-why" target: the dearest idle space-heating step from now, its own offset.
  await load(1100, 860, true);
  const top = Math.max(...fc(DEFAULT_SPACE).map((p) => p.price));
  const dear = fc(DEFAULT_SPACE).find((p) => p.price === top && !(Number(p.space_power) > 0.05) && Date.parse(p.t) >= FROZEN);
  const at = dear && await point(Date.parse(dear.t) + 450000);
  if (!at) console.log("TIP none: no plan-why target");
  else {
    await page.mouse.move(at.x, at.y);
    console.log(`TIP ${await page.evaluate(() => window.__card.shadowRoot.querySelector("dialog[open] .tooltip").innerText)}`);
  }
} finally {
  await browser.close();
}
