// D12-s2-twin card surface probe: minimal, omitted-hardware, all topologies, tibber, open_meteo.
// Run from repo root: node dev/audit/rounds/round13/D12/s2-twin/probe_card.mjs
import fs from "fs";
import {
  CARD_PATH,
  makeCardContext,
  loadCard,
  buildCard,
  planStates,
  qaTopologies,
  layoutCatalogTopo,
  setupSensorStates,
  frozenDateClass,
} from "../../../../../../tests/card_rig.mjs";

const src = fs.readFileSync(CARD_PATH, "utf8");
const baseMs = Date.UTC(2026, 0, 15, 10, 0, 0);

function makePlan({ dhw = false } = {}) {
  const forecast = [];
  const slots = [];
  for (let i = 0; i < 48; i++) {
    const t = new Date(baseMs + i * 1800000).toISOString();
    forecast.push({ t, power_kw: i % 4 === 0 ? 1.5 : 0.0, price: 0.8 + 0.1 * (i % 5), indoor_c: 21.0, outdoor_c: -2.0 });
  }
  slots.push({ start: forecast[0].t, end: forecast[2].t, power_kw: 1.5, energy_kwh: 1.5, cost: 1.2 });
  return {
    space_plan: { forecast, slots, total_energy_kwh: 12.0, total_cost: 10.0, active_now: true },
    dhw_plan: { forecast: dhw ? forecast : [], slots: dhw ? slots : [], total_energy_kwh: dhw ? 3.0 : 0.0, total_cost: dhw ? 2.4 : 0.0, active_now: false },
  };
}

const minimalNoDhwStates = (() => {
  const s = planStates(makePlan({ dhw: false }));
  delete s["sensor.heat_pump_optimizer_plan_dhw_heating"];
  delete s["sensor.heat_pump_optimizer_solar_irradiance"];
  return s;
})();

const scenarios = [
  { name: "empty_states", states: {}, config: {} },
  { name: "minimal_no_dhw_no_solar", states: minimalNoDhwStates, config: {} },
  { name: "dhw_off_empty_series", states: planStates(makePlan({ dhw: false })), config: {} },
  { name: "dhw_only", states: planStates(makePlan({ dhw: true })), config: {} },
  { name: "two_zone_solar_pv", states: planStates(makePlan({ dhw: true })), config: { show_solar: true } },
  { name: "minimal_unavailable", states: { "sensor.heat_pump_optimizer_plan_space_heating": { state: "unavailable", attributes: {} } }, config: {} },
  { name: "setup_states_only", states: setupSensorStates(), config: {} },
];

for (const [k, topo] of Object.entries(qaTopologies())) {
  scenarios.push({
    name: `qa_topo_${k}`,
    states: { ...planStates(makePlan({ dhw: true })), ...(topo.states || {}) },
    config: topo.config || {},
  });
}

for (const layout of ["no_valve", "single_tank_valve", "slab_shunt", "two_tank_4way", "valve_upper_direct_slab"]) {
  const topo = layoutCatalogTopo({ layout });
  scenarios.push({
    name: `layout_${layout}`,
    states: { ...planStates(makePlan()), ...((topo && topo.states) || {}) },
    config: (topo && topo.config) || {},
  });
}

for (const lang of ["da", "de", "en", "fi", "nb", "sv"]) {
  scenarios.push({
    name: `lang_${lang}`,
    states: planStates(makePlan({ dhw: true })),
    config: {},
    hassExtra: { language: lang, locale: { language: lang } },
  });
}

let fails = 0;
for (const sc of scenarios) {
  try {
    const env = makeCardContext();
    env.ctx.Date = frozenDateClass(Date, baseMs);
    loadCard(env.ctx, src);
    const Card = env.ctx.customElements.get("heatpump-optimizer-card");
    const card = buildCard(Card, sc.states, sc.config, sc.hassExtra);
    const html = card.shadowRoot?.innerHTML || card.innerHTML || "";
    const badNaN = /\bNaN\b/.test(html);
    const badUndef = /\bundefined\b/.test(html);
    if (badNaN || badUndef || html.length === 0) {
      console.log(`FLAG ${sc.name}: len=${html.length} NaN=${badNaN} undefined=${badUndef}`);
      fails++;
    } else {
      console.log(`OK ${sc.name}: len=${html.length}`);
    }
  } catch (err) {
    console.log(`FAIL ${sc.name}: ${err.stack || err}`);
    fails++;
  }
}
console.log(`RESULT card_scenarios=${scenarios.length} count`);
console.log(`RESULT card_fails=${fails} count`);
process.exit(0);
