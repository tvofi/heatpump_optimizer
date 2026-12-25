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
// fixed /tmp/plandata.json is only accepted as a last resort, loudly.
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
// A tooltip's markup with each value row's wrappers taken out, so a check
// reads "label: value unit" whatever keeps the value on one line.
const rowText = (html) => html.replace(/<span class="tt-val">|<span>|<\/span><\/span>/g, "");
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

// R10-I18N-DE: every dictionary in STRINGS is key-for-key with `en`, names
// every one of en's {placeholders}, and adds none but a listed one. L() falls back to English per key, so a key a
// translation lacks renders English mid-sentence and no render check sees it;
// an extra key is a translation nobody can reach; a dropped placeholder loses
// a number. The languages are STRINGS' own keys, never a list kept here.
{
  const names = (s) => new Set([...String(s).matchAll(/\{(\w+)\}/g)].map((m) => m[1]));
  // A translation may word a sentence around a placeholder English leaves
  // out, but only one the call site fills: each such extra is listed here by
  // language, key and placeholder, so an entry cannot excuse any other.
  // (Design choice: dropping one of en's placeholders is always refused.)
  const EXTRA_OK = new Set([
    // L(detailKey, { verdict, ... }) passes verdict to both detail keys; sv
    // words the unchanged case "oförändrad jämfört med ...".
    "sv:stats.delta_detail_same:verdict",
  ]);
  const parity = (tables) => {
    const out = [];
    for (const [lang, t] of Object.entries(tables)) {
      if (lang === "en") continue;
      for (const k of Object.keys(tables.en)) {
        if (!(k in t)) out.push(`${lang}: missing ${k}`);
        else {
          const want = names(tables.en[k]), have = names(t[k]);
          for (const n of want) if (!have.has(n)) out.push(`${lang}: ${k} drops {${n}}`);
          for (const n of have) if (!want.has(n) && !EXTRA_OK.has(`${lang}:${k}:${n}`)) out.push(`${lang}: ${k} adds {${n}}`);
        }
      }
      for (const k of Object.keys(t)) if (!(k in tables.en)) out.push(`${lang}: extra ${k}`);
    }
    return out;
  };
  const tables = JSON.parse(JSON.stringify(fn("STRINGS")));
  const langs = Object.keys(tables).filter((l) => l !== "en");
  const bad = parity(tables);
  // The card speaks every language the integration ships: the translations/
  // files, which tests/harness.py's SHIPPED_LANGS reads. A language the
  // integration gains without card words fails here, and so does one the card
  // gains alone. The per-word checks below read only the card's own languages.
  const shipped = fs.readdirSync("custom_components/heatpump_optimizer/translations")
    .filter((f) => f.endsWith(".json")).map((f) => f.slice(0, -5)).sort();
  check("the card carries a dictionary for every language the integration ships, and no other",
    shipped.length >= 6 && JSON.stringify(Object.keys(tables).sort()) === JSON.stringify(shipped),
    `card ${Object.keys(tables).sort().join(",")} vs translations ${shipped.join(",")}`);
  check("every card language is key-for-key with en and keeps en's placeholders",
    langs.length >= 2 && bad.length === 0, `${langs.join(",")}: ${bad.slice(0, 6).join("; ")}`);
  // Null controls: a planted missing key, dropped placeholder and extra key in
  // each translated table fail the same function, and the unplanted copy passes.
  const fails = (mut) => { const c = JSON.parse(JSON.stringify(tables)); mut(c); return parity(c).length > 0; };
  const k0 = Object.keys(tables.en).find((k) => /\{\w+\}/.test(tables.en[k]));
  check("and a planted missing key, dropped or unlisted extra placeholder, or extra key in any language fails it (null controls)",
    !fails(() => {}) && langs.every((lang) =>
      fails((c) => { delete c[lang][k0]; })
      && fails((c) => { c[lang][k0] = c[lang][k0].replace(/\{\w+\}/, ""); })
      && fails((c) => { c[lang]["zz.planted"] = "x"; })
      && fails((c) => { c[lang][k0] += " {zz_planted}"; })),
    `planted on ${k0} in ${langs.join(",")}`);
  // hass.language carries a region ("de-DE"); setLanguage must reach every
  // dictionary through the prefix, and an unknown one must fall back to en.
  const active = (raw) => { vm.runInContext(`setLanguage(${JSON.stringify(raw)})`, ctx); return vm.runInContext("ACTIVE_LANG", ctx); };
  const reached = Object.keys(tables).filter((lang) => active(`${lang}-XX`) === lang);
  const deTab = active("de-DE") === "de" ? vm.runInContext('L("header.tab_setup")', ctx) : null;
  const fallback = active("xx-YY");
  active("en");
  check("a region-tagged hass.language reaches every card dictionary, de-DE included, and an unknown one falls back to en",
    reached.length === Object.keys(tables).length && deTab === tables.de["header.tab_setup"]
    && deTab !== tables.en["header.tab_setup"] && fallback === "en",
    `reached ${reached.join(",")}; de-DE tab ${deTab}; xx-YY -> ${fallback}`);
}

