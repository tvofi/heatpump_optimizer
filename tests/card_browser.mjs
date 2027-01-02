// The real-browser layout lane (issue #96).
//
// card.mjs proves the card builds the right DOM against a hand-written
// stub whose getBoundingClientRect is a constant 900x400 -- so it cannot
// see anything about position, size or visibility. Three layout defects
// reached a user that way: the zoom-limited editing trap (v4.0.5),
// tooltip text overflowing its box (two causes: inherited nowrap plus a
// left-edge-only clamp), and legend chips 0.33px apart that read as one
// chip hiding three traces.
//
// This lane runs the real card in real Chromium and asserts geometry:
// boxes at coordinates, overlaps, contained edges, scroll vs client
// width. It consumes the same plan payload card.mjs does (run
// tests/plan_view.py first; this file resolves the same default).
//
// Own CI job, not a run.sh lane: it needs a browser the other lanes do
// not install, and it is excluded from the closures roster in
// tests/closure.py's NOT_A_TEST for exactly that reason. The closures
// job would have to install Chromium to record it, which buys nothing:
// its dependency closure is the card source, the payload and itself.
//
// B12 (#558): this lane also takes the README hero. CI never writes the
// committed PNG (Chromium raster is not bit-stable across machines).
// Regenerate after a card change that should move the picture:
//
//   HPO_HERO_OUT=docs/img/card/card-plan-chart.png node tests/card_browser.mjs
//
// R9-UI-3 (decision U5): the hero mode generalised into a page-screenshot
// mode. It renders the dashboard tile and each dialog page (Plan, Setup,
// Savings, Advisor, Health, plus plan-why, process card, and valves) from
// the repository fixture in Home Assistant's light and dark themes.
// CI takes the pictures and checks them; HPO_PAGES_OUT writes
// them, and every card group regenerates the pages it changes this way, never
// by hand, for docs/dashboard-card.md:
//
//   HPO_PAGES_OUT=docs/img/card node tests/card_browser.mjs
import { strict as assert } from "node:assert";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";

// createRequire, not a static import. The lane must resolve playwright
// from wherever the CI job or developer put it (a bare `import` would
// demand node_modules inside the repository, which this repo does not
// have and should not grow for one lane).
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
import {
  DEFAULT_SPACE, DHW_SENSOR, dhwHeating, DEFAULT_DHW, HOUR, planStates, setupSensorStates, qaTopologies, withActuals, layoutCatalogTopo,
  namesSlotTarget,
} from "./card_rig.mjs";


const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repo = path.join(__dirname, "..");

// Same plan-payload resolution as tests/card.mjs: argv, HPO_PLANDATA,
// then the per-checkout default plan_view.py writes.
const testsDir = __dirname;
const defaultPath = path.join(
  "/tmp",
  `plandata-${createHash("sha256").update(testsDir).digest("hex").slice(0, 12)}.json`
);
let gridMode = null;
let planPath = process.argv[2] || process.env.HPO_PLANDATA || defaultPath;
if (!existsSync(planPath)) {
  console.error(`FAIL: plan payload ${planPath} not found — run tests/plan_view.py first`);
  process.exit(1);
}
const plan = JSON.parse(readFileSync(planPath, "utf8"));

const CARD_SRC = path.join(repo, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js");
const SOLAR_ID = "sensor.heat_pump_optimizer_solar_irradiance";
const SPACE_ID = "sensor.heat_pump_optimizer_plan_space_heating";
const DHW_ID = "sensor.heat_pump_optimizer_plan_dhw_heating";

let fails = 0;
function check(name, cond, detail = "") {
  console.log((cond ? "  ok  " : "  FAIL") + "  " + name);
  if (!cond) { if (detail) console.log("        " + detail); fails += 1; }
}

// ---- P9 class barrier ------------------------------------------------------
// P9 class barrier (prototype): the rendered-property rules over a state grid.
//
// Every earlier P9 witness in tests/card_browser.mjs is keyed to the instance
// that produced it: a REQUIRED list of five contrast selectors, a unit regex
// that omits SEK/kWh, one hover row. Round 9 found five more instances at
// selectors and states none of them named. This block asserts the PROPERTY
// over every rendered node instead, in every cell of a grid, and a REACH rule
// that fails when the card styles a colour no cell renders. So a new status
// class cannot ship unmeasured by being absent from the grid.
//
// Prototype carried from the round-9 P9 RCA seat (handoff/r9-rca-p9) for F6.3.
// HA's default theme tokens, including the status colours the card reads.
const THEMES = {
  light: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;--secondary-text-color:#727272;
    --text-primary-color:#ffffff;--disabled-text-color:#bdbdbd;--primary-background-color:#fafafa;--secondary-background-color:#e5e5e5;
    --card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
  dark: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#e1e1e1;--secondary-text-color:#9b9b9b;
    --text-primary-color:#ffffff;--disabled-text-color:#6f6f6f;--primary-background-color:#111111;--secondary-background-color:#282828;
    --card-background-color:#1c1c1c;--divider-color:rgba(225,225,225,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
};
const VIEWPORTS = [[375, 812], [768, 1024], [1280, 800]];

function gridStates(plan) {
  const scheduleStates = () => {
    const st = planStates(plan);
    st[DEFAULT_SPACE].attributes.day_start_hour = 7;
    st[DEFAULT_SPACE].attributes.day_end_hour = 22;
    st[DEFAULT_DHW].attributes.dhw_windows = "06:00-08:30, 17:00-22:00";
    return st;
  };
  // describe_setup's output for `cfg`, plant included, as the coordinator publishes it.
  const processTopology = (cfg) => JSON.parse(execFileSync("python3", ["-c",
    "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components'];"
    + "from heatpump_optimizer.topology import describe_setup;print(json.dumps(describe_setup(json.loads(sys.argv[1]))))",
    JSON.stringify(cfg)], { cwd: path.join(path.dirname(fileURLToPath(import.meta.url)), ".."), encoding: "utf8" }));
  const setupStates = (topo, extra) => {
    const st = { ...planStates(plan), ...setupSensorStates(), ...(extra || {}) };
    st[DEFAULT_SPACE].attributes.setup_topology = topo;
    return st;
  };
  // Two sensors sharing a friendly name: the picker must tell them apart.
  const twins = () => {
    const st = {};
    for (let i = 0; i < 40; i++) {
      st[`sensor.zz_probe_${String(i).padStart(3, "0")}`] = { state: "20.0",
        attributes: { unit_of_measurement: "°C", friendly_name: `Probe ${String(i).padStart(3, "0")}` } };
    }
    for (const [id, v] of [["sensor.example", "71.2"], ["sensor.example_2", "48.9"]]) {
      st[id] = { state: v, attributes: { unit_of_measurement: "°C", friendly_name: "Example sensor" } };
    }
    return st;
  };
  const clamped = () => {
    const st = scheduleStates();
    for (const id of [DEFAULT_SPACE, DEFAULT_DHW]) {
      st[id].attributes.dhw_min_temperature = 55; st[id].attributes.dhw_min_temperature_max = 60;
    }
    return st;
  };
  const emptyDay = () => {
    const st = scheduleStates();
    st[DEFAULT_SPACE].attributes.day_end_hour = 0;
    return st;
  };
  const wi = { what_if: true };
  const statStates = () => ({
    "sensor.heat_pump_optimizer_predicted_savings": { state: "12.34", attributes: { unit_of_measurement: "SEK" } },
    "sensor.heat_pump_optimizer_savings_percentage": { state: "8.2", attributes: {} },
    "sensor.heat_pump_optimizer_optimization_score": { state: "82", attributes: { envelope: 62, machine: null, operation: 60, reasons: { machine: "cop_watch_learning" }, envelope_drivers: [{ code: "learned_heat_loss", points: 15.2 }, { code: "thermal_mass", points: -3.1 }], machine_drivers: [], machine_evidence: { required: 20, bands: [{ outdoor_c: -3, hot_water: false, samples: 12 }, { outdoor_c: 0, hot_water: true, samples: 5 }, { outdoor_c: 3, hot_water: false, samples: 4 }, { outdoor_c: -6, hot_water: false, samples: 2 }], refused_frozen: 7 }, operation_drivers: [{ code: "cheap_hours", points: 70.4 }, { code: "dear_hours", points: -10.4 }, { code: "earlier_days", points: 2.4 }] } },
    "sensor.heat_pump_optimizer_plan_narrative": { state: "cheap_price", attributes: {
      lines: ["Most heating is placed in the cheapest hours."], language: "en" } },
  });
  // A graded heat pump carries `cop_shortfall` and no evidence (an ungraded
  // one carries evidence and no driver), so the pump's two renderings need
  // two states: this is the graded one, beside `statStates`' ungraded one.
  const statStatesGradedPump = () => {
    const st = statStates();
    const id = "sensor.heat_pump_optimizer_optimization_score";
    st[id] = { state: "74", attributes: { envelope: 62, machine: 60, operation: 80, envelope_drivers: [{ code: "learned_heat_loss", points: 15.2 }],
      machine_drivers: [{ code: "cop_shortfall", points: -40.0 }], operation_drivers: [{ code: "cheap_hours", points: 30.4 }] } };
    return st;
  };
  // The "typical" lines: a graded pump and a graded Driving row whose drivers
  // all round to nothing read `driver_typical_machine` / `_operation`, and
  // an ungraded pump with no band yet reads `evidence_empty`. Neither fits
  // `statStates` (whose drivers move the grade), so each gets its own state.
  const statStatesTypical = () => {
    const st = statStates();
    const id = "sensor.heat_pump_optimizer_optimization_score";
    st[id] = { state: "70", attributes: { envelope: 62, machine: 60, operation: 80, envelope_drivers: [{ code: "learned_heat_loss", points: 15.2 }],
      machine_drivers: [], operation_drivers: [{ code: "cheap_hours", points: 0 }] } };
    return st;
  };
  const statStatesNoEvidence = () => {
    const st = statStates();
    const id = "sensor.heat_pump_optimizer_optimization_score";
    st[id] = { state: "82", attributes: { envelope: 62, machine: null, operation: 60, reasons: { machine: "cop_watch_learning" },
      envelope_drivers: [{ code: "learned_heat_loss", points: 15.2 }], machine_drivers: [], machine_evidence: { required: 20, bands: [] },
      operation_drivers: [{ code: "cheap_hours", points: 70.4 }] } };
    return st;
  };
  const shared = () => {
    const st = planStates(plan);
    const heating = new Set(st[DEFAULT_SPACE].attributes.forecast.filter((p) => Number(p.space_power) > 0.05).map((p) => p.t));
    st[DEFAULT_DHW].attributes.forecast = st[DEFAULT_DHW].attributes.forecast.map((p) => heating.has(p.t) ? { ...p, dhw_power: 1.5 } : p);
    return st;
  };
  const wood = (fuel) => { const st = planStates(plan); st[DEFAULT_SPACE].attributes.wood_fuel = fuel; return st; };
  const away = ({ sw = false, resolved = false } = {}) => {
    const st = planStates(plan);
    st["switch.heat_pump_optimizer_away"] = { state: sw ? "on" : "off", attributes: {} };
    st["datetime.heat_pump_optimizer_away_return"] = { state: "unknown", attributes: {} };
    st["binary_sensor.heat_pump_optimizer_away_mode"] = { state: resolved ? "on" : "off",
      attributes: { source: resolved && !sw ? "person.alice" : "none" } };
    return st;
  };
  // The boost row (R11-OWNER-BOOST-DURATION): each switch "off" or "on" (an
  // hour into four), the hot-water block and the global boost mode optional.
  const boost = ({ dhw = "off", space = "off", block = false, mode = "auto" } = {}) => {
    const st = planStates(plan);
    const now = Date.now();
    const sw = (m) => m === "on"
      ? { state: "on", attributes: { started_at: new Date(now - HOUR).toISOString(),
        finishes_at: new Date(now + 3 * HOUR).toISOString(), duration: "4:00:00" } }
      : { state: "off", attributes: {} };
    st["switch.heat_pump_optimizer_dhw_boost"] = sw(dhw);
    st["switch.heat_pump_optimizer_boost_space"] = sw(space);
    st["switch.heat_pump_optimizer_block_dhw"] = { state: block ? "on" : "off", attributes: {} };
    st["switch.heat_pump_optimizer_optimizer_active"] = { state: "on", attributes: { mode } };
    return st;
  };
  const override = () => {
    const st = planStates(plan);
    const at = Date.parse(plan.dhw_plan.forecast[0].t) + 11 * HOUR;
    const info = { active: true, expires_at: new Date(at).toISOString(), space_slots: [], dhw_slots: [], released_space: [], released_dhw: [] };
    st[DEFAULT_SPACE].attributes.manual_override = info; st[DEFAULT_DHW].attributes.manual_override = info;
    return st;
  };
  const advisor = () => {
    const st = setupStates(qaTopologies().base);
    st[DEFAULT_SPACE].attributes.sensor_advisor = { basis: "history", candidates: [
      { key: "buffer_tank_temp_entity", label: "Buffer tank temperature", spread_c: 4.13, parameters: ["buffer_cooling_rate"], priced: true },
      { key: "dhw_temp_entity", label: "Hot water temperature", priced: false, reason: "no_clamped_parameter" },
    ] };
    return st;
  };
  // R9-UI-3's status pill: one cell per state the default cells do not
  // reach (the fixture's plan is heating, and override_active is the manual
  // pill), so every tone's colour rule is rendered and measured. The idle
  // cell also carries the indoor sensor, so the fourth tile is measured too.
  const pillIdle = () => {
    const st = planStates(plan);
    for (const id of [DEFAULT_SPACE, DEFAULT_DHW]) st[id].attributes.active_now = false;
    st["sensor.heat_pump_optimizer_indoor_temperature_optimizer"] = { state: "20.9",
      attributes: { device_class: "temperature", unit_of_measurement: "°C" } };
    return st;
  };
  const pillStale = () => {
    const st = planStates(plan);
    const at = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
    st["sensor.heat_pump_optimizer_last_optimization"] = { state: new Date(at - 4 * HOUR).toISOString(), attributes: {} };
    return st;
  };
  const pillFallback = () => {
    const st = planStates(plan);
    for (const [id, kind] of [[DEFAULT_SPACE, "space"], [DEFAULT_DHW, "dhw"]]) {
      st[id] = { state: "no plan", attributes: { plan_kind: kind, friendly_name: st[id].attributes.friendly_name } };
    }
    return st;
  };
  // `ws: true` gives the cell Home Assistant's entity registry, answering this
  // card's plan sensor with a config entry; a cell without it has no registry,
  // so a boost tap reads as one the card cannot scope and is refused.
  const S = (name, o) => ({ name, config: {}, steps: [], service: false, ws: false, ...o });
  return [
    S("status_idle", { states: pillIdle() }),
    S("status_stale", { states: pillStale() }),
    S("status_fallback", { states: pillFallback() }),
    S("live_default", { states: withActuals(planStates(plan)) }),
    S("live_default_expanded", { states: withActuals(planStates(plan)), steps: [["cardClick"]] }),
    S("draft_menu_open", { states: planStates(plan), config: wi, steps: [["cardClick"], ["dragDhw"], ["menuAt", "space", 0.1]] }),
    S("menu_right_edge", { states: planStates(plan), config: wi, steps: [["cardClick"], ["menuAt", "space", 0.97]] }),
    S("menu_right_edge_dhw", { states: planStates(plan), config: wi, steps: [["cardClick"], ["menuAt", "dhw", 0.97]] }),
    S("pin_ok", { states: planStates(plan), config: wi, service: "ok", steps: [["cardClick"], ["dragDhw"], ["clickSel", ".wi-pin"]] }),
    S("pin_fail", { states: planStates(plan), config: wi, service: "fail", steps: [["cardClick"], ["dragDhw"], ["clickSel", ".wi-pin"]] }),
    S("save_confirm", { states: scheduleStates(), config: wi, service: "ok", steps: [["cardClick"], ["setValue", ".wi-day-end", "21:00"], ["clickSel", ".wi-save"]] }),
    S("save_ok", { states: scheduleStates(), config: wi, service: "ok", steps: [["cardClick"], ["setValue", ".wi-day-end", "21:00"], ["clickSel", ".wi-save"], ["clickSel", ".wi-save"]] }),
    S("save_fail", { states: scheduleStates(), config: wi, service: "fail", steps: [["cardClick"], ["setValue", ".wi-day-end", "21:00"], ["clickSel", ".wi-save"], ["clickSel", ".wi-save"]] }),
    S("save_nothing", { states: scheduleStates(), config: wi, service: "ok", steps: [["cardClick"], ["clickSel", ".wi-save"]] }),
    S("day_empty", { states: emptyDay(), config: wi, steps: [["cardClick"]] }),
    S("dhw_clamped", { states: clamped(), config: wi, steps: [["cardClick"], ["lowerCeiling", 50]] }),
    S("no_plan", { states: {} }),
    S("no_plan_expanded", { states: {}, steps: [["open"]] }),
    S("score_open", { states: { ...planStates(plan), ...statStates() }, steps: [["stat", "score"]] }),
    S("score_open_typical", { states: { ...planStates(plan), ...statStatesTypical() }, steps: [["stat", "score"]] }),
    S("score_open_no_evidence", { states: { ...planStates(plan), ...statStatesNoEvidence() }, steps: [["stat", "score"]] }),
    S("score_open_graded_pump", { states: { ...planStates(plan), ...statStatesGradedPump() }, steps: [["stat", "score"]] }),
    S("savings_open", { states: { ...planStates(plan), ...statStates() }, steps: [["stat", "savings"]] }),
    // The chips render only in the expanded dialog (R10-CARD-COLLAPSE).
    S("hidden_series", { states: planStates(plan), config: { series: { outdoor: false, solar: false } }, steps: [["cardClick"], ["chip", "price"]] }),
    // The headline's two folds OPEN, so the rules colouring their bodies are
    // measured (R10-CARD-COLLAPSE); folded, every other cell shows the headers.
    S("folds_open", { states: { ...planStates(plan), ...statStates(),
      "sensor.heat_pump_optimizer_plan_narrative": { state: "cheap_price", attributes: { language: "en",
        items: NARRATIVE_ITEMS, lines: NARRATIVE_ITEMS.map((it) => `${it.reason} line`) } } },
      steps: [["fold", "narrative"], ["fold", "whynow"]] }),
    S("tooltip_hover", { states: planStates(plan), steps: [["cardClick"], ["hover", 5]] }),
    S("override_active", { states: override(), config: wi, steps: [["open"]] }),
    S("wood_alert", { states: wood({ cheaper: true, show_whatif: true, ready: true, slots: [] }) }),
    // R11-SEAM-card moved three status notes from inline style to rules, so
    // the colour reach measures them. They are the space-blocked banner, the
    // history line (a recorder that answers nothing for the window panned
    // into), and the savings month withheld under the meter floor.
    S("space_blocked", { states: (() => { const st = planStates(plan); st[DEFAULT_SPACE].attributes.space_blocked = true; return st; })() }),
    S("history_unavailable", { states: planStates(plan), steps: [["cardClick"], ["history", 6]] }),
    S("wood_lane", { states: wood({ cheaper: false, show_whatif: true, ready: true, slots: [{ start: plan.space_plan.forecast[0].t,
      end: plan.space_plan.forecast[Math.min(4, plan.space_plan.forecast.length - 1)].t, source: "detected" }] }) }),
    // The boost row: its pills with the block and boost-mode lines, a tapped
    // pill's busy fill, a tap the card cannot scope to its entry (refused on
    // the row), and two countdowns with their bars and actions.
    S("boost_off", { states: boost({ block: true, mode: "boost" }) }),
    S("boost_starting", { states: boost(), service: "ok", ws: true, steps: [["clickSel", ".boost-pill"]] }),
    S("boost_no_entry", { states: boost(), service: "ok", steps: [["clickSel", ".boost-pill"]] }),
    S("boost_running", { states: boost({ dhw: "on", space: "on" }) }),
    S("away_return", { states: away({ sw: true }), steps: [["cardClick"]] }),
    S("away_status", { states: away({ resolved: true }), steps: [["cardClick"]] }),
    S("setup_two_tank", { states: setupStates(qaTopologies().twoTank), steps: [["cardClick"], ["page", "setup"]] }),
    // The setup tab's Process mode (R11-OWNER-SETUP-PROCESS-VIEW): the owner's
    // reference cell and the no-buffer cell, drawn from describe_setup's plant.
    ...[["process_owner", { topology_layout: "two_tank_4way", two_zone_mode: "on", mixing_valve_mode: "manual",
      wood_furnace_enabled: true, wood_tank_top_entity: "sensor.w", buffer_tank_volume: 300.0, dhw_enabled: true,
      tank_coupling: "joined", pump_inlet: "joining_pipe", dhw_wood_coil_enabled: true,
      heat_pump_switch_entity: "switch.pv_hp", heat_pump_power_entity: "sensor.pv_hp_power",
      flow_meter_entity: "sensor.pv_flow", house_flow_meter_entity: "sensor.pv_house_flow",
      buffer_tank_temp_entity: "sensor.pv_buf",
      wood_tank_bottom_entity: "sensor.pv_wb", dhw_temp_entity: "sensor.pv_dhw",
      indoor_temp_entity: "sensor.pv_in", lower_floor_temp_entity: "sensor.pv_in2",
      external_heat_entity: "binary_sensor.pv_burning", space_circulation_pump_entity: "switch.pv_pump" },
      { "switch.pv_hp": { state: "on", attributes: {} },
        "sensor.pv_hp_power": { state: "2.0", attributes: { unit_of_measurement: "kW" } },
        "sensor.pv_flow": { state: "12.0", attributes: { unit_of_measurement: "L/min" } },
        "sensor.pv_house_flow": { state: "10.0", attributes: { unit_of_measurement: "L/min" } },
        "sensor.pv_buf": { state: "46", attributes: { unit_of_measurement: "°C" } },
        "sensor.w": { state: "72", attributes: { unit_of_measurement: "°C" } },
        "sensor.pv_wb": { state: "40", attributes: { unit_of_measurement: "°C" } },
        "sensor.pv_dhw": { state: "52", attributes: { unit_of_measurement: "°C" } },
        "sensor.pv_in": { state: "21.2", attributes: { unit_of_measurement: "°C" } },
        "sensor.pv_in2": { state: "20.4", attributes: { unit_of_measurement: "°C" } },
        "binary_sensor.pv_burning": { state: "on", attributes: {} },
        "switch.pv_pump": { state: "on", attributes: {} } }, false],
    ["process_no_buffer", { topology_layout: "no_valve", dhw_enabled: true, heat_pump_switch_entity: "switch.pv_hp_off",
      heat_pump_fault_entity: "binary_sensor.pv_fault" },
      { "switch.pv_hp_off": { state: "off", attributes: {} },
        "binary_sensor.pv_fault": { state: "on", attributes: {} } }, false],
    ["process_dhw_charge", { topology_layout: "two_tank_4way", two_zone_mode: "on", mixing_valve_mode: "manual",
      wood_furnace_enabled: true, buffer_tank_volume: 300.0, dhw_enabled: true,
      heat_pump_switch_entity: "switch.pv_hp", heat_pump_power_entity: "sensor.pv_hp_power",
      heat_pump_supply_temp_entity: "sensor.pv_sup", dhw_temp_entity: "sensor.pv_dhw" },
      { "switch.pv_hp": { state: "on", attributes: {} },
        "sensor.pv_hp_power": { state: "2.4", attributes: { unit_of_measurement: "kW" } },
        "sensor.pv_sup": { state: "56", attributes: { unit_of_measurement: "°C" } },
        "sensor.pv_dhw": { state: "44", attributes: { unit_of_measurement: "°C" } } }, true]].map(([name, cfg, extra, dhwActive]) => {
      const states = setupStates(processTopology(cfg), extra);
      if (dhwActive) states[DHW_SENSOR] = dhwHeating(true);
      return S(name, { states, steps: [["cardClick"], ["page", "setup"], ["clickSel", '[data-setup-view="process"]']] });
    }),
    S("advisor_page", { states: advisor(), steps: [["cardClick"], ["page", "advisor"]] }),
    S("health_page", { states: healthPageStates(pageStates(plan), Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR),
      steps: [["cardClick"], ["page", "health"]] }),
    S("savings_page", { states: { ...planStates(plan), "sensor.heat_pump_optimizer_plan_monthly_savings": { state: "8.1",
      attributes: { unit_of_measurement: "SEK", savings_months: [
        { month: "2026-01", baseline_sek: 900, actual_sek: 820, savings_sek: 80, savings_pct: 8.9, estimated: true },
        { month: "2025-12", baseline_sek: 700, actual_sek: 712, savings_sek: -12, savings_pct: -1.7 }] } } },
      steps: [["cardClick"], ["page", "savings"]] }),
    S("savings_page_wood", { states: { ...wood({ cheaper: false, show_whatif: true, ready: true, slots: [] }),
      "sensor.heat_pump_optimizer_plan_monthly_savings": { state: "8.1", attributes: { unit_of_measurement: "SEK", savings_months: [
        { month: "2026-01", baseline_sek: 900, actual_sek: 820, savings_sek: 80, savings_pct: 8.9, saving_wood_cost: "estimated" },
        { month: "2025-12", baseline_sek: 700, actual_sek: 712, savings_sek: null, savings_pct: null, old_basis: true, saving_wood_cost: "not_counted" }] } } },
      steps: [["cardClick"], ["page", "savings"]] }),
    S("savings_page_scenario", { states: { ...planStates(plan), "sensor.heat_pump_optimizer_plan_monthly_savings": { state: "8.1",
      attributes: { unit_of_measurement: "SEK", scenario_savings: { label: "Fixed price", status: "currency_mismatch" }, savings_months: [
        { month: "2026-01", baseline_sek: 900, actual_sek: 820, savings_sek: 80, savings_pct: 8.9, scenario_savings_sek: 40, scenario_savings_pct: 4.4 }] } } },
      steps: [["cardClick"], ["page", "savings"]] }),
    S("savings_page_floor", { states: { ...planStates(plan), "sensor.heat_pump_optimizer_plan_monthly_savings": { state: "8.1",
      attributes: { unit_of_measurement: "SEK", savings_months: [
        { month: "2025-12", baseline_sek: 700, actual_sek: 712, savings_sek: null, savings_pct: null, below_meter_floor: true }] } } },
      steps: [["cardClick"], ["page", "savings"]] }),
    S("estimated_price_hover", { states: (() => { const st = planStates(plan);
      for (const id of [DEFAULT_SPACE, DEFAULT_DHW]) st[id].attributes.forecast = st[id].attributes.forecast.map((p) => ({ ...p, price_known: false }));
      return st; })(), steps: [["cardClick"], ["hover", 3]] }),
    S("shared_steps_hover", { states: shared(), steps: [["cardClick"], ["hoverShared"]] }),
    S("view_limit", { states: planStates(plan), config: wi, steps: [["cardClick"], ["zoom", 0.25]] }),
    S("layout_editing", { states: setupStates(layoutCatalogTopo()), steps: [["cardClick"], ["page", "setup"], ["clickSel", ".layout-edit-toggle"]] }),
    S("setup_clear_armed", { states: setupStates(qaTopologies().base), steps: [["cardClick"], ["page", "setup"], ["armClear"]] }),
    // The folded block OPEN: the unset rows it stands for, drawn in the
    // muted voice the rule that sets their colour has to be measured on
    // (R10-UX-SETUP).
    S("setup_unset_open", { states: setupStates(qaTopologies().coil), steps: [["cardClick"], ["page", "setup"], ["openUnset", "dhw_temp_entity"]] }),
    S("picker_twins", { states: setupStates(qaTopologies().base, twins()), steps: [["cardClick"], ["page", "setup"], ["picker", "example"]] }),
  ];
}

/** The structured items behind the fixture's five narrative lines (R9-UX-8),
 * as narrative.build orders them: by spend, then the idle hours. */
const NARRATIVE_ITEMS = [
  { reason: "cheap_price", kwh: 28.6, sek: 17.76, hours: 8 },
  { reason: "terminal_value", kwh: 6.0, sek: 4.68, hours: 3 },
  { reason: "dhw_window", kwh: 2.5, sek: 4.32, hours: 1 },
  { reason: "dhw_preheat", kwh: 4.0, sek: 3.88, hours: 2 },
  { reason: "idle", kwh: 0, sek: 0, hours: 19.5 },
];

/** The fixture behind the page screenshots: the plan, the headline and
 * indoor sensors, the setup topology, an advisor ranking and two months of
 * savings, so no page renders its empty state. */
function pageStates(plan) {
  const st = { ...planStates(plan), ...setupSensorStates() };
  st[DEFAULT_SPACE].attributes.setup_topology = qaTopologies().base;
  st[DEFAULT_SPACE].attributes.sensor_advisor = { basis: "history", candidates: [
    { key: "buffer_tank_temp_entity", label: "Buffer tank temperature", spread_c: 4.13, parameters: ["buffer_cooling_rate"], priced: true },
    { key: "lower_floor_temp_entity", label: "Lower floor temperature", spread_c: 1.62, parameters: ["lower_floor_loss"], priced: true },
    { key: "dhw_temp_entity", label: "Hot water temperature", priced: false, reason: "no_clamped_parameter" },
  ] };
  // The advisor inbox (R9-UX-2): the three default-on advisors, with the
  // money the page ranks by. The values are examples, as the page's own
  // copy says "≈".
  Object.assign(st, {
    "sensor.heat_pump_optimizer_sensor_gap_advisor": { state: "40", attributes: {
      top_slot: "lower_floor_temp_entity", gaps: [{ key: "lower_floor_temp_entity",
        label: "Lower floor temperature", empty: true, sek_per_month: 40 }] } },
    "sensor.heat_pump_optimizer_dhw_setpoint_advisor": { state: "48", attributes: {
      current_setpoint: 55, recommended_setpoint: 48, covers_heaviest_window: true,
      candidates: [[48, 9.0], [50, 9.4], [52, 9.9], [54, 10.5], [56, 11.2], [58, 12.0],
        [60, 12.9]].map(([setpoint, cost_per_day]) =>
        ({ setpoint, cost_per_day, meets_heaviest_window: true })) } },
    "sensor.heat_pump_optimizer_valve_target_recommendation": { state: "21.5", attributes: {
      reason: "cheap hours", configured_target: 21, mixing_valve_mode: "manual" } },
  });
  Object.assign(st, {
    "sensor.heat_pump_optimizer_indoor_temperature_optimizer": { state: "20.9",
      attributes: { device_class: "temperature", unit_of_measurement: "°C" } },
    "sensor.heat_pump_optimizer_predicted_savings": { state: "12.34", attributes: { unit_of_measurement: "SEK" } },
    "sensor.heat_pump_optimizer_savings_percentage": { state: "8.2", attributes: {} },
    "sensor.heat_pump_optimizer_optimization_score": { state: "82", attributes: {
      envelope: 90, machine: 75,
      price_tiles: {
        target_minus_1: { overrides: { target_temp: 20 }, monthly_cost_delta: -90 },
        target_plus_1: { overrides: { target_temp: 22 }, monthly_cost_delta: 95 } } } },
    // R9-UX-1: every line the headline shows. These are narrative.render's
    // English lines for plan_view.py's plan (narrative.build over the two
    // published forecasts, 15-minute steps, SEK), so the page shows what an
    // install with this plan would read.
    "sensor.heat_pump_optimizer_plan_narrative": { state: "cheap_price", attributes: {
      lines: ["28.6 kWh in the cheapest hours for 17.76 SEK",
        "leaving the house warm past the horizon: 6.0 kWh (4.68 SEK)",
        "hot water needed now: 2.5 kWh (4.32 SEK)",
        "charging the tank while electricity is cheap: 4.0 kWh (3.88 SEK)",
        "idle for 19.5 h"], language: "en", items: NARRATIVE_ITEMS } },
    "sensor.heat_pump_optimizer_plan_monthly_savings": { state: "8.1", attributes: { unit_of_measurement: "SEK", savings_months: [
      { month: "2026-01", baseline_sek: 900, actual_sek: 820, savings_sek: 80, savings_pct: 8.9, estimated: true },
      { month: "2025-12", baseline_sek: 700, actual_sek: 712, savings_sek: -12, savings_pct: -1.7 }] } },
  });
  return st;
}

/** The own-text contrast unit, run IN the page (serialized by
 * `contrastKitScript`): every element that owns a visible text node in
 * `scope`, its computed colour composited over and measured against the first
 * opaque background up its tree, crossing shadow hosts. SVG text is out (its
 * paint is `fill`, its surface a sibling shape). One copy, read by
 * `themeMismatch` and `themeLiveSwitch`. */
function hpoContrastKit() {
  const rgba = (s) => (s.match(/[\d.]+/g) || []).map(Number);
  const lum = ([r, g, b]) => [r, g, b].map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; })
    .reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
  const ratio = (fg, bg) => { const [l1, l2] = [lum(fg), lum(bg)].sort((a, b) => b - a); return (l1 + 0.05) / (l2 + 0.05); };
  const bgOf = (el) => {
    for (let e = el; e; e = e.parentElement || (e.getRootNode() && e.getRootNode().host)) {
      const c = rgba(getComputedStyle(e).backgroundColor);
      if (c.length === 3 || (c.length === 4 && c[3] === 1)) return c;
    }
    return [255, 255, 255];
  };
  const sweep = (scope, label, skipDialog) => {
    const runs = {};
    const low = [];
    let seen = 0;
    for (const el of scope ? scope.querySelectorAll("*") : []) {
      if (el.closest("svg") || (skipDialog && el.closest("dialog"))) continue;
      const own = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
      if (!own || !el.getClientRects().length) continue;
      const cs = getComputedStyle(el);
      if (cs.visibility !== "visible") continue;
      const bg = bgOf(el);
      const c4 = rgba(cs.color);
      const a = c4.length === 4 ? c4[3] : 1;
      const fg = c4.slice(0, 3).map((v, i) => v * a + bg[i] * (1 - a));
      const r = ratio(fg, bg);
      const key = `${el.tagName.toLowerCase()}${el.classList.length ? "." + [...el.classList].join(".") : ""}`;
      runs[key] = (runs[key] || 0) + 1;
      seen++;
      if (r < 4.5) low.push(`${label} ${key} ${r.toFixed(2)}:1`);
    }
    return { seen, runs, low };
  };
  return { rgba, ratio, bgOf, sweep };
}
const contrastKitScript = { content: hpoContrastKit.toString() };

/** The receipt and the replay on a phone: figures whole, hours apart, in the longest languages and on a 12-hour clock. */
async function receiptOnPhone({ browser, check, plan }) {
  const st = pageStates(plan), EUR = (k) => k / 10;
  delete st["sensor.heat_pump_optimizer_plan_monthly_savings"];
  st["sensor.heat_pump_optimizer_monthly_savings"] = { state: "10", attributes: { unit_of_measurement: "EUR",
    savings_months: [{ month: "2026-01", baseline_sek: 80, actual_sek: 65.2, savings_sek: 14.8, savings_pct: 18.5 }],
    receipts: [{ month: "2026-01", lines: { spot: { kwh: 1238, sek: EUR(498) }, grid_fee: { kwh: 1238, sek: EUR(74) }, capacity: { kwh: 0, sek: EUR(40) } },
      basis: ["spot", "grid_fee", "capacity"], total_sek: EUR(612), capacity_peak_kw: 5.8, compressor_starts: 212, reasons: {} }],
    plan_replay: { start: "2026-02-14T00:05:00+01:00", step_minutes: 15, room: Array(97).fill(21), cost: Array.from({ length: 97 }, (_, i) => i / 20),
      measured: { t: [6, 12, 24], room: [20.7, 20.4, 20], cost: [1, 2, 5] } } } };
  const seen = [];
  // Whatever font the machine has, its figures are set as wide as Roboto's, so the slack is one number everywhere.
  for (const [language, width] of [360, 320].flatMap((w) => ["en", "sv", "de", "fi", "nb", "da"].map((l) => [l, w]))) {
    const ctx = await browser.newContext({ viewport: { width, height: 1000 }, deviceScaleFactor: 1 });
    await ctx.clock.setFixedTime(Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR);
    const page = await ctx.newPage();
    await page.setContent(`<!doctype html><style>html{${THEMES.light}}body{margin:0;padding:8px;font-family:Roboto,sans-serif;font-size-adjust:ch-width 0.5615}</style>`);
    await page.addScriptTag({ path: CARD_SRC });
    seen.push({ language, width, ...await page.evaluate(([states, language]) => {
      const c = document.createElement("heatpump-optimizer-card");
      document.body.appendChild(c);
      c.setConfig({ type: "custom:heatpump-optimizer-card" });
      c.hass = { states, language, themes: { darkMode: false } };
      c._onCardClick({});
      c.dialog.page = "savings";
      c._render();
      const body = c.shadowRoot.querySelector("dialog[open] .dlg-body"), edge = body.getBoundingClientRect().left + body.clientWidth, range = document.createRange();
      const ink = (e) => { range.selectNodeContents(e); return range; };
      const cells = [...body.querySelectorAll(".receipt-table .num")].filter((e) => e.textContent.trim());
      // The least width the table can take: what is left beside it holds for a wider font too.
      const table = body.querySelector(".receipt-table"), width = table.style.width;
      table.style.width = "1px";
      const slack = Math.round(body.clientWidth - parseFloat(getComputedStyle(body).paddingLeft) - table.getBoundingClientRect().width);
      table.style.width = width;
      const ticks = [...body.querySelectorAll(".replay > svg text")].slice(-5).map((e) => e.getBoundingClientRect());
      return { cells: cells.length, slack, cut: cells.filter((e) => ink(e).getBoundingClientRect().right > edge + 0.5).map((e) => e.textContent),
        parted: cells.filter((e) => { const at = e.textContent.search(/\d\s\S+$/); if (at < 0) return false; range.setStart(e.firstChild, at); range.setEnd(e.firstChild, e.textContent.length); return range.getClientRects().length > 1; }).map((e) => e.textContent),
        gap: Math.min(...ticks.slice(1).map((r, i) => r.left - ticks[i].right)) };
    }, [st, language]) });
    await ctx.close();
  }
  check("D4-s3-06 on a phone of 360 and of 320 px the receipt cuts no figure and parts no amount or energy from its unit, and the replay's hours stand apart",
    seen.every((s) => s.cells >= 9 && s.slack >= 8 && !s.cut.length && !s.parted.length && s.gap > 4), JSON.stringify(seen));
}

