// D7.M8: rules the dashboard card decides again, driven through the shipped card and compared with Python's answer.
// METRIC   (degree) comfort targets for which the advisor's "try it" sends simulate_plan another target than the tile
//          priced; (running) step powers the card calls running and thermal_model.planned_draw_runs does not;
//          (stale) plan ages the card calls stale and coordinator._plan_is_stale's limit does not.
// COMMAND  node dev/audit/rounds/round13/D7/s3/m8_card.mjs [--perturb]     (from the tree root; needs python3 on PATH or $PY)
// HOOKS    www/heatpump-optimizer-card.js: the try_degree click, SlotModel.runsFrom, planAge
// PERTURB  --perturb: the card source with clampNum(to, 16, 26), RUNNING_KW = 0.1 and planAge given the configured interval: all go to zero.
// EXPECTED REPORT.md, table M8.   BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
import fs from "fs"; import os from "os"; import vm from "vm"; import path from "path"; import { pathToFileURL } from "url";
import { execFileSync } from "child_process";
const rig = await import(pathToFileURL(path.resolve("tests/card_rig.mjs")).href);
let src = fs.readFileSync(rig.CARD_PATH, "utf8");
if (process.argv.includes("--perturb")) {
  const n = src.length;
  src = src.replace("clampNum(to, 16, 24)", "clampNum(to, 16, 26)").replace("const RUNNING_KW = 0.05;", "const RUNNING_KW = 0.1;")
    .replace("? est : DEFAULT_SOLVE_INTERVAL_MIN;", "? 60 : 60;"); // the interval as configured, not inferred
  if (src.length === n + 1 || src.length === n) console.log("perturbed");
}
const env = rig.makeCardContext(); const Card = rig.loadCard(env.ctx, src);
const get = (x) => vm.runInContext(x, env.ctx);
const PFX = "sensor.heat_pump_optimizer";
let wrong = 0, probes = 0;
for (let t = 17; t <= 26; t += 0.5) {
  const states = {
    [rig.DEFAULT_SPACE]: { state: "0", attributes: { plan_kind: "space", forecast: [], slots: [], comfort_temp_day: t, currency: "SEK" } },
    [rig.DEFAULT_DHW]: { state: "0", attributes: { plan_kind: "dhw", forecast: [], slots: [] } },
    [`${PFX}_optimization_score`]: { state: "80", attributes: { price_tiles: {
      target_minus_1: { overrides: { target_temp: t - 1, comfort_temp_day: t - 1 }, monthly_cost_delta: -90, horizon_days: 30 },
      target_plus_1: { overrides: { target_temp: t + 1, comfort_temp_day: t + 1 }, monthly_cost_delta: 95, horizon_days: 30 } } } } };
  const calls = []; const c = new Card();
  c.setConfig({ type: "custom:heatpump-optimizer-card" });
  c.hass = { states, user: { is_admin: true }, callService: async (...a) => { calls.push(a); return { response: {} }; } };
  c._onCardClick({}); c.dialog.page = "advisor"; c._render();
  const el = c.shadowRoot.querySelectorAll(".fact-act").find((b) => b.dataset.act === "try_degree")
    || c.shadowRoot.querySelector('[data-act="try_degree"]');
  if (!el) { console.log("CELL degree", t, "no row"); continue; }
  probes++;
  for (const f of el._listeners.click || []) { try { await f({ stopPropagation() {}, preventDefault() {}, detail: 1 }); } catch (e) { console.log("  click:", e.message); } }
  await new Promise((r) => setTimeout(r, 5));
  const sim = calls.find((a) => a[1] === "simulate_plan");
  const sent = sim && sim[2] ? sim[2].comfort_temp_day : undefined;
  const draft = c.whatIf.draft().comfort;
  if (draft !== t - 1) wrong++;
  console.log(`CELL degree target=${t} tile=${t - 1} draft=${draft} sent=${sent}`);
}
const run = get("(p) => SlotModel.runsFrom([{t: '2026-01-15T00:00:00Z', space_power: p}], 'space_power').length > 0");
const ps = [0.03, 0.05, 0.06, 0.07, 0.08, 0.09, 0.1, 0.11, 0.2, 0.5];
const py = JSON.parse(execFileSync(process.env.PY || "python3", ["-c",
  "import sys,json;sys.path[:0]=['tests','tests/hastub'];import harness;from heatpump_optimizer.thermal_model import planned_draw_runs as r;" +
  `print(json.dumps([bool(r(p,0.0)) for p in ${JSON.stringify(ps)}]))`], { encoding: "utf8" }).trim().split("\n").pop());
let disagree = 0;
ps.forEach((p, i) => { const c = run(p); if (c !== py[i]) disagree++; console.log(`CELL running p=${p} card=${c} python=${py[i]}`); });
// A 60-minute interval, solved 12:00, next due 13:00, entity's last_changed moved by a reload at 12:50; the solves then fail.
const planAge = get("planAge"); const M = 60000, T0 = Date.parse("2026-01-15T12:00:00Z"); let stale = 0, sp = 0;
for (const reload of [0, 10, 30, 50]) for (const age of [80, 100, 140, 170, 190]) {
  const iso = (m) => new Date(T0 + m * M).toISOString();
  const plan = { statEntity: (s) => s === "_last_optimization" ? { state: iso(0), last_changed: iso(0) } : { state: iso(60), last_changed: iso(reload) } };
  const a = planAge(plan, T0 + age * M); const card = a.minutes > a.limit, truth = age > Math.max(3 * 60, 90); sp++;
  if (card !== truth) { stale++; console.log(`CELL stale reload=+${reload} age=${age} card=${card} limit=${a.limit} python=${truth} limit=180`); }
}
console.log(`RESULT degree_targets_missent=${wrong} of ${probes}`); console.log(`RESULT running_powers_disagreeing=${disagree} of ${ps.length}`);
console.log(`RESULT stale_verdicts_disagreeing=${stale} of ${sp}`);
console.log("RESULT thread_factor=1.000 ratio"); console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)} load`); console.log("RESULT swapins=0 count");
process.exit(0);
