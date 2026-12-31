// D4-s3 instrument check (step D4.M3): does each guarded state of tests/card_drift.mjs reach what its name says?
// METRIC: per state whose driver skips silently when an element is absent, the count of the element the state
// exists to render, in the gate's own rig (tests/card_rig.mjs), with the gate's own STATES block.
// RUN: HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/drift_reach.mjs [--unfold] [--live-svg]
//   --unfold is the perturbation: the driver first opens the fold that hides the slot, as card_browser.mjs does.
//   --live-svg is the second perturbation: the menu opens on the chart as it is after the drag's re-render,
//   not on the detached one the driver captured before it.
// EXPECT: picker_open_filtered=0 and draft_dirty_menu_open=0, every other state >=1 (exact); vacuous_states=2,
//   1 with either flag, 0 with both.
// BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Instrumented symbol: tests/card_drift.mjs:STATES
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../../../../..");
const rig = await import(path.join(root, "tests/card_rig.mjs"));
const src = fs.readFileSync(path.join(root, "tests/card_drift.mjs"), "utf8");
let block = src.slice(src.indexOf("const noop = {"), src.indexOf('if (args.includes("--list"))'));
if (process.argv.includes("--unfold")) {
  const a = 'const hit = c.shadowRoot.querySelectorAll(".setup-hit")\n        .find((h) => h.dataset.key === "wood_tank_top_entity");';
  if (!block.includes(a)) throw new Error("driver text moved");
  block = block.replace(a, 'const fold = c.shadowRoot.querySelectorAll(".setup-fold-hit").find((f) => (f.dataset.fold || "").split(",").includes("wood_tank_top_entity"));\n      if (fold) fire(fold, "click", { currentTarget: fold, ...noop });\n      ' + a);
}
if (process.argv.includes("--live-svg")) {
  const a = "120, 40, svg, false);"; if (!block.includes(a)) throw new Error("driver text moved");
  block = block.replace(a, "120, 40, svgOf(c), false);");
}
const STATES = new Function(...Object.keys(rig), block + "\nreturn STATES;")(...Object.values(rig));
const plan = JSON.parse(fs.readFileSync(process.env.HPO_PLANDATA, "utf8"));
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * rig.HOUR;
const WANT = { score_open: ".score-breakdown", draft_dirty_menu_open: ".slot-menu", whatif_edited: ".wi-win-start",
  layout_editing_dragged: ".layout-undo", layout_editing_tidy: ".layout-tidy", picker_open_filtered: ".sp-filter",
  tooltip_hover: ".tooltip", shared_steps_hover: ".tooltip", history_pending: ".hist-note", history_unavailable: ".hist-note" };
let vacuous = 0;
for (const [name, sel] of Object.entries(WANT)) {
  const r = rig.makeCardContext(); const Card = rig.loadCard(r.ctx, fs.readFileSync(path.join(root, rig.CARD_PATH), "utf8"));
  r.ctx.Date = rig.frozenDateClass(Date, FROZEN);
  const c = await STATES.find((s) => s.name === name).drive({ ...r, Card, FROZEN, plan });
  const n = c.shadowRoot.querySelectorAll(sel).length; if (!n) vacuous += 1; console.log(`RESULT ${name}=${n} count of ${sel}`);
}
console.log(`RESULT vacuous_states=${vacuous} of ${Object.keys(WANT).length}`); console.log("RESULT thread_factor=1 (Node, no BLAS)");
process.exit(0);