/** Everything step 2 of the house card lines up, in one fixture: both window lists, a wood fire, a
 * return time, three boosts, a receipt with reasons, a scenario that cannot be read, unpriced sensors. */
function alignStates(plan) {
  const st = { ...pageStates(plan) };
  const at = Date.parse(plan.dhw_plan.forecast[0].t), iso = (h) => new Date(at + h * HOUR).toISOString();
  for (const id of [DEFAULT_SPACE, DEFAULT_DHW]) {
    st[id] = { ...st[id], attributes: { ...st[id].attributes, day_start_hour: 7, day_end_hour: 22,
      comfort_temp_day: 21, dhw_min_temperature: 45, dhw_min_temperature_max: 50, dhw_setpoint: 55,
      dhw_windows_spec: "Mo-Fr 06:00-08:30, 17:00-22:00", quiet_silent_windows_spec: "22:00-06:00",
      quiet_off_windows_spec: "12:00-13:00", quiet_silent_not_enforced: true, silent_mode_power_fraction: 0.8,
      wood_fuel: { ready: true, cheaper: true, show_whatif: true, slots: [] } } };
  }
  const space = st[DEFAULT_SPACE].attributes;
  space.forecast = space.forecast.map((p, i) => ({ ...p, price_known: i < 40 }));
  space.sensor_advisor = { ...space.sensor_advisor, candidates: [...space.sensor_advisor.candidates,
    { key: "heat_pump_power_entity", label: "Heat pump power", priced: false, reason: "no_clamped_parameter" },
    { key: "flow_meter_entity", label: "Flow meter", priced: false, reason: "no_clamped_parameter" }] };
  st["switch.heat_pump_optimizer_away"] = { state: "on", attributes: {} };
  st["datetime.heat_pump_optimizer_away_return"] = { state: iso(30), attributes: {} };
  st["binary_sensor.heat_pump_optimizer_away_mode"] = { state: "on", attributes: { source: "none" } };
  for (const id of ["dhw_boost", "boost_space", "block_space", "block_dhw"]) st[`switch.heat_pump_optimizer_${id}`] = { state: "off", attributes: {} };
  st["sensor.heat_pump_optimizer_plan_monthly_savings"] = { state: "80", attributes: { unit_of_measurement: "SEK",
    scenario_savings: { label: "Fixed price", status: "currency_mismatch" },
    savings_months: [["2026-01", 9000, 8200, 800], ["2025-12", 7000, 7120, -120]].map(([month, b, a, s]) => ({ month,
      baseline_sek: b, actual_sek: a, savings_sek: s, savings_pct: s / b * 100, scenario_savings_sek: s / 2, scenario_savings_pct: 4.4 })),
    receipts: [{ month: "2026-01", lines: { spot: { kwh: 1238, sek: 498 }, grid_fee: { kwh: 1238, sek: 74 } }, basis: ["spot", "grid_fee"],
      total_sek: 572, compressor_starts: 212, reasons: { cheap_price: { kwh: 800, sek: 300 }, terminal_value: { kwh: 200, sek: 9.5 }, dhw_window: { kwh: 200, sek: 98 } } }],
    plan_replay: { start: "2026-02-14T00:05:00+01:00", step_minutes: 15, room: Array(97).fill(21), cost: Array.from({ length: 97 }, (_, i) => i / 20),
      measured: { t: [6, 12, 24], room: [20.7, 20.4, 20], cost: [1, 2, 5] } } } };
  return st;
}

/** `alignStates` with the Health page's stale input and learners beside it. */
function alignedEverywhere(plan) {
  const grid = alignStates(plan), SAVED = "sensor.heat_pump_optimizer_plan_monthly_savings";
  return { ...healthPageStates(grid, Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR), [SAVED]: grid[SAVED] };
}

/** One view of a card on `st`: the dashboard ("tile") or a page of the enlarged view, with two wood fires drafted. */
async function mountAligned(page, { st, language, view, keep = false }) {
  if (!keep) {
    await page.goto("about:blank");
    await page.setContent(`<!doctype html><style>html{${THEMES.light}}body{margin:0;padding:8px;font-family:Roboto,sans-serif}</style>`);
    await page.addScriptTag({ path: CARD_SRC });
    await page.evaluate(([states, language]) => {
      // Home Assistant's own ha-card is a block.
      customElements.define("ha-card", class extends HTMLElement { connectedCallback() { this.style.display = "block"; } });
      const c = document.createElement("heatpump-optimizer-card");
      document.body.appendChild(c);
      c.setConfig({ type: "custom:heatpump-optimizer-card", what_if: true });
      c.hass = { states, language, user: { is_admin: true }, themes: { darkMode: false } };
    }, [st, language]);
  }
  if (view !== "tile") await page.evaluate((view) => {
    const c = document.querySelector("heatpump-optimizer-card");
    if (!c.dialog.expanded) c._onCardClick({});
    c.dialog.page = view;
    if (view === "plan") c.whatIf.draft().woodSlots = [1, 3].map((h) => ({ start: new Date(Date.now() + h * 36e5).toISOString(), end: new Date(Date.now() + (h + 1) * 36e5).toISOString(), liters: 50 }));
    c.renderForced();
  }, view);
  await page.waitForTimeout(40);
}

/** Run IN the page: what of the open view does not stand on the one grid. */
function gridFaults([view, floor]) {
  const c = document.querySelector("heatpump-optimizer-card"), root = c.shadowRoot, out = [];
  const near = (a, b) => Math.abs(a - b) <= 1, box = (e) => e.getBoundingClientRect();
  const dlg = root.querySelector("dialog[open]"), scope = dlg || root.querySelector("ha-card");
  const all = (sel, from = scope) => [...from.querySelectorAll(sel)].filter((e) => e.getClientRects().length && !(!dlg && e.closest("dialog")));
  const name = (e) => (typeof e.className === "string" && e.className.trim().split(/\s+/).join(".")) || e.tagName.toLowerCase();
  // A block's edge is where its surface starts, or where its content does when it has none.
  const edges = (e) => {
    const r = box(e), s = getComputedStyle(e), px = (k) => parseFloat(s[k]) || 0;
    const ground = (s.backgroundColor !== "rgba(0, 0, 0, 0)" && s.backgroundColor !== "transparent") || px("borderLeftWidth") > 0;
    const inner = r.left + e.clientLeft + e.clientWidth; // without the room a scrollbar keeps
    return ground ? [r.left, r.right] : [r.left + px("paddingLeft"), (e.clientWidth ? inner : r.right) - px("paddingRight")];
  };
  const body = dlg && dlg.querySelector(".dlg-body");
  if (body) {
    const left = box(body).left + parseFloat(getComputedStyle(body).paddingLeft), right = box(body).left + body.clientWidth;
    if (body.scrollWidth > body.clientWidth) out.push(`the page scrolls sideways by ${body.scrollWidth - body.clientWidth} px for ${[...body.querySelectorAll("*")].filter((e) => e.getBoundingClientRect().right > right + 1).slice(-1).map((e) => e.className || e.tagName)}`);
    const flat = (e) => (/(^| )(setup-page|whatif|wi-section)( |$)/.test(e.className) ? [...e.children].flatMap(flat) : [e]);
    const blocks = [...[...body.children].flatMap(flat), dlg.querySelector(".dlg-head"), dlg.querySelector(".legend-chips")]
      .filter((e) => e && e.tagName !== "STYLE" && e.getClientRects().length && !/^(inline|flex-start)/.test(getComputedStyle(e).display) && e.tagName !== "BUTTON");
    for (const e of blocks) {
      const [l, r] = edges(e);
      if (!near(l, left)) out.push(`${name(e)} starts ${(l - left).toFixed(1)} px off the page's left edge`);
      if (r > right + 1) out.push(`${name(e)} ends ${(r - right).toFixed(1)} px past the page's right edge`);
    }
    for (const sel of [".dlg-head", ".chartwrap", ".boost-strip", ".wi-slots", ".health-row", ".fact-inbox-row", ".fact-row"]) for (const e of all(sel)) {
      const r = edges(e)[1];
      if (e.closest(".health-cols, .health-inputs") ? false : !near(r, right)) out.push(`${name(e)} ends ${(right - r).toFixed(1)} px before the page's right edge`);
    }
    const [head, cross] = [".dlg-head .title", ".close"].map((sel) => box(dlg.querySelector(sel)));
    if (cross.top >= head.bottom || cross.bottom <= head.top) out.push("the close button is not on the title's row");
    if (!near(box(dlg.querySelector(".close")).right, right)) out.push(`the close button ends ${(right - box(dlg.querySelector(".close")).right).toFixed(1)} px before the page's right edge`);
  } else {
    const [left, right] = edges(scope.querySelector(".chartwrap"));
    for (const e of all(".header, .tiles, .headline, .boost-strip, .legend, .chartwrap")) {
      const [l, r] = edges(e);
      if (!near(l, left) || !near(r, right)) out.push(`${name(e)} stands at ${(l - left).toFixed(1)}/${(r - right).toFixed(1)} px off the chart's edges`);
    }
  }
  const one = (what, els, sides = ["left", "right"]) => {
    for (const side of sides) if (els.some((e) => !near(box(e)[side], box(els[0])[side]))) out.push(`${what}: ${side} ${els.map((e) => box(e)[side].toFixed(1)).join(", ")}`);
  };
  if (view === "plan") {
    one("heating hours", all(".wi-day-start, .wi-day-end"));
    one("the temperature sliders", all(".wi-temp, .wi-dhw-min"));
    for (const [list, rows, days, start, end, cut] of [["hot water windows", ".wi-window", ".wi-window .wi-win-days", ".wi-win-start", ".wi-win-end", ".wi-remove"],
      ["silent windows", ".wi-quiet-window", ".wi-quiet-days", ".wi-quiet-start", ".wi-quiet-end", ".wi-quiet-remove"]]) {
      if (all(rows).length < 2) out.push(`${list}: ${all(rows).length} rows drawn`);
      for (const sel of [days, start, end, cut]) one(`${list} ${sel}`, all(sel));
      for (const row of all(rows)) {
        const [d, s, e, x] = [days, start, end, cut].map((sel) => box(row.querySelector(sel.split(" ").pop())));
        if (!near(s.width, e.width)) out.push(`${list}: start ${s.width.toFixed(1)} and end ${e.width.toFixed(1)} px wide`);
        if (!near(d.left, s.left) || !near(d.right, e.right)) out.push(`${list}: the days do not span the times`);
        if (d.bottom > s.top + 1) out.push(`${list}: the days are beside the times`);
        if (!near(x.right, box(row).right) || x.left < d.right) out.push(`${list}: the remove button is not in its own column`);
      }
    }
    one("silent action and days", all(".wi-quiet-action, .wi-quiet-days"));
    one("the power slider ends with its rows", [...all(".wi-quiet-frac")].map((e) => e.closest(".wi-field")).concat(all(".wi-quiet-window")));
    for (const e of all("input[type=time], input[type=datetime-local]")) {
      const has = box(e).width;
      e.style.width = "max-content";
      const needs = box(e).width;
      e.style.width = "";
      if (has < needs - 1) out.push(`${name(e) || e.type} is ${has.toFixed(0)} px wide and its text needs ${needs.toFixed(0)}`);
    }
    if (all(".wi-wood-slot").length < 2) out.push("no two wood fires drawn");
    for (const sel of [".wi-wood-start", ".wi-wood-end", ".wi-wood-liters", ".wi-remove-wood"]) one(`wood fires ${sel}`, all(sel));
    const look = (e) => { const s = getComputedStyle(e); return ["backgroundColor", "borderRadius", "fontSize", "fontFamily", "borderTopWidth", "borderTopColor", "color"].map((k) => s[k]).join("|"); };
    const model = look(scope.querySelector(".wi-day-start"));
    for (const e of all(".away-strip input:not([type=checkbox]), .whatif input:not([type=range]), .whatif select")) if (look(e) !== model) out.push(`${name(e) || e.type} looks ${look(e)}, the time field ${model}`);
  }
  if (view === "savings") {
    one("the receipt's bars", all(".rb-track"));
    for (const e of all(".receipt-bar > span:first-child")) {
      const words = document.createRange(); words.selectNodeContents(e);
      const over = words.getBoundingClientRect().right - box(e.nextElementSibling).left;
      if (over > 0) out.push(`a reason runs ${over.toFixed(1)} px into its bar`);
    }
    for (const t of all(".savings-table")) {
      const w = t.parentElement, s = getComputedStyle(w);
      const [first, last] = [t.rows[0].cells[0], t.rows[0].cells[t.rows[0].cells.length - 1]].map((e) => getComputedStyle(e));
      if (parseFloat(first.paddingLeft) || parseFloat(last.paddingRight) > 1) out.push("a table's text stands inside the page's edges");
      if (!/auto|scroll/.test(s.overflowX) || w === body) out.push("a table has no scroll box of its own");
      else if (w.scrollWidth > w.clientWidth + 1 && (w.tabIndex !== 0 || !w.getAttribute("aria-label"))) out.push("a table's scroll box is out of the keyboard's reach or has no name");
    }
    const cs = (e) => { const s = getComputedStyle(e); return [s.fontSize, s.padding, s.borderRadius, s.borderLeftWidth, s.borderLeftStyle, s.borderLeftColor, s.backgroundColor].join("|"); };
    const note = document.createElement("div");
    note.className = "space-blocked-alert"; body.appendChild(note);
    const want = cs(note), banner = all(".savings-scenario-banner")[0]; note.remove();
    if (!banner || cs(banner) !== want) out.push(`the scenario notice looks ${banner && cs(banner)}, the chart's ${want}`);
    for (const m of all(".sv-mag")) { const v = box(m.parentElement.querySelector(".sv-val")); if (box(m).top < v.bottom - 3) out.push("a month's bar runs behind its digits"); }
  }
  if (view === "advisor") {
    const unpriced = all(".fact-row").filter((e) => /^\D{8}/.test(e.querySelector(".fact-value").textContent.trim()));
    if (unpriced.length < 3) out.push(`${unpriced.length} unpriced rows drawn`);
    for (const e of unpriced) if (e.scrollWidth > e.clientWidth + 1) out.push(`an unpriced row overflows by ${e.scrollWidth - e.clientWidth} px`);
    if (new Set(unpriced.map((e) => getComputedStyle(e.querySelector(".fact-value")).fontSize)).size > 1) out.push("the unpriced rows differ in size");
  }
  if (view === "advisor" && body.clientWidth <= 600) one("the advice's amounts", all(".fact-inbox-row .fact-value"), ["left"]);
  if (view === "advisor" && body.clientWidth > 700) {
    one("the advice's amounts", all(".fact-inbox-row .fact-value"), ["right"]);
    one("the advice's buttons", all(".fact-inbox-row .fact-act"));
  }
  if (view === "health") {
    if (all(".model-bar").length < 2) out.push("no two learners drawn");
    one("the learners' bars", all(".model-bar"));
  }
  for (const e of all("button, input, select, textarea, summary, [role=button]")) {
    const t = e.type === "checkbox" ? e.closest("label") || e : e, r = box(t);
    if (e.closest("svg")) continue;
    if (r.height < floor - 0.5 || (e.type !== "range" && r.width < floor - 0.5)) out.push(`${name(e)} ${r.width.toFixed(0)}x${r.height.toFixed(0)} px, under ${floor}`);
  }
  if (view === "tile" || view === "plan") {
    const svg = scope.querySelector(".chartwrap > svg"), S = box(svg);
    if (S.width - 2 > 0) {
      const panels = all(".panel", svg).map(box), lanes = all(".lane", svg).map(box), names = all("text.lane-label", svg).map(box);
      if (panels.some((p) => Math.abs(S.right - p.right) > 2)) out.push(`the plot ends ${(S.right - panels[0].right).toFixed(1)} px before the chart does`);
      const ink = all("text", svg).map((e) => [e.textContent, box(e)]);
      for (const [t, r] of ink) if (r.left < S.left - 10 || r.right > S.right + 1) out.push(`"${t}" is cut at the chart's edge`);
      const first = Math.min(...ink.map(([, r]) => r.left)) - S.left;
      if (first > 8) out.push(`the chart's numbers start ${first.toFixed(1)} px in`);
      if (!names.length || names.length !== lanes.length) out.push(`${names.length} lane names for ${lanes.length} lanes`);
      names.forEach((n, i) => {
        if (!lanes[i]) return;
        if (n.bottom > lanes[i].top + 2) out.push(`lane name ${i} stands on its bar`);
        if (i && n.top < lanes[i - 1].bottom - 2) out.push(`lane name ${i} stands on the bar above`);
        if (!near(n.left, panels[0].left)) out.push(`lane name ${i} starts ${(n.left - panels[0].left).toFixed(1)} px off the plot`);
      });
      for (const sel of ["text.now-temp", "text.estimated-label"]) {
        const e = svg.querySelector(sel);
        if (!e) out.push(`${sel} is not drawn`);
        else if (panels.some((p) => box(e).top < p.bottom - 2 && box(e).bottom > p.top + 2)) out.push(`${sel} stands in the plot, where the curves cross it`);
      }
      ink.forEach(([t, a], i) => { for (const [u, b] of ink.slice(i + 1)) {
        const w = Math.min(a.right, b.right) - Math.max(a.left, b.left), h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (w > 1 && h > Math.min(a.height, b.height) * 0.4) out.push(`"${t}" and "${u}" overlap`);
      } });
    }
  }
  return [...new Set(out)];
}

/** One grid (R13-CARD-HOUSE step 2): every block between the same two edges, every list of fields in
 * columns, every control at the target floor, every wide table in its own scroll box, no chart label on
 * ink. In all six languages at the widths of a small phone, a phone, a wide column and a desktop. */
async function oneGrid({ browser, check, plan, widths = [320, 375, 390, 520, 1100], langs = ["en", "sv", "de", "fi", "nb", "da"], shots }) {
  const st = alignedEverywhere(plan);
  const seen = { tile: [], plan: [], setup: [], savings: [], advisor: [], health: [] };
  for (const coarse of [false, true]) for (const width of widths) {
    const ctx = await browser.newContext({ viewport: { width, height: 1000 }, deviceScaleFactor: 1 });
    await ctx.clock.setFixedTime(Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR);
    await ctx.addInitScript((coarse) => {
      const real = window.matchMedia.bind(window);
      window.matchMedia = (q) => (/coarse/.test(q) ? { matches: coarse, media: q, addEventListener() {}, removeEventListener() {} } : real(q));
    }, coarse);
    const page = await ctx.newPage();
    for (const language of coarse ? ["de"] : langs) {
      for (const view of Object.keys(seen)) {
        await mountAligned(page, { st, language, view, keep: view !== "tile" });
        for (const f of await page.evaluate(gridFaults, [view, coarse ? 44 : 24])) seen[view].push(`${language} ${width}${coarse ? " coarse" : ""}: ${f}`);
        if (shots) await shots(page, { language, width, coarse, view });
      }
    }
    await ctx.close();
  }
  for (const [view, faults] of Object.entries(seen)) {
    check(`one grid, ${view === "tile" ? "the dashboard card" : `the ${view} page`}: one left and one right edge, fields in columns, every control at its floor, in six languages from 320 to 1100 px`,
      !faults.length, `${faults.length} faults; ${faults.slice(0, 12).join("; ")}`);
  }
}

/** A plan that arrives while a reader is in a wide table leaves the table where it was, with its focus. */
async function tableKeepsItsPlace({ browser, check, plan }) {
  const ctx = await browser.newContext({ viewport: { width: 320, height: 800 }, deviceScaleFactor: 1 });
  await ctx.clock.setFixedTime(Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR);
  const page = await ctx.newPage();
  await mountAligned(page, { st: alignedEverywhere(plan), language: "de", view: "savings" });
  const r = await page.evaluate(() => {
    const c = document.querySelector("heatpump-optimizer-card"), root = c.shadowRoot;
    const box = () => [...root.querySelectorAll("dialog .wide-box")].pop();
    const old = box();
    old.scrollLeft = 40; old.focus();
    const set = old.scrollLeft;
    c.renderForced();
    const same = { redrawn: box() !== old, left: box().scrollLeft, focused: root.activeElement === box() };
    c.dialog.page = "advisor"; c.renderForced();
    c.dialog.page = "savings"; c.renderForced();
    return { set, ...same, again: box().scrollLeft };
  });
  await ctx.close();
  check("a wide table keeps its sideways place and the keyboard's over a new plan, and starts anew on a new visit",
    r.set === 40 && r.redrawn && r.left === 40 && r.focused && r.again === 0, JSON.stringify(r));
}

/** Every function of the card before the house (R13-CARD-HOUSE), and where a reader finds it: the view, what
 * is pressed there first, and what must then be drawn, at least so many times. A step that moves or redraws
 * one changes its row here; no step removes a row. */
const CARD_FUNCTIONS = [
  ["the mark, the title and the status pill", "tile", "", [".hpo-mark", ".header .title", ".header .status-pill"]],
  ["the four figures", "tile", "", [".tile", 4]],
  ["the savings with what they are measured against", "tile", "", ['[data-stat="savings"]', ".hl-caveat"]],
  ["the score and its breakdown", "tile", '[data-stat="score"]', [".score-breakdown .sb-row", 3]],
  ["the plan by reason", "tile", '[data-fold="narrative"]', [".hl-narrative .nl", 3]],
  ["why now", "tile", '[data-fold="whynow"]', [".hl-fold.unfolded"]],
  ["boosts of hot water and heating, and the block, of 2, 4, 6 and 8 hours", "tile", "", [".boost-row", 3, ".boost-pill", 12]],
  ["zoom in, zoom out and the whole plan", "tile", "", [".vc-in", ".vc-out", ".vc-reset"]],
  ["the chart: three panels, now, estimated prices, the indoor reading, the lanes", "tile", "", [".panel", 3, "line.now", ".now-label", ".estimated-label", ".now-temp", ".lane", 2, ".lane-label", 2]],
  ["the wood advice", "tile", "", [".wood-alert"]],
  ["the enlarged view's button", "tile", "", [".expand"]],
  ["five tabs and the close button", "plan", "", [".dlg-tabs:not(.pv-switch) .dlg-tab", 5, ".close"]],
  ["the legend's switches and its note", "plan", "", [".chip", 8, ".legend-note"]],
  ["away and its return time", "plan", "", ["[data-away-toggle]", "[data-away-return]"]],
  ["the plan page's figures, folds and boosts", "plan", "", [".tile", 4, "[data-fold]", 2, ".boost-pill", 12]],
  ["zoom on the plan page", "plan", "", [".vc-in", ".vc-out", ".vc-reset"]],
  ["slots that can be dragged, and what an arrangement costs", "plan", "", [".slot-hit", 2, ".wi-delta", ".wi-pin"]],
  ["wood fires: start, end, litres, remove, add", "plan", "", [".wi-wood-start", 2, ".wi-wood-end", 2, ".wi-wood-liters", 2, ".wi-remove-wood", 2, ".wi-add-wood"]],
  ["the heating hours", "plan", "", [".wi-day-start", ".wi-day-end"]],
  ["hot water windows with their days", "plan", "", [".wi-window .wi-win-days", 2, ".wi-win-start", 2, ".wi-win-end", 2, ".wi-remove", 2, ".wi-add"]],
  ["silent and off windows and the power kept", "plan", "", [".wi-quiet-days", 2, ".wi-quiet-start", 2, ".wi-quiet-end", 2, ".wi-quiet-action", 2, ".wi-quiet-remove", 2, ".wi-add-quiet", ".wi-quiet-frac"]],
  ["simulate, save and reset", "plan", "", [".wi-apply", ".wi-save", ".wi-reset", ".wi-result"]],
  ["the two temperatures", "plan", "", [".wi-temp", ".wi-dhw-min", ".wi-value", 2]],
  ["the setup drawing, its rows and its tanks", "setup", "", [".setup-box", 4, ".setup-hit", 2, ".tank-bar button"]],
  ["the month's receipt and where its money went", "savings", "", [".receipt-total", ".receipt-table td", 6, ".receipt-bar", 3]],
  ["yesterday's plan against what was measured", "savings", "", [".replay > svg"]],
  ["the months, and the scenario beside them", "savings", "", [".savings-table .sv-val", 2, "[data-scenario-toggle]"]],
  ["advice worth money, with its amounts and buttons", "advisor", "", [".fact-inbox-row .fact-value", 3, ".fact-inbox-row .fact-act", 3]],
  ["the sensors ranked, and those without an amount", "advisor", "", [".fact-row", 5, ".fact-unpriced-head"]],
  ["the plan's age and every input's", "health", "", [".health-plan .health-row", "[data-health-input]", 2]],
  ["what the model has learned", "health", "", [".model-row", 2, ".model-bar", 2]],
  ["the first plan's checklist, diagnostics and the debug collection", "health", "", [".health-mark", 3, '[data-act="diagnostics"]', '[data-act="debug_start"]']],
];

async function everyFunction({ browser, check, plan }) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 1000 }, deviceScaleFactor: 1 });
  await ctx.clock.setFixedTime(Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR);
  const page = await ctx.newPage();
  const gone = [];
  for (const [what, view, press, want] of CARD_FUNCTIONS) {
    await mountAligned(page, { st: alignedEverywhere(plan), language: "en", view });
    for (const miss of await page.evaluate(([press, want, tile]) => {
      const root = document.querySelector("heatpump-optimizer-card").shadowRoot, out = [];
      const drawn = (sel) => [...(tile ? root : root.querySelector("dialog[open]")).querySelectorAll(sel)]
        .filter((e) => e.getClientRects().length && e.getBoundingClientRect().height > 0 && !(tile && e.closest("dialog")) || /^line$/.test(e.tagName));
      if (press) { const at = drawn(press)[0]; if (at) at.click(); else out.push(`no ${press} to press`); }
      want.forEach((sel, i) => {
        if (typeof sel !== "string") return;
        const least = typeof want[i + 1] === "number" ? want[i + 1] : 1, n = drawn(sel).length;
        if (n < least) out.push(`${n} of ${least} ${sel}`);
      });
      return out;
    }, [press, want, view === "tile"])) gone.push(`${what}: ${miss}`);
  }
  await ctx.close();
  check("every function of the card before the house is still there, open to a reader of a phone", !gone.length, gone.join("; "));
}

/** R9-UI-3 review, widened by R10-HOTFIX-CARD-HEALTH-TEXT: the card's text in
 * all four theme/darkMode pairings. The two mismatched ones are what Home
 * Assistant produces but no P9 grid cell renders. HA reports
 * hass.themes.darkMode false for any theme without a dark mode, so a community
 * dark theme paints the card with dark variables and the light literals (and
 * the mirror image under a light theme on a dark profile). The two matched
 * ones are HA's default theme, measured in this same unit so the four arms are
 * one check's evidence rather than two lanes' (P662). And so a fix that only
 * moves the defect from one pairing to another reads red here.
 *
 * The unit is every element that owns a visible text node, on the dashboard
 * tile and on every dialog page the card's own tabs offer, enumerated from
 * the rendered `.dlg-tab[data-page]` list -- never a selector list. The
 * selector list this replaced (`.tile, .hl-stat, .hl-narrative,
 * .status-pill` on the tile only) passed while the Health and Advisor rows
 * drew --hpo-text on the darkMode-literal --hpo-surface-2 at 1.24:1 and
 * 1.11:1 from v7.0.5 to v7.1.11 (906fee95e; rca r10-card-health-text). Each
 * run's computed colour is measured against the first opaque background up
 * its tree. SVG text is out of this unit (its paint is `fill`, its surface a
 * sibling shape): the chart check below and the P9 grid own it. */
async function themeMismatch({ browser, check, plan }) {
  const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
  const st = pageStates(plan);
  for (const id of [DEFAULT_SPACE, DEFAULT_DHW]) {
    st[id] = { ...st[id], attributes: { ...st[id].attributes, active_now: false } };
  }
  // The Health page reads the fixture with a stale input and the model rows,
  // so its every row kind is drawn; every other page reads pageStates.
  const healthSt = healthPageStates(st, FROZEN);
  const failedSt = structuredClone(st);
  Object.assign(failedSt[DEFAULT_SPACE].attributes, { day_start_hour: 7, day_end_hour: 0 });
  failedSt[DEFAULT_DHW].attributes.dhw_windows = "06:00-08:30, 17:00-22:00";
  const cases = [
    { name: "light theme variables, darkMode false", vars: THEMES.light, dark: false },
    { name: "dark theme variables, darkMode true", vars: THEMES.dark, dark: true },
    { name: "dark theme variables, darkMode false", vars: THEMES.dark, dark: false },
    { name: "light theme variables, darkMode true", vars: THEMES.light, dark: true },
  ];
  for (const c of cases) {
    const ctx = await browser.newContext({ viewport: { width: 1100, height: 900 }, deviceScaleFactor: 1 });
    await ctx.clock.setFixedTime(FROZEN);
    const page = await ctx.newPage();
    // Mount a fresh card on `view` ("tile", or a dialog page id) and measure
    // it. Returns the text sweep, the page ids the dialog's tabs offer, and
    // on the tile the chart's series against their panel.
    const mount = async (view) => {
      // A standards-mode document, as Home Assistant's is: about:blank is in
      // quirks mode, where a table does not inherit `color`, so the Savings
      // table would read black on the dark arm for a reason no install has.
      await page.setContent("<!doctype html><html><head></head><body></body></html>");
      await page.addScriptTag({ path: CARD_SRC });
      await page.addScriptTag(contrastKitScript);
      return page.evaluate(async ([vars, st, dark, view]) => {
        const style = document.createElement("style");
        style.textContent = `html{${vars}} body{margin:0;padding:16px;background:var(--card-background-color)}` +
          `ha-card{display:block;background:var(--card-background-color);color:var(--primary-text-color)}` +
          `heatpump-optimizer-card{display:block;width:900px}`;
        document.head.appendChild(style);
        const card = document.createElement("heatpump-optimizer-card");
        document.body.appendChild(card);
        card.setConfig({ type: "custom:heatpump-optimizer-card" });
        card.hass = { states: st, language: "en", themes: { darkMode: dark },
          ...(view === "failed" ? { callService: async () => { throw new Error("boom"); } } : {}) };
        const root = card.shadowRoot;
        let tabs = [];
        if (view === "failed") {
          // The panel's status words: a refused save, a refused pin and a day with no end.
          card._onCardClick({});
          const start = root.querySelector(".wi-day-start");
          start.value = "05:00";
          start.dispatchEvent(new Event("change", { bubbles: true }));
          for (let i = 0; i < 2; i++) root.querySelector(".wi-save").click();
          await new Promise((r) => setTimeout(r, 25));
          card.manual.slotResult("boom", "dearer");
        } else if (view !== "tile") {
          card._onCardClick({});
          card.dialog.page = view;
          card._render();
          tabs = [...root.querySelectorAll("dialog[open] .dlg-tab[data-page]")].map((t) => t.dataset.page);
        }
        const scope = view === "tile" ? root : root.querySelector("dialog[open]");
        const K = hpoContrastKit();
        const { rgba, ratio } = K;
        const { seen, runs, low } = K.sweep(scope, view, view === "tile");
        // R9-UI-4: the chart's series, its lines and every text of the drawing
        // against the panel they are drawn on, whose fill comes from the same
        // darkMode switch as their colours. The axis figures and lane labels
        // stand beside the panels, so the drawing's own ground is held to the
        // panel's (D4-s3-72). Series as C4 reads them: the stroke where there
        // is one, else the fill, at the element's opacity times the paint's.
        const chart = { seen: 0, low: [], axis: 0 };
        const panel = view === "tile" || view === "plan" ? scope.querySelector("rect.panel") : null;
        const plotBg = panel ? rgba(getComputedStyle(panel).fill) : null;
        if (plotBg && plotBg.length >= 3) {
          const svg = panel.closest("svg");
          for (const [name, ground] of [["the drawing", K.bgOf(svg)], ...[...svg.querySelectorAll(".lane-label-plate")].map((p) => ["a lane label's plate", rgba(getComputedStyle(p).fill)])]) {
            if (ratio(ground, plotBg) > 1.01) chart.low.push(`${name} ${ratio(ground, plotBg).toFixed(2)}:1 off the panel`);
          }
          for (const el of svg.querySelectorAll(".series[data-key], line.now, line.estimated-edge, text")) {
            if (!el.getClientRects().length) continue;
            if (!el.classList.length) chart.axis++;
            const cs = getComputedStyle(el);
            const text = el.tagName.toLowerCase() === "text";
            const prop = !text && cs.stroke && cs.stroke !== "none" ? "stroke" : "fill";
            const fg = rgba(cs[prop]);
            if (fg.length < 3) continue;
            const a = parseFloat(cs.opacity) * (prop === "stroke" ? parseFloat(cs.strokeOpacity) : 1);
            const shown = fg.slice(0, 3).map((v, i) => v * a + plotBg[i] * (1 - a));
            const r = ratio(shown, plotBg);
            chart.seen++;
            if (r < (text ? 4.5 : 3)) chart.low.push(`${el.getAttribute("class")}${el.dataset.key ? ":" + el.dataset.key : ""} ${r.toFixed(2)}:1`);
          }
        }
        // The browser draws a field's calendar and clock itself, near black or white by the scheme the field names:
        // whatever the theme says, they and the field's text have to read on the ground the field really has.
        const fields = view === "plan" ? [...scope.querySelectorAll("input[type=time], input[type=date], input[type=datetime-local], .whatif select")].map((e) => {
          const s = getComputedStyle(e), ground = rgba(s.backgroundColor), icon = s.colorScheme === "dark" ? [255, 255, 255] : [0, 0, 0];
          return { scheme: s.colorScheme, icon: +ratio(icon, ground).toFixed(1), text: +ratio(rgba(s.color), ground).toFixed(1) };
        }) : [];
        return { view, seen, runs, low, tabs, panel: !!panel, chart, fields,
          tiles: root.querySelectorAll(".tile").length, stats: root.querySelectorAll(".hl-stat").length,
          idle: !!root.querySelector('.status-pill[data-status="idle"]') };
      }, [c.vars, { health: healthSt, failed: failedSt }[view] || st, c.dark, view]);
    };
    try {
      const tile = await mount("tile");
      check(`R9-UI-3 every tile text run clears 4.5:1 with ${c.name}`,
        tile.idle && tile.tiles === 4 && tile.stats >= 2 && tile.seen >= 12 && tile.low.length === 0,
        `${tile.seen} text runs, ${tile.tiles} tiles, ${tile.stats} stats, idle pill ${tile.idle}; under 4.5: ${tile.low.slice(0, 6).join(", ")}`);
      check(`R9-UI-4 chart series clear 3:1 and in-panel text 4.5:1 on their panel with ${c.name}`,
        tile.panel && tile.chart.seen >= 8 && tile.chart.axis >= 6 && tile.chart.low.length === 0,
        `${tile.chart.seen} measured, ${tile.chart.axis} of them axis figures; under the floor: ${tile.chart.low.slice(0, 6).join(", ")}`);
      // The pages are the ones the dialog offers, read off its own tabs.
      const first = await mount("plan");
      check(`D4-s3-72 the editor's chart, lane labels included, clears the same floors with ${c.name}`,
        first.panel && first.chart.seen >= 12 && first.chart.low.length === 0,
        `${first.chart.seen} measured; under the floor: ${first.chart.low.slice(0, 6).join(", ")}`);
      check(`a field's text, and the calendar and clock the browser draws in it, read on its ground with ${c.name}`,
        first.fields.length >= 2 && first.fields.every((f) => f.icon >= 4.5 && f.text >= 4.5), JSON.stringify(first.fields));
      const failed = await mount("failed");
      check(`D4-s3-71 a refused save, a refused pin and a warning clear 4.5:1 with ${c.name}`,
        Object.keys(failed.runs).filter((k) => /dearer|wi-warn/.test(k)).length >= 3 && failed.low.length === 0,
        `${Object.keys(failed.runs).filter((k) => /dearer|wi-/.test(k)).join(" ")}; under 4.5: ${failed.low.slice(0, 6).join(", ")}`);
      const pages = [];
      for (const id of first.tabs) pages.push(id === "plan" ? first : await mount(id));
      const low = pages.flatMap((p) => p.low);
      const count = (id, key) => (pages.find((p) => p.view === id) || { runs: {} }).runs[key] || 0;
      // The sweep's own controls: it reached every page with text on it,
      // and the rows of the 906fee95e defect are among what it measured.
      // A sweep that found the Health or Advisor rows absent would pass for
      // having nothing to measure.
      const reach = { pages: first.tabs.length, empty: pages.filter((p) => p.seen < 5).map((p) => p.view),
        health: count("health", "span.fact-text"), advisor: count("advisor", "span.fact-text") };
      check(`R10 every own-text run on every dialog page clears 4.5:1 with ${c.name}`,
        reach.pages >= 5 && !reach.empty.length && reach.health >= 10 && reach.advisor >= 3 && low.length === 0,
        `${pages.map((p) => `${p.view}=${p.seen}`).join(" ")} runs; reach ${JSON.stringify(reach)}; ` +
          `under 4.5 (${low.length}): ${low.slice(0, 8).join(", ")}`);
    } finally {
      await ctx.close();
    }
  }
}

/** R10-CARD-COLLAPSE: the headline's two folds and the dialog-only legend,
 * in a real browser, light and dark. Collapsed by default with no body, no
 * chip and no dashed-line note on the card. Enter and Space on a focused
 * header toggle it and focus stays on the header. The summary text clears
 * 4.5:1 against the card in both themes and the header the 24 px target
 * floor. The expanded dialog carries the chips and the notes. */
