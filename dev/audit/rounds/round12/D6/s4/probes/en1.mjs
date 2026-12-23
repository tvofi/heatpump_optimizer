// Card half of en1.py: renders each batch-1 false string with the card's own functions, from backend facts en1.py passes in.
// Run from the export root through en1.py (argv[2] is its JSON of cases); prints 10 PROBE lines. SHA 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";
import vm from "node:vm";

const rig = await import(pathToFileURL(resolve("tests/card_rig.mjs")));
const { ctx } = rig.makeCardContext();
rig.loadCard(ctx, readFileSync(rig.CARD_PATH, "utf8"));
const card = (name) => vm.runInContext(name, ctx);
const L = card("L");
const binary = "binary_sensor.hpo_input_problem";
const stub = (states, attrs) => ({
  resolveEntity: (k) => `sensor.hpo_plan_${k}_heating`,
  stateOf: (id) => states[id] || null,
  statEntity: () => ({ state: "unknown", attributes: attrs }),
});

for (const c of JSON.parse(readFileSync(process.argv[2], "utf8"))) {
  let shown, facts = c.facts;
  if (c.key === "health.pill_ok") {
    const html = card("healthPillHtml")(stub({ [binary]: { state: c.problems.length ? "on" : "off", attributes: { problems: c.problems } } }));
    shown = html.includes(L(c.key));
  } else if (c.key === "process.charging_hot_water") {
    shown = card("processViewHtml")(c.topo, c.states, { dhwActive: c.dhwActive }).includes(L(c.key));
  } else if (c.key === "process.pump_dhw_circulation") {
    const html = card("processViewHtml")(c.topo, {}, {});
    const caveat = html.includes(L("process.typical"));
    shown = html.includes(`>${L(c.key)}<`) && !caveat;
    facts += ` typical_caveat=${caveat}`;
  } else {
    const why = card("healthWaitingWhy")(stub({}, { waiting_for: c.waiting_for }), "savings");
    shown = why === L(c.key);
  }
  console.log(`PROBE ${c.key} arm=${c.arm} misleads=${shown && c.contradicts ? 1 : 0} shown=${shown} ${facts}`);
}
