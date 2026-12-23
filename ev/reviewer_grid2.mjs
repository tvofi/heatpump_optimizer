import fs from "fs";
import vm from "vm";
import path from "path";
import crypto from "crypto";
import { execFileSync } from "child_process";
import { fileURLToPath } from "url";
import { makeCardContext, CLAIM_FILE, parseClaims, claimVersionError, frozenDateClass,
         CARD_PATH as CLAIMED_CARD_PATH, CAPTURE_SOURCES,
         justifiesSolverClaim, justifiesCardClaim, movesClaimable,
         threeDotFiles, claimsAreThisBranchs, sameClaimMap, judgeCardClaims,
         historyApi, historyFixture, HISTORY_IDS, flushHistory, AD_PRONE_NAME, cardNames,
         withActuals, buildCard, realisticHistory, haStamp, HA_HISTORY_ROW_KEYS, namesSlotTarget } from "./card_rig.mjs";

// Plan payload written by tests/plan_view.py earlier in the run. The path is
// argv[2], or HPO_PLANDATA, or a default derived from this checkout's tests/
// directory — the same derivation plan_view.py uses — so this test cannot
// quietly pass against a stale file another checkout left in /tmp. The old
// fixed <tmp> is only accepted as a last resort, loudly.
const testsDir = path.dirname(fileURLToPath(import.meta.url));
const defaultPath = path.join(
  "/tmp",
  `plandata-${crypto.createHash("sha256").update(testsDir).digest("hex").slice(0, 12)}.json`
);
let planPath = process.argv[2] || process.env.HPO_PLANDATA || defaultPath;
if (!fs.existsSync(planPath)) {
  const legacy = "/tmp/plandata.json";
  if (planPath === defaultPath && fs.existsSync(legacy)) {
    console.warn(
      `WARNING: ${planPath} not found (run tests/plan_view.py first); ` +
      `falling back to ${legacy}, which may be stale or from another checkout`
    );
    planPath = legacy;
  } else {
    console.error(`FAIL: plan payload ${planPath} not found — run tests/plan_view.py first`);
    process.exit(1);
  }
}
const plan = JSON.parse(fs.readFileSync(planPath, "utf8"));

// The vm context, its DOM stub and the listener registries come from the
// shared rig (tests/card_rig.mjs), one copy for every Node card harness. So
// the stub this file grew one shim at a time cannot drift from the renderer's
// or the markup gate's again (#101). `innerHTML` is parsed rather than merely
// stored. The card queries its own output for the controls it then wires up
// (the legend chips, the expand button, the what-if slider). So a stub
// that kept the markup as an opaque string would silently skip every one of
// those paths and report a pass.
const {
  ctx, document, store, winListeners, docListeners, intervals,
  fireWindow, fireDocument, tickIntervals, coarseTouch, reducedMotion,
  VOID_TAGS, parseHtml, Node, matches, HTMLElement,
} = makeCardContext();
// --- A browser's navigation surface, live before the card loads (R10-DEEPLINK) --
// The rig gives the card none of that surface; a browser always has it. It is
// installed HERE, before the card's source runs, and it is ONE graph for the
// whole file: every scenario runs against it and the link census at the end of
// this file records through it. A card can take a reference when it loads --
// `const H = window.history`, `const o = open`, `const L = location`, a
// factory, a timer, an event class, a registration method. That card holds the very
// object the census later records through. So a use through that reference is
// recorded like any other (#2452 round 2, REV_CAP1-4). The census once installed
// its recorders long after the card ran, so a reference taken at load was the
// rig's `undefined` or its original, and a use through it was invisible.
// Every member reports to `navHook`, which is empty until the census fills it
// and empty again after. Outside the census a member is inert, so a handler
// that calls one cannot crash an unrelated scenario before the census can see
// it. This graph and NAV_SURFACE (below) are the two halves of one declaration:
// this says which members exist, NAV_SURFACE what naming one looks like.
const navHook = { record: null, event: null, timer: null, made: null, reg: null };
const navRecord = (via, v) => { if (navHook.record) navHook.record(via, v); };
// The location object carries every member a browser's does, the URL parts
// included: each of `pathname`, `search`, `hash`, `host`, `hostname`, `port`
// and `protocol` navigates when written, as `href` does (#2452 round 1).
const LOCATION_PARTS = { href: "/", origin: "http://localhost", protocol: "http:", host: "localhost",
  hostname: "localhost", port: "", pathname: "/", search: "", hash: "" };
