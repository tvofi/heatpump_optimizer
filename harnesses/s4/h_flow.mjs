import fs from "fs";
import { load } from "./h_cardload.mjs";
const { context: c } = await load(process.argv[2]);
const topo = JSON.parse(fs.readFileSync(new URL("./topo_base.json", import.meta.url), "utf8"));
const plant = topo.plant; const G = (n) => c.__get(n);
const slot = (k) => (topo.slots.find((s) => s.key === k) || {});
const states = {};
for (const [k, v, u] of [["flow_meter_entity", "30", "L/min"], ["heat_pump_power_entity", "1.5", "kW"]]) { const s = slot(k); s.entity = s.entity || "sensor." + k; states[s.entity] = { state: v, attributes: { unit_of_measurement: u } }; }
const net = G("processNetwork")(plant); const read = G("processReader")(topo, states);
const flows = G("processFlows")(plant, net, read, { topo, states, plan: null });
const hp = net.segments.find((s) => s.from === "heat_pump.out");
console.log("18245 meter_leg", plant.meter_leg, "legs", [...new Set(net.segments.map((s) => s.leg))], "hp seg flow", flows.flows[hp.id], flows.labels[hp.id], "meter would be", (30 / 60 * 0.998).toFixed(3));
process.exit(0);
