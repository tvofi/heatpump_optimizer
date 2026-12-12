// Companion to chart_parts.mjs --arm registry (R11-D12-card-chart-parts, P3-G5).
// chart_parts counts a plant when any tank point equals the foreign value 48.5; a plan's own
// tank forecast can carry that value, so its foreign_probe_dhw_present reads 1 on a plant that
// reads nothing foreign. This counts the read itself instead.
// Metric (one line): per DHW presence, the plants whose card resolves the tank probe
//   (PlanSource.statEntity("_dhw_temperature")) to the foreign sensor.vp_dhw_temperature.
// Count key: the shipped card (tests/card_rig.mjs CARD_PATH) over a round-11 D12 cells --dump,
//   perturbed as chart_parts' registry arm does: this integration's *_dhw_temperature and
//   *_lower_floor_temperature dropped where they read non-numeric (registry-disabled), the
//   foreign sensor added. DHW presence from the space plan's setup_topology.dhw.
// Command (repo root): node dev/audit/rounds/round11/D12-survey-p3/foreign_probe_read.mjs <states.json> [--no-foreign]
//   --no-foreign is the null control: the foreign sensor is not added, so both counts are 0.
import fs from "fs";
import path from "path";
const { makeCardContext, loadCard, buildCard, CARD_PATH } = await import(path.resolve("tests/card_rig.mjs"));
const plants = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const addForeign = !process.argv.includes("--no-foreign");
const FOREIGN = "sensor.vp_dhw_temperature";
const src = fs.readFileSync(CARD_PATH, "utf8");
const n = { absent: 0, present: 0, runs: 0 };
for (const [, st0] of Object.entries(plants).sort()) {
  if (!st0) continue;
  const st = JSON.parse(JSON.stringify(st0));
  const sp = Object.values(st).find((v) => v && v.attributes && v.attributes.plan_kind === "space");
  if (!sp || !(sp.attributes.forecast || []).length) continue;
  const topo = sp.attributes.setup_topology || {};
  if (topo.dhw === undefined) continue;
  for (const suf of ["_dhw_temperature", "_lower_floor_temperature"]) {
    const id = `sensor.heat_pump_optimizer${suf}`;
    if (st[id] && !Number.isFinite(Number(st[id].state))) delete st[id];
  }
  if (addForeign) st[FOREIGN] = { state: "48.5", attributes: { device_class: "temperature", unit_of_measurement: "°C" } };
  const { ctx } = makeCardContext();
  const c = buildCard(loadCard(ctx, src), st, {}, {});
  n.runs += 1;
  if (c.plan.statEntity("_dhw_temperature") === st[FOREIGN] && st[FOREIGN]) n[topo.dhw ? "present" : "absent"] += 1;
}
console.log(`RESULT foreign_probe_read_dhw_absent=${n.absent} foreign_probe_read_dhw_present=${n.present} runs=${n.runs} foreign=${addForeign}`);
