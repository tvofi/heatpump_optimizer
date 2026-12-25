import { createRequire } from "node:module"; import { readFileSync } from "node:fs"; import { planStates, DEFAULT_SPACE, setupSensorStates } from "./card_rig.mjs";
const { chromium } = createRequire(import.meta.url)("playwright");
const plan = JSON.parse(readFileSync(process.argv[2])); const [k, page, theme, lang, layout] = process.argv.slice(3); const out = process.argv[8];
const src = process.argv[9] || "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js";
const c = plan.zone_groups.find((z) => z.k === +k && z.layout === (layout || "no_valve"));
const states = { ...setupSensorStates(), ...planStates(plan) };
Object.assign(states[DEFAULT_SPACE].attributes, { setup_topology: c.setup_topology, currency: "SEK", ...(process.env.BARE ? {} : { zones: c.zones, zone_forecast: c.zone_forecast }) });
states["sensor.heat_pump_optimizer_learning_model_status"] = { state: "learning", attributes: { heat_loss_w_per_k: 180, heat_loss: { observable: true, learned: false, samples: 3 }, learner_progress: { house: { phase: "counting", progress: 0.3, samples: 3, eta_days: 5 }, ...c.learner_progress } } };
states["sensor.indoor"] = { state: "20.9", attributes: { unit_of_measurement: "°C" } };
const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1100, height: 1000 }, deviceScaleFactor: 1 });
const errs = []; pg.on("pageerror", (e) => errs.push(String(e))); await pg.clock.setFixedTime(new Date(plan.space_plan.forecast[0].t)); await pg.addScriptTag({ path: src });
await pg.evaluate(([st, dark, lang, view]) => { document.body.style.cssText = `background:${dark ? "#111" : "#fafafa"};font-family:Arial`; const own = view === "process";
  const el = document.createElement(own ? "heatpump-optimizer-process-card" : "heatpump-optimizer-card"); el.style.cssText = "display:block;width:1000px"; document.body.appendChild(el); el.setConfig({ type: "x" });
  el.hass = { states: st, language: lang, themes: { darkMode: dark } }; if (!own) { el._onCardClick({}); el.dialog.page = view; el._render(); } window.__card = el; }, [states, theme === "dark", lang, page]);
await pg.waitForTimeout(300);
if (process.env.HOVER) { const r = await pg.evaluate(() => { const s = [...window.__card.shadowRoot.querySelectorAll("dialog[open] .chartwrap svg")].pop().getBoundingClientRect(); return [s.left + s.width / 2, s.top + s.height / 2]; }); await pg.mouse.move(...r); await pg.waitForTimeout(200); }
await pg.screenshot({ path: out, fullPage: true }); console.log(out, errs.join("|")); await b.close();
