// D4.M1 full-matrix browser sweep across every card_drift.mjs state x language.
// Metric: counts of P1 overlap/overflow, P2 WCAG 2.2 AA contrast (text + SVG + chart marks),
//         P4 console/page errors, F1 hit targets (<24 px fine / <44 px coarse),
//         F2 keyboard tab order / missing focus ring / dialog escape, hover layout shift,
//         reduced-motion running animations, and rendered i18n token leakage across
//         viewports 375x812, 768x1024, 1280x800, themes light/dark, modes fine/coarse/reduced.
// Command: PLAYWRIGHT_BROWSERS_PATH=<pw-browsers> NODE_PATH=<pwlane/node_modules> node dev/audit/rounds/round13/D4/s1-twin/d4_m1_sweep.mjs
// Expected: reports measured counts per defect class across 49 renderable states x 6 languages (294 cells)
//           plus logs editor_schema x 6 languages as needing a real HA frontend (<ha-form>). Tolerance: exact for counts.
// Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
// Machine: Linux x86_64, 4 vCPU, 15 GiB RAM, Chromium headless shell (Playwright 1.66.1)

import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(SCRIPT_DIR, "../../../../../..");
const CARD_SRC = path.join(REPO, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js");
const RIG_PATH = path.join(REPO, "tests/card_rig.mjs");

const rig = await import(RIG_PATH);
const {
  DEFAULT_SPACE, DEFAULT_DHW, HOUR, EDITOR_TAG,
  planStates, setupSensorStates, qaTopologies, layoutCatalogTopo,
  realisticHistory, withActuals,
} = rig;

// CLI parsing
const argv = process.argv.slice(2);
const argVal = (name, dflt) => {
  const i = argv.indexOf(name);
  return i >= 0 && argv[i + 1] ? argv[i + 1] : dflt;
};
const hasFlag = (name) => argv.includes(name);

const LANGS = argVal("--langs", "da,de,en,fi,nb,sv").split(",").filter(Boolean);
const VIEWPORTS = argVal("--viewports", "375x812,768x1024,1280x800")
  .split(",")
  .map((s) => s.split("x").map(Number));
const THEMES_LIST = argVal("--themes", "light,dark").split(",").filter(Boolean);
const MODES_LIST = argVal("--modes", "fine,coarse,reduced").split(",").filter(Boolean);
const FILTER_STATES = argVal("--states", "").split(",").filter(Boolean);
const OUT_JSON = argVal("--out", path.join(process.env.TMPDIR || os.tmpdir(), "d4_m1_sweep.json"));
const SCREENSHOT_DIR = argVal("--screenshots", "");
const SKIP_TAB = hasFlag("--skip-tab");
const SKIP_HOVER = hasFlag("--skip-hover");
const EXECUTABLE = argVal("--executable", "");
const CONCURRENCY = Math.max(1, Number(argVal("--concurrency", "1")));

// Thread/load/swap metadata
function readLoad1() {
  try {
    return Number(readFileSync("/proc/loadavg", "utf8").trim().split(/\s+/)[0]);
  } catch {
    return -1;
  }
}
function readSwapins() {
  try {
    const m = readFileSync("/proc/vmstat", "utf8").match(/^pswpin\s+(\d+)/m);
    return m ? Number(m[1]) : 0;
  } catch {
    return -1;
  }
}

// Resolve plan payload (generating into a temp root if absent)
let tempRoot = null;
const testsDir = path.join(REPO, "tests");
const defaultPlan = path.join(
  "/tmp",
  `plandata-${createHash("sha256").update(testsDir).digest("hex").slice(0, 12)}.json`
);
let planPath = process.env.HPO_PLANDATA || defaultPlan;
if (!existsSync(planPath)) {
  tempRoot = mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), "hpo-d4-m1-"));
  planPath = path.join(tempRoot, "plandata.json");
  const env = {
    ...process.env,
    PYTHONPATH: path.join(REPO, "tests/hastub"),
    HPO_PLANDATA: planPath,
    OMP_NUM_THREADS: "1",
    OPENBLAS_NUM_THREADS: "1",
    MKL_NUM_THREADS: "1",
    NUMEXPR_NUM_THREADS: "1",
    VECLIB_MAXIMUM_THREADS: "1",
  };
  execFileSync(process.env.PYTHON || "python3", [path.join(REPO, "tests/plan_view.py")], {
    cwd: REPO,
    env,
    stdio: "inherit",
  });
}
const plan = JSON.parse(readFileSync(planPath, "utf8"));
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;

// Enumerate states from card_drift.mjs --list
const DRIFT_STATES = execFileSync("node", [path.join(REPO, "tests/card_drift.mjs"), "--list"], {
  cwd: REPO,
  encoding: "utf8",
})
  .trim()
  .split("\n")
  .filter(Boolean);

// Build HA default theme variables matching tests/card_browser.mjs
const THEMES = {
  light: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;--secondary-text-color:#727272;
    --text-primary-color:#ffffff;--disabled-text-color:#bdbdbd;--primary-background-color:#fafafa;--secondary-background-color:#e5e5e5;
    --card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
  dark: `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#e1e1e1;--secondary-text-color:#9b9b9b;
    --text-primary-color:#ffffff;--disabled-text-color:#6f6f6f;--primary-background-color:#111111;--secondary-background-color:#282828;
    --card-background-color:#1c1c1c;--divider-color:rgba(225,225,225,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`,
};