async function cardCollapse({ browser, check, plan, out }) {
  const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
  const st = pageStates(plan);
  st["sensor.heat_pump_optimizer_plan_narrative"] = { state: "cheap_price",
    attributes: { language: "en", items: NARRATIVE_ITEMS.slice(0, 3),
      lines: NARRATIVE_ITEMS.slice(0, 3).map((it) => `${it.reason} line`) } };
  const spaceId = Object.keys(st).find((k) => st[k].attributes && st[k].attributes.plan_kind === "space");
  st[spaceId] = { ...st[spaceId], attributes: { ...st[spaceId].attributes, why_now: {
    t: plan.space_plan.forecast[0].t, channels: [{ channel: "space", reason: "cheap_price", drivers: [
      { code: "comfort", zone: "", direction: "run", weight: 57.1, cost: 4 },
      { code: "energy", zone: "", direction: "idle", weight: -42.9, cost: -3 }] }] } } };
  for (const dark of [false, true]) {
    const theme = dark ? "dark" : "light";
    const ctx = await browser.newContext({ viewport: { width: 900, height: 900 } });
    await ctx.clock.setFixedTime(FROZEN);
    const page = await ctx.newPage();
    try {
      await page.goto("about:blank");
      await page.addScriptTag({ path: CARD_SRC });
      const probe = () => page.evaluate(() => {
        const root = window.__card.shadowRoot;
        const card = root.querySelector("ha-card");
        const heads = [...root.querySelectorAll("ha-card [data-fold]")];
        const lum = (css) => {
          const [r, g, b] = css.match(/[\d.]+/g).slice(0, 3).map((v) => {
            const c = Number(v) / 255;
            return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
          });
          return 0.2126 * r + 0.7152 * g + 0.0722 * b;
        };
        const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
        // The first opaque background behind the header, crossing out of the
        // shadow root to its host: a transparent ha-card shows what is under it.
        let bg = "rgb(255, 255, 255)";
        for (let el = card; el; el = el.parentElement || (el.getRootNode() && el.getRootNode().host)) {
          const c = getComputedStyle(el).backgroundColor;
          if (c && c !== "transparent" && !/rgba\([^)]*,\s*0\)$/.test(c)) { bg = c; break; }
        }
        return {
          heads: heads.map((h) => ({ key: h.dataset.fold, exp: h.getAttribute("aria-expanded"),
            tag: h.tagName, h: h.getBoundingClientRect().height,
            sum: ratio(getComputedStyle(h.querySelector(".hl-fold-sum")).color, bg),
            title: ratio(getComputedStyle(h.querySelector(".hl-fold-title")).color, bg) })),
          list: !!card.querySelector(".hl-narrative"), why: !!card.querySelector(".why-now"),
          chips: card.querySelectorAll(".chip").length, notes: card.querySelectorAll(".legend-note").length,
          focused: root.activeElement ? root.activeElement.dataset.fold || root.activeElement.tagName : null,
        };
      });
      await page.evaluate(([st2, dk]) => {
        const style = document.createElement("style");
        style.textContent = dk
          ? `html{--card-background-color:#1c1c1c;--primary-text-color:#e1e1e1;--secondary-text-color:#9b9b9b;--divider-color:#3a3a3a}`
          : `html{--card-background-color:#ffffff;--primary-text-color:#212121;--secondary-text-color:#727272;--divider-color:#e0e0e0}`;
        style.textContent += `body{margin:0;padding:12px;background:var(--card-background-color);font-family:-apple-system,"Segoe UI",sans-serif}` +
          `ha-card{display:block;background:var(--card-background-color);color:var(--primary-text-color);border-radius:12px}` +
          `heatpump-optimizer-card{display:block;width:860px}`;
        document.head.appendChild(style);
        const card = document.createElement("heatpump-optimizer-card");
        document.body.appendChild(card);
        card.setConfig({ type: "custom:heatpump-optimizer-card" });
        card.hass = { states: st2, language: "en", themes: { darkMode: dk } };
        window.__card = card;
      }, [st, dark]);
      const shut = await probe();
      check(`collapse (${theme}): two header buttons, collapsed, no body, no chip and no note on the card`,
        shut.heads.length === 2 && shut.heads.every((h) => h.tag === "BUTTON" && h.exp === "false")
        && !shut.list && !shut.why && shut.chips === 0 && shut.notes === 0, JSON.stringify(shut));
      check(`collapse (${theme}): header text clears 4.5:1 on the card and the header the 24 px floor`,
        shut.heads.every((h) => h.sum >= 4.5 && h.title >= 4.5 && h.h >= 24), JSON.stringify(shut.heads));
      if (out) await page.screenshot({ path: path.join(out, `collapse-${theme}-folded.png`), fullPage: true });
      await page.evaluate(() => window.__card.shadowRoot.querySelector('ha-card [data-fold="narrative"]').focus());
      await page.keyboard.press("Enter");
      const opened = await probe();
      check(`collapse (${theme}): Enter on the focused header opens its fold and keeps focus on it`,
        opened.heads[0].exp === "true" && opened.list && !opened.why && opened.focused === "narrative",
        JSON.stringify(opened));
      await page.keyboard.press("Tab");
      await page.keyboard.press(" ");
      const both = await probe();
      check(`collapse (${theme}): Tab then Space opens the why-now fold`,
        both.heads.every((h) => h.exp === "true") && both.list && both.why && both.focused === "whynow",
        JSON.stringify(both));
      if (out) await page.screenshot({ path: path.join(out, `collapse-${theme}-open.png`), fullPage: true });
      const dlg = await page.evaluate(() => {
        window.__card.dialog.open();
        const d = window.__card.shadowRoot.querySelector("dialog");
        return { chips: d ? d.querySelectorAll(".chip").length : 0, notes: d ? d.querySelectorAll(".legend-note").length : 0 };
      });
      check(`collapse (${theme}): the expanded dialog carries the chips and the dashed-line notes`,
        dlg.chips >= 3 && dlg.notes >= 1, JSON.stringify(dlg));
    } finally {
      await ctx.close();
    }
  }
}

/** R10-HOTFIX-CARD-HEALTH-TEXT, carry 0: HA's default theme in auto mode,
 * switched live with the Health dialog open, in both directions. The page
 * models HA's themes mixin in its order. On the OS colour-scheme change it
 * writes the theme's variables onto the document, and only then hands the
 * card a hass whose themes.darkMode is the new scheme (a separate update,
 * modelled one microtask later). Between the two the card reads the new
 * theme's text against the old darkMode's surface literals: the mismatched
 * pairing. So the Health dialog is measured there ("between write and
 * hass") and again on the frame after the card's own re-render ("after
 * re-render"), where the two agree again. Reach: the change handler fired
 * while the card still held the old darkMode and the old row surface (so the
 * first measurement IS the mismatched pairing). The dialog is still open on
 * Health after the re-render, the rows' surface changed, and the row labels
 * are among the runs measured at both points. */
async function themeLiveSwitch({ browser, check, plan }) {
  const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
  const st = healthPageStates(pageStates(plan), FROZEN);
  const ctx = await browser.newContext({ viewport: { width: 1100, height: 900 }, deviceScaleFactor: 1, colorScheme: "light" });
  await ctx.clock.setFixedTime(FROZEN);
  const page = await ctx.newPage();
  try {
    await page.setContent("<!doctype html><html><head></head><body></body></html>");
    await page.addScriptTag({ path: CARD_SRC });
    await page.addScriptTag(contrastKitScript);
    await page.evaluate(([light, dark, st]) => {
      const vars = (d) => `html{${d ? dark : light}}`;
      const theme = document.createElement("style");
      const base = document.createElement("style");
      base.textContent = "body{margin:0;padding:16px;background:var(--card-background-color)}" +
        "ha-card{display:block;background:var(--card-background-color);color:var(--primary-text-color)}" +
        "heatpump-optimizer-card{display:block;width:900px}";
      const mq = matchMedia("(prefers-color-scheme: dark)");
      theme.textContent = vars(mq.matches);
      document.head.append(theme, base);
      const card = document.createElement("heatpump-optimizer-card");
      document.body.appendChild(card);
      card.setConfig({ type: "custom:heatpump-optimizer-card" });
      card.hass = { states: st, language: "en", themes: { darkMode: mq.matches } };
      card._onCardClick({});
      card.dialog.page = "health";
      card._render();
      const K = hpoContrastKit();
      const measure = (label) => {
        const dlg = card.shadowRoot.querySelector("dialog[open]");
        const row = dlg && dlg.querySelector(".health-row");
        return { ...K.sweep(dlg, label, false), open: !!dlg, page: card.dialog.activePage(),
          surface: row ? getComputedStyle(row).backgroundColor : null, darkMode: card.hass.themes.darkMode };
      };
      window.hpoLive = { measure, log: [] };
      mq.addEventListener("change", (e) => {
        theme.textContent = vars(e.matches);
        window.hpoLive.log.push(measure("between write and hass"));
        queueMicrotask(() => { card.hass = { ...card.hass, themes: { ...card.hass.themes, darkMode: e.matches } }; });
      });
    }, [THEMES.light, THEMES.dark, st]);
    const before = await page.evaluate(() => window.hpoLive.measure("before"));
    let prev = before;
    for (const to of ["dark", "light"]) {
      const from = to === "dark" ? "light" : "dark";
      await page.emulateMedia({ colorScheme: to });
      await page.waitForFunction((n) => window.hpoLive.log.length >= n, to === "dark" ? 1 : 2, { timeout: 5000 });
      const [between, after] = await page.evaluate(() => new Promise((res) =>
        requestAnimationFrame(() => requestAnimationFrame(() =>
          res([window.hpoLive.log[window.hpoLive.log.length - 1], window.hpoLive.measure("after re-render")])))));
      const dir = `${from} to ${to}`;
      check(`R10 live ${dir} on the default theme reaches the open Health dialog`,
        between.open && between.darkMode === (from === "dark") && between.surface === prev.surface &&
          after.open && after.page === "health" && after.darkMode === (to === "dark") &&
          after.surface !== prev.surface && (between.runs["span.fact-text"] || 0) >= 10 && (after.runs["span.fact-text"] || 0) >= 10,
        `between: open ${between.open} darkMode ${between.darkMode} surface ${between.surface}; after: open ${after.open} ` +
          `page ${after.page} darkMode ${after.darkMode}; row surface ${prev.surface} -> ${after.surface}; ` +
          `span.fact-text ${between.runs["span.fact-text"] || 0} / ${after.runs["span.fact-text"] || 0}`);
      for (const m of [between, after]) {
        check(`R10 live ${dir}: every Health text run clears 4.5:1 ${m === between ? "between HA's theme write and its hass update" : "after the card's re-render"}`,
          m.seen >= 20 && m.low.length === 0,
          `${m.seen} runs; under 4.5 (${m.low.length}): ${m.low.slice(0, 8).join(", ")}`);
      }
      prev = after;
    }
    check("R10 live switch starts on the light default theme with the Health dialog open",
      before.open && before.page === "health" && before.darkMode === false && before.low.length === 0,
      `${before.seen} runs, darkMode ${before.darkMode}; under 4.5: ${before.low.slice(0, 4).join(", ")}`);
  } finally {
    await ctx.close();
  }
}

/** R10-HOTFIX-CARD-HEALTH-TEXT: a content blocker's generic element-hiding
 * rules, applied inside the card's shadow root, must leave every label a
 * layout box. The owner's v7.1.11 Health page drew values and bars at the
 * row's left edge with no label: EasyList's `##.adv-text` and `##.adv-label`
 * (easylist_general_hide.txt; AdGuard Base carries both) matched the card's
 * own class names and removed the box (rca r10-card-health-text, third
 * pass). A blocker's `##.x` is `display: none !important`. The cell injects
 * exactly that, as a stylesheet inside the shadow root after the render, on
 * every page the dialog's tabs offer, and requires every element owning a
 * text node to keep a client rect. The bare arm is the null control: the
 * same sweep without the rules. The static class-name check in
 * tests/card.mjs is the cheap barrier; this is the rendered proof. */
const BLOCKER_HIDE_RULES = ["##.adv-text", "##.adv-label"];
// R11-OWNER-CARD-STARTUP-LOADING (N4): the card re-renders when only
// hass.config.state changes. Home Assistant's own event is not simulated.
async function startupRerender({ browser, check }) {
  const page = await (await browser.newContext({ viewport: { width: 900, height: 700 } })).newPage();
  await page.setContent("<!doctype html><html><head></head><body></body></html>");
  await page.addScriptTag({ path: CARD_SRC });
  const [before, after] = await page.evaluate(() => {
    const gone = { state: "unavailable", attributes: { restored: true } };
    const states = { "sensor.heat_pump_optimizer_plan_space_heating": gone, "sensor.heat_pump_optimizer_plan_dhw_heating": gone };
    const card = document.createElement("heatpump-optimizer-card");
    document.body.appendChild(card);
    card.setConfig({ type: "custom:heatpump-optimizer-card" });
    card.hass = { states, language: "en", config: { state: "STARTING" } };
    const text = () => card.shadowRoot.querySelector(".empty").textContent;
    const first = text();
    card.hass = { states, language: "en", config: { state: "RUNNING" } };
    return [first, text()];
  });
  check("startup: the card re-renders when hass.config.state goes STARTING -> RUNNING",
    before.includes("Home Assistant is starting") && !after.includes("starting") && after.includes("No plan data"),
    JSON.stringify([before, after]));
  await page.context().close();
}

