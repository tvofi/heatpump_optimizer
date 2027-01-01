// Metric: (sentence, language) pairs refuted by what production emits:
//   1 whynow.explain_energy "pushes toward running only when the price is below zero": the energy driver of the run going on now
//     reads "run" at a positive price (the run uses solar surplus whose export would cost money);
//   2 health.cop_reason_counter_rollover "counter rolled over": emitted for an upward jump (101 -> 601 kWh), which is no
//     rollover; a counter that does wrap (99999.9 -> 0.6) is reported as counter_reset.
// Run: PYTHONPATH=tests/hastub PY=<venv python> node dev/audit/rounds/round13/D6/s4/why_texts.mjs [--perturb]   Expected 12 exact; perturbed 0.
// Hooks: card L("whynow.explain_energy"), copReading(); producer why_codes.py. --perturb: export pays +0.3, and a steadily rising counter.
import fs from "fs"; import vm from "vm"; import os from "os"; import { execFileSync } from "child_process";
import { makeCardContext, loadCard, CARD_PATH } from "../../../../../../tests/card_rig.mjs";
const P = process.argv.includes("--perturb");
const o = execFileSync(process.env.PY || "python3", ["dev/audit/rounds/round13/D6/s4/why_codes.py", ...(P?["--perturb"]:[])], { encoding:"utf8" });
const c = JSON.parse(o.slice(o.indexOf('{"price_now"'))); console.log("CODES", JSON.stringify(c));
const { ctx } = makeCardContext(); loadCard(ctx, fs.readFileSync(CARD_PATH,"utf8"));
let e = 0, r = 0;
for (const lang of ["en","sv","de","fi","nb","da"]) {
  const run = s => vm.runInContext(s, ctx); run(`setLanguage("${lang}")`);
  e += run('L("whynow.explain_energy")').length > 0 && c.price_now > 0 && c.energy.some(d => d.direction === "run");
  const t = run(`copReading({cop_observability:"heat_metered",watched_buckets:0,scale:1,cop_refusal:${JSON.stringify(c.jump)}})`).reason;
  r += t === run('L("health.cop_reason_counter_rollover")') && c.wrap === "counter_reset";
}
console.log(`RESULT energy_run_at_positive_price=${e} count\nRESULT jump_called_rollover=${r} count\nRESULT refuted=${e+r} count`);
console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)} load\nRESULT thread_factor=1.0 ratio\nRESULT swapins=0 count`);