// --- The navigation surface, declared once (R10-DEEPLINK) ------------------
// The one list of what a navigation out of this card can be made of, and the
// object graph those members live on. The static arm below refuses a mention
// of any member in the card's code outside `navigateTo`; the link census at
// the end of the file wraps each member of the graph with a recorder for its
// presses. Both read THIS pair, so a member closed in one arm and left open in
// the other cannot happen quietly. That is the defect the earlier form of
// this pair had (#2317). It was a denylist of spellings, patched once per round, with
// a bare `open(`, the Navigation API, a form's `action` and an `Event`-built
// more-info each passing both arms.
//
// A row is a NAME, never a spelling. The dynamic arm drives every handler the
// card registers and reads the whole document after each drive, so what code
// a render or a drive reaches DOES is that arm's to see, whatever spelling
// wrote it. The static arm is for code neither reaches, and it refuses a name
// wherever the card writes it -- in code or in a string, qualified, bare,
// bracketed or handed on. That is because every written spelling of a member
// mentions its name. The earlier form of this list anchored rows to the calls
// and member accesses around a name (`history.<member>`, `createElement(
// "form")`, `setAttribute("action", ...)`, `.submit(`), and three review
// rounds each found a written spelling it missed (#2345): the shape #1874
// refused. A name the card's own vocabulary also uses -- `history` is its
// prose and its recorder API path, `form` a suffix loop variable, `action` an
// entity's name, `back`/`go`/`forward` locals -- has no row. It cannot be
// refused without refusing the card, and the dynamic arm records every one
// of those members by name when a drive reaches it. A name BUILT at run time
// names nothing here either, and is the dynamic arm's on every drive.
const NAV_SURFACE = [
  { what: "an anchor's href", name: "href" },
  { what: "the location object", name: "location" },
  { what: "the history object's state writers", name: "pushState", exact: true },
  { what: "the history object's state writers", name: "replaceState", exact: true },
  // The card's own dialog uses of `open` are removed before this list is
  // applied (see the scan below).
  { what: "the open member", name: "open", exact: true },
  { what: "the Navigation API", name: "navigation" },
  { what: "a submit button's formaction", name: "formaction" },
  { what: "a form's submit", name: "submit", exact: true },
  { what: "a form's submit", name: "requestSubmit", exact: true },
  { what: "HA's more-info event", name: "hass-more-info" },
  { what: "HA's action event", name: "hass-action" },
];
// The markup-facing names are matched case-insensitively (`HREF`); a JS
// member is an IdentifierName and JS is case-sensitive, so prose that opens
// with "Open" ("Open settings") cannot resolve the global and is not a mention
// of it. `exact` keeps those case-sensitive. A name is bounded by what cannot
// continue it, so `hreflang` or `opened` is not a mention.
const navUnion = (entries, flags) => entries.length
  ? new RegExp(entries.map((m) => `(?<![\\w$-])${m.name}(?![\\w$-])`).join("|"), flags) : null;
const NAV_TOKEN = navUnion(NAV_SURFACE.filter((m) => !m.exact), "i");
const NAV_EXACT = navUnion(NAV_SURFACE.filter((m) => m.exact), "");
const namesSurface = (l) => NAV_TOKEN.test(l) || (NAV_EXACT !== null && NAV_EXACT.test(l));

