// D6.M2 catch-up verifier: the two layout findings and the Fallback pill, in Chromium.
// Metric: esc_not_prevented = of two slots opened with the keyboard, those whose Escape reaches the window with
//   defaultPrevented false AND closes the dialog; wrap_widths = phone widths (of 320,360,390,414) whose enlarged legend wraps
//   (the doc: one sideways row), with the elements the phone rule "ha-card .legend-chips" matches; fallback_pill_in_boost = pill reads Fallback with mode boost and both plans "no plan".
// Command (export root): NODE_PATH=$(npm root -g) node dev/audit/rounds/round12/D6/verify-catchup-m2/verify_card.mjs
import { execFileSync } from "node:child_process"; import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { createRequire } from "node:module"; import { tmpdir } from "node:os"; import path from "node:path"; import { fileURLToPath } from "node:url";
const { chromium } = createRequire(import.meta.url)("playwright");
const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../../../../..");
const { planStates } = await import(path.join(repo, "tests/card_rig.mjs"));
const tmp = mkdtempSync(path.join(tmpdir(), "vcard-")); const f = path.join(tmp, "p.json");
execFileSync("python3", ["tests/plan_view.py"], { cwd: repo, stdio: "ignore", env: { ...process.env, HPO_PLANDATA: f, PYTHONPATH: "tests/hastub" } });
const plan = JSON.parse(readFileSync(f, "utf8")); rmSync(tmp, { recursive: true });
const src = readFileSync(path.join(repo, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"), "utf8");
const b = await chromium.launch();
async function open(w, h, states) {
  const c = await b.newContext({ viewport: { width: w, height: h }, timezoneId: "UTC" }); await c.clock.setFixedTime(Date.parse(plan.space_plan.forecast[0].t));
  const p = await c.newPage(); await p.goto("about:blank"); await p.addScriptTag({ content: src });
  await p.evaluate((s) => { const k = document.createElement("heatpump-optimizer-card"); k.style.display = "block"; document.body.appendChild(k); k.setConfig({ type: "custom:heatpump-optimizer-card" }); k.hass = { states: s, language: "en" }; window.k = k; }, states);
  return p;
}
const S = planStates(plan); let bad = 0; const d = [];
for (const i of [0, 1]) {
  const p = await open(1300, 900, S); await p.locator("button.expand").click(); await p.waitForTimeout(150);
  await p.evaluate((n) => { window.log = []; window.addEventListener("cancel", (e) => window.log.push("cancel"), true);
    window.addEventListener("keydown", (e) => { if (e.key === "Escape") window.ev = e; }, true);
    const h = [...window.k.shadowRoot.querySelectorAll("dialog[open] .slot-hit")]; h[n % h.length].focus(); }, i);
  await p.keyboard.press("Enter"); await p.waitForTimeout(80);
  const menu = await p.evaluate(() => !!window.k.shadowRoot.querySelector(".slot-menu"));
  await p.keyboard.press("Escape"); await p.waitForTimeout(150);
  const r = await p.evaluate(() => ({ prevented: window.ev.defaultPrevented, open: !!window.k.shadowRoot.querySelector("dialog[open]"), focus: window.k.shadowRoot.activeElement?.className?.baseVal ?? window.k.shadowRoot.activeElement?.className ?? null }));
  d.push({ menu, ...r }); bad += menu && !r.prevented && !r.open ? 1 : 0;
}
console.log(`RESULT esc_not_prevented=${bad} of 2 ${JSON.stringify(d)}`);
const w = {};
for (const x of [320, 360, 390, 414, 900]) {
  const p = await open(x, 800, S);
  const m = (sel) => p.evaluate((q) => { const e = window.k.shadowRoot.querySelector(q); return e && [getComputedStyle(e).flexWrap, new Set([...e.children].map((c) => Math.round(c.getBoundingClientRect().top))).size]; }, sel);
  await p.locator("button.expand").click(); await p.waitForTimeout(150);
  w[x] = { ruleMatches: await p.evaluate(() => window.k.shadowRoot.querySelectorAll("ha-card .legend-chips").length), dialog: await m("dialog[open] .legend-chips") };
}
console.log(`RESULT wrap_widths=${[320, 360, 390, 414].filter((x) => w[x].dialog[0] === "wrap").length} of 4 ${JSON.stringify(w)}`);
const N = JSON.parse(JSON.stringify(S)); for (const k of Object.keys(N)) if (N[k].attributes?.plan_kind) { N[k].state = "no plan"; N[k].attributes.forecast = []; delete N[k].attributes.startup; }
N["sensor.heat_pump_optimizer_optimization_mode"] = { state: "boost", attributes: {} };
const p = await open(1000, 800, N); const t = await p.evaluate(() => window.k.shadowRoot.textContent.includes("Fallback: pump's own curve"));
console.log(`RESULT fallback_pill_in_boost=${+t}`); await b.close();
