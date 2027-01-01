#!/usr/bin/env node
// D12.M3 surface harness for custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
// Command: node dev/audit/rounds/round13/D12/s3-twin/d12_s3_card_surface.mjs
// Exercises card instantiation and rendering across empty state, space-only,
// unavailable/unknown entities, multi-entry entity prefix, all qaTopologies,
// layoutCatalogTopo overrides, and all 6 supported languages.
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";
import {
  CARD_PATH,
  CARD_TAG,
  EDITOR_TAG,
  buildCard,
  layoutCatalogTopo,
  loadCard,
  makeCardContext,
  planStates,
  qaTopologies,
  setupSensorStates,
} from "../../../../../../tests/card_rig.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "../../../../../..");
const cardFile = path.join(ROOT, CARD_PATH);
const src = fs.readFileSync(cardFile, "utf8");

function renderText(card) {
  const sr = card.shadowRoot;
  return sr ? String(sr.innerHTML || "") : "";
}

const sampleSlots = [
  { start: "2026-01-15T12:00:00+00:00", end: "2026-01-15T12:30:00+00:00", power_kw: 1.5, price: 1.0, cost: 0.75 },
  { start: "2026-01-15T13:00:00+00:00", end: "2026-01-15T13:30:00+00:00", power_kw: 2.0, price: 1.2, cost: 1.2 },
];
const sampleForecast = [
  { time: "2026-01-15T12:00:00+00:00", power_kw: 1.5, price: 1.0, outdoor_temp: 2.0, indoor_temp: 21.0, dhw_temp: 50.0 },
  { time: "2026-01-15T12:30:00+00:00", power_kw: 0.0, price: 0.8, outdoor_temp: 1.8, indoor_temp: 21.1, dhw_temp: 53.0 },
  { time: "2026-01-15T13:00:00+00:00", power_kw: 2.0, price: 1.2, outdoor_temp: 1.5, indoor_temp: 21.2, dhw_temp: 52.0 },
];
const samplePlan = {
  space_plan: {
    forecast: sampleForecast,
    slots: sampleSlots,
    total_energy_kwh: 1.75,
    total_cost: 1.95,
    active_now: true,
  },
  dhw_plan: {
    forecast: sampleForecast.map((f, i) => ({ ...f, power_kw: i === 1 ? 2.5 : 0.0 })),
    slots: [{ start: "2026-01-15T12:30:00+00:00", end: "2026-01-15T13:00:00+00:00", power_kw: 2.5, price: 0.8, cost: 1.0 }],
    total_energy_kwh: 1.25,
    total_cost: 1.0,
    active_now: false,
  },
};

const cases = [];

function runCase(name, fn) {
  try {
    const out = fn();
    cases.push({ name, ok: out.ok, detail: out.detail });
  } catch (err) {
    cases.push({ name, ok: false, detail: `EXCEPTION:${err.name}:${err.message}` });
  }
}

const { ctx } = makeCardContext();
const okLoad = loadCard(ctx, src);
const Card = ctx.customElements.get(CARD_TAG);
const Editor = ctx.customElements.get(EDITOR_TAG);

runCase("card_registers_elements", () => ({
  ok: Boolean(Card && Editor),
  detail: `card=${Boolean(Card)}|editor=${Boolean(Editor)}|loaded=${Boolean(okLoad)}`,
}));

runCase("card_empty_states", () => {
  const c = buildCard(Card, {}, {});
  const html = renderText(c);
  return { ok: html.length > 0, detail: `len=${html.length}` };
});

runCase("card_space_only_no_dhw_no_solar", () => {
  const st = planStates(samplePlan);
  delete st["sensor.heat_pump_optimizer_plan_dhw_heating"];
  delete st["sensor.heat_pump_optimizer_solar_irradiance"];
  const c = buildCard(Card, st, {});
  const html = renderText(c);
  return { ok: html.length > 0 && !html.includes("NaN") && !html.includes("undefined"), detail: `len=${html.length}|nan=${html.includes("NaN")}|undef=${html.includes("undefined")}` };
});

runCase("card_unavailable_plan_states", () => {
  const st = {
    "sensor.heat_pump_optimizer_plan_space_heating": { state: "unavailable", attributes: {} },
    "sensor.heat_pump_optimizer_plan_dhw_heating": { state: "unknown", attributes: {} },
  };
  const c = buildCard(Card, st, {});
  const html = renderText(c);
  return { ok: html.length > 0 && !html.includes("NaN"), detail: `len=${html.length}|nan=${html.includes("NaN")}` };
});

runCase("card_custom_prefix_entry2", () => {
  const st = planStates(samplePlan, {
    spaceId: "sensor.heat_pump_optimizer_2_plan_space_heating",
    dhwId: "sensor.heat_pump_optimizer_2_plan_dhw_heating",
  });
  const c = buildCard(Card, st, {
    entity: "sensor.heat_pump_optimizer_2_plan_space_heating",
    dhw_entity: "sensor.heat_pump_optimizer_2_plan_dhw_heating",
  });
  const html = renderText(c);
  return { ok: html.length > 0 && !html.includes("NaN"), detail: `len=${html.length}|nan=${html.includes("NaN")}` };
});

runCase("card_setup_editor_all_topologies", () => {
  const topos = qaTopologies();
  const bad = [];
  for (const [k, topo] of Object.entries(topos)) {
    const st = {
      ...setupSensorStates(),
      "sensor.heat_pump_optimizer_setup": { state: "ok", attributes: { setup: topo } },
    };
    const c = buildCard(Card, st, { view: "setup" });
    const html = renderText(c);
    if (!html.length || html.includes("NaN")) bad.push(k);
  }
  return { ok: bad.length === 0, detail: `topos=${Object.keys(topos).length}|bad=${bad.join(",")}` };
});

runCase("card_layout_catalog_overrides", () => {
  const layouts = ["no_valve", "single_tank_valve", "slab_shunt", "two_tank_4way", "valve_upper_direct_slab"];
  const bad = [];
  for (const lay of layouts) {
    const topo = layoutCatalogTopo({ layout: lay });
    const st = {
      ...setupSensorStates(),
      "sensor.heat_pump_optimizer_setup": { state: "ok", attributes: { setup: topo } },
    };
    const c = buildCard(Card, st, { view: "setup" });
    const html = renderText(c);
    if (!html.length || html.includes("NaN")) bad.push(lay);
  }
  return { ok: bad.length === 0, detail: `layouts=${layouts.length}|bad=${bad.join(",")}` };
});

for (const lang of ["da", "de", "en", "fi", "nb", "sv"]) {
  runCase(`card_lang_${lang}`, () => {
    const st = planStates(samplePlan);
    const c = buildCard(Card, st, {}, { language: lang, locale: { language: lang } });
    const html = renderText(c);
    return { ok: html.length > 0 && !html.includes("NaN") && !html.includes("undefined"), detail: `len=${html.length}` };
  });
}

runCase("card_editor_instantiates", () => {
  const ed = new Editor();
  ed.setConfig({ type: `custom:${CARD_TAG}` });
  ed.hass = { states: planStates(samplePlan), language: "en" };
  const html = renderText(ed);
  return { ok: html.length >= 0, detail: `len=${html.length}` };
});

const failed = cases.filter((c) => !c.ok);
for (const c of cases) {
  console.log(`${c.ok ? "PASS" : "FAIL"} ${c.name} ${c.detail}`);
}
console.log(`RESULT card_cases=${cases.length} count`);
console.log(`RESULT card_failed=${failed.length} count`);
process.exit(failed.length === 0 ? 0 : 1);