// An interface object whose prototype holds the members a browser puts there,
// so `History.prototype.pushState.call(history, ...)` reaches the same member
// the object's own does.
const navInterface = (name, obj) => {
  const proto = {};
  for (const [k, v] of Object.entries(obj)) if (typeof v === "function") proto[k] = v;
  const C = { [name]: function () {} }[name];
  C.prototype = proto;
  proto.constructor = C;
  Object.setPrototypeOf(obj, proto);
  return C;
};
// The other names a browser reaches the same window by -- `top`, `parent`,
// `frames`, and `window` / `self` on the window itself -- and the document's
// own way to it (`defaultView`). Each leads to the members below, so each is
// bound to the window that holds them.
const WINDOW_ALIASES = ["top", "parent", "frames"];
const NAV = (() => {
  // The history object's five routes: the two state writers carry a path, and
  // back / forward / go carry none -- and every one of them is a way out.
  const history = {
    pushState(_s, _t, p) { navRecord("push", String(p)); },
    replaceState(_s, _t, p) { navRecord("replace", String(p)); },
    back() { navRecord("history", "back"); },
    forward() { navRecord("history", "forward"); },
    go(d) { navRecord("history", `go(${d})`); },
  };
  const open = function open(u) { navRecord("open", String(u)); return null; };
  // A write to ANY member is recorded: an `href` write carries its path, so a
  // link haLink built is excused as it is from assign; any other member
  // carries `member=value`, which no path equals.
  const location = new Proxy({ ...LOCATION_PARTS,
    assign(v) { navRecord("location", String(v)); },
    replace(v) { navRecord("location", String(v)); },
    reload() { navRecord("location", "reload"); },
    toString() { return LOCATION_PARTS.href; },
  }, {
    set: (_t, k, v) => { navRecord("location", k === "href" ? String(v) : `${String(k)}=${String(v)}`); return true; },
    defineProperty: (_t, k, d) => { navRecord("location", `${String(k)}=${String(d && d.value)}`); return true; },
  });
  // The Navigation API, recorded by NAME like every other member.
  const navigation = {
    navigate(u) { navRecord("navigation", String(u)); return null; },
    reload() { navRecord("navigation", "reload"); return null; },
    traverseTo(u) { navRecord("navigation", String(u)); return null; },
    back() { navRecord("navigation", "back"); return null; },
    forward() { navRecord("navigation", "forward"); return null; },
  };
  // The document's page-replacing members: `open` with a URL is the window's
  // open, and `open` without one and `write` / `writeln` replace the page.
  const doc = {
    open(...a) {
      if (a.length >= 3) { navRecord("open", String(a[0])); return null; }
      navRecord("document", "open");
      return document;
    },
    write(...a) { navRecord("document", `write ${a.join("")}`); },
    writeln(...a) { navRecord("document", `writeln ${a.join("")}`); },
  };
  return { history, open, location, navigation, doc,
    History: navInterface("History", history),
    Navigation: navInterface("Navigation", navigation),
    Document: navInterface("Document", doc) };
})();
{
  const locDesc = { get: () => NAV.location, set: (v) => navRecord("location", String(v)), configurable: true };
  // dispatchEvent too: Home Assistant's own navigate pairs a history write
  // with a `location-changed` dispatch on the window. And `Event`, the class
  // of them all: Home Assistant's own `fireEvent` builds a plain `Event` (not
  // a `CustomEvent`) and hangs the payload off `.detail`. Both event classes
  // report their construction, so one built with a name the card does not
  // write is the census's to see, whichever reference built it.
  const dispatchEvent = () => true;
  const Event = class Event {
    constructor(type, o = {}) {
      this.type = type;
      this.detail = (o || {}).detail;
      this.bubbles = !!(o || {}).bubbles;
      this.composed = !!(o || {}).composed;
      if (navHook.event) navHook.event(type, o);
    }
  };
  const RigCustomEvent = ctx.CustomEvent;
  const CustomEvent = class CustomEvent extends RigCustomEvent {
    constructor(type, o) { super(type, o); if (navHook.event) navHook.event(type, o); }
  };
  // Timers: outside the census the rig's own; inside it, queued so the census
  // runs what a drive deferred before that drive's read.
  const rigTimer = { setTimeout: ctx.setTimeout, clearTimeout: ctx.clearTimeout,
    setInterval: ctx.setInterval, clearInterval: ctx.clearInterval };
  const timers = {
    setTimeout: (f, ms, ...a) => (navHook.timer ? navHook.timer.add(() => f(...a)) : rigTimer.setTimeout(f, ms, ...a)),
    clearTimeout: (id) => { if (!(navHook.timer && navHook.timer.drop(id))) rigTimer.clearTimeout(id); },
    setInterval: (f, ...rest) => {
      const id = rigTimer.setInterval(f, ...rest);
      if (navHook.timer) navHook.timer.add(f, `i${id}`);
      return id;
    },
    clearInterval: (id) => { if (navHook.timer) navHook.timer.drop(`i${id}`); rigTimer.clearInterval(id); },
  };
  for (const g of [ctx, ctx.window]) {
    Object.assign(g, { history: NAV.history, open: NAV.open, navigation: NAV.navigation,
      History: NAV.History, Navigation: NAV.Navigation, Document: NAV.Document,
      dispatchEvent, Event, CustomEvent, ...timers });
    Object.defineProperty(g, "location", locDesc);
    for (const a of WINDOW_ALIASES) g[a] = ctx.window;
  }
  ctx.window.window = ctx.window;
  ctx.window.self = ctx.window;
  Object.setPrototypeOf(document, NAV.Document.prototype);
  Object.assign(document, NAV.doc, { defaultView: ctx.window });
  Object.defineProperty(document, "location", locDesc);
  // The document's factories report every element they make: the census reads
  // each one, attached or not (RD7), whichever reference made it.
  const madeBy = (n) => { if (navHook.made) navHook.made(n); return n; };
  const rigCreate = document.createElement;
  const rigCreateNS = document.createElementNS;
  document.createElement = (t) => madeBy(rigCreate(t));
  document.createElementNS = (ns, t) => madeBy(rigCreateNS(ns, t));
  // Every registration reports itself, on any element, the window or the
  // document, so the census drives each listener whichever reference to the
  // method registered it.
  const regBy = (orig) => function addEventListener(type, f, o) {
    if (navHook.reg) navHook.reg(this, type, f);
    return orig.call(this, type, f, o);
  };
  Node.prototype.addEventListener = regBy(Node.prototype.addEventListener);
  ctx.window.addEventListener = regBy(ctx.window.addEventListener);
  document.addEventListener = regBy(document.addEventListener);
  // The stub has no setAttributeNS, so an attribute written through it was a
  // TypeError a handler's own try swallowed. A browser's sets the attribute
  // its local name names -- an `xlink:href` is an `href` an svg anchor
  // navigates by.
  if (!Node.prototype.setAttributeNS) {
  Node.prototype.setAttributeNS = function (_ns, q, v) { this.setAttribute(String(q).split(":").pop(), v); };
  }
}

