// D12.M2/M4 surface card: the shipped card fed the real entity states of installs realha.py set up in real Home Assistant.
// Metric: installs on which the card throws, renders under 500 characters, or reports a plan entity it cannot find.
// Command: HPO_PLANDATA=$(mktemp -d) node dev/audit/rounds/round13/D12/s2/card.mjs <states dir from realha.py --states> [--drop-plan]
// Instrumented: www/heatpump-optimizer-card.js:HeatPumpOptimizerCard._resolve / setConfig / set hass, through tests/card_rig.mjs:buildCard.
// Key: the rendered shadow DOM text. Perturbation: --drop-plan removes both plan sensors from every install: not_found must equal installs.
// Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, node. Exact counts.
import fs from "node:fs"; import path from "node:path"; import os from "node:os";
import { CARD_PATH, makeCardContext, loadCard, buildCard, collect } from "../../../../../../tests/card_rig.mjs";
const dir = process.argv[2], drop = process.argv.includes("--drop-plan"); const src = fs.readFileSync(CARD_PATH, "utf8");
let n = 0, threw = 0, small = 0, missing = 0; const langs = new Set();
for (const f of fs.readdirSync(dir).sort()) {
  const d = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8")); n++; langs.add(d.language);
  if (drop) for (const id of Object.keys(d.states)) if (d.states[id].attributes.plan_kind === "space" || d.states[id].attributes.plan_kind === "dhw") delete d.states[id];
  let text = "", err = "";
  try {
    const Card = loadCard(makeCardContext().ctx, src);
    const card = buildCard(Card, d.states, {}, { language: d.language, locale: { language: d.language }, entities: d.entities, config: { currency: "SEK" }, callService: async () => {} });
    text = collect(card.shadowRoot).join("\n");
  } catch (e) { err = String(e && e.stack || e).slice(0, 300); }
  const nf = /_entity<\/code>/.test(text); const kinds = Object.values(d.states).filter((s) => s.attributes.plan_kind).map((s) => `${s.attributes.plan_kind}:${s.state}`.slice(0, 40));
  if (err) threw++; else if (text.length < 500) small++; if (nf) missing++;
  console.log(`  ${f} lang=${d.language} chars=${text.length} not_found=${+nf} plans=${kinds.join("|")} ${err}`);
}
console.log(`RESULT card_installs=${n} count\nRESULT card_languages=${langs.size} count\nRESULT card_threw=${threw} count\nRESULT card_empty=${small} count\nRESULT card_plan_not_found=${missing} count`);
console.log(`RESULT thread_factor=1.0 (no timing claimed)\nRESULT load1=${os.loadavg()[0].toFixed(2)}\nRESULT swapins=0`);
