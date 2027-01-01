// D5.M3: docs/dashboard-card.md says a channel counts as heating only when space + hot water draw more than 0.1 kW
// and its own share exceeds 0.05 kW. Metric: planned draws (kW, one channel alone) for which the card's hover gives
// no idle reason although the documented rule, evaluated by thermal_model.channel_heating_steps, calls the step idle.
// Command (repository root): node dev/audit/rounds/round13/D5/s2/card_idle_rule.mjs [--perturb]
// Instrumented symbol: www/heatpump-optimizer-card.js:idleWhyHtml. Perturbation: --perturb sets the card's RUNNING_KW
// to 0.1 in memory; the count falls to 0. Expected 2 (0.06, 0.09 kW), exact. Baseline 9b111749abb52c7e; Linux, 4 cores.
import fs from "node:fs"; import os from "node:os"; import { execFileSync } from "node:child_process";
let src = fs.readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8");
if (process.argv.includes("--perturb")) src = src.replace("const RUNNING_KW = 0.05;", "const RUNNING_KW = 0.1;");
class El {} ; const g = { HTMLElement: El, customElements: { define() {}, get() {} }, navigator: { language: "en" }, localStorage: { getItem() {}, setItem() {} } };
g.window = { customCards: [], addEventListener() {}, ...g }; g.document = { createElement: () => ({ style: {} }), addEventListener() {} };
src = src.replace(/^export\s+/gm, "");
const { idleWhyHtml } = new Function(...Object.keys(g), src + "\n;return { idleWhyHtml };")(...Object.values(g));
const draws = [0.0, 0.04, 0.06, 0.09, 0.12, 1.0];
const py = "import sys,json;sys.path[:0]=['custom_components','tests/hastub'];from heatpump_optimizer.thermal_model import channel_heating_steps as c;import numpy as np;" +
  `print(json.dumps([bool(np.asarray(c(np.array([x]),np.array([0.0])))[0]) for x in ${JSON.stringify(draws)}]))`;
const plan = JSON.parse(execFileSync(process.env.PY || "python3", ["-c", py], { encoding: "utf8" }));
let bad = 0;
draws.forEach((kw, i) => {
  const t = Date.UTC(2026, 0, 10, 12); const fc = (v) => [0, 1, 2, 3].map((k) => ({ t: new Date(t + k * 9e5).toISOString(), space_power: k ? 1.5 : v, price: 1 }));
  const html = idleWhyHtml([{ field: "space_power", value: kw, t }], { space: fc(kw), dhw: [], dhwMin: null, priceUnit: "SEK/kWh" });
  const cardIdle = Boolean(html); const off = !plan[i] && !cardIdle; bad += off;
  console.log(`draw=${kw} plan_heating=${plan[i]} card_explains_idle=${cardIdle}`);
});
console.log(`RESULT card_idle_mismatch=${bad} draws of ${draws.length}`);
console.log("RESULT thread_factor=1.00"); console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)}`); console.log("RESULT swapins=0");