const cardSrc = fs.readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js","utf8");
// The declarations of every rule in the card's stylesheet whose selector
// list ends in `sel` (R10-CARD-VOICE), joined. A plain string search, so a
// selector needs no escaping: the rule is found where `sel {` follows a
// selector boundary.
const cssRule = (sel) => {
  const out = [];
  for (let at = cardSrc.indexOf(`${sel} {`); at >= 0;
    at = cardSrc.indexOf(`${sel} {`, at + 1)) {
    if (at > 0 && !/[\s,}]/.test(cardSrc[at - 1])) continue;
    const open = at + sel.length + 2;
    out.push(cardSrc.slice(open, cardSrc.indexOf("}", open)));
  }
  return out.join(" ");
};
vm.runInContext(cardSrc, ctx);

const names = Object.keys(ctx.customElements._d);
console.log("defined elements:", names.join(", "));
console.log("customCards:", JSON.stringify(ctx.window.customCards));

const Card = ctx.customElements.get("heatpump-optimizer-card");
if (!Card) { console.error("FAIL: card not registered"); process.exit(1); }

// Module-level functions the tests call directly, reached the way the setup
// constants already are: by name, in the card's own realm (#136, PR 9).
const fn = (name) => vm.runInContext(name, ctx);

const reasonHtml = fn("reasonHtml");
const sharedTooltipHtml = fn("sharedTooltipHtml");
const extraFields = fn("extraFields");
const lineNote = fn("lineNote");
const lineLabel = fn("lineLabel");
const chartSvgs = fn("chartSvgs");
const timeAtClientX = fn("timeAtClientX");
const geomOfChart = fn("geomOfChart");
// `lineLabel` asks whether the lower floor is modelled only for the one line
// that needs it; a card's answer is bound here so a test reads as it did.
const lineLabelOf = (c) => (def, line) =>
  lineLabel(def, line, () => c.plan.lowerFloorModelled());

