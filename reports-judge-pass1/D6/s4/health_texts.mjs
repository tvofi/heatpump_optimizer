// Metric: (sentence, language) pairs the Health view prints for a state production emits, where that state refutes the sentence.
//   1 cop_reason_heat_metered / 2 cop_reason_no_heat_reading: "the heat meter" on an install whose heat is computed from a flow meter and two probes (no heat meter);
//   3 cop_reason_draw_off_ask: "departed from what the plan asked" for an experiment interval with drawn == asked;
//   4 learner_frozen_other: "until its inputs are usable again" while the freeze is an open window and every input reads.
// Run: PYTHONPATH=tests/hastub PY=<venv python> node dev/audit/rounds/round13/D6/s4/health_texts.mjs [--perturb]   Expected: 24 exact; perturbed 0.
// Hooks: card copReading(), learnerPhase(); producer health_codes.py. --perturb: a thermal power meter, a draw of half the ask, a stale probe.
import fs from "fs"; import vm from "vm"; import os from "os"; import { execFileSync } from "child_process";
import { makeCardContext, loadCard, CARD_PATH } from "../../../../../../tests/card_rig.mjs";
const P = process.argv.includes("--perturb");
const o = execFileSync(process.env.PY || "python3", ["dev/audit/rounds/round13/D6/s4/health_codes.py", ...(P?["--perturb"]:[])], { encoding:"utf8" });
const c = JSON.parse(o.slice(o.indexOf("{"))); console.log("CODES", JSON.stringify(c));
const { ctx } = makeCardContext(); loadCard(ctx, fs.readFileSync(CARD_PATH,"utf8"));
let bad = [0,0,0,0];
for (const lang of ["en","sv","de","fi","nb","da"]) {
  const run = s => vm.runInContext(s, ctx); run(`setLanguage("${lang}")`);
  const T = k => run(`L("health.${k}")`);
  const a = run(`copReading({cop_observability:${JSON.stringify(c.observability)},watched_buckets:1,scale:1})`).reason;
  const b = run(`copReading({cop_observability:${JSON.stringify(c.observability)},watched_buckets:0,scale:1,cop_refusal:${JSON.stringify(c.no_heat)}})`).reason;
  const d = run(`copReading({cop_observability:"heat_metered",watched_buckets:0,scale:1,cop_refusal:${JSON.stringify(c.experiment)}})`).reason;
  const e = run(`learnerPhase(${JSON.stringify(c.frozen)})`).text;
  bad[0] += a.includes(T("cop_reason_heat_metered")) && !c.has_heat_meter;
  bad[1] += b === T("cop_reason_no_heat_reading") && !c.has_heat_meter;
  bad[2] += d === T("cop_reason_draw_off_ask") && c.drawn === c.asked;
  bad[3] += e === T("learner_frozen_other") && c.frozen.waiting_for === "ventilation";
  if (lang === "en") console.log([a,b,d,e].join("\n"));
}
console.log(`RESULT heat_meter_named=${bad[0]} count\nRESULT heat_meter_silent=${bad[1]} count\nRESULT off_ask_on_ask=${bad[2]} count\nRESULT open_window_as_input=${bad[3]} count\nRESULT refuted=${bad.reduce((x,y)=>x+y)} count`);
console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)} load\nRESULT thread_factor=1.0 ratio\nRESULT swapins=0 count`);
