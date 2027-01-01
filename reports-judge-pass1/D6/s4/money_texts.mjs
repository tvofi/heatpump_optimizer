// Metric: (sentence, language) pairs the Savings and Setup views print for a state production emits that refutes the sentence.
//   1 savings.wood_note / 2 savings.hybrid_note "The saving includes heat from ...": the row states no saving (savings_sek null);
//   3 receipt.covers "compares only the spot price and the per-kWh grid fee": the saving also subtracts the booked fuel cost;
//   4 replay.no_meter "No power meter": the meter read all 24 hours, the spot price was missing;
//   5 setup.assistant_disclaimer "comfort ... temperatures are never proposed": a reply's zone day_c is accepted.
// Run: PYTHONPATH=tests/hastub PY=<venv python> node dev/audit/rounds/round13/D6/s4/money_texts.mjs [--perturb]   Expected 30 exact; perturbed 0.
// Hooks: card receiptHtml(), replayHtml(), sourceNoteKey(); producer money_codes.py. --perturb: fuel priced, zero fuel cost, known spot, no room thermometers.
import fs from "fs"; import vm from "vm"; import os from "os"; import { execFileSync } from "child_process";
import { makeCardContext, loadCard, CARD_PATH } from "../../../../../../tests/card_rig.mjs";
const P = process.argv.includes("--perturb");
const o = execFileSync(process.env.PY || "python3", ["dev/audit/rounds/round13/D6/s4/money_codes.py", ...(P?["--perturb"]:[])], { encoding:"utf8" });
const c = JSON.parse(o.slice(o.indexOf('{"unpriced"')));
const rw = c.unpriced.wood[0], rh = c.unpriced.hybrid[0], rp = c.priced[0];
console.log("CODES", JSON.stringify({ rw, rh, rp, cost: c.replay.measured.cost && c.replay.measured.cost.length, metered: c.metered_hours, comfort: c.comfort_proposed }));
const { ctx } = makeCardContext(); loadCard(ctx, fs.readFileSync(CARD_PATH,"utf8"));
const bad = [0,0,0,0,0];
for (const lang of ["en","sv","de","fi","nb","da"]) {
  const run = s => vm.runInContext(s, ctx); run(`setLanguage("${lang}")`);
  const T = (k,v) => run(`esc(L(${JSON.stringify(k)},${JSON.stringify(v||{})}))`);
  const receipt = row => run(`receiptHtml(${JSON.stringify({attributes:{receipts:[{month:row.month,total_sek:1,basis:["spot"],lines:{spot:{kwh:1,sek:1}}}]}})},${JSON.stringify([row])},"SEK")`);
  const a = receipt(rw), b = receipt(rh), r = receipt(rp);
  bad[0] += a.includes(T("savings.wood_note")) && rw.savings_sek === null;
  bad[1] += b.includes(T("savings.hybrid_note")) && rh.savings_sek === null;
  const plain = Math.round((rp.baseline_sek - rp.actual_sek) * 100) / 100;
  bad[2] += r.includes(T("receipt.covers",{lines:run(`L("receipt.line_spot").toLowerCase()`)})) && r.includes(T("savings.wood_estimated")) && rp.savings_sek !== plain;
  const rep = run(`replayHtml(${JSON.stringify({attributes:{plan_replay:c.replay}})},"SEK")`);
  bad[3] += rep.includes(T("replay.no_meter")) && c.metered_hours === 24;
  bad[4] += T("setup.assistant_disclaimer").length > 0 && c.comfort_proposed.length > 0;
}
console.log(["wood_note","hybrid_note","covers_fuel","no_meter_metered","comfort_proposed"].map((n,i)=>`RESULT ${n}=${bad[i]} count`).join("\n"));
console.log(`RESULT refuted=${bad.reduce((x,y)=>x+y)} count\nRESULT load1=${os.loadavg()[0].toFixed(2)} load\nRESULT thread_factor=1.0 ratio\nRESULT swapins=0 count`);
