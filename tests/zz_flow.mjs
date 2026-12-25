import vm from "node:vm"; import { readFileSync } from "node:fs"; import { makeCardContext, loadCard } from "./card_rig.mjs";
const plan = JSON.parse(readFileSync(process.argv[2])); const made = makeCardContext(); const ctx = made.ctx || made;
loadCard(ctx, readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8")); const fn = (n) => vm.runInContext(n, ctx);
const two = JSON.parse(readFileSync("/tmp/two.json"));
const run = (name, topo) => { const net = fn("processNetwork")(topo.plant); const read = { temp: () => null, num: () => null, unit: () => "", on: () => null, duty: () => null, str: () => "", has: () => false, id: () => null };
  const f = fn("processFlows")(topo.plant, net, read, {}); console.log(name, "residual", f.residualMax.toFixed(6), net.segments.filter((s) => /zone/.test(s.to + s.from) || /pump_space/.test(s.from + s.to)).map((s) => `${s.from}>${s.to}=${(f.flows[s.id] || 0).toFixed(3)}`).join("  ")); };
run("two floors, direct slab", two);
for (const c of plan.zone_groups.filter((z) => z.k === 3 || z.k === 5)) run(`${c.k} ${c.layout}`, fn("withZoneGroups")(c.setup_topology, c.zones));
