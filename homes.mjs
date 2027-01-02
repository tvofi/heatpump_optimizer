// The homes the family view is drawn for: what Home Assistant holds for each, as the parents' designs name it.
import { readFileSync } from "node:fs";
export const plan = JSON.parse(readFileSync(process.argv[3], "utf8"));
export const T0 = Date.parse(plan.space_plan.forecast[0].t) + 6 * 3600e3;
const at = (h) => new Date(T0 + h * 3600e3).toISOString();
const P = "heat_pump_optimizer_", NAMES = ["Living room", "Bedroom", "Children's bathroom upstairs", "Hall", "Guest room", "Kitchen and dining", "Office", "Utility room"];
export const home = ({ tank = true, groups = 0, paused = false, off = false, asked = false, wish = false } = {}) => {
  const topo = { ...((plan.space_plan || {}).setup_topology || {}), slots: [], groups: NAMES.slice(0, groups).map((name, i) => ({ place: "g" + i, name })) };
  const ask = { asked_temperature: 23, asked_until: at(6), asked_reached_at: at(3.75), scheduled_temperature: 21 }, st = {};
  const put = (id, state, attributes = {}) => { st[id] = { entity_id: id, state, attributes, last_updated: "t" }; };
  put(`sensor.${P}plan_space_heating`, "ok", { ...plan.space_plan, plan_kind: "space", setup_topology: topo });
  put(`sensor.${P}plan_dhw_heating`, "ok", { ...plan.dhw_plan, plan_kind: "dhw" });
  put(`switch.${P}optimizer_active`, off ? "off" : "on", { mode: off ? "off" : "auto" });
  put(`switch.${P}pause`, paused ? "on" : "off", paused ? { finishes_at: at(2) } : {});
  put(`switch.${P}boost_space`, "off"); put(`switch.${P}dhw_boost`, "off");
  put(`sensor.${P}predicted_savings`, "12.34", { unit_of_measurement: "SEK" }); put(`sensor.${P}plan_optimization_score`, "81");
  put(`sensor.${P}all_well`, off || paused ? "off" : "well", off || paused ? {} : { next_day: [19.2, 21.1], ...(tank && { hot_water_ready: at(4) }), heating_next: at(7.5) });
  if (tank) put(`water_heater.${P}hot_water`, off ? "off" : "eco", wish ? { hot_water_by: at(5) } : {});
  for (const w of ["cold", "warm"]) {
    if (!groups) put(`button.${P}too_${w}`, "unknown", asked ? ask : {});
    topo.groups.forEach((g, i) => put(`button.${P}too_${w}_zone_${g.place}`, "unknown", asked && i === 2 ? ask : {}));
  }
  return st;
};
/** name: [states, the button pressed before it is measured] */
export const HOMES = { "one zone, tank": [home()], "one zone, no tank": [home({ tank: false })], "asked and wish": [home({ asked: true, wish: true })], paused: [home({ paused: true })], off: [home({ off: true })],
  "three rooms, asked": [home({ groups: 3, asked: true, wish: true })], "three rooms, pressed": [home({ groups: 3 }), "cold"], "eight rooms, pressed": [home({ groups: 8 }), "cold"], "hot water pressed": [home(), "water"] };
