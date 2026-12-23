// Load the card of tree `root` in a vm with the repo's own DOM stub; returns the vm context with
// every top-level class/const/function of the card reachable through ctx.__get(name).
import vm from "vm";
import fs from "fs";
export async function load(root) {
  process.chdir(root);
  const rig = await import(root + "/tests/card_rig.mjs");
  const c = rig.makeCardContext();
  const context = c.ctx;
  const src = fs.readFileSync(root + "/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8");
  if (!context) throw new Error("rig keys " + Object.keys(c));
  vm.runInContext(src + "\n;globalThis.__get = (n) => eval(n);", context);
  return { context, rig, c, src };
}