// State builders mirroring tests/card_drift.mjs exactly
const woodFuelStates = (fuel) => {
  const st = planStates(plan);
  st[DEFAULT_SPACE].attributes.wood_fuel = fuel;
  return st;
};
const awayPlanStates = ({ sw = false, returnIso = null, resolved = false } = {}) => {
  const st = planStates(plan);
  st["switch.heat_pump_optimizer_away"] = { state: sw ? "on" : "off", attributes: {} };
  st["datetime.heat_pump_optimizer_away_return"] = { state: returnIso || "unknown", attributes: {} };
  st["binary_sensor.heat_pump_optimizer_away_mode"] = {
    state: resolved ? "on" : "off",
    attributes: { source: resolved && !sw ? "person.alice" : "none" },
  };
  return st;
};
const statStates = () => ({
  "sensor.heat_pump_optimizer_predicted_savings": { state: "12.34", attributes: { unit_of_measurement: "SEK" } },
  "sensor.heat_pump_optimizer_savings_percentage": { state: "8.2", attributes: {} },
  "sensor.heat_pump_optimizer_optimization_score": { state: "82", attributes: { envelope: 90, machine: 75 } },
  "sensor.heat_pump_optimizer_plan_narrative": {
    state: "cheap_price",
    attributes: { lines: ["Most heating is placed in the cheapest hours."], language: "en" },
  },
});
const scheduleStates = () => {
  const st = planStates(plan);
  st[DEFAULT_SPACE].attributes.day_start_hour = 7;
  st[DEFAULT_SPACE].attributes.day_end_hour = 22;
  st[DEFAULT_DHW].attributes.dhw_windows = "06:00-08:30, 17:00-22:00";
  return st;
};
const sharedStepStates = () => {
  const st = planStates(plan);
  const sp = st[DEFAULT_SPACE].attributes.forecast;
  const heating = new Set(sp.filter((p) => Number(p.space_power) > 0.05).map((p) => p.t));
  st[DEFAULT_DHW].attributes.forecast = st[DEFAULT_DHW].attributes.forecast.map((p) =>
    heating.has(p.t) ? { ...p, dhw_power: 1.5 } : p
  );
  return st;
};
const setupStates = (topo, extra) => {
  const st = { ...planStates(plan), ...setupSensorStates(), ...(extra || {}) };
  st[DEFAULT_SPACE].attributes.setup_topology = topo;
  return st;
};
const bigStates = () => {
  const st = {};
  for (let i = 0; i < 400; i++) {
    st[`sensor.zz_probe_${String(i).padStart(3, "0")}`] = {
      state: "20.0",
      attributes: { unit_of_measurement: "°C", friendly_name: `Probe ${String(i).padStart(3, "0")}` },
    };
  }
  st["sensor.example"] = { state: "71.2", attributes: { unit_of_measurement: "°C", friendly_name: "Example sensor" } };
  st["sensor.example_2"] = { state: "48.9", attributes: { unit_of_measurement: "°C", friendly_name: "Example sensor" } };
  return st;
};
const boostPlanStates = ({ space = "off", dhw = "off", hours = 4 } = {}) => {
  const st = planStates(plan);
  const sw = (mode) => {
    if (mode === "off") return { state: "off", attributes: {} };
    const start = FROZEN - (mode === "ended" ? hours * HOUR + 60000 : HOUR);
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
  st["switch.heat_pump_optimizer_optimizer_active"] = { state: "on", attributes: { mode: "auto" } };
  return st;
};

function makeStateSpec(name) {
  switch (name) {
    case "no_plan": return { states: {}, config: {}, steps: [] };
    case "no_plan_expanded": return { states: {}, config: {}, steps: [["open"]] };
    case "plan_inline": return { states: planStates(plan), config: {}, steps: [] };
    case "plan_inline_sv": return { states: planStates(plan), config: {}, forceLang: "sv-SE", steps: [] };
    case "plan_short_window": return { states: planStates(plan), config: { hours: 6 }, steps: [] };
    case "custom_title_currency": return { states: planStates(plan), config: { title: "Värme", currency: "EUR", hours: 48 }, steps: [] };
    case "hidden_series": return { states: planStates(plan), config: { series: { outdoor: false, solar: false } }, steps: [["hidePriceAndClose"]] };
    case "score_open": return { states: { ...planStates(plan), ...statStates() }, config: {}, steps: [["clickScore"]] };
    case "expanded_plan": return { states: planStates(plan), config: {}, steps: [["open"]] };
    case "what_if_off": return { states: planStates(plan), config: { what_if: false }, steps: [["open"]] };
    case "expanded_zoomed": return { states: planStates(plan), config: {}, steps: [["open"], ["zoom", 0.25]] };
    case "draft_dirty_menu_open": return { states: planStates(plan), config: { what_if: true }, steps: [["open"], ["dragDhw"], ["openSlotMenu"]] };
    case "draft_mid_drag": return { states: planStates(plan), config: { what_if: true }, steps: [["open"], ["dragDhwMid"]] };
    case "whatif_edited": return { states: scheduleStates(), config: { what_if: true }, mockService: true, steps: [["open"], ["whatifEdit"]] };
    case "whatif_weekly": {
      const st = planStates(plan);
      st[DEFAULT_DHW].attributes.dhw_windows = "06:00-08:30";
      st[DEFAULT_DHW].attributes.dhw_windows_spec = "weekdays 06:00-08:30, weekend 08:00-09:30";
      return { states: st, config: { what_if: true }, steps: [["open"]] };
    }
    case "override_active": {
      const st = planStates(plan);
      const info = {
        active: true, expires_at: new Date(FROZEN + 5 * HOUR).toISOString(),
        space_slots: [], dhw_slots: [], released_space: [], released_dhw: [],
      };
      st[DEFAULT_SPACE].attributes.manual_override = info;
      st[DEFAULT_DHW].attributes.manual_override = info;
      return { states: st, config: { what_if: true }, steps: [["open"]] };
    }
    case "shared_steps": return { states: sharedStepStates(), config: {}, steps: [["open"]] };
    case "shared_steps_hover": return { states: sharedStepStates(), config: {}, steps: [["open"], ["hoverShared"]] };
    case "tooltip_hover": return { states: planStates(plan), config: {}, steps: [["open"], ["hoverAt", 5]] };
    case "coarse_pointer": return { states: planStates(plan), config: {}, forceCoarse: true, steps: [["open"]] };
    case "reduced_motion": return { states: planStates(plan), config: {}, forceReduced: true, steps: [] };
    case "setup_single_buffer": return { states: setupStates(qaTopologies().base), config: {}, steps: [["open"], ["page", "setup"]] };
    case "setup_two_tank": return { states: setupStates(qaTopologies().twoTank), config: {}, steps: [["open"], ["page", "setup"]] };
    case "setup_coil": return { states: setupStates(qaTopologies().coil), config: {}, steps: [["open"], ["page", "setup"]] };
    case "advisor_page": {
      const st = setupStates(qaTopologies().base);
      st[DEFAULT_SPACE].attributes.sensor_advisor = {
        basis: "history",
        candidates: [
          { key: "buffer_tank_temp_entity", label: "Buffer tank temperature", spread_c: 4.13, parameters: ["buffer_cooling_rate"], priced: true },
          { key: "lower_floor_temp_entity", label: "Lower floor temperature", spread_c: 2.87, parameters: ["lower_floor_loss_ratio"], priced: true },
          { key: "dhw_temp_entity", label: "Hot water temperature", priced: false, reason: "no_clamped_parameter" },
          { key: "outdoor_temp_entity", label: "Outdoor temperature", priced: false, reason: "weather_backed" },
        ],
      };
      return { states: st, config: {}, steps: [["open"], ["page", "advisor"]] };
    }
    case "savings_page": {
      const st = planStates(plan);
      st["sensor.heat_pump_optimizer_monthly_savings"] = {
        state: "100.00",
        attributes: {
          unit_of_measurement: "SEK",
          savings_months: [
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
        },
      };
      return { states: st, config: {}, steps: [["open"], ["page", "savings"]] };
    }
    case "savings_empty": return { states: planStates(plan), config: {}, steps: [["open"], ["page", "savings"]] };
    case "health_page": return { states: setupStates(qaTopologies().base), config: {}, steps: [["open"], ["page", "health"]] };
    case "setup_not_published": return { states: planStates(plan), config: {}, steps: [["open"], ["page", "setup"]] };
    case "advisor_empty": {
      const st = setupStates(qaTopologies().base);
      st[DEFAULT_SPACE].attributes.sensor_advisor = { basis: "history", candidates: [] };
      return { states: st, config: {}, steps: [["open"], ["page", "advisor"]] };
    }
    case "layout_editing_dragged": return { states: setupStates(layoutCatalogTopo()), config: {}, steps: [["open"], ["page", "setup"], ["layoutEditDrag"]] };
    case "layout_editing_tidy": return { states: setupStates(layoutCatalogTopo()), config: {}, steps: [["open"], ["page", "setup"], ["layoutEditDrag"], ["layoutTidy"]] };
    case "picker_open_filtered": return { states: setupStates(qaTopologies().base, bigStates()), config: {}, steps: [["open"], ["page", "setup"], ["openPickerFiltered"]] };
    case "wood_alert": return { states: woodFuelStates({ cheaper: true, show_whatif: true, ready: true, slots: [] }), config: {}, steps: [] };
    case "wood_lane": {
      const t0 = plan.space_plan.forecast[0].t;
      const t1 = plan.space_plan.forecast[Math.min(4, plan.space_plan.forecast.length - 1)].t;
      return { states: woodFuelStates({ cheaper: false, show_whatif: true, ready: true, slots: [{ start: t0, end: t1, source: "detected" }] }), config: {}, steps: [] };
    }
    case "wood_whatif": return { states: woodFuelStates({ cheaper: false, show_whatif: true, ready: true, slots: [] }), config: { what_if: true }, steps: [["open"]] };
    case "away_toggle": return { states: awayPlanStates(), config: {}, steps: [["open"]] };
    case "away_return": return { states: awayPlanStates({ sw: true }), config: {}, steps: [["open"]] };
    case "away_status": return { states: awayPlanStates({ resolved: true }), config: {}, steps: [["open"]] };
    case "boost_off": return { states: boostPlanStates(), config: {}, steps: [] };
    case "boost_running": return { states: boostPlanStates({ space: "on" }), config: {}, steps: [] };
    case "boost_expiring": return { states: boostPlanStates({ dhw: "ended", hours: 2 }), config: {}, steps: [] };
    case "boost_no_dhw": return { states: boostPlanStates({ dhw: null }), config: {}, steps: [] };
    case "boost_running_sv": return { states: boostPlanStates({ space: "on", dhw: "on" }), config: {}, forceLang: "sv-SE", steps: [] };
    case "history_panned": return { states: withActuals(planStates(plan)), config: {}, history: realisticHistory(FROZEN), steps: [["open"], ["pan", -10]] };
    case "history_deep_panned": return { states: withActuals(planStates(plan)), config: {}, history: realisticHistory(FROZEN), steps: [["open"], ["pan", -40]] };
    case "history_no_power": return { states: withActuals(planStates(plan)), config: {}, history: realisticHistory(FROZEN, { power: false }), steps: [["open"], ["pan", -20]] };
    case "history_unavailable": return { states: withActuals(planStates(plan)), config: {}, history: {}, steps: [["open"], ["pan", -10]] };
    case "history_pending": return { states: withActuals(planStates(plan)), config: {}, historyPending: true, steps: [["open"], ["pan", -10]] };
    default: return null;
  }
}

// Read STRINGS.en keys once for raw-key leakage checks
const cardText = readFileSync(CARD_SRC, "utf8");
const stringsMatch = cardText.match(/const STRINGS = (\{[\s\S]*?\n\});/);
const STRINGS_KEYS = stringsMatch ? Object.keys(Function("return " + stringsMatch[1])().en) : [];
const KNOWN_KEY_SET = STRINGS_KEYS.filter((k) => k.includes(".") && k.length >= 8);

// Browser-side measurement script injected into the page
const IN_PAGE_LIB = () => {
  window.__d4Measure = function (opts) {
    const { mode, lang, knownKeys } = opts;
    const coarse = mode === "coarse";
    const reduced = mode === "reduced";
    const minHit = coarse ? 43.5 : 23.5;

    const rgba = (s) => {
      if (!s || s === "transparent" || s === "none") return [0, 0, 0, 0];
      const m = s.match(/rgba?\(([^)]+)\)/);
      if (!m) return [0, 0, 0, 0];
      const parts = m[1].replace(/\//g, " ").trim().split(/[\s,]+/).map(Number);
      if (parts.length < 3 || parts.some((x) => !Number.isFinite(x))) return [0, 0, 0, 0];
      return [parts[0], parts[1], parts[2], parts.length >= 4 ? parts[3] : 1];
    };
    const compositeOver = (fg, bg) => {
      const a = fg[3] ?? 1;
      return [
        fg[0] * a + bg[0] * (1 - a),
        fg[1] * a + bg[1] * (1 - a),
        fg[2] * a + bg[2] * (1 - a),
        1,
      ];
    };
    const lum = ([r, g, b]) =>
      [r, g, b]
        .map((v) => {
          v /= 255;
          return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
        })
        .reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
    const ratio = (fg, bg) => {
      const [l1, l2] = [lum(fg), lum(bg)].sort((a, b) => b - a);
      return (l1 + 0.05) / (l2 + 0.05);
    };
    const parentOf = (el) => el.parentElement || (el.getRootNode && el.getRootNode().host) || null;
    const bgOf = (el) => {
      const layers = [];
      for (let e = el; e; e = parentOf(e)) {
        if (e.nodeType !== 1) continue;
        const c = rgba(getComputedStyle(e).backgroundColor);
        if (c[3] > 0.001) {
          layers.push(c);
          if (c[3] >= 0.999) break;
        }
      }
      let bg = [255, 255, 255, 1];
      for (let i = layers.length - 1; i >= 0; i--) {
        bg = compositeOver(layers[i], bg);
      }
      return bg;
    };
    const effOpacity = (el, stopAt) => {
      let op = 1;
      for (let e = el; e; e = parentOf(e)) {
        if (e.nodeType !== 1) continue;
        const v = parseFloat(getComputedStyle(e).opacity);
        if (Number.isFinite(v)) op *= v;
        if (e === stopAt) break;
      }
      return op;
    };
    const isSrOnly = (el, r) => {
      const cs = getComputedStyle(el);
      return (
        r.width <= 2 && r.height <= 2 &&
        (cs.overflow === "hidden" || cs.overflow === "clip" || cs.clipPath !== "none")
      );
    };
    const isHidden = (el, scope) => {
      for (let e = el; e; e = parentOf(e)) {
        if (e.nodeType !== 1) continue;
        const cs = getComputedStyle(e);
        if (cs.display === "none" || cs.visibility === "hidden" || cs.visibility === "collapse") return true;
        if (parseFloat(cs.opacity) <= 0.01) return true;
        if (e === scope) break;
      }
      return false;
    };
    const clipRectOf = (el, scope) => {
      let top = -1e9, left = -1e9, right = 1e9, bottom = 1e9;
      for (let e = parentOf(el); e; e = parentOf(e)) {
        if (e.nodeType !== 1) continue;
        const cs = getComputedStyle(e);
        if (cs.overflowX !== "visible" || cs.overflowY !== "visible") {
          const r = e.getBoundingClientRect();
          if (r.width > 0 && r.height > 0) {
            if (cs.overflowX !== "visible") {
              left = Math.max(left, r.left);
              right = Math.min(right, r.right);
            }
            if (cs.overflowY !== "visible") {
              top = Math.max(top, r.top);
              bottom = Math.min(bottom, r.bottom);
            }
          }
        }
        if (e === scope) break;
      }
      return { left, top, right, bottom };
    };
    const interRect = (a, b) => {
      const left = Math.max(a.left, b.left);
      const top = Math.max(a.top, b.top);
      const right = Math.min(a.right, b.right);
      const bottom = Math.min(a.bottom, b.bottom);
      if (right - left <= 0.5 || bottom - top <= 0.5) return null;
      return { left, top, right, bottom, w: right - left, h: bottom - top };
    };
    const tagOf = (el) => {
      const cls = el.classList && el.classList.length ? "." + [...el.classList].slice(0, 3).join(".") : "";
      const dk = el.dataset && el.dataset.key ? `[data-key=${el.dataset.key}]` : "";
      const dp = el.dataset && el.dataset.page ? `[data-page=${el.dataset.page}]` : "";
      return `${el.tagName.toLowerCase()}${cls}${dk}${dp}`;
    };
    const isDisabled = (el) => {
      for (let e = el; e; e = parentOf(e)) {
        if (e.nodeType !== 1) continue;
        if (e.disabled || e.getAttribute("aria-disabled") === "true") return true;
        if (e.tagName === "DIALOG" || e.tagName === "HA-CARD") break;
      }
      return false;
    };
    const isFloatingPopup = (el) => !!el.closest(".tooltip, .slot-menu, .sp-list, .picker, .sp-pop");

    const card = document.querySelector("heatpump-optimizer-card");
    const root = card.shadowRoot;
    const dlg = root.querySelector("dialog[open]");
    const scope = dlg || root.querySelector("ha-card") || root;
    const scopeRect = scope.getBoundingClientRect ? scope.getBoundingClientRect() : {
      left: 0, top: 0, right: window.innerWidth, bottom: window.innerHeight,
      width: window.innerWidth, height: window.innerHeight,
    };

    const issues = {
      overlap: [],
      overflow: [],
      ellipsis: [],
      contrast: [],
      disabledContrast: [],
      svgContrast: [],
      chartContrast: [],
      hitTarget: [],
      motion: [],
      i18n: [],
      docOverflow: 0,
      scopeOverflow: 0,
      ttOverflow: [],
    };

    // Document and scope horizontal overflow
    const docOv = document.documentElement.scrollWidth - document.documentElement.clientWidth;
    if (docOv > 0.5) issues.docOverflow = +docOv.toFixed(1);
    if (scope.scrollWidth !== undefined && scope.clientWidth !== undefined) {
      const ov = scope.scrollWidth - scope.clientWidth;
      if (ov > 0.5) issues.scopeOverflow = +ov.toFixed(1);
    }

    // Collect HTML text boxes & SVG text boxes + contrast + overflow
    const textBoxes = [];
    const allEls = [...scope.querySelectorAll("*")];
    if (scope.nodeType === 1) allEls.unshift(scope);

    // Pre-collect SVG background shapes per <svg> for SVG text contrast
    const svgShapesCache = new WeakMap();
    const getSvgBgForText = (txtEl) => {
      const svg = txtEl.closest("svg");
      if (!svg) return { bg: bgOf(txtEl), bgTag: "html" };
      let shapes = svgShapesCache.get(svg);
      if (!shapes) {
        shapes = [];
        for (const s of svg.querySelectorAll("rect, circle, ellipse, path, polygon")) {
          if (isHidden(s, svg)) continue;
          const cs = getComputedStyle(s);
          const fill = rgba(cs.fill);
          const fop = parseFloat(cs.fillOpacity);
          const effFillOp = Number.isFinite(fop) ? fop : 1;
          if (fill[3] * effFillOp <= 0.01) continue;
          const r = s.getBoundingClientRect();
          if (r.width <= 0 || r.height <= 0) continue;
          shapes.push({ el: s, r, fill: [fill[0], fill[1], fill[2], fill[3] * effFillOp], op: effOpacity(s, svg), order: shapes.length });
        }
        svgShapesCache.set(svg, shapes);
      }
      const tr = txtEl.getBoundingClientRect();
      const cx = tr.left + tr.width / 2;
      const cy = tr.top + tr.height / 2;
      let bg = bgOf(svg);
      let bgTag = "card";
      for (const sh of shapes) {
        // Only shapes appearing earlier in document order than txtEl
        if (!(sh.el.compareDocumentPosition(txtEl) & Node.DOCUMENT_POSITION_FOLLOWING)) continue;
        if (cx >= sh.r.left && cx <= sh.r.right && cy >= sh.r.top && cy <= sh.r.bottom) {
          // Skip thin lines / bars for paths unless rect/circle covers most of text box
          if (sh.el.tagName.toLowerCase() === "path") continue;
          if (sh.r.width < Math.min(8, tr.width) || sh.r.height < Math.min(8, tr.height)) continue;
          const eff = [sh.fill[0], sh.fill[1], sh.fill[2], sh.fill[3] * sh.op];
          bg = compositeOver(eff, bg);
          bgTag = tagOf(sh.el);
        }
      }
      return { bg, bgTag };
    };

    const fullTextChunks = [];
    for (const el of allEls) {
      if (isHidden(el, scope)) continue;
      const tag = el.tagName.toLowerCase();
      if (tag === "script" || tag === "style" || tag === "option" || tag === "optgroup") continue;
      const cs = getComputedStyle(el);

      if (tag === "text" && el.namespaceURI === "http://www.w3.org/2000/svg") {
        const txt = (el.textContent || "").trim();
        if (!txt) continue;
        fullTextChunks.push(txt);
        const r = el.getBoundingClientRect();
        if (r.width <= 0.2 || r.height <= 0.2) continue;
        const svg = el.closest("svg");
        const sr = svg ? svg.getBoundingClientRect() : scopeRect;
        const clip = clipRectOf(el, scope);
        const cr = interRect(r, clip);
        if (cr) {
          textBoxes.push({
            kind: "svg",
            el,
            tag: tagOf(el),
            txt: txt.slice(0, 40),
            r: cr,
            popup: isFloatingPopup(el),
            svg,
          });
        }
        // SVG text extending outside its <svg>
        const ovL = sr.left - r.left, ovR = r.right - sr.right, ovT = sr.top - r.top, ovB = r.bottom - sr.bottom;
        const maxOv = Math.max(ovL, ovR, ovT, ovB);
        if (maxOv > 0.5) {
          issues.overflow.push({
            kind: "svg_text_outside_svg",
            el: tagOf(el),
            txt: txt.slice(0, 40),
            px: +maxOv.toFixed(1),
            side: maxOv === ovL ? "left" : maxOv === ovR ? "right" : maxOv === ovT ? "top" : "bottom",
          });
        }
        // SVG text contrast
        const fill = rgba(cs.fill);
        if (fill[3] > 0.01) {
          const op = effOpacity(el, svg || scope);
          const { bg, bgTag } = getSvgBgForText(el);
          const fg = compositeOver([fill[0], fill[1], fill[2], fill[3] * op], bg);
          const fs = parseFloat(cs.fontSize) || 12;
          const fw = parseInt(cs.fontWeight, 10) || 400;
          const thresh = fs >= 24 || (fs >= 18.66 && fw >= 700) ? 3.0 : 4.5;
          const crat = ratio(fg, bg);
          if (crat < thresh) {
            issues.svgContrast.push({
              el: tagOf(el),
              bgTag,
              txt: txt.slice(0, 30),
              ratio: +crat.toFixed(2),
              thresh,
              fs: +fs.toFixed(1),
              fg: `rgb(${fg.slice(0, 3).map(Math.round).join(",")})`,
              bg: `rgb(${bg.slice(0, 3).map(Math.round).join(",")})`,
            });
          }
        }
        continue;
      }

      if (el.closest("svg")) continue;

      // Tooltip bounds check
      if (el.classList.contains("tooltip") || el.classList.contains("slot-menu")) {
        const er = el.getBoundingClientRect();
        if (er.width > 0 && er.height > 0) {
          const parent = el.closest(".chartwrap") || scope;
          const pr = parent.getBoundingClientRect();
          const ovB = er.bottom - pr.bottom;
          const ovR = er.right - pr.right;
          const ovL = pr.left - er.left;
          const ovT = pr.top - er.top;
          const maxOv = Math.max(ovB, ovR, ovL, ovT);
          if (maxOv > 0.5) {
            issues.ttOverflow.push({
              el: tagOf(el),
              parent: tagOf(parent),
              px: +maxOv.toFixed(1),
              side: maxOv === ovB ? "bottom" : maxOv === ovR ? "right" : maxOv === ovL ? "left" : "top",
              txt: (el.textContent || "").trim().slice(0, 60),
            });
          }
        }
      }

      // Check HTML own text nodes
      const ownNodes = [...el.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim());
      if (ownNodes.length) {
        const er = el.getBoundingClientRect();
        if (er.width <= 0.2 || er.height <= 0.2 || isSrOnly(el, er)) continue;
        const ownTxt = ownNodes.map((n) => n.textContent.trim()).join(" ");
        fullTextChunks.push(ownTxt);

        // Line boxes via Range
        const clip = clipRectOf(el, scope);
        let textMaxR = -1e9, textMinL = 1e9, textMaxB = -1e9, textMinT = 1e9;
        for (const tn of ownNodes) {
          const rng = document.createRange();
          rng.selectNodeContents(tn);
          for (const lr of rng.getClientRects()) {
            if (lr.width <= 0.2 || lr.height <= 0.2) continue;
            textMinL = Math.min(textMinL, lr.left);
            textMaxR = Math.max(textMaxR, lr.right);
            textMinT = Math.min(textMinT, lr.top);
            textMaxB = Math.max(textMaxB, lr.bottom);
            const cr = interRect(lr, clip);
            if (cr) {
              textBoxes.push({
                kind: "html",
                el,
                tag: tagOf(el),
                txt: tn.textContent.trim().slice(0, 40),
                r: cr,
                popup: isFloatingPopup(el),
                svg: null,
              });
            }
          }
        }
        // Check clipped / overflowing HTML text
        const ox = cs.overflowX;
        const oy = cs.overflowY;
        const sw = el.scrollWidth, cw = el.clientWidth;
        const sh = el.scrollHeight, ch = el.clientHeight;
        if (cw > 0 && (ox === "hidden" || ox === "clip") && sw > cw + 1.0) {
          const rec = {
            kind: cs.textOverflow === "ellipsis" ? "ellipsis" : "html_x_clip",
            el: tagOf(el),
            txt: ownTxt.slice(0, 40),
            px: +(sw - cw).toFixed(1),
          };
          if (cs.textOverflow === "ellipsis") issues.ellipsis.push(rec);
          else issues.overflow.push(rec);
        } else if (cw > 0 && (ox === "visible") && textMaxR > -1e8) {
          const container = el.closest("button, .chip, .status-pill, .hl-stat, .tile, .tooltip, .slot-menu, dialog, ha-card") || scope;
          const ctr = container.getBoundingClientRect();
          const ovR = textMaxR - ctr.right;
          const ovL = ctr.left - textMinL;
          const maxOv = Math.max(ovR, ovL);
          if (maxOv > 1.0) {
            issues.overflow.push({
              kind: "html_text_outside_box",
              el: tagOf(el),
              box: tagOf(container),
              txt: ownTxt.slice(0, 40),
              px: +maxOv.toFixed(1),
              side: ovR >= ovL ? "right" : "left",
            });
          }
        }
        if (ch > 0 && (oy === "hidden" || oy === "clip") && sh > ch + 1.5 && tag !== "select") {
          issues.overflow.push({
            kind: "html_y_clip",
            el: tagOf(el),
            txt: ownTxt.slice(0, 40),
            px: +(sh - ch).toFixed(1),
          });
        }

        // Contrast (P2)
        const bg = bgOf(el);
        const c4 = rgba(cs.color);
        const op = effOpacity(el, scope);
        const fg = compositeOver([c4[0], c4[1], c4[2], (c4[3] ?? 1) * op], bg);
        const fs = parseFloat(cs.fontSize) || 12;
        const fw = parseInt(cs.fontWeight, 10) || 400;
        const thresh = fs >= 24 || (fs >= 18.66 && fw >= 700) ? 3.0 : 4.5;
        const crat = ratio(fg, bg);
        if (crat < thresh) {
          const rec = {
            el: tagOf(el),
            txt: ownTxt.slice(0, 30),
            ratio: +crat.toFixed(2),
            thresh,
            fs: +fs.toFixed(1),
            fg: `rgb(${fg.slice(0, 3).map(Math.round).join(",")})`,
            bg: `rgb(${bg.slice(0, 3).map(Math.round).join(",")})`,
          };
          if (isDisabled(el)) issues.disabledContrast.push(rec);
          else issues.contrast.push(rec);
        }
      }

      // Check <input> / <textarea> / <select> value/placeholder contrast
      if ((tag === "input" && el.type !== "checkbox" && el.type !== "radio" && el.type !== "range") || tag === "textarea" || tag === "select") {
        const er = el.getBoundingClientRect();
        if (er.width > 2 && er.height > 2) {
          const bg = bgOf(el);
          const c4 = rgba(cs.color);
          const fg = compositeOver([c4[0], c4[1], c4[2], (c4[3] ?? 1) * effOpacity(el, scope)], bg);
          const fs = parseFloat(cs.fontSize) || 12;
          const crat = ratio(fg, bg);
          if (crat < 4.5 && !isDisabled(el)) {
            issues.contrast.push({
              el: tagOf(el),
              txt: `[control:${el.type || tag}]`,
              ratio: +crat.toFixed(2),
              thresh: 4.5,
              fs: +fs.toFixed(1),
              fg: `rgb(${fg.slice(0, 3).map(Math.round).join(",")})`,
              bg: `rgb(${bg.slice(0, 3).map(Math.round).join(",")})`,
            });
          }
        }
      }
    }

    // Pairwise text overlap (P1)
    for (let i = 0; i < textBoxes.length; i++) {
      const a = textBoxes[i];
      for (let j = i + 1; j < textBoxes.length; j++) {
        const b = textBoxes[j];
        if (a.el === b.el) continue;
        if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
        // Skip popup vs underlying non-popup background text (intentional overlay)
        if (a.popup !== b.popup) continue;
        // Same SVG axis/text vs unrelated layer? Still real overlap if >0.5px!
        const ir = interRect(a.r, b.r);
        if (ir) {
          issues.overlap.push({
            a: a.tag,
            aTxt: a.txt,
            b: b.tag,
            bTxt: b.txt,
            w: +ir.w.toFixed(1),
            h: +ir.h.toFixed(1),
          });
          if (issues.overlap.length >= 25) break;
        }
      }
      if (issues.overlap.length >= 25) break;
    }

    // Chart mark contrast (P2 >= 3:1)
    for (const panel of scope.querySelectorAll("rect.panel")) {
      const svg = panel.closest("svg");
      const pr = panel.getBoundingClientRect();
      if (!svg || pr.width <= 0 || pr.height <= 0) continue;
      const pbg = rgba(getComputedStyle(panel).fill);
      const plotBg = pbg[3] > 0.01 ? compositeOver([pbg[0], pbg[1], pbg[2], pbg[3]], bgOf(svg)) : bgOf(svg);
      for (const el of svg.querySelectorAll(".series[data-key], .bar, .lane")) {
        if (isHidden(el, svg)) continue;
        const er = el.getBoundingClientRect();
        if (er.width <= 0.2 && er.height <= 0.2) continue;
        // Only marks intersecting this panel
        if (!interRect(er, pr)) continue;
        const cs = getComputedStyle(el);
        const prop = cs.stroke && cs.stroke !== "none" && parseFloat(cs.strokeWidth) > 0 ? "stroke" : "fill";
        const c4 = rgba(cs[prop]);
        const pop = parseFloat(prop === "stroke" ? cs.strokeOpacity : cs.fillOpacity);
        const effPropOp = Number.isFinite(pop) ? pop : 1;
        if (c4[3] * effPropOp <= 0.01) continue;
        const op = effOpacity(el, svg) * effPropOp;
        // Skip transparent area fills if there's a sibling line/stroke for same key
        if (el.classList.contains("area")) continue;
        const shown = compositeOver([c4[0], c4[1], c4[2], c4[3] * op], plotBg);
        const crat = ratio(shown, plotBg);
        if (crat < 3.0) {
          issues.chartContrast.push({
            el: tagOf(el),
            prop,
            ratio: +crat.toFixed(2),
            op: +op.toFixed(2),
          });
        }
      }
    }

    // Hit targets (F1)
    const hitSel = [
      "button", "a[href]", "input", "select", "textarea", "summary",
      '[role="button"]', '[role="tab"]', '[role="switch"]', '[role="checkbox"]',
      '[role="slider"]', '[role="menuitem"]', '[role="option"]',
      '[tabindex]:not([tabindex="-1"])',
      ".slot-hit", ".layout-pipe", ".setup-svg.editing .setup-pipe", ".setup-hit", ".chip", "[data-fold]", "[data-stat]",
    ].join(",");
    const seenHit = new Set();
    for (const el of scope.querySelectorAll(hitSel)) {
      if (seenHit.has(el)) continue;
      seenHit.add(el);
      if (isHidden(el, scope) || isDisabled(el)) continue;
      const r = el.getBoundingClientRect();
      if (r.width <= 0.2 && r.height <= 0.2) continue;
      if (isSrOnly(el, r)) continue;
      // Ignore hidden file inputs or zero-size labels inside wrappers
      if (el.tagName.toLowerCase() === "input" && el.type === "hidden") continue;
      if (r.width < minHit || r.height < minHit) {
        issues.hitTarget.push({
          el: tagOf(el),
          w: +r.width.toFixed(2),
          h: +r.height.toFixed(2),
          min: coarse ? 44 : 24,
          txt: (el.textContent || el.getAttribute("aria-label") || el.getAttribute("title") || "").trim().slice(0, 30),
        });
      }
    }

    // Reduced-motion check
    if (reduced) {
      const anims = (root.getAnimations ? root.getAnimations({ subtree: true }) : []).filter(
        (a) => a.playState === "running"
      );
      for (const a of anims) {
        issues.motion.push({
          kind: "running_animation",
          name: a.animationName || a.transitionProperty || "unknown",
          target: a.effect && a.effect.target ? tagOf(a.effect.target) : "unknown",
        });
      }
      for (const el of scope.querySelectorAll("*")) {
        if (isHidden(el, scope)) continue;
        const cs = getComputedStyle(el);
        if (cs.animationName && cs.animationName !== "none" && parseFloat(cs.animationDuration) > 0) {
          issues.motion.push({
            kind: "css_animation",
            name: cs.animationName,
            dur: cs.animationDuration,
            target: tagOf(el),
          });
        }
      }
      const svgAnims = scope.querySelectorAll("animate, animateTransform, animateMotion");
      for (const a of svgAnims) {
        issues.motion.push({ kind: "svg_animate", target: tagOf(a.parentElement || a) });
      }
    }

    // Rendered i18n / leakage checks
    const joined = fullTextChunks.join(" \n ");
    const badTokens = [];
    for (const m of joined.matchAll(/\{[a-zA-Z_][a-zA-Z0-9_]*\}/g)) badTokens.push(`placeholder:${m[0]}`);
    for (const m of joined.matchAll(/\\u[0-9a-fA-F]{4}/g)) badTokens.push(`escape:${m[0]}`);
    if (/\bNaN\b/.test(joined)) badTokens.push("NaN");
    if (/\bundefined\b/.test(joined)) badTokens.push("undefined");
    if (/\[object Object\]/.test(joined)) badTokens.push("[object Object]");
    for (const k of knownKeys || []) {
      if (joined.includes(k)) badTokens.push(`rawkey:${k}`);
    }
    if (badTokens.length) issues.i18n = [...new Set(badTokens)].slice(0, 15);

    return {
      hasDialog: !!dlg,
      textCount: textBoxes.length,
      hitCount: seenHit.size,
      issues,
    };
  };

  window.__d4SnapFocus = function (el) {
    const cs = getComputedStyle(el);
    return {
      outlineStyle: cs.outlineStyle,
      outlineWidth: cs.outlineWidth,
      outlineColor: cs.outlineColor,
      boxShadow: cs.boxShadow,
      borderColor: cs.borderColor,
      backgroundColor: cs.backgroundColor,
      stroke: cs.stroke,
      strokeWidth: cs.strokeWidth,
      fill: cs.fill,
      textDecorationLine: cs.textDecorationLine,
    };
  };
};

// Mount a state inside the current page
async function mountState(page, stateSpec, lang, theme, mode, themeVars) {
  await page.goto("data:text/html,<!doctype html><html><head></head><body></body></html>");
  await page.addScriptTag({ content: cardText });
  await page.addScriptTag({ content: `(${IN_PAGE_LIB.toString()})()` });

  const effectiveLang = stateSpec.forceLang || lang;
  const dark = theme === "dark";
  const coarse = mode === "coarse" || !!stateSpec.forceCoarse;
  const reduced = mode === "reduced" || !!stateSpec.forceReduced;

  await page.evaluate(
    async ({ themeVars, stateSpec, effectiveLang, dark, coarse, reduced }) => {
      // Patch matchMedia cleanly for pointer/motion
      const origMM = window.matchMedia.bind(window);
      window.matchMedia = (q) => {
        if (q === "(pointer: coarse)") {
          return { matches: coarse, media: q, onchange: null, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {}, dispatchEvent: () => false };
        }
        if (q === "(prefers-reduced-motion: reduce)") {
          return { matches: reduced, media: q, onchange: null, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {}, dispatchEvent: () => false };
        }
        return origMM(q);
      };

      const style = document.createElement("style");
      style.textContent =
        `*,*::before,*::after{box-sizing:border-box}` +
        `html{${themeVars}}` +
        `body{margin:0;padding:8px;font-family:-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--primary-background-color);color:var(--primary-text-color)}` +
        `ha-card{display:block;background:var(--card-background-color);color:var(--primary-text-color)}` +
        `heatpump-optimizer-card{display:block;width:100%;max-width:900px;margin:0 auto}`;
      document.head.appendChild(style);

      const card = document.createElement("heatpump-optimizer-card");
      document.body.appendChild(card);
      card.setConfig({ type: "custom:heatpump-optimizer-card", ...(stateSpec.config || {}) });

      const hass = {
        states: stateSpec.states || {},
        language: effectiveLang,
        themes: { darkMode: dark },
      };
      if (stateSpec.mockService) {
        hass.callService = async () => ({ response: { results: {} } });
      }
      if (stateSpec.historyPending) {
        const never = new Promise(() => {});
        hass.callApi = () => never;
      } else if (stateSpec.history) {
        const entries = stateSpec.history;
        hass.callApi = async (method, pathStr) => {
          const m = /^history\/period\/([^?]+)\?(.*)$/.exec(String(pathStr || ""));
          if (!m || method !== "GET") throw new Error("unexpected callApi");
          const start = Date.parse(decodeURIComponent(m[1]));
          const q = new URLSearchParams(m[2]);
          const end = Date.parse(q.get("end_time"));
          const ids = (q.get("filter_entity_id") || "").split(",").filter(Boolean);
          const lean = q.has("no_attributes");
          const sigOnly = q.get("significant_changes_only") !== "0";
          return ids
            .map((id) => {
              let prev = null, changed = null;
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
                  return { entity_id: id, state: String(s.state), attributes: lean ? {} : s.attributes || {}, last_changed: changed, last_updated: stamp };
                });
            })
            .filter((rows) => rows.length);
        };
      }
      card.hass = hass;

      const root = card.shadowRoot;
      const fire = (el, type, ev) => el && el.dispatchEvent(ev);
      const apiSetPage = (p) => { if (card.dialog) card.dialog.page = p; else card._dialogPage = p; };
      const layoutOf = () => card.layoutEditor || card.layout || null;
      const pxOf = (svg, x, y) => {
        const pt = svg.createSVGPoint();
        pt.x = x; pt.y = y;
        const ctm = svg.getScreenCTM();
        if (!ctm) return { clientX: x, clientY: y };
        const p = pt.matrixTransform(ctm);
        return { clientX: p.x, clientY: p.y };
      };
      const flush = async () => {
        for (let i = 0; i < 6; i++) await Promise.resolve();
        await new Promise((r) => setTimeout(r, 20));
      };
      const svgClientX = (svg, plotX) => {
        if (svg && svg.getScreenCTM) {
          const pt = svg.createSVGPoint();
          pt.x = plotX; pt.y = 50;
          const ctm = svg.getScreenCTM();
          if (ctm) return pt.matrixTransform(ctm).x;
        }
        return plotX;
      };

      for (const step of stateSpec.steps || []) {
        const op = step[0];
        if (op === "open") {
          card._onCardClick({});
        } else if (op === "hidePriceAndClose") {
          card._onCardClick({});
          const chip = [...root.querySelectorAll(".chip")].find((el) => el.getAttribute("data-key") === "price");
          if (chip) chip.click();
          card.dialog.close();
        } else if (op === "clickScore") {
          const stat = root.querySelector('[data-stat="score"]');
          if (stat) stat.click();
        } else if (op === "zoom") {
          card.view.zoom(step[1]);
        } else if (op === "page") {
          apiSetPage(step[1]);
          card._render();
        } else if (op === "dragDhw" || op === "dragDhwMid") {
          const geom = card._geom;
          const runs = card.manual.draft().dhw;
          const [lo] = card.manual.bounds();
          const i = runs.findIndex((r) => r.end > lo && r.start >= lo);
          const svg = root.querySelector("dialog[open] .chartwrap svg") || root.querySelector(".chartwrap svg");
          if (i >= 0 && svg && geom) {
            const x1 = geom.plotL + ((runs[i].start + 60000 - geom.windowStart) / (geom.windowEnd - geom.windowStart)) * geom.plotW;
            const x2 = geom.plotL + ((runs[i].start + 60000 + 3600000 - geom.windowStart) / (geom.windowEnd - geom.windowStart)) * geom.plotW;
            const hit = svg.querySelector(`.slot-hit[data-channel="dhw"][data-index="${i}"]`) || svg;
            const r = hit.getBoundingClientRect();
            const cy = r.top + r.height / 2;
            fire(hit, "pointerdown", new PointerEvent("pointerdown", { clientX: svgClientX(svg, x1), clientY: cy, bubbles: true, cancelable: true, pointerId: 1 }));
            window.dispatchEvent(new PointerEvent("pointermove", { clientX: svgClientX(svg, x2), clientY: cy, bubbles: true, cancelable: true, pointerId: 1 }));
            if (op === "dragDhw") {
              window.dispatchEvent(new PointerEvent("pointerup", { clientX: svgClientX(svg, x2), clientY: cy, bubbles: true, cancelable: true, pointerId: 1 }));
            }
          }
        } else if (op === "openSlotMenu") {
          const svg = root.querySelector("dialog[open] .chartwrap svg") || root.querySelector(".chartwrap svg");
          const geom = card._geom;
          if (svg && geom) {
            card.lanes.openMenu("space", geom.windowStart + 2 * 3600000, 120, 40, svg, false);
          }
        } else if (op === "whatifEdit") {
          const inp = root.querySelector(".wi-dhw-min");
          if (inp) {
            inp.value = "42";
            inp.dispatchEvent(new Event("input", { bubbles: true }));
          }
          if (card.whatIf && card.whatIf.timer) { clearTimeout(card.whatIf.timer); card.whatIf.timer = null; }
          if (card.whatIf && card.whatIf.onAddWindow) card.whatIf.onAddWindow({ stopPropagation() {}, preventDefault() {} });
        } else if (op === "hoverAt") {
          const svg = root.querySelector("dialog[open] .chartwrap svg") || root.querySelector(".chartwrap svg");
          const plot = card._plot;
          if (svg && plot) {
            const cx = svgClientX(svg, plot.scaleX(plot.windowStart + step[1] * 3600000));
            card._onPointerMove({ currentTarget: svg, clientX: cx });
          }
        } else if (op === "hoverShared") {
          const svg = root.querySelector("dialog[open] .chartwrap svg") || root.querySelector(".chartwrap svg");
          const plot = card._plot;
          if (svg && plot) {
            const sp = stateSpec.states["sensor.heat_pump_optimizer_plan_space_heating"].attributes.forecast;
            const first = sp.find((p) => Number(p.space_power) > 0.05 && Date.parse(p.t) >= plot.windowStart);
            const t = first ? Date.parse(first.t) : plot.windowStart + 5 * 3600000;
            const cx = svgClientX(svg, plot.scaleX(t));
            card._onPointerMove({ currentTarget: svg, clientX: cx });
          }
        } else if (op === "layoutEditDrag" || op === "layoutTidy") {
          if (op === "layoutEditDrag") {
            const tgl = root.querySelector(".layout-edit-toggle");
            if (tgl) tgl.click();
            const l = layoutOf();
            const svg = root.querySelector(".setup-svg, svg.setup-diagram, dialog[open] svg");
            const box = l && (l.boxes || []).find((b) => b.place === "buffer_tank");
            if (l && svg && box) {
              const p1 = pxOf(svg, box.x + box.w / 2, box.y + box.h / 2);
              const pMid = pxOf(svg, box.x + box.w / 2 + 20, box.y + box.h / 2 + 15);
              const p2 = pxOf(svg, box.x + box.w / 2 + 40, box.y + box.h / 2 + 30);
              l.onDown({ ...p1, target: svg, stopPropagation() {}, preventDefault() {} });
              l.onMove({ ...pMid, target: svg, stopPropagation() {}, preventDefault() {} });
              l.onUp({ ...p2, target: svg, stopPropagation() {}, preventDefault() {} });
            }
          } else {
            const tidy = root.querySelector(".layout-tidy");
            if (tidy) tidy.click();
          }
        } else if (op === "openPickerFiltered") {
          const hit = [...root.querySelectorAll(".setup-hit")].find((h) => h.dataset.key === "wood_tank_top_entity");
          if (hit) hit.dispatchEvent(new MouseEvent("click", { bubbles: true }));
          const box = root.querySelector(".sp-filter");
          if (box) {
            box.value = "example";
            box.dispatchEvent(new Event("input", { bubbles: true }));
          }
        } else if (op === "pan") {
          card.view.panBy(step[1] * 3600000);
          await flush();
        }
      }
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      window.__card = card;
    },
    { themeVars, stateSpec, effectiveLang, dark, coarse, reduced }
  );
}