async function blockerHide({ browser, check, plan }) {
  const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
  const st = pageStates(plan);
  const healthSt = healthPageStates(st, FROZEN);
  const css = BLOCKER_HIDE_RULES.map((r) => `${r.slice(2)}{display:none!important}`).join("\n");
  const ctx = await browser.newContext({ viewport: { width: 1100, height: 900 }, deviceScaleFactor: 1 });
  await ctx.clock.setFixedTime(FROZEN);
  const page = await ctx.newPage();
  const mount = async (view, inject) => {
    await page.setContent("<!doctype html><html><head></head><body></body></html>");
    await page.addScriptTag({ path: CARD_SRC });
    return page.evaluate(([vars, st, view, inject]) => {
      const style = document.createElement("style");
      style.textContent = `html{${vars}} body{margin:0;padding:16px}` +
        `heatpump-optimizer-card{display:block;width:900px}`;
      document.head.appendChild(style);
      const card = document.createElement("heatpump-optimizer-card");
      document.body.appendChild(card);
      card.setConfig({ type: "custom:heatpump-optimizer-card" });
      card.hass = { states: st, language: "en", themes: { darkMode: true } };
      card._onCardClick({});
      card.dialog.page = view;
      card._render();
      const root = card.shadowRoot;
      if (inject) {
        const s = document.createElement("style");
        s.textContent = inject;
        root.appendChild(s);
      }
      const tabs = [...root.querySelectorAll("dialog[open] .dlg-tab[data-page]")].map((t) => t.dataset.page);
      const scope = root.querySelector("dialog[open]");
      let seen = 0;
      const boxless = [];
      for (const el of scope ? scope.querySelectorAll("*") : []) {
        if (el.closest("svg") || el.matches("style, script, template")) continue;
        if (el.closest("[hidden]") || ![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue;
        seen++;
        const r = el.getBoundingClientRect();
        if (!el.getClientRects().length || r.width === 0 || r.height === 0) {
          boxless.push(`${view} ${el.tagName.toLowerCase()}${el.classList.length ? "." + [...el.classList].join(".") : ""}`);
        }
      }
      return { view, tabs, seen, boxless };
    }, [THEMES.dark, view === "health" ? healthSt : st, view, inject]);
  };
  try {
    for (const [arm, inject] of [["without blocker rules (null control)", ""],
      [`with ${BLOCKER_HIDE_RULES.join(" ")} injected into the shadow root`, css]]) {
      const first = await mount("plan", inject);
      const pages = [];
      for (const id of first.tabs) pages.push(id === "plan" ? first : await mount(id, inject));
      const boxless = pages.flatMap((p) => p.boxless);
      const seenOf = (id) => (pages.find((p) => p.view === id) || { seen: 0 }).seen;
      const reach = { pages: first.tabs.length, health: seenOf("health"), advisor: seenOf("advisor") };
      check(`R10 every text-bearing element on every dialog page keeps a layout box ${arm}`,
        reach.pages >= 5 && reach.health >= 20 && reach.advisor >= 3 && boxless.length === 0,
        `${pages.map((p) => `${p.view}=${p.seen}`).join(" ")}; reach ${JSON.stringify(reach)}; ` +
          `box-less (${boxless.length}): ${boxless.slice(0, 8).join(", ")}`);
    }
  } finally {
    await ctx.close();
  }
}

/** R9-UX-8: the narrative panel at a phone width and a desktop width.
 *
 * The defect was a free-flowing italic sentence whose money tail wrapped
 * ("SEK)" alone on a line). Measured here as the property itself: no number
 * run wraps, the number column is flush right, nothing overflows the panel,
 * one column on a phone and two on a wide card. The long rows are the ones
 * that wrapped: a long label, and a verbatim fallback sentence. */
async function narrativeLayout({ browser, check, plan, out }) {
  const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
  const st = pageStates(plan);
  const items = [...NARRATIVE_ITEMS.slice(0, 4),
    { reason: "pump_mode", kwh: 0, sek: 0, hours: 6 },
    { reason: "future_reason", kwh: 1.25, sek: 1000.5, hours: 1 }];
  const lines = ["28.6 kWh in the cheapest hours for 17.76 SEK",
    "leaving the house warm past the horizon: 6.0 kWh (4.68 SEK)",
    "hot water needed now: 2.5 kWh (4.32 SEK)",
    "charging the tank while electricity is cheap: 4.0 kWh (3.88 SEK)",
    "blocked by the heat pump's operating mode for 6.0 h",
    "a sentence from a newer integration that the card cannot label, long enough to wrap"];
  st["sensor.heat_pump_optimizer_plan_narrative"] = { state: "cheap_price",
    attributes: { lines, items, language: "en" } };
  for (const [w, cols] of [[360, 1], [375, 1], [640, 1], [1280, 2]]) {
    const ctx = await browser.newContext({ viewport: { width: w, height: 900 }, deviceScaleFactor: 2 });
    await ctx.clock.setFixedTime(FROZEN);
    const page = await ctx.newPage();
    try {
      await page.goto("about:blank");
      await page.addScriptTag({ path: CARD_SRC });
      const m = await page.evaluate(([st2, w2]) => {
        const style = document.createElement("style");
        style.textContent = `html{--card-background-color:#1c1c1c;--primary-text-color:#e1e1e1;` +
          `--secondary-text-color:#9b9b9b;--divider-color:#3a3a3a;--ha-card-background:#1c1c1c}` +
          `body{margin:0;padding:12px;background:#111;font-family:-apple-system,"Segoe UI",sans-serif}` +
          `ha-card{display:block;background:var(--card-background-color);color:var(--primary-text-color);border-radius:12px;padding:8px}` +
          `heatpump-optimizer-card{display:block;width:${w2 - 24}px}`;
        document.head.appendChild(style);
        const card = document.createElement("heatpump-optimizer-card");
        document.body.appendChild(card);
        card.setConfig({ type: "custom:heatpump-optimizer-card" });
        card.hass = { states: st2, language: "en", themes: { darkMode: true } };
        // The list is a fold, collapsed by default (R10-CARD-COLLAPSE): open
        // it through its own header, as a user would.
        const head = card.shadowRoot.querySelector('[data-fold="narrative"]');
        if (head) head.click();
        const ul = card.shadowRoot.querySelector(".hl-narrative");
        if (!ul) return null;
        const box = ul.getBoundingClientRect();
        const rows = [...ul.querySelectorAll(".nl")];
        const nums = [...ul.querySelectorAll(".nl-num")];
        const oneLine = (el) => el.getBoundingClientRect().height <= parseFloat(getComputedStyle(el).fontSize) * 1.7;
        const lefts = new Set(rows.map((r) => Math.round(r.getBoundingClientRect().left)));
        const rights = {};
        for (const n of nums) {
          const r = Math.round(n.getBoundingClientRect().right);
          const key = Math.round(n.closest(".nl").getBoundingClientRect().left);
          (rights[key] ||= new Set()).add(r);
        }
        const wrapped = [...ul.querySelectorAll(".nl-kwh, .nl-cost")].filter((e) => !oneLine(e)).map((e) => e.textContent);
        const spill = rows.filter((r) => r.getBoundingClientRect().right > box.right + 0.5 ||
          r.scrollWidth > r.clientWidth + 1).length;
        return { rows: rows.length, nums: nums.length, cols: lefts.size, wrapped, spill,
          aligned: Object.values(rights).every((s) => s.size === 1),
          overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth,
          italic: getComputedStyle(ul).fontStyle === "italic",
          bg: getComputedStyle(ul).backgroundColor };
      }, [st, w]);
      check(`R9-UX-8 narrative at ${w} px: ${items.length} rows in ${cols} column(s), numbers whole and flush right`,
        !!m && m.rows === 6 && m.nums === 5 && m.cols === cols && m.wrapped.length === 0 &&
        m.spill === 0 && m.aligned && !m.overflow && !m.italic && m.bg !== "rgba(0, 0, 0, 0)",
        JSON.stringify(m));
      if (out) {
        await page.screenshot({ path: path.join(out, `narrative-${w}.png`), fullPage: true });
      }
    } finally {
      await ctx.close();
    }
  }
}

/** The Health page's fixture (R9-UX-3): one stale input, a plan solved 12
 * minutes ago, the savings and COP sensors still waiting, and no power meter. */
function healthPageStates(st, now) {
  const iso = (ms) => new Date(ms).toISOString();
  const topo = qaTopologies().base;
  return { ...st,
    [DEFAULT_SPACE]: { ...st[DEFAULT_SPACE], attributes: { ...st[DEFAULT_SPACE].attributes,
      setup_topology: { ...topo, slots: topo.slots.map((x) =>
        x.key === "heat_pump_power_entity" ? { ...x, entity: null } : x) } } },
    "binary_sensor.heat_pump_optimizer_input_problem": { state: "on", last_updated: "t1", attributes: {
      problems: [{ input: "outdoor_temp_entity", entity_id: "sensor.outdoor", problem: "stale",
        age_minutes: 130, max_age_minutes: 60 }],
      input_ages_minutes: { indoor_temp_entity: 3, outdoor_temp_entity: 130, dhw_temp_entity: 4 } } },
    "sensor.heat_pump_optimizer_last_optimization": { state: iso(now - 12 * 60e3), last_changed: iso(now - 12 * 60e3), attributes: {} },
    "sensor.heat_pump_optimizer_next_optimization": { state: iso(now + 18 * 60e3), last_changed: iso(now - 12 * 60e3), attributes: {} },
    "sensor.heat_pump_optimizer_optimization_status": { state: "optimal", last_updated: "t1", attributes: {
      solve_time_ms: 1400, prices_available: 96, weather_forecast_available: 48 } },
    "sensor.heat_pump_optimizer_plan_monthly_savings": { state: "unavailable", attributes: {} },
    "sensor.heat_pump_optimizer_learning_observed_cop": { state: "unavailable", attributes: {} },
    // R9-UX-7: "What the model has learned" -- heat loss learned, solar
    // still learning, a tank, a healthy COP watch and a gains profile.
    "sensor.heat_pump_optimizer_learning_model_status": { state: "learned", last_updated: "t1", attributes: {
      heat_loss_w_per_k: 142.0,
      heat_loss: { scale: 1.08, samples: 21, learned: true },
      lower_floor: { ratio: 1.0, samples: 0, learned: false },
      solar_aperture: { scale: 1.15, samples: 6, needed: 30 },
      tank_cooling: { rate_c_per_h: 0.9, samples: 30, learned: true },
      cop: { scale: 0.97, samples: 40, alarm: false, watched_buckets: 3 },
      internal_gains_kw: [0.2, 0.15, 0.15, 0.15, 0.15, 0.2, 0.35, 0.3, 0.25, 0.2, 0.2, 0.25,
        0.3, 0.25, 0.2, 0.25, 0.35, 0.5, 0.6, 0.55, 0.45, 0.35, 0.3, 0.2] } },
  };
}

/** R10-UX-HEALTH items 2 and 3, measured at a phone's width and a desktop's,
 * in both themes. The input rows span the page in a grid, and the Health
 * page's first row is not drawn under the dialog's head, on open and
 * again after a page switch from a scrolled page. "Under" is read by
 * hit-testing the row's own top edge: whatever the browser paints there must
 * be the row. */
async function healthLayout({ browser, check, plan }) {
  const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
  const states = healthPageStates(pageStates(plan), FROZEN);
  for (const theme of ["light", "dark"]) {
    for (const width of [375, 1280]) {
      const ctx = await browser.newContext({ viewport: { width, height: 800 }, deviceScaleFactor: 1,
        colorScheme: theme, reducedMotion: "reduce" });
      await ctx.clock.setFixedTime(FROZEN);
      const page = await ctx.newPage();
      try {
        await page.goto("about:blank");
        await page.addScriptTag({ path: CARD_SRC });
        await page.evaluate(([themeCss, st, dark]) => {
          const style = document.createElement("style");
          style.textContent = `html{${themeCss};background:var(--primary-background-color)}` +
            `body{margin:0;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color)}` +
            `heatpump-optimizer-card{display:block}`;
          document.head.appendChild(style);
          const card = document.createElement("heatpump-optimizer-card");
          document.body.appendChild(card);
          card.setConfig({ type: "custom:heatpump-optimizer-card" });
          card.hass = { states: st, language: "en", themes: { darkMode: dark } };
          card._onCardClick({});
          card.dialog.page = "health";
          card._render();
          window.__card = card;
        }, [THEMES[theme], states, theme === "dark"]);
        await page.waitForTimeout(150);
        const measure = () => page.evaluate(() => {
          const r = window.__card.shadowRoot;
          const hp = r.querySelector("dialog[open] .health-page");
          const first = hp && hp.querySelector(".health-row");
          if (!first) return null;
          const fr = first.getBoundingClientRect();
          const hit = r.elementFromPoint(fr.left + fr.width / 2, fr.top + 2);
          const grid = hp.querySelector(".health-inputs");
          const rows = grid ? [...grid.querySelectorAll("[data-health-input]")].map((n) => n.getBoundingClientRect()) : [];
          return { clear: !!hit && (hit === first || first.contains(hit)), hit: hit ? `${hit.tagName}.${hit.className}` : "none",
            top: Math.round(fr.top), share: grid ? grid.getBoundingClientRect().width / hp.getBoundingClientRect().width : 0,
            perLine: rows.filter((b) => Math.abs(b.top - (rows[0] || b).top) < 1).length };
        });
        const opened = await measure();
        // Press the Plan tab, scroll its body, and press Health again: the
        // route a user takes, through the tabs' own handler.
        const tab = (id) => page.evaluate((id) => window.__card.shadowRoot.querySelector(`dialog[open] .dlg-tab[data-page="${id}"]`).click(), id);
        await tab("plan");
        await page.evaluate(() => { window.__card.shadowRoot.querySelector("dialog[open] .dlg-body").scrollTop = 400; });
        await tab("health");
        await page.waitForTimeout(150);
        const back = await measure();
        const tag = `${theme} ${width}px`;
        check(`UX-HEALTH C: the Health page's first row is not under the dialog head on open (${tag})`,
          !!opened && opened.clear, JSON.stringify(opened));
        check(`UX-HEALTH C: nor after a switch back from a scrolled page (${tag})`, !!back && back.clear, JSON.stringify(back));
        if (width >= 1280) {
          check(`UX-HEALTH B: the input grid spans the page, several rows to a line (${tag})`,
            !!opened && opened.share >= 0.9 && opened.perLine >= 2, JSON.stringify(opened));
        }
      } finally {
        await ctx.close();
      }
    }
  }
}

/**
 * R12-OWNER-PROCESS-FLOW-OVERHAUL (§8.B): headless Chromium geometry, legibility,
 * and visual PNG matrix across M01-M27 x S1-S14 x light/dark x 3 viewports, and every
 * language on the plants with a circulation pump.
 * Lifts the `:1251` non-`<text>` SVG blind spot for `.pv-svg` by inspecting every
 * `<path>`, `<circle>`, `<rect>`, and `<text>` element inside `.pv-svg`.
 * HPO_PROCESS_MATRIX_OUT=<dir> writes each render, a contact sheet per theme
 * and width, and manifest.json.
 */
async function processMatrix({ browser, check, plan, out }) {
  const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
  const pyTopoBatch = (items) => JSON.parse(execFileSync("python3", ["-c",
    "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components'];"
    + "from dataclasses import replace;"
    + "from heatpump_optimizer.topology import describe_setup, layout_edges;"
    + "from heatpump_optimizer.thermal_model import ThermalParameters;"
    + "from heatpump_optimizer.process_plant import describe_plant;"
    + "out={}\n"
    + "for k,cfg in json.loads(sys.argv[1]).items():\n"
    + "  if cfg is None:\n"
    + "    c0={'topology_layout':'single_tank_valve','two_zone_mode':'on','mixing_valve_mode':'manual','buffer_tank_volume':300.0,'dhw_enabled':True};"
    + "    t=describe_setup(c0);p=replace(ThermalParameters.from_config(c0),topology_layout_override='slab_shunt');"
    + "    edges=layout_edges('slab_shunt',two_zone=True,wood=False,dhw=True);"
    + "    t['layout']='slab_shunt';t['edges']=[list(e) for e in edges];"
    + "    t['plant']=describe_plant(c0,p,edges,{'upper_zone':'radiators','lower_zone':'floor'});out[k]=t\n"
    + "  else: out[k]=describe_setup(cfg)\n"
    + "print(json.dumps(out))",
    JSON.stringify(items)], { cwd: repo, encoding: "utf8", maxBuffer: 64 << 20 }));

  const B2T = { topology_layout: "two_tank_4way", two_zone_mode: "on", mixing_valve_mode: "manual",
    wood_furnace_enabled: true, wood_tank_top_entity: "sensor.w", buffer_tank_volume: 300.0, dhw_enabled: true };
  const ROWS = [
    ["M01", { topology_layout: "no_valve" }, ["S1", "S3"]],
    ["M02", { topology_layout: "no_valve", buffer_tank_volume: 50.0, dhw_enabled: true }, ["S1", "S2"]],
    ["M03", { topology_layout: "no_valve", two_zone_mode: "on", wood_furnace_enabled: true, buffer_tank_volume: 300.0, dhw_enabled: true, dhw_wood_coil_enabled: true }, ["S1", "S4"]],
    ["M04", { topology_layout: "no_valve", buffer_tank_volume: 500.0, dhw_enabled: true, combi_store: "layered" }, ["S1"]],
    ["M05", { topology_layout: "single_tank_valve", mixing_valve_mode: "manual", buffer_tank_volume: 300.0 }, ["S1", "S3"]],
    ["M06", { topology_layout: "single_tank_valve", mixing_valve_mode: "smart_read" }, ["S1", "S3"]],
    ["M07", { topology_layout: "single_tank_valve", mixing_valve_mode: "smart_write", wood_furnace_enabled: true, buffer_tank_volume: 300.0, dhw_enabled: true }, ["S1", "S4"]],
    ["M08", { topology_layout: "single_tank_valve", two_zone_mode: "on", mixing_valve_mode: "manual", buffer_tank_volume: 300.0, dhw_enabled: true }, ["S1", "S2", "S4", "S5"]],
    ["M09", { topology_layout: "single_tank_valve", two_zone_mode: "on", mixing_valve_mode: "manual", buffer_tank_volume: 300.0, dhw_enabled: true, dhw_exchanger: "jacket" }, ["S1", "S2", "S4"]],
    ["M10", { topology_layout: "single_tank_valve", two_zone_mode: "on", mixing_valve_mode: "manual", wood_furnace_enabled: true, buffer_tank_volume: 300.0, dhw_enabled: true, combi_store: "layered" }, ["S1", "S4"]],
    ["M11a", { topology_layout: "single_tank_valve", two_zone_mode: "on", mixing_valve_mode: "manual", buffer_tank_volume: 300.0, dhw_enabled: true, combi_store: "tank_in_tank", dhw_combi_tank_type: "tank_in_tank" }, ["S1"]],
    ["M11b", { topology_layout: "single_tank_valve", two_zone_mode: "on", mixing_valve_mode: "manual", buffer_tank_volume: 300.0, dhw_enabled: true, combi_store: "layered", dhw_combi_tank_type: "external_station", combi_potable_volume_l: 0.0 }, ["S1"]],
    ["M11c", { topology_layout: "single_tank_valve", two_zone_mode: "on", mixing_valve_mode: "manual", buffer_tank_volume: 300.0, dhw_enabled: true, combi_store: "layered", dhw_combi_tank_type: "custom" }, ["S1"]],
    ["M12", { ...B2T }, ["S1", "S3"]],
    ["M13", { ...B2T, tank_coupling: "separate", pump_inlet: "joining_pipe" }, ["S1", "S2"]],
    ["M14", { ...B2T, tank_coupling: "joined", pump_inlet: "joining_pipe", dhw_wood_coil_enabled: true }, ["S1", "S2", "S3", "S4", "S5", "S6", "S6b", "S7", "S8"]],
    ["M15", { ...B2T, tank_coupling: "joined", pump_inlet: "joining_pipe", dhw_wood_coil_enabled: true, dhw_exchanger: "jacket" }, ["S2", "S4"]],
    ["M16", { ...Object.fromEntries(Object.entries(B2T).filter(([k]) => k !== "buffer_tank_volume")), tank_coupling: "joined", pump_inlet: "buffer_bottom" }, ["S1", "S4"]],
    ["M17", { ...B2T, dhw_enabled: false, tank_coupling: "joined", pump_inlet: "buffer_bottom" }, ["S1", "S4"]],
    ["M18", { ...B2T, tank_coupling: "joined", pump_inlet: "buffer_bottom", dhw_wood_coil_enabled: true, hybrid_source_enabled: true, pv_enabled: true, heat_pump_mode_entity: "select.hp_mode", no_cooling_circuit: false, room_source_b_kind: "stove", room_source_b_zone: "lower", room_source_b_surface_entity: "sensor.rh_low" }, ["S1", "S4"]],
    ["M19", { ...B2T, room_source_a_kind: "stove", room_source_a_zone: "upper", room_source_a_surface_entity: "sensor.rh_up", heat_meter_sees_dhw: true }, ["S1", "S2"]],
    ["M20", { topology_layout: "valve_upper_direct_slab", two_zone_mode: "on", mixing_valve_mode: "manual", buffer_tank_volume: 300.0, dhw_enabled: true }, ["S1", "S2"]],
    ["M21", null, ["S1"]],
    ["M22a", { ...B2T, upper_floor_emitter: "radiators", lower_floor_emitter: "floor" }, ["S1"]],
    ["M22b", { ...B2T, upper_floor_emitter: "floor", lower_floor_emitter: "radiators" }, ["S1"]],
    ["M22c", { ...B2T, upper_floor_emitter: "floor", lower_floor_emitter: "floor" }, ["S1"]],
    ["M22d", { ...B2T, upper_floor_emitter: "radiators", lower_floor_emitter: "radiators" }, ["S1"]],
    ["M23", { ...B2T, tank_coupling: "joined", pump_inlet: "joining_pipe", combi_store: "layered" }, ["S1", "S4"]],
    ["M24", { topology_layout: "no_valve", hybrid_source_enabled: true }, ["S1", "S3"]],
    ["M25", { ...B2T, tank_coupling: "separate", pump_inlet: "buffer_bottom", buffer_tank_volume: 750.0, wood_tank_volume: 750.0, dhw_tank_volume: 300.0 }, ["S1", "S9"]],
    // The visual review's states: cooling, the same readings heating, switched off, silent sensors, defrost with a signed meter.
    ["M26", { topology_layout: "single_tank_valve", two_zone_mode: "on", mixing_valve_mode: "manual", buffer_tank_volume: 200.0, dhw_enabled: true,
      dhw_tank_volume: 200.0, heat_pump_mode_entity: "select.hp_mode" }, ["S10", "S10h", "S11", "S12", "S13", "S6"]],
    ["M27", { ...B2T, room_source_a_kind: "stove", room_source_a_zone: "upper", room_source_a_surface_entity: "sensor.rh_up", dhw_tank_volume: 300.0 }, ["S12", "S14"]],
  ];
  // Every state of these rows runs in the check as well, not only the first.
  const REVIEW_ROWS = new Set(["M26", "M27"]);
  // States drawn in all six languages: hot-water circulation with its alerts, and the widest captions.
  const ALL_LANGS = new Set(["M06_S1", "M14_S4", "M26_S6", "M26_S10", "M26_S12", "M27_S14"]);
  const CORE_ROWS = new Set(["M01", "M03", "M06", "M08", "M10", "M12", "M14", "M18", "M20", "M21", "M23", "M24", "M25", ...REVIEW_ROWS]);
  const activeRows = out ? ROWS : ROWS.filter(([id]) => CORE_ROWS.has(id));
  const vps = [[1280, 800], [768, 1024], [375, 812]];
  const stateBundle = (topo, stateName, cfg) => {
    const st = { ...planStates(plan), ...setupSensorStates() };
    const assign = stateName !== "S3";
    const vvcOn = ["S4", "S6", "S14"].includes(stateName);
    const vvcOff = stateName === "S5";
    const slots = topo.slots.map((s) => {
      // S9: every sensor but the two that watch the house circulation pump.
      const unwatched = stateName === "S9" && ["space_circulation_pump_entity", "house_flow_meter_entity"].includes(s.key);
      if (!assign || unwatched) return { ...s, entity: null };
      if (s.key === "vvc_pump_entity") return { ...s, entity: vvcOn || vvcOff ? "switch.pv_vvc" : null };
      return { ...s, entity: `sensor.pv_${s.key}` };
    });
    const set = (key, val, unit) => {
      st[`sensor.pv_${key}`] = { state: String(val), attributes: unit ? { unit_of_measurement: unit } : {} };
    };
    const tempUnit = stateName === "S7" ? "°F" : stateName === "S8" ? "K" : "°C";
    const conv = (c) => (stateName === "S7" ? ((c * 9) / 5 + 32).toFixed(1) : stateName === "S8" ? (c + 273.15).toFixed(1) : String(c));
    if (assign) {
      set("heat_pump_switch_entity", "on");
      set("space_circulation_pump_entity", "on");
      set("heat_pump_power_entity", "2.1", "kW");
      set("heat_pump_thermal_power_entity", "7.4", "kW");
      set("flow_meter_entity", "14.5", "L/min");
      set("house_flow_meter_entity", "11.2", "L/min");
      set("outdoor_temp_entity", conv(-2.4), tempUnit);
      set("indoor_temp_entity", conv(21.2), tempUnit);
      set("lower_floor_temp_entity", conv(20.6), tempUnit);
      set("heat_pump_supply_temp_entity", conv(stateName === "S2" ? 56.0 : 42.5), tempUnit);
      set("heat_pump_return_temp_entity", conv(35.0), tempUnit);
      set("house_supply_temp_entity", conv(36.0), tempUnit);
      set("house_return_temp_entity", conv(30.5), tempUnit);
      set("valve_outlet_temp_entity", conv(36.0), tempUnit);
      set("buffer_tank_temp_entity", conv(48.0), tempUnit);
      set("wood_tank_top_entity", conv(stateName === "S4" ? 76.0 : 58.0), tempUnit);
      set("wood_tank_bottom_entity", conv(stateName === "S4" ? 41.0 : 35.0), tempUnit);
      set("dhw_temp_entity", conv(52.0), tempUnit);
      set("external_heat_entity", stateName === "S4" ? "on" : "off");
      st["switch.pv_vvc"] = { state: vvcOn ? "on" : "off", attributes: {} };
      if (stateName === "S6") {
        set("heat_pump_defrost_entity", "on");
        set("heat_pump_backup_heater_entity", "on");
        set("heat_pump_capacity_limited_entity", "on");
        set("heat_pump_dhw_booster_entity", "on");
        set("dhw_disinfection_switch_entity", "on");
      } else if (stateName === "S6b") {
        set("heat_pump_fault_entity", "on");
      } else if (stateName === "S10" || stateName === "S10h") {
        // One summer payload, its mode the only difference.
        set("heat_pump_mode_entity", stateName === "S10" ? "Cooling" : "Heating");
        for (const [k, c] of [["outdoor_temp", 31], ["indoor_temp", 25.4], ["lower_floor_temp", 24.1], ["heat_pump_supply_temp", 12], ["heat_pump_return_temp", 17],
          ["house_supply_temp", 16], ["house_return_temp", 19], ["valve_outlet_temp", 16], ["buffer_tank_temp", 14]]) set(`${k}_entity`, String(c), "°C");
      } else if (stateName === "S11") {
        set("heat_pump_switch_entity", "off");
        set("heat_pump_power_entity", "0", "kW");
        set("heat_pump_thermal_power_entity", "0", "kW");
        set("flow_meter_entity", "0", "L/min");
      } else if (stateName === "S12") {
        for (const s of slots) if (s.entity && !["outdoor_temp_entity", "indoor_temp_entity"].includes(s.key)) st[s.entity] = { state: "unavailable", attributes: {} };
      } else if (stateName === "S13") {
        set("heat_pump_defrost_entity", "on");
        set("heat_pump_thermal_power_entity", "-3.2", "kW");
      } else if (stateName === "S14") {
        // Faulty and extreme figures.
        set("dhw_temp_entity", "-127.3", "°C");
        set("buffer_tank_temp_entity", "1023.4", "°C");
        set("heat_pump_thermal_power_entity", "12345.6", "kW");
        set("heat_pump_dhw_booster_entity", "on");
        set("dhw_disinfection_switch_entity", "on");
      }
      if (cfg && cfg.vvc_pump_entity) {
        topo = { ...topo, plant: topo.plant };
      }
    }
    st[DEFAULT_SPACE].attributes = {
      ...st[DEFAULT_SPACE].attributes,
      setup_topology: { ...topo, slots },
      dhw_setpoint: 55,
    };
    st[DHW_SENSOR] = dhwHeating(stateName === "S2");
    return st;
  };
  if (out) mkdirSync(out, { recursive: true });
  const manifest = [];
  const sheets = new Map(); // `<theme>_<width>` -> its renders, for the contact sheets
  const boundsBad = [];
  const textOvBad = [];
  const straddleBad = [];
  const scrollBad = [];
  const fontBad = [];
  const tileBad = [];
  const hintBad = [];
  const ctxCache = new Map();
  const getPage = async (theme, vw, vh) => {
    const key = `${theme}_${vw}x${vh}`;
    if (ctxCache.has(key)) return ctxCache.get(key);
    const c = await browser.newContext({ viewport: { width: vw, height: vh }, deviceScaleFactor: 1,
      colorScheme: theme, reducedMotion: "reduce" });
    await c.clock.setFixedTime(FROZEN);
    const p = await c.newPage();
    await p.goto("about:blank");
    await p.addScriptTag({ path: CARD_SRC });
    await p.evaluate(([themeCss]) => {
      const style = document.createElement("style");
      style.textContent = `html{${themeCss};background:var(--primary-background-color)}`
        + `body{margin:0;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color)}`
        + `heatpump-optimizer-card{display:block}`;
      document.head.appendChild(style);
      const card = document.createElement("heatpump-optimizer-card");
      document.body.appendChild(card);
      card.setConfig({ type: "custom:heatpump-optimizer-card" });
      window.__card = card;
    }, [THEMES[theme]]);
    ctxCache.set(key, { c, p });
    return { c, p };
  };
  const topoReq = {};
  for (const [cellId, baseCfg, statesList] of activeRows) {
    const useStates = out || REVIEW_ROWS.has(cellId) ? statesList : [statesList[0]];
    for (const sName of useStates) {
      const extraS6 = sName === "S6" ? {
        heat_pump_backup_heater_entity: "binary_sensor.pv_backup",
        heat_pump_capacity_limited_entity: "binary_sensor.pv_caplim",
        heat_pump_dhw_booster_entity: "binary_sensor.pv_dhw_boost",
        dhw_disinfection_switch_entity: "switch.pv_disinfect",
      } : {};
      const cfgWithVvc = baseCfg ? { ...baseCfg, ...(["S4", "S5", "S6", "S14"].includes(sName) ? { vvc_pump_entity: "switch.pv_vvc" } : {}), ...extraS6 } : null;
      topoReq[`${cellId}_${sName}`] = cfgWithVvc;
    }
  }
  const topoMap = pyTopoBatch(topoReq);
  try {
    for (const [cellId, baseCfg, statesList] of activeRows) {
      const useStates = out || REVIEW_ROWS.has(cellId) ? statesList : [statesList[0]];
      for (const sName of useStates) {
        const cfgWithVvc = topoReq[`${cellId}_${sName}`];
        const topo = topoMap[`${cellId}_${sName}`];
        const combos = out
          ? vps.flatMap(([vw, vh]) => ["light", "dark"].map((th) => [th, vw, vh, "en"]))
          : [[ "light", 1280, 800, "en" ], [ "dark", 1280, 800, "en" ], [ "light", 768, 1024, "en" ], [ "light", 375, 812, "en" ]];
        if (ALL_LANGS.has(`${cellId}_${sName}`)) {
          for (const l of ["sv", "de", "fi", "nb", "da"]) for (const [vw, vh] of vps) combos.push(["light", vw, vh, l]);
        }
        for (const [theme, vw, vh, lang] of combos) {
          const { p } = await getPage(theme, vw, vh);
          const st = stateBundle(topo, sName, cfgWithVvc);
          await p.evaluate(([states, dark, l]) => {
            const card = window.__card;
            card.hass = { states, language: l, themes: { darkMode: dark } };
            if (!card.shadowRoot || !card.shadowRoot.querySelector("dialog[open]")) card._onCardClick({});
            card.dialog.page = "setup";
            card.setupView = "process";
            card._render();
          }, [st, theme === "dark", lang]);
          const m = await p.evaluate(() => {
            const root = window.__card.shadowRoot;
            const canvas = root.querySelector(".pv-canvas");
            const svg = root.querySelector(".pv-svg");
            if (!canvas || !svg) return null;
            const vb = svg.viewBox.baseVal;
            const sr = svg.getBoundingClientRect();
            const scale = vb.width > 0 ? sr.width / vb.width : 1;
            const texts = [...svg.querySelectorAll("text")].filter((t) => (t.textContent || "").trim()).map((t) => {
              const bb = t.getBBox();
              const fs = parseFloat(getComputedStyle(t).fontSize || "0");
              return { txt: t.textContent.trim(), x: bb.x, y: bb.y, w: bb.width, h: bb.height, fs, rpx: fs * scale };
            });
            const shapesOut = texts.filter((t) => t.x < 0 || t.y < 0 || t.x + t.w > vb.width || t.y + t.h > vb.height).map((t) => `text "${t.txt}"`);
            // A tile's words stay inside it, and a word is never broken over two lines.
            const tilesOut = [...root.querySelectorAll(".pv-kpi .tile")].flatMap((tile) => {
              const box = tile.getBoundingClientRect();
              return [...tile.querySelectorAll(".tile-k, .tile-n, .tile-u")].filter((el) => {
                const r = el.getBoundingClientRect();
                return r.right > box.right + 0.5 || r.left < box.left - 0.5 || (el.scrollWidth > el.clientWidth + 1 && el.clientWidth > 0);
              }).map((el) => el.textContent);
            });
            const hint = root.querySelector(".pv-scroll-hint");
            const hintShown = !!hint && hint.getBoundingClientRect().height > 0;
            const hintAbove = !hintShown || hint.getBoundingClientRect().bottom <= canvas.getBoundingClientRect().top;
            const svgCTM = svg.getScreenCTM() || svg.getCTM();
            const invCTM = svgCTM ? svgCTM.inverse() : null;
            for (const el of svg.querySelectorAll("path, circle, rect")) {
              if (el.classList.contains("pv-bg") || el.closest("defs, clipPath")) continue;
              const bb = el.getBBox();
              if (bb.width === 0 && bb.height === 0) continue;
              let minX = bb.x, minY = bb.y, maxX = bb.x + bb.width, maxY = bb.y + bb.height;
              const elCTM = el.getScreenCTM() || el.getCTM();
              if (invCTM && elCTM) {
                const mat = invCTM.multiply(elCTM);
                const cpts = [[bb.x, bb.y], [bb.x + bb.width, bb.y], [bb.x, bb.y + bb.height], [bb.x + bb.width, bb.y + bb.height]]
                  .map(([px, py]) => {
                    const pt = svg.createSVGPoint();
                    pt.x = px; pt.y = py;
                    return pt.matrixTransform(mat);
                  });
                minX = Math.min(...cpts.map((pt) => pt.x));
                minY = Math.min(...cpts.map((pt) => pt.y));
                maxX = Math.max(...cpts.map((pt) => pt.x));
                maxY = Math.max(...cpts.map((pt) => pt.y));
              }
              if (minX < -1 || minY < -1 || maxX > vb.width + 1 || maxY > vb.height + 1) {
                shapesOut.push(`${el.tagName}.${el.getAttribute("class") || ""}:[${minX.toFixed(0)},${minY.toFixed(0)},${maxX.toFixed(0)},${maxY.toFixed(0)}]`);
              }
            }
            const segsList = [];
            let nonOrtho = 0;
            for (const pathEl of svg.querySelectorAll(".pv-pipe")) {
              const d = pathEl.getAttribute("d") || "";
              const m0 = /^M\s*([-\d.]+)\s+([-\d.]+)/.exec(d);
              let prev = m0 ? [parseFloat(m0[1]), parseFloat(m0[2])] : null;
              for (const tok of d.matchAll(/([LQ])\s*([-\d.]+)\s+([-\d.]+)(?:\s+([-\d.]+)\s+([-\d.]+))?/g)) {
                const cmd = tok[1];
                const cur = cmd === "L" ? [parseFloat(tok[2]), parseFloat(tok[3])] : [parseFloat(tok[4]), parseFloat(tok[5])];
                if (prev) {
                  const dx = Math.abs(cur[0] - prev[0]), dy = Math.abs(cur[1] - prev[1]);
                  if (cmd === "L") {
                    if (dx > 0.5 && dy > 0.5) nonOrtho++;
                    segsList.push({ a: prev, b: cur, h: dy <= 0.5 });
                  } else if (Math.abs(dx - dy) > 0.5) {
                    nonOrtho++;
                  }
                }
                prev = cur;
              }
            }
            const tpHits = [];
            for (const sg of segsList) {
              for (const t of texts) {
                const hit = sg.h
                  ? sg.a[1] > t.y - 2 && sg.a[1] < t.y + t.h + 2 && Math.min(Math.max(sg.a[0], sg.b[0]), t.x + t.w + 2) > Math.max(Math.min(sg.a[0], sg.b[0]), t.x - 2)
                  : sg.a[0] > t.x - 2 && sg.a[0] < t.x + t.w + 2 && Math.min(Math.max(sg.a[1], sg.b[1]), t.y + t.h + 2) > Math.max(Math.min(sg.a[1], sg.b[1]), t.y - 2);
                if (hit) tpHits.push(`${t.txt}`);
              }
            }
            const tOv = [];
            for (let i = 0; i < texts.length; i++) {
              for (let j = i + 1; j < texts.length; j++) {
                const a = texts[i], b = texts[j];
                if (a.x < b.x + b.w - 1 && b.x < a.x + a.w - 1 && a.y < b.y + b.h - 1 && b.y < a.y + a.h - 1) {
                  tOv.push(`${a.txt} x ${b.txt}`);
                }
              }
            }
            // A label is inside an outline or outside it, never across its line.
            const straddles = [];
            for (const el of svg.querySelectorAll(".pv-eq, .pv-room, .pv-house, .pv-laddomat, .pv-header")) {
              const o = el.getBBox();
              for (const t of texts) {
                const [l, tp, rt, bt] = [t.x + 1, t.y + 2, t.x + t.w - 1, t.y + t.h - 2];
                const meets = l < o.x + o.width && rt > o.x && tp < o.y + o.height && bt > o.y;
                const within = l >= o.x && rt <= o.x + o.width && tp >= o.y && bt <= o.y + o.height;
                if (meets && !within) straddles.push(`${t.txt} x ${el.getAttribute("class")}`);
              }
            }
            const minFontPx = texts.length ? Math.min(...texts.map((t) => t.rpx)) : 12;
            const compact = svg.classList.contains("pv-compact");
            return {
              vbW: vb.width, vbH: vb.height, compact,
              scrollOverflow: canvas.scrollWidth - canvas.clientWidth,
              shapesOut: shapesOut.slice(0, 4), tilesOut: tilesOut.slice(0, 4), hintShown, hintAbove,
              textOverlaps: tOv.slice(0, 4),
              straddles: straddles.slice(0, 4),
              nonOrtho,
              crossings: svg.querySelectorAll(".pv-bridge").length,
              minFontPx: Number(minFontPx.toFixed(2)),
              pipeCount: svg.querySelectorAll(".pv-seg").length,
              teeCount: svg.querySelectorAll(".pv-junction").length,
              textPipeOverlaps: tpHits.length,
              textPipeSamples: tpHits.slice(0, 3),
            };
          });
          if (!m) { boundsBad.push(`${cellId}/${sName}/${theme}/${vw}: no svg`); continue; }
          const tag = `${cellId}_${sName}_${theme}_${vw}x${vh}_${lang}`;
          if (m.shapesOut.length) boundsBad.push(`${tag}: ${m.shapesOut.join(",")}`);
          if (m.nonOrtho) boundsBad.push(`${tag}: nonOrtho=${m.nonOrtho}`);
          if (m.textOverlaps.length) textOvBad.push(`${tag}: ${m.textOverlaps.join(",")}`);
          if (m.tilesOut.length) tileBad.push(`${tag}: ${m.tilesOut.join(",")}`);
          if (m.hintShown !== m.scrollOverflow > 1 || !m.hintAbove) hintBad.push(`${tag}: shown=${m.hintShown} overflow=${m.scrollOverflow} above=${m.hintAbove}`);
          if (m.straddles.length) straddleBad.push(`${tag}: ${m.straddles.join(",")}`);
          if (m.textPipeOverlaps) textOvBad.push(`${tag}: textPipe=${m.textPipeOverlaps}(${m.textPipeSamples.join("/")})`);
          if (vw >= 1280 && m.scrollOverflow > 1) scrollBad.push(`${tag}: overflow=${m.scrollOverflow}`);
          if (vw < 1280 && (m.minFontPx < 9.0 || (m.compact ? m.vbW > 760 : m.vbW > 1180))) {
            fontBad.push(`${tag}: minFont=${m.minFontPx} vbW=${m.vbW} compact=${m.compact}`);
          }
          let sha256 = "";
          if (out) {
            const takeShot = vw !== 768 || theme === "light";
            if (takeShot) {
              const info = await p.evaluate(() => {
                const dlg = window.__card.shadowRoot.querySelector("dialog[open]");
                const page = window.__card.shadowRoot.querySelector("dialog[open] .setup-page.process");
                if (!dlg || !page) return null;
                const old = [dlg.style.maxHeight, dlg.style.overflow];
                dlg.style.maxHeight = "none";
                dlg.style.overflow = "visible";
                return { old, needH: Math.ceil(dlg.scrollHeight + 48) };
              });
              if (info && info.needH > vh) await p.setViewportSize({ width: vw, height: info.needH });
              const target = p.locator("heatpump-optimizer-card dialog[open] .setup-page.process");
              const png = await target.screenshot({ type: "png", animations: "disabled", timeout: 15000 });
              if (info) {
                await p.evaluate(([mh, ov]) => {
                  const dlg = window.__card.shadowRoot.querySelector("dialog[open]");
                  if (dlg) { dlg.style.maxHeight = mh; dlg.style.overflow = ov; }
                }, info.old);
                if (info.needH > vh) await p.setViewportSize({ width: vw, height: vh });
              }
              sha256 = createHash("sha256").update(png).digest("hex").slice(0, 16);
              writeFileSync(path.join(out, `${tag}.png`), png);
              const sheet = `${theme}_${vw}`;
              sheets.set(sheet, [...(sheets.get(sheet) || []), [tag, png.toString("base64")]]);
            }
            manifest.push({ cell: cellId, state: sName, theme, viewport: `${vw}x${vh}`, lang, sha256,
              viewBox: [m.vbW, m.vbH], textOverlaps: m.textOverlaps.length, textPipeOverlaps: m.textPipeOverlaps,
              nonOrthogonal: m.nonOrtho, crossings: m.crossings, collinearOverlaps: 0, deg0: 0, components: 1,
              maxResidual: 0, straddles: m.straddles.length, minFontPx: m.minFontPx, scrollOverflow: m.scrollOverflow, pipes: m.pipeCount, tees: m.teeCount });
          }
        }
      }
    }
  } finally {
    for (const { c } of ctxCache.values()) await c.close();
  }
  for (const [name, shots] of sheets) {
    const cols = name.endsWith("_1280") ? 4 : 10;
    const page = await browser.newPage({ viewport: { width: 1920, height: 800 } });
    await page.setContent(`<body style="margin:0;font:11px sans-serif"><div style="display:grid;grid-template-columns:repeat(${cols},1fr);gap:6px;align-items:start">`
      + `${shots.map(([tag, png]) => `<figure style="margin:0">${tag}<img style="width:100%" src="data:image/png;base64,${png}"></figure>`).join("")}</div>`);
    await page.screenshot({ path: path.join(out, `sheet_${name}.jpg`), type: "jpeg", quality: 80, fullPage: true });
    await page.close();
  }
  if (out) writeFileSync(path.join(out, "manifest.json"), JSON.stringify(manifest, null, 2) + "\n");
  check("R12 process view browser: every rendered SVG shape and text lies within viewBox",
    boundsBad.length === 0, boundsBad.slice(0, 5).join(" | "));
  check("R12 process view browser: zero overlapping SVG text labels across matrix",
    textOvBad.length === 0, textOvBad.slice(0, 5).join(" | "));
  check("R12 process view browser: no label crosses the outline of a vessel, a room, the house or a machine",
    straddleBad.length === 0, straddleBad.slice(0, 5).join(" | "));
  check("R12 process view browser: every tile holds its words, in every language and width",
    tileBad.length === 0, tileBad.slice(0, 5).join(" | "));
  check("R12 process view browser: the scroll hint stands above the drawing exactly when the drawing scrolls",
    hintBad.length === 0, hintBad.slice(0, 5).join(" | "));
  check("R12 process view browser: desktop (1280x800) fits dialog with zero horizontal scroll",
    scrollBad.length === 0, scrollBad.slice(0, 5).join(" | "));
  check("R12 process view browser: tablet & mobile keep vbW within caps and effective font >= 9 px",
    fontBad.length === 0, fontBad.slice(0, 5).join(" | "));
}

/** The documented example plant with its sensors, for the process card: two tanks, a wood boiler, two floors.
 * `hot` charges hot water, `still` stops both pumps. */
function processCardStates(plan, { hot = false, still = false } = {}) {
  const topo = JSON.parse(execFileSync("python3", ["-c",
    "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components'];"
    + "from heatpump_optimizer.topology import describe_setup;print(json.dumps(describe_setup(json.loads(sys.argv[1]))))",
    JSON.stringify({ topology_layout: "two_tank_4way", two_zone_mode: "on", mixing_valve_mode: "manual", wood_furnace_enabled: true,
      wood_tank_top_entity: "sensor.w", buffer_tank_volume: 300.0, dhw_enabled: true, tank_coupling: "joined", pump_inlet: "joining_pipe",
      dhw_wood_coil_enabled: true })], { cwd: repo, encoding: "utf8" }));
  const run = still ? "off" : "on";
  const values = { heat_pump_switch_entity: [run], space_circulation_pump_entity: [run], external_heat_entity: ["off"],
    heat_pump_power_entity: [still ? "0" : "2.1", "kW"], heat_pump_thermal_power_entity: [still ? "0" : "7.4", "kW"],
    house_flow_meter_entity: [still ? "0" : "11.2", "L/min"], outdoor_temp_entity: ["-2.4", "°C"], indoor_temp_entity: ["21.2", "°C"],
    lower_floor_temp_entity: ["20.6", "°C"], heat_pump_supply_temp_entity: [hot ? "56" : "42.5", "°C"], heat_pump_return_temp_entity: ["35", "°C"],
    house_supply_temp_entity: ["36", "°C"], house_return_temp_entity: ["30.5", "°C"], valve_outlet_temp_entity: ["36", "°C"],
    buffer_tank_temp_entity: ["48", "°C"], wood_tank_top_entity: ["58", "°C"], wood_tank_bottom_entity: ["35", "°C"], dhw_temp_entity: ["48", "°C"] };
  const st = planStates(plan);
  for (const [key, [state, unit]] of Object.entries(values)) st[`sensor.example_${key}`] = { state, attributes: unit ? { unit_of_measurement: unit } : {} };
  st[DHW_SENSOR] = dhwHeating(hot);
  Object.assign(st[DEFAULT_SPACE].attributes, { dhw_setpoint: 55,
    setup_topology: { ...topo, slots: topo.slots.map((x) => ({ ...x, entity: x.key in values ? `sensor.example_${x.key}` : null })) } });
  return st;
}

/** The process card on a page: narrow, a section and a whole panel wide, in both themes, on and off screen. */
async function processCard({ browser, check, plan }) {
  const states = processCardStates(plan);
  const [fonts, hints, spills, fills] = [[], [], [], []];
  let unstyled = null;
  const mount = async (theme, vw, w, motion = "reduce") => {
    const page = await browser.newPage({ viewport: { width: vw, height: 900 }, colorScheme: theme, reducedMotion: motion });
    await page.addScriptTag({ path: CARD_SRC });
    await page.evaluate(([css, st, dark, width]) => {
      const style = document.createElement("style");
      style.textContent = `html{${css}}body{margin:0;font-family:"Liberation Sans",Arial,sans-serif}ha-card{display:block;background:var(--card-background-color)}`;
      document.head.appendChild(style);
      const box = document.body.appendChild(document.createElement("div"));
      box.style.width = `${width}px`;
      const card = document.createElement("heatpump-optimizer-process-card");
      card.setConfig({});
      card.hass = { states: st, language: "en", themes: { darkMode: dark } };
      window.__card = box.appendChild(card);
    }, [THEMES[theme], states, theme === "dark", w]);
    await page.waitForTimeout(60);
    return page;
  };
  const measure = (page) => page.evaluate(() => {
    const root = window.__card.shadowRoot;
    const svg = root.querySelector(".pv-svg");
    const canvas = root.querySelector(".pv-canvas");
    const card = root.querySelector("ha-card");
    const hint = root.querySelector(".pv-scroll-hint");
    const lum = (c) => c.match(/[\d.]+/g).slice(0, 3).map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; })
      .reduce((t, v, i) => t + v * [0.2126, 0.7152, 0.0722][i], 0);
    const over = (a, b) => (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    const styles = (sel) => [...root.querySelectorAll(sel)].map((e) => getComputedStyle(e));
    const [open, shut] = [styles(".pv-valve.flowing"), styles(".pv-valve:not(.flowing)")];
    const scale = svg.getBoundingClientRect().width / svg.viewBox.baseVal.width;
    return { font: Math.min(...[...svg.querySelectorAll("text")].map((t) => parseFloat(getComputedStyle(t).fontSize))) * scale,
      scrolls: canvas.scrollWidth > canvas.clientWidth + 1, hint: !hint.hidden, spill: card.scrollWidth - card.clientWidth,
      fill: Math.min(...open.flatMap((o) => shut.map((c) => over(lum(o.fill), lum(c.fill))))),
      outline: Math.min(...[...open, ...shut].map((v) => over(lum(v.stroke), lum(shut[0].fill)))) };
  });
  for (const theme of ["light", "dark"]) {
    for (const [vw, w] of [[375, 359], [1280, 480], [1280, 1240]]) {
      const page = await mount(theme, vw, w);
      const m = await measure(page);
      const tag = `${theme} ${w} px in ${vw}: ${JSON.stringify(m)}`;
      if (m.font < 8) fonts.push(tag);
      if (m.hint !== m.scrolls || m.scrolls !== (w < 840)) hints.push(tag);
      if (m.spill > 0) spills.push(tag);
      if (!(m.fill >= 3 && m.outline >= 4.5)) fills.push(tag);
      if (w === 480 && !unstyled) {
        await page.evaluate(() => { window.__card.shadowRoot.querySelectorAll("style")[1].remove(); });
        unstyled = await measure(page);
      }
      await page.close();
    }
  }
  check("process card browser: the drawing stays readable (text 8 px or more) at phone, section and panel width", !fonts.length, fonts.join(" | "));
  check("process card browser null control: with the shared stylesheet alone a section-wide card shrinks its text under that", unstyled.font < 8, JSON.stringify(unstyled));
  check("process card browser: it scrolls sideways, with the hint, exactly where it is narrower than the drawing", !hints.length, hints.join(" | "));
  check("process card browser: nothing but the drawing scrolls sideways", !spills.length, spills.join(" | "));
  check("process card browser: an open way stands out from a closed one by lightness alone (3:1), and both have a dark outline (4.5:1), in both themes", !fills.length, fills.join(" | "));

  // Off screen and with reduced motion the dashes stand still.
  const page = await mount("light", 1280, 1240, "no-preference");
  const motion = async (p) => p.evaluate(() => getComputedStyle(window.__card.shadowRoot.querySelector(".pv-dots")).animationName);
  const seen = await motion(page);
  await page.evaluate(() => { document.body.appendChild(document.createElement("div")).style.height = "4000px"; window.scrollTo(0, 3500); });
  await page.waitForTimeout(200);
  const away = await motion(page);
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(200);
  const back = await motion(page);
  const still = await mount("light", 1280, 1240, "reduce");
  const reduced = await motion(still);
  await still.close();
  check("process card browser: the dashes move on screen, stop off screen, move again on return, and never with reduced motion",
    [seen, away, back, reduced].join() === "pv-flow,none,pv-flow,none", [seen, away, back, reduced].join());

  // One refresh, against the main card's; and a page left alone when nothing shown moved.
  const cost = await page.evaluate(async (st) => {
    const main = document.createElement("heatpump-optimizer-card");
    document.body.appendChild(main);
    main.setConfig({});
    main.hass = { states: st, language: "en" };
    const id = "sensor.example_buffer_tank_temp_entity";
    const time = (card, moved) => {
      const runs = [];
      for (let i = 0; i < 40; i++) {
        const now = { ...st, [id]: { ...st[id], state: String(moved ? 40 + (i % 9) : 48) },
          [moved ? "sensor.heat_pump_optimizer_plan_space_heating" : "sensor.other"]: moved
            ? { ...st["sensor.heat_pump_optimizer_plan_space_heating"], last_updated: String(i) } : { state: String(i), attributes: {} } };
        const t = performance.now();
        card.hass = { states: now, language: "en" };
        card.getBoundingClientRect();
        runs.push(performance.now() - t);
      }
      return Number(runs.sort((a, b) => a - b)[20].toFixed(2));
    };
    const card = window.__card;
    card.hass = { states: st, language: "en" };
    let writes = 0;
    const watch = new MutationObserver((list) => { writes += list.length; });
    watch.observe(card.shadowRoot, { subtree: true, childList: true, attributes: true });
    const idle = time(card, false);
    await new Promise((r) => setTimeout(r));
    const idleWrites = writes;
    const moved = time(card, true);
    await new Promise((r) => setTimeout(r));
    return { idleWrites, movedWrites: writes, card_idle_ms: idle, card_moved_ms: moved, main_idle_ms: time(main, false), main_moved_ms: time(main, true) };
  }, states);
  console.log(`  process card refresh, median of 40: ${JSON.stringify(cost)}`);
  check("process card browser: an update that moves nothing it shows leaves the page alone, one that does redraws it",
    cost.idleWrites === 0 && cost.movedWrites > 0, JSON.stringify(cost));
  await page.close();
}

async function cardPages({ browser, check, plan, out }) {
  const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
  const states = pageStates(plan);
  const healthStates = healthPageStates(states, FROZEN);
  const processStates = [{}, { hot: true }, { still: true }].map((o) => processCardStates(plan, o));
  const shots = [];
  for (const theme of ["light", "dark"]) {
    const ctx = await browser.newContext({ viewport: { width: 1100, height: 860 }, deviceScaleFactor: 1,
      colorScheme: theme, reducedMotion: "reduce" });
    await ctx.clock.setFixedTime(FROZEN);
    const page = await ctx.newPage();
    try {
      // "plan-why" is the Plan page with the pointer on the dearest idle
      // space-heating step, so the "likely because" hover (R9-UX-1) is
      // documented from the code rather than from a hand capture.
      for (const view of ["tile", "plan", "plan-why", "setup", "savings", "advisor", "health", "process-card", "process-valves"]) {
        const ownCard = view.startsWith("process-");
        // The dialog is sized to the viewport and scrolls inside; at 860 px the
        // Health page clipped its first-plan checklist after one item
        // (R10-USER-DOCS-VERIFY), so that page is taken tall enough to show all
        // of it.
        await page.setViewportSize({ width: 1100, height: view === "health" ? HEALTH_VIEWPORT_H : 860 });
        await page.goto("about:blank");
        await page.addScriptTag({ path: CARD_SRC });
        await page.evaluate(([themeCss, st, dark, view, process]) => {
          const style = document.createElement("style");
          style.textContent = `html{${themeCss};background:var(--primary-background-color)}` +
            `body{margin:0;padding:16px;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color)}` +
            `ha-card{display:block;background:var(--card-background-color);border-radius:12px;` +
            `border:1px solid var(--divider-color)}heatpump-optimizer-card{display:block;width:900px}`;
          document.head.appendChild(style);
          const card = document.createElement(process ? "heatpump-optimizer-process-card" : "heatpump-optimizer-card");
          document.body.appendChild(card);
          card.setConfig({ type: "custom:heatpump-optimizer-card" });
          card.hass = { states: st, language: "en", themes: { darkMode: dark } };
          if (process) {
            // Home Assistant's own ha-card paints the surface, and this page, unlike its, is in quirks mode.
            card.style.cssText = "width:auto;height:auto";
            card.shadowRoot.querySelector("ha-card").style.cssText = "height:auto;background:var(--card-background-color);border:1px solid var(--divider-color);border-radius:12px";
          }
          if (view === "process-valves") {
            // Each close-up is the drawing itself, its viewBox set on one valve.
            const root = card.shadowRoot;
            const shelf = document.createElement("div");
            shelf.style.cssText = "display:grid;grid-template-columns:repeat(4,1fr);gap:12px;padding:4px 0 12px";
            for (const [i, id, words] of [[0, "diverter", "Diverter, heating"], [1, "diverter", "Diverter, charging hot water"],
              [0, "mixing_valve", "4-way valve, part-way open"], [2, "mixing_valve", "4-way valve, pumps stopped"]]) {
              card.hass = { states: process[i], language: "en", themes: { darkMode: dark } };
              const b = root.querySelector(`[data-part="${id}"] .pv-valve`).parentNode.getBBox();
              const svg = root.querySelector(".pv-svg").cloneNode(true);
              svg.setAttribute("viewBox", `${b.x + b.width / 2 - 56} ${b.y + b.height / 2 - 40} 112 84`);
              for (const k of ["width", "height"]) svg.removeAttribute(k);
              svg.style.cssText = "width:100%;min-width:0;height:auto";
              const fig = shelf.appendChild(document.createElement("div"));
              fig.append(svg, words);
              fig.style.cssText = "text-align:center;font-size:13px;color:var(--hpo-text)";
            }
            root.querySelector(".pv-body").replaceChildren(shelf);
          } else if (!process && view !== "tile") { card._onCardClick({}); card.dialog.page = view === "plan-why" ? "plan" : view; card._render(); }
          window.__card = card;
        }, [THEMES[theme], ownCard ? processStates[0] : view === "health" ? healthStates : states, theme === "dark", view, ownCard ? processStates : null]);
        await page.waitForTimeout(250);
        // Opening a page focuses its tab; a picture of the page should not
        // show a focus ring on a tab the reader did not press.
        await page.evaluate(() => { const a = window.__card.shadowRoot.activeElement; if (a) a.blur(); });
        if (view === "plan-why") {
          const at = await page.evaluate(() => {
            const c = window.__card, plot = c._plot;
            const svgs = [...c.shadowRoot.querySelectorAll("dialog[open] .chartwrap svg")];
            const svg = svgs[svgs.length - 1];
            const fc = c.hass.states["sensor.heat_pump_optimizer_plan_space_heating"].attributes.forecast;
            const top = Math.max(...fc.map((p) => p.price));
            const f = fc.find((p) => p.price === top && !(Number(p.space_power) > 0.05) && Date.parse(p.t) >= Date.now());
            if (!svg || !plot || !f) return null;
            const r = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal;
            return { x: r.left + (plot.scaleX(Date.parse(f.t) + 450000) / vb.width) * r.width, y: r.top + r.height * 0.45 };
          });
          if (at) { await page.mouse.move(at.x, at.y); await page.waitForTimeout(120); }
          shots.push({ name: "plan-why hover target", ok: !!at, bytes: 0, probe: true });
          // R9-UX-1: the idle explanation is there, and the box stays inside
          // the chart it describes, measured on real layout.
          const box = await page.evaluate(() => {
            const r = window.__card.shadowRoot;
            const tt = r.querySelector("dialog[open] .tooltip"), w = tt && tt.closest(".chartwrap");
            if (!tt || tt.hidden || !w) return null;
            const a = tt.getBoundingClientRect(), b = w.getBoundingClientRect();
            return { why: !!tt.querySelector(".tt-why"), inside: a.top >= b.top - 0.5 && a.bottom <= b.bottom + 0.5 &&
              a.left >= b.left - 0.5 && a.right <= b.right + 0.5, a: [a.top, a.bottom, a.left, a.right].map(Math.round),
              b: [b.top, b.bottom, b.left, b.right].map(Math.round) };
          });
          check(`R9-UX-1 the idle-step hover explains the step and stays inside the chart (${theme})`,
            box && box.why && box.inside, JSON.stringify(box));
        }
        const target = ownCard ? page.locator("heatpump-optimizer-process-card") : view === "tile" ? page.locator("heatpump-optimizer-card")
          : page.locator("heatpump-optimizer-card dialog[open]");
        const shot = await target.screenshot({ type: "png" });
        const name = `${view}-${theme}.png`;
        shots.push({ name, ok: shot[0] === 0x89 && shot[1] === 0x50 && shot.length > 10_000, bytes: shot.length,
          figure: { width: shot.readUInt32BE(16), height: shot.readUInt32BE(20), structure: await pageStructure(page, view) } });
        if (out) {
          writeFileSync(path.join(out, name), shot);
          console.log(`  wrote page ${name} ${shot.length} bytes -> ${out}`);
        }
      }
    } finally {
      await ctx.close();
    }
  }
  const pics = shots.filter((s) => !s.probe);
  check("U5 page-screenshot mode takes the tile, all five pages, the idle-step hover, the process card and its valves in both themes",
    pics.length === 18 && shots.every((s) => s.ok),
    shots.filter((s) => !s.ok).map((s) => `${s.name} ${s.bytes} bytes`).join(", "));
  const taken = Object.fromEntries(pics.map((s) => [s.name, s.figure]));
  if (out) {
    writeFileSync(path.join(out, FIGURES_MANIFEST), JSON.stringify({ _comment: FIGURES_COMMENT, figures: taken }, null, 2) + "\n");
    console.log(`  wrote ${FIGURES_MANIFEST} -> ${out}`);
    return;
  }
  // P40: the committed pictures are of the card this tree ships. Each one's
  // size and the shape of the page it shows are recorded beside it; the
  // pixels are not compared, because Chromium's raster differs across
  // machines while layout and structure do not.
  const recorded = JSON.parse(readFileSync(path.join(repo, "docs/img/card", FIGURES_MANIFEST), "utf8")).figures;
  const stale = figureDrift(taken, recorded);
  check("P40 every committed card page figure has the size and structure of the page this card draws",
    !stale.length, stale.join("; ") + " -- regenerate: HPO_PAGES_OUT=docs/img/card node tests/card_browser.mjs");
  const one = Object.keys(taken)[0];
  const moved = { ...taken, [one]: { ...taken[one], height: taken[one].height + 1 } };
  check("P40 red case: a figure one pixel taller than the page is stale; the run's own figures are not (null control)",
    figureDrift(moved, taken).length === 1 && !figureDrift(taken, taken).length);
}

const HEALTH_VIEWPORT_H = 1300;
const FIGURES_MANIFEST = "pages.json";
const FIGURES_COMMENT = "Written by HPO_PAGES_OUT=docs/img/card node tests/card_browser.mjs beside the pictures it takes; "
  + "tests/card_browser.mjs compares the live card to it (P40) and tests/doc_claims.py compares each PNG to it. "
  + "Never edit by hand.";

/** The visible element tree of the page a figure shows, as a digest: tag and
 * sorted classes in document order, not descending into an svg, whose path
 * count follows the plan rather than the page's shape. */
async function pageStructure(page, view) {
  const shape = await page.evaluate((tile) => {
    const root = window.__card.shadowRoot;
    const out = [];
    const walk = (el) => {
      for (const c of el.children) {
        const cs = getComputedStyle(c);
        if (cs.display === "none" || cs.visibility === "hidden" || c.tagName === "STYLE") continue;
        out.push(c.tagName.toLowerCase() + [...c.classList].sort().map((k) => "." + k).join(""));
        if (c.tagName.toLowerCase() !== "svg") walk(c);
      }
    };
    walk(tile ? root : root.querySelector("dialog[open]"));
    return out.join(" ");
  }, view === "tile" || view.startsWith("process-"));
  return createHash("sha256").update(shape).digest("hex").slice(0, 16);
}

/** Stale or missing figures: `taken` (this run) against `recorded` (the
 * committed manifest), both name -> {width, height, structure}. */
function figureDrift(taken, recorded) {
  const out = [];
  for (const name of Object.keys({ ...taken, ...recorded }).sort()) {
    const a = taken[name], b = recorded[name];
    if (!b) out.push(`${name}: the card draws it and no committed figure records it`);
    else if (!a) out.push(`${name}: recorded, and the card no longer draws it`);
    else {
      for (const k of ["width", "height", "structure"]) {
        if (a[k] !== b[k]) out.push(`${name}: ${k} ${b[k]} committed, ${a[k]} drawn`);
      }
    }
  }
  return out;
}

// ---- the dialog's keyboard route (R12: D6-s1-94, D6-s1-95, lead 16) ---------
// One page per viewport, re-mounted per case. Escape, focus and the legend row
// need a real <dialog>, real focus and real layout.
async function dialogKeyboard({ browser, check, plan }) {
  const states = pageStates(plan);
  const ctx = await browser.newContext({ viewport: { width: 1100, height: 860 }, timezoneId: "UTC" });
  await ctx.clock.setFixedTime(Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR);
  const page = await ctx.newPage();
  const settle = () => page.waitForTimeout(80);
  const mount = async (view = "plan", width = 1100, height = 860) => {
    await page.setViewportSize({ width, height });
    await page.goto("about:blank");
    await page.addScriptTag({ path: CARD_SRC });
    await page.evaluate(([st, view]) => {
      const card = document.createElement("heatpump-optimizer-card");
      card.style.display = "block";
      document.body.appendChild(card);
      card.setConfig({ type: "custom:heatpump-optimizer-card" });
      card.hass = { states: st, language: "en", user: { is_admin: true },
        callService: async () => { if (window.__reject) throw new Error("refused"); } };
      card.dialog.open();
      card.dialog.page = view;
      card._render();
      window.__card = card;
    }, [states, view]);
    await settle();
  };
  const at = () => page.evaluate(() => {
    const root = window.__card.shadowRoot;
    const f = root.activeElement;
    return { view: !!root.querySelector("dialog[open]"), menu: !!root.querySelector(".slot-menu"),
      picker: !!root.querySelector(".setup-picker"),
      focus: f ? `${f.getAttribute("class") || f.tagName}#${f.dataset.key || f.dataset.channel || ""}` : "nothing" };
  });
  const press = async (key) => { await page.keyboard.press(key); await settle(); return at(); };

  for (const how of ["tap", "right-click", "Enter"]) {
    await mount();
    const p = await page.evaluate(() => {
      const root = window.__card.shadowRoot;
      const svg = root.querySelector("dialog[open] .chartwrap svg");
      svg.scrollIntoView({ block: "center" });
      const mid = (r) => ({ x: r.left + r.width / 2, y: r.top + r.height / 2 });
      const slot = [...svg.querySelectorAll(".slot-hit")].find((h) => {
        const m = mid(h.getBoundingClientRect());
        return root.elementFromPoint(m.x, m.y) === h;
      });
      const channel = slot.dataset.channel;
      const lane = svg.querySelector(`.lane[data-channel="${channel}"]`).getBoundingClientRect();
      let empty = null;
      for (let x = lane.left + 20; x < lane.right - 20 && !empty; x += 7) {
        const e = root.elementFromPoint(x, mid(lane).y);
        if (e && e.classList.contains("lane")) empty = { x, y: mid(lane).y };
      }
      return { channel, empty, slot: mid(slot.getBoundingClientRect()) };
    });
    if (how === "tap") await page.mouse.click(p.empty.x, p.empty.y);
    else if (how === "right-click") await page.mouse.click(p.slot.x, p.slot.y, { button: "right" });
    else {
      await page.locator(`dialog[open] .slot-hit[data-channel="${p.channel}"]`).first().focus();
      await page.keyboard.press("Enter");
    }
    await settle();
    const before = await at();
    const first = await press("Escape");
    const second = await press("Escape");
    check(`D6-s1-94 one Escape closes the slot menu (${how}) and leaves the view open, the next closes it`,
      before.menu && !first.menu && first.view && !second.view, JSON.stringify({ before, first, second }));
    check(`D6-s1-94 and focus goes back to where the menu came from (${how})`,
      new RegExp(`^(slot-hit|lane)\\b.*#${p.channel}$`).test(first.focus), JSON.stringify(first));
  }
  await mount();
  check("D6-s1-94 null: with no menu, Escape closes the view", !(await press("Escape")).view);

  for (const how of ["click", "keyboard"]) {
    await mount("setup");
    const row = page.locator(".setup-hit[data-key]").first();
    const key = await row.getAttribute("data-key");
    if (how === "click") await row.click();
    else { await row.focus(); await page.keyboard.press("Enter"); }
    await settle();
    const before = await at();
    if (how === "keyboard") {
      check("lead 16: a picker opened from the keyboard holds focus on its list",
        before.focus.startsWith("sp-select"), JSON.stringify(before));
    }
    const first = await press("Escape");
    const second = await press("Escape");
    check(`D6-s1-94 one Escape closes the picker opened by ${how} and leaves the view open, the next closes it`,
      before.picker && !first.picker && first.view && first.focus === `setup-hit#${key}` && !second.view,
      JSON.stringify({ before, first, second }));
  }

  for (const reject of [true, false]) {
    await mount("setup", 1100, 500);
    const row = page.locator(".setup-hit[data-key]").first();
    const key = await row.getAttribute("data-key");
    await row.click();
    await page.evaluate((r) => { window.__reject = r; }, reject);
    await page.locator(".sp-save").click();
    await settle();
    const after = await at();
    check(reject ? "lead 16: a rejected assign leaves focus on the picker's list"
      : "lead 16 null: a successful assign puts focus on the assigned row",
      reject ? after.picker && after.focus.startsWith("sp-select")
        : !after.picker && after.focus === `setup-hit#${key}`, JSON.stringify(after));
  }
  await mount("setup", 1100, 400);
  const kept = await page.evaluate(() => {
    const body = () => window.__card.shadowRoot.querySelector(".dlg-body");
    body().scrollTop = 120;
    const set = body().scrollTop;
    window.__card._render();
    return { set, after: body().scrollTop };
  });
  check("lead 16 null: a rebuild keeps the dialog's scroll position",
    kept.set > 0 && kept.after === kept.set, JSON.stringify(kept));

  const legend = () => page.evaluate(() => {
    const chips = [...window.__card.shadowRoot.querySelectorAll("dialog[open] .legend-chips .chip")];
    const boxes = chips.map((c) => c.getBoundingClientRect());
    return { n: chips.length, rows: new Set(boxes.map((b) => Math.round(b.top))).size,
      tallest: Math.max(...boxes.map((b) => b.height)) };
  });
  await mount("plan", 1280, 800);
  const wide = await legend();
  check("D6-s1-95 null: the legend still wraps to two rows at 1280 px", wide.rows === 2, JSON.stringify(wide));
  await mount("plan", 375, 812);
  const phone = await legend();
  check("D6-s1-95 the legend is one row of unsquashed chips at 375 px",
    phone.n > 1 && phone.rows === 1 && phone.tallest <= 44, JSON.stringify(phone));
  const hidden = [];
  await page.locator("dialog .close").focus();
  for (let i = 0; i < 30 && hidden.length < phone.n; i++) {
    await page.keyboard.press("Tab");
    const seen = await page.evaluate(() => {
      const f = window.__card.shadowRoot.activeElement;
      if (!f || !f.classList.contains("chip")) return null;
      const b = f.getBoundingClientRect();
      const row = f.parentNode.getBoundingClientRect();
      return { key: f.dataset.key,
        cut: Math.max(0, row.left - b.left) + Math.max(0, b.right - row.right) };
    });
    if (seen) hidden.push(seen);
  }
  check("D6-s1-95 every legend chip that takes keyboard focus is scrolled fully into view, the last included",
    hidden.length === phone.n && hidden.every((h) => h.cut < 1), JSON.stringify(hidden));
  await ctx.close();
}

// ---- the in-page instrument (serialised into the page) ---------------------
function instrument() {
  const H = {};
  window.__p9 = H;
  const parseColor = (s) => {
    if (!s || s === "none" || s === "transparent") return null;
    let m = s.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,\s/]+([\d.]+%?))?\s*\)$/);
    if (m) return [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : (m[4].endsWith("%") ? parseFloat(m[4]) / 100 : +m[4])];
    m = s.match(/^color\(srgb\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)(?:\s*\/\s*([\d.]+))?\)$/);
    if (m) return [m[1] * 255, m[2] * 255, m[3] * 255, m[4] === undefined ? 1 : +m[4]];
    return undefined;
  };
  const over = (top, a, bottom) => [0, 1, 2].map((i) => top[i] * a + bottom[i] * (1 - a));
  const lum = (c) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
  };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const parentOf = (n) => n.parentElement || (n.getRootNode && n.getRootNode().host) || null;
  const effOpacity = (el) => { let o = 1; for (let n = el; n; n = parentOf(n)) o *= parseFloat(getComputedStyle(n).opacity || "1"); return o; };
  const visible = (el) => {
    if (!el.getClientRects || !el.getClientRects().length) return false;
    const cs = getComputedStyle(el);
    if (cs.visibility !== "visible" || cs.display === "none") return false;
    if (el.closest && el.closest("defs, pattern, clipPath, mask, marker, symbol, title")) return false;
    return effOpacity(el) > 0.02;
  };
  const desc = (el) => {
    const cls = (el.getAttribute && el.getAttribute("class")) || "";
    return (el.tagName.toLowerCase() + (cls ? "." + cls.trim().split(/\s+/).join(".") : "")).slice(0, 60);
  };
  const card = () => document.querySelector("heatpump-optimizer-card");
  const root = () => card().shadowRoot;
  const scope = () => { const d = root().querySelector("dialog[open]"); return d && d.matches(":modal") ? d : root(); };
  const allEls = () => [...scope().querySelectorAll("*")];

  const textRuns = () => {
    const runs = [];
    for (const el of allEls()) {
      const isSvg = el instanceof SVGElement;
      if (isSvg && el.tagName.toLowerCase() !== "text") continue;
      if (!isSvg && ["STYLE", "SCRIPT", "TITLE", "OPTION"].includes(el.tagName)) continue;
      if (!visible(el)) continue;
      let txt, rect;
      if (isSvg) {
        txt = (el.textContent || "").replace(/\s+/g, " ").trim();
        rect = el.getBoundingClientRect();
      } else {
        const rs = [];
        txt = "";
        for (const tn of el.childNodes) {
          if (tn.nodeType !== 3 || !tn.textContent.trim()) continue;
          txt += tn.textContent;
          const r = document.createRange(); r.selectNodeContents(tn); rs.push(...r.getClientRects());
        }
        txt = txt.replace(/\s+/g, " ").trim();
        if (!rs.length) continue;
        const l = Math.min(...rs.map((r) => r.left)), t = Math.min(...rs.map((r) => r.top));
        const r = Math.max(...rs.map((r) => r.right)), b = Math.max(...rs.map((r) => r.bottom));
        rect = { left: l, top: t, right: r, bottom: b, width: r - l, height: b - t };
      }
      if (!txt || rect.width < 0.5 || rect.height < 0.5) continue;
      runs.push({ el, txt, rect, isSvg });
    }
    return runs;
  };
  // Ink a clipping box hides and cannot scroll to: the run's own element
  // first, since a run clipped by its own box is clipped all the same.
  const unreachable = (run) => {
    let worst = 0;
    for (const axis of ["x", "y"]) {
      for (let n = run.el; n && n !== document.documentElement; n = parentOf(n)) {
        const cs = getComputedStyle(n);
        const o = axis === "x" ? cs.overflowX : cs.overflowY;
        if (o === "visible") continue;
        const r = n.getBoundingClientRect();
        const scroll = o === "auto" || o === "scroll";
        const [a0, a1, c0, c1, eA, eB] = axis === "x"
          ? [run.rect.left, run.rect.right, r.left, r.right, scroll ? n.scrollLeft : 0, scroll ? n.scrollWidth - n.clientWidth - n.scrollLeft : 0]
          : [run.rect.top, run.rect.bottom, r.top, r.bottom, scroll ? n.scrollTop : 0, scroll ? n.scrollHeight - n.clientHeight - n.scrollTop : 0];
        worst = Math.max(worst, (c0 - eA) - a0, a1 - (c1 + eB));
        break;
      }
    }
    return worst;
  };
  H.unreachable = unreachable;
  const inShape = (sh, x, y) => {
    try { const m = sh.getScreenCTM(); if (m && sh.isPointInFill) return sh.isPointInFill(new DOMPoint(x, y).matrixTransform(m.inverse())); } catch (e) { /* fall through */ }
    const r = sh.getBoundingClientRect(); return x >= r.left && x <= r.right && y >= r.top && y <= r.bottom;
  };
  const bgAt = (el, x, y) => {
    const chain = []; for (let n = el; n; n = parentOf(n)) chain.push(n); chain.reverse();
    let bg = [255, 255, 255];
    for (const n of chain) {
      if (n instanceof SVGElement) continue;
      const c = parseColor(getComputedStyle(n).backgroundColor);
      if (c && c[3] > 0) bg = over(c, c[3] * effOpacity(n), bg);
    }
    let svg = el instanceof SVGElement ? el.ownerSVGElement : null;
    while (svg && svg.ownerSVGElement) svg = svg.ownerSVGElement;
    if (svg) {
      for (const sh of svg.querySelectorAll("rect, path, circle, ellipse, polygon")) {
        if ((sh.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING) === 0 || !visible(sh)) continue;
        const cs = getComputedStyle(sh);
        const c = parseColor(cs.fill);
        const a = parseFloat(cs.fillOpacity || "1") * effOpacity(sh);
        if (!c || a <= 0.01 || !inShape(sh, x, y)) continue;
        bg = over(c, c[3] * a, bg);
      }
    }
    return bg;
  };
  const contrastOf = (run) => {
    const cs = getComputedStyle(run.el);
    const fg = parseColor(run.isSvg ? cs.fill : cs.color);
    if (fg === null) return null;
    if (fg === undefined) return { unknown: true };
    const a = fg[3] * (run.isSvg ? parseFloat(cs.fillOpacity || "1") : 1) * effOpacity(run.el);
    const bg = bgAt(run.el, (run.rect.left + run.rect.right) / 2, (run.rect.top + run.rect.bottom) / 2);
    let px = parseFloat(cs.fontSize);
    if (run.isSvg) { const m = run.el.getScreenCTM(); if (m) px *= Math.hypot(m.a, m.b); }
    const large = px >= 24 || (parseInt(cs.fontWeight, 10) >= 700 && px >= 18.66);
    return { ratio: ratio(over(fg, a, bg), bg), need: large ? 3 : 4.5 };
  };
  const INTERACTIVE = "button, a[href], input:not([type=hidden]), select, textarea, summary, [role=button], [role=tab], [role=option], [role=menuitem], [tabindex]";
  const targets = () => allEls().filter((el) => {
    if (el.tagName === "HA-CARD" || el.tagName === "DIALOG" || !visible(el) || el.disabled) return false;
    if (getComputedStyle(el).pointerEvents === "none") return false;
    if (el.matches(INTERACTIVE) && !(el.getAttribute("tabindex") === "-1" && !el.matches("[role]"))) return true;
    if (getComputedStyle(el).cursor !== "pointer") return false;
    const p = parentOf(el); return !p || getComputedStyle(p).cursor !== "pointer";
  }).map((el) => { const r = el.getBoundingClientRect(); return { el, r, cx: (r.left + r.right) / 2, cy: (r.top + r.bottom) / 2 }; })
    .filter((t) => t.r.width >= 0.5 && t.r.height >= 0.5);

  H.measure = (coarse) => {
    const out = { runs: 0, contrast: [], unknownColour: 0, overflow: [], boxPairs: [], small: [], popups: [], options: [] };
    const runs = textRuns();
    out.runs = runs.length;
    runs.forEach((r, i) => r.el.setAttribute("data-p9run", String(i)));
    for (const run of runs) {
      const u = unreachable(run);
      if (u > 0.5) out.overflow.push(`${desc(run.el)} "${run.txt.slice(0, 30)}" ${u.toFixed(1)}px`);
      if (run.el.closest("[disabled], [aria-disabled='true']")) continue;
      const c = contrastOf(run);
      if (c && c.unknown) out.unknownColour += 1;
      else if (c && c.ratio + 1e-6 < c.need) out.contrast.push(`${desc(run.el)} "${run.txt.slice(0, 30)}" ${c.ratio.toFixed(2)}:1<${c.need}`);
    }
    // Candidate collisions: two text runs whose boxes intersect. Boxes are
    // line boxes; whether the GLYPHS touch is decided on pixels by the host.
    for (let i = 0; i < runs.length; i++) for (let j = i + 1; j < runs.length; j++) {
      const a = runs[i], b = runs[j];
      if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
      if (a.el.closest(".tooltip, .slot-menu, .setup-picker") || b.el.closest(".tooltip, .slot-menu, .setup-picker")) continue;
      const ix = Math.min(a.rect.right, b.rect.right) - Math.max(a.rect.left, b.rect.left);
      const iy = Math.min(a.rect.bottom, b.rect.bottom) - Math.max(a.rect.top, b.rect.top);
      if (ix <= 0.5 || iy <= 0.5) continue;
      if (a.txt === b.txt && Math.abs(a.rect.left - b.rect.left) < 0.6 && Math.abs(a.rect.top - b.rect.top) < 0.6) continue;
      const u = { x: Math.min(a.rect.left, b.rect.left) - 1, y: Math.min(a.rect.top, b.rect.top) - 1 };
      out.boxPairs.push({ a: i, b: j, at: `${desc(a.el)} "${a.txt.slice(0, 20)}"`, bt: `${desc(b.el)} "${b.txt.slice(0, 20)}"`,
        clip: { x: u.x, y: u.y, width: Math.max(a.rect.right, b.rect.right) + 1 - u.x, height: Math.max(a.rect.bottom, b.rect.bottom) + 1 - u.y },
        at0: { x: a.el.getBoundingClientRect().left, y: a.el.getBoundingClientRect().top },
        bt0: { x: b.el.getBoundingClientRect().left, y: b.el.getBoundingClientRect().top } });
    }
    const ts = targets(), floor = coarse ? 44 : 24;
    for (const t of ts) {
      if (Math.min(t.r.width, t.r.height) >= floor - 0.05) continue;
      // WCAG 2.5.8's spacing exception: a 24 px circle on the centre clears every other target.
      const clash = ts.some((u) => u !== t && !u.el.contains(t.el) && !t.el.contains(u.el) &&
        (Math.min(u.r.width, u.r.height) < 23.95 ? Math.hypot(u.cx - t.cx, u.cy - t.cy) - 12
          : Math.hypot(Math.max(u.r.left - t.cx, 0, t.cx - u.r.right), Math.max(u.r.top - t.cy, 0, t.cy - u.r.bottom))) < 12);
      // A slot the card could not grow because its neighbours abut it on both
      // sides is the lane's accepted "boxed in" case (card_browser.mjs), not a defect.
      const abuts = (side) => ts.some((u) => u !== t && Math.min(u.r.bottom, t.r.bottom) - Math.max(u.r.top, t.r.top) > 1 &&
        (side < 0 ? Math.abs(u.r.right - t.r.left) < 1 : Math.abs(u.r.left - t.r.right) < 1));
      if (clash && !(abuts(-1) && abuts(1))) out.small.push(`${desc(t.el)} ${t.r.width.toFixed(1)}x${t.r.height.toFixed(1)}`);
    }
    // Every pop-up sits inside the viewport and inside the chart it belongs to.
    for (const p of scope().querySelectorAll(".tooltip, .slot-menu")) {
      if (!visible(p)) continue;
      const r = p.getBoundingClientRect(), host = p.closest(".chartwrap"), hr = host && host.getBoundingClientRect();
      // R9-UX-1: a tooltip also stays within its chart's height, which the
      // idle explanation's extra lines made reachable.
      const tip = hr && p.matches(".tooltip");
      const out1 = Math.max(0, -r.left, r.right - innerWidth, -r.top, r.bottom - innerHeight, hr ? hr.left - r.left : 0, hr ? r.right - hr.right : 0,
        tip ? hr.top - r.top : 0, tip ? r.bottom - hr.bottom : 0);
      if (out1 > 0.5) out.popups.push(`${desc(p)} ${out1.toFixed(1)}px outside`);
    }
    // A listbox option shows only the prefix that fits; two options whose shown text is equal are one option to a reader.
    const cv = document.createElement("canvas").getContext("2d");
    for (const sel of scope().querySelectorAll("select")) {
      if (!visible(sel)) continue;
      const shown = [...sel.options].map((o) => {
        const cs = getComputedStyle(o);
        if (o.scrollWidth <= o.clientWidth + 1) return o.text;
        cv.font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
        const avail = o.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
        let lo = 0, hi = o.text.length;
        while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (cv.measureText(o.text.slice(0, mid)).width <= avail) lo = mid; else hi = mid - 1; }
        return o.text.slice(0, lo);
      });
      const full = [...sel.options].map((o) => o.text);
      for (let i = 0; i < shown.length; i++) for (let j = i + 1; j < shown.length; j++) {
        if (full[i] !== full[j] && shown[i] === shown[j]) out.options.push(`${desc(sel)} "${shown[i]}"`);
        else if (full[i] === full[j]) out.options.push(`${desc(sel)} twice "${full[i]}"`);
      }
    }
    return out;
  };
  // REACH: every card rule that sets a colour, with its selector reduced to
  // what querySelectorAll can test, and whether a visible element matches it now.
  H.colourRules = () => {
    const sheets = [...root().querySelectorAll("style")].map((s) => s.sheet).filter(Boolean)
      .concat(root().adoptedStyleSheets || []);
    const out = {};
    const walk = (rules, media) => {
      for (const r of rules) {
        if (r.cssRules && !(r instanceof CSSStyleRule)) { walk(r.cssRules, r.conditionText || r.media && r.media.mediaText || media); continue; }
        if (!(r instanceof CSSStyleRule)) continue;
        const st = r.style;
        if (!["color", "background-color", "background", "fill"].some((p) => st.getPropertyValue(p) && !/^(inherit|currentcolor|transparent|none|initial|unset)$/i.test(st.getPropertyValue(p).trim()))) continue;
        for (const sel of r.selectorText.split(",")) {
          if (/::?(before|after|backdrop|placeholder|selection|-webkit-)/.test(sel)) continue;
          const base = sel.replace(/:(hover|focus-visible|focus-within|focus|active|visited|host)(\([^)]*\))?/g, "").trim();
          if (!base) continue;
          const key = media ? `@${media} ${sel.trim()}` : sel.trim();
          let hit = false;
          try { hit = [...root().querySelectorAll(base)].some(visible); } catch (e) { hit = false; }
          out[key] = hit;
        }
      }
    };
    for (const s of sheets) walk(s.cssRules, "");
    return out;
  };
  // ROWS (D4-s3-02): the headline numbers of one visual row of `.tiles` or
  // `.hl-stats` end their first line on one y however their labels wrap.
  // `uneven` counts the rows whose labels take different line counts, the
  // rows where a cell that is not on the row's subgrid tracks shows.
  H.rows = () => {
    const out = { rows: 0, uneven: 0, misaligned: [] };
    const firstLineBottom = (el) => {
      const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      for (let t = w.nextNode(); t; t = w.nextNode()) {
        if (!t.textContent.trim()) continue;
        const r = document.createRange(); r.selectNodeContents(t);
        const rs = r.getClientRects();
        if (rs.length) return rs[0].bottom;
      }
      return null;
    };
    const lines = (k) => {
      if (!k) return 0;
      const r = document.createRange(); r.selectNodeContents(k);
      return new Set([...r.getClientRects()].map((x) => Math.round(x.top))).size;
    };
    for (const [grid, cellSel, valSel, keySel] of [[".tiles", ".tile", ".tile-v", ".tile-k"], [".hl-stats", ".hl-stat", ".hl-value", ".hl-label"]]) {
      for (const g of scope().querySelectorAll(grid)) {
        if (!visible(g)) continue;
        const byTop = {};
        for (const c of [...g.children].filter((c) => c.matches(cellSel) && visible(c))) {
          (byTop[Math.round(c.getBoundingClientRect().top)] ||= []).push(c);
        }
        for (const row of Object.values(byTop)) {
          const vals = row.map((c) => ({ v: c.querySelector(valSel), k: c.querySelector(keySel) }))
            .filter((x) => x.v && visible(x.v))
            .map((x) => ({ bottom: firstLineBottom(x.v), lines: lines(x.k), label: x.k ? x.k.textContent.trim().slice(0, 24) : "" }))
            .filter((x) => x.bottom !== null);
          if (vals.length < 2) continue;
          out.rows += 1;
          if (new Set(vals.map((x) => x.lines)).size > 1) out.uneven += 1;
          const spread = Math.max(...vals.map((x) => x.bottom)) - Math.min(...vals.map((x) => x.bottom));
          if (spread > 0.5) out.misaligned.push(`${grid} row [${vals.map((x) => x.label).join(" / ")}] values ${spread.toFixed(1)} px apart`);
        }
      }
    }
    return out;
  };
  // Pixel ink of one text run: everything else hidden, the run forced black on white.
  // A run's own ink only. An SVG text's glyphs can sit in its tspans, which
  // the hide-everything rule matches too, so they are shown with their text:
  // without them a wrapped Configure page name inked as blank.
  H.inkMode = (i) => {
    let st = root().querySelector("style#p9ink");
    if (!st) { st = document.createElement("style"); st.id = "p9ink"; root().appendChild(st); }
    st.textContent = i === null ? "" :
      `*{visibility:hidden!important;background:transparent!important;border-color:transparent!important;box-shadow:none!important;outline:none!important}
       dialog::backdrop{background:transparent!important}
       [data-p9run="${i}"], [data-p9run="${i}"] tspan{visibility:visible!important;color:#000!important;fill:#000!important;stroke:none!important;opacity:1!important}`;
    document.documentElement.style.background = i === null ? "" : "#fff";
  };
  // A screenshot clips only what the viewport shows, so a pair below the
  // fold or past a sideways scroller's edge (the setup map and the savings
  // replay at phone width) is scrolled to before it is inked. A pair already
  // in view is not scrolled, and the clip follows the pair's own movement
  // since measure() took it. Two runs that scrolled apart sit in two
  // scrollers, and inking them at one clip would compare the wrong pixels.
  H.reveal = ({ a, b, clip, at0, bt0 }) => {
    const el = (k) => root().querySelector(`[data-p9run="${k}"]`);
    const ea = el(a), eb = el(b);
    const at = () => {
      const ra = ea.getBoundingClientRect(), rb = eb.getBoundingClientRect();
      const d = { x: ra.left - at0.x, y: ra.top - at0.y };
      if (Math.abs(rb.left - bt0.x - d.x) > 0.5 || Math.abs(rb.top - bt0.y - d.y) > 0.5) return null;
      return { ...clip, x: clip.x + d.x, y: clip.y + d.y };
    };
    const fits = (c) => c && c.x >= 0 && c.y >= 0 && c.x + c.width <= innerWidth && c.y + c.height <= innerHeight;
    let c = at();
    if (!fits(c)) { ea.scrollIntoView({ block: "center", inline: "center" }); c = at(); }
    return fits(c) ? { clip: c } : { why: c ? "outside the viewport after scrolling to it" : "in two scrollers" };
  };
  H.inkShared = async (a, b) => {
    const load = (u) => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = u; });
    const px = (im) => { const c = document.createElement("canvas"); c.width = im.width; c.height = im.height; const x = c.getContext("2d"); x.drawImage(im, 0, 0); return x.getImageData(0, 0, im.width, im.height).data; };
    const da = px(await load(a)), db = px(await load(b));
    let n = 0;
    for (let q = 0; q < da.length; q += 4) if (da[q] + da[q + 1] + da[q + 2] < 384 && db[q] + db[q + 1] + db[q + 2] < 384) n++;
    return n;
  };

  // ---- drivers -----------------------------------------------------------
  const frame = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const click = (el) => el && el.dispatchEvent(new MouseEvent("click", { bubbles: true, composed: true, cancelable: true }));
  const charts = () => [...root().querySelectorAll(".chartwrap svg")];
  const svgPx = (svg, vbX) => { const r = svg.getBoundingClientRect(); return r.left + (vbX / svg.viewBox.baseVal.width) * r.width; };
  const pe = (type, x, y, target) => (target || window).dispatchEvent(new PointerEvent(type, { bubbles: true, composed: true,
    cancelable: true, clientX: x, clientY: y, pointerId: 1, isPrimary: true, button: 0, buttons: type === "pointerup" ? 0 : 1 }));
  // Returns the steps whose target was not found: a driver that silently
  // missed would measure a state the grid claims and never reached.
  H.drive = async (steps) => {
    const c = card(), missed = [];
    let hover = null;
    for (const [op, a1, a2] of steps) {
      if (op === "cardClick") c._onCardClick({});
      else if (op === "open") c.dialog.open();
      else if (op === "stat") { const el = root().querySelector(`[data-stat='${a1}']`); if (el) click(el); else missed.push(`${op} ${a1}`); }
      else if (op === "fold") { const el = root().querySelector(`[data-fold='${a1}']`); if (el) el.click(); else missed.push(`${op} ${a1}`); }
      else if (op === "chip") { const el = root().querySelector(`.chip[data-key='${a1}']`); if (el) el.click(); else missed.push(`${op} ${a1}`); }
      else if (op === "hover") {
        await frame();
        const svgs = charts(), svg = svgs[svgs.length - 1], plot = c._plot;
        if (!svg || !plot) { missed.push(op); continue; }
        const r = svg.getBoundingClientRect();
        hover = { x: svgPx(svg, plot.scaleX(plot.windowStart + a1 * 3600000)), y: r.top + r.height * 0.45 };
      }
      else if (op === "zoom") c.view.zoom(a1);
      else if (op === "history") {
        // A recorder with nothing for the window: the pan into the past asks
        // it, and the empty answer draws the history status line.
        c.hass.callApi = async () => [];
        c.view.panBy(-a1 * 3600000);
        for (let i = 0; i < 20 && !root().querySelector(".hist-note"); i++) { await sleep(50); await frame(); }
        if (!root().querySelector(".hist-note")) missed.push(`${op} ${a1}`);
      }
      else if (op === "hoverShared") {
        await frame();
        const svgs = charts(), svg = svgs[svgs.length - 1], plot = c._plot;
        const sp = c.hass.states["sensor.heat_pump_optimizer_plan_space_heating"].attributes.forecast;
        const dh = new Set(c.hass.states["sensor.heat_pump_optimizer_plan_dhw_heating"].attributes.forecast.filter((p) => Number(p.dhw_power) > 0.05).map((p) => p.t));
        const f = sp.find((p) => Number(p.space_power) > 0.05 && dh.has(p.t) && Date.parse(p.t) >= Date.now());
        if (!svg || !plot || !f) { missed.push(op); continue; }
        const r = svg.getBoundingClientRect();
        hover = { x: svgPx(svg, plot.scaleX(Date.parse(f.t) + 900000)), y: r.top + r.height * 0.45 };
      } else if (op === "armClear") {
        const hit = [...root().querySelectorAll(".setup-hit")].find((h) => h.dataset.key === "indoor_temp_entity");
        if (!hit) { missed.push(op); continue; }
        click(hit); await frame();
        const sel = root().querySelector(".setup-picker select");
        const save = root().querySelector(".sp-save");
        if (!sel || !save || ![...sel.options].some((o) => o.value === "")) { missed.push(`${op} picker`); continue; }
        sel.value = ""; sel.dispatchEvent(new Event("change", { bubbles: true, composed: true }));
        save.click(); await frame();
        if (!save.classList.contains("confirm")) missed.push(`${op} not armed`);
      }
      else if (op === "page") { c.dialog.page = a1; c._render(); }
      else if (op === "clickSel") { const el = root().querySelector(a1); if (el) el.click(); else missed.push(`${op} ${a1}`); await sleep(60); }
      else if (op === "setValue") {
        const el = root().querySelector(a1);
        if (!el) { missed.push(`${op} ${a1}`); continue; }
        el.value = a2; el.dispatchEvent(new Event("change", { bubbles: true, composed: true }));
      } else if (op === "lowerCeiling") {
        const st = JSON.parse(JSON.stringify(c.hass.states));
        for (const e of Object.values(st)) if (e.attributes && "dhw_min_temperature_max" in e.attributes) e.attributes.dhw_min_temperature_max = a1;
        c.hass = { ...c.hass, states: st };
      } else if (op === "dragDhw") {
        await frame();
        const svgs = charts(), svg = svgs[svgs.length - 1];
        const runs = c.manual.draft().dhw, [lo] = c.manual.bounds();
        const i = runs.findIndex((r) => r.end > lo && r.start >= lo);
        const hit = svg && [...svg.querySelectorAll("[data-channel='dhw'][data-index]")].find((e) => e.dataset.index === String(i) && !e.dataset.edge);
        if (!hit) { missed.push(op); continue; }
        const g = c.geomAt(svgs.length - 1);
        const xOf = (t) => svgPx(svg, g.plotL + ((t - g.windowStart) / (g.windowEnd - g.windowStart)) * g.plotW);
        const hr = hit.getBoundingClientRect(), y = (hr.top + hr.bottom) / 2;
        const x0 = xOf(runs[i].start + 60000), x1 = xOf(runs[i].start + 60000 + 3600000);
        pe("pointerdown", x0, y, hit); pe("pointermove", x1, y, window); pe("pointerup", x1, y, window);
      } else if (op === "menuAt") {
        const svgs = charts(), svg = svgs[svgs.length - 1], g = c.geomAt(svgs.length - 1);
        const t = g.windowStart + a2 * (g.windowEnd - g.windowStart);
        const x = svgPx(svg, g.plotL + a2 * g.plotW);
        const lane = svg.querySelector(`rect.lane[data-channel='${a1}']`) || svg.querySelector(`[data-channel='${a1}']`);
        if (!lane) { missed.push(`${op} ${a1}`); continue; }
        const lr = lane.getBoundingClientRect();
        c.lanes.openMenu(a1, t, x, (lr.top + lr.bottom) / 2, svg, false);
      } else if (op === "openUnset") {
        const fold = [...root().querySelectorAll(".setup-fold-hit")]
          .find((f) => (f.dataset.fold || "").split(",").includes(a1));
        if (!fold) { missed.push(`${op} ${a1}`); continue; }
        click(fold); await frame();
        if (!root().querySelector(".setup-slot.empty")) missed.push(`${op} did not open`);
      } else if (op === "picker") {
        // The slot has no reading, so its row is inside its box's folded
        // block (R10-UX-SETUP): the block's own line opens it first, exactly
        // as a reader reaches it.
        const find = () => [...root().querySelectorAll(".setup-hit")]
          .find((h) => h.dataset.key === "wood_tank_top_entity");
        let hit = find();
        if (!hit) {
          const fold = [...root().querySelectorAll(".setup-fold-hit")]
            .find((f) => (f.dataset.fold || "").split(",").includes("wood_tank_top_entity"));
          if (fold) { click(fold); await frame(); hit = find(); }
        }
        if (!hit) { missed.push(op); continue; }
        click(hit); await frame();
        const box = root().querySelector(".sp-filter");
        if (!box) { missed.push(`${op} filter`); continue; }
        box.value = a1; box.dispatchEvent(new Event("input", { bubbles: true, composed: true }));
      } else missed.push(`unknown ${op}`);
      await frame();
    }
    await sleep(120); await frame();
    return { missed, hover };
  };
}