const SOLAR_ID = "sensor.heat_pump_optimizer_solar_irradiance";

// The irradiance sensor publishes its own {t, ghi} horizon. Its timestamps are
// already interval starts, so the card must plot them as-is.
const solarForecast = plan.space_plan.forecast.map((p, i) => ({
  t: p.t,
  ghi: Math.max(0, 400 * Math.sin((i / plan.space_plan.forecast.length) * Math.PI)),
}));

const mkStates = (spaceId, dhwId, withMarker) => ({
  [SOLAR_ID]: { state:"120", attributes:{
    forecast: solarForecast, source:"open_meteo", friendly_name:"Solar Irradiance",
    ...(withMarker ? { plan_kind: "solar" } : {}) } },
  [spaceId]: { state:"3 slots planned", attributes:{
    forecast: plan.space_plan.forecast, slots: plan.space_plan.slots,
    total_energy_kwh: plan.space_plan.total_energy_kwh, total_cost: plan.space_plan.total_cost,
    active_now: plan.space_plan.active_now, friendly_name:"Space Heating Plan",
    ...(withMarker ? { plan_kind: "space" } : {}) } },
  [dhwId]: { state:"4 slots planned", attributes:{
    forecast: plan.dhw_plan.forecast, slots: plan.dhw_plan.slots,
    total_energy_kwh: plan.dhw_plan.total_energy_kwh, total_cost: plan.dhw_plan.total_cost,
    active_now: plan.dhw_plan.active_now, friendly_name:"DHW Heating Plan",
    ...(withMarker ? { plan_kind: "dhw" } : {}) } },
});

// The plan sensors use has_entity_name, so a default install prefixes the
// device name. These are the ids a real Home Assistant actually creates --
// #1333 moved the suggested ids (space_heating_plan -> plan_space_heating,
// dhw_heating_plan -> plan_dhw_heating, new installs only), and Scenario 3
// below keeps the pre-#1333 pair as the card's legacy fallback.
const DEFAULT_SPACE = "sensor.heat_pump_optimizer_plan_space_heating";
const DEFAULT_DHW = "sensor.heat_pump_optimizer_plan_dhw_heating";

function collect(n, out=[]) { if(n._html) out.push(n._html); n.children.forEach(c=>collect(c,out)); return out; }

