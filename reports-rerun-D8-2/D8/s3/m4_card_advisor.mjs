// D8.M4: what the card's Advisor tab says while an advisor sensor is registry-disabled.
//
// metric: silent_advisors = ADVISOR_SUFFIXES/ADVISOR_OPT_IN advisors whose feature is configured, whose sensor is absent
//         (disabled), and which the rendered Advisor tab does not name in any row.
// run: PYTHONPATH=tests/hastub node dev/audit/rounds/round13/D8/s3/m4_card_advisor.mjs [--perturb]
//      --perturb: the valve sensor present (enabled); silent_advisors -> 0 and its row appears
// expected: 1 (valve) of 3, exact. baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; node 22, linux x86_64
// hooks: www/heatpump-optimizer-card.js advisorInboxHtml / advisorRow. key: the rendered tab's text.
import fs from "fs"; import os from "os"; import path from "path";
import { execFileSync } from "child_process";
import { makeCardContext, loadCard, planStates, buildCard, collect, CARD_PATH } from "../../../../../../tests/card_rig.mjs";
const tmp = fs.mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), "d8s3-"));
const out = path.join(tmp, "plandata.json");
execFileSync(process.env.PYTHON || "python3", ["tests/plan_view.py", out], { env: { ...process.env, HPO_PLANDATA: out }, stdio: "ignore" });
const plan = JSON.parse(fs.readFileSync(out, "utf8"));
const src = fs.readFileSync(path.resolve(CARD_PATH), "utf8");
const Card = loadCard(makeCardContext().ctx, src);
const P = "sensor.heat_pump_optimizer";
const topo = { two_zone: true, dhw: true, valve_mode: "manual", buffer: { volume_l: 750, is_store: true, max_temp: 70 },
  wood: { present: true, volume_l: 500 }, edges: [],
  slots: [{ key: "compressor_freq_sensor", label: "f", place: "heat_pump", entity: "sensor.hz", domains: ["sensor"] }] };
const states = planStates(plan);
states[`${P}_plan_space_heating`].attributes.setup_topology = topo;
states[`${P}_sensor_gap_advisor`] = { state: "0", attributes: { gaps: [] } };
const valve = { state: "21.5", attributes: { reason: "cheap hours", configured_target: 23, mixing_valve_mode: "manual", price_ratio: 0.7 } };
if (process.argv.includes("--perturb")) states[`${P}_valve_target_recommendation`] = valve;
const page = (st) => { const c = buildCard(Card, st); c._onCardClick({}); c.dialog.page = "advisor"; c._render();
  const h = collect(c.shadowRoot).join("\n"); return h.slice(h.indexOf('advisor-page"')); };
const text = page(states);
const named = { valve: /valve/i.test(text.replace(/<[^>]*>/g, " ")), wood: /wood/i.test(text.replace(/<[^>]*>/g, " ")), frequency: /frequency/i.test(text.replace(/<[^>]*>/g, " ")) };
console.log(text.replace(/<style[\s\S]*?<\/style>/g, "").replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").slice(0, 900));
const silent = Object.keys(named).filter((k) => !named[k]);
console.log(`RESULT advisors_configured=${Object.keys(named).length} count`);
console.log(`RESULT silent_advisors=${silent.length} count [${silent}]`);
console.log(`RESULT says_nothing_to_do=${/Nothing to do/.test(text) ? 1 : 0} flag`);
console.log(`RESULT apply_valve_action=${/data-act="apply_valve"/.test(text) ? 1 : 0} flag`);
console.log("RESULT thread_factor=1.000 ratio (counts only)");
console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)} load`);
console.log("RESULT swapins=0 count (not measured: counts only)");
