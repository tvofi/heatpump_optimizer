// D4.M3 full-universe Chromium audit sweep (50 card_drift states x 6 languages x 3 viewports x 2 themes, plus mismatch/extra/coarse/reduced/wide cells).
// Metric: counts of typography, spacing/token, series/legend consistency, headline alignment, opacity-aware contrast, overflow/collision, and console issues across all 300 (state, language) cells.
// Run: HPO_PLANDATA=<path> node dev/audit/rounds/round13/D4/s3-twin/m3_sweep.mjs --out "$TMPDIR/m3_sweep.json"
// Expected: diagnostic sweep emitting RESULT summary lines (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 headless Chromium).
// Note: runs from repository root; never writes outside --out or os.tmpdir().

import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

import {
  DEFAULT_SPACE, DEFAULT_DHW, HOUR, EDITOR_TAG,
  planStates, setupSensorStates, qaTopologies, layoutCatalogTopo,
  realisticHistory, withActuals,
} from "../../../../../../tests/card_rig.mjs";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repo = path.resolve(__dirname, "../../../../../..");
const CARD_SRC = path.join(repo, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js");

function parseArg(name, fallback = null) {
  const i = process.argv.indexOf(name);
  return i >= 0 && i + 1 < process.argv.length ? process.argv[i + 1] : fallback;
}

const outPath = parseArg("--out", path.join(os.tmpdir(), "m3_sweep.json"));
const quick = process.argv.includes("--quick");
const testsDir = path.join(repo, "tests");
const defaultPlan = path.join(
  os.tmpdir(),
  `plandata-${createHash("sha256").update(testsDir).digest("hex").slice(0, 12)}.json`
);
const planPath = parseArg("--plan", process.env.HPO_PLANDATA || defaultPlan);
if (!existsSync(planPath)) {
  console.error(`FAIL: plan payload ${planPath} not found; run PYTHONPATH=tests/hastub python3 tests/plan_view.py first`);
  process.exit(1);
}
const plan = JSON.parse(readFileSync(planPath, "utf8"));
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;

const STATES = execFileSync("node", ["tests/card_drift.mjs", "--list"], { cwd: repo, encoding: "utf8" })
  .trim().split("\n").filter(Boolean);
const LANGUAGES = ["da", "de", "en", "fi", "nb", "sv"];
const VIEWPORTS = quick ? [[375, 812], [1280, 800]] : [[375, 812], [768, 1024], [1280, 800]];

const THEMES = {
  light: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;--secondary-text-color:#727272;
    --text-primary-color:#ffffff;--disabled-text-color:#bdbdbd;--primary-background-color:#fafafa;--secondary-background-color:#e5e5e5;
    --card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
  dark: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#e1e1e1;--secondary-text-color:#9b9b9b;
    --text-primary-color:#ffffff;--disabled-text-color:#6f6f6f;--primary-background-color:#111111;--secondary-background-color:#282828;
    --card-background-color:#1c1c1c;--divider-color:rgba(225,225,225,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
};

// Precompute Python-generated process topology fixtures once.
function processTopology(cfg) {
  return JSON.parse(execFileSync("python3", [
    "-c",
    "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components'];" +
    "from heatpump_optimizer.topology import describe_setup;print(json.dumps(describe_setup(json.loads(sys.argv[1]))))",
    JSON.stringify(cfg),
  ], { cwd: repo, encoding: "utf8", env: { ...process.env, PYTHONPATH: "tests/hastub" } }));
}

const PROC_OWNER_CFG = {
  topology_layout: "two_tank_4way", two_zone_mode: "on", mixing_valve_mode: "manual",
  wood_furnace_enabled: true, wood_tank_top_entity: "sensor.w", buffer_tank_volume: 300.0, dhw_enabled: true,
  tank_coupling: "joined", pump_inlet: "joining_pipe", dhw_wood_coil_enabled: true,
  heat_pump_switch_entity: "switch.pv_hp", heat_pump_power_entity: "sensor.pv_hp_power",
  flow_meter_entity: "sensor.pv_flow", house_flow_meter_entity: "sensor.pv_house_flow",
  buffer_tank_temp_entity: "sensor.pv_buf", wood_tank_bottom_entity: "sensor.pv_wb", dhw_temp_entity: "sensor.pv_dhw",
  indoor_temp_entity: "sensor.pv_in", lower_floor_temp_entity: "sensor.pv_in2",
  external_heat_entity: "binary_sensor.pv_burning", space_circulation_pump_entity: "switch.pv_pump",
};
const PROC_OWNER_TOPO = processTopology(PROC_OWNER_CFG);
const PROC_NO_BUF_TOPO = processTopology({
  topology_layout: "no_valve", dhw_enabled: true, heat_pump_switch_entity: "switch.pv_hp_off",
  heat_pump_fault_entity: "binary_sensor.pv_fault",
});

// Precompute reusable state fixtures in Node (JSON-serializable for browser).
const basePlan = planStates(plan);
const setupSensors = setupSensorStates();
const qa = qaTopologies();
const layoutCat = layoutCatalogTopo();
const histFull = realisticHistory(FROZEN, { power: true });
const histNoPower = realisticHistory(FROZEN, { power: false });

const FIX = {
  DEFAULT_SPACE, DEFAULT_DHW, HOUR, FROZEN, EDITOR_TAG,
  basePlan,
  actualPlan: withActuals(planStates(plan)),
  setupSensors,
  qa,
  layoutCat,
  histFull,
  histNoPower,
  procOwnerTopo: PROC_OWNER_TOPO,
  procNoBufTopo: PROC_NO_BUF_TOPO,
  firstT: plan.space_plan.forecast[0].t,
  fifthT: plan.space_plan.forecast[Math.min(4, plan.space_plan.forecast.length - 1)].t,
  dhwStart: Date.parse(plan.dhw_plan.forecast[0].t),
};

async function launchBrowser() {
  try {
    return await chromium.launch({ headless: true });
  } catch (err) {
    if (process.env.CHROME_EXECUTABLE) {
      return await chromium.launch({ headless: true, executablePath: process.env.CHROME_EXECUTABLE });
    }
    throw err;
  }
}

// This runs inside the browser page and registers helpers once per context.
function installBrowserDriver(fix) {
  const { DEFAULT_SPACE, DEFAULT_DHW, HOUR, FROZEN, EDITOR_TAG } = fix;
  const clone = (x) => JSON.parse(JSON.stringify(x));
  const noop = { stopPropagation() {}, preventDefault() {} };

  const bigStates = () => {
    const st = {};
    for (let i = 0; i < 400; i++) {
      st[`sensor.zz_probe_${String(i).padStart(3, "0")}`] = {
        state: "20.0", attributes: { unit_of_measurement: "°C", friendly_name: `Probe ${String(i).padStart(3, "0")}` },
      };
    }
    st["sensor.example"] = { state: "71.2", attributes: { unit_of_measurement: "°C", friendly_name: "Example sensor" } };
    st["sensor.example_2"] = { state: "48.9", attributes: { unit_of_measurement: "°C", friendly_name: "Example sensor" } };
    return st;
  };
  const scheduleStates = () => {
    const st = clone(fix.basePlan);
    st[DEFAULT_SPACE].attributes.day_start_hour = 7;
    st[DEFAULT_SPACE].attributes.day_end_hour = 22;
    st[DEFAULT_DHW].attributes.dhw_windows = "06:00-08:30, 17:00-22:00";
    return st;
  };
  const sharedStepStates = () => {
    const st = clone(fix.basePlan);
    const sp = st[DEFAULT_SPACE].attributes.forecast;
    const heating = new Set(sp.filter((p) => Number(p.space_power) > 0.05).map((p) => p.t));
    st[DEFAULT_DHW].attributes.forecast = st[DEFAULT_DHW].attributes.forecast.map((p) =>
      heating.has(p.t) ? { ...p, dhw_power: 1.5 } : p);
    return st;
  };
  const setupStates = (topo, extra) => {
    const st = { ...clone(fix.basePlan), ...clone(fix.setupSensors), ...(extra || {}) };
    st[DEFAULT_SPACE].attributes.setup_topology = clone(topo);
    return st;
  };
  const statStates = () => ({
    "sensor.heat_pump_optimizer_predicted_savings": { state: "12.34", attributes: { unit_of_measurement: "SEK" } },
    "sensor.heat_pump_optimizer_savings_percentage": { state: "8.2", attributes: {} },
    "sensor.heat_pump_optimizer_optimization_score": {
      state: "82",
      attributes: {
        envelope: 90, machine: 75, operation: 60,
        envelope_drivers: [{ code: "learned_heat_loss", points: 15.2 }, { code: "thermal_mass", points: -3.1 }],
        machine_drivers: [],
        operation_drivers: [{ code: "cheap_hours", points: 70.4 }],
      },
    },
    "sensor.heat_pump_optimizer_plan_narrative": {
      state: "cheap_price", attributes: { lines: ["Most heating is placed in the cheapest hours."], language: "en" },
    },
  });
  const woodStates = (fuel) => {
    const st = clone(fix.basePlan);
    st[DEFAULT_SPACE].attributes.wood_fuel = fuel;
    return st;
  };
  const awayStates = ({ sw = false, resolved = false } = {}) => {
    const st = clone(fix.basePlan);
    st["switch.heat_pump_optimizer_away"] = { state: sw ? "on" : "off", attributes: {} };
    st["datetime.heat_pump_optimizer_away_return"] = { state: "unknown", attributes: {} };
    st["binary_sensor.heat_pump_optimizer_away_mode"] = {
      state: resolved ? "on" : "off", attributes: { source: resolved && !sw ? "person.alice" : "none" },
    };
    return st;
  };
  const boostStates = ({ space = "off", dhw = "off", hours = 4, block = false, mode = "auto" } = {}) => {
    const st = clone(fix.basePlan);
    const sw = (m) => {
      if (m === "off") return { state: "off", attributes: {} };
      const start = FROZEN - (m === "ended" ? hours * HOUR + 60000 : HOUR);
      return {
        state: "on",
        attributes: {
          started_at: new Date(start).toISOString(),
          finishes_at: new Date(start + hours * HOUR).toISOString(),
          duration: `${hours}:00:00`,
        },
      };
    };
    if (space) st["switch.heat_pump_optimizer_boost_space"] = sw(space);
    if (dhw) st["switch.heat_pump_optimizer_dhw_boost"] = sw(dhw);
    if (block) st["switch.heat_pump_optimizer_block_dhw"] = { state: "on", attributes: {} };
    st["switch.heat_pump_optimizer_optimizer_active"] = { state: "on", attributes: { mode } };
    return st;
  };
  const savingsDataStates = (extraMonth = null, extraAttrs = {}) => {
    const st = clone(fix.basePlan);
    st["sensor.heat_pump_optimizer_monthly_savings"] = {
      state: "100.00",
      attributes: {
        unit_of_measurement: "SEK",
        savings_months: extraMonth || [
          { month: "2026-01", baseline_sek: 800, actual_sek: 652, savings_sek: 148, savings_pct: 18.5, estimated: false },
          { month: "2026-02", baseline_sek: 800, actual_sek: 700, savings_sek: 100, savings_pct: 12, estimated: true },
        ],
        receipts: [{
          month: "2026-01",
          lines: {
            spot: { kwh: 1238, sek: 498 }, grid_fee: { kwh: 1238, sek: 74 },
            capacity: { kwh: 0, sek: 40 }, space: { kwh: 900, sek: 360 },
            savings_baseline: { kwh: 1300, sek: 646 },
          },
          basis: ["spot", "grid_fee", "capacity"],
          total_sek: 612, capacity_peak_kw: 5.8, compressor_starts: 212,
          reasons: { scheduled: { kwh: 200, sek: 96 }, cheap_price: { kwh: 900, sek: 312 } },
        }],
        plan_replay: {
          day: "2026-02-14", start: "2026-02-14T00:05:00+01:00", step_minutes: 15,
          room: Array.from({ length: 97 }, (_, i) => 21 - 0.01 * i),
          cost: Array.from({ length: 97 }, (_, i) => 0.5 * i),
          measured: { t: [6, 12, 24], room: [20.7, 20.4, 20.0], cost: [13, 25, 50] },
        },
        ...extraAttrs,
      },
    };
    return st;
  };
  const makeHistoryApi = (entries, opts = {}) => ({
    async callApi(method, reqPath) {
      if (opts.never) return new Promise(() => {});
      if (opts.fail) throw new Error("history unreachable");
      const m = /^history\/period\/([^?]+)\?(.*)$/.exec(String(reqPath || ""));
      if (!m || method !== "GET") return [];
      const start = Date.parse(decodeURIComponent(m[1]));
      const q = new URLSearchParams(m[2]);
      const end = Date.parse(q.get("end_time"));
      const ids = (q.get("filter_entity_id") || "").split(",").filter(Boolean);
      const lean = q.has("no_attributes");
      const sigOnly = q.get("significant_changes_only") !== "0";
      return ids.map((id) => {
        let prev = null;
        let changed = null;
        return (entries[id] || [])
          .filter((s) => s.t >= start && s.t < end)
          .filter((s, i) => {
            const keep = !sigOnly || i === 0 || !s.attributes || String(s.state) !== prev;
            prev = String(s.state);
            return keep;
          })
          .map((s, i, rows) => {
            const stamp = s.stamp || new Date(s.t).toISOString();
            const attrOnly = i > 0 && s.attributes && String(s.state) === String(rows[i - 1].state);
            if (!attrOnly) changed = stamp;
            if (lean && i > 0) return { state: String(s.state), last_changed: changed };
            return { entity_id: id, state: String(s.state), attributes: lean ? {} : (s.attributes || {}), last_changed: changed, last_updated: stamp };
          });
      }).filter((a) => a.length);
    },
  });
  const waitFrames = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  const mount = (states, config, hassExtra, tag = "heatpump-optimizer-card") => {
    localStorage.clear();
    const old = document.querySelectorAll("heatpump-optimizer-card, heatpump-optimizer-card-editor, heatpump-optimizer-process-card");
    old.forEach((e) => e.remove());
    const el = document.createElement(tag);
    document.body.appendChild(el);
    el.setConfig({ type: `custom:${tag}`, ...(config || {}) });
    el.hass = { states, language: window.__lang, themes: { darkMode: window.__dark }, ...(hassExtra || {}) };
    return el;
  };
  const svgOf = (c) => {
    const dlg = c.shadowRoot.querySelector("dialog[open] .chartwrap svg");
    return dlg || c.shadowRoot.querySelector(".chartwrap svg");
  };
  const hoverAt = (c, t) => {
    const svg = svgOf(c);
    if (!svg || !c._plot) return false;
    svg.scrollIntoView({ block: "center", inline: "center" });
    const r = svg.getBoundingClientRect();
    const vb = svg.viewBox.baseVal;
    const xSvg = c._plot.scaleX(t);
    const clientX = r.left + (vb.width ? (xSvg / vb.width) * r.width : 0);
    const clientY = r.top + r.height * 0.45;
    c._onPointerMove({ currentTarget: svg, clientX, clientY });
    return true;
  };
  const apiOpen = (c) => (c.dialog ? c.dialog.open() : c._openExpanded());
  const apiPage = (c, page) => { if (c.dialog) c.dialog.page = page; else c._dialogPage = page; c._render(); };
  const apiSetup = (topo, extra) => {
    const c = mount(setupStates(topo, extra));
    c._onCardClick({});
    apiPage(c, "setup");
    return c;
  };

  window.__driveState = async (name) => {
    let c;
    let extra = {};
    switch (name) {
      case "no_plan": c = mount({}); break;
      case "no_plan_expanded": c = mount({}); apiOpen(c); break;
      case "plan_inline": c = mount(clone(fix.basePlan)); break;
      case "plan_inline_sv": c = mount(clone(fix.basePlan), {}, { language: "sv-SE" }); break;
      case "plan_short_window": c = mount(clone(fix.basePlan), { hours: 6 }); break;
      case "custom_title_currency": c = mount(clone(fix.basePlan), { title: "Värme", currency: "EUR", hours: 48 }); break;
      case "hidden_series": {
        c = mount(clone(fix.basePlan), { series: { outdoor: false, solar: false } });
        apiOpen(c);
        const chip = c.shadowRoot.querySelector('.chip[data-key="price"]');
        if (chip) chip.click();
        c.dialog.close();
        break;
      }
      case "score_open": {
        c = mount({ ...clone(fix.basePlan), ...statStates() });
        const stat = c.shadowRoot.querySelector('[data-stat="score"]');
        if (stat) stat.click();
        break;
      }
      case "expanded_plan": c = mount(clone(fix.basePlan)); c._onCardClick({}); break;
      case "what_if_off": c = mount(clone(fix.basePlan), { what_if: false }); c._onCardClick({}); break;
      case "expanded_zoomed": c = mount(clone(fix.basePlan)); c._onCardClick({}); c.view.zoom(0.25); break;
      case "draft_dirty_menu_open": {
        c = mount(clone(fix.basePlan), { what_if: true });
        c._onCardClick({});
        const geom = c._geom;
        const runs = c.manual.draft().dhw;
        const [lo] = c.manual.bounds();
        const i = runs.findIndex((r) => r.end > lo && r.start >= lo);
        const svg = svgOf(c);
        if (i >= 0 && svg && geom) {
          const r = svg.getBoundingClientRect();
          const vb = svg.viewBox.baseVal;
          const xToClient = (t) => r.left + (geom.plotL + ((t - geom.windowStart) / (geom.windowEnd - geom.windowStart)) * geom.plotW) / vb.width * r.width;
          const target = svg.querySelector(`.slot-hit[data-channel="dhw"][data-index="${i}"]`) || svg;
          target.dispatchEvent(new PointerEvent("pointerdown", { clientX: xToClient(runs[i].start + 60000), clientY: r.top + 40, bubbles: true }));
          window.dispatchEvent(new PointerEvent("pointermove", { clientX: xToClient(runs[i].start + 60000 + HOUR), clientY: r.top + 40, bubbles: true }));
          window.dispatchEvent(new PointerEvent("pointerup", { bubbles: true }));
        }
        c.lanes.openMenu("space", geom.windowStart + 2 * HOUR, 120, 40, svg, false);
        break;
      }
      case "draft_mid_drag": {
        c = mount(clone(fix.basePlan), { what_if: true });
        c._onCardClick({});
        const geom = c._geom;
        const runs = c.manual.draft().dhw;
        const [lo] = c.manual.bounds();
        const i = runs.findIndex((r) => r.end > lo && r.start >= lo);
        const svg = svgOf(c);
        if (i >= 0 && svg && geom) {
          const r = svg.getBoundingClientRect();
          const vb = svg.viewBox.baseVal;
          const xToClient = (t) => r.left + (geom.plotL + ((t - geom.windowStart) / (geom.windowEnd - geom.windowStart)) * geom.plotW) / vb.width * r.width;
          const target = svg.querySelector(`.slot-hit[data-channel="dhw"][data-index="${i}"]`) || svg;
          target.dispatchEvent(new PointerEvent("pointerdown", { clientX: xToClient(runs[i].start + 60000), clientY: r.top + 40, bubbles: true }));
          window.dispatchEvent(new PointerEvent("pointermove", { clientX: xToClient(runs[i].start + 60000 + HOUR), clientY: r.top + 40, bubbles: true }));
        }
        break;
      }
      case "whatif_edited": {
        c = mount(scheduleStates(), { what_if: true }, { callService: async () => ({ response: { results: {} } }) });
        c._onCardClick({});
        const inp = c.shadowRoot.querySelector(".wi-dhw-min");
        if (inp) {
          inp.value = "42";
          c.whatIf.onInput({ target: inp, stopPropagation() {}, preventDefault() {} });
          clearTimeout(c.whatIf.timer); c.whatIf.timer = null;
        }
        c.whatIf.onAddWindow({ stopPropagation() {}, preventDefault() {} });
        break;
      }
      case "whatif_weekly": {
        const st = clone(fix.basePlan);
        st[DEFAULT_DHW].attributes.dhw_windows = "06:00-08:30";
        st[DEFAULT_DHW].attributes.dhw_windows_spec = "weekdays 06:00-08:30, weekend 08:00-09:30";
        c = mount(st, { what_if: true });
        c._onCardClick({});
        break;
      }
      case "override_active": {
        const st = clone(fix.basePlan);
        const info = { active: true, expires_at: new Date(FROZEN + 5 * HOUR).toISOString(), space_slots: [], dhw_slots: [], released_space: [], released_dhw: [] };
        st[DEFAULT_SPACE].attributes.manual_override = info;
        st[DEFAULT_DHW].attributes.manual_override = info;
        c = mount(st, { what_if: true });
        apiOpen(c);
        break;
      }
      case "shared_steps": c = mount(sharedStepStates()); c._onCardClick({}); break;
      case "shared_steps_hover": {
        const st = sharedStepStates();
        c = mount(st);
        c._onCardClick({});
        await waitFrames();
        const plot = c._plot;
        const sp = st[DEFAULT_SPACE].attributes.forecast;
        const first = sp.find((p) => Number(p.space_power) > 0.05 && Date.parse(p.t) >= plot.windowStart);
        extra.hovered = hoverAt(c, first ? Date.parse(first.t) + 450000 : plot.windowStart + 5 * HOUR);
        break;
      }
      case "tooltip_hover": {
        c = mount(clone(fix.basePlan));
        c._onCardClick({});
        await waitFrames();
        extra.hovered = hoverAt(c, c._plot.windowStart + 5 * HOUR);
        break;
      }
      case "coarse_pointer": c = mount(clone(fix.basePlan)); c._onCardClick({}); break;
      case "reduced_motion": c = mount(clone(fix.basePlan)); break;
      case "setup_single_buffer": c = apiSetup(fix.qa.base); break;
      case "setup_two_tank": c = apiSetup(fix.qa.twoTank); break;
      case "setup_coil": c = apiSetup(fix.qa.coil); break;
      case "advisor_page": {
        const st = setupStates(fix.qa.base);
        st[DEFAULT_SPACE].attributes.sensor_advisor = {
          basis: "history",
          candidates: [
            { key: "buffer_tank_temp_entity", label: "Buffer tank temperature", spread_c: 4.13, parameters: ["buffer_cooling_rate"], priced: true },
            { key: "lower_floor_temp_entity", label: "Lower floor temperature", spread_c: 2.87, parameters: ["lower_floor_loss_ratio"], priced: true },
            { key: "dhw_temp_entity", label: "Hot water temperature", priced: false, reason: "no_clamped_parameter" },
            { key: "outdoor_temp_entity", label: "Outdoor temperature", priced: false, reason: "weather_backed" },
          ],
        };
        c = mount(st); c._onCardClick({}); apiPage(c, "advisor");
        break;
      }
      case "savings_page": c = mount(savingsDataStates()); c._onCardClick({}); apiPage(c, "savings"); break;
      case "savings_empty": c = mount(clone(fix.basePlan)); c._onCardClick({}); apiPage(c, "savings"); break;
      case "health_page": c = mount(setupStates(fix.qa.base)); c._onCardClick({}); apiPage(c, "health"); break;
      case "setup_not_published": c = mount(clone(fix.basePlan)); c._onCardClick({}); apiPage(c, "setup"); break;
      case "advisor_empty": {
        const st = setupStates(fix.qa.base);
        st[DEFAULT_SPACE].attributes.sensor_advisor = { basis: "history", candidates: [] };
        c = mount(st); c._onCardClick({}); apiPage(c, "advisor");
        break;
      }
      case "layout_editing_dragged": {
        c = apiSetup(fix.layoutCat);
        const toggle = c.shadowRoot.querySelector(".layout-edit-toggle");
        if (toggle) toggle.click();
        const l = c.layoutEditor;
        const box = l && l.boxes && l.boxes.find((b) => b.place === "buffer_tank");
        if (box) {
          const from = { x: box.x + box.w / 2, y: box.y + box.h / 2 };
          const to = { x: from.x + 40, y: from.y + 30 };
          const svg = c.shadowRoot.querySelector(".setup-svg");
          const r = svg.getBoundingClientRect();
          const vb = svg.viewBox.baseVal;
          const pt = (p) => ({ clientX: r.left + (p.x / vb.width) * r.width, clientY: r.top + (p.y / vb.height) * r.height, target: svg, ...noop });
          l.onDown(pt(from));
          l.onMove(pt({ x: (from.x + to.x) / 2, y: (from.y + to.y) / 2 }));
          l.onUp(pt(to));
        }
        break;
      }
      case "layout_editing_tidy": {
        c = apiSetup(fix.layoutCat);
        const toggle = c.shadowRoot.querySelector(".layout-edit-toggle");
        if (toggle) toggle.click();
        const l = c.layoutEditor;
        const box = l && l.boxes && l.boxes.find((b) => b.place === "buffer_tank");
        if (box) {
          const from = { x: box.x + box.w / 2, y: box.y + box.h / 2 };
          const to = { x: from.x + 40, y: from.y + 30 };
          const svg = c.shadowRoot.querySelector(".setup-svg");
          const r = svg.getBoundingClientRect();
          const vb = svg.viewBox.baseVal;
          const pt = (p) => ({ clientX: r.left + (p.x / vb.width) * r.width, clientY: r.top + (p.y / vb.height) * r.height, target: svg, ...noop });
          l.onDown(pt(from));
          l.onMove(pt({ x: (from.x + to.x) / 2, y: (from.y + to.y) / 2 }));
          l.onUp(pt(to));
        }
        const tidy = c.shadowRoot.querySelector(".layout-tidy");
        if (tidy) tidy.click();
        break;
      }
      case "picker_open_filtered": {
        c = apiSetup(fix.qa.base, bigStates());
        const hit = c.shadowRoot.querySelector('.setup-hit[data-key="wood_tank_top_entity"]');
        if (hit) hit.dispatchEvent(new MouseEvent("click", { bubbles: true }));
        const box = c.shadowRoot.querySelector(".sp-filter");
        if (box) { box.value = "example"; box.dispatchEvent(new Event("input", { bubbles: true })); }
        break;
      }
      case "wood_alert": c = mount(woodStates({ cheaper: true, show_whatif: true, ready: true, slots: [] })); break;
      case "wood_lane": c = mount(woodStates({ cheaper: false, show_whatif: true, ready: true, slots: [{ start: fix.firstT, end: fix.fifthT, source: "detected" }] })); break;
      case "wood_whatif": c = mount(woodStates({ cheaper: false, show_whatif: true, ready: true, slots: [] }), { what_if: true }); c._onCardClick({}); break;
      case "away_toggle": c = mount(awayStates()); c._onCardClick({}); break;
      case "away_return": c = mount(awayStates({ sw: true })); c._onCardClick({}); break;
      case "away_status": c = mount(awayStates({ resolved: true })); c._onCardClick({}); break;
      case "boost_off": c = mount(boostStates()); break;
      case "boost_running": c = mount(boostStates({ space: "on" })); break;
      case "boost_expiring": c = mount(boostStates({ dhw: "ended", hours: 2 })); break;
      case "boost_no_dhw": c = mount(boostStates({ dhw: null })); break;
      case "boost_running_sv": c = mount(boostStates({ space: "on", dhw: "on" }), {}, { language: "sv-SE" }); break;
      case "editor_schema": {
        c = mount({}, { hours: 12, series: { solar: false } }, {}, EDITOR_TAG);
        extra.editorSchemaKeys = c._schema ? c._schema().length : 0;
        break;
      }
      case "history_panned": {
        const api = makeHistoryApi(fix.histFull);
        c = mount(clone(fix.actualPlan), {}, { callApi: api.callApi });
        c._onCardClick({}); c.view.panBy(-10 * HOUR);
        await new Promise((r) => setTimeout(r, 20));
        break;
      }
      case "history_deep_panned": {
        const api = makeHistoryApi(fix.histFull);
        c = mount(clone(fix.actualPlan), {}, { callApi: api.callApi });
        c._onCardClick({}); c.view.panBy(-40 * HOUR);
        await new Promise((r) => setTimeout(r, 20));
        break;
      }
      case "history_no_power": {
        const api = makeHistoryApi(fix.histNoPower);
        c = mount(clone(fix.actualPlan), {}, { callApi: api.callApi });
        c._onCardClick({}); c.view.panBy(-20 * HOUR);
        await new Promise((r) => setTimeout(r, 20));
        break;
      }
      case "history_unavailable": {
        const api = makeHistoryApi({});
        c = mount(clone(fix.actualPlan), {}, { callApi: api.callApi });
        c._onCardClick({}); c.view.panBy(-10 * HOUR);
        await new Promise((r) => setTimeout(r, 20));
        break;
      }
      case "history_pending": {
        const api = makeHistoryApi({}, { never: true });
        c = mount(clone(fix.actualPlan), {}, { callApi: api.callApi });
        c._onCardClick({}); c.view.panBy(-10 * HOUR);
        await new Promise((r) => setTimeout(r, 20));
        break;
      }
      // Extra error/empty/scenario states beyond card_drift --list
      case "extra_pin_fail": {
        c = mount(clone(fix.basePlan), { what_if: true }, { callService: async () => { throw new Error("boom"); } });
        c._onCardClick({});
        const runs = c.manual.draft().dhw;
        const [lo] = c.manual.bounds();
        const i = runs.findIndex((r) => r.end > lo && r.start >= lo);
        const geom = c._geom;
        const svg = svgOf(c);
        if (i >= 0 && svg && geom) {
          const r = svg.getBoundingClientRect();
          const vb = svg.viewBox.baseVal;
          const xToClient = (t) => r.left + (geom.plotL + ((t - geom.windowStart) / (geom.windowEnd - geom.windowStart)) * geom.plotW) / vb.width * r.width;
          const target = svg.querySelector(`.slot-hit[data-channel="dhw"][data-index="${i}"]`) || svg;
          target.dispatchEvent(new PointerEvent("pointerdown", { clientX: xToClient(runs[i].start + 60000), clientY: r.top + 40, bubbles: true }));
          window.dispatchEvent(new PointerEvent("pointermove", { clientX: xToClient(runs[i].start + 60000 + HOUR), clientY: r.top + 40, bubbles: true }));
          window.dispatchEvent(new PointerEvent("pointerup", { bubbles: true }));
        }
        const pin = c.shadowRoot.querySelector(".wi-pin");
        if (pin) pin.click();
        await new Promise((r) => setTimeout(r, 20));
        break;
      }
      case "extra_save_fail": {
        c = mount(scheduleStates(), { what_if: true }, { callService: async () => { throw new Error("save failed"); } });
        c._onCardClick({});
        const end = c.shadowRoot.querySelector(".wi-day-end");
        if (end) { end.value = "21:00"; end.dispatchEvent(new Event("change", { bubbles: true })); }
        const save = c.shadowRoot.querySelector(".wi-save");
        if (save) { save.click(); save.click(); }
        await new Promise((r) => setTimeout(r, 20));
        break;
      }
      case "extra_boost_no_entry": {
        c = mount(boostStates(), {}, { callService: async () => ({}) });
        const pill = c.shadowRoot.querySelector(".boost-pill");
        if (pill) pill.click();
        await new Promise((r) => setTimeout(r, 20));
        break;
      }
      case "extra_space_blocked": {
        const st = clone(fix.basePlan);
        st[DEFAULT_SPACE].attributes.space_blocked = true;
        c = mount(st);
        break;
      }
      case "extra_savings_scenario": {
        const st = savingsDataStates([
          { month: "2026-01", baseline_sek: 800, actual_sek: 652, savings_sek: 148, savings_pct: 18.5, scenario_savings_sek: 210, scenario_savings_pct: 26.2, saving_wood_cost: "estimated" },
          { month: "2025-12", baseline_sek: 700, actual_sek: 712, savings_sek: -12, savings_pct: -1.7, scenario_savings_sek: -5, scenario_savings_pct: -0.7, below_meter_floor: true },
        ], { scenario_savings: { status: "entity_unavailable" } });
        c = mount(st, { show_scenario_savings: true });
        c._onCardClick({}); apiPage(c, "savings");
        break;
      }
      case "extra_health_full": {
        const st = setupStates(fix.qa.base);
        st[DEFAULT_SPACE].attributes.model_health = {
          heat_loss: { learned: true, samples: 14, required: 10, value: 0.18 },
          thermal_mass: { learned: false, samples: 3, required: 10 },
          internal_gains_by_hour: Array.from({ length: 24 }, (_, h) => 0.3 + 0.2 * Math.sin(h / 4)),
        };
        st[DEFAULT_SPACE].attributes.input_health = [
          { key: "outdoor_temp_entity", ok: false, stale: true },
          { key: "indoor_temp_entity", ok: true },
        ];
        c = mount(st); c._onCardClick({}); apiPage(c, "health");
        break;
      }
      case "extra_assistant_err": {
        const st = setupStates(fix.qa.base);
        c = mount(st, {}, { user: { is_admin: true }, callService: async () => { throw new Error("service unavailable"); }, connection: { sendMessagePromise: async () => ({ entity_id: DEFAULT_SPACE, config_entry_id: "e1" }) } });
        c._onCardClick({}); apiPage(c, "setup");
        const btn = c.shadowRoot.querySelector(".asst-export");
        if (btn) btn.click();
        await new Promise((r) => setTimeout(r, 20));
        break;
      }
      case "extra_process_owner": {
        const st = setupStates(fix.procOwnerTopo, {
          "switch.pv_hp": { state: "on", attributes: {} },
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
          "switch.pv_pump": { state: "on", attributes: {} },
        });
        c = mount(st); c._onCardClick({}); apiPage(c, "setup");
        const pv = c.shadowRoot.querySelector('[data-setup-view="process"]');
        if (pv) pv.click();
        break;
      }
      default:
        throw new Error("unknown state: " + name);
    }
    await waitFrames();
    return window.__measure(c, name, extra);
  };

  // Opacity-aware contrast & comprehensive M3 measurements.
  const rgba = (s) => (String(s || "").match(/[\d.]+/g) || []).map(Number);
  const lum = ([r, g, b]) => [r, g, b].map((v) => {
    v /= 255;
    return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
  }).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
  const ratio = (fg, bg) => {
    const [l1, l2] = [lum(fg), lum(bg)].sort((a, b) => b - a);
    return (l1 + 0.05) / (l2 + 0.05);
  };
  const ancestorChain = (el) => {
    const out = [];
    for (let e = el; e; e = e.parentElement || (e.getRootNode() && e.getRootNode().host)) out.push(e);
    return out;
  };
  const effectiveOpacity = (el) => {
    let op = 1;
    for (const e of ancestorChain(el)) {
      if (e.nodeType !== 1) continue;
      const o = parseFloat(getComputedStyle(e).opacity);
      if (Number.isFinite(o)) op *= o;
    }
    return op;
  };
  const bgOf = (el) => {
    for (const e of ancestorChain(el)) {
      if (e.nodeType !== 1) continue;
      const c = rgba(getComputedStyle(e).backgroundColor);
      if (c.length === 3 || (c.length === 4 && c[3] >= 0.999)) return c.slice(0, 3);
    }
    return [255, 255, 255];
  };
  const svgBgOf = (el) => {
    const svg = el.closest("svg");
    if (!svg) return bgOf(el);
    // Check panel / setup-box / pv-bg / card background behind this SVG text node.
    const r = el.getBoundingClientRect();
    const cx = r.left + r.width / 2;
    const cy = r.top + r.height / 2;
    const root = el.getRootNode();
    if (root && root.elementsFromPoint) {
      const stack = root.elementsFromPoint(cx, cy);
      let passedSelf = false;
      for (const node of stack) {
        if (node === el) { passedSelf = true; continue; }
        if (!passedSelf && el.contains(node)) continue;
        if (node.tagName && ["rect", "circle", "ellipse", "path"].includes(node.tagName.toLowerCase())) {
          const cs = getComputedStyle(node);
          const f = rgba(cs.fill);
          const fo = parseFloat(cs.fillOpacity) * parseFloat(cs.opacity);
          if (f.length >= 3 && (f.length === 3 || f[3] > 0.9) && fo >= 0.9) return f.slice(0, 3);
        }
        const cs = getComputedStyle(node);
        const bc = rgba(cs.backgroundColor);
        if (bc.length === 3 || (bc.length === 4 && bc[3] >= 0.999)) return bc.slice(0, 3);
      }
    }
    // Fallback to nearest explicit setup-box / plot / bg rect in the same svg
    if (el.closest(".setup-svg > g")) {
      const box = svg.querySelector("rect.setup-box");
      if (box) {
        const f = rgba(getComputedStyle(box).fill);
        if (f.length >= 3) return f.slice(0, 3);
      }
    }
    const bgRect = svg.querySelector("rect.panel, rect.pv-bg");
    if (bgRect) {
      const f = rgba(getComputedStyle(bgRect).fill);
      if (f.length >= 3) return f.slice(0, 3);
    }
    return bgOf(svg);
  };
  const keyOf = (el) => {
    const tag = el.tagName.toLowerCase();
    const cls = el.classList.length ? "." + [...el.classList].sort().join(".") : "";
    const parent = el.parentElement ? el.parentElement.tagName.toLowerCase() + (el.parentElement.classList.length ? "." + [...el.parentElement.classList].slice(0, 2).join(".") : "") : "";
    return `${parent}>${tag}${cls}`;
  };

  window.__measure = (card, stateName, extra) => {
    const root = card.shadowRoot;
    const dlg = root ? root.querySelector("dialog[open]") : null;
    const scope = dlg || root;
    const sub12 = [];
    const lowContrast = [];
    const lowContrastOpacityOnly = [];
    const fontFamilies = {};
    const fontSizes = {};
    const fontWeights = {};
    const svgTextLow = [];
    const svgSub12 = [];
    const svgColors = [];
    const overflows = [];
    const styleSamples = {};

    if (!scope) return { state: stateName, emptyRoot: true, extra };

    const viewScale = (svg) => {
      const r = svg.getBoundingClientRect();
      const vb = svg.viewBox && svg.viewBox.baseVal;
      if (!vb || !vb.width || !r.width) return 1;
      return r.width / vb.width;
    };

    const tooltip = scope.querySelector(".tooltip");
    const tooltipVisible = !!(tooltip && !tooltip.hidden && tooltip.getClientRects().length);
    let tooltipInfo = null;
    if (tooltipVisible) {
      const tr = tooltip.getBoundingClientRect();
      const wrap = tooltip.closest(".chartwrap");
      const wr = wrap ? wrap.getBoundingClientRect() : null;
      const tcs = getComputedStyle(tooltip);
      tooltipInfo = {
        fontSize: parseFloat(tcs.fontSize),
        lineHeight: tcs.lineHeight,
        w: Math.round(tr.width * 10) / 10,
        h: Math.round(tr.height * 10) / 10,
        bottomOverflow: wr ? Math.round((tr.bottom - wr.bottom) * 10) / 10 : 0,
        rightOverflow: wr ? Math.round((tr.right - wr.right) * 10) / 10 : 0,
        hasShared: !!tooltip.querySelector(".tt-shared"),
        hasWhy: !!tooltip.querySelector(".tt-why"),
      };
    }

    const TRACK_CLS = new Set([
      "empty", "dlg-tab", "chip", "receipt-h", "asst-head", "health-h", "fact-unpriced-head",
      "wood-alert", "space-blocked-alert", "hist-note", "savings-scenario-banner", "status-pill",
      "asst-btn", "fact-act", "wi-save", "wi-apply", "wi-viewreset", "tile-v", "hl-value",
      "receipt-total", "savings-table", "fact-sub", "fact-basis", "fact-est", "savings-est",
      "savings-scenario-note", "savings-other", "sp-note", "layout-verdict", "tooltip",
      "boost-pill", "boost-act", "pv-beta", "pv-bal-pill", "pv-scroll-hint", "pv-legend",
    ]);

    let htmlTextCount = 0;
    let svgTextCount = 0;

    for (const el of scope.querySelectorAll("*")) {
      const tag = el.tagName.toLowerCase();
      if (tag === "style" || tag === "script" || tag === "defs" || tag === "pattern") continue;
      const rects = el.getClientRects();
      if (!rects.length) continue;
      const cs = getComputedStyle(el);
      if (cs.visibility !== "visible" || cs.display === "none") continue;

      if (el.closest("svg")) {
        if (tag === "text" || tag === "tspan") {
          const txt = el.textContent.trim();
          if (!txt) continue;
          const svg = el.closest("svg");
          const s = viewScale(svg);
          const rawFs = parseFloat(cs.fontSize);
          const renFs = Math.round(rawFs * s * 100) / 100;
          svgTextCount++;
          const k = `${svg.getAttribute("class") || "chart"}>${tag}${el.classList.length ? "." + [...el.classList].join(".") : ""}`;
          if (renFs < 11.99) {
            svgSub12.push({ k, rawFs, renFs, scale: Math.round(s * 1000) / 1000, txt: txt.slice(0, 30) });
          }
          const op = effectiveOpacity(el);
          const f4 = rgba(cs.fill);
          if (f4.length >= 3) {
            const bg = svgBgOf(el);
            const a = (f4.length === 4 ? f4[3] : 1) * op;
            const fg = f4.slice(0, 3).map((v, i) => v * a + bg[i] * (1 - a));
            const r = ratio(fg, bg);
            const need = renFs >= 24 || (renFs >= 18.66 && parseInt(cs.fontWeight, 10) >= 700) ? 3 : 4.5;
            if (r < need) {
              svgTextLow.push({ k, r: Math.round(r * 100) / 100, need, fg: cs.fill, bg: `rgb(${bg.join(",")})`, op: Math.round(op * 100) / 100, txt: txt.slice(0, 24) });
            }
          }
          fontSizes[`svg:${Math.round(rawFs * 10) / 10}`] = (fontSizes[`svg:${Math.round(rawFs * 10) / 10}`] || 0) + 1;
        }
        continue;
      }

      // Track selected component styles for cross-state token audit
      for (const c of el.classList) {
        if (TRACK_CLS.has(c) && !styleSamples[c]) {
          styleSamples[c] = {
            fs: cs.fontSize, fw: cs.fontWeight, ff: cs.fontFamily, lh: cs.lineHeight,
            fvn: cs.fontVariantNumeric, pad: cs.padding, br: cs.borderRadius,
            color: cs.color, bg: cs.backgroundColor, op: cs.opacity,
          };
        }
      }

      const own = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
      if (!own) continue;
      if (!dlg && el.closest("dialog")) continue;
      htmlTextCount++;
      const fs = parseFloat(cs.fontSize);
      const fw = cs.fontWeight;
      const ff = cs.fontFamily;
      const k = keyOf(el);
      fontSizes[`html:${Math.round(fs * 10) / 10}`] = (fontSizes[`html:${Math.round(fs * 10) / 10}`] || 0) + 1;
      fontWeights[fw] = (fontWeights[fw] || 0) + 1;
      fontFamilies[ff] = (fontFamilies[ff] || 0) + 1;
      if (fs < 11.99) {
        sub12.push({ k, fs, txt: el.textContent.trim().slice(0, 30) });
      }

      const bg = bgOf(el);
      const c4 = rgba(cs.color);
      if (c4.length >= 3) {
        const ca = c4.length === 4 ? c4[3] : 1;
        const op = effectiveOpacity(el);
        const fgNoOp = c4.slice(0, 3).map((v, i) => v * ca + bg[i] * (1 - ca));
        const fgWithOp = c4.slice(0, 3).map((v, i) => v * (ca * op) + bg[i] * (1 - ca * op));
        const rNoOp = ratio(fgNoOp, bg);
        const rWithOp = ratio(fgWithOp, bg);
        const need = fs >= 24 || (fs >= 18.66 && parseInt(fw, 10) >= 700) ? 3 : 4.5;
        if (rWithOp < need) {
          const entry = {
            k, r: Math.round(rWithOp * 100) / 100, rNoOp: Math.round(rNoOp * 100) / 100,
            need, op: Math.round(op * 100) / 100, fg: cs.color, bg: `rgb(${bg.join(",")})`,
            disabled: !!(el.disabled || el.closest("[disabled]")),
            txt: el.textContent.trim().slice(0, 30),
          };
          lowContrast.push(entry);
          if (rNoOp >= need) lowContrastOpacityOnly.push(entry);
        }
      }

      // Check own-box horizontal text overflow (ignoring intentional scroll containers)
      if (cs.overflowX === "visible" && el.scrollWidth > el.clientWidth + 1.5 && el.clientWidth > 0 && cs.display !== "inline") {
        overflows.push({ k, sw: el.scrollWidth, cw: el.clientWidth, txt: el.textContent.trim().slice(0, 30) });
      }
    }

    // Series vs legend dot colours + series contrast against plot panel
    const panel = scope.querySelector("rect.panel");
    const plotBg = panel ? rgba(getComputedStyle(panel).fill).slice(0, 3) : null;
    const chipDots = {};
    for (const chip of scope.querySelectorAll(".chip[data-key]")) {
      const dot = chip.querySelector(".dot");
      if (dot) chipDots[chip.dataset.key] = { bg: getComputedStyle(dot).backgroundColor, op: getComputedStyle(dot).opacity, nodata: chip.classList.contains("nodata"), off: chip.classList.contains("off") };
    }
    for (const el of scope.querySelectorAll(".series[data-key], .actioned-band, .quiet-band")) {
      if (!el.getClientRects().length) continue;
      const cs = getComputedStyle(el);
      const prop = cs.stroke && cs.stroke !== "none" ? "stroke" : "fill";
      const val = cs[prop];
      const key = el.dataset.key || (el.classList.contains("actioned-band") ? "actioned" : `quiet_${el.dataset.action || ""}`);
      let cr = null;
      if (plotBg && plotBg.length >= 3) {
        const fg = rgba(val);
        const a = (fg.length === 4 ? fg[3] : 1) * parseFloat(cs.opacity || "1");
        if (fg.length >= 3) cr = Math.round(ratio(fg.slice(0, 3).map((v, i) => v * a + plotBg[i] * (1 - a)), plotBg) * 100) / 100;
      }
      svgColors.push({ key, prop, val, op: cs.opacity, cr });
    }

    // Headline row alignment (.tiles .tile-v, .hl-stats .hl-value, .pv-kpi .tile-v)
    const rowIssues = [];
    for (const gridSel of [".tiles", ".hl-stats"]) {
      for (const grid of scope.querySelectorAll(gridSel)) {
        const valSel = gridSel === ".tiles" ? ".tile-v" : ".hl-value";
        const items = [...grid.querySelectorAll(valSel)].filter((e) => e.getClientRects().length);
        const rows = new Map();
        for (const el of items) {
          const r = el.getBoundingClientRect();
          const num = el.querySelector(".tile-n") || el;
          const range = document.createRange();
          range.selectNodeContents(num);
          const first = range.getClientRects()[0] || r;
          // Group by card row (parent tile top within 4 px)
          const cellTop = Math.round((el.closest(".tile, .hl-stat") || el).getBoundingClientRect().top / 4) * 4;
          const arr = rows.get(cellTop) || [];
          arr.push({ fs: parseFloat(getComputedStyle(el).fontSize), top: first.top, bottom: first.bottom, lines: range.getClientRects().length, txt: el.textContent.trim().slice(0, 20) });
          rows.set(cellTop, arr);
        }
        for (const [rt, arr] of rows) {
          if (arr.length < 2) continue;
          const fss = arr.map((a) => a.fs);
          const bots = arr.map((a) => a.bottom);
          const tops = arr.map((a) => a.top);
          if (Math.max(...fss) - Math.min(...fss) > 0.5 || Math.max(...tops) - Math.min(...tops) > 0.5 || (arr.every((a) => a.lines === 1) && Math.max(...bots) - Math.min(...bots) > 0.5)) {
            rowIssues.push({ gridSel, rowTop: rt, arr });
          }
        }
      }
    }

    // Check dialog tab alignment/wrapping and empty-state typography
    const dlgScrollOverflow = dlg ? Math.round((dlg.scrollWidth - dlg.clientWidth) * 10) / 10 : 0;

    return {
      state: stateName,
      htmlTextCount,
      svgTextCount,
      tooltipVisible,
      tooltipInfo,
      sub12,
      svgSub12,
      lowContrast,
      lowContrastOpacityOnly,
      svgTextLow,
      fontSizes,
      fontWeights,
      fontFamilies,
      chipDots,
      svgColors,
      rowIssues,
      overflows,
      dlgScrollOverflow,
      styleSamples,
      extra,
    };
  };
}

async function runCell({ browser, lang, vp, themeName, themeCss, darkMode, states, extraOpts = {}, label }) {
  const ctx = await browser.newContext({
    viewport: { width: vp[0], height: vp[1] },
    deviceScaleFactor: 1,
    colorScheme: darkMode ? "dark" : "light",
    reducedMotion: extraOpts.reducedMotion || "no-preference",
  });
  await ctx.clock.setFixedTime(FROZEN);
  const page = await ctx.newPage();
  const consoleErrors = [];
  const pageErrors = [];
  page.on("console", (m) => { if (m.type() === "error") consoleErrors.push(m.text()); });
  page.on("pageerror", (e) => pageErrors.push(e.message));

  if (extraOpts.coarse) {
    const cdp = await ctx.newCDPSession(page);
    await cdp.send("Emulation.setEmulatedMedia", { features: [{ name: "pointer", value: "coarse" }] });
  }
  await page.route("http://hpo.local/", (route) =>
    route.fulfill({ status: 200, contentType: "text/html; charset=utf-8", body: "<!doctype html><html><head></head><body></body></html>" })
  );
  await page.goto("http://hpo.local/");
  await page.evaluate(([css, dark, langVal, coarse]) => {
    window.__dark = dark;
    window.__lang = langVal;
    if (coarse) {
      const orig = window.matchMedia.bind(window);
      window.matchMedia = (q) => q === "(pointer: coarse)"
        ? { matches: true, media: q, onchange: null, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {}, dispatchEvent() { return false; } }
        : orig(q);
    }
    const style = document.createElement("style");
    style.textContent = (css ? `html{${css}} ` : "") +
      `body{margin:0;padding:12px;background:var(--card-background-color,#fff);color:var(--primary-text-color,#212121);font-family:"Liberation Sans",Arial,sans-serif}` +
      `ha-card{display:block;background:var(--card-background-color,transparent);color:var(--primary-text-color,inherit);border-radius:12px}` +
      `heatpump-optimizer-card,heatpump-optimizer-card-editor{display:block;width:100%}`;
    document.head.appendChild(style);
  }, [themeCss, darkMode, lang, !!extraOpts.coarse]);
  await page.addScriptTag({ path: CARD_SRC });
  await page.evaluate(installBrowserDriver, FIX);

  const results = [];
  for (const s of states) {
    const beforeCe = consoleErrors.length;
    const beforePe = pageErrors.length;
    try {
      const r = await page.evaluate((n) => window.__driveState(n), s);
      r.consoleErrors = consoleErrors.slice(beforeCe);
      r.pageErrors = pageErrors.slice(beforePe);
      results.push(r);
    } catch (e) {
      results.push({ state: s, error: e.message, consoleErrors: consoleErrors.slice(beforeCe), pageErrors: pageErrors.slice(beforePe) });
    }
  }
  await ctx.close();
  return { label, lang, vp, themeName, darkMode, results };
}

const t0 = Date.now();
const browser = await launchBrowser();
const cells = [];

try {
  // 1. Full matrix: 50 states x 6 languages x viewports x light/dark
  for (const lang of LANGUAGES) {
    for (const vp of VIEWPORTS) {
      for (const [themeName, themeCss, darkMode] of [["light", THEMES.light, false], ["dark", THEMES.dark, true]]) {
        const res = await runCell({
          browser, lang, vp, themeName, themeCss, darkMode, states: STATES,
          label: `${lang}/${vp[0]}x${vp[1]}/${themeName}`,
        });
        cells.push(res);
      }
    }
  }

  // 2. Theme mismatches + unthemed (no HA CSS variables) + extra error/empty states
  const MISMATCH_STATES = [
    "no_plan", "no_plan_expanded", "plan_inline", "expanded_plan", "shared_steps_hover", "tooltip_hover",
    "draft_dirty_menu_open", "layout_editing_dragged", "picker_open_filtered", "savings_page", "savings_empty",
    "advisor_page", "advisor_empty", "health_page", "setup_single_buffer", "setup_not_published",
    "boost_running", "history_panned", "history_unavailable", "history_pending", "wood_alert",
    "extra_pin_fail", "extra_save_fail", "extra_boost_no_entry", "extra_space_blocked",
    "extra_savings_scenario", "extra_health_full", "extra_assistant_err", "extra_process_owner",
  ];
  for (const [themeName, themeCss, darkMode] of [
    ["dark_vars_darkMode_false", THEMES.dark, false],
    ["light_vars_darkMode_true", THEMES.light, true],
    ["unthemed_light", "", false],
    ["unthemed_dark", "", true],
  ]) {
    cells.push(await runCell({
      browser, lang: "en", vp: [1280, 800], themeName, themeCss, darkMode,
      states: MISMATCH_STATES, label: `mismatch/${themeName}/1280x800`,
    }));
    cells.push(await runCell({
      browser, lang: "de", vp: [375, 812], themeName, themeCss, darkMode,
      states: ["tooltip_hover", "shared_steps_hover", "savings_page", "advisor_page", "health_page", "extra_savings_scenario", "extra_assistant_err", "extra_health_full"],
      label: `mismatch/${themeName}/375x812/de`,
    }));
  }

  // 3. Dedicated coarse_pointer (CDP + matchMedia) and reduced_motion (browser media) + wide 1920x1080
  for (const [themeName, themeCss, darkMode] of [["light", THEMES.light, false], ["dark", THEMES.dark, true]]) {
    cells.push(await runCell({
      browser, lang: "en", vp: [375, 812], themeName, themeCss, darkMode,
      states: ["coarse_pointer", "reduced_motion", "savings_page", "setup_single_buffer", "extra_process_owner"],
      extraOpts: { coarse: true, reducedMotion: "reduce" },
      label: `media/coarse_reduced/${themeName}/375x812`,
    }));
    cells.push(await runCell({
      browser, lang: "en", vp: [1920, 1080], themeName, themeCss, darkMode,
      states: ["expanded_plan", "savings_page", "advisor_page", "health_page", "setup_single_buffer", "extra_savings_scenario", "extra_assistant_err", "extra_health_full", "extra_process_owner"],
      label: `wide/${themeName}/1920x1080`,
    }));
  }

  // 4. Extra states across all 6 languages at 375x812 & 1280x800 light/dark
  const EXTRA_ONLY = [
    "extra_pin_fail", "extra_save_fail", "extra_boost_no_entry", "extra_space_blocked",
    "extra_savings_scenario", "extra_health_full", "extra_assistant_err", "extra_process_owner",
  ];
  for (const lang of LANGUAGES) {
    for (const [themeName, themeCss, darkMode] of [["light", THEMES.light, false], ["dark", THEMES.dark, true]]) {
      cells.push(await runCell({
        browser, lang, vp: [375, 812], themeName, themeCss, darkMode,
        states: EXTRA_ONLY, label: `extra/${lang}/375x812/${themeName}`,
      }));
    }
  }
} finally {
  await browser.close();
}

// Aggregate unique phenomena
const agg = {
  stateLangPairs: new Set(),
  stateErrors: [],
  consoleErrors: [],
  pageErrors: [],
  sub12Html: new Map(),
  sub12Svg: new Map(),
  lowContrastHtml: new Map(),
  lowContrastOpacityOnly: new Map(),
  lowContrastSvg: new Map(),
  lowSeriesContrast: new Map(),
  seriesByTheme: { light: {}, dark: {} },
  chipVsSeriesMismatch: [],
  rowIssues: [],
  overflows: new Map(),
  tooltipStats: [],
  componentStyles: {},
  offScaleFonts: new Map(),
  fontWeights: {},
  fontFamilies: {},
  dlgScrollOverflows: [],
};

const KNOWN_D4_S3_03 = (k) => k.includes(".tooltip") || k.includes(".sp-note") || k.includes(".layout-verdict");

for (const cell of cells) {
  const isMain = !cell.label.startsWith("mismatch/") && !cell.label.startsWith("media/") && !cell.label.startsWith("wide/") && !cell.label.startsWith("extra/");
  for (const r of cell.results) {
    if (isMain && STATES.includes(r.state)) agg.stateLangPairs.add(`${r.state}@${cell.lang}`);
    if (r.error) { agg.stateErrors.push({ cell: cell.label, state: r.state, error: r.error }); continue; }
    if (r.consoleErrors?.length) agg.consoleErrors.push({ cell: cell.label, state: r.state, msgs: r.consoleErrors });
    if (r.pageErrors?.length) agg.pageErrors.push({ cell: cell.label, state: r.state, msgs: r.pageErrors });
    if (r.tooltipVisible && (r.state === "tooltip_hover" || r.state === "shared_steps_hover")) {
      agg.tooltipStats.push({ cell: cell.label, state: r.state, ...r.tooltipInfo });
    }
    for (const x of r.sub12 || []) {
      const mKey = `${x.k}|${x.fs}`;
      if (!agg.sub12Html.has(mKey)) agg.sub12Html.set(mKey, { ...x, cell: cell.label, state: r.state, known03: KNOWN_D4_S3_03(x.k), count: 0 });
      agg.sub12Html.get(mKey).count++;
    }
    for (const x of r.svgSub12 || []) {
      const mKey = `${x.k}|${x.rawFs}|${Math.round(x.renFs)}`;
      if (!agg.sub12Svg.has(mKey)) agg.sub12Svg.set(mKey, { ...x, cell: cell.label, state: r.state, count: 0 });
      agg.sub12Svg.get(mKey).count++;
    }
    for (const x of r.lowContrast || []) {
      const mKey = `${cell.themeName}|${x.k}|${x.disabled ? "dis" : "act"}`;
      if (!agg.lowContrastHtml.has(mKey) || x.r < agg.lowContrastHtml.get(mKey).r) {
        agg.lowContrastHtml.set(mKey, { theme: cell.themeName, cell: cell.label, state: r.state, ...x });
      }
    }
    for (const x of r.lowContrastOpacityOnly || []) {
      const mKey = `${cell.themeName}|${x.k}|${x.disabled ? "dis" : "act"}`;
      if (!agg.lowContrastOpacityOnly.has(mKey) || x.r < agg.lowContrastOpacityOnly.get(mKey).r) {
        agg.lowContrastOpacityOnly.set(mKey, { theme: cell.themeName, cell: cell.label, state: r.state, ...x });
      }
    }
    for (const x of r.svgTextLow || []) {
      const mKey = `${cell.themeName}|${x.k}`;
      if (!agg.lowContrastSvg.has(mKey) || x.r < agg.lowContrastSvg.get(mKey).r) {
        agg.lowContrastSvg.set(mKey, { theme: cell.themeName, cell: cell.label, state: r.state, ...x });
      }
    }
    for (const s of r.svgColors || []) {
      if (isMain && (cell.themeName === "light" || cell.themeName === "dark")) {
        const bucket = agg.seriesByTheme[cell.themeName];
        bucket[s.key] = bucket[s.key] || new Set();
        bucket[s.key].add(`${s.prop}:${s.val}@${s.op}`);
      }
      if (s.cr !== null && s.cr < 3) {
        const mKey = `${cell.themeName}|${s.key}|${s.prop}`;
        if (!agg.lowSeriesContrast.has(mKey) || s.cr < agg.lowSeriesContrast.get(mKey).cr) {
          agg.lowSeriesContrast.set(mKey, { theme: cell.themeName, cell: cell.label, state: r.state, ...s });
        }
      }
      const chip = r.chipDots && r.chipDots[s.key];
      if (chip && !chip.nodata && !chip.off && s.val && chip.bg && s.val !== chip.bg && isMain) {
        if (!agg.chipVsSeriesMismatch.some((m) => m.theme === cell.themeName && m.key === s.key && m.svg === s.val && m.chip === chip.bg)) {
          agg.chipVsSeriesMismatch.push({ theme: cell.themeName, cell: cell.label, state: r.state, key: s.key, svg: s.val, chip: chip.bg });
        }
      }
    }
    for (const ri of r.rowIssues || []) {
      if (agg.rowIssues.length < 40) agg.rowIssues.push({ cell: cell.label, state: r.state, ...ri });
    }
    for (const ov of r.overflows || []) {
      const mKey = `${ov.k}|${cell.vp[0]}`;
      if (!agg.overflows.has(mKey)) agg.overflows.set(mKey, { cell: cell.label, state: r.state, ...ov });
    }
    if (r.dlgScrollOverflow > 0.5 && agg.dlgScrollOverflows.length < 40) {
      agg.dlgScrollOverflows.push({ cell: cell.label, state: r.state, overflow: r.dlgScrollOverflow });
    }
    for (const [k, v] of Object.entries(r.fontSizes || {})) {
      if (k.startsWith("html:") && !["12", "13", "14", "15", "18", "28"].includes(k.slice(5))) {
        agg.offScaleFonts.set(`${k}|${cell.label}|${r.state}`, (agg.offScaleFonts.get(`${k}|${cell.label}|${r.state}`) || 0) + v);
      }
    }
    for (const [k, v] of Object.entries(r.fontWeights || {})) agg.fontWeights[k] = (agg.fontWeights[k] || 0) + v;
    for (const [k, v] of Object.entries(r.fontFamilies || {})) agg.fontFamilies[k] = (agg.fontFamilies[k] || 0) + v;
    if (cell.label.startsWith("en/1280x800/light") || cell.label.startsWith("extra/en/375x812/light")) {
      for (const [cls, st] of Object.entries(r.styleSamples || {})) {
        agg.componentStyles[cls] = agg.componentStyles[cls] || {};
        const sig = `${st.fs}|${st.fw}|${st.pad}|${st.br}|${st.op}`;
        agg.componentStyles[cls][sig] = (agg.componentStyles[cls][sig] || 0) + 1;
      }
    }
  }
}

const summary = {
  baseline_sha: "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894",
  states_count: STATES.length,
  languages: LANGUAGES,
  viewports: VIEWPORTS,
  universe_size: STATES.length * LANGUAGES.length,
  examined_state_lang_pairs: agg.stateLangPairs.size,
  total_cell_renders: cells.reduce((n, c) => n + c.results.length, 0),
  wall_s: Math.round((Date.now() - t0) / 100) / 10,
  stateErrors: agg.stateErrors,
  consoleErrors: agg.consoleErrors,
  pageErrors: agg.pageErrors,
  tooltip_375_de: agg.tooltipStats.filter((t) => t.cell.startsWith("de/375x812/")),
  tooltip_overflows: agg.tooltipStats.filter((t) => t.bottomOverflow > 0.5 || t.rightOverflow > 0.5),
  sub12Html: [...agg.sub12Html.values()],
  sub12Svg: [...agg.sub12Svg.values()],
  lowContrastHtml: [...agg.lowContrastHtml.values()],
  lowContrastOpacityOnly: [...agg.lowContrastOpacityOnly.values()],
  lowContrastSvg: [...agg.lowContrastSvg.values()],
  lowSeriesContrast: [...agg.lowSeriesContrast.values()],
  seriesByTheme: {
    light: Object.fromEntries(Object.entries(agg.seriesByTheme.light).map(([k, v]) => [k, [...v]])),
    dark: Object.fromEntries(Object.entries(agg.seriesByTheme.dark).map(([k, v]) => [k, [...v]])),
  },
  chipVsSeriesMismatch: agg.chipVsSeriesMismatch,
  rowIssues: agg.rowIssues,
  overflows: [...agg.overflows.values()],
  dlgScrollOverflows: agg.dlgScrollOverflows,
  offScaleFontsSample: [...agg.offScaleFonts.entries()].slice(0, 80),
  fontWeights: agg.fontWeights,
  fontFamilies: agg.fontFamilies,
  componentStyles: agg.componentStyles,
};

writeFileSync(outPath, JSON.stringify(summary, null, 2));
console.log(`RESULT universe_state_lang=${summary.universe_size} count`);
console.log(`RESULT examined_state_lang=${summary.examined_state_lang_pairs} count`);
console.log(`RESULT total_renders=${summary.total_cell_renders} count`);
console.log(`RESULT state_errors=${summary.stateErrors.length} count`);
console.log(`RESULT console_errors=${summary.consoleErrors.length} count`);
console.log(`RESULT page_errors=${summary.pageErrors.length} count`);
console.log(`RESULT tooltip_375_de_rendered=${summary.tooltip_375_de.length} count`);
console.log(`RESULT sub12_html_distinct=${summary.sub12Html.length} count`);
console.log(`RESULT sub12_svg_distinct=${summary.sub12Svg.length} count`);
console.log(`RESULT low_contrast_html_distinct=${summary.lowContrastHtml.length} count`);
console.log(`RESULT low_contrast_opacity_only=${summary.lowContrastOpacityOnly.length} count`);
console.log(`RESULT low_contrast_svg_distinct=${summary.lowContrastSvg.length} count`);
console.log(`RESULT low_series_contrast_distinct=${summary.lowSeriesContrast.length} count`);
console.log(`RESULT chip_vs_series_mismatch=${summary.chipVsSeriesMismatch.length} count`);
console.log(`RESULT row_issues=${summary.rowIssues.length} count`);
console.log(`RESULT overflows_distinct=${summary.overflows.length} count`);
console.log(`RESULT dlg_scroll_overflows=${summary.dlgScrollOverflows.length} count`);
console.log(`RESULT wall_s=${summary.wall_s} s`);
console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)} load`);
console.log(`RESULT thread_factor=1.00 ratio`);
let swapins = 0;
try { const m = readFileSync("/proc/vmstat", "utf8").match(/^pswpin\s+(\d+)/m); if (m) swapins = Number(m[1]); } catch {}
console.log(`RESULT swapins=${swapins} count`);
console.log(`wrote ${outPath}`);