// R9-UI-4: what each drawn mark's vertical extent is, against the panel it
// belongs to. A series, its band and its dot belong to the panel that carries
// its axis. The actioned band and the shared-step hatch belong to the power panel. An
// estimated-price wash and a vertical grid rule to whichever panel they are
// drawn in, and the wash to every one. Returns the marks that leave their
// panel, as readable strings, plus how many marks were measured -- so a check
// can refuse an empty sweep as well as an escape.
function panelEscapes(card) {
  const html = collect(card.shadowRoot).join("\n");
  const pl = card._plot;
  const panels = (pl && pl.panels) || [];
  const series = card._series || [];
  const eps = 0.011; // the markup rounds to two decimals
  const out = [];
  let measured = 0;
  const panelOfAxis = (axis) => panels.find((p) => p.axes.includes(axis));
  const power = panelOfAxis("power");
  const inside = (p, y0, y1) => y0 >= p.top - eps && y1 <= p.bottom + eps;
  const attrs = (tag) => Object.fromEntries(
    [...tag.matchAll(/([\w-]+)="([^"]*)"/g)].map((m) => [m[1], m[2]]));
  const pathYs = (d) => {
    const ys = [];
    for (const m of d.matchAll(/([MLHVCZ])([^MLHVCZ]*)/gi)) {
      const n = (m[2].match(/-?[\d.]+(?:e-?\d+)?/g) || []).map(Number);
      const c = m[1].toUpperCase();
      if (c === "V") ys.push(...n);
      else if (c === "M" || c === "L" || c === "C") for (let i = 1; i < n.length; i += 2) ys.push(n[i]);
    }
    return ys;
  };
  const judge = (what, p, y0, y1) => {
    measured++;
    if (!p) out.push(`${what}: no panel`);
    else if (!inside(p, y0, y1)) out.push(`${what} spans ${y0.toFixed(2)}..${y1.toFixed(2)}, ${p.key} panel is ${p.top.toFixed(2)}..${p.bottom.toFixed(2)}`);
  };
  for (const m of html.matchAll(/<(path|circle) class="series[^"]*"[^>]*>/g)) {
    const a = attrs(m[0]);
    const s = series.find((x) => x.key === a["data-key"]);
    const ys = m[1] === "circle" ? [+a.cy] : pathYs(a.d || "");
    if (!ys.length) continue;
    judge(`series ${a["data-key"]}`, s && panelOfAxis(s.axis), Math.min(...ys), Math.max(...ys));
  }
  for (const cls of ["actioned-band", "shared-band", "quiet-band"]) {
    for (const m of html.matchAll(new RegExp(`<rect class="${cls}"[^>]*>`, "g"))) {
      const a = attrs(m[0]);
      judge(cls, power, +a.y, +a.y + +a.height);
    }
  }
  const owner = (y0, y1) => panels.find((p) => inside(p, y0, y1));
  const washes = [...html.matchAll(/<rect class="estimated"[^>]*>/g)].map((m) => attrs(m[0]));
  for (const a of washes) judge("estimated wash", owner(+a.y, +a.y + +a.height) || panels[0], +a.y, +a.y + +a.height);
  if (washes.length && washes.length !== panels.length) out.push(`${washes.length} estimated wash(es) for ${panels.length} panels`);
  for (const m of html.matchAll(/<line class="grid grid-v"[^>]*>/g)) {
    const a = attrs(m[0]);
    const y0 = Math.min(+a.y1, +a.y2), y1 = Math.max(+a.y1, +a.y2);
    judge("vertical grid rule", owner(y0, y1) || panels[0], y0, y1);
  }
  return { out, measured, panels: panels.length };
}

function build(states, config) {
  const card = new Card();
  card.setConfig({ type:"custom:heatpump-optimizer-card", ...(config||{}) });
  card.hass = { states };
  if (card.connectedCallback) card.connectedCallback();
  card.hass = { states };
  return card;
}

// R10-CARD-COLLAPSE: the series chips and their dashed-line notes render only
// in the expanded dialog, so a check about the legend reads it there; the
// dialog closes again so the card is left as the check found it.
function expandedDump(c) {
  c.dialog.open();
  const d = collect(c.shadowRoot).join("\n");
  c.dialog.close();
  return d;
}
// The headline's two folds are collapsed by default (R10-CARD-COLLAPSE); a
// check about their content opens them through their own header buttons.
function unfolded(c) {
  for (const k of ["narrative", "whynow"]) {
    const h = c.shadowRoot.querySelector(`[data-fold="${k}"]`);
    if (h && h.getAttribute("aria-expanded") === "false") h.dispatchEvent({ type: "click", stopPropagation() {} });
  }
  return collect(c.shadowRoot).join("\n");
}

let fails = 0;
function check(name, cond, detail) {
  console.log((cond ? "  ok  " : "  FAIL") + "  " + name);
  if (!cond) {
    if (detail) console.log("        " + detail);
    fails++;
  }
}
const svgOf = (card) => card.shadowRoot.querySelector(".chartwrap svg");
{
  const P = (name) => fn(name);
  const [pvNet, pvFlows, pvGeom, pvNode, pvReader, pvTiles, pvView, pvRamp] = ["processNetwork", "processFlows",
    "processGeometry", "processNode", "processReader", "processTilesHtml", "processViewHtml", "processRamp"].map(P);
  // The mass-balance control's reading: each node's net inflow under `flows`.
  /** Each node's net inflow under `flows` (the mass-balance control's reading). */
  const pvBalance = (net, flows) => {
    const sums = {};
  for (const s of net.segments) {
    for (const [ref, sign] of [[s.from, -1], [s.to, 1]]) {
      const node = pvNode(net, ref);
      if (node) sums[node] = (sums[node] || 0) + sign * (flows[s.id] || 0);
    }
  }
  return sums;
};

  const pvCells = JSON.parse(execFileSync("python3", ["tests/plant_cells.py"], { cwd: path.join(testsDir, ".."), encoding: "utf8",
    maxBuffer: 1 << 30 }));
  const pvSetLang = (lang) => vm.runInContext(`setLanguage(${JSON.stringify(lang)})`, ctx);
  // A reader over synthetic states: `vals` maps slot keys to states, every other slot unassigned.
  const pvRead = (topo, vals, attrs = {}) => {
    const states = {};
    const slots = topo.slots.map((s) => ({ ...s, entity: s.key in vals ? `sensor.pv_${s.key}` : null }));
    for (const [k, v] of Object.entries(vals)) states[`sensor.pv_${k}`] = { state: v, attributes: attrs[k] || {} };
    return { topo: { ...topo, slots }, states, read: pvReader({ ...topo, slots }, states) };
  };
  const PV_RUN = {
    none: {},
    power: { heat_pump_power_entity: "2.0", heat_pump_switch_entity: "on", space_circulation_pump_entity: "on" },
    stopped: { heat_pump_switch_entity: "off", space_circulation_pump_entity: "off", external_heat_entity: "off" },
    vvcOff: { heat_pump_switch_entity: "on", space_circulation_pump_entity: "on", vvc_pump_entity: "off" },
    vvcOn: { heat_pump_switch_entity: "on", space_circulation_pump_entity: "on", vvc_pump_entity: "on" },
    metered: { flow_meter_entity: "12", house_flow_meter_entity: "10", heat_pump_switch_entity: "on", external_heat_entity: "on",
      heat_pump_supply_temp_entity: "40", heat_pump_return_temp_entity: "34", house_supply_temp_entity: "35",
      house_return_temp_entity: "30", valve_outlet_temp_entity: "35", buffer_tank_temp_entity: "45", wood_tank_top_entity: "70",
      heat_pump_thermal_power_entity: "6", heat_pump_cop_entity: "3.4", compressor_freq_sensor: "62" },
  };
  // The visual review of 2026-12-23: what the view says about cooling, a silent sensor, the heat figure and a stopped heat pump.
  {
    const langs = ["en", "sv", "de", "fi", "nb", "da"];
    const strings = vm.runInContext("STRINGS", ctx);
    const partOf = (svg, id) => svg.slice(svg.indexOf(`data-part="${id}"`)).split("</g>")[0];
    const tileOf = (html, key) => {
      const m = new RegExp(`<span class="tile-k">${strings.en[key]}</span><span class="tile-v">(.*?)</span></div>`).exec(html);
      return m ? [...m[1].matchAll(/<span class="tile-[nu]">([^<]*)/g)].map((x) => x[1]).join(" ") : null;
    };
    const view = (topo, vals, opts = {}) => { const r = pvRead(topo, vals); return pvView(r.topo, r.states, opts); };

    const mk = (cfg) => JSON.parse(execFileSync("python3", ["-c", "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components'];from heatpump_optimizer.topology import describe_setup;print(json.dumps(describe_setup(json.loads(sys.argv[1]))))", JSON.stringify(cfg)], { cwd: path.join(testsDir, ".."), encoding: "utf8" }));
    const base = { topology_layout: "single_tank_valve", two_zone_mode: "on", mixing_valve_mode: "manual", buffer_tank_volume: 200, dhw_enabled: true, dhw_tank_volume: 200, heat_pump_cop_entity: "sensor.cop", heat_pump_mode_entity: "select.m" };
    const topo = mk(base);
    const run = { heat_pump_switch_entity: "on", heat_pump_power_entity: "2.1", heat_pump_thermal_power_entity: "7.4", flow_meter_entity: "14.5", heat_pump_supply_temp_entity: "12", heat_pump_return_temp_entity: "17", dhw_temp_entity: "48", house_return_temp_entity: "19", buffer_tank_temp_entity: "14" };

    const ax = { heat_pump_thermal_power_entity: [null, "unavailable", "-0.04", "0", "0.04", "7.4"], heat_pump_power_entity: [null, "unavailable", "0", "2.1"], heat_pump_cop_entity: [null, "0", "-1"],
      heat_pump_switch_entity: [null, "on", "off"], heat_pump_duty_entity: [null, "on", "off"], heat_pump_supply_temp_entity: [null, "unavailable", "12", "52"], heat_pump_return_temp_entity: [null, "17"], heat_pump_mode_entity: [null, "heat", "cool"], dhw: [false, true] };
    const plants = { mix: topo, nodhw: mk({ ...base, dhw_enabled: false }), sep: mk({ ...base, topology_layout: "single_tank_no_valve", mixing_valve_mode: "none" }), nocool: mk({ ...base, no_cooling_circuit: true }) };
    const keys = Object.keys(ax), hits = {}, seen = {}; let n = 0;
    let rows = [{}]; for (const k of keys) rows = rows.flatMap((r) => ax[k].map((x) => ({ ...r, [k]: x })));
    const missing = keys.filter((k) => k !== "dhw" && !topo.slots.some((s) => s.key === k)); console.log("GRID2 keys without a slot: " + missing.join());
    for (const [name, tp] of Object.entries(plants)) rows.forEach((row, i) => {
      if (i % 4 !== Object.keys(plants).indexOf(name)) return;
      n++; const v = Object.fromEntries(Object.entries(row).filter(([k, x]) => x !== null && k !== "dhw"));
      const h = view(tp, v, { dhwActive: row.dhw }); const cooled = tileOf(h, "process.tile_cooling_output") !== null;
      const heatS = tileOf(h, "process.tile_heat_output"), cop = tileOf(h, "process.tile_cop"), hp = partOf(h, "heat_pump"), why = (/^— (.*)/.exec(cop || "") || [])[1];
      seen[why || (cop === null ? "(no tile)" : "(figure)")] = (seen[why || (cop === null ? "(no tile)" : "(figure)")] || 0) + 1;
      const q = Number(v.heat_pump_thermal_power_entity); const add = (k) => (hits[k] = hits[k] || []).push(name + " " + JSON.stringify(v) + " dhw=" + row.dhw + " -> heat[" + heatS + "] cop[" + cop + "]");
      const pos = q > 0 || parseFloat(heatS) > 0;
      if (why === "no heat right now" && (pos || !(parseFloat(heatS) <= 0))) add("no heat without a heat figure at or below zero");
      if (why === "idle" && (pos || !/>idle</.test(hp))) add("idle beside heat or a pump not idle");
      if (why === "cooling" && (!cooled || !/>cooling</.test(hp))) add("cooling without cooling drawn");
      if (why === "no reading" && !Object.values(v).includes("unavailable")) add("no reading with no silent sensor");
      if (row.dhw && />charging hot water</.test(hp) && (cooled || / data-on/.test(partOf(h, "cooling")))) add("hot water drawn as cooling");
      if (/NaN|undefined/.test(h)) add("NaN");
    });
    console.log("GRID2 cells=" + n + " " + JSON.stringify(seen));
    for (const [k, l] of Object.entries(hits)) console.log(`GRID2 ${k}: ${l.length}\n   e.g. ${l[0]}`);
    if (!Object.keys(hits).length) console.log("GRID2 no contradiction");
  }
}