// Keyboard tab order + focus ring visibility audit (real Tab presses)
async function auditTab(page) {
  // Get initial focusables inside scope and press Tab through them
  const meta = await page.evaluate(() => {
    const card = document.querySelector("heatpump-optimizer-card");
    const root = card.shadowRoot;
    const dlg = root.querySelector("dialog[open]");
    const scope = dlg || root.querySelector("ha-card") || root;
    const isVis = (el) => {
      const r = el.getBoundingClientRect();
      if (r.width <= 0.2 || r.height <= 0.2) return false;
      const cs = getComputedStyle(el);
      return cs.display !== "none" && cs.visibility !== "hidden" && parseFloat(cs.opacity) > 0.01;
    };
    const sel = 'a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),summary,[tabindex]:not([tabindex="-1"])';
    const expected = [...scope.querySelectorAll(sel)].filter((el) => isVis(el) && !el.closest('[inert]'));
    // Snapshot unfocused styles
    const snaps = new Map();
    for (const el of expected) snaps.set(el, window.__d4SnapFocus(el));
    window.__d4TabSnaps = snaps;
    window.__d4TabExpected = expected;
    window.__d4TabScope = scope;
    window.__d4TabHasDialog = !!dlg;
    // Also detect non-focusable clickable controls (e.g. .slot-hit, .layout-pipe, .setup-hit, [data-fold], [data-stat])
    const clickableNonTab = [];
    for (const el of scope.querySelectorAll(".slot-hit,.layout-pipe,.setup-pipe,.setup-hit,.chip,[data-fold],[data-stat]")) {
      if (!isVis(el)) continue;
      const ti = el.getAttribute("tabindex");
      const tag = el.tagName.toLowerCase();
      const natTab = tag === "button" || tag === "a" || tag === "input" || tag === "select" || tag === "textarea" || tag === "summary";
      if (!natTab && (ti === null || Number(ti) < 0)) {
        const cls = el.classList && el.classList.length ? "." + [...el.classList].slice(0, 2).join(".") : "";
        clickableNonTab.push(`${tag}${cls}`);
      }
    }
    return {
      expectedCount: expected.length,
      clickableNonTab: [...new Set(clickableNonTab)].slice(0, 10),
      hasDialog: !!dlg,
    };
  });

  // Reset focus to start of scope so modal dialog wrapping does not skip tab 0
  await page.evaluate(() => {
    const first = window.__d4TabExpected[0];
    if (first && typeof first.focus === "function") {
      first.focus();
    } else {
      const sentinel = document.createElement("div");
      sentinel.tabIndex = -1;
      sentinel.id = "__d4_start";
      document.body.prepend(sentinel);
      sentinel.focus();
    }
  });

  const visited = [];
  const noRing = [];
  const orderJumps = [];
  let escapedDialog = false;
  const maxTabs = Math.min(Math.max(meta.expectedCount * 2 + 16, 12), 110);

  const seenIdx = new Set();
  if (meta.expectedCount > 0) seenIdx.add(0);
  let prev = null;
  for (let i = 0; i < maxTabs; i++) {
    await page.keyboard.press("Tab");
    const info = await page.evaluate(() => {
      const card = document.querySelector("heatpump-optimizer-card");
      const root = card.shadowRoot;
      const ae = root.activeElement;
      if (!ae) {
        const docAe = document.activeElement;
        const isPageEl = !!docAe && docAe !== document.body && docAe !== document.documentElement && docAe !== card;
        return { outside: true, isPageEl, tag: docAe ? docAe.tagName.toLowerCase() : "none" };
      }
      const insideScope = window.__d4TabScope.contains(ae);
      const idx = window.__d4TabExpected.indexOf(ae);
      const r = ae.getBoundingClientRect();
      const before = window.__d4TabSnaps.get(ae);
      const after = window.__d4SnapFocus(ae);
      const cs = getComputedStyle(ae);
      const hasOutline = after.outlineStyle !== "none" && parseFloat(after.outlineWidth) > 0 && !/rgba?\([^)]*,\s*0\s*\)/.test(after.outlineColor);
      const changed = !before || Object.keys(after).some((k) => after[k] !== before[k]);
      const cls = ae.classList && ae.classList.length ? "." + [...ae.classList].slice(0, 2).join(".") : "";
      return {
        outside: !insideScope,
        isPageEl: !insideScope,
        idx,
        tag: `${ae.tagName.toLowerCase()}${cls}`,
        txt: (ae.textContent || ae.getAttribute("aria-label") || "").trim().slice(0, 24),
        top: r.top,
        left: r.left,
        hasRing: hasOutline || (changed && (after.boxShadow !== "none" || after.strokeWidth !== (before && before.strokeWidth) || after.borderColor !== (before && before.borderColor) || after.backgroundColor !== (before && before.backgroundColor))),
        outline: `${cs.outlineStyle} ${cs.outlineWidth} ${cs.outlineColor}`,
        shadow: after.boxShadow,
        changed,
      };
    });
    if (info.outside) {
      if (meta.hasDialog && info.isPageEl) escapedDialog = true;
      break;
    }
    if (info.idx >= 0) {
      if (seenIdx.has(info.idx)) break; // Wrapped cleanly
      seenIdx.add(info.idx);
    }
    visited.push(info.tag);
    if (!info.hasRing) {
      noRing.push({ tag: info.tag, txt: info.txt, outline: info.outline, changed: info.changed });
    }
    if (prev) {
      const dy = info.top - prev.top;
      const dx = info.left - prev.left;
      if (dy < -24 || (Math.abs(dy) <= 10 && dx < -12)) {
        orderJumps.push({ from: prev.tag, to: info.tag, dy: +dy.toFixed(1), dx: +dx.toFixed(1) });
      }
    }
    prev = info;
  }

  const unreached = meta.expectedCount > 55 ? 0 : Math.max(0, meta.expectedCount - seenIdx.size);
  const unreachedTags = unreached > 0
    ? await page.evaluate((seen) => {
        const s = new Set(seen);
        return window.__d4TabExpected
          .filter((_, i) => !s.has(i))
          .slice(0, 10)
          .map((el) => `${el.tagName.toLowerCase()}${el.classList.length ? "." + [...el.classList].slice(0, 2).join(".") : ""}${el.dataset && el.dataset.key ? `[${el.dataset.key}]` : ""}`);
      }, [...seenIdx])
    : [];
  return {
    expectedCount: meta.expectedCount,
    reachedCount: seenIdx.size,
    unreached,
    unreachedTags,
    escapedDialog,
    noRing: noRing.slice(0, 10),
    orderJumps: orderJumps.slice(0, 10),
    clickableNonTab: meta.clickableNonTab,
  };
}

