// Load the card into a vm context (via tests/card_rig.mjs) and evaluate expressions given as argv.
import fs from "fs"; import vm from "vm"; import path from "path";
const root = process.argv.includes("--root") ? process.argv[process.argv.indexOf("--root")+1] : ".";
const rig = await import(path.resolve(root, "tests/card_rig.mjs"));
export async function load(r = root) {
  const ctx = rig.makeCardContext().ctx;
  const src = fs.readFileSync(path.join(r, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"), "utf8");
  vm.runInContext(src, ctx);
  return { ctx, src, ev: (s) => vm.runInContext(s, ctx) };
}
if (process.argv[1].endsWith("load.mjs")) {
  const { ev } = await load();
  for (const a of process.argv.slice(2)) { if (a === "--root" || a === root) continue; try { console.log(a, "=>", JSON.stringify(ev(a))); } catch (e) { console.log(a, "ERR", e.message); } }
}
