// inlet_agree.mjs <tree> <inlet.json>: the card's plumbingDrawn(plant, {pump_inlet}) against the plant the backend publishes once that answer is saved.
// Null: the plant against itself with an empty draft. Compared: the set of pipes (side, from, to), the set of junctions, the drawn paths.
import fs from "fs"; import vm from "vm"; import path from "path"; import { pathToFileURL } from "url";
process.chdir(process.argv[2]); const { makeCardContext } = await import(pathToFileURL(path.resolve("tests/card_rig.mjs")).href);
const rig = makeCardContext(), ctx = rig.ctx || rig.context; vm.runInContext(fs.readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8"), ctx);
const f = (n) => vm.runInContext(n, ctx), R = JSON.parse(fs.readFileSync(process.argv[3]));
const key = (p) => JSON.stringify([p.pipes.map((x) => `${x.side} ${x.from_port}>${x.to_port}`).sort(), p.junctions.map((j) => j.id).sort()]);
const paths = (p) => JSON.stringify(f("processGeometry")(p, f("processNetwork")(p)).paths);
let pipes = 0, drawn = 0, changed = 0, nul = 0; const bad = {};
for (const r of R) { const got = f("plumbingDrawn")(r.plant, { pump_inlet: r.new }); const a = key(got) === key(r.want), b = paths(got) === paths(r.want); pipes += a; drawn += b; changed += paths(r.plant) !== paths(r.want); nul += key(f("plumbingDrawn")(r.plant, {})) === key(r.plant);
  if (!a || !b) { const k = `${r.tanks} -> ${r.new} pipes=${a} drawn=${b}`; (bad[k] = bad[k] || []).push(r.label); } }
console.log(`RESULT cells=${R.length} answer_changes_drawing=${changed} same_pipes=${pipes} same_drawing=${drawn} null_same=${nul}`); for (const [k, v] of Object.entries(bad)) console.log(k, v.length, v[0]);