// Hover layout shift check
async function auditHover(page) {
  const targets = await page.evaluate(() => {
    const card = document.querySelector("heatpump-optimizer-card");
    const root = card.shadowRoot;
    const dlg = root.querySelector("dialog[open]");
    const scope = dlg || root.querySelector("ha-card") || root;
    const seenCls = new Set();
    const out = [];
    for (const el of scope.querySelectorAll("button, .chip, .dlg-tab, .status-pill, .hl-stat, .tile, .setup-hit, [data-fold], .boost-pill")) {
      const r = el.getBoundingClientRect();
      if (r.width <= 1 || r.height <= 1) continue;
      if (r.top < 0 || r.bottom > window.innerHeight || r.left < 0 || r.right > window.innerWidth) continue;
      const cs = getComputedStyle(el);
      if (cs.display === "none" || cs.visibility === "hidden" || parseFloat(cs.opacity) <= 0.01) continue;
      const key = `${el.tagName}.${[...el.classList].sort().join(".")}`;
      if (seenCls.has(key)) continue;
      seenCls.add(key);
      out.push({ key, x: r.left + r.width / 2, y: r.top + r.height / 2 });
      if (out.length >= 10) break;
    }
    return out;
  });

  const shifts = [];
  const snapRects = () =>
    page.evaluate(() => {
      const card = document.querySelector("heatpump-optimizer-card");
      const root = card.shadowRoot;
      const dlg = root.querySelector("dialog[open]");
      const scope = dlg || root.querySelector("ha-card") || root;
      const sr = scope.getBoundingClientRect();
      const cw = scope.querySelector(".chartwrap");
      const cwr = cw ? cw.getBoundingClientRect() : null;
      return {
        sw: sr.width, sh: sr.height, st: sr.top, sl: sr.left,
        cwW: cwr ? cwr.width : 0, cwH: cwr ? cwr.height : 0,
      };
    });

  await page.mouse.move(1, 1);
  const base = await snapRects();
  for (const t of targets) {
    await page.mouse.move(t.x, t.y);
    await page.waitForTimeout(30);
    const after = await snapRects();
    const d = Math.max(
      Math.abs(after.sw - base.sw), Math.abs(after.sh - base.sh),
      Math.abs(after.st - base.st), Math.abs(after.sl - base.sl),
      Math.abs(after.cwW - base.cwW), Math.abs(after.cwH - base.cwH)
    );
    if (d > 0.5) shifts.push({ key: t.key, px: +d.toFixed(1) });
  }
  await page.mouse.move(1, 1);
  return shifts;
}

