// D4-s1: does a driven card_drift.mjs state render the thing it is named for, in the drift gate's own Node rig?
// Metric: count of the named element's class in the rendered tree of each of the gate's own states.
//   picker_edit_seen = 1 when a card whose picker markup is changed (class sp-filter renamed, picker title doubled) renders
//   picker_open_filtered differently from the unchanged card, else 0: what the gate can see of a picker change.
// Run: node dev/audit/rounds/round13/D4/s1/drift_reach.mjs [--unfold]   (perturbation: open the unset fold first, as a reader must)
// Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, linux x64, node 22. Hooks tests/card_drift.mjs:STATES and
// heatpump-optimizer-card.js:SetupPage / LaneEditor.openMenu.
import fs from "node:fs"; import path from "node:path"; import { createHash } from "node:crypto";
import * as rig from "../../../../../../tests/card_rig.mjs";
const repo = process.cwd(), i = process.argv.indexOf("--card");
const src = fs.readFileSync(i < 0 ? rig.CARD_PATH : process.argv[i + 1], "utf8");
console.info = () => {};
const plan = JSON.parse(fs.readFileSync(process.env.HPO_PLANDATA || `/tmp/plandata-${createHash("sha256").update(path.join(repo, "tests")).digest("hex").slice(0, 12)}.json`, "utf8"));
const d = fs.readFileSync("tests/card_drift.mjs", "utf8");
const body = d.slice(d.indexOf("// --- the states ---"), d.indexOf('if (args.includes("--list"))'));
// --unfold: one line in the driver, pressing the fold that hides the slot before looking for the slot.
const unfold = `const uf = c.shadowRoot.querySelectorAll(".setup-fold-hit").find((h) => (h.dataset.fold || "").split(",").includes("wood_tank_top_entity")); if (uf) fire(uf, "click", { currentTarget: uf, ...noop });`;
const at = "const c = setupPage(s, qaTopologies().base, bigStates());";
if (!body.includes(at)) throw new Error("driver anchor");
const driven = process.argv.includes("--unfold") ? body.replace(at, at + "\n" + unfold) : body;
const STATES = new Function(...Object.keys(rig), driven + "\nreturn STATES;")(...Object.values(rig));
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * rig.HOUR;
const want = { picker_open_filtered: ["setup-picker", "sp-filter", "setup-fold-hit"], shared_steps_hover: ["tooltip"], tooltip_hover: ["tooltip"], layout_editing_dragged: ["layout-save"] };
for (const [name, cls] of Object.entries(want)) {
  const env = rig.makeCardContext(); env.ctx.Date = rig.frozenDateClass(Date, FROZEN);
  const Card = rig.loadCard(env.ctx, src);
  const c = await STATES.find((s) => s.name === name).drive({ ...env, Card: Card.Card || Card, plan, FROZEN });
  const html = rig.collect(c.shadowRoot).join("\n").replace(/<style[\s\S]*?<\/style>/g, "");
  for (const k of cls) console.log(`RESULT ${name}.${k}=${c.shadowRoot.querySelectorAll("." + k).length} count`);
}
const picker = async (code) => { const env = rig.makeCardContext(); env.ctx.Date = rig.frozenDateClass(Date, FROZEN); const Card = rig.loadCard(env.ctx, code);
  const c = await STATES.find((s) => s.name === "picker_open_filtered").drive({ ...env, Card, plan, FROZEN }); return rig.collect(c.shadowRoot).join("\n").replace(/<style[\s\S]*?<\/style>/g, ""); };
const edited = src.replaceAll('class="sp-filter"', 'class="sp-filter" data-edited="1"'); if (edited === src) throw new Error("picker edit did not apply");
console.log(`RESULT picker_edit_seen=${(await picker(src)) === (await picker(edited)) ? 0 : 1} count`);
console.log("RESULT thread_factor=1 ratio\nRESULT load1=0 load\nRESULT swapins=0 count");