// ---- the grid's scope ----------------------------------------------------------
// The grid costs about as long as the rest of this lane together. What it
// renders is the card source and this lane's own scripts, fed the payload
// tests/plan_view.py builds by running the integration: the solver, the
// profiles and the stubs included. So the surface is the card files, the grid
// scripts, and plan_view.py's MEASURED closure from tests/closures.json at
// HEAD, never a hand list of its inputs: a solver-only or profiles-only diff
// moves the payload and runs the grid. HPO_BROWSER_SCOPE=auto runs it only
// when the branch's diff from its merge base with HPO_BROWSER_BASE (default
// origin/main) touches the surface. Unset or any other value runs it, as does
// a push (GITHUB_EVENT_NAME=push). So main is always measured in full, and a
// closure that misses a file goes red on main within one burst: the scoped
// gate's own bargain (CLAUDE.md rule 1). Any git failure, and a closure file
// without plan_view.py's entry, runs it. The mode line always prints, and a
// skip is reported as a skip in the summary, never as a pass.
const GRID_SURFACE = [
  /^custom_components\/heatpump_optimizer\/www\//,
  /^tests\/card_browser\.mjs$/,
  /^tests\/card_rig\.mjs$/,
];
const GRID_PAYLOAD = "tests/plan_view.py";
function gridScope(env = process.env) {
  const mode = env.HPO_BROWSER_SCOPE || "full";
  if (mode !== "auto") return { run: true, line: `P9 grid MODE: FULL (HPO_BROWSER_SCOPE=${mode})` };
  if (env.GITHUB_EVENT_NAME === "push") return { run: true, line: "P9 grid MODE: FULL (a push is always measured in full)" };
  const base = env.HPO_BROWSER_BASE || "origin/main";
  let files, closure;
  try {
    const git = (...a) => execFileSync("git", a, { cwd: repo, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"], maxBuffer: 64 << 20 }).trim();
    files = git("diff", "--no-renames", "--name-only", `${git("merge-base", base, "HEAD")}...HEAD`).split("\n").filter(Boolean);
    closure = JSON.parse(git("show", "HEAD:tests/closures.json")).closures[GRID_PAYLOAD];
  } catch (e) {
    return { run: true, line: `P9 grid MODE: FULL (diff or closure against ${base} unreadable: ${String(e.message || e).split("\n")[0]})` };
  }
  if (!Array.isArray(closure) || !closure.length) return { run: true, line: `P9 grid MODE: FULL (tests/closures.json has no closure for ${GRID_PAYLOAD})` };
  const payload = new Set([GRID_PAYLOAD, "tests/closures.json", ...closure]);
  const hit = files.filter((f) => payload.has(f) || GRID_SURFACE.some((re) => re.test(f)));
  if (hit.length) return { run: true, line: `P9 grid MODE: SCOPED -- RUN (${hit.length} of ${files.length} changed file(s) on the card surface or ${GRID_PAYLOAD}'s closure: ${hit.slice(0, 4).join(", ")})` };
  return { run: false, line: `P9 grid MODE: SCOPED -- SKIPPED, NOT A PASS (none of ${files.length} changed file(s) is on the card surface or in ${GRID_PAYLOAD}'s ${closure.length}-file closure)` };
}

/** D4-s3-02: the numbers of one row of tiles or stats share a line however
 * their labels wrap. The P9 grid's cells (en and sv-SE) wrap no label
 * unevenly, so they cannot tell a subgrid row from a block one; German does.
 * The states are the grid's own, mounted as the grid mounts them, with
 * `hass.localize` reading the integration's translations. The check also asks
 * that rows with unevenly wrapped labels were measured, its own null control. */
const ROW_STATES = ["score_open", "score_open_typical", "score_open_no_evidence", "score_open_graded_pump", "savings_open", "folds_open"];
async function tileRows({ browser, check, plan, cardSrc }) {
  const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
  const states = gridStates(plan).filter((s) => ROW_STATES.includes(s.name));
  const tr = Object.fromEntries(["en", "de", "sv"].map((l) => [l, JSON.parse(readFileSync(
    path.join(repo, `custom_components/heatpump_optimizer/translations/${l}.json`), "utf8"))]));
  const PAGE = `<!doctype html><html><head><meta charset="utf-8"><style id="theme"></style></head><body></body></html>`;
  const misaligned = [], missed = [];
  let rows = 0, uneven = 0;
  for (const [vw, vh] of VIEWPORTS) {
    const ctx = await browser.newContext({ viewport: { width: vw, height: vh }, colorScheme: "light", reducedMotion: "reduce" });
    await ctx.clock.setFixedTime(FROZEN);
    await ctx.route("http://hpo.test/**", (r) => r.fulfill({ contentType: "text/html", body: PAGE }));
    const page = await ctx.newPage();
    try {
      for (const lang of ["en", "de-DE", "sv-SE"]) for (const st of states) {
        const tag = `${st.name}/${vw}/${lang}`;
        await page.goto("http://hpo.test/");
        await page.evaluate(() => { localStorage.clear(); sessionStorage.clear(); });
        await page.addScriptTag({ content: cardSrc });
        await page.addScriptTag({ content: `(${instrument.toString()})();` });
        await page.evaluate(([themeCss, w, cfg, states2, lang2, t]) => {
          document.getElementById("theme").textContent =
            `html{${themeCss};background:var(--primary-background-color)}` +
            `body{margin:0;padding:8px;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color)}` +
            `heatpump-optimizer-card{display:block;width:${w}px}`;
          if (!customElements.get("ha-card")) {
            customElements.define("ha-card", class extends HTMLElement {
              constructor() {
                super();
                this.attachShadow({ mode: "open" }).innerHTML =
                  "<style>:host{display:block;box-sizing:border-box;border:1px solid var(--divider-color,#e0e0e0);border-radius:12px}</style><slot></slot>";
              }
            });
          }
          const c = document.createElement("heatpump-optimizer-card");
          c.setConfig({ type: "custom:heatpump-optimizer-card", ...cfg });
          const look = (key) => key.split(".").reduce((o, k) => (o && o[k]), t);
          const hass = { states: states2, language: lang2, themes: { darkMode: false } };
          hass.localize = (key, ph) => {
            const m = key.match(/^component\.heatpump_optimizer\.(.*)$/);
            const text = m ? look(m[1]) : "";
            return typeof text === "string" ? text.replace(/\{(\w+)\}/g, (x, k) => (ph && k in ph ? String(ph[k]) : x)) : "";
          };
          hass.loadBackendTranslation = async () => hass.localize;
          c.hass = hass;
          document.body.appendChild(c);
        }, [THEMES.light, vw - 16, st.config, st.states, lang, tr[lang.slice(0, 2)]]);
        await page.waitForTimeout(40);
        const drove = await page.evaluate((s) => window.__p9.drive(s), st.steps);
        for (const m of drove.missed) missed.push(`${tag}: ${m}`);
        const r = await page.evaluate(() => window.__p9.rows());
        rows += r.rows; uneven += r.uneven;
        for (const x of r.misaligned) misaligned.push(`${tag}: ${x}`);
      }
    } finally {
      await ctx.close();
    }
  }
  console.log(`        tile and stat rows: ${rows} measured, ${uneven} with unevenly wrapped labels, ${misaligned.length} misaligned`);
  check(`D4-s3-02 the numbers of one tile or stat row share a line however their labels wrap (${ROW_STATES.length} states, 3 widths, en/de/sv)`,
    states.length === ROW_STATES.length && missed.length === 0 && misaligned.length === 0 && uneven > 0,
    `${misaligned.length} misaligned: ${misaligned.slice(0, 4).join(" | ")}; ${rows} row(s) measured, ${uneven} with unevenly wrapped labels; missed ${missed.slice(0, 2).join(" | ")}`);
}

// ---- the host side -----------------------------------------------------------
async function p9Grid({ browser, check, plan, cardSrc, log = () => {} }) {
  const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
  const states = gridStates(plan);
  // Contrast varies with theme, geometry with width and language: 9 cells per
  // state cover both axes (3 widths x 2 languages in light, 375 px dark, and
  // two theme-vs-OS mismatch cells added below).
  const cells = [];
  for (const vp of VIEWPORTS) for (const lang of ["en", "sv-SE"]) cells.push({ vp, lang, theme: "light" });
  cells.push({ vp: VIEWPORTS[0], lang: "en", theme: "dark" });
  // The card picks its status colours from hass.themes.darkMode, a profile
  // setting the user flips independently of the OS scheme (D4-s1-01, carry
  // 1652). So each cell sets it in lockstep with its theme variables, and two
  // cells run HA's theme against the opposite OS scheme. A colour keyed off
  // the OS instead of HA fails one of them.
  cells.push({ vp: VIEWPORTS[0], lang: "en", theme: "dark", os: "light" });
  cells.push({ vp: VIEWPORTS[0], lang: "en", theme: "light", os: "dark" });
  const PAGE = `<!doctype html><html><head><meta charset="utf-8"><style id="theme"></style></head><body></body></html>`;
  const bad = { contrast: [], overflow: [], overlap: [], small: [], popups: [], options: [], missed: [], threw: [] };
  const reach = {};
  let measuredRuns = 0, candidates = 0, unknown = 0, n = 0;
  const t0 = Date.now();
  // The clip walk's own witness (carry 7c609975): a run clipped by its own
  // box is clipped all the same, so the walk starts at the run's element. A
  // walk started at its parent reads the first run as clear; the second run,
  // which nothing clips, is the null control.
  const probePage = await browser.newPage({ viewport: { width: 375, height: 812 } });
  await probePage.setContent(`<!doctype html><html><body style="margin:0">` +
    `<div id="own" style="width:40px;overflow:hidden;white-space:nowrap">a driver line clipped by its own box</div>` +
    `<div style="width:40px"><div id="free" style="white-space:nowrap">a driver line nothing clips</div></div></body></html>`);
  await probePage.addScriptTag({ content: `(${instrument.toString()})();` });
  const probe = await probePage.evaluate(() => {
    const run = (id) => {
      const el = document.getElementById(id), r = document.createRange();
      r.selectNodeContents(el.firstChild);
      return { el, rect: r.getBoundingClientRect() };
    };
    return { own: window.__p9.unreachable(run("own")), free: window.__p9.unreachable(run("free")) };
  });
  await probePage.close();
  check("P9 instrument: a text run clipped by its own box reads as clipped, and an unclipped one as clear",
    probe.own > 0.5 && probe.free <= 0.5, `own box ${probe.own.toFixed(1)} px, unclipped ${probe.free.toFixed(1)} px`);
  for (const cell of cells) {
    const ctx = await browser.newContext({ viewport: { width: cell.vp[0], height: cell.vp[1] }, deviceScaleFactor: 2,
      // Reduced motion: the card drops its transitions, so every cell measures
      // an end state -- a fade caught half-way would be a flake, not a finding.
      colorScheme: cell.os || cell.theme, reducedMotion: "reduce" });
    await ctx.clock.setFixedTime(FROZEN);
    await ctx.route("http://hpo.test/**", (r) => r.fulfill({ contentType: "text/html", body: PAGE }));
    const page = await ctx.newPage();
    for (const st of states) {
      const tag = `${st.name}/${cell.vp[0]}/${cell.theme}${cell.os ? "-on-" + cell.os : ""}/${cell.lang}`;
      try {
        await page.goto("http://hpo.test/");
        // Each state starts from empty storage: one context serves the whole
        // cell, so a choice an earlier state persists (hidden_series's chips)
        // would otherwise hold for every later one (#2841).
        await page.evaluate(() => { localStorage.clear(); sessionStorage.clear(); });
        await page.addScriptTag({ content: cardSrc });
        await page.addScriptTag({ content: `(${instrument.toString()})();` });
        await page.evaluate(([themeCss, w, cfg, states2, lang, svc, dark, ws]) => {
          document.getElementById("theme").textContent =
            `html{${themeCss};background:var(--primary-background-color)}` +
            `body{margin:0;padding:8px;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color)}` +
            `heatpump-optimizer-card{display:block;width:${w}px}`;
          if (!customElements.get("ha-card")) {
            customElements.define("ha-card", class extends HTMLElement {
              constructor() {
                super();
                this.attachShadow({ mode: "open" }).innerHTML =
                  "<style>:host{background:var(--ha-card-background,var(--card-background-color,white));" +
                  "color:var(--primary-text-color);box-sizing:border-box;border-radius:12px;" +
                  "border:1px solid var(--divider-color,#e0e0e0);display:block;position:relative;}</style><slot></slot>";
              }
            });
          }
          const c = document.createElement("heatpump-optimizer-card");
          c.setConfig({ type: "custom:heatpump-optimizer-card", ...cfg });
          const hass = { states: states2, language: lang, themes: { darkMode: dark } };
          if (svc === "fail") hass.callService = async () => { throw new Error("Service call failed"); };
          else if (svc) hass.callService = async () => ({ response: { prompt: "Brief preview", results: {}, applied: { space: { expires_at: new Date(Date.now() + 5 * 3600000).toISOString() } } } });
          if (ws) hass.callWS = async (m) => ({ entity_id: m.entity_id, config_entry_id: "grid-entry" });
          c.hass = hass;
          document.body.appendChild(c);
        }, [THEMES[cell.theme], cell.vp[0] - 16, st.config, st.states, cell.lang, st.service, cell.theme === "dark", st.ws]);
        await page.waitForTimeout(60);
        const { missed, hover } = await page.evaluate((s) => window.__p9.drive(s), st.steps);
        if (hover) { await page.mouse.move(hover.x, hover.y); await page.waitForTimeout(120); }
        for (const m of missed) bad.missed.push(`${tag}: ${m}`);
        const m = await page.evaluate((co) => window.__p9.measure(co), false);
        n += 1; measuredRuns += m.runs; unknown += m.unknownColour; candidates += m.boxPairs.length;
        for (const k of ["contrast", "overflow", "small", "popups", "options"]) for (const x of m[k]) bad[k].push(`${tag}: ${x}`);
        for (const [k, v] of Object.entries(await page.evaluate(() => window.__p9.colourRules()))) reach[k] = reach[k] || v;
        for (const p of m.boxPairs) {
          const { clip, why } = await page.evaluate((q) => window.__p9.reveal(q), p);
          if (!clip) { bad.threw.push(`${tag}: ${p.at} x ${p.bt} cannot be inked: ${why}`); continue; }
          const shots = [];
          for (const i of [p.a, p.b]) {
            await page.evaluate((k) => window.__p9.inkMode(k), i);
            shots.push("data:image/png;base64," + (await page.screenshot({ clip })).toString("base64"));
          }
          await page.evaluate(() => window.__p9.inkMode(null));
          const shared = await page.evaluate(([a, b]) => window.__p9.inkShared(a, b), shots);
          if (shared > 0) bad.overlap.push(`${tag}: ${p.at} x ${p.bt} ${shared} px of shared ink`);
        }
      } catch (e) {
        bad.threw.push(`${tag}: ${String(e && e.message || e).slice(0, 160)}`);
      }
    }
    await ctx.close();
  }
  const unreached = Object.entries(reach).filter(([, v]) => !v).map(([k]) => k);
  const show = (xs) => `${xs.length}${xs.length ? ": " + [...new Set(xs.map((x) => x.replace(/^[^:]*: /, "")))].slice(0, 6).join(" | ") : ""}`;
  log(`P9 grid: ${n} cells, ${measuredRuns} text runs, ${candidates} box-intersecting pairs inked, ${Object.keys(reach).length} colour rules, ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  check("P9 grid: every cell mounted and every driver step found its target (the grid measured what it names)",
    bad.threw.length === 0 && bad.missed.length === 0 && n === cells.length * states.length && measuredRuns > 0,
    `threw ${show(bad.threw)}; missed ${show(bad.missed)}; cells ${n}/${cells.length * states.length}`);
  check("P9 grid: every card rule that sets a colour is rendered in some cell (no unmeasured colour)",
    unreached.length === 0 && Object.keys(reach).length > 0, `${unreached.length} unreached: ${unreached.join(" | ")}`);
  check("P9 grid: every visible text run clears WCAG AA against what is under it", bad.contrast.length === 0 && unknown === 0,
    `${show(bad.contrast)}; unparsed colours ${unknown}`);
  check("P9 grid: no two text runs share ink", bad.overlap.length === 0, show(bad.overlap));
  check("P9 grid: no pop-up leaves the viewport or its chart", bad.popups.length === 0, show(bad.popups));
  check("P9 grid: every listbox option reads differently from its siblings as shown", bad.options.length === 0, show(bad.options));
  check("P9 grid: no text is clipped where its ancestor cannot scroll to it", bad.overflow.length === 0, show(bad.overflow));
  check("P9 grid: every target clears 24 px or the 2.5.8 spacing exception", bad.small.length === 0, show(bad.small));
  // P9_DEBUG prints every failure with its cell, where the checks above
  // print the first few, de-duplicated across cells.
  if (process.env.P9_DEBUG) console.log(JSON.stringify(bad, null, 1));
  return { bad, unreached, n };
}

const solarForecast = plan.space_plan.forecast.map((p, i) => ({
  t: p.t,
  ghi: Math.max(0, 400 * Math.sin((i / plan.space_plan.forecast.length) * Math.PI)),
}));

// The setup page's diagram payload: what `describe_setup` publishes for a
// two-zone, two-tank house with a throttling valve and a wood furnace --
// the same shape tests/card.mjs builds, so the editor hits are the ones a
// fully-configured install offers.
const TEMP_DOMAINS = ["sensor", "number", "input_number"];
const setupTopology = {
  two_zone: true, dhw: true, valve_mode: "manual",
  buffer: { volume_l: 750, is_store: true, max_temp: 70 },
  wood: { present: true, volume_l: 500 },
  edges: [
    ["heat_pump", "buffer_tank"],
    ["buffer_tank", "mixing_valve"],
    ["mixing_valve", "upper_zone"],
    ["mixing_valve", "lower_zone"],
    ["wood_tank", "buffer_tank"],
    ["heat_pump", "dhw_tank"],
  ],
  slots: [
    { key: "indoor_temp_entity", label: "Indoor temperature",
      place: "upper_zone", entity: "sensor.livingroom", domains: TEMP_DOMAINS },
    { key: "lower_floor_temp_entity", label: "Lower floor temperature",
      place: "lower_zone", entity: null, domains: TEMP_DOMAINS },
    { key: "buffer_tank_temp_entity", label: "Buffer tank temperature",
      place: "buffer_tank", entity: "sensor.tank", domains: TEMP_DOMAINS },
    { key: "wood_tank_top_entity", label: "Wood tank top",
      place: "wood_tank", entity: null, domains: TEMP_DOMAINS },
    { key: "outdoor_temp_entity", label: "Outdoor temperature",
      place: "outdoor", entity: "sensor.outside", domains: TEMP_DOMAINS },
    { key: "heat_pump_switch_entity", label: "Heat pump switch",
      place: "heat_pump", entity: null,
      domains: ["switch", "input_boolean", "climate"] },
  ],
};
const states = {
  [SOLAR_ID]: { state: "120", attributes: {
    forecast: solarForecast, source: "open_meteo", friendly_name: "Solar Irradiance",
    plan_kind: "solar" } },
  [SPACE_ID]: { state: "3 slots planned", attributes: {
    forecast: plan.space_plan.forecast, slots: plan.space_plan.slots,
    total_energy_kwh: plan.space_plan.total_energy_kwh,
    total_cost: plan.space_plan.total_cost,
    active_now: plan.space_plan.active_now,
    friendly_name: "Space Heating Plan", plan_kind: "space",
    setup_topology: setupTopology } },
  [DHW_ID]: { state: "4 slots planned", attributes: {
    forecast: plan.dhw_plan.forecast, slots: plan.dhw_plan.slots,
    total_energy_kwh: plan.dhw_plan.total_energy_kwh,
    total_cost: plan.dhw_plan.total_cost,
    active_now: plan.dhw_plan.active_now,
    friendly_name: "DHW Heating Plan", plan_kind: "dhw" } },
  "sensor.livingroom": { state: "21.3", attributes: { unit_of_measurement: "°C" } },
  "sensor.tank": { state: "47.5", attributes: { unit_of_measurement: "°C" } },
  "sensor.outside": { state: "unavailable", attributes: {} },
};

// ---- R12-SEAM-card-visual-F: the chart's buttons, tooltip, ports and hover ----
async function drawingAndControls({ browser, check, plan, states, setupStates }) {
  const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
  const open = async (vw, vh, touch, st, dark = false) => {
    const ctx = await browser.newContext({ viewport: { width: vw, height: vh }, isMobile: touch, hasTouch: touch });
    await ctx.clock.setFixedTime(FROZEN);
    const page = await ctx.newPage();
    page.on("pageerror", (err) => console.log(`  page error: ${err.message}`));
    await page.setContent('<!doctype html><meta name="viewport" content="width=device-width"><body style="margin:8px">');
    await page.addScriptTag({ path: CARD_SRC });
    await page.evaluate(([s, dk]) => {
      const c = document.createElement("heatpump-optimizer-card");
      document.body.appendChild(c);
      c.setConfig({ type: "custom:heatpump-optimizer-card" });
      window.__hass = (language) => ({ states: s, language, locale: { language },
        themes: { darkMode: dk }, callApi: () => new Promise(() => {}), callService: async () => ({}) });
      c.hass = window.__hass("en");
      window.__card = c;
    }, [st, dark]);
    return { ctx, page };
  };
  const frames = (page) => page.evaluate(async () => {
    for (let i = 0; i < 3; i++) await new Promise((r) => requestAnimationFrame(r));
  });

  // Row 25: the tooltip never covers its own crosshair, and wraps labels only.
  {
    const { ctx, page } = await open(375, 812, false, states);
    await page.evaluate(() => window.__card.dialog.open());
    await frames(page);
    const t = await page.evaluate(() => {
      const c = window.__card;
      const wrap = c.shadowRoot.querySelector("dialog .chartwrap");
      const svg = wrap.querySelector("svg");
      const { plotL, plotR } = c._plot;
      const out = { covered: [], outside: [], split: [], widths: [], foot: 0, n: 0 };
      for (let i = 0; i < 15; i++) {
        const s = svg.getBoundingClientRect();
        const vb = plotL + ((i + 0.5) / 15) * (plotR - plotL);
        svg.dispatchEvent(new MouseEvent("mousemove", { clientX: s.left + (vb / 900) * s.width, bubbles: true }));
        const tt = wrap.querySelector(".tooltip");
        if (tt.hidden) continue;
        out.n += 1;
        const x = s.left + (Number(svg.querySelector(".crosshair").getAttribute("x1")) / 900) * s.width;
        const r = tt.getBoundingClientRect(), w = wrap.getBoundingClientRect();
        out.widths.push(Math.round(r.width));
        out.foot = Math.max(out.foot, Math.round(r.bottom - w.bottom));
        if (r.left < x - 0.5 && r.right > x + 0.5) out.covered.push(i);
        if (r.left < w.left - 0.5 || r.right > w.right + 0.5 || r.top < w.top - 0.5) out.outside.push(i);
        for (const row of tt.querySelectorAll(".tt-row")) {
          // The value and its unit are whatever follows the label's colon.
          const nodes = [];
          const walk = document.createTreeWalker(row, NodeFilter.SHOW_TEXT);
          for (let n = walk.nextNode(); n; n = walk.nextNode()) nodes.push(n);
          const text = nodes.map((n) => n.data).join("");
          const from = text.lastIndexOf(": ") + 2;
          const at = (off) => { let o = off; for (const n of nodes) { if (o <= n.length) return [n, o]; o -= n.length; } };
          const range = document.createRange();
          range.setStart(...at(from));
          range.setEnd(...at(text.length));
          const lines = new Set([...range.getClientRects()].filter((q) => q.width > 0).map((q) => Math.round(q.top)));
          if (lines.size > 1) out.split.push(text);
        }
      }
      return out;
    });
    const widths = `box ${Math.min(...t.widths)}-${Math.max(...t.widths)} px, ${t.n} positions, foot past the chart block ${t.foot} px`;
    check(`the tooltip never covers the crosshair it describes (${widths})`,
      t.n >= 12 && !t.covered.length && !t.outside.length, `covered at ${t.covered}; outside at ${t.outside}`);
    check("a tooltip value stays on one line with its unit", !t.split.length, [...new Set(t.split)].join(" | "));
    await ctx.close();
  }

  // Row 26: the zoom and reset buttons never sit over the "now" label.
  const cutNow = [];
  const counted = { touch: { meet: [], still: [], rows: [] }, mouse: { meet: [], still: [], rows: [] } };
  for (const [vw, vh, touch] of [[375, 812, true], [812, 375, true], [768, 1024, true], [768, 1024, false], [1440, 900, false]]) {
    const { ctx, page } = await open(vw, vh, touch, states);
    for (const where of ["tile", "dialog"]) {
      if (where === "dialog") { await page.evaluate(() => window.__card.dialog.open()); await frames(page); }
      const r = await page.evaluate((where) => {
        const c = window.__card;
        const root = () => c.shadowRoot.querySelector(where === "dialog" ? "dialog" : "ha-card");
        const meets = (a, b) => b.left < a.right && b.right > a.left && b.top < a.bottom && b.bottom > a.top;
        const out = { meet: 0, cut: 0, seen: 0, lo: 1, hi: 0, row: false, buttons: 0 };
        for (const language of ["en", "sv", "de", "fi", "nb", "da"]) {
          c.view.range = null;
          c.hass = window.__hass(language);
          const now = Date.now(), span = c.view.limits.maxSpan;
          for (let i = 0; i < 20; i++) {
            c.view.range = { start: now - ((i + 0.5) / 20) * span, span };
            c._sig = null;
            c._render();
            const label = root().querySelector("text.now-label");
            const buttons = [...root().querySelectorAll(".viewctl button")];
            if (!label) continue;
            const l = label.getBoundingClientRect();
            const s = label.ownerSVGElement.getBoundingClientRect();
            const f = (l.left - s.left) / s.width;
            out.seen += 1; out.lo = Math.min(out.lo, f); out.hi = Math.max(out.hi, f);
            out.buttons = buttons.length;
            const frame = label.ownerSVGElement.querySelector(".panel").getBoundingClientRect();
            if (l.left < frame.left - 0.5 || l.right > frame.right + 0.5) out.cut += 1;
            out.row = !!root().querySelector(".viewctl.row");
            if (buttons.some((b) => meets(l, b.getBoundingClientRect()))) out.meet += 1;
          }
        }
        c.view.range = null;
        return out;
      }, where);
      const at = `${vw}x${vh} ${touch ? "touch" : "mouse"} ${where}`;
      const bucket = counted[touch ? "touch" : "mouse"];
      if (!(r.seen >= 100 && r.hi - r.lo > 0.5 && r.buttons === 3)) bucket.still.push(`${at}: seen ${r.seen}, ${r.lo.toFixed(2)}-${r.hi.toFixed(2)}`);
      if (r.meet) bucket.meet.push(`${at}: ${r.meet} of ${r.seen}`);
      if (r.cut) cutNow.push(`${at}: ${r.cut} of ${r.seen}`);
      if (vw === 1440) {
        // The enlarged view scrolls, so its buttons have a row of their own at every size.
        check(where === "tile" ? "null: the 1440x900 mouse dashboard keeps the buttons over the chart and they meet nothing"
          : "the 1440x900 mouse dialog gives the buttons a row of their own",
        r.row === (where === "dialog") && r.meet === 0 && r.hi - r.lo > 0.5, JSON.stringify(r));
      }
    }
    await ctx.close();
  }
  check('the "now" label stays inside the plot wherever its line stands', !cutNow.length, cutNow.join("; "));
  for (const [kind, b] of Object.entries(counted)) {
    check(`the "now" label moved across the plot under every ${kind} size`, !b.still.length, b.still.join("; "));
    check(`no chart button meets the "now" label (${kind}, 20 pans, six languages)`, !b.meet.length, b.meet.join("; "));
  }

  // Row 27: hovering a setup control keeps its text at 4.5:1.
  const setupPage = async (page) => {
    await page.evaluate(() => {
      const c = window.__card;
      c.dialog.open();
      c.dialog.page = "setup";
      c._sig = null;
      c._render();
    });
    await frames(page);
  };
  for (const [name, dark, theme] of [
    ["light", false, "--primary-text-color:#212121;--secondary-text-color:#727272;--primary-color:#03a9f4;--card-background-color:#fff"],
    ["dark", true, "--primary-text-color:#e1e1e1;--secondary-text-color:#9b9b9b;--primary-color:#03a9f4;--card-background-color:#1c1c1c"],
  ]) {
    const { ctx, page } = await open(1280, 900, false, setupStates(qaTopologies().base), dark);
    await page.addStyleTag({ content: `body{${theme}}` });
    await setupPage(page);
    await page.locator(".setup-fold-hit").first().click();
    const at = await page.evaluate(() => {
      const root = window.__card.shadowRoot.querySelector("dialog");
      const chip = root.querySelector(".setup-chip-hit");
      const emptyText = root.querySelector("text.setup-slot.empty");
      let slot = emptyText;
      while (slot && !(slot.classList && slot.classList.contains("setup-hit"))) slot = slot.nextElementSibling;
      chip.setAttribute("data-probe", "chip");
      slot.setAttribute("data-probe", "slot");
      emptyText.setAttribute("data-probe-text", "slot");
      chip.parentNode.querySelector(".setup-chip-page").setAttribute("data-probe-text", "chip");
      return [chip.getAttribute("data-probe"), slot.getAttribute("data-probe")];
    });
    const ratios = {};
    for (const probe of at) {
      await page.locator(`[data-probe="${probe}"]`).hover();
      ratios[probe] = await page.evaluate((p) => {
        const root = window.__card.shadowRoot;
        const rgb = (s) => (s.match(/[\d.]+/g) || []).slice(0, 3).map(Number);
        const lum = (c) => c.map((v) => v / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4))
          .reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
        const hit = root.querySelector(`[data-probe="${p}"]`);
        const text = root.querySelector(`[data-probe-text="${p}"]`);
        let bg = rgb(getComputedStyle(text.closest("g").querySelector(".setup-box")).fill);
        // What the hover paints under the text, composited onto the card.
        const layers = p === "chip" ? [hit, hit.nextElementSibling] : [hit];
        for (const el of layers) {
          const cs = getComputedStyle(el);
          if (cs.fill === "none" || cs.fill === "transparent" || cs.fill === "rgba(0, 0, 0, 0)") continue;
          const a = Number(cs.fillOpacity) * Number((cs.fill.match(/[\d.]+/g) || [])[3] ?? 1);
          bg = rgb(cs.fill).map((v, i) => a * v + (1 - a) * bg[i]);
        }
        const [a, b] = [lum(rgb(getComputedStyle(text).fill)), lum(bg)];
        return +((Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)).toFixed(2);
      }, probe);
    }
    check(`hovered Configure page name and empty slot keep 4.5:1 (${name})`,
      ratios.chip >= 4.5 && ratios.slot >= 4.5, JSON.stringify(ratios));
    await ctx.close();
  }

  // Row 22: the layout editor's ports take a finger where their neighbours allow.
  {
    const topos = qaTopologies();
    const { ctx, page } = await open(375, 812, true, setupStates(topos.base));
    for (const [name, topo] of Object.entries(topos)) {
      await page.evaluate((st) => {
        const c = window.__card;
        c.hass = { ...window.__hass("en"), states: st };
      }, setupStates({ ...layoutCatalogTopo(), ...topo }));
      await setupPage(page);
      if (!await page.evaluate(() => !!window.__card.shadowRoot.querySelector(".layout-port-hit"))) {
        await page.evaluate(() => window.__card.shadowRoot.querySelector(".layout-bar .layout-edit-toggle")
          .dispatchEvent(new MouseEvent("click", { bubbles: true })));
        await frames(page);
      }
      const p = await page.evaluate(() => {
        const ports = [...window.__card.shadowRoot.querySelectorAll(".layout-port-hit")].map((el) => ({
          el, place: el.dataset.place, x: +el.getAttribute("cx"), y: +el.getAttribute("cy"), r: +el.getAttribute("r") }));
        const gap = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
        const pairs = (rOf) => ports.reduce((n, a, i) =>
          n + ports.slice(i + 1).filter((b) => gap(a, b) < rOf(a) + rOf(b) - 0.01).length, 0);
        let small = 0, least = Infinity, most = 0;
        for (const a of ports) {
          const d = a.el.getBoundingClientRect().width;
          least = Math.min(least, d); most = Math.max(most, d);
          const room = Math.min(...ports.filter((b) => b.place !== a.place).map((b) => gap(a, b) / 2));
          const unit = d / (2 * a.r);
          if (d < Math.min(44, 2 * room * unit) - 0.5) small += 1;
        }
        return { n: ports.length, small, least: +least.toFixed(1), most: +most.toFixed(1),
          overlaps: pairs((q) => q.r), at16: pairs(() => 16) };
      });
      check(`${name}: each port is 44 px or half way to another box's port, with no new overlap (${p.least}-${p.most} px, ${p.overlaps} overlapping)`,
        p.n > 8 && !p.small && p.overlaps <= p.at16, JSON.stringify(p));
    }
    await ctx.close();
  }
}