// --- The link census's static arm, first (R10-DEEPLINK) --------------------
// The card's code, with comments blanked line for line (card_shapes.mjs's
// stripping at 9d8a979823), may not name a member of NAV_SURFACE outside navigateTo's body
// (the dialog's own `this.dialog.open()` excepted, which names no link). It
// runs here, before any card renders, so a plant that crashes a later scenario
// is still refused by name. It is the arm that covers code no press reaches.
// A name may be BUILT rather than written -- a token split across a
// concatenation ("hr" + "ef"), or an event type assembled at run time. The
// census's dynamic arm is the one that sees it, on every row it drives.
{
  const code = cardSrc.replace(/\/\*[\s\S]*?\*\//g, (m) => m.replace(/[^\n]/g, " "))
    .replace(/(^|[^:"'`\\])\/\/.*$/gm, "$1").split("\n");
  const navAt = code.findIndex((l) => /^function navigateTo\(/.test(l));
  const navEnd = code.findIndex((l, i) => i > navAt && l === "}");
  // The Dialog class's OWN `open` is the only allowed name, and each allowance
  // is a use that cannot resolve the global. They are its `open()` method definition,
  // this card's `this.dialog.open()` call, the `<dialog>` element's boolean
  // `open` state and the `open` attribute its fallback sets, and the shadow
  // root's `mode: "open"` (a different word that names no member). Removed
  // before the surface list is applied. The element-property allowance is
  // narrow -- `dlg.open.call(` is NOT removed, so an indirect call through the
  // element property is still refused by name.
  const ownDialog = (l) => l
    .replace(/this\.dialog\.open\(\)/g, "")
    .replace(/\bdlg\.open(?!\s*[.(\[])/g, "")
    .replace(/\bdlg\.setAttribute\(\s*"open"/g, "")
    .replace(/^\s*open\(\)\s*\{/g, "")
    .replace(/\bmode:\s*"open"/g, "");
  const tokenLines = code.map((l, i) => [ownDialog(l), i])
    .filter(([l, i]) => !(i > navAt && i < navEnd) && namesSurface(l))
    .map(([l, i]) => `${i + 1}: ${l.trim().slice(0, 60)}`);
  check("no navigation token in the card's code outside navigateTo",
    navAt >= 0 && navEnd > navAt && tokenLines.length === 0, tokenLines.join(" | "));
}

// --- Scenario 1: stock install, real (device-prefixed) entity ids ----------
const card = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
const dump = collect(card.shadowRoot).join("\n");

// R12-NZONE-CARD-DOCS: a house of zone groups. The setups are the real `describe_setup`'s and the
// rows the fixture `tests/zone_rows.py` holds to the producer's declared shape.
{
  const PLACE = "zone_", places = (z) => Object.keys(z.setup_topology.zone_emitters);
  const card = (z, page, { rows = true, zones, series, learner = true } = {}) => {
    const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    Object.assign(states[DEFAULT_SPACE].attributes, { setup_topology: z.setup_topology },
      rows ? { zones: zones || z.zones, zone_forecast: series || z.zone_forecast } : {});
    states["sensor.heat_pump_optimizer_learning_model_status"] = { state: "learning", attributes: {
      heat_loss_w_per_k: 180, heat_loss: { observable: true, samples: 3 },
      learner_progress: { house: { phase: "counting", progress: 0.3, samples: 3 }, ...(learner ? z.learner_progress : {}) } } };
    const c = build(states);
    if (page) { c._onCardClick({}); c.dialog.page = page; c._render(); }
    return c;
  };
  const html = (c) => collect(c.shadowRoot).join("\n");
  const cases = plan.zone_groups;
  const byK = (k) => cases.find((z) => z.k === k);
  check("zone groups: the fixtures reach every layout a house of groups can have, from one group to the most it can store",
    cases.every((z) => z.layout === z.want) && new Set(cases.map((z) => z.layout)).size === 4 && [1, 2, 3, 5, 32].every((k) => byK(k)),
    cases.map((z) => `${z.k} ${z.want}=${z.layout}`).join(", "));

  // The chart: one more trace per group in the house-temperature series, under its own name.
  const house = (c) => c._buildSeries().series.find((s) => s.key === "house_temp");
  const extras = (c) => { const s = house(c); return fn("extraFields")(s).map((l) => [l.field, fn("lineLabel")(s, l, () => false), l.points.length]); };
  const drawnWrong = cases.map((z) => {
    const got = extras(card(z));
    const want = z.zones.map((r) => [`${PLACE}${r.group_id}`, r.measured ? r.label : `${r.label} (modelled)`]);
    return JSON.stringify(got.map((g) => g.slice(0, 2))) === JSON.stringify(want) && got.every((g) => g[2] > 1) ? "" : `${z.k} ${z.layout}: ${JSON.stringify(got)}`;
  }).filter(Boolean);
  check("zone groups: the chart draws one named trace per group, and says which are modelled", !drawnWrong.length, drawnWrong[0]);
  const three = byK(3), first = card(three);
  const at = house(first).lines.find((l) => l.field === "zone_g1").points[4];
  const tips = fn("tooltipRows")(first._buildSeries().series, at.t, { seriesUnit: () => "", isLowerModelled: () => false }).rows;
  check("zone groups: the tooltip reads each group's own planned value at the pointer",
    three.zones.every((r) => tips.some((t) => t.label === r.label && t.dashed
      && t.value === three.zone_forecast[r.group_id][plan.space_plan.forecast.findIndex((p) => fn("parseStamp")(p) === at.t)])), JSON.stringify(tips));
  const short = extras(card(three, null, { series: { ...three.zone_forecast, g1: three.zone_forecast.g1.slice(1) } })).map((g) => g[0]);
  check("zone groups: a series that is not one value per forecast row is not drawn, and its neighbours are",
    short.join() === "zone_g0,zone_g2", short.join());
  const same = Object.fromEntries(Object.keys(byK(1).zone_forecast).map((id) => [id, plan.space_plan.forecast.map((p) => p.room)]));
  check("zone groups: one group whose plan is the house's adds no second line", extras(card(byK(1), null, { series: same })).length === 0);
  check("zone groups null control: nothing published about the groups' plan draws the chart of a house without them",
    JSON.stringify(house(card(three, null, { rows: false }))) === JSON.stringify(house(build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)))));

  // The setup drawing: a box per group, each piped as the layout says.
  const boxTitles = (text) => [...text.matchAll(/<text class="setup-title"[^>]*>([^<]*)</g)].map((m) => m[1]);
  const piped = (text) => [...text.matchAll(/data-edge="([^"]*)"/g)].map((m) => m[1].replace("&gt;", ">"));
  const setupWrong = cases.flatMap((z) => {
    const c = card(z, "setup"), text = html(c), titles = boxTitles(text);
    const unheated = z.zones.filter((r) => !r.heated).map((r) => `${PLACE}${r.group_id}`);
    const want = z.setup_topology.edges.filter((e) => !unheated.includes(e[1])).map((e) => e.join(">"));
    const boxes = c.layoutEditor.boxes.map((b) => b.place);
    return [
      z.zones.every((r) => titles.filter((t) => t === r.label).length === 1) || "a group has no box, or two",
      titles.filter((t) => t === "House").length === 1 && !titles.some((t) => /slab|radiators/.test(t)) || `the house's box: ${titles}`,
      places(z).every((p) => boxes.includes(p)) || "a box is not at its place",
      piped(text).join() === want.join() || `pipes ${piped(text)} for ${want}`,
    ].filter((r) => r !== true).map((r) => `${z.k} ${z.layout}: ${r}`);
  });
  check("zone groups: the setup drawing has the house, one box per group and the layout's own pipes, none to a zone nothing heats",
    !setupWrong.length, setupWrong[0]);
  const five = html(card(byK(5), "setup"));
  const inBox = (text, title) => (text.split("<g><title>").find((g) => g.startsWith(title)) || "");
  check("zone groups: a box says its temperature, who gave it, what it is held to, and that nothing heats it",
    /20\.9 °C, measured/.test(inBox(five, "Ground floor")) && /Target 21\.0 °C, lowest 19\.0 °C/.test(inBox(five, "Ground floor"))
    && /19\.1 °C, from the model/.test(inBox(five, "Annex")) && !/measured/.test(inBox(five, "Annex"))
    && /Nothing heats this zone/.test(inBox(five, "Store")) && !/Nothing heats/.test(inBox(five, "Annex")), inBox(five, "Annex"));
  check("zone groups: a box's disc is its own emitter, and neither the house nor an unheated zone has one",
    /data-type="slab"/.test(inBox(five, "Ground floor")) && /data-type="radiator"/.test(inBox(five, "Upper floor"))
    && !/data-type/.test(inBox(five, "Store")) && !/data-type/.test(inBox(five, "House")));
  const editor = card(byK(5), "setup");
  editor.layoutEditor.toggle(byK(5).setup_topology);
  editor._render();
  check("zone groups: the layout editor draws every pipe of the layout, the unheated zone's too, so an edit still matches it",
    piped(html(editor)).filter((e, i, all) => all.indexOf(e) === i).sort().join() === byK(5).setup_topology.edges.map((e) => e.join(">")).sort().join(), piped(html(editor)).join());
  check("zone groups: a pipe's name says the group's, not its id",
    fn("edgeLabel")("buffer_tank>zone_g1", fn("withZoneGroups")(three.setup_topology, three.zones)).endsWith("→ Upper floor"));
  const bare = html(card(three, "setup", { rows: false }));
  check("zone groups: before their rows are published the boxes stand under the ids, with no reading claimed",
    ["g0", "g1", "g2"].every((id) => boxTitles(bare).includes(id) && !/ °C/.test(inBox(bare, id))) && piped(bare).includes("buffer_tank>zone_g2"));
  const evil = `<img src=x onerror="1">`;
  const named = ["setup", "health", "plan"].map((page) => html(card(three, page, { zones: three.zones.map((r) => ({ ...r, label: evil })) })));
  check("zone groups: a name someone typed is text on every page", named.every((t) => !t.includes("<img")) && named[0].includes("&lt;img") && named[1].includes("&lt;img"));

  // The process view: the parts come in the order they are piped, so each is matched by its id.
  const flowWrong = cases.map((z) => {
    const topo = fn("withZoneGroups")(z.setup_topology, z.zones), net = fn("processNetwork")(topo.plant);
    const read = { temp: () => null, num: () => null, unit: () => "", on: () => null, duty: () => null, str: () => "", present: () => false };
    const f = fn("processFlows")(topo.plant, net, read, {});
    const zones = topo.plant.parts.filter((p) => p.kind === "zone");
    const flow = (p) => f.flows[net.segments.find((s) => s.to === `${p.id}.in`).id] || 0;
    const titles = zones.map((p, i) => fn("processTitle")(p, i, topo.plant));
    const wanted = zones.map((p) => z.zones.find((r) => `${PLACE}${r.group_id}` === p.id).label);
    const moving = zones.map(flow).filter((m) => m > 1e-6);
    return titles.join() !== wanted.join() ? `titles ${titles}` : zones.some((p) => !p.group.row.heated && Math.abs(flow(p)) > 1e-9) ? "an unheated zone takes flow"
      : !moving.length || Math.max(...moving) - Math.min(...moving) > 1e-6 ? `flows ${zones.map(flow)}` : f.residualMax > 1e-9 ? `residual ${f.residualMax}` : "";
  }).map((why, i) => (why ? `${cases[i].k} ${cases[i].layout}: ${why}` : "")).filter(Boolean);
  check("zone groups: the process view names each group, shares the pump's flow evenly over the heated ones it reaches, and conserves it",
    !flowWrong.length, flowWrong[0]);

  // Health: one learner row per group.
  const row = (text, id) => (text.match(new RegExp(`<div class="health-row model-row" data-model-row="${PLACE}${id}"[\\s\\S]*?</div>`)) || [""])[0];
  const health = html(card(byK(5), "health"));
  check("zone groups: every group has one learner row, under its name, with how often its rooms call for heat",
    byK(5).zones.every((r) => row(health, r.group_id).includes(`>${r.label}<`)) && /Calls 42 %/.test(row(health, "g0")) && !/Calls/.test(row(health, "g2")));
  check("zone groups: a row says what its ratio is learned from or why it is held, once, and names the other zone",
    /learned as the house's\. Its heating can be told apart/.test(row(health, "g0"))
    && /at the same times as this zone: Ground floor/.test(row(health, "g1")) && !/Paused until its inputs/.test(row(health, "g1"))
    && /Learning: 40 % of the samples it needs\. About 9 days/.test(row(health, "g2")) && /Nothing heats this zone/.test(row(health, "g2"))
    && /its thermometer does not read/.test(row(health, "g3")) && !/the temperature is the model's/.test(row(health, "g3")), row(health, "g1"));
  const silent = html(card(byK(5), "health", { learner: false }));
  check("zone groups: a zone no thermometer reads says so where nothing else has", /the temperature is the model's/.test(row(silent, "g3"))
    && byK(5).zones.filter((r) => r.measured).every((r) => !/the temperature is the model's/.test(row(silent, r.group_id))));
  const boosted = { ...byK(2), learner_progress: { zone_g1: { phase: "frozen", progress: 0, waiting_for: "boost_space", frozen_until: null } } };
  check("zone groups: a hold that is the house's own keeps its own words", /Paused while a boost runs/.test(row(html(card(boosted, "health")), "g1")));
  const lang = fn("STRINGS");
  const codes = Object.keys(lang.en).filter((k) => k.startsWith("health.zone_why_")).map((k) => k.slice("health.zone_why_".length)).sort();
  check("zone groups: every reason the learner can give has words here, and no other does (null control: an unknown code is silent)",
    codes.join() === [...plan.zone_codes].sort().join() && fn("zoneWhy")("made_up") === "", `${codes} | ${plan.zone_codes}`);
}


console.log("BLOCK DONE");process.exit(0);