async function main() {
  const startWall = Date.now();
  const loadStart = readLoad1();
  const swapStart = readSwapins();

  const renderableStates = DRIFT_STATES.filter((s) => s !== "editor_schema")
    .filter((s) => !FILTER_STATES.length || FILTER_STATES.includes(s));

  if (SCREENSHOT_DIR) mkdirSync(SCREENSHOT_DIR, { recursive: true });

  const launchOpts = {};
  if (EXECUTABLE) launchOpts.executablePath = EXECUTABLE;
  const browser = await chromium.launch(launchOpts);

  const summary = {
    baseline_sha: "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894",
    drift_states_total: DRIFT_STATES.length,
    states_rendered: renderableStates.length,
    editor_schema_deferred: DRIFT_STATES.includes("editor_schema"),
    langs: LANGS,
    viewports: VIEWPORTS.map((v) => `${v[0]}x${v[1]}`),
    themes: THEMES_LIST,
    modes: MODES_LIST,
    cells_rendered: 0,
    matrix_runs: 0,
    console_errors: [],
    page_errors: [],
    findings_raw: {
      overlap: [],
      overflow: [],
      ellipsis: [],
      ttOverflow: [],
      docOverflow: [],
      scopeOverflow: [],
      contrast: [],
      disabledContrast: [],
      svgContrast: [],
      chartContrast: [],
      hitTargetFine: [],
      hitTargetCoarse: [],
      motion: [],
      i18n: [],
      tabNoRing: [],
      tabOrderJump: [],
      tabDialogEscape: [],
      tabUnreached: [],
      clickableNonTab: [],
      hoverShift: [],
    },
  };

  // Deduplicate aggregated records by signature while tracking example + count + states/langs/vps
  const agg = {};
  for (const k of Object.keys(summary.findings_raw)) agg[k] = new Map();
  const addAgg = (bucket, sig, rec) => {
    const m = agg[bucket];
    if (!m.has(sig)) m.set(sig, { ...rec, count: 1, contexts: [rec.ctx] });
    else {
      const e = m.get(sig);
      e.count += 1;
      if (e.contexts.length < 6 && !e.contexts.includes(rec.ctx)) e.contexts.push(rec.ctx);
    }
  };

  try {
    // Prepare state specs once per state name (fast)
    const specByState = new Map();
    for (const stName of renderableStates) {
      specByState.set(stName, makeStateSpec(stName));
    }

    // Group matrix combos: (theme, mode, vp)
    const combos = [];
    for (const mode of MODES_LIST) {
      for (const theme of THEMES_LIST) {
        for (const [w, h] of VIEWPORTS) {
          // Optimize? Run reduced-motion on all viewports/themes too so coverage is 100% uniform
          combos.push({ mode, theme, w, h });
        }
      }
    }

    const workItems = [];
    for (const stName of renderableStates) {
      for (const lang of LANGS) {
        workItems.push({ stName, lang });
      }
    }
    summary.cells_rendered = workItems.length;

    const runWorker = async (workerItems) => {
      // Reuse one context per (theme, mode) with fixed clock
      const ctxCache = new Map();
      const getCtx = async (theme, mode, w, h) => {
        const key = `${theme}:${mode}`;
        let entry = ctxCache.get(key);
        if (!entry) {
          const ctx = await browser.newContext({
            viewport: { width: w, height: h },
            deviceScaleFactor: 1,
            colorScheme: theme,
            hasTouch: mode === "coarse",
            reducedMotion: mode === "reduced" ? "reduce" : "no-preference",
          });
          await ctx.clock.setFixedTime(FROZEN);
          const page = await ctx.newPage();
          entry = { ctx, page, curW: w, curH: h, curLabel: "" };
          page.on("console", (msg) => {
            if (msg.type() === "error") {
              summary.console_errors.push({ ctx: entry.curLabel, text: msg.text().slice(0, 200) });
            }
          });
          page.on("pageerror", (err) => {
            summary.page_errors.push({ ctx: entry.curLabel, text: String(err && err.message || err).slice(0, 200) });
          });
          ctxCache.set(key, entry);
        } else if (entry.curW !== w || entry.curH !== h) {
          await entry.page.setViewportSize({ width: w, height: h });
          entry.curW = w;
          entry.curH = h;
        }
        return entry;
      };

      for (const { stName, lang } of workerItems) {
        const spec = specByState.get(stName);
        if (!spec) continue;
        for (const { mode, theme, w, h } of combos) {
          const entry = await getCtx(theme, mode, w, h);
          const { page } = entry;
          const label = `${stName}|${lang}|${w}x${h}|${theme}|${mode}`;
          entry.curLabel = label;
          summary.matrix_runs += 1;

          await mountState(page, spec, lang, theme, mode, THEMES[theme]);
          const res = await page.evaluate(
            ({ mode, lang, knownKeys }) => window.__d4Measure({ mode, lang, knownKeys }),
            { mode, lang, knownKeys: KNOWN_KEY_SET }
          );
          const iss = res.issues;

          for (const x of iss.overlap) addAgg("overlap", `${x.a}|${x.b}|${x.w > 2 ? "big" : "sm"}`, { ...x, ctx: label });
          for (const x of iss.overflow) addAgg("overflow", `${x.kind}|${x.el}|${x.side || ""}`, { ...x, ctx: label });
          for (const x of iss.ellipsis) addAgg("ellipsis", `${x.el}`, { ...x, ctx: label });
          for (const x of iss.ttOverflow) addAgg("ttOverflow", `${x.el}|${x.parent}|${x.side}`, { ...x, ctx: label });
          if (iss.docOverflow > 0) addAgg("docOverflow", `${stName}|${w}x${h}`, { px: iss.docOverflow, ctx: label });
          if (iss.scopeOverflow > 0) addAgg("scopeOverflow", `${stName}|${w}x${h}`, { px: iss.scopeOverflow, ctx: label });
          for (const x of iss.contrast) addAgg("contrast", `${x.el}|${theme}|${x.fg}|${x.bg}`, { ...x, ctx: label });
          for (const x of iss.disabledContrast) addAgg("disabledContrast", `${x.el}|${theme}`, { ...x, ctx: label });
          for (const x of iss.svgContrast) addAgg("svgContrast", `${x.el}|${theme}|${x.fg}|${x.bg}`, { ...x, ctx: label });
          for (const x of iss.chartContrast) addAgg("chartContrast", `${x.el}|${theme}|${x.prop}`, { ...x, ctx: label });
          const htBucket = mode === "coarse" ? "hitTargetCoarse" : "hitTargetFine";
          for (const x of iss.hitTarget) addAgg(htBucket, `${x.el}|${Math.round(x.w)}x${Math.round(x.h)}`, { ...x, ctx: label });
          for (const x of iss.motion) addAgg("motion", `${x.kind}|${x.name || ""}|${x.target}`, { ...x, ctx: label });
          for (const tok of iss.i18n) addAgg("i18n", `${tok}`, { token: tok, ctx: label });

          // Tab audit on fine mode light theme at 1280x800 and 375x812
          if (!SKIP_TAB && mode === "fine" && theme === "light" && (w === 1280 || w === 375)) {
            const tab = await auditTab(page);
            if (tab.escapedDialog) addAgg("tabDialogEscape", `${stName}|${w}`, { ctx: label });
            if (tab.unreached > 0) addAgg("tabUnreached", `${stName}|${w}|${tab.unreached}/${tab.expectedCount}`, { ...tab, ctx: label });
            for (const x of tab.noRing) addAgg("tabNoRing", `${x.tag}`, { ...x, ctx: label });
            for (const x of tab.orderJumps) addAgg("tabOrderJump", `${stName}|${x.from}->${x.to}`, { ...x, ctx: label });
            for (const x of tab.clickableNonTab) addAgg("clickableNonTab", `${x}`, { el: x, ctx: label });
          }

          // Hover layout shift on fine mode light theme at 1280x800
          if (!SKIP_HOVER && mode === "fine" && theme === "light" && w === 1280) {
            const shifts = await auditHover(page);
            for (const s of shifts) addAgg("hoverShift", `${s.key}`, { ...s, ctx: label });
          }

          // Optional screenshots for representative states
          if (SCREENSHOT_DIR && mode === "fine" && lang === "en" && theme === "light" && w === 375 &&
              ["plan_inline", "expanded_plan", "shared_steps_hover", "tooltip_hover", "setup_single_buffer", "layout_editing_dragged", "savings_page", "health_page", "advisor_page"].includes(stName)) {
            await page.screenshot({ path: path.join(SCREENSHOT_DIR, `${stName}-${w}-${theme}.png`), fullPage: true });
          }
        }
      }
      for (const { ctx } of ctxCache.values()) await ctx.close();
    };

    const chunks = Array.from({ length: CONCURRENCY }, () => []);
    workItems.forEach((it, idx) => chunks[idx % CONCURRENCY].push(it));
    await Promise.all(chunks.map((c) => runWorker(c)));
  } finally {
    await browser.close();
    if (tempRoot) rmSync(tempRoot, { recursive: true, force: true });
  }

  for (const k of Object.keys(summary.findings_raw)) {
    summary.findings_raw[k] = [...agg[k].values()].sort((a, b) => b.count - a.count);
  }
  const loadEnd = readLoad1();
  const swapEnd = readSwapins();
  const wallS = ((Date.now() - startWall) / 1000).toFixed(2);
  summary.wall_s = Number(wallS);
  summary.load1 = loadEnd;
  summary.swapins = swapEnd >= 0 && swapStart >= 0 ? swapEnd - swapStart : -1;

  writeFileSync(OUT_JSON, JSON.stringify(summary, null, 2) + "\n");

  console.log(`RESULT cells_rendered=${summary.cells_rendered} count`);
  console.log(`RESULT matrix_runs=${summary.matrix_runs} count`);
  console.log(`RESULT console_errors=${summary.console_errors.length} count`);
  console.log(`RESULT page_errors=${summary.page_errors.length} count`);
  for (const k of Object.keys(summary.findings_raw)) {
    console.log(`RESULT ${k}_unique=${summary.findings_raw[k].length} count`);
  }
  console.log(`RESULT wall_s=${wallS} s`);
  console.log(`RESULT thread_factor=1.0 ratio`);
  console.log(`RESULT load1=${loadEnd} load`);
  console.log(`RESULT swapins=${summary.swapins} count`);
  console.log(`WROTE ${OUT_JSON}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