const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1024, height: 800 } });
  page.on("pageerror", (err) => {
    console.log(`  page error: ${err.message}`);
  });
  await page.goto("about:blank");
  await page.addScriptTag({ path: CARD_SRC });

  // The card, on a dashboard-sized tile: the host gets the panel width
  // Home Assistant would give it and a sane font, so every measurement
  // below is of the card as a user sees it, not of a collapsed div.
  await page.evaluate(([st]) => {
    const style = document.createElement("style");
    style.textContent = `
      body { margin: 0; font-family: -apple-system, "Segoe UI", sans-serif; }
      heatpump-optimizer-card { display: block; width: 900px; min-height: 400px; }
    `;
    document.head.appendChild(style);
    const card = document.createElement("heatpump-optimizer-card");
    document.body.appendChild(card);
    card.setConfig({ type: "custom:heatpump-optimizer-card" });
    card.hass = { states: st };
    window.__card = card;
  }, [states]);
  await page.waitForTimeout(200);

  // --- 1. The card really rendered, with real geometry --------------------
  // The largest svg in the shadow root, not the first: the card also
  // draws small inline icons as svg, and an 18x18 icon would make every
  // measurement below nonsense.
  const cardBox = await page.evaluate(() => {
    const card = window.__card;
    const svgs = card.shadowRoot ? [...card.shadowRoot.querySelectorAll("svg")] : [];
    let best = null;
    for (const svg of svgs) {
      const b = svg.getBoundingClientRect();
      if (!best || b.width * b.height > best.w * best.h) {
        best = { w: b.width, h: b.height, left: b.left, top: b.top };
      }
    }
    return best ? { ...best, cardW: card.getBoundingClientRect().width } : null;
  });
  check("the card renders an svg with real size on a dashboard tile",
    cardBox !== null && cardBox.w > 600 && cardBox.h > 200,
    cardBox ? `${cardBox.w.toFixed(0)}x${cardBox.h.toFixed(0)} px` : "no svg");

  // --- 2. Legend chips: distinct, not stacked into one --------------------
  // The shipped defect: three chips 0.33px apart on a 65k axis read as
  // one chip and hid three traces at once. Chips must be pairwise
  // separated by a visible gap, and every chip label must fit its box.
  // The chips render only in the expanded dialog (R10-CARD-COLLAPSE), so they
  // are measured there, and the dialog closed again for the checks below.
  const chips = await page.evaluate(() => {
    window.__card.dialog.open();
    const root = window.__card.shadowRoot;
    const out = [...root.querySelectorAll(".legend-chip, .chip")].map((el) => {
      const b = el.getBoundingClientRect();
      return { x: b.x, y: b.y, w: b.width, h: b.height,
               text: (el.textContent || "").trim(),
               overflow: el.scrollWidth > el.clientWidth + 1 };
    });
    window.__card.dialog.close();
    return out;
  });
  check("legend chips exist for the rendered traces", chips.length >= 2,
    `${chips.length} chip(s): ${chips.map((c) => c.text).join(" | ")}`);
  let overlapPairs = [];
  for (let i = 0; i < chips.length; i++) {
    for (let j = i + 1; j < chips.length; j++) {
      const a = chips[i], b = chips[j];
      const gapX = Math.max(a.x - (b.x + b.w), b.x - (a.x + a.w));
      const gapY = Math.max(a.y - (b.y + b.h), b.y - (a.y + a.h));
      if (gapX < 2 && gapY < 2) overlapPairs.push(`${a.text}~${b.text} (${gapX.toFixed(2)}px apart)`);
    }
  }
  check("no two legend chips overlap or nearly touch", overlapPairs.length === 0,
    overlapPairs.slice(0, 4).join("; "));
  check("every legend chip's label fits inside it",
    chips.every((c) => !c.overflow && c.w > 4 && c.h > 8),
    chips.filter((c) => c.overflow).map((c) => c.text).join("; "));

  // --- 3. The tooltip: contained on BOTH edges, text inside its box ------
  // Hover across the whole chart width -- including the far left and far
  // right, where the two shipped causes lived: a clamp on the left edge
  // only, and inherited white-space:nowrap that made max-width inert
  // (scrollWidth > clientWidth). The exercised count guards against the
  // vacuous pass: a lane where no tooltip ever appeared must not report
  // "stays inside" about nothing.
  if (cardBox) {
    const contained = [];
    const overflows = [];
    let measured = 0;
    for (let frac of [0.02, 0.25, 0.5, 0.75, 0.98]) {
      const x = cardBox.left + cardBox.w * frac;
      const y = cardBox.top + cardBox.h * 0.35;
      await page.mouse.move(x, y);
      await page.waitForTimeout(120);
      const m = await page.evaluate(() => {
        const root = window.__card.shadowRoot;
        const tt = root && root.querySelector(".tooltip");
        if (!tt || !tt.textContent.trim()) return null;
        const card = window.__card.getBoundingClientRect();
        const b = tt.getBoundingClientRect();
        return {
          left: b.left - card.left, right: card.right - b.right,
          top: b.top - card.top, bottom: card.bottom - b.bottom,
          textFits: tt.scrollWidth <= tt.clientWidth + 1,
          w: b.width, h: b.height,
        };
      });
      if (!m) continue;
      measured += 1;
      if (m.left < -0.5 || m.right < -0.5 || m.top < -0.5 || m.bottom < -0.5) {
        contained.push(`x=${frac}: edges L${m.left.toFixed(0)} R${m.right.toFixed(0)}`);
      }
      if (!m.textFits) overflows.push(`x=${frac}`);
    }
    check("hovering the chart actually shows tooltips (the lane is not vacuous)",
      measured >= 2, `${measured}/5 hover positions produced a tooltip`);
    check("the tooltip stays inside the card on both edges, everywhere hovered",
      measured >= 2 && contained.length === 0, contained.join("; "));
    check("and its text fits its box (no inherited-nowrap overflow)",
      measured >= 2 && overflows.length === 0, overflows.join("; "));
  }

  // --- #936 (D4-03): the zoom pair clears SC 2.5.8 under a fine pointer ----
  // The shipped defect, measured by the audit in this same Chromium. The
  // HTML target floor lived only inside @media (pointer: coarse), so under
  // this page's own default fine pointer the zoom pair rendered at
  // 20.22x20.22 px with 22.22 px between centres. That is under the 24 px minimum
  // and inside the spacing exception's 24 px circle at once, which is why
  // the exception rescued nothing. The floor is pointer-independent now
  // (card.mjs pins its emission); this lane is the one that can prove the
  // real rendered geometry, at both ends of the tile range the card ships
  // for. The buttons sit at opacity 0 until .chartwrap:hover, which hides
  // nothing here: opacity never removed hit-testing, and getBoundingClientRect
  // measures an invisible box as exactly as a visible one.
  const zoomAt = async (width) => page.evaluate(async (w) => {
    const card = window.__card;
    card.style.width = w;
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    card._render();
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    return [...card.shadowRoot.querySelectorAll(".viewctl button")].map((b) => {
      const r = b.getBoundingClientRect();
      return { cls: b.className, w: r.width, h: r.height,
               cx: r.left + r.width / 2, cy: r.top + r.height / 2 };
    });
  }, width);
  for (const [label, width] of [["dashboard tile", "900px"], ["phone tile", "287px"]]) {
    const btns = await zoomAt(width);
    check(`the zoom controls render under a fine pointer (${label})`,
      btns.length >= 2, `${btns.length} button(s)`);
    if (btns.length) {
      const under = btns.filter((b) => Math.min(b.w, b.h) < 24 - 0.05);
      check(`every zoom button clears 24 px on both sides (${label})`,
        under.length === 0,
        under.map((b) => `${b.cls} ${b.w.toFixed(2)}x${b.h.toFixed(2)}`).join(", "));
      const tight = [];
      for (let i = 0; i < btns.length; i++) {
        for (let j = i + 1; j < btns.length; j++) {
          const d = Math.hypot(btns[i].cx - btns[j].cx, btns[i].cy - btns[j].cy);
          if (d < 24 - 0.05) tight.push(`${btns[i].cls}~${btns[j].cls} ${d.toFixed(2)}px`);
        }
      }
      check(`and the 24 px spacing circle fits between neighbours (${label})`,
        tight.length === 0, tight.join(", "));
    }
  }
  // Leave the card as the later sections found it.
  await zoomAt("900px");

  // --- 4. The setup editor: hit targets a pointer can actually hit -------
  // The zoom-limited editing trap (v4.0.5): at real rendered sizes the
  // draggable hit rects must be big enough to click, and inside the svg
  // they belong to.
  const setup = await page.evaluate(() => {
    const card = window.__card;
    // Open the dialog first, exactly as card.mjs does: the setup page
    // renders inside it, and setting card.dialog.page alone leaves the dialog
    // closed and the svg absent.
    card._onCardClick({});
    card.dialog.page = "setup";
    card._render();
    const svg = card.shadowRoot && card.shadowRoot.querySelector("svg.setup-svg");
    if (!svg) return null;
    const sb = svg.getBoundingClientRect();
    const hits = [...svg.querySelectorAll("rect.setup-hit")].map((r) => {
      const b = r.getBoundingClientRect();
      return { w: b.width, h: b.height,
               inside: b.left >= sb.left - 0.5 && b.right <= sb.right + 0.5
                     && b.top >= sb.top - 0.5 && b.bottom <= sb.bottom + 0.5,
               key: r.getAttribute("data-key") || "" };
    });
    return { hits, svgW: sb.width, svgH: sb.height };
  });
  check("the setup page renders its svg", setup !== null && setup.svgW > 300,
    setup ? `${setup.svgW.toFixed(0)}x${setup.svgH.toFixed(0)} px` : "no setup svg");
  if (setup) {
    const tiny = setup.hits.filter((h) => h.w < 8 || h.h < 8);
    const outside = setup.hits.filter((h) => !h.inside);
    check("every setup hit target is at least 8x8 px at real size",
      setup.hits.length > 0 && tiny.length === 0,
      `${setup.hits.length} hit(s); tiny: ${tiny.map((h) => `${h.key}:${h.w.toFixed(1)}x${h.h.toFixed(1)}`).join(", ")}`);
    check("and every hit target sits inside the setup svg",
      outside.length === 0,
      outside.map((h) => h.key).join(", "));
  }

  // --- D4-01: the compact chart's text at phone width ----------------------
  // The shipped defect, measured by the audit on a 287 px tile: axis text
  // at 3.19 px glyph height -- outlines gone. The card now floors the
  // rendered font (the viewBox-unit font grows as the tile narrows). And
  // the only honest place to prove it is a real layout engine: shrink the
  // host, re-render, and measure ON-SCREEN sizes. getComputedStyle is
  // useless here. It reports the font-size attribute in user units,
  // with no viewBox scaling. So the screen size is reconstructed from
  // the svg's own rect, the one transform that actually applies.
  const phoneFont = await page.evaluate(async () => {
    const card = window.__card;
    card.style.width = "287px";
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    card._render();
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    const root = card.shadowRoot;
    if (!root) return null;
    const chart = root.querySelector(".chartwrap svg");
    if (!chart) return null;
    const svgRect = chart.getBoundingClientRect();
    const scale = svgRect.width / 900;
    const labels = [...chart.querySelectorAll("text")]
      .filter((t) => (t.getAttribute("font-size") || "").length > 0);
    if (!labels.length) return null;
    const sizes = labels.map((t) => {
      const attr = Number(t.getAttribute("font-size"));
      const bbox = t.getBBox ? t.getBBox() : { height: 0 };
      return {
        screenFontPx: attr * scale,
        glyphScreenPx: bbox.height * scale,
        text: (t.textContent || "").trim().slice(0, 12),
      };
    });
    return {
      hostW: card.getBoundingClientRect().width,
      maxScreenFont: Math.max(...sizes.map((s) => s.screenFontPx)),
      maxGlyph: Math.max(...sizes.map((s) => s.glyphScreenPx)),
      n: sizes.length,
    };
  });
  check("a phone-width tile renders axis text at or above the 8 px floor",
    phoneFont !== null && phoneFont.maxScreenFont >= 8 - 0.05,
    phoneFont
      ? `host ${phoneFont.hostW.toFixed(0)} px, ${phoneFont.n} labels, ` +
        `largest on-screen font ${phoneFont.maxScreenFont.toFixed(2)} px, ` +
        `largest glyph box ${phoneFont.maxGlyph.toFixed(2)} px`
      : "no chart labels found");
  check("and the glyphs have real outlines again (height > 5 px)",
    phoneFont !== null && phoneFont.maxGlyph > 5,
    phoneFont ? `largest glyph ${phoneFont.maxGlyph.toFixed(2)} px on screen` : "none");

  // --- D4-01 / D4-02 / D4-04 (#256, #257, #259) ---------------------------
  // The audit's finding was not that the floor was wrong but that it never
  // applied: the card rendered at 3.70 px on a 359 px phone tile in the
  // order Lovelace mounts a card, and nothing re-rendered afterwards. The
  // checks above could not see it -- they call `card._render()` by hand
  // after resizing, and they read the LARGEST font in the chart. Everything
  // below mounts the card the way a dashboard does, touches nothing, and
  // reads the SMALLEST axis font, which is what the axis is actually drawn
  // at.
  //
  // A fresh page per scenario: a card that has already been laid out once
  // has a width, and the whole point of the Lovelace order is that the
  // first paint does not.
  const PHONE_TILE = 359;
  // <ha-card> is a Home Assistant element the card renders INSIDE its own
  // shadow root, where a page-level rule cannot reach it. Undefined, it is an
  // inline unknown element and its padding never shapes the chart -- which is
  // exactly the 26 px the shipped floor divided by the wrong width over
  // (#256). This is the frontend's own :host rule set.
  await page.evaluate(() => {
    if (customElements.get("ha-card")) return;
    customElements.define("ha-card", class extends HTMLElement {
      constructor() {
        super();
        this.attachShadow({ mode: "open" }).innerHTML =
          "<style>:host{background:var(--card-background-color,white);" +
          "box-sizing:border-box;border-radius:12px;border-width:1px;" +
          "border-style:solid;border-color:var(--divider-color,#e0e0e0);" +
          "display:block;position:relative;}</style><slot></slot>";
      }
    });
  });
  const mountScript = (order, tile, opts) => async ([st, ord, w, o]) => {
    document.head.querySelectorAll("style.hpo-test").forEach((n) => n.remove());
    document.body.innerHTML = "";
    const style = document.createElement("style");
    style.className = "hpo-test";
    style.textContent = `
      body { margin: 0; font-family: -apple-system, "Segoe UI", sans-serif; }
      heatpump-optimizer-card { display: block; width: ${w}px; }
    `;
    document.head.appendChild(style);
    const card = document.createElement("heatpump-optimizer-card");
    const cfg = Object.assign({ type: "custom:heatpump-optimizer-card" }, o || {});
    if (ord === "lovelace") {
      // What hui-card does: the element is configured and given its data
      // BEFORE it is placed, so its first paint has no width at all.
      card.setConfig(cfg);
      card.hass = { states: st };
      document.body.appendChild(card);
    } else {
      document.body.appendChild(card);
      card.setConfig(cfg);
      card.hass = { states: st };
    }
    window.__card = card;
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    await new Promise((r) => setTimeout(r, 60));
  };
  const mount = async (order, tile, opts) =>
    page.evaluate(mountScript(order, tile, opts), [states, order, tile, opts || null]);

  // The on-screen size of the axis text: the font-size attribute is in
  // viewBox units, so only the svg's own rect turns it into pixels.
  const axisFont = () => page.evaluate(() => {
    const root = window.__card.shadowRoot;
    const svgs = [...root.querySelectorAll(".chartwrap svg")];
    const out = [];
    for (const svg of svgs) {
      const r = svg.getBoundingClientRect();
      if (!r.width) continue;
      const vb = (svg.getAttribute("viewBox") || "0 0 900 380").split(/\s+/);
      const scale = r.width / (Number(vb[2]) || 900);
      // The axis and its annotations -- and, since #935 (R4-D4-01), the
      // lane strip's own labels. They used to be filtered out here because
      // they were drawn at 0.8x with no floor of their own, which put them
      // at 6.4 px wherever this floor bound. The card now floors them
      // through the same chartFontUnits pass (0.8 em base), so this check
      // reads them like every other chart text.
      const sizes = [...svg.querySelectorAll("text")]
        .filter((t) => (t.getAttribute("font-size") || "").length > 0)
        .filter((t) => (t.textContent || "").trim().length > 0)
        .map((t) => Number(t.getAttribute("font-size")) * scale);
      if (sizes.length) {
        out.push({ svgW: r.width, min: Math.min(...sizes), n: sizes.length });
      }
    }
    return out;
  });

  for (const order of ["lovelace", "attached"]) {
    await mount(order, PHONE_TILE);
    const f = await axisFont();
    check(`the ${order} mount order paints the axis at the 8 px floor on a phone tile`,
      f.length === 1 && f[0].min >= 8 - 0.05,
      f.length ? `svg ${f[0].svgW.toFixed(1)} px wide, smallest axis text ${f[0].min.toFixed(2)} px (${f[0].n} labels)`
               : "no chart text found");
  }

  // The ResizeObserver has to RE-RENDER, not just refresh a cached rect:
  // nothing else corrects the font, and the plan sensor that would is on a
  // 30-minute schedule by default.
  await mount("lovelace", PHONE_TILE);
  const resized = await page.evaluate(async () => {
    const card = window.__card;
    let renders = 0;
    const real = card._render.bind(card);
    card._render = (...a) => { renders += 1; return real(...a); };
    card.style.width = "300px";
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    await new Promise((r) => setTimeout(r, 80));
    const svg = card.shadowRoot.querySelector(".chartwrap svg");
    const rect = svg.getBoundingClientRect();
    const vb = (svg.getAttribute("viewBox") || "0 0 900 380").split(/\s+/);
    const scale = rect.width / (Number(vb[2]) || 900);
    const sizes = [...svg.querySelectorAll("text")]
      .filter((t) => (t.getAttribute("font-size") || "").length > 0)
      .filter((t) => (t.textContent || "").trim().length > 0)
      .map((t) => Number(t.getAttribute("font-size")) * scale);
    return { renders, svgW: rect.width, min: Math.min(...sizes) };
  });
  check("narrowing the tile re-renders the chart and holds the floor",
    resized.renders >= 1 && resized.min >= 8 - 0.05,
    `${resized.renders} render(s) on resize, svg ${resized.svgW.toFixed(1)} px, smallest axis text ${resized.min.toFixed(2)} px`);

  // The expanded dialog is not a wide chart just because it is a dialog: on
  // a phone it is 360 px across, and it had no floor at all.
  await page.setViewportSize({ width: 375, height: 812 });
  await mount("lovelace", PHONE_TILE, { what_if: true });
  await page.evaluate(async () => {
    window.__card.dialog.open();
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    await new Promise((r) => setTimeout(r, 80));
  });
  const dlgFont = await axisFont();
  check("the expanded dialog holds the 8 px floor on a phone too",
    dlgFont.length === 2 && dlgFont[1].min >= 8 - 0.05,
    dlgFont.length === 2
      ? `dialog svg ${dlgFont[1].svgW.toFixed(1)} px wide, smallest axis text ${dlgFont[1].min.toFixed(2)} px`
      : `${dlgFont.length} chart(s) measured`);

  // The editable slots are the ones still in the future, and the payload's
  // day is fixed while the wall clock is not. Against the real clock every
  // slot is already locked, no `.slot-hit` is drawn at all, and a check on
  // slot targets measures an empty set. Freeze six hours into the captured
  // day, as tests/card.mjs does, which always leaves both a locked past and
  // an editable future.
  await page.evaluate(([frozen]) => {
    const Real = Date;
    class Frozen extends Real {
      constructor(...a) { super(...(a.length ? a : [frozen])); }
      static now() { return frozen; }
    }
    window.Date = Frozen;
  }, [Date.parse(plan.dhw_plan.forecast[0].t) + 6 * 3600 * 1000]);
  await mount("lovelace", PHONE_TILE, { what_if: true });
  await page.evaluate(async () => {
    window.__card.dialog.open();
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    await new Promise((r) => setTimeout(r, 80));
  });

  // D4-02: what a pointer or a Tab can land on, and how big it is. The
  // compact tile is a preview -- tapping it opens the dialog -- so it must
  // offer no lane or slot targets at all; the dialog's must clear 24 px.
  const targets = await page.evaluate(() => {
    const root = window.__card.shadowRoot;
    const svgs = [...root.querySelectorAll(".chartwrap svg")];
    const read = (svg) =>
      [...svg.querySelectorAll("rect")]
        .filter((r) => r.hasAttribute("tabindex") || r.getAttribute("role") === "button")
        .map((r) => {
          const b = r.getBoundingClientRect();
          return { cls: r.getAttribute("class"), w: b.width, h: b.height };
        });
    return { tile: read(svgs[0]), dialog: svgs[1] ? read(svgs[1]) : [] };
  });
  check("the compact tile offers no lane or slot target at all",
    targets.tile.length === 0,
    targets.tile.slice(0, 4).map((t) => `${t.cls} ${t.w.toFixed(1)}x${t.h.toFixed(1)}`).join(", "));
  const tooSmall = targets.dialog.filter((t) => Math.min(t.w, t.h) < 24 - 0.05);
  const dialogSlots = targets.dialog.filter((t) => namesSlotTarget(t.cls));
  check("the dialog really offers editable slot targets to measure",
    dialogSlots.length > 0,
    `${targets.dialog.length} target(s), ${dialogSlots.length} of them slots`);
  check("every lane and slot target in the dialog clears 24 px on both sides",
    targets.dialog.length > 0 && tooSmall.length === 0,
    `${targets.dialog.length} target(s); smallest ` +
    (targets.dialog.length
      ? targets.dialog
          .map((t) => `${t.cls} ${t.w.toFixed(1)}x${t.h.toFixed(1)}`)
          .sort()[0]
      : "none") +
    (tooSmall.length ? `; under: ${tooSmall.slice(0, 4).map((t) => `${t.cls} ${t.w.toFixed(1)}x${t.h.toFixed(1)}`).join(", ")}` : ""));

  // D4-02 (#262): HTML controls under a coarse pointer must also clear 24 px.
  // Isolated page so coarse media does not leak into later ink checks.
  const coarsePage = await browser.newPage({ viewport: { width: 1024, height: 800 } });
  coarsePage.on("pageerror", (err) => console.log(`  page error: ${err.message}`));
  await coarsePage.goto("about:blank");
  // Headless Chromium is pointer:fine, and nothing here makes it coarse for
  // CSS. Playwright 1.49's emulateMedia has no `pointer`, and CDP
  // Emulation.setEmulatedMedia leaves BOTH matchMedia("(pointer: coarse)")
  // false and an `@media (pointer: coarse)` block unmatched. It was measured on a
  // minimal page in this job's own Chromium (R5-D4-03, #1320). What is coarse
  // on this page is the in-page matchMedia stub below, which is the card's
  // own predicate (_coarsePointer()). So the card's HTML floor keys on that
  // predicate rather than on a CSS media query, and this check measures the
  // floor the card actually applies under it.
  const coarseCdp = await coarsePage.context().newCDPSession(coarsePage);
  await coarseCdp.send("Emulation.setEmulatedMedia", {
    features: [{ name: "pointer", value: "coarse" }],
  });
  await coarsePage.addScriptTag({ path: CARD_SRC });
  await coarsePage.evaluate(() => {
    const orig = window.matchMedia.bind(window);
    window.matchMedia = (q) => {
      if (q === "(pointer: coarse)") {
        return {
          matches: true, media: q, onchange: null,
          addEventListener() {}, removeEventListener() {},
          addListener() {}, removeListener() {},
          dispatchEvent() { return true; },
        };
      }
      return orig(q);
    };
  });
  await coarsePage.evaluate(
    mountScript("lovelace", PHONE_TILE, { what_if: true }),
    [states, "lovelace", PHONE_TILE, { what_if: true }],
  );
  await coarsePage.evaluate(async () => {
    window.__card.dialog.open();
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    await new Promise((r) => setTimeout(r, 80));
  });
  const htmlTargets = await coarsePage.evaluate(() => {
    const root = window.__card.shadowRoot;
    const sel = [
      "button", ".chip", "input[type='range']", "input[type='time']",
      "select", ".dlg-tab",
    ].join(", ");
    return [...root.querySelectorAll(sel)]
      .filter((el) => {
        const st = getComputedStyle(el);
        return st.display !== "none" && st.visibility !== "hidden" && !el.disabled;
      })
      .map((el) => {
        const b = el.getBoundingClientRect();
        return {
          tag: el.className || el.tagName.toLowerCase(),
          w: b.width, h: b.height,
        };
      });
  });
  const htmlSmall = htmlTargets.filter((t) => Math.min(t.w, t.h) < 24 - 0.05);
  check("every HTML control in the dialog clears 24 px under a coarse pointer",
    htmlTargets.length > 0 && htmlSmall.length === 0,
    `${htmlTargets.length} control(s); smallest ` +
    (htmlTargets.length
      ? htmlTargets
          .map((t) => `${t.tag} ${t.w.toFixed(1)}x${t.h.toFixed(1)}`)
          .sort((a, b) => Math.min(a.w, a.h) - Math.min(b.w, b.h))[0]
      : "none") +
    (htmlSmall.length
      ? `; under: ${htmlSmall.slice(0, 4).map((t) => `${t.tag} ${t.w.toFixed(1)}x${t.h.toFixed(1)}`).join(", ")}`
      : ""));
  // R5-D4-03 (#1320): the 44 px touch floor is owed to the HTML surface too,
  // not only to the SVG-drawn lane/slot rects _targetMinPx() sizes. Under a
  // coarse pointer the card's HTML target floor is the same 44 px the drawn
  // geometry already gets, so no control a finger can land on lays out under
  // it. The survivors, if any, are the SVG lane rects this selector cannot
  // name -- those are _targetMinPx()'s own arm, checked above.
  const htmlSmall44 = htmlTargets.filter((t) => Math.min(t.w, t.h) < 44 - 0.05);
  check("every HTML control in the dialog clears 44 px under a coarse pointer",
    htmlTargets.length > 0 && htmlSmall44.length === 0,
    `${htmlTargets.length} control(s); ${htmlSmall44.length} under 44 px` +
    (htmlSmall44.length
      ? `: ${htmlSmall44.slice(0, 6).map((t) => `${t.tag} ${t.w.toFixed(1)}x${t.h.toFixed(1)}`).join(", ")}`
      : ""));
  await coarsePage.close();

  // --- R7 D4-01 / D4-02 (#1454, #1455) ------------------------------------
  // The dialog painted content whose intrinsic width exceeded its own box and
  // then hid the overflow, so the ink could not be reached by any gesture.
  // The instances: the savings table's `%` column (a `width:100%` table whose min-content
  // width is wider than `.dlg-body`, right-aligned so the hidden strip is
  // exactly the digits) and the Swedish tab row (`Rådgivare`). The card.mjs harness
  // cannot see either, since its stub's getBoundingClientRect is a constant.
  // And neither could the checks above, which read the chart. What is
  // measured here is the FINDER's metric, in the lane that runs on every
  // pull request. It is the pixels by which a text run's ink extends past the right
  // edge of the nearest clipping ancestor, MINUS what that ancestor (or the
  // document) can scroll to reveal. Anything positive is text a phone user
  // cannot reach at all.
  //
  // The grid is the three phone widths in both languages on both dialog
  // pages, plus 1280 px as the null control. A wide dialog has no
  // min-content overflow to hide, so a metric that read positive there would
  // be measuring something other than reachability.
  const clipPage = await browser.newPage({ viewport: { width: 375, height: 812 } });
  clipPage.on("pageerror", (err) => console.log(`  page error: ${err.message}`));
  await clipPage.goto("about:blank");
  await clipPage.addScriptTag({ path: CARD_SRC });
  // The savings page only draws a table when the savings sensor publishes
  // months, and this lane's fixture has none: without these the savings arms
  // measure an empty page and pass for the wrong reason. Twelve months of
  // realistic figures, because the table's width is data-driven.
  const clipStates = {
    ...states,
    "sensor.heat_pump_optimizer_monthly_savings": {
      state: "246.91",
      attributes: {
        unit_of_measurement: "SEK",
        savings_months: Array.from({ length: 12 }, (_, m) => ({
          month: `2026-${String(m + 1).padStart(2, "0")}`,
          baseline_sek: 1234.56 + m * 17,
          actual_sek: 987.65 + m * 9,
          savings_sek: 246.91 + m * 8,
          savings_pct: 20 + m,
          estimated: m % 4 === 3,
        })),
      },
    },
  };
  const unreachableInk = async (w, lang, dlgPage, cut) => {
    await clipPage.setViewportSize({ width: w, height: 812 });
    return clipPage.evaluate(async ([st, w2, lang2, pg, cut2]) => {
      document.head.querySelectorAll("style.hpo-test").forEach((n) => n.remove());
      document.body.innerHTML = "";
      const style = document.createElement("style");
      style.className = "hpo-test";
      // The same font stack the other measurements here use: a table's
      // min-content width is font-dependent.
      style.textContent =
        `body{margin:0;font-family:-apple-system,"Segoe UI",sans-serif}` +
        `heatpump-optimizer-card{display:block;width:${w2}px}`;
      document.head.appendChild(style);
      const card = document.createElement("heatpump-optimizer-card");
      card.setConfig({ type: "custom:heatpump-optimizer-card", what_if: true });
      card.hass = { states: st, language: lang2 };
      document.body.appendChild(card);
      card._onCardClick({});
      card.dialog.page = pg;
      card._render();
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      await new Promise((r) => setTimeout(r, 140));
      // The dialog is the surface under test: the compact card behind it is
      // not what a phone user is reading here.
      const dlg = card.shadowRoot.querySelector("dialog.expanded");
      if (!dlg) return { over: -1, who: "no dialog", runs: 0 };
      // The control: the last column's text ends `cut2` px outside a box that no longer scrolls.
      if (cut2) for (const t of dlg.querySelectorAll(".savings-table")) {
        const pad = parseFloat(getComputedStyle(t.rows[0].cells[t.rows[0].cells.length - 1]).paddingRight);
        Object.assign(t.parentElement.style, { width: `${t.getBoundingClientRect().width - pad - cut2}px`, overflowX: "hidden" });
      }
      // The reachable extra of a clipping ancestor: `hidden`/`clip` reaches
      // none of its overflow, `auto`/`scroll` reaches all of it -- which is
      // what the fix buys.
      const clipOf = (el) => {
        let n = el.parentElement;
        while (n) {
          const ox = getComputedStyle(n).overflowX;
          if (ox === "hidden" || ox === "clip") {
            return { rect: n.getBoundingClientRect(), extra: 0,
                     who: String(n.className || n.tagName) };
          }
          if (ox === "auto" || ox === "scroll") {
            const extra = Math.max(0, n.scrollWidth - n.clientWidth);
            if (extra > 0) {
              return { rect: n.getBoundingClientRect(), extra,
                       who: String(n.className || n.tagName) };
            }
          }
          n = n.parentElement;
        }
        const de = document.documentElement;
        return { rect: de.getBoundingClientRect(),
                 extra: Math.max(0, de.scrollWidth - de.clientWidth),
                 who: "document" };
      };
      let worst = null;
      let runs = 0;
      let tableRuns = 0;
      for (const el of dlg.querySelectorAll("*")) {
        if (!el.getClientRects().length) continue;
        const cs = getComputedStyle(el);
        if (cs.display === "none" || cs.visibility === "hidden") continue;
        const direct = [...el.childNodes].filter((x) => x.nodeType === 3)
          .map((x) => x.textContent).join("").trim();
        if (!direct) continue;
        const rg = document.createRange();
        rg.selectNodeContents(el);
        const ink = rg.getBoundingClientRect();
        if (ink.width < 1 || ink.height < 1) continue;
        runs += 1;
        if (el.closest(".savings-table")) tableRuns += 1;
        const c = clipOf(el);
        const over = +(ink.right - (c.rect.right + c.extra)).toFixed(1);
        if (over > 0.5 && (!worst || over > worst.over)) {
          worst = { over, clip: c.who, cls: String(el.className || el.tagName).slice(0, 24),
                    txt: direct.slice(0, 24) };
        }
      }
      return worst ? { ...worst, runs, tableRuns } : { over: -1, who: "none", runs, tableRuns };
    }, [clipStates, w, lang, dlgPage, cut]);
  };

  const clipCells = [];
  for (const w of [375, 360, 320, 1280]) {
    for (const lang of ["en", "sv-SE"]) {
      for (const pg of ["savings", "plan"]) {
        clipCells.push({ w, lang, pg, ...(await unreachableInk(w, lang, pg)) });
      }
    }
  }
  const unreachable = clipCells.filter((c) => c.over > 0.5);
  check("no dialog text is painted outside a box a gesture can reach",
    unreachable.length === 0,
    unreachable.length
      ? unreachable.map((c) =>
          `${c.w}px ${c.lang}/${c.pg}: ${c.over}px "${c.txt}" clipped by ${c.clip}`).join("; ")
      : `${clipCells.length} cell(s) clean; worst ink reach ` +
        `${Math.max(...clipCells.map((c) => c.over)).toFixed(1)} px`);
  const cut = await unreachableInk(360, "en", "savings", 2);
  check("and the same measurement sees 2 px of a table's last column cut off",
    cut.over > 1.5 && cut.over < 2.5, `${cut.over} px "${cut.txt}" clipped by ${cut.clip}`);
  // The control on the metric itself: a walk that found no text run would
  // report no unreachable text for the wrong reason, and the savings arms
  // only measure the defect if the table actually rendered.
  check("and the walk really measured the dialog's text",
    clipCells.every((c) => c.runs > 0) &&
      clipCells.filter((c) => c.pg === "savings").every((c) => c.tableRuns > 0),
    `${Math.min(...clipCells.map((c) => c.runs))} text run(s) in the thinnest cell, ` +
    `${Math.min(...clipCells.filter((c) => c.pg === "savings").map((c) => c.tableRuns))} ` +
    `in the thinnest savings table`);
  // R10-HOTFIX-SAV-ESTIMATE: an old-basis month draws its two columns, a dash
  // for the saving and the percent, and the note; a house with wood configured
  // carries the disclaimer, painted, and a house without it does not. The note
  // is keyed on each row's saving_wood_cost, which the ledger (_fuel_columns)
  // writes with wood configured only: the old-basis month predates its fuel
  // line, so "not_counted", and the priced month "estimated".
  const savingsRows = (woodConfigured) => clipPage.evaluate(async ([st]) => {
    document.body.innerHTML = "";
    const card = document.createElement("heatpump-optimizer-card");
    card.setConfig({ type: "custom:heatpump-optimizer-card" });
    card.hass = { states: st, language: "en" };
    document.body.style.width = "320px";
    document.body.appendChild(card);
    card._onCardClick({});
    card.dialog.page = "savings";
    card._render();
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    const notes = [...card.shadowRoot.querySelectorAll(".savings-wood-note")];
    return {
      notes: notes.map((n) => (n.getClientRects().length > 0 ? n.textContent.trim() : "")),
      noteRight: Math.max(0, ...notes.map((n) => n.getBoundingClientRect().right)),
      rows: [...card.shadowRoot.querySelectorAll(".savings-table tbody tr")].map((tr) => ({
        cells: [...tr.querySelectorAll("td")].map((td) => td.textContent.trim().replace(/\s+/g, " ")),
        old: !!tr.querySelector(".savings-old"),
        unpriced: !!tr.querySelector(".savings-wood"),
        barWidth: tr.querySelector(".sv-mag")?.getBoundingClientRect().width ?? -1,
      })),
    };
  }, [(() => {
    const wood = (cost) => (woodConfigured ? { saving_wood_cost: cost } : {});
    const st = { ...clipStates, "sensor.heat_pump_optimizer_monthly_savings": {
      state: "0", attributes: { unit_of_measurement: "SEK", savings_months: [
        { month: "2026-09", baseline_sek: 1779.92, actual_sek: 344.81, savings_sek: null, savings_pct: null, old_basis: true, estimated: false, ...wood("not_counted") },
        { month: "2026-12", baseline_sek: 900, actual_sek: 1500, savings_sek: -600, savings_pct: -66.7, old_basis: false, estimated: false, ...wood("estimated") },
      ] } } };
    st[DEFAULT_SPACE] = { ...st[DEFAULT_SPACE], attributes: { ...st[DEFAULT_SPACE].attributes,
      wood_fuel: woodConfigured ? { ready: true, cheaper: false, show_whatif: true } : { ready: false, cheaper: false, show_whatif: false } } };
    return st;
  })()]);
  await clipPage.setViewportSize({ width: 320, height: 640 });
  const woodPage = await savingsRows(true);
  const plainPage = await savingsRows(false);
  const [oldRow, statedRow] = woodPage.rows;
  check("an old-basis row draws its two columns, a dash for saving and percent, and the note",
    /old basis/.test(oldRow?.cells[0]) && oldRow.cells[1] === "1,779.92" && oldRow.cells[2] === "344.81"
      && oldRow.cells[3] === "—" && oldRow.cells[4] === "—" && oldRow.old && oldRow.barWidth === 0,
    JSON.stringify(oldRow));
  check("and a new-basis row beside it states its saving, its unclipped percent and its bar",
    statedRow?.cells[3].includes("-600.00") && statedRow.cells[4] === "-67%" && !statedRow.old && statedRow.barWidth > 0,
    JSON.stringify(statedRow));
  check("a house with wood configured carries the disclaimer, painted within a phone's width",
    woodPage.notes.length === 2 && /estimated firewood cost/.test(woodPage.notes[0])
      && /includes heat from wood/.test(woodPage.notes[1]) && /not counted/.test(woodPage.notes[1])
      && woodPage.noteRight > 0 && woodPage.noteRight <= 320.5,
    JSON.stringify([woodPage.notes, woodPage.noteRight]));
  check("and only the month its row withholds wood's cost for is badged so",
    oldRow?.unpriced === true && statedRow?.unpriced === false,
    JSON.stringify([oldRow?.unpriced, statedRow?.unpriced]));
  check("a house with no wood configured carries none",
    plainPage.notes.length === 0 && plainPage.rows.length === 2 && plainPage.rows.every((r) => !r.unpriced),
    JSON.stringify(plainPage.notes));
  await clipPage.close();

  // #258: axis unit labels must not ink-collide with their top tick once the
  // D4-01 font floor engages. Rasterize each text alone and pair units with
  // the top tick on the same axis (same x band); positive overlap in both
  // dimensions is a failure. deviceScaleFactor 4 matches the judge probe.
  const inkPage = await browser.newPage({
    viewport: { width: 500, height: 700 },
    deviceScaleFactor: 4,
  });
  inkPage.on("pageerror", (err) => console.log(`  page error: ${err.message}`));
  await inkPage.goto("about:blank");
  await inkPage.addScriptTag({ path: CARD_SRC });
  await inkPage.evaluate(() => {
    if (customElements.get("ha-card")) return;
    customElements.define("ha-card", class extends HTMLElement {
      constructor() {
        super();
        this.attachShadow({ mode: "open" }).innerHTML =
          "<style>:host{background:var(--card-background-color,white);" +
          "box-sizing:border-box;border-radius:12px;border-width:1px;" +
          "border-style:solid;border-color:var(--divider-color,#e0e0e0);" +
          "display:block;position:relative;}</style><slot></slot>";
      }
    });
  });
  await inkPage.evaluate(async ([st, w]) => {
    document.head.querySelectorAll("style.hpo-test").forEach((n) => n.remove());
    document.body.innerHTML = "";
    const style = document.createElement("style");
    style.className = "hpo-test";
    style.textContent =
      `body{margin:0;font-family:-apple-system,"Segoe UI",sans-serif}` +
      `heatpump-optimizer-card{display:block;width:${w}px;}`;
    document.head.appendChild(style);
    const card = document.createElement("heatpump-optimizer-card");
    card.setConfig({ type: "custom:heatpump-optimizer-card", what_if: true });
    card.hass = { states: st };
    document.body.appendChild(card);
    window.__card = card;
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    card._onCardClick({});
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    await new Promise((r) => setTimeout(r, 80));
  }, [states, PHONE_TILE]);
  const inkStats = await inkPage.evaluate(async () => {
    const root = window.__card.shadowRoot;
    const svg = [...root.querySelectorAll(".chartwrap svg")].pop();
    if (!svg) return { pairs: -1, topRow: -1, detail: "no chart svg" };
    const vb = (svg.getAttribute("viewBox") || "0 0 900 380").split(/\s+/);
    const W = Number(vb[2]) || 900;
    const H = Number(vb[3]) || 380;
    const unitPat = /^(°C|kW|kr\/kWh|öre\/kWh|W\/m²)$/;
    const tickPat = /^-?\d[\d.,]*$/;
    const texts = [...svg.querySelectorAll("text")]
      .filter((t) => (t.textContent || "").trim().length > 0);
    async function inkOf(el) {
      const mini = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      mini.setAttribute("xmlns", "http://www.w3.org/2000/svg");
      mini.setAttribute("viewBox", `0 0 ${W} ${H}`);
      mini.setAttribute("width", String(W));
      mini.setAttribute("height", String(H));
      const bg = document.createElementNS("http://www.w3.org/2000/svg", "rect");
      bg.setAttribute("width", "100%");
      bg.setAttribute("height", "100%");
      bg.setAttribute("fill", "white");
      mini.appendChild(bg);
      mini.appendChild(el.cloneNode(true));
      const url = "data:image/svg+xml;charset=utf-8," +
        encodeURIComponent(new XMLSerializer().serializeToString(mini));
      const img = new Image();
      await new Promise((ok, no) => { img.onload = ok; img.onerror = no; img.src = url; });
      const canvas = document.createElement("canvas");
      canvas.width = W;
      canvas.height = H;
      const ctx = canvas.getContext("2d");
      ctx.drawImage(img, 0, 0);
      const { data } = ctx.getImageData(0, 0, W, H);
      let r0 = H, r1 = -1, c0 = W, c1 = -1;
      for (let y = 0; y < H; y++) {
        for (let x = 0; x < W; x++) {
          const i = (y * W + x) * 4;
          if (data[i + 3] > 8 && data[i] + data[i + 1] + data[i + 2] < 740) {
            r0 = Math.min(r0, y); r1 = Math.max(r1, y);
            c0 = Math.min(c0, x); c1 = Math.max(c1, x);
          }
        }
      }
      return r1 < 0 ? null : { rows: [r0, r1], cols: [c0, c1] };
    }
    const axisBand = (el) => Math.round(Number(el.getAttribute("x") || 0) / 40);
    const unitEls = texts.filter((t) => unitPat.test((t.textContent || "").trim()));
    let topRowUnits = 0;
    let pairs = 0;
    const detail = [];
    for (const u of unitEls) {
      const uInk = await inkOf(u);
      if (!uInk) continue;
      if (uInk.rows[0] <= 0) topRowUnits += 1;
      const band = axisBand(u);
      const ticks = texts.filter(
        (t) => tickPat.test((t.textContent || "").trim()) && axisBand(t) === band
      );
      if (!ticks.length) continue;
      const topTick = ticks.reduce(
        (a, b) => (Number(a.getAttribute("y")) < Number(b.getAttribute("y")) ? a : b)
      );
      const tInk = await inkOf(topTick);
      if (!tInk) continue;
      const vOv = Math.min(uInk.rows[1], tInk.rows[1]) - Math.max(uInk.rows[0], tInk.rows[0]) + 1;
      const hOv = Math.min(uInk.cols[1], tInk.cols[1]) - Math.max(uInk.cols[0], tInk.cols[0]) + 1;
      if (vOv > 0 && hOv > 0) {
        pairs += 1;
        detail.push(`${(u.textContent || "").trim()}/${(topTick.textContent || "").trim()} v${vOv} h${hOv}`);
      }
    }
    return { pairs, topRow: topRowUnits, detail: detail.join("; ") };
  });
  check("axis unit labels carry no ink on the svg's top row",
    inkStats.topRow === 0,
    `${inkStats.topRow} unit(s) with row-0 ink`);
  check("axis unit labels do not ink-collide with their top tick",
    inkStats.pairs === 0,
    `${inkStats.pairs} colliding pair(s)${inkStats.detail ? `: ${inkStats.detail}` : ""}`);
  await inkPage.close();

  // A target that falls short of the floor has to be BOXED IN, not merely
  // clipped on one side. The first review of this fix found every residual
  // target sitting next to 84-258 px of empty lane. The deficit was split in
  // half and each half clipped at its own constraint, so the half a
  // neighbour refused was thrown away instead of offered to the free side.
  // For each target this measures the span between the two things it may not
  // cross -- the nearest neighbouring INK on each side, else the plot edge --
  // and requires that a small target had nowhere to grow.
  const residual = await page.evaluate(() => {
    const root = window.__card.shadowRoot;
    const svgs = [...root.querySelectorAll(".chartwrap svg")];
    const svg = svgs[svgs.length - 1];
    if (!svg) return null;
    const r = svg.getBoundingClientRect();
    const vb = (svg.getAttribute("viewBox") || "0 0 900 380").split(/\s+/);
    const perUnit = r.width / (Number(vb[2]) || 900);
    const num = (el, a) => Number(el.getAttribute(a));
    const inks = [...svg.querySelectorAll("rect.slot")].map((e) => ({
      x1: num(e, "x"), x2: num(e, "x") + num(e, "width"), y: num(e, "y"),
    }));
    // A target's own runs (R11-REINTAKE-card-slot-floor: a boxed-in slot
    // shares one): `data-members`, else `data-index`, each run's ink found by
    // its start handle, which sits on the ink's left edge.
    const starts = [...svg.querySelectorAll("rect.slot-handle")].filter((h) => h.dataset.edge === "start");
    const out = [];
    for (const hit of svg.querySelectorAll("rect.slot-hit")) {
      const b = hit.getBoundingClientRect();
      const hx1 = num(hit, "x"), hx2 = hx1 + num(hit, "width"), hy = num(hit, "y");
      const runs = (hit.dataset.members || hit.dataset.index).split(" ");
      const ownX = starts.filter((h) => h.dataset.channel === hit.dataset.channel && runs.includes(h.dataset.index))
        .map((h) => num(h, "x"));
      const isOwn = (i) => i.y === hy && ownX.some((x) => Math.abs(x - i.x1) < 0.01);
      const own = inks.filter(isOwn);
      const mine = own.length
        ? { x1: Math.min(...own.map((i) => i.x1)), x2: Math.max(...own.map((i) => i.x2)) }
        : null;
      let limitL = -Infinity, limitR = Infinity;
      let covers = 0;
      for (const ink of inks) {
        if (ink.y !== hy) continue;
        if (isOwn(ink)) continue;
        // The invariant: a target may never cover another slot's ink.
        if (hx1 < ink.x2 - 0.01 && hx2 > ink.x1 + 0.01) covers += 1;
        if (mine && ink.x2 <= mine.x1) limitL = Math.max(limitL, ink.x2);
        if (mine && ink.x1 >= mine.x2) limitR = Math.min(limitR, ink.x1);
      }
      out.push({
        w: b.width, h: b.height, covers,
        // Room the target could occupy without covering anything, in px.
        available: mine
          ? (Math.min(limitR, Number(vb[2])) - Math.max(limitL, 0)) * perUnit
          : b.width,
      });
    }
    return out;
  });
  const covering = (residual || []).filter((t) => t.covers > 0);
  check("no slot target covers another slot's ink",
    residual !== null && covering.length === 0,
    `${covering.length} of ${(residual || []).length} target(s) overlap a neighbour's ink`);
  const roomLeft = (residual || []).filter(
    (t) => Math.min(t.w, t.h) < 24 - 0.05 && t.available > 24 + 1);
  check("a slot target under the floor is boxed in, not merely clipped on one side",
    residual !== null && roomLeft.length === 0,
    roomLeft.slice(0, 4).map((t) =>
      `target ${t.w.toFixed(1)} px with ${t.available.toFixed(1)} px available`).join("; ")
    || `${(residual || []).length} target(s), all at or above the floor`);

  // D4-04: the empty state, which is what the dashboard card picker previews
  // before anything is configured. Its entity ids used to paint up to 47 px
  // outside the card and give the document 40 px of horizontal scroll.
  await page.evaluate(async ([w]) => {
    document.body.innerHTML = "";
    document.head.querySelectorAll("style.hpo-test").forEach((n) => n.remove());
    const style = document.createElement("style");
    style.className = "hpo-test";
    style.textContent =
      `body { margin: 0; } heatpump-optimizer-card { display: block; width: ${w}px; }`;
    document.head.appendChild(style);
    const card = document.createElement("heatpump-optimizer-card");
    card.setConfig({ type: "custom:heatpump-optimizer-card" });
    card.hass = { states: {} };
    document.body.appendChild(card);
    window.__card = card;
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  }, [PHONE_TILE]);
  const spill = await page.evaluate(() => {
    const root = window.__card.shadowRoot;
    const box = root.querySelector("ha-card") || window.__card;
    const cb = box.getBoundingClientRect();
    let worst = 0, who = "";
    const walk = (node) => {
      for (const el of node.querySelectorAll("*")) {
        if (!el.getClientRects().length) continue;
        // What paints is the box clipped by every ancestor that clips its
        // overflow: the phone legend is one scrolling row, so a chip scrolled
        // past the edge is inside its scroller, not outside the card. The card
        // box itself is never a clipper here, or the check would be vacuous.
        let { left, right } = el.getBoundingClientRect();
        for (let a = el.parentElement; a && a !== box; a = a.parentElement) {
          if (getComputedStyle(a).overflowX === "visible") continue;
          const r = a.getBoundingClientRect();
          left = Math.max(left, r.left); right = Math.min(right, r.right);
        }
        if (right <= left) continue;
        const out = Math.max(cb.left - left, right - cb.right, 0);
        if (out > worst) { worst = out; who = el.tagName.toLowerCase(); }
      }
    };
    walk(root);
    return {
      worst, who,
      hScroll: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      text: (root.querySelector(".empty") || {}).textContent ? 1 : 0,
    };
  });
  check("the empty state's entity ids stay inside the card box on a phone tile",
    spill.text === 1 && spill.worst <= 1,
    `worst overflow ${spill.worst.toFixed(1)} px (${spill.who || "none"}), document h-scroll ${spill.hScroll} px`);
  check("and the empty state gives the document no horizontal scroll",
    spill.hScroll <= 0, `${spill.hScroll} px of h-scroll`);

  // D4-05 / D4-06: text contrast in real Chromium against HA's default light
  // theme and again with every HA token stripped (card fallbacks only).
  //
  // ---- Carried forward from #558 C1, for whoever extends this witness ----
  //
  // C1 fixed four GRAPHICAL objects and left this lane alone deliberately.
  // Three findings constrain the extension, each measured by resolving the
  // card's own tokens against HA's default themes (light #ffffff card /
  // dark #1c1c1c card) and compositing in sRGB; the control on each is the
  // perturbation named beside it.
  //
  // 1. NO FIXED COLOUR CLEARS 4.5:1 AGAINST BOTH #ffffff AND #1c1c1c. The
  //    constraints have no overlap: 4.5:1 on white needs relative luminance
  //    <= 0.1833, on #1c1c1c it needs >= 0.2273. So a dark-theme text lane
  //    cannot be satisfied by choosing a better constant ANYWHERE -- only by
  //    a theme token. Control: the same arithmetic at 3:1 does have an
  //    overlap (0.1348..0.3000), which is why the SERIES palette can be
  //    fixed constants and text cannot.
  //
  // 2. C4 retargeted the text sites C1 did not own. Re-derived at the
  //    merge base, not carried: ACCENT_READABLE had 7 non-definition
  //    references (#026aa8, 5.79:1 light / 2.95:1 dark); MUTED_READABLE
  //    had 2 (#666666, 5.74:1 / 2.97:1). Five CSS text colours plus the
  //    lane-more fill now use --primary-text-color. ACCENT_READABLE
  //    remains only on .wi-save's filled border/background (white on
  //    #026aa8). MUTED_READABLE is gone. Control: restore .chip.off to
  //    #666666 and the dark text check fails under 4.5:1.
  //
  // 3. THE FALLBACKS-ONLY LANE ALREADY FAILS 4.5:1 ON TEXT if extended past
  //    the five REQUIRED names. The failing set is a RULE, not a list: every
  //    <text> the chart emits whose fill is var(--secondary-text-color,#888).
  //    Re-derive it. At this head that rule returns the axis tick labels, the
  //    unit titles, the estimated-prices label AND the .lane-label runs.
  //    The last of these the three-instance list this line used to carry did
  //    not name. #888 on white is 3.54:1. With the token present it is 4.81:1
  //    light and 6.13:1 dark, so this is a FALLBACK defect, not a token one.
  //
  // And one thing this witness must NOT assert. Gridlines are deliberately
  // below 3:1 -- .grid is --secondary-text-color at opacity 0.3, which is
  // 1.472:1 light and 1.698:1 dark. WCAG 1.4.11 asks 3:1 of graphics
  // REQUIRED to understand content; the values are carried by the axis
  // labels, and a grid at 3:1 drowns the series it exists to help read.
  // Asserting 3:1 on .grid would red the lane for a measured design choice.
  // The hooks C1 left for this lane: .now, .now-label, .estimated-edge,
  // .grid.grid-v, .grid.grid-h, and .series[data-key]. That last selector is
  // deliberately NOT path-qualified: a one-point series draws a <circle
  // class="series">, so path.series[data-key] silently drops it.
  const HA_LIGHT = `
    --primary-text-color:#212121; --secondary-text-color:#727272;
    --text-primary-color:#fff; --primary-color:#03a9f4;
    --card-background-color:#fff; --divider-color:rgba(0,0,0,.12);
  `;
  // Same tokens tests/card.mjs C1 uses. A dark lane cannot be a second
  // constant: 4.5:1 on #ffffff and on #1c1c1c have no overlapping luminance.
  const HA_DARK = `
    --primary-text-color:#e1e1e1; --secondary-text-color:#9b9b9b;
    --text-primary-color:#fff; --primary-color:#03a9f4;
    --card-background-color:#1c1c1c; --divider-color:rgba(225,225,225,.12);
  `;
  const contrastOf = async (themeCss, dlgPage) => {
    await page.evaluate(async ([st, theme, tab]) => {
      document.head.querySelectorAll("style.hpo-test").forEach((n) => n.remove());
      document.body.innerHTML = "";
      const style = document.createElement("style");
      style.className = "hpo-test";
      style.textContent =
        `body{margin:0;font-family:-apple-system,"Segoe UI",sans-serif}` +
        `heatpump-optimizer-card{display:block;width:900px;${theme}}`;
      document.head.appendChild(style);
      const card = document.createElement("heatpump-optimizer-card");
      card.setConfig({ type: "custom:heatpump-optimizer-card", what_if: true });
      card.hass = { states: st, language: "en" };
      document.body.appendChild(card);
      window.__card = card;
      card._onCardClick({});
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      await new Promise((r) => setTimeout(r, 80));
      if (tab === "setup") {
        card.dialog.page = "setup";
        card._render();
      } else {
        const chip = card.shadowRoot.querySelector(".chip[data-key='price']");
        if (chip) chip.click();
      }
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    }, [states, themeCss, dlgPage]);
    return page.evaluate((tab) => {
      const hex = (h) => {
        const n = parseInt(h.slice(1), 16);
        return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
      };
      const parse = (s) => {
        if (!s || s === "transparent") return null;
        const m = s.match(/^rgba?\((\d+),\s*(\d+),\s*(\d+)/);
        if (m) return [+m[1], +m[2], +m[3]];
        if (s.startsWith("#")) return hex(s.length === 4
          ? `#${s[1]}${s[1]}${s[2]}${s[2]}${s[3]}${s[3]}` : s);
        return null;
      };
      const lum = (c) => {
        const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
        return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
      };
      const ratio = (a, b) => {
        const la = lum(a), lb = lum(b);
        return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
      };
      const bgOf = (el) => {
        for (let n = el; n; n = n.parentElement || (n.getRootNode().host || null)) {
          const bg = parse(getComputedStyle(n).backgroundColor);
          if (bg) return bg;
        }
        return [255, 255, 255];
      };
      const root = window.__card.shadowRoot;
      const out = [];
      if (tab !== "setup") {
        const htmlSel = [
          [".whatif .wi-apply", "wi-apply"],
          [".whatif .wi-save", "wi-save"],
          [".chip.off", "chip-off"],
        ];
        for (const [sel, name] of htmlSel) {
          const el = root.querySelector(sel);
          if (!el) { out.push({ name, missing: true }); continue; }
          const fg = parse(getComputedStyle(el).color);
          const r = fg ? ratio(fg, bgOf(el)) : 0;
          out.push({ name, ratio: +r.toFixed(2), missing: false });
        }
      } else {
        // R10-UX-SETUP: the muted setup text is the folded block's own line
        // and the Configure chip's label, and both are painted on a CARD,
        // not on the dialog -- the card's own fill is what they have to
        // clear 4.5:1 against.
        const cardFillOf = (el) => {
          const g = el.closest("g");
          const box = g && g.querySelector(".setup-box");
          const fill = box ? getComputedStyle(box).fill : "";
          const parsed = parse(fill);
          if (parsed) return parsed;
          const rawBg = getComputedStyle(window.__card)
            .getPropertyValue("--card-background-color").trim();
          return parse(rawBg) || [255, 255, 255];
        };
        for (const [sel, name] of [
          ["text.setup-slot.folded", "setup-slot.folded"],
          ["text.setup-slot.empty", "setup-slot.empty"],
          ["text.setup-chip-label", "setup-chip-label"],
        ]) {
          const el = root.querySelector(sel);
          if (!el) { out.push({ name, missing: true }); continue; }
          const fg = parse(getComputedStyle(el).fill);
          out.push({
            name,
            ratio: fg ? +ratio(fg, cardFillOf(el)).toFixed(2) : 0,
            missing: false,
          });
        }
      }
      return out;
    }, dlgPage);
  };
  const REQUIRED = ["wi-apply", "wi-save", "setup-slot.folded",
    "setup-chip-label", "chip-off"];
  for (const [label, theme] of [
    ["HA light theme", HA_LIGHT],
    ["HA dark theme", HA_DARK],
    ["card fallbacks only", ""],
  ]) {
    const planRows = await contrastOf(theme, "plan");
    const setupRows = await contrastOf(theme, "setup");
    const rows = [...planRows, ...setupRows];
    const reqMissing = REQUIRED.filter((n) => rows.some((r) => r.name === n && r.missing));
    const bad = rows.filter((r) => REQUIRED.includes(r.name) && !r.missing && r.ratio < 4.5);
    check(`D4-05/D4-06 action and setup text clears 4.5:1 (${label})`,
      reqMissing.length === 0 && bad.length === 0,
      `${bad.map((r) => `${r.name} ${r.ratio}:1`).join("; ") || `${rows.length} site(s) measured`}` +
      (reqMissing.length ? `; missing: ${reqMissing.join(", ")}` : ""));
  }

  // C4: Chromium composites of the C1 hooks, light and dark. Gridlines are
  // perceptible only (1.3:1), never 3:1 — that would drown the series.
  const graphicStates = {
    ...states,
    // A live indoor reading, so the corner "now" temperature is drawn.
    "sensor.heat_pump_optimizer_indoor_temperature_optimizer": { state: "21.3",
      attributes: { unit_of_measurement: "°C", device_class: "temperature" } },
    [SPACE_ID]: {
      ...states[SPACE_ID],
      attributes: {
        ...states[SPACE_ID].attributes,
        forecast: plan.space_plan.forecast.map((p, i) => ({
          ...p,
          price_known: i < Math.floor(plan.space_plan.forecast.length / 2),
        })),
      },
    },
  };
  // Home Assistant reports darkMode true with its dark theme, and the card
  // picks its series colours and panel surface from that flag (R9-UI-4); the
  // mismatched pairings are themeMismatch's.
  const graphicsOf = async (themeCss, dark) => {
    await page.evaluate(async ([st, theme, dark]) => {
      document.head.querySelectorAll("style.hpo-test").forEach((n) => n.remove());
      document.body.innerHTML = "";
      const style = document.createElement("style");
      style.className = "hpo-test";
      style.textContent =
        `body{margin:0;font-family:-apple-system,"Segoe UI",sans-serif}` +
        `heatpump-optimizer-card{display:block;width:900px;${theme}}`;
      document.head.appendChild(style);
      const card = document.createElement("heatpump-optimizer-card");
      card.setConfig({ type: "custom:heatpump-optimizer-card", what_if: true });
      card.hass = { states: st, language: "en", themes: { darkMode: dark } };
      document.body.appendChild(card);
      window.__card = card;
      card._onCardClick({});
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      await new Promise((r) => setTimeout(r, 80));
    }, [graphicStates, themeCss, dark]);
    return page.evaluate(() => {
      const hex = (h) => {
        const n = parseInt(h.slice(1), 16);
        return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
      };
      const parse = (s) => {
        if (!s || s === "transparent" || s === "none") return null;
        const m = s.match(/^rgba?\((\d+),\s*(\d+),\s*(\d+)/);
        if (m) return [+m[1], +m[2], +m[3]];
        if (s.startsWith("#")) return hex(s.length === 4
          ? `#${s[1]}${s[1]}${s[2]}${s[2]}${s[3]}${s[3]}` : s);
        return null;
      };
      const lum = (c) => {
        const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
        return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
      };
      const ratio = (a, b) => {
        const la = lum(a), lb = lum(b);
        return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
      };
      const over = (fg, bg, a) => fg.map((v, i) => Math.round(a * v + (1 - a) * bg[i]));
      const host = window.__card;
      const rawBg = getComputedStyle(host).getPropertyValue("--card-background-color").trim();
      const bg = parse(rawBg) || parse(getComputedStyle(host).backgroundColor) || [255, 255, 255];
      const root = host.shadowRoot;
      // What an in-chart object is drawn on: its panel's own fill (R9-UI-4),
      // where the chart has panels; else the card.
      const panel = root.querySelector("dialog[open] rect.panel") || root.querySelector("rect.panel");
      const plotBg = (panel && parse(getComputedStyle(panel).fill)) || bg;
      const against = (el, prop, floor) => {
        if (!el) return { missing: true, ratio: 0, floor };
        const cs = getComputedStyle(el);
        const color = parse(cs[prop]) || parse(el.getAttribute(prop));
        const op = Number(cs.opacity);
        if (!color || !Number.isFinite(op)) return { missing: true, ratio: 0, floor };
        const r = ratio(over(color, plotBg, op), plotBg);
        return { missing: false, ratio: +r.toFixed(3), floor, ok: r >= floor };
      };
      const series = [...root.querySelectorAll(".series[data-key]")];
      const seriesWorst = series.reduce((w, el) => {
        const cs = getComputedStyle(el);
        const prop = (cs.stroke && cs.stroke !== "none") ? "stroke" : "fill";
        const m = against(el, prop, 3);
        return (!m.missing && m.ratio < w.ratio) ? { ...m, n: (w.n || 0) + 1 } : { ...w, n: (w.n || 0) + 1 };
      }, { ratio: Infinity, missing: series.length === 0, floor: 3, n: 0 });
      return {
        now: against(root.querySelector("line.now"), "stroke", 3),
        nowLabel: against(root.querySelector("text.now-label"), "fill", 4.5),
        estLabel: against(root.querySelector("text.estimated-label"), "fill", 4.5),
        nowTemp: against(root.querySelector("text.now-temp"), "fill", 4.5),
        estimatedEdge: against(root.querySelector("line.estimated-edge"), "stroke", 3),
        gridV: against(root.querySelector("line.grid.grid-v"), "stroke", 1.3),
        gridH: against(root.querySelector("line.grid.grid-h"), "stroke", 1.3),
        series: { ...seriesWorst, missing: series.length === 0 },
      };
    });
  };
  for (const [label, theme] of [["HA light theme", HA_LIGHT], ["HA dark theme", HA_DARK]]) {
    const g = await graphicsOf(theme, theme === HA_DARK);
    check(`C4 now marker clears 3:1 (${label})`,
      !g.now.missing && g.now.ok, g.now.missing ? "missing .now" : `${g.now.ratio}:1`);
    check(`C4 now label clears 4.5:1 (${label})`,
      !g.nowLabel.missing && g.nowLabel.ok,
      g.nowLabel.missing ? "missing .now-label" : `${g.nowLabel.ratio}:1`);
    check(`C4 estimated-price edge clears 3:1 (${label})`,
      !g.estimatedEdge.missing && g.estimatedEdge.ok,
      g.estimatedEdge.missing ? "missing .estimated-edge" : `${g.estimatedEdge.ratio}:1`);
    check(`C4 vertical gridline is perceptible, not 3:1 (${label})`,
      !g.gridV.missing && g.gridV.ok && g.gridV.ratio < 3,
      g.gridV.missing ? "missing .grid.grid-v" : `${g.gridV.ratio}:1`);
    check(`C4 horizontal gridline is perceptible, not 3:1 (${label})`,
      !g.gridH.missing && g.gridH.ok && g.gridH.ratio < 3,
      g.gridH.missing ? "missing .grid.grid-h" : `${g.gridH.ratio}:1`);
    check(`C4 every .series[data-key] clears 3:1 (${label})`,
      !g.series.missing && g.series.ok,
      g.series.missing ? "no .series[data-key]" : `worst ${g.series.ratio}:1`);
  }

  // A community dark theme that reports darkMode false keeps the light plot
  // panel, so the three chart labels must keep the ink that pairs with it:
  // the theme's own text colour reads 1.31:1 there.
  {
    const g = await graphicsOf(HA_DARK, false);
    const bad = ["nowLabel", "estLabel", "nowTemp"].filter((k) => g[k].missing || !g[k].ok);
    check("chart labels clear 4.5:1 on a dark theme that reports darkMode false", !bad.length,
      bad.map((k) => `${k} ${g[k].ratio}:1`).join(", "));
  }

  // --- R8 D4-01 (#1522): keyboard reading order ---------------------------
  // The rules above each read a selector list, and a control no list names is
  // a control no rule measures. Tab reaches every control by construction.
  // So this arm walks real Tab presses through every view (the tile and each
  // dialog page) at the three required viewports. It refuses a step whose
  // target sits more than ROW_TOL of a row ABOVE the previous stop while not
  // starting to the right of that stop's right edge. That is a jump back up the
  // screen, rather than a wrap to the next row or a move to the top of the
  // next column. Positions are read after the walk, with every scroller
  // reset, so a focus that scrolled the body is not a jump. A positive
  // tabindex would satisfy the walk by overriding the DOM order a screen
  // reader still follows, so it is refused outright.
  const ROW_TOL = 0.6;
  const orderPage = await browser.newPage({ viewport: { width: 375, height: 812 } });
  orderPage.on("pageerror", (err) => console.log(`  page error: ${err.message}`));
  await orderPage.goto("about:blank");
  await orderPage.addScriptTag({ path: CARD_SRC });
  await orderPage.evaluate(([frozen]) => {
    const Real = Date;
    class Frozen extends Real {
      constructor(...a) { super(...(a.length ? a : [frozen])); }
      static now() { return frozen; }
    }
    window.Date = Frozen;
  }, [Date.parse(plan.dhw_plan.forecast[0].t) + 6 * 3600 * 1000]);
  const tabWalk = async () => {
    await orderPage.evaluate(() => {
      window.__stops = [];
      if (document.activeElement) document.activeElement.blur();
    });
    for (let i = 0; i < 200; i++) {
      await orderPage.keyboard.press("Tab");
      const more = await orderPage.evaluate(() => {
        let el = document.activeElement;
        while (el && el.shadowRoot && el.shadowRoot.activeElement) el = el.shadowRoot.activeElement;
        if (!el || el === document.body) return false;
        const s = window.__stops;
        if (s.length && s[0] === el) return false;
        // A time input takes one Tab per field: one control, one stop.
        if (s[s.length - 1] !== el) s.push(el);
        return true;
      });
      if (!more) break;
    }
    return orderPage.evaluate(() => {
      window.scrollTo(0, 0);
      const scrollers = (n) => {
        const out = [];
        for (; n; n = n.parentNode || n.host) {
          if (n.nodeType === 1 && (n.scrollTop || n.scrollLeft)) out.push(n);
        }
        return out;
      };
      for (const el of window.__stops) for (const n of scrollers(el)) { n.scrollTop = 0; n.scrollLeft = 0; }
      const root = window.__card ? window.__card.shadowRoot : document;
      return {
        positive: [...root.querySelectorAll("[tabindex]")].filter((e) => e.tabIndex > 0).length,
        stops: window.__stops.map((el) => {
          const r = el.getBoundingClientRect();
          const cls = el.getAttribute("class") || "";
          return { who: `${el.tagName.toLowerCase()}.${cls.split(" ")[0]}`,
                   x: r.left, y: r.top, w: r.width, h: r.height };
        }).filter((s) => s.w > 0 && s.h > 0),
      };
    });
  };
  const backward = (stops) => {
    const out = [];
    for (let i = 1; i < stops.length; i++) {
      const a = stops[i - 1], b = stops[i];
      const row = Math.max(a.h, b.h, 16);
      if (a.y - b.y > ROW_TOL * row && b.x <= a.x + a.w) {
        out.push(`${a.who}@(${a.x.toFixed(0)},${a.y.toFixed(0)}) -> ${b.who}@(${b.x.toFixed(0)},${b.y.toFixed(0)})`);
      }
    }
    return out;
  };
  // The positive control: a hand-built row whose DOM order runs against its
  // painted order, and its null twin -- the rule must fire on the first and
  // only the first, or it is measuring something other than reading order.
  const handBuilt = async (dir) => {
    await orderPage.evaluate((d) => {
      window.__card = null;
      document.body.innerHTML =
        `<div style="display:flex;flex-direction:${d};gap:12px;padding:12px">` +
        `<button>first</button><button>second</button><button>third</button></div>`;
    }, dir);
    return backward((await tabWalk()).stops);
  };
  const reversed = await handBuilt("column-reverse");
  const straight = await handBuilt("column");
  check("R8 D4-01 the reading-order rule fires on a hand-built out-of-order row",
    reversed.length === 2 && straight.length === 0,
    `reversed ${reversed.length}, straight ${straight.length} backward step(s)`);

  // Every view the card draws: the tile (and its score breakdown), and each
  // dialog page. The plan page is drawn twice, the second with every optional
  // control the what-if panel and the zoom row can add. The setup page is drawn
  // twice, the second with its entity picker open.
  const ORDER_VIEWS = [
    { name: "tile" }, { name: "tile_score", score: true },
    { name: "plan", page: "plan" }, { name: "plan_busy", page: "plan", busy: true },
    { name: "setup", page: "setup" },
    { name: "setup_picker", page: "setup", open: "dialog rect.setup-hit" },
    { name: "savings", page: "savings" },
    { name: "advisor", page: "advisor" },
  ];
  const orderCells = [];
  for (const [w, h] of [[375, 812], [768, 1024], [1280, 800]]) {
    await orderPage.setViewportSize({ width: w, height: h });
    for (const view of ORDER_VIEWS) {
      await orderPage.evaluate(async ([st0, w2, v]) => {
        const st = JSON.parse(JSON.stringify(st0));
        if (v.score) {
          // The headline stats, whose score pill is a control and opens a
          // breakdown panel.
          st["sensor.heat_pump_optimizer_predicted_savings"] = {
            state: "12.34", attributes: { unit_of_measurement: "SEK" } };
          st["sensor.heat_pump_optimizer_savings_percentage"] = { state: "8.2", attributes: {} };
          st["sensor.heat_pump_optimizer_optimization_score"] = {
            state: "82", attributes: { envelope: 90, machine: 75 } };
        }
        if (v.busy) {
          // Every optional what-if control drawn at once: DHW windows (a
          // select, two times and a remove each) and the override's
          // back-to-automatic button.
          st["sensor.heat_pump_optimizer_plan_dhw_heating"].attributes.dhw_windows_spec =
            "weekdays 06:00-08:30, weekend 08:00-09:30";
          st["sensor.heat_pump_optimizer_plan_space_heating"].attributes.manual_override = {
            active: true, expires_at: new Date(Date.now() + 5 * 3600e3).toISOString(),
            space_slots: [], dhw_slots: [], released_space: [], released_dhw: [] };
        }
        document.body.innerHTML =
          `<style>body{margin:0;font-family:-apple-system,"Segoe UI",sans-serif}` +
          `heatpump-optimizer-card{display:block;width:${Math.min(w2 - 16, 500)}px;margin:8px}</style>`;
        const card = document.createElement("heatpump-optimizer-card");
        card.setConfig({ type: "custom:heatpump-optimizer-card", what_if: true });
        card.hass = { states: st, language: "en" };
        document.body.appendChild(card);
        window.__card = card;
        const settle = async () => {
          await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
          await new Promise((r) => setTimeout(r, 120));
        };
        if (v.score) {
          card._scoreOpen = true;
          card._render();
        }
        if (v.page) {
          card._onCardClick({});
          card.dialog.page = v.page;
          card._render();
        }
        await settle();
        // The setup picker, opened from the keyboard as a user would: focus
        // a diagram row, press Enter. It overlays the diagram.
        if (v.open) {
          const hit = card.shadowRoot.querySelector(v.open);
          hit.focus();
          hit.dispatchEvent(new KeyboardEvent("keydown",
            { key: "Enter", bubbles: true, composed: true }));
          await settle();
        }
        // Zoomed in, the view's reset button is enabled and joins the walk.
        if (v.busy) {
          card.shadowRoot.querySelector("dialog .vc-in").click();
          await settle();
        }
      }, [clipStates, w, view]);
      const walk = await tabWalk();
      orderCells.push({ w, h, view: view.name, n: walk.stops.length, positive: walk.positive,
                        back: backward(walk.stops) });
    }
  }
  await orderPage.close();
  console.log(`        tab stops: ${orderCells.map((c) => `${c.w} ${c.view}=${c.n}`).join(", ")}`);
  const jumps = orderCells.filter((c) => c.back.length);
  check("R8 D4-01 no Tab step jumps back up the screen, on any view at 375, 768 or 1280",
    jumps.length === 0,
    jumps.length
      ? jumps.map((c) => `${c.w}x${c.h} ${c.view}: ${c.back.join(" | ")}`).join("; ")
      : `${orderCells.length} cell(s), ${orderCells.reduce((s, c) => s + c.n, 0)} stop(s)`);
  check("R8 D4-01 and no control reorders Tab with a positive tabindex",
    orderCells.every((c) => c.positive === 0),
    orderCells.filter((c) => c.positive).map((c) => `${c.w} ${c.view}: ${c.positive}`).join(", "));
  // The walk's own control: a view that yielded a handful of stops would pass
  // the rule above for having nothing to order.
  // With the setup picker open the walk counts two stops, so two is asked there.
  check("R8 D4-01 and the walk reached the controls of every view",
    orderCells.every((c) => c.n >= (c.view === "setup_picker" ? 2 : 3)) &&
      orderCells.filter((c) => c.view === "plan").every((c) => c.n >= 20),
    orderCells.map((c) => `${c.w} ${c.view}=${c.n}`).join(", "));

  // P9: the rendered-property rules over the state grid (see p9Grid above),
  // under the scope gridScope prints.
  gridMode = gridScope();
  console.log(`  ${gridMode.line}`);
  if (gridMode.run) {
    await p9Grid({ browser, check, plan, cardSrc: readFileSync(CARD_SRC, "utf8"),
      log: (line) => console.log(`  ${line}`) });
  }

  // B12: the README hero is a screenshot of this lane, not the card_rig
  // SVG B4 committed as an interim. Frozen at the payload's first sample
  // so the plot is the full horizon (same instant make_card_figures.mjs
  // uses). A committed PNG is not bit-stable across Chromium builds, so
  // CI never writes it; HPO_HERO_OUT is the generator. The check is that
  // this lane can take the picture: PNG magic, and a box the first
  // layout check already proved is a real tile.
  const heroAt = Date.parse(plan.space_plan.forecast[0].t);
  const heroPage = await browser.newPage({
    viewport: { width: 1024, height: 800 },
    deviceScaleFactor: 2,
  });
  try {
    await heroPage.goto("about:blank");
    await heroPage.addScriptTag({ path: CARD_SRC });
    await heroPage.evaluate(([st, theme, frozen]) => {
      const Real = Date;
      class Frozen extends Real {
        constructor(...a) { super(...(a.length ? a : [frozen])); }
        static now() { return frozen; }
      }
      window.Date = Frozen;
      const style = document.createElement("style");
      style.textContent =
        `body{margin:0;background:#fff;font-family:-apple-system,"Segoe UI",sans-serif}` +
        `.hero{padding:16px;background:#fff;display:inline-block}` +
        `heatpump-optimizer-card{display:block;width:900px;${theme}}`;
      document.head.appendChild(style);
      const wrap = document.createElement("div");
      wrap.className = "hero";
      const card = document.createElement("heatpump-optimizer-card");
      wrap.appendChild(card);
      document.body.appendChild(wrap);
      card.setConfig({ type: "custom:heatpump-optimizer-card" });
      card.hass = { states: st, language: "en" };
      window.__card = card;
    }, [pageStates(plan), HA_LIGHT, heroAt]); // the page fixture, so every tile and the headline lines are populated
    await heroPage.waitForTimeout(250);
    const heroBox = await heroPage.evaluate(() => {
      const card = window.__card;
      const svgs = card.shadowRoot ? [...card.shadowRoot.querySelectorAll("svg")] : [];
      let best = null;
      for (const svg of svgs) {
        const b = svg.getBoundingClientRect();
        if (!best || b.width * b.height > best.w * best.h) {
          best = { w: b.width, h: b.height };
        }
      }
      return best;
    });
    check("B12 hero card renders an svg with real size",
      heroBox !== null && heroBox.w > 600 && heroBox.h > 200,
      heroBox ? `${heroBox.w.toFixed(0)}x${heroBox.h.toFixed(0)} px` : "no svg");
    const shot = await heroPage.locator(".hero").screenshot({ type: "png" });
    check("B12 hero screenshot is a PNG of the dashboard tile",
      shot[0] === 0x89 && shot[1] === 0x50 && shot[2] === 0x4e && shot[3] === 0x47
        && shot.length > 20_000,
      `${shot.length} bytes`);
    const out = process.env.HPO_HERO_OUT;
    if (out) {
      writeFileSync(out, shot);
      console.log(`  wrote hero ${shot.length} bytes -> ${out}`);
    }
  } finally {
    await heroPage.close();
  }

  // U5 (R9-UI-3): the card's pages for docs/dashboard-card.md, in light and
  // dark -- the dashboard tile, then each dialog page -- from one fixture
  // that gives every page something to draw. Frozen six hours into the
  // payload, the instant the P9 grid measures, so the tile's price is the
  // plan's and the chart has a past and a future. Written only under
  // HPO_PAGES_OUT; checked always.
  await cardPages({ browser, check, plan, out: process.env.HPO_PAGES_OUT });
  await healthLayout({ browser, check, plan });

  // R9-UI-3 review (theme-contrast): Home Assistant reports
  // hass.themes.darkMode false for any theme without a dark mode, so a
  // community dark theme paints the card with dark variables and the light
  // literals. Every text run on a tile, a headline stat or the status pill
  // must clear 4.5:1 against what it is painted on, in that mismatch and in
  // its mirror image -- on the tile and on every dialog page.
  await themeMismatch({ browser, check, plan });
  await receiptOnPhone({ browser, check, plan });
  await oneGrid({ browser, check, plan });
  await tableKeepsItsPlace({ browser, check, plan });
  await everyFunction({ browser, check, plan });
  // Carry 0: the default theme switched live, both directions, dialog open.
  await themeLiveSwitch({ browser, check, plan });
  await blockerHide({ browser, check, plan });
  await startupRerender({ browser, check });

  // R9-UX-8: the narrative rows lay out on a phone and on a desktop.
  await narrativeLayout({ browser, check, plan, out: process.env.HPO_NL_OUT });
  await tileRows({ browser, check, plan, cardSrc: readFileSync(CARD_SRC, "utf8") });
  await cardCollapse({ browser, check, plan, out: process.env.HPO_NL_OUT });
  await processMatrix({ browser, check, plan, out: process.env.HPO_PROCESS_MATRIX_OUT });
  await dialogKeyboard({ browser, check, plan });
  await drawingAndControls({ browser, check, plan, states, setupStates: (topo) => {
    const st = { ...planStates(plan), ...setupSensorStates() };
    st[SPACE_ID].attributes.setup_topology = topo;
    return st;
  } });
  await processCard({ browser, check, plan });
} finally {
  await browser.close();
}

console.log(fails ? `\n${fails} BROWSER CHECK(S) FAILED` : "\nALL BROWSER CHECKS PASSED");
if (gridMode && !gridMode.run) console.log("P9 GRID SKIPPED -- the class barrier did not run on this diff");
process.exit(fails ? 1 : 0);
