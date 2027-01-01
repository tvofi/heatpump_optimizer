// The card on off-reference houses' own plan payloads (D12.M3).
// Metric: renders that throw, or whose HTML holds NaN, undefined, null or Infinity as text.
// Command: node dev/audit/rounds/round13/D12/s3/card_houses.mjs PLANS.json [--fault]   (PLANS.json: surface_dump.py)
// Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact. Perturbation --fault: the card's own finite guards answer true and
// every number of a plan step is unreadable; the count goes up.
import fs from "node:fs";
import { makeCardContext, loadCard, buildCard, planStates, collect, CARD_PATH } from "../../../../../../tests/card_rig.mjs";
const plans = JSON.parse(fs.readFileSync(process.argv[2], "utf8")), fault = process.argv.includes("--fault");
let bad = 0, n = 0;
for (const [name, h] of Object.entries(plans)) {
  n++; let why = [], len = 0;
  try {
    const plan = h.plan;
    if (fault) for (const k of Object.keys(plan)) for (const f of [...(plan[k].forecast || []), ...(plan[k].slots || []), plan[k]]) for (const q of Object.keys(f)) if (typeof f[q] === "number") f[q] = "unreadable";
    if (!h.dhw && !plan.dhw_plan) plan.dhw_plan = { forecast: [], slots: [] };
    const { ctx } = makeCardContext(); const Card = loadCard(ctx, fault ? fs.readFileSync(CARD_PATH, "utf8").replaceAll("Number.isFinite(", "((v) => true)(") : fs.readFileSync(CARD_PATH, "utf8"));
    const card = buildCard(Card, planStates(plan)); const html = collect(card.shadowRoot).join("\n"); len = html.length;
    why = [...html.matchAll(/>[^<]*\b(NaN|undefined|Infinity)\b[^<]*</g)].map((m) => m[0].slice(0, 80));
  } catch (e) { why = [String(e).slice(0, 200)]; }
  if (why.length) bad++;
  console.log(name, "dhw", h.dhw, "html", len, why.slice(0, 2));
}
console.log(`RESULT card_houses=${n} count\nRESULT card_broken=${bad} count`);
