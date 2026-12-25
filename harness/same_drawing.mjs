// same_drawing.mjs <tree with the rig> <cells.json> <card A> <card B>: cells whose pipes, boxes, labels and crossings differ between two cards. Null: A against A.
import fs from "fs"; import vm from "vm"; import path from "path"; import { pathToFileURL } from "url";
const [tree, cf, a, b] = process.argv.slice(2); const src = [a, b].map((x) => fs.readFileSync(x, "utf8")); process.chdir(tree);
const { makeCardContext } = await import(pathToFileURL(path.resolve("tests/card_rig.mjs")).href); const R = JSON.parse(fs.readFileSync(cf));
const run = (s) => { const rig = makeCardContext(), c = rig.ctx || rig.context; vm.runInContext(s, c); const n = vm.runInContext("processNetwork", c), g = vm.runInContext("processGeometry", c);
  return R.map(({ setup_topology: { plant } }) => { const x = g(plant, n(plant)); return JSON.stringify([x.paths, x.boxes, x.labels, x.crossings, x.width]); }); };
const [A, B, N] = [run(src[0]), run(src[1]), run(src[0])]; const d = (x, y) => x.filter((v, i) => v !== y[i]).length;
console.log(`RESULT cells=${R.length} differ=${d(A, B)} null_differ=${d(A, N)}`);
