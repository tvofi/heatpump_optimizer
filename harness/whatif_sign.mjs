// H1: what-if money range text per sign pattern. cwd = tree root: node /root/judge/whatif_sign.mjs
import fs from "fs";
import path from "path";
const rig = await import(path.resolve("tests/card_rig.mjs"));
const src = fs.readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8");
const { ctx } = rig.makeCardContext();
const Card = rig.loadCard(ctx, src);
const card = rig.buildCard(Card, { [rig.DEFAULT_SPACE]: { state: "ok", attributes: { plan_kind: "space", forecast: [] } } }, { what_if: true });
const strip = (h) => String(h).replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim();
// delta -> monthly_steady_cost_delta (mean price), shifted -> ..._shifted (plan's purchase price)
const run = (name, delta, shifted) => console.log(
  `RESULT case=${name} ends=${delta},${shifted} text="${strip(card.whatIf.summary({ monthly_steady_cost_delta: delta, monthly_steady_cost_delta_shifted: shifted }))}"`);
for (const [n, lo, hi] of [["both_dearer", 3, 18], ["both_cheaper", -18, -3], ["mixed_-18_+3", -18, 3], ["mixed_-3_+18", -3, 18], ["mixed_sym", -10, 10]]) {
  run(n + "/delta=lo", lo, hi);
  run(n + "/delta=hi", hi, lo);
}
// perturbation: move one end of a mixed case to the other end's sign
run("perturb_-18_-3", -18, -3);
run("perturb_+18_+3", 18, 3);
